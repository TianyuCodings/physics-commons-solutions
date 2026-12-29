#!/usr/bin/env python3
"""
Standalone verification script for Physics Commons PC-008661 (PC-8661):
"Initial fatigue-crack size for growth models of hot-section alloys"

Reproduces all analytic identities, Chan (2003) surface-energy discrepancy audits,
dislocation-mechanics slip-character indices, zero-life-fit predictions across
17 experimental Ni-base superalloy benchmarks (plus 1 RT ferritic-steel cross-check),
direct da/dN(a) blocked-BCS vs continuum convergence checks on GH4169 at 650 C,
parametric scaling laws, sensitivity brackets, and systematic ablations.

Dependencies: Python stdlib, numpy, scipy only. No network or external file I/O.
"""

import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "4")
os.environ.setdefault("OMP_NUM_THREADS", "4")
os.environ.setdefault("MKL_NUM_THREADS", "4")

import math
import numpy as np
from scipy.integrate import quad
from scipy.optimize import brentq

# Fundamental FCC Ni-base superalloy physical constants (no fitted parameters)
B_NI = 2.54e-10          # Burgers vector magnitude a_0/sqrt(2) [m]
NU_NI = 0.30             # Poisson ratio [-]
M_FCC = 3.06             # Taylor factor for untextured FCC polycrystal [-]
GAMMA_S = 2.0            # Thermodynamic surface energy of Ni-base alloy [J/m^2]
T_MELT_NI = 1600.0       # Typical Ni-base superalloy solidus/melting scale [K]
LAM_3D = 0.5 * (1.0 + math.sqrt(3.0))  # Canonical 3D semicircular constraint (1+sqrt(3))/2 = 1.3660


# =============================================================================
# 1. EXACT MUSKHELISHVILI / BCS BLOCKED SLIP-BAND & SPILLOVER IDENTITIES
# =============================================================================
def verify_bcs_and_spillover_identities():
    """Numerically verify exact Muskhelishvili BCS blocked slip-band solution and Spillover Theorem."""
    tau = 200.0
    tau_f = 150.0
    c = 1.0
    a = 0.6
    n = a / c
    coeff_sing = tau - (2.0 / np.pi) * tau_f * np.arccos(n)

    def B(t):
        term1 = coeff_sing * t / np.sqrt(c**2 - t**2)
        num = abs(a * np.sqrt(c**2 - t**2) + t * np.sqrt(c**2 - a**2))
        den = abs(a * np.sqrt(c**2 - t**2) - t * np.sqrt(c**2 - a**2))
        term2 = (tau_f / np.pi) * np.log(num / den) if den > 1e-14 else 0.0
        return term1 + term2

    # 1a. Cauchy principal-value equilibrium check: (1/pi) PV int_{-c}^{c} B(t)/(x-t) dt + sigma_net(x) = 0
    # Smooth trig substitution t = c cos(theta), theta in [0, pi], dt = -c sin(theta) dtheta
    # removes the 1/sqrt(c^2 - t^2) endpoint singularities cleanly.
    th_a = np.arccos(n)

    def B_sin(th):
        """Returns B(c cos th) * c sin th, which is finite at th = 0, pi."""
        t = c * np.cos(th)
        s = c * np.sin(th)
        term1 = coeff_sing * t
        num = abs(a * s + t * np.sqrt(c**2 - a**2))
        den = abs(a * s - t * np.sqrt(c**2 - a**2))
        term2 = (tau_f / np.pi) * s * np.log(num / den) if den > 1e-14 else 0.0
        return term1 + term2

    max_eq_err = 0.0
    for x in [0.15, 0.45, 0.75, 0.90]:
        th_x = np.arccos(x / c)
        Bx = B(x)
        def pv_integrand(th):
            t = c * np.cos(th)
            s = c * np.sin(th)
            return (B_sin(th) - Bx * s) / (x - t)
        val, _ = quad(pv_integrand, 0.0, np.pi,
                      points=[th_a, th_x, np.pi - th_a],
                      epsabs=1e-9, epsrel=1e-9, limit=250)
        val += Bx * np.log((c + x) / (c - x))
        sigma_net = tau if abs(x) < a else (tau - tau_f)
        max_eq_err = max(max_eq_err, abs(val / np.pi + sigma_net))

    # 1b. Exact closed-form crack-tip displacement phi(a; c) = int_a^c B(t) dt = int_0^{th_a} B_sin(th) dth
    phi_num, _ = quad(B_sin, 0.0, th_a, epsabs=1e-11, epsrel=1e-11, limit=250)
    phi_exact = coeff_sing * np.sqrt(c**2 - a**2) + (2.0 * tau_f * a / np.pi) * np.log(c / a)
    phi_rel_err = abs(phi_num - phi_exact) / phi_num

    # 1c. Exact barrier stress intensity K_GB = sqrt(pi*c) * [tau - (2/pi)*tau_f*arccos(a/c)]
    # Evaluate via smooth cosine substitution t = c cos(theta) and Richardson extrapolation in sqrt(dx)
    def K_GB_at_dx(dx):
        x_out = c + dx
        val_out, _ = quad(lambda th: B_sin(th) / (x_out - c * np.cos(th)),
                          0.0, np.pi, points=[th_a, np.pi - th_a],
                          epsabs=1e-10, epsrel=1e-10, limit=300)
        return (val_out / np.pi) * np.sqrt(2.0 * np.pi * dx)

    k1 = K_GB_at_dx(4.0e-7)
    k2 = K_GB_at_dx(1.0e-7)
    K_GB_rich = 2.0 * k2 - k1  # Eliminates O(sqrt(dx)) error term
    K_GB_exact = np.sqrt(np.pi * c) * coeff_sing
    K_GB_rel_err = abs(K_GB_rich - K_GB_exact) / K_GB_exact

    # 1d. Exact Spillover Theorem asymptotic limit as r_pc/a -> 0
    # Verify exact trig root c*(1 - cos(theta_eq - dtheta_bar)) = d_eff converges to
    # closed-form (sqrt(a_PZ) + sqrt(a_bar))^2 as theta_eq -> 0!
    d_test_m = 25.0e-6
    Ep_test = 200e3   # MPa
    sig_f_test = 2000.0  # MPa
    K_GBc_test = 1.0  # MPa sqrt(m)
    ZD_small = 1.0e-3  # MPa (very small r_pc/a ~ 1e-4 to test exact small-angle theorem)
    rpc_ratio = (np.pi / 8.0) * (Ep_test * ZD_small) / (sig_f_test**2)
    th_eq = np.arccos(1.0 / (1.0 + rpc_ratio))

    def f_spill(c_m):
        dth = K_GBc_test / (np.sqrt(np.pi * c_m) * (2.0 / np.pi) * sig_f_test)
        return c_m * (1.0 - np.cos(th_eq - dth)) - d_test_m

    a_PZ_m = d_test_m / rpc_ratio
    a_bar_m = (K_GBc_test**2) / (Ep_test * ZD_small)
    c_cf_m = (np.sqrt(a_PZ_m) + np.sqrt(a_bar_m))**2
    c_trig_m = brentq(f_spill, 0.5 * c_cf_m, 1.5 * c_cf_m)
    spill_asymp_rel_err = abs(c_trig_m - c_cf_m) / c_trig_m

    assert max_eq_err < 1e-8, f"BCS equilibrium error too large: {max_eq_err}"
    assert phi_rel_err < 1e-10, f"BCS phi error too large: {phi_rel_err}"
    assert K_GB_rel_err < 1e-5, f"BCS K_GB error too large: {K_GB_rel_err}"
    assert spill_asymp_rel_err < 1e-4, f"Spillover asymptotic error too large: {spill_asymp_rel_err}"

    return {
        "max_eq_err": max_eq_err,
        "phi_rel_err": phi_rel_err,
        "K_GB_rel_err": K_GB_rel_err,
        "spill_asymp_rel_err": spill_asymp_rel_err,
    }


