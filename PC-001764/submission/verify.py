#!/usr/bin/env python3
"""
Verification script for Physics Commons problem PC-001764 (PC-1764):
"Transition from electron to negative-ion sheaths at positive bias"

Reproduces all analytical, numerical, and nonlinear 1D-1V Vlasov-Poisson results
reported in SOLUTION.md using only Python standard library, numpy, and scipy.
No network access. Target runtime < 60 s. Exits 0 if all checks pass.
"""

import time
import warnings
import numpy as np
from scipy.special import wofz, lambertw, erfcx
from scipy.optimize import brentq, root
from scipy.integrate import solve_ivp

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
    # Avoid wofz overflow when Im(xi) is very negative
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
# MODULE 1: Global Current Balance & Geometric Area-Ratio Criterion
# ============================================================================
def wall_positive_bohm(alpha, gamma_m, tau=1.0):
    """Braithwaite-Allen / Sheridan positive-ion presheath drop & wall Bohm flux."""
    def f_sh(eta):
        a_s = alpha * np.exp(-(gamma_m - 1.0) * eta)
        return eta - 0.5 * (1.0 + a_s) / (1.0 + gamma_m * a_s)

    etas = np.linspace(0.5 / gamma_m * 0.99, 0.5001, 600)
    vals = np.array([f_sh(e) for e in etas])
    roots = []
    for i in range(len(etas) - 1):
        if vals[i] * vals[i + 1] <= 0.0:
            roots.append(brentq(f_sh, etas[i], etas[i + 1], xtol=1e-13))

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
        if best is None or cand["flux_cold"] > best["flux_cold"]:
            best = cand
    return best


def find_alpha_BA(gamma_m):
    """Exact Braithwaite-Allen / Sheridan maximum-flux jump electronegativity."""
    def branch_diff(alpha):
        def f_sh(eta):
            a_s = alpha * np.exp(-(gamma_m - 1.0) * eta)
            return eta - 0.5 * (1.0 + a_s) / (1.0 + gamma_m * a_s)
        etas = np.linspace(0.5 / gamma_m * 0.99, 0.5001, 400)
        vals = np.array([f_sh(e) for e in etas])
        roots = [brentq(f_sh, etas[i], etas[i + 1], xtol=1e-13)
                 for i in range(len(etas) - 1) if vals[i] * vals[i + 1] <= 0.0]
        if len(roots) < 3:
            return -1.0 if roots[0] > 0.25 else +1.0
        # Compare lowest-eta (electronegative) flux minus highest-eta (electropositive) flux
        e_lo, e_hi = roots[0], roots[-1]
        def flx(e):
            a_s = alpha * np.exp(-(gamma_m - 1.0) * e)
            return (np.exp(-e) + alpha * np.exp(-gamma_m * e)) * np.sqrt((1.0 + a_s) / (1.0 + gamma_m * a_s))
        return flx(e_lo) - flx(e_hi)

    return brentq(branch_diff, 0.5, 20.0, xtol=1e-10)


def area_ratio_max(alpha, m_p, m_m, gamma_m=40.0, tau=1.0, model="bohm"):
    """Maximum (A_E / A_W)_max(alpha) allowing a monotonic negative sheath at the electrode."""
    wp = wall_positive_bohm(alpha, gamma_m, tau)
    gamma_p = gamma_m / tau
    mu_p = m_p / M_E
    Mr = m_p / m_m
    G_pW = wp["flux_warm"]
    if model == "bohm":
        G_eE = np.exp(-0.5) * np.sqrt(mu_p * (1.0 + 1.0 / gamma_p))
        G_mE = np.exp(-0.5) * alpha * np.sqrt(Mr * (1.0 + tau) / gamma_m)
    else:
        G_eE = np.sqrt(mu_p / (2.0 * np.pi))
        G_mE = alpha * np.sqrt(Mr / (2.0 * np.pi * gamma_m))
    return G_pW / (G_eE + G_mE), G_mE / (G_eE + G_mE)


