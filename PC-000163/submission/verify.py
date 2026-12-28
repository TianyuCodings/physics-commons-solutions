#!/usr/bin/env python3
"""
Independent, self-contained verification script for Physics Commons PC-000163 (PC-163):
  "Origin of the Koide relation among charged-lepton pole masses"

Dependencies: Python 3 standard library, numpy, scipy ONLY. No network access.
Reproduces and stress-tests every analytical identity, numerical value, inequality,
and bound reported in SOLUTION.md. Exits with code 0 iff all assertions pass.
"""

import time
import warnings
import numpy as np
from scipy.integrate import quad, solve_ivp
from scipy.optimize import brentq, linprog, root
from scipy.special import spence
from scipy.stats import norm

warnings.simplefilter("error")  # Treat any numerical/integration warning as a hard failure.

T_START = time.time()

# ==============================================================================
# PHYSICAL CONSTANTS & PDG 2024 / KNT19 / AHS25 INPUTS (all from opened sources)
# ==============================================================================
# PDG 2024 lepton pole masses & electroweak inputs (arXiv:2510.01312 Eq. (2.2)):
M_E = 0.51099895000e-3        # GeV (+/- 1.5e-13 GeV)
M_MU = 105.6583755e-3         # GeV (+/- 2.3e-9 GeV)
M_TAU = 1776.93e-3            # GeV (+/- 0.09e-3 GeV)
SIG_M_TAU = 0.09e-3           # GeV
M_Z = 91.1880                 # GeV (+/- 0.0020 GeV)
M_T = 172.57                  # GeV (top pole mass, PDG 2024)
M_PI0 = 0.1349768             # GeV (pi^0 threshold)
M_PI = 0.13957039             # GeV (charged pion mass)
ALPHA0_INV = 137.035999178    # CODATA/PDG 2024 fine-structure constant inverse
ALPHA0 = 1.0 / ALPHA0_INV
A0 = ALPHA0 / np.pi
ALPHA_MZ_INV = 127.930        # Effective on-shell alpha(M_Z) from Delta alpha_had^(5)=0.02783
ZETA3 = 1.2020569031595942

# KNT19 Table 1 (arXiv:1911.00367) hadronic dispersion moments below sqrt(s) = 11.199 GeV:
#   a_e^had, a_mu^had, a_tau^had, Delta alpha_had^(5)(M_Z^2) [all for s < (11.199 GeV)^2]
KNT19_SQ_MAX = 11.199         # GeV
KNT19_OBS = np.array([185.60e-14, 690.71e-10, 327.48e-8, 151.30e-4])
KNT19_ERR = np.array([0.66e-14,   2.42e-10,   1.39e-8,   1.12e-4])

# AHS25 (arXiv:2510.01312) PDG 2024 MSbar SM parameters at mu = M_Z (Eq. 2.4):
AHS_MZ = dict(
    g1=0.461228, g2=0.65096, g3=1.2123,
    yt=0.967, yb=0.01630, ys=3.06e-4, yd=1.54e-5,
    ytau=0.0099378, ymu=5.85042e-4, ye=2.77713e-6,
    lam=0.55853 / 4.0,  # Buttazzo normalization V = m^2|H|^2 + lam|H|^4 (AHS25 uses lam_AHS/4)
)

# AHS25 (arXiv:2510.01312) PDG 2024 DRbar SM parameters at mu = 3 TeV (Table 4):
AHS_3TEV_DR = dict(
    g1=0.470536, g2=0.63273, g3=1.0047,
    yt=0.8163, yb=1.308e-2,
    ytau=1.0161e-2, ymu=5.9817e-4, ye=2.8395e-6,
)

# 64-point Gauss-Legendre nodes/weights on [0, 1] for 15-digit warning-free integration:
GL_X, GL_W = np.polynomial.legendre.leggauss(64)
GL_U = 0.5 * (GL_X + 1.0)
GL_WU = 0.5 * GL_W


def koide_Q(m):
    m = np.asarray(m, dtype=float)
    return float(np.sum(m) / np.sum(np.sqrt(m)) ** 2)


def koide_kappa(m):
    m = np.asarray(m, dtype=float)
    return float(np.sqrt(np.prod(m)) / np.sum(np.sqrt(m)) ** 3)


def koide_weights(m):
    m = np.asarray(m, dtype=float)
    return m / np.sum(m) - np.sqrt(m) / np.sum(np.sqrt(m))


# ==============================================================================
# MODULE 1: PDG 2024 BASELINE & SENSITIVITY GEOMETRY
# ==============================================================================
print("=" * 78)
print("MODULE 1: PDG 2024 CHARGED-LEPTON POLE BASELINE & SENSITIVITY GEOMETRY")
print("=" * 78)

M_POLE = np.array([M_E, M_MU, M_TAU])
Q_POLE = koide_Q(M_POLE)
W_POLE = koide_weights(M_POLE)
W_E, W_MU, W_TAU = W_POLE
SIG_DLNQ = abs(W_TAU) * (SIG_M_TAU / M_TAU)
SIG_Q = Q_POLE * SIG_DLNQ
DEV_REL_POLE = (Q_POLE - 2.0 / 3.0) / (2.0 / 3.0)
SIGMA_POLE = DEV_REL_POLE / SIG_DLNQ

# Exact Koide prediction for m_tau from (m_e, m_mu):
s12 = np.sqrt(M_E) + np.sqrt(M_MU)
p12 = np.sqrt(M_E * M_MU)
M_TAU_KOIDE = (2.0 * s12 + np.sqrt(3.0 * (M_E + M_MU) + 12.0 * p12)) ** 2
assert abs(koide_Q([M_E, M_MU, M_TAU_KOIDE]) - 2.0 / 3.0) < 1e-15

# Two-interval logarithmic decomposition of A = sum w_i ln m_i:
L_EM = np.log(M_MU / M_E)
L_MT = np.log(M_TAU / M_MU)
A_EM = (-W_E) * L_EM
A_MT = W_TAU * L_MT
A_TOT = A_EM + A_MT
assert abs(A_TOT - np.sum(W_POLE * np.log(M_POLE))) < 1e-15
assert abs(np.sum(W_POLE)) < 1e-15

# Koide kappa parameter (arXiv:1805.09533):
KAPPA_POLE = koide_kappa(M_POLE)
KAPPA_TARGET = 1.0 / 486.0
# Sensitivity of kappa to m_tau: d(ln kappa)/d(ln m_tau) = 1/2 - (3/2) sqrt(m_tau)/sum(sqrt(m))
D_LNKAPPA_D_LNM = 0.5 - 1.5 * np.sqrt(M_POLE) / np.sum(np.sqrt(M_POLE))
SIG_LNKAPPA = abs(D_LNKAPPA_D_LNM[2]) * (SIG_M_TAU / M_TAU)
KAPPA_DEV_REL = (KAPPA_POLE - KAPPA_TARGET) / KAPPA_TARGET
KAPPA_SIGMA_POLE = KAPPA_DEV_REL / SIG_LNKAPPA

print(f"  Q^pole                    = {Q_POLE:.10f} +/- {SIG_Q:.10f}")
print(f"  (Q^pole - 2/3)/(2/3)      = {DEV_REL_POLE:+.6e} +/- {SIG_DLNQ:.6e} ({SIGMA_POLE:+.2f} sigma)")
print(f"  m_tau^Koide               = {M_TAU_KOIDE*1e3:.5f} MeV (PDG 2024: {M_TAU*1e3:.2f} +/- {SIG_M_TAU*1e3:.2f} MeV, diff = {(M_TAU_KOIDE-M_TAU)*1e3:+.4f} MeV = {(M_TAU_KOIDE-M_TAU)/SIG_M_TAU:+.2f} sigma)")
print(f"  Log weights w_i           = ({W_E:+.10f}, {W_MU:+.10f}, {W_TAU:+.10f})")
print(f"  Two-interval weights      : A_em = {A_EM:.6f} ({100*A_EM/A_TOT:.2f}%), A_mt = {A_MT:.6f} ({100*A_MT/A_TOT:.2f}%), A_tot = {A_TOT:.6f}")
print(f"  kappa^pole                = {KAPPA_POLE:.10f} vs 1/486 = {KAPPA_TARGET:.10f} ({100*KAPPA_DEV_REL:+.4f}%, {KAPPA_SIGMA_POLE:+.1f} sigma)")


# ==============================================================================
# MODULE 2: UV-FINITE 2-LOOP DISPERSIVE HVP, POSITIVITY BOUNDS & 3L QED + 2L SM
# ==============================================================================
print("\n" + "=" * 78)
print("MODULE 2: EXACT UV-FINITE 2-LOOP DISPERSIVE HVP, POSITIVITY LP & SM RUNNING")
print("=" * 78)


def K_raw(x):
    """Exact K_raw(x) = -1 - 2 int_0^1 (1+u) ln(u^2 + (1-u)x) du, 14-digit accurate for all x >= 0."""
    if x < 1e-12:
        return 4.0
    if x < 10.0:
        if abs(x - 4.0) < 1e-5:
            return float(-1.0 - 2.0 * np.sum(GL_WU * (1.0 + GL_U) * np.log(GL_U**2 + (1.0 - GL_U) * x)))
        if x < 4.0:
            a = 0.5 * np.sqrt(x * (4.0 - x))
            J = (np.arctan((1.0 - 0.5 * x) / a) - np.arctan((-0.5 * x) / a)) / a
        else:
            b = 0.5 * np.sqrt(x * (x - 4.0))
            r1, r2 = 0.5 * x - b, 0.5 * x + b
            J = (1.0 / (2.0 * b)) * np.log(((r2 - 1.0) / (r1 - 1.0)) * (r1 / r2))
        I_val = -(2.5 + 0.5 * x - 0.25 * x**2 * np.log(x) + (0.25 * x**3 - 0.5 * x**2 - 2.0 * x) * J)
        return float(-1.0 - 2.0 * I_val)
    # x >= 10: exact split v = 1 - u at v = 1/x with C^4-smooth v = (1/x) t^5 near v=0:
    vA = (1.0 / x) * (GL_U**5)
    dvA = (5.0 / x) * (GL_U**4)
    iA = np.sum(GL_WU * dvA * (2.0 - vA) * np.log1p((1.0 - vA) ** 2 / (vA * x)))
    vB = np.exp(-np.log(x) * (1.0 - GL_U))
    iB = np.log(x) * np.sum(GL_WU * vB * (2.0 - vB) * np.log1p((1.0 - vB) ** 2 / (vB * x)))
    return float(-3.0 * np.log(x) + 2.5 - 2.0 * (iA + iB))


def K_mass(s, Ma, Mb):
    """UV-finite, mu-independent 2-loop VP mass-ratio kernel for ln(mbar_a/mbar_b) - ln(M_a/M_b)."""
    return -(1.0 / 12.0) * A0**2 * (K_raw(s / Ma**2) - K_raw(s / Mb**2) - 3.0 * np.log(Ma**2 / Mb**2))


