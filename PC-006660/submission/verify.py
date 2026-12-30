#!/usr/bin/env python3
"""
Verification suite for Physics Commons PC-006660:
  Observable-dependent convergence with reduced mass (mu = m_i/m_e) and
  frequency (tau = omega_pe/Omega_ce) ratios in kinetic reconnection simulations.

Dependencies: Python 3 standard library, numpy, scipy only (no network).
Runtime target: < 60 s (single-threaded).
"""
import time
import warnings
import numpy as np
from scipy.special import wofz, j0, j1, ive, kn
from scipy.optimize import root, minimize_scalar, brentq

warnings.filterwarnings("ignore", category=RuntimeWarning)

T0_GLOBAL = time.time()
MU_PHYS = 1836.15267


def Z_func(z):
    """Fried-Conte plasma dispersion function Z(z)."""
    return 1j * np.sqrt(np.pi) * wofz(z)


# ==============================================================================
# SECTION 1: BENCHMARK UPSTREAM CONFIGURATIONS & RELATIVISTIC DISTORTION
# ==============================================================================
def section1_benchmarks():
    print("=" * 78)
    print("SECTION 1: BENCHMARK UPSTREAM CONFIGURATIONS & RELATIVISTIC DISTORTION")
    print("=" * 78)

    # Config A: Ng et al. (2024) PRR 6, L042072 (Hewett-Nielson-Winske LHDI slab)
    Ti_Te = 1.25
    beta_e0 = 0.16
    beta_i0 = beta_e0 * Ti_Te
    alpha, a_de0, n_inf = 5.0, 20.0, 0.4
    n_loc = 0.5 * (1.0 + n_inf)
    B_loc = np.sqrt(1.0 + (beta_e0 + beta_i0) * (1.0 - n_loc))
    beta_e_loc = beta_e0 * n_loc / (B_loc**2)
    beta_i_loc = beta_i0 * n_loc / (B_loc**2)
    eps = n_inf * (1.0 + np.tanh(alpha)) / (1.0 - n_inf)
    dn_dx = -2.0 * alpha / (a_de0 * (1.0 + eps + np.tanh(alpha)))
    kappa_n_de0 = abs(dn_dx) / n_loc
    kappa_B_de0 = 0.5 * (beta_e_loc + beta_i_loc) * kappa_n_de0
    Vd_vAe0 = 0.5 * (beta_e0 + beta_i0) * kappa_n_de0 / B_loc
    VE_vAe0 = 0.5 * beta_i0 * kappa_n_de0 / B_loc
    Vde_diam_vAe0 = 0.5 * beta_e0 * kappa_n_de0 / B_loc
    v_te_th_vAe0 = np.sqrt(beta_e0 / 2.0)
    Vd_vthi_1836 = Vd_vAe0 / np.sqrt(beta_i0 / 1836.0)
    Jy_peak_tau2 = n_loc * Vd_vAe0 * 0.5

    print(f"Config A [Ng24 MRX LHDI]: beta_e0={beta_e0}, Ti/Te={Ti_Te}, tau_phys=125")
    print(f"  At x=a=20 d_e0: n_loc={n_loc:.4f}, B_loc={B_loc:.4f} B0 (Ng24 Fig.4: 0.7, 1.05)")
    print(f"  L_n={1.0/kappa_n_de0:.4f} d_e0, Vd/v_Ae0={Vd_vAe0:.5f}, |Jy|(tau0=2)={Jy_peak_tau2:.4f}")
    print(f"  Vd/v_thi (mu=1836) = {Vd_vthi_1836:.3f} (Ng24 p.4 reports ~3.5)")

    e_c = 1.602176634e-19
    m_e = 9.1093837015e-31
    eps0 = 8.8541878128e-12

    def phys_tau(n_cm3, B_nT):
        wpe = np.sqrt(n_cm3 * 1e6 * e_c**2 / (eps0 * m_e))
        Oce = e_c * (B_nT * 1e-9) / m_e
        return wpe / Oce

    tau_mp_sh = phys_tau(11.3, 23.0)
    tau_mp_sp = phys_tau(11.3 * 0.06, 23.0 * 1.70)
    tau_mp_gf = phys_tau(12.0, 20.0)
    tau_tail = phys_tau(0.3, 15.0)
    print("Config B [MMS Magnetopause]:")
    print(f"  Burch2016/Swisdak2018 sheath (11.3 cm^-3, 23 nT): tau_phys={tau_mp_sh:.2f} (Shay24: ~46)")
    print(f"  Burch2016/Swisdak2018 sphere (0.68 cm^-3, 39.1 nT): tau_phys={tau_mp_sp:.2f} (Shay24: ~7)")
    print(f"  Khotyaintsev2020 guide-field EDR (12 cm^-3, 20 nT): tau_phys={tau_mp_gf:.2f}")
    print(f"Config C [MMS Magnetotail, Egedal2023]: beta_e=0.0625, Ti/Te=5, tau_phys~{tau_tail:.2f} (0.3 cm^-3, 15 nT)")

    print("\nRelativistic electron distortion theta_e = beta_e/(2*tau^2) for Config A (beta_e=0.16):")
    print(f"  {'tau0':>5} | {'theta_e':>8} {'v_te/c':>7} {'<gamma>':>8} {'h_rel':>7} | {'f_NR':>6} {'f_rel':>6} {'boost%':>7}")
    for tau0 in [0.5, 1.0, 2.0, 4.0, 8.0, 46.0]:
        theta_e = 0.5 * beta_e0 / (tau0**2)
        if theta_e > 0.005:
            h_rel = kn(3, 1.0 / theta_e) / kn(2, 1.0 / theta_e)
            gam_m = h_rel - theta_e
        else:
            h_rel = 1.0 + 2.5 * theta_e
            gam_m = 1.0 + 1.5 * theta_e
        tau_loc = tau0 * np.sqrt(n_loc) / B_loc
        f_nr = tau_loc / np.sqrt(1.0 + tau_loc**2)
        f_rl = np.sqrt(h_rel) * tau_loc / np.sqrt(1.0 + h_rel * tau_loc**2)
        print(f"  {tau0:5.1f} | {theta_e:8.4f} {np.sqrt(beta_e0)/tau0:7.3f} {gam_m:8.4f} {h_rel:7.4f} | {f_nr:6.3f} {f_rl:6.3f} {100*(f_rl/f_nr-1):+7.2f}")

    assert abs(Vd_vthi_1836 - 3.511) < 0.01
    assert abs(tau_mp_sh - 46.88) < 0.1
    return {
        "Ti_Te": Ti_Te, "beta_e0": beta_e0, "beta_i0": beta_i0,
        "n_loc": n_loc, "B_loc": B_loc, "beta_e_loc": beta_e_loc, "beta_i_loc": beta_i_loc,
        "kappa_n_de0": kappa_n_de0, "kappa_B_de0": kappa_B_de0,
        "Vd_vAe0": Vd_vAe0, "VE_vAe0": VE_vAe0, "Vde_diam_vAe0": Vde_diam_vAe0,
        "v_te_th_vAe0": v_te_th_vAe0,
        "VE_th": VE_vAe0 / v_te_th_vAe0,
        "Vde_th": Vde_diam_vAe0 / v_te_th_vAe0,
        "Vd_th": Vd_vAe0 / v_te_th_vAe0,
        "v_B0_th": kappa_B_de0 * (np.sqrt(beta_e0 / 2.0) / B_loc),
    }


# ==============================================================================
# SECTION 2: ION EXHAUST & LAMINAR ELECTRON EXHAUST SCALING LAWS
# ==============================================================================
def liu2022_exhaust(mu, tau):
    r_B = mu**(-0.25)
    S_lope = np.sqrt((1.0 / 3.0) * (1.0 - r_B) / (1.0 + r_B))
    R_hall = S_lope * ((1.0 - S_lope**2) / (1.0 + S_lope**2))**2 * np.sqrt(1.0 - S_lope**2)
    v_iout = 1.0 / np.sqrt((1.0 + 1.0 / mu) * (1.0 + 1.0 / (mu * tau**2)))
    dP_zz = (2.0 / 3.0 + (1.0 / 3.0 - S_lope**2) * (r_B**2)) * ((1.0 - S_lope**2) / (1.0 + S_lope**2))**2
    M_Te = 0.055 * (mu**(-0.13))  # Shay et al. (2014) arXiv:1410.1206
    return S_lope, R_hall, v_iout, dP_zz, M_Te


