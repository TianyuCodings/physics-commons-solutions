#!/usr/bin/env python3
"""
Self-contained verification script for Physics Commons Problem PC-001019:
"Existence of self-bound strange stars" (Revision addressing issue #12691).

Dependencies: Python 3 stdlib, numpy, scipy ONLY. No network access, no external files.
Reproduces every numerical result, table, analytic fit, counterexample check,
continuous 1-, 2-, 3-, and 4-segment non-monotonic Class-H optimization, and assertion
in SOLUTION.md and CHANGES.md.
"""
import os
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
import time
import warnings
import numpy as np
from multiprocessing import Pool
from scipy.integrate import quad, solve_ivp
from scipy.interpolate import CubicSpline
from scipy.optimize import brentq, minimize, minimize_scalar
from scipy.stats import norm

warnings.filterwarnings("error", category=RuntimeWarning)

# =============================================================================
# PHYSICAL CONSTANTS (CODATA / IAU, consistent with 0812.2163 & 2601.21911)
# =============================================================================
G_CGS = 6.67430e-8               # cm^3 g^-1 s^-2
C_CGS = 2.99792458e10            # cm s^-1
M_SUN_CGS = 1.98840987e33        # g
R_SUN_KM = 1.476625038           # G M_sun / c^2 [km]
T_SUN_S = 4.925490947e-6         # G M_sun / c^3 [s]
HBARC_MEV_FM = 197.3269804       # MeV fm
MEV_FM3_TO_DYNE_CM2 = 1.602176634e33
G_OVER_C2_KM2 = (G_CGS / C_CGS**2) * 1e10
G_OVER_C4_KM2 = (G_CGS / C_CGS**4) * 1e10
MEV_FM3_TO_KM2 = MEV_FM3_TO_DYNE_CM2 * G_OVER_C4_KM2
KM3_TO_I_CGS = 1e15 * (C_CGS**2 / G_CGS)

# Read et al. (2009, 0812.2163) Table II SLy low-density crust parameters
SLY_CRUST_K = [6.80110e-9, 1.06186e-6, 5.32697e1, 3.99874e-8]
SLY_CRUST_G = [1.58425, 1.28733, 0.62223, 1.35692]
SLY_CRUST_RHO_HI = [2.44034e7, 3.78358e11, 2.62780e12]

# Read et al. (2009, 0812.2163) Table III published EOSs with M_max >= 1.94 M_sun
READ2009_EOSS = [
    ("SLy",  34.384, 3.005, 2.988, 2.851),
    ("AP3",  34.392, 3.166, 3.573, 3.281),
    ("AP4",  34.269, 2.830, 3.445, 3.348),
    ("WFF1", 34.031, 2.519, 3.791, 3.660),
    ("WFF2", 34.233, 2.888, 3.475, 3.517),
    ("ENG",  34.437, 3.514, 3.130, 3.168),
    ("MPA1", 34.495, 3.446, 3.572, 2.887),
    ("MS1",  34.858, 3.224, 3.033, 1.325),
    ("MS1b", 34.855, 3.456, 3.011, 1.425),
    ("GNH3", 34.648, 2.664, 2.194, 2.304),
    ("H4",   34.669, 2.909, 2.246, 2.144),
    ("ALF2", 34.616, 4.070, 2.411, 1.890),
    ("ALF4", 34.314, 3.009, 3.438, 1.803),
]

# =============================================================================
# 1. FULL-GR STRUCTURE & PERTURBATION SOLVER (DOP853 WITH PRESSURE-SCALED ATOL)
# =============================================================================
class PiecewiseEOS:
    """Cold barotropic EOS P -> (eps, deps/dP) in km^-2 with exact transition handling."""
    def __init__(self, segments, p_breaks, eps_surf=0.0, name="EOS"):
        self.segments = segments
        self.p_breaks = list(p_breaks)
        self.eps_surf = eps_surf
        self.name = name

    def eval_segment(self, idx, P):
        return self.segments[idx](P)


def k2_from_C_y(C, y):
    if C < 1e-3:
        y3 = y + 3.0
        t0 = (2.0 - y) / y3
        t1 = (y * y - 6.0 * y - 6.0) / (y3**2) * C
        t2 = (y**3 + 34.0 * y**2 - 8.0 * y + 12.0) / (7.0 * y3**3) * C**2
        return 0.5 * (1.0 - 2.0 * C)**2 * (t0 + t1 + t2)
    num = (8.0 / 5.0) * C**5 * (1.0 - 2.0 * C)**2 * (2.0 - y + 2.0 * C * (y - 1.0))
    den = (
        2.0 * C * (6.0 - 3.0 * y + 3.0 * C * (5.0 * y - 8.0))
        + 4.0 * C**3 * (13.0 - 11.0 * y + C * (3.0 * y - 2.0) + 2.0 * C**2 * (1.0 + y))
        + 3.0 * (1.0 - 2.0 * C)**2 * (2.0 - y + 2.0 * C * (y - 1.0)) * np.log(1.0 - 2.0 * C)
    )
    return num / den


def sigma2_and_j2_from_C_ym(C, ym):
    """Damour-Nagar (2009) / Miyazono-Kyutoku-Yagi (2612.18223 Eq. 93) irrotational magnetic Love."""
    if C < 1e-2:
        rem = 0.0
        x = 2.0 * C
        xk = x**5
        for k in range(5, 25):
            rem -= 3.0 * xk / (k * (k - 1))
            xk *= x
        den = 24.0 * (ym + 1.0) * C**5 + (ym - 3.0) * rem
    else:
        den = (
            24.0 * (ym + 1.0) * C**5
            + (ym - 3.0) * (
                4.0 * C**4 + 4.0 * C**3 + 6.0 * C**2 - 6.0 * C
                + 3.0 * (2.0 * C - 1.0) * np.log(1.0 - 2.0 * C)
            )
        )
    num = (2.0 / 5.0) * (2.0 * C - 1.0) * (ym - 3.0)
    sigma2 = num / den
    j2 = 48.0 * sigma2 * C**5
    return sigma2, j2


def j2_sigma2_from_C_z_LP(C, z):
    """Landry-Poisson (2015) / Binnington-Poisson (2009) odd-parity h0 matching for both static & irrotational."""
    y = 2.0 * C
    if y < 1e-2:
        I_y = sum((n + 1.0) / (n + 5.0) * y**(n + 5) for n in range(25))
    else:
        I_y = y**3 / 3.0 + y**2 + 3.0 * y + 4.0 * np.log(1.0 - y) + y / (1.0 - y)
    z_g = (3.0 - 2.0 * y) / (1.0 - y)
    dI = y**5 / ((1.0 - y)**2)
    alpha = (z_g - z) / (dI + (z - z_g) * I_y)
    j2 = -4.0 * (alpha / 5.0) * (y**5)
    Sigma2 = j2 / (48.0 * C**5)
    return Sigma2, j2


def solve_star(eos: PiecewiseEOS, P_c: float, r0: float = 1e-4, rtol: float = 1e-8, atol: float = 1e-10,
               r_max: float = 50.0, max_step: float = np.inf, include_static_mag: bool = False):
    """Integrate TOV + electric y_e + irrotational magnetic y_m + Hartle omega_bar (+ optional static z_s).
    Uses segment-pressure-scaled atol on P to guarantee 8-digit convergence in low-density outer crusts."""
    n_seg = len(eos.segments)
    seg_idx = next(i for i in range(n_seg) if P_c <= eos.p_breaks[i + 1] or i == n_seg - 1)
    eps_c, deps_c = eos.eval_segment(seg_idx, P_c)

    m0 = (4.0 * np.pi / 3.0) * eps_c * r0**3
    P0 = P_c - (2.0 * np.pi / 3.0) * (eps_c + P_c) * (eps_c + 3.0 * P_c) * r0**2
    ye0 = 2.0 - (4.0 * np.pi / 7.0) * (eps_c / 3.0 + 11.0 * P_c + (eps_c + P_c) * deps_c) * r0**2
    ym0 = 3.0 + (16.0 * np.pi / 7.0) * (eps_c - P_c) * r0**2
    w0 = 1.0 + (8.0 * np.pi / 5.0) * (eps_c + P_c) * r0**2
    dw0 = (16.0 * np.pi / 5.0) * (eps_c + P_c) * r0

    if include_static_mag:
        zi0 = 3.0 + (4.0 * np.pi / 7.0) * ((eps_c + P_c) + (8.0 / 3.0) * eps_c) * r0**2
        zs0 = 3.0 + (4.0 * np.pi / 7.0) * (5.0 * (eps_c + P_c) + (8.0 / 3.0) * eps_c) * r0**2
        state = np.array([m0, P0, ye0, ym0, w0, dw0, zi0, zs0], dtype=float)
    else:
        state = np.array([m0, P0, ye0, ym0, w0, dw0], dtype=float)
    r_cur = r0

    for idx in range(seg_idx, -1, -1):
        P_target = eos.p_breaks[idx]
        P_stop = max(1e-16 * P_c, 1e-32) if (idx == 0 and eos.eps_surf == 0.0) else P_target
        P_scale = max(state[1], P_stop, 1e-24)
        p_atol = min(atol, P_scale * rtol * 1e-2)
        if include_static_mag:
            atol_vec = np.array([atol, p_atol, atol * 10.0, atol * 10.0, atol * 10.0, atol * 10.0, atol * 10.0, atol * 10.0])
        else:
            atol_vec = np.array([atol, p_atol, atol * 10.0, atol * 10.0, atol * 10.0, atol * 10.0])

        def rhs(r, y):
            m, P, ye, ym, w, dw = y[:6]
            P_eval = max(P, max(P_stop * 0.5, 0.0))
            eps, deps = eos.eval_segment(idx, P_eval)
            f = 1.0 - 2.0 * m / r
            if f <= 1e-8 or abs(ye) > 1e5 or abs(ym) > 1e5:
                return [0.0] * len(y)
            elam = 1.0 / f
            dm = 4.0 * np.pi * r * r * eps
            nu_p = 2.0 * elam * (m + 4.0 * np.pi * r**3 * P_eval) / (r * r)
            dP = -0.5 * (eps + P_eval) * nu_p
            F_e = elam * (1.0 + 4.0 * np.pi * r * r * (P_eval - eps))
            r2Q_e = elam * (4.0 * np.pi * r * r * (5.0 * eps + 9.0 * P_eval + (eps + P_eval) * deps) - 6.0) - (r * nu_p)**2
            dye = -(ye * ye + ye * F_e + r2Q_e) / r
            A_m = -1.0 + elam * (2.0 * m / r + 4.0 * np.pi * r * r * (P_eval - eps))
            B_m = -elam * (6.0 - 6.0 * m / r + 4.0 * np.pi * r * r * (eps - P_eval))
            dym = -(ym * ym + A_m * ym + B_m) / r
            ddw = -4.0 * (1.0 - np.pi * r * r * (eps + P_eval) * elam) / r * dw + 16.0 * np.pi * (eps + P_eval) * elam * w
            if include_static_mag:
                zi, zs = y[6], y[7]
                if abs(zi) > 1e5 or abs(zs) > 1e5:
                    return [0.0] * 8
                ep_t = 4.0 * np.pi * r * r * (eps + P_eval) * elam
                geo_t = (6.0 * r - 4.0 * m) / (r - 2.0 * m)
                dzi = -(zi * zi - zi - ep_t * zi - (geo_t - 2.0 * ep_t)) / r
                dzs = -(zs * zs - zs - ep_t * zs - (geo_t + 2.0 * ep_t)) / r
                return [dm, dP, dye, dym, dw, ddw, dzi, dzs]
            return [dm, dP, dye, dym, dw, ddw]

        def hit_target(r, y):
            return y[1] - P_stop
        hit_target.terminal = True
        hit_target.direction = -1

        def hit_horizon(r, y):
            return (1.0 - 2.0 * y[0] / r) - 0.02
        hit_horizon.terminal = True
        hit_horizon.direction = -1

        seg_max_step = min(max_step, 0.2 if (idx <= 1 and eos.eps_surf == 0.0) else max_step)
        sol = solve_ivp(rhs, (r_cur, r_max), state, method='DOP853',
                        events=[hit_target, hit_horizon], rtol=rtol, atol=atol_vec, max_step=seg_max_step)
        if len(sol.t_events[0]) == 0:
            raise RuntimeError(f"Did not reach P_stop={P_stop} in segment {idx}")
        r_cur = float(sol.t_events[0][0])
        state = sol.y_events[0][0].copy()

        if idx > 0:
            eps_in, _ = eos.eval_segment(idx, P_target)
            eps_out, _ = eos.eval_segment(idx - 1, P_target)
            delta_eps = eps_in - eps_out
            if abs(delta_eps) > 0.0:
                state[2] += -4.0 * np.pi * r_cur**3 * delta_eps / (state[0] + 4.0 * np.pi * r_cur**3 * P_target)

    R, M, ye_R, ym_R, w_R, dw_R = r_cur, state[0], state[2], state[3], state[4], state[5]
    if eos.eps_surf > 0.0:
        ye_R -= 4.0 * np.pi * R**3 * eos.eps_surf / M
    else:
        eps_tail, _ = eos.eval_segment(0, P_stop)
        ye_R -= 4.0 * np.pi * R**3 * eps_tail / M

    C = M / R
    k2 = k2_from_C_y(C, ye_R)
    Lambda2 = (2.0 / 3.0) * k2 / (C**5)
    Sigma2, j2 = sigma2_and_j2_from_C_ym(C, ym_R)
    J = (R**4 / 6.0) * dw_R
    Omega = w_R + (R / 3.0) * dw_R
    I_km3 = J / Omega

    out = {
        "M_sun": M / R_SUN_KM, "M_km": M, "R_km": R, "C": C,
        "k2": k2, "Lambda2": Lambda2, "j2": j2, "Sigma2": Sigma2,
        "I_bar": I_km3 / (M**3), "I_tilde": I_km3 / (M * R**2),
        "I_45": I_km3 * KM3_TO_I_CGS / 1e45,
        "P_c_MeV_fm3": P_c / MEV_FM3_TO_KM2,
    }
    if include_static_mag:
        si_lp, ji_lp = j2_sigma2_from_C_z_LP(C, state[6])
        ss_lp, js_lp = j2_sigma2_from_C_z_LP(C, state[7])
        out["Sigma2_LP_irrot"] = si_lp
        out["j2_LP_irrot"] = ji_lp
        out["Sigma2_static"] = ss_lp
        out["j2_static"] = js_lp
    return out


def solve_k3_octupolar(eos: PiecewiseEOS, P_c: float, r0: float = 1e-4, rtol: float = 1e-9, atol: float = 1e-11):
    """Integrate TOV + octupolar (l=3) electric tidal Riccati ODE (Damour & Nagar 2009 Eq. 56)."""
    n_seg = len(eos.segments)
    seg_idx = next(i for i in range(n_seg) if P_c <= eos.p_breaks[i + 1] or i == n_seg - 1)
    ec, dec = eos.eval_segment(seg_idx, P_c)
    m0 = (4.0 * np.pi / 3.0) * ec * r0**3
    P0 = P_c - (2.0 * np.pi / 3.0) * (ec + P_c) * (ec + 3.0 * P_c) * r0**2
    y30 = 3.0 - (4.0 * np.pi / 9.0) * (2.0 * ec / 3.0 + 12.0 * P_c + (ec + P_c) * dec) * r0**2
    st = np.array([m0, P0, y30], dtype=float)
    r_cur = r0
    for idx in range(seg_idx, -1, -1):
        P_target = eos.p_breaks[idx]
        P_stop = max(1e-16 * P_c, 1e-32) if (idx == 0 and eos.eps_surf == 0.0) else P_target
        p_atol = min(atol, max(st[1], P_stop, 1e-24) * rtol * 1e-2)
        def rhs(r, y):
            m, P, y3 = y
            Pe = max(P, max(P_stop * 0.5, 0.0))
            eps, deps = eos.eval_segment(idx, Pe)
            elam = 1.0 / (1.0 - 2.0 * m / r)
            dm = 4.0 * np.pi * r * r * eps
            nup = 2.0 * elam * (m + 4.0 * np.pi * r**3 * Pe) / (r * r)
            dP = -0.5 * (eps + Pe) * nup
            Fe = elam * (1.0 + 4.0 * np.pi * r * r * (Pe - eps))
            r2Q = elam * (4.0 * np.pi * r * r * (5.0 * eps + 9.0 * Pe + (eps + Pe) * deps) - 12.0) - (r * nup)**2
            return [dm, dP, -(y3 * y3 + y3 * Fe + r2Q) / r]
        ev = lambda r, y: y[1] - P_stop
        ev.terminal = True; ev.direction = -1
        sol = solve_ivp(rhs, (r_cur, 40.0), st, method='DOP853', events=ev,
                        rtol=rtol, atol=[atol, p_atol, atol * 10.0], max_step=0.3)
        r_cur, st = float(sol.t_events[0][0]), sol.y_events[0][0].copy()
        if idx > 0:
            ein, _ = eos.eval_segment(idx, P_target)
            eout, _ = eos.eval_segment(idx - 1, P_target)
            if abs(ein - eout) > 0.0:
                st[2] += -4.0 * np.pi * r_cur**3 * (ein - eout) / (st[0] + 4.0 * np.pi * r_cur**3 * P_target)
    R, M, y = r_cur, st[0], st[2]
    if eos.eps_surf > 0.0:
        y -= 4.0 * np.pi * R**3 * eos.eps_surf / M
    C = M / R
    num = (8.0 / 7.0) * C**7 * (1.0 - 2.0 * C)**2 * (2.0 * (y - 1.0) * C**2 - 3.0 * (y - 2.0) * C + y - 3.0)
    den = (
        2.0 * C * (4.0 * (y + 1.0) * C**5 + 2.0 * (9.0 * y - 2.0) * C**4 - 20.0 * (7.0 * y - 9.0) * C**3
                   + 5.0 * (37.0 * y - 72.0) * C**2 - 45.0 * (2.0 * y - 5.0) * C + 15.0 * (y - 3.0))
        + 15.0 * (1.0 - 2.0 * C)**2 * (2.0 * (y - 1.0) * C**2 - 3.0 * (y - 2.0) * C + y - 3.0) * np.log(1.0 - 2.0 * C)
    )
    k3 = num / den
    Lam3 = (2.0 / 15.0) * k3 / (C**7)
    mu3_tilde = k3 / (960.0 * C**7)  # HFB (2020) Eq. (1.7) footnote: Lambda_3 / 128
    return k3, Lam3, mu3_tilde


# =============================================================================
# 2. PUBLISHED EOS CONSTRUCTORS, MULTI-SEGMENT CORES & VECTORIZED RK4 ENGINE
# =============================================================================
def _sly_crust_a():
    a_list = [0.0]
    for i in range(1, 4):
        rb = SLY_CRUST_RHO_HI[i - 1]
        ai = (a_list[-1]
              + SLY_CRUST_K[i - 1] * (rb**(SLY_CRUST_G[i - 1] - 1.0)) / (SLY_CRUST_G[i - 1] - 1.0)
              - SLY_CRUST_K[i] * (rb**(SLY_CRUST_G[i] - 1.0)) / (SLY_CRUST_G[i] - 1.0))
        a_list.append(ai)
    return a_list


def compute_sly_crust_enthalpy(rho_g_cm3, outer_crust_only=False):
    """Exact polytropic pseudo-enthalpy h(rho) = ln(mu(rho)/mu_0) for Read et al. (2009) Table II SLy crust.
    When outer_crust_only=True, extrapolates pre-neutron-drip segment 1 (Gamma=1.28733) up to rho_g_cm3
    (matching make_crusted_strange_star_eos at canonical 4.3e11 g/cm^3)."""
    a_list = _sly_crust_a()
    if outer_crust_only and rho_g_cm3 > SLY_CRUST_RHO_HI[0]:
        i = 1
        mu_ratio = 1.0 + a_list[i] + (SLY_CRUST_G[i] / (SLY_CRUST_G[i] - 1.0)) * SLY_CRUST_K[i] * (rho_g_cm3**(SLY_CRUST_G[i] - 1.0))
        return float(np.log(mu_ratio))
    rho_hi = SLY_CRUST_RHO_HI + [np.inf]
    for i in range(4):
        if rho_g_cm3 <= rho_hi[i]:
            mu_ratio = 1.0 + a_list[i] + (SLY_CRUST_G[i] / (SLY_CRUST_G[i] - 1.0)) * SLY_CRUST_K[i] * (rho_g_cm3**(SLY_CRUST_G[i] - 1.0))
            return float(np.log(mu_ratio))
    raise ValueError("rho out of range")


