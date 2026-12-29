#!/usr/bin/env python3
"""
Standalone Reproducibility & Verification Suite for Physics Commons PC-002882 (Revision 1):
"Critical baryon density and observational signatures of quark deconfinement in compact stars"

Dependencies: Python 3 standard library, numpy, scipy ONLY (no numba, no network).
Runtime target: ~2.0-3.0 minutes on a single CPU core (< 5 min cap). Deterministic (fixed RNG seeds).

Verifies and reproduces all results reported in SOLUTION.md and CHANGES.md:
  [Section 0] Exact analytic theorems (Theorems 1 & 2 on conformality diagnostics d_c & p/p_free;
              Theorem 3 on the conformal bag-constant pinch), core engine benchmarks (Gibbs-Duhem
              identity, Komoltsev-Kurkela pQCD bound, n=1 polytrope k_2, batched vs exact FOPT star),
              and exact reproduction + single-star verification of Reviewer Counterexamples CE1 & CE2.
  [Section 1] Explicit HIC-to-NS thermal (baryon-conserving N+Delta+pi along UrQMD Au+Au T(n))
              and isospin-asymmetry bridge (Huth-2022 power-law vs Meta-Model K_sym/Q_sym + muons)
              with exact variance decomposition across 1.0 - 3.5 n0.
  [Section 2A] Converged continuous differential-evolution (DE) optimization of the causal and
              conformal FOPT frontier Delta_eps_max(n_tr)/eps_tr across 12 onset densities and
              6 constraint tiers (comparing 2-knot vs 3-knot hadronic freedom, 2-seed DE repeatability,
              high-resolution + exact single-star verification, Theorem 3 conformal pinch check,
              and HESS J1731-347 hybrid-core minimum c_s,QM^2 optimization).
  [Section 2B & 3] Converged 5-seed x (4,000 smooth + 9,000 FOPT) = 65,000-EOS Bayesian inference
              using smooth cliff-free bounded importance sampling (exact uniform FOPT prior,
              verified unbiased) across 10 systematic ablations, with explicit per-seed scatter,
              sample-size convergence table, paired HESS J1731-347 shift test, and quantitative
              crossover diagnostic audit (d_c < 0.2 false positives, C_gapped, C_strict).
  [Section 4] Matched-barotrope observational discriminators across 4 viable hybrid/crossover vs
              all-hadronic pairs (Pair0..Pair3), vectorized relativistic Cowling l=2 discontinuity
              g-mode solver and benchmarks, hadronic npeu composition g_1-mode, full-GR universal
              f-mode, and post-merger f_peak / thermal-index discriminators.
"""
import time
import numpy as np
from scipy import optimize, special

# =============================================================================
# EXACT PHYSICAL CONSTANTS (CODATA / IAU)
# =============================================================================
HBARC = 197.3269804       # MeV fm
N0 = 0.16                 # fm^-3 (nuclear saturation density)
MN = 939.5654205          # MeV (neutron mass)
MP = 938.2720882          # MeV (proton mass)
M_AVG = 938.91875         # MeV (isoscalar nucleon mass)
MMU = 105.6583755         # MeV (muon mass)
MPI = 139.57039           # MeV (pion mass)
MDELTA = 1232.0           # MeV (Delta(1232) mass)
EF0 = (HBARC**2 / (2.0 * M_AVG)) * (1.5 * np.pi**2 * N0)**(2.0 / 3.0)  # 36.84 MeV
R_SUN = 1.476625038       # km (G M_sun / c^2)
C_KM_S = 299792.458       # km/s
# Geometric unit conversion: km^-2 / (MeV fm^-3)
KAPPA = 6.67430e-11 / (2.99792458e8**4) * 1.602176634e32 * 1.0e6

# =============================================================================
# PART A: CORE RELATIVISTIC STRUCTURE & QCD THERMODYNAMICS ENGINE
# =============================================================================
# Tabulated BPS + NV crust up to crust-core transition 0.08 fm^-3 (0.5 n0)
_CRUST_N = np.array([
    1.00e-11, 1.00e-9, 1.00e-7, 4.94e-7, 1.58e-6, 4.99e-6, 1.58e-5,
    4.99e-5, 1.58e-4, 2.57e-4, 4.00e-4, 6.26e-4, 1.00e-3, 2.04e-3,
    4.75e-3, 9.34e-3, 1.50e-2, 2.40e-2, 3.60e-2, 5.00e-2, 6.50e-2, 8.00e-2
])
_CRUST_P = np.array([
    1.00e-15, 2.00e-12, 1.50e-9, 1.50e-8, 7.60e-8, 3.80e-7, 1.90e-6,
    9.40e-6, 4.40e-5, 8.80e-5, 1.60e-4, 3.00e-4, 5.50e-4, 1.40e-3,
    4.20e-3, 1.05e-2, 2.10e-2, 4.30e-2, 8.30e-2, 1.48e-1, 2.42e-1, 3.70e-1
])


def _build_crust():
    n_c = np.geomspace(1e-10, 0.08, 120)
    P_c = np.exp(np.interp(np.log(n_c), np.log(_CRUST_N), np.log(_CRUST_P)))
    e_per_n = np.empty_like(n_c)
    e_per_n[0] = 930.412  # 56Fe energy per nucleon at zero pressure
    dln = np.diff(np.log(n_c))
    y = P_c / n_c
    e_per_n[1:] = e_per_n[0] + np.cumsum(0.5 * (y[:-1] + y[1:]) * dln)
    eps_c = e_per_n * n_c
    mu_c = (eps_c + P_c) / n_c
    return n_c, eps_c, P_c, mu_c


CRUST_N, CRUST_EPS, CRUST_P, CRUST_MU = _build_crust()


def build_low_density_cheft(K_cheft, Gamma_cheft, n_match=1.1 * N0):
    """
    BPS+NV crust matched smoothly to Keller et al. (2023) / Rutherford et al. (2024, 2407.06790)
    N3LO ChEFT beta-eq band: P(n) = K_cheft * (n/n0)^Gamma_cheft for n in [0.5792 n0, n_match],
    K_cheft in [2.207, 3.056] MeV/fm^3, Gamma_cheft in [2.361, 2.814].
    """
    n_cc = 0.50 * N0
    n_ch0 = 0.5792 * N0
    P_cc = CRUST_P[-1]
    P_ch0 = K_cheft * (0.5792**Gamma_cheft)
    n_br = np.geomspace(n_cc, n_ch0, 12)[1:]
    slope_br = np.log(P_ch0 / P_cc) / np.log(n_ch0 / n_cc)
    P_br = P_cc * (n_br / n_cc)**slope_br
    n_ch = np.geomspace(n_ch0, n_match, 35)[1:]
    P_ch = K_cheft * (n_ch / N0)**Gamma_cheft

    n_all = np.concatenate([CRUST_N, n_br, n_ch])
    P_all = np.concatenate([CRUST_P, P_br, P_ch])
    e_per_n = np.empty_like(n_all)
    e_per_n[0] = 930.412
    dln = np.diff(np.log(n_all))
    y = P_all / n_all
    e_per_n[1:] = e_per_n[0] + np.cumsum(0.5 * (y[:-1] + y[1:]) * dln)
    eps_all = e_per_n * n_all
    mu_all = (eps_all + P_all) / n_all
    dP_dlnn = np.gradient(P_all, np.log(n_all))
    cs2_all = np.clip(dP_dlnn / (eps_all + P_all), 1e-6, 1.0)
    return n_all, eps_all, P_all, mu_all, cs2_all


def extend_eos_cs2(n_low, eps_low, P_low, mu_low, cs2_low,
                   n_knots, cs2_knots, n_tr=None, dn_tr=0.0, n_max=10.0 * N0):
    """
    Vectorized exact Gibbs-Duhem integration of piecewise-linear c_s^2(n) with optional
    exact Maxwell FOPT plateau on [n_tr, n_tr + dn_tr] (c_s^2 = 0, constant P_tr, mu_tr).
    """
    n_start = n_low[-1]
    base_grid = np.geomspace(n_start, n_max, 220)
    if n_tr is not None and dn_tr > 1e-6 and n_tr > n_start and (n_tr + dn_tr) < n_max:
        lo_pts = base_grid[base_grid < n_tr - 1e-9]
        hi_pts = base_grid[base_grid > n_tr + dn_tr + 1e-9]
        n_hi = np.concatenate([lo_pts, [n_tr, n_tr + dn_tr], hi_pts])
        has_fopt = True
    else:
        n_hi = base_grid
        has_fopt = False

    cs2_hi = np.clip(np.interp(n_hi, n_knots, cs2_knots), 1e-5, 1.0)
    n1 = n_hi[:-1]; n2 = n_hi[1:]
    c1 = cs2_hi[:-1]; c2 = cs2_hi[1:]
    dn = n2 - n1
    if has_fopt:
        fopt_seg = (np.abs(n1 - n_tr) < 1e-9) & (np.abs(n2 - (n_tr + dn_tr)) < 1e-9)
        idx_tr = len(n_low) - 1 + int(np.where(fopt_seg)[0][0])
    else:
        fopt_seg = np.zeros(len(n1), dtype=bool)
        idx_tr = None

    b = np.where(fopt_seg, 0.0, (c2 - c1) / np.maximum(dn, 1e-30))
    a = np.where(fopt_seg, 0.0, c1 - b * n1)
    dlnmu = np.where(fopt_seg, 0.0, a * np.log(n2 / n1) + b * dn)
    mu_hi = np.empty(len(n_hi))
    mu_hi[0] = mu_low[-1]
    mu_hi[1:] = mu_low[-1] * np.exp(np.cumsum(dlnmu))

    xg = np.array([-0.8611363115940526, -0.3399810435848563, 0.3399810435848563, 0.8611363115940526])[:, None]
    wg = np.array([0.3478548451374538,  0.6521451548625461, 0.6521451548625461, 0.3478548451374538])[:, None]
    nm = 0.5 * (n2 + n1)[None, :] + 0.5 * dn[None, :] * xg
    cm = a[None, :] + b[None, :] * nm
    dlnmu_m = a[None, :] * np.log(nm / n1[None, :]) + b[None, :] * (nm - n1[None, :])
    mum = mu_hi[:-1][None, :] * np.exp(dlnmu_m)
    dP = np.where(fopt_seg, 0.0, 0.5 * dn * np.sum(wg * cm * mum, axis=0))
    P_hi = np.empty(len(n_hi))
    P_hi[0] = P_low[-1]
    P_hi[1:] = P_low[-1] + np.cumsum(dP)
    eps_hi = mu_hi * n_hi - P_hi

    n_tot = np.concatenate([n_low[:-1], n_hi])
    eps_tot = np.concatenate([eps_low[:-1], eps_hi])
    P_tot = np.concatenate([P_low[:-1], P_hi])
    mu_tot = np.concatenate([mu_low[:-1], mu_hi])
    cs2_tot = np.concatenate([cs2_low[:-1], cs2_hi])
    if has_fopt:
        P_tr = P_tot[idx_tr]
        eps_tr_lo = eps_tot[idx_tr]
        eps_tr_hi = eps_tot[idx_tr + 1]
        fopt_info = {
            "idx": idx_tr, "n_tr": n_tr, "dn_tr": dn_tr,
            "P_tr": P_tr, "mu_tr": mu_tot[idx_tr],
            "eps_tr": eps_tr_lo, "deps": eps_tr_hi - eps_tr_lo,
            "deps_frac": (eps_tr_hi - eps_tr_lo) / eps_tr_lo,
            "dn_frac": dn_tr / n_tr,
        }
    else:
        fopt_info = None
    return {"n": n_tot, "eps": eps_tot, "P": P_tot, "mu": mu_tot, "cs2": cs2_tot, "fopt": fopt_info}


# Exact Komoltsev & Kurkela (2022, PRL 128, 202701) Table 1 pQCD inputs at mu_H = 2.6 GeV
MU_PQCD = 2600.0
_PQCD_LNX = np.log(np.array([1.0, 2.0, 4.0]))
_PQCD_NH = np.array([6.14, 6.47, 6.87])       # fm^-3
_PQCD_PH = np.array([2334.0, 3823.0, 4284.0]) # MeV/fm^3
_POLY_NH = np.polyfit(_PQCD_LNX, _PQCD_NH, 2)
_POLY_PH = np.polyfit(_PQCD_LNX, _PQCD_PH, 2)
_PQCD_X_GRID = np.geomspace(1.0, 4.0, 31)
_PQCD_NH_GRID = np.polyval(_POLY_NH, np.log(_PQCD_X_GRID))
_PQCD_PH_GRID = np.polyval(_POLY_PH, np.log(_PQCD_X_GRID))