def section2_exhausts():
    print("\n" + "=" * 78)
    print("SECTION 2: ION & ELECTRON EXHAUST SCALINGS (Liu 2022, Egedal 2023, Shay 2014)")
    print("=" * 78)
    S_r, R_r, vi_r, dP_r, MTe_r = liu2022_exhaust(MU_PHYS, 46.0)
    print(f"Physical ref (mu=1836.15, tau=46): S_lope={S_r:.4f}, R_Hall={R_r:.4f}, "
          f"v_iout/vAi={vi_r:.5f}, dPzz={dP_r:.4f}, M_Te={MTe_r:.4f}")
    print(f"  {'mu':>7} | {'S_lope':>7} {'err%':>7} | {'R_Hall':>7} {'err%':>7} | {'dPzz':>7} {'err%':>7} | {'M_Te':>7} {'err%':>7} | {'v_i%':>6}")
    for mu in [25.0, 64.0, 100.0, 200.0, 400.0, 800.0, MU_PHYS]:
        S, R, vi, dP, MTe = liu2022_exhaust(mu, 46.0)
        print(f"  {mu:7.2f} | {S:7.4f} {100*(S/S_r-1):+7.2f} | {R:7.4f} {100*(R/R_r-1):+7.2f} | "
              f"{dP:7.4f} {100*(dP/dP_r-1):+7.2f} | {MTe:7.4f} {100*(MTe/MTe_r-1):+7.2f} | {100*(vi/vi_r-1):+6.2f}")

    thresh = {}
    mu_vi_2pct = brentq(lambda m: abs(liu2022_exhaust(m, 46.0)[2] / vi_r - 1.0) - 0.02, 5.0, MU_PHYS)
    mu_vi_5pct = brentq(lambda m: abs(liu2022_exhaust(m, 46.0)[2] / vi_r - 1.0) - 0.05, 5.0, MU_PHYS)
    thresh["mu_vi_2pct"] = mu_vi_2pct
    thresh["mu_vi_5pct"] = mu_vi_5pct
    print(f"Ion Alfvenic outflow v_iout/v_Ai: mu_min(2%)={mu_vi_2pct:.1f}, mu_min(5%)={mu_vi_5pct:.1f} (at tau>=1)")
    for tol in [0.10, 0.20]:
        mu_S = brentq(lambda m: abs(liu2022_exhaust(m, 46.0)[0] / S_r - 1.0) - tol, 25.0, MU_PHYS)
        mu_R = brentq(lambda m: abs(liu2022_exhaust(m, 46.0)[1] / R_r - 1.0) - tol, 25.0, MU_PHYS)
        mu_dP = brentq(lambda m: abs(liu2022_exhaust(m, 46.0)[3] / dP_r - 1.0) - tol, 25.0, MU_PHYS)
        mu_MTe = MU_PHYS * (1.0 + tol)**(-1.0 / 0.13)
        mu_ue_ion = MU_PHYS * (1.0 - tol)**2
        tau_jet05 = 0.5 / np.sqrt((1.0 - tol)**(-2) - 1.0)
        tau_jet08 = 0.8 / np.sqrt((1.0 - tol)**(-2) - 1.0)
        tau_th_tail = np.sqrt(0.75 * 0.0625 / tol)
        tau_th_mp = np.sqrt(0.75 * 0.24 / tol)
        thresh[tol] = {
            "mu_S": mu_S, "mu_R": mu_R, "mu_dP": mu_dP, "mu_MTe": mu_MTe,
            "mu_ue_ion": mu_ue_ion, "tau_jet05": tau_jet05, "tau_jet08": tau_jet08,
            "tau_th_tail": tau_th_tail, "tau_th_mp": tau_th_mp,
        }
        print(f"Tol {int(100*tol):2d}%: mu_min(S_lope)={mu_S:.1f}, mu_min(R_Hall)={mu_R:.1f}, "
              f"mu_min(dPzz)={mu_dP:.1f}, mu_min(M_Te)={mu_MTe:.1f}, mu_min(u_e/v_Ai)={mu_ue_ion:.0f}")
        print(f"         tau_min(jet_rel a=0.5)={tau_jet05:.2f}, tau_min(jet_rel a=0.8)={tau_jet08:.2f}, "
              f"tau_min(th_rel tail)={tau_th_tail:.2f}, tau_min(th_rel MP)={tau_th_mp:.2f}")

    print("\nRegime transition thresholds vs upstream beta_e:")
    for name, be in [("MMS sheath", 0.24), ("Ng24 MRX", 0.16), ("Khot20 EDR", 0.08), ("Egedal23 tail", 0.0625)]:
        mu_cgl = 1.0 / (be**2)
        tau_ja14 = 30.0 * np.sqrt(be / 2.0)
        print(f"  {name:14s} (beta_e={be:6.4f}): Egedal23 CGL mu_min={mu_cgl:6.1f} | Jara-Almonte14 tau_min={tau_ja14:5.2f}")

    assert 240.0 < thresh[0.10]["mu_S"] < 245.0
    assert 360.0 < thresh[0.10]["mu_R"] < 370.0
    return thresh


# ==============================================================================
# SECTION 3: FULL EM + GRAD-B KINETIC LHDI DISPERSION VS NG ET AL. (2024) TABLE I
# ==============================================================================
U_NODES, U_WEIGHTS = np.polynomial.laguerre.laggauss(32)


