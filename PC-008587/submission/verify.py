#!/usr/bin/env python3
"""
Standalone verification script for PC-008587 (PC-8587):
Population distribution of core rotation and magnetic fields at stellar collapse.

Self-contained (stdlib + numpy + scipy only; no external files; no network).
Reproduces every analytic theorem, published-model cross-check, censored SNR-age
likelihood audit, profile-likelihood identifiability scan, joint spin-field
correlation matrix, and PNS amplification threshold-exceedance calculation in
SOLUTION.md.
"""
import time
import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.optimize import minimize
from scipy.special import erf
from scipy.stats import spearmanr, pearsonr, ks_2samp

# =============================================================================
# 1. EMBEDDED PUBLISHED BENCHMARK DATASETS (VERBATIM FROM OPENED SOURCES)
# =============================================================================

# Igoshev et al. (2022, MNRAS 514, 4606; arXiv:2205.06823) Tables 4-5:
# All 56 uniquely SNR-paired neutron stars (Included == 'Y'):
# (row_id, name, type, B_G, P_s, Pdot_s_per_s, P0_tab_s, t_min_kyr, t_max_kyr, tau_kyr)
IGOSHEV2022_56NS = [
    (2, 'AXP 1E 1841-045', 'AXP', 7.00e14, 11.78898, 4.09e-11, 9.7795, 0.75, 2.1, 4.57),
    (3, 'AXP 1E 2259+586', 'AXP', 5.90e13, 6.97904, 4.84e-13, 6.8028, 8.8, 14.0, 228.59),
    (4, 'AXS J1617-5055', 'PSR', 3.10e12, 0.06936, 1.35e-13, 0.054, 2.0, 4.4, 8.14),
    (5, 'CXOU J171405.7-381031', 'AXP', 5.00e14, 3.82535, 6.40e-11, 0.002, 0.65, 16.8, 0.95),
    (6, 'J0002+6216', 'PSR', 8.40e11, 0.11536, 5.97e-15, 0.1129, 7.5, 18.1, 306.34),
    (7, 'J0007+7303', 'PSR', 1.08e13, 0.31587, 3.60e-13, 0.0808, 13.0, 13.0, 13.91),
    (8, 'J0205+6449', 'PSR', 3.61e12, 0.06572, 1.94e-13, 0.0388, 0.0, 7.0, 5.37),
    (9, 'J0215+6218', 'PSR', 6.10e11, 0.54888, 6.62e-16, 0.5483, 25.0, 33.0, 13144.0),
    (11, 'J0534+2200', 'PSR', 3.79e12, 0.03339, 4.21e-13, 0.0163, 0.96, 0.96, 1.26),
    (12, 'J0538+2817', 'PSR', 7.33e11, 0.14316, 3.67e-15, 0.1396, 26.0, 34.0, 618.38),
    (13, 'J0630-2834', 'PSR', 3.01e12, 1.24442, 7.12e-15, 0.002, 1000.0, 6000.0, 2770.73),
    (14, 'J0821-4300', 'CCO', 3.27e10, 0.1128, 9.28e-18, 0.1128, 2.2, 5.4, 192693.62),
    (15, 'J0835-4510', 'PSR', 3.38e12, 0.08933, 1.25e-13, 0.002, 9.0, 27.0, 11.33),
    (16, 'J0855-4644', 'PSR', 6.94e11, 0.06469, 7.26e-15, 0.0638, 2.4, 5.1, 141.25),
    (18, 'J1016-5857', 'PSR', 2.98e12, 0.10739, 8.08e-14, 0.0778, 10.0, 10.0, 21.07),
    (20, 'J1105-6107', 'PSR', 1.01e12, 0.0632, 1.58e-14, 0.0552, 10.0, 20.0, 63.41),
    (21, 'J1119-6127', 'PSR', 4.10e13, 0.40796, 4.02e-12, 0.002, 4.2, 7.1, 1.61),
    (22, 'J1124-5916', 'PSR', 1.02e13, 0.13548, 7.53e-13, 0.002, 2.93, 3.05, 2.85),
    (23, 'J1157-6224', 'PSR', 1.27e12, 0.40053, 3.93e-15, 0.3997, 2.0, 11.0, 1615.65),
    (24, 'J1210-5226', 'CCO', 9.83e10, 0.42413, 2.22e-17, 0.4241, 7.0, 10.0, 302869.19),
    (25, 'J1322-6329', 'PSR', 5.60e12, 2.76421, 1.11e-14, 2.7611, 2.5, 15.3, 3947.81),
    (26, 'J1400-6325', 'PSR', 1.11e12, 0.03118, 3.89e-14, 0.0295, 0.7, 2.0, 12.71),
    (27, 'J1513-5908', 'PSR', 1.54e13, 0.15158, 1.53e-12, 0.002, 1.9, 1.9, 1.57),
    (28, 'J1614-5048', 'PSR', 1.08e13, 0.23169, 4.95e-13, 0.1083, 3.0, 8.6, 7.42),
    (30, 'J1622-4950', 'HBRP', 1.11e14, 4.32702, 2.78e-12, 4.0555, 0.0, 6.0, 24.67),
    (31, 'J1632-4757', 'PSR', 1.88e12, 0.22857, 1.51e-14, 0.2238, 10.0, 10.0, 239.97),
    (32, 'J1640-4631', 'PSR', 1.44e13, 0.20644, 9.76e-13, 0.002, 1.0, 8.0, 3.35),
    (34, 'J1702-4128', 'PSR', 3.12e12, 0.18214, 5.23e-14, 0.1746, 3.0, 6.0, 55.21),
    (35, 'J1721-3532', 'PSR', 2.69e12, 0.28042, 2.52e-14, 0.252, 0.0, 68.0, 176.41),
    (36, 'J1747-2809', 'PSR', 2.88e12, 0.05215, 1.56e-13, 0.0418, 1.9, 1.9, 5.3),
    (37, 'J1747-2958', 'PSR', 2.49e12, 0.09881, 6.13e-14, 0.0506, 17.0, 20.7, 25.55),
    (38, 'J1801-2304', 'PSR', 6.93e12, 0.41583, 1.13e-13, 0.2658, 33.0, 36.0, 58.34),
    (39, 'J1803-2137', 'PSR', 4.29e12, 0.13367, 1.34e-13, 0.002, 15.0, 28.0, 15.81),
    (42, 'J1809-2332', 'PSR', 2.27e12, 0.14679, 3.44e-14, 0.075, 50.0, 50.0, 67.65),
    (43, 'J1811-1925', 'PSR', 1.71e12, 0.06467, 4.40e-14, 0.062, 1.4, 2.4, 23.3),
    (44, 'J1813-1749', 'PSR', 2.41e12, 0.04474, 1.27e-13, 0.0396, 1.2, 1.2, 5.58),
    (45, 'J1833-0827', 'PSR', 8.95e11, 0.08529, 9.18e-15, 0.0292, 60.0, 200.0, 147.28),
    (46, 'J1833-1034', 'PSR', 3.58e12, 0.06188, 2.02e-13, 0.0501, 1.55, 1.8, 4.86),
    (47, 'J1846-0258', 'HBRP', 4.88e13, 0.32657, 7.11e-12, 0.002, 1.69, 1.85, 0.73),
    (48, 'J1852+0040', 'CCO', 3.05e10, 0.10491, 8.68e-18, 0.1049, 4.4, 6.7, 191609.17),
    (49, 'J1853-0004', 'PSR', 7.61e11, 0.10144, 5.57e-15, 0.099, 5.7, 22.0, 288.7),
    (50, 'J1856+0113', 'PSR', 7.55e12, 0.26744, 2.08e-13, 0.2051, 7.9, 8.9, 20.38),
    (51, 'J1857+0143', 'PSR', 2.11e12, 0.13976, 3.12e-14, 0.1375, 2.3, 2.3, 71.01),
    (54, 'J1906+0722', 'PSR', 2.02e12, 0.11152, 3.59e-14, 0.1077, 1.35, 5.3, 49.25),
    (55, 'J1913+1011', 'PSR', 3.52e11, 0.03591, 3.37e-15, 0.0161, 70.0, 200.0, 168.92),
    (57, 'J1930+1852', 'PSR', 1.03e13, 0.13686, 7.51e-13, 0.002, 2.0, 5.0, 2.89),
    (58, 'J1932+1916', 'PSR', 4.46e12, 0.20821, 9.32e-14, 0.002, 61.0, 61.0, 35.42),
    (59, 'J1952+3252', 'PSR', 4.86e11, 0.03953, 5.84e-15, 0.0262, 60.0, 60.0, 107.31),
    (60, 'J1957+2831', 'PSR', 9.90e11, 0.30768, 3.11e-15, 0.2987, 40.0, 140.0, 1568.38),
    (61, 'J2021+4026', 'PSR', 3.85e12, 0.26532, 5.47e-14, 0.2437, 8.0, 16.0, 76.89),
    (62, 'J2047+5029', 'PSR', 1.38e12, 0.44594, 4.18e-15, 0.4444, 4.8, 18.0, 1691.27),
    (63, 'J2229+6114', 'PSR', 2.03e12, 0.05162, 7.83e-14, 0.0253, 3.9, 12.0, 10.45),
    (64, 'J2337+6151', 'PSR', 9.91e12, 0.49537, 1.93e-13, 0.446, 7.7, 7.7, 40.69),
    (65, 'SGR 0501+4516', 'SGR', 1.90e14, 5.76207, 5.94e-12, 4.5236, 2.6, 9.2, 15.38),
    (66, 'SGR 1627-41', 'SGR', 2.20e14, 2.59458, 1.90e-11, 0.002, 5.0, 5.0, 2.16),
    (67, 'SGR 1935+2154', 'SGR', 2.20e14, 3.25, 1.43e-11, 0.002, 16.0, 95.0, 3.6),
]

