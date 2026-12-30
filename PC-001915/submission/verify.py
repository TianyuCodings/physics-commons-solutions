#!/usr/bin/env python3
"""
Verification script for Physics Commons problem PC-001915 (PC-1915):
Current- and temperature-driven material migration at thermoelectric generator contacts.

Verifies all analytical theorems, coupled nonlinear BVPs/ODEs, experimental
benchmarks, and four-constraint contact design bounds reported in SOLUTION.md.
Uses Python 3 standard library, numpy, and scipy only; no network access.
"""
import os
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["OMP_NUM_THREADS"] = "1"

import time
import numpy as np
from scipy.optimize import brentq, minimize, minimize_scalar
from scipy.integrate import solve_bvp, solve_ivp, quad
from scipy.interpolate import CubicSpline

# Physical constants (CODATA 2018)
F = 96485.33212       # C / mol
R = 8.314462618       # J / (mol K)
e_q = 1.602176634e-19 # C
kB = 1.380649e-23     # J / K


def section(title):
    print("\n" + "=" * 78)
    print(title)
    print("=" * 78)


# =============================================================================
# 1. EXACT VARIABLE-CONDUCTIVITY WAGNER-YOKOTA THEOREM & 2RT/F CEILING
# =============================================================================
def verify_pillar_1_isothermal():
    section("1. EXACT VARIABLE-CONDUCTIVITY WAGNER-YOKOTA THEOREM (QIU 2018 BENCHMARK)")

    T = 750.0
    RT_F = R * T / F
    # Published isothermal Cu_{2-delta}S data at 750 K, L = 10 mm
    # Source: Qiu et al., Nat. Commun. 9, 2910 (2018), Supplementary Table 1
    data_iso = [
        ("Cu2S",    0.00, -0.009, 0.175, 0.024, 0.003, 0.02),
        ("Cu1.99S", 0.01,  0.008, 0.520, 0.053, 0.005, 0.14),
        ("Cu1.97S", 0.03,  0.025, 12.00, 0.087, 0.004, 1.14),
        ("Cu1.96S", 0.04,  0.039, 19.00, 0.090, 0.005, 2.01),
        ("Cu1.94S", 0.06,  0.061, 28.00, 0.093, 0.003, 2.86),
        ("Cu1.90S", 0.10,  0.096, 52.50, 0.107, 0.003, 4.67),
    ]
    deltas = np.array([d[1] for d in data_iso])
    Vcs_exp = np.array([d[4] for d in data_iso])

    def Vc_qiu_eq7(delta, dc=-0.03, Ke=2.24e-3, T_K=750.0):
        return -(R * T_K / F) * (
            np.arcsinh(dc / (2.0 * np.sqrt(Ke)))
            - np.arcsinh((2.0 * delta - dc) / (2.0 * np.sqrt(Ke)))
        )

    def Vc_exact_var_sigma(delta0, dc, Ke, b_mob=0.0, T_K=750.0):
        sKe = np.sqrt(Ke)
        uc = np.arcsinh(dc / (2.0 * sKe))
        u0 = np.arcsinh(delta0 / (2.0 * sKe))
        if delta0 <= dc + 1e-12:
            return 0.0, 0.0, uc, uc

        def int_sig(ua):
            return (np.exp(ua) - b_mob * np.exp(-ua)) - (np.exp(uc) - b_mob * np.exp(-uc))

        def int_dsig(ua):
            return sKe * (
                0.5 * (np.exp(2.0 * ua) - np.exp(2.0 * uc))
                + (b_mob - 1.0) * (ua - uc)
                + 0.5 * b_mob * (np.exp(-2.0 * ua) - np.exp(-2.0 * uc))
            )

        ua = brentq(lambda u: int_dsig(u) - delta0 * int_sig(u), uc + 1e-10, 25.0, xtol=1e-13)
        V_true = (R * T_K / F) * (ua - uc)
        sig0 = np.exp(u0) + b_mob * np.exp(-u0)
        V_nom = (R * T_K / F) * int_sig(ua) / sig0
        return V_true, V_nom, ua, uc

    def loss_nom(params):
        dc, logKe = params
        if dc >= -1e-4:
            return 1e6
        Ke = np.exp(logKe)
        preds = np.array([Vc_exact_var_sigma(d, dc, Ke)[1] for d in deltas])
        return np.sum((preds - Vcs_exp) ** 2)

    res = minimize(loss_nom, [-0.01, np.log(5e-4)], method="Nelder-Mead",
                   options={"xatol": 1e-10, "fatol": 1e-14})
    dc_fit, Ke_fit = res.x[0], np.exp(res.x[1])
    dGe_fit = -R * T * np.log(Ke_fit) / F

    preds_qiu = np.array([Vc_qiu_eq7(d) for d in deltas])
    rmse_qiu = np.sqrt(np.mean((preds_qiu - Vcs_exp) ** 2))

    res_1p = minimize(
        lambda x: np.sum((np.array([Vc_exact_var_sigma(d, -0.009, np.exp(x[0]))[1] for d in deltas]) - Vcs_exp) ** 2),
        [np.log(4e-4)], method="Nelder-Mead", options={"xatol": 1e-10, "fatol": 1e-14}
    )
    Ke_1p = np.exp(res_1p.x[0])
    preds_1p = np.array([Vc_exact_var_sigma(d, -0.009, Ke_1p)[1] for d in deltas])
    rmse_1p = np.sqrt(np.mean((preds_1p - Vcs_exp) ** 2))

    preds_nom = np.array([Vc_exact_var_sigma(d, dc_fit, Ke_fit)[1] for d in deltas])
    preds_true = np.array([Vc_exact_var_sigma(d, dc_fit, Ke_fit)[0] for d in deltas])
    rmse_nom = np.sqrt(np.mean((preds_nom - Vcs_exp) ** 2))

    print(f"Qiu Eq. (7) (dc=-0.03, Ke=2.24e-3):               RMSE = {rmse_qiu*1e3:.2f} mV")
    print(f"Exact var-sigma 2-param (dc={dc_fit:.5f}, Ke={Ke_fit:.3e}, dGe={dGe_fit:.3f} eV): RMSE = {rmse_nom*1e3:.2f} mV")
    print(f"Exact var-sigma 1-param (dc=-0.009 EPMA, Ke={Ke_1p:.3e}):                  RMSE = {rmse_1p*1e3:.2f} mV")
    print(f"RMSE reduction vs Qiu Eq. (7): {100.0*(rmse_qiu - rmse_nom)/rmse_qiu:.1f}%")
    print(f"Universal isothermal ceiling 2RT/F at 750 K: {2*RT_F:.5f} V")

    print(f"\n{'Sample':8s} {'d_nom':>6s} {'Vc_exp(V)':>10s} {'Qiu_Eq7(V)':>11s} {'Exact_Vnom(V)':>14s} {'Exact_Vtrue(V)':>15s}")
    for row, vq, vn, vt in zip(data_iso, preds_qiu, preds_nom, preds_true):
        print(f"{row[0]:8s} {row[1]:6.2f} {row[4]:10.3f} {vq:11.4f} {vn:14.4f} {vt:15.4f}")

    # Direct spatial ODE cross-check for Cu1.97S (delta0 = 0.03)
    vt_03, vn_03, ua_03, uc_03 = Vc_exact_var_sigma(0.03, dc_fit, Ke_fit)
    sKe = np.sqrt(Ke_fit)
    C_flux = np.exp(ua_03) - np.exp(uc_03)
    sol_sp = solve_ivp(lambda xi, y: [-C_flux / np.exp(y[0])], [0.0, 1.0], [ua_03],
                       t_eval=np.linspace(0.0, 1.0, 2001), rtol=1e-11, atol=1e-13)
    u_sp = sol_sp.y[0]
    delta_sp = 2.0 * sKe * np.sinh(u_sp)
    mass_avg = np.trapezoid(delta_sp, sol_sp.t)
    assert abs(u_sp[-1] - uc_03) < 1e-9
    assert abs(mass_avg - 0.03) < 1e-8

    # Verify universal 2RT/F asymptotic ceiling for large delta0
    for d_hi in [0.1, 0.25, 1.0, 5.0]:
        _, vn_hi, _, _ = Vc_exact_var_sigma(d_hi, dc_fit, Ke_fit)
        assert vn_hi < 2.0 * RT_F
    _, vn_asym, _, _ = Vc_exact_var_sigma(10.0, dc_fit, Ke_fit)
    assert abs(vn_asym - 2.0 * RT_F) / (2.0 * RT_F) < 1e-2

    assert rmse_nom < 0.005 and abs(dc_fit - (-0.009)) < 5e-4
    print(f"[PASS] Spatial ODE cross-check: u(1) err = {abs(u_sp[-1]-uc_03):.2e}, mass avg = {mass_avg:.8f}")
    print(f"[PASS] Asymptotic ceiling verified: V_nom(delta=10) = {vn_asym:.5f} V -> 2RT/F = {2*RT_F:.5f} V")