def make_mit_bag_eos(B_MeV, cs2=1.0 / 3.0, name=None):
    eps_s = 4.0 * B_MeV * MEV_FM3_TO_KM2
    inv = 1.0 / cs2
    return PiecewiseEOS([lambda P: (eps_s + inv * P, inv)], [0.0, np.inf], eps_surf=eps_s,
                        name=name or f"MIT(B={B_MeV})")


def make_linear_selfbound_eos(eps_s_MeV, cs2, name=None):
    eps_s = eps_s_MeV * MEV_FM3_TO_KM2
    inv = 1.0 / cs2
    return PiecewiseEOS([lambda P: (eps_s + inv * P, inv)], [0.0, np.inf], eps_surf=eps_s,
                        name=name or f"SB(es={eps_s_MeV},cs2={cs2:.2f})")


def make_interacting_bag_eos(B_MeV, g_tilde, name=None):
    """Two-parameter interacting/CFL SQM EOS (Xie et al. 2506.22781)."""
    B = B_MeV * MEV_FM3_TO_KM2
    if abs(g_tilde) < 1e-12:
        return make_mit_bag_eos(B_MeV, 1.0 / 3.0, name=name or f"IntBag(B={B_MeV},g=0)")
    g = g_tilde * np.sqrt(B)
    def seg(P):
        rt_p = np.sqrt(P + B + g * g)
        eps_exact = 3.0 * P + 4.0 * B + 4.0 * g * g - 4.0 * g * rt_p
        deps_exact = 3.0 - 2.0 * g / rt_p
        return eps_exact, deps_exact
    eps_s_exact, _ = seg(0.0)
    return PiecewiseEOS([seg], [0.0, np.inf], eps_surf=eps_s_exact,
                        name=name or f"IntBag(B={B_MeV},g={g_tilde})")


def make_exact_massive_sqm(B_MeV, ms_MeV, a4=1.0, name=None):
    """Exact T=0 beta-equilibrated, electrically neutral u,d,s,e Fermi gas with bag B and QCD a4."""
    def P_f(mu, m, deg=3.0):
        if mu <= m:
            return 0.0
        kf = np.sqrt(mu * mu - m * m)
        if m < 1e-6:
            return deg * mu**4 / (12.0 * np.pi**2)
        return deg / (24.0 * np.pi**2) * (mu * kf * (2 * mu * mu - 5 * m * m) + 3 * m**4 * np.log((mu + kf) / m))
    def n_f(mu, m, deg=3.0):
        return 0.0 if mu <= m else deg * (mu * mu - m * m)**1.5 / (3.0 * np.pi**2)
    def e_f(mu, m, deg=3.0):
        return mu * n_f(mu, m, deg) - P_f(mu, m, deg)

    def eval_at_mud(mu_d):
        mu_e = brentq(lambda me: (2.0 / 3.0) * a4 * n_f(mu_d - me, 0, 3) - (1.0 / 3.0) * a4 * n_f(mu_d, 0, 3)
                      - (1.0 / 3.0) * a4 * n_f(mu_d, ms_MeV, 3) - n_f(me, 0, 1), 0.0, 0.5 * mu_d, xtol=1e-11)
        mu_u = mu_d - mu_e
        P_tot = (a4 * (P_f(mu_u, 0, 3) + P_f(mu_d, 0, 3) + P_f(mu_d, ms_MeV, 3)) + P_f(mu_e, 0, 1)) / (HBARC_MEV_FM**3) - B_MeV
        E_tot = (a4 * (e_f(mu_u, 0, 3) + e_f(mu_d, 0, 3) + e_f(mu_d, ms_MeV, 3)) + e_f(mu_e, 0, 1)) / (HBARC_MEV_FM**3) + B_MeV
        return P_tot, E_tot

    mu_0 = brentq(lambda m: eval_at_mud(m)[0], 240.0, 460.0, xtol=1e-10)
    mus = np.concatenate([[mu_0], np.geomspace(mu_0 + 1e-4, 950.0, 400)])
    Ps, Es = [], []
    for m in mus:
        p, e = eval_at_mud(m)
        Ps.append(max(p, 0.0) * MEV_FM3_TO_KM2)
        Es.append(e * MEV_FM3_TO_KM2)
    Ps[0] = 0.0
    cs = CubicSpline(np.array(Ps), np.array(Es))
    dcs = cs.derivative()
    return PiecewiseEOS([lambda P: (float(cs(P)), float(dcs(P)))], [0.0, np.inf], eps_surf=float(Es[0]),
                        name=name or f"mSQM(B={B_MeV},ms={ms_MeV})")


def make_czz_map_eos():
    a1, g1, a2, g2 = 0.00532781, 0.191371, 84.4709, 1.61011
    s = R_SUN_KM**2
    def seg(P):
        ph = max(P * s, 1e-40)
        return (a1 * ph**g1 + a2 * ph**g2) / s, a1 * g1 * ph**(g1 - 1.0) + a2 * g2 * ph**(g2 - 1.0)
    return PiecewiseEOS([seg], [0.0, np.inf], eps_surf=0.0, name="CZZ_MAP")


def make_read2009_eos(log_p1, G1, G2, G3, name="Read2009"):
    rho1, rho2 = 10.0**14.7, 10.0**15.0
    p1_g = (10.0**log_p1) / (C_CGS**2)
    K1 = p1_g / (rho1**G1)
    K2 = p1_g / (rho1**G2)
    K3 = (K2 * rho2**G2) / (rho2**G3)
    rho0 = (SLY_CRUST_K[3] / K1)**(1.0 / (G1 - SLY_CRUST_G[3]))
    Ks = SLY_CRUST_K + [K1, K2, K3]
    Gs = SLY_CRUST_G + [G1, G2, G3]
    rho_brks = [0.0] + SLY_CRUST_RHO_HI + [rho0, rho1, rho2, np.inf]
    a_list = [0.0]
    for i in range(1, len(Ks)):
        rb = rho_brks[i]
        a_list.append(a_list[-1] + Ks[i - 1] * rb**(Gs[i - 1] - 1.0) / (Gs[i - 1] - 1.0)
                      - Ks[i] * rb**(Gs[i] - 1.0) / (Gs[i] - 1.0))
    p_brks = [0.0] + [Ks[i] * (rho_brks[i]**Gs[i]) * G_OVER_C2_KM2 for i in range(1, len(Ks))] + [np.inf]
    segs = []
    for K_i, G_i, a_i in zip(Ks, Gs, a_list):
        def mk(K=K_i, G=G_i, a=a_i):
            def seg(P):
                pg = max(P / G_OVER_C2_KM2, 1e-40)
                rho = (pg / K)**(1.0 / G)
                eg = (1.0 + a) * rho + pg / (G - 1.0)
                return eg * G_OVER_C2_KM2, (eg + pg) / (G * pg)
            return seg
        segs.append(mk())
    return PiecewiseEOS(segs, p_brks, eps_surf=0.0, name=name)


def make_crusted_strange_star_eos(core_eos: PiecewiseEOS, rho_base_g_cm3: float, name=None):
    if rho_base_g_cm3 <= 0.0:
        return core_eos
    a_list = _sly_crust_a()
    rho_mid = SLY_CRUST_RHO_HI[0]
    def mk_c(K, G, a):
        def seg(P):
            pg = max(P / G_OVER_C2_KM2, 1e-40)
            rho = (pg / K)**(1.0 / G)
            eg = (1.0 + a) * rho + pg / (G - 1.0)
            return eg * G_OVER_C2_KM2, (eg + pg) / (G * pg)
        return seg
    segs = [mk_c(SLY_CRUST_K[0], SLY_CRUST_G[0], a_list[0])]
    p_brks = [0.0]
    if rho_base_g_cm3 <= rho_mid:
        P_base = SLY_CRUST_K[0] * (rho_base_g_cm3**SLY_CRUST_G[0]) * G_OVER_C2_KM2
        p_brks.append(P_base)
    else:
        p_brks.append(SLY_CRUST_K[0] * (rho_mid**SLY_CRUST_G[0]) * G_OVER_C2_KM2)
        segs.append(mk_c(SLY_CRUST_K[1], SLY_CRUST_G[1], a_list[1]))
        P_base = SLY_CRUST_K[1] * (rho_base_g_cm3**SLY_CRUST_G[1]) * G_OVER_C2_KM2
        p_brks.append(P_base)
    for i, cseg in enumerate(core_eos.segments):
        if core_eos.p_breaks[i + 1] > P_base:
            segs.append(cseg)
            p_brks.append(core_eos.p_breaks[i + 1])
    return PiecewiseEOS(segs, p_brks, eps_surf=0.0, name=name or f"{core_eos.name}+crust")


def pqcd_consistent(mu_GeV, n_fm3, p_MeV, X_list=(1, 2, 4)):
    """Komoltsev & Kurkela (2022, 2111.05350 Table I & Secs. II-III, Eqs. 3-14) causal pQCD filter.
    Strictly requires mu_L < mu_H = 2.6 GeV (no unchecked pass above the pQCD matching scale)."""
    anchors = {1: (6.14, 2334.0), 2: (6.47, 3823.0), 4: (6.87, 4284.0)}
    mu_L, mu_H = mu_GeV * 1000.0, 2600.0
    if mu_L >= mu_H:
        return False
    for X in X_list:
        n_H, p_H = anchors[X]
        if n_fm3 / mu_L > n_H / mu_H:
            continue
        dp = p_H - p_MeV
        dp_min = (mu_H**2 - mu_L**2) / (2.0 * mu_L) * n_fm3
        dp_max = (mu_H**2 - mu_L**2) / (2.0 * mu_H) * n_H
        if dp_min <= dp <= dp_max:
            return True
    return False


def _build_cet_envelope(cet_type="soft", rho_m=1.0e14):
    """Precompute thermodynamically consistent SLy + Chiral-EFT (n_L = 1.1 n_0) envelope segments
    and RK4 lookup tables. Connects SLy crust at rho_m to Komoltsev & Kurkela (2022) Table I
    (mu_L, n_L, P_L) via an exact C^inf causal cubic P(mu) bridge so that the integrated enthalpy
    h(P_L) = ln(mu_L / mu_0) has ZERO chemical-potential discontinuity (delta_mu = 0)."""
    a_list = _sly_crust_a()
    mu_L, n_L, P_L = (966.0, 0.176, 2.163) if cet_type == "soft" else (978.0, 0.176, 3.542)
    eps_L = mu_L * n_L - P_L
    h0 = compute_sly_crust_enthalpy(rho_m)
    mu0 = 930.412 * np.exp(h0)
    p_m_g = SLY_CRUST_K[3] * rho_m**SLY_CRUST_G[3]
    eps_m_g = (1.0 + a_list[3]) * rho_m + p_m_g / (SLY_CRUST_G[3] - 1.0)
    P0 = p_m_g * G_OVER_C2_KM2 / MEV_FM3_TO_KM2
    eps0 = eps_m_g * G_OVER_C2_KM2 / MEV_FM3_TO_KM2
    n0 = (eps0 + P0) / mu0
    dmu = mu_L - mu0
    nbar = (P_L - P0) / dmu
    b_c = 3.0 * (n0 + n_L - 2.0 * nbar) / (dmu**2)
    a_c = (n_L - n0) / dmu - b_c * dmu

    P_m_km2 = P0 * MEV_FM3_TO_KM2
    P_L_km2, eps_L_km2 = P_L * MEV_FM3_TO_KM2, eps_L * MEV_FM3_TO_KM2

    def mk_c(K, G, a):
        def seg(P):
            pg = max(P / G_OVER_C2_KM2, 1e-40)
            rho = (pg / K)**(1.0 / G)
            eg = (1.0 + a) * rho + pg / (G - 1.0)
            return eg * G_OVER_C2_KM2, (eg + pg) / (G * pg)
        return seg

    def bridge_seg(P_km2, P0=P0, n0=n0, a_c=a_c, b_c=b_c, dmu=dmu, mu0=mu0, eps0=eps0):
        Pm = P_km2 / MEV_FM3_TO_KM2
        if Pm <= P0:
            deps0 = (mu0 / n0) * a_c
            return (eps0 + (Pm - P0) * deps0) * MEV_FM3_TO_KM2, deps0
        x = min(max((Pm - P0) / max(n0, 1e-6), 0.0), dmu)
        for _ in range(12):
            fx = P0 + x * (n0 + x * (0.5 * a_c + (b_c / 3.0) * x)) - Pm
            dfx = n0 + x * (a_c + b_c * x)
            dx = fx / max(dfx, 1e-12)
            x -= dx
            if abs(dx) < 1e-13:
                break
        mu = mu0 + x
        n = n0 + x * (a_c + b_c * x)
        dn_dmu = a_c + 2.0 * b_c * x
        eps = mu * n - Pm
        deps_dP = (mu / n) * dn_dmu
        return eps * MEV_FM3_TO_KM2, deps_dP

    segs = [mk_c(SLY_CRUST_K[i], SLY_CRUST_G[i], a_list[i]) for i in range(4)]
    p_brks = [0.0] + [SLY_CRUST_K[i] * (SLY_CRUST_RHO_HI[i]**SLY_CRUST_G[i]) * G_OVER_C2_KM2 for i in range(3)] + [P_m_km2]
    segs.append(bridge_seg)
    p_brks.append(P_L_km2)

    seg_s_grids = []
    p_lo0 = 1e-20
    n_per = [16, 16, 14, 16, 20]
    for idx in range(5):
        p_lo = p_lo0 if idx == 0 else p_brks[idx]
        p_hi = p_brks[idx + 1]
        s_edges = np.linspace(np.log(p_hi), np.log(p_lo), n_per[idx] + 1)
        s_mid = 0.5 * (s_edges[:-1] + s_edges[1:])
        ds = s_edges[1:] - s_edges[:-1]
        P1, P2, P3 = np.exp(s_edges[:-1]), np.exp(s_mid), np.exp(s_edges[1:])
        e1, d1 = zip(*[segs[idx](p) for p in P1])
        e2, d2 = zip(*[segs[idx](p) for p in P2])
        e3, d3 = zip(*[segs[idx](p) for p in P3])
        seg_s_grids.append((ds, P1, np.array(e1), np.array(d1),
                            P2, np.array(e2), np.array(d2),
                            P3, np.array(e3), np.array(d3)))
    return {
        "cet_type": cet_type, "mu_L": mu_L, "n_L": n_L, "P_L": P_L, "eps_L": eps_L,
        "P_L_km2": P_L_km2, "eps_L_km2": eps_L_km2, "env_segs": segs, "env_pbrks": p_brks,
        "seg_s_grids": seg_s_grids,
    }


ENV_SOFT = _build_cet_envelope("soft")
ENV_STIFF = _build_cet_envelope("stiff")


def make_nseg_cet_eos(cet_type, seg_params, name="nsegH"):
    """Causal k-segment piecewise-constant-cs^2 core (k = 1, 2, 3, ...) above Chiral EFT (n_L = 1.1 n_0).
    seg_params: list of (P_start_MeV, de_MeV, cs2); seg_params[0][0] is replaced by P_L."""
    env = ENV_SOFT if cet_type == "soft" else ENV_STIFF
    segs = list(env["env_segs"])
    p_brks = list(env["env_pbrks"])
    P_L, eps_L, mu_L, n_L = env["P_L"], env["eps_L"], env["mu_L"], env["n_L"]
    core_info = []
    core_segs_km2 = []
    cur_e = eps_L
    k = len(seg_params)
    for j in range(k):
        P_start = P_L if j == 0 else seg_params[j][0]
        de_j, cs2_j = seg_params[j][1], seg_params[j][2]
        P_end = seg_params[j + 1][0] if j + 1 < k else np.inf
        inv_j = 1.0 / cs2_j
        e0_j = cur_e + de_j
        e0_k = e0_j * MEV_FM3_TO_KM2
        p0_k = P_start * MEV_FM3_TO_KM2
        p1_k = P_end * MEV_FM3_TO_KM2 if np.isfinite(P_end) else np.inf
        segs.append(lambda P, e0=e0_k, p0=p0_k, iv=inv_j: (e0 + iv * (P - p0), iv))
        p_brks.append(p1_k)
        core_info.append((P_start, P_end, e0_j, cs2_j, inv_j))
        core_segs_km2.append((p0_k, p1_k, e0_k, inv_j))
        if np.isfinite(P_end):
            cur_e = e0_j + inv_j * (P_end - P_start)

    def thermo(P_MeV):
        if P_MeV <= P_L:
            return mu_L, n_L
        mu = mu_L
        for P0, P1, e0, cs2, inv in core_info:
            pe = min(P_MeV, P1)
            mu = mu * (1.0 + (1.0 + inv) * (pe - P0) / (e0 + P0))**(cs2 / (1.0 + cs2))
            if P_MeV <= P1:
                eps_here = e0 + inv * (P_MeV - P0)
                return mu, (eps_here + P_MeV) / mu
        return mu, 0.0

    return PiecewiseEOS(segs, p_brks, eps_surf=0.0, name=name), thermo, core_segs_km2


def make_2seg_cet_eos(cet_type, de1_MeV, cs2_1, P_mid_MeV, de2_MeV, cs2_2, name="2segH"):
    """Backward-compatible wrapper matching previous submission's 2-segment constructor."""
    if P_mid_MeV >= 4500.0 and de2_MeV == 0.0 and abs(cs2_2 - cs2_1) < 1e-12:
        eos, thermo, _ = make_nseg_cet_eos(cet_type, [(0.0, de1_MeV, cs2_1)], name=name)
    else:
        eos, thermo, _ = make_nseg_cet_eos(cet_type, [(0.0, de1_MeV, cs2_1), (P_mid_MeV, de2_MeV, cs2_2)], name=name)
    return eos, thermo


def make_custom_nL_eos(nL_n0, cs2_core=1.0):
    """SLy nuclear crust+outer core up to n_L = nL_n0 * n_0, then causal cs2 = cs2_core."""
    rho1 = 10.0**14.7
    p1_g = (10.0**34.384) / (C_CGS**2)
    G1 = 3.005
    K1 = p1_g / (rho1**G1)
    rho0 = (SLY_CRUST_K[3] / K1)**(1.0 / (G1 - SLY_CRUST_G[3]))
    Ks, Gs = SLY_CRUST_K + [K1], SLY_CRUST_G + [G1]
    rho_brks = [0.0] + SLY_CRUST_RHO_HI + [rho0, np.inf]
    a_list = [0.0]
    for i in range(1, len(Ks)):
        rb = rho_brks[i]
        a_list.append(a_list[-1] + Ks[i - 1] * rb**(Gs[i - 1] - 1.0) / (Gs[i - 1] - 1.0)
                      - Ks[i] * rb**(Gs[i] - 1.0) / (Gs[i] - 1.0))
    rho_L = nL_n0 * 2.68e14
    segs, p_brks = [], [0.0]
    def mk(K, G, a):
        def seg(P):
            pg = max(P / G_OVER_C2_KM2, 1e-40)
            rho = (pg / K)**(1.0 / G)
            eg = (1.0 + a) * rho + pg / (G - 1.0)
            return eg * G_OVER_C2_KM2, (eg + pg) / (G * pg)
        return seg
    for i in range(len(Ks)):
        segs.append(mk(Ks[i], Gs[i], a_list[i]))
        if rho_L <= rho_brks[i + 1]:
            pg = Ks[i] * (rho_L**Gs[i])
            eg = (1.0 + a_list[i]) * rho_L + pg / (Gs[i] - 1.0)
            P_L_km2, eps_L_km2 = pg * G_OVER_C2_KM2, eg * G_OVER_C2_KM2
            h_L = float(np.log(1.0 + a_list[i] + (Gs[i] / (Gs[i] - 1.0)) * Ks[i] * (rho_L**(Gs[i] - 1.0))))
            p_brks.append(P_L_km2)
            break
        p_brks.append(Ks[i] * (rho_brks[i + 1]**Gs[i]) * G_OVER_C2_KM2)
    inv = 1.0 / cs2_core
    segs.append(lambda P: (eps_L_km2 + inv * (P - P_L_km2), inv))
    p_brks.append(np.inf)
    return PiecewiseEOS(segs, p_brks, eps_surf=0.0, name=f"SLy_nL={nL_n0}"), h_L