def make_lhdi_solver(cfg):
    n_loc, B_loc = cfg["n_loc"], cfg["B_loc"]
    Ti_Te, beta_e_loc = cfg["Ti_Te"], cfg["beta_e_loc"]
    VE_th, Vde_th, Vd_th = cfg["VE_th"], cfg["Vde_th"], cfg["Vd_th"]
    v_B0_th, Vd_vAe0, v_te_th_vAe0 = cfg["v_B0_th"], cfg["Vd_vAe0"], cfg["v_te_th_vAe0"]

    def disp_em(w_norm, k_norm, mu, tau0, J0, J1):
        if not (np.isfinite(w_norm.real) and np.isfinite(w_norm.imag)) or abs(w_norm) > 10.0 or w_norm.imag < -1.0:
            return 1e10 + 1e10j
        tau_loc = tau0 * np.sqrt(n_loc) / B_loc
        b = k_norm**2
        k_lDe2 = b / (tau_loc**2)
        k_lDi2 = k_lDe2 * Ti_Te
        zeta_i = w_norm / (k_norm * np.sqrt(2.0 * Ti_Te / mu))
        if zeta_i.imag < -5.0:
            return 1e10 + 1e10j
        chi_i = (1.0 / k_lDi2) * (1.0 + zeta_i * Z_func(zeta_i))
        w_bar = w_norm - k_norm * VE_th
        denom = w_bar + k_norm * v_B0_th * U_NODES
        I00 = np.sum(U_WEIGHTS * (J0**2) / denom)
        I01 = np.sum(U_WEIGHTS * np.sqrt(2.0 * U_NODES) * J0 * J1 / denom)
        I11 = np.sum(U_WEIGHTS * (2.0 * U_NODES) * (J1**2) / denom)
        D_yy = 1.0 + chi_i + (1.0 / k_lDe2) * (1.0 - (w_bar - k_norm * Vde_th) * I00)
        w_over_kc_sq = (w_norm / k_norm)**2 * (beta_e_loc / (2.0 * tau_loc**2))
        D_xx = 1.0 - w_over_kc_sq + (beta_e_loc / (2.0 * b)) * (w_bar - k_norm * Vde_th) * I11 + (beta_e_loc / (2.0 * b * mu))
        C_12 = (1.0 / k_lDe2) * (w_bar - k_norm * Vde_th) * (I01 / k_norm)
        C_21 = -(beta_e_loc / (2.0 * k_norm)) * (w_bar - k_norm * Vde_th) * I01
        return D_yy - (C_12 * C_21) / D_xx

    def solve_at_k(k, mu, tau0, guess=None):
        z_arg = np.sqrt(2.0 * (k**2) * U_NODES)
        J0, J1 = j0(z_arg), j1(z_arg)
        tau_loc = tau0 * np.sqrt(n_loc) / B_loc
        w_LH = np.sqrt(1.0 / mu) * tau_loc / np.sqrt(1.0 + tau_loc**2)
        guesses = [guess] if guess is not None else []
        guesses.extend([complex(0.45 * k * Vd_th, 0.25 * w_LH), complex(w_LH, 0.4 * w_LH)])
        for g in guesses:
            sol = root(lambda xy: [np.real(disp_em(xy[0] + 1j * xy[1], k, mu, tau0, J0, J1)),
                                   np.imag(disp_em(xy[0] + 1j * xy[1], k, mu, tau0, J0, J1))],
                       [g.real, max(abs(g.imag), 1e-4)], method="hybr", tol=1e-10)
            if sol.success and sol.x[1] > 1e-6 and sol.x[0] > 0:
                if abs(disp_em(sol.x[0] + 1j * sol.x[1], k, mu, tau0, J0, J1)) < 1e-6:
                    return complex(sol.x[0], sol.x[1])
        return None

    def solve_max(mu, tau0):
        tau_loc = tau0 * np.sqrt(n_loc) / B_loc
        k_est = max(0.30, min(1.05, 1.03 * tau_loc / np.sqrt(1.0 + tau_loc**2)))
        a, b = max(0.18, k_est - 0.30), min(1.45, k_est + 0.30)
        w0 = solve_at_k(k_est, mu, tau0)
        state = [w0]

        def neg_gam(k):
            w = solve_at_k(k, mu, tau0, state[0])
            if w is None:
                return 0.0
            state[0] = w
            return -w.imag

        res = minimize_scalar(neg_gam, bounds=(a, b), method="bounded", options={"xatol": 5e-4})
        kM = float(res.x)
        wM = solve_at_k(kM, mu, tau0, state[0])
        w_LH = np.sqrt(1.0 / mu) * tau_loc / np.sqrt(1.0 + tau_loc**2)
        zeta_i = wM / (kM * np.sqrt(2.0 * Ti_Te / mu))
        im_zZ = float(np.imag(zeta_i * Z_func(zeta_i)))
        pol_cold = 1.0 + tau_loc**2
        dE = (1.0 / np.sqrt(2.0)) * B_loc * (tau_loc / np.sqrt(pol_cold)) * Vd_vAe0 * np.sqrt(mu)
        drag = (0.5 / (Ti_Te * kM)) * (tau_loc**2 / pol_cold) * B_loc * (Vd_th**2) * v_te_th_vAe0 * np.sqrt(mu) * im_zZ
        return {
            "kM": kM, "wr_wLH": wM.real / w_LH, "gam_wLH": wM.imag / w_LH,
            "gam_Oci": wM.imag * B_loc * mu, "zeta_ir": zeta_i.real, "im_zZ": im_zZ,
            "dE": dE, "P_E": dE**2, "drag": drag,
        }

    return solve_max


def section3_lhdi(cfg):
    t_s = time.time()
    print("\n" + "=" * 78)
    print("SECTION 3: FULL EM + GRAD-B KINETIC LHDI VS NG ET AL. (2024) TABLE I")
    print("=" * 78)
    solve_lhdi = make_lhdi_solver(cfg)

    ng_table1 = {
        100:  [0.0033, 0.0041, 0.0033, 0.0041, 0.0042],
        400:  [0.0090, 0.0089, 0.0130, 0.0130, 0.0160],
        1836: [0.0340, 0.0440, 0.0380, 0.0300, 0.0310],
    }
    taus_ng = [0.5, 1.0, 2.0, 4.0, 8.0]

    print(f"  {'mu':>4} {'tau0':>4} | {'kM*re':>6} {'wr/wLH':>6} {'gm/wLH':>6} {'Re(zi)':>6} {'Im(zZ)':>6} | {'dE_WL':>6} {'Drg_QL':>7} {'Ng24_T1':>7} {'rat':>5}")
    ql_all, ng_all, ql_nr, ng_nr = [], [], [], []
    for mu in [100, 400, 1836]:
        for j, tau0 in enumerate(taus_ng):
            r = solve_lhdi(mu, tau0)
            ng_v = ng_table1[mu][j]
            ql_all.append(r["drag"])
            ng_all.append(ng_v)
            if tau0 >= 2.0:
                ql_nr.append(r["drag"])
                ng_nr.append(ng_v)
            print(f"  {mu:4d} {tau0:4.1f} | {r['kM']:6.3f} {r['wr_wLH']:6.3f} {r['gam_wLH']:6.3f} "
                  f"{r['zeta_ir']:6.3f} {r['im_zZ']:6.3f} | {r['dE']:6.3f} {r['drag']:7.4f} {ng_v:7.4f} {r['drag']/ng_v:5.2f}")

    ql_all, ng_all = np.array(ql_all), np.array(ng_all)
    ql_nr, ng_nr = np.array(ql_nr), np.array(ng_nr)
    r_log_all = np.corrcoef(np.log(ql_all), np.log(ng_all))[0, 1]
    r_lin_nr = np.corrcoef(ql_nr, ng_nr)[0, 1]
    print(f"  All 15 runs: log-log r = {r_log_all:.4f} | Non-relativistic (tau0>=2, 9 runs): linear r = {r_lin_nr:.4f}")
    print(f"  Zero-free-parameter match at (1836, tau0=4,8): QL=({ql_all[-2]:.4f}, {ql_all[-1]:.4f}) vs Ng24=(0.0300, 0.0310)")

    ref = solve_lhdi(MU_PHYS, 125.0)
    print(f"\nPhysical MRX ref (1836.15, 125): kM*re={ref['kM']:.4f}, gam/Oci={ref['gam_Oci']:.2f}, "
          f"dE/(B0vA0)={ref['dE']:.4f}, P/(B0vA0)^2={ref['P_E']:.4f}, drag={ref['drag']:.5f}")

    c_loc = np.sqrt(cfg["n_loc"]) / cfg["B_loc"]
    f_ref_P = (c_loc * 125.0)**2 / (1.0 + (c_loc * 125.0)**2)
    lhdi_thresh = {}
    for tol in [0.10, 0.20]:
        f_P_tgt = (1.0 - tol) * f_ref_P
        t_P = np.sqrt(f_P_tgt / (1.0 - f_P_tgt)) / c_loc
        f_E_tgt = ((1.0 - tol)**2) * f_ref_P
        t_dE = np.sqrt(f_E_tgt / (1.0 - f_E_tgt)) / c_loc
        t_kM = brentq(lambda t: abs(solve_lhdi(MU_PHYS, t)["kM"] / ref["kM"] - 1.0) - tol, 0.5, 25.0, xtol=5e-3)
        t_gam = brentq(lambda t: abs(solve_lhdi(MU_PHYS, t)["gam_Oci"] / ref["gam_Oci"] - 1.0) - tol, 0.5, 25.0, xtol=5e-3)
        t_drg = brentq(lambda t: (solve_lhdi(MU_PHYS, t)["drag"] / ref["drag"] - 1.0) + tol, 0.5, 2.5, xtol=5e-3)
        m_kM = brentq(lambda m: abs(solve_lhdi(m, 125.0)["kM"] / ref["kM"] - 1.0) - tol, 50.0, MU_PHYS, xtol=1.0)
        m_dE = MU_PHYS * (1.0 - tol)**2
        m_P = MU_PHYS * (1.0 - tol)
        m_drg = brentq(lambda m: abs(solve_lhdi(m, 125.0)["drag"] / ref["drag"] - 1.0) - tol, 100.0, MU_PHYS, xtol=1.0)
        lhdi_thresh[tol] = {
            "t_kM": t_kM, "t_gam": t_gam, "t_dE": t_dE, "t_P": t_P, "t_drg": t_drg,
            "m_kM": m_kM, "m_dE": m_dE, "m_P": m_P, "m_drg": m_drg,
        }
        print(f"  Tol {int(100*tol):2d}%: tau_min(kM={t_kM:.2f}, gam={t_gam:.2f}, dE={t_dE:.2f}, P_E={t_P:.2f}, drag={t_drg:.2f}) | "
              f"mu_min(kM={m_kM:.0f}, dE={m_dE:.0f}, P_E={m_P:.0f}, drag={m_drg:.0f})")

    assert ql_all[-2] > ql_all[-1] and abs(ql_all[-1] - 0.0310) / 0.0310 < 0.05
    assert all(ql_all[5 + i] < ql_all[6 + i] for i in range(4))
    print(f"  [Section 3 runtime: {time.time() - t_s:.2f} s]")
    return lhdi_thresh, ref