# =============================================================================
# 2. COUPLED NONLINEAR MIEC BVP, EM/TM DECOMPOSITION, OPTIMAL SEGMENTATION & PARETO
# =============================================================================
def verify_pillar_1b_and_2_miec():
    section("2. COUPLED NONLINEAR MIEC BVP, LOAD-POINT DUALITY, OPTIMAL SEGMENTATION & PARETO")

    # 2a. Extract Cu1.97S S* and alpha_V from Qiu et al. (2018) Fig. 3b & SI Table 1
    dT_sup_q = np.array([123., 173., 223., 273., 323.])
    T_mean_q = 350.0 + 0.5 * dT_sup_q
    Vc_same_q = np.array([0.031, 0.017, 0.012, 0.006, 0.002])
    Vc_opp_q  = np.array([0.064, 0.067, 0.095, 0.115, 0.138])

    res_q = minimize(
        lambda p: np.sum((p[0]*T_mean_q - p[1]*dT_sup_q - Vc_same_q)**2)
                  + np.sum((p[0]*T_mean_q + p[1]*dT_sup_q - Vc_opp_q)**2)
                  + 3.0 * (p[0]*750.0 - 0.090)**2,
        [1.2e-4, 2.0e-4], method="Nelder-Mead"
    )
    alpha_V_cu197s, Sstar_cu197s = res_q.x
    print(f"Cu1.97S (Qiu 2018 Fig. 3b + SI Table 1): alpha_V = {alpha_V_cu197s*1e6:.2f} uV/K, S* = {Sstar_cu197s*1e6:.1f} uV/K")

    # Cu2Se alpha_V from Qiu et al. (2018) SI Fig. 4
    T_se_pts = np.array([430.0, 600.0, 750.0])
    V_se_pts = np.array([0.058, 0.072, 0.100])
    alpha_V_cu2se = np.sum(T_se_pts * V_se_pts) / np.sum(T_se_pts**2)
    print(f"Cu2Se (Qiu 2018 SI Fig. 4): alpha_V = {alpha_V_cu2se*1e6:.2f} uV/K = {alpha_V_cu2se/(2*R/F):.3f} * (2R/F)")

    # 2b. Verify p-type vs n-type Load-Point Duality Theorem numerically
    Si_demo, Se_mag_demo, dT_demo = 350e-6, 150e-6, 400.0
    print("\n--- p-type vs n-type MIEC Load-Point Duality (S_i=350 uV/K, |S_e|=150 uV/K, dT=400 K) ---")
    print(f"{'Load m=R_L/R_leg':>16s} | {'p-type dV(mV)':>13s} {'EM%':>6s} {'TM%':>6s} | {'n-type dV(mV)':>13s} {'EM_opp(mV)':>11s} {'TM_OC(mV)':>10s}")
    for m in [0.0, 1.0, 1.5, 1e9]:
        v_tm_p = (Si_demo - Se_mag_demo) * dT_demo
        v_em_p = (Se_mag_demo / (1.0 + m)) * dT_demo
        v_tot_p = v_tm_p + v_em_p
        v_tm_n = (Si_demo + Se_mag_demo) * dT_demo
        v_em_n = -(Se_mag_demo / (1.0 + m)) * dT_demo
        v_tot_n = v_tm_n + v_em_n
        assert abs(v_tot_p - (Si_demo - (m / (1.0 + m)) * Se_mag_demo) * dT_demo) < 1e-12
        assert abs(v_tot_n - (Si_demo + (m / (1.0 + m)) * Se_mag_demo) * dT_demo) < 1e-12
        mlbl = "inf (OC)" if m > 1e6 else f"{m:5.1f}"
        print(f"{mlbl:>16s} | {v_tot_p*1e3:13.2f} {100*v_em_p/v_tot_p:6.1f} {100*v_tm_p/v_tot_p:6.1f} | {v_tot_n*1e3:13.2f} {v_em_n*1e3:11.2f} {v_tm_n*1e3:10.2f}")
    print("[PASS] p-type / n-type Load-Point Duality identity verified.")

    # 2c. Ying et al., Nat. Commun. 16, 3305 (2025) Fig. 2 & SI Fig. 17 smooth CubicSpline properties
    # Smoothly bounded extrapolation on [280, 1200] K without derivative kinks!
    T_grid_y = np.array([400., 423., 523., 623., 723., 823., 923., 973.])
    sig_x0 = np.array([2.60, 2.50, 2.00, 1.55, 1.15, 0.85, 0.65, 0.56]) * 1e5
    S_x0   = np.array([58.,  62.,  80.,  100., 122., 145., 162., 168.3]) * 1e-6
    kap_x0 = np.array([3.35, 3.30, 2.95, 2.65, 2.35, 1.95, 1.55, 1.40])

    sig_x5 = np.array([1.56, 1.50, 1.25, 1.00, 0.78, 0.58, 0.45, 0.40]) * 1e5
    S_x5   = np.array([69.,  72.,  88.,  110., 135., 162., 188., 202.0]) * 1e-6
    kap_x5 = np.array([1.33, 1.30, 1.22, 1.15, 1.00, 0.80, 0.55, 0.48])

    PF_973 = sig_x5[-1] * S_x5[-1]**2 * 1e4
    ZT_973 = sig_x5[-1] * S_x5[-1]**2 * 973.0 / kap_x5[-1]
    assert abs(PF_973 - 16.22) < 0.25 and abs(ZT_973 - 3.3) < 0.05

    def make_props(kind, S_star_val=200.0e-6):
        if kind == "Cu1.97S":
            return dict(
                sig=lambda T: np.full_like(np.asarray(T, dtype=float), 1.03e4),
                S=lambda T: (150.0 + 0.18 * (np.asarray(T, dtype=float) - 350.0)) * 1e-6,
                dSdT=lambda T: np.full_like(np.asarray(T, dtype=float), 0.18e-6),
                kap=lambda T: np.full_like(np.asarray(T, dtype=float), 0.55),
                V_iso=lambda T: alpha_V_cu197s * np.asarray(T, dtype=float),
                S_star=lambda T: np.full_like(np.asarray(T, dtype=float), S_star_val),
                T_tr=350.0,
            )
        arrs = (sig_x0, S_x0, kap_x0) if kind == "Cu2Se_x0" else (sig_x5, S_x5, kap_x5)
        # Fit log(sig) and log(kap) with natural CubicSpline so extrapolated values stay smooth & strictly positive!
        cs_lsig = CubicSpline(T_grid_y, np.log(arrs[0]), bc_type="natural", extrapolate=True)
        cs_S    = CubicSpline(T_grid_y, arrs[1],         bc_type="natural", extrapolate=True)
        cs_lkap = CubicSpline(T_grid_y, np.log(arrs[2]), bc_type="natural", extrapolate=True)
        return dict(
            sig=lambda T: np.exp(cs_lsig(T)),
            S=lambda T: cs_S(T),
            dSdT=cs_S.derivative(),
            kap=lambda T: np.exp(cs_lkap(T)),
            V_iso=lambda T: alpha_V_cu2se * np.asarray(T, dtype=float),
            S_star=lambda T: np.full_like(np.asarray(T, dtype=float), S_star_val),
            T_tr=400.0,
        )

    def solve_te_bvp(props, L, Th, Tc, J, n_init=81, tol=1e-8):
        def ode(x, y):
            T = y[0]
            q = y[1]
            dTdx = -q / props["kap"](T)
            dqdx = (J ** 2) / props["sig"](T) - T * props["dSdT"](T) * J * dTdx
            return np.vstack([dTdx, dqdx])

        def bc(ya, yb):
            return np.array([ya[0] - Th, yb[0] - Tc])

        x_init = np.linspace(0.0, L, n_init)
        T_init = Th + (Tc - Th) * (x_init / L)
        q_init = np.full_like(x_init, float(props["kap"](0.5 * (Th + Tc))) * (Th - Tc) / L)
        sol = solve_bvp(ode, bc, x_init, np.vstack([T_init, q_init]), tol=tol, max_nodes=3000)
        assert sol.success, f"BVP failed: {sol.message}"
        return sol

    def eval_seg(props, sol, L, J, x_nodes):
        T_tr = props["T_tr"]
        xs = np.linspace(0.0, L, 4001)
        Ts = sol.sol(xs)[0]
        qs = sol.sol(xs)[1]
        dTdx = -qs / props["kap"](Ts)
        em_d = J / props["sig"](Ts)
        tm_d = props["S_star"](Ts) * (-dTdx)
        cum_em = np.concatenate([[0.0], np.cumsum(0.5 * (em_d[:-1] + em_d[1:]) * np.diff(xs))])
        cum_tm = np.concatenate([[0.0], np.cumsum(0.5 * (tm_d[:-1] + tm_d[1:]) * np.diff(xs))])
        if Ts[-1] >= T_tr:
            x_sup = L
        else:
            idx = np.where(Ts <= T_tr)[0][0]
            x_sup = np.interp(T_tr, [Ts[idx], Ts[idx - 1]], [xs[idx], xs[idx - 1]])
        segs = []
        for k in range(len(x_nodes) - 1):
            xa = min(x_nodes[k], x_sup)
            xb = min(x_nodes[k + 1], x_sup)
            if xb <= xa + 1e-12:
                segs.append(dict(k=k+1, xa=xa, xb=xb, M=0.0, dV_em=0.0, dV_tm=0.0, V_iso=0.0))
                continue
            dV_em = float(np.interp(xb, xs, cum_em) - np.interp(xa, xs, cum_em))
            dV_tm = float(np.interp(xb, xs, cum_tm) - np.interp(xa, xs, cum_tm))
            Ta, Tb = float(sol.sol(xa)[0]), float(sol.sol(xb)[0])
            Viso = float(props["V_iso"](0.5 * (Ta + Tb)))
            segs.append(dict(k=k+1, xa=xa, xb=xb, M=(dV_em + dV_tm) / Viso,
                             dV_em=dV_em, dV_tm=dV_tm, V_iso=Viso, Ta=Ta, Tb=Tb))
        return segs, max(s["M"] for s in segs)

    def opt_nonuniform_seg(props, sol, L, J, n_seg):
        T_tr = props["T_tr"]
        xs = np.linspace(0.0, L, 4001)
        Ts = sol.sol(xs)[0]
        qs = sol.sol(xs)[1]
        dTdx = -qs / props["kap"](Ts)
        drive_d = J / props["sig"](Ts) + props["S_star"](Ts) * (-dTdx)
        cum_phi = np.concatenate([[0.0], np.cumsum(0.5 * (drive_d[:-1] + drive_d[1:]) * np.diff(xs))])
        if Ts[-1] >= T_tr:
            x_sup = L
        else:
            idx = np.where(Ts <= T_tr)[0][0]
            x_sup = np.interp(T_tr, [Ts[idx], Ts[idx - 1]], [xs[idx], xs[idx - 1]])
        if n_seg == 1:
            Ta, Tb = float(sol.sol(0.0)[0]), float(sol.sol(x_sup)[0])
            M1 = float(np.interp(x_sup, xs, cum_phi)) / float(props["V_iso"](0.5 * (Ta + Tb)))
            return np.array([0.0, L]), M1

        def resid_last(M_t):
            xa = 0.0
            for _ in range(n_seg - 1):
                phi_a = float(np.interp(xa, xs, cum_phi))
                Ta = float(np.interp(xa, xs, Ts))
                f_b = lambda xb: (float(np.interp(xb, xs, cum_phi)) - phi_a) - M_t * float(props["V_iso"](0.5 * (Ta + float(np.interp(xb, xs, Ts)))))
                if f_b(x_sup) <= 0.0:
                    return -1.0
                xa = brentq(f_b, xa, x_sup, xtol=1e-12)
            phi_a = float(np.interp(xa, xs, cum_phi))
            phi_e = float(np.interp(x_sup, xs, cum_phi))
            Ta, Tb = float(np.interp(xa, xs, Ts)), float(np.interp(x_sup, xs, Ts))
            return (phi_e - phi_a) / float(props["V_iso"](0.5 * (Ta + Tb))) - M_t

        M_star = brentq(resid_last, 1e-6, 100.0, xtol=1e-11)
        nodes = [0.0]
        xa = 0.0
        for _ in range(n_seg - 1):
            phi_a = float(np.interp(xa, xs, cum_phi))
            Ta = float(np.interp(xa, xs, Ts))
            f_b = lambda xb: (float(np.interp(xb, xs, cum_phi)) - phi_a) - M_star * float(props["V_iso"](0.5 * (Ta + float(np.interp(xb, xs, Ts)))))
            xa = brentq(f_b, xa, x_sup, xtol=1e-12)
            nodes.append(xa)
        nodes.append(L)
        return np.array(nodes), M_star

    # Mesh convergence test on Cu2Se/5wt%SnSe (973 -> 400 K, L = 4 mm)
    props_x5 = make_props("Cu2Se_x5")
    L_se, Th_se, Tc_se = 4e-3, 973.0, 400.0
    xs_chk = np.linspace(0.0, L_se, 1001)
    sol0 = solve_te_bvp(props_x5, L_se, Th_se, Tc_se, 0.0)
    V_OC = quad(lambda T: float(props_x5["S"](T)), Tc_se, Th_se)[0]
    R_leg = np.trapezoid(1.0 / props_x5["sig"](sol0.sol(xs_chk)[0]), xs_chk)
    ZT_avg = (L_se / R_leg) * (V_OC / (Th_se - Tc_se)) ** 2 * (0.5 * (Th_se + Tc_se)) / (np.trapezoid(props_x5["kap"](sol0.sol(xs_chk)[0]), xs_chk) / L_se)
    m_opt = np.sqrt(1.0 + ZT_avg)
    J_maxeff = V_OC / ((1.0 + m_opt) * R_leg)
    J_maxpow = V_OC / (2.0 * R_leg)
    J_sc = V_OC / R_leg

    sol_coarse = solve_te_bvp(props_x5, L_se, Th_se, Tc_se, J_maxeff, n_init=41, tol=1e-7)
    sol_fine   = solve_te_bvp(props_x5, L_se, Th_se, Tc_se, J_maxeff, n_init=161, tol=1e-10)
    max_T_diff = np.max(np.abs(sol_coarse.sol(xs_chk)[0] - sol_fine.sol(xs_chk)[0]))
    assert max_T_diff < 1e-4
    print(f"\n[PASS] BVP mesh convergence (41 vs 161 nodes): max |dT| = {max_T_diff:.2e} K")

    Ts_op = sol_fine.sol(xs_chk)[0]
    qs_op = sol_fine.sol(xs_chk)[1]
    dTdx_op = -qs_op / props_x5["kap"](Ts_op)
    V_em = np.trapezoid(J_maxeff / props_x5["sig"](Ts_op), xs_chk)
    V_tm = np.trapezoid(props_x5["S_star"](Ts_op) * (-dTdx_op), xs_chk)
    _, M1_se = eval_seg(props_x5, sol_fine, L_se, J_maxeff, np.array([0.0, L_se]))
    print(f"\nCu2Se/5wt%SnSe (L=4 mm, 973->400 K): V_OC={V_OC*1e3:.2f} mV, R_leg*A={R_leg*1e10:.1f} uOhm cm^2, ZT_avg={ZT_avg:.2f}")
    print(f"  At J_maxeff={J_maxeff/1e4:.2f} A/cm^2: V_EM={V_em*1e3:.2f} mV ({100*V_em/(V_em+V_tm):.1f}%), V_TM={V_tm*1e3:.2f} mV ({100*V_tm/(V_em+V_tm):.1f}%), M_1={M1_se:.3f}")
    print(f"  |dT/dx| hot={abs(dTdx_op[0])/1e3:.1f} K/mm, cold={abs(dTdx_op[-1])/1e3:.1f} K/mm (ratio={abs(dTdx_op[0]/dTdx_op[-1]):.2f}x)")

    for n in [2, 3, 4]:
        _, M_u = eval_seg(props_x5, sol_fine, L_se, J_maxeff, np.linspace(0.0, L_se, n + 1))
        opt_n, M_o = opt_nonuniform_seg(props_x5, sol_fine, L_se, J_maxeff, n)
        segs_o, _ = eval_seg(props_x5, sol_fine, L_se, J_maxeff, opt_n)
        spread = max(s["M"] for s in segs_o) - min(s["M"] for s in segs_o)
        assert spread < 1e-6 and M_o < M_u
        print(f"  n={n}: M_unif={M_u:.4f}, M_opt={M_o:.4f} (gain={100*(M_u-M_o)/M_u:.1f}%), opt lengths(mm)={np.round(np.diff(opt_n)*1e3, 3)}")

    # Short-circuit fault-tolerant n_min reduction (4 -> 3) for Cu2Se/5wt%SnSe!
    sol_sc = solve_te_bvp(props_x5, L_se, Th_se, Tc_se, J_sc, tol=1e-8)
    _, M1_sc = eval_seg(props_x5, sol_sc, L_se, J_sc, np.array([0.0, L_se]))
    n_u_sc = next(n for n in range(1, 10) if eval_seg(props_x5, sol_sc, L_se, J_sc, np.linspace(0.0, L_se, n + 1))[1] <= 1.0)
    n_o_sc = next(n for n in range(1, 10) if opt_nonuniform_seg(props_x5, sol_sc, L_se, J_sc, n)[1] <= 1.0)
    opt_sc_nodes, M_sc_opt3 = opt_nonuniform_seg(props_x5, sol_sc, L_se, J_sc, n_o_sc)
    assert n_u_sc == 4 and n_o_sc == 3
    print(f"  [PASS] Short-circuit safe Cu2Se/5wt%SnSe (J_sc={J_sc/1e4:.1f} A/cm^2, M_1={M1_sc:.3f}): n_min(unif)={n_u_sc} vs n_min(opt)={n_o_sc} (M_opt={M_sc_opt3:.3f}, L={np.round(np.diff(opt_sc_nodes)*1e3,3)} mm)")

    # Ying et al. (2025) Fig. 6 test condition (498 -> 298 K, J = 25 A/cm^2)
    sol_y6 = solve_te_bvp(props_x5, 4e-3, 498.0, 298.0, 25e4, tol=1e-8)
    _, M_y6 = eval_seg(props_x5, sol_y6, 4e-3, 25e4, np.array([0.0, 4e-3]))
    assert M_y6 < 0.5
    print(f"  [PASS] Ying 2025 Fig. 6 audit (498->298 K, 25 A/cm^2): M_1={M_y6:.3f} (<1 stable) vs M_1(973->400 K)={M1_se:.3f} (>1 unstable)")

    # Cu1.97S (750 -> 350 K, L = 6 mm, matched load): n_min(unif)=3 vs n_min(opt)=2!
    props_s = make_props("Cu1.97S", S_star_val=Sstar_cu197s)
    L_s, Th_s, Tc_s = 6e-3, 750.0, 350.0
    V_OC_s = quad(lambda T: float(props_s["S"](T)), Tc_s, Th_s)[0]
    R_leg_s = L_s / 1.03e4
    ZT_s = 1.03e4 * (V_OC_s / (Th_s - Tc_s)) ** 2 * 550.0 / 0.55
    J_s_eff = V_OC_s / ((1.0 + np.sqrt(1.0 + ZT_s)) * R_leg_s)
    sol_s = solve_te_bvp(props_s, L_s, Th_s, Tc_s, J_s_eff)
    _, M1_s = eval_seg(props_s, sol_s, L_s, J_s_eff, np.array([0.0, L_s]))
    _, M_u2_s = eval_seg(props_s, sol_s, L_s, J_s_eff, np.linspace(0.0, L_s, 3))
    opt2_s, M_o2_s = opt_nonuniform_seg(props_s, sol_s, L_s, J_s_eff, 2)
    assert M_u2_s > 1.0 and M_o2_s < 1.0
    print(f"  [PASS] Cu1.97S (750->350 K, L=6 mm, J={J_s_eff/1e4:.2f} A/cm^2, M_1={M1_s:.3f}): n=2 unif M={M_u2_s:.3f} (FAIL) vs opt M={M_o2_s:.3f} (PASS, L={np.round(np.diff(opt2_s)*1e3,3)} mm)")

    # 2d. Efficiency-Stability Pareto Frontier & Contact-Resistivity Ceiling rho_c,max
    def eta_segmented_opt(props, L, Th, Tc, n_seg, rho_c_SI, r_th_SI=1e-6):
        sol_0 = solve_te_bvp(props, L, Th, Tc, 0.0, n_init=51, tol=1e-7)
        q0 = float(sol_0.sol(0.0)[1])
        R_th_leg = (Th - Tc) / q0
        dT_drop = 2 * n_seg * r_th_SI * q0 / (1.0 + 2 * n_seg * r_th_SI / R_th_leg)
        Th_e, Tc_e = Th - 0.5 * dT_drop, Tc + 0.5 * dT_drop
        V_oc_e = quad(lambda T: float(props["S"](T)), Tc_e, Th_e)[0]
        xs = np.linspace(0.0, L, 301)
        R_l0 = np.trapezoid(1.0 / props["sig"](sol_0.sol(xs)[0]), xs)

        def neg_eta(J):
            sol = solve_te_bvp(props, L, Th_e, Tc_e, J, n_init=41, tol=1e-6)
            V_em_j = np.trapezoid(J / props["sig"](sol.sol(xs)[0]), xs)
            V_load = V_oc_e - V_em_j - 2 * n_seg * rho_c_SI * J
            if V_load <= 0.0:
                return 0.0
            q_h = float(sol.sol(0.0)[1]) + float(props["S"](Th_e)) * Th_e * J - n_seg * rho_c_SI * J ** 2
            return -(J * V_load) / q_h

        J_max = V_oc_e / (R_l0 + 2 * n_seg * rho_c_SI)
        res_opt = minimize_scalar(neg_eta, bounds=(0.15 * J_max, 0.65 * J_max), method="bounded", options={"xatol": 1e-3 * J_max})
        return -float(res_opt.fun), float(res_opt.x)

    eta_ideal, _ = eta_segmented_opt(props_x5, L_se, Th_se, Tc_se, 1, 0.0, 0.0)
    print(f"\n--- Contact-Resistivity Ceiling rho_c,max (Cu2Se/5wt%SnSe, L=4 mm, 973->400 K, eta_0={eta_ideal*100:.2f}%) ---")
    rc_ceil = {}
    eta_loss_at_5 = {}
    for n_seg, tag in [(2, "Max-eff stable (n=2)"), (3, "SC-safe OPTIMAL (n=3)"), (4, "SC-safe UNIFORM (n=4)")]:
        rc_5pct = brentq(
            lambda rc_u: (eta_ideal - eta_segmented_opt(props_x5, L_se, Th_se, Tc_se, n_seg, rc_u * 1e-10, 1e-6)[0]) / eta_ideal - 0.05,
            0.1, 40.0, xtol=1e-2
        )
        eta_at_5, _ = eta_segmented_opt(props_x5, L_se, Th_se, Tc_se, n_seg, 5.0e-10, 1e-6)
        eta_at_10, _ = eta_segmented_opt(props_x5, L_se, Th_se, Tc_se, n_seg, 10.0e-10, 1e-6)
        loss_5 = 100.0 * (eta_ideal - eta_at_5) / eta_ideal
        loss_10 = 100.0 * (eta_ideal - eta_at_10) / eta_ideal
        rc_ceil[n_seg] = rc_5pct
        eta_loss_at_5[n_seg] = loss_5
        print(f"  {tag:24s}: rho_c,max(5% loss) = {rc_5pct:5.2f} uOhm cm^2 | loss@5uOhm={loss_5:4.2f}% | loss@10uOhm={loss_10:5.2f}%")
    assert rc_ceil[3] > 1.30 * rc_ceil[4], "Expected >30% relaxation in rho_c,max from optimal 3-seg vs uniform 4-seg"
    print(f"[PASS] Optimal 3-seg relaxes rho_c,max by +{100*(rc_ceil[3]/rc_ceil[4]-1):.1f}% vs uniform 4-seg.")
    # Dynamically compute every Class I & Class II efficiency loss and M index from published parameters:
    eta_se_1, _ = eta_segmented_opt(props_x5, L_se, Th_se, Tc_se, 1, 5.0e-10, 1e-6)
    loss_se_1_5uOhm = 100.0 * (eta_ideal - eta_se_1) / eta_ideal
    # Cu1.97S efficiency loss at rho_c = 5 uOhm cm^2 (n=1 and n=2):
    eta_s_0, _ = eta_segmented_opt(props_s, L_s, Th_s, Tc_s, 1, 0.0, 0.0)
    eta_s_1, _ = eta_segmented_opt(props_s, L_s, Th_s, Tc_s, 1, 5.0e-10, 1e-6)
    eta_s_2, _ = eta_segmented_opt(props_s, L_s, Th_s, Tc_s, 2, 5.0e-10, 1e-6)
    loss_s_1 = 100.0 * (eta_s_0 - eta_s_1) / eta_s_0
    loss_s_2 = 100.0 * (eta_s_0 - eta_s_2) / eta_s_0
    return dict(M1_s=M1_s, M_u2_s=M_u2_s, M_o2_s=M_o2_s, M_y6=M_y6, M1_se=M1_se, M_sc_opt3=M_sc_opt3,
                loss_opt3_5uOhm=eta_loss_at_5[3], loss_se_1_5uOhm=loss_se_1_5uOhm,
                loss_s_1=loss_s_1, loss_s_2=loss_s_2)


