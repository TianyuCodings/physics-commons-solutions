#!/usr/bin/env python3
"""
Self-contained numerical verification script for Physics Commons problem PC-000528:
"When initially hotter water begins freezing sooner."

Dependencies: Python 3 standard library, numpy, scipy ONLY. No network calls.
Reproduces every numerical result, statistical audit, PDE simulation, and theorem
assertion reported in SOLUTION.md (including corrected solute-depressed baselines
in Section 5C, full Regime A -> crossover -> Regime B Theorem 2 vs. Eq. (10)
discrepancy audit in Section 5B, and solute-compensated bath operating points).
"""

import math
import time
from itertools import combinations
import numpy as np
from scipy import integrate, optimize, sparse, stats
from scipy.sparse.linalg import splu
from scipy.special import gammaincc, gammaln

T_START_ALL = time.time()

# =============================================================================
# SHARED PUBLISHED WATER & THERMODYNAMIC CONSTANTS (ALL FROM OPENED SOURCES)
# =============================================================================
R_GAS = 8.314462618          # J/(mol K), SI / CODATA exact molar gas constant
T0_K = 273.15                # K (0 C)
P_ATM_PA = 101325.0          # Pa (1 atm standard atmospheric pressure)
M_W = 0.01801528             # kg/mol, molar mass of H2O
# IAPWS R10-06(2009) Table 6 (T_melt,p0=273.152519 K, p0=101325 Pa):
#   rho_ice = 916.721 kg/m^3, h_ice = -333.3549 kJ/kg, cp_ice = 2096.71 J/(kg K)
# NIST Chemistry WebBook (H2O IAPWS-95, 0.101325 MPa, 273.16 K -> 273.1525 K):
#   rho_liq = 999.844 kg/m^3, h_liq = +0.0716 kJ/kg, cp_liq = 4219.41 J/(kg K)
#   => Delta h_melt = 333.4265 kJ/kg => Delta H_fus = 6006.77 J/mol
RHO_L0 = 999.844             # kg/m^3, liquid water density at 0 C (NIST / Tanaka 2001)
RHO_I0 = 916.721             # kg/m^3, ice Ih density at normal melting point (IAPWS R10-06)
DH_FUS = 333426.5 * M_W      # 6006.77 J/mol, molar enthalpy of fusion (IAPWS R10-06 + NIST)
DCP_FUS = (4219.41 - 2096.71) * M_W  # 38.241 J/(mol K), liquid-ice molar heat capacity diff
SIGMA_SB = 5.670374419e-8    # W/(m^2 K^4), Stefan-Boltzmann constant
G_ACC = 9.80665              # m/s^2, standard gravity

K_F = R_GAS * T0_K**2 * M_W / DH_FUS                             # 1.86053 K kg/mol
ABS_DTM_DP = T0_K * M_W * (1.0 / RHO_I0 - 1.0 / RHO_L0) / DH_FUS # 7.4294e-8 K/Pa


def rho_water(T_C):
    """Liquid water density [kg/m^3], Tanaka et al. (2001) via EURAMET CG-19 v4.1 (2025), Eq. 2."""
    t = np.asarray(T_C, dtype=float)
    a1, a2, a3, a4, a5 = -3.983035, 301.797, 522528.9, 69.34881, 999.974950
    return a5 * (1.0 - ((t + a1)**2 * (t + a2)) / (a3 * (t + a4)))


def mu_water(T_C):
    """Dynamic viscosity [Pa s], Dehaoui, Issenmann & Caupin (2015) PNAS 112, 12020 (Table 1)."""
    T_K = np.maximum(np.asarray(T_C, dtype=float), -25.0) + T0_K
    return 1.3788e-4 * (T_K / 225.66 - 1.0)**(-1.6438)


def k_water(T_C):
    """Thermal conductivity [W/(m K)] of liquid water (agrees within 0.96% of NIST IAPWS-95, 0-85 C)."""
    t = np.asarray(T_C, dtype=float)
    return 0.5610 + 1.98e-3 * t - 7.8e-6 * t**2


def cp_water(T_C):
    """Isobaric specific heat capacity [J/(kg K)] (agrees within 0.10% of NIST IAPWS-95, 0-85 C)."""
    t = np.asarray(T_C, dtype=float)
    return 4217.6 - 2.66 * t + 0.0562 * t**2 - 4.75e-4 * t**3 + 1.85e-6 * t**4


# =============================================================================
# SECTION 1: THEOREM 1 (PURE-CONDUCTION + HISTORY-INDEPENDENT COX NO-GO) & COROLLARY 1B
# =============================================================================
def run_section_1():
    print("=" * 88)
    print("SECTION 1: THEOREM 1 (PURE-CONDUCTION + HISTORY-INDEPENDENT COX NO-GO) & COROLLARY 1B")
    print("=" * 88)

    # 1A. 1D radial quasilinear conduction PDE with real rho(T), cp(T), k(T) + Robin + Radiation BC
    def solve_1d_radial(T1_C, Tth_C=-6.5, R=0.01, h=15.0, eps=0.9, Nr=40, t_end=12000.0):
        dr = R / Nr
        r_face = np.arange(Nr + 1) * dr
        vol = np.pi * (r_face[1:]**2 - r_face[:-1]**2)

        def rhs(t, T):
            rho = rho_water(T)
            cp = cp_water(T)
            k = k_water(T)
            k_f = 2.0 * k[:-1] * k[1:] / (k[:-1] + k[1:])
            q_int = -k_f * (T[1:] - T[:-1]) / dr
            Tw = T[-1]
            q_out = h * (Tw - Tth_C) + eps * SIGMA_SB * ((Tw + T0_K)**4 - (Tth_C + T0_K)**4)
            F = np.zeros(Nr + 1)
            F[1:Nr] = 2.0 * np.pi * r_face[1:Nr] * q_int
            F[Nr] = 2.0 * np.pi * R * q_out
            return -(F[1:] - F[:-1]) / (vol * rho * cp)

        t_eval = np.linspace(0.0, t_end, 2401)
        sol = integrate.solve_ivp(rhs, [0.0, t_end], np.full(Nr, T1_C),
                                  method="BDF", t_eval=t_eval, rtol=1e-9, atol=1e-10)
        return sol.t, sol.y

    t, Tc_xt = solve_1d_radial(20.0, Tth_C=-6.5)
    _, Th_xt = solve_1d_radial(70.0, Tth_C=-6.5)
    min_dT = float(np.min(Th_xt - Tc_xt))
    assert min_dT > 0.0, f"Theorem 1 pointwise dominance violated: min_dT={min_dT}"

    # Wall nucleation survival with KF Set 2 (T*=360 K, N/tau=1e22 s^-1)
    Tstar, N_over_tau = 360.0, 1e22
    lam_inf = N_over_tau * np.exp(-Tstar / 6.5)

    def survival_stats(t_arr, Tw):
        lam = np.where(Tw < -1e-6, N_over_tau * np.exp(-Tstar / np.maximum(-Tw, 1e-6)), 0.0)
        Lam = integrate.cumulative_trapezoid(lam, t_arr, initial=0.0)
        S = np.exp(-Lam)
        mean_t = float(integrate.trapezoid(S, t_arr) + S[-1] / lam_inf)
        if Lam[-1] >= np.log(2.0):
            idx = int(np.searchsorted(Lam, np.log(2.0)))
            f = (np.log(2.0) - Lam[idx - 1]) / (Lam[idx] - Lam[idx - 1])
            med_t = float(t_arr[idx - 1] + f * (t_arr[idx] - t_arr[idx - 1]))
        else:
            med_t = float(t_arr[-1] + (np.log(2.0) - Lam[-1]) / lam_inf)
        return S, mean_t, med_t

    Sc, Ec, Medc = survival_stats(t, Tc_xt[-1])
    Sh, Eh, Medh = survival_stats(t, Th_xt[-1])
    min_dS = float(np.min(Sh - Sc))
    max_dS = float(np.max(Sh - Sc))
    dSh = Sh[:-1] - Sh[1:]
    Prev_1d = float(np.sum(dSh * 0.5 * (Sc[:-1] + Sc[1:])))
    assert min_dS >= -1e-15 and max_dS > 0.5
    assert Eh > Ec and Medh > Medc and Prev_1d < 0.5
    print(f"[1A] 1D Radial Quasilinear PDE (R=10mm, h=15, eps=0.9, Tth=-6.5C):")
    print(f"     min_{{r,t}}(T_h - T_c) = +{min_dT:.6f} K > 0 (strict pointwise dominance)")
    print(f"     min_t(S_h - S_c) = {min_dS:.2e}, max_t(S_h - S_c) = +{max_dS:.6f}")
    print(f"     E[tau_c] = {Ec:.1f} s, E[tau_h] = {Eh:.1f} s (diff = +{Eh-Ec:.1f} s)")
    print(f"     Med[tau_c] = {Medc:.1f} s, Med[tau_h] = {Medh:.1f} s, P_rev = {Prev_1d:.4f} < 0.5")

    # 1B. Corollary 1b: Finite-bath Metzler cooperative ODE
    def solve_finite_bath(T1_C, Tth_C=-6.5, kappa_v=0.0022, C_ratio=5.0, kappa_b=0.0020):
        def rhs(t, y):
            T, Tb = y
            return [-kappa_v * (T - Tb),
                    (kappa_v / C_ratio) * (T - Tb) - kappa_b * (Tb - Tth_C)]
        t_eval = np.linspace(0.0, 10000.0, 4001)
        sol = integrate.solve_ivp(rhs, [0.0, 10000.0], [T1_C, Tth_C],
                                  method="RK45", t_eval=t_eval, rtol=1e-10, atol=1e-11)
        return sol.t, sol.y[0], sol.y[1]

    tf, Tc_fb, Tbc_fb = solve_finite_bath(20.0, C_ratio=5.0)
    _,  Th_fb, Tbh_fb = solve_finite_bath(70.0, C_ratio=5.0)
    _,  Tc_inf, _     = solve_finite_bath(20.0, C_ratio=1e9)
    _,  Th_inf, _     = solve_finite_bath(70.0, C_ratio=1e9)
    assert np.all(Th_fb > Tc_fb) and np.all(Tbh_fb >= Tbc_fb - 1e-12)
    _, Ec_fb, _  = survival_stats(tf, Tc_fb)
    _, Eh_fb, _  = survival_stats(tf, Th_fb)
    _, Ec_inf, _ = survival_stats(tf, Tc_inf)
    _, Eh_inf, _ = survival_stats(tf, Th_inf)
    assert (Eh_fb - Ec_fb) > (Eh_inf - Ec_inf) > 0.0
    print(f"[1B] Finite-Bath Corollary (Metzler ODE, C_b/C_v=5, Tth=-6.5C):")
    print(f"     Peak bath warming: cool +{np.max(Tbc_fb+6.5):.2f} K vs hot +{np.max(Tbh_fb+6.5):.2f} K")
    print(f"     Infinite bath: E_c={Ec_inf:.1f}s, E_h={Eh_inf:.1f}s, delay=+{Eh_inf-Ec_inf:.1f}s")
    print(f"     Finite bath:   E_c={Ec_fb:.1f}s, E_h={Eh_fb:.1f}s, delay=+{Eh_fb-Ec_fb:.1f}s (STRICTLY MORE ANTI-MPEMBA)")