# Burrows et al. (2024, ApJ 963, 63; arXiv:2311.12109) Table 1:
# All 16 NS-forming 3D CCSN models of initially non-rotating progenitors
# (M_ZAMS, xi_1.75, M_bary, M_grav, L_1e46_cgs, P_cold_ms)
BURROWS2024_NS = [
    (9.0,  6.7e-5, 1.347, 1.237,  1.046,  749.1),
    (9.0,  6.7e-5, 1.348, 1.238,  0.190, 4132.0),
    (9.25, 2.5e-3, 1.378, 1.263,  0.344, 2346.0),
    (9.5,  8.5e-3, 1.397, 1.278,  1.636,  501.5),
    (11.0, 0.12,   1.497, 1.361, 23.28,    38.54),
    (15.01,0.29,   1.638, 1.474,  6.995,  144.2),
    (16.0, 0.35,   1.678, 1.505, 20.23,    51.45),
    (17.0, 0.74,   2.044, 1.785, 91.52,    14.9),
    (18.0, 0.37,   1.684, 1.510, 10.23,   102.2),
    (18.5, 0.80,   2.139, 1.854, 16.88,    86.14),
    (19.0, 0.48,   1.803, 1.603, 68.05,    16.85),
    (20.0, 0.79,   2.143, 1.857, 16.17,    90.22),
    (23.0, 0.74,   1.959, 1.722,  9.294,  138.2),
    (24.0, 0.77,   2.028, 1.773, 37.58,    35.88),
    (25.0, 0.80,   2.106, 1.830, 34.38,    41.37),
    (60.0, 0.44,   1.791, 1.594,119.1,      9.537),
]

# Burrows, Wang & Vartanyan (2026, ApJ; arXiv:2607.06664) Table 1:
# 9 Msun rotating 3D CCSN suite (A = 1000 km)
BURROWS2026_ROT = [
    (0.0,  np.inf, 1.2371, 605.9),
    (0.01, 628.0,  1.2381, 131.9),
    (0.1,   62.8,  1.2365,  16.76),
    (1.0,    6.28, 1.2344,   1.662),
]

# Heger, Woosley & Spruit (2005, ApJ 626, 350; astro-ph/0409422) Table 5 (classic TS, n=1, C_T=1)
M_H05 = np.array([12.0, 15.0, 20.0, 25.0, 35.0])
P_H05_BASE = 1.25 * np.array([15.0, 11.0, 7.0, 6.3, 3.0]) * 1e-3  # x1.25 nu AM loss (Table 4 fn a)

# Precompute Burrows+2024 stochastic spin log10(L) moments directly from Table 1
_ms_b24 = np.array([r[0] for r in BURROWS2024_NS])
_Ls_b24 = np.array([r[4] * 1e46 for r in BURROWS2024_NS])
MU_L_LOW  = float(np.mean(np.log10(_Ls_b24[_ms_b24 <= 10.0])))
SIG_L_LOW = float(np.std(np.log10(_Ls_b24[_ms_b24 <= 10.0]), ddof=1))
MU_L_HI   = float(np.mean(np.log10(_Ls_b24[_ms_b24 > 10.0])))
SIG_L_HI  = float(np.std(np.log10(_Ls_b24[_ms_b24 > 10.0]), ddof=1))

X_GL, W_GL = np.polynomial.legendre.leggauss(100)
SEC_PER_KYR = 365.25 * 86400.0 * 1000.0


# =============================================================================
# 2. MODULE 1: EXACT ANALYTIC SCALING, SELF-REGULATION & FLUX THEOREMS
# =============================================================================

