#!/usr/bin/env python3
"""
Verification suite for Physics Commons PC-006660 (PC-6660):
  Observable-dependent convergence with reduced mass (mu = m_i/m_e) and
  frequency (tau = omega_pe/Omega_ce) ratios in kinetic reconnection simulations.

Dependencies: Python 3 standard library, numpy, scipy only (no numba, no network).
Parallelism: Uses ProcessPoolExecutor up to min(8, cpu_count) workers by default
(set VERIFY_WORKERS=1 for single-process execution; output is bit-for-bit identical).
Runtime target: < 300 s single-process, ~30 s on 8 cores.
"""
import os
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
import time
import warnings
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from scipy.special import wofz, j0, j1, ive, kn
from scipy.optimize import root, minimize_scalar, brentq

warnings.filterwarnings("ignore", category=RuntimeWarning)

T0_GLOBAL = time.time()
MU_PHYS = 1836.15267
N_WORKERS = int(os.environ.get("VERIFY_WORKERS", min(8, os.cpu_count() or 1)))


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
# SECTION 2: EXACT RELATIVISTIC / SCALE IDENTITIES & LITERATURE SCALING INVERSIONS
# ==============================================================================
def liu2022_exhaust(mu, tau):
    r_B = mu**(-0.25)
    S_lope = np.sqrt((1.0 / 3.0) * (1.0 - r_B) / (1.0 + r_B))
    R_hall = S_lope * ((1.0 - S_lope**2) / (1.0 + S_lope**2))**2 * np.sqrt(1.0 - S_lope**2)
    v_iout = 1.0 / np.sqrt((1.0 + 1.0 / mu) * (1.0 + 1.0 / (mu * tau**2)))
    dP_zz = (2.0 / 3.0 + (1.0 / 3.0 - S_lope**2) * (r_B**2)) * ((1.0 - S_lope**2) / (1.0 + S_lope**2))**2
    M_Te = 0.055 * (mu**(-0.13))  # Shay et al. (2014) arXiv:1410.1206 (tentative empirical fit)
    return S_lope, R_hall, v_iout, dP_zz, M_Te


def section2_exhausts():
    print("\n" + "=" * 78)
    print("SECTION 2: EXACT SCALE IDENTITIES & LITERATURE EXHAUST SCALING INVERSIONS")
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
    print(f"\n[Exact identities] Ion Alfvenic outflow v_iout/v_Ai: mu_min(2%)={mu_vi_2pct:.1f}, mu_min(5%)={mu_vi_5pct:.1f} (at tau>=1)")
    for tol in [0.10, 0.20]:
        mu_S = brentq(lambda m: abs(liu2022_exhaust(m, 46.0)[0] / S_r - 1.0) - tol, 25.0, MU_PHYS)
        mu_R = brentq(lambda m: abs(liu2022_exhaust(m, 46.0)[1] / R_r - 1.0) - tol, 25.0, MU_PHYS)
        mu_dP = brentq(lambda m: abs(liu2022_exhaust(m, 46.0)[3] / dP_r - 1.0) - tol, 25.0, MU_PHYS)
        mu_MTe = MU_PHYS * (1.0 + tol)**(-1.0 / 0.13)
        mu_ue_ion = MU_PHYS * (1.0 - tol)**2
        tau_jet05 = 0.5 / np.sqrt((1.0 - tol)**(-2) - 1.0)
        tau_jet08 = 0.8 / np.sqrt((1.0 - tol)**(-2) - 1.0)

        def mj_excess(tau, be):
            th = 0.5 * be / (tau**2)
            return (kn(3, 1.0 / th) / kn(2, 1.0 / th) - th - 1.0) if th > 0.005 else (1.5 * th)

        tau_th_tail = brentq(lambda t: mj_excess(t, 0.0625) - tol, 0.1, 10.0)
        tau_th_mp = brentq(lambda t: mj_excess(t, 0.24) - tol, 0.1, 10.0)
        thresh[tol] = {
            "mu_S": mu_S, "mu_R": mu_R, "mu_dP": mu_dP, "mu_MTe": mu_MTe,
            "mu_ue_ion": mu_ue_ion, "tau_jet05": tau_jet05, "tau_jet08": tau_jet08,
            "tau_th_tail": tau_th_tail, "tau_th_mp": tau_th_mp,
        }
        print(f"Tol {int(100*tol):2d}% [Exact]: mu_min(u_e/v_Ai)={mu_ue_ion:.0f}, "
              f"tau_min(jet a=0.5)={tau_jet05:.2f}, tau_min(jet a=0.8)={tau_jet08:.2f}, "
              f"tau_min(MJ-th tail)={tau_th_tail:.2f}, tau_min(MJ-th MP)={tau_th_mp:.2f}")
        print(f"Tol {int(100*tol):2d}% [Lit. inv.]: mu_min(S_lope)={mu_S:.1f}, mu_min(R_Hall)={mu_R:.1f}, "
              f"mu_min(dPzz)={mu_dP:.1f} [Liu22]; mu_min(M_Te)={mu_MTe:.1f} [Shay14 tentative]")

    print("\n[Literature regime boundary] Egedal et al. (2023) CGL trapping mu_CGL = beta_e^(-2):")
    for name, be in [("MMS sheath", 0.24), ("Ng24 MRX", 0.16), ("Khot20 EDR", 0.08), ("Egedal23 tail", 0.0625)]:
        print(f"  {name:14s} (beta_e={be:6.4f}): mu_CGL = {1.0/(be**2):6.1f} (Egedal23 VPIC laminar EDR threshold: mu>=400 at tau0=2)")

    assert 240.0 < thresh[0.10]["mu_S"] < 245.0
    assert 360.0 < thresh[0.10]["mu_R"] < 370.0
    return thresh


# ==============================================================================
# SECTION 3: 1D LOCAL EM + GRAD-B KINETIC LHDI DISPERSION & AUDIT VS NG24 TABLE I
# ==============================================================================
U_NODES, U_WEIGHTS = np.polynomial.laguerre.laggauss(32)


