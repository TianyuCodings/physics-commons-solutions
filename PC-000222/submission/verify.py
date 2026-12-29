#!/usr/bin/env python3
"""
Verification suite for PC-000222 (Direct Detection of the Cosmic Neutrino Background).
Self-contained (Python 3 stdlib + numpy + scipy only; no network calls).
Reproduces every theorem check, Falk-Bruch/DLS equivalence check, anharmonic
counterexample to general phonon softening, restricted harmonic-bond softening check,
numerical bound, phase-diagram table, isotope matrix, and non-capture benchmark
reported in SOLUTION.md and CHANGES.md.
"""
import time
import numpy as np
from scipy.optimize import brentq, minimize_scalar
from scipy.integrate import quad
from scipy.special import roots_legendre, jn_zeros
from scipy.linalg import eigh, eigh_tridiagonal
from numpy.polynomial.hermite import hermgauss

t_start = time.time()

# ==============================================================================
# 0. FUNDAMENTAL CONSTANTS (CODATA 2022) & NuFIT 7.0 (arXiv:2612.27390)
# ==============================================================================
HBAR_C_EV_A   = 1973.269804       # eV * Angstrom
HBAR_C_EV_CM  = 1.973269804e-5    # eV * cm
HBAR_EV_S     = 6.582119569e-16   # eV * s
C_CM_S        = 2.99792458e10     # cm / s
K_B_EV_K      = 8.617333262e-5    # eV / K
M_E_EV        = 510998.95069      # eV
U_EV          = 931.49410372e6    # eV/c^2
N_A           = 6.02214076e23     # mol^-1
SEC_PER_YR    = 365.25 * 86400.0  # s/yr
FWHM_FACTOR   = np.sqrt(8.0 * np.log(2.0))  # 2.354820045...

# Standard LCDM CnuB parameters (T_CMB = 2.7255 K)
T_CMB_K       = 2.7255
T_NU_K        = (4.0 / 11.0)**(1.0 / 3.0) * T_CMB_K
T_NU_EV       = K_B_EV_K * T_NU_K
ZETA3         = 1.2020569031595942
N0_CM3        = (3.0 * ZETA3 / (4.0 * np.pi**2)) * (T_NU_EV / HBAR_C_EV_CM)**3
BETA_OVER_CAP = 1.0 / (np.pi**2 * N0_CM3 * (HBAR_C_EV_CM**3))  # eV^-3

# NuFIT 7.0 (Dec 2026, arXiv:2612.27390, Table 2 with ATM-tables)
NUFIT70 = {
    "NO": {"s12_sq": 0.3038, "s13_sq": 0.02237, "dm21_sq": 7.449e-5, "dm3l_sq": +2.506e-3},
    "IO": {"s12_sq": 0.3034, "s13_sq": 0.02244, "dm21_sq": 7.437e-5, "dm3l_sq": -2.505e-3},
}

def get_nu_masses_and_U(ordering, m0_eV):
    p = NUFIT70[ordering]
    c13_sq = 1.0 - p["s13_sq"]
    Usq = np.array([c13_sq * (1.0 - p["s12_sq"]), c13_sq * p["s12_sq"], p["s13_sq"]])
    if ordering == "NO":
        ms = np.array([m0_eV, np.sqrt(m0_eV**2 + p["dm21_sq"]), np.sqrt(m0_eV**2 + p["dm3l_sq"])])
    else:
        ms = np.array([np.sqrt(m0_eV**2 - p["dm3l_sq"] - p["dm21_sq"]), np.sqrt(m0_eV**2 - p["dm3l_sq"]), m0_eV])
    return ms, Usq

def clustering_factor(m_eV):
    # Calibrated to de Salas et al. (1706.09850), Mertsch et al. (1910.13388),
    # Zimmer, Correa & Ando (2306.16444), and Worku, Sabti & Kamionkowski (2410.08267)
    return 1.0 + 0.10 * (m_eV / 0.05)**2.1

# ==============================================================================
# 1. VERIFICATION OF THEOREMS 1A, 1B (FINITE-T BRACKET), FALK-BRUCH/DLS
#    EQUIVALENCE, HARMONIC-BOND SOFTENING, ANHARMONIC COUNTEREXAMPLE & MORSE
# ==============================================================================
print("=== SECTION 1: QUANTUM BROADENING THEOREMS & ANHARMONIC AUDIT ===")

# 1a. Verify algebraic convexity identity for v(x)=x coth x vs u(x)=coth x / x
xs = np.logspace(-2, 1.3, 10000)
c = 1.0 / np.tanh(xs)
s = 1.0 / np.sinh(xs)
vp = c - xs * s**2
vpp = 2.0 * s**2 * (xs * c - 1.0)
up = -(c + xs * s**2) / xs**2
upp = 2.0 * (c + xs * s**2 + xs**2 * s**2 * c) / xs**3
lhs = (vp * upp - vpp * up) * xs**3 / 2.0
rhs = (np.cosh(xs) * (0.5 * np.sinh(2.0 * xs) - xs) + 2.0 * xs**2 * np.sinh(xs)) / (np.sinh(xs)**3)
rel_err_conv = np.max(np.abs(lhs - rhs) / np.abs(rhs))
d2v_du2 = (vpp * up - vp * upp) / (up**3)
assert rel_err_conv < 1e-10, f"Convexity identity error: {rel_err_conv}"
assert np.all(d2v_du2 > 0.0), "Convexity violated!"
print(f"[PASS] Theorem 1B convexity identity max rel err = {rel_err_conv:.2e}; min d2v/du2 = {np.min(d2v_du2):.3e} > 0")

def exact_finiteT_lower_bound(var_x, M, kBT, hbar=1.0):
    target = 4.0 * M * kBT * var_x / (hbar**2)
    if target > 1e12:
        return M * kBT * (1.0 + 1.0 / (3.0 * target))
    if target < 1e-12:
        return (hbar**2) / (4.0 * var_x)
    lo = 1e-8
    while 1.0 / (np.tanh(lo) * lo) < target:
        lo /= 10.0
    hi = 100.0
    while (1.0 / np.tanh(hi)) / hi > target:
        hi *= 2.0
    x_star = brentq(lambda x: 1.0 / (np.tanh(x) * x) - target, lo, hi, xtol=1e-14)
    return M * kBT * x_star / np.tanh(x_star)

# Verify quantum-thermal crossover improvement of v(u) over max(1, 1/u) at u = 1:
x_u1 = brentq(lambda x: 1.0 / (x * np.tanh(x)) - 1.0, 0.1, 10.0, xtol=1e-15)
v_u1 = x_u1 / np.tanh(x_u1)
assert abs(x_u1 - 1.199678640257734) < 1e-12
assert abs(v_u1 - 1.4392288399) < 1e-9
print(f"[PASS] Theorem 1B lower bound at crossover u=1: x*={x_u1:.5f}, v(1)={v_u1:.5f} (+{(v_u1-1)*100:.2f}% in <p^2>, +{(np.sqrt(v_u1)-1)*100:.2f}% in sigma_E over max(1,1/u))")

# Verify exact algebraic equivalence between the classical Falk-Bruch (1969) /
# Roepstorff (1977) / Dyson-Lieb-Simon (1978) inequality b_A >= g_A Phi_FB(beta c_A / (4 g_A))
# (where Phi_FB(x tanh x) = tanh(x)/x) and the upper bound g_A <= b_A g(beta c_A / (4 b_A))
# (where g(y) = sqrt(y) coth(sqrt(y))).
def Phi_FB(z):
    if z < 1e-14:
        return 1.0
    r = brentq(lambda x: x * np.tanh(x) - z, 1e-12, max(10.0, z + 5.0), xtol=1e-14)
    return np.tanh(r) / r

max_fb_equiv_err = 0.0
for y in np.logspace(-3, 2.5, 40):
    # Fix b_A = 1, beta*c_A/4 = y => g_star = sqrt(y)*coth(sqrt(y))
    g_star = np.sqrt(y) / np.tanh(np.sqrt(y))
    # At g_A = g_star, check 1/g_star == Phi_FB(y / g_star)
    rhs_fb = Phi_FB(y / g_star)
    err_fb = abs((1.0 / g_star) - rhs_fb) / rhs_fb
    max_fb_equiv_err = max(max_fb_equiv_err, err_fb)
    # Also check strict monotonicity: g_A > g_star violates b_A >= g_A Phi_FB(y/g_A)
    g_hi = g_star * 1.01
    g_lo = g_star * 0.99
    assert g_hi * Phi_FB(y / g_hi) > 1.0 and g_lo * Phi_FB(y / g_lo) < 1.0
assert max_fb_equiv_err < 1e-12
print(f"[PASS] Falk-Bruch (1969) / DLS (1978) equivalence to Theorem 1B upper bound verified (max rel err = {max_fb_equiv_err:.2e})")

# 1b. Verify two-sided bracket on 5 single-particle potentials (hbar = M = 1)
def check_1d_potential(name, Vfunc, xmin, xmax, N=1200, Ts=(0.05, 0.5, 2.0), has_curv=True):
    x = np.linspace(xmin, xmax, N)
    dx = x[1] - x[0]
    V = Vfunc(x)
    diag = 1.0 / dx**2 + V
    off = -0.5 / dx**2 * np.ones(N - 1)
    evals, evecs = eigh_tridiagonal(diag, off, select="i", select_range=(0, min(179, N - 1)))
    E = evals
    psi = evecs
    x_diag = np.sum((x[:, None]) * (psi**2), axis=0)
    x2_diag = np.sum((x[:, None]**2) * (psi**2), axis=0)
    p2_diag = 2.0 * (E - np.sum((V[:, None]) * (psi**2), axis=0))
    Vpp = (Vfunc(x + 1e-4) - 2.0 * Vfunc(x) + Vfunc(x - 1e-4)) / 1e-8
    vpp_diag = np.sum((Vpp[:, None]) * (psi**2), axis=0)
    for T in Ts:
        w = np.exp(-(E - E[0]) / T)
        w /= np.sum(w)
        var_x = np.sum(w * x2_diag) - (np.sum(w * x_diag))**2
        p2 = np.sum(w * p2_diag)
        lb = exact_finiteT_lower_bound(var_x, 1.0, T, 1.0)
        assert p2 >= lb * (1.0 - 3e-4), f"{name} T={T}: p2={p2} < lb={lb}"
        ub_str = "n/a"
        if has_curv:
            mvpp = np.sum(w * vpp_diag)
            if mvpp > 0:
                we = np.sqrt(mvpp)
                ub = T * (we / (2.0 * T)) / np.tanh(we / (2.0 * T))
                assert p2 <= ub * (1.0 + 3e-4), f"{name} T={T}: p2={p2} > ub={ub}"
                ub_str = f"{ub:.5f}"
        if T == 0.5:
            print(f"  [{name:12s} T=0.5] LB={lb:.5f} <= <p^2>={p2:.5f} <= UB={ub_str}")