def verify_theorems_and_benchmarks():
    print("=" * 84)
    print("PART 1: EXACT ANALYTIC THEOREMS & PUBLISHED 1D/3D BENCHMARK CROSS-CHECKS")
    print("=" * 84)

    rho, r, Neff, q, t_ev, eta = 5e7, 1.2e8, 8.3113, 5.526, 1e11, 1e-2
    for n in [1, 2, 3]:
        CTs = np.array([1.0, 216.0])
        vals = []
        for CT in CTs:
            nu_target = r**2 / t_ev
            Om = (nu_target / (r**2 * CT**(3/n) * q**((3-n)/n) * Neff**(-(n+3)/n)))**(n/(2*n+3))
            wA = Om * (CT * q * Om / Neff)**(1/n)
            Bphi = np.sqrt(4*np.pi*rho) * r * wA
            Br = Bphi * (wA / Neff)
            lr_r = wA / Neff
            Phi_a = np.pi * r**2 * Br * lr_r**0.5
            Phi_i = np.pi * r**2 * Br * lr_r**1.5
            nu = Bphi * Br / (4*np.pi*rho * q * Om)
            vals.append((Om, Bphi, Br, Phi_a, Phi_i, nu))
        lgCT = np.log(CTs[1] / CTs[0])
        exps = [np.log(vals[1][k] / vals[0][k]) / lgCT for k in range(6)]
        exact = [-3/(2*n+3), -1/(2*n+3), -2/(2*n+3), -2.5/(2*n+3), -3.5/(2*n+3), 0.0]
        for e, ex in zip(exps, exact):
            assert abs(e - ex) < 1e-12, f"Exponent mismatch n={n}: {e} vs {ex}"
        print(f"  Theorem 1 (n={n}): dln(Om, Bphi, Br, Phi_aniso, Phi_iso, nu)/dln(C_T) = "
              f"({exps[0]:+.4f}, {exps[1]:+.4f}, {exps[2]:+.4f}, {exps[3]:+.4f}, {exps[4]:+.4f}, {exps[5]:+.1e}) [EXACT]")

        # Corollary 1a: universal marginal-stability lower bound at q = q_min,T
        Om_t = 0.01
        qmin = (1.0/CTs[1]) * (Neff/Om_t)**((n+2)/2.0) * (eta/(r**2 * Om_t))**(n/4.0)
        wA_m = Om_t * (CTs[1] * qmin * Om_t / Neff)**(1/n)
        wA_ex = Neff**0.5 * Om_t**0.25 * (eta/r**2)**0.25
        Br_m = np.sqrt(4*np.pi*rho) * r * wA_m**2 / Neff
        Br_ex = np.sqrt(4*np.pi*rho * eta * Om_t)
        assert abs(wA_m/wA_ex - 1.0) < 1e-12 and abs(Br_m/Br_ex - 1.0) < 1e-12

        # Theorem 2: fixed-(n, C_T) spin correlation slopes
        Om_pair = np.array([0.01, 0.10])
        wA_p = Om_pair * (CTs[0] * q * Om_pair / Neff)**(1/n)
        Bp_p = np.sqrt(4*np.pi*rho) * r * wA_p
        Br_p = Bp_p * (wA_p / Neff)
        Pa_p = np.pi * r**2 * Br_p * (wA_p / Neff)**0.5
        Pi_p = np.pi * r**2 * Br_p * (wA_p / Neff)**1.5
        s_bp = np.log(Bp_p[1]/Bp_p[0]) / np.log(10.0)
        s_br = np.log(Br_p[1]/Br_p[0]) / np.log(10.0)
        s_pa = np.log(Pa_p[1]/Pa_p[0]) / np.log(10.0)
        s_pi = np.log(Pi_p[1]/Pi_p[0]) / np.log(10.0)
        assert abs(s_bp - (1 + 1/n)) < 1e-12
        assert abs(s_br - (2 + 2/n)) < 1e-12
        assert abs(s_pa - 2.5*(1 + 1/n)) < 1e-12
        assert abs(s_pi - 3.5*(1 + 1/n)) < 1e-12
        print(f"  Theorem 2 (n={n}): dln(Bphi, Br, Phi_aniso, Phi_iso)/dln(Om) = "
              f"({s_bp:.3f}, {s_br:.3f}, {s_pa:.3f}, {s_pi:.3f}) [EXACT]")

    print("  Corollary 1a (n,C_T-independent marginal lower bound): VERIFIED (<1e-12)")

    # Cross-check 1: Heger+2005 Table 3 -> Ma & Fuller 2019 & Eggenberger+2022 zero-parameter prediction
    Om_h05 = 0.05
    nu_h05 = r**2 * Om_h05**5 * q**2 / Neff**4
    Om_f19 = (nu_h05 / (r**2 * Neff**(-2)))**(1/3)
    Om_e22 = Om_h05 * 216.0**(-3/5)
    P_f19_ms = 13.75 * (Om_h05 / Om_f19)
    P_e22_ms = 13.75 * (Om_h05 / Om_e22)
    assert 125.0 < P_f19_ms < 145.0 and 330.0 < P_e22_ms < 365.0
    print(f"  Zero-param 15 Msun prediction from H05 Table 3: Fuller+19={P_f19_ms:.1f} ms (pub 100-200 ms), "
          f"Egg+22(C_T=216)={P_e22_ms:.1f} ms")

    # Cross-check 2: Unified j-const profile vs Burrows+2026, Heger+2005 T3, Griffiths+2026 M13 C1
    f_col_vals = [pc / (pns * 1e-3) for om, pc, mg, pns in BURROWS2026_ROT[2:]]
    f_col = float(np.mean(f_col_vals))  # 3762.8
    Om0_15 = (2*np.pi / 0.01375) / f_col
    Om_1200 = Om0_15 / (1.0 + 1.2**2)
    wA_15 = Om_1200 * (q * Om_1200 / Neff)
    Bphi_15 = np.sqrt(4*np.pi*rho) * r * wA_15
    Br_15 = Bphi_15 * (wA_15 / Neff)
    assert abs(Om_1200/0.05 - 1.0) < 0.02 and abs(Bphi_15/5e9 - 1.0) < 0.03 and abs(Br_15/1e6 - 1.0) < 0.04
    # Griffiths+2026 M13 C1 (r in [2.8, 3.8]e8 cm, dM = 0.21 Msun => rho_C1 = 3.03e6)
    V_C1 = (4.0/3.0)*np.pi*(3.8e8**3 - 2.8e8**3)
    rho_C1 = (0.21 * 1.9885e33) / V_C1
    Om_c1 = 0.28 / (1.0 + 3.3**2)
    Bsat_c1 = np.sqrt(rho_C1) * 3.3e8 * Om_c1 * np.sqrt(2.0)
    assert abs(Bsat_c1 / 1.9e10 - 1.0) < 0.02
    print(f"  Unified profile calibration (f_col={f_col:.1f}, A=1000 km):")
    print(f"    Heger+05 15 Msun: Om(1200km)={Om_1200:.4f} (pub 0.05), Bphi={Bphi_15:.2e} (5e9), Br={Br_15:.2e} (1e6)")
    print(f"    Griffiths+26 M13 C1: rho={rho_C1:.2e}, B_sat_HL={Bsat_c1:.2e} G (pub 1.9e10 pred / 1.8e10 sim)")


# =============================================================================
# 3. MODULE 2: IGOSHEV+2022 EXACT CENSORED SNR-AGE LIKELIHOOD ENGINE
# =============================================================================

def fast_kde_grid(logP_samples, xmin=-3.4, xmax=1.6, ngrid=2001):
    n = len(logP_samples)
    bw = max(np.std(logP_samples) * n**(-0.2), 0.03)
    edges = np.linspace(xmin, xmax, ngrid + 1)
    dx = edges[1] - edges[0]
    counts, _ = np.histogram(logP_samples, bins=edges, density=True)
    smooth = gaussian_filter1d(counts, sigma=bw / dx, mode="constant", cval=0.0)
    centers = 0.5 * (edges[:-1] + edges[1:])
    area = np.trapezoid(smooth, centers)
    if area > 0:
        smooth /= area
    return centers, np.maximum(smooth, 1e-300)

def eval_censored_nll_from_pdf(pdf_P0, psr_rows, mode="A", excl_j1322=False):
    nll, n_used = 0.0, 0
    for r in psr_rows:
        if excl_j1322 and r[1] == "J1322-6329":
            continue
        P, Pdot, tmin, tmax = r[4], r[5], r[7], r[8]
        tau = P / (2.0 * Pdot * SEC_PER_KYR)
        if mode == "A":
            a_t, b_t = tmin, tmax
        else:
            t_mid = 0.5 * (tmin + tmax)
            a_t, b_t = (2.0 / 3.0) * t_mid, 2.0 * t_mid
        if abs(b_t - a_t) < 1e-12:
            if a_t >= tau:
                continue
            P0 = P * np.sqrt(1.0 - a_t / tau)
            val = pdf_P0(np.array([P0]))[0] * (P / P0)
        else:
            b_eff = min(b_t, tau)
            if b_eff <= a_t:
                continue
            u_hi = np.sqrt(max(0.0, 1.0 - a_t / tau))
            u_lo = np.sqrt(max(0.0, 1.0 - b_eff / tau))
            u_n = 0.5 * (u_hi - u_lo) * X_GL + 0.5 * (u_hi + u_lo)
            du_w = 0.5 * (u_hi - u_lo) * W_GL
            val = (2.0 * tau / (b_t - a_t)) * np.sum(du_w * pdf_P0(P * u_n))
        nll -= np.log(max(val, 1e-300))
        n_used += 1
    return nll, n_used