# =============================================================================
# SECTION 2: KLIMOV & FINKELSTEIN (MOLECULES 2026) RAW DATA & EQ. (10) AUDIT
# =============================================================================
KF_TABLE_1A = [
    # (Tth_C, d0_s, d0_sd, cool_onsets_s, hot_onsets_s, printed_hw, printed_pct)
    (-6.3, 456,  98, [3453,  4686, 14673, 21120], [4562,  5980,  6412,  6658],  9, 56),
    (-6.9, 353,  43, [2959,  3243, 17139, 17262], [3576, 10604, 10974, 11985],  8, 50),
    (-6.9, 356, 123, [3453,  3699,  3835,  3946], [3206,  3576,  4229, 12330],  7, 56),  # typo: 7/16=43.75% printed as 56%
    (-6.0, 400,  43, [4720,  4914,  5920,  9671], [5766,  6577,  6693, 18460],  4, 25),
    (-6.2, 520,  33, [4345,  5119,  5378,  5463], [5334,  6409,  7012, 10046],  2, 12),
    (-6.5, 364, 103, [6240, 14459, 17170, 22676], [5725,  6155,  8522, 40535], 11, 69),
    (-6.7, 309, 178, [4210,  6532,  8261, 53906], [4913,  6661,  9759, 50096],  7, 44),
    (-7.2, 399,  76, [7827,  8128,  8300,  8343], [8171,  8472,  8601,  9634],  2, 12),
]

KF_TABLE_1B = [
    (-8.6,  532, 58, [1922, 2010, 2064, 2242], [2411, 2463, 2644, 2778], 0,  0),
    (-8.7,  398, 28, [1716, 1828, 1840, 1942], [2221, 2332, 2410, 2901], 0,  0),
    (-12.0, 432, 24, [1276, 1341, 1420, 1444], [1516, 1618, 1685, 1784], 0,  0),
    (-8.7,  400, 33, [1397, 1397, 1441, 1441], [1527, 1613, 1914, 1957], 0,  0),
    (-8.7,  520, 73, [2135, 2177, 2221, 2264], [2393, 2522, 2737, 3168], 0,  0),
    (-9.2,  510, 29, [1433, 1476, 1543, 1606], [1735, 1822, 1864, 1950], 0,  0),
    (-9.2,  314, 53, [1849, 1852, 2011, 2107], [1853, 2017, 2407, 2493], 3, 19),
    (-9.4,  482, 17, [1624, 1667, 1797, 1926], [1883, 1969, 2443, 2486], 1,  6),
    (-9.9,  420, 23, [1892, 1935, 2063, 2150], [1978, 2193, 2450, 2536], 2, 12),
    (-10.2, 455, 39, [1453, 1495, 1495, 1581], [1624, 1667, 1753, 1968], 0,  0),
    (-10.2, 564, 53, [1666, 1709, 1709, 1709], [1924, 1924, 2059, 2183], 0,  0),
]

# Calibrated 3D heterogeneous CNT constant matching KF Set 2 T_fr_crit = -6.34 C
B3D_CAL = (360.0 / 6.34) * (T0_K - 6.34) * (6.34**2)


def exact_eq10_shifted(T1_C, Tth_C, dT_inf=0.0, dT_trans=0.0, tau_reabs=np.inf,
                       kappa=0.0022, Tstar=360.0, N_over_tau=1e22,
                       model="2d", B3d=B3D_CAL):
    """
    High-precision numerical integration of Klimov & Finkelstein (2026) Eqs. (8)-(10)
    with explicit solute/pressure nucleation-temperature shift relative to pure water at 0 C:
        dT_nuc(t) = dT_inf + dT_trans                    if tau_reabs = inf (Protocol I / static)
        dT_nuc(t) = dT_inf + dT_trans * exp(-t/tau_reabs) if tau_reabs < inf (Protocol II transient)
    Supercooling is u(t) = dT_nuc(t) - T(t). Uses 2-point Gauss-Legendre quadrature on an
    adaptive grid plus exact analytical exponential tail past t_end.
    """
    def T_of_t(t):
        return Tth_C + (T1_C - Tth_C) * np.exp(-kappa * t)

    def dT_nuc(t):
        if np.isinf(tau_reabs):
            return dT_inf + dT_trans
        return dT_inf + dT_trans * np.exp(-t / tau_reabs)

    def supercool(t):
        return dT_nuc(t) - T_of_t(t)

    t_hi = max(25.0 / kappa, 100.0)
    while supercool(t_hi) <= 0.0:
        t_hi *= 2.0
    t_start = optimize.brentq(supercool, 0.0, t_hi, xtol=1e-11)

    def log_lam(u):
        if u <= 1e-9:
            return -1e300
        if model == "2d":
            return np.log(N_over_tau) - Tstar / u
        return np.log(N_over_tau) - B3d / ((T0_K - u) * u * u)

    def lam(t):
        lr = log_lam(supercool(t))
        return 0.0 if lr < -700.0 else np.exp(lr)

    dT_asymp = (dT_inf + dT_trans) if np.isinf(tau_reabs) else dT_inf
    u_inf = dT_asymp - Tth_C
    lam_inf = np.exp(log_lam(u_inf))
    tau_inf = 1.0 / lam_inf

    if lam_inf > 2.0 * kappa and np.isinf(tau_reabs):
        def meq(u):
            dlog = (Tstar / (u * u)) if model == "2d" else (B3d * (2 * T0_K - 3 * u) / ((T0_K - u)**2 * u**3))
            return log_lam(u) - np.log(kappa * (u_inf - u) * dlog)
        u_m = optimize.brentq(meq, 1e-4 * u_inf, u_inf * (1.0 - 1e-14), xtol=1e-14)
        t_m = (1.0 / kappa) * np.log((T1_C - Tth_C) / (u_inf - u_m))
        w = min(1.0 / max(np.exp(log_lam(u_m)), 1e-30), 2.0 / kappa)
        t_end = min(t_m + 35.0 * w + 5.0 / kappa, t_start + 28.0 / kappa)
        pts = np.unique(np.concatenate([
            np.linspace(t_start, max(t_start, t_m - 15.0 * w), 500),
            np.linspace(max(t_start, t_m - 15.0 * w), t_end, 4500),
        ]))
        T_mode = -u_m + dT_asymp
    else:
        t_trans = t_start + 26.0 / kappa
        if not np.isinf(tau_reabs):
            t_trans = max(t_trans, 15.0 * tau_reabs)
        t_end = min(t_trans, t_start + 300000.0)
        pts = np.unique(np.concatenate([
            np.linspace(t_start, min(t_end, t_start + 5000.0), 3000),
            np.linspace(min(t_end, t_start + 5000.0), t_end, 3500),
        ]))
        T_mode = Tth_C

    dt = np.diff(pts)
    g1 = 0.5 - 0.5 / np.sqrt(3.0)
    g2 = 0.5 + 0.5 / np.sqrt(3.0)
    l1 = np.array([lam(x) for x in pts[:-1] + g1 * dt])
    l2 = np.array([lam(x) for x in pts[:-1] + g2 * dt])
    dL = 0.5 * dt * (l1 + l2)
    L = np.concatenate([[0.0], np.cumsum(dL)])
    S = np.exp(-L)
    S_a, S_b = S[:-1], S[1:]
    mean_after = float(np.sum(np.where(dL > 1e-7, dt * (S_a - S_b) / np.where(dL > 1e-7, dL, 1.0),
                                       0.5 * dt * (S_a + S_b))) + S[-1] * tau_inf)
    mean_t = t_start + mean_after
    s_pts = pts - t_start
    m2_after = float(2.0 * np.sum(0.5 * dt * (s_pts[:-1] * S_a + s_pts[1:] * S_b))
                     + 2.0 * S[-1] * (s_pts[-1] * tau_inf + tau_inf**2))
    sd_t = float(np.sqrt(max(0.0, m2_after - mean_after**2)))
    if L[-1] >= np.log(2.0):
        idx = int(np.searchsorted(L, np.log(2.0)))
        f = (np.log(2.0) - L[idx - 1]) / (L[idx] - L[idx - 1])
        med_t = float(pts[idx - 1] + f * (pts[idx] - pts[idx - 1]))
    else:
        med_t = float(pts[-1] + (np.log(2.0) - L[-1]) * tau_inf)

    return {
        "t_start": t_start, "mean": mean_t, "med": med_t, "sd": sd_t,
        "T_mode": T_mode, "pts": pts, "L": L, "S": S, "lam_inf": lam_inf,
    }


def exact_Prev(rh, rc):
    """Exact pairwise reversal probability P(tau_h < tau_c) = int_0^inf S_c(t) d(-S_h(t)) on union grid."""
    t_end = max(rh["pts"][-1], rc["pts"][-1])

    def L_eval(r, t_arr):
        out = np.zeros_like(t_arr, dtype=float)
        m1 = (t_arr > r["t_start"]) & (t_arr <= r["pts"][-1])
        m2 = t_arr > r["pts"][-1]
        out[m1] = np.interp(t_arr[m1], r["pts"], r["L"])
        out[m2] = r["L"][-1] + (t_arr[m2] - r["pts"][-1]) * r["lam_inf"]
        return out

    grid = np.unique(np.concatenate([rh["pts"], rc["pts"], [t_end]]))
    Lh = L_eval(rh, grid)
    Lc = L_eval(rc, grid)
    Sh = np.exp(-np.minimum(Lh, 700.0))
    Sc = np.exp(-np.minimum(Lc, 700.0))
    dSh = Sh[:-1] - Sh[1:]
    p = float(np.sum(dSh * 0.5 * (Sc[:-1] + Sc[1:])))
    if Sh[-1] > 1e-16 and Sc[-1] > 1e-16:
        p += Sh[-1] * Sc[-1] * (rh["lam_inf"] / (rh["lam_inf"] + rc["lam_inf"]))
    return p


def kf_two_stage(T1_C, Tth_C, kappa=0.0022, Tstar=360.0, N_over_tau=1e22):
    """Klimov & Finkelstein (2026) Eqs. (11)-(15) two-stage approximation."""
    dT_th = -Tth_C
    def eq12(u):
        return np.log((u * u) / (Tstar * (dT_th - u))) - (np.log(kappa / N_over_tau) + Tstar / u)
    u_fr = optimize.brentq(eq12, 1e-4 * dT_th, dT_th * (1.0 - 1e-14), xtol=1e-14)
    tc = (1.0 / kappa) * np.log((T1_C - Tth_C) / (dT_th - u_fr))
    tf = (1.0 / N_over_tau) * np.exp(Tstar / u_fr)
    return {"T_fr": -u_fr, "tc": tc, "tf": tf, "mean": tc + tf, "sd": tf}


def exact_stratified_perm_pvalue(rows, subtract_d0=False):
    """Exact stratified permutation distribution of total hot<cool pairwise wins across runs."""
    pmf = {0: 1.0}
    obs = 0
    for _, d0, _, c, h, _, _ in rows:
        c_arr = np.array(c, dtype=float)
        h_arr = np.array(h, dtype=float) - (d0 if subtract_d0 else 0.0)
        obs += int(np.sum(h_arr[:, None] < c_arr[None, :]))
        pooled = np.concatenate([c_arr, h_arr])
        run_counts = {}
        for h_idx in combinations(range(8), 4):
            h_set = set(h_idx)
            hs = pooled[list(h_idx)]
            cs = pooled[[j for j in range(8) if j not in h_set]]
            u = int(np.sum(hs[:, None] < cs[None, :]))
            run_counts[u] = run_counts.get(u, 0.0) + 1.0 / 70.0
        new_pmf = {}
        for k1, v1 in pmf.items():
            for k2, v2 in run_counts.items():
                new_pmf[k1 + k2] = new_pmf.get(k1 + k2, 0.0) + v1 * v2
        pmf = new_pmf
    p_le = sum(v for k, v in pmf.items() if k <= obs)
    p_ge = sum(v for k, v in pmf.items() if k >= obs)
    return obs, p_le, p_ge


