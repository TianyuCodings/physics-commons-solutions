#!/usr/bin/env python3
"""Certified Swap MC equilibration and extended-Hessian / Woodbury analysis of the
3D Lerner (2019) / Pica Ciamarra (2026) non-additive r^-10 polydisperse liquid.

Implements four documented equilibration tests at every temperature T:
  1. Two-sided hot-quench (T_init=1.50) vs cold-anneal/re-heat (T_cold < T) convergence
     in BOTH thermal potential energy u = U/N and inherent-structure energy u_IS = U_IS/N.
  2. Equilibration duration t_eq >= 20 * tau_alpha^sw(T), where tau_alpha^sw(T) is measured
     directly from F_Theta(0.30 l_0, dt) = 1/e under the equilibration swap dynamics (p_s=0.20).
  3. Two-time Time-Translation Invariance (TTI / zero-aging) test comparing
     F_Theta(0.30 l_0; t_w, t_w + dt) and tau_alpha^sw(t_w) at two waiting times t_w1 < t_w2
     separated by multiple relaxation times.
  4. Stationarity of u(t) and Metropolis swap acceptance p_acc(t) between first and second
     halves of the post-equilibration production window.

Usage:
  NUMBA_NUM_THREADS=24 python3 -u run_equilibration.py --mode cold40
  NUMBA_NUM_THREADS=24 python3 -u run_equilibration.py --mode highT
  NUMBA_NUM_THREADS=24 python3 -u run_equilibration.py --mode benchmark
"""
import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
os.environ.setdefault("NUMEXPR_NUM_THREADS", "1")

import argparse
import json
import math
import sys
import time
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from scipy.linalg import eigh
from scipy.optimize import minimize
from scipy.special import erf

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lerner_mc_fast as lmc

RHO = 0.58
L0 = RHO ** (-1.0 / 3.0)
SMAX = 2.20
NA_PARAM = 0.1
XC = 1.4
XC2 = XC * XC
C0 = -1.9360103298820364
C2 = 2.4694009309719855
C4 = -1.0799129435737549
C6 = 0.16070133088895161


def lerner_energy_and_grad(pos_flat, sig, L, iu, ju):
    N = len(sig)
    pos = pos_flat.reshape(N, 3)
    dx = pos[iu] - pos[ju]
    dx -= L * np.round(dx / L)
    r2 = np.sum(dx * dx, axis=-1)
    si = sig[iu]; sj = sig[ju]
    sij = 0.5 * (si + sj) * (1.0 - NA_PARAM * np.abs(si - sj))
    sij2 = sij * sij
    u = r2 / sij2
    mask = u < XC2
    iu_m = iu[mask]; ju_m = ju[mask]; u_m = u[mask]; sij2_m = sij2[mask]
    inv_u = 1.0 / u_m
    inv_u5 = inv_u ** 5
    phi = inv_u5 + C0 + u_m * (C2 + u_m * (C4 + u_m * C6))
    dphi = -5.0 * inv_u5 * inv_u + C2 + u_m * (2.0 * C4 + 3.0 * C6 * u_m)
    E = float(np.sum(phi))
    f_coeff = (2.0 * dphi / sij2_m)[:, None] * dx[mask]
    grad = np.zeros((N, 3))
    np.add.at(grad, iu_m, f_coeff)
    np.add.at(grad, ju_m, -f_coeff)
    return E, grad.ravel()


