#!/usr/bin/env python3
"""
Independent, self-contained verification script for Physics Commons PC-000163 (PC-163):
  "Origin of the Koide relation among charged-lepton pole masses"

Dependencies: Python 3 standard library, numpy, scipy ONLY. No network or file I/O.
Reproduces and stress-tests every analytical identity, numerical value, inequality,
and bound reported in SOLUTION.md and CHANGES.md. Exits with code 0 iff all assertions pass.
"""

import math
import time
import warnings
import numpy as np
from scipy.integrate import quad, solve_ivp
from scipy.linalg import expm
from scipy.optimize import brentq, linprog
from scipy.special import spence
from scipy.stats import norm

warnings.simplefilter("error")  # Treat any numerical/integration warning as a hard failure.

T_START = time.time()

# ==============================================================================
# PHYSICAL CONSTANTS & PDG 2024/2026 / KNT19 / AHS25 INPUTS (from opened sources)
# ==============================================================================
# PDG 2024 lepton pole masses & electroweak inputs (arXiv:2510.01312 Eq. (2.2)):
# (Note: PDG 2026 updates m_e by +6.9e-10 MeV to 0.51099895069 MeV, shifting Q^pole by -1.2e-11.)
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
ALPHA_MZ_INV = 127.930        # MSbar alpha^{-1}(M_Z) used in #11212 / PDG
ZETA3 = 1.2020569031595942

# KNT19 Table 1 (arXiv:1911.00367) hadronic dispersion moments below sqrt(s) = 11.199 GeV
# (Total minus pQCD(>11.199 GeV) rows):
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
# MODULE 1: PDG 2024/2026 BASELINE & SENSITIVITY GEOMETRY
# ==============================================================================
print("=" * 78)
print("MODULE 1: PDG 2024/2026 CHARGED-LEPTON POLE BASELINE & SENSITIVITY GEOMETRY")
print("=" * 78)

M_POLE = np.array([M_E, M_MU, M_TAU])
Q_POLE = koide_Q(M_POLE)
Q_POLE_2026 = koide_Q([0.51099895069e-3, M_MU, M_TAU])
assert abs(Q_POLE_2026 - Q_POLE) < 2e-11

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
D_LNKAPPA_D_LNM = 0.5 - 1.5 * np.sqrt(M_POLE) / np.sum(np.sqrt(M_POLE))
SIG_LNKAPPA = abs(D_LNKAPPA_D_LNM[2]) * (SIG_M_TAU / M_TAU)
KAPPA_DEV_REL = (KAPPA_POLE - KAPPA_TARGET) / KAPPA_TARGET
KAPPA_SIGMA_POLE = KAPPA_DEV_REL / SIG_LNKAPPA

print(f"  Q^pole (PDG 2024/2026)    = {Q_POLE:.10f} +/- {SIG_Q:.10f} (PDG26 diff={Q_POLE_2026-Q_POLE:+.2e})")
print(f"  (Q^pole - 2/3)/(2/3)      = {DEV_REL_POLE:+.6e} +/- {SIG_DLNQ:.6e} ({SIGMA_POLE:+.2f} sigma)")
print(f"  m_tau^Koide               = {M_TAU_KOIDE*1e3:.5f} MeV (PDG: {M_TAU*1e3:.2f} +/- {SIG_M_TAU*1e3:.2f} MeV, diff = {(M_TAU_KOIDE-M_TAU)*1e3:+.4f} MeV = {(M_TAU_KOIDE-M_TAU)/SIG_M_TAU:+.2f} sigma)")
print(f"  Log weights w_i           = ({W_E:+.10f}, {W_MU:+.10f}, {W_TAU:+.10f})")
print(f"  Two-interval weights      : A_em = {A_EM:.6f} ({100*A_EM/A_TOT:.2f}%), A_mt = {A_MT:.6f} ({100*A_MT/A_TOT:.2f}%), A_tot = {A_TOT:.6f}")
print(f"  kappa^pole                = {KAPPA_POLE:.10f} vs 1/486 = {KAPPA_TARGET:.10f} ({100*KAPPA_DEV_REL:+.4f}%, {KAPPA_SIGMA_POLE:+.1f} sigma)")


# ==============================================================================
# MODULE 2: UV-FINITE 2-LOOP DISPERSIVE HVP, POSITIVITY LP, #11212 AUDIT & SM RGE
# ==============================================================================
print("\n" + "=" * 78)
print("MODULE 2: UV-FINITE 2-LOOP DISPERSIVE HVP, POSITIVITY LP, #11212 AUDIT & SM RGE")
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
    if z == 0.0:
        return 71.0 / 96.0 + np.pi**2 / 12.0
    if z == 1.0:
        return (143.0 - 16.0 * np.pi**2) / 96.0
    t1 = 48.0 * z**4 * np.log(z) ** 2 + 48.0 * z**2 * np.log(z) + 72.0 * z**2 + 8.0 * np.pi**2 * (z**4 - 3.0 * z**3 - 3.0 * z + 1.0) + 71.0
    t2 = -48.0 * (z + 1.0) ** 2 * (z**2 - z + 1.0) * (np.log(z) * np.log(z + 1.0) + spence(1.0 + z))
    t3 = -48.0 * (z - 1.0) ** 2 * (z**2 + z + 1.0) * (np.log(z) * np.log(1.0 - z) + spence(1.0 - z))
    return float((t1 + t2 + t3) / 96.0)


# 2a. Verify K_raw against scipy.integrate.quad, plus strict positivity of K_mass:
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

print("  [2a] 2-loop leptonic dispersion cross-checks vs Bekavac/Marquard/Martin:")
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
    S_var = 1e5
    B_lp = (B_raw / y_vec[:, None]) / S_var
    opts = {"primal_feasibility_tolerance": 1e-10, "dual_feasibility_tolerance": 1e-10}
    r_up = linprog(np.ones(4), A_ub=-B_lp, b_ub=-np.ones(n_grid), bounds=(None, None), method="highs", options=opts)
    r_lo = linprog(-np.ones(4), A_ub=B_lp, b_ub=np.ones(n_grid), bounds=(None, None), method="highs", options=opts)
    assert r_up.success and r_lo.success
    c_up = r_up.x / S_var
    c_lo = r_lo.x / S_var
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
    assert np.min((B_t @ c_up) / y_t) >= 1.0 - 1e-14
    assert np.max((B_t @ c_lo) / y_t) <= 1.0 + 1e-14
    v_lo, v_up = float(np.sum(c_lo)), float(np.sum(c_up))
    rel_err = KNT19_ERR / KNT19_OBS
    e_lo_L1 = float(np.sum(np.abs(c_lo) * rel_err))
    e_up_L1 = float(np.sum(np.abs(c_up) * rel_err))
    return v_lo, v_up, e_lo_L1, e_up_L1, c_lo, c_up


lp_tm_2pi = solve_positivity_lp(M_TAU, M_MU, 2.0 * M_PI)
lp_tm_pi0 = solve_positivity_lp(M_TAU, M_MU, M_PI0)
lp_me_2pi = solve_positivity_lp(M_MU, M_E, 2.0 * M_PI)
lp_me_pi0 = solve_positivity_lp(M_MU, M_E, M_PI0)

assert lp_tm_pi0[0] <= lp_tm_2pi[0] + 1e-12 and lp_tm_2pi[1] <= lp_tm_pi0[1] + 1e-12
assert lp_me_pi0[0] <= lp_me_2pi[0] + 1e-12 and lp_me_2pi[1] <= lp_me_pi0[1] + 1e-12


# Perturbative QCD tail above 11.199 GeV (N_f = 5 up to 2 M_t, N_f = 6 above 2 M_t):
def alpha_s_run(q):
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


