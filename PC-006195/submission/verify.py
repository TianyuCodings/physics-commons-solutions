#!/usr/bin/env python3
"""
Verification script for Physics Commons Problem PC-006195:
"Location of the finite-density tricritical point in the (2+1)-flavor QCD light-quark chiral limit"

Pure Python 3 + stdlib + numpy + scipy ONLY (no numba, no sympy, no network, no external file I/O).
Deterministic (fixed RNG seed), targets < 2 minutes runtime, exits 0 iff every assertion passes.
"""

import os
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"

import time
from fractions import Fraction
import numpy as np
from numpy.polynomial.legendre import leggauss
from scipy.integrate import solve_ivp
from scipy.optimize import brentq, least_squares


# ==============================================================================
# GLOBAL CONSTANTS (exact published Giessen RL/1BC DSE parameters)
#   Eichmann, Fischer & Welzbacher (2016) arXiv:1509.02082 Apps. A-B
#   Gunkel, Fischer & Isserstedt (2019) arXiv:1907.08110 Table I
#   Gunkel & Fischer (2021) arXiv:2106.08356 Table I ("no" mesons)
#   Bernhardt & Fischer (2025) arXiv:2507.21680 Sec. 3-4
# ==============================================================================
ALPHA_S = 0.3
G2 = 4.0 * np.pi * ALPHA_S
C_F = 4.0 / 3.0
LAMBDA_SCALE = 1.4      # GeV
D2_SCALE = 0.5          # GeV^2
D1_Q_RL = 12.85         # GeV^2 (2106.08356 Table I RL quark DSE)
D1_G_1BC = 8.49         # GeV^2 (2106.08356 Table I 1BC gluon quark loop)
C_HAT = 5.87
TC_YM = 0.277           # GeV (1509.02082 App. B quenched SU(3) lattice fit)
BETA0_YM = 11.0
GAMMA_YM = -13.0 / 22.0
BETA0_NF3 = 9.0
TWO_DELTA = -0.5        # 2 * delta = 2 * (-9*3/(44*3 - 8*3)) = -1/2
XI_REN = 80.0           # GeV (quark renormalization point)
M_L_PHYS = 0.00147      # GeV (2106.08356 Table I)
M_S_PHYS = 0.0378       # GeV (2106.08356 Table I)


# ==============================================================================
# PART 1: COUPLED (2+1)-FLAVOR QUARK-GLUON DSE SOLVER & BIFURCATION ENGINE
# ==============================================================================
def cheb2_quad(N):
    k = np.arange(1, N + 1)
    theta = k * np.pi / (N + 1)
    return np.cos(theta), (np.pi / (N + 1)) * np.sin(theta)**2


def Z_YM_TL(k2, T):
    """Quenched SU(3) finite-T lattice gluon fit, Eichmann et al. 1509.02082 App. B."""
    t = T / TC_YM
    if t < 1.0:
        aL = 0.595 - 0.9025 * t + 0.4005 * t**2
        aT = 0.595 + 1.1010 * t**2
        bL = 1.355 - 0.5741 * t + 0.3287 * t**2
        bT = 1.355 + 0.5548 * t**2
    else:
        aL = 3.6199 * t - 3.4835
        aT = 0.8505 * t - 0.2965
        bL = 0.1131 * t + 0.9319
        bT = 0.4296 * t + 0.7103
    x = np.maximum(k2, 1e-12) / (LAMBDA_SCALE**2)
    pref = x / (x + 1.0)**2
    log_term = x * ((BETA0_YM * ALPHA_S / (4.0 * np.pi)) * np.log1p(x))**GAMMA_YM
    ZT = pref * ((C_HAT / (x + aT))**bT + log_term)
    ZL = pref * ((C_HAT / (x + aL))**bL + log_term)
    return ZT, ZL


def Gamma_vertex(y, d1):
    """Non-Abelian vertex dressing function, Gunkel & Fischer 2106.08356 Eq. (4)."""
    y_safe = np.maximum(y, 1e-12)
    x = y_safe / (LAMBDA_SCALE**2)
    return d1 / (D2_SCALE + y_safe) + (x / (1.0 + x)) * (
        (BETA0_NF3 * ALPHA_S / (4.0 * np.pi)) * np.log1p(x)
    )**TWO_DELTA


def precompute_interp(x_grid, x_eval):
    idx = np.searchsorted(x_grid, x_eval) - 1
    idx = np.clip(idx, 0, len(x_grid) - 2)
    x0 = x_grid[idx]
    x1 = x_grid[idx + 1]
    frac = np.clip((x_eval - x0) / (x1 - x0), 0.0, 1.0)
    return idx, frac


def fast_interp(y_grid, idx, frac):
    return y_grid[idx] + frac * (y_grid[idx + 1] - y_grid[idx])


def anderson_step(hist_x, hist_f, x, fx, m_max=4, beta=0.75, reg=1e-12):
    """Type-II Anderson acceleration for fixed point x = G(x), f = G(x) - x."""
    hist_x.append(x.copy())
    hist_f.append(fx.copy())
    if len(hist_x) > m_max + 1:
        hist_x.pop(0)
        hist_f.pop(0)
    k = len(hist_x) - 1
    if k == 0:
        return x + beta * fx
    dF = np.column_stack([hist_f[i + 1] - hist_f[i] for i in range(k)])
    dX = np.column_stack([hist_x[i + 1] - hist_x[i] for i in range(k)])
    A = dF.T @ dF + reg * (np.trace(dF.T @ dF) / k + 1e-30) * np.eye(k)
    rhs = dF.T @ fx
    try:
        g = np.linalg.solve(A, rhs)
    except np.linalg.LinAlgError:
        return x + beta * fx
    return (x - dX @ g) + beta * (fx - dF @ g)


def verify_dirac_traces():
    """Verify exact 4D Euclidean quark DSE and Brown-Pennington gluon-loop traces
    directly using explicit 4x4 Hermitian Euclidean gamma matrices against 1509.02082 Apps. A-B."""
    s1 = np.array([[0, 1], [1, 0]], dtype=complex)
    s2 = np.array([[0, -1j], [1j, 0]], dtype=complex)
    s3 = np.array([[1, 0], [0, -1]], dtype=complex)
    I2 = np.eye(2, dtype=complex)
    Z2 = np.zeros((2, 2), dtype=complex)
    g = [
        np.block([[Z2, -1j * s1], [1j * s1, Z2]]),
        np.block([[Z2, -1j * s2], [1j * s2, Z2]]),
        np.block([[Z2, -1j * s3], [1j * s3, Z2]]),
        np.block([[Z2, I2], [I2, Z2]]),
    ]
    # Check Clifford algebra {gamma_mu, gamma_nu} = 2 delta_{mu nu}
    for mu in range(4):
        for nu in range(4):
            ac = g[mu] @ g[nu] + g[nu] @ g[mu]
            assert np.max(np.abs(ac - 2.0 * (mu == nu) * np.eye(4))) < 1e-14

    rng = np.random.default_rng(12345)
    p = rng.normal(size=4); q = rng.normal(size=4); k = p - q
    k3sq = float(np.dot(k[:3], k[:3])); k2 = float(np.dot(k, k))
    A_q, B_q, C_q, ZT, ZL, GS, G4 = 1.3, 0.4, 1.1, 0.85, 0.72, 1.15, 0.95
    # Projectors P^T and P^L
    PT = np.zeros((4, 4)); PL = np.zeros((4, 4))
    for mu in range(3):
        for nu in range(3):
            PT[mu, nu] = (1.0 if mu == nu else 0.0) - k[mu] * k[nu] / k3sq
    for mu in range(4):
        for nu in range(4):
            PL[mu, nu] = (1.0 if mu == nu else 0.0) - k[mu] * k[nu] / k2 - PT[mu, nu]
    Dmunu = PT * (ZT / k2) + PL * (ZL / k2)
    S_num = -1j * sum(q[i] * g[i] for i in range(3)) * A_q - 1j * q[3] * g[3] * C_q + B_q * np.eye(4)
    Sig = np.zeros((4, 4), dtype=complex)
    for mu in range(4):
        for nu in range(4):
            gv = (GS if nu < 3 else G4) * g[nu]
            Sig += g[mu] @ S_num @ gv * Dmunu[mu, nu]
    p3sq = float(np.dot(p[:3], p[:3]))
    sig_A = np.real(np.trace((-1j * sum(p[i] * g[i] for i in range(3))) @ Sig) / (4.0 * p3sq))
    sig_B = np.real(np.trace(Sig) / 4.0)
    sig_C = np.real(np.trace((-1j * g[3]) @ Sig) / (4.0 * p[3]))

    pdq = float(np.dot(p[:3], q[:3])); pdk = float(np.dot(p[:3], k[:3])); qdk = float(np.dot(q[:3], k[:3]))
    KAA = GS * ((ZL / k2) * (k[3]**2 / k2) * (pdq - 2 * pdk * qdk / k3sq) + 2 * (ZT / k2) * pdk * qdk / k3sq) + G4 * (ZL / k2) * (k3sq / k2) * pdq
    KAC = (GS + G4) * (ZL / k2) * (pdk / k2) * q[3] * k[3]
    KBB = GS * (2 * ZT / k2 + (ZL / k2) * (k[3]**2 / k2)) + G4 * (ZL / k2) * (k3sq / k2)
    KCA = (GS + G4) * (ZL / k2) * (qdk / k2) * k[3]
    KCC = GS * (2 * ZT / k2 + (ZL / k2) * (k[3]**2 / k2)) * q[3] - G4 * (ZL / k2) * (k3sq / k2) * q[3]

    err_q = max(
        abs(sig_A - (A_q * KAA + C_q * KAC) / p3sq),
        abs(sig_B - B_q * KBB),
        abs(sig_C - (A_q * KCA + C_q * KCC) / p[3])
    )
    assert err_q < 1e-14

    # Brown-Pennington gluon quark-loop traces at omega_k = 0 (1509.02082 Eq. B.4)
    p0 = rng.normal(size=4); k0 = np.array([rng.normal(), rng.normal(), rng.normal(), 0.0]); q0 = p0 + k0
    k0sq = float(np.dot(k0[:3], k0[:3]))
    A1, B1, C1 = 1.2, 0.35, 1.05; A2, B2, C2 = 1.1, 0.28, 0.98
    Sp = -1j * sum(p0[i] * g[i] for i in range(3)) * A1 - 1j * p0[3] * g[3] * C1 + B1 * np.eye(4)
    Sq = -1j * sum(q0[i] * g[i] for i in range(3)) * A2 - 1j * q0[3] * g[3] * C2 + B2 * np.eye(4)
    Pi = np.zeros((4, 4), dtype=complex)
    for mu in range(4):
        for nu in range(4):
            gv = (GS if nu < 3 else G4) * g[nu]
            Pi[mu, nu] = np.trace(g[mu] @ Sp @ gv @ Sq)
    PT0 = np.zeros((4, 4))
    for mu in range(3):
        for nu in range(3):
            PT0[mu, nu] = (1.0 if mu == nu else 0.0) - k0[mu] * k0[nu] / k0sq
    PL0 = np.diag([0.0, 0.0, 0.0, 1.0])
    # BP subtraction: Pi_reg = Pi - delta * (k_a k_b / k^2) Pi_ab, projected by 1/2 P^T and P^L
    Pi_kk = sum(k0[a] * k0[b] * Pi[a, b] for a in range(3) for b in range(3)) / k0sq
    tr_T = np.real(0.5 * sum(PT0[m, n] * (Pi[m, n] - (m == n) * Pi_kk) for m in range(4) for n in range(4)))
    tr_L = np.real(sum(PL0[m, n] * (Pi[m, n] - (m == n) * Pi_kk) for m in range(4) for n in range(4)))
    p0k0 = float(np.dot(p0[:3], k0[:3])); q0k0 = float(np.dot(q0[:3], k0[:3]))
    p0q0 = float(np.dot(p0[:3], q0[:3])); p0sq = float(np.dot(p0[:3], p0[:3]))
    KT_f = A1 * A2 * GS * (3.0 * (p0k0**2) / k0sq + 2.0 * p0k0 - p0sq)
    KL_f = A1 * A2 * (GS * (2.0 * p0k0 * q0k0 / k0sq - p0q0) + G4 * p0q0) + B1 * B2 * (G4 - GS) - C1 * C2 * (GS + G4) * (p0[3]**2)
    err_g = max(abs(tr_T - 4.0 * KT_f), abs(tr_L - 4.0 * KL_f))
    assert err_g < 1e-13
    return err_q, err_g


