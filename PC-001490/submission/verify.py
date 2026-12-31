#!/usr/bin/env python3
r"""
Standalone verification suite for PC-001490 (PC-1490):
  Lattice-QCD Pole Extraction for Coupled Three-Hadron Strong Decays

Dependencies: Python 3 stdlib + numpy + scipy ONLY. Zero network calls, zero external file reads.

Modules verified:
  Module 1: Spin-1/2 coupled (2+3) RFT quantization condition across ALL three isospins
            (I = 5/2, 3/2, 1/2) and ALL four momentum frames (d^2 = 0, 1, 2, 3):
            (a) exact 10x10 charged-to-isospin block diagonalization matching arXiv:2509.24778 Table 1,
                non-circular first-principles SU(2) CG 2x10 charged 2->3 projection (zero I=5/2 leakage,
                exact unit-prefactor match to 2509.24778 Eqs. A.46-A.47, X.Y = 3 delta_{xy}, and exact
                1/2! Bose 3-body unitarity weight), & verbatim convention audit of 2509.24778 Eq. (2.6) [v1 (2.5)];
            (b) exact analytic arXiv:2509.24778 App. C Wigner-rotation matrices D(p), Dbar(p),
                overall-CMF Dirac boost completeness, moving-frame hybrid vs W @ lab check (1/2^+ & 3/2^+ RS),
                cubic-rotation invariance of K22^{-1} + F2, 2PI+ fermion pole cancellation,
                F_pair_block pole residue check on z-axis & non-z-axis frames (Eq. A.17, l=0 <-> l=1 mixing),
                nondegenerate non-overlap cutoffs H_2 H_3 = 0, SNC + N pi pi pi Landau-avoiding H_pi,
                exact standalone Briceno (1401.3312) moving-frame QC2 match across all 4 frames,
                and exact Sec. 1.5 Schur elimination & coupled (2+3) unitarity on physical (1/3) rho_3^free;
            (c) Hermiticity, LG(P)^D covariance, & zero active-mode H_2 H_3 overlap of F, G, K2L^{-1}, F3,
                F2, K22 (at true total 4-momentum P), K23 (hybrid CMF-2b/lab-3b Dirac 1/2^+ & RS 3/2^+),
                and K33 across all 12 channels, plus all-frame RS P_33 purity;
            (d) quantitative reproduction of arXiv:2509.24778 Sec. 5 Figs. 3 & 4 (I=5/2, G_1g(0)).
  Module 2: Physical coupled (2+3) RFT <-> FVU spectrum equivalence & N pi <-> N pi pi hybridization
            across ALL 12 channels (I in {5/2, 3/2, 1/2} x d^2 in {0, 1, 2, 3}) with K22 evaluated at
            total four-momentum P = (E, P) (sqrt(s) = E*) in the exact same convention as F2:
            independent root solving of det[F_L^{-1} + K_df] = 0 and Hermitian dimer-spectator
            det[M_FVU] = 0 matching to < 1e-10 M_pi, exact g_23=0 decoupling against BOTH standalone
            Briceno QC2 (box_matrix_full) and pure QC3, negative check rejecting old buggy 5.720382 /
            5.674485 M_pi levels, and physical g_23!=0 hybridization & level-repulsion shifts.
  Module 3: Application A — Real ETMC (arXiv:2307.12846, Table X) physical-point Delta(1232) analysis:
            (a) corrected 3D pi-Delta self-energy (exact 4*pi*p^2 dp/(2*pi)^3 vs 1/L^3 measure,
                Lam_end=1550 MeV cutoff, FV sum replacement Sigma_UV + Sigma_H^FV, exact (1/3) prefactor),
                L -> inf convergence check, and rest-frame L=64 kinematic vanishing check;
            (b) 12-, 14-, and 18-level fits across 4 models, 3 t_min ranges, and 40-bootstrap UQ;
            (c) corrected unconstrained f_{Delta Delta pi} profile scan (withdrawing previous upper bound).
  Module 4: Rest-frame J^P = 1/2^+ Dirac/Rarita-Schwinger Roper IVU/FVU engine calibrated purely to
            the 26 official GWU/INS SAID WI08 P_11 SES data points (Workman et al., PRC 86, 035202,
            arXiv:1204.2277) with m_R = 2000 MeV (arXiv:2611.17139 Table 2 Fits 5-7) and ZERO
            chosen-pole constraint; unitarity, optical theorem, nucleon renorm, 2611.17139 Eq. (46) &
            App. C/D errata checks, and exact Luescher QC2 & pure 3-body QC3 decoupling.
  Module 5: Application B1 — Zero-free-parameter confrontation with real Lang et al. (arXiv:1610.01422)
            Table III Roper spectrum; Application B2 — Physical-point Fisher bottleneck diagnostic +
            explicitly synthetic CLS-D200 (M_pi=200, M_N=980 MeV) multi-volume Roper pole & 3-channel
            residue closure benchmark with SMC/SPM verification, 5-model AIC, and 50-bootstrap UQ.
"""

import time
from math import sqrt, pi, cos, sin, factorial, exp, erf
import numpy as np
from numpy.polynomial.legendre import leggauss
from scipy.special import erfi, roots_legendre
from scipy.optimize import minimize, least_squares, root, brentq
from scipy.linalg import block_diag, cholesky

T_GLOBAL = time.time()
HC = 197.32698  # MeV fm


# =============================================================================
# SHARED MATHEMATICAL PRIMITIVES (SU(2), Wigner D, CG, RGL Zeta, Cutoffs)
# =============================================================================
SX = np.array([[0, 1], [1, 0]], dtype=complex)
SY = np.array([[0, -1j], [1j, 0]], dtype=complex)
SZ = np.array([[1, 0], [0, -1]], dtype=complex)
I2 = np.eye(2, dtype=complex)
SP_MAT = SX + 1j * SY
SM_MAT = SX - 1j * SY

LM1 = [(0, 0), (1, 1), (1, 0), (1, -1)]
LM0 = [(0, 0)]
LM_ODD = [(1, 1), (1, 0), (1, -1)]

SIGMA_ARR = np.array([SX, SY, SZ], dtype=complex)
GAMMA0 = np.diag([1.0, 1.0, -1.0, -1.0]).astype(complex)
GAMMA_ARR = np.array([
    GAMMA0,
    np.block([[np.zeros((2, 2)), SX], [-SX, np.zeros((2, 2))]]),
    np.block([[np.zeros((2, 2)), SY], [-SY, np.zeros((2, 2))]]),
    np.block([[np.zeros((2, 2)), SZ], [-SZ, np.zeros((2, 2))]]),
], dtype=complex)
GAMMA5 = np.block([[np.zeros((2, 2)), np.eye(2)], [np.eye(2), np.zeros((2, 2))]]).astype(complex)
G_MET = np.diag([1.0, -1.0, -1.0, -1.0])
MET_RS = np.kron(-G_MET, GAMMA0)


def hansen_sharpe_J(x):
    """Exact C^infty Hansen-Sharpe cutoff J(x) = exp(-(1/x)*exp(-1/(1-x))): J(0+)=0, J(1-)=1."""
    if x <= 0.0:
        return 0.0
    if x >= 1.0:
        return 1.0
    return float(np.exp(-np.exp(-1.0 / (1.0 - x)) / x))


def sigma_landau(E, MN, Mpi):
    """Closed-form positive root of the N pi pi pi Landau boundary M_{12}^2(E, sigma) = (MN + 2 Mpi)^2."""
    b = 2.0 * (MN + 2.0 * Mpi) ** 2 - E ** 2 - MN ** 2 - 2.0 * Mpi ** 2
    c = -(E ** 2 - Mpi ** 2) * (MN ** 2 - Mpi ** 2)
    return 0.5 * (-b + sqrt(b ** 2 - 4.0 * c))


def smooth_H_pi(sigma, E, MN, Mpi):
    """Smooth RFT/FVU cutoff H_pi(sigma, E*) vanishing above BOTH SNC (MN^2+2Mpi^2) and Npipipi Landau cut."""
    sig_th = (MN + Mpi) ** 2
    sig_min = max(MN ** 2 + 2.0 * Mpi ** 2, sigma_landau(E, MN, Mpi) + 0.05 * Mpi ** 2)
    if sigma >= sig_th:
        return 1.0
    if sigma <= sig_min:
        return 0.0
    return hansen_sharpe_J((sigma - sig_min) / (sig_th - sig_min))


def smooth_H_N(sigma, Mpi, sig_min_override=None):
    """Smooth RFT/FVU cutoff H_N(sigma) for pi-pi pairs (default sig_min=2*Mpi^2, or 0 for 2509.24778 Sec. 5)."""
    sig_th = 4.0 * Mpi ** 2
    sig_min = (2.0 * Mpi ** 2) if sig_min_override is None else sig_min_override
    if sigma >= sig_th:
        return 1.0
    if sigma <= sig_min:
        return 0.0
    return hansen_sharpe_J((sigma - sig_min) / (sig_th - sig_min))


def smooth_H2_nonoverlap(a_vec, E_lab, P_vec, MN, Mpi):
    """Nondegenerate 2-body N pi cutoff H_2(a) = H_{2,N}(a) H_{2,pi}(P-a) satisfying H_2*H_3 == 0 on shared legs."""
    wa = sqrt(MN ** 2 + float(np.dot(a_vec, a_vec)))
    b_vec = P_vec - a_vec
    wb = sqrt(Mpi ** 2 + float(np.dot(b_vec, b_vec)))
    sig_N = (E_lab - wa) ** 2 - float(np.dot(b_vec, b_vec))
    sig_pi = (E_lab - wb) ** 2 - float(np.dot(a_vec, a_vec))
    h_N = hansen_sharpe_J((2.0 * Mpi ** 2 - sig_N) / (Mpi ** 2))
    h_pi = hansen_sharpe_J((MN ** 2 + 2.0 * Mpi ** 2 - sig_pi) / (2.0 * Mpi ** 2))
    return h_N * h_pi


def cg(j1, m1, j2, m2, J, M):
    """Exact Clebsch-Gordan coefficient <j1 m1; j2 m2 | J M> (half-integers supported)."""
    if abs(m1 + m2 - M) > 1e-9 or abs(m1) > j1 + 1e-9 or abs(m2) > j2 + 1e-9 or abs(M) > J + 1e-9:
        return 0.0
    if J < abs(j1 - j2) - 1e-9 or J > j1 + j2 + 1e-9:
        return 0.0
    f = lambda x: factorial(int(round(x)))
    pref = sqrt((2 * J + 1) * f(J + j1 - j2) * f(J - j1 + j2) * f(j1 + j2 - J) / f(j1 + j2 + J + 1))
    pref *= sqrt(f(J + M) * f(J - M) * f(j1 - m1) * f(j1 + m1) * f(j2 - m2) * f(j2 + m2))
    kmin = int(round(max(0, j2 - J - m1, j1 - J + m2)))
    kmax = int(round(min(j1 + j2 - J, j1 - m1, j2 + m2)))
    s = 0.0
    for k in range(kmin, kmax + 1):
        den = f(k) * f(j1 + j2 - J - k) * f(j1 - m1 - k) * f(j2 + m2 - k) * f(J - j2 + m1 + k) * f(J - j1 - m2 + k)
        s += ((-1) ** k) / den
    return pref * s


def wigner_D_from_su2(U, J):
    """Exact spin-J representation matrix D^J_{m'm}(U) from 2x2 SU(2) matrix U."""
    a, b, c, d = U[0, 0], U[0, 1], U[1, 0], U[1, 1]
    dim = int(round(2 * J + 1))
    ms = [J - k for k in range(dim)]
    D = np.zeros((dim, dim), dtype=complex)
    for i, mp in enumerate(ms):
        for j, m in enumerate(ms):
            jm_p, jm_m = int(round(J + m)), int(round(J - m))
            jmp_p, jmp_m = int(round(J + mp)), int(round(J - mp))
            norm = sqrt(factorial(jmp_p) * factorial(jmp_m) / (factorial(jm_p) * factorial(jm_m)))
            kmin = max(0, int(round(m + mp)))
            kmax = min(jm_p, jmp_p)
            val = 0.0j
            for k in range(kmin, kmax + 1):
                c1 = factorial(jm_p) // (factorial(k) * factorial(jm_p - k))
                c2 = factorial(jm_m) // (factorial(jmp_p - k) * factorial(k - int(round(m + mp))))
                val += c1 * c2 * (a ** k) * (c ** (jm_p - k)) * (b ** (jmp_p - k)) * (d ** (k - int(round(m + mp))))
            D[i, j] = norm * val
    return D


def su2_from_axis_angle(axis, angle):
    axis = np.asarray(axis, dtype=float)
    axis = axis / np.linalg.norm(axis)
    return cos(angle / 2.0) * I2 - 1j * sin(angle / 2.0) * (axis[0] * SX + axis[1] * SY + axis[2] * SZ)


def so3_from_su2(U):
    sig = [SX, SY, SZ]
    R = np.zeros((3, 3), dtype=float)
    for i in range(3):
        for j in range(3):
            R[i, j] = np.real(0.5 * np.trace(sig[i] @ U @ sig[j] @ U.conj().T))
    return R


def generate_OhD():
    gens = [su2_from_axis_angle([1, 0, 0], pi / 2),
            su2_from_axis_angle([0, 1, 0], pi / 2),
            su2_from_axis_angle([0, 0, 1], pi / 2)]
    proper, queue = [I2], [I2]
    while queue:
        cur = queue.pop()
        for g in gens:
            cand = cur @ g
            if not any(np.allclose(cand, x, atol=1e-12) for x in proper):
                proper.append(cand)
                queue.append(cand)
    elems = []
    for U in proper:
        R = so3_from_su2(U)
        elems.append((U, R, +1))
        elems.append((U, -R, -1))
    return elems


OHD = generate_OhD()


def little_group(d_vec):
    d_vec = np.asarray(d_vec, dtype=float)
    return [(U, R, p) for U, R, p in OHD if np.allclose(R @ d_vec, d_vec, atol=1e-12)]


def spin_J_char(U, J):
    tr = np.real(np.trace(U))
    hp = np.arccos(np.clip(0.5 * tr, -1.0, 1.0))
    if abs(sin(hp)) < 1e-12:
        return (1.0 if tr > 0 else (-1.0) ** int(round(2 * J))) * (2 * J + 1)
    return sin((2 * J + 1) * hp) / sin(hp)


# Vectorized unequal-mass RGL zeta functions Z_{lm}(s, gamma, u^2) (Morningstar arXiv:2510.24596 Eqs. (26)-(27))
def _Y_lm_poly_vec(l, m, arr):
    x, y, z = arr[:, 0], arr[:, 1], arr[:, 2]
    if l == 0:
        return np.full(len(x), 1.0 / sqrt(4.0 * pi), dtype=complex)
    if l == 1:
        if m == 0: return sqrt(3.0 / (4.0 * pi)) * z + 0j
        if m == 1: return -sqrt(3.0 / (8.0 * pi)) * (x + 1j * y)
        if m == -1: return sqrt(3.0 / (8.0 * pi)) * (x - 1j * y)
    if l == 2:
        if m == 0: return sqrt(5.0 / (16.0 * pi)) * (2 * z * z - x * x - y * y) + 0j
        if m == 1: return -sqrt(15.0 / (8.0 * pi)) * z * (x + 1j * y)
        if m == -1: return sqrt(15.0 / (8.0 * pi)) * z * (x - 1j * y)
        if m == 2: return sqrt(15.0 / (32.0 * pi)) * (x + 1j * y) ** 2
        if m == -2: return sqrt(15.0 / (32.0 * pi)) * (x - 1j * y) ** 2
    if l == 3:
        if m == 0: return sqrt(7.0 / (16.0 * pi)) * z * (2 * z * z - 3 * x * x - 3 * y * y) + 0j
        if m == 1: return -sqrt(21.0 / (64.0 * pi)) * (x + 1j * y) * (4 * z * z - x * x - y * y)
        if m == -1: return sqrt(21.0 / (64.0 * pi)) * (x - 1j * y) * (4 * z * z - x * x - y * y)
        if m == 2: return sqrt(105.0 / (32.0 * pi)) * z * (x + 1j * y) ** 2
        if m == -2: return sqrt(105.0 / (32.0 * pi)) * z * (x - 1j * y) ** 2
        if m == 3: return -sqrt(35.0 / (64.0 * pi)) * (x + 1j * y) ** 3
        if m == -3: return sqrt(35.0 / (64.0 * pi)) * (x - 1j * y) ** 3
    raise ValueError((l, m))


def _make_grid(nmax):
    r = np.arange(-nmax, nmax + 1, dtype=float)
    gx, gy, gz = np.meshgrid(r, r, r, indexing="ij")
    return np.stack([gx.ravel(), gy.ravel(), gz.ravel()], axis=1)


_GRID_Z = _make_grid(8)
_GRID_W_ALL = _make_grid(5)
_GRID_W = _GRID_W_ALL[np.sum(_GRID_W_ALL ** 2, axis=1) > 0]
_GL_X, _GL_W = leggauss(36)
_T_NODES = 0.5 * (_GL_X + 1.0)
_T_WEIGHTS = 0.5 * _GL_W


def _F0_func(x):
    if abs(x) < 1e-8:
        return -1.0 + x + x * x / 6.0 + x ** 3 / 30.0 + x ** 4 / 168.0
    if x > 0.0:
        sx = sqrt(x)
        return -exp(x) + sqrt(pi) * sx * erfi(sx)
    sx = sqrt(-x)
    return -exp(x) - sqrt(pi) * sx * erf(sx)


def rgl_zeta_all(l_max, s_vec, gamma, u2, Lam=1.0):
    s_vec = np.asarray(s_vec, dtype=float)
    s2 = float(np.dot(s_vec, s_vec))
    if s2 > 1e-14:
        ns = _GRID_Z @ s_vec
        z_arr = _GRID_Z - (1.0 / gamma) * (0.5 + (gamma - 1.0) * ns / s2)[:, None] * s_vec[None, :]
        ws = _GRID_W @ s_vec
        w_arr = _GRID_W - ((1.0 - gamma) * ws / s2)[:, None] * s_vec[None, :]
    else:
        z_arr = _GRID_Z
        w_arr = _GRID_W
    z2 = np.sum(z_arr ** 2, axis=1)
    mask_z = (z2 - u2) < (38.0 / Lam)
    z_sub, z2_sub = z_arr[mask_z], z2[mask_z]
    denom_z = z2_sub - u2
    denom_z = np.where(np.abs(denom_z) < 1e-14, 1e-14, denom_z)
    weight_z = np.exp(-Lam * denom_z) / denom_z

    w2 = np.sum(w_arr ** 2, axis=1)
    mask_w = (pi * pi * w2 / Lam) < 38.0
    w_sub, w2_sub, n_sub = w_arr[mask_w], w2[mask_w], _GRID_W[mask_w]
    phase_w = np.exp(1j * pi * (n_sub @ s_vec))
    exp_arg = Lam * u2 * _T_NODES[None, :] - (pi * pi / Lam) * w2_sub[:, None] / _T_NODES[None, :]
    exp_mat = np.exp(np.clip(exp_arg, -700.0, 700.0))

    res = {}
    for l in range(l_max + 1):
        t_pow = (pi / _T_NODES) ** (l + 1.5) * _T_WEIGHTS
        I_l = exp_mat @ t_pow
        pref_dual = (1j ** l) * gamma / (Lam ** (l + 0.5))
        for m in range(-l, l + 1):
            term1 = np.sum(_Y_lm_poly_vec(l, m, z_sub) * weight_z)
            term2 = (gamma * pi / sqrt(Lam)) * _F0_func(Lam * u2) if l == 0 else 0.0
            term3 = pref_dual * np.sum(phase_w * _Y_lm_poly_vec(l, m, w_sub) * I_l)
            res[(l, m)] = term1 + term2 + term3
    return res


def _sl2c_boost(u_vec, gamma):
    den = sqrt(2.0 * (gamma + 1.0))
    return ((gamma + 1.0) / den) * I2 + (u_vec[0] * SX + u_vec[1] * SY + u_vec[2] * SZ) / den


def _lorentz_boost_4vec(beta, p4):
    b2 = float(np.dot(beta, beta))
    if b2 < 1e-30:
        return p4.copy()
    g = 1.0 / sqrt(1.0 - b2)
    bp = np.dot(beta, p4[1:])
    return np.concatenate([[g * (p4[0] + bp)], p4[1:] + ((g - 1.0) / b2 * bp + g * p4[0]) * beta])


def _dirac_S_boost(beta):
    """Exact 4x4 Dirac Lorentz-boost matrix S(Lambda(beta)) mapping u_lab(p) -> u_cmf(p*) D^{(1/2)}(R_W)."""
    b2 = float(np.dot(beta, beta))
    if b2 < 1e-30:
        return np.eye(4, dtype=complex)
    b = sqrt(b2)
    g = 1.0 / sqrt(1.0 - b2)
    ch, sh = sqrt(0.5 * (g + 1.0)), sqrt(0.5 * (g - 1.0))
    n = beta / b
    n_sig = n[0] * SX + n[1] * SY + n[2] * SZ
    return np.block([[ch * I2, sh * n_sig], [sh * n_sig, ch * I2]])


def wigner_rotation_spin_half(beta, p_vec, m):
    """Exact SU(2) passive Wigner rotation D^{(1/2)}(R(a, p))^{-1} (2509.24778 Eq. C.6)."""
    E = sqrt(m * m + float(np.dot(p_vec, p_vec)))
    u = np.array([E / m, p_vec[0] / m, p_vec[1] / m, p_vec[2] / m])
    u_p = _lorentz_boost_4vec(beta, np.array([E, p_vec[0], p_vec[1], p_vec[2]])) / m
    b2 = float(np.dot(beta, beta))
    g_b = 1.0 / sqrt(1.0 - b2)
    return np.linalg.inv(_sl2c_boost(u_p[1:], u_p[0])) @ _sl2c_boost(g_b * beta, g_b) @ _sl2c_boost(u[1:], u[0])


# =============================================================================
# FULL SPIN-1/2 COUPLED (2+3) RFT ENGINE (I = 5/2, 3/2, 1/2; d^2 = 0, 1, 2, 3)
# =============================================================================
def _build_P_jl_8x8():
    P = {}
    for j, l in [(0.5, 0), (0.5, 1), (1.5, 1)]:
        M = np.zeros((8, 8), dtype=complex)
        l_idx = [i for i, (ll, _) in enumerate(LM1) if ll == l]
        ms_list = [+0.5, -0.5]
        mu_list = [j - k for k in range(int(round(2 * j + 1)))]
        for ip in l_idx:
            mp = LM1[ip][1]
            for sp_i, msp in enumerate(ms_list):
                for ic in l_idx:
                    m = LM1[ic][1]
                    for s_i, ms in enumerate(ms_list):
                        val = sum(cg(l, mp, 0.5, msp, j, mu) * cg(l, m, 0.5, ms, j, mu) for mu in mu_list)
                        M[2 * ip + sp_i, 2 * ic + s_i] = val
        P[(j, l)] = M
    return P


P_JL = _build_P_jl_8x8()


def _rot_to_z_su2(v):
    vn = float(np.linalg.norm(v))
    if vn < 1e-14:
        return I2.copy(), np.eye(3)
    u = v / vn
    if u[2] > 1.0 - 1e-14:
        return I2.copy(), np.eye(3)
    if u[2] < -1.0 + 1e-14:
        U = su2_from_axis_angle([0.0, 1.0, 0.0], pi)
        return U, so3_from_su2(U)
    axis = np.array([u[1], -u[0], 0.0])
    angle = np.arccos(np.clip(u[2], -1.0, 1.0))
    U = su2_from_axis_angle(axis, angle)
    return U, so3_from_su2(U)


def wigner_D_barD_p(E_lab, P_vec, p_vec, MN, Mpi):
    """Exact analytic 8x8 Wigner-rotation overlap matrices D(p), Dbar(p) (arXiv:2509.24778 App. C Table 2)."""
    wp = sqrt(Mpi ** 2 + float(np.dot(p_vec, p_vec)))
    P_pair = P_vec - p_vec
    E_pair = E_lab - wp
    sig = E_pair ** 2 - float(np.dot(P_pair, P_pair))
    P_pair_mag = float(np.linalg.norm(P_pair))
    if P_pair_mag < 1e-12 or sig <= 0.0:
        return np.eye(8, dtype=complex), np.eye(8, dtype=complex)
    E_sub = sqrt(sig)
    gam_Npi = E_pair / E_sub
    q2 = (sig - (MN + Mpi) ** 2) * (sig - (MN - Mpi) ** 2) / (4.0 * sig)
    if abs(q2) < 1e-14:
        return np.eye(8, dtype=complex), np.eye(8, dtype=complex)
    q_st = np.sqrt(complex(q2))
    gam_N = (sig + MN ** 2 - Mpi ** 2) / (2.0 * E_sub * MN)
    A = 1.0 + gam_Npi * gam_N
    B = gam_Npi + gam_N
    C = P_pair_mag * q_st / (E_sub * MN)
    if abs(C) < 1e-10:
        return np.eye(8, dtype=complex), np.eye(8, dtype=complex)
    sApC, sAmC = np.sqrt(A + C), np.sqrt(A - C)
    pref = 1.0 / (np.sqrt(2.0 * (A + B)) * 3.0 * C)
    F1 = sApC * (A + 3 * B + C) - sAmC * (A + 3 * B - C)
    F2 = (1.0 / (5.0 * C)) * (
        sAmC * (2 * A * (A + 5 * B) + (A + 5 * B) * C - 3 * C ** 2)
        - sApC * (2 * A * (A + 5 * B) - (A + 5 * B) * C - 3 * C ** 2)
    )
    F3 = (1.0 / (35.0 * C ** 2)) * (
        sApC * (8 * A ** 2 * (A + 7 * B) - 4 * C * A * (A + 7 * B) + 3 * C ** 2 * (A + 7 * B) + 15 * C ** 3)
        - sAmC * (8 * A ** 2 * (A + 7 * B) + 4 * C * A * (A + 7 * B) + 3 * C ** 2 * (A + 7 * B) - 15 * C ** 3)
    )
    F4 = (4.0 / (5.0 * C)) * ((2 * A + 3 * C) * (A - C) ** 1.5 - (2 * A - 3 * C) * (A + C) ** 1.5)
    F5 = (4.0 / (35.0 * C ** 2)) * (
        (A + C) ** 1.5 * (12 * A ** 2 - 18 * A * C + 5 * C ** 2)
        - (A - C) ** 1.5 * (12 * A ** 2 + 18 * A * C + 5 * C ** 2)
    )
    I1, I2i, I3, I4, I5 = pref * F1, pref * F2, pref * F3, pref * F4, pref * F5

    def make_D0(sgn):
        i4, i5 = sgn * I4, sgn * I5
        M = np.zeros((8, 8), dtype=complex)
        c38, c3, c3s8 = sqrt(3.0 / 8.0), sqrt(3.0), 3.0 / sqrt(8.0)
        M[0:2, 0:2] = I1 * I2;          M[0:2, 2:4] = c38 * i4 * SP_MAT; M[0:2, 4:6] = c3 * I2i * I2;     M[0:2, 6:8] = c38 * i4 * SM_MAT
        M[2:4, 0:2] = -c38 * i4 * SM_MAT; M[2:4, 2:4] = 1.5 * (I1 - I3) * I2; M[2:4, 4:6] = -c3s8 * i5 * SM_MAT
        M[4:6, 0:2] = c3 * I2i * I2;    M[4:6, 2:4] = c3s8 * i5 * SP_MAT; M[4:6, 4:6] = 3.0 * I3 * I2;    M[4:6, 6:8] = c3s8 * i5 * SM_MAT
        M[6:8, 0:2] = -c38 * i4 * SP_MAT; M[6:8, 4:6] = -c3s8 * i5 * SP_MAT; M[6:8, 6:8] = 1.5 * (I1 - I3) * I2
        return M

    U_rot, _ = _rot_to_z_su2(P_pair)
    Dt = np.kron(block_diag(np.array([[1.0]], dtype=complex), wigner_D_from_su2(U_rot, 1)), U_rot)
    Dt_inv = Dt.conj().T
    return Dt_inv @ make_D0(+1.0) @ Dt, Dt_inv @ make_D0(-1.0) @ Dt


def Y_cal_vec(l, m, vec):
    return sqrt(4.0 * pi) * _Y_lm_poly_vec(l, m, vec[None, :])[0]


