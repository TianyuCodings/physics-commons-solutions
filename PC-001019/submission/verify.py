#!/usr/bin/env python3
"""
Self-contained verification script for Physics Commons Problem PC-001019:
"Existence of self-bound strange stars"

Dependencies: Python 3 stdlib, numpy, scipy ONLY. No network access.
Reproduces every numerical result, table, analytic fit, and assertion in SOLUTION.md.
"""
import os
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
# 1. FULL-GR STRUCTURE & PERTURBATION SOLVER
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
    """Damour-Nagar (2009) / Miyazono-Kyutoku-Yagi (2612.18223 Eq. 1174) irrotational magnetic Love."""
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


def solve_star(eos: PiecewiseEOS, P_c: float, r0: float = 1e-4, rtol: float = 1e-10, atol: float = 1e-12,
               r_max: float = 50.0, max_step: float = 0.25, include_static_mag: bool = False):
    """Integrate TOV + electric y_e + irrotational magnetic y_m + Hartle omega_bar (+ optional static z_s)."""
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

        sol = solve_ivp(rhs, (r_cur, r_max), state, method='DOP853',
                        events=hit_target, rtol=rtol, atol=atol, max_step=max_step)
        if len(sol.t_events[0]) == 0:
            raise RuntimeError(f"Did not reach P_stop={P_stop} in segment {idx}")
        r_cur = sol.t_events[0][0]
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


# =============================================================================
# 2. PUBLISHED EOS CONSTRUCTORS & THERMODYNAMIC FILTERS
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


def compute_sly_crust_enthalpy(rho_g_cm3):
    a_list = _sly_crust_a()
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
    """Two-parameter interacting/CFL SQM EOS (Zhang & Mann 2021; Xie et al. 2506.22781)."""
    B = B_MeV * MEV_FM3_TO_KM2
    if abs(g_tilde) < 1e-12:
        return make_mit_bag_eos(B_MeV, 1.0 / 3.0, name=name or f"IntBag(B={B_MeV},g=0)")
    g = g_tilde * np.sqrt(B)
    rad0 = np.sqrt(g * g + 4.0 * B)
    eps_s = 2.0 * B + 2.0 * g * (g + rad0)
    def seg(P):
        disc = max(g * g + 4.0 * (P + B), 1e-40)
        rt = np.sqrt(disc)
        eps = 3.0 * P + 4.0 * B + 2.0 * g * (g + rt) - 2.0 * B
        # Wait: check consistency! At P=0: 4B - 2B + 2g(g+rad0) = 2B + 2g(g+rad0). Wait!
        # Let's check exact Xie et al. / Zhang & Mann formula:
        # P = (1/3)(eps - 4B) + (4/(9 pi^2)) a_2 ... in dimensionless units (2506.22781):
        # eps = 3P + 4B + (4 l_bar^2) * ... wait: solve P(eps) = (1/3)(eps - 4B) + (4/9)*l^2*(sqrt(1 + 3*(eps-4B)/l^2) - 1)?
        # Check exact inversion of:
        # For g >= 0 (repulsive vector / CFL): eps(P) = 3P + 4B - ... wait:
        # Exact Zhang & Mann (2021, PRD 103, 063018 Eq. 11) / Xie et al. (2506.22781 Eq. 7):
        # P_bar = (1/3)(e_bar - 1) + (4/9) l_bar^2 ( -1 + sqrt(1 + 3*(e_bar - 1)/(4*l_bar^2) ... ) )
        # Let x = sqrt(1 + 3*P/(B*...)) -> simpler exact algebraic form:
        # From thermodynamic potential Omega = -a4*mu^4/(4 pi^2) + a2*mu^2/(4 pi^2) + B_eff with lambda = a2/(2*sqrt(a4)):
        # P = (a4/(4 pi^2)) mu^4 - (a2/(4 pi^2)) mu^2 - B
        # Let y = sqrt(a4)/(2 pi) mu^2 >= 0, c = a2 / (2 pi sqrt(a4)) (c > 0 for ms > 0, c < 0 for CFL pairing Delta > ms/sqrt(2)):
        # P = y^2 - c y - B,  eps = 3 y^2 - c y + B!
        # CHECK! dP/dy = 2y - c, deps/dy = 6y - c => cs2 = dP/deps = (2y - c)/(6y - c)!
        # For c < 0 (CFL / repulsive, set g = -c/2 > 0):
        # P + B = y^2 + 2 g y = (y + g)^2 - g^2 => y + g = sqrt(P + B + g^2) => y = sqrt(P + B + g^2) - g!
        # Then eps = 3 y^2 + 2 g y + B = 3(P + B - 2 g y) + 2 g y + B = 3 P + 4 B - 4 g y
        #          = 3 P + 4 B - 4 g (sqrt(P + B + g^2) - g) = 3 P + 4 B + 4 g^2 - 4 g sqrt(P + B + g^2)!
        # CHECK cs2 = 1 / (deps/dP):
        # deps/dP = 3 - 2 g / sqrt(P + B + g^2)!
        # As g -> 0: eps -> 3P + 4B, deps/dP -> 3 (cs2 = 1/3)!
        # As g -> inf: sqrt(P+B+g^2) = g + (P+B)/(2g) - (P+B)^2/(8g^3) => eps -> 3P + 4B - 2(P+B) = P + 2B, deps/dP -> 1 (cs2 -> 1)!
        # At P = 0: eps_s = 4 B + 4 g^2 - 4 g sqrt(B + g^2) = 4 (sqrt(B + g^2) - g) * sqrt(B + g^2) ... wait:
        # 4B + 4g^2 - 4g sqrt(B+g^2) = 4 sqrt(B+g^2) (sqrt(B+g^2) - g) > 0 ALWAYS!
        # As g -> inf: eps_s -> 2 B! EXACT MATCH to Zhang & Mann (2021) Eq. (11) & Xie et al. (2506.22781)!!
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

    mu_0 = brentq(lambda m: eval_at_mud(m)[0], 250.0, 450.0, xtol=1e-10)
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
    """Exact Komoltsev & Kurkela (2022, 2111.05350 Table 1 & Eqs. 5-7) necessary & sufficient pQCD filter."""
    anchors = {1: (6.14, 2334.0), 2: (6.47, 3823.0), 4: (6.87, 4284.0)}
    mu_L, mu_H = mu_GeV * 1000.0, 2600.0
    if mu_L >= mu_H:
        return True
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


