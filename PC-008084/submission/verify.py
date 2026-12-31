#!/usr/bin/env python3
"""
Verification script for Physics Commons PC-008084 (PC-8084):
Recurrent two-armed spirals in fully cosmological disc simulations.

Self-contained offline verification using Python 3 stdlib + numpy + scipy only.
Reproduces all analytical derivations, self-consistent Laplace-damped Julian-Toomre
groove eigenvalue calculations (no fitted growth-rate parameters), closed-form diffusive
and star-formation quenching bounds evaluated at each disc's stated radius and circular
velocity, cosmological (Q_eff, X_2) stability audits, FIRE-2 rank-correlation & confounding
diagnostics, tidal/bar perturbation bounds, FIRE-2 Table 2 (68 episodes) & Table 4 (70
episodes) resonance-ladder permutation tests, and spectral-crowding false-positive bounds.
"""

import time
import numpy as np
from scipy.special import i0e, erf
from scipy.optimize import brentq
from scipy.integrate import quad
from scipy.stats import spearmanr, rankdata, t as t_dist

G_KPC = 4.30091e-6            # kpc (km/s)^2 / Msun
KMS_KPC_TO_GYR = 1.022712165  # 1 km/s/kpc = 1.022712 Gyr^-1

# =============================================================================
# EMBEDDED PUBLISHED DATA (ALL FROM PRIMARY OPENED SOURCES)
# =============================================================================

# 1. Sellwood & Carlberg (2022, MNRAS 517, 2610, arXiv:2209.14256) Table 2
#    (mode frequencies) and Fig. 11 (ampgrw.ps) saturation amplitudes (verified from PGPLOT coords).
#    Half-mass Mestel disc (f_d=0.5, X_m=4/m), L_*=6.5, D=0.4, r_soft=0.05.
#    Fields: (m, Q, w_L, Omega_p_obs, beta_obs, a2_sat_obs)
SC22_RUNS = [
    (2, 1.5, 0.20, 0.282 / 2.0, 0.046, 0.219),
    (2, 1.8, 0.20, 0.283 / 2.0, 0.033, 0.119),
    (2, 1.2, 0.20, 0.282 / 2.0, 0.064, 0.454),
    (2, 1.5, 0.30, 0.283 / 2.0, 0.049, 0.248),
    (2, 1.5, 0.10, 0.283 / 2.0, 0.039, 0.156),
    (2, 1.5, 0.05, 0.285 / 2.0, 0.029, 0.101),
    (3, 1.5, 0.20, 0.447 / 3.0, 0.047, np.nan),
]

# 2. FIRE-2 galaxy properties from:
#    - Quinn+ (2026, ApJ 997:363) Table 1 & Fig. 1 (Q_*(4,8), Sigma_*(4,8), M90s, M90g, R90, tBS)
#    - Ansar+ (2025, ApJ 978, 37, arXiv:2309.16811) Tables 1, 3, 4 & Fig. 1 (Vc_tot, bars, satellites)
#    - McCluskey+ (2024, MNRAS 527, 6926, arXiv:2303.14210) Table 1 (young-star kinematics)
FIRE2_GALAXIES = {
    'm12m': dict(
        M90s=11.0e10, M90g=1.7e10, R90=12.5, tBS=3.81, m_star=5000.0, m_dm=3.5e4,
        Vc4=286.0, Vc8=288.0, Sig4=3.8e8, Sig8=1.05e8, Qs4=1.40, Qs8=1.90,
        fgas_mid=0.14, sz_sr=0.45, cool=True, quiesc=True,
        barred=True, bar_A2=0.112, bar_as=1.53, bar_Om=49.5, bar_RCR=5.3,
        sats=[(11.64, 10**8.90, 18.54, -3.45, -0.42),
              (12.77, 10**9.20, 56.26, -4.61,  0.33)],
    ),
    'Romulus': dict(
        M90s=9.1e10, M90g=1.9e10, R90=14.2, tBS=4.90, m_star=2800.0, m_dm=2.0e4,
        Vc4=286.0, Vc8=270.0, Sig4=3.0e8, Sig8=0.75e8, Qs4=1.50, Qs8=2.10,
        fgas_mid=0.18, sz_sr=0.50, cool=True, quiesc=True,
        barred=False, bar_A2=0.070, bar_as=0.0, bar_Om=None, bar_RCR=None,
        sats=[(6.61, 10**9.14,  8.87, -4.29, 0.00),
              (7.74, 10**10.18, 41.41, -5.26, 0.00)],
    ),
    'm12b': dict(
        M90s=8.5e10, M90g=1.2e10, R90=10.9, tBS=6.32, m_star=5000.0, m_dm=3.5e4,
        Vc4=298.0, Vc8=274.0, Sig4=3.0e8, Sig8=0.55e8, Qs4=1.60, Qs8=2.40,
        fgas_mid=0.13, sz_sr=0.45, cool=True, quiesc=False,
        barred=True, bar_A2=0.182, bar_as=1.79, bar_Om=85.37, bar_RCR=3.5,
        sats=[( 8.78, 10**11.21, 39.10, -3.42,  0.07),
              (10.44, 10**10.79, 12.01, -2.30,  0.92),
              (10.96, 10**9.96,  14.81, -3.39,  0.84),
              (12.43, 10**9.29,  12.16, -3.81, -0.94)],
    ),
    'm12f': dict(
        M90s=7.9e10, M90g=1.5e10, R90=13.3, tBS=5.01, m_star=5000.0, m_dm=3.5e4,
        Vc4=270.0, Vc8=256.0, Sig4=2.5e8, Sig8=0.65e8, Qs4=1.60, Qs8=2.30,
        fgas_mid=0.17, sz_sr=0.40, cool=True, quiesc=False,
        barred=True, bar_A2=0.203, bar_as=1.86, bar_Om=70.50, bar_RCR=2.93,
        sats=[(12.38, 10**10.97,  4.44, -0.53, 0.99)],
    ),
    'Romeo': dict(
        M90s=6.6e10, M90g=1.2e10, R90=13.3, tBS=6.52, m_star=2500.0, m_dm=2.0e4,
        Vc4=254.0, Vc8=247.0, Sig4=2.2e8, Sig8=0.55e8, Qs4=1.60, Qs8=2.30,
        fgas_mid=0.16, sz_sr=0.48, cool=True, quiesc=True,
        barred=True, bar_A2=0.144, bar_as=1.32, bar_Om=69.37, bar_RCR=2.9,
        sats=[(10.24, 10**8.42,  8.70, -3.52, -0.60),
              (10.92, 10**9.10, 17.08, -3.71, -0.04)],
    ),
    'Remus': dict(
        M90s=4.6e10, M90g=1.4e10, R90=12.3, tBS=5.88, m_star=2800.0, m_dm=2.0e4,
        Vc4=225.0, Vc8=222.0, Sig4=1.6e8, Sig8=0.45e8, Qs4=1.70, Qs8=2.40,
        fgas_mid=0.24, sz_sr=0.48, cool=True, quiesc=True,
        barred=True, bar_A2=0.113, bar_as=1.58, bar_Om=93.80, bar_RCR=10.25,
        sats=[(10.65, 10**9.56,  20.55, -4.34, 0.22),
              (13.64, 10**10.23, 26.34, -3.99, 0.19)],
    ),
    'Thelma': dict(
        M90s=7.1e10, M90g=1.6e10, R90=12.4, tBS=2.57, m_star=2800.0, m_dm=2.0e4,
        Vc4=236.0, Vc8=237.0, Sig4=2.0e8, Sig8=0.50e8, Qs4=1.70, Qs8=2.70,
        fgas_mid=0.19, sz_sr=0.47, cool=False, quiesc=True,
        barred=False, bar_A2=0.082, bar_as=1.0, bar_Om=57.50, bar_RCR=None,
        sats=[(8.01, 10**10.53, 7.26, 0.79, 0.89),
              (8.11, 10**9.80,  3.38, 1.06, 0.06)],
    ),
    'm12i': dict(
        M90s=6.3e10, M90g=1.0e10, R90=10.0, tBS=3.14, m_star=5000.0, m_dm=3.5e4,
        Vc4=258.0, Vc8=240.0, Sig4=2.0e8, Sig8=0.45e8, Qs4=1.80, Qs8=2.90,
        fgas_mid=0.15, sz_sr=0.52, cool=False, quiesc=True,
        barred=False, bar_A2=0.092, bar_as=0.7, bar_Om=90.19, bar_RCR=None,
        sats=[(9.86, 10**9.58, 29.99, -4.46, -0.73),
              (7.79, 10**9.08, 10.43, -3.57, -0.53)],
    ),
    'm12c': dict(
        M90s=5.8e10, M90g=1.1e10, R90=10.4, tBS=3.70, m_star=5000.0, m_dm=3.5e4,
        Vc4=242.0, Vc8=235.0, Sig4=1.9e8, Sig8=0.45e8, Qs4=1.80, Qs8=3.00,
        fgas_mid=0.17, sz_sr=0.50, cool=False, quiesc=False,
        barred=True, bar_A2=0.123, bar_as=1.27, bar_Om=67.00, bar_RCR=2.3,
        sats=[(12.89, 10**11.02, 18.12, -1.87,  0.79),
              (13.78, 10**7.81,   5.85, -3.61, -0.22)],
    ),
    'Juliet': dict(
        M90s=3.8e10, M90g=0.7e10, R90=9.6, tBS=4.40, m_star=2500.0, m_dm=2.0e4,
        Vc4=222.0, Vc8=210.0, Sig4=1.1e8, Sig8=0.20e8, Qs4=2.10, Qs8=4.60,
        fgas_mid=0.16, sz_sr=0.50, cool=False, quiesc=True,
        barred=False, bar_A2=0.050, bar_as=0.0, bar_Om=None, bar_RCR=None,
        sats=[( 8.32, 10**8.22,   6.99, -4.32, 0.00),
              (13.10, 10**10.23, 35.45, -4.43, 0.00)],
    ),
}