def run_section_2():
    print("\n" + "=" * 88)
    print("SECTION 2: KLIMOV & FINKELSTEIN (MOLECULES 2026) RAW-DATA & EQ. (10) AUDIT")
    print("=" * 88)

    # 2A. Exact Table 1(a) audit
    hw_1a, p_le_1a, _ = exact_stratified_perm_pvalue(KF_TABLE_1A, subtract_d0=False)
    hw_1a_lag, p_le_1a_l, _ = exact_stratified_perm_pvalue(KF_TABLE_1A, subtract_d0=True)
    dmeans_1a = np.array([np.mean(r[4]) - np.mean(r[3]) for r in KF_TABLE_1A])
    dmeds_1a  = np.array([np.median(r[4]) - np.median(r[3]) for r in KF_TABLE_1A])
    row3_hw = int(np.sum(np.array(KF_TABLE_1A[2][4])[:, None] < np.array(KF_TABLE_1A[2][3])[None, :]))
    mean_printed_pct = np.mean([r[6] for r in KF_TABLE_1A])
    assert hw_1a == 50 and row3_hw == 7 and abs(mean_printed_pct - 40.5) < 1e-9
    assert hw_1a_lag == 62 and int(np.sum(dmeans_1a < 0)) == 3 and int(np.sum(dmeds_1a < 0)) == 2
    print(f"[2A] Table 1(a) (8 runs, 128 pairs, Tth >= -7.2 C):")
    print(f"     Exact hot<cool: {hw_1a}/128 = {100*hw_1a/128:.2f}% (row 3: {row3_hw}/16 = 43.75%, printed 56% -> prose avg {mean_printed_pct:.1f}% ~ 41%)")
    print(f"     Exact stratified perm p(<=50) = {p_le_1a:.4f}; lag-subtracted (h-d0)<c: {hw_1a_lag}/128 = {100*hw_1a_lag/128:.2f}% (p={p_le_1a_l:.4f})")
    print(f"     Run means (h-c): mean={dmeans_1a.mean():+.1f}s, med={np.median(dmeans_1a):+.1f}s, #neg=3/8 (Wilcoxon p={stats.wilcoxon(dmeans_1a).pvalue:.4f})")
    print(f"     Run medians (h-c): mean={dmeds_1a.mean():+.1f}s, med={np.median(dmeds_1a):+.1f}s, #neg=2/8 (Wilcoxon p={stats.wilcoxon(dmeds_1a).pvalue:.4f})")

    # 2B. Exact Table 1(b) audit + two unreported anomalies
    hw_1b, p_le_1b, _ = exact_stratified_perm_pvalue(KF_TABLE_1B, subtract_d0=False)
    hw_1b_lag, _, p_ge_1b_l = exact_stratified_perm_pvalue(KF_TABLE_1B, subtract_d0=True)
    Tths_1b   = np.array([r[0] for r in KF_TABLE_1B])
    d0s_1b    = np.array([r[1] for r in KF_TABLE_1B], dtype=float)
    dmeans_1b = np.array([np.mean(r[4]) - np.mean(r[3]) for r in KF_TABLE_1B])
    dmeds_1b  = np.array([np.median(r[4]) - np.median(r[3]) for r in KF_TABLE_1B])
    def_m_1b  = dmeans_1b - d0s_1b
    def_md_1b = dmeds_1b - d0s_1b
    sdc_1b    = np.array([np.std(r[3], ddof=1) for r in KF_TABLE_1B])
    sdh_1b    = np.array([np.std(r[4], ddof=1) for r in KF_TABLE_1B])
    p_def_m   = stats.wilcoxon(def_m_1b).pvalue
    p_def_md  = stats.wilcoxon(def_md_1b).pvalue
    rho_def, p_rho_def = stats.spearmanr(Tths_1b, def_m_1b)
    p_sd_sign = stats.binomtest(int(np.sum(sdh_1b > sdc_1b)), len(KF_TABLE_1B), 0.5).pvalue
    p_sd_wilc = stats.wilcoxon(sdh_1b - sdc_1b).pvalue

    assert hw_1b == 6 and hw_1b_lag == 116
    assert int(np.sum(dmeans_1b < 0)) == 0 and int(np.sum(dmeds_1b < 0)) == 0
    assert int(np.sum(def_m_1b < 0)) == 10 and int(np.sum(def_md_1b < 0)) == 10
    assert int(np.sum(sdh_1b > sdc_1b)) == 11
    assert p_ge_1b_l < 0.005 and p_rho_def < 0.005 and p_sd_sign < 0.001
    print(f"[2B] Table 1(b) (11 runs, 176 pairs, Tth < -8 C):")
    print(f"     Exact hot<cool: {hw_1b}/176 = {100*hw_1b/176:.2f}% (cool<hot: 170/176 = 96.59%, perm p = {p_le_1b:.3e})")
    print(f"     Run means (h-c): mean={dmeans_1b.mean():+.1f}s, med={np.median(dmeans_1b):+.1f}s, #neg=0/11")
    print(f"     UNREPORTED ANOMALY 1 (Sub-d0 lag deficit vs autonomous invariance E[tau_h-tau_c]=d0):")
    print(f"       mean(dMean-d0)={def_m_1b.mean():+.1f}s (med {np.median(def_m_1b):+.1f}s), 10/11 neg, Wilcoxon p={p_def_m:.4f}")
    print(f"       mean(dMed-d0) ={def_md_1b.mean():+.1f}s (med {np.median(def_md_1b):+.1f}s), 10/11 neg, Wilcoxon p={p_def_md:.4f}")
    print(f"       Lag-subtracted (h-d0)<c: {hw_1b_lag}/176 = {100*hw_1b_lag/176:.2f}%, exact perm p={p_ge_1b_l:.5f}")
    print(f"       Spearman(Tth, dMean-d0): rho={rho_def:+.3f}, p={p_rho_def:.4f} (coldest 3 runs: -151.5, -208.0, -239.8 s)")
    print(f"     UNREPORTED ANOMALY 2 (Hot-vial variance inflation):")
    print(f"       mean SD_c={sdc_1b.mean():.1f}s, mean SD_h={sdh_1b.mean():.1f}s, ratio={sdh_1b.mean()/sdc_1b.mean():.2f}x, 11/11 runs (p={p_sd_sign:.4e}, Wilc p={p_sd_wilc:.4e})")
    Q_sens_4hot = 4.0 * 1.6e-3 * 4184.0 * 70.0
    Q_lat_4cool = 4.0 * 1.6e-3 * (DH_FUS / M_W)
    print(f"     KF Sec. 4 thermal budget (4x1.6g): Q_sens(70->0C)={Q_sens_4hot:.0f} J, Q_lat(4 cool freezing)={Q_lat_4cool:.0f} J")

    # 2C. Exact Eq. (10) vs Two-Stage Eqs. (11)-(15)
    print(f"[2C] Exact Eq. (10) vs Two-Stage Eqs. (11)-(15) (T_cool=+20 C, T_hot=+70 C):")
    max_err_E_s1, max_sd_rat_s1 = 0.0, 0.0
    for label, kappa, Tstar in [("Set 1 (T*=400, k=0.0020)", 0.0020, 400.0),
                                ("Set 2 (T*=360, k=0.0022)", 0.0022, 360.0)]:
        print(f"     {label}:")
        for Tth in [-6.0, -6.3, -6.5, -6.9, -7.2, -8.7, -12.0]:
            rc = exact_eq10_shifted(20.0, Tth, 0.0, 0.0, np.inf, kappa, Tstar)
            rh = exact_eq10_shifted(70.0, Tth, 0.0, 0.0, np.inf, kappa, Tstar)
            ts = kf_two_stage(20.0, Tth, kappa, Tstar)
            prev = exact_Prev(rh, rc)
            err_E = 100.0 * (ts["mean"] - rc["mean"]) / rc["mean"]
            sd_rat = ts["sd"] / rc["sd"]
            assert rh["mean"] > rc["mean"] and rh["med"] > rc["med"] and prev < 0.5
            if Tstar == 400.0:
                max_err_E_s1 = max(max_err_E_s1, err_E)
                max_sd_rat_s1 = max(max_sd_rat_s1, sd_rat)
            print(f"       Tth={Tth:5.1f}C: E_c(10)={rc['mean']:9.1f}s (2st {err_E:+5.1f}%), SD_c(10)={rc['sd']:9.1f}s (2st/10={sd_rat:.2f}), Med_c={rc['med']:9.1f}s, P_rev={prev:.4f}")
    assert max_err_E_s1 > 20.0 and max_sd_rat_s1 > 1.30

    # 2D. Exact finite-n false-positive probabilities under null (Exp Regime A)
    print(f"[2D] Finite-n Null False-Positive Probabilities (Exp Regime A, exact Gamma-diff + MC):")
    rng = np.random.default_rng(5282026)
    for u in [0.05, 0.10, 0.20, 0.50]:
        p1 = 0.5 * np.exp(-u)
        vals_m = []
        for n in [4, 8, 20, 50]:
            z = n * u
            val, _ = integrate.quad(lambda y: np.exp((n - 1) * np.log(y) - y - gammaln(n)) * gammaincc(n, y + z),
                                    0.0, np.inf, epsabs=1e-12, epsrel=1e-10)
            vals_m.append(val)
        x = rng.exponential(1.0, size=(200000, 4))
        y = rng.exponential(1.0, size=(200000, 4)) + u
        p_med4 = float(np.mean(np.median(y, axis=1) < np.median(x, axis=1)))
        assert vals_m[0] < 0.5 and vals_m[3] < vals_m[0]
        print(f"     u={u:4.2f}: P_rev(n=1)={p1:.4f}, P(mean_h<mean_c)[n=4,8,20,50]={vals_m[0]:.4f},{vals_m[1]:.4f},{vals_m[2]:.4f},{vals_m[3]:.4f}, P(med_h<med_c)[n=4]={p_med4:.4f}")


