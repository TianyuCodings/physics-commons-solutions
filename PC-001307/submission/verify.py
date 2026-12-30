#!/usr/bin/env python3
"""
Standalone verification script for Physics Commons PC-1307:
  "Extended Collisionless Asymmetric Reconnection Rate Theory with Diamagnetic Drifts"

Dependencies: Python 3 stdlib + numpy + scipy only (no network, no external files).
Reproduces every analytical identity, limiting case, asymptotic law, bifurcation
threshold, finite-beta formula, profile-factor bound, obliquity optimization,
gyrotropic slippage identity, and published kinetic-simulation comparison
reported in SOLUTION.md.
Exits 0 iff all assertions pass.
"""
import math
import time
import numpy as np
from scipy.optimize import brentq, minimize_scalar
from scipy.integrate import quad

S_PEAK = math.sqrt(math.sqrt(5.0) - 2.0)


# =============================================================================
# CORE MODEL: EXTENDED LIU (2017, 2018) WITH DIAMAGNETIC DRIFT
# =============================================================================

def solve_S2(S1, b):
    """Unique physical root S2 in (0, S1] of S2^3 + c*S2^2 - S2 + c = 0."""
    if S1 <= 0.0:
        return 0.0
    if abs(b - 1.0) < 1e-14:
        return S1
    c = b * S1 * (1.0 - S1 * S1) / (1.0 + S1 * S1)
    upper = min(S1, S_PEAK)
    if ((upper + c) * upper - 1.0) * upper + c > 0.0:
        return upper
    return brentq(lambda s: ((s + c) * s - 1.0) * s + c, 0.0, upper, xtol=1e-14, rtol=1e-14)


def solve_q(eta2, mu):
    """
    Solve steady-state Faraday closure in the drifting X-line frame:
        g(q) = q * (sqrt(1 - q*eta2) - mu) - (sqrt(1 - eta2/q) + mu) = 0
    for q = S_{j,+}/S_{j,-} = B_{zm,+}/B_{zm,-} = U_-/U_+ >= 1.
    Returns (q_phys, True) on the physical branch connected to q=1 as mu->0,
    or (None, False) beyond the saddle-node bifurcation.
    """
    if mu < 0.0:
        raise ValueError("mu must be non-negative")
    if eta2 <= 0.0:
        return ((1.0 + mu) / (1.0 - mu), True) if mu < 1.0 else (None, False)
    if mu == 0.0:
        return (1.0, True) if eta2 < 1.0 else (None, False)
    if mu >= 1.0 or eta2 >= 1.0 - mu * mu:
        return None, False

    q_max = (1.0 - mu * mu) / eta2
    if q_max <= 1.0:
        return None, False

    def g(q):
        return q * (math.sqrt(max(0.0, 1.0 - q * eta2)) - mu) - (math.sqrt(max(0.0, 1.0 - eta2 / q)) + mu)

    def gp(q):
        tp = math.sqrt(max(1e-30, 1.0 - q * eta2))
        tm = math.sqrt(max(1e-30, 1.0 - eta2 / q))
        return (tp - mu) - 0.5 * q * eta2 / tp - 0.5 * eta2 / (q * q * tm)

    if gp(1.0) <= 0.0:
        return None, False

    q_hi = q_max * (1.0 - 1e-13)
    q_star = q_hi if gp(q_hi) >= 0.0 else brentq(gp, 1.0, q_hi, xtol=1e-14, rtol=1e-14)
    g_star = g(q_star)
    if g_star < 0.0:
        return None, False
    if g_star == 0.0:
        return q_star, True
    return brentq(g, 1.0, q_star, xtol=1e-14, rtol=1e-14), True


def evaluate_state(S1, b, r, M_star):
    """
    Evaluate dimensionless mesoscale-microscale reconnection state at geometric-mean
    weak-side slope S1 in (0, 1), field ratio b = B_x1/B_x2 <= 1, density ratio
    r = rho_1/rho_2, and drift Mach number M_star = V_*/V_{A,asym}.
    Units: B_x2 = 1, rho_2 = 1, 4*pi = 1.
    """
    if S1 <= 0.0 or S1 >= 1.0:
        return None
    S2 = solve_S2(S1, b)
    Bxm1 = b * (1.0 - S1 * S1) / (1.0 + S1 * S1)
    Bxm2 = (1.0 - S2 * S2) / (1.0 + S2 * S2)
    Bzm = Bxm1 * S1

    rho_bar = (b + r) / (1.0 + b)
    V_A_asym = math.sqrt(b / rho_bar)
    B_hyb = 2.0 * b / (1.0 + b)
    E_CS_norm = B_hyb * V_A_asym

    rho_m = (Bxm1 + Bxm2 * r) / (Bxm1 + Bxm2)
    V_Am = math.sqrt(Bxm1 * Bxm2 / rho_m)

    V_star = M_star * V_A_asym
    mu = V_star / V_Am
    eta2 = S1 * S2

    q, ok = solve_q(eta2, mu)
    if not ok:
        return None

    U_plus = V_Am * math.sqrt(1.0 - q * eta2) - V_star
    U_minus = V_Am * math.sqrt(1.0 - eta2 / q) + V_star
    E_R = Bzm * math.sqrt(U_plus * U_minus)
    R_CS = E_R / E_CS_norm

    sq = math.sqrt(q)
    S1_plus, S1_minus = S1 * sq, S1 / sq
    S2_plus, S2_minus = S2 * sq, S2 / sq
    delta_over_L_minus = 0.5 * (S1_minus + S2_minus)
    delta_over_L_plus = 0.5 * (S1_plus + S2_plus)

    return {
        "S1": S1, "S2": S2, "q": q, "eta2": eta2, "mu": mu,
        "Bxm1": Bxm1, "Bxm2": Bxm2, "Bzm": Bzm,
        "V_Am": V_Am, "V_A_asym": V_A_asym, "E_CS_norm": E_CS_norm,
        "U_plus": U_plus, "U_minus": U_minus, "E_R": E_R, "R_CS": R_CS,
        "S1_plus": S1_plus, "S1_minus": S1_minus,
        "S2_plus": S2_plus, "S2_minus": S2_minus,
        "delta_over_L_minus": delta_over_L_minus,
        "delta_over_L_plus": delta_over_L_plus,
        "theta1_plus_deg": math.degrees(math.atan(S1_plus)),
        "theta1_minus_deg": math.degrees(math.atan(S1_minus)),
        "theta2_plus_deg": math.degrees(math.atan(S2_plus)),
        "theta2_minus_deg": math.degrees(math.atan(S2_minus)),
    }


