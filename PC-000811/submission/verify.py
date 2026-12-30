#!/usr/bin/env python3
"""
Standalone verification script for Physics Commons PC-000811 (Issue #11606, Revision 2):
Light-Element Abundances in Earth's Liquid Outer Core.

Dependencies: Python 3 stdlib, numpy, scipy only. No network access, no external files.
Reproduces every benchmark, theorem, full r_depth covariance sensitivity sweep across both
PREM and EPOC (MLE and Bayesian MCMC), LP dual certificate (both without and conditional on
Huang et al. 2026 H/Si), combined-relaxation Fe-C polytope audit, pure-seismic profile-
likelihood audit (zero artificial eutectic penalty), SVD rank-lifting calculation, and
Bayesian MCMC posterior reported in SOLUTION.md, README.md, and CHANGES.md.
"""

import itertools
import math
import time
import numpy as np
from scipy.optimize import brentq, leastsq, linprog, minimize

T_START = time.time()

# =============================================================================
# 0. VERBATIM PUBLISHED DATA TABLES (from opened primary sources & official repos)
# =============================================================================

# Outer-core pressures (GPa) used in Liu & Jing (2024, 2026) and Umemoto & Hirose (2020)
P_OC = np.array([135.0, 150.0, 175.0, 200.0, 225.0, 250.0, 275.0, 300.0, 325.0])

# Verbatim PREM.txt (Mendeley Data 10.17632/vncnpgy22g.1; Dziewonski & Anderson 1981):
# rows 0..8: (rho [g/cm^3], Vp [km/s]) at P_OC; row 9: inner core rho at ICB (330 GPa)
PREM = np.array([
    [9.89212019826079,  8.05260953261447],
    [10.1140060101564,  8.28914413923517],
    [10.4613641275686,  8.65196125935057],
    [10.7840135140000,  8.98067659151846],
    [11.0851531761071,  9.28053712396695],
    [11.3675373609340,  9.55659720313925],
    [11.6336900659951,  9.81449542133387],
    [11.8863697353693, 10.06216979711120],
    [12.1293963349450, 10.31453686139330],
    [12.7749300000000,  0.0],
])

# Verbatim EPOC.txt (Mendeley Data 10.17632/vncnpgy22g.1; Irving, Cottaar & Lekic 2018)
EPOC = np.array([
    [9.989551203841367,  7.985444990525154],
    [10.221669622976794, 8.232713911248801],
    [10.578404484509763, 8.608328217344567],
    [10.907987859140492, 8.950129022417521],
    [11.215107694936453, 9.263711232821127],
    [11.502084118273416, 9.552243709213005],
    [11.772014282988271, 9.819820065123693],
    [12.028489485219396, 10.071364026247267],
    [12.270586748367059, 10.308583048677193],
    [12.774930000000000,  0.0],
])

# Verbatim Umemoto & Hirose (2020) / Liu & Jing (2024, 2026) GOAL.f90 tables
# Raw GOAL.f90 column order: [Fe, C, Si, S, O, H, Mg]
# Reordered internally to canonical order: [Fe, H, C, O, Si, S, Mg]
_RHO_OC_RAW = np.array([
    [10.9179, 4.8052, 5.2571, 6.3066, 5.1099, 0.8350, 3.51182797],
    [11.1300, 4.7461, 5.4171, 6.4394, 5.1281, 0.9639, 3.72647174],
    [11.4800, 4.8763, 5.6286, 6.6774, 5.3164, 1.0099, 4.01953863],
    [11.8100, 4.9566, 5.8252, 6.8987, 5.5248, 1.0610, 4.28056194],
    [12.1200, 5.0600, 6.0066, 7.1031, 5.6842, 1.1006, 4.52393430],
    [12.4100, 5.1501, 6.2020, 7.2906, 5.8640, 1.1455, 4.76162024],
    [12.6800, 5.2622, 6.3529, 7.4912, 6.0294, 1.1871, 5.00592337],
    [12.9400, 5.3676, 6.5257, 7.6836, 6.1877, 1.2272, 5.23084569],
    [13.1800, 5.4948, 6.6833, 7.8590, 6.3678, 1.2734, 5.47931465],
])
_B_OC_RAW = np.array([
    [699.0968,   783.9758,  567.5118,  611.7185,   605.8162,   475.0368, 289.55474344],
    [748.3812,   866.1993,  626.1127,  659.2775,   645.8123,   505.8820, 321.38170513],
    [835.2951,   971.3546,  709.0139,  738.1629,   713.8293,   560.6336, 368.42025145],
    [922.8995,  1068.3060,  786.2236,  810.5293,   775.1092,   617.3771, 412.23220500],
    [1010.2860, 1153.5070,  863.6573,  890.0313,   831.260839, 663.2021, 453.94329200],
    [1096.5476, 1215.0158,  953.1431,  960.4901,   899.522120, 709.2053, 494.81959600],
    [1180.7930, 1327.8170, 1029.3540, 1040.7790,   965.8412,   761.9323, 536.38453600],
    [1265.6890, 1396.0260, 1110.4680, 1113.0400,  1032.4290,   814.9056, 575.68686700],
    [1349.8220, 1496.6307, 1191.3112, 1184.09143, 1089.6515,   859.2640, 612.84286800],
])
_PERM = [0, 5, 1, 4, 2, 3, 6]  # Fe, H, C, O, Si, S, Mg
RHO_OC7 = _RHO_OC_RAW[:, _PERM]
B_OC7   = _B_OC_RAW[:, _PERM]
RHO_OC6 = RHO_OC7[:, :6]
B_OC6   = B_OC7[:, :6]

# Atomic weights (g/mol): [Fe, H, C, O, Si, S, Mg] (GOAL.f90 line 15)
MASSES7 = np.array([55.845, 1.008, 12.011, 15.999, 28.086, 32.066, 24.305])
MASSES6 = MASSES7[:6]
MH_OVER_MSI = MASSES6[1] / MASSES6[4]  # 0.03588976714...

# Solid inner-core partial densities (g/cm^3) at 330 GPa, 6200 K (Liu & Jing 2024 Tables S1-S2 & GOAL.f90)
# Order: [Fe, H, C, O(unused, D_O=0), Si, S, Mg(approx 1.035 * 5.479)]
RHO_IN_LJ24 = np.array([13.6375, 1.1310, 4.1466, 1e9, 6.4404, 7.5636, 5.6711])

# Mita, Tagawa, Hirose & Ikuta (2024) arXiv:2405.09890 / Zenodo 10947298 Table 3 at 330 GPa
# Order: [H, C, O, Si, S]
# Note: FeH_0.6 = 0.6*1.008/(55.845+0.6*1.008) = 1.0713 wt% (rounded 1.1 in Table 3; we use 1.071 wt%)
EUT_WTPCT = np.array([1.071, 3.5, 18.4, 8.0, 7.7])   # wt%
DEP_K_WTPCT = np.array([1440.0, 720.0, 130.0, 0.0, 290.0])  # K / wt%
TM_FE_330 = 6230.0  # K (Anzellini et al. 2013, adopted by Mita et al. 2024)

# Ocean mass conversion: M_core = 1.94e24 kg, M_ocean = 1.41e21 kg,
# H mass fraction in H2O = 2*1.008 / 18.015 = 0.1119067 => 1 ocean H = 1.57788e20 kg
# => 1 wt% H in core = 1.94e22 / 1.57788e20 = 122.95 oceans (matches Huang 2026: 0.072->8.8~9, 0.359->44.1~45)
OCEANS_PER_WTPCT_H = (0.01 * 1.94e24) / (1.41e21 * (2.0 * 1.008 / 18.015))

# Verbatim pure liquid Fe80 (GGA-pressure-corrected) FPMD dataset from Liu & Jing (2026) Fe_Mg.xlsx Sheet 1 (Fe80, cols G-J)
# Columns: T (K), rho (g/cm^3), P_corr (GPa), E (eV per 80 atoms)
FE80_FPMD = np.array([
    [6000.0, 13.168540099495639, 327.591198923849959, -340.252844128332981],
    [6000.0, 12.619906911661671, 278.900741299999993, -377.130800000000022],
    [6000.0, 12.101331341473049, 236.663965907020014, -408.914220628000010],
    [6000.0, 11.610780322092342, 201.185914406379993, -433.875021886000013],
    [6000.0, 11.146383986890601, 170.117660150599988, -455.999212999999997],
    [6000.0, 10.706574995991865, 143.574803465360020, -473.881188000000009],
    [6000.0, 10.289445349700882, 121.145526480000001, -487.391700000000014],
    [6500.0, 13.168540099495639, 331.776005770000040, -328.328970000000027],
    [6500.0, 12.619906911661671, 283.321953314379982, -364.581497164999973],
    [6500.0, 12.101331341473049, 240.805171617760010, -397.142033841999989],
    [6500.0, 11.610780322092342, 204.659233068059990, -423.519835977000014],
    [6500.0, 11.146383986890601, 173.590269521599993, -445.509636048999994],
    [6500.0, 10.706574995991865, 147.360917832219997, -462.816642999999999],
    [6500.0, 10.289445349700882, 124.309199376020004, -477.622499600000026],
    [7000.0, 13.168540099495639, 336.230254239999965, -315.556300000000022],
    [7000.0, 12.619906911661671, 287.158165121500019, -353.335175368000023],
    [7000.0, 12.101331341473049, 244.734983861879982, -385.799572753000007],
    [7000.0, 11.610780322092342, 208.372590800200015, -412.618043999999998],
    [7000.0, 11.146383986890601, 177.624909702080004, -434.100661000000002],
    [7000.0, 10.706574995991865, 150.571001559420012, -452.810669700000005],
    [7000.0, 10.289445349700882, 127.438179980000001, -467.885499999999979],
    [7500.0, 13.168540099495639, 339.886704806859996, -304.624951185999976],
    [7500.0, 12.619906911661671, 290.843771237160013, -342.498865866000017],
    [7500.0, 12.101331341473049, 248.212948347820003, -375.588566963000005],
    [7500.0, 11.610780322092342, 211.866728915079989, -402.164741847000016],
    [7500.0, 11.146383986890601, 180.693062938899999, -424.190388999999982],
    [7500.0, 10.706574995991865, 154.039880473199986, -442.335690000000000],
    [7500.0, 10.289445349700882, 130.949255453500001, -457.392020689999981],
])

# Fit exact Mie-Gruneisen thermal EOS (Liu & Jing 2026 mie_eos_Fe78Mg8.py) for adiabatic dln(rho)/dT_ICB & dln(Vp)/dT_ICB
def _eos_mie(params, T, rho):
    K0, Kp, rho0, A_th, B_th = params
    t = rho / rho0
    return 1.5 * K0 * (t**(5.0 / 3.0)) * (t**(2.0 / 3.0) - 1.0) * (1.0 + 0.75 * (Kp - 4.0) * (t**(2.0 / 3.0) - 1.0)) + (A_th + B_th / t) * (T - 6000.0)

_xfit, _ = leastsq(lambda p: _eos_mie(p, FE80_FPMD[:, 0], FE80_FPMD[:, 1]) - FE80_FPMD[:, 2], [100.0, 5.0, 6.5, 0.005, 0.002])
_K0, _Kp, _rho0, _Ath, _Bth = _xfit
_Vcell = (MASSES6[0] * 80.0) / FE80_FPMD[:7, 1] * 10.0 / 6.02214
_CV_eV = np.array([np.polyfit(FE80_FPMD[i::7, 0], FE80_FPMD[i::7, 3], 1)[0] for i in range(7)])
_gam_pts = _Vcell / _CV_eV * (_Ath + _Bth * _rho0 / FE80_FPMD[:7, 1]) * 1e-30 * 1e9 / 1.602176634e-19
_V0cell = (MASSES6[0] * 80.0) / _rho0 * 10.0 / 6.02214
_gfit, _ = leastsq(lambda g: g[0] * (_Vcell / _V0cell)**g[1] - _gam_pts, [1.5, 0.35])

def _fe80_props(P, T):
    rho = brentq(lambda r: _eos_mie(_xfit, T, r) - P, 8.0, 16.0)
    dr = 1e-4
    KT = rho * (_eos_mie(_xfit, T, rho + dr) - _eos_mie(_xfit, T, rho - dr)) / (2.0 * dr)
    Vc = (MASSES6[0] * 80.0) / rho * 10.0 / 6.02214
    gam = _gfit[0] * (Vc / _V0cell)**_gfit[1]
    KS = KT + gam * T * (_Ath + _Bth * _rho0 / rho)
    return rho, np.sqrt(KS / rho)

DLNRHO_DTICB = np.zeros(9)
DLNVP_DTICB = np.zeros(9)
for _k, _P in enumerate(P_OC):
    _fac = (PREM[_k, 0] / PREM[8, 0])**1.5
    _r1, _v1 = _fe80_props(_P, 5000.0 * _fac)
    _r2, _v2 = _fe80_props(_P, 6200.0 * _fac)
    _r0, _v0 = _fe80_props(_P, 6000.0 * _fac)
    DLNRHO_DTICB[_k] = (_r2 - _r1) / _r0 / 1200.0
    DLNVP_DTICB[_k]  = (_v2 - _v1) / _v0 / 1200.0


# =============================================================================
# 1. VERBATIM BENCHMARK REPRODUCTIONS (2014-2026 PRIMARY PAPERS)
# =============================================================================
print("=" * 88)
print("SECTION 1: VERBATIM REPRODUCTION OF PRIMARY PUBLISHED BENCHMARKS (2014-2026)")
print("=" * 88)

# 1A. Liu & Jing (2024) Bragg-Williams D_H vs GOAL.f90 exponential parameterization
kB_eV = 8.617333262e-5
kT_6200 = kB_eV * 6200.0
def bw_mu_sol(x): return -0.84 + kT_6200 * math.log(x / (5.13 - x)) - 3.33 * x / 5.13
def bw_mu_liq(x): return -2.00 + kT_6200 * math.log(x / (2.05 - x)) - 0.42 * x / 2.05