# =============================================================================
# SECTION 3: FOURIER / DEBORAH-NUMBER SCALE BOUND ON MOLECULAR MEMORY
# =============================================================================
def run_section_3():
    print("\n" + "=" * 88)
    print("SECTION 3: FOURIER DIFFUSION & DEBORAH-NUMBER SCALE BOUND ON BULK MOLECULAR MEMORY")
    print("=" * 88)
    alpha_0 = float(k_water(0.0) / (rho_water(0.0) * cp_water(0.0)))
    alpha_max = float(k_water(70.0) / (rho_water(70.0) * cp_water(70.0)))
    print(f"Thermal diffusivity: alpha(0C)={alpha_0:.3e} m^2/s, conservative upper bound alpha_max(70C)={alpha_max:.3e} m^2/s")
    tau_r_273 = 217.89e-15 * (273.15 / 223.05 - 1.0)**(-1.8760)
    tau_r_250 = 217.89e-15 * (250.00 / 223.05 - 1.0)**(-1.8760)
    print(f"Dehaoui et al. (2015) Table 1 tau_r: {tau_r_273*1e12:.2f} ps (273.15 K), {tau_r_250*1e12:.2f} ps (250 K)")
    cases = [
        ("Dehaoui et al. (2015) tau_r at 273.15 K", tau_r_273),
        ("Conservative bulk tau_alpha bound at 273 K (20 ps)", 20e-12),
        ("Dehaoui et al. (2015) tau_r at 250 K", tau_r_250),
        ("Conservative supercooled bound at 250 K (100 ps)", 100e-12),
        ("nsGLE ring-memory kernel (Hazarika et al. 2609.08535)", 60e-9),
        ("Full 96-mol MD trajectory window (Ghosh et al. 2407.06954)", 500e-9),
    ]
    for name, tau_m in cases:
        L_sph = 2.0 * np.pi * np.sqrt(alpha_max * tau_m)
        L_slab = np.pi * np.sqrt(alpha_max * tau_m)
        De_1mm = tau_m / ((1e-3)**2 / (4.0 * np.pi**2 * alpha_max))
        De_10mm = tau_m / ((1e-2)**2 / (4.0 * np.pi**2 * alpha_max))
        De_vial = tau_m / (1.0 / 0.0022)
        assert L_sph < 2.0e-6 and De_1mm < 1e-5
        print(f"  {name:58s}: L_mem(sph)={L_sph*1e6:.4f} um (slab {L_slab*1e6:.4f} um), De(1mm)={De_1mm:.2e}, De(10mm)={De_10mm:.2e}, De(vial)={De_vial:.2e}")


# =============================================================================
# SECTION 4: SELECTED 2D AXISYMMETRIC BOUSSINESQ NATURAL-CONVECTION CASES
#            WITH 3.983 C DENSITY ANOMALY + SPATIALLY INTEGRATED NUCLEATION
# =============================================================================
class StaggeredAxisymmetricConvection:
    """
    2D Axisymmetric Boussinesq natural convection solver on a staggered finite-volume grid.
    Vertex-based (psi, omega) yield discretely divergence-free volumetric face fluxes Qr, Qz
    (div = O(1e-23)), preserving the discrete maximum principle T_th <= T <= T_init.
    """
    def __init__(self, R, H, Nr=14, Nz=28, h_side=40.0, h_top=40.0, h_bot=40.0, Tth=-7.5):
        self.R, self.H = float(R), float(H)
        self.Nr, self.Nz = int(Nr), int(Nz)
        self.dr, self.dz = R / Nr, H / Nz
        self.rv = np.linspace(0.0, R, Nr + 1)
        self.zv = np.linspace(0.0, H, Nz + 1)
        self.dA_ring = np.pi * (self.rv[1:]**2 - self.rv[:-1]**2)
        self.dV = self.dA_ring[:, None] * np.full((1, Nz), self.dz)
        self.V_tot = float(np.sum(self.dV))
        self.dA_side = np.full(Nz, 2.0 * np.pi * R * self.dz)
        self.dA_top = self.dA_ring.copy()
        self.dA_bot = self.dA_ring.copy()
        self.A_tot = float(np.sum(self.dA_side) + np.sum(self.dA_top) + np.sum(self.dA_bot))
        self.h_side, self.h_top, self.h_bot = float(h_side), float(h_top), float(h_bot)
        self.Tth = float(Tth)
        self.rho0 = 999.975

        self.ni, self.nj = Nr - 1, Nz - 1
        N_int = self.ni * self.nj
        dr, dz, dr2, dz2 = self.dr, self.dz, self.dr**2, self.dz**2
        def vidx(i, j): return (i - 1) * self.nj + (j - 1)

        r_p, c_p, v_p = [], [], []
        r_w, c_w, v_w = [], [], []
        for i in range(1, Nr):
            ri = self.rv[i]
            for j in range(1, Nz):
                p = vidx(i, j)
                r_p.append(p); c_p.append(p); v_p.append(-2.0/dr2 - 2.0/dz2)
                r_w.append(p); c_w.append(p); v_w.append(-2.0/dr2 - 2.0/dz2 - 1.0/(ri*ri))
                if i > 1:
                    r_p.append(p); c_p.append(vidx(i-1, j)); v_p.append(1.0/dr2 + 1.0/(2.0*ri*dr))
                    r_w.append(p); c_w.append(vidx(i-1, j)); v_w.append(1.0/dr2 - 1.0/(2.0*ri*dr))
                if i < Nr - 1:
                    r_p.append(p); c_p.append(vidx(i+1, j)); v_p.append(1.0/dr2 - 1.0/(2.0*ri*dr))
                    r_w.append(p); c_w.append(vidx(i+1, j)); v_w.append(1.0/dr2 + 1.0/(2.0*ri*dr))
                if j > 1:
                    r_p.append(p); c_p.append(vidx(i, j-1)); v_p.append(1.0/dz2)
                    r_w.append(p); c_w.append(vidx(i, j-1)); v_w.append(1.0/dz2)
                if j < Nz - 1:
                    r_p.append(p); c_p.append(vidx(i, j+1)); v_p.append(1.0/dz2)
                    r_w.append(p); c_w.append(vidx(i, j+1)); v_w.append(1.0/dz2)
        self.lu_psi = splu(sparse.csc_matrix((v_p, (r_p, c_p)), shape=(N_int, N_int)))
        self.L_w = sparse.csc_matrix((v_w, (r_w, c_w)), shape=(N_int, N_int))
        self.I_w = sparse.eye(N_int, format="csc")

    def build_T_lu(self, k_m, alpha_m, dt):
        Nr, Nz, dr, dz = self.Nr, self.Nz, self.dr, self.dz
        inv_rc = alpha_m / k_m
        hs = 0.0 if self.h_side == 0.0 else 1.0 / (1.0/self.h_side + 0.5*dr/k_m)
        ht = 0.0 if self.h_top  == 0.0 else 1.0 / (1.0/self.h_top  + 0.5*dz/k_m)
        hb = 0.0 if self.h_bot  == 0.0 else 1.0 / (1.0/self.h_bot  + 0.5*dz/k_m)
        def tidx(i, j): return i * Nz + j
        rows, cols, vals = [], [], []
        b_T = np.zeros(Nr * Nz)
        for i in range(Nr):
            for j in range(Nz):
                p = tidx(i, j)
                vol = self.dV[i, j]
                diag = 1.0
                if i > 0:
                    c = dt * alpha_m * (2.0 * np.pi * self.rv[i] * dz) / (dr * vol)
                    diag += c; rows.append(p); cols.append(tidx(i-1, j)); vals.append(-c)
                if i < Nr - 1:
                    c = dt * alpha_m * (2.0 * np.pi * self.rv[i+1] * dz) / (dr * vol)
                    diag += c; rows.append(p); cols.append(tidx(i+1, j)); vals.append(-c)
                else:
                    c = dt * inv_rc * hs * (2.0 * np.pi * self.R * dz) / vol
                    diag += c; b_T[p] += c * self.Tth
                if j > 0:
                    c = dt * alpha_m * self.dA_ring[i] / (dz * vol)
                    diag += c; rows.append(p); cols.append(tidx(i, j-1)); vals.append(-c)
                else:
                    c = dt * inv_rc * hb * self.dA_ring[i] / vol
                    diag += c; b_T[p] += c * self.Tth
                if j < Nz - 1:
                    c = dt * alpha_m * self.dA_ring[i] / (dz * vol)
                    diag += c; rows.append(p); cols.append(tidx(i, j+1)); vals.append(-c)
                else:
                    c = dt * inv_rc * ht * self.dA_ring[i] / vol
                    diag += c; b_T[p] += c * self.Tth
                rows.append(p); cols.append(p); vals.append(diag)
        return splu(sparse.csc_matrix((vals, (rows, cols)), shape=(Nr*Nz, Nr*Nz))), b_T

    def run(self, T_init, t_end=2800.0, Tstar=360.0, N_over_tau=1e22, convection=True, rec_dt=4.0):
        Nr, Nz, dr, dz = self.Nr, self.Nz, self.dr, self.dz
        T = np.full((Nr, Nz), float(T_init))
        omega = np.zeros((Nr + 1, Nz + 1))
        psi = np.zeros((Nr + 1, Nz + 1))
        Qr = np.zeros((Nr + 1, Nz))
        Qz = np.zeros((Nr, Nz + 1))
        ur_v = np.zeros((Nr + 1, Nz + 1))
        uz_v = np.zeros((Nr + 1, Nz + 1))

        t, next_rec, max_div = 0.0, 0.0, 0.0
        lu_T = b_T = lu_w = None
        last_pT = last_pw = (-1.0, -999.0)
        ht, hTm, hTmin, hTtop, hTbot, hu = [], [], [], [], [], []
        h_lw, h_lt, h_lb = [], [], []

        while t < t_end - 1e-9:
            T_bulk = float(np.sum(T * self.dV) / self.V_tot)
            k_m = float(k_water(T_bulk))
            cp_m = float(cp_water(T_bulk))
            alpha_m = k_m / (self.rho0 * cp_m)
            nu_m = float(mu_water(T_bulk)) / self.rho0

            out_flux = (np.maximum(Qr[1:, :], 0.0) + np.maximum(-Qr[:-1, :], 0.0)
                      + np.maximum(Qz[:, 1:], 0.0) + np.maximum(-Qz[:, :-1], 0.0))
            max_rate_T = float(np.max(out_flux / self.dV))
            umax_v = max(float(np.max(np.abs(ur_v))), float(np.max(np.abs(uz_v))), 1e-9)

            if convection:
                dt_raw = min(0.45 / max(max_rate_T, 1e-9),
                             0.40 * min(dr, dz) / umax_v,
                             0.35 * min(dr, dz)**2 / nu_m,
                             0.5, t_end - t)
                if dt_raw >= t_end - t - 1e-12:
                    dt = t_end - t
                else:
                    kp = max(0, int(np.ceil(np.log(0.5 / max(dt_raw, 1e-6)) / np.log(1.25))))
                    dt = 0.5 * (0.8 ** kp)
            else:
                dt = min(2.0, t_end - t)

            if (abs(dt - last_pT[0]) > 1e-9) or (abs(T_bulk - last_pT[1]) > 1.5):
                lu_T, b_T = self.build_T_lu(k_m, alpha_m, dt)
                last_pT = (dt, T_bulk)

            if t >= next_rec - 1e-9:
                Tw_s = ((2.0*k_m/dr)*T[-1, :] + self.h_side*self.Tth) / (2.0*k_m/dr + self.h_side)
                Tw_t = ((2.0*k_m/dz)*T[:, -1] + self.h_top *self.Tth) / (2.0*k_m/dz + self.h_top)
                Tw_b = ((2.0*k_m/dz)*T[:, 0]  + self.h_bot *self.Tth) / (2.0*k_m/dz + self.h_bot)
                sigma = N_over_tau / self.A_tot
                def js(Tw): return np.where(Tw < -1e-6, sigma * np.exp(-Tstar / np.maximum(-Tw, 1e-6)), 0.0)
                ls = float(np.sum(js(Tw_s) * self.dA_side))
                lt = float(np.sum(js(Tw_t) * self.dA_top))
                lb = float(np.sum(js(Tw_b) * self.dA_bot))
                ht.append(t); hTm.append(T_bulk)
                hTmin.append(min(float(Tw_s.min()), float(Tw_t.min()), float(Tw_b.min()), float(T.min())))
                hTtop.append(float(np.sum(Tw_t * self.dA_top) / np.sum(self.dA_top)))
                hTbot.append(float(np.sum(Tw_b * self.dA_bot) / np.sum(self.dA_bot)))
                hu.append(umax_v)
                h_lw.append(ls + lt + lb)
                h_lt.append(lt * (self.A_tot / np.sum(self.dA_top)))
                h_lb.append(lb * (self.A_tot / np.sum(self.dA_bot)))
                next_rec += rec_dt

            adv_T = np.zeros_like(T)
            if convection and max_rate_T > 1e-12:
                Fr = Qr[1:-1, :] * np.where(Qr[1:-1, :] >= 0.0, T[:-1, :], T[1:, :])
                adv_T[:-1, :] -= Fr / self.dV[:-1, :]
                adv_T[1:, :]  += Fr / self.dV[1:, :]
                Fz = Qz[:, 1:-1] * np.where(Qz[:, 1:-1] >= 0.0, T[:, :-1], T[:, 1:])
                adv_T[:, :-1] -= Fz / self.dV[:, :-1]
                adv_T[:, 1:]  += Fz / self.dV[:, 1:]

            T = lu_T.solve((T + dt * adv_T).ravel() + b_T).reshape(Nr, Nz)
            assert T.min() >= self.Tth - 1e-6 and T.max() <= T_init + 1e-6

            if convection:
                rho_c = rho_water(T)
                buoy = (G_ACC / self.rho0) * 0.5 * ((rho_c[1:, :-1] + rho_c[1:, 1:]) - (rho_c[:-1, :-1] + rho_c[:-1, 1:])) / dr
                ur_p = 0.5 * (ur_v[1:-1, 1:-1] + ur_v[2:, 1:-1])
                ur_m = 0.5 * (ur_v[1:-1, 1:-1] + ur_v[:-2, 1:-1])
                adv_wr = -(ur_p * np.where(ur_p >= 0.0, omega[1:-1, 1:-1], omega[2:, 1:-1])
                         - ur_m * np.where(ur_m >= 0.0, omega[:-2, 1:-1], omega[1:-1, 1:-1])) / dr
                uz_p = 0.5 * (uz_v[1:-1, 1:-1] + uz_v[1:-1, 2:])
                uz_m = 0.5 * (uz_v[1:-1, 1:-1] + uz_v[1:-1, :-2])
                adv_wz = -(uz_p * np.where(uz_p >= 0.0, omega[1:-1, 1:-1], omega[1:-1, 2:])
                         - uz_m * np.where(uz_m >= 0.0, omega[1:-1, :-2], omega[1:-1, 1:-1])) / dz

                bc_w = np.zeros((self.ni, self.nj))
                ri_last = self.rv[Nr - 1]
                bc_w[-1, :] += nu_m * (1.0/dr**2 + 1.0/(2.0*ri_last*dr)) * omega[Nr, 1:-1]
                bc_w[:, 0]  += nu_m * (1.0/dz**2) * omega[1:-1, 0]
                bc_w[:, -1] += nu_m * (1.0/dz**2) * omega[1:-1, Nz]

                if (abs(dt - last_pw[0]) > 1e-9) or (abs(T_bulk - last_pw[1]) > 1.5):
                    lu_w = splu((self.I_w - dt * nu_m * self.L_w).tocsc())
                    last_pw = (dt, T_bulk)
                omega[1:-1, 1:-1] = lu_w.solve((omega[1:-1, 1:-1] + dt * (adv_wr + adv_wz + buoy + bc_w)).ravel()).reshape(self.ni, self.nj)
                psi[1:-1, 1:-1] = self.lu_psi.solve((-self.rv[1:-1, None] * omega[1:-1, 1:-1]).ravel()).reshape(self.ni, self.nj)

                rel = 0.5
                omega[0, :] = 0.0
                omega[Nr, 1:-1] = (1.0 - rel)*omega[Nr, 1:-1] + rel*(-2.0 * psi[Nr-1, 1:-1] / (self.R * dr**2))
                omega[1:-1, 0]  = (1.0 - rel)*omega[1:-1, 0]  + rel*(-2.0 * psi[1:-1, 1]    / (self.rv[1:-1] * dz**2))
                omega[1:-1, Nz] = (1.0 - rel)*omega[1:-1, Nz] + rel*(-2.0 * psi[1:-1, Nz-1] / (self.rv[1:-1] * dz**2))

                Qr = -2.0 * np.pi * (psi[:, 1:] - psi[:, :-1])
                Qz =  2.0 * np.pi * (psi[1:, :] - psi[:-1, :])
                max_div = max(max_div, float(np.max(np.abs((Qr[1:, :] - Qr[:-1, :]) + (Qz[:, 1:] - Qz[:, :-1])))))

                ur_v[1:-1, 1:-1] = -(psi[1:-1, 2:] - psi[1:-1, :-2]) / (2.0 * dz * self.rv[1:-1, None])
                uz_v[1:-1, 1:-1] =  (psi[2:, 1:-1] - psi[:-2, 1:-1]) / (2.0 * dr * self.rv[1:-1, None])
                uz_v[0, 1:-1]    = 2.0 * psi[1, 1:-1] / (dr**2)
            t += dt

        ht = np.array(ht)
        out = {
            "t": ht, "Tmean": np.array(hTm), "Tmin": np.array(hTmin),
            "Ttop": np.array(hTtop), "Tbot": np.array(hTbot),
            "umax": np.array(hu), "max_div": max_div,
        }
        lam_inf = N_over_tau * np.exp(-Tstar / (-self.Tth))
        for key, la in [("wall", h_lw), ("top", h_lt), ("bot", h_lb)]:
            Lam = integrate.cumulative_trapezoid(np.array(la), ht, initial=0.0)
            S = np.exp(-Lam)
            mean_t = float(integrate.trapezoid(S, ht) + S[-1] / lam_inf)
            if Lam[-1] >= np.log(2.0):
                idx = int(np.searchsorted(Lam, np.log(2.0)))
                f = (np.log(2.0) - Lam[idx - 1]) / (Lam[idx] - Lam[idx - 1])
                med_t = float(ht[idx - 1] + f * (ht[idx] - ht[idx - 1]))
            else:
                med_t = float(ht[-1] + (np.log(2.0) - Lam[-1]) / lam_inf)
            out[f"S_{key}"] = S
            out[f"mean_{key}"] = mean_t
            out[f"med_{key}"] = med_t
        return out


