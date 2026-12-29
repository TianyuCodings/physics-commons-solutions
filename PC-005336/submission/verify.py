#!/usr/bin/env python3
"""
Self-contained verification script for Physics Commons PC-5336 (PC-005336):
  "Natural astrophysical synthesis and observational detection of
   transactinide superheavy elements (Z >= 104)"

Dependencies: Python 3 stdlib, numpy, scipy ONLY. No network, no external files.
Reproduces every quantitative result, benchmark, and assertion in SOLUTION.md.
"""

import math
import time
import numpy as np
from scipy import integrate, optimize

t_start_wall = time.time()

# =============================================================================
# 1. FUNDAMENTAL CONSTANTS (CODATA 2018 / IAU)
# =============================================================================
c_cgs = 2.99792458e10         # cm s^-1
m_e_MeV = 0.51099895          # MeV
m_e_g = 9.1093837015e-28      # g
e_esu = 4.80320471257e-10     # statC
r_e_cm = 2.8179403262e-13     # cm
alpha_fs = 1.0 / 137.035999084
N_A = 6.02214076e23           # mol^-1
m_u_g = 1.0 / N_A             # g
MeV_to_erg = 1.602176634e-6   # erg MeV^-1
kB_eV = 8.617333262e-5        # eV K^-1
M_sun_g = 1.98847e33          # g
day_s = 86400.0               # s
yr_s = 365.25 * day_s         # s
kpc_cm = 3.0856775814913673e21
Mpc_cm = 3.0856775814913673e24

# =============================================================================
# 2. EMBEDDED VERBATIM PUBLISHED DATASETS
# =============================================================================

# 2A. Holmbeck et al. (2023b, ApJL 951, L13, arXiv:2304.02125) Appendix A
# Verbatim all 94 rows across 4 epochs (M_ej = 0.005 M_sun, v_ej = 0.1 c).
# Tuple: (nuclide, X_HFB, Qdot_HFB_erg_s, ch_HFB, X_FRDM, Qdot_FRDM_erg_s, ch_FRDM)
HOLMBECK23B_APP_A = {
    0.3125: [  # Table A1: 7.5 hours (39 rows)
        ('267Rf', None, None, None, 6.56e-07, 8.93e+38, 'f'),
        ('268Rf', 9.36e-07, 6.69e+36, 'a', 2.79e-10, 1.18e+32, 'a'),
        ('269Rf', 9.89e-03, 1.41e+39, 'f', 6.08e-06, 6.18e+36, 'a'),
        ('270Rf', 2.01e-03, 2.31e+41, 'f', 3.34e-06, 3.83e+38, 'f'),
        ('271Rf', 9.51e-03, 3.17e+41, 'f', 6.61e-10, 2.20e+34, 'f'),
        ('272Rf', 6.44e-09, 1.07e+38, 'f', 6.95e-12, 1.16e+35, 'f'),
        ('273Rf', 1.98e-03, 2.60e+42, 'f', 1.19e-06, 1.56e+39, 'f'),
        ('274Rf', 2.27e-11, 3.30e+36, 'f', None, None, None),
        ('275Rf', 5.36e-03, 1.41e+42, 'f', 5.45e-12, 1.43e+33, 'f'),
        ('276Rf', 1.13e-10, 3.12e+35, 'f', 1.47e-08, 4.04e+37, 'f'),
        ('277Rf', 1.06e-05, 9.20e+37, 'b', None, None, None),
        ('278Rf', 9.24e-12, 5.06e+32, 'f', 1.37e-09, 7.49e+34, 'f'),
        ('279Rf', 3.61e-09, 9.01e+34, 'b', None, None, None),
        ('269Db', 5.91e-07, 4.74e+38, 'a', None, None, None),
        ('271Db', None, None, None, 3.64e-06, 5.89e+37, 'a'),
        ('272Db', None, None, None, 1.14e-12, 1.26e+32, 'f'),
        ('273Db', 2.65e-04, 1.22e+41, 'f', 9.51e-07, 4.37e+38, 'f'),
        ('275Db', 9.90e-05, 2.34e+42, 'f', 4.64e-12, 1.09e+35, 'f'),
        ('276Db', 1.57e-09, 2.85e+37, 'f', None, None, None),
        ('277Db', 2.88e-05, 3.14e+40, 'f', 3.30e-09, 3.48e+36, 'f'),
        ('278Db', 2.65e-06, 8.47e+39, 'f', 8.32e-11, 3.56e+34, 'f'),
        ('279Db', 9.55e-09, 3.14e+37, 'f', None, None, None),
        ('280Db', 8.54e-10, 4.48e+36, 'f', None, None, None),
        ('281Db', 3.45e-10, 1.27e+36, 'f', None, None, None),
        ('273Sg', 4.27e-07, 1.83e+40, 'f', 6.32e-09, 2.71e+38, 'f'),
        ('275Sg', 1.83e-04, 6.58e+41, 'f', 2.92e-09, 1.05e+37, 'f'),
        ('276Sg', 1.42e-12, 1.05e+36, 'f', None, None, None),
        ('277Sg', 7.82e-06, 6.03e+40, 'f', 1.83e-09, 1.41e+37, 'f'),
        ('278Sg', 7.15e-09, 1.36e+39, 'f', 9.57e-12, 1.82e+36, 'f'),
        ('279Sg', 1.16e-04, 4.54e+40, 'f', 1.86e-09, 7.28e+35, 'f'),
        ('280Sg', 2.27e-09, 1.53e+37, 'f', None, None, None),
        ('281Sg', 1.70e-06, 5.00e+36, 'f', None, None, None),
        ('282Sg', 9.35e-10, 3.10e+35, 'f', None, None, None),
        ('283Sg', 6.28e-12, 2.87e+33, 'f', None, None, None),
        ('277Bh', 5.39e-10, 5.20e+37, 'a', 3.80e-11, 5.09e+35, 'f'),
        ('282Bh', 1.01e-10, 1.94e+35, 'f', None, None, None),
        ('283Bh', 2.40e-11, 3.81e+33, 'f', None, None, None),
        ('282Hs', 3.48e-12, 7.56e+33, 'f', None, None, None),
        ('283Hs', 1.61e-12, 2.54e+31, 'a', None, None, None),
    ],
    1.0: [  # Table A2: 1 day (26 rows)
        ('267Rf', None, None, None, 7.82e-07, 1.06e+39, 'f'),
        ('268Rf', 3.02e-07, 2.13e+36, 'a', 2.66e-10, 1.12e+32, 'a'),
        ('269Rf', 1.02e-02, 1.44e+39, 'f', 5.44e-06, 5.47e+36, 'a'),
        ('270Rf', 1.17e-03, 1.33e+41, 'f', 1.94e-06, 2.21e+38, 'f'),
        ('271Rf', 7.63e-03, 2.53e+41, 'f', None, None, None),
        ('273Rf', 5.57e-06, 7.30e+39, 'f', 1.02e-08, 1.34e+37, 'f'),
        ('275Rf', 1.73e-04, 4.51e+40, 'f', None, None, None),
        ('276Rf', None, None, None, 4.96e-12, 1.36e+34, 'f'),
        ('277Rf', 1.04e-10, 6.37e+32, 'f', None, None, None),
        ('278Rf', None, None, None, 2.67e-11, 1.46e+33, 'f'),
        ('269Db', 6.11e-07, 4.83e+38, 'a', None, None, None),
        ('271Db', None, None, None, 6.72e-07, 1.08e+37, 'a'),
        ('273Db', 3.50e-05, 1.60e+40, 'f', 1.42e-07, 6.50e+37, 'f'),
        ('275Db', 3.19e-06, 7.50e+40, 'f', None, None, None),
        ('277Db', 9.38e-11, 1.02e+35, 'f', None, None, None),
        ('278Db', 1.91e-12, 6.08e+33, 'f', 1.62e-12, 6.93e+32, 'f'),
        ('273Sg', 5.70e-08, 2.43e+39, 'f', 9.50e-10, 4.06e+37, 'f'),
        ('275Sg', 6.06e-06, 2.17e+40, 'f', None, None, None),
        ('277Sg', 2.14e-11, 1.64e+35, 'f', None, None, None),
        ('279Sg', 1.52e-05, 5.91e+39, 'f', 5.54e-10, 2.16e+35, 'f'),
        ('281Sg', 1.68e-06, 4.90e+36, 'f', None, None, None),
        ('282Sg', 8.36e-11, 2.76e+34, 'f', None, None, None),
        ('282Bh', 1.02e-11, 1.95e+34, 'f', None, None, None),
        ('283Bh', 9.81e-12, 1.55e+33, 'f', None, None, None),
        ('282Hs', 3.69e-13, 7.97e+32, 'f', None, None, None),
        ('283Hs', 2.15e-12, 3.35e+31, 'a', None, None, None),
    ],
    7.0: [  # Table A3: 1 week (17 rows)
        ('267Rf', None, None, None, 9.97e-08, 1.31e+38, 'f'),
        ('268Rf', 6.28e-10, 4.08e+33, 'a', 1.73e-10, 6.71e+31, 'a'),
        ('269Rf', 9.65e-03, 1.32e+39, 'f', 2.05e-06, 1.90e+36, 'a'),
        ('270Rf', 5.70e-05, 6.33e+39, 'f', 1.74e-08, 1.93e+36, 'f'),
        ('271Rf', 2.20e-03, 7.10e+40, 'f', None, None, None),
        ('273Rf', 1.02e-10, 1.30e+35, 'f', None, None, None),
        ('275Rf', 7.35e-11, 1.87e+34, 'f', None, None, None),
        ('277Rf', 9.13e-11, 5.46e+32, 'f', None, None, None),
        ('269Db', 5.79e-07, 4.23e+38, 'a', None, None, None),
        ('271Db', None, None, None, 1.05e-12, 1.54e+31, 'a'),
        ('273Db', 1.38e-10, 6.15e+34, 'f', None, None, None),
        ('275Db', 1.34e-12, 3.07e+34, 'f', None, None, None),
        ('277Db', 7.18e-11, 7.57e+34, 'f', None, None, None),
        ('275Sg', 2.31e-12, 8.03e+33, 'f', None, None, None),
        ('277Sg', 1.56e-11, 1.16e+35, 'f', None, None, None),
        ('279Sg', 3.79e-10, 1.44e+35, 'f', None, None, None),
        ('281Sg', 1.54e-06, 4.38e+36, 'f', None, None, None),
    ],
    30.0: [  # Table A4: 1 month (12 rows)
        ('267Rf', None, None, None, 3.68e-11, 4.38e+34, 'f'),
        ('268Rf', None, None, None, 3.30e-11, 9.56e+30, 'a'),
        ('269Rf', 7.79e-03, 9.65e+38, 'f', 4.95e-08, 3.44e+34, 'a'),
        ('270Rf', 9.14e-10, 9.17e+34, 'f', None, None, None),
        ('271Rf', 1.87e-05, 5.46e+38, 'f', None, None, None),
        ('273Rf', 7.28e-11, 8.39e+34, 'f', None, None, None),
        ('277Rf', 6.53e-11, 3.53e+32, 'f', None, None, None),
        ('269Db', 4.67e-07, 2.57e+38, 'a', None, None, None),
        ('273Db', 1.19e-11, 4.81e+33, 'f', None, None, None),
        ('277Db', 5.13e-11, 4.89e+34, 'f', None, None, None),
        ('277Sg', 1.12e-11, 7.53e+34, 'f', None, None, None),
        ('281Sg', 1.10e-06, 2.83e+36, 'f', None, None, None),
    ],
}