def global_plasma_potential(alpha, A_ratio, phi_E_Te, m_p, m_m, gamma_m=40.0, tau=1.0):
    """Solve smooth global current balance for plasma potential phi_p / (T_e/e)."""
    gamma_p = gamma_m / tau
    mu_p = m_p / M_E
    Mr = m_p / m_m
    wp = wall_positive_bohm(alpha, gamma_m, tau)
    G_p_bohm = wp["flux_warm"]
    G_p_th = (1.0 + alpha) * np.sqrt(1.0 / (2.0 * np.pi * gamma_p))
    G_e_th = np.sqrt(mu_p / (2.0 * np.pi))
    G_m_th = alpha * np.sqrt(Mr / (2.0 * np.pi * gamma_m))
    G_e_bohm = np.exp(-0.5) * np.sqrt(mu_p * (1.0 + 1.0 / gamma_p))
    G_m_bohm = np.exp(-0.5) * alpha * np.sqrt(Mr * (1.0 + tau) / gamma_m)
    T_eff_p = max(2.0 * wp["eta_s"], 1.0 / gamma_p)

    def j_net(dphi):
        if dphi >= 0.0:
            Gp = G_p_th + (G_p_bohm - G_p_th) * np.tanh(dphi / T_eff_p)
            Ge = G_e_th * np.exp(-min(dphi, 200.0))
            Gm = G_m_th * np.exp(-min(gamma_m * dphi, 200.0))
        else:
            dp = -dphi
            s_neg = np.tanh(gamma_p * dp)
            Gp = G_p_th * np.exp(-min(gamma_p * dp, 200.0))
            Ge = G_e_th + (G_e_bohm - G_e_th) * s_neg
            Gm = G_m_th + (G_m_bohm - G_m_th) * s_neg
        return Gp - Ge - Gm

    phi_p = brentq(lambda pp: j_net(pp) + A_ratio * j_net(pp - phi_E_Te), -2.0, phi_E_Te + 10.0, xtol=1e-12)
    return phi_p, phi_E_Te - phi_p