# Cross-check K_g2 normalization against KNT19 Table 1 pQCD (> 11.199 GeV) row (0.48e-14, 2.07e-10, 5.33e-8):
ae_pqcd, _ = quad(lambda t: R_pqcd(np.exp(t)) * K_g2(np.exp(t), M_E), np.log(KNT19_SQ_MAX**2), np.log(1e10), epsrel=1e-9)
amu_pqcd, _ = quad(lambda t: R_pqcd(np.exp(t)) * K_g2(np.exp(t), M_MU), np.log(KNT19_SQ_MAX**2), np.log(1e10), epsrel=1e-9)
atau_pqcd, _ = quad(lambda t: R_pqcd(np.exp(t)) * K_g2(np.exp(t), M_TAU), np.log(KNT19_SQ_MAX**2), np.log(1e10), epsrel=1e-9)
assert abs(ae_pqcd * 1e14 - 0.48) < 0.02 and abs(amu_pqcd * 1e10 - 2.07) < 0.03 and abs(atau_pqcd * 1e8 - 5.33) < 0.05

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
print(f"       KNT19 pQCD norm chk : a_e={ae_pqcd*1e14:.3f}e-14 (0.48), a_mu={amu_pqcd*1e10:.3f}e-10 (2.07), a_tau={atau_pqcd*1e8:.3f}e-8 (5.33)")
print(f"       [tm, s >= (2m_pi)^2]: [{lp_tm_2pi[0]:.6e}, {lp_tm_2pi[1]:.6e}] (exp +/- {max(lp_tm_2pi[2],lp_tm_2pi[3]):.2e})")
print(f"       [tm, s >= m_pi0^2]  : [{lp_tm_pi0[0]:.6e}, {lp_tm_pi0[1]:.6e}] (exp +/- {had_tm_exp:.2e}); + pQCD tail {I_pqcd_tm:.4e} -> total ({had_tm_mid:.5e} +/- {had_tm_pos:.2e}_pos +/- {had_tm_exp:.2e}_exp)")
print(f"       [me, s >= m_pi0^2]  : [{lp_me_pi0[0]:.6e}, {lp_me_pi0[1]:.6e}] (exp +/- {had_me_exp:.2e}); + pQCD tail {I_pqcd_me:.4e} -> total ({had_me_mid:.5e} +/- {had_me_pos:.2e}_pos +/- {had_me_exp:.2e}_exp)")
print(f"       Top quark 2-loop VP : {I_top_tm:.3e} on [M_mu, M_tau] (negligible)")
print(f"       Total HVP shift dlnQ: {dlnQ_had:+.5e} +/- {dlnQ_had_pos:.2e}_pos +/- {dlnQ_had_exp:.2e}_exp ({dlnQ_had/SIG_DLNQ:+.3f} sigma)")
print(f"       BMW lattice stress  : Delta a_mu = +20e-10 at m_rho shifts dlnQ by {dlnQ_bmw:+.3e} ({dlnQ_bmw/SIG_DLNQ:+.4f} sigma)")

# 2d. Unified 3-loop pure-lepton EFT resummation + 2-loop dispersive HVP + 3-loop HVP-lepton VP-chain:
d1_me = 0.75 * A0 * L2_em
d2_CF2_me = (3.0 / 32.0) * A0**2 * L2_em
d1_tm = 0.75 * A0 * L2_mt
d2_CF2_tm = (3.0 / 32.0) * A0**2 * L2_mt


def run_qed_3L(a_start, mu_lo, mu_hi, nf):
    b0, b1, b2 = nf / 3.0, nf / 4.0, -(nf / 32.0 + 11.0 * nf**2 / 144.0)
    g0, g1 = 0.75, 3.0 / 32.0 - 5.0 * nf / 24.0
    g2 = (1.0 / 64.0) * (129.0 / 2.0 + (-46.0 + 48.0 * ZETA3) * nf - (140.0 / 27.0) * nf**2)

    def rhs(t, y):
        a, lnm = y
        return [b0 * a**2 + b1 * a**3 + b2 * a**4, -(g0 * a + g1 * a**2 + g2 * a**3)]

    sol = solve_ivp(rhs, [np.log(mu_lo**2), np.log(mu_hi**2)], [a_start, 0.0], rtol=1e-13, atol=1e-15)
    return float(sol.y[0, -1]), float(-sol.y[1, -1])


a_mu_3L, run_me_3L = run_qed_3L(A0, M_E, M_MU, nf=1)
a_tau_3L, run_tm_3L = run_qed_3L(a_mu_3L, M_MU, M_TAU, nf=2)

# Self-scale MSbar/OS matching constants (Marquard et al. 1606.06754 App. B & Table 1, QED limit):
z2_self = -0.75 * ZETA3 - 5.0 * np.pi**2 / 16.0 + 7.0 / 128.0 + 0.5 * np.pi**2 * np.log(2.0) + zm_FM_bekavac(1.0)
z3_0, z3_1, z3_2 = 4.360230, 3.177113, -1.922148
r_em = (M_E / M_MU) ** 2
dec_mu_on_e = (89.0 / 288.0 + 0.125 * r_em * ((8.0 / 15.0) * np.log(r_em) - 76.0 / 75.0)) * a_mu_3L**2
dec_tau_on_mu = (89.0 / 288.0 + 0.125 * Delta2_mt) * a_tau_3L**2

ln_ze = np.log(1.0 - A0 + z2_self * A0**2 + z3_0 * A0**3)
ln_zmu = np.log(1.0 - a_mu_3L + (z2_self + zm_FM_bekavac(M_E / M_MU)) * a_mu_3L**2 + z3_1 * a_mu_3L**3)
ln_ztau = np.log(1.0 - a_tau_3L + (z2_self + zm_FM_bekavac(M_E / M_TAU) + zm_FM_bekavac(M_MU / M_TAU)) * a_tau_3L**2 + z3_2 * a_tau_3L**3)

# Pure-lepton 3-loop EFT shift (zero double counting of zm_FM(1.0)!):
dln_me_3L_lep = run_me_3L + (ln_zmu - ln_ze) + dec_mu_on_e
dln_tm_3L_lep = run_tm_3L + (ln_ztau - ln_zmu) + dec_tau_on_mu

# Isolate pure O(alpha^3+) resummation remainder beyond 1L + 2L_CF2 + 2L_lep_disp:
d3_lep_me = dln_me_3L_lep - (d1_me + d2_CF2_me + I_e_me + I_mu_me)
d3_lep_tm = dln_tm_3L_lep - (d1_tm + d2_CF2_tm + I_e_tm + I_mu_tm + I_tau_tm)

# Add O(alpha^3) hadronic-lepton & hadronic-hadronic VP-chain cross-term on [M_mu, M_tau]:
def da_lep_q(q):
    return (A0 / 3.0) * np.log(q**2 / M_E**2) + (A0 / 3.0) * max(0.0, np.log(q**2 / M_MU**2))


def da_had_q(q):
    return 0.0062 * (q**2 / (q**2 + 0.85**2))


d3_vp_all_tm, _ = quad(lambda t: 0.75 * A0 * ((da_lep_q(np.exp(0.5 * t)) + da_had_q(np.exp(0.5 * t))) ** 2 / (1.0 - da_lep_q(np.exp(0.5 * t)) - da_had_q(np.exp(0.5 * t)))),
                       np.log(M_MU**2), np.log(M_TAU**2), epsrel=1e-11)
d3_vp_lep_tm, _ = quad(lambda t: 0.75 * A0 * (da_lep_q(np.exp(0.5 * t)) ** 2 / (1.0 - da_lep_q(np.exp(0.5 * t)))),
                       np.log(M_MU**2), np.log(M_TAU**2), epsrel=1e-11)
d3_vp_had_cross_tm = d3_vp_all_tm - d3_vp_lep_tm
d3_resum_me = d3_lep_me
d3_resum_tm = d3_lep_tm + d3_vp_had_cross_tm

# Total QED + leptonic VP + dispersive HVP + 3L resummation mass-ratio shifts:
dln_me_tot = d1_me + d2_CF2_me + I_e_me + I_mu_me + I_tau_me + had_me_mid + d3_resum_me
dln_tm_tot = d1_tm + d2_CF2_tm + I_e_tm + I_mu_tm + I_tau_tm + had_tm_mid + d3_resum_tm

# Pure-lepton baseline (zero hadrons) for comparison with #11212:
Q_MZ_PURE_LEP = koide_Q([M_E, M_MU * np.exp(dln_me_tot - had_me_mid),
                         M_TAU * np.exp(dln_me_tot - had_me_mid + dln_tm_tot - had_tm_mid - d3_vp_had_cross_tm)])

