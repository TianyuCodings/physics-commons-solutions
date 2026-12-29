#!/usr/bin/env python3
"""
Verification script for PC-006032 (Revised Submission):
Equilibrium multimegabar phase boundaries of silica (SiO2) beyond seifertite (0.1 - 5 TPa).

Uses Python 3 stdlib, numpy, and scipy only (no network, no external files).
Reproduces every quantitative result, volume-interpolation sensitivity check,
melting-curve fit-form spread, thermodynamic identity check, Schreinemakers
angular audit, Monte Carlo uncertainty propagation, conditional post-pyrite
topology audit, and numerical convergence test reported in SOLUTION.md and CHANGES.md.
"""

import math
import time
import numpy as np
from scipy.optimize import brentq, curve_fit
from scipy.integrate import quad
from scipy.interpolate import interp1d, CubicSpline, PchipInterpolator
from scipy.stats import chi2

# =============================================================================
# 0. EXACT PHYSICAL CONSTANTS (SI / CODATA 2018)
# =============================================================================
N_A = 6.02214076e23           # mol^-1
k_B = 1.380649e-23            # J K^-1
e_charge = 1.602176634e-19    # C (= J/eV)
R = N_A * k_B                 # 8.31446261815324 J mol^-1 K^-1
k_B_eV = k_B / e_charge       # 8.617333262e-5 eV K^-1

# Exact unit conversions for SiO2 (3 atoms per formula unit)
A3_FU_TO_CM3_MOL = 1e-24 * N_A         # 0.602214076 cm^3 mol^-1 per (A^3/f.u.)
A3_ATOM_TO_CM3_MOL = 3.0 * 1e-24 * N_A # 1.806642228 cm^3 mol^-1 per (A^3/atom)
MEV_ATOM_TO_JMOL = 3.0 * 1e-3 * e_charge * N_A  # 289.455996 J mol^-1 per (meV/atom)
GPA_A3_PER_EV = e_charge / 1e-30 / 1e9          # 160.2176634 GPa A^3 / eV

# Precomputed Gauss-Legendre quadrature nodes/weights (cancellation-free integration)
GL16_X, GL16_W = np.polynomial.legendre.leggauss(16)
GL32_X, GL32_W = np.polynomial.legendre.leggauss(32)

# =============================================================================
# 1. EMBEDDED PUBLISHED DATASETS (FROM OPENED PRIMARY SOURCES)
# =============================================================================
# 1A. Park, Deng & Deng (2025/2026, arXiv:2510.13119, PRB) Table I:
# Columns: P [GPa], Tm [K] (+/-5 K bracket), dT/dP_Simon [K/GPa], dVm [A^3/atom],
#          dSm_Simon [J mol^-1 K^-1], dHm_Simon [kJ mol^-1]
PARK25_SEIF_SCAN = np.array([
    [120.0, 6585.0, 13.13, 0.294, 40.4, 266.0],
    [140.0, 6795.0,  9.45, 0.229, 43.8, 298.0],
    [160.0, 6970.0,  7.42, 0.182, 44.2, 308.0],
    [180.0, 7125.0,  6.13, 0.142, 41.8, 298.0],
    [200.0, 7225.0,  5.24, 0.108, 37.4, 270.0],
    [220.0, 7310.0,  4.58, 0.080, 31.6, 231.0],
])
PARK25_PYR_SCAN = np.array([
    [160.0, 6650.0, 16.73, 0.319, 34.4, 229.0],
    [180.0, 6955.0, 14.24, 0.283, 36.0, 250.0],
    [200.0, 7225.0, 12.46, 0.254, 36.9, 266.0],
    [220.0, 7465.0, 11.11, 0.228, 37.1, 277.0],
    [240.0, 7665.0, 10.06, 0.204, 36.7, 281.0],
    [260.0, 7865.0,  9.21, 0.184, 36.2, 285.0],
])
PARK25_SEIF_PBESOL = np.array([
    [100.0, 5830.0, 14.14, 0.303, 38.7, 226.0],
    [120.0, 6055.0,  9.29, 0.227, 44.2, 268.0],
    [140.0, 6220.0,  6.97, 0.172, 44.5, 277.0],
    [160.0, 6355.0,  5.60, 0.126, 40.6, 258.0],
    [180.0, 6450.0,  4.70, 0.088, 34.0, 219.0],
    [200.0, 6515.0,  4.05, 0.058, 25.9, 169.0],
])
PARK25_PYR_PBESOL = np.array([
    [140.0, 6015.0, 15.70, 0.319, 36.7, 221.0],
    [160.0, 6305.0, 13.66, 0.276, 36.5, 230.0],
    [180.0, 6555.0, 12.15, 0.243, 36.1, 237.0],
    [200.0, 6810.0, 10.98, 0.215, 35.4, 241.0],
    [220.0, 7005.0, 10.04, 0.191, 34.3, 240.0],
    [240.0, 7195.0,  9.27, 0.172, 33.6, 242.0],
])

# Published Simon-Glatzel parameters from arXiv:2510.13119 Sec. III.B: (T0, P0, a, c)
PARK25_SIMON_PUB = {
    'seif_SCAN':   (6585.0, 120.0, 45.77, 10.96),
    'pyr_SCAN':    (6650.0, 160.0, 87.15,  4.56),
    'seif_PBEsol': (5830.0, 100.0, 34.36, 12.00),
    'pyr_PBEsol':  (6015.0, 140.0, 97.42,  3.93),
}

# Static 0 K DFT seifertite-pyrite transition from arXiv:2510.13119 Sec. III.C & Fig. S4:
PARK25_0K = {
    'SCAN':   {'P0_GPa': 242.0, 'dV_A3fu': -0.493, 'Theta_D': 1133.0, 'claim_slope': -6.1, 'rmse_216': 5.0},
    'PBEsol': {'P0_GPa': 198.0, 'dV_A3fu': -0.542, 'Theta_D': 1133.0, 'claim_slope': -5.5, 'rmse_216': 8.55},
}

# 1B. Park, Peng & Deng (2026, arXiv:2605.16123, PRB) Table S2 thermal BM3 EOS
# P(V,T) = P_BM3(V; V0, K0, Kp) + [a - b*(V/V0) + c*(V/V0)^2] * (T - 3000 K)  [GPa]
# Verified against Fig. S3 of arXiv:2605.16123 (a, b, c directly in GPa/K).
PARK26_EOS = {
    'seif_SCAN':   (14.58, 283.0, 3.91, 0.052, 0.122, 0.082),
    'seif_PBEsol': (14.82, 262.0, 3.97, 0.009, 0.007, 0.005),
    'pyr_SCAN':    (14.05, 291.0, 3.96, 0.015, 0.020, 0.013),
    'pyr_PBEsol':  (14.02, 300.0, 3.87, 0.044, 0.107, 0.080),
}

# 1C. Mazevet, Tsuchiya et al. (2015, arXiv:1408.3806) Fig. 1 vector EPS exact vertices
MAZ15_MELT_VEC = np.array([
    [ 143.9,  6002.2],
    [ 322.0,  6600.8],
    [ 463.8,  7051.8],
    [ 605.2,  7500.0],  # post-pyrite melting kink
    [ 799.3,  8800.1],
    [1208.2, 10501.1],
    [1780.3, 11801.2],
    [2500.3, 13402.0],
    [3460.1, 14501.7],  # bracketed by solid (3440.4, 14000.6) and liquid (3476.1, 15000.0)
])

# 1D. Huang, Wentzcovitch et al. (2025/2026, arXiv:2512.03295) Fig. S5(c) LDA QHA
# Sub-pixel digitized (T [K], P [GPa]) coordinates of pure SiO2 post-pyrite phase boundaries
# (0 K anchors 667 GPa and 914 GPa quoted explicitly in Sec. 3.1 of arXiv:2512.03295)
HW25_PYR_R3 = np.array([
    [   0.0, 667.0], [ 200.0, 663.4], [ 600.0, 661.1], [1000.0, 658.9],
    [1400.0, 656.0], [1800.0, 653.0], [2200.0, 650.0], [2600.0, 646.3],
    [3000.0, 642.6], [3400.0, 638.2], [3800.0, 634.5], [4200.0, 629.3],
    [4600.0, 624.1], [5000.0, 619.0], [5400.0, 613.0], [5800.0, 606.4],
    [6200.0, 599.7], [6600.0, 592.3], [7000.0, 584.9], [7400.0, 576.0],
    [7800.0, 565.7], [8200.0, 555.3], [8600.0, 544.2], [9000.0, 531.7],
    [9400.0, 517.8], [9600.0, 510.4], [9782.0, 503.0],
])
HW25_R3_FE2P = np.array([
    [   0.0, 914.0], [ 200.0, 910.5], [ 600.0, 906.8], [1000.0, 903.1],
    [1400.0, 899.4], [1800.0, 895.7], [2200.0, 892.0], [2600.0, 889.0],
    [3000.0, 885.3], [3400.0, 881.6], [3800.0, 877.9], [4200.0, 872.7],
    [4600.0, 867.6], [5000.0, 862.4],
])
HW25_R3_COT = np.array([
    [5200.0, 858.7], [5600.0, 845.4], [6000.0, 830.6], [6400.0, 814.3],
    [6800.0, 798.0], [7200.0, 778.8], [7600.0, 758.1], [8000.0, 733.6],
    [8400.0, 705.9], [8800.0, 673.3], [9200.0, 628.1], [9400.0, 600.0],
    [9500.0, 583.7], [9600.0, 564.4], [9700.0, 537.0], [9782.0, 516.3],
])
HW25_COT_FE2P = np.array([
    [5200.0, 865.3], [5600.0, 881.6], [6000.0, 897.9], [6400.0, 914.9],
    [6800.0, 929.7], [7200.0, 946.7], [7600.0, 962.3], [8000.0, 977.8],
    [8400.0, 993.4], [8800.0,1009.6], [9200.0,1024.4], [9600.0,1040.7],
    [9800.0,1048.8],
])

# 1E. Schoelmerich et al. (2020, Sci. Rep. 10, PMC7311448) stishovite 300 K BM3 EOS & XRD datum:
# V0 = 46.5 A^3 per 2 f.u. = 23.25 A^3/f.u. = 14.0015 cm^3/mol; K0 = 307 +/- 4 GPa; Kp = 4.66 +/- 0.15
STISH_EOS_300K = (23.25 * A3_FU_TO_CM3_MOL, 307.0, 4.66)
SCHOEL_336 = {'P_GPa': 336.0, 'P_err': 13.0, 'T_K': 4757.0,
              'V_cm3': 15.5 * A3_FU_TO_CM3_MOL, 'V_err': 0.2 * A3_FU_TO_CM3_MOL}