def lerner_extended_hessian(pos, sig, L):
    N = len(sig)
    dx = pos[:, None, :] - pos[None, :, :]
    dx -= L * np.round(dx / L)
    r2 = np.sum(dx * dx, axis=-1)
    iu, ju = np.triu_indices(N, k=1)
    si = sig[iu]; sj = sig[ju]
    eps = np.where(si >= sj, 1.0, -1.0)
    sij = 0.5 * (si + sj) * (1.0 - NA_PARAM * np.abs(si - sj))
    sij2 = sij * sij
    u = r2[iu, ju] / sij2
    mask = u < XC2
    iu, ju, u = iu[mask], ju[mask], u[mask]
    si, sj, eps = si[mask], sj[mask], eps[mask]
    s, s2 = sij[mask], sij2[mask]
    dvec = dx[iu, ju, :]

    inv_u = 1.0 / u
    inv_u5 = inv_u ** 5
    dphi = -5.0 * inv_u5 * inv_u + C2 + u * (2.0 * C4 + 3.0 * C6 * u)
    d2phi = 30.0 * inv_u5 * inv_u * inv_u + 2.0 * C4 + 6.0 * C6 * u

    dV_ds = dphi * (-2.0 * u / s)
    d2V_ds2 = (d2phi * (4.0 * u * u) + dphi * (6.0 * u)) / s2
    d2V_drds_coeff = -(4.0 * (d2phi * u + dphi)) / (s2 * s)

    ds_di = 0.5 - NA_PARAM * eps * si
    ds_dj = 0.5 + NA_PARAM * eps * sj
    d2s_di2 = -NA_PARAM * eps
    d2s_dj2 = +NA_PARAM * eps

    H_rr = np.zeros((3 * N, 3 * N))
    H_rs = np.zeros((3 * N, N))
    H_ss = np.zeros((N, N))
    g_s = np.zeros(N)

    for k in range(len(iu)):
        i, j = iu[k], ju[k]
        dv = dvec[k]
        Kij = (4.0 * d2phi[k] / (s2[k] * s2[k])) * np.outer(dv, dv) + (2.0 * dphi[k] / s2[k]) * np.eye(3)
        si3, sj3 = 3 * i, 3 * j
        H_rr[si3:si3+3, si3:si3+3] += Kij
        H_rr[sj3:sj3+3, sj3:sj3+3] += Kij
        H_rr[si3:si3+3, sj3:sj3+3] -= Kij
        H_rr[sj3:sj3+3, si3:si3+3] -= Kij

        v_i = d2V_drds_coeff[k] * ds_di[k] * dv
        v_j = d2V_drds_coeff[k] * ds_dj[k] * dv
        H_rs[si3:si3+3, i] += v_i
        H_rs[sj3:sj3+3, i] -= v_i
        H_rs[si3:si3+3, j] += v_j
        H_rs[sj3:sj3+3, j] -= v_j

        g_s[i] += dV_ds[k] * ds_di[k]
        g_s[j] += dV_ds[k] * ds_dj[k]
        H_ss[i, i] += d2V_ds2[k] * ds_di[k] ** 2 + dV_ds[k] * d2s_di2[k]
        H_ss[j, j] += d2V_ds2[k] * ds_dj[k] ** 2 + dV_ds[k] * d2s_dj2[k]
        hij_s = d2V_ds2[k] * ds_di[k] * ds_dj[k]
        H_ss[i, j] += hij_s
        H_ss[j, i] += hij_s

    return H_rr, H_rs, H_ss, g_s


def harmonic_plateau_overlap(a, delta_var, rho=RHO):
    qr = (4.0 * math.pi / 3.0) * rho * (a ** 3)
    if delta_var <= 0.0:
        return 1.0
    sig1d = math.sqrt(2.0 * delta_var / 3.0)
    x = a / (math.sqrt(2.0) * sig1d)
    p_in = erf(x) - (2.0 / math.sqrt(math.pi)) * x * math.exp(-x * x)
    return (p_in - qr) / (1.0 - qr)


def quench_one_is(args):
    pos, sig, L = args
    N = len(sig)
    iu, ju = np.triu_indices(N, k=1)
    res = minimize(lerner_energy_and_grad, pos.ravel(), args=(sig, L, iu, ju), jac=True,
                   method="L-BFGS-B", options={"gtol": 1e-10, "ftol": 1e-15, "maxiter": 4000})
    pos_is = res.x.reshape(N, 3) % L
    E_is, g_is = lerner_energy_and_grad(pos_is.ravel(), sig, L, iu, ju)
    gmax = float(np.max(np.abs(g_is)))
    return pos_is, E_is / N, gmax