# Full dispersive Q_MSbar(M_Z):
m_MZ_disp = np.array([M_E, M_MU * np.exp(dln_me_tot), M_TAU * np.exp(dln_me_tot + dln_tm_tot)])
Q_MZ_DISP = koide_Q(m_MZ_disp)
DLNQ_QED_HVP = np.log(Q_MZ_DISP / Q_POLE)
REL_SHIFT_DISP = (Q_MZ_DISP - Q_POLE) / Q_POLE

# Effective 1-loop QED couplings reproducing shifts on each interval and overall (linear-weighted):
a_em_bar_inv = 1.0 / (dln_me_tot / (0.75 * L2_em) * np.pi)
a_mt_bar_inv = 1.0 / (dln_tm_tot / (0.75 * L2_mt) * np.pi)
DLNQ_QED_HVP_LIN = W_TAU * dln_tm_tot + (-W_E) * dln_me_tot
a_eff_QED_inv = 1.0 / ((DLNQ_QED_HVP_LIN / (1.5 * A_TOT)) * np.pi)
assert abs(1.0 / a_eff_QED_inv - (A_EM / a_em_bar_inv + A_MT / a_mt_bar_inv) / A_TOT) < 1e-14

# Compare with fixed-alpha(M_Z) linearized Arason (already flagged in #11212), SMDR/AHS25, HZ20:
a_MZ_pi = 1.0 / (ALPHA_MZ_INV * np.pi)
m_MZ_arason = M_POLE * (1.0 - a_MZ_pi * (1.0 + 0.75 * np.log(M_Z**2 / M_POLE**2)))
Q_MZ_ARASON = koide_Q(m_MZ_arason)
REL_SHIFT_ARASON = (Q_MZ_ARASON - Q_POLE) / Q_POLE
BIAS1 = REL_SHIFT_ARASON - REL_SHIFT_DISP

Q_MZ_AHS = koide_Q([AHS_MZ["ye"], AHS_MZ["ymu"], AHS_MZ["ytau"]])
REL_SHIFT_AHS = (Q_MZ_AHS - Q_POLE) / Q_POLE
BIAS2_AHS = REL_SHIFT_AHS - REL_SHIFT_DISP

M_TAU_2020 = 1776.86e-3
Q_POLE_2020 = koide_Q([M_E, M_MU, M_TAU_2020])
Q_MZ_HZ20 = koide_Q([0.48835e-3, 0.102877, 1.74743])
REL_SHIFT_HZ20 = (Q_MZ_HZ20 - Q_POLE_2020) / Q_POLE_2020
BIAS2_HZ20 = REL_SHIFT_HZ20 - REL_SHIFT_DISP

# Exact 1-loop EW flavor-breaking scale (Martin 1812.04100 Eqs. 4.3/4.5):
EW_FB_SCALE = AHS_MZ["ytau"] ** 2 / (16.0 * np.pi**2)
assert EW_FB_SCALE < 7e-7

# 2e. Exact reproduction and 4-term additive dissection of Commons #11212 (Q_MSbar(M_Z) = 0.66782023):
def reproduce_and_dissect_11212():
    m_p = {"e": 0.51099895069e-3, "mu": M_MU, "tau": M_TAU}
    a0_inv_26 = 137.035999177
    mz_26 = 91.1879
    d_light = zm_FM_bekavac(0.0)

    def active_s(mu):
        s2, s4 = 0.0, 0.0
        for thr, nc, q in [
            (0.000511, 1, -1.0), (0.105658, 1, -1.0),
            (0.30, 3, 2.0 / 3.0), (0.30, 3, -1.0 / 3.0), (0.50, 3, -1.0 / 3.0),
            (1.275, 3, 2.0 / 3.0), (1.77693, 1, -1.0), (4.196, 3, -1.0 / 3.0), (172.57, 3, 2.0 / 3.0)
        ]:
            if mu >= thr:
                s2 += nc * q * q
                s4 += nc * q**4
        return s2, s4

    def run_a(mu_t, fix_56=False, pure_lep=False):
        if pure_lep or mu_t < 1.0:
            a_inv = a0_inv_26
            for ml in (m_p["e"], m_p["mu"]):
                if mu_t > ml:
                    sub = 0.0 if fix_56 else 5.0 / 6.0
                    a_inv -= (2.0 / (3.0 * np.pi)) * (math.log(mu_t / ml) - sub)
            return 1.0 / a_inv
        if abs(mu_t - mz_26) < 1e-12:
            return 1.0 / ALPHA_MZ_INV
        thrs = sorted([t for t in (1.275, 1.77693, 4.196, 80.3625) if mu_t < t < mz_26], reverse=True)
        pts = [mz_26] + thrs + [mu_t]
        a = 1.0 / ALPHA_MZ_INV
        for i in range(len(pts) - 1):
            mu_hi, mu_lo = pts[i], pts[i + 1]
            s2, s4 = active_s(math.sqrt(mu_hi * mu_lo))
            sol = solve_ivp(lambda t, y: [2.0 * ((1.0 / 3.0) * s2 * (y[0] / np.pi) ** 2 + 0.25 * s4 * (y[0] / np.pi) ** 3) * np.pi],
                            (0.0, math.log(mu_lo / mu_hi)), [a], rtol=1e-12, atol=1e-14)
            a = float(sol.y[0, -1])
        return a

    def eval_variant(fix_56=False, pure_lep=False, continuous_alpha=False):
        a_m = {k: run_a(v, fix_56=fix_56, pure_lep=pure_lep) for k, v in m_p.items()}
        nl = {"e": 0, "mu": 1, "tau": 2}
        m_self = {lep: m_p[lep] * (1.0 - a_m[lep] / np.pi + (a_m[lep] / np.pi) ** 2 * (z2_self + nl[lep] * d_light))
                  for lep in ("e", "mu", "tau")}
        m_mz = {}
        for lep in ("e", "mu", "tau"):
            m = m_self[lep]
            mu0 = m_p[lep]
            thrs = sorted([t for t in (0.105658, 0.30, 0.50, 1.275, 1.77693, 4.196, 80.3625) if mu0 < t < mz_26])
            pts = [mu0] + thrs + [mz_26]
            ae_cur = a_m[lep] / np.pi
            for i in range(len(pts) - 1):
                a_lo, a_hi = pts[i], pts[i + 1]
                mu_mid = math.sqrt(a_lo * a_hi)
                if pure_lep:
                    s2 = sum(1.0 for ml in m_p.values() if mu_mid >= ml)
                    s4 = s2
                else:
                    s2, s4 = active_s(mu_mid)
                ae0 = ae_cur if continuous_alpha else (run_a(a_lo, fix_56=fix_56, pure_lep=pure_lep) / np.pi)
                sol = solve_ivp(lambda t, y: [2.0 * ((1.0 / 3.0) * s2 * y[0] ** 2 + 0.25 * s4 * y[0] ** 3),
                                              -2.0 * (0.75 * y[0] + (3.0 / 32.0 - 5.0 / 24.0 * s2) * y[0] ** 2)],
                                (0.0, math.log(a_hi / a_lo)), [ae0, 0.0], method="DOP853", rtol=1e-12, atol=1e-14)
                ae_cur = float(sol.y[0, -1])
                m *= math.exp(float(sol.y[1, -1]))
            m_mz[lep] = m
        return koide_Q([m_mz["e"], m_mz["mu"], m_mz["tau"]]), a_m

    Q_A, a_m_A = eval_variant(fix_56=False, pure_lep=False, continuous_alpha=False)
    Q_B, _ = eval_variant(fix_56=True, pure_lep=False, continuous_alpha=False)
    Q_C, _ = eval_variant(fix_56=True, pure_lep=True, continuous_alpha=True)
    # Verify exact reproduction of #11212 printed 0.6678202284:
    assert abs(Q_A - 0.6678202284) < 1e-9
    jump_1GeV = 1.0 / run_a(1.0001) - 1.0 / run_a(0.9999)
    return Q_A, Q_B, Q_C, a_m_A, jump_1GeV