print("\n[1A] Liu & Jing (2024) Bragg-Williams D_H^s/l(w_H) at 330 GPa, 6200 K:")
for wtH_pct, expected_note in [(0.01, "pub. ~0.29"), (0.47, "best-fit"), (0.92, "pub. 0.38+/-0.01"), (1.20, "pub. ~0.46")]:
    w = wtH_pct / 100.0
    xl = w * MASSES6[0] / ((1.0 - w) * MASSES6[1])
    x_at = xl / (1.0 + xl)
    ml = bw_mu_liq(xl)
    xs = brentq(lambda x: bw_mu_sol(x) - ml, 1e-10, 1.0)
    ws = xs * MASSES6[1] / (MASSES6[0] + xs * MASSES6[1])
    dh_bw = ws / w
    dh_goal = 0.2823 * math.exp(0.4212 * x_at) + 0.001646 * math.exp(10.48 * x_at)
    print(f"  w_H={wtH_pct:4.2f} wt% (x_H={x_at:.4f}): BW D_H={dh_bw:.4f}, GOAL.f90 D_H={dh_goal:.4f} ({expected_note})")
    assert abs(dh_bw - dh_goal) < 0.003
    if abs(wtH_pct - 0.92) < 1e-6:
        assert abs(dh_bw - 0.38) < 0.01

# Covariance builder (preserving exact Liu & Jing 2024 marginal variances at every pressure)
def build_cov_inv(r_depth=0.0, sig_seis_r=0.005, sig_seis_v=0.002, sig_sys_r=0.003, sig_sys_v=0.008,
                  two_point=False, exact_goal_sigmas=False):
    if exact_goal_sigmas:
        C = np.diag([0.0058**2] * 9 + [0.0082**2] * 9 + [0.0058**2])
        return list(range(19)), np.linalg.inv(C)
    if two_point:
        idx = [0, 8, 9, 17, 18]
        C = np.zeros((5, 5))
        C[0, 0] = C[1, 1] = C[4, 4] = sig_seis_r**2 + sig_sys_r**2
        C[0, 1] = C[1, 0] = r_depth * sig_sys_r**2
        C[2, 2] = C[3, 3] = sig_seis_v**2 + sig_sys_v**2
        C[2, 3] = C[3, 2] = r_depth * sig_sys_v**2
        return idx, np.linalg.inv(C)
    C = np.zeros((19, 19))
    for i in range(9):
        for j in range(9):
            C[i, j] = (sig_seis_r**2 + sig_sys_r**2) if i == j else r_depth * sig_sys_r**2
            C[9 + i, 9 + j] = (sig_seis_v**2 + sig_sys_v**2) if i == j else r_depth * sig_sys_v**2
    C[18, 18] = sig_seis_r**2 + sig_sys_r**2
    return list(range(19)), np.linalg.inv(C)

def forward_batch(w5, obs=PREM, rho_Fe_ic=13.6375, T_mode="fixed6200", T_mFe=TM_FE_330,
                  D_H_mode="LJ24", D_C=0.25, D_Si=1.0, D_S=0.75, ni_wt=5.0,
                  d_ic_rho_shift=0.0, nonideal_vp=0.0, nonideal_rho=0.0, wMg=None):
    """Vectorized exact ideal-mixing forward model for w5 = [wH, wC, wO, wSi, wS] (mass fractions)."""
    w5 = np.atleast_2d(w5)
    N = w5.shape[0]
    if wMg is None:
        wMg_arr = np.zeros((N, 1))
    else:
        wMg_arr = np.asarray(wMg, dtype=float).reshape(N, 1)
    wFe = 1.0 - np.sum(w5, axis=1, keepdims=True) - wMg_arr
    W7 = np.concatenate([wFe, w5, wMg_arr], axis=1)  # [Fe, H, C, O, Si, S, Mg]

    v_oc = W7 @ (1.0 / RHO_OC7).T
    u_oc = W7 @ (1.0 / (RHO_OC7 * B_OC7)).T
    r0 = 1.0 / v_oc
    v0 = v_oc / np.sqrt(u_oc)

    ni_r = 1.0 + 0.0018 * (ni_wt / 5.0)
    ni_v = 1.0 - 0.0019 * (ni_wt / 5.0)
    if T_mode == "fixed6200":
        Ticb = np.full(N, 6200.0)
        tr = np.full((N, 9), 1.0 - 0.0025)
        tv = np.ones((N, 9))
        tin = np.ones(N)
    elif T_mode == "self_consistent":
        Ticb = T_mFe - (w5 * 100.0) @ DEP_K_WTPCT
        dT = (Ticb - 6200.0)[:, None]
        tr = (1.0 - 0.0025) * np.exp(dT * DLNRHO_DTICB[None, :])
        tv = np.exp(dT * DLNVP_DTICB[None, :])
        tin = np.exp((Ticb - 6200.0) * DLNRHO_DTICB[-1])
    else:
        Ticb = np.full(N, float(T_mode))
        dT = (Ticb - 6200.0)[:, None]
        tr = (1.0 - 0.0025) * np.exp(dT * DLNRHO_DTICB[None, :])
        tv = np.exp(dT * DLNVP_DTICB[None, :])
        tin = np.exp((Ticb - 6200.0) * DLNRHO_DTICB[-1])

    rm = r0 * ni_r * tr * (1.0 + nonideal_rho)
    vm = v0 * ni_v * tv * (1.0 + nonideal_vp)

    n_at = W7 / MASSES7[None, :]
    xH = n_at[:, 1] / np.sum(n_at, axis=1)
    if D_H_mode == "LJ24":
        D_H = 0.2823 * np.exp(0.4212 * xH) + 0.001646 * np.exp(10.48 * xH)
    else:
        D_H = np.full(N, float(D_H_mode))

    twH = w5[:, 0] * D_H
    twC = w5[:, 1] * D_C
    twSi = w5[:, 3] * D_Si
    twS = w5[:, 4] * D_S
    twMg = wMg_arr[:, 0] * 0.60
    twFe = 1.0 - (twH + twC + twSi + twS + twMg)

    rho_in = RHO_IN_LJ24.copy()
    rho_in[0] = rho_Fe_ic
    inv_ric = (twFe / rho_in[0] + twH / rho_in[1] + twC / rho_in[2] +
               twSi / rho_in[4] + twS / rho_in[5] + twMg / rho_in[6])
    ric = (1.0 / inv_ric) * ni_r * tin

    obs_ic = obs[9, 0] + d_ic_rho_shift
    res = np.empty((N, 19))
    res[:, :9]   = (rm - obs[:9, 0][None, :]) / obs[:9, 0][None, :]
    res[:, 9:18] = (vm - obs[:9, 1][None, :]) / obs[:9, 1][None, :]
    res[:, 18]   = (ric - obs_ic) / obs_ic
    return res, rm, vm, ric, Ticb, D_H

# 1B. Reproduce Liu & Jing (2024) best-fit (Fe,Ni)-Si-H on PREM
_, Cinv_goal = build_cov_inv(exact_goal_sigmas=True)
def _chi2_goal(w5, obs=PREM, D_C=0.0):
    res, *_ = forward_batch(w5, obs=obs, D_C=D_C)
    return float(res[0] @ Cinv_goal @ res[0])

res_sih = minimize(lambda p: _chi2_goal([p[0], 0.0, 0.0, p[1], 0.0]), [0.0047, 0.041], bounds=[(0, 0.03), (0, 0.20)])
wH_lj, wSi_lj = res_sih.x
delta17_lj = res_sih.fun / 17.0
_, rm_lj, vm_lj, ric_lj, _, dh_lj = forward_batch([wH_lj, 0.0, 0.0, wSi_lj, 0.0], D_C=0.0)
h_si_lj = (wH_lj / wSi_lj) / MH_OVER_MSI
print(f"\n[1B] Liu & Jing (2024) exact PREM Fe-5%Ni-Si-H reproduction (GOAL.f90 convention):")
print(f"  Exact MLE: Si={wSi_lj*100:.2f} wt% (pub. MCMC 4.1+/-1.4), "
      f"H={wH_lj*100:.3f} wt% (pub. MCMC 0.47+/-0.16)")
print(f"  Inner core H={wH_lj*dh_lj[0]*100:.3f} wt% (pub. 0.15+/-0.05), min Delta(dof=17)={delta17_lj:.4f} (pub. 0.82)")
print(f"  Implied molar H/Si = {h_si_lj:.2f} (vs. Huang et al. 2026 APT ratio ~1.0)")
assert abs(delta17_lj - 0.82) < 0.01

# 1C. Reproduce Wilson, Davies, Walker & Alfe (2025) Table 1 CNT supercooling
print("\n[1C] Wilson, Davies, Walker & Alfe (2025) Table 1 CNT supercooling reproduction (tau_w = 3.1e34 s m^3):")
kB_SI = 1.380649e-23
tau_tgt = 3.1e34
def wilson_deltaT(tau0, hf, hc, gamma, Tm, tau_w=tau_tgt):
    def eq(dT):
        T = Tm - dT
        gsl = hf * (dT / Tm) * (1.0 - hc * dT)
        dG = (16.0 * math.pi / 3.0) * (gamma**3) / (gsl**2)
        return math.log(tau0) + dG / (kB_SI * T) - math.log(tau_w)
    return brentq(eq, 50.0, Tm - 1000.0)

rng_w = np.random.default_rng(2025)
wilson_rows = [
    (0.03, 4.63e-23, 1.30e10, 0.0,   1e-6, 0.0,   1.005, 0.0,   6348.0, None),
    (0.05, 6.48e-23, 1.35e10, 2.0e9, 1e-6, 5e-7,  1.005, 0.010, 5866.0, "pub. 580 +97/-71 K"),
    (0.10, 1.51e-22, 1.55e10, 2.5e9, 1e-6, 5e-7,  1.005, 0.004, 5338.0, "pub. 481 +95/-67 K"),
]
w_dT_map = {0.01: 807.0}  # Wilson et al. (2023) point plotted in Wilson et al. (2025) Fig. 3
for xC, tau0, hf, shf, hc, shc, gam, sgam, Tm, note in wilson_rows:
    dT0 = wilson_deltaT(tau0, hf, hc, gam, Tm)
    w_dT_map[xC] = dT0
    if shf > 0:
        hfs = np.maximum(rng_w.normal(hf, shf, 4000), 1e8)
        hcs = np.maximum(rng_w.normal(hc, shc, 4000), 0.0)
        gams = rng_w.normal(gam, sgam, 4000)
        dts = np.array([wilson_deltaT(tau0, a, b, c, Tm) for a, b, c in zip(hfs, hcs, gams)])
        p16, p50, p84 = np.percentile(dts, [15.865, 50.0, 84.135])
        print(f"  x_C={xC:.2f}: dT = {dT0:.1f} K (MC 1sig: +{p84-p50:.0f}/-{p50-p16:.0f} K; {note})")
    else:
        print(f"  x_C={xC:.2f}: dT = {dT0:.1f} K")
assert abs(w_dT_map[0.05] - 580.0) < 2.0
assert abs(w_dT_map[0.10] - 481.0) < 2.0

_w_xs = np.array([0.01, 0.03, 0.05, 0.10])
_w_ys = np.array([w_dT_map[x] for x in _w_xs])
W_SLOPE, W_INT = np.polyfit(_w_xs, _w_ys, 1)
print(f"  Fig. 3 OLS fit: dT(x_C) = {W_INT:.1f} {W_SLOPE:.1f} * x_C -> "
      f"dT(11.07%)={W_INT + W_SLOPE*0.1107:.1f} K (pub. 420 K), "
      f"dT(15.2%)={W_INT + W_SLOPE*0.152:.1f} K, dT(15.6%)={W_INT + W_SLOPE*0.156:.1f} K (pub. 266 K at 15.2%)")

# 1D. Reproduce Huang et al. (2026) H bounds & Fe80 thermal derivatives
print(f"\n[1D] Huang et al. (2026) molar H/Si = 1.0 on assumed 2-10 wt% Si:")
h_lo_26 = 2.0 * MH_OVER_MSI
h_hi_26 = 10.0 * MH_OVER_MSI
print(f"  w_H = [{h_lo_26:.3f}, {h_hi_26:.3f}] wt% (pub. 0.07-0.36 wt%) = "
      f"[{h_lo_26*OCEANS_PER_WTPCT_H:.1f}, {h_hi_26*OCEANS_PER_WTPCT_H:.1f}] oceans (pub. 9-45 oceans)")
assert abs(h_lo_26 - 0.072) < 0.002 and abs(h_hi_26 - 0.359) < 0.002

print(f"\n[1E] Pure liquid Fe80 Mie-Gruneisen EOS (Liu & Jing 2026 Fe_Mg.xlsx Sheet 1):")
print(f"  K0={_K0:.2f} GPa, K0'={_Kp:.3f}, rho0={_rho0:.3f} g/cm^3, gamma0={_gfit[0]:.3f}, b={_gfit[1]:.3f}")
print(f"  Adiabatic d(ln rho)/dT_ICB: {DLNRHO_DTICB[0]*1e5:.3f}% (135 GPa) to {DLNRHO_DTICB[-1]*1e5:.3f}% (325 GPa) per 1000 K")
print(f"  Adiabatic d(ln Vp)/dT_ICB : {DLNVP_DTICB[0]*1e5:.3f}% (135 GPa) to {DLNVP_DTICB[-1]*1e5:.3f}% (325 GPa) per 1000 K")