# 3. Complete Quinn+ (2026, ApJ 997:363) Table 2 (68 unweighted m=2 episodes)
#    Fields: (gal, t0, t1, R0, R1, Om0, Om1, a2max, tmax, Rpeak, R_ILR, R_CR, R_OLR, dt, dR, nearest)
FIRE2_TABLE2 = [
    # m12i (6)
    ('m12i',  9.80, 10.80, 3.0,  7.2, 16.8, 18.8, 0.061, 10.19,  4.8,  5.1,  8.7, 11.4, 1.00,  4.2, 'ILR'),
    ('m12i', 10.30, 11.30, 2.7,  8.4, 27.2, 27.2, 0.030, 10.89,  8.1,  3.9,  6.6,  9.0, 1.00,  5.7, 'OLR'),
    ('m12i', 10.30, 12.05, 4.2,  8.4, 10.5, 12.6, 0.069, 10.87,  8.1,  6.9, 11.4, None, 1.75,  4.2, 'ILR'),
    ('m12i', 10.80, 12.05, 3.3,  9.0, 20.9, 23.0, 0.054, 11.65,  9.0,  4.8,  8.1, 10.8, 1.25,  5.7, 'CR'),
    ('m12i', 12.05, 13.30, 5.4,  9.3, 16.8, 18.8, 0.045, 12.87,  9.3,  6.0,  9.9, 13.2, 1.25,  3.9, 'CR'),
    ('m12i', 11.05, 13.30, 2.1,  8.6, 27.2, 31.4, 0.043, 11.19,  3.9,  3.6,  6.3,  8.4, 2.25,  6.5, 'ILR'),
    # m12f (9)
    ('m12f',  7.80,  9.30, 2.1,  9.4, 31.4, 31.4, 0.050,  8.58,  3.0,  3.3,  5.7,  7.8, 1.50,  7.3, 'ILR'),
    ('m12f',  9.05, 10.05, 6.3, 10.8,  6.3,  8.4, 0.070,  9.58, 10.5, 11.7, None, None, 1.00,  4.5, 'ILR'),
    ('m12f',  7.80, 10.30, 3.3,  9.0, 16.8, 20.9, 0.083,  8.16,  5.7,  4.8,  8.1, 10.5, 2.50,  5.7, 'ILR'),
    ('m12f',  9.80, 10.80, 2.7, 11.7, 25.1, 27.2, 0.058, 10.49, 11.1,  4.2,  7.2,  9.6, 1.00,  9.0, 'OLR'),
    ('m12f',  9.55, 11.30, 2.1, 11.2, 33.5, 33.5, 0.033, 10.04,  6.3,  3.3,  5.7,  7.8, 1.75,  9.1, 'CR'),
    ('m12f', 10.05, 12.30, 5.4, 12.0,  8.4, 10.5, 0.192, 11.11, 12.0,  8.4, 13.8, None, 2.25,  6.6, 'CR'),
    ('m12f', 11.30, 12.30, 2.4, 12.3, 29.3, 33.5, 0.041, 11.84,  9.3,  3.6,  6.3,  8.4, 1.00,  9.9, 'OLR'),
    ('m12f', 12.05, 13.05, 6.0, 12.9,  4.2,  6.3, 0.079, 11.55, 12.9, 12.3, None, None, 1.00,  6.9, 'ILR'),
    ('m12f', 10.55, 13.05, 4.8, 12.9, 14.7, 20.9, 0.098, 12.45,  7.8,  5.4,  9.3, 12.6, 2.50,  8.1, 'CR'),
    # m12m (4)
    ('m12m',  9.05, 11.55, 2.1, 12.3, 27.2, 29.3, 0.049,  9.56,  9.0,  3.9,  7.2, 10.2, 2.50, 10.2, 'OLR'),
    ('m12m', 10.30, 12.30, 6.6, 12.0,  8.4, 10.5, 0.078, 10.72, 12.0, 11.4, None, None, 2.00,  5.4, 'ILR'),
    ('m12m',  9.05, 13.05, 1.5, 12.3, 14.7, 31.4, 0.170,  9.19,  3.0,  5.4,  9.6, 12.9, 4.00, 10.8, 'ILR'),
    ('m12m', 11.30, 13.30, 4.2, 12.3, 14.7, 16.8, 0.064, 12.38, 12.3,  6.6, 11.7, None, 2.00,  8.1, 'CR'),
    # m12b (6)
    ('m12b',  9.30, 10.30, 2.1,  6.7, 54.5, 54.5, 0.041,  9.76,  2.4,  2.4,  4.2,  5.7, 1.00,  4.6, 'ILR'),
    ('m12b',  9.30, 10.30, 2.7,  6.6, 37.7, 39.8, 0.048,  8.94,  6.6,  3.3,  5.4,  6.9, 1.00,  3.9, 'OLR'),
    ('m12b', 10.05, 11.05, 2.7,  8.1, 31.4, 35.6, 0.078, 11.01,  7.5,  3.6,  6.0,  8.1, 1.00,  5.4, 'OLR'),
    ('m12b', 10.30, 13.05, 8.4, 10.5,  6.3, 10.5, 0.168, 10.82, 10.5, 10.2, None, None, 2.75,  2.1, 'ILR'),
    ('m12b', 11.05, 13.30, 2.1, 10.0, 14.7, 16.8, 0.104, 11.50,  8.1,  6.3, 10.5, 14.1, 2.25,  7.9, 'ILR'),
    ('m12b',  9.05, 13.30, 2.1, 10.8, 23.0, 25.1, 0.116, 10.57,  9.9,  4.5,  7.5, 10.2, 4.25,  8.7, 'OLR'),
    # m12c (8)
    ('m12c',  9.30, 10.30, 3.6,  9.1, 10.5, 14.7, 0.058, 10.59,  8.1,  5.7,  9.6, 12.9, 1.00,  5.5, 'CR'),
    ('m12c',  9.05, 10.80, 1.5,  9.0, 25.1, 25.1, 0.046,  9.91,  7.8,  3.6,  6.3,  8.7, 1.75,  7.5, 'OLR'),
    ('m12c', 10.05, 11.30, 5.7,  9.0,  8.4, 10.5, 0.056, 10.79,  9.0,  7.5, 12.3, None, 1.25,  3.3, 'ILR'),
    ('m12c',  9.05, 11.80, 1.5,  8.4, 33.5, 35.6, 0.076, 10.04,  1.5,  2.7,  5.1,  6.9, 2.75,  6.9, 'ILR'),
    ('m12c', 11.55, 12.55, 5.4,  9.6,  8.4,  8.4, 0.096, 12.15,  9.6,  9.3, None, None, 1.00,  4.2, 'ILR'),
    ('m12c', 12.30, 13.30, 4.8,  9.9, 10.5, 12.6, 0.082, 12.36,  9.0,  6.9, 11.4, None, 1.00,  5.1, 'ILR'),
    ('m12c', 10.80, 13.05, 2.1,  9.9, 23.0, 27.2, 0.083, 11.55,  9.6,  3.9,  6.6,  9.0, 2.25,  7.8, 'OLR'),
    ('m12c', 11.55, 13.30, 1.5,  9.1, 29.3, 35.6, 0.039, 11.36,  7.5,  3.0,  5.4,  7.5, 1.75,  7.6, 'OLR'),
    # Romeo (8)
    ('Romeo',  7.30, 10.30, 8.1, 11.7,  8.4, 12.6, 0.113,  8.83, 11.7,  6.6, 11.4, None, 3.00, 3.6, 'CR'),
    ('Romeo',  7.30, 10.80, 3.3, 11.1, 10.5, 20.9, 0.112,  8.73, 11.1,  4.8,  8.4, 11.4, 3.50, 7.8, 'OLR'),
    ('Romeo',  7.30, 11.05, 2.4, 10.7, 25.1, 29.3, 0.049,  8.00,  9.6,  3.6,  6.0,  8.4, 3.75, 8.3, 'OLR'),
    ('Romeo', 10.55, 11.55, 7.2,  7.8, 33.5, 33.5, 0.018, 10.25,  7.8,  3.0,  5.4,  7.5, 1.00, 0.6, 'OLR'),
    ('Romeo', 10.05, 12.55, 4.2, 12.8, 16.8, 20.9, 0.054, 10.68, 12.6,  5.1,  8.7, 11.7, 2.50, 8.6, 'OLR'),
    ('Romeo', 11.55, 12.55, 9.6, 12.6,  4.2,  6.3, 0.039, 12.06, 12.6, 12.0, None, None, 1.00, 3.0, 'ILR'),
    ('Romeo', 11.30, 13.30, 6.3, 12.6, 10.5, 20.9, 0.058, 12.35,  9.0,  6.9, 12.0, None, 2.00, 6.3, 'ILR'),
    ('Romeo', 12.30, 13.30, 1.5,  6.0, 56.5, 56.5, 0.022, 12.73,  1.5,  1.8,  3.6,  5.1, 1.00, 4.5, 'ILR'),
    # Juliet (9)
    ('Juliet',  8.55,  9.80, 1.5, 4.2, 35.6, 37.7, 0.040,  8.91, 1.8, 3.0,  5.1,  6.9, 1.25, 2.7, 'ILR'),
    ('Juliet',  8.55,  9.80, 3.9, 6.6, 14.7, 16.8, 0.042,  9.09, 5.4, 6.0, 10.2, 13.8, 1.25, 2.7, 'ILR'),
    ('Juliet',  9.55, 10.80, 3.6, 3.9, 18.8, 20.9, 0.023,  9.04, 3.6, 4.8,  8.4, 11.4, 1.25, 0.3, 'ILR'),
    ('Juliet',  9.55, 11.05, 2.7, 7.2, 27.2, 31.4, 0.025, 11.52, 6.3, 3.6,  6.3,  8.7, 1.50, 4.5, 'CR'),
    ('Juliet', 10.80, 11.80, 3.3, 6.9, 27.2, 29.3, 0.019, 11.50, 6.3, 3.9,  6.6,  9.0, 1.00, 3.6, 'CR'),
    ('Juliet',  8.55, 11.80, 1.8, 5.4, 44.0, 48.2, 0.028,  8.81, 2.7, 2.4,  4.2,  6.0, 3.25, 3.6, 'ILR'),
    ('Juliet', 11.55, 13.30, 5.7, 6.3, 31.4, 35.6, 0.023, 11.60, 6.3, 3.3,  5.7,  8.1, 1.75, 0.6, 'CR'),
    ('Juliet', 11.05, 13.30, 4.8, 8.7, 16.8, 20.9, 0.058, 12.23, 8.7, 5.4,  9.3, 12.6, 2.25, 3.9, 'CR'),
    ('Juliet', 12.05, 13.30, 5.7, 9.0,  8.4, 10.5, 0.034, 12.13, 8.4, 8.1, 13.8, None, 1.25, 3.3, 'ILR'),
    # Romulus (6)
    ('Romulus',  8.05,  9.05, 2.4,  9.3, 35.6, 37.7, 0.045,  8.53,  3.0, 3.0,  5.4,  7.5, 1.00,  6.9, 'ILR'),
    ('Romulus',  8.05, 10.80, 0.3, 10.8, 10.5, 16.8, 0.077,  8.48,  8.1, 6.9, 11.7, None, 2.75, 10.5, 'ILR'),
    ('Romulus',  9.30, 11.80, 3.6, 11.7, 31.4, 33.5, 0.033, 10.87,  9.6, 3.6,  6.0,  8.4, 2.50,  8.1, 'OLR'),
    ('Romulus',  8.05, 12.30, 3.3, 11.3, 20.9, 29.3, 0.091,  8.37, 11.1, 4.2,  7.2,  9.9, 4.25,  8.0, 'OLR'),
    ('Romulus', 11.55, 12.80, 7.5, 13.5, 10.5, 14.7, 0.067, 12.92, 12.6, 9.0, None, None, 1.25,  6.0, 'CR'),
    ('Romulus', 10.80, 13.05, 4.2, 14.0, 12.6, 20.9, 0.069, 12.79, 13.8, 6.3, 10.8, 14.4, 2.25,  9.8, 'OLR'),
    # Remus (6)
    ('Remus',  7.30,  8.80, 5.1,  9.9,  8.4, 10.5, 0.040,  8.53,  7.2, 8.1, 13.2, None, 1.50, 4.8, 'ILR'),
    ('Remus',  7.80, 10.05, 2.1, 10.0, 25.1, 33.5, 0.047,  8.43,  9.0, 3.0,  5.1,  6.9, 2.25, 7.9, 'OLR'),
    ('Remus', 10.80, 12.55, 2.4, 10.9, 29.3, 35.6, 0.021, 10.85, 10.5, 2.7,  5.1,  6.9, 1.75, 8.5, 'OLR'),
    ('Remus',  9.30, 12.80, 8.7, 10.8,  4.2,  8.4, 0.055, 10.06, 10.8, 8.1, 13.5, None, 3.50, 2.1, 'ILR'),
    ('Remus',  7.30, 13.30, 3.0,  9.9, 14.7, 23.0, 0.066,  8.37,  9.9, 4.2,  7.2,  9.9, 6.00, 6.9, 'OLR'),
    ('Remus', 12.30, 13.30, 1.8,  3.3, 54.5, 56.5, 0.022, 12.99,  1.8, 1.8,  3.3,  4.5, 1.00, 1.5, 'ILR'),
    # Thelma (6)
    ('Thelma', 10.30, 11.30, 4.8, 11.1, 33.5, 33.5, 0.022, 10.60,  6.9, 3.0,  5.4,  7.5, 1.00, 6.3, 'OLR'),
    ('Thelma', 10.30, 11.55, 4.8, 11.0, 12.6, 18.8, 0.040, 11.26,  6.6, 5.7,  9.9, 13.5, 1.25, 6.2, 'ILR'),
    ('Thelma', 11.05, 12.30, 4.8, 11.1, 12.6, 14.7, 0.057, 12.19, 11.1, 6.6, 11.4, None, 1.25, 6.3, 'CR'),
    ('Thelma', 10.30, 12.30, 1.2, 11.0, 23.0, 31.4, 0.041, 11.33,  9.9, 3.6,  6.6,  9.0, 2.00, 9.8, 'OLR'),
    ('Thelma', 12.05, 13.30, 2.4, 11.5, 20.9, 23.0, 0.028, 12.56,  9.9, 4.5,  8.1, 10.8, 1.25, 9.1, 'OLR'),
    ('Thelma', 11.55, 13.30, 7.5, 11.7,  6.3, 10.5, 0.125, 12.63, 11.7, 9.9, None, None, 1.75, 4.2, 'ILR'),
]

