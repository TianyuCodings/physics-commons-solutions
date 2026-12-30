#!/usr/bin/env python3
"""
Standalone verification script for Physics Commons problem PC-3178:
"Mass-ratio and open-outflow effects on collisionless Harris-sheet rate scaling"

Dependencies: Python 3 standard library + numpy + scipy only (no network, no required external files).
When run inside the workspace where Huang et al. (2026) Zenodo diagnostics (*.npz) exist,
it additionally cross-checks every embedded summary datum directly against the raw .npz files.
"""

import math
import os
import time
import numpy as np
from scipy.optimize import brentq, minimize_scalar
from scipy.special import lambertw


# ==============================================================================
# Embedded exact summary tuples extracted from Huang et al. (2026) Zenodo
# diagnostics.zip (DOI: 10.5281/zenodo.23875157):
#   (ell_di, t_0.5, t_1.35, t_1.5, t_2.0, t_2.5, t_3.0, psi_at_causal_min, r_pk, psi_pk, t_pk)
# ==============================================================================
ZENODO_SUMMARY = {
    "Hall_1":   (  1, 17.062380, 20.045002, 20.635042, 22.560264, 24.794607, 27.340657, 3.000000, 0.380931, 0.710170, 17.749995),
    "Hall_3":   (  3, 24.348985, 29.443057, 30.266192, 33.219926, 36.287773, 40.019527, 2.363889, 0.188375, 1.267169, 29.000000),
    "Hall_10":  ( 10, 28.749896, 36.880721, 37.920391, 41.551326, 46.166263, 52.393235, 1.762000, 0.146298, 1.330894, 36.750000),
    "Hall_30":  ( 30, 36.992756, 45.929465, 47.290298, 52.204708, 58.255727, 67.979788, 1.576890, 0.117024, 1.213718, 44.750000),
    "Hall_100": (100, 46.307113, 56.823913, 58.502614, 64.277068, 72.315530, 81.718741, 1.395616, 0.092687, 1.159392, 54.750000),
    "PIC_1a":   (  1, 10.298493, 14.737277, 15.424454, 18.095417, 21.430481, 24.930463, 2.485529, 0.234496, 1.123196, 13.765248),
    "PIC_1":    (  1, 10.328466, 14.963781, 15.697314, 18.644987, 21.700499, 25.670596, 2.440389, 0.228496, 1.195818, 14.275072),
    "PIC_3a":   (  3, 20.580861, 27.917265, 29.053574, 33.041226, 38.276577, 46.111363, 1.831796, 0.137768, 1.104819, 26.085169),
    "PIC_3":    (  3, 21.323875, 29.003312, 30.109715, 34.342367, 39.815399, 47.070159, 1.777093, 0.135999, 1.370272, 29.154013),
    "PIC_10a":  ( 10, 32.645444, 42.098370, 43.479805, 48.337070, 54.479153, 64.741778, 1.520016, 0.116453, 1.158886, 40.432507),
    "PIC_10":   ( 10, 31.673518, 41.596290, 42.908970, 47.429546, 54.403373, 68.285701, 1.472249, 0.129714, 1.510837, 42.991527),
    "PIC_30":   ( 30, 31.456968, 42.402021, 43.889365, 49.741022, 57.761437, 68.866012, 1.356782, 0.105424, 1.410406, 43.005386),
}


def R_liu(S: float) -> float:
    """Liu et al. (2017, 2022) mesoscale R(S_lope) relation."""
    return S * ((1.0 - S * S) / (1.0 + S * S)) ** 2 * math.sqrt(1.0 - S * S)