# =============================================================================
# 2. THEOREM 1: AFFINE-FRACTIONAL REFORMULATION, SVD & COVARIANCE SENSITIVITY TEST
# =============================================================================
print("\n" + "=" * 88)
print("SECTION 2: THEOREM 1 — AFFINE-FRACTIONAL STRUCTURE, SVD & COVARIANCE SENSITIVITY TEST")
print("=" * 88)

# 2A. Verify exact algebraic identity vs GOAL.f90 atomic-fraction formula on 1000 random compositions
rng_chk = np.random.default_rng(12345)
max_err_rho = 0.0
max_err_vp = 0.0
v0_oc = 1.0 / RHO_OC6[:, 0]
A_v = (1.0 / RHO_OC6[:, 1:]) - v0_oc[:, None]
u0_oc = 1.0 / (RHO_OC6[:, 0] * B_OC6[:, 0])
A_u = (1.0 / (RHO_OC6[:, 1:] * B_OC6[:, 1:])) - u0_oc[:, None]

for _ in range(1000):
    w = rng_chk.uniform(0.0, 0.05, size=5)
    W = np.concatenate([[1.0 - w.sum()], w])
    X = (W / MASSES6) / np.sum(W / MASSES6)
    V_at = np.sum(X[None, :] * MASSES6[None, :] / RHO_OC6, axis=1)
    M_at = np.sum(X * MASSES6)
    rho_at = M_at / V_at
    B_at = V_at / np.sum(X[None, :] * MASSES6[None, :] / (RHO_OC6 * B_OC6), axis=1)
    vp_at = np.sqrt(B_at / rho_at)
    v_aff = v0_oc + A_v @ w
    u_aff = u0_oc + A_u @ w
    rho_aff = 1.0 / v_aff
    vp_aff = v_aff / np.sqrt(u_aff)
    max_err_rho = max(max_err_rho, float(np.max(np.abs(rho_at - rho_aff) / rho_at)))
    max_err_vp  = max(max_err_vp,  float(np.max(np.abs(vp_at - vp_aff) / vp_at)))
print(f"\n[2A] Exact affine-fractional identity verified over 1000 random 5-element alloys:")
print(f"  max |rel_err(rho)| = {max_err_rho:.2e}, max |rel_err(Vp)| = {max_err_vp:.2e}")
assert max_err_rho < 1e-14 and max_err_vp < 1e-14

for k in range(9):
    H_k = 2.0 * np.outer(A_v[k], A_v[k])
    eigs = np.linalg.eigvalsh(H_k)
    assert np.min(eigs) >= -1e-15

max_jac_err = 0.0
for _ in range(100):
    wv = rng_chk.uniform(0.001, 0.05, size=5)
    def _w_to_X(w5):
        W6 = np.concatenate([[1.0 - float(np.sum(w5))], w5])
        nm = W6 / MASSES6
        return nm[1:] / np.sum(nm)
    J_wx = np.zeros((5, 5))
    _ej = 1e-7
    for jj in range(5):
        wp = wv.copy(); wp[jj] += _ej
        wm = wv.copy(); wm[jj] -= _ej
        J_wx[:, jj] = (_w_to_X(wp) - _w_to_X(wm)) / (2.0 * _ej)
    det_num = abs(float(np.linalg.det(J_wx)))
    W6 = np.concatenate([[1.0 - float(np.sum(wv))], wv])
    det_exact = (1.0 / float(np.prod(MASSES6))) * (float(np.sum(W6 / MASSES6)) ** (-6))
    max_jac_err = max(max_jac_err, abs(det_num - det_exact) / det_exact)
print(f"  Atomic-fraction Jacobian |det(dX/dw)| = prod(M_j^-1)*(sum w_j/M_j)^-6: max |rel_err| = {max_jac_err:.2e}")
assert max_jac_err < 1e-8

# 2B. Exact SVD rank & condition-number lifting (scaled per 1% ICB density-deficit equivalent unit)
w_1pct_icb = np.array([brentq(lambda w: 1.0 / ((1 - w) / RHO_OC6[8, 0] + w / RHO_OC6[8, j]) - 0.99 * RHO_OC6[8, 0], 0.0, 0.2)
                       for j in range(1, 6)]) * 100.0
w_fid = np.array([0.0014, 0.0020, 0.0220, 0.0380, 0.0160])
sig_lj = np.array([0.0058] * 9 + [0.0082] * 9 + [0.0058])
J_raw = np.zeros((19, 5))
eps = 1e-6
for j in range(5):
    wp = w_fid.copy(); wp[j] += eps
    wm = w_fid.copy(); wm[j] -= eps
    rp = forward_batch(wp, PREM, rho_Fe_ic=13.48, D_C=0.25)[0][0]
    rm = forward_batch(wm, PREM, rho_Fe_ic=13.48, D_C=0.25)[0][0]
    J_raw[:, j] = ((rp - rm) / (2.0 * eps)) * (w_1pct_icb[j] / 100.0)

J_diag = J_raw / sig_lj[:, None]
_, Cinv_08 = build_cov_inv(r_depth=0.80)
L_08 = np.linalg.cholesky(Cinv_08)
J_corr = L_08.T @ J_raw

row_hsi = (np.array([1.0 / MH_OVER_MSI, 0.0, 0.0, -1.0, 0.0]) * w_1pct_icb) / (0.15 * w_fid[3] * 100.0)
row_S   = (np.array([0.0, 0.0, 0.0, 0.0, 1.0]) * w_1pct_icb) / 0.30
row_C   = (np.array([0.0, 1.0, 0.0, 0.0, 0.0]) * w_1pct_icb) / 0.20

print("\n[2B] Exact SVD Singular Values & Condition Number (1%-ICB-density-deficit units [H, C, O, Si, S]):")
print(f"  1% ICB density-deficit wt% scale: H={w_1pct_icb[0]:.3f}, C={w_1pct_icb[1]:.3f}, O={w_1pct_icb[2]:.3f}, Si={w_1pct_icb[3]:.3f}, S={w_1pct_icb[4]:.3f}")
svd_stages = [
    ("1. Outer core only (18x5, diag)",                         J_diag[:18]),
    ("2. Outer + Inner core (19x5, diag)",                      J_diag),
    ("3. Outer + Inner core (19x5, benchmark r_depth=0.80)",    J_corr),
    ("4. Corr (19x5) + Huang26 H/Si=1+/-0.15 (20x5)",           np.vstack([J_corr, row_hsi])),
    ("5. Corr + Huang26 + Cosmo S,C (22x5)",                    np.vstack([J_corr, row_hsi, row_S, row_C])),
]
conds = []
for name, M in svd_stages:
    _, s, vt = np.linalg.svd(M, full_matrices=False)
    cnd = s[0] / s[-1]
    conds.append(cnd)
    print(f"  {name:52s}: s=[{', '.join(f'{v:5.2f}' for v in s)}] | cond={cnd:6.1f}")
    if name.startswith("2."):
        print(f"     Near-null mode 4 (s={s[3]:.2f}, O<->H): [{', '.join(f'{v:+.3f}' for v in vt[3])}]")
        print(f"     Near-null mode 5 (s={s[4]:.2f}, Si<->S): [{', '.join(f'{v:+.3f}' for v in vt[4])}]")
assert conds[0] > 600.0 and conds[-1] < 10.0

# 2C. COVARIANCE SENSITIVITY TEST (full r_depth sweep for BOTH PREM and EPOC, LJ24 & Gan26 Fe)
# Explicitly framed strictly as a sensitivity test (NOT a unique reconciliation with Huang et al. 2026),
# because no independent dataset uniquely fixes r_depth and PREM vs EPOC give divergent H/Si trajectories.
def _w_from_eut_simplex(u):
    tot = u[0]
    s0 = tot * u[1]
    r1 = tot - s0
    s1 = r1 * u[2]
    r2 = r1 - s1
    s2 = r2 * u[3]
    r3 = r2 - s2
    s3 = r3 * u[4]
    s4 = r3 - s3
    return np.array([s0, s1, s2, s3, s4]) * (EUT_WTPCT / 100.0)

print("\n[2C] Covariance Sensitivity Test — Full r_depth Sweep of Unconstrained-Composition MLE")
print("     (Seis + ICB + Eutectic only, NO H/Si or S/C priors; BOTH PREM & EPOC, LJ24 & Gan26 Fe):")
r_sweep = [0.00, 0.25, 0.50, 0.65, 0.75, 0.80, 0.90, 0.95]
print("  Equicorrelated Vp eigenvalue ratio lambda_mean(r)/lambda_shape(r) = (s_seis^2+(1+8r)s_sys^2)/(s_seis^2+(1-r)s_sys^2):")
ratios_str = ", ".join(
    f"r={rd:.2f}: {(0.002**2 + (1+8*rd)*0.008**2)/(0.002**2 + (1-rd)*0.008**2):.1f}x"
    for rd in r_sweep
)
print(f"    {ratios_str}")

hsi_sweep = {}
for obs_name, obs in [("PREM", PREM), ("EPOC", EPOC)]:
    for fe_name, rFe in [("LJ24", 13.6375), ("Gan26", 13.4800)]:
        key = (obs_name, fe_name)
        hsi_sweep[key] = {}
        print(f"  --- {obs_name} | {fe_name} solid Fe ({rFe:.4f} g/cm^3) ---")
        for rd in r_sweep:
            _, Ci = build_cov_inv(r_depth=rd)
            def _obj_mle_u(u):
                w = _w_from_eut_simplex(u)
                res, *_ = forward_batch(w, obs=obs, rho_Fe_ic=rFe, D_C=0.25)
                return float(res[0] @ Ci @ res[0])
            best = None
            for init_u in [
                [0.95, 0.40, 0.01, 0.05, 0.95],
                [0.95, 0.15, 0.01, 0.15, 0.95],
                [0.90, 0.60, 0.01, 0.01, 0.95],
                [0.85, 0.05, 0.05, 0.30, 0.80],
            ]:
                r = minimize(_obj_mle_u, init_u, bounds=[(0.0, 1.0)] * 5, method="L-BFGS-B", options={"ftol": 1e-13, "gtol": 1e-9})
                if best is None or r.fun < best.fun:
                    best = r
            w_opt = _w_from_eut_simplex(best.x)
            eut_best = float((w_opt * 100.0) @ (1.0 / EUT_WTPCT))
            assert eut_best <= 1.0 + 1e-12, f"MLE exceeded eutectic: {eut_best}"
            w = w_opt * 100.0
            hs = (w[0] / w[3]) / MH_OVER_MSI if w[3] > 0.05 else np.inf
            hsi_sweep[key][rd] = hs
            res_b, *_ = forward_batch(w_opt, obs=obs, rho_Fe_ic=rFe, D_C=0.25)
            chi2_pure = float(res_b[0] @ Ci @ res_b[0])
            dv = res_b[0, 9:18] * 100.0
            print(f"    r={rd:.2f}: chi2={chi2_pure:5.2f} (eut={eut_best:.3f}) | "
                  f"H={w[0]:.3f}, C={w[1]:.2f}, O={w[2]:.2f}, Si={w[3]:.2f}, S={w[4]:.2f} | "
                  f"H/Si={hs:4.2f} | dVp={dv[0]:+.2f}%->{dv[8]:+.2f}% (slope={dv[8]-dv[0]:+.2f}%)")

# Descriptive diagnostic of PREM-vs-EPOC profile difference (cannot fix FPMD r_depth!)
dr_ep = (EPOC[:9, 0] - PREM[:9, 0]) / PREM[:9, 0] * 100.0
dv_ep = (EPOC[:9, 1] - PREM[:9, 1]) / PREM[:9, 1] * 100.0
lag1_r = float(np.corrcoef(dr_ep[:-1], dr_ep[1:])[0, 1])
lag1_v = float(np.corrcoef(dv_ep[:-1], dv_ep[1:])[0, 1])
print(f"  Descriptive PREM-vs-EPOC difference diagnostic (does NOT calibrate FPMD r_depth):")
print(f"    EPOC - PREM: d_rho = [{dr_ep.min():+.2f}%, {dr_ep.max():+.2f}%] (lag-1 corr {lag1_r:.3f}), "
      f"d_Vp = [{dv_ep.min():+.2f}%, {dv_ep.max():+.2f}%] (lag-1 corr {lag1_v:.3f})")
print(f"  Summary of H/Si covariance-sensitivity span over r_depth in [0.00, 0.95]:")
for key in [("PREM", "LJ24"), ("PREM", "Gan26"), ("EPOC", "LJ24"), ("EPOC", "Gan26")]:
    vals = hsi_sweep[key]
    print(f"    {key[0]:4s} {key[1]:5s}: H/Si = {vals[0.00]:.2f} (r=0) -> {vals[0.50]:.2f} (r=0.50) -> "
          f"{vals[0.80]:.2f} (r=0.80) -> {vals[0.95]:.2f} (r=0.95)")

# Assertions verifying strong parameter & reference-model dependence (sensitivity test, NOT reconciliation)
assert abs(hsi_sweep[("PREM", "LJ24")][0.00] - 3.11) < 0.05
assert abs(hsi_sweep[("PREM", "LJ24")][0.50] - 2.04) < 0.05
assert abs(hsi_sweep[("PREM", "LJ24")][0.80] - 0.98) < 0.05
assert hsi_sweep[("PREM", "LJ24")][0.95] < 0.01
assert 0.55 < hsi_sweep[("EPOC", "LJ24")][0.80] < 0.65
assert 0.62 < hsi_sweep[("EPOC", "Gan26")][0.80] < 0.72


# =============================================================================
# 3. THEOREM 2: ASSUMPTION-EXPLICIT LP BOUNDS, COMBINED RELAXATIONS & PURE-SEISMIC AUDIT
# =============================================================================
print("\n" + "=" * 88)
print("SECTION 3: THEOREM 2 — ASSUMPTION-EXPLICIT Fe-C NUCLEATION & COMBINED RELAXATION AUDIT")
print("=" * 88)

