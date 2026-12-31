#!/usr/bin/env python3
"""
Verification script for Physics Commons problem PC-001764 (PC-1764, Revision of #12737):
"Transition from electron to negative-ion sheaths at positive bias"

Reproduces all analytical, numerical, and nonlinear 1D-1V Vlasov-Poisson results
reported in SOLUTION.md using only Python standard library, numpy, and scipy.
No network access. Target runtime < 150 s (< 5 min). Exits 0 if all checks pass.

Key revision fixes verified explicitly:
  - Module 1: Single consistent Bohm-flux global current-balance model (no ad-hoc
    tanh flux blending) so alpha_flip identically satisfies (A_E/A_W)_max(alpha; phi_E) = A_E/A_W,
    plus exact full-ion-sheath limit alpha_ion_max and transition window.
  - Module 4: Exact Briggs-Bers pinch-point verification of absolute instability for
    counterstreaming (+/-) ion beams.
  - Module 5B: Self-consistent kinetic open-boundary 1D-1V Vlasov-Poisson transition layer
    comparing full kinetic evolution (zero free K_IEF) vs exact laminar steady state
    under IDENTICAL boundary conditions (2 stable controls + Bohm + DL counterstreaming).
  - Module 6B: 1D fluid counterstreaming transition layer in physical (lambda_D+, omega_p+)
    units using the kinetic friction rates extracted directly from Module 5B (zero free
    tuning) vs R_IEF = 0 under IDENTICAL boundary conditions.
  - Module 6C: Direct Vlasov-BGK check showing charge-exchange Joule heating (T_s = T_0 + m_s V_s^2)
    stabilizes homogeneous mobility-limited flows (justifying withdrawal of previous 6C).
"""

import time
import warnings
import numpy as np
from scipy.special import wofz, lambertw, erfcx
from scipy.optimize import brentq, root, minimize_scalar
from scipy.integrate import solve_ivp
from scipy.linalg import solve_banded

# Physical constants (CODATA SI)
E_CHARGE = 1.602176634e-19
EPS0 = 8.8541878128e-12
M_E = 9.1093837015e-31
AMU = 1.66053906660e-27

GASES = {
    "O2 (O2+/O-)":     {"m_p": 32.0 * AMU, "m_m": 16.0 * AMU},
    "H2 (H2+/H-)":     {"m_p":  2.0 * AMU, "m_m":  1.0 * AMU},
    "SF6 (SF5+/SF6-)": {"m_p": 127.0 * AMU, "m_m": 146.0 * AMU},
    "SF6 (SF5+/F-)":   {"m_p": 127.0 * AMU, "m_m":  19.0 * AMU},
    "Sym (32u/32u)":   {"m_p": 32.0 * AMU, "m_m":  32.0 * AMU},
}


# ============================================================================
# Safe Plasma Dispersion Function Helpers (zero overflow warnings)
# ============================================================================
def Z_safe(xi):
    """Fried-Conte plasma dispersion function Z(xi) = i*sqrt(pi)*wofz(xi), overflow-safe."""
    if not np.isfinite(xi):
        return np.nan + 1j * np.nan
    if np.imag(xi) < -20.0:
        return np.nan + 1j * np.nan
    w = wofz(xi)
    if not np.isfinite(w):
        return np.nan + 1j * np.nan
    return 1j * np.sqrt(np.pi) * w


def Zp_safe(xi):
    """Derivative Z'(xi) = -2*(1 + xi*Z(xi)), overflow-safe."""
    z = Z_safe(xi)
    if not np.isfinite(z):
        return np.nan + 1j * np.nan
    return -2.0 * (1.0 + xi * z)


def solve_M_lw(Z):
    """Solve y^2 - 2 ln(y) = Z (y >= 1) via Lambert W_{-1} + asymptotic Newton."""
    Z = np.asarray(Z, dtype=float)
    out = np.empty_like(Z)
    small = Z < 500.0
    if np.any(small):
        out[small] = np.sqrt(-np.real(lambertw(-np.exp(-Z[small]), k=-1)))
    if np.any(~small):
        zl = Z[~small]
        y = np.sqrt(zl + np.log(zl))
        for _ in range(4):
            y = y - (y**2 - 2.0 * np.log(y) - zl) / (2.0 * y - 2.0 / y)
        out[~small] = y
    return out


# ============================================================================
# MODULE 1: Single Consistent Bohm-Flux Global Current Balance & Area Criterion
# ============================================================================
def wall_positive_bohm(alpha, gamma_m, tau=1.0):
    """Braithwaite-Allen / Sheridan positive-ion presheath drop & wall Bohm flux.

    Selects the physical branch by consistently maximizing the returned warm-ion
    Bohm flux flux_warm = n_ps * u_{B+}, ensuring continuity of Gamma_{+,W}^B(alpha)
    across the Braithwaite-Allen/Sheridan bifurcation alpha_BA.
    """
    def f_sh(eta):
        a_s = alpha * np.exp(-(gamma_m - 1.0) * eta)
        return eta - 0.5 * (1.0 + a_s) / (1.0 + gamma_m * a_s)

    etas = np.linspace(0.5 / gamma_m * 0.99, 0.5001, 600)
    a_s_arr = alpha * np.exp(-(gamma_m - 1.0) * etas)
    vals = etas - 0.5 * (1.0 + a_s_arr) / (1.0 + gamma_m * a_s_arr)
    idx = np.where(vals[:-1] * vals[1:] <= 0.0)[0]
    roots = [brentq(f_sh, etas[i], etas[i + 1], xtol=1e-13) for i in idx]

    best = None
    for eta_s in roots:
        a_s = alpha * np.exp(-(gamma_m - 1.0) * eta_s)
        n_ps = np.exp(-eta_s) + alpha * np.exp(-gamma_m * eta_s)
        u_B_cold = np.sqrt((1.0 + a_s) / (1.0 + gamma_m * a_s))
        u_B_warm = np.sqrt(tau / gamma_m + (1.0 + a_s) / (1.0 + gamma_m * a_s))
        cand = {
            "eta_s": eta_s, "alpha_s": a_s, "n_ps": n_ps,
            "u_B_cold": u_B_cold, "u_B_warm": u_B_warm,
            "flux_cold": n_ps * u_B_cold, "flux_warm": n_ps * u_B_warm,
            "n_roots": len(roots),
        }
        if best is None or cand["flux_warm"] > best["flux_warm"]:
            best = cand
    return best


def find_alpha_BA(gamma_m, tau=1.0, warm=True):
    """Exact Braithwaite-Allen / Sheridan maximum-flux bifurcation electronegativity."""
    def branch_diff(alpha):
        def f_sh(eta):
            a_s = alpha * np.exp(-(gamma_m - 1.0) * eta)
            return eta - 0.5 * (1.0 + a_s) / (1.0 + gamma_m * a_s)
        etas = np.linspace(0.5 / gamma_m * 0.99, 0.5001, 400)
        a_s_arr = alpha * np.exp(-(gamma_m - 1.0) * etas)
        vals = etas - 0.5 * (1.0 + a_s_arr) / (1.0 + gamma_m * a_s_arr)
        idx = np.where(vals[:-1] * vals[1:] <= 0.0)[0]
        roots = [brentq(f_sh, etas[i], etas[i + 1], xtol=1e-13) for i in idx]
        if len(roots) < 3:
            return -1.0 if roots[0] > 0.25 else +1.0
        e_lo, e_hi = roots[0], roots[-1]
        t_term = (tau / gamma_m) if warm else 0.0
        def flx(e):
            a_s = alpha * np.exp(-(gamma_m - 1.0) * e)
            return (np.exp(-e) + alpha * np.exp(-gamma_m * e)) * np.sqrt(t_term + (1.0 + a_s) / (1.0 + gamma_m * a_s))
        return flx(e_lo) - flx(e_hi)

    return brentq(branch_diff, 0.5, 20.0, xtol=1e-10)


def species_fluxes_bohm(alpha, m_p, m_m, gamma_m=40.0, tau=1.0):
    """
    Single consistent Bohm-flux closure (generalizing Baalrud et al. 2020, Sec. 2.1):
      - Positive-ion sheath Bohm flux: Gp_B = (e^{-eta_s} + alpha e^{-gamma_- eta_s}) * u_{B+}
      - Negative-sheath Bohm fluxes:   Ge_B = e^{-1/2} sqrt(mu_p (1 + 1/gamma_+))
                                       Gm_B = e^{-1/2} alpha sqrt(M_r (1 + tau) / gamma_-)
      - Retarded Maxwellian prefactors: Ge_th = sqrt(mu_p / (2 pi)), Gm_th = alpha sqrt(M_r / (2 pi gamma_-))
    All normalized to n_{e0} * sqrt(T_e / m_+).
    """
    wp = wall_positive_bohm(alpha, gamma_m, tau)
    gamma_p = gamma_m / tau
    mu_p = m_p / M_E
    Mr = m_p / m_m
    return {
        "eta_s": wp["eta_s"],
        "Gp_B": wp["flux_warm"],
        "Ge_B": np.exp(-0.5) * np.sqrt(mu_p * (1.0 + 1.0 / gamma_p)),
        "Gm_B": np.exp(-0.5) * alpha * np.sqrt(Mr * (1.0 + tau) / gamma_m),
        "Ge_th": np.sqrt(mu_p / (2.0 * np.pi)),
        "Gm_th": alpha * np.sqrt(Mr / (2.0 * np.pi * gamma_m)),
    }


def area_ratio_max_bohm(alpha, m_p, m_m, gamma_m=40.0, tau=1.0, phi_E_Te=np.inf):
    """
    Exact maximum area ratio (A_E/A_W)_max(alpha; phi_E) permitting a monotonic Bohm
    negative sheath (phi_E > phi_p). In the high-bias limit phi_E -> inf, equals
    Gp_B / (Ge_B + Gm_B); at finite phi_E, includes exact wall electron/negative-ion
    leakage evaluated at phi_p = phi_E.
    """
    fl = species_fluxes_bohm(alpha, m_p, m_m, gamma_m, tau)
    leak = 0.0
    if np.isfinite(phi_E_Te):
        leak = fl["Ge_th"] * np.exp(-min(phi_E_Te, 200.0)) + fl["Gm_th"] * np.exp(-min(gamma_m * phi_E_Te, 200.0))
    ar_max = (fl["Gp_B"] - leak) / (fl["Ge_B"] + fl["Gm_B"])
    f_m_cur = fl["Gm_B"] / (fl["Ge_B"] + fl["Gm_B"])
    return ar_max, f_m_cur


def area_ratio_min_ion_bohm(alpha, m_p, m_m, gamma_m=40.0, tau=1.0, phi_E_Te=np.inf):
    """
    Exact minimum area ratio (A_E/A_W)_min^ion(alpha; phi_E) sustaining a full Bohm
    ion sheath at the biased electrode (phi_p - phi_E >= eta_s), generalizing
    Baalrud et al. (2020) Eq. (4).
    """
    fl = species_fluxes_bohm(alpha, m_p, m_m, gamma_m, tau)
    es = fl["eta_s"]
    leak = 0.0
    if np.isfinite(phi_E_Te):
        leak = (fl["Ge_th"] * np.exp(-min(phi_E_Te + es, 200.0))
                + fl["Gm_th"] * np.exp(-min(gamma_m * (phi_E_Te + es), 200.0)))
    denom = fl["Ge_th"] * np.exp(-es) + fl["Gm_th"] * np.exp(-gamma_m * es) - fl["Gp_B"]
    if denom <= 0.0:
        return np.inf
    return (fl["Gp_B"] - leak) / denom


def solve_consistent_gcb(alpha, A_ratio, phi_E_Te, m_p, m_m, gamma_m=40.0, tau=1.0):
    """
    Solve the single consistent Bohm-flux global current balance (two exact branches,
    zero ad-hoc flux interpolation, directly generalizing Baalrud et al. 2020 Eqs. 1-4):
      1. Monotonic negative-sheath branch (phi_p < phi_E), exists iff
         A_ratio < area_ratio_max_bohm(alpha; phi_E):
           Ge_th e^{-phi_p} + Gm_th e^{-gamma_- phi_p} = Gp_B - A_ratio (Ge_B + Gm_B).
         Note: when phi_p drops below eta_s at very high alpha (small A_E/A_W), the
         grounded wall enters the shallow ion-ion floating-sheath regime (0 < phi_p <= eta_s),
         flagged by wall_shallow=True and bounded by the collisionless ion-ion floating potential.
      2. Full Bohm ion-sheath branch (phi_p - phi_E >= eta_s), exists iff
         A_ratio >= area_ratio_min_ion_bohm(alpha; phi_E):
           (1 + A_ratio) Gp_B = (Ge_th e^{-phi_p} + Gm_th e^{-gamma_- phi_p})
                                + A_ratio (Ge_th e^{-(phi_p - phi_E)} + Gm_th e^{-gamma_- (phi_p - phi_E)}).
      3. Transition (shallow-sheath / double-sheath) window when neither branch is valid.
    """
    fl = species_fluxes_bohm(alpha, m_p, m_m, gamma_m, tau)
    ar_max, f_m_cur = area_ratio_max_bohm(alpha, m_p, m_m, gamma_m, tau, phi_E_Te)
    ar_min_ion = area_ratio_min_ion_bohm(alpha, m_p, m_m, gamma_m, tau, phi_E_Te)
    es = fl["eta_s"]

    if A_ratio < ar_max:
        rhs = fl["Gp_B"] - A_ratio * (fl["Ge_B"] + fl["Gm_B"])
        def f_neg(pp):
            return fl["Ge_th"] * np.exp(-min(pp, 200.0)) + fl["Gm_th"] * np.exp(-min(gamma_m * pp, 200.0)) - rhs
        # Check if phi_p >= eta_s (full Bohm positive-ion sheath at grounded wall)
        if f_neg(es) >= 0.0:
            phi_p = brentq(f_neg, es, phi_E_Te, xtol=1e-13)
            return {
                "regime": "negative_sheath", "phi_p": phi_p, "dphi_s": phi_E_Te - phi_p,
                "phi_p_bounds": (phi_p, phi_p), "dphi_s_bounds": (phi_E_Te - phi_p, phi_E_Te - phi_p),
                "wall_shallow": False, "eta_s": es, "ar_max": ar_max, "f_m_cur": f_m_cur,
            }
        else:
            # Grounded wall exits the full-Bohm positive-ion sheath validity limit (phi_p < eta_s)
            # into the shallow ion-ion floating-sheath regime (zero ad-hoc wall flux switching or clamping).
            # In this regime, phi_p is strictly bracketed between the pure ion-ion collisionless
            # thermal floating limit phi_f_ii = (T_+/2e) ln(m_+/m_-) (for m_+ >= m_-) and eta_s.
            gamma_p = gamma_m / tau
            Mr = m_p / m_m
            phi_f_ii = max(0.0, 0.5 / gamma_p * np.log(Mr))
            phi_lo = min(phi_f_ii, es)
            return {
                "regime": "negative_sheath", "phi_p": np.nan, "dphi_s": np.nan,
                "phi_p_bounds": (phi_lo, es), "dphi_s_bounds": (phi_E_Te - es, phi_E_Te - phi_lo),
                "wall_shallow": True, "eta_s": es, "ar_max": ar_max, "f_m_cur": f_m_cur,
            }
    elif A_ratio >= ar_min_ion:
        lhs = (1.0 + A_ratio) * fl["Gp_B"]
        def f_ion(dp_ion):
            pp = phi_E_Te + dp_ion
            w_neg = fl["Ge_th"] * np.exp(-min(pp, 200.0)) + fl["Gm_th"] * np.exp(-min(gamma_m * pp, 200.0))
            e_neg = fl["Ge_th"] * np.exp(-min(dp_ion, 200.0)) + fl["Gm_th"] * np.exp(-min(gamma_m * dp_ion, 200.0))
            return w_neg + A_ratio * e_neg - lhs
        dp_ion = brentq(f_ion, es, 20.0, xtol=1e-13)
        phi_p = phi_E_Te + dp_ion
        return {
            "regime": "ion_sheath", "phi_p": phi_p, "dphi_s": -dp_ion,
            "wall_shallow": False, "eta_s": es, "ar_max": ar_max, "f_m_cur": f_m_cur,
        }
    else:
        return {
            "regime": "transition_window", "phi_p": np.nan, "dphi_s": np.nan,
            "wall_shallow": False, "eta_s": es, "ar_max": ar_max, "f_m_cur": f_m_cur,
        }


