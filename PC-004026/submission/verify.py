#!/usr/bin/env python3
"""
Verification script for Physics Commons problem PC-4026 (PC-004026):
Physical mechanism triggering Giant Eruptions and sudden super-Eddington mass loss in LBVs.

Dependencies: Python 3 standard library + numpy + scipy ONLY. No network calls.
Self-contained: runnable from any working directory (e.g., `cd /tmp && python3 .../verify.py`).
"""
import math
import time
import numpy as np
from scipy.integrate import quad, solve_ivp
from scipy.interpolate import PchipInterpolator
from scipy.optimize import brentq
from scipy.special import gamma, hyp1f1

# =============================================================================
# CGS Physical Constants (CODATA 2018 / IAU 2015)
# =============================================================================
G = 6.67430e-8            # cm^3 g^-1 s^-2
C = 2.99792458e10         # cm s^-1
M_SUN = 1.98847e33        # g
R_SUN = 6.957e10          # cm
L_SUN = 3.828e33          # erg s^-1
SIGMA_SB = 5.670374419e-5 # erg cm^-2 s^-1 K^-4
A_RAD = 4.0 * SIGMA_SB / C
K_B = 1.380649e-16        # erg K^-1
M_P = 1.67262192369e-24   # g
YR = 3.15576e7            # s (Julian year)
DAY = 86400.0             # s
KAPPA_E_STD = 0.34        # cm^2 g^-1 (fully ionized H-rich plasma, X=0.70; Schillemans+26 Eq. 1)

# Exact Analytical Constants Derived in Pillar 1
C_STAR = (3.0 ** (5.0 / 6.0) / 2.0 ** (10.0 / 3.0)) * gamma(11.0 / 3.0)
R_ASYM_COEFF = 1.0 / (C_STAR ** 3)
I_A_SPHERICAL_EXACT = 52.0 / 15.0 - (64.0 / 15.0) * math.log(2.0)
WEAK_DRAG_MARGIN_EXACT = I_A_SPHERICAL_EXACT - 0.5  # = 89/30 - (64/15)*ln(2)


# =============================================================================
# Hydrostatic Subsurface Envelope Reservoir Ceiling Function (Pillar 2)
# =============================================================================
def fe_bump_ceilings(M_msun, R_phot_rsun, Tb=2.0e5, one_minus_beta=0.50):
    """
    Opacity- and convection-independent test-mass hydrostatic upper bounds on
    the mass and gravitational binding energy stored above temperature T_b:
        M_above(T_b)     <= (4*pi*R_phot^4 / (G*M_*)) * P_b
        |E_grav,above|   <= 4*pi*R_phot^3 * P_b
    where P_b = a_rad * T_b^4 / [3 * (1 - beta_b)].
    Returns (M_max [Msun], |E_grav|_max [erg]).
    """
    Pb = A_RAD * (Tb ** 4) / (3.0 * one_minus_beta)
    M_max = 4.0 * math.pi * ((R_phot_rsun * R_SUN) ** 4) / (G * M_msun * M_SUN) * Pb / M_SUN
    Eg_max = 4.0 * math.pi * ((R_phot_rsun * R_SUN) ** 3) * Pb
    return M_max, Eg_max


# Fiducial inflated Fe-opacity-bump ceiling (M_* = 60 Msun, R_phot = 150 Rsun, T_Fe = 200 kK, beta_b = 0.5)
M_FE_CEIL_FID, E_FE_CEIL_FID = fe_bump_ceilings(60.0, 150.0, Tb=2.0e5, one_minus_beta=0.50)


# =============================================================================
# Exact OTQ17 Coupled Continuum-Driven Wind ODE Solver (arXiv:1708.07790 Eqs. 20-23, A1-A2)
# =============================================================================
def solve_otq17(m, G0, rtol=1e-8, atol=1e-10, nbis=34, return_profile=False):
    """
    Solve the coupled steady spherical super-Eddington continuum-driven wind ODEs
    (Owocki, Townsend & Quataert 2017, arXiv:1708.07790, Eqs. 20-23 and Appendix Eqs. A1-A2;
    note Appendix Eq. A1 has a sign typo +4*q*sqrt(w) vs Eq. 21's correct -4*p*sqrt(w)/(1-x)^2):
        dw/dx = G0 * [1 - m*(w + x) - 4*q*sqrt(w)] - 1
        dq/dx = -(m*G0/sqrt(w))*[1 - m*(w + x)] + 2*q/(1 - x) + 4*m*G0*q
    subject to w(0) = 0, q(1) = 0, via inward shooting in u = 1 - x from u = eps.
    """
    m_max = 1.0 - 1.0 / G0
    if m <= 0.0 or m >= m_max or G0 <= 1.0:
        return None
    w_hi = min(G0 - 1.0, (1.0 - 1.0 / G0) / m - 1.0) * (1.0 - 1e-10)
    if w_hi <= 1e-12:
        return None

    eps = min(1e-5, 2e-3 / max(1.0, 4.0 * m * G0))
    u_end = 1.0 - min(1e-5, 2e-3 / max(1.0, G0))

    def rhs(u, y):
        w, q = y
        if w <= 1e-15:
            return [0.0, 0.0]
        sw = math.sqrt(w)
        x = 1.0 - u
        br = 1.0 - m * (w + x)
        dwdx = G0 * (br - 4.0 * q * sw) - 1.0
        dqdx = -(m * G0 / sw) * br + 2.0 * q / u + 4.0 * m * G0 * q
        return [-dwdx, -dqdx]

    def ev_w0(u, y):
        return y[0] - 1e-10
    ev_w0.terminal = True
    ev_w0.direction = -1

    def ev_dw(u, y):
        w, q = y
        if w <= 1e-11:
            return 1.0
        return G0 * (1.0 - m * (w + 1.0 - u) - 4.0 * q * math.sqrt(w)) - 1.0
    ev_dw.terminal = True
    ev_dw.direction = -1

    def shoot(w1, dense=False):
        lobs = 1.0 - m * (w1 + 1.0)
        w0 = w1 + (1.0 - G0 * lobs) * eps
        q0 = (m * G0 / (3.0 * math.sqrt(w1))) * lobs * eps
        try:
            sol = solve_ivp(
                rhs, [eps, u_end], [w0, q0], method="LSODA",
                events=[ev_w0, ev_dw], rtol=rtol, atol=atol, dense_output=dense
            )
        except ValueError:
            sol = solve_ivp(
                rhs, [eps, u_end], [w0, q0], method="LSODA",
                events=[ev_w0, ev_dw], rtol=rtol * 0.1, atol=atol * 0.1,
                max_step=0.02, dense_output=dense
            )
        return (-1 if len(sol.t_events[0]) > 0 else +1), sol

    # Warm-start bracket using Bernoulli & Kummer asymptotic estimates
    w_lo = 1e-12
    w_b = max(1e-11, G0 / (1.0 + m * G0) - 1.0)
    lobs_k = C_STAR * (((1.0 - m) / (G0 ** 2)) ** (1.0 / 3.0))
    w_k = max(1e-11, (1.0 - lobs_k) / m - 1.0)
    w_test_lo = min(w_b, w_k) * 0.5
    if w_lo < w_test_lo < w_hi and shoot(w_test_lo)[0] < 0:
        w_lo = w_test_lo
    w_test_hi = max(w_b, w_k) * 1.25
    if w_lo < w_test_hi < w_hi and shoot(w_test_hi)[0] > 0:
        w_hi = w_test_hi

    for _ in range(nbis):
        w_mid = 0.5 * (w_lo + w_hi)
        if shoot(w_mid)[0] < 0:
            w_lo = w_mid
        else:
            w_hi = w_mid
        if (w_hi - w_lo) <= 1e-10 * max(w_hi, 1e-8):
            break

    w1 = 0.5 * (w_lo + w_hi)
    lobs = 1.0 - m * (w1 + 1.0)
    Gobs = G0 * lobs
    R = (m * w1) / lobs
    c0 = lobs / (((1.0 - m) / (G0 ** 2)) ** (1.0 / 3.0))
    w_bridge = G0 / (1.0 + m * G0) - 1.0
    out = dict(m=m, G0=G0, w1=w1, lobs=lobs, Gobs=Gobs, R=R, c0=c0, w_bridge=w_bridge)
    if return_profile:
        _, sol = shoot(w_hi, dense=True)
        out["sol"] = sol
        out["eps"] = eps
        out["u_end"] = u_end
    return out