def solve_certified_lp_max_C(obs=PREM, rho_Fe_ic=13.6375, tol_oc=0.0116, tol_ic=0.0116,
                             D_H=0.38, D_H_env=None, D_C=0.25, D_Si=1.0, D_S=0.75, T_icb=6200.0,
                             ni_wt=5.0, eut_rhs=1.0, S_lo=0.0, S_hi=0.077, all9=False,
                             d_ic_rho_shift=0.0):
    """
    Exact LP maximizing mass fraction w_C AND exact Charnes-Cooper linear-fractional LP
    directly maximizing mole fraction x_C(w), both with independent primal + dual Farkas
    strong-duality certificates. Pass eut_rhs=None to drop the linear eutectic simplex.
    """
    ni_r = 1.0 + 0.0018 * (ni_wt / 5.0)
    t_r_vec = (1.0 - 0.0025) * np.exp(DLNRHO_DTICB * (T_icb - 6200.0))
    t_in = math.exp(DLNRHO_DTICB[-1] * (T_icb - 6200.0))
    A_list, b_list = [], []
    p_idxs = range(9) if all9 else [8]
    for k in p_idxs:
        v0 = 1.0 / RHO_OC6[k, 0]
        ak = (1.0 / RHO_OC6[k, 1:]) - v0
        rhs_hi = (ni_r * t_r_vec[k]) / (obs[k, 0] * (1.0 - tol_oc)) - v0
        rhs_lo = (ni_r * t_r_vec[k]) / (obs[k, 0] * (1.0 + tol_oc)) - v0
        A_list.extend([ak, -ak])
        b_list.extend([rhs_hi, -rhs_lo])
    rho_in = RHO_IN_LJ24[:6].copy()
    rho_in[0] = rho_Fe_ic
    dH_lo, dH_hi = (D_H, D_H) if D_H_env is None else D_H_env
    v0_ic = 1.0 / rho_in[0]
    a_ic_lo = ((1.0 / rho_in[1:]) - v0_ic) * np.array([dH_lo, D_C, 0.0, D_Si, D_S])
    a_ic_hi = ((1.0 / rho_in[1:]) - v0_ic) * np.array([dH_hi, D_C, 0.0, D_Si, D_S])
    obs_ic = obs[9, 0] + d_ic_rho_shift
    rhs_ic_hi = (ni_r * t_in) / (obs_ic * (1.0 - tol_ic)) - v0_ic
    rhs_ic_lo = (ni_r * t_in) / (obs_ic * (1.0 + tol_ic)) - v0_ic
    A_list.extend([a_ic_lo, -a_ic_hi])
    b_list.extend([rhs_ic_hi, -rhs_ic_lo])
    if eut_rhs is not None:
        A_list.append(100.0 / EUT_WTPCT)
        b_list.append(eut_rhs)
    else:
        A_list.append(np.ones(5))
        b_list.append(1.0)
    if S_lo > 0.0:
        A_list.append(np.array([0.0, 0.0, 0.0, 0.0, -1.0]))
        b_list.append(-S_lo)
    if S_hi < 1.0:
        A_list.append(np.array([0.0, 0.0, 0.0, 0.0, 1.0]))
        b_list.append(S_hi)

    A_ub = np.array(A_list)
    b_ub = np.array(b_list)
    c = np.array([0.0, -1.0, 0.0, 0.0, 0.0])
    res = linprog(c, A_ub=A_ub, b_ub=b_ub, bounds=[(0.0, None)] * 5, method="highs")
    assert res.success, f"LP failed: {res.message}"
    assert float(np.max(A_ub @ res.x - b_ub)) <= 1e-11 and float(np.min(res.x)) >= -1e-11
    y = np.maximum(-res.ineqlin.marginals, 0.0)
    dual_feas_min = float(np.min(A_ub.T @ y + c))
    duality_gap_w = abs(float(c @ res.x) - float(-b_ub @ y))
    assert dual_feas_min >= -1e-11, f"Dual infeasible: {dual_feas_min}"
    assert duality_gap_w < 1e-11, f"Duality gap (w_C): {duality_gap_w}"

    d_vec = (1.0 / MASSES6[1:]) - (1.0 / MASSES6[0])
    A_cc = np.hstack([A_ub, -b_ub[:, None]])
    b_cc = np.zeros(len(b_ub))
    A_eq = np.array([np.concatenate([d_vec, [1.0 / MASSES6[0]]])])
    b_eq = np.array([1.0])
    c_cc = np.array([0.0, -1.0 / MASSES6[2], 0.0, 0.0, 0.0, 0.0])
    rcc = linprog(c_cc, A_ub=A_cc, b_ub=b_cc, A_eq=A_eq, b_eq=b_eq, bounds=[(0.0, None)] * 6, method="highs")
    assert rcc.success, f"Charnes-Cooper LP failed: {rcc.message}"
    assert float(np.max(A_cc @ rcc.x - b_cc)) <= 1e-11 and abs(float((A_eq @ rcc.x)[0]) - 1.0) <= 1e-11 and float(np.min(rcc.x)) >= -1e-11
    y_cc = np.maximum(-rcc.ineqlin.marginals, 0.0)
    lam_cc = float(rcc.eqlin.marginals[0])
    dual_feas_cc = float(np.min(A_cc.T @ y_cc - A_eq.T @ np.array([lam_cc]) + c_cc))
    duality_gap_cc = abs(float(c_cc @ rcc.x) - lam_cc)
    assert dual_feas_cc >= -1e-11, f"CC dual infeasible: {dual_feas_cc}"
    assert duality_gap_cc < 1e-11, f"CC duality gap: {duality_gap_cc}"

    w_cc = rcc.x[:5] / rcc.x[5]
    xC_max = -float(c_cc @ rcc.x)
    return float(res.x[1]) * 100.0, xC_max * 100.0, w_cc * 100.0, max(duality_gap_w, duality_gap_cc)

print("\n[3A] Exact LP Dual-Certified Carbon Ceilings — 20 Listed Baseline & Single-Perturbation Sets (all < 10.0 mol%):")
lp_c_cases = [
    ("1. PREM (ICB-only), LJ24 Fe 13.638, DC=0.00, T=6200",          dict(obs=PREM, rho_Fe_ic=13.6375, D_C=0.00, T_icb=6200.0)),
    ("2. PREM (ICB-only), LJ24 Fe 13.638, DC=0.25, T=6200",          dict(obs=PREM, rho_Fe_ic=13.6375, D_C=0.25, T_icb=6200.0)),
    ("3. PREM (9-press.), LJ24 Fe 13.638, DC=0.25, T=6200",          dict(obs=PREM, rho_Fe_ic=13.6375, D_C=0.25, T_icb=6200.0, all9=True)),
    ("4. PREM (ICB-only), LJ24 Fe 13.638, DC=0.25, T=5000 (Wilson)", dict(obs=PREM, rho_Fe_ic=13.6375, D_C=0.25, T_icb=5000.0)),
    ("5. PREM (ICB-only), Gan26 Fe 13.48, DC=0.25, T=6200",          dict(obs=PREM, rho_Fe_ic=13.4800, D_C=0.25, T_icb=6200.0)),
    ("6. PREM (9-press.), Gan26 Fe 13.48, DC=0.25, T=6200",          dict(obs=PREM, rho_Fe_ic=13.4800, D_C=0.25, T_icb=6200.0, all9=True)),
    ("7. PREM (ICB-only), Gan26 Fe 13.48, DC=0.25, T=5000 (Wilson)", dict(obs=PREM, rho_Fe_ic=13.4800, D_C=0.25, T_icb=5000.0)),
    ("8. PREM (ICB-only), Badro15 Fe 13.42, DC=0.25, T=6200",        dict(obs=PREM, rho_Fe_ic=13.4200, D_C=0.25, T_icb=6200.0)),
    ("9. PREM (ICB-only), Badro15 Fe 13.42, DC=0.25, T=5000",        dict(obs=PREM, rho_Fe_ic=13.4200, D_C=0.25, T_icb=5000.0)),
    ("10. PREM (ICB-only), LJ24 Fe, DC=0.50, T=6200",                dict(obs=PREM, rho_Fe_ic=13.6375, D_C=0.50, T_icb=6200.0)),
    ("11. PREM (ICB-only), LJ24 Fe, D_H=0.70 (Hirose21), T=6200",    dict(obs=PREM, rho_Fe_ic=13.6375, D_C=0.25, D_H=0.70)),
    ("12. PREM + Masters&Gubbins rho_IC=12.95 (+0.82), tol=1.5%",    dict(obs=PREM, rho_Fe_ic=13.6375, D_C=0.25, d_ic_rho_shift=0.175, tol_ic=0.015)),
    ("13. EPOC (ICB-only), LJ24 Fe 13.638, DC=0.25, T=6200",         dict(obs=EPOC, rho_Fe_ic=13.6375, D_C=0.25, T_icb=6200.0)),
    ("14. EPOC (ICB-only), Gan26 Fe 13.48, DC=0.25, T=6200",         dict(obs=EPOC, rho_Fe_ic=13.4800, D_C=0.25, T_icb=6200.0)),
    ("15. EPOC (ICB-only), Badro15 Fe 13.42, DC=0.25, T=6200",       dict(obs=EPOC, rho_Fe_ic=13.4200, D_C=0.25, T_icb=6200.0)),
    ("16. PREM + Cosmo S>=1.4 wt%, Gan26 Fe 13.48, DC=0.25, T=6200", dict(obs=PREM, rho_Fe_ic=13.4800, D_C=0.25, S_lo=0.014)),
    ("17. PREM + eut<=1.15 (+15% eutectic margin), LJ24 Fe, DC=0.25",dict(obs=PREM, rho_Fe_ic=13.6375, D_C=0.25, eut_rhs=1.15)),
    ("18. PREM + Ni=10 wt%, Gan26 Fe 13.48, DC=0.25, T=6200",        dict(obs=PREM, rho_Fe_ic=13.4800, D_C=0.25, ni_wt=10.0)),
    ("19. PREM + wide +/-2.16% non-ideal/EOS rho tol, LJ24 Fe",      dict(obs=PREM, rho_Fe_ic=13.6375, D_C=0.25, tol_oc=0.0216, tol_ic=0.0216)),
    ("20. EPOC + Badro15 Fe + nonlinear D_H(X_H) in [0.28, 0.70]",   dict(obs=EPOC, rho_Fe_ic=13.4200, D_C=0.25, D_H_env=(0.28, 0.70))),
]
for label, kw in lp_c_cases:
    wC_max, xC_max, w_opt, gap = solve_certified_lp_max_C(**kw)
    dT_req = W_INT + W_SLOPE * (xC_max / 100.0)
    print(f"  {label:62s} | max w_C={wC_max:4.2f}% | exact max x_C={xC_max:4.2f} mol% -> dT>={dT_req:5.0f} K | gap={gap:.1e}")
    assert xC_max < 10.0, f"Expected xC_max < 10 mol% for {label}, got {xC_max}"

# 3B. Explicit Combined-Relaxation & No-Eutectic Sensitivity Boundary Audit
print("\n[3B] Combined-Relaxation & No-Eutectic Boundary Audit (showing exact limits of Theorem 2):")
relax_defs = [
    ("Eut<=1.15", dict(eut_rhs=1.15)),
    ("DC=0.50",   dict(D_C=0.50)),
    ("Tol2.16%",  dict(tol_oc=0.0216, tol_ic=0.0216)),
    ("MG82",      dict(d_ic_rho_shift=0.175, tol_ic=0.015)),
]

def _merge_relax(base_kw, comb):
    kw = dict(base_kw)
    for _, d in comb:
        for k, v in d.items():
            if k == "tol_ic" and k in kw:
                kw[k] = max(kw[k], v)
            else:
                kw[k] = v
    return kw

print("  (i) All 16 subsets starting from Case 15 (EPOC, Badro15 Fe 13.42, DC=0.25, T=6200 K; base 9.66 mol%):")
c15_base = dict(obs=EPOC, rho_Fe_ic=13.4200, D_C=0.25, T_icb=6200.0)
c15_single_xC = []
for r in range(5):
    for comb in itertools.combinations(relax_defs, r):
        names = [nm for nm, _ in comb]
        lbl = "Case 15 (base)" if not names else "Case 15 + " + " + ".join(names)
        wC_m, xC_m, _, gap = solve_certified_lp_max_C(**_merge_relax(c15_base, comb))
        dT_req = W_INT + W_SLOPE * (xC_m / 100.0)
        print(f"    {lbl:50s} | max w_C={wC_m:4.2f}% | exact max x_C={xC_m:5.2f} mol% -> dT>={dT_req:5.0f} K | gap={gap:.1e}")
        if r == 1:
            c15_single_xC.append(xC_m)
        if names == ["Eut<=1.15", "DC=0.50", "Tol2.16%"]:
            assert abs(xC_m - 16.32) < 0.05
wC_mg116, xC_mg116, _, gap_mg116 = solve_certified_lp_max_C(obs=EPOC, rho_Fe_ic=13.4200, D_C=0.25, T_icb=6200.0, d_ic_rho_shift=0.175, tol_ic=0.0116)
print(f"    {'Case 15 + MG82 (nominal tol_ic=1.16%)':50s} | max w_C={wC_mg116:4.2f}% | exact max x_C={xC_mg116:5.2f} mol% -> dT>={W_INT+W_SLOPE*(xC_mg116/100.0):5.0f} K | gap={gap_mg116:.1e}")
assert 11.7 < xC_mg116 < 11.8 and min(c15_single_xC) > 12.0 and max(c15_single_xC) > 12.6

