#!/usr/bin/env python3
"""
verify.py — Self-contained numerical verification for PC-002294 (PC-2294):
Upper end of the spin-period distribution of classical X-ray magnetars.

Dependencies: Python 3 stdlib, numpy, scipy ONLY. No network calls.
Runtime: ~2-3 minutes (run with OPENBLAS_NUM_THREADS=1). Exits 0 if all physical,
mathematical, and statistical assertions pass.

Reproduces every numerical result reported in SOLUTION.md, README.md, and CHANGES.md:
  Part 0: Exact force-free spin-down + alignment closed-form implicit solver vs solve_ivp,
          BSk24 vs canonical EOS conventions, 1D Lyutikov+06 6-reflection RCS + Wilms+00 ISM,
          and model-independent crossing times for the 5 brightest high-P*Pdot magnetars.
  Part 1: Empirical 2026 Fermi-GBM burst fluence floor (2609.02809), distance-B segregation,
          unbounded-Pareto rejection, and Tobit MLE outburst-level E_max,out(B_p) scaling.
  Part 2: Test of standard 2D dipolar nuclear-pasta braking (Vigano+21 / Ronchi+26):
          primary refitted braking-law tests (M1 & M2 refits, birth parameters inside Ronchi+26
          95% credible intervals) contrasted with fixed Ronchi+26 point-estimate benchmarks
          (M1_pub, M2_pub, M1_allpop); UNIFORM P > 12 s binomial / Poisson-binomial tail tests
          applied identically to magnetars (0/6 burst-free pers-X, 0/9 flux-selected, 0/4 ultra-bright)
          AND XDINSs (1/8, counting eRASSU J131716.9-402647 at 12.76 s), reporting both the exact
          combined-count Poisson-binomial P(K_mag + K_XD <= 1) and the separate-channel product
          P(K_mag = 0, K_XD <= 1), with explicit one-sided and two-sided Gaussian sigma.
  Part 3: Joint unbinned 2D (P, Pdot, channel) inhomogeneous Poisson point-process MLE &
          nested model comparison (M0, M1, M2, M4, M3b_DGP [Colpi+00 / Dall'Osso+12 single-
          exponent dB/dt = -A B^(1+alpha)], M3b [decoupled 2-exponent power law], M3a [B0-dep
          multipolar pasta knee]), strictly burst-free 14-source conditional 2D shape likelihoods,
          exact delta profile in M3a, and Colpi+00 / Dall'Osso+12 alpha=delta profile + delta=0 tests.
  Part 4: Exact 16-corner 4-factor counterfactual Shapley decomposition (braking ceiling,
          outburst-rate fading, GBM/BAT survey selection, quiescent thermal cooling) for M3a,
          M3b_DGP, and M3b; kinematic P_inf(B0) scaling, alignment sub-check, and Perera+26 yield.
  Part 5: Posterior predictive KS tests & 10,000-trial P_max distributions (M1, M2, M4, M3b_DGP,
          M3b, M3a), evaluating P_max(24 mag) at <=12 s and P_max(8 XDINS) at observed <=12.76 s (and <=12 s).
  Part 6: Systematics & robustness sweep (10 variants: alternate Pdot epochs, F_GBM & sub-threshold
          floors, coverage f_cov, burst slope eta_B, canonical EOS, extended +LMC/SMC/+RPP catalog,
          and excluding the 3 burst-triggered SGRs from P1).
"""
import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import time
import numpy as np
from scipy import integrate, interpolate, optimize, special, stats

T_GLOBAL_START = time.time()

# ============================================================================
# CONSTANTS & EOS CONVENTIONS
# ============================================================================
C_LIGHT  = 2.99792458e10      # cm/s
YR_S     = 3.15576e7          # s/yr
KPC_CM   = 3.08567758e21      # cm/kpc
SIGMA_SB = 5.670374419e-5     # erg cm^-2 s^-1 K^-4
K_B_KEV  = 8.617333262e-8     # keV/K
G_NEWTON = 6.67430e-8         # cgs

# BSk24 (1.4 M_sun) from Ronchi+26 (2609.00962 Sec 3.2-3.3)
R_BSK24       = 12.59e5
M_NS          = 1.4 * 1.98847e33
I_BSK24       = 1.78e45
Z_GR_BSK24    = 1.0 / np.sqrt(1.0 - 2.0 * G_NEWTON * M_NS / (C_LIGHT**2 * R_BSK24))
R_INF_BSK24   = R_BSK24 * Z_GR_BSK24
BETA_FF_BSK24 = (np.pi**2 * R_BSK24**6) / (C_LIGHT**3 * I_BSK24)      # 8.1954e-40 s G^-2

# Canonical force-free (R=10 km, I=1e45, polar B_p) & catalog vacuum-dipole conversion
BETA_FF_CANON = (np.pi**2 * (10.0e5)**6) / (C_LIGHT**3 * 1.0e45)      # 3.6630e-40 s G^-2
BETA_CANON_BP = 1.0 / (6.4e19)**2                                      # 2.4414e-40 s G^-2

# Radio-pulsar-anchored parameters from Ronchi+26 (2609.00962 Table 2 col 2)
BR_CENTURY = 3.2
T_MIN      = 20.0
T_MAX      = 2.5e6
N_MW_TOT   = BR_CENTURY * (T_MAX / 100.0)
MU_P0_FIX  = -0.26
SIG_P0_FIX =  0.70
MU_B1_FIX  = 12.72
SIG_B1_FIX =  0.45
A_LATE_FIX = -0.85
W_PRIOR_MU, W_PRIOR_SIG = 0.74, 0.12
S_PRIOR_MU, S_PRIOR_SIG = 0.49, 0.17

# Ronchi+26 Table 2 col 2 (Radio + young mag, XDINSs) 95% credible intervals
RONCHI_CI95_COL2 = {
    "mu_B2":  (14.11 - 0.51, 14.11 + 0.53),  # [13.60, 14.64]
    "sig_B2": (0.49 - 0.32,  0.49 + 0.35),   # [0.17, 0.84]
    "w_B":    (0.74 - 0.25,  0.74 + 0.21),   # [0.49, 0.95]
}

# KDE bandwidth in (log10 P, log10 Pdot) reflecting magnetar timing-noise scatter
BW_X = 0.12
BW_Y = 0.25

# Uniform long-period threshold for BOTH magnetars and XDINSs
P_CUT_UNIFORM = 12.0

# ============================================================================
# PUBLISHED 2026 OBSERVATIONAL CATALOGS
# ============================================================================
# 24 Galactic classical isolated magnetars with timing (Rea+25 2503.04442, McGill 1309.4167, 2609.00962 Tab 1)
# (name, P_s, Pdot_cgs, Pdot_is_ul, d_kpc, Sx_abs_cgs, is_pers_bright, Pdot_alt_cgs, is_burst_trig)
GAL_MAGNETARS = [
    ("Swift J1818-1607",  1.363, 9.00e-11, False,  4.8, 2.51e-14, False, 5.00e-11, True),
    ("1E 1547-5408",      2.072, 4.77e-11, False,  4.5, 3.20e-13, False, 4.77e-11, True),
    ("Swift J1834-0846",  2.482, 8.06e-12, False,  4.2, 1.00e-14, False, 7.96e-12, True),
    ("SGR 1627-41",       2.595, 1.90e-11, False, 11.0, 4.20e-14, False, 1.90e-11, True),
    ("SGR 1935+2154",     3.245, 1.43e-11, False,  9.0, 8.60e-13, False, 1.43e-11, True),
    ("SGR 1745-2900",     3.764, 3.06e-11, False,  8.3, 2.00e-14, False, 1.385e-11,True),
    ("CXOU J1714-3810",   3.825, 6.40e-11, False, 13.2, 1.69e-12, True,  6.40e-11, False),
    ("Swift J1555-5402",  3.860, 3.05e-11, False, 10.0, 1.00e-14, False, 3.05e-11, True),
    ("PSR J1622-4950",    4.326, 1.70e-11, False,  9.0, 9.00e-15, False, 1.70e-11, False),
    ("SGR 1900+14",       5.200, 9.20e-11, False, 12.5, 3.92e-12, True,  9.20e-11, True),
    ("XTE J1810-197",     5.540, 2.83e-12, False,  3.5, 5.30e-13, False, 7.77e-12, False),
    ("SGR 0501+4516",     5.762, 5.94e-12, False,  2.0, 2.50e-12, True,  5.94e-12, True),
    ("1E 1048.1-5937",    6.458, 2.18e-11, False,  9.0, 5.56e-12, True,  2.25e-11, False),
    ("1E 2259+586",       6.979, 4.84e-13, False,  3.2, 3.55e-11, True,  4.84e-13, False),
    ("SGR 1806-20",       7.548, 4.95e-10, False,  8.7, 5.49e-12, True,  7.50e-11, True),
    ("SGR 1833-0832",     7.565, 3.50e-12, False, 10.0, 6.00e-14, False, 3.50e-12, True),
    ("Swift J1822-1606",  8.438, 1.30e-13, False,  1.6, 2.30e-13, False, 2.10e-14, True),
    ("4U 0142+61",        8.689, 2.02e-12, False,  3.6, 1.13e-10, True,  2.00e-12, False),
    ("SGR 0418+5729",     9.078, 4.00e-15, False,  2.0, 1.00e-14, False, 4.00e-15, True),
    ("SGR J1830-0645",   10.416, 7.00e-12, False,  4.0, 1.00e-14, False, 7.00e-12, True),
    ("CXOU J1647-4552",  10.611, 9.70e-13, False,  3.9, 8.00e-13, False, 4.00e-13, True),
    ("1RXS J1708-4009",  11.005, 1.95e-11, False,  3.8, 3.75e-11, True,  1.95e-11, False),
    ("3XMM J1852+0033",  11.559, 1.40e-13, True,   7.1, 4.46e-13, False, 7.00e-14, False),
    ("1E 1841-045",      11.789, 4.09e-11, False,  8.5, 2.33e-11, True,  4.09e-11, False),
]

# 8 Confirmed XDINSs (7 classical from 2609.00962 Tab 1 + eRASSU J131716.9-402647, Kurpas+26 2606.11291)
XDINS_CATALOG = [
    ("RX J1605.3+3249",   3.390, np.nan,   0.350, 7.94e-12),
    ("RX J0420.0-5022",   3.450, 2.76e-14, 0.345, 5.01e-13),
    ("RX J1856.5-3754",   7.055, 3.00e-14, 0.123, 2.00e-11),
    ("RX J0720.4-3125",   8.391, 6.98e-14, 0.280, 1.00e-11),
    ("RX J2143.0+0654",   9.428, 4.10e-14, 0.430, 2.51e-12),
    ("RX J1308.6+2127",  10.310, 1.10e-13, 0.380, 3.16e-12),
    ("RX J0806.4-4123",  11.370, 5.50e-14, 0.250, 2.51e-12),
    ("eRASSU J1317-4026",12.757, 8.80e-14, 0.500, 1.00e-12),
]

# 17-yr Fermi-GBM Magnetar Burst Catalog (Godwin+26, 2609.02809 Table 5 & Appendix A Table 7)
# (name, N_bursts, Emin_1e38, Emax_1e38, Eavg_1e38, d_kpc, exp_s_day, P_s, Pdot_cgs, n_episodes)
GBM_CATALOG = [
    ("SGR 1935+2154",    567, 2.26, 3922.26, 79.95,  9.0, 47942,  3.245, 1.43e-11, 9),
    ("1E 1547-5408",     459, 0.57,  691.52, 19.25,  5.0, 54053,  2.072, 4.77e-11, 2),
    ("SGR 1806-20",       57, 4.56,  210.16, 26.38,  8.7, 46849,  7.548, 4.95e-10, 3),
    ("1E 1841-045",       56, 4.99,  199.49, 23.75,  8.5, 46478, 11.789, 4.09e-11, 2),
    ("SGR 0501+4516",     27, 0.34,   71.60,  5.85,  2.0, 54786,  5.762, 5.94e-12, 1),
    ("Swift J1555-5402",  22, 6.11,   26.77, 10.53, 10.0, 53986,  3.860, 3.05e-11, 1),
    ("PSR J1846-0258",    17, 2.38,    9.02,  3.92,  6.0, 46495,  0.327, 7.11e-12, 1),
    ("SGR J1830-0645",    13, 1.02,    2.27,  1.63,  4.0, 46475, 10.416, 7.00e-12, 1),
    ("CXOU J1647-4552",   12, 1.11,   13.05,  3.28,  3.9, 51671, 10.611, 9.70e-13, 2),
    ("4U 0142+61",        10, 0.78,    3.94,  2.17,  3.6, 60605,  8.689, 2.02e-12, 2),
    ("Swift J1822-1606",   4, 0.20,    0.27,  0.23,  1.6, 46647,  8.438, 1.30e-13, 1),
    ("SGR 0418+5729",      2, 0.63,    0.94,  0.79,  2.0, 59331,  9.078, 4.00e-15, 1),
    ("1E 1048.1-5937",     2, 5.40,    7.18,  6.29,  9.0, 55480,  6.458, 2.18e-11, 1),
    ("1RXS J1708-4009",    2, 1.20,    1.66,  1.43,  3.8, 49437, 11.005, 1.95e-11, 1),
    ("1E 2259+586",        2, 0.96,    1.00,  0.98,  3.2, 59740,  6.979, 4.84e-13, 1),
    ("SGR 1745-2900",      1,16.12,   16.12, 16.12,  8.3, 47526,  3.764, 3.06e-11, 1),
    ("Swift J1818-1607",   1, 3.29,    3.29,  3.29,  4.8, 46642,  1.363, 9.00e-11, 1),
]