def solve_batch_rk4_u(env, core_segs, P_c_arr, n_seg_steps=26, full_odes=True):
    """Vectorized u/s-coordinate RK4 solver for fast continuous optimization search (~0.3-0.5 ms/star).
    All winning candidates are subsequently verified to 8 digits via DOP853 + brentq."""
    cet_env = env["seg_s_grids"]
    N = len(P_c_arr)
    eps_c = np.empty(N); deps_c = np.empty(N); seg_of_pc = np.empty(N, dtype=int)
    p_lo_of_pc = np.empty(N)
    for j, (p0, p1, e0, iv) in enumerate(core_segs):
        mask = (P_c_arr > p0) & (P_c_arr <= p1)
        seg_of_pc[mask] = j
        eps_c[mask] = e0 + iv * (P_c_arr[mask] - p0)
        deps_c[mask] = iv
        p_lo_of_pc[mask] = p0

    c_P = (2.0 * np.pi / 3.0) * (eps_c + P_c_arr) * (eps_c + 3.0 * P_c_arr)
    r0_max = np.sqrt(0.08 * np.maximum(P_c_arr - p_lo_of_pc, 1e-30) / np.maximum(c_P, 1e-30))
    r0 = np.minimum(0.03, r0_max)
    P0_arr = P_c_arr - c_P * r0**2
    s_c_arr = np.log(P_c_arr)
    u0_arr = np.sqrt(np.maximum(s_c_arr - np.log(P0_arr), 1e-24))

    r = r0.copy()
    m = (4.0 * np.pi / 3.0) * eps_c * r0**3
    ye = 2.0 - (4.0 * np.pi / 7.0) * (eps_c / 3.0 + 11.0 * P_c_arr + (eps_c + P_c_arr) * deps_c) * r0**2
    if full_odes:
        ym = 3.0 + (16.0 * np.pi / 7.0) * (eps_c - P_c_arr) * r0**2
        w = 1.0 + (8.0 * np.pi / 5.0) * (eps_c + P_c_arr) * r0**2
        dw = (16.0 * np.pi / 5.0) * (eps_c + P_c_arr) * r0

    def rhs_fn(st, P_, eps_, deps_, mult=1.0):
        r_, m_, ye_ = st[0], st[1], st[2]
        r_s = np.maximum(r_, 1e-6)
        f = np.maximum(1.0 - 2.0 * m_ / r_s, 1e-6)
        elam = 1.0 / f
        r2 = r_s * r_s
        nu_p = 2.0 * elam * np.maximum(m_ + 4.0 * np.pi * r2 * r_s * P_, 1e-30) / r2
        dr = np.clip((-2.0 * P_ / ((eps_ + P_) * nu_p)) * mult, -50.0, 50.0)
        dm = 4.0 * np.pi * r2 * eps_ * dr
        ye_c = np.clip(ye_, -5e3, 5e3)
        F_e = elam * (1.0 + 4.0 * np.pi * r2 * (P_ - eps_))
        r2Q_e = elam * (4.0 * np.pi * r2 * (5.0 * eps_ + 9.0 * P_ + (eps_ + P_) * deps_) - 6.0) - np.clip(r_s * nu_p, -1e3, 1e3)**2
        dye = np.clip(-(ye_c * ye_c + ye_c * F_e + r2Q_e) / r_s * dr, -1e5, 1e5)
        if not full_odes:
            return (dr, dm, dye)
        ym_c = np.clip(st[3], -5e3, 5e3)
        w_c = np.clip(st[4], -1e5, 1e5)
        dw_c = np.clip(st[5], -1e5, 1e5)
        A_m = -1.0 + elam * (2.0 * m_ / r_s + 4.0 * np.pi * r2 * (P_ - eps_))
        B_m = -elam * (6.0 - 6.0 * m_ / r_s + 4.0 * np.pi * r2 * (eps_ - P_))
        dym = np.clip(-(ym_c * ym_c + A_m * ym_c + B_m) / r_s * dr, -1e5, 1e5)
        dw_s = np.clip(dw_c * dr, -1e5, 1e5)
        ddw_s = np.clip((-4.0 * (1.0 - np.pi * r2 * (eps_ + P_) * elam) / r_s * dw_c + 16.0 * np.pi * (eps_ + P_) * elam * w_c) * dr, -1e5, 1e5)
        return (dr, dm, dye, dym, dw_s, ddw_s)

    def rk4_step(st, ds, P1, e1, d1, P2, e2, d2, P3, e3, d3, m1=1.0, m2=1.0, m3=1.0):
        k1 = rhs_fn(st, P1, e1, d1, m1)
        h2 = 0.5 * ds
        k2 = rhs_fn(tuple(st[q] + h2 * k1[q] for q in range(len(st))), P2, e2, d2, m2)
        k3 = rhs_fn(tuple(st[q] + h2 * k2[q] for q in range(len(st))), P2, e2, d2, m2)
        k4 = rhs_fn(tuple(st[q] + ds * k3[q] for q in range(len(st))), P3, e3, d3, m3)
        c = ds / 6.0
        return tuple(st[q] + c * (k1[q] + 2.0 * k2[q] + 2.0 * k3[q] + k4[q]) for q in range(len(st)))

    n_ramp = 5
    n_lin = n_seg_steps - n_ramp
    t_r = np.linspace(0.0, 1.0, n_ramp + 1)
    t_l = np.linspace(0.0, 1.0, n_lin + 1)[1:]
    state_all = (r, m, ye, ym, w, dw) if full_odes else (r, m, ye)

    for j in range(len(core_segs) - 1, -1, -1):
        p_lo, p_hi, e0, iv = core_segs[j]
        active = np.where(seg_of_pc >= j)[0]
        if len(active) == 0:
            continue
        st_a = tuple(arr[active] for arr in state_all)
        sc = s_c_arr[active]
        u_lo = np.where(seg_of_pc[active] == j, u0_arr[active], np.sqrt(np.maximum(sc - np.log(p_hi), 1e-24)))
        u_hi = np.sqrt(np.maximum(sc - np.log(p_lo), u_lo**2))
        u_mid = np.minimum(u_hi, np.maximum(u_lo * 8.0, u_lo + 0.05 * (u_hi - u_lo)))
        ratio = np.maximum(u_mid / u_lo, 1.0)
        u_edges = np.concatenate([u_lo[:, None] * (ratio[:, None] ** t_r[None, :]),
                                  u_mid[:, None] + (u_hi - u_mid)[:, None] * t_l[None, :]], axis=1)
        for k in range(n_seg_steps):
            u1, u3 = u_edges[:, k], u_edges[:, k + 1]
            u2 = 0.5 * (u1 + u3); du = u3 - u1
            P1, P2, P3 = np.exp(sc - u1 * u1), np.exp(sc - u2 * u2), np.exp(sc - u3 * u3)
            e1, e2, e3 = e0 + iv * (P1 - p_lo), e0 + iv * (P2 - p_lo), e0 + iv * (P3 - p_lo)
            st_a = rk4_step(st_a, du, P1, e1, iv, P2, e2, iv, P3, e3, iv, -2.0 * u1, -2.0 * u2, -2.0 * u3)
        eps_out = (core_segs[j - 1][2] + core_segs[j - 1][3] * (p_lo - core_segs[j - 1][0])) if j > 0 else cet_env[-1][2][0]
        de = e0 - eps_out
        if abs(de) > 0.0:
            st_a = (st_a[0], st_a[1], st_a[2] - 4.0 * np.pi * st_a[0]**3 * de / (st_a[1] + 4.0 * np.pi * st_a[0]**3 * p_lo)) + st_a[3:]
        for q in range(len(state_all)):
            state_all[q][active] = st_a[q]

    for seg_g in reversed(cet_env):
        ds_a, P1_a, e1_a, d1_a, P2_a, e2_a, d2_a, P3_a, e3_a, d3_a = seg_g
        for k in range(len(ds_a)):
            state_all = rk4_step(state_all, ds_a[k], P1_a[k], e1_a[k], d1_a[k],
                                 P2_a[k], e2_a[k], d2_a[k], P3_a[k], e3_a[k], d3_a[k])

    r, m, ye = state_all[0], state_all[1], state_all[2]
    eps_tail = cet_env[0][8][-1]
    ye = ye - 4.0 * np.pi * r**3 * eps_tail / np.maximum(m, 1e-30)
    C = m / np.maximum(r, 1e-30)
    bad = (np.abs(ye) > 2e3) | (C <= 1e-4) | (C >= 0.45) | (~np.isfinite(C)) | (~np.isfinite(ye))
    if full_odes:
        ym, w, dw = state_all[3], state_all[4], state_all[5]
        bad = bad | (np.abs(ym) > 2e3) | (~np.isfinite(ym))
    Cs = np.where(bad, 0.1, C)
    ys = np.where(bad, 0.0, ye)
    om2 = 1.0 - 2.0 * Cs
    num = (8.0 / 5.0) * Cs**5 * om2**2 * (2.0 - ys + 2.0 * Cs * (ys - 1.0))
    den = (2.0 * Cs * (6.0 - 3.0 * ys + 3.0 * Cs * (5.0 * ys - 8.0))
           + 4.0 * Cs**3 * (13.0 - 11.0 * ys + Cs * (3.0 * ys - 2.0) + 2.0 * Cs**2 * (1.0 + ys))
           + 3.0 * om2**2 * (2.0 - ys + 2.0 * Cs * (ys - 1.0)) * np.log(om2))
    k2 = np.where(bad | (np.abs(den) < 1e-30), np.nan, num / np.where(np.abs(den) < 1e-30, 1.0, den))
    Lam2 = np.where(bad, np.nan, (2.0 / 3.0) * k2 / (Cs**5))
    res = {
        "M_sun": np.where(bad, np.nan, m / R_SUN_KM), "R_km": np.where(bad, np.nan, r),
        "C": np.where(bad, np.nan, C), "k2": k2, "Lambda2": Lam2, "P_c": P_c_arr / MEV_FM3_TO_KM2,
    }
    if full_odes:
        Sig2 = np.full(N, np.nan); j2 = np.full(N, np.nan)
        for i in range(N):
            if not bad[i]:
                Sig2[i], j2[i] = sigma2_and_j2_from_C_ym(C[i], ym[i])
        J = (r**4 / 6.0) * dw
        Om = w + (r / 3.0) * dw
        I_km3 = np.where(bad | (np.abs(Om) < 1e-20), np.nan, J / np.where(np.abs(Om) < 1e-20, 1.0, Om))
        res["j2"] = j2
        res["Sigma2"] = Sig2
        res["I_bar"] = np.where(bad, np.nan, I_km3 / (np.maximum(m, 1e-30)**3))
        res["I_tilde"] = np.where(bad, np.nan, I_km3 / (np.maximum(m * r**2, 1e-30)))
    return res


# =============================================================================
# 3. GRAVITATIONAL-WAVE 5PN-7.5PN TIDAL PHASE & MATCHED-LAMBDA2 SNR
# =============================================================================
def et_d_psd(f):
    return 1e-50 * ((f / 10.0)**(-16.0) * 1e-4 + (f / 100.0)**(-2.0) + 0.25 + 0.25 * (f / 400.0)**2.0)


def aligo_psd(f):
    x = f / 245.4
    return 1e-48 * (x**(-4.14) - 5.0 * x**(-2.0) + 111.0 * (1.0 - x**2 + 0.5 * x**4) / (1.0 + 0.5 * x**2))


def gw_tidal_phase_HFB2020(f, M_tot_sun, Lam2, Sig2):
    """Equal-mass 5PN-7.5PN SPA tidal phase (Henry, Faye & Blanchet 2020, 2005.13367 Eq. 1.7)."""
    v_orb = (np.pi * M_tot_sun * T_SUN_S * f)**(1.0 / 3.0)
    mu2, sig2 = Lam2 / 32.0, Sig2 / 32.0
    return -(117.0 / 2.0) * v_orb**5 * (
        mu2
        + ((3115.0 / 1248.0) * mu2 + (370.0 / 117.0) * sig2) * v_orb**2
        - np.pi * mu2 * v_orb**3
        + ((29323235.0 / 3429216.0) * mu2 + (935380.0 / 66339.0) * sig2) * v_orb**4
        - np.pi * ((2137.0 / 546.0) * mu2 + (592.0 / 117.0) * sig2) * v_orb**5
    )


def compute_overlap_and_snr(M_comp_sun, Lam1, Sig1, Lam2, Sig2, f_min, f_max, psd_func, chi2_val=4.719):
    f = np.linspace(f_min, f_max, 20000)
    w = (f**(-7.0 / 3.0)) / psd_func(f)
    w_norm = np.trapezoid(w, f)
    dpsi = (gw_tidal_phase_HFB2020(f, 2.0 * M_comp_sun, Lam2, Sig2)
            - gw_tidal_phase_HFB2020(f, 2.0 * M_comp_sun, Lam1, Sig1))
    x = 2.0 * np.pi * f
    mx = np.trapezoid(w * x, f) / w_norm
    mp = np.trapezoid(w * dpsi, f) / w_norm
    tc0 = np.trapezoid(w * (x - mx) * (dpsi - mp), f) / np.trapezoid(w * (x - mx)**2, f)

    def neg_F(tc):
        ang = dpsi - x * tc
        dang = ang - np.trapezoid(w * ang, f) / w_norm
        if np.max(np.abs(dang)) < 1e-3:
            return 0.5 * np.trapezoid(w * dang**2, f) / w_norm
        return 1.0 - np.hypot(np.trapezoid(w * np.cos(dang), f) / w_norm,
                              np.trapezoid(w * np.sin(dang), f) / w_norm)

    if np.max(np.abs((dpsi - mp) - (x - mx) * tc0)) < 1e-2:
        res_ang = (dpsi - mp) - (x - mx) * tc0
        omf = 0.5 * np.trapezoid(w * res_ang**2, f) / w_norm
    else:
        best_val, best_tc = neg_F(tc0), tc0
        for hw in (1e-4, 1e-3, 1e-2, 0.1):
            rb = minimize_scalar(neg_F, bounds=(best_tc - hw, best_tc + hw), method='bounded', options={'xatol': 1e-14})
            if rb.fun < best_val:
                best_val, best_tc = rb.fun, rb.x
        omf = best_val
    rho = np.sqrt(chi2_val / (2.0 * omf))
    return omf, rho, float(np.max(np.abs(dpsi)))


def psd_independent_snr_lower_bound(M_comp_sun, Lam, Sig1, Sig2, f_min, f_max, chi2_val=4.719):
    """PSD-independent lower bound on SNR for ANY S_n(f) > 0 via Chebyshev minimax linear fit."""
    f = np.linspace(f_min, f_max, 5000)
    dpsi = (gw_tidal_phase_HFB2020(f, 2.0 * M_comp_sun, Lam, Sig2)
            - gw_tidal_phase_HFB2020(f, 2.0 * M_comp_sun, Lam, Sig1))
    u = (f - f_min) / (f_max - f_min)
    b0 = dpsi[-1] - dpsi[0]
    res0 = dpsi - b0 * u
    a0 = 0.5 * (np.max(res0) + np.min(res0))
    opt = minimize(lambda p: float(np.max(np.abs(dpsi - p[0] - p[1] * u))), [a0, b0], method='Nelder-Mead',
                   options={'xatol': 1e-12, 'fatol': 1e-12, 'maxiter': 5000})
    theta_max = float(opt.fun)
    omf_upper = 0.5 * theta_max**2
    rho_lower = np.sqrt(chi2_val) / theta_max
    return theta_max, omf_upper, rho_lower


# =============================================================================
# 4. CONTINUOUS OPTIMIZATION & EXACT DOP853 SEQUENCE HELPERS
# =============================================================================
def find_M(eos, Mt, pc_lo=4.0, pc_hi=1500.0, include_static_mag=False):
    pcs = np.geomspace(pc_lo * MEV_FM3_TO_KM2, pc_hi * MEV_FM3_TO_KM2, 18)
    prev_m, prev_p = None, None
    for p in pcs:
        try:
            s = solve_star(eos, p, rtol=1e-7, atol=1e-9, r_max=40.0)
            m_now = s["M_sun"]
            if prev_m is not None and prev_m <= Mt <= m_now:
                lp = brentq(lambda x: solve_star(eos, np.exp(x), rtol=1e-9, atol=1e-11)["M_sun"] - Mt,
                            np.log(prev_p), np.log(p), xtol=1e-8)
                return solve_star(eos, np.exp(lp), rtol=1e-9, atol=1e-11, include_static_mag=include_static_mag)
            prev_m, prev_p = m_now, p
        except Exception:
            pass
    return None


def eval_rk4_sequence(cet_type, seg_params, n_grid=42, full_odes=True, pc_hi=2200.0):
    """Evaluate a multi-segment Class-H EOS sequence via vectorized RK4, returning strictly connected primary branch."""
    env = ENV_SOFT if cet_type == "soft" else ENV_STIFF
    _, thermo, core_segs = make_nseg_cet_eos(cet_type, seg_params)
    p_brks = [p for p, _, _ in seg_params[1:]]
    pts = [np.geomspace(env["P_L"] * 1.15, pc_hi, n_grid)]
    for pb in p_brks:
        if env["P_L"] * 1.15 < pb < pc_hi * 0.96:
            pts.append(np.array([pb * 0.97, pb * 1.002, pb * 1.015, pb * 1.04, pb * 1.10]))
    pcs = np.unique(np.concatenate(pts)) * MEV_FM3_TO_KM2
    out = solve_batch_rk4_u(env, core_segs, pcs, n_seg_steps=20, full_odes=full_odes)
    M = out["M_sun"]
    ok = np.array([
        bool(np.isfinite(M[i]) and np.isfinite(out["Lambda2"][i]) and out["Lambda2"][i] > 0.0
             and pqcd_consistent(thermo(out["P_c"][i])[0] / 1000.0, thermo(out["P_c"][i])[1], out["P_c"][i]))
        for i in range(len(M))
    ])
    out["pqcd_ok"] = ok
    branches, cur = [], []
    for i in range(len(M)):
        if not np.isfinite(M[i]):
            if len(cur) >= 3:
                branches.append(cur)
            cur = []
            continue
        up = (M[1] > M[0]) if i == 0 else (M[i] > M[i - 1])
        if up:
            cur.append(i)
        else:
            if len(cur) >= 3:
                branches.append(cur)
            cur = []
    if len(cur) >= 3:
        branches.append(cur)
    if not branches:
        return None
    Mmax_p = max((float(M[i]) for br in branches for i in br if ok[i]), default=0.0)
    # Primary connected branch: strictly monotonic from low P up to first turning point
    end0 = len(M) - 1
    for i in range(1, len(M)):
        if not np.isfinite(M[i]) or M[i] < M[i - 1] - 1e-6:
            end0 = i - 1
            break
    M_end0 = float(M[end0]) if np.isfinite(M[end0]) else 0.0
    l14 = None
    if M_end0 >= 1.4:
        for k in range(end0):
            if M[k] <= 1.4 <= M[k + 1]:
                f = (1.4 - M[k]) / (M[k + 1] - M[k])
                l14 = float(np.exp(np.log(out["Lambda2"][k]) + f * (np.log(out["Lambda2"][k + 1]) - np.log(out["Lambda2"][k]))))
                break
    return {"out": out, "branches": branches, "Mmax_p": Mmax_p, "M_end0": M_end0, "Lam14": l14}