print("  (ii) Key single & combined relaxations from Case 5 (PREM Gan26 6200 K), Case 7 (PREM Gan26 5000 K), and Case 15@5000 K:")
for base_lbl, base_kw, show_r in [
    ("Case 5  (PREM Gan26 6200K)",  dict(obs=PREM, rho_Fe_ic=13.4800, D_C=0.25, T_icb=6200.0), [0, 1, 2, 3, 4]),
    ("Case 7  (PREM Gan26 5000K)",  dict(obs=PREM, rho_Fe_ic=13.4800, D_C=0.25, T_icb=5000.0), [0, 1, 3, 4]),
    ("Case 15b(EPOC Badro15 5000K)",dict(obs=EPOC, rho_Fe_ic=13.4200, D_C=0.25, T_icb=5000.0), [0, 1, 3, 4]),
]:
    for r in show_r:
        for comb in itertools.combinations(relax_defs, r):
            names = [nm for nm, _ in comb]
            if r == 3 and names != ["Eut<=1.15", "DC=0.50", "Tol2.16%"]:
                continue
            lbl = base_lbl if not names else base_lbl + " + " + "+".join(names)
            wC_m, xC_m, _, gap = solve_certified_lp_max_C(**_merge_relax(base_kw, comb))
            print(f"    {lbl:64s} | max w_C={wC_m:4.2f}% | max x_C={xC_m:5.2f} mol% | gap={gap:.1e}")

print("  (iii) Dropping the assumed linear eutectic limit completely (eut_rhs=None):")
for lbl, kw in [
    ("PREM (ICB-only), LJ24 Fe 13.638, DC=0.25, T=6200, NO eutectic",  dict(obs=PREM, rho_Fe_ic=13.6375, D_C=0.25, T_icb=6200.0, eut_rhs=None)),
    ("PREM (ICB-only), Gan26 Fe 13.48, DC=0.25, T=6200, NO eutectic",  dict(obs=PREM, rho_Fe_ic=13.4800, D_C=0.25, T_icb=6200.0, eut_rhs=None)),
    ("EPOC (ICB-only), Badro15 Fe 13.42, DC=0.25, T=6200, NO eutectic",dict(obs=EPOC, rho_Fe_ic=13.4200, D_C=0.25, T_icb=6200.0, eut_rhs=None)),
]:
    wC_m, xC_m, _, gap = solve_certified_lp_max_C(**kw)
    print(f"    {lbl:64s} | max w_C={wC_m:4.2f}% | max x_C={xC_m:5.2f} mol% | gap={gap:.1e}")
xC_bin_35 = (3.5 / MASSES7[2]) / (3.5 / MASSES7[2] + 96.5 / MASSES7[0]) * 100.0
wC_bin_152 = (0.152 * MASSES7[2]) / (0.152 * MASSES7[2] + 0.848 * MASSES7[0]) * 100.0
print(f"  Binary Fe-C eutectic reference: w_C=3.5 wt% <=> x_C={xC_bin_35:.2f} mol%; "
      f"x_C=15.2 mol% => w_C>={wC_bin_152:.3f} wt% (eut_min={wC_bin_152/3.5:.4f} > 1.0 => strictly infeasible under eut<=1.0)")

# 3C. Full-covariance PURE-SEISMIC profile-likelihood audit (ZERO artificial eutectic penalty!)
def profile_min_chi2_xC_pure(xC_target, idx, Cinv, obs=PREM, rho_Fe_ic=13.6375, T_mode="fixed6200",
                             ni_wt=5.0, D_C=0.25, D_H_mode="LJ24", S_max=0.077, d_ic_rho_shift=0.0,
                             nonideal_vp=0.0, eut_rhs=None, Mg_max=0.0):
    """
    Computes exact pure-seismic + ICB chi^2(x_C) with ZERO artificial penalty weight.
    When eut_rhs is specified, uses exact affine stick-breaking parameterization of the
    feasible simplex {p >= 0 : eut(p) <= eut_rhs} and returns (None, eut_min) if empty.
    """
    r = xC_target / (1.0 - xC_target)
    denom = (1.0 / MASSES7[2]) + (r / MASSES7[0])
    c0_wC = (r / MASSES7[0]) / denom
    d_p = (1.0 / MASSES7[[1, 3, 4, 5, 6]]) - (1.0 / MASSES7[0])
    grad_wC = (r / denom) * d_p

    def chi2_p(p):
        wH, wO, wSi, wS, wMg = p
        wC = c0_wC + float(grad_wC @ p)
        if wH + wC + wO + wSi + wS + wMg >= 0.45:
            return 1e9
        res, *_ = forward_batch([wH, wC, wO, wSi, wS], obs=obs, rho_Fe_ic=rho_Fe_ic, T_mode=T_mode,
                                ni_wt=ni_wt, D_C=D_C, D_H_mode=D_H_mode, d_ic_rho_shift=d_ic_rho_shift,
                                nonideal_vp=nonideal_vp, wMg=[wMg])
        rv = res[0, idx]
        return float(rv @ Cinv @ rv)

    if eut_rhs is None:
        bnds = [(0.0, 0.025), (0.0, 0.18), (0.0, 0.15), (0.0, S_max), (0.0, Mg_max)]
        best = np.inf
        for init in [[0.002, 0.0, 0.04, 0.0, Mg_max * 0.5],
                     [0.0, 0.03, 0.02, min(0.017, S_max), Mg_max],
                     [0.004, 0.0, 0.01, 0.0, 0.0]]:
            res = minimize(chi2_p, init, bounds=bnds, method="L-BFGS-B")
            if res.fun < best:
                best = res.fun
        return best, None

    e_vec = np.array([100.0 / EUT_WTPCT[0], 100.0 / EUT_WTPCT[2], 100.0 / EUT_WTPCT[3], 100.0 / EUT_WTPCT[4], 0.0])
    eut_0 = 100.0 * c0_wC / EUT_WTPCT[1]
    eut_g = e_vec + (100.0 / EUT_WTPCT[1]) * grad_wC
    slack = eut_rhs - eut_0
    if slack < -1e-12:
        return None, eut_0  # Strictly infeasible under assumed linear eutectic limit
    slack = max(0.0, slack)

    def p_from_u(u):
        p = np.zeros(5)
        if Mg_max > 0.0:
            mg_cap = Mg_max if eut_g[4] <= 0.0 else min(Mg_max, slack / eut_g[4])
            p[4] = u[4] * mg_cap
            rem = max(0.0, slack - eut_g[4] * p[4])
        else:
            rem = slack
        tot = u[0] * rem
        s0 = tot * u[1]
        r1 = tot - s0
        s1 = r1 * u[2]
        r2 = r1 - s1
        s2 = r2 * u[3]
        s3 = r2 - s2
        p[0] = s0 / eut_g[0]
        p[1] = s1 / eut_g[1]
        p[2] = s2 / eut_g[2]
        p[3] = min(s3 / eut_g[3], S_max)
        return p

    n_dim = 5 if Mg_max > 0.0 else 4
    bnds_u = [(0.0, 1.0)] * n_dim
    seeds = [
        [0.95, 0.25, 0.33, 0.50, 0.50][:n_dim],
        [0.99, 0.05, 0.05, 0.90, 0.99][:n_dim],
        [0.99, 0.01, 0.50, 0.90, 0.99][:n_dim],
        [0.99, 0.50, 0.01, 0.90, 0.01][:n_dim],
        [0.50, 0.01, 0.01, 0.95, 0.99][:n_dim],
    ]
    best_c2 = np.inf
    best_eut = None
    for s in seeds:
        res = minimize(lambda u: chi2_p(p_from_u(u)), s, bounds=bnds_u, method="L-BFGS-B", options={"ftol": 1e-13, "gtol": 1e-9})
        if res.fun < best_c2:
            best_c2 = res.fun
            p_opt = p_from_u(res.x)
            best_eut = eut_0 + float(eut_g @ p_opt)
            assert best_eut <= eut_rhs + 1e-10
    return best_c2, best_eut

print("\n[3C] Full-Covariance Pure-Seismic Profile-Likelihood Audit (ZERO penalty weight in chi2):")
prof_cases = [
    ("1. Verbatim LJ24 diag (PREM, r=0, no eut)",                 dict(r_depth=0.0),                         dict(obs=PREM)),
    ("2. Depth-corr r=0.50 (PREM, no eut)",                       dict(r_depth=0.50),                        dict(obs=PREM)),
    ("3. Depth-corr r=0.80 (PREM, no eut)",                       dict(r_depth=0.80),                        dict(obs=PREM)),
    ("4. Depth-corr r=0.95 (PREM, no eut)",                       dict(r_depth=0.95),                        dict(obs=PREM)),
    ("5. Inflated FPMD sys (sigVp=1.5%, sigR=0.8%, r=0.80)",      dict(r_depth=0.80, sig_sys_v=0.015, sig_sys_r=0.008), dict(obs=PREM)),
    ("6. Badro-style 2-pt (CMB+ICB+IC, r=0, no eut)",             dict(r_depth=0.0, two_point=True),         dict(obs=PREM)),
    ("7. EPOC depth-corr r=0.80 (no eut)",                        dict(r_depth=0.80),                        dict(obs=EPOC)),
    ("8. PREM Ni=10 wt% (r=0.80, no eut)",                        dict(r_depth=0.80),                        dict(obs=PREM, ni_wt=10.0)),
    ("9. PREM non-ideal Vp=-1.0% + Ni=10% + DC=0.50 (r=0.8)",     dict(r_depth=0.80),                        dict(obs=PREM, ni_wt=10.0, nonideal_vp=-0.01, D_C=0.50)),
    ("10. PREM self-consistent liquidus T_ICB(w) (r=0, no eut)",  dict(r_depth=0.0),                         dict(obs=PREM, T_mode="self_consistent")),
    ("11. PREM self-consistent liquidus T_ICB(w) (r=0.80, no eut)",dict(r_depth=0.80),                       dict(obs=PREM, T_mode="self_consistent")),
    ("12. PREM + linear eut<=1.0 (r=0.80, exact feasible)",       dict(r_depth=0.80),                        dict(obs=PREM, eut_rhs=1.0)),
    ("13. PREM + linear eut<=1.0 (r=1.00, exact feasible)",       dict(r_depth=1.00),                        dict(obs=PREM, eut_rhs=1.0)),
    ("14. PREM + eut<=1.0 + Gan26 Fe 13.48 (r=0.80)",             dict(r_depth=0.80),                        dict(obs=PREM, rho_Fe_ic=13.48, eut_rhs=1.0)),
    ("15. EPOC + linear eut<=1.0 (r=0.80, exact feasible)",       dict(r_depth=0.80),                        dict(obs=EPOC, eut_rhs=1.0)),
    ("16. PREM + relaxed eut<=1.15 (r=0.80)",                     dict(r_depth=0.80),                        dict(obs=PREM, eut_rhs=1.15)),
    ("17. PREM + eut<=1.15 + Gan26 Fe 13.48 (r=0.80)",            dict(r_depth=0.80),                        dict(obs=PREM, rho_Fe_ic=13.48, eut_rhs=1.15)),
    ("18. EPOC + eut<=1.15 + Badro15 + DC=0.50 + MG82 (r=0.80)",  dict(r_depth=0.80),                        dict(obs=EPOC, rho_Fe_ic=13.42, D_C=0.50, d_ic_rho_shift=0.175, eut_rhs=1.15)),
    ("19. Case 18 + inflated FPMD sys (sigVp=1.5%, sigR=0.8%)",   dict(r_depth=0.80, sig_sys_v=0.015, sig_sys_r=0.008), dict(obs=EPOC, rho_Fe_ic=13.42, D_C=0.50, d_ic_rho_shift=0.175, eut_rhs=1.15)),
    ("20. Non-canonical 6th elem Mg<=2% (PREM, r=0, no eut)",     dict(r_depth=0.0),                         dict(obs=PREM, Mg_max=0.02)),
    ("21. Non-canonical 6th elem Mg<=2% (EPOC, r=0, no eut)",     dict(r_depth=0.0),                         dict(obs=EPOC, Mg_max=0.02)),
    ("22. Non-canonical Mg<=2% + eut<=1.0 (PREM, r=0.80)",        dict(r_depth=0.80),                        dict(obs=PREM, Mg_max=0.02, eut_rhs=1.0)),
]
for label, ckw, mkw in prof_cases:
    idx, Ci = build_cov_inv(**ckw)
    c0, _ = profile_min_chi2_xC_pure(0.0, idx, Ci, **mkw)
    cols = []
    for xC in (0.10, 0.1107, 0.152):
        c_val, e_val = profile_min_chi2_xC_pure(xC, idx, Ci, **mkw)
        if c_val is None:
            cols.append(f"{xC*100:4.1f}%: INFEAS(eut>={e_val:.3f})")
        else:
            dc = c_val - c0
            cols.append(f"{xC*100:4.1f}%: +{dc:6.2f} ({math.sqrt(max(0.0, dc)):4.1f}s)")
    print(f"  {label:58s} | c0={c0:5.2f} | " + " | ".join(cols))


# =============================================================================
# 4. EXACT LP POLYTOPE BOUNDS (WITHOUT vs CONDITIONAL ON H/Si) & BAYESIAN MCMC
# =============================================================================
print("\n" + "=" * 88)
print("SECTION 4: JOINT 5-ELEMENT BOUNDS — WITHOUT H/Si vs CONDITIONAL ON HUANG ET AL. H/Si")
print("=" * 88)

