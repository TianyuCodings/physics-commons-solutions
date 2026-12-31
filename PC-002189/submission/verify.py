#!/usr/bin/env python3
"""
Self-contained verification script for Physics Commons PC-2189 (PC-002189):
  "Low-Ekman-number extrapolation of wave torques in a stratified model of
   Earth's core" (extending Seuren et al., GJI 244(1), 2026 / arXiv:2510.23361).

Uses ONLY Python standard library, numpy, and scipy (no network access).
Reproduces and asserts every numerical benchmark, analytical scaling law,
cross-validation, converged similarity / O(Le^2) test, documented neutral
slow-MC spectrum sweep, baseline vs. Earth-core MAC enhancement comparison,
and MAC resolution series reported in SOLUTION.md and CHANGES.md.
"""

import os
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"

import sys
import time
import math
import multiprocessing
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import scipy.linalg as la
import scipy.sparse as sp
import scipy.sparse.linalg as spla
from scipy.integrate import quad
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
# 3. Spectral Discretization, Exact Quadrature & Angular Couplings (m=0, ES)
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


def clenshaw_curtis_pos(N_pos):
    """Exact Clenshaw-Curtis weights on positive half-grid of 2*N_pos Lobatto nodes on [-1,1]."""
    N_tot = 2 * N_pos
    n = N_tot - 1
    theta = np.pi * np.arange(N_tot) / n
    w = np.zeros(N_tot)
    ii = np.arange(1, n)
    v = np.ones(n - 1)
    if n % 2 == 0:
        w[0] = 1.0 / (n * n - 1)
        w[n] = w[0]
        for k in range(1, n // 2):
            v -= 2.0 * np.cos(2 * k * theta[ii]) / (4 * k * k - 1)
        v -= np.cos(n * theta[ii]) / (n * n - 1)
    else:
        w[0] = 1.0 / (n * n)
        w[n] = w[0]
        for k in range(1, (n - 1) // 2 + 1):
            v -= 2.0 * np.cos(2 * k * theta[ii]) / (4 * k * k - 1)
    w[ii] = 2.0 * v / n
    return w[::-1][N_pos:]


def cheb_rad_tail(arr):
    """Fraction of radial Chebyshev energy in top 20% of radial degrees across all fields."""
    nf = arr.shape[1]
    parities = [1, -1, 1, -1, 1][:nf]
    N_tot = 2 * arr.shape[2]
    tot_e = 0.0
    top_e = 0.0
    for f in range(nf):
        sub = arr[:, f, :]
        full = np.concatenate([parities[f] * sub[:, ::-1], sub], axis=1)
        ext = np.concatenate([full, full[:, -2:0:-1]], axis=1)
        c = np.fft.fft(ext, axis=1)[:, :N_tot] / (N_tot - 1)
        c[:, 0] *= 0.5
        c[:, -1] *= 0.5
        e = np.sum(np.abs(c) ** 2, axis=0)
        tot_e += float(np.sum(e))
        top_e += float(np.sum(e[int(0.8 * N_tot):]))
    return top_e / (tot_e + 1e-300)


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
        rng = np.random.default_rng(12345)
        v0 = rng.standard_normal(A.shape[0]) + 1j * rng.standard_normal(A.shape[0])
        vals, vecs = spla.eigs(op, k=k, which='LM', tol=1e-10, v0=v0)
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
        self.w_cc = clenshaw_curtis_pos(N_pos)

    def solve(self, Ek, Em, Le, target, k=6, n_iter=1, Pr=1.0, N0_sq=0.0,
              d=0.04, h=0.02, c_mu=5e-5, c_sig=5e-5, thermal_diff=False, eigs_tol=None):
        """Exact shift-invert eigensolver using 4-field Schur reduction of Theta
        (exact to machine precision for both adiabatic and diffusive stratification),
        sparse 6-subblock off-diagonal operators, and rank-2M Woodbury BC update."""
        M, Nr, nf = self.M, self.Nr, self.nf
        nb4 = 4 * Nr
        N4 = M * nb4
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

        # Precompute reusable radial operators for off-diagonal & diagonal blocks
        op_c1 = inv_r[:, None] * (D1e @ np.diag(L2w))
        op_c3a = (L2w * inv_r)[:, None] * Dp1_e
        op_rwp_inv = np.diag(rwp * inv_r)
        op_6w_Dp1o = (6.0 * w * inv_r)[:, None] * Dp1_o
        op_6w_Dp1e = (6.0 * w * inv_r)[:, None] * Dp1_e
        op_gv_th = inv_r[:, None] * (D1o @ np.diag(6.0 * w))
        inv_r_diag = np.diag(inv_r)
        D1e_6w_Leven = [inv_r[:, None] * (D1e @ (6.0 * w[:, None] * L_even[j])) for j in range(M)]
        rwp_inv_Leven = [(rwp * inv_r)[:, None] * L_even[j] for j in range(M)]

        def build_6blocks(i, j):
            """Build the 6 nonzero (Nr x Nr) subblocks for (i, j) coupling:
            (0,1), (0,2), (1,0), (1,3), (2,0), (3,1)."""
            b01 = np.zeros((Nr, Nr))
            cth, cr = ang['C_WV_th'][i, j], ang['C_WV_r'][i, j]
            if cth != 0.0 or cr != 0.0:
                b01[:Nr - 1, :] = (-cor_fac * (cth * Dp1_o + cr * inv_r_diag))[:Nr - 1, :]

            b02 = np.zeros((Nr, Nr))
            c1, c2, c3 = ang['P_th_dP2_Pp'][i, j], ang['P_th_P2_dPp'][i, j], ang['P_r_dP2_dPp'][i, j]
            if c1 != 0.0 or c2 != 0.0 or c3 != 0.0:
                op = np.zeros((Nr, Nr))
                if c1 != 0.0: op += c1 * op_c1
                if c2 != 0.0: op += c2 * D1e_6w_Leven[j]
                if c3 != 0.0: op -= c3 * (op_c3a + rwp_inv_Leven[j])
                b02[:Nr - 1, :] = op[:Nr - 1, :]

            b10 = np.zeros((Nr, Nr))
            cdr, cr2 = ang['C_VU_dr'][i, j], ang['C_VU_r'][i, j]
            if cdr != 0.0 or cr2 != 0.0:
                b10 = -cor_fac * (cdr * Dp1_e + cr2 * inv_r_diag)

            b13 = np.zeros((Nr, Nr))
            cjr, cjth = ang['L_VG_jr'][i, j], ang['L_VG_jth'][i, j]
            if cjr != 0.0 or cjth != 0.0:
                b13 = cjr * op_rwp_inv + cjth * op_6w_Dp1o

            b20 = np.zeros((Nr, Nr))
            cur, cuth = ang['I_FU_ur'][i, j], ang['I_FU_uth'][i, j]
            if cur != 0.0 or cuth != 0.0:
                b20[:Nr - 1, :] = (cur * op_rwp_inv + cuth * op_6w_Dp1e)[:Nr - 1, :]

            b31 = np.zeros((Nr, Nr))
            cgth, cgr = ang['I_GV_th'][i, j], ang['I_GV_r'][i, j]
            if cgth != 0.0 or cgr != 0.0:
                b31[:Nr - 1, :] = (-cgth * op_gv_th + cgr * op_rwp_inv)[:Nr - 1, :]

            return (b01, b02, b10, b13, b20, b31)

        def mul_6blocks(blks, X):
            """Multiply real 6-subblock operator by real/complex array X of shape (4*Nr,) or (4*Nr, ncols)."""
            b01, b02, b10, b13, b20, b31 = blks
            s0, s1, s2, s3 = slice(0, Nr), slice(Nr, 2 * Nr), slice(2 * Nr, 3 * Nr), slice(3 * Nr, 4 * Nr)
            out = np.empty_like(X)
            if np.iscomplexobj(X) and X.ndim == 2:
                Xr = np.ascontiguousarray(X.real)
                Xi = np.ascontiguousarray(X.imag)
                out[s0] = (b01 @ Xr[s1] + b02 @ Xr[s2]) + 1j * (b01 @ Xi[s1] + b02 @ Xi[s2])
                out[s1] = (b10 @ Xr[s0] + b13 @ Xr[s3]) + 1j * (b10 @ Xi[s0] + b13 @ Xi[s3])
                out[s2] = (b20 @ Xr[s0]) + 1j * (b20 @ Xi[s0])
                out[s3] = (b31 @ Xr[s1]) + 1j * (b31 @ Xi[s1])
            else:
                out[s0] = b01 @ X[s1] + b02 @ X[s2]
                out[s1] = b10 @ X[s0] + b13 @ X[s3]
                out[s2] = b20 @ X[s0]
                out[s3] = b31 @ X[s1]
            return out

        sl = lambda f: slice(f * Nr, (f + 1) * Nr)
        sli = lambda f: slice(f * Nr, (f + 1) * Nr - 1)
        rc = lambda f: (f + 1) * Nr - 1
        isl = slice(0, Nr - 1)
        Ir = np.eye(Nr)
        e_c = np.zeros(Nr); e_c[-1] = 1.0
        d1e_c, d2e_c, d1o_c = D1e[-1, :], D2e[-1, :], D1o[-1, :]

        # Assemble 4-field real diagonal blocks A_D4 and compact 6-subblock A_L6, A_U6
        A_D4 = [np.zeros((nb4, nb4), dtype=np.float64) for _ in range(M)]
        A_L6 = [None] * M
        A_U6 = [None] * M
        for i in range(M):
            lp = self.l_p[i]
            A_D4[i][sli(2), sl(2)] = eta_b * L_even[i][isl, :]
            A_D4[i][sli(3), sl(3)] = eta_b * L_odd[i][isl, :]
            d01, d02, d10, d13, d20, d31 = build_6blocks(i, i)
            A_D4[i][sl(0), sl(1)] = d01
            A_D4[i][sl(0), sl(2)] = d02
            A_D4[i][sl(1), sl(0)] = d10
            A_D4[i][sl(1), sl(3)] = d13
            A_D4[i][sl(2), sl(0)] = d20
            A_D4[i][sl(3), sl(1)] = d31
            A_D4[i][rc(0), sl(0)] = e_c
            A_D4[i][rc(2), sl(2)] = ((1.0 + c_mu * lp) * (d1e_c + e_c) + lp * e_c
                                     + c_sig * (1.0 + 0.5 * c_mu * lp) * (d2e_c + 2.0 * d1e_c - lp * (lp + 1.0) * e_c))
            A_D4[i][rc(3), sl(3)] = e_c + c_sig * (d1o_c + e_c)
            if i > 0:
                A_L6[i] = build_6blocks(i, i - 1)
            if i < M - 1:
                A_U6[i] = build_6blocks(i, i + 1)

        sig = complex(target)

        # Precompute exact Theta Schur-complement operators (if include_thermal)
        c_th = [-(lp * (lp + 1.0)) * (N2 * inv_r) for lp in self.l_p]
        lu_th = None
        S_th = None
        if self.include_thermal and kap_b > 0.0:
            lu_th = []
            S_th = [] if N0_sq != 0.0 else None
            for i in range(M):
                M44 = np.zeros((Nr, Nr), dtype=np.complex128)
                M44[isl, :] = kap_b * L_even[i][isl, :] - sig * Ir[isl, :]
                M44[-1, :] = d1e_c
                lu_t = la.lu_factor(M44, overwrite_a=True, check_finite=False)
                lu_th.append(lu_t)
                if N0_sq != 0.0:
                    M40 = np.zeros((Nr, Nr), dtype=np.complex128)
                    M40[isl, isl] = np.diag(c_th[i][:Nr - 1])
                    S_th.append(la.lu_solve(lu_t, M40, check_finite=False))

        # 4-field block-tridiagonal LU factorization with exact Theta Schur term
        lu_f, W_b = [], [None] * M
        Ui_buf = np.zeros((nb4, nb4), dtype=np.complex128)
        idx_i = np.arange(Nr - 1)
        for i in range(M):
            Di = A_D4[i].astype(np.complex128)
            Di[sli(0), sl(0)] += sig * L_even[i][isl, :]
            Di[sl(1), sl(1)] -= sig * Ir
            Di[idx_i + 2 * Nr, idx_i + 2 * Nr] -= sig
            Di[idx_i + 3 * Nr, idx_i + 3 * Nr] -= sig
            if self.include_thermal and N0_sq != 0.0:
                if kap_b > 0.0:
                    Di[sli(0), sl(0)] -= buoy_fac * S_th[i][isl, :]
                else:
                    Di[idx_i, idx_i] += (buoy_fac / sig) * c_th[i][:Nr - 1]
            if i > 0:
                Di -= mul_6blocks(A_L6[i], W_b[i - 1])
            lu_i = la.lu_factor(Di, overwrite_a=True, check_finite=False)
            lu_f.append(lu_i)
            if i < M - 1:
                Ui_buf.fill(0.0)
                u01, u02, u10, u13, u20, u31 = A_U6[i]
                Ui_buf[sl(0), sl(1)] = u01
                Ui_buf[sl(0), sl(2)] = u02
                Ui_buf[sl(1), sl(0)] = u10
                Ui_buf[sl(1), sl(3)] = u13
                Ui_buf[sl(2), sl(0)] = u20
                Ui_buf[sl(3), sl(1)] = u31
                W_b[i] = la.lu_solve(lu_i, Ui_buf, check_finite=False)

        def btd_mat4(RHS):
            is1 = (RHS.ndim == 1)
            R = RHS[:, None] if is1 else RHS
            Rb = R.reshape((M, nb4, R.shape[1]))
            Y = np.empty_like(Rb)
            Y[0] = la.lu_solve(lu_f[0], Rb[0], check_finite=False)
            for i in range(1, M):
                Y[i] = la.lu_solve(lu_f[i], Rb[i] - mul_6blocks(A_L6[i], Y[i - 1]), check_finite=False)
            X = np.empty_like(Rb)
            X[M - 1] = Y[M - 1]
            for i in range(M - 2, -1, -1):
                X[i] = Y[i] - W_b[i] @ X[i + 1]
            out = X.reshape((N4, R.shape[1]))
            return out[:, 0] if is1 else out

        d1e_p1 = d1e_c.copy(); d1e_p1[-1] += 1.0
        def apply_VwT4(X):
            is1 = (X.ndim == 1)
            Xm = X[:, None] if is1 else X
            Xb = Xm.reshape((M, 4, Nr, Xm.shape[1]))
            res = np.vstack([np.tensordot(d1e_p1, Xb[:, 0, :, :], axes=([0], [1])), Xb[:, 1, -1, :]])
            return res[:, 0] if is1 else res

        def apply_B(v):
            vb = v.reshape((M, nf, Nr))
            out = np.zeros_like(vb)
            for i in range(M):
                out[i, 0, :Nr - 1] = -(L_even[i][isl, :] @ vb[i, 0, :])
            out[:, 1, :] = vb[:, 1, :]
            out[:, 2, :Nr - 1] = vb[:, 2, :Nr - 1]
            out[:, 3, :Nr - 1] = vb[:, 3, :Nr - 1]
            if self.include_thermal:
                if kap_b > 0.0:
                    out[:, 4, :Nr - 1] = vb[:, 4, :Nr - 1]
                else:
                    out[:, 4, :] = vb[:, 4, :]
            return out.ravel()

        lam_bl = sig
        for it in range(n_iter):
            bc = build_eh_bc_mats(M, lam_bl, Ek, Em, Le, c_mu=c_mu, c_sig=c_sig)
            U_w4 = np.zeros((N4, 2 * M), dtype=np.complex128)
            for i in range(M):
                base = i * nb4
                U_w4[base + rc(0), 0:M] = -bc['K_UU'][i, :]
                U_w4[base + rc(0), M:2 * M] = -bc['K_UV'][i, :]
                U_w4[base + rc(2), 0:M] = bc['K_FU'][i, :]
                U_w4[base + rc(2), M:2 * M] = bc['K_FV'][i, :]
                U_w4[base + rc(3), 0:M] = bc['K_GU'][i, :]
                U_w4[base + rc(3), M:2 * M] = bc['K_GV'][i, :]
            Z = btd_mat4(U_w4)
            lu_cap = la.lu_factor(np.eye(2 * M, dtype=np.complex128) + apply_VwT4(Z), overwrite_a=True, check_finite=False)

            def full_solve4(rhs4):
                y = btd_mat4(rhs4)
                return y - Z @ la.lu_solve(lu_cap, apply_VwT4(y), check_finite=False)

            def matvec_op(v):
                rb = apply_B(v).reshape((M, nf, Nr))
                if not self.include_thermal:
                    return full_solve4(rb.ravel())
                r4 = rb[:, :4, :].copy()
                r_th = rb[:, 4, :]
                if kap_b > 0.0:
                    t_th = [la.lu_solve(lu_th[i], r_th[i], check_finite=False) for i in range(M)]
                    if N0_sq != 0.0:
                        for i in range(M):
                            r4[i, 0, :Nr - 1] -= buoy_fac * t_th[i][:Nr - 1]
                    y4 = full_solve4(r4.ravel()).reshape((M, 4, Nr))
                    out = np.empty((M, 5, Nr), dtype=np.complex128)
                    out[:, :4, :] = y4
                    if N0_sq != 0.0:
                        for i in range(M):
                            out[i, 4, :] = t_th[i] - S_th[i] @ y4[i, 0, :]
                    else:
                        for i in range(M):
                            out[i, 4, :] = t_th[i]
                    return out.ravel()
                else:
                    if N0_sq != 0.0:
                        r4[:, 0, :Nr - 1] += (buoy_fac / sig) * r_th[:, :Nr - 1]
                    y4 = full_solve4(r4.ravel()).reshape((M, 4, Nr))
                    out = np.empty((M, 5, Nr), dtype=np.complex128)
                    out[:, :4, :] = y4
                    if N0_sq != 0.0:
                        for i in range(M):
                            out[i, 4, :] = (c_th[i] * y4[i, 0, :] - r_th[i]) / sig
                    else:
                        out[:, 4, :] = -r_th / sig
                    return out.ravel()

            op = spla.LinearOperator((self.N_tot, self.N_tot), matvec=matvec_op, dtype=np.complex128)
            tol_use = (1e-8 if k >= 10 else 1e-10) if eigs_tol is None else eigs_tol
            rng = np.random.default_rng(12345)
            v0 = rng.standard_normal(self.N_tot) + 1j * rng.standard_normal(self.N_tot)
            vals, vecs = spla.eigs(op, k=k, which='LM', tol=tol_use, v0=v0)
            lams = sig + 1.0 / vals
            order = np.argsort(np.abs(lams - sig))
            lams, vecs = lams[order], vecs[:, order]
            if it < n_iter - 1:
                lam_bl = lams[0]

        def apply_A(v):
            vb = v.reshape((M, nf, Nr))
            v4 = vb[:, :4, :].reshape((M, nb4))
            out4 = np.empty((M, nb4), dtype=np.complex128)
            for i in range(M):
                acc = A_D4[i] @ v4[i]
                if i > 0: acc = acc + mul_6blocks(A_L6[i], v4[i - 1])
                if i < M - 1: acc = acc + mul_6blocks(A_U6[i], v4[i + 1])
                out4[i] = acc
            out4 = (out4.ravel() + U_w4 @ apply_VwT4(v4.ravel())).reshape((M, 4, Nr))
            if not self.include_thermal:
                return out4.ravel()
            if N0_sq != 0.0:
                out4[:, 0, :Nr - 1] += buoy_fac * vb[:, 4, :Nr - 1]
            out = np.empty((M, 5, Nr), dtype=np.complex128)
            out[:, :4, :] = out4
            for i in range(M):
                if kap_b > 0.0:
                    out[i, 4, :Nr - 1] = kap_b * (L_even[i][isl, :] @ vb[i, 4, :])
                    if N0_sq != 0.0:
                        out[i, 4, :Nr - 1] += c_th[i][:Nr - 1] * vb[i, 0, :Nr - 1]
                    out[i, 4, -1] = d1e_c @ vb[i, 4, :]
                else:
                    out[i, 4, :] = (c_th[i] * vb[i, 0, :]) if N0_sq != 0.0 else 0.0
            return out.ravel()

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

        # Exact Clenshaw-Curtis global axial angular momentum L_z
        Lz = (8.0 * np.pi / 3.0) * np.sum(self.w_cc * (r ** 3) * V[0, :])
        lz_bal = abs(lam * Lz) / abs(G_eta + G_nu) if (lam is not None and abs(G_eta + G_nu) > 0) else np.nan
        lz_phase_deg = float(np.angle(lam * Lz / (G_eta + G_nu)) * 180.0 / np.pi) if (lam is not None and abs(G_eta + G_nu) > 0) else np.nan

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

        # Angular and radial spectral tails (top 20% of harmonic & Chebyshev degrees)
        e_l = np.sum(np.abs(arr) ** 2, axis=(1, 2))
        tail = float(np.sum(e_l[int(0.8 * self.M):]) / np.sum(e_l))
        rtail = cheb_rad_tail(arr)

        # Dissipation budget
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
            Lz_bal=lz_bal,
            Lz_phase_deg=lz_phase_deg,
            E_kin_over_E_mag=E_kin / E_mag if E_mag > 0 else np.inf,
            E_pot_over_E_mag=E_pot / E_mag if E_mag > 0 else 0.0,
            f_lay=f_lay, f_tor=f_tor, tail=tail, rtail=rtail,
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
# 6. Parallel Worker Helpers (spawn-safe with controlled BLAS thread count)
# =============================================================================
def _worker_single_solve(args):
    if len(args) == 13:
        tag, M, N, Ek, Em, Le, N0sq, incT, th_diff, Pr, tgt, k, eigs_tol = args
    else:
        tag, M, N, Ek, Em, Le, N0sq, incT, th_diff, Pr, tgt, k = args
        eigs_tol = None
    ms = MatchedSolver(M=M, N_pos=N, include_thermal=incT)
    lams, vecs, bc, appA, appB = ms.solve(
        Ek, Em, Le, tgt, k=k, n_iter=1, Pr=Pr, N0_sq=N0sq, thermal_diff=th_diff, eigs_tol=eigs_tol
    )
    rows = []
    for i in range(len(lams)):
        lam = lams[i]
        if lam.imag <= 1e-4 or lam.real >= 0.0:
            continue
        v = vecs[:, i]
        res = float(np.linalg.norm(appA(v) - lam * appB(v)) / np.linalg.norm(appB(v)))
        d = ms.diagnostics(v, bc, Ek, Em, Le, lam=lam, N0_sq=N0sq)
        Q = abs(lam.imag) / (2.0 * abs(lam.real))
        rows.append(dict(
            lam=lam, w=lam.imag, s=lam.real, Q=Q, res=res,
            G_eta_over_br=d['G_eta_over_br'], G_eta_over_uphi=d['G_eta_over_uphi'],
            G_eta_kore_L1=d['G_eta_kore_L1'], Lz_bal=d['Lz_bal'], Lz_phase_deg=d['Lz_phase_deg'],
            E_kin_over_E_mag=d['E_kin_over_E_mag'], E_pot_over_E_mag=d['E_pot_over_E_mag'],
            f_lay=d['f_lay'], f_tor=d['f_tor'], tail=d['tail'], rtail=d['rtail'],
            s_bulk=d['s_bulk'], s_wall=d['s_wall'],
        ))
    return tag, M, N, rows


def _worker_cv(case):
    label, Ek, Em, Le, N0sq, tgt = case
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
    ms_u = MatchedSolver(M=44 if use_T else 48, N_pos=40, include_thermal=use_T)
    lm_all, vm_all, bc_m, _, _ = ms_u.solve(Ek, Em, Le, tgt, k=4, n_iter=2, N0_sq=N0sq, thermal_diff=use_T)
    hit_m = pick_ta(ms_u, lm_all, vm_all, bc_m, Ek, Em, Le, tgt.imag)
    return label, hit_f, hit_m


def _run_pool(tasks, max_workers, ctx):
    with ProcessPoolExecutor(max_workers=max_workers, mp_context=ctx) as ex:
        return list(ex.map(_worker_single_solve, tasks))


def _dedup_modes(modes, tol=2e-3):
    modes = sorted(modes, key=lambda m: (m['tail'] + m['rtail'], m['res']))
    uniq = []
    for m in modes:
        if not any(abs(m['lam'] - u['lam']) / max(abs(u['lam']), 1e-6) < tol for u in uniq):
            uniq.append(m)
    return uniq


# =============================================================================
# VERIFICATION MODULES
# =============================================================================
def _detect_cpus():
    """Detect effective CPU count, respecting Linux cgroup v2 cpu.max quota."""
    n = os.cpu_count() or 4
    try:
        with open("/sys/fs/cgroup/cpu.max") as f:
            parts = f.read().strip().split()
            if parts[0] != "max":
                q = max(1, int(parts[0]) // int(parts[1]))
                n = min(n, q)
    except OSError:
        pass
    return n


def run_verification():
    t_start = time.time()
    n_cpu = _detect_cpus()
    w_std = min(8, n_cpu)
    w_hi = min(6, n_cpu)
    ctx = multiprocessing.get_context("spawn")
    print("=" * 78)
    print("VERIFICATION SUITE — PC-2189 (PC-002189) [Revised]")
    print("Low-Ekman-number extrapolation of wave torques in a stratified Earth core")
    print("=" * 78)

    # -------------------------------------------------------------------------
    # MODULE 1: Background B0, Inertial & Magnetic Free-Decay Exact Benchmarks
    # -------------------------------------------------------------------------
    tm = time.time()
    print("\n[Module 1] Background B0 normalization, regularity, and exact benchmarks", flush=True)
    def b0_sq_int(r):
        w, rwp, _ = w_profile(np.array([r]))
        return ((6.0 * w[0] / r) ** 2 + 6.0 * (rwp[0]) ** 2) * (r ** 2) * (4.0 * np.pi / 5.0)
    I_B0, _ = quad(b0_sq_int, 0.0, 1.0)
    rs = np.linspace(1e-6, 1.0, 5000)
    w_s, rwp_s, _ = w_profile(rs)
    br_ratio = (w_s[-1] / rs[-1]) / np.max(np.abs(w_s / rs))
    pot_err = abs(rwp_s[-1] + 2.0 * w_s[-1])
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
    print(f"  [PASS] Module 1 ({time.time()-tm:.1f}s)", flush=True)

    # -------------------------------------------------------------------------
    # MODULE 2: Cross-Validation (Full Viscous vs Matched Asymptotic) & Baseline
    # -------------------------------------------------------------------------
    tm = time.time()
    print("\n[Module 2] Full viscous vs matched asymptotic cross-validation & Seuren baseline", flush=True)
    cv_cases = [
        ("Seuren baseline Ek=2e-9, N0^2=0", 2e-9, 1e-7, 1e-3, 0.0, -0.205 + 1.027j),
        ("Low-Ek neutral  Ek=5e-10, N0^2=0", 5e-10, 1e-7, 1e-3, 0.0, -0.115 + 1.033j),
        ("Stratified      Ek=2e-9, N0^2=1", 2e-9, 1e-7, 1e-3, 1.0, -0.204 + 1.011j),
    ]
    with ProcessPoolExecutor(max_workers=min(3, n_cpu), mp_context=ctx) as ex:
        cv_out = list(ex.map(_worker_cv, cv_cases))
    for label, hit_f, hit_m in cv_out:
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
            assert abs(lm.imag - 1.027) < 0.002 and abs(lm.real - (-0.205)) < 0.003
    print(f"  [PASS] Module 2 ({time.time()-tm:.1f}s)", flush=True)

    # -------------------------------------------------------------------------
    # MODULE 3: TA Wave Extrapolation (Path I, Path II, Path III, 1D Integrals)
    # -------------------------------------------------------------------------
    tm = time.time()
    print("\n[Module 3] TA wave extrapolation: Path I (pure Ek), Path II (Seuren->Earth), Path III (c_sig)", flush=True)
    ms = MatchedSolver(M=48, N_pos=38, include_thermal=False)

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
    ek_br_inflation = p1[2e-9][1]['br_over_uphi'] / p1[0.0][1]['br_over_uphi']
    print(f"  -> Ekman-pumping b_r(CMB) inflation at Ek=2e-9 vs Ek=0: {ek_br_inflation:.2f}x")
    assert 4.2 < ek_br_inflation < 5.0
    assert abs(p1[2e-9][1]['G_eta_over_uphi'] / p1[0.0][1]['G_eta_over_uphi'] - 1.0) < 0.07
    gnu_ratio = (p1[1e-12][1]['G_nu_over_uphi'] / p1[1e-15][1]['G_nu_over_uphi']) / np.sqrt(1e-12 / 1e-15)
    assert abs(gnu_ratio - 1.0) < 0.02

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

    assert abs(p2[0.4][0].real) < 0.5 * abs(p2[0.0][0].real)
    assert abs(p2[1.0][0].real) > 2.0 * abs(p2[0.4][0].real)
    wall_frac_earth = p2[1.0][3]['s_wall'] / abs(p2[1.0][0].real)
    eh_frac_seuren = (p2[0.0][3]['s_veh'] + p2[0.0][3]['s_oeh']) / abs(p2[0.0][0].real)
    print(f"  -> Dissipation channel flip: Seuren EH={100*eh_frac_seuren:.1f}%, Earth mantle-wall={100*wall_frac_earth:.1f}%")
    assert eh_frac_seuren > 0.80 and wall_frac_earth > 0.95

    r_ge = p2[1.0][3]['G_eta_over_br'] / p2[0.8][3]['G_eta_over_br']
    r_gn = p2[1.0][3]['G_nu_over_br'] / p2[0.8][3]['G_nu_over_br']
    exp_ge = 10.0 ** 0.3
    exp_gn = (5e-7 ** 0.1) * (10.0 ** 0.3)
    print(f"  -> Asymptotic scaling check (eps 0.8->1.0): Geta/br ratio={r_ge:.3f} (theory {exp_ge:.3f}), "
          f"Gnu/br ratio={r_gn:.3f} (theory {exp_gn:.3f})")
    assert abs(r_ge / exp_ge - 1.0) < 0.05 and abs(r_gn / exp_gn - 1.0) < 0.05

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

    for c_sig, tgt in [(0.0, -0.003 + 1.035j), (1e-4, -0.31 + 1.06j), (5e-4, -0.30 + 1.56j)]:
        lams, vecs, bc, _, _ = ms.solve(1e-15, 1e-9, 1e-4, tgt, k=8, n_iter=1, c_mu=c_sig, c_sig=c_sig)
        lam, _, d = pick_ta(ms, lams, vecs, bc, 1e-15, 1e-9, 1e-4, tgt.imag, c_sig=c_sig)
        print(f"  Path III c_sig={c_sig:.1e} (Q_eq={c_sig*1e5*abs(B0r_cmb(np.pi/2)):.2f}): "
              f"w={lam.imag:.5f} s={lam.real:+.5f} Q={abs(lam.imag)/(2*abs(lam.real)):.2f} Geta/u={d['G_eta_over_uphi']:.4e}")
        if c_sig == 0.0:
            assert abs(lam.real) < 0.005 and d['G_eta_over_uphi'] < 1e-14
        elif c_sig == 5e-4:
            assert lam.imag > 1.50
    print(f"  [PASS] Module 3 ({time.time()-tm:.1f}s)", flush=True)

    # -------------------------------------------------------------------------
    # MODULE 4: Converged Magnetostrophic Similarity, O(Le^2) Scaling &
    #           Documented Neutral Slow-MC Spectrum Sweeps (Seuren & Earth)
    # -------------------------------------------------------------------------
    tm = time.time()
    print("\n[Module 4] Converged similarity, O(Le^2) scaling & neutral slow-MC spectrum sweeps", flush=True)

    # Dispatch ALL Module 4 tasks (4a + 4b + 4c + 4d) in ONE unified pool, heaviest-first,
    # eliminating inter-stage idle tails and keeping e2_hi running in parallel with 4a/4b/4c!
    le5_res_list = [(48, 38), (64, 44), (80, 44), (56, 80), (56, 100), (64, 120)]
    le_grid = [1e-3, 3e-4, 1e-4, 5e-5, 3e-5, 2e-5, 1e-5, 5e-6]
    tgts_s_neut = [1j * w for w in np.geomspace(0.005, 2.0, 9)] + [-0.08 + 0.12j, -0.18 + 0.30j, -0.35 + 0.70j, -0.60 + 1.30j]
    tgts_e1 = [1j * w for w in np.geomspace(0.005, 0.22, 8)] + [-0.03 + 0.05j, -0.07 + 0.14j]

    tasks_m4 = [
        # Heaviest high-w Earth targets FIRST so they overlap with all medium/small tasks
        (("4d", "e2_hi"),   120, 128, 1e-15, 1e-9, 1e-4, 0.0, False, False, 1.0, -0.20 + 0.70j, 4, 1e-8),
        (("4d", "e2_peak"), 104, 112, 1e-15, 1e-9, 1e-4, 0.0, False, False, 1.0, -0.0205 + 0.0254j, 2),
        (("4d", "e2_2"),    104, 112, 1e-15, 1e-9, 1e-4, 0.0, False, False, 1.0, -0.07 + 0.20j, 10),
        (("4d", "e2_1"),     96, 104, 1e-15, 1e-9, 1e-4, 0.0, False, False, 1.0, -0.05 + 0.14j, 10),
        (("4d", "e2_3"),     96, 104, 1e-15, 1e-9, 1e-4, 0.0, False, False, 1.0, -0.11 + 0.32j, 10),
        (("4d", "e2_4"),     96, 104, 1e-15, 1e-9, 1e-4, 0.0, False, False, 1.0, -0.15 + 0.44j, 10),
        (("4d", "e2_5"),     96, 104, 1e-15, 1e-9, 1e-4, 0.0, False, False, 1.0, -0.19 + 0.56j, 10),
        (("4c", "s_peak"),   88,  80, 2e-9,  1e-7, 1e-3, 0.0, False, False, 1.0, -0.205 + 0.253j, 2),
    ] + [
        (("4c", f"s_{idx}"), 80, 72, 2e-9, 1e-7, 1e-3, 0.0, False, False, 1.0, tgt, 16)
        for idx, tgt in enumerate(tgts_s_neut)
    ] + [
        (("4d", f"e1_{idx}"), 80, 64, 1e-15, 1e-9, 1e-4, 0.0, False, False, 1.0, tgt, 16)
        for idx, tgt in enumerate(tgts_e1)
    ] + [
        (("4a", M, N), M, N, 0.0, 1e-11, 1e-5, 0.0, False, False, 1.0, (-131.655 + 146.600j) * 1e-5, 2)
        for M, N in le5_res_list
    ] + [
        (("4b", Le), 56, 100, 0.0, Le * Le / 10.0, Le, 0.0, False, False, 1.0, (-131.655 + 146.600j) * Le, 2)
        for Le in le_grid if Le != 1e-5  # reuse (56,100) from 4a
    ]

    res_4a, sim_res = {}, {}
    raw_s, raw_e = [], []
    s_peak_hi = e_peak_hi = None
    for tag, M, N, rows in _run_pool(tasks_m4, w_std, ctx):
        grp = tag[0]
        if grp == "4a":
            res_4a[(tag[1], tag[2])] = rows[0]
            if (tag[1], tag[2]) == (56, 100):
                sim_res[1e-5] = rows[0]
        elif grp == "4b":
            sim_res[tag[1]] = rows[0]
        elif grp == "4c":
            if tag[1] == "s_peak":
                s_peak_hi = rows[0]
            raw_s.extend(rows)
        elif grp == "4d":
            if tag[1] == "e2_peak":
                e_peak_hi = rows[0]
            raw_e.extend(rows)

    print("  -- 4a. Resolution convergence at Le=1e-5 (Lambda=10, Ek=0) --")
    for M, N in le5_res_list:
        r = res_4a[(M, N)]
        print(f"    ({M:2d},{N:3d}): lam/Le={r['s']/1e-5:+.5f}{r['w']/1e-5:+.5f}j  "
              f"Geta/br={r['G_eta_over_br']:.4e}  |lam*Lz|/|Geta|={r['Lz_bal']:.5f} (ph={r['Lz_phase_deg']:+.3f}deg)  "
              f"ltail={r['tail']:.1e} rtail={r['rtail']:.1e}")
    assert abs(res_4a[(64, 120)]['Lz_bal'] - 1.0) < 5e-4
    assert abs(res_4a[(56, 100)]['G_eta_over_br'] / res_4a[(64, 120)]['G_eta_over_br'] - 1.0) < 1e-3

    print("  -- 4b. Converged Le sweep at (M=56, N=100) (Lambda=10, Ek=0) --")
    for Le in le_grid:
        r = sim_res[Le]
        print(f"    Le={Le:7.1e} (Em={Le*Le/10:.1e}): lam/Le={r['s']/Le:+.5f}{r['w']/Le:+.5f}j  "
              f"Q={r['Q']:.3f}  Geta/br={r['G_eta_over_br']:.4e}  |lam*Lz|/|Geta|={r['Lz_bal']:.5f}  "
              f"ltail={r['tail']:.1e} rtail={r['rtail']:.1e}")
        assert r['tail'] < 1e-8 and r['rtail'] < 1e-6
        assert abs(r['Lz_bal'] - 1.0) < 2e-3

    lam_hat_3 = sim_res[1e-3]['lam'] / 1e-3
    lam_hat_4 = sim_res[1e-4]['lam'] / 1e-4
    lam_hat_5 = sim_res[1e-5]['lam'] / 1e-5
    rel_34 = abs(lam_hat_3 - lam_hat_4) / abs(lam_hat_4)
    rel_45 = abs(lam_hat_4 - lam_hat_5) / abs(lam_hat_5)
    assert rel_34 < 5e-4 and rel_45 < 5e-5
    drop_45 = sim_res[1e-4]['G_eta_over_br'] / sim_res[1e-5]['G_eta_over_br']
    print(f"  -> Eigenvalue similarity: rel diff (1e-3->1e-4)={rel_34:.2e}, (1e-4->1e-5)={rel_45:.2e}")
    print(f"  -> Crossover shoulder drop (1e-4->1e-5): {drop_45:.1f}x; local O(Le^2) exponents:")
    for i in range(len(le_grid) - 1):
        l1, l2 = le_grid[i], le_grid[i + 1]
        g1, g2 = sim_res[l1]['G_eta_over_br'], sim_res[l2]['G_eta_over_br']
        p = np.log(g1 / g2) / np.log(l1 / l2)
        print(f"       Le {l1:.0e} -> {l2:.0e}: ratio={g1/g2:6.3f} (Le^2={(l1/l2)**2:5.2f}), eff exponent p={p:+.4f}")
        if l1 <= 3e-5:
            assert abs(p - 2.0) < 0.05
    assert 120.0 < drop_45 < 130.0

    # 4c. Documented neutral slow-MC spectrum sweep at Seuren baseline (Ek=2e-9, Em=1e-7, Le=1e-3)
    print("  -- 4c. Documented Seuren-baseline neutral slow-MC sweep (M=80, N=72, 13 targets x k=16 + (88,80) check) --")
    uniq_s = _dedup_modes(raw_s)
    conv_s = [m for m in uniq_s if m['tail'] < 1e-3 and m['rtail'] < 1e-3 and m['res'] < 1e-5]
    mc_s = [m for m in conv_s if not (m['E_kin_over_E_mag'] > 0.25 and m['w'] > 0.90)]
    s_neut_peak = max(mc_s, key=lambda m: m['G_eta_over_br'])
    s_neut_maxQ = max(m['Q'] for m in mc_s)
    s_neut_maxQ_sub1 = max(m['Q'] for m in mc_s if m['w'] < 1.0)
    print(f"    Converged neutral slow MC modes (lt<1e-3, rt<1e-3, res<1e-5): n={len(mc_s)}, w in [{min(m['w'] for m in mc_s):.4f}, {max(m['w'] for m in mc_s):.4f}]")
    print(f"    Max Q = {s_neut_maxQ:.3f} (all w) / {s_neut_maxQ_sub1:.3f} (w<1.0) -> ALL overdamped (Q < 1)")
    print(f"    Global max Geta/br = {s_neut_peak['G_eta_over_br']:.4e} at w={s_neut_peak['w']:.5f}, s={s_neut_peak['s']:+.5f}, "
          f"Q={s_neut_peak['Q']:.3f} (lt={s_neut_peak['tail']:.1e}, rt={s_neut_peak['rtail']:.1e})")
    print(f"    Peak stability check at (88,80): Geta/br={s_peak_hi['G_eta_over_br']:.4e} "
          f"(rel diff {abs(s_peak_hi['G_eta_over_br']-s_neut_peak['G_eta_over_br'])/s_neut_peak['G_eta_over_br']:.2e})")
    s_bands = {}
    for bname, wlo, whi in [('[0.005,0.10]', 0.005, 0.10), ('[0.10,0.30]', 0.10, 0.30),
                             ('[0.30,0.80]', 0.30, 0.80), ('[0.80,1.50]', 0.80, 1.50), ('[1.50,2.20]', 1.50, 2.20)]:
        sub = [m for m in mc_s if wlo <= m['w'] < whi]
        bm = max(sub, key=lambda m: m['G_eta_over_br'])
        s_bands[bname] = bm['G_eta_over_br']
        print(f"    Band {bname}: n={len(sub):2d}, maxQ={max(m['Q'] for m in sub):.3f}, max Geta/br={bm['G_eta_over_br']:.4e} (w={bm['w']:.4f})")
    assert len(mc_s) >= 65 and s_neut_maxQ < 1.0
    assert abs(s_neut_peak['G_eta_over_br'] - 1.022e-3) / 1.022e-3 < 0.02
    assert abs(s_peak_hi['G_eta_over_br'] - s_neut_peak['G_eta_over_br']) / s_neut_peak['G_eta_over_br'] < 1e-3

    # 4d. Documented neutral slow-MC spectrum sweep at Earth's core (Ek=1e-15, Em=1e-9, Le=1e-4)
    print("  -- 4d. Documented Earth-core neutral slow-MC sweep (2-stage: (80,64) + (96,104)/(104,112)/(120,128)) --")
    uniq_e = _dedup_modes(raw_e)
    conv_e = [m for m in uniq_e if m['tail'] < 1e-3 and m['rtail'] < 5e-4 and m['res'] < 1e-6]
    mc_e = [m for m in conv_e if not (m['E_kin_over_E_mag'] > 0.25 and m['w'] > 0.85)]
    e_neut_peak = max(mc_e, key=lambda m: m['G_eta_over_br'])
    e_neut_maxQ = max(m['Q'] for m in mc_e)
    print(f"    Strictly converged Earth neutral slow MC modes (lt<1e-3, rt<5e-4, res<1e-6): n={len(mc_e)}, "
          f"w in [{min(m['w'] for m in mc_e):.5f}, {max(m['w'] for m in mc_e):.4f}]")
    print(f"    Max Q = {e_neut_maxQ:.4f} < 1.0 -> ALL strictly converged neutral slow MC modes are overdamped")
    print(f"    Global max Geta/br = {e_neut_peak['G_eta_over_br']:.4e} at w={e_neut_peak['w']:.5f}, s={e_neut_peak['s']:+.5f}, "
          f"Q={e_neut_peak['Q']:.3f} (lt={e_neut_peak['tail']:.1e}, rt={e_neut_peak['rtail']:.1e})")
    print(f"    Peak stability check at (104,112): Geta/br={e_peak_hi['G_eta_over_br']:.4e} "
          f"(rel diff {abs(e_peak_hi['G_eta_over_br']-e_neut_peak['G_eta_over_br'])/e_neut_peak['G_eta_over_br']:.2e})")
    e_bands = {}
    for bname, wlo, whi in [('[0.005,0.05]', 0.005, 0.05), ('[0.05,0.10]', 0.05, 0.10),
                             ('[0.10,0.20]', 0.10, 0.20), ('[0.20,0.40]', 0.20, 0.40), ('[0.40,0.70]', 0.40, 0.70)]:
        sub = [m for m in mc_e if wlo <= m['w'] < whi]
        bm = max(sub, key=lambda m: m['G_eta_over_br'])
        e_bands[bname] = bm['G_eta_over_br']
        print(f"    Band {bname}: n={len(sub):2d}, maxQ={max(m['Q'] for m in sub):.3f}, max Geta/br={bm['G_eta_over_br']:.4e} "
              f"(w={bm['w']:.4f}, lt={bm['tail']:.1e}, rt={bm['rtail']:.1e})")
    assert len(mc_e) >= 85 and e_neut_maxQ < 0.96
    assert abs(e_neut_peak['G_eta_over_br'] - 9.045e-4) / 9.045e-4 < 0.01
    assert abs(e_peak_hi['G_eta_over_br'] - e_neut_peak['G_eta_over_br']) / e_neut_peak['G_eta_over_br'] < 1e-3
    print(f"  [PASS] Module 4 ({time.time()-tm:.1f}s)", flush=True)

    # -------------------------------------------------------------------------
    # MODULE 5: Stratified TA, Converged Earth MAC Resolution Series,
    #           Baseline MAC-to-Neutral Comparison, and Prandtl Invariance
    # -------------------------------------------------------------------------
    tm = time.time()
    print("\n[Module 5] Stratified TA, MAC resolution series, baseline comparison & Pr invariance", flush=True)

    # Build ALL Module 5 tasks: run the 6 high-RAM (N>=144) MAC solves in one bounded wave (w_hi),
    # and ALL medium/small solves (5a + 5b_med + 5c + 5d) in one unified wave (w_std), heaviest-first.
    mac_specs = [
        ("N001_w0042", 0.01, -0.019732 + 0.042115j, [(80, 56), (96, 112), (120, 128)]),
        ("N001_w0058", 0.01, -0.023433 + 0.057768j, [(80, 56), (96, 112), (120, 128)]),
        ("N001_w0388_prev", 0.01, -0.10832 + 0.38781j, [(80, 56), (104, 112), (120, 144)]),
        ("N010_w0106", 0.10, -0.042682 + 0.106357j, [(80, 56), (92, 64), (104, 64), (104, 112), (120, 144), (120, 160)]),
        ("N036_w0203", 0.36, -0.079285 + 0.202507j, [(80, 56), (104, 64), (104, 112), (120, 144), (120, 160), (136, 160)]),
    ]
    seuren_mac_specs = [
        ("S_N001_max", 0.01, -0.09367 + 0.09261j, [(64, 72), (80, 96)]),
        ("S_N010_dec", 0.10, -0.07354 + 0.09508j, [(64, 72), (80, 96)]),
        ("S_N010_hi",  0.10, -0.57538 + 1.09295j, [(64, 72), (80, 96)]),
        ("S_N036_dec", 0.36, -0.11891 + 0.20757j, [(64, 72), (80, 96)]),
        ("S_N036_Q1",  0.36, -0.41227 + 0.94490j, [(64, 72), (80, 96), (96, 112)]),
        ("S_N100_Q1",  1.00, -0.38760 + 0.83948j, [(64, 72), (80, 96), (96, 112)]),
    ]

    tasks_m5_hi = []
    tasks_m5_med = []
    for N0sq in [0.0, 0.10, 1.0]:
        for M, N in [(80, 96), (96, 112)]:
            tasks_m5_med.append((("5a", N0sq), M, N, 1e-15, 1e-9, 1e-4, N0sq, True, False, 1.0, -0.145 + 1.038j, 4))
    for mid, N0sq, tgt, rlist in mac_specs:
        for M, N in rlist:
            use_tgt = (-0.070 + 0.203j) if (mid == "N036_w0203" and N <= 64) else tgt
            use_k = 4 if N <= 64 else 2
            item = (("5b", mid, use_tgt), M, N, 1e-15, 1e-9, 1e-4, N0sq, True, False, 1.0, use_tgt, use_k)
            if N >= 144:
                tasks_m5_hi.append(item)
            else:
                tasks_m5_med.append(item)
    s_tgt_map = {}
    for mid, N0sq, tgt, rlist in seuren_mac_specs:
        s_tgt_map[mid] = tgt
        for M, N in rlist:
            tasks_m5_med.append((("5c", mid), M, N, 2e-9, 1e-7, 1e-3, N0sq, True, True, 1.0, tgt, 3))
    tasks_m5_med.extend([
        (("5d", "Pr=1"),   104, 112, 1e-15, 1e-9, 1e-4, 0.10, True, True,  1.0,   -0.042682 + 0.106357j, 2),
        (("5d", "Pr=100"), 104, 112, 1e-15, 1e-9, 1e-4, 0.10, True, True,  100.0, -0.042682 + 0.106357j, 2),
    ])  # Adiab at (104, 112) reuses exact identical solve from 5b N010_w0106

    # Sort both lists heaviest-first by M * N^3 so no slow solve sits at the tail
    tasks_m5_hi.sort(key=lambda t: -(t[1] * (t[2] ** 3)))
    tasks_m5_med.sort(key=lambda t: -(t[1] * (t[2] ** 3)))

    ta_e = {}
    mac_series = {mid: {} for mid, _, _, _ in mac_specs}
    seuren_mac = {mid: {} for mid, _, _, _ in seuren_mac_specs}
    res_5d = {}

    for tag, M, N, rows in _run_pool(tasks_m5_hi, w_hi, ctx) + _run_pool(tasks_m5_med, w_std, ctx):
        grp = tag[0]
        if grp == "5a":
            cands = [r for r in rows if 0.90 < r['w'] < 1.15 and r['s'] < 0]
            ta_e[(tag[1], M, N)] = max(cands, key=lambda x: x['E_kin_over_E_mag'])
        elif grp == "5b":
            _, mid, use_tgt = tag
            cands = [r for r in rows if r['f_lay'] > 0.5 and r['Q'] > 1.0]
            mac_series[mid][(M, N)] = min(cands, key=lambda x: abs(x['lam'] - use_tgt))
        elif grp == "5c":
            mid = tag[1]
            seuren_mac[mid][(M, N)] = min(rows, key=lambda x: abs(x['lam'] - s_tgt_map[mid]))
        elif grp == "5d":
            res_5d[tag[1]] = rows[0]

    print("  -- 5a. Stratified Earth TA wave (N0^2 = 0.0, 0.10, 1.0) --")
    for N0sq in [0.0, 0.10, 1.0]:
        for M, N in [(80, 96), (96, 112)]:
            r = ta_e[(N0sq, M, N)]
            print(f"    Earth TA N0^2={N0sq:4.2f} ({M:2d},{N:3d}): w={r['w']:.5f} s={r['s']:+.5f} | "
                  f"Geta/br={r['G_eta_over_br']:6.2f} Geta/u={r['G_eta_over_uphi']:.5f} "
                  f"Ekin/Em={r['E_kin_over_E_mag']:.3f} Epot/Em={r['E_pot_over_E_mag']:.3f} "
                  f"lt={r['tail']:.1e} rt={r['rtail']:.1e}")
    assert abs(ta_e[(0.10, 96, 112)]['G_eta_over_uphi'] / ta_e[(0.0, 96, 112)]['G_eta_over_uphi'] - 1.0) < 0.03
    assert abs(ta_e[(1.0, 96, 112)]['G_eta_over_uphi'] / ta_e[(0.0, 96, 112)]['G_eta_over_uphi'] - 1.0) < 0.08
    assert ta_e[(0.0, 96, 112)]['G_eta_over_br'] / ta_e[(0.10, 96, 112)]['G_eta_over_br'] > 2.2
    assert ta_e[(0.0, 96, 112)]['G_eta_over_br'] / ta_e[(1.0, 96, 112)]['G_eta_over_br'] > 3.5

    print("  -- 5b. Resolution series for Earth-core layer-trapped MAC modes --")
    for mid, N0sq, _, rlist in mac_specs:
        print(f"    Mode {mid} (N0^2={N0sq}):")
        for M, N in rlist:
            r = mac_series[mid][(M, N)]
            print(f"      ({M:3d},{N:3d}): w={r['w']:.6f} s={r['s']:+.6f} Q={r['Q']:.4f} | "
                  f"Geta/br={r['G_eta_over_br']:.5e} Geta/u={r['G_eta_over_uphi']:.4e} | "
                  f"f_lay={r['f_lay']:.3f} sb/|s|={r['s_bulk']/abs(r['s']):.4f} | "
                  f"lt={r['tail']:.1e} rt={r['rtail']:.1e}")

    m_001a = mac_series["N001_w0042"][(120, 128)]
    m_001b = mac_series["N001_w0058"][(120, 128)]
    m_010 = mac_series["N010_w0106"][(120, 160)]
    m_036 = mac_series["N036_w0203"][(136, 160)]
    assert abs(mac_series["N001_w0042"][(96, 112)]['G_eta_over_br'] / m_001a['G_eta_over_br'] - 1.0) < 1e-3
    assert abs(mac_series["N001_w0058"][(96, 112)]['G_eta_over_br'] / m_001b['G_eta_over_br'] - 1.0) < 1e-3
    assert abs(mac_series["N010_w0106"][(120, 144)]['G_eta_over_br'] / m_010['G_eta_over_br'] - 1.0) < 2e-3
    assert abs(mac_series["N036_w0203"][(120, 160)]['G_eta_over_br'] / m_036['G_eta_over_br'] - 1.0) < 5e-3
    for m_conv in [m_001a, m_001b, m_010, m_036]:
        assert m_conv['tail'] < 1e-7 and m_conv['rtail'] < 5e-5
        assert m_conv['s_bulk'] / abs(m_conv['s']) > 0.95 and m_conv['s_wall'] < 0.05 * abs(m_conv['s'])

    print("  -- 5c. Seuren baseline MAC modes (Ek=2e-9, Em=1e-7, Le=1e-3, Pr=1, thermal_diff=True) --")
    for mid, N0sq, _, rlist in seuren_mac_specs:
        for M, N in rlist:
            r = seuren_mac[mid][(M, N)]
            print(f"    {mid:11s} N0^2={N0sq:4.2f} ({M:2d},{N:3d}): w={r['w']:.5f} s={r['s']:+.5f} Q={r['Q']:.3f} | "
                  f"Geta/br={r['G_eta_over_br']:.4e} Geta/u={r['G_eta_over_uphi']:.3e} f_lay={r['f_lay']:.2f} "
                  f"lt={r['tail']:.1e} rt={r['rtail']:.1e}")

    s_glob = s_neut_peak['G_eta_over_br']
    e_glob = e_neut_peak['G_eta_over_br']
    s_r001 = seuren_mac["S_N001_max"][(80, 96)]['G_eta_over_br'] / s_glob
    s_r010 = seuren_mac["S_N010_dec"][(80, 96)]['G_eta_over_br'] / s_glob
    s_r036_dec = seuren_mac["S_N036_dec"][(80, 96)]['G_eta_over_br'] / s_glob
    s_r036_g = seuren_mac["S_N036_Q1"][(96, 112)]['G_eta_over_br'] / s_glob
    s_r036_m = seuren_mac["S_N036_Q1"][(96, 112)]['G_eta_over_br'] / s_bands['[0.80,1.50]']
    s_r100_g = seuren_mac["S_N100_Q1"][(96, 112)]['G_eta_over_br'] / s_glob
    s_r100_m = seuren_mac["S_N100_Q1"][(96, 112)]['G_eta_over_br'] / s_bands['[0.80,1.50]']

    e_r001a_g = m_001a['G_eta_over_br'] / e_glob
    e_r001b_g = m_001b['G_eta_over_br'] / e_glob
    e_r001b_m = m_001b['G_eta_over_br'] / e_bands['[0.05,0.10]']
    e_r010_g = m_010['G_eta_over_br'] / e_glob
    e_r010_m = m_010['G_eta_over_br'] / e_bands['[0.10,0.20]']
    e_r036_g = m_036['G_eta_over_br'] / e_glob
    e_r036_m = m_036['G_eta_over_br'] / e_bands['[0.20,0.40]']

    print("  -> Side-by-side MAC-to-neutral EM torque enhancement (same physical L2-RMS definition):")
    print(f"     N0^2=0.01: Seuren = {s_r001:6.2f}x (Q<1)      -> Earth = {e_r001a_g:6.1f}x global (Q=1.07, w=0.042); "
          f"{e_r001b_g:5.1f}x global / {e_r001b_m:6.0f}x matched-band (Q=1.23, w=0.058)")
    print(f"     N0^2=0.10: Seuren = {s_r010:6.2f}x (Q<1)      -> Earth = {e_r010_g:6.0f}x global / {e_r010_m:6.0f}x matched-band (Q=1.25, w=0.106) "
          f"[{e_r010_g/s_r010:.0f}x stronger!]")
    print(f"     N0^2=0.36: Seuren = {s_r036_g:6.1f}x global ({s_r036_m:.0f}x matched, Q=1.15; decadal w=0.208: {s_r036_dec:.1f}x, Q=0.87) -> "
          f"Earth = {e_r036_g:6.0f}x global / {e_r036_m:6.0f}x matched-band (Q=1.28, w=0.203) [{e_r036_g/s_r036_g:.0f}x stronger!]")
    print(f"     N0^2=1.00: Seuren = {s_r100_g:6.1f}x global ({s_r100_m:.0f}x matched, Q=1.08)")
    assert seuren_mac["S_N010_hi"][(80, 96)]['Q'] < 1.0
    assert e_r001a_g > 50.0 * s_r001
    assert e_r010_g > 200.0 * s_r010
    assert e_r036_g > 40.0 * s_r036_g

    res_5d['Adiab'] = mac_series["N010_w0106"][(104, 112)]
    print("  -- 5d. Prandtl/Schmidt invariance on converged N0^2=0.10 MAC mode at (104, 112) --")
    pr_diff_1_100 = abs(res_5d['Pr=1']['lam'] - res_5d['Pr=100']['lam']) / abs(res_5d['Pr=1']['lam'])
    pr_diff_1_ad = abs(res_5d['Pr=1']['lam'] - res_5d['Adiab']['lam']) / abs(res_5d['Pr=1']['lam'])
    print(f"    Pr=1 vs Pr=100 rel diff = {pr_diff_1_100:.2e}; Pr=1 vs Adiabatic rel diff = {pr_diff_1_ad:.2e}")
    assert pr_diff_1_100 < 1e-5 and pr_diff_1_ad < 1e-5
    print(f"  [PASS] Module 5 ({time.time()-tm:.1f}s)", flush=True)

    # -------------------------------------------------------------------------
    # MODULE 6: Dimensional Torques (N m) & Length-of-Day Variations (Delta LOD)
    # -------------------------------------------------------------------------
    print("\n[Module 6] Dimensional torques & Delta-LOD estimates (Seuren Appendix A)", flush=True)
    scale_60nT = (B0_DIM * 60e-9 / MU0) * (R_CORE ** 3)
    scale_100nT = (B0_DIM * 100e-9 / MU0) * (R_CORE ** 3)
    u_04_nd = (0.4e3 / SEC_PER_YR) / V_A

    ge_s_phys = p2[0.0][3]['G_eta_over_br'] * scale_60nT
    gn_s_phys = p2[0.0][3]['G_nu_over_br'] * scale_60nT
    ge_s_kore = p2[0.0][3]['G_eta_kore_L1'] * scale_60nT
    gn_s_kore = 2.0 * p2[0.0][3]['G_nu_over_br'] / p2[0.0][3]['br_L1_over_L2'] * scale_60nT
    dlod_s_phys = dlod_ms(ge_s_phys, p2[0.0][0].imag)
    dlod_s_nu_phys = dlod_ms(gn_s_phys, p2[0.0][0].imag)
    dlod_s_kore = dlod_ms(ge_s_kore, p2[0.0][0].imag)
    dlod_s_nu_kore = dlod_ms(gn_s_kore, p2[0.0][0].imag)
    print(f"  Seuren TA (60 nT, physical L2 RMS): G_eta={ge_s_phys:.3e} Nm (dLOD={dlod_s_phys:.3f} ms), "
          f"G_nu={gn_s_phys:.3e} Nm (dLOD={dlod_s_nu_phys:.2f} ms)")
    print(f"  Seuren TA (60 nT, 2/L1 convention, L1/L2={p2[0.0][3]['br_L1_over_L2']:.2f}): "
          f"G_eta={ge_s_kore:.3e} Nm (dLOD={dlod_s_kore:.3f} ms), "
          f"G_nu={gn_s_kore:.3e} Nm (dLOD={dlod_s_nu_kore:.2f} ms) [published: ~3e16 Nm, ~0.05 ms]")
    assert 2.2e16 < ge_s_kore < 3.4e16 and 4.8e16 < ge_s_phys < 5.8e16

    ge_e_u = GAMMA_0 * u_04_nd * p2[1.0][3]['G_eta_over_uphi']
    gn_e_u = GAMMA_0 * u_04_nd * p2[1.0][3]['G_nu_over_uphi']
    print(f"  Earth  TA (0.4 km/yr): G_eta={ge_e_u:.3e} Nm (dLOD={dlod_ms(ge_e_u, p2[1.0][0].imag):.4f} ms), "
          f"G_nu={gn_e_u:.3e} Nm (dLOD={dlod_ms(gn_e_u, p2[1.0][0].imag)*1e3:.3f} us)")

    for label, g_br, w in [
        ("Earth neutral MC (gravest w=0.0147)", sim_res[1e-4]['G_eta_over_br'], sim_res[1e-4]['w']),
        ("Earth neutral MC (peak    w=0.0254)", e_neut_peak['G_eta_over_br'], e_neut_peak['w']),
        ("Earth MAC N0^2=0.01 (w=0.0421)",      m_001a['G_eta_over_br'], m_001a['w']),
        ("Earth MAC N0^2=0.10 (w=0.1064)",      m_010['G_eta_over_br'], m_010['w']),
        ("Earth MAC N0^2=0.36 (w=0.2025)",      m_036['G_eta_over_br'], m_036['w']),
    ]:
        G_Nm = g_br * scale_100nT
        dl = dlod_ms(G_Nm, w)
        print(f"  {label:36s} (100 nT): G_eta={G_Nm:.3e} Nm, dLOD={dl:.4f} ms ({dl*1e3:.2f} us)")
    assert dlod_ms(m_010['G_eta_over_br'] * scale_100nT, m_010['w']) > 0.18
    assert dlod_ms(m_036['G_eta_over_br'] * scale_100nT, m_036['w']) > 0.20
    print("  [PASS] Module 6", flush=True)

    dt_tot = time.time() - t_start
    print("\n" + "=" * 78)
    print(f"ALL 6 VERIFICATION MODULES PASSED CLEANLY in {dt_tot:.1f} s!")
    print("=" * 78)


if __name__ == '__main__':
    run_verification()