def run_module_1():
    print("=" * 78)
    print("MODULE 1: Consistent Bohm-Flux Global Current Balance & Area-Ratio Criterion")
    print("=" * 78)
    for gm in [20.0, 40.0, 60.0]:
        a_ba_w = find_alpha_BA(gm, tau=1.0, warm=True)
        a_ba_c = find_alpha_BA(gm, tau=1.0, warm=False)
        print(f"  Braithwaite-Allen/Sheridan bifurcation (gamma_-={gm:.0f}): alpha_BA(warm) = {a_ba_w:.4f} (cold T_+=0 limit: {a_ba_c:.4f})")
    a_ba40 = find_alpha_BA(40.0, tau=1.0, warm=True)
    assert 3.21 < a_ba40 < 3.23, f"Unexpected alpha_BA(40)={a_ba40}"

    # Verify strict continuity of Gamma_{+,W}^B and (A_E/A_W)_max^Bohm across alpha_BA
    mp_o2, mm_o2 = GASES["O2 (O2+/O-)"]["m_p"], GASES["O2 (O2+/O-)"]["m_m"]
    gp_lo = wall_positive_bohm(a_ba40 - 1e-6, 40.0, 1.0)["flux_warm"]
    gp_hi = wall_positive_bohm(a_ba40 + 1e-6, 40.0, 1.0)["flux_warm"]
    ar_lo, _ = area_ratio_max_bohm(a_ba40 - 1e-6, mp_o2, mm_o2, 40.0, 1.0)
    ar_hi, _ = area_ratio_max_bohm(a_ba40 + 1e-6, mp_o2, mm_o2, 40.0, 1.0)
    assert abs(gp_hi - gp_lo) / gp_lo < 1e-5, f"Discontinuous Gp_B at alpha_BA: {gp_lo} vs {gp_hi}"
    assert abs(ar_hi - ar_lo) / ar_lo < 1e-5, f"Discontinuous AR_max at alpha_BA: {ar_lo} vs {ar_hi}"

    print("\n  (A_E/A_W)_max^Bohm(alpha) at gamma_-=40, tau=1 (high-bias limit):")
    print(f"  {'Gas':18s} | {'a=0':>8s} | {'a=3.2':>8s} | {'a=10':>8s} | {'a=100':>7s} | {'a=1e3':>7s} | {'a=1e5':>7s} | {'sqrt(m-/m+)':>11s} | {'alpha_flux':>10s}")
    for name, g in GASES.items():
        mp, mm = g["m_p"], g["m_m"]
        a0, _ = area_ratio_max_bohm(0.0, mp, mm, 40.0, 1.0)
        a3, _ = area_ratio_max_bohm(3.2, mp, mm, 40.0, 1.0)
        a10, _ = area_ratio_max_bohm(10.0, mp, mm, 40.0, 1.0)
        a100, _ = area_ratio_max_bohm(100.0, mp, mm, 40.0, 1.0)
        a1e3, _ = area_ratio_max_bohm(1e3, mp, mm, 40.0, 1.0)
        a1e5, _ = area_ratio_max_bohm(1e5, mp, mm, 40.0, 1.0)
        a_flux = np.sqrt((mm / M_E) * 41.0 / 2.0)
        sr_m = np.sqrt(mm / mp)
        print(f"  {name:18s} | {a0:8.5f} | {a3:8.5f} | {a10:8.5f} | {a100:7.4f} | {a1e3:7.4f} | {a1e5:7.4f} | {sr_m:11.4f} | {a_flux:10.1f}")
        assert abs(a0 - np.sqrt(M_E / mp)) / np.sqrt(M_E / mp) < 1e-12
        assert a3 < a0, "Expected non-monotonic pre-BA dip for alpha < alpha_BA"
        assert abs(a1e5 - sr_m) / sr_m < 0.03

    # Exact consistent Bohm-flux sheath-regime boundaries at e*phi_E/T_e = 15:
    #   alpha_ion_max: upper limit of full Bohm ion sheath (phi_p - phi_E = eta_s)
    #   alpha_flip:    exact onset of monotonic Bohm negative sheath where
    #                  (A_E/A_W)_max^Bohm(alpha_flip; phi_E) == A_E/A_W and phi_p == phi_E identically!
    mp_sf, mm_sf = GASES["SF6 (SF5+/SF6-)"]["m_p"], GASES["SF6 (SF5+/SF6-)"]["m_m"]
    mp_sy, mm_sy = GASES["Sym (32u/32u)"]["m_p"], GASES["Sym (32u/32u)"]["m_m"]

    a_ion_o2 = brentq(lambda a: area_ratio_min_ion_bohm(a, mp_o2, mm_o2, 40.0, 1.0, 15.0) - 0.05, 5.0, 100.0, xtol=1e-9)
    a_flip_o2_fin = brentq(lambda a: area_ratio_max_bohm(a, mp_o2, mm_o2, 40.0, 1.0, 15.0)[0] - 0.05, 10.0, 200.0, xtol=1e-9)
    a_flip_o2_inf = brentq(lambda a: area_ratio_max_bohm(a, mp_o2, mm_o2, 40.0, 1.0)[0] - 0.05, 10.0, 200.0, xtol=1e-9)

    a_ion_sf = brentq(lambda a: area_ratio_min_ion_bohm(a, mp_sf, mm_sf, 40.0, 1.0, 15.0) - 1.0, 50.0, 5000.0, xtol=1e-7)
    a_flip_sf_fin = brentq(lambda a: area_ratio_max_bohm(a, mp_sf, mm_sf, 40.0, 1.0, 15.0)[0] - 1.0, 1000.0, 1e5, xtol=1e-5)
    a_flip_sf_inf = brentq(lambda a: area_ratio_max_bohm(a, mp_sf, mm_sf, 40.0, 1.0)[0] - 1.0, 1000.0, 1e5, xtol=1e-5)
    a_flux_sf = np.sqrt((mm_sf / M_E) * 41.0 / 2.0)
    a_flip_sf_asym = a_flux_sf / (np.sqrt(mm_sf / mp_sf) - 1.0)

    # Exact self-consistency checks:
    # 1. At alpha_flip, (A_E/A_W)_max(alpha_flip; phi_E) == A_E/A_W identically
    assert abs(area_ratio_max_bohm(a_flip_o2_fin, mp_o2, mm_o2, 40.0, 1.0, 15.0)[0] - 0.05) < 1e-10
    assert abs(area_ratio_max_bohm(a_flip_sf_fin, mp_sf, mm_sf, 40.0, 1.0, 15.0)[0] - 1.0) < 1e-9
    # 2. Immediately above alpha_flip, GCB gives a real monotonic negative sheath with dphi_s -> 0+ as alpha -> alpha_flip+
    r_o2_just_above = solve_consistent_gcb(a_flip_o2_fin * (1.0 + 1e-5), 0.05, 15.0, mp_o2, mm_o2, 40.0, 1.0)
    r_o2_58 = solve_consistent_gcb(58.0, 0.05, 15.0, mp_o2, mm_o2, 40.0, 1.0)
    r_sf_just_above = solve_consistent_gcb(a_flip_sf_fin * (1.0 + 1e-5), 1.0, 15.0, mp_sf, mm_sf, 40.0, 1.0)
    r_sf_35k = solve_consistent_gcb(35000.0, 1.0, 15.0, mp_sf, mm_sf, 40.0, 1.0)
    r_sf_1e8 = solve_consistent_gcb(1e8, 1.0, 15.0, mp_sf, mm_sf, 40.0, 1.0)
    assert r_o2_just_above["regime"] == "negative_sheath" and 0.0 < r_o2_just_above["dphi_s"] < 5.0
    assert r_sf_just_above["regime"] == "negative_sheath" and 0.0 < r_sf_just_above["dphi_s"] < 5.0
    # Verify grounded wall NEVER goes shallow for symmetric SF5+/SF6- up to alpha=1e8
    assert not r_sf_35k["wall_shallow"] and not r_sf_1e8["wall_shallow"] and r_sf_1e8["phi_p"] > r_sf_1e8["eta_s"]
    # 3. Inside transition window, neither full Bohm branch is satisfied (forbidding monotonic Bohm negative sheath)
    a_mid_o2 = 0.5 * (a_ion_o2 + a_flip_o2_fin)
    a_mid_sf = 0.5 * (a_ion_sf + a_flip_sf_fin)
    assert area_ratio_max_bohm(a_mid_o2, mp_o2, mm_o2, 40.0, 1.0, 15.0)[0] < 0.05
    assert area_ratio_max_bohm(a_mid_sf, mp_sf, mm_sf, 40.0, 1.0, 15.0)[0] < 1.0
    assert solve_consistent_gcb(a_mid_o2, 0.05, 15.0, mp_o2, mm_o2, 40.0, 1.0)["regime"] == "transition_window"
    assert solve_consistent_gcb(a_mid_sf, 1.0, 15.0, mp_sf, mm_sf, 40.0, 1.0)["regime"] == "transition_window"
    # 4. Equal-mass symmetric electrodes NEVER exceed (A_E/A_W)_max = 1 at any finite alpha
    assert area_ratio_max_bohm(1e8, mp_sy, mm_sy, 40.0, 1.0, 15.0)[0] < 1.0

    print("\n  Consistent Bohm-flux sheath-regime boundaries at e*phi_E/T_e = 15 (gamma_-=40, tau=1):")
    print(f"    O2 medium electrode (A_E/A_W=0.05):")
    print(f"      Full Bohm ion sheath:        alpha <= alpha_ion^max = {a_ion_o2:.2f}")
    print(f"      Transition/shallow window:   {a_ion_o2:.2f} < alpha < {a_flip_o2_fin:.2f}")
    print(f"      Monotonic Bohm neg. sheath:  alpha >  alpha_flip    = {a_flip_o2_fin:.4f} (phi_E->inf: {a_flip_o2_inf:.4f})")
    print(f"      Verification: at alpha=58.0, phi_p={r_o2_58['phi_p']:.4f}, dphi_s={r_o2_58['dphi_s']:.4f} T_e/e")
    print(f"    SF6 (SF5+/SF6-) symmetric (A_E/A_W=1.0, sqrt(m-/m+)=1.0722):")
    print(f"      Full Bohm ion sheath:        alpha <= alpha_ion^max = {a_ion_sf:.1f}")
    print(f"      Transition/shallow window:   {a_ion_sf:.1f} < alpha < {a_flip_sf_fin:.1f}")
    print(f"      Monotonic Bohm neg. sheath:  alpha >  alpha_flip    = {a_flip_sf_fin:.1f} (phi_E->inf: {a_flip_sf_inf:.1f}; analytic: {a_flip_sf_asym:.1f})")
    print(f"      Verification: at alpha=35000, phi_p={r_sf_35k['phi_p']:.4f}, dphi_s={r_sf_35k['dphi_s']:.4f} T_e/e (wall remains Bohm to 1e8: phi_p={r_sf_1e8['phi_p']:.4f})")
    print(f"    Equal-mass symmetric (32u/32u, A_E/A_W=1.0): (A_E/A_W)_max(1e8) = {area_ratio_max_bohm(1e8, mp_sy, mm_sy, 40.0, 1.0)[0]:.6f} < 1 (strictly requires m_- > m_+)")

    # Small electrode (A_E/A_W = 1e-3, O2, e*phi_E/T_e = 15) stays negatively sheathed for ALL alpha
    r0 = solve_consistent_gcb(0.0, 1e-3, 15.0, mp_o2, mm_o2, 40.0, 1.0)
    r_inf = solve_consistent_gcb(1e5, 1e-3, 15.0, mp_o2, mm_o2, 40.0, 1.0)
    a_wall_sh = brentq(
        lambda a: (species_fluxes_bohm(a, mp_o2, mm_o2, 40.0, 1.0)["Ge_th"] * np.exp(-species_fluxes_bohm(a, mp_o2, mm_o2, 40.0, 1.0)["eta_s"])
                   + species_fluxes_bohm(a, mp_o2, mm_o2, 40.0, 1.0)["Gm_th"] * np.exp(-40.0 * species_fluxes_bohm(a, mp_o2, mm_o2, 40.0, 1.0)["eta_s"])
                   - (species_fluxes_bohm(a, mp_o2, mm_o2, 40.0, 1.0)["Gp_B"]
                      - 1e-3 * (species_fluxes_bohm(a, mp_o2, mm_o2, 40.0, 1.0)["Ge_B"] + species_fluxes_bohm(a, mp_o2, mm_o2, 40.0, 1.0)["Gm_B"]))),
        500.0, 3000.0, xtol=1e-6
    )
    plo, phi = r_inf["phi_p_bounds"]
    dlo, dhi = r_inf["dphi_s_bounds"]
    print(f"    O2 small electrode (A_E/A_W=1e-3): negatively sheathed for ALL alpha >= 0;")
    print(f"      phi_p/Te = {r0['phi_p']:.4f} (a=0) -> eta_s={0.0125:.4f} (a_wall,sh={a_wall_sh:.1f});")
    print(f"      for a > a_wall,sh, grounded wall enters shallow ion-ion sheath bracket phi_p/Te in [{plo:.4f}, {phi:.4f}]")
    print(f"      => dphi_s/Te = {r0['dphi_s']:.4f} (a=0) -> [{dlo:.4f}, {dhi:.4f}] (pinned to +-{50*(dhi-dlo)/dlo:.3f}%)")
    assert r0["dphi_s"] > 9.0 and dlo > 14.98 and (dhi - dlo) / dlo < 5e-4
    print("  [PASS] Module 1 verified.\n")