# 4. Complete Quinn+ (2026, ApJ 997:363) Table 4 (70 mass-weighted m=2 episodes)
FIRE2_TABLE4 = [
    # m12i (7)
    ('m12i',  9.80, 10.80, 1.5, 8.1, 31.4, 35.6, 0.038,  9.89, 5.1, 3.3, 5.7,  7.8, 1.00, 6.6, 'CR'),
    ('m12i',  9.80, 10.80, 1.2, 7.8, 41.9, 44.0, 0.037, 10.04, 5.1, 2.7, 4.8,  6.3, 1.00, 6.6, 'CR'),
    ('m12i', 10.05, 12.05, 0.9, 8.4, 50.3, 58.6, 0.036, 10.74, 3.9, 2.1, 3.9,  5.4, 2.00, 7.5, 'CR'),
    ('m12i', 10.80, 12.30, 3.3, 9.0, 20.9, 23.0, 0.055, 11.65, 9.0, 4.5, 7.5, 10.2, 1.50, 5.7, 'OLR'),
    ('m12i', 11.80, 12.80, 1.2, 9.1, 41.9, 46.1, 0.016, 12.20, 4.5, 2.7, 4.8,  6.3, 1.00, 7.9, 'CR'),
    ('m12i', 12.30, 13.30, 4.8, 9.3, 16.8, 18.8, 0.045, 12.87, 9.3, 6.0, 9.9, 13.2, 1.00, 4.5, 'CR'),
    ('m12i', 11.05, 13.30, 2.1, 8.6, 27.2, 31.4, 0.043, 11.19, 3.9, 3.6, 6.3,  8.4, 2.25, 6.5, 'ILR'),
    # m12f (12)
    ('m12f',  7.80,  9.30, 2.1,  9.4, 31.4, 31.4, 0.049,  8.58,  3.0, 3.3,  5.7,  7.8, 1.50, 7.3, 'ILR'),
    ('m12f',  7.80,  9.30, 2.1,  9.2, 16.8, 18.8, 0.074,  8.27,  5.7, 5.4,  9.0, 12.0, 1.50, 7.1, 'ILR'),
    ('m12f',  8.55,  9.55, 2.1,  9.0, 46.1, 46.1, 0.030,  8.16,  2.1, 2.4,  4.2,  5.7, 1.00, 6.9, 'ILR'),
    ('m12f',  9.05, 10.05, 2.1,  9.2, 27.2, 29.3, 0.051,  8.66,  3.6, 3.6,  6.0,  8.1, 1.00, 7.1, 'ILR'),
    ('m12f',  9.05, 10.30, 2.1,  9.9, 50.3, 54.5, 0.038,  9.30,  3.3, 2.4,  3.9,  5.4, 1.25, 7.8, 'CR'),
    ('m12f',  9.80, 10.80, 2.1, 11.2, 33.5, 33.5, 0.033, 10.04,  6.3, 3.3,  5.7,  7.8, 1.00, 9.1, 'CR'),
    ('m12f', 10.55, 11.55, 3.6, 12.0, 18.8, 18.8, 0.059, 10.07, 12.0, 5.1,  8.7, 11.7, 1.00, 8.4, 'OLR'),
    ('m12f', 10.55, 11.80, 5.1, 12.0,  8.4, 10.5, 0.190, 11.11, 12.0, 9.0, None, None, 1.25, 6.9, 'ILR'),
    ('m12f', 11.55, 12.55, 2.1, 11.7, 33.5, 35.6, 0.033, 11.06,  3.6, 3.3,  5.7,  7.8, 1.00, 9.6, 'ILR'),
    ('m12f',  9.55, 12.80, 2.1, 11.2, 37.7, 50.3, 0.069,  9.97,  2.1, 3.0,  5.1,  6.9, 3.25, 9.1, 'ILR'),
    ('m12f', 12.30, 13.30, 3.0, 12.7, 20.9, 23.0, 0.050, 12.87,  5.4, 5.1,  8.7, 11.7, 1.00, 9.7, 'ILR'),
    ('m12f', 11.55, 13.05, 4.2, 12.9, 14.7, 20.9, 0.099, 12.45,  7.8, 6.6, 11.1, None, 1.50, 8.7, 'ILR'),
    # m12m (5)
    ('m12m',  9.05, 10.55, 1.5, 12.2, 23.0, 29.3, 0.060,  9.94,  9.3,  3.9,  7.5, 10.5, 1.50, 10.7, 'OLR'),
    ('m12m', 10.55, 11.55, 4.5, 12.3,  8.4, 10.5, 0.078, 10.72, 12.0, 11.4, None, None, 1.00,  7.8, 'ILR'),
    ('m12m', 10.80, 12.30, 1.5, 12.3, 41.9, 44.0, 0.028, 10.32,  7.5,  2.7,  5.1,  7.2, 1.50, 10.8, 'OLR'),
    ('m12m',  9.05, 13.30, 1.5, 12.3, 14.7, 33.5, 0.164,  9.20,  3.0,  4.8,  9.0, 12.3, 4.25, 10.8, 'ILR'),
    ('m12m', 11.30, 13.30, 3.9, 12.3, 14.7, 16.8, 0.064, 12.38, 12.3,  6.6, 11.7, None, 2.00,  8.4, 'CR'),
    # m12b (7)
    ('m12b',  9.30, 10.30, 2.1,  6.9, 25.1, 25.1, 0.054, 10.29,  5.7, 4.5,  7.5,  9.9, 1.00, 4.8, 'ILR'),
    ('m12b',  9.05, 10.30, 2.1,  6.1, 52.4, 54.5, 0.046,  9.07,  3.6, 2.7,  4.2,  5.7, 1.25, 4.0, 'CR'),
    ('m12b',  9.05, 10.55, 2.1,  6.6, 37.7, 41.9, 0.067,  8.94,  6.6, 3.3,  5.4,  6.9, 1.50, 4.5, 'OLR'),
    ('m12b', 10.55, 11.55, 3.0, 10.5, 29.3, 29.3, 0.064, 10.91, 10.5, 4.2,  6.9,  9.3, 1.00, 7.5, 'OLR'),
    ('m12b', 11.05, 12.30, 2.1, 10.2, 16.8, 16.8, 0.093, 11.60,  7.8, 6.3, 10.5, 14.1, 1.25, 8.1, 'ILR'),
    ('m12b', 10.30, 12.80, 2.7, 10.5, 23.0, 25.1, 0.104, 10.96,  7.5, 4.8,  8.1, 11.1, 2.50, 7.8, 'CR'),
    ('m12b', 11.30, 13.30, 2.1,  7.2, 46.1, 48.2, 0.028, 11.65,  3.3, 3.0,  5.1,  6.6, 2.00, 5.1, 'ILR'),
    # m12c (6)
    ('m12c',  9.30, 10.55, 1.5, 9.0, 25.1, 25.1, 0.046,  9.91, 7.8, 3.6, 6.3,  8.7, 1.25, 7.5, 'OLR'),
    ('m12c',  9.05, 11.55, 3.6, 9.0, 14.7, 20.9, 0.079, 11.74, 9.0, 5.4, 9.0, 12.3, 2.50, 5.4, 'CR'),
    ('m12c',  9.05, 11.80, 1.5, 9.0, 33.5, 35.6, 0.078, 10.04, 1.5, 2.7, 5.1,  6.9, 2.75, 7.5, 'ILR'),
    ('m12c', 11.55, 13.30, 1.5, 9.1, 29.3, 35.6, 0.039, 11.36, 7.5, 3.0, 5.4,  7.5, 1.75, 7.6, 'OLR'),
    ('m12c', 12.30, 13.30, 1.5, 9.9, 48.2, 48.2, 0.013, 12.96, 4.8, 2.1, 4.2,  5.7, 1.00, 8.4, 'CR'),
    ('m12c', 10.80, 13.05, 2.1, 9.6, 23.0, 25.1, 0.075, 11.50, 9.6, 4.2, 7.2,  9.6, 2.25, 7.5, 'OLR'),
    # Romeo (8)
    ('Romeo',  7.30,  9.55, 5.1, 11.4, 12.6, 12.6, 0.077,  8.70, 11.4, 6.6, 11.4, None, 2.25,  6.3, 'CR'),
    ('Romeo',  7.30,  9.80, 3.0, 11.1, 18.8, 20.9, 0.091,  7.95, 11.1, 4.8,  8.1, 11.1, 2.50,  8.1, 'OLR'),
    ('Romeo',  9.55, 11.05, 2.7, 12.1, 25.1, 27.2, 0.032, 10.65, 10.5, 3.6,  6.3,  8.7, 1.50,  9.4, 'OLR'),
    ('Romeo',  7.30, 11.55, 2.4, 11.1, 25.1, 33.5, 0.064,  8.60,  6.9, 3.3,  6.0,  8.1, 4.25,  8.7, 'CR'),
    ('Romeo', 10.05, 12.05, 4.2, 12.6, 16.8, 20.9, 0.054, 10.68, 12.6, 5.1,  8.7, 11.7, 2.00,  8.4, 'OLR'),
    ('Romeo', 11.80, 12.80, 2.7, 12.8, 25.1, 25.1, 0.022, 12.26,  9.0, 3.9,  6.9,  9.6, 1.00, 10.1, 'OLR'),
    ('Romeo', 11.30, 13.30, 4.8, 12.9, 10.5, 18.8, 0.054, 12.45,  8.1, 6.9, 12.0, None, 2.00,  8.1, 'ILR'),
    ('Romeo', 11.55, 13.30, 1.5,  6.9, 52.4, 56.5, 0.023, 12.95,  1.5, 2.1,  3.6,  5.1, 1.75,  5.4, 'ILR'),
    # Juliet (6)
    ('Juliet',  8.55, 10.30, 0.3, 7.2, 35.6, 37.7, 0.040,  8.91, 1.8, 3.0, 5.1, 6.9, 1.75, 6.9, 'ILR'),
    ('Juliet', 10.30, 11.55, 3.6, 3.9, 52.4, 58.6, 0.016, 10.98, 3.6, 2.1, 3.9, 5.4, 1.25, 0.3, 'CR'),
    ('Juliet',  9.80, 11.80, 1.5, 7.1, 41.9, 44.0, 0.024,  9.84, 2.1, 2.4, 4.5, 6.3, 2.00, 5.6, 'ILR'),
    ('Juliet',  8.55, 12.05, 3.0, 7.2, 23.0, 31.4, 0.027, 11.43, 6.3, 3.9, 6.6, 9.0, 3.50, 4.2, 'CR'),
    ('Juliet', 11.30, 12.30, 3.3, 4.5, 48.2, 52.4, 0.012, 11.84, 3.9, 2.4, 4.2, 5.7, 1.00, 1.2, 'CR'),
    ('Juliet', 11.80, 13.30, 0.3, 6.9, 35.6, 37.7, 0.014, 12.01, 6.3, 3.0, 5.1, 7.2, 1.50, 6.6, 'OLR'),
    # Romulus (8)
    ('Romulus',  8.05,  9.05, 4.5, 11.1, 10.5, 14.7, 0.072,  8.61,  8.1, 7.5, 12.3, None, 1.00,  6.6, 'ILR'),
    ('Romulus',  8.05,  9.30, 2.1,  9.9, 35.6, 41.9, 0.055,  8.48,  3.0, 3.0,  5.4,  7.5, 1.25,  7.8, 'ILR'),
    ('Romulus',  8.80,  9.80, 3.0, 10.8, 27.2, 29.3, 0.044,  8.32,  9.3, 3.9,  6.9,  9.3, 1.00,  7.8, 'OLR'),
    ('Romulus',  9.30, 10.55, 2.7, 11.4, 31.4, 33.5, 0.031,  9.93,  6.3, 3.6,  6.0,  8.4, 1.25,  8.7, 'CR'),
    ('Romulus',  8.05, 11.05, 0.3, 11.3, 12.6, 23.0, 0.106,  8.43,  8.1, 6.0,  9.9, 13.5, 3.00, 11.0, 'CR'),
    ('Romulus', 10.55, 11.80, 3.0, 12.3, 31.4, 33.5, 0.034, 10.87,  9.6, 3.6,  6.0,  8.4, 1.25,  9.3, 'OLR'),
    ('Romulus', 11.80, 13.05, 2.4, 12.8, 35.6, 37.7, 0.020, 11.31,  3.0, 3.3,  5.7,  7.8, 1.25, 10.4, 'ILR'),
    ('Romulus',  9.55, 13.30, 4.5, 14.1, 18.8, 25.1, 0.067, 12.58, 13.8, 5.1,  8.7, 11.7, 3.75,  9.6, 'OLR'),
    # Remus (7)
    ('Remus',  8.80,  9.80, 2.1, 10.0, 25.1, 27.2, 0.042,  8.37, 9.0, 3.3, 5.7,  7.8, 1.00, 7.9, 'OLR'),
    ('Remus',  7.80, 10.05, 1.8, 10.0, 27.2, 33.5, 0.039,  8.40, 8.1, 3.0, 5.1,  6.9, 2.25, 8.2, 'OLR'),
    ('Remus',  9.55, 10.55, 2.4,  4.5, 52.4, 56.5, 0.018,  9.86, 3.3, 1.8, 3.0,  4.5, 1.00, 2.1, 'CR'),
    ('Remus', 11.30, 12.55, 1.8,  3.9, 50.3, 52.4, 0.010, 11.55, 1.8, 2.1, 3.6,  4.8, 1.25, 2.1, 'ILR'),
    ('Remus', 10.55, 12.55, 1.8, 10.9, 27.2, 35.6, 0.027, 10.28, 8.1, 3.0, 5.1,  6.9, 2.00, 9.1, 'OLR'),
    ('Remus',  7.30, 13.30, 2.7,  9.9, 14.7, 25.1, 0.071,  8.30, 9.9, 4.2, 7.2,  9.9, 6.00, 7.2, 'OLR'),
    ('Remus', 12.30, 13.30, 3.9, 12.0, 12.6, 16.8, 0.029, 12.65, 7.5, 5.4, 9.3, 12.6, 1.00, 8.1, 'CR'),
    # Thelma (4)
    ('Thelma', 10.55, 11.55, 2.1,  9.3, 50.3, 52.4, 0.021, 11.02,  4.5, 2.1,  3.6,  5.1, 1.00, 7.2, 'OLR'),
    ('Thelma', 11.05, 13.30, 1.8, 11.0, 18.8, 23.0, 0.040, 11.29, 10.2, 4.5,  8.1, 10.8, 2.25, 9.2, 'OLR'),
    ('Thelma', 10.30, 13.30, 1.5, 11.1, 27.2, 33.5, 0.039, 11.16,  7.5, 3.3,  6.0,  8.4, 3.00, 9.6, 'OLR'),
    ('Thelma', 11.30, 13.05, 4.5, 11.4,  8.4, 10.5, 0.081, 12.60, 11.4, 8.4, 13.8, None, 1.75, 6.9, 'CR'),
]