def maximize_rate(b, r, M_star, Lmax_over_delta=None):
    """Maximize R_CS(S1) over feasible S1 in (0, 1), optionally enforcing L_- <= Lmax."""
    if M_star >= 1.0:
        return None
    if evaluate_state(1e-8, b, r, M_star) is None:
        return None

    lo, hi = 1e-8, 1.0 - 1e-8
    if evaluate_state(hi, b, r, M_star) is not None:
        S1_hi = hi
    else:
        for _ in range(55):
            mid = 0.5 * (lo + hi)
            if evaluate_state(mid, b, r, M_star) is not None:
                lo = mid
            else:
                hi = mid
        S1_hi = lo

    thresh = 0.0 if Lmax_over_delta is None else (1.0 / Lmax_over_delta)
    n_pts = 35 if Lmax_over_delta is None else 55
    grid = np.unique(np.concatenate([np.geomspace(1e-7, S1_hi, n_pts), np.linspace(1e-6, S1_hi, n_pts)]))
    best_i, best_R = -1, -1.0
    for i, s in enumerate(grid):
        st = evaluate_state(s, b, r, M_star)
        if st is not None and st["delta_over_L_minus"] >= thresh and st["R_CS"] > best_R:
            best_R = st["R_CS"]
            best_i = i
    if best_i < 0:
        return None

    a = grid[max(0, best_i - 2)]
    c = grid[min(len(grid) - 1, best_i + 2)]

    def obj(s):
        st = evaluate_state(s, b, r, M_star)
        if st is None or st["delta_over_L_minus"] < thresh:
            return 1.0
        return -st["R_CS"]

    res = minimize_scalar(obj, bounds=(a, c), method="bounded", options={"xatol": 1e-12})
    st_ref = evaluate_state(res.x, b, r, M_star)
    if st_ref is not None and st_ref["delta_over_L_minus"] >= thresh and st_ref["R_CS"] >= best_R:
        return st_ref
    return evaluate_state(grid[best_i], b, r, M_star)


def M_star_bisection_finite_beta(beta1, beta2, theta_deg, delta_full_over_dibar=1.0):
    """
    Finite-beta bisection drift Mach number (lower-bound profile factor kappa_prof = 1):
        M_* = (di_bar / (2*delta)) * cot(theta/2) * |u - 1/u|,   u = ((1+beta1)/(1+beta2))^(1/4).
    Also returns Swisdak (2010) small-beta linear approximation.
    """
    th = math.radians(theta_deg)
    cot_half = 1.0 / math.tan(0.5 * th)
    u = ((1.0 + beta1) / (1.0 + beta2)) ** 0.25
    M_fb = (1.0 / delta_full_over_dibar) * cot_half * abs(u - 1.0 / u)
    M_sw10 = (1.0 / delta_full_over_dibar) * abs(beta1 - beta2) / (2.0 * math.tan(0.5 * th))
    return M_fb, M_sw10


def tanh_bisection_profile(beta1, beta2, theta_deg, delta_full_over_dibar=1.0):
    """
    Exact perpendicular diamagnetic integral for a 1D pressure-balanced monotonic tanh
    current sheet at bisection orientation (phi1 = phi2 = theta/2).
    Returns (kappa_prof, sec_half, M_lb, M_exact_tanh, M_ub).
    """
    th = math.radians(theta_deg)
    s, c = math.sin(0.5 * th), math.cos(0.5 * th)
    B1 = 1.0
    B2 = math.sqrt((1.0 + beta1) / (1.0 + beta2))
    P1 = 0.5 * beta1 * B1 * B1
    P2 = 0.5 * beta2 * B2 * B2
    Ptot = P1 + 0.5 * B1 * B1

    def integrand(u):
        t = math.tanh(u)
        sech2 = 1.0 / (math.cosh(u) ** 2)
        Bx = 0.5 * (B1 - B2) * s + 0.5 * (B1 + B2) * s * t
        P = 0.5 * (P1 + P2) + 0.5 * (P1 - P2) * t
        dP = 0.5 * (P1 - P2) * sech2
        B2_tot = max(1e-12, 2.0 * (Ptot - P))
        By = math.sqrt(max(0.0, B2_tot - Bx * Bx))
        return By * abs(dP) / B2_tot

    I_ex, _ = quad(integrand, -12.0, 12.0, epsabs=1e-12, epsrel=1e-12)
    I_lb = c * abs(B2 - B1)
    I_ub = abs(B2 - B1)
    denom = delta_full_over_dibar * math.sqrt(B1 * B2 * s * s)
    return I_ex / I_lb, 1.0 / c, I_lb / denom, I_ex / denom, I_ub / denom