check_1d_potential("Harmonic",   lambda x: 0.5 * x**2, -10, 10, N=2000)
check_1d_potential("Quartic",    lambda x: 0.5 * x**4, -8, 8)
check_1d_potential("DoubleWell", lambda x: 0.5 * (x**2 - 2.0)**2, -6, 6)
check_1d_potential("Morse",      lambda x: 10.0 * (np.exp(-1.2 * x) - 2.0 * np.exp(-0.6 * x)), -4, 15, Ts=(0.05, 0.5, 1.0))
check_1d_potential("Box[-2,2]",  lambda x: np.zeros_like(x), -2, 2, has_curv=False)

# 1c. Verify exact closed-form Morse ground-state kinetic energy identity:
# <T_z>_Morse = (alpha * hbar / (2 * sqrt(2 * M))) * sqrt(eps_b)
alpha_m = 0.6
max_morse_err = 0.0
for lam_M in [0.75, 1.2, 2.5, 5.0, 10.0]:
    De = 0.5 * (lam_M * alpha_m)**2  # hbar = M = 1
    E0_exact = -De * (1.0 - 0.5 / lam_M)**2
    eps_b = -E0_exact
    T_formula = (alpha_m / (2.0 * np.sqrt(2.0))) * np.sqrt(eps_b)
    x = np.linspace(-4.0, 30.0 / max(lam_M - 0.5, 0.25), 1200)
    dx = x[1] - x[0]
    V = De * (np.exp(-2.0 * alpha_m * x) - 2.0 * np.exp(-alpha_m * x))
    ev, ec = eigh_tridiagonal(1.0 / dx**2 + V, -0.5 / dx**2 * np.ones(len(x) - 1), select="i", select_range=(0, 0))
    T_num = ev[0] - np.sum(V * (ec[:, 0]**2))
    err = abs(T_num - T_formula) / T_formula
    max_morse_err = max(max_morse_err, err)
assert max_morse_err < 1e-3, f"Morse identity error {max_morse_err}"
print(f"[PASS] Exact Morse <T_z> = (alpha hbar / 2 sqrt(2M)) sqrt(eps_b) verified across lambda_M in [0.75, 10] (max rel err = {max_morse_err:.2e})")

# 1d. Verify 20-mode harmonic local-bond impurity + substrate phonon chain
#     AND harmonic local bond + anharmonic double-well substrate U_sub(R)
#     (Restricted Corollary 3: strictly valid for harmonic local bond V_bond = 1/2 k0 (r - R0)^2)
N_chain = 20
M_imp, M_sub, k0, k_s, k_pin = 3.0, 12.0, 4.62, 20.0, 2.0
masses = np.array([M_imp] + [M_sub] * (N_chain - 1))
K = np.zeros((N_chain, N_chain))
K[0, 0] += k0; K[1, 1] += k0; K[0, 1] -= k0; K[1, 0] -= k0
for i in range(1, N_chain - 1):
    K[i, i] += k_s; K[i + 1, i + 1] += k_s; K[i, i + 1] -= k_s; K[i + 1, i] -= k_s
for i in range(1, N_chain):
    K[i, i] += k_pin
D = K / np.sqrt(np.outer(masses, masses))
evals_ph, evecs_ph = eigh(D)
om_ph = np.sqrt(evals_ph)
w0_sq = evecs_ph[0, :]**2
assert abs(np.sum(w0_sq) - 1.0) < 1e-12
assert abs(np.sum(w0_sq * evals_ph) - k0 / M_imp) < 1e-12
# Verify exact 4th-moment variance identity Var_nu(omega^2) = k0^2 / (M_imp * M_sub) > 0:
var_om2 = np.sum(w0_sq * (evals_ph**2)) - (np.sum(w0_sq * evals_ph))**2
assert abs(var_om2 - (k0**2) / (M_imp * M_sub)) < 1e-12
# Bare substrate for comparison against uncorrelated harmonic Born-Oppenheimer addition (2203.11228 Eq. 8):
K_sub = K[1:, 1:].copy()
K_sub[0, 0] -= k0
ev_sub, vec_sub = eigh(K_sub / M_sub)
om_sub = np.sqrt(ev_sub)
w1_sub = vec_sub[0, :]**2
w_rigid = np.sqrt(k0 / M_imp)
for T_ph in [1e-4, 0.05, 0.2]:
    coth_ph = 1.0 / np.tanh(om_ph / (2.0 * T_ph))
    p2_ex = M_imp * np.sum(w0_sq * 0.5 * om_ph * coth_ph)
    r2_ex = (1.0 / M_imp) * np.sum(w0_sq * (0.5 / om_ph) * coth_ph)
    p2_lb = exact_finiteT_lower_bound(r2_ex, M_imp, T_ph, 1.0)
    p2_ub = M_imp * 0.5 * w_rigid / np.tanh(w_rigid / (2.0 * T_ph))
    v2_C = (1.0 / M_sub) * np.sum(w1_sub * 0.5 * om_sub / np.tanh(om_sub / (2.0 * T_ph)))
    p2_uncorr = p2_ub + (M_imp**2) * v2_C
    assert p2_lb <= p2_ex <= p2_ub + 1e-12
    assert p2_ex < p2_ub < p2_uncorr  # Strict softening within the harmonic local-bond class
    if T_ph == 1e-4:
        print(f"[PASS] 20-mode HARMONIC-bond T-on-C chain (T->0): LB={p2_lb:.5f} <= p2_exact={p2_ex:.5f} < p2_rigid(UB)={p2_ub:.5f} < p2_uncorr={p2_uncorr:.5f}")
        print(f"       Harmonic-bond softening ratio p2_exact/p2_rigid = {p2_ex/p2_ub:.5f} ({(p2_ex/p2_ub - 1)*100:+.2f}%); Var_nu(w^2)={var_om2:.5f} == k0^2/(m M_s)")

# Verify Corollary 3 also holds with an ANHARMONIC substrate U_sub(R) = ((R/0.6)^2 - 1)^2 and harmonic bond k0=4.0:
def check_harmonic_bond_anharmonic_sub(nu=28, nR=28, n_ho_R=100):
    m_c, M_c, k0_c, T_c, a_c = 0.5, 0.75, 4.0, 1.0, 0.6
    mu_c = m_c * M_c / (m_c + M_c)
    wu = np.sqrt(k0_c / mu_c)
    Eu = wu * (np.arange(nu) + 0.5)
    A_u = np.zeros((nu, nu)); p2_u = np.zeros((nu, nu))
    for j in range(nu - 1):
        A_u[j + 1, j] =  np.sqrt((j + 1) * mu_c * wu / 2.0)
        A_u[j, j + 1] = -np.sqrt((j + 1) * mu_c * wu / 2.0)
    for j in range(nu):
        p2_u[j, j] = mu_c * wu * (j + 0.5)
        if j + 2 < nu:
            p2_u[j, j + 2] = p2_u[j + 2, j] = -0.5 * mu_c * wu * np.sqrt((j + 1) * (j + 2))
    # Exact spectral Gauss-Hermite basis for anharmonic U_sub(R) = ((R/0.6)^2 - 1)^2
    pts, wts = hermgauss(n_ho_R + 10)
    psi = np.zeros((n_ho_R, len(pts)))
    psi[0] = np.pi**(-0.25)
    psi[1] = np.sqrt(2.0) * pts * psi[0]
    for k in range(1, n_ho_R - 1):
        psi[k + 1] = np.sqrt(2.0 / (k + 1)) * pts * psi[k] - np.sqrt(k / (k + 1)) * psi[k - 1]
    wR_b = 8.0
    R_pts = pts / np.sqrt(M_c * wR_b)
    U_pts = ((R_pts / a_c)**2 - 1.0)**2
    U_mat = (psi * (wts * U_pts)[None, :]) @ psi.T
    R_b = (psi * (wts * R_pts)[None, :]) @ psi.T
    P2_b = np.zeros((n_ho_R, n_ho_R))
    for j in range(n_ho_R):
        P2_b[j, j] = M_c * wR_b * (j + 0.5)
        if j + 2 < n_ho_R:
            P2_b[j, j + 2] = P2_b[j + 2, j] = -0.5 * M_c * wR_b * np.sqrt((j + 1) * (j + 2))
    ER_all, CR_all = eigh(P2_b / (2.0 * M_c) + U_mat)
    ER = ER_all[:nR]; CR = CR_all[:, :nR]
    R_mat = CR.T @ R_b @ CR
    B_R = M_c * (ER[:, None] - ER[None, :]) * R_mat
    H_dyn = np.kron(np.diag(Eu), np.eye(nR)) + np.kron(np.eye(nu), np.diag(ER)) + (1.0 / M_c) * np.kron(A_u, B_R)
    Ed, Vd = eigh(H_dyn)
    wd = np.exp(-(Ed - Ed[0]) / T_c); wd /= np.sum(wd)
    Vw = Vd.reshape(nu, nR, -1) * np.sqrt(wd)[None, None, :]
    rho_u = np.einsum("abk,cbk->ac", Vw, Vw, optimize=True)
    p2_dyn_ah = float(np.trace(rho_u @ p2_u))
    w_rig = np.sqrt(k0_c / m_c)
    p2_rig_ah = m_c * 0.5 * w_rig / np.tanh(w_rig / (2.0 * T_c))
    assert p2_dyn_ah < p2_rig_ah
    return p2_dyn_ah, p2_rig_ah