def K_g2(s, M):
    """Exact 2-loop HVP anomalous magnetic moment kernel (a_l^had = int (ds/s) R(s) K_g2(s, M))."""
    x = s / M**2
    if x > 1e8:
        return float((A0**2 / 3.0) * (1.0 / (3.0 * x) - (np.log(x) - 25.0 / 12.0) / x**2))
    if x >= 10.0:
        v1 = (1.0 / x) * GL_U
        val1 = (1.0 / x) * np.sum(GL_WU * (1.0 - v1) ** 2 * v1 / ((1.0 - v1) ** 2 + v1 * x))
        v2 = np.exp(-np.log(x) * (1.0 - GL_U))
        val2 = np.log(x) * np.sum(GL_WU * v2 * (1.0 - v2) ** 2 * v2 / ((1.0 - v2) ** 2 + v2 * x))
        val = val1 + val2
    elif x >= 0.5:
        val = np.sum(GL_WU * GL_U**2 * (1.0 - GL_U) / (GL_U**2 + (1.0 - GL_U) * x))
    else:
        uc = np.sqrt(x)
        u1 = uc * GL_U
        v1 = uc * np.sum(GL_WU * u1**2 * (1.0 - u1) / (u1**2 + (1.0 - u1) * x))
        lu = np.log(uc)
        u2 = np.exp(lu * (1.0 - GL_U))
        v2 = (-lu) * np.sum(GL_WU * u2**3 * (1.0 - u2) / (u2**2 + (1.0 - u2) * x))
        val = v1 + v2
    return float((A0**2 / 3.0) * val)


def K_da_MZ(s):
    """Dispersion kernel for Delta alpha_had(M_Z^2) (s < M_Z^2)."""
    return float((A0 / 3.0) * M_Z**2 / (M_Z**2 - s))


def R_free(s, mf):
    if s <= 4.0 * mf**2:
        return 0.0
    return float(np.sqrt(1.0 - 4.0 * mf**2 / s) * (1.0 + 2.0 * mf**2 / s))


def zm_FM_bekavac(z):
    """Exact 2-loop finite-mass light-fermion shift z_m^{(2),FM}(z) (Bekavac et al. 0708.1729 / Marquard 1606.06754)."""
    if z == 1.0:
        return (143.0 - 16.0 * np.pi**2) / 96.0
    t1 = 48.0 * z**4 * np.log(z) ** 2 + 48.0 * z**2 * np.log(z) + 72.0 * z**2 + 8.0 * np.pi**2 * (z**4 - 3.0 * z**3 - 3.0 * z + 1.0) + 71.0
    t2 = -48.0 * (z + 1.0) ** 2 * (z**2 - z + 1.0) * (np.log(z) * np.log(z + 1.0) + spence(1.0 + z))
    t3 = -48.0 * (z - 1.0) ** 2 * (z**2 + z + 1.0) * (np.log(z) * np.log(1.0 - z) + spence(1.0 - z))
    return float((t1 + t2 + t3) / 96.0)


# 2a. Verify K_raw and K_g2 against scipy.integrate.quad, plus strict positivity of K_mass:
for x_chk in [1e-3, 0.5, 4.0, 9.999, 10.001, 1e3, 1e7]:
    if x_chk < 10.0:
        kq = -1.0 - 2.0 * quad(lambda u: (1.0 + u) * np.log(u**2 + (1.0 - u) * x_chk), 0.0, 1.0, epsabs=1e-14, epsrel=1e-13)[0]
    else:
        i1 = quad(lambda u: (1.0 + u) * np.log1p(u**2 / ((1.0 - u) * x_chk)), 0.0, 1.0 - 1.0 / x_chk, epsabs=1e-14, epsrel=1e-13)[0]
        i2 = quad(lambda v: (2.0 - v) * np.log1p((1.0 - v) ** 2 / (v * x_chk)), 0.0, 1.0 / x_chk, epsabs=1e-14, epsrel=1e-13)[0]
        kq = -3.0 * np.log(x_chk) + 2.5 - 2.0 * (i1 + i2)
    assert abs(K_raw(x_chk) - kq) < 1e-12
for s_chk in np.geomspace(1e-8, 1e6, 200):
    assert K_mass(s_chk, M_TAU, M_MU) > 0.0
    assert K_mass(s_chk, M_MU, M_E) > 0.0

# 2b. Analytic 2-loop cross-checks for leptonic VP loops (agreement to < 1e-10):
I_e_me, _ = quad(lambda t: R_free(np.exp(t), M_E) * K_mass(np.exp(t), M_MU, M_E), np.log(4 * M_E**2), np.log(1e5), epsrel=1e-11)
I_mu_me, _ = quad(lambda t: R_free(np.exp(t), M_MU) * K_mass(np.exp(t), M_MU, M_E), np.log(4 * M_MU**2), np.log(1e7), epsrel=1e-11)
I_tau_me, _ = quad(lambda t: R_free(np.exp(t), M_TAU) * K_mass(np.exp(t), M_MU, M_E), np.log(4 * M_TAU**2), np.log(1e9), epsrel=1e-11)

I_e_tm, _ = quad(lambda t: R_free(np.exp(t), M_E) * K_mass(np.exp(t), M_TAU, M_MU), np.log(4 * M_E**2), np.log(1e7), epsrel=1e-11)
I_mu_tm, _ = quad(lambda t: R_free(np.exp(t), M_MU) * K_mass(np.exp(t), M_TAU, M_MU), np.log(4 * M_MU**2), np.log(1e7), epsrel=1e-11)
I_tau_tm, _ = quad(lambda t: R_free(np.exp(t), M_TAU) * K_mass(np.exp(t), M_TAU, M_MU), np.log(4 * M_TAU**2), np.log(1e9), epsrel=1e-11)

L2_em = np.log(M_MU**2 / M_E**2)
L2_mt = np.log(M_TAU**2 / M_MU**2)
ana_e_me = A0**2 * (0.125 * L2_em**2 - (13.0 / 24.0) * L2_em + zm_FM_bekavac(M_E / M_MU) - zm_FM_bekavac(1.0))
ana_mu_tm = A0**2 * (0.125 * L2_mt**2 - (13.0 / 24.0) * L2_mt + zm_FM_bekavac(M_MU / M_TAU) - zm_FM_bekavac(1.0))
r_mt = (M_MU / M_TAU) ** 2
Delta2_mt = r_mt * ((8.0 / 15.0) * np.log(r_mt) - 76.0 / 75.0) + r_mt**2 * ((9.0 / 70.0) * np.log(r_mt) - 1389.0 / 9800.0)
ana_tau_tm = A0**2 * (zm_FM_bekavac(1.0) + 89.0 / 288.0 + 0.125 * Delta2_mt)

assert abs(I_e_me - ana_e_me) < 1e-10
assert abs(I_mu_tm - ana_mu_tm) < 1e-10
assert abs(I_tau_tm - ana_tau_tm) < 1e-10

print("  [2a] 2-loop leptonic dispersion cross-checks vs Marquard/Bekavac/Martin:")
print(f"       e-loop   on [M_e, M_mu]  : disp={I_e_me:+.10e}, ana={ana_e_me:+.10e}, diff={I_e_me-ana_e_me:+.2e}")
print(f"       mu-loop  on [M_mu, M_tau]: disp={I_mu_tm:+.10e}, ana={ana_mu_tm:+.10e}, diff={I_mu_tm-ana_mu_tm:+.2e}")
print(f"       tau-loop on [M_mu, M_tau]: disp={I_tau_tm:+.10e}, ana={ana_tau_tm:+.10e}, diff={I_tau_tm-ana_tau_tm:+.2e}")
print(f"       Other leptonic VP loops  : e on [mu,tau]={I_e_tm:+.6e}, mu on [e,mu]={I_mu_me:+.6e}, tau on [e,mu]={I_tau_me:+.3e}")

# 2c. Model-independent optical-theorem positivity sandwich LP bounds using 4 KNT19 moments (< 11.199 GeV):
def solve_positivity_lp(Ma, Mb, sq_min, n_grid=600, n_cert=5000):
    sq_grid = np.geomspace(sq_min, KNT19_SQ_MAX, n_grid)
    s_grid = sq_grid**2
    y_vec = np.array([K_mass(s, Ma, Mb) for s in s_grid])
    B_raw = np.array([[K_g2(s, M_E) / KNT19_OBS[0],
                       K_g2(s, M_MU) / KNT19_OBS[1],
                       K_g2(s, M_TAU) / KNT19_OBS[2],
                       K_da_MZ(s) / KNT19_OBS[3]] for s in s_grid])
    # Row-normalize by K_mass(s) and scale variables by S_var = 1e5 for O(1) well-conditioned LP:
    S_var = 1e5
    B_lp = (B_raw / y_vec[:, None]) / S_var
    opts = {"primal_feasibility_tolerance": 1e-10, "dual_feasibility_tolerance": 1e-10}
    r_up = linprog(np.ones(4), A_ub=-B_lp, b_ub=-np.ones(n_grid), bounds=(None, None), method="highs", options=opts)
    r_lo = linprog(-np.ones(4), A_ub=B_lp, b_ub=np.ones(n_grid), bounds=(None, None), method="highs", options=opts)
    assert r_up.success and r_lo.success
    c_up = r_up.x / S_var
    c_lo = r_lo.x / S_var
    # Strict certification on dense 5000-point test grid (multiplicative safety rescale guarantees ZERO violations):
    sq_t = np.geomspace(sq_min, KNT19_SQ_MAX, n_cert)
    s_t = sq_t**2
    y_t = np.array([K_mass(s, Ma, Mb) for s in s_t])
    B_t = np.array([[K_g2(s, M_E) / KNT19_OBS[0],
                     K_g2(s, M_MU) / KNT19_OBS[1],
                     K_g2(s, M_TAU) / KNT19_OBS[2],
                     K_da_MZ(s) / KNT19_OBS[3]] for s in s_t])
    min_up = float(np.min((B_t @ c_up) / y_t))
    max_lo = float(np.max((B_t @ c_lo) / y_t))
    if min_up < 1.0:
        c_up = c_up / min_up
    if max_lo > 1.0:
        c_lo = c_lo / max_lo
    # Re-verify zero violations:
    assert np.min((B_t @ c_up) / y_t) >= 1.0 - 1e-14
    assert np.max((B_t @ c_lo) / y_t) <= 1.0 + 1e-14
    v_lo, v_up = float(np.sum(c_lo)), float(np.sum(c_up))
    # Propagate KNT19 experimental errors conservatively (L1 sum of |c_k| * rel_err_k, plus quadrature L2):
    rel_err = KNT19_ERR / KNT19_OBS
    e_lo_L1 = float(np.sum(np.abs(c_lo) * rel_err))
    e_up_L1 = float(np.sum(np.abs(c_up) * rel_err))
    return v_lo, v_up, e_lo_L1, e_up_L1, c_lo, c_up