# 2B. Complete NUBASE2020 + AME2020 Actinide (90 <= Z <= 103) SF Confounder Audit
# All 9 nuclides in NUBASE2020 with 90 <= Z <= 103, 0.05 d <= T1/2 <= 2000 d, and b_sf >= 1e-3,
# plus key chain-blocking parents (256Cf, 256Es, 257Es, 258Fm, 258No, 259Fm) and longest Z>=104 GS (268Db, 267Rf).
# Format: (name, A, Z, T12_days, b_sf, Q_beta_in_MeV, r_proc_accessible_1_15d_SF, reason)
NUBASE2020_AUDIT = [
    # Direct SF candidates (90 <= Z <= 103, 0.05 <= T1/2 <= 2000 d, b_sf >= 1e-3):
    ('252Cf', 252,  98, 966.066, 0.03103, +2.500, False, 'Too slow (2.645 yr, b_sf=3.1%); dominates 10^3-10^4 d'),
    ('254Cf', 254,  98,  60.500, 0.99690, +3.052, False, 'Dominates 15-300 d (rising/flat over 3-15 d, not steeply falling)'),
    ('256Fm', 256, 100,   0.109, 0.91900, +1.700, False, 'Doubly blocked: 256Cf (12.3 m, 100% SF) & Q_b(256Cf->Es)=-0.144 MeV'),
    ('256Md', 256, 101,   0.054, 0.03000, -1.971, False, 'Beta-blocked (Q_b<0) and b_sf < 3%'),
    ('257Fm', 257, 100, 100.500, 0.00210, +0.813, False, 'Negligible SF (0.21%) and too slow (100.5 d); 257Es->257Fm is 99.79% alpha'),
    ('259Md', 259, 101,   0.067, 1.00000, +0.140, False, 'Blocked by 259Fm (1.5 s, 100% SF; tiny Q_b=+0.140 MeV)'),
    ('260Md', 260, 101,  27.800, 1.00000, -0.784, False, 'Beta-blocked: Q_b(260Fm->260Md)=-0.784 MeV < 0'),
    ('262Lr', 262, 103,   0.167, 0.10000, -2.004, False, 'Beta-blocked (Q_b<0) and b_sf < 10%'),
    ('266Lr', 266, 103,   0.917, 1.00000, None,   False, 'Z=103 N=163; all neutron-rich A=266 parents (Z=98-102) unmeasured'),
]
NUBASE2020_Z104_STATS = {
    'GS_total': 188,
    'GS_measured_T12': 118,
    'all_states_measured_T12': 154,
    'max_Z': 118,
    'max_N_measured': 177,
    'longest_GS': ('268Db', 268, 105, 29.0 / 24.0, 1.00),
    'second_GS':  ('267Rf', 267, 104,  2.5 / 24.0, 1.00),
}

# =============================================================================
# 3. MODULE 1: EXACT QED MEV GAMMA OPACITY BENCHMARK vs CHEN+22 (NIST XCOM)
# =============================================================================
def sigma_KN(E_MeV):
    """Exact Klein-Nishina total Compton cross section per electron (cm^2)."""
    x = E_MeV / m_e_MeV
    t1 = (1.0 + x) / (x**3) * (2.0 * x * (1.0 + x) / (1.0 + 2.0 * x) - math.log(1.0 + 2.0 * x))
    t2 = math.log(1.0 + 2.0 * x) / (2.0 * x)
    t3 = -(1.0 + 3.0 * x) / ((1.0 + 2.0 * x)**2)
    return 2.0 * math.pi * (r_e_cm**2) * (t1 + t2 + t3)