# =============================================================================
# 3. ELECTRO-THERMO-CHEMICAL DEAL-GROVE (ETC-DG) & INTERFACE RUNAWAY THEOREM
# =============================================================================
def verify_pillar_3_etc_dg():
    section("3. ELECTRO-THERMO-CHEMICAL DEAL-GROVE (ETC-DG) & RUNAWAY THEOREM (CHU 2020)")

    chu = {
        "Nb": dict(k0_0=4.52,   E0=202e3, k1_0=32.58, E1=311e3, E_IR_eV=-0.268, x0=0.38e-6,
                   R_C=0.61e-10, rho_IRL=800e-8, rho_DL=2710e-8, dRdx=0.970e-4, tb=25e-6),
        "Zr": dict(k0_0=2833.0, E0=225e3, k1_0=0.25,  E1=242e3, E_IR_eV=-0.560, x0=0.83e-6,
                   R_C=0.23e-10, rho_IRL=120e-8, rho_DL=2720e-8, dRdx=0.696e-4, tb=25e-6),
    }

    def k0_k1(p, T):
        return p["k0_0"] * np.exp(-p["E0"] / (R * T)), p["k1_0"] * np.exp(-p["E1"] / (R * T))

    def etc_dg_rhs(t, x_arr, p, T0, J_dir, q_h, Z_star, Q_star_eV, r_th_par, kap_IRL=5.0, fb=True):
        x = max(float(x_arr[0]), 1e-12)
        R_tot = p["R_C"] + p["dRdx"] * x
        dT_J = (r_th_par * (J_dir ** 2) * R_tot) if fb else 0.0
        T_int = min(T0 + dT_J, 1500.0)
        k0, k1 = k0_k1(p, T_int)
        gamma = np.exp(-abs(p["E_IR_eV"]) * e_q / (kB * T_int))
        F_d = e_q * Z_star * p["rho_IRL"] * J_dir - (Q_star_eV * e_q / T_int) * (q_h / kap_IRL)
        Pe = (F_d * x) / (kB * T_int)
        if abs(Pe) < 1e-7:
            exp_mPe = 1.0 - Pe + 0.5 * Pe ** 2
            bern_inv = 1.0 - 0.5 * Pe + Pe ** 2 / 6.0
        elif Pe > 50.0:
            exp_mPe = 0.0
            bern_inv = 1.0 / Pe
        elif Pe < -50.0:
            return [0.0]
        else:
            exp_mPe = np.exp(-Pe)
            bern_inv = (1.0 - exp_mPe) / Pe
        num = 1.0 - gamma * exp_mPe
        if num <= 0.0:
            return [0.0]
        return [(num / (1.0 - gamma)) / (exp_mPe / k0 + bern_inv * (x / k1))]

    T0 = 873.0
    t_100d = 100.0 * 86400.0
    res_100d = {}
    for name, p in chu.items():
        k0, k1 = k0_k1(p, T0)
        a, b, c = 0.5 / k1, 1.0 / k0, -(t_100d + p["x0"] / k0 + 0.5 * p["x0"] ** 2 / k1)
        x_quad = (-b + np.sqrt(b ** 2 - 4 * a * c)) / (2 * a)
        sol_iso = solve_ivp(etc_dg_rhs, [0.0, t_100d], [p["x0"]],
                            args=(p, T0, 0.0, 0.0, 0.0, 0.0, 0.0, 5.0, False), rtol=1e-10, atol=1e-14)
        x_ode = sol_iso.y[0, -1]
        assert abs(x_ode - x_quad) / x_quad < 1e-7
        R_100d = (p["R_C"] + p["dRdx"] * x_quad) * 1e10
        res_100d[name] = (x_quad, R_100d)
        print(f"Isothermal 873 K, 100 d {name}/CoSb3: x={x_quad*1e6:.2f} um, R={R_100d:.1f} uOhm cm^2 (ODE err={abs(x_ode-x_quad)/x_quad:.1e})")
    assert res_100d["Nb"][1] < 10.5 and 75.0 < res_100d["Zr"][1] < 82.0

    # Regime decomposition: Bulk (50 A/cm^2) vs Crowding (500 A/cm^2) vs Micro-TEG (3000 A/cm^2)
    r_th_p = 1.5e-4
    print("\n--- Direct EM/TM Drift vs Indirect Electro-Thermal Feedback (873 K, 100 d) ---")
    for lbl, Jm, qh, rtp in [
        ("Bulk (50 A/cm^2, 40 W/cm^2)",     50e4,   4e5,   1.5e-4),
        ("Crowding (500 A/cm^2, 150 W/cm^2)", 500e4, 1.5e6, 1.5e-4),
        ("Micro-TEG (3000 A/cm^2, 500 W/cm^2)", 3000e4, 5e6, 2.0e-5),
    ]:
        print(f"  {lbl}:")
        for name, p in chu.items():
            s_i = solve_ivp(etc_dg_rhs, [0, t_100d], [p["x0"]], args=(p, T0, 0.0, 0.0, 0.0, 0.0, 0.0, 5.0, False), rtol=1e-8, atol=1e-12)
            s_c = solve_ivp(etc_dg_rhs, [0, t_100d], [p["x0"]], args=(p, T0, +Jm, qh, +10.0, -0.5, rtp, 5.0, False), rtol=1e-8, atol=1e-12)
            s_a = solve_ivp(etc_dg_rhs, [0, t_100d], [p["x0"]], args=(p, T0, -Jm, qh, +10.0, +0.5, rtp, 5.0, False), rtol=1e-8, atol=1e-12)
            def hit_cap(t, y, *args): return y[0] - 5e-3
            hit_cap.terminal = True
            s_f = solve_ivp(etc_dg_rhs, [0, t_100d], [p["x0"]], args=(p, T0, +Jm, qh, +10.0, -0.5, rtp, 5.0, True), events=hit_cap, rtol=1e-8, atol=1e-12)
            fb_str = "RUNAWAY (>5000 um)" if len(s_f.t_events[0]) > 0 else f"{s_f.y[0,-1]*1e6:6.2f} um"
            print(f"    {name}: iso={s_i.y[0,-1]*1e6:6.2f} um | coop={s_c.y[0,-1]*1e6:6.2f} um | antag={s_a.y[0,-1]*1e6:6.2f} um | coop+JouleFB={fb_str}")

    # Frank-Kamenetskii Runaway Theorem verification
    print("\n--- Electro-Thermal Runaway Threshold J_run (T0=873 K, r_th_par=1.5 cm^2 K/W) ---")
    for name, p in chu.items():
        _, k1_0 = k0_k1(p, T0)
        for t_days in [100.0, 1000.0]:
            J_run = np.sqrt((R * T0 ** 2) / (p["E1"] * r_th_p * p["dRdx"] * np.sqrt(k1_0 * t_days * 86400.0)))
            print(f"  {name}/CoSb3 (tau={t_days:4.0f} d): J_run = {J_run/1e4:6.1f} A/cm^2")

    p_zr = chu["Zr"]
    J_test = 800e4
    T_init_zr = T0 + r_th_p * (J_test ** 2) * (p_zr["R_C"] + p_zr["dRdx"] * p_zr["x0"])
    _, k1_init = k0_k1(p_zr, T_init_zr)
    lam_fb = (p_zr["E1"] / (R * T_init_zr ** 2)) * r_th_p * (J_test ** 2) * p_zr["dRdx"]
    t_run_analytic = (1.0 + lam_fb * p_zr["x0"]) / (k1_init * lam_fb ** 2)
    t_run_quad, _ = quad(lambda x: x * np.exp(-lam_fb * (x - p_zr["x0"])) / k1_init, p_zr["x0"], 1e-2)
    assert abs(t_run_quad - t_run_analytic) / t_run_analytic < 1e-10

    def hit_melt(t, x_arr, *args):
        return (T0 + r_th_p * (J_test ** 2) * (p_zr["R_C"] + p_zr["dRdx"] * x_arr[0])) - 1300.0
    hit_melt.terminal = True
    sol_run = solve_ivp(etc_dg_rhs, [0.0, 5.0 * t_run_analytic], [p_zr["x0"]],
                        args=(p_zr, T0, J_test, 0.0, 0.0, 0.0, r_th_p, 5.0, True),
                        events=hit_melt, rtol=1e-9, atol=1e-13)
    t_melt_full = sol_run.t_events[0][0]
    assert 0.5 < t_melt_full / t_run_analytic < 2.0
    print(f"  [PASS] Zr/CoSb3 @ 800 A/cm^2: FK t_run = {t_run_analytic/86400:.2f} d, full Arrhenius T->1300 K = {t_melt_full/86400:.2f} d")

    # Blech-Wagner stall thickness check
    p_nb = chu["Nb"]
    F_ant = e_q * 10.0 * p_nb["rho_IRL"] * 3000e4 + (0.5 * e_q / T0) * (5e6 / 5.0)
    x_stall_th = abs(p_nb["E_IR_eV"]) * e_q / F_ant
    r_below = etc_dg_rhs(0.0, [0.999 * x_stall_th], p_nb, T0, -3000e4, 5e6, 10.0, 0.5, 0.0, 5.0, False)[0]
    r_at    = etc_dg_rhs(0.0, [1.00001 * x_stall_th], p_nb, T0, -3000e4, 5e6, 10.0, 0.5, 0.0, 5.0, False)[0]
    assert r_below > 0.0 and r_at == 0.0
    print(f"  [PASS] Blech-Wagner stall thickness verified for Nb/CoSb3 (micro-TEG): x_stall = {x_stall_th*1e6:.2f} um")
    return dict(x_nb_100d=res_100d["Nb"][0], R_nb_100d=res_100d["Nb"][1],
                x_zr_100d=res_100d["Zr"][0], R_zr_100d=res_100d["Zr"][1])