Q_11212_A, Q_11212_B, Q_11212_C, a_m_11212, jump_11212 = reproduce_and_dissect_11212()
dQ_11212_56 = Q_11212_B - Q_11212_A
dQ_11212_badhad = Q_11212_C - Q_11212_B
dQ_11212_lep_hi = Q_MZ_PURE_LEP - Q_11212_C
dQ_11212_truehad = Q_MZ_DISP - Q_MZ_PURE_LEP
assert abs((dQ_11212_56 + dQ_11212_badhad + dQ_11212_lep_hi + dQ_11212_truehad) - (Q_MZ_DISP - Q_11212_A)) < 1e-14

print("  [2c] Multi-Loop QED + Dispersive HVP Decomposition (pole -> M_Z):")
print(f"       dln(m_mu/m_e)  = {dln_me_tot:+.8f}  (1L={d1_me:+.6e}, 2L_CF2={d2_CF2_me:+.3e}, 2L_lep={I_e_me+I_mu_me+I_tau_me:+.5e}, 2L_had={had_me_mid:+.3e}, 3L_res={d3_resum_me:+.3e})")
print(f"       dln(m_tau/m_mu)= {dln_tm_tot:+.8f}  (1L={d1_tm:+.6e}, 2L_CF2={d2_CF2_tm:+.3e}, 2L_lep={I_e_tm+I_mu_tm+I_tau_tm:+.5e}, 2L_had={had_tm_mid:+.5e}, 3L_res={d3_resum_tm:+.3e})")
print(f"       Effective 1/alpha_bar: [e,mu]={a_em_bar_inv:.3f}, [mu,tau]={a_mt_bar_inv:.3f}, linear-weighted overall={a_eff_QED_inv:.3f} (curv={DLNQ_QED_HVP - DLNQ_QED_HVP_LIN:+.2e})")
print(f"       Q_MSbar(M_Z) [Dispersive] = {Q_MZ_DISP:.10f}, (Q-Q^pole)/Q^pole = {REL_SHIFT_DISP:+.6e} ({REL_SHIFT_DISP/SIG_DLNQ:+.1f} sigma)")
print(f"       Q_MSbar(M_Z) [Pure-lep]   = {Q_MZ_PURE_LEP:.10f}")
print(f"       Q_MSbar(M_Z) [#11212]     = {Q_11212_A:.10f} (gap Ours - #11212 = {Q_MZ_DISP - Q_11212_A:+.4e} = {(Q_MZ_DISP - Q_11212_A)/SIG_Q:+.3f} sigma)")
print(f"         Dissection of Ours - #11212 ({Q_MZ_DISP - Q_11212_A:+.4e}; #11212 alpha^-1 jump at 1 GeV = {jump_11212:+.3f}, alpha^-1(m_tau)={1/a_m_11212['tau']:.3f}):")
print(f"           (1) Remove spurious -5/6 in alpha_MSbar(<1 GeV): {dQ_11212_56:+.4e} ({dQ_11212_56/SIG_Q:+.3f} sigma)")
print(f"           (2) Remove wrong-sign unbalanced hadrons/resets: {dQ_11212_badhad:+.4e} ({dQ_11212_badhad/SIG_Q:+.3f} sigma)")
print(f"           (3) Heavy-lepton decoup + Bekavac FM + 3L lep  : {dQ_11212_lep_hi:+.4e} ({dQ_11212_lep_hi/SIG_Q:+.3f} sigma)")
print(f"           (4) Add true dispersive HVP (2L + 3L VP cross) : {dQ_11212_truehad:+.4e} ({dQ_11212_truehad/SIG_Q:+.3f} sigma)")
print(f"       Q_MSbar(M_Z) [Arason MZ]  = {Q_MZ_ARASON:.10f}, Bias 1 = {BIAS1:+.4e} ({BIAS1/SIG_DLNQ:+.2f} sigma; already noted in #11212)")
print(f"       Q_MSbar(M_Z) [SMDR/AHS25] = {Q_MZ_AHS:.10f}, Bias 2a = {BIAS2_AHS:+.4e} ({BIAS2_AHS/SIG_DLNQ:+.2f} sigma; dQ={Q_MZ_AHS-Q_MZ_DISP:+.3e})")
print(f"       Q_MSbar(M_Z) [SMDR/HZ20]  = {Q_MZ_HZ20:.10f}, Bias 2b = {BIAS2_HZ20:+.4e} ({BIAS2_HZ20/SIG_DLNQ:+.2f} sigma)")
print(f"       1-loop EW flavor breaking : y_tau^2/(16 pi^2) = {EW_FB_SCALE:.2e} -> |dln Q_EW| < {W_TAU*EW_FB_SCALE*2:.2e} (< 0.03 sigma)")


# 2f. 2-Loop SM RGE from M_Z to M_Pl (Machacek-Vaughn / Buttazzo et al. 2013):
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
        yt_c = -1.5 * yt**2 if is_b else 0.0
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

print("  [2d] 2-Loop SM Running of Q_MSbar(mu) & Inverse Down-Quark K^{-1}(d,s,b) (M_Z -> M_Pl):")
Q_MZ_rge = koide_Q([AHS_MZ["ye"], AHS_MZ["ymu"], AHS_MZ["ytau"]])
for i, sc in enumerate(sm_scales):
    ytau_s, ymu_s, ye_s = sol_sm.y[7, i], sol_sm.y[8, i], sol_sm.y[9, i]
    yb_s, ys_s, yd_s = sol_sm.y[4, i], sol_sm.y[5, i], sol_sm.y[6, i]
    dlnQ_s = np.log(koide_Q([ye_s, ymu_s, ytau_s]) / Q_MZ_rge)
    Q_full_s = Q_MZ_DISP * np.exp(dlnQ_s)
    Kinv_dsb = koide_Q([1.0 / yd_s, 1.0 / ys_s, 1.0 / yb_s])
    print(f"       mu={sc:9.2e} GeV: dlnQ_SM(vs MZ)={dlnQ_s:+.4e} ({dlnQ_s/SIG_DLNQ:+.2f} sig), Q_full={Q_full_s:.7f}, K^-1(d,s,b)={Kinv_dsb:.6f}")

mu_dsb_cross = np.exp(brentq(lambda lnm: koide_Q([1.0 / sol_sm.sol(lnm)[6], 1.0 / sol_sm.sol(lnm)[5], 1.0 / sol_sm.sol(lnm)[4]]) - 2.0 / 3.0,
                             np.log(M_Z), np.log(1e9)))
print(f"       Rivero (2606.10060) PDG24 check: K^-1(d,s,b) = 2/3 crosses at mu = {mu_dsb_cross/1e3:.2f} TeV (note #11212 PDG26 update: 993.98 GeV)")


# ==============================================================================
# MODULE 3: SUMINO U(3)_F SEQUENTIAL-EFT RUNNING & SU(2)_L x U(3)_F UNIFICATION
# ==============================================================================
print("\n" + "=" * 78)
print("MODULE 3: SUMINO U(3)_F SEQUENTIAL EFT, GAUGE SPLITTING & UNIFICATION BOUND")
print("=" * 78)

T_U3 = [np.eye(3, dtype=complex) / np.sqrt(6.0)]
for lam in [
    [[0, 1, 0], [1, 0, 0], [0, 0, 0]], [[0, -1j, 0], [1j, 0, 0], [0, 0, 0]], [[1, 0, 0], [0, -1, 0], [0, 0, 0]],
    [[0, 0, 1], [0, 0, 0], [1, 0, 0]], [[0, 0, -1j], [0, 0, 0], [1j, 0, 0]], [[0, 0, 0], [0, 0, 1], [0, 1, 0]],
    [[0, 0, 0], [0, 0, -1j], [0, 1j, 0]], [[1.0 / np.sqrt(3.0), 0, 0], [0, 1.0 / np.sqrt(3.0), 0], [0, 0, -2.0 / np.sqrt(3.0)]]
]:
    T_U3.append(0.5 * np.array(lam, dtype=complex))

for a in range(9):
    for b in range(9):
        assert abs(np.trace(T_U3[a] @ T_U3[b]) - (0.5 if a == b else 0.0)) < 1e-15

v_norm = np.sqrt(M_POLE / M_TAU)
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
    print(f"       g_0/g_3={ratio:.2f}: d23 rel_rem={(d23_full-d23_eft)/d23_eft:+.4e}, d12 rel_rem={(d12_full-d12_eft)/d12_eft:+.4e}")