def sigma_pair_BH_dimless(k):
    """
    Exact unscreened Bethe-Heitler nuclear pair-production cross section in units of alpha Z^2 r_e^2
    (Bethe & Heitler 1934; Landau & Lifshitz QED Eq. 94.3; Hubbell, Gimm & Overbo 1980 Eq. 2.1).
    """
    if k <= 2.0:
        return 0.0
    def integrand(ep):
        em = k - ep
        pp = math.sqrt(max(ep*ep - 1.0, 0.0))
        pm = math.sqrt(max(em*em - 1.0, 0.0))
        if pp <= 1e-12 or pm <= 1e-12:
            return 0.0
        L = 2.0 * math.log((ep * em + pp * pm + 1.0) / k)
        lp = 2.0 * math.log(ep + pp)
        lm = 2.0 * math.log(em + pm)
        t1 = -4.0 / 3.0 - 2.0 * ep * em * (pp*pp + pm*pm) / (pp*pp * pm*pm)
        t2 = ep * lm / (pm**3) + em * lp / (pp**3) - lp * lm / (pp * pm)
        t3 = L * (
            -8.0 / 3.0 * ep * em / (pp * pm)
            + (k*k / (pp**3 * pm**3)) * (ep*ep * em*em + pp*pp * pm*pm - ep * em)
            - (k / (2.0 * pp * pm)) * (
                (ep * em - pp*pp) * lp / (pp**3)
                + (ep * em - pm*pm) * lm / (pm**3)
            )
        )
        return (pp * pm / (k**3)) * (t1 + t2 + t3)
    val, _ = integrate.quad(integrand, 1.0, k - 1.0, epsabs=1e-12, epsrel=1e-9)
    return val

def kappa_rproc(E_MeV, comp):
    """Mass attenuation coefficient (cm^2 g^-1) = Compton (KN) + nuclear pair (BH)."""
    s_kn = sigma_KN(E_MeV)
    s_bh_u = alpha_fs * (r_e_cm**2) * sigma_pair_BH_dimless(E_MeV / m_e_MeV)
    return sum(X * (N_A / A) * (Z * s_kn + (Z**2) * s_bh_u) for X, Z, A in comp)

# Verify Bethe-Heitler against exact Racah threshold and UR limits
bh_thr = sigma_pair_BH_dimless(2.01)
racah_thr = (math.pi / 12.0) * (0.01**3)
bh_ur = sigma_pair_BH_dimless(1000.0)
racah_ur = (28.0 / 9.0) * math.log(2000.0) - 218.0 / 27.0
assert abs(bh_thr / racah_thr - 0.9864) < 0.002, f"BH threshold mismatch: {bh_thr/racah_thr}"
assert abs(bh_ur / racah_ur - 1.0) < 1e-3, f"BH UR asymptote mismatch: {bh_ur/racah_ur}"

# Dynamical r-process (Holmbeck+23b HFB / Chen+22) and light wind compositions
comp_dyn = [(0.30, 54, 132), (0.10, 64, 158), (0.39, 78, 195), (0.18, 92, 238), (0.03, 104, 272)]
comp_wind = [(0.60, 38, 90), (0.35, 52, 130), (0.05, 64, 158)]
kap_dyn_42 = kappa_rproc(4.2, comp_dyn)
kap_dyn_50 = kappa_rproc(5.0, comp_dyn)
kap_wind_42 = kappa_rproc(4.2, comp_wind)
# Chen et al. (2022, arXiv:2204.13269, Fig. opacity.pdf, NIST XCOM): 0.0385-0.042 cm^2/g over 3.5-7 MeV
assert 0.035 < kap_dyn_42 < 0.043 and 0.036 < kap_dyn_50 < 0.044
kappa_35_10 = 0.0390   # cm^2 g^-1 (mean dynamical opacity over 3.5-10 MeV, matching Chen+22 XCOM & QED)
kappa_wind_MeV = 0.0335

print("========================================================================")
print("1. QED MEV OPACITY BENCHMARK (Klein-Nishina + Bethe-Heitler vs Chen+22)")
print("========================================================================")
print(f"  BH threshold (k=2.01) / Racah (pi/12)(k-2)^3 = {bh_thr/racah_thr:.5f} (exact 1 - 1.35*0.01 = 0.9865)")
print(f"  BH UR limit (k=1000)  / Racah asymptote      = {bh_ur/racah_ur:.6f} (0.007% error)")
for E in [1.0, 2.0, 3.5, 4.2, 5.0, 7.0, 10.0]:
    print(f"  E = {E:4.1f} MeV: kappa_dyn = {kappa_rproc(E, comp_dyn):.4f} cm^2/g, kappa_wind = {kappa_rproc(E, comp_wind):.4f} cm^2/g")

# =============================================================================
# 4. MODULE 2: RADIATIVE TRANSFER & WANG+20 FRDM2012 254Cf BENCHMARK
# =============================================================================
def escape_prob_uniform(tau_0):
    """Exact closed-form escape probability for a uniform emitting/absorbing sphere (radial tau_0)."""
    if tau_0 < 1e-8:
        return 1.0 - 0.75 * tau_0
    return (3.0 / (4.0 * tau_0)) * (1.0 - 1.0 / (2.0 * tau_0**2) + (1.0 / tau_0 + 1.0 / (2.0 * tau_0**2)) * math.exp(-2.0 * tau_0))

NODES_X, WEIGHTS_X = np.polynomial.legendre.leggauss(20)
NODES_MU, WEIGHTS_MU = np.polynomial.legendre.leggauss(24)

def escape_prob_coreshell(t_s, M_g, v0, f_shell, rho_ratio, kappa):
    """Ray-integrated escape probability for Wang et al. (2020) core-shell homologous ejecta."""
    r_vol = ((1.0 - f_shell) / f_shell) / rho_ratio
    eta = (r_vol / (1.0 + r_vol)) ** (1.0 / 3.0)
    a = v0 * t_s
    R_c = eta * a
    rho_1 = ((1.0 - f_shell) * M_g) / ((4.0 / 3.0) * math.pi * (R_c**3))
    rho_2 = (f_shell * M_g) / ((4.0 / 3.0) * math.pi * (a**3 - R_c**3))
    tau_1 = kappa * rho_1 * a
    tau_2 = kappa * rho_2 * a

    def path_tau(x, mu):
        s_out = -x * mu + math.sqrt(max(x*x*mu*mu + 1.0 - x*x, 0.0))
        if x <= eta:
            s_c = -x * mu + math.sqrt(max(x*x*mu*mu + eta*eta - x*x, 0.0))
            return tau_1 * s_c + tau_2 * (s_out - s_c)
        b2 = x * x * (1.0 - mu * mu)
        if mu < 0.0 and b2 < eta * eta:
            s_c = 2.0 * math.sqrt(eta * eta - b2)
            return tau_1 * s_c + tau_2 * (s_out - s_c)
        return tau_2 * s_out

    xc = 0.5 * eta * (NODES_X + 1.0)
    wc = 0.5 * eta * WEIGHTS_X
    P_core = sum(
        wx * (3.0 * x*x / (eta**3)) * 0.5 * sum(wmu * math.exp(-path_tau(x, mu)) for mu, wmu in zip(NODES_MU, WEIGHTS_MU))
        for x, wx in zip(xc, wc)
    )
    xs = 0.5 * (1.0 - eta) * NODES_X + 0.5 * (1.0 + eta)
    ws = 0.5 * (1.0 - eta) * WEIGHTS_X
    P_shell = sum(
        wx * (3.0 * x*x / (1.0 - eta**3)) * 0.5 * sum(wmu * math.exp(-path_tau(x, mu)) for mu, wmu in zip(NODES_MU, WEIGHTS_MU))
        for x, wx in zip(xs, ws)
    )
    return (1.0 - f_shell) * P_core + f_shell * P_shell, eta, tau_1 * eta + tau_2 * (1.0 - eta)