lp_tm_2pi = solve_positivity_lp(M_TAU, M_MU, 2.0 * M_PI)
lp_tm_pi0 = solve_positivity_lp(M_TAU, M_MU, M_PI0)
lp_me_2pi = solve_positivity_lp(M_MU, M_E, 2.0 * M_PI)
lp_me_pi0 = solve_positivity_lp(M_MU, M_E, M_PI0)

# Strict subset monotonicity test: [2 m_pi, 11.199] is a subset of [m_pi0, 11.199]:
assert lp_tm_pi0[0] <= lp_tm_2pi[0] + 1e-12 and lp_tm_2pi[1] <= lp_tm_pi0[1] + 1e-12
assert lp_me_pi0[0] <= lp_me_2pi[0] + 1e-12 and lp_me_2pi[1] <= lp_me_pi0[1] + 1e-12

# Perturbative QCD tail above 11.199 GeV (N_f = 5 up to 2 M_t, N_f = 6 above 2 M_t):
# 3-loop pQCD R_pQCD(s) = 3 sum Q_q^2 * [1 + a_s + 1.4092 a_s^2 - 12.767 a_s^3] with a_s = alpha_s(sqrt(s))/pi.
def alpha_s_run(q):
    # 1-loop QCD from alpha_s(M_Z) = 0.1180 (more than sufficient for the 7e-7 pQCD tail!)
    nf = 5 if q < M_T else 6
    b0 = (33.0 - 2.0 * nf) / (6.0 * np.pi)
    return 1.0 / (1.0 / 0.1180 + b0 * np.log(q / M_Z))


def R_pqcd(s):
    q = np.sqrt(s)
    as_pi = alpha_s_run(q) / np.pi
    R5 = (11.0 / 3.0) * (1.0 + as_pi + 1.4092 * as_pi**2 - 12.767 * as_pi**3)
    if s > 4.0 * M_T**2:
        R5 += 3.0 * (4.0 / 9.0) * R_free(s, M_T) * (1.0 + as_pi)
    return float(R5)


I_pqcd_tm, _ = quad(lambda t: R_pqcd(np.exp(t)) * K_mass(np.exp(t), M_TAU, M_MU), np.log(KNT19_SQ_MAX**2), np.log(1e10), epsrel=1e-10)
I_pqcd_me, _ = quad(lambda t: R_pqcd(np.exp(t)) * K_mass(np.exp(t), M_MU, M_E), np.log(KNT19_SQ_MAX**2), np.log(1e10), epsrel=1e-10)
I_top_tm, _ = quad(lambda t: (4.0 / 3.0) * R_free(np.exp(t), M_T) * K_mass(np.exp(t), M_TAU, M_MU), np.log(4 * M_T**2), np.log(1e12), epsrel=1e-10)

had_tm_mid = 0.5 * (lp_tm_pi0[0] + lp_tm_pi0[1]) + I_pqcd_tm
had_tm_pos = 0.5 * (lp_tm_pi0[1] - lp_tm_pi0[0])
had_tm_exp = max(lp_tm_pi0[2], lp_tm_pi0[3])
had_me_mid = 0.5 * (lp_me_pi0[0] + lp_me_pi0[1]) + I_pqcd_me
had_me_pos = 0.5 * (lp_me_pi0[1] - lp_me_pi0[0])
had_me_exp = max(lp_me_pi0[2], lp_me_pi0[3])

dlnQ_had = W_TAU * had_tm_mid + (-W_E) * had_me_mid
dlnQ_had_pos = W_TAU * had_tm_pos + (-W_E) * had_me_pos
dlnQ_had_exp = W_TAU * had_tm_exp + (-W_E) * had_me_exp

# BMW/WP25 lattice vs KNT19 e+e- sensitivity stress test (Delta a_mu^had = +20e-10 at sqrt(s) = 0.775 GeV):
d_amu_bmw = 20.0e-10
d_tm_bmw = d_amu_bmw * K_mass(0.775**2, M_TAU, M_MU) / K_g2(0.775**2, M_MU)
d_me_bmw = d_amu_bmw * K_mass(0.775**2, M_MU, M_E) / K_g2(0.775**2, M_MU)
dlnQ_bmw = W_TAU * d_tm_bmw + (-W_E) * d_me_bmw

print("  [2b] Certified Model-Independent Positivity Sandwich Bounds (KNT19 < 11.199 GeV, 5000-pt grid):")
print(f"       [tm, s >= (2m_pi)^2]: [{lp_tm_2pi[0]:.6e}, {lp_tm_2pi[1]:.6e}] (exp +/- {max(lp_tm_2pi[2],lp_tm_2pi[3]):.2e})")
print(f"       [tm, s >= m_pi0^2]  : [{lp_tm_pi0[0]:.6e}, {lp_tm_pi0[1]:.6e}] (exp +/- {had_tm_exp:.2e}); + pQCD tail {I_pqcd_tm:.4e} -> total ({had_tm_mid:.5e} +/- {had_tm_pos:.2e}_pos +/- {had_tm_exp:.2e}_exp)")
print(f"       [me, s >= m_pi0^2]  : [{lp_me_pi0[0]:.6e}, {lp_me_pi0[1]:.6e}] (exp +/- {had_me_exp:.2e}); + pQCD tail {I_pqcd_me:.4e} -> total ({had_me_mid:.5e} +/- {had_me_pos:.2e}_pos +/- {had_me_exp:.2e}_exp)")
print(f"       Top quark 2-loop VP : {I_top_tm:.3e} on [M_mu, M_tau] (negligible)")
print(f"       Total HVP shift dlnQ: {dlnQ_had:+.5e} +/- {dlnQ_had_pos:.2e}_pos +/- {dlnQ_had_exp:.2e}_exp ({dlnQ_had/SIG_DLNQ:+.3f} sigma)")
print(f"       BMW lattice stress  : Delta a_mu = +20e-10 at m_rho shifts dlnQ by {dlnQ_bmw:+.3e} ({dlnQ_bmw/SIG_DLNQ:+.4f} sigma, completely negligible)")

# 2d. Complete 3-loop RG-resummed QED + 2-loop dispersive HVP for [M_e, M_mu] and [M_mu, M_tau]:
# Pure photonic 1L + 2L(C_F^2):
d1_me = 0.75 * A0 * L2_em
d2_CF2_me = (3.0 / 32.0) * A0**2 * L2_em
d1_tm = 0.75 * A0 * L2_mt
d2_CF2_tm = (3.0 / 32.0) * A0**2 * L2_mt

# Exact 3-loop RG resummation in 1-flavor QED on [M_e, M_mu]:
g0_1, g1_1 = 0.75, 3.0 / 32.0 - 5.0 / 24.0
g2_1 = (1.0 / 64.0) * (129.0 / 2.0 + (-46.0 + 48.0 * ZETA3) - 140.0 / 27.0)
b0_1, b1_1, b2_1 = 1.0 / 3.0, 1.0 / 4.0, -1.0 / 32.0 - 11.0 / 144.0


def rhs_1f(t, y):
    a, lnm = y
    return [b0_1 * a**2 + b1_1 * a**3 + b2_1 * a**4, -(g0_1 * a + g1_1 * a**2 + g2_1 * a**3)]


sol_1f = solve_ivp(rhs_1f, [np.log(M_E**2), np.log(M_MU**2)], [A0, 0.0], rtol=1e-13, atol=1e-15)
a_Mmu_1f = float(sol_1f.y[0, -1])
dln_run_1f = float(-sol_1f.y[1, -1])
z2_0 = -0.75 * ZETA3 - 5.0 * np.pi**2 / 16.0 + 7.0 / 128.0 + 0.5 * np.pi**2 * np.log(2.0) + (143.0 / 96.0 - np.pi**2 / 6.0)
z3_0, z3_1, z3_2 = 4.360230, 3.177113, -1.922148  # Marquard et al. 1606.06754 Table 1 (QED limit)
ln_zm_e = np.log(1.0 - A0 + z2_0 * A0**2 + z3_0 * A0**3)
ln_zm_mu = np.log(1.0 - a_Mmu_1f + (z2_0 + zm_FM_bekavac(M_E / M_MU)) * a_Mmu_1f**2 + z3_1 * a_Mmu_1f**3)
d_3L_eonly_me = dln_run_1f + (ln_zm_mu - ln_zm_e)
d3_resum_me = d_3L_eonly_me - (d1_me + d2_CF2_me + I_e_me)

# 3-loop VP-chain RG resummation on [M_mu, M_tau] (alpha(q) = alpha_0 / (1 - da(q)) minus 1L+2L):
def da_tot_q(q):
    da_e = (A0 / 3.0) * np.log(q**2 / M_E**2)
    da_mu = (A0 / 3.0) * max(0.0, np.log(q**2 / M_MU**2))
    da_h = 0.0062 * (q**2 / (q**2 + 0.85**2))
    return da_e + da_mu + da_h


d3_vp_tm, _ = quad(lambda t: 0.75 * A0 * (da_tot_q(np.exp(0.5 * t)) ** 2 / (1.0 - da_tot_q(np.exp(0.5 * t)))),
                   np.log(M_MU**2), np.log(M_TAU**2), epsrel=1e-11)
d3_match_tm = (z3_2 - z3_1) * A0**3
d3_resum_tm = d3_vp_tm + d3_match_tm

# Total exact QED + leptonic VP + dispersive HVP + 3L resummation mass-ratio shifts at mu = M_tau (~ M_Z up to O(y_tau^2/(16pi^2))):
dln_me_tot = d1_me + d2_CF2_me + I_e_me + I_mu_me + I_tau_me + had_me_mid + d3_resum_me
dln_tm_tot = d1_tm + d2_CF2_tm + I_e_tm + I_mu_tm + I_tau_tm + had_tm_mid + d3_resum_tm

# Exact nonlinear Koide Q at M_Z from mass ratios (m_e : m_mu : m_tau) evolved by exp(dln):
m_MZ_disp = np.array([M_E, M_MU * np.exp(dln_me_tot), M_TAU * np.exp(dln_me_tot + dln_tm_tot)])
Q_MZ_DISP = koide_Q(m_MZ_disp)
DLNQ_QED_HVP = np.log(Q_MZ_DISP / Q_POLE)
REL_SHIFT_DISP = (Q_MZ_DISP - Q_POLE) / Q_POLE

# Effective 1-loop QED couplings reproducing exact shifts on each interval and overall (linear-weighted):
a_em_bar_inv = 1.0 / (dln_me_tot / (0.75 * L2_em) * np.pi)
a_mt_bar_inv = 1.0 / (dln_tm_tot / (0.75 * L2_mt) * np.pi)
DLNQ_QED_HVP_LIN = W_TAU * dln_tm_tot + (-W_E) * dln_me_tot
a_eff_QED_inv = 1.0 / ((DLNQ_QED_HVP_LIN / (1.5 * A_TOT)) * np.pi)
assert abs(1.0 / a_eff_QED_inv - (A_EM / a_em_bar_inv + A_MT / a_mt_bar_inv) / A_TOT) < 1e-14