# ============================================================================
# MODULE 2 & 3: Generalized Negative-Sheath Bohm Criterion & 1D Fluid vs Kinetic Sheaths
# ============================================================================
def kinetic_density_profile(chi_s_arr, u_d):
    """Exact collisionless Vlasov density n_s(chi_s)/n_{s0} for half-line flowing Maxwellian."""
    u_max = max(10.0, u_d + 10.0)
    t = np.linspace(0.0, 1.0, 1000)
    u = u_max * (t**2)
    du_dt = 2.0 * u_max * t
    dt = t[1] - t[0]
    w = np.ones_like(t) * dt
    w[0] *= 0.5
    w[-1] *= 0.5
    wt = w * du_dt
    f0 = np.exp(-((u - u_d) ** 2))
    norm = np.sum(wt * f0)
    v_mean_0 = np.sum(wt * u * f0) / norm

    chi_s_arr = np.asarray(chi_s_arr, dtype=float)
    n_out = np.empty_like(chi_s_arr)
    for i0 in range(0, len(chi_s_arr), 200):
        c = chi_s_arr[i0:i0 + 200, None]
        denom = np.sqrt(u[None, :]**2 + c)
        ratio = np.where(denom > 0.0, u[None, :] / np.where(denom > 0.0, denom, 1.0), 1.0)
        n_out[i0:i0 + 200] = np.sum(ratio * (wt * f0)[None, :], axis=1) / norm
    return n_out, v_mean_0


def sheath_fluid_exact(alpha_s, chi_E=10.0, gamma_m=40.0, tau=1.0):
    """Exact 1D collisionless isothermal fluid-Poisson (Lambert-W) negative sheath."""
    gamma_p = gamma_m / tau
    M_es = np.sqrt(1.0 + 1.0 / gamma_p)
    M_ms = np.sqrt(1.0 + tau)
    D_check = 1.0 - 1.0 / ((1.0 + alpha_s) * gamma_p * (M_es**2 - 1.0)) - (alpha_s * tau) / ((1.0 + alpha_s) * (M_ms**2 - 1.0))
    assert abs(D_check) < 1e-12

    s = np.linspace(0.0, 1.0, 3000)
    chi = chi_E * (s**2.5)
    M_e = solve_M_lw(M_es**2 - 2.0 * np.log(M_es) + 2.0 * chi)
    M_m = solve_M_lw(M_ms**2 - 2.0 * np.log(M_ms) + 2.0 * gamma_m * chi)
    fe0 = 1.0 / (1.0 + alpha_s)
    fm0 = alpha_s / (1.0 + alpha_s)
    n_p = np.exp(-gamma_p * chi)
    n_e = fe0 * (M_es / M_e)
    n_m = fm0 * (M_ms / M_m)
    neg_rho = n_e + n_m - n_p
    dchi = np.diff(chi)

    I_rho = np.concatenate([[0.0], np.cumsum(0.5 * (neg_rho[:-1] + neg_rho[1:]) * dchi)])
    E_norm = np.sqrt(np.maximum(2.0 * I_rho, 0.0))
    ie = max(1, np.searchsorted(neg_rho / (n_e + n_m), 0.10))
    inv_E = 1.0 / np.maximum(E_norm[ie:], 1e-12)
    xi = np.concatenate([[0.0], np.cumsum(0.5 * (inv_E[:-1] + inv_E[1:]) * np.diff(chi[ie:]))])
    l_s_10 = xi[-1]

    neg_cl = n_e + n_m
    I_cl = np.concatenate([[0.0], np.cumsum(0.5 * (neg_cl[:-1] + neg_cl[1:]) * dchi)])
    E_cl = np.sqrt(np.maximum(2.0 * I_cl, 0.0))
    inv_Ecl = 1.0 / np.maximum(E_cl[1:], 1e-12)
    l_s_cl = np.sqrt(2.0 * chi[1]) + np.sum(0.5 * (inv_Ecl[:-1] + inv_Ecl[1:]) * np.diff(chi[1:]))

    f_m_int = np.trapezoid(n_m[ie:], xi) / np.trapezoid(n_e[ie:] + n_m[ie:], xi)
    f_m_wall = n_m[-1] / (n_e[-1] + n_m[-1])

    diff_m_e = n_m[ie:] - n_e[ie:]
    cidx = np.where(diff_m_e[:-1] * diff_m_e[1:] <= 0.0)[0]
    if len(cidx) > 0:
        ic = cidx[0]
        t = diff_m_e[ic] / (diff_m_e[ic] - diff_m_e[ic + 1])
        x_frac = (xi[ic] + t * (xi[ic + 1] - xi[ic])) / l_s_10
        chi_star = chi[ie + ic] + t * (chi[ie + ic + 1] - chi[ie + ic])
    else:
        x_frac, chi_star = np.nan, np.nan

    return {
        "l_s_10": l_s_10, "l_s_cl": l_s_cl, "E_wall": E_norm[-1],
        "f_m_int": f_m_int, "f_m_wall": f_m_wall,
        "x_star_frac": x_frac, "chi_star": chi_star,
    }


def sheath_kinetic_vlasov(alpha_s, chi_E=10.0, gamma_m=40.0, tau=1.0, mode="flowing"):
    """Exact 1D collisionless kinetic Vlasov-Poisson negative sheath."""
    gamma_p = gamma_m / tau
    if mode == "half_maxwellian":
        u_de, u_dm = 0.0, 0.0
    else:
        target_e = np.sqrt(1.0 + 1.0 / gamma_p) / np.sqrt(2.0)
        target_m = np.sqrt(1.0 + tau) / np.sqrt(2.0)
        u_de = brentq(lambda ud: kinetic_density_profile([0.0], ud)[1] - target_e, -0.5, 2.0)
        u_dm = brentq(lambda ud: kinetic_density_profile([0.0], ud)[1] - target_m, -0.5, 2.5)

    s = np.linspace(0.0, 1.0, 1500)
    chi = chi_E * (s**2.5)
    n_e_rel, _ = kinetic_density_profile(chi, u_de)
    n_m_rel, _ = kinetic_density_profile(gamma_m * chi, u_dm)
    n_p = np.exp(-gamma_p * chi)
    n_e = (1.0 / (1.0 + alpha_s)) * n_e_rel
    n_m = (alpha_s / (1.0 + alpha_s)) * n_m_rel
    neg_rho = n_e + n_m - n_p
    dchi = np.diff(chi)
    I_rho = np.concatenate([[0.0], np.cumsum(0.5 * (neg_rho[:-1] + neg_rho[1:]) * dchi)])
    I_shift = I_rho - np.min(I_rho)
    E_norm = np.sqrt(np.maximum(2.0 * I_shift, 0.0))
    ie = max(1, np.searchsorted(neg_rho / (n_e + n_m), 0.10))
    inv_E = 1.0 / np.maximum(E_norm[ie:], 1e-12)
    xi = np.concatenate([[0.0], np.cumsum(0.5 * (inv_E[:-1] + inv_E[1:]) * np.diff(chi[ie:]))])
    l_s_10 = xi[-1]
    f_m_int = np.trapezoid(n_m[ie:], xi) / np.trapezoid(n_e[ie:] + n_m[ie:], xi)
    f_m_wall = n_m[-1] / (n_e[-1] + n_m[-1])
    return {"l_s_10": l_s_10, "E_wall": E_norm[-1], "f_m_int": f_m_int, "f_m_wall": f_m_wall}


def run_module_2_3():
    print("=" * 78)
    print("MODULES 2 & 3: Generalized Bohm Criterion, Crossovers & 1D Sheath Profiles")
    print("=" * 78)
    tc = np.array([0.0, 0.01, 0.1, 1.0, 10.0, 100.0])
    n_num, _ = kinetic_density_profile(tc, 0.0)
    err_erfcx = np.max(np.abs(n_num - erfcx(np.sqrt(tc))) / erfcx(np.sqrt(tc)))
    print(f"  Vlasov quadrature vs analytic erfcx(sqrt(chi)): max rel err = {err_erfcx:.2e}")
    assert err_erfcx < 1e-5

    a_chg_int = brentq(lambda a: sheath_fluid_exact(a, 10.0, 40.0, 1.0)["f_m_int"] - 0.5, 0.5, 10.0, xtol=1e-6)
    a_chg_wall = brentq(lambda a: sheath_fluid_exact(a, 10.0, 40.0, 1.0)["f_m_wall"] - 0.5, 0.5, 10.0, xtol=1e-6)
    a_chg_asym = np.sqrt(41.0 / 2.0)
    print(f"  Sheath space-charge crossovers (gamma_-=40, tau=1, chi_E=10):")
    print(f"    alpha_chg_int  (50% integrated sheath charge) = {a_chg_int:.4f}")
    print(f"    alpha_chg_wall (50% wall charge density)      = {a_chg_wall:.4f}")
    print(f"    alpha_chg_asym (high-bias asymptotic limit)   = {a_chg_asym:.4f}")

    xe = 0.5 / 40.0
    ner = erfcx(np.sqrt(xe))
    kap_kin = -(1.0 / 40.0) * (ner - 1.0 / np.sqrt(np.pi * xe)) / ner
    m_ratio_a1 = np.sqrt(1.0 + 1.0 / (2.0 - kap_kin)) / np.sqrt(2.0)
    m_ratio_a10 = np.sqrt(1.0 + 10.0 / (11.0 - kap_kin)) / np.sqrt(2.0)
    print(f"  Negative-ion Bohm speed shift with kinetic electrons (eta_s=0.5 T_+/e, kappa_e={kap_kin:.4f}):")
    print(f"    V_-s/c_s- = {m_ratio_a1:.4f} (alpha_s=1), {m_ratio_a10:.4f} (alpha_s=10) -> 1.0000 (alpha_s->inf)")

    print("\n  1D Negative Sheath Profiles at fixed dphi_s = 10 T_e/e (gamma_-=40, tau=1):")
    print(f"  {'alpha_s':>8s} | {'l_s(fl)':>8s} | {'l_s(kin)':>8s} | {'E_w(fl)':>7s} | {'E_w(kin)':>8s} | {'f_m_int':>7s} | {'f_m_wall':>8s} | {'x_*/l_s':>7s}")
    fl0 = sheath_fluid_exact(0.0, 10.0, 40.0, 1.0)
    kn0 = sheath_kinetic_vlasov(0.0, 10.0, 40.0, 1.0, "flowing")
    for a in [0.0, 0.5, 1.0, 2.0, 3.0, 4.0, 6.32, 10.0, 50.0, 1000.0, 1e5]:
        fl = sheath_fluid_exact(a, 10.0, 40.0, 1.0)
        kn = sheath_kinetic_vlasov(a, 10.0, 40.0, 1.0, "flowing")
        xst = f"{fl['x_star_frac']:7.3f}" if not np.isnan(fl['x_star_frac']) else "    ---"
        print(f"  {a:8.2f} | {fl['l_s_10']:8.4f} | {kn['l_s_10']:8.4f} | {fl['E_wall']:7.4f} | {kn['E_wall']:8.4f} | {fl['f_m_int']:7.4f} | {fl['f_m_wall']:8.4f} | {xst}")
        rel_l = abs(fl["l_s_10"] - kn["l_s_10"]) / fl["l_s_10"]
        assert rel_l < 0.03, f"Fluid vs Kinetic mismatch {rel_l:.3f} at alpha_s={a}"

    fl_inf = sheath_fluid_exact(1e5, 10.0, 40.0, 1.0)
    kn_inf = sheath_kinetic_vlasov(1e5, 10.0, 40.0, 1.0, "flowing")
    kn_hm0 = sheath_kinetic_vlasov(0.0, 10.0, 40.0, 1.0, "half_maxwellian")
    kn_hmi = sheath_kinetic_vlasov(1e5, 10.0, 40.0, 1.0, "half_maxwellian")
    fl0_hi = sheath_fluid_exact(0.0, 1e5, 40.0, 1.0)
    flinf_hi = sheath_fluid_exact(1e5, 1e5, 40.0, 1.0)
    asym_ratio = (41.0 / 2.0) ** 0.25
    print(f"\n  Sheath expansion ratio l_s(inf)/l_s(0) at fixed n_+s:")
    print(f"    chi_E=10  Fluid (Lambert-W):   {fl_inf['l_s_10']/fl0['l_s_10']:.4f} | E_wall ratio = {fl_inf['E_wall']/fl0['E_wall']:.4f}")
    print(f"    chi_E=10  Kinetic (flowing):   {kn_inf['l_s_10']/kn0['l_s_10']:.4f} | E_wall ratio = {kn_inf['E_wall']/kn0['E_wall']:.4f}")
    print(f"    chi_E=10  Kinetic (half-Maxw): {kn_hmi['l_s_10']/kn_hm0['l_s_10']:.4f} | E_wall ratio = {kn_hmi['E_wall']/kn_hm0['E_wall']:.4f}")
    print(f"    chi_E=1e5 Fluid (high bias):   {flinf_hi['l_s_cl']/fl0_hi['l_s_cl']:.4f} vs analytic [(T_e+T_+)/(T_++T_-)]^(1/4) = {asym_ratio:.4f}")
    assert abs(flinf_hi["l_s_cl"] / fl0_hi["l_s_cl"] - asym_ratio) / asym_ratio < 0.015

    # Combined fixed-bias small-electrode transition using the consistent Bohm GCB
    mp_o2, mm_o2 = GASES["O2 (O2+/O-)"]["m_p"], GASES["O2 (O2+/O-)"]["m_m"]
    print("\n  Combined Fixed-Bias Small-Electrode Transition (O2, A_E/A_W=1e-3, e*phi_E/T_e=15, consistent GCB):")
    print(f"  {'alpha':>8s} | {'phi_p/Te':>13s} | {'dphi_s/Te':>13s} | {'l_s/lD0':>8s} | {'E_wall':>7s} | {'f_m_chg':>7s} | {'f_m_cur':>8s} | {'wall':>7s}")
    for a in [0.0, 1.0, 2.0, 3.2, 3.3, 5.0, 10.0, 50.0, 100.0, 500.0, 773.2, 1169.0, 2000.0, 1e4]:
        gcb = solve_consistent_gcb(a, 1e-3, 15.0, mp_o2, mm_o2, 40.0, 1.0)
        if not gcb["wall_shallow"]:
            fl = sheath_fluid_exact(a, gcb["dphi_s"], 40.0, 1.0)
            p_str = f"{gcb['phi_p']:13.4f}"
            d_str = f"{gcb['dphi_s']:13.4f}"
            wtag = "Bohm"
        else:
            plo, phi = gcb["phi_p_bounds"]
            dlo, dhi = gcb["dphi_s_bounds"]
            fl_lo = sheath_fluid_exact(a, dlo, 40.0, 1.0)
            fl_hi = sheath_fluid_exact(a, dhi, 40.0, 1.0)
            assert abs(fl_hi["l_s_10"] - fl_lo["l_s_10"]) / fl_lo["l_s_10"] < 3e-4
            assert abs(fl_hi["E_wall"] - fl_lo["E_wall"]) / fl_lo["E_wall"] < 3e-4
            fl = sheath_fluid_exact(a, 0.5 * (dlo + dhi), 40.0, 1.0)
            p_str = f"[{plo:.4f},{phi:.4f}]"
            d_str = f"[{dlo:.2f},{dhi:.2f}]"
            wtag = "shallow"
        print(f"  {a:8.1f} | {p_str:>13s} | {d_str:>13s} | {fl['l_s_10']:8.4f} | {fl['E_wall']:7.4f} | {fl['f_m_int']:7.4f} | {gcb['f_m_cur']:8.5f} | {wtag:>7s}")
    print("  [PASS] Modules 2 & 3 verified.\n")


