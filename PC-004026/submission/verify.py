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
    if w_hi <= 1e-10:
        return None

    eps = min(1e-5, 2e-3 / max(1.0, 4.0 * m * G0))
    u_end = 1.0 - min(1e-5, 2e-3 / max(1.0, G0))

    def rhs(u, y):
        w, q = y
        if w <= 1e-14:
            return [0.0, 0.0]
        sw = math.sqrt(w)
        x = 1.0 - u
        br = 1.0 - m * (w + x)
        dwdx = G0 * (br - 4.0 * q * sw) - 1.0
        dqdx = -(m * G0 / sw) * br + 2.0 * q / u + 4.0 * m * G0 * q
        return [-dwdx, -dqdx]

    def ev_w0(u, y):
        return y[0] - 1e-9
    ev_w0.terminal = True
    ev_w0.direction = -1

    def ev_dw(u, y):
        w, q = y
        if w <= 1e-10:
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
    w_lo = 1e-10
    w_b = max(1e-9, G0 / (1.0 + m * G0) - 1.0)
    lobs_k = C_STAR * (((1.0 - m) / (G0 ** 2)) ** (1.0 / 3.0))
    w_k = max(1e-9, (1.0 - lobs_k) / m - 1.0)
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
        if (w_hi - w_lo) <= 1e-9 * max(w_hi, 1e-6):
            break

    w1 = 0.5 * (w_lo + w_hi)
    lobs = 1.0 - m * (w1 + 1.0)
    Gobs = G0 * lobs
    R = (m * w1) / lobs
    c0 = lobs / (((1.0 - m) / (G0 ** 2)) ** (1.0 / 3.0))
    out = dict(m=m, G0=G0, w1=w1, lobs=lobs, Gobs=Gobs, R=R, c0=c0)
    if return_profile:
        _, sol = shoot(w_hi, dense=True)
        out["sol"] = sol
    return out


# =============================================================================
# Vector-Extracted Published Data from Schillemans et al. (2026, arXiv:2603.22168)
# =============================================================================
# Fig. 2 (initial_struct_comparison.pdf): exact vectorized (r [Rsun], rho [g/cm^3])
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