def run_module_1():
    print("=" * 78)
    print("MODULE 1: Global Current Balance & Geometric Area-Ratio Criterion")
    print("=" * 78)
    for gm in [20.0, 40.0, 60.0]:
        a_ba = find_alpha_BA(gm)
        print(f"  Braithwaite-Allen/Sheridan wall-flux jump (gamma_-={gm:.0f}): alpha_BA = {a_ba:.4f}")
    a_ba40 = find_alpha_BA(40.0)
    assert 4.54 < a_ba40 < 4.56, f"Unexpected alpha_BA(40)={a_ba40}"

    print("\n  (A_E/A_W)_max(alpha) at gamma_-=40, tau=1 (Bohm closure):")
    print(f"  {'Gas':18s} | {'a=0':>8s} | {'a=3.2':>8s} | {'a=10':>8s} | {'a=100':>7s} | {'a=1e3':>7s} | {'a=1e5':>7s} | {'sqrt(m-/m+)':>11s} | {'alpha_flux':>10s}")
    for name, g in GASES.items():
        mp, mm = g["m_p"], g["m_m"]
        a0, _ = area_ratio_max(0.0, mp, mm, 40.0, 1.0)
        a3, _ = area_ratio_max(3.2, mp, mm, 40.0, 1.0)
        a10, _ = area_ratio_max(10.0, mp, mm, 40.0, 1.0)
        a100, _ = area_ratio_max(100.0, mp, mm, 40.0, 1.0)
        a1e3, _ = area_ratio_max(1e3, mp, mm, 40.0, 1.0)
        a1e5, _ = area_ratio_max(1e5, mp, mm, 40.0, 1.0)
        a_flux = np.sqrt((mm / M_E) * 41.0 / 2.0)
        sr_m = np.sqrt(mm / mp)
        print(f"  {name:18s} | {a0:8.5f} | {a3:8.5f} | {a10:8.5f} | {a100:7.4f} | {a1e3:7.4f} | {a1e5:7.4f} | {sr_m:11.4f} | {a_flux:10.1f}")
        assert abs(a0 - np.sqrt(M_E / mp)) / np.sqrt(M_E / mp) < 1e-12
        assert a3 < a0, "Expected non-monotonic pre-BA dip for alpha < alpha_BA"
        assert abs(a1e5 - sr_m) / sr_m < 0.03

    # Exact flip electronegativity alpha_flip where phi_p == phi_E (for e*phi_E/T_e = 15)
    mp_o2, mm_o2 = GASES["O2 (O2+/O-)"]["m_p"], GASES["O2 (O2+/O-)"]["m_m"]
    mp_sf, mm_sf = GASES["SF6 (SF5+/SF6-)"]["m_p"], GASES["SF6 (SF5+/SF6-)"]["m_m"]
    a_flip_med = brentq(lambda a: global_plasma_potential(a, 0.05, 15.0, mp_o2, mm_o2, 40.0, 1.0)[1], 10.0, 100.0, xtol=1e-6)
    a_flip_sym_sf = brentq(lambda a: global_plasma_potential(a, 1.0, 15.0, mp_sf, mm_sf, 40.0, 1.0)[1], 500.0, 5000.0, xtol=1e-4)
    print(f"\n  Exact ion->negative sheath flip at e*phi_E/T_e=15:")
    print(f"    O2 medium electrode (A_E/A_W=0.05):       alpha_flip = {a_flip_med:.2f}")
    print(f"    SF6 (SF5+/SF6-) symmetric (A_E/A_W=1.0):  alpha_flip = {a_flip_sym_sf:.1f}")

    # Small electrode (A_E/A_W = 1e-3, O2, e*phi_E/T_e = 15) stays negatively sheathed for ALL alpha
    pp0, dp0 = global_plasma_potential(0.0, 1e-3, 15.0, mp_o2, mm_o2, 40.0, 1.0)
    pp_inf, dp_inf = global_plasma_potential(1e5, 1e-3, 15.0, mp_o2, mm_o2, 40.0, 1.0)
    print(f"    O2 small electrode (A_E/A_W=1e-3): phi_p/Te = {pp0:.4f} (a=0) -> {pp_inf:.4f} (a=1e5); dphi_s/Te = {dp0:.4f} -> {dp_inf:.4f}")
    assert dp0 > 9.0 and dp_inf > 14.9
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
    # Check generalized negative-sheath Bohm criterion D = 0 identically!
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

    # Child-Langmuir (n_p = 0)
    neg_cl = n_e + n_m
    I_cl = np.concatenate([[0.0], np.cumsum(0.5 * (neg_cl[:-1] + neg_cl[1:]) * dchi)])
    E_cl = np.sqrt(np.maximum(2.0 * I_cl, 0.0))
    inv_Ecl = 1.0 / np.maximum(E_cl[1:], 1e-12)
    l_s_cl = np.sqrt(2.0 * chi[1]) + np.sum(0.5 * (inv_Ecl[:-1] + inv_Ecl[1:]) * np.diff(chi[1:]))

    f_m_int = np.trapezoid(n_m[ie:], xi) / np.trapezoid(n_e[ie:] + n_m[ie:], xi)
    f_m_wall = n_m[-1] / (n_e[-1] + n_m[-1])

    # Internal crossover x_*/l_s where n_m == n_e inside the sheath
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
    # Kinetic quadrature benchmark vs analytical erfcx
    tc = np.array([0.0, 0.01, 0.1, 1.0, 10.0, 100.0])
    n_num, v0 = kinetic_density_profile(tc, 0.0)
    err_erfcx = np.max(np.abs(n_num - erfcx(np.sqrt(tc))) / erfcx(np.sqrt(tc)))
    print(f"  Vlasov quadrature vs analytic erfcx(sqrt(chi)): max rel err = {err_erfcx:.2e}")
    assert err_erfcx < 1e-5

    # Exact space-charge crossovers at gamma_-=40, tau=1, chi_E=10
    a_chg_int = brentq(lambda a: sheath_fluid_exact(a, 10.0, 40.0, 1.0)["f_m_int"] - 0.5, 0.5, 10.0, xtol=1e-6)
    a_chg_wall = brentq(lambda a: sheath_fluid_exact(a, 10.0, 40.0, 1.0)["f_m_wall"] - 0.5, 0.5, 10.0, xtol=1e-6)
    a_chg_asym = np.sqrt(41.0 / 2.0)
    print(f"  Sheath space-charge crossovers (gamma_-=40, tau=1, chi_E=10):")
    print(f"    alpha_chg_int  (50% integrated sheath charge) = {a_chg_int:.4f}")
    print(f"    alpha_chg_wall (50% wall charge density)      = {a_chg_wall:.4f}")
    print(f"    alpha_chg_asym (high-bias asymptotic limit)   = {a_chg_asym:.4f}")

    # Negative-ion Bohm speed modification by kinetic/subsonic electrons (eta_s = 0.5 T_+/e)
    xe = 0.5 / 40.0
    ner = erfcx(np.sqrt(xe))
    kap_kin = -(1.0 / 40.0) * (ner - 1.0 / np.sqrt(np.pi * xe)) / ner
    m_ratio_a1 = np.sqrt(1.0 + 1.0 / (2.0 - kap_kin)) / np.sqrt(2.0)
    m_ratio_a10 = np.sqrt(1.0 + 10.0 / (11.0 - kap_kin)) / np.sqrt(2.0)
    print(f"  Negative-ion Bohm speed shift with kinetic electrons (eta_s=0.5 T_+/e, kappa_e={kap_kin:.4f}):")
    print(f"    V_-s/c_s- = {m_ratio_a1:.4f} (alpha_s=1), {m_ratio_a10:.4f} (alpha_s=10) -> 1.0000 (alpha_s->inf)")

    # Fluid vs Kinetic Flowing-Maxwellian sheath profiles across alpha_s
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
    # Also check high-bias (chi_E = 1000) asymptotic convergence to [(T_e+T_+)/(T_++T_-)]^(1/4) = (41/2)^0.25 = 2.1278
    fl0_hi = sheath_fluid_exact(0.0, 1e5, 40.0, 1.0)
    flinf_hi = sheath_fluid_exact(1e5, 1e5, 40.0, 1.0)
    asym_ratio = (41.0 / 2.0) ** 0.25
    print(f"\n  Sheath expansion ratio l_s(inf)/l_s(0) at fixed n_+s:")
    print(f"    chi_E=10  Fluid (Lambert-W):   {fl_inf['l_s_10']/fl0['l_s_10']:.4f} | E_wall ratio = {fl_inf['E_wall']/fl0['E_wall']:.4f}")
    print(f"    chi_E=10  Kinetic (flowing):   {kn_inf['l_s_10']/kn0['l_s_10']:.4f} | E_wall ratio = {kn_inf['E_wall']/kn0['E_wall']:.4f}")
    print(f"    chi_E=10  Kinetic (half-Maxw): {kn_hmi['l_s_10']/kn_hm0['l_s_10']:.4f} | E_wall ratio = {kn_hmi['E_wall']/kn_hm0['E_wall']:.4f}")
    print(f"    chi_E=1e5 Fluid (high bias):   {flinf_hi['l_s_cl']/fl0_hi['l_s_cl']:.4f} vs analytic [(T_e+T_+)/(T_++T_-)]^(1/4) = {asym_ratio:.4f}")
    assert abs(flinf_hi["l_s_cl"] / fl0_hi["l_s_cl"] - asym_ratio) / asym_ratio < 0.015

    # Fixed applied bias e*phi_E/T_e = 15 for small O2 electrode (A_E/A_W = 1e-3)
    mp_o2, mm_o2 = GASES["O2 (O2+/O-)"]["m_p"], GASES["O2 (O2+/O-)"]["m_m"]
    mu_m_o2 = mm_o2 / M_E
    print("\n  Combined Fixed-Bias Small-Electrode Transition (O2, A_E/A_W=1e-3, e*phi_E/T_e=15):")
    print(f"  {'alpha':>8s} | {'phi_p/Te':>8s} | {'dphi_s/Te':>9s} | {'l_s/lD0':>8s} | {'E_wall':>7s} | {'f_m_chg':>7s} | {'f_m_cur':>8s}")
    for a in [0.0, 1.0, 2.0, 4.5, 5.0, 10.0, 50.0, 100.0, 500.0, 773.2, 2000.0, 1e4]:
        pp, dp = global_plasma_potential(a, 1e-3, 15.0, mp_o2, mm_o2, 40.0, 1.0)
        fl = sheath_fluid_exact(a, dp, 40.0, 1.0)
        rc = a * np.sqrt(2.0 / (41.0 * mu_m_o2))
        fc = rc / (1.0 + rc)
        print(f"  {a:8.1f} | {pp:8.4f} | {dp:9.4f} | {fl['l_s_10']:8.4f} | {fl['E_wall']:7.4f} | {fl['f_m_int']:7.4f} | {fc:8.5f}")
    print("  [PASS] Modules 2 & 3 verified.\n")