# ============================================================================
# MODULE 4: Part B 3-Species Kinetic Dispersion, Universal Theorem,
#           Briggs-Bers Absolute Instability & BGK Damping
# ============================================================================
def penrose_dVc(alpha, gamma_p=40.0, M_r=2.0, tau=1.0):
    """Exact critical relative drift dV_c in units of c_+ = sqrt(T_+/m_+)."""
    if alpha <= 0.0:
        return np.inf
    f_e = 1.0 / (1.0 + alpha)
    f_m = alpha / (1.0 + alpha)
    s_r = np.sqrt(M_r / tau)
    rhs = 2.0 * f_e / gamma_p

    def g_im(u, dV):
        x1, x2 = u, (u - dV) / s_r
        return x1 * np.exp(-x1**2) + f_m * tau * x2 * np.exp(-x2**2)

    def max_p(dV):
        us = np.linspace(1e-5 * dV, (1.0 - 1e-5) * dV, 250)
        vals = g_im(us, dV)
        best = -1e9
        for i in range(len(us) - 1):
            if vals[i] >= 0.0 and vals[i + 1] <= 0.0:
                u0 = brentq(g_im, us[i], us[i + 1], args=(dV,), xtol=1e-12)
                v = np.real(Zp_safe(u0) + f_m * tau * Zp_safe((u0 - dV) / s_r)) - rhs
                if v > best:
                    best = v
        return best

    dV_grid = np.geomspace(0.05, 40.0 * max(1.0, s_r), 300)
    pv = np.array([max_p(dv) for dv in dV_grid])
    pos = np.where(pv > 0.0)[0]
    if len(pos) == 0:
        return np.inf
    i0 = pos[0]
    dV_vTp = dV_grid[0] if i0 == 0 else brentq(max_p, dV_grid[i0 - 1], dV_grid[i0], xtol=1e-10)
    return dV_vTp * np.sqrt(2.0)


def solve_disp_ad(k_hat, alpha, Vp, Vm, gamma_p=40.0, M_r=2.0, tau=1.0,
                  nu_p=0.0, nu_m=0.0, col_model="krook"):
    """Exact adiabatic-electron (+, -) kinetic dispersion solver (zero warnings)."""
    f_e = 1.0 / (1.0 + alpha)
    f_m = alpha / (1.0 + alpha)
    vTp = np.sqrt(2.0)
    vTm = np.sqrt(2.0 * M_r / tau)

    def eps_fn(wv):
        w = wv[0] + 1j * wv[1]
        xi_p = (w + 1j * nu_p - k_hat * Vp) / (k_hat * vTp)
        xi_m = (w + 1j * nu_m - k_hat * Vm) / (k_hat * vTm)
        zp_p = Zp_safe(xi_p)
        zp_m = Zp_safe(xi_m)
        if not (np.isfinite(zp_p) and np.isfinite(zp_m)):
            return [1e6, 1e6]
        if col_model == "bgk_stat":
            if nu_p > 0.0:
                znp = Z_safe((w + 1j * nu_p) / (k_hat * vTp))
                if not np.isfinite(znp):
                    return [1e6, 1e6]
                zp_p = zp_p / (1.0 + 1j * (nu_p / (k_hat * vTp)) * znp)
            if nu_m > 0.0:
                znm = Z_safe((w + 1j * nu_m) / (k_hat * vTm))
                if not np.isfinite(znm):
                    return [1e6, 1e6]
                zp_m = zp_m / (1.0 + 1j * (nu_m / (k_hat * vTm)) * znm)
        eps = 1.0 + f_e / (gamma_p * k_hat**2) - (1.0 / (2.0 * k_hat**2)) * (zp_p + f_m * tau * zp_m)
        if not np.isfinite(eps):
            return [1e6, 1e6]
        return [np.real(eps), np.imag(eps)]

    best = None
    dv = abs(Vm - Vp)
    for frac in [0.2, 0.4, 0.5, 0.6, 0.8]:
        vt = min(Vp, Vm) + frac * dv
        for gi in [0.15, 0.04, 0.008]:
            sol = root(eps_fn, [k_hat * vt, gi * max(k_hat * dv, 0.05)], method="hybr", tol=1e-12)
            if sol.success and np.linalg.norm(eps_fn(sol.x)) < 1e-9:
                w = sol.x[0] + 1j * sol.x[1]
                if best is None or np.imag(w) > np.imag(best):
                    best = w
    return best


def verify_briggs_bers_pinch(alpha, Vp, Vm, gamma_p=40.0, M_r=2.0, tau=1.0):
    """
    Find saddle point eps(k0, w0) = 0, d(eps)/dk(k0, w0) = 0 and explicitly verify
    the Briggs-Bers pinch condition: as Im(w) increases from Im(w0) to Im(w0) + 2,
    the two coalescing k(w) roots move into OPPOSITE halves of the complex k-plane.
    """
    f_e = 1.0 / (1.0 + alpha)
    f_m = alpha / (1.0 + alpha)
    vTp = np.sqrt(2.0)
    vTm = np.sqrt(2.0 * M_r / tau)

    def eps_and_dk(k, w):
        xi_p = (w - k * Vp) / (k * vTp)
        xi_m = (w - k * Vm) / (k * vTm)
        zp_z, zp_p = Z_safe(xi_p), Zp_safe(xi_p)
        zm_z, zm_p = Z_safe(xi_m), Zp_safe(xi_m)
        if not (np.isfinite(zp_p) and np.isfinite(zm_p)):
            return np.nan + 1j * np.nan, np.nan + 1j * np.nan
        zp_pp = -2.0 * (zp_z + xi_p * zp_p)
        zm_pp = -2.0 * (zm_z + xi_m * zm_p)
        e0 = 1.0 + f_e / (gamma_p * k**2) - (1.0 / (2.0 * k**2)) * (zp_p + f_m * tau * zm_p)
        dxi_p_dk = -w / (k**2 * vTp)
        dxi_m_dk = -w / (k**2 * vTm)
        ek = (
            -2.0 * f_e / (gamma_p * k**3)
            + (1.0 / k**3) * (zp_p + f_m * tau * zm_p)
            - (1.0 / (2.0 * k**2)) * (zp_pp * dxi_p_dk + f_m * tau * zm_pp * dxi_m_dk)
        )
        return e0, ek

    def eps_c(k, w):
        return eps_and_dk(k, w)[0]

    ks = np.linspace(0.08, 0.7, 35)
    ws = [solve_disp_ad(k, alpha, Vp, Vm, gamma_p, M_r, tau) for k in ks]
    gs = [np.imag(w) if w is not None else -1.0 for w in ws]
    imax = int(np.argmax(gs))
    k_g, w_g = ks[imax], ws[imax]

    def saddle_eq(x):
        k, w = x[0] + 1j * x[1], x[2] + 1j * x[3]
        e0, ek = eps_and_dk(k, w)
        if not (np.isfinite(e0) and np.isfinite(ek)):
            return [1e6] * 4
        return [e0.real, e0.imag, ek.real, ek.imag]

    sol = root(saddle_eq, [k_g, 0.0, w_g.real, w_g.imag], method="hybr", tol=1e-12)
    assert np.linalg.norm(saddle_eq(sol.x)) < 1e-10
    k0 = sol.x[0] + 1j * sol.x[1]
    w0 = sol.x[2] + 1j * sol.x[3]

    def solve_k(w, k_init):
        def fn(x):
            e = eps_c(x[0] + 1j * x[1], w)
            return [e.real, e.imag] if np.isfinite(e) else [1e6, 1e6]
        s = root(fn, [k_init.real, k_init.imag], method="hybr", tol=1e-12)
        return s.x[0] + 1j * s.x[1]

    w_start = w0 + 1e-4j
    roots_k = []
    for ang in np.linspace(0.0, 2.0 * np.pi, 16, endpoint=False):
        kr = solve_k(w_start, k0 + 0.01 * np.exp(1j * ang))
        if abs(eps_c(kr, w_start)) < 1e-8 and abs(kr - k0) < 0.05 and all(abs(kr - kf) > 1e-4 for kf in roots_k):
            roots_k.append(kr)
    assert len(roots_k) == 2, f"Expected 2 coalescing roots near k0, got {len(roots_k)}"
    # Lift Im(w) smoothly above the maximum real-k growth rate g_max (to Im(w0) + 0.5),
    # verifying at EVERY step that |eps|<1e-10, Re(k)>0, and Im(w/k)>0 (physical causal Landau sheet).
    g_max_real = max(gs)
    im_lift = 0.5
    assert w0.imag + im_lift > max(2.0 * g_max_real, g_max_real + 0.2)
    k_ends = []
    for k_cur in roots_k:
        for im_add in np.geomspace(1e-4, im_lift, 50):
            w_c = w0 + 1j * im_add
            k_cur = solve_k(w_c, k_cur)
            assert abs(eps_c(k_cur, w_c)) < 1e-10, "Branch continuation lost root"
            assert k_cur.real > 0.0 and (w_c / k_cur).imag > 0.0, "Branch crossed off causal Landau sheet"
        k_ends.append(k_cur)
    is_pinch = (k_ends[0].imag * k_ends[1].imag < 0.0) and (w0.imag > 0.0)
    return k0, w0, k_ends[0], k_ends[1], is_pinch