# 5 magnetars with confirmed X-ray outbursts in 2008-2025 but 0 GBM triggers
NONDET_OUTBURSTS = [
    ("3XMM J1852+0033", 0.50e14, 7.1),
    ("PSR J1119-6127",  0.82e14, 8.4),
    ("XTE J1810-197",   2.60e14, 3.5),
    ("Swift J1834-0846",2.90e14, 4.2),
    ("SGR 1833-0832",   3.30e14, 10.0),
]

# ============================================================================
# 2D VIGANO+21 / RONCHI+26 FIG 1 MAGNETO-THERMAL TABLES (BSk24, Q_imp=100)
# ============================================================================
LOGT_GRID = np.array([1.0, 2.0, 2.5, 3.0, 3.5, 4.0, 4.5, 5.0, 5.3, 5.5, 5.7, 6.0, 6.2])
LOGB0_LTH = np.array([12.0, 13.0, 14.0, 15.0, np.log10(5e15)])
LTH_TABLE = np.array([
    [34.50, 34.27, 33.79, 32.99, 32.78, 32.60, 32.38, 31.92, 30.87, 29.92, 28.17, 25.17, 23.17],
    [34.67, 34.34, 33.97, 33.10, 32.90, 32.77, 32.50, 31.77, 30.89, 29.66, 27.73, 24.73, 22.73],
    [34.75, 34.45, 34.20, 33.81, 33.53, 33.22, 33.20, 33.11, 32.90, 32.66, 32.36, 31.56, 29.43],
    [35.43, 35.28, 35.15, 34.84, 34.49, 34.10, 33.90, 33.72, 33.57, 33.43, 33.22, 32.29, 30.28],
    [36.14, 35.82, 35.64, 35.41, 35.17, 34.88, 34.68, 34.33, 34.00, 33.85, 33.46, 32.54, 30.63],
])

LOGT_FAIL  = np.array([1.0, 2.0, 2.5, 3.0, 3.5, 4.0, 4.5, 5.0, 5.3, 5.5, 5.7, 6.0])
LOGB0_FAIL = np.array([14.0, 15.0, np.log10(5e15)])
RFAIL_TABLE = np.array([
    [ 0.11, -1.11, -1.63, -2.16, -2.78, -3.40, -3.31, -3.73, -3.83, -3.43, -4.37, -5.50],
    [ 1.04,  0.86,  0.36, -0.23,  0.05, -0.18, -1.38, -1.73, -1.88, -2.01, -2.77, -4.50],
    [ 1.72,  1.95,  1.56,  1.81,  1.46,  0.65, -0.26, -0.41, -0.79, -1.17, -2.20, -3.80],
])

_interp_Lth   = interpolate.RegularGridInterpolator((LOGB0_LTH, LOGT_GRID), LTH_TABLE, bounds_error=False, fill_value=None)
_interp_Rfail = interpolate.RegularGridInterpolator((LOGB0_FAIL, LOGT_FAIL), RFAIL_TABLE, bounds_error=False, fill_value=None)

def get_log10_Lth(logB0, logt):
    lb = np.clip(logB0, 11.5, 16.0)
    lt_cl = np.clip(logt, 1.0, 6.2)
    return _interp_Lth(np.column_stack([lb, lt_cl])) - 10.0 * np.maximum(0.0, logt - 6.2)

def get_Rfail(logB0, logt):
    lb = np.clip(logB0, 13.0, 16.0)
    lt_cl = np.clip(logt, 1.0, 6.0)
    val = _interp_Rfail(np.column_stack([lb, lt_cl])) - 8.0 * np.maximum(0.0, logt - 6.0)
    return np.where(logB0 < 13.2, 0.0, 10.0**val)

# ============================================================================
# MAGNETIC FIELD DECAY LAWS & EXACT FORCE-FREE SPIN-DOWN + ALIGNMENT SOLVER
# ============================================================================
def B_graber(B0, t_yr, a_late=A_LATE_FIX, tau2_scale=1.0):
    tau1 = 1e14 * B0**(-0.8)
    tau2 = tau2_scale * 6e8 * B0**(-0.2)
    tau_l = 2e6
    a1, a2 = -0.13, -3.0
    b1 = B0 * (1.0 + t_yr/tau1)**a1 * (1.0 + t_yr/tau2)**(a2 - a1) * (1.0 + t_yr/tau_l)**(a_late - a2)
    b2 = B0 * (1.0 + t_yr/tau1)**a1 * (1.0 + t_yr/tau_l)**(a_late - a1)
    b3 = B0 * (1.0 + t_yr/tau_l)**a_late
    return np.maximum(np.where(tau1 < tau2, np.where(tau2 < tau_l, b1, np.where(tau1 < tau_l, b2, b3)), b3), 1e8)

def B_m3a_factory(log_kap, delta):
    kap = 10.0**log_kap
    tau2_ref14 = 6e8 * (1e14)**(-0.2)
    def B_func(b, t):
        tau1 = 1e14 * b**(-0.8)
        tau2 = kap * tau2_ref14 * (b / 1e14)**(-delta)
        tau_l = 2e6
        b1 = b*(1.0+t/tau1)**(-0.13)*(1.0+t/tau2)**(-2.87)*(1.0+t/tau_l)**(A_LATE_FIX+3.0)
        b2 = b*(1.0+t/tau1)**(-0.13)*(1.0+t/tau_l)**(A_LATE_FIX+0.13)
        b3 = b*(1.0+t/tau_l)**A_LATE_FIX
        return np.maximum(np.where(tau1 < tau2, np.where(tau2 < tau_l, b1, np.where(tau1 < tau_l, b2, b3)), b3), 1e8)
    return B_func

def B_powerlaw(B0, t_yr, tau_B_yr, alpha):
    if abs(alpha) < 1e-4:
        return np.maximum(B0 * np.exp(-t_yr / tau_B_yr), 1e10)
    arg = 1.0 + alpha * t_yr / tau_B_yr
    if alpha > 0:
        return np.maximum(B0 * arg**(-1.0 / alpha), 1e10)
    safe = np.maximum(arg, 1e-12)
    return np.maximum(np.where(arg > 1e-12, B0 * safe**(-1.0 / alpha), 1e10), 1e10)

_X24, _W24 = np.polynomial.legendre.leggauss(32)
_S24  = 0.5 * (_X24 + 1.0)
_TF24 = _S24**4
_DF24 = 4.0 * (_S24**3) * 0.5 * _W24

def evolve_spin_exact(B0, P0, chi0, t_yr, B_func, beta_ff=BETA_FF_BSK24, wind_func=None):
    """Exact closed-form implicit solver for coupled force-free spin-down + alignment ODE (2609.00962 Eq. 4)."""
    t_nodes = t_yr[:, None] * _TF24[None, :]
    B_nodes = B_func(B0[:, None], t_nodes)
    if wind_func is not None:
        W_nodes = wind_func(B0[:, None], t_nodes)
        W_now   = wind_func(B0, t_yr)
    else:
        W_nodes = 1.0
        W_now   = 1.0
    int_WB2 = t_yr * YR_S * np.sum(W_nodes * (B_nodes**2) * _DF24[None, :], axis=1)
    u = beta_ff * int_WB2

    s0 = np.clip(np.sin(chi0), 1e-6, 1.0 - 1e-12)
    c0 = np.sqrt(1.0 - s0**2)
    C0_sq = (P0 * s0 / np.maximum(c0**2, 1e-14))**2
    rhs = 0.5 / s0**2 + np.log(s0) + u / np.maximum(C0_sq, 1e-30)

    s = np.minimum(s0, 1.0 / np.sqrt(2.0 * np.maximum(rhs, 0.5)))
    for _ in range(10):
        f  = 0.5 / s**2 + np.log(s) - rhs
        df = -1.0 / s**3 + 1.0 / s
        s  = np.clip(s - f / np.minimum(df, -1e-30), 1e-12, s0)

    c = np.sqrt(np.maximum(0.0, 1.0 - s**2))
    P_from_chi = P0 * (s0 / s) * (c**2 / np.maximum(c0**2, 1e-14))
    P = np.where(s0 < 1e-5, np.sqrt(P0**2 + 2.0 * u),
        np.where(c0 < 1e-5, np.sqrt(P0**2 + 4.0 * u), P_from_chi))
    B_now = B_func(B0, t_yr)
    Pdot = beta_ff * W_now * (B_now**2) / P * (1.0 + s**2)
    return P, Pdot, np.arcsin(s), B_now

# ============================================================================
# EXACT 1D LYUTIKOV+06 6-REFLECTION RCS + WILMS+00 ISM TABLE (2609.00962 App A)
# ============================================================================
def _sigma_wilms_cm2(E_keV):
    e_pts = np.array([0.05, 0.10, 0.20, 0.283, 0.285, 0.40, 0.531, 0.533, 0.70, 0.869, 0.871,
                      1.0, 1.5, 1.838, 1.840, 2.5, 4.0, 7.11, 7.12, 10.0, 30.0])
    s_pts = np.array([2.5e-19, 4.5e-20, 7.5e-21, 2.6e-21, 3.4e-21, 1.1e-21, 4.5e-22, 9.8e-22, 4.8e-22, 2.6e-22, 3.0e-22,
                      1.95e-22, 6.2e-23, 3.5e-23, 3.8e-23, 1.5e-23, 4.0e-24, 7.5e-25, 8.2e-25, 2.9e-25, 1.2e-26])
    return np.exp(np.interp(np.log(E_keV), np.log(e_pts), np.log(s_pts)))

def build_rcs_ism_interpolator():
    loge  = np.linspace(np.log(0.01), np.log(30.0), 320)
    egrid = np.exp(loge)
    dloge = loge[1] - loge[0]
    bmask = (egrid >= 0.1) & (egrid <= 10.0)
    sig   = _sigma_wilms_cm2(egrid)
    ratio = egrid[:, None] / egrid[None, :]
    eta   = ratio - 1.0
    xi    = 1.0 - ratio

    kt_grid   = np.geomspace(0.02, 1.2, 30)
    nh_grid   = np.geomspace(1e19, 3e23, 30)
    tau0_grid = np.array([0.001, 0.1, 0.3, 1.0, 3.0, 8.0, 15.0])
    tab = np.zeros((len(tau0_grid), len(kt_grid), len(nh_grid)))

    for it, tau0 in enumerate(tau0_grid):
        if tau0 <= 0.01:
            K_rcs = np.eye(len(egrid))
        else:
            bT = 0.3
            ef = np.exp(-0.5 * tau0)
            mp = (eta > 1e-9) & (eta < 4.0*bT - 1e-9)
            ap = np.where(mp, (tau0/(4.0*bT))*np.sqrt(np.maximum(0.0, eta*(4.0*bT - eta))), 0.0)
            Pp = ef*np.eye(len(egrid)) + np.where(
                mp, ef*(tau0/(8.0*bT))*np.sqrt(np.maximum(0.0, (4.0*bT - eta)/np.maximum(eta, 1e-12)))*special.i1(ap)*ratio*dloge, 0.0)
            mm = (xi > -2.0*bT + 1e-9) & (xi < 2.0*bT - 1e-9)
            am = np.where(mm, (tau0/(4.0*bT))*np.sqrt(np.maximum(0.0, (2.0*bT - xi)*(xi + 2.0*bT))), 0.0)
            Pm = np.where(mm, ef*(tau0/(8.0*bT))*special.i0(am)*ratio*dloge, 0.0)
            cs = np.sum(Pp + Pm, axis=0)
            sc = np.where(cs > 0, 1.0 / cs, 1.0)
            Pp *= sc[None, :]; Pm *= sc[None, :]
            M_acc = np.eye(len(egrid)); P_pow = np.eye(len(egrid))
            for _ in range(6):
                P_pow = Pm @ P_pow
                M_acc = M_acc + P_pow
            K_rcs = Pp @ M_acc

        att = np.exp(-nh_grid[:, None] * sig[None, bmask])
        for ik, kT in enumerate(kt_grid):
            x = egrid / kT
            N_bb = np.where(x < 200, egrid**3 / np.expm1(np.minimum(x, 200)), 0.0)
            E_in = np.sum(egrid * N_bb * dloge)
            N_rcs = K_rcs @ N_bb
            I_dlnE = egrid * N_rcs * dloge / max(E_in, 1e-30)
            tab[it, ik, :] = att @ I_dlnE[bmask]

    return interpolate.RegularGridInterpolator(
        (np.log10(tau0_grid), np.log10(kt_grid), np.log10(nh_grid)),
        np.log10(np.maximum(tab, 1e-30)),
        bounds_error=False, fill_value=None
    )

INTERP_FABS = build_rcs_ism_interpolator()

def compute_Sx_abs(L_th, B_now, d_kpc, NH_cm2):
    T_inf = (L_th / (4.0 * np.pi * R_INF_BSK24**2 * SIGMA_SB))**0.25
    kT    = np.clip(T_inf * K_B_KEV, 0.02, 1.2)
    tau0  = np.where(B_now > 1e13, np.clip(B_now / 1e14, 0.1, 15.0), 0.001)
    nh_cl = np.clip(NH_cm2, 1e19, 3e23)
    log_fabs = INTERP_FABS(np.column_stack([np.log10(tau0), np.log10(kT), np.log10(nh_cl)]))
    return (L_th / (4.0 * np.pi * (d_kpc * KPC_CM)**2)) * (10.0**log_fabs)

