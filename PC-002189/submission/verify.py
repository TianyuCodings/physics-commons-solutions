#!/usr/bin/env python3
"""
Self-contained verification script for Physics Commons PC-2189 (PC-002189):
  "Low-Ekman-number extrapolation of wave torques in a stratified model of
   Earth's core" (extending Seuren et al., GJI 244(1), 2026 / arXiv:2510.23361).

Uses ONLY Python standard library, numpy, and scipy (no network access).
Reproduces and asserts every numerical benchmark, analytical scaling law,
cross-validation, similarity theorem, and weak-stratification EM torque
enhancement claim reported in SOLUTION.md.
"""

import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "4")
os.environ.setdefault("OMP_NUM_THREADS", "4")

import sys
import time
import math
import numpy as np
import scipy.linalg as la
import scipy.sparse as sp
import scipy.sparse.linalg as spla
from scipy.integrate import quad
from scipy.interpolate import CubicSpline
from scipy.special import eval_legendre, roots_legendre

# =============================================================================
# 1. Exact Seuren et al. (2025/2026) Model Profiles & Dimensional Constants
# =============================================================================
C0_B0 = (1.0 / 32.0) * np.sqrt(15.0 / (182.0 * np.pi))
W1 = C0_B0 * 4.0  # w(1) = (1/8)*sqrt(15/(182*pi))

R_CORE = 3.48e6            # m
B0_DIM = 4.0e-3            # T
MU0 = 4.0 * np.pi * 1e-7   # H/m
RHO_CORE = 1.0e4           # kg/m^3
C_MANTLE = 7.123e37        # kg m^2
LOD_MEAN = 86400.0         # s
SEC_PER_YR = 365.25 * 86400.0
TAU_A = R_CORE * np.sqrt(MU0 * RHO_CORE) / B0_DIM   # ~ 9.7525e7 s ~ 3.090 yr
V_A = R_CORE / TAU_A                                # ~ 0.035683 m/s
GAMMA_0 = (B0_DIM ** 2 / MU0) * (R_CORE ** 3)       # ~ 5.3660e20 N m


def w_profile(r):
    r2 = r * r
    w = C0_B0 * r2 * (157.0 - 296.0 * r2 + 143.0 * r2 * r2)
    rw_p_over_r = C0_B0 * r * (471.0 - 1480.0 * r2 + 1001.0 * r2 * r2)
    L2w = C0_B0 * r2 * (-4144.0 + 5148.0 * r2)
    return w, rw_p_over_r, L2w


def N2_profile(r, N0_sq, d=0.04, h=0.02):
    if N0_sq == 0.0:
        return np.zeros_like(r)
    return 0.5 * N0_sq * (1.0 + np.tanh(2.0 * (r - (1.0 - d)) / h))


def B0r_cmb(theta):
    c = np.cos(theta)
    return 6.0 * W1 * 0.5 * (3.0 * c * c - 1.0)


def dlod_ms(Gamma_Nm, omega):
    """Seuren et al. Appendix A eq. (A3): length-of-day amplitude in ms."""
    return 1e3 * (LOD_MEAN - 2.0 * np.pi / ((Gamma_Nm / C_MANTLE) * (TAU_A / omega) + 2.0 * np.pi / LOD_MEAN))


# =============================================================================
# 2. Local Ekman-Hartmann + Magnetic-Diffusion + Thin-Wall Boundary-Layer Theory
# =============================================================================
def exact_bl_roots(theta, lam, Ek, Em, Le):
    """Exact decaying roots (Re gamma > 0) of local tangent-plane MHD BL quartic."""
    Br = B0r_cmb(theta)
    f = 2.0 * np.cos(theta) / Le
    nu_b = Ek / Le
    eta_b = Em / Le
    roots = {}
    for s, key in [(+1, '+'), (-1, '-')]:
        a = nu_b * eta_b
        b = -(Br * Br + lam * (nu_b + eta_b) + 1j * s * f * eta_b)
        c = lam * (lam + 1j * s * f)
        disc = np.sqrt(b * b - 4.0 * a * c)
        if np.real(np.conj(-b) * disc) >= 0:
            q_fast = (-b + disc) / (2.0 * a)
        else:
            q_fast = (-b - disc) / (2.0 * a)
        q_slow = c / (a * q_fast)
        g_fast = np.sqrt(q_fast)
        if g_fast.real < 0:
            g_fast = -g_fast
        g_slow = np.sqrt(q_slow)
        if g_slow.real < 0:
            g_slow = -g_slow
        roots[key] = (g_fast, g_slow)
    return roots


# =============================================================================
# 3. Spectral Discretization & Exact Angular Couplings (m=0, Equatorially Sym.)
# =============================================================================
def cheb_lobatto(N):
    k = np.arange(N)
    x = np.cos(np.pi * k / (N - 1))
    c = np.ones(N)
    c[0] = 2.0
    c[-1] = 2.0
    c = c * ((-1.0) ** k)
    dX = x[:, None] - x[None, :]
    D = (np.outer(c, 1.0 / c)) / (dX + np.eye(N))
    D = D - np.diag(np.sum(D, axis=1))
    x = x[::-1].copy()
    D = D[::-1, ::-1].copy()
    return x, D, D @ D


def inner_cheb_parity(N_pos, r_max):
    N_tot = 2 * N_pos
    x, D1f, D2f = cheb_lobatto(N_tot)
    r_full = r_max * x
    D1f /= r_max
    D2f /= (r_max ** 2)
    pos = np.arange(N_pos, N_tot)
    neg = np.arange(N_pos - 1, -1, -1)
    r = r_full[pos]
    D1e = D1f[np.ix_(pos, pos)] + D1f[np.ix_(pos, neg)]
    D2e = D2f[np.ix_(pos, pos)] + D2f[np.ix_(pos, neg)]
    D1o = D1f[np.ix_(pos, pos)] - D1f[np.ix_(pos, neg)]
    D2o = D2f[np.ix_(pos, pos)] - D2f[np.ix_(pos, neg)]
    return r, (D1e, D2e), (D1o, D2o)


def domain_cheb(N, ra, rb):
    x, D1, D2 = cheb_lobatto(N)
    half = 0.5 * (rb - ra)
    return 0.5 * (ra + rb) + half * x, D1 / half, D2 / (half ** 2)


def build_angular_couplings(M):
    l_p = np.arange(2, 2 * M + 1, 2)
    l_t = np.arange(1, 2 * M, 2)
    Nq = 2 * M + 6
    x, wt = roots_legendre(Nq)
    sin_th = np.sqrt(1.0 - x * x)

    def eval_PdP(ls):
        P = np.zeros((len(ls), Nq))
        dP = np.zeros((len(ls), Nq))
        for idx, l in enumerate(ls):
            Pl = eval_legendre(l, x)
            Plm1 = eval_legendre(l - 1, x)
            P[idx] = Pl
            dP[idx] = -l * (Plm1 - x * Pl) / sin_th
        return P, dP

    Pp, dPp = eval_PdP(l_p)
    Pt, dPt = eval_PdP(l_t)
    P2 = 0.5 * (3.0 * x * x - 1.0)
    dP2 = -3.0 * x * sin_th

    wt_Tt = -(2.0 * l_t + 1.0) / (2.0 * l_t * (l_t + 1.0))
    wt_Tp = -(2.0 * l_p + 1.0) / (2.0 * l_p * (l_p + 1.0))
    wt_Pr_p = 0.5 * (2.0 * l_p + 1.0)
    wt_Pr_t = 0.5 * (2.0 * l_t + 1.0)

    def clean(mat):
        mat[np.abs(mat) < 1e-12] = 0.0
        return mat

    return dict(
        l_p=l_p, l_t=l_t,
        C_VU_dr=clean((wt_Tt[:, None] * dPt) @ ((wt * x)[:, None] * dPp.T)),
        C_VU_r=clean((wt_Tt[:, None] * dPt) @ ((wt * sin_th)[:, None] * (Pp * (l_p * (l_p + 1.0))[:, None]).T)),
        C_WV_th=clean((wt_Tp[:, None] * dPp) @ ((wt * x)[:, None] * dPt.T)),
        C_WV_r=clean((wt_Pr_p[:, None] * Pp) @ ((wt * sin_th)[:, None] * dPt.T)),
        L_VG_jr=clean((wt_Tt[:, None] * dPt) @ ((wt * dP2)[:, None] * (Pt * (l_t * (l_t + 1.0))[:, None]).T)),
        L_VG_jth=clean(-(wt_Tt[:, None] * dPt) @ ((wt * P2)[:, None] * dPt.T)),
        P_r_dP2_dPp=clean((wt_Pr_p[:, None] * Pp) @ ((wt * dP2)[:, None] * dPp.T)),
        P_th_dP2_Pp=clean((wt_Tp[:, None] * dPp) @ ((wt * dP2)[:, None] * (Pp * (l_p * (l_p + 1.0))[:, None]).T)),
        P_th_P2_dPp=clean((wt_Tp[:, None] * dPp) @ ((wt * P2)[:, None] * dPp.T)),
        I_FU_ur=clean((wt_Tp[:, None] * dPp) @ ((wt * dP2)[:, None] * (Pp * (l_p * (l_p + 1.0))[:, None]).T)),
        I_FU_uth=clean(-(wt_Tp[:, None] * dPp) @ ((wt * P2)[:, None] * dPp.T)),
        I_GV_th=clean((wt_Tt[:, None] * dPt) @ ((wt * P2)[:, None] * dPt.T)),
        I_GV_r=clean((wt_Pr_t[:, None] * Pt) @ ((wt * dP2)[:, None] * dPt.T)),
    )