def eval_sample_likelihood(P_samples, psr_rows, mode="A", excl_j1322=False):
    logP = np.log10(np.clip(P_samples, 5e-4, 50.0))
    gx, gy = fast_kde_grid(logP)
    log10e = np.log10(np.e)
    def pdf_P0(P0_arr):
        lx = np.log10(np.maximum(P0_arr, 1e-4))
        return np.interp(lx, gx, gy, left=1e-300, right=1e-300) * (log10e / np.maximum(P0_arr, 1e-4))
    nll, n_used = eval_censored_nll_from_pdf(pdf_P0, psr_rows, mode=mode, excl_j1322=excl_j1322)
    p0_35 = np.array([r[6] for r in psr_rows if 0.01 <= r[6] <= 2.0])
    ks = ks_2samp(np.log10(p0_35), logP)
    return nll, n_used, ks.statistic, ks.pvalue

def fit_igoshev_benchmarks(psr_rows):
    log10e = np.log10(np.e)
    def fit_ln(mode, excl):
        def obj(x):
            mu, sig = x
            if sig < 0.05 or sig > 2.5 or mu < -4 or mu > 1:
                return 1e12
            c = log10e / (sig * np.sqrt(2.0 * np.pi))
            pdf = lambda p: (c / p) * np.exp(-0.5 * ((np.log10(p) - mu) / sig)**2)
            return eval_censored_nll_from_pdf(pdf, psr_rows, mode=mode, excl_j1322=excl)[0]
        r = minimize(obj, [-1.05, 0.50], method="Nelder-Mead")
        _, n_u = eval_censored_nll_from_pdf(lambda p: np.ones_like(p), psr_rows, mode=mode, excl_j1322=excl)
        return r.x[0], r.x[1], r.fun, n_u

    def fit_tn10(mode):
        def obj(x):
            sig = x[0]
            if sig < 0.1 or sig > 10.0:
                return 1e12
            C = 1.0 / (1.0 - 0.5 * (1.0 + erf(10.0 / (np.sqrt(2.0) * sig))))
            c = C / (np.sqrt(2.0 * np.pi) * sig)
            pdf = lambda p: c * np.exp(-0.5 * ((p + 10.0) / sig)**2)
            return eval_censored_nll_from_pdf(pdf, psr_rows, mode=mode, excl_j1322=False)[0]
        r = minimize(obj, [1.5], method="Nelder-Mead")
        return r.x[0], r.fun

    # Verify Table 1 summary stats verbatim
    sel35 = [r[6] for r in psr_rows if 0.01 <= r[6] <= 2.0]
    B45 = [r[3] for r in psr_rows]
    mu35, sd35 = float(np.mean(np.log10(sel35))), float(np.std(np.log10(sel35), ddof=0))
    muB, sdB = float(np.mean(np.log10(B45))), float(np.std(np.log10(B45), ddof=0))
    assert len(sel35) == 35 and abs(mu35 - (-1.0354)) < 0.002 and abs(sd35 - 0.4197) < 0.002
    assert abs(muB - 12.4394) < 0.002 and abs(sdB - 0.4449) < 0.01

    muA, sigA, nllA, nA = fit_ln("A", False)
    muA0, sigA0, nllA0, nA0 = fit_ln("A", True)
    muB_m, sigB_m, nllB, nB = fit_ln("B", False)
    sig_tnA, nll_tnA = fit_tn10("A")
    sig_tnB, nll_tnB = fit_tn10("B")
    aic_A = 2 * nllA - 2 * nll_tnA
    aic_B = 2 * nllB - 2 * nll_tnB
    assert abs(muA - (-1.072)) < 0.01 and abs(sigA - 0.522) < 0.01
    assert aic_A < -18.0 and aic_B < -20.0
    print("\n" + "=" * 84)
    print("PART 2: REPRODUCTION OF IGOSHEV+2022 (2205.06823) TABLES 1 & 2 BENCHMARKS")
    print("=" * 84)
    print(f"  Table 1 (35 selected PSRs): mean(log10 P0)={mu35:.4f} (pub -1.04), std={sd35:.4f} (pub 0.42)")
    print(f"  Table 1 (45 PSRs B-field):  mean(log10 B) ={muB:.4f} (pub 12.44), std={sdB:.4f} (pub 0.44)")
    print(f"  Table 2 MLE Mode A  (N={nA}): mu={muA:.3f}, sig={sigA:.3f}, NLL={nllA:.3f}, dAIC(LN-N)={aic_A:.2f} (pub -18.1)")
    print(f"  Table 2 MLE Mode A' (N={nA0}, excl J1322): mu={muA0:.3f}, sig={sigA0:.3f}, NLL={nllA0:.3f}")
    print(f"  Table 2 MLE Mode B  (N={nB}): mu={muB_m:.3f}, sig={sigB_m:.3f}, NLL={nllB:.3f}, dAIC(LN-N)={aic_B:.2f} (pub -20.9)")
    return {"A": nllA, "A0": nllA0, "B": nllB}


# =============================================================================
# 4. MULTI-CHANNEL PROGENITOR POPULATION SYNTHESIS
# =============================================================================

def sample_imf(N, M_min, M_max, alpha, rng):
    u = rng.random(N)
    p = 1.0 - alpha
    return (M_min**p + u * (M_max**p - M_min**p))**(1.0 / p)

def ns_moment_of_inertia(M_zams):
    ms = np.array([9.0, 9.25, 9.5, 11.0, 15.01, 16.0, 17.0, 18.0, 18.5, 19.0, 20.0, 23.0, 24.0, 25.0])
    mgs = np.array([1.2375, 1.263, 1.278, 1.361, 1.474, 1.505, 1.785, 1.510, 1.854, 1.603, 1.857, 1.722, 1.773, 1.830])
    M_grav = np.interp(np.clip(M_zams, 9.0, 25.0), ms, mgs) * 1.9885e33
    R_ns, G, c = 1.2e6, 6.6743e-8, 2.99792458e10
    xi = G * M_grav / (R_ns * c**2)
    return (0.237 + 0.674 * xi + 4.48 * xi**4) * M_grav * R_ns**2