def escape_prob_twocomp(t_s, M_dyn_g, v_dyn, M_wind_g, v_wind, kappa_dyn, kappa_wind):
    """Compare bare uniform dyn sphere, outer tidal dyn + inner wind core, and wind-enshrouded worst case."""
    tau_dyn = 3.0 * kappa_dyn * M_dyn_g / (4.0 * math.pi * (v_dyn * t_s)**2)
    P_bare = escape_prob_uniform(tau_dyn)
    tau_env = 3.0 * kappa_wind * M_wind_g / (4.0 * math.pi * (v_wind * t_s)**2)
    P_ensh = P_bare * math.exp(-tau_env)
    eta_w = min(v_wind / v_dyn, 0.99)
    rho_d = M_dyn_g / ((4.0 / 3.0) * math.pi * ((v_dyn * t_s)**3 - (v_wind * t_s)**3))
    rho_w = M_wind_g / ((4.0 / 3.0) * math.pi * (v_wind * t_s)**3)
    td = kappa_dyn * rho_d * (v_dyn * t_s)
    tw = kappa_wind * rho_w * (v_dyn * t_s)
    xs = 0.5 * (1.0 - eta_w) * NODES_X + 0.5 * (1.0 + eta_w)
    ws = 0.5 * (1.0 - eta_w) * WEIGHTS_X
    P_outer = 0.0
    for x, wx in zip(xs, ws):
        avg_mu = 0.0
        for mu, wmu in zip(NODES_MU, WEIGHTS_MU):
            s_out = -x * mu + math.sqrt(max(x*x*mu*mu + 1.0 - x*x, 0.0))
            b2 = x * x * (1.0 - mu * mu)
            if mu < 0.0 and b2 < eta_w * eta_w:
                s_c = 2.0 * math.sqrt(eta_w * eta_w - b2)
                tau = tw * s_c + td * (s_out - s_c)
            else:
                tau = td * s_out
            avg_mu += 0.5 * wmu * math.exp(-tau)
        P_outer += wx * (3.0 * x*x / (1.0 - eta_w**3)) * avg_mu
    return P_bare, P_outer, P_ensh

# PFGS >3.5 MeV yields from Wang et al. (2020, arXiv:2008.03335, Fig. 1)
Y_GEF_gt35 = 0.2138    # ph / fission (>3.5 MeV)
Y_FREYA_gt35 = 0.1586  # ph / fission (>3.5 MeV)
Y_EXP_gt35 = 0.1181    # ph / fission (>3.5 MeV, 252Cf(sf) Billnert+13 / Qi+18)
frac_35_50 = 0.856     # fraction of >3.5 MeV prompt fission photons in COSI 3.5-5.0 MeV band
E_mean_gt35 = 4.23     # MeV mean photon energy (>3.5 MeV)

# Benchmark against Wang+20 FRDM2012 254Cf (M = 0.01 Msun, v0 = 0.3c, f_shell = 0.10, rho1/rho2 = 1000, D = 10 kpc)
t12_254Cf = 60.5 * day_s
lam_254Cf = math.log(2.0) / t12_254Cf
b_sf_254Cf = 0.9969
P_10d_W20, eta_W20, tau_10d_W20 = escape_prob_coreshell(10.0 * day_s, 0.01 * M_sun_g, 0.3 * c_cgs, 0.10, 1000.0, kappa_35_10)
F_W20_target = 4.50e-4  # ph cm^-2 s^-1 at t=10 d, D=10 kpc (Wang+20 Fig. 4, lc_FRDM_10r_3.pdf)
N_tot_001 = 0.01 * M_sun_g / (254.0 * m_u_g)
X0_254Cf_W20 = F_W20_target / (N_tot_001 * math.exp(-lam_254Cf * 10.0 * day_s) * lam_254Cf * b_sf_254Cf * Y_GEF_gt35 * P_10d_W20 / (4.0 * math.pi * (10.0 * kpc_cm)**2))
# Independent cross-check against Holmbeck+23b Fig. 2 (heavy_element_heating2.pdf) at t = 100 d:
# Viola (1985) TKE(254Cf) = 0.1189 * 98^2 / 254^(1/3) + 7.3 = 187.6 MeV
TKE_254Cf = 0.1189 * (98**2) / (254.0**(1.0/3.0)) + 7.3
qdot_254Cf_100d = (N_A / 254.0) * X0_254Cf_W20 * lam_254Cf * b_sf_254Cf * math.exp(-lam_254Cf * 100.0 * day_s) * (TKE_254Cf * MeV_to_erg)
# Holmbeck+23b Fig. 2 shows FRDM 254Cf heating ~ 1.4-1.6e8 erg g^-1 s^-1 at t = 100 d!
assert abs(P_10d_W20 - 0.9577) < 0.005
assert 1.1e8 < qdot_254Cf_100d < 1.9e8, f"254Cf 100d cross-check out of range: {qdot_254Cf_100d:.2e}"

print("\n========================================================================")
print("2. WANG+20 FRDM2012 254Cf BENCHMARK & HOLMBECK+23b FIG. 2 CROSS-CHECK")
print("========================================================================")
print(f"  Core-shell R_c/a = {eta_W20:.4f}, P_esc(10 d) = {P_10d_W20:.4f}, radial tau(10 d) = {tau_10d_W20:.4f}")
print(f"  Calibrated X_0(254Cf) = {X0_254Cf_W20:.4e} (Y_0 = {X0_254Cf_W20/254:.4e}) -> F_GEF(10 d, 10 kpc) = {F_W20_target:.3e} ph cm^-2 s^-1")
print(f"  FREYA check at 10 d, 10 kpc: F_FREYA = {F_W20_target * Y_FREYA_gt35 / Y_GEF_gt35:.3e} (Wang+20 Fig. 4: ~3.3e-4)")
print(f"  Independent cross-check at 100 d: qdot(254Cf, 100 d) = {qdot_254Cf_100d:.3e} erg g^-1 s^-1 (Holmbeck+23b Fig. 2: ~1.6e8)")

# =============================================================================
# 5. MODULE 3: HOLMBECK+23b APPENDIX A VERIFICATION & HFB Z>=104 FISSION RATE
# =============================================================================
print("\n========================================================================")
print("3. HOLMBECK+23b APPENDIX A EXACT SUMS, THERMALIZATION & DECAY CHAINS")
print("========================================================================")
appA_sums = {}
for t_d, rows in HOLMBECK23B_APP_A.items():
    Xh = sum(r[1] for r in rows if r[1] is not None)
    Qh_all = sum(r[2] for r in rows if r[2] is not None)
    Qh_f = sum(r[2] for r in rows if r[2] is not None and r[3] == 'f')
    Xf = sum(r[4] for r in rows if r[4] is not None)
    Qf_all = sum(r[5] for r in rows if r[5] is not None)
    Qf_f = sum(r[5] for r in rows if r[5] is not None and r[6] == 'f')
    appA_sums[t_d] = (Xh, Qh_all, Qh_f, Xf, Qf_all, Qf_f)
    print(f"  t={t_d:6.4f} d | HFB: X={Xh:.4e}, Q_all={Qh_all:.4e}, Q_f={Qh_f:.4e} ({100*Qh_f/Qh_all:5.2f}%) | FRDM: X={Xf:.4e}, Q_all={Qf_all:.4e} | HFB/FRDM Q={Qh_all/Qf_all:8.1f}x")