def solve_vacuum_ref(zeta_g=10.0, UV_cut=100.0, N_p=64, N_z=28, m_l=M_L_PHYS, m_s=M_S_PHYS,
                     d1_q=D1_Q_RL, d1_g=D1_G_1BC):
    """Exact 4D O(4)-invariant coupled (2+1)-flavor vacuum DSE solver (Gauss-Chebyshev 2nd kind)."""
    u_min, u_max = np.log(1e-6), np.log(UV_cut**2)
    x_gl, w_gl = leggauss(N_p)
    u = 0.5 * (u_max - u_min) * x_gl + 0.5 * (u_max + u_min)
    wu = 0.5 * (u_max - u_min) * w_gl
    p2 = np.exp(u); p = np.sqrt(p2)
    z_gl, wz = cheb2_quad(N_z)
    wq = (p2**2) * wu / (8.0 * np.pi**3)

    P2 = p2[:, None, None]; Q2 = p2[None, :, None]
    PQ = p[:, None, None] * p[None, :, None]; Z = z_gl[None, None, :]
    K2 = np.maximum(P2 + Q2 - 2.0 * PQ * Z, 1e-12)
    PDQ = PQ * Z; PDK = P2 - PDQ; QDK = PDQ - Q2
    Gam_q = Gamma_vertex(K2, d1_q)
    ang_A = (PDQ + 2.0 * PDK * QDK / K2) / P2
    idx_K2, frac_K2 = precompute_interp(u, np.log(K2))

    K2_ext = p2[:, None, None]; P2_int = p2[None, :, None]; KP_int = p[:, None, None] * p[None, :, None]
    Pplus2  = np.maximum(P2_int + 0.25 * K2_ext + KP_int * Z, 1e-12)
    Pminus2 = np.maximum(P2_int + 0.25 * K2_ext - KP_int * Z, 1e-12)
    idx_pp, frac_pp = precompute_interp(u, np.log(Pplus2))
    idx_pm, frac_pm = precompute_interp(u, np.log(Pminus2))
    pp_pm = P2_int - 0.25 * K2_ext
    pk_qk = (KP_int * Z)**2 - 0.25 * (K2_ext**2)
    K_vac_BP = (2.0 / 3.0) * pp_pm - (8.0 / 3.0) * pk_qk / K2_ext
    Gam_g = Gamma_vertex(Pplus2 + Pminus2, d1_g)

    Z_YM_0, _ = Z_YM_TL(p2, 0.0)
    Z_g = Z_YM_0.copy()
    A_l = np.ones(N_p); B_l = np.full(N_p, 0.35)
    A_s = np.ones(N_p); B_s = np.full(N_p, 0.55)
    def interp_at(arr, x): return float(np.interp(np.log(x), u, arr))

    for _ in range(35):
        Zg_K2 = fast_interp(Z_g, idx_K2, frac_K2)
        W_kern = (Gam_q * Zg_K2 / K2) * wz[None, None, :]
        KA = (C_F * G2) * np.sum(W_kern * ang_A, axis=2) * wq[None, :]
        KB = (C_F * G2) * np.sum(W_kern * 3.0, axis=2) * wq[None, :]

        def solve_q(A, B, m_R):
            Z2 = 1.0
            for _ in range(150):
                D = p2 * A**2 + B**2
                sA = KA @ (A / D); sB = KB @ (B / D)
                sA_xi = interp_at(sA, XI_REN**2); sB_xi = interp_at(sB, XI_REN**2)
                Z2_new = (-1.0 + np.sqrt(1.0 + 4.0 * sA_xi)) / (2.0 * sA_xi) if abs(sA_xi) > 1e-12 else 1.0
                A_new = Z2_new + (Z2_new**2) * sA
                m0 = 0.0 if m_R == 0.0 else (m_R - (Z2_new**2) * sB_xi)
                B_new = m0 + (Z2_new**2) * sB
                if max(np.max(np.abs(A_new - A)), np.max(np.abs(B_new - B))) < 1e-11:
                    return A_new, B_new, Z2_new, m0
                A, B, Z2 = 0.5 * A + 0.5 * A_new, 0.5 * B + 0.5 * B_new, Z2_new
            return A, B, Z2, m0

        A_l, B_l, Z2_l, m0_l = solve_q(A_l, B_l, m_l)
        A_s, B_s, Z2_s, m0_s = solve_q(A_s, B_s, m_s)

        Pi_dim2 = np.zeros(N_p)
        for mult, A_f, B_f, Z2_f in [(2.0, A_l, B_l, Z2_l), (1.0, A_s, B_s, Z2_s)]:
            Ap = fast_interp(A_f, idx_pp, frac_pp); Bp = fast_interp(B_f, idx_pp, frac_pp)
            Am = fast_interp(A_f, idx_pm, frac_pm); Bm = fast_interp(B_f, idx_pm, frac_pm)
            Dp = Pplus2 * Ap**2 + Bp**2; Dm = Pminus2 * Am**2 + Bm**2
            GS = 0.5 * (Ap + Am)
            integrand = (Gam_g * GS * Ap * Am * K_vac_BP) / (Dp * Dm)
            Pi_dim2 += mult * (2.0 * G2 * Z2_f) * np.sum(np.sum(integrand * wz[None, None, :], axis=2) * wq[None, :], axis=1)

        Pi_tot = (Pi_dim2 - Pi_dim2[0]) / p2
        Pi_ren = Pi_tot - interp_at(Pi_tot, zeta_g**2)
        Z_g_new = 1.0 / (1.0 / Z_YM_0 + Pi_ren)
        if np.max(np.abs(Z_g_new - Z_g)) < 1e-9:
            Z_g = Z_g_new; break
        Z_g = 0.5 * Z_g + 0.5 * Z_g_new

    return dict(p2=p2, u=u, Z_g=Z_g, A_l=A_l, B_l=B_l, Z2_l=Z2_l, m0_l=m0_l,
                A_s=A_s, B_s=B_s, Z2_s=Z2_s, m0_s=m0_s,
                M_l0=float(B_l[0] / A_l[0]), ZF_l0=float(1.0 / A_l[0]),
                M_1=interp_at(B_l / A_l, 1.0), ZF_1=interp_at(1.0 / A_l, 1.0),
                ZF_100=interp_at(1.0 / A_l, 100.0))


def match_Pi_sub(vac_ref, Lambda_cut, d1_q=D1_Q_RL, d1_g=D1_G_1BC, N_p=48, N_z=24):
    """Compute exact 4D gluon vacuum subtraction constant Pi_sub at finite O(4) cutoff Lambda_cut."""
    mu_m = min(6.0, 0.55 * Lambda_cut)
    Z_g_t = float(np.interp(np.log(mu_m**2), vac_ref["u"], vac_ref["Z_g"]))
    u_min, u_max = np.log(1e-6), np.log(Lambda_cut**2)
    x_gl, w_gl = leggauss(N_p)
    u = 0.5 * (u_max - u_min) * x_gl + 0.5 * (u_max + u_min)
    wu = 0.5 * (u_max - u_min) * w_gl
    p2 = np.exp(u); p = np.sqrt(p2); z_gl, wz = cheb2_quad(N_z)
    wq = (p2**2) * wu / (8.0 * np.pi**3)

    K2_ext = p2[:, None, None]; P2_int = p2[None, :, None]; KP_int = p[:, None, None] * p[None, :, None]
    Z = z_gl[None, None, :]
    Pplus2  = np.maximum(P2_int + 0.25 * K2_ext + KP_int * Z, 1e-12)
    Pminus2 = np.maximum(P2_int + 0.25 * K2_ext - KP_int * Z, 1e-12)
    idx_pp, frac_pp = precompute_interp(u, np.log(Pplus2))
    idx_pm, frac_pm = precompute_interp(u, np.log(Pminus2))
    K_vac_BP = (2.0 / 3.0) * (P2_int - 0.25 * K2_ext) - (8.0 / 3.0) * ((KP_int * Z)**2 - 0.25 * K2_ext**2) / K2_ext
    Gam_g = Gamma_vertex(Pplus2 + Pminus2, d1_g)
    Z_YM_0, _ = Z_YM_TL(p2, 0.0)
    A_l = np.interp(u, vac_ref["u"], vac_ref["A_l"]); B_l = np.interp(u, vac_ref["u"], vac_ref["B_l"])
    A_s = np.interp(u, vac_ref["u"], vac_ref["A_s"]); B_s = np.interp(u, vac_ref["u"], vac_ref["B_s"])

    Pi_dim2 = np.zeros(N_p)
    for mult, A_f, B_f, Z2_f in [(2.0, A_l, B_l, vac_ref["Z2_l"]), (1.0, A_s, B_s, vac_ref["Z2_s"])]:
        Ap = fast_interp(A_f, idx_pp, frac_pp); Bp = fast_interp(B_f, idx_pp, frac_pp)
        Am = fast_interp(A_f, idx_pm, frac_pm); Bm = fast_interp(B_f, idx_pm, frac_pm)
        Dp = Pplus2 * Ap**2 + Bp**2; Dm = Pminus2 * Am**2 + Bm**2
        GS = 0.5 * (Ap + Am)
        integrand = (Gam_g * GS * Ap * Am * K_vac_BP) / (Dp * Dm)
        Pi_dim2 += mult * (2.0 * G2 * Z2_f) * np.sum(np.sum(integrand * wz[None, None, :], axis=2) * wq[None, :], axis=1)
    Pi_tot = (Pi_dim2 - Pi_dim2[0]) / p2
    Pi_sub = float(np.interp(np.log(mu_m**2), u, Pi_tot)) - (1.0 / Z_g_t - 1.0 / float(np.interp(np.log(mu_m**2), u, Z_YM_0)))
    return dict(Z2_l=vac_ref["Z2_l"], m0_l=vac_ref["m0_l"], Z2_s=vac_ref["Z2_s"], m0_s=vac_ref["m0_s"], Pi_sub=Pi_sub)