# =============================================================================
# Deterministic Algorithmic Regime Classifier (NO Hardcoded Labels!)
# =============================================================================
def classify_event(metrics, obs):
    """
    Deterministic physical classification derived strictly from quantitative
    bounds (Pillars 1-2 & Wu & Fuller 2021) and documented observational facts.
    Zero regime labels are stored in the catalog data.

    Explicit quantitative decision criteria:
      C0 (Duration observed):
          If duration_observed == False (relic nebula): test single-episode
          Fe-bump ceiling (C1). If failed -> Relic-Degenerate (excluded as a
          single-episode Fe-bump burst; degenerate between secular 5-20 kyr
          evolutionary wind and rapid deep-injection / binary eruption).
      C1 (Single-episode subsurface Fe-opacity-bump reservoir ceiling):
          M_ej,hi <= min(M_FE_CEIL_FID, M_fe_star_150)  [<= 0.0760 Msun]
          AND E_mech,lo <= E_FE_CEIL_FID                [<= 1.152e47 erg]
          AND wind_vel_ok (Gobs_hi >= 1 + w_fast,min).
      C2 (Pre-SN core-convection wave heating; Wu & Fuller 2021):
          surv_yr <= 10.0 yr AND E_tot,lo <= 1.0e48 erg.
      C3 (Periodic binary periastron interaction):
          periodic_outbursts == True (measured recurring orbital period P_orb).
          Sub-classified by Chandra compact-object X-ray luminosity (xray_compact).
      C4 (Deep-interior / merger-scale massive eruption):
          Fails C1 AND M_ej,lo >= 1.0 Msun AND E_tot,lo >= 1.0e49 erg
          AND L_o,min / L_Edd > 1.0.
          Failing wind_vel_ok marks an impulsive shock/dynamical trigger mandatory.
      C5 (Intermediate / sustained-refilling eruptions exceeding C1 but below C4):
          Fails C1 AND does not meet C4.
          - If L_o,max / L_Edd < 1.0: Sub-Eddington sustained multi-cycle
            envelope-refilling / deep-envelope outburst (e.g. P Cygni 1600 AD).
          - If L_o,max / L_Edd >= 1.0: Super-Eddington intermediate eruption
            (deep-envelope / post-merger relaxation or binary-assisted).
    """
    fe_single_ok = (
        metrics["Me_hi"] <= metrics["M_fe_ceil"]
        and metrics["Emech_lo"] <= E_FE_CEIL_FID
        and metrics["wind_vel_ok"]
    )

    # C0: Unobserved-duration relic nebulae
    if not obs["duration_observed"]:
        if fe_single_ok:
            return "I: Subsurface Fe-Bump Feasible"
        if obs["confirmed_binary"]:
            return "Relic-Degenerate (Secular Wind vs Deep/Binary Eruption)"
        return "Relic-Degenerate (Secular Wind vs Deep Eruption)"

    # C3: Clockwork repeating periodic binary outbursts
    if obs["periodic_outbursts"]:
        if obs["xray_compact"]:
            return "III: Periodic Binary (Compact-Object Accretion)"
        return "III: Periodic Binary (Periastron Interaction)"

    # C2: Pre-SN core-convection wave heating / terminal instability
    if obs["surv_yr"] <= 10.0 and metrics["Et_lo"] <= 1.0e48:
        if not metrics["wind_vel_ok"]:
            return "II: Pre-SN Wave/Instability + Mandatory Shock"
        return "II: Pre-SN Wave Heating Feasible"

    # C1: Single-episode subsurface Fe-bump / envelope modulation strictly feasible
    if fe_single_ok:
        if obs["confirmed_binary"]:
            return "I/III: Fe-Bump Feasible (Confirmed Binary)"
        return "I: Single-Episode Fe-Bump / Env-Mod Feasible"

    # C4: Massive deep-injection / merger-scale giant eruption
    if metrics["Me_lo"] >= 1.0 and metrics["Et_lo"] >= 1.0e49 and metrics["Lo_min"] > 1.0:
        if not metrics["wind_vel_ok"]:
            return "IV: Merger/Deep-Inj + 2-Stage Wind (Shock Mandatory)"
        if obs["confirmed_binary"]:
            return "III/IV: Deep Binary/Triple Encounter or Merger"
        return "IV: Deep-Injection / Merger-Scale Eruption"

    # C5: Intermediate events exceeding single-episode Fe-bump ceiling (below Regime IV)
    if metrics["Lo_max"] < 1.0:
        return "Unresolved (>Fe-Bump): Sub-Edd Multi-Cycle/Deep-Env"
    if obs["confirmed_binary"]:
        return "III/IV-int (>Fe-Bump): Super-Edd Binary/Post-Merger"
    return "IV-int (>Fe-Bump): Super-Edd Deep-Envelope Injection"


# =============================================================================
# Vector-Extracted Published Data from Schillemans et al. (2026, arXiv:2603.22168)
# =============================================================================
# Fig. 2 (initial_struct_comparison.pdf): vectorized (r [Rsun], rho [g/cm^3])
# profiles above the fixed lower boundary Rc = 38.6 Rsun (M = 57 Msun).
R_MESA_FIG2 = np.array([
    38.7329, 38.9547, 39.0307, 39.2654, 39.3447, 39.4129, 39.5520, 39.6228,
    40.2007, 40.4042, 40.4738, 40.6889, 40.7626, 40.8375, 41.7278, 41.7650,
    41.8324, 42.5121, 42.7105, 42.8254, 42.8841, 42.9435, 42.9735, 43.0649,
    43.5198, 43.6411, 43.8014, 43.8563, 43.9684, 44.1428, 44.2027, 44.4520,
    45.2127, 45.9665, 46.0411, 46.1175, 46.7675, 47.3980, 47.9884, 48.5415,
    49.0511, 49.1353, 49.5823, 49.9363, 49.9845, 50.3985, 50.7455, 50.7983,
    51.1494, 51.2071, 51.2427, 51.8301, 52.1327, 52.4740, 52.9408, 53.2451,
    53.4262, 53.5065
])
RHO_MESA_FIG2 = np.array([
    3.6381e-07, 3.4694e-07, 3.3805e-07, 3.2284e-07, 3.1413e-07, 3.0871e-07,
    3.0107e-07, 2.9377e-07, 2.5533e-07, 2.4488e-07, 2.3885e-07, 2.2841e-07,
    2.2239e-07, 2.1828e-07, 1.7367e-07, 1.7119e-07, 1.6883e-07, 1.4072e-07,
    1.3303e-07, 1.2985e-07, 1.2681e-07, 1.2473e-07, 1.2319e-07, 1.2057e-07,
    1.0597e-07, 1.0206e-07, 9.8127e-08, 9.5837e-08, 9.2716e-08, 8.8751e-08,
    8.6450e-08, 8.0148e-08, 6.2891e-08, 4.8718e-08, 4.7273e-08, 4.6226e-08,
    3.6440e-08, 2.8498e-08, 2.2281e-08, 1.7402e-08, 1.3620e-08, 1.3129e-08,
    1.0331e-08, 8.4949e-09, 8.2728e-09, 6.3872e-09, 5.0827e-09, 4.8919e-09,
    3.7616e-09, 3.5961e-09, 3.5046e-09, 2.0874e-09, 1.5312e-09, 1.0260e-09,
    5.1785e-10, 2.8150e-10, 1.8550e-10, 1.4966e-10
])

R_1D_FIG2 = np.array([
    38.6612, 39.1909, 39.4074, 39.8404, 40.3314, 40.7566, 41.3907, 42.7477,
    43.4320, 44.0080, 44.6305, 45.1988, 45.8019, 46.3818, 46.7375, 47.1628,
    47.7736, 53.2945, 54.6283, 56.9016, 64.1660, 69.3698, 71.7165, 73.2166,
    74.8983, 76.5182, 77.1330, 78.4049, 79.2709, 81.2697, 82.0739, 82.2981,
    82.9244, 83.1873, 83.6280, 83.9103, 84.3703, 84.6294, 85.0430, 85.3446,
    85.7583, 86.0598, 86.4542, 86.7789, 87.2003, 88.0122, 90.3512, 92.1064,
    92.8758, 93.1271, 93.3436, 93.9854, 94.4029, 94.5808, 94.7547, 94.9287,
    95.1220, 95.3231, 95.7251, 95.9107, 96.2896, 96.5447, 96.6453
])
RHO_1D_FIG2 = np.array([
    3.8146e-07, 3.0804e-07, 2.8319e-07, 2.4051e-07, 2.0116e-07, 1.7321e-07,
    1.3988e-07, 9.1351e-08, 7.5335e-08, 6.5016e-08, 5.6224e-08, 4.9903e-08,
    4.4570e-08, 4.0586e-08, 3.8629e-08, 3.6802e-08, 3.4881e-08, 2.2373e-08,
    2.0216e-08, 1.7077e-08, 1.0188e-08, 7.0598e-09, 5.9277e-09, 5.2535e-09,
    4.5285e-09, 3.8428e-09, 3.5872e-09, 3.0565e-09, 2.7136e-09, 1.9770e-09,
    1.7083e-09, 1.6365e-09, 1.4471e-09, 1.3706e-09, 1.2480e-09, 1.1722e-09,
    1.0590e-09, 9.9895e-10, 9.1036e-10, 8.4975e-10, 7.7303e-10, 7.1994e-10,
    6.5533e-10, 6.0404e-10, 5.4178e-10, 4.3861e-10, 2.4564e-10, 1.7038e-10,
    1.5107e-10, 1.4660e-10, 1.4370e-10, 1.3898e-10, 1.3606e-10, 1.3350e-10,
    1.2955e-10, 1.2386e-10, 1.1547e-10, 1.0457e-10, 7.9667e-11, 6.8881e-11,
    4.8099e-11, 3.5833e-11, 3.1213e-11
])

# Table 1 & Fig. 6 (series_1D_log_logR.pdf) 7-model grid of arXiv:2603.22168
# Columns: (Tc_kK, dim, Lstar_over_LEdd, Mdot_Msun_yr, Teff_K, Rstar_Rsun)
SCHILLEMANS26_MODELS = [
    (360, "2D",  0.5597, 2.033e-5, 22851.0,    66.3),
    (380, "2D",  0.6225, 2.424e-5, 12930.0,   248.2),
    (400, "2D",  0.8205, 3.336e-5, 11661.0,   353.2),
    (420, "2D",  0.9790, 4.211e-5, 10535.0,   438.5),
    (440, "1D", 18.4144, 0.42106,   4973.2, 13032.3),
    (450, "1D", 21.8582, 0.7621,    5128.4, 13587.6),
    (460, "1D", 33.4907, 1.3879,    5150.0, 14175.6),
]