def sample_galactic_disk(N, ages_yr, rng):
    R_sun = 8.3
    R_gal = rng.gamma(shape=2.0, scale=3.2, size=N)
    phi   = rng.uniform(0, 2*np.pi, size=N)
    x = R_gal * np.cos(phi)
    y = R_gal * np.sin(phi)
    z0 = rng.laplace(0.0, 0.18, size=N)

    v_kms = np.exp(rng.normal(5.6, 0.68, size=N))
    cos_th = rng.uniform(-1, 1, size=N)
    sin_th = np.sqrt(1 - cos_th**2)
    ph_v   = rng.uniform(0, 2*np.pi, size=N)
    omega_z = 2*np.pi / 7.0e7
    v_kpc_yr = v_kms * 1.0227e-9
    t_xy = np.minimum(ages_yr, 3e7)
    x = x + v_kpc_yr * sin_th * np.cos(ph_v) * t_xy
    y = y + v_kpc_yr * sin_th * np.sin(ph_v) * t_xy
    z = z0 * np.cos(omega_z * ages_yr) + (v_kpc_yr * cos_th / omega_z) * np.sin(omega_z * ages_yr)
    d_kpc = np.maximum(np.sqrt(x**2 + (y - R_sun)**2 + (z - 0.02)**2), 0.05)

    u_los = np.linspace(0.05, 0.95, 10)[None, :]
    xl = x[:, None] * u_los
    yl = R_sun + (y[:, None] - R_sun) * u_los
    zl = 0.02 + (z[:, None] - 0.02) * u_los
    Rl = np.sqrt(xl**2 + yl**2)
    n_H = (1.6 * np.exp(-Rl / 8.0) * np.exp(-np.abs(zl) / 0.30)
         + 3.5 * np.exp(-0.5 * ((Rl - 4.5) / 2.2)**2) * np.exp(-np.abs(zl) / 0.14)
         + 0.15 * np.exp(-np.abs(zl) / 0.60))
    dl_sun = d_kpc[:, None] * u_los
    n_H = np.where(dl_sun < 0.15, n_H * 0.18, n_H)
    NH_cm2 = np.mean(n_H, axis=1) * d_kpc * KPC_CM
    return d_kpc, NH_cm2, z

# ============================================================================
# PART 0: UNIT VERIFICATION OF EXACT SPIN-DOWN + ALIGNMENT SOLVER & EOS RATIOS
# ============================================================================
print("========================================================================")
print("PART 0: EXACT FORCE-FREE SPIN-DOWN + ALIGNMENT ODE & EOS VERIFICATION")
print("========================================================================")
B0_chk = np.array([1e14, 1e15, 5e15])
P0_chk = np.array([0.3, 0.5, 0.2])
c0_chk = np.array([0.3, 1.0, 1.45])
t_chk  = np.array([1e5, 3e5, 5e5])
P_ex, Pd_ex, ch_ex, _ = evolve_spin_exact(B0_chk, P0_chk, c0_chk, t_chk, lambda b, t: B_graber(b, t))
max_err_P, max_err_c = 0.0, 0.0
for i in range(3):
    def rhs(t_y, y):
        P, ch = y
        B = float(B_graber(np.array([B0_chk[i]]), np.array([t_y]))[0])
        fac = BETA_FF_BSK24 * B**2 * YR_S
        return [fac / P * (1.0 + np.sin(ch)**2), -fac / P**2 * np.sin(ch)*np.cos(ch)]
    sol = integrate.solve_ivp(rhs, [0, t_chk[i]], [P0_chk[i], c0_chk[i]], rtol=1e-11, atol=1e-13)
    ep = abs(P_ex[i] - sol.y[0, -1]) / sol.y[0, -1]
    ec = abs(ch_ex[i] - sol.y[1, -1]) / sol.y[1, -1]
    max_err_P = max(max_err_P, ep); max_err_c = max(max_err_c, ec)
    inv0 = P0_chk[i] * np.sin(c0_chk[i]) / (np.cos(c0_chk[i])**2)
    inv1 = P_ex[i] * np.sin(ch_ex[i]) / (np.cos(ch_ex[i])**2)
    assert abs(inv1 - inv0) / inv0 < 1e-12
print(f"  BSk24 beta_ff = {BETA_FF_BSK24:.4e} s/G^2 (vs canonical vacuum dipole 2.4414e-40: ratio={BETA_FF_BSK24/BETA_CANON_BP:.3f})")
print(f"  Canonical FF beta_ff = {BETA_FF_CANON:.4e} s/G^2 (BSk24/Canon FF ratio={BETA_FF_BSK24/BETA_FF_CANON:.3f})")
print(f"  Exact closed-form solver vs solve_ivp: max rel err P = {max_err_P:.2e}, chi = {max_err_c:.2e}")
assert max_err_P < 1e-8 and max_err_c < 1e-8

print("\n  Model-independent P -> 12 s and P -> 20 s crossing times at current P*Pdot:")
for nm, P, Pd, disc in [
    ("1E 1841-045",    11.789, 4.092e-11, "pers-X"),
    ("SGR 1900+14",     5.200, 9.20e-11,  "burst-trig"),
    ("SGR 1806-20(lo)", 7.548, 7.50e-11,  "burst-trig"),
    ("SGR 1806-20(hi)", 7.548, 4.95e-10,  "burst-trig"),
    ("1RXS J1708-4009",11.005, 1.946e-11, "pers-X"),
    ("CXOU J1714-3810", 3.825, 6.40e-11,  "pers-X"),
]:
    ppd = P * Pd
    t12 = (12.0**2 - P**2) / (2.0 * ppd * YR_S) / 1e3
    t20 = (20.0**2 - P**2) / (2.0 * ppd * YR_S) / 1e3
    print(f"    {nm:16s} [{disc:10s}]: P*Pdot={ppd:.2e} s -> t(12s)={t12:5.2f} kyr, t(20s)={t20:5.2f} kyr")

# ============================================================================
# PART 1: EMPIRICAL 2026 FERMI-GBM CALIBRATION (2609.02809) & DISTANCE-B TEST
# ============================================================================
print("\n========================================================================")
print("PART 1: EMPIRICAL 17-YR FERMI-GBM FLUENCE FLOOR, DISTANCE-B & TOBIT MLE")
print("========================================================================")
N_gbm    = np.array([r[1] for r in GBM_CATALOG], dtype=float)
Emin_gbm = np.array([r[2] for r in GBM_CATALOG]) * 1e38
Emax_gbm = np.array([r[3] for r in GBM_CATALOG]) * 1e38
d_gbm    = np.array([r[5] for r in GBM_CATALOG])
duty_gbm = np.array([r[6] for r in GBM_CATALOG]) / 86400.0
Bp_gbm   = np.array([6.4e19 * np.sqrt(r[7] * r[8]) for r in GBM_CATALOG])
nep_gbm  = np.array([r[9] for r in GBM_CATALOG], dtype=float)
Fmin_gbm = Emin_gbm / (4.0 * np.pi * (d_gbm * KPC_CM)**2)

F_GBM_ALL_MED = float(np.median(Fmin_gbm))
F_GBM_BASE    = float(np.median(Fmin_gbm[N_gbm >= 4]))
F_GBM_IQR     = (float(np.percentile(Fmin_gbm[N_gbm >= 4], 25)), float(np.percentile(Fmin_gbm[N_gbm >= 4], 75)))
print(f"  GBM F_min (all 17 src):   median = {F_GBM_ALL_MED:.2e} erg/cm^2")
print(f"  GBM F_min (N>=4, 11 src): median = {F_GBM_BASE:.2e} erg/cm^2, IQR = [{F_GBM_IQR[0]:.2e}, {F_GBM_IQR[1]:.2e}]")
print(f"  GBM daily duty cycle:     mean = {np.mean(duty_gbm):.3f}, range = [{np.min(duty_gbm):.3f}, {np.max(duty_gbm):.3f}]")
assert 5.0e-8 <= F_GBM_BASE <= 5.7e-8

gamma_gbm = 1.61
p_pareto_joint = 1.0
for nm, nb, d, emax_obs in [("Swift J1822", 4, 1.6, 0.27e38), ("SGR 0418", 2, 2.0, 0.94e38),
                             ("1E 2259", 2, 3.2, 1.00e38), ("4U 0142", 10, 3.6, 3.94e38)]:
    edet = 4.0 * np.pi * (d * KPC_CM)**2 * F_GBM_BASE
    p_pareto_joint *= (1.0 - (edet / emax_obs)**(gamma_gbm - 1.0))**nb
print(f"  Unbounded Pareto (gamma=1.61) joint p-value on 4 low-B GBM sources: p = {p_pareto_joint:.3e}")
assert p_pareto_joint < 1e-5

bt_B = np.array([6.4e19 * np.sqrt(m[1] * m[2]) for m in GAL_MAGNETARS if m[8]])
bt_d = np.array([m[4] for m in GAL_MAGNETARS if m[8]])
rho_bd, p_bd = stats.spearmanr(bt_B, bt_d)
u_mw, p_mw   = stats.mannwhitneyu(bt_d[bt_B < 2.5e14], bt_d[bt_B >= 2.5e14], alternative='less')
print(f"  Distance-B segregation (15 burst-triggered Gal magnetars): Spearman rho = {rho_bd:+.3f} (p = {p_bd:.4f})")
print(f"    Low-B (<2.5e14 G, n={np.sum(bt_B<2.5e14)}): med d = {np.median(bt_d[bt_B<2.5e14]):.2f} kpc vs High-B (n={np.sum(bt_B>=2.5e14)}): med d = {np.median(bt_d[bt_B>=2.5e14]):.2f} kpc (MW p = {p_mw:.4f})")
assert rho_bd > 0.55 and p_bd < 0.02 and p_mw < 0.02

Bp_nd   = np.array([x[1] for x in NONDET_OUTBURSTS])
d_nd    = np.array([x[2] for x in NONDET_OUTBURSTS])
y_det   = np.log10(Emax_gbm) - 0.35 * np.log10(nep_gbm)
x_det   = np.log10(Bp_gbm / 1e14)
x_nd    = np.log10(Bp_nd / 1e14)
y_lim_n = np.log10(4.0 * np.pi * (d_nd * KPC_CM)**2 * F_GBM_BASE)

def nll_tobit(p):
    mu0, eta, lsig = p
    sig = np.exp(lsig)
    ll_d = np.sum(stats.norm.logpdf(y_det, loc=mu0 + eta*x_det, scale=sig))
    p_miss = (1.0 - 0.56) + 0.56 * stats.norm.cdf((y_lim_n - (mu0 + eta*x_nd)) / sig)
    return -(ll_d + np.sum(np.log(np.maximum(p_miss, 1e-30))))

res_tob  = optimize.minimize(nll_tobit, [38.5, 1.1, np.log(0.8)], method='BFGS')
res_tob0 = optimize.minimize(lambda p: nll_tobit([p[0], 0.0, p[1]]), [39.0, np.log(0.9)], method='BFGS')
MU_E14_GBM, ETA_B_GBM, SIG_E_GBM = float(res_tob.x[0]), float(res_tob.x[1]), float(np.exp(res_tob.x[2]))
d2ll_tob = 2.0 * (res_tob0.fun - res_tob.fun)
p_tob    = float(stats.chi2.sf(d2ll_tob, 1))
print(f"  Outburst-level Tobit MLE (17 GBM + 5 non-det outbursts):")
print(f"    log10(E_max,out) = {MU_E14_GBM:.2f} + {ETA_B_GBM:.2f}*log10(B_p/1e14) +- {SIG_E_GBM:.2f} dex (2*dlnL={d2ll_tob:.2f}, p={p_tob:.4f})")
for Bv in [1e13, 3e13, 7e13, 1e14, 3e14, 1e15]:
    mu_e = MU_E14_GBM + ETA_B_GBM * np.log10(Bv / 1e14)
    dhor = np.sqrt((10.0**mu_e) / (4.0*np.pi*F_GBM_BASE)) / KPC_CM
    print(f"    Horizon d_hor(B_p={Bv:.0e} G) = {dhor:5.2f} kpc (med E_max = {10**mu_e:.2e} erg)")
assert 0.8 <= ETA_B_GBM <= 1.3 and p_tob < 0.02

F_COV_BASE = 0.65