def run_module_4():
    print("=" * 78)
    print("MODULE 4: Part B 3-Species Kinetic Dispersion, Briggs-Bers & BGK Damping")
    print("=" * 78)
    x0 = brentq(lambda x: np.real(Zp_safe(x)), 0.5, 1.5, xtol=1e-13)
    print(f"  Universal root Re[Z'(x0)] = 0: x0 = {x0:.9f}, x0^2 = {x0**2:.6f}, 1 - x0 = {1-x0:.6f}")

    print("\n  Counterstreaming onset alpha_II & asymptotic theorem check (gamma_+=40, tau=1):")
    print(f"  {'Gas':18s} | {'M_r':>6s} | {'alpha_II':>8s} | {'dVc(inf)/vT-':>12s} | {'Theorem':>10s} | {'Err':>8s}")
    for name, Mr in [("SF6 (SF5+/SF6-)", 127.0 / 146.0), ("Sym (M_r=1)", 1.0),
                     ("O2 (O2+/O-)", 2.0), ("SF6 (SF5+/F-)", 127.0 / 19.0), ("Ar+/H-", 40.0)]:
        vTm = np.sqrt(2.0 * Mr)
        dv_cnt = (1.0 + 1.0 / np.sqrt(Mr)) * vTm
        dvc_inf = penrose_dVc(1e7, 40.0, Mr, 1.0) / vTm
        dvc_th = x0 * (1.0 + 1.0 / np.sqrt(Mr))
        err = abs(dvc_inf - dvc_th)
        f_lo = penrose_dVc(1e-9, 40.0, Mr, 1.0) - dv_cnt
        a_II = 0.0 if f_lo <= 0.0 else brentq(lambda a: penrose_dVc(a, 40.0, Mr, 1.0) - dv_cnt, 1e-9, 5.0, xtol=1e-6)
        print(f"  {name:18s} | {Mr:6.3f} | {a_II:8.4f} | {dvc_inf:12.6f} | {dvc_th:10.6f} | {err:8.1e}")
        assert err < 1e-5, f"Theorem mismatch for {name}"

    def min_dvc_ratio(Mr):
        alphas = np.geomspace(0.05, 5.0, 35)
        vTm = np.sqrt(2.0 * Mr)
        return min(penrose_dVc(a, 40.0, Mr, 1.0) / vTm for a in alphas)

    Mr_crit = brentq(lambda mr: min_dvc_ratio(mr) - 1.0, 4.0, 10.0, xtol=1e-4)
    Mr_inf_crit = (x0 / (1.0 - x0)) ** 2
    print(f"\n  Single-boundary (V_+=0, V_-=c_s-) critical mass ratios (tau=1):")
    print(f"    Finite-alpha minimum (gamma_+=40): M_{{r,crit}} = {Mr_crit:.4f}")
    print(f"    Pure ion-ion limit (alpha->inf):   M_{{r,inf}}  = [x0/(1-x0)]^2 = {Mr_inf_crit:.2f}")
    assert 6.08 < Mr_crit < 6.13

    # Exact Briggs-Bers pinch-point check proving absolute instability of counterstreaming (+/-) ions
    print("\n  Briggs-Bers Absolute-Instability Pinch-Point Verification (O2+/O-, alpha=5):")
    for lbl, Vp, Vm in [("Bohm counterstreaming (V+=-sqrt2, V-=+2)", -np.sqrt(2.0), +2.0),
                        ("DL counterstreaming   (V+=-2.0,   V-=+3)", -2.0, +3.0)]:
        k0, w0, k1, k2, is_pinch = verify_briggs_bers_pinch(5.0, Vp, Vm, 40.0, 2.0, 1.0)
        print(f"    {lbl}: k0={k0.real:+.4f}{k0.imag:+.4f}i, w0={w0.real:+.5f}{w0.imag:+.5f}i | k(w0+0.5i)=({k1.real:+.3f}{k1.imag:+.3f}i, {k2.real:+.3f}{k2.imag:+.3f}i) | ABSOLUTE={is_pinch}")
        assert is_pinch
    # Convective contrast: shifting Bohm to co-streaming (V+=+0.5, V-=+3.914, identical dV=3.414)
    # has positive group velocity v_g = d(Re w)/dk > 0 at peak growth (convective, not absolute)
    w_co_lo = solve_disp_ad(0.20, 5.0, +0.5, +0.5 + np.sqrt(2.0) + 2.0, 40.0, 2.0, 1.0)
    w_co_hi = solve_disp_ad(0.22, 5.0, +0.5, +0.5 + np.sqrt(2.0) + 2.0, 40.0, 2.0, 1.0)
    vg_co = (w_co_hi.real - w_co_lo.real) / 0.02
    print(f"    Co-streaming control  (V+=+0.5, V-=+3.914): Im(w)={w_co_lo.imag:.5f} (same dV), v_g={vg_co:+.3f} c_+ > 0 (convective)")
    assert vg_co > 0.5

    mu_p_O2 = 32.0 * AMU / M_E
    Ve_O2 = np.sqrt(mu_p_O2 * 41.0)
    print("\n  3-Species Electron-Driven Mode Handover at Positive Electrode (O2, gamma_+=40, V+=0, V-=c_s-, Ve=v_eB):")
    print(f"  {'alpha':>8s} | {'k_max*lD+':>10s} | {'k_max*lDe':>10s} | {'wr/wp+':>8s} | {'gmax/wp+':>10s} | {'lam/lD+':>9s}")
    g_e0 = g_e20 = None
    for a in [0.0, 1.0, 5.0, 20.0, 100.0, 1000.0]:
        f_e, f_m = 1.0 / (1.0 + a), a / (1.0 + a)
        vTp, vTm, vTe = np.sqrt(2.0), np.sqrt(4.0), np.sqrt(2.0 * mu_p_O2 * 40.0)
        w_ion_eff = np.sqrt(1.0 + f_m * 2.0)
        zpe0 = Zp_safe(-Ve_O2 / vTe)
        def solve_e3(k):
            def eps_3(wv):
                w = wv[0] + 1j * wv[1]
                e = 1.0 - (1.0 / (2.0 * k**2)) * (
                    (f_e / 40.0) * Zp_safe((w - k * Ve_O2) / (k * vTe))
                    + Zp_safe(w / (k * vTp))
                    + f_m * Zp_safe((w - 2.0 * k) / (k * vTm))
                )
                return [np.real(e), np.imag(e)] if np.isfinite(e) else [1e6, 1e6]
            k_lde = k * np.sqrt((1.0 + a) * 40.0)
            w0 = w_ion_eff * k_lde / np.sqrt(k_lde**2 - 0.5 * zpe0)
            sol = root(eps_3, [np.real(w0), max(np.imag(w0), 0.01)], method="hybr", tol=1e-12)
            if sol.success and np.linalg.norm(eps_3(sol.x)) < 1e-9:
                return sol.x[0] + 1j * sol.x[1]
            return None
        k_est = 0.66 / np.sqrt((1.0 + a) * 40.0)
        res_k = minimize_scalar(
            lambda lk: -(np.imag(w) if (w := solve_e3(np.exp(lk))) is not None else -1e6),
            bounds=(np.log(k_est * 0.3), np.log(k_est * 3.0)), method="bounded", options={"xatol": 1e-5}
        )
        best_k = float(np.exp(res_k.x))
        best_w = solve_e3(best_k)
        best_g = float(np.imag(best_w))
        if a == 0.0:
            g_e0 = best_g
        if a == 20.0:
            g_e20 = best_g
        print(f"  {a:8.1f} | {best_k:10.5f} | {best_k*np.sqrt((1+a)*40):10.4f} | {best_w.real:8.4f} | {best_g:10.5f} | {2*np.pi/best_k:9.1f}")
    print(f"  Electron-driven growth boost from alpha=0 to alpha=20: +{100*(g_e20/g_e0 - 1):.1f}%")
    assert g_e20 > 1.7 * g_e0

    T_p_J = 0.05 * E_CHARGE
    m_p_O2 = 32.0 * AMU
    c_sp_O2 = np.sqrt(2.0 * T_p_J / m_p_O2)
    wp_16 = np.sqrt(E_CHARGE**2 * 1e16 / (EPS0 * m_p_O2))
    conv_mTorr = wp_16 / (3.219e19 * 5.0e-19 * c_sp_O2)
    print(f"\n  Ion-Neutral Collisional Damping Thresholds (O2+/O-, n_+=1e16 m^-3, T_i=0.05 eV, T_g=300 K, sigma=5e-19 m^2; conv={conv_mTorr:.1f} mTorr):")
    for lbl, Vp, Vm in [("Bohm counterstreaming (dV=1.707 vT-)", -np.sqrt(2.0), +2.0),
                        ("DL counterstreaming   (dV=2.500 vT-)", -2.0, +3.0)]:
        ks = np.geomspace(0.02, 0.8, 36)
        def gmax_c(a, nu, mdl):
            best = -1.0
            for k in ks:
                w = solve_disp_ad(k, a, Vp, Vm, 40.0, 2.0, 1.0, nu_p=nu, nu_m=nu * np.sqrt(2.0), col_model=mdl)
                if w is not None and np.imag(w) > best:
                    best = np.imag(w)
            return best
        for a in [1.0, 5.0, 100.0]:
            g0 = gmax_c(a, 0.0, "krook")
            nu_kr = brentq(lambda nu: gmax_c(a, nu, "krook"), 0.0, g0 * 2.5, xtol=1e-4)
            nu_bgk = brentq(lambda nu: gmax_c(a, nu, "bgk_stat"), 0.0, g0 * 3.5, xtol=1e-4)
            print(f"    {lbl} | a={a:5.1f} | g0/wp+={g0:.4f} | Krook p_c={nu_kr*conv_mTorr:5.1f} mTorr | BGK-stat p_c={nu_bgk*conv_mTorr:6.1f} mTorr")
            assert 0.75 * g0 < nu_kr < 1.05 * g0
            assert nu_bgk >= nu_kr
    print("  [PASS] Module 4 verified.\n")
    return conv_mTorr