# =============================================================================
# 4. Full Unapproximated Viscous Multi-Domain Spectral-Element Solver
# =============================================================================
class FullViscousSolver:
    def __init__(self, M, domain_edges, domain_Ns, include_thermal=True):
        self.M = M
        self.n_dom = len(domain_Ns)
        self.domain_edges = list(domain_edges)
        self.domain_Ns = list(domain_Ns)
        self.include_thermal = include_thermal
        self.ang = build_angular_couplings(M)
        self.l_p, self.l_t = self.ang['l_p'], self.ang['l_t']

        self.r_doms, self.D1e_d, self.D2e_d, self.D1o_d, self.D2o_d, self.offsets = [], [], [], [], [], []
        off = 0
        for d_idx in range(self.n_dom):
            ra, rb = domain_edges[d_idx], domain_edges[d_idx + 1]
            Nd = domain_Ns[d_idx]
            if d_idx == 0:
                r, (D1e, D2e), (D1o, D2o) = inner_cheb_parity(Nd, rb)
            else:
                r, D1, D2 = domain_cheb(Nd, ra, rb)
                D1e = D1o = D1
                D2e = D2o = D2
            self.r_doms.append(r)
            self.D1e_d.append(D1e)
            self.D2e_d.append(D2e)
            self.D1o_d.append(D1o)
            self.D2o_d.append(D2o)
            self.offsets.append(off)
            off += Nd
        self.Nr = off
        self.r_all = np.concatenate(self.r_doms)
        self.D1e = sp.block_diag(self.D1e_d, format='csc')
        self.D2e = sp.block_diag(self.D2e_d, format='csc')
        self.D1o = sp.block_diag(self.D1o_d, format='csc')
        self.D2o = sp.block_diag(self.D2o_d, format='csc')
        self.nf = 6 if include_thermal else 5
        self.N_tot = M * self.nf * self.Nr

    def assemble(self, Ek, Em, Le, Pr=1.0, N0_sq=0.0, d=0.04, h=0.02,
                 c_mu=5e-5, c_sig=5e-5, magnetic=True):
        M, Nr, nf = self.M, self.Nr, self.nf
        r = self.r_all
        inv_r = 1.0 / r
        inv_r2 = inv_r * inv_r
        D1e, D2e, D1o, D2o = self.D1e, self.D2e, self.D1o, self.D2o

        pde_mask = np.ones(Nr, dtype=bool)
        ifaces = []
        for dd in range(self.n_dom - 1):
            rL = self.offsets[dd] + self.domain_Ns[dd] - 1
            rR = self.offsets[dd + 1]
            pde_mask[rL] = False
            pde_mask[rR] = False
            ifaces.append((rL, rR))
        cmb = Nr - 1
        pde_mask[cmb] = False
        P_pde = sp.diags(pde_mask.astype(float), format='csc')

        w, rwp, L2w = w_profile(r)
        if not magnetic:
            w = rwp = L2w = np.zeros_like(r)
        N2 = N2_profile(r, N0_sq, d=d, h=h)

        R_inv = sp.diags(inv_r, format='csc')
        R_inv2 = sp.diags(inv_r2, format='csc')
        R_w = sp.diags(w, format='csc')
        R_6w_r = sp.diags(6.0 * w * inv_r, format='csc')
        R_rwp_r2 = sp.diags(rwp * inv_r, format='csc')
        R_L2w = sp.diags(L2w, format='csc')
        R_L2w_r = sp.diags(L2w * inv_r, format='csc')
        R_N2 = sp.diags(N2, format='csc')
        I_r = sp.eye(Nr, format='csc')
        Dp1_e = D1e + R_inv
        Dp1_o = D1o + R_inv

        L_even = [D2e + 2.0 * (R_inv @ D1e) - (lp * (lp + 1.0)) * R_inv2 for lp in self.l_p]
        L_odd = [D2o + 2.0 * (R_inv @ D1o) - (lt * (lt + 1.0)) * R_inv2 for lt in self.l_t]

        nu_b, eta_b, kap_b = Ek / Le, Em / Le, Ek / (Pr * Le)
        cor_fac, buoy_fac = 2.0 / Le, 1.0 / (Le * Le)
        ang = self.ang

        A_blk, B_blk = {}, {}
        def add(st, bi, bj, mat):
            k = (bi, bj)
            st[k] = st[k] + mat if k in st else mat

        def make_iface(D1m):
            rows, cols, vals = [], [], []
            for rL, rR in ifaces:
                rows.extend([rL, rL]); cols.extend([rL, rR]); vals.extend([1.0, -1.0])
                dL = D1m[rL, :].toarray().ravel()
                dR = D1m[rR, :].toarray().ravel()
                nzL, nzR = np.nonzero(dL)[0], np.nonzero(dR)[0]
                rows.extend([rR] * len(nzL)); cols.extend(nzL.tolist()); vals.extend(dL[nzL].tolist())
                rows.extend([rR] * len(nzR)); cols.extend(nzR.tolist()); vals.extend((-dR[nzR]).tolist())
            return sp.csc_matrix((vals, (rows, cols)), shape=(Nr, Nr))

        M_ife, M_ifo = make_iface(D1e), make_iface(D1o)
        d1e_c, d2e_c, d1o_c = D1e[cmb, :].toarray().ravel(), D2e[cmb, :].toarray().ravel(), D1o[cmb, :].toarray().ravel()
        e_c = np.zeros(Nr); e_c[cmb] = 1.0
        def srow(vec):
            nz = np.nonzero(vec)[0]
            return sp.csc_matrix((vec[nz], ([cmb] * len(nz), nz)), shape=(Nr, Nr))
        M_vc, M_d1ec = srow(e_c), srow(d1e_c)

        for i in range(M):
            lp, lt = self.l_p[i], self.l_t[i]
            bU, bW, bV, bF, bG = i * nf, i * nf + 1, i * nf + 2, i * nf + 3, i * nf + 4
            add(A_blk, bU, bU, P_pde @ L_even[i] + M_ife + M_vc)
            add(A_blk, bU, bW, P_pde @ I_r)

            add(B_blk, bW, bW, P_pde @ I_r)
            add(A_blk, bW, bW, P_pde @ (nu_b * L_even[i]) + M_ife)
            add(A_blk, bW, bU, M_d1ec)
            if self.include_thermal:
                bT = i * nf + 5
                if N0_sq != 0.0:
                    add(A_blk, bW, bT, P_pde @ (buoy_fac * I_r))
                add(B_blk, bT, bT, P_pde @ I_r)
                add(A_blk, bT, bT, P_pde @ (kap_b * L_even[i]) + M_ife + M_d1ec)
                if N0_sq != 0.0:
                    add(A_blk, bT, bU, P_pde @ (-(lp * (lp + 1.0)) * (R_N2 @ R_inv)))

            add(B_blk, bV, bV, P_pde @ I_r)
            add(A_blk, bV, bV, P_pde @ (nu_b * L_odd[i]) + M_ifo + M_vc)

            vec_F = ((1.0 + c_mu * lp) * (d1e_c + e_c) + lp * e_c
                     + c_sig * (1.0 + 0.5 * c_mu * lp) * (d2e_c + 2.0 * d1e_c - lp * (lp + 1.0) * e_c))
            vec_G = e_c + c_sig * (d1o_c + e_c)
            add(B_blk, bF, bF, P_pde @ I_r)
            add(A_blk, bF, bF, P_pde @ (eta_b * L_even[i]) + M_ife + srow(vec_F))
            add(B_blk, bG, bG, P_pde @ I_r)
            add(A_blk, bG, bG, P_pde @ (eta_b * L_odd[i]) + M_ifo + srow(vec_G))

            for j in range(max(0, i - 1), min(M, i + 2)):
                c_th, c_r = ang['C_WV_th'][i, j], ang['C_WV_r'][i, j]
                if c_th != 0.0 or c_r != 0.0:
                    add(A_blk, bW, j * nf + 2, P_pde @ (-cor_fac * (c_th * Dp1_o + c_r * R_inv)))
                c_dr, c_r2 = ang['C_VU_dr'][i, j], ang['C_VU_r'][i, j]
                if c_dr != 0.0 or c_r2 != 0.0:
                    add(A_blk, bV, j * nf + 0, P_pde @ (-cor_fac * (c_dr * Dp1_e + c_r2 * R_inv)))
                if magnetic:
                    c1, c2, c3 = ang['P_th_dP2_Pp'][i, j], ang['P_th_P2_dPp'][i, j], ang['P_r_dP2_dPp'][i, j]
                    if c1 != 0.0 or c2 != 0.0 or c3 != 0.0:
                        op = sp.csc_matrix((Nr, Nr))
                        if c1 != 0.0: op = op + c1 * (R_inv @ (D1e @ R_L2w))
                        if c2 != 0.0: op = op + c2 * (R_inv @ (D1e @ (6.0 * R_w @ L_even[j])))
                        if c3 != 0.0: op = op - c3 * (R_L2w_r @ Dp1_e + R_rwp_r2 @ L_even[j])
                        add(A_blk, bW, j * nf + 3, P_pde @ op)
                    cjr, cjth = ang['L_VG_jr'][i, j], ang['L_VG_jth'][i, j]
                    if cjr != 0.0 or cjth != 0.0:
                        add(A_blk, bV, j * nf + 4, P_pde @ (cjr * R_rwp_r2 + cjth * (R_6w_r @ Dp1_o)))
                    cur, cuth = ang['I_FU_ur'][i, j], ang['I_FU_uth'][i, j]
                    if cur != 0.0 or cuth != 0.0:
                        add(A_blk, bF, j * nf + 0, P_pde @ (cur * R_rwp_r2 + cuth * (R_6w_r @ Dp1_e)))
                    cgth, cgr = ang['I_GV_th'][i, j], ang['I_GV_r'][i, j]
                    if cgth != 0.0 or cgr != 0.0:
                        add(A_blk, bG, j * nf + 2, P_pde @ (-cgth * (R_inv @ (D1o @ (6.0 * R_w))) + cgr * R_rwp_r2))

        nb_tot = M * nf
        Ag = [[None] * nb_tot for _ in range(nb_tot)]
        Bg = [[None] * nb_tot for _ in range(nb_tot)]
        for (bi, bj), m in A_blk.items(): Ag[bi][bj] = m
        for (bi, bj), m in B_blk.items(): Bg[bi][bj] = m
        z0 = sp.csc_matrix((Nr, Nr))
        for k in range(nb_tot):
            if Ag[k][k] is None: Ag[k][k] = z0
            if Bg[k][k] is None: Bg[k][k] = z0
        return sp.bmat(Ag, format='csc'), sp.bmat(Bg, format='csc')

    def solve(self, A, B, target, k=4):
        M, nb = self.M, self.nf * self.Nr
        Ms = (A - complex(target) * B).tocsc().astype(np.complex128)
        lu_f, L_b, W_b = [], [None] * M, [None] * M
        for i in range(M):
            si = slice(i * nb, (i + 1) * nb)
            Di = Ms[si, si].toarray()
            if i > 0:
                Li = Ms[si, slice((i - 1) * nb, i * nb)].toarray()
                L_b[i] = Li
                Di = Di - Li @ W_b[i - 1]
            lu_i = la.lu_factor(Di, overwrite_a=True, check_finite=False)
            lu_f.append(lu_i)
            if i < M - 1:
                Ui = Ms[si, slice((i + 1) * nb, (i + 2) * nb)].toarray()
                W_b[i] = la.lu_solve(lu_i, Ui, check_finite=False)

        def btd(rhs):
            rb = rhs.reshape((M, nb))
            y = np.empty_like(rb)
            y[0] = la.lu_solve(lu_f[0], rb[0], check_finite=False)
            for i in range(1, M):
                y[i] = la.lu_solve(lu_f[i], rb[i] - L_b[i] @ y[i - 1], check_finite=False)
            x = np.empty_like(rb)
            x[M - 1] = y[M - 1]
            for i in range(M - 2, -1, -1):
                x[i] = y[i] - W_b[i] @ x[i + 1]
            return x.ravel()

        op = spla.LinearOperator(A.shape, matvec=lambda v: btd(B @ v), dtype=np.complex128)
        vals, vecs = spla.eigs(op, k=k, which='LM', tol=1e-10)
        lams = complex(target) + 1.0 / vals
        order = np.argsort(np.abs(lams - complex(target)))
        return lams[order], vecs[:, order]

    def diagnostics(self, vec, Ek, Le):
        arr = vec.reshape((self.M, self.nf, self.Nr))
        U, V, F, G = arr[:, 0, :], arr[:, 2, :], arr[:, 3, :], arr[:, 4, :]
        lp, lt = self.l_p, self.l_t
        Vp_c = (self.D1o[-1, :] @ V.T).ravel()
        V_c, F_c, G_c = V[:, -1], F[:, -1], G[:, -1]
        br_rms = np.sqrt(np.sum((lp * (lp + 1.0)) ** 2 * np.abs(F_c) ** 2 / (2.0 * lp + 1.0)))
        G_nu = (Ek / Le) * (8.0 * np.pi / 3.0) * (Vp_c[0] - V_c[0])
        G_eta = (16.0 * np.pi / 5.0) * W1 * ((18.0 / 7.0) * G_c[1] - G_c[0])
        E_kin = E_mag = 0.0
        for d_idx in range(self.n_dom):
            sl = slice(self.offsets[d_idx], self.offsets[d_idx] + self.domain_Ns[d_idx])
            rd = self.r_doms[d_idx]
            Ud, Vd, Fd, Gd = U[:, sl], V[:, sl], F[:, sl], G[:, sl]
            Udp, Fdp = (self.D1e_d[d_idx] @ Ud.T).T, (self.D1e_d[d_idx] @ Fd.T).T
            fp = 4.0 * np.pi * lp * (lp + 1.0) / (2.0 * lp + 1.0)
            ft = 4.0 * np.pi * lt * (lt + 1.0) / (2.0 * lt + 1.0)
            E_kin += 0.5 * np.trapezoid(
                np.sum(fp[:, None] * ((lp * (lp + 1.0))[:, None] * np.abs(Ud)**2 + np.abs(rd[None, :]*Udp + Ud)**2), axis=0)
                + np.sum(ft[:, None] * (rd[None, :]**2 * np.abs(Vd)**2), axis=0), rd)
            E_mag += 0.5 * np.trapezoid(
                np.sum(fp[:, None] * ((lp * (lp + 1.0))[:, None] * np.abs(Fd)**2 + np.abs(rd[None, :]*Fdp + Fd)**2), axis=0)
                + np.sum(ft[:, None] * (rd[None, :]**2 * np.abs(Gd)**2), axis=0), rd)
        dP_eq = np.array([-l * eval_legendre(l - 1, 0.0) for l in lt])
        uphi_max = np.max(np.abs((-dP_eq) @ V))
        return dict(G_nu_over_br=abs(G_nu)/br_rms, G_eta_over_br=abs(G_eta)/br_rms,
                    G_nu_over_uphi=abs(G_nu)/uphi_max, G_eta_over_uphi=abs(G_eta)/uphi_max,
                    E_kin_over_E_mag=E_kin/E_mag if E_mag > 0 else np.inf)