p2_dah, p2_rah = check_harmonic_bond_anharmonic_sub()
print(f"[PASS] Harmonic local bond (k0=4) + anharmonic double-well U_sub(R): <p^2>_dyn={p2_dah:.5f} < <p^2>_rigid={p2_rah:.5f} ({(p2_dah/p2_rah-1)*100:+.2f}%)")

# 1e. Converged spectral diagonalization of the anharmonic counterexample to general phonon softening:
#     hbar = k_B = 1, V(r - R) = (((r - R)/0.6)^2 - 1)^2, m = 0.5, M = 0.75,
#     substrate spring U_sub(R) = (1/2) K R^2 with K = 0.5, T = 1.
#     Uses exact Gauss-Hermite polynomial projection for the 1D u-eigenbasis (machine-precision
#     for quartic V(u), eliminating finite-difference grid bias) and tests 36x36 vs 48x48 convergence.
def solve_anharmonic_counterexample(nu=36, nR=36, n_ho_u=120, wu_basis=10.0):
    m_c, M_c, K_c, T_c, a_c = 0.5, 0.75, 0.5, 1.0, 0.6
    mu_c = m_c * M_c / (m_c + M_c)

    def build_1d_quartic_ho(m_ref):
        pts, wts = hermgauss(n_ho_u + 10)
        psi = np.zeros((n_ho_u, len(pts)))
        psi[0] = np.pi**(-0.25)
        psi[1] = np.sqrt(2.0) * pts * psi[0]
        for k in range(1, n_ho_u - 1):
            psi[k + 1] = np.sqrt(2.0 / (k + 1)) * pts * psi[k] - np.sqrt(k / (k + 1)) * psi[k - 1]
        u = pts / np.sqrt(m_ref * wu_basis)
        V = ((u / a_c)**2 - 1.0)**2
        Vpp = 12.0 * (u**2) / (a_c**4) - 4.0 / (a_c**2)
        V_m = (psi * (wts * V)[None, :]) @ psi.T
        Vpp_m = (psi * (wts * Vpp)[None, :]) @ psi.T
        u_m = (psi * (wts * u)[None, :]) @ psi.T
        u2_m = (psi * (wts * u**2)[None, :]) @ psi.T
        p2_m = np.zeros((n_ho_u, n_ho_u))
        for j in range(n_ho_u):
            p2_m[j, j] = m_ref * wu_basis * (j + 0.5)
            if j + 2 < n_ho_u:
                p2_m[j, j + 2] = p2_m[j + 2, j] = -0.5 * m_ref * wu_basis * np.sqrt((j + 1) * (j + 2))
        E, C = eigh(p2_m / (2.0 * m_ref) + V_m)
        return E, C, u_m, u2_m, p2_m, Vpp_m

    # (i) Rigid substrate (R = 0 fixed): H_rigid = p^2/(2m) + V_int(r)
    E1, C1, _, u2r_b, p2r_b, vppr_b = build_1d_quartic_ho(m_c)
    w1 = np.exp(-(E1 - E1[0]) / T_c); w1 /= np.sum(w1)
    assert w1[-1] < 1e-30
    p2_rig = float(np.sum(w1 * np.diag(C1.T @ p2r_b @ C1)))
    vpp_rig = float(np.sum(w1 * np.diag(C1.T @ vppr_b @ C1)))
    r2_rig = float(np.sum(w1 * np.diag(C1.T @ u2r_b @ C1)))
    lb_rig = exact_finiteT_lower_bound(r2_rig, m_c, T_c, 1.0)
    y_rig = vpp_rig / (4.0 * m_c * T_c**2)
    ub_rig = m_c * T_c * np.sqrt(y_rig) / np.tanh(np.sqrt(y_rig))

    # (ii) Dynamical substrate in relative-substrate coordinates (u = r - R, R):
    #      H_dyn = H_u(u, p_u) + H_R(R, P_R) - (1/M) p_u P_R
    Eu_all, Cu_all, uu_b, u2u_b, p2u_b, vppu_b = build_1d_quartic_ho(mu_c)
    Eu = Eu_all[:nu]; Cu = Cu_all[:, :nu]
    u_mat = Cu.T @ uu_b @ Cu
    u2_mat = Cu.T @ u2u_b @ Cu
    vpp_u = Cu.T @ vppu_b @ Cu
    p2_u = Cu.T @ p2u_b @ Cu
    A_u = mu_c * (Eu[:, None] - Eu[None, :]) * u_mat  # p_u = i * A_u (real antisymmetric)

    wR = np.sqrt(K_c / M_c)
    ER = wR * (np.arange(nR) + 0.5)
    R_mat = np.zeros((nR, nR)); B_R = np.zeros((nR, nR))
    for j in range(nR - 1):
        R_mat[j, j + 1] = R_mat[j + 1, j] = np.sqrt((j + 1) / (2.0 * M_c * wR))
        B_R[j + 1, j] =  np.sqrt((j + 1) * M_c * wR / 2.0)
        B_R[j, j + 1] = -np.sqrt((j + 1) * M_c * wR / 2.0)

    H_dyn = np.kron(np.diag(Eu), np.eye(nR)) + np.kron(np.eye(nu), np.diag(ER)) + (1.0 / M_c) * np.kron(A_u, B_R)
    Edyn, Vdyn = eigh(H_dyn)
    wdyn = np.exp(-(Edyn - Edyn[0]) / T_c); wdyn /= np.sum(wdyn)
    assert wdyn[-1] < 1e-30
    Vw = Vdyn.reshape(nu, nR, -1) * np.sqrt(wdyn)[None, None, :]
    rho_u = np.einsum("abk,cbk->ac", Vw, Vw, optimize=True)
    rho_R = np.einsum("abk,adk->bd", Vw, Vw, optimize=True)
    p2_dyn = float(np.trace(rho_u @ p2_u))
    vpp_dyn = float(np.trace(rho_u @ vpp_u))
    u2_dyn = float(np.trace(rho_u @ u2_mat))
    R2_dyn = float(np.trace(rho_R @ (R_mat @ R_mat)))
    uR_dyn = float(np.sum(np.einsum("abk,bd->adk", Vw, R_mat) * np.einsum("ac,cdk->adk", u_mat, Vw)))
    r2_dyn = u2_dyn + R2_dyn + 2.0 * uR_dyn
    lb_dyn = exact_finiteT_lower_bound(r2_dyn, m_c, T_c, 1.0)
    y_dyn = vpp_dyn / (4.0 * m_c * T_c**2)
    ub_dyn = m_c * T_c * np.sqrt(y_dyn) / np.tanh(np.sqrt(y_dyn))
    return (p2_rig, vpp_rig, r2_rig, lb_rig, ub_rig), (p2_dyn, vpp_dyn, r2_dyn, u2_dyn, lb_dyn, ub_dyn)

rig_ce_36, dyn_ce_36 = solve_anharmonic_counterexample(nu=36, nR=36)
rig_ce,    dyn_ce    = solve_anharmonic_counterexample(nu=48, nR=48)
p2_rig_ce, vpp_rig_ce, r2_rig_ce, lb_rig_ce, ub_rig_ce = rig_ce
p2_dyn_ce, vpp_dyn_ce, r2_dyn_ce, u2_dyn_ce, lb_dyn_ce, ub_dyn_ce = dyn_ce

assert abs(p2_dyn_ce - dyn_ce_36[0]) < 1e-6, "Anharmonic counterexample basis not converged to 6 digits!"
assert 1.1535 < p2_dyn_ce < 1.1536, f"Unexpected <p^2>_dyn = {p2_dyn_ce}"
assert 1.1416 < p2_rig_ce < 1.1417, f"Unexpected <p^2>_rig = {p2_rig_ce}"
assert p2_dyn_ce > p2_rig_ce  # Refutes general (anharmonic) phonon softening!
assert vpp_dyn_ce > vpp_rig_ce  # Reduced-mass spreading pushes wave function onto steeper quartic walls
assert p2_rig_ce < ub_rig_ce  # Falk-Bruch upper bound strictly exceeds rigid value for anharmonic V
assert lb_rig_ce <= p2_rig_ce <= ub_rig_ce  # Theorem 1B bracket holds for rigid anharmonic H
assert lb_dyn_ce <= p2_dyn_ce <= ub_dyn_ce  # Theorem 1B bracket holds for dynamical anharmonic H
print(f"[PASS] Anharmonic counterexample V=(((r-R)/0.6)^2-1)^2 (m=0.5, M=0.75, K=0.5, T=1):")
print(f"       Rigid (R fixed):    LB={lb_rig_ce:.4f} <= <p^2>_rigid={p2_rig_ce:.5f} <= UB={ub_rig_ce:.4f} (<V''>={vpp_rig_ce:.3f}, <u^2>={r2_rig_ce:.4f})")
print(f"       Dynamical (R free): LB={lb_dyn_ce:.4f} <= <p^2>_dyn={p2_dyn_ce:.5f} <= UB={ub_dyn_ce:.4f} (<V''>={vpp_dyn_ce:.3f}, <u^2>={u2_dyn_ce:.4f}, <r^2>={r2_dyn_ce:.4f})")
print(f"       <p^2>_dyn / <p^2>_rigid = {p2_dyn_ce/p2_rig_ce:.5f} ({(p2_dyn_ce/p2_rig_ce - 1)*100:+.2f}% hardening; convergence |diff(36->48)|={abs(p2_dyn_ce-dyn_ce_36[0]):.2e})")