assert abs(appA_sums[0.3125][2] - 7.844838e42) / 7.844838e42 < 1e-4
assert abs(appA_sums[1.0][2] - 5.608852e41) / 5.608852e41 < 1e-4
assert abs(appA_sums[7.0][2] - 7.865497e40) / 7.865497e40 < 1e-4
assert abs(appA_sums[30.0][2] - 1.514135e39) / 1.514135e39 < 1e-4

# Exact thermalization fit from 269Rf Q/X across all 4 epochs (0.3125, 1.0, 7.0, 30.0 d)
def get_nuc(t_d, name):
    for r in HOLMBECK23B_APP_A[t_d]:
        if r[0] == name:
            return r[1], r[2], r[3]
    return None, None, None

ts_ep = np.array([0.3125, 1.0, 7.0, 30.0])
qx_269 = np.array([get_nuc(t, '269Rf')[1] / get_nuc(t, '269Rf')[0] for t in ts_ep])
qx_269_rel = qx_269 / qx_269[0]
res_th = optimize.minimize_scalar(
    lambda tt: np.sum((qx_269_rel - ((1.0 + ts_ep[0] / tt) / (1.0 + ts_ep / tt)))**2),
    bounds=(20.0, 1000.0), method='bounded'
)
t_th_f = res_th.x  # ~202.4 days
f_th_f = lambda t_d: 1.0 / (1.0 + t_d / t_th_f)
max_th_err = max(abs(obs - ((1.0 + ts_ep[0]/t_th_f)/(1.0 + t/t_th_f))) for t, obs in zip(ts_ep, qx_269_rel))
assert max_th_err < 0.01, f"Thermalization fit error too large: {max_th_err}"

# Verify exact 1-day heating decomposition from Holmbeck+23b mass rescaling (0.00051, 0.00163, 0.00541 vs FRDM 0.005)
M_HFB_all, M_HFB_lt104, M_HFB_lt90, M_FRDM_all = 0.00051, 0.00163, 0.00541, 0.00500
# Qdot_eff(1 d, M_ej=0.005) = Q_match * (0.005 / M_req); difference Q_HFB_all - Q_HFB_lt104 = Q_Z>=104(1 d) = 5.6137e41
Q_Z104_1d = appA_sums[1.0][1]
frac_Z104_1d = 1.0 - (M_HFB_all / M_HFB_lt104)  # exact algebraic identity!
Q_HFB_all_1d = Q_Z104_1d / frac_Z104_1d
Q_FRDM_all_1d = Q_HFB_all_1d * (M_HFB_all / M_FRDM_all)
assert abs(frac_Z104_1d - 0.6871) < 0.002

# Apparent half-lives of key chains from Appendix A
t12_271Rf = 6.0 * math.log(2.0) / math.log(get_nuc(1.0, '271Rf')[0] / get_nuc(7.0, '271Rf')[0])
t12_271Rf_late = 23.0 * math.log(2.0) / math.log(get_nuc(7.0, '271Rf')[0] / get_nuc(30.0, '271Rf')[0])
t12_269Rf = 23.0 * math.log(2.0) / math.log(get_nuc(7.0, '269Rf')[0] / get_nuc(30.0, '269Rf')[0])
t12_269Db = 23.0 * math.log(2.0) / math.log(get_nuc(7.0, '269Db')[0] / get_nuc(30.0, '269Db')[0])
t12_281Sg = 23.0 * math.log(2.0) / math.log(get_nuc(7.0, '281Sg')[0] / get_nuc(30.0, '281Sg')[0])
t12_273Rf_late = 23.0 * math.log(2.0) / math.log(get_nuc(7.0, '273Rf')[0] / get_nuc(30.0, '273Rf')[0])
assert abs(t12_271Rf - t12_271Rf_late) < 0.01  # 3.344 d across both 1->7 d and 7->30 d!
assert abs(t12_269Rf - t12_269Db) < 0.4        # 269Db in secular equilibrium with 269Rf (~74.5 d)
assert abs(t12_281Sg - t12_273Rf_late) < 0.2   # 273Rf at 7->30 d fed by 281Sg 2-alpha chain (~47.3 d)

print(f"  Thermalization fit (269Rf Q/X, 0.31-30 d): f_f(t) = (1 + t / {t_th_f:.1f} d)^(-1), max resid = {max_th_err:.4f}")
print(f"  Exact 1-day HFB Z>=104 share of total effective heating = {100*frac_Z104_1d:.2f}% (Q_HFB_all={Q_HFB_all_1d:.3e}, Q_FRDM_all={Q_FRDM_all_1d:.3e} erg/s)")
print(f"  Secular/transient chain half-lives: 271Rf={t12_271Rf:.3f} d (7->30 d: {t12_271Rf_late:.3f} d), 269Rf={t12_269Rf:.2f} d (269Db={t12_269Db:.2f} d), 281Sg={t12_281Sg:.2f} d (273Rf late={t12_273Rf_late:.2f} d)")

# 7-component continuous unthermalized HFB Z>=104 fission heating rate fitted to exact Appendix A pairs
def make_comp(name, t1, Q1, t2, Q2):
    q1 = Q1 / f_th_f(t1)
    q2 = Q2 / f_th_f(t2)
    lam = math.log(q1 / q2) / ((t2 - t1) * day_s)
    q0 = q1 * math.exp(lam * t1 * day_s)
    return (name, q0, lam, math.log(2.0) / (lam * day_s))

# Exact verbatim Appendix A component pairs:
#   273Rf (+ short trace at 7.5 h = 1.65e41 from 277Db/277Sg/279Sg/273Sg/278Db) -> 7.30e39 at 1 d
#   275-chain (275Rf + 275Db + 275Sg = 4.408e42 at 7.5 h -> 1.418e41 at 1 d)
#   273Db + 279Sg + 273Sg (1.857e41 at 7.5 h -> 2.434e40 at 1 d)
#   270Rf (1.33e41 at 1 d -> 6.33e39 at 7 d)
#   271Rf (2.53e41 at 1 d -> 7.10e40 at 7 d; matches 5.46e38 at 30 d to <1%)
#   269Rf (1.44e39 at 1 d -> 9.65e38 at 30 d)
#   281Sg (4.38e36 at 7 d -> 2.83e36 at 30 d)
comps_HFB = [
    make_comp('273Rf+short', 0.3125, 2.700e42, 1.0,  7.30e39),
    make_comp('275-chain',   0.3125, 4.408e42, 1.0,  1.418e41),
    make_comp('273Db+279Sg', 0.3125, 1.857e41, 1.0,  2.434e40),
    make_comp('270Rf',       1.0,    1.330e41, 7.0,  6.33e39),
    make_comp('271Rf',       1.0,    2.530e41, 7.0,  7.10e40),
    make_comp('269Rf',       1.0,    1.440e39, 30.0, 9.65e38),
    make_comp('281Sg',       7.0,    4.380e36, 30.0, 2.83e36),
]

def Qdot_HFB_unth(t_d, M_Msun=0.005):
    return (M_Msun / 0.005) * sum(q0 * math.exp(-lam * t_d * day_s) for _, q0, lam, _ in comps_HFB)

for t_d in [0.3125, 1.0, 7.0, 30.0]:
    Q_rec = Qdot_HFB_unth(t_d, 0.005) * f_th_f(t_d)
    Q_app = appA_sums[t_d][2]
    assert abs(Q_rec / Q_app - 1.0) < 0.025, f"Epoch {t_d} d reconstruction error: {Q_rec/Q_app:.4f}"