def run_section_4():
    print("\n" + "=" * 88)
    print("SECTION 4: SELECTED 2D AXISYMMETRIC BOUSSINESQ CONVECTION CASES + 3.983 C ANOMALY")
    print("=" * 88)
    t0 = time.time()
    geoms = [
        ("G1 All-walls (h=40)",            0.012, 0.024, 14, 28,  40.0,  40.0,  40.0, -7.5, 2200.0),
        ("G2 Osborne (side=top=45,bot=0)", 0.012, 0.024, 14, 28,  45.0,  45.0,   0.0, -7.5, 2800.0),
        ("G3 Top-heavy (top=120,s=15,b=0)",0.012, 0.024, 14, 28,  15.0, 120.0,   0.0, -7.5, 3600.0),
        ("G4 Bot-heavy (bot=120,s=15,t=0)",0.012, 0.024, 14, 28,  15.0,   0.0, 120.0, -7.5, 3600.0),
    ]
    g2_res = None
    for name, R, H, Nr, Nz, hs, ht_bc, hb, Tth, tend in geoms:
        solver = StaggeredAxisymmetricConvection(R, H, Nr, Nz, hs, ht_bc, hb, Tth)
        res = {}
        for Ti in [2.0, 4.0, 20.0, 70.0]:
            r = solver.run(Ti, t_end=tend, rec_dt=4.0)
            assert r["max_div"] < 1e-14 and r["S_wall"][-1] < 1e-4
            res[Ti] = r
        if name.startswith("G2"):
            g2_res = res
        print(f"[{name}, R=12mm H=24mm, Tth=-7.5C]:")
        for Ti in [2.0, 4.0, 20.0, 70.0]:
            r = res[Ti]
            i100 = int(np.argmin(np.abs(r["t"] - 100.0)))
            i0 = int(np.argmin(np.abs(r["Tmean"] - 0.0)))
            print(f"  Ti={Ti:4.1f}C: umax={r['umax'].max()*1e3:5.2f}mm/s, (Ttop-Tbot)@100s={r['Ttop'][i100]-r['Tbot'][i100]:+5.2f}K, "
                  f"@0C={r['Ttop'][i0]-r['Tbot'][i0]:+5.2f}K | E_wall={r['mean_wall']:6.1f}s, Med_wall={r['med_wall']:6.1f}s")
        for Tc, Th in [(2.0, 20.0), (4.0, 20.0), (4.0, 70.0), (20.0, 70.0)]:
            rc, rh = res[Tc], res[Th]
            min_dS = float(np.min(rh["S_wall"] - rc["S_wall"]))
            Prev = float(np.sum((rh["S_wall"][:-1] - rh["S_wall"][1:]) * 0.5 * (rc["S_wall"][:-1] + rc["S_wall"][1:])))
            assert np.min(rh["Tmean"] - rc["Tmean"]) > 0.0 and np.min(rh["Tmin"] - rc["Tmin"]) > 0.0
            assert min_dS >= -1e-12 and rh["mean_wall"] > rc["mean_wall"] and rh["med_wall"] > rc["med_wall"] and Prev < 0.01
            print(f"  Pair ({Tc:2.0f}C,{Th:2.0f}C): min_dTmean={np.min(rh['Tmean']-rc['Tmean']):+.4f}K, min_dS={min_dS:+.2e}, "
                  f"dE_wall={rh['mean_wall']-rc['mean_wall']:+6.1f}s, Prev={Prev:.4f}")

    # Conduction vs Convection & Grid Convergence (14x28 vs 20x40) on G2
    s_g2_c = StaggeredAxisymmetricConvection(0.012, 0.024, 14, 28, 45.0, 45.0, 0.0, -7.5)
    s_g2_f = StaggeredAxisymmetricConvection(0.012, 0.024, 20, 40, 45.0, 45.0, 0.0, -7.5)
    r20_cond = s_g2_c.run(20.0, t_end=2800.0, convection=False, rec_dt=4.0)
    r70_cond = s_g2_c.run(70.0, t_end=2800.0, convection=False, rec_dt=4.0)
    r20_fine = s_g2_f.run(20.0, t_end=2800.0, convection=True,  rec_dt=4.0)
    r70_fine = s_g2_f.run(70.0, t_end=2800.0, convection=True,  rec_dt=4.0)
    err20 = 100.0 * (r20_fine["mean_wall"] - g2_res[20.0]["mean_wall"]) / r20_fine["mean_wall"]
    err70 = 100.0 * (r70_fine["mean_wall"] - g2_res[70.0]["mean_wall"]) / r70_fine["mean_wall"]
    assert abs(err20) < 0.5 and abs(err70) < 0.5
    cond_lag = r70_cond["mean_wall"] - r20_cond["mean_wall"]
    conv_lag = r70_fine["mean_wall"] - r20_fine["mean_wall"]
    assert 0.0 < conv_lag < cond_lag
    print(f"[G2 Conduction vs Convection & Grid Convergence] ({time.time()-t0:.1f}s):")
    print(f"  20C E_wall: cond={r20_cond['mean_wall']:.2f}s, conv(14x28)={g2_res[20.0]['mean_wall']:.2f}s, conv(20x40)={r20_fine['mean_wall']:.2f}s (diff={err20:+.2f}%)")
    print(f"  70C E_wall: cond={r70_cond['mean_wall']:.2f}s, conv(14x28)={g2_res[70.0]['mean_wall']:.2f}s, conv(20x40)={r70_fine['mean_wall']:.2f}s (diff={err70:+.2f}%)")
    print(f"  Lag reduction: {cond_lag:.1f}s -> {conv_lag:.1f}s (saved {cond_lag-conv_lag:.1f}s = {100*(cond_lag-conv_lag)/cond_lag:.1f}%, strict FOSD preserved)")