# =============================================================================
# 2. DISLOCATION-MECHANICS SLIP-CHARACTER INDEX S_eff
# =============================================================================
def compute_slip_character(D_p_nm, gamma_APB_mJ, gamma_SF_mJ, E_MPa, T_C):
    """
    Compute slip-planarity index S_eff in (0, 1] from dislocation mechanics:
      1. Superdislocation pair line-tension Orowan crossover:
           F_APB = gamma_APB * D_p = 4*T_L = 2*G*b^2  =>  D_Or = 2*G*b^2 / gamma_APB
           Pi_shear = 1 / [1 + (D_p / D_Or)^2]
      2. Matrix Shockley partial dissociation width (Hirth & Lothe):
           w_SF / b = [(2 - nu) / (24*pi*(1 - nu))] * (G*b / gamma_SF)
           Pi_SFE = (w_SF/b) / (w_SF/b + 4)
      3. High-temperature thermally activated cross-slip/climb softening
         (centered at 0.65*T_m = 1040 K = 767 C, matching Lerch 1982 transition at 700-800 C):
           f_T = 1 / [1 + exp((T_K - 0.65*T_m) / 60 K)]
      4. Planarity index normalized to ideal athermal low-SFE planar shearing (Pi_SFE_ref = 0.83):
           S_eff = min(1, f_T * Pi_SFE * (0.15 + 0.85 * Pi_shear) / 0.83)
    """
    G_Pa = (E_MPa * 1e6) / (2.0 * (1.0 + NU_NI))
    g_APB = gamma_APB_mJ * 1e-3
    g_SF = gamma_SF_mJ * 1e-3

    D_Or_nm = (2.0 * G_Pa * B_NI**2 / g_APB) * 1e9
    Pi_shear = 1.0 / (1.0 + (D_p_nm / D_Or_nm)**2)

    w_SF_b = ((2.0 - NU_NI) / (24.0 * np.pi * (1.0 - NU_NI))) * (G_Pa * B_NI / g_SF)
    Pi_SFE = w_SF_b / (w_SF_b + 4.0)

    T_K = T_C + 273.15
    f_T = 1.0 / (1.0 + np.exp((T_K - 0.65 * T_MELT_NI) / 60.0))

    S_raw = f_T * Pi_SFE * (0.15 + 0.85 * Pi_shear)
    S_eff = min(1.0, S_raw / 0.83)
    return {
        "G_GPa": G_Pa * 1e-9,
        "D_Or_nm": D_Or_nm,
        "Pi_shear": Pi_shear,
        "w_SF_b": w_SF_b,
        "Pi_SFE": Pi_SFE,
        "f_T": f_T,
        "S_eff": S_eff,
    }


# =============================================================================
# 3. ELASTIC-PLASTIC CYCLIC DRIVING FORCE (GLINKA/NEUBER + NOTCH + WALKER/SWT)
# =============================================================================
def notch_k(x_mm, Kt, r_mm):
    """Creager-Paris / Lukas universal elastic notch stress decay."""
    if Kt <= 1.0 or r_mm is None or r_mm <= 0.0:
        return 1.0
    return 1.0 + (Kt - 1.0) / np.sqrt(1.0 + 4.5 * x_mm / r_mm)


def local_cyclic_response(dsig_nom, kx, E_MPa, Kp_MPa, np_exp, method="glinka"):
    """Local cyclic stress & elastic/plastic strain ranges via Masing + Glinka ESED (or Neuber)."""
    dsig_el = kx * dsig_nom
    if kx <= 1.0:
        dsig = dsig_nom
        dp = 2.0 * (dsig / (2.0 * Kp_MPa))**(1.0 / np_exp)
        return dsig, dsig / E_MPa, dp
    if method == "glinka":
        rhs = dsig_el**2 / (2.0 * E_MPa)
        def f(ds):
            dp = 2.0 * (ds / (2.0 * Kp_MPa))**(1.0 / np_exp)
            return ds**2 / (2.0 * E_MPa) + (ds * dp) / (1.0 + np_exp) - rhs
    elif method == "neuber":
        rhs = dsig_el**2 / E_MPa
        def f(ds):
            dp = 2.0 * (ds / (2.0 * Kp_MPa))**(1.0 / np_exp)
            return ds * (ds / E_MPa + dp) - rhs
    else:
        raise ValueError(f"Unknown notch method: {method}")
    dsig = brentq(f, 1e-6, dsig_el)
    dp = 2.0 * (dsig / (2.0 * Kp_MPa))**(1.0 / np_exp)
    return dsig, dsig / E_MPa, dp