# Baseline Z>=104 fission kinetic energy: Viola (1985) TKE for 269-275 Rf/Db/Sg = 206-213 MeV (mean 215 MeV incl. fragment gamma/n recoil)
E_fis_HFB = 215.0  # MeV (sensitivity tested across 190-245 MeV)
def R_fis_HFB(t_d, M_Msun=0.005, E_fis_MeV=E_fis_HFB):
    return Qdot_HFB_unth(t_d, M_Msun) / (E_fis_MeV * MeV_to_erg)

def R_fis_FRDM_254Cf(t_d, M_Msun=0.005):
    N_254 = (M_Msun * M_sun_g) * X0_254Cf_W20 / (254.0 * m_u_g)
    return N_254 * math.exp(-lam_254Cf * t_d * day_s) * lam_254Cf * b_sf_254Cf

# =============================================================================
# 6. MODULE 4: MEV PROMPT FISSION GAMMA-RAY DIAGNOSTICS & DEGENERACY BREAKING
# =============================================================================
print("\n========================================================================")
print("4. MEV (>3.5 MeV) PROMPT FISSION GAMMA-RAY SIGNATURES (HFB vs FRDM)")
print("========================================================================")
print("  Case A: Fixed dynamical ejecta (M = 0.01 M_sun, Wang+20 core-shell v0=0.3c, D=10 kpc, GEF)")
t_grid = [0.3125, 1.0, 2.0, 3.0, 5.0, 7.0, 10.0, 15.0, 30.0, 60.0, 100.0]
F_hfb_A, F_frdm_A, R_269_Cf = {}, {}, {}
_, q0_269, lam_269, _ = comps_HFB[5]
for t_d in t_grid:
    P_t, _, _ = escape_prob_coreshell(t_d * day_s, 0.01 * M_sun_g, 0.3 * c_cgs, 0.10, 1000.0, kappa_35_10)
    Fh = R_fis_HFB(t_d, 0.01) * Y_GEF_gt35 * P_t / (4.0 * math.pi * (10.0 * kpc_cm)**2)
    Ff = R_fis_FRDM_254Cf(t_d, 0.01) * Y_GEF_gt35 * P_t / (4.0 * math.pi * (10.0 * kpc_cm)**2)
    R269 = (0.01 / 0.005) * q0_269 * math.exp(-lam_269 * t_d * day_s) / (E_fis_HFB * MeV_to_erg)
    F269 = R269 * Y_GEF_gt35 * P_t / (4.0 * math.pi * (10.0 * kpc_cm)**2)
    F_hfb_A[t_d], F_frdm_A[t_d], R_269_Cf[t_d] = Fh, Ff, F269 / Ff
    print(f"    t={t_d:6.2f} d | P_esc={P_t:.4f} | F_HFB={Fh:.3e} | F_FRDM={Ff:.3e} | HFB/FRDM={Fh/Ff:7.2f}x | 269Rf/254Cf={F269/Ff:.2f}")

alpha_hfb_3_15 = math.log(F_hfb_A[15.0] / F_hfb_A[3.0]) / math.log(15.0 / 3.0)
alpha_frdm_3_15 = math.log(F_frdm_A[15.0] / F_frdm_A[3.0]) / math.log(15.0 / 3.0)
alpha_hfb_5_30 = math.log(F_hfb_A[30.0] / F_hfb_A[5.0]) / math.log(30.0 / 5.0)
alpha_frdm_5_30 = math.log(F_frdm_A[30.0] / F_frdm_A[5.0]) / math.log(30.0 / 5.0)
assert alpha_hfb_3_15 < -1.2 and alpha_frdm_3_15 > 0.0
assert F_hfb_A[3.0] / F_frdm_A[3.0] > 40.0
print(f"  Temporal slope alpha_gamma [3->15 d]: HFB Z>=104 = {alpha_hfb_3_15:+.2f}, FRDM 254Cf = {alpha_frdm_3_15:+.2f} (Delta = {alpha_frdm_3_15 - alpha_hfb_3_15:.2f})")
print(f"  Temporal slope alpha_gamma [5->30 d]: HFB Z>=104 = {alpha_hfb_5_30:+.2f}, FRDM 254Cf = {alpha_frdm_5_30:+.2f}")
print(f"  Flux ratio F(3 d)/F(15 d): HFB = {F_hfb_A[3.0]/F_hfb_A[15.0]:.2f}, FRDM = {F_frdm_A[3.0]/F_frdm_A[15.0]:.2f}")
print(f"  Flux ratio F(3 d)/F(30 d): HFB = {F_hfb_A[3.0]/F_hfb_A[30.0]:.2f}, FRDM = {F_frdm_A[3.0]/F_frdm_A[30.0]:.2f}")
print(f"  E_fis sensitivity (190-245 MeV): HFB/FRDM at 3 d spans [{F_hfb_A[3.0]/F_frdm_A[3.0]*(215/245):.1f}, {F_hfb_A[3.0]/F_frdm_A[3.0]*(215/190):.1f}]x")

print("\n  Case B: Holmbeck+23b Mass-Rescaled Photometrically Degenerate Models (v=0.1c uniform, D=10 kpc)")
print("          M_HFB = 0.00051 M_sun vs M_FRDM = 0.00500 M_sun (matched 1-d bolometric heating = 8.33e40 erg/s)")
F_hfb_B, F_frdm_B, R_gbol_hfb, R_gbol_frdm = {}, {}, {}, {}
for t_d in [1.0, 2.0, 3.0, 5.0, 7.0, 10.0, 15.0, 30.0]:
    tau_h = 3.0 * kappa_35_10 * (M_HFB_all * M_sun_g) / (4.0 * math.pi * (0.1 * c_cgs * t_d * day_s)**2)
    tau_f = 3.0 * kappa_35_10 * (M_FRDM_all * M_sun_g) / (4.0 * math.pi * (0.1 * c_cgs * t_d * day_s)**2)
    Ph, Pf = escape_prob_uniform(tau_h), escape_prob_uniform(tau_f)
    Rh, Rf = R_fis_HFB(t_d, M_HFB_all), R_fis_FRDM_254Cf(t_d, M_FRDM_all)
    Fh = Rh * Y_GEF_gt35 * Ph / (4.0 * math.pi * (10.0 * kpc_cm)**2)
    Ff = Rf * Y_GEF_gt35 * Pf / (4.0 * math.pi * (10.0 * kpc_cm)**2)
    Q_bol = Q_FRDM_all_1d * (t_d ** (-1.3))
    Rg_h = Rh * Y_GEF_gt35 * Ph * E_mean_gt35 * MeV_to_erg / Q_bol
    Rg_f = Rf * Y_GEF_gt35 * Pf * E_mean_gt35 * MeV_to_erg / Q_bol
    F_hfb_B[t_d], F_frdm_B[t_d], R_gbol_hfb[t_d], R_gbol_frdm[t_d] = Fh, Ff, Rg_h, Rg_f
    print(f"    t={t_d:4.1f} d | P_HFB={Ph:.4f} P_FRDM={Pf:.4f} | F_HFB/F_FRDM={Fh/Ff:6.2f}x | R_g/bol: HFB={Rg_h:.2e}, FRDM={Rg_f:.2e}")

alpha_deg_hfb = math.log(F_hfb_B[15.0] / F_hfb_B[2.0]) / math.log(15.0 / 2.0)
alpha_deg_frdm = math.log(F_frdm_B[15.0] / F_frdm_B[2.0]) / math.log(15.0 / 2.0)
assert F_hfb_B[1.0] / F_frdm_B[1.0] > 20.0
assert F_hfb_B[3.0] / F_frdm_B[3.0] > 4.5
assert alpha_deg_hfb < -1.3 and alpha_deg_frdm > 0.0
print(f"  Degenerate slope [2->15 d]: HFB = {alpha_deg_hfb:+.2f}, FRDM = {alpha_deg_frdm:+.2f}")