def lp_bounds_all5(obs=PREM, rho_Fe_ic=13.4800, tol_r=0.0116, tol_ic=0.0116,
                   D_H=0.38, D_C=0.25, D_Si=1.0, D_S=0.75,
                   S_bounds=(0.0, 0.077), C_bounds=(0.0, 0.035), h_si_bounds=None):
    ni_r = 1.0018
    t_r = 1.0 - 0.0025
    A_list, b_list = [], []
    for k in range(9):
        v0 = 1.0 / RHO_OC6[k, 0]
        ak = (1.0 / RHO_OC6[k, 1:]) - v0
        A_list.extend([ak, -ak])
        b_list.extend([(ni_r * t_r) / (obs[k, 0] * (1.0 - tol_r)) - v0,
                       -((ni_r * t_r) / (obs[k, 0] * (1.0 + tol_r)) - v0)])
    rho_in = RHO_IN_LJ24[:6].copy(); rho_in[0] = rho_Fe_ic
    D = np.array([D_H, D_C, 0.0, D_Si, D_S])
    v0_ic = 1.0 / rho_in[0]
    a_ic = ((1.0 / rho_in[1:]) - v0_ic) * D
    A_list.extend([a_ic, -a_ic])
    b_list.extend([ni_r / (obs[9, 0] * (1.0 - tol_ic)) - v0_ic,
                   -(ni_r / (obs[9, 0] * (1.0 + tol_ic)) - v0_ic)])
    A_list.append(100.0 / EUT_WTPCT); b_list.append(1.0)
    if h_si_bounds is not None:
        r_lo, r_hi = h_si_bounds
        A_list.append(np.array([1.0, 0.0, 0.0, -r_hi * MH_OVER_MSI, 0.0])); b_list.append(0.0)
        A_list.append(np.array([-1.0, 0.0, 0.0, r_lo * MH_OVER_MSI, 0.0])); b_list.append(0.0)
    if C_bounds[0] > 0.0:
        A_list.append(np.array([0.0, -1.0, 0.0, 0.0, 0.0])); b_list.append(-C_bounds[0])
    A_list.append(np.array([0.0, 1.0, 0.0, 0.0, 0.0])); b_list.append(C_bounds[1])
    if S_bounds[0] > 0.0:
        A_list.append(np.array([0.0, 0.0, 0.0, 0.0, -1.0])); b_list.append(-S_bounds[0])
    A_list.append(np.array([0.0, 0.0, 0.0, 0.0, 1.0])); b_list.append(S_bounds[1])
    A_ub = np.array(A_list); b_ub = np.array(b_list)
    bnds = [(0.0, None)] * 5
    res_map = {}
    max_gap = 0.0
    for j, el in enumerate(["H", "C", "O", "Si", "S"]):
        c_min = np.zeros(5); c_min[j] = 1.0
        c_max = np.zeros(5); c_max[j] = -1.0
        rmin = linprog(c_min, A_ub=A_ub, b_ub=b_ub, bounds=bnds, method="highs")
        rmax = linprog(c_max, A_ub=A_ub, b_ub=b_ub, bounds=bnds, method="highs")
        assert rmin.success and rmax.success
        for c_vec, r_lp in [(c_min, rmin), (c_max, rmax)]:
            assert float(np.max(A_ub @ r_lp.x - b_ub)) <= 1e-11 and float(np.min(r_lp.x)) >= -1e-11
            y = np.maximum(-r_lp.ineqlin.marginals, 0.0)
            assert float(np.min(A_ub.T @ y + c_vec)) >= -1e-11
            gap = abs(float(c_vec @ r_lp.x) - float(-b_ub @ y))
            assert gap < 1e-11
            max_gap = max(max_gap, gap)
        res_map[el] = (rmin.fun * 100.0, -rmax.fun * 100.0)
    res_map["_max_gap"] = max_gap
    return res_map

print("\n[4A] Exact Deterministic LP Polytope Bounds (9-pressure rho +/-1.16% + IC rho + Eut <= 1):")
lp_regimes = [
    # Tier 0: Geophysical + Eutectic ONLY (NO H/Si, NO S/C)
    ("LP-0a: PREM (LJ24 Fe), Seis-rho + ICB + Eut only [NO H/Si, NO S/C]",            dict(obs=PREM, rho_Fe_ic=13.6375)),
    ("LP-0b: PREM (Gan26 Fe), Seis-rho + ICB + Eut only [NO H/Si, NO S/C]",           dict(obs=PREM, rho_Fe_ic=13.4800)),
    ("LP-0c: EPOC (Gan26 Fe), Seis-rho + ICB + Eut only [NO H/Si, NO S/C]",           dict(obs=EPOC, rho_Fe_ic=13.4800)),
    ("LP-0d: EPOC (LJ24 Fe), Seis-rho + ICB + Eut only [NO H/Si, NO S/C]",            dict(obs=EPOC, rho_Fe_ic=13.6375)),
    # Tier 1: + Cosmochemical S, C ONLY (NO Huang et al. H/Si!)
    ("LP-1a: PREM (LJ24 Fe) + S[1.1,2.3], C<=0.6 [NO H/Si]",                          dict(obs=PREM, rho_Fe_ic=13.6375, S_bounds=(0.011, 0.023), C_bounds=(0.0, 0.006))),
    ("LP-1b: PREM (Gan26 Fe) + S[1.1,2.3], C<=0.6 [NO H/Si]",                         dict(obs=PREM, rho_Fe_ic=13.4800, S_bounds=(0.011, 0.023), C_bounds=(0.0, 0.006))),
    ("LP-1c: EPOC (Gan26 Fe) + S[1.1,2.3], C<=0.6 [NO H/Si]",                         dict(obs=EPOC, rho_Fe_ic=13.4800, S_bounds=(0.011, 0.023), C_bounds=(0.0, 0.006))),
    ("LP-1d: EPOC (LJ24 Fe) + S[1.1,2.3], C<=0.6 [NO H/Si]",                          dict(obs=EPOC, rho_Fe_ic=13.6375, S_bounds=(0.011, 0.023), C_bounds=(0.0, 0.006))),
    # Tier 2: Conditional on Huang et al. (2026) H/Si [0.85,1.15] ONLY (no S/C)
    ("LP-2a: PREM (LJ24 Fe) + Cond. H/Si[0.85,1.15] (no S/C)",                        dict(obs=PREM, rho_Fe_ic=13.6375, h_si_bounds=(0.85, 1.15))),
    ("LP-2b: PREM (Gan26 Fe) + Cond. H/Si[0.85,1.15] (no S/C)",                       dict(obs=PREM, rho_Fe_ic=13.4800, h_si_bounds=(0.85, 1.15))),
    ("LP-2c: EPOC (LJ24 Fe) + Cond. H/Si[0.85,1.15] (no S/C)",                        dict(obs=EPOC, rho_Fe_ic=13.6375, h_si_bounds=(0.85, 1.15))),
    ("LP-2d: EPOC (Gan26 Fe) + Cond. H/Si[0.85,1.15] (no S/C)",                       dict(obs=EPOC, rho_Fe_ic=13.4800, h_si_bounds=(0.85, 1.15))),
    # Tier 3: Conditional on Huang et al. (2026) H/Si + Cosmochemical S, C
    ("LP-3 : PREM (Gan26 Fe) + Cond. H/Si[0.85,1.15] + S[1.1,2.3], C<=0.6",           dict(obs=PREM, rho_Fe_ic=13.4800, h_si_bounds=(0.85, 1.15), S_bounds=(0.011, 0.023), C_bounds=(0.0, 0.006))),
    ("LP-4 : EPOC (Gan26 Fe) + Cond. H/Si[0.85,1.15] + S[1.1,2.3], C<=0.6",           dict(obs=EPOC, rho_Fe_ic=13.4800, h_si_bounds=(0.85, 1.15), S_bounds=(0.011, 0.023), C_bounds=(0.0, 0.006))),
    ("LP-3L: PREM (LJ24 Fe) + Cond. H/Si[0.85,1.15] + S[1.1,2.3], C<=0.6",            dict(obs=PREM, rho_Fe_ic=13.6375, h_si_bounds=(0.85, 1.15), S_bounds=(0.011, 0.023), C_bounds=(0.0, 0.006))),
    ("LP-4L: EPOC (LJ24 Fe) + Cond. H/Si[0.85,1.15] + S[1.1,2.3], C<=0.6",            dict(obs=EPOC, rho_Fe_ic=13.6375, h_si_bounds=(0.85, 1.15), S_bounds=(0.011, 0.023), C_bounds=(0.0, 0.006))),
    ("LP-5 : PREM (Gan26 Fe) + Relaxed Cond. H/Si[0.5,2.0] + S[1.1,2.3], C<=0.6",     dict(obs=PREM, rho_Fe_ic=13.4800, h_si_bounds=(0.50, 2.00), S_bounds=(0.011, 0.023), C_bounds=(0.0, 0.006))),
    ("LP-5b: EPOC (Gan26 Fe) + Relaxed Cond. H/Si[0.5,2.0] + S[1.1,2.3], C<=0.6",     dict(obs=EPOC, rho_Fe_ic=13.4800, h_si_bounds=(0.50, 2.00), S_bounds=(0.011, 0.023), C_bounds=(0.0, 0.006))),
]
lp_results = {}
for label, kw in lp_regimes:
    rm = lp_bounds_all5(**kw)
    lp_results[label.split(":")[0].strip()] = rm
    parts = []
    for el in ["H", "C", "O", "Si", "S"]:
        lo, hi = rm[el]
        fmt = "{:.3f}" if el == "H" else "{:.2f}"
        parts.append(f"{el}=[{fmt.format(lo)},{fmt.format(hi)}]")
    print(f"  {label}")
    print(f"    " + " | ".join(parts) + f"  (H oceans: {rm['H'][0]*OCEANS_PER_WTPCT_H:.1f}-{rm['H'][1]*OCEANS_PER_WTPCT_H:.1f}; max dual gap={rm['_max_gap']:.1e})")

# Assertions verifying BOTH no-H/Si and conditional-on-H/Si LP behaviors
for key in ("LP-1a", "LP-1b", "LP-1c", "LP-1d"):
    assert lp_results[key]["H"][0] == 0.0 and 0.60 <= lp_results[key]["H"][1] <= 0.88
    assert lp_results[key]["O"][0] == 0.0
assert lp_results["LP-1b"]["Si"][0] < 0.07  # Si = 0.06 wt% allowed without H/Si
assert lp_results["LP-3"]["O"][0] > 0.30 and lp_results["LP-3"]["H"][1] < 0.21
assert lp_results["LP-4"]["O"][0] == 0.0 and lp_results["LP-4"]["H"][1] < 0.21

# Check D_H sensitivity of conditional LP-3 across the low-H Bragg-Williams (0.28) to Hirose21 (0.70) span
lp3_dh28 = lp_bounds_all5(obs=PREM, rho_Fe_ic=13.4800, D_H=0.28, h_si_bounds=(0.85, 1.15), S_bounds=(0.011, 0.023), C_bounds=(0.0, 0.006))
lp3_dh70 = lp_bounds_all5(obs=PREM, rho_Fe_ic=13.4800, D_H=0.70, h_si_bounds=(0.85, 1.15), S_bounds=(0.011, 0.023), C_bounds=(0.0, 0.006))
print(f"  LP-3 D_H sensitivity (Gan26 Fe, Cond. H/Si[0.85,1.15] + S,C): "
      f"D_H=0.28 -> H=[{lp3_dh28['H'][0]:.3f},{lp3_dh28['H'][1]:.3f}], O=[{lp3_dh28['O'][0]:.2f},{lp3_dh28['O'][1]:.2f}], Si=[{lp3_dh28['Si'][0]:.2f},{lp3_dh28['Si'][1]:.2f}] | "
      f"D_H=0.70 -> H=[{lp3_dh70['H'][0]:.3f},{lp3_dh70['H'][1]:.3f}], O=[{lp3_dh70['O'][0]:.2f},{lp3_dh70['O'][1]:.2f}], Si=[{lp3_dh70['Si'][0]:.2f},{lp3_dh70['Si'][1]:.2f}]")
assert lp3_dh28["H"][1] < 0.215 and lp3_dh70["H"][1] < 0.190 and lp3_dh28["O"][0] > 0.15

# 4B. Affine-invariant ensemble MCMC (Goodman & Weare stretch move)
def run_mcmc(log_prob_fn, init_center, n_walkers=40, n_steps=3200, burn=800, seed=42):
    rng = np.random.default_rng(seed)
    ndim = len(init_center)
    pos = np.zeros((n_walkers, ndim))
    lp = np.full(n_walkers, -np.inf)
    for k in range(n_walkers):
        for _ in range(5000):
            cand = np.maximum(init_center * (1.0 + rng.normal(0.0, 0.05, ndim)) + rng.normal(0.0, 1e-4, ndim), 1e-5)
            val = log_prob_fn(cand[None, :])[0]
            if np.isfinite(val):
                pos[k] = cand; lp[k] = val
                break
        if not np.isfinite(lp[k]):
            pos[k] = init_center; lp[k] = log_prob_fn(init_center[None, :])[0]
    a_s = 2.0
    chain = np.zeros((n_steps - burn, n_walkers, ndim))
    acc, tot = 0, 0
    half = n_walkers // 2
    for step in range(n_steps):
        for grp in (0, 1):
            ia = slice(0, half) if grp == 0 else slice(half, n_walkers)
            ib = slice(half, n_walkers) if grp == 0 else slice(0, half)
            xa, xb = pos[ia], pos[ib]
            partner = xb[rng.integers(0, half, size=half)]
            u = rng.random(half)
            z = ((a_s - 1.0) * u + 1.0)**2 / a_s
            prop = partner + z[:, None] * (xa - partner)
            lp_prop = log_prob_fn(prop)
            accept = np.log(rng.random(half)) < ((ndim - 1) * np.log(z) + (lp_prop - lp[ia]))
            pos[ia] = np.where(accept[:, None], prop, xa)
            lp[ia] = np.where(accept, lp_prop, lp[ia])
            acc += int(np.sum(accept)); tot += half
        if step >= burn:
            chain[step - burn] = pos
    groups = [chain[:, 10 * g:10 * (g + 1), :].reshape(-1, ndim) for g in range(4)]
    means = np.array([g.mean(axis=0) for g in groups])
    vars_ = np.array([g.var(axis=0, ddof=1) for g in groups])
    W_v = vars_.mean(axis=0)
    B_v = means.var(axis=0, ddof=1) * len(groups[0])
    rhat = np.sqrt(((len(groups[0]) - 1) / len(groups[0]) * W_v + B_v / len(groups[0])) / np.maximum(W_v, 1e-30))
    return chain.reshape(-1, ndim), acc / tot, rhat