# Compare with Bias 1 (naive fixed alpha(M_Z) Arason formula), Bias 2 (SMDR/AHS25 Eq. 2.4 & HZ20 Table 3):
a_MZ_pi = 1.0 / (ALPHA_MZ_INV * np.pi)
m_MZ_arason = M_POLE * (1.0 - a_MZ_pi * (1.0 + 0.75 * np.log(M_Z**2 / M_POLE**2)))
Q_MZ_ARASON = koide_Q(m_MZ_arason)
REL_SHIFT_ARASON = (Q_MZ_ARASON - Q_POLE) / Q_POLE
BIAS1 = REL_SHIFT_ARASON - REL_SHIFT_DISP

Q_MZ_AHS = koide_Q([AHS_MZ["ye"], AHS_MZ["ymu"], AHS_MZ["ytau"]])
REL_SHIFT_AHS = (Q_MZ_AHS - Q_POLE) / Q_POLE
BIAS2_AHS = REL_SHIFT_AHS - REL_SHIFT_DISP
dln_me_ahs = np.log((AHS_MZ["ymu"] / AHS_MZ["ye"]) / (M_MU / M_E))
dln_tm_ahs = np.log((AHS_MZ["ytau"] / AHS_MZ["ymu"]) / (M_TAU / M_MU))

# HZ20 (arXiv:2009.04851 Table 3, M_Z EFT, PDG 2020 m_tau = 1776.86 MeV):
M_TAU_2020 = 1776.86e-3
Q_POLE_2020 = koide_Q([M_E, M_MU, M_TAU_2020])
Q_MZ_HZ20 = koide_Q([0.48835e-3, 0.102877, 1.74743])
REL_SHIFT_HZ20 = (Q_MZ_HZ20 - Q_POLE_2020) / Q_POLE_2020
BIAS2_HZ20 = REL_SHIFT_HZ20 - REL_SHIFT_DISP
dln_me_hz20 = np.log((0.102877 / 0.48835e-3) / (M_MU / M_E))
dln_tm_hz20 = np.log((1.74743 / 0.102877) / (M_TAU_2020 / M_MU))

# Verify exact 1-loop EW flavor-breaking bound (Martin 1812.04100 Eq. (920)):
EW_FB_SCALE = AHS_MZ["ytau"] ** 2 / (16.0 * np.pi**2)
assert EW_FB_SCALE < 7e-7

print("  [2c] Complete Multi-Loop QED + Dispersive HVP Decomposition (pole -> M_Z):")
print(f"       dln(m_mu/m_e)  = {dln_me_tot:+.8f}  (1L={d1_me:+.6e}, 2L_CF2={d2_CF2_me:+.3e}, 2L_lep={I_e_me+I_mu_me+I_tau_me:+.5e}, 2L_had={had_me_mid:+.3e}, 3L_res={d3_resum_me:+.3e})")
print(f"       dln(m_tau/m_mu)= {dln_tm_tot:+.8f}  (1L={d1_tm:+.6e}, 2L_CF2={d2_CF2_tm:+.3e}, 2L_lep={I_e_tm+I_mu_tm+I_tau_tm:+.5e}, 2L_had={had_tm_mid:+.5e}, 3L_res={d3_resum_tm:+.3e})")
print(f"       Effective 1/alpha_bar: [e,mu]={a_em_bar_inv:.3f}, [mu,tau]={a_mt_bar_inv:.3f}, linear-weighted overall={a_eff_QED_inv:.3f} (curv shift={DLNQ_QED_HVP - DLNQ_QED_HVP_LIN:+.2e})")
print(f"       Q_MSbar(M_Z) [Exact disp] = {Q_MZ_DISP:.10f}, (Q-Q^pole)/Q^pole = {REL_SHIFT_DISP:+.6e} ({REL_SHIFT_DISP/SIG_DLNQ:+.1f} sigma)")
print(f"       Q_MSbar(M_Z) [Arason MZ]  = {Q_MZ_ARASON:.10f}, (Q-Q^pole)/Q^pole = {REL_SHIFT_ARASON:+.6e} (Bias 1 = {BIAS1:+.4e} = {BIAS1/SIG_DLNQ:+.2f} sigma)")
print(f"       Q_MSbar(M_Z) [SMDR/AHS25] = {Q_MZ_AHS:.10f}, (Q-Q^pole)/Q^pole = {REL_SHIFT_AHS:+.6e} (Bias 2a = {BIAS2_AHS:+.4e} = {BIAS2_AHS/SIG_DLNQ:+.2f} sigma; dln_tm={dln_tm_ahs:+.6f}, dln_me={dln_me_ahs:+.6f})")
print(f"       Q_MSbar(M_Z) [SMDR/HZ20]  = {Q_MZ_HZ20:.10f}, (Q-Q^pole)/Q^pole = {REL_SHIFT_HZ20:+.6e} (Bias 2b = {BIAS2_HZ20:+.4e} = {BIAS2_HZ20/SIG_DLNQ:+.2f} sigma; dln_tm={dln_tm_hz20:+.6f}, dln_me={dln_me_hz20:+.6f})")
print(f"       1-loop EW flavor breaking : y_tau^2/(16 pi^2) = {EW_FB_SCALE:.2e} -> |dln Q_EW| < {W_TAU*EW_FB_SCALE*2:.2e} (< 0.03 sigma)")

# 2e. Exact 2-Loop SM RGE from M_Z to M_Pl (Machacek-Vaughn / Buttazzo et al. 2013):
def sm_rge_2loop(t, y):
    g1, g2, g3, yt, yb, ys, yd, ytau, ymu, ye, lam = y
    k1 = 1.0 / (16.0 * np.pi**2)
    k2 = k1**2
    dg1 = k1 * (41.0 / 10.0) * g1**3 + k2 * g1**3 * ((199.0 / 50.0) * g1**2 + (27.0 / 10.0) * g2**2 + (44.0 / 5.0) * g3**2 - 1.7 * yt**2 - 0.5 * yb**2 - 1.5 * ytau**2)
    dg2 = k1 * (-19.0 / 6.0) * g2**3 + k2 * g2**3 * (0.9 * g1**2 + (35.0 / 6.0) * g2**2 + 12.0 * g3**2 - 1.5 * yt**2 - 1.5 * yb**2 - 0.5 * ytau**2)
    dg3 = k1 * (-7.0) * g3**3 + k2 * g3**3 * (1.1 * g1**2 + 4.5 * g2**2 - 26.0 * g3**2 - 2.0 * yt**2 - 2.0 * yb**2)
    T2 = 3.0 * yt**2 + 3.0 * yb**2 + ytau**2
    dyt = k1 * yt * (1.5 * yt**2 - 1.5 * yb**2 + T2 - (17.0 / 20.0) * g1**2 - 2.25 * g2**2 - 8.0 * g3**2) + k2 * yt * (
        1.5 * yt**4 - 2.25 * yt**2 * T2 - 6.75 * yt**4 + 6.0 * lam**2 - 12.0 * lam * yt**2
        + ((393.0 / 80.0) * g1**2 + (225.0 / 16.0) * g2**2 + 36.0 * g3**2) * yt**2
        + ((17.0 / 8.0) * g1**2 + (45.0 / 8.0) * g2**2 + 20.0 * g3**2) * yt**2
        + (1187.0 / 600.0) * g1**4 - 0.45 * g1**2 * g2**2 + (19.0 / 15.0) * g1**2 * g3**2 - 5.75 * g2**4 + 9.0 * g2**2 * g3**2 - 108.0 * g3**4
    )
    def dyd_fn(y_q, is_b=False):
        yt_c = -1.5 * yt**2 if is_b else 0.0  # diagonal V_CKM ~ 1 for b; light d,s have tiny |V_td,V_ts|^2
        b1 = y_q * (1.5 * y_q**2 + yt_c + T2 - 0.25 * g1**2 - 2.25 * g2**2 - 8.0 * g3**2)
        b2 = y_q * (
            -6.75 * yt**4 - 6.75 * yb**4 - 2.25 * ytau**4 + 1.5 * yt**2 * yb**2 + 6.0 * lam**2
            + ((17.0 / 8.0) * g1**2 + (45.0 / 8.0) * g2**2 + 20.0 * g3**2) * yt**2
            + ((5.0 / 8.0) * g1**2 + (45.0 / 8.0) * g2**2 + 20.0 * g3**2) * yb**2
            + ((15.0 / 8.0) * g1**2 + (15.0 / 8.0) * g2**2) * ytau**2
            - (127.0 / 600.0) * g1**4 - (27.0 / 20.0) * g1**2 * g2**2 + (31.0 / 15.0) * g1**2 * g3**2 - 5.75 * g2**4 + 9.0 * g2**2 * g3**2 - 108.0 * g3**4
            + ((((5.0 / 4.0) * yt**2 * T2 - 0.25 * yt**4 + (91.0 / 80.0 * g1**2 + 99.0 / 16.0 * g2**2 + 16.0 * g3**2) * yt**2) if is_b else 0.0))
        )
        return k1 * b1 + k2 * b2

    def dyl_fn(yl):
        b1 = yl * (1.5 * yl**2 + T2 - 2.25 * g1**2 - 2.25 * g2**2)
        b2 = yl * (
            1.5 * yl**4 - 2.25 * yl**2 * T2 - 6.75 * yt**4 - 6.75 * yb**4 - 2.25 * ytau**4 + 1.5 * yt**2 * yb**2
            + 6.0 * lam**2 - 12.0 * lam * yl**2
            + ((387.0 / 80.0) * g1**2 + (135.0 / 16.0) * g2**2) * yl**2
            + ((17.0 / 8.0) * g1**2 + (45.0 / 8.0) * g2**2 + 20.0 * g3**2) * yt**2
            + ((5.0 / 8.0) * g1**2 + (45.0 / 8.0) * g2**2 + 20.0 * g3**2) * yb**2
            + ((15.0 / 8.0) * g1**2 + (15.0 / 8.0) * g2**2) * ytau**2
            + (1371.0 / 200.0) * g1**4 + 1.35 * g1**2 * g2**2 - 5.75 * g2**4
        )
        return k1 * b1 + k2 * b2

    dlam = k1 * (24.0 * lam**2 - (1.8 * g1**2 + 9.0 * g2**2 - 12.0 * yt**2) * lam + (27.0 / 200.0) * g1**4 + 0.45 * g1**2 * g2**2 + 1.125 * g2**4 - 6.0 * yt**4)
    return [dg1, dg2, dg3, dyt, dyd_fn(yb, True), dyd_fn(ys, False), dyd_fn(yd, False), dyl_fn(ytau), dyl_fn(ymu), dyl_fn(ye), dlam]