def interp_rk4(res, xk, xv, yk, log_x=True, y_sgn=1.0, M_min=0.4, take_min=False):
    out = res["out"]
    x_a = np.abs(out[xk])
    y_a = y_sgn * out[yk]
    M_a = out["M_sun"]
    ok_a = out["pqcd_ok"]
    vals = []
    for br in res["branches"]:
        for k in range(len(br) - 1):
            i0, i1 = br[k], br[k + 1]
            if not (ok_a[i0] and ok_a[i1]):
                continue
            if max(M_a[i0], M_a[i1]) < M_min:
                continue
            x0, x1 = x_a[i0], x_a[i1]
            if (x0 <= xv <= x1) or (x1 <= xv <= x0):
                if abs(x1 - x0) < 1e-15:
                    continue
                if log_x:
                    if x0 <= 0 or x1 <= 0:
                        continue
                    f = (np.log(xv) - np.log(x0)) / (np.log(x1) - np.log(x0))
                else:
                    f = (xv - x0) / (x1 - x0)
                if M_a[i0] + f * (M_a[i1] - M_a[i0]) >= M_min:
                    vals.append(float(y_a[i0] + f * (y_a[i1] - y_a[i0])))
    if not vals:
        return None
    return min(vals) if take_min else max(vals)


def verify_model_dop853(cet_type, seg_params, name="optH", pc_hi=2200.0):
    """Full high-precision DOP853 sequence evaluation + strict connected-primary-branch Lam14 check."""
    env = ENV_SOFT if cet_type == "soft" else ENV_STIFF
    eos, thermo, _ = make_nseg_cet_eos(cet_type, seg_params, name=name)
    p_brks = [p for p, _, _ in seg_params[1:]]
    n_pts = 48 if pc_hi > 2500.0 else 56
    pts = [np.geomspace(env["P_L"] * 1.15, pc_hi, n_pts)]
    for pb in p_brks:
        if env["P_L"] * 1.15 < pb < pc_hi * 0.96:
            pts.append(np.array([pb * 0.97, pb * 0.996, pb * 0.999, pb * 0.9999, pb * 1.004, pb * 1.02, pb * 1.05, pb * 1.12]))
    if pc_hi > 2500.0 and p_brks:
        pts.append(np.geomspace(max(p_brks) * 1.08, pc_hi, 32))
    pcs = np.unique(np.concatenate(pts)) * MEV_FM3_TO_KM2
    raw = []
    for pc in pcs:
        try:
            mu_c, n_c = thermo(pc / MEV_FM3_TO_KM2)
            if pc_hi > 2500.0 and mu_c >= 2600.0:
                break
            s = solve_star(eos, pc, rtol=1e-8, atol=1e-10, r_max=45.0)
            s["pqcd_ok"] = pqcd_consistent(mu_c / 1000.0, n_c, s["P_c_MeV_fm3"])
            raw.append(s)
        except Exception:
            pass
    if len(raw) < 5:
        return None
    branches, cur = [], []
    for i in range(len(raw)):
        up = (raw[1]["M_sun"] > raw[0]["M_sun"]) if i == 0 else (raw[i]["M_sun"] > raw[i - 1]["M_sun"])
        if up:
            cur.append(raw[i])
        else:
            if len(cur) >= 3:
                branches.append(cur)
            cur = []
    if len(cur) >= 3:
        branches.append(cur)
    if not branches:
        return None
    Mmax_p = max((s["M_sun"] for br in branches for s in br if s["pqcd_ok"]), default=0.0)
    # Polish Mmax_p around peak if close to 2.0
    if 1.96 <= Mmax_p <= 2.03:
        best_s = max((s for br in branches for s in br if s["pqcd_ok"]), key=lambda s: s["M_sun"])
        p_pk = best_s["P_c_MeV_fm3"]
        for mult in (0.92, 0.96, 0.99, 1.01, 1.04, 1.08):
            try:
                st = solve_star(eos, p_pk * mult * MEV_FM3_TO_KM2, rtol=1e-8, atol=1e-10)
                mu_c, n_c = thermo(st["P_c_MeV_fm3"])
                if pqcd_consistent(mu_c / 1000.0, n_c, st["P_c_MeV_fm3"]):
                    Mmax_p = max(Mmax_p, st["M_sun"])
            except Exception:
                pass
    if Mmax_p < 2.0:
        return None

    # Strictly connected primary-branch Lam14 via exact brentq + monotonicity check near breaks
    l14_primary = None
    br0 = branches[0]
    for i in range(len(br0) - 1):
        if br0[i]["M_sun"] <= 1.4 <= br0[i + 1]["M_sun"]:
            try:
                lp = brentq(lambda x: solve_star(eos, np.exp(x), rtol=1e-8, atol=1e-10)["M_sun"] - 1.4,
                            np.log(br0[i]["P_c_MeV_fm3"] * MEV_FM3_TO_KM2),
                            np.log(br0[i + 1]["P_c_MeV_fm3"] * MEV_FM3_TO_KM2), xtol=1e-7)
                s14 = solve_star(eos, np.exp(lp), rtol=1e-8, atol=1e-10)
                p14_mev = s14["P_c_MeV_fm3"]
                # Verify strict monotonicity dM/dPc > 0 across every break below p14_mev!
                mono_ok = True
                for pb in p_brks:
                    if pb < p14_mev:
                        m_prev = -1.0
                        for mult in (0.98, 1.00, 1.005, 1.015, 1.03, 1.06, 1.12):
                            pp = pb * mult
                            if pp >= p14_mev:
                                break
                            st = solve_star(eos, pp * MEV_FM3_TO_KM2, rtol=1e-8, atol=1e-10)
                            if st["M_sun"] < m_prev - 1e-6:
                                mono_ok = False
                                break
                            m_prev = st["M_sun"]
                    if not mono_ok:
                        break
                if mono_ok:
                    l14_primary = float(s14["Lambda2"])
            except Exception:
                pass
            break
    return {
        "name": name, "cet": cet_type, "params": seg_params, "eos": eos, "thermo": thermo,
        "Mmax_p": Mmax_p, "Lam14_primary": l14_primary, "branches": branches,
    }


def _ensure_eos(mod):
    """Lazily reconstruct non-picklable EOS/thermo closures in the main process."""
    if "eos" not in mod:
        if "cet" in mod:
            eos, thermo, _ = make_nseg_cet_eos(mod["cet"], mod["params"], mod.get("name", "H"))
            mod["eos"] = eos
            mod["thermo"] = thermo
        elif "spec" in mod:
            kind, p1, p2, crust_rho = mod["spec"]
            if kind == "intbag":
                core = make_interacting_bag_eos(p1, p2)
            elif kind == "linear":
                core = make_linear_selfbound_eos(p1, p2)
            elif kind == "msqm":
                core = make_exact_massive_sqm(p1, p2)
            else:
                raise ValueError(kind)
            mod["eos"] = make_crusted_strange_star_eos(core, crust_rho) if crust_rho > 0 else core
        elif "read_spec" in mod:
            nm, lp1, g1, g2, g3 = mod["read_spec"]
            mod["eos"] = make_read2009_eos(lp1, g1, g2, g3, nm)
    return mod["eos"], mod.get("thermo", None)


_STAR_CACHE = {}


def exact_obs_on_model(mod, xk, xv, yk, log_x=True, y_sgn=1.0, pqcd_only=True, M_min=0.4, take_min=False):
    """Exact brentq root-finding on a verified DOP853 model (cached across observables at the same xk=xv)."""
    ckey = (id(mod), xk, round(float(xv), 10), pqcd_only, M_min)
    stars = _STAR_CACHE.get(ckey)
    if stars is None:
        eos, thermo = _ensure_eos(mod)
        stars = []
        for br in mod["branches"]:
            for i in range(len(br) - 1):
                s0, s1 = br[i], br[i + 1]
                if pqcd_only and not (s0.get("pqcd_ok", True) and s1.get("pqcd_ok", True)):
                    continue
                if max(s0["M_sun"], s1["M_sun"]) < M_min:
                    continue
                x0, x1 = abs(s0[xk]), abs(s1[xk])
                if (x0 <= xv <= x1) or (x1 <= xv <= x0):
                    if abs(x1 - x0) < 1e-15:
                        continue
                    try:
                        p0 = s0["P_c_MeV_fm3"] * MEV_FM3_TO_KM2
                        p1 = s1["P_c_MeV_fm3"] * MEV_FM3_TO_KM2
                        f_r = (lambda lx: np.log(abs(solve_star(eos, np.exp(lx), rtol=1e-8, atol=1e-10)[xk])) - np.log(xv)) if log_x \
                            else (lambda lx: abs(solve_star(eos, np.exp(lx), rtol=1e-8, atol=1e-10)[xk]) - xv)
                        lp = brentq(f_r, np.log(p0), np.log(p1), xtol=1e-7)
                        st = solve_star(eos, np.exp(lp), rtol=1e-8, atol=1e-10)
                        ok = True
                        if pqcd_only and thermo is not None:
                            mu_c, n_c = thermo(st["P_c_MeV_fm3"])
                            ok = pqcd_consistent(mu_c / 1000.0, n_c, st["P_c_MeV_fm3"])
                        if ok and st["M_sun"] >= M_min:
                            stars.append(st)
                    except Exception:
                        pass
        _STAR_CACHE[ckey] = stars
    if not stars:
        return None
    vals = [float(y_sgn * st[yk]) for st in stars]
    return min(vals) if take_min else max(vals)


def spline_obs_on_model(mod, xk, xv, yk, log_x=True, y_sgn=1.0, pqcd_only=True, M_min=0.4, take_min=False):
    """High-order cubic spline interpolation on DOP853 branch nodes (accurate to ~1e-5 for screening & fits)."""
    vals = []
    for br in mod["branches"]:
        pts = [s for s in br if (not pqcd_only or s.get("pqcd_ok", True))]
        if len(pts) < 2:
            continue
        xs = np.array([np.log(abs(s[xk])) if log_x else abs(s[xk]) for s in pts])
        ys = np.array([y_sgn * s[yk] for s in pts])
        ms = np.array([s["M_sun"] for s in pts])
        xt = np.log(xv) if log_x else xv
        for i in range(len(xs) - 1):
            if (xs[i] <= xt <= xs[i + 1]) or (xs[i + 1] <= xt <= xs[i]):
                if max(ms[i], ms[i + 1]) < M_min:
                    continue
                if len(xs) >= 4:
                    i0 = max(0, i - 1); i1 = min(len(xs), i + 3)
                    lx, ly, lm = xs[i0:i1], ys[i0:i1], ms[i0:i1]
                    order = np.argsort(lx)
                    lx, ly, lm = lx[order], ly[order], lm[order]
                    if np.all(np.diff(lx) > 1e-12):
                        if float(CubicSpline(lx, lm)(xt)) >= M_min:
                            vals.append(float(CubicSpline(lx, ly)(xt)))
                        continue
                if abs(xs[i + 1] - xs[i]) > 1e-15:
                    f = (xt - xs[i]) / (xs[i + 1] - xs[i])
                    if ms[i] + f * (ms[i + 1] - ms[i]) >= M_min:
                        vals.append(float(ys[i] + f * (ys[i + 1] - ys[i])))
    if not vals:
        return None
    return min(vals) if take_min else max(vals)


def exact_ext_pool(pool_list, xk, xv, yk, log_x=True, y_sgn=1.0, pqcd_only=True, M_min=0.4, take_min=False):
    """Screen pool via high-order cubic spline, then verify top candidates with DOP853 + brentq."""
    scored = []
    for mod in pool_list:
        v_approx = spline_obs_on_model(mod, xk, xv, yk, log_x=log_x, y_sgn=y_sgn,
                                       pqcd_only=pqcd_only, M_min=M_min, take_min=take_min)
        if v_approx is not None:
            scored.append((v_approx, mod))
    if not scored:
        return np.nan, None
    scored.sort(key=lambda t: t[0], reverse=(not take_min))
    top_approx = scored[0][0]
    tol_band = 5e-4 * max(abs(top_approx), 1e-4)
    best_val = 1e9 if take_min else -1e9
    best_mod = None
    for idx_c, (v_app, mod) in enumerate(scored[:4]):
        if idx_c > 0 and abs(v_app - top_approx) > tol_band:
            break
        v_ex = exact_obs_on_model(mod, xk, xv, yk, log_x=log_x, y_sgn=y_sgn,
                                  pqcd_only=pqcd_only, M_min=M_min, take_min=take_min)
        if v_ex is not None:
            if (take_min and v_ex < best_val) or ((not take_min) and v_ex > best_val):
                best_val, best_mod = v_ex, mod
    return (best_val if best_mod is not None else np.nan), best_mod


# =============================================================================
# 5. PARALLEL CONTINUOUS OPTIMIZATION WORKERS (1-, 2-, AND 3-SEGMENT CORES)
# =============================================================================
def _opt_continuous_worker(task):
    """Multi-start continuous Nelder-Mead optimization over 1-, 2-, or 3-segment non-monotonic cores."""
    kind, tier, xk, xv, yk, log_x, y_sgn = task
    P_L = 2.163
    full_odes = (xk in ("I_bar", "Sigma2") or yk in ("j2", "I_tilde"))

    if kind == "T0_3seg":
        # 8-parameter general non-monotonic 3-segment continuous optimization for Tier-0 cross-check
        def decode(u):
            de1, c1, lP1, de2, c2, ldP, de3, c3 = u
            P1 = float(np.exp(lP1)); P2 = float(P1 * np.exp(ldP))
            if not (0.0 <= de1 <= 300.0 and 0.08 <= c1 <= 1.0 and P_L * 1.15 <= P1 <= 180.0
                    and 0.0 <= de2 <= 600.0 and 0.06 <= c2 <= 1.0 and 0.1 <= ldP <= 3.0
                    and P2 <= 450.0 and 0.0 <= de3 <= 600.0 and 0.08 <= c3 <= 1.0):
                return None
            return [(0.0, float(de1), float(c1)), (P1, float(de2), float(c2)), (P2, float(de3), float(c3))]

        def obj(u):
            p = decode(u)
            if p is None: return 1e5
            res = eval_rk4_sequence("soft", p, n_grid=30, full_odes=full_odes)
            if res is None: return 1e4
            pen = 20.0 * max(0.0, 2.005 - res["Mmax_p"])
            val = interp_rk4(res, xk, xv, yk, log_x=log_x, y_sgn=y_sgn)
            if val is None or not np.isfinite(val): return 1e4 + pen
            return -val + pen

        starts = [
            [0.0, 1.0, np.log(15.0), 0.0, 0.70, np.log(2.0), 0.0, 1.0],
            [0.0, 0.85, np.log(12.0), 20.0, 1.0, np.log(2.5), 0.0, 0.75],
        ]
        best_p, best_f = None, 1e9
        for s0 in starts:
            opt = minimize(obj, s0, method="Nelder-Mead", options={"maxiter": 60, "maxfev": 160, "xatol": 1.5e-2, "fatol": 2e-5})
            p = decode(opt.x)
            if p is not None and opt.fun < best_f:
                best_f, best_p = opt.fun, p
        return ("T0_3seg", xk, xv, yk, "soft", best_p)

    elif kind == "T1a_3seg_sss":
        # Continuous 5-parameter stiff-soft-stiff 3-segment optimization for strictly-connected Tier-1a
        def decode(u):
            de1, P1, de2, c2, P2 = u
            if not (0.0 <= de1 <= 72.0 and 4.0 <= P1 <= 26.0 and 0.0 <= de2 <= 160.0
                    and 0.02 <= c2 <= 1.0 and P1 + 3.0 <= P2 <= 350.0):
                return None
            return [(0.0, float(de1), 1.0), (float(P1), float(de2), float(c2)), (float(P2), 0.0, 1.0)]

        def obj(u):
            p = decode(u)
            if p is None: return 1e5
            res = eval_rk4_sequence("soft", p, n_grid=36, full_odes=full_odes)
            if res is None: return 1e4
            pen = 0.0
            if res["Mmax_p"] < 2.008: pen += 30.0 * (2.008 - res["Mmax_p"]) + 0.5
            if res["M_end0"] < 1.404: pen += 30.0 * (1.404 - res["M_end0"]) + 1.0
            if res["Lam14"] is None: return 1e4 + pen
            if res["Lam14"] > 719.0: pen += 0.015 * (res["Lam14"] - 719.0) + 0.2
            val = interp_rk4(res, xk, xv, yk, log_x=log_x, y_sgn=y_sgn)
            if val is None or not np.isfinite(val): return 1e4 + pen
            return -val + pen

        starts = [
            [0.0, 16.3, 80.0, 0.16, 60.0],
            [5.5, 20.9, 85.0, 0.086, 39.0],
        ]
        cands = []
        for s0 in starts:
            opt = minimize(obj, s0, method="Nelder-Mead", options={"maxiter": 60, "maxfev": 150, "xatol": 8e-3, "fatol": 1e-5})
            p = decode(opt.x)
            if p is not None and opt.fun < 100.0:
                cands.append((opt.fun, p))
        cands.sort(key=lambda t: t[0])
        return ("T1a_3seg_sss", xk, xv, yk, "soft", cands[0][1] if cands else None)

    elif kind == "T0_4seg":
        # 10-parameter general 4-segment non-monotonic cross-check for Tier-0
        def decode(u):
            de1, c1, lP1, de2, c2, ldP2, de3, c3, ldP3, c4 = u
            P1 = float(np.exp(lP1)); P2 = float(P1 * np.exp(ldP2)); P3 = float(P2 * np.exp(ldP3))
            if not (0.0 <= de1 <= 200.0 and 0.08 <= c1 <= 1.0 and P_L * 1.15 <= P1 <= 120.0
                    and 0.0 <= de2 <= 400.0 and 0.06 <= c2 <= 1.0 and 0.1 <= ldP2 <= 2.5
                    and 0.0 <= de3 <= 400.0 and 0.06 <= c3 <= 1.0 and 0.1 <= ldP3 <= 2.5
                    and P3 <= 600.0 and 0.10 <= c4 <= 1.0):
                return None
            return [(0.0, float(de1), float(c1)), (P1, float(de2), float(c2)),
                    (P2, float(de3), float(c3)), (P3, 0.0, float(c4))]

        def obj(u):
            p = decode(u)
            if p is None: return 1e5
            res = eval_rk4_sequence("soft", p, n_grid=28, full_odes=full_odes)
            if res is None: return 1e4
            pen = 20.0 * max(0.0, 2.005 - res["Mmax_p"])
            val = interp_rk4(res, xk, xv, yk, log_x=log_x, y_sgn=y_sgn)
            if val is None or not np.isfinite(val): return 1e4 + pen
            return -val + pen

        starts = [
            [0.0, 1.0, np.log(12.0), 0.0, 0.55, np.log(2.0), 0.0, 0.90, np.log(2.0), 0.70],
            [0.0, 0.85, np.log(10.0), 15.0, 1.0, np.log(2.2), 10.0, 0.60, np.log(2.0), 1.0],
        ]
        best_p, best_f = None, 1e9
        for s0 in starts:
            opt = minimize(obj, s0, method="Nelder-Mead", options={"maxiter": 60, "maxfev": 160, "xatol": 1.5e-2, "fatol": 2e-5})
            p = decode(opt.x)
            if p is not None and opt.fun < best_f:
                best_f, best_p = opt.fun, p
        return ("T0_4seg", xk, xv, yk, "soft", best_p)

    elif kind == "T1a_4seg":
        # 10-parameter general 4-segment non-monotonic cross-check for strictly-connected Tier-1a
        def decode(u):
            de1, c1, lP1, de2, c2, ldP2, de3, c3, ldP3, c4 = u
            P1 = float(np.exp(lP1)); P2 = float(P1 * np.exp(ldP2)); P3 = float(P2 * np.exp(ldP3))
            if not (0.0 <= de1 <= 120.0 and 0.08 <= c1 <= 1.0 and P_L * 1.15 <= P1 <= 80.0
                    and 0.0 <= de2 <= 250.0 and 0.04 <= c2 <= 1.0 and 0.1 <= ldP2 <= 2.5
                    and 0.0 <= de3 <= 250.0 and 0.04 <= c3 <= 1.0 and 0.1 <= ldP3 <= 2.5
                    and P3 <= 600.0 and 0.15 <= c4 <= 1.0):
                return None
            return [(0.0, float(de1), float(c1)), (P1, float(de2), float(c2)),
                    (P2, float(de3), float(c3)), (P3, 0.0, float(c4))]

        def obj(u):
            p = decode(u)
            if p is None: return 1e5
            res = eval_rk4_sequence("soft", p, n_grid=28, full_odes=full_odes)
            if res is None: return 1e4
            pen = 0.0
            if res["Mmax_p"] < 2.008: pen += 30.0 * (2.008 - res["Mmax_p"]) + 0.5
            if res["M_end0"] < 1.404: pen += 30.0 * (1.404 - res["M_end0"]) + 1.0
            if res["Lam14"] is None: return 1e4 + pen
            if res["Lam14"] > 719.0: pen += 0.015 * (res["Lam14"] - 719.0) + 0.2
            val = interp_rk4(res, xk, xv, yk, log_x=log_x, y_sgn=y_sgn)
            if val is None or not np.isfinite(val): return 1e4 + pen
            return -val + pen

        starts = [
            [69.8, 1.0, np.log(20.0), 0.0, 0.90, np.log(2.0), 0.0, 1.0, np.log(2.0), 0.90],
            [5.0, 1.0, np.log(20.5), 85.0, 0.09, np.log(2.0), 0.0, 1.0, np.log(2.0), 0.85],
        ]
        cands = []
        for s0 in starts:
            opt = minimize(obj, s0, method="Nelder-Mead", options={"maxiter": 60, "maxfev": 160, "xatol": 1.5e-2, "fatol": 2e-5})
            p = decode(opt.x)
            if p is not None and opt.fun < 100.0:
                cands.append((opt.fun, p))
        cands.sort(key=lambda t: t[0])
        return ("T1a_4seg", xk, xv, yk, "soft", cands[0][1] if cands else None)

    elif kind == "T1a_2seg":
        # Continuous 5-parameter 2-segment optimization for strictly-connected Tier-1a
        def decode(u):
            de1, c1, lP1, de2, c2 = u
            P1 = float(np.exp(lP1))
            if not (0.0 <= de1 <= 150.0 and 0.10 <= c1 <= 1.0 and P_L * 1.15 <= P1 <= 250.0
                    and 0.0 <= de2 <= 400.0 and 0.05 <= c2 <= 1.0):
                return None
            return [(0.0, float(de1), float(c1)), (P1, float(de2), float(c2))]

        def obj(u):
            p = decode(u)
            if p is None: return 1e5
            res = eval_rk4_sequence("soft", p, n_grid=34, full_odes=full_odes)
            if res is None: return 1e4
            pen = 0.0
            if res["Mmax_p"] < 2.01: pen += 30.0 * (2.01 - res["Mmax_p"]) + 0.5
            if res["M_end0"] < 1.405: pen += 30.0 * (1.405 - res["M_end0"]) + 1.0
            if res["Lam14"] is None: return 1e4 + pen
            if res["Lam14"] > 718.0: pen += 0.015 * (res["Lam14"] - 718.0) + 0.2
            val = interp_rk4(res, xk, xv, yk, log_x=log_x, y_sgn=y_sgn)
            if val is None or not np.isfinite(val): return 1e4 + pen
            return -val + pen

        starts = [
            [69.86, 1.0, np.log(40.0), 0.0, 1.0],
            [0.0, 1.0, np.log(15.0), 90.0, 0.30],
        ]
        cands = []
        for s0 in starts:
            opt = minimize(obj, s0, method="Nelder-Mead", options={"maxiter": 60, "maxfev": 150, "xatol": 1e-2, "fatol": 1e-5})
            p = decode(opt.x)
            if p is not None and opt.fun < 100.0:
                cands.append((opt.fun, p))
        cands.sort(key=lambda t: t[0])
        return ("T1a_2seg", xk, xv, yk, "soft", cands[0][1] if cands else None)

    elif kind == "Rmin_twin":
        # Continuous 2-segment optimization for R_min^H(M) (including high-de2 twin-star branches up to pQCD limit)
        Mt = xv
        def decode(u):
            de1, c1, lP1, de2 = u
            P1 = float(np.exp(lP1))
            if not (0.0 <= de1 <= 465.0 and 0.15 <= c1 <= 1.0 and 4.0 <= P1 <= 200.0 and 0.0 <= de2 <= 2200.0):
                return None
            return [(0.0, float(de1), float(c1)), (P1, float(de2), 1.0)]

        def obj(u):
            p = decode(u)
            if p is None: return 1e5
            res = eval_rk4_sequence("soft", p, n_grid=48, full_odes=False, pc_hi=5200.0)
            if res is None: return 1e4
            pen = 50.0 * max(0.0, 2.005 - res["Mmax_p"])
            rv = interp_rk4(res, "M_sun", Mt, "R_km", log_x=False, M_min=0.05, take_min=True)
            if rv is None or not np.isfinite(rv): return 1e4 + pen
            return rv + pen

        de2_guess = 1750.0 if Mt <= 1.05 else (1600.0 if Mt <= 1.25 else (1160.0 if Mt <= 1.45 else 650.0))
        starts = [
            [461.0, 1.0, np.log(50.0), 0.0],
            [0.0, 1.0, np.log(34.4), de2_guess],
        ]
        cands = []
        for s0 in starts:
            opt = minimize(obj, s0, method="Nelder-Mead", options={"maxiter": 65, "maxfev": 160, "xatol": 1.5e-2, "fatol": 2e-4})
            p = decode(opt.x)
            if p is not None and opt.fun < 100.0:
                cands.append((opt.fun, p))
        cands.sort(key=lambda t: t[0])
        return ("Rmin_twin", "M_sun", Mt, "R_km", "soft", cands[0][1] if cands else None)
    raise ValueError(kind)