# =============================================================================
# 2. CORE THERMODYNAMIC & EOS HELPER FUNCTIONS
# =============================================================================
def P_bm3(V, V0, K0, Kp):
    x = (V0 / V) ** (1.0 / 3.0)
    return 1.5 * K0 * (x**7 - x**5) * (1.0 + 0.75 * (Kp - 4.0) * (x**2 - 1.0))

def V_park26(P, T, params):
    V0, K0, Kp, a, b, c = params
    f = lambda v: P_bm3(v, V0, K0, Kp) + (a - b*(v/V0) + c*(v/V0)**2)*(T - 3000.0) - P
    return brentq(f, 5.2, V0 * 1.15, xtol=1e-12, rtol=1e-12)

def V_stish_mgd(P, T, g0=1.35, q=1.0):
    V0, K0, Kp = STISH_EOS_300K
    def f(v):
        gamma = g0 * (v / V0)**q
        P_th = (gamma / (v * 1e-6)) * (9.0 * R * (T - 300.0)) * 1e-9
        return P_bm3(v, V0, K0, Kp) + P_th - P
    return brentq(f, 5.2, V0 * 1.15, xtol=1e-12, rtol=1e-12)

def simon_T(P, T0, P0, a, c):
    return T0 * ((P - P0) / a + 1.0) ** (1.0 / c)

def simon_dTdP(P, T0, P0, a, c):
    return (T0 / (a * c)) * ((P - P0) / a + 1.0) ** (1.0 / c - 1.0)

def kechin_T(P, T0, a, b, c, P0):
    return T0 * ((P - P0) / a + 1.0) ** b * np.exp(-c * (P - P0))

def kechin_dTdP(P, T0, a, b, c, P0):
    u = (P - P0) / a + 1.0
    return kechin_T(P, T0, a, b, c, P0) * (b / (a * u) - c)

def int_cc_lin(P_arr, dvp, P0, Pmid, S0, S1, gl_x=GL16_X, gl_w=GL16_W):
    """Cancellation-free 16-pt Gauss-Legendre evaluation of the Clausius-Clapeyron integral:
    int_{P0}^{P} dV(p) / [S0 + S1*(p - Pmid)] dp  [K], smooth across S1 = 0."""
    P_arr = np.asarray(P_arr, dtype=float)
    half = 0.5 * (P_arr - P0)
    mid = 0.5 * (P_arr + P0)
    p_nodes = mid[..., None] + half[..., None] * gl_x
    dv = np.polyval(dvp, p_nodes)
    ds = S0 + S1 * (p_nodes - Pmid)
    if np.any(ds <= 0.1):
        return np.full_like(P_arr, 1e9)
    return 1e3 * half * np.sum(gl_w * (dv / ds), axis=-1)

def int_cc_lin_exact_analytic(P_arr, dvp, P0, Pmid, S0, S1):
    """Exact closed-form antiderivative for quadratic dvp (cross-check against GL16)."""
    P_arr = np.asarray(P_arr, dtype=float)
    c2, c1, c0 = dvp
    A = c2
    B = 2.0 * c2 * Pmid + c1
    C = c2 * Pmid**2 + c1 * Pmid + c0
    u0, u = P0 - Pmid, P_arr - Pmid
    q1 = A / S1
    q0 = (B - q1 * S0) / S1
    rem = C - q0 * S0
    arg = (S0 + S1 * u) / (S0 + S1 * u0)
    return 1e3 * (0.5*q1*(u**2 - u0**2) + q0*(u - u0) + (rem/S1)*np.log(arg))

def debye_D3(x, epsabs=1e-11, epsrel=1e-11):
    if x <= 1e-7:
        return 1.0
    if x > 60.0:
        return (3.0 / x**3) * (np.pi**4 / 15.0)
    val, _ = quad(lambda t: t**3 / np.expm1(t), 0.0, x, epsabs=epsabs, epsrel=epsrel)
    return 3.0 * val / x**3

def S_debye_fu(T, Theta, epsabs=1e-11, epsrel=1e-11):
    """Molar Debye entropy for 3-atom SiO2 formula unit (high-T C_V = 9R)."""
    if T <= 1e-6:
        return 0.0
    x = Theta / T
    D3 = debye_D3(x, epsabs=epsabs, epsrel=epsrel)
    if x > 60.0:
        return 9.0 * R * (4.0 / 3.0 * D3)
    return 9.0 * R * (4.0 / 3.0 * D3 - np.log(-np.expm1(-x)))

def check_schreinemakers(rays_dP_dT, names):
    """Verify Schreinemakers' 180-degree rule: every sector between consecutive
    stable phase boundaries leaving a triple point must subtend < 180 deg."""
    angles = [math.degrees(math.atan2(dT / 1000.0, dP / 100.0)) % 360.0 for dP, dT in rays_dP_dT]
    order = np.argsort(angles)
    sorted_ang = [angles[i] for i in order]
    sectors = [(sorted_ang[(k + 1) % len(sorted_ang)] - sorted_ang[k]) % 360.0
               for k in range(len(sorted_ang))]
    assert abs(sum(sectors) - 360.0) < 1e-9
    return all(0.0 < s < 180.0 for s in sectors), sectors, [names[i] for i in order]