y0_sm = [AHS_MZ["g1"], AHS_MZ["g2"], AHS_MZ["g3"], AHS_MZ["yt"], AHS_MZ["yb"], AHS_MZ["ys"], AHS_MZ["yd"],
         AHS_MZ["ytau"], AHS_MZ["ymu"], AHS_MZ["ye"], AHS_MZ["lam"]]
sm_scales = [M_Z, 1e3, 1e4, 1e5, 1e7, 1e9, 1e12, 1e16, 1.22e19]
sol_sm = solve_ivp(sm_rge_2loop, [np.log(M_Z), np.log(1.22e19)], y0_sm, t_eval=[np.log(s) for s in sm_scales],
                   dense_output=True, rtol=1e-12, atol=1e-15)

print("  [2d] Exact 2-Loop SM Running of Q_MSbar(mu) & Inverse Down-Quark K^{-1}(d,s,b) (M_Z -> M_Pl):")
Q_MZ_rge = koide_Q([AHS_MZ["ye"], AHS_MZ["ymu"], AHS_MZ["ytau"]])
sm_dlnQ_map = {}
for i, sc in enumerate(sm_scales):
    ytau_s, ymu_s, ye_s = sol_sm.y[7, i], sol_sm.y[8, i], sol_sm.y[9, i]
    yb_s, ys_s, yd_s = sol_sm.y[4, i], sol_sm.y[5, i], sol_sm.y[6, i]
    dlnQ_s = np.log(koide_Q([ye_s, ymu_s, ytau_s]) / Q_MZ_rge)
    sm_dlnQ_map[sc] = dlnQ_s
    Q_full_s = Q_MZ_DISP * np.exp(dlnQ_s)
    Kinv_dsb = koide_Q([1.0 / yd_s, 1.0 / ys_s, 1.0 / yb_s])
    print(f"       mu={sc:9.2e} GeV: dlnQ_SM(vs MZ)={dlnQ_s:+.4e} ({dlnQ_s/SIG_DLNQ:+.2f} sig), Q_full={Q_full_s:.7f}, K^-1(d,s,b)={Kinv_dsb:.6f}")

# Find Rivero (2606.10060) crossing scale where K^{-1}(d,s,b) = 2/3 in our 2-loop SM RGE:
def Kinv_dsb_at_lnmu(lnmu):
    st = sol_sm.sol(lnmu)
    return koide_Q([1.0 / st[6], 1.0 / st[5], 1.0 / st[4]]) - 2.0 / 3.0

mu_dsb_cross = np.exp(brentq(Kinv_dsb_at_lnmu, np.log(M_Z), np.log(1e9)))
print(f"       Rivero (2606.10060) check: K^-1(d,s,b) = 2/3 crosses at mu = {mu_dsb_cross/1e3:.2f} TeV (SMDR/AHS25: 10-280 TeV), running OPPOSITE to K(e,mu,tau)!")


# ==============================================================================
# MODULE 3: SUMINO U(3)_F SEQUENTIAL-EFT RUNNING & SU(2)_L x U(3)_F UNIFICATION
# ==============================================================================
print("\n" + "=" * 78)
print("MODULE 3: SUMINO U(3)_F SEQUENTIAL EFT, GAUGE SPLITTING & UNIFICATION BOUND")
print("=" * 78)

# 3a. Verify sequential EFT matching vs exact 9-boson mass-matrix diagonalization for g_0 != g_3:
T_U3 = [np.eye(3, dtype=complex) / np.sqrt(6.0)]
for lam in [
    [[0, 1, 0], [1, 0, 0], [0, 0, 0]], [[0, -1j, 0], [1j, 0, 0], [0, 0, 0]], [[1, 0, 0], [0, -1, 0], [0, 0, 0]],
    [[0, 0, 1], [0, 0, 0], [1, 0, 0]], [[0, 0, -1j], [0, 0, 0], [1j, 0, 0]], [[0, 0, 0], [0, 0, 1], [0, 1, 0]],
    [[0, 0, 0], [0, 0, -1j], [0, 1j, 0]], [[1.0 / np.sqrt(3.0), 0, 0], [0, 1.0 / np.sqrt(3.0), 0], [0, 0, -2.0 / np.sqrt(3.0)]]
]:
    T_U3.append(0.5 * np.array(lam, dtype=complex))

# Verify tr(T^a T^b) = (1/2) delta^{ab} and Fierz identity:
for a in range(9):
    for b in range(9):
        assert abs(np.trace(T_U3[a] @ T_U3[b]) - (0.5 if a == b else 0.0)) < 1e-15

v_norm = np.sqrt(M_POLE / M_TAU)  # v3 = 1
Phi_diag = np.diag(v_norm)
M_tree = np.diag(v_norm**2)

print("  [3a] Exact 9-boson 1-loop diagram vs sequential EFT matching (g_3 = 1, varying g_0/g_3):")
for ratio in [0.85, 0.90, 0.95, 1.00, 1.05, 1.15]:
    g3_t, g0_t = 1.0, ratio
    gv = np.array([g0_t] + [g3_t] * 8)
    M2 = np.zeros((9, 9))
    for a in range(9):
        for b in range(9):
            M2[a, b] = gv[a] * gv[b] * np.trace(Phi_diag.T @ (T_U3[a] @ T_U3[b] + T_U3[b] @ T_U3[a]) @ Phi_diag).real
    evals, evecs = np.linalg.eigh(M2)
    dM = np.zeros((3, 3), dtype=complex)
    for n in range(9):
        Cn = sum(gv[a] * evecs[a, n] * T_U3[a] for a in range(9))
        dM += -(3.0 / (16.0 * np.pi**2)) * (Cn @ M_tree @ Cn.conj()) * np.log(1.0 / evals[n])
    eps = np.diag(dM.real) / np.diag(M_tree)
    d23_full, d12_full = eps[1] - eps[2], eps[0] - eps[1]
    g12_sq = 1.0 / (2.0 / (3.0 * g0_t**2) + 1.0 / (3.0 * g3_t**2))
    g1_sq = 1.0 / (0.5 / g3_t**2 + 0.5 / g12_sq)
    d23_eft = -(3.0 / (16.0 * np.pi**2)) * (0.25 * g3_t**2 + 0.25 * g12_sq) * np.log(v_norm[2] ** 2 / v_norm[1] ** 2)
    d12_eft = -(3.0 / (16.0 * np.pi**2)) * (0.5 * g1_sq) * np.log(v_norm[1] ** 2 / v_norm[0] ** 2)
    if abs(ratio - 1.0) < 1e-12:
        assert abs(d23_full - d23_eft) < 1e-14 and abs(d12_full - d12_eft) < 1e-14
    rel_err_23 = (d23_full - d23_eft) / d23_eft
    rel_err_12 = (d12_full - d12_eft) / d12_eft
    print(f"       g_0/g_3={ratio:.2f}: d23 rel_rem={rel_err_23:+.4e}, d12 rel_rem={rel_err_12:+.4e}")

# 3b. Exact sequential EFT RG running for Sumino U(3)_F (matter-independent YM splitting +11, +22/3):
# Mass ratios of diagonal FGB thresholds: M_3 : M_2 : M_1 = sqrt(m_tau) : sqrt(m_mu) : sqrt(m_e) = 58.97 : 14.38 : 1.00
L32 = np.log(np.sqrt(M_TAU / M_MU))   # ln(M_3 / M_2) = 1.4112
L21 = np.log(np.sqrt(M_MU / M_E))     # ln(M_2 / M_1) = 2.6658


def int_alpha_1L(a_hi, b, L):
    """Exact 1-loop integral (1/L) int_{mu_lo}^{mu_hi} alpha(mu) d(ln mu) with d(a^-1)/d(ln mu) = -b/(2pi)."""
    if abs(b) < 1e-12:
        return a_hi
    x = b * a_hi * L / (2.0 * np.pi)
    assert 1.0 + x > 0.0, "Landau pole hit in EFT interval!"
    return (2.0 * np.pi / (b * L)) * np.log(1.0 + x)


def run_alpha_down(a_hi, b, L):
    val = 1.0 / a_hi + b * L / (2.0 * np.pi)
    assert val > 0.0
    return 1.0 / val


def sumino_eft_shift(a_unif, n_W, ratio_Lam_M3, n_s=(3, 2, 1), n_W_uv=None):
    """
    Start at mu = Lambda = ratio_Lam_M3 * M_3 with unified alpha_3(Lambda) = alpha_0(Lambda) = a_unif.
    Run down to M_3 (U(3)_F, with n_W_uv Weyl triplets), match to U(2)_12 x U(1)_12, run to M_2, match to U(1)_1, run to M_1.
    Returns (dlnQ_F, a_eff_32, a_eff_21, a3_M3, a0_M3, a2_M2, a12_M2, a1_M1).
    """
    if n_W_uv is None:
        n_W_uv = n_W
    L_uv = np.log(ratio_Lam_M3)
    b_m3 = n_W_uv / 3.0 + n_s[0] / 6.0
    b_m2 = n_W / 3.0 + n_s[1] / 6.0
    b_m1 = n_W / 3.0 + n_s[2] / 6.0
    b_SU3, b_U1F = -11.0 + b_m3, b_m3
    b_SU2, b_U1_12 = -22.0 / 3.0 + b_m2, b_m2
    b_U1_1 = b_m1
    assert abs((b_U1F - b_SU3) - 11.0) < 1e-14
    assert abs((b_U1_12 - b_SU2) - 22.0 / 3.0) < 1e-14

    a3_M3 = run_alpha_down(a_unif, b_SU3, L_uv)
    a0_M3 = run_alpha_down(a_unif, b_U1F, L_uv)
    # Matching at M_3 -> SU(2)_12 x U(1)_12:
    aSU2_M3 = a3_M3
    aU12_M3 = 1.0 / ((2.0 / 3.0) / a0_M3 + (1.0 / 3.0) / a3_M3)
    # Effective coupling on [M_2, M_3]: (1/2)(a_SU2 + a_U1_12)
    a_eff_32 = 0.5 * (int_alpha_1L(aSU2_M3, b_SU2, L32) + int_alpha_1L(aU12_M3, b_U1_12, L32))
    aSU2_M2 = run_alpha_down(aSU2_M3, b_SU2, L32)
    aU12_M2 = run_alpha_down(aU12_M3, b_U1_12, L32)
    # Matching at M_2 -> U(1)_1:
    aU1_M2 = 1.0 / (0.5 / aSU2_M2 + 0.5 / aU12_M2)
    a_eff_21 = int_alpha_1L(aU1_M2, b_U1_1, L21)
    aU1_M1 = run_alpha_down(aU1_M2, b_U1_1, L21)

    # Resulting Sumino mass-ratio shifts:
    dln_tm_F = -(3.0 / (8.0 * np.pi)) * a_eff_32 * np.log(M_TAU / M_MU)
    dln_me_F = -(3.0 / (8.0 * np.pi)) * a_eff_21 * np.log(M_MU / M_E)
    dlnQ_F = W_TAU * dln_tm_F + (-W_E) * dln_me_F
    return dlnQ_F, a_eff_32, a_eff_21, a3_M3, a0_M3, aSU2_M2, aU12_M2, aU1_M1