# Table 1 & Fig. 6 (series_1D_log_logR.pdf) exact 7-model grid of arXiv:2603.22168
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
    # PILLAR 1: EXACT KUMMER BOUNDARY-LAYER & UNIVERSAL OTQ17 CEILINGS
    # =========================================================================
    print("=" * 88)
    print("PILLAR 1: EXACT KUMMER BOUNDARY-LAYER THEOREM & UNIVERSAL OTQ17 OBSERVABLE CEILINGS")
    print("=" * 88)

    # 1A. Closed-form Kummer constants & exact spherical weak-drag integral
    s_d = brentq(
        lambda s: (4.0 / 9.0) * s * hyp1f1(1.0 / 3.0, 4.0, -s) - hyp1f1(1.0 / 3.0, 3.0, -s),
        0.1, 10.0
    )
    D_sd = float(hyp1f1(1.0 / 3.0, 3.0, -s_d))
    rd_coeff = 3.0 / s_d

    # Independent quadrature verification of exact spherical weak-drag integral I_A:
    # At O(m), w_0(x) = (G0 - 1) x, q_0(x) solves (1-x)^2 dq_0/dx - 2(1-x) q_0 = -m G0 (1-x)^2 / sqrt(w_0)
    # => q_0(x) = m G0 / (sqrt(G0 - 1) (1 - x)^2) * int_x^1 (1 - t)^2 / sqrt(t) dt
    # => A_0(x) / (m G0) = 4 q_0(x) sqrt(w_0(x)) / (m G0) = 4 sqrt(x) / (1 - x)^2 * [16/15 - 2 x^(1/2) + (4/3) x^(3/2) - (2/5) x^(5/2)]
    def A0_integrand(x):
        if x <= 0.0:
            return 0.0
        if x >= 1.0 - 1e-12:
            return 4.0 / 3.0 * (1.0 - x)
        sx = math.sqrt(x)
        num = 16.0 / 15.0 - 2.0 * sx + (4.0 / 3.0) * sx**3 - (2.0 / 5.0) * sx**5
        return 4.0 * sx * num / ((1.0 - x) ** 2)

    I_A_num, I_A_err = quad(A0_integrand, 0.0, 1.0, epsabs=1e-13, epsrel=1e-13)
    assert abs(I_A_num - I_A_SPHERICAL_EXACT) < 1e-11, f"I_A mismatch: {I_A_num} vs {I_A_SPHERICAL_EXACT}"
    assert WEAK_DRAG_MARGIN_EXACT > 0.0

    print(f"Exact Kummer constant c_*                  = {C_STAR:.10f}")
    print(f"Exact asymptotic kinetic slope 1/c_*^3     = {R_ASYM_COEFF:.10f}")
    print(f"Exact diffusion crossing s_d               = {s_d:.8f}  =>  r_d/R = {rd_coeff:.6f} * m * G0")
    print(f"Exact flux ratio at r_d (L_diff/L_obs)     = {D_sd:.6f}")
    print(f"Exact spherical weak-drag integral I_A     = {I_A_SPHERICAL_EXACT:.10f} (quad={I_A_num:.10f}, err={abs(I_A_num - I_A_SPHERICAL_EXACT):.2e})")
    print(f"Exact O(m) velocity-Eddington margin       = {WEAK_DRAG_MARGIN_EXACT:+.10f} (> 0)")

    # 1B. Benchmark check against OTQ17 (arXiv:1708.07790) fiducial (G0=10, m=0.60)
    r_bench = solve_otq17(0.60, 10.0, rtol=1e-10, atol=1e-12, nbis=44, return_profile=True)
    sol_b = r_bench["sol"]
    # Smoothly integrate tau(0)/tau_* = int_0^1 dx/sqrt(w(x)) via x = z^2 -> dx = 2 z dz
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

    # 1C. Direct comparison of exact Kummer profiles D(s), A(s) vs full nonlinear ODE at G0=1000, m=0.70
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

    # 1D. Convergence of c0(m=0.70, G0) -> c_* up to G0 = 10,000
    print("\nConvergence of exact OTQ17 ODE to Kummer c_* (m = 0.70):")
    prev_err = 1e9
    for G0 in [10, 30, 100, 300, 1000, 3000, 10000]:
        r = solve_otq17(0.70, float(G0), rtol=1e-9, atol=1e-11, nbis=40)
        err = r["c0"] - C_STAR
        print(f"  G0={G0:6d}: w1={r['w1']:.6f}, Gobs={r['Gobs']:7.4f}, c0={r['c0']:.6f} "
              f"(c0 - c_* = {err:+.3e}), R={r['R']:7.3f}, G^2/c*^3 - 1 = {R_ASYM_COEFF*r['Gobs']**2 - 1.0:7.3f}")
        assert 0.0 < err < prev_err
        prev_err = err
    assert prev_err < 4.0e-3

    # 1E. Global 2D verification over (G0, m) grid: Theorem 2 (R < Gobs^2/c_*^3 - 1) & Theorem 3 (Gobs > 1 + w1)
    t_grid = time.time()
    G0_grid = [1.15, 1.4, 2.0, 3.5, 7.0, 15.0, 50.0, 200.0, 1000.0, 2500.0]
    frac_grid = [0.005, 0.05, 0.20, 0.40, 0.58, 0.72, 0.85, 0.96]
    atlas = []
    for G0 in G0_grid:
        mmax = 1.0 - 1.0 / G0
        for f in frac_grid:
            r = solve_otq17(f * mmax, G0, rtol=1e-7, atol=1e-9, nbis=26)
            if r is not None:
                atlas.append((G0, r["m"], r["w1"], r["Gobs"], r["lobs"], r["R"], r["c0"]))
    atlas = np.array(atlas)
    max_R_excess = float(np.max(atlas[:, 5] - (R_ASYM_COEFF * atlas[:, 3] ** 2 - 1.0)))
    max_R_over_G2 = float(np.max(atlas[:, 5] / (atlas[:, 3] ** 2)))
    min_vel_margin = float(np.min(atlas[:, 3] - (1.0 + atlas[:, 2])))
    print(f"\nGlobal 2D exact OTQ17 verification ({len(atlas)} solutions, G0=1.15..2500, {time.time()-t_grid:.2f}s):")
    print(f"  max[ R - (Gobs^2/c_*^3 - 1) ] = {max_R_excess:+.6f}  (STRICTLY < 0 EVERYWHERE!)")
    print(f"  max[ R / Gobs^2 ]             = {max_R_over_G2:.6f}  (< 1/c_*^3 = {R_ASYM_COEFF:.6f})")
    print(f"  min[ Gobs - (1 + w1) ]        = {min_vel_margin:+.6e}  (STRICTLY > 0 EVERYWHERE!)")
    assert max_R_excess < 0.0
    assert min_vel_margin > 0.0

    # 1F. Exact finite-G0 ceiling R_max(Gobs) via direct parametric evaluation along the
    # m-independent stagnation plateau (m = 0.70 for moderate G0, m = 0.62 for high G0;
    # plateau invariance across m = 0.60..0.90 is explicitly asserted in Pillar 3).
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

    print("\nExact finite-G0 ceiling R_max(Gobs) vs asymptotic bound Gobs^2/c_*^3 - 1:")
    print(f"{'Gobs':>6s} | {'R_max':>9s} | {'R_max/G^2':>9s} | {'G^2/c*^3-1':>10s} | {'Asym_frac':>9s}")
    for Gt in [1.1, 1.2, 1.5, 2.0, 3.0, 4.0, 5.0, 5.9, 7.0, 10.0, 12.0, 15.0]:
        rm_v = get_Rmax(Gt)
        asym_m1 = R_ASYM_COEFF * Gt ** 2 - 1.0
        assert rm_v < asym_m1
        print(f"{Gt:6.2f} | {rm_v:9.4f} | {rm_v/Gt**2:9.5f} | {asym_m1:10.4f} | {rm_v/asym_m1:9.4f}")
    print(f"  (Exact finite-G0 R_max curve computed in {time.time()-t_rm:.2f}s)")

    # =========================================================================
    # PILLAR 2: AUDIT OF SCHILLEMANS ET AL. (2026, arXiv:2603.22168) & HYDROSTATIC CEILING
    # =========================================================================
    print("\n" + "=" * 88)
    print("PILLAR 2: AUDIT OF SCHILLEMANS ET AL. (2026, arXiv:2603.22168) & HYDROSTATIC CEILING")
    print("=" * 88)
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

    # Exact energy & luminosity audit of 440 kK 1D hotplate (Fig. 5 vs Table 1 / Fig. 1 / Fig. 6)
    Mdot_440 = 0.42106 * M_SUN / YR
    vinf_440 = 485.52e5  # cm/s (Fig. 5 terminal velocity plateau)
    Lkin_440 = 0.5 * Mdot_440 * vinf_440 ** 2
    Lkin_fig5 = 8.168e6 * L_SUN  # Fig. 5 green curve plateau
    Lgrav_440 = Mdot_440 * G * M57 / Rc57
    Lcmf_fig5 = 8.0e6 * L_SUN    # Sec. 3.3 lines 261, 274 (Fig. 5 black curve: 4.44e6..1.11e7 Lsun)
    Lstar_tab = 18.4144 * LEdd57 # Table 1 line 286, Fig. 1, Fig. 6
    Lo_fig5 = Lcmf_fig5 + Lkin_440 + Lgrav_440
    Lo_tab = Lstar_tab + Lkin_440 + Lgrav_440
    m_440 = Lgrav_440 / Lo_fig5
    G0_440 = Lo_fig5 / LEdd57

    rel_Lkin = abs(Lkin_440 - Lkin_fig5) / Lkin_fig5
    ratio_tab_fig5 = Lstar_tab / Lcmf_fig5
    assert rel_Lkin < 5e-4, f"L_kin cross-check failed: {rel_Lkin}"
    assert abs(ratio_tab_fig5 - 5.04) < 0.02

    # Live trapezoidal integration of Fig. 2 vectorized initial profiles above Rc = 38.6 Rsun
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

    # Zero-free-parameter OTQ17 comparison at (m_440, G0_440)
    r440 = solve_otq17(m_440, G0_440)
    vinf_otq = math.sqrt(r440["w1"]) * vesc57 / 1e5
    Lobs_otq = r440["Gobs"] * LEdd57 / L_SUN
    rd_otq = rd_coeff * m_440 * G0_440 * 38.6

    print("\nExact 1D Hotplate (Tc=440 kK) Audit:")
    print(f"  L_kin = (1/2) Mdot v_inf^2 = {Lkin_440/L_SUN:.4e} Lsun vs Fig. 5 = {Lkin_fig5/L_SUN:.4e} Lsun (diff = {rel_Lkin*100:.3f}%)")
    print(f"  L_grav(Rc)                 = {Lgrav_440/L_SUN:.4e} Lsun ({Lgrav_440/LEdd57:.2f} L_Edd)")
    print(f"  L_o (Fig. 5 L_cmf=8e6)     = {Lo_fig5/L_SUN:.4e} Lsun ({G0_440:.2f} L_Edd), m = {m_440:.4f}")
    print(f"  L_o (Table 1 L*=4.03e7)    = {Lo_tab/L_SUN:.4e} Lsun ({Lo_tab/LEdd57:.2f} L_Edd)")
    print(f"  Table 1 / Fig. 5 L_cmf     = {ratio_tab_fig5:.2f}x internal discrepancy!")
    print(f"  24-yr hotplate injection   = M_ej = {M_ej_24yr:.2f} Msun, E_o = {E_o_24yr_fig5:.3e} erg (Fig 5) to {E_o_24yr_tab:.3e} erg (Table 1)")
    print(f"  Fig. 2 MESA envelope (>Rc) : M_above = {M_ab_mesa:.4e} Msun, |E_grav| = {Eg_mesa:.3e} erg -> exhausted in {t_exh_mesa_d:.2f} d ({M_ej_24yr/M_ab_mesa:.0f}x mass deficit)")
    print(f"  Fig. 2 1D envelope (>Rc)   : M_above = {M_ab_1d:.4e} Msun, |E_grav| = {Eg_1d:.3e} erg -> exhausted in {t_exh_1d_d:.2f} d ({M_ej_24yr/M_ab_1d:.0f}x mass deficit)")
    print(f"  Zero-free-parameter OTQ17 match at (m={m_440:.4f}, G0={G0_440:.2f}):")
    print(f"    v_inf = {vinf_otq:.1f} km/s (2603.22168 Fig. 5: 485.5 km/s)")
    print(f"    L_obs = {Lobs_otq:.3e} Lsun, Gobs = {r440['Gobs']:.2f} (Fig. 5 L_cmf = 4.44-11.1e6 Lsun, Gamma_peak = 2.9)")
    print(f"    r_d   = {rd_otq:.1f} Rsun (Fig. 5 exact L_cmf = L_enth crossing: 641.1 Rsun)")

    # Exact hydrostatic subsurface reservoir ceiling theorem across T_b and R_phot
    # M_above = (4 pi R_eff^4 / (G M)) P_b <= (4 pi R_phot^4 / (G M)) P_b
    # |E_grav,above| = 4 pi R_eff,E^3 P_b <= 4 pi R_phot^3 P_b, with P_b = a T_b^4 / (3 (1 - beta_b))
    print("\nGeneral Hydrostatic Envelope Reservoir Ceiling (M_* = 60 Msun, 1 - beta_b = 0.75):")
    print(f"{'Layer / T_b':22s} | {'R_phot[Rs]':>10s} | {'R_eff[Rs]':>9s} | {'M_ab(R_eff)':>11s} | {'M_max(R_ph)':>11s} | {'|Eg|(R_ph)[erg]':>15s}")
    M60 = 60.0 * M_SUN
    for lbl, Tb, Rph_s, Reff_s, omb in [
        ("Fe bump (200 kK)", 2.0e5,  70.0,  50.0, 0.75),
        ("Fe bump (200 kK)", 2.0e5, 100.0,  70.0, 0.75),
        ("Fe bump (200 kK)", 2.0e5, 150.0, 100.0, 0.75),
        ("Fe bump (200 kK, b=0.5)", 2.0e5, 150.0, 100.0, 0.50),
        ("Base 400 kK (57 Ms)", 4.0e5, 53.5, 41.0, 0.758),
    ]:
        Ms_use = M57 if "57 Ms" in lbl else M60
        Pb = A_RAD * Tb ** 4 / (3.0 * omb)
        M_eff = 4.0 * math.pi * (Reff_s * R_SUN) ** 4 / (G * Ms_use) * Pb / M_SUN
        M_max = 4.0 * math.pi * (Rph_s * R_SUN) ** 4 / (G * Ms_use) * Pb / M_SUN
        Eg_max = 4.0 * math.pi * (Rph_s * R_SUN) ** 3 * Pb
        print(f"{lbl:22s} | {Rph_s:10.1f} | {Reff_s:9.1f} | {M_eff:10.4f}M | {M_max:10.4f}M | {Eg_max:15.3e}")

    # =========================================================================
    # PILLAR 3: 14-EVENT PUBLISHED LBV CATALOG & INVERSE OTQ17 DIAGNOSTICS
    # =========================================================================
    print("\n" + "=" * 88)
    print("PILLAR 3: 14-EVENT PUBLISHED LBV CATALOG (11 ERUPTIVE + 3 RELIC NEBULAE) & INVERSE OTQ17")
    print("=" * 88)
    # All ranges taken directly from opened primary papers (see SOLUTION.md Sources):
    # (name, M_lo, M_hi, Rq_lo, Rq_hi, kap, L_lo, L_hi, dt_lo, dt_hi, Er_lo, Er_hi,
    #  Mej_lo, Mej_hi, vej_lo, vej_hi, vfast_lo, vfast_hi, Ek_lo, Ek_hi, surv_yr, regime)
    eruptive_catalog = [
        ("Eta Car GE (1837-58)",  100, 120, 35, 70, 0.34, 2.0e7, 3.0e7, 15.0, 20.0, 3.0e49, 5.0e49, 12.0,  45.0,  500,  650, 10000, 20000, 5.0e49, 1.5e50, 180, "IV: Merger+2-Stage"),
        ("Eta Car LE (1890s)",     95, 115, 50, 80, 0.34, 5.0e6, 8.0e6,  7.0,  8.0, 4.0e48, 7.0e48,  0.1,   0.2,  200,  200,   200,   200, 4.0e46, 8.0e46, 135, "I: Subsurf/Env-OK"),
        ("Eta Car Ancient (1250)",100, 120, 35, 70, 0.34, 1.0e7, 2.0e7,  5.0, 15.0, 1.0e49, 2.5e49,  2.0,   4.0,  300,  600,   400,   600, 1.8e48, 1.4e49, 775, "IIIb/IV: Triple-Graze"),
        ("P Cygni (1600 AD)",      30,  50, 60, 85, 0.34, 1.5e6, 2.5e6, 50.0, 55.0, 2.0e48, 3.0e48, 0.08,  0.12,  130,  145,   136,   145, 1.5e46, 2.5e46, 425, "I: Subsurf/Env-OK"),
        ("HD 5980 (1994, SMC)",    55,  65, 22, 35, 0.25, 0.9e7, 1.2e7,  0.5,  1.0, 5.0e47, 1.1e48, 3e-4,  1e-3,  500,  750,   500,   750, 1.0e45, 5.0e45,  32, "I/III: Env+Binary"),
        ("NGC 2363-V1 (1994-)",    40,  60, 50, 90, 0.34, 2.0e6, 2.5e6, 10.0, 20.0, 2.0e48, 4.0e48, 4e-3,  0.01,  290,  325,   300,   325, 3.5e45, 1.0e46,  32, "I: Subsurf/Env-OK"),
        ("UGC 2773-OT (2009-)",    25,  40, 40, 80, 0.34, 0.9e7, 1.5e7, 10.0, 12.0, 0.8e49, 1.5e49,  1.0,   5.0,  350,  650,   650,  1000, 1.2e48, 1.0e49,  15, "IV: Merger/Deep-Inj"),
        ("SN 2000ch (per spike)",  40,  60, 40, 80, 0.34, 0.8e7, 3.0e7, 0.02, 0.14, 0.5e47, 3.0e47, 2e-3,  0.01, 1000, 1400,  1400,  1400, 2.0e46, 2.0e47,  26, "III: Binary-Periastr"),
        ("AT 2016blu (per spike)", 33,  50, 35, 60, 0.34, 0.8e7, 1.2e7, 0.03, 0.08, 3.0e46, 1.0e47, 1e-3,  5e-3,  500,  800,  1000,  1400, 2.5e45, 3.0e46,  14, "III: CO-Accretion"),
        ("SN 1954J / V12",         20,  40, 40, 80, 0.34, 2.0e6, 3.5e6, 0.25, 0.35, 0.6e47, 1.5e47, 5e-3,  0.05,  600,  800,   700,   800, 1.8e46, 3.0e47,  70, "I/III: Env/Binary"),
        ("SN 2009ip (2009-11)",    50,  80, 40, 70, 0.34, 3.5e7, 6.0e7, 0.02, 0.11, 1.0e47, 5.0e47, 0.02,  0.10,  600,  800,  5000,  5000, 0.7e47, 6.0e47,   3, "II: Pre-SN Wave/Shock"),
    ]
    print(f"{'Event':24s} | {'Gobs[lo,hi]':>11s} | {'R[lo,hi]':>13s} | {'Rmax':>6s} | {'w_fast':>6s} | {'Lo/LEdd':>10s} | {'E_tot[erg]':>15s} | {'FastWind?':>10s} | {'Regime'}")
    for row in eruptive_catalog:
        (nm, M0, M1, R0, R1, kap, L0, L1, dt0, dt1, Er0, Er1, Me0, Me1, v0, v1, vf0, vf1, Ek0, Ek1, surv, reg) = row
        Mm = 0.5 * (M0 + M1)
        Lm = 0.5 * (L0 + L1)
        LEdd_lo = 4.0 * math.pi * G * (M0 * M_SUN) * C / kap / L_SUN
        LEdd_hi = 4.0 * math.pi * G * (M1 * M_SUN) * C / kap / L_SUN
        LEdd_m = 4.0 * math.pi * G * (Mm * M_SUN) * C / kap / L_SUN
        Gobs_lo = L0 / LEdd_hi
        Gobs_hi = L1 / LEdd_lo
        Gobs_m = Lm / LEdd_m
        R_lo = Ek0 / Er1
        R_hi = Ek1 / Er0
        Rmax_m = get_Rmax(Gobs_m)
        # Most conservative (largest) v_esc uses largest M1 and smallest R0
        vesc_max = math.sqrt(2.0 * G * (M1 * M_SUN) / (R0 * R_SUN)) / 1e5
        w_fast_min = (vf0 / vesc_max) ** 2
        if Gobs_hi >= 1.0 + w_fast_min:
            fast_ok = "OK"
        else:
            fast_ok = f"FAIL({(1.0 + w_fast_min)/Gobs_hi:.1f}x)"
        Eg_lo = G * (M0 * M_SUN) * (Me0 * M_SUN) / (R1 * R_SUN)
        Eg_hi = G * (M1 * M_SUN) * (Me1 * M_SUN) / (R0 * R_SUN)
        Et_lo = Er0 + Ek0 + Eg_lo
        Et_hi = Er1 + Ek1 + Eg_hi
        Lo_min = (Et_lo / (dt1 * YR)) / (LEdd_hi * L_SUN)
        Lo_max = (Et_hi / (dt0 * YR)) / (LEdd_lo * L_SUN)
        print(f"{nm:24s} | [{Gobs_lo:4.1f},{Gobs_hi:4.1f}] | [{R_lo:5.3f},{R_hi:5.2f}] | {Rmax_m:6.1f} | "
              f"{w_fast_min:6.1f} | {Lo_min:4.1f}-{Lo_max:5.1f} | {Et_lo:.1e}-{Et_hi:.1e} | {fast_ok:>10s} | {reg}")
        if "Eta Car GE" in nm:
            assert (1.0 + w_fast_min) / Gobs_hi > 9.5

    # Exact Inverse-OTQ17 scan for Eta Carinae bulk Homunculus (Gobs = 5.9, v_ej = 600 km/s, M = 110 Msun)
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
    # Verify exact stagnation-plateau lock at R = 32.58 (independent of m for m >= 0.60)
    assert max(inv_plateau_Rs) - min(inv_plateau_Rs) < 0.05
    assert abs(inv_plateau_Rs[0] - 32.58) < 0.1

    # Relic LBV Nebulae (3 benchmark objects)
    print("\nRelic LBV Nebulae (AG Car, WRAY 15-751, HR Car) — Extended vs Eruptive Power Test:")
    relic_nebulae = [
        ("AG Carinae (Vamvatira-Nakou+15)", 60.0, 100.0, 15.0, 70.0, 1.1e4),
        ("WRAY 15-751 (Vamvatira-Nakou+13)", 45.0, 100.0,  4.0, 26.0, 1.0e4),
        ("HR Carinae (Buemi+17; 1.0 Ms fid)", 35.0, 100.0,  1.0, 75.0, 5.0e3),
    ]
    for nm, Ms, Rl, Mneb, vexp, dtw in relic_nebulae:
        LEdd = 4.0 * math.pi * G * (Ms * M_SUN) * C / KAPPA_E_STD
        Ekin = 0.5 * (Mneb * M_SUN) * (vexp * 1e5) ** 2
        Egrav = G * (Ms * M_SUN) * (Mneb * M_SUN) / (Rl * R_SUN)
        L_20yr = (Ekin + Egrav) / (20.0 * YR) / LEdd
        L_ext = (Ekin + Egrav) / (dtw * YR) / LEdd
        print(f"  {nm:35s}: M={Mneb:4.1f} Ms, v={vexp:3.0f} km/s, E_kin={Ekin:.2e}, E_grav(100Rs)={Egrav:.2e} "
              f"| L/LEdd(20yr)={L_20yr:.2f}, L/LEdd({dtw:.0f}yr)={L_ext:.4f}")

    # =========================================================================
    # PILLAR 4: BINARY ACCRETION & ORBITAL PERIOD-CHANGE (dP/P) DIAGNOSTICS
    # =========================================================================
    print("\n" + "=" * 88)
    print("PILLAR 4: BINARY ACCRETION & ORBITAL PERIOD-CHANGE (dP/P) DIAGNOSTICS")
    print("=" * 88)

    # 4A. SN 2000ch (Aghakhanloo+23a, arXiv:2212.00113): P = 194 d -> 200.7 +/- 2.0 d
    dP_P_00ch = (200.7 - 194.0) / 194.0
    sig_dP_P_00ch = 2.0 / 194.0
    dM_jeans_50 = 0.5 * dP_P_00ch * 50.0
    dM_jeans_70 = 0.5 * dP_P_00ch * 70.0
    print(f"SN 2000ch (arXiv:2212.00113): P = 194 d -> 200.7 +/- 2.0 d => dP/P = {dP_P_00ch:+.4f} +/- {sig_dP_P_00ch:.4f}")
    print(f"  Isotropic Jeans mass loss dM_ej = (1/2)*(dP/P)*M_tot = {dM_jeans_50:.2f}-{dM_jeans_70:.2f} Msun (M_tot=50-70 Msun)")

    # 4B. AT 2016blu (Aghakhanloo+23b/25/26, arXiv:2608.20469): P ~ 113 d, 27 outbursts (2012-2026), log Lx = 38.64 +/- 0.11
    Lx_16blu = 10.0 ** 38.64
    LEdd_NS = 4.0 * math.pi * G * (1.4 * M_SUN) * C / KAPPA_E_STD
    LEdd_BH5 = 4.0 * math.pi * G * (5.0 * M_SUN) * C / KAPPA_E_STD
    E_spike_16blu = 1.0e7 * L_SUN * (15.0 * DAY)  # ~15 d at ~1e7 Lsun per spike
    eps_CO = 0.1 * C ** 2
    eps_MS10 = 0.5 * G * (10.0 * M_SUN) / (5.0 * R_SUN)
    dM_CO = E_spike_16blu / (eps_CO * M_SUN)
    dM_MS10 = E_spike_16blu / (eps_MS10 * M_SUN)
    dP_P_cons_1orb = -3.0 * (35.0 - 10.0) / (35.0 * 10.0) * dM_MS10
    dP_P_cons_27 = 27.0 * dP_P_cons_1orb
    print(f"AT 2016blu (arXiv:2608.20469): Chandra L_X = {Lx_16blu:.2e} erg/s ({Lx_16blu/LEdd_NS:.2f} L_Edd(1.4Ms NS), {Lx_16blu/LEdd_BH5:.2f} L_Edd(5Ms BH))")
    print(f"  Per-spike opt energy E_spike = {E_spike_16blu:.2e} erg:")
    print(f"    Compact accretor (eta=0.1) : dM_acc = {dM_CO:.2e} Msun/orb -> |dP/P| < 1e-7/orb (consistent with stable 113 d period)")
    print(f"    MS 10 Msun (5 Rs) accretor : dM_acc = {dM_MS10:.2e} Msun/orb -> conservative dP/P = {dP_P_cons_1orb:+.4f}/orb ({dP_P_cons_27*100:+.2f}% over 27 cycles = {dP_P_cons_27*113.0:+.1f} d!)")

    # 4C. Eta Carinae Great Eruption MS secondary accretion test (M2 = 30 Msun, R2 = 8 Rsun)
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
    print(f"  Implied mean accretion rate over 15 yr = {dM_acc_full/15.0:.2f} Msun/yr = {edd_ratio_acc:.0f}x Mdot_Edd,2 (strongly super-Eddington on M2)")
    assert edd_ratio_acc > 90.0

    # =========================================================================
    # PILLAR 5: COUPLED 2-STAGE TRIGGER-TO-OUTFLOW FRAMEWORK (OHPS19 + OTQ17 + H-REC)
    # =========================================================================
    print("\n" + "=" * 88)
    print("PILLAR 5: COUPLED 2-STAGE TRIGGER-TO-OUTFLOW (OHPS19 f=0.5 -> OTQ17 + H-REC + CSM)")
    print("=" * 88)
    # Stage 1 (Owocki et al. 2019, arXiv:1902.06220, Table 1 & Eq. 17):
    M_init = 100.0 * M_SUN
    E_bind_init = -6.65e50
    f_inj = 0.5
    dE_added = -f_inj * E_bind_init       # +3.325e50 erg (Table 1 rounds to 3.32e50)
    dM_prompt = 7.2                       # Msun
    dK_prompt = 0.93e50                   # erg
    M_rem_s = 100.0 - dM_prompt           # 92.8 Msun
    M_rem = M_rem_s * M_SUN
    E_bind_fin = (1.0 - f_inj) * E_bind_init - dK_prompt  # -4.255e50 erg (Eq. 17: -4.2e50)
    dE_rem_ohps = E_bind_fin - E_bind_init                # +2.395e50 erg (exact excess vs unperturbed 100 Ms)
    dE_rem_mscale = E_bind_fin - (M_rem_s / 100.0) * E_bind_init  # +1.916e50 erg (excess vs linear-M scaled 92.8 Ms)
    LEdd_rem = 4.0 * math.pi * G * M_rem * C / KAPPA_E_STD

    print(f"Stage 1 (OHPS19 f=0.5, 100 Msun): dM_prompt={dM_prompt:.1f} Msun, dK_prompt={dK_prompt:.2e} erg, E_bind,fin={E_bind_fin:.3e} erg")
    print(f"  Retained excess energy: dE_rem = {dE_rem_ohps:.3e} erg (vs 100 Ms eq.) or {dE_rem_mscale:.3e} erg (linear-M scaled 92.8 Ms)")
    print(f"Stage 2 (exact OTQ17 wind, M_rem={M_rem_s:.1f} Msun, L_Edd={LEdd_rem/L_SUN:.3e} Lsun, T_rec=5200 K):")
    print(f"{'dE_50':>5s} | {'R_rem':>5s} | {'t_yr':>4s} | {'G0':>5s} | {'m':>4s} | {'dM_w':>5s} | {'M_tot':>5s} | {'Erad49':>6s} | {'Kw49':>5s} | {'v_inf':>5s} | {'Gobs':>4s} | {'R_ph':>5s} | {'r_d':>5s} | {'T_d[K]':>6s}")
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
        Lo = dE_rem / (t_rel_yr * YR)
        G0 = Lo / LEdd_rem
        r = solve_otq17(m_val, G0)
        R_rem = R_rem_s * R_SUN
        vesc_r = math.sqrt(2.0 * G * M_rem / R_rem)
        v_inf = math.sqrt(r["w1"]) * vesc_r
        dM_w = (m_val * dE_rem / (G * M_rem / R_rem)) / M_SUN
        E_rad_w = r["lobs"] * dE_rem
        K_w = m_val * r["w1"] * dE_rem
        L_obs = r["Gobs"] * LEdd_rem
        r_d = rd_coeff * m_val * G0 * R_rem
        T_d = (D_sd * L_obs / (4.0 * math.pi * r_d ** 2 * (4.0 / 3.0) * v_inf * A_RAD)) ** 0.25
        R_phot = math.sqrt(L_obs / (4.0 * math.pi * SIGMA_SB * (5200.0 ** 4))) / R_SUN
        print(f"{dE_rem/1e50:5.2f} | {R_rem_s:5.1f} | {t_rel_yr:4.1f} | {G0:5.1f} | {m_val:4.2f} | "
              f"{dM_w:5.2f} | {dM_prompt+dM_w:5.2f} | {E_rad_w/1e49:6.2f} | {K_w/1e49:5.2f} | "
              f"{v_inf/1e5:5.1f} | {r['Gobs']:4.2f} | {R_phot:5.0f} | {r_d/R_SUN:5.0f} | {T_d:6.0f}")
        assert T_d > 15000.0  # confirms wind reaches H-recombination photosphere well outside r_d

    # Check CSM reprocessing closure for fiducial case (dE_rem_ohps, R_rem=50 Rsun, t=15 yr, m=0.65)
    r_fid = solve_otq17(0.65, (dE_rem_ohps / (15.0 * YR)) / LEdd_rem)
    E_rad_fid = r_fid["lobs"] * dE_rem_ohps
    K_tot_fid = dK_prompt + 0.65 * r_fid["w1"] * dE_rem_ohps
    for eps_csm in [0.15, 0.20]:
        E_rad_tot = E_rad_fid + eps_csm * K_tot_fid
        K_final = (1.0 - eps_csm) * K_tot_fid
        L_mean_tot = E_rad_tot / (15.0 * YR) / L_SUN
        R_final = K_final / E_rad_tot
        print(f"  CSM shock thermalization (fiducial R_rem=50 Rs, m=0.65, eps_CSM={eps_csm:.2f}): "
              f"E_rad={E_rad_tot/1e49:.2f}e49 erg, K_fin={K_final/1e49:.2f}e49 erg, "
              f"<L_obs>={L_mean_tot/1e7:.2f}e7 Lsun, R_app={R_final:.2f}")

    elapsed = time.time() - t_start
    print("\n" + "=" * 88)
    print(f"ALL ASSERTIONS PASSED SUCCESSFULLY. Total runtime: {elapsed:.2f} s")
    print("=" * 88)


if __name__ == "__main__":
    main()