# 1f. Contrast with physically realistic asymmetric softening anharmonic potential (graphene-T Morse chemisorption):
#     m=3 u (T), M=12 u (C), K=20 eV/A^2, D_e=0.8 eV, alpha=2.0 A^-1, T=10 K
def check_morse_graphene_T(nu=28, nR=28, N1=1200):
    E0_au = (HBAR_C_EV_A**2) / U_EV  # hbar^2 / (1 u * A^2) = 4.18016 meV
    m_t, M_c = 3.0, 12.0
    mu_tc = m_t * M_c / (m_t + M_c)
    K_d = 20.0 / E0_au; De_d = 0.8 / E0_au; alpha_d = 2.0; T_d = (K_B_EV_K * 10.0) / E0_au
    V_m = lambda u: De_d * (np.exp(-2.0 * alpha_d * u) - 2.0 * np.exp(-alpha_d * u))
    Vpp_m = lambda u: De_d * (4.0 * alpha_d**2 * np.exp(-2.0 * alpha_d * u) - 2.0 * alpha_d**2 * np.exp(-alpha_d * u))
    grid = np.linspace(-1.0, 4.0, N1); dg = grid[1] - grid[0]
    E1, psi1 = eigh_tridiagonal(1.0 / (m_t * dg**2) + V_m(grid), -0.5 / (m_t * dg**2) * np.ones(N1 - 1), select="i", select_range=(0, 30))
    w1 = np.exp(-(E1 - E1[0]) / T_d); w1 /= np.sum(w1)
    p2_r = float(np.sum(w1 * 2.0 * m_t * (E1 - np.sum(V_m(grid)[:, None] * (psi1**2), axis=0))))
    vpp_r = float(np.sum(w1 * np.sum(Vpp_m(grid)[:, None] * (psi1**2), axis=0)))
    Eu, psiu = eigh_tridiagonal(1.0 / (mu_tc * dg**2) + V_m(grid), -0.5 / (mu_tc * dg**2) * np.ones(N1 - 1), select="i", select_range=(0, nu - 1))
    u_mat = psiu.T @ (grid[:, None] * psiu)
    vpp_u = psiu.T @ (Vpp_m(grid)[:, None] * psiu)
    p2_u = 2.0 * mu_tc * (np.diag(Eu) - psiu.T @ (V_m(grid)[:, None] * psiu))
    A_u = mu_tc * (Eu[:, None] - Eu[None, :]) * u_mat
    wR = np.sqrt(K_d / M_c); ER = wR * (np.arange(nR) + 0.5)
    B_R = np.zeros((nR, nR))
    for j in range(nR - 1):
        B_R[j + 1, j] =  np.sqrt((j + 1) * M_c * wR / 2.0)
        B_R[j, j + 1] = -np.sqrt((j + 1) * M_c * wR / 2.0)
    H_dyn = np.kron(np.diag(Eu), np.eye(nR)) + np.kron(np.eye(nu), np.diag(ER)) + (1.0 / M_c) * np.kron(A_u, B_R)
    Ed, Vd = eigh(H_dyn)
    wd = np.exp(-(Ed - Ed[0]) / T_d); wd /= np.sum(wd)
    Vw = Vd.reshape(nu, nR, -1) * np.sqrt(wd)[None, None, :]
    rho_u = np.einsum("abk,cbk->ac", Vw, Vw, optimize=True)
    p2_d = float(np.trace(rho_u @ p2_u))
    vpp_d = float(np.trace(rho_u @ vpp_u))
    assert p2_d < p2_r and vpp_d < vpp_r
    return p2_r, p2_d, vpp_r, vpp_d

p2_mr, p2_md, vpp_mr, vpp_md = check_morse_graphene_T()
print(f"[PASS] Asymmetric Morse graphene-T chemisorption (De=0.8 eV, a=2/A, K=20 eV/A^2, T=10 K):")
print(f"       <p^2>_dyn={p2_md:.4f} < <p^2>_rigid={p2_mr:.4f} ({(p2_md/p2_mr - 1)*100:+.2f}% softening; <V''> shifts {(vpp_md/vpp_mr - 1)*100:+.2f}%)")

# ==============================================================================
# 2. SOLID-STATE AUDIT, CNT COLLIMATION, DEBYE FOILS, MOSSBAUER ZPL, ATOMIC 3H
# ==============================================================================
print("\n=== SECTION 2: SOLID-STATE BROADENING, CNT, DEBYE FOILS, MOSSBAUER ZPL & ATOMIC 3H ===")

# Exact 163Ho EC spin-averaged capture cross section at Q_EC = 2833 eV (Eliseev et al. 2015)
# Atomic levels of 163Dy from Lusignoli & Vignati (1012.0760, PLB 697, 11, 2011) / Li & Xing (1102.2686, 1104.4000)
def compute_163Ho_barsigma(Q_EC=2833.0, t_half_yr=4570.0):
    levels = [
        ("M1", 2047.0, 13.2, 1.000),
        ("M2", 1842.0,  6.0, 0.0526),
        ("N1",  414.2,  5.4, 0.2329),
        ("N2",  333.5,  5.3, 0.0119),
        ("O1",   49.9,  3.0, 0.0345),
        ("O2",   26.3,  3.0, 0.0015),
    ]
    def S_atom(Tc):
        return sum(wi * (Gi / (2.0 * np.pi)) / ((Tc - Ei)**2 + 0.25 * Gi**2) for _, Ei, Gi, wi in levels)
    I_EC, _ = quad(lambda T: (Q_EC - T)**2 * S_atom(T), 0.0, Q_EC, points=[26.3, 49.9, 333.5, 414.2, 1842.0, 2047.0], limit=200)
    bar_sig_eV2 = np.pi**2 * (HBAR_EV_S * np.log(2.0) / (t_half_yr * SEC_PER_YR)) * S_atom(Q_EC) / I_EC
    return bar_sig_eV2 * (HBAR_C_EV_CM**2)

BAR_SIGMA_163HO = compute_163Ho_barsigma(2833.0, 4570.0)
assert 1.75e-47 < BAR_SIGMA_163HO < 1.81e-47
print(f"163Ho EC (Q_EC=2833 eV, t1/2=4570 yr): bar_sigma = {BAR_SIGMA_163HO:.3e} cm^2")

ISOTOPES = [
    dict(name="3H",    A=3.016049,   Z=1,  Q_keV=18.591, t_half_yr=12.32,   bar_sigma=3.834e-45, Theta_D=None,  type="beta-"),
    dict(name="241Pu", A=241.05685,  Z=94, Q_keV=20.8,   t_half_yr=14.4,    bar_sigma=1.52e-45,  Theta_D=180.0, type="beta-"),
    dict(name="171Tm", A=170.93643,  Z=69, Q_keV=96.5,   t_half_yr=1.9216,  bar_sigma=1.12e-46,  Theta_D=200.0, type="beta-"),
    dict(name="151Sm", A=150.91993,  Z=62, Q_keV=76.6,   t_half_yr=88.8,    bar_sigma=4.77e-48,  Theta_D=169.0, type="beta-"),
    dict(name="106Ru", A=105.90733,  Z=44, Q_keV=39.4,   t_half_yr=1.0228,  bar_sigma=2.94e-45,  Theta_D=600.0, type="beta-"),
    dict(name="63Ni",  A=62.92967,   Z=28, Q_keV=66.945, t_half_yr=100.1,   bar_sigma=6.90e-48,  Theta_D=450.0, type="beta-"),
    dict(name="187Re", A=186.95575,  Z=75, Q_keV=2.47,   t_half_yr=4.33e10, bar_sigma=2.16e-52,  Theta_D=416.0, type="beta-"),
    dict(name="163Ho", A=162.92873,  Z=67, Q_keV=2.833,  t_half_yr=4570.0,  bar_sigma=BAR_SIGMA_163HO, Theta_D=190.0, type="EC"),
]

print(f"{'Iso':6s} | {'Q(keV)':6s} | {'pe(keV)':7s} | {'Erec(meV)':9s} | {'dr_10(A)':8s} | {'dr_1.5(A)':9s} | {'DebyeFWHM(meV)':14s} | {'2W_Deb':6s} | {'fM_Debye':9s} | {'fM(k=25)':9s}")
for iso in ISOTOPES:
    if iso["type"] == "EC":
        print(f"{iso['name']:6s} | {iso['Q_keV']:6.3f} | {'0 (EC)':>7s} | {'~0':>9s} | {'0':>8s} | {'0':>9s} | {'0 (calorim)':>14s} | {'0':>6s} | {'1.00e+00':>9s} | {'1.00e+00':>9s}")
        continue
    Q_eV = iso["Q_keV"] * 1e3
    M_eV = iso["A"] * U_EV
    pe_eV = np.sqrt(Q_eV * (Q_eV + 2.0 * M_E_EV))
    Erec_eV = pe_eV**2 / (2.0 * M_eV)
    c_loc = HBAR_C_EV_A * pe_eV / (2.0 * M_eV)
    dr10 = c_loc / 0.010
    dr15 = c_loc / 0.0015
    if iso["Theta_D"] is not None:
        kTD = K_B_EV_K * iso["Theta_D"]
        fwhm_D = FWHM_FACTOR * np.sqrt(0.75 * Erec_eV * kTD) * 1e3
        twoW_D = 1.5 * Erec_eV / kTD
        fM_D = np.exp(-twoW_D)
    else:
        fwhm_D = np.nan; twoW_D = np.nan; fM_D = np.nan
    hw25 = HBAR_C_EV_A * np.sqrt(25.0 / M_eV)
    fM25 = np.exp(-Erec_eV / hw25)
    print(f"{iso['name']:6s} | {iso['Q_keV']:6.3f} | {pe_eV/1e3:7.2f} | {Erec_eV*1e3:9.3f} | {dr10:8.4f} | {dr15:9.4f} | {fwhm_D:14.2f} | {twoW_D:6.2f} | {fM_D:9.2e} | {fM25:9.2e}")