def generate_population(model_name, N=120000, Z_mode="solar", include_binaries=True,
                        include_stochastic=True, include_fossil=True,
                        f_strip=0.32, f_fos=0.075, CT_override=None, alpha_override=None,
                        stoch_scale=1.0, bh_island=False, seed=2026):
    rng = np.random.default_rng(seed)
    f_strip_eff = f_strip if include_binaries else 0.0
    f_fos_eff = f_fos if include_fossil else 0.0
    f_che_eff = (0.008 if Z_mode == "lowZ" else 0.0) if include_binaries else 0.0

    u_ch = rng.random(N)
    is_strip = u_ch < f_strip_eff
    is_fos = (u_ch >= f_strip_eff) & (u_ch < f_strip_eff + f_fos_eff)
    is_che = (u_ch >= f_strip_eff + f_fos_eff) & (u_ch < f_strip_eff + f_fos_eff + f_che_eff)

    M_rsg = sample_imf(N, 8.5, 25.0, 2.3, rng)
    if bh_island:
        bad = (M_rsg >= 12.25) & (M_rsg <= 14.5)
        while np.any(bad):
            M_rsg[bad] = sample_imf(int(np.sum(bad)), 8.5, 25.0, 2.3, rng)
            bad = (M_rsg >= 12.25) & (M_rsg <= 14.5)
    M_he_zams = sample_imf(N, 9.0, 45.0, 2.3, rng)
    M_che_zams = sample_imf(N, 12.0, 40.0, 2.3, rng)
    M = np.where(is_strip, M_he_zams, np.where(is_che, M_che_zams, M_rsg))

    I_ns = ns_moment_of_inertia(M)
    f_col_center = 3762.8  # Burrows+2026 Table 1 mean of Om0=0.1, 1.0
    A_rot = 1.0e8          # 1000 km cylindrical scale (Burrows+2026 Sec. 2)

    P_orb = 10.0**rng.uniform(np.log10(0.25), np.log10(1000.0), N)
    channel = np.zeros(N, dtype=int)
    channel[is_strip & (P_orb > 1.0)] = 1
    channel[is_strip & (P_orb <= 1.0)] = 2
    channel[is_fos] = 3
    channel[is_che] = 4

    scat = 10.0**(rng.normal(0.0, 0.15, N))
    P_H05 = np.where(M >= 12.0,
                     10.0**np.interp(np.log10(np.minimum(M, 35.0)), np.log10(M_H05), np.log10(P_H05_BASE)),
                     P_H05_BASE[0] * (M / 12.0)**(-1.15))

    if model_name == "M1_Heger05":
        n_ts, C_T = 1, 1.0
        P_rsg = P_H05 * scat
    elif model_name == "M2_Fuller19":
        n_ts = 3
        alpha_f = 1.0 if alpha_override is None else alpha_override
        C_T = alpha_f**3
        P_rsg = 0.1335 * alpha_f * (M / 15.0)**(-1.15) * scat
    elif model_name == "M3_Eggenberger22":
        n_ts = 1
        C_T = 216.0 if CT_override is None else CT_override
        P_rsg = P_H05 * (C_T**(3.0 / 5.0)) * scat
    elif model_name == "M4_Kissin18":
        n_ts, C_T = 1, 1.0
        logP_k18 = np.interp(np.log10(np.minimum(M, 25.0)),
                             np.log10([8.5, 13.0, 25.0]), np.log10([0.50, 0.20, 0.0015]))
        P_rsg = (10.0**logP_k18) * 10.0**(rng.normal(0.0, 0.25, N))
    elif model_name == "M5_StochOnly":
        n_ts, C_T = 1, 216.0
        P_rsg = np.full(N, 1e6)
    else:
        raise ValueError(model_name)

    P_prog = P_rsg.copy()

    # Binary stripped He stars (Fuller & Lu 2022 Eqs. 9-11; Hu+2023)
    M_exp = (0.30 if Z_mode == "solar" else 0.38) * M
    scat_fl = 10.0**(rng.normal(0.0, 0.18, N))
    P_wide_he = (0.025 * (M_exp / 30.0)**(-0.25) if Z_mode == "solar" else 0.010 * (M_exp / 30.0)**(-0.60)) * scat_fl
    P_wide_he = np.where(M_exp < 4.0, 0.050 * scat_fl, P_wide_he)
    P_tight_he = 0.0014 * (M_exp / 30.0)**(-1.6) * (P_orb / 0.5)**1.0 * scat_fl
    P_tight_he = np.where(M_exp < 4.0, np.minimum(0.050 * scat_fl, P_tight_he), P_tight_he)
    P_tight_he = np.clip(P_tight_he, 0.001, P_wide_he)

    p15_fuller = 0.1335
    if model_name == "M3_Eggenberger22":
        rel_scale = (P_H05_BASE[1] * C_T**(3.0 / 5.0)) / p15_fuller
        P_wide_he = P_wide_he * rel_scale
        P_tight_he = np.clip(P_tight_he * (rel_scale**0.5), 0.001, P_wide_he)
    elif model_name == "M2_Fuller19" and alpha_override is not None:
        P_wide_he = P_wide_he * alpha_override
        P_tight_he = np.clip(P_tight_he * (alpha_override**0.5), 0.001, P_wide_he)
    elif model_name == "M1_Heger05":
        rel_scale = P_H05_BASE[1] / p15_fuller
        P_wide_he = np.minimum(P_wide_he * rel_scale, P_rsg)
        P_tight_he = np.clip(P_tight_he * (rel_scale**0.5), 0.001, P_wide_he)

    if include_binaries and model_name != "M5_StochOnly":
        P_prog[channel == 1] = P_wide_he[channel == 1]
        P_prog[channel == 2] = P_tight_he[channel == 2]
        P_prog[channel == 4] = 10.0**(rng.uniform(np.log10(0.0015), np.log10(0.006), N))[channel == 4]

    # Fossil-field MS-merger channel (Schneider+2020; Frost+2024; Hu & Zhang 2025)
    Phi_fos = 10.0**(rng.normal(27.0, 0.45, N))
    if include_fossil and model_name != "M5_StochOnly":
        P_fos = 0.50 * (Phi_fos / 1e27)**0.65 * 10.0**(rng.normal(0.0, 0.25, N))
        P_prog[channel == 3] = np.maximum(P_fos[channel == 3], 0.05)

    J_prog = 2.0 * np.pi * I_ns / P_prog
    Om_center = (2.0 * np.pi / P_prog) / f_col_center

    if include_stochastic:
        w_hi = 1.0 / (1.0 + np.exp(-(M - 10.25) / 0.35))
        mu_L = (1.0 - w_hi) * MU_L_LOW + w_hi * MU_L_HI
        sig_L = (1.0 - w_hi) * SIG_L_LOW + w_hi * SIG_L_HI
        J_stoch = stoch_scale * (10.0**(rng.normal(mu_L, sig_L)))
        cos_th = rng.uniform(-1.0, 1.0, N)
        J_ns = np.sqrt(J_prog**2 + J_stoch**2 + 2.0 * J_prog * J_stoch * cos_th)
    else:
        J_stoch = np.zeros(N)
        J_ns = J_prog.copy()

    P_NS = np.maximum(2.0 * np.pi * I_ns / J_ns, 0.001)

    # Pre-collapse radiative iron core (m=1.3 Msun, Heger+2005 Table 3)
    rho_c = 5e7 * 10.0**(rng.normal(0.0, 0.10, N))
    R_c = 1.2e8 * (np.minimum(M, 30.0) / 15.0)**0.15 * 10.0**(rng.normal(0.0, 0.05, N))
    Neff_c = 8.3113 * (rho_c / 5e7)**0.5
    q_rad = 5.526 * 10.0**(rng.normal(0.0, 0.12, N))
    Om_Rc = Om_center / (1.0 + (R_c / A_rot)**2)

    wA_c = np.minimum(Om_Rc * (C_T * q_rad * Om_Rc / Neff_c)**(1.0 / n_ts), np.sqrt(0.1) * Om_Rc)
    B_phi_rad = np.sqrt(4.0 * np.pi * rho_c) * R_c * wA_c
    B_r_rad = B_phi_rad * (wA_c / Neff_c)
    lr_over_r = np.minimum(wA_c / Neff_c, 1.0)
    Phi_coh_rad = np.pi * R_c**2 * B_r_rad
    Phi_aniso_rad = Phi_coh_rad * lr_over_r**0.5
    Phi_iso_rad = Phi_coh_rad * lr_over_r**1.5

    if model_name == "M4_Kissin18":
        Phi_k18 = 7.5e25 * 10.0**(rng.normal(0.0, 0.30, N))
        B_r_rad = Phi_k18 / (np.pi * R_c**2)
        B_phi_rad = np.maximum(B_phi_rad, B_r_rad)
        Phi_aniso_rad = Phi_k18
        Phi_iso_rad = Phi_k18

    # 3D convective Si-burning shell (Griffiths+2026 Paper I T2 & Paper II Eq. 10, HL units)
    rho_sh = 3.03e6 * 10.0**(rng.normal(0.0, 0.15, N))
    r_sh = 3.3e8 * (np.minimum(M, 30.0) / 15.0)**0.20 * 10.0**(rng.normal(0.0, 0.08, N))
    Om_sh = Om_center / (1.0 + (r_sh / A_rot)**2)
    B_conv_sat = np.sqrt(rho_sh) * r_sh * Om_sh * np.sqrt(2.0)
    chi_conv = np.clip(0.76 * (np.maximum(Om_sh, 1e-6) / 0.01)**0.09, 0.70, 1.15)
    B_pol_conv = B_conv_sat / np.sqrt(1.0 + chi_conv**2)
    B_tor_conv = chi_conv * B_pol_conv

    is_f = (channel == 3) & include_fossil & (model_name != "M5_StochOnly")
    B_r_eff = np.where(is_f, Phi_fos / (np.pi * R_c**2), B_r_rad)
    B_phi_eff = np.where(is_f, np.maximum(B_phi_rad, B_r_eff), B_phi_rad)
    Phi_aniso_eff = np.where(is_f, Phi_fos, Phi_aniso_rad)
    Phi_iso_eff = np.where(is_f, Phi_fos, Phi_iso_rad)
    B_pol_conv_eff = np.where(is_f, np.maximum(B_pol_conv, B_r_eff * (R_c / r_sh)**2), B_pol_conv)

    return {
        "M": M, "channel": channel, "P_prog": P_prog, "P_NS": P_NS,
        "Om_center": Om_center, "Om_Rc": Om_Rc, "Om_sh": Om_sh,
        "P_core_center": 2*np.pi/Om_center,
        "B_phi_rad": B_phi_eff, "B_r_rad": B_r_eff,
        "B_pol_conv": B_pol_conv_eff, "B_tor_conv": B_tor_conv,
        "Phi_aniso": Phi_aniso_eff, "Phi_iso": Phi_iso_eff,
        "rho_c": rho_c, "R_c": R_c, "rho_sh": rho_sh, "r_sh": r_sh,
        "is_fossil": is_f, "J_prog": J_prog, "J_stoch": J_stoch,
    }