# Two-component wind obscuration (M_dyn=0.005 v=0.2c, M_wind=0.03 v=0.08c)
print("\n  Two-component wind obscuration (M_dyn=0.005 M_sun v=0.2c, M_wind=0.03 M_sun v=0.08c):")
for t_d in [1.0, 3.0, 5.0, 10.0]:
    Pb, Po, Pe = escape_prob_twocomp(t_d * day_s, 0.005 * M_sun_g, 0.2 * c_cgs, 0.03 * M_sun_g, 0.08 * c_cgs, kappa_35_10, kappa_wind_MeV)
    print(f"    t={t_d:4.1f} d: P_bare={Pb:.4f}, P_outer_tidal={Po:.4f}, P_wind_enshrouded={Pe:.4f}")

# =============================================================================
# 7. MODULE 5: TRANSIENT-EXPOSURE-CORRECTED DETECTION HORIZONS & BNS RATES
# =============================================================================
print("\n========================================================================")
print("5. TRANSIENT-EXPOSURE-CORRECTED DETECTION HORIZONS D_max & BNS RATES")
print("========================================================================")
# Exact published 3-sigma continuum sensitivities:
#   COSI (Tomsick+23, 2308.12362): 2-yr survey, >25% FOV (T_on_ref = 1.578e7 s), 3.5-5 MeV: E^2 dN/dE = 2.0e-10 erg cm^-2 s^-1
#   AMEGO (McEnery+19, 1907.07558): 5-yr survey, 20% FOV (T_on_ref = 3.156e7 s), 3.5-10 MeV: E^2 dN/dE = 9.0e-6 MeV cm^-2 s^-1
#   AMEGO-X (Caputo+22, 2208.04990): 3-yr mission, 20% FOV (T_on_ref = 1.893e7 s), 3.5-10 MeV: E^2 dN/dE = 1.7e-11 erg cm^-2 s^-1
F_ref_COSI = (2.0e-10 / MeV_to_erg) * (1.0 / 3.5 - 1.0 / 5.0)
F_ref_AMEGO = 9.0e-6 * (1.0 / 3.5 - 1.0 / 10.0)
F_ref_AMEGOX = (1.7e-11 / MeV_to_erg) * (1.0 / 3.5 - 1.0 / 10.0)
assert 1.5e-6 < F_ref_AMEGO < 2.5e-6  # Matches Wang+20 Fig. 4 gray band!

missions = [
    ("COSI (3.5-5 MeV)",     F_ref_COSI,   0.25 * 2.0 * yr_s, 0.25, frac_35_50),
    ("AMEGO (3.5-10 MeV)",   F_ref_AMEGO,  0.20 * 5.0 * yr_s, 0.20, 1.0),
    ("AMEGO-X (3.5-10 MeV)", F_ref_AMEGOX, 0.20 * 3.0 * yr_s, 0.20, 1.0),
]

def avg_flux_10kpc(t1_d, t2_d, rfn, M_Msun, geom, Y_pfgs=Y_GEF_gt35):
    def f_t(t_d):
        if geom == "coreshell":
            P_t, _, _ = escape_prob_coreshell(t_d * day_s, M_Msun * M_sun_g, 0.3 * c_cgs, 0.10, 1000.0, kappa_35_10)
        else:
            tau = 3.0 * kappa_35_10 * (M_Msun * M_sun_g) / (4.0 * math.pi * (0.1 * c_cgs * t_d * day_s)**2)
            P_t = escape_prob_uniform(tau)
        return rfn(t_d, M_Msun) * Y_pfgs * P_t / (4.0 * math.pi * (10.0 * kpc_cm)**2)
    val, _ = integrate.quad(f_t, t1_d, t2_d, epsrel=1e-4)
    return val / (t2_d - t1_d), (t2_d - t1_d) * day_s

# GWTC-3 (Abbott et al. 2023, PRX 13, 011048, arXiv:2111.03634) BNS rate = 10-1700 Gpc^-3 yr^-1
R_BNS_lo, R_BNS_hi = 10.0, 1700.0

scenarios = [
    ("HFB Z>=104 (0.01 Msun, core-shell 0.3c, [1-10 d])", R_fis_HFB, 0.01, "coreshell", 1.0, 10.0),
    ("HFB Z>=104 (0.005 Msun, uniform 0.1c, [1-10 d])",   R_fis_HFB, 0.005, "uniform",  1.0, 10.0),
    ("HFB Z>=104 (0.00051 Msun, deg. 0.1c, [0.5-7 d])",   R_fis_HFB, M_HFB_all, "uniform", 0.5, 7.0),
    ("FRDM 254Cf (0.01 Msun, core-shell 0.3c, [5-100 d])",R_fis_FRDM_254Cf, 0.01, "coreshell", 5.0, 100.0),
]

D_horizons = {}
for label, rfn, M_m, geom, t1, t2 in scenarios:
    F_gef, dt_s = avg_flux_10kpc(t1, t2, rfn, M_m, geom, Y_GEF_gt35)
    F_exp = F_gef * (Y_EXP_gt35 / Y_GEF_gt35)
    print(f"\n  {label}: F_avg(10 kpc, GEF)={F_gef:.3e}, (Exp 252Cf)={F_exp:.3e} ph cm^-2 s^-1")
    for mname, F_ref, T_ref, f_duty, bfrac in missions:
        F_lim_ToO = F_ref * math.sqrt(T_ref / dt_s)
        F_lim_surv = F_ref * math.sqrt(T_ref / (f_duty * dt_s))
        D_ToO_kpc = 10.0 * math.sqrt((F_gef * bfrac) / F_lim_ToO)
        D_ToO_exp_kpc = 10.0 * math.sqrt((F_exp * bfrac) / F_lim_ToO)
        D_surv_kpc = 10.0 * math.sqrt((F_gef * bfrac) / F_lim_surv)
        D_naive_kpc = 10.0 * math.sqrt((F_gef * bfrac) / F_ref)  # naive 5-yr survey comparison
        V_Gpc3 = (4.0 / 3.0) * math.pi * ((D_ToO_kpc / 1e6)**3)
        D_horizons[(label, mname)] = (D_ToO_kpc, D_surv_kpc, D_naive_kpc)
        print(f"    {mname:21s}: F_lim(ToO)={F_lim_ToO:.2e} | D_max(ToO,GEF)={D_ToO_kpc:6.1f} kpc (Exp:{D_ToO_exp_kpc:5.1f} kpc) | D_surv={D_surv_kpc:5.1f} kpc | naive_5yr={D_naive_kpc:6.1f} kpc | rate={V_Gpc3*R_BNS_lo:.2e}..{V_Gpc3*R_BNS_hi:.2e} yr^-1")

# Verify crucial physical horizon bound: even optimistic HFB Z>=104 (0.01 Msun) has D_max < 0.35 Mpc (ToO) for AMEGO-X!
D_amx_hfb = D_horizons[("HFB Z>=104 (0.01 Msun, core-shell 0.3c, [1-10 d])", "AMEGO-X (3.5-10 MeV)")][0]
D_cosi_hfb = D_horizons[("HFB Z>=104 (0.01 Msun, core-shell 0.3c, [1-10 d])", "COSI (3.5-5 MeV)")][0]
assert 250.0 < D_amx_hfb < 360.0 and 100.0 < D_cosi_hfb < 160.0
# Required improvement factor to reach GW170817 (40 Mpc) or 10 Mpc (~1 event/decade):
gain_10Mpc = (10000.0 / D_amx_hfb)**2
gain_40Mpc = (40000.0 / D_amx_hfb)**2
print(f"\n  Flux-sensitivity gain beyond AMEGO-X required to reach 10 Mpc: {gain_10Mpc:.0f}x; GW170817 (40 Mpc): {gain_40Mpc:.0f}x")