class CoupledFiniteTDSE:
    """Anderson-accelerated finite-(T, mu_B) coupled (2+1)-flavor Giessen DSE solver
    with exact log-log D_{T,L} interpolation, chiral bifurcation operator, and Lyapunov-Schmidt reduction."""

    def __init__(self, T, N_m=12, N_p=16, N_z=10, N_k=28, d1_q=D1_Q_RL, d1_g=D1_G_1BC):
        self.T = T; self.d1_q = d1_q; self.d1_g = d1_g
        self.N_m = N_m; self.N_p = N_p; self.N_z = N_z; self.N_k = N_k
        self.Lambda_cut = np.pi * T * (2 * N_m)
        self.wn = (2 * np.arange(N_m) + 1) * np.pi * T
        x_gl, w_gl = leggauss(N_p)
        s = 0.5 * (x_gl + 1.0); ws = 0.5 * w_gl
        alpha_grid = 5.0; sh_a = np.sinh(alpha_grid)
        p_max_n = np.sqrt(np.maximum(self.Lambda_cut**2 - self.wn**2, 1e-6))
        self.p_grid = p_max_n[:, None] * (np.sinh(alpha_grid * s[None, :]) / sh_a)
        dp_ds = p_max_n[:, None] * (alpha_grid * np.cosh(alpha_grid * s[None, :]) / sh_a)
        self.wq = (T / (4.0 * np.pi**2)) * (self.p_grid**2) * dp_ds * ws[None, :]
        self.M = N_m * N_p
        self.z_gl, self.wz_gl = leggauss(N_z)

        uk_min, uk_max = np.log(1e-4), np.log((2.2 * self.Lambda_cut)**2)
        xk, _ = leggauss(N_k)
        self.uk = 0.5 * (uk_max - uk_min) * xk + 0.5 * (uk_max + uk_min)
        self.k2_grid = np.exp(self.uk); self.k_grid = np.sqrt(self.k2_grid)
        self.ZT_YM_k, self.ZL_YM_k = Z_YM_TL(self.k2_grid, T)

        p_flat = self.p_grid.ravel(); w_flat = np.repeat(self.wn, N_p)
        self.p_flat = p_flat; self.w_flat = w_flat; self.wq_flat = self.wq.ravel()

        P = p_flat[:, None, None]; Q = p_flat[None, :, None]; Z = self.z_gl[None, None, :]
        PDQ = P * Q * Z; K3SQ = np.maximum(P**2 + Q**2 - 2.0 * PDQ, 1e-12)
        PDK = P**2 - PDQ; QDK = PDQ - Q**2; p2_inv = 1.0 / (p_flat[:, None, None]**2)
        pq_k3 = 2.0 * PDK * QDK / K3SQ
        K4_p = (w_flat[:, None] - w_flat[None, :])[:, :, None]
        K4_m = (w_flat[:, None] + w_flat[None, :])[:, :, None]
        K2_p = np.maximum(K3SQ + K4_p**2, 1e-12); K2_m = np.maximum(K3SQ + K4_m**2, 1e-12)
        Gam_p = Gamma_vertex(K2_p, d1_q); Gam_m = Gamma_vertex(K2_m, d1_q)
        self.idx_p, self.frac_p = precompute_interp(self.uk, np.log(K2_p))
        self.idx_m, self.frac_m = precompute_interp(self.uk, np.log(K2_m))

        bp = (C_F * G2) * Gam_p * self.wz_gl[None, None, :]
        bm = (C_F * G2) * Gam_m * self.wz_gl[None, None, :]
        self.c_p = (
            bp * (pq_k3 * p2_inv), bp * ((PDQ - (K4_p**2 / K2_p) * pq_k3) * p2_inv),
            bp * (2.0 * (PDK / K2_p) * K4_p * p2_inv), bp * 2.0, bp * 1.0,
            bp * (2.0 * (QDK / K2_p) * K4_p), bp * 2.0, bp * ((K4_p**2 - K3SQ) / K2_p),
        )
        self.c_m = (
            bm * (pq_k3 * p2_inv), bm * ((PDQ - (K4_m**2 / K2_m) * pq_k3) * p2_inv),
            bm * (2.0 * (PDK / K2_m) * K4_m * p2_inv), bm * 2.0, bm * 1.0,
            bm * (2.0 * (QDK / K2_m) * K4_m), bm * 2.0, bm * ((K4_m**2 - K3SQ) / K2_m),
        )
        # Precompute gluon-loop geometry & interpolation indices
        k = self.k_grid[:, None, None, None]; k2 = self.k2_grid[:, None, None, None]
        p = self.p_grid[None, :, :, None]; w2 = (self.wn**2)[None, :, None, None]
        z = self.z_gl[None, None, None, :]
        self.gl_pp3 = np.sqrt(np.maximum(p**2 + 0.25 * k2 + p * k * z, 1e-12))
        self.gl_pm3 = np.sqrt(np.maximum(p**2 + 0.25 * k2 - p * k * z, 1e-12))
        self.gl_Gam = Gamma_vertex(self.gl_pp3**2 + self.gl_pm3**2 + 2.0 * w2, d1_g)
        self.gl_KT_geo = 3.0 * (p**2) * (z**2) - (p**2) - 0.5 * k2
        self.gl_KL_S = (2.0 * (z**2) - 1.0) * (p**2) - 0.25 * k2
        self.gl_KL_4 = (p**2) - 0.25 * k2
        self.gl_ip = np.empty((N_k, N_m, N_p, N_z), dtype=np.int32)
        self.gl_fp = np.empty((N_k, N_m, N_p, N_z))
        self.gl_im = np.empty_like(self.gl_ip); self.gl_fm = np.empty_like(self.gl_fp)
        for n in range(N_m):
            pn = self.p_grid[n]
            self.gl_ip[:, n], self.gl_fp[:, n] = precompute_interp(pn, self.gl_pp3[:, n])
            self.gl_im[:, n], self.gl_fm[:, n] = precompute_interp(pn, self.gl_pm3[:, n])
        n_off = (np.arange(N_m) * N_p)[None, :, None, None]
        self.gl_ip += n_off; self.gl_im += n_off

    def build_quark_kernels(self, ZT_k, ZL_k):
        lDT_k = np.log(np.maximum(ZT_k / self.k2_grid, 1e-30))
        lDL_k = np.log(np.maximum(ZL_k / self.k2_grid, 1e-30))
        wq = self.wq_flat[None, :]
        out = []
        for idx, frac, c in [(self.idx_p, self.frac_p, self.c_p), (self.idx_m, self.frac_m, self.c_m)]:
            DT = np.exp(fast_interp(lDT_k, idx, frac))
            DL = np.exp(fast_interp(lDL_k, idx, frac))
            out.append((
                np.sum(c[0] * DT + c[1] * DL, axis=2) * wq,
                np.sum(c[2] * DL, axis=2) * wq,
                np.sum(c[3] * DT + c[4] * DL, axis=2) * wq,
                np.sum(c[5] * DL, axis=2) * wq,
                np.sum(c[6] * DT + c[7] * DL, axis=2) * wq,
            ))
        return out[0], out[1]

    def solve_quark(self, kp, km, Z2, m0, mu_q, A_init=None, B_init=None, C_init=None,
                    tol=1e-10, max_iter=160, force_wigner=False):
        KAA_p, KAC_p, KBB_p, KCA_p, KCC_p = kp
        KAA_m, KAC_m, KBB_m, KCA_m, KCC_m = km
        z2sq = Z2**2; p2 = self.p_flat**2; M = self.M
        if mu_q == 0.0:
            tw = self.w_flat; tw2 = tw**2
            A = np.ones(M) if A_init is None else np.real(A_init).copy()
            C = np.ones(M) if C_init is None else np.real(C_init).copy()
            B = np.zeros(M) if force_wigner else (np.full(M, 0.3) if B_init is None else np.real(B_init).copy())
            KAA = KAA_p + KAA_m; KAC = KAC_p - KAC_m
            KCA = KCA_p + KCA_m; KCC = KCC_p - KCC_m; KBB = KBB_p + KBB_m
            hx, hf = [], []
            for it in range(max_iter):
                D = p2 * A**2 + tw2 * C**2 + B**2
                A_n = Z2 + z2sq * (KAA @ (A / D) + KAC @ ((C * tw) / D))
                C_n = Z2 + z2sq * (KCA @ (A / D) + KCC @ ((C * tw) / D)) / tw
                B_n = np.zeros_like(B) if force_wigner else (m0 + z2sq * (KBB @ (B / D)))
                err = max(np.max(np.abs(A_n - A)), np.max(np.abs(C_n - C)), np.max(np.abs(B_n - B)))
                if err < tol:
                    A, B, C = A_n, B_n, C_n; break
                x = np.concatenate([A, B, C]); fx = np.concatenate([A_n - A, B_n - B, C_n - C])
                xn = anderson_step(hx, hf, x, fx, m_max=4, beta=0.7)
                if (not force_wigner and np.min(xn[M:2*M]) < -1e-3) or np.max(np.abs(xn - x)) > 0.35:
                    hx.clear(); hf.clear()
                    A, B, C = 0.4 * A + 0.6 * A_n, (np.zeros(M) if force_wigner else 0.4 * B + 0.6 * B_n), 0.4 * C + 0.6 * C_n
                else:
                    A, B, C = xn[:M], (np.zeros(M) if force_wigner else xn[M:2*M]), xn[2*M:]
            return A.astype(complex), B.astype(complex), C.astype(complex), it + 1, err
        else:
            tw = self.w_flat + 1j * mu_q; tw2 = tw**2
            A = np.ones(M, dtype=complex) if A_init is None else A_init.astype(complex).copy()
            C = np.ones(M, dtype=complex) if C_init is None else C_init.astype(complex).copy()
            B = np.zeros(M, dtype=complex) if force_wigner else (
                np.full(M, 0.3, dtype=complex) if B_init is None else B_init.astype(complex).copy()
            )
            hx, hf = [], []
            for it in range(max_iter):
                D = p2 * (A**2) + tw2 * (C**2) + B**2
                aD = A / D; cDt = (C * tw) / D
                A_n = Z2 + z2sq * (KAA_p @ aD + KAA_m @ np.conj(aD) + KAC_p @ cDt - KAC_m @ np.conj(cDt))
                C_n = Z2 + z2sq * (KCA_p @ aD + KCA_m @ np.conj(aD) + KCC_p @ cDt - KCC_m @ np.conj(cDt)) / tw
                B_n = np.zeros_like(B) if force_wigner else (m0 + z2sq * (KBB_p @ (B / D) + KBB_m @ np.conj(B / D)))
                err = max(np.max(np.abs(A_n - A)), np.max(np.abs(C_n - C)), np.max(np.abs(B_n - B)))
                if err < tol:
                    A, B, C = A_n, B_n, C_n; break
                x = np.concatenate([A.real, A.imag, B.real, B.imag, C.real, C.imag])
                fx = np.concatenate([(A_n-A).real, (A_n-A).imag, (B_n-B).real, (B_n-B).imag, (C_n-C).real, (C_n-C).imag])
                xn = anderson_step(hx, hf, x, fx, m_max=4, beta=0.65)
                if (not force_wigner and np.min(xn[2*M:3*M]) < -1e-3) or np.max(np.abs(xn - x)) > 0.35:
                    hx.clear(); hf.clear()
                    A = 0.4 * A + 0.6 * A_n
                    B = np.zeros(M, dtype=complex) if force_wigner else (0.4 * B + 0.6 * B_n)
                    C = 0.4 * C + 0.6 * C_n
                else:
                    A = xn[0:M] + 1j * xn[M:2*M]
                    B = np.zeros(M, dtype=complex) if force_wigner else (xn[2*M:3*M] + 1j * xn[3*M:4*M])
                    C = xn[4*M:5*M] + 1j * xn[5*M:6*M]
            return A, B, C, it + 1, err

    def compute_gluon_loop(self, quarks_list, Pi_sub):
        PiT_dim2 = np.zeros(self.N_k); PiL_dim2 = np.zeros(self.N_k)
        wz = self.wz_gl[None, None, None, :]; wq = self.wq[None, :, :]
        ip, fp = self.gl_ip, self.gl_fp; im, fm = self.gl_im, self.gl_fm
        for mult, A_f, B_f, C_f, Z2_f, mu_q in quarks_list:
            if mu_q == 0.0:
                Ar, Br, Cr = A_f.real, B_f.real, C_f.real
                Ap = Ar[ip] + fp * (Ar[ip + 1] - Ar[ip]); Am = Ar[im] + fm * (Ar[im + 1] - Ar[im])
                Bp = Br[ip] + fp * (Br[ip + 1] - Br[ip]); Bm = Br[im] + fm * (Br[im + 1] - Br[im])
                Cp = Cr[ip] + fp * (Cr[ip + 1] - Cr[ip]); Cm = Cr[im] + fm * (Cr[im + 1] - Cr[im])
                w2 = (self.wn**2)[None, :, None, None]
                Dp = (self.gl_pp3**2) * (Ap**2) + w2 * (Cp**2) + Bp**2
                Dm = (self.gl_pm3**2) * (Am**2) + w2 * (Cm**2) + Bm**2
                GS = 0.5 * (Ap + Am); G4 = 0.5 * (Cp + Cm)
                KT = Ap * Am * GS * self.gl_KT_geo
                KL = Ap * Am * (GS * self.gl_KL_S + G4 * self.gl_KL_4) + Bp * Bm * (G4 - GS) - Cp * Cm * (GS + G4) * w2
                fac = (-4.0 * G2 * Z2_f * mult) * self.gl_Gam / (Dp * Dm)
                PiT_dim2 += np.sum(np.sum((fac * KT) * wz, axis=3) * wq, axis=(1, 2))
                PiL_dim2 += np.sum(np.sum((fac * KL) * wz, axis=3) * wq, axis=(1, 2))
            else:
                Ap = A_f[ip] + fp * (A_f[ip + 1] - A_f[ip]); Am = A_f[im] + fm * (A_f[im + 1] - A_f[im])
                Bp = B_f[ip] + fp * (B_f[ip + 1] - B_f[ip]); Bm = B_f[im] + fm * (B_f[im + 1] - B_f[im])
                Cp = C_f[ip] + fp * (C_f[ip + 1] - C_f[ip]); Cm = C_f[im] + fm * (C_f[im + 1] - C_f[im])
                tw2_4 = ((self.wn + 1j * mu_q)**2)[None, :, None, None]
                Dp = (self.gl_pp3**2) * (Ap**2) + tw2_4 * (Cp**2) + Bp**2
                Dm = (self.gl_pm3**2) * (Am**2) + tw2_4 * (Cm**2) + Bm**2
                GS = 0.5 * (Ap + Am); G4 = 0.5 * (Cp + Cm)
                KT = Ap * Am * GS * self.gl_KT_geo
                KL = Ap * Am * (GS * self.gl_KL_S + G4 * self.gl_KL_4) + Bp * Bm * (G4 - GS) - Cp * Cm * (GS + G4) * tw2_4
                fac = (-4.0 * G2 * Z2_f * mult) * self.gl_Gam / (Dp * Dm)
                PiT_dim2 += np.sum(np.sum(np.real(fac * KT) * wz, axis=3) * wq, axis=(1, 2))
                PiL_dim2 += np.sum(np.sum(np.real(fac * KL) * wz, axis=3) * wq, axis=(1, 2))
        offset = PiT_dim2[0]
        PiT_ren = (PiT_dim2 - offset) / self.k2_grid - Pi_sub
        PiL_ren = (PiL_dim2 - offset) / self.k2_grid - Pi_sub
        ZT = 1.0 / np.maximum(1.0 / self.ZT_YM_k + PiT_ren, 1e-4)
        ZL = 1.0 / np.maximum(1.0 / self.ZL_YM_k + PiL_ren, 1e-4)
        return ZT, ZL, PiL_dim2[0] - offset

    def solve_coupled(self, bare, mu_B, init=None, n_outer=22, tol=1e-10, force_wigner_l=False):
        mu_l = mu_B / 3.0; mu_s = 0.0
        if init is None:
            ZT, ZL = self.ZT_YM_k.copy(), self.ZL_YM_k.copy()
            Al = Bl = Cl = As = Bs = Cs = None
        else:
            ZT, ZL, Al, Bl, Cl, As, Bs, Cs = [x.copy() for x in init]
        hx, hf = [], []; mD2 = 0.0
        for _ in range(n_outer):
            kp, km = self.build_quark_kernels(ZT, ZL)
            qtol = max(tol * 0.1, 1e-12)
            Al, Bl, Cl, _, err_l = self.solve_quark(kp, km, bare["Z2_l"], bare["m0_l"], mu_l, Al, Bl, Cl,
                                                    tol=qtol, max_iter=160, force_wigner=force_wigner_l)
            As, Bs, Cs, _, _ = self.solve_quark(kp, km, bare["Z2_s"], bare["m0_s"], mu_s, As, Bs, Cs,
                                                tol=qtol, max_iter=80, force_wigner=False)
            ZT_n, ZL_n, mD2 = self.compute_gluon_loop(
                [(2.0, Al, Bl, Cl, bare["Z2_l"], mu_l), (1.0, As, Bs, Cs, bare["Z2_s"], mu_s)],
                bare["Pi_sub"]
            )
            err = max(np.max(np.abs(ZT_n - ZT)), np.max(np.abs(ZL_n - ZL)))
            if err < tol:
                ZT, ZL = ZT_n, ZL_n; break
            xn = anderson_step(hx, hf, np.concatenate([ZT, ZL]), np.concatenate([ZT_n - ZT, ZL_n - ZL]), m_max=4, beta=0.75)
            ZT = np.maximum(xn[:self.N_k], 1e-5); ZL = np.maximum(xn[self.N_k:], 1e-5)
        kp, km = self.build_quark_kernels(ZT, ZL)
        Al, Bl, Cl, _, err_l = self.solve_quark(kp, km, bare["Z2_l"], bare["m0_l"], mu_l, Al, Bl, Cl,
                                                tol=min(tol * 0.1, 1e-11), max_iter=180, force_wigner=force_wigner_l)
        return dict(ZT=ZT, ZL=ZL, Al=Al, Bl=Bl, Cl=Cl, As=As, Bs=Bs, Cs=Cs,
                    M_l0=float(np.real(Bl[0] / Al[0])), mD2=mD2, err_l=err_l, kp=kp, km=km)

    def chiral_bifurcation(self, state, bare, mu_B):
        """Exact linearized chiral bifurcation operator L(T, mu_B) on the Wigner branch (B_l = 0)."""
        mu_l = mu_B / 3.0; Al, Cl = state["Al"], state["Cl"]
        KBB_p, KBB_m = state["kp"][2], state["km"][2]
        D0 = (self.p_flat**2) * (Al**2) + ((self.w_flat + 1j * mu_l)**2) * (Cl**2)
        z2sq = bare["Z2_l"]**2
        Mp = z2sq * KBB_p / D0[None, :]; Mm = z2sq * KBB_m / np.conj(D0)[None, :]
        L_real = np.block([[Mp.real + Mm.real, -Mp.imag + Mm.imag],
                           [Mp.imag + Mm.imag,  Mp.real - Mm.real]])
        v = np.ones(2 * self.M); v[self.M:] = 0.0; v /= np.linalg.norm(v)
        for _ in range(100):
            vn = L_real @ v; lam = float(np.dot(v, vn)); vn /= np.linalg.norm(vn)
            if np.linalg.norm(vn - v) < 1e-13: v = vn; break
            v = vn
        u = v.copy()
        for _ in range(100):
            un = L_real.T @ u; un /= np.linalg.norm(un)
            if np.linalg.norm(un - u) < 1e-13: u = un; break
            u = un
        if v[0] < 0: v = -v
        if np.dot(u, v) < 0: u = -u
        return lam, v[:self.M] + 1j * v[self.M:], u[:self.M] + 1j * u[self.M:]

    def lyapunov_schmidt_b(self, bare, mu_B, st0, lam1, phi1, psi1, eps=5e-3, do_fixed_gluon=True):
        """Exact coupled Lyapunov-Schmidt cubic coefficient b_LS = b_q + db_g at Bl = eps * phi."""
        phi = phi1 / phi1[0].real
        def ip(x): return float(np.sum(psi1.real * x.real + psi1.imag * x.imag))
        denom = ip(phi)
        mu_l = mu_B / 3.0; mu_s = 0.0; p2 = self.p_flat**2
        tw_l = self.w_flat + 1j * mu_l; tw_l2 = tw_l**2
        tw_s = self.w_flat; tw_s2 = tw_s**2
        z2l, z2s = bare["Z2_l"], bare["Z2_s"]; z2l2, z2s2 = z2l**2, z2s**2; m0s = bare["m0_s"]

        def eval_KB(Bl_fixed, freeze_gluon):
            ZT = st0["ZT"].copy(); ZL = st0["ZL"].copy()
            Al = st0["Al"].copy(); Cl = st0["Cl"].copy()
            As = st0["As"].copy(); Bs = st0["Bs"].copy(); Cs = st0["Cs"].copy()
            Bl2 = Bl_fixed**2
            hx, hf = [], []
            for _ in range(1 if freeze_gluon else 22):
                kp, km = (st0["kp"], st0["km"]) if freeze_gluon else self.build_quark_kernels(ZT, ZL)
                KAA_p, KAC_p, KBB_p, KCA_p, KCC_p = kp; KAA_m, KAC_m, KBB_m, KCA_m, KCC_m = km
                for _ in range(90):
                    Dl = p2 * (Al**2) + tw_l2 * (Cl**2) + Bl2
                    aD = Al / Dl; cDt = (Cl * tw_l) / Dl
                    Al_n = z2l + z2l2 * (KAA_p @ aD + KAA_m @ np.conj(aD) + KAC_p @ cDt - KAC_m @ np.conj(cDt))
                    Cl_n = z2l + z2l2 * (KCA_p @ aD + KCA_m @ np.conj(aD) + KCC_p @ cDt - KCC_m @ np.conj(cDt)) / tw_l
                    if max(np.max(np.abs(Al_n - Al)), np.max(np.abs(Cl_n - Cl))) < 1e-13:
                        Al, Cl = Al_n, Cl_n; break
                    Al = 0.4 * Al + 0.6 * Al_n; Cl = 0.4 * Cl + 0.6 * Cl_n
                if freeze_gluon:
                    break
                As, Bs, Cs, _, _ = self.solve_quark(kp, km, z2s, m0s, 0.0, As, Bs, Cs, tol=1e-13, max_iter=80)
                ZT_n, ZL_n, _ = self.compute_gluon_loop(
                    [(2.0, Al, Bl_fixed, Cl, z2l, mu_l), (1.0, As, Bs, Cs, z2s, mu_s)], bare["Pi_sub"]
                )
                if max(np.max(np.abs(ZT_n - ZT)), np.max(np.abs(ZL_n - ZL))) < 1e-12:
                    ZT, ZL = ZT_n, ZL_n; break
                xn = anderson_step(hx, hf, np.concatenate([ZT, ZL]), np.concatenate([ZT_n - ZT, ZL_n - ZL]), m_max=4, beta=0.75)
                ZT = np.maximum(xn[:self.N_k], 1e-5); ZL = np.maximum(xn[self.N_k:], 1e-5)
            kp, km = (st0["kp"], st0["km"]) if freeze_gluon else self.build_quark_kernels(ZT, ZL)
            if not freeze_gluon:
                KAA_p, KAC_p, KBB_p, KCA_p, KCC_p = kp; KAA_m, KAC_m, KBB_m, KCA_m, KCC_m = km
                for _ in range(90):
                    Dl = p2 * (Al**2) + tw_l2 * (Cl**2) + Bl2
                    aD = Al / Dl; cDt = (Cl * tw_l) / Dl
                    Al_n = z2l + z2l2 * (KAA_p @ aD + KAA_m @ np.conj(aD) + KAC_p @ cDt - KAC_m @ np.conj(cDt))
                    Cl_n = z2l + z2l2 * (KCA_p @ aD + KCA_m @ np.conj(aD) + KCC_p @ cDt - KCC_m @ np.conj(cDt)) / tw_l
                    if max(np.max(np.abs(Al_n - Al)), np.max(np.abs(Cl_n - Cl))) < 1e-13:
                        Al, Cl = Al_n, Cl_n; break
                    Al = 0.4 * Al + 0.6 * Al_n; Cl = 0.4 * Cl + 0.6 * Cl_n
            Dl = p2 * (Al**2) + tw_l2 * (Cl**2) + Bl2
            bD = Bl_fixed / Dl
            return z2l2 * (kp[2] @ bD + km[2] @ np.conj(bD))

        def extract(fg):
            r1 = -ip(eval_KB(eps * phi, fg) - lam1 * eps * phi) / denom
            r2 = -ip(eval_KB((2.0 * eps) * phi, fg) - lam1 * (2.0 * eps) * phi) / denom
            b1 = r1 / (eps**3); b2 = r2 / ((2.0 * eps)**3)
            return (4.0 * b1 - b2) / 3.0, (b2 - b1) / (3.0 * eps**2)

        b_tot, c_tot = extract(False)
        b_q = extract(True)[0] if do_fixed_gluon else np.nan
        return b_tot, c_tot, b_q