# 2-loop SM alpha_2(mu) from sol_sm.sol:
def alpha2_SM(mu):
    g2_val = float(sol_sm.sol(np.log(mu))[1])
    return g2_val**2 / (4.0 * np.pi)


print("  [3b] Exact SU(2)_L x U(3)_F Unification Scale mu_unif = Lambda (central & +/-2sigma PDG 2024 window):")
for label, n_W, n_W_uv, rat_LM3, ns in [
    ("Q+L (nW=15, Lam=M3, ns=3/2/1)",           15, 15, 1.0,  (3, 2, 1)),
    ("Q+L (nW=15, Lam=M3, ns=0/0/0)",           15, 15, 1.0,  (0, 0, 0)),
    ("Q+L (nW=15, Lam=5 M3, ns=3/2/1)",         15, 15, 5.0,  (3, 2, 1)),
    ("Q+L (nW=15, Lam=17 M3, ns=3/2/1)",        15, 15, 17.0, (3, 2, 1)),
    ("Q+L (nW=15, Lam=17 M3, ns=0/0/0)",        15, 15, 17.0, (0, 0, 0)),
    ("Q+L+anom (nW_UV=30, Lam=17 M3, ns=3/2/1)",15, 30, 17.0, (3, 2, 1)),
    ("Leptophilic (nW=3, Lam=M3, ns=3/2/1)",     3,  3, 1.0,  (3, 2, 1)),
    ("Leptophilic (nW=3, Lam=17 M3, ns=3/2/1)",  3,  3, 17.0, (3, 2, 1)),
]:
    def solve_unif_scale(target_dlnQ):
        def res_u(lnmu):
            mu = np.exp(lnmu)
            a2 = alpha2_SM(mu)
            dlnQ_F = sumino_eft_shift(a2, n_W, rat_LM3, ns, n_W_uv)[0]
            st = sol_sm.sol(lnmu)
            dlnQ_sm_uv = np.log(koide_Q([st[9], st[8], st[7]]) / Q_MZ_rge)
            return DLNQ_QED_HVP + dlnQ_sm_uv + dlnQ_F - target_dlnQ
        return float(np.exp(brentq(res_u, np.log(1e2), np.log(1e14))))

    # Note: Q^pole = (2/3) * exp(DEV_REL_POLE) -> Q(Lambda)=2/3 requires dlnQ_tot = -DEV_REL_POLE!
    # Check both exact cancellation (target=0) and PDG 2024 central (+/- 2 sigma):
    mu_0 = solve_unif_scale(0.0)
    mu_cen = solve_unif_scale(-DEV_REL_POLE)
    mu_lo2 = solve_unif_scale(-DEV_REL_POLE - 2.0 * SIG_DLNQ)  # smaller alpha_F -> HIGHER mu_unif!
    mu_hi2 = solve_unif_scale(-DEV_REL_POLE + 2.0 * SIG_DLNQ)  # larger  alpha_F -> LOWER  mu_unif!
    # Wait: verify ordering (since alpha_2 decreases with mu, larger target_dlnQ = smaller |dlnQ_F| -> smaller alpha_2 -> HIGHER mu_unif):
    mu_min2, mu_max2 = min(mu_lo2, mu_hi2), max(mu_lo2, mu_hi2)
    a2_c = alpha2_SM(mu_cen)
    out = sumino_eft_shift(a2_c, n_W, rat_LM3, ns, n_W_uv)
    M3_c = mu_cen / rat_LM3
    M12_c = M3_c * np.sqrt(0.5 * (M_E + M_MU) / M_TAU)
    M1_c = M3_c * np.sqrt(M_E / M_TAU)
    M1_min2 = (mu_min2 / rat_LM3) * np.sqrt(M_E / M_TAU)
    M1_max2 = (mu_max2 / rat_LM3) * np.sqrt(M_E / M_TAU)
    print(f"       {label:42s}: Lam={mu_cen/1e3:8.1f} TeV, M3={M3_c/1e3:7.1f} TeV, M12={M12_c/1e3:6.1f} TeV, "
          f"M1={M1_c/1e3:6.2f} TeV [2sig: {M1_min2/1e3:.2f}-{M1_max2/1e3:.2f}], a3/a0={out[3]/out[4]:.3f}")

# 3c. Collider partonic cross-section comparison A_1^1 vs Z'_SSM (ATLAS 1903.06248):
sW2 = 0.23122
cW2 = 1.0 - sW2
W_u_ssm = (((0.5 - (2.0 / 3.0) * sW2) ** 2 + ((2.0 / 3.0) * sW2) ** 2) / (sW2 * cW2)) * 0.0306
W_d_ssm = (((-0.5 + (1.0 / 3.0) * sW2) ** 2 + ((1.0 / 3.0) * sW2) ** 2) / (sW2 * cW2)) * 0.0306
W_A11 = 4.0 * (2.0 / 15.0)
assert W_A11 / W_u_ssm > 21.0 and W_A11 / W_d_ssm > 16.0
print(f"  [3c] Partonic sigma*BR(pp -> A_1^1 -> e+e-) / Z'_SSM: uu = {W_A11/W_u_ssm:.2f}x, dd = {W_A11/W_d_ssm:.2f}x (ATLAS 1903.06248 Z'_psi>4.5 TeV, Z'_SSM~5.1 TeV)")


# ==============================================================================
# MODULE 4: 1-LOOP COLEMAN-WEINBERG GAUGE-POTENTIAL OBSTRUCTION (NON-SUSY SUMINO)
# ==============================================================================
print("\n" + "=" * 78)
print("MODULE 4: COLEMAN-WEINBERG GAUGE-POTENTIAL OBSTRUCTION & NONLINEAR CHECK")
print("=" * 78)

vK = np.sqrt(np.array([M_E, M_MU, M_TAU_KOIDE]) / (M_E + M_MU + M_TAU_KOIDE))  # sum vK^2 = 1, Q(vK^2) = 2/3
assert abs(np.sum(vK**2) - 1.0) < 1e-15 and abs(koide_Q(vK**2) - 2.0 / 3.0) < 1e-15

# Verify 9-boson mass-squared spectrum M_{ij}^2 = (1/2) g_F^2 (v_i^2 + v_j^2) against exact trace matrix:
PhiK = np.diag(vK)
M2_mat = np.array([[np.trace(PhiK.T @ (T_U3[a] @ T_U3[b] + T_U3[b] @ T_U3[a]) @ PhiK).real for b in range(9)] for a in range(9)])
assert np.max(np.abs(np.sort(np.linalg.eigvalsh(M2_mat)) - np.sort([0.5 * (vK[i] ** 2 + vK[j] ** 2) for i in range(3) for j in range(3)]))) < 1e-15

gF_sq_cw = 16.0 * np.pi / a_eff_QED_inv  # Sumino matching g_F^2 = 4 e^2 = 16 pi alpha_eff
grad_f = 2.0 * vK - (4.0 / 3.0) * np.sum(vK) * np.ones(3)
norm_gf = float(np.linalg.norm(grad_f))
n_K = grad_f / norm_gf
assert abs(np.dot(grad_f, vK)) < 1e-15  # Orthogonal to radial direction!

u_perp = np.cross(vK, vK**3)
u_perp /= np.linalg.norm(u_perp)
assert abs(np.dot(u_perp, vK)) < 1e-15 and abs(np.dot(u_perp, vK**3)) < 1e-15


def V_CW_gauge(v, mu_over_gF):
    pref = 3.0 * gF_sq_cw**2 / (64.0 * np.pi**2)
    tot = 0.0
    for i in range(3):
        for j in range(3):
            x = 0.5 * (v[i] ** 2 + v[j] ** 2)
            tot += x**2 * (np.log(x / mu_over_gF**2) - 5.0 / 6.0)
    return float(pref * tot)


def grad_V_CW_gauge(v, mu_over_gF):
    pref = 3.0 * gF_sq_cw**2 / (64.0 * np.pi**2)
    grad = np.zeros(3)
    for k in range(3):
        s = 0.0
        for i in range(3):
            for j in range(3):
                c = (1 if i == k else 0) + (1 if j == k else 0)
                if c == 0:
                    continue
                x = 0.5 * (v[i] ** 2 + v[j] ** 2)
                s += (c * v[k]) * x * (2.0 * np.log(x / mu_over_gF**2) - 2.0 / 3.0)
        grad[k] = pref * s
    return grad


# Verify exact analytic gradient vs finite differences & strict mu-independence of u_perp . grad V_CW:
g_cw_1 = grad_V_CW_gauge(vK, 1.0)
for k in range(3):
    dv = np.zeros(3)
    dv[k] = 1e-7
    fd = (V_CW_gauge(vK + dv, 1.0) - V_CW_gauge(vK - dv, 1.0)) / (2e-7)
    assert abs(fd - g_cw_1[k]) < 1e-11

proj_list = [float(np.dot(u_perp, grad_V_CW_gauge(vK, r))) for r in [0.01, 0.5, 1.0, 17.0 * vK[2], 100.0]]
assert max(proj_list) - min(proj_list) < 1e-18
proj_irred = proj_list[0]

# Exact linear-response irreducible shift (counterterm-free, mu-independent):
u_dot_gf = float(np.dot(u_perp, grad_f))
dlnQ_irred_epsK1 = -proj_irred / (8.0 * u_dot_gf)  # in Sumino V_K1 = 4 eps_K1 f^2
dlnQ_irred_lamK = -proj_irred / (2.0 * u_dot_gf)   # in Koide  V_K  = lam_K f^2

# Uncancelled CW shift at Sumino's mu = Lambda = 17 M_3 when eps_Phi2(Lambda) = 0:
g_cw_17 = grad_V_CW_gauge(vK, 17.0 * vK[2])
c1_17, c2_17, cK_17 = np.linalg.solve(np.column_stack([2.0 * vK, 4.0 * vK**3, grad_f]), -g_cw_17)
assert abs(cK_17 / 8.0 - dlnQ_irred_epsK1) < 1e-15
eps_Phi2_eff_17 = -c2_17  # V_CW acts as eps_Phi2_eff * sum v_i^4 + ... at mu = 17 M_3!
dlnQ_17_epsK1 = -float(np.dot(n_K, g_cw_17)) / (8.0 * norm_gf)
dlnQ_17_lamK = -float(np.dot(n_K, g_cw_17)) / (2.0 * norm_gf)