# ============================================================================
# MODULE 4: Part B Exact 3-Species Kinetic Dispersion, Universal Theorem & BGK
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


def run_module_4():
    print("=" * 78)
    print("MODULE 4: Part B 3-Species Kinetic Dispersion, Universal Theorem & BGK")
    print("=" * 78)
    # 1. Exact universal constant x0 solving Re[Z'(x0)] = 0
    x0 = brentq(lambda x: np.real(Zp_safe(x)), 0.5, 1.5, xtol=1e-13)
    print(f"  Universal root Re[Z'(x0)] = 0: x0 = {x0:.9f}, x0^2 = {x0**2:.6f}, 1 - x0 = {1-x0:.6f}")

    # Verify universal theorem dV_c(inf, tau=1) == x0 * (v_{T+} + v_{T-}) across ALL mass ratios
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

    # 2. Exact single-boundary critical mass ratio M_{r,crit}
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

    # 3. Full 3-species electron-driven -> ion-ion mode handover (O2, V_e=v_eB, V_+=0, V_-=c_s-)
    mu_p_O2 = 32.0 * AMU / M_E
    Ve_O2 = np.sqrt(mu_p_O2 * 41.0)
    print("\n  3-Species Electron-Driven Mode Handover at Positive Electrode (O2, gamma_+=40):")
    print(f"  {'alpha':>8s} | {'k_max*lD+':>10s} | {'k_max*lDe':>10s} | {'wr/wp+':>8s} | {'gmax/wp+':>10s} | {'lam/lD+':>9s}")
    g_e0 = None
    g_e20 = None
    for a in [0.0, 1.0, 5.0, 20.0, 100.0, 1000.0]:
        f_e, f_m = 1.0 / (1.0 + a), a / (1.0 + a)
        vTp, vTm, vTe = np.sqrt(2.0), np.sqrt(4.0), np.sqrt(2.0 * mu_p_O2 * 40.0)
        k_est = 0.6659 / np.sqrt((1.0 + a) * 40.0)
        ks = np.geomspace(k_est * 0.4, k_est * 2.5, 25)
        best_g, best_k, best_w = -1e9, 0.0, 0.0j
        w_ion_eff = np.sqrt(1.0 + f_m * 2.0)
        zpe0 = Zp_safe(-Ve_O2 / vTe)
        for k in ks:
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
                w = sol.x[0] + 1j * sol.x[1]
                if np.imag(w) > best_g:
                    best_g, best_k, best_w = np.imag(w), k, w
        if a == 0.0:
            g_e0 = best_g
        if a == 20.0:
            g_e20 = best_g
        print(f"  {a:8.1f} | {best_k:10.5f} | {best_k*np.sqrt((1+a)*40):10.4f} | {best_w.real:8.4f} | {best_g:10.5f} | {2*np.pi/best_k:9.1f}")
    print(f"  Electron-driven growth boost from alpha=0 to alpha=20: +{100*(g_e20/g_e0 - 1):.1f}%")
    assert g_e20 > 1.7 * g_e0

    # 4. Krook & Stationary-Neutral BGK neutral-pressure thresholds (O2+/O-, n_+=1e16 m^-3)
    T_p_J = 0.05 * E_CHARGE
    m_p_O2 = 32.0 * AMU
    c_sp_O2 = np.sqrt(2.0 * T_p_J / m_p_O2)
    wp_16 = np.sqrt(E_CHARGE**2 * 1e16 / (EPS0 * m_p_O2))
    conv_mTorr = wp_16 / (3.219e19 * 5.0e-19 * c_sp_O2)
    print("\n  Ion-Neutral Collisional Damping Thresholds (O2+/O-, n_+=1e16 m^-3, T_i=0.05 eV, sigma=5e-19 m^2):")
    for lbl, Vp, Vm in [("Bohm counterstreaming (dV=1.707 vT-)", -np.sqrt(2.0), +2.0),
                        ("DL counterstreaming   (dV=2.500 vT-)", -2.0, +3.0)]:
        ks = np.geomspace(0.05, 0.7, 18)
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