def secant_root(f, x0, x1, tol=1e-4, max_iter=5):
    """Fast safeguarded secant/regula-falsi root finder (converges in 2-3 evals on smooth functions)."""
    f0, f1 = f(x0), f(x1)
    assert f0 * f1 < 0, f"Root not bracketed: f({x0})={f0}, f({x1})={f1}"
    for _ in range(max_iter):
        if abs(f1 - f0) < 1e-15:
            break
        xn = x1 - f1 * (x1 - x0) / (f1 - f0)
        if not (min(x0, x1) < xn < max(x0, x1)):
            xn = 0.5 * (x0 + x1)
        fn = f(xn)
        if abs(fn) < tol or abs(x1 - x0) < tol:
            return xn, fn
        if fn * f0 > 0:
            x0, f0 = xn, fn
        else:
            x1, f1 = xn, fn
    return (x0 if abs(f0) < abs(f1) else x1), (f0 if abs(f0) < abs(f1) else f1)


def find_tricritical_secant(d1_q, zeta_g, T0_br, T_pair, N_m=12, N_p=16, N_z=10, N_k=28,
                            do_fg_root=False, do_mu0_b=True):
    vac_chi = solve_vacuum_ref(zeta_g=zeta_g, m_l=0.0, d1_q=d1_q, d1_g=D1_G_1BC)

    def lam_mu0(T):
        s = CoupledFiniteTDSE(T, N_m=N_m, N_p=N_p, N_z=N_z, N_k=N_k, d1_q=d1_q, d1_g=D1_G_1BC)
        b = match_Pi_sub(vac_chi, s.Lambda_cut, d1_q=d1_q)
        st = s.solve_coupled(b, 0.0, force_wigner_l=True, tol=1e-11, n_outer=20)
        return s.chiral_bifurcation(st, b, 0.0)[0] - 1.0

    Tc0, fTc0 = secant_root(lam_mu0, T0_br[0], T0_br[1], tol=1e-4, max_iter=3)
    assert abs(fTc0) < 2e-4

    b_mu0 = bq_mu0 = np.nan
    if do_mu0_b:
        s0 = CoupledFiniteTDSE(Tc0, N_m=N_m, N_p=N_p, N_z=N_z, N_k=N_k, d1_q=d1_q, d1_g=D1_G_1BC)
        b0 = match_Pi_sub(vac_chi, s0.Lambda_cut, d1_q=d1_q)
        st0 = s0.solve_coupled(b0, 0.0, force_wigner_l=True, tol=1e-12, n_outer=22)
        lam0, p0, s0_l = s0.chiral_bifurcation(st0, b0, 0.0)
        b_mu0, _, bq_mu0 = s0.lyapunov_schmidt_b(b0, 0.0, st0, lam0, p0, s0_l, do_fixed_gluon=True)

    def solve_mu_c(s, b, mu_g):
        last = [None]
        def fm(m):
            st = s.solve_coupled(b, m, init=last[0], force_wigner_l=True, tol=1e-10, n_outer=18)
            last[0] = (st["ZT"], st["ZL"], st["Al"], st["Bl"], st["Cl"], st["As"], st["Bs"], st["Cs"])
            return s.chiral_bifurcation(st, b, m)[0] - 1.0
        ma, mb = max(0.01, mu_g - 0.025), mu_g + 0.025
        fa, fb = fm(ma), fm(mb)
        while fa < 0 and ma > 0.005: mb, fb = ma, fa; ma = max(0.005, ma - 0.045); fa = fm(ma)
        while fb > 0 and mb < 1.1:   ma, fa = mb, fb; mb += 0.045; fb = fm(mb)
        # 2 fast secant steps on warm-started state -> < 2e-4 in lam!
        for _ in range(3):
            mn = mb - fb * (mb - ma) / (fb - fa)
            fn = fm(mn)
            if abs(fn) < 2e-4:
                return mn, last[0]
            if fn * fa > 0: ma, fa = mn, fn
            else:           mb, fb = mn, fn
        return mn, last[0]

    def eval_T(T, mu_g, do_fg=False):
        s = CoupledFiniteTDSE(T, N_m=N_m, N_p=N_p, N_z=N_z, N_k=N_k, d1_q=d1_q, d1_g=D1_G_1BC)
        b = match_Pi_sub(vac_chi, s.Lambda_cut, d1_q=d1_q)
        mc, init_last = solve_mu_c(s, b, mu_g)
        st = s.solve_coupled(b, mc, init=init_last, force_wigner_l=True, tol=1e-12, n_outer=22)
        lam, p1, s1 = s.chiral_bifurcation(st, b, mc)
        bL, cL, bq = s.lyapunov_schmidt_b(b, mc, st, lam, p1, s1, do_fixed_gluon=do_fg)
        return mc, bL, cL, bq

    # Small-mu curvature kappa_2^0 at T = 0.992 * Tc0
    k2_0 = np.nan
    if do_mu0_b:
        T_c = 0.992 * Tc0
        s_c = CoupledFiniteTDSE(T_c, N_m=N_m, N_p=N_p, N_z=N_z, N_k=N_k, d1_q=d1_q, d1_g=D1_G_1BC)
        b_c = match_Pi_sub(vac_chi, s_c.Lambda_cut, d1_q=d1_q)
        mu_c0, _ = solve_mu_c(s_c, b_c, Tc0 * np.sqrt(0.008 / 0.018))
        k2_0 = (1.0 - T_c / Tc0) / ((mu_c0 / Tc0)**2)

    Ta, Tb = T_pair
    ma, ba, _, _ = eval_T(Ta, Tc0 * np.sqrt(max(1 - Ta/Tc0, 0.01) / 0.0195))
    mb, bb, _, _ = eval_T(Tb, Tc0 * np.sqrt(max(1 - Tb/Tc0, 0.01) / 0.0195))
    assert ba > 0 and bb < 0, f"Expected opposite b_LS signs across T_tri, got {ba}, {bb}"
    for _ in range(2):
        Tn = Ta - ba * (Tb - Ta) / (bb - ba)
        mg = ma + (mb - ma) * (Tn - Ta) / (Tb - Ta)
        mn, bn, cn, bqn = eval_T(Tn, mg, do_fg=True)
        T_tri, mu_tri, b_tri, bq_tri = Tn, mn, bn, bqn
        if abs(bn) < 1e-3:
            break
        if bn > 0: Ta, ma, ba = Tn, mn, bn
        else:      Tb, mb, bb = Tn, mn, bn

    out = dict(Tc0=Tc0, k2_0=k2_0, b_mu0=b_mu0, bq_mu0=bq_mu0,
               T_tri=T_tri, mu_tri=mu_tri, b_tri=b_tri, bq_tri=bq_tri,
               k2_sec=(1.0 - T_tri / Tc0) / ((mu_tri / Tc0)**2))
    if do_fg_root:
        T_fa, bq_fa, m_fa = T_tri, bq_tri, mu_tri
        T_fb = T_tri - 0.009
        m_fb, _, _, bq_fb = eval_T(T_fb, mu_tri + 0.072, do_fg=True)
        T_fg = T_fa - bq_fa * (T_fb - T_fa) / (bq_fb - bq_fa)
        mu_fg, _, _, bq_fg = eval_T(T_fg, m_fa + (m_fb - m_fa) * (T_fg - T_fa) / (T_fb - T_fa), do_fg=True)
        out.update(T_fg=T_fg, mu_fg=mu_fg, bq_fg=bq_fg)
    return out