def _eval_dop853_worker(args):
    cet, params, name = args[:3]
    pc_hi = args[3] if len(args) > 3 else 2200.0
    res = verify_model_dop853(cet, params, name=name, pc_hi=pc_hi)
    if res is None:
        return None
    res.pop("eos", None)
    res.pop("thermo", None)
    return res


def _eval_nL_worker(nL):
    en, hL = make_custom_nL_eos(nL, 1.0)
    sn = [solve_star(en, p, rtol=1e-8, atol=1e-10) for p in np.geomspace(3.0, 350.0, 50) * MEV_FM3_TO_KM2]
    m_nL = {"eos": en, "branches": [sn]}
    return (
        nL, hL,
        exact_obs_on_model(m_nL, "C", 0.12, "k2", log_x=False, pqcd_only=False),
        exact_obs_on_model(m_nL, "C", 0.16, "k2", log_x=False, pqcd_only=False),
        exact_obs_on_model(m_nL, "C", 0.20, "k2", log_x=False, pqcd_only=False),
        exact_obs_on_model(m_nL, "Lambda2", 1000.0, "C", log_x=True, pqcd_only=False),
        exact_obs_on_model(m_nL, "Lambda2", 500.0, "C", log_x=True, pqcd_only=False),
        exact_obs_on_model(m_nL, "Lambda2", 300.0, "C", log_x=True, pqcd_only=False),
        exact_obs_on_model(m_nL, "I_bar", 15.0, "C", log_x=True, pqcd_only=False),
    )


def _eval_S_worker(args):
    kind, p1, p2, crust_rho = args
    if kind == "intbag":
        core = make_interacting_bag_eos(p1, p2)
    elif kind == "linear":
        core = make_linear_selfbound_eos(p1, p2)
    elif kind == "msqm":
        core = make_exact_massive_sqm(p1, p2)
    else:
        raise ValueError(kind)
    eos = make_crusted_strange_star_eos(core, crust_rho) if crust_rho > 0 else core
    seq, Mmax = [], 0.0
    for pc in np.geomspace(2.5, 2200.0, 56) * MEV_FM3_TO_KM2:
        try:
            s = solve_star(eos, pc, rtol=1e-8, atol=1e-10, r_max=40.0)
            if seq and s["M_sun"] < seq[-1]["M_sun"] and Mmax > 0.5:
                break
            seq.append(s)
            Mmax = max(Mmax, s["M_sun"])
        except Exception:
            pass
    if Mmax < 2.0 or len(seq) < 5:
        return None
    return {"name": eos.name, "kind": kind, "spec": args, "crust": crust_rho, "Mmax": Mmax, "branches": [seq]}


def _eval_read2009_worker(spec):
    nm, lp1, g1, g2, g3 = spec
    er = make_read2009_eos(lp1, g1, g2, g3, nm)
    seq, mm = [], 0.0
    for p in np.geomspace(5.0, 1200.0, 55) * MEV_FM3_TO_KM2:
        try:
            s = solve_star(er, p, rtol=1e-8, atol=1e-10, r_max=40.0)
            if seq and s["M_sun"] < seq[-1]["M_sun"] and mm > 0.5:
                break
            seq.append(s)
            mm = max(mm, s["M_sun"])
        except Exception:
            pass
    return {"name": nm, "read_spec": spec, "branches": [seq]}


def _rand_3seg_scan_worker(seed):
    """Randomized 3-segment non-monotonic sound-speed scan worker (RK4 screening)."""
    rng = np.random.default_rng(seed)
    cet = "soft" if rng.random() < 0.85 else "stiff"
    P_L = 2.163 if cet == "soft" else 3.542
    de1 = 0.0 if rng.random() < 0.45 else float(rng.uniform(0.0, 220.0))
    c1 = float(rng.uniform(0.15, 1.0))
    P1 = float(np.exp(rng.uniform(np.log(P_L * 1.3), np.log(90.0))))
    de2 = 0.0 if rng.random() < 0.40 else float(rng.uniform(0.0, 450.0))
    c2 = float(rng.uniform(0.08, 1.0))
    P2 = float(P1 * np.exp(rng.uniform(0.15, 2.2)))
    de3 = 0.0 if rng.random() < 0.50 else float(rng.uniform(0.0, 450.0))
    c3 = float(rng.uniform(0.20, 1.0))
    params = [(0.0, de1, c1), (P1, de2, c2), (P2, de3, c3)]
    res = eval_rk4_sequence(cet, params, n_grid=38, full_odes=False)
    if res is None or res["Mmax_p"] < 2.0:
        return None
    # Return key metrics for audit comparison against optimized ceilings
    c_lams = {lv: interp_rk4(res, "Lambda2", lv, "C", log_x=True) for lv in (100., 300., 500., 1000., 5000.)}
    k_cs = {cv: interp_rk4(res, "C", cv, "k2", log_x=False) for cv in (0.08, 0.12, 0.16, 0.20, 0.22)}
    return {"cet": cet, "params": params, "Mmax_p": res["Mmax_p"],
            "Lam14": res["Lam14"], "M_end0": res["M_end0"], "c_lams": c_lams, "k_cs": k_cs}


# =============================================================================
# MAIN VERIFICATION SUITE
# =============================================================================
def _effective_cpus():
    """Respect container cgroup v2/v1 CPU quota to prevent oversubscription."""
    n = os.cpu_count() or 1
    try:
        with open("/sys/fs/cgroup/cpu.max") as f:
            q, p = f.read().split()[:2]
            if q != "max":
                n = min(n, max(1, int(int(q) / int(p))))
    except Exception:
        try:
            with open("/sys/fs/cgroup/cpu/cpu.cfs_quota_us") as fq, open("/sys/fs/cgroup/cpu/cpu.cfs_period_us") as fp:
                q, p = int(fq.read()), int(fp.read())
                if q > 0 and p > 0:
                    n = min(n, max(1, int(q / p)))
        except Exception:
            pass
    return min(24, n)