# =============================================================================
# 3. SECTION 1: THERMODYNAMIC AUDIT OF SEIFERTITE-PYRITE-LIQUID (100-500 GPa)
# =============================================================================
def run_section_1():
    print("=" * 84)
    print("SECTION 1: SEIFERTITE-PYRITE-LIQUID AUDIT, FIT-FORM SPREAD & CURVED GIBBS EOS")
    print("=" * 84)

    # 1.0 Quadrature & Debye convergence
    dv_test = np.polyfit(PARK25_SEIF_SCAN[:, 0], PARK25_SEIF_SCAN[:, 3] * A3_ATOM_TO_CM3_MOL, 2)
    P_test = PARK25_SEIF_SCAN[:, 0]
    val_gl16 = int_cc_lin(P_test, dv_test, 120.0, 170.0, 41.0, -0.06, GL16_X, GL16_W)
    val_gl32 = int_cc_lin(P_test, dv_test, 120.0, 170.0, 41.0, -0.06, GL32_X, GL32_W)
    val_ana  = int_cc_lin_exact_analytic(P_test, dv_test, 120.0, 170.0, 41.0, -0.06)
    err_gl = max(np.max(np.abs(val_gl16 - val_gl32)), np.max(np.abs(val_gl16 - val_ana)))
    assert err_gl < 1e-10, f"GL16 accuracy failed: {err_gl}"
    err_d3 = abs(debye_D3(1133.0 / 7229.0, 1e-8, 1e-8) - debye_D3(1133.0 / 7229.0, 1e-12, 1e-12))
    assert err_d3 < 1e-11, f"Debye quadrature convergence failed: {err_d3}"
    print(f"  Quadrature check: max|GL16 - exact| = {err_gl:.2e} K, Debye D3 tol diff = {err_d3:.2e} (PASS)")

    # 1.1 Reviewer Point 1: Volume-interpolation sensitivity of Park et al.'s published Simon curves
    print("\n--- 1.1 Volume-Interpolation Audit of Park et al. Published Simon Curves ---")
    for xc, sa, pa in [('SCAN', PARK25_SEIF_SCAN, PARK25_PYR_SCAN),
                       ('PBEsol', PARK25_SEIF_PBESOL, PARK25_PYR_PBESOL)]:
        sp = PARK25_SIMON_PUB[f'seif_{xc}']
        pp = PARK25_SIMON_PUB[f'pyr_{xc}']
        Ps, dVs_at = sa[:, 0], sa[:, 3]
        Pp, dVp_at = pa[:, 0], pa[:, 3]
        dVs = dVs_at * A3_ATOM_TO_CM3_MOL
        dVp = dVp_at * A3_ATOM_TO_CM3_MOL
        Ptp_sim = brentq(lambda P: simon_T(P, *sp) - simon_T(P, *pp), 140.0, 230.0)
        Ttp_sim = simon_T(Ptp_sim, *sp)
        ms_sim = simon_dTdP(Ptp_sim, *sp)
        mp_sim = simon_dTdP(Ptp_sim, *pp)

        q_s = np.polyfit(Ps, dVs_at, 2)
        print(f"\n  [{xc}] Published Simon TP = ({Ptp_sim:.2f} GPa, {Ttp_sim:.1f} K); "
              f"dT/dP_S = {ms_sim:.3f}, dT/dP_P = {mp_sim:.3f} K/GPa")
        if xc == 'SCAN':
            resid_200 = np.polyval(q_s, 200.0) - dVs_at[4]
            dS_tab200 = sa[4, 4] - pa[2, 4]
            dV_tab200 = (sa[4, 3] - pa[2, 3]) * A3_ATOM_TO_CM3_MOL
            sl_tab200 = dS_tab200 / dV_tab200
            print(f"    Quadratic dVm_seif residual at 200 GPa: {resid_200:+.5f} A^3/atom (< 0.002 uncertainty)")
            print(f"    Table I own entropies at 200 GPa ({sa[4,4]:.1f} - {pa[2,4]:.1f} = {dS_tab200:+.1f} J/mol/K): "
                  f"dP/dT = {sl_tab200:+.2f} MPa/K")
            assert abs(resid_200 - (-0.00145)) < 0.0001
            assert abs(sl_tab200 - (-1.90)) < 0.02

        vol_specs = [
            ("Linear interp (Table I)", interp1d(Ps, dVs, kind='linear'), interp1d(Pp, dVp, kind='linear')),
            ("CubicSpline (Table I)",   CubicSpline(Ps, dVs), CubicSpline(Pp, dVp)),
            ("PCHIP (Table I)",         PchipInterpolator(Ps, dVs), PchipInterpolator(Pp, dVp)),
            ("Cubic polyfit",           lambda P, c=np.polyfit(Ps, dVs, 3): np.polyval(c, P),
                                        lambda P, c=np.polyfit(Pp, dVp, 3): np.polyval(c, P)),
            ("Quadratic polyfit",       lambda P, c=np.polyfit(Ps, dVs, 2): np.polyval(c, P),
                                        lambda P, c=np.polyfit(Pp, dVp, 2): np.polyval(c, P)),
        ]
        slopes_v = {}
        for vname, fs, fp in vol_specs:
            vs_v, vp_v = float(fs(Ptp_sim)), float(fp(Ptp_sim))
            ds_s, ds_p = vs_v * 1e3 / ms_sim, vp_v * 1e3 / mp_sim
            sl = (ds_s - ds_p) / (vs_v - vp_v)
            slopes_v[vname] = sl
            print(f"    Simon + {vname:24s}: dS_sp = {ds_s-ds_p:+.3f} J/(mol K) => dP/dT = {sl:+.2f} MPa/K")

        s_tab_lin = (float(interp1d(Ps, sa[:, 4])(Ptp_sim)) - float(interp1d(Pp, pa[:, 4])(Ptp_sim)))
        v_lin_sp = float(interp1d(Ps, dVs)(Ptp_sim) - interp1d(Pp, dVp)(Ptp_sim))
        sl_tab_lin = s_tab_lin / v_lin_sp
        sig_sl = np.hypot(0.002*A3_ATOM_TO_CM3_MOL*1e3/ms_sim, 0.002*A3_ATOM_TO_CM3_MOL*1e3/mp_sim) / abs(v_lin_sp)
        print(f"    Table I entropies lin-interp @ Ptp: dS_sp = {s_tab_lin:+.3f} => dP/dT = {sl_tab_lin:+.2f} MPa/K")
        print(f"    Volume noise floor (sigma_dV = 0.002 A^3/at alone): +/-{sig_sl:.2f} MPa/K")
        if xc == 'SCAN':
            assert abs(slopes_v["Linear interp (Table I)"] - (-2.12)) < 0.05
            assert abs(slopes_v["Cubic polyfit"] - (-3.61)) < 0.05
            assert abs(slopes_v["Quadratic polyfit"] - (-0.12)) < 0.02

    # 1.2 Reviewer Point 2A: Model-dependence of any extrapolated seifertite melting maximum
    print("\n--- 1.2 Model-Dependence of Extrapolated Metastable Seifertite Melting Maximum ---")
    for xc, sa in [('SCAN', PARK25_SEIF_SCAN), ('PBEsol', PARK25_SEIF_PBESOL)]:
        Ps, dVs_at = sa[:, 0], sa[:, 3]
        q = np.polyfit(Ps, dVs_at, 2)
        c = np.polyfit(Ps, dVs_at, 3)
        p_vertex = -q[1] / (2.0 * q[0])
        dv_vertex = float(np.polyval(q, p_vertex))
        disc = q[1]**2 - 4.0 * q[0] * q[2]
        assert disc < 0.0 and dv_vertex > 0.0, f"Expected no real root in quadratic dVm for {xc}"
        c_tail = np.polyfit(Ps[-3:], dVs_at[-3:], 1)
        p_zero_lin = -c_tail[1] / c_tail[0]
        c_roots = [r.real for r in np.roots(c) if abs(r.imag) < 1e-6 and r.real > Ps[-1]]
        pe, _ = curve_fit(lambda P, A, b: A * np.exp(-b * P), Ps, dVs_at, p0=[1.0, 0.01])
        rmse_q = np.sqrt(np.mean((dVs_at - np.polyval(q, Ps))**2))
        rmse_c = np.sqrt(np.mean((dVs_at - np.polyval(c, Ps))**2))
        rmse_e = np.sqrt(np.mean((dVs_at - pe[0]*np.exp(-pe[1]*Ps))**2))
        print(f"  [{xc}] Last datum P = {Ps[-1]:.0f} GPa (dVm = {dVs_at[-1]:.3f} A^3/at):")
        print(f"    Quadratic dVm (CC-lin-dS): NO ZERO (min {dv_vertex:+.4f} A^3/at at {p_vertex:.1f} GPa, RMSE={rmse_q:.5f})")
        print(f"    Exponential dVm:           NO ZERO (RMSE={rmse_e:.5f} A^3/at)")
        print(f"    Linear-tail dVm = 0:       {p_zero_lin:.1f} GPa | Cubic dVm = 0: {c_roots[0]:.1f} GPa (RMSE={rmse_c:.5f})")

    # 1.3 Reviewer Point 2B: Full fit-form spread across melting curves & volume interpolants
    print("\n--- 1.3 Full Fit-Form Spread for Triple-Point Slope (SCAN & PBEsol) ---")
    results_s1 = {}
    for xc, sa, pa in [('SCAN', PARK25_SEIF_SCAN, PARK25_PYR_SCAN),
                       ('PBEsol', PARK25_SEIF_PBESOL, PARK25_PYR_PBESOL)]:
        sp = PARK25_SIMON_PUB[f'seif_{xc}']
        pp = PARK25_SIMON_PUB[f'pyr_{xc}']
        Ps, Tms, dVs = sa[:, 0], sa[:, 1], sa[:, 3] * A3_ATOM_TO_CM3_MOL
        Pp, Tmp, dVp = pa[:, 0], pa[:, 1], pa[:, 3] * A3_ATOM_TO_CM3_MOL
        Pmid_s, Pmid_p = np.mean(Ps), np.mean(Pp)
        dvs_q = np.polyfit(Ps, dVs, 2)
        dvp_q = np.polyfit(Pp, dVp, 2)
        dvs_c = np.polyfit(Ps, dVs, 3)
        dvp_c = np.polyfit(Pp, dVp, 3)
        vol_fns = {
            'quad': (lambda P, c=dvs_q: np.polyval(c, P), lambda P, c=dvp_q: np.polyval(c, P)),
            'lin':  (interp1d(Ps, dVs, kind='linear', fill_value='extrapolate'),
                     interp1d(Pp, dVp, kind='linear', fill_value='extrapolate')),
            'cub':  (lambda P, c=dvs_c: np.polyval(c, P), lambda P, c=dvp_c: np.polyval(c, P)),
        }

        # Fit all models
        ps_s3, _ = curve_fit(lambda P, T0, a, c: simon_T(P, T0, Ps[0], a, c), Ps, Tms, p0=[Tms[0], sp[2], sp[3]], maxfev=30000)
        pp_s3, _ = curve_fit(lambda P, T0, a, c: simon_T(P, T0, Pp[0], a, c), Pp, Tmp, p0=[Tmp[0], pp[2], pp[3]], maxfev=30000)
        p_s_cc3, _ = curve_fit(lambda P, t, s0, s1: t + int_cc_lin(P, dvs_q, Ps[0], Pmid_s, s0, s1), Ps, Tms, p0=[Tms[0], 41.0, -0.05], maxfev=10000)
        p_p_cc3, _ = curve_fit(lambda P, t, s0, s1: t + int_cc_lin(P, dvp_q, Pp[0], Pmid_p, s0, s1), Pp, Tmp, p0=[Tmp[0], 36.0, -0.01], maxfev=10000)
        p_s_ccc, _ = curve_fit(lambda P, t, s0, s1: t + int_cc_lin(P, dvs_c, Ps[0], Pmid_s, s0, s1), Ps, Tms, p0=[Tms[0], 41.0, -0.05], maxfev=10000)
        p_p_ccc, _ = curve_fit(lambda P, t, s0, s1: t + int_cc_lin(P, dvp_c, Pp[0], Pmid_p, s0, s1), Pp, Tmp, p0=[Tmp[0], 36.0, -0.01], maxfev=10000)
        pk_s, _ = curve_fit(lambda P, a, b, c: kechin_T(P, Tms[0], a, b, c, Ps[0]), Ps, Tms, p0=[80.0, 0.3, 0.001], maxfev=30000)
        pk_p, _ = curve_fit(lambda P, a, b, c: kechin_T(P, Tmp[0], a, b, c, Pp[0]), Pp, Tmp, p0=[80.0, 0.3, 0.0005], maxfev=30000)
        Pmax_seif_k = Ps[0] - pk_s[0] + pk_s[1] / pk_s[2]
        Tmax_seif_k = kechin_T(Pmax_seif_k, Tms[0], *pk_s, Ps[0])

        model_list = [
            ("Simon (pub, 2p)", 2,
             lambda P, p=sp: simon_T(P, *p), lambda P, p=sp: simon_dTdP(P, *p),
             lambda P, p=pp: simon_T(P, *p), lambda P, p=pp: simon_dTdP(P, *p), "monotone"),
            ("Simon (free T0, 3p)", 3,
             lambda P, p=ps_s3: simon_T(P, p[0], Ps[0], p[1], p[2]), lambda P, p=ps_s3: simon_dTdP(P, p[0], Ps[0], p[1], p[2]),
             lambda P, p=pp_s3: simon_T(P, p[0], Pp[0], p[1], p[2]), lambda P, p=pp_s3: simon_dTdP(P, p[0], Pp[0], p[1], p[2]), "monotone"),
            ("CC-lin-dS (quad dV, 3p)", 3,
             lambda P, p=p_s_cc3: p[0] + int_cc_lin(P, dvs_q, Ps[0], Pmid_s, p[1], p[2]),
             lambda P, p=p_s_cc3: np.polyval(dvs_q, P)*1e3 / (p[1] + p[2]*(P - Pmid_s)),
             lambda P, p=p_p_cc3: p[0] + int_cc_lin(P, dvp_q, Pp[0], Pmid_p, p[1], p[2]),
             lambda P, p=p_p_cc3: np.polyval(dvp_q, P)*1e3 / (p[1] + p[2]*(P - Pmid_p)), "no melt max"),
            ("CC-lin-dS (cub dV, 3p)", 3,
             lambda P, p=p_s_ccc: p[0] + int_cc_lin(P, dvs_c, Ps[0], Pmid_s, p[1], p[2]),
             lambda P, p=p_s_ccc: np.polyval(dvs_c, P)*1e3 / (p[1] + p[2]*(P - Pmid_s)),
             lambda P, p=p_p_ccc: p[0] + int_cc_lin(P, dvp_c, Pp[0], Pmid_p, p[1], p[2]),
             lambda P, p=p_p_ccc: np.polyval(dvp_c, P)*1e3 / (p[1] + p[2]*(P - Pmid_p)),
             f"extrap max {min(r.real for r in np.roots(dvs_c) if abs(r.imag)<1e-6 and r.real>Ps[-1]):.1f} GPa"),
            ("Kechin (pinned T0, 3p)", 3,
             lambda P, p=pk_s: kechin_T(P, Tms[0], *p, Ps[0]), lambda P, p=pk_s: kechin_dTdP(P, Tms[0], *p, Ps[0]),
             lambda P, p=pk_p: kechin_T(P, Tmp[0], *p, Pp[0]), lambda P, p=pk_p: kechin_dTdP(P, Tmp[0], *p, Pp[0]),
             f"extrap max ({Pmax_seif_k:.1f} GPa, {Tmax_seif_k:.0f} K)"),
        ]
        for deg in [2, 3, 4]:
            cs, cp = np.polyfit(Ps, Tms, deg), np.polyfit(Pp, Tmp, deg)
            dcs, dcp = np.polyder(cs), np.polyder(cp)
            rts = [r.real for r in np.roots(dcs) if abs(r.imag) < 1e-6 and r.real > Ps[-1] and np.polyval(np.polyder(dcs), r.real) < 0]
            note = f"extrap max {min(rts):.1f} GPa" if rts else "no max > last P"
            model_list.append((f"Poly deg-{deg} ({deg+1}p)", deg + 1,
                               lambda P, c=cs: np.polyval(c, P), lambda P, dc=dcs: np.polyval(dc, P),
                               lambda P, c=cp: np.polyval(c, P), lambda P, dc=dcp: np.polyval(dc, P), note))

        print(f"\n  [{xc}] Melting-Curve Fit Comparison (sigma_T = 5 K for chi^2):")
        print(f"  {'Model':24s} | {'S_RMS/chi2 (p)':18s} | {'P_RMS/chi2':10s} | {'Ptp':6s} | {'Ttp':6s} | {'sl(quad)':8s} | {'sl(lin)':8s} | {'sl(cub)':8s} | Extrap behavior")
        print("  " + "-" * 130)
        model_slopes = {}
        for mname, npar, Ts, dTs, Tp, dTp, note in model_list:
            res_s = Tms - np.array([float(Ts(p)) for p in Ps])
            res_p = Tmp - np.array([float(Tp(p)) for p in Pp])
            rms_s = np.sqrt(np.mean(res_s**2)); c2_s = np.sum((res_s / 5.0) ** 2)
            rms_p = np.sqrt(np.mean(res_p**2)); c2_p = np.sum((res_p / 5.0) ** 2)
            dof_s = len(Ps) - npar
            pval_s = 1.0 - chi2.cdf(c2_s, df=dof_s)
            Ptp = brentq(lambda P: float(Ts(P)) - float(Tp(P)), 140.0, 230.0)
            Ttp = float(Ts(Ptp))
            ms, mp = float(dTs(Ptp)), float(dTp(Ptp))
            sls = {}
            for vk, (vs, vp) in vol_fns.items():
                dvs_v, dvp_v = float(vs(Ptp)), float(vp(Ptp))
                sls[vk] = (dvs_v * 1e3 / ms - dvp_v * 1e3 / mp) / (dvs_v - dvp_v)
            model_slopes[mname] = (Ptp, Ttp, ms, mp, c2_s, pval_s, sls)
            print(f"  {mname:24s} | {rms_s:4.2f}/{c2_s:5.2f} ({pval_s:.4f}) | {rms_p:4.2f}/{c2_p:5.2f} | "
                  f"{Ptp:6.2f} | {Ttp:6.1f} | {sls['quad']:+8.2f} | {sls['lin']:+8.2f} | {sls['cub']:+8.2f} | {note}")

        # Verify exact Eq. (2) slope-jump identity and Schreinemakers rule at CC-lin-dS (quad dV)
        Ptp_cc3, Ttp_cc3, dTdP_s_cc3, dTdP_p_cc3, c2_s_cc3, _, sls_cc3 = model_slopes["CC-lin-dS (quad dV, 3p)"]
        slope_tp_cc3 = sls_cc3['quad']
        dSm_s_cc3 = p_s_cc3[1] + p_s_cc3[2] * (Ptp_cc3 - Pmid_s)
        dSm_p_cc3 = p_p_cc3[1] + p_p_cc3[2] * (Ptp_cc3 - Pmid_p)
        dV_sp_cc3 = float(np.polyval(dvs_q, Ptp_cc3) - np.polyval(dvp_q, Ptp_cc3))
        jump_obs = dTdP_p_cc3 - dTdP_s_cc3
        jump_id = (abs(dV_sp_cc3) * 1e3 / dSm_p_cc3) * (1.0 - (slope_tp_cc3 * 1e-3) * dTdP_s_cc3)
        assert abs(jump_obs - jump_id) < 1e-10, "Clausius-Clapeyron slope-jump identity failed!"
        ok_sch, sectors, _ = check_schreinemakers(
            [(-1.0, -dTdP_s_cc3), (+1.0, +dTdP_p_cc3), (-slope_tp_cc3 * 1e-3 * 100.0, -100.0)],
            ['Seif-Liq', 'Pyr-Liq', 'Seif-Pyr']
        )
        assert ok_sch, f"Schreinemakers violated for {xc}!"
        c2_s_sim = model_slopes["Simon (pub, 2p)"][4]
        assert c2_s_cc3 < 0.35 * c2_s_sim
        print(f"  [{xc}] Exact slope-jump check: obs={jump_obs:.2f} vs id={jump_id:.2f} K/GPa (<1e-10: PASS) | "
              f"Schreinemakers: {[round(s, 1) for s in sectors]} deg (PASS)")

        # Summary of fit-form spread across well-fitting models (CC-lin-dS, Kechin, Poly deg 2-4)
        wf_names = ["CC-lin-dS (quad dV, 3p)", "Kechin (pinned T0, 3p)",
                    "Poly deg-2 (3p)", "Poly deg-3 (4p)", "Poly deg-4 (5p)"]
        q_min = min(model_slopes[n][6]['quad'] for n in wf_names)
        q_max = max(model_slopes[n][6]['quad'] for n in wf_names)
        all_v = [model_slopes[n][6][vk] for n in wf_names for vk in ('quad', 'lin', 'cub')]
        print(f"  [{xc}] Well-fitting spread (CC-lin-dS, Kechin, Poly 2-4): "
              f"[{q_min:+.2f}, {q_max:+.2f}] MPa/K (quad dV) | [{min(all_v):+.2f}, {max(all_v):+.2f}] MPa/K (all dV models)")

        results_s1[xc] = {
            'Ptp_cc3': Ptp_cc3, 'Ttp_cc3': Ttp_cc3, 'slope_cc3': slope_tp_cc3, 'dV_sp_cc3': dV_sp_cc3,
            'p_s_cc3': p_s_cc3, 'p_p_cc3': p_p_cc3, 'pk_s': pk_s, 'pk_p': pk_p,
            'Pmax_seif_k': Pmax_seif_k, 'Tmax_seif_k': Tmax_seif_k,
            'model_slopes': model_slopes,
        }

    # 1.4 Reviewer Point 2C: Estimator-specific +/-20 GPa centered FD audit at SCAN 200 GPa
    dTdP_s_fd = (7310.0 - 7125.0) / 40.0
    dTdP_p_fd = (7465.0 - 6955.0) / 40.0
    dVm_s_200 = 0.108 * A3_ATOM_TO_CM3_MOL
    dVm_p_200 = 0.254 * A3_ATOM_TO_CM3_MOL
    dSm_s_fd = dVm_s_200 * 1e3 / dTdP_s_fd
    dSm_p_fd = dVm_p_200 * 1e3 / dTdP_p_fd
    slope_fd = (dSm_s_fd - dSm_p_fd) / (dVm_s_200 - dVm_p_200)
    # Worst-case +/-5 K temperature box bound for this +/-20 GPa centered FD estimator (fixed Table I dVm)
    dSm_s_adv = dVm_s_200 * 1e3 / ((7315.0 - 7120.0) / 40.0)
    dSm_p_adv = dVm_p_200 * 1e3 / ((7460.0 - 6960.0) / 40.0)
    slope_adv_T = (dSm_s_adv - dSm_p_adv) / (dVm_s_200 - dVm_p_200)
    # Combined +/-5 K temperature + 1-sigma (0.002 A^3/at) adversarial dVm shift
    dVm_s_lo = (0.108 - 0.002) * A3_ATOM_TO_CM3_MOL
    dVm_p_hi = (0.254 + 0.002) * A3_ATOM_TO_CM3_MOL
    slope_adv_TV = (dVm_s_lo*1e3/((7315.0-7120.0)/40.0) - dVm_p_hi*1e3/((7460.0-6960.0)/40.0)) / (dVm_s_lo - dVm_p_hi)
    # One-sided 20 GPa FD comparison
    slope_bwd = (dVm_s_200*1e3/((7225.0-7125.0)/20.0) - dVm_p_200*1e3/((7225.0-6955.0)/20.0)) / (dVm_s_200 - dVm_p_200)
    slope_fwd = (dVm_s_200*1e3/((7310.0-7225.0)/20.0) - dVm_p_200*1e3/((7465.0-7225.0)/20.0)) / (dVm_s_200 - dVm_p_200)
    print("\n--- 1.4 Estimator-Specific Centered +/-20 GPa FD Audit at SCAN 200 GPa ---")
    print(f"  Centered +/-20 GPa [180, 220]: dTdP_S={dTdP_s_fd:.3f} (vs Simon 5.240, +{(5.24/dTdP_s_fd-1)*100:.1f}%), "
          f"dTdP_P={dTdP_p_fd:.3f} K/GPa => dS_sp={dSm_s_fd-dSm_p_fd:+.2f} => slope = {slope_fd:+.2f} MPa/K")
    print(f"  Worst-case +/-5 K box bound for this +/-20 GPa FD estimator (fixed Table I dV): <= {slope_adv_T:+.2f} MPa/K")
    print(f"  Combined +/-5 K + 1-sigma (0.002 A^3/at) adversarial dV bound for this FD estimator: <= {slope_adv_TV:+.2f} MPa/K")
    print(f"  One-sided 20 GPa FD sensitivity: backward [180,200]={slope_bwd:+.2f}, forward [200,220]={slope_fwd:+.2f} MPa/K")
    assert abs(slope_adv_T - (-12.56)) < 0.05 and abs(slope_adv_TV - (-8.42)) < 0.05

    # 1.5 Monte Carlo uncertainty propagation (within-model & across-model)
    print("\n--- 1.5 Monte Carlo Uncertainty & Convergence (U[-5,5] K + sigma_dV=0.002 A^3/at) ---")
    for xc, sa, pa in [('SCAN', PARK25_SEIF_SCAN, PARK25_PYR_SCAN),
                       ('PBEsol', PARK25_SEIF_PBESOL, PARK25_PYR_PBESOL)]:
        Ps, Tms = sa[:, 0], sa[:, 1]
        Pp, Tmp = pa[:, 0], pa[:, 1]
        Pmid_s, Pmid_p = np.mean(Ps), np.mean(Pp)
        P0_dft = PARK25_0K[xc]['P0_GPa']
        ps0, pp0 = results_s1[xc]['p_s_cc3'], results_s1[xc]['p_p_cc3']
        claim = PARK25_0K[xc]['claim_slope']

        # N = 10000 nested MC for CC-lin-dS (quad dV)
        rng = np.random.default_rng(20261227)
        N_tot = 10000
        arr_p = np.empty(N_tot); arr_t = np.empty(N_tot)
        arr_ds = np.empty(N_tot); arr_sl = np.empty(N_tot); arr_R = np.empty(N_tot)
        for i in range(N_tot):
            tms_r = Tms + rng.uniform(-5.0, 5.0, size=len(Tms))
            tmp_r = Tmp + rng.uniform(-5.0, 5.0, size=len(Tmp))
            dvs_r = (sa[:, 3] + rng.normal(0.0, 0.002, size=len(Ps))) * A3_ATOM_TO_CM3_MOL
            dvp_r = (pa[:, 3] + rng.normal(0.0, 0.002, size=len(Pp))) * A3_ATOM_TO_CM3_MOL
            dvs_c = np.polyfit(Ps, dvs_r, 2)
            dvp_c = np.polyfit(Pp, dvp_r, 2)
            ps_r, _ = curve_fit(lambda P, t, s0, s1: t + int_cc_lin(P, dvs_c, Ps[0], Pmid_s, s0, s1), Ps, tms_r, p0=ps0, maxfev=4000)
            pp_r, _ = curve_fit(lambda P, t, s0, s1: t + int_cc_lin(P, dvp_c, Pp[0], Pmid_p, s0, s1), Pp, tmp_r, p0=pp0, maxfev=4000)
            ptp = brentq(lambda P: (ps_r[0] + int_cc_lin(P, dvs_c, Ps[0], Pmid_s, ps_r[1], ps_r[2])) -
                                   (pp_r[0] + int_cc_lin(P, dvp_c, Pp[0], Pmid_p, pp_r[1], pp_r[2])), 140.0, 230.0)
            ttp = float(ps_r[0] + int_cc_lin(ptp, dvs_c, Ps[0], Pmid_s, ps_r[1], ps_r[2]))
            ds_s = ps_r[1] + ps_r[2] * (ptp - Pmid_s)
            ds_p = pp_r[1] + pp_r[2] * (ptp - Pmid_p)
            dv_sp = float(np.polyval(dvs_c, ptp) - np.polyval(dvp_c, ptp))
            sl = (ds_s - ds_p) / dv_sp
            mbar = (ptp - P0_dft) * 1e3 / ttp
            arr_p[i] = ptp; arr_t[i] = ttp; arr_ds[i] = ds_s - ds_p; arr_sl[i] = sl; arr_R[i] = sl / mbar

        for k in [1000, 10000]:
            print(f"  {xc:6s} CC-lin-dS (quad dV) N={k:5d}: TP=({np.mean(arr_p[:k]):.2f}+/-{np.std(arr_p[:k]):.2f} GPa, "
                  f"{np.mean(arr_t[:k]):.1f}+/-{np.std(arr_t[:k]):.1f} K) | dS_sp={np.mean(arr_ds[:k]):+.2f}+/-{np.std(arr_ds[:k]):.2f} | "
                  f"dP/dT={np.mean(arr_sl[:k]):+.2f}+/-{np.std(arr_sl[:k]):.2f} (95% [{np.percentile(arr_sl[:k],2.5):+.2f}, {np.percentile(arr_sl[:k],97.5):+.2f}]) | "
                  f"R={np.mean(arr_R[:k]):.2f}+/-{np.std(arr_R[:k]):.2f} | P(<{claim:+.1f})={100*np.mean(arr_sl[:k]<claim):.1f}%")
        assert abs(np.mean(arr_sl[:3000]) - np.mean(arr_sl)) < 0.10

        # N = 2000 MC for Poly deg 2, 3, 4 (with both quad dV and linear dV) to quantify bias-variance across fit forms
        for deg in [2, 3, 4]:
            rng_p = np.random.default_rng(20261228 + deg)
            sl_q, sl_l = np.empty(2000), np.empty(2000)
            for i in range(2000):
                ts = Tms + rng_p.uniform(-5.0, 5.0, size=6)
                tp = Tmp + rng_p.uniform(-5.0, 5.0, size=6)
                dvs_r = (sa[:, 3] + rng_p.normal(0.0, 0.002, size=6)) * A3_ATOM_TO_CM3_MOL
                dvp_r = (pa[:, 3] + rng_p.normal(0.0, 0.002, size=6)) * A3_ATOM_TO_CM3_MOL
                cs, cp = np.polyfit(Ps, ts, deg), np.polyfit(Pp, tp, deg)
                ptp = brentq(lambda P: np.polyval(cs, P) - np.polyval(cp, P), 140.0, 230.0)
                ms, mp = np.polyval(np.polyder(cs), ptp), np.polyval(np.polyder(cp), ptp)
                vq_s, vq_p = np.polyval(np.polyfit(Ps, dvs_r, 2), ptp), np.polyval(np.polyfit(Pp, dvp_r, 2), ptp)
                vl_s, vl_p = np.interp(ptp, Ps, dvs_r), np.interp(ptp, Pp, dvp_r)
                sl_q[i] = (vq_s*1e3/ms - vq_p*1e3/mp) / (vq_s - vq_p)
                sl_l[i] = (vl_s*1e3/ms - vl_p*1e3/mp) / (vl_s - vl_p)
            print(f"  {xc:6s} Poly deg-{deg} (N=2000): quad dV = {np.mean(sl_q):+.2f}+/-{np.std(sl_q):.2f} "
                  f"(95% [{np.percentile(sl_q,2.5):+.2f}, {np.percentile(sl_q,97.5):+.2f}]) | "
                  f"lin dV = {np.mean(sl_l):+.2f}+/-{np.std(sl_l):.2f} | P_quad(<{claim:+.1f})={100*np.mean(sl_q<claim):.1f}%")

        results_s1[xc].update({
            'mc_Ptp': float(np.mean(arr_p)), 'mc_Ptp_sd': float(np.std(arr_p)),
            'mc_Ttp': float(np.mean(arr_t)), 'mc_Ttp_sd': float(np.std(arr_t)),
            'mc_dS': float(np.mean(arr_ds)), 'mc_dS_sd': float(np.std(arr_ds)),
            'mc_slope': float(np.mean(arr_sl)), 'mc_slope_sd': float(np.std(arr_sl)),
            'mc_R': float(np.mean(arr_R)), 'mc_R_sd': float(np.std(arr_R)),
        })

    # 1.6 Knittle-Jeanloz reproduction, MLP-DFT offset bound & Curved Gibbs EOS across slope spread
    print("\n--- 1.6 Knittle-Jeanloz Reproduction, Offset Bound & Curved Gibbs EOS Across Slope Spread ---")
    for xc in ['SCAN', 'PBEsol']:
        P0 = PARK25_0K[xc]['P0_GPa']
        dV0_A3 = abs(PARK25_0K[xc]['dV_A3fu'])
        Th = PARK25_0K[xc]['Theta_D']
        rmse_216 = PARK25_0K[xc]['rmse_216']
        Ptp_pub, Ttp_pub = (200.0, 7220.0) if xc == 'SCAN' else (165.0, 6370.0)
        m_kj = (Ptp_pub - P0) * 1e3 / (Ttp_pub * debye_D3(Th / Ttp_pub))
        R_kj = 1.0 / debye_D3(Th / Ttp_pub)
        dP_per_meV_atom = 3.0 * 1e-3 * GPA_A3_PER_EV / dV0_A3
        Ptp_mc = results_s1[xc]['mc_Ptp']
        Ttp_mc = results_s1[xc]['mc_Ttp']
        sl_mc = results_s1[xc]['mc_slope']

        ps_eos = PARK26_EOS[f'seif_{xc}']
        pp_eos = PARK26_EOS[f'pyr_{xc}']
        dG_work, _ = quad(lambda p: V_park26(p, Ttp_mc, pp_eos) - V_park26(p, Ttp_mc, ps_eos), P0, Ptp_mc)

        def d_dVdT(p, T, dT=0.1):
            return ((V_park26(p, T+dT, pp_eos) - V_park26(p, T-dT, pp_eos)) -
                    (V_park26(p, T+dT, ps_eos) - V_park26(p, T-dT, ps_eos))) / (2.0 * dT)

        mw_01 = -quad(lambda p: d_dVdT(p, Ttp_mc, dT=0.1), P0, Ptp_mc)[0] * 1e3
        mw_001 = -quad(lambda p: d_dVdT(p, Ttp_mc, dT=0.01), P0, Ptp_mc)[0] * 1e3
        assert abs(mw_01 - mw_001) < 1e-5, "Maxwell numerical derivative failed convergence!"

        dV_tp_eos = V_park26(Ptp_mc, Ttp_mc, pp_eos) - V_park26(Ptp_mc, Ttp_mc, ps_eos)
        dS_qha = 0.80
        Th_P = Th * np.exp(-dS_qha / (9.0 * R))
        I_har, _ = quad(lambda t: S_debye_fu(t, Th_P) - S_debye_fu(t, Th), 1.0, Ttp_mc)
        dS_har_end = S_debye_fu(Ttp_mc, Th_P) - S_debye_fu(Ttp_mc, Th)
        I_anh_needed = dG_work * 1e3 - I_har

        print(f"\n  [{xc}] Knittle-Jeanloz harmonic: m_inf = {m_kj:.2f} MPa/K (Park25: {PARK25_0K[xc]['claim_slope']:+.1f}), R_har = {R_kj:.3f}")
        print(f"       MLP-DFT offset sensitivity: {dP_per_meV_atom:.3f} GPa/(meV/atom) | "
              f"dG_work={dG_work:.3f} kJ/mol, I_har={I_har/1e3:.3f}, I_anh={I_anh_needed/1e3:.3f} kJ/mol, Maxwell dS={mw_01:+.3f} J/(mol K)")

        # Evaluate across fit-form slope spread
        spread_list = ([(sl_mc, "CC-lin-dS MC"), (-14.63, "Kechin (quad)"), (-17.47, "Poly-2 (quad)"), (-22.32, "Poly-4 (quad)")]
                       if xc == 'SCAN' else
                       [(-8.75, "Poly-2 (quad)"), (-12.90, "Kechin (quad)"), (sl_mc, "CC-lin-dS MC"), (-17.43, "Kechin (lin)")])
        mbar = (Ptp_mc - P0) * 1e3 / Ttp_mc
        for sl_test, sl_lbl in spread_list:
            dP0_req = (Ptp_mc - (sl_test / R_kj) * Ttp_mc * 1e-3) - P0
            dE_req = dP0_req / dP_per_meV_atom
            A_anh = (sl_test * dV_tp_eos - mw_01) - dS_har_end
            n_eff = A_anh * Ttp_mc / I_anh_needed - 1.0
            Peqs = {}
            for T in [1500.0, 2000.0]:
                I_T = quad(lambda t: S_debye_fu(t, Th_P) - S_debye_fu(t, Th), 1.0, T)[0]
                I_T += A_anh * Ttp_mc * (T / Ttp_mc) ** (n_eff + 1.0) / (n_eff + 1.0)
                Peqs[T] = brentq(lambda P: quad(lambda p: V_park26(p, T, pp_eos) - V_park26(p, T, ps_eos), P0, P)[0] - I_T/1e3, 140.0, P0+2.0)
            print(f"       [{sl_lbl:14s}] slope={sl_test:+6.2f} MPa/K | R={sl_test/mbar:.2f} | "
                  f"dE_req={dE_req:+.1f} meV/at ({dE_req/rmse_216:.1f}x RMSE) | A_anh={A_anh:.2f}, n_eff={n_eff:.2f} | "
                  f"P_eq(1500/2000 K)={Peqs[1500.0]:.2f}/{Peqs[2000.0]:.2f} GPa")

        # Baseline CC-lin-dS full profile + Clausius-Clapeyron closure check at 3000 K
        A_anh_b = (sl_mc * dV_tp_eos - mw_01) - dS_har_end
        n_eff_b = A_anh_b * Ttp_mc / I_anh_needed - 1.0
        print(f"       Baseline CC-lin-dS profile (A_anh={A_anh_b:.2f} J/mol/K, n_eff={n_eff_b:.2f}):")
        for T in [1500.0, 2000.0, 3000.0, 4000.0, 5000.0, 6000.0, Ttp_mc]:
            I_T = quad(lambda t: S_debye_fu(t, Th_P) - S_debye_fu(t, Th), 1.0, T)[0]
            I_T += A_anh_b * Ttp_mc * (T / Ttp_mc) ** (n_eff_b + 1.0) / (n_eff_b + 1.0)
            Peq = brentq(lambda P: quad(lambda p: V_park26(p, T, pp_eos) - V_park26(p, T, ps_eos), P0, P)[0] - I_T/1e3, 140.0, P0+2.0)
            m_sh = -quad(lambda p: d_dVdT(p, T), P0, Peq)[0] * 1e3
            dS_T = (S_debye_fu(T, Th_P) - S_debye_fu(T, Th)) + A_anh_b * (T / Ttp_mc) ** n_eff_b + m_sh
            dV_T = V_park26(Peq, T, pp_eos) - V_park26(Peq, T, ps_eos)
            if abs(T - 3000.0) < 1.0:
                dT_chk = 5.0
                I_Tp = quad(lambda t: S_debye_fu(t, Th_P) - S_debye_fu(t, Th), 1.0, T+dT_chk)[0] + A_anh_b*Ttp_mc*((T+dT_chk)/Ttp_mc)**(n_eff_b+1)/(n_eff_b+1)
                I_Tm = quad(lambda t: S_debye_fu(t, Th_P) - S_debye_fu(t, Th), 1.0, T-dT_chk)[0] + A_anh_b*Ttp_mc*((T-dT_chk)/Ttp_mc)**(n_eff_b+1)/(n_eff_b+1)
                Pp_chk = brentq(lambda P: quad(lambda p: V_park26(p, T+dT_chk, pp_eos) - V_park26(p, T+dT_chk, ps_eos), P0, P)[0] - I_Tp/1e3, 140.0, P0+2.0)
                Pm_chk = brentq(lambda P: quad(lambda p: V_park26(p, T-dT_chk, pp_eos) - V_park26(p, T-dT_chk, ps_eos), P0, P)[0] - I_Tm/1e3, 140.0, P0+2.0)
                num_slope = (Pp_chk - Pm_chk) * 1e3 / (2.0 * dT_chk)
                assert abs(num_slope - dS_T / dV_T) < 0.02, f"Clausius-Clapeyron closure mismatch: {num_slope} vs {dS_T/dV_T}"
            print(f"         T={T:6.1f} K: P_eq={Peq:6.2f} GPa | dP/dT={dS_T/dV_T:+6.2f} MPa/K | dS={dS_T:+.2f} J/(mol K)")

        # Table-I dV-pinned sensitivity
        dV_tab = results_s1[xc]['dV_sp_cc3']
        delta_dV_pin = dV_tab - dV_tp_eos
        def dV_pin(p, T):
            ramp = max(0.0, (T - 5000.0) / (Ttp_mc - 5000.0))
            return (V_park26(p, T, pp_eos) - V_park26(p, T, ps_eos)) + delta_dV_pin * ramp
        dG_w_pin, _ = quad(lambda p: dV_pin(p, Ttp_mc), P0, Ptp_mc)
        mw_pin = -quad(lambda p: (dV_pin(p, Ttp_mc + 0.1) - dV_pin(p, Ttp_mc - 0.1)) / 0.2, P0, Ptp_mc)[0] * 1e3
        I_anh_pin = dG_w_pin * 1e3 - I_har
        A_anh_pin = (sl_mc * dV_tab - mw_pin) - dS_har_end
        n_eff_pin = A_anh_pin * Ttp_mc / I_anh_pin - 1.0
        I_15_pin = quad(lambda t: S_debye_fu(t, Th_P) - S_debye_fu(t, Th), 1.0, 1500.0)[0] + A_anh_pin * Ttp_mc * (1500.0 / Ttp_mc) ** (n_eff_pin + 1.0) / (n_eff_pin + 1.0)
        I_20_pin = quad(lambda t: S_debye_fu(t, Th_P) - S_debye_fu(t, Th), 1.0, 2000.0)[0] + A_anh_pin * Ttp_mc * (2000.0 / Ttp_mc) ** (n_eff_pin + 1.0) / (n_eff_pin + 1.0)
        P15_pin = brentq(lambda P: quad(lambda p: dV_pin(p, 1500.0), P0, P)[0] - I_15_pin / 1e3, 140.0, P0 + 2.0)
        P20_pin = brentq(lambda P: quad(lambda p: dV_pin(p, 2000.0), P0, P)[0] - I_20_pin / 1e3, 140.0, P0 + 2.0)
        print(f"       Table-I dV-pinned sensitivity: A_anh={A_anh_pin:.2f}, n_eff={n_eff_pin:.2f}, "
              f"P_eq(1500/2000 K)={P15_pin:.2f}/{P20_pin:.2f} GPa")
        assert abs(m_kj - PARK25_0K[xc]['claim_slope']) < 0.1
        assert n_eff_pin > 1.5

    return results_s1