# ============================================================================
# MODULE 5: Direct Nonlinear 1D-1V Vlasov-Poisson Verification
#           5A: Periodic Quasilinear Benchmark
#           5B: Open-Boundary Transition Layer (ZERO free K_IEF, IDENTICAL BCs)
# ============================================================================
def run_vlasov_poisson_periodic(alpha=5.0, Vp0=-np.sqrt(2.0), Vm0=+2.0, gamma_p=40.0, M_r=2.0, tau=1.0,
                                Nx=64, Nv=256, L=None, dt=0.1, tmax=380.0, eps_pert=1e-5):
    """Strang-split spectral 1D-1V periodic Vlasov-Poisson solver for counterstreaming (+, -) ions."""
    f_e = 1.0 / (1.0 + alpha)
    f_m = alpha / (1.0 + alpha)
    if L is None:
        ks = np.geomspace(0.05, 1.2, 35)
        gs = [np.imag(w) if (w := solve_disp_ad(k, alpha, Vp0, Vm0, gamma_p, M_r, tau)) is not None else -1.0 for k in ks]
        k_peak = ks[int(np.argmax(gs))]
        L = 2.0 * np.pi * 2.0 / k_peak

    dx = L / Nx
    x = np.arange(Nx) * dx
    kx = 2.0 * np.pi * np.fft.rfftfreq(Nx, d=dx)

    v_th_p, v_th_m = 1.0, np.sqrt(M_r / tau)
    vp_min, vp_max = Vp0 - 12.0 * v_th_p, Vp0 + 12.0 * v_th_p
    vm_min, vm_max = Vm0 - 12.0 * v_th_m, Vm0 + 12.0 * v_th_m
    dv_p, dv_m = (vp_max - vp_min) / Nv, (vm_max - vm_min) / Nv
    vp = vp_min + (np.arange(Nv) + 0.5) * dv_p
    vm = vm_min + (np.arange(Nv) + 0.5) * dv_m
    kv_p = 2.0 * np.pi * np.fft.rfftfreq(Nv, d=dv_p)
    kv_m = 2.0 * np.pi * np.fft.rfftfreq(Nv, d=dv_m)

    rng = np.random.default_rng(7)
    pert = eps_pert * np.cos(4.0 * np.pi * x / L)
    for m in [1, 3, 4]:
        pert += 0.1 * eps_pert * np.cos(2.0 * np.pi * m * x / L + rng.uniform(0, 2 * np.pi))

    fp = (1.0 + pert[:, None]) * (1.0 / (np.sqrt(2 * np.pi) * v_th_p)) * np.exp(-0.5 * ((vp[None, :] - Vp0) / v_th_p)**2)
    fm = f_m * (1.0 - 0.5 * pert[:, None]) * (1.0 / (np.sqrt(2 * np.pi) * v_th_m)) * np.exp(-0.5 * ((vm[None, :] - Vm0) / v_th_m)**2)

    shift_xp = np.exp(-1j * kx[:, None] * vp[None, :] * (0.5 * dt))
    shift_xm = np.exp(-1j * kx[:, None] * vm[None, :] * (0.5 * dt))
    denom_k = kx**2 + f_e / gamma_p
    denom_k[0] = 1.0

    def solve_E(fp_a, fm_a):
        np_x = np.sum(fp_a, axis=1) * dv_p
        nm_x = np.sum(fm_a, axis=1) * dv_m
        phi_k = np.fft.rfft(np_x - nm_x - f_e) / denom_k
        phi_k[0] = 0.0
        phi = np.fft.irfft(phi_k, n=Nx)
        if f_e > 1e-10:
            for _ in range(3):
                ep = np.exp(phi / gamma_p)
                ne_x = f_e * ep / np.mean(ep)
                pk2 = np.fft.rfft(np_x - nm_x - ne_x + (f_e / gamma_p) * phi) / denom_k
                pk2[0] = 0.0
                phi2 = np.fft.irfft(pk2, n=Nx)
                if np.max(np.abs(phi2 - phi)) < 1e-12:
                    phi, phi_k = phi2, pk2
                    break
                phi, phi_k = phi2, pk2
        E = np.fft.irfft(-1j * kx * phi_k, n=Nx)
        return E, phi, np_x, nm_x

    nsteps = int(round(tmax / dt))
    samp = max(1, nsteps // 360)
    ts, E2s, Em2s, Vps, Vms, Rps, Rms, Res, Tps, Tms = [[] for _ in range(10)]
    for step in range(nsteps + 1):
        E, phi, np_x, nm_x = solve_E(fp, fm)
        if step % samp == 0:
            nm_p, nm_m = np.mean(np_x), np.mean(nm_x)
            vp_m = np.mean(np.sum(fp * vp[None, :], axis=1) * dv_p) / nm_p
            vm_m = np.mean(np.sum(fm * vm[None, :], axis=1) * dv_m) / nm_m
            tp_m = np.mean(np.sum(fp * (vp[None, :] - vp_m)**2, axis=1) * dv_p) / nm_p
            tm_m = (1.0 / M_r) * np.mean(np.sum(fm * (vm[None, :] - vm_m)**2, axis=1) * dv_m) / nm_m
            ep = np.exp(phi / gamma_p)
            ne_x = f_e * ep / np.mean(ep)
            ts.append(step * dt)
            E2s.append(0.5 * np.mean(E**2))
            Em2s.append(np.abs(np.fft.rfft(E)[2]) / Nx)
            Vps.append(vp_m)
            Vms.append(vm_m)
            Rps.append(np.mean(np_x * E))
            Rms.append(-np.mean(nm_x * E))
            Res.append(-np.mean(ne_x * E))
            Tps.append(tp_m)
            Tms.append(tm_m)
        if step == nsteps:
            break
        fp = np.fft.irfft(np.fft.rfft(fp, axis=0) * shift_xp, n=Nx, axis=0)
        fm = np.fft.irfft(np.fft.rfft(fm, axis=0) * shift_xm, n=Nx, axis=0)
        E, _, _, _ = solve_E(fp, fm)
        fp = np.fft.irfft(np.fft.rfft(fp, axis=1) * np.exp(-1j * kv_p[None, :] * (E[:, None] * dt)), n=Nv, axis=1)
        fm = np.fft.irfft(np.fft.rfft(fm, axis=1) * np.exp(+1j * kv_m[None, :] * (M_r * E[:, None] * dt)), n=Nv, axis=1)
        fp = np.fft.irfft(np.fft.rfft(fp, axis=0) * shift_xp, n=Nx, axis=0)
        fm = np.fft.irfft(np.fft.rfft(fm, axis=0) * shift_xm, n=Nx, axis=0)

    ts, E2s, Em2s, Vps, Vms, Rps, Rms, Res, Tps, Tms = map(np.array, [ts, E2s, Em2s, Vps, Vms, Rps, Rms, Res, Tps, Tms])
    k2 = 4.0 * np.pi / L
    w_lin = solve_disp_ad(k2, alpha, Vp0, Vm0, gamma_p, M_r, tau)
    g_lin = np.imag(w_lin) if w_lin is not None else 0.0
    ipk = int(np.argmax(E2s))
    epk = Em2s[ipk]
    g_sim, ql_sim, ql_th = np.nan, np.nan, np.nan
    if epk > 50.0 * Em2s[0] and w_lin is not None:
        mask = (np.arange(len(ts)) < ipk) & (Em2s > 1e-3 * epk) & (Em2s < 3e-2 * epk)
        if np.sum(mask) >= 5:
            g_sim = np.polyfit(ts[mask], np.log(Em2s[mask]), 1)[0]
            ql_sim = np.median(Rps[mask] / E2s[mask])
            chi_p = -(1.0 / (2.0 * k2**2)) * Zp_safe((w_lin - k2 * Vp0) / (np.sqrt(2.0) * k2))
            ql_th = 2.0 * k2 * np.imag(chi_p)
    return {
        "k2": k2, "g_lin": g_lin, "g_sim": g_sim, "ql_th": ql_th, "ql_sim": ql_sim,
        "E2_peak": np.max(E2s), "R_peak": np.max(np.abs(Rps)),
        "Vp0": Vps[0], "Vp_end": Vps[-1], "Vm0": Vms[0], "Vm_end": Vms[-1],
        "Tp_end": Tps[-1], "Tm_end": Tms[-1],
        "mom_bal_err": np.max(np.abs(Rps + Rms + Res)),
    }


def _prep_x_sl_stencil(Nx, v, dx, dt, f_left, f_right):
    """Precompute constant semi-Lagrangian cubic Hermite x-advection stencil."""
    Nv = len(v)
    idx = np.arange(Nx)[:, None] - ((v * dt) / dx)[None, :]
    in_left = idx <= 0.0
    in_right = idx >= Nx - 1.0
    i0 = np.floor(np.clip(idx, 0.0, Nx - 1.000001)).astype(int)
    s = np.clip(idx - i0, 0.0, 1.0)
    im1 = np.clip(i0 - 1, 0, Nx - 1)
    ip1 = np.clip(i0 + 1, 0, Nx - 1)
    ip2 = np.clip(i0 + 2, 0, Nx - 1)
    jv = np.arange(Nv)[None, :]
    s2 = s * s
    s3 = s2 * s
    h00 = 2.0 * s3 - 3.0 * s2 + 1.0
    h10 = s3 - 2.0 * s2 + s
    h01 = -2.0 * s3 + 3.0 * s2
    h11 = s3 - s2
    wm1 = -0.5 * h10
    w0 = h00 - 0.5 * h11
    wp1 = h01 + 0.5 * h10
    wp2 = 0.5 * h11
    # Flat indices for fast 1D gather
    fm1_idx = (im1 * Nv + jv).ravel()
    f0_idx = (i0 * Nv + jv).ravel()
    fp1_idx = (ip1 * Nv + jv).ravel()
    fp2_idx = (ip2 * Nv + jv).ravel()
    in_mask = in_left | in_right
    bval = np.where(in_left, f_left[None, :], f_right[None, :])
    return (Nx, Nv, fm1_idx, f0_idx, fp1_idx, fp2_idx, wm1, w0, wp1, wp2, in_mask, bval)


def _apply_x_sl(f, st):
    """Apply precomputed conservative semi-Lagrangian cubic Hermite x-advection stencil."""
    Nx, Nv, fm1_i, f0_i, fp1_i, fp2_i, wm1, w0, wp1, wp2, in_mask, bval = st
    ff = f.ravel()
    val = (
        wm1 * ff[fm1_i].reshape(Nx, Nv)
        + w0 * ff[f0_i].reshape(Nx, Nv)
        + wp1 * ff[fp1_i].reshape(Nx, Nv)
        + wp2 * ff[fp2_i].reshape(Nx, Nv)
    )
    val[in_mask] = bval[in_mask]
    return val


def _advect_v_sl(f, dv, a_x, dt, row_off, j_grid):
    """Conservative semi-Lagrangian cubic Hermite v-advection using flat gather."""
    Nx, Nv = f.shape
    idx = j_grid - ((a_x * dt) / dv)[:, None]
    out_b = (idx < 0.0) | (idx >= Nv - 1.0)
    i0 = np.floor(np.clip(idx, 0.0, Nv - 1.000001)).astype(int)
    s = np.clip(idx - i0, 0.0, 1.0)
    im1 = np.clip(i0 - 1, 0, Nv - 1)
    ip1 = np.clip(i0 + 1, 0, Nv - 1)
    ip2 = np.clip(i0 + 2, 0, Nv - 1)
    ff = f.ravel()
    fm1 = ff[(row_off + im1).ravel()].reshape(Nx, Nv)
    f0 = ff[(row_off + i0).ravel()].reshape(Nx, Nv)
    fp1 = ff[(row_off + ip1).ravel()].reshape(Nx, Nv)
    fp2 = ff[(row_off + ip2).ravel()].reshape(Nx, Nv)
    s2 = s * s
    s3 = s2 * s
    h10 = s3 - 2.0 * s2 + s
    h11 = s3 - s2
    val = (2.0 * s3 - 3.0 * s2 + 1.0 - 0.5 * h11) * f0 + (-0.5 * h10) * fm1 + (-2.0 * s3 + 3.0 * s2 + 0.5 * h10) * fp1 + (0.5 * h11) * fp2
    val[out_b] = 0.0
    return val


def run_vlasov_poisson_open(Vp0, Vm0, alpha=5.0, gamma_p=40.0, M_r=2.0, tau=1.0,
                            L=120.0, Nx=161, Nv=180, dt=0.12, tmax=700.0, t_avg_start=200.0, seed_amp=1e-4):
    """
    Self-consistent kinetic open-boundary 1D-1V Vlasov-Poisson transition layer on x in [0, L]
    with Dirichlet potentials phi(0) = phi(L) = 0 and smooth two-sided drifting-Maxwellian
    inflows matching the exact laminar equilibrium (phi=0, E=0, V+=Vp0, V-=Vm0, T+=T-=1).
    ZERO free friction parameters; wide velocity domain (+/- 12 v_th) and unclipped cubic
    Hermite semi-Lagrangian advection ensure < 0.4% momentum-balance residuals and < 1e-3
    velocity-boundary leakage.
    """
    f_e = 1.0 / (1.0 + alpha)
    f_m = alpha / (1.0 + alpha)
    x = np.linspace(0.0, L, Nx)
    dx = x[1] - x[0]
    v_th_p, v_th_m = 1.0, np.sqrt(M_r / tau)
    vp = np.linspace(Vp0 - 12.0 * v_th_p, Vp0 + 12.0 * v_th_p, Nv)
    vm = np.linspace(Vm0 - 12.0 * v_th_m, Vm0 + 12.0 * v_th_m, Nv)
    dv_p, dv_m = vp[1] - vp[0], vm[1] - vm[0]

    Mp = np.exp(-0.5 * ((vp - Vp0) / v_th_p) ** 2)
    Mp /= np.sum(Mp) * dv_p
    Mm = np.exp(-0.5 * ((vm - Vm0) / v_th_m) ** 2)
    Mm *= f_m / (np.sum(Mm) * dv_m)

    pert = seed_amp * np.sin(np.pi * x / L) * (
        np.cos(2.0 * np.pi * 5.0 * x / L) + 0.5 * np.cos(2.0 * np.pi * 7.0 * x / L + 1.0)
    )
    fp = (1.0 + pert[:, None]) * Mp[None, :]
    fm = (1.0 - pert[:, None]) * Mm[None, :]

    Nint = Nx - 2
    ab = np.zeros((3, Nint))
    ab[0, 1:] = -1.0 / dx**2
    ab[1, :] = 2.0 / dx**2 + f_e / gamma_p
    ab[2, :-1] = -1.0 / dx**2
    phi = np.zeros(Nx)

    # Precompute constant x-advection stencils & v-advection index helpers
    st_xp = _prep_x_sl_stencil(Nx, vp, dx, 0.5 * dt, Mp, Mp)
    st_xm = _prep_x_sl_stencil(Nx, vm, dx, 0.5 * dt, Mm, Mm)
    row_off = (np.arange(Nx) * Nv)[:, None]
    j_grid = np.arange(Nv, dtype=float)[None, :]

    def solve_poisson(fp_a, fm_a, phi_g):
        np_x = np.sum(fp_a, axis=1) * dv_p
        nm_x = np.sum(fm_a, axis=1) * dv_m
        p = phi_g.copy()
        for _ in range(5):
            ne_x = f_e * np.exp(np.clip(p / gamma_p, -50.0, 50.0))
            rhs = (np_x - nm_x - ne_x)[1:-1] + (f_e / gamma_p) * p[1:-1]
            p_new = np.zeros(Nx)
            p_new[1:-1] = solve_banded((1, 1), ab, rhs)
            if np.max(np.abs(p_new - p)) < 1e-11:
                p = p_new
                break
            p = p_new
        E = np.empty_like(p)
        E[1:-1] = -(p[2:] - p[:-2]) / (2.0 * dx)
        E[0] = -(p[1] - p[0]) / dx
        E[-1] = -(p[-1] - p[-2]) / dx
        return p, E, np_x, nm_x

    nsteps = int(round(tmax / dt))
    cnt = 0
    s_phi = np.zeros(Nx)
    s_E = np.zeros(Nx)
    s_E2 = np.zeros(Nx)
    s_np = np.zeros(Nx)
    s_nm = np.zeros(Nx)
    s_gp = np.zeros(Nx)
    s_gm = np.zeros(Nx)
    s_Pip = np.zeros(Nx)
    s_Pim = np.zeros(Nx)
    s_npE = np.zeros(Nx)
    s_nmE = np.zeros(Nx)
    gp0_r = gm0_r = t0_r = None
    gp1_r = gm1_r = t1_r = None
    max_edge_p = max_edge_m = 0.0

    for step in range(nsteps):
        fp = _apply_x_sl(fp, st_xp)
        fm = _apply_x_sl(fm, st_xm)
        phi, E, np_x, nm_x = solve_poisson(fp, fm, phi)
        fp = _advect_v_sl(fp, dv_p, +E, dt, row_off, j_grid)
        fm = _advect_v_sl(fm, dv_m, -M_r * E, dt, row_off, j_grid)
        fp = _apply_x_sl(fp, st_xp)
        fm = _apply_x_sl(fm, st_xm)

        t_now = (step + 1) * dt
        if t_now >= t_avg_start and (step % 2 == 0):
            phi, E, np_x, nm_x = solve_poisson(fp, fm, phi)
            max_edge_p = max(max_edge_p, float(np.max(np.abs(fp[:, [0, -1]]))))
            max_edge_m = max(max_edge_m, float(np.max(np.abs(fm[:, [0, -1]]))))
            gp = np.sum(fp * vp[None, :], axis=1) * dv_p
            gm = np.sum(fm * vm[None, :], axis=1) * dv_m
            Pip = np.sum(fp * (vp[None, :] ** 2), axis=1) * dv_p
            Pim = (1.0 / M_r) * np.sum(fm * (vm[None, :] ** 2), axis=1) * dv_m
            if gp0_r is None:
                gp0_r, gm0_r, t0_r = gp.copy(), gm.copy(), t_now
            gp1_r, gm1_r, t1_r = gp, gm, t_now
            s_phi += phi; s_E += E; s_E2 += E**2
            s_np += np_x; s_nm += nm_x; s_gp += gp; s_gm += gm
            s_Pip += Pip; s_Pim += Pim; s_npE += np_x * E; s_nmE += nm_x * E
            cnt += 1

    m_phi = s_phi / cnt; m_E = s_E / cnt
    dE_rms = np.sqrt(np.maximum(s_E2 / cnt - m_E**2, 0.0))
    m_np = s_np / cnt; m_nm = s_nm / cnt
    m_Vp = (s_gp / cnt) / m_np; m_Vm = (s_gm / cnt) / m_nm
    R_p = s_npE / cnt - m_np * m_E
    R_m = -(s_nmE / cnt - m_nm * m_E)
    dPip_dx = np.gradient(s_Pip / cnt, dx)
    dPim_dx = np.gradient(s_Pim / cnt, dx)
    dgp_dt = (gp1_r - gp0_r) / (t1_r - t0_r)
    dgm_dt = (1.0 / M_r) * (gm1_r - gm0_r) / (t1_r - t0_r)

    sl = slice(Nx // 5, 4 * Nx // 5)
    dV_lam = Vm0 - Vp0
    dV_sim = float(np.mean(m_Vm[sl] - m_Vp[sl]))
    dphi_int = float(m_phi[4 * Nx // 5] - m_phi[Nx // 5])
    res_p = float(np.mean(dgp_dt[sl] + dPip_dx[sl] - m_np[sl] * m_E[sl] - R_p[sl]))
    res_m = float(np.mean(dgm_dt[sl] + dPim_dx[sl] + m_nm[sl] * m_E[sl] - R_m[sl]))
    return {
        "Vp_lam": Vp0, "Vm_lam": Vm0, "dV_lam": dV_lam,
        "Vp_sim": float(np.mean(m_Vp[sl])), "Vm_sim": float(np.mean(m_Vm[sl])),
        "dV_sim": dV_sim, "dV_pct": 100.0 * (dV_sim / dV_lam - 1.0),
        "E_int": float(np.mean(m_E[sl])), "dphi_int": dphi_int,
        "dE_rms": float(np.mean(dE_rms[sl])), "E_wave": float(0.5 * np.mean(dE_rms[sl]**2)),
        "R_p": float(np.mean(R_p[sl])), "R_m": float(np.mean(R_m[sl])),
        "n_p": float(np.mean(m_np[sl])), "n_m": float(np.mean(m_nm[sl])),
        "mom_res_p": res_p, "mom_res_m": res_m,
        "edge_p": max_edge_p, "edge_m": max_edge_m,
    }


def run_module_5():
    print("=" * 78)
    print("MODULE 5: Nonlinear 1D-1V Vlasov-Poisson (5A Periodic QL + 5B Open-Boundary)")
    print("=" * 78)
    print("  5A. Periodic 1D-1V Vlasov-Poisson Quasilinear & Nonlinear Verification (O2+/O-, alpha=5):")
    r1 = run_vlasov_poisson_periodic(alpha=5.0, Vp0=-np.sqrt(2.0), Vm0=+2.0, dt=0.1, tmax=380.0, eps_pert=1e-5)
    drop1 = 100.0 * (1.0 - (r1["Vm_end"] - r1["Vp_end"]) / (r1["Vm0"] - r1["Vp0"]))
    print(f"    Case 1 (Bohm counterstreaming, V+=-1.414, V-=+2.000):")
    print(f"      g_lin={r1['g_lin']:.5f}, g_sim={r1['g_sim']:.5f} (err={100*abs(r1['g_sim']-r1['g_lin'])/r1['g_lin']:.2f}%)")
    print(f"      QL R_+/E_wave: theory={r1['ql_th']:.4f}, sim={r1['ql_sim']:.4f} (err={100*abs(r1['ql_sim']-r1['ql_th'])/r1['ql_th']:.2f}%)")
    print(f"      V+: {r1['Vp0']:+.4f}->{r1['Vp_end']:+.4f}, V-: {r1['Vm0']:+.4f}->{r1['Vm_end']:+.4f}, dV drop={drop1:.1f}%, R_peak={r1['R_peak']:.4e}")
    print(f"      Action-reaction max|R++R-+Re| = {r1['mom_bal_err']:.2e}, Heating T+/T+0={r1['Tp_end']:.2f}, T-/T-0={r1['Tm_end']:.2f}")
    assert abs(r1["g_sim"] - r1["g_lin"]) / r1["g_lin"] < 0.04
    assert abs(r1["ql_sim"] - r1["ql_th"]) / r1["ql_th"] < 0.02
    assert r1["mom_bal_err"] < 1e-13 and drop1 > 40.0

    r2 = run_vlasov_poisson_periodic(alpha=5.0, Vp0=-2.0, Vm0=+3.0, dt=0.05, tmax=120.0, eps_pert=1e-5)
    drop2 = 100.0 * (1.0 - (r2["Vm_end"] - r2["Vp_end"]) / (r2["Vm0"] - r2["Vp0"]))
    print(f"    Case 2 (DL counterstreaming, V+=-2.000, V-=+3.000):")
    print(f"      g_lin={r2['g_lin']:.5f}, g_sim={r2['g_sim']:.5f} (err={100*abs(r2['g_sim']-r2['g_lin'])/r2['g_lin']:.2f}%)")
    print(f"      QL R_+/E_wave: theory={r2['ql_th']:.4f}, sim={r2['ql_sim']:.4f} (err={100*abs(r2['ql_sim']-r2['ql_th'])/r2['ql_th']:.2f}%)")
    print(f"      V+: {r2['Vp0']:+.4f}->{r2['Vp_end']:+.4f}, V-: {r2['Vm0']:+.4f}->{r2['Vm_end']:+.4f}, dV drop={drop2:.1f}%, R_peak={r2['R_peak']:.4e}")
    print(f"      Action-reaction max|R++R-+Re| = {r2['mom_bal_err']:.2e}, Heating T+/T+0={r2['Tp_end']:.2f}, T-/T-0={r2['Tm_end']:.2f}")
    assert abs(r2["g_sim"] - r2["g_lin"]) / r2["g_lin"] < 0.01
    assert abs(r2["ql_sim"] - r2["ql_th"]) / r2["ql_th"] < 0.01
    assert r2["mom_bal_err"] < 1e-13 and drop2 > 35.0

    r3 = run_vlasov_poisson_periodic(alpha=5.0, Vp0=0.0, Vm0=+2.0, L=40.0, dt=0.15, tmax=120.0, eps_pert=1e-3)
    drop3 = 100.0 * abs(1.0 - (r3["Vm_end"] - r3["Vp_end"]) / (r3["Vm0"] - r3["Vp0"]))
    print(f"    Case 3 (Stable stagnant-+ control, V+=0.0, V-=+2.0): E2_peak={r3['E2_peak']:.3e}, R_peak={r3['R_peak']:.3e}, dV change={drop3:.4f}%")
    assert r3["E2_peak"] < 1e-5 and r3["R_peak"] < 1e-6 and drop3 < 1e-3

    # 5B: Open-Boundary 1D-1V Vlasov-Poisson (ZERO free parameters, IDENTICAL BCs vs laminar phi=0, E=0!)
    dV_c = penrose_dVc(5.0, 40.0, 2.0, 1.0)
    print(f"\n  5B. Open-Boundary 1D-1V Vlasov-Poisson Transition Layer (O2+/O-, alpha=5, dV_c={dV_c:.4f} c_+; ZERO free K_IEF, IDENTICAL BCs):")
    o_ctrlA = run_vlasov_poisson_open(0.0, +2.0, L=120.0, Nx=161, Nv=180, dt=0.12, tmax=200.0, t_avg_start=120.0)
    o_ctrlB = run_vlasov_poisson_open(-1.0, +1.5, L=120.0, Nx=161, Nv=180, dt=0.12, tmax=200.0, t_avg_start=120.0)
    o_bohm = run_vlasov_poisson_open(-np.sqrt(2.0), +2.0, L=160.0, Nx=201, Nv=180, dt=0.12, tmax=900.0, t_avg_start=400.0)
    o_dl = run_vlasov_poisson_open(-2.0, +3.0, L=120.0, Nx=161, Nv=180, dt=0.12, tmax=700.0, t_avg_start=200.0)

    for lbl, o in [
        ("Control A (stagnant +, V+=0, V-=+2)  ", o_ctrlA),
        ("Control B (sub-thresh, V+=-1, V-=1.5)", o_ctrlB),
        ("Active 1  (Bohm, V+=-sqrt2, V-=+2)   ", o_bohm),
        ("Active 2  (DL,   V+=-2.0,   V-=+3)   ", o_dl),
    ]:
        print(f"    {lbl}: V+={o['Vp_lam']:+.3f}->{o['Vp_sim']:+.3f}, V-={o['Vm_lam']:+.3f}->{o['Vm_sim']:+.3f}, dV={o['dV_lam']:.3f}->{o['dV_sim']:.3f} ({o['dV_pct']:+6.2f}%)")
        print(f"      <E>={o['E_int']:+.5f} (dphi_int={o['dphi_int']:+.3f}) | <R_+>={o['R_p']:+.3e}, <R_->={o['R_m']:+.3e} | mom_res=({o['mom_res_p']:+.2e}, {o['mom_res_m']:+.2e}) | edge=({o['edge_p']:.1e}, {o['edge_m']:.1e})")

    assert abs(o_ctrlA["dV_pct"]) < 1e-2 and abs(o_ctrlA["R_p"]) < 1e-8 and abs(o_ctrlA["E_int"]) < 1e-6
    assert abs(o_ctrlB["dV_pct"]) < 1e-2 and abs(o_ctrlB["R_p"]) < 1e-8 and abs(o_ctrlB["E_int"]) < 1e-6
    assert o_bohm["dV_pct"] < -25.0 and o_bohm["R_p"] > 4e-3 and o_bohm["E_int"] < -4e-3
    assert o_dl["dV_pct"] < -30.0 and o_dl["R_p"] > 1.5e-2 and o_dl["E_int"] < -1.5e-2
    # Strict momentum conservation (< 1% of R_+) and negligible velocity-boundary leakage (< 1e-3)
    assert abs(o_bohm["mom_res_p"]) / o_bohm["R_p"] < 0.01 and abs(o_bohm["mom_res_m"]) / abs(o_bohm["R_m"]) < 0.01
    assert abs(o_dl["mom_res_p"]) / o_dl["R_p"] < 0.01 and abs(o_dl["mom_res_m"]) / abs(o_dl["R_m"]) < 0.01
    assert o_bohm["edge_p"] < 1e-6 and o_dl["edge_p"] < 1e-3
    # Action-reaction balance in turbulent open-boundary interior
    assert abs(o_bohm["R_p"] + o_bohm["R_m"]) / o_bohm["R_p"] < 0.03
    assert abs(o_dl["R_p"] + o_dl["R_m"]) / o_dl["R_p"] < 0.03

    # Extract inflow-referenced steady-turbulence secant friction coefficients k_IEF = <R_+>/(<n_->*(dV_in - dV_c)).
    # Note: because saturated turbulent friction grows sub-linearly with inflow excess drift (and nonlinear
    # trapping clamps the interior <dV> to <= dV_c), Bohm's small inflow excess (0.313 c_+) yields a larger
    # secant slope than DL's large excess (1.899 c_+), bracketing intermediate excess drifts (e.g. Module 6B).
    dv_ex_bohm = o_bohm["dV_lam"] - dV_c
    dv_ex_dl = o_dl["dV_lam"] - dV_c
    k_ief_bohm = o_bohm["R_p"] / (o_bohm["n_m"] * dv_ex_bohm)
    k_ief_dl = o_dl["R_p"] / (o_dl["n_m"] * dv_ex_dl)
    print(f"    Extracted kinetic steady-turbulence secant friction coefficients (units omega_p+):")
    print(f"      DL   (dV_in-dV_c={dv_ex_dl:.3f}, <n_->={o_dl['n_m']:.3f}): k_IEF^DL   = {k_ief_dl:.4e} omega_p+")
    print(f"      Bohm (dV_in-dV_c={dv_ex_bohm:.3f}, <n_->={o_bohm['n_m']:.3f}): k_IEF^Bohm = {k_ief_bohm:.4e} omega_p+")
    print("  [PASS] Module 5 verified.\n")
    return k_ief_dl, k_ief_bohm


# ============================================================================
# MODULE 6: Self-Consistent 1D Boundary-Layer Fluid-IEF Profiles (Derived k_IEF,
#           Identical BCs) & Charge-Exchange Joule-Heating Stability Check
# ============================================================================
def solve_counterstreaming_column_bvp(alpha=10.0, M_r=2.0, tau=1.0, gamma_p=40.0, nu_n=0.5, K_ief=0.0):
    """Exact 1D volume-sourced DC-biased electronegative column BVP (cathode at 0, anode at 1)."""
    f_e = 1.0 / (1.0 + alpha)
    dV_c = penrose_dVc(alpha, gamma_p, M_r, tau)
    nu_p, nu_m = nu_n, nu_n * np.sqrt(M_r)

    def shoot_mid(S0, rS, eps_stop=1e-4):
        def rhs(xi, y):
            n_p, eta = y
            ne = f_e * np.exp(np.clip(eta / gamma_p, -50, 50))
            n_m = n_p - ne
            if n_p <= 1e-6 or n_m <= 1e-6:
                return [0.0, 0.0]
            gp, gm = -S0 * (1.0 - xi), +rS * S0 * xi
            Vp, Vm = gp / n_p, gm / n_m
            R_ief = K_ief * n_m * max(0.0, (Vm - Vp) - dV_c)
            a11, a12 = 1.0 - Vp**2, n_p
            b1 = -2.0 * S0 * Vp - nu_p * gp + R_ief
            cm = 1.0 / tau - (Vm**2) / M_r
            a21, a22 = cm, -n_m - (ne / gamma_p) * cm
            b2 = -(2.0 / M_r) * (rS * S0) * Vm - (nu_m / M_r) * gm - R_ief
            det = a11 * a22 - a12 * a21
            if det >= -1e-9:
                return [0.0, 0.0]
            return [(b1 * a22 - a12 * b2) / det, (a11 * b2 - b1 * a21) / det]

        def det_ev(xi, y):
            n_p, eta = y
            ne = f_e * np.exp(np.clip(eta / gamma_p, -50, 50))
            n_m = max(n_p - ne, 1e-9)
            Vp = -S0 * (1.0 - xi) / max(n_p, 1e-9)
            Vm = +rS * S0 * xi / n_m
            cm = 1.0 / tau - (Vm**2) / M_r
            det = (1.0 - Vp**2) * (-n_m - (ne / gamma_p) * cm) - n_p * cm
            return -det - eps_stop
        det_ev.terminal = True
        det_ev.direction = -1
        sR = solve_ivp(rhs, [0.5, 1.5], [1.0, 0.0], events=det_ev, rtol=1e-9, atol=1e-11, max_step=0.01)
        sL = solve_ivp(rhs, [0.5, -0.5], [1.0, 0.0], events=det_ev, rtol=1e-9, atol=1e-11, max_step=0.01)
        return sL.t[-1], sR.t[-1], sL, sR

    def resid(p):
        if p[0] <= 0.05 or p[1] <= 0.1:
            return [10.0, 10.0]
        xL, xR, _, _ = shoot_mid(p[0], p[1])
        return [xL, xR - 1.0]

    sol = root(resid, [1.0, np.sqrt(M_r) * (0.8 if M_r < 5 else 0.5)], method="hybr", tol=1e-7)
    S0, rS = sol.x
    _, _, sL, sR = shoot_mid(S0, rS)
    xi = np.concatenate([sL.t[::-1], sR.t[1:]])
    n_p = np.concatenate([sL.y[0, ::-1], sR.y[0, 1:]])
    eta = np.concatenate([sL.y[1, ::-1], sR.y[1, 1:]])
    n_m = n_p - f_e * np.exp(eta / gamma_p)
    Vp, Vm = -S0 * (1.0 - xi) / n_p, +rS * S0 * xi / n_m
    return {"S0": S0, "rS": rS, "dV_c": dV_c, "max_dV": np.max(Vm - Vp),
            "Vp0": Vp[0], "Vm1": Vm[-1], "dEta": eta[-1] - eta[0]}


def run_driven_bgk_stability_check(E0_mag=0.024, nu_n=0.015, alpha=5.0, gamma_p=40.0, M_r=2.0, tau=1.0):
    """
    1D-1V Vlasov-BGK-Poisson under uniform DC electric field E_ext = -E0_mag with
    stationary-neutral charge-exchange collisions: verifies Joule heating T_s = T_0 + m_s V_s^2
    and unimodal IVDF stability (R_+ ~ 0 even when laminar dV > isothermal dV_c).
    """
    f_e, f_m = 1.0 / (1.0 + alpha), alpha / (1.0 + alpha)
    nu_p, nu_m = nu_n, nu_n * np.sqrt(M_r)
    Vp_lam, Vm_lam = -E0_mag / nu_p, +M_r * E0_mag / nu_m
    Nx, Nv, L, dt, tmax = 48, 224, 60.0, 0.15, 650.0
    dx = L / Nx
    x = np.arange(Nx) * dx
    kx = 2.0 * np.pi * np.fft.rfftfreq(Nx, d=dx)
    v_th_p, v_th_m = 1.0, np.sqrt(M_r / tau)
    vp = np.linspace(-18.0 * v_th_p, 12.0 * v_th_p, Nv, endpoint=False)
    vm = np.linspace(-12.0 * v_th_m, 18.0 * v_th_m, Nv, endpoint=False)
    dv_p, dv_m = vp[1] - vp[0], vm[1] - vm[0]
    kv_p = 2.0 * np.pi * np.fft.rfftfreq(Nv, d=dv_p)
    kv_m = 2.0 * np.pi * np.fft.rfftfreq(Nv, d=dv_m)

    M0_p = np.exp(-0.5 * (vp / v_th_p) ** 2); M0_p /= np.sum(M0_p) * dv_p
    M0_m = np.exp(-0.5 * (vm / v_th_m) ** 2); M0_m /= np.sum(M0_m) * dv_m
    rng = np.random.default_rng(11)
    pert = sum(1e-4 * np.cos(2.0 * np.pi * m * x / L + rng.uniform(0, 2 * np.pi)) for m in range(1, 7))
    fp = (1.0 + pert[:, None]) * np.exp(-0.5 * ((vp[None, :] - Vp_lam) / v_th_p) ** 2)
    fp /= np.mean(np.sum(fp, axis=1) * dv_p)
    fm = f_m * (1.0 - pert[:, None]) * np.exp(-0.5 * ((vm[None, :] - Vm_lam) / v_th_m) ** 2)
    fm *= f_m / np.mean(np.sum(fm, axis=1) * dv_m)

    shift_xp = np.exp(-1j * kx[:, None] * vp[None, :] * (0.5 * dt))
    shift_xm = np.exp(-1j * kx[:, None] * vm[None, :] * (0.5 * dt))
    denom_k = kx**2 + f_e / gamma_p; denom_k[0] = 1.0
    ep_bgk, em_bgk = np.exp(-0.5 * nu_p * dt), np.exp(-0.5 * nu_m * dt)

    def solve_dE(fp_a, fm_a):
        np_x, nm_x = np.sum(fp_a, axis=1) * dv_p, np.sum(fm_a, axis=1) * dv_m
        phi_k = np.fft.rfft(np_x - nm_x - f_e) / denom_k; phi_k[0] = 0.0
        dE = np.fft.irfft(-1j * kx * phi_k, n=Nx)
        return dE, np_x, nm_x

    nsteps = int(round(tmax / dt))
    cnt = 0
    s_Rp = s_Tp = s_Tm = s_E2 = 0.0
    for step in range(nsteps):
        np_x, nm_x = np.sum(fp, axis=1) * dv_p, np.sum(fm, axis=1) * dv_m
        fp = ep_bgk * fp + (1.0 - ep_bgk) * np_x[:, None] * M0_p[None, :]
        fm = em_bgk * fm + (1.0 - em_bgk) * nm_x[:, None] * M0_m[None, :]
        fp = np.fft.irfft(np.fft.rfft(fp, axis=0) * shift_xp, n=Nx, axis=0)
        fm = np.fft.irfft(np.fft.rfft(fm, axis=0) * shift_xm, n=Nx, axis=0)
        dE, _, _ = solve_dE(fp, fm)
        Etot = -E0_mag + dE
        fp = np.fft.irfft(np.fft.rfft(fp, axis=1) * np.exp(-1j * kv_p[None, :] * (Etot[:, None] * dt)), n=Nv, axis=1)
        fm = np.fft.irfft(np.fft.rfft(fm, axis=1) * np.exp(+1j * kv_m[None, :] * (M_r * Etot[:, None] * dt)), n=Nv, axis=1)
        fp = np.fft.irfft(np.fft.rfft(fp, axis=0) * shift_xp, n=Nx, axis=0)
        fm = np.fft.irfft(np.fft.rfft(fm, axis=0) * shift_xm, n=Nx, axis=0)
        np_x, nm_x = np.sum(fp, axis=1) * dv_p, np.sum(fm, axis=1) * dv_m
        fp = ep_bgk * fp + (1.0 - ep_bgk) * np_x[:, None] * M0_p[None, :]
        fm = em_bgk * fm + (1.0 - em_bgk) * nm_x[:, None] * M0_m[None, :]
        if (step + 1) * dt >= 0.6 * tmax and (step % 5 == 0):
            dE, np_x, nm_x = solve_dE(fp, fm)
            vp_m = np.mean(np.sum(fp * vp[None, :], axis=1) * dv_p) / np.mean(np_x)
            vm_m = np.mean(np.sum(fm * vm[None, :], axis=1) * dv_m) / np.mean(nm_x)
            s_Tp += np.mean(np.sum(fp * (vp[None, :] - vp_m)**2, axis=1) * dv_p) / np.mean(np_x)
            s_Tm += (1.0 / M_r) * np.mean(np.sum(fm * (vm[None, :] - vm_m)**2, axis=1) * dv_m) / np.mean(nm_x)
            s_Rp += np.mean(np_x * dE)
            s_E2 += 0.5 * np.mean(dE**2)
            cnt += 1
    # Verify unimodality of the combined Penrose distribution F_eff(v) = f_+/n_+ + f_m * M_r * f_-/n_-
    v_common = np.linspace(-10.0, 14.0, 600)
    fp_mean = np.mean(fp, axis=0) / np.mean(np.sum(fp, axis=1) * dv_p)
    fm_mean = np.mean(fm, axis=0) / np.mean(np.sum(fm, axis=1) * dv_m)
    F_eff = np.interp(v_common, vp, fp_mean, left=0.0, right=0.0) + f_m * M_r * np.interp(v_common, vm, fm_mean, left=0.0, right=0.0)
    dF = np.diff(F_eff)
    n_minima = int(np.sum((dF[:-1] < 0.0) & (dF[1:] >= 0.0) & (F_eff[1:-1] > 1e-4 * np.max(F_eff))))
    return {
        "dV_lam": Vm_lam - Vp_lam, "Tp": s_Tp / cnt, "Tm": s_Tm / cnt,
        "Tp_analytic": 1.0 + Vp_lam**2, "R_p": s_Rp / cnt, "E_wave": s_E2 / cnt,
        "F_eff_peak_v": float(v_common[np.argmax(F_eff)]), "F_eff_minima": n_minima,
    }


def run_module_6(conv_mTorr, k_ief_dl, k_ief_bohm):
    print("=" * 78)
    print("MODULE 6: 1D Boundary-Layer Fluid-IEF (Kinetic-Derived k_IEF, Identical BCs)")
    print("=" * 78)
    # 6A: Quiescent single-stage volume-sourced O2+/O- column (alpha=10, nu_n=0.5)
    c0 = solve_counterstreaming_column_bvp(alpha=10.0, M_r=2.0, tau=1.0, gamma_p=40.0, nu_n=0.5, K_ief=0.0)
    c50 = solve_counterstreaming_column_bvp(alpha=10.0, M_r=2.0, tau=1.0, gamma_p=40.0, nu_n=0.5, K_ief=50.0)
    print(f"  6A. Quiescent 1D volume-sourced O2+/O- column (a=10, nu_n=0.5):")
    print(f"      max_x(V_- - V_+) = {c0['max_dV']:.4f} c_+ < dV_c = {c0['dV_c']:.4f} c_+ => ZERO IEF (|dS0| = {abs(c50['S0']-c0['S0']):.1e})")
    assert c0["max_dV"] < c0["dV_c"] and abs(c50["S0"] - c0["S0"]) < 1e-10

    # 6B: Supersonic counterstreaming transition layer in PHYSICAL (lambda_D+, omega_p+) units
    #     using kinetic-derived k_IEF directly from Module 5B (ZERO free parameter) vs k_IEF=0
    #     under IDENTICAL boundary conditions: V_-(0)=2.20, U_+(L)=1.60, eta(0)=0, L=120 lD+.
    alpha, M_r, tau, gamma_p, L_phys = 5.0, 2.0, 1.0, 40.0, 120.0
    f_e, f_m = 1.0 / (1.0 + alpha), alpha / (1.0 + alpha)
    dV_c = penrose_dVc(alpha, gamma_p, M_r, tau)

    print(f"\n  6B. Supersonic Counterstreaming Layer in Physical Units (O2+/O-, a=5, L={L_phys:.0f} lD+, n_+=1e16 m^-3):")
    print(f"      IDENTICAL BCs throughout: V_-(0)=2.20 c_+, U_+(L)=1.60 c_+, eta(0)=0 (dV_c={dV_c:.4f} c_+)")
    print(f"      Kinetic-derived friction rates from Module 5B: k_IEF^DL={k_ief_dl:.4e}, k_IEF^Bohm={k_ief_bohm:.4e} wp+")
    print(f"      {'p(mTorr)':>8s} | {'Model':22s} | {'k_IEF/wp+':>10s} | {'U_+(0)':>7s} | {'V_-(L)':>7s} | {'dEta':>7s} | {'<|E|>':>8s} | {'|E|/|E0|':>8s}")

    ratios_5 = {}
    for p_mTorr in [5.0, 10.0, 20.0]:
        nu_p = p_mTorr / conv_mTorr
        nu_m = nu_p * np.sqrt(M_r)
        E0_ref = None
        for lbl_m, k_val in [("No IEF (baseline)", 0.0), ("Derived k_IEF^DL", k_ief_dl), ("Derived k_IEF^Bohm", k_ief_bohm)]:
            def shoot(Up0):
                Gp, Gm = Up0, f_m * 2.20
                def rhs(x, y):
                    Up, Vm, eta = y
                    np_loc, nm_loc = Gp / Up, Gm / Vm
                    ne_loc = f_e * np.exp(np.clip(eta / gamma_p, -50.0, 50.0))
                    R_ief = k_val * nm_loc * max(0.0, Up + Vm - dV_c)
                    Ap = 1.0 / (Up**2 - 1.0)
                    Am = 1.0 / (Vm**2 / M_r - 1.0 / tau)
                    denom = np_loc * Ap + nm_loc * Am - ne_loc / gamma_p
                    deta = (Ap * (nu_p * np_loc * Up + R_ief) + Am * ((nu_m / M_r) * nm_loc * Vm + R_ief)) / denom
                    dUp = (Up / np_loc) * Ap * (-np_loc * deta + nu_p * np_loc * Up + R_ief)
                    dVm = (Vm / nm_loc) * Am * (+nm_loc * deta - (nu_m / M_r) * nm_loc * Vm - R_ief)
                    return [dUp, dVm, deta]
                def stop_s(x, y):
                    return min(y[0] - 1.02, y[1] / np.sqrt(M_r / tau) - 1.02)
                stop_s.terminal = True
                stop_s.direction = -1
                return solve_ivp(rhs, [0.0, L_phys], [Up0, 2.20, 0.0], events=stop_s, rtol=1e-9, atol=1e-11, max_step=1.0)

            def res_u(Up0):
                s = shoot(Up0)
                return -10.0 if s.t[-1] < L_phys - 1e-3 else s.y[0, -1] - 1.60

            us = np.linspace(1.10, 4.5, 65)
            rs = [res_u(u) for u in us]
            solved = False
            for i in range(len(us) - 1):
                if rs[i] * rs[i + 1] < 0.0 and rs[i] > -5.0 and rs[i + 1] > -5.0:
                    Up0_s = brentq(res_u, us[i], us[i + 1], xtol=1e-9)
                    s = shoot(Up0_s)
                    dEta = s.y[2, -1]
                    Eavg = dEta / L_phys
                    if E0_ref is None:
                        E0_ref = Eavg
                    if p_mTorr == 5.0:
                        ratios_5[lbl_m] = Eavg / E0_ref
                    print(f"      {p_mTorr:8.1f} | {lbl_m:22s} | {k_val:10.3e} | {Up0_s:7.4f} | {s.y[1,-1]:7.4f} | {dEta:7.4f} | {Eavg:8.5f} | {Eavg/E0_ref:8.3f}")
                    solved = True
                    break
            assert solved, f"Failed to find supersonic branch at p={p_mTorr}, {lbl_m}"
    assert ratios_5["Derived k_IEF^DL"] > 2.5 and ratios_5["Derived k_IEF^Bohm"] > 4.0

    # 6C: Direct Vlasov-BGK check showing charge-exchange Joule heating stabilizes mobility-limited flows
    bgk = run_driven_bgk_stability_check(E0_mag=0.024, nu_n=0.015)
    print(f"\n  6C. Collisional Mobility-Limited Scope Check (1D-1V Vlasov-BGK-Poisson, |E0|/nu_n=1.60, dV_lam={bgk['dV_lam']:.3f} > dV_c={dV_c:.3f}):")
    print(f"      Charge-exchange Joule heating: T_+/T_0={bgk['Tp']:.3f} (analytic 1+V_+^2={bgk['Tp_analytic']:.3f}), T_-/T_0={bgk['Tm']:.3f}")
    print(f"      Combined Penrose IVDF F_eff(v): peak at v={bgk['F_eff_peak_v']:+.3f} c_+, interior minima={bgk['F_eff_minima']} (strictly unimodal)")
    print(f"      Resulting wave energy E_wave={bgk['E_wave']:.3e}, R_+^IEF={bgk['R_p']:+.3e} => STABLE")
    assert abs(bgk["Tp"] - bgk["Tp_analytic"]) / bgk["Tp_analytic"] < 0.005
    assert bgk["F_eff_minima"] == 0 and abs(bgk["R_p"]) < 1e-10 and bgk["E_wave"] < 1e-9
    print("  [PASS] Module 6 verified.\n")


if __name__ == "__main__":
    t_start = time.time()
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        run_module_1()
        run_module_2_3()
        conv_mTorr = run_module_4()
        k_ief_dl, k_ief_bohm = run_module_5()
        run_module_6(conv_mTorr, k_ief_dl, k_ief_bohm)
    print("=" * 78)
    print(f"ALL 6 VERIFICATION MODULES PASSED WITH ZERO WARNINGS IN {time.time() - t_start:.2f} s.")
    print("=" * 78)