# Verify metallic 171Tm and 151Sm Debye FWHM > 130 meV
Q_Tm = 96.5e3; M_Tm = 170.93643 * U_EV; Erec_Tm = Q_Tm * (Q_Tm + 2 * M_E_EV) / (2 * M_Tm)
fwhm_Tm_D = FWHM_FACTOR * np.sqrt(0.75 * Erec_Tm * K_B_EV_K * 200.0) * 1e3
Q_Sm = 76.6e3; M_Sm = 150.91993 * U_EV; Erec_Sm = Q_Sm * (Q_Sm + 2 * M_E_EV) / (2 * M_Sm)
fwhm_Sm_D = FWHM_FACTOR * np.sqrt(0.75 * Erec_Sm * K_B_EV_K * 169.0) * 1e3
assert 155.0 < fwhm_Tm_D < 157.0 and 134.0 < fwhm_Sm_D < 136.0

# PTOLEMY Carbon Nanotube radial Bessel + polar-cap acceptance + axial Tonks-Girardeau
j01 = jn_zeros(0, 1)[0]
Q_T = 18591.0; M_T = 3.016049 * U_EV
pe_T = np.sqrt(Q_T * (Q_T + 2.0 * M_E_EV))
Erec_T = pe_T**2 / (2.0 * M_T)
print("\nPTOLEMY CNT (2203.11228) Dirichlet radial Bessel & polar-cap penalty:")
for Reff in [0.8, 1.0, 1.5]:
    sig_p = (j01 / np.sqrt(2.0)) * (HBAR_C_EV_A * pe_T / (M_T * Reff))
    f_om_10 = 1.0 - np.sqrt(1.0 - (0.010 / sig_p)**2)
    f_om_15 = 1.0 - np.sqrt(1.0 - (0.0015 / sig_p)**2)
    print(f"  R_eff={Reff:.1f} A: sig_perp={sig_p*1e3:.1f} meV (FWHM={FWHM_FACTOR*sig_p*1e3:.1f} meV), f_Omega(sig<=10meV)={f_om_10:.2e}, f_Omega(sig<=1.5meV)={f_om_15:.2e}")
sig_TG_3A = (np.pi / np.sqrt(3.0)) * (HBAR_C_EV_A * pe_T / (M_T * 3.0))
print(f"  Axial Tonks-Girardeau (d_par=3.0 A): sig_par={sig_TG_3A*1e3:.1f} meV (FWHM={FWHM_FACTOR*sig_TG_3A*1e3:.1f} meV)")
assert 58.0 < sig_TG_3A * 1e3 < 60.0

# Cryogenic atomic 3H thermal limits & magnetic-trap volume
T_max_m3 = ((0.020 / FWHM_FACTOR)**2) / (2.0 * Erec_T * K_B_EV_K)
T_max_m2 = ((0.0035 / FWHM_FACTOR)**2) / (2.0 * Erec_T * K_B_EV_K)
assert 0.120 < T_max_m3 < 0.123 and 0.0036 < T_max_m2 < 0.0038
print(f"Cryogenic atomic 3H thermal limits: FWHM<=20 meV => T<={T_max_m3*1e3:.1f} mK; FWHM<=3.5 meV => T<={T_max_m2*1e3:.2f} mK")
N_T_100g_vol = 100.0 / (3.016049 / N_A)
for n_T in [1e12, 1e13, 1e14]:
    V_m3 = (N_T_100g_vol / n_T) * 1e-6
    print(f"  Atomic 3H trap volume (100 g) at n_T={n_T:.0e} cm^-3: V = {V_m3:.2e} m^3 (cube side {V_m3**(1/3):.1f} m)")
# Mossbauer anti-Stokes cryogenic bound: exp(-DeltaE/(k_B T)) <= 1e-11 => T <= DeltaE / (25.33 k_B)
T_AS_m3 = 0.05006 / (np.log(1e11) * K_B_EV_K)
T_AS_m2 = 0.008631 / (np.log(1e11) * K_B_EV_K)
print(f"Mossbauer ZPL anti-Stokes freeze-out (n_B <= 1e-11): m3 => T <= {T_AS_m3:.1f} K; m2 => T <= {T_AS_m2:.2f} K")

# Exact Morse Polanyi-Wigner desorption stability floor (eps_b = 45 k_B T, alpha = 1/1.5 A^-1)
alpha_vdW = 1.0 / 1.5
print("Morse desorption-stability FWHM floor (eps_b = 45 k_B T, alpha = 1/1.5 A^-1):")
for T_K in [0.05, 1.0, 4.0]:
    eps_b = 45.0 * K_B_EV_K * T_K
    vals = []
    for nm, A_u, Qk in [("3H", 3.016049, 18.591), ("241Pu", 241.05685, 20.8), ("171Tm", 170.93643, 96.5), ("151Sm", 150.91993, 76.6)]:
        Qe = Qk * 1e3; Me = A_u * U_EV; pe = np.sqrt(Qe * (Qe + 2.0 * M_E_EV)); Er = pe**2 / (2.0 * Me)
        Tz_m = (alpha_vdW * HBAR_C_EV_A / (2.0 * np.sqrt(2.0 * Me))) * np.sqrt(eps_b)
        fm = FWHM_FACTOR * np.sqrt(4.0 * Er * Tz_m) * 1e3
        ft = FWHM_FACTOR * np.sqrt(2.0 * Er * K_B_EV_K * T_K) * 1e3
        vals.append(f"{nm}:{fm:.1f}(th {ft:.1f})")
    print(f"  T={T_K:4.2f} K: " + " | ".join(vals))

# ==============================================================================
# 3. DEC 2026 POST-JUNO/DESI-DR2 3-NEUTRINO ASIMOV PLR PHASE DIAGRAM
# ==============================================================================
print("\n=== SECTION 3: DEC 2026 3-NEUTRINO ASIMOV POISSON PLR PHASE DIAGRAM ===")

GL_X, GL_W = roots_legendre(72)
GL_U = 0.5 * (GL_X + 1.0)
GL_WU = 0.5 * GL_W
FD_U = 30.0 * GL_U
FD_W = 30.0 * GL_WU * (FD_U**2 / (np.exp(FD_U) + 1.0)) / (1.5 * ZETA3)

N_T_100g = 100.0 / (3.016049 / N_A)
R_UNIT_100g_3H = N_T_100g * 3.834e-45 * C_CM_S * N0_CM3 * SEC_PER_YR
TAU_EFF_3H_3YR = (12.32 / np.log(2.0)) * (1.0 - 2.0**(-3.0 / 12.32))

def convolved_beta_unit(x_arr, ms, Usq, sigma):
    x = np.asarray(x_arr, dtype=float)
    total = np.zeros_like(x)
    pref = BETA_OVER_CAP / np.sqrt(2.0 * np.pi)
    u = GL_U[None, :]
    wu = GL_WU[None, :]
    for mj, u2 in zip(ms, Usq):
        z = (x + mj) / sigma
        deep = z < -12.0
        res = np.zeros_like(x)
        if np.any(~deep):
            zd = z[~deep]
            tmax = np.where(zd < 3.0, np.maximum(0.0, -zd) + 12.0, np.minimum(12.0, 40.0 / np.maximum(zd, 3.0)))
            t = tmax[:, None] * (u**2)
            dt_w = 2.0 * tmax[:, None] * u * wu
            st = sigma * t
            val = (mj + st) * np.sqrt(sigma * tmax[:, None]) * u * np.sqrt(2.0 * mj + st)
            expo = -0.5 * (zd[:, None] + t)**2
            integrand = np.where(expo > -700.0, val * np.exp(np.maximum(expo, -700.0)), 0.0)
            res[~deep] = np.sum(integrand * dt_w, axis=1)
        if np.any(deep):
            zd = z[deep]
            t = -zd[:, None] + 12.0 * GL_X[None, :]
            dt_w = 12.0 * GL_W[None, :]
            st = sigma * t
            val = (mj + st) * np.sqrt(st * (2.0 * mj + st))
            expo = -0.5 * (zd[:, None] + t)**2
            integrand = np.where(expo > -700.0, val * np.exp(np.maximum(expo, -700.0)), 0.0)
            res[deep] = np.sum(integrand * dt_w, axis=1)
        total += u2 * pref * res
    return total

def convolved_cnb_unit(x_arr, ms, Usq, sigma, nature="Majorana", clustering=True):
    x = np.asarray(x_arr, dtype=float)
    total = np.zeros_like(x)
    pref = 1.0 / (np.sqrt(2.0 * np.pi) * sigma)
    for mj, u2 in zip(ms, Usq):
        fc = clustering_factor(mj) if clustering else 1.0
        p = FD_U * T_NU_EV
        E = np.sqrt(p**2 + mj**2)
        v = np.where(E > 0, p / E, 1.0)
        A_hel = 2.0 if nature == "Majorana" else (1.0 + v)
        diff = (x[:, None] - E[None, :]) / sigma
        expo = -0.5 * diff**2
        G = np.where(expo > -700.0, np.exp(np.maximum(expo, -700.0)), 0.0)
        total += u2 * fc * pref * np.sum(G * (FD_W * A_hel)[None, :], axis=1)
    return total

# Benchmark check against Long, Lunardini, Sabancilar (1405.7654) Table 1
# Plus quadrature accuracy cross-check of convolved_beta_unit deep inside spectrum (z << -12)
ms_no0, Usq_no0 = get_nu_masses_and_U("NO", 0.0)
_sig_chk = 0.001 / FWHM_FACTOR
_x_chk = -0.1
_gl_chk = convolved_beta_unit(np.array([_x_chk]), ms_no0, Usq_no0, _sig_chk)[0]
_q_chk = 0.0
for _mj, _u2 in zip(ms_no0, Usq_no0):
    _lo = max(0.0, -_x_chk - _mj - 15.0 * _sig_chk)
    _hi = max(0.0, -_x_chk - _mj + 15.0 * _sig_chk)
    _v, _ = quad(lambda s: 2.0 * s * (_mj + s*s) * np.sqrt(s*s * (2.0 * _mj + s*s))
                 * np.exp(-0.5 * ((_x_chk + _mj + s*s) / _sig_chk)**2),
                 np.sqrt(_lo), np.sqrt(_hi), epsabs=0.0, epsrel=1e-12, limit=200)
    _q_chk += _u2 * (BETA_OVER_CAP / (np.sqrt(2.0 * np.pi) * _sig_chk)) * _v