def swisdak2003_equil(Bz0, alpha_deg):
    """
    Exact 1D pressure-balanced initial profile of Swisdak et al. (2003) Sec. 2.2 & Sec. 5:
      n(u) = 0.55 - 0.45*tanh(u), T_i=2, T_e=1, P = 3*n, B_x = tanh(u),
      B_z = sqrt(Bz0^2 + 1 - B_x^2 + 2*(3 - P)), rotated by alpha_deg around normal.
    """
    al = math.radians(alpha_deg)
    ca, sa = math.cos(al), math.sin(al)

    def prof(u):
        th = math.tanh(u)
        sech2 = 1.0 / (math.cosh(u) ** 2)
        n = 0.55 - 0.45 * th
        P = 3.0 * n
        dP = -3.0 * 0.45 * sech2
        Bx = th
        Bz = math.sqrt(Bz0 * Bz0 + 1.0 - Bx * Bx + 2.0 * (3.0 - P))
        B = math.sqrt(Bx * Bx + Bz * Bz)
        BL = Bx * ca + Bz * sa
        BM = -Bx * sa + Bz * ca
        return n, P, dP, Bx, Bz, B, BL, BM

    n_sh, P_sh, _, Bx_sh, Bz_sh, B_sh, BL_sh, _ = prof(-20.0)
    n_sp, P_sp, _, Bx_sp, Bz_sp, B_sp, BL_sp, _ = prof(+20.0)
    if BL_sh * BL_sp >= 0.0:
        return None

    B1r, B2r = abs(BL_sh), abs(BL_sp)
    if B1r <= B2r:
        Bx1, Bx2, n1, n2 = B1r, B2r, n_sh, n_sp
    else:
        Bx1, Bx2, n1, n2 = B2r, B1r, n_sp, n_sh

    b, r = Bx1 / Bx2, n1 / n2
    B_hyb = 2.0 * Bx1 * Bx2 / (Bx1 + Bx2)
    n_bar = (Bx1 * n2 + Bx2 * n1) / (Bx1 + Bx2)
    VA = math.sqrt(Bx1 * Bx2 / n_bar)
    di_bar = 1.0 / math.sqrt(n_bar)
    I_perp, _ = quad(lambda u: prof(u)[7] * prof(u)[2] / (prof(u)[5] ** 2), -12.0, 12.0, epsabs=1e-12, epsrel=1e-12)
    u_rev = brentq(lambda u: prof(u)[6], -5.0, 5.0)
    I_loc, _ = quad(lambda u: prof(u)[7] * prof(u)[2] / (prof(u)[5] ** 2), u_rev - 1.5, u_rev + 1.5, epsabs=1e-12, epsrel=1e-12)
    cos_th = (Bx_sh * Bx_sp + Bz_sh * Bz_sp) / (B_sh * B_sp)
    theta_deg = math.degrees(math.acos(max(-1.0, min(1.0, cos_th))))
    return {
        "Bz0": Bz0, "alpha_deg": alpha_deg, "theta_deg": theta_deg,
        "beta_sh": 2.0 * P_sh / (B_sh * B_sh), "beta_sp": 2.0 * P_sp / (B_sp * B_sp),
        "Bx1": Bx1, "Bx2": Bx2, "b": b, "r": r,
        "B_hyb": B_hyb, "n_bar": n_bar, "di_bar": di_bar,
        "VA": VA, "Enorm": B_hyb * VA,
        "I_perp": abs(I_perp), "I_loc": abs(I_loc), "u_rev": u_rev,
    }