# =============================================================================
# 5. Asymptotically Matched Inviscid-Interior + Exact EH-Thin-Wall Solver
# =============================================================================
def build_eh_bc_mats(M, lam_ref, Ek, Em, Le, c_mu=5e-5, c_sig=5e-5):
    l_p = np.arange(2, 2 * M + 1, 2)
    l_t = np.arange(1, 2 * M, 2)
    Nq = max(4 * M + 16, 256)
    x, wt = roots_legendre(Nq)
    th = np.arccos(x)
    sin_th = np.sqrt(1.0 - x * x)
    dPp = np.zeros((M, Nq))
    dPt = np.zeros((M, Nq))
    for i, l in enumerate(l_p):
        dPp[i] = -l * (eval_legendre(l - 1, x) - x * eval_legendre(l, x)) / sin_th
    for i, l in enumerate(l_t):
        dPt[i] = -l * (eval_legendre(l - 1, x) - x * eval_legendre(l, x)) / sin_th

    eta_b, nu_b = Em / Le, Ek / Le
    Br = B0r_cmb(th)
    P_tt = np.zeros(Nq, dtype=np.complex128); P_tp = np.zeros(Nq, dtype=np.complex128)
    J_tt = np.zeros(Nq, dtype=np.complex128); J_tp = np.zeros(Nq, dtype=np.complex128)
    J_pt = np.zeros(Nq, dtype=np.complex128); J_pp = np.zeros(Nq, dtype=np.complex128)
    V_pt = np.zeros(Nq, dtype=np.complex128); V_pp = np.zeros(Nq, dtype=np.complex128)
    B_pt = np.zeros(Nq, dtype=np.complex128); B_pp = np.zeros(Nq, dtype=np.complex128)

    if Ek > 0.0:
        for q in range(Nq):
            rts = exact_bl_roots(th[q], lam_ref, Ek, Em, Le)
            gp, _ = rts['+']; gn, _ = rts['-']
            P_tt[q] = -0.5 * (1.0 / gp + 1.0 / gn)
            P_tp[q] = -0.5j * (1.0 / gp - 1.0 / gn)
            ap = (Br[q] * gp) / (eta_b * gp * gp - lam_ref)
            an = (Br[q] * gn) / (eta_b * gn * gn - lam_ref)
            jp = ap + c_sig * gp * ap
            jn = an + c_sig * gn * an
            J_tt[q] = 0.5 * (jp + jn); J_tp[q] = 0.5j * (jp - jn)
            J_pt[q] = -0.5j * (jp - jn); J_pp[q] = 0.5 * (jp + jn)
            V_pt[q] = -nu_b * (-0.5j * (gp - gn)); V_pp[q] = -nu_b * (0.5 * (gp + gn))
            B_pt[q] = -0.5j * (ap - an); B_pp[q] = 0.5 * (ap + an)
    else:
        J_tt[:] = c_sig * (Br / eta_b)
        J_pp[:] = c_sig * (Br / eta_b)

    wt_pp = (2.0 * l_p + 1.0) / (2.0 * l_p * (l_p + 1.0))
    wt_nt = -(2.0 * l_t + 1.0) / (2.0 * l_t * (l_t + 1.0))
    return dict(
        K_UU=-(wt_pp[:, None] * dPp) @ ((wt * P_tt)[:, None] * dPp.T),
        K_UV=+(wt_pp[:, None] * dPp) @ ((wt * P_tp)[:, None] * dPt.T),
        K_GU=(wt_nt[:, None] * dPt) @ ((wt * J_pt)[:, None] * dPp.T),
        K_GV=-(wt_nt[:, None] * dPt) @ ((wt * J_pp)[:, None] * dPt.T),
        K_FU=(wt_pp[:, None] * dPp) @ ((wt * J_tt)[:, None] * dPp.T),
        K_FV=-(wt_pp[:, None] * dPp) @ ((wt * J_tp)[:, None] * dPt.T),
        x=x, wt=wt, sin_th=sin_th, dPp=dPp, dPt=dPt, Br=Br,
        V_pt=V_pt, V_pp=V_pp, B_pt=B_pt, B_pp=B_pp,
    )