assert abs(_gl_chk - _q_chk) / _q_chk < 1e-12, f"Beta quadrature error: {abs(_gl_chk-_q_chk)/_q_chk}"
print(f"CnuB baseline: T_nu0={T_NU_K:.4f} K ({T_NU_EV*1e3:.5f} meV), n0={N0_CM3:.3f} cm^-3")
print(f"NuFIT 7.0 NO (m1=0): m=({ms_no0[0]*1e3:.3f}, {ms_no0[1]*1e3:.3f}, {ms_no0[2]*1e3:.3f}) meV, sum={np.sum(ms_no0)*1e3:.2f} meV")
print(f"                     |U_ei|^2=({Usq_no0[0]:.4f}, {Usq_no0[1]:.4f}, {Usq_no0[2]:.5f}), |U_e1|^2+|U_e2|^2={Usq_no0[0]+Usq_no0[1]:.4f}")
hel_ratios = []
for mj in ms_no0:
    p_fd = FD_U * T_NU_EV
    E_fd = np.sqrt(p_fd**2 + mj**2)
    v_fd = np.where(E_fd > 0, p_fd / E_fd, 1.0)
    hel_ratios.append(2.0 / np.sum(FD_W * (1.0 + v_fd)))
print(f"                     Gamma_M/Gamma_D per eigenstate = ({hel_ratios[0]:.3f}, {hel_ratios[1]:.3f}, {hel_ratios[2]:.3f}); f_c = ({clustering_factor(ms_no0[0]):.4f}, {clustering_factor(ms_no0[1]):.4f}, {clustering_factor(ms_no0[2]):.4f})")
print(f"Relativistic 171Tm p_e^2 enhancement: 1 + Q/(2 m_e c^2) = {1.0 + 96.5e3/(2.0*M_E_EV):.3f} (p_e boost {(np.sqrt(1.0 + 96.5e3/(2.0*M_E_EV))-1)*100:+.1f}%)")
print(f"Atomic 3H thermal FWHM floor at 1 K: {FWHM_FACTOR * np.sqrt(2.0 * Erec_T * K_B_EV_K * 1.0) * 1e3:.2f} meV")
assert abs(R_UNIT_100g_3H - 4.0564) < 0.01
ms_L14 = np.array([0.15, 0.15, 0.15]); Usq_L14 = np.array([0.68, 0.30, 0.02])
xg_L14 = np.linspace(0.10, 0.20, 400)
s_L14 = np.trapezoid(convolved_cnb_unit(xg_L14, ms_L14, Usq_L14, 0.10 / FWHM_FACTOR, "Majorana", False), xg_L14)
b_L14 = np.trapezoid(convolved_beta_unit(xg_L14, ms_L14, Usq_L14, 0.10 / FWHM_FACTOR), xg_L14)
rSN_L14 = s_L14 / b_L14
assert 73.0 < rSN_L14 < 75.5 and 6.1 < s_L14 * R_UNIT_100g_3H < 6.3
print(f"[PASS] Long et al. (2014) benchmark: Gamma_D={R_UNIT_100g_3H:.3f}/yr, Gamma_M={2*R_UNIT_100g_3H:.3f}/yr, Table-1 r_SN={rSN_L14:.1f} (pub: 74)")

def make_grid(ms, sigma):
    xmin_fine = -max(6.0 * sigma, 0.03)
    xmax_fine = max(ms) + 7.0 * sigma + 0.005
    n_fine = min(2800, max(600, int((xmax_fine - xmin_fine) / (sigma / 10.0))))
    x_fine = np.linspace(xmin_fine, xmax_fine, n_fine)
    dx_fine = x_fine[1] - x_fine[0]
    x_anc = np.linspace(-1.0, xmin_fine - dx_fine, 100)
    x = np.concatenate([x_anc, x_fine])
    edges = np.empty(len(x) + 1)
    edges[1:-1] = 0.5 * (x[:-1] + x[1:])
    edges[0] = x[0] - 0.5 * (x[1] - x[0])
    edges[-1] = x[-1] + 0.5 * (x[-1] - x[-2])
    return x, np.diff(edges)

def profiled_Z0(E_unit, x, dx, s_d, b_d, ms, Usq, sigma, b_ext, t_yr, profile_ep=True):
    s_k = E_unit * s_d * dx
    b0_k = E_unit * b_d * dx
    bext_k = b_ext * t_yr * dx
    n_k = s_k + b0_k + bext_k

    def q0_at(dE):
        bd_sh = b_d if dE == 0.0 else convolved_beta_unit(x - dE, ms, Usq, sigma)
        bk_base = E_unit * bd_sh * dx
        A = np.sum(np.maximum(n_k - bext_k, 0.0)) / np.maximum(np.sum(bk_base), 1e-300)
        for _ in range(3):
            mu = A * bk_base + bext_k
            m = mu > 1e-300
            f = np.sum(bk_base[m] * (n_k[m] / mu[m] - 1.0))
            df = -np.sum((bk_base[m]**2) * n_k[m] / (mu[m]**2))
            if abs(df) < 1e-300:
                break
            step = -f / df
            A = max(0.5, min(1.5, A + step))
            if abs(step) < 1e-12:
                break
        mu = A * bk_base + bext_k
        m = (n_k > 1e-300) & (mu > 1e-300)
        eps = (n_k[m] - mu[m]) / mu[m]
        term = np.where(np.abs(eps) < 1e-4,
                        mu[m] * (0.5 * eps**2 - (1.0 / 6.0) * eps**3 + (1.0 / 12.0) * eps**4),
                        n_k[m] * np.log(n_k[m] / mu[m]) - (n_k[m] - mu[m]))
        return max(0.0, 2.0 * np.sum(term))

    q_unp = q0_at(0.0)
    if (not profile_ep) or q_unp < 1e-6:
        return np.sqrt(q_unp)
    bound = min(0.2 * sigma, 2e-3)
    res = minimize_scalar(q0_at, bounds=(-bound, bound), method="bounded", options={"xatol": 1e-10})
    return np.sqrt(min(q_unp, max(0.0, res.fun)))

def solve_discovery(ordering, m0_eV, fwhm_eV, nature="Majorana", b_ext=1e-2, t_yr=3.0, S_res_min=10.0, profile_ep=False):
    ms, Usq = get_nu_masses_and_U(ordering, m0_eV)
    sigma = fwhm_eV / FWHM_FACTOR
    x, dx = make_grid(ms, sigma)
    s_d = convolved_cnb_unit(x, ms, Usq, sigma, nature=nature, clustering=True)
    b_d = convolved_beta_unit(x, ms, Usq, sigma)

    def zf(lE):
        return profiled_Z0(10.0**lE, x, dx, s_d, b_d, ms, Usq, sigma, b_ext, t_yr, profile_ep=False) - 5.0

    if zf(10.0) < 0:
        return np.inf, np.inf, 0.0, np.inf
    lE0 = brentq(zf, -2.0, 10.0, xtol=1e-4)
    if profile_ep:
        def zp(lE):
            return profiled_Z0(10.0**lE, x, dx, s_d, b_d, ms, Usq, sigma, b_ext, t_yr, profile_ep=True) - 5.0
        lE_plr = lE0 if zp(lE0) >= 0 else brentq(zp, lE0, 10.0, xtol=1e-4)
    else:
        lE_plr = lE0
    E_plr = 10.0**lE_plr

    if np.any(s_d > b_d):
        def S_res_at(E):
            sk = E * s_d * dx; bk = E * b_d * dx + b_ext * t_yr * dx
            return np.sum(sk[sk >= bk])
        if S_res_at(E_plr) >= S_res_min:
            E_spec = E_plr
        elif S_res_at(1e10) < S_res_min:
            E_spec = np.inf
        else:
            E_spec = max(E_plr, 10.0**brentq(lambda lE: S_res_at(10.0**lE) - S_res_min, lE_plr, 10.0, xtol=1e-5))
    else:
        E_spec = np.inf

    f_res = np.sum((s_d * dx)[s_d > b_d]) / np.sum(s_d * dx)
    M_plr  = 100.0 * E_plr  / (R_UNIT_100g_3H * TAU_EFF_3H_3YR)
    M_spec = 100.0 * E_spec / (R_UNIT_100g_3H * TAU_EFF_3H_3YR)
    return M_plr, M_spec, f_res, E_spec

print("\nPhase Diagram (t=3 yr, b_ext=1e-2 yr^-1 eV^-1, S_res>=10):")
print(f"{'FWHM':5s} | {'NO0 M_PLR':9s} | {'NO0 M_spec(M)':13s} | {'NO0 M_spec(D)':13s} | {'f_res':7s} | {'NO15 M_spec(M)':14s} | {'IO0 M_spec(M)':13s} | {'NO0/IO0':7s}")
phase_rows = {}
for fw in [1.0, 2.0, 3.0, 4.0, 5.0, 7.0, 10.0, 15.0, 20.0, 22.0, 25.0, 30.0]:
    mp, msM, fres, E_s = solve_discovery("NO", 0.0,   fw * 1e-3, "Majorana", profile_ep=(fw in [3.0, 15.0, 25.0]))
    _,  msD, _,    _   = solve_discovery("NO", 0.0,   fw * 1e-3, "Dirac")
    _,  ms15, _,   _   = solve_discovery("NO", 0.015, fw * 1e-3, "Majorana")
    _,  msIO, _,   _   = solve_discovery("IO", 0.0,   fw * 1e-3, "Majorana")
    phase_rows[fw] = (mp, msM, msD, fres, ms15, msIO)
    print(f"{fw:5.1f} | {mp:9.1f} | {msM:13.1f} | {msD:13.1f} | {fres:7.4f} | {ms15:14.1f} | {msIO:13.1f} | {msM/msIO:7.2f}")