def make_2seg_cet_eos(cet_type, de1_MeV, cs2_1, P_mid_MeV, de2_MeV, cs2_2, name="2segH"):
    """Causal 2-segment EOS above Chiral EFT at n_L = 1.1 n_0 (Komoltsev & Kurkela 2111.05350 Table 1)."""
    a_list = _sly_crust_a()
    mu_L, n_L, P_L_MeV = (966.0, 0.176, 2.163) if cet_type == "soft" else (978.0, 0.176, 3.542)
    eps_L_MeV = mu_L * n_L - P_L_MeV
    rho_m = 1.0e14
    p_m_g = SLY_CRUST_K[3] * rho_m**SLY_CRUST_G[3]
    eps_m_g = (1.0 + a_list[3]) * rho_m + p_m_g / (SLY_CRUST_G[3] - 1.0)
    P_m_km2, eps_m_km2 = p_m_g * G_OVER_C2_KM2, eps_m_g * G_OVER_C2_KM2
    P_L_km2, eps_L_km2 = P_L_MeV * MEV_FM3_TO_KM2, eps_L_MeV * MEV_FM3_TO_KM2
    gamma_h = np.log(P_L_km2 / P_m_km2) / np.log(eps_L_km2 / eps_m_km2)

    def mk_c(K, G, a):
        def seg(P):
            pg = max(P / G_OVER_C2_KM2, 1e-40)
            rho = (pg / K)**(1.0 / G)
            eg = (1.0 + a) * rho + pg / (G - 1.0)
            return eg * G_OVER_C2_KM2, (eg + pg) / (G * pg)
        return seg
    segs = [mk_c(SLY_CRUST_K[i], SLY_CRUST_G[i], a_list[i]) for i in range(4)]
    p_brks = [0.0] + [SLY_CRUST_K[i] * (SLY_CRUST_RHO_HI[i]**SLY_CRUST_G[i]) * G_OVER_C2_KM2 for i in range(3)] + [P_m_km2]
    segs.append(lambda P: (eps_m_km2 * (P / P_m_km2)**(1.0 / gamma_h),
                           (eps_m_km2 * (P / P_m_km2)**(1.0 / gamma_h) / P) / gamma_h))
    p_brks.append(P_L_km2)

    eps1_0_MeV = eps_L_MeV + de1_MeV
    inv1, inv2 = 1.0 / cs2_1, 1.0 / cs2_2
    eps1_0_km2 = eps1_0_MeV * MEV_FM3_TO_KM2
    P_mid_km2 = P_mid_MeV * MEV_FM3_TO_KM2
    eps1_end_MeV = eps1_0_MeV + inv1 * (P_mid_MeV - P_L_MeV)
    eps2_0_MeV = eps1_end_MeV + de2_MeV
    eps2_0_km2 = eps2_0_MeV * MEV_FM3_TO_KM2
    segs.append(lambda P: (eps1_0_km2 + inv1 * (P - P_L_km2), inv1))
    segs.append(lambda P: (eps2_0_km2 + inv2 * (P - P_mid_km2), inv2))
    p_brks.extend([P_mid_km2, np.inf])

    def thermo(P_MeV):
        if P_MeV <= P_L_MeV:
            return mu_L, n_L
        p1 = min(P_MeV, P_mid_MeV)
        mu1 = mu_L * (1.0 + (1.0 + inv1) * (p1 - P_L_MeV) / (eps1_0_MeV + P_L_MeV))**(cs2_1 / (1.0 + cs2_1))
        if P_MeV <= P_mid_MeV:
            return mu1, (eps1_0_MeV + inv1 * (P_MeV - P_L_MeV) + P_MeV) / mu1
        mu2 = mu1 * (1.0 + (1.0 + inv2) * (P_MeV - P_mid_MeV) / (eps2_0_MeV + P_mid_MeV))**(cs2_2 / (1.0 + cs2_2))
        return mu2, (eps2_0_MeV + inv2 * (P_MeV - P_mid_MeV) + P_MeV) / mu2

    return PiecewiseEOS(segs, p_brks, eps_surf=0.0, name=name), thermo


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


# =============================================================================
# 3. GRAVITATIONAL-WAVE 5PN-7.5PN TIDAL PHASE & MATCHED-LAMBDA2 SNR
# =============================================================================
def et_d_psd(f):
    return 1e-50 * ((f / 10.0)**(-16.0) * 1e-4 + (f / 100.0)**(-2.0) + 0.25 + 0.25 * (f / 400.0)**2.0)


def aligo_psd(f):
    x = f / 245.4
    return 1e-48 * (x**(-4.14) - 5.0 * x**(-2.0) + 111.0 * (1.0 - x**2 + 0.5 * x**4) / (1.0 + 0.5 * x**2))