def driving_force(a_um, dsig_nom, R, Kt, r_mm, E_MPa, sigma_cy, Kp_MPa, np_exp,
                  Y=0.68, lam_c=LAM_3D, use_ms=True, use_notch=True, use_pl=True,
                  notch_method="glinka"):
    """
    Evaluate closure-free elastic-plastic cyclic driving force Z_D(a), Delta J_eff(a),
    equivalent Delta K_eq(a), and BCS strip-yield cyclic plastic-zone ratio r_pc / a.
    """
    a_mm = a_um * 1e-3
    if use_notch and Kt > 1.0 and r_mm is not None:
        # 6-point Gauss-Chebyshev weight-function average over crack depth [0, a]
        n_gc = 6
        thetas = (np.arange(1, n_gc + 1) - 0.5) * (np.pi / (2.0 * n_gc))
        k_eff = float(np.mean([notch_k(a_mm * np.sin(th), Kt, r_mm) for th in thetas]))
    else:
        k_eff = Kt

    dsig, deps_el, deps_pl = local_cyclic_response(
        dsig_nom, k_eff, E_MPa, Kp_MPa, np_exp, method=notch_method
    )
    Ep = E_MPa / (1.0 - NU_NI**2)

    # Walker / SWT mean-stress coupling (gamma_W = 0.50, verified from Li et al. 2018 IN718: 0.494)
    # with smooth elastic-plastic mean-stress relaxation as deps_pl exceeds deps_el
    if use_ms:
        if R >= 0.0:
            M_R = 1.0 + (R / (1.0 - R)) * (deps_el / (deps_el + deps_pl))
        else:
            M_R = 1.0 / (1.0 - R)
    else:
        M_R = 1.0 if R >= 0.0 else 1.0 / (1.0 - R)

    geom_ratio = (Y / 0.68)**2
    ZD_el = np.pi * Y**2 * M_R * (dsig**2) / Ep
    ZD_pl = ((2.4 / np.sqrt(1.0 + 3.0 * np_exp)) * geom_ratio * dsig * deps_pl) if use_pl else 0.0
    ZD = ZD_el + ZD_pl

    dJ_eff = ZD * a_um                    # [MPa * um = J/m^2]
    dK_eq = np.sqrt(Ep * dJ_eff * 1e-6)   # [MPa sqrt(m)]

    # Exact BCS strip-yield cyclic plastic zone ratio r_pc / a
    alpha_bcs = np.pi / (8.0 * lam_c**2)
    rpc_over_a = alpha_bcs * (Ep * ZD) / (2.0 * sigma_cy)**2
    rpc_um = rpc_over_a * a_um

    return {
        "k_eff": k_eff,
        "dsig": dsig,
        "deps_el": deps_el,
        "deps_pl": deps_pl,
        "deps_tot": deps_el + deps_pl,
        "M_R": M_R,
        "ZD": ZD,
        "ZD_el": ZD_el,
        "ZD_pl": ZD_pl,
        "dJ_eff": dJ_eff,
        "dK_eq": dK_eq,
        "rpc_over_a": rpc_over_a,
        "rpc_um": rpc_um,
    }


def predict_onset(c, lam_c=LAM_3D, use_slip=True, use_ms=True, use_notch=True,
                  use_hp=True, use_pl=True, notch_method="glinka", d_override=None):
    """
    Zero-life-fit prediction of:
      - a_I   : Stage I / first-barrier unlocking depth
      - a_law : continuum small-crack growth law onset depth max(a_spill, a_th)
      - 2c_law: corresponding projected surface crack length (2/eta) * a_law
    """
    d_um = c["d"] if d_override is None else d_override
    E_MPa = c["E"]
    G_MPa = E_MPa / (2.0 * (1.0 + NU_NI))
    sigma_cy = c["cy_ratio"] * c["sy"]
    Kp = sigma_cy / (0.002 ** c["np_exp"])
    dsig_nom = c["smax"] * (1.0 - c["R"])
    Y = c.get("Y", 0.68)
    eta_asp = c.get("eta", 1.0)

    sc = compute_slip_character(c["Dp_nm"], c["gAPB"], c["gSF"], E_MPa, c["T"])
    S_eff = sc["S_eff"] if use_slip else 1.0

    res0 = driving_force(
        d_um, dsig_nom, c["R"], c["Kt"], c.get("r_mm", None),
        E_MPa, sigma_cy, Kp, c["np_exp"], Y=Y, lam_c=lam_c,
        use_ms=use_ms, use_notch=use_notch, use_pl=use_pl, notch_method=notch_method
    )
    # Dislocation cell/subgrain scale l_cell = 10 * G * b / tau_loc (wavy slip cutoff)
    tau_loc = max(50.0, res0["dsig"] / (2.0 * M_FCC))
    l_cell_um = 10.0 * (G_MPa * B_NI * 1e6) / tau_loc
    d_eff = S_eff * d_um + (1.0 - S_eff) * min(d_um, l_cell_um)

    # Hall-Petch slip-transfer toughness K_GBc = S_eff * k_y * sqrt(pi/2)
    ky = c["ky"] if use_hp else 0.0
    K_GBc = S_eff * ky * np.sqrt(np.pi / 2.0)

    sig_f_cyc = 2.0 * lam_c * sigma_cy

    def r_lock_at_c(c_um):
        res = driving_force(
            c_um, dsig_nom, c["R"], c["Kt"], c.get("r_mm", None),
            E_MPa, sigma_cy, Kp, c["np_exp"], Y=Y, lam_c=lam_c,
            use_ms=use_ms, use_notch=use_notch, use_pl=use_pl, notch_method=notch_method
        )
        n_eq = 1.0 / (1.0 + res["rpc_over_a"])
        theta_eq = np.arccos(n_eq)
        c_m = c_um * 1e-6
        dtheta_bar = K_GBc / (np.sqrt(np.pi * c_m) * (2.0 / np.pi) * sig_f_cyc)
        if dtheta_bar >= theta_eq:
            return 0.0, c_um
        a_star = c_um * np.cos(theta_eq - dtheta_bar)
        return c_um - a_star, a_star

    # Stage I first-barrier unlocking depth a_I
    _, a_I_raw = r_lock_at_c(d_eff)

    # Exact nonlinear BCS spillover condition: r_lock(c_spill) = d_eff
    def g_spill(c_um):
        rl, _ = r_lock_at_c(c_um)
        return rl - d_eff

    if g_spill(d_eff) >= 0.0:
        def g_pz(a_u):
            r = driving_force(
                a_u, dsig_nom, c["R"], c["Kt"], c.get("r_mm", None),
                E_MPa, sigma_cy, Kp, c["np_exp"], Y=Y, lam_c=lam_c,
                use_ms=use_ms, use_notch=use_notch, use_pl=use_pl, notch_method=notch_method
            )
            return r["rpc_um"] - d_eff
        a_spill = 0.5 if g_pz(0.5) >= 0.0 else brentq(g_pz, 0.5, d_eff)
    else:
        hi = max(10.0 * d_eff, 500.0)
        while g_spill(hi) < 0.0 and hi < 2e5:
            hi *= 2.0
        c_spill = brentq(g_spill, d_eff, hi) if g_spill(hi) >= 0.0 else hi
        a_spill = c_spill - d_eff

    # Intrinsic lattice dislocation-emission threshold Delta K_int,th = E(T)*sqrt(b)
    dJ_int_th = (1.0 - NU_NI**2) * E_MPa * B_NI * 1e6  # [MPa * um = J/m^2]

    def g_th(a_u):
        r = driving_force(
            a_u, dsig_nom, c["R"], c["Kt"], c.get("r_mm", None),
            E_MPa, sigma_cy, Kp, c["np_exp"], Y=Y, lam_c=lam_c,
            use_ms=use_ms, use_notch=use_notch, use_pl=use_pl, notch_method=notch_method
        )
        return r["dJ_eff"] - dJ_int_th

    a_th = 0.2 if g_th(0.2) >= 0.0 else brentq(g_th, 0.2, 5000.0)
    a_law = max(a_spill, a_th)

    res_law = driving_force(
        a_law, dsig_nom, c["R"], c["Kt"], c.get("r_mm", None),
        E_MPa, sigma_cy, Kp, c["np_exp"], Y=Y, lam_c=lam_c,
        use_ms=use_ms, use_notch=use_notch, use_pl=use_pl, notch_method=notch_method
    )
    Ep = E_MPa / (1.0 - NU_NI**2)
    a_PZ_cf = d_eff / res_law["rpc_over_a"]
    a_bar_cf = (K_GBc**2 / (Ep * res_law["ZD"])) * 1e6 if K_GBc > 0 else 0.0
    a_spill_cf = (np.sqrt(a_PZ_cf) + np.sqrt(a_bar_cf))**2 - d_eff

    return {
        "S_eff": S_eff,
        "D_Or": sc["D_Or_nm"],
        "d_eff": d_eff,
        "l_cell": l_cell_um,
        "K_GBc": K_GBc,
        "a_I": min(a_I_raw, a_law),
        "a_spill": a_spill,
        "a_spill_cf": max(a_spill_cf, 0.0),
        "a_th": a_th,
        "a_law": a_law,
        "2c_law": (2.0 / eta_asp) * a_law,
        "2c_I": (2.0 / eta_asp) * min(a_I_raw, a_law),
        "a_PZ_um": a_PZ_cf,
        "a_bar_um": a_bar_cf,
        "dK_eq": res_law["dK_eq"],
        "deps_tot": res_law["deps_tot"],
        "deps_pl": res_law["deps_pl"],
        "M_R": res_law["M_R"],
    }