def make_logprob(obs, Cinv, regime="M2a", rho_Fe_ic=13.4800, T_mode="fixed6200", T_mFe=TM_FE_330,
                 D_H_mode="LJ24", D_C=0.25, D_Si=1.0, ni_wt=5.0, d_ic_rho_shift=0.0,
                 nonideal_vp=0.0, nonideal_rho=0.0, prior_space="wt"):
    def log_prob(w):
        w = np.atleast_2d(w)
        N = w.shape[0]
        lp = np.zeros(N)
        ok = np.all(w >= 0.0, axis=1) & (np.sum(w, axis=1) < 0.35)
        eut = (w * 100.0) @ (1.0 / EUT_WTPCT)
        ok &= (eut <= 1.0)
        wH, wC, wO, wSi, wS = w[:, 0] * 100.0, w[:, 1] * 100.0, w[:, 2] * 100.0, w[:, 3] * 100.0, w[:, 4] * 100.0
        if prior_space == "at":
            wFe = 1.0 - np.sum(w, axis=1)
            inv_M = wFe / MASSES6[0] + w[:, 0] / MASSES6[1] + w[:, 1] / MASSES6[2] + w[:, 2] / MASSES6[3] + w[:, 3] / MASSES6[4] + w[:, 4] / MASSES6[5]
            lp += -6.0 * np.log(np.maximum(inv_M, 1e-12))
        if regime in ("M1", "M2a", "M2b", "M3"):
            ok &= (wS <= 2.4) & (wC <= 1.2)
            lp += -0.5 * ((wS - 1.7) / 0.3)**2 - 0.5 * ((wC - 0.2) / 0.2)**2
        if regime in ("M2a", "M3"):
            ok &= (wSi >= 0.5)
            ratio = np.where(wSi > 1e-6, (wH / wSi) / MH_OVER_MSI, 0.0)
            ok &= (ratio >= 0.5) & (ratio <= 1.5)
            lp += -0.5 * ((ratio - 1.0) / 0.15)**2
        elif regime == "M2b":
            ok &= (wSi >= 0.5) & (wH <= 0.61)
            ratio = np.where(wSi > 1e-6, (wH / wSi) / MH_OVER_MSI, 0.0)
            ok &= (ratio >= 0.5) & (ratio <= 2.0)

        out = np.full(N, -np.inf)
        if np.any(ok):
            res, _, _, _, Ticb, _ = forward_batch(
                w[ok], obs=obs, rho_Fe_ic=rho_Fe_ic, T_mode=T_mode, T_mFe=T_mFe,
                D_H_mode=D_H_mode, D_C=D_C, D_Si=D_Si, ni_wt=ni_wt,
                d_ic_rho_shift=d_ic_rho_shift, nonideal_vp=nonideal_vp, nonideal_rho=nonideal_rho
            )
            chi2 = np.einsum("ni,ij,nj->n", res, Cinv, res)
            lp_ok = lp[ok] - 0.5 * chi2
            lp_ok[Ticb <= 3500.0] = -np.inf
            out[ok] = lp_ok
        return out
    return log_prob

_, Cinv_00 = build_cov_inv(r_depth=0.0)
_, Cinv_50 = build_cov_inv(r_depth=0.50)
_, Cinv_08 = build_cov_inv(r_depth=0.80)
_, Cinv_95 = build_cov_inv(r_depth=0.95)

init_centers = {
    "M0":  np.array([0.0035, 0.0005, 0.006, 0.044, 0.002]),
    "M1":  np.array([0.0015, 0.0015, 0.018, 0.042, 0.016]),
    "M2a": np.array([0.0014, 0.0015, 0.020, 0.038, 0.016]),
    "M2b": np.array([0.0018, 0.0015, 0.018, 0.038, 0.016]),
    "M3":  np.array([0.0014, 0.0010, 0.024, 0.040, 0.014]),
}

# Preserve exact seeds 100..123 and 301..311 for the 33 core/perturbation models
mcmc_suite = [
    # Nested constraint progression (NO Huang et al. H/Si)
    ("M0-diag  PREM (LJ24 Fe, r=0.00, Seis+ICB+Eut)",    PREM, Cinv_00, "M0",  dict(rho_Fe_ic=13.6375), 100),
    ("M0-corr  PREM (LJ24 Fe, r=0.80, Seis+ICB+Eut)",    PREM, Cinv_08, "M0",  dict(rho_Fe_ic=13.6375), 101),
    ("M0-P-G   PREM (Gan26 Fe, r=0.80, Seis+ICB+Eut)",   PREM, Cinv_08, "M0",  dict(rho_Fe_ic=13.4800), 310),
    ("M0-E-G   EPOC (Gan26 Fe, r=0.80, Seis+ICB+Eut)",   EPOC, Cinv_08, "M0",  dict(rho_Fe_ic=13.4800), 311),
    # Balanced 2x2x2 (8-Model) Synthesis WITHOUT Huang et al. H/Si (+Cosmo S,C only; benchmark r=0.80)
    ("M1-P-LJ  PREM (LJ24 Fe, +S,C, NO H/Si)",           PREM, Cinv_08, "M1",  dict(rho_Fe_ic=13.6375), 102),
    ("M1-P-G   PREM (Gan26 Fe, +S,C, NO H/Si)",          PREM, Cinv_08, "M1",  dict(rho_Fe_ic=13.4800), 301),
    ("M1-E-LJ  EPOC (LJ24 Fe, +S,C, NO H/Si)",           EPOC, Cinv_08, "M1",  dict(rho_Fe_ic=13.6375), 302),
    ("M1-E-G   EPOC (Gan26 Fe, +S,C, NO H/Si)",          EPOC, Cinv_08, "M1",  dict(rho_Fe_ic=13.4800), 303),
    ("M1T-P-LJ PREM (LJ24 Fe, self-T, +S,C, NO H/Si)",   PREM, Cinv_08, "M1",  dict(rho_Fe_ic=13.6375, T_mode="self_consistent"), 304),
    ("M1T-P-G  PREM (Gan26 Fe, self-T, +S,C, NO H/Si)",  PREM, Cinv_08, "M1",  dict(rho_Fe_ic=13.4800, T_mode="self_consistent"), 305),
    ("M1T-E-LJ EPOC (LJ24 Fe, self-T, +S,C, NO H/Si)",   EPOC, Cinv_08, "M1",  dict(rho_Fe_ic=13.6375, T_mode="self_consistent"), 306),
    ("M1T-E-G  EPOC (Gan26 Fe, self-T, +S,C, NO H/Si)",  EPOC, Cinv_08, "M1",  dict(rho_Fe_ic=13.4800, T_mode="self_consistent"), 307),
    # Primary Conditional-on-Huang-H/Si 2x2x2 (8-Model) Synthesis (benchmark r=0.80)
    ("M2a-P-LJ PREM (LJ24 Fe, r=0.80, +Huang26)",        PREM, Cinv_08, "M2a", dict(rho_Fe_ic=13.6375), 103),
    ("M2a-P-G  PREM (Gan26 Fe 13.48, r=0.80, +Huang26)", PREM, Cinv_08, "M2a", dict(rho_Fe_ic=13.4800), 104),
    ("M2a-E-LJ EPOC (LJ24 Fe, r=0.80, +Huang26)",        EPOC, Cinv_08, "M2a", dict(rho_Fe_ic=13.6375), 105),
    ("M2a-E-G  EPOC (Gan26 Fe 13.48, r=0.80, +Huang26)", EPOC, Cinv_08, "M2a", dict(rho_Fe_ic=13.4800), 106),
    ("M3-P-LJ  PREM (+Self-consist Ticb, LJ24 Fe)",      PREM, Cinv_08, "M3",  dict(rho_Fe_ic=13.6375, T_mode="self_consistent"), 107),
    ("M3-P-G   PREM (+Self-consist Ticb, Gan26 Fe)",     PREM, Cinv_08, "M3",  dict(rho_Fe_ic=13.4800, T_mode="self_consistent"), 108),
    ("M3-E-LJ  EPOC (+Self-consist Ticb, LJ24 Fe)",      EPOC, Cinv_08, "M3",  dict(rho_Fe_ic=13.6375, T_mode="self_consistent"), 109),
    ("M3-E-G   EPOC (+Self-consist Ticb, Gan26 Fe)",     EPOC, Cinv_08, "M3",  dict(rho_Fe_ic=13.4800, T_mode="self_consistent"), 110),
    # Relaxed H/Si & structural sensitivity axes (13 perturbation models)
    ("M2b-P-G  PREM (Relaxed H/Si in [0.5,2.0])",        PREM, Cinv_08, "M2b", dict(rho_Fe_ic=13.4800), 111),
    ("S1-diag  M2a PREM diag (r=0, Gan26 Fe)",           PREM, Cinv_00, "M2a", dict(rho_Fe_ic=13.4800), 112),
    ("S2-atpr  M2a PREM atomic-frac prior (Gan26 Fe)",   PREM, Cinv_08, "M2a", dict(rho_Fe_ic=13.4800, prior_space="at"), 113),
    ("S3-Ni10  M2a PREM Ni=10 wt% (Gan26 Fe)",           PREM, Cinv_08, "M2a", dict(rho_Fe_ic=13.4800, ni_wt=10.0), 114),
    ("S4-DH56  M2a PREM D_H=0.56 (YS23, Gan26 Fe)",      PREM, Cinv_08, "M2a", dict(rho_Fe_ic=13.4800, D_H_mode=0.56), 115),
    ("S5-DH70  M2a PREM D_H=0.70 (H21, Gan26 Fe)",       PREM, Cinv_08, "M2a", dict(rho_Fe_ic=13.4800, D_H_mode=0.70), 116),
    ("S6-DSi08 M2a PREM D_Si=0.80 (Gan26 Fe)",           PREM, Cinv_08, "M2a", dict(rho_Fe_ic=13.4800, D_Si=0.80), 117),
    ("S7-DSi12 M2a PREM D_Si=1.20 (Gan26 Fe)",           PREM, Cinv_08, "M2a", dict(rho_Fe_ic=13.4800, D_Si=1.20), 118),
    ("S8-MG82  M2a PREM rho_IC=12.95 (+0.82 jump)",      PREM, Cinv_08, "M2a", dict(rho_Fe_ic=13.4800, d_ic_rho_shift=0.175), 119),
    ("S9-Vp-05 M2a PREM non-ideal Vp=-0.5%",             PREM, Cinv_08, "M2a", dict(rho_Fe_ic=13.4800, nonideal_vp=-0.005), 120),
    ("S10-TmLo M3  PREM Tm_Fe=6030 K (-200 K)",          PREM, Cinv_08, "M3",  dict(rho_Fe_ic=13.4800, T_mode="self_consistent", T_mFe=6030.0), 121),
    ("S11-TmHi M3  PREM Tm_Fe=6430 K (+200 K)",          PREM, Cinv_08, "M3",  dict(rho_Fe_ic=13.4800, T_mode="self_consistent", T_mFe=6430.0), 122),
    ("S12-r+05 M2a PREM non-ideal rho=+0.5%",            PREM, Cinv_08, "M2a", dict(rho_Fe_ic=13.4800, nonideal_rho=0.005), 123),
]

print(f"\n[4B] Bayesian MCMC Posteriors ({len(mcmc_suite)} core/perturbation models; Median [5th-95th pct], wt%) | All chains Rhat < 1.02:")
pool_no_hsi = {}
pool_core = {}
struct_stats = []
saved_chains = {}
max_rhat_all = 0.0
for label, obs, Ci, reg, kw, seed in mcmc_suite:
    lp_fn = make_logprob(obs, Ci, reg, **kw)
    samps, acc, rhat = run_mcmc(lp_fn, init_centers[reg], n_walkers=40, n_steps=3200, burn=800, seed=seed)
    assert rhat.max() < 1.02, f"Rhat too high ({rhat.max():.3f}) for {label}"
    max_rhat_all = max(max_rhat_all, float(rhat.max()))
    s = samps * 100.0
    q = np.percentile(s, [2.5, 5.0, 50.0, 95.0, 97.5], axis=0)
    tm_used = kw.get("T_mFe", TM_FE_330)
    Ticb = tm_used - s @ DEP_K_WTPCT
    Tcmb = Ticb * (obs[0, 0] / obs[8, 0])**1.5
    print(f"  {label:50s} (Rhat={rhat.max():.3f}): "
          f"H={q[2,0]:.3f}[{q[1,0]:.3f}-{q[3,0]:.3f}] | "
          f"C={q[2,1]:.2f}[{q[1,1]:.2f}-{q[3,1]:.2f}] | "
          f"O={q[2,2]:.2f}[{q[1,2]:.2f}-{q[3,2]:.2f}] | "
          f"Si={q[2,3]:.2f}[{q[1,3]:.2f}-{q[3,3]:.2f}] | "
          f"S={q[2,4]:.2f}[{q[1,4]:.2f}-{q[3,4]:.2f}] | "
          f"Ticb={np.median(Ticb):.0f}K (Tcmb={np.median(Tcmb):.0f}K)")
    short_key = label.split()[0]
    saved_chains[short_key] = (q, float(rhat.max()))
    if label.startswith(("M1-", "M1T-")):
        pool_no_hsi[short_key] = s
    if label.startswith(("M2a-", "M3-")):
        pool_core[short_key] = s
    if label.startswith(("M2a-", "M3-", "M2b-", "S")):
        struct_stats.append((short_key, q, np.percentile(Ticb, [5.0, 50.0, 95.0]), np.percentile(Tcmb, [5.0, 50.0, 95.0])))
    if label.startswith("M2a-P-G"):
        corr_M2a_PG = np.corrcoef(s.T)
    if label.startswith("M1-P-G"):
        corr_M1_PG = np.corrcoef(s.T)