if __name__ == "__main__":
    t0 = time.time()
    n_workers = _effective_cpus()
    print(f"PC-001019 Verification Suite (workers={n_workers})")
    print("=" * 84)

    # -------------------------------------------------------------------------
    # PART 0: SOLVER BENCHMARKS & RK4-VS-DOP853 CROSS-VALIDATION
    # -------------------------------------------------------------------------
    print("\n[PART 0] Full-GR Solver Validation Against Published Benchmarks")
    mit55 = make_mit_bag_eos(55.107)
    czz = make_czz_map_eos()
    sly = make_read2009_eos(34.384, 3.005, 2.988, 2.851, "SLy")
    ap4 = make_read2009_eos(34.269, 2.830, 3.445, 3.348, "APR4")
    h4  = make_read2009_eos(34.669, 2.909, 2.246, 2.144, "H4")

    s_czz14 = find_M(czz, 1.4)
    s_czz_c = find_M(czz, 1.4957)
    s_mit_c = find_M(mit55, 1.4957)
    s_sly14 = find_M(sly, 1.4, include_static_mag=True)
    s_sly1338 = find_M(sly, 1.338)
    s_low = solve_star(make_mit_bag_eos(57.5), 0.05 * MEV_FM3_TO_KM2)

    # Cross-check vectorized RK4 search engine against DOP853 on a 3-segment non-monotonic core
    eos_3chk, _, core_3chk = make_nseg_cet_eos("soft", [(0.0, 0.0, 1.0), (16.3, 80.0, 0.16), (60.0, 0.0, 1.0)])
    pcs_chk = np.array([10.0, 25.0, 80.0, 250.0]) * MEV_FM3_TO_KM2
    rk_chk = solve_batch_rk4_u(ENV_SOFT, core_3chk, pcs_chk, n_seg_steps=26, full_odes=True)
    max_rk4_err = max(abs(rk_chk["C"][i] - solve_star(eos_3chk, pcs_chk[i])["C"]) / solve_star(eos_3chk, pcs_chk[i])["C"] for i in range(4))

    # Cross-check exact thermodynamic consistency (delta_mu = 0) & causality of both CET envelopes!
    max_h_err = 0.0
    for ctype, env_obj in (("soft", ENV_SOFT), ("stiff", ENV_STIFF)):
        h_int = 0.0
        cs2_min, cs2_max = 1e9, 0.0
        for idx_e, seg_e in enumerate(env_obj["env_segs"]):
            p0_e = max(env_obj["env_pbrks"][idx_e], 1e-30)
            p1_e = env_obj["env_pbrks"][idx_e + 1]
            hi_e, _ = quad(lambda P: 1.0 / (seg_e(P)[0] + P), p0_e, p1_e, epsrel=1e-12, limit=200)
            h_int += hi_e
            for p_t in np.geomspace(p0_e, p1_e, 20):
                cs2_v = 1.0 / seg_e(p_t)[1]
                cs2_min, cs2_max = min(cs2_min, cs2_v), max(cs2_max, cs2_v)
        h_ref = float(np.log(env_obj["mu_L"] / 930.412))
        max_h_err = max(max_h_err, abs(h_int - h_ref))
        assert abs(h_int - h_ref) < 1e-10, f"CET {ctype} envelope enthalpy mismatch: {h_int} vs {h_ref}"
        assert 0.0 < cs2_min and cs2_max <= 1.0

    print(f"  Low-C incompressible limit: C={s_low['C']:.5f}, k2={s_low['k2']:.5f} (Newt 0.75), "
          f"-j2/C={-s_low['j2']/s_low['C']:.5f} (Newt 0.34286), Itilde={s_low['I_tilde']:.5f} (Newt 0.40)")
    print(f"  2601.21911 CZZ @ 1.4000 Msun: R={s_czz14['R_km']:.4f} km (ref 11.329), Lam2={s_czz14['Lambda2']:.2f} (ref 516.88)")
    print(f"  2601.21911 Coincidence @ 1.4957 Msun: CZZ Lam2={s_czz_c['Lambda2']:.2f}, I45={s_czz_c['I_45']:.4f} | "
          f"MIT(55.107) Lam2={s_mit_c['Lambda2']:.2f}, I45={s_mit_c['I_45']:.4f}")
    print(f"  0812.2163 SLy @ 1.4 Msun: R={s_sly14['R_km']:.4f} km (ref 11.711), @ 1.338 Msun: I45={s_sly1338['I_45']:.4f} (ref 1.287)")
    print(f"  Damour-Nagar vs Landry-Poisson irrotational j2 (SLy 1.4): {s_sly14['j2']:.7f} vs {s_sly14['j2_LP_irrot']:.7f}")
    print(f"  Vectorized u/s-RK4 search engine max rel err in C vs DOP853 (3-seg core): {max_rk4_err:.2e}")
    print(f"  Thermodynamically consistent SLy+CET envelopes (1.1 n0): max |h_int - ln(mu_L/mu_0)| = {max_h_err:.2e} (delta_mu = 0, causal)")

    assert abs(s_low["k2"] - 0.75) < 0.02 and abs(-s_low["j2"] / s_low["C"] - 12.0 / 35.0) < 0.01
    assert abs(s_low["I_tilde"] - 0.4) < 0.01
    assert abs(s_czz14["R_km"] - 11.329) < 0.01 and abs(s_czz14["Lambda2"] - 516.88) < 0.2
    assert abs(s_czz_c["Lambda2"] - s_mit_c["Lambda2"]) / s_czz_c["Lambda2"] < 2e-4
    assert abs(s_sly14["R_km"] - 11.71) < 0.02 and abs(s_sly1338["I_45"] - 1.287) < 0.005
    assert abs(s_sly14["j2"] - s_sly14["j2_LP_irrot"]) / abs(s_sly14["j2"]) < 2e-3
    assert max_rk4_err < 1e-3

    # -------------------------------------------------------------------------
    # PART 1: REFUTATION OF FUKUSHIMA, MINAMIGUCHI & UJI (2511.02236)
    # -------------------------------------------------------------------------
    print("\n[PART 1] Full-GR Audit of Fukushima, Minamiguchi & Uji (2511.02236)")

    def C_NS_YY2017(Lam):
        l = np.log(Lam)
        return 0.360 - 0.0355 * l + 0.000705 * l * l

    mit575 = make_mit_bag_eos(57.5)
    mit575_d = make_crusted_strange_star_eos(mit575, 4.3e11)
    mit45_d = make_crusted_strange_star_eos(make_mit_bag_eos(45.0), 4.3e11)
    sb_cs1 = make_linear_selfbound_eos(350.0, 1.0, "SB(cs2=1)")
    sb_cs1_d = make_crusted_strange_star_eos(sb_cs1, 4.3e11)
    hyb350, _ = make_2seg_cet_eos("soft", 350.0, 1.0, 5000.0, 0.0, 1.0, "Hyb(de=350)")

    print("  (1a & 1c) Irrotational & Static-Fluid j2 vs GW-only j2^NS = 48*Sigma2*C_NS(Lam)^5:")
    print(f"  {'Model':<16} {'M':>4} | {'R(km)':>6} {'Lam2':>6} | {'|j2_irr|':>8} {'|j2_irr^NS|':>11} | {'j2_stat':>8} {'j2_stat^NS':>10}")
    qs_j2_ns_irr_max = 0.0
    qs_j2_ns_sta_max = 0.0
    stored = {}
    for nm, eos, is_qs in [
        ("SLy (NS)", sly, False), ("APR4 (NS)", ap4, False), ("H4 (NS)", h4, False),
        ("Hyb(de=350)", hyb350, False),
        ("MIT(57.5) bare", mit575, True), ("MIT(57.5) drip", mit575_d, True),
        ("MIT(45) drip", mit45_d, True),
        ("SB(cs2=1) bare", sb_cs1, True), ("SB(cs2=1) drip", sb_cs1_d, True),
    ]:
        for Mt in (1.4, 1.8):
            st = s_sly14 if (nm == "SLy (NS)" and Mt == 1.4) else find_M(eos, Mt, pc_lo=15.0, pc_hi=900.0, include_static_mag=True)
            cns = C_NS_YY2017(st["Lambda2"])
            j_irr_ns = abs(48.0 * st["Sigma2"] * cns**5)
            j_sta_ns = 48.0 * st["Sigma2_static"] * cns**5
            stored[(nm, Mt)] = (st, j_irr_ns, j_sta_ns)
            if is_qs:
                qs_j2_ns_irr_max = max(qs_j2_ns_irr_max, j_irr_ns)
                qs_j2_ns_sta_max = max(qs_j2_ns_sta_max, j_sta_ns)
            print(f"  {nm:<16} {Mt:4.1f} | {st['R_km']:6.3f} {st['Lambda2']:6.1f} | {abs(st['j2']):8.5f} {j_irr_ns:11.5f} | {st['j2_static']:8.5f} {j_sta_ns:10.5f}")

    assert qs_j2_ns_irr_max < 0.032
    assert qs_j2_ns_sta_max < stored[("SLy (NS)", 1.4)][2]
    assert abs(stored[("MIT(57.5) drip", 1.4)][0]["j2"]) < 0.040
    assert abs(stored[("MIT(45) drip", 1.4)][0]["j2"]) < 0.037
    assert abs(stored[("Hyb(de=350)", 1.8)][0]["j2"]) > abs(stored[("MIT(57.5) drip", 1.8)][0]["j2"])
    print(f"  -> Max QS |j2_irr^NS| = {qs_j2_ns_irr_max:.5f} (< 0.040, below SLy 1.8 = {stored[('SLy (NS)', 1.8)][1]:.5f})")
    print(f"  -> (M, |j2|) collapse: MIT(57.5)+drip(1.4)={abs(stored[('MIT(57.5) drip',1.4)][0]['j2']):.5f} < 0.040; "
          f"Hyb(de=350)(1.8)={abs(stored[('Hyb(de=350)',1.8)][0]['j2']):.5f} > MIT(57.5)+drip(1.8)={abs(stored[('MIT(57.5) drip',1.8)][0]['j2']):.5f}")

    print("\n  (1b) Matched-Lambda2 vs Unmatched-Lambda2 Binary Inspiral SNR (1.4+1.4 Msun, HFB 2020 Eq. 1.7):")
    s_m575_14 = stored[("MIT(57.5) bare", 1.4)][0]
    f_con_u = np.sqrt(2.0 * 1.4 * R_SUN_KM / (2.0 * s_m575_14["R_km"])**3) * (C_CGS / 1e5) / np.pi
    omf_u, rho_u_et, dpsi_u = compute_overlap_and_snr(1.4, s_sly14["Lambda2"], s_sly14["Sigma2"],
                                                      s_m575_14["Lambda2"], s_m575_14["Sigma2"], 10.0, f_con_u, et_d_psd, 4.719)
    print(f"  UNMATCHED SLy vs MIT(57.5): dLam={s_m575_14['Lambda2']-s_sly14['Lambda2']:+.1f}, max|dPsi|={dpsi_u:.3f} rad, "
          f"1-F(ET-D)={omf_u:.3e}, SNR(k=4,68%)={rho_u_et:.1f}")
    assert rho_u_et < 30.0

    for ns_nm, ns_eos in [("SLy", sly), ("APR4", ap4), ("H4", h4)]:
        s_ns = stored[(f"{ns_nm} (NS)", 1.4)][0]
        B_m = brentq(lambda B: find_M(make_mit_bag_eos(B), 1.4)["Lambda2"] - s_ns["Lambda2"], 35.0, 90.0, xtol=1e-7)
        mit_m = make_mit_bag_eos(B_m)
        s_qs = find_M(mit_m, 1.4)
        f_con = np.sqrt(2.0 * 1.4 * R_SUN_KM / (2.0 * s_qs["R_km"])**3) * (C_CGS / 1e5) / np.pi
        dSig = abs(s_qs["Sigma2"] - s_ns["Sigma2"]) / abs(s_ns["Sigma2"]) * 100.0
        dj2 = (abs(s_qs["j2"]) / abs(s_ns["j2"]) - 1.0) * 100.0
        th_max, omf_ub, rho_lb = psd_independent_snr_lower_bound(1.4, s_ns["Lambda2"], s_ns["Sigma2"], s_qs["Sigma2"], 10.0, f_con, 4.719)
        omf_et, rho_et, dpsi_m = compute_overlap_and_snr(1.4, s_ns["Lambda2"], s_ns["Sigma2"], s_qs["Lambda2"], s_qs["Sigma2"], 10.0, f_con, et_d_psd, 4.719)
        _, rho_al, _ = compute_overlap_and_snr(1.4, s_ns["Lambda2"], s_ns["Sigma2"], s_qs["Lambda2"], s_qs["Sigma2"], 10.0, f_con, aligo_psd, 4.719)
        _, rho_w20, _ = compute_overlap_and_snr(1.4, s_ns["Lambda2"], s_ns["Sigma2"], s_qs["Lambda2"], s_qs["Sigma2"], 20.0, f_con, lambda f: np.ones_like(f), 4.719)
        print(f"  MATCHED {ns_nm:4s} vs MIT(B={B_m:5.2f}) [Lam={s_ns['Lambda2']:5.1f}, f_con={f_con:.0f}Hz]: "
              f"dSig={dSig:.2f}% (dj2={dj2:+.1f}%), max|dPsi|={dpsi_m:.5f} rad")
        print(f"    PSD-indep lower bound: theta_max={th_max:.5f} rad, 1-F<={omf_ub:.2e}, rho(k=4,68%)>={rho_lb:6.0f} | "
              f"ET-D={rho_et:6.0f}, aLIGO={rho_al:7.0f}, W20={rho_w20:6.0f}")
        assert rho_lb > 3500.0 and rho_et > 25000.0
        if ns_nm == "SLy":
            # Cross-check 7PN octupolar term +(500/351)*mu^(3)*v^9 from HFB 2020 Eq. (1.7)
            k3_n, L3_n, m3_n = solve_k3_octupolar(sly, s_ns["P_c_MeV_fm3"] * MEV_FM3_TO_KM2)
            k3_q, L3_q, m3_q = solve_k3_octupolar(mit_m, s_qs["P_c_MeV_fm3"] * MEV_FM3_TO_KM2)
            f_oct = np.linspace(10.0, f_con, 20000)
            v_oct = (np.pi * 2.8 * T_SUN_S * f_oct)**(1.0 / 3.0)
            w_oct = (f_oct**(-7.0 / 3.0)) / et_d_psd(f_oct)
            wn_oct = np.trapezoid(w_oct, f_oct)
            x_oct = 2.0 * np.pi * f_oct
            mx_oct = np.trapezoid(w_oct * x_oct, f_oct) / wn_oct
            dp_tot = (gw_tidal_phase_HFB2020(f_oct, 2.8, s_qs["Lambda2"], s_qs["Sigma2"])
                      - gw_tidal_phase_HFB2020(f_oct, 2.8, s_ns["Lambda2"], s_ns["Sigma2"])
                      - (117.0 / 2.0) * v_oct**9 * (500.0 / 351.0) * (m3_q - m3_n))
            mp_oct = np.trapezoid(w_oct * dp_tot, f_oct) / wn_oct
            tc_oct = np.trapezoid(w_oct * (x_oct - mx_oct) * (dp_tot - mp_oct), f_oct) / np.trapezoid(w_oct * (x_oct - mx_oct)**2, f_oct)
            res_oct = (dp_tot - mp_oct) - (x_oct - mx_oct) * tc_oct
            omf_oct = 0.5 * np.trapezoid(w_oct * res_oct**2, f_oct) / wn_oct
            rho_oct = float(np.sqrt(4.719 / (2.0 * omf_oct)))
            print(f"    7PN octupolar check (SLy vs MIT {B_m:.2f}): Lam3={L3_n:.2f} vs {L3_q:.2f} ({(L3_q/L3_n-1)*100:+.2f}%), "
                  f"max|dPsi(mag+oct)|={np.max(np.abs(dp_tot)):.5f} rad -> ET-D rho(k=4,68%)={rho_oct:.0f}")
            assert rho_oct > 7000.0

    # -------------------------------------------------------------------------
    # PART 2: ZDUNIK-FORTIN-HAENSEL (1611.01357 Eqs. 9-10) & EXACT TOV IDENTITY
    # -------------------------------------------------------------------------
    print("\n[PART 2] Zdunik-Fortin-Haensel (1611.01357 Eqs. 9-10) & Exact Envelope-Enthalpy Identity")
    # Test 1: Analytic constant-density Schwarzschild interior star (C = 0.20, R = 10 km, r_b = 0.7 R)
    R_sch, C_sch = 10.0, 0.20
    M_sch = C_sch * R_sch
    eps0_sch = 3.0 * C_sch / (4.0 * np.pi * R_sch**2)
    r_b_sch = 0.7 * R_sch
    m_sch = lambda r: M_sch * (r / R_sch)**3
    sR_sch = np.sqrt(1.0 - 2.0 * C_sch)
    P_sch = lambda r: eps0_sch * (np.sqrt(1.0 - 2.0 * C_sch * (r / R_sch)**2) - sR_sch) / (3.0 * sR_sch - np.sqrt(1.0 - 2.0 * C_sch * (r / R_sch)**2))
    h_b_sch = float(np.log((eps0_sch + P_sch(r_b_sch)) / eps0_sch))
    delta_sch, _ = quad(lambda r: (M_sch - m_sch(r)) / ((r - 2.0 * M_sch) * (r - 2.0 * m_sch(r)))
                        - 4.0 * np.pi * r**2 * P_sch(r) / (r - 2.0 * m_sch(r)),
                        r_b_sch, R_sch, epsabs=1e-14, epsrel=1e-13)
    C_b_sch = m_sch(r_b_sch) / r_b_sch
    dM_sch = M_sch - m_sch(r_b_sch)
    lhs_sch = 1.0 - 2.0 * C_sch
    zfh_sch_totM = np.exp(2.0 * h_b_sch) * (1.0 - 2.0 * M_sch / r_b_sch)       # ZFH Eqs. 9-10 (exact total M, delta_env=0)
    zfh_sch_core = np.exp(2.0 * h_b_sch) * (1.0 - 2.0 * C_b_sch)               # Massless limit (dM_env=0, delta_env=0)
    rhs_sch_exact = np.exp(2.0 * (h_b_sch + delta_sch)) * (1.0 - 2.0 * C_b_sch - 2.0 * dM_sch / r_b_sch)
    err_sch = abs(lhs_sch - rhs_sch_exact)
    print(f"  Analytic Schwarzschild (C=0.20, r_b=0.7R): h_b={h_b_sch:.6f}, delta_env={delta_sch:.6f}, dM/M={dM_sch/M_sch:.4f}")
    print(f"    |1-2C - ZFH(C_b only)|={abs(lhs_sch-zfh_sch_core):.4e}, |1-2C - ZFH(Eq.9-10 exact M)|={abs(lhs_sch-zfh_sch_totM):.4e}, |1-2C - Exact(+dM,+delta)|={err_sch:.2e}")
    assert err_sch < 1e-12

    # Test 2: Full-GR SLy4 (1.4 M_sun) nuclear envelope from n_L = 1.1 n_0 to surface R
    sly_pc14 = brentq(lambda lpc: solve_star(sly, np.exp(lpc), rtol=1e-10, atol=1e-12)["M_sun"] - 1.4,
                      np.log(40.0 * MEV_FM3_TO_KM2), np.log(250.0 * MEV_FM3_TO_KM2), xtol=1e-12)
    P_c_sly14 = float(np.exp(sly_pc14))
    M_sly14_km = s_sly14["M_km"]
    rho_L_sly = 1.1 * 2.68e14
    K1_sly = ((10.0**34.384) / (C_CGS**2)) / ((10.0**14.7)**3.005)
    P_b_sly = K1_sly * (rho_L_sly**3.005) * G_OVER_C2_KM2
    n_seg_s = len(sly.segments)
    seg0 = next(i for i in range(n_seg_s) if P_c_sly14 <= sly.p_breaks[i + 1] or i == n_seg_s - 1)
    ec_s, _ = sly.eval_segment(seg0, P_c_sly14)
    r0_s = 1e-4
    st_s = np.array([(4.0 * np.pi / 3.0) * ec_s * r0_s**3,
                     P_c_sly14 - (2.0 * np.pi / 3.0) * (ec_s + P_c_sly14) * (ec_s + 3.0 * P_c_sly14) * r0_s**2,
                     0.0, 0.0])
    r_s = r0_s
    r_b_sly, m_b_sly = None, None
    stops = []
    for idx in range(seg0, -1, -1):
        p_hi = P_c_sly14 if idx == seg0 else sly.p_breaks[idx + 1]
        p_lo = max(1e-16 * P_c_sly14, 1e-32) if idx == 0 else sly.p_breaks[idx]
        if p_lo < P_b_sly < p_hi:
            stops.append((idx, P_b_sly, False))
            stops.append((idx, p_lo, True))
        else:
            stops.append((idx, p_lo, p_hi <= P_b_sly + 1e-30))
    for idx, p_stop, in_env in stops:
        p_scale_e = max(st_s[1], p_stop, 1e-24)
        atol_e = np.array([1e-13, min(1e-13, p_scale_e * 1e-13), 1e-13, 1e-13])
        def rhs_env(r, y, _idx=idx, _in=in_env, _ps=p_stop):
            m, P, h_acc, d_acc = y
            Pe = max(P, max(_ps * 0.5, 0.0))
            eps, _ = sly.eval_segment(_idx, Pe)
            elam = 1.0 / (1.0 - 2.0 * m / r)
            dm = 4.0 * np.pi * r * r * eps
            dP = -(eps + Pe) * elam * (m + 4.0 * np.pi * r**3 * Pe) / (r * r)
            if _in:
                dh = -dP / (eps + Pe)
                dd = (M_sly14_km - m) / ((r - 2.0 * M_sly14_km) * (r - 2.0 * m)) - 4.0 * np.pi * r * r * Pe / (r - 2.0 * m)
            else:
                dh, dd = 0.0, 0.0
            return [dm, dP, dh, dd]
        ev = lambda r, y, _ps=p_stop: y[1] - _ps
        ev.terminal = True; ev.direction = -1
        sol_e = solve_ivp(rhs_env, (r_s, 30.0), st_s, method='DOP853', events=ev, rtol=1e-11, atol=atol_e, max_step=0.1)
        r_s = float(sol_e.t_events[0][0])
        st_s = sol_e.y_events[0][0].copy()
        if abs(p_stop - P_b_sly) < 1e-30:
            r_b_sly, m_b_sly = r_s, float(st_s[0])
    C_sly_f = st_s[0] / r_s
    C_b_sly = m_b_sly / r_b_sly
    dM_sly = st_s[0] - m_b_sly
    h_b_sly, delta_sly = float(st_s[2]), float(st_s[3])
    lhs_sly = 1.0 - 2.0 * C_sly_f
    zfh_sly_core = np.exp(2.0 * h_b_sly) * (1.0 - 2.0 * C_b_sly)
    zfh_sly_totM = np.exp(2.0 * h_b_sly) * (1.0 - 2.0 * st_s[0] / r_b_sly)
    rhs_sly_exact = np.exp(2.0 * (h_b_sly + delta_sly)) * (1.0 - 2.0 * C_b_sly - 2.0 * dM_sly / r_b_sly)
    err_sly = abs(lhs_sly - rhs_sly_exact)
    C_zfh_core = 0.5 * (1.0 - zfh_sly_core)
    C_zfh_totM = 0.5 * (1.0 - zfh_sly_totM)
    print(f"  Full-GR SLy4 (1.4 Msun, n<=1.1 n0): dM={dM_sly/R_SUN_KM:.4f} Msun, h_b={h_b_sly:.6f}, delta_env={delta_sly:.6f}")
    print(f"    C_exact={C_sly_f:.6f} | ZFH(C_b only)={C_zfh_core:.6f} (err {(C_zfh_core/C_sly_f-1)*100:+.2f}%) | "
          f"ZFH(Eqs.9-10 exact M)={C_zfh_totM:.6f} (err {(C_zfh_totM/C_sly_f-1)*100:+.3f}%) | |LHS-Exact|={err_sly:.2e}")
    assert err_sly < 1e-10

    h_drip_378 = compute_sly_crust_enthalpy(3.78358e11)
    h_drip_430 = compute_sly_crust_enthalpy(4.3e11, outer_crust_only=True)
    h_cet_soft = float(np.log(966.0 / 930.412))
    h_cet_stiff = float(np.log(978.0 / 930.412))
    _, h_05 = make_custom_nL_eos(0.50, 1.0)
    print(f"  SLy outer-crust enthalpy: h(3.784e11, SLy drip) = {h_drip_378:.6f}, h(4.3e11, outer-crust extrap) = {h_drip_430:.6f}")
    print(f"  Chiral EFT (1.1 n0):      h_soft = {h_cet_soft:.6f} ({h_cet_soft/h_drip_430:.2f}x drip), "
          f"h_stiff = {h_cet_stiff:.6f} ({h_cet_stiff/h_drip_430:.2f}x drip)")
    print(f"  Crust-core (0.5 n0 SLy):  h(0.5 n0) = {h_05:.6f} ({h_05/h_drip_430:.2f}x drip)")
    assert h_cet_soft / h_drip_430 > 3.6 and h_05 / h_drip_430 > 2.3

    print("  Application of ZFH (1611.01357 Eqs. 9-10) massless limit to MIT(57.5) + maximal drip crust:")
    print(f"  {'M/Msun':>6} {'C_bare':>8} {'C_drip':>8} {'C_ZFH':>8} {'err(C)%':>8} {'dLam/Lam':>10} {'k2_d/k2_b':>10} {'(Cd/Cb)^5':>10} {'It_d/It_b':>10} {'(Cd/Cb)^2':>10}")
    seq_mb_p2 = [solve_star(mit575, p * MEV_FM3_TO_KM2, rtol=1e-8, atol=1e-10) for p in np.geomspace(2.0, 750.0, 28)]
    seq_md_p2 = [solve_star(mit575_d, p * MEV_FM3_TO_KM2, rtol=1e-8, atol=1e-10) for p in np.geomspace(2.0, 750.0, 28)]
    def _from_seq_M(eos_o, seq_o, Mt_v):
        for i in range(len(seq_o) - 1):
            if seq_o[i]["M_sun"] <= Mt_v <= seq_o[i + 1]["M_sun"]:
                lp = brentq(lambda x: solve_star(eos_o, np.exp(x), rtol=1e-9, atol=1e-11)["M_sun"] - Mt_v,
                            np.log(seq_o[i]["P_c_MeV_fm3"] * MEV_FM3_TO_KM2),
                            np.log(seq_o[i + 1]["P_c_MeV_fm3"] * MEV_FM3_TO_KM2), xtol=1e-8)
                return solve_star(eos_o, np.exp(lp), rtol=1e-9, atol=1e-11)
        return find_M(eos_o, Mt_v)
    for Mt in (0.40, 0.77, 1.00, 1.40, 1.80, 1.95):
        sb = _from_seq_M(mit575, seq_mb_p2, Mt)
        sd = _from_seq_M(mit575_d, seq_md_p2, Mt)
        c_pred = 0.5 * (1.0 - np.exp(2.0 * h_drip_430) * (1.0 - 2.0 * sb["C"]))
        err_c = (c_pred - sd["C"]) / sd["C"] * 100.0
        dlam = abs(sd["Lambda2"] - sb["Lambda2"]) / sb["Lambda2"]
        rk2, rc5 = sd["k2"] / sb["k2"], (sd["C"] / sb["C"])**5
        rit, rc2 = sd["I_tilde"] / sb["I_tilde"], (sd["C"] / sb["C"])**2
        print(f"  {Mt:6.2f} {sb['C']:8.5f} {sd['C']:8.5f} {c_pred:8.5f} {err_c:+8.4f} {dlam:10.2e} {rk2:10.5f} {rc5:10.5f} {rit:10.5f} {rc2:10.5f}")
        assert abs(err_c) < 0.01
        assert abs(rk2 - rc5) < 1e-4 and abs(rit - rc2) < 1e-4

    print(f"  [Timing] Parts 0-2 completed in {time.time()-t0:.1f}s")

    # -------------------------------------------------------------------------
    # PART 3: CONTINUOUS OPTIMIZATION OF CLASS-H MAXIMA (1/2/3-SEG) VS CLASS-S
    # -------------------------------------------------------------------------
    print("\n[PART 3] Continuous Optimization of Class-H Numerical Maxima (1-, 2-, 3-, 4-Segment Cores) vs Class-S Minima")
    t3 = time.time()

    # (3a) Explicitly reproduce reviewer's issue #12691 counterexample!
    mod_rev = verify_model_dop853("soft", [(0.0, 71.0, 1.0)], name="Reviewer_de71")
    rev_Cs = {lv: exact_obs_on_model(mod_rev, "Lambda2", lv, "C", log_x=True) for lv in (100., 300., 500., 1000.)}
    print(f"  Reviewer counterexample make_2seg_cet_eos('soft', 71, 1.0, 5000, 0, 1.0):")
    print(f"    Mmax_p={mod_rev['Mmax_p']:.3f} Msun, Lam14={mod_rev['Lam14_primary']:.2f} <= 720 | "
          f"C(100)={rev_Cs[100.]:.5f}, C(300)={rev_Cs[300.]:.5f}, C(500)={rev_Cs[500.]:.5f}, C(1000)={rev_Cs[1000.]:.5f}")
    assert mod_rev["Lam14_primary"] <= 720.0
    assert rev_Cs[100.] > 0.2226 and rev_Cs[300.] > 0.1872 and rev_Cs[500.] > 0.1716 and rev_Cs[1000.] > 0.1516

    # (3b) Exact 1-segment continuous boundary curve: de1*(c1) such that Lam14(de1*, c1) == 720.0
    print("\n  (3b) Continuous 1-segment Tier-1a boundary optimization (Lam14(de1, c1) == 720.0):")
    c1_curve_models = []
    de1_720_star = None
    for c1_val in (0.45, 0.60, 0.80, 0.90, 1.00):
        de_s = brentq(lambda d: find_M(make_nseg_cet_eos("soft", [(0.0, d, c1_val)])[0], 1.4)["Lambda2"] - 720.0,
                      0.0, 100.0, xtol=1e-4)
        de_s_feas = de_s + 1e-3  # strictly inside Lam14 <= 720.0 (719.993) to avoid floating-point boundary flip
        m1 = verify_model_dop853("soft", [(0.0, de_s_feas, c1_val)], name=f"1seg_T1a_c{c1_val:.2f}")
        c1_curve_models.append(m1)
        if abs(c1_val - 1.00) < 1e-9:
            de1_720_star = de_s_feas
        c300_1 = exact_obs_on_model(m1, "Lambda2", 300.0, "C", log_x=True)
        c1000_1 = exact_obs_on_model(m1, "Lambda2", 1000.0, "C", log_x=True)
        print(f"    c1={c1_val:.2f} -> de1*={de_s:6.3f} MeV/fm^3 (Lam14={m1['Lam14_primary']:.2f}): C(300)={c300_1:.5f}, C(1000)={c1000_1:.5f}")
    # Verify monotonic increase along 1-segment boundary up to c1 = 1.0, de1* = 69.861 MeV/fm^3
    assert exact_obs_on_model(c1_curve_models[-1], "Lambda2", 300.0, "C") > exact_obs_on_model(c1_curve_models[0], "Lambda2", 300.0, "C")
    assert c1_curve_models[-1]["Lam14_primary"] <= 720.0

    # (3c) Parallel multi-start continuous optimization over 2-, 3-, and 4-segment non-monotonic cores
    #      PLUS randomized 3-segment non-monotonic cross-check scan (160 models)
    opt_tasks = []
    # Tier-0 3-segment (8D) & 4-segment (10D) non-monotonic cross-checks
    for lv in (100., 500., 5000.):
        opt_tasks.append(("T0_3seg", "T0", "Lambda2", lv, "C", True, 1.0))
    for cv in (0.08, 0.16, 0.22):
        opt_tasks.append(("T0_3seg", "T0", "C", cv, "k2", False, 1.0))
    opt_tasks.append(("T0_4seg", "T0", "Lambda2", 300., "C", True, 1.0))
    # Tier-1a 2-segment continuous optimization (5D)
    for lv in (100., 500., 2000., 5000.):
        opt_tasks.append(("T1a_2seg", "T1a", "Lambda2", lv, "C", True, 1.0))
    opt_tasks.append(("T1a_2seg", "T1a", "C", 0.12, "k2", False, 1.0))
    # Tier-1a 3-segment non-monotonic stiff-soft-stiff continuous optimization (5D) across full crossover!
    for cv in (0.08, 0.12, 0.14, 0.16):
        opt_tasks.append(("T1a_3seg_sss", "T1a", "C", cv, "k2", False, 1.0))
    for lv in (5000., 2000., 1500., 1000.):
        opt_tasks.append(("T1a_3seg_sss", "T1a", "Lambda2", lv, "C", True, 1.0))
    for iv in (30., 20.):
        opt_tasks.append(("T1a_3seg_sss", "T1a", "I_bar", iv, "C", True, 1.0))
    for sv in (20., 10.):
        opt_tasks.append(("T1a_3seg_sss", "T1a", "Sigma2", sv, "C", True, 1.0))
    # Tier-1a 4-segment non-monotonic cross-check (10D)
    opt_tasks.append(("T1a_4seg", "T1a", "Lambda2", 300., "C", True, 1.0))
    # Twin-star / subsolar R_min^H(M) continuous optimization
    for Mt in (0.40, 1.00, 1.21, 1.40):
        opt_tasks.append(("Rmin_twin", "T0", "M_sun", Mt, "R_km", False, 1.0))

    # Dynamically find exact primary-branch 2.0 Msun threshold P1_min for twin-star boundary family!
    eos_t0_tmp, _, _ = make_nseg_cet_eos("soft", [(0.0, 0.0, 1.0)], "T0_tmp")
    P1_twin_min = brentq(lambda p: solve_star(eos_t0_tmp, p * MEV_FM3_TO_KM2, rtol=1e-8, atol=1e-10)["M_sun"] - 2.003,
                         28.0, 42.0, xtol=1e-3)

    # Class-S catalog (bare & maximal pre-neutron-drip crust, incl. mSQM(B=40, ms=150) & B=45)
    grid_S = []
    for cr in (0.0, 4.3e11):
        for B in (40.0, 50.0, 57.5, 70.0, 85.0):
            for g in (0.0, 0.4, 1.5, 5.0):
                grid_S.append(("intbag", B, g, cr))
        for es in (150.0, 210.0, 270.0, 340.0):
            for c2 in (1.0 / 3.0, 0.55, 0.80, 1.0):
                grid_S.append(("linear", es, c2, cr))
        for B, ms in ((40.0, 150.0), (45.0, 150.0), (52.0, 95.0)):
            grid_S.append(("msqm", B, ms, cr))

    print(f"\n  (3c) Running {len(opt_tasks)} multi-start continuous 2/3/4-segment optimizations + 160-model 3-seg scan on {n_workers} cores...", flush=True)
    # Single persistent Pool with overlapped async dispatch to eliminate worker barrier stalls!
    with Pool(n_workers) as pool:
        f_opt = pool.map_async(_opt_continuous_worker, opt_tasks, chunksize=1)
        f_rand = pool.map_async(_rand_3seg_scan_worker, range(5000, 5160), chunksize=4)
        f_S = pool.map_async(_eval_S_worker, grid_S, chunksize=1)
        f_read = pool.map_async(_eval_read2009_worker, READ2009_EOSS, chunksize=1)
        f_nL = pool.map_async(_eval_nL_worker, (0.50, 0.80, 1.00, 1.10, 1.50, 2.00), chunksize=1)

        opt_outs = f_opt.get()
        rand3_outs = [r for r in f_rand.get() if r is not None]

        # Collect all optimized + baseline + stiff-CET + twin-star boundary candidates for high-precision DOP853 verification!
        cand_specs = [
            ("soft", [(0.0, 0.0, 1.0)], "1seg_T0_soft"),
            ("stiff", [(0.0, 0.0, 1.0)], "1seg_T0_stiff"),
            ("stiff", [(0.0, de1_720_star, 1.0)], "1seg_T1a_stiff"),
            # Key 3-segment stiff-soft-stiff strictly-connected benchmarks across the full crossover
            ("soft", [(0.0, 0.0, 1.0), (16.3, 80.0, 0.16), (60.0, 0.0, 1.0)], "3seg_sss_16.3"),
            ("soft", [(0.0, 0.0, 1.0), (17.89, 98.6, 0.141), (68.71, 0.0, 1.0)], "3seg_sss_17.9"),
            ("soft", [(0.0, 0.0, 1.0), (18.90, 92.4, 0.128), (69.85, 0.0, 1.0)], "3seg_sss_18.9"),
            ("soft", [(0.0, 5.58, 1.0), (20.93, 78.16, 0.0862), (40.57, 0.0, 1.0)], "3seg_sss_20.9a"),
            ("soft", [(0.0, 4.93, 1.0), (20.93, 91.69, 0.0887), (37.85, 0.0, 1.0)], "3seg_sss_20.9b"),
            ("soft", [(0.0, 6.00, 1.0), (20.74, 71.22, 0.0856), (41.10, 0.0, 1.0)], "3seg_sss_20.7"),
            ("soft", [(0.0, 35.2, 1.0), (24.0, 58.7, 0.125), (80.76, 0.0, 1.0)], "3seg_sss_24.0"),
            # Strong first-order twin-star boundary family at P1_twin_min (strict mu_c < 2.6 GeV pQCD)
            ("soft", [(0.0, 0.0, 1.0), (P1_twin_min, 650.0, 1.0)],  "2seg_twin_650",  5500.0),
            ("soft", [(0.0, 0.0, 1.0), (P1_twin_min, 1160.0, 1.0)], "2seg_twin_1160", 5500.0),
            ("soft", [(0.0, 0.0, 1.0), (P1_twin_min, 1500.0, 1.0)], "2seg_twin_1500", 5500.0),
            ("soft", [(0.0, 0.0, 1.0), (P1_twin_min, 1600.0, 1.0)], "2seg_twin_1600", 5500.0),
            ("soft", [(0.0, 0.0, 1.0), (P1_twin_min, 1750.0, 1.0)], "2seg_twin_1750", 5500.0),
        ]
        for idx_o, (kind, xk, xv, yk, cet, params) in enumerate(opt_outs):
            if params is not None:
                p_hi_o = 5500.0 if kind == "Rmin_twin" else 2200.0
                cand_specs.append((cet, params, f"{kind}_{xk}_{xv:.2f}_{idx_o}", p_hi_o))
        rand3_t0_top = sorted(rand3_outs, key=lambda r: r["c_lams"].get(300.) or -1, reverse=True)[:3]
        rand3_t1_cands = [r for r in rand3_outs if r["Lam14"] is not None and r["Lam14"] <= 720.0 and r["M_end0"] >= 1.4]
        rand3_t1_top = sorted(rand3_t1_cands, key=lambda r: r["c_lams"].get(5000.) or -1, reverse=True)[:3]
        for k_r, rr in enumerate(rand3_t0_top + rand3_t1_top):
            cand_specs.append((rr["cet"], rr["params"], f"rand3_{k_r}"))

        verified_H = [m for m in pool.map(_eval_dop853_worker, cand_specs, chunksize=1) if m is not None]
        res_S = [r for r in f_S.get() if r is not None]
        read_H = f_read.get()
        nL_sens_rows = f_nL.get()

    verified_H.extend(c1_curve_models)
    verified_H.append(mod_rev)

    H_T0 = [m for m in verified_H if m["Mmax_p"] >= 2.0]
    H_720 = [m for m in H_T0 if m["Lam14_primary"] is not None and m["Lam14_primary"] <= 720.0]
    H_720_1seg = [m for m in H_720 if len(m["params"]) == 1]
    S_bare = [r for r in res_S if r["crust"] == 0.0]
    S_drip = [r for r in res_S if r["crust"] > 0.0]
    print(f"  Verified DOP853 Class-H pool: {len(H_T0)} Tier-0 (incl. 1/2/3/4-seg & twins), {len(H_720)} strictly-connected Tier-1a "
          f"({len(H_720_1seg)} 1-seg, {len(H_720)-len(H_720_1seg)} 2/3/4-seg); rand 3-seg scan valid: {len(rand3_outs)}/160 ({len(rand3_t1_cands)} Tier-1a) in {time.time()-t3:.1f}s")
    print(f"  Class-S single-phase catalog: {len(S_bare)} bare, {len(S_drip)} maximal drip-crusted")

    # Verify Tier-0 cross-check: no 2-, 3-, or 4-segment non-monotonic core exceeds 1-segment ('soft', 0, 1.0)
    mod_T0_1seg = next(m for m in H_T0 if m["name"] == "1seg_T0_soft")
    for lv in (100., 300., 500., 1000., 5000.):
        v_1 = exact_obs_on_model(mod_T0_1seg, "Lambda2", lv, "C", log_x=True)
        v_all, wm = exact_ext_pool(H_T0, "Lambda2", lv, "C", log_x=True)
        assert v_all <= v_1 + 1e-6, f"Tier-0 multi-seg exceeded 1-seg at Lam={lv}: {v_all} vs {v_1} ({wm['name']})"
        rmax = max((r["c_lams"][lv] for r in rand3_outs if r["c_lams"].get(lv) is not None), default=0.0)
        assert rmax <= v_1 + 5e-4, f"Rand 3-seg exceeded Tier-0 at Lam={lv}: {rmax} vs {v_1}"
    print("  -> Confirmed: across all continuous 1-, 2-, 3-, and 4-segment non-monotonic searches, Tier-0 maximum is attained by ('soft', de1=0, cs2=1.0)!")

    # Table 3: Fixed-C numerical maxima
    for obs, lbl, sgn in (("k2", "k2(C)", 1.0), ("j2", "|j2|(C)", -1.0), ("I_tilde", "I/(MR^2)(C)", 1.0)):
        print(f"\n  --- Table 3: Continuously Optimized {lbl} at Fixed Compactness C (DOP853) ---")
        print(f"  {'C':>5} | {'Read09':>8} {'H_T0':>8} {'H_720(1s)':>9} {'H_720(all)':>10} | {'S_drip':>8} {'S_bare':>8} | {'Gap(dr-T0)':>10} {'Gap(dr-720)':>11} {'Gap(ba-720)':>11}")
        for c in (0.08, 0.10, 0.12, 0.14, 0.16, 0.18, 0.20, 0.22, 0.24):
            hr, _ = exact_ext_pool(read_H, "C", c, obs, log_x=False, y_sgn=sgn, pqcd_only=False)
            h0, _ = exact_ext_pool(H_T0, "C", c, obs, log_x=False, y_sgn=sgn, pqcd_only=True)
            h7_1, _ = exact_ext_pool(H_720_1seg, "C", c, obs, log_x=False, y_sgn=sgn, pqcd_only=True)
            h7, _ = exact_ext_pool(H_720, "C", c, obs, log_x=False, y_sgn=sgn, pqcd_only=True)
            sd, _ = exact_ext_pool(S_drip, "C", c, obs, log_x=False, y_sgn=sgn, pqcd_only=False, take_min=True)
            sb, _ = exact_ext_pool(S_bare, "C", c, obs, log_x=False, y_sgn=sgn, pqcd_only=False, take_min=True)
            g0, g7, gb = (sd / h0 - 1) * 100, (sd / h7 - 1) * 100, (sb / h7 - 1) * 100
            print(f"  {c:5.2f} | {hr:8.5f} {h0:8.5f} {h7_1:9.5f} {h7:10.5f} | {sd:8.5f} {sb:8.5f} | {g0:+9.1f}% {g7:+10.1f}% {gb:+10.1f}%")
            assert hr < h0 * 1.001
            assert h7 >= h7_1 - 1e-6 and h0 >= h7 - 1e-6
            if c <= 0.22:
                assert sd > h7
                if c <= 0.20 or obs in ("k2", "j2"):
                    assert sd > h0

    # Table 4: Fixed-X compactness numerical maxima + verified quartic & piecewise-knot fits!
    table4_store = {}
    for xk, xlbl, xvals, deg, fit_lo, fit_hi, t1a_1s_hi in (
        ("Lambda2", "Lambda2", (50.0, 100.0, 200.0, 300.0, 500.0, 720.0, 1000.0, 2000.0, 5000.0), 4, 40.0, 10000.0, 1400.0),
        ("I_bar",   "I_bar",   (8.0, 10.0, 12.0, 15.0, 20.0, 30.0, 50.0),                        4, 6.5,  50.0,    16.0),
        ("Sigma2",  "|Sigma2|",(1.0, 2.0, 3.0, 5.0, 10.0, 20.0, 50.0),                           4, 0.7,  50.0,    7.0),
    ):
        print(f"\n  --- Table 4: Continuously Optimized Compactness Maxima C_max^H({xlbl}) vs Class-S Minima C_min^S({xlbl}) ---")
        print(f"  {xlbl:>8} | {'C_H(T0)':>8} {'H_720(1s)':>9} {'H_720(all)':>10} | {'C_S(drip)':>9} {'C_S(bare)':>9} | {'dR/R(dr-T0)':>11} {'dR/R(dr-720)':>12} {'dR/R(ba-720)':>12} | Win(720)")
        for xv in xvals:
            h0, _ = exact_ext_pool(H_T0, xk, xv, "C", log_x=True, pqcd_only=True)
            h7_1, _ = exact_ext_pool(H_720_1seg, xk, xv, "C", log_x=True, pqcd_only=True)
            h7, wm7 = exact_ext_pool(H_720, xk, xv, "C", log_x=True, pqcd_only=True)
            sd, _ = exact_ext_pool(S_drip, xk, xv, "C", log_x=True, pqcd_only=False, take_min=True)
            sb, _ = exact_ext_pool(S_bare, xk, xv, "C", log_x=True, pqcd_only=False, take_min=True)
            dr0, dr7, drb = (1 - h0 / sd) * 100, (1 - h7 / sd) * 100, (1 - h7 / sb) * 100
            table4_store[(xk, xv)] = (h0, h7_1, h7, sd, sb)
            wtag = "1seg" if len(wm7["params"]) == 1 else f"{len(wm7['params'])}seg"
            print(f"  {xv:8.1f} | {h0:8.5f} {h7_1:9.5f} {h7:10.5f} | {sd:9.5f} {sb:9.5f} | {dr0:+10.2f}% {dr7:+11.2f}% {drb:+11.2f}% | {wtag}")
            if (xk == "Lambda2" and xv >= 100.0) or (xk == "I_bar" and xv >= 10.0) or (xk == "Sigma2" and xv >= 2.0):
                assert sd > h7
                if (xk == "Lambda2" and xv >= 200.0) or (xk == "I_bar" and xv >= 10.0) or (xk == "Sigma2" and xv >= 2.0):
                    assert sd > h0
            assert h7 >= h7_1 - 1e-6 and h0 >= h7 - 1e-6
        # Analytic quartic fits: Tier-0, Tier-1a(1s), and 3-regime exact-asymptotic piecewise Tier-1a(all)
        xgrid_full = np.geomspace(fit_lo, fit_hi, 129)
        ygrid_t0 = np.array([spline_obs_on_model(mod_T0_1seg, xk, x, "C", log_x=True) for x in xgrid_full])
        c_t0 = np.polyfit(np.log(xgrid_full), ygrid_t0, deg)
        err_t0 = float(np.max(np.abs(np.polyval(c_t0, np.log(xgrid_full)) - ygrid_t0) / ygrid_t0) * 100.0)
        print(f"    Fit Tier-0     [{fit_lo:4.1f},{fit_hi:7.1f}]: " + " ".join(f"{c:+.6e}*x^{deg-i}" for i, c in enumerate(c_t0)) + f" (max err = {err_t0:.3f}%)")
        assert err_t0 < 0.25

        mod_T1a_1seg = c1_curve_models[-1]
        ygrid_1s_full = np.array([spline_obs_on_model(mod_T1a_1seg, xk, x, "C", log_x=True) for x in xgrid_full])
        ygrid_t1_all = np.array([max(v for m in H_720 if (v := spline_obs_on_model(m, xk, x, "C", log_x=True)) is not None) for x in xgrid_full])
        # Exact crossover knots: X1 where 3-seg departs from 1-seg, X2 where 3-seg saturates onto Tier-0
        idx_1 = next((i for i in range(len(xgrid_full)) if ygrid_t1_all[i] > ygrid_1s_full[i] + 5e-5), len(xgrid_full) - 1)
        idx_2 = next((i for i in range(idx_1 + 1, len(xgrid_full)) if ygrid_t0[i] - ygrid_t1_all[i] < 5e-5), len(xgrid_full) - 1)
        x1_k = float(xgrid_full[max(idx_1 - 1, 1)])
        x2_k = float(xgrid_full[idx_2])

        xgrid_1s = np.geomspace(fit_lo, x1_k, 41)
        ygrid_1s = np.array([spline_obs_on_model(mod_T1a_1seg, xk, x, "C", log_x=True) for x in xgrid_1s])
        c_1s = np.polyfit(np.log(xgrid_1s), ygrid_1s, deg)
        err_1s = float(np.max(np.abs(np.polyval(c_1s, np.log(xgrid_1s)) - ygrid_1s) / ygrid_1s) * 100.0)
        print(f"    Fit Tier-1a(1s)[{fit_lo:4.1f},{x1_k:7.1f}]: " + " ".join(f"{c:+.6e}*x^{deg-i}" for i, c in enumerate(c_1s)) + f" (max err = {err_1s:.3f}%)")
        assert err_1s < 0.25

        # Smooth quadratic crossover bridge on [X1, X2] connecting Tier-1a(1s) to Tier-0
        mask_mid = (xgrid_full >= x1_k) & (xgrid_full <= x2_k)
        c_mid = np.polyfit(np.log(xgrid_full[mask_mid]), ygrid_t1_all[mask_mid], 2)
        lx_full = np.log(xgrid_full)
        y_pw = np.where(xgrid_full < x1_k, np.polyval(c_1s, lx_full),
                        np.where(xgrid_full > x2_k, np.polyval(c_t0, lx_full), np.polyval(c_mid, lx_full)))
        err_pw = float(np.max(np.abs(y_pw - ygrid_t1_all) / ygrid_t1_all) * 100.0)
        print(f"    Fit Tier-1a(cr)[{x1_k:6.1f},{x2_k:7.1f}]: " + " ".join(f"{c:+.6e}*x^{2-i}" for i, c in enumerate(c_mid)) + f" (3-regime piecewise max err = {err_pw:.3f}%)")
        assert err_pw < 0.20

        c_all = np.polyfit(np.log(xgrid_full), ygrid_t1_all, deg)
        err_all = float(np.max(np.abs(np.polyval(c_all, np.log(xgrid_full)) - ygrid_t1_all) / ygrid_t1_all) * 100.0)
        print(f"    Fit Tier-1a(1p)[{fit_lo:4.1f},{fit_hi:7.1f}]: " + " ".join(f"{c:+.6e}*x^{deg-i}" for i, c in enumerate(c_all)) + f" (single-poly max err = {err_all:.3f}%)")

    # Sensitivity to Chiral-EFT breakdown density n_L in {0.5, 0.8, 1.0, 1.1, 1.5, 2.0} n_0 (computed in parallel!)
    print("\n  --- Sensitivity of Causal Class-H Maximum to Chiral-EFT Breakdown Density n_L / n_0 ---")
    print(f"  {'n_L/n_0':>7} {'h(n_L)':>8} | {'k2(0.12)':>8} {'k2(0.16)':>8} {'k2(0.20)':>8} | {'C(L=1000)':>9} {'C(L=500)':>9} {'C(L=300)':>9} {'C(Ib=15)':>9}")
    mod_mit575_d = next(m for m in S_drip if m["spec"] == ("intbag", 57.5, 0.0, 4.3e11))
    for nL, hL, k12, k16, k20, c1000, c500, c300, ci15 in nL_sens_rows:
        print(f"  {nL:7.2f} {hL:8.5f} | {k12:8.5f} {k16:8.5f} {k20:8.5f} | {c1000:9.5f} {c500:9.5f} {c300:9.5f} {ci15:9.5f}")
        if nL == 0.50:
            assert exact_obs_on_model(mod_mit575_d, "C", 0.16, "k2", log_x=False, pqcd_only=False) > k16
            assert exact_obs_on_model(mod_mit575_d, "Lambda2", 500.0, "C", log_x=True, pqcd_only=False) > c500

    # Domain-of-validity stress tests: (a) Class-S extreme ms=200 MeV & sub-conformal cs2=0.25 robustness; (b) 2-phase soft-outer-layer QS caveat
    print(f"\n  --- Domain-of-Validity & Class-S Robustness Stress Tests ---")
    h0_500_chk = table4_store[("Lambda2", 500.0)][0]
    for tag_s, core_s in (
        ("mSQM(B=35,ms=200,a4=0.65)+drip", make_exact_massive_sqm(35.0, 200.0, 0.65)),
        ("Linear(es=140,cs2=0.25)+drip", make_linear_selfbound_eos(140.0, 0.25)),
    ):
        eos_rs = make_crusted_strange_star_eos(core_s, 4.3e11)
        seq_rs = [solve_star(eos_rs, p * MEV_FM3_TO_KM2, rtol=1e-8, atol=1e-10) for p in np.geomspace(3.0, 1200.0, 45)]
        m_rs = {"eos": eos_rs, "branches": [seq_rs]}
        c5_rs = exact_obs_on_model(m_rs, "Lambda2", 500.0, "C", log_x=True, pqcd_only=False)
        print(f"  Class-S extreme robustness {tag_s:<31}: C(Lam2=500)={c5_rs:.5f} > C_max^H(T0)={h0_500_chk:.5f} (dR/R={(1-h0_500_chk/c5_rs)*100:+.2f}%)")
        assert c5_rs > h0_500_chk

    es0 = 160.0 * MEV_FM3_TO_KM2
    pt_qq = 15.0 * MEV_FM3_TO_KM2
    de_qq = 120.0 * MEV_FM3_TO_KM2
    e_in0 = es0 + pt_qq / 0.15 + de_qq
    eos_2ph_core = PiecewiseEOS([lambda P: (es0 + P / 0.15, 1.0 / 0.15),
                                 lambda P: (e_in0 + (P - pt_qq) / 1.0, 1.0)],
                                [0.0, pt_qq, np.inf], eps_surf=es0, name="2ph_soft_QS")
    eos_2ph_d = make_crusted_strange_star_eos(eos_2ph_core, 4.3e11)
    s_2ph_14 = find_M(eos_2ph_d, 1.4)
    s_2ph_hi = solve_star(eos_2ph_d, 400.0 * MEV_FM3_TO_KM2, rtol=1e-8, atol=1e-10)
    h0_at_2ph, _ = exact_ext_pool(H_T0, "Lambda2", s_2ph_14["Lambda2"], "C", log_x=True, pqcd_only=True)
    print(f"  2ph_QS(cs2_out=0.15, de_qq=120, cs2_in=1.0)+drip @ 1.4 Msun (M(400)={s_2ph_hi['M_sun']:.3f}>2.0): "
          f"R={s_2ph_14['R_km']:.3f} km, C={s_2ph_14['C']:.5f}, Lam2={s_2ph_14['Lambda2']:.1f} vs C_max^H(T0)={h0_at_2ph:.5f} (dipped below ceiling!)")
    assert s_2ph_hi["M_sun"] >= 2.0 and s_2ph_14["C"] < h0_at_2ph

    print(f"  [Timing] Part 3 (optimization + Tables 3 & 4 + sensitivity) completed in {time.time()-t3:.1f}s (total {time.time()-t0:.1f}s)")

    # -------------------------------------------------------------------------
    # PART 4: ASTROPHYSICAL CONFRONTATION, CONTINUOUS R_min^H(M) & ABUNDANCE
    # -------------------------------------------------------------------------
    print("\n[PART 4] Astrophysical Confrontation, Continuous R_min^H(M), PSR J0737-3039A & Abundance")

    # (4a) Continuous 1-branch max de1 (cs2=1, Mmax_p=2.0) + twin-star R_min^H(M) vs causal single-phase Class-S
    de1_max_1br = brentq(lambda d: eval_rk4_sequence("soft", [(0.0, d, 1.0)], n_grid=60, full_odes=False)["Mmax_p"] - 2.0,
                         420.0, 500.0, xtol=1e-2)
    mod_1br_max = verify_model_dop853("soft", [(0.0, de1_max_1br - 0.15, 1.0)], name="1br_max_de1")
    while mod_1br_max is None:
        de1_max_1br -= 0.2
        mod_1br_max = verify_model_dop853("soft", [(0.0, de1_max_1br - 0.15, 1.0)], name="1br_max_de1")
    H_T0.append(mod_1br_max)

    # Check minimum mass reached by ANY pQCD-consistent disconnected twin branch in H_T0
    twin_min_M = min(
        (min(s["M_sun"] for s in br if s.get("pqcd_ok", False))
         for m in H_T0 if len(m["branches"]) >= 2 for br in m["branches"][1:]
         if any(s.get("pqcd_ok", False) for s in br)),
        default=np.nan
    )
    print(f"  Primary-branch 2.0 Msun threshold P1_min = {P1_twin_min:.3f} MeV/fm^3; lowest pQCD-consistent twin mass = {twin_min_M:.4f} Msun (> 0.77 Msun)")
    assert twin_min_M > 0.77

    def max_M_sb(es):
        e = make_linear_selfbound_eos(es, 1.0)
        return max(solve_star(e, p, rtol=1e-8)["M_sun"] for p in np.geomspace(80.0, 2000.0, 26) * MEV_FM3_TO_KM2)
    es_max_S = brentq(lambda es: max_M_sb(es) - 2.0, 500.0, 750.0, xtol=0.1)
    eos_Sc_b = make_linear_selfbound_eos(es_max_S, 1.0)
    eos_Sc_d = make_crusted_strange_star_eos(eos_Sc_b, 4.3e11)

    def make_seq_mod(eos_obj, p_lo, p_hi, n_pts=55):
        out_s = []
        for p in np.geomspace(p_lo, p_hi, n_pts) * MEV_FM3_TO_KM2:
            try:
                out_s.append(solve_star(eos_obj, p, rtol=1e-8, atol=1e-10, r_max=60.0))
            except Exception:
                pass
        return {"eos": eos_obj, "branches": [out_s]}

    mod_Sc_b = make_seq_mod(eos_Sc_b, 3.0, 1500.0, 55)
    mod_Sc_d = make_seq_mod(eos_Sc_d, 10.0, 1500.0, 55)
    mod_Mb = make_seq_mod(mit575, 1.0, 900.0, 55)

    print(f"  Continuous 1-branch max de1 (cs2=1, Mmax_p={mod_1br_max['Mmax_p']:.4f} Msun): de1 = {de1_max_1br - 0.15:.2f} MeV/fm^3")
    print(f"  Maximally stiff causal Class-S (cs2=1, Mmax=2.0 Msun): eps_s,max = {es_max_S:.2f} MeV/fm^3")
    print(f"  {'M/Msun':>6} | {'R_min^H(all)':>12} {'R_min^H(1br)':>12} | {'S_caus(b)':>9} {'S_caus(d)':>9} {'MIT57.5(b)':>10} {'MIT57.5(d)':>10}")
    for Mt in (0.20, 0.30, 0.40, 0.50, 0.77, 1.00, 1.21, 1.40, 1.80):
        r_all, _ = exact_ext_pool(H_T0, "M_sun", Mt, "R_km", log_x=False, pqcd_only=True, M_min=0.05, take_min=True)
        r_1b = exact_obs_on_model(mod_1br_max, "M_sun", Mt, "R_km", log_x=False, pqcd_only=True, M_min=0.05, take_min=True)
        if r_1b is None:
            r_1b = np.nan
        r_all = float(np.nanmin([r_all, r_1b]))
        rsb = exact_obs_on_model(mod_Sc_b, "M_sun", Mt, "R_km", log_x=False, pqcd_only=False, M_min=0.02, take_min=True) or np.nan
        rsd = exact_obs_on_model(mod_Sc_d, "M_sun", Mt, "R_km", log_x=False, pqcd_only=False, M_min=0.02, take_min=True) or np.nan
        rmb = exact_obs_on_model(mod_Mb, "M_sun", Mt, "R_km", log_x=False, pqcd_only=False, M_min=0.02, take_min=True) or np.nan
        rmd = exact_obs_on_model(mod_mit575_d, "M_sun", Mt, "R_km", log_x=False, pqcd_only=False, M_min=0.02, take_min=True) or np.nan
        print(f"  {Mt:6.2f} | {r_all:12.3f} {r_1b:12.3f} | {rsb:9.3f} {rsd:9.3f} {rmb:10.3f} {rmd:10.3f}")
        if Mt == 0.30:
            assert rmb < r_all
        if Mt == 0.40:
            assert r_all > 7.30
        if Mt == 0.77:
            assert r_all < 8.00
        if Mt == 1.21:
            assert rsb > 7.70 and rsd > 7.90 and r_all < 6.50  # Twin branch reaches XTE J1814-338 (6.18 km) while single-phase S cannot!
    m_cross_mit = brentq(lambda m: exact_obs_on_model(mod_Mb, "M_sun", m, "R_km", log_x=False, pqcd_only=False, M_min=0.02, take_min=True)
                         - exact_obs_on_model(mod_1br_max, "M_sun", m, "R_km", log_x=False, pqcd_only=True, M_min=0.05, take_min=True),
                         0.30, 0.45, xtol=1e-4)
    print(f"  Exact subsolar crossing mass where MIT(57.5) bare drops below R_min^H(1br): M_cross = {m_cross_mit:.3f} Msun")

    # (4b) PSR J0737-3039A (M = 1.338185 M_sun)
    M_dp = 1.338185
    M_dp_km = M_dp * R_SUN_KM
    print(f"\n  --- PSR J0737-3039A (M = {M_dp:.6f} Msun): Continuously Optimized R_min^H(I_bar) ---")
    print(f"  {'Model':<20} | {'R(km)':>6} {'I_45':>6} {'I_bar':>6} | {'R_min^H(T0)':>11} {'R_min^H(720)':>12} | {'dR/R(T0)':>8} {'dR/R(720)':>9}")
    for nm, eos in (
        ("SLy (NS)", sly), ("APR4 (NS)", ap4),
        ("MIT(57.5) bare", mit575), ("MIT(57.5) drip", mit575_d),
        ("MIT(45.0) bare", make_mit_bag_eos(45.0)), ("MIT(45.0) drip", mit45_d),
        ("IntBag(57.5,g=1) b", make_interacting_bag_eos(57.5, 1.0)),
        ("IntBag(57.5,g=1) d", make_crusted_strange_star_eos(make_interacting_bag_eos(57.5, 1.0), 4.3e11)),
    ):
        st = find_M(eos, M_dp)
        c0_i, _ = exact_ext_pool(H_T0, "I_bar", st["I_bar"], "C", log_x=True)
        c7_i, _ = exact_ext_pool(H_720, "I_bar", st["I_bar"], "C", log_x=True)
        r0 = M_dp_km / c0_i
        r7 = M_dp_km / c7_i
        print(f"  {nm:<20} | {st['R_km']:6.3f} {st['I_45']:6.4f} {st['I_bar']:6.2f} | {r0:11.3f} {r7:12.3f} | {(1-st['R_km']/r0)*100:+7.2f}% {(1-st['R_km']/r7)*100:+8.2f}%")

    # Sensitivity slopes & leverage ratio
    c_i14, _ = exact_ext_pool(H_T0, "I_bar", 14.0, "C", log_x=True)
    c_i12, _ = exact_ext_pool(H_T0, "I_bar", 12.0, "C", log_x=True)
    c_l500, _ = exact_ext_pool(H_T0, "Lambda2", 500.0, "C", log_x=True)
    c_l300, _ = exact_ext_pool(H_T0, "Lambda2", 300.0, "C", log_x=True)
    slope_I = abs(np.log(c_i14 / c_i12) / np.log(14.0 / 12.0))
    slope_L = abs(np.log(c_l500 / c_l300) / np.log(500.0 / 300.0))
    print(f"\n  Sensitivity slopes (Tier-0): |d ln C_max^H / d ln I_bar| = {slope_I:.4f}, |d ln C_max^H / d ln Lam2| = {slope_L:.4f} (leverage ratio = {slope_I/slope_L:.2f}x)")
    assert 3.5 < slope_I / slope_L < 4.2

    # (4c) GW170817 + NICER 1.4 M_sun R_min^H(1.4, Lambda2)
    M14_km = 1.4 * R_SUN_KM
    print("\n  --- GW170817 + NICER at 1.4 Msun: Continuously Optimized R_min^H(1.4 Msun, Lambda2) ---")
    for Lam in (190.0, 300.0, 580.0, 720.0, 1000.0):
        ch0, _ = exact_ext_pool(H_T0, "Lambda2", Lam, "C", log_x=True)
        ch7, _ = exact_ext_pool(H_720, "Lambda2", Lam, "C", log_x=True)
        rh0, rh7 = M14_km / ch0, M14_km / ch7
        rsb = M14_km / exact_obs_on_model(mod_Mb, "Lambda2", Lam, "C", log_x=True, pqcd_only=False)
        rsd = M14_km / exact_obs_on_model(mod_mit575_d, "Lambda2", Lam, "C", log_x=True, pqcd_only=False)
        print(f"  Lam={Lam:6.1f}: R_min^H(T0)={rh0:6.3f} km, R_min^H(720)={rh7:6.3f} km | "
              f"R_MIT(bare)={rsb:6.3f} km (dR_T0={rh0-rsb:+.3f}, dR_720={rh7-rsb:+.3f}), "
              f"R_MIT(drip)={rsd:6.3f} km (dR_T0={rh0-rsd:+.3f}, dR_720={rh7-rsd:+.3f})")

    # (4d) Exact Binomial Population Abundance Upper Bounds wired directly to continuously optimized Table 4 gaps!
    # Benchmark at representative Lambda2 = 500 (middle of GW170817/canonical 1.4 Msun range):
    h0_500, _, h7_500, sd_500, sb_500 = table4_store[("Lambda2", 500.0)]
    D_bare_T0 = float(np.log(sb_500 / h0_500))
    D_bare_T1 = float(np.log(sb_500 / h7_500))
    D_drip_T0 = float(np.log(sd_500 / h0_500))
    D_drip_T1 = float(np.log(sd_500 / h7_500))
    print(f"\n  --- Exact Binomial Population Abundance 95% CL Upper Bounds (wired to Lam2=500 Table 4 log-excesses) ---")
    print(f"  Benchmark log-compactness excesses at Lam2=500: D_bare(T0)={D_bare_T0:.5f}, D_bare(T1a)={D_bare_T1:.5f}, "
          f"D_drip(T0)={D_drip_T0:.5f}, D_drip(T1a)={D_drip_T1:.5f}")
    for tag, N, sig_R, sig_L, D_min, z_th in (
        ("Current NICER+GW170817 (N=3, 8% R, 50% Lam, bare T0)", 3,  0.08, 0.50, D_bare_T0, 2.5),
        ("Next-gen (N=20, 2% R, 10% Lam, bare vs T0)",           20, 0.02, 0.10, D_bare_T0, 2.5),
        ("Next-gen (N=20, 2% R, 10% Lam, bare vs T1a)",          20, 0.02, 0.10, D_bare_T1, 2.5),
        ("Next-gen (N=50, 2% R, 10% Lam, bare vs T1a)",          50, 0.02, 0.10, D_bare_T1, 2.5),
        ("Next-gen (N=50, 1% R,  5% Lam, drip vs T0)",           50, 0.01, 0.05, D_drip_T0, 2.5),
        ("Next-gen (N=50, 1% R,  5% Lam, drip vs T1a)",          50, 0.01, 0.05, D_drip_T1, 2.5),
    ):
        sig_D = np.hypot(sig_R, slope_L * sig_L)
        p_det = float(norm.cdf((D_min - z_th * sig_D) / sig_D))
        f_ub = min(1.0, (1.0 - 0.05**(1.0 / N)) / p_det) if p_det > 1e-9 else 1.0
        z_stack = np.sqrt(N) * (D_min / sig_D)
        print(f"  {tag:<54}: D={D_min*100:4.2f}%, sig_D={sig_D*100:5.2f}%, p_det={p_det:.3f} -> f_SS(95%) < {f_ub*100:5.1f}% | stack Z={z_stack:4.1f} sigma")

    print("\n" + "=" * 84)
    print(f"ALL ASSERTIONS PASSED SUCCESSFULLY in {time.time() - t0:.1f}s!")