# =============================================================================
# 4. PUBLISHED BENCHMARK DATASETS (ALL FROM DIRECTLY OPENED SOURCES)
# =============================================================================
# Group A: 11 Hot-Section MSC -> Continuum Small-Crack Growth-Law Benchmarks
MSC_BENCHMARKS = [
    # Zhu et al. (2019), JMST 35, 1607-1617 + Liu et al. (2019), Metals 9, 255
    # GH4169 gamma'' oblate discs (~25 x 7 nm -> volume-eq sphere D_eq = (25^2 * 7)^(1/3) = 16.4 nm)
    dict(name="GH4169-HT1 650C", d=12.0, T=650, E=182e3, sy=1024.4, cy_ratio=0.90, np_exp=0.1483,
         Kt=2.77, r_mm=3.0, smax=550.0, R=0.10, ky=1.32, Dp_nm=16.4, gAPB=250.0, gSF=25.0,
         f_Hz=0.5, obs_2c=(100.0, 120.0), obs_a=(50.0, 60.0)),
    dict(name="GH4169-HT2 650C", d=48.0, T=650, E=182e3, sy=833.8, cy_ratio=0.90, np_exp=0.1483,
         Kt=2.77, r_mm=3.0, smax=550.0, R=0.10, ky=0.67, Dp_nm=16.4, gAPB=250.0, gSF=25.0,
         f_Hz=0.5, obs_2c=(480.0, 500.0), obs_a=(240.0, 250.0)),
    dict(name="GH4169-HT3 650C", d=83.0, T=650, E=182e3, sy=810.6, cy_ratio=0.90, np_exp=0.1483,
         Kt=2.77, r_mm=3.0, smax=550.0, R=0.10, ky=0.67, Dp_nm=16.4, gAPB=250.0, gSF=25.0,
         f_Hz=0.5, obs_2c=(800.0, 860.0), obs_a=(400.0, 430.0)),
    # Zhao, Hu & Guo (2025b), Metals 15, 933 (FGH96 / Rene 88DT at 500 C, EBSD d=21 um, 10 Hz)
    dict(name="FGH96-G2 500C 700", d=21.0, T=500, E=192e3, sy=1140.0, cy_ratio=0.95, np_exp=0.15,
         Kt=2.85, r_mm=2.0, smax=700.0, R=0.05, ky=0.80, Dp_nm=20.0, gAPB=180.0, gSF=25.0,
         f_Hz=10.0, obs_2c=(120.0, 170.0), obs_a=(60.0, 85.0)),
    dict(name="FGH96-G3 500C 600", d=21.0, T=500, E=192e3, sy=1140.0, cy_ratio=0.95, np_exp=0.15,
         Kt=2.85, r_mm=2.0, smax=600.0, R=0.05, ky=0.80, Dp_nm=20.0, gAPB=180.0, gSF=25.0,
         f_Hz=10.0, obs_2c=(150.0, 180.0), obs_a=(75.0, 90.0)),
    dict(name="FGH96-B1 500C 700", d=21.0, T=500, E=192e3, sy=1140.0, cy_ratio=0.95, np_exp=0.15,
         Kt=2.45, r_mm=4.8, smax=700.0, R=0.05, ky=0.80, Dp_nm=20.0, gAPB=180.0, gSF=25.0,
         f_Hz=10.0, obs_2c=(130.0, 180.0), obs_a=(65.0, 90.0)),
    dict(name="FGH96-B5 500C 500", d=21.0, T=500, E=192e3, sy=1140.0, cy_ratio=0.95, np_exp=0.15,
         Kt=2.45, r_mm=4.8, smax=500.0, R=0.05, ky=0.80, Dp_nm=20.0, gAPB=180.0, gSF=25.0,
         f_Hz=10.0, obs_2c=(150.0, 200.0), obs_a=(75.0, 100.0)),
    # Zhao, Hu & Guo (2025a), Metals 15, 384 + Song et al. (2024), Metals 14, 830 (FGH4099, 10 Hz)
    dict(name="FGH4099-A2 500C", d=25.0, T=500, E=198e3, sy=1129.0, cy_ratio=0.95, np_exp=0.15,
         Kt=2.50, r_mm=1.0, smax=1000.0, R=0.50, ky=0.80, Dp_nm=20.0, gAPB=180.0, gSF=22.0,
         f_Hz=10.0, obs_2c=(230.0, 280.0), obs_a=(115.0, 140.0)),
    dict(name="FGH4099-B2 700C", d=25.0, T=700, E=161e3, sy=1106.0, cy_ratio=0.95, np_exp=0.15,
         Kt=2.50, r_mm=1.0, smax=600.0, R=0.05, ky=0.80, Dp_nm=20.0, gAPB=180.0, gSF=22.0,
         f_Hz=10.0, obs_2c=(350.0, 450.0), obs_a=(175.0, 225.0)),
    dict(name="FGH4099-B4 700C", d=25.0, T=700, E=161e3, sy=1106.0, cy_ratio=0.95, np_exp=0.15,
         Kt=2.50, r_mm=1.0, smax=900.0, R=0.50, ky=0.80, Dp_nm=20.0, gAPB=180.0, gSF=22.0,
         f_Hz=10.0, obs_2c=(200.0, 280.0), obs_a=(100.0, 140.0)),
    # Brogdon & Rosenberger (2008), Superalloys 2008 + Lerch (1982) Waspaloy gAPB = 56 mJ/m^2
    dict(name="Wasp538 Conv", d=17.8, T=538, E=179.4e3, sy=807.8, cy_ratio=0.95, np_exp=0.15,
         Kt=1.0, r_mm=None, smax=955.0, R=0.05, ky=0.75, Dp_nm=30.0, gAPB=56.0, gSF=28.0,
         f_Hz=1.0, obs_2c=(100.0, 220.0), obs_a=(50.0, 110.0)),
]