# ============================================================================
# MODULE 5: Direct Nonlinear 1D-1V Eulerian Vlasov-Poisson Verification
# ============================================================================
def run_vlasov_poisson(alpha=5.0, Vp0=-np.sqrt(2.0), Vm0=+2.0, gamma_p=40.0, M_r=2.0, tau=1.0,
                       Nx=64, Nv=256, L=None, dt=0.1, tmax=380.0, eps_pert=1e-5):
    """Strang-split spectral 1D-1V Vlasov-Poisson solver for counterstreaming (+, -) ions."""
    f_e = 1.0 / (1.0 + alpha)
    f_m = alpha / (1.0 + alpha)
    if L is None:
        ks = np.geomspace(0.05, 1.2, 35)
        gs = [np.imag(w) if (w := solve_disp_ad(k, alpha, Vp0, Vm0, gamma_p, M_r, tau)) is not None else -1.0 for k in ks]
        k_peak = ks[int(np.argmax(gs))]
        L = 2.0 * np.pi * 2.0 / k_peak  # mode m=2 is k_peak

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


def run_module_5():
    print("=" * 78)
    print("MODULE 5: Direct Nonlinear 1D-1V Eulerian Vlasov-Poisson Verification")
    print("=" * 78)
    # Case 1: Bohm counterstreaming O2+/O- (alpha=5)
    r1 = run_vlasov_poisson(alpha=5.0, Vp0=-np.sqrt(2.0), Vm0=+2.0, dt=0.1, tmax=380.0, eps_pert=1e-5)
    drop1 = 100.0 * (1.0 - (r1["Vm_end"] - r1["Vp_end"]) / (r1["Vm0"] - r1["Vp0"]))
    print(f"  Case 1 (O2 Bohm counterstreaming, a=5, V+=-1.414, V-=+2.000):")
    print(f"    g_lin={r1['g_lin']:.5f}, g_sim={r1['g_sim']:.5f} (err={100*abs(r1['g_sim']-r1['g_lin'])/r1['g_lin']:.2f}%)")
    print(f"    QL R_+/E_wave: theory={r1['ql_th']:.4f}, sim={r1['ql_sim']:.4f} (err={100*abs(r1['ql_sim']-r1['ql_th'])/r1['ql_th']:.2f}%)")
    print(f"    V+: {r1['Vp0']:+.4f}->{r1['Vp_end']:+.4f}, V-: {r1['Vm0']:+.4f}->{r1['Vm_end']:+.4f}, dV drop={drop1:.1f}%, R_peak={r1['R_peak']:.4e}")
    print(f"    Action-reaction max|R++R-+Re| = {r1['mom_bal_err']:.2e}, Heating T+/T+0={r1['Tp_end']:.2f}, T-/T-0={r1['Tm_end']:.2f}")
    assert abs(r1["g_sim"] - r1["g_lin"]) / r1["g_lin"] < 0.04
    assert abs(r1["ql_sim"] - r1["ql_th"]) / r1["ql_th"] < 0.02
    assert r1["mom_bal_err"] < 1e-13
    assert drop1 > 40.0

    # Case 2: Double-layer counterstreaming O2+/O- (alpha=5)
    r2 = run_vlasov_poisson(alpha=5.0, Vp0=-2.0, Vm0=+3.0, dt=0.05, tmax=120.0, eps_pert=1e-5)
    drop2 = 100.0 * (1.0 - (r2["Vm_end"] - r2["Vp_end"]) / (r2["Vm0"] - r2["Vp0"]))
    print(f"  Case 2 (O2 DL counterstreaming, a=5, V+=-2.000, V-=+3.000):")
    print(f"    g_lin={r2['g_lin']:.5f}, g_sim={r2['g_sim']:.5f} (err={100*abs(r2['g_sim']-r2['g_lin'])/r2['g_lin']:.2f}%)")
    print(f"    QL R_+/E_wave: theory={r2['ql_th']:.4f}, sim={r2['ql_sim']:.4f} (err={100*abs(r2['ql_sim']-r2['ql_th'])/r2['ql_th']:.2f}%)")
    print(f"    V+: {r2['Vp0']:+.4f}->{r2['Vp_end']:+.4f}, V-: {r2['Vm0']:+.4f}->{r2['Vm_end']:+.4f}, dV drop={drop2:.1f}%, R_peak={r2['R_peak']:.4e}")
    print(f"    Action-reaction max|R++R-+Re| = {r2['mom_bal_err']:.2e}, Heating T+/T+0={r2['Tp_end']:.2f}, T-/T-0={r2['Tm_end']:.2f}")
    assert abs(r2["g_sim"] - r2["g_lin"]) / r2["g_lin"] < 0.01
    assert abs(r2["ql_sim"] - r2["ql_th"]) / r2["ql_th"] < 0.01
    assert r2["mom_bal_err"] < 1e-13
    assert drop2 > 35.0

    # Case 3: Stable single-boundary control (O2+/O-, V_+=0, V_-=c_s-)
    r3 = run_vlasov_poisson(alpha=5.0, Vp0=0.0, Vm0=+2.0, L=40.0, dt=0.15, tmax=120.0, eps_pert=1e-3)
    drop3 = 100.0 * abs(1.0 - (r3["Vm_end"] - r3["Vp_end"]) / (r3["Vm0"] - r3["Vp0"]))
    print(f"  Case 3 (O2 stable stagnant-+ control, a=5, V+=0.0, V-=+2.0):")
    print(f"    E2_peak={r3['E2_peak']:.3e}, R_peak={r3['R_peak']:.3e}, dV change={drop3:.4f}%")
    assert r3["E2_peak"] < 1e-5 and r3["R_peak"] < 1e-6 and drop3 < 1e-3
    print("  [PASS] Module 5 verified.\n")