L32 = np.log(np.sqrt(M_TAU / M_MU))
L21 = np.log(np.sqrt(M_MU / M_E))


def int_alpha_1L(a_hi, b, L):
    if abs(b) < 1e-12:
        return a_hi
    x = b * a_hi * L / (2.0 * np.pi)
    assert 1.0 + x > 0.0
    return (2.0 * np.pi / (b * L)) * np.log(1.0 + x)


def run_alpha_down(a_hi, b, L):
    val = 1.0 / a_hi + b * L / (2.0 * np.pi)
    assert val > 0.0
    return 1.0 / val


def sumino_eft_shift(a_unif, n_W, ratio_Lam_M3, n_s=(3, 2, 1), n_W_uv=None):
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
    aSU2_M3 = a3_M3
    aU12_M3 = 1.0 / ((2.0 / 3.0) / a0_M3 + (1.0 / 3.0) / a3_M3)
    a_eff_32 = 0.5 * (int_alpha_1L(aSU2_M3, b_SU2, L32) + int_alpha_1L(aU12_M3, b_U1_12, L32))
    aSU2_M2 = run_alpha_down(aSU2_M3, b_SU2, L32)
    aU12_M2 = run_alpha_down(aU12_M3, b_U1_12, L32)
    aU1_M2 = 1.0 / (0.5 / aSU2_M2 + 0.5 / aU12_M2)
    a_eff_21 = int_alpha_1L(aU1_M2, b_U1_1, L21)
    aU1_M1 = run_alpha_down(aU1_M2, b_U1_1, L21)

    dln_tm_F = -(3.0 / (8.0 * np.pi)) * a_eff_32 * np.log(M_TAU / M_MU)
    dln_me_F = -(3.0 / (8.0 * np.pi)) * a_eff_21 * np.log(M_MU / M_E)
    dlnQ_F = W_TAU * dln_tm_F + (-W_E) * dln_me_F
    return dlnQ_F, a_eff_32, a_eff_21, a3_M3, a0_M3, aSU2_M2, aU12_M2, aU1_M1


def alpha2_SM(mu):
    g2_val = float(sol_sm.sol(np.log(mu))[1])
    return g2_val**2 / (4.0 * np.pi)


print("  [3b] SU(2)_L x U(3)_F Unification Scale mu_unif = Lambda (central & +/-2sigma PDG 2024/2026):")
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

    mu_cen = solve_unif_scale(-DEV_REL_POLE)
    mu_lo2 = solve_unif_scale(-DEV_REL_POLE - 2.0 * SIG_DLNQ)
    mu_hi2 = solve_unif_scale(-DEV_REL_POLE + 2.0 * SIG_DLNQ)
    mu_min2, mu_max2 = min(mu_lo2, mu_hi2), max(mu_lo2, mu_hi2)
    out = sumino_eft_shift(alpha2_SM(mu_cen), n_W, rat_LM3, ns, n_W_uv)
    M3_c = mu_cen / rat_LM3
    M12_c = M3_c * np.sqrt(0.5 * (M_E + M_MU) / M_TAU)
    M1_c = M3_c * np.sqrt(M_E / M_TAU)
    M1_min2 = (mu_min2 / rat_LM3) * np.sqrt(M_E / M_TAU)
    M1_max2 = (mu_max2 / rat_LM3) * np.sqrt(M_E / M_TAU)
    print(f"       {label:42s}: Lam={mu_cen/1e3:8.1f} TeV, M3={M3_c/1e3:7.1f} TeV, M12={M12_c/1e3:6.1f} TeV, "
          f"M1={M1_c/1e3:6.2f} TeV [2sig: {M1_min2/1e3:.2f}-{M1_max2/1e3:.2f}], a3/a0={out[3]/out[4]:.3f}")

# 3c. Collider partonic cross-section comparison A_1^1 vs Z'_SSM (ATLAS 1903.06248 ee channel):
sW2 = 0.23122
cW2 = 1.0 - sW2
W_u_ssm = (((0.5 - (2.0 / 3.0) * sW2) ** 2 + ((2.0 / 3.0) * sW2) ** 2) / (sW2 * cW2)) * 0.0306
W_d_ssm = (((-0.5 + (1.0 / 3.0) * sW2) ** 2 + ((1.0 / 3.0) * sW2) ** 2) / (sW2 * cW2)) * 0.0306
W_A11 = 4.0 * (2.0 / 15.0)
assert W_A11 / W_u_ssm > 21.0 and W_A11 / W_d_ssm > 16.0
print(f"  [3c] Partonic sigma*BR(pp -> A_1^1 -> e+e-) / Z'_SSM: uu = {W_A11/W_u_ssm:.2f}x, dd = {W_A11/W_d_ssm:.2f}x "
      f"(Gamma/M = 5 alpha_em = {5*ALPHA0:.3%}; ATLAS 1903.06248 ee limits: Z'_psi > 4.1 TeV, Z'_chi > 4.6 TeV, Z'_SSM > 4.9 TeV)")


# ==============================================================================
# MODULE 4: SUMINO (arXiv:0812.2103 SECS. 4-6) TRUE-VACUUM CW ANALYSIS
# ==============================================================================
print("\n" + "=" * 78)
print("MODULE 4: SUMINO (0812.2103 SECS. 4-6) TRUE NON-REAL-DIAGONAL VACUUM CW AUDIT")
print("=" * 78)

# 4a. True non-real-diagonal vacuum Phi_0 and X_0 (0812.2103 Eqs. 4.10, 5.4) & withdrawal of u_perp claim:
roots_x0 = np.roots([8.0, 0.0, 4.0, -np.sqrt(2.0)])
x0 = float(roots_x0[np.isreal(roots_x0)].real[0])
Phi0 = T_U3[0] + np.sqrt(1.0 - x0**2) * T_U3[2] + x0 * T_U3[8]
X0 = np.diag([-1.0] + [1.0] * 8).astype(complex)

evals0, U0 = np.linalg.eigh(Phi0)
idx0 = np.argsort(evals0)
v_sum = evals0[idx0]
U0 = U0[:, idx0]
assert abs(np.sum(v_sum**2) - 1.0) < 1e-15 and abs(koide_Q(v_sum**2) - 2.0 / 3.0) < 1e-14
assert np.max(np.abs(U0 @ np.diag(v_sum) @ U0.conj().T - Phi0)) < 1e-15

# Verify M_sym = U0^T U0 swaps v_1 <-> v_3 so V_Phi3(Phi(v)) = 2 v_1^2 v_3^2 + v_2^4 != sum v_i^4:
M_sym = U0.T @ U0
assert np.max(np.abs(np.abs(M_sym) - np.array([[0, 0, 1], [0, 1, 0], [1, 0, 0]]))) < 1e-14


def make_Phi_eig(v):
    return U0 @ np.diag(v) @ U0.conj().T


def V_Phi2_mat(P):
    P2 = P.conj().T @ P
    return float(np.trace(P2 @ P2).real)


def V_Phi3_mat(P):
    return float(np.trace(P @ P.T @ P.conj() @ P.conj().T).real)


def V_PhiX1_at_X0_mat(P):
    p0 = 2.0 * np.trace(T_U3[0] @ P)
    n2 = 2.0 * np.trace(P.conj().T @ P).real
    return float(-(5.0 / 8.0) * abs(p0) ** 2 - (1.0 / 18.0) * n2)


assert abs(V_Phi3_mat(make_Phi_eig(v_sum)) - (2.0 * v_sum[0] ** 2 * v_sum[2] ** 2 + v_sum[1] ** 4)) < 1e-15
assert abs(V_PhiX1_at_X0_mat(make_Phi_eig(v_sum)) - (-(5.0 / 12.0) * np.sum(v_sum) ** 2 - (1.0 / 9.0) * np.sum(v_sum**2))) < 1e-15

u_perp = np.cross(v_sum, v_sum**3)
u_perp /= np.linalg.norm(u_perp)
assert abs(np.dot(u_perp, v_sum)) < 1e-15 and abs(np.dot(u_perp, v_sum**3)) < 1e-15