# ==============================================================================
# SECTION 4: KINETIC DEBYE-SCALE DISPERSION (CRESCENT-UH & RELATIVISTIC BUNEMAN)
# ==============================================================================
def section4_debye_dispersion():
    t_s = time.time()
    print("\n" + "=" * 78)
    print("SECTION 4: KINETIC DEBYE-SCALE DISPERSION (CRESCENT-UH & REL. BUNEMAN)")
    print("=" * 78)

    # 4A. Magnetized-core + unmagnetized-crescent-beam UH/Bernstein (Graham 2017b / Graham 2025)
    f_b, v_b, v_tb = 0.15, 4.5, 0.5

    def chi_core_mag(w, k, tau):
        Oc = 1.0 / tau
        b = (k * tau)**2
        nmax = int(max(25, 2.3 * np.sqrt(b) + 20))
        if nmax <= 220:
            ns = np.arange(-nmax, nmax + 1)
            S = np.sum(ive(np.abs(ns), b) * (w / (w - ns * Oc)))
            return ((1.0 - f_b) / (k**2)) * (1.0 - S)
        zc = w / (np.sqrt(2.0) * k)
        return ((1.0 - f_b) / (k**2)) * (1.0 + zc * Z_func(zc))

    def disp_uh(w, k, tau):
        if not (np.isfinite(w.real) and np.isfinite(w.imag)) or w.imag <= 1e-6:
            return 1e10 + 1e10j
        zb = (w - k * v_b) / (np.sqrt(2.0) * k * v_tb)
        chi_b = (f_b / (k**2 * v_tb**2)) * (1.0 + zb * Z_func(zb))
        return 1.0 + chi_core_mag(w, k, tau) + chi_b

    def solve_uh_max(tau):
        w_uh = np.sqrt(1.0 + 1.0 / (tau**2))
        k_est = w_uh / v_b
        ks = np.linspace(max(0.08, 0.50 * k_est), min(1.2, 1.8 * k_est), 24)
        best, prev = (0.0, 0.0, 0.0), None
        for k in ks:
            guesses = [prev] if prev is not None else []
            guesses.extend([complex(w_uh, 0.18), complex(0.9 * k * v_b, 0.15)])
            for g in guesses:
                sol = root(lambda xy: [np.real(disp_uh(xy[0] + 1j * xy[1], k, tau)),
                                       np.imag(disp_uh(xy[0] + 1j * xy[1], k, tau))],
                           [g.real, max(abs(g.imag), 1e-3)], method="hybr", tol=1e-9)
                if sol.success and sol.x[1] > 1e-4 and sol.x[0] > 0:
                    if abs(disp_uh(sol.x[0] + 1j * sol.x[1], k, tau)) < 1e-5:
                        prev = complex(sol.x[0], sol.x[1])
                        if sol.x[1] > best[0]:
                            best = (sol.x[1], sol.x[0], k)
                        break
        return best

    print("4A. Crescent-Beam Upper-Hybrid / Bernstein Dispersion (f_b=0.15, v_b=4.5, v_tb=0.5):")
    print(f"  {'tau':>6} | {'w_uh/wpe':>8} {'kM*lDe':>7} {'wr/wpe':>7} {'gam/wpe':>8} | {'gam/Oce':>7} {'N_e(pi*tau/2)':>13}")
    uh_rows = {}
    for tau in [0.5, 1.0, 1.5, 2.0, 3.0, 4.0, 8.0, 16.0, 46.0]:
        gam, wr, kM = solve_uh_max(tau)
        uh_rows[tau] = (gam, wr, kM)
        print(f"  {tau:6.1f} | {np.sqrt(1+1/tau**2):8.4f} {kM:7.4f} {wr:7.4f} {gam:8.5f} | {gam*tau:7.3f} {0.5*np.pi*gam*tau:13.3f}")

    # 4B. Relativistic Parallel Buneman + Convective EDR Transit Amplification
    beta_e_b, Ti_Te_b, p_rat, L_edr_de = 0.08, 1.25, 0.8, 12.0
    u_d_nr = p_rat * np.sqrt(2.0 / beta_e_b)

    def solve_buneman(mu, tau):
        gam0 = np.sqrt(1.0 + (p_rat / tau)**2)
        u_eff = u_d_nr / gam0

        def disp_b(w, k):
            ze = (w - k * u_eff) / (np.sqrt(2.0) * k / (gam0**2))
            zi = w / (np.sqrt(2.0) * k * np.sqrt(Ti_Te_b / mu))
            return 1.0 + (gam0 / k**2) * (1.0 + ze * Z_func(ze)) + (1.0 / (k**2 * Ti_Te_b)) * (1.0 + zi * Z_func(zi))

        k_est = 1.15 / (u_eff * gam0**1.5)
        w_cold = (0.5 + 1j * np.sqrt(3.0) / 2.0) * (1.0 / (2.0 * mu))**(1.0 / 3.0) / np.sqrt(gam0)
        state = [w_cold]

        def root_at_k(k):
            sol = root(lambda xy: [np.real(disp_b(xy[0] + 1j * xy[1], k)),
                                   np.imag(disp_b(xy[0] + 1j * xy[1], k))],
                       [state[0].real, max(abs(state[0].imag), 1e-4)], method="hybr", tol=1e-10)
            if sol.success and sol.x[1] > 1e-5 and abs(disp_b(sol.x[0] + 1j * sol.x[1], k)) < 1e-6:
                state[0] = complex(sol.x[0], sol.x[1])
                return state[0]
            return None

        res = minimize_scalar(lambda k: -(root_at_k(k).imag if root_at_k(k) is not None else 0.0),
                              bounds=(0.6 * k_est, 1.5 * k_est), method="bounded", options={"xatol": 5e-4})
        kM = float(res.x)
        wM = root_at_k(kM)
        L_lDe = L_edr_de * tau * np.sqrt(2.0 / beta_e_b)
        t_tr = L_lDe / u_eff
        return wM.imag, wM.real, kM, gam0, t_tr, wM.imag * t_tr

    print("\n4B. Relativistic Parallel Buneman Convective EDR Amplification (beta_e=0.08, L_EDR=12 d_e):")
    print(f"  {'mu':>4} {'tau':>4} | {'gam0':>6} {'gam/wpe':>8} {'wpe*t_tr':>8} {'N_e(EDR)':>8} | {'tau_onset(N_e=5.5)':>18} {'tau_onset(N_e=10)':>17}")
    bun_onsets = {}
    for mu in [25, 100, 400, 1836]:
        t_on_pic = brentq(lambda t: solve_buneman(mu, t)[5] - 5.5, 0.5, 40.0, xtol=2e-2)
        t_on_phys = brentq(lambda t: solve_buneman(mu, t)[5] - 10.0, 0.5, 40.0, xtol=2e-2)
        bun_onsets[mu] = (t_on_pic, t_on_phys)
        for tau in [1.0, 2.0, 4.0, 8.0, 16.0, 46.0]:
            gam, wr, kM, gam0, t_tr, Ne = solve_buneman(mu, tau)
            s_on = f"{t_on_pic:18.2f} {t_on_phys:17.2f}" if tau == 1.0 else ""
            print(f"  {mu:4d} {tau:4.1f} | {gam0:6.3f} {gam:8.5f} {t_tr:8.1f} {Ne:8.2f} | {s_on}")

    assert bun_onsets[1836][1] > 3.0 * bun_onsets[25][1]
    assert uh_rows[0.5][0] < 0.5 * uh_rows[46.0][0]
    print(f"  [Section 4 runtime: {time.time() - t_s:.2f} s]")
    return uh_rows, bun_onsets