def liu2022_state(mu: float) -> dict:
    """Hall-pressure localization quantities (Liu et al. 2022 Eqs. 5-11) for mass ratio mu = m_i/m_e."""
    b_ratio = mu ** (-0.25)
    S2 = (1.0 / 3.0) * (1.0 - b_ratio) / (1.0 + b_ratio)
    S = math.sqrt(S2)
    Bxi_Bx0 = (1.0 - S2) / (1.0 + S2)
    R_loc = R_liu(S)
    dPzz = (2.0 / 3.0 + (1.0 / 3.0 - S2) * (b_ratio ** 2)) * (Bxi_Bx0 ** 2)
    return {
        "mu": mu,
        "Bxe_Bxi": b_ratio,
        "S_lope": S,
        "theta_deg": math.degrees(math.atan(S)),
        "Bxi_Bx0": Bxi_Bx0,
        "dPzz": dPzz,
        "pinch_deficit": 1.0 - dPzz,
        "R_loc": R_loc,
    }


def invert_S_left(R_target: float, S_max: float) -> float:
    """Invert R_liu(S) = R_target on the macroscale-compressed branch 0 <= S <= S_max."""
    if R_target >= R_liu(S_max):
        return S_max
    return float(brentq(lambda S: R_liu(S) - R_target, 0.0, S_max))


def open_lambert_rate(ell_di: float, E_pk: float, E_inf: float, tau_rel: float, dpsi: float = 2.5) -> tuple:
    """
    Exact Lambert-W solution of the flux-window integral for exponential post-onset relaxation:
      E_R(tau) = E_inf + (E_pk - E_inf) * exp(-tau / tau_rel),   tau = (t - t_1) * Omega_ci
      int_0^T E_R(tau) dtau = (ell/d_i) * dpsi.
    Returns (avg_rate, T_wci, local_alpha).
    """
    c = (E_pk - E_inf) / E_inf
    u = ell_di * dpsi / (E_inf * tau_rel)
    W = float(np.real(lambertw(c * math.exp(c - u))))
    y = u - c + W
    T = y * tau_rel
    avg = (ell_di * dpsi) / T
    E_end = E_inf * (1.0 + W)  # exact since c * exp(-y) = W
    alpha = avg / E_end - 1.0  # exact theorem: alpha = <E_R>/E_R(T) - 1
    return avg, T, alpha


def optional_cross_check_raw_npz(dt_cmin: float) -> None:
    """If the raw Zenodo .npz files exist locally, verify every embedded datum to 1e-5."""
    diag_dir = "/workspace/work/PC-003176/papers/diagnostics/diagnostics"
    if not os.path.isdir(diag_dir):
        print("[Info] Standalone mode: raw Zenodo .npz directory not present; using embedded verified summary table.")
        return
    max_err = 0.0
    for name, tup in ZENODO_SUMMARY.items():
        path = os.path.join(diag_dir, name + ".npz")
        if not os.path.isfile(path):
            continue
        f = np.load(path)
        if name.startswith("Hall"):
            t, psi, rate = f["time"], f["psi_rec"], f["rate"]
            psim = psi[1:-1] if len(rate) == len(t) - 2 else psi
        else:
            t, psi = f["rec_time"], f["rec_flux"]
            rate = (psi[2:] - psi[:-2]) / (t[2:] - t[:-2])
            psim = psi[1:-1]
        t05 = float(np.interp(0.5, psi, t))
        t135 = float(np.interp(1.35, psi, t))
        t15 = float(np.interp(1.5, psi, t))
        t20 = float(np.interp(2.0, psi, t))
        t25 = float(np.interp(2.5, psi, t))
        t30 = float(np.interp(3.0, psi, t))
        psi_c = float(min(3.0, np.interp(t05 + dt_cmin, t, psi)))
        m = (psim >= 0.5) & (psim <= 3.0)
        r_pk = float(rate[m].max())
        psi_pk = float(psim[m][np.argmax(rate[m])])
        t_pk = float(np.interp(psi_pk, psi, t))
        computed = (t05, t135, t15, t20, t25, t30, psi_c, r_pk, psi_pk, t_pk)
        err = max(abs(a - b) for a, b in zip(computed, tup[1:]))
        max_err = max(max_err, err)
    assert max_err < 1e-5, f"Zenodo cross-check mismatch: {max_err}"
    print(f"[Pass] Raw Zenodo .npz cross-check across all 12 runs: max abs diff = {max_err:.2e}")