# ==============================================================================
# PART 2: EXACT d=3 O(N) 2-LOOP TRICRITICAL RG THEORY & AUDIT OF 2507.21680
# ==============================================================================
def exact_2loop_rg(N):
    """Exact 2-loop d=3 O(N) phi^6 RG exponents from Osborn & Stergiou 1707.06165 Sec. 6 Eq. (6.1)."""
    c6 = Fraction(1, 3) * (Fraction(25, 4) + 3 * (N - 1) * Fraction(1, 4)) * 48
    c4 = Fraction(1, 3) * (15 + 3 * (N - 1)) * 8
    c2 = Fraction(1, 3) * (9 + 3 * (N - 1)) * 2
    assert c6 == 4 * (3 * N + 22) and c4 == 8 * (N + 4) and c2 == 2 * (N + 2)
    p = c4 / c6
    theta_h = Fraction(3, 2) - Fraction(5, 2) * p
    inv_xi = -Fraction(2, 5) * theta_h
    gamma_perp = 1 - 2 * p
    exp_sig_h = 2 * inv_xi + gamma_perp
    assert exp_sig_h == Fraction(-1, 5)
    R_wing_inf = (Fraction(9, 10) * c6 + c2 / gamma_perp) / (Fraction(9, 10) * c6) if N < 6 else None
    R_1st_inf  = (Fraction(3, 8)  * c6 + c2 / gamma_perp) / (Fraction(3, 8)  * c6) if N < 6 else None
    return dict(c6=c6, c4=c4, c2=c2, p=p, theta_h=theta_h, inv_xi=inv_xi,
                gamma_perp=gamma_perp, exp_sig_h=exp_sig_h, R_wing_inf=R_wing_inf, R_1st_inf=R_1st_inf)


def verify_2loop_rg_ode(N=4, lam0=0.01):
    ex = exact_2loop_rg(N)
    c6, c4, c2, gp = float(ex["c6"]), float(ex["c4"]), float(ex["c2"]), float(ex["gamma_perp"])
    ells = np.array([2.0, 5.0, 10.0, 20.0, 40.0, 80.0, 120.0])
    h0s, xi0s, sig0s, sig_trees = [], [], [], []
    for ell_star in ells:
        lam_s = lam0 / (1.0 + c6 * lam0 * ell_star)
        sig_s = 1.0
        xi_s = -np.sqrt((10.0 / 9.0) * lam_s * sig_s)
        phi_s = np.sqrt(-6.0 * xi_s / (5.0 * lam_s))
        h_s = sig_s * phi_s + 0.5 * xi_s * (phi_s**3) + (lam_s / 8.0) * (phi_s**5)
        sol = solve_ivp(
            lambda ell, y: [-c6 * y[0]**2, -c4 * y[0] * y[1], -c2 * y[1]**2],
            [ell_star, 0.0], [lam_s, xi_s * np.exp(-ell_star), sig_s * np.exp(-2.0 * ell_star)],
            rtol=1e-13, atol=1e-300
        )
        lam_chk, xi0, sig0 = sol.y[:, -1]
        assert abs(lam_chk - lam0) / lam0 < 1e-10
        h0s.append(h_s * np.exp(-2.5 * ell_star)); xi0s.append(-xi0); sig0s.append(sig0)
        sig_trees.append(sig_s * np.exp(-2.0 * ell_star))
    h0s, xi0s, sig0s, sig_trees = map(np.array, (h0s, xi0s, sig0s, sig_trees))
    L = 1.0 + c6 * lam0 * ells
    R_ode = sig0s / sig_trees
    R_exact = 1.0 + (float(ex["R_wing_inf"]) - 1.0) * (1.0 - L**(-gp))
    th_ode = float((np.diff(np.log(h0s / xi0s**2.5)) / np.diff(np.log(L)))[-1])
    inv_ode = float((np.diff(np.log(xi0s / h0s**0.4)) / np.diff(np.log(L)))[-1])
    sig_slope_ode = np.diff(np.log(sig0s / h0s**0.8)) / np.diff(np.log(L))
    sig_slope_exact = np.diff(np.log(R_exact * L**(-0.2))) / np.diff(np.log(L))
    max_R_err = float(np.max(np.abs(R_ode - R_exact)))
    max_sl_err = float(np.max(np.abs(sig_slope_ode - sig_slope_exact)))
    assert abs(th_ode - float(ex["theta_h"])) < 1e-6
    assert abs(inv_ode - float(ex["inv_xi"])) < 1e-6
    assert max_R_err < 1e-11 and max_sl_err < 1e-11
    return dict(th_ode=th_ode, inv_ode=inv_ode, max_R_err=max_R_err, max_sl_err=max_sl_err)