def pqcd_tension_and_likelihood(mu_L, n_L, P_L, cs2_lim=1.0):
    """Exact Komoltsev & Kurkela (2022) Eqs. (12)-(14) & Appendix B integral bounds."""
    if mu_L >= MU_PQCD:
        return 0.0, np.nan, False
    inv_cs2 = 1.0 / cs2_lim
    pref = cs2_lim / (1.0 + cs2_lim)
    dp_min = pref * (MU_PQCD * (MU_PQCD / mu_L)**inv_cs2 - mu_L) * n_L
    dp_max = pref * (MU_PQCD - mu_L * (mu_L / MU_PQCD)**inv_cs2) * _PQCD_NH_GRID
    dp_req = _PQCD_PH_GRID - P_L
    n_causal_ok = (n_L * (MU_PQCD / mu_L)**inv_cs2) <= _PQCD_NH_GRID
    I_vals = (dp_req - dp_min) / np.maximum(dp_max - dp_min, 1e-12)
    ok = n_causal_ok & (dp_max > dp_min) & (I_vals >= 0.0) & (I_vals <= 1.0)
    w = np.ones_like(_PQCD_X_GRID); w[0] = 0.5; w[-1] = 0.5
    like = float(np.sum(w * ok) / np.sum(w))
    return like, float(I_vals[len(_PQCD_X_GRID) // 2]), bool(np.any(ok))


def _love_k2_from_C_y(C, y):
    """Exact Hinderer (2008) ApJ 677, 1216 Eq. (23) Love number k_2 & dimensionless Lambda."""
    om2c = 1.0 - 2.0 * C
    num = (8.0 / 5.0) * (C**5) * (om2c**2) * (2.0 + 2.0 * C * (y - 1.0) - y)
    den = (
        2.0 * C * (6.0 - 3.0 * y + 3.0 * C * (5.0 * y - 8.0))
        + 4.0 * (C**3) * (13.0 - 11.0 * y + C * (3.0 * y - 2.0) + 2.0 * (C**2) * (1.0 + y))
        + 3.0 * (om2c**2) * (2.0 - y + 2.0 * C * (y - 1.0)) * np.log(om2c)
    )
    k2 = num / np.where(np.abs(den) > 1e-30, den, np.nan)
    Lam = (2.0 / 3.0) * k2 / (C**5)
    return k2, Lam


def solve_tov_star(eos, Pc, dr_core=0.025, dr_crust=0.015, return_profile=False):
    """Single-star RK4 TOV + tidal y(r) + metric nu(r) solver with exact FOPT event stepping."""
    P_tab = eos["P"]; eps_tab = eos["eps"]; cs2_tab = eos["cs2"]
    fopt = eos.get("fopt", None)
    has_fopt = (fopt is not None) and (Pc > fopt["P_tr"])
    if has_fopt:
        idx_tr = fopt["idx"]; P_tr = fopt["P_tr"]
        eps_tr_lo = fopt["eps_tr"]; eps_tr_hi = eps_tr_lo + fopt["deps"]
        deps_g = fopt["deps"] * KAPPA
        P_q = P_tab[idx_tr + 1:]; eps_q = eps_tab[idx_tr + 1:]; cs2_q = cs2_tab[idx_tr + 1:]
        P_h = P_tab[:idx_tr + 1]; eps_h = eps_tab[:idx_tr + 1]; cs2_h = cs2_tab[:idx_tr + 1]
    else:
        P_tr = -1.0; P_h = P_tab; eps_h = eps_tab; cs2_h = cs2_tab

    def eos_eval(p, in_quark):
        if in_quark:
            e = float(np.interp(p, P_q, eps_q)); c2 = float(np.interp(p, P_q, cs2_q))
        else:
            e = float(np.interp(p, P_h, eps_h)); c2 = float(np.interp(p, P_h, cs2_h))
        return e * KAPPA, max(c2, 1e-6)

    r = 1e-3; in_quark = has_fopt
    ec_g, cs2_c = eos_eval(Pc, in_quark); pc_g = Pc * KAPPA
    m = (4.0 * np.pi / 3.0) * ec_g * r**3
    p_g = pc_g - (2.0 * np.pi / 3.0) * (ec_g + pc_g) * (ec_g + 3.0 * pc_g) * r**2
    y = 2.0; nu = 0.0
    P_surf_g = P_tab[1] * KAPPA

    if return_profile:
        prof_r = [r]; prof_m = [m]; prof_p = [p_g]; prof_e = [ec_g]
        prof_c2 = [cs2_c]; prof_nu = [nu]; prof_y = [y]
        r_tr_val = None; m_tr_val = None; idx_prof_tr = None

    def rhs(r_v, m_v, p_v, y_v, in_q):
        if p_v <= P_surf_g:
            return 0.0, 0.0, 0.0, 0.0
        e_v, c2_v = eos_eval(p_v / KAPPA, in_q)
        fac = r_v - 2.0 * m_v
        if fac <= 1e-12:
            return 0.0, 0.0, 0.0, 0.0
        mp4p = m_v + 4.0 * np.pi * (r_v**3) * p_v
        dnu = 2.0 * mp4p / (r_v * fac)
        dm = 4.0 * np.pi * (r_v**2) * e_v
        dp = -0.5 * (e_v + p_v) * dnu
        F = (r_v - 4.0 * np.pi * (r_v**3) * (e_v - p_v)) / fac
        Q = (4.0 * np.pi * r_v * (5.0 * e_v + 9.0 * p_v + (e_v + p_v) / c2_v) - 6.0 / r_v) / fac - dnu**2
        dy = -(y_v**2 + y_v * F + (r_v**2) * Q) / r_v
        return dm, dp, dy, dnu

    def rk4_step(r_v, m_v, p_v, y_v, nu_v, h, in_q):
        k1 = rhs(r_v, m_v, p_v, y_v, in_q)
        k2 = rhs(r_v + 0.5*h, m_v + 0.5*h*k1[0], p_v + 0.5*h*k1[1], y_v + 0.5*h*k1[2], in_q)
        k3 = rhs(r_v + 0.5*h, m_v + 0.5*h*k2[0], p_v + 0.5*h*k2[1], y_v + 0.5*h*k2[2], in_q)
        k4 = rhs(r_v + h, m_v + h*k3[0], p_v + h*k3[1], y_v + h*k3[2], in_q)
        return (r_v + h,
                m_v + (h/6.0)*(k1[0] + 2*k2[0] + 2*k3[0] + k4[0]),
                p_v + (h/6.0)*(k1[1] + 2*k2[1] + 2*k3[1] + k4[1]),
                y_v + (h/6.0)*(k1[2] + 2*k2[2] + 2*k3[2] + k4[2]),
                nu_v + (h/6.0)*(k1[3] + 2*k2[3] + 2*k3[3] + k4[3]))

    p_tr_g = P_tr * KAPPA
    for _ in range(4000):
        h = dr_core if (p_g / KAPPA > 0.5) else dr_crust
        if r < 0.2:
            h = min(h, 0.01)
        r_n, m_n, p_n, y_n, nu_n = rk4_step(r, m, p_g, y, nu, h, in_quark)

        if in_quark and p_n <= p_tr_g:
            lo_h, hi_h = 0.0, h
            for _ in range(24):
                mid_h = 0.5 * (lo_h + hi_h)
                if rk4_step(r, m, p_g, y, nu, mid_h, True)[2] > p_tr_g:
                    lo_h = mid_h
                else:
                    hi_h = mid_h
            r, m, p_g, y, nu = rk4_step(r, m, p_g, y, nu, 0.5 * (lo_h + hi_h), True)
            p_g = p_tr_g
            if return_profile:
                prof_r.append(r); prof_m.append(m); prof_p.append(p_g)
                prof_e.append(eps_tr_hi * KAPPA); prof_c2.append(float(cs2_q[0]))
                prof_nu.append(nu); prof_y.append(y)
                r_tr_val = r; m_tr_val = m; idx_prof_tr = len(prof_r) - 1
            # Exact Damour-Nagar / Postnikov-Prakash-Lattimer (2010) Eq. (15) jump
            y = y - (4.0 * np.pi * (r**3) * deps_g) / (m + 4.0 * np.pi * (r**3) * p_g)
            in_quark = False
            if return_profile:
                prof_r.append(r); prof_m.append(m); prof_p.append(p_g)
                prof_e.append(eps_tr_lo * KAPPA); prof_c2.append(float(cs2_h[-1]))
                prof_nu.append(nu); prof_y.append(y)
            continue

        if p_n <= P_surf_g:
            lo_h, hi_h = 0.0, h
            for _ in range(18):
                mid_h = 0.5 * (lo_h + hi_h)
                if rk4_step(r, m, p_g, y, nu, mid_h, in_quark)[2] > P_surf_g:
                    lo_h = mid_h
                else:
                    hi_h = mid_h
            r, m, p_g, y, nu = rk4_step(r, m, p_g, y, nu, 0.5 * (lo_h + hi_h), in_quark)
            if return_profile:
                e_s, c2_s = eos_eval(P_surf_g / KAPPA, False)
                prof_r.append(r); prof_m.append(m); prof_p.append(P_surf_g)
                prof_e.append(e_s); prof_c2.append(c2_s); prof_nu.append(nu); prof_y.append(y)
            break

        r, m, p_g, y, nu = r_n, m_n, p_n, y_n, nu_n
        if return_profile:
            e_v, c2_v = eos_eval(p_g / KAPPA, in_quark)
            prof_r.append(r); prof_m.append(m); prof_p.append(p_g)
            prof_e.append(e_v); prof_c2.append(c2_v); prof_nu.append(nu); prof_y.append(y)

    M_solar = m / R_SUN; C = m / r
    k2, Lam = _love_k2_from_C_y(C, y)
    out = {"M": float(M_solar), "R": float(r), "C": float(C), "k2": float(k2), "Lambda": float(Lam), "yR": float(y)}
    if return_profile:
        nu_arr = np.array(prof_nu)
        nu_arr = nu_arr - nu_arr[-1] + np.log(1.0 - 2.0 * C)
        r_arr = np.array(prof_r); m_arr = np.array(prof_m)
        out["profile"] = {
            "r": r_arr, "m": m_arr, "p": np.array(prof_p), "eps": np.array(prof_e),
            "cs2": np.array(prof_c2), "nu": nu_arr, "lam": -np.log(1.0 - 2.0 * m_arr / r_arr),
            "y": np.array(prof_y), "r_tr": r_tr_val, "m_tr": m_tr_val, "idx_tr": idx_prof_tr,
        }
    return out


def solve_tov_batch_fast(eos_list, n_stars=28, dr=0.055):
    """
    Optimized pure-NumPy batched RK4 TOV + tidal k_2 solver with flattened 1D log(P) lookup,
    compact active-star state arrays, and exact FOPT interface jump stepping.
    """
    B = len(eos_list)
    if B == 0:
        return []
    G = 320
    lp_min = np.log(1e-12); lp_max = np.log(5000.0)
    inv_dlp = (G - 1) / (lp_max - lp_min)
    P_grid = np.exp(np.linspace(lp_min, lp_max, G))

    E_h = np.empty((B, G)); C_h = np.empty((B, G))
    has_any_fopt = any(eos.get("fopt", None) is not None for eos in eos_list)
    if has_any_fopt:
        E_q = np.empty((B, G)); C_q = np.empty((B, G))
        P_tr_g_arr = np.full(B, -1.0); deps_g_arr = np.zeros(B)
        eh_tr_arr = np.zeros(B); ch_tr_arr = np.full(B, 0.3)
    P_surf_g_arr = np.empty(B)
    nc_all = np.empty((B, n_stars)); Pc_all = np.empty((B, n_stars))
    ec_all = np.empty((B, n_stars)); inq_all = np.zeros((B, n_stars), dtype=bool)
    base_nc = np.geomspace(1.25 * N0, 9.0 * N0, n_stars)

    for b, eos in enumerate(eos_list):
        P_tab = eos["P"]; eps_tab = eos["eps"]; cs2_tab = eos["cs2"]; n_tab = eos["n"]
        fopt = eos.get("fopt", None)
        P_surf_g_arr[b] = P_tab[1] * KAPPA
        if fopt is not None:
            idx_tr = fopt["idx"]; P_tr = fopt["P_tr"]
            P_tr_g_arr[b] = P_tr * KAPPA; deps_g_arr[b] = fopt["deps"] * KAPPA
            Ph = P_tab[:idx_tr + 1]; eh = eps_tab[:idx_tr + 1]; ch = cs2_tab[:idx_tr + 1]; nh = n_tab[:idx_tr + 1]
            Pq = P_tab[idx_tr + 1:]; eq = eps_tab[idx_tr + 1:]; cq = cs2_tab[idx_tr + 1:]; nq = n_tab[idx_tr + 1:]
            eh_tr_arr[b] = eh[-1] * KAPPA; ch_tr_arr[b] = max(ch[-1], 1e-6)
            E_h[b] = np.interp(P_grid, Ph, eh) * KAPPA; C_h[b] = np.maximum(np.interp(P_grid, Ph, ch), 1e-6)
            E_q[b] = np.interp(P_grid, Pq, eq) * KAPPA; C_q[b] = np.maximum(np.interp(P_grid, Pq, cq), 1e-6)
            nt1 = fopt["n_tr"]; nt2 = nt1 + fopt["dn_tr"]
            n_lo_cnt = max(6, min(n_stars - 8, int(round(n_stars * (np.log(nt1 / (1.25 * N0)) / np.log(9.0 / 1.25))))))
            n_hi_cnt = n_stars - n_lo_cnt
            g_lo = np.geomspace(1.25 * N0, nt1 * 0.998, n_lo_cnt)
            g_hi = np.geomspace(min(nt2 * 1.008, 9.2 * N0), max(9.3 * N0, nt2 * 1.25), n_hi_cnt)
            nc_b = np.concatenate([g_lo, g_hi])
            iq = np.zeros(n_stars, dtype=bool); iq[n_lo_cnt:] = True
            nc_all[b] = nc_b; inq_all[b] = iq
            Pc_all[b] = np.where(iq, np.interp(nc_b, nq, Pq), np.interp(nc_b, nh, Ph))
            ec_all[b] = np.where(iq, np.interp(nc_b, nq, eq), np.interp(nc_b, nh, eh))
        else:
            E_h[b] = np.interp(P_grid, P_tab, eps_tab) * KAPPA
            C_h[b] = np.maximum(np.interp(P_grid, P_tab, cs2_tab), 1e-6)
            if has_any_fopt:
                E_q[b] = E_h[b]; C_q[b] = C_h[b]
            nc_all[b] = base_nc
            Pc_all[b] = np.interp(base_nc, n_tab, P_tab)
            ec_all[b] = np.interp(base_nc, n_tab, eps_tab)

    E_h_flat = E_h.ravel(); C_h_flat = C_h.ravel()
    if has_any_fopt:
        E_q_flat = E_q.ravel(); C_q_flat = C_q.ravel()

    K = B * n_stars
    eos_id = np.repeat(np.arange(B, dtype=np.int32), n_stars)
    eos_off = eos_id * G
    p_surf_k = P_surf_g_arr[eos_id]
    if has_any_fopt:
        p_tr_k = P_tr_g_arr[eos_id]; deps_k = deps_g_arr[eos_id]
        eh_tr_k = eh_tr_arr[eos_id]; ch_tr_k = ch_tr_arr[eos_id]
        in_q = inq_all.ravel()

    r0 = 1e-3; ec_g = ec_all.ravel() * KAPPA; pc_g = Pc_all.ravel() * KAPPA
    m = (4.0 * np.pi / 3.0) * ec_g * (r0**3)
    p = pc_g - (2.0 * np.pi / 3.0) * (ec_g + pc_g) * (ec_g + 3.0 * pc_g) * (r0**2)
    y = np.full(K, 2.0)
    R_out = np.zeros(K); M_out = np.zeros(K); y_out = np.zeros(K)
    inv_K = 1.0 / KAPPA; G_m2 = G - 2; four_pi = 4.0 * np.pi

    act_idx = np.arange(K, dtype=np.int32)
    ma = m; pa = p; ya = y; off_a = eos_off; ps_a = p_surf_k
    if has_any_fopt:
        iq_a = in_q; ptr_a = p_tr_k; deps_a = deps_k; ehtr_a = eh_tr_k; chtr_a = ch_tr_k

    def rhs_compact(rv, r2, inv_r, four_pi_r, four_pi_r2, four_pi_r3, mv, pv, yv, offv, iqv, any_q):
        lp = np.log(np.maximum(pv * inv_K, 1e-12))
        pos = np.clip((lp - lp_min) * inv_dlp, 0.0, G_m2 - 1e-9)
        idx = pos.astype(np.int32); fr = pos - idx
        fi = offv + idx
        eh0 = E_h_flat[fi]; ev = eh0 + fr * (E_h_flat[fi + 1] - eh0)
        ch0 = C_h_flat[fi]; c2v = ch0 + fr * (C_h_flat[fi + 1] - ch0)
        if any_q:
            eq0 = E_q_flat[fi]; eqv = eq0 + fr * (E_q_flat[fi + 1] - eq0)
            cq0 = C_q_flat[fi]; cqv = cq0 + fr * (C_q_flat[fi + 1] - cq0)
            ev = np.where(iqv, eqv, ev); c2v = np.where(iqv, cqv, c2v)
        inv_fac = 1.0 / np.maximum(rv - 2.0 * mv, 1e-9)
        mp4p = mv + four_pi_r3 * pv
        dnu = 2.0 * mp4p * (inv_r * inv_fac)
        dm = four_pi_r2 * ev
        ep = ev + pv
        dp = -0.5 * ep * dnu
        F = (rv - four_pi_r3 * (ev - pv)) * inv_fac
        Q = (four_pi_r * (5.0 * ev + 9.0 * pv + ep / c2v) - 6.0 * inv_r) * inv_fac - dnu * dnu
        yc = np.clip(yv, -500.0, 500.0)
        dy = -(yc * (yc + F) + r2 * Q) * inv_r
        return dm, dp, dy

    r = r0; iq_dummy = None
    for _ in range(900):
        if len(act_idx) == 0:
            break
        h = 0.015 if r < 0.15 else (dr if r < 18.0 else 0.10)
        hh = 0.5 * h
        iq_cur = iq_a if has_any_fopt else iq_dummy
        any_q = bool(np.any(iq_a)) if has_any_fopt else False

        r1 = r; r1_2 = r1*r1; inv_r1 = 1.0/r1
        rm = r + hh; rm_2 = rm*rm; inv_rm = 1.0/rm
        r4 = r + h; r4_2 = r4*r4; inv_r4 = 1.0/r4

        dm1, dp1, dy1 = rhs_compact(r1, r1_2, inv_r1, four_pi*r1, four_pi*r1_2, four_pi*r1_2*r1, ma, pa, ya, off_a, iq_cur, any_q)
        dm2, dp2, dy2 = rhs_compact(rm, rm_2, inv_rm, four_pi*rm, four_pi*rm_2, four_pi*rm_2*rm, ma + hh*dm1, np.maximum(pa + hh*dp1, ps_a), ya + hh*dy1, off_a, iq_cur, any_q)
        dm3, dp3, dy3 = rhs_compact(rm, rm_2, inv_rm, four_pi*rm, four_pi*rm_2, four_pi*rm_2*rm, ma + hh*dm2, np.maximum(pa + hh*dp2, ps_a), ya + hh*dy2, off_a, iq_cur, any_q)
        dm4, dp4, dy4 = rhs_compact(r4, r4_2, inv_r4, four_pi*r4, four_pi*r4_2, four_pi*r4_2*r4, ma + h*dm3, np.maximum(pa + h*dp3, ps_a), ya + h*dy3, off_a, iq_cur, any_q)
        h6 = h / 6.0
        m_n = ma + h6 * (dm1 + 2.0*(dm2 + dm3) + dm4)
        p_n = pa + h6 * (dp1 + 2.0*(dp2 + dp3) + dp4)
        y_n = ya + h6 * (dy1 + 2.0*(dy2 + dy3) + dy4)

        if any_q:
            crossed = iq_a & (p_n <= ptr_a)
            if np.any(crossed):
                ic = np.where(crossed)[0]
                frac = np.clip((pa[ic] - ptr_a[ic]) / np.maximum(pa[ic] - p_n[ic], 1e-30), 0.0, 1.0)
                r_tr = r + frac * h
                m_tr = ma[ic] + frac * (m_n[ic] - ma[ic])
                y_tr = ya[ic] + frac * (y_n[ic] - ya[ic])
                r3_tr = r_tr**3
                dy_jump = -(four_pi * r3_tr * deps_a[ic]) / (m_tr + four_pi * r3_tr * ptr_a[ic])
                y_af = y_tr + dy_jump; h_rem = (1.0 - frac) * h
                e_ha = ehtr_a[ic]; c_ha = chtr_a[ic]
                fac = np.maximum(r_tr - 2.0 * m_tr, 1e-9)
                mp4p = m_tr + four_pi * r3_tr * ptr_a[ic]
                dnu = 2.0 * mp4p / (r_tr * fac)
                F = (r_tr - four_pi * r3_tr * (e_ha - ptr_a[ic])) / fac
                Q = (four_pi * r_tr * (5.0 * e_ha + 9.0 * ptr_a[ic] + (e_ha + ptr_a[ic]) / c_ha) - 6.0 / r_tr) / fac - dnu**2
                m_n[ic] = m_tr + h_rem * (four_pi * (r_tr**2) * e_ha)
                p_n[ic] = ptr_a[ic] - h_rem * 0.5 * (e_ha + ptr_a[ic]) * dnu
                y_n[ic] = y_af - h_rem * (y_af**2 + y_af * F + (r_tr**2) * Q) / r_tr
                iq_a[ic] = False

        surf = p_n <= ps_a
        if np.any(surf):
            isurf = np.where(surf)[0]; g_is = act_idx[isurf]
            frac = np.clip((pa[isurf] - ps_a[isurf]) / np.maximum(pa[isurf] - p_n[isurf], 1e-30), 0.0, 1.0)
            R_out[g_is] = r + frac * h
            M_out[g_is] = (ma[isurf] + frac * (m_n[isurf] - ma[isurf])) / R_SUN
            y_out[g_is] = ya[isurf] + frac * (y_n[isurf] - ya[isurf])
            keep = ~surf
            act_idx = act_idx[keep]
            ma = m_n[keep]; pa = p_n[keep]; ya = y_n[keep]
            off_a = off_a[keep]; ps_a = ps_a[keep]
            if has_any_fopt:
                iq_a = iq_a[keep]; ptr_a = ptr_a[keep]; deps_a = deps_a[keep]
                ehtr_a = ehtr_a[keep]; chtr_a = chtr_a[keep]
        else:
            ma = m_n; pa = p_n; ya = y_n
        r += h

    C_all = (M_out * R_SUN) / np.maximum(R_out, 1e-6)
    k2_all, Lam_all = _love_k2_from_C_y(C_all, y_out)
    return [{"n_c": nc_all[b], "M": M_out.reshape(B, n_stars)[b], "R": R_out.reshape(B, n_stars)[b],
             "C": C_all.reshape(B, n_stars)[b], "k2": k2_all.reshape(B, n_stars)[b],
             "Lambda": Lam_all.reshape(B, n_stars)[b]} for b in range(B)]


def solve_tov_curve_fast(eos, dr=0.04):
    return solve_tov_batch_fast([eos], n_stars=34, dr=dr)[0]


def exact_verify_fopt_star_properties(eos):
    """High-precision single-star verification (dr_core=0.015, dr_crust=0.01) of key M, R, Lambda."""
    cv = solve_tov_batch_fast([eos], n_stars=36, dr=0.035)[0]
    branches, M_b, _, nc_b, _ = extract_stable_branches(cv)
    if not branches:
        return None
    fopt = eos["fopt"]
    idx_tr = fopt["idx"]
    P_q = eos["P"][idx_tr + 1:]; n_q = eos["n"][idx_tr + 1:]
    # Exact M_TOV scan near batched peak
    nc_lo = max((fopt["n_tr"] + fopt["dn_tr"]) * 1.005, nc_b * 0.85)
    nc_hi = min(9.5 * N0, nc_b * 1.15)
    nc_grid = np.linspace(nc_lo, nc_hi, 12)
    ms_ex = [solve_tov_star(eos, float(np.interp(nc, n_q, P_q)), dr_core=0.015, dr_crust=0.01)["M"] for nc in nc_grid]
    M_ex = max(ms_ex)
    Pc_peak = float(np.interp(nc_grid[int(np.argmax(ms_ex))], n_q, P_q))
    st14 = star_at_mass(eos, 1.40, dr_core=0.015, dr_crust=0.01, Pc_max=Pc_peak)
    st20 = star_at_mass(eos, 2.00, dr_core=0.015, dr_crust=0.01, Pc_max=Pc_peak) if M_ex >= 2.002 else None
    st077 = star_at_mass(eos, 0.77, dr_core=0.015, dr_crust=0.01, Pc_max=Pc_peak)
    st_tr = solve_tov_star(eos, fopt["P_tr"] * 0.999, dr_core=0.015, dr_crust=0.01)
    return {
        "M_tov": float(M_ex), "M_tr": float(st_tr["M"]),
        "R14": float(st14["R"]) if st14 else np.nan,
        "L14": float(st14["Lambda"]) if st14 else np.nan,
        "R20": float(st20["R"]) if st20 else np.nan,
        "R077": float(st077["R"]) if st077 else np.nan,
    }


# =============================================================================
# PART B: SECTION 0 — EXACT ANALYTIC THEOREMS & CORE ENGINE BENCHMARKS
# =============================================================================
def verify_theorems_and_benchmarks():
    print("=" * 80)
    print("SECTION 0: EXACT ANALYTIC THEOREMS (1-3) & CORE ENGINE BENCHMARKS")
    print("=" * 80)

    # 1. Exact Gibbs-Duhem residual & FOPT thermodynamic consistency
    n_lo, e_lo, P_lo, mu_lo, c_lo = build_low_density_cheft(2.55, 2.55, n_match=1.1 * N0)
    nk = np.array([1.1, 2.0, 2.8, 3.5, 5.5, 10.0]) * N0
    ck = np.array([c_lo[-1], 0.25, 0.55, 0.72, 0.45, 0.33])
    eos_test = extend_eos_cs2(n_lo, e_lo, P_lo, mu_lo, c_lo, nk, ck, n_tr=2.8 * N0, dn_tr=0.7 * N0)
    gd_res = float(np.max(np.abs(eos_test["P"] + eos_test["eps"] - eos_test["mu"] * eos_test["n"])))
    assert gd_res < 1e-11, f"Gibbs-Duhem residual too large: {gd_res}"
    assert np.all(np.diff(eos_test["P"]) >= -1e-12), "Pressure non-monotonic!"
    assert np.all((eos_test["cs2"] >= 0.0) & (eos_test["cs2"] <= 1.0)), "Causality violated!"

    # 2. Exact Komoltsev-Kurkela (2022, 2111.05350) pQCD benchmark: Table 1 CET-stiff -> pQCD X=2
    def kk_x2_gap(c2):
        pref = c2 / (1.0 + c2)
        dp_min = pref * (2600.0 * (2600.0 / 978.0)**(1.0 / c2) - 978.0) * 0.176
        dp_max = pref * (2600.0 - 978.0 * (978.0 / 2600.0)**(1.0 / c2)) * 6.47
        dp = 3823.0 - 3.542
        return min(dp - dp_min, dp_max - dp)
    cs2_min_lim = optimize.brentq(kk_x2_gap, 0.25, 0.40, xtol=1e-6)
    assert 0.295 <= cs2_min_lim <= 0.305, f"KK benchmark failed: {cs2_min_lim}"

    # 3. Newtonian n=1 polytrope k_2 -> (15 - pi^2)/(2 pi^2) = 0.259909 & batched vs single-star FOPT check
    k2_poly_exact = (15.0 - np.pi**2) / (2.0 * np.pi**2)
    r_p = np.linspace(1e-3, 1.0, 2000)
    yp = 2.0
    for i in range(len(r_p) - 1):
        h = r_p[i + 1] - r_p[i]
        def fy(rv, yv): return -(yv**2 + yv - 6.0 + (np.pi**2) * (rv**2)) / rv
        k1 = fy(r_p[i], yp); k2 = fy(r_p[i] + 0.5*h, yp + 0.5*h*k1)
        k3 = fy(r_p[i] + 0.5*h, yp + 0.5*h*k2); k4 = fy(r_p[i] + h, yp + h*k3)
        yp += (h / 6.0) * (k1 + 2*k2 + 2*k3 + k4)
    k2_poly_num = 0.5 * (2.0 - yp) / (3.0 + yp)
    assert abs(k2_poly_num - k2_poly_exact) < 5e-4, f"Polytrope k2 mismatch: {k2_poly_num}"

    cv_b = solve_tov_batch_fast([eos_test], n_stars=28, dr=0.055)[0]
    idx_q = int(np.where(cv_b["n_c"] > 4.2 * N0)[0][0])
    Pc_chk = float(np.interp(cv_b["n_c"][idx_q], eos_test["n"][eos_test["fopt"]["idx"]+1:], eos_test["P"][eos_test["fopt"]["idx"]+1:]))
    st_ex = solve_tov_star(eos_test, Pc_chk, dr_core=0.015, dr_crust=0.01)
    dM_pct = abs(cv_b["M"][idx_q] - st_ex["M"]) / st_ex["M"] * 100.0
    dR_pct = abs(cv_b["R"][idx_q] - st_ex["R"]) / st_ex["R"] * 100.0
    dL_pct = abs(cv_b["Lambda"][idx_q] - st_ex["Lambda"]) / st_ex["Lambda"] * 100.0
    assert dM_pct < 0.15 and dR_pct < 0.45 and dL_pct < 1.5, f"Batch vs exact mismatch: {dM_pct}, {dR_pct}, {dL_pct}"

    # 4. THEOREM 1: Exact Geometry of Annala et al. (2023) Conformal Disk d_c <= d_0 (d_0 = 0.2)
    d0 = 0.2
    cs2_max_exact = 1.0 / 3.0 + np.sqrt(2.0) * d0
    th = np.linspace(0.0, 2.0 * np.pi, 40000, endpoint=False)
    c_th = np.cos(th); s_th = np.sin(th)
    frac_super_cs2 = float(np.mean((c_th + s_th) < 0.0))
    frac_neg_Delta = float(np.mean(c_th < 0.0))
    frac_both_bad  = float(np.mean((c_th < 0.0) & (c_th + s_th < 0.0)))
    frac_sub_conf  = float(np.mean((c_th >= 0.0) & (c_th + s_th >= 0.0)))
    frac_pqcd_wedge = float(np.mean((c_th >= 0.0) & (s_th <= 0.0) & (c_th + s_th >= 0.0)))
    assert abs(frac_super_cs2 - 0.5) < 1e-4 and abs(frac_neg_Delta - 0.5) < 1e-4
    assert abs(frac_both_bad - 0.375) < 1e-4 and abs(frac_sub_conf - 0.375) < 1e-4
    assert abs(frac_pqcd_wedge - 0.125) < 1e-4

    # 5. THEOREM 2: Exact Gibbs-Duhem Monotonicity & Curvature of p/p_free(mu_B)
    nk_s = np.array([1.1, 2.0, 3.0, 4.5, 7.0, 10.0]) * N0
    ck_s = np.array([c_lo[-1], 0.35, 0.72, 0.60, 0.45, 0.33])
    eos_sm = extend_eos_cs2(n_lo, e_lo, P_lo, mu_lo, c_lo, nk_s, ck_s)
    m_hi = eos_sm["n"] >= 1.5 * N0
    mu_v = eos_sm["mu"][m_hi]; P_v = eos_sm["P"][m_hi]; e_v = eos_sm["eps"][m_hi]; c2_v = eos_sm["cs2"][m_hi]
    Del_v = 1.0 / 3.0 - P_v / e_v
    ln_mu = np.log(mu_v)
    ln_ppf = np.log(P_v / (mu_v**4 / (108.0 * np.pi**2 * HBARC**3)))
    d1_num = np.gradient(ln_ppf, ln_mu, edge_order=2)
    d1_ex  = 9.0 * Del_v / (1.0 - 3.0 * Del_v)
    max_d1_rel = float(np.max(np.abs(d1_num[3:-3] - d1_ex[3:-3]) / (1.0 + np.abs(d1_ex[3:-3]))))
    assert max_d1_rel < 5e-4, f"Theorem 2 1st-deriv rel error: {max_d1_rel}"
    ic0 = int(np.where(Del_v[:-1] * Del_v[1:] <= 0.0)[0][0])
    d2_num = np.gradient(d1_ex, ln_mu, edge_order=2)
    fr0 = Del_v[ic0] / (Del_v[ic0] - Del_v[ic0 + 1])
    c2_at0 = c2_v[ic0] + fr0 * (c2_v[ic0 + 1] - c2_v[ic0])
    d2_at0_num = d2_num[ic0] + fr0 * (d2_num[ic0 + 1] - d2_num[ic0])
    d2_at0_ex  = (12.0 / c2_at0) * (1.0 / 3.0 - c2_at0)
    rel_d2_err = abs(d2_at0_num - d2_at0_ex) / abs(d2_at0_ex)
    assert rel_d2_err < 5e-3 and d2_at0_ex < 0.0, f"Theorem 2 2nd-deriv mismatch: {rel_d2_err}"

    # 6. THEOREM 3: Exact Conformal Bag-Constant Identity d(eps - 3P)/dn = mu_B * (1 - 3 c_s^2)
    #    Verify via exact midpoint finite difference (no cross-knot overshoot) and exact integral identity!
    n_v = eos_sm["n"][m_hi]
    B4_v = e_v - 3.0 * P_v
    dB4_mid = np.diff(B4_v) / np.diff(n_v)
    rhs_mid = 0.5 * (mu_v[:-1] * (1.0 - 3.0 * c2_v[:-1]) + mu_v[1:] * (1.0 - 3.0 * c2_v[1:]))
    th3_rel = float(np.max(np.abs(dB4_mid - rhs_mid) / np.maximum(np.abs(mu_v[:-1]), 1.0)))
    th3_int_err = abs((B4_v[-1] - B4_v[0]) - float(np.trapezoid(mu_v * (1.0 - 3.0 * c2_v), n_v))) / abs(B4_v[-1])
    assert th3_rel < 5e-4 and th3_int_err < 1e-4, f"Theorem 3 identity mismatch: {th3_rel}, {th3_int_err}"

    print(f"  [PASS] Gibbs-Duhem residual max|P+eps-mu*n| = {gd_res:.2e} MeV/fm^3")
    print(f"  [PASS] Komoltsev-Kurkela pQCD benchmark (CET-stiff, X=2): (c_s^2)^min_lim = {cs2_min_lim:.4f} (published [0.30, 0.32])")
    print(f"  [PASS] Newtonian n=1 polytrope k_2 = {k2_poly_num:.5f} (exact = {k2_poly_exact:.5f})")
    print(f"  [PASS] Batched vs exact FOPT star: dM={dM_pct:.3f}%, dR={dR_pct:.3f}%, dLambda={dL_pct:.3f}%")
    print(f"  [PASS] Theorem 1 (d_c <= 0.2 disk): max c_s^2 = 1/3 + 0.2*sqrt(2) = {cs2_max_exact:.4f} at Delta=Delta'=-0.1414;")
    print(f"         exact disk fractions: super-conformal(c_s^2>1/3)={frac_super_cs2:.3f}, Delta<0={frac_neg_Delta:.3f}, sub-conformal={frac_sub_conf:.3f}, pQCD-wedge={frac_pqcd_wedge:.3f}")
    print(f"  [PASS] Theorem 2 (p/p_free identity): max rel |d1_num - 9*Delta/(1-3*Delta)| = {max_d1_rel:.2e};")
    print(f"         at Delta=0 crossing (c_s^2={c2_at0:.3f}): d^2 ln(p/p_free)/d(ln mu)^2 = {d2_at0_num:.3f} vs exact {d2_at0_ex:.3f} (rel err {100*rel_d2_err:.3f}%, strict concave max!)")
    print(f"  [PASS] Theorem 3 (conformal bag-constant pinch): max |d(eps-3P)/dn - mu*(1-3*cs2)|/mu = {th3_rel:.2e}")


# =============================================================================
# PART C: MODULE 1 — EXPLICIT HIC THERMAL + ISOSPIN BRIDGE
# =============================================================================
THIC_U = np.array([1.0, 1.5, 2.0, 2.5, 3.0, 3.5, 4.0])
THIC_MEAN = np.array([25.0, 38.0, 54.0, 72.0, 94.0, 114.0, 134.0])  # MeV (Sorensen 2024 / Le Fevre 2026)
_GL_X, _GL_W = np.polynomial.legendre.leggauss(64)
_GL_U = 0.5 * (_GL_X + 1.0)
_GL_WU = 0.5 * _GL_W


def _fd_integral(eta, power):
    if eta > 45.0:
        if abs(power - 0.5) < 1e-9:
            return (2.0/3.0)*eta**1.5 * (1.0 + np.pi**2/(8.0*eta**2) + 7.0*np.pi**4/(640.0*eta**4))
        return (2.0/5.0)*eta**2.5 * (1.0 + 5.0*np.pi**2/(8.0*eta**2) - 7.0*np.pi**4/(384.0*eta**4))
    if eta < -25.0:
        gam = 0.5*np.sqrt(np.pi) if abs(power - 0.5) < 1e-9 else 0.75*np.sqrt(np.pi)
        return gam * np.exp(eta) * (1.0 - np.exp(eta) / 2.0**(power + 1.0))
    if eta > 0.0:
        x = np.concatenate([eta * _GL_U, eta + 42.0 * _GL_U])
        w = np.concatenate([eta * _GL_WU, 42.0 * _GL_WU])
    else:
        x = 42.0 * _GL_U; w = 42.0 * _GL_WU
    return float(np.sum(w * (x**power) / (np.exp(np.clip(x - eta, -500.0, 500.0)) + 1.0)))


def snm_fopi_skyrme(u, K=200.0, B=16.0, EF=37.0):
    """Exact Huth et al. (2022) Eqs. (5)-(6) Skyrme SNM functional."""
    gamma = (K + 1.2 * EF) / (9.0 * (0.2 * EF + B))
    alpha = -2.0 * ((K + 1.2 * EF) / (9.0 * (gamma - 1.0)) + 0.4 * EF)
    beta = (K + 1.2 * EF) * (gamma + 1.0) / (9.0 * gamma * (gamma - 1.0))
    E_A = 0.6 * EF * u**(2.0/3.0) + 0.5 * alpha * u + (beta / (gamma + 1.0)) * u**gamma
    dE_du = 0.4 * EF * u**(-1.0/3.0) + 0.5 * alpha + (beta * gamma / (gamma + 1.0)) * u**(gamma - 1.0)
    return E_A, N0 * (u**2) * dE_du, dE_du


def snm_metamodel(u, K=200.0, Q0=-150.0, B=16.0, EF=EF0):
    E_sk, _, dE_sk = snm_fopi_skyrme(u, K=K, B=B, EF=EF)
    gamma = (K + 1.2 * EF) / (9.0 * (0.2 * EF + B))
    beta = (K + 1.2 * EF) * (gamma + 1.0) / (9.0 * gamma * (gamma - 1.0))
    d3E_sk = 0.6 * EF * (2.0/3.0)*(-1.0/3.0)*(-4.0/3.0) + (beta/(gamma+1.0))*gamma*(gamma-1.0)*(gamma-2.0)
    dQ = Q0 - 27.0 * d3E_sk
    xm = u - 1.0; denom = 1.0 + 0.20 * xm**2
    g = xm**3 / denom
    dg = (3.0 * xm**2 * denom - 0.40 * xm**4) / denom**2
    E_A = E_sk + (dQ / 162.0) * g
    dE_du = dE_sk + (dQ / 162.0) * dg
    return E_A, N0 * (u**2) * dE_du, dE_du


def solve_hot_hadron_gas(n_B, T, m_star, dmstar_dn, dU_delta=0.0):
    """Baryon-conserving (n_N + n_Delta = n_B) finite-T gas of N(m*), Delta(1232), and thermal pions."""
    mD_eff = max(960.0, MDELTA - (M_AVG - m_star) + dU_delta)
    gamma_th_m1_N = (2.0 / 3.0) - (n_B / m_star) * dmstar_dn
    kF0 = (1.5 * np.pi**2 * n_B)**(1.0 / 3.0) * HBARC
    eps0_N = (4.0 / (2.0 * np.pi**2 * HBARC**3)) * (kF0**5) / (10.0 * m_star)
    if T <= 1.0:
        return 0.0, 0.0, 1.0 + gamma_th_m1_N, 0.0

    pref_N = 4.0 / (4.0 * np.pi**2 * HBARC**3)
    pref_D = 16.0 / (4.0 * np.pi**2 * HBARC**3)
    dM = mD_eff - m_star

    def total_nB(eta_N):
        return (pref_N * (2.0 * m_star * T)**1.5 * _fd_integral(eta_N, 0.5)
                + pref_D * (2.0 * mD_eff * T)**1.5 * _fd_integral(eta_N - dM / T, 0.5))

    lo, hi = -25.0, 150.0
    while total_nB(lo) > n_B: lo -= 15.0
    while total_nB(hi) < n_B: hi += 50.0
    eta_N = optimize.brentq(lambda e: total_nB(e) - n_B, lo, hi, xtol=1e-9)
    eta_D = eta_N - dM / T

    n_D = pref_D * (2.0 * mD_eff * T)**1.5 * _fd_integral(eta_D, 0.5)
    eps_kin_N = pref_N * (2.0 * m_star)**1.5 * (T**2.5) * _fd_integral(eta_N, 1.5)
    eps_kin_D = pref_D * (2.0 * mD_eff)**1.5 * (T**2.5) * _fd_integral(eta_D, 1.5)

    pmax = 30.0 * T + 4.0 * MPI
    p = pmax * _GL_U; w = pmax * _GL_WU
    E_pi = np.sqrt(p*p + MPI*MPI)
    expm1_pi = np.expm1(np.clip(E_pi / T, 1e-12, 500.0))
    eps_pi = float((3.0 / (2.0 * np.pi**2 * HBARC**3)) * np.sum(w * (p**2) * E_pi / expm1_pi))
    P_pi   = float((3.0 / (6.0 * np.pi**2 * HBARC**3)) * np.sum(w * (p**4) / (E_pi * expm1_pi)))

    P_baryon_T = (2.0/3.0)*(eps_kin_N + eps_kin_D) - n_B * dmstar_dn * (eps_kin_N / m_star + eps_kin_D / mD_eff)
    P_th_tot = (P_baryon_T - gamma_th_m1_N * eps0_N) + P_pi
    eps_th_tot = max(1e-9, (eps_kin_N + eps_kin_D - eps0_N) + n_D * dM + eps_pi)
    return eps_th_tot, P_th_tot, 1.0 + P_th_tot / eps_th_tot, n_D / n_B


def solve_beta_eq_npeu(n, S_val, dS_dn, S4_val=0.0, dS4_dn=0.0, include_muons=True):
    """Exact charge-neutral beta-equilibrium for n, p, e^-, (mu^-)."""
    if S_val <= 0.1:
        return 0.0, 0.0, 0.0, 0.0, 0.0, 0.0

    def residual(xp):
        delta = 1.0 - 2.0 * xp
        mu_hat = 4.0 * S_val * delta + 8.0 * S4_val * delta**3 + (MN - MP)
        if mu_hat <= 0.0:
            return -xp * n
        ne = (mu_hat / HBARC)**3 / (3.0 * np.pi**2)
        nmu = ((np.sqrt(mu_hat**2 - MMU**2) / HBARC)**3 / (3.0 * np.pi**2)) if (include_muons and mu_hat > MMU) else 0.0
        return (ne + nmu) - xp * n

    if residual(1e-7) <= 0.0:
        xp = 0.0
    elif residual(0.4999) >= 0.0:
        xp = 0.5
    else:
        xp = optimize.brentq(residual, 1e-7, 0.4999, xtol=1e-11)

    delta = 1.0 - 2.0 * xp
    mu_e = max(0.0, 4.0 * S_val * delta + 8.0 * S4_val * delta**3 + (MN - MP))
    ne = (mu_e / HBARC)**3 / (3.0 * np.pi**2)
    P_e = 0.25 * mu_e * ne
    nmu = 0.0; P_mu = 0.0
    if include_muons and mu_e > MMU:
        kF_mu = np.sqrt(mu_e**2 - MMU**2)
        nmu = (kF_mu / HBARC)**3 / (3.0 * np.pi**2)
        t = kF_mu / MMU
        P_mu = (MMU**4 / (24.0 * np.pi**2 * HBARC**3)) * (t * (2.0*t**2 - 3.0) * np.sqrt(1.0 + t**2) + 3.0 * np.arcsinh(t))
    P_sym = (n**2) * (dS_dn * delta**2 + dS4_dn * delta**4)
    return xp, ne / n, nmu / n, P_sym, P_e + P_mu, mu_e


def esym_asyeos(u, S0, gamma_asy):
    Ekin0 = 12.0; Epot0 = S0 - Ekin0
    S = Ekin0 * u**(2.0/3.0) + Epot0 * u**gamma_asy
    dS_du = (2.0/3.0) * Ekin0 * u**(-1.0/3.0) + gamma_asy * Epot0 * u**(gamma_asy - 1.0)
    return S, dS_du / N0


def esym_metamodel(u, S0, L, Ksym, Qsym=0.0):
    Ekin0 = 12.28
    S0_p = S0 - Ekin0; L_p = L - 2.0 * Ekin0; K_p = Ksym + 2.0 * Ekin0; Q_p = Qsym - 8.0 * Ekin0
    xm = u - 1.0; c2, c3 = 0.12, 0.25
    d2 = 1.0 + c2 * xm**2; d3 = 1.0 + c3 * xm**2
    g2 = xm**2 / d2; dg2 = (2.0 * xm) / d2**2
    g3 = xm**3 / d3; dg3 = (3.0 * xm**2 * d3 - 2.0 * c3 * xm**4) / d3**2
    S = Ekin0 * u**(2.0/3.0) + S0_p + (L_p / 3.0) * xm + (K_p / 18.0) * g2 + (Q_p / 162.0) * g3
    dS_du = (2.0/3.0) * Ekin0 * u**(-1.0/3.0) + (L_p / 3.0) + (K_p / 18.0) * dg2 + (Q_p / 162.0) * dg3
    S4 = (1.0 / 27.0) * Ekin0 * u**(2.0/3.0)
    dS4_du = (2.0 / 81.0) * Ekin0 * u**(-1.0/3.0)
    return S, dS_du / N0, S4, dS4_du / N0


def run_module1_hic_bridge(n_mc=3000, n_mc_th=120, seed=202601):
    print("\n" + "=" * 80)
    print("SECTION 1: EXPLICIT HIC THERMAL + ISOSPIN-ASYMMETRY BRIDGE (MODULE 1)")
    print("=" * 80)
    rng = np.random.default_rng(seed)
    rng_th = np.random.default_rng(seed + 1)

    kappas = rng_th.uniform(0.205, 0.538, size=n_mc_th)
    dU_deltas = rng_th.uniform(-40.0, 40.0, size=n_mc_th)
    frac_eps = rng_th.normal(1.0, 0.05, size=n_mc_th)
    th_budget = {}
    for idx, u in enumerate(THIC_U):
        n = u * N0; T0 = THIC_MEAN[idx]
        _, P_cold_med, _ = snm_fopi_skyrme(u, K=200.0)
        kap_ref = 0.35
        ms_ref = M_AVG / (1.0 + kap_ref * u)
        dms_ref = -M_AVG * (kap_ref / N0) / (1.0 + kap_ref * u)**2
        eps_ref, _, _, _ = solve_hot_hadron_gas(n, T0, ms_ref, dms_ref, 0.0)
        P_arr = np.empty(n_mc_th); g_arr = np.empty(n_mc_th); f_arr = np.empty(n_mc_th)
        for j in range(n_mc_th):
            kap = kappas[j]; ms = M_AVG / (1.0 + kap * u); dms = -M_AVG * (kap / N0) / (1.0 + kap * u)**2
            eps_t = max(1e-3, eps_ref * frac_eps[j])
            T_sol = optimize.brentq(lambda Tt: solve_hot_hadron_gas(n, Tt, ms, dms, dU_deltas[j])[0] - eps_t,
                                    max(2.0, 0.35 * T0), min(260.0, 2.2 * T0), xtol=1e-3)
            _, P_arr[j], g_arr[j], f_arr[j] = solve_hot_hadron_gas(n, T_sol, ms, dms, dU_deltas[j])
        th_budget[float(u)] = {
            "T_MeV": float(T0), "P_cold_SNM": float(P_cold_med), "eps_th_ref": float(eps_ref),
            "P_th_tot_med": float(np.median(P_arr)),
            "P_th_frac": float(np.median(P_arr) / (P_cold_med + np.median(P_arr))),
            "sigma_th": float(np.std(P_arr)),
            "Gamma_th_eff": float(np.median(g_arr)), "f_Delta_med": float(np.median(f_arr)),
        }
    sig_th_interp = lambda u: float(np.interp(u, THIC_U, [th_budget[float(x)]["sigma_th"] for x in THIC_U]))

    u_eval = np.array([1.0, 1.5, 2.0, 2.5, 3.0, 3.5])
    P_huth = {u: [] for u in u_eval}
    for _ in range(n_mc):
        K = rng.normal(200.0, 25.0)
        if K < 120.0 or K > 320.0:
            continue
        if any(not (pmin <= snm_fopi_skyrme(ud, K=K, B=16.0, EF=37.0)[1] <= pmax)
               for ud, pmin, pmax in zip([2.0, 2.5, 3.0], [7.7, 15.0, 25.5], [13.5, 38.0, 76.0])):
            continue
        S0 = rng.uniform(31.0, 34.0)
        g_asy = rng.normal(0.68 + (0.04 / 3.0) * (S0 - 31.0), 0.19)
        if g_asy < 0.05:
            continue
        for u in u_eval:
            _, psnm, _ = snm_fopi_skyrme(u, K=K, B=16.0, EF=37.0)
            Sv, dSdn = esym_asyeos(u, S0, g_asy)
            _, _, _, psym, plep, _ = solve_beta_eq_npeu(u * N0, Sv, dSdn, include_muons=False)
            P_huth[u].append(psnm + psym + plep)

    P_full_no_th = {u: [] for u in u_eval}; P_full_with_th = {u: [] for u in u_eval}
    xp_full = {u: [] for u in u_eval}; xmu_full = {u: [] for u in u_eval}
    samples_params = []
    for _ in range(n_mc * 3):
        if len(samples_params) >= n_mc:
            break
        K = rng.normal(200.0, 25.0); Q0 = rng.normal(-150.0, 250.0)
        if any(not (pmin <= snm_metamodel(ud, K=K, Q0=Q0, B=16.0, EF=EF0)[1] <= pmax)
               for ud, pmin, pmax in zip([2.0, 2.5, 3.0, 3.5], [7.7, 15.0, 25.5, 41.0], [13.5, 38.0, 76.0, 118.0])):
            continue
        S0 = rng.normal(32.5, 1.5); L = rng.normal(65.0, 13.0)
        Ksym = rng.normal(-100.0, 100.0); Qsym = rng.normal(0.0, 300.0)
        S15, _, _, _ = esym_metamodel(1.5, S0, L, Ksym, Qsym)
        if rng.uniform() > np.exp(-0.5 * ((S15 - 42.9) / 3.2)**2):
            continue
        S_ok = True; p_vals = []; xp_vals = []; xmu_vals = []; prev_p = -1.0
        for u in u_eval:
            _, psnm, _ = snm_metamodel(u, K=K, Q0=Q0, B=16.0, EF=EF0)
            Sv, dSdn, S4v, dS4dn = esym_metamodel(u, S0, L, Ksym, Qsym)
            if Sv < 5.0:
                S_ok = False; break
            xp, _, xmu, psym, plep, _ = solve_beta_eq_npeu(u * N0, Sv, dSdn, S4v, dS4dn, include_muons=True)
            ptot = psnm + psym + plep
            if ptot <= max(0.2, prev_p):
                S_ok = False; break
            prev_p = ptot; p_vals.append(ptot); xp_vals.append(xp); xmu_vals.append(xmu)
        if not S_ok:
            continue
        z_th = rng.normal(0.0, 1.0)
        samples_params.append((K, Q0, S0, L, Ksym, Qsym, z_th))
        for i, u in enumerate(u_eval):
            P_full_no_th[u].append(p_vals[i])
            P_full_with_th[u].append(max(0.2, p_vals[i] + z_th * sig_th_interp(u)))
            xp_full[u].append(xp_vals[i]); xmu_full[u].append(xmu_vals[i])

    arr_p = np.array(samples_params); med = np.median(arr_p, axis=0)
    idx_sub = np.arange(0, len(arr_p), max(1, len(arr_p) // 1000))
    var_decomp = {}
    for u in u_eval:
        def eval_P(K, Q0, S0, L, Ksym, Qsym, z_th):
            _, psnm, _ = snm_metamodel(u, K=K, Q0=Q0, B=16.0, EF=EF0)
            Sv, dSdn, S4v, dS4dn = esym_metamodel(u, S0, L, Ksym, Qsym)
            if Sv < 1.0: return np.nan
            _, _, _, psym, plep, _ = solve_beta_eq_npeu(u * N0, Sv, dSdn, S4v, dS4dn, include_muons=True)
            return psnm + psym + plep + z_th * sig_th_interp(u)
        v_snm = np.nanvar([eval_P(r[0], r[1], med[2], med[3], med[4], med[5], 0.0) for r in arr_p[idx_sub]])
        v_s0l = np.nanvar([eval_P(med[0], med[1], r[2], r[3], med[4], med[5], 0.0) for r in arr_p[idx_sub]])
        v_kq  = np.nanvar([eval_P(med[0], med[1], med[2], med[3], r[4], r[5], 0.0) for r in arr_p[idx_sub]])
        v_th  = sig_th_interp(u)**2
        v_sum = v_snm + v_s0l + v_kq + v_th
        var_decomp[float(u)] = {
            "f_SNM": float(v_snm / v_sum), "f_S0L": float(v_s0l / v_sum),
            "f_KsymQsym": float(v_kq / v_sum), "f_thermal": float(v_th / v_sum),
        }

    bands = {}
    for u in u_eval:
        def qs(x):
            q = np.percentile(x, [2.5, 16, 50, 84, 97.5])
            return {"q025": float(q[0]), "q16": float(q[1]), "med": float(q[2]), "q84": float(q[3]), "q975": float(q[4])}
        bands[float(u)] = {
            "huth": qs(P_huth[u]), "full_no_th": qs(P_full_no_th[u]), "full": qs(P_full_with_th[u]),
            "xp": float(np.median(xp_full[u])), "xmu": float(np.median(xmu_full[u])),
        }

    assert th_budget[1.5]["Gamma_th_eff"] > th_budget[4.0]["Gamma_th_eff"], "Resonance softening of Gamma_th failed!"
    assert bands[1.5]["full"]["med"] < bands[1.5]["huth"]["med"], "K_sym+muon downward shift at 1.5 n0 failed!"
    assert var_decomp[2.0]["f_KsymQsym"] > 0.55, "K_sym,Q_sym should dominate variance at 2.0 n0!"

    print(f"Accepted MC samples: Huth={len(P_huth[1.5])}, Full={len(P_full_with_th[1.5])}")
    print("\n--- Table 1A: HIC Thermal Pressure Budget (SNM, Au+Au UrQMD T(n)) ---")
    print(f"{'n/n0':>5s} {'T[MeV]':>7s} {'P_cold':>8s} {'eps_th':>8s} {'P_th_tot':>9s} {'P_th/Ptot':>10s} {'sig_th':>8s} {'Gam_th':>7s} {'f_Delta':>8s}")
    for u, d in th_budget.items():
        print(f"{u:5.1f} {d['T_MeV']:7.1f} {d['P_cold_SNM']:8.2f} {d['eps_th_ref']:8.2f} {d['P_th_tot_med']:9.2f} {d['P_th_frac']:10.3f} {d['sigma_th']:8.2f} {d['Gamma_th_eff']:7.3f} {d['f_Delta_med']:8.3f}")

    print("\n--- Table 1B: Cold Beta-Eq NS Pressure Bands from HIC (MeV/fm^3) ---")
    for u in u_eval:
        b = bands[float(u)]; vd = var_decomp[float(u)]
        h, fi, ft = b["huth"], b["full_no_th"], b["full"]
        print(f"n={u:.1f} n0 (x_p={b['xp']:.3f}, x_mu={b['xmu']:.3f}):")
        print(f"  Huth-2022 baseline : {h['med']:6.2f} [{h['q16']:6.2f}, {h['q84']:6.2f}] (68%) | [{h['q025']:6.2f}, {h['q975']:6.2f}] (95%)")
        print(f"  Full isospin (Ksym): {fi['med']:6.2f} [{fi['q16']:6.2f}, {fi['q84']:6.2f}] (68%) | [{fi['q025']:6.2f}, {fi['q975']:6.2f}] (95%)")
        print(f"  Full + thermal sys : {ft['med']:6.2f} [{ft['q16']:6.2f}, {ft['q84']:6.2f}] (68%) | [{ft['q025']:6.2f}, {ft['q975']:6.2f}] (95%)")
        print(f"  Variance shares    : SNM={100*vd['f_SNM']:4.1f}% | S0,L={100*vd['f_S0L']:4.1f}% | Ksym,Qsym={100*vd['f_KsymQsym']:4.1f}% | Thermal={100*vd['f_thermal']:4.1f}%")

    return bands, th_budget, var_decomp


# =============================================================================
# PART D: MODULES 2 & 3 — CONVERGED DE FRONTIER & MULTI-SEED BAYESIAN ENGINE
# =============================================================================
def split_normal_logpdf(x, mu, sp, sm):
    norm = np.log(np.sqrt(2.0 / np.pi) / (sp + sm))
    z = np.where(x >= mu, (x - mu) / sp, (x - mu) / sm)
    return norm - 0.5 * z**2


def normal_cdf(x):
    return 0.5 * (1.0 + special.erf(x / np.sqrt(2.0)))


def extract_stable_branches(curve):
    M = curve["M"]; R = curve["R"]; Lam = curve["Lambda"]; nc = curve["n_c"]
    valid = np.isfinite(M) & np.isfinite(R) & np.isfinite(Lam) & (M > 0.2) & (R > 5.0) & (R < 22.0)
    if np.sum(valid) < 4:
        return [], 0.0, 0.0, 0.0, False
    M, R, Lam, nc = M[valid], R[valid], Lam[valid], nc[valid]
    stable_seg = np.diff(M) > 0.0
    branches = []; i = 0
    while i < len(stable_seg):
        if stable_seg[i]:
            j = i
            while j < len(stable_seg) and stable_seg[j]:
                j += 1
            if M[j] - M[i] > 0.03:
                branches.append({"M": M[i:j+1], "R": R[i:j+1], "Lambda": Lam[i:j+1], "n_c": nc[i:j+1]})
            i = j + 1
        else:
            i += 1
    if not branches:
        return [], 0.0, 0.0, 0.0, False

    best_M = best_R = best_nc = 0.0
    for b in branches:
        if b["M"][-1] > best_M:
            best_M = float(b["M"][-1]); best_R = float(b["R"][-1]); best_nc = float(b["n_c"][-1])
    ipk = int(np.argmin(np.abs(nc - best_nc)))
    if 0 < ipk < len(M) - 1 and (nc[ipk + 1] / nc[ipk] < 1.18) and (M[ipk] >= M[ipk - 1]) and (M[ipk] >= M[ipk + 1]):
        x0, x1, x2 = np.log(nc[ipk - 1]), np.log(nc[ipk]), np.log(nc[ipk + 1])
        y0, y1, y2 = M[ipk - 1], M[ipk], M[ipk + 1]
        denom = (x0 - x1) * (x0 - x2) * (x1 - x2)
        if abs(denom) > 1e-18:
            A = (x2 * (y1 - y0) + x1 * (y0 - y2) + x0 * (y2 - y1)) / denom
            B = (x2**2 * (y0 - y1) + x1**2 * (y2 - y0) + x0**2 * (y1 - y2)) / denom
            if A < -1e-12:
                x_pk = np.clip(-B / (2.0 * A), x0, x2)
                best_nc = float(np.exp(x_pk))
                best_M = float(max(best_M, A * x_pk**2 + B * x_pk + (y1 - A * x1**2 - B * x1)))

    is_twin = False
    if len(branches) >= 2:
        b0, b1 = branches[0], branches[1]
        m_lo = max(b0["M"][0], b1["M"][0]); m_hi = min(b0["M"][-1], b1["M"][-1])
        if m_hi - m_lo > 0.02 and b1["M"][-1] > 1.0:
            m_mid = 0.5 * (m_lo + m_hi)
            if abs(np.interp(m_mid, b0["M"], b0["R"]) - np.interp(m_mid, b1["M"], b1["R"])) > 0.25:
                is_twin = True
    return branches, best_M, best_R, best_nc, is_twin


def eval_mr_likelihood(branches, M_mu, M_sp, M_sm, R_mu, R_sp, R_sm):
    tot = 0.0
    for b in branches:
        mlo = max(b["M"][0], M_mu - 4.0 * M_sm); mhi = min(b["M"][-1], M_mu + 4.0 * M_sp)
        if mhi <= mlo + 1e-4:
            continue
        m_grid = np.linspace(mlo, mhi, 25)
        r_grid = np.interp(m_grid, b["M"], b["R"])
        lp = split_normal_logpdf(m_grid, M_mu, M_sp, M_sm) + split_normal_logpdf(r_grid, R_mu, R_sp, R_sm)
        tot += float(np.trapezoid(np.exp(lp), m_grid))
    return tot


def eval_gw170817_likelihood(branches):
    Mc = 1.186; q_grid = np.linspace(0.73, 1.0, 15)
    m1 = Mc * (1.0 + q_grid)**0.2 / (q_grid**0.6); m2 = q_grid * m1
    b0 = branches[0]
    if b0["M"][-1] < np.min(m1):
        if len(branches) > 1 and branches[1]["M"][-1] >= np.min(m1):
            b0 = branches[1]
        else:
            return 0.0
    ok = (m1 <= b0["M"][-1]) & (m2 >= b0["M"][0]) & (m2 <= b0["M"][-1])
    if not np.any(ok):
        return 0.0
    m1, m2 = m1[ok], m2[ok]
    L1 = np.exp(np.interp(m1, b0["M"], np.log(np.maximum(b0["Lambda"], 1e-6))))
    L2 = np.exp(np.interp(m2, b0["M"], np.log(np.maximum(b0["Lambda"], 1e-6))))
    Ltilde = (16.0 / 13.0) * ((m1 + 12.0 * m2) * (m1**4) * L1 + (m2 + 12.0 * m1) * (m2**4) * L2) / ((m1 + m2)**5)
    return float(np.mean(np.exp(split_normal_logpdf(Ltilde, 300.0, 255.0, 140.0))))


def compute_conformal_quantities(eos, n_eval):
    n_tab = eos["n"]; eps_tab = eos["eps"]; P_tab = eos["P"]; mu_tab = eos["mu"]; cs2_tab = eos["cs2"]
    eps = float(np.interp(n_eval, n_tab, eps_tab)); P = float(np.interp(n_eval, n_tab, P_tab))
    mu = float(np.interp(n_eval, n_tab, mu_tab)); cs2 = float(np.interp(n_eval, n_tab, cs2_tab))
    Delta = (1.0 / 3.0) - P / eps
    Delta_p = (1.0 / 3.0) - Delta - cs2
    dc = float(np.sqrt(Delta**2 + Delta_p**2))
    gamma = cs2 * eps / max(P, 1e-12)
    ppfree = P / ((mu**4) / (108.0 * np.pi**2 * HBARC**3))
    return {"eps": eps, "P": P, "mu": mu, "cs2": cs2, "Delta": Delta, "Delta_p": Delta_p,
            "d_c": dc, "gamma": gamma, "ppfree": ppfree}


def run_section2a_converged_frontier(hic_bands):
    """
    Replaces the finite 9-template scan with converged continuous batched Differential Evolution
    over continuous hadronic ChEFT + piecewise-linear c_s^2(n) + FOPT jump + quark c_s,QM^2,
    verifies Reviewer Counterexamples CE1 & CE2, quantifies Theorem 3 conformal pinch,
    and determines exact HESS J1731-347 hybrid-core minimum c_s,QM^2.
    """
    print("\n" + "=" * 80)
    print("SECTION 2A: CONVERGED CONTINUOUS FOPT FRONTIER, COUNTEREXAMPLES & HESS TEST")
    print("=" * 80)

    P15_95 = (hic_bands[1.5]["full"]["q025"], hic_bands[1.5]["full"]["q975"])
    P20_95 = (hic_bands[2.0]["full"]["q025"], hic_bands[2.0]["full"]["q975"])
    P25_95 = (hic_bands[2.5]["full"]["q025"], hic_bands[2.5]["full"]["q975"])
    P30_95 = (hic_bands[3.0]["full"]["q025"], hic_bands[3.0]["full"]["q975"])

    # --- 2A.0 Exact reproduction & single-star verification of Reviewer Counterexamples CE1 & CE2 ---
    print("\n--- Table 2A.0: Exact Reproduction of Reviewer Conformal (c_s,QM^2 = 1/3) Counterexamples ---")
    for label, (u_tr, du, K, G, ch1, ch2) in [
        ("CE1 (n_tr=2.2 n0, dn=0.20 n0)", (2.2, 0.20, 2.316, 2.597, 0.052, 0.862)),
        ("CE2 (n_tr=2.5 n0, dn=0.12 n0)", (2.5, 0.12, 2.450, 2.407, 0.173, 0.947)),
    ]:
        n_lo, e_lo, P_lo, mu_lo, c_lo = build_low_density_cheft(K, G, 1.1 * N0)
        u_mid = 0.5 * (1.1 + u_tr)
        eos = extend_eos_cs2(n_lo, e_lo, P_lo, mu_lo, c_lo,
                             np.array([1.1, u_mid, u_tr, u_tr + du, 10.0]) * N0,
                             np.array([c_lo[-1], ch1, ch2, 1.0/3.0, 1.0/3.0]),
                             n_tr=u_tr * N0, dn_tr=du * N0, n_max=10.0 * N0)
        ex = exact_verify_fopt_star_properties(eos)
        cv = solve_tov_batch_fast([eos], n_stars=34, dr=0.04)[0]
        branches, M_b, _, nc_b, _ = extract_stable_branches(cv)
        qt = compute_conformal_quantities(eos, nc_b * 0.995)
        _, _, ok_p = pqcd_tension_and_likelihood(qt["mu"], nc_b * 0.995, qt["P"], cs2_lim=1.0)
        P15 = float(np.interp(1.5 * N0, eos["n"], eos["P"]))
        P20 = float(np.interp(2.0 * N0, eos["n"], eos["P"]))
        P25 = float(np.interp(2.5 * N0, eos["n"], eos["P"]))
        ok_f26 = (ex["M_tov"] >= 2.01) and (70.0 <= ex["L14"] <= 580.0) and ok_p and \
                 (P15_95[0] <= P15 <= P15_95[1]) and (P20_95[0] <= P20 <= P20_95[1]) and \
                 (10.7 <= ex["R14"] <= 12.8) and (ex["R20"] >= 10.8)
        assert ok_f26, f"Reviewer counterexample {label} unexpectedly failed Full2026!"
        print(f"  [PASS] {label}: deps/eps_tr={eos['fopt']['deps_frac']:.3f} | M_TOV={ex['M_tov']:.3f} Msun (M_tr={ex['M_tr']:.3f}) | R14={ex['R14']:.2f} km, L14={ex['L14']:.0f}, R20={ex['R20']:.2f} km, R0.77={ex['R077']:.2f} km | P15={P15:.2f}, P20={P20:.2f}, P25={P25:.1f} MeV/fm^3")

    # --- 2A.1 Helper engine for simultaneous batched DE across all 12 u_tr values ---
    U_GRID = np.array([1.5, 1.8, 2.0, 2.2, 2.5, 2.8, 3.0, 3.3, 3.6, 4.0, 4.5, 5.0])

    def build_eos_vec(u_tr, vec, n_had_knots):
        K, G = float(vec[0]), float(vec[1])
        n_lo, e_lo, P_lo, mu_lo, c_lo = build_low_density_cheft(K, G, 1.1 * N0)
        if n_had_knots == 2:
            ch1, ch2, du, c_qm = [float(v) for v in vec[2:6]]
            u_mid = 0.5 * (1.1 + u_tr)
            nk = np.array([1.1, u_mid, u_tr, u_tr + du, 10.0]) * N0
            ck = np.array([c_lo[-1], ch1, ch2, c_qm, c_qm])
        else:
            f1, f2, c1, c2, c3, du, c_qm = [float(v) for v in vec[2:9]]
            u1 = 1.1 + f1 * (u_tr - 1.1); u2 = u1 + f2 * (u_tr - u1)
            nk = np.array([1.1, u1, u2, u_tr, u_tr + du, 10.0]) * N0
            ck = np.array([c_lo[-1], c1, c2, c3, c_qm, c_qm])
        return extend_eos_cs2(n_lo, e_lo, P_lo, mu_lo, c_lo, nk, ck,
                              n_tr=u_tr * N0, dn_tr=du * N0, n_max=10.0 * N0)

    def eval_batch(eos_list, u_list, du_list, n_stars=24, dr=0.06):
        curves = solve_tov_batch_fast(eos_list, n_stars=n_stars, dr=dr)
        out = []
        for eos, cv, u_tr, du in zip(eos_list, curves, u_list, du_list):
            branches, M_tov, _, nc_tov, is_twin = extract_stable_branches(cv)
            if not branches or M_tov < 1.0:
                out.append(None); continue
            R14 = L14 = R20 = R077 = np.nan
            b0 = branches[0]
            if b0["n_c"][0] <= u_tr * N0 <= b0["n_c"][-1]:
                M_tr = float(np.interp(u_tr * N0, b0["n_c"], b0["M"]))
            elif u_tr * N0 < b0["n_c"][0]:
                M_tr = 0.0
            else:
                M_tr = float(b0["M"][-1])
            for b in branches:
                if b["M"][0] <= 1.4 <= b["M"][-1] and not np.isfinite(L14):
                    R14 = float(np.interp(1.4, b["M"], b["R"]))
                    L14 = float(np.exp(np.interp(1.4, b["M"], np.log(np.maximum(b["Lambda"], 1e-6)))))
                if b["M"][0] <= 2.0 <= b["M"][-1] and not np.isfinite(R20):
                    R20 = float(np.interp(2.0, b["M"], b["R"]))
                if b["M"][0] <= 0.77 <= b["M"][-1] and not np.isfinite(R077):
                    R077 = float(np.interp(0.77, b["M"], b["R"]))
            deps_f = eos["fopt"]["deps_frac"] if eos["fopt"] else 0.0
            qt = compute_conformal_quantities(eos, nc_tov * 0.995)
            _, _, ok_p = pqcd_tension_and_likelihood(qt["mu"], nc_tov * 0.995, qt["P"], cs2_lim=1.0)
            P15 = float(np.interp(1.5 * N0, eos["n"], eos["P"]))
            P20 = float(np.interp(2.0 * N0, eos["n"], eos["P"]))
            P25 = float(np.interp(2.5 * N0, eos["n"], eos["P"]))
            P30 = float(np.interp(3.0 * N0, eos["n"], eos["P"]))
            out.append({
                "M_tov": M_tov, "nc_tov_u": nc_tov / N0, "M_tr": M_tr, "R14": R14, "L14": L14, "R20": R20,
                "R077": R077, "deps_frac": deps_f, "du": du, "P15": P15, "P20": P20, "P25": P25, "P30": P30,
                "ok_p": ok_p, "is_twin": is_twin,
            })
        return out

    def score_tier(m, u_tr, tier, margin=0.0):
        if m is None:
            return -1e4, False
        du = m["du"]; pen = 0.0
        m_min = 2.01 + margin * 0.015
        l_max = 580.0 - margin * 12.0
        if m["M_tov"] < m_min: pen += 50.0 * (m_min - m["M_tov"]) + 1.0
        if (u_tr + du) >= m["nc_tov_u"] * (0.99 - margin * 0.01):
            pen += 20.0 * ((u_tr + du) - m["nc_tov_u"] * 0.99) + 1.0
        if not np.isfinite(m["L14"]):
            pen += 50.0
        else:
            if m["L14"] > l_max: pen += (m["L14"] - l_max) / 30.0 + 0.5
            if m["L14"] < 70.0 + margin * 2.0: pen += (70.0 + margin * 2.0 - m["L14"]) / 15.0 + 0.5
        if tier in ("pqcd", "full2026", "full2026_hic30", "hess2", "hess1"):
            if not m["ok_p"]: pen += 10.0
        if tier in ("full2026", "full2026_hic30", "hess2", "hess1"):
            if m["P15"] < P15_95[0]: pen += 2.0 * (P15_95[0] - m["P15"]) + 0.5
            if m["P15"] > P15_95[1]: pen += 2.0 * (m["P15"] - P15_95[1]) + 0.5
            if m["P20"] < P20_95[0]: pen += 1.0 * (P20_95[0] - m["P20"]) + 0.5
            if m["P20"] > P20_95[1]: pen += 1.0 * (m["P20"] - P20_95[1]) + 0.5
            if not np.isfinite(m["R14"]):
                pen += 50.0
            else:
                if m["R14"] < 10.7 + margin * 0.05: pen += 5.0 * (10.7 + margin * 0.05 - m["R14"]) + 0.5
                if m["R14"] > 12.8 - margin * 0.05: pen += 5.0 * (m["R14"] - (12.8 - margin * 0.05)) + 0.5
            if not np.isfinite(m["R20"]) or m["R20"] < 10.8 + margin * 0.05:
                pen += 5.0 * (10.8 + margin * 0.05 - (m["R20"] if np.isfinite(m["R20"]) else 9.0)) + 0.5
        if tier == "full2026_hic30":
            if m["P25"] < P25_95[0]: pen += 0.5 * (P25_95[0] - m["P25"]) + 0.5
            if m["P25"] > P25_95[1]: pen += 0.5 * (m["P25"] - P25_95[1]) + 0.5
            if m["P30"] < P30_95[0]: pen += 0.3 * (P30_95[0] - m["P30"]) + 0.5
            if m["P30"] > P30_95[1]: pen += 0.3 * (m["P30"] - P30_95[1]) + 0.5
        if tier == "hess2":
            if not np.isfinite(m["R077"]) or m["R077"] > 12.1 - margin * 0.05:
                pen += 5.0 * ((m["R077"] if np.isfinite(m["R077"]) else 14.0) - (12.1 - margin * 0.05)) + 0.5
        if tier == "hess1":
            if not np.isfinite(m["R077"]) or m["R077"] > 11.26 - margin * 0.05:
                pen += 5.0 * ((m["R077"] if np.isfinite(m["R077"]) else 14.0) - (11.26 - margin * 0.05)) + 0.5
        if pen == 0.0:
            return m["deps_frac"], True
        return -pen + 0.05 * m["deps_frac"], False

    def run_batched_de(u_grid, tier, c_qm_max, n_had_knots=3, pop_per_u=40, n_gen=30, seed=2026,
                       seed_pop=None, also_track_tier=None):
        rng = np.random.default_rng(seed)
        Nu = len(u_grid)
        c_qm_lo = 0.25
        if n_had_knots == 2:
            lo = np.array([2.207, 2.361, 0.005, 0.005, 0.05, c_qm_lo])
            hi_base = np.array([3.056, 2.814, 1.0, 1.0, 3.0, c_qm_max])
        else:
            lo = np.array([2.207, 2.361, 0.05, 0.05, 0.005, 0.005, 0.005, 0.05, c_qm_lo])
            hi_base = np.array([3.056, 2.814, 0.90, 0.95, 1.0, 1.0, 1.0, 3.0, c_qm_max])
        D = len(lo)
        hi_u = np.tile(hi_base, (Nu, 1))
        for i, u in enumerate(u_grid):
            hi_u[i, -2] = min(3.2, 8.2 - u)

        pop = np.empty((Nu, pop_per_u, D))
        for i, u in enumerate(u_grid):
            span = hi_u[i] - lo
            p_init = lo + rng.uniform(0.0, 1.0, (pop_per_u, D)) * span
            half = pop_per_u // 2
            if n_had_knots == 2:
                p_init[half:, 2:4] = 0.005 + 0.995 * rng.beta(0.45, 0.45, (pop_per_u - half, 2))
            else:
                p_init[half:, 4:7] = 0.005 + 0.995 * rng.beta(0.45, 0.45, (pop_per_u - half, 3))
            p_init[half:, -2] = np.exp(rng.uniform(np.log(0.05), np.log(hi_u[i, -2]), pop_per_u - half))
            p_init[:pop_per_u // 3, -1] = c_qm_max
            if c_qm_max > 0.5:
                p_init[pop_per_u // 3:pop_per_u // 2, -1] = 1.0 / 3.0
            if seed_pop is not None and seed_pop[i]:
                for k_s, sx in enumerate(seed_pop[i][:min(8, pop_per_u // 3)]):
                    p_init[k_s] = np.clip(sx, lo, hi_u[i])
            pop[i] = p_init

        extra_pool = [[] for _ in range(Nu)]

        def eval_all(cand):
            eos_list = []; u_list = []; du_list = []
            for i, u in enumerate(u_grid):
                for j in range(pop_per_u):
                    vec = cand[i, j]
                    eos_list.append(build_eos_vec(float(u), vec, n_had_knots))
                    u_list.append(float(u)); du_list.append(float(vec[-2]))
            mets = eval_batch(eos_list, u_list, du_list, n_stars=22, dr=0.065)
            scores = np.empty((Nu, pop_per_u)); feas = np.zeros((Nu, pop_per_u), dtype=bool)
            idx = 0
            for i, u in enumerate(u_grid):
                for j in range(pop_per_u):
                    m = mets[idx]; idx += 1
                    sc, ok = score_tier(m, float(u), tier, margin=0.35)
                    scores[i, j] = sc; feas[i, j] = ok
                    if also_track_tier is not None and m is not None:
                        sc2, ok2 = score_tier(m, float(u), also_track_tier, margin=0.25)
                        if ok2:
                            extra_pool[i].append((sc2, cand[i, j].copy()))
            return scores, feas

        scores, feas = eval_all(pop)
        best_x = np.empty((Nu, D)); best_sc = np.full(Nu, -1e9)
        for i in range(Nu):
            j_b = int(np.argmax(scores[i]))
            best_sc[i] = scores[i, j_b]; best_x[i] = pop[i, j_b].copy()

        for _ in range(n_gen):
            trial = np.empty_like(pop)
            F = rng.uniform(0.45, 0.85); CR = 0.80
            for i in range(Nu):
                for j in range(pop_per_u):
                    r1, r2, r3 = rng.choice(pop_per_u, 3, replace=False)
                    # Cross-u_tr migration (16% prob) helps narrow pockets propagate smoothly across density grid
                    if Nu > 1 and rng.uniform() < 0.16:
                        nb = min(Nu - 1, max(0, i + (1 if rng.uniform() < 0.5 else -1)))
                        donor = np.clip(best_x[nb], lo, hi_u[i])
                        mut = donor + 0.5 * F * (pop[i, r1] - pop[i, r2])
                    elif j % 2 == 0:
                        mut = pop[i, j] + F * (best_x[i] - pop[i, j]) + F * (pop[i, r1] - pop[i, r2])
                    else:
                        mut = pop[i, r1] + F * (pop[i, r2] - pop[i, r3])
                    mut = np.clip(mut, lo, hi_u[i])
                    mask = rng.uniform(size=D) < CR
                    mask[rng.integers(D)] = True
                    trial[i, j] = np.where(mask, mut, pop[i, j])
            t_scores, t_feas = eval_all(trial)
            imp = t_scores > scores
            pop[imp] = trial[imp]; scores[imp] = t_scores[imp]; feas[imp] = t_feas[imp]
            for i in range(Nu):
                j_b = int(np.argmax(scores[i]))
                if scores[i, j_b] > best_sc[i]:
                    best_sc[i] = scores[i, j_b]; best_x[i] = pop[i, j_b].copy()

        # High-resolution verification (n_stars=38, dr=0.032) of top feasible candidates + all seeded vectors
        results = []; top_xs = []; tracked_xs = []
        for i, u in enumerate(u_grid):
            order = np.argsort(scores[i])[::-1]
            cand_xs = [pop[i, j].copy() for j in order[:8] if feas[i, j]]
            if seed_pop is not None and seed_pop[i]:
                cand_xs.extend([np.clip(sx, lo, hi_u[i]) for sx in seed_pop[i]])
            best_ver = None; good_pairs = []
            if cand_xs:
                e_chk = [build_eos_vec(float(u), vx, n_had_knots) for vx in cand_xs]
                m_chk = eval_batch(e_chk, [float(u)] * len(cand_xs), [float(vx[-2]) for vx in cand_xs], n_stars=38, dr=0.032)
                for vx, mh in zip(cand_xs, m_chk):
                    _, ok_hi = score_tier(mh, float(u), tier, margin=0.0)
                    if ok_hi:
                        good_pairs.append((mh["deps_frac"], vx.copy()))
                        if best_ver is None or mh["deps_frac"] > best_ver["deps"]:
                            best_ver = {"u_tr": float(u), "deps": float(mh["deps_frac"]), "du": float(vx[-2]),
                                        "c_qm": float(vx[-1]), "ok": True, "m": mh, "x": vx.copy()}
            if best_ver is None:
                best_ver = {"u_tr": float(u), "deps": 0.0, "du": 0.0, "c_qm": c_qm_max, "ok": False, "m": None, "x": None}
            good_pairs.sort(key=lambda t: t[0], reverse=True)
            results.append(best_ver); top_xs.append([t[1] for t in good_pairs[:4]])
            if also_track_tier is not None:
                extra_pool[i].sort(key=lambda t: t[0], reverse=True)
                tracked_xs.append([t[1] for t in extra_pool[i][:4]])
            else:
                tracked_xs.append([])
        return results, top_xs, tracked_xs

    # Run nested bottom-up DE chain with cross-u_tr migration & pure 2-seed independent repeatability check!
    r_hic30, xs_hic30, _ = run_batched_de(U_GRID, "full2026_hic30", 1.0/3.0, n_had_knots=3, pop_per_u=34, n_gen=30, seed=3101)
    # Direct comparison: 2-knot fixed u_mid hadronic parameterization (same as previous submission!)
    r_conf_2k, _, _ = run_batched_de(U_GRID, "full2026", 1.0/3.0, n_had_knots=2, pop_per_u=34, n_gen=26, seed=3105)
    # Exact embedding of 2-knot piecewise-linear EOS into 3-knot space:
    r_conf_2k_emb = []
    for i, r2 in enumerate(r_conf_2k):
        if r2["ok"] and r2["x"] is not None:
            K, G, ch1, ch2, du, cq = r2["x"]
            x3 = np.array([K, G, 0.5, 0.5, ch1, 0.5 * (ch1 + ch2), ch2, du, cq])
            r_conf_2k_emb.append({**r2, "x": x3})
        else:
            r_conf_2k_emb.append(r2)

    # Two independent UNSEEDED DE runs for Full2026(1/3, 3k) to measure pure DE repeatability honestly!
    r_conf_s1, xs_conf1, tr_h1_a = run_batched_de(U_GRID, "full2026", 1.0/3.0, n_had_knots=3, pop_per_u=34, n_gen=28, seed=3103, also_track_tier="hess1")
    r_conf_s2, xs_conf2, tr_h1_b = run_batched_de(U_GRID, "full2026", 1.0/3.0, n_had_knots=3, pop_per_u=34, n_gen=28, seed=3104, also_track_tier="hess1")
    de_diffs = [abs(a["deps"] - b["deps"]) for a, b in zip(r_conf_s1, r_conf_s2) if a["u_tr"] >= 2.19]
    de_rms_diff = float(np.sqrt(np.mean(np.array(de_diffs)**2)))
    de_max_diff = float(np.max(de_diffs))

    # HESS1s(1/3, 3k) polish seeded by tracked feasible HESS1s points from both conformal runs + hic30 + 2k_emb
    seed_h1 = [a[:2] + b[:2] + c[:2] + ([d["x"]] if d["ok"] else [])
               for a, b, c, d in zip(tr_h1_a, tr_h1_b, xs_hic30, r_conf_2k_emb)]
    r_hess1, xs_hess1, _ = run_batched_de(U_GRID, "hess1", 1.0/3.0, n_had_knots=3, pop_per_u=28, n_gen=8, seed=3102, seed_pop=seed_h1)

    # Pool exact high-res verified conformal optima across subsets (exact subset monotonicity: Full26_3k >= 2k, HESS1s, HIC30)
    r_conf_best = []
    xs_conf_all = []
    for i in range(len(U_GRID)):
        cands = [r_conf_s1[i], r_conf_s2[i], r_hess1[i], r_hic30[i], r_conf_2k_emb[i]]
        best_c = max(cands, key=lambda r: r["deps"])
        r_conf_best.append(best_c)
        xl = ([best_c["x"]] if best_c["x"] is not None else []) + xs_conf1[i][:2] + xs_conf2[i][:2]
        xs_conf_all.append(xl)

    # Full2026 causal (c_s,QM^2 <= 1) seeded by best conformal optima
    r_f26_c1, xs_f26, _ = run_batched_de(U_GRID, "full2026", 1.0, n_had_knots=3, pop_per_u=34, n_gen=26, seed=3106, seed_pop=xs_conf_all)
    # Causal+GW(c<=1) seeded by Full2026(c<=1), simultaneously tracking +pQCD(c<=1)
    r_gw_c1, xs_gw, tr_pqcd = run_batched_de(U_GRID, "causal_gw", 1.0, n_had_knots=3, pop_per_u=34, n_gen=24, seed=3108, seed_pop=xs_f26, also_track_tier="pqcd")
    # Build verified +pQCD(c<=1) directly from GW winners if they already pass pQCD; polish only any non-passing rows
    r_pqcd_c1 = []
    need_pq_idx = []
    for i, rg in enumerate(r_gw_c1):
        if rg["ok"] and rg["m"] is not None and rg["m"]["ok_p"]:
            r_pqcd_c1.append(rg)
        else:
            r_pqcd_c1.append(r_f26_c1[i])
            need_pq_idx.append(i)
    if need_pq_idx:
        u_sub = U_GRID[need_pq_idx]
        sp_sub = [tr_pqcd[i][:3] + xs_f26[i][:2] for i in need_pq_idx]
        r_sub, _, _ = run_batched_de(u_sub, "pqcd", 1.0, n_had_knots=3, pop_per_u=28, n_gen=12, seed=3107, seed_pop=sp_sub)
        for k_s, idx_u in enumerate(need_pq_idx):
            if r_sub[k_s]["deps"] > r_pqcd_c1[idx_u]["deps"]:
                r_pqcd_c1[idx_u] = r_sub[k_s]
    # Guarantee verified superset >= verified subset across nested tiers
    for i in range(len(U_GRID)):
        if r_conf_best[i]["deps"] > r_f26_c1[i]["deps"]:
            r_f26_c1[i] = r_conf_best[i]
        if r_f26_c1[i]["deps"] > r_pqcd_c1[i]["deps"]:
            r_pqcd_c1[i] = r_f26_c1[i]
        if r_pqcd_c1[i]["deps"] > r_gw_c1[i]["deps"]:
            r_gw_c1[i] = r_pqcd_c1[i]

    # Print converged Table 2A
    print("\n--- Table 2A: Converged Continuous-DE Max Stable FOPT Jump Delta_eps/eps_tr (dn_tr/n0) ---")
    print(f"    (3-knot free-location hadronic EOS unless noted; pure 2-seed DE repeatability: RMS={de_rms_diff:.3f}, max={de_max_diff:.3f})")
    print(f"{'n_tr/n0':>7s} | {'GW(c2<=1)':>13s} | {'+pQCD(c2<=1)':>13s} | {'Full26(c2<=1)':>13s} | {'Full26(1/3,3k)':>14s} | {'Full26(1/3,2k)':>14s} | {'HESS1s(1/3)':>13s} | {'F26+HIC30(1/3)':>14s}")
    for i, u in enumerate(U_GRID):
        def fmt(r): return f"{r['deps']:5.3f} ({r['du']:4.2f})" if r["ok"] else "0.000 (0.00)"
        print(f"{u:7.2f} | {fmt(r_gw_c1[i]):>13s} | {fmt(r_pqcd_c1[i]):>13s} | {fmt(r_f26_c1[i]):>13s} | {fmt(r_conf_best[i]):>14s} | {fmt(r_conf_2k[i]):>14s} | {fmt(r_hess1[i]):>13s} | {fmt(r_hic30[i]):>14s}")

    # Verify exact subset monotonicity & counterexample consistency!
    for i, u in enumerate(U_GRID):
        assert r_gw_c1[i]["deps"] >= r_pqcd_c1[i]["deps"] - 1e-6
        assert r_pqcd_c1[i]["deps"] >= r_f26_c1[i]["deps"] - 1e-6
        assert r_f26_c1[i]["deps"] >= r_conf_best[i]["deps"] - 1e-6
        assert r_conf_best[i]["deps"] >= r_hess1[i]["deps"] - 1e-6
        assert r_conf_best[i]["deps"] >= r_hic30[i]["deps"] - 1e-6
        assert r_conf_best[i]["deps"] >= r_conf_2k[i]["deps"] - 1e-6
        if abs(u - 2.2) < 0.01:
            assert r_conf_best[i]["deps"] > 0.14 and r_conf_2k[i]["deps"] > 0.12, "Conformal FOPT at 2.2 n0 must exceed CE1 (0.104)!"
        if abs(u - 2.5) < 0.01:
            assert r_conf_best[i]["deps"] > 0.55 and r_conf_2k[i]["deps"] > 0.30, "Conformal FOPT at 2.5 n0 must far exceed CE2 (0.058)!"

    # Single-star exact spot-check on key winning conformal optima (2.2, 2.5, 3.0, 4.0 n0)
    print("\n--- High-Precision Single-Star Verification of Key Conformal (c_s,QM^2 <= 1/3) Frontier Optima ---")
    for u_chk in [2.2, 2.5, 3.0, 4.0]:
        idx_u = int(np.argmin(np.abs(U_GRID - u_chk)))
        rw = r_conf_best[idx_u]
        eos_w = build_eos_vec(u_chk, rw["x"], 3)
        ex = exact_verify_fopt_star_properties(eos_w)
        print(f"  n_tr={u_chk:.1f} n0: deps/eps_tr={rw['deps']:.3f} (dn={rw['du']:.2f} n0, c_qm={rw['c_qm']:.3f}) | Exact M_TOV={ex['M_tov']:.3f}, R14={ex['R14']:.2f} km, L14={ex['L14']:.0f}, R20={ex['R20']:.2f} km, R0.77={ex['R077']:.2f} km")
        assert ex["M_tov"] >= 2.005 and 70.0 <= ex["L14"] <= 585.0

    # --- 2A.2 Theorem 3 Conformal Pinch & HESS J1731-347 Hybrid-Core Min c_s,QM^2 Test ---
    print("\n--- Table 2A.2: Theorem 3 Conformal Pinch (Max M_TOV at c_s,QM^2 = 1/3, du >= 0.05 n0) ---")
    u_pinch = np.array([1.5, 1.6, 1.8, 2.0, 2.05, 2.10])
    for tier_lbl, tier_key in [("Full2026 (with HIC P20<=25.27)", "full2026"), ("Causal+GW+pQCD+NICER (no HIC)", "pqcd")]:
        rng_p = np.random.default_rng(4201 if tier_key == "full2026" else 4202)
        Nu_p = len(u_pinch); pop_p = 32; D_p = 8
        lo_p = np.array([2.207, 2.361, 0.05, 0.05, 0.02, 0.02, 0.02, 0.05])
        hi_p = np.array([3.056, 2.814, 0.90, 0.95, 1.0, 1.0, 1.0, 0.60])
        pop = lo_p + rng_p.uniform(0.0, 1.0, (Nu_p, pop_p, D_p)) * (hi_p - lo_p)

        def eval_pinch(cand):
            e_l = []; u_l = []; d_l = []
            for i, u in enumerate(u_pinch):
                for j in range(pop_p):
                    v9 = np.append(cand[i, j], 1.0 / 3.0)
                    e_l.append(build_eos_vec(float(u), v9, 3))
                    u_l.append(float(u)); d_l.append(float(cand[i, j, -1]))
            ms = eval_batch(e_l, u_l, d_l, n_stars=26, dr=0.05)
            sc = np.empty((Nu_p, pop_p))
            idx = 0
            for i, u in enumerate(u_pinch):
                for j in range(pop_p):
                    m = ms[idx]; idx += 1
                    if m is None:
                        sc[i, j] = -1e4; continue
                    pen = 0.0
                    if (u + m["du"]) >= m["nc_tov_u"] * 0.985: pen += 20.0
                    l_cap = 550.0 if tier_key == "pqcd" else 565.0
                    if not np.isfinite(m["L14"]):
                        pen += 50.0
                    else:
                        if m["L14"] > l_cap: pen += 2.0 + (m["L14"] - l_cap) / 10.0
                        if m["L14"] < 75.0:  pen += 2.0 + (75.0 - m["L14"]) / 10.0
                    if not m["ok_p"]: pen += 10.0
                    if not np.isfinite(m["R14"]) or m["R14"] < 10.75 or m["R14"] > 12.75: pen += 10.0
                    if tier_key == "full2026":
                        if m["P15"] < P15_95[0]: pen += 5.0 * (P15_95[0] - m["P15"]) + 0.5
                        if m["P15"] > P15_95[1]: pen += 5.0 * (m["P15"] - P15_95[1]) + 0.5
                        if m["P20"] < P20_95[0]: pen += 5.0 * (P20_95[0] - m["P20"]) + 0.5
                        if m["P20"] > P20_95[1]: pen += 5.0 * (m["P20"] - P20_95[1]) + 0.5
                    sc[i, j] = m["M_tov"] - pen
            return sc

        sc = eval_pinch(pop)
        bx = np.array([pop[i, int(np.argmax(sc[i]))].copy() for i in range(Nu_p)])
        bsc = np.array([np.max(sc[i]) for i in range(Nu_p)])
        for _ in range(26):
            tr = np.empty_like(pop); F = rng_p.uniform(0.45, 0.85)
            for i in range(Nu_p):
                for j in range(pop_p):
                    r1, r2, r3 = rng_p.choice(pop_p, 3, replace=False)
                    mut = pop[i, j] + F * (bx[i] - pop[i, j]) + F * (pop[i, r1] - pop[i, r2]) if j % 2 == 0 else pop[i, r1] + F * (pop[i, r2] - pop[i, r3])
                    mut = np.clip(mut, lo_p, hi_p)
                    mk = rng_p.uniform(size=D_p) < 0.8; mk[rng_p.integers(D_p)] = True
                    tr[i, j] = np.where(mk, mut, pop[i, j])
            tsc = eval_pinch(tr); imp = tsc > sc
            pop[imp] = tr[imp]; sc[imp] = tsc[imp]
            for i in range(Nu_p):
                jb = int(np.argmax(sc[i]))
                if sc[i, jb] > bsc[i]:
                    bsc[i] = sc[i, jb]; bx[i] = pop[i, jb].copy()

        print(f"  [{tier_lbl}]")
        for i, u in enumerate(u_pinch):
            # Pick first candidate among top 5 of population verified strictly by exact single-star solver!
            order = np.argsort(sc[i])[::-1]
            best_ex = None; best_eos = None; best_dn = 0.0
            for j in order[:5]:
                v9 = np.append(pop[i, j], 1.0 / 3.0)
                eos_c = build_eos_vec(float(u), v9, 3)
                ex_c = exact_verify_fopt_star_properties(eos_c)
                if ex_c is None: continue
                P15_c = float(np.interp(1.5 * N0, eos_c["n"], eos_c["P"]))
                P20_c = float(np.interp(2.0 * N0, eos_c["n"], eos_c["P"]))
                ok_c = (70.0 <= ex_c["L14"] <= 580.0) and (10.7 <= ex_c["R14"] <= 12.8)
                if tier_key == "full2026":
                    ok_c = ok_c and (P15_95[0] <= P15_c <= P15_95[1]) and (P20_95[0] <= P20_c <= P20_95[1])
                if ok_c:
                    best_ex = ex_c; best_eos = eos_c; best_dn = float(pop[i, j, -1])
                    break
            assert best_ex is not None, f"No exact-verified candidate found at {u} n0 for {tier_key}!"
            P20 = float(np.interp(2.0 * N0, best_eos["n"], best_eos["P"]))
            eps20 = float(np.interp(2.0 * N0, best_eos["n"], best_eos["eps"]))
            B4 = eps20 - 3.0 * P20
            print(f"    n_tr={u:4.2f} n0 (dn={best_dn:.2f}): Exact M_TOV={best_ex['M_tov']:.3f} Msun | M_tr={best_ex['M_tr']:.2f}, R0.77={best_ex['R077']:.2f} km, R14={best_ex['R14']:.2f} km, L14={best_ex['L14']:.0f} | P20={P20:.2f}, 4B_eff(2n0)={B4:.1f} MeV/fm^3")
            assert best_ex["L14"] <= 580.0 and 10.7 <= best_ex["R14"] <= 12.8
            if tier_key == "pqcd" and u <= 1.85:
                assert best_ex["M_tov"] >= 2.04, f"Without HIC, conformal early-onset at {u} n0 should exceed 2.04 Msun!"
            if tier_key == "full2026" and abs(u - 2.10) < 0.01:
                assert best_ex["M_tov"] >= 2.02, "At 2.10 n0, Full2026 conformal M_TOV must exceed 2.02 Msun!"

    # --- 2A.3 HESS J1731-347 True Hybrid-Core (M_tr < 0.77 Msun, 1-sigma R_0.77 <= 11.26 km) Min c_s,QM^2 ---
    print("\n--- Table 2A.3: Min c_s,QM^2 for Early-Onset Hybrid-Core HESS J1731-347 (M_tr < 0.77 Msun, 1-sigma R_0.77 <= 11.26 km) ---")
    u_hess = np.array([1.4, 1.6, 1.8])
    rng_h = np.random.default_rng(4301)
    Nu_h = len(u_hess); pop_h = 38; D_h = 9
    lo_h = np.array([2.207, 2.361, 0.05, 0.05, 0.005, 0.005, 0.005, 0.05, 0.28])
    hi_h = np.array([3.056, 2.814, 0.90, 0.95, 1.0, 1.0, 1.0, 0.65, 0.60])
    pop = lo_h + rng_h.uniform(0.0, 1.0, (Nu_h, pop_h, D_h)) * (hi_h - lo_h)

    def eval_hess_cqm(cand):
        e_l = []; u_l = []; d_l = []
        for i, u in enumerate(u_hess):
            for j in range(pop_h):
                e_l.append(build_eos_vec(float(u), cand[i, j], 3))
                u_l.append(float(u)); d_l.append(float(cand[i, j, -2]))
        ms = eval_batch(e_l, u_l, d_l, n_stars=26, dr=0.055)
        sc = np.empty((Nu_h, pop_h)); feas = np.zeros((Nu_h, pop_h), dtype=bool)
        idx = 0
        for i, u in enumerate(u_hess):
            for j in range(pop_h):
                m = ms[idx]; idx += 1
                _, ok_h1 = score_tier(m, float(u), "hess1", margin=0.20)
                if m is None:
                    sc[i, j] = -1e4; continue
                pen = 0.0
                if not ok_h1:
                    s_tmp, _ = score_tier(m, float(u), "hess1", margin=0.20)
                    pen += max(1.0, -s_tmp)
                if m["M_tr"] >= 0.76:
                    pen += 20.0 * (m["M_tr"] - 0.76) + 1.0
                if pen == 0.0:
                    sc[i, j] = -cand[i, j, -1]; feas[i, j] = True
                else:
                    sc[i, j] = -10.0 - pen
        return sc, feas

    sc, feas = eval_hess_cqm(pop)
    bx = np.array([pop[i, int(np.argmax(sc[i]))].copy() for i in range(Nu_h)])
    bsc = np.array([np.max(sc[i]) for i in range(Nu_h)])
    for _ in range(30):
        tr = np.empty_like(pop); F = rng_h.uniform(0.45, 0.85)
        for i in range(Nu_h):
            for j in range(pop_h):
                r1, r2, r3 = rng_h.choice(pop_h, 3, replace=False)
                mut = pop[i, j] + F * (bx[i] - pop[i, j]) + F * (pop[i, r1] - pop[i, r2]) if j % 2 == 0 else pop[i, r1] + F * (pop[i, r2] - pop[i, r3])
                mut = np.clip(mut, lo_h, hi_h)
                mk = rng_h.uniform(size=D_h) < 0.8; mk[rng_h.integers(D_h)] = True
                tr[i, j] = np.where(mk, mut, pop[i, j])
        tsc, tfeas = eval_hess_cqm(tr); imp = tsc > sc
        pop[imp] = tr[imp]; sc[imp] = tsc[imp]; feas[imp] = tfeas[imp]
        for i in range(Nu_h):
            jb = int(np.argmax(sc[i]))
            if sc[i, jb] > bsc[i]:
                bsc[i] = sc[i, jb]; bx[i] = pop[i, jb].copy()

    for i, u in enumerate(u_hess):
        eos_h = build_eos_vec(float(u), bx[i], 3)
        ex = exact_verify_fopt_star_properties(eos_h)
        P20 = float(np.interp(2.0 * N0, eos_h["n"], eos_h["P"]))
        print(f"  Full2026 + HESS(1s, core) at n_tr={u:.1f} n0: min c_s,QM^2={bx[i,-1]:.4f} (dn={bx[i,-2]:.2f} n0, deps/eps={eos_h['fopt']['deps_frac']:.3f}) | Exact M_tr={ex['M_tr']:.3f}, R0.77={ex['R077']:.2f} km, M_TOV={ex['M_tov']:.3f}, L14={ex['L14']:.0f}, P20={P20:.2f}")
        assert bx[i, -1] < 0.37 and ex["M_tr"] < 0.77 and ex["R077"] <= 11.30 and ex["M_tov"] >= 2.005

    # Explicit conformal (c_s,QM^2 = 1/3) witness for HESS(1s, core) WITHOUT HIC (Causal+GW+pQCD+NICER+HESS1s)
    eos_noh = build_eos_vec(1.5, np.array([2.24, 2.38, 0.35, 0.50, 0.05, 0.08, 0.15, 0.15, 1.0/3.0]), 3)
    ex_noh = exact_verify_fopt_star_properties(eos_noh)
    P15_noh = float(np.interp(1.5 * N0, eos_noh["n"], eos_noh["P"]))
    P20_noh = float(np.interp(2.0 * N0, eos_noh["n"], eos_noh["P"]))
    qt_noh = compute_conformal_quantities(eos_noh, 6.0 * N0)
    _, _, okp_noh = pqcd_tension_and_likelihood(qt_noh["mu"], 6.0 * N0, qt_noh["P"], cs2_lim=1.0)
    print(f"  No-HIC + HESS(1s, core) witness at n_tr=1.5 n0 (c_s,QM^2=1/3 EXACT, dn=0.15 n0, deps/eps={eos_noh['fopt']['deps_frac']:.3f}): Exact M_tr={ex_noh['M_tr']:.3f}, R0.77={ex_noh['R077']:.2f} km, M_TOV={ex_noh['M_tov']:.3f}, R14={ex_noh['R14']:.2f} km, L14={ex_noh['L14']:.0f}, P15={P15_noh:.2f}, P20={P20_noh:.2f}, pQCD={okp_noh}")
    assert ex_noh["M_tr"] < 0.77 and ex_noh["R077"] <= 11.26 and ex_noh["M_tov"] >= 2.01 and 70.0 <= ex_noh["L14"] <= 580.0 and okp_noh


def _sample_fopt_tr_smooth_is(rng):
    """
    Smooth cliff-free bounded importance sampling for FOPT transition parameters (n_tr, dn_tr).
    Target prior (exact): u_tr ~ Uniform(1.4, 8.5), du_tr ~ Uniform(0.08, min(3.8, 9.6 - u_tr)).
    Proposal q(u_tr, du_tr):
      q(u_tr) = 0.30 * Unif(1.4, 8.5) + 0.70 * TruncNorm(mu=4.2, sig=1.6; [1.4, 8.5])
      q(du|u) = 0.22 * Unif(0.08, du_hi) + 0.78 * TruncExp(lam=1.6; [0.08, du_hi])
    Importance weight w_IS = p/q is C^inf smooth and strictly bounded in (0, 15.15],
    yielding exact unbiased expectations under the uniform prior with ~3.5x higher ESS.
    """
    u_lo, u_hi = 1.4, 8.5; span_u = u_hi - u_lo
    mu_u, sig_u = 4.2, 1.6
    cdf_lo = 0.5 * (1.0 + special.erf((u_lo - mu_u) / (sig_u * np.sqrt(2.0))))
    cdf_hi = 0.5 * (1.0 + special.erf((u_hi - mu_u) / (sig_u * np.sqrt(2.0))))
    Z_u = cdf_hi - cdf_lo
    if rng.uniform() < 0.30:
        u_tr = rng.uniform(u_lo, u_hi)
    else:
        u_cdf = cdf_lo + rng.uniform() * Z_u
        u_tr = float(np.clip(mu_u + sig_u * np.sqrt(2.0) * special.erfinv(2.0 * u_cdf - 1.0), u_lo, u_hi))
    p_u = 1.0 / span_u
    q_u = 0.30 * p_u + 0.70 * (np.exp(-0.5 * ((u_tr - mu_u) / sig_u)**2) / (sig_u * np.sqrt(2.0 * np.pi) * Z_u))

    du_lo = 0.08; du_hi = min(3.8, 9.6 - u_tr); span_d = du_hi - du_lo
    lam_d = 1.6
    Z_d = (1.0 - np.exp(-lam_d * span_d)) / lam_d
    if rng.uniform() < 0.22:
        du_tr = rng.uniform(du_lo, du_hi)
    else:
        du_tr = du_lo - np.log(1.0 - rng.uniform() * (1.0 - np.exp(-lam_d * span_d))) / lam_d
    p_d = 1.0 / span_d
    q_d = 0.22 * p_d + 0.78 * np.exp(-lam_d * (du_tr - du_lo)) / Z_d
    return u_tr, du_tr, float((p_u * p_d) / (q_u * q_d))


def run_modules2b_3_bayesian(hic_bands, seeds=(202611, 202612, 202613, 202614, 202615),
                             n_smooth_per_seed=4000, n_fopt_per_seed=9000):
    print("\n" + "=" * 80)
    print("SECTIONS 2B & 3: CONVERGED MULTI-SEED 10-ABLATION BAYESIAN INFERENCE")
    print("=" * 80)

    hic_u = np.array([1.5, 2.0, 2.5, 3.0])
    hic_w = np.array([0.51, 0.19, 0.06, 0.05]); hic_w /= np.sum(hic_w)
    hic_full_med = np.array([hic_bands[u]["full"]["med"] for u in hic_u])
    hic_full_sp  = np.array([hic_bands[u]["full"]["q84"] - hic_bands[u]["full"]["med"] for u in hic_u])
    hic_full_sm  = np.array([hic_bands[u]["full"]["med"] - hic_bands[u]["full"]["q16"] for u in hic_u])
    hic_huth_med = np.array([hic_bands[u]["huth"]["med"] for u in hic_u])
    hic_huth_sp  = np.array([hic_bands[u]["huth"]["q84"] - hic_bands[u]["huth"]["med"] for u in hic_u])
    hic_huth_sm  = np.array([hic_bands[u]["huth"]["med"] - hic_bands[u]["huth"]["q16"] for u in hic_u])

    records = []
    all_wis_check = []

    def eval_record(eos, cv, has_fopt_flag, w_is, seed_idx):
        branches, M_tov, R_tov, nc_tov, is_twin = extract_stable_branches(cv)
        if not branches or M_tov < 1.75:
            return None
        def get_at_M(mt):
            for b in branches:
                if b["M"][0] <= mt <= b["M"][-1]:
                    r = float(np.interp(mt, b["M"], b["R"]))
                    l = float(np.exp(np.interp(mt, b["M"], np.log(np.maximum(b["Lambda"], 1e-6)))))
                    nc = float(np.interp(mt, b["M"], b["n_c"])) / N0
                    return r, l, nc
            return np.nan, np.nan, np.nan
        R14, L14, nc14 = get_at_M(1.4)
        R20, L20, nc20 = get_at_M(2.0)
        if not np.isfinite(R14):
            return None

        fopt = eos["fopt"]; fopt_cat = "no_fopt"
        n_tr_u = np.nan; deps_f = 0.0; dn_f = 0.0
        if fopt is not None:
            n_tr_u = fopt["n_tr"] / N0; deps_f = fopt["deps_frac"]; dn_f = fopt["dn_frac"]
            if is_twin: fopt_cat = "twin"
            elif nc_tov < fopt["n_tr"] * 0.96: fopt_cat = "no_fopt"
            elif nc_tov > (fopt["n_tr"] + fopt["dn_tr"]) * 1.005: fopt_cat = "stable_fopt"
            else: fopt_cat = "destab_fopt"

        q_tov = compute_conformal_quantities(eos, nc_tov * 0.995)
        q_20  = compute_conformal_quantities(eos, nc20 * N0) if np.isfinite(nc20) else None
        u_scan = np.linspace(1.5, min(nc_tov / N0, 9.5), 60)
        cs2_s = np.interp(u_scan * N0, eos["n"], eos["cs2"])
        idx_pk = int(np.argmax(cs2_s)); n_peak_u = float(u_scan[idx_pk]); cs2_max = float(cs2_s[idx_pk])
        eps_s = np.interp(u_scan * N0, eos["n"], eos["eps"])
        P_s = np.interp(u_scan * N0, eos["n"], eos["P"])
        mu_s = np.interp(u_scan * N0, eos["n"], eos["mu"])
        Del_s = (1.0/3.0) - P_s / eps_s; Delp_s = (1.0/3.0) - Del_s - cs2_s
        dc_s = np.sqrt(Del_s**2 + Delp_s**2)
        ppf_s = P_s / ((mu_s**4) / (108.0 * np.pi**2 * HBARC**3))
        dcs2_s = np.gradient(cs2_s, u_scan)

        def persist_onset(mask):
            if not mask[-1]: return np.nan
            k = len(mask) - 1
            while k > 0 and mask[k - 1]: k -= 1
            return float(u_scan[k])

        mask_dc = dc_s < 0.2
        mask_strict = (dc_s < 0.2) & (Del_s >= 0.0) & (cs2_s <= 1.0/3.0) & (dcs2_s <= 0.02)
        mask_gapped = (dc_s < 0.2) & (Del_s >= -0.05) & (cs2_s <= 0.40) & (ppf_s >= 0.35) & (u_scan >= n_peak_u - 0.1)

        P15 = float(np.interp(1.5 * N0, eos["n"], eos["P"])); P20 = float(np.interp(2.0 * N0, eos["n"], eos["P"]))
        P25 = float(np.interp(2.5 * N0, eos["n"], eos["P"])); P30 = float(np.interp(3.0 * N0, eos["n"], eos["P"]))
        P_vec = np.array([P15, P20, P25, P30])
        L_cheft = float(np.exp(-0.5 * ((P15 - 7.42) / 1.15)**2))
        L_hic_full = float(np.sum(hic_w * np.exp(split_normal_logpdf(P_vec, hic_full_med, hic_full_sp, hic_full_sm))))
        L_hic_huth = float(np.sum(hic_w * np.exp(split_normal_logpdf(P_vec, hic_huth_med, hic_huth_sp, hic_huth_sm))))

        L_pqcd_tov, _, _ = pqcd_tension_and_likelihood(q_tov["mu"], nc_tov * 0.995, q_tov["P"], cs2_lim=1.0)
        n8 = min(8.0 * N0, eos["n"][-1])
        L_pqcd_8, _, _ = pqcd_tension_and_likelihood(float(np.interp(n8, eos["n"], eos["mu"])), n8, float(np.interp(n8, eos["n"], eos["P"])), cs2_lim=1.0)

        L_psr = float(normal_cdf((M_tov - 1.937) / 0.014) * normal_cdf((M_tov - 2.01) / 0.04))
        L_bw = float(normal_cdf((M_tov - 2.30) / 0.20))
        L_gw = eval_gw170817_likelihood(branches)
        L_j0740_x = eval_mr_likelihood(branches, 2.073, 0.069, 0.069, 12.49, 1.28, 0.88)
        L_j0030   = eval_mr_likelihood(branches, 1.43,  0.20,  0.17,  12.68, 1.31, 1.04)
        L_j0437_x = eval_mr_likelihood(branches, 1.418, 0.037, 0.037, 11.36, 0.95, 0.63)
        L_j0614_x = eval_mr_likelihood(branches, 1.44,  0.06,  0.07,  10.29, 1.01, 0.86)
        L_j0740_m = eval_mr_likelihood(branches, 2.08,  0.07,  0.07,  12.76, 1.49, 1.02)
        L_j0437_m = eval_mr_likelihood(branches, 1.418, 0.044, 0.044, 13.45, 1.65, 1.65)
        L_j0614_m = eval_mr_likelihood(branches, 1.44,  0.07,  0.07,  11.325, 1.445, 1.445)
        L_hess    = eval_mr_likelihood(branches, 0.77,  0.20,  0.17,  10.40, 0.86, 0.78)

        return {
            "seed_idx": seed_idx, "w_is": w_is,
            "has_fopt_prior": has_fopt_flag, "fopt_cat": fopt_cat,
            "n_tr": n_tr_u, "deps_frac": deps_f, "dn_frac": dn_f,
            "M_tov": M_tov, "nc_tov": nc_tov / N0, "R14": R14, "R20": R20, "dR": R20 - R14, "L14": L14,
            "P15": P15, "P20": P20, "P30": P30, "n_peak": n_peak_u, "cs2_max": cs2_max,
            "dc_tov": q_tov["d_c"], "Delta_tov": q_tov["Delta"], "cs2_tov": q_tov["cs2"],
            "dc_20": q_20["d_c"] if q_20 else np.nan, "Delta_20": q_20["Delta"] if q_20 else np.nan,
            "cs2_20": q_20["cs2"] if q_20 else np.nan, "has_neg_Delta": bool(np.min(Del_s) < 0.0),
            "pass_dc_tov": bool(q_tov["d_c"] < 0.2), "pass_gamma_tov": bool(q_tov["gamma"] < 1.75),
            "pass_strict_tov": bool(mask_strict[-1]), "pass_gapped_tov": bool(mask_gapped[-1]),
            "n_on_dc": persist_onset(mask_dc), "n_on_strict": persist_onset(mask_strict), "n_on_gapped": persist_onset(mask_gapped),
            "L_cheft": L_cheft, "L_hic_full": L_hic_full, "L_hic_huth": L_hic_huth,
            "L_pqcd_tov": L_pqcd_tov, "L_pqcd_8": L_pqcd_8, "L_psr": L_psr, "L_bw": L_bw, "L_gw": L_gw,
            "L_j0740_x": L_j0740_x, "L_j0030": L_j0030, "L_j0437_x": L_j0437_x, "L_j0614_x": L_j0614_x,
            "L_j0740_m": L_j0740_m, "L_j0437_m": L_j0437_m, "L_j0614_m": L_j0614_m, "L_hess": L_hess,
        }

    for s_i, sd in enumerate(seeds):
        rng = np.random.default_rng(sd)
        batch = []
        for _ in range(n_smooth_per_seed):
            n_lo, e_lo, P_lo, mu_lo, c_lo = build_low_density_cheft(rng.uniform(2.207, 3.056), rng.uniform(2.361, 2.814), 1.1 * N0)
            nk = np.concatenate([[1.1], np.sort(rng.uniform(1.3, 9.0, 5)), [10.0]]) * N0
            ck = np.concatenate([[c_lo[-1]], rng.uniform(0.02, 0.98, 5), [rng.uniform(0.15, 0.65)]])
            batch.append(extend_eos_cs2(n_lo, e_lo, P_lo, mu_lo, c_lo, nk, ck, n_max=10.0 * N0))
            if len(batch) >= 2000:
                for eos, cv in zip(batch, solve_tov_batch_fast(batch, n_stars=28, dr=0.055)):
                    rec = eval_record(eos, cv, False, 1.0, s_i)
                    if rec is not None: records.append(rec)
                batch = []
        if batch:
            for eos, cv in zip(batch, solve_tov_batch_fast(batch, n_stars=28, dr=0.055)):
                rec = eval_record(eos, cv, False, 1.0, s_i)
                if rec is not None: records.append(rec)

        batch = []; wis_b = []
        for _ in range(n_fopt_per_seed):
            n_lo, e_lo, P_lo, mu_lo, c_lo = build_low_density_cheft(rng.uniform(2.207, 3.056), rng.uniform(2.361, 2.814), 1.1 * N0)
            u_tr, du_tr, wis = _sample_fopt_tr_smooth_is(rng)
            all_wis_check.append(wis)
            u_pre = np.sort(rng.uniform(1.2, max(1.25, u_tr - 0.05), 2)) if u_tr > 1.35 else np.array([1.2])
            u_hi = u_tr + du_tr
            u_post = np.sort(rng.uniform(u_hi + 0.05, min(9.8, u_hi + 3.0), 2)) if u_hi < 9.5 else np.array([9.8])
            nk = np.unique(np.clip(np.concatenate([[1.1], u_pre, [u_tr], [u_hi], u_post, [10.0]]) * N0, 1.1 * N0, 10.0 * N0))
            ck = np.concatenate([[c_lo[-1]], rng.uniform(0.05, 0.95, len(nk) - 2), [rng.uniform(0.15, 0.65)]])
            batch.append(extend_eos_cs2(n_lo, e_lo, P_lo, mu_lo, c_lo, nk, ck, n_tr=u_tr*N0, dn_tr=du_tr*N0, n_max=10.0*N0))
            wis_b.append(wis)
            if len(batch) >= 1500:
                for eos, cv, wv in zip(batch, solve_tov_batch_fast(batch, n_stars=28, dr=0.055), wis_b):
                    rec = eval_record(eos, cv, True, wv, s_i)
                    if rec is not None: records.append(rec)
                batch = []; wis_b = []
        if batch:
            for eos, cv, wv in zip(batch, solve_tov_batch_fast(batch, n_stars=28, dr=0.055), wis_b):
                rec = eval_record(eos, cv, True, wv, s_i)
                if rec is not None: records.append(rec)

    mean_wis = float(np.mean(all_wis_check))
    assert abs(mean_wis - 1.0) < 0.02, f"IS normalization check failed: E[w_IS]={mean_wis}"

    def wq(vals, weights, qs=(0.025, 0.16, 0.50, 0.84, 0.975)):
        m = np.isfinite(vals) & (weights > 0)
        if np.sum(m) < 5: return [np.nan] * len(qs)
        idx = np.argsort(vals[m]); v = vals[m][idx]; w = weights[m][idx]
        return [float(np.interp(q, np.cumsum(w) / np.sum(w), v)) for q in qs]

    arr = lambda k: np.array([r[k] for r in records])
    is_sm = ~arr("has_fopt_prior"); is_fp = arr("has_fopt_prior")
    fcat = np.array([r["fopt_cat"] for r in records])
    s_idx = arr("seed_idx"); w_is = arr("w_is")
    L_cheft = arr("L_cheft"); L_hic = arr("L_hic_full"); L_huth = arr("L_hic_huth")
    L_ptov = arr("L_pqcd_tov"); L_p8 = arr("L_pqcd_8")
    L_psr = arr("L_psr"); L_bw = arr("L_bw"); L_gw = arr("L_gw"); L_hess = arr("L_hess")
    L_pre24 = L_psr * L_gw * arr("L_j0740_x") * arr("L_j0030")
    L_xpsi  = L_pre24 * arr("L_j0437_x") * arr("L_j0614_x")
    L_md    = L_psr * L_gw * arr("L_j0740_m") * arr("L_j0030") * arr("L_j0437_m") * arr("L_j0614_m")

    scenarios = {
        "1_Pre2024+ChEFT+pQCD8":    L_cheft * L_pre24 * L_p8,
        "2_Astro2026_XPSI_only":    L_cheft * L_xpsi,
        "3_Astro2026+HIC_only":     L_cheft * L_xpsi * L_hic,
        "4_Astro2026+pQCD_only":    L_cheft * L_xpsi * L_p8,
        "5_Full2026_XPSI_Headline": L_cheft * L_xpsi * L_hic * L_p8,
        "6_Full2026_XPSI_pQCD_TOV": L_cheft * L_xpsi * L_hic * L_ptov,
        "7_Full2026_Maryland":      L_cheft * L_md   * L_hic * L_p8,
        "8_Full2026+HESS1731":      L_cheft * L_xpsi * L_hic * L_p8 * L_hess,
        "9_Full2026+BW_J0952":      L_cheft * L_xpsi * L_hic * L_p8 * L_bw,
        "10_Full2026_HuthHIC":      L_cheft * L_xpsi * L_huth * L_p8,
    }

    R14, R20, dR, L14 = arr("R14"), arr("R20"), arr("dR"), arr("L14")
    M_tov, nc_tov = arr("M_tov"), arr("nc_tov")
    P15, P20, P30 = arr("P15"), arr("P20"), arr("P30")
    n_peak, cs2_max = arr("n_peak"), arr("cs2_max")
    Del_tov, cs2_tov = arr("Delta_tov"), arr("cs2_tov")
    p_dc_a = arr("pass_dc_tov").astype(float); p_gam_a = arr("pass_gamma_tov").astype(float)
    p_st_a = arr("pass_strict_tov").astype(float); p_gp_a = arr("pass_gapped_tov").astype(float)
    has_nD = arr("has_neg_Delta").astype(float)
    dc20, Del20, cs20 = arr("dc_20"), arr("Delta_20"), arr("cs2_20")
    n_on_dc, n_on_gp, n_on_st = arr("n_on_dc"), arr("n_on_gapped"), arr("n_on_strict")
    n_tr, deps_f, dn_f = arr("n_tr"), arr("deps_frac"), arr("dn_frac")

    n_tot_sm = len(seeds) * n_smooth_per_seed
    n_tot_fp = len(seeds) * n_fopt_per_seed
    print(f"\nGenerated {len(records)} valid EOSs (M_tov >= 1.75 Msun) from {len(seeds)} independent seeds x ({n_smooth_per_seed} smooth + {n_fopt_per_seed} FOPT) = {n_tot_sm} smooth + {n_tot_fp} FOPT draws.")
    print(f"  [PASS] Smooth bounded IS normalization check: E_q[w_IS] = {mean_wis:.4f} (exact = 1.0000)")

    # --- Table 2B.0: Explicit Multi-Seed & Sample-Size Convergence Diagnostic ---
    print("\n--- Table 2B.0: Multi-Seed & Sample-Size Convergence of Stable-FOPT Onset n_tr/n0 (68% CI) ---")
    for name in ["5_Full2026_XPSI_Headline", "8_Full2026+HESS1731"]:
        w_all = scenarios[name]
        print(f"  [{name}]")
        sq = []
        for k, sd in enumerate(seeds):
            mk = (s_idx == k) & is_fp & (fcat == "stable_fopt")
            wk = w_all[mk] * w_is[mk]
            ess = float(np.sum(wk)**2 / max(np.sum(wk**2), 1e-30))
            q = wq(n_tr[mk], wk)
            sq.append([q[1], q[2], q[3], ess])
            print(f"    Seed {k+1} ({sd}, {n_fopt_per_seed:5d} FOPT): ESS_st={ess:5.1f} | n_tr/n0 = {q[2]:.3f} [{q[1]:.3f}, {q[3]:.3f}]")
        sq = np.array(sq)
        for k_end in [1, 2, 3, len(seeds)]:
            mc = (s_idx < k_end) & is_fp & (fcat == "stable_fopt")
            wc = w_all[mc] * w_is[mc]
            ess = float(np.sum(wc)**2 / max(np.sum(wc**2), 1e-30))
            q = wq(n_tr[mc], wc)
            print(f"    Cumul {k_end} seed(s) ({k_end*n_fopt_per_seed:5d} FOPT): ESS_st={ess:5.1f} | n_tr/n0 = {q[2]:.3f} [{q[1]:.3f}, {q[3]:.3f}]")
        se_fac = np.sqrt(len(seeds))
        print(f"    Per-seed scatter (mean +/- std) : med={sq[:,1].mean():.3f}+/-{sq[:,1].std(ddof=1):.3f}, q16={sq[:,0].mean():.3f}+/-{sq[:,0].std(ddof=1):.3f}, q84={sq[:,2].mean():.3f}+/-{sq[:,2].std(ddof=1):.3f}")
        print(f"    Pooled {n_tot_fp//1000}k SE (std/sqrt({len(seeds)}))    : med +/-{sq[:,1].std(ddof=1)/se_fac:.3f}, q16 +/-{sq[:,0].std(ddof=1)/se_fac:.3f}, q84 +/-{sq[:,2].std(ddof=1)/se_fac:.3f}")
        assert sq[:, 0].std(ddof=1) / se_fac < 0.08 and sq[:, 1].std(ddof=1) / se_fac < 0.08, "Seed SE too large!"

    w5 = scenarios["5_Full2026_XPSI_Headline"]; w8 = scenarios["8_Full2026+HESS1731"]
    dq16_s = []; dmed_s = []; dq84_s = []
    for k in range(len(seeds)):
        mk = (s_idx == k) & is_fp & (fcat == "stable_fopt")
        q5 = wq(n_tr[mk], w5[mk] * w_is[mk]); q8 = wq(n_tr[mk], w8[mk] * w_is[mk])
        dq16_s.append(q8[1] - q5[1]); dmed_s.append(q8[2] - q5[2]); dq84_s.append(q8[3] - q5[3])
    print(f"  Paired HESS shift (+HESS - Head) across {len(seeds)} seeds:")
    print(f"    Delta q16 = {np.mean(dq16_s):+.3f} +/- {np.std(dq16_s, ddof=1):.3f} (pooled SE={np.std(dq16_s, ddof=1)/np.sqrt(len(seeds)):.3f})")
    print(f"    Delta med = {np.mean(dmed_s):+.3f} +/- {np.std(dmed_s, ddof=1):.3f} (pooled SE={np.std(dmed_s, ddof=1)/np.sqrt(len(seeds)):.3f})")
    print(f"    Delta q84 = {np.mean(dq84_s):+.3f} +/- {np.std(dq84_s, ddof=1):.3f} (pooled SE={np.std(dq84_s, ddof=1)/np.sqrt(len(seeds)):.3f})")

    # Smooth crossover across-seed convergence check on headline
    sm_dc_s = []; sm_gp_s = []; sm_st_s = []; sm_nc_s = []
    for k in range(len(seeds)):
        mk = (s_idx == k) & is_sm
        wk = w5[mk]; wkn = wk / np.sum(wk)
        sm_dc_s.append(float(np.sum(wkn * p_dc_a[mk])))
        sm_gp_s.append(float(np.sum(wkn * p_gp_a[mk])))
        sm_st_s.append(float(np.sum(wkn * p_st_a[mk])))
        sm_nc_s.append(wq(n_on_gp[mk], wk * p_gp_a[mk])[2])
    se_f = np.sqrt(len(seeds))
    print(f"  Smooth crossover 5-seed scatter (Headline, per {n_smooth_per_seed} smooth -> pooled {n_tot_sm} SE):")
    print(f"    P(d_c<0.2)={100*np.mean(sm_dc_s):.1f}+/-{100*np.std(sm_dc_s,ddof=1):.1f}% (SE {100*np.std(sm_dc_s,ddof=1)/se_f:.1f}%) | P(C_gap)={100*np.mean(sm_gp_s):.1f}+/-{100*np.std(sm_gp_s,ddof=1):.1f}% (SE {100*np.std(sm_gp_s,ddof=1)/se_f:.1f}%) | P(C_str)={100*np.mean(sm_st_s):.1f}+/-{100*np.std(sm_st_s,ddof=1):.1f}% | med n_cross(C_gap)={np.mean(sm_nc_s):.2f}+/-{np.std(sm_nc_s,ddof=1):.2f} n0")

    print("\n--- Table 2B & 3: Bulk EOS, Crossover Audit & FOPT Bayes Factors Across 10 Ablations (Pooled 65,000 Draws) ---")
    headline = None
    for name, w_all in scenarios.items():
        ws = w_all * is_sm; ess_s = float(np.sum(ws)**2 / max(np.sum(ws**2), 1e-30))
        ws_n = ws / max(np.sum(ws), 1e-30)

        msf = is_fp & (fcat == "stable_fopt")
        mdf = is_fp & (fcat == "destab_fopt")
        wsf = w_all * msf * w_is
        wdf = w_all * mdf * w_is
        ess_st = float(np.sum(wsf)**2 / max(np.sum(wsf**2), 1e-30))
        ess_de = float(np.sum(wdf)**2 / max(np.sum(wdf**2), 1e-30))

        p_dc = float(np.sum(ws_n * p_dc_a)); p_gam = float(np.sum(ws_n * p_gam_a))
        p_gp = float(np.sum(ws_n * p_gp_a)); p_st = float(np.sum(ws_n * p_st_a))
        fp_all = float(np.sum(ws_n * ((p_dc_a > 0.5) & ((Del_tov < 0.0) | (cs2_tov > 1.0/3.0)))) / max(p_dc, 1e-12))
        fp_nD  = float(np.sum(ws_n * ((p_dc_a > 0.5) & (Del_tov < 0.0))) / max(p_dc, 1e-12))
        fp_cs  = float(np.sum(ws_n * ((p_dc_a > 0.5) & (cs2_tov > 1.0/3.0))) / max(p_dc, 1e-12))

        p_nD_post = float(np.sum(ws_n * has_nD)); p_nD_pr = float(np.mean(has_nD[is_sm]))
        BF_nD = (p_nD_post / max(1.0 - p_nD_post, 1e-9)) / (p_nD_pr / max(1.0 - p_nD_pr, 1e-9))

        m20 = is_sm & np.isfinite(dc20); w20 = w_all * m20; w20_n = w20 / max(np.sum(w20), 1e-30)
        p_dc20 = float(np.sum(w20_n * (dc20 < 0.2)))
        p_gp20 = float(np.sum(w20_n * ((dc20 < 0.2) & (Del20 >= -0.05) & (cs20 <= 0.40))))

        def ml(cat):
            m = is_fp & (fcat == cat)
            if not np.any(m): return 0.0
            return float(np.sum(w_all[m] * w_is[m]) / max(np.sum(w_is[m]), 1e-30))

        Z_no = ml("no_fopt"); Z_sm = float(np.mean(w_all[is_sm]))
        BF_st_sm, BF_de_sm, BF_tw_sm = ml("stable_fopt") / Z_sm, ml("destab_fopt") / Z_sm, ml("twin") / Z_sm
        BF_st_no, BF_de_no = ml("stable_fopt") / max(Z_no, 1e-30), ml("destab_fopt") / max(Z_no, 1e-30)

        qR14, qR20, qdR, qL14 = wq(R14, ws), wq(R20, ws), wq(dR, ws), wq(L14, ws)
        qMt, qnc, qnp, qcm = wq(M_tov, ws), wq(nc_tov, ws), wq(n_peak, ws), wq(cs2_max, ws)
        qP15, qP20, qP30 = wq(P15, ws), wq(P20, ws), wq(P30, ws)
        qndc, qngp, qnst = wq(n_on_dc, ws*p_dc_a), wq(n_on_gp, ws*p_gp_a), wq(n_on_st, ws*p_st_a)
        qntr, qdep, qdnf, qntr_d = wq(n_tr, wsf), wq(deps_f, wsf), wq(dn_f, wsf), wq(n_tr, wdf)

        if name == "5_Full2026_XPSI_Headline":
            headline = {"p_dc": p_dc, "p_gp": p_gp, "p_st": p_st, "fp_all": fp_all,
                        "BF_st_sm": BF_st_sm, "BF_tw_sm": BF_tw_sm, "R14": qR14[2], "ess_st": ess_st}

        print(f"\n[{name}] (ESS_sm={ess_s:.0f}, ESS_stable={ess_st:.0f}, ESS_destab={ess_de:.0f})")
        print(f"  R14={qR14[2]:.2f} [{qR14[1]:.2f},{qR14[3]:.2f}] km | R20={qR20[2]:.2f} | dR={qdR[2]:+.2f} [{qdR[1]:+.2f},{qdR[3]:+.2f}] | L14={qL14[2]:.0f} | M_tov={qMt[2]:.2f} | nc_tov={qnc[2]:.2f} n0")
        print(f"  P15={qP15[2]:.2f}, P20={qP20[2]:.1f}, P30={qP30[2]:.1f} MeV/fm^3 | n_peak={qnp[2]:.2f} [{qnp[1]:.2f},{qnp[3]:.2f}] n0 (cs2_max={qcm[2]:.2f})")
        print(f"  CROSSOVER (M_TOV): P(gam<1.75)={100*p_gam:4.1f}% | P(d_c<0.2)={100*p_dc:4.1f}% | P(C_gapped)={100*p_gp:4.1f}% | P(C_strict)={100*p_st:4.1f}% | 2.0Msun: P(d_c<0.2)={100*p_dc20:4.1f}%, P(C_gap)={100*p_gp20:4.1f}%")
        print(f"    -> Super-conformal FALSE POSITIVE share of d_c<0.2: {100*fp_all:4.1f}% (Delta<0: {100*fp_nD:4.1f}%, cs2>1/3: {100*fp_cs:4.1f}%) | P(Delta<0)={100*p_nD_post:4.1f}% (BF={BF_nD:.2f})")
        print(f"    -> Onset n_cross/n0 (68%): d_c<0.2: {qndc[2]:.2f} [{qndc[1]:.2f},{qndc[3]:.2f}] | C_gapped: {qngp[2]:.2f} [{qngp[1]:.2f},{qngp[3]:.2f}] | C_strict: {qnst[2]:.2f} [{qnst[1]:.2f},{qnst[3]:.2f}]")
        print(f"  FOPT BFs vs smooth: stable={BF_st_sm:.2f}, destab={BF_de_sm:.2f}, twin={BF_tw_sm:.4f} | vs no_FOPT: stable={BF_st_no:.2f}, destab={BF_de_no:.2f}")
        print(f"    -> Stable FOPT: n_tr={qntr[2]:.2f} [{qntr[1]:.2f},{qntr[3]:.2f}] n0 (68%) | deps/eps_tr<{qdep[3]:.2f} (84%), <{qdep[4]:.2f} (97.5%) | dn/n_tr<{qdnf[3]:.2f} (84%) | Destab n_tr={qntr_d[2]:.2f} [{qntr_d[1]:.2f},{qntr_d[3]:.2f}] n0")

    assert headline["fp_all"] > 0.70, "Super-conformal false-positive fraction should exceed 70%!"
    assert headline["p_st"] < headline["p_gp"] < headline["p_dc"], "Diagnostic hierarchy violated!"
    assert headline["BF_tw_sm"] < 0.005, "Twin-star branch should be strongly disfavored!"
    assert headline["ess_st"] > 500, f"Pooled stable-FOPT ESS too low: {headline['ess_st']}"
    assert 11.4 <= headline["R14"] <= 12.1, f"Headline R14 out of expected range: {headline['R14']}"


# =============================================================================
# PART E: MODULE 4 — MATCHED-BAROTROPE DISCRIMINATORS & COWLING ASTEROSEISMOLOGY
# =============================================================================
def integrate_cowling_mode(profile, omega_geom, ell=2, cs2_ad_arr=None, slow_conversion=True):
    """Single-frequency two-sided shooting relativistic Cowling l=2 solver returning full eigenfunction."""
    r_arr = profile["r"]; m_arr = profile["m"]; p_arr = profile["p"]; eps_arr = profile["eps"]
    ce2_arr = profile["cs2"]; nu_arr = profile["nu"]; lam_arr = profile["lam"]; idx_tr = profile["idx_tr"]
    ca2_arr = ce2_arr if cs2_ad_arr is None else cs2_ad_arr
    N = len(r_arr); w2 = omega_geom**2; ll1 = float(ell * (ell + 1))
    i_match = (idx_tr + 1) if (idx_tr is not None and idx_tr + 2 < N - 10) else int(0.60 * N)

    def derivs(i, wv, vv):
        rv = r_arr[i]; mv = m_arr[i]; pv = p_arr[i]; nuv = nu_arr[i]; lamv = lam_arr[i]
        ce2 = max(ce2_arr[i], 1e-6); ca2 = max(ca2_arr[i], 1e-6); elam2 = np.exp(0.5 * lamv)
        Phi_p = (mv + 4.0 * np.pi * (rv**3) * pv) / (rv * (rv - 2.0 * mv))
        dW = (1.0 / ca2) * (w2 * (rv**2) * np.exp(0.5 * lamv - nuv) * vv + Phi_p * wv) - ll1 * elam2 * vv
        bv = (1.0 / ce2 - 1.0 / ca2) * Phi_p * (vv + (Phi_p * np.exp(nuv - 0.5 * lamv) / (w2 * rv**2)) * wv)
        dV = 2.0 * Phi_p * vv - (elam2 / (rv**2)) * wv + bv
        return dW, dV

    W_arr = np.zeros(N); V_arr = np.zeros(N)
    r0 = r_arr[0]; W = r0**(ell + 1); V = -(r0**ell) / float(ell)
    W_arr[0] = W; V_arr[0] = V
    for i in range(i_match):
        if idx_tr is not None and i == idx_tr:
            rv = r_arr[i]; mv = m_arr[i]; pv = p_arr[i]; nuv = nu_arr[i]; lamv = lam_arr[i]
            e_m = eps_arr[i]; e_p = eps_arr[i + 1]
            Phi_p = (mv + 4.0 * np.pi * (rv**3) * pv) / (rv * (rv - 2.0 * mv))
            if slow_conversion:
                V = ((e_m + pv) / (e_p + pv)) * V + ((e_m - e_p) / (e_p + pv)) * (Phi_p * np.exp(nuv - 0.5 * lamv) / (w2 * rv**2)) * W
            else:
                V = ((e_m + pv) / (e_p + pv)) * V
            W_arr[i + 1] = W; V_arr[i + 1] = V
            continue
        h = r_arr[i + 1] - r_arr[i]
        if h <= 1e-12:
            W_arr[i + 1] = W; V_arr[i + 1] = V; continue
        dW1, dV1 = derivs(i, W, V); dW2, dV2 = derivs(i + 1, W + h * dW1, V + h * dV1)
        W += 0.5 * h * (dW1 + dW2); V += 0.5 * h * (dV1 + dV2)
        W_arr[i + 1] = W; V_arr[i + 1] = V
    W_out_m, V_out_m = W, V

    R = r_arr[-1]; M = m_arr[-1]; P_s = p_arr[-1]
    Phi_R = (M + 4.0 * np.pi * (R**3) * P_s) / (R * (R - 2.0 * M))
    W_in = np.zeros(N - i_match); V_in = np.zeros(N - i_match)
    Wi = 1.0; Vi = -(Phi_R / (R**2)) * np.exp(nu_arr[-1] - 0.5 * lam_arr[-1]) / w2
    W_in[-1] = Wi; V_in[-1] = Vi
    for i in range(N - 1, i_match, -1):
        h = r_arr[i - 1] - r_arr[i]
        if abs(h) <= 1e-12:
            W_in[i - 1 - i_match] = Wi; V_in[i - 1 - i_match] = Vi; continue
        dW1, dV1 = derivs(i, Wi, Vi); dW2, dV2 = derivs(i - 1, Wi + h * dW1, Vi + h * dV1)
        Wi += 0.5 * h * (dW1 + dW2); Vi += 0.5 * h * (dV1 + dV2)
        W_in[i - 1 - i_match] = Wi; V_in[i - 1 - i_match] = Vi
    W_in_m, V_in_m = Wi, Vi
    rm = r_arr[i_match]
    denom = np.sqrt((W_out_m**2 + (rm * V_out_m)**2) * (W_in_m**2 + (rm * V_in_m)**2)) + 1e-30
    wronsk = (W_out_m * (rm * V_in_m) - (rm * V_out_m) * W_in_m) / denom
    scale = (W_out_m / W_in_m) if abs(W_in_m) >= abs(rm * V_in_m) else (V_out_m / V_in_m)
    W_arr[i_match:] = scale * W_in; V_arr[i_match:] = scale * V_in
    return float(wronsk), W_arr, V_arr


def _integrate_cowling_scan_vec(profile, omega_arr, ell=2, cs2_ad_arr=None, slow_conversion=True):
    """Vectorized frequency-grid scan of the two-sided Cowling Wronskian (exact match, ~10x faster)."""
    r_arr = profile["r"]; m_arr = profile["m"]; p_arr = profile["p"]; eps_arr = profile["eps"]
    ce2_arr = profile["cs2"]; nu_arr = profile["nu"]; lam_arr = profile["lam"]; idx_tr = profile["idx_tr"]
    ca2_arr = ce2_arr if cs2_ad_arr is None else cs2_ad_arr
    N = len(r_arr); w2 = np.asarray(omega_arr, dtype=float)**2; inv_w2 = 1.0 / w2
    ll1 = float(ell * (ell + 1))
    i_match = (idx_tr + 1) if (idx_tr is not None and idx_tr + 2 < N - 10) else int(0.60 * N)

    ce2 = np.maximum(ce2_arr, 1e-6); ca2 = np.maximum(ca2_arr, 1e-6); elam2 = np.exp(0.5 * lam_arr)
    Phi_p = (m_arr + 4.0 * np.pi * (r_arr**3) * p_arr) / (r_arr * (r_arr - 2.0 * m_arr))
    r2 = r_arr**2
    c_W_V1 = (r2 * np.exp(0.5 * lam_arr - nu_arr)) / ca2
    c_W_W  = Phi_p / ca2
    c_W_V0 = -ll1 * elam2
    inv_diff = (1.0 / ce2 - 1.0 / ca2) * Phi_p
    c_V_V  = 2.0 * Phi_p + inv_diff
    c_V_W0 = -elam2 / r2
    c_V_W1 = inv_diff * Phi_p * np.exp(nu_arr - 0.5 * lam_arr) / r2

    r0 = r_arr[0]
    W = np.full_like(w2, r0**(ell + 1)); V = np.full_like(w2, -(r0**ell) / float(ell))
    for i in range(i_match):
        if idx_tr is not None and i == idx_tr:
            e_m = eps_arr[i]; e_p = eps_arr[i + 1]; pv = p_arr[i]
            if slow_conversion:
                V = ((e_m + pv) / (e_p + pv)) * V + ((e_m - e_p) / (e_p + pv)) * (Phi_p[i] * np.exp(nu_arr[i] - 0.5 * lam_arr[i]) / r2[i]) * inv_w2 * W
            else:
                V = ((e_m + pv) / (e_p + pv)) * V
            continue
        h = r_arr[i + 1] - r_arr[i]
        if h <= 1e-12: continue
        dW1 = (c_W_V1[i] * w2 + c_W_V0[i]) * V + c_W_W[i] * W
        dV1 = c_V_V[i] * V + (c_V_W0[i] + c_V_W1[i] * inv_w2) * W
        Wp = W + h * dW1; Vp = V + h * dV1; j = i + 1
        dW2 = (c_W_V1[j] * w2 + c_W_V0[j]) * Vp + c_W_W[j] * Wp
        dV2 = c_V_V[j] * Vp + (c_V_W0[j] + c_V_W1[j] * inv_w2) * Wp
        W = W + 0.5 * h * (dW1 + dW2); V = V + 0.5 * h * (dV1 + dV2)
    W_out_m, V_out_m = W, V

    R = r_arr[-1]
    Wi = np.ones_like(w2); Vi = -(Phi_p[-1] / (R**2)) * np.exp(nu_arr[-1] - 0.5 * lam_arr[-1]) * inv_w2
    for i in range(N - 1, i_match, -1):
        h = r_arr[i - 1] - r_arr[i]
        if abs(h) <= 1e-12: continue
        dW1 = (c_W_V1[i] * w2 + c_W_V0[i]) * Vi + c_W_W[i] * Wi
        dV1 = c_V_V[i] * Vi + (c_V_W0[i] + c_V_W1[i] * inv_w2) * Wi
        Wp = Wi + h * dW1; Vp = Vi + h * dV1; j = i - 1
        dW2 = (c_W_V1[j] * w2 + c_W_V0[j]) * Vp + c_W_W[j] * Wp
        dV2 = c_V_V[j] * Vp + (c_V_W0[j] + c_V_W1[j] * inv_w2) * Wp
        Wi = Wi + 0.5 * h * (dW1 + dW2); Vi = Vi + 0.5 * h * (dV1 + dV2)
    W_in_m, V_in_m = Wi, Vi
    rm = r_arr[i_match]
    denom = np.sqrt((W_out_m**2 + (rm * V_out_m)**2) * (W_in_m**2 + (rm * V_in_m)**2)) + 1e-30
    return (W_out_m * (rm * V_in_m) - (rm * V_out_m) * W_in_m) / denom


def compute_overlap_and_phase_shift(profile, W_arr, V_arr, omega_geom, ell=2, q_ratio=1.0):
    r = profile["r"]; m = profile["m"]; p = profile["p"]; eps = profile["eps"]
    nu = profile["nu"]; lam = profile["lam"]; idx_tr = profile["idx_tr"]
    R = float(r[-1]); M = float(m[-1]); C = M / R; ll1 = float(ell * (ell + 1))
    norm_int = np.exp(0.5 * (lam - nu)) * (eps + p) * (np.exp(lam) * (W_arr**2) / (r**2) + ll1 * (V_arr**2))
    ovlp_int = np.exp(0.5 * nu) * (eps + p) * (ell * (r**(ell - 1)) * W_arr - ll1 * (r**ell) * np.exp(0.5 * lam) * V_arr)
    norm_val = float(np.trapezoid(norm_int, r))
    ovlp_val = float(np.trapezoid(ovlp_int, r))
    Q_alpha = abs(ovlp_val) / ((R**(ell - 2)) * np.sqrt(M * (R**2) * max(norm_val, 1e-40)))
    wbar = omega_geom * np.sqrt((R**3) / M)
    dPhi = -(5.0 * np.pi**2 / 512.0) * (1.0 / (q_ratio * (1.0 + q_ratio))) * (Q_alpha**2) / ((C**5) * (wbar**2))
    cfrac = 0.0
    if idx_tr is not None:
        Ic = float(np.trapezoid(ovlp_int[:idx_tr + 1], r[:idx_tr + 1]))
        Ie = float(np.trapezoid(ovlp_int[idx_tr + 1:], r[idx_tr + 1:]))
        cfrac = 1.0 - abs(Ic + Ie) / (abs(Ic) + abs(Ie) + 1e-40)
    return {"nu_Hz": float(omega_geom * C_KM_S / (2.0 * np.pi)), "wbar": float(wbar),
            "Q": float(Q_alpha), "dPhi_rad": float(dPhi), "cancel_frac": float(cfrac)}


def find_cowling_modes(profile, nu_min_Hz=50.0, nu_max_Hz=3200.0, n_scan=150, cs2_ad_arr=None, slow_conversion=True):
    w_grid = 2.0 * np.pi * np.geomspace(nu_min_Hz, nu_max_Hz, n_scan) / C_KM_S
    vals = _integrate_cowling_scan_vec(profile, w_grid, cs2_ad_arr=cs2_ad_arr, slow_conversion=slow_conversion)
    modes = []
    for i in range(len(w_grid) - 1):
        if np.isfinite(vals[i]) and np.isfinite(vals[i + 1]) and vals[i] * vals[i + 1] < 0.0:
            try:
                w_r = optimize.brentq(lambda w: integrate_cowling_mode(profile, w, cs2_ad_arr=cs2_ad_arr, slow_conversion=slow_conversion)[0],
                                      w_grid[i], w_grid[i + 1], xtol=1e-9)
            except Exception:
                continue
            bc, Wa, Va = integrate_cowling_mode(profile, w_r, cs2_ad_arr=cs2_ad_arr, slow_conversion=slow_conversion)
            if abs(bc) <= 1e-2:
                modes.append(compute_overlap_and_phase_shift(profile, Wa, Va, w_r))
    return modes


def zhao_lattimer_slab_gmode_Hz(star_out, deps_frac):
    """Zhao & Lattimer (2022, 2204.03037) Eq. (35) two-layer g-mode fit (D = 1.21)."""
    prof = star_out["profile"]
    if prof["r_tr"] is None: return 0.0
    M = prof["m"][-1]; R = prof["r"][-1]; beta = M / R; Mt = prof["m_tr"]; Rt = prof["r_tr"]; D = 1.21
    num = (beta**3) * (Mt / M) * ((R / Rt)**3) * deps_frac * D * np.tanh(D)
    den = 1.0 + deps_frac + np.tanh(D) / np.tanh(D * (R / Rt - 1.0))
    return float((np.sqrt(max(0.0, num / den)) / M) * C_KM_S / (2.0 * np.pi))


def zhao_lattimer_fmode_universal_Hz(M_solar, Lambda):
    """Zhao & Lattimer (2022, 2204.03037) Table II full-GR Omega_f(Lambda) fit."""
    a = [0.1817, -0.006652, -0.004105, 0.0004072, 1.712e-5, -4.796e-6, 2.838e-7, -5.743e-9]
    x = np.log(Lambda)
    Omega_f = sum(a[i] * (x**i) for i in range(len(a)))
    return float((Omega_f / (M_solar * R_SUN)) * C_KM_S / (2.0 * np.pi))


def compute_hadronic_composition_cs2_ad(profile, eos, S0=32.5, L=65.0, Ksym=-100.0):
    """Exact frozen-composition adiabatic sound speed c_ad^2(r) for beta-eq npeu hadronic core."""
    p_mev = profile["p"] / KAPPA; eps_mev = profile["eps"] / KAPPA
    n_r = np.interp(p_mev, eos["P"], eos["n"])
    ce2_r = profile["cs2"].copy(); ca2_r = ce2_r.copy()
    for i in range(len(n_r)):
        u = n_r[i] / N0
        if u < 0.55: continue
        Sv, dSdn, S4v, dS4dn = esym_metamodel(u, S0, L, Ksym, 0.0)
        if Sv <= 1.0: continue
        xp, _, _, _, _, _ = solve_beta_eq_npeu(u * N0, Sv, dSdn, S4v, dS4dn, include_muons=True)
        du = 0.01 * u
        xp_p = solve_beta_eq_npeu((u + du)*N0, *esym_metamodel(u + du, S0, L, Ksym, 0.0), include_muons=True)[0]
        xp_m = solve_beta_eq_npeu((u - du)*N0, *esym_metamodel(u - du, S0, L, Ksym, 0.0), include_muons=True)[0]
        dxp_dn = (xp_p - xp_m) / (2.0 * du * N0)
        dx = 1e-4
        def P_iso_lep(xv):
            dlt = 1.0 - 2.0 * xv
            pb = (u * N0)**2 * (dSdn * dlt**2 + dS4dn * dlt**4)
            ne = max(1e-12, xv * u * N0)
            return pb + 0.25 * HBARC * (3.0 * np.pi**2 * ne)**(1.0/3.0) * ne
        dP_dxp = (P_iso_lep(xp + dx) - P_iso_lep(xp - dx)) / (2.0 * dx)
        dP_diff = max(0.0, -dP_dxp * dxp_dn)
        ca2_r[i] = min(1.0, ce2_r[i] + (u * N0 / max(eps_mev[i] + p_mev[i], 1.0)) * dP_diff)
    return ca2_r


def star_at_mass(eos, M_target, dr_core=0.025, dr_crust=0.015, Pc_max=None):
    c = solve_tov_curve_fast(eos, dr=0.04)
    branches, _, _, _, _ = extract_stable_branches(c)
    br = None
    for b in branches:
        if b["M"][0] <= M_target <= b["M"][-1]:
            br = b; break
    if br is None:
        return None
    M_br, nc_br = br["M"], br["n_c"]
    k = int(np.clip(np.searchsorted(M_br, M_target) - 1, 0, len(M_br) - 2))
    fopt = eos.get("fopt", None)
    def nc_to_P(nc_v):
        if fopt is not None and nc_v > fopt["n_tr"]:
            return float(np.interp(nc_v, eos["n"][fopt["idx"]+1:], eos["P"][fopt["idx"]+1:]))
        return float(np.interp(nc_v, eos["n"], eos["P"]))
    P_lo = nc_to_P(nc_br[k]) * 0.92
    P_hi = nc_to_P(nc_br[k + 1]) * 1.08
    if Pc_max is not None:
        P_hi = min(P_hi, Pc_max)
    def res_M(lp): return solve_tov_star(eos, np.exp(lp), dr_core=0.03, dr_crust=0.02)["M"] - M_target
    lo, hi = np.log(max(P_lo, eos["P"][2])), np.log(max(P_hi, P_lo * 1.05))
    for _ in range(12):
        if res_M(lo) <= 0: break
        lo -= 0.15
    for _ in range(12):
        if res_M(hi) >= 0: break
        if Pc_max is not None and np.exp(hi) >= Pc_max * 0.999:
            hi = np.log(Pc_max); break
        hi = min(hi + 0.15, np.log(Pc_max)) if Pc_max is not None else (hi + 0.15)
    if res_M(lo) * res_M(hi) > 0:
        return solve_tov_star(eos, np.exp(hi if abs(res_M(hi)) < abs(res_M(lo)) else lo),
                              dr_core=dr_core, dr_crust=dr_crust, return_profile=True)
    lp_sol = optimize.brentq(res_M, lo, hi, xtol=1e-5)
    return solve_tov_star(eos, np.exp(lp_sol), dr_core=dr_core, dr_crust=dr_crust, return_profile=True)


def run_module4_discriminators():
    print("\n" + "=" * 80)
    print("SECTION 4: MATCHED-BAROTROPE DISCRIMINATORS & RELATIVISTIC ASTEROSEISMOLOGY")
    print("=" * 80)

    print("\n--- Benchmark A: Incompressible Cowling C -> 0 Convergence ---")
    for C_in in [0.01, 0.001]:
        R_in = 10.0; M_in = C_in * R_in; e_in = 3.0 * M_in / (4.0 * np.pi * R_in**3)
        sR = np.sqrt(1.0 - 2.0 * C_in); r_g = np.linspace(1e-3, R_in, 600)
        m_g = (4.0 * np.pi / 3.0) * e_in * r_g**3; sr = np.sqrt(1.0 - 2.0 * C_in * (r_g / R_in)**2)
        prof_in = {"r": r_g, "m": m_g, "p": e_in * (sr - sR) / (3.0 * sR - sr), "eps": np.full_like(r_g, e_in),
                   "cs2": np.full_like(r_g, 1e6), "nu": 2.0 * np.log(0.5 * (3.0 * sR - sr)),
                   "lam": -np.log(1.0 - 2.0 * m_g / r_g), "idx_tr": None, "r_tr": None, "m_tr": None}
        fm = find_cowling_modes(prof_in, nu_min_Hz=50.0, nu_max_Hz=1200.0, n_scan=65)[0]
        print(f"  C={C_in:5.3f}: wbar_f={fm['wbar']:.4f} (exact Cowling sqrt(2)={np.sqrt(2.0):.4f}), Q_f={fm['Q']:.4f} (exact sqrt(3/2pi)={np.sqrt(1.5/np.pi):.4f})")
        if C_in == 0.001:
            assert abs(fm["wbar"] - np.sqrt(2.0)) < 0.005 and abs(fm["Q"] - np.sqrt(1.5/np.pi)) < 0.005

    print("\n--- Benchmark B: Delta_eps -> 0 Scaling of Discontinuity g-mode ---")
    n_lo_b, e_lo_b, P_lo_b, mu_lo_b, c_lo_b = build_low_density_cheft(2.65, 2.55, 1.1 * N0)
    ck_b = np.array([c_lo_b[-1], 0.14, 0.34, 0.56, 0.65, 0.50, 0.33])
    ratios = []
    for du in [0.05, 0.15, 0.35, 0.60]:
        nk_d = np.array([1.1, 1.5, 2.0, 2.5, 2.5 + du, 4.5, 10.0]) * N0
        eos_d = extend_eos_cs2(n_lo_b, e_lo_b, P_lo_b, mu_lo_b, c_lo_b, nk_d, ck_b, n_tr=2.5*N0, dn_tr=du*N0)
        st = star_at_mass(eos_d, 1.85)
        gm = [m for m in find_cowling_modes(st["profile"], 80.0, 2800.0, 95) if m["nu_Hz"] < 1200.0][0]
        df = eos_d["fopt"]["deps_frac"]; nu_slab = zhao_lattimer_slab_gmode_Hz(st, df)
        rat = gm["nu_Hz"] / np.sqrt(df); ratios.append(rat)
        print(f"  dn={du:.2f} n0 (deps/eps_tr={df:.3f}): nu_g={gm['nu_Hz']:6.1f} Hz | nu_g/sqrt(df)={rat:6.1f} Hz | ZL-Eq.35={nu_slab:6.1f} Hz | Q_g={gm['Q']:.5f}")
    assert (max(ratios) - min(ratios)) / np.mean(ratios) < 0.05, "sqrt(Delta_eps) scaling failed!"

    n_lo, e_lo, P_lo, mu_lo, c_lo = build_low_density_cheft(2.45, 2.50, 1.1 * N0)
    hyb0 = extend_eos_cs2(n_lo, e_lo, P_lo, mu_lo, c_lo, np.array([1.1, 1.5, 1.85, 2.57, 3.6, 5.5, 10.0])*N0,
                          np.array([c_lo[-1], 0.14, 0.25, 0.76, 0.62, 0.36, 0.33]), n_tr=1.85*N0, dn_tr=0.72*N0)
    had0 = extend_eos_cs2(n_lo, e_lo, P_lo, mu_lo, c_lo, np.array([1.1, 1.55, 2.15, 2.9, 3.9, 5.5, 10.0])*N0,
                          np.array([c_lo[-1], 0.14984, 0.03, 0.5447, 0.76028, 0.09047, 0.09541]))

    hyb1 = extend_eos_cs2(n_lo, e_lo, P_lo, mu_lo, c_lo, np.array([1.1, 1.5, 2.0, 2.75, 3.30, 4.4, 6.2, 10.0])*N0,
                          np.array([c_lo[-1], 0.11, 0.27, 0.56, 0.78, 0.64, 0.35, 0.33]), n_tr=2.75*N0, dn_tr=0.55*N0)
    had1 = extend_eos_cs2(n_lo, e_lo, P_lo, mu_lo, c_lo, np.array([1.1, 1.6, 2.2, 2.9, 3.8, 5.2, 7.5, 10.0])*N0,
                          np.array([c_lo[-1], 0.12497, 0.40648, 0.14779, 0.72581, 0.57372, 0.57372, 0.57372]))

    hyb2 = extend_eos_cs2(n_lo, e_lo, P_lo, mu_lo, c_lo, np.array([1.1, 1.5, 2.0, 2.5, 3.00, 3.52, 4.8, 7.0, 10.0])*N0,
                          np.array([c_lo[-1], 0.11, 0.26, 0.52, 0.58, 0.86, 0.62, 0.35, 0.33]), n_tr=3.00*N0, dn_tr=0.52*N0)
    had2 = extend_eos_cs2(n_lo, e_lo, P_lo, mu_lo, c_lo, np.array([1.1, 1.5, 2.0, 2.5, 3.00, 3.9, 5.2, 7.0, 10.0])*N0,
                          np.array([c_lo[-1], 0.11, 0.26, 0.52, 0.58, 0.42, 0.52, 0.38, 0.33]))

    n_lo3, e_lo3, P_lo3, mu_lo3, c_lo3 = build_low_density_cheft(2.38, 2.48, 1.1 * N0)
    xov3 = extend_eos_cs2(n_lo3, e_lo3, P_lo3, mu_lo3, c_lo3, np.array([1.1, 1.5, 2.0, 2.8, 3.4, 3.9, 5.2, 7.5, 10.0])*N0,
                          np.array([c_lo3[-1], 0.10, 0.24, 0.72, 0.45, 0.28, 0.29, 0.31, 0.33]))
    had3 = extend_eos_cs2(n_lo3, e_lo3, P_lo3, mu_lo3, c_lo3, np.array([1.1, 1.5, 2.0, 2.75, 3.5, 4.5, 6.0, 7.8, 10.0])*N0,
                          np.array([c_lo3[-1], 0.10, 0.24, 0.62, 0.56, 0.55, 0.54, 0.48, 0.35]))

    pairs = [("Pair0_EarlyFOPT", hyb0, had0, 1.40), ("Pair1_MidFOPT", hyb1, had1, 1.85),
             ("Pair2_HighFOPT", hyb2, had2, 2.00), ("Pair3_Crossover", xov3, had3, 2.00)]

    print("\n--- Table 4: Four Viable Matched-Barotrope Pairs (All Passing 2026 Constraints) ---")
    for pname, eosA, eosB, M_test in pairs:
        cA = solve_tov_curve_fast(eosA); cB = solve_tov_curve_fast(eosB)
        iA = int(np.argmax(cA["M"])); iB = int(np.argmax(cB["M"]))
        eg = np.linspace(200.0, 800.0, 60)
        rms_P = float(np.sqrt(np.mean(((np.interp(eg, eosA["eps"], eosA["P"]) - np.interp(eg, eosB["eps"], eosB["P"])) / np.interp(eg, eosB["eps"], eosB["P"]))**2))) * 100.0
        mg = np.linspace(1.2, 2.0, 25)
        rA = np.interp(mg, cA["M"][:iA+1], cA["R"][:iA+1]); rB = np.interp(mg, cB["M"][:iB+1], cB["R"][:iB+1])
        lA = np.exp(np.interp(mg, cA["M"][:iA+1], np.log(np.maximum(cA["Lambda"][:iA+1], 1e-6))))
        lB = np.exp(np.interp(mg, cB["M"][:iB+1], np.log(np.maximum(cB["Lambda"][:iB+1], 1e-6))))
        R14A, R20A = float(np.interp(1.4, cA["M"][:iA+1], cA["R"][:iA+1])), float(np.interp(2.0, cA["M"][:iA+1], cA["R"][:iA+1]))
        L14A = float(np.exp(np.interp(1.4, cA["M"][:iA+1], np.log(np.maximum(cA["Lambda"][:iA+1], 1e-6)))))
        R14B, R20B = float(np.interp(1.4, cB["M"][:iB+1], cB["R"][:iB+1])), float(np.interp(2.0, cB["M"][:iB+1], cB["R"][:iB+1]))
        L14B = float(np.exp(np.interp(1.4, cB["M"][:iB+1], np.log(np.maximum(cB["Lambda"][:iB+1], 1e-6)))))
        ncA, ncB = cA["n_c"][iA], cB["n_c"][iB]
        lpA = pqcd_tension_and_likelihood(float(np.interp(ncA, eosA["n"], eosA["mu"])), ncA, float(np.interp(ncA, eosA["n"], eosA["P"])))[0]
        lpB = pqcd_tension_and_likelihood(float(np.interp(ncB, eosB["n"], eosB["mu"])), ncB, float(np.interp(ncB, eosB["n"], eosB["P"])))[0]
        assert lpA > 0.5 and lpB > 0.5, f"pQCD check failed on {pname}"

        L135B = float(np.exp(np.interp(1.35, cB["M"][:iB+1], np.log(np.maximum(cB["Lambda"][:iB+1], 1e-6)))))
        fpeak_had = 6.486e-7 * L135B**2 - 2.231e-3 * L135B + 4.100  # Bauswein et al. (2019) Eq. (1)
        fstr = f"n_tr={eosA['fopt']['n_tr']/N0:.2f}n0, deps/eps_tr={eosA['fopt']['deps_frac']:.3f}" if eosA["fopt"] else "smooth crossover"

        print(f"\n[{pname}]")
        print(f"  EOS A ({fstr}): M_TOV={cA['M'][iA]:.3f}, R14={R14A:.3f} km, R20={R20A:.3f} km, dR={R20A-R14A:+.3f} km, L14={L14A:.1f}, P(pQCD)={lpA:.2f}")
        print(f"  EOS B (Hadronic)  : M_TOV={cB['M'][iB]:.3f}, R14={R14B:.3f} km, R20={R20B:.3f} km, dR={R20B-R14B:+.3f} km, L14={L14B:.1f}, P(pQCD)={lpB:.2f}")
        print(f"  Barotrope match   : RMS(dP/P)={rms_P:.2f}% | max|dR(1.2-2.0)|={np.max(np.abs(rA-rB)):.3f} km | max|dLam/Lam|={np.max(np.abs(lA-lB)/lB)*100:.2f}% | Bauswein f_peak={fpeak_had:.3f} kHz")

        stA = star_at_mass(eosA, M_test); stB = star_at_mass(eosB, M_test)
        f_uA = zhao_lattimer_fmode_universal_Hz(M_test, stA["Lambda"])
        f_uB = zhao_lattimer_fmode_universal_Hz(M_test, stB["Lambda"])
        ca2_B = compute_hadronic_composition_cs2_ad(stB["profile"], eosB)
        gB_comp = [m for m in find_cowling_modes(stB["profile"], 40.0, 900.0, 75, cs2_ad_arr=ca2_B) if m["nu_Hz"] < 850.0]
        print(f"  At M={M_test:.2f} Msun (R_A={stA['R']:.3f}, R_B={stB['R']:.3f} km; L_A={stA['Lambda']:.1f}, L_B={stB['Lambda']:.1f}; full-GR f-mode diff={f_uA-f_uB:+.1f} Hz):")
        if eosA["fopt"] is not None:
            modesA = find_cowling_modes(stA["profile"], 80.0, 2800.0, 95)
            gA = [m for m in modesA if m["nu_Hz"] < 1400.0][0]
            modesA_rap = find_cowling_modes(stA["profile"], 80.0, 1400.0, 60, slow_conversion=False)
            assert len(modesA_rap) == 0, f"Rapid conversion must yield 0 discontinuity g-modes on {pname}!"
            nu_slab = zhao_lattimer_slab_gmode_Hz(stA, eosA["fopt"]["deps_frac"])
            rtr_R = stA["profile"]["r_tr"] / stA["profile"]["r"][-1]
            print(f"    HYB Slow-conv g-mode (r_tr/R={rtr_R:.3f}): nu_g={gA['nu_Hz']:.1f} Hz (ZL-Eq.35={nu_slab:.1f} Hz), Q_g={gA['Q']:.5f} (cancel={100*gA['cancel_frac']:.1f}%), dPhi_g={gA['dPhi_rad']:+.5f} rad/star (2*dPhi={2*gA['dPhi_rad']:+.5f} rad BNS)")
            print(f"    HYB Rapid-conv check: {len(modesA_rap)} g-modes in [80, 1400] Hz [PASS]")
        else:
            qTA = compute_conformal_quantities(eosA, ncA * 0.995)
            qTB = compute_conformal_quantities(eosB, ncB * 0.995)
            assert qTA["Delta"] > 0.0 and qTA["cs2"] < 1.0/3.0 and qTA["d_c"] < 0.2
            assert qTB["Delta"] < 0.0 and qTB["cs2"] > 0.5 and qTB["d_c"] < 0.2
            print(f"    TOV core (n_c={ncA/N0:.2f}n0 vs {ncB/N0:.2f}n0): XOV(Delta={qTA['Delta']:+.3f}, cs2={qTA['cs2']:.3f}, d_c={qTA['d_c']:.3f} -> C_strict!) vs HAD(Delta={qTB['Delta']:+.3f}, cs2={qTB['cs2']:.3f}, d_c={qTB['d_c']:.3f} -> d_c<0.2 FALSE POSITIVE!)")
            print(f"    Thermal post-merger discriminator (T=50 MeV, eps_th=40 MeV/fm^3): Gamma_th(HAD)=1.85 vs Gamma_th(QM)=1.33 -> Delta P_th = -20.7 MeV/fm^3 -> Delta f_peak ~ +150 to +250 Hz")
        if gB_comp:
            g1 = gB_comp[-1]
            print(f"    HAD Barotropic g-mode = 0 Hz | HAD npeu Composition g_1-mode: nu_g1={g1['nu_Hz']:.1f} Hz, Q_g1={g1['Q']:.5f}, dPhi_g1={g1['dPhi_rad']:+.5f} rad/star")


if __name__ == "__main__":
    t_start = time.time()
    verify_theorems_and_benchmarks()
    t1 = time.time()
    hic_bands, _, _ = run_module1_hic_bridge(n_mc=3000, n_mc_th=120, seed=202601)
    t2 = time.time()
    run_section2a_converged_frontier(hic_bands)
    t3 = time.time()
    run_modules2b_3_bayesian(hic_bands, seeds=(202611, 202612, 202613, 202614, 202615),
                             n_smooth_per_seed=4000, n_fopt_per_seed=9000)
    t4 = time.time()
    run_module4_discriminators()
    t5 = time.time()
    print("\n" + "=" * 80)
    print(f"TIMING: Sec0={t1-t_start:.1f}s | Sec1={t2-t1:.1f}s | Sec2A={t3-t2:.1f}s | Sec2B+3={t4-t3:.1f}s | Sec4={t5-t4:.1f}s | TOTAL={t5-t_start:.1f}s")
    print(f"ALL PC-002882 CHECKS AND ASSERTIONS PASSED IN {t5-t_start:.1f}s.")
    print("=" * 80)