# Analytic gradients along eigenvalue slice Phi(v) = U0 diag(v) U0^dag:
grad_VPhi2 = 4.0 * v_sum**3
grad_VPhi3 = np.array([4.0 * v_sum[0] * v_sum[2] ** 2, 4.0 * v_sum[1] ** 3, 4.0 * v_sum[0] ** 2 * v_sum[2]])
grad_VPhiX1 = -(5.0 / 6.0) * np.sum(v_sum) * np.ones(3) - (2.0 / 9.0) * v_sum
# Cross-check against finite differences of full matrix potentials:
for fn_m, g_ana in [(V_Phi2_mat, grad_VPhi2), (V_Phi3_mat, grad_VPhi3), (V_PhiX1_at_X0_mat, grad_VPhiX1)]:
    for k in range(3):
        dv = np.zeros(3)
        dv[k] = 1e-6
        fd = (fn_m(make_Phi_eig(v_sum + dv)) - fn_m(make_Phi_eig(v_sum - dv))) / 2e-6
        assert abs(fd - g_ana[k]) < 1e-9

proj_V2 = float(np.dot(u_perp, grad_VPhi2))
proj_V3 = float(np.dot(u_perp, grad_VPhi3))
proj_VPX1 = float(np.dot(u_perp, grad_VPhiX1))
assert abs(proj_V2) < 1e-15 and abs(proj_V3) > 0.05 and abs(proj_VPX1) > 0.9
# Verify {v_sum, grad_VPhi2, grad_VPhi3} and {v_sum, grad_VPhi2, grad_VPhiX1} each have full rank 3:
assert abs(np.linalg.det(np.column_stack([v_sum, grad_VPhi2, grad_VPhi3]))) > 1e-3
assert abs(np.linalg.det(np.column_stack([v_sum, grad_VPhi2, grad_VPhiX1]))) > 1e-2

print("  [4a] Proof that counterterm-independent u_perp bound fails at Sumino's true vacuum (Phi_0, X_0):")
print(f"       x0 = {x0:.10f}, eigenvalues v(Phi_0)/v_0 = ({v_sum[0]:.6f}, {v_sum[1]:.6f}, {v_sum[2]:.6f})")
print(f"       Along Phi(v) = U0 diag(v) U0^dag: V_Phi3 = 2 v1^2 v3^2 + v2^4 (NOT sum v_i^4!)")
print(f"       u_perp . grad V_Phi2  = {proj_V2:+.3e}  (drops out)")
print(f"       u_perp . grad V_Phi3  = {proj_V3:+.6f}  (NONZERO -> counterterm does NOT drop out!)")
print(f"       u_perp . grad V_PhiX1 = {proj_VPX1:+.6f}  (NONZERO -> counterterm does NOT drop out!)")

# 4b. Exact Koide-circle spectrum minimization & sign-typo correction in 0812.2103 Secs. 4 & 6:
def Phi_of_x(x):
    return T_U3[0] + np.sqrt(1.0 - x**2) * T_U3[2] + x * T_U3[8]


def v_of_x(x):
    return np.array([np.sqrt(6.0) + np.sqrt(3.0) * x - 3.0 * np.sqrt(1.0 - x**2),
                     np.sqrt(6.0) - 2.0 * np.sqrt(3.0) * x,
                     np.sqrt(6.0) + np.sqrt(3.0) * x + 3.0 * np.sqrt(1.0 - x**2)]) / 6.0


vK_exp = np.sqrt(np.array([M_E, M_MU, M_TAU_KOIDE]) / (M_E + M_MU + M_TAU_KOIDE))
x_exp = brentq(lambda x: v_of_x(x)[2] - vK_exp[2], 0.2, 0.4)
dx = 1e-6
dV3_dx0 = (V_Phi3_mat(Phi_of_x(x0 + dx)) - V_Phi3_mat(Phi_of_x(x0 - dx))) / (2.0 * dx)
d2V3_dx0 = (V_Phi3_mat(Phi_of_x(x0 + dx)) - 2.0 * V_Phi3_mat(Phi_of_x(x0)) + V_Phi3_mat(Phi_of_x(x0 - dx))) / dx**2
dV2_dx0 = (V_Phi2_mat(Phi_of_x(x0 + dx)) - V_Phi2_mat(Phi_of_x(x0 - dx))) / (2.0 * dx)
assert abs(dV3_dx0) < 1e-11 and d2V3_dx0 > 1.0
dV3_dxe = (V_Phi3_mat(Phi_of_x(x_exp + dx)) - V_Phi3_mat(Phi_of_x(x_exp - dx))) / (2.0 * dx)
dV2_dxe = (V_Phi2_mat(Phi_of_x(x_exp + dx)) - V_Phi2_mat(Phi_of_x(x_exp - dx))) / (2.0 * dx)
eps2_over_eps3_req = -dV3_dxe / dV2_dxe
assert eps2_over_eps3_req > 0.006  # Strictly POSITIVE (+6.42e-3), correcting Sumino's printed -6e-3!

# 4c. Exact gauge-boson spectrum at non-real-diagonal Phi_0 & true-vacuum 1-loop gauge CW analysis:
M2_Phi0 = np.array([[np.trace(Phi0.conj().T @ (T_U3[a] @ T_U3[b] + T_U3[b] @ T_U3[a]) @ Phi0).real for b in range(9)] for a in range(9)])
eig_M2 = np.sort(np.linalg.eigvalsh(M2_Phi0))
eig_expected = np.sort([0.5 * (v_sum[i] ** 2 + v_sum[j] ** 2) for i in range(3) for j in range(3)])
assert np.max(np.abs(eig_M2 - eig_expected)) < 1e-14
# Verify exact algebraic identity Tr(M_F^4) / g_F^4 = (1/4) * [6 tr((Phi^dag Phi)^2) + 2 (tr(Phi^dag Phi))^2]:
assert abs(np.sum(eig_M2**2) - 0.25 * (6.0 * V_Phi2_mat(Phi0) + 2.0 * np.trace(Phi0.conj().T @ Phi0).real ** 2)) < 1e-14

alphaF_cw = 4.0 / a_eff_QED_inv
gF2_cw = 4.0 * np.pi * alphaF_cw


def V_CW_gauge_Phi(Phi, mu_over_gF):
    v = np.linalg.eigvalsh(Phi)
    pref = 3.0 * gF2_cw**2 / (64.0 * np.pi**2)
    tot = 0.0
    for i in range(3):
        for j in range(3):
            x = 0.5 * (v[i] ** 2 + v[j] ** 2)
            tot += x**2 * (np.log(x / mu_over_gF**2) - 5.0 / 6.0)
    return float(pref * tot)


# Verify 1-loop gauge RG invariance: mu d V_CW / d mu = -(9/4) alpha_F^2 V_Phi2 - (3/4) alpha_F^2 (tr Phi^dag Phi)^2:
dmu_eps = 1e-6
mu_dV_dmu = (V_CW_gauge_Phi(Phi0, 1.0 + dmu_eps) - V_CW_gauge_Phi(Phi0, 1.0 - dmu_eps)) / (2.0 * dmu_eps)
beta_rhs = -2.25 * alphaF_cw**2 * V_Phi2_mat(Phi0) - 0.75 * alphaF_cw**2 * np.trace(Phi0.conj().T @ Phi0).real ** 2
assert abs(mu_dV_dmu - beta_rhs) < 1e-11


# Exact reproduction of 0812.2103 Eqs. (4.22)-(4.26) & (6.13)-(6.14) via X_A and SVD of O_3^(l):
eps_lc = np.zeros((3, 3, 3))
for i in range(3):
    for j in range(3):
        for k in range(3):
            if (i, j, k) in [(0, 1, 2), (1, 2, 0), (2, 0, 1)]:
                eps_lc[i, j, k] = 1.0
            elif (i, j, k) in [(0, 2, 1), (2, 1, 0), (1, 0, 2)]:
                eps_lc[i, j, k] = -1.0
T_arr = np.array(T_U3)
C4 = np.einsum("aij,rjk,bkl,sli->arbs", T_arr, T_arr, T_arr, T_arr)


def make_X_pert(a2, a8):
    A = np.zeros((9, 9))
    A[0, 2] = a2
    A[2, 0] = -a2
    A[0, 8] = a8
    A[8, 0] = -a8
    R = expm(A)
    return R @ X0 @ R.T