def analyze_hessian_one(args):
    pos, sig, L, T = args
    N = len(sig)
    pos_is, u_is, gmax = quench_one_is((pos, sig, L))
    H_rr, H_rs, H_ss, _ = lerner_extended_hessian(pos_is, sig, L)
    ev_r, ec_r = eigh(H_rr)
    pm_r = ev_r > 1e-6
    n_pos_r = int(np.sum(pm_r))
    if n_pos_r < 3 * N - 3:
        return {"ok": False, "u_is": u_is, "gmax": gmax, "n_pos_r": n_pos_r}

    H_rr_p = (ec_r[:, pm_r] / ev_r[pm_r]) @ ec_r[:, pm_r].T
    d_ref = float((T / N) * np.sum(1.0 / ev_r[pm_r]))

    e1 = np.ones((N, 1)) / math.sqrt(N)
    Pi_s = np.eye(N) - e1 @ e1.T
    H_se = Pi_s @ (H_ss - H_rs.T @ H_rr_p @ H_rs) @ Pi_s
    ev_se, ec_se = eigh(H_se)
    iz = int(np.argmax(np.abs(ec_se.T @ e1.ravel())))
    keep = np.arange(N) != iz
    n_neg = int(np.sum(ev_se[keep] < -1e-6))
    frac_neg = n_neg / float(N - 1)

    # Stable extended-diameter subspace ev_se > 0.25 (and also check cutoff 0.10 and 0.50!)
    st = keep & (ev_se > 0.25)
    U_st = ec_se[:, st]
    H_se_p = (U_st / ev_se[st]) @ U_st.T
    A = H_rr_p @ H_rs
    d_is_sw = float((T / N) * np.trace(A @ H_se_p @ A.T))

    # Direct Schur-complement check of Woodbury IS identity
    H_rs_u = H_rs @ U_st
    H_ss_u = U_st.T @ H_ss @ U_st
    H_eff_u = H_rr - H_rs_u @ np.linalg.solve(H_ss_u, H_rs_u.T)
    ev_eu = eigh(H_eff_u, eigvals_only=True)
    d_sw_direct = float((T / N) * np.sum(1.0 / ev_eu[ev_eu > 1e-6]))
    wb_err = abs((d_sw_direct - d_ref) - d_is_sw) / d_ref

    # Sensitivity check at cutoff 0.10 and 0.50
    st10 = keep & (ev_se > 0.10)
    d_is_10 = float((T / N) * np.trace(A @ ((ec_se[:, st10] / ev_se[st10]) @ ec_se[:, st10].T) @ A.T))
    st50 = keep & (ev_se > 0.50)
    d_is_50 = float((T / N) * np.trace(A @ ((ec_se[:, st50] / ev_se[st50]) @ ec_se[:, st50].T) @ A.T))

    a15, a30 = 0.15 * L0, 0.30 * L0
    d_sw = d_ref + d_is_sw
    dq_th15 = harmonic_plateau_overlap(a15, d_ref) - harmonic_plateau_overlap(a15, d_sw)
    dq_th30 = harmonic_plateau_overlap(a30, d_ref) - harmonic_plateau_overlap(a30, d_sw)
    dq_is15 = 1.0 - harmonic_plateau_overlap(a15, d_is_sw)

    return {
        "ok": True, "u_is": u_is, "gmax": gmax, "n_pos_r": n_pos_r,
        "d_ref": d_ref, "d_sw": d_sw, "d_is_sw": d_is_sw, "ratio": d_sw / d_ref,
        "ratio_c10": (d_ref + d_is_10) / d_ref, "ratio_c50": (d_ref + d_is_50) / d_ref,
        "frac_neg": frac_neg, "wb_err": wb_err,
        "dq_th15": dq_th15, "dq_th30": dq_th30, "dq_is15": dq_is15,
    }


def interp_tau(ts, F_curve, target=math.exp(-1.0)):
    idx = np.where(F_curve <= target)[0]
    if len(idx) == 0 or idx[0] == 0:
        return float("nan")
    i1 = int(idx[0]); i0 = i1 - 1
    if ts[i0] <= 0:
        return float(ts[i1])
    lt = math.log(ts[i0]) + (target - F_curve[i0]) / (F_curve[i1] - F_curve[i0]) * (math.log(ts[i1]) - math.log(ts[i0]))
    return math.exp(lt)