# Group B: 6 Stage I Facet / First-Barrier Escape / Slip-Character / Strain-Range Benchmarks
STAGE1_BENCHMARKS = [
    # Caton et al. (2004) / Miao et al. (2008), Rene 88DT at 593 C (internal penny facet Y=2/pi=0.637)
    dict(name="R88DT 593C CNA", d=26.0, T=593, E=176e3, sy=985.0, cy_ratio=0.95, np_exp=0.15,
         Kt=1.0, r_mm=None, smax=1000.0, R=0.05, ky=0.80, Y=0.637, Dp_nm=15.0, gAPB=180.0, gSF=25.0,
         obs_a=(25.0, 50.0)),
    # Li, Ashbaugh & Rosenberger (2004), IN100 at 538 C ({001} microtexture facet cluster)
    dict(name="IN100 538C facet", d=30.0, T=538, E=185e3, sy=910.0, cy_ratio=0.95, np_exp=0.15,
         Kt=1.0, r_mm=None, smax=1070.0, R=0.05, ky=0.80, Dp_nm=30.0, gAPB=180.0, gSF=25.0,
         obs_a=(50.0, 75.0)),
    # Boabaid (1994), Waspaloy RT (51 cracks, first barrier d_1=47 um, aspect eta=0.8)
    dict(name="Wasp-RT Boabaid", d=59.0, T=25, E=215e3, sy=880.0, cy_ratio=0.95, np_exp=0.15,
         Kt=1.0, r_mm=None, smax=880.0, R=0.10, ky=0.75, eta=0.8, Dp_nm=30.0, gAPB=56.0, gSF=28.0,
         obs_a=(47.0, 100.0)),
    # Lerch (1982), NASA CR-165497, Waspaloy 500 C: CG planar low/high strain vs FG wavy Orowan
    dict(name="Wasp-CG 500C lo", d=125.0, T=500, E=186e3, sy=700.0, cy_ratio=0.95, np_exp=0.15,
         Kt=1.0, r_mm=None, smax=650.0, R=-1.0, ky=0.75, Dp_nm=6.5, gAPB=56.0, gSF=28.0,
         obs_a=(80.0, 150.0)),
    dict(name="Wasp-CG 500C hi", d=125.0, T=500, E=186e3, sy=700.0, cy_ratio=0.95, np_exp=0.15,
         Kt=1.0, r_mm=None, smax=950.0, R=-1.0, ky=0.75, Dp_nm=6.5, gAPB=56.0, gSF=28.0,
         obs_a=(5.0, 25.0)),
    dict(name="Wasp-FG wavy 500C", d=16.0, T=500, E=186e3, sy=750.0, cy_ratio=0.95, np_exp=0.19,
         Kt=1.0, r_mm=None, smax=700.0, R=-1.0, ky=0.75, Dp_nm=200.0, gAPB=56.0, gSF=28.0,
         obs_a=(1.0, 10.0)),
]