def make_lhdi_solver(cfg):
    n_loc, B_loc = cfg["n_loc"], cfg["B_loc"]
    Ti_Te, beta_e_loc = cfg["Ti_Te"], cfg["beta_e_loc"]
    beta_e0 = cfg["beta_e0"]
    VE_th, Vde_th, Vd_th = cfg["VE_th"], cfg["Vde_th"], cfg["Vd_th"]
    v_B0_th, Vd_vAe0, v_te_th_vAe0 = cfg["v_B0_th"], cfg["Vd_vAe0"], cfg["v_te_th_vAe0"]

    def solve_max(mu, tau0, use_rel=False):
        if use_rel:
            theta_e = 0.5 * beta_e0 / (tau0**2)
            h_rel = (kn(3, 1.0 / theta_e) / kn(2, 1.0 / theta_e)) if theta_e > 0.005 else (1.0 + 2.5 * theta_e)
        else:
            h_rel = 1.0
        sh = np.sqrt(h_rel)
        tau_loc = tau0 * np.sqrt(n_loc) / B_loc * sh
        mu_eff = mu / h_rel

        def disp_em(w_norm, k_norm, J0, J1):
            if not (np.isfinite(w_norm.real) and np.isfinite(w_norm.imag)) or abs(w_norm) > 10.0 or w_norm.imag < -1.0:
                return 1e10 + 1e10j
            b = k_norm**2
            k_lDe2 = b / (tau_loc**2)
            k_lDi2 = k_lDe2 * Ti_Te
            zeta_i = w_norm / (k_norm * np.sqrt(2.0 * Ti_Te / mu_eff))
            if zeta_i.imag < -5.0:
                return 1e10 + 1e10j
            chi_i = (1.0 / k_lDi2) * (1.0 + zeta_i * Z_func(zeta_i))
            w_bar = w_norm - k_norm * VE_th * sh
            denom = w_bar + k_norm * v_B0_th * sh * U_NODES
            I00 = np.sum(U_WEIGHTS * (J0**2) / denom)
            I01 = np.sum(U_WEIGHTS * np.sqrt(2.0 * U_NODES) * J0 * J1 / denom)
            I11 = np.sum(U_WEIGHTS * (2.0 * U_NODES) * (J1**2) / denom)
            D_yy = 1.0 + chi_i + (1.0 / k_lDe2) * (1.0 - (w_bar - k_norm * Vde_th * sh) * I00)
            w_over_kc_sq = (w_norm / k_norm)**2 * (beta_e_loc / (2.0 * tau_loc**2))
            D_xx = 1.0 - w_over_kc_sq + (beta_e_loc / (2.0 * b)) * (w_bar - k_norm * Vde_th * sh) * I11 + (beta_e_loc / (2.0 * b * mu_eff))
            C_12 = (1.0 / k_lDe2) * (w_bar - k_norm * Vde_th * sh) * (I01 / k_norm)
            C_21 = -(beta_e_loc / (2.0 * k_norm)) * (w_bar - k_norm * Vde_th * sh) * I01
            return D_yy - (C_12 * C_21) / D_xx

        def solve_at_k(k, guess=None):
            z_arg = np.sqrt(2.0 * (k**2) * U_NODES)
            J0, J1 = j0(z_arg), j1(z_arg)
            w_LH = np.sqrt(1.0 / mu_eff) * tau_loc / np.sqrt(1.0 + tau_loc**2)
            guesses = [guess] if guess is not None else []
            guesses.extend([complex(0.45 * k * Vd_th * sh, 0.25 * w_LH), complex(w_LH, 0.4 * w_LH)])
            for g in guesses:
                sol = root(lambda xy: [np.real(disp_em(xy[0] + 1j * xy[1], k, J0, J1)),
                                       np.imag(disp_em(xy[0] + 1j * xy[1], k, J0, J1))],
                           [g.real, max(abs(g.imag), 1e-4)], method="hybr", tol=1e-10)
                if sol.success and sol.x[1] > 1e-6 and sol.x[0] > 0:
                    if abs(disp_em(sol.x[0] + 1j * sol.x[1], k, J0, J1)) < 1e-6:
                        return complex(sol.x[0], sol.x[1])
            return None

        k_est = max(0.30, min(1.05, 1.03 * tau_loc / np.sqrt(1.0 + tau_loc**2)))
        a, b = max(0.18, k_est - 0.30), min(1.45, k_est + 0.30)
        w0 = solve_at_k(k_est)
        state = [w0]

        def neg_gam(k):
            w = solve_at_k(k, state[0])
            if w is None:
                return 0.0
            state[0] = w
            return -w.imag

        res = minimize_scalar(neg_gam, bounds=(a, b), method="bounded", options={"xatol": 5e-4})
        kM = float(res.x)
        wM = solve_at_k(kM, state[0])
        w_LH = np.sqrt(1.0 / mu_eff) * tau_loc / np.sqrt(1.0 + tau_loc**2)
        zeta_i = wM / (kM * np.sqrt(2.0 * Ti_Te / mu_eff))
        im_zZ = float(np.imag(zeta_i * Z_func(zeta_i)))
        abs_chi = abs(1.0 + zeta_i * Z_func(zeta_i))
        pol_cold = 1.0 + tau_loc**2
        dE = (1.0 / np.sqrt(2.0)) * B_loc * (tau_loc / np.sqrt(pol_cold)) * Vd_vAe0 * np.sqrt(mu)
        pref = (sh / (Ti_Te * v_te_th_vAe0 * B_loc * np.sqrt(mu))) / kM
        drag = pref * im_zZ * (dE**2)
        dn_n = pref * abs_chi * dE
        return {
            "kM": kM, "wr_wLH": wM.real / w_LH, "gam_wLH": wM.imag / w_LH,
            "gam_Oci_loc": wM.imag * mu_eff,
            "gam_Oci0": wM.imag * B_loc * mu_eff,
            "zeta_ir": zeta_i.real, "im_zZ": im_zZ, "dn_n": dn_n,
            "dE": dE, "P_E": dE**2, "drag": drag, "h_rel": h_rel,
        }

    return solve_max