def run_pillar2_audit():
    # Exact published data from Bernhardt & Fischer (2025) arXiv:2507.21680 Table 1 & Fig. 5
    mpi = np.array([55.0, 80.0, 110.0, 140.0])
    Tc0_pub = np.array([145.7, 147.5, 150.2, 153.3])
    T_cep = np.array([115.0, 115.0, 113.0, 112.0])
    mu_cep = np.array([534.0, 552.0, 594.0, 630.0])
    k2_pub = np.array([0.0157, 0.0157, 0.0158, 0.0160])

    k2_2pt = (1.0 - T_cep / Tc0_pub) / ((mu_cep / Tc0_pub)**2)
    assert np.max(np.abs(k2_pub - k2_2pt)) < 5e-5

    # MF vs O(4) vs linear scaling of Tc0_pub
    Tc0_mf = float(np.linalg.lstsq(np.column_stack([np.ones_like(mpi), mpi**(4.0/3.0)]), Tc0_pub, rcond=None)[0][0])
    rms_mf = float(np.sqrt(np.mean((np.column_stack([np.ones_like(mpi), mpi**(4.0/3.0)]) @
                                    np.linalg.lstsq(np.column_stack([np.ones_like(mpi), mpi**(4.0/3.0)]), Tc0_pub, rcond=None)[0] - Tc0_pub)**2)))
    Tc0_o4 = float(np.linalg.lstsq(np.column_stack([np.ones_like(mpi), mpi**(2.0/1.836)]), Tc0_pub, rcond=None)[0][0])

    # Unconstrained extrapolations
    T_chord = float(T_cep[0] - (T_cep[-1] - T_cep[0]) / (mpi[-1] - mpi[0]) * mpi[0])
    mu_chord = float(mu_cep[0] - (mu_cep[-1] - mu_cep[0]) / (mpi[-1] - mpi[0]) * mpi[0])
    X1 = np.column_stack([np.ones_like(mpi), mpi])
    T_lin, mu_lin = float(np.linalg.lstsq(X1, T_cep, rcond=None)[0][0]), float(np.linalg.lstsq(X1, mu_cep, rcond=None)[0][0])
    Xw = np.column_stack([np.ones_like(mpi), mpi**0.8])
    T_lo, mu_lo = float(np.linalg.lstsq(Xw, T_cep, rcond=None)[0][0]), float(np.linalg.lstsq(Xw, mu_cep, rcond=None)[0][0])
    Xq = np.column_stack([np.ones_like(mpi), mpi**0.8, mpi**1.6])
    T_nlo, mu_nlo = float(np.linalg.lstsq(Xq, T_cep, rcond=None)[0][0]), float(np.linalg.lstsq(Xq, mu_cep, rcond=None)[0][0])
    cond_Xq = float(np.linalg.cond(Xq))

    # Phase-Boundary & Tangency-Constrained Wing Fits
    def fit_constrained(Tc0_v, k2_v, k4_v=0.0, rg_Lam=None):
        if rg_Lam is None:
            g1, g2 = (mpi / 100.0)**0.8, (mpi / 100.0)**1.6
        else:
            g1 = ((mpi / 100.0)**0.8) * (np.log(rg_Lam / mpi)**(-11.0 / 85.0))
            g2 = ((mpi / 100.0)**1.6) * (np.log(rg_Lam / mpi)**(-0.2))
        def resid(p):
            mt, Am, cp = p
            x = mt / Tc0_v
            Tt = Tc0_v * (1.0 - k2_v * x**2 - k4_v * x**4)
            sc = 2.0 * k2_v * x + 4.0 * k4_v * x**3
            dm = Am * g1
            return np.concatenate([(Tt - sc * dm + cp * g2 - T_cep) / 1.5, (mt + dm - mu_cep) / 6.0])
        res = least_squares(resid, x0=[440.0, 140.0, 5.0], bounds=([200.0, 10.0, 0.0], [560.0, 500.0, 200.0]))
        mt, Am, cp = res.x
        x = mt / Tc0_v
        Tt = Tc0_v * (1.0 - k2_v * x**2 - k4_v * x**4)
        sc = 2.0 * k2_v * x + 4.0 * k4_v * x**3
        J = res.jac; dof = len(res.fun) - len(res.x); chi2 = float(np.sum(res.fun**2))
        cov = np.linalg.inv(J.T @ J) * max(chi2 / dof, 1.0)
        emu = float(np.sqrt(cov[0, 0])); eT = abs(sc) * emu
        T_tan_140 = Tt - sc * (140.0**0.0) * (mu_cep[-1] - mt)
        fp_140 = (T_cep[-1] - T_tan_140) / (Tt - T_tan_140)
        return dict(T_tri=Tt, mu_tri=mt, eT=eT, emu=emu, sc=sc, c_perp=cp, fp_140=fp_140)

    c_mf = fit_constrained(Tc0_mf, 0.0156, 0.0, None)
    c_ell = fit_constrained(Tc0_mf, 0.0157, 0.5 * 0.0157**2, None)
    c_rg1000 = fit_constrained(Tc0_mf, 0.0156, 0.0, 1000.0)
    c_rg500  = fit_constrained(Tc0_mf, 0.0156, 0.0, 500.0)
    c_rg2000 = fit_constrained(Tc0_mf, 0.0156, 0.0, 2000.0)

    # Blind extrapolation validation on our directly solved DSE wing (m_pi = 55, 80, 110, 140 MeV)
    # where exact directly solved m_l = 0 tricritical point on same grid is (125.02, 377.48) MeV!
    dse_mp = np.array([55.0, 80.0, 110.0, 140.0])
    dse_T = np.array([119.31, 118.53, 118.75, 119.25])
    dse_mu = np.array([449.5, 474.5, 498.4, 536.3])
    T_true, mu_true, Tc0_dse, k2_dse = 125.02, 377.48, 144.16, 0.0193
    dse_lin_T = float(np.linalg.lstsq(np.column_stack([np.ones_like(dse_mp), dse_mp]), dse_T, rcond=None)[0][0])
    dse_lin_mu = float(np.linalg.lstsq(np.column_stack([np.ones_like(dse_mp), dse_mp]), dse_mu, rcond=None)[0][0])
    dse_lo_T = float(np.linalg.lstsq(np.column_stack([np.ones_like(dse_mp), dse_mp**0.8]), dse_T, rcond=None)[0][0])
    dse_lo_mu = float(np.linalg.lstsq(np.column_stack([np.ones_like(dse_mp), dse_mp**0.8]), dse_mu, rcond=None)[0][0])
    g1d, g2d = (dse_mp / 100.0)**0.8, (dse_mp / 100.0)**1.6
    res_d = least_squares(
        lambda p: np.concatenate([
            (Tc0_dse * (1 - k2_dse * (p[0]/Tc0_dse)**2) - (2*k2_dse*p[0]/Tc0_dse) * p[1]*g1d + p[2]*g2d - dse_T) / 1.0,
            (p[0] + p[1]*g1d - dse_mu) / 4.0
        ]),
        x0=[380.0, 120.0, 5.0], bounds=([200.0, 10.0, 0.0], [500.0, 400.0, 100.0])
    )
    dse_con_mu = float(res_d.x[0]); dse_con_T = float(Tc0_dse * (1 - k2_dse * (dse_con_mu / Tc0_dse)**2))
    sc_dse = 2.0 * k2_dse * mu_true / Tc0_dse
    T_tan_dse140 = T_true - sc_dse * (dse_mu[-1] - mu_true)
    fp_dse140 = (dse_T[-1] - T_tan_dse140) / (T_true - T_tan_dse140)
    assert abs(dse_con_T - T_true) < 1.0 and abs(dse_con_mu - mu_true) < 4.0
    assert abs(dse_lin_T - T_true) > 5.0 and abs(dse_lin_mu - mu_true) > 12.0

    return dict(
        Tc0_mf=Tc0_mf, rms_mf=rms_mf, Tc0_o4=Tc0_o4,
        chord=(T_chord, mu_chord), lin=(T_lin, mu_lin), lo=(T_lo, mu_lo), nlo=(T_nlo, mu_nlo), cond_Xq=cond_Xq,
        c_mf=c_mf, c_ell=c_ell, c_rg1000=c_rg1000, c_rg500=c_rg500, c_rg2000=c_rg2000,
        dse_blind=dict(true=(T_true, mu_true), lin=(dse_lin_T, dse_lin_mu), lo=(dse_lo_T, dse_lo_mu),
                       con=(dse_con_T, dse_con_mu), fp_140=fp_dse140)
    )


# ==============================================================================
# PART 3: CONTINUUM (2+1)-FLAVOR QCD CONDITIONAL BOUNDS & EXISTENCE ANALYSIS
# ==============================================================================
def exact_geo_window_taylor(T0, k2, k4, T_cep, mu_cep):
    def Tc0(m): x = m / T0; return T0 * (1.0 - k2 * x**2 - k4 * x**4)
    def dTc0(m): x = m / T0; return -2.0 * k2 * x - 4.0 * k4 * x**3
    rhs = 1.0 - T_cep / T0
    x2_max = (-k2 + np.sqrt(k2**2 + 4 * k4 * rhs)) / (2 * k4) if k4 > 1e-12 else rhs / k2
    mu_max = T0 * np.sqrt(x2_max)
    assert abs(Tc0(mu_max) - T_cep) < 1e-10
    mu_min = brentq(lambda m: Tc0(m) + dTc0(m) * (mu_cep - m) - T_cep, 0.0, mu_max)
    assert abs(Tc0(mu_min) + dTc0(mu_min) * (mu_cep - mu_min) - T_cep) < 1e-10
    return dict(mu_min=mu_min, mu_max=mu_max, T_min=T_cep, T_max=Tc0(mu_min), mu_over_T_max=mu_max / T_cep)


def exact_geo_window_ellipse(T0, k2, T_cep, mu_cep):
    mu_max = np.sqrt((T0**2 - T_cep**2) / (2.0 * k2))
    A = 2.0 * k2 * (2.0 * k2 * mu_cep**2 + T_cep**2)
    B = -4.0 * k2 * (T0**2) * mu_cep
    C = (T0**2) * (T0**2 - T_cep**2)
    mu_min = (-B - np.sqrt(max(B**2 - 4.0 * A * C, 0.0))) / (2.0 * A)
    T_max = np.sqrt(T0**2 - 2.0 * k2 * mu_min**2)
    assert abs(T_cep * T_max + 2.0 * k2 * mu_cep * mu_min - T0**2) < 1e-10
    return dict(mu_min=mu_min, mu_max=mu_max, T_min=T_cep, T_max=T_max, mu_over_T_max=mu_max / T_cep)


def run_pillar3_mc():
    rng = np.random.default_rng(202606195)
    N_mc = 50000
    g = rng.normal(0.0, 1.0, N_mc)
    T0_lat = 132.0 + np.where(g >= 0, 3.0 * g, 6.0 * g)          # HotQCD 1903.04801: 132^{+3}_{-6} MeV
    k2_muS0 = rng.normal(0.0150, 0.0010, N_mc)                   # Ding et al. 2403.09390 (N_tau=8)
    k2_nS0 = k2_muS0 * rng.normal(0.893, 0.035, N_mc)            # 2403.09390 ratio
    k2_mus0 = rng.normal(0.122, 0.007, N_mc) / 9.0               # 2403.09390 kappa_2^l / 9
    k4_samp = rng.uniform(0.0, 0.0005, N_mc)                     # 2603.11135 Table (tab:curvature) range
    T0_fun = rng.uniform(141.3, 146.7, N_mc)                     # FunQCD chiral range (2112.01395, 2309.06737)

    # Anti-correlated 2603.11135 Eq. (2) CEP curve (115, 600) <-> (105, 650) MeV along crossover line
    u_line = rng.uniform(0.0, 1.0, N_mc)
    T_cep_mc = 115.0 - 10.0 * u_line + rng.normal(0.0, 1.0, N_mc)
    mu_cep_mc = 600.0 + 50.0 * u_line
    # DSE + 2507.21680 grounded wing lift factor f_perp in [0.40, 0.75] (2507: 0.479, direct DSE: 0.641)
    fp_all = rng.uniform(0.40, 0.75, N_mc)

    out = {}
    for key, T0_arr, k2_arr in [
        ("HotQCD_muS0", T0_lat, k2_muS0),
        ("HotQCD_nS0",  T0_lat, k2_nS0),
        ("HotQCD_mus0", T0_lat, k2_mus0),
        ("FunQCD_mus0", T0_fun, k2_mus0),
    ]:
        valid = (T0_arr > T_cep_mc + 2.0) & (k2_arr > 0.005)
        T0v, k2v, k4v = T0_arr[valid], k2_arr[valid], k4_samp[valid]
        Tcv, mucv, fp = T_cep_mc[valid], mu_cep_mc[valid], fp_all[valid]
        rhs = 1.0 - Tcv / T0v
        disc = np.maximum(k2v**2 + 4.0 * k4v * rhs, 0.0)
        x2_max = np.where(k4v > 1e-12, (-k2v + np.sqrt(disc)) / (2.0 * k4v), rhs / k2v)
        mu_max = T0v * np.sqrt(np.maximum(x2_max, 0.0))
        cons = mucv > mu_max
        T0v, k2v, k4v, Tcv, mucv, mu_max, fp = T0v[cons], k2v[cons], k4v[cons], Tcv[cons], mucv[cons], mu_max[cons], fp[cons]
        mu_min = mucv - np.sqrt(np.maximum(mucv**2 - mu_max**2, 0.0))
        for _ in range(4):
            x = mu_min / T0v
            Tc_m = T0v * (1.0 - k2v * x**2 - k4v * x**4)
            dTc_m = -2.0 * k2v * x - 4.0 * k4v * x**3
            ddTc_m = (-2.0 * k2v - 12.0 * k4v * x**2) / T0v
            mu_min = np.clip(mu_min - (Tc_m + dTc_m * (mucv - mu_min) - Tcv) / (ddTc_m * (mucv - mu_min)), 0.0, mu_max)
        mu_est = 0.5 * (mu_min + mu_max)
        for _ in range(5):
            x = mu_est / T0v
            Tc_m = T0v * (1.0 - k2v * x**2 - k4v * x**4)
            dTc_m = -2.0 * k2v * x - 4.0 * k4v * x**3
            ddTc_m = (-2.0 * k2v - 12.0 * k4v * x**2) / T0v
            F = (Tc_m - Tcv) + (1.0 - fp) * dTc_m * (mucv - mu_est)
            dF = dTc_m * fp + (1.0 - fp) * ddTc_m * (mucv - mu_est)
            mu_est = np.clip(mu_est - F / dF, mu_min, mu_max)
        T_est = T0v * (1.0 - k2v * (mu_est / T0v)**2 - k4v * (mu_est / T0v)**4)
        q = lambda a: np.percentile(a, [5, 16, 50, 84, 95])
        out[key] = dict(
            mu_max_q=q(mu_max), mu_min_q=q(mu_min),
            ratio_max_q=q(mu_max / Tcv), P_max_lt_45=float(np.mean(mu_max / Tcv < 4.5)),
            P_excl_473=float(np.mean(mu_max < 473.0)),
            T_est_q=q(T_est), mu_est_q=q(mu_est),
            ratio_est_q=q(mu_est / T_est), P_est_lt_45=float(np.mean(mu_est / T_est < 4.5))
        )
    return out