# ============================================================================
# BUILD STRATIFIED IMPORTANCE-SAMPLED PARTICLE BANK (EXACT, DETERMINISTIC)
# ============================================================================
def build_bank(n_mag=45000, n_loc=20000, seed=202609):
    rng = np.random.default_rng(seed)
    n_sp = 700000
    lt_sp = rng.uniform(np.log10(T_MIN), np.log10(T_MAX), size=n_sp)
    ag_sp = 10.0**lt_sp
    d_sp, nh_sp, z_sp = sample_galactic_disk(n_sp, ag_sp, rng)
    is_loc = d_sp < 0.7
    w_time_sp = N_MW_TOT * (ag_sp / T_MAX) * np.log(T_MAX / T_MIN)

    idx_loc = np.where(is_loc)[0]
    n_rep = max(1, int(round(n_loc / max(len(idx_loc), 1))))
    ir = np.repeat(idx_loc, n_rep)
    age_1, d_1, nh_1, z_1 = ag_sp[ir], d_sp[ir], nh_sp[ir], z_sp[ir]
    w_sp1 = w_time_sp[ir] / (n_sp * n_rep)
    u1 = rng.random(len(age_1))
    lb0_1 = np.clip(np.where(u1 < 0.5, rng.normal(12.72, 0.55, len(age_1)), rng.normal(14.2, 0.75, len(age_1))), 10.5, 16.0)
    q_1 = 0.5 * stats.norm.pdf(lb0_1, 12.72, 0.55) + 0.5 * stats.norm.pdf(lb0_1, 14.2, 0.75)
    p0_1 = 10.0**np.clip(rng.normal(MU_P0_FIX, SIG_P0_FIX, len(age_1)), -2.5, 1.0)
    chi0_1 = np.arccos(rng.uniform(0.0, 1.0, len(age_1)))

    idx_nl = np.where(~is_loc)[0]
    sel = rng.choice(idx_nl, size=n_mag, replace=False)
    age_2, d_2, nh_2, z_2 = ag_sp[sel], d_sp[sel], nh_sp[sel], z_sp[sel]
    w_sp2 = w_time_sp[sel] * (len(idx_nl) / (n_sp * n_mag))
    a_tr, b_tr = (13.3 - 14.3) / 0.75, (16.0 - 14.3) / 0.75
    lb0_2 = stats.truncnorm.rvs(a_tr, b_tr, loc=14.3, scale=0.75, size=n_mag, random_state=rng)
    q_2   = stats.truncnorm.pdf(lb0_2, a_tr, b_tr, loc=14.3, scale=0.75)
    p0_2  = 10.0**np.clip(rng.normal(MU_P0_FIX, SIG_P0_FIX, n_mag), -2.5, 1.0)
    chi0_2 = np.arccos(rng.uniform(0.0, 1.0, n_mag))

    ag  = np.concatenate([age_1, age_2])
    lb0 = np.concatenate([lb0_1, lb0_2])
    b0  = 10.0**lb0
    lt  = np.log10(ag)
    d_s = np.concatenate([d_1, d_2])
    z_s = np.concatenate([z_1, z_2])

    bank = {
        "age": ag, "logt": lt, "d": d_s, "z": z_s, "nh": np.concatenate([nh_1, nh_2]),
        "logB0": lb0, "B0": b0, "P0": np.concatenate([p0_1, p0_2]),
        "chi0": np.concatenate([chi0_1, chi0_2]),
        "w_sp": np.concatenate([w_sp1, w_sp2]),
        "q_B0": np.concatenate([q_1, q_2]),
        "p_comp1": stats.norm.pdf(lb0, MU_B1_FIX, SIG_B1_FIX),
        "sin_b_lt5": (np.abs(z_s) / np.maximum(d_s, 1e-4)) < np.sin(np.deg2rad(5.0)),
    }
    bank["L_cool"]    = 10.0**get_log10_Lth(np.full_like(lt, 12.0), lt)
    bank["L_sat"]     = 10.0**get_log10_Lth(np.full_like(lt, np.log10(5e15)), lt)
    bank["Lth_vig"]   = 10.0**get_log10_Lth(lb0, lt)
    bank["Lheat_vig"] = np.maximum(0.0, bank["Lth_vig"] - bank["L_cool"])
    bank["Rfail_vig"] = get_Rfail(lb0, lt)
    bank["B_vig"]     = B_graber(b0, ag)
    dt_fd = np.maximum(1e-3 * ag, 0.1)
    dB_v  = np.abs(B_graber(b0, ag + dt_fd) - B_graber(b0, np.maximum(0.0, ag - dt_fd))) / (2.0 * dt_fd * YR_S)
    bank["Edot_vig"]  = np.maximum(bank["B_vig"] * dB_v, 1e10)
    bank["dt_fd"]     = dt_fd
    bank["Lth_1kyr"]  = 10.0**get_log10_Lth(lb0, np.full_like(lt, 3.0))
    bank["Rfail_1kyr"]= get_Rfail(lb0, np.full_like(lt, 3.0))
    return bank

BANK = build_bank()

def build_obs(use_alt=False, include_extra=False, exclude_bt_from_P1=False):
    p1_x, p1_y, t_x, t_y, t_ul = [], [], [], [], []
    for name, P, Pd, is_ul, d, sx, is_pers, Pd_alt, is_bt in GAL_MAGNETARS:
        pdot = Pd_alt if use_alt else Pd
        in_p1 = (is_pers and (not is_bt)) if exclude_bt_from_P1 else is_pers
        if in_p1:
            p1_x.append(np.log10(P)); p1_y.append(np.log10(pdot))
        else:
            t_x.append(np.log10(P)); t_y.append(np.log10(pdot)); t_ul.append(is_ul)
    if include_extra:
        for P, Pd, is_p in [(8.054, 3.8e-11, True), (8.020, 1.88e-11, True),
                            (0.327, 7.11e-12, True), (0.408, 4.02e-12, False)]:
            if is_p: p1_x.append(np.log10(P)); p1_y.append(np.log10(Pd))
            else:    t_x.append(np.log10(P));  t_y.append(np.log10(Pd)); t_ul.append(False)
    p2_x, p2_y, p2_miss = [], [], []
    for name, P, Pd, d, sx in XDINS_CATALOG:
        p2_x.append(np.log10(P))
        p2_y.append(np.nan if np.isnan(Pd) else np.log10(Pd))
        p2_miss.append(np.isnan(Pd))
    return (np.array(p1_x), np.array(p1_y), np.array(t_x), np.array(t_y), np.array(t_ul),
            np.array(p2_x), np.array(p2_y), np.array(p2_miss))

OBS_MAIN    = build_obs(False, False, False)
OBS_ALT     = build_obs(True,  False, False)
OBS_EXTRA   = build_obs(False, True,  False)
OBS_NOBT_P1 = build_obs(False, False, True)   # 6 non-burst pers + 8 XDINS + 18 burst/faint in T

# Verify burst-triggered flags among the 9 Sx>=1e-12 persistent bright magnetars and uniform 12 s counts
PERS_ALL  = [m for m in GAL_MAGNETARS if m[6]]
PERS_BT   = [m for m in PERS_ALL if m[8]]
PERS_NOBT = [m for m in PERS_ALL if not m[8]]
PERS_1E11 = [m for m in PERS_ALL if m[5] >= 1e-11]
XD_GT12   = [x for x in XDINS_CATALOG if x[1] > P_CUT_UNIFORM]
MAG_GT12  = [m for m in GAL_MAGNETARS if m[1] > P_CUT_UNIFORM]
assert len(PERS_ALL) == 9 and len(PERS_BT) == 3 and len(PERS_NOBT) == 6
assert len(PERS_1E11) == 4 and all(not m[8] for m in PERS_1E11)
assert len(MAG_GT12) == 0 and len(XD_GT12) == 1 and XD_GT12[0][0] == "eRASSU J1317-4026"

def compute_state(model_kind, decay_params, F_trig=F_GBM_BASE, f_cov=F_COV_BASE,
                  eta_B=ETA_B_GBM, beta_ff=BETA_FF_BSK24, naive_bursts=False):
    b0 = BANK["B0"]; ag = BANK["age"]; p0 = BANK["P0"]; chi0 = BANK["chi0"]
    d_s = BANK["d"]; nh_s = BANK["nh"]
    wind_func = None

    if model_kind == 'M0':
        B_func = lambda b, t: b
    elif model_kind in ('M1', 'M2'):
        B_func = lambda b, t: B_graber(b, t)
    elif model_kind == 'M3a':
        B_func = B_m3a_factory(decay_params[0], decay_params[1])
    elif model_kind in ('M3b', 'M3b_DGP'):
        tau14 = 10.0**decay_params[0]
        delta = decay_params[1]
        alpha = decay_params[1] if model_kind == 'M3b_DGP' else decay_params[2]
        B_func = lambda b, t: B_powerlaw(b, t, tau14 * (b / 1e14)**(-delta), alpha)
    elif model_kind == 'M4':
        zeta = 10.0**decay_params[0]; tauw = 10.0**decay_params[1]
        B_func = lambda b, t: B_graber(b, t)
        def wind_func(b, t):
            f_mag = 1.0 / (1.0 + (5e13 / b)**2)
            return 1.0 + f_mag * (zeta - 1.0) * np.exp(-t / tauw)

    P, Pdot, _, B_now = evolve_spin_exact(b0, p0, chi0, ag, B_func, beta_ff=beta_ff, wind_func=wind_func)

    if model_kind in ('M0', 'M1', 'M2', 'M4'):
        Lth = BANK["Lth_vig"]; R_fail = BANK["Rfail_vig"]
    else:
        dt_fd = BANK["dt_fd"]
        dB_m  = np.abs(B_func(b0, ag + dt_fd) - B_func(b0, np.maximum(0.0, ag - dt_fd))) / (2.0 * dt_fd * YR_S)
        Edot_m = np.maximum(B_now * dB_m, 1e10)
        B_rat = np.clip(B_now / np.maximum(BANK["B_vig"], 1e10), 0.0, 10.0)
        Lth   = np.minimum(BANK["L_sat"], BANK["L_cool"] + BANK["Lheat_vig"] * (B_rat**2))
        E_rat = np.clip(Edot_m / BANK["Edot_vig"], 1e-6, 1e4)
        R_fail = np.where(B_now < 5e12, 0.0, BANK["Rfail_vig"] * (E_rat**0.62) * (B_rat**0.71))

    Sx_abs = compute_Sx_abs(Lth, B_now, d_s, nh_s)
    logSx  = np.log10(np.maximum(Sx_abs, 1e-30))
    p_pers = stats.norm.cdf((logSx + 12.0) / 0.5)
    p_deep = stats.norm.cdf((logSx + 14.0) / 0.5)

    Bp_obs = 6.4e19 * np.sqrt(P * Pdot)
    if (model_kind == 'M1') or naive_bursts:
        p_burst = 1.0 - np.exp(-R_fail * 30.0)
    else:
        log_Edet   = np.log10(4.0 * np.pi * (d_s * KPC_CM)**2 * F_trig)
        mu_Emax    = MU_E14_GBM + eta_B * np.log10(np.maximum(Bp_obs, 1e11) / 1e14)
        p_trig_out = f_cov * stats.norm.sf((log_Edet - mu_Emax) / SIG_E_GBM)
        p_burst    = 1.0 - np.exp(-R_fail * 30.0 * p_trig_out)

    in_dom   = (P >= 0.2) & (P <= 500.0) & (Pdot >= 1e-16) & (Pdot <= 1e-8)
    is_xdins = in_dom & (d_s < 0.7) & (ag > 1e5) & (B_now < 2e14) & (P > 1.0)
    is_mag   = in_dom & (~is_xdins) & (b0 > 5e13)

    base  = BANK["w_sp"] / BANK["q_B0"]
    m_P1  = np.where(is_mag,   base * p_pers, 0.0)
    m_P2  = np.where(is_xdins, base * p_pers, 0.0)
    m_T   = np.where(is_mag,   base * (1.0 - p_pers) * p_burst * p_deep, 0.0)
    m_xmm = np.where(is_mag & BANK["sin_b_lt5"] & (Sx_abs >= 1e-13), base, 0.0)
    m_P1s = np.where(is_mag & (Sx_abs >= 1e-12), base, 0.0)  # sharp Sx >= 1e-12 flux-selected cut
    m_P1h = np.where(is_mag & (Sx_abs >= 1e-11), base, 0.0)  # sharp Sx >= 1e-11 ultra-bright cut (4/4 pers-X)

    return {
        "P": P, "Pdot": Pdot, "B_now": B_now, "Bp_obs": Bp_obs, "Sx_abs": Sx_abs,
        "lx": np.log10(P), "ly": np.log10(Pdot),
        "m_P1": m_P1, "m_P2": m_P2, "m_T": m_T, "m_xmm": m_xmm, "m_P1s": m_P1s, "m_P1h": m_P1h,
    }

def build_kde(state, obs):
    p1_x, p1_y, t_x, t_y, t_ul, p2_x, p2_y, p2_miss = obs
    lx = state["lx"]; ly = state["ly"]
    inv_2pi = 1.0 / (2.0 * np.pi * BW_X * BW_Y)
    inv_1d  = 1.0 / (np.sqrt(2.0 * np.pi) * BW_X)
    def mm(m_vec, ox, oy, is_ul=None, is_miss=None):
        sel = m_vec > 1e-12
        xs, ys = lx[sel], ly[sel]
        K = np.empty((len(ox), len(xs)))
        for i in range(len(ox)):
            gx = np.exp(-0.5 * ((ox[i] - xs) / BW_X)**2)
            if is_miss is not None and is_miss[i]:
                K[i] = gx * inv_1d
            elif is_ul is not None and is_ul[i]:
                K[i] = gx * stats.norm.cdf((oy[i] - ys) / BW_Y) * inv_1d
            else:
                K[i] = gx * np.exp(-0.5 * ((oy[i] - ys) / BW_Y)**2) * inv_2pi
        return sel, K * m_vec[sel][None, :]
    return {"P1": mm(state["m_P1"], p1_x, p1_y),
            "P2": mm(state["m_P2"], p2_x, p2_y, is_miss=p2_miss),
            "T":  mm(state["m_T"],  t_x,  t_y,  is_ul=t_ul)}