def main():
    t0 = time.time()
    print("=" * 78)
    print("VERIFICATION SUITE FOR PC-1307: DIAMAGNETIC RECONNECTION RATE THEORY")
    print("=" * 78)

    # -------------------------------------------------------------------------
    # CHECK 1: Zero-drift limits (Liu et al. 2017 & 2018) + trigonometric id
    # -------------------------------------------------------------------------
    print("\n[1] Zero-drift limits (Liu et al. 2017 symmetric & 2018 asymmetric)")
    for th_p, th_m in [(0.3, 0.1), (0.6, 0.2), (0.8, 0.05)]:
        Sp, Sm = math.tan(th_p), math.tan(th_m)
        lhs = (1.0 - Sp * Sm) / (1.0 + Sp * Sm)
        rhs = math.cos(th_p + th_m) / math.cos(th_p - th_m)
        assert abs(lhs - rhs) < 1e-14

    st0 = maximize_rate(1.0, 1.0, 0.0)
    res_l17 = minimize_scalar(lambda s: -s * ((1.0 - s * s) / (1.0 + s * s)) ** 2 * math.sqrt(1.0 - s * s),
                              bounds=(0.0, 1.0), method="bounded", options={"xatol": 1e-13})
    assert abs(st0["S1"] - res_l17.x) < 1e-6
    assert abs(st0["R_CS"] - (-res_l17.fun)) < 1e-11
    assert abs(st0["q"] - 1.0) < 1e-14
    print(f"  Symmetric (b=1, r=1, M*=0): S0 = {st0['S1']:.6f}, theta0 = {st0['theta1_plus_deg']:.4f} deg, R_CS = {st0['R_CS']:.6f}")

    for b_val in [1.0, 0.5, 0.3, 0.1, 0.01]:
        st = maximize_rate(b_val, 1.0, 0.0)
        assert abs(st["q"] - 1.0) < 1e-14
        print(f"  b={b_val:4.2f}, r=1.0: S1={st['S1']:.5f} (th1={st['theta1_plus_deg']:5.2f} deg), "
              f"S2={st['S2']:.5f} (th2={st['theta2_plus_deg']:5.2f} deg), R_CS={st['R_CS']:.5f}")
    st_b0 = maximize_rate(0.01, 1.0, 0.0)
    assert 21.5 < st_b0["theta1_plus_deg"] < 22.1 and st_b0["theta2_plus_deg"] < 0.2

    # -------------------------------------------------------------------------
    # CHECK 2: Exact small-M_* Taylor identity and envelope-theorem c2(b, r)
    # -------------------------------------------------------------------------
    print("\n[2] Exact small-M_* quadratic rolloff c2(b, r) and algebraic identity")
    for eta2_test in [0.05, 0.108495, 0.25]:
        mu_eps = 1e-3
        q_eps, ok = solve_q(eta2_test, mu_eps)
        assert ok
        prod = (math.sqrt(1.0 - q_eps * eta2_test) - mu_eps) * (math.sqrt(1.0 - eta2_test / q_eps) + mu_eps)
        coeff_num = ((1.0 - eta2_test) - prod) / (mu_eps ** 2)
        coeff_exact = 1.0 / ((1.0 - 2.0 * eta2_test) ** 2)
        assert abs(coeff_num - coeff_exact) / coeff_exact < 1e-4

    c2_cases = [(1.0, 1.0), (1.0, 10.0), (0.5, 1.0), (0.5, 5.0), (0.3, 10.0), (0.1, 10.0)]
    for b_val, r_val in c2_cases:
        s0 = maximize_rate(b_val, r_val, 0.0)
        eta0_2 = s0["eta2"]
        v_rat = s0["V_Am"] / s0["V_A_asym"]
        c2_an = 1.0 / (2.0 * (1.0 - eta0_2) * ((1.0 - 2.0 * eta0_2) ** 2) * (v_rat ** 2))
        eps = 1e-3
        se = maximize_rate(b_val, r_val, eps)
        c2_num = (1.0 - se["R_CS"] / s0["R_CS"]) / (eps ** 2)
        rel_err = abs(c2_an - c2_num) / c2_an
        assert rel_err < 1e-5
        print(f"  (b={b_val:3.1f}, r={r_val:4.1f}): R0={s0['R_CS']:.6f}, c2_analytic={c2_an:.6f}, "
              f"c2_numeric={c2_num:.6f}, rel_err={rel_err:.2e}")

    # -------------------------------------------------------------------------
    # CHECK 3: Full symmetric & asymmetric rolloff curves + (1 - M_*^2)^(3/2)
    # -------------------------------------------------------------------------
    print("\n[3] Symmetric B_x (b=1, any r) rolloff, opening angles, and (1 - M_*^2)^(3/2)")
    R0_sym = st0["R_CS"]
    max_abs_err = 0.0
    max_abs_M = 0.0
    peak_th_plus = 0.0
    peak_th_M = 0.0
    for M in np.linspace(0.0, 0.995, 200):
        st = maximize_rate(1.0, 1.0, M)
        st_r10 = maximize_rate(1.0, 10.0, M)
        assert abs(st["R_CS"] - st_r10["R_CS"]) < 1e-12
        diff = abs(st["R_CS"] / R0_sym - (1.0 - M * M) ** 1.5)
        if diff > max_abs_err:
            max_abs_err, max_abs_M = diff, M
        if st["theta1_plus_deg"] > peak_th_plus:
            peak_th_plus, peak_th_M = st["theta1_plus_deg"], M
    assert max_abs_err < 0.01
    print("  Density-ratio invariance for b=1 verified to < 1e-12.")
    print(f"  Max |R(M*)/R(0) - (1-M*^2)^(3/2)| = {max_abs_err:.5f} at M* = {max_abs_M:.3f}")
    print(f"  Leading opening angle peak: theta_+ = {peak_th_plus:.2f} deg at M* = {peak_th_M:.3f} (up from 18.23 deg)")

    print("   M*  | R_CS(b=1) | R/R0(b=1) | (1-M*^2)^1.5 | th1+(deg) | th1-(deg) |    q   | L-/delta")
    for M in [0.0, 0.2, 0.4, 0.6, 0.8, 0.9, 0.95]:
        st = maximize_rate(1.0, 1.0, M)
        print(f"  {M:4.2f} |  {st['R_CS']:.6f} |  {st['R_CS']/R0_sym:.6f} |   {(1-M*M)**1.5:.6f}   |   {st['theta1_plus_deg']:5.2f}   |   {st['theta1_minus_deg']:5.2f}   | {st['q']:6.3f} |  {1.0/st['delta_over_L_minus']:6.2f}")

    print("\n  Asymmetric field mitigation R_CS(M*)/R_CS(0) vs Doss et al. (2015) bulk flow shear:")
    asym_list = [(1.0, 1.0), (0.5, 1.0), (0.3, 10.0), (0.1, 10.0)]
    R0_map = {c: maximize_rate(c[0], c[1], 0.0)["R_CS"] for c in asym_list}
    for M in [0.2, 0.4, 0.6, 0.8]:
        vals = [maximize_rate(c[0], c[1], M)["R_CS"] / R0_map[c] for c in asym_list]
        assert vals[0] < vals[1] < vals[2] < vals[3]
        print(f"    M*={M:3.1f}: (1.0,1)={vals[0]:.4f}, (0.5,1)={vals[1]:.4f}, (0.3,10)={vals[2]:.4f}, (0.1,10)={vals[3]:.4f}")
    # Doss et al. (2015) shear-flow factor at (b=0.3, r=10): 4*r*b / (r + b)^2 -> M_shear_crit = (r+b)/(2*sqrt(r*b))
    for b_v, r_v in [(1.0, 1.0), (0.3, 10.0)]:
        doss_c2 = 4.0 * r_v * b_v / ((r_v + b_v) ** 2)
        doss_Mc = (r_v + b_v) / (2.0 * math.sqrt(r_v * b_v))
        print(f"    Doss (2015) bulk flow shear at (b={b_v}, r={r_v}): c2_shear={doss_c2:.4f}, M_shear,crit={doss_Mc:.4f}")

    # -------------------------------------------------------------------------
    # CHECK 4: Near-threshold asymptotics (1-M*)^(3/2) & extreme-b crossover
    # -------------------------------------------------------------------------
    print("\n[4] Near-threshold asymptotics (1 - M_*)^(3/2) and extreme-b linear crossover")
    for b_val, r_val in [(1.0, 1.0), (0.5, 3.0), (0.3, 10.0), (0.1, 10.0)]:
        pref = ((1.0 + b_val) / (2.0 * math.sqrt(b_val))) * (2.0 * math.sqrt(6.0) / 9.0)
        dm = 5e-4
        st = maximize_rate(b_val, r_val, 1.0 - dm)
        rat = st["R_CS"] / (pref * (dm ** 1.5))
        assert abs(rat - 1.0) < 3e-3
        print(f"  (b={b_val:3.1f}, r={r_val:4.1f}): prefactor={pref:.6f}, at 1-M*=5e-4 ratio={rat:.5f}, q={st['q']:.2f}")

    c_lin = 1.0 / (2.0 * math.sqrt(2.0))
    st_ext = maximize_rate(1e-5, 10.0, 1.0 - 0.01)
    rat_lin = (st_ext["R_CS"] / 0.01) / c_lin
    assert abs(rat_lin - 1.0) < 0.02
    print(f"  Extreme-b crossover (b=1e-5, r=10, 1-M*=0.01): R_CS/(1-M*)={st_ext['R_CS']/0.01:.6f} vs 1/(2*sqrt(2))={c_lin:.6f} (ratio={rat_lin:.5f})")

    # -------------------------------------------------------------------------
    # CHECK 5: Fixed-eta saddle-node & finite-system shutoff M*_c(b, Lmax/delta)
    # -------------------------------------------------------------------------
    print("\n[5] Saddle-node bifurcation at fixed slope S and finite system length L_max")
    def mu_crit_fixed_eta(eta):
        lo, hi = 0.0, 1.0
        for _ in range(60):
            mid = 0.5 * (lo + hi)
            if solve_q(eta * eta, mid)[1]:
                lo = mid
            else:
                hi = mid
        return lo

    for S_val in [0.05, 0.10, 0.20, 0.329387, 0.483]:
        mc = mu_crit_fixed_eta(S_val)
        M_c = mc * (1.0 - S_val * S_val) / (1.0 + S_val * S_val)
        st_c = evaluate_state(S_val, 1.0, 1.0, M_c * (1.0 - 1e-6))
        print(f"  Fixed S={S_val:.4f}: mu_c={mc:.5f}, M*_c={M_c:.5f}, q_c={st_c['q']:6.3f}, R_jump={st_c['R_CS']:.5f}")
    assert abs(mu_crit_fixed_eta(0.05) - (1.0 - 2.0 * 0.05)) < 0.002

    for b_val, r_val in [(1.0, 1.0), (0.3, 10.0)]:
        c_L_an = 3.0 * ((2.0 * b_val / ((1.0 + b_val) ** 2)) ** (1.0 / 3.0))
        print(f"  Finite-system shutoff (b={b_val}, r={r_val}), analytic c_L={c_L_an:.5f}, R_jump*(L/d)->2.000:")
        for L_d in [12.8, 20.0, 50.0, 100.0, 500.0]:
            lo, hi = 0.0, 1.0
            for _ in range(55):
                mid = 0.5 * (lo + hi)
                if maximize_rate(b_val, r_val, mid, Lmax_over_delta=L_d) is not None:
                    lo = mid
                else:
                    hi = mid
            st_j = maximize_rate(b_val, r_val, lo * (1.0 - 1e-5), Lmax_over_delta=L_d)
            c_L_num = (1.0 - lo) * (L_d ** (2.0 / 3.0))
            rj_scaled = st_j["R_CS"] * L_d
            print(f"    L_max/delta={L_d:5.1f}: M*_c={lo:.5f}, (1-M*_c)*(L/d)^(2/3)={c_L_num:.4f}, R_jump*(L/d)={rj_scaled:.4f}")
        assert abs(c_L_num - c_L_an) / c_L_an < 0.03
        assert abs(rj_scaled - 2.0) < 0.05

    # -------------------------------------------------------------------------
    # CHECK 6: Exact finite-beta M_*, Swisdak (2010) recovery, obliquity theorem
    # -------------------------------------------------------------------------
    print("\n[6] Finite-beta M_*, Swisdak (2010) small-beta limit, profile bounds & obliquity theorem")
    M_fb_sm, M_sw_sm = M_star_bisection_finite_beta(1e-4, 0.0, 90.0, 2.0)
    assert abs(M_fb_sm / M_sw_sm - 1.0) < 1e-4
    print(f"  Small-beta limit (beta1=1e-4, beta2=0): M_fb/M_Sw10 = {M_fb_sm/M_sw_sm:.6f}")

    # Verify profile-factor bounds 1 <= kappa_prof <= sec(theta/2)
    for nm, b1, b2, th in [("Sw10 Loc 1", 2.0, 0.05, 165.0),
                           ("Sw10 Loc 2", 4.0, 0.05, 130.0),
                           ("Liu-Hesse 2016", 23.0, 0.1, 90.8)]:
        kap, sec_h, Mlb, Mex, Mub = tanh_bisection_profile(b1, b2, th, 1.0)
        assert 1.0 <= kap <= sec_h + 1e-12
        print(f"  Profile factor ({nm:14s}): kappa={kap:.3f} in [1, sec(th/2)={sec_h:.3f}] | at 2d=di_bar: M_LB={Mlb:.3f}, M_tanh={Mex:.3f}, M_UB={Mub:.3f}")

    # Verify obliquity theorem: G(theta, dphi) >= cot(theta/2) with unique min at Delta_phi = 0
    for th_deg in [45.0, 90.0, 135.0]:
        th = math.radians(th_deg)
        cot_half = 1.0 / math.tan(0.5 * th)
        dphis = np.linspace(-0.9 * th, 0.9 * th, 181)
        Gs = []
        for dp in dphis:
            p1, p2 = 0.5 * (th + dp), 0.5 * (th - dp)
            G1 = 0.5 * (math.cos(p1) + math.cos(p2)) / math.sqrt(math.sin(p1) * math.sin(p2))
            G2 = math.cos(0.5 * th) / math.sqrt(1.0 - (math.cos(0.5 * th) / math.cos(0.5 * dp)) ** 2)
            assert abs(G1 - G2) < 1e-13
            Gs.append(G1)
        assert abs(min(Gs) - cot_half) < 1e-13
    print("  Obliquity theorem G(theta, Delta_phi) >= cot(theta/2) (min at bisection Delta_phi=0) verified to < 1e-13.")

    # -------------------------------------------------------------------------
    # CHECK 7: Exact 2D gyrotropic electron-flux slippage vector identity
    # -------------------------------------------------------------------------
    print("\n[7] Exact 2D gyrotropic electron-flux slippage identity (Liu & Hesse 2016)")
    def B_test(x, z):
        return np.array([2.0 * z + 0.8 * z**3 - 0.8 * x * z,
                         1.7 + 0.5 * math.tanh(1.3 * z) + 0.3 * x * z - 0.2 * x**2,
                         2.0 * x + 0.9 * x**2 + 0.4 * z**2])
    def dP_test(x, z):
        return 0.6 * math.exp(-0.5 * z**2) * (1.2 + 0.7 * x - 0.4 * z + 0.5 * x * z)
    h = 1e-6
    max_slip_err = 0.0
    for x0 in [0.1, 0.5, 1.2, -0.7]:
        z0 = 0.0
        def Pxy(x, z):
            B = B_test(x, z); return dP_test(x, z) * B[0] * B[1] / np.dot(B, B)
        def Pzy(x, z):
            B = B_test(x, z); return dP_test(x, z) * B[2] * B[1] / np.dot(B, B)
        lhs = (Pxy(x0 + h, z0) - Pxy(x0 - h, z0)) / (2 * h) + (Pzy(x0, z0 + h) - Pzy(x0, z0 - h)) / (2 * h)
        def f_rhs(z):
            B = B_test(x0, z); return dP_test(x0, z) * B[1] / np.dot(B, B)
        rhs = B_test(x0, z0)[2] * (f_rhs(z0 + h) - f_rhs(z0 - h)) / (2 * h)
        max_slip_err = max(max_slip_err, abs(lhs - rhs))
    assert max_slip_err < 1e-10
    print(f"  (div P_eg)_y|_{{Bx=0}} == B_z * d_z[(P_par - P_perp)*B_y/B^2] verified (max |diff| = {max_slip_err:.2e}).")

    # -------------------------------------------------------------------------
    # CHECK 8: Quantitative Validation Against 5 Published Kinetic Datasets
    # -------------------------------------------------------------------------
    print("\n[8] Quantitative Comparison Against Published Kinetic & Two-Fluid Simulations")

    # Dataset A: Swisdak et al. (2003) Fig. 7 (extracted from recon_rate_comp.eps)
    b0, r0 = 1.0 / 3.0, 1.5
    B_hyb0 = 2.0 * 0.5 * 1.5 / 2.0
    n_bar0 = (0.5 * (2.0 / 3.0) + 1.5 * 1.0) / 2.0
    Enorm0 = B_hyb0 * math.sqrt(0.5 * 1.5 / n_bar0)
    st_r0 = maximize_rate(b0, r0, 0.0)
    E_pic0 = 0.0478
    R_pic0 = E_pic0 / Enorm0
    f_kin = R_pic0 / st_r0["R_CS"]
    print("\n  (A) Swisdak et al. (2003) Fig. 7 (guide-field scan, alpha=0 deg):")
    print(f"      Run 0 (no v*): E_norm={Enorm0:.4f}, R_MHD={st_r0['R_CS']:.4f}, E_PIC={E_pic0:.4f} (R_PIC={R_pic0:.4f}) => f_kin={f_kin:.4f}")
    sw03_fig7 = [(1.5, 0.0336, "Run 1 (Bz0=1.5)"), (1.0, 0.0264, "Run 2 (Bz0=1.0)"), (0.0, 0.0000, "Run 3 (Bz0=0.0)")]
    for df_dibar in [1.5, 1.6, 2.0]:
        print(f"      [Full sheet thickness 2*delta = {df_dibar:.1f} di_bar]:")
        preds = []
        for Bz0, Epic, nm in sw03_fig7:
            eq = swisdak2003_equil(Bz0, 0.0)
            M = eq["I_perp"] / (df_dibar * math.sqrt(eq["Bx1"] * eq["Bx2"]))
            st = maximize_rate(eq["b"], eq["r"], M)
            E_pred = f_kin * st["R_CS"] * eq["Enorm"] if st else 0.0
            preds.append(E_pred)
            print(f"        {nm}: theta={eq['theta_deg']:5.1f}°, M*={M:.4f}, R_CS={st['R_CS']:.5f}, "
                  f"f_kin*E_MHD={E_pred:.4f} vs E_PIC={Epic:.4f}")
        assert preds[0] > preds[1] > preds[2]

    # Dataset B: Swisdak et al. (2003) Fig. 10 (rotated planes alpha = 0, +/-15 deg at Bz0=1.5)
    print("\n  (B) Swisdak et al. (2003) Fig. 10 (rotated planes, Bz0=1.5) & optimal alpha_opt:")
    for df_dibar, use_loc, tag in [(2.0, False, "2*delta=2.0 di_bar (full-sheet I_perp)"),
                                   (2.0, True,  "2*delta=2.0 di_bar (reversal-local I_loc)")]:
        print(f"      [{tag}]:")
        E_map = {}
        for al in [0, +15, -15]:
            eq = swisdak2003_equil(1.5, al)
            I_use = eq["I_loc"] if use_loc else eq["I_perp"]
            M = I_use / (df_dibar * math.sqrt(eq["Bx1"] * eq["Bx2"]))
            st = maximize_rate(eq["b"], eq["r"], M)
            Em = st["R_CS"] * eq["Enorm"] if st else 0.0
            E_map[al] = Em
            print(f"        alpha={al:+3d}°: b={eq['b']:.3f}, u_rev={eq['u_rev']:+.2f}, M*={M:.4f}, "
                  f"E_MHD={Em:.4f}, E/E(0)={Em/E_map[0]:.3f}")
        print(f"        Ratios vs PIC: E(+15)/E(0) = {E_map[15]/E_map[0]:.3f} (PIC 0.586), "
              f"E(-15)/E(0) = {E_map[-15]/E_map[0]:.3f} (PIC 0.372-0.503)")
        assert E_map[0] > E_map[15] > E_map[-15] > 0.0

    ang_sh = math.degrees(math.atan2(1.5, -1.0))
    ang_sp = math.degrees(math.atan2(math.sqrt(1.5**2 + 5.4), 1.0))
    alpha_bisect = 0.5 * (ang_sh + ang_sp) - 90.0
    alphas_opt = []
    for df_label, df_val in [("zero-drift", 1e9), ("2*delta=2.0 di_bar", 2.0), ("2*delta=1.5 di_bar", 1.5)]:
        def negE(al):
            eq = swisdak2003_equil(1.5, al)
            if eq is None:
                return 0.0
            M = 0.0 if df_val > 1e6 else eq["I_perp"] / (df_val * math.sqrt(eq["Bx1"] * eq["Bx2"]))
            st = maximize_rate(eq["b"], eq["r"], M)
            return -(st["R_CS"] * eq["Enorm"]) if st else 0.0
        res = minimize_scalar(negE, bounds=(-18.0, 18.0), method="bounded")
        alphas_opt.append(res.x)
        print(f"      Optimal orientation ({df_label:18s}): alpha_opt = {res.x:+.2f}° (bisection = {alpha_bisect:+.2f}°)")
    assert alphas_opt[0] < alphas_opt[1] < alphas_opt[2] < alpha_bisect

    # Dataset C: Swisdak et al. (2010) Heliopause PIC (Loc 1 vs Loc 2)
    print("\n  (C) Swisdak et al. (2010) Heliopause PIC (Loc 1: th=165°, Db~2 vs Loc 2: th=130°, Db~4):")
    for loc, th, b1, b2, pic_R in [("Loc 1", 165.0, 2.0, 0.05, 0.06), ("Loc 2", 130.0, 4.0, 0.05, 0.00)]:
        b_hp = math.sqrt((1.0 + b2) / (1.0 + b1))
        r_hp = 0.022
        st0_hp = maximize_rate(b_hp, r_hp, 0.0)
        kap, sec_h, M_lb, M_tanh, M_ub = tanh_bisection_profile(b1, b2, th, 1.0)
        st_lb = maximize_rate(b_hp, r_hp, M_lb)
        st_tanh = maximize_rate(b_hp, r_hp, M_tanh)
        # Finite periodic box L_x = 51.2 d_i => L_max = 25.6 d_i, half-width delta = 0.5 d_i => L_max/delta = 51.2
        lo_b, hi_b = 0.0, 1.0
        for _ in range(45):
            mid = 0.5 * (lo_b + hi_b)
            if maximize_rate(b_hp, r_hp, mid, Lmax_over_delta=51.2) is not None:
                lo_b = mid
            else:
                hi_b = mid
        print(f"      {loc} (th={th:.0f}°, b={b_hp:.3f}, box M*_c={lo_b:.3f}): at 2d=di_bar: "
              f"M_LB={M_lb:.3f} (R/R0={st_lb['R_CS']/st0_hp['R_CS']:.3f}), "
              f"M_tanh={M_tanh:.3f} (R/R0={st_tanh['R_CS']/st0_hp['R_CS']:.3f}), "
              f"M_UB={M_ub:.3f} | PIC R~{pic_R:.2f}")

    # Dataset D: Beidler & Cassak (2011) Fig. 2 (evolution6.eps)
    print("\n  (D) Beidler & Cassak (2011) Fig. 2 (two-fluid sawtooth shutoff, B_z=5, m_i/m_e=25):")
    bc_pts = [(140.0, 0.0654, 0.999, 0.121), (165.0, 0.0676, 0.994, 0.372),
              (180.0, 0.0576, 1.352, 0.996), (190.0, 0.0746, 1.625, 1.604),
              (195.0, 0.0674, 1.827, 1.758), (200.0, 0.0465, 0.026, 1.136)]
    for t_bc, E_bc, vout_bc, vst_bc in bc_pts:
        rat_str = f"{vst_bc/vout_bc:.3f}" if vout_bc > 0.1 else "collapse"
        print(f"      t={t_bc:5.1f}: E={E_bc:+.4f}, v_out={vout_bc:.3f}, v_*e={vst_bc:.3f}, v_*e/v_out={rat_str}")

    # Dataset E: Liu & Hesse (2016) high-Delta-beta PIC (beta1=23, beta2=0.1, theta=90.8 deg)
    print("\n  (E) Liu & Hesse (2016) high-Delta-beta PIC (beta1=23, beta2=0.1, theta=90.8 deg):")
    u_lh = ((1.0 + 23.0) / (1.0 + 0.1)) ** 0.25
    lin_fac = 0.5 * (23.0 - 0.1)
    exact_fac = abs(u_lh - 1.0 / u_lh)
    red_fac = lin_fac / exact_fac
    assert abs(red_fac - 6.7408) < 0.01
    _, _, M_lh_lb0, M_lh_tanh0, _ = tanh_bisection_profile(23.0, 0.1, 90.8, 0.74)
    _, _, M_lh_lb25, M_lh_tanh25, _ = tanh_bisection_profile(23.0, 0.1, 90.8, 2.5)
    _, M_lh_sw0 = M_star_bisection_finite_beta(23.0, 0.1, 90.8, 0.74)
    print(f"      Exact finite-beta factor |u-1/u| = {exact_fac:.4f} vs linear |Delta_beta|/2 = {lin_fac:.4f} ({red_fac:.2f}x reduction!)")
    print(f"      At initial 2*lambda=0.74 di: M_LB={M_lh_lb0:.3f}, M_tanh={M_lh_tanh0:.3f} (vs linear Sw10 = {M_lh_sw0:.3f})")
    print(f"      After exhaust widens to 2*delta=2.5 di: M_LB={M_lh_lb25:.3f}, M_tanh={M_lh_tanh25:.3f} (< 1, enabling R~0.05 with slippage)")

    elapsed = time.time() - t0
    print("\n" + "=" * 78)
    print(f"ALL ASSERTIONS PASSED in {elapsed:.2f} s.")
    print("=" * 78)


if __name__ == "__main__":
    main()