def gw_tidal_phase_HFB2020(f, M_tot_sun, Lam2, Sig2):
    """Exact equal-mass 5PN-7.5PN SPA tidal phase (Henry, Faye & Blanchet 2005.13367 Eq. 180)."""
    v = (np.pi * M_tot_sun * T_SUN_S * f)**(1.0 / 3.0)
    mu2, sig2 = Lam2 / 32.0, Sig2 / 32.0
    return -(117.0 / 2.0) * v**5 * (
        mu2
        + ((3115.0 / 1248.0) * mu2 + (370.0 / 117.0) * sig2) * v**2
        - np.pi * mu2 * v**3
        + ((29323235.0 / 3429216.0) * mu2 + (935380.0 / 66339.0) * sig2) * v**4
        - np.pi * ((2137.0 / 546.0) * mu2 + (592.0 / 117.0) * sig2) * v**5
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
    """
    EXACT PSD-independent lower bound on SNR for ANY noise curve S_n(f) > 0:
    1 - F <= 0.5 * theta_max^2, where theta_max = min_{a,b} max_{f in [f_min, f_max]} |dPsi(f) - a - b*f|.
    Thus rho >= sqrt(chi2_val) / theta_max for EVERY positive PSD S_n(f) > 0!
    """
    f = np.linspace(f_min, f_max, 5000)
    dpsi = (gw_tidal_phase_HFB2020(f, 2.0 * M_comp_sun, Lam, Sig2)
            - gw_tidal_phase_HFB2020(f, 2.0 * M_comp_sun, Lam, Sig1))
    u = (f - f_min) / (f_max - f_min)
    # Initial secant line + Chebyshev minimax refinement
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
# 4. SEQUENCE HELPERS & PARALLEL WORKERS
# =============================================================================
def find_M(eos, Mt, pc_lo=6.0, pc_hi=1500.0, include_static_mag=False):
    pcs = np.geomspace(pc_lo * MEV_FM3_TO_KM2, pc_hi * MEV_FM3_TO_KM2, 32)
    ms, vpcs = [], []
    for p in pcs:
        try:
            s = solve_star(eos, p, rtol=1e-8, atol=1e-10, r_max=35.0, max_step=0.4)
            ms.append(s["M_sun"])
            vpcs.append(p)
        except Exception:
            pass
    for i in range(len(ms) - 1):
        if ms[i] <= Mt <= ms[i + 1]:
            lp = brentq(lambda x: solve_star(eos, np.exp(x), rtol=1e-10, atol=1e-12)["M_sun"] - Mt,
                        np.log(vpcs[i]), np.log(vpcs[i + 1]), xtol=1e-11)
            return solve_star(eos, np.exp(lp), rtol=1e-10, atol=1e-12, include_static_mag=include_static_mag)
    return None


def interp_at_x(branches, x_key, x_val, y_key, y_sgn=1.0, log_x=False, pqcd_only=False, M_min=0.4):
    vals = []
    for br in branches:
        for i in range(len(br) - 1):
            s0, s1 = br[i], br[i + 1]
            if pqcd_only and not (s0.get("pqcd_ok", True) and s1.get("pqcd_ok", True)):
                continue
            if max(s0["M_sun"], s1["M_sun"]) < M_min:
                continue
            x0, x1 = abs(s0[x_key]), abs(s1[x_key])
            if (x0 <= x_val <= x1) or (x1 <= x_val <= x0):
                if abs(x1 - x0) < 1e-15:
                    continue
                frac = ((np.log(x_val) - np.log(x0)) / (np.log(x1) - np.log(x0))) if log_x else ((x_val - x0) / (x1 - x0))
                m_i = s0["M_sun"] + frac * (s1["M_sun"] - s0["M_sun"])
                if m_i >= M_min:
                    vals.append(y_sgn * (s0[y_key] + frac * (s1[y_key] - s0[y_key])))
    return vals


def _eval_H_worker(args):
    cet, de1, c1, Pm, de2, c2 = args
    name = f"H_{cet[0]}_d{int(de1)}_c{c1:.2f}_Pm{int(Pm)}_d2{int(de2)}_c2{c2:.2f}"
    eos, thermo = make_2seg_cet_eos(cet, de1, c1, Pm, de2, c2, name)
    if Pm < 4000.0 and de2 > 0.0:
        pcs = np.unique(np.concatenate([np.geomspace(5.0, max(Pm * 0.99, 6.0), 16),
                                        np.geomspace(Pm * 1.02, 2200.0, 38)])) * MEV_FM3_TO_KM2
    else:
        pcs = np.geomspace(4.0, 2200.0, 52) * MEV_FM3_TO_KM2
    raw = []
    for pc in pcs:
        try:
            s = solve_star(eos, pc, rtol=1e-8, atol=1e-10, r_max=30.0, max_step=0.45)
            mu_c, n_c = thermo(s["P_c_MeV_fm3"])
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
    Mmax_c = max(s["M_sun"] for br in branches for s in br)
    if Mmax_c < 2.0:
        return None
    Mmax_p = max((s["M_sun"] for br in branches for s in br if s["pqcd_ok"]), default=0.0)
    l14_primary = None
    br0 = branches[0]
    for i in range(len(br0) - 1):
        if br0[i]["M_sun"] <= 1.4 <= br0[i + 1]["M_sun"]:
            f = (1.4 - br0[i]["M_sun"]) / (br0[i + 1]["M_sun"] - br0[i]["M_sun"])
            l14_primary = float(np.exp(np.log(br0[i]["Lambda2"]) + f * (np.log(br0[i + 1]["Lambda2"]) - np.log(br0[i]["Lambda2"]))))
            break
    l14s = []
    for br in branches:
        for i in range(len(br) - 1):
            if br[i]["M_sun"] <= 1.4 <= br[i + 1]["M_sun"]:
                f = (1.4 - br[i]["M_sun"]) / (br[i + 1]["M_sun"] - br[i]["M_sun"])
                l14s.append(float(np.exp(np.log(br[i]["Lambda2"]) + f * (np.log(br[i + 1]["Lambda2"]) - np.log(br[i]["Lambda2"])))))
    return {"name": name, "Mmax_c": Mmax_c, "Mmax_p": Mmax_p,
            "Lam14_primary": l14_primary,
            "Lam14_min": min(l14s) if l14s else None, "branches": branches}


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
    for pc in np.geomspace(2.5, 2200.0, 58) * MEV_FM3_TO_KM2:
        try:
            s = solve_star(eos, pc, rtol=1e-8, atol=1e-10, r_max=30.0, max_step=0.4)
            if seq and s["M_sun"] < seq[-1]["M_sun"] and Mmax > 0.5:
                break
            seq.append(s)
            Mmax = max(Mmax, s["M_sun"])
        except Exception:
            pass
    if Mmax < 2.0 or len(seq) < 5:
        return None
    return {"name": eos.name, "kind": kind, "crust": crust_rho, "Mmax": Mmax, "branches": [seq]}


# =============================================================================
# MAIN VERIFICATION SUITE
# =============================================================================
if __name__ == "__main__":
    t0 = time.time()
    n_workers = min(32, os.cpu_count() or 1)
    print(f"PC-001019 Verification Suite (workers={n_workers})")
    print("=" * 80)

    # -------------------------------------------------------------------------
    # PART 0: SOLVER BENCHMARKS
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

    print(f"  Low-C incompressible limit: C={s_low['C']:.5f}, k2={s_low['k2']:.5f} (Newt 0.75), "
          f"-j2/C={-s_low['j2']/s_low['C']:.5f} (Newt 0.34286), Itilde={s_low['I_tilde']:.5f} (Newt 0.40)")
    print(f"  2601.21911 CZZ @ 1.4000 Msun: R={s_czz14['R_km']:.4f} km (ref 11.329), Lam2={s_czz14['Lambda2']:.2f} (ref 516.88)")
    print(f"  2601.21911 Coincidence @ 1.4957 Msun: CZZ Lam2={s_czz_c['Lambda2']:.2f}, I45={s_czz_c['I_45']:.4f} | "
          f"MIT(55.107) Lam2={s_mit_c['Lambda2']:.2f}, I45={s_mit_c['I_45']:.4f}")
    print(f"  0812.2163 SLy @ 1.4 Msun: R={s_sly14['R_km']:.4f} km (ref 11.71), @ 1.338 Msun: I45={s_sly1338['I_45']:.4f} (ref 1.287)")
    print(f"  Damour-Nagar vs Landry-Poisson irrotational j2 (SLy 1.4): {s_sly14['j2']:.7f} vs {s_sly14['j2_LP_irrot']:.7f}")

    assert abs(s_low["k2"] - 0.75) < 0.02 and abs(-s_low["j2"] / s_low["C"] - 12.0 / 35.0) < 0.01
    assert abs(s_low["I_tilde"] - 0.4) < 0.01
    assert abs(s_czz14["R_km"] - 11.329) < 0.01 and abs(s_czz14["Lambda2"] - 516.88) < 0.2
    assert abs(s_czz_c["Lambda2"] - s_mit_c["Lambda2"]) / s_czz_c["Lambda2"] < 2e-4
    assert abs(s_sly14["R_km"] - 11.71) < 0.02 and abs(s_sly1338["I_45"] - 1.287) < 0.005
    assert abs(s_sly14["j2"] - s_sly14["j2_LP_irrot"]) / abs(s_sly14["j2"]) < 2e-3

    # -------------------------------------------------------------------------
    # PART 1: EXACT REFUTATION OF FUKUSHIMA, MINAMIGUCHI & UJI (2511.02236)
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
            st = find_M(eos, Mt, include_static_mag=True)
            cns = C_NS_YY2017(st["Lambda2"])
            j_irr_ns = abs(48.0 * st["Sigma2"] * cns**5)
            j_sta_ns = 48.0 * st["Sigma2_static"] * cns**5
            stored[(nm, Mt)] = (st, j_irr_ns, j_sta_ns)
            if is_qs:
                qs_j2_ns_irr_max = max(qs_j2_ns_irr_max, j_irr_ns)
                qs_j2_ns_sta_max = max(qs_j2_ns_sta_max, j_sta_ns)
            print(f"  {nm:<16} {Mt:4.1f} | {st['R_km']:6.3f} {st['Lambda2']:6.1f} | {abs(st['j2']):8.5f} {j_irr_ns:11.5f} | {st['j2_static']:8.5f} {j_sta_ns:10.5f}")

    # Assert 1a: GW-only j2^NS fails identically for BOTH irrotational and static fluid!
    assert qs_j2_ns_irr_max < 0.032, f"Expected all QSs |j2^NS| < 0.032, got {qs_j2_ns_irr_max}"
    assert qs_j2_ns_sta_max < stored[("SLy (NS)", 1.4)][2], "Static-fluid j2^NS for all QSs lies below SLy(1.4)!"
    # Assert 1c: Collapse of (M, |j2|) gap under crusts and early hybrids!
    assert abs(stored[("MIT(57.5) drip", 1.4)][0]["j2"]) < 0.040
    assert abs(stored[("MIT(45) drip", 1.4)][0]["j2"]) < 0.037
    assert abs(stored[("Hyb(de=350)", 1.8)][0]["j2"]) > abs(stored[("MIT(57.5) drip", 1.8)][0]["j2"])
    print(f"  -> Max QS |j2_irr^NS| = {qs_j2_ns_irr_max:.5f} (< 0.040, and below SLy 1.8 = {stored[('SLy (NS)', 1.8)][1]:.5f})")
    print(f"  -> (M, |j2|) collapse: MIT(57.5)+drip(1.4)={abs(stored[('MIT(57.5) drip',1.4)][0]['j2']):.5f} < 0.040; "
          f"Hyb(de=350)(1.8)={abs(stored[('Hyb(de=350)',1.8)][0]['j2']):.5f} > MIT(57.5)+drip(1.8)={abs(stored[('MIT(57.5) drip',1.8)][0]['j2']):.5f}")

    # (1b) Exact Matched-Lambda2 vs Unmatched-Lambda2 Binary Inspiral SNR + PSD-Independent Bound!
    print("\n  (1b) Matched-Lambda2 vs Unmatched-Lambda2 Binary Inspiral SNR (1.4+1.4 Msun, HFB 2020 5PN-7.5PN):")
    # Unmatched benchmark: SLy vs MIT(57.5)
    s_m575_14 = stored[("MIT(57.5) bare", 1.4)][0]
    f_con_u = np.sqrt(2.0 * 1.4 * R_SUN_KM / (2.0 * s_m575_14["R_km"])**3) * (C_CGS / 1e5) / np.pi
    omf_u, rho_u_et, dpsi_u = compute_overlap_and_snr(1.4, s_sly14["Lambda2"], s_sly14["Sigma2"],
                                                      s_m575_14["Lambda2"], s_m575_14["Sigma2"], 10.0, f_con_u, et_d_psd, 4.719)
    print(f"  UNMATCHED SLy vs MIT(57.5): dLam={s_m575_14['Lambda2']-s_sly14['Lambda2']:+.1f}, max|dPsi|={dpsi_u:.3f} rad, "
          f"1-F(ET-D)={omf_u:.3e}, SNR(k=4,68%)={rho_u_et:.1f}")
    assert rho_u_et < 30.0

    for ns_nm, ns_eos in [("SLy", sly), ("APR4", ap4), ("H4", h4)]:
        s_ns = find_M(ns_eos, 1.4)
        B_m = brentq(lambda B: find_M(make_mit_bag_eos(B), 1.4)["Lambda2"] - s_ns["Lambda2"], 35.0, 90.0, xtol=1e-7)
        s_qs = find_M(make_mit_bag_eos(B_m), 1.4)
        f_con = np.sqrt(2.0 * 1.4 * R_SUN_KM / (2.0 * s_qs["R_km"])**3) * (C_CGS / 1e5) / np.pi
        dSig = abs(s_qs["Sigma2"] - s_ns["Sigma2"]) / abs(s_ns["Sigma2"]) * 100.0
        dj2 = (abs(s_qs["j2"]) / abs(s_ns["j2"]) - 1.0) * 100.0
        th_max, omf_ub, rho_lb = psd_independent_snr_lower_bound(1.4, s_ns["Lambda2"], s_ns["Sigma2"], s_qs["Sigma2"], 10.0, f_con, 4.719)
        omf_et, rho_et, dpsi_m = compute_overlap_and_snr(1.4, s_ns["Lambda2"], s_ns["Sigma2"], s_qs["Lambda2"], s_qs["Sigma2"], 10.0, f_con, et_d_psd, 4.719)
        _, rho_al, _ = compute_overlap_and_snr(1.4, s_ns["Lambda2"], s_ns["Sigma2"], s_qs["Lambda2"], s_qs["Sigma2"], 10.0, f_con, aligo_psd, 4.719)
        _, rho_w20, _ = compute_overlap_and_snr(1.4, s_ns["Lambda2"], s_ns["Sigma2"], s_qs["Lambda2"], s_qs["Sigma2"], 20.0, f_con, lambda f: np.ones_like(f), 4.719)
        _, rho_w100, _ = compute_overlap_and_snr(1.4, s_ns["Lambda2"], s_ns["Sigma2"], s_qs["Lambda2"], s_qs["Sigma2"], 100.0, f_con, lambda f: np.ones_like(f), 4.719)
        print(f"  MATCHED {ns_nm:4s} vs MIT(B={B_m:5.2f}) [Lam={s_ns['Lambda2']:5.1f}, f_con={f_con:.0f}Hz]: "
              f"dSig={dSig:.2f}% (dj2={dj2:+.1f}%), max|dPsi|={dpsi_m:.5f} rad")
        print(f"    PSD-indep lower bound: theta_max={th_max:.5f} rad, 1-F<={omf_ub:.2e}, rho(k=4,68%)>={rho_lb:6.0f} | "
              f"ET-D={rho_et:6.0f}, aLIGO={rho_al:7.0f}, W20={rho_w20:6.0f}, W100={rho_w100:6.0f}")
        assert rho_lb > 3500.0 and rho_et > 25000.0

    # -------------------------------------------------------------------------
    # PART 2: EXACT RELATIVISTIC ENVELOPE-ENTHALPY LAW & NUCLEAR ENTHALPY GAP
    # -------------------------------------------------------------------------
    print("\n[PART 2] Exact Relativistic Envelope-Enthalpy Identity & Nuclear Enthalpy Gap")
    # (2a) Direct numerical verification of the exact identity with +delta_env:
    #      1 - 2*C = exp(2*(h_b + delta_env)) * (1 - 2*C_b - 2*Delta_M/r_b)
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
    rhs_sch_plus = np.exp(2.0 * (h_b_sch + delta_sch)) * (1.0 - 2.0 * C_b_sch - 2.0 * dM_sch / r_b_sch)
    err_sch = abs(lhs_sch - rhs_sch_plus)
    print(f"  Exact identity check (analytic Schwarzschild C=0.20, r_b=0.7R): h_b={h_b_sch:.6f}, delta_env={delta_sch:.6f}, |LHS - RHS(+)| = {err_sch:.2e}")
    assert err_sch < 1e-12, f"Schwarzschild identity failed: err={err_sch}"

    # Test 2: Full-GR SLy4 (1.4 M_sun) nuclear envelope from n_L = 1.1 n_0 to surface R
    sly_pc14 = brentq(lambda lpc: solve_star(sly, np.exp(lpc), rtol=1e-10, atol=1e-12)["M_sun"] - 1.4,
                      np.log(40.0 * MEV_FM3_TO_KM2), np.log(250.0 * MEV_FM3_TO_KM2), xtol=1e-12)
    P_c_sly14 = float(np.exp(sly_pc14))
    M_sly14_km = s_sly14["M_km"]
    # Evaluate P_b of SLy4 at rho_L = 1.1 * 2.68e14 g/cm^3 (core segment 4 of Read2009 SLy)
    rho_L_sly = 1.1 * 2.68e14
    K1_sly = ((10.0**34.384) / (C_CGS**2)) / ((10.0**14.7)**3.005)
    P_b_sly = K1_sly * (rho_L_sly**3.005) * G_OVER_C2_KM2
    # Integrate TOV + exact h_env + delta_env across SLy4 from r0 to R, splitting at P_b_sly
    n_seg_s = len(sly.segments)
    seg0 = next(i for i in range(n_seg_s) if P_c_sly14 <= sly.p_breaks[i + 1] or i == n_seg_s - 1)
    ec_s, _ = sly.eval_segment(seg0, P_c_sly14)
    r0_s = 1e-4
    st_s = np.array([(4.0 * np.pi / 3.0) * ec_s * r0_s**3,
                     P_c_sly14 - (2.0 * np.pi / 3.0) * (ec_s + P_c_sly14) * (ec_s + 3.0 * P_c_sly14) * r0_s**2,
                     0.0, 0.0])  # [m, P, h_env_accum, delta_env_accum]
    r_s = r0_s
    r_b_sly, m_b_sly = None, None
    # Build ordered pressure stops including P_b_sly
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
        ev.terminal = True
        ev.direction = -1
        sol_e = solve_ivp(rhs_env, (r_s, 30.0), st_s, method='DOP853', events=ev, rtol=1e-11, atol=1e-13, max_step=0.1)
        r_s = float(sol_e.t_events[0][0])
        st_s = sol_e.y_events[0][0].copy()
        if abs(p_stop - P_b_sly) < 1e-30:
            r_b_sly, m_b_sly = r_s, float(st_s[0])
    C_sly_f = st_s[0] / r_s
    C_b_sly = m_b_sly / r_b_sly
    dM_sly = st_s[0] - m_b_sly
    h_b_sly, delta_sly = float(st_s[2]), float(st_s[3])
    lhs_sly = 1.0 - 2.0 * C_sly_f
    rhs_sly_plus = np.exp(2.0 * (h_b_sly + delta_sly)) * (1.0 - 2.0 * C_b_sly - 2.0 * dM_sly / r_b_sly)
    err_sly = abs(lhs_sly - rhs_sly_plus)
    print(f"  Exact identity check (full-GR SLy4 1.4 Msun, n<=1.1 n0): dM={dM_sly/R_SUN_KM:.4f} Msun, h_b={h_b_sly:.6f}, "
          f"delta_env={delta_sly:.6f}, |LHS - RHS(+)| = {err_sly:.2e}")
    assert err_sly < 1e-8, f"SLy4 envelope identity failed: err={err_sly}"

    h_drip_378 = compute_sly_crust_enthalpy(3.78358e11)
    h_drip_430 = compute_sly_crust_enthalpy(4.3e11)
    h_cet_soft = float(np.log(966.0 / 930.412))
    h_cet_stiff = float(np.log(978.0 / 930.412))
    _, h_05 = make_custom_nL_eos(0.50, 1.0)
    print(f"  SLy outer-crust enthalpy: h(3.784e11) = {h_drip_378:.6f}, h(4.3e11) = {h_drip_430:.6f}")
    print(f"  Chiral EFT (1.1 n0):      h_soft = {h_cet_soft:.6f} ({h_cet_soft/h_drip_430:.2f}x drip), "
          f"h_stiff = {h_cet_stiff:.6f} ({h_cet_stiff/h_drip_430:.2f}x drip)")
    print(f"  Crust-core (0.5 n0 SLy):  h(0.5 n0) = {h_05:.6f} ({h_05/h_drip_430:.2f}x drip)")
    assert h_cet_soft / h_drip_430 > 3.7 and h_05 / h_drip_430 > 2.4

    print(f"  {'M/Msun':>6} {'C_bare':>8} {'C_drip':>8} {'C_pred':>8} {'err(C)%':>8} {'dLam/Lam':>10} {'k2_d/k2_b':>10} {'(Cd/Cb)^5':>10} {'It_d/It_b':>10} {'(Cd/Cb)^2':>10}")
    for Mt in (0.40, 0.77, 1.00, 1.40, 1.80, 1.95):
        sb = find_M(mit575, Mt)
        sd = find_M(mit575_d, Mt)
        c_pred = 0.5 * (1.0 - np.exp(2.0 * h_drip_430) * (1.0 - 2.0 * sb["C"]))
        err_c = (c_pred - sd["C"]) / sd["C"] * 100.0
        dlam = abs(sd["Lambda2"] - sb["Lambda2"]) / sb["Lambda2"]
        rk2, rc5 = sd["k2"] / sb["k2"], (sd["C"] / sb["C"])**5
        rit, rc2 = sd["I_tilde"] / sb["I_tilde"], (sd["C"] / sb["C"])**2
        print(f"  {Mt:6.2f} {sb['C']:8.5f} {sd['C']:8.5f} {c_pred:8.5f} {err_c:+8.4f} {dlam:10.2e} {rk2:10.5f} {rc5:10.5f} {rit:10.5f} {rc2:10.5f}")
        assert abs(err_c) < (0.25 if Mt < 1.0 else 0.12)
        assert abs(rk2 - rc5) < 1e-4 and abs(rit - rc2) < 1e-4

    # -------------------------------------------------------------------------
    # PART 3: MODEL-INDEPENDENT CLASS-H CEILINGS VS CLASS-S FLOORS
    # -------------------------------------------------------------------------
    print("\n[PART 3] Model-Independent Causal + Chiral-EFT + pQCD Class-H Ceilings vs Class-S Floors")
    # Comprehensive Class-H grid: 1-seg (de1=0..500, cs2=0.33..1.0), 2-seg (soft-stiff & strong-transition hybrids & twins)
    grid_H = []
    for cet in ("soft", "stiff"):
        for de1 in (0.0, 50.0, 100.0, 200.0, 350.0, 450.0):
            for c1 in (0.333333, 0.50, 0.75, 1.0):
                grid_H.append((cet, de1, c1, 5000.0, 0.0, c1))
    # 2-seg extremizers (soft-then-stiff for low-C & Tier-1a GW170817, plus strong twin-star transitions!)
    for c1 in (0.20, 0.30, 0.45, 0.65, 1.0):
        for Pm in (10.0, 25.0, 50.0, 100.0):
            for de2 in (0.0, 150.0, 450.0, 850.0, 1200.0):
                for c2 in (0.50, 0.85, 1.0):
                    if de2 >= 450.0 and c1 < 0.45:
                        continue
                    grid_H.append(("soft", 0.0, c1, Pm, de2, c2))
    # Extra de1 + 2-seg for Tier-1a Lam14 <= 720
    for de1 in (30.0, 60.0, 100.0, 150.0):
        for c1 in (0.25, 0.40, 0.65, 1.0):
            for Pm in (20.0, 60.0, 5000.0):
                grid_H.append(("soft", de1, c1, Pm, 0.0, 1.0))
    grid_H = list(set(grid_H))

    # Class-S grid (MIT, Interacting/CFL g>=0, Linear cs2>=1/3, Exact Massive ms=95 & 150 MeV; bare & maximal drip crust!)
    grid_S = []
    for cr in (0.0, 4.3e11):
        for B in (40.0, 50.0, 57.5, 70.0, 85.0):
            for g in (0.0, 0.4, 1.5, 5.0):
                grid_S.append(("intbag", B, g, cr))
        for es in (150.0, 210.0, 270.0, 340.0):
            for c2 in (1.0 / 3.0, 0.55, 0.80, 1.0):
                grid_S.append(("linear", es, c2, cr))
        for B, ms in ((52.0, 95.0), (45.0, 150.0)):
            grid_S.append(("msqm", B, ms, cr))

    with Pool(n_workers) as pool:
        res_H = [r for r in pool.map(_eval_H_worker, grid_H) if r is not None]
        res_S = [r for r in pool.map(_eval_S_worker, grid_S) if r is not None]

    # Add all 13 Read et al. (2009) published nuclear/hyperon/hybrid EOSs (for direct comparison)
    read_H = []
    for nm, lp1, g1, g2, g3 in READ2009_EOSS:
        er = make_read2009_eos(lp1, g1, g2, g3, nm)
        seq, mm = [], 0.0
        for p in np.geomspace(5.0, 1200.0, 55) * MEV_FM3_TO_KM2:
            try:
                s = solve_star(er, p, rtol=1e-8, atol=1e-10, r_max=30.0, max_step=0.4)
                if seq and s["M_sun"] < seq[-1]["M_sun"] and mm > 0.5:
                    break
                seq.append(s)
                mm = max(mm, s["M_sun"])
            except Exception:
                pass
        read_H.append({"name": nm, "branches": [seq]})

    H_T0 = [r for r in res_H if r["Mmax_p"] >= 2.0]
    H_720 = [r for r in H_T0 if r["Lam14_primary"] is not None and r["Lam14_primary"] <= 720.0]
    H_720_twin = [r for r in H_T0 if r["Lam14_min"] is not None and r["Lam14_min"] <= 720.0]
    S_bare = [r for r in res_S if r["crust"] == 0.0]
    S_drip = [r for r in res_S if r["crust"] > 0.0]
    print(f"  Class-H scanned: {len(grid_H)} -> Tier-0(pQCD, M>=2.0, incl. twins): {len(H_T0)}, "
          f"Tier-1a(primary Lam1.4<=720): {len(H_720)}, (any-branch Lam1.4<=720): {len(H_720_twin)}")
    print(f"  Class-S scanned: {len(grid_S)} -> bare: {len(S_bare)}, maximal drip-crusted: {len(S_drip)}")

    def ext_H(lst, xk, xv, yk, sgn=1.0, lx=False, pqcd_only=True):
        best = -1e9
        for r in lst:
            vs = interp_at_x(r["branches"], xk, xv, yk, sgn, log_x=lx, pqcd_only=pqcd_only)
            if vs and max(vs) > best:
                best = max(vs)
        return best if best > -1e8 else np.nan

    def ext_S(lst, xk, xv, yk, sgn=1.0, lx=False):
        best = 1e9
        for r in lst:
            vs = interp_at_x(r["branches"], xk, xv, yk, sgn, log_x=lx, pqcd_only=False)
            if vs and min(vs) < best:
                best = min(vs)
        return best if best < 1e8 else np.nan

    # Fixed-C tables
    for obs, lbl, sgn in (("k2", "k2(C)", 1.0), ("j2", "|j2|(C)", -1.0), ("I_tilde", "I/(MR^2)(C)", 1.0)):
        print(f"\n  --- Unbinned {lbl} at Fixed Compactness C ---")
        print(f"  {'C':>5} | {'Read09':>8} {'H_T0':>8} {'H_720':>8} | {'S_drip':>8} {'S_bare':>8} | {'Gap(dr-T0)':>10} {'Gap(dr-720)':>11} {'Gap(ba-T0)':>10}")
        for c in (0.08, 0.10, 0.12, 0.14, 0.16, 0.18, 0.20, 0.22, 0.24):
            hr = ext_H(read_H, "C", c, obs, sgn, pqcd_only=False)
            h0 = ext_H(H_T0, "C", c, obs, sgn, pqcd_only=True)
            h7 = ext_H(H_720, "C", c, obs, sgn, pqcd_only=True)
            sd = ext_S(S_drip, "C", c, obs, sgn)
            sb = ext_S(S_bare, "C", c, obs, sgn)
            g0, g7, gb = (sd / h0 - 1) * 100, (sd / h7 - 1) * 100, (sb / h0 - 1) * 100
            print(f"  {c:5.2f} | {hr:8.5f} {h0:8.5f} {h7:8.5f} | {sd:8.5f} {sb:8.5f} | {g0:+9.1f}% {g7:+10.1f}% {gb:+9.1f}%")
            assert hr < h0 * 1.001, f"Read09 exceeded H_T0 at C={c}!"
            if c <= 0.22:
                assert sd > h0, f"Expected strict separation for {lbl} at C={c}: S_drip={sd} vs H_T0={h0}"

    # Fixed-X compactness ceilings + verified analytic polynomial fits!
    for xk, xlbl, xvals, deg, fit_lo, fit_hi in (
        ("Lambda2", "Lambda2", (50.0, 100.0, 200.0, 300.0, 500.0, 720.0, 1000.0, 2000.0, 5000.0), 4, 40.0, 10000.0),
        ("I_bar",   "I_bar",   (8.0, 10.0, 12.0, 15.0, 20.0, 30.0, 50.0),                        4, 6.5,  50.0),
        ("Sigma2",  "|Sigma2|",(1.0, 2.0, 3.0, 5.0, 10.0, 20.0, 50.0),                           4, 0.7,  50.0),
    ):
        print(f"\n  --- Model-Independent Numerical Compactness Ceiling C_max^H({xlbl}) vs Class-S Floor C_min^S({xlbl}) ---")
        print(f"  {xlbl:>8} | {'C_H(T0)':>8} {'C_H(720)':>8} | {'C_S(drip)':>9} {'C_S(bare)':>9} | {'dR/R(dr-T0)':>11} {'dR/R(dr-720)':>12} {'dR/R(ba-720)':>12}")
        for xv in xvals:
            h0 = ext_H(H_T0, xk, xv, "C", lx=True, pqcd_only=True)
            h7 = ext_H(H_720, xk, xv, "C", lx=True, pqcd_only=True)
            sd = ext_S(S_drip, xk, xv, "C", lx=True)
            sb = ext_S(S_bare, xk, xv, "C", lx=True)
            dr0, dr7, drb = (1 - h0 / sd) * 100, (1 - h7 / sd) * 100, (1 - h7 / sb) * 100
            print(f"  {xv:8.1f} | {h0:8.5f} {h7:8.5f} | {sd:9.5f} {sb:9.5f} | {dr0:+10.2f}% {dr7:+11.2f}% {drb:+11.2f}%")
            if (xk == "Lambda2" and xv >= 100.0) or (xk == "I_bar" and xv >= 10.0) or (xk == "Sigma2" and xv >= 2.0):
                assert sd > h0, f"Expected C_S(drip) > C_H(T0) at {xlbl}={xv}"
        # Analytic fits (degree 3 or 4 in ln X) for both Tier-0 and Tier-1a!
        xgrid = np.geomspace(fit_lo, fit_hi, 45)
        for tlbl, tlst in (("Tier-0", H_T0), ("Tier-1a", H_720)):
            ygrid = np.array([ext_H(tlst, xk, x, "C", lx=True, pqcd_only=True) for x in xgrid])
            coeffs = np.polyfit(np.log(xgrid), ygrid, deg)
            rel_err = float(np.max(np.abs(np.polyval(coeffs, np.log(xgrid)) - ygrid) / ygrid) * 100.0)
            c_str = " ".join(f"{c:+.6e}*x^{deg-i}" for i, c in enumerate(coeffs))
            print(f"    Fit {tlbl:7s} C_max^H({xlbl}, x=ln X): {c_str}  (max err = {rel_err:.3f}%)")
            assert rel_err < 0.50

    # Sensitivity to Chiral-EFT breakdown density n_L in {0.5, 0.8, 1.0, 1.1, 1.5, 2.0} n_0
    print("\n  --- Sensitivity of Causal Class-H Ceiling to Chiral-EFT Breakdown Density n_L / n_0 ---")
    print(f"  {'n_L/n_0':>7} {'h(n_L)':>8} | {'k2(0.12)':>8} {'k2(0.16)':>8} {'k2(0.20)':>8} | {'C(L=1000)':>9} {'C(L=500)':>9} {'C(L=300)':>9} {'C(Ib=15)':>9}")
    seq_mit_d = [solve_star(mit575_d, p, rtol=1e-9, atol=1e-11) for p in np.geomspace(3.0, 700.0, 65) * MEV_FM3_TO_KM2]
    for nL in (0.50, 0.80, 1.00, 1.10, 1.50, 2.00):
        en, hL = make_custom_nL_eos(nL, 1.0)
        sn = [solve_star(en, p, rtol=1e-8, atol=1e-10) for p in np.geomspace(3.0, 350.0, 60) * MEV_FM3_TO_KM2]
        k12 = max(interp_at_x([sn], "C", 0.12, "k2"))
        k16 = max(interp_at_x([sn], "C", 0.16, "k2"))
        k20 = max(interp_at_x([sn], "C", 0.20, "k2"))
        c1000 = max(interp_at_x([sn], "Lambda2", 1000.0, "C", log_x=True))
        c500 = max(interp_at_x([sn], "Lambda2", 500.0, "C", log_x=True))
        c300 = max(interp_at_x([sn], "Lambda2", 300.0, "C", log_x=True))
        ci15 = max(interp_at_x([sn], "I_bar", 15.0, "C", log_x=True))
        print(f"  {nL:7.2f} {hL:8.5f} | {k12:8.5f} {k16:8.5f} {k20:8.5f} | {c1000:9.5f} {c500:9.5f} {c300:9.5f} {ci15:9.5f}")
        if nL == 0.50:
            # Verify MIT(57.5)+drip STILL exceeds even the crust-core 0.5 n_0 causal ceiling!
            assert min(interp_at_x([seq_mit_d], "C", 0.16, "k2")) > k16
            assert min(interp_at_x([seq_mit_d], "Lambda2", 500.0, "C", log_x=True)) > c500

    # Domain-of-validity stress test: Exotic two-phase soft-outer-layer self-bound quark star + drip crust
    es0 = 160.0 * MEV_FM3_TO_KM2
    pt_qq = 15.0 * MEV_FM3_TO_KM2
    de_qq = 120.0 * MEV_FM3_TO_KM2
    e_in0 = es0 + pt_qq / 0.15 + de_qq
    eos_2ph_core = PiecewiseEOS([lambda P: (es0 + P / 0.15, 1.0 / 0.15),
                                 lambda P: (e_in0 + (P - pt_qq) / 1.0, 1.0)],
                                [0.0, pt_qq, np.inf], eps_surf=es0, name="2ph_soft_QS")
    eos_2ph_d = make_crusted_strange_star_eos(eos_2ph_core, 4.3e11)
    s_2ph_14 = find_M(eos_2ph_d, 1.4)
    h0_at_2ph = ext_H(H_T0, "Lambda2", s_2ph_14["Lambda2"], "C", lx=True, pqcd_only=True)
    print(f"\n  --- Domain-of-Validity Caveat (Exotic 2-phase soft-outer-layer QS + drip crust @ 1.4 Msun) ---")
    print(f"  2ph_QS(cs2_out=0.15, de_qq=120, cs2_in=1.0)+drip: R={s_2ph_14['R_km']:.3f} km, C={s_2ph_14['C']:.5f}, "
          f"Lam2={s_2ph_14['Lambda2']:.1f} vs C_max^H(T0)={h0_at_2ph:.5f} (dipped below ceiling!)")
    assert s_2ph_14["C"] < h0_at_2ph  # Explicitly verifies one-sidedness of the criterion!

    # -------------------------------------------------------------------------
    # PART 4: ASTROPHYSICAL DATA CONFRONTATION, SUBSOLAR THRESHOLD & ABUNDANCE
    # -------------------------------------------------------------------------
    print("\n[PART 4] Direct Astrophysical Confrontation, Subsolar R_min(M), PSR J0737-3039A & Abundance")

    # (4a) Subsolar & Twin-Star R_min^H(M) vs Causal Class-S R_min^S(M)
    def max_M_sb(es):
        e = make_linear_selfbound_eos(es, 1.0)
        return max(solve_star(e, p, rtol=1e-8)["M_sun"] for p in np.geomspace(80.0, 2000.0, 30) * MEV_FM3_TO_KM2)
    es_max_S = brentq(lambda es: max_M_sb(es) - 2.0, 500.0, 750.0, xtol=0.1)
    eos_Sc_b = make_linear_selfbound_eos(es_max_S, 1.0)
    eos_Sc_d = make_crusted_strange_star_eos(eos_Sc_b, 4.3e11)
    def safe_seq(eos_obj, p_lo, p_hi, n_pts=70):
        out_s = []
        for p in np.geomspace(p_lo, p_hi, n_pts) * MEV_FM3_TO_KM2:
            try:
                out_s.append(solve_star(eos_obj, p, rtol=1e-9, atol=1e-11, r_max=60.0))
            except Exception:
                pass
        return out_s

    seq_Sc_b = safe_seq(eos_Sc_b, 3.0, 1500.0, 70)
    seq_Sc_d = safe_seq(eos_Sc_d, 10.0, 1500.0, 70)
    seq_Mb = safe_seq(mit575, 1.0, 900.0, 70)
    eos_h450, _ = make_2seg_cet_eos("soft", 450.0, 1.0, 5000.0, 0.0, 1.0)
    seq_h450 = safe_seq(eos_h450, 12.0, 1100.0, 75)

    print(f"  Maximally stiff causal Class-S (cs2=1, Mmax=2.0 Msun): eps_s,max = {es_max_S:.2f} MeV/fm^3")
    print(f"  {'M/Msun':>6} | {'R_min^H(T0)':>11} {'R_min^H(1br)':>12} | {'S_caus(b)':>9} {'S_caus(d)':>9} {'MIT57.5(b)':>10} {'MIT57.5(d)':>10}")
    for Mt in (0.20, 0.30, 0.40, 0.50, 0.77, 1.00, 1.21, 1.40, 1.80):
        r_h_all = min([min(interp_at_x(r["branches"], "M_sun", Mt, "R_km", pqcd_only=True, M_min=0.05))
                       for r in H_T0 if interp_at_x(r["branches"], "M_sun", Mt, "R_km", pqcd_only=True, M_min=0.05)], default=np.nan)
        r_1b = min(interp_at_x([seq_h450], "M_sun", Mt, "R_km", M_min=0.05), default=np.nan)
        r_h_min = np.nanmin([r_h_all, r_1b])
        rsb = min(interp_at_x([seq_Sc_b], "M_sun", Mt, "R_km", M_min=0.02), default=np.nan)
        rsd = min(interp_at_x([seq_Sc_d], "M_sun", Mt, "R_km", M_min=0.02), default=np.nan)
        rmb = min(interp_at_x([seq_Mb], "M_sun", Mt, "R_km", M_min=0.02), default=np.nan)
        rmd = min(interp_at_x([seq_mit_d], "M_sun", Mt, "R_km", M_min=0.02), default=np.nan)
        print(f"  {Mt:6.2f} | {r_h_min:11.3f} {r_1b:12.3f} | {rsb:9.3f} {rsd:9.3f} {rmb:10.3f} {rmd:10.3f}")
        if Mt == 0.40:
            assert r_h_min > 7.55 and rmb < r_h_min
        if Mt == 0.77:
            assert r_h_min < 8.10  # HESS J1731-347 (10.4 km) is far above R_min^H(0.77)!
        if Mt == 1.21:
            assert rsb > 7.70 and rsd > 7.90  # Single-phase causal QS cannot reach XTE J1814-338 (7.0 +- 0.4 km)!

    # (4b) PSR J0737-3039A (M = 1.338185 M_sun) & GW170817 + NICER
    M_dp = 1.338185
    M_dp_km = M_dp * R_SUN_KM
    print(f"\n  --- PSR J0737-3039A (M = {M_dp:.6f} Msun): Model-Independent R_min^H(I) ---")
    print(f"  {'Model':<20} | {'R(km)':>6} {'I_45':>6} {'I_bar':>6} | {'R_min^H(T0)':>11} {'R_min^H(720)':>12} | {'dR/R(T0)':>8} {'dR/R(720)':>9}")
    for nm, eos in (
        ("SLy (NS)", sly), ("APR4 (NS)", ap4),
        ("MIT(57.5) bare", mit575), ("MIT(57.5) drip", mit575_d),
        ("MIT(45.0) bare", make_mit_bag_eos(45.0)), ("MIT(45.0) drip", mit45_d),
        ("IntBag(57.5,g=1) b", make_interacting_bag_eos(57.5, 1.0)),
        ("IntBag(57.5,g=1) d", make_crusted_strange_star_eos(make_interacting_bag_eos(57.5, 1.0), 4.3e11)),
    ):
        st = find_M(eos, M_dp)
        r0 = M_dp_km / ext_H(H_T0, "I_bar", st["I_bar"], "C", lx=True)
        r7 = M_dp_km / ext_H(H_720, "I_bar", st["I_bar"], "C", lx=True)
        print(f"  {nm:<20} | {st['R_km']:6.3f} {st['I_45']:6.4f} {st['I_bar']:6.2f} | {r0:11.3f} {r7:12.3f} | {(1-st['R_km']/r0)*100:+7.2f}% {(1-st['R_km']/r7)*100:+8.2f}%")

    # Sensitivity slopes & leverage ratio
    slope_I = abs(np.log(ext_H(H_T0, "I_bar", 14.0, "C", lx=True) / ext_H(H_T0, "I_bar", 12.0, "C", lx=True)) / np.log(14.0 / 12.0))
    slope_L = abs(np.log(ext_H(H_T0, "Lambda2", 500.0, "C", lx=True) / ext_H(H_T0, "Lambda2", 300.0, "C", lx=True)) / np.log(500.0 / 300.0))
    print(f"\n  Sensitivity slopes: |d ln C_max^H / d ln I_bar| = {slope_I:.4f}, |d ln C_max^H / d ln Lam2| = {slope_L:.4f} (leverage ratio = {slope_I/slope_L:.2f}x)")
    assert 3.5 < slope_I / slope_L < 4.2

    # (4c) GW170817 + NICER 1.4 M_sun R_min^H(1.4, Lambda2)
    M14_km = 1.4 * R_SUN_KM
    print("\n  --- GW170817 + NICER at 1.4 Msun: Model-Independent R_min^H(1.4 Msun, Lambda2) ---")
    for Lam in (190.0, 300.0, 580.0, 720.0, 1000.0):
        rh0 = M14_km / ext_H(H_T0, "Lambda2", Lam, "C", lx=True)
        rh7 = M14_km / ext_H(H_720, "Lambda2", Lam, "C", lx=True)
        rsb = M14_km / min(interp_at_x([seq_Mb], "Lambda2", Lam, "C", log_x=True))
        rsd = M14_km / min(interp_at_x([seq_mit_d], "Lambda2", Lam, "C", log_x=True))
        print(f"  Lam={Lam:6.1f}: R_min^H(T0)={rh0:6.3f} km, R_min^H(720)={rh7:6.3f} km | R_MIT(bare)={rsb:6.3f} km (dR={rh0-rsb:+.3f}), R_MIT(drip)={rsd:6.3f} km (dR={rh0-rsd:+.3f})")

    # (4d) Exact Binomial Population Abundance Upper Bound f_SS < min(1, (1 - 0.05^(1/N)) / p_det) under null detection
    print("\n  --- Exact Binomial Population Abundance 95% CL Upper Bounds f_SS < (1 - 0.05^(1/N)) / p_det ---")
    for tag, N, sig_R, sig_L, D_min, z_th in (
        ("Current NICER+GW170817 (N=3, 8% R, 50% Lam, bare)",   3, 0.08, 0.50, 0.075, 2.5),
        ("Next-gen (N=20, 2% R, 10% Lam, bare vs T0)",        20, 0.02, 0.10, 0.075, 2.5),
        ("Next-gen (N=20, 2% R, 10% Lam, bare vs T1a)",       20, 0.02, 0.10, 0.095, 2.5),
        ("Next-gen (N=50, 2% R, 10% Lam, bare vs T1a)",       50, 0.02, 0.10, 0.095, 2.5),
        ("Next-gen (N=50, 1% R,  5% Lam, drip vs T1a)",       50, 0.01, 0.05, 0.055, 2.5),
    ):
        sig_D = np.hypot(sig_R, slope_L * sig_L)
        p_det = float(norm.cdf((D_min - z_th * sig_D) / sig_D))
        f_ub = min(1.0, (1.0 - 0.05**(1.0 / N)) / p_det) if p_det > 1e-9 else 1.0
        z_stack = np.sqrt(N) * (D_min / sig_D)
        print(f"  {tag:<52}: sig_D={sig_D*100:5.2f}%, p_det={p_det:.3f} -> f_SS(95%) < {f_ub*100:5.1f}% | stack Z={z_stack:4.1f} sigma")

    print("\n" + "=" * 80)
    print(f"ALL ASSERTIONS PASSED SUCCESSFULLY in {time.time() - t0:.1f}s!")