# Assert key bimodal cliff milestones
assert 135.0 < phase_rows[3.0][1] < 142.0   # nu_2 unlock (~138 g Maj)
assert 1780.0 < phase_rows[15.0][1] < 1850.0 # nu_3 window (~1816 g Maj)
assert 40.0 < phase_rows[15.0][5] < 43.0    # IO (~41.6 g Maj)
assert phase_rows[15.0][1] / phase_rows[15.0][5] > 43.0  # >43x penalty of minimal NO vs IO
assert phase_rows[15.0][1] / phase_rows[3.0][1] > 13.0   # >13x mass drop across nu_2 unlock cliff

# 3-sigma Dirac-vs-Majorana discrimination with 0% and 10% clustering/XS systematic
def solve_DM_3sigma(ordering, m0_eV, fwhm_eV, sigma_sys=0.10, b_ext=1e-2, t_yr=3.0):
    ms, Usq = get_nu_masses_and_U(ordering, m0_eV)
    sigma = fwhm_eV / FWHM_FACTOR
    x, dx = make_grid(ms, sigma)
    sM_d = convolved_cnb_unit(x, ms, Usq, sigma, "Majorana", True)
    sD_d = convolved_cnb_unit(x, ms, Usq, sigma, "Dirac",    True)
    b_d  = convolved_beta_unit(x, ms, Usq, sigma)
    m = sD_d > 1e-10
    sM = sM_d[m] * dx[m]; sD = sD_d[m] * dx[m]; bd = b_d[m] * dx[m]; bex = b_ext * t_yr * dx[m]

    def Z_DM(E):
        no = E * (sM + bd) + bex; bk = E * bd + bex; sDk = E * sD
        def q_th(th):
            mu = th * sDk + bk
            ll = 2.0 * np.sum(np.where(no > 0, no * np.log(no / np.maximum(mu, 1e-300)) - (no - mu), mu))
            return ll + (((th - 1.0) / sigma_sys)**2 if sigma_sys > 0 else 0.0)
        q = q_th(1.0) if sigma_sys == 0.0 else minimize_scalar(q_th, bounds=(0.5, 2.5), method="bounded").fun
        return np.sqrt(max(0.0, q))

    lE = brentq(lambda x_: Z_DM(10.0**x_) - 3.0, -1.0, 9.0, xtol=1e-5)
    return 100.0 * (10.0**lE) / (R_UNIT_100g_3H * TAU_EFF_3H_3YR)

print("\n3-sigma Dirac-vs-Majorana discrimination (M_3H in g, t=3 yr, b_ext=1e-2):")
for fw in [3.0, 15.0, 20.0]:
    dm0 = solve_DM_3sigma("NO", 0.0,   fw * 1e-3, 0.0)
    dm1 = solve_DM_3sigma("NO", 0.0,   fw * 1e-3, 0.10)
    dm2 = solve_DM_3sigma("NO", 0.015, fw * 1e-3, 0.10)
    dm3 = solve_DM_3sigma("IO", 0.0,   fw * 1e-3, 0.10)
    print(f"  FWHM={fw:4.1f} meV: NO(0) sys0%={dm0:6.1f} g, sys10%={dm1:6.1f} g | NO(15) sys10%={dm2:5.1f} g | IO(0) sys10%={dm3:5.1f} g")

# 8-isotope mass, activity, foil-area & 237U background audit
_, _, _, E_no15_M = solve_discovery("NO", 0.0, 0.015, "Majorana")
_, _, _, E_no15_D = solve_discovery("NO", 0.0, 0.015, "Dirac")
_, _, _, E_no03_M = solve_discovery("NO", 0.0, 0.003, "Majorana")
_, _, _, E_io15_M = solve_discovery("IO", 0.0, 0.015, "Majorana")

print("\n8-Isotope 5-sigma + S_res>=10 Required Target Mass (t=3 yr, b_ext=1e-2):")
ISOS_MATRIX = [
    ("3H (atomic)",      3.016049,   12.32,   3.834e-45,       1.0,    None),
    ("241Pu (impulse)",  241.05685,  14.4,    1.52e-45,        1.0,    2e20),
    ("241Pu (ZPL 9.8%)", 241.05685,  14.4,    1.52e-45,        0.0983, 2e20),
    ("171Tm",            170.93643,  1.9216,  1.12e-46,        1.0,    2e20),
    ("151Sm",            150.91993,  88.8,    4.77e-48,        1.0,    2e20),
    ("106Ru",            105.90733,  1.0228,  2.94e-45,        1.0,    2e20),
    ("63Ni",             62.92967,   100.1,   6.90e-48,        1.0,    2e20),
    ("187Re",            186.95575,  4.33e10, 2.16e-52,        1.0,    2e20),
    ("163Ho (EC)",       162.92873,  4570.0,  BAR_SIGMA_163HO, 1.0,    None),
]
print(f"{'Isotope':17s} | {'NO15 M (kg)':11s} | {'NO15 D (kg)':11s} | {'NO3 M (kg)':10s} | {'IO15 M (kg)':11s} | {'Act NO15(Bq)':12s} | {'Area(m^2)':10s}")
t_yr = 3.0
iso_out = {}
for name, A, thalf, bsig, feff, n2d in ISOS_MATRIX:
    tau_eff = (thalf / np.log(2.0)) * (1.0 - 2.0**(-t_yr / thalf)) if thalf < 1e7 else t_yr
    R_1kg = (1000.0 * N_A / A) * (bsig * feff) * C_CM_S * N0_CM3 * SEC_PER_YR
    m15M = E_no15_M / (R_1kg * tau_eff)
    m15D = E_no15_D / (R_1kg * tau_eff)
    m03M = E_no03_M / (R_1kg * tau_eff)
    mIO  = E_io15_M / (R_1kg * tau_eff)
    N15 = m15M * 1000.0 * N_A / A
    act = N15 * (np.log(2.0) / (thalf * SEC_PER_YR))
    area = f"{N15/n2d:.2e}" if n2d is not None else "trap/calor"
    iso_out[name] = (m15M, m15D, m03M, mIO, act)
    print(f"{name:17s} | {m15M:11.3e} | {m15D:11.3e} | {m03M:10.3e} | {mIO:11.3e} | {act:12.2e} | {area:>10s}")

# Secular-equilibrium 237U beta background in 362 kg 241Pu (BR_alpha = 2.45e-5, Q_beta(237U) ~ 248 keV dominant)
act_Pu_NO15 = iso_out["241Pu (impulse)"][4]
b_237U_eV_yr = (2.45e-5 * act_Pu_NO15 * SEC_PER_YR) / 2.48e5
print(f"241Pu (362 kg) secular-equilibrium 237U beta background at 20.8 keV: ~{b_237U_eV_yr:.2e} yr^-1 eV^-1")
pix_Ho_15 = iso_out["163Ho (EC)"][4] / 300.0
pix_Ho_03 = (iso_out["163Ho (EC)"][4] * (iso_out["163Ho (EC)"][2] / iso_out["163Ho (EC)"][0])) / 300.0
print(f"163Ho calorimeter pixel count at 300 Bq/pixel: {pix_Ho_15:.2e} (NO 15 meV), {pix_Ho_03:.2e} (NO 3 meV)")

# External background sensitivity check (NO m1=0, Majorana, t=3 yr)
print("\nExternal background sensitivity M_spec (M_PLR) in g of 3H (NO m1=0, Maj, t=3 yr):")
for fw in [3.0, 15.0, 20.0]:
    parts = []
    for bext in [1e-4, 1e-2, 1.0, 10.0, 100.0]:
        mp_b, ms_b, _, _ = solve_discovery("NO", 0.0, fw * 1e-3, "Majorana", b_ext=bext)
        parts.append(f"b={bext:.0e}:{ms_b:.0f}({mp_b:.0f})g")
    print(f"  FWHM={fw:4.1f} meV: " + " | ".join(parts))

# ==============================================================================
# 4. DEC 2026 NON-CAPTURE BENCHMARK AUDIT (NuFIT 7.0 minimal NO, m1=0)
# ==============================================================================
print("\n=== SECTION 4: DEC 2026 NON-CAPTURE BENCHMARK AUDIT (NuFIT 7.0 minimal NO, m1=0) ===")
ms_no, Usq_no = get_nu_masses_and_U("NO", 0.0)
p_typ = 3.1514 * T_NU_EV  # 0.5283 meV
E_no = np.sqrt(p_typ**2 + ms_no**2)
beta_no = p_typ / E_no
beta_earth = 1.23e-3
G_F_EV2 = 1.1663788e-5 * 1e-18  # eV^-2 (CODATA/PDG)
EV_PER_G = 1.0 / 1.78266192162e-33