# =============================================================================
# 4. SECTION 2: CONDITIONAL POST-PYRITE TOPOLOGY & MELTING BOUNDS UP TO 5 TPa
# =============================================================================
def run_section_2():
    print("\n" + "=" * 84)
    print("SECTION 2: CONDITIONAL POST-PYRITE TOPOLOGY (R-3, COTUNNITE, Fe2P) & 5 TPa BOUNDS")
    print("=" * 84)

    p_pr = np.polyfit(HW25_PYR_R3[:, 0], HW25_PYR_R3[:, 1], 3)
    p_rf = np.polyfit(HW25_R3_FE2P[:, 0], HW25_R3_FE2P[:, 1], 2)
    t_rc = np.polyfit(HW25_R3_COT[:, 1], HW25_R3_COT[:, 0], 3)
    p_cf = np.polyfit(HW25_COT_FE2P[:, 0], HW25_COT_FE2P[:, 1], 2)

    for name, arr, coef in [('Pyr-R3 P(T)', HW25_PYR_R3, p_pr),
                            ('R3-Fe2P P(T)', HW25_R3_FE2P, p_rf),
                            ('Cot-Fe2P P(T)', HW25_COT_FE2P, p_cf)]:
        rms = np.sqrt(np.mean((arr[:, 1] - np.polyval(coef, arr[:, 0]))**2))
        print(f"  HW25 Fig. S5(c) {name:14s} fit RMS = {rms:.2f} GPa ({len(arr)} pts)")
        assert rms < 1.0
    rms_rc_T = np.sqrt(np.mean((HW25_R3_COT[:, 0] - np.polyval(t_rc, HW25_R3_COT[:, 1]))**2))
    print(f"  HW25 Fig. S5(c) {'R3-Cot T(P)':14s} fit RMS = {rms_rc_T:.2f} K   ({len(HW25_R3_COT)} pts)")
    assert rms_rc_T < 10.0

    # Subsolidus triple points (LDA QHA)
    T_tp1 = brentq(lambda T: np.polyval(t_rc, np.polyval(p_cf, T)) - T, 4800.0, 5600.0)
    P_tp1 = np.polyval(p_cf, T_tp1)
    P_tp1_rf = np.polyval(p_rf, T_tp1)
    assert abs(P_tp1 - P_tp1_rf) < 2.0

    T_tp2 = brentq(lambda T: np.polyval(t_rc, np.polyval(p_pr, T)) - T, 9400.0, 10200.0)
    P_tp2 = np.polyval(p_pr, T_tp2)
    t_rc_d4 = np.polyfit(HW25_R3_COT[:, 1], HW25_R3_COT[:, 0], 4)
    T_tp2_d4 = brentq(lambda T: np.polyval(t_rc_d4, np.polyval(p_pr, T)) - T, 9400.0, 10200.0)
    P_tp2_d4 = np.polyval(p_pr, T_tp2_d4)
    assert abs(T_tp2 - T_tp2_d4) < 30.0

    # Exact Clausius-Clapeyron & Schreinemakers audit at TP1 and TP2
    m_rf = np.polyval(np.polyder(p_rf), T_tp1) * 1e3
    m_rc1 = 1e3 / np.polyval(np.polyder(t_rc), P_tp1)
    m_cf = np.polyval(np.polyder(p_cf), T_tp1) * 1e3
    dV_frac = (m_rf - m_cf) / (m_rc1 - m_cf)
    dS_ratio = (m_rc1 / m_rf) * dV_frac
    ok_tp1, sec_tp1, _ = check_schreinemakers(
        [(-m_rf * 1e-3 * 1000.0, -1000.0), (m_rc1 * 1e-3 * 1000.0, +1000.0), (m_cf * 1e-3 * 1000.0, +1000.0)],
        ['R3-Fe2P', 'R3-Cot', 'Cot-Fe2P']
    )
    assert ok_tp1 and 0.0 < dV_frac < 1.0 and dS_ratio > 1.0

    m_pr2 = np.polyval(np.polyder(p_pr), T_tp2) * 1e3
    m_rc2 = 1e3 / np.polyval(np.polyder(t_rc), P_tp2)
    m_pc2_mid = 0.5 * (m_pr2 + m_rc2)
    ok_tp2, sec_tp2, _ = check_schreinemakers(
        [(-m_pr2 * 1e-3 * 1000.0, -1000.0), (-m_rc2 * 1e-3 * 1000.0, -1000.0), (m_pc2_mid * 1e-3 * 1000.0, +1000.0)],
        ['Pyr-R3', 'R3-Cot', 'Pyr-Cot(ext)']
    )
    assert ok_tp2 and m_rc2 < m_pr2 < 0.0

    print(f"\n  Subsolidus TP1 (R-3 / Cotunnite / Fe2P, LDA QHA): P = {P_tp1:.1f} GPa (R3-Fe2P: {P_tp1_rf:.1f}), T = {T_tp1:.0f} K")
    print(f"    Slopes at TP1: m(R3-Fe2P)={m_rf:+.2f}, m(R3-Cot)={m_rc1:+.2f}, m(Cot-Fe2P)={m_cf:+.2f} MPa/K")
    print(f"    Clausius-Clapeyron ratios: (V_Cot-V_R3)/(V_Fe2P-V_R3) = {dV_frac:.3f}, (S_Cot-S_R3)/(S_Fe2P-S_R3) = {dS_ratio:.3f}")
    print(f"    Schreinemakers sectors at TP1: {[round(s, 1) for s in sec_tp1]} deg (PASS)")
    print(f"  Subsolidus TP2 (Pyrite / R-3 / Cotunnite, LDA QHA): P = {P_tp2:.1f} GPa, T = {T_tp2:.0f} K (deg-4: {P_tp2_d4:.1f} GPa, {T_tp2_d4:.0f} K)")
    print(f"    Slopes at TP2: m(Pyr-R3)={m_pr2:+.1f}, m(R3-Cot)={m_rc2:+.1f} MPa/K => Schreinemakers: {[round(s, 1) for s in sec_tp2]} deg (PASS)")

    # Reviewer Point 3: Conditional melting intersections + explicit calibration-range & extrapolation audit
    Tm_maz_vec = interp1d(MAZ15_MELT_VEC[:, 0], MAZ15_MELT_VEC[:, 1], kind='linear', fill_value='extrapolate')
    melts = [
        ("Mazevet15 (2p vec)",   "144-3460 GPa (Pyr/Cot/Fe2P)",  3460.0, lambda P: float(Tm_maz_vec(P))),
        ("Mazevet19 (Simon)",    "144-3460 GPa (fit to Maz15)",  3460.0, lambda P: 3300.0 * ((P - 20.0)/29.0 + 1.0)**(1.0/3.24)),
        ("Millot15 (shock)",     "~100-500 GPa (shock stish)",    500.0, lambda P: 1968.5 + 307.8 * P**0.485),
        ("Geng&Mohn24 (PBE 2p)", "50-546 GPa (St/Seif/Pyr)",      546.0, lambda P: 6.018 * (1.0 + (P + 202.338)/4.736e-4)**0.5126),
        ("Park25 PBEsol (pyr)",  "140-240 GPa (Pyr only!)",       240.0, lambda P: simon_T(P, *PARK25_SIMON_PUB['pyr_PBEsol'])),
        ("Park25 SCAN (pyr)",    "160-260 GPa (Pyr only!)",       260.0, lambda P: simon_T(P, *PARK25_SIMON_PUB['pyr_SCAN'])),
        ("Gonzalez16 (PBE Z)",   "100-6000 GPa (Pyr/Cot/Fe2P Z)",6000.0, lambda P: 6551.246 * (1.0 + (P - 317.068)/116.7226)**0.2966),
    ]

    print(f"\n  CONDITIONAL Post-Pyrite Melting Intersections (LDA QHA TP2 = {T_tp2:.0f} K; NONE computed for R-3):")
    for mname, mrange, pmax_cal, mf in melts:
        t_pr = brentq(lambda T: mf(np.polyval(p_pr, T)) - T, 3000.0, T_tp2)
        p_pr_i = np.polyval(p_pr, t_pr)
        p_rc_i = brentq(lambda P: mf(P) - np.polyval(t_rc, P), P_tp2, P_tp1)
        t_rc_i = np.polyval(t_rc, p_rc_i)
        t_cf = brentq(lambda T: mf(np.polyval(p_cf, T)) - T, T_tp1, 15000.0)
        p_cf_i = np.polyval(p_cf, t_cf)
        assert t_pr < T_tp2 and t_rc_i < T_tp2
        ext_cf = p_cf_i / pmax_cal
        print(f"    {mname:21s} [{mrange:27s}]: Pyr-R3-L=({p_pr_i:4.0f},{t_pr:5.0f}) | "
              f"R3-Cot-L=({p_rc_i:4.0f},{t_rc_i:5.0f}) | Cot-Fe2P-L=({p_cf_i:4.0f},{t_cf:5.0f}) [ext={ext_cf:.2f}x] | "
              f"dP_R3={p_rc_i-p_pr_i:+4.0f} | margin={T_tp2-t_pr:+5.0f} K")

    print("\n  CONDITIONAL XC-Shift Sweep (dP_XC in [-23, +60] GPa):")
    for dP_xc, lbl, mf in [
        (-23.0, "PBE (-23 GPa, Liu21) + GM24",    melts[3][3]),
        (  0.0, "LDA (0 GPa, HW25) + Maz19",      melts[1][3]),
        (+30.0, "SCAN-lo (+30 GPa) + ParkSCAN",   melts[5][3]),
        (+60.0, "SCAN-hi (+60 GPa) + ParkSCAN",   melts[5][3]),
    ]:
        t_pr = brentq(lambda T: mf(np.polyval(p_pr, T) + dP_xc) - T, 3000.0, 10200.0)
        p_pr_i = np.polyval(p_pr, t_pr) + dP_xc
        p_rc_i = brentq(lambda P: mf(P) - np.polyval(t_rc, P - dP_xc), P_tp2 + dP_xc, P_tp1 + dP_xc)
        t_rc_i = np.polyval(t_rc, p_rc_i - dP_xc)
        t_cf = brentq(lambda T: mf(np.polyval(p_cf, T) + dP_xc) - T, T_tp1, 15000.0)
        p_cf_i = np.polyval(p_cf, t_cf) + dP_xc
        assert t_pr < T_tp2
        print(f"    {lbl:30s}: Pyr-R3-L=({p_pr_i:4.0f},{t_pr:5.0f}) | R3-Cot-L=({p_rc_i:4.0f},{t_rc_i:5.0f}) | "
              f"Cot-Fe2P-L=({p_cf_i:4.0f},{t_cf:5.0f}) | dP_R3={p_rc_i-p_pr_i:+4.0f} | margin={T_tp2-t_pr:+5.0f} K")

    # Missing R-3 melting-curve slope-kink sensitivity via Eq. (2)
    print("\n  Missing R-3 Melting-Curve Slope-Kink Sensitivity (Eq. 2, |dV(Pyr->R3)| = 1-2% of 7.7 cm^3/mol):")
    for dV_pct in [1.0, 2.0]:
        dV_pr = 7.7 * (dV_pct / 100.0)
        d_slope = (dV_pr * 1e3 / 35.0) * (1.0 - (-0.033) * 4.5)
        for lbl, mf, dP_xc in [
            ("Maz19 (LDA)", melts[1][3], 0.0),
            ("Park25 SCAN (LDA sub)", melts[5][3], 0.0),
            ("Park25 SCAN (+30 GPa)", melts[5][3], 30.0),
        ]:
            t_pr = brentq(lambda T: mf(np.polyval(p_pr, T) + dP_xc) - T, 3000.0, 10200.0)
            p_pr_i = np.polyval(p_pr, t_pr) + dP_xc
            p_rc_0 = brentq(lambda P: mf(P) - np.polyval(t_rc, P - dP_xc), P_tp2 + dP_xc, P_tp1 + dP_xc)
            p_rc_k = brentq(lambda P: (mf(P) + d_slope * max(0.0, P - p_pr_i)) - np.polyval(t_rc, P - dP_xc), P_tp2 + dP_xc, P_tp1 + dP_xc)
            print(f"    |dV|={dV_pct:.0f}% (kink +{d_slope:.2f} K/GPa) | {lbl:22s}: dP_R3 = {p_rc_0-p_pr_i:5.1f} -> {p_rc_k-p_pr_i:5.1f} GPa (shift {p_rc_k-p_rc_0:+.1f} GPa)")

    # Free-energy sensitivity of TP1 (cotunnite enclave apex)
    dV_13 = -0.17
    dV_12 = dV_frac * dV_13
    d_dG12_dT = dV_12 * (m_rf - m_rc1)
    dT_per_meVat = MEV_ATOM_TO_JMOL / abs(d_dG12_dT)
    print(f"\n  Cotunnite Enclave Sensitivity (for |dV(R3->Fe2P)| = 0.17 cm^3/mol):")
    print(f"    dT_TP1 / d(G_Cot) = {dT_per_meVat:.1f} K/(meV/atom)")
    print(f"    Destabilizing Cot by +{(10500.0 - T_tp1)/dT_per_meVat:.1f} meV/atom eliminates Cot below melting;")
    print(f"    Lowering TP1 to Tsuchiya (2011) 700 K requires {(700.0 - T_tp1)/dT_per_meVat:.1f} meV/atom.")

    # Exact Clausius-Clapeyron slope-jump audit of Gonzalez-Cataldo (2016) & Mazevet (2015)
    dV_gc330 = (31.0 * 36.0 / 1e3) / (1.0 - (-12.0e-3) * 2.0)
    dS_rln2 = R * np.log(2.0)
    s_before = (7500.0 - 7051.8) / (605.2 - 463.8)
    s_after = (8800.1 - 7500.0) / (799.3 - 605.2)
    dV_maz605 = ((s_after - s_before) * 36.0 / 1e3) / (1.0 - (-25.0e-3) * s_before)
    print(f"\n  Clausius-Clapeyron Slope-Jump Audit:")
    print(f"    Gonzalez-Cataldo (2016) 330 GPa jump (~31 K/GPa): requires |dV| = {dV_gc330:.3f} cm^3/mol "
          f"({dV_gc330/A3_FU_TO_CM3_MOL:.2f} A^3/fu, {dV_gc330/0.266:.1f}x actual Seif->Pyr)")
    print(f"    Gonzalez-Cataldo (2016) 480 GPa entropy assumption: R ln 2 = {dS_rln2:.2f} (3R ln 2 = {3*dS_rln2:.2f}) vs ~36.4 J/(mol K) "
          f"({36.4/dS_rln2:.2f}x / {36.4/(3*dS_rln2):.2f}x underestimate)")
    print(f"    Mazevet (2015) 605 GPa kink ({s_before:.2f} -> {s_after:.2f} K/GPa): implies |dV| = {dV_maz605:.3f} cm^3/mol "
          f"({dV_maz605/A3_FU_TO_CM3_MOL:.3f} A^3/fu ~ 1.6% volume drop)")
    assert dV_gc330 > 4.0 * 0.266

    # High-pressure Fe2P melting envelope up to 5 TPa (5000 GPa)
    maz_hi = MAZ15_MELT_VEC[MAZ15_MELT_VEC[:, 0] >= 790.0]
    p_maz_hi, _ = curve_fit(lambda P, a, c: maz_hi[0, 1] * ((P - maz_hi[0, 0])/a + 1.0)**(1.0/c),
                            maz_hi[:, 0], maz_hi[:, 1], p0=[500.0, 3.5])
    Tm_maz_hi = lambda P: maz_hi[0, 1] * ((P - maz_hi[0, 0])/p_maz_hi[0] + 1.0)**(1.0/p_maz_hi[1])
    dTdP_maz_3500 = (Tm_maz_hi(3505.0) - Tm_maz_hi(3495.0)) / 10.0
    dTdP_gm_3500 = (melts[3][3](3505.0) - melts[3][3](3495.0)) / 10.0
    print(f"\n  Fe2P-type SiO2 Melting Envelope (1 - 5 TPa; Maz15 post-pyrite Simon a={p_maz_hi[0]:.1f} GPa, c={p_maz_hi[1]:.3f}):")
    print(f"    Slope at 3.5 TPa: Maz15 = {dTdP_maz_3500:.2f} K/GPa vs GM24 single-power-law = {dTdP_gm_3500:.2f} K/GPa ({dTdP_gm_3500/dTdP_maz_3500:.2f}x)")
    for P in [1000.0, 2000.0, 3460.0, 4000.0, 5000.0]:
        t_m15 = Tm_maz_hi(P)
        t_m19 = melts[1][3](P)
        t_scan_lo, t_scan_hi = 1.06 * t_m15, 1.10 * t_m15
        t_gc16 = melts[6][3](P)
        t_gm24 = melts[3][3](P)
        print(f"    P={P:4.0f} GPa: Maz15_hi={t_m15:5.0f} K | Maz19={t_m19:5.0f} K | "
              f"SCAN-scaled(+6..10%)=[{t_scan_lo:5.0f},{t_scan_hi:5.0f}] K | GC16_Z(UB)={t_gc16:5.0f} K | GM24_extrap={t_gm24:5.0f} K")
    assert 16000.0 < Tm_maz_hi(5000.0) < 16300.0
    assert 19500.0 < melts[6][3](5000.0) < 20000.0