def compute_XA(X):
    Xt = np.einsum("ab,aij,bkl->ikjl", X, T_arr, T_arr)
    XtA = 0.5 * (Xt - np.transpose(Xt, (1, 0, 2, 3)))
    return np.einsum("mik,njl,ikjl->mn", eps_lc, eps_lc, XtA)


assert np.max(np.abs(compute_XA(X0) - (-5.0 / 3.0) * np.eye(3))) < 1e-14


def V_X1_mat(X):
    return float(np.einsum("arbs,ab,rs->", C4, X, X.conj()).real)


def Phi_delta0(d0):
    return (1.0 + d0) * T_U3[0] + (1.0 - d0) * np.sqrt(1.0 - x0**2) * T_U3[2] + (1.0 - d0) * x0 * T_U3[8]


dd0 = 1e-6
dV3_dd0 = (V_Phi3_mat(Phi_delta0(dd0)) - V_Phi3_mat(Phi_delta0(-dd0))) / (2.0 * dd0)
dVPX1_dd0 = (V_PhiX1_at_X0_mat(Phi_delta0(dd0)) - V_PhiX1_at_X0_mat(Phi_delta0(-dd0))) / (2.0 * dd0)
dV2_dd0 = (V_Phi2_mat(Phi_delta0(dd0)) - V_Phi2_mat(Phi_delta0(-dd0))) / (2.0 * dd0)
assert abs(dV3_dd0 / (-dVPX1_dd0) - 0.066902) < 1e-5  # Sumino Eq. (4.26): 0.06690

# Verify Sumino Eq. (6.13) Delta(O_3^(l)) directly via 5D Hessian + Newton step + SVD for X-independent perturbations:
# Test with pure eps3 = 1e-6 at (eps_K1 = 1, eps_X1 = 1) and compare with Eq. (6.13):
def sumino_linear_Delta_O3(epsK1, epsX1, ebar_Phi):
    # Analytical formula 0812.2103 Eq. (6.13) for X-independent perturbation (eps_PhiX1 = 0):
    c_K1 = 1.0 / 8.0
    c_X1 = (33.0 - 15.0 * np.sqrt(2.0) * x0) / 65.0
    return (c_K1 / epsK1 + c_X1 / epsX1) * ebar_Phi


VX1_0 = V_X1_mat(X0)


def numeric_Delta_O3_from_4D(epsK1, epsX1, pert_fn, scale=1e-6):
    """Exact 4D linear-response minimization of V_Phi1 + epsK1 V_K1 + epsX1 V_X1 + scale * pert_fn(Phi)
    at (Phi0, X0) in the (dr, d0, a2, a8) sector, returning SVD Delta(O_3^(l)) / scale."""
    lam_s = 1.0
    s_x0 = np.sqrt(1.0 - x0**2)

    def make_P(z):
        dr, d0 = z[0], z[1]
        return (1.0 + dr + d0) * T_U3[0] + s_x0 * (1.0 + dr - d0) * T_U3[2] + x0 * (1.0 + dr - d0) * T_U3[8]

    def V_unpert(z):
        dr, d0, a2, a8 = z
        P = make_P(z)
        pvec = np.zeros(9)
        pvec[0], pvec[2], pvec[8] = 1.0 + dr + d0, s_x0 * (1.0 + dr - d0), x0 * (1.0 + dr - d0)
        X = make_X_pert(a2, a8)
        qK = pvec @ X.conj() @ pvec
        return lam_s * (np.trace(P.conj().T @ P).real - 1.0) ** 2 + epsK1 * abs(qK) ** 2 + epsX1 * (V_X1_mat(X) - VX1_0)

    h = 1e-5
    H = np.zeros((4, 4))
    for i in range(4):
        for j in range(i, 4):
            di = np.zeros(4); di[i] = h
            dj = np.zeros(4); dj[j] = h
            if i == j:
                H[i, i] = (V_unpert(di) - 2.0 * V_unpert(np.zeros(4)) + V_unpert(-di)) / h**2
            else:
                H[i, j] = H[j, i] = (V_unpert(di + dj) - V_unpert(di - dj) - V_unpert(-di + dj) + V_unpert(-di - dj)) / (4.0 * h**2)
    g = np.zeros(4)
    for i in range(2):  # pert_fn depends only on Phi (dr, d0), zero X derivative
        di = np.zeros(4); di[i] = h
        g[i] = (pert_fn(make_P(di)) - pert_fn(make_P(-di))) / (2.0 * h)
    dr, d0, a2, a8 = -scale * np.linalg.solve(H, g)
    P = make_P([dr, d0, a2, a8])
    XA = compute_XA(make_X_pert(a2, a8))
    ms = np.sort(np.linalg.svd(P @ XA.T @ P @ XA.T, compute_uv=False))
    return float(((2.0 / 3.0) * (np.sum(np.sqrt(ms)) ** 2) / np.sum(ms) - 1.0) / scale)


# Cross-check 4D linear-response SVD against Sumino Eq. (6.13) for V_Phi3 AND for V_CW:
ebar_test_V3 = -0.5 * dV3_dd0
Delta_num_V3 = numeric_Delta_O3_from_4D(1.0, 1.0, V_Phi3_mat, scale=1e-6)
Delta_ana_V3 = sumino_linear_Delta_O3(1.0, 1.0, ebar_test_V3)
assert abs(Delta_num_V3 - Delta_ana_V3) / abs(Delta_ana_V3) < 1e-5

print("  [4b] Exact Koide-circle spectrum minimization & 0812.2103 sign-typo correction:")
print(f"       x_exp = {x_exp:.8f} (x_exp - x0 = {x_exp - x0:+.6e}); d^2 V_Phi3/dx^2 = {d2V3_dx0:+.6f}, dV_Phi2/dx = {dV2_dx0:+.6f}")
print(f"       Required eps_Phi2/eps_Phi3 = {eps2_over_eps3_req:+.6e} (POSITIVE; corrects 0812.2103 printed -6e-3!)")
print(f"       0812.2103 Eq. (6.13) cross-check (per unit eps3, epsK1=epsX1=1): num={Delta_num_V3:+.8e} vs ana={Delta_ana_V3:+.8e}")

print("  [4c] True-vacuum 1-loop U(3)_F gauge CW fine-tuning obstruction against 0812.2103 Sec. 5 (mu = Lambda):")
print(f"       Exact 1-loop gauge beta function: mu d(eps_Phi2)/d(mu) = +(9/4) alpha_F^2 = +{2.25*alphaF_cw**2:.6e}")
for label, mu_r in [("mu = Lambda = 17 M_3", 17.0 * v_sum[2]), ("mu = 5 M_3", 5.0 * v_sum[2]), ("mu = M_3 (zero UV log)", v_sum[2])]:
    dVcw_dx = (V_CW_gauge_Phi(Phi_of_x(x0 + dx), mu_r) - V_CW_gauge_Phi(Phi_of_x(x0 - dx), mu_r)) / (2.0 * dx)
    dVcw_dd0 = (V_CW_gauge_Phi(Phi_delta0(dd0), mu_r) - V_CW_gauge_Phi(Phi_delta0(-dd0), mu_r)) / (2.0 * dd0)
    eps2_eff_x = dVcw_dx / dV2_dx0
    dx_shift_coef = -dVcw_dx / d2V3_dx0  # delta x = dx_shift_coef / eps_Phi3
    ebar_cw = -0.5 * dVcw_dd0
    c_K1_cw = (1.0 / 8.0) * ebar_cw
    c_X1_cw = ((33.0 - 15.0 * np.sqrt(2.0) * x0) / 65.0) * ebar_cw
    Delta_4D_cw = numeric_Delta_O3_from_4D(1.0, 1.0, lambda P, m=mu_r: V_CW_gauge_Phi(P, m), scale=1e-4)
    assert abs(Delta_4D_cw - (c_K1_cw + c_X1_cw)) / abs(c_K1_cw + c_X1_cw) < 1e-5
    print(f"       {label:24s}: eps_Phi2^eff(x0) = {eps2_eff_x:+.5e} (WRONG SIGN vs +6.42e-3), dx = {dx_shift_coef:+.4e}/eps_Phi3")
    print(f"         ebar_Phi^CW = {ebar_cw:+.5e} -> Delta_CW(O3^l) = {c_K1_cw:+.4e}/eps_K1 + {c_X1_cw:+.4e}/eps_X1 (SVD chk: {Delta_4D_cw:+.4e})")