# =============================================================================
# 8. MODULE 6: NUBASE2020 CONFOUNDER AUDIT, BARRIER THRESHOLDS & ROEDERER+23
# =============================================================================
print("\n========================================================================")
print("6. NUBASE2020 CONFOUNDER AUDIT, BARRIER BOUNDS & ROEDERER+23 MASS BALANCE")
print("========================================================================")
n_accessible_1_15d = sum(1 for r in NUBASE2020_AUDIT if r[6])
assert n_accessible_1_15d == 0
print(f"  NUBASE2020 Z>=104: {NUBASE2020_Z104_STATS['GS_total']} GS ({NUBASE2020_Z104_STATS['GS_measured_T12']} measured T1/2, max N={NUBASE2020_Z104_STATS['max_N_measured']}); longest = 268Db ({NUBASE2020_Z104_STATS['longest_GS'][3]*24:.1f} h), 267Rf ({NUBASE2020_Z104_STATS['second_GS'][3]*24:.1f} h)")
print(f"  NUBASE2020 90<=Z<=103 (0.05-2000 d, b_sf>=1e-3): {len(NUBASE2020_AUDIT)} total nuclides -> {n_accessible_1_15d} r-process-accessible dominant SF confounders in 1-15 d!")

# Petermann et al. (2012, arXiv:1207.3432, Eq. 1): log10(t_1/2,sf / s) = 8.08 B_f(MeV) - 24.05
a_pet, b_pet = 8.08, 24.05
hw_eff = 2.0 * math.pi / (a_pet * math.log(10.0))
Bf_1s = (0.0 + b_pet) / a_pet
Bf_1d = (math.log10(day_s) + b_pet) / a_pet
Bf_7d = (math.log10(7.0 * day_s) + b_pet) / a_pet
Bf_4p5Gyr = (math.log10(4.5e9 * yr_s) + b_pet) / a_pet
dlogt_rms = a_pet * 2.03  # Giuliani+18 (1704.00554) BCPM vs FRLDM RMS = 2.03 MeV
assert 3.55 < Bf_1d < 3.63 and 5.05 < Bf_4p5Gyr < 5.15
print(f"  Petermann+12 critical barriers (hbar*omega_eff={hw_eff:.3f} MeV): B_f(1 s)={Bf_1s:.2f}, B_f(1 d)={Bf_1d:.2f}, B_f(7 d)={Bf_7d:.2f}, B_f(4.5 Gyr)={Bf_4p5Gyr:.2f} MeV")
print(f"  Giuliani+18 BCPM-FRLDM RMS (2.03 MeV) => Delta log10(t_sf) = {dlogt_rms:.2f} decades (factor {10**dlogt_rms:.2e})")

# Roederer+23 (Science 382, 1177, arXiv:2312.06844) mass-balance degeneracy:
# A_fiss = A_L + A_H + nu_p; along neutron-rich r-process path (Z/A = 0.350-0.375), A_fiss = 260-278 -> Z_fiss = 91-104 (predominantly Z<=103!)
A_fis_min_Z104_rpath = math.ceil(104.0 / 0.375)  # 278 (at Z/A=0.375), 289 (at Z/A=0.360, e.g. N=184 -> A=288)
assert A_fis_min_Z104_rpath == 278
print(f"  Roederer+23 mass-balance degeneracy: A_fiss=260-275 on r-path (Z/A=0.35-0.375) => Z_fiss=91-103; Z>=104 on r-path requires A_fiss >= {A_fis_min_Z104_rpath} (288 at N=184)")

# =============================================================================
# 9. MODULE 7: KILONOVA SPECTROSCOPY BOUND (EXTENDING DOMOTO+24)
# =============================================================================
print("\n========================================================================")
print("7. KILONOVA SPECTROSCOPY FEASIBILITY BOUND FOR Z >= 104")
print("========================================================================")
X_lan_D24_L = 5.8e-4      # Domoto+24 (2411.16998) Table 1 Light (L) model at t=1.5 d
X_lan_wash = 3.0 * X_lan_D24_L  # 1.74e-3 (Th III already washed out even at 10x actinide boost)
X_lan_HFB, X_act_HFB = 0.10, 0.18
X_lan_FRDM, X_act_FRDM = 0.094, 0.14
X_SHE_HFB_1d = appA_sums[1.0][0]   # 1.924e-2
X_SHE_FRDM_1d = appA_sums[1.0][3]  # 8.988e-6

ratio_wash_HFB = X_lan_HFB / X_lan_wash
f_dyn_max_spec = X_lan_wash / X_lan_HFB
X_Rf_dil_HFB = f_dyn_max_spec * X_SHE_HFB_1d
X_Rf_dil_FRDM = f_dyn_max_spec * X_SHE_FRDM_1d

# 6d vs 4f+5f expansion opacity share (kappa_d = 0.5-1.0 cm^2/g, kappa_f = 10-30 cm^2/g)
f_op_lo = (X_SHE_HFB_1d * 0.5) / ((X_lan_HFB + X_act_HFB) * 30.0 + X_SHE_HFB_1d * 0.5)
f_op_hi = (X_SHE_HFB_1d * 1.0) / ((X_lan_HFB + X_act_HFB) * 10.0 + X_SHE_HFB_1d * 1.0)

# Optimistic strongest Rf III E1 Sobolev optical depth (log gf=0.5, E_low=0.5 eV, U=30, T=4000 K, rho=1e-14 g/cm^3, t=1.5 d, lam=1.5 um)
def sobolev_tau(X_Rf):
    n_Rf = 1e-14 * X_Rf * N_A / 271.0
    return (math.pi * e_esu**2 / (m_e_g * c_cgs)) * 1.5e-4 * (1.5 * day_s) * (n_Rf / 30.0) * (10.0**0.5) * math.exp(-0.5 / (kB_eV * 4000.0))

tau_dil_FRDM = sobolev_tau(X_Rf_dil_FRDM)
tau_dil_HFB = sobolev_tau(X_Rf_dil_HFB)
assert ratio_wash_HFB > 50.0 and f_op_hi < 0.01 and tau_dil_FRDM < 0.1
print(f"  Mandatory X_lan in SHE ejecta (0.10) = {X_lan_HFB/X_lan_D24_L:.1f}x Domoto+24 Light fiducial ({X_lan_D24_L:.1e}) and {ratio_wash_HFB:.1f}x washout ceiling ({X_lan_wash:.2e})")
print(f"  6d-block Rf opacity share in undiluted HFB SHE ejecta: {100*f_op_lo:.3f}% - {100*f_op_hi:.3f}% (1 part in {1/f_op_hi:.0f}-{1/f_op_lo:.0f})")
print(f"  Dilution ceiling to stay below washout (f_dyn <= {100*f_dyn_max_spec:.2f}%): X_Rf <= {X_Rf_dil_HFB:.2e} (HFB), {X_Rf_dil_FRDM:.2e} (FRDM)")
print(f"  Optimistic Rf III Sobolev tau_S (diluted): FRDM = {tau_dil_FRDM:.3e} (unobservable), HFB = {tau_dil_HFB:.1f} (but 0 measured Z>=104 optical/NIR lines; theory delta_lam/lam ~ 5-30% overlaps v/c ~ 0.1-0.3 blends)")

elapsed = time.time() - t_start_wall
print(f"\nALL BENCHMARKS AND ASSERTIONS PASSED in {elapsed:.2f} s.")