# ============================================================================
# MODULE 6: Self-Consistent 1D Presheath / Transition-Layer Fluid-IEF Profiles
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


def run_module_6():
    print("=" * 78)
    print("MODULE 6: Self-Consistent 1D Boundary-Layer / Presheath Fluid-IEF Profiles")
    print("=" * 78)
    # 6A: Quiescent single-stage volume-sourced O2+/O- column (alpha=10, nu_n=0.5)
    c0 = solve_counterstreaming_column_bvp(alpha=10.0, M_r=2.0, tau=1.0, gamma_p=40.0, nu_n=0.5, K_ief=0.0)
    c50 = solve_counterstreaming_column_bvp(alpha=10.0, M_r=2.0, tau=1.0, gamma_p=40.0, nu_n=0.5, K_ief=50.0)
    print(f"  6A. Quiescent 1D volume-sourced O2+/O- column (a=10, nu_n=0.5):")
    print(f"      max_x(V_- - V_+) = {c0['max_dV']:.4f} c_+ < dV_c = {c0['dV_c']:.4f} c_+ => ZERO IEF (|dS0| = {abs(c50['S0']-c0['S0']):.1e})")
    assert c0["max_dV"] < c0["dV_c"] and abs(c50["S0"] - c0["S0"]) < 1e-10

    # 6B: Active supersonic counterstreaming transition layer / double layer (O2+/O-, alpha=5, nu_n=0.1, L=2.0)
    alpha, M_r, tau, gamma_p, nu_n, L = 5.0, 2.0, 1.0, 40.0, 0.1, 2.0
    f_e, f_m = 1.0 / (1.0 + alpha), alpha / (1.0 + alpha)
    dV_c = penrose_dVc(alpha, gamma_p, M_r, tau)
    nu_p, nu_m = nu_n, nu_n * np.sqrt(M_r)

    def shoot_layer(Up0, Vm0, K_val):
        Gp, Gm = Up0, f_m * Vm0
        def rhs(x, y):
            Up, Vm, eta = y
            np_loc, nm_loc = Gp / Up, Gm / Vm
            ne_loc = f_e * np.exp(np.clip(eta / gamma_p, -50, 50))
            R_ief = K_val * nm_loc * max(0.0, Up + Vm - dV_c)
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
        return solve_ivp(rhs, [0.0, L], [Up0, Vm0, 0.0], events=stop_s, rtol=1e-10, atol=1e-12, max_step=0.02)

    print(f"\n  6B. Supersonic Counterstreaming Transition Layer (O2+/O-, a=5, nu_n=0.1, L=2.0, dV_c={dV_c:.4f} c_+):")
    print("      Fixed incoming speeds V_-(0)=2.20, U_+(L)=1.60:")
    print(f"      {'K_ief':>6s} | {'U_+(0)':>7s} | {'V_-(L)':>7s} | {'dV(L)':>7s} | {'dEta':>7s} | {'<|E|>':>7s} | {'|E|/|E0|':>8s}")
    E0 = None
    E_ratios = {}
    for K in [0.0, 0.2, 0.5, 1.0, 2.0, 5.0]:
        def res_u(Up0):
            s = shoot_layer(Up0, 2.20, K)
            return -10.0 if s.t[-1] < L - 1e-4 else s.y[0, -1] - 1.60
        us = np.linspace(1.10, 4.5, 70)
        rs = [res_u(u) for u in us]
        for i in range(len(us) - 1):
            if rs[i] * rs[i + 1] < 0 and rs[i] > -5.0 and rs[i + 1] > -5.0:
                Up0_s = brentq(res_u, us[i], us[i + 1], xtol=1e-10)
                s = shoot_layer(Up0_s, 2.20, K)
                dEta = s.y[2, -1]
                Eavg = dEta / L
                if E0 is None:
                    E0 = Eavg
                E_ratios[K] = Eavg / E0
                print(f"      {K:6.1f} | {Up0_s:7.4f} | {s.y[1,-1]:7.4f} | {s.y[0,-1]+s.y[1,-1]:7.4f} | {dEta:7.4f} | {Eavg:7.4f} | {Eavg/E0:8.3f}")
                break
    assert E_ratios[5.0] > 15.0

    # Fixed potential drop Delta_eta = 3.0 T_+/e
    print("      Fixed potential drop Delta_eta=3.0 T_+/e, U_+(L)=1.50:")
    print(f"      {'K_ief':>6s} | {'V_-(0)':>7s} | {'U_+(0)':>7s} | {'V_-(L)':>7s} | {'dV_avg':>7s} | {'dV/dV(0.5)':>10s}")
    dV_ref = None
    for K in [0.5, 1.0, 2.0, 5.0]:
        def res2(p):
            if p[0] <= 1.05 or p[1] <= 1.50:
                return [10.0, 10.0]
            s = shoot_layer(p[0], p[1], K)
            if s.t[-1] < L - 1e-4:
                return [10.0, 10.0]
            return [s.y[0, -1] - 1.50, s.y[2, -1] - 3.00]
        s2 = root(res2, [1.7, 2.5], method="hybr", tol=1e-9)
        Up0, Vm0 = s2.x
        s = shoot_layer(Up0, Vm0, K)
        dVa = np.mean(s.y[0] + s.y[1])
        if dV_ref is None:
            dV_ref = dVa
        print(f"      {K:6.1f} | {Vm0:7.4f} | {Up0:7.4f} | {s.y[1,-1]:7.4f} | {dVa:7.4f} | {dVa/dV_ref:10.4f}")

    # 6C: Analytical mobility-limited local anomalous resistivity check
    # |E| = U_+ + f_- K (dV - dV_c), |E| = (1/sqrt(M_r)) V_- + K (dV - dV_c)
    # Test at |E| = 2.0 (above E_crit = dV_c / (1+sqrt(2)) = 1.284), alpha=5, K=20
    E_loc, K_loc = 2.0, 20.0
    dV0_loc = (1.0 + np.sqrt(M_r)) * E_loc
    dV_loc = dV_c + (dV0_loc - dV_c) / (1.0 + (f_m + np.sqrt(M_r)) * K_loc)
    R_hat = K_loc * (dV_loc - dV_c)
    Up_loc = E_loc - f_m * R_hat
    Vm_loc = np.sqrt(M_r) * (E_loc - R_hat)
    assert abs((Up_loc + Vm_loc) - dV_loc) < 1e-13
    print(f"\n  6C. Mobility-limited local anomalous resistivity (O2+/O-, a=5, |E|=2.0, K_ief=20):")
    print(f"      Without IEF: U_+={E_loc:.3f}, V_-={np.sqrt(M_r)*E_loc:.3f}, dV={dV0_loc:.3f}")
    print(f"      With IEF:    U_+={Up_loc:.3f} (-{100*(1-Up_loc/E_loc):.1f}%), V_-={Vm_loc:.3f} (-{100*(1-Vm_loc/(np.sqrt(M_r)*E_loc)):.1f}%), dV={dV_loc:.3f} (clamped near dV_c={dV_c:.3f})")
    assert Vm_loc / (np.sqrt(M_r) * E_loc) < Up_loc / E_loc, "Finite-alpha asymmetry: negative ions brake harder than positive ions"
    print("  [PASS] Module 6 verified.\n")


if __name__ == "__main__":
    t_start = time.time()
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        run_module_1()
        run_module_2_3()
        run_module_4()
        run_module_5()
        run_module_6()
    print("=" * 78)
    print(f"ALL 6 VERIFICATION MODULES PASSED WITH ZERO WARNINGS IN {time.time() - t_start:.2f} s.")
    print("=" * 78)