def run_one_temperature(T, n_eq, n_tti_win, delta, pos_hot_init, sig_hot_init,
                        pos_cold_init, sig_cold_init, out_dir, seed_base, n_hess_workers=12):
    """Run 24 replicas (12 hot-start + 12 cold-start) at temperature T with full
    documented equilibration tests, save equilibrated configs & full diagnostics."""
    t0 = time.time()
    n_half = pos_hot_init.shape[0]
    n_cfg = 2 * n_half
    N = pos_hot_init.shape[1]
    L = (N / RHO) ** (1.0 / 3.0)
    a_arr = np.array([0.15, 0.20, 0.25, 0.30, 0.35]) * L0
    r_skin = 0.60
    p_eq = 0.20

    pos_b = np.concatenate([pos_hot_init.copy(), pos_cold_init.copy()], axis=0)
    unw_b = pos_b.copy()
    sig_b = np.concatenate([sig_hot_init.copy(), sig_cold_init.copy()], axis=0)
    seeds = np.array([seed_base + 1000003 * (c + 1) for c in range(n_cfg)], dtype=np.uint64)

    # Record initial u and u_IS for hot vs cold bracketing proof!
    u_init = np.array([lmc.total_energy_exact(pos_b[c], sig_b[c], L) / N for c in range(n_cfg)])
    with ProcessPoolExecutor(max_workers=n_hess_workers) as ex:
        q_init = list(ex.map(quench_one_is, [(pos_b[c], sig_b[c], L) for c in range(n_cfg)]))
    uis_init = np.array([q[1] for q in q_init])
    print(f"\n=== T = {T:.2f} (N={N}, n_cfg={n_cfg}: {n_half} hot + {n_half} cold, t_eq={n_eq}, t_tti={n_tti_win}) ===", flush=True)
    print(f"  Init bracket: u_hot={np.mean(u_init[:n_half]):.5f}, u_cold={np.mean(u_init[n_half:]):.5f} | "
          f"u_IS_hot={np.mean(uis_init[:n_half]):.5f}, u_IS_cold={np.mean(uis_init[n_half:]):.5f}", flush=True)

    # Stage A: Equilibration run with 5 logged checkpoints to trace convergence from both sides
    n_seg = 5
    seg_sw = n_eq // n_seg
    eq_times = [0]
    eq_u_hot = [float(np.mean(u_init[:n_half]))]
    eq_u_cold = [float(np.mean(u_init[n_half:]))]
    for s in range(n_seg):
        Es, _, _, seeds = lmc.run_batch_equil(pos_b, unw_b, sig_b, L, T, seg_sw, delta, p_eq, SMAX, r_skin, seeds)
        eq_times.append((s + 1) * seg_sw)
        eq_u_hot.append(float(np.mean(Es[:n_half])))
        eq_u_cold.append(float(np.mean(Es[n_half:])))
    print(f"  Post-eq ({n_eq} sw): u_hot={eq_u_hot[-1]:.5f} +/- {np.std(Es[:n_half])/math.sqrt(n_half):.5f}, "
          f"u_cold={eq_u_cold[-1]:.5f} +/- {np.std(Es[n_half:])/math.sqrt(n_half):.5f}", flush=True)

    # Stage B: Production Window 1 (TTI waiting time t_w1 = t_eq)
    ts_tti = np.unique(np.concatenate(([0], np.round(np.logspace(0, math.log10(n_tti_win), 42)).astype(np.int64))))
    F1, E1, ad1, as1, seeds = lmc.run_batch_traj(pos_b, unw_b, sig_b, L, T, ts_tti, delta, p_eq, SMAX, r_skin, seeds, a_arr, RHO)

    # Stage C: Production Window 2 (TTI waiting time t_w2 = t_eq + n_tti_win)
    F2, E2, ad2, as2, seeds = lmc.run_batch_traj(pos_b, unw_b, sig_b, L, T, ts_tti, delta, p_eq, SMAX, r_skin, seeds, a_arr, RHO)

    # Compute equilibration metrics
    F1_m = np.mean(F1[:, :, 3], axis=0)
    F2_m = np.mean(F2[:, :, 3], axis=0)
    F_all_m = 0.5 * (F1_m + F2_m)
    tau_w1 = interp_tau(ts_tti, F1_m)
    tau_w2 = interp_tau(ts_tti, F2_m)
    tau_avg = interp_tau(ts_tti, F_all_m)

    # Bootstrap SE of tau_w1 and tau_w2
    rng_bs = np.random.default_rng(12345 + int(round(T * 1000)))
    t1_bs, t2_bs = [], []
    for _ in range(300):
        idx = rng_bs.integers(0, n_cfg, size=n_cfg)
        t1_bs.append(interp_tau(ts_tti, np.mean(F1[idx, :, 3], axis=0)))
        t2_bs.append(interp_tau(ts_tti, np.mean(F2[idx, :, 3], axis=0)))
    tau_w1_se = float(np.nanstd(t1_bs))
    tau_w2_se = float(np.nanstd(t2_bs))

    # Production energy & swap acceptance per replica (hot vs cold and half1 vs half2)
    u_prod_1 = np.mean(E1[:, 1:], axis=1)
    u_prod_2 = np.mean(E2[:, 1:], axis=1)
    u_prod = 0.5 * (u_prod_1 + u_prod_2)

    u_hot_m = float(np.mean(u_prod[:n_half])); u_hot_se = float(np.std(u_prod[:n_half], ddof=1) / math.sqrt(n_half))
    u_cold_m = float(np.mean(u_prod[n_half:])); u_cold_se = float(np.std(u_prod[n_half:], ddof=1) / math.sqrt(n_half))
    z_u_hc = abs(u_hot_m - u_cold_m) / max(1e-12, math.hypot(u_hot_se, u_cold_se))

    du_12 = u_prod_2 - u_prod_1
    du_12_m = float(np.mean(du_12)); du_12_se = float(np.std(du_12, ddof=1) / math.sqrt(n_cfg))
    z_u_stat = abs(du_12_m) / max(1e-12, du_12_se)

    acc_sw_all = 0.5 * (as1 + as2)
    p_acc_m = float(np.mean(acc_sw_all))
    p_acc_se = float(np.std(acc_sw_all, ddof=1) / math.sqrt(n_cfg))
    p_acc_h1 = float(np.mean(as1)); p_acc_h2 = float(np.mean(as2))
    p_acc_hot = float(np.mean(acc_sw_all[:n_half])); p_acc_cold = float(np.mean(acc_sw_all[n_half:]))

    # Stage D: Exact IS minimization & Extended-Hessian / Woodbury analysis on all 24 final equilibrated configs!
    with ProcessPoolExecutor(max_workers=n_hess_workers) as ex:
        hess_list = list(ex.map(analyze_hessian_one, [(pos_b[c], sig_b[c], L, T) for c in range(n_cfg)]))

    ok_list = [h for h in hess_list if h["ok"]]
    uis_all = np.array([h["u_is"] for h in hess_list])
    uis_hot_m = float(np.mean(uis_all[:n_half])); uis_hot_se = float(np.std(uis_all[:n_half], ddof=1) / math.sqrt(n_half))
    uis_cold_m = float(np.mean(uis_all[n_half:])); uis_cold_se = float(np.std(uis_all[n_half:], ddof=1) / math.sqrt(n_half))
    z_uis_hc = abs(uis_hot_m - uis_cold_m) / max(1e-12, math.hypot(uis_hot_se, uis_cold_se))

    def mean_se(key):
        arr = np.array([h[key] for h in ok_list])
        return float(np.mean(arr)), float(np.std(arr, ddof=1) / math.sqrt(len(arr)))

    d_ref_m, d_ref_se = mean_se("d_ref")
    d_sw_m, d_sw_se = mean_se("d_sw")
    d_is_m, d_is_se = mean_se("d_is_sw")
    rat_m, rat_se = mean_se("ratio")
    fneg_m, fneg_se = mean_se("frac_neg")
    wb_max = float(max(h["wb_err"] for h in ok_list))
    gmax_all = float(max(h["gmax"] for h in ok_list))

    # Compute harmonic plateau contrasts from mean cage variances (and per-config means!)
    a15, a30 = 0.15 * L0, 0.30 * L0
    dq_th30_from_mean = harmonic_plateau_overlap(a30, d_ref_m) - harmonic_plateau_overlap(a30, d_sw_m)
    dq_th15_from_mean = harmonic_plateau_overlap(a15, d_ref_m) - harmonic_plateau_overlap(a15, d_sw_m)
    dq_is15_from_mean = 1.0 - harmonic_plateau_overlap(a15, d_is_m)
    dq_th30_cfg, dq_th30_se = mean_se("dq_th30")
    dq_th15_cfg, dq_th15_se = mean_se("dq_th15")
    dq_is15_cfg, dq_is15_se = mean_se("dq_is15")

    ratio_eq = n_eq / tau_avg if not math.isnan(tau_avg) else 0.0
    max_tti_diff = float(np.max(np.abs(F1_m - F2_m)))
    z_tti_tau = abs(tau_w1 - tau_w2) / max(1e-12, math.hypot(tau_w1_se, tau_w2_se))

    summary = {
        "T": T, "N": N, "L": L, "rho": RHO, "smax": SMAX, "delta": delta, "p_eq": p_eq,
        "n_cfg": n_cfg, "n_half": n_half, "n_ok_hess": len(ok_list),
        "t_eq": n_eq, "t_tti_win": n_tti_win,
        "tau_alpha_sw": tau_avg, "tau_w1": tau_w1, "tau_w1_se": tau_w1_se,
        "tau_w2": tau_w2, "tau_w2_se": tau_w2_se, "z_tti_tau": z_tti_tau,
        "t_eq_over_tau": ratio_eq, "max_tti_F_diff": max_tti_diff,
        "u_init_hot": float(np.mean(u_init[:n_half])), "u_init_cold": float(np.mean(u_init[n_half:])),
        "uis_init_hot": float(np.mean(uis_init[:n_half])), "uis_init_cold": float(np.mean(uis_init[n_half:])),
        "u_eq": float(np.mean(u_prod)), "u_eq_se": float(np.std(u_prod, ddof=1) / math.sqrt(n_cfg)),
        "u_hot": u_hot_m, "u_hot_se": u_hot_se, "u_cold": u_cold_m, "u_cold_se": u_cold_se, "z_u_hc": z_u_hc,
        "du_half2_minus_half1": du_12_m, "du_half_se": du_12_se, "z_u_stat": z_u_stat,
        "uis_eq": float(np.mean(uis_all)), "uis_eq_se": float(np.std(uis_all, ddof=1) / math.sqrt(n_cfg)),
        "uis_hot": uis_hot_m, "uis_hot_se": uis_hot_se, "uis_cold": uis_cold_m, "uis_cold_se": uis_cold_se, "z_uis_hc": z_uis_hc,
        "p_acc": p_acc_m, "p_acc_se": p_acc_se, "p_acc_h1": p_acc_h1, "p_acc_h2": p_acc_h2,
        "p_acc_hot": p_acc_hot, "p_acc_cold": p_acc_cold,
        "acc_disp": float(np.mean(0.5 * (ad1 + ad2))),
        "d_ref": d_ref_m, "d_ref_se": d_ref_se,
        "d_sw": d_sw_m, "d_sw_se": d_sw_se,
        "d_is_sw": d_is_m, "d_is_sw_se": d_is_se,
        "d_sw_over_d_ref": d_sw_m / d_ref_m, "ratio_cfg_mean": rat_m, "ratio_cfg_se": rat_se,
        "frac_neg": fneg_m, "frac_neg_se": fneg_se,
        "wb_err_max": wb_max, "is_gmax_max": gmax_all,
        "dq_th30_from_mean": dq_th30_from_mean, "dq_th15_from_mean": dq_th15_from_mean, "dq_is15_from_mean": dq_is15_from_mean,
        "dq_th30_cfg": dq_th30_cfg, "dq_th30_se": dq_th30_se,
        "dq_th15_cfg": dq_th15_cfg, "dq_th15_se": dq_th15_se,
        "dq_is15_cfg": dq_is15_cfg, "dq_is15_se": dq_is15_se,
        "eq_trace_t": eq_times, "eq_trace_u_hot": eq_u_hot, "eq_trace_u_cold": eq_u_cold,
        "tti_times": ts_tti.tolist(), "tti_F1_030": F1_m.tolist(), "tti_F2_030": F2_m.tolist(),
        "wall_s": time.time() - t0,
    }

    tag = f"T{int(round(T * 100)):03d}"
    np.savez_compressed(
        os.path.join(out_dir, f"equil_{tag}.npz"),
        pos=pos_b, sig=sig_b, L=np.array([L]), T=np.array([T]),
        u_prod=u_prod, uis_final=uis_all, acc_sw=acc_sw_all,
        tti_times=ts_tti, F1=F1, F2=F2,
    )
    with open(os.path.join(out_dir, f"summary_{tag}.json"), "w") as f:
        json.dump(summary, f, indent=2)

    print(f"  DONE T={T:.2f} in {summary['wall_s']:.1f}s | tau_sw={tau_avg:.1f} (w1={tau_w1:.1f}+/-{tau_w1_se:.1f}, w2={tau_w2:.1f}+/-{tau_w2_se:.1f}, z={z_tti_tau:.2f}) | t_eq/tau={ratio_eq:.1f}x", flush=True)
    print(f"    u_eq={summary['u_eq']:.5f} (hot={u_hot_m:.5f}, cold={u_cold_m:.5f}, z_hc={z_u_hc:.2f}, z_stat={z_u_stat:.2f})", flush=True)
    print(f"    u_IS={summary['uis_eq']:.5f} (hot={uis_hot_m:.5f}, cold={uis_cold_m:.5f}, z_hc={z_uis_hc:.2f}) | p_acc={p_acc_m:.4f}+/-{p_acc_se:.4f}", flush=True)
    print(f"    Hessian ({len(ok_list)}/{n_cfg}): d_ref={d_ref_m:.5f}, d_sw={d_sw_m:.5f} (rat={d_sw_m/d_ref_m:.3f}), fneg={fneg_m:.4f}, wb_max={wb_max:.2e}", flush=True)
    print(f"    Plateaus: dq_th(.30)={dq_th30_from_mean:+.5f}, dq_th(.15)={dq_th15_from_mean:+.5f}, dq_IS(.15)={dq_is15_from_mean:+.5f}", flush=True)
    return summary


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=["cold40", "highT", "benchmark"], required=True)
    ap.add_argument("--out", default="/workspace/work/PC-007116/equil_out")
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)

    N = 200
    L = (N / RHO) ** (1.0 / 3.0)
    n_half = 12  # 12 hot + 12 cold = 24 independent replicas per T

    if args.mode == "cold40":
        # Prepare 12 hot-start (T=1.50) and 12 cold-start (stepped anneal down to T=0.31)
        print("Preparing hot (T=1.50) and deep cold-annealed (T=0.31) initial states for T=0.40...", flush=True)
        pos_hot = np.stack([lmc.init_lattice(N, L, 1000 + c) for c in range(n_half)])
        unw_hot = pos_hot.copy()
        sig_hot = np.stack([lmc.make_diameters(N, 1.0, SMAX, 1000 + c) for c in range(n_half)])
        s_hot = np.array([1100001 + 997 * c for c in range(n_half)], dtype=np.uint64)
        lmc.run_batch_equil(pos_hot, unw_hot, sig_hot, L, 1.50, 5000, 0.25, 0.20, SMAX, 0.60, s_hot)

        pos_cold = np.stack([lmc.init_lattice(N, L, 2000 + c) for c in range(n_half)])
        unw_cold = pos_cold.copy()
        sig_cold = np.stack([lmc.make_diameters(N, 1.0, SMAX, 2000 + c) for c in range(n_half)])
        s_cold = np.array([2200001 + 997 * c for c in range(n_half)], dtype=np.uint64)
        for T_st, sw_st, d_st in [(1.50, 3000, 0.25), (0.60, 15000, 0.20), (0.45, 40000, 0.18), (0.36, 100000, 0.16), (0.31, 180000, 0.14)]:
            Ec, _, _, s_cold = lmc.run_batch_equil(pos_cold, unw_cold, sig_cold, L, T_st, sw_st, d_st, 0.20, SMAX, 0.60, s_cold)
            print(f"  Cold anneal step T={T_st:.2f} ({sw_st} sw): U/N={np.mean(Ec):.5f}", flush=True)

        run_one_temperature(
            T=0.40, n_eq=1000000, n_tti_win=160000, delta=0.17,
            pos_hot_init=pos_hot, sig_hot_init=sig_hot,
            pos_cold_init=pos_cold, sig_cold_init=sig_cold,
            out_dir=args.out, seed_base=40000001, n_hess_workers=12
        )

    elif args.mode == "highT":
        # Prepare 12 hot-start (T=1.50) and 12 cold-start (stepped anneal down to T=0.34)
        print("Preparing hot (T=1.50) and cold-annealed (T=0.34) initial states for T=0.45..0.80...", flush=True)
        pos_hot = np.stack([lmc.init_lattice(N, L, 3000 + c) for c in range(n_half)])
        unw_hot = pos_hot.copy()
        sig_hot = np.stack([lmc.make_diameters(N, 1.0, SMAX, 3000 + c) for c in range(n_half)])
        s_hot = np.array([3300001 + 997 * c for c in range(n_half)], dtype=np.uint64)
        lmc.run_batch_equil(pos_hot, unw_hot, sig_hot, L, 1.50, 5000, 0.25, 0.20, SMAX, 0.60, s_hot)

        pos_cold = np.stack([lmc.init_lattice(N, L, 4000 + c) for c in range(n_half)])
        unw_cold = pos_cold.copy()
        sig_cold = np.stack([lmc.make_diameters(N, 1.0, SMAX, 4000 + c) for c in range(n_half)])
        s_cold = np.array([4400001 + 997 * c for c in range(n_half)], dtype=np.uint64)
        for T_st, sw_st, d_st in [(1.50, 3000, 0.25), (0.60, 15000, 0.20), (0.45, 40000, 0.18), (0.34, 150000, 0.15)]:
            Ec, _, _, s_cold = lmc.run_batch_equil(pos_cold, unw_cold, sig_cold, L, T_st, sw_st, d_st, 0.20, SMAX, 0.60, s_cold)
            print(f"  Cold anneal step T={T_st:.2f} ({sw_st} sw): U/N={np.mean(Ec):.5f}", flush=True)

        # Schedule: (T, n_eq, n_tti_win, delta, seed_base)
        schedule = [
            (0.45, 450000, 100000, 0.19, 45000001),
            (0.50, 250000,  60000, 0.20, 50000001),
            (0.55, 160000,  40000, 0.20, 55000001),
            (0.60, 120000,  30000, 0.20, 60000001),
            (0.70,  80000,  20000, 0.20, 70000001),
            (0.80,  60000,  15000, 0.20, 80000001),
        ]
        for T, n_eq, n_tti, delta, sb in schedule:
            run_one_temperature(
                T=T, n_eq=n_eq, n_tti_win=n_tti, delta=delta,
                pos_hot_init=pos_hot, sig_hot_init=sig_hot,
                pos_cold_init=pos_cold, sig_cold_init=sig_cold,
                out_dir=args.out, seed_base=sb, n_hess_workers=12
            )

    elif args.mode == "benchmark":
        # Independent finite-size (N=500) & Lerner (2019) Fig. 1 (smax=2.22, T=0.60 & 0.50) check!
        out_bench = {}
        for label, N_b, smax_b, T_b, n_eq_b in [
            ("Lerner2019_N200_T060_s222", 200, 2.22, 0.60, 100000),
            ("Lerner2019_N200_T050_s222", 200, 2.22, 0.50, 200000),
            ("FiniteSize_N500_T050_s220", 500, 2.20, 0.50, 150000),
            ("FiniteSize_N500_T060_s220", 500, 2.20, 0.60, 100000),
        ]:
            t0 = time.time()
            n_rep = 8
            Lb = (N_b / RHO) ** (1.0 / 3.0)
            pb = np.stack([lmc.init_lattice(N_b, Lb, 7000 + c) for c in range(n_rep)])
            ub = pb.copy()
            sb = np.stack([lmc.make_diameters(N_b, 1.0, smax_b, 7000 + c) for c in range(n_rep)])
            sds = np.array([7700001 + 997 * c for c in range(n_rep)], dtype=np.uint64)
            lmc.run_batch_equil(pb, ub, sb, Lb, 1.50, 3000, 0.25, 0.20, smax_b, 0.60, sds)
            Eb, _, _, sds = lmc.run_batch_equil(pb, ub, sb, Lb, T_b, n_eq_b, 0.20, 0.20, smax_b, 0.60, sds)
            Ep, adp, asp, sds = lmc.run_batch_equil(pb, ub, sb, Lb, T_b, 40000, 0.20, 0.20, smax_b, 0.60, sds)
            with ProcessPoolExecutor(max_workers=8) as ex:
                qs = list(ex.map(quench_one_is, [(pb[c], sb[c], Lb) for c in range(n_rep)]))
            uis = np.array([q[1] for q in qs])
            res = {
                "N": N_b, "smax": smax_b, "T": T_b, "n_rep": n_rep,
                "u_eq": float(np.mean(Ep)), "u_eq_se": float(np.std(Ep, ddof=1) / math.sqrt(n_rep)),
                "uis_eq": float(np.mean(uis)), "uis_eq_se": float(np.std(uis, ddof=1) / math.sqrt(n_rep)),
                "p_acc": float(np.mean(asp)), "p_acc_se": float(np.std(asp, ddof=1) / math.sqrt(n_rep)),
                "wall_s": time.time() - t0,
            }
            out_bench[label] = res
            print(f"{label}: u={res['u_eq']:.4f}+/-{res['u_eq_se']:.4f}, u_IS={res['uis_eq']:.4f}+/-{res['uis_eq_se']:.4f}, p_acc={res['p_acc']:.4f} ({res['wall_s']:.1f}s)", flush=True)
        with open(os.path.join(args.out, "benchmarks.json"), "w") as f:
            json.dump(out_bench, f, indent=2)


if __name__ == "__main__":
    main()