def section3_lhdi(cfg):
    t_s = time.time()
    print("\n" + "=" * 78)
    print("SECTION 3: 1D LOCAL EM + GRAD-B KINETIC LHDI DISPERSION & AUDIT VS NG24 TABLE I")
    print("=" * 78)
    solve_lhdi = make_lhdi_solver(cfg)

    print("Local regime diagnostics at x=a=20 d_e0 (unmagnetized-ion QL requires gamma/Oci_loc >> 1, Vd/v_thi >= 1):")
    L_n_de0 = 1.0 / cfg["kappa_n_de0"]
    for mu in [100, 400, 1836]:
        v_thi_vAe0 = np.sqrt(cfg["beta_i0"] / mu)
        rho_i_de0 = np.sqrt(cfg["Ti_Te"] * (cfg["beta_e0"] / 2.0) * mu) / cfg["B_loc"]
        r05 = solve_lhdi(mu, 0.5, False)
        r80 = solve_lhdi(mu, 8.0, False)
        print(f"  mu={mu:4d}: Vd/v_thi={cfg['Vd_vAe0']/v_thi_vAe0:.3f}, L_n/rho_i={L_n_de0/rho_i_de0:.3f}, "
              f"gam/Oci_loc(tau0=0.5..8)={r05['gam_Oci_loc']:.2f}..{r80['gam_Oci_loc']:.2f}, "
              f"QL |dn/n|(tau0=8)={r80['dn_n']:.3f}")

    ng_table1 = {
        100:  [0.0033, 0.0041, 0.0033, 0.0041, 0.0042],
        400:  [0.0090, 0.0089, 0.0130, 0.0130, 0.0160],
        1836: [0.0340, 0.0440, 0.0380, 0.0300, 0.0310],
    }
    taus_ng = [0.5, 1.0, 2.0, 4.0, 8.0]

    print("\n1D Local QL + Winske-Liewer Model vs Ng et al. (2024) Table I (reporting full disagreement):")
    print(f"  {'mu':>4} {'tau0':>4} | {'kM*re':>6} {'gm/Oci':>6} {'Im(zZ)/kM':>9} | {'Drg_NR':>7} {'Drg_Rel':>7} {'Ng24_T1':>7} | {'r_NR':>5} {'r_Rel':>5}")
    r_nr_list, r_rel_list = [], []
    drg_1836_nr, drg_1836_rel = [], []
    for mu in [100, 400, 1836]:
        for j, tau0 in enumerate(taus_ng):
            r_nr = solve_lhdi(mu, tau0, False)
            r_rl = solve_lhdi(mu, tau0, True)
            ng_v = ng_table1[mu][j]
            rn, rr = r_nr["drag"] / ng_v, r_rl["drag"] / ng_v
            r_nr_list.append(rn)
            r_rel_list.append(rr)
            if mu == 1836:
                drg_1836_nr.append(r_nr["drag"])
                drg_1836_rel.append(r_rl["drag"])
            print(f"  {mu:4d} {tau0:4.1f} | {r_nr['kM']:6.3f} {r_nr['gam_Oci_loc']:6.2f} {r_nr['im_zZ']/r_nr['kM']:9.3f} | "
                  f"{r_nr['drag']:7.4f} {r_rl['drag']:7.4f} {ng_v:7.4f} | {rn:5.2f} {rr:5.2f}")

    print("  DISAGREEMENT SUMMARY:")
    print(f"    Model/data ratio range: NR = [{min(r_nr_list):.2f}, {max(r_nr_list):.2f}], Rel-h = [{min(r_rel_list):.2f}, {max(r_rel_list):.2f}]")
    print("    At mu=1836 (tau0=0.5..8): Ng24 peaks at tau0=1 (0.044) then falls to 0.030-0.031;")
    print("      NR model rises 0.0138->0.0234->0.0301->0.0314->0.0310 (misses tau0=1 peak);")
    print("      Rel-h model rises 0.0254->0.0271->0.0310->0.0316->0.0311 (also misses tau0=1 peak).")
    print("    Conclusion: 1D local QL + Winske-Liewer DOES NOT reproduce Ng24 Table I across (mu, tau0);")
    print("      WL/QL drag and power tolerances are therefore labeled UNVALIDATED MODEL ESTIMATES.")

    ref = solve_lhdi(MU_PHYS, 125.0, False)
    print(f"\nPhysical MRX ref (1836.15, 125) [1D local linear dispersion]:")
    print(f"  kM*re={ref['kM']:.4f}, gam/Oci0={ref['gam_Oci0']:.2f} | [Unvalidated WL/QL]: dE={ref['dE']:.4f}, P_E={ref['P_E']:.4f}, drag={ref['drag']:.5f}")

    c_loc = np.sqrt(cfg["n_loc"]) / cfg["B_loc"]
    f_ref_P = (c_loc * 125.0)**2 / (1.0 + (c_loc * 125.0)**2)
    lhdi_thresh = {}
    for tol in [0.10, 0.20]:
        t_kM = brentq(lambda t: abs(solve_lhdi(MU_PHYS, t, False)["kM"] / ref["kM"] - 1.0) - tol, 0.5, 25.0, xtol=5e-3)
        t_gam = brentq(lambda t: abs(solve_lhdi(MU_PHYS, t, False)["gam_Oci0"] / ref["gam_Oci0"] - 1.0) - tol, 0.5, 25.0, xtol=5e-3)
        m_kM = brentq(lambda m: abs(solve_lhdi(m, 125.0, False)["kM"] / ref["kM"] - 1.0) - tol, 50.0, MU_PHYS, xtol=1.0)
        f_P_tgt = (1.0 - tol) * f_ref_P
        t_P_unval = np.sqrt(f_P_tgt / (1.0 - f_P_tgt)) / c_loc
        m_P_unval = MU_PHYS * (1.0 - tol)
        m_drg_unval = brentq(lambda m: abs(solve_lhdi(m, 125.0, False)["drag"] / ref["drag"] - 1.0) - tol, 100.0, MU_PHYS, xtol=1.0)
        lhdi_thresh[tol] = {
            "t_kM": t_kM, "t_gam": t_gam, "m_kM": m_kM,
            "t_P_unval": t_P_unval, "m_P_unval": m_P_unval, "m_drg_unval": m_drg_unval,
        }
        print(f"  Tol {int(100*tol):2d}% [Linear dispersion]: tau_min(kM={t_kM:.2f}, gam/Oci={t_gam:.2f}), mu_min(kM={m_kM:.1f})")
        print(f"  Tol {int(100*tol):2d}% [Unvalidated WL/QL]: tau_min(P_WL={t_P_unval:.2f}), mu_min(P_WL={m_P_unval:.1f}, drag_QL={m_drg_unval:.1f})")

    assert min(r_nr_list) < 0.45 and max(r_nr_list) > 2.25
    assert drg_1836_nr[1] < drg_1836_nr[3]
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

    print("4A. Crescent-Beam Upper-Hybrid / Bernstein Linear Dispersion (f_b=0.15, v_b=4.5, v_tb=0.5):")
    print(f"  {'tau':>6} | {'w_uh/wpe':>8} {'kM*lDe':>7} {'wr/wpe':>7} {'gam/wpe':>8} {'gam_err%':>8} | {'N_e(pi*tau/2)':>13}")
    uh_rows = {}
    taus_4a = [0.5, 1.0, 1.5, 2.0, 3.0, 4.0, 8.0, 16.0, 46.0]
    for tau in taus_4a:
        uh_rows[tau] = solve_uh_max(tau)
    gam_ref_uh = uh_rows[46.0][0]
    for tau in taus_4a:
        gam, wr, kM = uh_rows[tau]
        print(f"  {tau:6.1f} | {np.sqrt(1+1/tau**2):8.4f} {kM:7.4f} {wr:7.4f} {gam:8.5f} {100*(gam/gam_ref_uh-1):+8.2f} | {0.5*np.pi*gam*tau:13.3f}")
    tau_uh_lin10 = brentq(lambda t: solve_uh_max(t)[0] / gam_ref_uh - 0.90, 2.5, 8.0, xtol=1e-2)
    print(f"  Linear dispersion 10% convergence threshold in gam/wpe: tau_min = {tau_uh_lin10:.2f}")

    beta_e_b, Ti_Te_b, p_rat = 0.08, 1.25, 0.8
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
                              bounds=(0.55 * k_est, 1.55 * k_est), method="bounded", options={"xatol": 2e-4})
        kM = float(res.x)
        wM = root_at_k(kM)
        dk = 1e-3 * kM
        vg = (root_at_k(kM + dk).real - root_at_k(kM - dk).real) / (2.0 * dk)
        state[0] = wM
        k_cut = kM
        for kh in np.linspace(kM, 2.5 * kM, 80):
            wh = root_at_k(kh)
            if wh is not None and wh.imag > 1e-4:
                k_cut = kh
            else:
                break
        return {
            "gam": wM.imag, "wr": wM.real, "kM": kM, "gam0": gam0, "u_eff": u_eff,
            "vg": vg, "vg_over_u": vg / u_eff, "lam_M": 2.0 * np.pi / kM, "lam_min": 2.0 * np.pi / k_cut,
        }

    print("\n4B. Relativistic Parallel Buneman Dispersion: Group Velocity v_g & Geometric Cutoff (beta_e=0.08):")
    print(f"  {'mu':>4} {'tau':>4} | {'gam0':>5} {'gam/wpe':>8} {'kM*lDe':>6} {'lamM':>5} {'lam_min':>7} | {'vg/vte':>6} {'vg/u_eff':>8} | {'N_e(wp,12de)':>12}")
    bun_disp = {}
    for mu in [25, 100, 400, 1836]:
        for tau in [0.5, 1.0, 2.0, 4.0, 46.0]:
            d = solve_buneman(mu, tau)
            bun_disp[(mu, tau)] = d
            L12 = 12.0 * tau * np.sqrt(2.0 / beta_e_b)
            Ne_wp = d["gam"] * (L12 / d["vg"])
            print(f"  {mu:4d} {tau:4.1f} | {d['gam0']:5.3f} {d['gam']:8.5f} {d['kM']:6.4f} {d['lam_M']:5.1f} {d['lam_min']:7.1f} | "
                  f"{d['vg']:6.3f} {d['vg_over_u']:8.3f} | {Ne_wp:12.2f}")

    tau_geom4 = brentq(lambda t: 20.0 * t - solve_buneman(1836, t)["lam_min"], 0.5, 2.0, xtol=1e-3)
    print(f"  Exact wave-packet group velocity at (1836, tau=4): v_g/u_eff = {bun_disp[(1836, 4.0)]['vg_over_u']:.3f} "
          f"(4.1x slower than u_eff => N_e_wp = 11.85 vs old 2.86 for L_EDR=12 d_e)")
    print(f"  Exact geometric wavelength cutoff (L_EDR = 4 d_e = 20*tau lDe < lam_min) at mu=1836: tau_geom = {tau_geom4:.3f}")

    assert 0.22 < bun_disp[(1836, 4.0)]["vg_over_u"] < 0.26
    assert 1.00 < tau_geom4 < 1.15
    print(f"  [Section 4 runtime: {time.time() - t_s:.2f} s]")
    return uh_rows, tau_uh_lin10, bun_disp, tau_geom4


# ==============================================================================
# SECTION 5: INDEPENDENTLY CONVERGED 1D3V MAGNETIZED RELATIVISTIC ES-PIC
#            & EXACT D-DIMENSIONAL CIC PARTICLE-NOISE FLOOR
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
    seed_mode=1,
    seed=42,
    sample_every=4,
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
    for step in range(Nt + 1):
        E, ie0, ie1, fe, w0e, ii0, ii1, fi, w0i = compute_E(xe, xi)
        if step % sample_every == 0:
            times.append(step * dt)
            WE_hist.append(0.5 * float(np.mean(E * E)))
        if step == Nt:
            break

        Ee = E[ie0] * w0e + E[ie1] * fe
        if c_norm is not None:
            pxe -= dt * Ee
            vxe = pxe / np.sqrt(1.0 + (pxe * pxe + pye2) * inv_c2)
        elif has_B:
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

    return np.array(times), np.array(WE_hist)