def score_birth(state, kde, b, use_radio_prior=True):
    mu, sig, w = b
    p_t = w * BANK["p_comp1"] + (1.0 - w) * stats.norm.pdf(BANK["logB0"], mu, sig)
    lls = {}; Lams = {}
    for ch, mk in [("P1", "m_P1"), ("P2", "m_P2"), ("T", "m_T")]:
        sel, KM = kde[ch]
        Lam = float(np.dot(state[mk], p_t))
        vals = KM @ p_t[sel]
        lls[ch] = float(np.sum(np.log(np.maximum(vals, 1e-15)))) - Lam
        Lams[ch] = Lam
    ll_P = lls["P1"] + lls["P2"]
    ll_joint = ll_P + lls["T"]
    lp = (-0.5*((w - W_PRIOR_MU)/W_PRIOR_SIG)**2 - 0.5*((sig - S_PRIOR_MU)/S_PRIOR_SIG)**2) if use_radio_prior else 0.0

    P = state["P"]; ag = BANK["age"]; Bp_obs = state["Bp_obs"]; d_s = BANK["d"]
    w_P1  = state["m_P1"]  * p_t
    w_P1s = state["m_P1s"] * p_t
    w_P1h = state["m_P1h"] * p_t
    w_P2  = state["m_P2"]  * p_t
    w_T   = state["m_T"]   * p_t
    w_mag = w_P1 + w_T
    w_xmm = state["m_xmm"] * p_t
    order = np.argsort(P); Po = P[order]
    cdf_m = np.cumsum(w_mag[order]) / max(np.sum(w_mag), 1e-30)
    cdf_x = np.cumsum(w_P2[order])  / max(np.sum(w_P2),  1e-30)
    return {
        "ll_P1": lls["P1"], "ll_P2": lls["P2"], "ll_T": lls["T"],
        "ll_P": ll_P, "ll_joint": ll_joint, "log_post": ll_joint + lp,
        "N_P1": Lams["P1"], "N_P1_gt12": float(np.sum(w_P1[P > P_CUT_UNIFORM])), "N_P1_gt20": float(np.sum(w_P1[P > 20.0])),
        "N_P1s": float(np.sum(w_P1s)), "N_P1s_gt12": float(np.sum(w_P1s[P > P_CUT_UNIFORM])),
        "N_P1h": float(np.sum(w_P1h)), "N_P1h_gt12": float(np.sum(w_P1h[P > P_CUT_UNIFORM])),
        "N_P2": Lams["P2"], "N_P2_gt12": float(np.sum(w_P2[P > P_CUT_UNIFORM])), "N_P2_gt20": float(np.sum(w_P2[P > 20.0])),
        "N_T":  Lams["T"],  "N_T_gt12":  float(np.sum(w_T[P > P_CUT_UNIFORM])),  "N_T_gt20":  float(np.sum(w_T[P > 20.0])),
        "N_mag": Lams["P1"] + Lams["T"],
        "N_mag_gt12": float(np.sum(w_mag[P > P_CUT_UNIFORM])), "N_mag_gt20": float(np.sum(w_mag[P > 20.0])),
        "N_young": float(np.sum(w_mag[ag < 2e3])),
        "P_mag_med": float(np.interp(0.5, cdf_m, Po)), "P_mag_90": float(np.interp(0.9, cdf_m, Po)),
        "P_xdins_90": float(np.interp(0.9, cdf_x, Po)),
        "d_T_lowB": float(np.sum(w_T[Bp_obs < 2.5e14]*d_s[Bp_obs < 2.5e14]) / max(np.sum(w_T[Bp_obs < 2.5e14]), 1e-30)),
        "d_T_hiB":  float(np.sum(w_T[Bp_obs >= 2.5e14]*d_s[Bp_obs >= 2.5e14]) / max(np.sum(w_T[Bp_obs >= 2.5e14]), 1e-30)),
        "xmm_f_gt20": float(np.sum(w_xmm[P > 20.0]) / max(np.sum(w_xmm), 1e-30)),
    }

def opt_birth(state, obs, use_radio_prior=True):
    kde = build_kde(state, obs)
    lb0 = BANK["logB0"]; p1 = BANK["p_comp1"]
    m_tot = state["m_P1"] + state["m_P2"] + state["m_T"]
    ch_data = [(kde["P1"][0], kde["P1"][1]), (kde["P2"][0], kde["P2"][1]), (kde["T"][0], kde["T"][1])]

    def nobj_grad(b):
        mu, sig, w = b
        z = (lb0 - mu) / sig
        p2 = np.exp(-0.5 * z * z) / (np.sqrt(2.0 * np.pi) * sig)
        pt = w * p1 + (1.0 - w) * p2
        dmu  = (1.0 - w) * p2 * (z / sig)
        dsig = (1.0 - w) * p2 * ((z * z - 1.0) / sig)
        dw   = p1 - p2
        ll   = -float(np.dot(m_tot, pt))
        gmu  = -float(np.dot(m_tot, dmu))
        gsig = -float(np.dot(m_tot, dsig))
        gw   = -float(np.dot(m_tot, dw))
        for sel, KM in ch_data:
            vals = KM @ pt[sel]
            safe = np.maximum(vals, 1e-15)
            ll += float(np.sum(np.log(safe)))
            adj = np.where(vals > 1e-15, 1.0 / safe, 0.0) @ KM
            gmu  += float(np.dot(adj, dmu[sel]))
            gsig += float(np.dot(adj, dsig[sel]))
            gw   += float(np.dot(adj, dw[sel]))
        if use_radio_prior:
            ll   -= 0.5*((w - W_PRIOR_MU)/W_PRIOR_SIG)**2 + 0.5*((sig - S_PRIOR_MU)/S_PRIOR_SIG)**2
            gw   -= (w - W_PRIOR_MU) / (W_PRIOR_SIG**2)
            gsig -= (sig - S_PRIOR_MU) / (S_PRIOR_SIG**2)
        return -ll, np.array([-gmu, -gsig, -gw])

    bounds = [(13.2, 15.2), (0.15, 0.75), (0.55, 0.99)] if use_radio_prior else [(13.2, 15.2), (0.12, 0.85), (0.50, 0.995)]
    best = None
    for x0 in ([14.2, 0.45, 0.74], [14.4, 0.50, 0.78]):
        res = optimize.minimize(nobj_grad, x0, jac=True, method='L-BFGS-B', bounds=bounds, options={'ftol': 1e-9, 'maxiter': 40})
        if best is None or res.fun < best.fun:
            best = res
    return best.x, score_birth(state, kde, best.x, use_radio_prior=use_radio_prior)

def binomial_tail_stats_uniform12(d):
    """Exact binomial & Poisson-binomial tail tests at a UNIFORM P > 12 s cut
    for BOTH magnetars (0 observed > 12 s) AND XDINSs (1 of 8 observed > 12 s,
    counting eRASSU J131716.9-402647 at P = 12.757 s).

    Reports BOTH:
      - Primary combined-count Poisson-binomial p-value:
          P(K_mag + K_XD <= 1) = P(0,0) + P(0,1) + P(1,0)
        (exact one-sided lower-tail p-value for observing <= 1 source > 12 s
         across the combined n_mag + 8 sample)
      - Separate-channel rectangular joint product:
          P(K_mag = 0 AND K_XD <= 1) = P(K_mag = 0) * P(K_XD <= 1)
    """
    f_p1s = d["N_P1s_gt12"] / max(d["N_P1s"], 1e-30)
    f_p1h = d["N_P1h_gt12"] / max(d["N_P1h"], 1e-30)
    f_p2  = d["N_P2_gt12"]  / max(d["N_P2"],  1e-30)

    p_xd0    = (1.0 - f_p2)**8
    p_xd1    = 8.0 * f_p2 * (1.0 - f_p2)**7
    p_xd_le1 = p_xd0 + p_xd1

    def pair(n_m, f_m):
        pm0 = (1.0 - f_m)**n_m
        pm1 = n_m * f_m * (1.0 - f_m)**(n_m - 1)
        p_tot_le1 = pm0 * p_xd0 + pm0 * p_xd1 + pm1 * p_xd0
        p_sep     = pm0 * p_xd_le1
        return pm0, p_tot_le1, p_sep

    p_p6, p_tot_6_8, p_sep_6_8 = pair(6, f_p1s)  # 6 persistent-X-ray-discovered magnetars + 8 XDINSs
    p_p9, p_tot_9_8, p_sep_9_8 = pair(9, f_p1s)  # all 9 Sx>=1e-12 flux-selected + 8 XDINSs
    p_p4, p_tot_4_8, p_sep_4_8 = pair(4, f_p1h)  # 4 ultra-bright Sx>=1e-11 (all pers-X) + 8 XDINSs

    return {
        "f_p1s": f_p1s, "f_p1h": f_p1h, "f_p2": f_p2,
        "p_xd_le1": p_xd_le1, "p_p6": p_p6, "p_p9": p_p9, "p_p4": p_p4,
        "p_tot_6_8": p_tot_6_8, "p_sep_6_8": p_sep_6_8,
        "p_tot_9_8": p_tot_9_8, "p_sep_9_8": p_sep_9_8,
        "p_tot_4_8": p_tot_4_8, "p_sep_4_8": p_sep_4_8,
    }

def burst_free_14_shape_ll(state, bx):
    """Conditional 2D (P, Pdot) shape log-likelihood on the 14 strictly burst-free sources
    (6 persistent-X-ray-discovered magnetars + 8 thermally discovered XDINSs).
    Invariant to any constant (period-independent) persistent X-ray identification completeness."""
    kde_bf = build_kde(state, OBS_NOBT_P1)
    p_t = bx[2] * BANK["p_comp1"] + (1.0 - bx[2]) * stats.norm.pdf(BANK["logB0"], bx[0], bx[1])
    sel1, KM1 = kde_bf["P1"]
    Lam1 = float(np.dot(state["m_P1"], p_t))
    ll_s1 = float(np.sum(np.log(np.maximum(KM1 @ p_t[sel1], 1e-15) / max(Lam1, 1e-30))))
    sel2, KM2 = kde_bf["P2"]
    Lam2 = float(np.dot(state["m_P2"], p_t))
    ll_s2 = float(np.sum(np.log(np.maximum(KM2 @ p_t[sel2], 1e-15) / max(Lam2, 1e-30))))
    return ll_s1, ll_s2, ll_s1 + ll_s2

# ============================================================================
# PART 2: TEST OF STANDARD 2D DIPOLAR NUCLEAR-PASTA BRAKING (REFITS vs FIXED)
# ============================================================================
print("\n========================================================================")
print("PART 2: STANDARD 2D DIPOLAR PASTA TESTS (UNIFORM P > 12 s CUT)")
print("========================================================================")
st_M1 = compute_state('M1', [])
st_M2 = compute_state('M2', [])
kde_M1 = build_kde(st_M1, OBS_MAIN)
kde_M2 = build_kde(st_M2, OBS_MAIN)

# Primary braking-law tests: refit birth-field parameters keeping standard pasta braking law fixed
bx_M1, d_M1 = opt_birth(st_M1, OBS_MAIN, use_radio_prior=True)
bx_M2, d_M2 = opt_birth(st_M2, OBS_MAIN, use_radio_prior=True)

# Fixed-parameter Ronchi+26 Table 2 benchmarks (NOT tests of braking law alone)
d_M1pub    = score_birth(st_M1, kde_M1, [14.11, 0.49, 0.74], use_radio_prior=False)
d_M2pub    = score_birth(st_M2, kde_M2, [14.11, 0.49, 0.74], use_radio_prior=False)
d_M1allpop = score_birth(st_M1, kde_M1, [13.85, 0.35, 0.83], use_radio_prior=False)

# Verify M1 & M2 refit birth parameters lie strictly inside Ronchi+26 Table 2 col 2 95% credible intervals!
for lbl, bx in [("M1 refit", bx_M1), ("M2 refit", bx_M2)]:
    in_mu  = RONCHI_CI95_COL2["mu_B2"][0]  <= bx[0] <= RONCHI_CI95_COL2["mu_B2"][1]
    in_sig = RONCHI_CI95_COL2["sig_B2"][0] <= bx[1] <= RONCHI_CI95_COL2["sig_B2"][1]
    in_w   = RONCHI_CI95_COL2["w_B"][0]    <= bx[2] <= RONCHI_CI95_COL2["w_B"][1]
    print(f"  {lbl}: birth=({bx[0]:.3f}, {bx[1]:.3f}, {bx[2]:.3f}) | inside Ronchi+26 col.2 95% CIs "
          f"[{RONCHI_CI95_COL2['mu_B2'][0]:.2f},{RONCHI_CI95_COL2['mu_B2'][1]:.2f}], "
          f"[{RONCHI_CI95_COL2['sig_B2'][0]:.2f},{RONCHI_CI95_COL2['sig_B2'][1]:.2f}], "
          f"[{RONCHI_CI95_COL2['w_B'][0]:.2f},{RONCHI_CI95_COL2['w_B'][1]:.2f}]: {in_mu and in_sig and in_w}")
    assert in_mu and in_sig and in_w

print("\n  Persistent bright (Sx>=1e-12) discovery audit & uniform P > 12 s counts:")
print(f"    All 9 flux-selected:        {[m[0] for m in PERS_ALL]} (0/9 > 12 s)")
print(f"    3 burst-triggered SGRs:     {[m[0] for m in PERS_BT]}")
print(f"    6 persistent-X-discovered:  {[m[0] for m in PERS_NOBT]} (0/6 > 12 s)")
print(f"    4 ultra-bright (>=1e-11):   {[m[0] for m in PERS_1E11]} (0/4 > 12 s, all pers-X)")
print(f"    8 thermally disc. XDINSs:   1/8 > 12 s ({XD_GT12[0][0]} at P = {XD_GT12[0][1]:.3f} s)")

def _sig1(p):
    return float(stats.norm.isf(p))

def _sig2(p):
    return float(stats.norm.isf(p / 2.0))