# =============================================================================
# 5. SECTION 3: EQUILIBRIUM VS. KINETICALLY RETAINED STATES (STATIC/SHOCK/RAMP)
# =============================================================================
def run_section_3(results_s1):
    print("\n" + "=" * 84)
    print("SECTION 3: METASTABLE MELTING CEILINGS & KINETIC-RETENTION DISCRIMINATORS")
    print("=" * 84)

    V_st_mgd_336 = V_stish_mgd(336.0, 4757.0)
    V_pyr_336 = V_park26(336.0, 4757.0, PARK26_EOS['pyr_SCAN'])
    dV_xrd_336 = SCHOEL_336['V_cm3'] - V_pyr_336
    print(f"  Schoelmerich (2020) at (336 GPa, 4757 K): V_st(XRD) = {SCHOEL_336['V_cm3']:.3f} +/- {SCHOEL_336['V_err']:.3f} cm^3/mol "
          f"(MGD EOS: {V_st_mgd_336:.3f}), V_pyr(SCAN) = {V_pyr_336:.3f} cm^3/mol")
    print(f"    -> Direct volume excess V_st(XRD) - V_pyr = {dV_xrd_336:+.3f} +/- {SCHOEL_336['V_err']:.3f} cm^3/mol ({100*dV_xrd_336/V_pyr_336:+.1f}%)")
    assert abs(V_st_mgd_336 - SCHOEL_336['V_cm3']) < 1.2 * SCHOEL_336['V_err']
    assert dV_xrd_336 > 0.30

    # Rigorous isothermal Gibbs-excess ceilings at T = Tm_pyr(P) (independent of any seifertite melting-maximum extrapolation)
    dSm_cons = 40.0
    print("\n  Isothermal Metastable Melting Ceilings vs Equilibrium Pyrite (SCAN) and Millot (2015) Shock Melting:")
    for P in [200.0, 250.0, 300.0, 336.0, 400.0, 500.0]:
        Tm_pyr = simon_T(P, *PARK25_SIMON_PUB['pyr_SCAN'])
        P_cs = 135.0 + 0.0133 * (Tm_pyr - 4000.0)
        dG_seif_pyr, _ = quad(lambda p: V_park26(p, Tm_pyr, PARK26_EOS['seif_SCAN']) -
                                        V_park26(p, Tm_pyr, PARK26_EOS['pyr_SCAN']),
                              results_s1['SCAN']['mc_Ptp'], P)
        dG_st_seif = quad(lambda p: V_stish_mgd(p, Tm_pyr) - V_park26(p, Tm_pyr, PARK26_EOS['seif_SCAN']),
                          P_cs, P)[0] if P > P_cs else 0.0
        dT_seif = -(dG_seif_pyr * 1e3) / dSm_cons
        dT_st = -((dG_seif_pyr + dG_st_seif) * 1e3) / dSm_cons
        Tm_seif_kech = kechin_T(P, PARK25_SEIF_SCAN[0, 1], *results_s1['SCAN']['pk_s'], PARK25_SEIF_SCAN[0, 0])
        Tm_millot = 1968.5 + 307.8 * P**0.485
        print(f"    P={P:3.0f} GPa (P_cs={P_cs:5.1f}): Tm_pyr(SCAN)={Tm_pyr:4.0f} K | Kechin_extrap={Tm_seif_kech:4.0f} K | "
              f"dTm_seif(EOS)={dT_seif:+5.0f} K (UB={Tm_pyr+dT_seif:4.0f} K) | dTm_st(EOS)={dT_st:+5.0f} K (UB={Tm_pyr+dT_st:4.0f} K) | Millot15={Tm_millot:4.0f} K")
        if P == 500.0:
            dG_6k, _ = quad(lambda p: V_park26(p, 6000.0, PARK26_EOS['seif_SCAN']) - V_park26(p, 6000.0, PARK26_EOS['pyr_SCAN']), results_s1['SCAN']['mc_Ptp'], P)
            dG_8k, _ = quad(lambda p: V_park26(p, 8000.0, PARK26_EOS['seif_SCAN']) - V_park26(p, 8000.0, PARK26_EOS['pyr_SCAN']), results_s1['SCAN']['mc_Ptp'], P)
            P_cs_hi = 135.0 + 0.0142 * (Tm_pyr - 4000.0)
            dG_st_hi, _ = quad(lambda p: V_stish_mgd(p, Tm_pyr) - V_park26(p, Tm_pyr, PARK26_EOS['seif_SCAN']), P_cs_hi, P)
            tm_seif_ub = Tm_pyr + dT_seif
            tm_st_ub445 = Tm_pyr - ((dG_seif_pyr + dG_st_seif) * 1e3) / 44.5
            tm_st_ub445_hi = Tm_pyr - ((dG_seif_pyr + dG_st_hi) * 1e3) / 44.5
            print(f"    500 GPa isothermal EOS ceilings: Tm_seif <= {tm_seif_ub:.0f} K (dSm=40), Tm_st <= {Tm_pyr+dT_st:.0f} K (dSm=40) / "
                  f"<= {tm_st_ub445:.0f} K (dSm=44.5) / <= {tm_st_ub445_hi:.0f} K (+1sig Sinmyo 14.2 MPa/K, P_cs={P_cs_hi:.1f} GPa) vs Millot15 = {Tm_millot:.0f} K")
            print(f"    Isotherm sensitivity at 500 GPa (dTm_seif): 6000 K -> {-dG_6k*1e3/dSm_cons:+.0f} K, 8000 K -> {-dG_8k*1e3/dSm_cons:+.0f} K, 9423 K -> {dT_seif:+.0f} K")
            assert tm_seif_ub < Tm_millot - 650.0 and tm_st_ub445_hi < Tm_millot - 2100.0

    # Arrhenius kinetic-freezing temperatures across experimental & planetary timescales
    print("\n  Kinetic-Retention Crossover Temperatures T_kin = (E_a/k_B) / ln(tau_exp / tau_0) [tau_0 = 1e-13 s]:")
    timescales = [
        ("Shock (3 ns)",         3e-9),
        ("Ramp (30 ns)",         3e-8),
        ("Rapid LH-DAC (30 ms)", 3e-2),
        ("Static LH-DAC (10 m)", 6e2),
        ("Planetary (1 Myr)",    3.1557e13),
    ]
    for Ea in [0.96, 2.50, 3.84, 4.50]:
        row = [f"{(Ea/k_B_eV)/np.log(tau/1e-13):5.0f} K" for _, tau in timescales]
        print(f"    E_a = {Ea:4.2f} eV: " + " | ".join(f"{lbl}={val}" for (lbl, _), val in zip(timescales, row)))
    t_ramp_lo = (3.84 / k_B_eV) / np.log(3e-8 / 2e-14)
    t_ramp_hi = (3.84 / k_B_eV) / np.log(3e-8 / 1e-13)
    print(f"    Attempt-period sensitivity (E_a=3.84 eV, 30 ns ramp): tau_0=2e-14 s -> {t_ramp_lo:.0f} K vs tau_0=1e-13 s -> {t_ramp_hi:.0f} K")

    # Thermal-fluctuation scale (Sinmyo 2026 criterion at 3000 K, Seif-Pyr)
    V_fu_nm3 = 16.5e-3
    dV_fu_m3 = 0.44e-30
    N_crit_1GPa = (k_B * 3000.0) / (1e9 * dV_fu_m3)
    dP_fluc_500 = (k_B * 3000.0) / ((500.0 / V_fu_nm3) * dV_fu_m3) / 1e6
    print("\n  Thermal-Fluctuation Nucleation Scale (Sinmyo 2026 criterion at 3000 K, Seif-Pyr):")
    print(f"    At dP = 1 GPa: k_B T / (dP |dV|) = {N_crit_1GPa:.1f} f.u. ({N_crit_1GPa*V_fu_nm3:.2f} nm^3, L = {(N_crit_1GPa*V_fu_nm3)**(1/3):.2f} nm)")
    print(f"    For 500 nm^3 (Sinmyo 2026 scale), thermal fluctuation width is dP_fluc = {dP_fluc_500:.2f} MPa.")

def main():
    t0 = time.time()
    r1 = run_section_1()
    run_section_2()
    run_section_3(r1)
    dt = time.time() - t0
    print("\n" + "=" * 84)
    print(f"ALL THERMODYNAMIC IDENTITIES, CONVERGENCE TESTS & ASSERTIONS PASSED ({dt:.2f} s)")
    print("=" * 84)

if __name__ == "__main__":
    main()