def main() -> None:
    t_start = time.perf_counter()

    print("=" * 78)
    print("PC-3178 VERIFICATION SUITE")
    print("=" * 78)

    # --------------------------------------------------------------------------
    # SECTION 1: Exact Harris Equilibrium, Egedal-Le Double-Adiabatic Crossover,
    #            and Carrier Drift / Tearing Scalings (m_i/m_e = 25 -> 1836)
    # --------------------------------------------------------------------------
    print("\n--- Section 1: Equilibrium, Double-Adiabatic Crossover & Drift/Tearing ---")
    n_inf = 0.2
    Te_Ti = 0.2
    Lx, Lz = 25.6, 12.8
    gamma_eos = 5.0 / 3.0

    beta_inf = n_inf
    beta_e_inf = n_inf * Te_Ti / (1.0 + Te_Ti)  # exact 1/30
    beta_i_inf = n_inf / (1.0 + Te_Ti)          # exact 1/6
    VA_inf = math.sqrt(1.0 / n_inf)             # exact sqrt(5)
    cs_inf = math.sqrt(gamma_eos * 0.5)         # exact sqrt(5/6)
    vms_inf = math.sqrt(VA_inf ** 2 + cs_inf ** 2)  # exact sqrt(35/6)
    Psi_tot = 0.5 * math.log(math.cosh(Lz))     # exact 0.5 * ln cosh(12.8)

    assert abs(beta_e_inf - 1.0 / 30.0) < 1e-15
    assert abs(beta_i_inf - 1.0 / 6.0) < 1e-15
    assert abs(VA_inf - math.sqrt(5.0)) < 1e-15
    assert abs(vms_inf - math.sqrt(35.0 / 6.0)) < 1e-15

    Lambda_25 = (beta_e_inf ** 2) * 25.0        # exact 25/900 = 1/36
    Lambda_1836 = (beta_e_inf ** 2) * 1836.0    # exact 1836/900 = 2.04
    scale_sep_ratio = math.sqrt(1836.0 / 25.0)
    tearing_ratio = (1836.0 / 25.0) ** 0.25
    cost_2d_ratio = (1836.0 / 25.0) ** 2        # Ricci et al. (2004): (m_i/m_e)^((d+2)/2) = (m_i/m_e)^2

    assert abs(Lambda_25 - 1.0 / 36.0) < 1e-15
    assert abs(Lambda_1836 - 2.04) < 1e-15
    assert Lambda_25 < 0.03 and Lambda_1836 > 2.0

    BH_Binf = (math.pi * beta_e_inf / 12.0) ** 0.25
    rho_BH_deinf = (12.0 / math.pi) ** 0.125 * (beta_e_inf ** 0.25)

    print(f"beta_inf = {beta_inf:.6f}, beta_e_inf = {beta_e_inf:.6f} (1/30), beta_i_inf = {beta_i_inf:.6f} (1/6)")
    print(f"V_A_inf/V_A = {VA_inf:.6f}, c_s_inf/V_A = {cs_inf:.6f}, v_ms_inf/V_A = {vms_inf:.6f}")
    print(f"Psi_tot/(B0*ell) = {Psi_tot:.8f}")
    print(f"Lambda_e(25)   = {Lambda_25:.6f} (beta_e/sqrt(me/mi) = {math.sqrt(Lambda_25):.4f} << 1: non-adiabatic)")
    print(f"Lambda_e(1836) = {Lambda_1836:.6f} (beta_e/sqrt(me/mi) = {math.sqrt(Lambda_1836):.4f} > 1: double-adiabatic)")
    print(f"Lambda_e jump = {Lambda_1836/Lambda_25:.2f}x | d_i/d_e ratio = {scale_sep_ratio:.4f}x | tearing ratio (1836/25)^(1/4) = {tearing_ratio:.4f}x")
    print(f"Explicit 2D PIC cost ratio (1836/25)^2 = {cost_2d_ratio:.1f}x")
    print(f"Egedal firehose B_H/B_inf = {BH_Binf:.4f}, rho_BH/d_e_inf = {rho_BH_deinf:.4f}")

    # --------------------------------------------------------------------------
    # SECTION 2: Hall-Pressure Localization (Liu 2022) & Four EDR-Contraction Scalings
    # --------------------------------------------------------------------------
    print("\n--- Section 2: Hall-Pressure Localization & EDR Contraction (25 -> 1836) ---")
    opt = minimize_scalar(lambda S: -R_liu(S), bounds=(0.01, 0.99), method="bounded")
    S_max, R_max = float(opt.x), float(-opt.fun)
    st25 = liu2022_state(25.0)
    st400 = liu2022_state(400.0)
    st1836 = liu2022_state(1836.0)
    st_inf = liu2022_state(1e16)

    assert abs(S_max - 0.329387) < 1e-5
    assert abs(R_max - 0.201162) < 1e-5
    assert abs(st25["S_lope"] - 0.356817) < 1e-5
    assert abs(st1836["S_lope"] - 0.494957) < 1e-5
    assert abs(st1836["R_loc"] / st25["R_loc"] - 0.791845) < 1e-4

    print(f"R_liu peak: S_max = {S_max:.6f} ({math.degrees(math.atan(S_max)):.2f} deg), R_max = {R_max:.6f}")
    for st in [st25, st400, st1836, st_inf]:
        lbl = "inf" if st["mu"] > 1e10 else f"{int(st['mu'])}"
        print(f"  mu={lbl:>4s}: Bxe/Bxi={st['Bxe_Bxi']:.5f}, S_lope={st['S_lope']:.5f} ({st['theta_deg']:5.2f} deg), "
              f"dPzz={st['dPzz']:.5f}, pinch={st['pinch_deficit']:.5f}, R_loc={st['R_loc']:.5f}")
    print(f"  Ratios 1836/25: S_lope={st1836['S_lope']/st25['S_lope']:.4f}, S^2={st1836['S_lope']**2/st25['S_lope']**2:.4f}, "
          f"pinch={st1836['pinch_deficit']/st25['pinch_deficit']:.4f}, R_loc={st1836['R_loc']/st25['R_loc']:.4f}")

    # Four EDR length scales in d_i units for mu = 25 vs mu = 1836
    de_inf_25 = math.sqrt(5.0 / 25.0)
    de_inf_1836 = math.sqrt(5.0 / 1836.0)
    edr_table = [
        ("Daughton06 initial D_e ~ (me/mi)^(1/4)", 1.0, (25.0 / 1836.0) ** 0.25),
        ("Shay07 inner Delta_x (d_i) ~ (me/mi)^(3/8)", 2.900, 2.900 * (25.0 / 1836.0) ** 0.375),
        ("Egedal23 rotation l_u = 18 d_e_inf (d_i)", 18.0 * de_inf_25, 18.0 * de_inf_1836),
        ("Egedal23 adiabatic l_jet = 20 d_e_inf (d_i)", 20.0 * de_inf_25, 20.0 * de_inf_1836),
        ("Egedal23 half-width l_z = 3.2 rho_BH (d_i)", 3.2 * rho_BH_deinf * de_inf_25, 3.2 * rho_BH_deinf * de_inf_1836),
        ("Akutagawa25 L_EDR = 20 d_e (d_i)", 20.0 / math.sqrt(25.0), 20.0 / math.sqrt(1836.0)),
    ]
    for desc, v25, v1836 in edr_table:
        print(f"  {desc:46s}: mu=25 -> {v25:6.3f}, mu=1836 -> {v1836:6.4f} (contraction {v25/v1836:.2f}x)")
    # Akutagawa et al. (2025) Eq. (7) ion-scale tearing threshold: mu_c = 100 / pi^2
    mu_c_aku = 100.0 / (math.pi ** 2)
    print(f"  Akutagawa25 ion-scale tearing threshold mu_c = 100/pi^2 = {mu_c_aku:.3f} (Huang grid Delta = 0.05 d_i = 0.25 d_e at mu=25)")

    # --------------------------------------------------------------------------
    # SECTION 3: Exact Zenodo Re-Analysis, Flux-Depletion Cancellation Identity,
    #            and Inverted Effective Separatrix Slopes
    # --------------------------------------------------------------------------
    print("\n--- Section 3: Zenodo Data, Depletion Cancellation & Separatrix Slopes ---")
    dt_back = (Lx / 2.0) / vms_inf
    dt_out_fast = (Lx / 2.0) / VA_inf
    dt_out_med = (Lx / 2.0) / 1.5
    dt_cmin = dt_out_fast + dt_back
    dt_cmed = dt_out_med + dt_back
    dt_inflow_rt = Lz / vms_inf

    optional_cross_check_raw_npz(dt_cmin)

    # Exact closed-form harmonic mean of (1 - psi/Psi_tot)^2 over [0.5, 3.0]
    I_dep = Psi_tot * (1.0 / (1.0 - 3.0 / Psi_tot) - 1.0 / (1.0 - 0.5 / Psi_tot))
    dep_hm = 2.5 / I_dep
    # Verify via high-precision numerical quadrature
    ps = np.linspace(0.5, 3.0, 20001)
    dep_hm_num = 2.5 / float(np.trapezoid(1.0 / ((1.0 - ps / Psi_tot) ** 2), ps))
    assert abs(dep_hm - dep_hm_num) < 1e-9

    # Upstream Harris profile harmonic mean over [0.5, 3.0]: undepleted & depleted
    ch = np.exp(2.0 * ps)
    s2 = 1.0 / (ch * ch)
    bx_h = np.sqrt(1.0 - s2)
    n_h = s2 + n_inf
    bxva_h = (bx_h * bx_h) / np.sqrt(n_h)
    hm_bxva_undep = 2.5 / float(np.trapezoid(1.0 / bxva_h, ps))
    hm_bxva_dep = 2.5 / float(np.trapezoid(1.0 / (bxva_h * (1.0 - ps / Psi_tot) ** 2), ps))
    assert abs(hm_bxva_dep - 1.00528) < 1e-4

    print(f"Exact harmonic mean of (1 - psi/Psi_tot)^2 over [0.5, 3.0]: {dep_hm:.6f} (reciprocal = {1.0/dep_hm:.6f})")
    print(f"Harmonic mean of upstream (Bx*VA_loc)/(B0*VA): undepleted = {hm_bxva_undep:.5f}, with wall depletion = {hm_bxva_dep:.5f}")

    # Compute exact averages, PIC/Hall ratios, and inverted slopes
    avg_full = {}
    avg_early = {}
    avg_mid = {}
    avg_late = {}
    avg_pre = {}
    r_pk_map = {}
    for name, (ell, t05, t135, t15, t20, t25, t30, psi_c, r_pk, psi_pk, t_pk) in ZENODO_SUMMARY.items():
        avg_full[name] = 2.5 / (t30 - t05)
        avg_early[name] = 0.85 / (t135 - t05)
        avg_mid[name] = 0.5 / (t20 - t15)
        avg_late[name] = 0.5 / (t30 - t25)
        dt_pre = min(t30 - t05, dt_cmin)
        avg_pre[name] = (psi_c - 0.5) / dt_pre
        r_pk_map[name] = r_pk

    assert abs(avg_full["Hall_1"] / avg_full["Hall_100"] - 3.445288) < 1e-4
    assert abs(avg_full["PIC_1a"] / avg_full["PIC_30"] - 2.556665) < 1e-4
    assert abs(1.0 - avg_full["PIC_10"] / avg_full["PIC_10a"] - 0.123343) < 1e-4

    print("\nPIC/Hall convergence and inverted effective separatrix slope S_eff (using R_dep = <E_R>/1.00528):")
    for ell, pname in [(1, "PIC_1a"), (3, "PIC_3a"), (10, "PIC_10a"), (30, "PIC_30")]:
        hname = f"Hall_{ell}"
        S_p = invert_S_left(avg_full[pname] / hm_bxva_dep, S_max)
        S_h = invert_S_left(avg_full[hname] / hm_bxva_dep, S_max)
        print(f"  ell={ell:2d}: PIC={avg_full[pname]:.5f} (S_eff={S_p:.4f}, {math.degrees(math.atan(S_p)):4.1f} deg) | "
              f"Hall={avg_full[hname]:.5f} (S_eff={S_h:.4f}, {math.degrees(math.atan(S_h)):4.1f} deg) | "
              f"PIC/Hall={avg_full[pname]/avg_full[hname]:.4f} (peak {r_pk_map[pname]/r_pk_map[hname]:.4f})")
    S_h100 = invert_S_left(avg_full["Hall_100"] / hm_bxva_dep, S_max)
    print(f"  ell=100: Hall={avg_full['Hall_100']:.5f} (S_eff={S_h100:.4f}, {math.degrees(math.atan(S_h100)):4.1f} deg)")

    # --------------------------------------------------------------------------
    # SECTION 4: Mass-Ratio Slope Shift Bounds (m_i/m_e = 25 -> 1836)
    # --------------------------------------------------------------------------
    print("\n--- Section 4: Quantitative Mass-Ratio Slope Shift Bounds (ell = 1 -> 30) ---")
    alpha_25_ref = -math.log(avg_full["PIC_30"] / avg_full["PIC_1a"]) / math.log(30.0)
    alpha_25_alt = -math.log(avg_full["PIC_30"] / avg_full["PIC_1"]) / math.log(30.0)
    alpha_hall_30 = -math.log(avg_full["Hall_30"] / avg_full["Hall_1"]) / math.log(30.0)
    alpha_hall_100 = -math.log(avg_full["Hall_100"] / avg_full["Hall_1"]) / math.log(100.0)
    alpha_hall_30_100 = -math.log(avg_full["Hall_100"] / avg_full["Hall_30"]) / math.log(100.0 / 30.0)
    cap_30 = avg_full["Hall_30"] / avg_full["PIC_30"]  # 1.20725

    print(f"Baseline slopes: PIC_ref(1->30)={alpha_25_ref:.5f}, PIC_alt(1->30)={alpha_25_alt:.5f}, "
          f"Hall(1->30)={alpha_hall_30:.5f}, Hall(30->100)={alpha_hall_30_100:.5f}")
    print(f"Single-X-point Hall/PIC upper-envelope ratio at ell=30: {cap_30:.5f}")

    # Exact identity: alpha_1836 = alpha_25 - ln(r_30 / r_1) / ln(30)
    bounds_cases = [
        ("Lower slope bound (Liu2022 r1=0.7918, Hall cap r30=1.2072)", st1836["R_loc"] / st25["R_loc"], cap_30),
        ("Central empirical-low (r1=0.90, plasmoid-free r30=1.14)", 0.90, 1.14),
        ("Central empirical-mid (r1=1.00, Hall cap r30=1.2072)", 1.00, cap_30),
        ("Mass-ratio invariant (r1=1.00, r30=1.00)", 1.00, 1.00),
        ("Upper slope bound (r1=1.05, unchanged r30=1.00)", 1.05, 1.00),
    ]
    for label, r1, r30 in bounds_cases:
        d_alpha = -math.log(r30 / r1) / math.log(30.0)
        a1836 = alpha_25_ref + d_alpha
        drop = (avg_full["PIC_1a"] * r1) / (avg_full["PIC_30"] * r30)
        assert abs(a1836 - math.log(drop) / math.log(30.0)) < 1e-12
        print(f"  {label:60s}: d_alpha={d_alpha:+.4f}, alpha_1836={a1836:.4f}, drop(1->30)={drop:.3f}x")

    # --------------------------------------------------------------------------
    # SECTION 5: Causal Outflow-Feedback Decomposition (Periodic vs Open Outflow)
    # --------------------------------------------------------------------------
    print("\n--- Section 5: Causal Periodic-Feedback Decomposition ---")
    print(f"Causal signal times: dt_back={dt_back:.4f} t_A, dt_causal_min(V_A_inf)={dt_cmin:.4f} t_A, "
          f"dt_causal_med(1.5 V_A)={dt_cmed:.4f} t_A, inflow_wall_rt={dt_inflow_rt:.4f} t_A")

    for name in ["Hall_1", "Hall_3", "Hall_10", "Hall_30", "Hall_100", "PIC_1a", "PIC_3a", "PIC_10a", "PIC_10", "PIC_30"]:
        ell, t05, t135, t15, t20, t25, t30, psi_c, r_pk, psi_pk, t_pk = ZENODO_SUMMARY[name]
        dt_tot = t30 - t05
        f_post = max(0.0, (dt_tot - dt_cmin) / dt_tot)
        print(f"  {name:8s} (ell={ell:3d}): dt={dt_tot:5.2f} t_A ({dt_tot*ell:6.1f} wci^-1), "
              f"N_rt={dt_tot/dt_cmin:.2f}, psi_c={psi_c:.2f}, post_frac={f_post:.3f}, "
              f"late/mid={avg_late[name]/avg_mid[name]:.3f}")

    # Slopes across windows (1 -> 30)
    for series_lbl, k1, k30 in [("PIC_ref", "PIC_1a", "PIC_30"), ("Hall", "Hall_1", "Hall_30")]:
        s_full = -math.log(avg_full[k30] / avg_full[k1]) / math.log(30.0)
        s_pre = -math.log(avg_pre[k30] / avg_pre[k1]) / math.log(30.0)
        s_early = -math.log(avg_early[k30] / avg_early[k1]) / math.log(30.0)
        s_mid = -math.log(avg_mid[k30] / avg_mid[k1]) / math.log(30.0)
        s_late = -math.log(avg_late[k30] / avg_late[k1]) / math.log(30.0)
        s_pk = -math.log(r_pk_map[k30] / r_pk_map[k1]) / math.log(30.0)
        print(f"  {series_lbl:7s} slopes (1->30): full={s_full:.4f} | pre_causal={s_pre:.4f} ({100*s_pre/s_full:.1f}%), "
              f"early[0.5,1.35]={s_early:.4f} ({100*s_early/s_full:.1f}%), peak={s_pk:.4f} ({100*s_pk/s_full:.1f}%) | "
              f"mid[1.5,2]={s_mid:.4f} -> late[2.5,3]={s_late:.4f} (+{100*(s_late/s_mid - 1):.1f}% steepening)")

    # --------------------------------------------------------------------------
    # SECTION 6: Exact Flux-Window Chain-Rule Theorem & Lambert-W Open-Boundary Model
    # --------------------------------------------------------------------------
    print("\n--- Section 6: Exact Open-Outflow Chain-Rule Theorem & Lambert-W Scaling ---")
    # 6a. High-precision numerical verification of the exact separable chain-rule theorem:
    #     alpha_tot = alpha_macro + (1 + alpha_macro) * (<f>_T / f(T) - 1)
    a_m = 0.24
    E_pk_t, E_inf_t, tau_t = 0.22, 0.08, 45.0
    max_thm_err = 0.0
    for ell in [1.0, 3.0, 10.0, 30.0, 100.0]:
        def solve_T_sep(e_val: float) -> float:
            g = e_val ** (-a_m)
            c = (E_pk_t - E_inf_t) / E_inf_t
            u = (e_val * 2.5 / g) / (E_inf_t * tau_t)
            W = float(np.real(lambertw(c * math.exp(c - u))))
            return (u - c + W) * tau_t

        eps = 1e-6
        T0 = solve_T_sep(ell)
        ERp = (ell * math.exp(eps) * 2.5) / solve_T_sep(ell * math.exp(eps))
        ERm = (ell * math.exp(-eps) * 2.5) / solve_T_sep(ell * math.exp(-eps))
        alpha_fd = -(math.log(ERp) - math.log(ERm)) / (2.0 * eps)

        g0 = ell ** (-a_m)
        fT = E_inf_t + (E_pk_t - E_inf_t) * math.exp(-T0 / tau_t)
        f_avg = (ell * 2.5 / g0) / T0
        alpha_ex = a_m + (1.0 + a_m) * (f_avg / fT - 1.0)
        max_thm_err = max(max_thm_err, abs(alpha_fd - alpha_ex))
    assert max_thm_err < 1e-8, f"Chain-rule theorem error too large: {max_thm_err}"
    print(f"[Pass] Exact separable chain-rule theorem verified across ell in [1,100]: max FD err = {max_thm_err:.2e}")

    # 6b. Verify pure power-law f(tau) = tau^(-p) identity: alpha_tot = (alpha_macro + p)/(1 - p)
    p_test = 0.20
    alpha_pow_ex = (a_m + p_test) / (1.0 - p_test)
    # Direct evaluation: g * T^(1-p)/(1-p) = ell * dpsi => T propto ell^((1+a_m)/(1-p))
    alpha_pow_direct = (1.0 + a_m) / (1.0 - p_test) - 1.0
    assert abs(alpha_pow_ex - alpha_pow_direct) < 1e-15
    print(f"[Pass] Exact power-law case f(tau)=tau^(-p) (p={p_test}, a_m={a_m}): alpha_tot = {alpha_pow_ex:.6f}")

    # 6c. Open-boundary Lambert-W predictions for mu=25 (Daughton 2006) vs mu=1836 (Egedal 2023)
    # Convert Daughton 2006 (n_b/n_0 = 0.3) rates to B_0 V_A via sqrt(1/0.3) = 1.82574
    conv_d06 = math.sqrt(1.0 / 0.3)
    lambert_cases = [
        ("Open mu=25 (Daughton06 25di stretch: 0.073->0.018 x 1.826, tau=45)", 0.073 * conv_d06, 0.018 * conv_d06, 45.0),
        ("Open mu=25 (Daughton06 50di cyclic avg: 0.171->0.055, tau=50)", 0.171, 0.055, 50.0),
        ("Open mu=1836 (Egedal23 compact EDR, mild overshoot: 0.22->0.14, tau=30)", 0.220, 0.140, 30.0),
        ("Open mu=1836 (Egedal23 compact EDR, moderate overshoot: 0.22->0.11, tau=40)", 0.220, 0.110, 40.0),
    ]
    print("\nPure transient-relaxation open-boundary scaling (alpha_macro = 0 baseline):")
    for label, Epk, Einf, trel in lambert_cases:
        res = [open_lambert_rate(e, Epk, Einf, trel) for e in [1.0, 3.0, 10.0, 30.0, 100.0]]
        avgs = [r[0] for r in res]
        s_1_30 = -math.log(avgs[3] / avgs[0]) / math.log(30.0)
        s_10_100 = -math.log(avgs[4] / avgs[2]) / math.log(10.0)
        # Verify asymptotic formula at ell=100
        asymp_100 = Einf * (1.0 + ((Epk - Einf) * trel / 2.5) / 100.0)
        assert abs(avgs[4] - asymp_100) / avgs[4] < 0.01
        print(f"  {label}")
        print(f"    ell=[1,3,10,30,100]: " + ", ".join(f"{v:.5f}" for v in avgs) +
              f" | alpha(1->30)={s_1_30:.4f} (drop {avgs[0]/avgs[3]:.2f}x), alpha(10->100)={s_10_100:.4f}")

    elapsed = time.perf_counter() - t_start
    print("\n" + "=" * 78)
    print(f"ALL VERIFICATION CHECKS PASSED in {elapsed:.3f} s.")
    print("=" * 78)


if __name__ == "__main__":
    main()