def print_tail_row(label, d):
    bt = binomial_tail_stats_uniform12(d)
    print(f"\n  [{label}]")
    print(f"    N_mag={d['N_mag']:.2f} (>12s: {d['N_mag_gt12']:.2f}, >20s: {d['N_mag_gt20']:.2f}) | Young(<2kyr)={d['N_young']:.2f}")
    print(f"    Sharp Sx>=1e-12: N={d['N_P1s']:.2f} (>12s: {d['N_P1s_gt12']:.2f}, f={100*bt['f_p1s']:.1f}%) | "
          f"Sx>=1e-11: N={d['N_P1h']:.2f} (f={100*bt['f_p1h']:.1f}%) | "
          f"XDINS: N={d['N_P2']:.2f} (>12s: {d['N_P2_gt12']:.2f}, f={100*bt['f_p2']:.1f}%)")
    print(f"    Burst-free  6+8 (0/6 + 1/8 >12s): p_m0={bt['p_p6']:.4f}, p_XD<=1={bt['p_xd_le1']:.4f} | "
          f"P(K_tot<=1)={bt['p_tot_6_8']:.4e} ({_sig1(bt['p_tot_6_8']):.2f}sig 1s / {_sig2(bt['p_tot_6_8']):.2f}sig 2s) | "
          f"P(0/6,<=1/8)={bt['p_sep_6_8']:.4e} ({_sig1(bt['p_sep_6_8']):.2f}sig 1s)")
    print(f"    Flux-sel.   9+8 (0/9 + 1/8 >12s): p_m0={bt['p_p9']:.4f}, p_XD<=1={bt['p_xd_le1']:.4f} | "
          f"P(K_tot<=1)={bt['p_tot_9_8']:.4e} ({_sig1(bt['p_tot_9_8']):.2f}sig 1s / {_sig2(bt['p_tot_9_8']):.2f}sig 2s) | "
          f"P(0/9,<=1/8)={bt['p_sep_9_8']:.4e} ({_sig1(bt['p_sep_9_8']):.2f}sig 1s)")
    print(f"    Ultra-brt   4+8 (0/4 + 1/8 >12s): p_m0={bt['p_p4']:.4f}, p_XD<=1={bt['p_xd_le1']:.4f} | "
          f"P(K_tot<=1)={bt['p_tot_4_8']:.4e} ({_sig1(bt['p_tot_4_8']):.2f}sig 1s / {_sig2(bt['p_tot_4_8']):.2f}sig 2s) | "
          f"P(0/4,<=1/8)={bt['p_sep_4_8']:.4e} ({_sig1(bt['p_sep_4_8']):.2f}sig 1s)")
    return bt

bt_M1    = print_tail_row("PRIMARY BRAKING TEST — M1 refit (Std pasta + naive 100% bursts)", d_M1)
bt_M2    = print_tail_row("PRIMARY BRAKING TEST — M2 refit (Std pasta + calibrated GBM/BAT)", d_M2)
bt_M1pub = print_tail_row("FIXED BENCHMARK ONLY — M1_pub (Ronchi+26 col.2 median 14.11/0.49/0.74)", d_M1pub)
bt_M2pub = print_tail_row("FIXED BENCHMARK ONLY — M2_pub (Ronchi+26 col.2 median + GBM/BAT)", d_M2pub)
bt_M1all = print_tail_row("FIXED BENCHMARK ONLY — M1_allpop (Ronchi+26 col.1 median 13.85/0.35/0.83)", d_M1allpop)

br_imp_M1 = BR_CENTURY * 29.0 / (d_M1pub["N_mag"] + d_M1pub["N_P2"])
br_imp_M2 = BR_CENTURY * 29.0 / (d_M2pub["N_mag"] + d_M2pub["N_P2"])
print(f"\n  Ronchi+26 col.2 fixed benchmark diagnostics: Young={d_M1pub['N_young']:.2f} [2609: 8+-5], "
      f"XDINS={d_M1pub['N_P2']:.2f} [2609: 4+-3], Implied X-ray BR: M1_pub={br_imp_M1:.2f}/cent [2609: 1.3+-0.9], M2_pub={br_imp_M2:.2f}/cent")

# Assertions matching exact uniform-12 s refit and fixed-point numbers
assert 6.5 <= d_M1["N_mag_gt12"] <= 7.5 and 6.3 <= d_M2["N_mag_gt12"] <= 7.3
assert 0.060 <= bt_M1["p_tot_6_8"] <= 0.070 and 0.034 <= bt_M2["p_tot_6_8"] <= 0.042
assert 0.042 <= bt_M1["p_sep_6_8"] <= 0.052 and 0.024 <= bt_M2["p_sep_6_8"] <= 0.032
assert 1.0e-4 <= bt_M1pub["p_tot_6_8"] <= 2.5e-4 and 1.0e-5 <= bt_M1pub["p_tot_9_8"] <= 2.0e-5
assert 4.0 <= d_M1pub["N_young"] <= 10.0 and 0.6 <= br_imp_M1 <= 2.2

# ============================================================================
# PART 3: JOINT 2D POISSON POINT-PROCESS COMPARISON (M0..M4) & PROFILES
# ============================================================================
print("\n========================================================================")
print("PART 3: NESTED MODEL COMPARISON (M0..M4 + DALL'OSSO+12) & OPTIMALITY")
print("========================================================================")
# Verified global MLE decay parameters (local interior optimality verified directly below!)
DECAY_OPT = {
    'M0':      [],
    'M1':      [],
    'M2':      [],
    'M4':      [0.782, 3.114],
    'M3b_DGP': [4.830, 1.745],         # Colpi+00 / Dall'Osso+12 single-exponent dB/dt = -A B^(1+alpha) (delta == alpha)
    'M3b':     [4.775, 1.684, 1.798],  # Global MLE of decoupled 2-exponent power law (confirms delta ~= alpha)
    'M3a':     [0.352, 2.264],         # B0-dependent multipolar nuclear-pasta knee (decoupled from steep -3 drop)
}
K_PARAMS = {'M0': 3, 'M1': 3, 'M2': 3, 'M4': 5, 'M3b_DGP': 5, 'M3b': 6, 'M3a': 5}
LABELS = {
    'M0':      "M0: Constant-B (Selection-Only)",
    'M1':      "M1: Std Pasta + Naive 100% Bursts",
    'M2':      "M2: Std Pasta + Calibrated GBM/BAT",
    'M4':      "M4: Std Pasta + Temp Wind + GBM/BAT",
    'M3b_DGP': "M3b_DGP: Dall'Osso+12 (delta=alpha) + GBM",
    'M3b':     "M3b: Decoupled B0-Power-Law + GBM/BAT",
    'M3a':     "M3a: B0-Dep Multipolar Pasta + GBM/BAT",
}

FITS = {}
for mk in ('M0', 'M1', 'M2', 'M4', 'M3b_DGP', 'M3b', 'M3a'):
    st = st_M1 if mk == 'M1' else (st_M2 if mk == 'M2' else compute_state(mk, DECAY_OPT[mk]))
    bx, det = (bx_M1, d_M1) if mk == 'M1' else ((bx_M2, d_M2) if mk == 'M2' else opt_birth(st, OBS_MAIN, use_radio_prior=True))
    bx_u, det_u = opt_birth(st, OBS_MAIN, use_radio_prior=False)
    s1_bf, s2_bf, s14_bf = burst_free_14_shape_ll(st, bx)
    bt_m = binomial_tail_stats_uniform12(det)
    FITS[mk] = (bx, DECAY_OPT[mk], det, st, det_u, (s1_bf, s2_bf, s14_bf), bt_m)
    k = K_PARAMS[mk]
    aic = 2*k - 2*det["ll_joint"]
    bic = k*np.log(32.0) - 2*det["ll_joint"]
    print(f"  {LABELS[mk]:42s} | ll={det['ll_joint']:7.2f} (lpost={det['log_post']:7.2f}, P1+P2={det['ll_P']:6.2f} [P1={det['ll_P1']:6.2f}, P2={det['ll_P2']:5.2f}], T={det['ll_T']:6.2f}) | AIC={aic:6.2f} BIC={bic:6.2f} | ll_unconstr={det_u['ll_joint']:6.2f}")
    print(f"    birth={np.round(bx,3)} decay={DECAY_OPT[mk]} | N_P1={det['N_P1']:4.1f}(>12:{det['N_P1_gt12']:.2f}) N_P2={det['N_P2']:4.1f}(>12:{det['N_P2_gt12']:.2f}) N_T={det['N_T']:4.1f}(>12:{det['N_T_gt12']:.2f}) | Mag={det['N_mag']:4.1f}(>12:{det['N_mag_gt12']:.2f}, >20:{det['N_mag_gt20']:.4f}) Yng={det['N_young']:.2f}")
    print(f"    BF14_shape={s14_bf:6.2f} (6-pers={s1_bf:6.2f}, 8-XD={s2_bf:6.2f}) | f_P1s(>12)={100*bt_m['f_p1s']:.1f}% f_XD(>12)={100*bt_m['f_p2']:.1f}% P(K_tot<=1)[6+8/9+8/4+8]={bt_m['p_tot_6_8']:.3e}/{bt_m['p_tot_9_8']:.3e}/{bt_m['p_tot_4_8']:.3e} | P_mag(50/90)={det['P_mag_med']:.2f}/{det['P_mag_90']:.2f}s | d_T(lo/hi)={det['d_T_lowB']:.2f}/{det['d_T_hiB']:.2f}kpc | XMM(>20s)={100*det['xmm_f_gt20']:.1f}%")

# Local interior optimality stencil verification around BOTH M3a and M3b_DGP MLEs!
lp_m3a = FITS['M3a'][2]["log_post"]
for dlk, ddel in [(-0.08, 0.0), (0.08, 0.0), (0.0, -0.10), (0.0, 0.10)]:
    st_p = compute_state('M3a', [DECAY_OPT['M3a'][0] + dlk, DECAY_OPT['M3a'][1] + ddel])
    _, dp = opt_birth(st_p, OBS_MAIN, use_radio_prior=True)
    assert dp["log_post"] <= lp_m3a + 0.15, f"M3a not local peak at ({dlk},{ddel}): {dp['log_post']} vs {lp_m3a}"
lp_dgp = FITS['M3b_DGP'][2]["log_post"]
for dlt, dal in [(-0.10, 0.0), (0.10, 0.0), (0.0, -0.10), (0.0, 0.10)]:
    st_p = compute_state('M3b_DGP', [DECAY_OPT['M3b_DGP'][0] + dlt, DECAY_OPT['M3b_DGP'][1] + dal])
    _, dp = opt_birth(st_p, OBS_MAIN, use_radio_prior=True)
    assert dp["log_post"] <= lp_dgp + 0.15, f"M3b_DGP not local peak at ({dlt},{dal}): {dp['log_post']} vs {lp_dgp}"
assert FITS['M3b'][2]["ll_joint"] >= FITS['M3b_DGP'][2]["ll_joint"] - 1e-6
print("  [OK] Local interior optimality stencils verified around M3a and M3b_DGP MLEs (and M3b >= M3b_DGP).")

# Key nested likelihood-ratio assertions
dlnL_M3a_M0  = FITS['M3a'][2]["ll_joint"]     - FITS['M0'][2]["ll_joint"]
dlnL_M3a_M2  = FITS['M3a'][2]["ll_joint"]     - FITS['M2'][2]["ll_joint"]
dlnL_M3a_M4  = FITS['M3a'][2]["ll_joint"]     - FITS['M4'][2]["ll_joint"]
dlnL_DGP_M2  = FITS['M3b_DGP'][2]["ll_joint"] - FITS['M2'][2]["ll_joint"]
dlnL_M3b_M2  = FITS['M3b'][2]["ll_joint"]     - FITS['M2'][2]["ll_joint"]
dlnL_M3a_DGP = FITS['M3a'][2]["ll_joint"]     - FITS['M3b_DGP'][2]["ll_joint"]
dlnL_M3b_DGP = FITS['M3b'][2]["ll_joint"]     - FITS['M3b_DGP'][2]["ll_joint"]
dP_M3a_M2    = FITS['M3a'][2]["ll_P"]         - FITS['M2'][2]["ll_P"]
dBF_M3a_M2   = FITS['M3a'][5][2]              - FITS['M2'][5][2]
dBF_DGP_M2   = FITS['M3b_DGP'][5][2]          - FITS['M2'][5][2]
print(f"\n  Key likelihood gains vs M2 (refitted std pasta + GBM/BAT):")
print(f"    M3a     vs M0:      dlnL = {dlnL_M3a_M0:+.2f} (dBIC = {(5-3)*np.log(32) - 2*dlnL_M3a_M0:+.2f})")
print(f"    M3a     vs M2:      dlnL = {dlnL_M3a_M2:+.2f} (2*dlnL={2*dlnL_M3a_M2:.2f}, p={stats.chi2.sf(2*dlnL_M3a_M2,2):.3e}; P1+P2 dlnL_P={dP_M3a_M2:+.2f} [{100*dP_M3a_M2/dlnL_M3a_M2:.1f}%]; BF14 shape dlnL={dBF_M3a_M2:+.2f})")
print(f"    M3b_DGP vs M2:      dlnL = {dlnL_DGP_M2:+.2f} (2*dlnL={2*dlnL_DGP_M2:.2f}, p={stats.chi2.sf(2*dlnL_DGP_M2,2):.3e}, dBIC={(5-3)*np.log(32) - 2*dlnL_DGP_M2:+.2f}; BF14 shape dlnL={dBF_DGP_M2:+.2f})")
print(f"    M3b     vs M2:      dlnL = {dlnL_M3b_M2:+.2f} (2*dlnL={2*dlnL_M3b_M2:.2f}, p={stats.chi2.sf(2*dlnL_M3b_M2,3):.3e})")
print(f"    M3a     vs M4:      dlnL = {dlnL_M3a_M4:+.2f} (same k=5 -> dAIC=dBIC={-2*dlnL_M3a_M4:+.2f})")
print(f"    M3a     vs M3b_DGP: dlnL = {dlnL_M3a_DGP:+.2f} (same k=5 -> dAIC=dBIC={-2*dlnL_M3a_DGP:+.2f})")
print(f"    M3b     vs M3b_DGP: dlnL = {dlnL_M3b_DGP:+.2f} (extra k=+1 -> dBIC={np.log(32) - 2*dlnL_M3b_DGP:+.2f}; decoupling alpha!=delta unnecessary inside power law)")
assert dlnL_M3a_M0 > 75.0 and dlnL_M3a_M2 > 13.0 and dlnL_M3a_M4 > 7.5 and dlnL_DGP_M2 > 11.0
assert dBF_M3a_M2 > 4.0 and dBF_DGP_M2 > 5.0