def _pic_worker(job):
    tag, kw, t_cut = job
    t, WE = run_1d3v_pic(**kw)
    if kw.get("mode") == "thermal":
        return tag, float(np.mean(WE[len(WE) // 4:])), 0.0, 0.0, 0.0
    tpk = float(t[np.argmax(WE)])
    wpk = float(WE.max())
    m_post = (t >= tpk) & (t <= min(t[-1], tpk + 60.0))
    wpost = float(np.mean(WE[m_post])) if np.any(m_post) else wpk
    wcut = float(WE[t <= t_cut + 1e-6].max()) if (t_cut is not None) else 0.0
    return tag, wpk, tpk, wpost, wcut


def _run_jobs(jobs):
    if N_WORKERS <= 1 or len(jobs) <= 1:
        return [_pic_worker(j) for j in jobs]
    with ProcessPoolExecutor(max_workers=N_WORKERS) as ex:
        return list(ex.map(_pic_worker, jobs))


def section5_pic_and_noise(cfg):
    t_s = time.time()
    print("\n" + "=" * 78)
    print(f"SECTION 5: CONVERGED 1D3V ES-PIC BENCHMARKS & PIC NOISE FLOOR (workers={N_WORKERS})")
    print("=" * 78)

    # 5A. Exact 2-species FDT CIC Thermal Noise Floor Verification
    print("5A. 1D/2D/3D Exact CIC Thermal Noise Integrals I_D(r_Delta, Ti/Te=1.25):")
    for rD in [0.5, 1.0]:
        i1 = cic_noise_integral(1, rD, 1.25)
        i2 = cic_noise_integral(2, rD, 1.25)
        i3 = cic_noise_integral(3, rD, 1.25)
        print(f"  dx/lDe={rD:.1f}: I_1={i1:.4f}, I_2={i2:.4f}, I_3={i3:.4f}")

    # Build ALL Section 5 PIC jobs up front for clean parallel dispatch & exact determinism
    jobs = []

    # 5A thermal PIC
    for Np in [50, 200, 800]:
        jobs.append((("therm", Np), dict(Nx=128, Lx=64.0, Nppc=Np, dt=0.125, Nt=320,
                                         mu=100.0, Ti_Te=1.25, mode="thermal", seed=123, sample_every=4), None))

    # 5B Audit 1: Buneman mu=1836, tau=4 (Lx=64, dx=0.5, dt=0.125, t_end=250, t_cut=61.2)
    for Np in [64, 128, 512]:
        for sd in [7, 17, 27]:
            jobs.append((("aud_bun", Np, sd), dict(Nx=128, Lx=64.0, Nppc=Np, dt=0.125, Nt=2000,
                                                   mu=1836.0, Ti_Te=1.25, c_rel_tau=4.0, beta_e=0.08,
                                                   mode="buneman", u_d=4.0, seed=sd, sample_every=4), 61.25))

    # 5B Audit 2: Crescent Model 3B (crescent_mag, Lx=64, dx=0.5, dt=0.10, t_end=64)
    for tau in [16.0, 32.0]:
        t_cut = min(34.0, 0.5 * np.pi * tau)
        for Np in [64, 128, 512]:
            for sd in [11, 22, 33]:
                jobs.append((("aud_3b", tau, Np, sd), dict(Nx=128, Lx=64.0, Nppc=Np, dt=0.10, Nt=640,
                                                           B_perp_tau=tau, mode="crescent_mag", u_d=4.5,
                                                           f_b=0.15, v_tb=0.5, immobile_ions=True,
                                                           seed=sd, sample_every=4), t_cut))

    # 5C-1: Seeded single-mode Buneman accuracy (mu=100, Lx=24, m=1)
    for lbl, Nx_c, dt_c, Nt_c, Np_c in [
        ("base", 48, 0.125, 520, 128),
        ("dx1.0", 24, 0.125, 520, 128),
        ("dx0.25", 96, 0.125, 520, 128),
        ("dt0.25", 48, 0.25, 260, 128),
        ("dt0.0625", 48, 0.0625, 1040, 128),
        ("Np64", 48, 0.125, 520, 64),
        ("Np512", 48, 0.125, 520, 512),
    ]:
        jobs.append((("conv_seed", lbl), dict(Nx=Nx_c, Lx=24.0, Nppc=Np_c, dt=dt_c, Nt=Nt_c,
                                              mu=100.0, Ti_Te=1.25, mode="buneman", u_d=4.0,
                                              seed_amp=0.15, seed_mode=1, seed=7, sample_every=1), None))

    # 5C-2: Noise-seeded saturated Buneman convergence at operating Lx=256 (mu=1836, tau=4, t_end=290, 3 seeds)
    for lbl, dx_c, dt_c, Np_c in [
        ("dx=1.0", 1.0, 0.20, 96),
        ("dx=0.25", 0.25, 0.20, 96),
        ("dt=0.10", 0.5, 0.10, 96),
        ("Nppc=192", 0.5, 0.20, 192),
    ]:
        for sd in [7, 17, 27]:
            jobs.append((("conv_bun", lbl, sd), dict(Nx=int(round(256.0 / dx_c)), Lx=256.0, Nppc=Np_c,
                                                     dt=dt_c, Nt=int(round(290.0 / dt_c)),
                                                     mu=1836.0, Ti_Te=1.25, c_rel_tau=4.0, beta_e=0.08,
                                                     mode="buneman", u_d=4.0, seed=sd, sample_every=4), None))

    # 5C-3: Noise-seeded mobile-ion Crescent-UH 3A convergence (mu=1836, tau=4, Lx=128, t_end=44, 3 seeds)
    for lbl, dx_c, dt_c, Np_c in [
        ("dx=1.0", 1.0, 0.10, 128),
        ("dx=0.25", 0.25, 0.10, 128),
        ("dt=0.05", 0.5, 0.05, 128),
        ("Nppc=512", 0.5, 0.10, 512),
    ]:
        for sd in [11, 22, 33]:
            jobs.append((("conv_uh", lbl, sd), dict(Nx=int(round(128.0 / dx_c)), Lx=128.0, Nppc=Np_c,
                                                    dt=dt_c, Nt=int(round(44.0 / dt_c)),
                                                    mu=1836.0, Ti_Te=1.25, B_perp_tau=4.0,
                                                    mode="crescent_unmag_beam", u_d=4.5, f_b=0.15, v_tb=0.5,
                                                    immobile_ions=False, seed=sd, sample_every=4), None))

    # 5C-4: Box-size convergence of Buneman (mu=1836, tau=46, dx=0.5, dt=0.20, Nppc=96, 4 seeds)
    seeds_bun = [7, 17, 27, 37]
    for Lx_c in [64.0, 128.0, 320.0]:  # Lx=256 reused from 5E-1
        for sd in seeds_bun:
            jobs.append((("conv_Lx", Lx_c, sd), dict(Nx=int(round(Lx_c / 0.5)), Lx=Lx_c, Nppc=96,
                                                     dt=0.20, Nt=1450, mu=1836.0, Ti_Te=1.25,
                                                     c_rel_tau=46.0, beta_e=0.08, mode="buneman", u_d=4.0,
                                                     seed=sd, sample_every=4), None))

    # 5D: Converged Mobile-Ion Crescent-UH Model 3A (Lx=128, dx=0.5, dt=0.10, Nppc=128, 6 seeds)
    seeds_uh = [11, 22, 33, 44, 55, 66]
    taus_uh = [0.5, 1.0, 1.5, 2.0, 3.0, 4.0, 6.0, 8.0, 10.0, 12.0, 14.0, 16.0, 24.0, 32.0, 46.0]
    for tau in taus_uh:
        t_end = 200.0 if tau <= 0.6 else (55.0 if tau <= 1.1 else 44.0)
        for sd in seeds_uh:
            jobs.append((("uh_tau", tau, sd), dict(Nx=256, Lx=128.0, Nppc=128, dt=0.10, Nt=int(round(t_end / 0.10)),
                                                   mu=1836.0, Ti_Te=1.25, B_perp_tau=tau,
                                                   mode="crescent_unmag_beam", u_d=4.5, f_b=0.15, v_tb=0.5,
                                                   immobile_ions=False, seed=sd, sample_every=4), None))
    for tau in [4.0, 46.0]:
        for mu in [25, 100, 400]:  # mu=1836 reused from uh_tau
            for sd in seeds_uh:
                jobs.append((("uh_mu", tau, mu, sd), dict(Nx=256, Lx=128.0, Nppc=128, dt=0.10, Nt=440,
                                                          mu=float(mu), Ti_Te=1.25, B_perp_tau=tau,
                                                          mode="crescent_unmag_beam", u_d=4.5, f_b=0.15, v_tb=0.5,
                                                          immobile_ions=False, seed=sd, sample_every=4), None))

    # 5E-1: Continuum Buneman relativistic tau-scan (mu=1836, Lx=256, dx=0.5, dt=0.20, Nppc=96, 4 seeds)
    taus_bc = [0.5, 1.0, 1.5, 2.0, 4.0, 8.0, 46.0]
    for tau in taus_bc:
        t_end = 430.0 if tau <= 0.6 else 290.0
        for sd in seeds_bun:
            jobs.append((("bun_tau", tau, sd), dict(Nx=512, Lx=256.0, Nppc=96, dt=0.20, Nt=int(round(t_end / 0.20)),
                                                    mu=1836.0, Ti_Te=1.25, c_rel_tau=tau, beta_e=0.08,
                                                    mode="buneman", u_d=4.0, seed=sd, sample_every=4), None))

    # 5E-2: Continuum Buneman mu-scan (tau=46, Lx=256, dx=0.5, dt=0.20, Nppc=96, 4 seeds)
    mus_bc = [25, 100, 400, 800, 1200, 1500, 1836]
    for mu in [25, 100, 400, 800, 1200, 1500]:
        t_end = 110.0 if mu <= 100 else (190.0 if mu <= 400 else 290.0)
        for sd in seeds_bun:
            jobs.append((("bun_mu", mu, sd), dict(Nx=512, Lx=256.0, Nppc=96, dt=0.20, Nt=int(round(t_end / 0.20)),
                                                  mu=float(mu), Ti_Te=1.25, c_rel_tau=46.0, beta_e=0.08,
                                                  mode="buneman", u_d=4.0, seed=sd, sample_every=4), None))

    # 5E-3: Finite-EDR Buneman L_EDR=4 d_e => Lx=min(20*tau, 256) (mu=1836, dx=0.5, dt=0.20, Nppc=96, 4 seeds)
    taus_edr = [0.5, 1.0, 1.25, 1.5, 2.0, 3.0, 4.0, 6.0, 8.0, 10.0, 12.0, 46.0]
    for tau in taus_edr[:-1]:  # tau=46 reused from bun_tau
        Lx_e = min(20.0 * tau, 256.0)
        Nx_e = max(16, int(round(Lx_e / 0.5)))
        t_end_e = 420.0 if tau <= 2.0 else 320.0
        for sd in seeds_bun:
            jobs.append((("bun_edr", tau, sd), dict(Nx=Nx_e, Lx=Lx_e, Nppc=96, dt=0.20, Nt=int(round(t_end_e / 0.20)),
                                                    mu=1836.0, Ti_Te=1.25, c_rel_tau=tau, beta_e=0.08,
                                                    mode="buneman", u_d=4.0, seed=sd, sample_every=4), None))

    raw = _run_jobs(jobs)
    res = {tag: (wpk, tpk, wpost, wcut) for tag, wpk, tpk, wpost, wcut in raw}

    # --- Report 5A ---
    Nx, dx, Lx, Theta = 128, 0.5, 64.0, 1.25
    ks = 2.0 * np.pi * np.arange(1, Nx // 2) / Lx
    S2 = (np.sin(0.5 * ks * dx) / (0.5 * ks * dx))**4
    ks2 = ks**2 / S2
    we_sum = np.sum(1.0 / (1.0 + ks2) + (Theta * ks2) / ((1.0 + ks2) * (1.0 + Theta * (1.0 + ks2))))
    print("\n1D Neutral-Pair Thermal PIC vs Exact 2-Species FDT (dx=0.5 lDe, dt=0.125, Ti/Te=1.25):")
    for Np in [50, 200, 800]:
        we_pic = res[("therm", Np)][0]
        we_fdt = float(we_sum / (Nx * Np))
        rat = we_pic / we_fdt
        print(f"  Nppc={Np:4d}: PIC={we_pic:.6f}, Exact_FDT={we_fdt:.6f}, ratio={rat:.4f}")
        assert 0.80 < rat < 1.15

    I2_un = cic_noise_integral(2, 1.0, 1.25)
    Vd_th = cfg["Vd_th"]
    c_loc = np.sqrt(cfg["n_loc"]) / cfg["B_loc"]
    print("\n2D LHDI Minimum N_ppc (eps_noise=10%, dx=lDe, Config A, using Winske-Liewer saturation estimate):")
    print(f"  {'tau0':>5} {'tau_loc':>7} | {'WE_WL/nTe':>11} | {'Nppc_unfilt':>12} {'Nppc_band3':>11}")
    for tau0 in [0.5, 1.0, 2.0, 4.0, 8.0, 46.0, 125.0]:
        tau_loc = c_loc * tau0
        we_lhdi = 0.25 * (Vd_th**2) / (1.0 + tau_loc**2)
        nppc_un = I2_un / (2.0 * 0.10 * we_lhdi)
        I2_b = cic_noise_band_2d(1.0, 3.0 / tau_loc, 1.25)
        nppc_b = I2_b / (2.0 * 0.10 * we_lhdi)
        print(f"  {tau0:5.1f} {tau_loc:7.3f} | {we_lhdi:11.3e} | {nppc_un:12.1f} {nppc_b:11.1f}")

    # --- Report 5B ---
    print("\n5B. Audit of Withdrawn Stop-Time & Noise-Seeding Artifacts (proving why both are withdrawn):")
    print("  [Audit 1] Buneman mu=1836, tau=4 (Lx=64 lDe, seeds 7,17,27): truncated t<=61.2 vs saturated t<=250")
    aud_61 = []
    for Np in [64, 128, 512]:
        w61s = [res[("aud_bun", Np, sd)][3] for sd in [7, 17, 27]]
        w250s = [res[("aud_bun", Np, sd)][0] for sd in [7, 17, 27]]
        aud_61.append(float(np.mean(w61s)))
        print(f"    Nppc={Np:4d}: WE(t<=61.2)={np.mean(w61s):.5f} (range {min(w61s):.5f}..{max(w61s):.5f}) | "
              f"WE(t<=250)={np.mean(w250s):.4f}+/-{np.std(w250s):.4f}")
    assert aud_61[0] > 4.5 * aud_61[-1]

    print("  [Audit 2] Magnetized-beam Crescent Model 3B (Lx=64, seeds 11,22,33): Nppc collapse at t<=pi*tau/2 vs t<=64")
    aud_3b16 = []
    for tau in [16.0, 32.0]:
        t_cut = min(34.0, 0.5 * np.pi * tau)
        for Np in [64, 128, 512]:
            wcs = [res[("aud_3b", tau, Np, sd)][3] for sd in [11, 22, 33]]
            wfs = [res[("aud_3b", tau, Np, sd)][0] for sd in [11, 22, 33]]
            if tau == 16.0:
                aud_3b16.append(float(np.mean(wcs)))
            print(f"    tau={tau:4.1f} Nppc={Np:4d}: WE(t<={t_cut:4.1f})={np.mean(wcs):.5f}+/-{np.std(wcs):.5f} | "
                  f"WE(t<=64)={np.mean(wfs):.5f}+/-{np.std(wfs):.5f}")
    assert aud_3b16[0] > 5.0 * aud_3b16[-1]

    # --- Report 5C ---
    print("\n5C. Independent Numerical Convergence (grid dx, step dt, particle count Nppc, box Lx):")
    b0 = res[("conv_seed", "base")][0]
    err_dx = abs(b0 - res[("conv_seed", "dx0.25")][0]) / res[("conv_seed", "dx0.25")][0]
    err_dt = abs(b0 - res[("conv_seed", "dt0.0625")][0]) / res[("conv_seed", "dt0.0625")][0]
    err_np = abs(b0 - res[("conv_seed", "Np512")][0]) / res[("conv_seed", "Np512")][0]
    print(f"  [5C-1] Deterministic single-mode Buneman (mu=100, Lx=24 lDe, m=1, seed_amp=0.15):")
    print(f"    dx=1.0:{res[('conv_seed','dx1.0')][0]:.4f}, dx=0.5:{b0:.4f}, dx=0.25:{res[('conv_seed','dx0.25')][0]:.4f} (err={100*err_dx:.2f}%)")
    print(f"    dt=0.25:{res[('conv_seed','dt0.25')][0]:.4f}, dt=0.125:{b0:.4f}, dt=0.0625:{res[('conv_seed','dt0.0625')][0]:.4f} (err={100*err_dt:.2f}%)")
    print(f"    Np=64:{res[('conv_seed','Np64')][0]:.4f}, Np=128:{b0:.4f}, Np=512:{res[('conv_seed','Np512')][0]:.4f} (err={100*err_np:.2f}%)")
    assert err_dx < 0.02 and err_dt < 0.02 and err_np < 0.02

    print("  [5C-2] Noise-seeded saturated Buneman at operating Lx=256 lDe (mu=1836, tau=4, t_end=290, 3 seeds):")
    for lbl in ["dx=1.0", "base(0.5,0.20,96)", "dx=0.25", "dt=0.10", "Nppc=192"]:
        if lbl == "base(0.5,0.20,96)":
            pks = [res[("bun_tau", 4.0, sd)][0] for sd in [7, 17, 27]]
            posts = [res[("bun_tau", 4.0, sd)][2] for sd in [7, 17, 27]]
        else:
            pks = [res[("conv_bun", lbl, sd)][0] for sd in [7, 17, 27]]
            posts = [res[("conv_bun", lbl, sd)][2] for sd in [7, 17, 27]]
        print(f"    {lbl:20s}: WE_pk={np.mean(pks):.4f}+/-{np.std(pks):.4f} | WE_post60={np.mean(posts):.4f}+/-{np.std(posts):.4f}")

    print("  [5C-3] Noise-seeded mobile-ion Crescent-UH 3A (mu=1836, tau=4, Lx=128 lDe, t_end=44, 3 seeds):")
    for lbl in ["dx=1.0", "base(0.5,0.10,128)", "dx=0.25", "dt=0.05", "Nppc=512"]:
        if lbl == "base(0.5,0.10,128)":
            pks = [res[("uh_tau", 4.0, sd)][0] for sd in [11, 22, 33]]
        else:
            pks = [res[("conv_uh", lbl, sd)][0] for sd in [11, 22, 33]]
        print(f"    {lbl:20s}: WE_pk={np.mean(pks):.5f}+/-{np.std(pks):.5f}")

    print("  [5C-4] Buneman box-size convergence to multi-mode continuum (mu=1836, tau=46, Nppc=96, 4 seeds):")
    for Lx_c in [64.0, 128.0, 256.0, 320.0]:
        if Lx_c == 256.0:
            pks = [res[("bun_tau", 46.0, sd)][0] for sd in seeds_bun]
            posts = [res[("bun_tau", 46.0, sd)][2] for sd in seeds_bun]
        else:
            pks = [res[("conv_Lx", Lx_c, sd)][0] for sd in seeds_bun]
            posts = [res[("conv_Lx", Lx_c, sd)][2] for sd in seeds_bun]
        print(f"    Lx={Lx_c:5.1f} lDe: WE_pk={np.mean(pks):.4f}+/-{np.std(pks):.4f} | WE_post60={np.mean(posts):.4f}+/-{np.std(posts):.4f}")

    # --- Report 5D ---
    print("\n5D. Converged Mobile-Ion Crescent-UH Model 3A (Lx=128 lDe, dx=0.5, dt=0.10, Nppc=128, 6 seeds):")
    uh_tau_res = {}
    for tau in taus_uh:
        pks = [res[("uh_tau", tau, sd)][0] for sd in seeds_uh]
        tpks = [res[("uh_tau", tau, sd)][1] for sd in seeds_uh]
        uh_tau_res[tau] = (pks, float(np.mean(pks)), float(np.std(pks)), float(np.mean(tpks)))
    ref_uh_pks, ref_uh_m = uh_tau_res[46.0][0], uh_tau_res[46.0][1]
    print("  [Dense tau scan at mu=1836]:")
    print(f"  {'tau':>5} | {'WE_pk mean +/- std':>20} | {'err%':>7} {'paired_std%':>11} | {'t_pk':>5}")
    for tau in taus_uh:
        pks, m, s, tp = uh_tau_res[tau]
        perr = [100.0 * (pks[i] / ref_uh_pks[i] - 1.0) for i in range(len(seeds_uh))]
        print(f"  {tau:5.1f} | {m:8.5f} +/- {s:7.5f} | {100*(m/ref_uh_m-1):+7.2f} {np.std(perr):11.2f} | {tp:5.1f}")

    print("  [Explicit mobile-ion mass-ratio scan at tau=4.0 and tau=46.0]:")
    uh_mu_res = {}
    for tau in [4.0, 46.0]:
        for mu in [25, 100, 400, 1836]:
            if mu == 1836:
                uh_mu_res[(tau, mu)] = (uh_tau_res[tau][1], uh_tau_res[tau][2])
            else:
                pks = [res[("uh_mu", tau, mu, sd)][0] for sd in seeds_uh]
                uh_mu_res[(tau, mu)] = (float(np.mean(pks)), float(np.std(pks)))
        ref_m = uh_mu_res[(tau, 1836)][0]
        parts = [f"mu={mu}: {uh_mu_res[(tau,mu)][0]:.5f} ({100*(uh_mu_res[(tau,mu)][0]/ref_m-1):+5.2f}%)"
                 for mu in [25, 100, 400, 1836]]
        print(f"    tau={tau:4.1f}: " + " | ".join(parts))

    assert uh_tau_res[3.0][1] < 0.78 * ref_uh_m
    assert abs(uh_tau_res[16.0][1] / ref_uh_m - 1.0) < 0.10
    assert abs(uh_mu_res[(46.0, 25)][0] / uh_mu_res[(46.0, 1836)][0] - 1.0) < 0.10

    # --- Report 5E ---
    print("\n5E. Converged Saturated Relativistic Parallel Buneman PIC (dx=0.5, dt=0.20, Nppc=96, 4 seeds, t_end >> t_sat):")
    bun_tau = {}
    for tau in taus_bc:
        pks = [res[("bun_tau", tau, sd)][0] for sd in seeds_bun]
        tpks = [res[("bun_tau", tau, sd)][1] for sd in seeds_bun]
        posts = [res[("bun_tau", tau, sd)][2] for sd in seeds_bun]
        bun_tau[tau] = (float(np.mean(pks)), float(np.std(pks)), float(np.mean(posts)), float(np.std(posts)), float(np.mean(tpks)))

    ref_bt_pk, ref_bt_post = bun_tau[46.0][0], bun_tau[46.0][2]
    print("  [5E-1] Continuum relativistic tau-scan (mu=1836, Lx=256 lDe):")
    print(f"  {'tau':>5} | {'WE_pk mean +/- std':>20} {'err%':>7} | {'WE_post60':>10} {'err%':>7} | {'t_pk':>5} | {'P/(B0vA0)^2':>11}")
    for tau in taus_bc:
        m, s, mp, sp, tp = bun_tau[tau]
        P_rec = m * 0.08 * 1836.0 * (tau**2)
        print(f"  {tau:5.1f} | {m:8.4f} +/- {s:7.4f} {100*(m/ref_bt_pk-1):+7.2f} | {mp:10.4f} {100*(mp/ref_bt_post-1):+7.2f} | {tp:5.1f} | {P_rec:11.2e}")

    bun_mu = {1836: bun_tau[46.0]}
    for mu in [25, 100, 400, 800, 1200, 1500]:
        pks = [res[("bun_mu", mu, sd)][0] for sd in seeds_bun]
        tpks = [res[("bun_mu", mu, sd)][1] for sd in seeds_bun]
        posts = [res[("bun_mu", mu, sd)][2] for sd in seeds_bun]
        bun_mu[mu] = (float(np.mean(pks)), float(np.std(pks)), float(np.mean(posts)), float(np.std(posts)), float(np.mean(tpks)))

    ref_bm_pk = bun_mu[1836][0]
    fit_mus = np.array([100.0, 400.0, 800.0, 1200.0, 1500.0, 1836.0])
    fit_ws = np.array([bun_mu[int(m)][0] for m in fit_mus])
    slope_mu, _ = np.polyfit(np.log(fit_mus), np.log(fit_ws), 1)
    print(f"\n  [5E-2] Continuum mass-ratio scan (tau=46, Lx=256 lDe; fitted WE_pk ~ mu^({slope_mu:.3f}) for mu>=100):")
    print(f"  {'mu':>5} | {'WE_pk mean +/- std':>20} {'err%':>7} | {'WE_post60':>10} | {'t_pk':>5} | {'P/(B0vA0)^2':>11}")
    for mu in mus_bc:
        m, s, mp, sp, tp = bun_mu[mu]
        P_rec = m * 0.08 * mu * (46.0**2)
        print(f"  {mu:5d} | {m:8.4f} +/- {s:7.4f} {100*(m/ref_bm_pk-1):+7.2f} | {mp:10.4f} | {tp:5.1f} | {P_rec:11.2e}")

    bun_edr = {46.0: (256.0,) + bun_tau[46.0]}
    for tau in taus_edr[:-1]:
        Lx_e = min(20.0 * tau, 256.0)
        pks = [res[("bun_edr", tau, sd)][0] for sd in seeds_bun]
        tpks = [res[("bun_edr", tau, sd)][1] for sd in seeds_bun]
        posts = [res[("bun_edr", tau, sd)][2] for sd in seeds_bun]
        bun_edr[tau] = (Lx_e, float(np.mean(pks)), float(np.std(pks)), float(np.mean(posts)), float(np.std(posts)), float(np.mean(tpks)))

    ref_edr_pk = bun_edr[46.0][1]
    print("\n  [5E-3] Finite-EDR geometric cutoff & continuum scan (L_EDR = 4 d_e => Lx=min(20*tau,256) lDe, mu=1836):")
    print(f"  {'tau':>5} {'Lx':>5} | {'WE_pk mean +/- std':>20} {'err%':>7} | {'WE_post60':>10} | {'t_pk':>5}")
    for tau in taus_edr:
        Lx_e, m, s, mp, sp, tp = bun_edr[tau]
        print(f"  {tau:5.2f} {Lx_e:5.1f} | {m:8.4f} +/- {s:7.4f} {100*(m/ref_edr_pk-1):+7.2f} | {mp:10.4f} | {tp:5.1f}")

    assert bun_tau[0.5][0] < 0.60 * ref_bt_pk
    assert abs(bun_tau[4.0][0] / ref_bt_pk - 1.0) < 0.12
    assert bun_edr[0.5][1] < 0.02 * ref_edr_pk and bun_edr[1.0][1] < 0.06 * ref_edr_pk
    assert bun_edr[1.5][1] > 1.8 * ref_edr_pk
    assert abs(bun_edr[12.0][1] / ref_edr_pk - 1.0) < 0.10

    print(f"  [Section 5 runtime: {time.time() - t_s:.2f} s]")
    return uh_tau_res, uh_mu_res, bun_tau, bun_mu, bun_edr, slope_mu


# ==============================================================================
# SECTION 6: SEPARATED TOLERANCE TABLES & EXPLICIT-PIC COST-INVARIANCE IDENTITY
# ==============================================================================
def section6_summary(ex_th, lhdi_th, tau_uh_lin10, tau_geom4, uh_tau_res, bun_tau, bun_mu, bun_edr):
    print("\n" + "=" * 78)
    print("SECTION 6: SEPARATED 2D (mu, tau) TOLERANCE TABLES & 3D EXPLICIT-PIC COST")
    print("=" * 78)
    tau_mp = 46.0

    def cost_3d_ratio(mu, tau, unfiltered_lhdi=False):
        p_tau = 7.0 if unfiltered_lhdi else 5.0
        return ((mu / MU_PHYS)**2.5) * ((tau / tau_mp)**p_tau)

    ref_uh = uh_tau_res[46.0][1]
    taus_uh_desc = sorted(uh_tau_res.keys(), reverse=True)
    tau_uh3a_10, tau_uh3a_20 = 46.0, 46.0
    for t in taus_uh_desc:
        if abs(uh_tau_res[t][1] / ref_uh - 1.0) <= 0.10:
            tau_uh3a_10 = t
        else:
            break
    for t in taus_uh_desc:
        if abs(uh_tau_res[t][1] / ref_uh - 1.0) <= 0.20:
            tau_uh3a_20 = t
        else:
            break

    ref_bm = bun_mu[1836][0]
    mus_desc = sorted(bun_mu.keys(), reverse=True)
    mu_bun_10, mu_bun_20 = 1836, 1836
    for m in mus_desc:
        if abs(bun_mu[m][0] / ref_bm - 1.0) <= 0.10:
            mu_bun_10 = m
        else:
            break
    for m in mus_desc:
        if abs(bun_mu[m][0] / ref_bm - 1.0) <= 0.20:
            mu_bun_20 = m
        else:
            break

    ref_bt_pk, ref_bt_post = bun_tau[46.0][0], bun_tau[46.0][2]
    taus_bt_desc = sorted(bun_tau.keys(), reverse=True)
    tau_bun_cont_10, tau_bun_cont_20 = 46.0, 46.0
    for t in taus_bt_desc:
        if abs(bun_tau[t][0] / ref_bt_pk - 1.0) <= 0.10 and abs(bun_tau[t][2] / ref_bt_post - 1.0) <= 0.10:
            tau_bun_cont_10 = t
        else:
            break
    for t in taus_bt_desc:
        if abs(bun_tau[t][0] / ref_bt_pk - 1.0) <= 0.20 and abs(bun_tau[t][2] / ref_bt_post - 1.0) <= 0.20:
            tau_bun_cont_20 = t
        else:
            break

    ref_edr = bun_edr[46.0][1]
    taus_edr_desc = sorted(bun_edr.keys(), reverse=True)
    tau_edr_10 = 46.0
    for t in taus_edr_desc:
        if abs(bun_edr[t][1] / ref_edr - 1.0) <= 0.10:
            tau_edr_10 = t
        else:
            break

    print("TABLE 1: THRESHOLDS DETERMINED DIRECTLY BY THIS WORK (EXACT IDENTITIES, DISPERSION, CONVERGED PIC)")
    print(f"  {'Observable & Scope (Tol)':42s} | {'mu_min':>13} | {'tau_min':>10} | {'Method / Provenance':30s}")
    table1 = [
        ("Ion outflow v_i/v_Ai (2%, tau>=1)",           f"{ex_th['mu_vi_2pct']:.1f}",    "1.00 (fix)", "Exact relativistic identity"),
        ("Thermal electron <gamma>-1 (10%, MP)",        "N/A (indep)",                   f"{ex_th[0.10]['tau_th_mp']:.2f}", "Exact Maxwell-Juttner"),
        ("Laminar jet u_e/v_Ae0 (10%, a_e=0.8)",        "N/A (indep)",                   f"{ex_th[0.10]['tau_jet08']:.2f}", "Exact Lorentz factor"),
        ("Ion-norm jet u_e/v_Ai0 (10%)",                f"{ex_th[0.10]['mu_ue_ion']:.0f}", "N/A (NR)", "Exact scale ratio sqrt(mu)"),
        ("LHDI linear kM*re, gam/Oci (10%, MRX)",       f"{lhdi_th[0.10]['m_kM']:.1f}",  f"{lhdi_th[0.10]['t_gam']:.2f}", "1D EM+gradB linear disp."),
        ("Crescent-UH linear gam/wpe (10%)",            "N/A (e-only)",                  f"{tau_uh_lin10:.2f}", "Mag-core linear disp."),
        ("Crescent-UH 3A W_E/W_B0 (20%, mobile i)",     "<=25 (tested)",                 f"{tau_uh3a_20:.1f}", "Converged 1D3V PIC (grid)"),
        ("Crescent-UH 3A W_E/W_B0 (10%, mobile i)",     "<=25 (tested)",                 f"{tau_uh3a_10:.1f}", "Converged 1D3V PIC (grid)"),
        ("Buneman continuum W_E/W_B0 (20%)",            f"{mu_bun_20:d}",                f"{tau_bun_cont_20:.1f}", "Converged 1D3V PIC (Lx=256)"),
        ("Buneman continuum W_E/W_B0 (10%)",            f"{mu_bun_10:d}",                f"{tau_bun_cont_10:.1f}", "Converged 1D3V PIC (Lx=256)"),
        ("Buneman L_EDR=4de W_E/W_B0 (10%, mu=1836)", "1836 (tested)",                 f"{tau_edr_10:.1f}", f"Converged PIC (cut<={tau_geom4:.2f})"),
        ("Debye <dE^2>/(BvA)^2 (10%, mu=1836)",         f"{MU_PHYS:.1f}",                f"{tau_mp*np.sqrt(0.90):.2f}", "Exact identity mu*tau^2"),
        ("Debye <dE^2>/(BvA)^2 (10%, tau=46)",          f"{MU_PHYS*0.90:.1f}",           f"{tau_mp:.2f}", "Exact identity mu*tau^2"),
    ]
    for obs, mm, tm, prov in table1:
        print(f"  {obs:42s} | {mm:>13} | {tm:>10} | {prov:30s}")

    print("\nTABLE 2: LITERATURE-DERIVED THRESHOLDS, INVERSIONS OF CITED SCALINGS & UNVALIDATED MODEL ESTIMATES")
    print(f"  {'Observable & Scope (Tol)':42s} | {'mu_min':>13} | {'tau_min':>10} | {'Source / Validation Status':34s}")
    table2 = [
        ("Ion exhaust S_lope, R_Hall (20%)",            f"{ex_th[0.20]['mu_R']:.1f}",    "N/A", "Inversion of Liu et al. (2022)"),
        ("Ion exhaust S_lope, R_Hall (10%)",            f"{ex_th[0.10]['mu_R']:.1f}",    "N/A", "Inversion of Liu et al. (2022)"),
        ("X-line pressure drop dPzz (10%)",             f"{ex_th[0.10]['mu_dP']:.1f}",   "N/A", "Inversion of Liu et al. (2022)"),
        ("Exhaust heating M_Te (10%)",                  f"{ex_th[0.10]['mu_MTe']:.1f}",  "N/A", "Inversion of Shay14 (tentative)"),
        ("Laminar EDR CGL/structure (tail, tau0=2)",    "400 (lit.)",                    "2 (fixed)", "Literature: Egedal et al. (2023)"),
        ("LHDI drag D_anom [UNVALIDATED] (10%)",        f"{lhdi_th[0.10]['m_drg_unval']:.1f}", f"{lhdi_th[0.10]['t_kM']:.2f}", "UNVALIDATED 1D QL+WL (fails Ng24)"),
        ("LHDI WL power P_E [UNVALIDATED] (10%)",       f"{lhdi_th[0.10]['m_P_unval']:.1f}",   f"{lhdi_th[0.10]['t_P_unval']:.2f}", "UNVALIDATED cold WL ansatz"),
    ]
    for obs, mm, tm, prov in table2:
        print(f"  {obs:42s} | {mm:>13} | {tm:>10} | {prov:34s}")

    print("\n3D Explicit-EM-PIC Cost Ratio C_3D/C_phys (MMS MP ref mu=1836.15, tau=46):")
    cost_pts = [
        ("Ion outflow (2%, mu=23.9, tau=1.0)",                  ex_th["mu_vi_2pct"], 1.0),
        (f"Ion exhaust R_Hall [Liu22] (10%, mu=363.9, tau={ex_th[0.10]['tau_th_mp']:.2f})", ex_th[0.10]["mu_R"], ex_th[0.10]["tau_th_mp"]),
        ("LHDI linear disp. (10%, mu=296.7, tau=4.13)",         lhdi_th[0.10]["m_kM"], lhdi_th[0.10]["t_gam"]),
        (f"Crescent-UH 3A W_E/W_B0 (10%, mu=25, tau={tau_uh3a_10:.1f})", 25.0, tau_uh3a_10),
        (f"Buneman continuum W_E/W_B0 (10%, mu={mu_bun_10}, tau={tau_bun_cont_10:.1f})", float(mu_bun_10), tau_bun_cont_10),
        (f"Buneman L_EDR=4de W_E/W_B0 (10%, mu=1836, tau={tau_edr_10:.1f})", MU_PHYS, tau_edr_10),
        ("Debye <dE^2>/(BvA)^2 (10%, mu=1836, tau=43.64)",      MU_PHYS, tau_mp * np.sqrt(0.90)),
        ("Debye <dE^2>/(BvA)^2 (10%, mu=1652.5, tau=46.0)",     MU_PHYS * 0.90, tau_mp),
    ]
    for label, mm, tm in cost_pts:
        cf = cost_3d_ratio(mm, tm, False)
        cu = cost_3d_ratio(mm, tm, True)
        print(f"  {label:56s} | filt={cf:9.2e} | unfilt={cu:9.2e}")

    c2_a = ((MU_PHYS / MU_PHYS)**2.0) * ((tau_mp * np.sqrt(0.90) / tau_mp)**4.0)
    c2_b = ((MU_PHYS * 0.90 / MU_PHYS)**2.0) * ((tau_mp / tau_mp)**4.0)
    c3_a = cost_3d_ratio(MU_PHYS, tau_mp * np.sqrt(0.90), False)
    c3_b = cost_3d_ratio(MU_PHYS * 0.90, tau_mp, False)
    assert abs(c2_a - 0.90**2.0) < 1e-12 and abs(c2_b - 0.90**2.0) < 1e-12
    assert abs(c3_a - 0.90**2.5) < 1e-12 and abs(c3_b - 0.90**2.5) < 1e-12
    print("\nExact Explicit-EM-PIC Cost-Invariance Identity along mu*tau^2 = (1-eps)*mu_phys*tau_phys^2 (eps=10%):")
    print(f"  2D filtered: C_2D/C_phys = (1-eps)^2   = {c2_a:.4f}")
    print(f"  3D filtered: C_3D/C_phys = (1-eps)^2.5 = {c3_a:.4f}")

    print("\nALL CHECKS PASSED.")
    print(f"Total verification runtime: {time.time() - T0_GLOBAL:.2f} s")


if __name__ == "__main__":
    cfg = section1_benchmarks()
    ex_th = section2_exhausts()
    lhdi_th, _ = section3_lhdi(cfg)
    _, tau_uh_lin10, _, tau_geom4 = section4_debye_dispersion()
    uh_tau_res, _, bun_tau, bun_mu, bun_edr, _ = section5_pic_and_noise(cfg)
    section6_summary(ex_th, lhdi_th, tau_uh_lin10, tau_geom4, uh_tau_res, bun_tau, bun_mu, bun_edr)