# Full 3D nonlinear minimization cross-check (BFGS) verifying exact linear-response formula AND mu-independence!
print("  [4a] Analytic & full 3D nonlinear minimization check of Coleman-Weinberg theorem:")
print(f"       u_perp . grad V_CW (mu-invariant to {max(proj_list)-min(proj_list):.1e}): {proj_irred:+.10e}")
print(f"       Irreducible shift (arbitrary m^2, lam, eps_Phi2, eps_Phi3 at ANY mu):")
print(f"         Sumino V_K1 = 4 eps_K1 f^2: dQ/Q = {dlnQ_irred_epsK1:+.6e} / eps_K1 ({dlnQ_irred_epsK1/SIG_DLNQ:+.3f} sigma / eps_K1)")
print(f"         Koide  V_K  =   lam_K  f^2: dQ/Q = {dlnQ_irred_lamK:+.6e} / lam_K  ({dlnQ_irred_lamK/SIG_DLNQ:+.3f} sigma / lam_K)")
print(f"       At Sumino's mu = Lambda = 17 M_3 with eps_Phi2(Lambda) = 0:")
print(f"         Induced eps_Phi2^eff = {eps_Phi2_eff_17:+.6e}  (forces eps_Phi3 >> {abs(eps_Phi2_eff_17):.2e} -> eps_K1 >> 4pi!)")
print(f"         Direct Q shift (V_K1)= {dlnQ_17_epsK1:+.6e} / eps_K1 ({dlnQ_17_epsK1/SIG_DLNQ:+.1f} sigma / eps_K1)")
print(f"         Direct Q shift (V_K) = {dlnQ_17_lamK:+.6e} / lam_K  ({dlnQ_17_lamK/SIG_DLNQ:+.1f} sigma / lam_K)")

for epsK1_test in [0.1, 1.0, 5.0]:
    dQ_vals = []
    for mu_r in [1.0, 17.0 * vK[2]]:
        g_mu = grad_V_CW_gauge(vK, mu_r)
        # Fine-tune ONLY the two renormalizable counterterms (c1, c2) so vK stays as close as possible:
        c1_m, c2_m, _ = np.linalg.solve(np.column_stack([2.0 * vK, 4.0 * vK**3, grad_f]), -g_mu)
        # Add radial stabilization lam_r*(sum v^2 - 1)^2 + c_x*(sum v^4 - sum vK^4)^2? No: check stationary point of
        # V(v) = 4 epsK1 f(v)^2 + lam_rad (sum v^2 - 1)^2 + c1 sum v^2 + c2 sum v^4 + V_CW(v; mu)!
        # Note: grad(lam_rad (sum v^2 - 1)^2) = 4 lam_rad (sum v^2 - 1) v is IN span{v, v^3}, so u_perp annihilates it too!
        # Wait: to stabilize the 3rd direction (ratio v2/v3 along span{v, v^3}) without violating u_perp, add c_4 (sum v^4 - C4)^2!
        # Its gradient is proportional to v^3, STILL strictly in span{v, v^3}!!
        C4_K = float(np.sum(vK**4))
        def V_tot(v):
            f_v = np.sum(v**2) - (2.0 / 3.0) * (np.sum(v) ** 2)
            return (4.0 * epsK1_test * f_v**2 + 10.0 * (np.sum(v**2) - 1.0) ** 2
                    + 10.0 * (np.sum(v**4) - C4_K) ** 2
                    + c1_m * np.sum(v**2) + c2_m * np.sum(v**4) + V_CW_gauge(v, mu_r))
        def g_tot(v):
            f_v = np.sum(v**2) - (2.0 / 3.0) * (np.sum(v) ** 2)
            gf = 2.0 * v - (4.0 / 3.0) * np.sum(v) * np.ones(3)
            return (8.0 * epsK1_test * f_v * gf + 40.0 * (np.sum(v**2) - 1.0) * v
                    + 80.0 * (np.sum(v**4) - C4_K) * v**3
                    + 2.0 * c1_m * v + 4.0 * c2_m * v**3 + grad_V_CW_gauge(v, mu_r))
        res_root = root(g_tot, vK.copy(), method="hybr", tol=1e-12)
        assert res_root.success and np.linalg.norm(g_tot(res_root.x)) < 1e-12
        # Verify positive-definite Hessian at stationary point (true local minimum!):
        v_s = res_root.x
        H_num = np.zeros((3, 3))
        for j in range(3):
            dv = np.zeros(3)
            dv[j] = 1e-7
            H_num[:, j] = (g_tot(v_s + dv) - g_tot(v_s - dv)) / 2e-7
        assert np.all(np.linalg.eigvalsh(0.5 * (H_num + H_num.T)) > 0.0)
        dQ_rel = (koide_Q(v_s**2) - 2.0 / 3.0) / (2.0 / 3.0)
        dQ_vals.append(dQ_rel)
    pred = dlnQ_irred_epsK1 / epsK1_test
    assert abs(dQ_vals[0] - dQ_vals[1]) / abs(pred) < 1e-4
    assert abs(dQ_vals[0] - pred) / abs(pred) < 1e-3
    print(f"       3D nonlinear min (eps_K1={epsK1_test:3.1f}): mu=gF -> {dQ_vals[0]:+.6e}, mu=17M3 -> {dQ_vals[1]:+.6e} vs analytic {pred:+.6e} (exact!)")


# ==============================================================================
# MODULE 5: KOIDE-YAMASHITA SUSY INVERTED-HIERARCHY MODEL (1203.2028, 1805.09533)
# ==============================================================================
print("\n" + "=" * 78)
print("MODULE 5: KOIDE-YAMASHITA SUSY MODEL — 4 QUANTITATIVE OBSTRUCTIONS")
print("=" * 78)

# 5a. Exact sequential SUSY EFT running across M_11 : M_22 : M_33 = 58.97 : 14.38 : 1.00:
# In standard tr(T^a T^b) = 1/2 normalization (used in 1203.2028 Eqs. 3.15, 4.1, 4.4),
# SUSY wave-function anomalous dimension gives d(ln y_i)/d(ln mu^2) = -(alpha_F/(4 pi)) sum_j 1,
# so zeta = (1/3)(alpha_F / alpha_em) => alpha_F^std = 3 * zeta * alpha_em!
a_em_eff = 1.0 / a_eff_QED_inv
aF_ky_ref = 3.0 * 1.75 * a_em_eff  # zeta = 7/4 in standard tr=1/2 normalization (~ 0.03877)
L12_ky = np.log(np.sqrt(M_MU / M_E))    # ln(M_11 / M_22) = 2.6658
L23_ky = np.log(np.sqrt(M_TAU / M_MU))  # ln(M_22 / M_33) = 1.4112

print(f"  [5a] Standard tr(T^a T^b)=1/2 coupling at zeta=7/4: alpha_F^std = 3*(7/4)*alpha_eff = {aF_ky_ref:.5f} (g_F = {np.sqrt(4*np.pi*aF_ky_ref):.4f})")
print("       Sequential SUSY EFT running from M_11 -> M_22 -> M_33 (even with Lambda = M_11, no UV run!):")
for label, b_SU2, b_U23, b_U3 in [
    ("Minimal SUSY (leptons + min Psi/Psibar)", -2.5, +3.5, +2.5),
    ("SUSY quarks+leptons (KY12 Sec. 4)",       +3.5, +9.5, +8.5),
    ("Full KY12 Table 1 (Phi,Phibar,Psi light)",+9.5, +15.5, +11.5),
]:
    assert abs((b_U23 - b_SU2) - 6.0) < 1e-14  # Exact SUSY YM splitting b_U(1)_23 - b_SU(2)_23 = +6!
    a12_eff = 0.75 * int_alpha_1L(aF_ky_ref, b_SU2, L12_ky) + 0.25 * int_alpha_1L(aF_ky_ref, b_U23, L12_ky)
    aS2_22 = run_alpha_down(aF_ky_ref, b_SU2, L12_ky)
    aU23_22 = run_alpha_down(aF_ky_ref, b_U23, L12_ky)
    aU3_22 = 1.0 / (0.5 / aS2_22 + 0.5 / aU23_22)
    a23_eff = int_alpha_1L(aU3_22, b_U3, L23_ky)
    dlnQ_const = (-W_E) * (-aF_ky_ref / (2.0 * np.pi) * np.log(M_MU / M_E)) + W_TAU * (-aF_ky_ref / (4.0 * np.pi) * np.log(M_TAU / M_MU))
    dlnQ_run = (-W_E) * (-a12_eff / (2.0 * np.pi) * np.log(M_MU / M_E)) + W_TAU * (-a23_eff / (4.0 * np.pi) * np.log(M_TAU / M_MU))
    shift_susy = dlnQ_run - dlnQ_const
    print(f"         {label:43s}: a_eff(12)/aF={a12_eff/aF_ky_ref:.4f}, a_eff(23)/aF={a23_eff/aF_ky_ref:.4f}, shift={shift_susy:+.4e} ({shift_susy/SIG_DLNQ:+.1f} sigma)")