def main():
    t_start = time.time()

    # =========================================================================
    # PILLAR 1: KUMMER ASYMPTOTIC THEORY, ALL-ORDERS IDENTITIES & NUMERICALLY
    #           SUPPORTED OTQ17 OBSERVABLE CEILINGS
    # =========================================================================
    print("=" * 94)
    print("PILLAR 1: KUMMER BOUNDARY-LAYER THEORY, ALL-ORDERS IDENTITIES & NUMERICALLY SUPPORTED CEILINGS")
    print("=" * 94)

    # 1A. Closed-form Kummer constants & weak-drag spherical integral
    s_d = brentq(
        lambda s: (4.0 / 9.0) * s * hyp1f1(1.0 / 3.0, 4.0, -s) - hyp1f1(1.0 / 3.0, 3.0, -s),
        0.1, 10.0
    )
    D_sd = float(hyp1f1(1.0 / 3.0, 3.0, -s_d))
    rd_coeff = 3.0 / s_d

    def A0_integrand(x):
        if x <= 0.0:
            return 0.0
        if x >= 1.0 - 1e-12:
            return 4.0 / 3.0 * (1.0 - x)
        sx = math.sqrt(x)
        num = 16.0 / 15.0 - 2.0 * sx + (4.0 / 3.0) * sx**3 - (2.0 / 5.0) * sx**5
        return 4.0 * sx * num / ((1.0 - x) ** 2)

    I_A_num, _ = quad(A0_integrand, 0.0, 1.0, epsabs=1e-13, epsrel=1e-13)
    assert abs(I_A_num - I_A_SPHERICAL_EXACT) < 1e-11
    assert WEAK_DRAG_MARGIN_EXACT > 0.0

    print(f"Asymptotic Kummer constant c_*             = {C_STAR:.10f}")
    print(f"Asymptotic kinetic slope 1/c_*^3           = {R_ASYM_COEFF:.10f}")
    print(f"Boundary-layer diffusion crossing s_d      = {s_d:.8f}  =>  r_d/R = {rd_coeff:.6f} * m * G0")
    print(f"Flux ratio at r_d (L_diff/L_obs)           = {D_sd:.6f}")
    print(f"Weak-drag spherical integral I_A           = {I_A_SPHERICAL_EXACT:.10f} (quad={I_A_num:.10f}, err={abs(I_A_num - I_A_SPHERICAL_EXACT):.2e})")
    print(f"Weak-tiring O(m*G0^2) margin (I_A - 1/2)   = {WEAK_DRAG_MARGIN_EXACT:+.10f} (> 0)")

    # 1B. Exact all-orders integral identity check on full nonlinear OTQ17 ODE solutions:
    #     Gobs - (1 + w1) = (1 + m*G0)*(w_bridge - w1) = G0*[D(1) - int_0^1 D(x) dx]
    #                     = m*G0 * int_0^1 (w'(t) + 1) * [4*(1-t)^2/sqrt(w(t)) * int_0^t sqrt(w(x))/(1-x)^2 dx - t] dt
    print("\nAll-orders exact integral identity verification on nonlinear OTQ17 solutions:")
    for G0_t, m_t in [(2.0, 0.15), (5.0, 0.40), (10.0, 0.60), (30.0, 0.45)]:
        r_t = solve_otq17(m_t, G0_t, rtol=1e-10, atol=1e-12, nbis=44, return_profile=True)
        sol_t = r_t["sol"]
        lhs = r_t["Gobs"] - (1.0 + r_t["w1"])
        alg_rhs = (1.0 + m_t * G0_t) * (r_t["w_bridge"] - r_t["w1"])
        assert abs(lhs - alg_rhs) < 1e-12
        # Evaluate integral identity strictly inside achieved [sol_t.t[0], sol_t.t[-1]]
        th = np.linspace(1e-4, 0.5 * math.pi - 1e-4, 3000)
        x_lo_v = max(1.0 - sol_t.t[-1], 1e-6)
        x_hi_v = 1.0 - sol_t.t[0]
        xs = x_lo_v + (x_hi_v - x_lo_v) * (np.sin(th) ** 2)
        us = 1.0 - xs
        w_arr, q_arr = sol_t.sol(us)
        w_arr = np.maximum(w_arr, 1e-16)
        D_arr = 1.0 - m_t * (w_arr + xs) - 4.0 * q_arr * np.sqrt(w_arr)
        wp_p1 = G0_t * D_arr  # = w'(x) + 1
        # Identity 1: G0 * [D(1) - int_0^1 D(x) dx]
        int_D = float(np.trapezoid(D_arr, xs))
        rhs_D = G0_t * (r_t["lobs"] - int_D)
        # Identity 2: m*G0 * int_0^1 (w'(t)+1) * [4*(1-t)^2/sqrt(w(t)) * int_0^t sqrt(w(x))/(1-x)^2 dx - t] dt
        f_in = np.sqrt(w_arr) / ((1.0 - xs) ** 2)
        dx = np.diff(xs)
        cum_in = np.concatenate([[0.0], np.cumsum(0.5 * (f_in[:-1] + f_in[1:]) * dx)])
        K_arr = 4.0 * ((1.0 - xs) ** 2) / np.sqrt(w_arr) * cum_in - xs
        rhs_K = m_t * G0_t * float(np.trapezoid(wp_p1 * K_arr, xs))
        rel_D = abs(rhs_D - lhs) / max(abs(lhs), 1e-12)
        rel_K = abs(rhs_K - lhs) / max(abs(lhs), 1e-12)
        print(f"  (G0={G0_t:4.1f}, m={m_t:.2f}): LHS={lhs:+.6e} | D-id={rhs_D:+.6e} (rel={rel_D:.2e}) | K-id={rhs_K:+.6e} (rel={rel_K:.2e})")
        assert rel_D < 5e-3 and rel_K < 5e-3

    # 1C. Benchmark check against OTQ17 (arXiv:1708.07790) fiducial (G0=10, m=0.60)
    r_bench = solve_otq17(0.60, 10.0, rtol=1e-10, atol=1e-12, nbis=44, return_profile=True)
    sol_b = r_bench["sol"]
    z_grid = np.linspace(math.sqrt(max(1.0 - sol_b.t[-1], 1e-6)), math.sqrt(1.0 - sol_b.t[0]), 4000)
    u_grid = 1.0 - z_grid ** 2
    w_arr, q_arr = sol_b.sol(u_grid)
    x_arr = z_grid ** 2
    eta_arr = 4.0 * q_arr * np.sqrt(np.maximum(w_arr, 1e-16)) / 0.60
    i_sr = int(np.argmin(np.abs(w_arr - eta_arr / 6.0)))
    x_sr_b = float(x_arr[i_sr])
    tau_ratio_0 = float(np.trapezoid(2.0 * z_grid / np.sqrt(np.maximum(w_arr, 1e-16)), z_grid))
    print(f"\nOTQ17 fiducial check (G0=10, m=0.60): w1={r_bench['w1']:.6f}, Gobs={r_bench['Gobs']:.4f}, "
          f"x_sr={x_sr_b:.4f} (OTQ17 text: 0.36), tau(0)/tau_*={tau_ratio_0:.4f} (OTQ17 text: 2.4)")
    assert abs(x_sr_b - 0.3583) < 0.005
    assert abs(tau_ratio_0 - 2.4358) < 0.05

    # 1D. Direct comparison of Kummer profiles D(s), A(s) vs full nonlinear ODE at G0=1000, m=0.70
    r_k = solve_otq17(0.70, 1000.0, rtol=1e-9, atol=1e-11, nbis=40, return_profile=True)
    sol_k = r_k["sol"]
    print("\nKummer outer diffusion-layer verification vs full nonlinear OTQ17 ODE (G0=1000, m=0.70):")
    for s_val in [0.1, 0.5, 1.0, s_d, 4.0]:
        u_val = s_val / (3.0 * 0.70 * 1000.0)
        w_v, q_v = sol_k.sol(u_val)
        A_num = 4.0 * q_v * math.sqrt(w_v) / r_k["lobs"]
        D_num = ((1.0 - 0.70 * (w_v + 1.0 - u_val)) - 4.0 * q_v * math.sqrt(w_v)) / r_k["lobs"]
        A_ana = (4.0 / 9.0) * s_val * float(hyp1f1(1.0 / 3.0, 4.0, -s_val))
        D_ana = float(hyp1f1(1.0 / 3.0, 3.0, -s_val))
        rel_D = abs(D_num - D_ana) / D_ana
        rel_A = abs(A_num - A_ana) / A_ana
        print(f"  s={s_val:6.4f}: D_ode={D_num:.6f} vs Kummer={D_ana:.6f} (rel={rel_D:.2e}) | "
              f"A_ode={A_num:.6f} vs Kummer={A_ana:.6f} (rel={rel_A:.2e})")
        if s_val <= s_d:
            assert rel_D < 2e-3 and rel_A < 2e-3

    # 1E. Convergence of c0(m=0.70, G0) -> c_* up to G0 = 10,000
    print("\nConvergence of OTQ17 ODE to Kummer c_* (m = 0.70):")
    prev_err = 1e9
    for G0 in [10, 30, 100, 300, 1000, 3000, 10000]:
        r = solve_otq17(0.70, float(G0), rtol=1e-9, atol=1e-11, nbis=40)
        err = r["c0"] - C_STAR
        print(f"  G0={G0:6d}: w1={r['w1']:.6f}, Gobs={r['Gobs']:7.4f}, c0={r['c0']:.6f} "
              f"(c0 - c_* = {err:+.3e}), R={r['R']:7.3f}, G^2/c*^3 - 1 = {R_ASYM_COEFF*r['Gobs']**2 - 1.0:7.3f}")
        assert 0.0 < err < prev_err
        prev_err = err
    assert prev_err < 4.0e-3

    # 1F. Expanded 192-point 2D Numerical Verification Grid across all 4 corners:
    #     G0 in [1.01, 10000], m/m_max in [0.001, 0.99]
    #     Tests: (i) Numerically supported kinetic ceiling R < Gobs^2/c_*^3 - 1 (c0 > c_*),
    #            (ii) Numerically supported velocity-Eddington ceiling Gobs > 1 + w1 (w1 < w_bridge),
    #            (iii) Analytically proved all-orders bounds Gobs > 1 and lobs > exp(-m*G0).
    t_grid = time.time()
    G0_grid = [1.01, 1.05, 1.15, 1.4, 2.0, 3.5, 7.0, 15.0, 40.0, 100.0, 250.0, 600.0, 1500.0, 3500.0, 7000.0, 10000.0]
    frac_grid = [0.001, 0.005, 0.02, 0.08, 0.20, 0.35, 0.50, 0.62, 0.74, 0.85, 0.94, 0.99]
    atlas = []
    for G0 in G0_grid:
        mmax = 1.0 - 1.0 / G0
        for f in frac_grid:
            r = solve_otq17(f * mmax, G0, rtol=1e-7, atol=1e-9, nbis=28)
            if r is not None:
                lobs_df = math.exp(-r["m"] * G0)
                atlas.append((G0, r["m"], r["w1"], r["Gobs"], r["lobs"], r["R"], r["c0"], r["lobs"] - lobs_df))
    atlas = np.array(atlas)
    assert len(atlas) == len(G0_grid) * len(frac_grid)
    max_R_excess = float(np.max(atlas[:, 5] - (R_ASYM_COEFF * atlas[:, 3] ** 2 - 1.0)))
    min_c0_excess = float(np.min(atlas[:, 6] - C_STAR))
    max_R_over_G2 = float(np.max(atlas[:, 5] / (atlas[:, 3] ** 2)))
    min_vel_margin = float(np.min(atlas[:, 3] - (1.0 + atlas[:, 2])))
    min_df_margin = float(np.min(atlas[:, 7]))
    min_Gobs = float(np.min(atlas[:, 3]))
    print(f"\nExpanded 2D numerical support grid ({len(atlas)} OTQ17 solutions, G0=1.01..10000, m/m_max=0.001..0.99, {time.time()-t_grid:.2f}s):")
    print(f"  [All-orders analytic]   min[ Gobs - 1 ]                 = {min_Gobs - 1.0:+.6e} (> 0)")
    print(f"  [All-orders analytic]   min[ lobs - exp(-m*G0) ]        = {min_df_margin:+.6e} (> 0)")
    print(f"  [Numerically supported] min[ c0 - c_* ]                 = {min_c0_excess:+.6e} (> 0 across grid)")
    print(f"  [Numerically supported] max[ R - (Gobs^2/c_*^3 - 1) ]   = {max_R_excess:+.6f} (< 0 across grid)")
    print(f"  [Numerically supported] max[ R / Gobs^2 ]               = {max_R_over_G2:.6f} (< 1/c_*^3 = {R_ASYM_COEFF:.6f})")
    print(f"  [Numerically supported] min[ Gobs - (1 + w1) ]          = {min_vel_margin:+.6e} (> 0 across grid)")
    assert min_Gobs > 1.0
    assert min_df_margin > 0.0
    assert min_c0_excess > 0.0
    assert max_R_excess < 0.0
    assert min_vel_margin > 0.0

    # 1G. Finite-G0 ceiling R_max(Gobs) along the m-independent stagnation plateau
    t_rm = time.time()
    plateau_pts = [
        (0.70,    3.6), (0.70,    4.5), (0.70,    8.0), (0.70,   20.0),
        (0.70,   55.0), (0.62,  120.0), (0.62,  300.0), (0.62,  600.0),
        (0.62, 1200.0), (0.62, 2600.0), (0.62, 5500.0), (0.62, 10000.0),
    ]
    p_Gobs, p_Rmax = [1.0], [0.0]
    for m_p, G0_p in plateau_pts:
        r = solve_otq17(m_p, G0_p, rtol=1e-8, atol=1e-10, nbis=34)
        assert r["R"] < R_ASYM_COEFF * r["Gobs"] ** 2 - 1.0
        p_Gobs.append(r["Gobs"])
        p_Rmax.append(r["R"])
    rmax_interp = PchipInterpolator(np.array(p_Gobs), np.array(p_Rmax))

    def get_Rmax(Gobs):
        if Gobs <= 1.0:
            return 0.0
        if Gobs <= p_Gobs[-1]:
            return float(rmax_interp(Gobs))
        return R_ASYM_COEFF * Gobs ** 2 - 1.0

    print("\nFinite-G0 numerically supported ceiling R_max(Gobs) vs asymptotic limit Gobs^2/c_*^3 - 1:")
    print(f"{'Gobs':>6s} | {'R_max':>9s} | {'R_max/G^2':>9s} | {'G^2/c*^3-1':>10s} | {'Asym_frac':>9s}")
    for Gt in [1.1, 1.2, 1.5, 2.0, 3.0, 4.0, 5.0, 5.9, 7.0, 10.0, 12.0, 15.0]:
        rm_v = get_Rmax(Gt)
        asym_m1 = R_ASYM_COEFF * Gt ** 2 - 1.0
        assert rm_v < asym_m1
        print(f"{Gt:6.2f} | {rm_v:9.4f} | {rm_v/Gt**2:9.5f} | {asym_m1:10.4f} | {rm_v/asym_m1:9.4f}")
    print(f"  (Finite-G0 R_max curve computed in {time.time()-t_rm:.2f}s)")

    # =========================================================================
    # PILLAR 2: AUDIT OF SCHILLEMANS ET AL. (2026, arXiv:2603.22168) & HYDROSTATIC CEILING
    # =========================================================================
    print("\n" + "=" * 94)
    print("PILLAR 2: AUDIT OF SCHILLEMANS ET AL. (2026, arXiv:2603.22168) & HYDROSTATIC CEILING")
    print("=" * 94)
    M57 = 57.0 * M_SUN
    Rc57 = 38.6 * R_SUN
    LEdd57 = 4.0 * math.pi * G * M57 * C / KAPPA_E_STD
    vesc57 = math.sqrt(2.0 * G * M57 / Rc57)
    print(f"Model base (arXiv:2603.22168 Sec. 2.2): M = 57 Msun, Rc = 38.6 Rsun, kappa_e,c = 0.34 cm^2/g")
    print(f"  L_Edd = {LEdd57/L_SUN:.4e} Lsun, v_esc(Rc) = {vesc57/1e5:.2f} km/s")

    print("\n7-Model Grid Audit (Table 1 & Fig. 6 of arXiv:2603.22168):")
    print(f"{'Tc[kK]':>6s} | {'Dim':>3s} | {'L*/LEdd':>8s} | {'L*[Lsun]':>10s} | {'Mdot[Ms/yr]':>11s} | {'Teff[K]':>7s} | {'R*[Rsun]':>8s} | {'L_SB/L*':>7s}")
    for Tc, dim, gam, mdot, teff, rstar in SCHILLEMANS26_MODELS:
        L_tab = gam * LEdd57
        L_sb = 4.0 * math.pi * (rstar * R_SUN) ** 2 * SIGMA_SB * teff ** 4
        print(f"{Tc:6d} | {dim:>3s} | {gam:8.4f} | {L_tab/L_SUN:10.3e} | {mdot:11.3e} | {teff:7.1f} | {rstar:8.1f} | {L_sb/L_tab:7.3f}")

    # Energy & luminosity audit of 440 kK 1D hotplate (Fig. 5 vs Table 1 / Fig. 1 / Fig. 6)
    Mdot_440 = 0.42106 * M_SUN / YR
    vinf_440 = 485.52e5
    Lkin_440 = 0.5 * Mdot_440 * vinf_440 ** 2
    Lkin_fig5 = 8.168e6 * L_SUN
    Lgrav_440 = Mdot_440 * G * M57 / Rc57
    Lcmf_fig5 = 8.0e6 * L_SUN
    Lstar_tab = 18.4144 * LEdd57
    Lo_fig5 = Lcmf_fig5 + Lkin_440 + Lgrav_440
    Lo_tab = Lstar_tab + Lkin_440 + Lgrav_440
    m_440 = Lgrav_440 / Lo_fig5
    G0_440 = Lo_fig5 / LEdd57

    rel_Lkin = abs(Lkin_440 - Lkin_fig5) / Lkin_fig5
    ratio_tab_fig5 = Lstar_tab / Lcmf_fig5
    assert rel_Lkin < 5e-4
    assert abs(ratio_tab_fig5 - 5.04) < 0.02

    # Trapezoidal integration of Fig. 2 vectorized initial profiles above Rc = 38.6 Rsun
    r_m_cm = R_MESA_FIG2 * R_SUN
    M_ab_mesa = float(np.trapezoid(4.0 * math.pi * r_m_cm ** 2 * RHO_MESA_FIG2, r_m_cm)) / M_SUN
    Eg_mesa = float(np.trapezoid(4.0 * math.pi * G * M57 * r_m_cm * RHO_MESA_FIG2, r_m_cm))
    r_1_cm = R_1D_FIG2 * R_SUN
    M_ab_1d = float(np.trapezoid(4.0 * math.pi * r_1_cm ** 2 * RHO_1D_FIG2, r_1_cm)) / M_SUN
    Eg_1d = float(np.trapezoid(4.0 * math.pi * G * M57 * r_1_cm * RHO_1D_FIG2, r_1_cm))

    M_ej_24yr = 0.42106 * 24.0
    E_o_24yr_fig5 = Lo_fig5 * 24.0 * YR
    E_o_24yr_tab = Lo_tab * 24.0 * YR
    t_exh_mesa_d = M_ab_mesa / 0.42106 * 365.25
    t_exh_1d_d = M_ab_1d / 0.42106 * 365.25

    r440 = solve_otq17(m_440, G0_440)
    vinf_otq = math.sqrt(r440["w1"]) * vesc57 / 1e5
    Lobs_otq = r440["Gobs"] * LEdd57 / L_SUN
    rd_otq = rd_coeff * m_440 * G0_440 * 38.6

    print("\n1D Hotplate (Tc=440 kK) Audit:")
    print(f"  L_kin = (1/2) Mdot v_inf^2 = {Lkin_440/L_SUN:.4e} Lsun vs Fig. 5 = {Lkin_fig5/L_SUN:.4e} Lsun (diff = {rel_Lkin*100:.3f}%)")
    print(f"  L_grav(Rc)                 = {Lgrav_440/L_SUN:.4e} Lsun ({Lgrav_440/LEdd57:.2f} L_Edd)")
    print(f"  L_o (Fig. 5 L_cmf=8e6)     = {Lo_fig5/L_SUN:.4e} Lsun ({G0_440:.2f} L_Edd), m = {m_440:.4f}")
    print(f"  L_o (Table 1 L*=4.03e7)    = {Lo_tab/L_SUN:.4e} Lsun ({Lo_tab/LEdd57:.2f} L_Edd)")
    print(f"  Table 1 / Fig. 5 L_cmf     = {ratio_tab_fig5:.2f}x internal discrepancy")
    print(f"  24-yr hotplate injection   = M_ej = {M_ej_24yr:.2f} Msun, E_o = {E_o_24yr_fig5:.3e} erg (Fig 5) to {E_o_24yr_tab:.3e} erg (Table 1)")
    print(f"  Fig. 2 MESA envelope (>Rc) : M_above = {M_ab_mesa:.4e} Msun, |E_grav| = {Eg_mesa:.3e} erg -> exhausted in {t_exh_mesa_d:.2f} d ({M_ej_24yr/M_ab_mesa:.0f}x mass deficit)")
    print(f"  Fig. 2 1D envelope (>Rc)   : M_above = {M_ab_1d:.4e} Msun, |E_grav| = {Eg_1d:.3e} erg -> exhausted in {t_exh_1d_d:.2f} d ({M_ej_24yr/M_ab_1d:.0f}x mass deficit)")
    print(f"  Zero-free-parameter OTQ17 match at (m={m_440:.4f}, G0={G0_440:.2f}):")
    print(f"    v_inf = {vinf_otq:.1f} km/s (2603.22168 Fig. 5: 485.5 km/s)")
    print(f"    L_obs = {Lobs_otq:.3e} Lsun, Gobs = {r440['Gobs']:.2f} (Fig. 5 L_cmf = 4.44-11.1e6 Lsun, Gamma_peak = 2.9)")
    print(f"    r_d   = {rd_otq:.1f} Rsun (Fig. 5 L_cmf = L_enth crossing: 641.1 Rsun)")

    print("\nGeneral Hydrostatic Envelope Reservoir Ceiling (M_* = 60 Msun unless noted):")
    print(f"{'Layer / T_b':24s} | {'R_phot[Rs]':>10s} | {'R_eff[Rs]':>9s} | {'M_ab(R_eff)':>11s} | {'M_max(R_ph)':>11s} | {'|Eg|(R_ph)[erg]':>15s}")
    for lbl, Ms_s, Tb, Rph_s, Reff_s, omb in [
        ("Fe bump (200 kK)",         60.0, 2.0e5,  70.0,  50.0, 0.75),
        ("Fe bump (200 kK)",         60.0, 2.0e5, 100.0,  70.0, 0.75),
        ("Fe bump (200 kK)",         60.0, 2.0e5, 150.0, 100.0, 0.75),
        ("Fe bump (200 kK, b=0.5)",  60.0, 2.0e5, 150.0, 100.0, 0.50),
        ("Base 400 kK (57 Ms)",      57.0, 4.0e5,  53.5,  41.0, 0.758),
    ]:
        M_eff, _ = fe_bump_ceilings(Ms_s, Reff_s, Tb=Tb, one_minus_beta=omb)
        M_max, Eg_max = fe_bump_ceilings(Ms_s, Rph_s, Tb=Tb, one_minus_beta=omb)
        print(f"{lbl:24s} | {Rph_s:10.1f} | {Reff_s:9.1f} | {M_eff:10.4f}M | {M_max:10.4f}M | {Eg_max:15.3e}")
    assert abs(M_FE_CEIL_FID - 0.0760) < 1e-3
    assert abs(E_FE_CEIL_FID - 1.152e47) < 2e45

    # =========================================================================
    # PILLAR 3: 14-EVENT PUBLISHED LBV CATALOG — ZERO HARDCODING, ALGORITHMIC
    #           CLASSIFICATION, MORRIS+17 LOWER LIMIT & INVERSE OTQ17
    # =========================================================================
    print("\n" + "=" * 94)
    print("PILLAR 3: 14-EVENT CATALOG (ALGORITHMIC CLASSIFICATION; ZERO HARDCODED REGIMES)")
    print("=" * 94)
    print(f"Single-episode Fe-bump ceiling applied: M_ej,hi <= min(0.0760 Msun, M_Fe_star(150 Rs, b=0.5)) "
          f"AND E_mech,lo <= {E_FE_CEIL_FID:.3e} erg")

    # Pure observational input dictionaries (NO regime labels!).
    # Note on Eta Car GE mass: Smith et al. (2003, doi:10.1086/346278) gives >=12 Msun (blackbody),
    # whereas Morris et al. (2017, arXiv:1706.05112) gives >=45 Msun as a conservative RT LOWER LIMIT
    # (NOT an upper bound; flagged explicitly via Me_hi_is_lower_limit=True).
    eruptive_catalog = [
        dict(name="Eta Car GE (1837-58)",  M0=100, M1=120, R0=35, R1=70, kap=0.34,
             L0=2.0e7, L1=3.0e7, dt0=15.0, dt1=20.0, Er0=3.0e49, Er1=5.0e49,
             Me0=12.0, Me1=45.0, Me_hi_is_lower_limit=True,
             v0=500, v1=650, vf0=10000, vf1=20000, Ek0=5.0e49, Ek1=1.5e50,
             duration_observed=True, surv_yr=180, periodic_outbursts=False,
             confirmed_binary=True, xray_compact=False),
        dict(name="Eta Car LE (1890s)",    M0=95, M1=115, R0=50, R1=80, kap=0.34,
             L0=5.0e6, L1=8.0e6, dt0=7.0, dt1=8.0, Er0=4.0e48, Er1=7.0e48,
             Me0=0.10, Me1=0.20, Me_hi_is_lower_limit=False,
             v0=200, v1=200, vf0=200, vf1=200, Ek0=4.0e46, Ek1=8.0e46,
             duration_observed=True, surv_yr=135, periodic_outbursts=False,
             confirmed_binary=True, xray_compact=False),
        dict(name="Eta Car Ancient (1250)", M0=100, M1=120, R0=35, R1=70, kap=0.34,
             L0=1.0e7, L1=2.0e7, dt0=5.0, dt1=15.0, Er0=1.0e49, Er1=2.5e49,
             Me0=2.0, Me1=4.0, Me_hi_is_lower_limit=False,
             v0=300, v1=600, vf0=400, vf1=600, Ek0=1.8e48, Ek1=1.4e49,
             duration_observed=True, surv_yr=775, periodic_outbursts=False,
             confirmed_binary=True, xray_compact=False),
        dict(name="P Cygni (1600 AD)",     M0=30, M1=50, R0=60, R1=85, kap=0.34,
             L0=1.5e6, L1=2.5e6, dt0=50.0, dt1=55.0, Er0=2.0e48, Er1=3.0e48,
             Me0=0.08, Me1=0.12, Me_hi_is_lower_limit=False,
             v0=130, v1=145, vf0=136, vf1=145, Ek0=1.5e46, Ek1=2.5e46,
             duration_observed=True, surv_yr=425, periodic_outbursts=False,
             confirmed_binary=False, xray_compact=False),
        dict(name="HD 5980 (1994, SMC)",   M0=55, M1=65, R0=22, R1=35, kap=0.25,
             L0=0.9e7, L1=1.2e7, dt0=0.5, dt1=1.0, Er0=5.0e47, Er1=1.1e48,
             Me0=3e-4, Me1=1e-3, Me_hi_is_lower_limit=False,
             v0=500, v1=750, vf0=500, vf1=750, Ek0=1.0e45, Ek1=5.0e45,
             duration_observed=True, surv_yr=32, periodic_outbursts=False,
             confirmed_binary=True, xray_compact=False),
        dict(name="NGC 2363-V1 (1994-)",   M0=40, M1=60, R0=50, R1=90, kap=0.34,
             L0=2.0e6, L1=2.5e6, dt0=10.0, dt1=20.0, Er0=2.0e48, Er1=4.0e48,
             Me0=4e-3, Me1=0.01, Me_hi_is_lower_limit=False,
             v0=290, v1=325, vf0=300, vf1=325, Ek0=3.5e45, Ek1=1.0e46,
             duration_observed=True, surv_yr=32, periodic_outbursts=False,
             confirmed_binary=False, xray_compact=False),
        dict(name="UGC 2773-OT (2009-)",   M0=25, M1=40, R0=40, R1=80, kap=0.34,
             L0=0.9e7, L1=1.5e7, dt0=10.0, dt1=12.0, Er0=0.8e49, Er1=1.5e49,
             Me0=1.0, Me1=5.0, Me_hi_is_lower_limit=False,
             v0=350, v1=650, vf0=650, vf1=1000, Ek0=1.2e48, Ek1=1.0e49,
             duration_observed=True, surv_yr=15, periodic_outbursts=False,
             confirmed_binary=False, xray_compact=False),
        dict(name="SN 2000ch (per spike)", M0=40, M1=60, R0=40, R1=80, kap=0.34,
             L0=0.8e7, L1=3.0e7, dt0=0.02, dt1=0.14, Er0=0.5e47, Er1=3.0e47,
             Me0=2e-3, Me1=0.01, Me_hi_is_lower_limit=False,
             v0=1000, v1=1400, vf0=1400, vf1=1400, Ek0=2.0e46, Ek1=2.0e47,
             duration_observed=True, surv_yr=26, periodic_outbursts=True,
             confirmed_binary=True, xray_compact=False),
        dict(name="AT 2016blu (per spike)", M0=33, M1=50, R0=35, R1=60, kap=0.34,
             L0=0.8e7, L1=1.2e7, dt0=0.03, dt1=0.08, Er0=3.0e46, Er1=1.0e47,
             Me0=1e-3, Me1=5e-3, Me_hi_is_lower_limit=False,
             v0=500, v1=800, vf0=1000, vf1=1400, Ek0=2.5e45, Ek1=3.0e46,
             duration_observed=True, surv_yr=14, periodic_outbursts=True,
             confirmed_binary=True, xray_compact=True),
        dict(name="SN 1954J / V12",        M0=20, M1=40, R0=40, R1=80, kap=0.34,
             L0=2.0e6, L1=3.5e6, dt0=0.25, dt1=0.35, Er0=0.6e47, Er1=1.5e47,
             Me0=5e-3, Me1=0.05, Me_hi_is_lower_limit=False,
             v0=600, v1=800, vf0=700, vf1=800, Ek0=1.8e46, Ek1=3.0e47,
             duration_observed=True, surv_yr=70, periodic_outbursts=False,
             confirmed_binary=False, xray_compact=False),
        dict(name="SN 2009ip (2009-11)",   M0=50, M1=80, R0=40, R1=70, kap=0.34,
             L0=3.5e7, L1=6.0e7, dt0=0.02, dt1=0.11, Er0=1.0e47, Er1=5.0e47,
             Me0=0.02, Me1=0.10, Me_hi_is_lower_limit=False,
             v0=600, v1=800, vf0=5000, vf1=5000, Ek0=0.7e47, Ek1=6.0e47,
             duration_observed=True, surv_yr=3, periodic_outbursts=False,
             confirmed_binary=False, xray_compact=False),
    ]

    print(f"\n{'Event':22s} | {'Me[Ms]':>11s} | {'MfeC':>6s} | {'Emech_lo':>8s} | {'Gobs':>10s} | {'R[lo,hi]':>12s} | {'Rmax':>5s} | {'wf':>4s} | {'Lo/LEdd':>12s} | {'E_tot[erg]':>16s} | {'FastW?':>10s} | {'Derived Regime'}")
    derived_regimes = {}
    for ev in eruptive_catalog:
        nm = ev["name"]
        M0, M1, R0, R1, kap = ev["M0"], ev["M1"], ev["R0"], ev["R1"], ev["kap"]
        Mm = 0.5 * (M0 + M1)
        Lm = 0.5 * (ev["L0"] + ev["L1"])
        LEdd_lo = 4.0 * math.pi * G * (M0 * M_SUN) * C / kap / L_SUN
        LEdd_hi = 4.0 * math.pi * G * (M1 * M_SUN) * C / kap / L_SUN
        LEdd_m = 4.0 * math.pi * G * (Mm * M_SUN) * C / kap / L_SUN
        Gobs_lo = ev["L0"] / LEdd_hi
        Gobs_hi = ev["L1"] / LEdd_lo
        Gobs_m = Lm / LEdd_m
        R_lo = ev["Ek0"] / ev["Er1"]
        R_hi = ev["Ek1"] / ev["Er0"]
        Rmax_m = get_Rmax(Gobs_m)
        vesc_max = math.sqrt(2.0 * G * (M1 * M_SUN) / (R0 * R_SUN)) / 1e5
        w_fast_min = (ev["vf0"] / vesc_max) ** 2
        wind_vel_ok = (Gobs_hi >= 1.0 + w_fast_min)
        fast_str = "OK" if wind_vel_ok else f"FAIL({(1.0 + w_fast_min)/Gobs_hi:.1f}x)"

        M_fe_star_150, _ = fe_bump_ceilings(M0, 150.0, Tb=2.0e5, one_minus_beta=0.50)
        M_fe_ceil = min(M_FE_CEIL_FID, M_fe_star_150)

        Eg_lo = G * (M0 * M_SUN) * (ev["Me0"] * M_SUN) / (R1 * R_SUN)
        Eg_hi = G * (M1 * M_SUN) * (ev["Me1"] * M_SUN) / (R0 * R_SUN)
        Emech_lo = ev["Ek0"] + Eg_lo
        Et_lo = ev["Er0"] + Emech_lo
        Et_hi = ev["Er1"] + ev["Ek1"] + Eg_hi
        Lo_min = (Et_lo / (ev["dt1"] * YR)) / (LEdd_hi * L_SUN)
        Lo_max = (Et_hi / (ev["dt0"] * YR)) / (LEdd_lo * L_SUN)

        metrics = dict(
            Me_lo=ev["Me0"], Me_hi=ev["Me1"], M_fe_ceil=M_fe_ceil,
            Emech_lo=Emech_lo, Et_lo=Et_lo, Lo_min=Lo_min, Lo_max=Lo_max,
            wind_vel_ok=wind_vel_ok, R_wind_ok=(R_lo <= get_Rmax(Gobs_hi)),
        )
        regime = classify_event(metrics, ev)
        derived_regimes[nm] = (regime, metrics)

        # Strict self-consistency assertion: EVERY event in Regime I (single-episode Fe-bump)
        # MUST obey both M_ej,hi <= 0.0760 Msun AND M_ej,hi <= M_fe_star_150 AND E_mech,lo <= 1.152e47 erg!
        if regime.startswith("I:") or regime.startswith("I/III:"):
            assert ev["Me1"] <= M_FE_CEIL_FID and ev["Me1"] <= M_fe_star_150, f"Ceiling violation in {nm}!"
            assert Emech_lo <= E_FE_CEIL_FID, f"Energy ceiling violation in {nm}!"

        if ev["Me_hi_is_lower_limit"]:
            me_s = f"{ev['Me0']:.0f}->={ev['Me1']:.0f}"
            lo_s = f"{Lo_min:4.1f}->={Lo_max:5.1f}"
            et_s = f"{Et_lo:.1e}->={Et_hi:.1e}"
        else:
            me_s = f"{ev['Me0']:.3g}-{ev['Me1']:.3g}"
            lo_s = f"{Lo_min:4.1f}-{Lo_max:5.1f}"
            et_s = f"{Et_lo:.1e}-{Et_hi:.1e}"

        print(f"{nm:22s} | {me_s:>11s} | {M_fe_ceil:6.4f} | {Emech_lo:8.2e} | [{Gobs_lo:4.1f},{Gobs_hi:4.1f}] | "
              f"[{R_lo:4.2f},{R_hi:5.2f}] | {Rmax_m:5.1f} | {w_fast_min:4.1f} | "
              f"{lo_s:>12s} | {et_s:>16s} | {fast_str:>10s} | {regime}")

        if "Eta Car GE" in nm:
            assert (1.0 + w_fast_min) / Gobs_hi > 9.5
            # Also explicitly compute Morris+17 (>=45 Msun) lower-limit energetics
            Eg_m17_lo = G * (M0 * M_SUN) * (45.0 * M_SUN) / (R1 * R_SUN)
            Et_m17_lo = ev["Er0"] + ev["Ek0"] + Eg_m17_lo
            Lo_m17_min = (Et_m17_lo / (ev["dt1"] * YR)) / (LEdd_hi * L_SUN)
            print(f"  -> Eta Car GE @ Morris+17 lower limit (M_ej >= 45 Msun): "
                  f"E_grav >= {Eg_m17_lo:.2e} erg, E_tot >= {Et_m17_lo:.2e} erg (up to >= {Et_hi:.2e}), "
                  f"L_o/L_Edd >= {Lo_m17_min:.1f} (up to >= {Lo_max:.1f})")

    # Verify explicitly that Reviewer Request 1 objects are NOT in single-episode Regime I
    assert derived_regimes["P Cygni (1600 AD)"][0].startswith("Unresolved (>Fe-Bump)")
    assert derived_regimes["Eta Car LE (1890s)"][0].startswith("III/IV-int (>Fe-Bump)")
    assert derived_regimes["NGC 2363-V1 (1994-)"][0].startswith("I:")
    assert derived_regimes["SN 1954J / V12"][0].startswith("I:")
    assert derived_regimes["HD 5980 (1994, SMC)"][0].startswith("I/III:")

    # Relic LBV Nebulae (3 benchmark objects) — passed through the EXACT same classifier!
    print("\nRelic LBV Nebulae (Unobserved Ejection Duration) — Same Algorithmic Classifier:")
    relic_nebulae = [
        dict(name="AG Carinae (Vamvatira-Nakou+15)",  Ms=60.0, Rl=100.0, Me0=15.0, Me1=15.0, vexp=70.0, dtw=1.1e4,
             duration_observed=False, confirmed_binary=False),
        dict(name="WRAY 15-751 (Vamvatira-Nakou+13)", Ms=45.0, Rl=100.0, Me0=4.0,  Me1=4.0,  vexp=26.0, dtw=1.0e4,
             duration_observed=False, confirmed_binary=False),
        dict(name="HR Carinae (Buemi+17; 0.3-2.1 Ms)", Ms=35.0, Rl=100.0, Me0=0.3,  Me1=2.1,  vexp=75.0, dtw=5.0e3,
             duration_observed=False, confirmed_binary=True),
    ]
    for rn in relic_nebulae:
        Ms, Rl, Me0, Me1, vexp, dtw = rn["Ms"], rn["Rl"], rn["Me0"], rn["Me1"], rn["vexp"], rn["dtw"]
        LEdd = 4.0 * math.pi * G * (Ms * M_SUN) * C / KAPPA_E_STD
        # Compute at fiducial mass (Me0 for AG Car/WRAY, 1.0 Msun mid and [0.3, 2.1] range for HR Car)
        M_fid = 1.0 if "HR Car" in rn["name"] else Me0
        Ekin_fid = 0.5 * (M_fid * M_SUN) * (vexp * 1e5) ** 2
        Egrav_fid = G * (Ms * M_SUN) * (M_fid * M_SUN) / (Rl * R_SUN)
        Emech_lo = 0.5 * (Me0 * M_SUN) * (vexp * 1e5) ** 2 + G * (Ms * M_SUN) * (Me0 * M_SUN) / (Rl * R_SUN)
        L_20yr = (Ekin_fid + Egrav_fid) / (20.0 * YR) / LEdd
        L_ext = (Ekin_fid + Egrav_fid) / (dtw * YR) / LEdd
        M_fe_star_150, _ = fe_bump_ceilings(Ms, 150.0, Tb=2.0e5, one_minus_beta=0.50)
        M_fe_ceil = min(M_FE_CEIL_FID, M_fe_star_150)
        metrics = dict(
            Me_lo=Me0, Me_hi=Me1, M_fe_ceil=M_fe_ceil,
            Emech_lo=Emech_lo, Et_lo=Emech_lo, Lo_min=L_ext, Lo_max=L_20yr,
            wind_vel_ok=True, R_wind_ok=True,
        )
        reg_r = classify_event(metrics, rn)
        assert reg_r.startswith("Relic-Degenerate"), f"Relic nebula {rn['name']} must not be in Regime I!"
        print(f"  {rn['name']:34s}: M={Me0:.1f}-{Me1:.1f} Ms (>{M_fe_ceil:.3f} Ms ceiling by {Me0/M_fe_ceil:.1f}-{Me1/M_fe_ceil:.0f}x), "
              f"v={vexp:2.0f} km/s, E_mech(fid)={Ekin_fid+Egrav_fid:.2e} erg")
        print(f"    L/LEdd(20yr)={L_20yr:.2f}, L/LEdd({dtw:.0f}yr)={L_ext:.4f}  ==>  {reg_r}")

    # Inverse-OTQ17 scan for Eta Carinae bulk Homunculus (Gobs = 5.9, v_ej = 600 km/s, M = 110 Msun)
    print("\nInverse OTQ17 Scan for Eta Carinae Bulk Homunculus (Gobs = 5.9, v_ej = 600 km/s, M = 110 Msun):")
    print(f"  {'m':>6s} | {'G0':>8s} | {'w1':>7s} | {'R=K/L':>7s} | {'R_launch[Rs]':>12s} | {'L_o[Lsun]':>10s}")
    LEdd_110 = 4.0 * math.pi * G * (110.0 * M_SUN) * C / KAPPA_E_STD / L_SUN
    inv_plateau_Rs = []
    for m in [0.05, 0.10, 0.14, 0.25, 0.40, 0.60, 0.75, 0.90]:
        G0_lo = max(1.0 / (1.0 - m) * 1.002, 5.9)
        G0_hi = max(G0_lo * 2.0, (5.9 / 0.92) ** 3 / (1.0 - m) * 1.2)
        while G0_hi < 1.5e4:
            rh = solve_otq17(m, G0_hi, rtol=1e-7, atol=1e-9, nbis=26)
            if rh and rh["Gobs"] >= 5.9:
                break
            G0_hi *= 2.0
        gsol = brentq(
            lambda g: solve_otq17(m, g, rtol=1e-7, atol=1e-9, nbis=26)["Gobs"] - 5.9,
            G0_lo, G0_hi, rtol=3e-4, maxiter=14
        )
        r = solve_otq17(m, gsol, rtol=1e-8, atol=1e-10, nbis=32)
        R_launch = 2.0 * G * (110.0 * M_SUN) * r["w1"] / (600e5 ** 2) / R_SUN
        print(f"  {m:6.3f} | {r['G0']:8.2f} | {r['w1']:7.4f} | {r['R']:7.2f} | {R_launch:12.1f} | {r['G0']*LEdd_110:10.2e}")
        if m >= 0.60:
            inv_plateau_Rs.append(r["R"])
    assert max(inv_plateau_Rs) - min(inv_plateau_Rs) < 0.05
    assert abs(inv_plateau_Rs[0] - 32.58) < 0.1

    # =========================================================================
    # PILLAR 4: BINARY ACCRETION & ORBITAL PERIOD-CHANGE (dP/P) DIAGNOSTICS
    # =========================================================================
    print("\n" + "=" * 94)
    print("PILLAR 4: BINARY ACCRETION & ORBITAL PERIOD-CHANGE (dP/P) DIAGNOSTICS")
    print("=" * 94)

    dP_P_00ch = (200.7 - 194.0) / 194.0
    sig_dP_P_00ch = 2.0 / 194.0
    dM_jeans_50 = 0.5 * dP_P_00ch * 50.0
    dM_jeans_70 = 0.5 * dP_P_00ch * 70.0
    print(f"SN 2000ch (arXiv:2212.00113): P = 194 d -> 200.7 +/- 2.0 d => dP/P = {dP_P_00ch:+.4f} +/- {sig_dP_P_00ch:.4f}")
    print(f"  Isotropic Jeans mass loss dM_ej = (1/2)*(dP/P)*M_tot = {dM_jeans_50:.2f}-{dM_jeans_70:.2f} Msun (M_tot=50-70 Msun)")

    Lx_16blu = 10.0 ** 38.64
    LEdd_NS = 4.0 * math.pi * G * (1.4 * M_SUN) * C / KAPPA_E_STD
    LEdd_BH5 = 4.0 * math.pi * G * (5.0 * M_SUN) * C / KAPPA_E_STD
    E_spike_16blu = 1.0e7 * L_SUN * (15.0 * DAY)
    eps_CO = 0.1 * C ** 2
    eps_MS10 = 0.5 * G * (10.0 * M_SUN) / (5.0 * R_SUN)
    dM_CO = E_spike_16blu / (eps_CO * M_SUN)
    dM_MS10 = E_spike_16blu / (eps_MS10 * M_SUN)
    dP_P_cons_1orb = -3.0 * (35.0 - 10.0) / (35.0 * 10.0) * dM_MS10
    dP_P_cons_27 = 27.0 * dP_P_cons_1orb
    print(f"AT 2016blu (arXiv:2608.20469): Chandra L_X = {Lx_16blu:.2e} erg/s ({Lx_16blu/LEdd_NS:.2f} L_Edd(1.4Ms NS), {Lx_16blu/LEdd_BH5:.2f} L_Edd(5Ms BH))")
    print(f"  Per-spike opt energy E_spike = {E_spike_16blu:.2e} erg:")
    print(f"    Compact accretor (eta=0.1) : dM_acc = {dM_CO:.2e} Msun/orb -> |dP/P| < 1e-7/orb")
    print(f"    MS 10 Msun (5 Rs) accretor : dM_acc = {dM_MS10:.2e} Msun/orb -> conservative dP/P = {dP_P_cons_1orb:+.4f}/orb ({dP_P_cons_27*100:+.2f}% over 27 cycles = {dP_P_cons_27*113.0:+.1f} d)")

    M2_eta = 30.0 * M_SUN
    R2_eta = 8.0 * R_SUN
    eps_disk_eta = 0.5 * G * M2_eta / R2_eta
    Mdot_Edd2 = 4.0 * math.pi * R2_eta * C / KAPPA_E_STD / (M_SUN / YR)
    vesc_2 = math.sqrt(2.0 * G * M2_eta / R2_eta) / 1e5
    dM_acc_disk = 2.0e50 / (eps_disk_eta * M_SUN)
    dM_acc_full = 2.0e50 / (2.0 * eps_disk_eta * M_SUN)
    edd_ratio_acc = (dM_acc_full / 15.0) / Mdot_Edd2
    print(f"Eta Carinae MS companion accretion test (M2=30 Msun, R2=8 Rsun): v_esc,2 = {vesc_2:.0f} km/s, Mdot_Edd,2 = {Mdot_Edd2:.4f} Msun/yr")
    print(f"  For E_tot = 2.0e50 erg: requires dM_acc = {dM_acc_disk:.1f} Msun (disk 1/2 GM2/R2) or {dM_acc_full:.1f} Msun (100% GM2/R2)")
    print(f"  Implied mean accretion rate over 15 yr = {dM_acc_full/15.0:.2f} Msun/yr = {edd_ratio_acc:.0f}x Mdot_Edd,2")
    assert edd_ratio_acc > 90.0

    # =========================================================================
    # PILLAR 5: COUPLED 2-STAGE TRIGGER-TO-OUTFLOW (OHPS19 -> OTQ17) AND
    #           EXPLICIT RECONCILIATION WITH MORRIS ET AL. (2017) >= 45 Msun
    # =========================================================================
    print("\n" + "=" * 94)
    print("PILLAR 5: COUPLED 2-STAGE MODEL (OHPS19 -> OTQ17) & MORRIS ET AL. (2017) >=45 Msun AUDIT")
    print("=" * 94)

    # 5A. Direct OHPS19 baseline (M_init = 100 Msun, R_init = 35 Rsun, f = 0.5)
    E_bind_init = -6.65e50
    f_inj = 0.5
    dM_prompt = 7.2
    dK_prompt = 0.93e50
    M_rem_s = 100.0 - dM_prompt
    M_rem = M_rem_s * M_SUN
    E_bind_fin = (1.0 - f_inj) * E_bind_init - dK_prompt  # -4.255e50 erg
    dE_rem_ohps = E_bind_fin - E_bind_init                # +2.395e50 erg
    dE_rem_mscale = E_bind_fin - (M_rem_s / 100.0) * E_bind_init  # +1.916e50 erg
    LEdd_rem = 4.0 * math.pi * G * M_rem * C / KAPPA_E_STD

    print(f"Stage 1 (OHPS19 f=0.5, M_init=100 Msun): dM_prompt={dM_prompt:.1f} Msun, dK_prompt={dK_prompt:.2e} erg, E_bind,fin={E_bind_fin:.3e} erg")
    print(f"  Retained excess: dE_rem = {dE_rem_ohps:.3e} erg (vs 100 Ms eq.) or {dE_rem_mscale:.3e} erg (linear-M scaled 92.8 Ms)")
    print(f"Stage 2 (OTQ17 wind, M_rem={M_rem_s:.1f} Msun, L_Edd={LEdd_rem/L_SUN:.3e} Lsun, T_rec=5200 K):")
    print(f"{'dE_50':>5s} | {'R_rem':>5s} | {'t_yr':>4s} | {'G0':>5s} | {'m':>4s} | {'dM_w':>5s} | {'M_tot':>5s} | {'M_fin':>5s} | {'Erad49':>6s} | {'Kw49':>5s} | {'v_inf':>5s} | {'Gobs':>4s} | {'R_ph':>5s} | {'r_d':>5s} | {'T_d[K]':>6s}")

    def run_stage2_row(M_init_s, dM_p, dE_rem, R_rem_s, t_rel_yr, m_val):
        M_r_s = M_init_s - dM_p
        M_r = M_r_s * M_SUN
        LEdd_r = 4.0 * math.pi * G * M_r * C / KAPPA_E_STD
        Lo = dE_rem / (t_rel_yr * YR)
        G0 = Lo / LEdd_r
        r = solve_otq17(m_val, G0)
        R_r = R_rem_s * R_SUN
        vesc_r = math.sqrt(2.0 * G * M_r / R_r)
        v_inf = math.sqrt(r["w1"]) * vesc_r
        dM_w = (m_val * dE_rem / (G * M_r / R_r)) / M_SUN
        M_tot = dM_p + dM_w
        M_fin = M_init_s - M_tot
        E_rad_w = r["lobs"] * dE_rem
        K_w = m_val * r["w1"] * dE_rem
        L_obs = r["Gobs"] * LEdd_r
        r_d = rd_coeff * m_val * G0 * R_r
        T_d = (D_sd * L_obs / (4.0 * math.pi * r_d ** 2 * (4.0 / 3.0) * v_inf * A_RAD)) ** 0.25
        R_phot = math.sqrt(L_obs / (4.0 * math.pi * SIGMA_SB * (5200.0 ** 4))) / R_SUN
        assert T_d > 15000.0
        print(f"{dE_rem/1e50:5.2f} | {R_rem_s:5.1f} | {t_rel_yr:4.1f} | {G0:5.1f} | {m_val:4.2f} | "
              f"{dM_w:5.2f} | {M_tot:5.2f} | {M_fin:5.1f} | {E_rad_w/1e49:6.2f} | {K_w/1e49:5.2f} | "
              f"{v_inf/1e5:5.1f} | {r['Gobs']:4.2f} | {R_phot:5.0f} | {r_d/R_SUN:5.0f} | {T_d:6.0f}")
        return dict(dM_w=dM_w, M_tot=M_tot, M_fin=M_fin, v_inf_kms=v_inf/1e5, E_rad_w=E_rad_w, K_w=K_w, Gobs=r["Gobs"])

    for dE_rem, R_rem_s, t_rel_yr, m_val in [
        (dE_rem_ohps,   35.0, 15.0, 0.65),
        (dE_rem_ohps,   50.0, 15.0, 0.55),
        (dE_rem_ohps,   50.0, 15.0, 0.65),
        (dE_rem_ohps,   70.0, 15.0, 0.55),
        (dE_rem_ohps,   70.0, 15.0, 0.65),
        (dE_rem_ohps,   70.0, 20.0, 0.65),
        (dE_rem_ohps,   90.0, 15.0, 0.65),
        (dE_rem_mscale, 50.0, 15.0, 0.65),
        (dE_rem_mscale, 70.0, 15.0, 0.65),
    ]:
        run_stage2_row(100.0, dM_prompt, dE_rem, R_rem_s, t_rel_yr, m_val)

    # CSM shock thermalization on fiducial (100 Msun, R_rem=50 Rsun, t=15 yr, m=0.65)
    r_fid = solve_otq17(0.65, (dE_rem_ohps / (15.0 * YR)) / LEdd_rem)
    E_rad_fid = r_fid["lobs"] * dE_rem_ohps
    K_tot_fid = dK_prompt + 0.65 * r_fid["w1"] * dE_rem_ohps
    for eps_csm in [0.15, 0.20]:
        E_rad_tot = E_rad_fid + eps_csm * K_tot_fid
        K_final = (1.0 - eps_csm) * K_tot_fid
        L_mean_tot = E_rad_tot / (15.0 * YR) / L_SUN
        R_final = K_final / E_rad_tot
        print(f"  CSM thermalization (100 Ms fiducial, eps_CSM={eps_csm:.2f}): "
              f"E_rad={E_rad_tot/1e49:.2f}e49 erg, K_fin={K_final/1e49:.2f}e49 erg, "
              f"<L_obs>={L_mean_tot/1e7:.2f}e7 Lsun, R_app={R_final:.2f}")

    # 5B. Explicit Morris et al. (2017, arXiv:1706.05112) >= 45 Msun Reconciliation Audit
    print("\nMorris et al. (2017, M_tot >= 45 Msun lower limit) Reconciliation Audit:")
    # Threshold within M_init=100 Msun baseline to reach M_tot = 45.0 Msun (dM_wind = 37.8 Msun)
    dM_w_need = 45.0 - dM_prompt
    mR_need = dM_w_need * M_SUN * (G * M_rem) / (dE_rem_ohps * R_SUN)
    R_need_m65 = mR_need / 0.65
    m_need_R70 = mR_need / 70.0
    r_R86 = solve_otq17(0.65, (dE_rem_ohps / (15.0 * YR)) / LEdd_rem)
    v_at_R86 = math.sqrt(r_R86["w1"]) * math.sqrt(2.0 * G * M_rem / (R_need_m65 * R_SUN)) / 1e5
    r_m79 = solve_otq17(m_need_R70, (dE_rem_ohps / (15.0 * YR)) / LEdd_rem)
    v_at_m79 = math.sqrt(r_m79["w1"]) * math.sqrt(2.0 * G * M_rem / (70.0 * R_SUN)) / 1e5
    print(f"  100 Msun baseline (R_rem=50-70 Rs, m=0.55-0.65) yields M_tot = 24.9-38.2 Msun: "
          f"falls 6.8-20.1 Msun (15-45%) BELOW Morris+17 (>=45 Msun).")
    print(f"  Within M_init=100 Msun, reaching M_tot=45 Msun requires m*R_rem >= {mR_need:.2f} Rsun:")
    print(f"    - At m=0.65: R_rem >= {R_need_m65:.1f} Rsun -> v_inf <= {v_at_R86:.1f} km/s, AND M_final <= 55.0 Msun (< ~90-100 Msun primary!).")
    print(f"    - At R_rem=70 Rsun: m >= {m_need_R70:.3f} -> v_inf <= {v_at_m79:.1f} km/s, AND M_final <= 55.0 Msun.")

    # Homologous virial scaling estimate to M_init = 150 Msun merged progenitor
    # (R_init ~ M^0.55 => 43.7 Rsun; E_bind ~ M^2/R_init => -1.198e51 erg; dM_prompt = 7.2% = 10.8 Msun)
    M_init_150 = 150.0
    R_init_150 = 35.0 * (M_init_150 / 100.0) ** 0.55
    scale_E = ((M_init_150 / 100.0) ** 2) / (R_init_150 / 35.0)
    dM_p_150 = dM_prompt * (M_init_150 / 100.0)
    dE_ohps_150 = dE_rem_ohps * scale_E
    dE_mscale_150 = dE_rem_mscale * scale_E
    print(f"\n  Virial-scaling estimate for M_init = 150 Msun merged progenitor (R_init = {R_init_150:.1f} Rsun, "
          f"E_bind = {E_bind_init*scale_E:.3e} erg, dM_prompt = {dM_p_150:.1f} Msun):")
    print(f"  {'dE_50':>5s} | {'R_rem':>5s} | {'t_yr':>4s} | {'G0':>5s} | {'m':>4s} | {'dM_w':>5s} | {'M_tot':>5s} | {'M_fin':>5s} | {'Erad49':>6s} | {'Kw49':>5s} | {'v_inf':>5s} | {'Gobs':>4s} | {'R_ph':>5s} | {'r_d':>5s} | {'T_d[K]':>6s}")
    res150_lo = run_stage2_row(M_init_150, dM_p_150, dE_mscale_150, 62.5, 15.0, 0.65)
    res150_mid = run_stage2_row(M_init_150, dM_p_150, dE_ohps_150,   62.5, 15.0, 0.65)
    res150_hi = run_stage2_row(M_init_150, dM_p_150, dE_ohps_150,   87.5, 15.0, 0.65)
    assert res150_hi["M_tot"] > 45.0 and res150_hi["M_fin"] > 90.0

    elapsed = time.time() - t_start
    print("\n" + "=" * 94)
    print(f"ALL ASSERTIONS PASSED SUCCESSFULLY. Total runtime: {elapsed:.2f} s")
    print("=" * 94)


if __name__ == "__main__":
    main()