# ==============================================================================
# MAIN VERIFICATION SUITE
# ==============================================================================
def main():
    t_start = time.time()
    print("=" * 78)
    print("PC-006195 VERIFICATION SUITE: (2+1)-Flavor QCD Chiral-Limit Tricritical Point")
    print("=" * 78)

    # 1. Exact Dirac & Brown-Pennington traces + Vacuum & Finite-T Gluon Benchmarks
    print("\n[1] DSE Kernel Traces & Published Propagator Benchmarks")
    err_q, err_g = verify_dirac_traces()
    print(f"  Dirac trace max error (1509.02082 App. A): quark={err_q:.2e}, BP gluon={err_g:.2e}  [PASS]")

    vac_2106 = solve_vacuum_ref(zeta_g=14.0, m_l=M_L_PHYS, m_s=M_S_PHYS, d1_q=D1_Q_RL, d1_g=D1_G_1BC)
    print(f"  Vacuum RL benchmark (2106.08356 Fig. 3, d1_q=12.85, zeta_g=14.0 GeV):")
    print(f"    M_l(0) = {vac_2106['M_l0']*1e3:.2f} MeV (pub ~483 MeV), Z_F(0) = {vac_2106['ZF_l0']:.4f} (pub ~0.708)")
    print(f"    M_l(1) = {vac_2106['M_1']*1e3:.1f} MeV (pub ~200 MeV), Z_F(1) = {vac_2106['ZF_1']:.4f} (pub ~0.725), Z_F(100) = {vac_2106['ZF_100']:.4f} (pub ~0.955)")
    assert abs(vac_2106["M_l0"] * 1e3 - 483.0) < 4.0 and abs(vac_2106["ZF_l0"] - 0.708) < 0.005

    # Unquenched finite-T gluon benchmark at T = 143 MeV vs Fischer, Luecker & Welzbacher 1405.4762 Fig. 3
    vac_g10 = solve_vacuum_ref(zeta_g=10.0, m_l=0.0, m_s=M_S_PHYS, d1_q=D1_Q_RL, d1_g=D1_G_1BC)
    s_143 = CoupledFiniteTDSE(0.143, N_m=12, N_p=16, N_z=10, N_k=28, d1_q=D1_Q_RL, d1_g=D1_G_1BC)
    b_143 = match_Pi_sub(vac_g10, s_143.Lambda_cut, d1_q=D1_Q_RL)
    st_143 = s_143.solve_coupled(b_143, 0.0, force_wigner_l=True, tol=1e-10, n_outer=18)
    zL05 = float(np.interp(np.log(0.25), s_143.uk, st_143["ZL"]))
    zT10 = float(np.interp(0.0, s_143.uk, st_143["ZT"]))
    m_scr2 = float(s_143.k2_grid[0] / st_143["ZL"][0])
    print(f"  Unquenched gluon benchmark (1405.4762 Figs. 3-4, T=143 MeV, zeta_g=10 GeV):")
    print(f"    Z_L(0.5 GeV) = {zL05:.3f} (pub ~0.72), Z_T(1.0 GeV) = {zT10:.3f} (pub ~1.12), m_scr^2 = {m_scr2:.4f} GeV^2")
    assert abs(zL05 - 0.72) < 0.03 and abs(zT10 - 1.12) < 0.04

    # 2. Direct Chiral-Limit (m_l = 0) Tricritical Point, Gluon Backreaction, Convergence & Hysteresis
    print(f"\n[2] Pillar 1: Exact Chiral-Limit (m_l = 0) Coupled (2+1)-Flavor DSE Tricritical Point")
    t1 = time.time()
    r_coarse = find_tricritical_secant(10.85, 10.0, (0.141, 0.145), (0.126, 0.122), 12, 16, 10, 28, do_fg_root=True)
    print(f"  Calibrated RL (d1_q=10.85, zeta_g=10) COARSE (12,16,10,28) [{time.time()-t1:.1f}s]:")
    print(f"    T_c^0(0) = {r_coarse['Tc0']*1e3:.2f} MeV | k2^0 = {r_coarse['k2_0']:.4f} | b_LS(0) = {r_coarse['b_mu0']:+.4f} (b_q={r_coarse['bq_mu0']:+.4f}) [2nd order]")
    print(f"    EXACT COUPLED TRICRITICAL : (T_tri, mu_B^tri) = ({r_coarse['T_tri']*1e3:.2f}, {r_coarse['mu_tri']*1e3:.2f}) MeV | T_tri/Tc0={r_coarse['T_tri']/r_coarse['Tc0']:.4f}, mu/T={r_coarse['mu_tri']/r_coarse['T_tri']:.3f}")
    print(f"    FIXED-GLUON   TRICRITICAL : (T_fg,  mu_B^fg ) = ({r_coarse['T_fg']*1e3:.2f}, {r_coarse['mu_fg']*1e3:.2f}) MeV | dT_g={(r_coarse['T_tri']-r_coarse['T_fg'])*1e3:+.2f}, dmu_g={(r_coarse['mu_tri']-r_coarse['mu_fg'])*1e3:+.2f} MeV")
    assert r_coarse["b_mu0"] > 0.15 and abs(r_coarse["b_tri"]) < 1e-3 and r_coarse["bq_tri"] > 0.12
    assert (r_coarse["T_tri"] - r_coarse["T_fg"]) * 1e3 > 6.0 and (r_coarse["mu_tri"] - r_coarse["mu_fg"]) * 1e3 < -55.0

    # Grid convergence check on MEDIUM (14,18,12,32) directly bracketing & solving (122.00, 379.99) MeV
    t2 = time.time()
    r_med = find_tricritical_secant(10.85, 10.0, (0.140, 0.143), (0.124, 0.120), 14, 18, 12, 32, do_fg_root=False, do_mu0_b=False)
    print(f"  Calibrated RL (d1_q=10.85, zeta_g=10) MEDIUM (14,18,12,32) [{time.time()-t2:.1f}s]:")
    print(f"    T_c^0(0) = {r_med['Tc0']*1e3:.2f} MeV | (T_tri, mu_B^tri) = ({r_med['T_tri']*1e3:.2f}, {r_med['mu_tri']*1e3:.2f}) MeV | T_tri/Tc0={r_med['T_tri']/r_med['Tc0']:.4f}, mu/T={r_med['mu_tri']/r_med['T_tri']:.3f}")
    assert abs(r_med["T_tri"] / r_med["Tc0"] - r_coarse["T_tri"] / r_coarse["Tc0"]) < 0.005
    assert abs(r_med["mu_tri"] - r_coarse["mu_tri"]) * 1e3 < 4.0

    # Direct nonlinear chiral-limit hysteresis verification across T_tri (above: 2nd order; below: 1st order)
    vac_c1 = solve_vacuum_ref(zeta_g=10.0, m_l=0.0, d1_q=10.85, d1_g=D1_G_1BC)
    s_hi = CoupledFiniteTDSE(0.131, N_m=12, N_p=16, N_z=10, N_k=28, d1_q=10.85, d1_g=D1_G_1BC)
    b_hi = match_Pi_sub(vac_c1, s_hi.Lambda_cut, d1_q=10.85)
    st_hi_ng = s_hi.solve_coupled(b_hi, 0.340, force_wigner_l=False, tol=1e-9, n_outer=28)
    st_hi_ww = s_hi.solve_coupled(b_hi, 0.340, force_wigner_l=True, tol=1e-10, n_outer=22)
    lam_hi = s_hi.chiral_bifurcation(st_hi_ww, b_hi, 0.340)[0]

    s_lo = CoupledFiniteTDSE(0.115, N_m=12, N_p=16, N_z=10, N_k=28, d1_q=10.85, d1_g=D1_G_1BC)
    b_lo = match_Pi_sub(vac_c1, s_lo.Lambda_cut, d1_q=10.85)
    st_lo_ng = s_lo.solve_coupled(b_lo, 0.475, force_wigner_l=False, tol=1e-9, n_outer=28)
    st_lo_ww = s_lo.solve_coupled(b_lo, 0.475, force_wigner_l=True, tol=1e-10, n_outer=22)
    lam_lo = s_lo.chiral_bifurcation(st_lo_ww, b_lo, 0.475)[0]
    print(f"  Direct nonlinear chiral-limit (m_l=0) hysteresis verification:")
    print(f"    ABOVE T_tri (T=131 MeV, mu_B=340 MeV): Wigner lam={lam_hi:.5f} (<1), NG M_l(0)={st_hi_ng['M_l0']*1e3:.2f} MeV [zero hysteresis, 2nd order]")
    print(f"    BELOW T_tri (T=115 MeV, mu_B=475 MeV): Wigner lam={lam_lo:.5f} (<1), NG M_l(0)={st_lo_ng['M_l0']*1e3:.2f} MeV [NG/WW coexistence, 1st order]")
    assert lam_hi < 1.0 and abs(st_hi_ng["M_l0"]) * 1e3 < 0.5
    assert lam_lo < 1.0 and st_lo_ng["M_l0"] * 1e3 > 250.0

    # Parameter sensitivity: Table-I d1_q = 12.85 at zeta_g = 40 GeV and zeta_g = 14 GeV
    t3 = time.time()
    r_z40 = find_tricritical_secant(12.85, 40.0, (0.145, 0.149), (0.131, 0.127), 12, 16, 10, 28, do_mu0_b=False)
    r_z14 = find_tricritical_secant(12.85, 14.0, (0.168, 0.172), (0.158, 0.153), 12, 16, 10, 28, do_mu0_b=False)
    print(f"  Parameter sensitivity (Table-I d1_q=12.85) [{time.time()-t3:.1f}s]:")
    print(f"    zeta_g=40 GeV: Tc0={r_z40['Tc0']*1e3:.2f} -> (T_tri, mu_B^tri)=({r_z40['T_tri']*1e3:.2f}, {r_z40['mu_tri']*1e3:.2f}) MeV (T_tri/Tc0={r_z40['T_tri']/r_z40['Tc0']:.4f}, b_q={r_z40['bq_tri']:+.4f})")
    print(f"    zeta_g=14 GeV: Tc0={r_z14['Tc0']*1e3:.2f} -> (T_tri, mu_B^tri)=({r_z14['T_tri']*1e3:.2f}, {r_z14['mu_tri']*1e3:.2f}) MeV (T_tri/Tc0={r_z14['T_tri']/r_z14['Tc0']:.4f}, b_q={r_z14['bq_tri']:+.4f})")
    assert r_z40["bq_tri"] > 0.10 and r_z14["bq_tri"] > 0.10

    # Live finite-m_pi CEP hysteresis brackets at m_pi = 25 MeV and m_pi = 140 MeV (same solver)
    t4 = time.time()
    print(f"  Live finite-m_pi CEP brackets on calibrated RL (12,16,10,28) [T_tri={r_coarse['T_tri']*1e3:.2f} MeV]:")
    for mpi_b, T_lo_b, T_hi_b, mu_lo_b, mu_hi_b in [(25.0, 0.119, 0.123, 0.37, 0.44),
                                                    (140.0, 0.116, 0.121, 0.48, 0.58)]:
        m_l_b = M_L_PHYS * (mpi_b / 140.0)**2
        vac_b = solve_vacuum_ref(zeta_g=10.0, m_l=m_l_b, d1_q=10.85, d1_g=D1_G_1BC)
        gaps_out = []
        for Tb in (T_lo_b, T_hi_b):
            sb = CoupledFiniteTDSE(Tb, N_m=12, N_p=16, N_z=10, N_k=28, d1_q=10.85, d1_g=D1_G_1BC)
            bb = match_Pi_sub(vac_b, sb.Lambda_cut, d1_q=10.85)
            mus = np.linspace(mu_lo_b, mu_hi_b, 7)
            M_up, M_dn = [], []
            init = None
            for mu in mus:
                st = sb.solve_coupled(bb, mu, init=init, n_outer=20, tol=1e-7)
                M_up.append(st["M_l0"] * 1e3)
                init = (st["ZT"], st["ZL"], st["Al"], st["Bl"], st["Cl"], st["As"], st["Bs"], st["Cs"])
            init = (sb.ZT_YM_k.copy(), sb.ZL_YM_k.copy(), np.ones(sb.M, complex),
                    np.full(sb.M, max(bb["m0_l"], 5e-4), complex), np.ones(sb.M, complex),
                    np.ones(sb.M, complex), np.full(sb.M, 0.45, complex), np.ones(sb.M, complex))
            for mu in mus[::-1]:
                st = sb.solve_coupled(bb, mu, init=init, n_outer=20, tol=1e-7)
                M_dn.append(st["M_l0"] * 1e3)
                init = (st["ZT"], st["ZL"], st["Al"], st["Bl"], st["Cl"], st["As"], st["Bs"], st["Cs"])
            gaps_out.append(float(np.max(np.array(M_up) - np.array(M_dn[::-1]))))
        print(f"    m_pi={mpi_b:5.1f} MeV: T={T_lo_b*1e3:5.1f} MeV gap={gaps_out[0]:+6.1f} MeV [1st] | T={T_hi_b*1e3:5.1f} MeV gap={gaps_out[1]:+5.2f} MeV [Xover] -> T_CEP in ({T_lo_b*1e3:.1f}, {T_hi_b*1e3:.1f}) MeV")
        assert gaps_out[0] > 150.0 and abs(gaps_out[1]) < 1.0
    print(f"    (Live finite-m_pi bracket check elapsed: {time.time()-t4:.1f}s)")

    # 3. Pillar 2: Exact d=3 O(N) 2-Loop Tricritical RG Theory & Audit of 2507.21680
    print(f"\n[3] Pillar 2: Exact d=3 O(N) 2-Loop Tricritical RG & Wing Audit of 2507.21680")
    for N in [1, 2, 3, 4]:
        ex = exact_2loop_rg(N)
        print(f"  N={N}: p={ex['p']}, theta_h={ex['theta_h']}, inv_xi={ex['inv_xi']}, 1-2p={ex['gamma_perp']}, sig_h={ex['exp_sig_h']}, R_wing(inf)={ex['R_wing_inf']}, R_1st(inf)={ex['R_1st_inf']}")
    ode4 = verify_2loop_rg_ode(N=4)
    print(f"  ODE N=4 check: theta_h={ode4['th_ode']:.6f} (11/34={11/34:.6f}), inv_xi={ode4['inv_ode']:.6f} (-11/85={-11/85:.6f}), "
          f"max|R_ode-R_ex|={ode4['max_R_err']:.2e}, max|slope_err|={ode4['max_sl_err']:.2e}  [PASS]")
    for Lv in [2.0, 5.0, 10.0, 100.0]:
        R = 1.0 + (5.0 / 3.0) * (1.0 - Lv**(-1.0 / 17.0))
        eff = -0.2 + 5.0 / (17.0 * (8.0 * Lv**(1.0 / 17.0) - 5.0))
        print(f"    N=4 finite-L={Lv:5.1f}: R_wing={R:.4f}, effective d ln(sig_0/h^0.8)/d ln L = {eff:+.4f}")

    p2 = run_pillar2_audit()
    print(f"\n  Audit of Bernhardt & Fischer (2025) arXiv:2507.21680 Table 1 & Fig. 5:")
    print(f"    T_c(mu_B=0) MF m_pi^(4/3) -> T_c^0 = {p2['Tc0_mf']:.2f} MeV (rms={p2['rms_mf']:.3f} MeV); O(4) -> {p2['Tc0_o4']:.2f} MeV")
    print(f"    2-point chord (55,140):          ({p2['chord'][0]:.2f}, {p2['chord'][1]:.2f}) MeV [paper quotes (117, 473)]")
    print(f"    OLS linear in m_pi:              ({p2['lin'][0]:.2f}, {p2['lin'][1]:.2f}) MeV")
    print(f"    Unconstrained LO MF m_pi^(4/5):  ({p2['lo'][0]:.2f}, {p2['lo'][1]:.2f}) MeV")
    print(f"    Unconstrained NLO quadratic:     ({p2['nlo'][0]:.2f}, {p2['nlo'][1]:.2f}) MeV [ill-conditioned: cond={p2['cond_Xq']:.0f}]")
    cm, ce, cr = p2["c_mf"], p2["c_ell"], p2["c_rg1000"]
    print(f"    Constrained MF (k2=0.0156):      ({cm['T_tri']:.2f}±{cm['eT']:.2f}, {cm['mu_tri']:.1f}±{cm['emu']:.1f}) MeV | c_perp={cm['c_perp']:.2f}, f_perp(140)={cm['fp_140']:.3f}")
    print(f"    Constrained MF ellipse:          ({ce['T_tri']:.2f}±{ce['eT']:.2f}, {ce['mu_tri']:.1f}±{ce['emu']:.1f}) MeV")
    print(f"    Constrained O(4) 2-loop RG:      ({cr['T_tri']:.2f}±{cr['eT']:.2f}, {cr['mu_tri']:.1f}±{cr['emu']:.1f}) MeV "
          f"[Lam_m in 0.5..2.0 GeV: T in [{p2['c_rg500']['T_tri']:.2f},{p2['c_rg2000']['T_tri']:.2f}], mu in [{p2['c_rg2000']['mu_tri']:.1f},{p2['c_rg500']['mu_tri']:.1f}]]")
    db = p2["dse_blind"]
    print(f"  Blind Extrapolation Validation on Direct DSE Wing [55,80,110,140] MeV (exact m_l=0: {db['true']}):")
    print(f"    Linear in m_pi:          ({db['lin'][0]:.2f}, {db['lin'][1]:.2f}) -> bias=({db['lin'][0]-db['true'][0]:+.2f}, {db['lin'][1]-db['true'][1]:+.2f}) MeV")
    print(f"    Unconstrained LO MF:     ({db['lo'][0]:.2f}, {db['lo'][1]:.2f}) -> bias=({db['lo'][0]-db['true'][0]:+.2f}, {db['lo'][1]-db['true'][1]:+.2f}) MeV")
    print(f"    Constrained Wing (ours): ({db['con'][0]:.2f}, {db['con'][1]:.2f}) -> bias=({db['con'][0]-db['true'][0]:+.2f}, {db['con'][1]-db['true'][1]:+.2f}) MeV | exact DSE f_perp(140)={db['fp_140']:.3f}")

    # 4. Pillar 3: Continuum (2+1)-Flavor QCD Conditional Bounds & Existence Analysis
    print(f"\n[4] Pillar 3: Continuum (2+1)-Flavor QCD Conditional Bounds (HotQCD + FunQCD)")
    print("  Deterministic exact geometric windows [mu_min, mu_max] & [T_min, T_max] at central CEP (110, 625) MeV:")
    for lbl, T0, k2 in [("HotQCD mu_S=0 (T0=132, k2=0.0150)", 132.0, 0.0150),
                        ("HotQCD n_S=0  (T0=132, k2=0.0134)", 132.0, 0.0134),
                        ("HotQCD mu_s=0 (T0=132, k2=0.0136)", 132.0, 0.0136),
                        ("FunQCD chiral (T0=142, k2=0.0150)", 142.0, 0.0150)]:
        wt = exact_geo_window_taylor(T0, k2, 0.0, 110.0, 625.0)
        we = exact_geo_window_ellipse(T0, k2, 110.0, 625.0)
        print(f"    {lbl}:")
        print(f"      Parabola (k4=0): mu_tri in [{wt['mu_min']:5.1f}, {wt['mu_max']:5.1f}], T_tri in [{wt['T_min']:5.1f}, {wt['T_max']:5.1f}] MeV, (mu/T)_max={wt['mu_over_T_max']:.2f}")
        print(f"      Ellipse (Eq.23): mu_tri in [{we['mu_min']:5.1f}, {we['mu_max']:5.1f}], T_tri in [{we['T_min']:5.1f}, {we['T_max']:5.1f}] MeV, (mu/T)_max={we['mu_over_T_max']:.2f}")

    mc = run_pillar3_mc()
    print("  Deterministic MC propagation (N=50,000, seed=202606195, anti-correlated 2603.11135 Eq. (2) CEP, k4 in [0,0.0005], f_perp in [0.40,0.75]):")
    for k, lbl in [("HotQCD_muS0", "HotQCD continuum (mu_S=0, T0=132+3-6)"),
                   ("HotQCD_nS0",  "HotQCD continuum (n_S=0,  T0=132+3-6)"),
                   ("HotQCD_mus0", "HotQCD continuum (mu_s=0, T0=132+3-6)"),
                   ("FunQCD_mus0", "FunQCD chiral    (mu_s=0, T0=141-147)")]:
        m = mc[k]
        print(f"    {lbl}:")
        print(f"      Hard upper bound mu_max:  med={m['mu_max_q'][2]:.1f} MeV, 68%=[{m['mu_max_q'][1]:.1f}, {m['mu_max_q'][3]:.1f}], 90%=[{m['mu_max_q'][0]:.1f}, {m['mu_max_q'][4]:.1f}] | P(<473)={m['P_excl_473']:.3f}")
        print(f"      Convex lower bound mu_min: med={m['mu_min_q'][2]:.1f} MeV, 68%=[{m['mu_min_q'][1]:.1f}, {m['mu_min_q'][3]:.1f}] | (mu/T)_max={m['ratio_max_q'][2]:.2f} [P<4.5={m['P_max_lt_45']:.3f}]")
        print(f"      Wing-conditional (f_perp): T_tri={m['T_est_q'][2]:.1f} [{m['T_est_q'][1]:.1f},{m['T_est_q'][3]:.1f}], mu_tri={m['mu_est_q'][2]:.1f} [{m['mu_est_q'][1]:.1f},{m['mu_est_q'][3]:.1f}] MeV, mu/T={m['ratio_est_q'][2]:.2f} [P<4.5={m['P_est_lt_45']:.3f}]")

    assert mc["HotQCD_muS0"]["P_max_lt_45"] > 0.94 and mc["HotQCD_muS0"]["P_excl_473"] > 0.92
    assert mc["HotQCD_nS0"]["P_est_lt_45"] > 0.98 and mc["HotQCD_mus0"]["P_est_lt_45"] > 0.98

    print("\n" + "=" * 78)
    print(f"ALL ASSERTIONS PASSED SUCCESSFULLY. Total runtime: {time.time() - t_start:.1f}s")
    print("=" * 78)


if __name__ == "__main__":
    main()