print(f"  Max Gelman-Rubin Rhat across all {len(mcmc_suite)} core/perturbation models: {max_rhat_all:.4f}")

def _print_balanced_mixture(title, pool_dict, keys_p, keys_e, keys_g, keys_lj, keys_t, keys_f):
    mix = np.vstack(list(pool_dict.values()))
    q = np.percentile(mix, [2.5, 5.0, 50.0, 95.0, 97.5], axis=0)
    Ticb_m = TM_FE_330 - mix @ DEP_K_WTPCT
    _tcmb_parts = []
    for _k_m, _s_m in pool_dict.items():
        _obs_m = PREM if "-P-" in _k_m else EPOC
        _tcmb_parts.append((TM_FE_330 - _s_m @ DEP_K_WTPCT) * (_obs_m[0, 0] / _obs_m[8, 0])**1.5)
    Tcmb_m = np.concatenate(_tcmb_parts)
    w_fr = mix / 100.0
    W6_fr = np.concatenate([1.0 - np.sum(w_fr, axis=1, keepdims=True), w_fr], axis=1)
    n_at = W6_fr / MASSES6[None, :]
    xH_fr = n_at[:, 1] / np.sum(n_at, axis=1)
    DH_fr = 0.2823 * np.exp(0.4212 * xH_fr) + 0.001646 * np.exp(10.48 * xH_fr)
    ic_H, ic_C, ic_Si, ic_S = mix[:, 0] * DH_fr, mix[:, 1] * 0.25, mix[:, 3] * 1.0, mix[:, 4] * 0.75

    print(f"  {title}")
    for j, el in enumerate(["H", "C", "O", "Si", "S"]):
        fmt = "{:.3f}" if el == "H" else "{:.2f}"
        extra = f"  ({q[2,0]*OCEANS_PER_WTPCT_H:.1f} [{q[1,0]*OCEANS_PER_WTPCT_H:.1f}-{q[3,0]*OCEANS_PER_WTPCT_H:.1f}] oceans)" if el == "H" else ""
        print(f"    {el:2s}: {fmt.format(q[2,j])}  90% CI [{fmt.format(q[1,j])}, {fmt.format(q[3,j])}]  "
              f"95% CI [{fmt.format(q[0,j])}, {fmt.format(q[4,j])}] wt%{extra}")
    print(f"    Implied solid IC (nom. D): H={np.median(ic_H):.3f}[{np.percentile(ic_H,5):.3f}-{np.percentile(ic_H,95):.3f}], "
          f"C={np.median(ic_C):.2f}[{np.percentile(ic_C,5):.2f}-{np.percentile(ic_C,95):.2f}], "
          f"Si={np.median(ic_Si):.2f}[{np.percentile(ic_Si,5):.2f}-{np.percentile(ic_Si,95):.2f}], "
          f"S={np.median(ic_S):.2f}[{np.percentile(ic_S,5):.2f}-{np.percentile(ic_S,95):.2f}] wt%")
    print(f"    Liquidus T_ICB = {np.median(Ticb_m):.0f} [{np.percentile(Ticb_m,5):.0f}-{np.percentile(Ticb_m,95):.0f}] K | "
          f"T_CMB = {np.median(Tcmb_m):.0f} [{np.percentile(Tcmb_m,5):.0f}-{np.percentile(Tcmb_m,95):.0f}] K")

    meds = {k: np.median(v, axis=0) for k, v in pool_dict.items()}
    eff_seis = 0.25 * (sum(meds[k] for k in keys_p) - sum(meds[k] for k in keys_e))
    eff_fe   = 0.25 * (sum(meds[k] for k in keys_g) - sum(meds[k] for k in keys_lj))
    eff_temp = 0.25 * (sum(meds[k] for k in keys_t) - sum(meds[k] for k in keys_f))
    print("    Exact 2x2x2 Factorial Main Effects on Posterior Medians (wt%):")
    for ename, vec in [("PREM - EPOC (seismic reference)    ", eff_seis),
                       ("Gan26 - LJ24 (solid hcp-Fe density)", eff_fe),
                       ("Self-T - Fixed6200 (liquidus EOS)  ", eff_temp)]:
        print(f"      {ename}: dH={vec[0]:+.3f}, dC={vec[1]:+.2f}, dO={vec[2]:+.2f}, dSi={vec[3]:+.2f}, dS={vec[4]:+.2f}")
    return q

print("\n[4C] Side-by-Side Balanced 2x2x2 (8-Model) Bayesian Syntheses at Benchmark r_depth=0.80:")
q_no_hsi = _print_balanced_mixture(
    "(A) WITHOUT Huang et al. H/Si (M1 + M1T; Seis+ICB+Eut+Cosmo S,C only; r_depth=0.80 — see [4F] for r_depth sensitivity):",
    pool_no_hsi,
    ["M1-P-LJ", "M1-P-G", "M1T-P-LJ", "M1T-P-G"],
    ["M1-E-LJ", "M1-E-G", "M1T-E-LJ", "M1T-E-G"],
    ["M1-P-G",  "M1-E-G", "M1T-P-G",  "M1T-E-G"],
    ["M1-P-LJ", "M1-E-LJ","M1T-P-LJ", "M1T-E-LJ"],
    ["M1T-P-LJ","M1T-P-G","M1T-E-LJ", "M1T-E-G"],
    ["M1-P-LJ", "M1-P-G", "M1-E-LJ",  "M1-E-G"],
)
print()
q_core = _print_balanced_mixture(
    "(B) CONDITIONAL on Huang et al. H/Si = 1.0 +/- 0.15 (M2a + M3; Primary 8-Model Synthesis; robust across r_depth in [0, 0.95]):",
    pool_core,
    ["M2a-P-LJ", "M2a-P-G", "M3-P-LJ", "M3-P-G"],
    ["M2a-E-LJ", "M2a-E-G", "M3-E-LJ", "M3-E-G"],
    ["M2a-P-G",  "M2a-E-G", "M3-P-G",  "M3-E-G"],
    ["M2a-P-LJ", "M2a-E-LJ","M3-P-LJ", "M3-E-LJ"],
    ["M3-P-LJ",  "M3-P-G",  "M3-E-LJ", "M3-E-G"],
    ["M2a-P-LJ", "M2a-P-G", "M2a-E-LJ","M2a-E-G"],
)

# Strict Unbiased Union Envelope across all 21 conditional-on-H/Si structural models (8 primary + M2b + S1-S12)
all_q025 = np.array([st[1][0] for st in struct_stats])
all_q05  = np.array([st[1][1] for st in struct_stats])
all_q50  = np.array([st[1][2] for st in struct_stats])
all_q95  = np.array([st[1][3] for st in struct_stats])
all_q975 = np.array([st[1][4] for st in struct_stats])
all_Ticb = np.array([st[2] for st in struct_stats])
all_Tcmb = np.array([st[3] for st in struct_stats])

print(f"\n[4D] Conditional-on-H/Si Unbiased Structural Union Envelope across {len(struct_stats)} models (8 primary + M2b + S1-S12):")
for j, el in enumerate(["H", "C", "O", "Si", "S"]):
    fmt = "{:.3f}" if el == "H" else "{:.2f}"
    lo_m, hi_m = all_q50[:, j].min(), all_q50[:, j].max()
    lo_90, hi_90 = all_q05[:, j].min(), all_q95[:, j].max()
    lo_95, hi_95 = all_q025[:, j].min(), all_q975[:, j].max()
    extra = f"  ({lo_90*OCEANS_PER_WTPCT_H:.1f}-{hi_90*OCEANS_PER_WTPCT_H:.1f} oceans)" if el == "H" else ""
    print(f"    {el:2s}: medians [{fmt.format(lo_m)}, {fmt.format(hi_m)}] | "
          f"90% union [{fmt.format(lo_90)}, {fmt.format(hi_90)}] | "
          f"95% union [{fmt.format(lo_95)}, {fmt.format(hi_95)}] wt%{extra}")
print(f"    Liquidus T_ICB union (90%): [{all_Ticb[:,0].min():.0f}, {all_Ticb[:,2].max():.0f}] K | "
      f"T_CMB union (90%): [{all_Tcmb[:,0].min():.0f}, {all_Tcmb[:,2].max():.0f}] K")

print("\n[4E] Posterior Correlation Matrices Corr(w_i, w_j) — WITHOUT vs CONDITIONAL ON Huang26 H/Si (PREM, r=0.80, Gan26 Fe):")
els = ["H", "C", "O", "Si", "S"]
for cname, cmat in [("M1-P-G (WITHOUT H/Si)", corr_M1_PG), ("M2a-P-G (CONDITIONAL on H/Si)", corr_M2a_PG)]:
    print(f"  {cname}:")
    print("         " + "  ".join(f"{e:>6s}" for e in els))
    for i, ei in enumerate(els):
        print(f"    {ei:2s} : " + "  ".join(f"{cmat[i, j]:+6.3f}" for j in range(5)))

# 4F. Bayesian Posterior Covariance Sensitivity Sweep (r_depth in {0.00, 0.50, 0.80, 0.95} for PREM & EPOC, Gan26 Fe)
print("\n[4F] Bayesian MCMC Covariance Sensitivity Sweep across r_depth in {0.00, 0.50, 0.80, 0.95}")
print("     (Gan26 Fe 13.48 g/cm^3, BOTH PREM & EPOC; WITHOUT H/Si [M1] vs CONDITIONAL on Huang26 H/Si [M2a]):")
cov_map = {0.00: Cinv_00, 0.50: Cinv_50, 0.80: Cinv_08, 0.95: Cinv_95}
reuse_map = {
    ("M1",  "PREM", 0.80): "M1-P-G",
    ("M1",  "EPOC", 0.80): "M1-E-G",
    ("M2a", "PREM", 0.00): "S1-diag",
    ("M2a", "PREM", 0.80): "M2a-P-G",
    ("M2a", "EPOC", 0.80): "M2a-E-G",
}
sweep_seed = 401
bayes_r_medH = {}
max_rhat_4f = 0.0
for reg, reg_desc in [("M1", "WITHOUT H/Si (+S,C)"), ("M2a", "CONDITIONAL on Huang26 H/Si (+S,C)")]:
    print(f"  --- {reg} ({reg_desc}) ---")
    for obs_name, obs in [("PREM", PREM), ("EPOC", EPOC)]:
        h_meds = []
        for rd in [0.00, 0.50, 0.80, 0.95]:
            rkey = (reg, obs_name, rd)
            if rkey in reuse_map:
                q, rh = saved_chains[reuse_map[rkey]]
            else:
                lp_fn = make_logprob(obs, cov_map[rd], reg, rho_Fe_ic=13.4800)
                samps, _, rhat = run_mcmc(lp_fn, init_centers[reg], n_walkers=40, n_steps=3200, burn=800, seed=sweep_seed)
                sweep_seed += 1
                assert rhat.max() < 1.02, f"Rhat too high ({rhat.max():.3f}) for {rkey}"
                rh = float(rhat.max())
                q = np.percentile(samps * 100.0, [2.5, 5.0, 50.0, 95.0, 97.5], axis=0)
            max_rhat_4f = max(max_rhat_4f, rh)
            h_meds.append(float(q[2, 0]))
            print(f"    {reg:3s} {obs_name:4s} Gan26 r={rd:.2f} (Rhat={rh:.3f}): "
                  f"H={q[2,0]:.3f}[{q[1,0]:.3f}-{q[3,0]:.3f}] | "
                  f"O={q[2,2]:.2f}[{q[1,2]:.2f}-{q[3,2]:.2f}] | "
                  f"Si={q[2,3]:.2f}[{q[1,3]:.2f}-{q[3,3]:.2f}]")
        bayes_r_medH[(reg, obs_name)] = h_meds
print(f"  Max Gelman-Rubin Rhat across [4F] covariance sweep: {max_rhat_4f:.4f}")

# Assertions verifying sharp contrast in r_depth sensitivity:
# Without H/Si (M1): H median shifts >0.25 wt% across r_depth in [0, 0.95]
assert max(bayes_r_medH[("M1", "PREM")]) - min(bayes_r_medH[("M1", "PREM")]) > 0.35
assert max(bayes_r_medH[("M1", "EPOC")]) - min(bayes_r_medH[("M1", "EPOC")]) > 0.25
# Conditional on Huang26 H/Si (M2a): H median shifts <0.015 wt% across the entire r_depth in [0, 0.95]
assert max(bayes_r_medH[("M2a", "PREM")]) - min(bayes_r_medH[("M2a", "PREM")]) < 0.015
assert max(bayes_r_medH[("M2a", "EPOC")]) - min(bayes_r_medH[("M2a", "EPOC")]) < 0.015

# Final assertions verifying headline bounds & convergence
assert q_no_hsi[1, 0] < 0.015 and q_no_hsi[3, 0] > 0.25  # Without H/Si (r=0.80), H extends near 0 and >0.25 wt%
assert q_core[3, 0] < 0.20, f"Expected conditional primary 95th pct H < 0.20 wt%, got {q_core[3,0]:.3f}"
assert all_q95[:, 0].max() < 0.25, f"Expected conditional structural union 95th pct H < 0.25 wt%, got {all_q95[:,0].max():.3f}"
assert all_q95[:, 1].max() < 0.50, f"Expected conditional structural union 95th pct C < 0.50 wt%, got {all_q95[:,1].max():.3f}"

print("\n" + "=" * 88)
print(f"ALL ASSERTIONS AND DUAL CERTIFICATES PASSED. Elapsed: {time.time() - T_START:.1f} s")
print("=" * 88)