# =============================================================================
# SECTION 5: THEOREMS 2 & 3 + SOLUTE-DEPRESSED DISSOLVED-GAS PHASE DIAGRAM
# =============================================================================
# Sander (2023), Atmos. Chem. Phys. 23, 10901-12440: (H_298 [mol/(m^3 Pa)], -dH_sol/R [K])
HENRY_PARAMS = {
    "CO2": (3.3e-4, 2400.0),
    "N2O": (2.4e-4, 2600.0),
    "O2":  (1.3e-5, 1500.0),
    "N2":  (6.4e-6, 1300.0),
}


def H_cp(gas, T_C):
    H298, C = HENRY_PARAMS[gas]
    return H298 * np.exp(C * (1.0 / (T0_K + T_C) - 1.0 / 298.15))


def gas_shifts_prot_I(gas, P_bar, Tc_C, Th_C, lam_het=1.0, include_static_P=False, lam_P=None):
    """
    Protocol I (isobaric zero-headspace sealed vessel) nucleation-temperature shifts
    relative to pure liquid water at 0 C and 1 atm:
      dT_c = -lam_het * (K_f / rho_l) * c_c  (< 0)
      dT_h = -lam_het * (K_f / rho_l) * c_h  (< 0)
    Optionally adds uniform static hydrostatic-pressure depression -lam_P |dT_m/dP| (P_0 - P_atm).
    """
    if lam_P is None:
        lam_P = lam_het
    c_c = P_bar * 1e5 * H_cp(gas, Tc_C)
    c_h = P_bar * 1e5 * H_cp(gas, Th_C)
    dT_P = -lam_P * ABS_DTM_DP * (P_bar * 1e5 - P_ATM_PA) if include_static_P else 0.0
    dT_c = -lam_het * (K_F / RHO_L0) * c_c + dT_P
    dT_h = -lam_het * (K_F / RHO_L0) * c_h + dT_P
    return c_c, c_h, dT_c, dT_h


def air_shifts_prot_I(Tc_C, Th_C, lam_het=1.0):
    _, _, dTc_n2, dTh_n2 = gas_shifts_prot_I("N2", 0.78, Tc_C, Th_C, lam_het)
    _, _, dTc_o2, dTh_o2 = gas_shifts_prot_I("O2", 0.21, Tc_C, Th_C, lam_het)
    return dTc_n2 + dTc_o2, dTh_n2 + dTh_o2


def gas_shift_prot_II(gas, P_bar_c, Tc_C, Th_C, phi_g, Tth_C=-6.0, lam_het=1.0, lam_P=1.0, Z_gas=1.0):
    """
    Protocol II (rigid sealed vessel with headspace ratio phi_g = V_g/V_l).
    Returns:
      c_c [mol/m^3], dc [mol/m^3], dP [bar], dT_c [K] (<0), dT_sol [K], dT_prs [K], dT_net [K]
    where cold vessel has baseline shift dT_c = -lam_het*(K_f/rho_l)*c_c < 0, and hot vessel
    starts at dT_h(0) = dT_c + dT_net < 0 and relaxes back toward dT_c on timescale tau_reabs.
    """
    P_c = P_bar_c * 1e5
    Hc, Hh = H_cp(gas, Tc_C), H_cp(gas, Th_C)
    Tc_K, Th_K, Tth_K = T0_K + Tc_C, T0_K + Th_C, T0_K + Tth_C
    c_c = P_c * Hc
    P_h = P_c * (Hc + phi_g / (Z_gas * R_GAS * Tc_K)) / (Hh + phi_g / (Z_gas * R_GAS * Th_K))
    dc = c_c - P_h * Hh
    dP = (dc / phi_g) * Z_gas * R_GAS * Tth_K
    dT_c = -lam_het * (K_F / RHO_L0) * c_c
    dT_sol = lam_het * (K_F / RHO_L0) * dc
    dT_prs = -lam_P * ABS_DTM_DP * dP
    return c_c, dc, dP / 1e5, dT_c, dT_sol, dT_prs, dT_sol + dT_prs


def air_shifts_prot_II(Tc_C, Th_C, phi_g, Tth_C=-6.0, lam_het=1.0, lam_P=1.0):
    _, _, _, dTc1, _, _, dTn1 = gas_shift_prot_II("N2", 0.78, Tc_C, Th_C, phi_g, Tth_C, lam_het, lam_P)
    _, _, _, dTc2, _, _, dTn2 = gas_shift_prot_II("O2", 0.21, Tc_C, Th_C, phi_g, Tth_C, lam_het, lam_P)
    return dTc1 + dTc2, dTn1 + dTn2


def katz_bicarbonate_shifts(c_Ca_mM=2.5, lam_het=1.0):
    """
    Katz (2009) temporary hardness: 2.5 mM Ca(HCO3)2 -> 7.5 mM total dissolved ions in cold water.
    Cold sample is depressed below pure water; hot sample is set to 0.0 (idealized complete
    CaCO3 precipitation upper bound; partial precipitation leaves dT_h < 0 and weakens reversal).
    """
    c_ions_mol_m3 = 3.0 * c_Ca_mM  # 1 mM = 1 mol/m^3
    dT_c = -lam_het * (K_F / RHO_L0) * c_ions_mol_m3
    dT_h = 0.0
    return dT_c, dT_h


def min_N_for_power(rh, rc, target_power=0.80, alpha=0.05):
    z_a = stats.norm.ppf(1.0 - alpha)
    z_b = stats.norm.ppf(target_power)
    prev = exact_Prev(rh, rc)
    N_mean = ((z_a + z_b)**2 * (rh["sd"]**2 + rc["sd"]**2)) / (rc["mean"] - rh["mean"])**2 if rh["mean"] < rc["mean"] else np.inf
    N_mwu = ((z_a + z_b)**2) / (6.0 * (prev - 0.5)**2) if prev > 0.5 else np.inf
    return N_mean, N_mwu, prev


def fmt_N(val):
    if not np.isfinite(val):
        return "    inf"
    return f"{val:7.1f}"


def fmt_N_ceil(val):
    return "inf" if not np.isfinite(val) else str(int(math.ceil(val)))