# ==============================================================================
# MODULE 5: KOIDE-YAMASHITA SUSY INVERTED-HIERARCHY MODEL (1203.2028, 1805.09533)
# ==============================================================================
print("\n" + "=" * 78)
print("MODULE 5: KOIDE-YAMASHITA SUSY MODEL — 4 QUANTITATIVE OBSTRUCTIONS")
print("=" * 78)

a_em_eff = 1.0 / a_eff_QED_inv
aF_ky_ref = 3.0 * 1.75 * a_em_eff  # zeta = 7/4 in standard tr(T^a T^b) = 1/2 normalization
L12_ky = np.log(np.sqrt(M_MU / M_E))
L23_ky = np.log(np.sqrt(M_TAU / M_MU))

print(f"  [5a] Standard tr(T^a T^b)=1/2 coupling at zeta=7/4: alpha_F^std = 3*(7/4)*alpha_eff = {aF_ky_ref:.5f} (g_F = {np.sqrt(4*np.pi*aF_ky_ref):.4f})")
print("       Sequential SUSY EFT running from M_11 -> M_22 -> M_33 (itemized 1203.2028 Table 1 representations, Lambda = M_11):")
# Exact 1-loop SUSY beta coefficients b = -3 C_2(G) + sum S(R), each fundamental chiral multiplet gives +1/2:
#   Leptons (ell, e^c): 3 fundamentals -> S = +1.5
#   Quarks (Q, u^c, d^c): 12 fundamentals -> S = +6.0
#   Minimal light surviving Psi, Psibar: 4 doublets on [M22, M11] (+2.0), 2 singlets on [M33, M22] (+1.0)
#   Light Phi, Phibar (3, 3*) + (3*, 3): 6 fundamentals -> S = +3.0
for label, b_SU2, b_U23, b_U3 in [
    ("Leptons only (n_F=3, no light flavons)",          -4.5, +1.5, +1.5),
    ("Leptons + min surviving Psi/Psibar",              -2.5, +3.5, +2.5),
    ("Quarks+leptons (n_F=15, no light flavons)",       +1.5, +7.5, +7.5),
    ("Quarks+leptons + min Psi/Psibar (KY12 Sec. 4)",   +3.5, +9.5, +8.5),
    ("Quarks+leptons + min Psi/Psibar + Phi/Phibar",    +6.5, +12.5, +11.5),
]:
    assert abs((b_U23 - b_SU2) - 6.0) < 1e-14
    a12_eff = 0.75 * int_alpha_1L(aF_ky_ref, b_SU2, L12_ky) + 0.25 * int_alpha_1L(aF_ky_ref, b_U23, L12_ky)
    aS2_22 = run_alpha_down(aF_ky_ref, b_SU2, L12_ky)
    aU23_22 = run_alpha_down(aF_ky_ref, b_U23, L12_ky)
    aU3_22 = 1.0 / (0.5 / aS2_22 + 0.5 / aU23_22)
    a23_eff = int_alpha_1L(aU3_22, b_U3, L23_ky)
    dlnQ_const = (-W_E) * (-aF_ky_ref / (2.0 * np.pi) * np.log(M_MU / M_E)) + W_TAU * (-aF_ky_ref / (4.0 * np.pi) * np.log(M_TAU / M_MU))
    dlnQ_run = (-W_E) * (-a12_eff / (2.0 * np.pi) * np.log(M_MU / M_E)) + W_TAU * (-a23_eff / (4.0 * np.pi) * np.log(M_TAU / M_MU))
    shift_susy = dlnQ_run - dlnQ_const
    print(f"         {label:46s}: a_eff(12)/aF={a12_eff/aF_ky_ref:.4f}, a_eff(23)/aF={a23_eff/aF_ky_ref:.4f}, shift={shift_susy:+.4e} ({shift_susy/SIG_DLNQ:+.1f} sigma)")


# 5b. 2-Loop MSSM RGE (Martin-Vaughn 1994) from M_SUSY = 3 TeV to Lambda, cross-checked against AHS25 Table 5:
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


ahs_t5 = {10: (2.0095e-6, 4.2334e-4, 0.7223e-2), 30: (2.1128e-6, 4.4515e-4, 0.7889e-2), 50: (2.4248e-6, 5.1104e-4, 1.0089e-2)}
print("  [5b] 2-loop MSSM running (M_SUSY = 3 TeV -> Lambda) & universal tan(beta)_max(Lambda) (|dlnQ| <= 2 sigma):")
for tb_c, y_ref in ahs_t5.items():
    d_ours = mssm_dlnQ(2e16, tb_c)
    d_ahs = np.log(koide_Q(y_ref) / Q_3DR)
    assert abs(d_ours - d_ahs) / abs(d_ahs) < 0.02
    print(f"       AHS25 Table 5 cross-check at M_GUT (tanb={tb_c:2d}): ours={d_ours:+.4e} ({d_ours/SIG_DLNQ:+.1f} sig) vs AHS={d_ahs:+.4e} (agree to {100*abs(d_ours-d_ahs)/abs(d_ahs):.2f}%)")

for Lam in [1e5, 1e6, 1e8, 1e10, 1e12, 2e16]:
    tb_2s = brentq(lambda tb: mssm_dlnQ(Lam, tb) - 2.0 * SIG_DLNQ, 1.0, 55.0)
    d5, d10, d30 = mssm_dlnQ(Lam, 5.0), mssm_dlnQ(Lam, 10.0), mssm_dlnQ(Lam, 30.0)
    print(f"       Lambda={Lam:8.1e} GeV: tanb_max(2sig)={tb_2s:5.2f} | tanb=5: {d5:+.3e} ({d5/SIG_DLNQ:+.1f}sig), tanb=10: {d10:+.3e} ({d10/SIG_DLNQ:+.1f}sig), tanb=30: {d30:+.3e} ({d30/SIG_DLNQ:+.1f}sig)")

# 5c. Incompatibility of simultaneous Q(Lambda) = 2/3 and kappa(Lambda) = 1/486 (1805.09533):
rho_eff = 0.75 * a_em_eff / np.pi
F_13 = 0.5 * np.log(M_TAU**2 / M_E**2) + 0.5 * np.log(M_MU**2 / M_E**2) + np.log((1.0 + M_E / M_MU) / (1.0 + M_MU / M_TAU))
F_23 = 0.5 * np.log(M_TAU**2 / M_MU**2) + np.log((1.0 + M_E / M_MU) / (1.0 + M_E / M_TAU))


def m_ky_uv(zeta):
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

assert kappa_dev_zQ / KAPPA_DEV_REL > 2.9
assert abs(Q_dev_zK / SIG_DLNQ) > 80.0

print("  [5c] Q(Lambda) = 2/3 vs kappa(Lambda) = 1/486 Incompatibility (1805.09533):")
print(f"       zeta_*^(Q) [Q(Lambda)=2/3] = {zeta_star_Q:.5f}: m_e/m_tau shifts by {100*me_mtau_shift_at_zQ:+.3f}% -> kappa(Lambda) = {kappa_at_zQ:.8f} ({100*kappa_dev_zQ:+.4f}%, {kappa_dev_zQ/SIG_LNKAPPA:+.1f} sigma — {kappa_dev_zQ/KAPPA_DEV_REL:.2f}x WORSE than pole!)")
print(f"       zeta_*^(kap) [kappa=1/486] = {zeta_star_K:.5f}: Q(Lambda) = {Q_at_zK:.8f} ({Q_dev_zK:+.4e} = {Q_dev_zK/SIG_DLNQ:+.1f} sigma away from 2/3!)")

# 5d. Belle II 2024 (arXiv:2405.14625) light-lepton universality constraint on KY v_Psi:
z2_ky = np.sqrt(M_MU / np.sum(M_POLE))
v_W = 246.22
Rtau_belle2, s_Rtau_belle2 = 0.9974, 0.0019
mu_obs = Rtau_belle2 - 1.0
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