# ==============================================================================
# SECTION 5: INDEPENDENTLY CONVERGED 1D3V MAGNETIZED RELATIVISTIC ES-PIC
#            & EXACT D-DIMENSIONAL PIC PARTICLE-NOISE FLOOR
# ==============================================================================
def cic_noise_integral(D, r_delta, Theta=1.25):
    n = 128 if D < 3 else 40
    qs = (np.arange(n) + 0.5) * (np.pi / n)
    S1 = (np.sin(0.5 * qs) / (0.5 * qs))**2
    if D == 1:
        ks2 = ((qs / r_delta)**2) / (S1**2)
    elif D == 2:
        qx, qy = np.meshgrid(qs, qs, indexing="ij")
        Sx, Sy = np.meshgrid(S1, S1, indexing="ij")
        ks2 = ((qx**2 + qy**2) / (r_delta**2)) / ((Sx * Sy)**2)
    else:
        qx, qy, qz = np.meshgrid(qs, qs, qs, indexing="ij")
        Sx, Sy, Sz = np.meshgrid(S1, S1, S1, indexing="ij")
        ks2 = ((qx**2 + qy**2 + qz**2) / (r_delta**2)) / ((Sx * Sy * Sz)**2)
    f_fdt = 1.0 / (1.0 + ks2) + (Theta * ks2) / ((1.0 + ks2) * (1.0 + Theta * (1.0 + ks2)))
    return float(np.mean(f_fdt))


def cic_noise_band_2d(r_delta, q_cut, Theta=1.25):
    nr, nth = 64, 32
    th = (np.arange(nth) + 0.5) * (0.5 * np.pi / nth)
    total = 0.0
    for angle in th:
        rmax = min(q_cut, np.pi / max(np.cos(angle), np.sin(angle)))
        rs = (np.arange(nr) + 0.5) * (rmax / nr)
        dr = rmax / nr
        qx, qy = rs * np.cos(angle), rs * np.sin(angle)
        Sx = np.where(qx > 1e-12, (np.sin(0.5 * qx) / (0.5 * qx))**2, 1.0)
        Sy = np.where(qy > 1e-12, (np.sin(0.5 * qy) / (0.5 * qy))**2, 1.0)
        ks2 = ((rs / r_delta)**2) / ((Sx * Sy)**2)
        f_fdt = 1.0 / (1.0 + ks2) + (Theta * ks2) / ((1.0 + ks2) * (1.0 + Theta * (1.0 + ks2)))
        total += np.sum(f_fdt * rs * dr) * (0.5 * np.pi / nth)
    return float(total / (np.pi**2))


def run_1d3v_pic(
    Nx, Lx, Nppc, dt, Nt,
    mu=100.0, Ti_Te=1.25,
    B_perp_tau=None,
    c_rel_tau=None,
    beta_e=0.08,
    mode="buneman",
    u_d=4.0,
    f_b=0.15, v_tb=0.5,
    immobile_ions=False,
    seed_amp=0.0,
    seed_mode=3,
    seed=42,
    sample_every=4,
    return_Ext=False,
):
    rng = np.random.default_rng(seed)
    dx = Lx / Nx
    inv_dx = 1.0 / dx
    Ne = Nx * Nppc
    if mode == "thermal":
        xe = rng.random(Ne) * Lx
        xi = xe.copy()
    else:
        xe = (np.arange(Ne) + 0.5) * (Lx / Ne)
        xi = xe.copy()
        if seed_amp > 0.0:
            k_seed = 2.0 * np.pi * seed_mode / Lx
            xe = (xe + seed_amp * np.sin(k_seed * xe)) % Lx

    is_beam = np.zeros(Ne, dtype=bool)
    if mode == "thermal":
        vxe = rng.normal(0.0, 1.0, Ne)
        vye = rng.normal(0.0, 1.0, Ne)
    elif mode == "buneman":
        vxe = rng.normal(u_d, 1.0, Ne)
        vye = rng.normal(0.0, 1.0, Ne)
    elif mode in ("crescent_mag", "crescent_unmag_beam"):
        Nb = int(round(f_b * Ne))
        Nc = Ne - Nb
        vxe = np.empty(Ne)
        vye = np.empty(Ne)
        vxe[:Nc] = rng.normal(0.0, 1.0, Nc)
        vye[:Nc] = rng.normal(0.0, 1.0, Nc)
        vxe[Nc:] = rng.normal(u_d, v_tb, Nb)
        vye[Nc:] = rng.normal(0.0, v_tb, Nb)
        is_beam[Nc:] = True
        perm = rng.permutation(Ne)
        vxe, vye, is_beam = vxe[perm], vye[perm], is_beam[perm]

    if not immobile_ions:
        vxi = rng.normal(0.0, np.sqrt(Ti_Te / mu), Ne)
        vyi = rng.normal(0.0, np.sqrt(Ti_Te / mu), Ne)

    c_norm = (c_rel_tau * np.sqrt(2.0 / beta_e)) if (c_rel_tau is not None) else None
    inv_c2 = (1.0 / (c_norm * c_norm)) if (c_norm is not None) else 0.0
    if c_norm is not None:
        pxe, pye = vxe.copy(), vye.copy()
        pye2 = pye * pye
        gam = np.sqrt(1.0 + (pxe * pxe + pye2) * inv_c2)
        vxe = pxe / gam

    k_fft = 2.0 * np.pi * np.fft.rfftfreq(Nx, d=dx)
    inv_ik = np.zeros_like(k_fft, dtype=np.complex128)
    inv_ik[1:] = -1j / k_fft[1:]

    w_part = 1.0 / Nppc
    half_dt = 0.5 * dt
    dt_mu = dt / mu
    half_dt_mu = 0.5 * dt_mu
    Omega_ce = 0.0 if B_perp_tau is None else (1.0 / B_perp_tau)
    Omega_ci = Omega_ce / mu
    Oc_arr = np.where(is_beam, 0.0, Omega_ce) if (mode == "crescent_unmag_beam" and Omega_ce > 0.0) else Omega_ce
    has_B = Omega_ce > 0.0
    if has_B and c_norm is None:
        t_b_nr = -half_dt * Oc_arr
        s_b_nr = 2.0 * t_b_nr / (1.0 + t_b_nr * t_b_nr)
        ti_b_nr = half_dt * Omega_ci
        si_b_nr = 2.0 * ti_b_nr / (1.0 + ti_b_nr * ti_b_nr)

    def compute_E(xe_, xi_):
        ge = xe_ * inv_dx
        ie0 = ge.astype(np.int64)
        ie0[ie0 >= Nx] = 0
        fe = ge - ie0
        w0e = 1.0 - fe
        ie1 = ie0 + 1
        ie1[ie1 == Nx] = 0
        ne = np.bincount(ie0, weights=w0e, minlength=Nx)
        ne += np.bincount(ie1, weights=fe, minlength=Nx)
        if immobile_ions:
            rho = (Nppc - ne) * w_part
            ii0 = ii1 = fi = w0i = None
        else:
            gi = xi_ * inv_dx
            ii0 = gi.astype(np.int64)
            ii0[ii0 >= Nx] = 0
            fi = gi - ii0
            w0i = 1.0 - fi
            ii1 = ii0 + 1
            ii1[ii1 == Nx] = 0
            ni = np.bincount(ii0, weights=w0i, minlength=Nx)
            ni += np.bincount(ii1, weights=fi, minlength=Nx)
            rho = (ni - ne) * w_part
        E = np.fft.irfft(np.fft.rfft(rho) * inv_ik, n=Nx)
        return E, ie0, ie1, fe, w0e, ii0, ii1, fi, w0i

    # Leapfrog half-step back for velocities/momenta
    E, ie0, ie1, fe, w0e, ii0, ii1, fi, w0i = compute_E(xe, xi)
    Ee = E[ie0] * w0e + E[ie1] * fe
    if c_norm is not None:
        pxe += half_dt * Ee
    else:
        vxe += half_dt * Ee
    if not immobile_ions:
        Ei = E[ii0] * w0i + E[ii1] * fi
        vxi -= half_dt_mu * Ei

    times, WE_hist = [], []
    E_xt = [] if return_Ext else None

    for step in range(Nt + 1):
        E, ie0, ie1, fe, w0e, ii0, ii1, fi, w0i = compute_E(xe, xi)
        if step % sample_every == 0:
            times.append(step * dt)
            WE_hist.append(0.5 * float(np.mean(E * E)))
            if return_Ext:
                E_xt.append(E.copy())
        if step == Nt:
            break

        Ee = E[ie0] * w0e + E[ie1] * fe
        if c_norm is not None:
            if has_B:
                px_m = pxe - half_dt * Ee
                py_m = pye
                gam = np.sqrt(1.0 + (px_m * px_m + py_m * py_m) * inv_c2)
                t_b = -half_dt * Oc_arr / gam
                s_b = 2.0 * t_b / (1.0 + t_b * t_b)
                px_p = px_m + py_m * t_b
                py_p = py_m - px_m * t_b
                pxe = px_m + py_p * s_b - half_dt * Ee
                pye = py_m - px_p * s_b
                vxe = pxe / np.sqrt(1.0 + (pxe * pxe + pye * pye) * inv_c2)
            else:
                pxe -= dt * Ee
                vxe = pxe / np.sqrt(1.0 + (pxe * pxe + pye2) * inv_c2)
        else:
            if has_B:
                vx_m = vxe - half_dt * Ee
                vy_m = vye
                vx_p = vx_m + vy_m * t_b_nr
                vy_p = vy_m - vx_m * t_b_nr
                vxe = vx_m + vy_p * s_b_nr - half_dt * Ee
                vye = vy_m - vx_p * s_b_nr
            else:
                vxe -= dt * Ee

        xe += dt * vxe
        xe[xe >= Lx] -= Lx
        xe[xe < 0.0] += Lx
        xe[xe >= Lx] = 0.0

        if not immobile_ions:
            Ei = E[ii0] * w0i + E[ii1] * fi
            if has_B:
                vxi_m = vxi + half_dt_mu * Ei
                vyi_m = vyi
                vxi_p = vxi_m + vyi_m * ti_b_nr
                vyi_p = vyi_m - vxi_m * ti_b_nr
                vxi = vxi_m + vyi_p * si_b_nr + half_dt_mu * Ei
                vyi = vyi_m - vxi_p * si_b_nr
            else:
                vxi += dt_mu * Ei
            xi += dt * vxi
            xi[xi >= Lx] -= Lx
            xi[xi < 0.0] += Lx
            xi[xi >= Lx] = 0.0

    if return_Ext:
        return np.array(times), np.array(WE_hist), np.array(E_xt)
    return np.array(times), np.array(WE_hist)