def run_section_5():
    print("\n" + "=" * 88)
    print("SECTION 5: THEOREMS 2 & 3 + CORRECTED SOLUTE-DEPRESSED DISSOLVED-GAS PHASE DIAGRAM")
    print("=" * 88)

    # 5A. Theorem 3 exact universal critical headspace identity
    for Tth_C in [-6.0, -6.5, -7.0, -10.0]:
        Tth_K = T0_K + Tth_C
        phi_direct = (ABS_DTM_DP * R_GAS * Tth_K) / (K_F / RHO_L0)
        phi_exact  = (Tth_K / T0_K) * (RHO_L0 / RHO_I0 - 1.0)
        assert abs(phi_direct - phi_exact) < 1e-12
    phi_m6 = (267.15 / T0_K) * (RHO_L0 / RHO_I0 - 1.0)
    Z_CO2_3bar = (3.0e5 * 0.0440095) / (6.07969 * R_GAS * 267.0)
    T_het = 267.15
    ln_aw_ice = -(DH_FUS / R_GAS) * (1.0 / T_het - 1.0 / T0_K) + (DCP_FUS / R_GAS) * (np.log(T0_K / T_het) + 1.0 - T0_K / T_het)
    aw_ice_m6 = np.exp(ln_aw_ice)
    dH_m6 = DH_FUS - DCP_FUS * (T0_K - T_het)
    lam_het_m6 = (1.0 / aw_ice_m6) * (DH_FUS / dH_m6) * (T_het / T0_K)**2
    print(f"[5A] Theorem 3 Universal Critical Rigid-Headspace Ratio:")
    print(f"     K_f = {K_F:.5f} K kg/mol, |dT_m/dP| = {ABS_DTM_DP*1e8:.4f} mK/bar, Alpert Eq.(4) lambda_het(-6C) = {lam_het_m6:.3f}")
    print(f"     phi_g*(Tth=-6.0C, ideal) = {phi_m6:.6f}; real-gas CO2 (NIST 0.3 MPa, 267 K: Z={Z_CO2_3bar:.5f}): {Z_CO2_3bar*phi_m6:.6f}")
    for phi_g in [0.02, 0.05, phi_m6, 0.25, 1.0]:
        _, dc, dP_bar, dTc, dTs, dTp, dTn = gas_shift_prot_II("CO2", 3.0, 20.0, 70.0, phi_g, -6.0)
        assert dTc < 0.0 and (dTc + dTn) < 0.0
        if phi_g < phi_m6 - 1e-6:
            assert dTn < 0.0
        elif phi_g > phi_m6 + 1e-6:
            assert dTn > 0.0
        else:
            assert abs(dTn) < 1e-12
        print(f"     phi_g={phi_g:.4f}: dc={dc:5.2f} mol/m3, dP={dP_bar:5.3f} bar, dT_sol={dTs*1e3:+6.2f} mK, dT_prs={dTp*1e3:+6.2f} mK, dT_net={dTn*1e3:+6.2f} mK (dTh0={(dTc+dTn)*1e3:+6.2f} mK)")

    # 5B. Theorem 2 exact three-way hierarchy + explicit Regime A -> crossover -> Regime B accuracy audit
    print(f"[5B] Theorem 2 Three-Way Reversal Hierarchy (Exact Eq. 10 vs Asymptotic Theorem 2, T*=360, k=0.0022):")
    for v in np.linspace(0.01, np.log(2.0) - 0.01, 200):
        rm = 1.0 / (1.0 - v)
        rmd = 1.0 / (1.0 - v / np.log(2.0))
        rp = 1.0 / (2.0 * np.exp(-v) - 1.0)
        assert 1.0 < rm < rmd < rp
        r_mid = 0.5 * (rmd + rp)
        assert (r_mid / (r_mid + 1.0)) * np.exp(-v) < 0.5

    for Tth in [-5.8, -6.0, -6.2, -6.5, -8.7, -12.0]:
        rc = exact_eq10_shifted(20.0, Tth, 0.0, 0.0)
        d0 = (1.0 / 0.0022) * np.log((70.0 - Tth) / (20.0 - Tth))
        v_dim = d0 * rc["lam_inf"]
        omega = 360.0 / (Tth * Tth)
        dTm_10  = optimize.brentq(lambda dT: exact_eq10_shifted(70.0, Tth, dT, 0.0)["mean"] - rc["mean"], 0.0, 15.0, xtol=1e-7)
        dTmd_10 = optimize.brentq(lambda dT: exact_eq10_shifted(70.0, Tth, dT, 0.0)["med"]  - rc["med"],  0.0, 15.0, xtol=1e-7)
        dTp_10  = optimize.brentq(lambda dT: 0.5 - exact_Prev(exact_eq10_shifted(70.0, Tth, dT, 0.0), rc), 0.0, 15.0, xtol=1e-7)
        if Tth >= -6.2:
            assert dTm_10 < dTmd_10 < dTp_10
        if Tth <= -8.7:
            assert dTp_10 < dTmd_10 < dTm_10
        th2_m  = (1.0 / omega) * np.log(1.0 / (1.0 - v_dim)) if v_dim < 1.0 else np.nan
        th2_md = (1.0 / omega) * np.log(1.0 / (1.0 - v_dim / np.log(2.0))) if v_dim < np.log(2.0) else np.nan
        th2_p  = (1.0 / omega) * np.log(1.0 / (2.0 * np.exp(-v_dim) - 1.0)) if v_dim < np.log(2.0) else np.nan
        t_99 = (1.0 / 0.0022) * np.log((20.0 - Tth) / 0.05)
        Sc_ramp = float(np.exp(-np.interp(t_99, rc["pts"], rc["L"])))
        if Tth == -5.8:
            assert max(abs(dTm_10 - th2_m), abs(dTmd_10 - th2_md), abs(dTp_10 - th2_p)) < 1.5e-5
        elif Tth == -6.0:
            assert max(abs(dTm_10 - th2_m), abs(dTmd_10 - th2_md)) < 1.5e-5
            assert abs((dTp_10 - th2_p) * 1e3) > 0.30  # 8.39 vs 8.73 mK (-3.8%)
        elif Tth == -6.2:
            assert abs((dTp_10 - th2_p) * 1e3) > 20.0  # 55.42 vs 76.17 mK (-27.2%)
        dT_cool = (rc["T_mode"] - Tth) * (70.0 - 20.0) / (20.0 - Tth) if Tth <= -8.7 else np.nan
        if np.isfinite(th2_p):
            err_str = f" [rel err: m={100*(dTm_10-th2_m)/th2_m:+.1f}%, md={100*(dTmd_10-th2_md)/th2_md:+.1f}%, p={100*(dTp_10-th2_p)/th2_p:+.1f}%, Sc_ramp={Sc_ramp:.4f}]"
        elif np.isfinite(dT_cool):
            err_str = f" [dT_cool*={dT_cool*1e3:6.1f} mK]"
        else:
            err_str = f" [v>ln2 crossover, Sc_ramp={Sc_ramp:.4f}]"
        print(f"     Tth={Tth:5.1f}C (v={v_dim:7.4f}): dT*_m={dTm_10*1e3:7.2f} (Th2 {th2_m*1e3:6.2f}), "
              f"dT*_md={dTmd_10*1e3:7.2f} (Th2 {th2_md*1e3:6.2f}), dT*_p={dTp_10*1e3:7.2f} (Th2 {th2_p*1e3:6.2f}) mK{err_str}")

    # 5C-1. CORRECTED solute-depressed phase table at fixed benchmark Tth (-6.0 C etc.)
    print(f"[5C-1] CORRECTED Water-Chemistry Phase Table (Both Cold & Hot Solute-Depressed Below Pure Water):")
    def eval_row(name, Tc, Th, Tth, dTc, dTh0, treab, mod, is_p2, strict_gas=True):
        assert dTc <= 0.0 and dTh0 <= 0.0, f"Sample nucleating above pure water in {name}: dTc={dTc}, dTh0={dTh0}"
        if strict_gas:
            assert dTc < 0.0 and dTh0 < 0.0, f"Dissolved-gas sample not strictly below pure water in {name}"
        dTrel = dTh0 - dTc
        if is_p2:
            rc = exact_eq10_shifted(Tc, Tth, dT_inf=dTc, dT_trans=0.0, tau_reabs=np.inf, model=mod)
            rh = exact_eq10_shifted(Th, Tth, dT_inf=dTc, dT_trans=dTrel, tau_reabs=treab, model=mod)
        else:
            rc = exact_eq10_shifted(Tc, Tth, dT_inf=dTc, dT_trans=0.0, tau_reabs=np.inf, model=mod)
            rh = exact_eq10_shifted(Th, Tth, dT_inf=dTh0, dT_trans=0.0, tau_reabs=np.inf, model=mod)
        Nm, Nu, prev = min_N_for_power(rh, rc, 0.80, 0.05)
        dE = 100.0 * (rh["mean"] - rc["mean"]) / rc["mean"]
        dM = 100.0 * (rh["med"] - rc["med"]) / rc["med"]
        print(f"  {name:<42s} | dTc={dTc*1e3:+6.1f}, dTh0={dTh0*1e3:+6.1f} (diff={dTrel*1e3:+6.1f})mK | "
              f"E:{rc['mean']:8.0f}->{rh['mean']:7.0f}({dE:+5.1f}%) | Med:{rc['med']:8.0f}->{rh['med']:7.0f}({dM:+5.1f}%) | "
              f"P={prev:.4f} | N80={fmt_N(Nm)}/{fmt_N(Nu)} (ceil {fmt_N_ceil(Nm)}/{fmt_N_ceil(Nu)})")
        return rc, rh, prev, Nm, Nu, dE, dM

    configs_fixed = [
        ("1 atm Air Prot I (20->70C, l=1.0)",      20, 70, -6.0, *air_shifts_prot_I(20, 70, 1.0), np.inf, "2d", False, True),
        ("1 atm Air Prot I (20->70C, l=1.7)",      20, 70, -6.0, *air_shifts_prot_I(20, 70, 1.7), np.inf, "2d", False, True),
        ("1 atm Air Prot II KF phi=0.25 (l=1.0)",  20, 70, -6.0, air_shifts_prot_II(20, 70, 0.25, -6.0, 1.0, 1.0)[0],
         sum(air_shifts_prot_II(20, 70, 0.25, -6.0, 1.0, 1.0)), 10000.0, "2d", True, True),
        ("Katz 2.5mM Ca(HCO3)2 (20->70C, l=1.0)",  20, 70, -6.0, *katz_bicarbonate_shifts(2.5, 1.0), np.inf, "2d", False, False),
        ("Katz 2.5mM Ca(HCO3)2 (20->70C, l=1.7)",  20, 70, -6.0, *katz_bicarbonate_shifts(2.5, 1.7), np.inf, "2d", False, False),
        ("CO2 1 bar Prot I (20->70C, l=1.0)",      20, 70, -6.0, *gas_shifts_prot_I("CO2", 1.0, 20, 70, 1.0)[2:], np.inf, "2d", False, True),
        ("CO2 3 bar Prot I (20->70C, l=1.0)",      20, 70, -6.0, *gas_shifts_prot_I("CO2", 3.0, 20, 70, 1.0)[2:], np.inf, "2d", False, True),
        ("CO2 3 bar Prot I (20->70C, l=1.7)",      20, 70, -6.0, *gas_shifts_prot_I("CO2", 3.0, 20, 70, 1.7)[2:], np.inf, "2d", False, True),
        ("CO2 3 bar Prot I ( 5->70C, l=1.0)",       5, 70, -6.0, *gas_shifts_prot_I("CO2", 3.0,  5, 70, 1.0)[2:], np.inf, "2d", False, True),
        ("CO2 3 bar Prot I ( 5->70C, l=1.7)",       5, 70, -6.0, *gas_shifts_prot_I("CO2", 3.0,  5, 70, 1.7)[2:], np.inf, "2d", False, True),
        ("N2O 3 bar Prot I neutral (20->70C,l=1)", 20, 70, -6.0, *gas_shifts_prot_I("N2O", 3.0, 20, 70, 1.0)[2:], np.inf, "2d", False, True),
        ("N2O 3 bar Prot I neutral (20->70C,l=1.7)",20,70, -6.0, *gas_shifts_prot_I("N2O", 3.0, 20, 70, 1.7)[2:], np.inf, "2d", False, True),
        ("CO2 3bar Prot II phi=1.0 tau=10ks l=1",  20, 70, -6.0, gas_shift_prot_II("CO2", 3.0, 20, 70, 1.0, -6.0, 1.0, 1.0)[3],
         gas_shift_prot_II("CO2", 3.0, 20, 70, 1.0, -6.0, 1.0, 1.0)[3] + gas_shift_prot_II("CO2", 3.0, 20, 70, 1.0, -6.0, 1.0, 1.0)[6], 10000.0, "2d", True, True),
        ("CO2 3bar Prot II phi=1.0 tau=10ks l=1.7",20, 70, -6.0, gas_shift_prot_II("CO2", 3.0, 20, 70, 1.0, -6.0, 1.7, 1.7)[3],
         gas_shift_prot_II("CO2", 3.0, 20, 70, 1.0, -6.0, 1.7, 1.7)[3] + gas_shift_prot_II("CO2", 3.0, 20, 70, 1.0, -6.0, 1.7, 1.7)[6], 10000.0, "2d", True, True),
        ("CO2 3bar Prot II phi=0.05 ANTI (l=1.0)", 20, 70, -6.0, gas_shift_prot_II("CO2", 3.0, 20, 70, 0.05, -6.0, 1.0, 1.0)[3],
         gas_shift_prot_II("CO2", 3.0, 20, 70, 0.05, -6.0, 1.0, 1.0)[3] + gas_shift_prot_II("CO2", 3.0, 20, 70, 0.05, -6.0, 1.0, 1.0)[6], 10000.0, "2d", True, True),
        ("CO2 3bar Prot I, 3D-CNT (20->70C, l=1)", 20, 70, -6.2, *gas_shifts_prot_I("CO2", 3.0, 20, 70, 1.0)[2:], np.inf, "3d", False, True),
        ("CO2 3bar Prot I Regime B (Tth=-8.7,l=1.7)",20,70,-8.7, *gas_shifts_prot_I("CO2", 3.0, 20, 70, 1.7)[2:], np.inf, "2d", False, True),
    ]
    for cfg in configs_fixed:
        rc, rh, prev, Nm, Nu, dE, dM = eval_row(*cfg)
        name = cfg[0]
        if "1 atm Air" in name or "ANTI" in name or "Regime B" in name:
            assert rh["mean"] > rc["mean"] and rh["med"] > rc["med"] and prev < 0.5
        elif "CO2 3 bar Prot I (20->70C, l=1.0)" == name:
            assert abs(rc["mean"] - 104918.0) < 50.0 and abs(rh["mean"] - 25118.0) < 50.0
            assert prev > 0.80 and Nm < 12.0
        elif "CO2 3 bar Prot I" in name or "N2O 3 bar" in name or "3D-CNT" in name:
            assert rh["mean"] < rc["mean"] and rh["med"] < rc["med"] and prev > 0.75 and Nm < 20.0
        elif "Prot II phi=1.0" in name:
            assert rh["mean"] < rc["mean"] and rh["med"] < rc["med"] and prev > 0.5

    # 5C-2. Uniform static hydrostatic-pressure sensitivity check (P0 - 1 atm = 1.987 bar)
    print(f"[5C-2] Uniform Static-Pressure Sensitivity Check (Protocol I at P0=3 bar vs 1 atm, Tth=-6.0C):")
    for lam in [1.0, 1.7]:
        _, _, dTc, dTh = gas_shifts_prot_I("CO2", 3.0, 20, 70, lam, include_static_P=True)
        rc, rh, prev, Nm, Nu, _, _ = eval_row(f"CO2 3 bar Prot I + static P (l={lam:.1f})", 20, 70, -6.0, dTc, dTh, np.inf, "2d", False, True)
        assert rh["mean"] < rc["mean"] and prev > 0.80 and Nm < 12.0

    # 5C-3. Practical solute-compensated bath temperatures: single fixed Tth=-6.25 C & matched Delta T_eff,c = 6.0 K
    print(f"[5C-3] Practical Solute-Compensated Bath Setpoint Tth = -6.25 C (Restoring Lab Timescales & Prot II):")
    configs_m625 = [
        ("CO2 3 bar Prot I (20->70C, l=1.0)",      20, 70, -6.25, *gas_shifts_prot_I("CO2", 3.0, 20, 70, 1.0)[2:], np.inf, "2d", False, True),
        ("CO2 3 bar Prot I (20->70C, l=1.7)",      20, 70, -6.25, *gas_shifts_prot_I("CO2", 3.0, 20, 70, 1.7)[2:], np.inf, "2d", False, True),
        ("CO2 3 bar Prot I ( 5->70C, l=1.0)",       5, 70, -6.25, *gas_shifts_prot_I("CO2", 3.0,  5, 70, 1.0)[2:], np.inf, "2d", False, True),
        ("N2O 3 bar Prot I neutral (20->70C,l=1)", 20, 70, -6.25, *gas_shifts_prot_I("N2O", 3.0, 20, 70, 1.0)[2:], np.inf, "2d", False, True),
        ("N2O 3 bar Prot I neutral (20->70C,l=1.7)",20,70, -6.25, *gas_shifts_prot_I("N2O", 3.0, 20, 70, 1.7)[2:], np.inf, "2d", False, True),
        ("CO2 3bar Prot II phi=1.0 tau=10ks l=1",  20, 70, -6.25, gas_shift_prot_II("CO2", 3.0, 20, 70, 1.0, -6.25, 1.0, 1.0)[3],
         gas_shift_prot_II("CO2", 3.0, 20, 70, 1.0, -6.25, 1.0, 1.0)[3] + gas_shift_prot_II("CO2", 3.0, 20, 70, 1.0, -6.25, 1.0, 1.0)[6], 10000.0, "2d", True, True),
        ("CO2 3bar Prot II phi=1.0 tau=10ks l=1.7",20, 70, -6.25, gas_shift_prot_II("CO2", 3.0, 20, 70, 1.0, -6.25, 1.7, 1.7)[3],
         gas_shift_prot_II("CO2", 3.0, 20, 70, 1.0, -6.25, 1.7, 1.7)[3] + gas_shift_prot_II("CO2", 3.0, 20, 70, 1.0, -6.25, 1.7, 1.7)[6], 10000.0, "2d", True, True),
        ("CO2 3bar Prot II phi=0.05 ANTI (l=1.0)", 20, 70, -6.25, gas_shift_prot_II("CO2", 3.0, 20, 70, 0.05, -6.25, 1.0, 1.0)[3],
         gas_shift_prot_II("CO2", 3.0, 20, 70, 0.05, -6.25, 1.0, 1.0)[3] + gas_shift_prot_II("CO2", 3.0, 20, 70, 0.05, -6.25, 1.0, 1.0)[6], 10000.0, "2d", True, True),
    ]
    for cfg in configs_m625:
        rc, rh, prev, Nm, Nu, _, _ = eval_row(*cfg)
        if "ANTI" in cfg[0]:
            assert rh["mean"] > rc["mean"] and prev < 0.5
        else:
            assert rh["mean"] < rc["mean"] and rh["med"] < rc["med"] and prev > 0.58

    print(f"[5C-4] Exact Matched Cold Effective Supercooling (Tth = -6.0 C + dT_c, keeping Delta T_eff,c = 6.0 K):")
    for label, gas, P, Tc, Th, lam, phi, treab in [
        ("CO2 3 bar Prot I (20->70C, l=1.0)",   "CO2", 3.0, 20, 70, 1.0, None, np.inf),
        ("CO2 3 bar Prot I (20->70C, l=1.7)",   "CO2", 3.0, 20, 70, 1.7, None, np.inf),
        ("N2O 3 bar Prot I (20->70C, l=1.0)",   "N2O", 3.0, 20, 70, 1.0, None, np.inf),
        ("CO2 3 bar Prot II phi=1.0 (l=1.0)",   "CO2", 3.0, 20, 70, 1.0, 1.0, 10000.0),
        ("CO2 3 bar Prot II phi=1.0 (l=1.7)",   "CO2", 3.0, 20, 70, 1.7, 1.0, 10000.0),
        ("CO2 3 bar Prot II phi=0.05 ANTI",     "CO2", 3.0, 20, 70, 1.0, 0.05, 10000.0),
    ]:
        _, _, dTc, dTh = gas_shifts_prot_I(gas, P, Tc, Th, lam)
        Tth_m = -6.0 + dTc
        if phi is None:
            rc, rh, prev, Nm, Nu, _, _ = eval_row(f"{label} @Tth={Tth_m:.3f}C", Tc, Th, Tth_m, dTc, dTh, np.inf, "2d", False, True)
            assert rh["mean"] < rc["mean"] and prev > 0.70
        else:
            _, _, _, dTc2, _, _, dTn2 = gas_shift_prot_II(gas, P, Tc, Th, phi, Tth_m, lam, lam)
            rc, rh, prev, Nm, Nu, _, _ = eval_row(f"{label} @Tth={Tth_m:.3f}C", Tc, Th, Tth_m, dTc2, dTc2 + dTn2, treab, "2d", True, True)
            if phi < 0.08:
                assert rh["mean"] > rc["mean"] and prev < 0.5
            else:
                assert rh["mean"] < rc["mean"] and prev > 0.58

    # 5C-5. Symmetric Protocol II re-absorption (both cold & hot relaxing toward common T_th equilibrium)
    #       + liquid thermal expansion & CO2 weak-acid dissociation checks
    print(f"[5C-5] Symmetric Protocol II Check (Both Vessels Relaxing to Common T_th Equilibrium, tau_reabs=10ks, l=1.0):")
    for Tth_sym in [-6.0, -6.25]:
        Tth_K = T0_K + Tth_sym
        Tc_K, Th_K = T0_K + 20.0, T0_K + 70.0
        P_c = 3.0e5
        Hc, Hh, Hth = H_cp("CO2", 20.0), H_cp("CO2", 70.0), H_cp("CO2", Tth_sym)
        c_c0 = P_c * Hc
        P_c_cold0 = P_c * (Tth_K / Tc_K)
        for phi_g in [1.0, 0.05]:
            n_tot = c_c0 + phi_g * P_c / (R_GAS * Tc_K)
            c_h0 = (n_tot / (Hh + phi_g / (R_GAS * Th_K))) * Hh
            P_eq = n_tot / (Hth + phi_g / (R_GAS * Tth_K))
            c_eq = P_eq * Hth
            slope_net = (K_F / RHO_L0) - ABS_DTM_DP * (R_GAS * Tth_K / phi_g)
            dT_eq_rel = -(K_F / RHO_L0) * c_eq - ABS_DTM_DP * (P_eq - P_c_cold0)
            dTc_tr = slope_net * (c_eq - c_c0)
            dTh_tr = slope_net * (c_eq - c_h0)
            assert abs((dT_eq_rel + dTc_tr) - (-(K_F / RHO_L0) * c_c0)) < 1e-12
            rc_s = exact_eq10_shifted(20.0, Tth_sym, dT_inf=dT_eq_rel, dT_trans=dTc_tr, tau_reabs=10000.0)
            rh_s = exact_eq10_shifted(70.0, Tth_sym, dT_inf=dT_eq_rel, dT_trans=dTh_tr, tau_reabs=10000.0)
            Nm_s, Nu_s, prev_s = min_N_for_power(rh_s, rc_s, 0.80, 0.05)
            dE_s = 100.0 * (rh_s["mean"] - rc_s["mean"]) / rc_s["mean"]
            dM_s = 100.0 * (rh_s["med"] - rc_s["med"]) / rc_s["med"]
            if phi_g > 0.09:
                assert rh_s["mean"] < rc_s["mean"] and rh_s["med"] < rc_s["med"] and prev_s > 0.5
            else:
                assert rh_s["mean"] > rc_s["mean"] and rh_s["med"] > rc_s["med"] and prev_s < 0.5
            print(f"  Symm CO2 3bar Tth={Tth_sym:5.2f}C phi={phi_g:4.2f} (c_eq={c_eq:5.1f}mM, P_eq={P_eq/1e5:.2f}bar) | "
                  f"E:{rc_s['mean']:7.0f}->{rh_s['mean']:7.0f}({dE_s:+5.1f}%) | Med:{rc_s['med']:7.0f}->{rh_s['med']:7.0f}({dM_s:+5.1f}%) | "
                  f"P={prev_s:.4f} | N80={fmt_N_ceil(Nm_s)}/{fmt_N_ceil(Nu_s)}")
    # Liquid thermal expansion (20C->70C) & CO2 weak-acid dissociation check
    dV_exp = float(rho_water(20.0) / rho_water(70.0) - 1.0)
    c_co2_20_M = (3.0e5 * H_cp("CO2", 20.0)) * 1e-3
    H_ion_20 = np.sqrt(4.1e-7 * c_co2_20_M)
    i_co2 = 1.0 + H_ion_20 / c_co2_20_M
    assert 0.020 < dV_exp < 0.022 and 1.001 < i_co2 < 1.003
    print(f"  Thermal expansion 20->70C: dV_l/V_l={100*dV_exp:+.2f}% (phi_g* invariant at T_th); "
          f"CO2 3bar dissociation: [HCO3-]={H_ion_20*1e3:.2f}mM (pH={-np.log10(H_ion_20):.2f}), van't Hoff i={i_co2:.4f}.")

    # 5D. Nucleation-slope robustness check (omega = 2..18 K^-1, evaluated at cold-solution baseline v = lam_c * d0 = 0.05)
    print(f"[5D] Robustness to Empirical Nucleation Slope omega (3 bar CO2 Prot I, lam=1.0, cold-baseline v=0.05):")
    _, _, dTc20, dTh20 = gas_shifts_prot_I("CO2", 3.0, 20.0, 70.0, 1.0)
    _, _, dTc5,  dTh5  = gas_shifts_prot_I("CO2", 3.0,  5.0, 70.0, 1.0)
    dT_20, dT_5 = dTh20 - dTc20, dTh5 - dTc5
    for omega in [2.0, 3.0, 5.0, 10.0, 18.0]:
        r20, r5 = np.exp(omega * dT_20), np.exp(omega * dT_5)
        dE20 = 100.0 * (0.05 + 1.0/r20 - 1.0)
        dM20 = 100.0 * (0.05/np.log(2.0) + 1.0/r20 - 1.0)
        P20  = (r20 / (r20 + 1.0)) * np.exp(-0.05)
        dE5  = 100.0 * (0.05 + 1.0/r5  - 1.0)
        P5   = (r5  / (r5  + 1.0)) * np.exp(-0.05)
        assert dE20 < -15.0 and dM20 < -15.0 and P20 > 0.54
        print(f"  omega={omega:4.1f}/K: [20->70C] r={r20:5.2f}, dE={dE20:+5.1f}%, dMed={dM20:+5.1f}%, Prev={P20:.3f} | [5->70C] r={r5:6.2f}, dE={dE5:+5.1f}%, Prev={P5:.3f}")


if __name__ == "__main__":
    run_section_1()
    run_section_2()
    run_section_3()
    run_section_4()
    run_section_5()
    elapsed = time.time() - T_START_ALL
    print("\n" + "=" * 88)
    print(f"ALL ASSERTIONS PASSED SUCCESSFULLY. Total runtime: {elapsed:.1f} s")
    print("=" * 88)