class MatchedSolver:
    def __init__(self, M, N_pos, include_thermal=True):
        self.M, self.Nr = M, N_pos
        self.include_thermal = include_thermal
        self.nf = 5 if include_thermal else 4
        self.N_tot = M * self.nf * N_pos
        self.ang = build_angular_couplings(M)
        self.l_p, self.l_t = self.ang['l_p'], self.ang['l_t']
        self.r, (self.D1e, self.D2e), (self.D1o, self.D2o) = inner_cheb_parity(N_pos, 1.0)

    def solve(self, Ek, Em, Le, target, k=6, n_iter=1, Pr=1.0, N0_sq=0.0,
              d=0.04, h=0.02, c_mu=5e-5, c_sig=5e-5, thermal_diff=False):
        M, Nr, nf = self.M, self.Nr, self.nf
        nb = nf * Nr
        r = self.r
        inv_r, inv_r2 = 1.0 / r, 1.0 / (r * r)
        D1e, D2e, D1o, D2o = self.D1e, self.D2e, self.D1o, self.D2o
        Dp1_e, Dp1_o = D1e + np.diag(inv_r), D1o + np.diag(inv_r)
        w, rwp, L2w = w_profile(r)
        N2 = N2_profile(r, N0_sq, d=d, h=h)
        eta_b = Em / Le
        kap_b = (Ek / (Pr * Le)) if (thermal_diff and Ek > 0.0) else 0.0
        cor_fac, buoy_fac = 2.0 / Le, 1.0 / (Le * Le)
        ang = self.ang
        L_even = [D2e + 2.0 * (inv_r[:, None] * D1e) - (lp * (lp + 1.0)) * np.diag(inv_r2) for lp in self.l_p]
        L_odd = [D2o + 2.0 * (inv_r[:, None] * D1o) - (lt * (lt + 1.0)) * np.diag(inv_r2) for lt in self.l_t]

        A_D = [np.zeros((nb, nb), dtype=np.complex128) for _ in range(M)]
        A_L = [np.zeros((nb, nb), dtype=np.complex128) for _ in range(M)]
        A_U = [np.zeros((nb, nb), dtype=np.complex128) for _ in range(M)]
        B_D = [np.zeros((nb, nb), dtype=np.complex128) for _ in range(M)]
        sl = lambda f: slice(f * Nr, (f + 1) * Nr)
        sli = lambda f: slice(f * Nr, (f + 1) * Nr - 1)
        rc = lambda f: (f + 1) * Nr - 1
        isl = slice(0, Nr - 1)
        Ir = np.eye(Nr)
        e_c = np.zeros(Nr); e_c[-1] = 1.0
        d1e_c, d2e_c, d1o_c = D1e[-1, :], D2e[-1, :], D1o[-1, :]

        for i in range(M):
            lp, lt = self.l_p[i], self.l_t[i]
            B_D[i][sli(0), sl(0)] = -L_even[i][isl, :]
            if self.include_thermal and N0_sq != 0.0:
                A_D[i][sli(0), sl(4)] = buoy_fac * Ir[isl, :]
            B_D[i][sl(1), sl(1)] = Ir
            B_D[i][sli(2), sl(2)] = Ir[isl, :]
            A_D[i][sli(2), sl(2)] = eta_b * L_even[i][isl, :]
            B_D[i][sli(3), sl(3)] = Ir[isl, :]
            A_D[i][sli(3), sl(3)] = eta_b * L_odd[i][isl, :]
            if self.include_thermal:
                if kap_b > 0.0:
                    B_D[i][sli(4), sl(4)] = Ir[isl, :]
                    A_D[i][sli(4), sl(4)] = kap_b * L_even[i][isl, :]
                    if N0_sq != 0.0:
                        A_D[i][sli(4), sl(0)] = (-(lp * (lp + 1.0)) * (N2 * inv_r))[:Nr - 1, None] * Ir[isl, :]
                    A_D[i][rc(4), sl(4)] = d1e_c
                else:
                    B_D[i][sl(4), sl(4)] = Ir
                    if N0_sq != 0.0:
                        A_D[i][sl(4), sl(0)] = np.diag(-(lp * (lp + 1.0)) * (N2 * inv_r))
            for j in range(max(0, i - 1), min(M, i + 2)):
                tA = A_D[i] if j == i else (A_L[i] if j == i - 1 else A_U[i])
                cth, cr = ang['C_WV_th'][i, j], ang['C_WV_r'][i, j]
                if cth != 0.0 or cr != 0.0:
                    tA[sli(0), sl(1)] += (-cor_fac * (cth * Dp1_o + cr * np.diag(inv_r)))[isl, :]
                c1, c2, c3 = ang['P_th_dP2_Pp'][i, j], ang['P_th_P2_dPp'][i, j], ang['P_r_dP2_dPp'][i, j]
                if c1 != 0.0 or c2 != 0.0 or c3 != 0.0:
                    op = np.zeros((Nr, Nr))
                    if c1 != 0.0: op += c1 * (inv_r[:, None] * (D1e @ np.diag(L2w)))
                    if c2 != 0.0: op += c2 * (inv_r[:, None] * (D1e @ (6.0 * w[:, None] * L_even[j])))
                    if c3 != 0.0: op -= c3 * ((L2w * inv_r)[:, None] * Dp1_e + (rwp * inv_r)[:, None] * L_even[j])
                    tA[sli(0), sl(2)] += op[isl, :]
                cdr, cr2 = ang['C_VU_dr'][i, j], ang['C_VU_r'][i, j]
                if cdr != 0.0 or cr2 != 0.0:
                    tA[sl(1), sl(0)] += -cor_fac * (cdr * Dp1_e + cr2 * np.diag(inv_r))
                cjr, cjth = ang['L_VG_jr'][i, j], ang['L_VG_jth'][i, j]
                if cjr != 0.0 or cjth != 0.0:
                    tA[sl(1), sl(3)] += cjr * np.diag(rwp * inv_r) + cjth * ((6.0 * w * inv_r)[:, None] * Dp1_o)
                cur, cuth = ang['I_FU_ur'][i, j], ang['I_FU_uth'][i, j]
                if cur != 0.0 or cuth != 0.0:
                    tA[sli(2), sl(0)] += (cur * np.diag(rwp * inv_r) + cuth * ((6.0 * w * inv_r)[:, None] * Dp1_e))[isl, :]
                cgth, cgr = ang['I_GV_th'][i, j], ang['I_GV_r'][i, j]
                if cgth != 0.0 or cgr != 0.0:
                    tA[sli(3), sl(1)] += (-cgth * (inv_r[:, None] * (D1o @ np.diag(6.0 * w))) + cgr * np.diag(rwp * inv_r))[isl, :]

            A_D[i][rc(0), sl(0)] = e_c
            A_D[i][rc(2), sl(2)] = ((1.0 + c_mu * lp) * (d1e_c + e_c) + lp * e_c
                                    + c_sig * (1.0 + 0.5 * c_mu * lp) * (d2e_c + 2.0 * d1e_c - lp * (lp + 1.0) * e_c))
            A_D[i][rc(3), sl(3)] = e_c + c_sig * (d1o_c + e_c)

        sig = complex(target)
        lu_f, L_b, W_b = [], [None] * M, [None] * M
        for i in range(M):
            Di = A_D[i] - sig * B_D[i]
            if i > 0:
                L_b[i] = A_L[i]
                Di = Di - A_L[i] @ W_b[i - 1]
            lu_i = la.lu_factor(Di, overwrite_a=True, check_finite=False)
            lu_f.append(lu_i)
            if i < M - 1:
                W_b[i] = la.lu_solve(lu_i, A_U[i], check_finite=False)

        def btd_mat(RHS):
            is1 = (RHS.ndim == 1)
            R = RHS[:, None] if is1 else RHS
            Rb = R.reshape((M, nb, R.shape[1]))
            Y = np.empty_like(Rb)
            Y[0] = la.lu_solve(lu_f[0], Rb[0], check_finite=False)
            for i in range(1, M):
                Y[i] = la.lu_solve(lu_f[i], Rb[i] - L_b[i] @ Y[i - 1], check_finite=False)
            X = np.empty_like(Rb)
            X[M - 1] = Y[M - 1]
            for i in range(M - 2, -1, -1):
                X[i] = Y[i] - W_b[i] @ X[i + 1]
            out = X.reshape((self.N_tot, R.shape[1]))
            return out[:, 0] if is1 else out

        d1e_p1 = d1e_c.copy(); d1e_p1[-1] += 1.0
        def apply_VwT(X):
            is1 = (X.ndim == 1)
            Xm = X[:, None] if is1 else X
            Xb = Xm.reshape((M, nf, Nr, Xm.shape[1]))
            res = np.vstack([np.tensordot(d1e_p1, Xb[:, 0, :, :], axes=([0], [1])), Xb[:, 1, -1, :]])
            return res[:, 0] if is1 else res

        def apply_B(v):
            vb = v.reshape((M, nb))
            out = np.empty_like(vb)
            for i in range(M): out[i] = B_D[i] @ vb[i]
            return out.ravel()

        lam_bl = sig
        for it in range(n_iter):
            bc = build_eh_bc_mats(M, lam_bl, Ek, Em, Le, c_mu=c_mu, c_sig=c_sig)
            U_w = np.zeros((self.N_tot, 2 * M), dtype=np.complex128)
            for i in range(M):
                base = i * nb
                U_w[base + rc(0), 0:M] = -bc['K_UU'][i, :]
                U_w[base + rc(0), M:2 * M] = -bc['K_UV'][i, :]
                U_w[base + rc(2), 0:M] = bc['K_FU'][i, :]
                U_w[base + rc(2), M:2 * M] = bc['K_FV'][i, :]
                U_w[base + rc(3), 0:M] = bc['K_GU'][i, :]
                U_w[base + rc(3), M:2 * M] = bc['K_GV'][i, :]
            Z = btd_mat(U_w)
            lu_cap = la.lu_factor(np.eye(2 * M, dtype=np.complex128) + apply_VwT(Z), overwrite_a=True, check_finite=False)
            def full_solve(rhs):
                y = btd_mat(rhs)
                return y - Z @ la.lu_solve(lu_cap, apply_VwT(y), check_finite=False)
            op = spla.LinearOperator((self.N_tot, self.N_tot), matvec=lambda v: full_solve(apply_B(v)), dtype=np.complex128)
            vals, vecs = spla.eigs(op, k=k, which='LM', tol=1e-10)
            lams = sig + 1.0 / vals
            order = np.argsort(np.abs(lams - sig))
            lams, vecs = lams[order], vecs[:, order]
            if it < n_iter - 1:
                lam_bl = lams[0]

        def apply_A(v):
            vb = v.reshape((M, nb))
            out = np.empty_like(vb)
            for i in range(M):
                acc = A_D[i] @ vb[i]
                if i > 0: acc = acc + A_L[i] @ vb[i - 1]
                if i < M - 1: acc = acc + A_U[i] @ vb[i + 1]
                out[i] = acc
            return out.ravel() + U_w @ apply_VwT(v)

        return lams, vecs, bc, apply_A, apply_B

    def diagnostics(self, vec, bc, Ek, Em, Le, c_sig=5e-5, lam=None, N0_sq=0.0, d=0.04, h=0.02):
        arr = vec.reshape((self.M, self.nf, self.Nr))
        U, V, F, G = arr[:, 0, :], arr[:, 1, :], arr[:, 2, :], arr[:, 3, :]
        lp, lt, r = self.l_p, self.l_t, self.r
        F_c, G_c, V_c = F[:, -1], G[:, -1], V[:, -1]
        Up_p_U = (self.D1e[-1, :] @ U.T).ravel() + U[:, -1]
        wt, sin_th, dPp, dPt, Br = bc['wt'], bc['sin_th'], bc['dPp'], bc['dPt'], bc['Br']
        u_th = Up_p_U @ dPp
        u_ph = (-V_c) @ dPt
        b_ph_wall = (-G_c) @ dPt + bc['B_pt'] * u_th + bc['B_pp'] * u_ph
        tau_wall = bc['V_pt'] * u_th + bc['V_pp'] * u_ph
        G_eta = 2.0 * np.pi * np.sum(wt * sin_th * b_ph_wall * Br)
        G_nu = 2.0 * np.pi * np.sum(wt * sin_th * tau_wall)
        brms_l = lp * (lp + 1.0) * np.abs(F_c) / np.sqrt(2.0 * lp + 1.0)
        br_rms = np.sqrt(np.sum(brms_l ** 2))
        br_l1_kore = float(np.sum(brms_l))
        dP_eq = np.array([-l * eval_legendre(l - 1, 0.0) for l in lt])
        uphi_max = np.max(np.abs((-dP_eq) @ V))

        Up, Fp, Gp = (self.D1e @ U.T).T, (self.D1e @ F.T).T, (self.D1o @ G.T).T
        fp = 4.0 * np.pi * lp * (lp + 1.0) / (2.0 * lp + 1.0)
        ft = 4.0 * np.pi * lt * (lt + 1.0) / (2.0 * lt + 1.0)
        ek_p = np.sum(fp[:, None] * ((lp * (lp + 1.0))[:, None] * np.abs(U)**2 + np.abs(r[None, :]*Up + U)**2), axis=0)
        ek_t = np.sum(ft[:, None] * (r[None, :]**2 * np.abs(V)**2), axis=0)
        ek = ek_p + ek_t
        em = (np.sum(fp[:, None] * ((lp * (lp + 1.0))[:, None] * np.abs(F)**2 + np.abs(r[None, :]*Fp + F)**2), axis=0)
              + np.sum(ft[:, None] * (r[None, :]**2 * np.abs(G)**2), axis=0))
        E_kin, E_mag = 0.5 * np.trapezoid(ek, r), 0.5 * np.trapezoid(em, r)
        E_pot = 0.0
        if self.include_thermal and N0_sq > 0.0:
            Th = arr[:, 4, :]
            N2 = N2_profile(r, N0_sq, d=d, h=h)
            pos_n = N2 > 1e-10 * N0_sq
            if np.sum(pos_n) >= 2:
                fth = 4.0 * np.pi / (2.0 * lp + 1.0)
                ep = np.sum(fth[:, None] * np.abs(Th[:, pos_n])**2, axis=0) * (r[pos_n]**3) / (Le * Le * N2[pos_n])
                E_pot = 0.5 * np.trapezoid(ep, r[pos_n])
        E_tot = E_kin + E_mag + E_pot
        mask = r >= 0.95
        f_lay = (0.5 * np.trapezoid(ek[mask], r[mask]) / E_kin) if (E_kin > 0 and np.sum(mask) >= 2) else 0.0
        f_tor = (0.5 * np.trapezoid(ek_t, r) / E_kin) if E_kin > 0 else 0.0

        # Spectral tail ratio (top 20% of harmonic degrees)
        e_l = np.sum(np.abs(arr) ** 2, axis=(1, 2))
        tail = float(np.sum(e_l[int(0.8 * self.M):]) / np.sum(e_l))

        # Dissipation budget (when lam is provided)
        eta_b = Em / Le
        s_wall = ((eta_b / c_sig) * (2.0 * np.pi * np.sum(wt * np.abs(b_ph_wall) ** 2)) / (2.0 * E_tot)) if c_sig > 0 else 0.0
        Fpp = (self.D2e @ F.T).T
        LF = Fpp + (2.0 / r[None, :]) * Fp - (lp * (lp + 1.0))[:, None] / (r[None, :] ** 2) * F
        j2 = (np.sum(ft[:, None] * ((lt * (lt + 1.0))[:, None] * np.abs(G)**2 + np.abs(r[None, :]*Gp + G)**2), axis=0)
              + np.sum(fp[:, None] * (r[None, :]**2 * np.abs(LF)**2), axis=0))
        s_bulk = (eta_b * np.trapezoid(j2, r)) / (2.0 * E_tot)
        s_veh = s_oeh = 0.0
        if Ek > 0.0 and lam is not None:
            th = np.arccos(bc['x'])
            nu_b = Ek / Le
            u_p, u_n = u_th + 1j * u_ph, u_th - 1j * u_ph
            dv = do = 0.0
            for q in range(len(th)):
                rts = exact_bl_roots(th[q], lam, Ek, Em, Le)
                gp, _ = rts['+']; gn, _ = rts['-']
                ap = (Br[q] * gp) / (eta_b * gp * gp - lam)
                an = (Br[q] * gn) / (eta_b * gn * gn - lam)
                dv += 2.0 * np.pi * wt[q] * nu_b * 0.5 * ((abs(gp)**2 / (2.0*gp.real)) * abs(u_p[q])**2 + (abs(gn)**2 / (2.0*gn.real)) * abs(u_n[q])**2)
                do += 2.0 * np.pi * wt[q] * eta_b * 0.5 * ((abs(gp*ap)**2 / (2.0*gp.real)) * abs(u_p[q])**2 + (abs(gn*an)**2 / (2.0*gn.real)) * abs(u_n[q])**2)
            s_veh, s_oeh = dv / (2.0 * E_tot), do / (2.0 * E_tot)

        return dict(
            G_nu_over_br=abs(G_nu) / br_rms,
            G_eta_over_br=abs(G_eta) / br_rms,
            G_eta_kore_L1=2.0 * abs(G_eta) / br_l1_kore,
            br_L1_over_L2=br_l1_kore / br_rms,
            G_nu_over_uphi=abs(G_nu) / uphi_max,
            G_eta_over_uphi=abs(G_eta) / uphi_max,
            br_over_uphi=br_rms / uphi_max,
            E_kin_over_E_mag=E_kin / E_mag if E_mag > 0 else np.inf,
            E_pot_over_E_mag=E_pot / E_mag if E_mag > 0 else 0.0,
            f_lay=f_lay, f_tor=f_tor, tail=tail,
            s_veh=s_veh, s_oeh=s_oeh, s_wall=s_wall, s_bulk=s_bulk,
        )