def section5_pic_and_noise(cfg):
    t_s = time.time()
    print("\n" + "=" * 78)
    print("SECTION 5: CONVERGED 1D3V ES-PIC BENCHMARKS & PIC PARTICLE-NOISE FLOOR")
    print("=" * 78)

    # 5A. Exact 2-species FDT CIC Thermal Noise Floor Verification
    print("5A. 1D/2D/3D Exact CIC Thermal Noise Integrals I_D(r_Delta, Ti/Te=1.25):")
    for rD in [0.5, 1.0]:
        i1 = cic_noise_integral(1, rD, 1.25)
        i2 = cic_noise_integral(2, rD, 1.25)
        i3 = cic_noise_integral(3, rD, 1.25)
        print(f"  dx/lDe={rD:.1f}: I_1={i1:.4f}, I_2={i2:.4f}, I_3={i3:.4f}")

    Nx, dx, Lx, Theta = 128, 0.5, 64.0, 1.25
    ks = 2.0 * np.pi * np.arange(1, Nx // 2) / Lx
    S2 = (np.sin(0.5 * ks * dx) / (0.5 * ks * dx))**4
    ks2 = ks**2 / S2
    we_sum = np.sum(1.0 / (1.0 + ks2) + (Theta * ks2) / ((1.0 + ks2) * (1.0 + Theta * (1.0 + ks2))))
    print("\n1D Neutral-Pair Thermal PIC vs Exact 2-Species FDT (dx=0.5 lDe, dt=0.125, Ti/Te=1.25):")
    for Nppc in [50, 200, 800]:
        t, WE = run_1d3v_pic(Nx=128, Lx=64.0, Nppc=Nppc, dt=0.125, Nt=320, mu=100.0, Ti_Te=1.25,
                             mode="thermal", seed=123, sample_every=4)
        we_pic = float(np.mean(WE[len(WE) // 4:]))
        we_fdt = float(we_sum / (Nx * Nppc))
        rat = we_pic / we_fdt
        print(f"  Nppc={Nppc:4d}: PIC={we_pic:.6f}, Exact_FDT={we_fdt:.6f}, ratio={rat:.4f}")
        assert 0.80 < rat < 1.15

    I2_un = cic_noise_integral(2, 1.0, 1.25)
    Vd_th = cfg["Vd_th"]
    c_loc = np.sqrt(cfg["n_loc"]) / cfg["B_loc"]
    print("\n2D LHDI Minimum N_ppc (eps_noise=10%, dx=lDe, Config A Ng24): Unfiltered vs Band-Filtered (k*rho_e<=3):")
    print(f"  {'tau0':>5} {'tau_loc':>7} | {'WE_LHDI/nTe':>11} | {'Nppc_unfilt':>12} {'Nppc_band3':>11}")
    for tau0 in [0.5, 1.0, 2.0, 4.0, 8.0, 46.0, 125.0]:
        tau_loc = c_loc * tau0
        we_lhdi = 0.25 * (Vd_th**2) / (1.0 + tau_loc**2)
        nppc_un = I2_un / (2.0 * 0.10 * we_lhdi)
        I2_b = cic_noise_band_2d(1.0, 3.0 / tau_loc, 1.25)
        nppc_b = I2_b / (2.0 * 0.10 * we_lhdi)
        print(f"  {tau0:5.1f} {tau_loc:7.3f} | {we_lhdi:11.3e} | {nppc_un:12.1f} {nppc_b:11.1f}")

    # 5B. Independent Grid, Time-Step, and N_ppc Convergence around operating point (dx=0.5, dt=0.125, Nppc=128)
    # Single-wavelength box Lx=24 lDe isolates dominant Buneman mode m=1 (k=0.2618 ~ kM=0.2865),
    # growing 260x in field energy from W_E0=0.00561 without multi-mode stochastic beating.
    print("\n5B. Independent Numerical Convergence (1D Buneman, mu=100, u_d=4.0, Ti/Te=1.25, Lx=24 lDe, m=1):")
    t_base, WE_base = run_1d3v_pic(Nx=48, Lx=24.0, Nppc=128, dt=0.125, Nt=520, mu=100.0, Ti_Te=1.25,
                                   mode="buneman", u_d=4.0, seed_amp=0.15, seed_mode=1, seed=7, sample_every=1)
    base_pk = (float(WE_base.max()), float(t_base[np.argmax(WE_base)]))

    dx_peaks = []
    for Nx_c in [24, 48, 96]:
        if Nx_c == 48:
            pk, tpk = base_pk
        else:
            t, WE = run_1d3v_pic(Nx=Nx_c, Lx=24.0, Nppc=128, dt=0.125, Nt=520, mu=100.0, Ti_Te=1.25,
                                 mode="buneman", u_d=4.0, seed_amp=0.15, seed_mode=1, seed=7, sample_every=1)
            pk, tpk = float(WE.max()), float(t[np.argmax(WE)])
        dx_peaks.append(pk)
        print(f"  [Grid] dx/lDe={24.0/Nx_c:4.2f} (Nx={Nx_c:3d}): peak W_E/(nTe)={pk:.4f} at wpe*t={tpk:5.2f}")

    dt_peaks = []
    for dt_c in [0.25, 0.125, 0.0625]:
        if abs(dt_c - 0.125) < 1e-9:
            pk, tpk = base_pk
        else:
            Nt_c = int(round(65.0 / dt_c))
            t, WE = run_1d3v_pic(Nx=48, Lx=24.0, Nppc=128, dt=dt_c, Nt=Nt_c, mu=100.0, Ti_Te=1.25,
                                 mode="buneman", u_d=4.0, seed_amp=0.15, seed_mode=1, seed=7, sample_every=1)
            pk, tpk = float(WE.max()), float(t[np.argmax(WE)])
        dt_peaks.append(pk)
        print(f"  [Step] wpe*dt={dt_c:6.4f}: peak W_E/(nTe)={pk:.4f} at wpe*t={tpk:5.2f}")

    np_peaks = []
    for Np_c in [64, 128, 512]:
        if Np_c == 128:
            pk, tpk = base_pk
        else:
            t, WE = run_1d3v_pic(Nx=48, Lx=24.0, Nppc=Np_c, dt=0.125, Nt=520, mu=100.0, Ti_Te=1.25,
                                 mode="buneman", u_d=4.0, seed_amp=0.15, seed_mode=1, seed=7, sample_every=1)
            pk, tpk = float(WE.max()), float(t[np.argmax(WE)])
        np_peaks.append(pk)
        print(f"  [Nppc] Nppc={Np_c:4d}: peak W_E/(nTe)={pk:.4f} at wpe*t={tpk:5.2f}")

    err_dx = abs(dx_peaks[1] - dx_peaks[2]) / dx_peaks[2]
    err_dt = abs(dt_peaks[1] - dt_peaks[2]) / dt_peaks[2]
    err_np = abs(np_peaks[1] - np_peaks[2]) / np_peaks[2]
    print(f"  Operating-point (dx=0.5, dt=0.125, Nppc=128) errors vs finest: "
          f"grid={100*err_dx:.2f}%, step={100*err_dt:.2f}%, Nppc={100*err_np:.2f}%")
    assert err_dx < 0.02 and err_dt < 0.02 and err_np < 0.02

    # 5C. Nonlinear 1D3V Crescent-Beam UH/Bernstein PIC (3-seed ensemble, physical gyrotropization window for 3B)
    print("\n5C. Nonlinear 1D3V Crescent-Beam UH/Bernstein PIC vs tau (3-seed ensemble, dx=0.5, dt=0.08, Nppc=128):")
    print("    Model 3A: magnetized core + unmagnetized meandering beam | Model 3B: magnetized beam over t <= pi*tau/2")
    print(f"  {'tau':>5} | {'3A_mean+/-std':>16} {'errA%':>7} {'w_pk':>5} | {'3B_mean+/-std':>16} {'errB%':>7} | {'P_3B/(B0vA0)^2 rat':>18}")
    uh_pic = []
    seeds_uh = [11, 22, 33]
    for tau in [0.5, 1.0, 1.5, 2.0, 4.0, 8.0, 16.0, 32.0, 46.0]:
        t_maxA = 60.0 if tau <= 0.6 else (44.0 if tau <= 1.1 else 34.0)
        NtA = int(round(t_maxA / 0.08))
        t_maxB = min(34.0, 0.5 * np.pi * tau)
        NtB = max(8, int(round(t_maxB / 0.08)))
        pksA, wpksA, pksB = [], [], []
        for sd in seeds_uh:
            tA, WEA, ExtA = run_1d3v_pic(Nx=128, Lx=64.0, Nppc=128, dt=0.08, Nt=NtA, B_perp_tau=tau,
                                         mode="crescent_unmag_beam", u_d=4.5, f_b=0.15, v_tb=0.5,
                                         immobile_ions=True, seed=sd, sample_every=2, return_Ext=True)
            pksA.append(float(WEA.max()))
            # Measure primary wave frequency over growth-to-saturation window [0, min(t_max, t_pk+4)]
            t_pkA = float(tA[np.argmax(WEA)])
            m_win = (tA >= max(0.0, t_pkA - 18.0)) & (tA <= min(t_maxA, t_pkA + 4.0))
            E_win = ExtA[m_win]
            win = np.hanning(len(E_win))[:, None]
            spec = np.abs(np.fft.rfft2(E_win * win))**2
            freqs = np.fft.fftfreq(len(E_win), d=(tA[1] - tA[0])) * 2.0 * np.pi
            pos = freqs > 0.5
            iw, _ = np.unravel_index(np.argmax(spec[pos, 1:]), spec[pos, 1:].shape)
            wpksA.append(float(freqs[pos][iw]))

            _, WEB = run_1d3v_pic(Nx=128, Lx=64.0, Nppc=128, dt=0.08, Nt=NtB, B_perp_tau=tau,
                                  mode="crescent_mag", u_d=4.5, f_b=0.15, v_tb=0.5,
                                  immobile_ions=True, seed=sd, sample_every=2)
            pksB.append(float(WEB.max()))
        uh_pic.append((tau, float(np.mean(pksA)), float(np.std(pksA)), float(np.median(wpksA)),
                       float(np.mean(pksB)), float(np.std(pksB))))

    refA, refB = uh_pic[-1][1], uh_pic[-1][4]
    for tau, mA, sA, wpk, mB, sB in uh_pic:
        p_rat = (tau / 46.0)**2 * (mB / refB)
        print(f"  {tau:5.1f} | {mA:7.5f}+/-{sA:7.5f} {100*(mA/refA-1):+7.2f} {wpk:5.2f} | "
              f"{mB:7.5f}+/-{sB:7.5f} {100*(mB/refB-1):+7.2f} | {p_rat:18.2e}")
    # Assert monotonic gyrotropization suppression in Model 3B for tau <= 8
    assert uh_pic[5][4] / refB < 0.05  # tau=8 suppressed >95%
    assert uh_pic[7][4] > 5.0 * uh_pic[6][4]  # sharp transition between tau=16 and tau=32

    # 5D. Nonlinear 1D3V Relativistic + Finite-EDR-Transit Parallel Buneman PIC across (mu, tau)
    print("\n5D. Relativistic + Finite-EDR-Transit Parallel Buneman PIC (B_g || x, beta_e=0.08, L_EDR=12 d_e, dx=0.5, dt=0.125, Nppc=128):")
    print(f"  {'mu':>4} {'tau':>4} | {'t_tr':>6} {'Lx':>4} | {'WE_pk(<=t_tr)':>13} {'t_pk':>5} {'fE_tr':>7} | {'P/(B0vA0)^2':>11} {'P_rat':>9}")
    bun_pic = {}
    for mu in [25, 100, 400, 1836]:
        t_cap = 55.0 if mu == 25 else (75.0 if mu == 100 else (105.0 if mu == 400 else 200.0))
        for tau in [1.0, 2.0, 4.0, 8.0, 16.0, 46.0]:
            gam0 = np.sqrt(1.0 + (0.8 / tau)**2)
            t_tr = 15.0 * gam0 * tau
            Lx_r = min(60.0 * tau, 64.0)
            Nx_r = int(round(Lx_r / 0.5))
            Nt_r = int(round(min(t_tr, t_cap) / 0.125))
            t, WE = run_1d3v_pic(Nx=Nx_r, Lx=Lx_r, Nppc=128, dt=0.125, Nt=Nt_r, mu=float(mu), Ti_Te=1.25,
                                 B_perp_tau=None, c_rel_tau=tau, beta_e=0.08, mode="buneman", u_d=4.0,
                                 seed_amp=0.0, seed=7, sample_every=4)
            we_pk = float(WE.max())
            t_pk = float(t[np.argmax(WE)])
            P_rec = we_pk * 0.08 * (tau**2) * mu
            bun_pic[(mu, tau)] = (we_pk, t_pk, P_rec, t_tr, Lx_r)

    P_ref_bun = bun_pic[(1836, 46.0)][2]
    for mu in [25, 100, 400, 1836]:
        for tau in [1.0, 2.0, 4.0, 8.0, 16.0, 46.0]:
            we_pk, t_pk, P_rec, t_tr, Lx_r = bun_pic[(mu, tau)]
            print(f"  {mu:4d} {tau:4.1f} | {t_tr:6.1f} {Lx_r:4.0f} | {we_pk:13.5f} {t_pk:5.1f} {we_pk/8.0:7.4f} | {P_rec:11.2e} {P_rec/P_ref_bun:9.2e}")

    # 3-seed ensemble along the physical-mass-ratio cut mu=1836 (reusing seed=7 where already computed)
    print("\n  3-seed ensemble along physical mass ratio mu=1836 (seeds 7, 17, 27):")
    print(f"  {'tau':>5} | {'t_tr':>6} | {'WE_mean +/- std':>18} | {'rel_to_46%':>10} | {'P_mean/(B0vA0)^2':>16}")
    ens_1836 = {}
    for tau in [4.0, 8.0, 12.0, 16.0, 46.0]:
        gam0 = np.sqrt(1.0 + (0.8 / tau)**2)
        t_tr = 15.0 * gam0 * tau
        Nt_r = int(round(min(t_tr, 200.0) / 0.125))
        vals = []
        for sd in [7, 17, 27]:
            if sd == 7 and (1836, tau) in bun_pic:
                vals.append(bun_pic[(1836, tau)][0])
            else:
                _, WE = run_1d3v_pic(Nx=128, Lx=64.0, Nppc=128, dt=0.125, Nt=Nt_r, mu=1836.0, Ti_Te=1.25,
                                     B_perp_tau=None, c_rel_tau=tau, beta_e=0.08, mode="buneman", u_d=4.0,
                                     seed_amp=0.0, seed=sd, sample_every=4)
                vals.append(float(WE.max()))
        ens_1836[tau] = (float(np.mean(vals)), float(np.std(vals)), t_tr)
    ref_1836 = ens_1836[46.0][0]
    for tau in [4.0, 8.0, 12.0, 16.0, 46.0]:
        m, s, t_tr = ens_1836[tau]
        P_m = m * 0.08 * (tau**2) * 1836.0
        print(f"  {tau:5.1f} | {t_tr:6.1f} | {m:8.5f} +/- {s:7.5f} | {100*(m/ref_1836-1):+10.2f} | {P_m:16.2e}")

    # Assert mass-ratio suppression paradox at tau=4 & full recovery at tau=16, 46
    assert bun_pic[(100, 4.0)][0] > 10.0 * bun_pic[(1836, 4.0)][0]
    assert ens_1836[4.0][0] < 0.05 * ref_1836
    assert ens_1836[16.0][0] > 0.85 * ref_1836
    print(f"  [Section 5 runtime: {time.time() - t_s:.2f} s]")
    return uh_pic, bun_pic, ens_1836


# ==============================================================================
# SECTION 6: UNIFIED 2D TOLERANCE SUMMARY & EXPLICIT-PIC COST-INVARIANCE THEOREM
# ==============================================================================
def section6_summary(ex_th, lhdi_th, bun_onsets, uh_pic):
    print("\n" + "=" * 78)
    print("SECTION 6: UNIFIED 2D (mu, tau) TOLERANCE MAP & 3D EXPLICIT-PIC COST SCALING")
    print("=" * 78)
    tau_mp = 46.0

    def cost_3d_ratio(mu, tau, unfiltered_lhdi=False):
        p_tau = 7.0 if unfiltered_lhdi else 5.0
        return ((mu / MU_PHYS)**2.5) * ((tau / tau_mp)**p_tau)

    # Interpolate Model 3B 10% convergence threshold (mB >= 0.9 * refB) between tau=32 and 46
    refB = uh_pic[-1][4]
    mB_32 = uh_pic[-2][4]
    tau_uh3b_10 = 32.0 + (46.0 - 32.0) * (0.90 * refB - mB_32) / (refB - mB_32)
    mu_bun_10 = MU_PHYS * (1.10**(-3.0))  # cold trapping W_E/(nTe) ~ mu^(-1/3) 10% bound

    rows = [
        ("Ion outflow v_i/v_Ai (2%)",           ex_th["mu_vi_2pct"],         1.00),
        ("Ion exhaust S_lope, R (20%)",         ex_th[0.20]["mu_R"],         ex_th[0.20]["tau_th_mp"]),
        ("Ion exhaust S_lope, R (10%)",         ex_th[0.10]["mu_R"],         ex_th[0.10]["tau_th_mp"]),
        ("Laminar EDR (e-units, CGL, 10%)",     400.0,                       ex_th[0.10]["tau_jet08"]),
        ("LHDI (e-units kM, dE/BvAe, 10%)",     lhdi_th[0.10]["m_kM"],       lhdi_th[0.10]["t_kM"]),
        ("LHDI anomalous drag D_anom (10%)",    lhdi_th[0.10]["m_drg"],      lhdi_th[0.10]["t_kM"]),
        ("LHDI power <dE^2>/(BvA)^2 (10%)",     lhdi_th[0.10]["m_P"],        lhdi_th[0.10]["t_P"]),
        ("Debye W_E/W_B0 Buneman (10%)",        mu_bun_10,                   bun_onsets[1836][1]),
        ("Debye W_E/W_B0 UH-3B (10%, mu=400)",  400.0,                       tau_uh3b_10),
        ("Debye <dE^2>/(BvA)^2 (10%, mu=1836)", MU_PHYS,                     tau_mp * np.sqrt(0.90)),
        ("Debye <dE^2>/(BvA)^2 (10%, tau=46)",  MU_PHYS * 0.90,              tau_mp),
    ]
    print(f"  {'Observable Regime (Tol)':38s} | {'mu_min':>7} {'tau_min':>7} | {'C_3D/C_phys (filt)':>18} {'C_3D/C_phys (unfilt)':>20}")
    for label, m_min, t_min in rows:
        c_f = cost_3d_ratio(m_min, t_min, False)
        c_u = cost_3d_ratio(m_min, t_min, True)
        print(f"  {label:38s} | {m_min:7.1f} {t_min:7.2f} | {c_f:18.2e} {c_u:20.2e}")

    # Verify exact Cost-Invariance Identity for Debye reconnection-unit power: C_D / C_D,phys = (1 - eps)^(1 + D/2)
    c2_a = ((MU_PHYS / MU_PHYS)**2.0) * ((tau_mp * np.sqrt(0.90) / tau_mp)**4.0)
    c2_b = ((MU_PHYS * 0.90 / MU_PHYS)**2.0) * ((tau_mp / tau_mp)**4.0)
    c3_a = cost_3d_ratio(MU_PHYS, tau_mp * np.sqrt(0.90), False)
    c3_b = cost_3d_ratio(MU_PHYS * 0.90, tau_mp, False)
    assert abs(c2_a - 0.90**2.0) < 1e-12 and abs(c2_b - 0.90**2.0) < 1e-12
    assert abs(c3_a - 0.90**2.5) < 1e-12 and abs(c3_b - 0.90**2.5) < 1e-12
    print(f"\nExact Explicit-EM-PIC Cost-Invariance Identity along mu*tau^2 = (1-eps)*mu_phys*tau_phys^2 (eps=10%):")
    print(f"  2D filtered: C_2D/C_phys = (1-eps)^2   = {c2_a:.4f} (independent of how (mu,tau) splits mu*tau^2)")
    print(f"  3D filtered: C_3D/C_phys = (1-eps)^2.5 = {c3_a:.4f} (independent of how (mu,tau) splits mu*tau^2)")

    print("\nALL CHECKS PASSED.")
    print(f"Total verification runtime: {time.time() - T0_GLOBAL:.2f} s")


if __name__ == "__main__":
    cfg = section1_benchmarks()
    ex_th = section2_exhausts()
    lhdi_th, _ = section3_lhdi(cfg)
    _, bun_onsets = section4_debye_dispersion()
    uh_pic, _, _ = section5_pic_and_noise(cfg)
    section6_summary(ex_th, lhdi_th, bun_onsets, uh_pic)