# 4a. Stodolsky spin-torque (Bauer & Shergold 2207.12413 Eqs. (5.38)-(5.39), (5.42)-(5.43)):
# First verify by explicit 4x4 Weyl-basis Dirac algebra that nu_L and nubar_R have EXACTLY
# OPPOSITE matrix elements of :nubar gamma^3 (1 - gamma^5) nu:, so a standard CP/helicity-symmetric
# CnuB (n(nu_L^D)=n(nubar_R^D) for Dirac; n(nu_L^M)=n(nu_R^M) for Majorana) gives ZERO Stodolsky torque!
I2 = np.eye(2, dtype=complex); Z2 = np.zeros((2, 2), dtype=complex)
s2 = np.array([[0, -1j], [1j, 0]], dtype=complex)
s3 = np.array([[1, 0], [0, -1]], dtype=complex)
g0 = np.block([[Z2, I2], [I2, Z2]])
g2 = np.block([[Z2, s2], [-s2, Z2]])
g3 = np.block([[Z2, s3], [-s3, Z2]])
g5 = np.block([[-I2, Z2], [Z2, I2]])
m_chk, p_chk = 0.05, 0.02
E_chk = np.sqrt(m_chk**2 + p_chk**2); b_chk = p_chk / E_chk
uL_chk = np.concatenate([np.sqrt(E_chk + p_chk) * np.array([0, 1]), np.sqrt(E_chk - p_chk) * np.array([0, 1])])
uR_chk = np.concatenate([np.sqrt(E_chk - p_chk) * np.array([1, 0]), np.sqrt(E_chk + p_chk) * np.array([1, 0])])
vR_chk = 1j * g2 @ uR_chk.conj()
me_nuL    =  ((uL_chk.conj() @ g0) @ g3 @ (np.eye(4) - g5) @ uL_chk).real / (2.0 * E_chk)
me_nubarR = -((vR_chk.conj() @ g0) @ g3 @ (np.eye(4) - g5) @ vR_chk).real / (2.0 * E_chk)
assert abs(me_nuL - (1.0 + b_chk)) < 1e-12 and abs(me_nubarR + (1.0 + b_chk)) < 1e-12
assert abs(me_nuL + me_nubarR) < 1e-12  # Exact CP cancellation of nu_L + nubar_R!

# Benchmark under Bauer & Shergold (2207.12413 Sec. 7, Eqs. (5.38)-(5.39), (5.42)-(5.43)):
# maximally asymmetric 100% nu_L-only background (zero nubar_R / nu_R), 208Pb A/Z = 208/82,
# R = 1 cm, N_m = 2, a_0 = 1e-15 cm s^-2, Planck beta_earth = 1.23e-3, including lab-frame
# helicity-flip suppression (1 - 2 P_F(beta_earth)) with P_F = arcsin(beta_earth/beta_i)/pi.
A_ii = Usq_no - 0.5  # g_A^e = -1/2
R_nat = 1.0 / HBAR_C_EV_CM
a0_nat = 1e-15 * HBAR_C_EV_CM / (C_CM_S**2)
mA_nat = 1.0 * EV_PER_G
pref_stod_exact = (2.0 * np.sqrt(2.0) * np.pi**2 / (ZETA3 * (T_NU_EV**3) * G_F_EV2)) * (mA_nat / N_A) * (R_nat / 2.0) * (a0_nat / beta_earth)
# Cross-check BS22 Eq. (5.42) prefactor at beta_earth^CMB = 1e-3 (published: 2.18e11):
assert abs(pref_stod_exact * (beta_earth / 1e-3) - 2.18e11) / 2.18e11 < 0.01
PF_no = np.where(beta_earth < beta_no, np.arcsin(beta_earth / beta_no) / np.pi, 0.5)
stod_RHS_D = pref_stod_exact * (208.0 / 82.0)
stod_RHS_M = 0.5 * stod_RHS_D
# For 100% nu_L-only: Dirac has helicity term (1 - 2 P_F)(3 - beta^2)/beta + vector term 2(2 - beta^2);
# Majorana has only helicity term (1 - 2 P_F)(3 - beta^2)/beta (with half RHS).
stod_LHS_D_asym = abs(np.sum(A_ii * ((1.0 - 2.0 * PF_no) * (3.0 - beta_no**2) / beta_no + 2.0 * (2.0 - beta_no**2))))
stod_LHS_M_asym = abs(np.sum(A_ii * ((1.0 - 2.0 * PF_no) * (3.0 - beta_no**2) / beta_no)))
eta_stod_D_asym = stod_RHS_D / stod_LHS_D_asym
eta_stod_M_asym = stod_RHS_M / stod_LHS_M_asym
print(f"[PASS] Weyl 4x4 Dirac algebra confirms nu_L + nubar_R Stodolsky cancellation (me_nuL={me_nuL:+.4f}, me_nubarR={me_nubarR:+.4f})")
print(f"Stodolsky torque (208Pb A/Z, a0=1e-15 cm/s^2): standard symmetric CnuB -> infinity (0) for BOTH Dirac & Majorana;")
print(f"                 maximally asymmetric 100% nu_L-only (BS22 Sec. 7, beta_E=1.23e-3): Dirac eta_min = {eta_stod_D_asym:.2e}, Majorana = {eta_stod_M_asym:.2e}")
assert 3.0e9 < eta_stod_D_asym < 3.6e9 and 1.5e9 < eta_stod_M_asym < 1.9e9

# 4b. Coherent elastic NC scattering (Bauer & Shergold 2207.12413 Eqs. (2.8), (5.45), (5.59)-(5.60)):
#     208Pb (spin-0 J^pi=0^+ => Q_A = 0; nuclear-only eps=0, as paired atomic electrons also have zero
#     coherent axial coupling and contribute <0.5% via g_V^e), rho=11.34 g/cm^3, a0=1e-15 cm s^-2.
QV_A = (208.0 - 2.0 * 82.0 * (1.0 - 2.0 * 0.2312)) / 208.0  # 0.5761
QA_A_BS = (208.0 - 2.0 * 82.0) / 208.0                       # 0.2115 (BS22 Eq. 5.45 proxy; true spin-0 208Pb has Q_A = 0)
dp_no = (beta_earth / 3.0) * E_no * (4.0 - beta_no**2)       # BS22 Eq. (2.8) exact flux-averaged momentum transfer
rho_nat = 11.34 * EV_PER_G * (HBAR_C_EV_CM**3)
pref_coh_D = (4.0 / (3.0 * ZETA3)) * ((mA_nat / N_A)**2) * (a0_nat / ((T_NU_EV**3) * (G_F_EV2**2) * rho_nat))
pref_coh_M = 0.5 * pref_coh_D
assert abs(pref_coh_D - 6.70e14) / 6.70e14 < 0.01  # Cross-check BS22 Eq. (5.59) prefactor 6.70e14
# Dirac: nu_L (A_- = 1+beta) + nubar_R (A_+ = 1+beta) => 2*(1 + beta_i)
coh_LHS_D_true = np.sum((dp_no / p_typ**2) * (QV_A**2) * E_no * 2.0 * (1.0 + beta_no))
# Majorana: nu_L + nu_R => factor 2
coh_LHS_M_true = np.sum((dp_no / p_typ**2) * (beta_no**2 * QV_A**2) * E_no * 2.0)
coh_LHS_M_BS   = np.sum((dp_no / p_typ**2) * (beta_no**2 * QV_A**2 + 3.0 * (2.0 - beta_no**2) * QA_A_BS**2) * E_no * 2.0)
eta_coh_D = pref_coh_D / coh_LHS_D_true
eta_coh_M_true = pref_coh_M / coh_LHS_M_true
eta_coh_M_BS   = pref_coh_M / coh_LHS_M_BS
print(f"Coherent NC scattering (208Pb spin-0 Q_A=0, eps=0, a0=1e-15 cm/s^2): Dirac eta_min = {eta_coh_D:.2e}, Majorana eta_min = {eta_coh_M_true:.2e} (with BS22 Q_A=A-2Z: {eta_coh_M_BS:.2e})")
assert 6.0e13 < eta_coh_D < 7.2e13 and 1.0e17 < eta_coh_M_true < 1.3e17

# 4c. Ion storage ring resonant bound-beta capture (Bauer & Shergold 2207.12413 Eq. (5.84), Sec. 7):
#     Fully ionized 157Gd^{64+} (I = Z = 64, Q = 10.95 keV, (2J_P+1)/(2J_D+1) = 1, B_DP ~ 1)
#     on nu_3 = 50.06 meV, N = 25 (5-sigma), x = 8.91e-8 (t = 1 yr), delta_b = 1e-4,
#     boosted-frame neutrino Doppler width delta_nu3 = 0.291 meV / E_nu3 (2207.12413 L795-797).
Q_Gd = 10.95e3  # eV
E_nu3 = E_no[2]  # 50.064 meV
gamma_b_Gd = Q_Gd / E_nu3
E_beam_TeV_u = gamma_b_Gd * U_EV / 1e12
I_Gd = 64.0     # fully ionized 157Gd^{64+} (BS22 L772 & Eq. 5.84)
x_Gd = 8.91e-8  # BS22 Sec. 7 value at t = 1 yr
delta_b = 1e-4
delta_nu3 = 0.291e-3 / E_nu3  # 5.81e-3 (BS22 Eq. 5.73, boosted rest-frame Doppler spread)
RHS_acc = 9.58e6 * 25.0 * (I_Gd**2) * (10.95 / 10.0)**7 * (0.010 / E_nu3)**4 * ((1.0 - np.exp(-1.0)) / x_Gd)
LHS_acc_D = Usq_no[2] / np.sqrt(delta_nu3**2 + delta_b**2)
eta_acc_D = RHS_acc / LHS_acc_D
eta_acc_M = 0.5 * eta_acc_D
print(f"Ion storage ring (157Gd^64+ RBb on nu_3, gamma={gamma_b_Gd:.2e}, {E_beam_TeV_u:.0f} TeV/u, I=64, delta_nu={delta_nu3:.2e}): Dirac eta_min = {eta_acc_D:.2e}, Majorana = {eta_acc_M:.2e}")
assert 4.5e15 < eta_acc_D < 6.5e15 and 2.2e15 < eta_acc_M < 3.3e15

# 4d. Spherical Earth refractive asymmetry tunneling parameter (Kalia 2404.11664: delta^(3/2) k R_earth >> 1 required)
delta_ref = 1e-8
R_earth_cm = 6.371e8
k_nu_cm = p_typ / HBAR_C_EV_CM
kalia_param = (delta_ref**1.5) * k_nu_cm * R_earth_cm
print(f"Kalia (2404.11664) spherical-Earth tunneling parameter delta^(3/2) k R_earth = {kalia_param:.3f} (<< 1; >> 1 required for flat-Earth limit -> asymmetry O(delta) ~ 1e-8)")
assert kalia_param < 0.05

elapsed = time.time() - t_start
print(f"\nALL ASSERTIONS PASSED SUCCESSFULLY in {elapsed:.2f} s.")