def pick_ta(ms, lams, vecs, bc, Ek, Em, Le, w_tgt, c_sig=5e-5, ek_min=0.55):
    best = None
    for i in range(len(lams)):
        lam = lams[i]
        if lam.imag < 0.7 or lam.real > 1e-3:
            continue
        d = ms.diagnostics(vecs[:, i], bc, Ek, Em, Le, c_sig=c_sig, lam=lam)
        if ek_min <= d['E_kin_over_E_mag'] <= 1.35:
            if best is None or abs(lam.imag - w_tgt) < abs(best[0].imag - w_tgt):
                best = (lam, vecs[:, i], d)
    return best


# =============================================================================
# VERIFICATION MODULES
# =============================================================================
def run_verification():
    t_start = time.time()
    print("=" * 78)
    print("VERIFICATION SUITE — PC-2189 (PC-002189)")
    print("Low-Ekman-number extrapolation of wave torques in a stratified Earth core")
    print("=" * 78)

    # -------------------------------------------------------------------------
    # MODULE 1: Background B0, Inertial & Magnetic Free-Decay Exact Benchmarks
    # -------------------------------------------------------------------------
    print("\n[Module 1] Background B0 normalization, regularity, and exact benchmarks")
    def b0_sq_int(r):
        w, rwp, _ = w_profile(np.array([r]))
        return ((6.0 * w[0] / r) ** 2 + 6.0 * (rwp[0]) ** 2) * (r ** 2) * (4.0 * np.pi / 5.0)
    I_B0, _ = quad(b0_sq_int, 0.0, 1.0)
    rs = np.linspace(1e-6, 1.0, 5000)
    w_s, rwp_s, _ = w_profile(rs)
    br_ratio = (w_s[-1] / rs[-1]) / np.max(np.abs(w_s / rs))
    # Potential matching at r=1: (r w)' + 2 w = 0 => rwp(1) + 2 w(1) = 0
    pot_err = abs(rwp_s[-1] + 2.0 * w_s[-1])
    # Global Ekman-Hartmann regularity: min_theta |Lambda_c(theta) + 2i cos(theta)| at Lambda=10
    ths = np.linspace(0.0, np.pi, 10001)
    min_eh = np.min(np.abs(10.0 * B0r_cmb(ths) ** 2 + 2j * np.cos(ths)))
    print(f"  int_V |B0|^2 dV = {I_B0:.12f} (exact 1.0)")
    print(f"  B0r(1)/max|B0r| = {br_ratio:.6f} (Seuren Fig 1a: 0.086)")
    print(f"  External-potential matching |(rw)'+2w|_{{r=1}} = {pot_err:.2e}")
    print(f"  min_theta |Lambda_c + 2i cos(theta)| (Lambda=10) = {min_eh:.6f} (equatorial Lambda_c = {10*B0r_cmb(np.pi/2)**2:.6f} > 0)")
    assert abs(I_B0 - 1.0) < 1e-12
    assert abs(br_ratio - 0.08629) < 1e-4
    assert pot_err < 1e-14
    assert min_eh > 0.036

    # Inertial mode & Bessel free-decay benchmark
    s_bm = FullViscousSolver(M=6, domain_edges=[0.0, 0.9, 1.0], domain_Ns=[10, 12], include_thermal=False)
    A_in, B_in = s_bm.assemble(Ek=1e-6, Em=1e-2, Le=1.0, magnetic=False)
    w_in_exact = 2.0 * np.sqrt(3.0 / 7.0)
    lams_in, _ = s_bm.solve(A_in, B_in, 1j * w_in_exact, k=2)
    err_in = abs(lams_in[0].imag - w_in_exact)
    A_fd, B_fd = s_bm.assemble(Ek=1e-2, Em=1.0, Le=1.0, c_mu=0.0, c_sig=0.0, magnetic=False)
    lam_fd_exact = -(4.493409457909064 ** 2)
    lams_fd, _ = s_bm.solve(A_fd, B_fd, lam_fd_exact + 0.01, k=2)
    err_fd = abs(lams_fd[0] - lam_fd_exact)
    print(f"  Inertial mode n=4: computed {lams_in[0].imag:.6f} vs exact inviscid {w_in_exact:.6f} (err={err_in:.2e})")
    print(f"  Free-decay l=1:    computed {lams_fd[0].real:.9f} vs exact {lam_fd_exact:.9f} (err={err_fd:.2e})")
    assert err_in < 1e-3 and err_fd < 1e-10
    print("  [PASS] Module 1")

    # -------------------------------------------------------------------------
    # MODULE 2: Cross-Validation (Full Viscous vs Matched Asymptotic) & Baseline
    # -------------------------------------------------------------------------
    print("\n[Module 2] Full viscous vs matched asymptotic cross-validation & Seuren baseline")
    ms_noT = MatchedSolver(M=48, N_pos=40, include_thermal=False)
    ms_T = MatchedSolver(M=44, N_pos=40, include_thermal=True)

    cv_cases = [
        ("Seuren baseline Ek=2e-9, N0^2=0", 2e-9, 1e-7, 1e-3, 0.0, -0.205 + 1.027j),
        ("Low-Ek neutral  Ek=5e-10, N0^2=0", 5e-10, 1e-7, 1e-3, 0.0, -0.115 + 1.033j),
        ("Stratified      Ek=2e-9, N0^2=1", 2e-9, 1e-7, 1e-3, 1.0, -0.204 + 1.011j),
    ]
    for label, Ek, Em, Le, N0sq, tgt in cv_cases:
        use_T = (N0sq > 0.0)
        dE = np.sqrt(Ek)
        edges = [0.0, 0.85, 0.96, 0.995, 1.0 - 15.0 * dE, 1.0]
        Ns = [14, 10, 10, 10, 12]
        sf = FullViscousSolver(M=44 if use_T else 48, domain_edges=edges, domain_Ns=Ns, include_thermal=use_T)
        Af, Bf = sf.assemble(Ek=Ek, Em=Em, Le=Le, Pr=1.0, N0_sq=N0sq, c_mu=5e-5, c_sig=5e-5)
        lf_all, vf_all = sf.solve(Af, Bf, tgt, k=4)
        hit_f = None
        for i in range(len(lf_all)):
            df = sf.diagnostics(vf_all[:, i], Ek, Le)
            if 0.7 <= df['E_kin_over_E_mag'] <= 1.3 and lf_all[i].imag > 0.8:
                hit_f = (lf_all[i], df); break
        ms_u = ms_T if use_T else ms_noT
        lm_all, vm_all, bc_m, _, _ = ms_u.solve(Ek, Em, Le, tgt, k=4, n_iter=2, N0_sq=N0sq, thermal_diff=use_T)
        hit_m = pick_ta(ms_u, lm_all, vm_all, bc_m, Ek, Em, Le, tgt.imag)
        assert hit_f is not None and hit_m is not None
        lf, df = hit_f; lm, _, dm = hit_m
        dw = 100.0 * abs(lm.imag - lf.imag) / abs(lf.imag)
        ds = 100.0 * abs(lm.real - lf.real) / abs(lf.real)
        dge_u = 100.0 * abs(dm['G_eta_over_uphi'] - df['G_eta_over_uphi']) / df['G_eta_over_uphi']
        dgn_u = 100.0 * abs(dm['G_nu_over_uphi'] - df['G_nu_over_uphi']) / df['G_nu_over_uphi']
        dge = 100.0 * abs(dm['G_eta_over_br'] - df['G_eta_over_br']) / df['G_eta_over_br']
        drat = 100.0 * abs((dm['G_eta_over_br']/dm['G_nu_over_br']) - (df['G_eta_over_br']/df['G_nu_over_br'])) / (df['G_eta_over_br']/df['G_nu_over_br'])
        print(f"  {label:33s}: dw={dw:.2f}%, ds={ds:.2f}%, d(Geta/u)={dge_u:.2f}%, d(Gnu/u)={dgn_u:.2f}%, "
              f"d(Geta/br)={dge:.2f}%, d(Geta/Gnu)={drat:.2f}% (lam_m={lm.real:+.5f}{lm.imag:+.5f}j)")
        assert dw < 0.3 and ds < 3.5 and dge_u < 2.0 and dgn_u < 2.0 and dge < 4.5 and drat < 0.6
        if label.startswith("Seuren baseline"):
            # Verify reproduction of Seuren et al. (2025) omega=1.027, sigma=-0.205
            assert abs(lm.imag - 1.027) < 0.002 and abs(lm.real - (-0.205)) < 0.003
    print("  [PASS] Module 2")

    # -------------------------------------------------------------------------
    # MODULE 3: TA Wave Extrapolation (Path I, Path II, Path III, 1D Integrals)
    # -------------------------------------------------------------------------
    print("\n[Module 3] TA wave extrapolation: Path I (pure Ek), Path II (Seuren->Earth), Path III (c_sig)")
    ms = MatchedSolver(M=48, N_pos=38, include_thermal=False)

    # Path I: Ek = 2e-9 -> 1e-15 -> 0 at fixed Em=1e-7, Le=1e-3
    p1 = {}
    p1_full = {}
    for Ek in [2e-9, 1e-12, 1e-15, 0.0]:
        lams, vecs, bc, appA, appB = ms.solve(Ek, 1e-7, 1e-3, -0.15 + 1.03j, k=6, n_iter=2 if Ek >= 1e-10 else 1)
        lam, v, d = pick_ta(ms, lams, vecs, bc, Ek, 1e-7, 1e-3, 1.03)
        res = np.linalg.norm(appA(v) - lam * appB(v)) / np.linalg.norm(appB(v))
        p1[Ek] = (lam, d)
        p1_full[Ek] = (lam, v, bc, d, res)
        print(f"  Path I  Ek={Ek:7.1e}: w={lam.imag:.5f} s={lam.real:+.5f} | "
              f"Geta/br={d['G_eta_over_br']:6.2f} Geta/u={d['G_eta_over_uphi']:.5f} Gnu/u={d['G_nu_over_uphi']:.3e} | "
              f"br/u={d['br_over_uphi']:.3e}")
    # Verify Ekman-pumping b_r inflation at Ek=2e-9 (~4.6x) and Geta/u invariance (<6%)
    ek_br_inflation = p1[2e-9][1]['br_over_uphi'] / p1[0.0][1]['br_over_uphi']
    print(f"  -> Ekman-pumping b_r(CMB) inflation at Ek=2e-9 vs Ek=0: {ek_br_inflation:.2f}x")
    assert 4.2 < ek_br_inflation < 5.0
    assert abs(p1[2e-9][1]['G_eta_over_uphi'] / p1[0.0][1]['G_eta_over_uphi'] - 1.0) < 0.07
    # Exact Ek^{1/2} scaling of Gnu/u
    gnu_ratio = (p1[1e-12][1]['G_nu_over_uphi'] / p1[1e-15][1]['G_nu_over_uphi']) / np.sqrt(1e-12 / 1e-15)
    assert abs(gnu_ratio - 1.0) < 0.02

    # Path II: Constant-Lambda=10 Seuren (eps=0) -> Earth (eps=1)
    p2 = {}
    for eps in [0.0, 0.4, 0.8, 1.0]:
        Le = 10.0 ** (-3.0 - eps)
        Em = 10.0 ** (-7.0 - 2.0 * eps)
        Ek = 2e-9 * (5e-7 ** eps)
        if eps == 0.0:
            lam, v, bc, d, res = p1_full[2e-9]
        else:
            lams, vecs, bc, appA, appB = ms.solve(Ek, Em, Le, -0.15 + 1.035j, k=8, n_iter=1)
            lam, v, d = pick_ta(ms, lams, vecs, bc, Ek, Em, Le, 1.035)
            res = np.linalg.norm(appA(v) - lam * appB(v)) / np.linalg.norm(appB(v))
        p2[eps] = (lam, v, bc, d)
        print(f"  Path II eps={eps:.1f} (Ek={Ek:.1e},Lu={Le/Em:.1e}): w={lam.imag:.5f} s={lam.real:+.5f} "
              f"Q={abs(lam.imag)/(2*abs(lam.real)):.2f} res={res:.1e} | Geta/br={d['G_eta_over_br']:6.1f} "
              f"Gnu/br={d['G_nu_over_br']:5.2f} Geta/u={d['G_eta_over_uphi']:.5f} | "
              f"s_EH={d['s_veh']+d['s_oeh']:.4f} s_wall={d['s_wall']:.4f} s_bulk={d['s_bulk']:.4f}")
        assert res < 1e-7

    # Verify non-monotonic U-shaped damping crossover & mantle-dominated Earth dissipation (>95%)
    assert abs(p2[0.4][0].real) < 0.5 * abs(p2[0.0][0].real)
    assert abs(p2[1.0][0].real) > 2.0 * abs(p2[0.4][0].real)
    wall_frac_earth = p2[1.0][3]['s_wall'] / abs(p2[1.0][0].real)
    eh_frac_seuren = (p2[0.0][3]['s_veh'] + p2[0.0][3]['s_oeh']) / abs(p2[0.0][0].real)
    print(f"  -> Dissipation channel flip: Seuren EH={100*eh_frac_seuren:.1f}%, Earth mantle-wall={100*wall_frac_earth:.1f}%")
    assert eh_frac_seuren > 0.80 and wall_frac_earth > 0.95

    # Verify Le^{-3/2} scaling of Geta/br and Ek^{1/2} Le^{-3/2} scaling of Gnu/br on eps=0.8->1.0
    r_ge = p2[1.0][3]['G_eta_over_br'] / p2[0.8][3]['G_eta_over_br']
    r_gn = p2[1.0][3]['G_nu_over_br'] / p2[0.8][3]['G_nu_over_br']
    exp_ge = 10.0 ** (0.3)                      # Le^{-3/2} for d_eps=0.2 => 1.9953
    exp_gn = (5e-7 ** 0.1) * (10.0 ** 0.3)      # Ek^{1/2} Le^{-3/2}      => 0.4677
    print(f"  -> Asymptotic scaling check (eps 0.8->1.0): Geta/br ratio={r_ge:.3f} (theory {exp_ge:.3f}), "
          f"Gnu/br ratio={r_gn:.3f} (theory {exp_gn:.3f})")
    assert abs(r_ge / exp_ge - 1.0) < 0.05 and abs(r_gn / exp_gn - 1.0) < 0.05

    # Verify 1D analytical leading-order torque integrals vs 2D Earth TA mode
    lamE, vE, bcE, dE_m = p2[1.0]
    arrE = vE.reshape((ms.M, ms.nf, ms.Nr))
    u_ph_E = (-arrE[:, 1, -1]) @ bcE['dPt']
    dP_eq = np.array([-l * eval_legendre(l - 1, 0.0) for l in ms.l_t])
    u_max_E = np.max(np.abs((-dP_eq) @ arrE[:, 1, :]))
    G_eta_1D = abs(-5e-5 * 1e5 * 2.0 * np.pi * np.sum(bcE['wt'] * bcE['sin_th'] * (bcE['Br'] ** 2) * u_ph_E)) / u_max_E
    thE = np.arccos(bcE['x'])
    Lam_cE = 10.0 * bcE['Br'] ** 2
    G_nu_1D_EH = abs((np.sqrt(1e-15) / 1e-4) * 2.0 * np.pi * np.sum(bcE['wt'] * bcE['sin_th'] * np.sqrt(Lam_cE + 2j * np.cos(thE)).real * u_ph_E)) / u_max_E
    G_nu_1D_EK = abs((np.sqrt(1e-15) / 1e-4) * 2.0 * np.pi * np.sum(bcE['wt'] * bcE['sin_th'] * np.sqrt(2j * np.cos(thE)).real * u_ph_E)) / u_max_E
    hart_enh = (G_nu_1D_EH / G_nu_1D_EK - 1.0) * 100.0
    print(f"  -> 1D analytic vs 2D Earth TA: Geta ratio={G_eta_1D/dE_m['G_eta_over_uphi']:.4f}, "
          f"Gnu ratio={G_nu_1D_EH/dE_m['G_nu_over_uphi']:.4f}, Hartmann enhancement={hart_enh:+.2f}%")
    assert abs(G_eta_1D / dE_m['G_eta_over_uphi'] - 1.0) < 0.02
    assert abs(G_nu_1D_EH / dE_m['G_nu_over_uphi'] - 1.0) < 0.01

    # Path III: c_sig sweep (insulating -> Earth -> Schaeffer-Jault Q>1 shifted branch)
    for c_sig, tgt in [(0.0, -0.003 + 1.035j), (1e-4, -0.31 + 1.06j), (5e-4, -0.30 + 1.56j)]:
        lams, vecs, bc, _, _ = ms.solve(1e-15, 1e-9, 1e-4, tgt, k=8, n_iter=1, c_mu=c_sig, c_sig=c_sig)
        lam, _, d = pick_ta(ms, lams, vecs, bc, 1e-15, 1e-9, 1e-4, tgt.imag, c_sig=c_sig)
        print(f"  Path III c_sig={c_sig:.1e} (Q_eq={c_sig*1e5*abs(B0r_cmb(np.pi/2)):.2f}): "
              f"w={lam.imag:.5f} s={lam.real:+.5f} Q={abs(lam.imag)/(2*abs(lam.real)):.2f} Geta/u={d['G_eta_over_uphi']:.4e}")
        if c_sig == 0.0:
            assert abs(lam.real) < 0.005 and d['G_eta_over_uphi'] < 1e-14
        elif c_sig == 5e-4:
            assert lam.imag > 1.50  # R < 0 shifted standing-wave branch!
    print("  [PASS] Module 3")

    # -------------------------------------------------------------------------
    # MODULE 4: Magnetostrophic Similarity Theorem & Taylor-State Torque Suppression
    # -------------------------------------------------------------------------
    print("\n[Module 4] Magnetostrophic Similarity, Exact L_z Balance & Earth Neutral Slow MC Modes")
    # Exact rescaling: fixed Lambda=10 across Le = 1e-3, 1e-4, 1e-5 (Ek=0 inviscid limit & Ek=1e-15)
    ms_sim = MatchedSolver(M=48, N_pos=38, include_thermal=False)
    sim_res = {}
    for Le in [1e-3, 1e-4, 1e-5]:
        Em = Le * Le / 10.0
        tgt = (-0.1316 + 0.1466j) * (Le / 1e-3)
        lams_k, vecs_k, bc_k, _, _ = ms_sim.solve(0.0, Em, Le, tgt, k=4, n_iter=1)
        lam_k, v_k = lams_k[0], vecs_k[:, 0]
        dk = ms_sim.diagnostics(v_k, bc_k, 0.0, Em, Le, lam=lam_k)
        arr_k = v_k.reshape((ms_sim.M, ms_sim.nf, ms_sim.Nr))
        Lz = (8.0 * np.pi / 3.0) * np.trapezoid((ms_sim.r ** 3) * arr_k[0, 1, :], ms_sim.r)
        F_c = arr_k[:, 2, -1]; lp = ms_sim.l_p
        br_k = np.sqrt(np.sum((lp * (lp + 1.0)) ** 2 * np.abs(F_c) ** 2 / (2.0 * lp + 1.0)))
        lz_bal = abs(lam_k * Lz) / (dk['G_eta_over_br'] * br_k)
        sim_res[Le] = (lam_k, dk, lz_bal)
        print(f"  Le={Le:.0e} (Lam=10, Ek=0): lam/Le={lam_k.real/Le:+.5f}{lam_k.imag/Le:+.5f}j, "
              f"Q={abs(lam_k.imag)/(2*abs(lam_k.real)):.3f}, Geta/br={dk['G_eta_over_br']:.3e}, "
              f"|lam*Lz|/|Geta|={lz_bal:.4f}, tail={dk['tail']:.1e}")
        assert dk['tail'] < 1e-8
    # Verify exact eigenvalue invariance lam/Le to <0.1%, Lz conservation, and Le^2 Taylor-locking suppression
    lam_hat_s, lam_hat_e, lam_hat_u = sim_res[1e-3][0]/1e-3, sim_res[1e-4][0]/1e-4, sim_res[1e-5][0]/1e-5
    assert abs(lam_hat_s - lam_hat_e) / abs(lam_hat_e) < 1e-3
    assert abs(lam_hat_e - lam_hat_u) / abs(lam_hat_u) < 2e-4
    assert abs(sim_res[1e-3][2] - 1.0) < 0.01 and abs(sim_res[1e-4][2] - 1.0) < 0.01
    # Verify mantle-locked Taylor-state Le^2 suppression from Le=1e-4 to Le=1e-5 (~100x)
    supp_ratio = sim_res[1e-4][1]['G_eta_over_br'] / sim_res[1e-5][1]['G_eta_over_br']
    print(f"  -> Eigenvalue similarity rel diff (Le=1e-3->1e-4): {abs(lam_hat_s-lam_hat_e)/abs(lam_hat_e):.2e}; "
          f"Taylor-locking Geta/br drop (Le=1e-4->1e-5): {supp_ratio:.1f}x (O(Le^2) ~ 100x)")
    assert 60.0 < supp_ratio < 140.0
    de = sim_res[1e-4][1]

    # High-res (M=80, L=160, N=50) decadal neutral slow MC modes at Earth core (omega ~ 0.145, 0.345)
    ms_mc = MatchedSolver(M=80, N_pos=50, include_thermal=False)
    mc_band_max = {}
    for bkey, tgt in [('low', -0.10 + 0.145j), ('mid', -0.23 + 0.345j)]:
        lams_m, vecs_m, bc_m, _, _ = ms_mc.solve(1e-15, 1e-9, 1e-4, tgt, k=4, n_iter=1)
        bmax = 0.0
        for i in range(len(lams_m)):
            d = ms_mc.diagnostics(vecs_m[:, i], bc_m, 1e-15, 1e-9, 1e-4, lam=lams_m[i])
            Q = abs(lams_m[i].imag) / (2.0 * abs(lams_m[i].real))
            if d['tail'] < 1e-2:
                bmax = max(bmax, d['G_eta_over_br'])
                assert Q < 1.0  # All converged Earth-core neutral slow MC modes remain overdamped!
        mc_band_max[bkey] = bmax
        d0 = ms_mc.diagnostics(vecs_m[:, 0], bc_m, 1e-15, 1e-9, 1e-4, lam=lams_m[0])
        print(f"  Earth neutral MC near w={tgt.imag:.3f}: lam={lams_m[0].real:+.5f}{lams_m[0].imag:+.5f}j, "
              f"Q={abs(lams_m[0].imag)/(2*abs(lams_m[0].real)):.2f}, tail={d0['tail']:.1e}, "
              f"Geta/br={d0['G_eta_over_br']:.3e} (band max={bmax:.3e})")
    mc_global_max = max(mc_band_max['low'], mc_band_max['mid'], de['G_eta_over_br'])
    assert mc_band_max['low'] < 1e-3 and mc_band_max['mid'] < 5e-5
    print("  [PASS] Module 4")

    # -------------------------------------------------------------------------
    # MODULE 5: Weak-Stratification EM Torque Enhancement at Earth's Core
    # -------------------------------------------------------------------------
    print("\n[Module 5] Weak-stratification EM torque: Stratified TA waves & Layer-trapped MAC waves")
    # 5a. Stratified TA wave at Earth core (N0^2 = 0 vs 0.10 vs 1.0)
    ms_sT = MatchedSolver(M=44, N_pos=40, include_thermal=True)
    ta_earth = {}
    for N0sq in [0.0, 0.10, 1.0]:
        lams, vecs, bc, _, _ = ms_sT.solve(1e-15, 1e-9, 1e-4, -0.145 + 1.038j, k=12, n_iter=1, N0_sq=N0sq, thermal_diff=False)
        cands = []
        for i, lam in enumerate(lams):
            if 0.90 < lam.imag < 1.15 and lam.real < 0:
                d = ms_sT.diagnostics(vecs[:, i], bc, 1e-15, 1e-9, 1e-4, lam=lam, N0_sq=N0sq)
                cands.append((d['E_kin_over_E_mag'], lam, d))
        assert len(cands) > 0
        cands.sort(key=lambda x: x[0], reverse=True)
        _, lam, d = cands[0]
        ta_earth[N0sq] = (lam, d)
        print(f"  Earth TA (n=1) N0^2={N0sq:4.2f}: w={lam.imag:.5f} s={lam.real:+.5f} | "
              f"Geta/br={d['G_eta_over_br']:6.2f} Geta/u={d['G_eta_over_uphi']:.5f} "
              f"Ekin/Em={d['E_kin_over_E_mag']:.3f} Epot/Em={d['E_pot_over_E_mag']:.3f}")
    # Verify TA Geta/u stays within 15% while Geta/br drops >10x at N0^2=1.0 due to TA-MAC baroclinic b_r
    assert abs(ta_earth[1.0][1]['G_eta_over_uphi'] / ta_earth[0.0][1]['G_eta_over_uphi'] - 1.0) < 0.15
    assert ta_earth[0.0][1]['G_eta_over_br'] / ta_earth[1.0][1]['G_eta_over_br'] > 10.0

    # 5b. Converged Earth-core layer-trapped MAC modes at ultra-weak & weak stratification (N0^2 = 0.01, 0.10, 0.36)
    ms_mac = MatchedSolver(M=80, N_pos=56, include_thermal=True)
    mac_checks = [
        (0.01, -0.105 + 0.390j),  # Ultra-weak N0^2=0.01 (no effect at Seuren; Q>1 MAC at Earth!)
        (0.10, -0.0434 + 0.1061j),  # Weak N0^2=0.10, decadal ~183 yr, huge Geta/br ~ 1.1
        (0.36, -0.070 + 0.203j),  # Weak N0^2=0.36 (Seuren N0=0.6), decadal ~96 yr, Q=1.46, Geta/br ~ 0.89
    ]
    mac_results = {}
    for N0sq, tgt in mac_checks:
        lams, vecs, bc, appA, appB = ms_mac.solve(1e-15, 1e-9, 1e-4, tgt, k=6, n_iter=1, N0_sq=N0sq, thermal_diff=False)
        best = None
        for i in range(len(lams)):
            lam = lams[i]
            if lam.imag < 0.05 or lam.real > 0:
                continue
            d = ms_mac.diagnostics(vecs[:, i], bc, 1e-15, 1e-9, 1e-4, lam=lam, N0_sq=N0sq)
            Q = abs(lam.imag) / (2.0 * abs(lam.real))
            if d['tail'] < 2e-2 and d['f_lay'] > 0.65 and Q > 1.0:
                if best is None or d['G_eta_over_br'] > best[2]['G_eta_over_br']:
                    best = (lam, vecs[:, i], d, Q)
        assert best is not None, f"Failed to find converged Q>1 MAC mode at N0^2={N0sq}"
        lam, v, d, Q = best
        mac_results[N0sq] = (lam, d, Q)
        ref_freq = mc_band_max['mid'] if lam.imag > 0.25 else mc_band_max['low']
        enh_vs_freq = d['G_eta_over_br'] / ref_freq
        enh_vs_glob = d['G_eta_over_br'] / mc_global_max
        bulk_frac = d['s_bulk'] / abs(lam.real)
        print(f"  Earth MAC N0^2={N0sq:4.2f}: w={lam.imag:.4f} s={lam.real:+.4f} Q={Q:.2f} tail={d['tail']:.1e} "
              f"f_lay={d['f_lay']:.2f} Epot/Emag={d['E_pot_over_E_mag']:.2f} s_bulk/|s|={bulk_frac:.2f} | "
              f"Geta/br={d['G_eta_over_br']:.3e} Geta/u={d['G_eta_over_uphi']:.3e} | "
              f"enh={enh_vs_freq:.0f}x (matched-w), {enh_vs_glob:.0f}x (vs max MC)")
        assert enh_vs_freq > 1000.0 and enh_vs_glob > 50.0
        assert d['s_wall'] < 0.05 * abs(lam.real) and bulk_frac > 0.90  # MAC damping is >90% internal layer ohmic!

    # 5c. Prandtl / Schmidt invariance at Earth's core (Pr=1 thermal vs Pr=100 compositional vs adiabatic)
    l_p1, v_p1, bc_p1, _, _ = ms_sT.solve(1e-15, 1e-9, 1e-4, -0.05 + 0.155j, k=2, n_iter=1, Pr=1.0, N0_sq=0.10, thermal_diff=True)
    l_p100, v_p100, bc_p100, _, _ = ms_sT.solve(1e-15, 1e-9, 1e-4, -0.05 + 0.155j, k=2, n_iter=1, Pr=100.0, N0_sq=0.10, thermal_diff=True)
    pr_diff = abs(l_p1[0] - l_p100[0]) / abs(l_p1[0])
    print(f"  Prandtl invariance at Earth core (Pr=1 vs Pr=100): rel diff = {pr_diff:.2e}")
    assert pr_diff < 1e-4
    print("  [PASS] Module 5")

    # -------------------------------------------------------------------------
    # MODULE 6: Dimensional Torques (N m) & Length-of-Day Variations (Delta LOD)
    # -------------------------------------------------------------------------
    print("\n[Module 6] Dimensional torques & Delta-LOD estimates (Seuren Appendix A)")
    scale_60nT = (B0_DIM * 60e-9 / MU0) * (R_CORE ** 3)
    scale_100nT = (B0_DIM * 100e-9 / MU0) * (R_CORE ** 3)
    u_04_nd = (0.4e3 / SEC_PER_YR) / V_A

    # Seuren baseline reconciliation: physical L2 RMS vs Kore spin_doctor.py L1 sum + m=0 factor of 2
    ge_s_phys = p2[0.0][3]['G_eta_over_br'] * scale_60nT
    ge_s_kore = p2[0.0][3]['G_eta_kore_L1'] * scale_60nT
    dlod_s_phys = dlod_ms(ge_s_phys, p2[0.0][0].imag)
    dlod_s_kore = dlod_ms(ge_s_kore, p2[0.0][0].imag)
    print(f"  Seuren TA (60 nT, physical L2 RMS): G_eta={ge_s_phys:.3e} Nm, dLOD={dlod_s_phys:.3f} ms")
    print(f"  Seuren TA (60 nT, Kore 2/L1 sum, L1/L2={p2[0.0][3]['br_L1_over_L2']:.2f}): "
          f"G_eta={ge_s_kore:.3e} Nm, dLOD={dlod_s_kore:.3f} ms (published: ~3e16 Nm, ~0.05 ms)")
    assert 2.2e16 < ge_s_kore < 3.4e16 and 4.8e16 < ge_s_phys < 5.8e16

    # Earth TA at fixed u_phi = 0.4 km/yr
    ge_e_u = GAMMA_0 * u_04_nd * p2[1.0][3]['G_eta_over_uphi']
    gn_e_u = GAMMA_0 * u_04_nd * p2[1.0][3]['G_nu_over_uphi']
    print(f"  Earth  TA (0.4 km/yr): G_eta={ge_e_u:.3e} Nm (dLOD={dlod_ms(ge_e_u, p2[1.0][0].imag):.4f} ms), "
          f"G_nu={gn_e_u:.3e} Nm (dLOD={dlod_ms(gn_e_u, p2[1.0][0].imag)*1e3:.3f} us)")
    # Earth neutral slow MC vs weakly stratified MAC at 100 nT (directly from computed modes!)
    ge_mc_100 = de['G_eta_over_br'] * scale_100nT
    lam_mac01, d_mac01, _ = mac_results[0.10]
    ge_mac_100 = d_mac01['G_eta_over_br'] * scale_100nT
    print(f"  Earth neutral MC  (100 nT, w={sim_res[1e-4][0].imag:.4f}): G_eta={ge_mc_100:.2e} Nm (dLOD={dlod_ms(ge_mc_100, sim_res[1e-4][0].imag)*1e3:.2f} us)")
    print(f"  Earth weak MAC    (100 nT, w={lam_mac01.imag:.4f}): G_eta={ge_mac_100:.2e} Nm (dLOD={dlod_ms(ge_mac_100, lam_mac01.imag):.3f} ms)")
    assert dlod_ms(ge_mac_100, lam_mac01.imag) > 0.15  # Exceeds 0.15 ms (approaching observable decadal LOD!)
    print("  [PASS] Module 6")

    dt_tot = time.time() - t_start
    print("\n" + "=" * 78)
    print(f"ALL 6 VERIFICATION MODULES PASSED CLEANLY in {dt_tot:.1f} s!")
    print("=" * 78)


if __name__ == '__main__':
    run_verification()