# 5. Auriga Superstars Halos 6, 18, 25:
#    - Au-6: Pakmor+ (2025, arXiv:2507.22104) Table 2 (Stars x64: M*=5.3e10, SFR=1.8,
#      Vc=203 km/s, Rd=5.30 kpc, H=0.99 kpc, sigR8=49 km/s, sigZ8=39 km/s) + Grand+ (2017,
#      arXiv:1610.01159) Table 1 (Md=3.315e10, fgas=0.193) + Grand+ (2026, arXiv:2602.15108)
#      Sec. 3.1 & Fig. 3 (weak bar A2~0.3 in Superstars, Asp=0.06 in last Gyr, flat Vc~203 km/s).
#    - Au-18: Grand+ (2017) Table 1 & Fig. 12 (Md=5.205e10, Rd=3.72 kpc, fgas=0.130,
#      z=0 Vc4=260, Vc8=255 km/s; z~0.25 barred epoch Vc~275/270 in Grand+ 2026 Fig. 3;
#      sigR8=45, sigZ8=30 km/s conservative lower envelope of Grand+ 2017 Fig. 9) +
#      Fragkoudi+ (2025, arXiv:2406.09453) Table 1 (Rb=5.33 kpc) + Grand+ (2026) Sec. 3.1 & Fig. 3
#      (Abar~0.50, Om_bar~55 km/s/kpc, Asp=0.05).
#    - Au-25: Grand+ (2017) Table 1 & Fig. 12 (Md=2.475e10, Rd=6.70 kpc, fgas=0.343,
#      Vc4=175, Vc8=185 km/s, consistent with Grand+ 2026 Fig. 3; sigR8=45, sigZ8=30 km/s
#      conservative lower envelope of Grand+ 2017 Fig. 9) + Fragkoudi+ (2025)
#      Table 1 (Abar=0.28, Rb=1.77 kpc) + Grand+ (2026) Fig. 3 (Asp=0.17).
AURIGA_HALOS = [
    dict(name='Au-6',  Md=3.315e10, Rd=5.30, Vc4=203.0, Vc8=203.0, sigR8=49.0, sigZ8=39.0,
         H=0.99, SFR=1.8, Mstar=5.30e10, fgas=0.193, Abar=0.30, Rb=0.0,
         Om_bar=31.0, Asp=0.06, eps_kpc=0.125),
    dict(name='Au-18', Md=5.205e10, Rd=3.72, Vc4=260.0, Vc8=255.0, sigR8=45.0, sigZ8=30.0,
         H=0.80, SFR=3.0, Mstar=8.04e10, fgas=0.130, Abar=0.50, Rb=5.33,
         Om_bar=55.0, Asp=0.05, eps_kpc=0.125),
    dict(name='Au-25', Md=2.475e10, Rd=6.70, Vc4=175.0, Vc8=185.0, sigR8=45.0, sigZ8=30.0,
         H=0.90, SFR=2.5, Mstar=3.14e10, fgas=0.343, Abar=0.28, Rb=1.77,
         Om_bar=26.1, Asp=0.17, eps_kpc=0.125),
]


# =============================================================================
# CORE PHYSICS SOLVERS & HELPERS
# =============================================================================

def groove_ft(k, w, c, b):
    """Cauchy-residue Fourier transform H(k)/H(0) of Lorentzian groove response."""
    k = np.asarray(k, dtype=float)
    out = np.empty_like(k)
    m_neg = k <= 0.0
    kn = k[m_neg]
    out[m_neg] = np.exp(kn * w) * (1.0 - kn * (w + b / c))
    m_pos = ~m_neg
    if np.any(m_pos):
        kp = k[m_pos]
        r = b / (c * w)
        kw = kp * w
        if abs(r - 1.0) < 1e-4:
            vals = []
            for rr in (1.0 - 1e-4, 1.0 + 1e-4):
                t1 = -4.0 * rr / (1.0 - rr)**2 * np.exp(-rr * kw)
                t2 = ((1.0 + rr)**2 / (1.0 - rr)**2) * np.exp(-kw) * (1.0 + (1.0 - rr) * kw)
                vals.append(t1 + t2)
            out[m_pos] = 0.5 * (vals[0] + vals[1])
        else:
            t1 = -4.0 * r / (1.0 - r)**2 * np.exp(-r * kw)
            t2 = ((1.0 + r)**2 / (1.0 - r)**2) * np.exp(-kw) * (1.0 + (1.0 - r) * kw)
            out[m_pos] = t1 + t2
    return out


def solve_jt_groove(m, Q, X_m, D, wx_over_R, Gamma=1.0, r_soft_over_R=0.0,
                    t_max_kap=16.0, N_grid=161):
    """
    Self-consistent Laplace-damped Julian-Toomre (1966) / Binney (2020) /
    Hamilton, Modak & Tremaine (2025) shearing-sheet groove dispersion solver
    (no fitted growth-rate parameters).
    """
    gamma = 2.0 / np.sqrt(4.0 - 2.0 * Gamma)
    kap_over_Om = 2.0 / gamma
    twoA_over_kap = 0.5 * Gamma * gamma
    ky_over_kc = 1.0 / X_m
    ka_crit = 3.3583 / (2.0 * np.pi) * np.sqrt(2.0) * Q
    kya = ka_crit * ky_over_kc
    ky_rsoft = m * r_soft_over_R

    tau = np.linspace(-t_max_kap, t_max_kap, N_grid)
    dtau = tau[1] - tau[0]
    u = twoA_over_kap * tau
    KR = np.sqrt(u**2 + gamma**2)
    phi = np.arctan2(gamma, u)

    tau_i, tau_j = tau[:, None], tau[None, :]
    KR_i, KR_j = KR[:, None], KR[None, :]
    phi_i, phi_j = phi[:, None], phi[None, :]
    u_j = u[None, :]

    theta = (tau_i - tau_j) + (phi_i - phi_j)
    calK_sq = KR_i**2 + KR_j**2 - 2.0 * KR_i * KR_j * np.cos(theta)
    soft_j = np.exp(-ky_rsoft * np.sqrt(1.0 + u_j**2))

    K0_mat = (ky_over_kc * KR_i * KR_j / np.sqrt(1.0 + u_j**2)) * np.sin(theta) * np.exp(-0.25 * kya**2 * calK_sq) * soft_j
    K0_mat = np.tril(K0_mat, k=-1)
    W = np.ones_like(K0_mat) * dtau
    W[:, 0] *= 0.5
    dtau_diff = np.maximum(tau_i - tau_j, 0.0)

    G_gyro = np.exp(-0.25 * (kya * KR)**2)
    G_bare_sq = i0e(0.5 * (kya * KR)**2)
    inv_r = np.exp(-ky_rsoft * np.sqrt(1.0 + u**2)) / np.sqrt(1.0 + u**2)

    def K_dressed(beta_over_Om):
        beta_over_kap = beta_over_Om / kap_over_Om
        K_lap = K0_mat * np.exp(-beta_over_kap * dtau_diff)
        Amat = np.eye(N_grid) - K_lap * W
        G_w = groove_ft(m * u, wx_over_R, m * Gamma, beta_over_Om)
        G_w_rec = groove_ft(-m * u, wx_over_R, m * Gamma, beta_over_Om)
        hat_E = G_gyro * G_w
        hat_S = np.linalg.solve(Amat, (K_lap * W) @ hat_E)
        K_bare = 0.5 * np.trapezoid(inv_r * G_bare_sq * G_w * G_w_rec, u)
        K_wake = 0.5 * np.trapezoid(inv_r * G_gyro * G_w_rec * hat_S, u)
        return K_bare, K_wake, K_bare + K_wake

    def residual(b):
        _, _, Ktot = K_dressed(b)
        rhs = np.sqrt(max(0.0, (2.0 * m * Gamma / X_m) * Ktot * D * wx_over_R)) - m * Gamma * wx_over_R
        return b - rhs

    if residual(0.0) >= 0.0:
        kb, kw, kt = K_dressed(0.0)
        return dict(beta_over_Om=0.0, K_bare=kb, K_wake=kw, K_tot=kt, unstable=False)
    b_sol = brentq(residual, 0.0, 2.5, xtol=1e-5)
    kb, kw, kt = K_dressed(b_sol)
    return dict(beta_over_Om=b_sol, K_bare=kb, K_wake=kw, K_tot=kt, unstable=True)


def romeo_wiegert_qeff(TsQs, TgQg, sR, sg):
    """Romeo & Wiegert (2011, MNRAS 416, 1191, Eq. 9) two-branch effective Q."""
    W = 2.0 * sR * sg / (sR**2 + sg**2)
    if TsQs >= TgQg:
        return 1.0 / (W / TsQs + 1.0 / TgQg)
    return 1.0 / (1.0 / TsQs + W / TgQg)


def groove_survival_budgets(R_kpc, Vc_kms, Q, X2, D0=0.35, w0_over_R=0.03,
                            Gamma=1.0, r_soft_kpc=0.004, Ne=4.0,
                            Dv_emp=540.0, f_cold=0.25, m=2):
    """
    Evaluate diffusive heating ceiling d(sig_phi^2)/dt|_max, empirical gain G_diff,
    and star-formation refilling gain G_SF at the actual stated radius R_kpc,
    circular velocity Vc_kms, shear Gamma, and softening r_soft_kpc.
    """
    rr = solve_jt_groove(m, Q, X2, D0, w0_over_R, Gamma=Gamma,
                         r_soft_over_R=r_soft_kpc / R_kpc, N_grid=161)
    K0 = rr['K_tot']
    wm = np.sqrt((2.0 * K0 * D0 * w0_over_R) / (m * Gamma * X2))
    # General-Gamma factor: m * Gamma * (2 - Gamma)^2 * Vc^3 / R
    pref_diff = m * Gamma * (2.0 - Gamma)**2 * (Vc_kms**3 / R_kpc) * KMS_KPC_TO_GYR
    w_fac = max(0.0, wm - w0_over_R)**2 * (wm + 2.0 * w0_over_R)
    dsig2_max = pref_diff / (3.0 * Ne) * w_fac
    G_diff_emp = pref_diff / (3.0 * Dv_emp) * w_fac

    Om_gyr = (Vc_kms / R_kpc) * KMS_KPC_TO_GYR
    D_crit = (m * Gamma * X2 / (2.0 * K0)) * w0_over_R
    bmax_phys = np.sqrt((2.0 * m * Gamma / X2) * K0 * D0 * w0_over_R) * Om_gyr
    ratio_d = min(1.0, D_crit / D0)
    sf_fac = max(0.0, 1.0 - np.sqrt(ratio_d))**2 * (2.0 + np.sqrt(ratio_d))
    G_sf_steady = (D0 * bmax_phys / (3.0 * (0.035 / f_cold))) * sf_fac
    G_sf_bursty = (D0 * bmax_phys / (3.0 * (0.500 / f_cold))) * sf_fac
    ssfr_max = f_cold * (D0 * bmax_phys / (3.0 * Ne)) * sf_fac
    return dict(
        beta_over_Om=rr['beta_over_Om'], K_bare=rr['K_bare'],
        K_wake=rr['K_wake'], K_tot=K0, wm_over_R=wm, D_crit=D_crit,
        dsig2_max=dsig2_max, G_diff_emp=G_diff_emp,
        G_sf_steady=G_sf_steady, G_sf_bursty=G_sf_bursty, ssfr_max=ssfr_max,
    )


def partial_rank_corr(x, y, z):
    """Partial Spearman rank correlation r(x, y | z) with two-sided t-test (df = n - 3)."""
    rx, ry, rz = rankdata(x), rankdata(y), rankdata(z)
    ex = rx - np.polyval(np.polyfit(rz, rx, 1), rz)
    ey = ry - np.polyval(np.polyfit(rz, ry, 1), rz)
    r = float(np.corrcoef(ex, ey)[0, 1])
    df = len(rx) - 3
    t_stat = r * np.sqrt(df / max(1e-15, 1.0 - r**2))
    p_val = float(2.0 * t_dist.sf(abs(t_stat), df))
    return r, p_val


def p_pair_uniform_log(s, d, B):
    """Integral of triangular difference PDF (1/B)(1 - |z|/B) over [s-d, s+d]."""
    lo = max(-B, s - d)
    hi = min(B, s + d)
    if hi <= lo:
        return 0.0
    def antideriv(z):
        return (z / B) - np.sign(z) * (z**2) / (2.0 * B**2)
    return float(antideriv(hi) - antideriv(lo))


# =============================================================================
# MAIN VERIFICATION PIPELINE
# =============================================================================