def run_all_verifications():
    print("=" * 108)
    print("PC-008661 VERIFICATION SUITE: INITIAL FATIGUE-CRACK SIZE FOR HOT-SECTION NI-BASE SUPERALLOYS")
    print("=" * 108)

    # -------------------------------------------------------------------------
    # SECTION 1: EXACT BCS / MUSKHELISHVILI & SPILLOVER IDENTITIES
    # -------------------------------------------------------------------------
    id_res = verify_bcs_and_spillover_identities()
    print("\n[1] EXACT BLOCKED-BCS & SPILLOVER THEOREM IDENTITIES")
    print(f"    Cauchy PV equilibrium residual  : {id_res['max_eq_err']:.2e} MPa  (< 1e-8 PASS)")
    print(f"    Closed-form phi(a;c) rel. err   : {id_res['phi_rel_err']:.2e}      (< 1e-10 PASS)")
    print(f"    Barrier K_GB Richardson rel. err: {id_res['K_GB_rel_err']:.2e}      (< 1e-5 PASS)")
    print(f"    Spillover asymp. limit rel. err : {id_res['spill_asymp_rel_err']:.2e}      (< 1e-4 PASS)")

    # Verify Walker exponent gamma_W = 0.50 directly from Li et al. (2018) Inconel 718 RT threshold data:
    # Delta K_th(R=0.1) = 10.2 MPa sqrt(m), Delta K_th(R=0.7) = 5.85 MPa sqrt(m) -> (1-0.7)/(1-0.1) = 1/3
    gamma_W_obs = 1.0 - math.log(5.85 / 10.2) / math.log((1.0 - 0.7) / (1.0 - 0.1))
    assert abs(gamma_W_obs - 0.50) < 0.02
    print(f"    Li et al. (2018) IN718 Walker gamma_W = {gamma_W_obs:.3f} (SWT value 0.500 PASS)")

    # -------------------------------------------------------------------------
    # SECTION 2: CHAN (2003) 5-ORDER-OF-MAGNITUDE DISCREPANCY AUDIT
    # -------------------------------------------------------------------------
    # From Donges et al. (2015) Eqs. (1)-(2) equating Tanaka-Mura & Chan (2003), lambda = 0.005:
    #   c_Chan = lambda * (d / h)^2 * (gamma_s / G)   (typical slip-band width h ~ 0.01*d to 0.05*d;
    #   use h = 0.02*d => (d/h)^2 = 2500, and also check h = 0.5 um fixed PSB width)
    print("\n[2] CHAN (2003) SURFACE-ENERGY DISCREPANCY AUDIT (lambda=0.005, gamma_s=2.0 J/m^2, h=0.02*d)")
    print(f"    {'Alloy (T)':22s} | {'G(GPa)':>6s} | {'gs/G(nm)':>8s} | {'c_Chan(nm)':>10s} | "
          f"{'a_law(um)':>9s} | {'a_law/c_Ch':>10s} | {'W_fit(kJ/m2)':>12s}")
    print("    " + "-" * 94)
    chan_indices = [0, 1, 2, 3, 7, 8, 10]
    for idx in chan_indices:
        c = MSC_BENCHMARKS[idx]
        p = predict_onset(c, lam_c=LAM_3D)
        G_Pa = (c["E"] * 1e6) / (2.0 * (1.0 + NU_NI))
        gs_over_G_nm = (GAMMA_S / G_Pa) * 1e9
        lam_chan = 0.005
        d_over_h = 50.0  # h = 0.02 * d (representative PSB width)
        c_chan_nm = lam_chan * (d_over_h**2) * gs_over_G_nm
        ratio = (p["a_law"] * 1e3) / c_chan_nm
        W_fit_kJ = GAMMA_S * ratio * 1e-3
        assert 1e4 < ratio < 1e6, f"Expected ~10^5 discrepancy, got {ratio}"
        print(f"    {c['name']:22s} | {G_Pa*1e-9:6.1f} | {gs_over_G_nm:8.4f} | {c_chan_nm:10.3f} | "
              f"{p['a_law']:9.1f} | {ratio:10.1e} | {W_fit_kJ:12.1f}")

    # -------------------------------------------------------------------------
    # SECTION 3: DISLOCATION-MECHANICS SLIP-CHARACTER INDEX TABLE
    # -------------------------------------------------------------------------
    print("\n[3] DISLOCATION-MECHANICS SLIP-CHARACTER INDEX (D_Or = 2*G*b^2 / gamma_APB)")
    print(f"    {'Microstructure':36s} | {'D_p(nm)':>7s} | {'D_Or(nm)':>8s} | {'Pi_sh':>5s} | "
          f"{'w_SF/b':>6s} | {'f_T':>4s} | {'S_eff':>5s}")
    print("    " + "-" * 88)
    sc_cases = [
        ("Waspaloy CG planar (Lerch 500C)",   6.5,  56.0, 28.0, 186e3, 500),
        ("Waspaloy FG wavy (Lerch 500C)",   200.0,  56.0, 28.0, 186e3, 500),
        ("Waspaloy Conv (Brogdon 538C)",     30.0,  56.0, 28.0, 179.4e3, 538),
        ("GH4169 g'' disc D_eq (650C)",      16.4, 250.0, 25.0, 182e3, 650),
        ("FGH96 tert g' (500C)",             20.0, 180.0, 25.0, 192e3, 500),
        ("FGH4099 tert g' (500C)",           20.0, 180.0, 22.0, 198e3, 500),
        ("FGH4099 tert g' (700C)",           20.0, 180.0, 22.0, 161e3, 700),
        ("Rene 88DT tert g' (593C)",         15.0, 180.0, 25.0, 176e3, 593),
        ("IN100 tert g' (538C)",             30.0, 180.0, 25.0, 185e3, 538),
        ("Wavy high-SFE FCC ref (500C)",    500.0, 100.0, 80.0, 180e3, 500),
    ]
    sc_map = {}
    for label, Dp, gAPB, gSF, E, T in sc_cases:
        sc = compute_slip_character(Dp, gAPB, gSF, E, T)
        sc_map[label] = sc["S_eff"]
        print(f"    {label:36s} | {Dp:7.1f} | {sc['D_Or_nm']:8.1f} | {sc['Pi_shear']:5.2f} | "
              f"{sc['w_SF_b']:6.1f} | {sc['f_T']:4.2f} | {sc['S_eff']:5.2f}")
    assert sc_map["Waspaloy CG planar (Lerch 500C)"] > 0.95
    assert sc_map["Waspaloy FG wavy (Lerch 500C)"] < 0.55
    assert sc_map["Wavy high-SFE FCC ref (500C)"] < 0.20

    # -------------------------------------------------------------------------
    # SECTION 4: GROUP A — 11 HOT-SECTION MSC -> CONTINUUM BENCHMARKS
    # -------------------------------------------------------------------------
    print("\n[4] GROUP A: 11 HOT-SECTION MSC -> CONTINUUM BENCHMARKS (ZERO FITTED PARAMETERS, lam_3D=1.366)")
    print(f"    {'Benchmark':18s} | {'d':>4s} {'S_ef':>4s} {'d_ef':>5s} | {'a_PZ':>5s} {'a_br':>4s} {'a_th':>4s} | "
          f"{'a_law':>5s} {'obs_a':>8s} | {'2c_law':>6s} {'obs_2c':>8s} | {'p/o':>5s} | {'[1.0, 1.73]':>11s}")
    print("    " + "-" * 106)
    lerrs = []
    cf_diffs = []
    for c in MSC_BENCHMARKS:
        p = predict_onset(c, lam_c=LAM_3D)
        p_lo = predict_onset(c, lam_c=1.0)
        p_hi = predict_onset(c, lam_c=math.sqrt(3.0))
        obs_mid = math.sqrt(c["obs_a"][0] * c["obs_a"][1])
        rat = p["a_law"] / obs_mid
        lerrs.append(abs(math.log10(rat)))
        cf_diffs.append(abs(p["a_spill_cf"] - p["a_spill"]) / p["a_spill"])
        oa = f"{c['obs_a'][0]:.0f}-{c['obs_a'][1]:.0f}"
        o2c = f"{c['obs_2c'][0]:.0f}-{c['obs_2c'][1]:.0f}"
        br = f"{p_lo['2c_law']:.0f}-{p_hi['2c_law']:.0f}"
        print(f"    {c['name']:18s} | {c['d']:4.1f} {p['S_eff']:4.2f} {p['d_eff']:5.1f} | "
              f"{p['a_PZ_um']:5.1f} {p['a_bar_um']:4.1f} {p['a_th']:4.1f} | "
              f"{p['a_law']:5.1f} {oa:>8s} | {p['2c_law']:6.0f} {o2c:>8s} | {rat:5.2f} | {br:>11s}")
    gmfe = 10.0 ** float(np.mean(lerrs))
    max_fac = 10.0 ** float(np.max(lerrs))
    n_w2 = sum(1 for e in lerrs if 10.0**e <= 2.0)
    n_w15 = sum(1 for e in lerrs if 10.0**e <= 1.5)
    print(f"    SUMMARY: GMFE = {gmfe:.2f}x | max factor = {max_fac:.2f}x | "
          f"within 2x: {n_w2}/11 | within 1.5x: {n_w15}/11 | "
          f"closed-form vs trig mean diff = {100*np.mean(cf_diffs):.1f}%")
    assert gmfe < 1.60 and n_w2 >= 9

    # -------------------------------------------------------------------------
    # SECTION 5: GROUP B — STAGE I / SLIP-CHARACTER / STRAIN-RANGE + RT STEEL
    # -------------------------------------------------------------------------
    print("\n[5] GROUP B: 6 STAGE I / SLIP-CHARACTER / STRAIN-RANGE BENCHMARKS (lam_c = 1.0)")
    print(f"    {'Benchmark':18s} | {'d':>5s} {'S_ef':>4s} {'d_ef':>5s} | {'deps_p':>7s} | "
          f"{'a_I':>5s} {'a_law':>5s} | {'obs_a':>7s} | {'a_I/obs':>7s}")
    print("    " + "-" * 82)
    b_res = {}
    for c in STAGE1_BENCHMARKS:
        p = predict_onset(c, lam_c=1.0)
        b_res[c["name"]] = p
        obs_mid = math.sqrt(c["obs_a"][0] * c["obs_a"][1])
        oa = f"{c['obs_a'][0]:.0f}-{c['obs_a'][1]:.0f}"
        print(f"    {c['name']:18s} | {c['d']:5.1f} {p['S_eff']:4.2f} {p['d_eff']:5.1f} | "
              f"{100*p['deps_pl']:6.2f}% | {p['a_I']:5.1f} {p['a_law']:5.1f} | {oa:>7s} | {p['a_I']/obs_mid:7.2f}")
    # Verify Lerch (1982) qualitative & quantitative trends:
    assert b_res["Wasp-CG 500C lo"]["a_I"] > 3.0 * b_res["Wasp-CG 500C hi"]["a_I"]
    assert b_res["Wasp-CG 500C lo"]["a_I"] > 10.0 * b_res["Wasp-FG wavy 500C"]["a_I"]

    # Cross-check against settled RT ferritic steel point (Tanaka & Akiniwa 2024: d=4 um, a_1=22 um = 5.5 d)
    c_steel = dict(name="Ferritic steel RT", d=4.0, T=25, E=206e3, sy=400.0, cy_ratio=0.90, np_exp=0.15,
                   Kt=1.0, r_mm=None, smax=260.0, R=-1.0, ky=0.60, Dp_nm=1.0, gAPB=100.0, gSF=25.0)
    p_st = predict_onset(c_steel, lam_c=1.0, use_slip=False)
    print(f"    Cross-check Tanaka & Akiniwa (2024) RT ferritic steel (d=4 um, obs a_1=22 um): "
          f"a_spill={p_st['a_spill']:.1f} um ({p_st['a_spill']/4.0:.1f}d), a_th={p_st['a_th']:.1f} um")
    assert 15.0 <= p_st["a_spill"] <= 40.0

    # -------------------------------------------------------------------------
    # SECTION 6: DIRECT da/dN(a) CONVERGENCE ON GH4169 650 C (ZHU ET AL. 2019)
    # -------------------------------------------------------------------------
    print("\n[6] DIRECT da/dN(a) CONVERGENCE ON GH4169 650 C (ZHU ET AL. 2019 CT LAW + BLOCKED-BCS DIP)")
    # Zhu et al. (2019) Fig. 17 long-crack CT curve at 650 C, R=0.1:
    #   dc/dN = 5.30e-11 * (Delta_K)^2.69  [m/cyc, Delta_K in MPa sqrt(m)]
    # Converted to closure-free small-crack Delta_CTOD_eff law with ZERO extra fitting:
    #   d(2c)/dN = 2 * C_CT * (Delta_K_eq)^2.69, m_SC = 2.69/2 = 1.345.
    C_CT = 5.30e-11
    m_CT = 2.69
    m_SC = m_CT / 2.0

    zhu_pts = {
        "GH4169-HT1 650C": [
            (30.0, 1.7e-8, "MSC"), (77.0, 1.0e-10, "GB arrest"),
            (110.0, 5.2e-8, "~10d trans"), (200.0, 3.8e-7, "continuum"),
            (730.0, 9.0e-7, "continuum"), (1300.0, 2.5e-6, "continuum"),
        ],
        "GH4169-HT2 650C": [
            (77.0, 2.8e-9, "GB dip F16b"), (150.0, 1.0e-7, "MSC plateau"),
            (250.0, 4.0e-8, "GB dip"), (480.0, 2.5e-7, "~10d trans"),
            (700.0, 1.0e-6, "continuum"), (1200.0, 3.5e-6, "continuum"),
        ],
        "GH4169-HT3 650C": [
            (120.0, 1.5e-8, "GB dip"), (350.0, 1.5e-8, "GB dip"),
            (550.0, 1.5e-7, "MSC"), (830.0, 1.5e-6, "~10d trans"),
            (1200.0, 3.5e-6, "continuum"),
        ],
    }

    cont_lerrs = []
    for c in MSC_BENCHMARKS[:3]:
        p = predict_onset(c, lam_c=LAM_3D)
        sigma_cy = c["cy_ratio"] * c["sy"]
        Kp = sigma_cy / (0.002 ** c["np_exp"])
        dsig_nom = c["smax"] * (1.0 - c["R"])
        sig_f = 2.0 * LAM_3D * sigma_cy
        # Exact critical slip-transfer factor chi_arr = K_GBc / K_GB_max(c_1) below which
        # a mismatched GB/twin completely blocks the slip band (phi_blk -> 0 as a -> c_1):
        ck1 = p["d_eff"]
        res1 = driving_force(ck1, dsig_nom, c["R"], c["Kt"], c["r_mm"],
                             c["E"], sigma_cy, Kp, c["np_exp"], lam_c=LAM_3D)
        th1 = np.arccos(1.0 / (1.0 + res1["rpc_over_a"]))
        K_GB_max1 = np.sqrt(np.pi * ck1 * 1e-6) * (2.0 / np.pi) * sig_f * th1
        chi_arr1 = p["K_GBc"] / K_GB_max1

        print(f"    [{c['name']}] pred 2c_law={p['2c_law']:.0f} um (obs {c['obs_2c'][0]:.0f}-{c['obs_2c'][1]:.0f} um) | "
              f"grain-1 arrest chi_arr = {chi_arr1:.3f} | front grains pi*a_law/d_eff = {np.pi*p['a_law']/p['d_eff']:.1f}")
        for two_c, exp_r, note in zhu_pts[c["name"]]:
            res = driving_force(two_c / 2.0, dsig_nom, c["R"], c["Kt"], c["r_mm"],
                                c["E"], sigma_cy, Kp, c["np_exp"], lam_c=LAM_3D)
            cont_r = 2.0 * C_CT * (res["dK_eq"] ** m_CT)
            if two_c >= p["2c_law"]:
                cont_lerrs.append(abs(math.log10(cont_r / exp_r)))
            regime = "CONTINUUM" if two_c >= p["2c_law"] else "MSC (<2c_law)"
            print(f"      2c={two_c:6.0f} um ({regime:13s}): cont={cont_r:9.2e} | exp={exp_r:9.2e} | ratio={cont_r/exp_r:5.2f} [{note}]")
    cont_gmfe = 10.0 ** float(np.mean(cont_lerrs))
    print(f"    Continuum regime (2c >= 2c_law) direct da/dN GMFE = {cont_gmfe:.2f}x (ZERO fitted parameters!)")
    assert cont_gmfe < 2.0

    # -------------------------------------------------------------------------
    # SECTION 7: ABLATION, SENSITIVITY, PARAMETRIC SCALING & HIGH-T VALIDITY
    # -------------------------------------------------------------------------
    print("\n[7] SYSTEMATIC ABLATION & SENSITIVITY STUDY (GROUP A, 11 HOT-SECTION BENCHMARKS)")
    def eval_suite(label, **kwargs):
        errs = []
        for c in MSC_BENCHMARKS:
            p = predict_onset(c, **kwargs)
            obs_mid = math.sqrt(c["obs_a"][0] * c["obs_a"][1])
            errs.append(abs(math.log10(p["a_law"] / obs_mid)))
        g = 10.0 ** float(np.mean(errs))
        mx = 10.0 ** float(np.max(errs))
        w2 = sum(1 for e in errs if 10.0**e <= 2.0)
        w15 = sum(1 for e in errs if 10.0**e <= 1.5)
        print(f"    {label:44s} | GMFE={g:4.2f}x | max={mx:4.2f}x | <=2x:{w2:2d}/11 | <=1.5x:{w15:2d}/11")
        return g

    g_full = eval_suite("Full model (3D constraint lam_3D=1.366)", lam_c=LAM_3D)
    eval_suite("Surface plane-stress limit (lam_c=1.000)", lam_c=1.0)
    eval_suite("Plane-strain upper bound (lam_c=1.732)", lam_c=math.sqrt(3.0))
    eval_suite("Neuber notch rule (vs Glinka ESED)", lam_c=LAM_3D, notch_method="neuber")
    eval_suite("Ablation: no Hall-Petch barrier (k_y=0)", lam_c=LAM_3D, use_hp=False)
    g_noslip = eval_suite("Ablation: no slip character (S_eff=1)", lam_c=LAM_3D, use_slip=False)
    eval_suite("Ablation: no cyclic plasticity (Z_D,pl=0)", lam_c=LAM_3D, use_pl=False)
    g_noms = eval_suite("Ablation: no mean-stress coupling (M_R=1)", lam_c=LAM_3D, use_ms=False)
    eval_suite("Ablation: no notch gradient decay (k=Kt)", lam_c=LAM_3D, use_notch=False)
    assert g_full < g_noslip and g_full < g_noms

    print("\n    FGH4099 unreported-grain-size sensitivity (ASTM 7-8 -> d in [20, 32] um):")
    for c in MSC_BENCHMARKS[7:10]:
        p20 = predict_onset(c, lam_c=LAM_3D, d_override=20.0)
        p25 = predict_onset(c, lam_c=LAM_3D, d_override=25.0)
        p32 = predict_onset(c, lam_c=LAM_3D, d_override=32.0)
        print(f"      {c['name']:18s}: 2c_law = {p20['2c_law']:.0f} (d=20), {p25['2c_law']:.0f} (d=25), "
              f"{p32['2c_law']:.0f} (d=32) um | obs = {c['obs_2c'][0]:.0f}-{c['obs_2c'][1]:.0f} um")

    print("\n    Parametric scaling check (smooth GH4169-like alloy, d=50 um, R=0.05):")
    base = dict(name="ref", d=50.0, T=650, E=182e3, sy=834.0, cy_ratio=0.90, np_exp=0.1483,
                Kt=1.0, r_mm=None, smax=800.0, R=0.05, ky=0.67, Dp_nm=16.4, gAPB=250.0, gSF=25.0)
    p_d20 = predict_onset(base, d_override=20.0)
    p_d80 = predict_onset(base, d_override=80.0)
    p_s650 = predict_onset({**base, "smax": 650.0})
    p_s950 = predict_onset({**base, "smax": 950.0})
    p_wavy = predict_onset({**base, "Dp_nm": 150.0})
    p_T500 = predict_onset({**base, "T": 500, "E": 195e3, "sy": 890.0})
    p_T750 = predict_onset({**base, "T": 750, "E": 170e3, "sy": 740.0})
    print(f"      Grain size (d=20 -> 80 um)        : a_law = {p_d20['a_law']:.1f} -> {p_d80['a_law']:.1f} um")
    print(f"      Stress/strain (650 -> 950 MPa)    : a_law = {p_s650['a_law']:.1f} -> {p_s950['a_law']:.1f} um")
    print(f"      Slip character (planar -> Orowan) : a_law = {predict_onset(base)['a_law']:.1f} -> {p_wavy['a_law']:.1f} um")
    print(f"      Temperature (500 -> 750 C)        : a_law = {p_T500['a_law']:.1f} -> {p_T750['a_law']:.1f} um")
    assert p_d80["a_law"] > 2.5 * p_d20["a_law"]
    assert p_s650["a_law"] > 2.0 * p_s950["a_law"]
    assert predict_onset(base)["a_law"] > 2.0 * p_wavy["a_law"]
    assert p_T500["a_law"] > 1.5 * p_T750["a_law"]

    print("\n    High-T cycle-dependent vs oxidation/dwell regime check (Ghonem 1991; Telesman 2017):")
    for c in MSC_BENCHMARKS:
        p = predict_onset(c, lam_c=LAM_3D)
        # Ghonem & Zheng (1991): f_c ~ 0.1 Hz at 650 C for Alloy 718 transgranular->intergranular crossover
        # Telesman et al. (2017): Cr2O3 tip-passivation anomaly for T >= 700 C when f <= 0.33 Hz and da/dN < 4e-8 m/cyc
        f_ok = c["f_Hz"] > 0.1
        ox_flag = "OK (cycle-dom)" if (f_ok and (c["T"] < 700 or c["f_Hz"] >= 1.0)) else "CAUTION (ox/dwell)"
        assert f_ok
    print("      All 11 Group A benchmarks satisfy f > f_c(650 C) = 0.1 Hz and high-f cycle-dominated regime (PASS).")
    print("\nALL VERIFICATION CHECKS PASSED (EXIT 0).")


if __name__ == "__main__":
    run_all_verifications()