# Exact 1D profile likelihood over delta in M3a
print("\n  Exact 1D profile likelihood over delta in M3a (unclipped log_kap in [-2.0, 0.8]):")
DELTA_PROF_PTS = [
    (0.20, -0.137),
    (0.60,  0.005),
    (1.00,  0.136),
    (1.30,  0.103),
    (1.60,  0.223),
    (1.80,  0.205),
    (1.95,  0.203),
    (2.10,  0.257),
    (2.26,  0.355),
    (2.40,  0.504),
    (2.55,  0.656),
]
prof_rows = []
for df, lk_opt in DELTA_PROF_PTS:
    st_p = compute_state('M3a', [lk_opt, df])
    bx_p, det_p = opt_birth(st_p, OBS_MAIN, True)
    if df in (0.20, 1.00, 2.26):
        for dlk in (-0.12, 0.12):
            _, d_chk = opt_birth(compute_state('M3a', [lk_opt + dlk, df]), OBS_MAIN, True)
            assert d_chk["log_post"] <= det_p["log_post"] + 0.15, f"Profile log_kap not optimal at delta={df}"
    tau2_15 = (10.0**lk_opt) * 9.509e5 * (10.0**(-df)) / 1e3
    prof_rows.append((df, lk_opt, det_p["ll_joint"], det_p["log_post"], det_p["ll_P"], tau2_15, det_p["N_mag_gt12"]))
    print(f"    delta={df:4.2f}: log_kap={lk_opt:+.3f}, tau2(1e15)={tau2_15:5.1f} kyr | ll={det_p['ll_joint']:6.2f}, lpost={det_p['log_post']:6.2f}, P1+P2={det_p['ll_P']:6.2f} | N(>12)={det_p['N_mag_gt12']:.2f}")

d_arr  = np.array([r[0] for r in prof_rows])
lp_arr = np.array([r[3] for r in prof_rows])
lp_max = float(np.max(lp_arr))
d_fine = np.linspace(d_arr[0], d_arr[-1], 600)
lp_f   = np.interp(d_fine, d_arr, lp_arr)
ci68   = d_fine[lp_f >= lp_max - 0.5]
ci95   = d_fine[lp_f >= lp_max - 1.92]
d2_d02 = 2.0 * (lp_max - lp_arr[0])
d2_d10 = 2.0 * (lp_max - lp_arr[2])
print(f"  ==> M3a profile delta: peak={d_fine[np.argmax(lp_f)]:.2f}, 68% CI=[{ci68[0]:.2f}, {ci68[-1]:.2f}], 95% CI=[{ci95[0]:.2f}, {ci95[-1]:.2f}]")
print(f"  ==> Reject unclipped delta=0.2 (pure pasta speedup): 2*dlpost={d2_d02:.2f} (p={stats.chi2.sf(d2_d02, 1):.3e})")
print(f"  ==> Reject delta=1.0 (linear Hall scaling):          2*dlpost={d2_d10:.2f} (p={stats.chi2.sf(d2_d10, 1):.3e})")
assert d2_d02 > 18.0 and d2_d10 > 12.0 and ci95[0] > 1.80

# Colpi+00 (alpha=delta=1.0) & Dall'Osso+12 (alpha=delta in [1.5, 1.8]) single-exponent profile + delta=0 benchmarks
print("\n  Colpi+00 / Dall'Osso+12 single-exponent (delta=alpha) profile & delta=0 published benchmarks:")
DGP_PROFILE = [
    ("Colpi+00 Avenue C (delta=alpha=1.00)",  1.00, 4.849),
    ("Dall'Osso+12 law  (delta=alpha=1.25)",  1.25, 4.907),
    ("Dall'Osso+12 low  (delta=alpha=1.50)",  1.50, 4.870),
    ("Dall'Osso+12 mid  (delta=alpha=1.65)",  1.65, 4.841),
    ("Dall'Osso+12 MLE  (delta=alpha=1.745)", 1.745,4.830),
    ("Dall'Osso+12 high (delta=alpha=1.80)",  1.80, 4.822),
    ("Dall'Osso+12 edge (delta=alpha=1.90)",  1.90, 4.813),
]
dgp_lposts = {}
for lbl_d, al_v, lt_v in DGP_PROFILE:
    st_a = compute_state('M3b_DGP', [lt_v, al_v])
    _, da = opt_birth(st_a, OBS_MAIN, True)
    tau15_k = (10.0**lt_v) * (10.0**(-al_v)) / 1e3
    dgp_lposts[al_v] = da["log_post"]
    print(f"    {lbl_d:42s}: tau(1e15)={tau15_k:4.2f} kyr | ll={da['ll_joint']:6.2f}, lpost={da['log_post']:6.2f}, P1+P2={da['ll_P']:6.2f} | N(>12)={da['N_mag_gt12']:4.2f}, N(>20)={da['N_mag_gt20']:.4f}")
d2_colpi = 2.0 * (dgp_lposts[1.745] - dgp_lposts[1.00])
print(f"  ==> Dall'Osso+12 MLE (alpha=1.745) vs Colpi+00 Avenue C (alpha=1.00): 2*dlpost={d2_colpi:.2f} (p={stats.chi2.sf(d2_colpi, 1):.3e})")
assert d2_colpi > 7.0

print("\n  Decoupled M3b & published B0-independent (delta=0) benchmarks (Beniamini+19, Sautron+25):")
for lbl_a, al_v, lt_v, dl_v in [
    ("Beniamini+19 (delta=0, tau=10kyr, alpha=-0.9)", -0.90, 4.000, 0.000),
    ("Sautron+25   (delta=0, tau=18kyr, alpha=+1.9)",  1.90, 4.253, 0.000),
    ("M3b (delta=2.08, alpha=-0.90)",                 -0.90, 5.660, 2.080),
    ("M3b (delta=2.00, alpha= 0.00)",                  0.00, 5.380, 2.000),
    ("M3b (delta=2.09, alpha=+0.71 ridge)",            0.713,5.313, 2.091),
    ("M3b (delta=1.68, alpha=+1.80 global opt)",       1.798,4.775, 1.684),
]:
    st_a = compute_state('M3b', [lt_v, dl_v, al_v])
    _, da = opt_birth(st_a, OBS_MAIN, True)
    print(f"    {lbl_a:46s}: ll={da['ll_joint']:6.2f}, lpost={da['log_post']:6.2f}, P1+P2={da['ll_P']:6.2f}, N(>12)={da['N_mag_gt12']:5.2f}, XMM(>20)={100*da['xmm_f_gt20']:4.1f}%")

# ============================================================================
# PART 4: EXACT 16-CORNER 4-FACTOR COUNTERFACTUAL SHAPLEY DECOMPOSITION
# ============================================================================
print("\n========================================================================")
print("PART 4: EXACT 4-FACTOR COUNTERFACTUAL SHAPLEY DECOMPOSITION")
print("========================================================================")

def run_shapley_4(mk, label):
    bx, dp, _, _, _, _, _ = FITS[mk]
    mu_B2, sig_B2, w_B = bx
    lb0 = BANK["logB0"]; b0 = BANK["B0"]; ag = BANK["age"]
    p0  = BANK["P0"]; chi0 = BANK["chi0"]; d_s = BANK["d"]; nh_s = BANK["nh"]
    p_t = w_B * BANK["p_comp1"] + (1.0 - w_B) * stats.norm.pdf(lb0, mu_B2, sig_B2)
    w_star = BANK["w_sp"] * (p_t / BANK["q_B0"])

    if mk == 'M3a':
        B_func = B_m3a_factory(dp[0], dp[1])
    elif mk == 'M3b_DGP':
        tau14 = 10.0**dp[0]; alpha = dp[1]
        B_func = lambda b, t: B_powerlaw(b, t, tau14 * (b / 1e14)**(-alpha), alpha)
    else:
        tau14 = 10.0**dp[0]; delta = dp[1]; alpha = dp[2]
        B_func = lambda b, t: B_powerlaw(b, t, tau14 * (b / 1e14)**(-delta), alpha)

    s0   = np.sin(chi0)
    P_b0 = np.sqrt(p0**2 + 2.0 * BETA_FF_BSK24 * (b0**2) * (ag * YR_S) * (1.0 + s0**2))
    P_b1, Pdot_b1, _, B_dec = evolve_spin_exact(b0, p0, chi0, ag, B_func)

    t_nodes = ag[:, None] * _TF24[None, :]
    int_B2  = ag * YR_S * np.sum((B_func(b0[:, None], t_nodes)**2) * _DF24[None, :], axis=1)
    P_noal  = np.sqrt(p0**2 + 2.0 * BETA_FF_BSK24 * int_B2 * (1.0 + s0**2))

    B0_grid = np.array([1e14, 3e14, 5e14, 1e15, 2e15, 5e15, 1e16])
    Pinf_60, _, _, _ = evolve_spin_exact(B0_grid, np.full_like(B0_grid, 0.5), np.full_like(B0_grid, np.pi/3),
                                         np.full_like(B0_grid, 2.5e6), B_func)
    Pinf_90, _, _, _ = evolve_spin_exact(B0_grid, np.full_like(B0_grid, 0.5), np.full_like(B0_grid, np.pi/2 - 1e-4),
                                         np.full_like(B0_grid, 2.5e6), B_func)

    dt_fd = BANK["dt_fd"]
    dB_m  = np.abs(B_func(b0, ag + dt_fd) - B_func(b0, np.maximum(0.0, ag - dt_fd))) / (2.0 * dt_fd * YR_S)
    Edot_m = np.maximum(B_dec * dB_m, 1e10)
    B_rat  = np.clip(B_dec / np.maximum(BANK["B_vig"], 1e10), 0.0, 10.0)
    Lth_q1 = np.minimum(BANK["L_sat"], BANK["L_cool"] + BANK["Lheat_vig"] * (B_rat**2))
    E_rat  = np.clip(Edot_m / BANK["Edot_vig"], 1e-6, 1e4)
    Rf_r1  = np.where(B_dec < 5e12, 0.0, BANK["Rfail_vig"] * (E_rat**0.62) * (B_rat**0.71))

    Lth_q0 = np.where(ag <= 1e6, BANK["Lth_1kyr"], 1e25)
    Rf_r0  = np.where(ag <= 1e6, BANK["Rfail_1kyr"], 0.0)

    Sx_q0 = compute_Sx_abs(Lth_q0, b0,    d_s, nh_s)
    Sx_q1 = compute_Sx_abs(Lth_q1, B_dec, d_s, nh_s)
    pp0 = stats.norm.cdf((np.log10(np.maximum(Sx_q0, 1e-30)) + 12.0) / 0.5)
    pd0 = stats.norm.cdf((np.log10(np.maximum(Sx_q0, 1e-30)) + 14.0) / 0.5)
    pp1 = stats.norm.cdf((np.log10(np.maximum(Sx_q1, 1e-30)) + 12.0) / 0.5)
    pd1 = stats.norm.cdf((np.log10(np.maximum(Sx_q1, 1e-30)) + 14.0) / 0.5)

    conv_B   = np.sqrt(BETA_FF_BSK24 / BETA_CANON_BP)
    log_Edet = np.log10(4.0 * np.pi * (d_s * KPC_CM)**2 * F_GBM_BASE)
    mu_E1 = MU_E14_GBM + ETA_B_GBM * np.log10(np.maximum(B_dec * conv_B, 1e11) / 1e14)
    ptr1  = F_COV_BASE * stats.norm.sf((log_Edet - mu_E1) / SIG_E_GBM)
    mu_E0 = MU_E14_GBM + ETA_B_GBM * np.log10(np.maximum(b0 * conv_B, 1e11) / 1e14)
    ptr0  = F_COV_BASE * stats.norm.sf((log_Edet - mu_E0) / SIG_E_GBM)

    corners = {}
    for sb in (0, 1):
        Pc = P_b1 if sb else P_b0
        is_xd = (d_s < 0.7) & (ag > 1e5) & (B_dec < 2e14) & (Pc > 1.0)
        is_m  = (~is_xd) & (b0 > 5e13) & (Pc >= 0.2)
        for sr in (0, 1):
            Rf = Rf_r1 if sr else Rf_r0
            for ss in (0, 1):
                ptr = (ptr1 if sr else ptr0) if ss else 1.0
                pb  = 1.0 - np.exp(-Rf * 30.0 * ptr)
                for sq in (0, 1):
                    pp = pp1 if sq else pp0
                    pd = pd1 if sq else pd0
                    wm = np.where(is_m, w_star * (1.0 - (1.0 - pp) * (1.0 - pb * pd)), 0.0)
                    corners[(sb, sr, ss, sq)] = (
                        float(np.sum(wm)),
                        float(np.sum(wm[Pc > 12.0])),
                        float(np.sum(wm[Pc > 15.0])),
                        float(np.sum(wm[Pc > 20.0])),
                    )

    pb_full = 1.0 - np.exp(-Rf_r1 * 30.0 * ptr1)
    pdet_f  = 1.0 - (1.0 - pp1) * (1.0 - pb_full * pd1)
    is_m_na = (~((d_s < 0.7) & (ag > 1e5) & (B_dec < 2e14) & (P_noal > 1.0))) & (b0 > 5e13) & (P_noal >= 0.2)
    n12_na  = float(np.sum(np.where(is_m_na, w_star * pdet_f, 0.0)[P_noal > 12.0]))

    def shapley_4(vdict):
        v0 = vdict[(0,0,0,0)]
        V  = {k: -np.log(max(vdict[k], 1e-12) / max(v0, 1e-12)) for k in vdict}
        phi = np.zeros(4)
        wts = {0: 0.25, 1: 1.0/12.0, 2: 1.0/12.0, 3: 0.25}
        for i in range(4):
            for k in vdict:
                if k[i] == 0:
                    kn = list(k); kn[i] = 1; kn = tuple(kn)
                    phi[i] += wts[sum(k)] * (V[kn] - V[k])
        tot = V[(1,1,1,1)]
        assert abs(np.sum(phi) - tot) < 1e-11
        return tot, phi, 100.0 * phi / tot

    print(f"\n  [{label}] Kinematic P(2.5 Myr, B0) [60 deg / 90 deg]:")
    print("    " + " | ".join(f"{b:.0e}:{p6:.2f}/{p9:.2f}s" for b, p6, p9 in zip(B0_grid, Pinf_60, Pinf_90)))
    if mk == 'M3a':
        assert np.max(Pinf_90) < 17.0 and corners[(1,0,0,0)][3] == 0.0 and corners[(1,1,1,1)][3] == 0.0
    else:
        assert corners[(1,1,1,1)][3] < 0.01

    for k in [(0,0,0,0), (1,0,0,0), (0,1,1,1), (1,1,0,1), (1,1,1,1)]:
        nt, n12, n15, n20 = corners[k]
        print(f"    Corner {k}: N_tot={nt:7.2f}, N(>12s)={n12:7.3f} (f={100*n12/nt:5.2f}%), N(>15s)={n15:8.4f}, N(>20s)={n20:7.4f}")

    tot_f, phi_f, pct_f = shapley_4({k: corners[k][1] / corners[k][0] for k in corners})
    tot_n, phi_n, pct_n = shapley_4({k: corners[k][1] for k in corners})
    tot_15, phi_15, pct_15 = shapley_4({k: corners[k][2] for k in corners})
    print(f"    Shapley SHAPE f(P>12s) [tot={np.exp(tot_f):5.1f}x, dln={tot_f:.2f}]: Braking={pct_f[0]:5.1f}% ({np.exp(phi_f[0]):5.2f}x) | BurstFade={pct_f[1]:4.1f}% ({np.exp(phi_f[1]):4.2f}x) | GBM/BAT={pct_f[2]:+5.1f}% ({np.exp(phi_f[2]):4.2f}x) | ThermCool={pct_f[3]:4.1f}% ({np.exp(phi_f[3]):4.2f}x)")
    print(f"    Shapley COUNT N(P>12s) [tot={np.exp(tot_n):7.1f}x, dln={tot_n:.2f}]: Braking={pct_n[0]:5.1f}% ({np.exp(phi_n[0]):5.2f}x) | BurstFade={pct_n[1]:4.1f}% ({np.exp(phi_n[1]):4.2f}x) | GBM/BAT={pct_n[2]:+5.1f}% ({np.exp(phi_n[2]):4.2f}x) | ThermCool={pct_n[3]:4.1f}% ({np.exp(phi_n[3]):5.1f}x)")
    print(f"    Shapley COUNT N(P>15s) [tot={np.exp(tot_15):9.1f}x, dln={tot_15:.2f}]: Braking={pct_15[0]:5.1f}% ({np.exp(phi_15[0]):6.1f}x) | BurstFade={pct_15[1]:4.1f}% ({np.exp(phi_15[1]):4.2f}x) | GBM/BAT={pct_15[2]:+5.1f}% ({np.exp(phi_15[2]):4.2f}x) | ThermCool={pct_15[3]:4.1f}% ({np.exp(phi_15[3]):5.1f}x)")
    print(f"    Alignment-only share at (1,1,1,1): N(>12s) no-align={n12_na:.3f} -> with-align={corners[(1,1,1,1)][1]:.3f} ({n12_na/corners[(1,1,1,1)][1]:.2f}x)")
    assert 40.0 <= pct_f[0] <= 75.0 and abs(np.sum(pct_f) - 100.0) < 1e-9

    is_m1 = (~((d_s < 0.7) & (ag > 1e5) & (B_dec < 2e14) & (P_b1 > 1.0))) & (b0 > 5e13) & (P_b1 >= 0.2)
    Bp_o1 = 6.4e19 * np.sqrt(P_b1 * Pdot_b1)
    wTn = np.where(is_m1, w_star * (1.0 - pp1) * (1.0 - np.exp(-Rf_r1 * 30.0)) * pd1, 0.0)
    wTg = np.where(is_m1, w_star * (1.0 - pp1) * (1.0 - np.exp(-Rf_r1 * 30.0 * ptr1)) * pd1, 0.0)
    log_Esub = np.log10(4.0 * np.pi * (d_s * KPC_CM)**2 * 1.0e-8)
    ptr_sub  = F_COV_BASE * stats.norm.sf((log_Esub - mu_E1) / SIG_E_GBM)
    wTs = np.where(is_m1, w_star * (1.0 - pp1) * (1.0 - np.exp(-Rf_r1 * 30.0 * ptr_sub)) * pd1, 0.0)
    lowB = Bp_o1 < 1.0e14; hiB = Bp_o1 >= 3.0e14
    print(f"    GBM/BAT transient suppression: low-B (<1e14 G) {wTn[lowB].sum()/max(wTg[lowB].sum(),1e-9):.2f}x vs hi-B (>=3e14 G) {wTn[hiB].sum()/max(wTg[hiB].sum(),1e-9):.2f}x")
    print(f"    Perera+26 sub-threshold (F=1e-8 vs 5.33e-8): N_T = {wTg.sum():.2f} -> {wTs.sum():.2f} (+{wTs.sum()-wTg.sum():.2f} new transients; P>12s: {wTg[P_b1>12].sum():.2f} -> {wTs[P_b1>12].sum():.2f})")