def main():
    t_start = time.perf_counter()

    # -------------------------------------------------------------------------
    # SECTION 1: CONTOUR INTEGRAL, SC22 TABLE 2 VALIDATION & HAMILTON CALIBRATION
    # -------------------------------------------------------------------------
    print("=" * 88)
    print("SECTION 1: LAPLACE-JT GROOVE DISPERSION VALIDATION (SELLWOOD & CARLBERG 2022)")
    print("=" * 88)

    wL_t, c_t, b_t, D_t = 0.2, 0.282, 0.046, 0.4
    re_num, _ = quad(lambda j: (2*D_t*wL_t**2*j / (j**2 + wL_t**2)**2) * (c_t*j / (c_t**2*j**2 + b_t**2)), -60, 60, limit=250)
    im_num, _ = quad(lambda j: (2*D_t*wL_t**2*j / (j**2 + wL_t**2)**2) * (-b_t / (c_t**2*j**2 + b_t**2)), -60, 60, limit=250)
    an_val = np.pi * D_t * c_t * wL_t / (b_t + c_t * wL_t)**2
    assert abs(re_num - an_val) / an_val < 1e-6 and abs(im_num) < 1e-10
    print(f"  Lorentzian contour integral check: rel_err = {abs(re_num - an_val)/an_val:.2e} (PASS)")

    I0_t = np.pi * c_t * wL_t / (b_t + c_t * wL_t)**2
    for kt in (-2.0, 2.0):
        rq, _ = quad(lambda x: 2*wL_t**2*x*(c_t*x*np.cos(kt*x) - b_t*np.sin(kt*x))/((x**2+wL_t**2)**2*(c_t**2*x**2+b_t**2)), -60, 60, limit=300)
        assert abs(rq / I0_t - float(groove_ft(kt, wL_t, c_t, b_t))) < 1e-6

    errs_m2 = []
    c_sc_list = []
    for m, Q, wL, Omp, b_obs, a2_obs in SC22_RUNS:
        res = solve_jt_groove(m=m, Q=Q, X_m=4.0/m, D=0.4, wx_over_R=wL/6.5,
                              Gamma=1.0, r_soft_over_R=0.05/6.5, N_grid=181)
        b_pred = res['beta_over_Om'] / 6.5
        rel_err = (b_pred - b_obs) / b_obs
        if m == 2:
            errs_m2.append(abs(rel_err))
            c_sc = a2_obs * 0.5 / (b_obs / Omp)**2
            c_sc_list.append(c_sc)
            print(f"  m={m} Q={Q:.1f} wL={wL:.2f}: beta_JT={b_pred:.4f} vs SC22={b_obs:.4f} ({rel_err:+5.1%}) | Kw={res['K_wake']:.2f} | a2_obs={a2_obs:.3f} -> C_SC={c_sc:.3f}")
        else:
            print(f"  m={m} Q={Q:.1f} wL={wL:.2f}: beta_JT={b_pred:.4f} vs SC22={b_obs:.4f} ({rel_err:+5.1%})")

    mean_err_m2 = float(np.mean(errs_m2))
    max_err_m2 = float(np.max(errs_m2))
    C_SC = float(np.mean(c_sc_list))
    C_SC_sd = float(np.std(c_sc_list))
    assert mean_err_m2 < 0.05 and max_err_m2 < 0.08
    c_wkb_pref = 32768.0 / (81.0 * np.pi**4)
    print(f"  SC22 Table 2 m=2 mean |rel_err| = {100*mean_err_m2:.1f}% (max {100*max_err_m2:.1f}%, no fitted parameters)")
    print(f"  Hamilton (2024) calibrated coeff: C_SC = {C_SC:.3f} +/- {C_SC_sd:.3f} (factor {c_wkb_pref/np.tan(np.radians(35))/C_SC:.2f}x below full-mixing WKB at alpha=35 deg)")

    # -------------------------------------------------------------------------
    # SECTION 2: DIFFUSIVE & STAR-FORMATION QUENCHING BOUNDS AT ACTUAL (R, V_c)
    # -------------------------------------------------------------------------
    print("\n" + "=" * 88)
    print("SECTION 2: DIFFUSIVE & SF QUENCHING BOUNDS AT STATED RADII AND EACH DISC'S V_c")
    print("=" * 88)

    # 2a. Verify closed-form G_diff & G_SF against full time-dependent Laplace-JT quadrature
    #     for both flat (Gamma=1.0) and slightly declining (Gamma=1.08) rotation curves
    for Gam_t in (1.0, 1.08):
        Q_b, X2_b, D0_b, w0_b = 1.5, 2.0, 0.35, 0.03
        res_b = solve_jt_groove(2, Q_b, X2_b, D0_b, w0_b, Gamma=Gam_t, r_soft_over_R=0.001, N_grid=161)
        K0_b = res_b['K_tot']
        wmax_b = np.sqrt((2.0 * K0_b * D0_b * w0_b) / (2.0 * Gam_t * X2_b))
        dLL_test = 1e-4  # dimensionless D_LL / (J_*^2 Om_*)
        G_diff_an = (2.0 * Gam_t * (2.0 - Gam_t)**2 / (6.0 * dLL_test)) * (wmax_b - w0_b)**2 * (wmax_b + 2.0 * w0_b)
        w_grid = np.linspace(w0_b, 0.30, 35)
        b_w_grid = np.array([solve_jt_groove(2, Q_b, X2_b, D0_b * w0_b / ww, ww, Gamma=Gam_t, r_soft_over_R=0.001, N_grid=141)['beta_over_Om'] for ww in w_grid])
        # dt * Om_* = (2 - Gamma)^2 * (wx/R) d(wx/R) / dLL_test
        G_diff_num = float(np.trapezoid(b_w_grid * (2.0 - Gam_t)**2 * w_grid / dLL_test, w_grid))
        diff_ratio = G_diff_num / G_diff_an
        assert 1.00 < diff_ratio < 1.15
        D_crit_b = (2.0 * Gam_t * X2_b / (2.0 * K0_b)) * w0_b
        bmax_sf_b = np.sqrt((4.0 * Gam_t / X2_b) * K0_b * D0_b * w0_b)
        gsf_test = 0.01
        G_sf_an = (D0_b * bmax_sf_b / (3.0 * gsf_test)) * (1.0 - np.sqrt(D_crit_b / D0_b))**2 * (2.0 + np.sqrt(D_crit_b / D0_b))
        D_grid = np.linspace(D0_b, 0.0, 25)
        b_d_grid = np.array([solve_jt_groove(2, Q_b, X2_b, dd, w0_b, Gamma=Gam_t, r_soft_over_R=0.001, N_grid=141)['beta_over_Om'] for dd in D_grid])
        G_sf_num = float(np.trapezoid(b_d_grid[::-1], D_grid[::-1]) / gsf_test)
        sf_ratio = G_sf_num / G_sf_an
        assert 1.00 < sf_ratio < 1.15
        print(f"  Closed-form vs full JT quadrature (Gamma={Gam_t:.2f}):")
        print(f"    G_diff: an={G_diff_an:.2f}, num={G_diff_num:.2f} (ratio={diff_ratio:.3f}) | G_SF: an={G_sf_an:.2f}, num={G_sf_num:.2f} (ratio={sf_ratio:.3f})")

    # 2b. Bare DM collisional scattering across suites at R=4 and R=8 kpc using each suite's V_c
    #     Binney & Tremaine (2008) Eq. (7.92a): D[(dv_par)^2] = (8*pi*G^2*rho_DM*m_DM*lnL / V_c) * G_Ch(X)
    G_ch = (erf(1.0) - (2.0 / np.sqrt(np.pi)) * np.exp(-1.0)) / 2.0
    Dv_gmc_1e6 = 0.25 * (4.0 * np.pi * G_KPC**2 * 1.0e7 * 1e6 * np.log(0.5 / 0.05) / (0.6 * 35.0)) * KMS_KPC_TO_GYR
    Dv_fire2_emp = 32.0**2 - 22.0**2  # 540.0 (km/s)^2/Gyr (McCluskey+2024 Late-Disk young-star azimuthal heating)
    print("\n  Bare DM collisional diffusion rates at R=4 and R=8 kpc (suite-specific V_c):")
    dm_rates_r8 = {}
    for sname, ms, mdm, eps, Vc_s, Vdm_s in [
        ('TNG50-1',           8.5e4, 4.5e5, 0.288, 220.0, 145.0),
        ('Auriga L4',         5.0e4, 3.0e5, 0.369, 203.0, 140.0),
        ('Auriga Superstars', 8.0e2, 5.0e4, 0.125, 203.0, 140.0),
        ('FIRE-2 Latte',      5.0e3, 3.5e4, 0.040, 255.0, 155.0),
        ('FIRE-2 ELVIS',      2.5e3, 2.0e4, 0.040, 240.0, 145.0),
    ]:
        vals = {}
        for R_ev in (4.0, 8.0):
            rho_dm = Vdm_s**2 / (4.0 * np.pi * G_KPC * R_ev**2)
            vals[R_ev] = G_ch * (8.0 * np.pi * G_KPC**2 * rho_dm * mdm * np.log(R_ev / eps) / Vc_s) * KMS_KPC_TO_GYR
        dm_rates_r8[sname] = vals[8.0]
        print(f"    {sname:18s} (Vc={Vc_s:3.0f} km/s): R=4 kpc -> {vals[4.0]:5.2f}, R=8 kpc -> {vals[8.0]:5.2f} (km/s)^2/Gyr")
    print(f"    GMCs (M_GMC=1e6 Msun)        : {Dv_gmc_1e6:5.1f} (km/s)^2/Gyr")
    print(f"    FIRE-2 Late-Disk empirical   : {Dv_fire2_emp:5.1f} (km/s)^2/Gyr")
    assert max(dm_rates_r8.values()) < 5.0

    # 2c. Reference cool inner disc benchmark at R=4 kpc (plus R=6, 8 kpc scaling)
    print("\n  Cool inner-disc benchmark (Q=1.5, X2=2.0, D0=0.35, w0/R=0.03, Vc=250 km/s):")
    cool_bench = {}
    for R_ev in (4.0, 6.0, 8.0):
        m_ev = groove_survival_budgets(R_ev, 250.0, 1.5, 2.0, D0=0.35, r_soft_kpc=0.004)
        cool_bench[R_ev] = m_ev
        print(f"    R={R_ev:.0f} kpc: d(sig_phi^2)/dt_max={m_ev['dsig2_max']:6.1f}, G_diff(540)={m_ev['G_diff_emp']:5.2f} | "
              f"G_SF(0.035)={m_ev['G_sf_steady']:4.1f}, G_SF(0.50)={m_ev['G_sf_bursty']:4.2f}")
    assert cool_bench[4.0]['G_diff_emp'] > 25.0 and cool_bench[4.0]['G_sf_steady'] > 25.0 and cool_bench[4.0]['G_sf_bursty'] < 4.0

    # 2d. All 10 FIRE-2 galaxies at R=4 kpc and R=8 kpc using EACH galaxy's actual
    #     (Vc, Gamma, Q_*, X2_*) directly from the FIRE-2 table (+ thickness & cold gas at R=8)
    print("\n  FIRE-2 per-galaxy diffusive & SF budgets (N_e=4, actual Vc(R), Gamma, Q_*, X2_*):")
    print(f"  {'Galaxy':8s} {'Gam':>4s} | {'R=4 (D=0.35)':^18s} | {'R=8 (D=0.25)':^16s} | {'R=8 (D=0.35)':^16s} | {'R=8 T*Q*':^14s} | {'R=8 +gas(Tg=1.5/1.0)':^22s} | {'R=8 G_SF(0.035/0.5)'}")
    f2_r4_35, f2_r8_25, f2_r8_35, f2_r8_th, f2_r8_g15, f2_r8_g10 = [], [], [], [], [], []
    f2_r8_gsf_st, f2_r8_gsf_bu = [], []
    for gal, g in FIRE2_GALAXIES.items():
        Gam = 1.0 - np.log(g['Vc8'] / g['Vc4']) / np.log(2.0)
        kap_rat = np.sqrt(4.0 - 2.0 * Gam)
        kap4 = kap_rat * g['Vc4'] / 4.0
        kap8 = kap_rat * g['Vc8'] / 8.0
        X2_4 = kap4**2 * 4.0 / (4.0 * np.pi * G_KPC * g['Sig4'])
        X2_8 = kap8**2 * 8.0 / (4.0 * np.pi * G_KPC * g['Sig8'])
        b4 = groove_survival_budgets(4.0, g['Vc4'], g['Qs4'], X2_4, D0=0.35, Gamma=Gam, r_soft_kpc=0.004)
        b8_25 = groove_survival_budgets(8.0, g['Vc8'], g['Qs8'], X2_8, D0=0.25, Gamma=Gam, r_soft_kpc=0.004)
        b8_35 = groove_survival_budgets(8.0, g['Vc8'], g['Qs8'], X2_8, D0=0.35, Gamma=Gam, r_soft_kpc=0.004)
        T_s = 0.8 + 0.7 * g['sz_sr']
        b8_th = groove_survival_budgets(8.0, g['Vc8'], T_s * g['Qs8'], X2_8, D0=0.35, Gamma=Gam, r_soft_kpc=0.004)
        # Two-component Romeo & Wiegert (2011) Eq. 9 with cold gas (sig_g=10 km/s)
        sR8 = g['Qs8'] * 3.3583 * G_KPC * g['Sig8'] / kap8
        sg = 10.0
        Sig_g = g['Sig8'] * g['fgas_mid'] / (1.0 - g['fgas_mid'])
        Q_g = sg * kap8 / (np.pi * G_KPC * Sig_g)
        X2_tot = X2_8 * (1.0 - g['fgas_mid'])
        Qeff_15 = romeo_wiegert_qeff(T_s * g['Qs8'], 1.5 * Q_g, sR8, sg)
        Qeff_10 = romeo_wiegert_qeff(T_s * g['Qs8'], 1.0 * Q_g, sR8, sg)
        b8_g15 = groove_survival_budgets(8.0, g['Vc8'], Qeff_15, X2_tot, D0=0.35, Gamma=Gam, r_soft_kpc=0.004)
        b8_g10 = groove_survival_budgets(8.0, g['Vc8'], Qeff_10, X2_tot, D0=0.35, Gamma=Gam, r_soft_kpc=0.004)

        f2_r4_35.append((gal, b4['dsig2_max'], b4['G_diff_emp']))
        f2_r8_25.append((gal, b8_25['dsig2_max'], b8_25['G_diff_emp']))
        f2_r8_35.append((gal, b8_35['dsig2_max'], b8_35['G_diff_emp']))
        f2_r8_th.append((gal, b8_th['dsig2_max'], b8_th['G_diff_emp']))
        f2_r8_g15.append((gal, b8_g15['dsig2_max'], b8_g15['G_diff_emp']))
        f2_r8_g10.append((gal, b8_g10['dsig2_max'], b8_g10['G_diff_emp']))
        f2_r8_gsf_st.append(b8_35['G_sf_steady'])
        f2_r8_gsf_bu.append(b8_35['G_sf_bursty'])
        print(f"  {gal:8s} {Gam:4.2f} | {b4['dsig2_max']:6.1f} (G={b4['G_diff_emp']:5.2f}) | "
              f"{b8_25['dsig2_max']:5.1f} (G={b8_25['G_diff_emp']:4.2f}) | "
              f"{b8_35['dsig2_max']:5.1f} (G={b8_35['G_diff_emp']:4.2f}) | "
              f"{b8_th['dsig2_max']:5.1f} ({b8_th['G_diff_emp']:4.2f}) | "
              f"{b8_g15['dsig2_max']:6.1f}({b8_g15['G_diff_emp']:4.2f})/{b8_g10['dsig2_max']:6.1f}({b8_g10['G_diff_emp']:5.2f}) | "
              f"{b8_35['G_sf_steady']:4.1f} / {b8_35['G_sf_bursty']:4.2f}")

    n_r4_pass = sum(x[2] >= 4.0 for x in f2_r4_35)
    n_r8_25_fail = sum(x[2] < 4.0 for x in f2_r8_25)
    n_r8_35_fail = sum(x[2] < 4.0 for x in f2_r8_35)
    n_r8_th_fail = sum(x[2] < 4.0 for x in f2_r8_th)
    n_r8_g15_fail = sum(x[2] < 4.0 for x in f2_r8_g15)
    n_r8_g10_fail = sum(x[2] < 4.0 for x in f2_r8_g10)
    print(f"  FIRE-2 summary (10-galaxy medians; pass/fail at N_e=4):")
    print(f"                  R=4 (D=0.35): {n_r4_pass}/10 pass (10-gal med dsig_max={np.median([x[1] for x in f2_r4_35]):.1f}, med G={np.median([x[2] for x in f2_r4_35]):.2f})")
    print(f"                  R=8 (D=0.25): {n_r8_25_fail}/10 fail (10-gal med dsig_max={np.median([x[1] for x in f2_r8_25]):.1f}, med G={np.median([x[2] for x in f2_r8_25]):.2f})")
    print(f"                  R=8 (D=0.35): {n_r8_35_fail}/10 fail bare (10-gal med dsig_max={np.median([x[1] for x in f2_r8_35]):.1f}, med G={np.median([x[2] for x in f2_r8_35]):.2f}); {n_r8_th_fail}/10 fail w/thickness")
    print(f"                  R=8 +gas(D=0.35): {n_r8_g15_fail}/10 fail (Tg=1.5), {n_r8_g10_fail}/10 fail (Tg=1.0); only m12m & Romulus clear G>=4")
    # N_e sensitivity audit across N_e in {3, 4, 5, 6}
    for Ne_chk in (3.0, 4.0, 5.0, 6.0):
        p_r4 = sum(x[2] >= Ne_chk for x in f2_r4_35)
        f_r8_25 = sum(x[2] < Ne_chk for x in f2_r8_25)
        f_r8_35 = sum(x[2] < Ne_chk for x in f2_r8_35)
        f_r8_th = sum(x[2] < Ne_chk for x in f2_r8_th)
        f_r8_g15 = sum(x[2] < Ne_chk for x in f2_r8_g15)
        f_r8_g10 = sum(x[2] < Ne_chk for x in f2_r8_g10)
        print(f"                  N_e={Ne_chk:.0f} check: R=4 pass={p_r4}/10 | R=8 fail: D=0.25:{f_r8_25}/10, D=0.35:{f_r8_35}/10, thick:{f_r8_th}/10, +gas(1.5/1.0):{f_r8_g15}/{f_r8_g10}/10")
    assert n_r4_pass == 9 and n_r8_25_fail == 10 and n_r8_35_fail == 9 and n_r8_th_fail == 10
    assert n_r8_g15_fail == 8 and n_r8_g10_fail == 8

    # 2e. Auriga Superstars Halos 6, 18, 25 diffusive & SF budgets at actual R and V_c(R)
    print("\n  Auriga Superstars diffusive & SF budgets at actual R and V_c(R) (D0=0.35, eps=0.125 kpc):")
    au6_r8_bare = au6_r8_thick = None
    for a in AURIGA_HALOS:
        Sig0 = a['Md'] / (2.0 * np.pi * a['Rd']**2)
        T_s = 0.8 + 0.7 * (a['sigZ8'] / a['sigR8'])
        Gam = 1.0 - np.log(a['Vc8'] / a['Vc4']) / np.log(2.0)
        kap_rat = np.sqrt(4.0 - 2.0 * Gam)
        ssfr_a = a['SFR'] / (a['Mstar'] / 1e9)
        for R_ev, Vc_ev in ((4.0, a['Vc4']), (8.0, a['Vc8'])):
            Sig = Sig0 * np.exp(-R_ev / a['Rd'])
            kap = kap_rat * Vc_ev / R_ev
            X2s = kap**2 * R_ev / (4.0 * np.pi * G_KPC * Sig)
            sR = a['sigR8'] * np.exp(-(R_ev - 8.0) / (2.0 * a['Rd']))
            Qs = sR * kap / (3.3583 * G_KPC * Sig)
            mb = groove_survival_budgets(R_ev, Vc_ev, Qs, X2s, D0=0.35, Gamma=Gam, r_soft_kpc=a['eps_kpc'])
            mt = groove_survival_budgets(R_ev, Vc_ev, T_s * Qs, X2s, D0=0.35, Gamma=Gam, r_soft_kpc=a['eps_kpc'])
            # SF gain at halo's own observed sSFR
            gsf_b_obs = mb['G_sf_steady'] * (0.035 / ssfr_a)
            gsf_t_obs = mt['G_sf_steady'] * (0.035 / ssfr_a)
            print(f"    {a['name']:5s} R={R_ev:.0f} Vc={Vc_ev:3.0f}: X2*={X2s:4.2f}, Q*={Qs:4.2f}, T*Q*={T_s*Qs:4.2f} | "
                  f"bare: dsig_max={mb['dsig2_max']:5.1f}, G(540)={mb['G_diff_emp']:4.2f}, G_SF({ssfr_a:.3f})={gsf_b_obs:4.1f} | "
                  f"thick: dsig_max={mt['dsig2_max']:5.1f}, G(540)={mt['G_diff_emp']:4.2f}, G_SF={gsf_t_obs:4.1f}")
            if a['name'] == 'Au-6' and R_ev == 8.0:
                au6_r8_bare = (mb, gsf_b_obs)
                au6_r8_thick = (mt, gsf_t_obs)
                # Also check Au-6 R=8 with D0=0.25, with cold gas, and with Pakmor+25 Fig. 4 Sigma_*(8)=30 Msun/pc^2
                m_d25 = groove_survival_budgets(8.0, 203.0, Qs, X2s, D0=0.25, Gamma=1.0, r_soft_kpc=0.125)
                Sig_g6 = Sig * a['fgas'] / (1.0 - a['fgas'])
                Qg6 = 10.0 * kap / (np.pi * G_KPC * Sig_g6)
                Qeff6_15 = romeo_wiegert_qeff(T_s * Qs, 1.5 * Qg6, sR, 10.0)
                Qeff6_10 = romeo_wiegert_qeff(T_s * Qs, 1.0 * Qg6, sR, 10.0)
                m_gas15 = groove_survival_budgets(8.0, 203.0, Qeff6_15, X2s * (1.0 - a['fgas']), D0=0.35, Gamma=1.0, r_soft_kpc=0.125)
                m_gas10 = groove_survival_budgets(8.0, 203.0, Qeff6_10, X2s * (1.0 - a['fgas']), D0=0.35, Gamma=1.0, r_soft_kpc=0.125)
                X2_p3 = kap**2 * 8.0 / (4.0 * np.pi * G_KPC * 3.0e7)
                Qs_p3 = 49.0 * kap / (3.3583 * G_KPC * 3.0e7)
                m_p3b = groove_survival_budgets(8.0, 203.0, Qs_p3, X2_p3, D0=0.35, Gamma=1.0, r_soft_kpc=0.125)
                m_p3t = groove_survival_budgets(8.0, 203.0, T_s * Qs_p3, X2_p3, D0=0.35, Gamma=1.0, r_soft_kpc=0.125)
                print(f"      Au-6 R=8 sensitivity: D0=0.25 bare -> dsig_max={m_d25['dsig2_max']:.1f} (G={m_d25['G_diff_emp']:.2f})")
                print(f"      Au-6 R=8 +cold gas (X2tot={X2s*(1-a['fgas']):.2f}): Tg=1.5 (Qeff={Qeff6_15:.2f}) -> dsig_max={m_gas15['dsig2_max']:.1f} (G={m_gas15['G_diff_emp']:.2f}); Tg=1.0 (Qeff={Qeff6_10:.2f}) -> dsig_max={m_gas10['dsig2_max']:.1f} (G={m_gas10['G_diff_emp']:.2f})")
                print(f"      Au-6 R=8 Pakmor+25 Fig.4 Sig*=30 (X2*={X2_p3:.2f}, Q*={Qs_p3:.2f}, T*Q*={T_s*Qs_p3:.2f}) -> bare dsig_max={m_p3b['dsig2_max']:.1f}, thick={m_p3t['dsig2_max']:.1f}")
                assert m_gas15['G_diff_emp'] < 1.0 and m_gas10['G_diff_emp'] < 1.5 and m_p3t['dsig2_max'] < 10.0

    assert au6_r8_bare[0]['dsig2_max'] < 55.0 and au6_r8_bare[0]['G_diff_emp'] < 0.45
    assert au6_r8_thick[0]['dsig2_max'] < 25.0 and au6_r8_thick[0]['G_diff_emp'] < 0.20
    assert au6_r8_bare[1] < 4.0 and au6_r8_thick[1] < 2.0

    # -------------------------------------------------------------------------
    # SECTION 3: COSMOLOGICAL (Q, X_2) WINDOW & FIRE-2 CONFOUNDING AUDIT
    # -------------------------------------------------------------------------
    print("\n" + "=" * 88)
    print("SECTION 3: COSMOLOGICAL (Q, X_2) AUDIT & FIRE-2 RANK-CORRELATION CONFOUNDING CHECK")
    print("=" * 88)

    pred_a2_8, pred_a2_4 = [], []
    obs_a2_t2, obs_a2_t4 = [], []
    sig8_arr, sig4_arr, qs8_arr, qs4_arr, x2_8_arr, x2_4_arr, m90_arr, vc8_arr = ([] for _ in range(8))
    print(f"  {'FIRE-2':8s} {'X2*(4)':>6s} {'Q*(4)':>5s} {'b/Om4':>6s} {'a2s4':>6s} | {'X2*(8)':>6s} {'Q*(8)':>5s} {'b/Om8':>6s} {'a2s8':>6s} | {'T2_med':>6s} {'T4_med':>6s}")
    for gal, g in FIRE2_GALAXIES.items():
        Gam = 1.0 - np.log(g['Vc8'] / g['Vc4']) / np.log(2.0)
        kap_rat = np.sqrt(4.0 - 2.0 * Gam)
        kap4 = kap_rat * g['Vc4'] / 4.0
        kap8 = kap_rat * g['Vc8'] / 8.0
        X2_4 = kap4**2 * 4.0 / (4.0 * np.pi * G_KPC * g['Sig4'])
        X2_8 = kap8**2 * 8.0 / (4.0 * np.pi * G_KPC * g['Sig8'])
        r4 = solve_jt_groove(2, g['Qs4'], X2_4, 0.35, 0.03, Gamma=Gam, r_soft_over_R=0.004/4.0, N_grid=161)
        r8 = solve_jt_groove(2, g['Qs8'], X2_8, 0.35, 0.03, Gamma=Gam, r_soft_over_R=0.004/8.0, N_grid=161)
        fd4 = (2.0 - Gam) / X2_4
        fd8 = (2.0 - Gam) / X2_8
        a2_4 = C_SC * (1.0 / fd4) * r4['beta_over_Om']**2
        a2_8 = C_SC * (1.0 / fd8) * r8['beta_over_Om']**2
        t2_med = float(np.median([e[7] for e in FIRE2_TABLE2 if e[0] == gal]))
        t4_med = float(np.median([e[7] for e in FIRE2_TABLE4 if e[0] == gal]))
        pred_a2_4.append(a2_4); pred_a2_8.append(a2_8)
        obs_a2_t2.append(t2_med); obs_a2_t4.append(t4_med)
        sig4_arr.append(g['Sig4']); sig8_arr.append(g['Sig8'])
        qs4_arr.append(g['Qs4']); qs8_arr.append(g['Qs8'])
        x2_4_arr.append(X2_4); x2_8_arr.append(X2_8)
        m90_arr.append(g['M90s']); vc8_arr.append(g['Vc8'])
        print(f"  {gal:8s} {X2_4:6.2f} {g['Qs4']:5.2f} {r4['beta_over_Om']:6.3f} {a2_4:6.3f} | "
              f"{X2_8:6.2f} {g['Qs8']:5.2f} {r8['beta_over_Om']:6.3f} {a2_8:6.3f} | {t2_med:6.3f} {t4_med:6.3f}")

    # Confounding audit (Request 2): compare groove saturation prediction against simple structural scalars
    print("\n  FIRE-2 N=10 rank-correlation & confounding audit (vs Table 2 & Table 4 median a2_max):")
    corr_results = {}
    for label, arr in [
        ('a2_sat(8 kpc) [groove]', pred_a2_8),
        ('a2_sat(4 kpc) [groove]', pred_a2_4),
        ('Sigma_*(8 kpc) alone',   sig8_arr),
        ('Sigma_*(4 kpc) alone',   sig4_arr),
        ('-Q_*(8 kpc) alone',      -np.array(qs8_arr)),
        ('-X2_*(8 kpc) alone',     -np.array(x2_8_arr)),
        ('M_90,* alone',           m90_arr),
        ('V_c(8 kpc) alone',       vc8_arr),
    ]:
        r2, p2 = spearmanr(arr, obs_a2_t2)
        r4, p4 = spearmanr(arr, obs_a2_t4)
        corr_results[label] = (float(r2), float(p2), float(r4), float(p4))
        print(f"    {label:24s}: Table 2 rho={r2:+.3f} (p={p2:.4f}) | Table 4 rho={r4:+.3f} (p={p4:.4f})")

    rho_col, p_col = spearmanr(pred_a2_8, sig8_arr)
    pr_sig, pp_sig = partial_rank_corr(pred_a2_8, obs_a2_t2, sig8_arr)
    pr_m90, pp_m90 = partial_rank_corr(pred_a2_8, obs_a2_t2, m90_arr)
    print(f"    Collinearity rho(a2_sat(8), Sigma_*(8)) = {rho_col:+.3f} (p={p_col:.4f})")
    print(f"    Partial rank corr(a2_sat(8), T2_med | Sigma_*(8)) = {pr_sig:+.3f} (p={pp_sig:.4f})")
    print(f"    Partial rank corr(a2_sat(8), T2_med | M_90,*)     = {pr_m90:+.3f} (p={pp_m90:.4f})")
    assert abs(corr_results['a2_sat(8 kpc) [groove]'][0] - 0.7576) < 0.002
    assert abs(corr_results['Sigma_*(8 kpc) alone'][0] - 0.7632) < 0.002
    assert corr_results['Sigma_*(8 kpc) alone'][0] >= corr_results['a2_sat(8 kpc) [groove]'][0]
    assert pp_sig > 0.40 and pp_m90 > 0.30

    # 3b. Auriga Superstars Halos 6, 18, 25 wake kernels
    print("\n  Auriga Superstars (Halos 6, 18, 25) wake kernels (actual z=0 V_c(4,8)):")
    for a in AURIGA_HALOS:
        Sig0 = a['Md'] / (2.0 * np.pi * a['Rd']**2)
        T_star = 0.8 + 0.7 * (a['sigZ8'] / a['sigR8'])
        Gam = 1.0 - np.log(a['Vc8'] / a['Vc4']) / np.log(2.0)
        kap_rat = np.sqrt(4.0 - 2.0 * Gam)
        for R, Vc in ((4.0, a['Vc4']), (8.0, a['Vc8'])):
            Sig = Sig0 * np.exp(-R / a['Rd'])
            kap = kap_rat * Vc / R
            X2s = kap**2 * R / (4.0 * np.pi * G_KPC * Sig)
            sR = a['sigR8'] * np.exp(-(R - 8.0) / (2.0 * a['Rd']))
            Qs = sR * kap / (3.3583 * G_KPC * Sig)
            r_bare = solve_jt_groove(2, Qs, X2s, 0.35, 0.03, Gamma=Gam, r_soft_over_R=a['eps_kpc']/R, N_grid=161)
            r_thick = solve_jt_groove(2, T_star * Qs, X2s, 0.35, 0.03, Gamma=Gam, r_soft_over_R=a['eps_kpc']/R, N_grid=161)
            X2_tot_a = X2s * (1.0 - a['fgas'])
            print(f"    {a['name']:5s} R={R:3.0f} kpc (Vc={Vc:3.0f}): X2*={X2s:4.2f} (X2_tot={X2_tot_a:4.2f}), Q*={Qs:4.2f}, T*Q*={T_star*Qs:4.2f} | "
                  f"b/Om(Q*)={r_bare['beta_over_Om']:.3f} (Kw={r_bare['K_wake']:.2f}), "
                  f"b/Om(T*Q*)={r_thick['beta_over_Om']:.3f} (Kw={r_thick['K_wake']:.2f})")
            if a['name'] == 'Au-6' and R == 8.0:
                assert X2s > 4.5 and Qs > 2.9 and r_thick['K_wake'] < 0.7
            if a['name'] == 'Au-25' and R == 8.0:
                assert X2s > 6.0 and Qs > 3.9 and r_thick['K_wake'] < 0.55

    # 3c. TNG50 empirical threshold mapping using Romeo & Wiegert (2011) Eq. 9 two-branch formula
    print("\n  TNG50 empirical threshold mapping (<v_c/sig_R> >= 3 OR log10(M_gas/Msun) >= 9.9):")
    q_pref = 2.0 * np.pi * np.sqrt(2.0) / 3.3583  # 2.6459
    Qs_tng_dry = q_pref / (0.45 * 3.0)
    Qs_tng_hot = q_pref / (0.45 * 2.2)
    Qg_tng = (0.20 / 0.25) * (3.3583 / np.pi) * Qs_tng_hot
    Qeff_tng_tg10 = romeo_wiegert_qeff(1.15 * Qs_tng_hot, 1.0 * Qg_tng, 1.0, 0.20)
    Qeff_tng_tg15 = romeo_wiegert_qeff(1.15 * Qs_tng_hot, 1.5 * Qg_tng, 1.0, 0.20)
    print(f"    At f_d=0.45 (X2=2.22): dry (Vc/sigR=3.0) -> Q*={Qs_tng_dry:.2f}; "
          f"hot (Vc/sigR=2.2)+gas -> Q_eff={Qeff_tng_tg10:.2f} (Tg=1.0, gas-dom) to {Qeff_tng_tg15:.2f} (Tg=1.5, star-dom)")
    assert 1.8 < Qs_tng_dry < 2.1 and 1.7 < Qeff_tng_tg10 < 2.0 and 2.1 < Qeff_tng_tg15 < 2.4

    # -------------------------------------------------------------------------
    # SECTION 4: TIDAL BROADENING & CENTRAL BAR ISOLATION AUDITS
    # -------------------------------------------------------------------------
    print("\n" + "=" * 88)
    print("SECTION 4: TIDAL SATELLITE BROADENING & CENTRAL BAR RESONANCE AUDIT")
    print("=" * 88)

    R_eval = 8.0
    w_ref = 0.03
    disrupt_rats, mod_rats, clean_rats = [], [], []
    for gal, g in FIRE2_GALAXIES.items():
        Vc = g['Vc8']
        Vrel = np.sqrt(2.0) * Vc
        Om = Vc / R_eval
        for t_enc, Msat, DH, Gam_t, costh in g['sats']:
            D_eff = max(DH, R_eval)
            Om_sat = Vrel / D_eff
            om_eff = abs(2.0 * Om - 2.0 * Om_sat * costh)
            A_ad = (1.0 + (om_eff * D_eff / Vrel)**2)**(-1.5)
            dL_L = (3.0 / np.sqrt(2.0)) * (G_KPC * Msat * R_eval / (Vc**2 * D_eff**2)) * A_ad
            rat = dL_L / w_ref
            if rat >= 1.0:
                disrupt_rats.append(rat)
                print(f"  TIDAL DISRUPT: {gal:7s} t={t_enc:5.2f} logMsat={np.log10(Msat):5.2f} DH={DH:4.1f} Gam={Gam_t:5.2f} -> dL/L={dL_L:.3f} ({rat:5.1f} w_L)")
            elif rat < 0.2:
                clean_rats.append(rat)
            else:
                mod_rats.append(rat)
    assert len(disrupt_rats) == 4 and len(mod_rats) == 2 and len(clean_rats) == 15
    print(f"  Satellite audit (21 total in Ansar+2025 Table 4 across 10 hosts): "
          f"{len(disrupt_rats)} disruptive (dL/w_L = {min(disrupt_rats):.1f}-{max(disrupt_rats):.1f}), "
          f"{len(mod_rats)} moderate ({min(mod_rats):.2f}-{max(mod_rats):.2f}), "
          f"{len(clean_rats)} clean (<= {max(clean_rats):.3f})")

    print("\n  Barred galaxies OLR & trapping zone (self-consistent power-law rotation curve):")
    for gal, g in FIRE2_GALAXIES.items():
        if not g['barred']:
            continue
        Gam = 1.0 - np.log(g['Vc8'] / g['Vc4']) / np.log(2.0)
        kap_rat = np.sqrt(4.0 - 2.0 * Gam)
        R_cr_b = 8.0 * ((g['Vc8'] / 8.0) / g['bar_Om'])**(1.0 / Gam)
        R_olr_b = R_cr_b * (1.0 + 0.5 * kap_rat)**(1.0 / Gam)
        Om_sp_olr = g['bar_Om'] / (1.0 + 0.5 * kap_rat)
        Lh_L = 2.0 * np.sqrt(0.5 * g['bar_A2'])
        print(f"    {gal:7s}: A2={g['bar_A2']:.3f}, a_s={g['bar_as']:.2f}, Om_b={g['bar_Om']:5.1f} -> R_CR,b={R_cr_b:.2f}, R_OLR,b={R_olr_b:.2f} kpc, Om_OLR={Om_sp_olr:.1f}, Lh/L={Lh_L:.2f}")
    # Au-18 at z=0 (Vc=260/255) and z~0.25 barred epoch in Grand+2026 Fig. 3 (Vc=275/270)
    Gam18 = 1.0 - np.log(255.0 / 260.0) / np.log(2.0)
    kap18 = np.sqrt(4.0 - 2.0 * Gam18)
    rcr18_lo, rcr18_hi = 260.0 / 55.0, 275.0 / 55.0
    rolr18_lo = rcr18_lo * (1.0 + 0.5 * kap18)**(1.0 / Gam18)
    rolr18_hi = rcr18_hi * (1.0 + 0.5 * kap18)**(1.0 / Gam18)
    Lh18 = 2.0 * np.sqrt(0.5 * 0.50)
    print(f"    Au-18  : A2=0.500, R_b=5.33, Om_b= 55.0 -> R_CR,b={rcr18_lo:.2f}-{rcr18_hi:.2f}, R_OLR,b={rolr18_lo:.2f}-{rolr18_hi:.2f} kpc, Lh/L={Lh18:.2f}")
    assert 4.5 < rcr18_lo < 5.1 and 7.8 < rolr18_lo < 8.5

    # -------------------------------------------------------------------------
    # SECTION 5: FIRE-2 RESONANCE-LADDER AUDIT & QUINN+ RESONANCE CURVE CHECK
    # -------------------------------------------------------------------------
    print("\n" + "=" * 88)
    print("SECTION 5: FIRE-2 CATALOG AUDIT (68 TABLE 2 + 70 TABLE 4 EPISODES)")
    print("=" * 88)
    assert len(FIRE2_TABLE2) == 68 and len(FIRE2_TABLE4) == 70

    t3_check = {
        'm12i': (6, 0.050), 'm12f': (9, 0.070), 'm12m': (4, 0.071), 'm12b': (6, 0.091),
        'm12c': (8, 0.067), 'Romeo': (8, 0.052), 'Juliet': (9, 0.028),
        'Romulus': (6, 0.068), 'Remus': (6, 0.044), 'Thelma': (6, 0.040),
    }
    for gal, (n_exp, a_exp) in t3_check.items():
        eps = [e for e in FIRE2_TABLE2 if e[0] == gal]
        assert len(eps) == n_exp
        assert abs(float(np.median([e[7] for e in eps])) - a_exp) <= 0.0011

    v_ratios, kap_in_all, kap_out_all, rilr_all, rolr_all, gam_q_all = [], [], [], [], [], []
    for gal, g in FIRE2_GALAXIES.items():
        eps = [e for e in FIRE2_TABLE2 if e[0] == gal and e[11] is not None]
        Om = np.array([0.5 * (e[5] + e[6]) for e in eps])
        Rcr = np.array([e[11] for e in eps])
        v_ratios.append(float(np.median(Om * Rcr)) / g['Vc8'])
        Gam_q = -float(np.polyfit(np.log(Rcr), np.log(Om), 1)[0])
        gam_q_all.append(Gam_q)
        rilr = [e[10] / e[11] for e in eps if e[10] is not None]
        rolr = [e[12] / e[11] for e in eps if e[12] is not None]
        rilr_all.extend(rilr)
        rolr_all.extend(rolr)
        kap_in_all.append(2.0 * (1.0 - float(np.mean(rilr))**Gam_q))
        kap_out_all.append(2.0 * (float(np.mean(rolr))**Gam_q - 1.0))
    rilr_mean, rolr_mean = float(np.mean(rilr_all)), float(np.mean(rolr_all))
    gam_q_mean = float(np.mean(gam_q_all))
    print(f"  Methodological catch on Quinn+ (2026) Table 2 resonance radii:")
    print(f"    Table 2 Om_p*R_CR / Ansar+ Vc_tot(8) = {np.mean(v_ratios):.3f} +/- {np.std(v_ratios):.3f} (25-35% below true Vc_tot)")
    print(f"    Table 2 R_ILR/R_CR = {rilr_mean:.3f} +/- {np.std(rilr_all):.3f} (flat-curve true = 0.293)")
    print(f"    Table 2 R_OLR/R_CR = {rolr_mean:.3f} +/- {np.std(rolr_all):.3f} (flat-curve true = 1.707)")
    print(f"    Implied Table 2 Gamma_q = {gam_q_mean:.3f}, kappa/Omega_c = {np.mean(kap_in_all):.3f} (ILR), {np.mean(kap_out_all):.3f} (OLR)")
    assert 0.55 < rilr_mean < 0.61 and 1.33 < rolr_mean < 1.39

    def run_freq_ladder_mc(episodes, label, tol_rel=0.10, n_mc=5000, seed=123):
        by_gal = {}
        for e in episodes:
            by_gal.setdefault(e[0], []).append(e)

        gal_data = []
        for gal, eps in by_gal.items():
            g = FIRE2_GALAXIES[gal]
            Gam = 1.0 - np.log(g['Vc8'] / g['Vc4']) / np.log(2.0)
            k_om = np.sqrt(4.0 - 2.0 * Gam)
            rho_olr = 1.0 / (1.0 + 0.5 * k_om)
            rho_ilr = 1.0 / (1.0 - 0.5 * k_om)
            om = np.array([0.5 * (e[5] + e[6]) for e in eps])
            t0 = np.array([e[1] for e in eps])
            t1 = np.array([e[2] for e in eps])
            Rmat = om[None, :] / om[:, None]
            M_ilr = (np.abs(Rmat - rho_ilr) / rho_ilr <= tol_rel)
            M_olr = (np.abs(Rmat - rho_olr) / rho_olr <= tol_rel)
            M_same = (np.abs(Rmat - 1.0) <= tol_rel)
            M_cav = ((Rmat >= 1.10) & (Rmat <= 1.30))
            np.fill_diagonal(M_ilr, False)
            np.fill_diagonal(M_olr, False)
            np.fill_diagonal(M_same, False)
            np.fill_diagonal(M_cav, False)
            gal_data.append((gal, g['cool'], g['quiesc'], t0, t1, M_ilr, M_olr, M_same, M_cav))

        def eval_all(perms=None):
            n_p = n_i = n_o = n_s = n_c = 0
            n_cool = n_q = 0
            for idx, (gal, cool, quiesc, t0, t1, Mi, Mo, Ms, Mc) in enumerate(gal_data):
                if perms is not None:
                    p = perms[idx]
                    t0_u, t1_u = t0[p], t1[p]
                else:
                    t0_u, t1_u = t0, t1
                causal = (t0_u[:, None] < t0_u[None, :]) & (t0_u[None, :] <= t1_u[:, None] + 1.0)
                n_p += int(np.sum(causal))
                ci = int(np.sum(causal & Mi))
                co = int(np.sum(causal & Mo))
                n_i += ci
                n_o += co
                n_s += int(np.sum(causal & Ms))
                n_c += int(np.sum(causal & Mc))
                if cool:
                    n_cool += ci + co
                if quiesc:
                    n_q += ci + co
            return n_p, n_i, n_o, n_s, n_c, n_cool, n_q

        obs = eval_all()
        rng = np.random.default_rng(seed)
        null_tot = np.empty(n_mc)
        null_ilr = np.empty(n_mc)
        null_olr = np.empty(n_mc)
        null_same = np.empty(n_mc)
        null_cav = np.empty(n_mc)
        null_cool = np.empty(n_mc)
        null_q = np.empty(n_mc)
        lengths = [len(d[3]) for d in gal_data]
        for k in range(n_mc):
            perms = [rng.permutation(L) for L in lengths]
            r = eval_all(perms)
            null_ilr[k] = r[1]
            null_olr[k] = r[2]
            null_tot[k] = r[1] + r[2]
            null_same[k] = r[3]
            null_cav[k] = r[4]
            null_cool[k] = r[5]
            null_q[k] = r[6]

        obs_tot = obs[1] + obs[2]
        p_tot = float(np.mean(null_tot >= obs_tot))
        p_ilr = float(np.mean(null_ilr >= obs[1]))
        p_olr = float(np.mean(null_olr >= obs[2]))
        p_same = float(np.mean(null_same >= obs[3]))
        p_cav = float(np.mean(null_cav >= obs[4]))
        p_cool = float(np.mean(null_cool >= obs[5]))
        p_q = float(np.mean(null_q >= obs[6]))
        print(f"\n  [{label}, tol=+/-{int(tol_rel*100)}%, causal pairs={obs[0]}]")
        print(f"    ILR->CR       : obs={obs[1]:2d}, null={np.mean(null_ilr):5.2f}+/-{np.std(null_ilr):.2f}, p={p_ilr:.4f}")
        print(f"    OLR->CR       : obs={obs[2]:2d}, null={np.mean(null_olr):5.2f}+/-{np.std(null_olr):.2f}, p={p_olr:.4f}")
        print(f"    TOTAL groove  : obs={obs_tot:2d}, null={np.mean(null_tot):5.2f}+/-{np.std(null_tot):.2f}, p={p_tot:.4f}")
        print(f"    Cool discs    : obs={obs[5]:2d}, null={np.mean(null_cool):5.2f}+/-{np.std(null_cool):.2f}, p={p_cool:.4f}")
        print(f"    Quiescent only: obs={obs[6]:2d}, null={np.mean(null_q):5.2f}+/-{np.std(null_q):.2f}, p={p_q:.4f}")
        print(f"    Same-freq CR  : obs={obs[3]:2d}, null={np.mean(null_same):5.2f}+/-{np.std(null_same):.2f}, p={p_same:.4f}")
        print(f"    Cavity 1.1-1.3: obs={obs[4]:2d}, null={np.mean(null_cav):5.2f}+/-{np.std(null_cav):.2f}, p={p_cav:.4f}")
        return dict(obs_tot=obs_tot, p_tot=p_tot, p_cool=p_cool, p_q=p_q)

    r_t2_10 = run_freq_ladder_mc(FIRE2_TABLE2, "Table 2 unweighted (true potential)", 0.10)
    r_t2_15 = run_freq_ladder_mc(FIRE2_TABLE2, "Table 2 unweighted (true potential)", 0.15)
    r_t4_10 = run_freq_ladder_mc(FIRE2_TABLE4, "Table 4 mass-weighted (true potential)", 0.10)
    r_t4_15 = run_freq_ladder_mc(FIRE2_TABLE4, "Table 4 mass-weighted (true potential)", 0.15)
    assert r_t2_10['p_tot'] > 0.70 and r_t4_10['p_tot'] > 0.70

    by_gal_t2 = {}
    for e in FIRE2_TABLE2:
        by_gal_t2.setdefault(e[0], []).append(e)
    def eval_quinn_radii(perms=None):
        tot = n_par = n_elig = 0
        for idx, (gal, eps) in enumerate(by_gal_t2.items()):
            n = len(eps)
            t0 = np.array([e[1] for e in eps])
            t1 = np.array([e[2] for e in eps])
            if perms is not None:
                t0, t1 = t0[perms[idx]], t1[perms[idx]]
            for j in range(n):
                rcr_B = eps[j][11]
                if rcr_B is None:
                    continue
                elig = False
                has_p = False
                for i in range(n):
                    if i == j or not (t0[i] < t0[j] <= t1[i] + 1.0):
                        continue
                    elig = True
                    rilr_A, rolr_A = eps[i][10], eps[i][12]
                    if rilr_A is not None and abs(rcr_B - rilr_A) / rilr_A <= 0.10:
                        tot += 1; has_p = True
                    if rolr_A is not None and abs(rcr_B - rolr_A) / rolr_A <= 0.10:
                        tot += 1; has_p = True
                if elig:
                    n_elig += 1
                    n_par += int(has_p)
        return tot, n_par, n_elig

    obs_qr = eval_quinn_radii()
    rng_qr = np.random.default_rng(42)
    lens_t2 = [len(eps) for eps in by_gal_t2.values()]
    qr_tot_null, qr_par_null, qr_elig_null = [], [], []
    for _ in range(5000):
        r = eval_quinn_radii([rng_qr.permutation(L) for L in lens_t2])
        qr_tot_null.append(r[0]); qr_par_null.append(r[1]); qr_elig_null.append(r[2])
    p_qr = float(np.mean(np.array(qr_tot_null) >= obs_qr[0]))
    fp_frac_mc = float(np.mean(np.array(qr_par_null) / np.array(qr_elig_null)))
    print(f"\n  [Table 2 using Quinn+ reported (R_ILR, R_CR, R_OLR), tol=10%]")
    print(f"    TOTAL matches : obs={obs_qr[0]:2d}, time-shuf null={np.mean(qr_tot_null):5.2f}+/-{np.std(qr_tot_null):.2f}, p={p_qr:.4f}")
    print(f"    Episodes w/parent: obs={obs_qr[1]}/{obs_qr[2]} ({obs_qr[1]/obs_qr[2]:.1%}), time-shuf null={np.mean(qr_par_null):.2f} ({fp_frac_mc:.1%} false-positive rate)")
    assert p_qr > 0.50 and fp_frac_mc > 0.50

    # -------------------------------------------------------------------------
    # SECTION 6: ANALYTICAL SPECTRAL-CROWDING FALSE-POSITIVE BOUND
    # -------------------------------------------------------------------------
    print("\n" + "=" * 88)
    print("SECTION 6: ANALYTICAL SPECTRAL-CROWDING FALSE-POSITIVE IDENTIFIABILITY BOUND")
    print("=" * 88)
    B_fire2 = np.log(41.9 / 7.1)
    gam_f2_mean = float(np.mean([1.0 - np.log(g['Vc8'] / g['Vc4']) / np.log(2.0) for g in FIRE2_GALAXIES.values()]))
    s_ilr_true = np.log(1.0 / (1.0 - 0.5 * np.sqrt(4.0 - 2.0 * gam_f2_mean)))
    s_olr_true = np.log(1.0 / (1.0 + 0.5 * np.sqrt(4.0 - 2.0 * gam_f2_mean)))
    s_ilr_q = np.log(1.0 / rilr_mean**gam_q_mean)
    s_olr_q = np.log(1.0 / rolr_mean**gam_q_mean)
    p1_true_10 = p_pair_uniform_log(s_ilr_true, 0.10, B_fire2) + p_pair_uniform_log(s_olr_true, 0.10, B_fire2)
    p1_true_15 = p_pair_uniform_log(s_ilr_true, 0.15, B_fire2) + p_pair_uniform_log(s_olr_true, 0.15, B_fire2)
    p1_q_15 = p_pair_uniform_log(s_ilr_q, 0.15, B_fire2) + p_pair_uniform_log(s_olr_q, 0.15, B_fire2)
    p_fp_true = 1.0 - (1.0 - p1_true_15)**3.5
    p_fp_q = 1.0 - (1.0 - p1_q_15)**3.5
    d_req_k3 = brentq(lambda d: 1.0 - (1.0 - p_pair_uniform_log(s_ilr_true, d, B_fire2) - p_pair_uniform_log(s_olr_true, d, B_fire2))**3.0 - 0.05, 1e-4, 0.2)
    d_req_k35 = brentq(lambda d: 1.0 - (1.0 - p_pair_uniform_log(s_ilr_true, d, B_fire2) - p_pair_uniform_log(s_olr_true, d, B_fire2))**3.5 - 0.05, 1e-4, 0.2)
    wdft_f2 = 2.1 / 19.6
    wdft_au = 2.4 / 15.0
    print(f"  FIRE-2 log-frequency bandwidth B = ln(41.9/7.1) = {B_fire2:.3f}, mean Gamma = {gam_f2_mean:.3f}")
    print(f"  True potential (Gamma={gam_f2_mean:.2f}): p_pair(10%)={p1_true_10:.3f}, p_pair(15%)={p1_true_15:.3f} -> p_FP(K=3.5) = {p_fp_true:.1%}")
    print(f"  Quinn+ curves  (R_ILR={rilr_mean:.3f}, Gam_q={gam_q_mean:.3f}): p_pair(15%)={p1_q_15:.3f} -> p_FP(K=3.5) = {p_fp_q:.1%}")
    print(f"  WDFT fractional resolution floor: FIRE-2 Delta_Om/Om_med = {wdft_f2:.1%}, Auriga = {wdft_au:.1%}")
    print(f"  Solved d_eff for p_FP < 5%: K=3.0 -> {d_req_k3:.4f} ({100*d_req_k3:.2f}%, {wdft_f2/d_req_k3:.1f}-{wdft_au/d_req_k3:.1f}x finer than WDFT), K=3.5 -> {d_req_k35:.4f} ({100*d_req_k35:.2f}%, {wdft_f2/d_req_k35:.1f}-{wdft_au/d_req_k35:.1f}x finer)")
    assert p_fp_true > 0.45 and p_fp_q > 0.55 and 0.011 < d_req_k35 < d_req_k3 < 0.016

    elapsed = time.perf_counter() - t_start
    print("\n" + "=" * 88)
    print(f"ALL VERIFICATION CHECKS PASSED (elapsed: {elapsed:.2f} s)")
    print("=" * 88)


if __name__ == '__main__':
    main()