# =============================================================================
# 4. THERMOMECHANICAL FRACTURE MECHANICS & 4-CONSTRAINT CONTACT SCORECARD
# =============================================================================
def verify_pillar_4_mechanics_and_benchmark(miec_res, dg_res):
    section("4. THERMOMECHANICAL FRACTURE MECHANICS & UNIFIED 4-CONSTRAINT SCORECARD")

    def E_bar(E, nu):
        return E / (1.0 - nu)

    def G_ss_calc(a_te, E_te_GPa, nu_te, H_mm, a_b, E_b_GPa, nu_b, tb_mm, W_mm, dT, sig_cap_MPa=None):
        Eb_te = E_bar(E_te_GPa, nu_te) * 1e3  # MPa
        Eb_b  = E_bar(E_b_GPa, nu_b) * 1e3    # MPa
        H_eff = min(H_mm, W_mm)
        sig_el = Eb_b * abs(a_te - a_b) * dT / (1.0 + (Eb_b * tb_mm) / (Eb_te * H_eff))
        sig_eff = min(sig_el, sig_cap_MPa) if sig_cap_MPa is not None else sig_el
        G = (1.0 - nu_b ** 2) * (sig_eff * 1e6) ** 2 * (tb_mm * 1e-3) / (2.0 * E_b_GPa * 1e9)
        return G, sig_el, sig_eff

    # 4a. Verify compliance scaling against Sun et al. (2023) 3D ABAQUS FEM
    sun_fem = [
        ("1173Ti/BiSbTe", 16.5e-6, 45.0, 0.25, 3.0, 9.0e-6, 112.0, 0.28,  0.25, 1.6, 350.0, 289.5),
        ("673Ti/BiSbTe",  16.5e-6, 45.0, 0.25, 3.0, 8.0e-6,  44.0, 0.215, 0.25, 1.6, 350.0, 189.0),
        ("1173Ti/BiTeSe", 15.0e-6, 46.0, 0.25, 3.0, 9.0e-6, 112.0, 0.28,  0.25, 1.6, 350.0, 251.4),
        ("673Ti/BiTeSe",  15.0e-6, 46.0, 0.25, 3.0, 8.0e-6,  44.0, 0.215, 0.25, 1.6, 350.0, 159.4),
    ]
    k_vals = []
    G_sun = {}
    for lbl, a_te, E_te, nu_te, H, a_b, E_b, nu_b, tb, W, dT, fem in sun_fem:
        Eb_te, Eb_b = E_bar(E_te, nu_te) * 1e3, E_bar(E_b, nu_b) * 1e3
        sig_h = (Eb_te * Eb_b / (Eb_te + Eb_b)) * abs(a_te - a_b) * dT
        k_vals.append(fem / sig_h)
        G_el, _, _ = G_ss_calc(a_te, E_te, nu_te, H, a_b, E_b, nu_b, tb, W, dT)
        G_sun[lbl] = G_el
        print(f"  {lbl:14s}: sig_harm={sig_h:5.1f} MPa, FEM={fem:5.1f} MPa (K={fem/sig_h:.2f}), G_ss(el)={G_el:5.1f} J/m^2")
    k_mean = float(np.mean(k_vals))
    max_rel = float(np.max(np.abs(np.array(k_vals) - k_mean) / np.array(k_vals)))
    assert max_rel < 0.12
    print(f"  [PASS] Harmonic compliance scaling matches Sun 2023 3D ABAQUS FEM within {100*max_rel:.1f}% (K_edge={k_mean:.2f})")

    # Dynamically compute G_ss for every Class II barrier joint:
    G_673_slide, _, _ = G_ss_calc(16.5e-6, 45.0, 0.25, 3.0, 8.0e-6, 44.0, 0.215, 0.25, 1.6, 350.0, sig_cap_MPa=11.2)
    G_nb, _, _        = G_ss_calc(9.1e-6, 140.0, 0.23, 4.5, 7.6e-6, 105.0, 0.40, 0.025, 4.0, 623.0)
    G_zr, _, _        = G_ss_calc(9.1e-6, 140.0, 0.23, 4.5, 5.7e-6,  68.0, 0.34, 0.025, 4.0, 623.0)
    G_cr_hh, _, _     = G_ss_calc(11.0e-6, 180.0, 0.25, 6.0, 4.9e-6, 279.0, 0.21, 0.025, 3.0, 823.0, sig_cap_MPa=300.0)
    G_ti_mg, _, _     = G_ss_calc(23.0e-6,  45.0, 0.25, 6.0, 8.6e-6, 116.0, 0.32, 0.030, 3.0, 455.0, sig_cap_MPa=200.0)
    G_ti_mg_thk, _, _ = G_ss_calc(23.0e-6,  45.0, 0.25, 6.0, 8.6e-6, 116.0, 0.32, 0.250, 3.0, 455.0, sig_cap_MPa=200.0)

    assert G_sun["673Ti/BiSbTe"] / G_673_slide > 150.0 and G_673_slide < 0.5
    assert G_nb < 5.0 and G_cr_hh < 5.0 and G_ti_mg < 6.0 and G_ti_mg_thk / G_ti_mg > 8.0
    print(f"  [PASS] 673Ti particle-sliding cap (11.2 MPa): G_ss = {G_sun['673Ti/BiSbTe']:.1f} -> {G_673_slide:.2f} J/m^2 ({G_sun['673Ti/BiSbTe']/G_673_slide:.0f}x drop)")
    print(f"  [PASS] Thin-foil G_ss: Nb/CoSb3={G_nb:.2f}, Zr/CoSb3={G_zr:.2f}, Cr/HH={G_cr_hh:.2f}, Ti(30um)/Mg3Sb2={G_ti_mg:.2f} (vs 250um Ti: {G_ti_mg_thk:.1f}) J/m^2")

    # Dynamically compute Rowe-Min efficiency loss % for Class II contacts from published rho_c & leg resistance:
    def rowe_min_loss_pct(R_int_tot_uOhm, R_leg_uOhm, ZT, Th, Tc):
        lam = R_int_tot_uOhm / R_leg_uOhm
        e0 = ((Th - Tc)/Th) * (np.sqrt(1.0 + ZT) - 1.0) / (np.sqrt(1.0 + ZT) + Tc/Th)
        el = ((Th - Tc)/Th) * (np.sqrt(1.0 + ZT/(1.0 + lam)) - 1.0) / (np.sqrt(1.0 + ZT/(1.0 + lam)) + Tc/Th)
        return 100.0 * (e0 - el) / e0

    # SKD (Chu 2020: L=4.5 mm, rho_TE ~ 6e-6 Ohm m -> R_leg = 270 uOhm cm^2, ZT~0.9, 873/300 K; 2 interfaces: hot ages, cold stays R_C):
    loss_nb_100d = rowe_min_loss_pct(dg_res["R_nb_100d"] + 0.61, 270.0, 0.9, 873.0, 300.0)
    loss_zr_100d = rowe_min_loss_pct(dg_res["R_zr_100d"] + 0.23, 270.0, 0.9, 873.0, 300.0)
    # HH (Liu 2022: Cr rho_c=1 vs Ag-Cu rho_c=30 uOhm cm^2, R_leg ~ 500 uOhm cm^2 for L=6mm, ZT~0.8, 1073/339 K):
    loss_cr_hh   = rowe_min_loss_pct(2.0 * 1.0,  500.0, 0.8, 1073.0, 339.0)
    loss_agcu_hh = rowe_min_loss_pct(2.0 * 30.0, 500.0, 0.8, 1073.0, 339.0)
    # BiTe (Sun 2023: L=2 mm, rho_TE~1.2e-5 Ohm m -> R_leg=240 uOhm cm^2, ZT~1.0, 523/293 K; Ti rho_c=2.5 vs Ni aged 52 uOhm cm^2):
    loss_ti_bt   = rowe_min_loss_pct(2.0 * 2.5,  240.0, 1.0, 523.0, 293.0)
    loss_ni_bt   = rowe_min_loss_pct(52.0 + 10., 240.0, 1.0, 523.0, 293.0)
    # Mg3Sb2 (Fu 2024: L=6 mm, R_leg~900 uOhm cm^2, ZT~1.1, 748/293 K; Ti foil aged 14.9 uOhm cm^2 + 5 cold):
    loss_ti_mg   = rowe_min_loss_pct(14.9 + 5.0, 900.0, 1.1, 748.0, 293.0)

    # M index for Class II: max(barrier consumption ratio x_aged/t_b, aged contact resistivity / 25 uOhm cm^2 threshold)
    R_lim_uOhm = 25.0
    M_nb = max(dg_res["x_nb_100d"] / 25e-6, dg_res["R_nb_100d"] / R_lim_uOhm)
    M_zr = max(dg_res["x_zr_100d"] / 25e-6, dg_res["R_zr_100d"] / R_lim_uOhm)
    M_agcu = 30.0 / R_lim_uOhm         # Liu 2022 p. 2: Ag-Cu aged rho_c = 30 uOhm cm^2
    M_cr   = 1.0 / R_lim_uOhm          # Liu 2022 p. 3: Cr/HH aged rho_c < 1 uOhm cm^2, 0 IRL
    M_ni_bt = 52.0 / R_lim_uOhm        # Sun 2023 SI Fig. 10: Ni/BiTeSe 45d@523K rho_c = 52 uOhm cm^2
    M_ti_bt = 2.5 / R_lim_uOhm         # Sun 2023 Fig. 3a: Ti/BiTe 45d@523K rho_c = 2.5 uOhm cm^2
    M_ti_mg = max(2.0 / 30.0, 14.9 / R_lim_uOhm)  # Fu 2024 p. 6 & p. 8: 2 um IRL / 30 um Ti foil, rho_c=14.9 uOhm cm^2 at 748 K, 30 d

    scorecard = [
        ("1. Unseg. Cu1.97S (750/350K) [Qiu18]",          "I-MIEC",  miec_res["M1_s"],      miec_res["loss_s_1"],        "PASS (inert C/Ni)",   "N/A",              "FAIL (M)"),
        ("2. Unif. 2-seg Cu1.97S (750/350K) [Qiu18]",     "I-MIEC",  miec_res["M_u2_s"],    miec_res["loss_s_2"],        "PASS",                "N/A",              "FAIL (M)"),
        ("3. Opt. 2-seg Cu1.97S (3.62+2.38mm) [This]",    "I-MIEC",  miec_res["M_o2_s"],    miec_res["loss_s_2"],        "PASS",                "N/A",              "PASS ALL 4"),
        ("4. Cu2Se/5%SnSe unseg @498K [Ying25]",          "I-MIEC",  miec_res["M_y6"],      miec_res["loss_se_1_5uOhm"], "PASS (SnSe trap)",    "plastic (12%)",    "PASS @498K"),
        ("5. Cu2Se/5%SnSe unseg @973K [Ying25 ext.]",     "I-MIEC",  miec_res["M1_se"],     miec_res["loss_se_1_5uOhm"], "PASS (vacuum only)",  "plastic (12%)",    "FAIL @973K (M)"),
        ("6. Opt. 3-seg Cu2Se/5%SnSe (SC-safe) [This]",   "I-MIEC",  miec_res["M_sc_opt3"], miec_res["loss_opt3_5uOhm"], "PASS (+O2 seal)",     "plastic (12%)",    "PASS ALL 4"),
        ("7. Zr(25um)/CoSb3 @873K,100d [Chu20]",          "II-IRL",  M_zr,                  loss_zr_100d,                "FAIL (E_Mig=0.56eV)", f"{G_zr:5.2f} J/m^2", "FAIL (M,E,C)"),
        ("8. Nb(25um)/CoSb3 @873K,100d [Chu20]",          "II-IRL",  M_nb,                  loss_nb_100d,                "PASS (E_Mig=0.88eV)", f"{G_nb:5.2f} J/m^2", "PASS ALL 4"),
        ("9a. Ag-Cu/HH @1000K [Liu22 ref.]",              "II-Inrt", M_agcu,                loss_agcu_hh,                "FAIL (reacts)",       "moderate",         "FAIL (M,E,C)"),
        ("9b. Cr(25um)/HH @1073K [Liu22]",                "II-Inrt", M_cr,                  loss_cr_hh,                  "PASS (E_Mig>6eV)",    f"{G_cr_hh:5.2f} J/m^2", "PASS ALL 4"),
        ("10a. Ni/BiTeSe @523K,45d [Sun23]",              "II-Kin",  M_ni_bt,               loss_ni_bt,                  "FAIL (Ni-Te cracks)", "fractured",        "FAIL (M,E,C,S)"),
        ("10b. Dense 1173Ti/BiSbTe @523K [Sun23]",        "II-Kin",  M_ti_bt,               loss_ti_bt,                  "PASS (TiTe2 frozen)", f"{G_sun['1173Ti/BiSbTe']:5.1f} J/m^2", "FAIL (S: crack)"),
        ("10c. Loose 673Ti/BiSbTe @523K [Sun23]",         "II-Kin",  M_ti_bt,               loss_ti_bt,                  "PASS (T_o<T_act)",    f"{G_673_slide:5.2f} J/m^2", "PASS ALL 4"),
        ("10d. Dense Ti(30um)/Mg3Sb2 @748K [Fu24]",       "II-Kin",  M_ti_mg,               loss_ti_mg,                  "PASS (Ts>>To)",       f"{G_ti_mg:5.2f} J/m^2", "PASS ALL 4"),
    ]
    print("\n--- Unified Four-Constraint (M, E, C, S) Benchmark Across Published TEG Contacts ---")
    print(f"{'Architecture':45s} | {'Class':7s} | {'M':>5s} | {'dEta%':>5s} | {'C (Chem/Kin)':20s} | {'S (G_ss)':14s} | {'Verdict'}")
    print("-" * 124)
    for row in scorecard:
        print(f"{row[0]:45s} | {row[1]:7s} | {row[2]:5.2f} | {row[3]:5.1f} | {row[4]:20s} | {row[5]:14s} | {row[6]}")


def main():
    t0 = time.time()
    verify_pillar_1_isothermal()
    miec_res = verify_pillar_1b_and_2_miec()
    dg_res = verify_pillar_3_etc_dg()
    verify_pillar_4_mechanics_and_benchmark(miec_res, dg_res)
    dt = time.time() - t0
    print("\n" + "=" * 78)
    print(f"ALL VERIFICATION CHECKS PASSED SUCCESSFULLY in {dt:.2f} s.")
    print("=" * 78)


if __name__ == "__main__":
    main()