def main():
    t0 = time.time()
    verify_theorems_and_benchmarks()

    psr_rows = [r for r in IGOSHEV2022_56NS if r[2] == "PSR"]
    mag_rows = [r for r in IGOSHEV2022_56NS if r[2] in ("AXP", "SGR", "HBRP")]
    cco_rows = [r for r in IGOSHEV2022_56NS if r[2] == "CCO"]
    assert len(IGOSHEV2022_56NS) == 56 and len(psr_rows) == 45 and len(mag_rows) == 8 and len(cco_rows) == 3

    refs = fit_igoshev_benchmarks(psr_rows)

    # =========================================================================
    # PART 3: CENSORED LIKELIHOOD AUDIT OF PUBLISHED CORE-SPIN PRESCRIPTIONS
    # =========================================================================
    print("\n" + "=" * 96)
    print("PART 3: CENSORED SNR-AGE LIKELIHOOD AUDIT (IGOSHEV+2022 45 RADIO PULSARS)")
    print("=" * 96)
    configs = [
        ("M1 (Heger+05, Single)",              "M1_Heger05",       "solar", False, False, False, False),
        ("M1 + Stoch",                         "M1_Heger05",       "solar", False, True,  False, False),
        ("M2 (Fuller+19, Single)",             "M2_Fuller19",      "solar", False, False, False, False),
        ("M2 + Bin (FL22) + Fos",              "M2_Fuller19",      "solar", True,  False, True,  False),
        ("M2 + Stoch",                         "M2_Fuller19",      "solar", False, True,  False, False),
        ("M2 + Bin + Fos + Stoch [Z_sun]",     "M2_Fuller19",      "solar", True,  True,  True,  False),
        ("M2 + Bin + Fos + Stoch [0.1 Z_sun]", "M2_Fuller19",      "lowZ",  True,  True,  True,  False),
        ("M3 (Egg+22 CT=216, Single)",         "M3_Eggenberger22", "solar", False, False, False, False),
        ("M3 + Bin + Fos",                     "M3_Eggenberger22", "solar", True,  False, True,  False),
        ("M3 + Stoch",                         "M3_Eggenberger22", "solar", False, True,  False, False),
        ("M3 + Bin + Fos + Stoch [Z_sun]",     "M3_Eggenberger22", "solar", True,  True,  True,  False),
        ("M3 + Bin + Fos + Stoch [BH-isl]",    "M3_Eggenberger22", "solar", True,  True,  True,  True),
        ("M3 + Bin + Fos + Stoch [0.1 Z_sun]", "M3_Eggenberger22", "lowZ",  True,  True,  True,  False),
        ("M4 (Kissin+18, Single)",             "M4_Kissin18",      "solar", False, False, False, False),
        ("M4 + Stoch",                         "M4_Kissin18",      "solar", False, True,  False, False),
        ("M5 (Burrows+24 Stoch Only)",         "M5_StochOnly",     "solar", False, True,  False, False),
    ]
    print(f"{'Model':36s} | {'medP':>6s} | {'sig':>5s} | {'d2L_A':>9s} | {'d2L_A0':>9s} | {'d2L_B':>9s} | {'KS_p':>5s}")
    print("-" * 96)
    pops = {}
    stats_audit = {}
    for label, mn, zm, ib, ist, ifos, bhi in configs:
        pop = generate_population(mn, N=120000, Z_mode=zm, include_binaries=ib,
                                  include_stochastic=ist, include_fossil=ifos, bh_island=bhi, seed=2026)
        pops[label] = pop
        pe = pop["P_NS"][~pop["is_fossil"]] if ifos else pop["P_NS"]
        nA, _, _, ksp = eval_sample_likelihood(pe, psr_rows, "A", False)
        nA0, _, _, _  = eval_sample_likelihood(pe, psr_rows, "A", True)
        nB, _, _, _   = eval_sample_likelihood(pe, psr_rows, "B", False)
        dA, dA0, dB = 2*(nA - refs["A"]), 2*(nA0 - refs["A0"]), 2*(nB - refs["B"])
        stats_audit[label] = (np.median(pe)*1e3, np.std(np.log10(pe)), dA, dA0, dB, ksp)
        print(f"{label:36s} | {np.median(pe)*1e3:5.1f}ms | {np.std(np.log10(pe)):5.3f} | "
              f"{dA:+9.2f} | {dA0:+9.2f} | {dB:+9.2f} | {ksp:5.3f}")

    # Assert key likelihood conclusions
    assert stats_audit["M1 (Heger+05, Single)"][2] > 1000.0
    assert stats_audit["M1 + Stoch"][3] > 200.0
    assert stats_audit["M3 + Bin + Fos + Stoch [Z_sun]"][2] < 6.0
    assert stats_audit["M3 + Bin + Fos + Stoch [Z_sun]"][4] < 4.0
    assert stats_audit["M3 + Bin + Fos + Stoch [Z_sun]"][2] < stats_audit["M2 + Bin + Fos + Stoch [Z_sun]"][2]
    assert stats_audit["M3 + Bin + Fos + Stoch [Z_sun]"][2] < stats_audit["M5 (Burrows+24 Stoch Only)"][2]

    # =========================================================================
    # PART 4: CONTINUOUS PROFILE LIKELIHOOD & STOCHASTIC-SPIN MASKING BOUND
    # =========================================================================
    print("\n" + "=" * 96)
    print("PART 4: PROFILE-LIKELIHOOD IDENTIFIABILITY SCAN (C_T for n=1; alpha_eff for n=3)")
    print("=" * 96)
    CT_grid = [1.0, 3.0, 10.0, 20.0, 35.0, 50.0, 75.0, 100.0, 150.0, 216.0, 350.0, 500.0, 1000.0, 3000.0, 10000.0]
    print(f"{'C_T (n=1)':>10s} | {'Stoch d2L_A':>11s} | {'Stoch d2L_A0':>12s} | {'Stoch d2L_B':>11s} | {'medP':>6s} | {'NoStoch d2L_A0':>14s}")
    ct_res = []
    for ct in CT_grid:
        ps = generate_population("M3_Eggenberger22", N=100000, include_binaries=True,
                                 include_stochastic=True, include_fossil=True, CT_override=ct, seed=2026)
        pns = generate_population("M3_Eggenberger22", N=100000, include_binaries=True,
                                  include_stochastic=False, include_fossil=True, CT_override=ct, seed=2026)
        pe_s, pe_ns = ps["P_NS"][~ps["is_fossil"]], pns["P_NS"][~pns["is_fossil"]]
        nA = 2*(eval_sample_likelihood(pe_s, psr_rows, "A", False)[0] - refs["A"])
        nA0 = 2*(eval_sample_likelihood(pe_s, psr_rows, "A", True)[0] - refs["A0"])
        nB = 2*(eval_sample_likelihood(pe_s, psr_rows, "B", False)[0] - refs["B"])
        nA0_ns = 2*(eval_sample_likelihood(pe_ns, psr_rows, "A", True)[0] - refs["A0"])
        ct_res.append((ct, nA, nA0, nB))
        print(f"{ct:10.1f} | {nA:+11.2f} | {nA0:+12.2f} | {nB:+11.2f} | {np.median(pe_s)*1e3:5.1f}ms | {nA0_ns:+14.2f}")

    # Verify sharp lower bound and flat upper plateau (Mode A & Mode B)
    min_A = min(r[1] for r in ct_res)
    min_B = min(r[3] for r in ct_res)
    assert ct_res[0][1] - min_A > 1000.0  # C_T=1 hugely excluded
    # All C_T >= 75 lie within delta(2lnL) < 3.0 of minimum in Mode A & Mode B (flat upper plateau!)
    for ct, nA, nA0, nB in ct_res:
        if ct >= 75.0:
            assert (nA - min_A) < 3.0 and (nB - min_B) < 3.0, f"Plateau failed at C_T={ct}"
    print("  Identifiability plateau verified: C_T=1 excluded by >1000 in 2*dlnL; all C_T in [75, 10000] within <3.0 of min (Mode A & B)!")

    alpha_grid = [0.10, 0.25, 0.50, 0.75, 1.00, 1.50, 2.00, 3.00, 5.00, 10.00]
    print(f"\n{'alpha(n=3)':>10s} | {'Stoch d2L_A':>11s} | {'Stoch d2L_A0':>12s} | {'Stoch d2L_B':>11s} | {'medP':>6s} | {'NoStoch d2L_A0':>14s}")
    for al in alpha_grid:
        ps = generate_population("M2_Fuller19", N=100000, include_binaries=True,
                                 include_stochastic=True, include_fossil=True, alpha_override=al, seed=2026)
        pns = generate_population("M2_Fuller19", N=100000, include_binaries=True,
                                  include_stochastic=False, include_fossil=True, alpha_override=al, seed=2026)
        pe_s, pe_ns = ps["P_NS"][~ps["is_fossil"]], pns["P_NS"][~pns["is_fossil"]]
        nA = 2*(eval_sample_likelihood(pe_s, psr_rows, "A", False)[0] - refs["A"])
        nA0 = 2*(eval_sample_likelihood(pe_s, psr_rows, "A", True)[0] - refs["A0"])
        nB = 2*(eval_sample_likelihood(pe_s, psr_rows, "B", False)[0] - refs["B"])
        nA0_ns = 2*(eval_sample_likelihood(pe_ns, psr_rows, "A", True)[0] - refs["A0"])
        print(f"{al:10.2f} | {nA:+11.2f} | {nA0:+12.2f} | {nB:+11.2f} | {np.median(pe_s)*1e3:5.1f}ms | {nA0_ns:+14.2f}")

    # Stochastic-spin masking fraction by progenitor mass
    print("\nStochastic-spin dominance fraction P(J_stoch > J_prog) by mass bin:")
    for label in ["M2 + Bin + Fos + Stoch [Z_sun]", "M3 + Bin + Fos + Stoch [Z_sun]"]:
        pop = pops[label]
        print(f"  [{label}]")
        for mlo, mhi in [(8.5, 10.0), (10.0, 12.0), (12.0, 18.0), (18.0, 25.0), (8.5, 45.0)]:
            mask = (pop["M"] >= mlo) & (pop["M"] < mhi)
            fdom = float(np.mean(pop["J_stoch"][mask] > pop["J_prog"][mask]))
            mrat = float(np.median(pop["J_stoch"][mask] / pop["J_prog"][mask]))
            print(f"    M in [{mlo:4.1f}, {mhi:4.1f}) Msun: P(J_stoch>J_prog)={100*fdom:5.1f}%, med(J_stoch/J_prog)={mrat:.2f}")
    assert np.mean(pops["M3 + Bin + Fos + Stoch [Z_sun]"]["J_stoch"] > pops["M3 + Bin + Fos + Stoch [Z_sun]"]["J_prog"]) > 0.70

    # =========================================================================
    # PART 5: JOINT DISTRIBUTION, CORRELATIONS & ALL 5 PNS AMPLIFICATION THRESHOLDS
    # =========================================================================
    print("\n" + "=" * 96)
    print("PART 5: JOINT DISTRIBUTION, TWO-BRANCH CORRELATIONS & PNS THRESHOLD FRACTIONS")
    print("=" * 96)
    R_ns = 1.2e6
    Phi_mag = np.pi * R_ns**2 * 1e14
    Phi_psr = np.pi * R_ns**2 * 1e12

    for label in ["M1 (Heger+05, Single)",
                  "M2 + Bin + Fos + Stoch [Z_sun]", "M2 + Bin + Fos + Stoch [0.1 Z_sun]",
                  "M3 + Bin + Fos + Stoch [Z_sun]", "M3 + Bin + Fos + Stoch [0.1 Z_sun]",
                  "M4 + Stoch", "M5 (Burrows+24 Stoch Only)"]:
        pop = pops[label]
        Om_ns = 2.0 * np.pi / pop["P_NS"]
        # Guilet, Muller & Janka (2015, 1410.1874) Eq. 16 viscous MRI threshold (rho=1e13, nu=2e10)
        B_pns_mri_10 = 6.0e11 * (Om_ns / 1000.0)**(-0.5)
        B_pns_mri_30 = 1.8e12 * (Om_ns / 1000.0)**(-0.5)
        B_pns_1d = pop["B_r_rad"] * (1e13 / pop["rho_c"])**(2.0 / 3.0)
        B_pns_3d = pop["B_pol_conv"] * (1e13 / pop["rho_sh"])**(2.0 / 3.0)
        B_pns_c3d = np.maximum(B_pns_1d, B_pns_3d)
        spin_mri = pop["P_NS"] <= 0.010

        f_fc_m = float(np.mean(pop["Phi_aniso"] >= Phi_mag))
        f_fc_p = float(np.mean(pop["Phi_aniso"] >= Phi_psr))
        f_w22_p = float(np.mean(pop["P_prog"] <= 0.020))
        f_w22_t = float(np.mean(pop["P_NS"] <= 0.020))
        f_w30_t = float(np.mean(pop["P_NS"] <= 0.030))
        f_r6_p = float(np.mean(pop["P_prog"] <= 0.006))
        f_r6_t = float(np.mean(pop["P_NS"] <= 0.006))
        f_mri_s = float(np.mean(spin_mri))
        f_mri_1d10 = float(np.mean(spin_mri & (B_pns_1d >= B_pns_mri_10)))
        f_mri_3d10 = float(np.mean(spin_mri & (B_pns_c3d >= B_pns_mri_10)))
        f_mri_1d30 = float(np.mean(spin_mri & (B_pns_1d >= B_pns_mri_30)))
        f_mri_3d30 = float(np.mean(spin_mri & (B_pns_c3d >= B_pns_mri_30)))
        f_w1d = float(np.mean(B_pns_1d * Om_ns >= 1e15))
        f_w3d = float(np.mean(B_pns_c3d * Om_ns >= 1e15))
        f_ms_p = float(np.mean((pop["Phi_aniso"] >= Phi_mag) | (pop["P_prog"] <= 0.006)))
        f_ms_t = float(np.mean((pop["Phi_aniso"] >= Phi_mag) | (pop["P_NS"] <= 0.006)))
        f_mw22 = float(np.mean((pop["Phi_aniso"] >= Phi_mag) | (pop["P_NS"] <= 0.020)))

        print(f"\n[{label}]")
        print(f"  P_core,0[s] 5/50/95%: {np.percentile(pop['P_core_center'],5):6.1f} / {np.median(pop['P_core_center']):6.1f} / {np.percentile(pop['P_core_center'],95):6.1f}")
        print(f"  B_phi_rad={np.median(pop['B_phi_rad']):.2e} G (5-95%: {np.percentile(pop['B_phi_rad'],5):.2e}-{np.percentile(pop['B_phi_rad'],95):.2e})")
        print(f"  B_r_rad  ={np.median(pop['B_r_rad']):.2e} G (5-95%: {np.percentile(pop['B_r_rad'],5):.2e}-{np.percentile(pop['B_r_rad'],95):.2e})")
        print(f"  B_pol_sh ={np.median(pop['B_pol_conv']):.2e} G (5-95%: {np.percentile(pop['B_pol_conv'],5):.2e}-{np.percentile(pop['B_pol_conv'],95):.2e})")
        print(f"  Phi_aniso={np.median(pop['Phi_aniso']):.2e} Mx | Phi_iso={np.median(pop['Phi_iso']):.2e} Mx")
        print(f"  1. Flux Comp:     Mag(>=1e14G)={100*f_fc_m:5.2f}% | PSR(>=1e12G)={100*f_fc_p:5.2f}%")
        print(f"  2. White+22 Dyn:  P_prog<=20ms: {100*f_w22_p:5.2f}% | P_NS<=20ms: {100*f_w22_t:5.2f}% | P_NS<=30ms: {100*f_w30_t:5.2f}%")
        print(f"  3. Raynaud+20/TS: P_prog<=6ms:  {100*f_r6_p:5.2f}% | P_NS<=6ms:  {100*f_r6_t:5.2f}%")
        print(f"  4. Guilet+15 MRI: Spin(<=10ms)={100*f_mri_s:5.2f}% | sig10(1D->3D): {100*f_mri_1d10:5.2f}%->{100*f_mri_3d10:5.2f}% | "
              f"sig30(1D->3D): {100*f_mri_1d30:5.2f}%->{100*f_mri_3d30:5.2f}%")
        print(f"  5. Winding(1e15): 1D_rad={100*f_w1d:5.2f}% -> 3D_conv={100*f_w3d:5.2f}%")
        print(f"  >> Magnetar Sum:  Strict(Fos|P_prog<=6ms)={100*f_ms_p:5.2f}% | (Fos|P_NS<=6ms)={100*f_ms_t:5.2f}% | "
              f"W22(Fos|P_NS<=20ms)={100*f_mw22:5.2f}%  [Obs: 11.8-40%]")

        if label == "M3 + Bin + Fos + Stoch [Z_sun]":
            # Assert core scientific claims
            assert f_fc_m < 0.07 and f_ms_p < 0.08  # Strict pre-collapse falls short of obs >= 12%
            assert 0.15 < f_mw22 < 0.30             # White+22 + Fos lands cleanly in obs [12%, 40%]
            assert f_mri_3d10 > 5.0 * f_mri_1d10    # 3D convective shell unlocks >5x more MRI progenitors!

        if "Bin + Fos" in label or "M4" in label:
            lgOm = np.log10(pop["Om_center"])
            nf, ff = ~pop["is_fossil"], pop["is_fossil"]
            for qn in ["B_phi_rad", "B_r_rad", "B_pol_conv", "Phi_aniso", "Phi_iso"]:
                lgy = np.log10(np.maximum(pop[qn], 1e-30))
                sp_a = spearmanr(lgOm, lgy).statistic
                pr_a = pearsonr(lgOm, lgy).statistic
                sp_nf = spearmanr(lgOm[nf], lgy[nf]).statistic
                sp_ff = spearmanr(lgOm[ff], lgy[ff]).statistic if np.sum(ff) > 10 else np.nan
                print(f"    corr(lgOm, lg {qn:10s}): ALL(Sp={sp_a:+.3f}, Pr={pr_a:+.3f}) | Non-fos={sp_nf:+.3f} | Fos={sp_ff:+.3f}")

    # =========================================================================
    # PART 6: SENSITIVITY AUDITS (f_fos & STOCHASTIC SPIN AMPLITUDE)
    # =========================================================================
    print("\n" + "=" * 96)
    print("PART 6: SENSITIVITY AUDITS (FOSSIL FRACTION f_fos & STOCHASTIC SPIN AMPLITUDE)")
    print("=" * 96)
    print("Sensitivity 1 — Correlation vs fossil fraction f_fos (M3 + Bin + Stoch, Z_sun):")
    for ffos in [0.0, 0.05, 0.075, 0.10, 0.15]:
        p = generate_population("M3_Eggenberger22", N=80000, f_fos=ffos, include_fossil=(ffos > 0), seed=2026)
        lgOm = np.log10(p["Om_center"])
        print(f"  f_fos={100*ffos:4.1f}%: B_r(Sp={spearmanr(lgOm,np.log10(p['B_r_rad'])).statistic:+.3f}, Pr={pearsonr(lgOm,np.log10(p['B_r_rad'])).statistic:+.3f}) | "
              f"Phi_aniso(Sp={spearmanr(lgOm,np.log10(p['Phi_aniso'])).statistic:+.3f}, Pr={pearsonr(lgOm,np.log10(p['Phi_aniso'])).statistic:+.3f}) | "
              f"B_pol_sh(Sp={spearmanr(lgOm,np.log10(p['B_pol_conv'])).statistic:+.3f}, Pr={pearsonr(lgOm,np.log10(p['B_pol_conv'])).statistic:+.3f})")

    print("\nSensitivity 2 — Stochastic spin amplitude (0.5x, 1.0x, 1.5x Burrows+2024) on M3 + Bin + Fos:")
    for sc in [0.5, 1.0, 1.5]:
        p = generate_population("M3_Eggenberger22", N=80000, stoch_scale=sc, seed=2026)
        pe = p["P_NS"][~p["is_fossil"]]
        nA, _, _, ksp = eval_sample_likelihood(pe, psr_rows, "A", False)
        nA0 = eval_sample_likelihood(pe, psr_rows, "A", True)[0]
        f20 = 100.0 * np.mean(p["P_NS"] <= 0.020)
        f6  = 100.0 * np.mean(p["P_NS"] <= 0.006)
        fw22 = 100.0 * np.mean((p["Phi_aniso"] >= Phi_mag) | (p["P_NS"] <= 0.020))
        print(f"  stoch={sc:.1f}x: medP={np.median(pe)*1e3:5.1f}ms, sig={np.std(np.log10(pe)):.3f}, "
              f"d2L_A={2*(nA-refs['A']):+6.2f}, d2L_A0={2*(nA0-refs['A0']):+6.2f}, KS_p={ksp:.3f} | "
              f"P<=20ms={f20:5.2f}%, P<=6ms={f6:4.2f}%, W22_mag={fw22:5.2f}%")

    print(f"\nALL ASSERTIONS PASSED. Total standalone runtime: {time.time() - t0:.2f} s")


if __name__ == "__main__":
    main()