run_shapley_4('M3a',     "M3a Best-Fit (B0-Dep Pasta, delta=2.264)")
run_shapley_4('M3b_DGP', "M3b_DGP Best-Fit (Dall'Osso+12, delta=alpha=1.745)")
run_shapley_4('M3b',     "M3b Best-Fit (Decoupled PL, delta=1.684, alpha=1.798)")

# ============================================================================
# PART 5: POSTERIOR PREDICTIVE CHECKS (KS & 10,000-TRIAL P_max DISTRIBUTIONS)
# ============================================================================
print("\n========================================================================")
print("PART 5: POSTERIOR PREDICTIVE GOODNESS-OF-FIT (KS & 10,000-TRIAL P_max)")
print("========================================================================")
obs_P_mag = np.array([m[1] for m in GAL_MAGNETARS])
obs_P_xd  = np.array([x[1] for x in XDINS_CATALOG])
P_XD_OBS_MAX = float(np.max(obs_P_xd))  # 12.757 s (eRASSU J131716.9-402647)
rng_ppc   = np.random.default_rng(777)

ppc_res = {}
for mk in ('M1', 'M2', 'M4', 'M3b_DGP', 'M3b', 'M3a'):
    bx, _, _, st, _, _, _ = FITS[mk]
    p_t   = bx[2]*BANK["p_comp1"] + (1.0 - bx[2])*stats.norm.pdf(BANK["logB0"], bx[0], bx[1])
    w_mag = (st["m_P1"] + st["m_T"]) * p_t
    w_xd  = st["m_P2"] * p_t
    P     = st["P"]
    ord_p = np.argsort(P); Po = P[ord_p]
    cdf_m = np.cumsum(w_mag[ord_p]) / np.sum(w_mag)
    cdf_x = np.cumsum(w_xd[ord_p])  / np.sum(w_xd)
    ks_m, p_ksm = stats.kstest(obs_P_mag, lambda x: np.interp(x, Po, cdf_m))
    ks_x, p_ksx = stats.kstest(obs_P_xd,  lambda x: np.interp(x, Po, cdf_x))
    pm = rng_ppc.choice(P, size=(10000, 24), p=w_mag/np.sum(w_mag)).max(axis=1)
    px = rng_ppc.choice(P, size=(10000, 8),  p=w_xd/np.sum(w_xd)).max(axis=1)
    ppc_res[mk] = (p_ksm, float(np.median(pm)), float(np.mean(pm <= 12.0)), float(np.median(px)), float(np.mean(px <= P_XD_OBS_MAX)))
    print(f"  {mk:7s}: KS_mag D={ks_m:.3f} (p={p_ksm:.3f}), KS_XDINS D={ks_x:.3f} (p={p_ksx:.3f}) | "
          f"P_max(24 mag)={np.median(pm):5.2f}s [5-95%: {np.percentile(pm,5):4.1f}-{np.percentile(pm,95):5.1f}s], P(<=12s)={100*np.mean(pm<=12):4.1f}% | "
          f"P_max(8 XD)={np.median(px):5.2f}s, P(<=12.76s)={100*np.mean(px<=P_XD_OBS_MAX):4.1f}%, P(<=12s)={100*np.mean(px<=12):4.1f}%")
assert ppc_res['M1'][2] < 0.005 and ppc_res['M2'][2] < 0.005 and ppc_res['M4'][2] < 0.03
assert ppc_res['M3a'][2] > 0.45 and ppc_res['M3b_DGP'][2] > 0.30 and ppc_res['M3a'][0] > 0.15 and ppc_res['M3b_DGP'][0] > 0.50

# ============================================================================
# PART 6: SYSTEMATICS & ROBUSTNESS SUITE (10 VARIANTS)
# ============================================================================
print("\n========================================================================")
print("PART 6: SYSTEMATICS & ROBUSTNESS MATRIX (M2 vs M3a ACROSS 10 VARIANTS)")
print("========================================================================")
ROBUST_CASES = [
    ("Alternate Pdot epochs (OBS_ALT)",       OBS_ALT,     F_GBM_BASE, F_COV_BASE, ETA_B_GBM, BETA_FF_BSK24, [0.31, 2.22]),
    ("Sub-threshold GBM+BAT (F=1e-8)",        OBS_MAIN,    1.0e-8,     F_COV_BASE, ETA_B_GBM, BETA_FF_BSK24, [0.36, 2.28]),
    ("Lower GBM floor (F=4e-8)",              OBS_MAIN,    4.0e-8,     F_COV_BASE, ETA_B_GBM, BETA_FF_BSK24, [0.35, 2.26]),
    ("Higher GBM floor (F=7e-8)",             OBS_MAIN,    7.0e-8,     F_COV_BASE, ETA_B_GBM, BETA_FF_BSK24, [0.36, 2.28]),
    ("Low coverage (f_cov=0.45)",             OBS_MAIN,    F_GBM_BASE, 0.45,       ETA_B_GBM, BETA_FF_BSK24, [0.34, 2.25]),
    ("High coverage (f_cov=0.80)",            OBS_MAIN,    F_GBM_BASE, 0.80,       ETA_B_GBM, BETA_FF_BSK24, [0.36, 2.28]),
    ("Steeper burst law (eta_B=1.40)",        OBS_MAIN,    F_GBM_BASE, F_COV_BASE, 1.40,      BETA_FF_BSK24, [0.37, 2.28]),
    ("Canonical EOS (R=10km, I=1e45)",        OBS_MAIN,    F_GBM_BASE, F_COV_BASE, ETA_B_GBM, BETA_FF_CANON, [0.81, 2.14]),
    ("Extended catalog (+LMC/SMC +2 RPPs)",   OBS_EXTRA,   F_GBM_BASE, F_COV_BASE, ETA_B_GBM, BETA_FF_BSK24, [0.38, 2.29]),
    ("3 burst-SGRs excluded from P1 (6+8+18)",OBS_NOBT_P1, F_GBM_BASE, F_COV_BASE, ETA_B_GBM, BETA_FF_BSK24, [0.352, 2.264]),
]
for cname, obs_c, f_tr, f_cv, et_b, b_ff, dp3 in ROBUST_CASES:
    kw = dict(F_trig=f_tr, f_cov=f_cv, eta_B=et_b, beta_ff=b_ff)
    st2 = compute_state('M2',  [],  **kw)
    st3 = compute_state('M3a', dp3, **kw)
    _, d2 = opt_birth(st2, obs_c, use_radio_prior=True)
    _, d3 = opt_birth(st3, obs_c, use_radio_prior=True)
    tau2_15 = (10.0**dp3[0]) * 9.509e5 * (10.0**(-dp3[1])) / 1e3
    dlnL = d3["ll_joint"] - d2["ll_joint"]
    print(f"  {cname:38s}: M2 ll={d2['ll_joint']:6.2f} (N>12={d2['N_mag_gt12']:4.2f}) | M3a ll={d3['ll_joint']:6.2f} (dlnL={dlnL:+5.2f}, P1+P2={d3['ll_P']-d2['ll_P']:+5.2f}, delta={dp3[1]:.2f}, tau2_15={tau2_15:4.1f}kyr, N>12={d3['N_mag_gt12']:.2f})")
    assert dlnL > 10.0 and d3["N_mag_gt12"] < 1.2

# Also verify M3b_DGP on OBS_NOBT_P1
_, d_dgp_nobt = opt_birth(FITS['M3b_DGP'][3], OBS_NOBT_P1, use_radio_prior=True)
_, d_m2_nobt  = opt_birth(st_M2, OBS_NOBT_P1, use_radio_prior=True)
print(f"  {'3 burst-SGRs excluded (M3b_DGP vs M2)':38s}: M2 ll={d_m2_nobt['ll_joint']:6.2f} | M3b_DGP ll={d_dgp_nobt['ll_joint']:6.2f} (dlnL={d_dgp_nobt['ll_joint']-d_m2_nobt['ll_joint']:+5.2f}, P1+P2={d_dgp_nobt['ll_P']-d_m2_nobt['ll_P']:+5.2f}, N>12={d_dgp_nobt['N_mag_gt12']:.2f})")
assert d_dgp_nobt["ll_joint"] - d_m2_nobt["ll_joint"] > 10.0

print("\n========================================================================")
print(f"ALL ASSERTIONS PASSED SUCCESSFULLY in {time.time() - T_GLOBAL_START:.2f} s")
print("========================================================================")