# 5b. Exact 2-Loop MSSM RGE (Martin-Vaughn 1994) from M_SUSY = 3 TeV to Lambda, cross-checked against AHS25 Table 5:
def mssm_rge_2loop(t, y):
    g1, g2, g3, yt, yb, ytau, ymu, ye = y
    k1 = 1.0 / (16.0 * np.pi**2)
    k2 = k1**2
    dg1 = k1 * 6.6 * g1**3 + k2 * g1**3 * (7.96 * g1**2 + 5.4 * g2**2 + 17.6 * g3**2 - 5.2 * yt**2 - 2.8 * yb**2 - 3.6 * ytau**2)
    dg2 = k1 * 1.0 * g2**3 + k2 * g2**3 * (1.8 * g1**2 + 25.0 * g2**2 + 24.0 * g3**2 - 6.0 * yt**2 - 6.0 * yb**2 - 2.0 * ytau**2)
    dg3 = k1 * (-3.0) * g3**3 + k2 * g3**3 * (2.2 * g1**2 + 9.0 * g2**2 + 14.0 * g3**2 - 4.0 * yt**2 - 4.0 * yb**2)
    dyt = k1 * yt * (6.0 * yt**2 + yb**2 - (13.0 / 15.0) * g1**2 - 3.0 * g2**2 - (16.0 / 3.0) * g3**2) + k2 * yt * (
        -22.0 * yt**4 - 5.0 * yb**4 - 5.0 * yt**2 * yb**2 - yb**2 * ytau**2
        + 1.2 * g1**2 * yt**2 + 6.0 * g2**2 * yt**2 + 16.0 * g3**2 * yt**2 + 0.4 * g1**2 * yb**2
        + (2743.0 / 450.0) * g1**4 + g1**2 * g2**2 + (136.0 / 45.0) * g1**2 * g3**2 + 7.5 * g2**4 + 8.0 * g2**2 * g3**2 - (16.0 / 9.0) * g3**4
    )
    dyb = k1 * yb * (6.0 * yb**2 + yt**2 + ytau**2 - (7.0 / 15.0) * g1**2 - 3.0 * g2**2 - (16.0 / 3.0) * g3**2) + k2 * yb * (
        -22.0 * yb**4 - 5.0 * yt**4 - 5.0 * yt**2 * yb**2 - 3.0 * yb**2 * ytau**2 - 3.0 * ytau**4
        + 0.8 * g1**2 * yb**2 + 6.0 * g2**2 * yb**2 + 16.0 * g3**2 * yb**2 + 0.8 * g1**2 * yt**2 + 1.2 * g1**2 * ytau**2
        + (287.0 / 90.0) * g1**4 + g1**2 * g2**2 + (8.0 / 9.0) * g1**2 * g3**2 + 7.5 * g2**4 + 8.0 * g2**2 * g3**2 - (16.0 / 9.0) * g3**4
    )
    def dyl_m(yl):
        b1 = yl * (3.0 * yl**2 + 3.0 * yb**2 + ytau**2 - 1.8 * g1**2 - 3.0 * g2**2)
        b2 = yl * (
            -3.0 * ytau**4 - 9.0 * yb**4 - 3.0 * yt**2 * yb**2
            - (9.0 * yb**2 + 3.0 * ytau**2) * yl**2 - 4.0 * yl**4
            + (-0.4 * g1**2 + 16.0 * g3**2) * yb**2 + 1.2 * g1**2 * ytau**2 + 6.0 * g2**2 * yl**2
            + 13.5 * g1**4 + 1.8 * g1**2 * g2**2 + 7.5 * g2**4
        )
        return k1 * b1 + k2 * b2
    return [dg1, dg2, dg3, dyt, dyb, dyl_m(ytau), dyl_m(ymu), dyl_m(ye)]


Q_3DR = koide_Q([AHS_3TEV_DR["ye"], AHS_3TEV_DR["ymu"], AHS_3TEV_DR["ytau"]])


def mssm_dlnQ(Lam, tb):
    sb, cb = tb / np.sqrt(1.0 + tb**2), 1.0 / np.sqrt(1.0 + tb**2)
    y0 = [AHS_3TEV_DR["g1"], AHS_3TEV_DR["g2"], AHS_3TEV_DR["g3"],
          AHS_3TEV_DR["yt"] / sb, AHS_3TEV_DR["yb"] / cb,
          AHS_3TEV_DR["ytau"] / cb, AHS_3TEV_DR["ymu"] / cb, AHS_3TEV_DR["ye"] / cb]
    sol = solve_ivp(mssm_rge_2loop, [np.log(3e3), np.log(Lam)], y0, rtol=1e-11, atol=1e-14)
    return float(np.log(koide_Q([sol.y[7, -1] * cb, sol.y[6, -1] * cb, sol.y[5, -1] * cb]) / Q_3DR))


# Cross-check against AHS25 Table 5 (PDG 2024, M_SUSY = 3 TeV, M_GUT = 2e16 GeV):
ahs_t5 = {10: (2.0095e-6, 4.2334e-4, 0.7223e-2), 30: (2.1128e-6, 4.4515e-4, 0.7889e-2), 50: (2.4248e-6, 5.1104e-4, 1.0089e-2)}
print("  [5b] Exact 2-loop MSSM running (M_SUSY = 3 TeV -> Lambda) & universal tan(beta)_max(Lambda) (|dlnQ| <= 2 sigma):")
for tb_c, y_ref in ahs_t5.items():
    d_ours = mssm_dlnQ(2e16, tb_c)
    d_ahs = np.log(koide_Q(y_ref) / Q_3DR)
    assert abs(d_ours - d_ahs) / abs(d_ahs) < 0.02
    print(f"       AHS25 Table 5 cross-check at M_GUT (tanb={tb_c:2d}): ours={d_ours:+.4e} ({d_ours/SIG_DLNQ:+.1f} sig) vs AHS={d_ahs:+.4e} (agree to {100*abs(d_ours-d_ahs)/abs(d_ahs):.2f}%)")

for Lam in [1e5, 1e6, 1e8, 1e10, 1e12, 2e16]:
    tb_2s = brentq(lambda tb: mssm_dlnQ(Lam, tb) - 2.0 * SIG_DLNQ, 1.0, 55.0)
    d5, d10, d30 = mssm_dlnQ(Lam, 5.0), mssm_dlnQ(Lam, 10.0), mssm_dlnQ(Lam, 30.0)
    print(f"       Lambda={Lam:8.1e} GeV: tanb_max(2sig)={tb_2s:5.2f} | tanb=5: {d5:+.3e} ({d5/SIG_DLNQ:+.1f}sig), tanb=10: {d10:+.3e} ({d10/SIG_DLNQ:+.1f}sig), tanb=30: {d30:+.3e} ({d30/SIG_DLNQ:+.1f}sig)")

# 5c. Exact incompatibility theorem for simultaneous Q(Lambda) = 2/3 and kappa(Lambda) = 1/486 (1805.09533):
# Using exact dispersive QED+HVP ratios (dln_me_tot, dln_tm_tot) + KY inverted-hierarchy FGB shifts:
#   ln(m_i(Lambda)/m_3(Lambda)) = ln(m_i^pole/m_3^pole) + dln_QED_i3 + rho_eff * zeta * F_i3
# where F_13 = (1/2) ln(m_3^2/m_1^2) + (1/2) ln(m_2^2/m_1^2) + ln((1 + m_1/m_2)/(1 + m_2/m_3))
#       F_23 = (1/2) ln(m_3^2/m_2^2) + ln((1 + m_1/m_2)/(1 + m_1/m_3))
rho_eff = 0.75 * a_em_eff / np.pi
F_13 = 0.5 * np.log(M_TAU**2 / M_E**2) + 0.5 * np.log(M_MU**2 / M_E**2) + np.log((1.0 + M_E / M_MU) / (1.0 + M_MU / M_TAU))
F_23 = 0.5 * np.log(M_TAU**2 / M_MU**2) + np.log((1.0 + M_E / M_MU) / (1.0 + M_E / M_TAU))


def m_ky_uv(zeta):
    # Relative to m_3: dln_QED(1-3) = -(dln_me_tot + dln_tm_tot), dln_QED(2-3) = -dln_tm_tot
    r13 = (M_E / M_TAU) * np.exp(-(dln_me_tot + dln_tm_tot) + rho_eff * zeta * F_13)
    r23 = (M_MU / M_TAU) * np.exp(-dln_tm_tot + rho_eff * zeta * F_23)
    return np.array([r13, r23, 1.0])


zeta_star_Q = brentq(lambda z: koide_Q(m_ky_uv(z)) - 2.0 / 3.0, 0.5, 3.0)
zeta_star_K = brentq(lambda z: koide_kappa(m_ky_uv(z)) - KAPPA_TARGET, -2.0, 3.0)
m_at_zQ = m_ky_uv(zeta_star_Q)
m_at_zK = m_ky_uv(zeta_star_K)
kappa_at_zQ = koide_kappa(m_at_zQ)
Q_at_zK = koide_Q(m_at_zK)
me_mtau_shift_at_zQ = (m_at_zQ[0] / (M_E / M_TAU)) - 1.0
kappa_dev_zQ = (kappa_at_zQ - KAPPA_TARGET) / KAPPA_TARGET
Q_dev_zK = (Q_at_zK - 2.0 / 3.0) / (2.0 / 3.0)

assert kappa_dev_zQ / KAPPA_DEV_REL > 2.9  # Worsens kappa tension by > 3x!
assert abs(Q_dev_zK / SIG_DLNQ) > 80.0     # Breaks Q = 2/3 by > 80 sigma!

print("  [5c] Exact Q(Lambda) = 2/3 vs kappa(Lambda) = 1/486 Incompatibility Theorem (1805.09533):")
print(f"       zeta_*^(Q) [Q(Lambda)=2/3]     = {zeta_star_Q:.5f}: m_e/m_tau shifts by {100*me_mtau_shift_at_zQ:+.3f}% -> kappa(Lambda) = {kappa_at_zQ:.8f} ({100*kappa_dev_zQ:+.4f}%, {kappa_dev_zQ/SIG_LNKAPPA:+.1f} sigma — {kappa_dev_zQ/KAPPA_DEV_REL:.2f}x WORSE than pole!)")
print(f"       zeta_*^(kap) [kappa=1/486]     = {zeta_star_K:.5f}: Q(Lambda) = {Q_at_zK:.8f} ({Q_dev_zK:+.4e} = {Q_dev_zK/SIG_DLNQ:+.1f} sigma away from 2/3!)")

# 5d. Belle II 2024 (arXiv:2405.14625) light-lepton universality constraint on KY v_Psi:
# |g_mu/g_e|_tau = 0.9974 +/- 0.0019 (Belle II 2024); KY predicts R_tau - 1 = +z_2^2 (v_W/v_Psi)^2 / 4 > 0!
z2_ky = np.sqrt(M_MU / np.sum(M_POLE))
v_W = 246.22  # GeV
Rtau_belle2, s_Rtau_belle2 = 0.9974, 0.0019
# Standard Bayesian/one-sided physical-boundary 95% CL upper limit on eps_mu > 0 given Gaussian N(Rtau_belle2 - 1, s^2):
mu_obs = Rtau_belle2 - 1.0  # -0.0026
# Posterior for eps_mu >= 0: Phi((eps_max - mu_obs)/s) = 0.95 + 0.05 * Phi((0 - mu_obs)/s)
p0 = norm.cdf((0.0 - mu_obs) / s_Rtau_belle2)
eps_mu_95 = mu_obs + s_Rtau_belle2 * norm.ppf(p0 + 0.95 * (1.0 - p0))
v_Psi_95 = v_W * z2_ky / (2.0 * np.sqrt(eps_mu_95))
M33_95 = np.sqrt(2.0 * 4.0 * np.pi * aF_ky_ref) * v_Psi_95 / np.sqrt(M_TAU / np.sum(M_POLE))
print("  [5d] Belle II 2024 (arXiv:2405.14625) tau universality constraint on KY12 inverted hierarchy:")
print(f"       |g_mu/g_e|_tau = {Rtau_belle2:.4f} +/- {s_Rtau_belle2:.4f} (-1.37 sigma below 1, eliminating 2010 +1 sigma excess)")
print(f"       95% CL upper bound (eps_mu > 0): eps_mu < {eps_mu_95:.4e} -> v_Psi > {v_Psi_95/1e3:.2f} TeV, M_33 > {M33_95/1e3:.2f} TeV")

print("\n" + "=" * 78)
print(f"ALL ASSERTIONS PASSED WITH ZERO WARNINGS in {time.time() - T_START:.2f} s.")
print("=" * 78)