def F_pair_block(E_pair, P_pair, L_val, m_a, m_b, lms):
    """Build exact Hermitian bar_F_2 = Q F_2 Q (primary mass m_a, secondary m_b) in (l,m) x spin basis."""
    sig = E_pair ** 2 - float(np.dot(P_pair, P_pair))
    E_sub = sqrt(sig)
    gam = E_pair / E_sub
    p_u = 2.0 * pi / L_val
    d_pair = P_pair / p_u
    q2 = 0.25 * sig - 0.5 * (m_a ** 2 + m_b ** 2) + (m_a ** 2 - m_b ** 2) ** 2 / (4.0 * sig)
    u2 = (L_val / (2.0 * pi)) ** 2 * q2
    s_vec = (1.0 + (m_a ** 2 - m_b ** 2) / sig) * d_pair
    Z = rgl_zeta_all(2 * max(l for l, _ in lms), s_vec, gam, u2)
    Nlm = len(lms)
    B = np.zeros((Nlm, Nlm), dtype=complex)
    for a, (Lp, mLp) in enumerate(lms):
        for b, (L, mL) in enumerate(lms):
            w_el = 0.0j
            for l in range(abs(Lp - L), Lp + L + 1, 2):
                m = mL - mLp
                if abs(m) > l:
                    continue
                cc = cg(Lp, 0, l, 0, L, 0) * cg(Lp, mLp, l, m, L, mL)
                if abs(cc) < 1e-15:
                    continue
                w_el += (Z[(l, m)] / (pi ** 1.5 * gam)) * (u2 ** ((Lp + L - l) // 2)) * sqrt((2 * Lp + 1) * (2 * l + 1) / (2 * L + 1)) * cc
            B[a, b] = (p_u ** (Lp + L + 1)) * w_el
    return np.kron((-1.0 / (8.0 * pi * E_sub)) * B, I2), q2


def build_K2_Npi_bar_inv(E_lab, P_vec, p_vec, L_val, MN, Mpi, H_val, qcot_S, q3cot_P1, q3cot_P3, use_wigner=True):
    """Build exact 8x8 bar_K_{2,L}(N pi)^{-1} with Wigner rotations D(p), Dbar(p) (arXiv:2509.24778 Eqs. 2.26, 2.32)."""
    wp = sqrt(Mpi ** 2 + float(np.dot(p_vec, p_vec)))
    P_pair, E_pair = P_vec - p_vec, E_lab - wp
    sig = E_pair ** 2 - float(np.dot(P_pair, P_pair))
    E_sub = sqrt(sig)
    q2 = 0.25 * sig - 0.5 * (MN ** 2 + Mpi ** 2) + (MN ** 2 - Mpi ** 2) ** 2 / (4.0 * sig)
    q_abs = sqrt(abs(q2))
    kS = (1.0 / (8.0 * pi * E_sub)) * (qcot_S(sig, q2) + q_abs * (1.0 - H_val))
    kP1 = (1.0 / (8.0 * pi * E_sub)) * (q3cot_P1(sig, q2) + q_abs * q2 * (1.0 - H_val))
    kP3 = (1.0 / (8.0 * pi * E_sub)) * (q3cot_P3(sig, q2) + q_abs * q2 * (1.0 - H_val))
    K_star_inv = kS * P_JL[(0.5, 0)] + kP1 * P_JL[(0.5, 1)] + kP3 * P_JL[(1.5, 1)]
    if use_wigner and np.linalg.norm(P_pair) > 1e-12 and abs(q2) > 1e-12:
        D, Db = wigner_D_barD_p(E_lab, P_vec, p_vec, MN, Mpi)
        q_c = np.sqrt(complex(q2))
        Q = np.diag([1.0, 1.0, q_c, q_c, q_c, q_c, q_c, q_c])
        Qinv = np.diag([1.0, 1.0, 1.0 / q_c, 1.0 / q_c, 1.0 / q_c, 1.0 / q_c, 1.0 / q_c, 1.0 / q_c])
        K_inv = (Q @ np.linalg.inv(Db) @ Qinv) @ K_star_inv @ (Qinv @ np.linalg.inv(D) @ Q)
    else:
        K_inv = K_star_inv
    return (1.0 / (2.0 * wp * L_val ** 3)) * K_inv


def active_momenta_rft(E_cm, d_vec, L_val, MN, Mpi, m_spec, use_landau=True):
    p_u = 2.0 * pi / L_val
    P_vec = p_u * np.asarray(d_vec, dtype=float)
    E_lab = sqrt(E_cm ** 2 + float(np.dot(P_vec, P_vec)))
    out = []
    for nx in range(-4, 5):
        for ny in range(-4, 5):
            for nz in range(-4, 5):
                n = np.array([nx, ny, nz], dtype=float)
                k = p_u * n
                wk = sqrt(m_spec ** 2 + float(np.dot(k, k)))
                E_pair = E_lab - wk
                if E_pair <= 0.0:
                    continue
                P_pair = P_vec - k
                sig = E_pair ** 2 - float(np.dot(P_pair, P_pair))
                if m_spec == Mpi:
                    if use_landau:
                        H = smooth_H_pi(sig, E_cm, MN, Mpi)
                    else:
                        sig_th, sig_min = (MN + Mpi) ** 2, MN ** 2 + 2.0 * Mpi ** 2
                        H = 1.0 if sig >= sig_th else (0.0 if sig <= sig_min else hansen_sharpe_J((sig - sig_min) / (sig_th - sig_min)))
                else:
                    H = smooth_H_N(sig, Mpi, sig_min_override=(None if use_landau else 0.0))
                if H > 1e-10:
                    out.append((n, k, wk, E_pair, P_pair, sig, H))
    return out


def _build_G_block(E_lab, P_vec, L_val, list_out, lms_out, list_in, lms_in, m_ex):
    no, ni = len(list_out), len(list_in)
    nlmo, nlmi = len(lms_out), len(lms_in)
    G = np.zeros((no * nlmo * 2, ni * nlmi * 2), dtype=complex)
    for io, (_, p_v, wp, Ep_o, Pp_o, _, Ho) in enumerate(list_out):
        beta_o = -Pp_o / Ep_o
        for ii, (_, r_v, wr, Ep_i, Pp_i, _, Hi) in enumerate(list_in):
            beta_i = -Pp_i / Ep_i
            b0 = E_lab - wp - wr
            b_vec = P_vec - p_v - r_v
            denom = b0 ** 2 - float(np.dot(b_vec, b_vec)) - m_ex ** 2
            if abs(denom) < 1e-12:
                denom = 1e-12
            r_st = _lorentz_boost_4vec(beta_o, np.array([wr, r_v[0], r_v[1], r_v[2]]))[1:]
            p_st = _lorentz_boost_4vec(beta_i, np.array([wp, p_v[0], p_v[1], p_v[2]]))[1:]
            Yo = np.array([np.conj(Y_cal_vec(l, m, r_st)) for l, m in lms_out])
            Yi = np.array([Y_cal_vec(l, m, p_st) for l, m in lms_in])
            pref = (Ho * Hi) / (2.0 * wp * L_val ** 3 * 2.0 * wr * L_val ** 3 * denom)
            G[io * nlmo * 2:(io + 1) * nlmo * 2, ii * nlmi * 2:(ii + 1) * nlmi * 2] = np.kron(pref * np.outer(Yo, Yi), I2)
    return G


def build_rft_system(I_tot, E_cm, d_vec, L_val, MN, Mpi, phase_fns, use_landau=True, use_wigner=True):
    """Build complete spin-1/2 coupled (2+3) RFT matrices for I in {5/2, 3/2, 1/2} and arbitrary d_vec in Z^3."""
    p_u = 2.0 * pi / L_val
    P_vec = p_u * np.asarray(d_vec, dtype=float)
    E_lab = sqrt(E_cm ** 2 + float(np.dot(P_vec, P_vec)))
    moms_N = active_momenta_rft(E_cm, d_vec, L_val, MN, Mpi, MN, use_landau=use_landau)
    moms_pi = active_momenta_rft(E_cm, d_vec, L_val, MN, Mpi, Mpi, use_landau=use_landau)
    nN, npi = len(moms_N), len(moms_pi)

    def make_F_K_N(lms, I_pp):
        step = len(lms) * 2
        F_m = np.zeros((nN * step, nN * step), dtype=complex)
        Ki_m = np.zeros((nN * step, nN * step), dtype=complex)
        for idx, (_, _, wk, Ep, Pp, sig, H) in enumerate(moms_N):
            bF, q2 = F_pair_block(Ep, Pp, L_val, Mpi, Mpi, lms)
            F_m[idx * step:(idx + 1) * step, idx * step:(idx + 1) * step] = (H / (2.0 * wk * L_val ** 3)) * bF
            E_sub, q_abs = sqrt(sig), sqrt(abs(q2))
            qpow = 1.0 if lms == LM0 else q2
            val = (1.0 / (2.0 * wk * L_val ** 3)) * (1.0 / (8.0 * pi * E_sub)) * (phase_fns[f"pipi_{I_pp}"](sig, q2) + q_abs * qpow * (1.0 - H))
            Ki_m[idx * step:(idx + 1) * step, idx * step:(idx + 1) * step] = val * np.eye(step, dtype=complex)
        return F_m, Ki_m

    def make_F_K_pi(I_Npi):
        step = len(LM1) * 2
        F_m = np.zeros((npi * step, npi * step), dtype=complex)
        Ki_m = np.zeros((npi * step, npi * step), dtype=complex)
        for idx, (_, kv, wk, Ep, Pp, _, H) in enumerate(moms_pi):
            bF, _ = F_pair_block(Ep, Pp, L_val, MN, Mpi, LM1)
            F_m[idx * step:(idx + 1) * step, idx * step:(idx + 1) * step] = (H / (2.0 * wk * L_val ** 3)) * bF
            Ki_m[idx * step:(idx + 1) * step, idx * step:(idx + 1) * step] = build_K2_Npi_bar_inv(
                E_lab, P_vec, kv, L_val, MN, Mpi, H,
                phase_fns[f"Npi_{I_Npi}_S"], phase_fns[f"Npi_{I_Npi}_P1"], phase_fns[f"Npi_{I_Npi}_P3"],
                use_wigner=use_wigner
            )
        return F_m, Ki_m

    G_pipi = _build_G_block(E_lab, P_vec, L_val, moms_pi, LM1, moms_pi, LM1, MN)
    Pl_pi = np.diag([(-1.0) ** l for _ in range(npi) for l, _ in LM1 for _ in range(2)])
    G_pipi_P = Pl_pi @ G_pipi @ Pl_pi
    G_Npi_e = _build_G_block(E_lab, P_vec, L_val, moms_N, LM0, moms_pi, LM1, Mpi)
    G_piN_e = G_Npi_e.conj().T
    G_Npi_o = _build_G_block(E_lab, P_vec, L_val, moms_N, LM_ODD, moms_pi, LM1, Mpi)
    G_piN_o = G_Npi_o.conj().T

    if I_tot == 2.5:
        FN2, KN2 = make_F_K_N(LM0, 2)
        Fpi32, Kpi32 = make_F_K_pi("32")
        F_3, Ki_3 = block_diag(FN2, Fpi32), block_diag(KN2, Kpi32)
        G_3 = np.block([[np.zeros((FN2.shape[0], FN2.shape[0]), dtype=complex), sqrt(2.0) * G_Npi_e],
                        [sqrt(2.0) * G_piN_e, G_pipi_P]])
        ch_spec = [("N", LM0, moms_N), ("pi", LM1, moms_pi)]
        F2_bar = None
    elif I_tot == 1.5:
        FN2, KN2 = make_F_K_N(LM0, 2)
        FN1, KN1 = make_F_K_N(LM_ODD, 1)
        Fpi32, Kpi32 = make_F_K_pi("32")
        Fpi12, Kpi12 = make_F_K_pi("12")
        F_3, Ki_3 = block_diag(FN2, FN1, Fpi32, Fpi12), block_diag(KN2, KN1, Kpi32, Kpi12)
        Zee = np.zeros((FN2.shape[0], FN2.shape[0]), dtype=complex)
        Zeo = np.zeros((FN2.shape[0], FN1.shape[0]), dtype=complex)
        Zoo = np.zeros((FN1.shape[0], FN1.shape[0]), dtype=complex)
        G_3 = np.block([
            [Zee, Zeo, -sqrt(1 / 3) * G_Npi_e, -sqrt(5 / 3) * G_Npi_e],
            [Zeo.T, Zoo, -sqrt(5 / 3) * G_Npi_o, +sqrt(1 / 3) * G_Npi_o],
            [-sqrt(1 / 3) * G_piN_e, -sqrt(5 / 3) * G_piN_o, -(2 / 3) * G_pipi_P, (sqrt(5) / 3) * G_pipi_P],
            [-sqrt(5 / 3) * G_piN_e, +sqrt(1 / 3) * G_piN_o, (sqrt(5) / 3) * G_pipi_P, +(2 / 3) * G_pipi_P],
        ])
        ch_spec = [("N", LM0, moms_N), ("N", LM_ODD, moms_N), ("pi", LM1, moms_pi), ("pi", LM1, moms_pi)]
        F2_bar, _ = F_pair_block(E_lab, P_vec, L_val, MN, Mpi, LM1)
    elif I_tot == 0.5:
        FN1, KN1 = make_F_K_N(LM_ODD, 1)
        FN0, KN0 = make_F_K_N(LM0, 0)
        Fpi32, Kpi32 = make_F_K_pi("32")
        Fpi12, Kpi12 = make_F_K_pi("12")
        F_3, Ki_3 = block_diag(FN1, FN0, Fpi32, Fpi12), block_diag(KN1, KN0, Kpi32, Kpi12)
        Zoo = np.zeros((FN1.shape[0], FN1.shape[0]), dtype=complex)
        Zoe = np.zeros((FN1.shape[0], FN0.shape[0]), dtype=complex)
        Zee = np.zeros((FN0.shape[0], FN0.shape[0]), dtype=complex)
        G_3 = np.block([
            [Zoo, Zoe, sqrt(2 / 3) * G_Npi_o, sqrt(4 / 3) * G_Npi_o],
            [Zoe.T, Zee, sqrt(4 / 3) * G_Npi_e, -sqrt(2 / 3) * G_Npi_e],
            [sqrt(2 / 3) * G_piN_o, sqrt(4 / 3) * G_piN_e, +(1 / 3) * G_pipi_P, -(2 * sqrt(2) / 3) * G_pipi_P],
            [sqrt(4 / 3) * G_piN_o, -sqrt(2 / 3) * G_piN_e, -(2 * sqrt(2) / 3) * G_pipi_P, -(1 / 3) * G_pipi_P],
        ])
        ch_spec = [("N", LM_ODD, moms_N), ("N", LM0, moms_N), ("pi", LM1, moms_pi), ("pi", LM1, moms_pi)]
        F2_bar, _ = F_pair_block(E_lab, P_vec, L_val, MN, Mpi, LM1)
    else:
        raise ValueError(I_tot)

    def rep_3b(U, R, ps):
        D0 = np.array([[1.0]], dtype=complex)
        D1 = wigner_D_from_su2(U, 1)
        blocks = []
        for _, lms, mlist in ch_spec:
            nm = len(mlist)
            ns_int = [tuple(int(round(x)) for x in item[0]) for item in mlist]
            idx_map = {nv: i for i, nv in enumerate(ns_int)}
            P_perm = np.zeros((nm, nm), dtype=complex)
            for j, nv in enumerate(ns_int):
                rn = tuple(int(round(x)) for x in (R @ np.array(nv, dtype=float)))
                P_perm[idx_map[rn], j] = 1.0
            if lms == LM0:
                ang = D0
            elif lms == LM_ODD:
                ang = (1.0 if ps > 0 else -1.0) * D1
            else:
                ang = block_diag(D0, (1.0 if ps > 0 else -1.0) * D1)
            blocks.append(np.kron(P_perm, np.kron(ang, U)))
        return block_diag(*blocks)

    def rep_2b(U, R, ps):
        D0 = (1.0 if ps > 0 else -1.0) * np.array([[1.0]], dtype=complex)
        D1 = (1.0 if ps > 0 else +1.0) * wigner_D_from_su2(U, 1)
        return np.kron(block_diag(D0, D1), U)

    return {"I": I_tot, "F2": F2_bar, "F": F_3, "G": G_3, "Ki": Ki_3,
            "rep_3b": rep_3b, "rep_2b": rep_2b, "E_lab": E_lab, "P_vec": P_vec,
            "moms_N": moms_N, "moms_pi": moms_pi}


# Vectorized Lorentz-covariant coupled (2+3) K_df builder (Dirac J=1/2^+ and Rarita-Schwinger J=3/2^+)
_Q_C, _Q_W = leggauss(8)
_Q_PHI = np.array([0.0, 0.5 * pi, pi, 1.5 * pi])
_CC, _PP = np.meshgrid(_Q_C, _Q_PHI, indexing="ij")
_CC, _PP = _CC.ravel(), _PP.ravel()
_ST = np.sqrt(np.maximum(0.0, 1.0 - _CC ** 2))
_WW = np.repeat(0.5 * _Q_W / len(_Q_PHI), len(_Q_PHI))
_CP, _SP = np.cos(_PP), np.sin(_PP)


def _Y_cal_LM1_vec(n_hat):
    x, y, z = n_hat[:, 0], n_hat[:, 1], n_hat[:, 2]
    s3, s32 = sqrt(3.0), sqrt(1.5)
    return np.column_stack([np.ones(len(x), dtype=complex), -s32 * (x + 1j * y), s3 * z, +s32 * (x - 1j * y)])


def _dirac_u_rft(p3, MN):
    p2 = p3[:, 0] ** 2 + p3[:, 1] ** 2 + p3[:, 2] ** 2
    w = np.sqrt(MN ** 2 + p2 + 0j)
    s = np.sqrt(w + MN)
    sp = p3[:, 0, None, None] * SX + p3[:, 1, None, None] * SY + p3[:, 2, None, None] * SZ
    I2b = np.broadcast_to(I2, (len(p3), 2, 2))
    top, bot = s[:, None, None] * I2b, sp / s[:, None, None]
    return np.concatenate([top, bot], axis=1), np.concatenate([top, bot], axis=2)


def _rs_T_tensor(P4):
    P2 = float(P4[0] ** 2 - np.dot(P4[1:], P4[1:]))
    P_cov = G_MET @ P4
    g_perp = G_MET - np.outer(P4, P4) / P2
    Pslash = np.tensordot(P_cov, GAMMA_ARR, axes=([0], [0]))
    gam_p = GAMMA_ARR - (P4[:, None, None] / P2) * Pslash[None, :, :]
    return np.einsum("mn,ab->mnab", g_perp, np.eye(4, dtype=complex)) - (1.0 / 3.0) * np.einsum("mac,ncb->mnab", gam_p, gam_p)


def _pair_quad_kin(E_pair, P_pair, MN, Mpi):
    sig = E_pair ** 2 - float(np.dot(P_pair, P_pair))
    q2 = 0.25 * sig - 0.5 * (MN ** 2 + Mpi ** 2) + (MN ** 2 - Mpi ** 2) ** 2 / (4.0 * sig)
    q_c = np.sqrt(complex(q2))
    wN_st = np.sqrt(complex(MN ** 2 + q2))
    beta = -P_pair / E_pair
    b2 = float(np.dot(beta, beta)); b_mag = sqrt(b2); gam = 1.0 / sqrt(1.0 - b2)
    if b_mag > 1e-14:
        e3 = beta / b_mag
        ref = np.array([1.0, 0.0, 0.0]) if abs(e3[0]) < 0.9 else np.array([0.0, 1.0, 0.0])
        e1 = np.cross(e3, ref); e1 /= np.linalg.norm(e1)
        e2 = np.cross(e3, e1)
    else:
        e1, e2, e3 = np.eye(3)
    n_hat = (_ST * _CP)[:, None] * e1 + (_ST * _SP)[:, None] * e2 + _CC[:, None] * e3
    a_st = q_c * n_hat
    bdota = (n_hat @ beta) * q_c
    a_lab = (a_st + ((gam - 1.0) * (bdota / b2))[:, None] * beta[None, :] - (gam * wN_st) * beta[None, :]) if b_mag > 1e-14 else a_st
    w_a = gam * (wN_st - bdota)
    pN4 = np.column_stack([w_a, a_lab])
    pPi4 = np.column_stack([E_pair - w_a, P_pair[None, :] - a_lab])
    Y = _Y_cal_LM1_vec(n_hat)
    ql = np.array([1.0, q_c, q_c, q_c], dtype=complex)
    return pN4, pPi4, (_WW[:, None] * Y) / ql[None, :], (_WW[:, None] * np.conj(Y)) / ql[None, :]


def build_K22_Npi_bar(E_lab, P_vec, MN, Mpi, K22_params):
    """Build exact 8x8 bar_K_22^{N pi}(E*) and its inverse at total 4-momentum P = (E_lab, P_vec),
    sqrt(s) = E* = sqrt(E_lab^2 - P_vec^2), in the overall-CMF canonical spin basis matching F_2 and Briceno (1401.3312)."""
    sig = E_lab ** 2 - float(np.dot(P_vec, P_vec))
    E_cm = sqrt(sig)
    q2 = 0.25 * sig - 0.5 * (MN ** 2 + Mpi ** 2) + (MN ** 2 - Mpi ** 2) ** 2 / (4.0 * sig)
    qcotS, q3cotP1, q3cotP3 = K22_params
    kS = (1.0 / (8.0 * pi * E_cm)) * qcotS(sig, q2)
    kP1 = (1.0 / (8.0 * pi * E_cm)) * q3cotP1(sig, q2)
    kP3 = (1.0 / (8.0 * pi * E_cm)) * q3cotP3(sig, q2)
    K22_inv = kS * P_JL[(0.5, 0)] + kP1 * P_JL[(0.5, 1)] + kP3 * P_JL[(1.5, 1)]
    return np.linalg.inv(K22_inv), K22_inv


def build_coupled_Kdf(sd, MN, Mpi, K0_val, g23_half, g23_3half, K22_params):
    """Build exact Hermitian, LG(P)^D-covariant coupled (2+3) bar_K_df = [[K22, K23], [K23^dag, K33]].
    2-body N pi block uses overall-CMF canonical spin m_s* at total 4-momentum P = (E_lab, P_vec) (matching F_2);
    3-body N pi pi block uses lab-frame canonical spin m_s (matching arXiv:2509.24778);
    K23 connects them covariantly via S(Lambda(-P/E))."""
    I_tot, E_lab, P_vec = sd["I"], sd["E_lab"], sd["P_vec"]
    mN, mpi = sd["moms_N"], sd["moms_pi"]
    need_u = (K0_val != 0.0) or (g23_half != 0.0)
    need_rs = (g23_3half != 0.0) and (I_tot != 2.5)
    T_rs = _rs_T_tensor(np.array([E_lab, P_vec[0], P_vec[1], P_vec[2]], dtype=float)) if need_rs else None
    T_rs_adj = np.conj(np.swapaxes(T_rs, 2, 3)) if need_rs else None

    def stack_iso(RN, LN, Rpi, Lpi, D):
        if I_tot == 2.5:
            return np.hstack([sqrt(0.5) * RN, Rpi]), np.vstack([sqrt(0.5) * LN, Lpi])
        ZoR = np.zeros((D, 6 * len(mN)), dtype=complex)
        ZoL = np.zeros((6 * len(mN), D), dtype=complex)
        if I_tot == 1.5:
            return (np.hstack([sqrt(0.5) * RN, ZoR, -sqrt(1 / 6) * Rpi, -sqrt(5 / 6) * Rpi]),
                    np.vstack([sqrt(0.5) * LN, ZoL, -sqrt(1 / 6) * Lpi, -sqrt(5 / 6) * Lpi]))
        return (np.hstack([ZoR, sqrt(0.5) * RN, sqrt(2 / 3) * Rpi, -sqrt(1 / 3) * Rpi]),
                np.vstack([ZoL, sqrt(0.5) * LN, sqrt(2 / 3) * Lpi, -sqrt(1 / 3) * Lpi]))

    pN_arr = np.array([item[1] for item in mN], dtype=complex) if mN else np.zeros((0, 3), dtype=complex)
    wN_arr = np.array([item[2] for item in mN], dtype=complex) if mN else np.zeros(0, dtype=complex)
    N3 = sd["F"].shape[0]
    K33 = np.zeros((N3, N3), dtype=complex)

    if need_u:
        if len(mN):
            uRN, uLN = _dirac_u_rft(pN_arr, MN)
            MR_N_u = np.transpose(uRN, (1, 0, 2)).reshape(4, 2 * len(mN))
            ML_N_u = uLN.reshape(2 * len(mN), 4)
        else:
            MR_N_u, ML_N_u = np.zeros((4, 0), dtype=complex), np.zeros((0, 4), dtype=complex)
        MR_pi_u = np.zeros((4, 8 * len(mpi)), dtype=complex)
        ML_pi_u = np.zeros((8 * len(mpi), 4), dtype=complex)
        for i, item in enumerate(mpi):
            pN4, _, wYR, wYL = _pair_quad_kin(item[3], item[4], MN, Mpi)
            uR, uL = _dirac_u_rft(pN4[:, 1:], MN)
            MR_pi_u[:, 8 * i:8 * i + 8] = np.einsum("ql,qas->als", wYR, uR).reshape(4, 8)
            ML_pi_u[8 * i:8 * i + 8, :] = np.einsum("ql,qsa->lsa", wYL, uL).reshape(8, 4)
        MR3_u, ML3_u = stack_iso(MR_N_u, ML_N_u, MR_pi_u, ML_pi_u, 4)
        if K0_val != 0.0:
            K33 = K0_val * (ML3_u @ GAMMA0 @ MR3_u)
    if I_tot == 2.5:
        return None, None, K33

    K22, _ = build_K22_Npi_bar(E_lab, P_vec, MN, Mpi, K22_params)
    K23 = np.zeros((8, N3), dtype=complex)
    beta2 = -P_vec / E_lab
    S_b = _dirac_S_boost(beta2)

    if g23_half != 0.0:
        pN4, _, _, wYL = _pair_quad_kin(E_lab, P_vec, MN, Mpi)
        pN_st = np.array([_lorentz_boost_4vec(beta2, p4)[1:] for p4 in pN4])
        _, uL_st = _dirac_u_rft(pN_st, MN)
        ubar_st_g5 = np.einsum("qsa,ab->qsb", uL_st, -GAMMA0 @ S_b @ GAMMA5)
        ML2_u = np.einsum("ql,qsa->lsa", wYL, ubar_st_g5).reshape(8, 4)
        K23 += g23_half * (ML2_u @ MR3_u)

    if need_rs:
        if len(mN):
            kNc_N = np.column_stack([wN_arr, pN_arr]) @ G_MET
            uRN, _ = _dirac_u_rft(pN_arr, MN)
            u5N = np.einsum("ab,qbs->qas", GAMMA5, uRN)
            psi3_N = np.einsum("mnab,qn,qbs->qmas", T_rs, kNc_N, u5N).reshape(len(mN), 16, 2)
            MR_N_rs = np.transpose(psi3_N, (1, 0, 2)).reshape(16, 2 * len(mN))
        else:
            MR_N_rs = np.zeros((16, 0), dtype=complex)
        MR_pi_rs = np.zeros((16, 8 * len(mpi)), dtype=complex)
        for i, item in enumerate(mpi):
            pN4, _, wYR, _ = _pair_quad_kin(item[3], item[4], MN, Mpi)
            kNc = pN4 @ G_MET
            uR, _ = _dirac_u_rft(pN4[:, 1:], MN)
            u5 = np.einsum("ab,qbs->qas", GAMMA5, uR)
            psi3 = np.einsum("mnab,qn,qbs->qmas", T_rs, kNc, u5).reshape(len(pN4), 16, 2)
            MR_pi_rs[:, 8 * i:8 * i + 8] = np.einsum("ql,qas->als", wYR, psi3).reshape(16, 8)
        MR3_rs, _ = stack_iso(MR_N_rs, np.zeros((2 * len(mN), 16), dtype=complex),
                              MR_pi_rs, np.zeros((8 * len(mpi), 16), dtype=complex), 16)
        pN4, pPi4, _, wYL = _pair_quad_kin(E_lab, P_vec, MN, Mpi)
        pPic = pPi4 @ G_MET
        pN_st = np.array([_lorentz_boost_4vec(beta2, p4)[1:] for p4 in pN4])
        _, uL_st = _dirac_u_rft(pN_st, MN)
        uL_eff = np.einsum("qsa,ab->qsb", uL_st, GAMMA0 @ S_b @ GAMMA0)
        psi2L = np.einsum("qsa,mnab,qn->qsmb", uL_eff, T_rs_adj, pPic).reshape(len(pN4), 2, 16)
        ML2_rs = np.einsum("ql,qsa->lsa", wYL, psi2L).reshape(8, 16)
        K23 += g23_3half * (ML2_rs @ MET_RS @ MR3_rs)

    return K22, K23, K33


def _irrep_char_dim(d_vec, irrep, U, ps):
    d2 = int(round(np.dot(d_vec, d_vec)))
    trU = np.trace(U)
    if d2 == 0:
        if irrep == "G1g": return trU, 2
        if irrep == "G1u": return ps * trU, 2
        if irrep == "Hg":  return trU * (trU ** 2 - 2.0), 4
        if irrep == "Hu":  return ps * trU * (trU ** 2 - 2.0), 4
    elif d2 == 1:
        if irrep == "G1": return trU, 2
        if irrep == "G2": return trU * (trU ** 2 - 3.0), 2
    elif d2 == 2:
        if irrep == "G": return trU, 2
    elif d2 == 3:
        if irrep == "G": return trU, 2
        if irrep == "F12": return trU * (trU ** 2 - 3.0), 2
    raise ValueError((d_vec, irrep))


_RFT_PROJ_CACHE = {}


def _get_rft_proj(sd, d_vec, irrep):
    key = (sd["I"], tuple(d_vec), irrep,
           tuple(tuple(int(round(x)) for x in m[0]) for m in sd["moms_N"]),
           tuple(tuple(int(round(x)) for x in m[0]) for m in sd["moms_pi"]))
    if key not in _RFT_PROJ_CACHE:
        lg = little_group(d_vec)
        N3 = sd["F"].shape[0]
        P3 = np.zeros((N3, N3), dtype=complex)
        P2 = np.zeros((8, 8), dtype=complex) if sd["F2"] is not None else None
        d_ir = 2
        for U, R, ps in lg:
            ch, d_ir = _irrep_char_dim(d_vec, irrep, U, ps)
            P3 += np.conj(ch) * sd["rep_3b"](U, R, ps)
            if P2 is not None:
                P2 += np.conj(ch) * sd["rep_2b"](U, R, ps)
        P3 *= d_ir / len(lg)
        ev3, vc3 = np.linalg.eigh(0.5 * (P3 + P3.conj().T))
        V3 = vc3[:, ev3 > 0.5]
        if P2 is not None:
            P2 *= d_ir / len(lg)
            ev2, vc2 = np.linalg.eigh(0.5 * (P2 + P2.conj().T))
            V2 = vc2[:, ev2 > 0.5]
        else:
            V2 = None
        _RFT_PROJ_CACHE[key] = (V2, V3, d_ir)
    return _RFT_PROJ_CACHE[key]


def _eq_eigs(M, d_ir):
    M = 0.5 * (M + M.conj().T)
    inv_s = 1.0 / np.sqrt(np.maximum(np.abs(np.diag(M)), 1.0))
    Me = (inv_s[:, None] * M) * inv_s[None, :]
    Me = 0.5 * (Me + Me.conj().T)
    return np.linalg.eigvalsh(Me)[::d_ir]


# =============================================================================
# MODULE 1: SPIN-1/2 COUPLED (2+3) RFT FORMALISM (ALL ISOSPINS x ALL FRAMES)
# =============================================================================
def run_module_1():
    t1 = time.time()
    print("=" * 78)
    print("MODULE 1: Spin-1/2 Coupled (2+3) RFT Formalism (I=5/2,3/2,1/2; d^2=0,1,2,3)")
    print("=" * 78)

    # 1a. Exact 12x12 charged-to-isospin block diagonalization matching arXiv:2509.24778 Table 1
    C2 = np.array([[sqrt(2 / 3), sqrt(1 / 3)], [sqrt(1 / 3), -sqrt(2 / 3)]])
    C3 = np.array([
        [1 / sqrt(5), 0, 0, 0, sqrt(2 / 5), 0, sqrt(2 / 5), 0, 0, 0],
        [0, 0, 1 / sqrt(10), 1 / sqrt(10), 0, sqrt(2 / 5), 0, 0, 1 / sqrt(5), 1 / sqrt(5)],
        [-sqrt(2 / 15), 0, 0, 0, -2 / sqrt(15), 0, sqrt(3 / 5), 0, 0, 0],
        [0, sqrt(2 / 3), 0, 0, 0, 0, 0, 1 / sqrt(3), 0, 0],
        [0, 0, sqrt(2 / 5), -2 / 3 * sqrt(2 / 5), 0, 1 / 3 * sqrt(2 / 5), 0, 0, 1 / (3 * sqrt(5)), -4 / (3 * sqrt(5))],
        [0, 0, 0, sqrt(2) / 3, 0, sqrt(2) / 3, 0, 0, -2 / 3, -1 / 3],
        [0, -1 / sqrt(3), 0, 0, 0, 0, 0, sqrt(2 / 3), 0, 0],
        [sqrt(2 / 3), 0, 0, 0, -1 / sqrt(3), 0, 0, 0, 0, 0],
        [0, 0, 1 / sqrt(2), 1 / (3 * sqrt(2)), 0, -sqrt(2) / 3, 0, 0, -1 / 3, 1 / 3],
        [0, 0, 0, -2 / 3, 0, 1 / 3, 0, 0, -sqrt(2) / 3, sqrt(2) / 3],
    ])
    assert np.allclose(C2 @ C2.T, np.eye(2), atol=1e-15) and np.allclose(C3 @ C3.T, np.eye(10), atol=1e-14)
    Pe, Po, Pl = np.diag([1.0, 0.0]), np.diag([0.0, 1.0]), np.diag([1.0, -1.0])
    rng = np.random.default_rng(42)
    FN_op, Fpi_op = np.diag([2.1, 2.7]), np.diag([3.3, 3.9])
    GNpi_op, GpiN_op, Gpipi_op = rng.normal(size=(2, 2)), rng.normal(size=(2, 2)), rng.normal(size=(2, 2))
    Z2 = np.zeros((2, 2))
    B4 = np.block([
        [Pe @ FN_op @ Pe, Z2, Pe @ GNpi_op, Pe @ GNpi_op],
        [Z2, Po @ FN_op @ Po, -Po @ GNpi_op, Po @ GNpi_op],
        [GpiN_op @ Pe, -GpiN_op @ Po, Fpi_op, Pl @ Gpipi_op @ Pl],
        [GpiN_op @ Pe, GpiN_op @ Po, Pl @ Gpipi_op @ Pl, Fpi_op],
    ])
    B2 = np.block([[Pe @ FN_op @ Pe, sqrt(2) * Pe @ GNpi_op], [sqrt(2) * GpiN_op @ Pe, Fpi_op + Pl @ Gpipi_op @ Pl]])
    CFG_iso = np.kron(C3, np.eye(2)) @ block_diag(B4, B2, B4) @ np.kron(C3, np.eye(2)).T
    off_err = max(np.max(np.abs(CFG_iso[0:4, 4:])), np.max(np.abs(CFG_iso[4:12, 12:])))
    assert off_err < 1e-14

    # 1a (cont.). Non-circular first-principles SU(2) CG 2x10 charged 2->3 projection (zero I=5/2 leakage,
    # exact unit-prefactor match to 2509.24778 Eqs. A.46-A.47, X^{I;x}.Y^{I;y} = 3 delta_{xy}, & 1/2! Bose weight)
    C5_S = np.array([
        [sqrt(1 / 10), sqrt(2 / 5), sqrt(1 / 5)],
        [-sqrt(1 / 15), -sqrt(4 / 15), sqrt(3 / 10)],
        [sqrt(1 / 3), -sqrt(1 / 3), 0.0],
    ])
    C5_A = np.array([
        [sqrt(1 / 3), 0.0, sqrt(1 / 6)],
        [-sqrt(1 / 6), 0.0, sqrt(1 / 3)],
    ])
    Ych_S = block_diag(np.array([[1.0, 0.0, 1.0, 1.0]]), np.array([[sqrt(0.5), 1.0]]), np.array([[1.0, 0.0, 1.0, 1.0]]))
    Ych_A = block_diag(np.array([[0.0, 1.0, -1.0, 1.0]]), np.array([[0.0, 0.0]]), np.array([[0.0, 1.0, -1.0, 1.0]]))
    Y_iso_S = C5_S @ Ych_S @ C3.T
    Y_iso_A = C5_A @ Ych_A @ C3.T
    Y_exp_S = np.array([
        [sqrt(0.5), 1.0, 0, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, sqrt(0.5), 0, -sqrt(1 / 6), -sqrt(5 / 6), 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0, sqrt(0.5), sqrt(2 / 3), -sqrt(1 / 3)],
    ], dtype=float)
    Y_exp_A = np.array([
        [0, 0, 0, sqrt(0.5), -sqrt(5 / 6), sqrt(1 / 6), 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, sqrt(0.5), 0, sqrt(1 / 3), sqrt(2 / 3)],
    ], dtype=float)
    y23_err = max(np.max(np.abs(Y_iso_S - Y_exp_S)), np.max(np.abs(Y_iso_A - Y_exp_A)))
    # Non-circular first-principles SU(2) CG construction of K23_ch (2x10) in Condon-Shortley spherical basis
    # (NO C2/C3 used in constructing K23_ch!): |p pi0>, |n pi+> -> |pi+ pi- p>, |pi0 pi0 p>, |pi+ pi0 n>
    A_32_S, A_32_A, A_12_S, A_12_A = 1.7, -0.9, -1.3, 0.6
    init_ch = [(+0.5, 0), (-0.5, +1)]
    fin_ch = [(+1, -1, +0.5), (0, 0, +0.5), (+1, 0, -0.5)]
    M_S_cg, M_A_cg = np.zeros((2, 3)), np.zeros((2, 3))
    for i_c, (mN0, mpi0) in enumerate(init_ch):
        for j_c, (m1, m2, mN) in enumerate(fin_ch):
            M_S_cg[i_c, j_c] = (
                A_32_S * cg(1.0, m1, 1.0, m2, 2.0, m1 + m2) * cg(2.0, m1 + m2, 0.5, mN, 1.5, 0.5) * cg(0.5, mN0, 1.0, mpi0, 1.5, 0.5)
                + A_12_S * cg(1.0, m1, 1.0, m2, 0.0, m1 + m2) * cg(0.0, m1 + m2, 0.5, mN, 0.5, 0.5) * cg(0.5, mN0, 1.0, mpi0, 0.5, 0.5)
            )
            M_A_cg[i_c, j_c] = (
                A_32_A * cg(1.0, m1, 1.0, m2, 1.0, m1 + m2) * cg(1.0, m1 + m2, 0.5, mN, 1.5, 0.5) * cg(0.5, mN0, 1.0, mpi0, 1.5, 0.5)
                + A_12_A * cg(1.0, m1, 1.0, m2, 1.0, m1 + m2) * cg(1.0, m1 + m2, 0.5, mN, 0.5, 0.5) * cg(0.5, mN0, 1.0, mpi0, 0.5, 0.5)
            )
    K23_ch_2x10 = M_S_cg @ Ych_S + M_A_cg @ Ych_A
    K23_rot = C2 @ K23_ch_2x10 @ C3.T
    K23_iso_exp = np.vstack([
        A_32_S * Y_exp_S[1] + A_32_A * Y_exp_A[0],
        A_12_S * Y_exp_S[2] + A_12_A * Y_exp_A[1],
    ])
    leak_52 = float(np.max(np.abs(K23_rot[:, 0:2])))
    leak_iso = float(max(np.max(np.abs(K23_rot[0, 6:10])), np.max(np.abs(K23_rot[1, 2:6]))))
    y23_cg_err = float(np.max(np.abs(K23_rot - K23_iso_exp)))
    # Verify Born-level X^{I;x} . Y^{I;y} = 3 delta_{xy} & exact 1/2! Bose 3-body phase-space weight (1/3)||Y||^2 = 1/2
    X_rows = {
        ("5/2", "S"): np.array([sqrt(2), 2.0]),
        ("3/2", "S"): np.array([sqrt(2), 0.0, -2 * sqrt(1 / 6), -2 * sqrt(5 / 6)]),
        ("3/2", "A"): np.array([0.0, sqrt(2), -2 * sqrt(5 / 6), +2 * sqrt(1 / 6)]),
        ("1/2", "S"): np.array([0.0, sqrt(2), +2 * sqrt(2 / 3), -2 * sqrt(1 / 3)]),
        ("1/2", "A"): np.array([sqrt(2), 0.0, +2 * sqrt(1 / 3), +2 * sqrt(2 / 3)]),
    }
    Y_rows = {
        ("5/2", "S"): Y_exp_S[0, 0:2],
        ("3/2", "S"): Y_exp_S[1, 2:6],
        ("3/2", "A"): Y_exp_A[0, 2:6],
        ("1/2", "S"): Y_exp_S[2, 6:10],
        ("1/2", "A"): Y_exp_A[1, 6:10],
    }
    xy_err, bose_err = 0.0, 0.0
    for key_y, yv in Y_rows.items():
        bose_err = max(bose_err, abs((1.0 / 3.0) * float(np.dot(yv, yv)) - 0.5))
        for key_x, xv in X_rows.items():
            if key_x[0] == key_y[0]:
                target = 3.0 if key_x[1] == key_y[1] else 0.0
                xy_err = max(xy_err, abs(float(np.dot(xv, yv)) - target))
    assert max(y23_err, leak_52, leak_iso, y23_cg_err, xy_err, bose_err) < 1e-14

    # Verbatim audit of arXiv:2509.24778 Eq. (2.6) [Eq. (2.5) in v1] vs Eqs. (2.12), (2.32), (3.3)-(3.4), (5.3)
    # In real-valued 2105.12094/2401.06609 convention (used in 2509.24778 Eqs. 2.12, 2.32, 3.3-3.4, 5.3, A.17, A.19-A.21):
    #   F3 = F/3 - F (1 + M2L G)^{-1} M2L F,  M2L = (K2L^{-1} + F)^{-1}  <=>  F/3 - F (K2L^{-1} + F + G)^{-1} F.
    # Replacing K2L -> -K2L turns Eq. (2.6) [v1 (2.5)] verbatim [F/3 + F(1 - M2L G)^{-1} M2L F, M2L=(K2L^{-1}-F)^{-1}] into this form!
    Mpi_b, MN_b, MD_b = 300.0, 1100.0, 1335.0
    sD = MD_b ** 2
    q2D = (sD - (MN_b + Mpi_b) ** 2) * (sD - (MN_b - Mpi_b) ** 2) / (4.0 * sD)
    kapD = sqrt(-q2D)
    q3cotD = (6.0 * pi * MD_b / (14.5 ** 2)) * ((4.5 * Mpi_b) ** 2 - sD)
    K2_inv_D = q3cotD / (8.0 * pi * MD_b * q2D)      # K_2^{-1} = q^3 cot d / (8 pi sqrt(s) q^2) < 0
    F_inf_D = (-1j * (1j * kapD)) / (8.0 * pi * MD_b)  # F_inf = -i q / (8 pi sqrt(s)) = +kappa / (8 pi sqrt(s)) > 0
    pole_plus = abs(K2_inv_D + F_inf_D.real)
    pole_minus = abs(K2_inv_D - F_inf_D.real)
    assert pole_plus < 5e-5 and pole_minus > 5e-3
    print(f"  [PASS] 10x10 charged->isospin block-diag (2509.24778 Table 1): off-block = {off_err:.2e}")
    print(f"  [PASS] Non-circular SU(2) CG 2x10 2->3 projection: unit-pref err={y23_cg_err:.2e}, I=5/2 leak={leak_52:.2e}, off-I={leak_iso:.2e}, X.Y=3d err={xy_err:.2e}, Bose 1/2! err={bose_err:.2e}")
    print(f"  [PASS] 2509.24778 Eq. (2.6) [v1 (2.5)] convention audit at M_Delta=1335 MeV: |K2^-1 + F_inf|={pole_plus:.2e} (pole!) vs |K2^-1 - F_inf|={pole_minus:.2e}")

    # 1b. Exact analytic 2509.24778 App. C Wigner D(p), Dbar(p) vs 2D quadrature + F_pair_block residue + Landau/SNC
    E_w, P_w, p_w = 1850.0, np.array([150.0, -80.0, 220.0]), np.array([90.0, 130.0, -60.0])
    D_ana, Db_ana = wigner_D_barD_p(E_w, P_w, p_w, MN_b, Mpi_b)
    wp_w = sqrt(Mpi_b ** 2 + float(np.dot(p_w, p_w)))
    Pp_w, Ep_w = P_w - p_w, E_w - wp_w
    sig_w = Ep_w ** 2 - float(np.dot(Pp_w, Pp_w)); Esub_w = sqrt(sig_w)
    qst_w = sqrt((sig_w - (MN_b + Mpi_b) ** 2) * (sig_w - (MN_b - Mpi_b) ** 2) / (4.0 * sig_w))
    ENst_w = (sig_w + MN_b ** 2 - Mpi_b ** 2) / (2.0 * Esub_w)
    beta_w = -Pp_w / Ep_w
    xth, wth = roots_legendre(18)
    phis_w = np.linspace(0.0, 2.0 * pi, 18, endpoint=False); wph_w = 2.0 * pi / 18.0
    D_num, Db_num = np.zeros((8, 8), dtype=complex), np.zeros((8, 8), dtype=complex)
    for ct, wt in zip(xth, wth):
        st = sqrt(max(0.0, 1.0 - ct * ct))
        for phi in phis_w:
            uh = np.array([st * cos(phi), st * sin(phi), ct])
            alab = _lorentz_boost_4vec(-beta_w, np.array([ENst_w, *(qst_w * uh)]))[1:]
            W_pass = wigner_rotation_spin_half(beta_w, alab, MN_b)
            Yvs = np.array([_Y_lm_poly_vec(l, m, uh[None, :])[0] for l, m in LM1])
            for i in range(4):
                for j in range(4):
                    D_num[2 * i:2 * i + 2, 2 * j:2 * j + 2] += (wt * wph_w) * np.conj(Yvs[i]) * Yvs[j] * W_pass
                    Db_num[2 * i:2 * i + 2, 2 * j:2 * j + 2] += (wt * wph_w) * np.conj(Yvs[i]) * Yvs[j] * W_pass.conj().T
    err_D = max(np.max(np.abs(D_ana - D_num)), np.max(np.abs(Db_ana - Db_num)))
    err_adj = np.max(np.abs(D_ana - Db_ana.conj().T))
    assert err_D < 1e-10 and err_adj < 1e-14

    # Check F_pair_block pole residue (including parity-mixed l=0 <-> l=1) on z-axis & non-z-axis frames (2509.24778 Eq. A.17)
    L_r = 5.0 / Mpi_b; pu_r = 2.0 * pi / L_r
    res_err = 0.0
    for d_res, n_pick in [([0, 0, 1], [0, 0, 0]), ([0, 1, 1], [1, 0, -1]), ([1, 1, 1], [1, 0, -1])]:
        Pp_r = pu_r * np.array(d_res, dtype=float)
        a_pk = pu_r * np.array(n_pick, dtype=float)
        E_pole = sqrt(MN_b ** 2 + float(np.dot(a_pk, a_pk))) + sqrt(Mpi_b ** 2 + float(np.dot(Pp_r - a_pk, Pp_r - a_pk)))
        deg_modes = []
        for nx in range(-3, 4):
            for ny in range(-3, 4):
                for nz in range(-3, 4):
                    av_d = pu_r * np.array([nx, ny, nz], dtype=float)
                    bv_d = Pp_r - av_d
                    wN_d = sqrt(MN_b ** 2 + float(np.dot(av_d, av_d)))
                    wpi_d = sqrt(Mpi_b ** 2 + float(np.dot(bv_d, bv_d)))
                    if abs((wN_d + wpi_d) - E_pole) < 1e-4:
                        deg_modes.append((av_d, wN_d, wpi_d))
        eps_r = 1e-4
        Fp, _ = F_pair_block(E_pole + eps_r, Pp_r, L_r, MN_b, Mpi_b, LM1)
        Fm, _ = F_pair_block(E_pole - eps_r, Pp_r, L_r, MN_b, Mpi_b, LM1)
        F_res_num = 0.5 * (Fp[::2, ::2] - Fm[::2, ::2])
        F_res_dir = np.zeros((4, 4), dtype=complex)
        for av_d, wN_d, wpi_d in deg_modes:
            a_st_r = _lorentz_boost_4vec(-Pp_r / E_pole, np.array([wN_d, *av_d]))[1:]
            Yv_r = np.array([Y_cal_vec(l, m, a_st_r) for l, m in LM1])
            F_res_dir += (1.0 / L_r ** 3) * np.outer(np.conj(Yv_r), Yv_r) / (4.0 * wN_d * wpi_d * eps_r)
        res_err = max(res_err, float(np.max(np.abs(F_res_num - F_res_dir)) / np.max(np.abs(F_res_dir))))
    assert res_err < 1e-6

    # Check SNC + N pi pi pi Landau boundary across 4 ensembles & RGL zeta Lambda-invariance
    for lbl, MN_e, Mpi_e in [("2509.24778", 1.0, 0.2), ("ETMC", 944.0, 139.43), ("Lang", 969.0, 164.4), ("CLS-D200", 980.0, 200.0)]:
        Emx = MN_e + 3.0 * Mpi_e
        sL = sigma_landau(Emx, MN_e, Mpi_e)
        assert smooth_H_pi(MN_e ** 2 + 2.0 * Mpi_e ** 2, Emx, MN_e, Mpi_e) == 0.0
        assert smooth_H_pi(sL, Emx, MN_e, Mpi_e) == 0.0
        assert smooth_H_pi((MN_e + Mpi_e) ** 2, Emx, MN_e, Mpi_e) == 1.0
    max_lam_err = max(max(abs(rgl_zeta_all(3, sv, g, u2, Lam=0.8)[k] - rgl_zeta_all(3, sv, g, u2, Lam=1.5)[k]) for k in rgl_zeta_all(3, sv, g, u2, Lam=0.8))
                      for sv, g, u2 in [([0, 0, 0], 1.0, 0.73), ([0, 0, 1.45], 1.12, 0.42), ([1.3, 1.3, 1.3], 1.24, -0.31)])
    assert max_lam_err < 1e-13

    # Check nondegenerate non-overlap cutoffs H_2(a) * H_3(p1,p2,p3) == 0, overall-CMF Dirac boost completeness,
    # and 2PI+ Dirac self-energy double-pole cancellation
    E_ov, P_ov = 1755.0, np.array([120.0, -90.0, 210.0])
    El_ov = sqrt(E_ov ** 2 + float(np.dot(P_ov, P_ov)))
    pN4_ov, _, _, _ = _pair_quad_kin(El_ov, P_ov, MN_b, Mpi_b)
    h2_on_err = max(abs(smooth_H2_nonoverlap(p4[1:].real, El_ov, P_ov, MN_b, Mpi_b) - 1.0) for p4 in pN4_ov)
    max_ov = 0.0
    for _ in range(500):
        av = rng.normal(0.0, 750.0, size=3)
        h2v = smooth_H2_nonoverlap(av, El_ov, P_ov, MN_b, Mpi_b)
        wa_v = sqrt(MN_b ** 2 + float(np.dot(av, av)))
        bv = P_ov - av
        wb_v = sqrt(Mpi_b ** 2 + float(np.dot(bv, bv)))
        sigN_v = (El_ov - wa_v) ** 2 - float(np.dot(bv, bv))
        sigP_v = (El_ov - wb_v) ** 2 - float(np.dot(av, av))
        max_ov = max(max_ov, h2v * smooth_H_N(sigN_v, Mpi_b), h2v * smooth_H_pi(sigP_v, E_ov, MN_b, Mpi_b))
    beta_ov = -P_ov / El_ov
    Sb_ov = _dirac_S_boost(beta_ov)
    Sb_inv = np.linalg.inv(Sb_ov)
    p3_t = np.array([180.0, -140.0, 260.0])
    p4_t = np.array([sqrt(MN_b ** 2 + float(np.dot(p3_t, p3_t))), *p3_t])
    p4_st = _lorentz_boost_4vec(beta_ov, p4_t)
    u_lab_t = _dirac_u_rft(p3_t[None, :], MN_b)[0][0]
    u_st_t = _dirac_u_rft(p4_st[1:].real[None, :], MN_b)[0][0]
    W_t = wigner_rotation_spin_half(beta_ov, p3_t, MN_b)
    boost_u_err = float(np.max(np.abs(Sb_ov @ u_lab_t - u_st_t @ W_t))) / float(np.max(np.abs(u_lab_t)))
    comp_err = float(np.max(np.abs(Sb_inv @ (u_st_t @ (u_st_t.conj().T @ GAMMA0)) @ Sb_ov - (u_lab_t @ (u_lab_t.conj().T @ GAMMA0))))) / float(np.max(np.abs(u_lab_t @ (u_lab_t.conj().T @ GAMMA0))))
    # Moving-frame hybrid CMF-2b/lab-3b vertex vs W(Lambda_P, p_N) @ lab_vertex (1/2^+ & 3/2^+ RS)
    T_ov = _rs_T_tensor(np.array([El_ov, *P_ov], dtype=float))
    T_ov_adj = np.conj(np.swapaxes(T_ov, 2, 3))
    kN_ov = np.array([140.0, -210.0, 165.0])
    uk_ov = _dirac_u_rft(kN_ov[None, :].astype(complex), MN_b)[0][0]
    kNc_ov = np.array([sqrt(MN_b ** 2 + float(np.dot(kN_ov, kN_ov))), *kN_ov]) @ G_MET
    psi3_ov = np.einsum("mnab,n,bc,cs->mas", T_ov, kNc_ov, GAMMA5, uk_ov).reshape(16, 2)
    hyb_12_err, hyb_32_err = 0.0, 0.0
    for p4_l in pN4_ov[:6]:
        pN_l = p4_l[1:].real
        pN_s = _lorentz_boost_4vec(beta_ov, p4_l.real)[1:]
        pPi_c = (np.array([El_ov, *P_ov]) - p4_l.real) @ G_MET
        _, uLs = _dirac_u_rft(pN_s[None, :].astype(complex), MN_b)
        _, uLl = _dirac_u_rft(pN_l[None, :].astype(complex), MN_b)
        W_l = wigner_rotation_spin_half(beta_ov, pN_l, MN_b)
        a_h = (uLs[0] @ (-GAMMA0 @ Sb_ov @ GAMMA5)) @ uk_ov
        a_w = W_l @ ((uLl[0] @ (-GAMMA0 @ GAMMA5)) @ uk_ov)
        hyb_12_err = max(hyb_12_err, float(np.max(np.abs(a_h - a_w)) / np.max(np.abs(a_h))))
        r_h = np.einsum("sa,mnab,n->smb", uLs[0] @ (GAMMA0 @ Sb_ov @ GAMMA0), T_ov_adj, pPi_c).reshape(2, 16) @ MET_RS @ psi3_ov
        r_w = W_l @ (np.einsum("sa,mnab,n->smb", uLl[0], T_ov_adj, pPi_c).reshape(2, 16) @ MET_RS @ psi3_ov)
        hyb_32_err = max(hyb_32_err, float(np.max(np.abs(r_h - r_w)) / np.max(np.abs(r_h))))
    # 2PI+ fermion self-energy double-pole cancellation: (a_slash - M_N)^{-1} (a_slash - M_N)^2 (a_slash - M_N)^{-1} = I_4
    p4_off = np.array([p4_t[0] + 35.0, *p3_t])
    asl = p4_off[0] * GAMMA_ARR[0] - p4_off[1] * GAMMA_ARR[1] - p4_off[2] * GAMMA_ARR[2] - p4_off[3] * GAMMA_ARR[3]
    S_off = (asl + MN_b * np.eye(4)) / (p4_off[0] ** 2 - float(np.dot(p3_t, p3_t)) - MN_b ** 2)
    dirac_2pi_err = float(np.max(np.abs(S_off @ ((asl - MN_b * np.eye(4)) @ (asl - MN_b * np.eye(4))) @ S_off - np.eye(4))))
    assert h2_on_err < 1e-14 and max_ov == 0.0 and boost_u_err < 1e-14 and comp_err < 1e-14 and hyb_12_err < 1e-14 and hyb_32_err < 1e-14 and dirac_2pi_err < 1e-13

    print(f"  [PASS] 2509.24778 App. C Wigner D(p), Dbar(p) vs 2D quad: err={err_D:.2e}, D=Db^dag err={err_adj:.2e}")
    print(f"  [PASS] F_pair_block Eq. (A.17) residue (d^2=1,2,3; l=0,1): max rel err={res_err:.2e}; RGL Z_lm Lam-inv={max_lam_err:.2e}; Landau/SNC OK")
    print(f"  [PASS] Nondegenerate H_2*H_3=0 (500 shared legs): max={max_ov:.1e}, H_2(on-shell)=1 err={h2_on_err:.1e}; 2PI+ pole-cancel={dirac_2pi_err:.2e}")
    print(f"  [PASS] CMF Dirac boost & hybrid K23 vs W @ lab: u-boost={boost_u_err:.2e}, 1/2^+={hyb_12_err:.2e}, 3/2^+ RS={hyb_32_err:.2e}")

    # 1c. Exact Hermiticity, LG(P)^D covariance, standalone Briceno (1401.3312) QC2 match, & coupled (2+3) unitarity across ALL 12 channels
    Mpi, MN = 1.0, 1100.0 / 300.0
    phase_all = {
        "pipi_2": lambda s, q2: (Mpi ** 2 * sqrt(s) / (s - 2.0 * Mpi ** 2)) * (-4.73),
        "pipi_0": lambda s, q2: (Mpi ** 2 * sqrt(s) / (s - 0.5 * Mpi ** 2)) * 1.8,
        "pipi_1": lambda s, q2: (6.0 * pi * sqrt(s) / (5.8 ** 2)) * ((2.6 * Mpi) ** 2 - s),
        "Npi_32_S": lambda s, q2: -Mpi / 0.332,
        "Npi_32_P1": lambda s, q2: -Mpi ** 3 / 0.05,
        "Npi_32_P3": lambda s, q2: (6.0 * pi * sqrt(s) / (14.5 ** 2)) * ((4.5 * Mpi) ** 2 - s),
        "Npi_12_S": lambda s, q2: +Mpi / 0.25,
        "Npi_12_P1": lambda s, q2: (6.0 * pi * sqrt(s) / (12.0 ** 2)) * ((5.0 * Mpi) ** 2 - s),
        "Npi_12_P3": lambda s, q2: -Mpi ** 3 / 0.04,
    }
    K22_p = {1.5: (phase_all["Npi_32_S"], phase_all["Npi_32_P1"], phase_all["Npi_32_P3"]),
             0.5: (phase_all["Npi_12_S"], phase_all["Npi_12_P1"], phase_all["Npi_12_P3"])}

    def _build_rho3_free(sd_i, L_v):
        def _blk(mlist, lms, ma, mb):
            d_el = []
            for _, _, wk, _, _, sig, H in mlist:
                E_sub = sqrt(sig)
                q2_s = 0.25 * sig - 0.5 * (ma ** 2 + mb ** 2) + (ma ** 2 - mb ** 2) ** 2 / (4.0 * sig)
                pref = (-1j * sqrt(q2_s) if q2_s > 0.0 else sqrt(-q2_s)) / (8.0 * pi * E_sub)
                fac = (H / (3.0 * 2.0 * wk * L_v ** 3)) * pref
                for l, _ in lms:
                    v = fac * (q2_s ** l)
                    d_el.extend([v, v])
            return np.diag(np.array(d_el, dtype=complex))
        mN_i, mpi_i = sd_i["moms_N"], sd_i["moms_pi"]
        if sd_i["I"] == 1.5:
            return block_diag(_blk(mN_i, LM0, Mpi, Mpi), _blk(mN_i, LM_ODD, Mpi, Mpi),
                              _blk(mpi_i, LM1, MN, Mpi), _blk(mpi_i, LM1, MN, Mpi))
        return block_diag(_blk(mN_i, LM_ODD, Mpi, Mpi), _blk(mN_i, LM0, Mpi, Mpi),
                          _blk(mpi_i, LM1, MN, Mpi), _blk(mpi_i, LM1, MN, Mpi))

    # Cubic-rotation invariance of K22^{-1} + F2 across moving-frame orbits
    max_rot_err = 0.0
    for d_a, d_b in [([0, 0, 1], [1, 0, 0]), ([0, 1, 1], [1, 0, -1]), ([1, 1, 1], [-1, 1, -1])]:
        evs_ab = []
        for dv_r in (d_a, d_b):
            Pv_r = (2.0 * pi / 5.0) * np.array(dv_r, dtype=float)
            El_r = sqrt(5.85 ** 2 + float(np.dot(Pv_r, Pv_r)))
            F2_r, _ = F_pair_block(El_r, Pv_r, 5.0, MN, Mpi, LM1)
            _, K22i_r = build_K22_Npi_bar(El_r, Pv_r, MN, Mpi, K22_p[1.5])
            evs_ab.append(np.sort(np.linalg.eigvalsh(0.5 * ((K22i_r + F2_r) + (K22i_r + F2_r).conj().T))))
        max_rot_err = max(max_rot_err, float(np.max(np.abs(evs_ab[0] - evs_ab[1]))))

    max_hF3, max_cF3, max_hK, max_cK, max_bric_err, max_rs_leak, max_unit_err, max_schur_err, max_act_ov = 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0
    for I_tot in [2.5, 1.5, 0.5]:
        for dv in [[0, 0, 0], [0, 0, 1], [0, 1, 1], [1, 1, 1]]:
            sd = build_rft_system(I_tot, 5.85, dv, 5.0, MN, Mpi, phase_all, use_landau=True, use_wigner=True)
            for _, kv, _, _, _, _, Hv in sd["moms_N"]:
                max_act_ov = max(max_act_ov, Hv * smooth_H2_nonoverlap(kv, sd["E_lab"], sd["P_vec"], MN, Mpi))
            for _, kv, _, _, _, _, Hv in sd["moms_pi"]:
                max_act_ov = max(max_act_ov, Hv * smooth_H2_nonoverlap(sd["P_vec"] - kv, sd["E_lab"], sd["P_vec"], MN, Mpi))
            F, G, Ki = sd["F"], sd["G"], sd["Ki"]
            F3 = F / 3.0 - F @ np.linalg.solve(Ki + F + G, F)
            K22, K23, K33 = build_coupled_Kdf(sd, MN, Mpi, 150.0, 400.0, 1200.0, K22_p.get(I_tot, None))
            max_hF3 = max(max_hF3, np.max(np.abs(F3 - F3.conj().T)) / np.max(np.abs(F3)))
            if I_tot == 2.5:
                max_hK = max(max_hK, np.max(np.abs(K33 - K33.conj().T)) / np.max(np.abs(K33)))
            else:
                K32 = K23.conj().T
                Kf = np.block([[K22, K23], [K32, K33]])
                max_hK = max(max_hK, np.max(np.abs(Kf - Kf.conj().T)) / np.max(np.abs(Kf)))
                # Cross-check K22^{-1} + F2 against standalone Briceno (1401.3312) moving-frame box_matrix_full!
                _, K22_inv = build_K22_Npi_bar(sd["E_lab"], sd["P_vec"], MN, Mpi, K22_p[I_tot])
                B_br, q2_br = box_matrix_full(5.85, dv, 5.0, MN, Mpi, channels=[(0.5, 0), (0.5, 1), (1.5, 1)])
                qS, qP1, qP3 = K22_p[I_tot]
                K_br = np.diag([qS(5.85 ** 2, q2_br)] * 2 + [qP1(5.85 ** 2, q2_br)] * 2 + [qP3(5.85 ** 2, q2_br)] * 4)
                ev_rft2 = np.sort(np.linalg.eigvalsh(0.5 * ((K22_inv + sd["F2"]) + (K22_inv + sd["F2"]).conj().T)))
                ev_bric = np.sort(np.linalg.eigvalsh(0.5 * ((K_br - B_br) + (K_br - B_br).conj().T) / (8.0 * pi * 5.85)))
                max_bric_err = max(max_bric_err, float(np.max(np.abs(ev_rft2 - ev_bric))))
                # Check Sec. 1.5 Schur elimination & coupled (2+3) resolvent unitarity on physical (rho_2, (1/3) rho_3^free)
                q2_st = sqrt(q2_br)
                rho2 = (-1j * q2_st / (8.0 * pi * 5.85)) * np.diag([1.0, 1.0, q2_br, q2_br, q2_br, q2_br, q2_br, q2_br])
                rho3 = _build_rho3_free(sd, 5.0)
                assert np.any(np.abs(np.diag(rho3).imag) > 0.0) and np.any(np.abs(np.diag(rho3).imag) == 0.0)
                rho_blk = block_diag(rho2, rho3)
                T_blk = Kf @ np.linalg.inv(np.eye(Kf.shape[0], dtype=complex) + rho_blk @ Kf)
                inv2_L = np.linalg.inv(np.eye(8, dtype=complex) + K22 @ rho2)
                inv2_R = np.linalg.inv(np.eye(8, dtype=complex) + rho2 @ K22)
                V33 = K33 - K32 @ rho2 @ inv2_L @ K23
                T33_s = V33 @ np.linalg.inv(np.eye(K33.shape[0], dtype=complex) + rho3 @ V33)
                T23_s = inv2_L @ K23 @ (np.eye(K33.shape[0], dtype=complex) - rho3 @ T33_s)
                T32_s = (np.eye(K33.shape[0], dtype=complex) - T33_s @ rho3) @ K32 @ inv2_R
                T22_s = inv2_L @ (K22 - K23 @ rho3 @ T32_s)
                T_schur = np.block([[T22_s, T23_s], [T32_s, T33_s]])
                max_schur_err = max(max_schur_err, float(np.max(np.abs(T_schur - T_blk)) / np.max(np.abs(T_blk))))
                imT = (T_blk - T_blk.conj().T) / (2.0j)
                imRho = (rho_blk - rho_blk.conj().T) / (2.0j)
                max_unit_err = max(max_unit_err, float(np.max(np.abs(imT + T_blk.conj().T @ imRho @ T_blk))) / float(np.max(np.abs(imT))))
            for U, R, ps in little_group(dv):
                U3 = sd["rep_3b"](U, R, ps)
                max_cF3 = max(max_cF3, np.max(np.abs(U3 @ F3 @ U3.conj().T - F3)) / np.max(np.abs(F3)))
                max_cK = max(max_cK, np.max(np.abs(U3 @ K33 @ U3.conj().T - K33)) / np.max(np.abs(K33)))
                if I_tot != 2.5:
                    U2 = sd["rep_2b"](U, R, ps)
                    max_cF3 = max(max_cF3, np.max(np.abs(U2 @ sd["F2"] @ U2.conj().T - sd["F2"])) / np.max(np.abs(sd["F2"])))
                    max_cK = max(max_cK, np.max(np.abs(U2 @ K22 @ U2.conj().T - K22)) / np.max(np.abs(K22)),
                                 np.max(np.abs(U2 @ K23 @ U3.conj().T - K23)) / np.max(np.abs(K23)))
            if I_tot == 1.5:
                _, K23_rs, _ = build_coupled_Kdf(sd, MN, Mpi, 0.0, 0.0, 1200.0, K22_p[1.5])
                leak = max(np.linalg.norm(P_JL[(0.5, 0)] @ K23_rs), np.linalg.norm(P_JL[(0.5, 1)] @ K23_rs)) / np.linalg.norm(P_JL[(1.5, 1)] @ K23_rs)
                max_rs_leak = max(max_rs_leak, leak)
    assert max_act_ov == 0.0 and max(max_hF3, max_cF3, max_hK, max_cK, max_bric_err, max_rot_err, max_rs_leak, max_unit_err, max_schur_err) < 1e-12
    print(f"  [PASS] All 12 channels (I=5/2,3/2,1/2 x d^2=0..3): Herm(F3)={max_hF3:.2e}, cov(F3,F2)={max_cF3:.2e}, Herm(K_df)={max_hK:.2e}, cov(K_df)={max_cK:.2e}, active H2*H3={max_act_ov:.1e}")
    print(f"  [PASS] Total-P K22+F2 vs Briceno (1401.3312) QC2 (all 4 frames, I=3/2,1/2): max err={max_bric_err:.2e}; cubic-rot inv={max_rot_err:.2e}")
    print(f"  [PASS] All-frame RS K23^(3/2+) P_33 purity: leak={max_rs_leak:.2e}; physical (rho2,(1/3)rho3^free) Schur={max_schur_err:.2e}, unitarity={max_unit_err:.2e}")

    # 1d. Quantitative Reproduction of arXiv:2509.24778 Sec. 5 Figs. 3 & 4 (I=5/2, G_1g(0))
    phase_2509 = dict(phase_all)
    phase_2509["Npi_32_P1"] = lambda s, q2: 1e6  # P_31 effectively 0 (a_1=1e-6) as in 2509.24778 Sec. 5, well-conditioned!

    def solve_G1g_2509(MpiL, lo, hi, K0v=0.0):
        def eigs_g1g(E):
            sd = build_rft_system(2.5, E, [0, 0, 0], MpiL, MN, Mpi, phase_2509, use_landau=False, use_wigner=True)
            _, V3, d_ir = _get_rft_proj(sd, [0, 0, 0], "G1g")
            Fs = V3.conj().T @ sd["F"] @ V3
            As = V3.conj().T @ (sd["Ki"] + sd["F"] + sd["G"]) @ V3
            F3s = 0.5 * ((Fs / 3.0 - Fs @ np.linalg.solve(As, Fs)) + (Fs / 3.0 - Fs @ np.linalg.solve(As, Fs)).conj().T)
            if K0v == 0.0:
                return np.sort(1.0 / np.linalg.eigvalsh(F3s)[::d_ir])
            else:
                _, _, K33 = build_coupled_Kdf(sd, MN, Mpi, K0v, 0.0, 0.0, None)
                return _eq_eigs(np.linalg.inv(F3s) + V3.conj().T @ K33 @ V3, d_ir)
        ea, eb = eigs_g1g(lo), eigs_g1g(hi)
        assert len(ea) == len(eb), f"Shell jump inside [{lo}, {hi}]"
        kh = min([k for k in range(len(ea)) if ea[k] * eb[k] < 0], key=lambda k: abs(ea[k]) + abs(eb[k]))
        r = brentq(lambda E: float(eigs_g1g(E)[kh]), lo, hi, xtol=1e-10)
        assert abs(eigs_g1g(r)[kh]) < 1e-2 * max(abs(ea[kh]), abs(eb[kh])), f"Non-zero residual at {r}"
        return r

    r_L4_0 = solve_G1g_2509(4.0, 5.815, 5.835, 0.0)
    r_L5_0 = solve_G1g_2509(5.0, 5.740, 5.7439, 0.0)
    r_L6_0 = solve_G1g_2509(6.0, 5.702, 5.716, 0.0)
    r_L7_D = solve_G1g_2509(7.0, 5.864, 5.873, 0.0)
    r_L4_m = solve_G1g_2509(4.0, 5.855, 5.880, -500.0)
    r_L4_p = solve_G1g_2509(4.0, 5.780, 5.805, +500.0)
    r_L5_m = solve_G1g_2509(5.0, 5.745, 5.760, -500.0)
    r_L5_p = solve_G1g_2509(5.0, 5.728, 5.742, +500.0)
    assert r_L4_m > r_L4_0 > r_L4_p and r_L5_m > r_L5_0 > r_L5_p
    assert abs(r_L4_0 - 5.826) < 0.002 and abs(r_L7_D - 5.868) < 0.003
    print("  [PASS] arXiv:2509.24778 Sec. 5 Benchmark (I=5/2, G_1g(0), M_N=1100, M_pi=300, M_Delta=1335 MeV):")
    print(f"         Fig. 3 (K_0=0)     : L=4->{r_L4_0:.5f}, L=5->{r_L5_0:.5f}, L=6->{r_L6_0:.5f} (Npipi), L=7->{r_L7_D:.5f} (Delta*pi)")
    print(f"         Fig. 4 (K_0=+-500) : L=4 [-500/0/+500]=[{r_L4_m:.5f}, {r_L4_0:.5f}, {r_L4_p:.5f}] | L=5=[{r_L5_m:.5f}, {r_L5_0:.5f}, {r_L5_p:.5f}]")
    print(f"  Module 1 elapsed: {time.time() - t1:.2f} s")
    return phase_all, K22_p


# =============================================================================
# MODULE 2: PHYSICAL COUPLED (2+3) RFT <-> FVU SPECTRUM EQUIVALENCE & HYBRIDIZATION
# =============================================================================
def run_module_2(phase_all, K22_p):
    t2 = time.time()
    print("\n" + "=" * 78)
    print("MODULE 2: Physical Coupled (2+3) RFT <-> FVU Spectrum Equivalence & Hybridization")
    print("=" * 78)
    Mpi, MN = 1.0, 1100.0 / 300.0

    def eval_rft_fvu(I_tot, dv, ir, E, L, K0v, gh, g3h):
        sd = build_rft_system(I_tot, E, dv, L, MN, Mpi, phase_all, use_landau=True, use_wigner=True)
        K22, K23, K33 = build_coupled_Kdf(sd, MN, Mpi, K0v, gh, g3h, K22_p.get(I_tot, None))
        V2, V3, d_ir = _get_rft_proj(sd, dv, ir)
        Fs = V3.conj().T @ sd["F"] @ V3
        Gs = V3.conj().T @ sd["G"] @ V3
        Kis = V3.conj().T @ sd["Ki"] @ V3
        K33s = V3.conj().T @ K33 @ V3
        As = Kis + Fs + Gs
        F3s = 0.5 * ((Fs / 3.0 - Fs @ np.linalg.solve(As, Fs)) + (Fs / 3.0 - Fs @ np.linalg.solve(As, Fs)).conj().T)
        M3 = np.eye(Fs.shape[0], dtype=complex) + (1.0 / 3.0) * (Fs @ K33s)
        K33t = K33s @ np.linalg.inv(M3)
        if I_tot == 2.5 or V2 is None or V2.shape[1] == 0:
            H_RFT = np.linalg.inv(F3s) + K33s
            M_FVU = As - Fs @ K33t @ Fs
        else:
            F2s = V2.conj().T @ sd["F2"] @ V2
            K22s = V2.conj().T @ K22 @ V2
            K23s = V2.conj().T @ K23 @ V3
            K32s = K23s.conj().T
            H_RFT = np.block([[np.linalg.inv(F2s) + K22s, K23s], [K32s, np.linalg.inv(F3s) + K33s]])
            MinvF = np.linalg.solve(M3, Fs)
            K22t = K22s - (1.0 / 3.0) * (K23s @ MinvF @ K32s)
            B23 = K23s @ MinvF
            M_FVU = np.block([[-(np.linalg.inv(F2s) + K22t), B23], [B23.conj().T, As - Fs @ K33t @ Fs]])
        _, lf = np.linalg.slogdet(M_FVU); _, lr = np.linalg.slogdet(H_RFT)
        _, la = np.linalg.slogdet(As);    _, lm = np.linalg.slogdet(M3)
        _, lf3 = np.linalg.slogdet(F3s)
        return _eq_eigs(H_RFT, d_ir), _eq_eigs(M_FVU, d_ir), abs(lf - (la - lm + lf3 + lr))

    def solve_pair(I_tot, dv, ir, L, lo, hi, K0v, gh, g3h):
        er_lo, ef_lo, d_lo = eval_rft_fvu(I_tot, dv, ir, lo, L, K0v, gh, g3h)
        er_hi, ef_hi, d_hi = eval_rft_fvu(I_tot, dv, ir, hi, L, K0v, gh, g3h)
        assert len(er_lo) == len(er_hi) and len(ef_lo) == len(ef_hi), f"Shell jump inside [{lo}, {hi}]"
        kr = min([k for k in range(len(er_lo)) if er_lo[k] * er_hi[k] < 0], key=lambda k: abs(er_lo[k]) + abs(er_hi[k]))
        kf = min([k for k in range(len(ef_lo)) if ef_lo[k] * ef_hi[k] < 0], key=lambda k: abs(ef_lo[k]) + abs(ef_hi[k]))
        r_rft = brentq(lambda E: float(eval_rft_fvu(I_tot, dv, ir, E, L, K0v, gh, g3h)[0][kr]), lo, hi, xtol=1e-11)
        r_fvu = brentq(lambda E: float(eval_rft_fvu(I_tot, dv, ir, E, L, K0v, gh, g3h)[1][kf]), lo, hi, xtol=1e-11)
        er_r, ef_r, _ = eval_rft_fvu(I_tot, dv, ir, r_rft, L, K0v, gh, g3h)
        assert np.min(np.abs(er_r)) < 1e-8 and np.min(np.abs(ef_r)) < 1e-8
        return r_rft, r_fvu, max(d_lo, d_hi)

    # 2a. ALL 12 channels (3 isospins x 4 frames): independent RFT vs Hermitian FVU physical spectra
    # with K22 evaluated at the true total four-momentum P = (E, P), sqrt(s) = E*, and non-overlapping H_N (sig_min=2*Mpi^2)!
    channels_12 = [
        (2.5, [0, 0, 0], "G1g", 4.5, 5.760,  5.772,  250.0,   0.0,    0.0),
        (2.5, [0, 0, 1], "G1",  4.5, 5.882,  5.892,  250.0,   0.0,    0.0),
        (2.5, [0, 1, 1], "G",   4.5, 6.068,  6.074,  250.0,   0.0,    0.0),
        (2.5, [1, 1, 1], "G",   4.5, 6.046,  6.054,  250.0,   0.0,    0.0),
        (1.5, [0, 0, 0], "Hg",  5.5, 6.076,  6.082,  150.0,   0.0, 1200.0),
        (1.5, [0, 0, 1], "G2",  4.5, 5.7905, 5.7918, 150.0,   0.0, 1200.0),
        (1.5, [0, 1, 1], "G",   4.5, 5.5993, 5.602,  150.0, 400.0, 1200.0),
        (1.5, [1, 1, 1], "G",   4.5, 5.709,  5.713,  150.0, 400.0, 1200.0),
        (0.5, [0, 0, 0], "G1g", 4.5, 5.611,  5.618,  150.0, 400.0,    0.0),
        (0.5, [0, 0, 1], "G1",  4.5, 5.659,  5.663,  150.0, 400.0,    0.0),
        (0.5, [0, 1, 1], "G",   4.5, 5.762,  5.767,  150.0, 400.0,    0.0),
        (0.5, [1, 1, 1], "G",   4.5, 5.625,  5.628,  150.0, 400.0,    0.0),
    ]
    max_dE_all, max_ld_all = 0.0, 0.0
    print("  --- 2a. Physical Spectrum Equivalence (RFT vs Hermitian FVU) across ALL 12 Channels (Total-P K22) ---")
    for I_tot, dv, ir, L, lo, hi, K0v, gh, g3h in channels_12:
        rr, rf, ld = solve_pair(I_tot, dv, ir, L, lo, hi, K0v, gh, g3h)
        dE = abs(rr - rf)
        max_dE_all, max_ld_all = max(max_dE_all, dE), max(max_ld_all, ld)
        assert dE < 1e-10 and ld < 1e-10
        print(f"    I={I_tot:3.1f} {ir:3s}({sum(x*x for x in dv)}): E_RFT={rr:.8f}, E_FVU={rf:.8f}, |dE|={dE:.2e}, logdet={ld:.1e}")
    print(f"  [PASS] All 12 channels RFT<->FVU physical spectrum match: max|dE|={max_dE_all:.2e} M_pi, max|logdet|={max_ld_all:.2e}")

    # 2b. Exact Npi <-> Npipi Decoupling (g23=0 matches standalone Briceno QC2 or pure QC3!) & Hybridization (g23!=0)
    print("  --- 2b. Exact Npi <-> Npipi Decoupling (g_23=0) & Coupled Hybridization (g_23!=0) ---")

    def solve_briceno_qc2(I_tot, dv, ir, L, lo, hi):
        """Independent standalone two-body Luescher QC2 via Briceno (1401.3312) box_matrix_full."""
        ch3 = [(0.5, 0), (0.5, 1), (1.5, 1)]
        lg = little_group(dv)
        P_pr = np.zeros((8, 8), dtype=complex)
        for U, _, ps in lg:
            ch_v, d_ir = _irrep_char_dim(dv, ir, U, ps)
            P_pr += np.conj(ch_v) * group_rep_on_basis(U, ps, channels=ch3)
        P_pr *= d_ir / len(lg)
        evp, vcp = np.linalg.eigh(0.5 * (P_pr + P_pr.conj().T))
        Vb = vcp[:, evp > 0.5]
        qS, qP1, qP3 = K22_p[I_tot]
        def ev_br(E):
            B, q2 = box_matrix_full(E, dv, L, MN, Mpi, channels=ch3)
            Km = np.diag([qS(E ** 2, q2)] * 2 + [qP1(E ** 2, q2)] * 2 + [qP3(E ** 2, q2)] * 4)
            M = Vb.conj().T @ ((Km - B) / (8.0 * pi * E)) @ Vb
            return np.linalg.eigvalsh(0.5 * (M + M.conj().T))[::d_ir]
        ea, eb = ev_br(lo), ev_br(hi)
        kb = min([k for k in range(len(ea)) if ea[k] * eb[k] < 0], key=lambda k: abs(ea[k]) + abs(eb[k]))
        rb = brentq(lambda E: float(ev_br(E)[kb]), lo, hi, xtol=1e-12)
        assert abs(ev_br(rb)[kb]) < 1e-9
        return rb, ev_br

    # Negative regression check: confirm old buggy spectator-subtracted 2-body levels are NO LONGER solutions!
    for lbl_old, I_old, dv_old, ir_old, L_old, E_old in [
        ("I=1/2 G1(1)", 0.5, [0, 0, 1], "G1", 4.5, 5.674485),
        ("I=3/2 G(2)",  1.5, [0, 1, 1], "G",  4.5, 5.720382),
    ]:
        sd_o = build_rft_system(I_old, E_old, dv_old, L_old, MN, Mpi, phase_all, use_landau=True, use_wigner=True)
        K22_o, _ = build_K22_Npi_bar(sd_o["E_lab"], sd_o["P_vec"], MN, Mpi, K22_p[I_old])
        V2_o, _, _ = _get_rft_proj(sd_o, dv_old, ir_old)
        I_FK_o = np.eye(V2_o.shape[1], dtype=complex) + (V2_o.conj().T @ sd_o["F2"] @ V2_o) @ (V2_o.conj().T @ K22_o @ V2_o)
        min_sv_old = float(np.min(np.linalg.svd(I_FK_o, compute_uv=False)))
        assert min_sv_old > 0.2
        print(f"    [CHECK] Old buggy level {E_old:.6f} M_pi ({lbl_old}) rejected at total P: min_sv(I+F2*K22)={min_sv_old:.3f} != 0")

    # (I, d_vec, irrep, L, lo_dec, hi_dec, lo_cpl, hi_cpl, g_half, g_3half, kind)
    hyb_cases = [
        (0.5, [0, 0, 0], "G1g", 4.5, 5.617,  5.624,  5.611,  5.618,  400.0,    0.0, "QC3"),
        (0.5, [0, 0, 0], "G1g", 4.5, 5.754,  5.760,  5.766,  5.772,  400.0,    0.0, "QC2"),
        (0.5, [0, 0, 1], "G1",  4.5, 5.656,  5.663,  5.659,  5.663,  400.0,    0.0, "QC2"),
        (1.5, [0, 0, 0], "Hg",  5.5, 6.074,  6.077,  6.076,  6.082,    0.0, 1200.0, "QC3"),
        (1.5, [0, 0, 1], "G2",  4.5, 5.788,  5.796,  5.7905, 5.7918,   0.0, 1200.0, "QC2"),
        (1.5, [0, 1, 1], "G",   4.5, 5.5985, 5.6000, 5.5993, 5.602,  400.0, 1200.0, "QC2"),
    ]
    for I_tot, dv, ir, L, lo_d, hi_d, lo_c, hi_c, gh, g3h, kind in hyb_cases:
        r_dec, _, _ = solve_pair(I_tot, dv, ir, L, lo_d, hi_d, 150.0, 0.0, 0.0)
        r_cpl, _, _ = solve_pair(I_tot, dv, ir, L, lo_c, hi_c, 150.0, gh, g3h)
        if kind == "QC2":
            # Verify against BOTH K22_inv + F2 = 0 AND independent standalone Briceno (1401.3312) box_matrix_full!
            def ev_qc2_f2(E):
                sd = build_rft_system(I_tot, E, dv, L, MN, Mpi, phase_all, use_landau=True, use_wigner=True)
                _, K22_inv = build_K22_Npi_bar(sd["E_lab"], sd["P_vec"], MN, Mpi, K22_p[I_tot])
                V2, _, d_ir = _get_rft_proj(sd, dv, ir)
                M2 = V2.conj().T @ (K22_inv + sd["F2"]) @ V2
                return np.linalg.eigvalsh(0.5 * (M2 + M2.conj().T))[::d_ir]
            ea, eb = ev_qc2_f2(lo_d), ev_qc2_f2(hi_d)
            ks = min([k for k in range(len(ea)) if ea[k] * eb[k] < 0], key=lambda k: abs(ea[k]) + abs(eb[k]))
            r_ind = brentq(lambda E: float(ev_qc2_f2(E)[ks]), lo_d, hi_d, xtol=1e-12)
            r_bric, _ = solve_briceno_qc2(I_tot, dv, ir, L, lo_d, hi_d)
            bric_err = abs(r_dec - r_bric)
            assert bric_err < 1e-10
            sec_lbl = f"QC2 (2b Npi, Bric err={bric_err:.1e})"
        else:
            def ev_qc3(E):
                sd = build_rft_system(I_tot, E, dv, L, MN, Mpi, phase_all, use_landau=True, use_wigner=True)
                _, _, K33 = build_coupled_Kdf(sd, MN, Mpi, 150.0, 0.0, 0.0, K22_p[I_tot])
                _, V3, d_ir = _get_rft_proj(sd, dv, ir)
                Fs = V3.conj().T @ sd["F"] @ V3
                As = V3.conj().T @ (sd["Ki"] + sd["F"] + sd["G"]) @ V3
                F3s = 0.5 * ((Fs / 3.0 - Fs @ np.linalg.solve(As, Fs)) + (Fs / 3.0 - Fs @ np.linalg.solve(As, Fs)).conj().T)
                return _eq_eigs(np.linalg.inv(F3s) + V3.conj().T @ K33 @ V3, d_ir)
            ea, eb = ev_qc3(lo_d), ev_qc3(hi_d)
            ks = min([k for k in range(len(ea)) if ea[k] * eb[k] < 0], key=lambda k: abs(ea[k]) + abs(eb[k]))
            r_ind = brentq(lambda E: float(ev_qc3(E)[ks]), lo_d, hi_d, xtol=1e-12)
            sec_lbl = "QC3 (3b Npipi)"
        dec_err = abs(r_dec - r_ind)
        hyb_shift = r_cpl - r_dec
        assert dec_err < 1e-10 and abs(hyb_shift) > 5e-4
        print(f"    I={I_tot:3.1f} {ir:3s}({sum(x*x for x in dv)}): {sec_lbl}={r_ind:.6f}, decoupled={r_dec:.6f} (err={dec_err:.1e}) -> coupled={r_cpl:.6f} (shift={hyb_shift:+.5f} M_pi)")
    print(f"  Module 2 elapsed: {time.time() - t2:.2f} s")


# =============================================================================
# SHARED 2-BODY BOX MATRIX & RELATIVISTIC ISOBARS (UCHPT sigma + DISPERSIVE Delta)
# =============================================================================
BASIS_SP = [(0.5, 0), (1.5, 1)]
MN_PHYS, MPI_PHYS = 938.9, 138.04
F_NNPI_PHYS = sqrt(0.0778 * 4.0 * pi)
F_PI = 93.0
_X_SEC, _W_SEC = roots_legendre(48)


def box_matrix_full(E_cm, d_vec, L_box, m1, m2, channels=BASIS_SP):
    d_vec = np.asarray(d_vec, dtype=float)
    p_unit = 2.0 * pi / L_box
    P_vec = p_unit * d_vec
    E_lab = sqrt(E_cm ** 2 + float(np.dot(P_vec, P_vec)))
    gamma = E_lab / E_cm
    q2 = 0.25 * E_cm ** 2 - 0.5 * (m1 ** 2 + m2 ** 2) + (m1 ** 2 - m2 ** 2) ** 2 / (4.0 * E_cm ** 2)
    u2 = (L_box / (2.0 * pi)) ** 2 * q2
    s_vec = (1.0 + (m1 ** 2 - m2 ** 2) / E_cm ** 2) * d_vec
    Z = rgl_zeta_all(2 * max(L for _, L in channels), s_vec, gamma, u2)
    states = [(ci, J, J - k, L) for ci, (J, L) in enumerate(channels) for k in range(int(round(2 * J + 1)))]
    N = len(states)
    B = np.zeros((N, N), dtype=complex)
    for a, (_, Jp, mJp, Lp) in enumerate(states):
        for b, (_, J, mJ, L) in enumerate(states):
            val = 0.0j
            for mS in (+0.5, -0.5):
                mLp, mL = mJp - mS, mJ - mS
                if abs(mLp) > Lp + 1e-9 or abs(mL) > L + 1e-9:
                    continue
                cL = cg(Lp, mLp, 0.5, mS, Jp, mJp) * cg(L, mL, 0.5, mS, J, mJ)
                if abs(cL) < 1e-15:
                    continue
                w_el = 0.0j
                for l in range(abs(Lp - L), Lp + L + 1, 2):
                    m = int(round(mL - mLp))
                    if abs(m) > l:
                        continue
                    cc = cg(Lp, 0, l, 0, L, 0) * cg(Lp, mLp, l, m, L, mL)
                    if abs(cc) < 1e-15:
                        continue
                    w_el += (Z[(l, m)] / (pi ** 1.5 * gamma)) * (u2 ** ((Lp + L - l) // 2)) * sqrt((2 * Lp + 1) * (2 * l + 1) / (2 * L + 1)) * cc
                val += cL * (p_unit ** (Lp + L + 1)) * w_el
            B[a, b] = val
    return B, q2


def group_rep_on_basis(U, p_sign, channels=BASIS_SP):
    return block_diag(*[(1.0 if p_sign > 0 else (-1.0) ** (L + 1)) * wigner_D_from_su2(U, J) for J, L in channels])


def build_irrep_subspace(d_vec, irrep_name, channels=BASIS_SP):
    lg = little_group(d_vec)
    if d_vec == [0, 0, 0]:
        chi, d_ir = (lambda U, p: p * spin_J_char(U, 0.5), 2) if irrep_name == "G1u" else (lambda U, p: spin_J_char(U, 1.5), 4)
    elif d_vec == [0, 0, 1]:
        chi, d_ir = (lambda U, p: spin_J_char(U, 0.5), 2) if irrep_name == "G1" else (lambda U, p: spin_J_char(U, 1.5) - spin_J_char(U, 0.5), 2)
    elif d_vec == [0, 1, 1]:
        chi, d_ir = (lambda U, p: spin_J_char(U, 0.5), 2)
    elif d_vec == [1, 1, 1]:
        chi, d_ir = (lambda U, p: spin_J_char(U, 0.5), 2) if irrep_name == "G" else (lambda U, p: spin_J_char(U, 1.5) - spin_J_char(U, 0.5), 2)
    else:
        raise ValueError((d_vec, irrep_name))
    P_proj = sum(np.conj(chi(U, p)) * group_rep_on_basis(U, p, channels) for U, _, p in lg)
    fac = 1.0 if (d_vec == [1, 1, 1] and irrep_name in ("F1", "F2")) else float(d_ir)
    P_proj *= fac / len(lg)
    assert np.allclose(P_proj @ P_proj, P_proj, atol=1e-12)
    vals, vecs = np.linalg.eigh(P_proj)
    return vecs[:, vals > 0.5], d_ir


def G_pipi_vec(sigma_arr, Lam_pipi=1300.0, Mpi=MPI_PHYS):
    sig = np.asarray(sigma_arr, dtype=complex)
    t_max = Lam_pipi / sqrt(Lam_pipi ** 2 + Mpi ** 2)
    at_max = np.arctanh(t_max)
    out = np.empty_like(sig)
    for k, s in enumerate(sig):
        if abs(s) < 1e-10:
            out[k] = -(1.0 / (16.0 * pi ** 2)) * (at_max - t_max)
            continue
        z = 1.0 - 4.0 * Mpi ** 2 / s
        if abs(s.imag) < 1e-13 and s.real > 4.0 * Mpi ** 2:
            beta = sqrt(z.real)
            val = (1.0 / (16.0 * pi ** 2)) * (-at_max + 0.5 * beta * (np.log((t_max + beta) / (t_max - beta)) - 1j * pi))
        else:
            beta = np.sqrt(z)
            if beta.real < 0:
                beta = -beta
            val = (1.0 / (16.0 * pi ** 2)) * (-at_max + 0.5 * beta * np.log((beta + t_max) / (beta - t_max)))
            if s.imag < 0.0 and np.angle(s - 4.0 * Mpi ** 2) > -2.53:
                val = val - 1j * beta / (16.0 * pi)
        out[k] = val
    return out


def T_pipi_vec(sigma_arr, Lam_pipi=1300.0, Mpi=MPI_PHYS, fpi=F_PI):
    sig = np.asarray(sigma_arr, dtype=complex)
    V = -(2.0 * sig - Mpi ** 2) / (fpi ** 2)
    G = G_pipi_vec(sig, Lam_pipi=Lam_pipi, Mpi=Mpi)
    return V / (1.0 - V * G)


def make_delta_isobar(MN=MN_PHYS, Mpi=MPI_PHYS, pole_Re=1209.0, pole_Im=-50.0, sec_angle=0.40):
    u = 0.5 * (_X_SEC + 1.0); du = 0.5 * _W_SEC
    s0 = 320.0
    t = s0 * u / (1.0 - u); dt = s0 * du / ((1.0 - u) ** 2)
    ph = np.exp(-1j * sec_angle)
    q_s, dq_s = t * ph, dt * ph
    Eq_s, wq_s = np.sqrt(MN ** 2 + q_s ** 2), np.sqrt(Mpi ** 2 + q_s ** 2)
    base_w = ((q_s ** 2 * dq_s / (2 * pi) ** 3) * (2 * pi / 3.0) * (1.0 / Mpi ** 2) * (q_s ** 2)
              * ((Eq_s + MN) / MN) * ((Eq_s + wq_s) / (2 * Eq_s * wq_s)) * (2 * MN) / ((Eq_s + wq_s) ** 8))
    th_sq = (Eq_s + wq_s) ** 2

    def Sigma_unit(sig_arr):
        sig = np.atleast_1d(np.asarray(sig_arr, dtype=complex))
        return (sig ** 4) * np.sum(base_w[None, :] / (sig[:, None] - th_sq[None, :]), axis=1)

    def eqs(x):
        f_ND, m_b = x
        sp = np.array([(pole_Re + 1j * pole_Im) ** 2], dtype=complex)
        den = (sp[0] - m_b ** 2) / (2.0 * m_b) - (f_ND ** 2) * Sigma_unit(sp)[0]
        return [den.real, den.imag]

    sol = root(eqs, [2.8, 1390.0])
    f_ND, m_b = float(sol.x[0]), float(sol.x[1])

    def tau2_prime(sig_arr):
        sig = np.atleast_1d(np.asarray(sig_arr, dtype=complex))
        return 1.0 / ((sig - m_b ** 2) / (2.0 * m_b) - (f_ND ** 2) * Sigma_unit(sig))

    return f_ND, m_b, tau2_prime, Sigma_unit


# =============================================================================
# MODULE 3: REAL ETMC (arXiv:2307.12846, TABLE X) Delta(1232) COUPLED 2+3 ANALYSIS
# =============================================================================
# 18 (S_31, P_33)-accessible ratio-method levels from Table X (tab:energy_ratio) of
# Alexandrou et al. (ETMC), Phys. Rev. D 109, 034509 (2024), arXiv:2307.12846 (3 t_min ranges).
ETMC_TABLE_X = [
    ("G1u(0)", 1, [(0.4416, 0.0013), (0.4416, 0.0016), (0.4424, 0.0027)]),
    ("G1u(0)", 2, [(0.5180, 0.0012), (0.5169, 0.0015), (0.5158, 0.0042)]),
    ("Hg(0)",  1, [(0.4990, 0.0013), (0.4978, 0.0020), (0.4957, 0.0060)]),
    ("Hg(0)",  2, [(0.5292, 0.0012), (0.5304, 0.0024), (0.5302, 0.0074)]),
    ("G1(1)",  1, [(0.4431, 0.0012), (0.4432, 0.0017), (0.4434, 0.0041)]),
    ("G1(1)",  2, [(0.4873, 0.0012), (0.4854, 0.0016), (0.4856, 0.0031)]),
    ("G1(1)",  3, [(0.5098, 0.0013), (0.5091, 0.0023), (0.5100, 0.0046)]),
    ("G2(1)",  1, [(0.5022, 0.0013), (0.4993, 0.0019), (0.4920, 0.0076)]),
    ("G(2)",   1, [(0.4442, 0.0012), (0.4458, 0.0019), (0.4466, 0.0062)]),
    ("G(2)",   2, [(0.4904, 0.0012), (0.4885, 0.0013), (0.4894, 0.0029)]),
    ("G(2)",   3, [(0.4928, 0.0012), (0.4905, 0.0013), (0.4899, 0.0023)]),
    ("G(2)",   4, [(0.5040, 0.0012), (0.5052, 0.0015), (0.5007, 0.0044)]),
    ("G(3)",   1, [(0.4460, 0.0012), (0.4480, 0.0020), (0.4481, 0.0058)]),
    ("G(3)",   2, [(0.4941, 0.0013), (0.4923, 0.0020), (0.4867, 0.0076)]),
    ("G(3)",   3, [(0.4965, 0.0012), (0.4968, 0.0015), (0.4963, 0.0032)]),
    ("G(3)",   4, [(0.5113, 0.0013), (0.5131, 0.0022), (0.5069, 0.0074)]),
    ("F1(3)",  1, [(0.4905, 0.0012), (0.4892, 0.0020), (0.4886, 0.0052)]),
    ("F2(3)",  1, [(0.4902, 0.0012), (0.4890, 0.0021), (0.4878, 0.0052)]),
]


def run_module_3():
    t3 = time.time()
    print("\n" + "=" * 78)
    print("MODULE 3: Application A — Real ETMC (2307.12846 Table X) Delta(1232) Analysis")
    print("=" * 78)
    ainv = HC / 0.0801
    L_lat = 64.0
    L_MeV = L_lat / ainv
    MN_E, MPI_E = 944.0, 139.43
    aMN, aMpi = MN_E / ainv, MPI_E / ainv

    P_S31 = np.diag([1.0, 1.0, 0.0, 0.0, 0.0, 0.0])
    P_P33 = np.diag([0.0, 0.0, 1.0, 1.0, 1.0, 1.0])
    IR_SPECS = [("G1u(0)", [0, 0, 0], "G1u"), ("Hg(0)", [0, 0, 0], "Hg"),
                ("G1(1)", [0, 0, 1], "G1"), ("G2(1)", [0, 0, 1], "G2"),
                ("G(2)", [0, 1, 1], "G"), ("G(3)", [1, 1, 1], "G"),
                ("F1(3)", [1, 1, 1], "F1"), ("F2(3)", [1, 1, 1], "F2")]
    PROJ = {}
    for nm, dv, ir in IR_SPECS:
        Vb, d_ir = build_irrep_subspace(dv, ir)
        PROJ[nm] = (dv, Vb, d_ir, Vb.conj().T @ P_S31 @ Vb, Vb.conj().T @ P_P33 @ Vb)

    def ni_poles_lat(dv, E_min=0.4400, E_max=0.5525):
        d = np.array(dv, dtype=int); p_u = 2.0 * pi / L_lat; P2 = float(np.dot(d, d)) * p_u ** 2
        ps = set()
        for nx in range(-4, 5):
            for ny in range(-4, 5):
                for nz in range(-4, 5):
                    nN = np.array([nx, ny, nz]); npi = d - nN
                    El = sqrt(aMN ** 2 + np.dot(nN, nN) * p_u ** 2) + sqrt(aMpi ** 2 + np.dot(npi, npi) * p_u ** 2)
                    Ec = sqrt(max(0.0, El ** 2 - P2))
                    if E_min < Ec < E_max:
                        ps.add(round(Ec, 8))
        out = []
        for p in sorted(ps):
            if not out or abs(p - out[-1]) > 1e-6:
                out.append(p)
        return out

    SEG = {}
    for nm, (dv, Vb, d_ir, _, _) in PROJ.items():
        bounds = [0.4400] + ni_poles_lat(dv) + [0.5525]
        segs = []
        for a, b in zip(bounds[:-1], bounds[1:]):
            if b - a < 8e-5:
                continue
            u = np.linspace(0.0, 1.0, 16)
            Es = (a + 2e-5) + (b - a - 4e-5) * 0.5 * (1.0 - np.cos(pi * u))
            Barr = np.array([Vb.conj().T @ box_matrix_full(E, dv, L_lat, aMN, aMpi)[0] @ Vb for E in Es])
            segs.append((Es, Barr))
        SEG[nm] = segs

    # Corrected relativistic pi-Delta self-energy (ALL 4 bugs fixed!):
    #  (1) Exact 3D measure 4*pi*p^2 dp/(2*pi)^3 in IV matching (1/L^3) sum in FV (no 4*pi mismatch);
    #  (2) Cutoff Lam_piD = 1550 MeV (eliminates spurious negative-sigma pole of 1/tau2' at sigma ~ -5.3e6 MeV^2);
    #  (3) Exact FV replacement Sigma_FV = Sigma_UV + Sigma_H^FV (no double counting);
    #  (4) Exact (1/3) chiral prefactor in P33 K-matrix (not 4*pi/3) + exact subthreshold B_inf subtraction.
    f_ND_E, mb_E, tau2p_E, sig_unit_E = make_delta_isobar(MN=MN_E, Mpi=MPI_E, pole_Re=1209.0, pole_Im=-50.0, sec_angle=0.40)
    LAM_PID = 1550.0
    x48, w48 = leggauss(48)
    u48, du48 = 0.5 * (x48 + 1.0), 0.5 * w48

    def sigma_piD_IV(E_MeV, smc_angle=0.0):
        E = complex(E_MeV)
        ph = np.exp(-1j * smc_angle) if smc_angle > 0.0 else 1.0
        p, dp = LAM_PID * u48 * ph, LAM_PID * du48 * ph
        wp = np.sqrt(MPI_E ** 2 + p ** 2)
        sig = (E - wp) ** 2 - p ** 2
        v2 = (p ** 2 / MPI_E ** 2) * (800.0 ** 2 / (800.0 ** 2 + p ** 2)) ** 4
        meas = 4.0 * pi * (p ** 2) * dp / ((2.0 * pi) ** 3)
        return complex(np.sum(meas * v2 * tau2p_E(sig) / (2.0 * wp)))

    def sigma_piD_IV_split(E_MeV):
        p, dp = LAM_PID * u48, LAM_PID * du48
        wp = np.sqrt(MPI_E ** 2 + p ** 2)
        sig = (E_MeV - wp) ** 2 - p ** 2
        H_arr = np.array([smooth_H_pi(float(s.real), float(E_MeV), MN_E, MPI_E) for s in sig])
        v2 = (p ** 2 / MPI_E ** 2) * (800.0 ** 2 / (800.0 ** 2 + p ** 2)) ** 4
        meas = 4.0 * pi * (p ** 2) * dp / ((2.0 * pi) ** 3)
        t2 = tau2p_E(sig).real
        return float(np.sum(meas * (1.0 - H_arr) * v2 * t2 / (2.0 * wp))), float(np.sum(meas * H_arr * v2 * t2 / (2.0 * wp)))

    def sigma_piD_FV_H(E_MeV, dv, L_fm=None):
        L_m = (L_fm / HC) if L_fm is not None else L_MeV
        d = np.array(dv, dtype=float)
        pu = 2.0 * pi / L_m; Pv = d * pu
        El = sqrt(E_MeV ** 2 + float(np.dot(Pv, Pv)))
        nmax = max(3, int(np.ceil(500.0 / pu)) + 1)
        s_sum, n_act = 0.0, 0
        for nx in range(-nmax, nmax + 1):
            for ny in range(-nmax, nmax + 1):
                for nz in range(-nmax, nmax + 1):
                    kv = np.array([nx, ny, nz], dtype=float) * pu
                    wk = sqrt(MPI_E ** 2 + float(np.dot(kv, kv)))
                    Ep = El - wk
                    if Ep <= 0.0:
                        continue
                    Pp = Pv - kv
                    sig_M = Ep ** 2 - float(np.dot(Pp, Pp))
                    H = smooth_H_pi(sig_M, E_MeV, MN_E, MPI_E)
                    if H <= 1e-12:
                        continue
                    n_act += 1
                    pcm2 = max(0.0, ((E_MeV ** 2 + MPI_E ** 2 - sig_M) / (2.0 * E_MeV)) ** 2 - MPI_E ** 2)
                    if pcm2 < 1e-12:
                        continue
                    v2 = (pcm2 / MPI_E ** 2) * (800.0 ** 2 / (800.0 ** 2 + pcm2)) ** 4
                    E_sub = sqrt(sig_M); gam_p = Ep / E_sub
                    q2_M = 0.25 * sig_M - 0.5 * (MN_E ** 2 + MPI_E ** 2) + (MN_E ** 2 - MPI_E ** 2) ** 2 / (4.0 * sig_M)
                    u2_p = (L_m / (2.0 * pi)) ** 2 * q2_M
                    s_p = (1.0 + (MN_E ** 2 - MPI_E ** 2) / sig_M) * (Pp / pu)
                    Z00 = float(np.real(rgl_zeta_all(0, s_p, gam_p, u2_p)[(0, 0)]))
                    B_P33 = (pu ** 3) * u2_p * Z00 / (pi ** 1.5 * gam_p)
                    B_inf = ((-q2_M) ** 1.5) if q2_M < 0.0 else 0.0
                    E_N_st = (sig_M + MN_E ** 2 - MPI_E ** 2) / (2.0 * E_sub)
                    C_pr = (1.0 / (24.0 * pi * E_sub)) * (f_ND_E / MPI_E) ** 2 * (E_N_st + MN_E)
                    Sd = (f_ND_E ** 2) * sig_unit_E([sig_M])[0].real
                    tau_L = 1.0 / ((sig_M - mb_E ** 2) / (2.0 * mb_E) - Sd - C_pr * (B_P33 - B_inf))
                    s_sum += (1.0 / (L_m ** 3)) * (H / (2.0 * wk)) * v2 * tau_L
        return s_sum, n_act

    # 3a. Verify exact 3D measure & L -> inf convergence + rest-frame L=64 vanishing
    suv_1200, sh_iv_1200 = sigma_piD_IV_split(1200.0)
    f0_14, _ = sigma_piD_FV_H(1200.0, [0, 0, 0], L_fm=14.0)
    f1_14, _ = sigma_piD_FV_H(1200.0, [0, 0, 1], L_fm=14.0)
    f0_18, _ = sigma_piD_FV_H(1200.0, [0, 0, 0], L_fm=18.0)
    f1_18, _ = sigma_piD_FV_H(1200.0, [0, 0, 1], L_fm=18.0)
    assert abs(f0_18 - sh_iv_1200) / abs(sh_iv_1200) < 0.12 and abs(f1_18 - sh_iv_1200) / abs(sh_iv_1200) < 0.12
    rf_max = max(abs(sigma_piD_FV_H(E, [0, 0, 0])[0]) for E in [1150.0, 1220.0, 1280.0, 1350.0])
    mf1_1350, n1_1350 = sigma_piD_FV_H(1350.0, [0, 0, 1])
    mf3_1350, n3_1350 = sigma_piD_FV_H(1350.0, [1, 1, 1])
    assert rf_max < 1e-13 and abs(mf1_1350) > 0.5 and abs(mf3_1350) > 1.0
    print(f"  [PASS] Corrected 3D pi-Delta L->inf check (E*=1200 MeV): Sigma_H^IV={sh_iv_1200:.5f}")
    print(f"         L=14 fm: d=(0,0,0)->{f0_14:.5f}, d=(0,0,1)->{f1_14:.5f} | L=18 fm: d=(0,0,0)->{f0_18:.5f}, d=(0,0,1)->{f1_18:.5f}")
    print(f"  [PASS] ETMC L=64 kinematic check: rest-frame max|Sigma_H^FV(1090..1360)|={rf_max:.2e} (exact kinematic zero);")
    print(f"         moving frames at 1350 MeV: d=(0,0,1)->{mf1_1350:+.3f} (n={n1_1350}), d=(1,1,1)->{mf3_1350:+.3f} (n={n3_1350})")

    SIG_REF = sigma_piD_IV(1232.0).real
    SIG_CACHE = {nm: [np.array([sigma_piD_IV_split(E * ainv)[0] + sigma_piD_FV_H(E * ainv, PROJ[nm][0])[0] - SIG_REF for E in Es])
                      for Es, _ in segs] for nm, segs in SEG.items()}

    def C_pref_E(E_MeV):
        s = E_MeV ** 2
        E_N = (s + MN_E ** 2 - MPI_E ** 2) / (2.0 * E_MeV)
        return (1.0 / (24.0 * pi * E_MeV)) * (f_ND_E / MPI_E) ** 2 * (E_N + MN_E)

    FAC_PHYS_CACHE = {nm: [np.array([(1.0 / 3.0) / (C_pref_E(E * ainv) * (ainv ** 3)) for E in Es]) for Es, _ in segs]
                      for nm, segs in SEG.items()}

    # Exact Schur-reduced irrep eigenvalue evaluator (mathematically identical to np.linalg.eigvalsh to <1e-14):
    # mult=1 -> exact scalar trace; mult=2 (d_ir=2, PS+PP=I_4, PS*PP=0) -> exact closed-form Frobenius formula;
    # mult=3 (G(2), d_ir=2) -> exact 6x6 -> 3x3 Schur split onto +i eigenspace of a Dic_2 generator D with D^2=-I.
    SEG_FAST = {}
    SIG_FAC_2D = {}
    for nm, segs in SEG.items():
        dv_nm, Vb, d_ir, PS, PP = PROJ[nm]
        mult = Vb.shape[1] // d_ir
        nseg = len(segs)
        Es_2d = np.array([Es for Es, _ in segs])
        B_all = np.concatenate([B for _, B in segs], axis=0)
        SIG_FAC_2D[nm] = np.array([FAC_PHYS_CACHE[nm][s_i] * SIG_CACHE[nm][s_i] for s_i in range(nseg)])
        if mult == 1:
            ps_sc = float(np.trace(PS).real / d_ir)
            pp_sc = float(np.trace(PP).real / d_ir)
            b_sc = (np.einsum("nii->n", B_all).real / d_ir).reshape(nseg, 16)
            SEG_FAST[nm] = (1, d_ir, nseg, Es_2d, ps_sc, pp_sc, b_sc)
        elif mult == 2 and d_ir == 2 and np.allclose(PS + PP, np.eye(4), atol=1e-13) and np.allclose(PS @ PP, 0.0, atol=1e-13):
            tr_PS = float(np.trace(PS).real)
            tr_PP = float(np.trace(PP).real)
            tr_B = np.einsum("nii->n", B_all).real.reshape(nseg, 16)
            tr_B2 = np.sum(B_all.real ** 2 + B_all.imag ** 2, axis=(1, 2)).reshape(nseg, 16)
            tr_PSB = np.einsum("ij,nji->n", PS, B_all).real.reshape(nseg, 16)
            tr_PPB = np.einsum("ij,nji->n", PP, B_all).real.reshape(nseg, 16)
            SEG_FAST[nm] = (2, d_ir, nseg, Es_2d, tr_PS, tr_PP, tr_B, tr_B2, tr_PSB, tr_PPB)
        else:
            W_red = None
            for U_g, _, ps_g in little_group(dv_nm):
                D_g = Vb.conj().T @ group_rep_on_basis(U_g, ps_g) @ Vb
                if np.allclose(D_g @ D_g, -np.eye(Vb.shape[1]), atol=1e-12):
                    ev_g, vc_g = np.linalg.eigh(0.5 * ((-1j * D_g) + (-1j * D_g).conj().T))
                    W_red = vc_g[:, ev_g > 0.0]
                    break
            assert W_red is not None and W_red.shape == (Vb.shape[1], mult)
            PS_r = W_red.conj().T @ PS @ W_red
            PP_r = W_red.conj().T @ PP @ W_red
            B_r = np.einsum("ia,nij,jb->nab", W_red.conj(), B_all, W_red)
            SEG_FAST[nm] = (mult, d_ir, nseg, Es_2d, PS_r, PP_r, B_r)

    def get_obs(ir, n, ti):
        for r_ir, r_n, vals in ETMC_TABLE_X:
            if r_ir == ir and r_n == n:
                return vals[ti]
        raise KeyError((ir, n))

    def build_ds(kind, ti):
        ds12 = [("G1u(0)", *get_obs("G1u(0)", 1, ti), 0), ("G1(1)", *get_obs("G1(1)", 1, ti), 0),
                ("G1(1)", *get_obs("G1(1)", 2, ti), 1), ("G(2)", *get_obs("G(2)", 1, ti), 0),
                ("G(2)", *get_obs("G(2)", 2, ti), 1), ("G(2)", *get_obs("G(2)", 3, ti), 2),
                ("G(3)", *get_obs("G(3)", 1, ti), 0), ("G(3)", *get_obs("G(3)", 2, ti), 1),
                ("G(3)", *get_obs("G(3)", 3, ti), 2), ("F1(3)", *get_obs("F1(3)", 1, ti), 0),
                ("F2(3)", *get_obs("F2(3)", 1, ti), 0), ("Hg(0)", *get_obs("Hg(0)", 1, ti), 0)]
        if kind == "12_below3th": return ds12
        ds14 = ds12 + [("Hg(0)", *get_obs("Hg(0)", 2, ti), 1), ("G2(1)", *get_obs("G2(1)", 1, ti), 0)]
        if kind == "14_ETMC_main": return ds14
        return ds14 + [("G1u(0)", *get_obs("G1u(0)", 2, ti), 1), ("G1(1)", *get_obs("G1(1)", 3, ti), 2),
                       ("G(2)", *get_obs("G(2)", 4, ti), 3), ("G(3)", *get_obs("G(3)", 4, ti), 3)]

    def find_roots(ir, kfn2d):
        info = SEG_FAST[ir]
        mult, _, nseg, Es2 = info[0], info[1], info[2], info[3]
        KS, KP = kfn2d(ir, Es2)
        if mult == 1:
            ev = (KS * info[4] + KP * info[5] - info[6])[:, :, None]
        elif mult == 2:
            tr_PS, tr_PP, tr_B, tr_B2, tr_PSB, tr_PPB = info[4:]
            s_tr = 0.25 * (KS * tr_PS + KP * tr_PP - tr_B)
            trM2 = KS * KS * tr_PS + KP * KP * tr_PP + tr_B2 - 2.0 * KS * tr_PSB - 2.0 * KP * tr_PPB
            rad = 0.5 * np.sqrt(np.maximum(0.0, trM2 - 4.0 * s_tr * s_tr))
            ev = np.stack([s_tr - rad, s_tr + rad], axis=-1)
        else:
            PS_r, PP_r, B_r = info[4:]
            KS1, KP1 = KS.ravel(), KP.ravel()
            M_r = KS1[:, None, None] * PS_r[None] + KP1[:, None, None] * PP_r[None] - B_r
            ev = np.linalg.eigvalsh(M_r).reshape(nseg, 16, mult)
        y0, y1 = ev[:, :-1, :], ev[:, 1:, :]
        mask = (y0 * y1 <= 0.0) & (np.abs(y0 - y1) < 25.0 * np.maximum(np.maximum(np.abs(y0), np.abs(y1)), 1e-4))
        si, ii, ci = np.where(mask)
        if len(si) == 0:
            return []
        ya, yb = y0[si, ii, ci], y1[si, ii, ci]
        den = ya - yb
        f = np.where(den == 0.0, 0.5, ya / np.where(den == 0.0, 1.0, den))
        rts = np.sort(Es2[si, ii] + f * (Es2[si, ii + 1] - Es2[si, ii]))
        out = [float(rts[0])]
        for r in rts[1:]:
            if r - out[-1] > 5e-5:
                out.append(float(r))
        return out

    # Verify exact Schur-reduced find_roots matches full unreduced np.linalg.eigvalsh across all 8 irreps to <1e-13
    _aMR_chk, _aGR_chk, _aa0_chk = 1300.0 / ainv, 140.0 / ainv, -0.18 / aMpi
    _qR_chk = sqrt(0.25 * _aMR_chk ** 2 - 0.5 * (aMN ** 2 + aMpi ** 2) + (aMN ** 2 - aMpi ** 2) ** 2 / (4.0 * _aMR_chk ** 2))
    _kchk2d = lambda ir, Es: (np.full_like(Es, 1.0 / _aa0_chk), (_qR_chk ** 3) * Es * (_aMR_chk ** 2 - Es ** 2) / (_aGR_chk * _aMR_chk ** 2) + 4.0 * SIG_FAC_2D[ir])
    _max_schur_rt_diff = 0.0
    for nm in PROJ:
        r_fast = find_roots(nm, _kchk2d)
        _, Vb_c, d_c, PS_c, PP_c = PROJ[nm]
        m_c = Vb_c.shape[1] // d_c
        r_ref = []
        for s_i, (Es_c, Barr_c) in enumerate(SEG[nm]):
            KS_c = np.full_like(Es_c, 1.0 / _aa0_chk)
            KP_c = (_qR_chk ** 3) * Es_c * (_aMR_chk ** 2 - Es_c ** 2) / (_aGR_chk * _aMR_chk ** 2) + 4.0 * SIG_FAC_2D[nm][s_i]
            ev_c = np.linalg.eigvalsh(KS_c[:, None, None] * PS_c[None] + KP_c[:, None, None] * PP_c[None] - Barr_c)[:, ::d_c]
            for c_i in range(m_c):
                yc = ev_c[:, c_i]
                for ii in np.where((yc[:-1] * yc[1:] <= 0.0) & (np.abs(yc[:-1] - yc[1:]) < 25.0 * np.maximum(np.maximum(np.abs(yc[:-1]), np.abs(yc[1:])), 1e-4)))[0]:
                    fc = 0.5 if yc[ii] == yc[ii + 1] else yc[ii] / (yc[ii] - yc[ii + 1])
                    r_ref.append(float(Es_c[ii] + fc * (Es_c[ii + 1] - Es_c[ii])))
        r_ref.sort()
        r_ref_u = []
        for r in r_ref:
            if not r_ref_u or abs(r - r_ref_u[-1]) > 5e-5:
                r_ref_u.append(r)
        assert len(r_fast) == len(r_ref_u)
        _max_schur_rt_diff = max(_max_schur_rt_diff, max(abs(a - b) for a, b in zip(r_fast, r_ref_u)))
    assert _max_schur_rt_diff < 1e-13
    print(f"  [PASS] Exact Schur-reduced irrep root finder vs full eigvalsh (all 8 irreps): max |dE|={_max_schur_rt_diff:.2e}")

    def extract_pole(mname, params, f_DD_fixed=None):
        def den_s2(E_M):
            s = E_M ** 2
            q2 = 0.25 * s - 0.5 * (MN_E ** 2 + MPI_E ** 2) + (MN_E ** 2 - MPI_E ** 2) ** 2 / (4.0 * s)
            q = np.sqrt(q2)
            if q.real < 0: q = -q
            if mname == "M1_BW":
                MR, GR = params[0], params[1]; sR = MR ** 2
                qR = sqrt(0.25 * sR - 0.5 * (MN_E ** 2 + MPI_E ** 2) + (MN_E ** 2 - MPI_E ** 2) ** 2 / (4.0 * sR))
                K = (qR ** 3) * E_M * (sR - s) / (GR * sR)
            elif mname == "M2_ERE2":
                K = params[0] * (MPI_E ** 3) + params[1] * MPI_E * q2
            else:
                MR, GR = params[0], params[1]
                f_DD = f_DD_fixed if f_DD_fixed is not None else params[2]
                sR = MR ** 2
                qR = sqrt(0.25 * sR - 0.5 * (MN_E ** 2 + MPI_E ** 2) + (MN_E ** 2 - MPI_E ** 2) ** 2 / (4.0 * sR))
                K0 = (qR ** 3) * E_M * (sR - s) / (GR * sR)
                Sig3 = sigma_piD_IV(E_M, smc_angle=0.15) - SIG_REF
                K = K0 + ((1.0 / 3.0) * (f_DD ** 2) / C_pref_E(E_M)) * Sig3
            return K - 1j * (q ** 3), q
        sol = root(lambda xy: [den_s2(xy[0] + 1j * xy[1])[0].real, den_s2(xy[0] + 1j * xy[1])[0].imag], [1265.0, -50.0])
        Ep = sol.x[0] + 1j * sol.x[1]
        h = 1e-3
        dp = (den_s2(Ep + h)[0] - den_s2(Ep - h)[0]) / (2.0 * h)
        r_c = -(den_s2(Ep)[1] ** 3) / dp
        return Ep, abs(r_c), float(np.degrees(np.angle(r_c)))

    Ep_pdg, r_pdg, th_pdg = extract_pole("M1_BW", [1232.0, 117.0])
    assert abs(Ep_pdg.real - 1208.07) < 0.2 and abs(Ep_pdg.imag + 40.78) < 0.2
    print(f"  [PASS] PDG Delta(1232) BW sanity check: {Ep_pdg.real:.1f}{Ep_pdg.imag:+.1f}i MeV, |r|={r_pdg:.1f} MeV, th={th_pdg:+.1f} deg")

    def fit_etmc(ds, mname, f_DD_fixed=None, x0_ovr=None):
        irs = sorted(set(x[0] for x in ds))
        def make_kfn(p):
            if mname == "M1_BW":
                MR, GR, a0 = p; aMR, aGR, aa0 = MR / ainv, GR / ainv, a0 / aMpi; sR = aMR ** 2
                qR = sqrt(0.25 * sR - 0.5 * (aMN ** 2 + aMpi ** 2) + (aMN ** 2 - aMpi ** 2) ** 2 / (4.0 * sR))
                return lambda ir, Es: (np.full_like(Es, 1.0 / aa0), (qR ** 3) * Es * (sR - Es ** 2) / (aGR * sR))
            if mname == "M2_ERE2":
                c0, c1, a0 = p; aa0 = a0 / aMpi
                def fn(ir, Es):
                    s = Es ** 2; q2 = 0.25 * s - 0.5 * (aMN ** 2 + aMpi ** 2) + (aMN ** 2 - aMpi ** 2) ** 2 / (4.0 * s)
                    return np.full_like(Es, 1.0 / aa0), c0 * (aMpi ** 3) + c1 * aMpi * q2
                return fn
            if mname == "M3_Coupled23":
                if f_DD_fixed is not None: MR, GR, a0 = p; f_DD = f_DD_fixed
                else: MR, GR, f_DD, a0 = p
                aMR, aGR, aa0 = MR / ainv, GR / ainv, a0 / aMpi; sR = aMR ** 2
                qR = sqrt(0.25 * sR - 0.5 * (aMN ** 2 + aMpi ** 2) + (aMN ** 2 - aMpi ** 2) ** 2 / (4.0 * sR))
                return lambda ir, Es: (np.full_like(Es, 1.0 / aa0),
                                       (qR ** 3) * Es * (sR - Es ** 2) / (aGR * sR) + (f_DD ** 2) * SIG_FAC_2D[ir])
            MR, GR, f_DD, a0, r0 = p
            aMR, aGR, aa0, ar0 = MR / ainv, GR / ainv, a0 / aMpi, r0 / aMpi; sR = aMR ** 2
            qR = sqrt(0.25 * sR - 0.5 * (aMN ** 2 + aMpi ** 2) + (aMN ** 2 - aMpi ** 2) ** 2 / (4.0 * sR))
            def fn4(ir, Es):
                s = Es ** 2; q2 = 0.25 * s - 0.5 * (aMN ** 2 + aMpi ** 2) + (aMN ** 2 - aMpi ** 2) ** 2 / (4.0 * s)
                return 1.0 / aa0 + 0.5 * ar0 * q2, (qR ** 3) * Es * (sR - Es ** 2) / (aGR * sR) + (f_DD ** 2) * SIG_FAC_2D[ir]
            return fn4

        def c2_fn(p):
            if mname == "M1_BW" or (mname == "M3_Coupled23" and f_DD_fixed is not None):
                if not (1140 < p[0] < 1500 and 15 < p[1] < 2000 and -0.6 < p[2] < -0.01): return 1e9
            elif mname == "M2_ERE2":
                if not (0.1 < p[0] < 40.0 and -20.0 < p[1] < -0.1 and -0.6 < p[2] < -0.01): return 1e9
            elif mname == "M3_Coupled23":
                if not (1140 < p[0] < 1500 and 15 < p[1] < 2000 and 0.0 <= p[2] < 20.0 and -0.6 < p[3] < -0.01): return 1e9
            else:
                if not (1140 < p[0] < 1500 and 15 < p[1] < 2000 and 0.0 <= p[2] < 20.0 and -0.6 < p[3] < -0.01 and -10.0 < p[4] < 10.0): return 1e9
            kfn = make_kfn(p)
            pred = {ir: find_roots(ir, kfn) for ir in irs}
            c2 = 0.0
            for ir, oE, oerr, idx in ds:
                if idx >= len(pred[ir]): return 1e8
                c2 += ((oE - pred[ir][idx]) / oerr) ** 2
            return c2

        x0 = x0_ovr if x0_ovr is not None else (
            [1285.0, 125.0, -0.18] if (mname == "M1_BW" or f_DD_fixed is not None) else
            [12.0, -3.5, -0.18] if mname == "M2_ERE2" else
            [1285.0, 125.0, 1.0, -0.18] if mname == "M3_Coupled23" else
            [1285.0, 125.0, 1.0, -0.18, 0.0])
        res = minimize(c2_fn, x0, method="Nelder-Mead", options={"xatol": 1e-3, "fatol": 1e-4, "maxiter": 600 if x0_ovr is not None else 2500})
        Ep, rm, rd = extract_pole(mname, res.x, f_DD_fixed=f_DD_fixed)
        return res.x, float(res.fun), len(ds) - len(x0), Ep, rm, rd

    # 3b. Fits across 12, 14, and 18 (S31, P33)-accessible ETMC Table X levels + 40-bootstrap UQ
    print("  --- Real ETMC (2307.12846 Table X) Fits: 12 (<Npipi), 14 (ETMC main), 18 (<Npipipi=1362 MeV) ---")
    summary_14_t2, summary_18_t2, tmin_poles_14, tmin_poles_18 = [], [], [], []
    for ds_nm in ["12_below3th", "14_ETMC_main", "18_below4th"]:
        for ti in [0, 1, 2]:
            ds = build_ds(ds_nm, ti)
            m_list = ["M1_BW", "M2_ERE2", "M3_Coupled23", "M4_Coupled23_r0"] if (ti == 1 and ds_nm != "12_below3th") else ["M1_BW"]
            for mn in m_list:
                px, c2, dof, Ep, rm, rd = fit_etmc(ds, mn)
                aic = c2 + 2.0 * len(px)
                if ti == 1 or mn == "M1_BW":
                    print(f"    {ds_nm:12s} | tmin={ti+1} | {mn:15s} | chi2/dof={c2:5.2f}/{dof:2d} ({c2/dof:.2f}) | pole={Ep.real:6.1f}{Ep.imag:+6.1f}i | |r|={rm:4.1f} ({rd:+5.1f} deg)")
                if ds_nm == "14_ETMC_main" and ti == 1: summary_14_t2.append((mn, len(px), c2, aic, Ep, rm, rd, px))
                if ds_nm == "18_below4th" and ti == 1:  summary_18_t2.append((mn, len(px), c2, aic, Ep, rm, rd, px))
                if mn == "M1_BW" and ds_nm == "14_ETMC_main": tmin_poles_14.append(Ep)
                if mn == "M1_BW" and ds_nm == "18_below4th":  tmin_poles_18.append(Ep)

    rng_e = np.random.default_rng(230712846)
    for label, ds_nm, summ, tmin_ps in [("14-level (ETMC main)", "14_ETMC_main", summary_14_t2, tmin_poles_14),
                                        ("18-level (<Npipipi)", "18_below4th", summary_18_t2, tmin_poles_18)]:
        ds0 = build_ds(ds_nm, ti=1)
        x_best = summ[0][7]
        b_poles, b_rm, b_rd = [], [], []
        for _ in range(40):
            ds_b = [(ir, oE + rng_e.normal(0.0, oerr), oerr, idx) for ir, oE, oerr, idx in ds0]
            _, _, _, Epb, rmb, rdb = fit_etmc(ds_b, "M1_BW", x0_ovr=list(x_best))
            b_poles.append(Epb); b_rm.append(rmb); b_rd.append(rdb)
        b_poles = np.array(b_poles)
        aics = np.array([x[3] for x in summ])
        ws = np.exp(-0.5 * (aics - aics.min())); ws /= ws.sum()
        Ep_avg = sum(w * x[4] for w, x in zip(ws, summ))
        rm_avg = sum(w * x[5] for w, x in zip(ws, summ))
        rd_avg = sum(w * x[6] for w, x in zip(ws, summ))
        mod_re = sqrt(sum(w * (x[4].real - Ep_avg.real) ** 2 for w, x in zip(ws, summ)))
        mod_im = sqrt(sum(w * (x[4].imag - Ep_avg.imag) ** 2 for w, x in zip(ws, summ)))
        mod_rm = sqrt(sum(w * (x[5] - rm_avg) ** 2 for w, x in zip(ws, summ)))
        mod_rd = sqrt(sum(w * (x[6] - rd_avg) ** 2 for w, x in zip(ws, summ)))
        tmin_re = 0.5 * (max(p.real for p in tmin_ps) - min(p.real for p in tmin_ps))
        tmin_im = 0.5 * (max(p.imag for p in tmin_ps) - min(p.imag for p in tmin_ps))
        print(f"  [UQ] ETMC {label} (tmin=2, N_boot=40, AIC weights={np.round(ws,3)}):")
        print(f"       Re(sqrt(s_Delta)) = {Ep_avg.real:6.1f} +- {np.std(b_poles.real):4.1f}_stat +- {mod_re:3.1f}_mod +- {tmin_re:4.1f}_tmin MeV")
        print(f"       Im(sqrt(s_Delta)) = {Ep_avg.imag:6.1f} +- {np.std(b_poles.imag):4.1f}_stat +- {mod_im:3.1f}_mod +- {tmin_im:4.1f}_tmin MeV")
        print(f"       |r_Npi|           = {rm_avg:6.1f} +- {np.std(b_rm):4.1f}_stat +- {mod_rm:3.1f}_mod MeV,  theta = {rd_avg:+.1f} +- {np.std(b_rd):.1f}_stat +- {mod_rd:.1f}_mod deg")

    # 3c. Corrected Unconstrained Profile Scan over f_{Delta Delta pi} (demonstrates flatness -> NO 95% CL bound!)
    print("  --- Corrected Unconstrained Profile Likelihood over f_{Delta Delta pi} (18-level, tmin=2) ---")
    ds18 = build_ds("18_below4th", ti=1)
    E_c = 1350.0; s_c = E_c ** 2
    q_c = sqrt(0.25 * s_c - 0.5 * (MN_E ** 2 + MPI_E ** 2) + (MN_E ** 2 - MPI_E ** 2) ** 2 / (4.0 * s_c))
    Cp_c = C_pref_E(E_c); Sig_1350 = sigma_piD_IV(E_c) - SIG_REF
    c2_0, dc2_12 = None, None
    for f_DD in [0.0, 1.0, 2.0, 4.0, 6.0, 8.0, 10.0, 12.0, 16.0]:
        px, c2, _, Ep, _, _ = fit_etmc(ds18, "M3_Coupled23", f_DD_fixed=f_DD)
        if c2_0 is None: c2_0 = c2
        if f_DD == 12.0: dc2_12 = c2 - c2_0
        MR, GR = px[0], px[1]; sR = MR ** 2
        qR = sqrt(0.25 * sR - 0.5 * (MN_E ** 2 + MPI_E ** 2) + (MN_E ** 2 - MPI_E ** 2) ** 2 / (4.0 * sR))
        K_1350 = (qR ** 3) * E_c * (sR - s_c) / (GR * sR) + ((1.0 / 3.0) * (f_DD ** 2) / Cp_c) * Sig_1350
        T_pw = (q_c ** 3) / (K_1350 - 1j * (q_c ** 3))
        inela = 1.0 - abs(1.0 + 2j * T_pw)
        assert inela >= -1e-12
        print(f"    f_DDpi={f_DD:4.1f}: MR={MR:6.1f}, GR={GR:6.1f} | chi2={c2:5.2f} (dchi2={c2-c2_0:+5.2f}) | pole={Ep.real:6.1f}{Ep.imag:+5.1f}i MeV | 1-eta(1350)={inela*100:.3f}%")
    assert dc2_12 < 1.0  # Flat profile confirms single-volume Delta+Npi cannot bound f_DeltaDeltapi at 95% CL!
    print(f"  [PASS] Flat corrected profile (dchi2(12)={dc2_12:+.2f} << 3.84): single-volume Delta+Npi yields NO 95% CL bound on f_DDpi.")
    print(f"  Module 3 elapsed: {time.time() - t3:.2f} s")


# =============================================================================
# SHARED REST-FRAME J^P=1/2^+ DIRAC / RARITA-SCHWINGER ROPER IVU + FVU ENGINE
# (Implements Wu-Doring-Mai arXiv:2611.17139 with verified fixes to Eq. (46) & App. C/D)
# =============================================================================
_XA24, _WA24 = roots_legendre(24)
_CT24, _ST24 = _XA24, np.sqrt(1.0 - _XA24 ** 2)
_CH24, _SH24 = np.sqrt(0.5 * (1.0 + _XA24)), np.sqrt(0.5 * (1.0 - _XA24))
U_JLS = {1: np.array([-sqrt(0.5), +sqrt(0.5)]), 2: np.array([-sqrt(0.5), -sqrt(0.5)]), 3: np.array([+sqrt(0.5), +sqrt(0.5)])}
LAM_END = 1550.0
MR_BASE = 2000.0  # arXiv:2611.17139 Table 2 Fits 5-7

# Official GWU/INS SAID WI08 P_11 Single-Energy Solution (SES) data (26 points, 1095.8 <= W <= 1513.2 MeV):
# Source: R. L. Workman et al., Phys. Rev. C 86, 035202 (2012), arXiv:1204.2277; https://gwdac.phys.gwu.edu
# Columns: (T_lab [MeV], W [MeV], Re(T_P11), err_Re, Im(T_P11), err_Im) with rounding zeros floored at 0.002.
SAID_WI08_P11_SES = [
    (20.0,  1095.76, -0.003, 0.002, 0.000, 0.002),
    (30.0,  1104.30, -0.009, 0.002, 0.000, 0.002),
    (47.0,  1118.66, -0.017, 0.002, 0.000, 0.002),
    (66.0,  1134.49, -0.017, 0.002, 0.000, 0.002),
    (90.0,  1154.19, -0.012, 0.002, 0.000, 0.002),
    (112.0, 1171.95, -0.016, 0.003, 0.000, 0.003),
    (124.0, 1181.52, -0.015, 0.004, 0.000, 0.003),
    (142.0, 1195.74, -0.006, 0.002, 0.000, 0.002),
    (170.0, 1217.53, +0.017, 0.002, 0.000, 0.002),
    (193.0, 1235.14, +0.049, 0.003, 0.003, 0.003),
    (217.0, 1253.25, +0.069, 0.002, 0.007, 0.003),
    (238.0, 1268.88, +0.115, 0.003, 0.017, 0.003),
    (266.0, 1289.44, +0.162, 0.004, 0.042, 0.003),
    (292.0, 1308.23, +0.220, 0.003, 0.068, 0.003),
    (309.0, 1320.38, +0.270, 0.007, 0.121, 0.006),
    (334.0, 1338.03, +0.316, 0.013, 0.210, 0.013),
    (352.0, 1350.61, +0.338, 0.006, 0.251, 0.006),
    (390.0, 1376.77, +0.333, 0.005, 0.413, 0.006),
    (425.0, 1400.44, +0.262, 0.006, 0.530, 0.006),
    (465.0, 1427.00, +0.188, 0.006, 0.586, 0.006),
    (500.0, 1449.85, +0.141, 0.009, 0.596, 0.010),
    (520.0, 1462.74, +0.069, 0.023, 0.615, 0.020),
    (535.0, 1472.34, +0.050, 0.015, 0.609, 0.012),
    (560.0, 1488.20, -0.002, 0.012, 0.619, 0.010),
    (580.0, 1500.76, +0.039, 0.015, 0.597, 0.012),
    (600.0, 1513.22, -0.044, 0.020, 0.596, 0.015),
]


def _dirac_u(p_arr, ct_arr, st_arr, m):
    p = np.asarray(p_arr, dtype=complex)[:, None]
    m_b = np.broadcast_to(np.asarray(m, dtype=complex), p_arr.shape)[:, None]
    Ep = np.sqrt(m_b ** 2 + p ** 2)
    fac = np.sqrt((Ep + m_b) / (2.0 * m_b)); low = p / (Ep + m_b)
    c2 = np.sqrt(np.maximum(0.0, 0.5 * (1.0 + ct_arr)))[None, :]
    s2 = np.sqrt(np.maximum(0.0, 0.5 * (1.0 - ct_arr)))[None, :]
    out = np.zeros((len(p_arr), len(ct_arr), 2, 4), dtype=complex)
    out[:, :, 0, 0] = fac * c2; out[:, :, 0, 1] = fac * s2; out[:, :, 0, 2] = fac * low * c2; out[:, :, 0, 3] = fac * low * s2
    out[:, :, 1, 0] = -fac * s2; out[:, :, 1, 1] = fac * c2; out[:, :, 1, 2] = fac * low * s2; out[:, :, 1, 3] = -fac * low * c2
    return out


def _dirac_ubar(u_grid):
    out = u_grid.copy(); out[..., 2:4] *= -1.0; return out


def _rs_u(p_arr, ct_arr, st_arr, m_arr):
    p = np.asarray(p_arr, dtype=complex)[:, None]; m = np.asarray(m_arr, dtype=complex)[:, None]
    Ep = np.sqrt(m ** 2 + p ** 2); u12 = _dirac_u(p_arr, ct_arr, st_arr, m_arr)
    Np, Nth = len(p_arr), len(ct_arr); ct, st = ct_arr[None, :], st_arr[None, :]
    ep = np.zeros((Np, Nth, 4), dtype=complex); ep[:, :, 1] = -ct / sqrt(2.0); ep[:, :, 2] = -1j / sqrt(2.0); ep[:, :, 3] = st / sqrt(2.0)
    em = np.zeros((Np, Nth, 4), dtype=complex); em[:, :, 1] = ct / sqrt(2.0); em[:, :, 2] = -1j / sqrt(2.0); em[:, :, 3] = -st / sqrt(2.0)
    e0 = np.zeros((Np, Nth, 4), dtype=complex); e0[:, :, 0] = p / m; e0[:, :, 1] = Ep * st / m; e0[:, :, 3] = Ep * ct / m
    c13, c23 = sqrt(1.0 / 3.0), sqrt(2.0 / 3.0)
    u_in = np.zeros((Np, Nth, 2, 4, 4), dtype=complex)
    u_in[:, :, 0] = c13 * ep[:, :, :, None] * u12[:, :, 1, None, :] + c23 * e0[:, :, :, None] * u12[:, :, 0, None, :]
    u_in[:, :, 1] = c23 * e0[:, :, :, None] * u12[:, :, 1, None, :] + c13 * em[:, :, :, None] * u12[:, :, 0, None, :]
    u12b = _dirac_ubar(u12); epo = ep.copy(); epo[:, :, 2] *= -1.0; emo = em.copy(); emo[:, :, 2] *= -1.0
    u_out = np.zeros((Np, Nth, 2, 4, 4), dtype=complex)
    u_out[:, :, 0] = c13 * epo[:, :, :, None] * u12b[:, :, 1, None, :] + c23 * e0[:, :, :, None] * u12b[:, :, 0, None, :]
    u_out[:, :, 1] = c23 * e0[:, :, :, None] * u12b[:, :, 1, None, :] + c13 * emo[:, :, :, None] * u12b[:, :, 0, None, :]
    return u_in, u_out


def _g5_sl_r(w, px, pz, u):
    u0, u1, u2, u3 = u[..., 0], u[..., 1], u[..., 2], u[..., 3]
    return np.stack([-w * u2 + pz * u0 + px * u1, -w * u3 + px * u0 - pz * u1, w * u0 - pz * u2 - px * u3, w * u1 - px * u2 + pz * u3], axis=-1)


def _l_g5_sl(ub, w, px, pz):
    b0, b1, b2, b3 = ub[..., 0], ub[..., 1], ub[..., 2], ub[..., 3]
    return np.stack([b0 * pz + b1 * px + b2 * w, b0 * px - b1 * pz + b3 * w, -b0 * w - b2 * pz - b3 * px, -b1 * w - b2 * px + b3 * pz], axis=-1)


def _contract_Su(L_v, c0, cx, cz, cm, R_v):
    r0, r1, r2, r3 = R_v[..., 0], R_v[..., 1], R_v[..., 2], R_v[..., 3]
    c0e, cxe, cze, cme = c0[..., None], cx[..., None], cz[..., None], cm[..., None]
    Mr = np.stack([(c0e + cme) * r0 + cze * r2 + cxe * r3, (c0e + cme) * r1 + cxe * r2 - cze * r3,
                   (cme - c0e) * r2 - cze * r0 - cxe * r1, (cme - c0e) * r3 - cxe * r0 + cze * r1], axis=-1)
    return np.einsum("...jd,...id->...ij", L_v, Mr)


def build_B_blocks(E_val, q1, q2, q3, MN, Mpi, f_NN, f_ND):
    E = complex(E_val)
    q1, q2, q3 = np.asarray(q1, dtype=complex), np.asarray(q2, dtype=complex), np.asarray(q3, dtype=complex)
    E1_N, w1_pi = np.sqrt(MN ** 2 + q1 ** 2), np.sqrt(Mpi ** 2 + q1 ** 2)
    w2_pi = np.sqrt(Mpi ** 2 + q2 ** 2); mD2 = np.full_like(q2, 1232.0); ED2 = np.sqrt(1232.0 ** 2 + q2 ** 2)
    E3_N, Esig3 = np.sqrt(MN ** 2 + q3 ** 2), np.sqrt(500.0 ** 2 + q3 ** 2)
    ct0, st0 = np.array([1.0]), np.array([0.0])
    u1_in = _dirac_u(q1, ct0, st0, MN)[:, 0]
    u2_in = _rs_u(q2, ct0, st0, mD2)[0][:, 0]
    u1_out = _dirac_ubar(_dirac_u(q1, _CT24, _ST24, MN))
    u2_out = _rs_u(q2, _CT24, _ST24, mD2)[1]
    u3_out = _dirac_ubar(_dirac_u(q3, _CT24, _ST24, MN))
    dmat = np.zeros((24, 2, 2), dtype=complex)
    dmat[:, 0, 0] = _CH24; dmat[:, 1, 1] = _CH24; dmat[:, 0, 1] = -_SH24; dmat[:, 1, 0] = _SH24
    jw = lambda co, ci: (2.0 * pi * _WA24)[:, None, None] * dmat * U_JLS[ci][None, :, None] * U_JLS[co][None, None, :]

    def Su(po, wo, Ebo, pi_, wi, Ebi):
        po, pi_ = po[:, None, None], pi_[None, :, None]
        ct, st = _CT24[None, None, :], _ST24[None, None, :]
        wo, wi, Ebo, Ebi = wo[:, None, None], wi[None, :, None], Ebo[:, None, None], Ebi[None, :, None]
        Equ = np.sqrt(MN ** 2 + po ** 2 + pi_ ** 2 + 2.0 * po * pi_ * ct)
        inv_f = 1.0 / (2.0 * Equ * (E - Equ - wi - wo + 1e-12j))
        inv_b = 1.0 / (2.0 * Equ * (E - Equ - Ebi - Ebo))
        return (inv_f - inv_b) * Equ, -(inv_f + inv_b) * po * st, -(inv_f + inv_b) * (pi_ + po * ct), (inv_f + inv_b) * MN

    c0, cx, cz, cm = Su(q1, w1_pi, E1_N, q1, w1_pi, E1_N)
    L11 = _l_g5_sl(u1_out[:, None], w1_pi[None, :, None, None], 0.0, -q1[None, :, None, None])
    R11 = _g5_sl_r(w1_pi[:, None, None, None], -q1[:, None, None, None] * _ST24[None, None, :, None], -q1[:, None, None, None] * _CT24[None, None, :, None], u1_in[None, :, None])
    B11 = -(f_NN / Mpi) ** 2 * np.einsum("tij,abtij->ab", jw(1, 1), _contract_Su(L11, c0, cx, cz, cm, R11))

    c0, cx, cz, cm = Su(q2, w2_pi, ED2, q2, w2_pi, ED2)
    L22 = w2_pi[None, :, None, None, None] * u2_out[:, None, :, :, 0, :] + q2[None, :, None, None, None] * u2_out[:, None, :, :, 3, :]
    R22 = (w2_pi[:, None, None, None, None] * u2_in[None, :, None, :, 0, :]
           + (q2[:, None, None, None, None] * _ST24[None, None, :, None, None]) * u2_in[None, :, None, :, 1, :]
           + (q2[:, None, None, None, None] * _CT24[None, None, :, None, None]) * u2_in[None, :, None, :, 3, :])
    B22 = (1.0 / 3.0) * (f_ND / Mpi) ** 2 * np.einsum("tij,abtij->ab", jw(2, 2), _contract_Su(L22, c0, cx, cz, cm, R22))

    c0, cx, cz, cm = Su(q2, w2_pi, ED2, q1, w1_pi, E1_N)
    L21 = w1_pi[None, :, None, None, None] * u2_out[:, None, :, :, 0, :] + q1[None, :, None, None, None] * u2_out[:, None, :, :, 3, :]
    R21 = _g5_sl_r(w2_pi[:, None, None, None], -q2[:, None, None, None] * _ST24[None, None, :, None], -q2[:, None, None, None] * _CT24[None, None, :, None], u1_in[None, :, None])
    B21 = -sqrt(8.0 / 3.0) * (f_NN * f_ND / Mpi ** 2) * np.einsum("tij,abtij->ab", jw(2, 1), _contract_Su(L21, c0, cx, cz, cm, R21))

    ct, st = _CT24[None, None, :], _ST24[None, None, :]
    po, pi_ = q3[:, None, None], q1[None, :, None]
    wqt = np.sqrt(Mpi ** 2 + po ** 2 + pi_ ** 2 - 2.0 * po * pi_ * ct)
    inv_f = 1.0 / (2.0 * wqt * (E - wqt - w1_pi[None, :, None] - E3_N[:, None, None] + 1e-12j))
    inv_b = 1.0 / (2.0 * wqt * (E - wqt - Esig3[:, None, None] - E1_N[None, :, None]))
    R31 = _g5_sl_r(((inv_f - inv_b) * wqt)[..., None], ((inv_f + inv_b) * (-po * st))[..., None], ((inv_f + inv_b) * (pi_ - po * ct))[..., None], u1_in[None, :, None])
    B31 = +(f_NN / Mpi) * np.einsum("tij,abtij->ab", jw(3, 1), np.einsum("atjd,abtid->abtij", u3_out, R31))

    po, pi_ = q3[:, None, None], q2[None, :, None]
    wqt = np.sqrt(Mpi ** 2 + po ** 2 + pi_ ** 2 - 2.0 * po * pi_ * ct)
    inv_f = 1.0 / (2.0 * wqt * (E - wqt - w2_pi[None, :, None] - E3_N[:, None, None] + 1e-12j))
    inv_b = 1.0 / (2.0 * wqt * (E - wqt - Esig3[:, None, None] - ED2[None, :, None]))
    R32 = (((inv_f - inv_b) * wqt)[..., None, None] * u2_in[None, :, None, :, 0, :]
           - ((inv_f + inv_b) * (-po * st))[..., None, None] * u2_in[None, :, None, :, 1, :]
           - ((inv_f + inv_b) * (pi_ - po * ct))[..., None, None] * u2_in[None, :, None, :, 3, :])
    B32 = -sqrt(2.0 / 3.0) * (f_ND / Mpi) * np.einsum("tij,abtij->ab", jw(3, 2), np.einsum("atjd,abtid->abtij", u3_out, R32))
    return B11, B21, B31, B22, B32


def gamma1_vertex(s, p, MN, Mpi):
    Ep, wp = np.sqrt(MN ** 2 + p ** 2), np.sqrt(Mpi ** 2 + p ** 2)
    return (sqrt(6.0 * pi) / Mpi) * ((Ep + MN + wp) * p / np.sqrt(MN * (Ep + MN))) * ((s ** 2) / ((Ep + wp) ** 4))


def gamma2_bare(p, Mpi, Lam_c=1060.0):
    return (p / Mpi) * (Lam_c ** 2 / (Lam_c ** 2 + p ** 2)) ** 2


def gamma3_bare(p, Lam_c=1060.0):
    return (Lam_c ** 2 / (Lam_c ** 2 + p ** 2)) ** 2


def _make_smc_3seg(Lam_end, z1, z2, n_pts=24):
    n1 = n_pts // 3; n2 = n_pts // 3; n3 = n_pts - n1 - n2
    qs, dqs = [], []
    for a, b, n in [(0.0, z1, n1), (z1, z2, n2), (z2, Lam_end, n3)]:
        x, w = roots_legendre(n); u = 0.5 * (x + 1.0); du = 0.5 * w
        qs.append(a + (b - a) * u); dqs.append((b - a) * du)
    return np.concatenate(qs), np.concatenate(dqs)


def _make_arch_2seg(Lam_end, h=65.0):
    q_mid = min(520.0, 0.5 * Lam_end)
    x1, w1 = roots_legendre(18); u1 = 0.5 * (x1 + 1.0); du1 = 0.5 * w1
    q1 = q_mid * u1 - 1j * h * np.sin(pi * u1); dq1 = (q_mid - 1j * h * pi * np.cos(pi * u1)) * du1
    x2, w2 = roots_legendre(12); u2 = 0.5 * (x2 + 1.0); du2 = 0.5 * w2
    return np.concatenate([q1, q_mid + (Lam_end - q_mid) * u2]), np.concatenate([dq1, (Lam_end - q_mid) * du2])


def precompute_ivu_node(E_val, MN, Mpi, f_NN, f_ND, tau2p_fn, Lam=1060.0, Lam_pipi=1300.0,
                        c1=(140 - 95j, 480 - 105j), c2=(65 - 105j, 480 - 75j), c3=(180 - 70j, 480 - 65j), n_pts=24):
    E = complex(E_val); s = E ** 2
    q_on = np.sqrt((s - (MN + Mpi) ** 2) * (s - (MN - Mpi) ** 2) / (4.0 * s))
    if q_on.real < 0: q_on = -q_on
    if abs(E.imag) < 15.0:
        q1_g, dq1_g = _make_arch_2seg(LAM_END, h=65.0)
        q2_g, dq2_g = q1_g, dq1_g; q3_g, dq3_g = q1_g, dq1_g
    else:
        q1_g, dq1_g = _make_smc_3seg(LAM_END, c1[0], c1[1], n_pts=n_pts)
        q2_g, dq2_g = _make_smc_3seg(LAM_END, c2[0], c2[1], n_pts=n_pts)
        q3_g, dq3_g = _make_smc_3seg(LAM_END, c3[0], c3[1], n_pts=n_pts)
    q1 = np.concatenate([[q_on], q1_g])
    N1, N2, N3 = len(q1), len(q2_g), len(q3_g); Nt = N1 + N2 + N3
    i1, i2, i3 = slice(0, N1), slice(N1, N1 + N2), slice(N1 + N2, Nt)
    B11, B21, B31, B22, B32 = build_B_blocks(E, q1, q2_g, q3_g, MN, Mpi, f_NN, f_ND)
    Bf = np.zeros((Nt, Nt), dtype=complex)
    Bf[i1, i1] = B11; Bf[i2, i1] = B21; Bf[i1, i2] = B21.T; Bf[i3, i1] = B31; Bf[i1, i3] = B31.T
    Bf[i2, i2] = B22; Bf[i3, i2] = B32; Bf[i2, i3] = B32.T
    v1 = gamma1_vertex(s, q1, MN, Mpi)
    v2 = gamma2_bare(q2_g, Mpi, Lam) * sqrt(6.0 * pi)
    v3 = gamma3_bare(q3_g, Lam) * sqrt(4.0 * pi) / 1000.0
    Eb = np.zeros((Nt, 3), dtype=complex); Eb[i1, 0] = v1; Eb[i2, 1] = v2; Eb[i3, 2] = v3
    W = np.zeros(Nt, dtype=complex)
    Eq1, wq1 = np.sqrt(MN ** 2 + q1_g ** 2), np.sqrt(Mpi ** 2 + q1_g ** 2)
    W[1:N1] = (q1_g ** 2 * dq1_g / (2 * pi) ** 3) * ((Eq1 + wq1) / (2 * Eq1 * wq1)) * (2 * MN / (s - (Eq1 + wq1) ** 2))
    wq2 = np.sqrt(Mpi ** 2 + q2_g ** 2); sig2 = (E - wq2) ** 2 - q2_g ** 2
    W[N1:N1 + N2] = (q2_g ** 2 * dq2_g / (2 * pi) ** 3) * (1.0 / (2 * wq2)) * tau2p_fn(sig2)
    Eq3 = np.sqrt(MN ** 2 + q3_g ** 2); sig3 = (E - Eq3) ** 2 - q3_g ** 2
    # Includes exact 2*MN / (2*Eq3) = MN / Eq3 factor (fixing omitted 2*m_N in arXiv:2611.17139 Eq. (46))!
    W[N1 + N2:] = (q3_g ** 2 * dq3_g / (2 * pi) ** 3) * (MN / Eq3) * T_pipi_vec(sig3, Lam_pipi=Lam_pipi, Mpi=Mpi)
    KB = np.eye(Nt, dtype=complex) - Bf * W[None, :]
    TB = np.linalg.solve(KB, Bf)
    Phi = np.linalg.solve(KB, Eb)
    GB = Eb.T @ (W[:, None] * Phi)
    return {"E": E, "s": s, "q_on": q_on, "rho": MN * q_on / (16.0 * pi ** 2 * E), "MN": MN, "Mpi": Mpi, "f_NN": f_NN,
            "N1": N1, "N2": N2, "N3": N3, "q2": q2_g, "q3": q3_g, "T_B_00": TB[0, 0], "T_B_col0": TB[:, 0],
            "Phi": Phi, "Phi_row0": Phi[0, :], "G_B": GB, "v1_0": v1[0]}


def build_C3_u(s, params, m_R=MR_BASE, model_kind="bare4", rc=None, MN=MN_PHYS, f_NN=F_NNPI_PHYS):
    C = np.zeros((3, 3), dtype=complex)
    if model_kind == "bare4":
        g = np.array(params[:3], dtype=complex)
        C += np.outer(g, g) * (2.0 * m_R / (s - m_R ** 2))
        C[0, 0] += params[3] / 1000.0
    else:
        a = np.array(params[:3], dtype=complex)
        C += -np.outer(a, a) / 1000.0
        C[0, 0] += params[3] / 1000.0
    if rc is not None:
        C[0, 0] += 2.0 * MN * rc[0] * (f_NN ** 2) / (s - rc[1])
    return C


def eval_ivu_u(nd, params, m_R=MR_BASE, model_kind="bare4", rc=None):
    C = build_C3_u(nd["s"], params, m_R=m_R, model_kind=model_kind, rc=rc, MN=nd["MN"], f_NN=nd["f_NN"])
    M3 = np.eye(3, dtype=complex) - C @ nd["G_B"]
    X3 = np.linalg.solve(M3, C)
    T00 = nd["T_B_00"] + nd["Phi_row0"] @ X3 @ nd["Phi_row0"]
    return T00, -nd["rho"] * T00, X3, M3


def renorm_N_u(nodes_MN, params, m_R=MR_BASE, model_kind="bare4"):
    MN, f_NN = nodes_MN[0]["MN"], nodes_MN[0]["f_NN"]
    def gs(nd):
        C = build_C3_u(nd["s"], params, m_R=m_R, model_kind=model_kind, rc=None, MN=MN, f_NN=f_NN)
        X3 = np.linalg.solve(np.eye(3, dtype=complex) - C @ nd["G_B"], C)
        GB = nd["G_B"]
        Gam0 = nd["Phi_row0"][0] + nd["Phi_row0"] @ X3 @ GB[:, 0]
        SigN = GB[0, 0] + GB[0, :] @ X3 @ GB[:, 0]
        return float(np.real((Gam0 / nd["v1_0"]) ** 2)), float(np.real(SigN))
    r_sq, S0 = gs(nodes_MN[0]); _, Sp = gs(nodes_MN[1]); _, Sm = gs(nodes_MN[2])
    x3_sq = 1.0 / (r_sq + (f_NN ** 2) * (Sp - Sm))
    return (x3_sq, MN ** 2 - 2.0 * MN * x3_sq * (f_NN ** 2) * S0)


def get_cubic_shells(L_fm, Lam_MeV):
    p_u = 2.0 * pi * HC / L_fm
    nm = int(np.floor(Lam_MeV / p_u)) + 1
    sh = {}
    for nx in range(-nm, nm + 1):
        for ny in range(-nm, nm + 1):
            for nz in range(-nm, nm + 1):
                s = nx * nx + ny * ny + nz * nz
                if p_u * sqrt(s) <= Lam_MeV + 1e-9:
                    sh.setdefault(s, []).append([nx, ny, nz])
    return [(s, p_u * sqrt(s), len(sh[s]), np.array(sh[s], dtype=float)) for s in sorted(sh.keys())]


def precompute_B_spinor_cache(shells, MN, Mpi, f_NN, f_ND):
    hists = {}
    for i, (sa, _, _, va) in enumerate(shells):
        for j, (sb, _, _, vb) in enumerate(shells):
            if sa == 0 or sb == 0:
                hists[(i, j)] = (np.array([0.0]), np.array([2.0]))
            else:
                dots = (va @ vb.T).ravel() / sqrt(sa * sb)
                uniq, cnts = np.unique(np.round(np.clip(dots, -1.0, 1.0), 10), return_counts=True)
                hists[(i, j)] = (uniq, 2.0 * cnts / float(len(dots)))
    idx_nz = [i for i, sh in enumerate(shells) if sh[0] >= 1]
    idx_all = list(range(len(shells)))
    N1, N2, N3 = len(idx_nz), len(idx_nz), len(idx_all)

    def pair_c(po, pi_, ct, wt, kind):
        st = np.sqrt(np.maximum(0.0, 1.0 - ct ** 2))
        ch, sh = np.sqrt(np.maximum(0.0, 0.5 * (1.0 + ct))), np.sqrt(np.maximum(0.0, 0.5 * (1.0 - ct)))
        dm = np.zeros((len(ct), 2, 2), dtype=complex); dm[:, 0, 0] = ch; dm[:, 1, 1] = ch; dm[:, 0, 1] = -sh; dm[:, 1, 0] = sh
        co, ci = int(kind[0]), int(kind[1])
        wj = (2.0 * pi * wt)[:, None, None] * dm * U_JLS[ci][None, :, None] * U_JLS[co][None, None, :]
        poa, pia = np.array([po], dtype=complex), np.array([pi_], dtype=complex)
        ct0, st0 = np.array([1.0]), np.array([0.0])
        EoN, EiN = sqrt(MN ** 2 + po ** 2), sqrt(MN ** 2 + pi_ ** 2)
        wo, wi = sqrt(Mpi ** 2 + po ** 2), sqrt(Mpi ** 2 + pi_ ** 2)
        EoD, EiD, EoS = sqrt(1232.0 ** 2 + po ** 2), sqrt(1232.0 ** 2 + pi_ ** 2), sqrt(500.0 ** 2 + po ** 2)
        if kind in ("11", "21", "22"):
            Equ = np.sqrt(MN ** 2 + po ** 2 + pi_ ** 2 + 2.0 * po * pi_ * ct)
            qx, qz = po * st, pi_ + po * ct
            Ef = Equ + wi + wo; Eb = Equ + (EiN if ci == 1 else EiD) + (EoN if co == 1 else EoD)
            if kind == "11":
                ui = _dirac_u(pia, ct0, st0, MN)[0, 0]; uo = _dirac_ubar(_dirac_u(poa, ct, st, MN))[0]
                Lv = _l_g5_sl(uo, wi, 0.0, -pi_); Rv = _g5_sl_r(wo, -po * st[:, None], -po * ct[:, None], ui[None]); pref = -(f_NN / Mpi) ** 2
            elif kind == "21":
                ui = _dirac_u(pia, ct0, st0, MN)[0, 0]; uo = _rs_u(poa, ct, st, np.array([1232.0], dtype=complex))[1][0]
                Lv = wi * uo[:, :, 0, :] + pi_ * uo[:, :, 3, :]; Rv = _g5_sl_r(wo, -po * st[:, None], -po * ct[:, None], ui[None]); pref = -sqrt(8.0 / 3.0) * (f_NN * f_ND / Mpi ** 2)
            else:
                ui = _rs_u(pia, ct0, st0, np.array([1232.0], dtype=complex))[0][0, 0]; uo = _rs_u(poa, ct, st, np.array([1232.0], dtype=complex))[1][0]
                Lv = wi * uo[:, :, 0, :] + pi_ * uo[:, :, 3, :]
                Rv = wo * ui[None, :, 0, :] + (po * st)[:, None, None] * ui[None, :, 1, :] + (po * ct)[:, None, None] * ui[None, :, 3, :]
                pref = (1.0 / 3.0) * (f_ND / Mpi) ** 2
            af = pref * np.sum(wj * _contract_Su(Lv, Equ, -qx, -qz, np.full_like(Equ, MN), Rv), axis=(1, 2)).real / (2.0 * Equ)
            ab = pref * np.sum(wj * _contract_Su(Lv, -Equ, -qx, -qz, np.full_like(Equ, MN), Rv), axis=(1, 2)).real / (2.0 * Equ)
            return af, Ef, ab, Eb
        wqt = np.sqrt(Mpi ** 2 + po ** 2 + pi_ ** 2 - 2.0 * po * pi_ * ct)
        qtx, qtz = -po * st, pi_ - po * ct
        Ef = wqt + wi + EoN; Eb = wqt + EoS + (EiN if ci == 1 else EiD)
        uo = _dirac_ubar(_dirac_u(poa, ct, st, MN))[0]
        if kind == "31":
            ui = _dirac_u(pia, ct0, st0, MN)[0, 0]
            Rf = _g5_sl_r(wqt[:, None], qtx[:, None], qtz[:, None], ui[None])
            Rb = _g5_sl_r(-wqt[:, None], qtx[:, None], qtz[:, None], ui[None]); pref = +(f_NN / Mpi)
        else:
            ui = _rs_u(pia, ct0, st0, np.array([1232.0], dtype=complex))[0][0, 0]
            Rf = wqt[:, None, None] * ui[None, :, 0, :] - qtx[:, None, None] * ui[None, :, 1, :] - qtz[:, None, None] * ui[None, :, 3, :]
            Rb = -wqt[:, None, None] * ui[None, :, 0, :] - qtx[:, None, None] * ui[None, :, 1, :] - qtz[:, None, None] * ui[None, :, 3, :]
            pref = -sqrt(2.0 / 3.0) * (f_ND / Mpi)
        af = pref * np.sum(wj * np.einsum("tjd,tid->tij", uo, Rf), axis=(1, 2)).real / (2.0 * wqt)
        ab = pref * np.sum(wj * np.einsum("tjd,tid->tij", uo, Rb), axis=(1, 2)).real / (2.0 * wqt)
        return af, Ef, ab, Eb

    rows, cols, Afs, Efs, Abs, Ebs, is23 = [], [], [], [], [], [], []
    def add(r, c, af, Ef, ab, Eb, f23):
        n = len(af)
        rows.append(np.full(n, r, dtype=int)); cols.append(np.full(n, c, dtype=int))
        Afs.append(af); Efs.append(Ef); Abs.append(ab); Ebs.append(Eb); is23.append(np.full(n, f23, dtype=bool))
        if r != c:
            rows.append(np.full(n, c, dtype=int)); cols.append(np.full(n, r, dtype=int))
            Afs.append(af); Efs.append(Ef); Abs.append(ab); Ebs.append(Eb); is23.append(np.full(n, f23, dtype=bool))

    for a, ia in enumerate(idx_nz):
        for b, ib in enumerate(idx_nz):
            ct, wt = hists[(ia, ib)]
            if b >= a:
                add(a, b, *pair_c(shells[ia][1], shells[ib][1], ct, wt, "11"), False)
                add(N1 + a, N1 + b, *pair_c(shells[ia][1], shells[ib][1], ct, wt, "22"), True)
            add(N1 + a, b, *pair_c(shells[ia][1], shells[ib][1], ct, wt, "21"), True)
    for a, ia in enumerate(idx_all):
        for b, ib in enumerate(idx_nz):
            ct, wt = hists[(ia, ib)]
            add(N1 + N2 + a, b, *pair_c(shells[ia][1], shells[ib][1], ct, wt, "31"), True)
            add(N1 + N2 + a, N1 + b, *pair_c(shells[ia][1], shells[ib][1], ct, wt, "32"), True)
    return {"N1": N1, "N2": N2, "N3": N3, "Nt": N1 + N2 + N3, "idx_nz": idx_nz, "idx_all": idx_all,
            "rows": np.concatenate(rows), "cols": np.concatenate(cols), "Af": np.concatenate(Afs),
            "Ef": np.concatenate(Efs), "Ab": np.concatenate(Abs), "Eb": np.concatenate(Ebs), "is23": np.concatenate(is23)}


def build_volume_cache(L_fm, E_min, E_max, MN, Mpi, f_NN, f_ND, m_b_del, sig_del_unit_fn,
                       Lam=1060.0, Lam_pipi=1300.0, couple_23=True, include_ope=True,
                       include_ch2=True, include_ch3=True, dE_step=6.0):
    shells = get_cubic_shells(L_fm, LAM_END)
    bc = precompute_B_spinor_cache(shells, MN, Mpi, f_NN, f_ND)
    L_MeV = L_fm / HC; p_u = 2.0 * pi / L_MeV; w_pref = 1.0 / (4.0 * pi * (L_MeV ** 3))
    idx_nz, idx_all = bc["idx_nz"], bc["idx_all"]
    N1, N2, N3, Nt = bc["N1"], bc["N2"], bc["N3"], bc["Nt"]
    i1, i2, i3 = slice(0, N1), slice(N1, N1 + N2), slice(N1 + N2, Nt)
    p1 = np.array([shells[i][1] for i in idx_nz]); p3 = np.array([shells[i][1] for i in idx_all])
    Ns1 = np.array([shells[i][2] for i in idx_nz], dtype=float); Ns3 = np.array([shells[i][2] for i in idx_all], dtype=float)
    v2 = gamma2_bare(p1, Mpi, Lam).real * sqrt(6.0 * pi) if include_ch2 else np.zeros(N2)
    v3 = gamma3_bare(p3, Lam).real * sqrt(4.0 * pi) / 1000.0 if include_ch3 else np.zeros(N3)

    poles = []
    if include_ch2 or include_ch3:
        ps = set()
        for n1x in range(-3, 4):
            for n1y in range(-3, 4):
                for n1z in range(-3, 4):
                    E1 = sqrt(MN ** 2 + p_u ** 2 * (n1x * n1x + n1y * n1y + n1z * n1z))
                    if E1 + 2 * Mpi > E_max + 2.0: continue
                    for n2x in range(-3, 4):
                        for n2y in range(-3, 4):
                            for n2z in range(-3, 4):
                                n3x, n3y, n3z = -(n1x + n2x), -(n1y + n2y), -(n1z + n2z)
                                E3 = E1 + sqrt(Mpi ** 2 + p_u ** 2 * (n2x * n2x + n2y * n2y + n2z * n2z)) + sqrt(Mpi ** 2 + p_u ** 2 * (n3x * n3x + n3y * n3y + n3z * n3z))
                                if E_min < E3 < E_max: ps.add(round(E3, 6))
        poles = sorted(ps)

    mask_b = slice(None) if couple_23 else (~bc["is23"])
    Eq1, wq1 = np.sqrt(MN ** 2 + p1 ** 2), np.sqrt(Mpi ** 2 + p1 ** 2)
    Eq3 = np.sqrt(MN ** 2 + p3 ** 2)

    def eval_pt(E):
        s_tot = E ** 2
        v1 = gamma1_vertex(s_tot, p1, MN, Mpi).real
        B_L = np.zeros((Nt, Nt), dtype=float)
        if include_ope:
            df = E - bc["Ef"][mask_b]; df = np.where(np.abs(df) < 1e-12, 1e-12, df)
            np.add.at(B_L, (bc["rows"][mask_b], bc["cols"][mask_b]), bc["Af"][mask_b] / df + bc["Ab"][mask_b] / (E - bc["Eb"][mask_b]))
        if not include_ch2: B_L[i2, :] = 0.0; B_L[:, i2] = 0.0
        if not include_ch3: B_L[i3, :] = 0.0; B_L[:, i3] = 0.0
        n_v, d_v = np.zeros(Nt, dtype=float), np.ones(Nt, dtype=float)
        n_v[i1] = w_pref * Ns1 * ((Eq1 + wq1) / (2 * Eq1 * wq1)) * (2 * MN)
        d_v[i1] = s_tot - (Eq1 + wq1) ** 2
        if include_ch2:
            sig2_a = (E - wq1) ** 2 - p1 ** 2
            Sd_a = (f_ND ** 2) * sig_del_unit_fn(sig2_a).real
            for a, ia in enumerate(idx_nz):
                s2 = sig2_a[a]; H = smooth_H_pi(s2, E, MN, Mpi); fvs = 0.0
                if H > 1e-12 and s2 > 0.0:
                    Esub = sqrt(s2); dp = -shells[ia][3][0]; gp = (E - wq1[a]) / Esub
                    q2p = 0.25 * s2 - 0.5 * (MN ** 2 + Mpi ** 2) + (MN ** 2 - Mpi ** 2) ** 2 / (4.0 * s2)
                    u2p = (L_MeV / (2 * pi)) ** 2 * q2p; sp = (1.0 + (MN ** 2 - Mpi ** 2) / s2) * dp
                    Z00 = float(np.real(rgl_zeta_all(0, sp, gp, u2p)[(0, 0)]))
                    B_P33 = (p_u ** 3) * u2p * Z00 / (pi ** 1.5 * gp)
                    B_inf = ((-q2p) ** 1.5) if q2p < 0.0 else 0.0
                    fvs = H * (1.0 / (24.0 * pi * Esub)) * (f_ND / Mpi) ** 2 * ((s2 + MN ** 2 - Mpi ** 2) / (2 * Esub) + MN) * (B_P33 - B_inf)
                n_v[N1 + a] = w_pref * Ns1[a] / (2.0 * wq1[a])
                d_v[N1 + a] = (s2 - m_b_del ** 2) / (2.0 * m_b_del) - Sd_a[a] - fvs
        if include_ch3:
            sig3_a = (E - Eq3) ** 2 - p3 ** 2
            Gpp_a = G_pipi_vec(sig3_a, Lam_pipi=Lam_pipi, Mpi=Mpi).real
            for a, ia in enumerate(idx_all):
                s3 = sig3_a[a]; H = smooth_H_N(s3, Mpi); Vpp = -(2.0 * s3 - Mpi ** 2) / (F_PI ** 2); fvs = 0.0
                if H > 1e-12 and s3 > 0.0:
                    Esub = sqrt(s3); dp = -shells[ia][3][0]; gp = (E - Eq3[a]) / Esub
                    q2_3 = 0.25 * s3 - Mpi ** 2
                    u2p = (L_MeV / (2 * pi)) ** 2 * q2_3
                    Z00 = float(np.real(rgl_zeta_all(0, dp, gp, u2p)[(0, 0)]))
                    fvs_raw = (1.0 / (8.0 * L_MeV * Esub)) * Z00 / (pi ** 1.5 * gp)
                    fvs_inf = (-sqrt(-q2_3) / (16.0 * pi * Esub)) if q2_3 < 0.0 else 0.0
                    fvs = H * (fvs_raw - fvs_inf)
                n_v[N1 + N2 + a] = w_pref * Ns3[a] * (MN / Eq3[a]) * Vpp
                d_v[N1 + N2 + a] = 1.0 - Vpp * (Gpp_a[a] - fvs)
        D_B = np.diag(d_v) - B_L * n_v[None, :]
        Eb = np.zeros((Nt, 3), dtype=float); Eb[i1, 0] = v1; Eb[i2, 1] = v2; Eb[i3, 2] = v3
        GB = (Eb * n_v[:, None]).T @ np.linalg.solve(D_B, Eb)
        sgn, loga = np.linalg.slogdet(D_B)
        return float(sgn), float(loga), 0.5 * (GB + GB.T)

    bounds = [E_min] + poles + [E_max]
    segments = []
    for a, b in zip(bounds[:-1], bounds[1:]):
        ea, eb = a + (0.06 if a in poles else 0.0), b - (0.06 if b in poles else 0.0)
        if eb <= ea + 0.1: continue
        n_seg = max(14, int(np.ceil((eb - ea) / dE_step)) + 6)
        Es = 0.5 * (ea + eb) + 0.5 * (eb - ea) * np.cos(np.linspace(pi, 0.0, n_seg))
        sgns, logs, GBs = np.empty(n_seg), np.empty(n_seg), np.empty((n_seg, 3, 3))
        for i, E in enumerate(Es):
            sgns[i], logs[i], GBs[i] = eval_pt(E)
        segments.append((Es, sgns, logs, GBs))
    return {"L_fm": L_fm, "MN": MN, "Mpi": Mpi, "f_NN": f_NN, "poles": poles, "segments": segments}


def find_fv_roots_u(vc, params, rc, m_R=MR_BASE, model_kind="bare4"):
    MN, f_NN = vc["MN"], vc["f_NN"]
    has_R, has_N = (model_kind == "bare4"), (rc is not None)
    dim = 3 + int(has_N) + int(has_R)
    roots = []
    for Es, sgns, logs, GBs in vc["segments"]:
        n = len(Es); s_arr = Es ** 2
        C_reg = np.zeros((n, 3, 3), dtype=float)
        if has_R:
            C_reg[:, 0, 0] = params[3] / 1000.0
            vR = sqrt(2.0 * m_R) * np.array(params[:3], dtype=float)
        else:
            a = np.array(params[:3], dtype=float)
            C_reg[:] = -np.outer(a, a)[None] / 1000.0
            C_reg[:, 0, 0] += params[3] / 1000.0
        M = np.zeros((n, dim, dim), dtype=float)
        M[:, :3, :3] = np.eye(3)[None] - np.einsum("nij,njk->nik", C_reg, GBs)
        idx = 3
        if has_N:
            vN = np.array([sqrt(2.0 * MN * max(rc[0], 1e-12)) * f_NN, 0.0, 0.0])
            M[:, :3, idx] = vN[None] / 1e3; M[:, idx, :3] = np.einsum("j,njk->nk", vN, GBs) / 1e3
            M[:, idx, idx] = (s_arr - rc[1]) / 1e6; idx += 1
        if has_R:
            M[:, :3, idx] = vR[None] / 1e3; M[:, idx, :3] = np.einsum("j,njk->nk", vR, GBs) / 1e3
            M[:, idx, idx] = (s_arr - m_R ** 2) / 1e6
        detM = np.linalg.det(M)
        ts = sgns * np.sign(detM)
        for k in np.where(ts[:-1] * ts[1:] < 0.0)[0]:
            ml = max(logs[k], logs[k + 1])
            pk = sgns[k] * np.exp(logs[k] - ml) * detM[k]
            pk1 = sgns[k + 1] * np.exp(logs[k + 1] - ml) * detM[k + 1]
            roots.append(float(Es[k] + (pk / (pk - pk1)) * (Es[k + 1] - Es[k])))
    return sorted(roots)


def _spm_builder(zs, fs):
    n = len(zs); g = np.zeros((n, n), dtype=complex); g[0, :] = fs
    a = np.zeros(n, dtype=complex); a[0] = fs[0]
    for k in range(1, n):
        for j in range(k, n):
            g[k, j] = (zs[j] - zs[k - 1]) / (g[k - 1, j] - g[k - 1, k - 1])
        a[k] = g[k, k]
    def spm(z):
        v = a[-1]
        for k in range(n - 2, -1, -1): v = a[k] + (z - zs[k]) / v
        return v
    return spm


# =============================================================================
# MODULE 4: REST-FRAME J^P=1/2^+ ROPER IVU/FVU (PURE SAID WI08 SES CALIBRATION)
# =============================================================================
def run_module_4():
    t4 = time.time()
    print("\n" + "=" * 78)
    print("MODULE 4: Rest-Frame J^P=1/2^+ Roper IVU/FVU (Pure SAID WI08 SES Calibration)")
    print("=" * 78)

    # 4a. UCHPT sigma poles (arXiv:2611.17139 Table 1) & relativistic Delta isobar
    def find_sig_pole(Lam_pp):
        sol = root(lambda xy: (lambda d: [d.real, d.imag])(1.0 / T_pipi_vec([(xy[0] + 1j * xy[1]) ** 2], Lam_pipi=Lam_pp)[0]), [465.0, -190.0])
        return sol.x[0] + 1j * sol.x[1]
    sp900, sp1300 = find_sig_pole(900.0), find_sig_pole(1300.0)
    assert abs(sp900 - (466.20 - 215.95j)) < 0.5 and abs(sp1300 - (467.21 - 175.94j)) < 0.5
    f_ND_P, mb_D_P, t2p_P, sdu_P = make_delta_isobar(MN_PHYS, MPI_PHYS, 1209.0, -50.0)
    assert abs(1.0 / t2p_P([(1209.0 - 50.0j) ** 2])[0]) < 1e-9
    print(f"  [PASS] UCHPT sigma poles (2611.17139 Table 1): Lam=900->{sp900.real:.2f}{sp900.imag:+.2f}i, Lam=1300->{sp1300.real:.2f}{sp1300.imag:+.2f}i MeV")
    print(f"  [PASS] Relativistic Delta(1232): f_ND={f_ND_P:.4f}, m_b={mb_D_P:.2f} -> exact pole 1209.0-50.0i MeV")

    # 4b. Dirac completeness & OPE symmetry check (verifying exact fixes to 2611.17139 Eq. (46) & App. C/D)
    p_t = np.array([250.0], dtype=complex); ct_t, st_t = np.array([0.6]), np.array([0.8])
    ut = _dirac_u(p_t, ct_t, st_t, MN_PHYS)[0, 0]; ubt = _dirac_ubar(ut)
    Ep_t = sqrt(MN_PHYS ** 2 + 250.0 ** 2)
    sl_p = Ep_t * GAMMA_ARR[0] - 250.0 * 0.8 * GAMMA_ARR[1] - 250.0 * 0.6 * GAMMA_ARR[3]
    dirac_err = np.max(np.abs(2.0 * MN_PHYS * sum(np.outer(ut[l], ubt[l]) for l in range(2)) - (sl_p + MN_PHYS * np.eye(4))))
    B11, _, _, B22, _ = build_B_blocks(1180.0, [140.0, 210.0], [140.0, 210.0], [140.0, 210.0], MN_PHYS, MPI_PHYS, F_NNPI_PHYS, f_ND_P)
    ope_sym = max(abs(B11[0, 1] - B11[1, 0]), abs(B22[0, 1] - B22[1, 0]))
    assert dirac_err < 1e-12 and ope_sym < 1e-13
    print(f"  [PASS] Dirac completeness (2 m_N sum u ubar = p/+m_N): err={dirac_err:.2e}; OPE symmetry={ope_sym:.2e}")

    # 4c. Pure 4-parameter calibration to ALL 26 official GWU/INS SAID WI08 P_11 SES data points
    #     (Workman et al., PRC 86, 035202 (2012), arXiv:1204.2277; gwdac.phys.gwu.edu), m_R=2000 MeV,
    #     with ZERO chosen-pole constraint and ZERO c_11 prior!
    nds_S = [precompute_ivu_node(W, MN_PHYS, MPI_PHYS, F_NNPI_PHYS, f_ND_P, t2p_P) for _, W, _, _, _, _ in SAID_WI08_P11_SES]
    nds_MN = [precompute_ivu_node(MN_PHYS + d, MN_PHYS, MPI_PHYS, F_NNPI_PHYS, f_ND_P, t2p_P) for d in (0.0, 0.5, -0.5)]

    def res_said_pure(x4):
        rc = renorm_N_u(nds_MN, x4, m_R=MR_BASE, model_kind="bare4")
        if rc[0] <= 0.15 or rc[0] > 4.0 or rc[1] < 0.5 * MN_PHYS ** 2:
            return np.full(2 * len(SAID_WI08_P11_SES), 100.0)
        errs = []
        for nd, (_, _, tr, etr, ti, eti) in zip(nds_S, SAID_WI08_P11_SES):
            _, P11, _, _ = eval_ivu_u(nd, x4, m_R=MR_BASE, model_kind="bare4", rc=rc)
            errs.extend([(P11.real - tr) / etr, (P11.imag - ti) / eti])
        return np.array(errs)

    sol_s = least_squares(res_said_pure, [-0.4, -3.2, 1.4, -3.4], bounds=([-8, -15, -15, -20], [8, 15, 15, 20]), xtol=1e-10, ftol=1e-10, max_nfev=400)
    P_TRUE = sol_s.x
    RC_TRUE = renorm_N_u(nds_MN, P_TRUE, m_R=MR_BASE, model_kind="bare4")
    chi2_said = float(np.sum(sol_s.fun ** 2)); dof_said = 2 * len(SAID_WI08_P11_SES) - 4

    # Emergent physical Roper pole (ZERO pole constraint!) & check ZERO spurious real-axis subthreshold poles
    get_nd_p = lambda z: precompute_ivu_node(z, MN_PHYS, MPI_PHYS, F_NNPI_PHYS, f_ND_P, t2p_P)
    sp_ph = root(lambda xy: (lambda d: [d.real, d.imag])(np.linalg.det(eval_ivu_u(get_nd_p(xy[0] + 1j * xy[1]), P_TRUE, m_R=MR_BASE, model_kind="bare4", rc=RC_TRUE)[3])), [1355.0, -95.0], tol=1e-10)
    wp_ph = sp_ph.x[0] + 1j * sp_ph.x[1]
    det_ph = abs(np.linalg.det(eval_ivu_u(get_nd_p(wp_ph), P_TRUE, m_R=MR_BASE, model_kind="bare4", rc=RC_TRUE)[3]))
    Tr0_ph = sum((0.1 * np.exp(2j * pi * k / 8) / 8.0) * eval_ivu_u(get_nd_p(wp_ph + 0.1 * np.exp(2j * pi * k / 8)), P_TRUE, m_R=MR_BASE, model_kind="bare4", rc=RC_TRUE)[0] for k in range(8))
    r_ph = get_nd_p(wp_ph)["rho"] * Tr0_ph
    sub_signs = [int(np.sign(np.linalg.det(eval_ivu_u(precompute_ivu_node(Es, MN_PHYS, MPI_PHYS, F_NNPI_PHYS, f_ND_P, t2p_P), P_TRUE, m_R=MR_BASE, model_kind="bare4", rc=RC_TRUE)[3]).real))
                 for Es in np.linspace(950.0, 1210.0, 10)]
    assert det_ph < 1e-10 and all(s == sub_signs[0] for s in sub_signs)
    print(f"  [PASS] Pure SAID WI08 SES fit (26 pts, m_R={MR_BASE:.0f} MeV, ZERO pole constraint): chi2/dof={chi2_said:.1f}/{dof_said}")
    print(f"         Params=[{P_TRUE[0]:+.4f}, {P_TRUE[1]:+.4f}, {P_TRUE[2]:+.4f}, {P_TRUE[3]:+.4f}] | Z_N={RC_TRUE[0]:.4f}, m_N^b={sqrt(RC_TRUE[1]):.2f} MeV")
    print(f"         Emergent physical Roper pole: {wp_ph.real:.2f}{wp_ph.imag:+.2f}i MeV (|r_Npi|={abs(r_ph):.2f} MeV, th={np.degrees(np.angle(r_ph)):+.1f} deg); 0 spurious subth poles")

    # 4d. Nucleon renormalization, 2-body elastic unitarity & exact coupled (2+3) optical theorem at E=1300 MeV
    nd_N = precompute_ivu_node(MN_PHYS + 0.02, MN_PHYS, MPI_PHYS, F_NNPI_PHYS, f_ND_P, t2p_P)
    T_N, _, _, _ = eval_ivu_u(nd_N, P_TRUE, m_R=MR_BASE, model_kind="bare4", rc=RC_TRUE)
    T_N_phys = (nd_N["v1_0"] ** 2) * 2.0 * MN_PHYS * (F_NNPI_PHYS ** 2) / (nd_N["s"] - MN_PHYS ** 2)
    rat_N = float(np.real(T_N / T_N_phys))
    assert abs(rat_N - 1.0) < 5e-3

    max_s_err, max_2b = 0.0, 0.0
    for Eel in [1100.0, 1150.0, 1180.0, 1210.0]:
        nd = precompute_ivu_node(Eel, MN_PHYS, MPI_PHYS, F_NNPI_PHYS, f_ND_P, t2p_P)
        T00, P11, _, _ = eval_ivu_u(nd, P_TRUE, m_R=MR_BASE, model_kind="bare4", rc=RC_TRUE)
        max_s_err = max(max_s_err, abs(abs(1.0 + 2j * P11) - 1.0))
        max_2b = max(max_2b, abs(T00.imag + nd["rho"].real * abs(T00) ** 2) / max(abs(T00), 1e-12))
    assert max_s_err < 5e-6 and max_2b < 5e-4

    E_opt = 1300.0; E_c = E_opt + 0.25j; s_c = E_c ** 2
    q_on = sqrt((E_opt ** 2 - (MN_PHYS + MPI_PHYS) ** 2) * (E_opt ** 2 - (MN_PHYS - MPI_PHYS) ** 2) / (4 * E_opt ** 2))
    q2m = sqrt((E_opt ** 2 - (MN_PHYS + 2 * MPI_PHYS) ** 2) * (E_opt ** 2 - MN_PHYS ** 2) / (4 * E_opt ** 2))
    q3m = sqrt((E_opt ** 2 - (MN_PHYS + 2 * MPI_PHYS) ** 2) * (E_opt ** 2 - (MN_PHYS - 2 * MPI_PHYS) ** 2) / (4 * E_opt ** 2))
    def _sr(ed, ns_):
        qs, dqs = [], []
        for a, b, n in zip(ed[:-1], ed[1:], ns_):
            x, w = roots_legendre(n); qs.append(0.5 * (b - a) * x + 0.5 * (a + b)); dqs.append(0.5 * (b - a) * w)
        return np.concatenate(qs), np.concatenate(dqs)
    q1g, dq1g = _sr([0.0, q_on - 25, q_on - 3, q_on + 3, q_on + 25, LAM_END], [8, 12, 24, 12, 14])
    q2g, dq2g = _sr([0.0, q2m, LAM_END], [18, 14]); q3g, dq3g = _sr([0.0, q3m, LAM_END], [18, 14])
    q1r = np.concatenate([[q_on], q1g]); N1, N2, N3 = len(q1r), len(q2g), len(q3g); Nt = N1 + N2 + N3
    i1, i2, i3 = slice(0, N1), slice(N1, N1 + N2), slice(N1 + N2, Nt)
    B11, B21, B31, B22, B32 = build_B_blocks(E_c, q1r, q2g, q3g, MN_PHYS, MPI_PHYS, F_NNPI_PHYS, f_ND_P)
    Bf = np.zeros((Nt, Nt), dtype=complex)
    Bf[i1, i1] = B11; Bf[i2, i1] = B21; Bf[i1, i2] = B21.T; Bf[i3, i1] = B31; Bf[i1, i3] = B31.T; Bf[i2, i2] = B22; Bf[i3, i2] = B32; Bf[i2, i3] = B32.T
    Eb = np.zeros((Nt, 3), dtype=complex)
    Eb[i1, 0] = gamma1_vertex(s_c, q1r, MN_PHYS, MPI_PHYS); Eb[i2, 1] = gamma2_bare(q2g, MPI_PHYS) * sqrt(6 * pi); Eb[i3, 2] = gamma3_bare(q3g) * sqrt(4 * pi) / 1000.0
    Vm = Bf + Eb @ build_C3_u(s_c, P_TRUE, m_R=MR_BASE, model_kind="bare4", rc=RC_TRUE) @ Eb.T
    W = np.zeros(Nt, dtype=complex)
    Eq1, wq1 = np.sqrt(MN_PHYS ** 2 + q1g ** 2), np.sqrt(MPI_PHYS ** 2 + q1g ** 2)
    W[1:N1] = (q1g ** 2 * dq1g / (2 * pi) ** 3) * ((Eq1 + wq1) / (2 * Eq1 * wq1)) * (2 * MN_PHYS / (s_c - (Eq1 + wq1) ** 2))
    wq2 = np.sqrt(MPI_PHYS ** 2 + q2g ** 2); W[N1:N1 + N2] = (q2g ** 2 * dq2g / (2 * pi) ** 3) * (1.0 / (2 * wq2)) * t2p_P((E_c - wq2) ** 2 - q2g ** 2)
    Eq3 = np.sqrt(MN_PHYS ** 2 + q3g ** 2); W[N1 + N2:] = (q3g ** 2 * dq3g / (2 * pi) ** 3) * (MN_PHYS / Eq3) * T_pipi_vec((E_c - Eq3) ** 2 - q3g ** 2)
    T_r = np.linalg.solve(np.eye(Nt) - Vm * W[None, :], Vm)
    t0c = T_r[:, 0]; u0c = np.zeros(Nt, dtype=complex); u0c[0] = 1.0; u0c += W * t0c
    f2b = float(np.sum(np.abs(t0c[1:N1]) ** 2 * W[1:N1].imag))
    fD = float(np.sum(np.abs(t0c[N1:N1 + N2]) ** 2 * W[N1:N1 + N2].imag))
    fS = float(np.sum(np.abs(t0c[N1 + N2:]) ** 2 * W[N1 + N2:].imag))
    fO = float(np.real(u0c.conj() @ ((Vm - Vm.conj().T) / 2j) @ u0c))
    opt_rel = abs(T_r[0, 0].imag - (f2b + fD + fS + fO)) / abs(T_r[0, 0].imag)
    assert opt_rel < 1e-12
    print(f"  [PASS] Nucleon renorm: T11/T_phys={rat_N:.5f}; 2b-unitarity |1-|S||={max_s_err:.2e}, rel={max_2b:.2e}")
    print(f"  [PASS] Coupled 2+3 optical theorem at E=1300 MeV: rel err={opt_rel:.2e} (2b={f2b/T_r[0,0].imag:.3f}, piD={fD/T_r[0,0].imag:.3f}, sigN={fS/T_r[0,0].imag:.3f}, OPE={fO/T_r[0,0].imag:.3f})")

    # 4e. Exact decoupling checks: 2-body RGL Luescher QC2 and pure 3-body QC3
    L_dec = 4.4; L_Md = L_dec / HC
    vc_2b = build_volume_cache(L_dec, 920.0, 1352.0, MN_PHYS, MPI_PHYS, F_NNPI_PHYS, f_ND_P, mb_D_P, sdu_P,
                               couple_23=False, include_ope=False, include_ch2=False, include_ch3=False, dE_step=6.0)
    def _sig2b(Ev):
        xg, wg = roots_legendre(48); u = 0.5 * (xg + 1.0); du = 0.5 * wg
        q = LAM_END * u - 50.0j * np.sin(pi * u); dq = (LAM_END - 50.0j * pi * np.cos(pi * u)) * du
        s = Ev ** 2; v1 = gamma1_vertex(s, q, MN_PHYS, MPI_PHYS)
        Eq, wq = np.sqrt(MN_PHYS ** 2 + q ** 2), np.sqrt(MPI_PHYS ** 2 + q ** 2)
        return np.sum((q ** 2 * dq / (2 * pi) ** 3) * (v1 ** 2) * ((Eq + wq) / (2 * Eq * wq)) * (2 * MN_PHYS / (s - (Eq + wq) ** 2)))
    p_2b = np.array([P_TRUE[0], 0.0, 0.0, P_TRUE[3]])
    def _s2(Ev):
        s = Ev ** 2; C0 = 2 * MR_BASE * (p_2b[0] ** 2) / (s - MR_BASE ** 2) + p_2b[3] / 1000.0
        sg = _sig2b(Ev).real; X = C0 / (1.0 - C0 * sg)
        return (1.0 + X * sg) ** 2, sg + sg * X * sg
    r2, S0 = _s2(MN_PHYS); _, Sp = _s2(MN_PHYS + 0.5); _, Sm = _s2(MN_PHYS - 0.5)
    x3_2b = 1.0 / (r2 + (F_NNPI_PHYS ** 2) * (Sp - Sm))
    rc_2b = (x3_2b, MN_PHYS ** 2 - 2 * MN_PHYS * x3_2b * (F_NNPI_PHYS ** 2) * S0)
    lvls_2b = find_fv_roots_u(vc_2b, p_2b, rc_2b, m_R=MR_BASE)
    def luescher_eq(Et):
        st = Et ** 2
        C11 = 2 * MR_BASE * (p_2b[0] ** 2) / (st - MR_BASE ** 2) + p_2b[3] / 1000.0 + 2 * MN_PHYS * rc_2b[0] * (F_NNPI_PHYS ** 2) / (st - rc_2b[1])
        qo = sqrt((st - (MN_PHYS + MPI_PHYS) ** 2) * (st - (MN_PHYS - MPI_PHYS) ** 2) / (4 * st))
        u2 = (L_Md * qo / (2 * pi)) ** 2
        Z00 = float(np.real(rgl_zeta_all(0, [0, 0, 0], 1.0, u2)[(0, 0)]))
        return 1.0 - C11 * (_sig2b(Et).real - (MN_PHYS * qo / (16 * pi ** 2 * Et)) * (gamma1_vertex(st, qo, MN_PHYS, MPI_PHYS).real ** 2) * Z00 / (pi ** 1.5 * sqrt(u2)))
    E_lu = brentq(luescher_eq, 1200.0, 1290.0)
    assert abs(lvls_2b[-1] - E_lu) < 1.5
    vc_3b = build_volume_cache(L_dec, 1100.0, 1352.0, MN_PHYS, MPI_PHYS, F_NNPI_PHYS, f_ND_P, mb_D_P, sdu_P, dE_step=6.0)
    lvls_3b = find_fv_roots_u(vc_3b, np.array([0.0, P_TRUE[1], P_TRUE[2], 0.0]), rc=None, m_R=MR_BASE)
    assert len(lvls_3b) >= 1 and 1190.0 < lvls_3b[0] < 1220.0
    print(f"  [PASS] Decoupling to 2-body RGL Luescher QC2 (L=4.4 fm): FVU={lvls_2b[-1]:.3f} vs Luescher={E_lu:.3f} MeV (diff={abs(lvls_2b[-1]-E_lu):.3f} MeV)")
    print(f"  [PASS] Decoupling to pure 3-body QC3 (Npi off, L=4.4 fm): {[round(x, 2) for x in lvls_3b]} MeV | Module 4: {time.time()-t4:.2f} s")
    return P_TRUE, RC_TRUE, nds_MN, f_ND_P, mb_D_P, t2p_P, sdu_P


# =============================================================================
# MODULE 5: APP B1 (REAL LANG ET AL.) & APP B2 (SYNTHETIC CLS-D200 CLOSURE/UQ)
# =============================================================================
def run_module_5(P_TRUE, RC_TRUE, nds_MN_phys, f_ND_P, mb_D_P, t2p_P, sdu_P):
    t5 = time.time()
    print("\n" + "=" * 78)
    print("MODULE 5: App B1 (Real Lang 1610.01422) & App B2 (Synthetic CLS-D200 Closure)")
    print("=" * 78)

    # 5A. Real Lang et al. (arXiv:1610.01422, Table III) zero-free-parameter confrontation
    MN_L, MPI_L, L_L = 969.0, 164.4, 2.902
    f_ND_L, mb_L, t2p_L, sdu_L = make_delta_isobar(MN_L, MPI_L, 1216.7, -46.0)
    nds_MN_L = [precompute_ivu_node(MN_L + d, MN_L, MPI_L, F_NNPI_PHYS, f_ND_L, t2p_L) for d in (0.0, 0.5, -0.5)]
    rc_L = renorm_N_u(nds_MN_L, P_TRUE, m_R=MR_BASE, model_kind="bare4")
    vc_L_full = build_volume_cache(L_L, 920.0, 1650.0, MN_L, MPI_L, F_NNPI_PHYS, f_ND_L, mb_L, sdu_L, dE_step=6.0)
    vc_L_noD  = build_volume_cache(L_L, 920.0, 1650.0, MN_L, MPI_L, F_NNPI_PHYS, f_ND_L, mb_L, sdu_L, include_ch2=False, dE_step=6.0)
    vc_L_2b   = build_volume_cache(L_L, 920.0, 1650.0, MN_L, MPI_L, F_NNPI_PHYS, f_ND_L, mb_L, sdu_L, couple_23=False, include_ch2=False, include_ch3=False, dE_step=6.0)
    l_full = find_fv_roots_u(vc_L_full, P_TRUE, rc_L, m_R=MR_BASE)
    l_noD  = find_fv_roots_u(vc_L_noD,  P_TRUE, rc_L, m_R=MR_BASE)
    l_2b   = find_fv_roots_u(vc_L_2b,   P_TRUE, rc_L, m_R=MR_BASE)
    obs_L, err_L = np.array([963.0, 1348.0, 1495.0]), np.array([12.0, 58.0, 42.0])
    chi2_L = float(np.sum(((obs_L - np.array(l_full[:3])) / err_L) ** 2))
    assert chi2_L < 8.0 and len(l_full) >= 3
    print("  --- Application B1: Real Lang et al. (1610.01422 Table III) Confrontation (L=2.902 fm, Mpi=164.4, MN=969 MeV) ---")
    print("    Observed Table III (<1650 MeV)       : [963(12), 1348(58), 1495(42)] MeV")
    print(f"    2-body Npi ONLY                      : {[round(x, 1) for x in l_2b]}")
    print(f"    Npi + sigma N (no pi Delta)          : {[round(x, 1) for x in l_noD]}")
    print(f"    FULL Coupled 2+3 (Npi+piDelta+sigmaN): {[round(x, 1) for x in l_full]}")
    print(f"    ZERO-FREE-PARAMETER chi2 (3 levels)  : chi2 = {chi2_L:.2f} (chi2/3 = {chi2_L/3:.2f}) [pure SAID WI08 input!]")

    # 5B. Physical-Point Fisher Bottleneck Diagnostic (M_pi=138.04 MeV, < Npipipi=1353 MeV)
    print("\n  --- Application B2a: Physical-Point Fisher Bottleneck Diagnostic (Mpi=138.04, < Npipipi=1353 MeV) ---")
    VOLS_P = [3.6, 4.1, 4.6, 5.1, 5.6, 6.4]
    VCS_PH = [build_volume_cache(L, 920.0, 1375.0, MN_PHYS, MPI_PHYS, F_NNPI_PHYS, f_ND_P, mb_D_P, sdu_P, dE_step=6.5) for L in VOLS_P]
    def _exc(vc, p, rc, mk="bare4", mR=MR_BASE, emin=1050.0, ecap=None):
        return [r for r in find_fv_roots_u(vc, p, rc, m_R=mR, model_kind=mk)
                if r >= emin and (ecap is None or r <= ecap) and all(abs(r - pl) >= 0.40 for pl in vc["poles"])]
    spec_ph = [_exc(vc, P_TRUE, RC_TRUE, ecap=1348.0) for vc in VCS_PH]
    cnt_ph = [len(s) for s in spec_ph]; N_ph = sum(cnt_ph)
    J_ph = np.zeros((N_ph, 4))
    for j in range(4):
        dp = np.zeros(4); dp[j] = 1e-3
        rcp = renorm_N_u(nds_MN_phys, P_TRUE + dp, m_R=MR_BASE); rcm = renorm_N_u(nds_MN_phys, P_TRUE - dp, m_R=MR_BASE)
        yp = np.concatenate([_exc(vc, P_TRUE + dp, rcp)[:c] for vc, c in zip(VCS_PH, cnt_ph)])
        ym = np.concatenate([_exc(vc, P_TRUE - dp, rcm)[:c] for vc, c in zip(VCS_PH, cnt_ph)])
        J_ph[:, j] = (yp - ym) / 2e-3
    sv_ph = np.linalg.svd(J_ph, compute_uv=False)
    print(f"    6-vol (<1348 MeV, {N_ph} excited levels) Jacobian singular values: {np.round(sv_ph, 3)} MeV/unit")
    print(f"    -> Smallest s_4 = {sv_ph[-1]:.3f} MeV/unit quantifies the physical-point Npipipi=1353 MeV lever-arm cliff!")

    # 5C. Explicitly SYNTHETIC CLS-D200 Multi-Volume Closure Benchmark (M_pi=200, M_N=980, < Npipipi=1580 MeV)
    print("\n  --- Application B2b: SYNTHETIC CLS-D200 Multi-Volume Closure Benchmark (Mpi=200, MN=980 MeV) ---")
    MN_2, MPI_2 = 980.0, 200.0
    F_NN_2 = F_NNPI_PHYS * (MPI_2 / MPI_PHYS)
    f_ND_2, mb_2, t2p_2, sdu_2 = make_delta_isobar(MN_2, MPI_2, 1252.0, -22.0, sec_angle=0.75)
    nds_MN_2 = [precompute_ivu_node(MN_2 + d, MN_2, MPI_2, F_NN_2, f_ND_2, t2p_2) for d in (0.0, 0.5, -0.5)]
    RC_2 = renorm_N_u(nds_MN_2, P_TRUE, m_R=MR_BASE, model_kind="bare4")

    C1_2, C2_2, C3_2 = (20 - 190j, 520 - 190j), (20 - 190j, 520 - 190j), (100 - 190j, 540 - 190j)
    C1_2_ALT, C2_2_ALT, C3_2_ALT = (30 - 170j, 500 - 170j), (30 - 170j, 500 - 170j), (110 - 170j, 520 - 170j)
    PTS_SPM_2 = [1465 - 28j, 1475 - 35j, 1485 - 32j, 1492 - 42j, 1498 - 30j, 1480 - 48j,
                 1488 - 54j, 1495 - 50j, 1470 - 42j, 1505 - 38j, 1482 - 24j, 1512 - 30j]

    def extract_200(params, rc, mk="bare4", mR=MR_BASE, Lam=1060.0, Lpp=1300.0, fND=f_ND_2, t2p=t2p_2,
                    c1_use=C1_2, c2_use=C2_2, c3_use=C3_2, spm_nodes=None, init_R=(1449.0, -72.0)):
        get_nd = lambda z: precompute_ivu_node(z, MN_2, MPI_2, F_NN_2, fND, t2p, Lam=Lam, Lam_pipi=Lpp, c1=c1_use, c2=c2_use, c3=c3_use, n_pts=24)
        sol = root(lambda xy: (lambda d: [d.real, d.imag])(np.linalg.det(eval_ivu_u(get_nd(xy[0] + 1j * xy[1]), params, m_R=mR, model_kind=mk, rc=rc)[3])), list(init_R), tol=1e-9)
        ER = sol.x[0] + 1j * sol.x[1]
        detR = abs(np.linalg.det(eval_ivu_u(get_nd(ER), params, m_R=mR, model_kind=mk, rc=rc)[3]))
        assert detR < 1e-8, f"SMC root failed: det={detR:.2e} at {ER}"
        r_c, n_c = 0.1, 8; Tr0, Trc = 0.0j, None
        for k in range(n_c):
            dE = r_c * np.exp(2j * pi * k / n_c); nd = get_nd(ER + dE)
            T00, _, X3, _ = eval_ivu_u(nd, params, m_R=mR, model_kind=mk, rc=rc)
            Tc = nd["T_B_col0"] + nd["Phi"] @ (X3 @ nd["Phi_row0"])
            Trc = np.zeros_like(Tc) if Trc is None else Trc
            Tr0 += (dE / n_c) * T00; Trc += (dE / n_c) * Tc
        ndR = get_nd(ER); r_pdg = ndR["rho"] * Tr0; g1 = np.sqrt(Tr0)
        N1, N2 = ndR["N1"], ndR["N2"]
        g2_100 = np.polyval(np.polyfit(ndR["q2"][:6] ** 2, (Trc[N1:N1 + N2] / g1)[:6] / ndR["q2"][:6], 2), 100.0 ** 2) * 100.0
        g3_100 = np.polyval(np.polyfit(ndR["q3"][:6] ** 2, (Trc[N1 + N2:] / g1)[:6], 2), 100.0 ** 2)
        if spm_nodes is None: spm_nodes = [get_nd(z) for z in PTS_SPM_2]
        fs = np.array([eval_ivu_u(nd, params, m_R=mR, model_kind=mk, rc=rc)[1] for nd in spm_nodes], dtype=complex)
        zs = np.array(PTS_SPM_2, dtype=complex)
        s12, s10a, s10b = _spm_builder(zs, fs), _spm_builder(zs[:10], fs[:10]), _spm_builder(zs[2:], fs[2:])
        bp, bsp = None, 1e9
        for sd in [(ER.real, ER.imag), (1449.0, -72.0), (1470.0, -65.0)]:
            r12 = root(lambda xy: (lambda v: [v.real, v.imag])(1.0 / s12(xy[0] + 1j * xy[1])), list(sd))
            p12 = r12.x[0] + 1j * r12.x[1]
            if not (1390.0 < p12.real < 1560.0 and -130.0 < p12.imag < -25.0): continue
            ra = root(lambda xy: (lambda v: [v.real, v.imag])(1.0 / s10a(xy[0] + 1j * xy[1])), [p12.real, p12.imag])
            rb = root(lambda xy: (lambda v: [v.real, v.imag])(1.0 / s10b(xy[0] + 1j * xy[1])), [p12.real, p12.imag])
            sp = max(abs(p12 - (ra.x[0] + 1j * ra.x[1])), abs(p12 - (rb.x[0] + 1j * rb.x[1])))
            if sp < bsp: bsp = sp; bp = p12
        return ER, (bp if bp is not None else ER), abs(r_pdg), float(np.degrees(np.angle(r_pdg))), abs(g2_100), abs(g3_100) * 1000.0

    SPM2_P1 = [precompute_ivu_node(z, MN_2, MPI_2, F_NN_2, f_ND_2, t2p_2, c1=C1_2, c2=C2_2, c3=C3_2) for z in PTS_SPM_2]
    TR2 = extract_200(P_TRUE, RC_2, spm_nodes=SPM2_P1)
    TR2_alt = extract_200(P_TRUE, RC_2, c1_use=C1_2_ALT, c2_use=C2_2_ALT, c3_use=C3_2_ALT, spm_nodes=SPM2_P1)
    smc_inv = abs(TR2[0] - TR2_alt[0]); spm_chk = abs(TR2[0] - TR2[1])
    assert smc_inv < 0.1 and spm_chk < 0.3
    print("    TRUTH (CLS-D200 synthetic benchmark, Sheet II_Npi,II_piD,II_sigN):")
    print(f"      R (SMC)  = {TR2[0].real:.2f}{TR2[0].imag:+.2f}i MeV (Cauchy contour inv = {smc_inv:.4f} MeV)")
    print(f"      R (SPM)  = {TR2[1].real:.2f}{TR2[1].imag:+.2f}i MeV (independent SMC-SPM diff = {spm_chk:.4f} MeV)")
    print(f"      Residues = |r_Npi| = {TR2[2]:.2f} MeV (th={TR2[3]:+.1f} deg) | |g_piD(100)| = {TR2[4]:.2f}, |g_sigN(100)| = {TR2[5]:.2f}e-3")

    VOLS_2 = [3.2, 3.8, 4.4, 5.0]
    VCS2_P1 = [build_volume_cache(L, 940.0, 1605.0, MN_2, MPI_2, F_NN_2, f_ND_2, mb_2, sdu_2, Lam=1060.0, Lam_pipi=1300.0, dE_step=6.5) for L in VOLS_2]
    spec2 = [_exc(vc, P_TRUE, RC_2, emin=1100.0, ecap=1560.0) for vc in VCS2_P1]
    cnt2 = [len(s) for s in spec2]; y0_2 = np.concatenate(spec2); N2_obs = len(y0_2)
    for L, s_v in zip(VOLS_2, spec2):
        print(f"    L={L:.1f} fm (Mpi*L={MPI_2*L/HC:.2f}): exc({len(s_v)}) = {[round(x, 2) for x in s_v]}")

    J2 = np.zeros((N2_obs, 4))
    for j in range(4):
        dp = np.zeros(4); dp[j] = 1e-3
        rcp = renorm_N_u(nds_MN_2, P_TRUE + dp, m_R=MR_BASE); rcm = renorm_N_u(nds_MN_2, P_TRUE - dp, m_R=MR_BASE)
        yp = np.concatenate([_exc(vc, P_TRUE + dp, rcp, emin=1100.0)[:c] for vc, c in zip(VCS2_P1, cnt2)])
        ym = np.concatenate([_exc(vc, P_TRUE - dp, rcm, emin=1100.0)[:c] for vc, c in zip(VCS2_P1, cnt2)])
        J2[:, j] = (yp - ym) / 2e-3
    sv2 = np.linalg.svd(J2, compute_uv=False)
    assert sv2[-1] > 4.0 * sv_ph[-1]
    print(f"    CLS-D200 Jacobian singular values ({N2_obs} levels <1560 MeV): {np.round(sv2, 3)} ({sv2[-1]/sv_ph[-1]:.1f}x better conditioned!)")

    VCS2_P2 = [build_volume_cache(L, 940.0, 1605.0, MN_2, MPI_2, F_NN_2, f_ND_2, mb_2, sdu_2, Lam=1200.0, Lam_pipi=1300.0, dE_step=6.5) for L in VOLS_2]
    nds_MN2_P2 = [precompute_ivu_node(MN_2 + d, MN_2, MPI_2, F_NN_2, f_ND_2, t2p_2, Lam=1200.0, Lam_pipi=1300.0) for d in (0.0, 0.5, -0.5)]
    SPM2_P2 = [precompute_ivu_node(z, MN_2, MPI_2, F_NN_2, f_ND_2, t2p_2, Lam=1200.0, Lam_pipi=1300.0, c1=C1_2, c2=C2_2, c3=C3_2) for z in PTS_SPM_2]

    f_ND_P5, mb_P5, t2p_P5, sdu_P5 = make_delta_isobar(MN_2, MPI_2, 1253.0, -21.5, sec_angle=0.75)
    VCS2_P5 = [build_volume_cache(L, 940.0, 1605.0, MN_2, MPI_2, F_NN_2, f_ND_P5, mb_P5, sdu_P5, Lam=1060.0, Lam_pipi=1150.0, dE_step=6.5) for L in VOLS_2]
    nds_MN2_P5 = [precompute_ivu_node(MN_2 + d, MN_2, MPI_2, F_NN_2, f_ND_P5, t2p_P5, Lam=1060.0, Lam_pipi=1150.0) for d in (0.0, 0.5, -0.5)]
    SPM2_P5 = [precompute_ivu_node(z, MN_2, MPI_2, F_NN_2, f_ND_P5, t2p_P5, Lam=1060.0, Lam_pipi=1150.0, c1=C1_2, c2=C2_2, c3=C3_2) for z in PTS_SPM_2]

    SIG_E = 4.0
    COV2 = block_diag(*[(SIG_E ** 2) * (0.35 * np.ones((c, c)) + 0.65 * np.eye(c)) for c in cnt2])
    COV2_INV = np.linalg.inv(COV2); L2_CH = cholesky(COV2, lower=True); L2_INV = np.linalg.inv(L2_CH)
    rng2 = np.random.default_rng(20261490)
    y_bench = y0_2 + L2_CH @ rng2.standard_normal(N2_obs)
    fdyn = sqrt(1000.0 * 2.0 * MR_BASE / (MR_BASE ** 2 - 1475.0 ** 2))
    x0_P4 = np.array([P_TRUE[0] * fdyn, P_TRUE[1] * fdyn, P_TRUE[2] * fdyn, P_TRUE[3]])

    MODELS = [
        ("P1_Ref2000",   VCS2_P1, nds_MN_2,   SPM2_P1, "bare4", 2000.0, 1060.0, 1300.0, f_ND_2,  t2p_2,  P_TRUE.copy()),
        ("P2_Fit2_1778", VCS2_P2, nds_MN2_P2, SPM2_P2, "bare4", 1778.0, 1200.0, 1300.0, f_ND_2,  t2p_2,  P_TRUE * np.array([0.85, 0.85, 0.85, 0.9])),
        ("P3_Heavy2200", VCS2_P1, nds_MN_2,   SPM2_P1, "bare4", 2200.0, 1060.0, 1300.0, f_ND_2,  t2p_2,  P_TRUE * np.array([1.12, 1.12, 1.12, 1.0])),
        ("P4_NoBareR",   VCS2_P1, nds_MN_2,   SPM2_P1, "dyn4",  2000.0, 1060.0, 1300.0, f_ND_2,  t2p_2,  x0_P4),
        ("P5_AltIsobar", VCS2_P5, nds_MN2_P5, SPM2_P5, "bare4", 2000.0, 1060.0, 1150.0, f_ND_P5, t2p_P5, P_TRUE.copy()),
    ]

    def fit_m(ms, yt, prior=25.0):
        _, vcs, ndm, _, mk, mR, _, _, _, _, x0 = ms
        lb, ub = np.full(4, -15.0), np.full(4, 15.0)
        def rf(x):
            rc = renorm_N_u(ndm, x, m_R=mR, model_kind=mk)
            if rc[0] <= 0.15 or rc[0] > 4.0 or rc[1] < 0.4 * MN_2 ** 2:
                return np.full(N2_obs + (4 if prior else 0), 1e3)
            pr = []
            for vc, c in zip(vcs, cnt2):
                rs = _exc(vc, x, rc, mk=mk, mR=mR, emin=1100.0)
                if len(rs) < c: return np.full(N2_obs + (4 if prior else 0), 1e3)
                pr.extend(rs[:c])
            w = L2_INV @ (np.array(pr) - yt)
            return np.concatenate([w, x / prior]) if prior else w
        opt = least_squares(rf, np.clip(x0, lb + 1e-4, ub - 1e-4), bounds=(lb, ub), method="trf", ftol=1e-7, xtol=1e-7, max_nfev=180)
        rcf = renorm_N_u(ndm, opt.x, m_R=mR, model_kind=mk)
        pr = [r for vc, c in zip(vcs, cnt2) for r in _exc(vc, opt.x, rcf, mk=mk, mR=mR, emin=1100.0)[:c]]
        d = np.array(pr) - yt
        return opt.x, rcf, float(d @ COV2_INV @ d)

    print("\n    [Noiseless Synthetic Closure Test Across All 5 Parametrizations P1..P5]")
    for ms in MODELS:
        xf, rcf, c2 = fit_m(ms, y0_2, prior=None)
        ER, ERs, rm, rd, g2, g3 = extract_200(xf, rcf, mk=ms[4], mR=ms[5], Lam=ms[6], Lpp=ms[7], fND=ms[8], t2p=ms[9], spm_nodes=ms[3], init_R=(TR2[0].real, TR2[0].imag))
        print(f"      {ms[0]:12s}: chi2={c2:5.2f} | R_SMC={ER.real:6.1f}{ER.imag:+6.1f}i | R_SPM={ERs.real:6.1f}{ERs.imag:+6.1f}i | |r|={rm:5.1f} ({rd:+6.1f} deg) | g2={g2:5.1f}, g3={g3:.2f}")
        if ms[0] != "P5_AltIsobar":
            assert c2 < 1.5 and abs(ER - TR2[0]) < 15.0

    print(f"\n    [Correlated Synthetic Benchmark Fit: sigma_E={SIG_E:.1f} MeV, rho=0.35, P1..P5 + AIC]")
    res_b = []
    for ms in MODELS:
        xf, rcf, c2 = fit_m(ms, y_bench, prior=25.0)
        ER, ERs, rm, rd, g2, g3 = extract_200(xf, rcf, mk=ms[4], mR=ms[5], Lam=ms[6], Lpp=ms[7], fND=ms[8], t2p=ms[9], spm_nodes=ms[3], init_R=(TR2[0].real, TR2[0].imag))
        aic = c2 + 8.0
        res_b.append((ms[0], c2, aic, ER, ERs, rm, rd, g2, g3))
        print(f"      {ms[0]:12s}: chi2={c2:5.2f} (AIC={aic:5.2f}) | R_SMC={ER.real:6.1f}{ER.imag:+6.1f}i | R_SPM={ERs.real:6.1f}{ERs.imag:+6.1f}i | |r|={rm:5.1f} ({rd:+6.1f} deg) | g2={g2:5.1f}, g3={g3:.2f}")

    # 5x5 Chebyshev Sheet-II interpolator on pole-clearing holomorphic box for 50-sample bootstrap
    re_c, im_c, rx, ry = TR2[0].real, TR2[0].imag, 26.0, 20.0
    cx = np.cos(pi * (2 * np.arange(5) + 1) / 10.0)
    xs, ys = re_c + rx * cx, im_c + ry * cx
    GB_g = np.zeros((5, 5, 3, 3), dtype=complex); TB0_g = np.zeros((5, 5), dtype=complex)
    Phi0_g = np.zeros((5, 5, 3), dtype=complex); rho_g = np.zeros((5, 5), dtype=complex)
    for i, x in enumerate(xs):
        for j, y in enumerate(ys):
            nd = precompute_ivu_node(x + 1j * y, MN_2, MPI_2, F_NN_2, f_ND_2, t2p_2, c1=C1_2, c2=C2_2, c3=C3_2)
            GB_g[i, j], TB0_g[i, j], Phi0_g[i, j], rho_g[i, j] = nd["G_B"], nd["T_B_00"], nd["Phi_row0"], nd["rho"]
    Tinv = np.linalg.inv(np.cos(np.outer(np.arange(5), np.arccos(cx))).T)
    cGB = np.einsum("ai,bj,ij...->ab...", Tinv, Tinv, GB_g)
    cTB0 = np.einsum("ai,bj,ij...->ab...", Tinv, Tinv, TB0_g)
    cPhi0 = np.einsum("ai,bj,ij...->ab...", Tinv, Tinv, Phi0_g)
    cRho = np.einsum("ai,bj,ij...->ab...", Tinv, Tinv, rho_g)

    def interp_s2(z):
        u, v = (z.real - re_c) / rx, (z.imag - im_c) / ry
        Tu = np.array([1.0, u, 2 * u * u - 1, 4 * u ** 3 - 3 * u, 8 * u ** 4 - 8 * u * u + 1])
        Tv = np.array([1.0, v, 2 * v * v - 1, 4 * v ** 3 - 3 * v, 8 * v ** 4 - 8 * v * v + 1])
        w = np.outer(Tu, Tv)
        return (np.einsum("ab,abij->ij", w, cGB), complex(np.sum(w * cTB0)),
                np.einsum("ab,abi->i", w, cPhi0), complex(np.sum(w * cRho)))

    def fast_pr(p, rc):
        sol = root(lambda xy: (lambda d: [d.real, d.imag])(np.linalg.det(np.eye(3, dtype=complex) - build_C3_u((xy[0] + 1j * xy[1]) ** 2, p, m_R=MR_BASE, model_kind="bare4", rc=rc, MN=MN_2, f_NN=F_NN_2) @ interp_s2(xy[0] + 1j * xy[1])[0])), [re_c, im_c], tol=1e-9)
        ER = sol.x[0] + 1j * sol.x[1]
        Tr = 0.0j
        for k in range(8):
            dE = 0.1 * np.exp(2j * pi * k / 8); z = ER + dE
            GB, TB0, Ph0, _ = interp_s2(z)
            C = build_C3_u(z ** 2, p, m_R=MR_BASE, model_kind="bare4", rc=rc, MN=MN_2, f_NN=F_NN_2)
            Tr += (dE / 8) * (TB0 + Ph0 @ np.linalg.solve(np.eye(3, dtype=complex) - C @ GB, C) @ Ph0)
        rp = interp_s2(ER)[3] * Tr
        return ER, abs(rp), float(np.degrees(np.angle(rp)))

    p_off = P_TRUE * np.array([1.03, 0.97, 1.03, 0.97]); rc_off = renorm_N_u(nds_MN_2, p_off, m_R=MR_BASE, model_kind="bare4")
    TR_off = extract_200(p_off, rc_off, spm_nodes=SPM2_P1, init_R=(TR2[0].real, TR2[0].imag))
    ER_off, rm_off, _ = fast_pr(p_off, rc_off)
    assert abs(ER_off - TR_off[0]) < 0.05 and abs(rm_off - TR_off[2]) < 0.15
    print(f"    [PASS] 5x5 Sheet-II Chebyshev off-node check (shift={abs(TR_off[0]-TR2[0]):.1f} MeV): dR={abs(ER_off-TR_off[0]):.2e} MeV, d|r|={abs(rm_off-TR_off[2]):.2e} MeV")

    rng_b = np.random.default_rng(14902026)
    bR, brm, brd = [], [], []
    for _ in range(50):
        yb = y_bench + L2_CH @ rng_b.standard_normal(N2_obs)
        xb, rcb, c2b = fit_m(MODELS[0], yb, prior=25.0)
        if c2b > 60.0: continue
        ERb, rmb, rdb = fast_pr(xb, rcb)
        if 1390.0 < ERb.real < 1520.0 and -125.0 < ERb.imag < -30.0:
            bR.append(ERb); brm.append(rmb); brd.append(rdb)
    bR, brm, brd = np.array(bR), np.array(brm), np.array(brd)

    aics = np.array([x[2] for x in res_b])
    ws = np.exp(-0.5 * (aics - aics.min())); ws /= ws.sum()
    R_avg = sum(w * x[3] for w, x in zip(ws, res_b))
    Rs_avg = sum(w * x[4] for w, x in zip(ws, res_b))
    rm_avg = sum(w * x[5] for w, x in zip(ws, res_b))
    rd_avg = sum(w * x[6] for w, x in zip(ws, res_b))
    g2_avg = sum(w * x[7] for w, x in zip(ws, res_b))
    g3_avg = sum(w * x[8] for w, x in zip(ws, res_b))
    R_m_re = sqrt(sum(w * (x[3].real - R_avg.real) ** 2 for w, x in zip(ws, res_b)))
    R_m_im = sqrt(sum(w * (x[3].imag - R_avg.imag) ** 2 for w, x in zip(ws, res_b)))
    rm_m = sqrt(sum(w * (x[5] - rm_avg) ** 2 for w, x in zip(ws, res_b)))
    rd_m = sqrt(sum(w * (x[6] - rd_avg) ** 2 for w, x in zip(ws, res_b)))

    tot_re = sqrt(np.std(bR.real) ** 2 + R_m_re ** 2)
    tot_im = sqrt(np.std(bR.imag) ** 2 + R_m_im ** 2)
    assert abs(R_avg.real - TR2[0].real) < 2.5 * tot_re and abs(R_avg.imag - TR2[0].imag) < 2.5 * tot_im
    print(f"\n    [UQ] SYNTHETIC CLS-D200 Error Budget (N_boot={len(bR)}/50, AIC weights={np.round(ws, 3)}):")
    print(f"         Re(E_R)  = {R_avg.real:6.1f} +- {np.std(bR.real):4.1f}_stat +- {R_m_re:3.1f}_mod MeV  (TRUTH = {TR2[0].real:.1f} MeV, pull={(R_avg.real-TR2[0].real)/tot_re:+.2f} sigma)")
    print(f"         Im(E_R)  = {R_avg.imag:6.1f} +- {np.std(bR.imag):4.1f}_stat +- {R_m_im:3.1f}_mod MeV  (TRUTH = {TR2[0].imag:.1f} MeV, pull={(R_avg.imag-TR2[0].imag)/tot_im:+.2f} sigma)")
    print(f"         R_SPM    = {Rs_avg.real:6.1f}{Rs_avg.imag:+6.1f}i MeV                  (TRUTH = {TR2[1].real:.1f}{TR2[1].imag:+.1f}i MeV)")
    print(f"         |r_Npi|  = {rm_avg:6.1f} +- {np.std(brm):4.1f}_stat +- {rm_m:3.1f}_mod MeV  (TRUTH = {TR2[2]:.1f} MeV)")
    print(f"         th_Npi   = {rd_avg:+6.1f} +- {np.std(brd):4.1f}_stat +- {rd_m:3.1f}_mod deg  (TRUTH = {TR2[3]:+.1f} deg)")
    print(f"         3b coupl = |g_piD(100)|={g2_avg:.1f} (TRUTH {TR2[4]:.1f}), |g_sigN(100)|={g3_avg:.2f}e-3 (TRUTH {TR2[5]:.2f}e-3)")
    print(f"  Module 5 elapsed: {time.time() - t5:.2f} s")


if __name__ == "__main__":
    p_all, k22_p = run_module_1()
    run_module_2(p_all, k22_p)
    run_module_3()
    m4 = run_module_4()
    run_module_5(*m4)
    print("\n" + "=" * 78)
    print(f"ALL 5 MODULES PASSED! Total verification runtime: {time.time() - T_GLOBAL:.2f} s")
    print("=" * 78)
