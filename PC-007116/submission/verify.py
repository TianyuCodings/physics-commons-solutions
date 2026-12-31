#!/usr/bin/env python3
"""
Verification script for PC-007116 (PC-7116, revision of issue #15094):
Probe independence of the collective swap Monte Carlo clock at large
relaxation-time separation.

Dependencies: Python 3 stdlib + numpy + scipy ONLY (no network, no numba).
Reproduces every analytical identity, documented equilibration audit, live
extended-Hessian / Woodbury / swap-acceptance audit on the 168 saved certified
equilibrated 3D Lerner configurations, direct 3D Swap MC clock-mismatch audit,
Szamel (2018) Swap-MCT Sweeps A & B, and 1D soft-FA KCM exact diagonalization
with explicit speedup ratios claimed in SOLUTION.md and CHANGES.md.
"""
import os

# Prevent BLAS thread oversubscription on high-core hosts
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
os.environ.setdefault("NUMEXPR_NUM_THREADS", "1")

import json
import math
import time
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from scipy.interpolate import CubicSpline
from scipy.linalg import eigh
from scipy.optimize import brentq, minimize
from scipy.special import erf

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.path.join(SCRIPT_DIR, "outputs")


# =============================================================================
# SECTION 1: Exact Analytical Identities (Theorems 1 & 2)
# =============================================================================

def verify_section_1():
    print("=" * 78)
    print("[1] Exact General Theorems (Theorems 1 & 2): Two-step KWW Decomposition,")
    print("    Mori-Zwanzig Schur-Complement Resolvent, Variational & Langer Identities")
    print("=" * 78)
    t0 = time.time()

    # 1.1 Verify Theorem 1: Exact KWW two-step clock mismatch & slope cancellation in delta F_equiv
    q1_r, t1_r, b1_r = 0.65, 1.5e6, 0.52
    q2_r, t2_r, b2_r = 0.90, 2.5e6, 0.58
    eps_pert = 1e-4
    dq1 = -0.25 * eps_pert * q1_r
    dq2 = -0.08 * eps_pert * q2_r
    db1 = +0.15 * eps_pert * b1_r
    db2 = +0.05 * eps_pert * b2_r
    dc_ratio = math.exp(-0.20 * eps_pert)

    q1_s, t1_s, b1_s = q1_r + dq1, 1.5e4 * dc_ratio, b1_r + db1
    q2_s, t2_s, b2_s = q2_r + dq2, 2.5e4, b2_r + db2

    max_lin_err = 0.0
    max_df_cancel_err = 0.0
    for f2 in [0.75, 0.65, 0.50, 0.35, 0.20]:
        ts = t2_s * (math.log(q2_s / f2)) ** (1.0 / b2_s)
        f1 = q1_s * math.exp(-((ts / t1_s) ** b1_s))
        h1 = t1_r * (math.log(q1_r / f1)) ** (1.0 / b1_r)
        h2 = t2_r * (math.log(q2_r / f2)) ** (1.0 / b2_r)
        dlogh_exact = math.log10(h1 / h2)

        L1 = math.log(q1_r / f1)
        L2 = math.log(q2_r / f2)
        term_len = -math.log10(dc_ratio)
        term_pl = (1.0 / math.log(10.0)) * (-(dq1 / q1_r) / (b1_r * L1) + (dq2 / q2_r) / (b2_r * L2))
        term_str = (1.0 / math.log(10.0)) * ((db1 / b1_r**2) * math.log(L1) - (db2 / b2_r**2) * math.log(L2))
        dlogh_lin = term_len + term_pl + term_str
        max_lin_err = max(max_lin_err, abs(dlogh_exact - dlogh_lin) / max(abs(dlogh_exact), 1e-15))

        f1_pl = q1_s * math.exp(-((t2_s * (math.log(q2_s / f2)) ** (1.0 / b2_r) / (1.5e4)) ** b1_r))
        h1_pl = t1_r * (math.log(q1_r / f1_pl)) ** (1.0 / b1_r)
        h2_pl = t2_r * (math.log(q2_r / f2)) ** (1.0 / b2_r)
        df_exact = abs(q1_r * math.exp(-((h1_pl / t1_r) ** b1_r)) - q1_r * math.exp(-((h2_pl / t1_r) ** b1_r)))
        L1_pl = math.log(q1_r / f1_pl)
        df_pred = f1_pl * abs((dq1 / q1_r) - (b1_r * L1_pl / (b2_r * L2)) * (dq2 / q2_r))
        max_df_cancel_err = max(max_df_cancel_err, abs(df_exact - df_pred) / max(df_exact, 1e-15))

    print(f"  [1.1] Theorem 1 KWW linearization rel error (eps={eps_pert:.0e}): {max_lin_err:.2e}")
    print(f"  [1.1] Theorem 1 delta F_equiv slope-cancellation rel error: {max_df_cancel_err:.2e}")
    assert max_lin_err < 1e-3
    assert max_df_cancel_err < 1e-3

    # 1.2 Verify Theorem 2: Exact Mori-Zwanzig Schur-complement resolvent, operator
    # monotonicity in p_s, and Dirichlet variational identity
    rng = np.random.default_rng(2026)
    nR, nS = 4, 3
    dim = nR * nS
    E = rng.uniform(0.0, 2.5, size=(nR, nS))
    T_test = 0.6
    pi = np.exp(-E / T_test).ravel()
    pi /= np.sum(pi)
    sqrt_pi = np.sqrt(pi)

    def make_sym_gen(adj_pairs):
        L_raw = np.zeros((dim, dim))
        for i, j, rate in adj_pairs:
            wij = rate * min(1.0, pi[j] / pi[i])
            wji = rate * min(1.0, pi[i] / pi[j])
            L_raw[i, j] += wij
            L_raw[j, i] += wji
        for i in range(dim):
            L_raw[i, i] = -np.sum(L_raw[i, :])
        return (sqrt_pi[:, None] * L_raw) / sqrt_pi[None, :]

    disp_pairs = [(r * nS + s, (r + 1) * nS + s, 1.0) for r in range(nR - 1) for s in range(nS)]
    swap_pairs = [(r * nS + s1, r * nS + s2, 1.0) for r in range(nR) for s1 in range(nS) for s2 in range(s1 + 1, nS)]
    Ld = make_sym_gen(disp_pairs)
    Ls = make_sym_gen(swap_pairs)
    assert np.max(np.abs(Ld - Ld.T)) < 1e-14 and np.max(np.abs(Ls - Ls.T)) < 1e-14

    U_P = np.zeros((dim, nR))
    for r in range(nR):
        idx = slice(r * nS, (r + 1) * nS)
        v = sqrt_pi[idx]
        U_P[idx, r] = v / np.linalg.norm(v)
    P = U_P @ U_P.T
    Q = np.eye(dim) - P
    assert np.max(np.abs(P @ Ls)) < 1e-14 and np.max(np.abs(Ls @ P)) < 1e-14

    z_val = 0.15
    L_inf_red = U_P.T @ Ld @ U_P
    U_Q = eigh(Q)[1][:, nR:]
    P_Ld_Q = U_P.T @ Ld @ U_Q
    Q_Ld_Q = U_Q.T @ Ld @ U_Q
    Q_Ls_Q = U_Q.T @ Ls @ U_Q

    M_prev = None
    max_schur_err = 0.0
    max_var_err = 0.0
    psi_r = rng.standard_normal(nR)
    psi_r -= np.dot(psi_r, U_P.T @ sqrt_pi) * (U_P.T @ sqrt_pi)
    psi_r /= np.linalg.norm(psi_r)

    for ps in [1e-4, 1e-2, 1e-1, 10.0]:
        L_ps = Ld + ps * Ls
        lhs = U_P.T @ np.linalg.inv(z_val * np.eye(dim) - L_ps) @ U_P
        M_z = P_Ld_Q @ np.linalg.inv(z_val * np.eye(dim - nR) - Q_Ld_Q - ps * Q_Ls_Q) @ P_Ld_Q.T
        rhs = np.linalg.inv(z_val * np.eye(nR) - L_inf_red - M_z)
        max_schur_err = max(max_schur_err, np.max(np.abs(lhs - rhs)))
        assert np.min(eigh(M_z)[0]) >= -1e-14
        if M_prev is not None:
            assert np.max(eigh(M_z - M_prev)[0]) <= 1e-14
        M_prev = M_z

        M_0 = P_Ld_Q @ np.linalg.inv(-Q_Ld_Q - ps * Q_Ls_Q) @ P_Ld_Q.T
        eff_dir = float(psi_r @ (-L_inf_red - M_0) @ psi_r)
        phi_opt = np.linalg.solve(-Q_Ld_Q - ps * Q_Ls_Q, P_Ld_Q.T @ psi_r)
        full_vec = U_P @ psi_r + U_Q @ phi_opt
        var_dir = float(full_vec @ (-Ld) @ full_vec + ps * (U_Q @ phi_opt) @ (-Ls) @ (U_Q @ phi_opt))
        max_var_err = max(max_var_err, abs(eff_dir - var_dir))

    # 1.3 Langer saddle unstable eigenvalue lambda_+(p_s) crossover
    H_xx, H_ss, H_xs = 2.0, 3.0, 4.0
    det_H = H_xx * H_ss - H_xs**2
    def lam_plus(ps):
        M_sad = -np.array([[1.0, 0.0], [0.0, ps]]) @ np.array([[H_xx, H_xs], [H_xs, H_ss]])
        return float(np.max(np.linalg.eigvals(M_sad).real))
    lp_small = lam_plus(1e-5)
    lp_small_asym = (abs(det_H) / H_xx) * 1e-5
    lp_large = lam_plus(1e5)
    lp_large_asym = abs(det_H) / H_ss
    err_l_small = abs(lp_small - lp_small_asym) / lp_small_asym
    err_l_large = abs(lp_large - lp_large_asym) / lp_large_asym

    # 1.4 Exact 3D Parseval sphere-overlap identity
    a_p, s_p, A_p = 0.35, 0.22, 0.85
    x_p = a_p / (math.sqrt(2.0) * s_p)
    real_val = 1.0 + A_p * (erf(x_p) - (2.0 / math.sqrt(math.pi)) * x_p * math.exp(-x_p * x_p))
    q_p = (np.arange(1, 20001) - 0.5) * 0.01
    qa_p = q_p * a_p
    j1_qa = (np.sin(qa_p) - qa_p * np.cos(qa_p)) / (qa_p ** 3)
    k_val = 1.0 + (2.0 * a_p**3 / math.pi) * float(np.sum((q_p**2) * j1_qa * A_p * np.exp(-0.5 * (q_p * s_p)**2)) * 0.01)
    parseval_err = abs(real_val - k_val)

    print(f"  [1.2] Theorem 2 Schur-complement resolvent max err: {max_schur_err:.2e}")
    print(f"  [1.2] Theorem 2 Dirichlet variational identity max err: {max_var_err:.2e}")
    print(f"  [1.3] Langer saddle prefactor rel err (ps=1e-5 / ps=1e5): {err_l_small:.2e} / {err_l_large:.2e}")
    print(f"  [1.4] Theorem 2 3D Parseval sphere-overlap identity err: {parseval_err:.2e}")
    assert max_schur_err < 1e-13 and max_var_err < 1e-13
    assert err_l_small < 1e-4 and err_l_large < 1e-4
    assert parseval_err < 1e-12
    print(f"  Section [1] PASSED in {time.time() - t0:.2f}s.\n")


# =============================================================================
# SECTION 2: Certified Equilibrated 3D Lerner (2019) / Pica Ciamarra (2026)
# Liquid — Equilibration Audits, Live Extended-Hessian / Woodbury / Swap-Acc
# Recomputation, Literature Benchmarks & Direct Swap MC Clock-Mismatch Audit
# =============================================================================

def dfact(n):
    res = 1
    while n > 0:
        res *= n
        n -= 2
    return res

BETA_POT = 10
Q_SMOOTH = 3
XC = 1.4
XC2 = XC * XC
NA_PARAM = 0.1
RHO = 0.58
L0 = RHO ** (-1.0 / 3.0)
C_SMOOTH = [
    ((-1) ** (ell + 1)) / (dfact(2 * Q_SMOOTH - 2 * ell) * dfact(2 * ell))
    * (dfact(BETA_POT + 2 * Q_SMOOTH) / (dfact(BETA_POT - 2) * (BETA_POT + 2 * ell)))
    * (XC ** (-(BETA_POT + 2 * ell)))
    for ell in range(Q_SMOOTH + 1)
]
C0, C2, C4, C6 = C_SMOOTH


def lerner_energy_and_grad(pos_flat, sig, L, iu=None, ju=None):
    N = len(sig)
    pos = pos_flat.reshape(N, 3)
    if iu is None:
        iu, ju = np.triu_indices(N, k=1)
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


def live_swap_acceptance_audit(pos_arr, sig_arr, L, T, n_trials_per_cfg=2000, seed=2026):
    """Independent pure-NumPy static Metropolis swap-acceptance audit on saved
    equilibrated thermal configurations (samples random pairs (i, j) and evaluates
    exact min(1, exp(-dE/T)) without modifying configurations)."""
    rng = np.random.default_rng(seed)
    n_cfg, N, _ = pos_arr.shape
    invT = 1.0 / T
    acc_probs = []
    for c in range(n_cfg):
        pos = pos_arr[c]
        sig = sig_arr[c]
        dx = pos[:, None, :] - pos[None, :, :]
        dx -= L * np.round(dx / L)
        r2_mat = np.sum(dx * dx, axis=-1)
        np.fill_diagonal(r2_mat, 1e9)
        ia = rng.integers(0, N, size=n_trials_per_cfg)
        ib = rng.integers(0, N - 1, size=n_trials_per_cfg)
        ib = np.where(ib >= ia, ib + 1, ib)
        # Vectorized energy change for all trials on config c
        sa = sig[ia]; sb = sig[ib]
        def batch_pe(r2_rows, s_new, skip_idx):
            # r2_rows: (nt, N), s_new: (nt,), sig: (N,)
            sij = 0.5 * (s_new[:, None] + sig[None, :]) * (1.0 - NA_PARAM * np.abs(s_new[:, None] - sig[None, :]))
            u = r2_rows / (sij * sij)
            u[np.arange(n_trials_per_cfg), skip_idx] = 1e9
            hit = u < XC2
            out = np.zeros_like(u)
            uh = u[hit]
            inv_u = 1.0 / uh
            out[hit] = inv_u**5 + C0 + uh * (C2 + uh * (C4 + uh * C6))
            return np.sum(out, axis=1)
        r2a = r2_mat[ia]
        r2b = r2_mat[ib]
        dE = (batch_pe(r2a, sb, ib) + batch_pe(r2b, sa, ia)) - (batch_pe(r2a, sa, ib) + batch_pe(r2b, sb, ia))
        p_met = np.where(dE <= 0.0, 1.0, np.exp(-np.clip(dE * invT, 0.0, 700.0)))
        acc_probs.append(float(np.mean(p_met)))
    return float(np.mean(acc_probs)), float(np.std(acc_probs, ddof=1) / math.sqrt(n_cfg))


def _live_hess_temp_worker(T):
    """Live recomputation of IS quenches, analytical extended Hessian, Woodbury identity,
    and static Metropolis swap acceptance directly from saved equilibrated configs."""
    tag = f"T{int(round(T * 100)):03d}"
    d = np.load(os.path.join(OUT_DIR, f"equil_{tag}.npz"))
    with open(os.path.join(OUT_DIR, f"summary_{tag}.json")) as f:
        summ = json.load(f)
    pos_arr = d["pos"]
    sig_arr = d["sig"]
    L = float(d["L"][0])
    n_cfg, N, _ = pos_arr.shape
    iu, ju = np.triu_indices(N, k=1)
    e1 = np.ones((N, 1)) / math.sqrt(N)
    Pi_s = np.eye(N) - e1 @ e1.T

    dr_l, dsw_l, fn_l, wb_l, uis_l, gmax_l = [], [], [], [], [], []
    for c in range(n_cfg):
        res = minimize(lerner_energy_and_grad, pos_arr[c].ravel(), args=(sig_arr[c], L, iu, ju), jac=True,
                       method="L-BFGS-B", options={"gtol": 1e-10, "ftol": 1e-15, "maxiter": 4000})
        pos_is = res.x.reshape(N, 3) % L
        E_is, g_is = lerner_energy_and_grad(pos_is.ravel(), sig_arr[c], L, iu, ju)
        uis_l.append(E_is / N)
        gmax_l.append(float(np.max(np.abs(g_is))))
        H_rr, H_rs, H_ss, _ = lerner_extended_hessian(pos_is, sig_arr[c], L)
        ev_r, ec_r = eigh(H_rr)
        pm_r = ev_r > 1e-6
        assert int(np.sum(pm_r)) == 3 * N - 3
        H_rr_p = (ec_r[:, pm_r] / ev_r[pm_r]) @ ec_r[:, pm_r].T
        d_ref = float((T / N) * np.sum(1.0 / ev_r[pm_r]))
        H_se = Pi_s @ (H_ss - H_rs.T @ H_rr_p @ H_rs) @ Pi_s
        ev_se, ec_se = eigh(H_se)
        iz = int(np.argmax(np.abs(ec_se.T @ e1.ravel())))
        keep = np.arange(N) != iz
        fn_l.append(int(np.sum(ev_se[keep] < -1e-6)) / float(N - 1))
        st = keep & (ev_se > 0.25)
        U_st = ec_se[:, st]
        H_se_p = (U_st / ev_se[st]) @ U_st.T
        A = H_rr_p @ H_rs
        d_is_sw = float((T / N) * np.trace(A @ H_se_p @ A.T))
        H_rs_u = H_rs @ U_st
        H_ss_u = U_st.T @ H_ss @ U_st
        H_eff_u = H_rr - H_rs_u @ np.linalg.solve(H_ss_u, H_rs_u.T)
        ev_eu = eigh(H_eff_u, eigvals_only=True)
        d_sw_direct = float((T / N) * np.sum(1.0 / ev_eu[ev_eu > 1e-6]))
        wb_err = abs((d_sw_direct - d_ref) - d_is_sw) / d_ref
        dr_l.append(d_ref); dsw_l.append(d_ref + d_is_sw); wb_l.append(wb_err)

    p_live, p_live_se = live_swap_acceptance_audit(pos_arr, sig_arr, L, T, n_trials_per_cfg=2000, seed=7116 + int(round(T * 100)))

    # Recompute TTI tau_w1, tau_w2 directly from saved F1, F2 arrays
    ts_tti = d["tti_times"]
    F1_m = np.mean(d["F1"][:, :, 3], axis=0)
    F2_m = np.mean(d["F2"][:, :, 3], axis=0)
    def tau_1e(ts, Fc):
        tgt = math.exp(-1.0)
        idx = np.where(Fc <= tgt)[0]
        i1 = int(idx[0]); i0 = i1 - 1
        return math.exp(math.log(ts[i0]) + (tgt - Fc[i0]) / (Fc[i1] - Fc[i0]) * (math.log(ts[i1]) - math.log(ts[i0])))
    tau_w1 = tau_1e(ts_tti, F1_m)
    tau_w2 = tau_1e(ts_tti, F2_m)
    tau_avg = tau_1e(ts_tti, 0.5 * (F1_m + F2_m))

    # Recompute hot vs cold z-scores directly from u_prod and live uis_l
    n_half = n_cfg // 2
    u_prod = d["u_prod"]
    u_hot_m, u_hot_se = float(np.mean(u_prod[:n_half])), float(np.std(u_prod[:n_half], ddof=1) / math.sqrt(n_half))
    u_cold_m, u_cold_se = float(np.mean(u_prod[n_half:])), float(np.std(u_prod[n_half:], ddof=1) / math.sqrt(n_half))
    z_u_hc = abs(u_hot_m - u_cold_m) / math.hypot(u_hot_se, u_cold_se)

    uis_arr = np.array(uis_l)
    uis_h_m, uis_h_se = float(np.mean(uis_arr[:n_half])), float(np.std(uis_arr[:n_half], ddof=1) / math.sqrt(n_half))
    uis_c_m, uis_c_se = float(np.mean(uis_arr[n_half:])), float(np.std(uis_arr[n_half:], ddof=1) / math.sqrt(n_half))
    z_uis_hc = abs(uis_h_m - uis_c_m) / math.hypot(uis_h_se, uis_c_se)

    d_ref_m = float(np.mean(dr_l)); d_sw_m = float(np.mean(dsw_l))
    a15, a30 = 0.15 * L0, 0.30 * L0
    return {
        "T": T, "n_cfg": n_cfg, "t_eq": summ["t_eq"],
        "tau_sw": tau_avg, "tau_w1": tau_w1, "tau_w2": tau_w2, "t_eq_over_tau": summ["t_eq"] / tau_avg,
        "z_tti_tau": summ["z_tti_tau"], "z_u_stat": summ["z_u_stat"],
        "uis_init_hot": summ["uis_init_hot"], "uis_init_cold": summ["uis_init_cold"],
        "u_eq": float(np.mean(u_prod)), "z_u_hc": z_u_hc,
        "uis_eq": float(np.mean(uis_arr)), "z_uis_hc": z_uis_hc, "gmax_max": max(gmax_l),
        "p_acc_prod": summ["p_acc"], "p_acc_prod_se": summ["p_acc_se"],
        "p_acc_live": p_live, "p_acc_live_se": p_live_se,
        "d_ref": d_ref_m, "d_sw": d_sw_m, "ratio": d_sw_m / d_ref_m,
        "frac_neg": float(np.mean(fn_l)), "wb_err": max(wb_l),
        "dq_th30": harmonic_plateau_overlap(a30, d_ref_m) - harmonic_plateau_overlap(a30, d_sw_m),
        "dq_th15": harmonic_plateau_overlap(a15, d_ref_m) - harmonic_plateau_overlap(a15, d_sw_m),
        "dq_is15": 1.0 - harmonic_plateau_overlap(a15, d_sw_m - d_ref_m),
        "summ": summ,
    }


def _invert_logt_mono(ts, y_curve, target):
    m = ts > 0
    lt = np.log10(ts[m].astype(np.float64))
    yv = np.minimum.accumulate(y_curve[m])
    if target > yv[0] or target < yv[-1]:
        return float("nan")
    idx = int(np.searchsorted(-yv, -target))
    if idx <= 0: return 10.0 ** float(lt[0])
    if idx >= len(yv): return 10.0 ** float(lt[-1])
    y0, y1 = yv[idx - 1], yv[idx]
    if abs(y1 - y0) < 1e-15: return 10.0 ** float(lt[idx])
    return 10.0 ** float(lt[idx - 1] + ((target - y0) / (y1 - y0)) * (lt[idx] - lt[idx - 1]))


def _eval_logt_mono(ts, y_curve, t_val):
    m = ts > 0
    lt = np.log10(ts[m].astype(np.float64))
    yv = np.minimum.accumulate(y_curve[m])
    ltv = math.log10(t_val)
    if ltv < lt[0] or ltv > lt[-1]: return float("nan")
    return float(np.interp(ltv, lt, yv))


def verify_section_2(n_workers):
    print("=" * 78)
    print("[2] Certified Equilibrated 3D Lerner (2019) / Pica Ciamarra (2026) Liquid:")
    print("    C^3 Potential, Equilibration Audits, Live Hessian/Woodbury & Direct MC Clock")
    print("=" * 78)
    t0 = time.time()

    # 2.1 Verify C^3 smoothing at x_c = 1.4
    def V(x): return x**-10 + C0 + C2*x**2 + C4*x**4 + C6*x**6
    def dV(x): return -10*x**-11 + 2*C2*x + 4*C4*x**3 + 6*C6*x**5
    def d2V(x): return 110*x**-12 + 2*C2 + 12*C4*x**2 + 30*C6*x**4
    def d3V(x): return -1320*x**-13 + 24*C4*x + 120*C6*x**3
    c3_err = max(abs(V(XC)), abs(dV(XC)), abs(d2V(XC)), abs(d3V(XC)))
    print(f"  [2.1] Lerner C^3 cutoff residuals at x_c=1.4: max(|V..V'''|) = {c3_err:.2e}")
    assert c3_err < 1e-12

    # 2.2 Finite-difference validation of analytical extended Hessian blocks
    rng = np.random.default_rng(123)
    N_fd = 24
    L_fd = (N_fd / RHO) ** (1.0 / 3.0)
    pos_fd = rng.uniform(0, L_fd, size=(N_fd, 3))
    sig_fd = np.linspace(1.0, 2.2, N_fd)
    res_fd = minimize(lerner_energy_and_grad, pos_fd.ravel(), args=(sig_fd, L_fd), jac=True,
                      method="L-BFGS-B", options={"gtol": 1e-11, "ftol": 1e-15, "maxiter": 2000})
    pos_is_fd = res_fd.x.reshape(N_fd, 3) % L_fd
    H_rr, H_rs, H_ss, g_s = lerner_extended_hessian(pos_is_fd, sig_fd, L_fd)
    h = 1e-6
    pp = pos_is_fd.copy(); pp[0, 0] += h
    pm = pos_is_fd.copy(); pm[0, 0] -= h
    _, gp = lerner_energy_and_grad(pp.ravel(), sig_fd, L_fd)
    _, gm = lerner_energy_and_grad(pm.ravel(), sig_fd, L_fd)
    err_rr = np.max(np.abs((gp - gm) / (2 * h) - H_rr[:, 0]))
    sp = sig_fd.copy(); sp[0] += h
    sm = sig_fd.copy(); sm[0] -= h
    Ep, gp = lerner_energy_and_grad(pos_is_fd.ravel(), sp, L_fd)
    Em, gm = lerner_energy_and_grad(pos_is_fd.ravel(), sm, L_fd)
    err_gs = abs((Ep - Em) / (2 * h) - g_s[0])
    err_rs = np.max(np.abs((gp - gm) / (2 * h) - H_rs[:, 0]))
    _, _, _, gsp = lerner_extended_hessian(pos_is_fd, sp, L_fd)
    _, _, _, gsm = lerner_extended_hessian(pos_is_fd, sm, L_fd)
    err_ss = np.max(np.abs((gsp - gsm) / (2 * h) - H_ss[:, 0]))
    print(f"  [2.2] Analytical Hessian FD check: err_rr={err_rr:.2e}, err_rs={err_rs:.2e}, err_ss={err_ss:.2e}, err_gs={err_gs:.2e}")
    assert max(err_rr, err_rs, err_ss, err_gs) < 1e-6

    # 2.3 & 2.4 Certified equilibration audit + LIVE Hessian/Woodbury/swap-acceptance recomputation
    # across all 7 certified temperatures (168 configurations, N=200, 12 hot + 12 cold per T)
    T_list = [0.80, 0.70, 0.60, 0.55, 0.50, 0.45, 0.40]
    if n_workers > 1:
        with ProcessPoolExecutor(max_workers=min(n_workers, len(T_list))) as ex:
            results = list(ex.map(_live_hess_temp_worker, T_list))
    else:
        results = [_live_hess_temp_worker(T) for T in T_list]

    print("\n  [2.3] Documented Equilibration Certification Audit (N=200, 24 configs/T: 12 hot + 12 cold):")
    print("        T    |  t_eq   | tau_sw  | t_eq/tau | u_eq    | u_IS    | z_hc(u) | z_hc(IS) | z_stat | z_TTI")
    for r in results:
        print(f"        {r['T']:.2f} | {r['t_eq']:7d} | {r['tau_sw']:7.1f} |  {r['t_eq_over_tau']:5.1f}x  | "
              f"{r['u_eq']:.5f} | {r['uis_eq']:.5f} |  {r['z_u_hc']:5.2f}  |   {r['z_uis_hc']:5.2f}  |  {r['z_u_stat']:4.2f}  | {r['z_tti_tau']:4.2f}")
        # Strict equilibration assertions at every single temperature
        assert r["uis_init_hot"] > r["uis_eq"] > r["uis_init_cold"], f"Two-sided bracket failed at T={r['T']}"
        assert r["t_eq_over_tau"] >= 17.0, f"Insufficient equilibration ratio at T={r['T']}"
        assert r["z_u_hc"] < 2.0 and r["z_uis_hc"] < 2.0, f"Hot-cold convergence failed at T={r['T']}"
        assert r["z_u_stat"] < 2.0, f"Energy stationarity failed at T={r['T']}"
        assert r["z_tti_tau"] < 2.5, f"TTI zero-aging check failed at T={r['T']}"
        assert r["gmax_max"] < 1e-4, f"IS minimization residual too large at T={r['T']}: {r['gmax_max']}"

    print("\n  [2.4] LIVE Extended-Hessian, Woodbury IS Identity & Swap-Acceptance Audit (168 configs):")
    print("        T    | d_ref   | d_sw    | sw/ref | f_neg  | woodb_err | p_acc(MC/live)  | dq_th(.30) | dq_th(.15) | dq_IS(.15)")
    for r in results:
        print(f"        {r['T']:.2f} | {r['d_ref']:.5f} | {r['d_sw']:.5f} | {r['ratio']:6.3f} | "
              f"{r['frac_neg']:.4f} | {r['wb_err']:.2e}  | {r['p_acc_prod']:.4f}/{r['p_acc_live']:.4f}   | "
              f" {r['dq_th30']:+.5f}  |  {r['dq_th15']:+.5f}  |  {r['dq_is15']:+.5f}")
        assert abs(r["d_ref"] - r["summ"]["d_ref"]) < 1e-5
        assert abs(r["d_sw"] - r["summ"]["d_sw"]) < 1e-5
        assert r["wb_err"] < 1e-10
        assert 1.5 < r["ratio"] < 2.5
        assert abs(r["p_acc_prod"] - r["p_acc_live"]) < 0.005

    # Verify equilibrium temperature trends across T = 0.80 -> 0.40
    assert results[-1]["uis_eq"] < results[0]["uis_eq"] - 0.30
    assert results[-1]["d_ref"] < 0.40 * results[0]["d_ref"]
    assert results[-1]["frac_neg"] < 0.30 * results[0]["frac_neg"]
    # At T=0.50 (index 4), harmonic IS swap-shift plateau contrast exceeds thermal contrast
    assert results[4]["dq_is15"] > results[4]["dq_th15"]
    # Larger probe a=0.30 l_0 collapses 6x across T=0.80 -> 0.40 while a=0.15 l_0 remains O(0.28)
    assert results[-1]["dq_th30"] < 0.20 * results[0]["dq_th30"]
    assert results[-1]["dq_th15"] > 4.0 * results[-1]["dq_th30"]

    # Algebraic vs Arrhenius fit of equilibrium swap acceptance p_acc(T)
    Ts = np.array([r["T"] for r in results])
    paccs = np.array([r["p_acc_prod"] for r in results])
    sl_pl, ic_pl = np.polyfit(np.log(Ts), np.log(paccs), 1)
    rmse_pl = math.sqrt(float(np.mean((paccs - np.exp(ic_pl) * Ts**sl_pl) ** 2)))
    sl_ar, ic_ar = np.polyfit(1.0 / Ts, np.log(paccs), 1)
    rmse_ar = math.sqrt(float(np.mean((paccs - np.exp(ic_ar + sl_ar / Ts)) ** 2)))
    print(f"        Equilibrated p_acc(T) fit (T=0.40..0.80): power-law {math.exp(ic_pl):.4f}*T^{sl_pl:.4f} (RMSE={rmse_pl:.2e})")
    print(f"        vs Arrhenius {math.exp(ic_ar):.4f}*exp(-{-sl_ar:.4f}/T) (RMSE={rmse_ar:.2e}; {rmse_ar/rmse_pl:.1f}x worse)")
    assert rmse_ar > 5.0 * rmse_pl

    # 2.5 Literature/Finite-Size Benchmarks & Direct Equilibrated 3D Swap MC Clock-Mismatch Audit
    bench_path = os.path.join(OUT_DIR, "benchmarks.json")
    if os.path.exists(bench_path):
        with open(bench_path) as f:
            bdata = json.load(f)
        print("\n  [2.5a] Independent Lerner (2019) & Finite-Size (N=500) Equilibrium Benchmarks:")
        for k, v in bdata.items():
            print(f"        {k}: u={v['u_eq']:.4f}+/-{v['u_eq_se']:.4f}, u_IS={v['uis_eq']:.4f}+/-{v['uis_eq_se']:.4f}, p_acc={v['p_acc']:.4f}")
        if "Lerner2019_N200_T060_s222" in bdata:
            assert abs(bdata["Lerner2019_N200_T060_s222"]["u_eq"] - 6.114) < 0.08
        if "FiniteSize_N500_T050_s220" in bdata:
            assert abs(bdata["FiniteSize_N500_T050_s220"]["p_acc"] - results[4]["p_acc_prod"]) < 0.005

    print("\n  [2.5b] Direct Equilibrated 3D Lerner Swap MC Clock-Mismatch Audit (recomputed from raw F_Theta trajectories):")
    for tag, T_c in [("T070", 0.70), ("T060", 0.60), ("T055", 0.55), ("T050", 0.50)]:
        tp = os.path.join(OUT_DIR, f"traj_{tag}.npz")
        cp = os.path.join(OUT_DIR, f"clock_{tag}.json")
        if not (os.path.exists(tp) and os.path.exists(cp)):
            continue
        td = np.load(tp)
        with open(cp) as f:
            cd = json.load(f)
        ts_r = td["ts_1e-4"]; Fr_m = np.mean(td["F_1e-4"].astype(np.float64), axis=0)
        ts_s = td["ts_1e-1"]; Fs_m = np.mean(td["F_1e-1"].astype(np.float64), axis=0)
        # Recompute Delta log10 h(0.15/0.30) live at F=0.75, 0.65, 0.50
        vals = {}
        for f_st in [0.75, 0.65, 0.50]:
            t_sw = _invert_logt_mono(ts_s, Fs_m[:, 3], f_st)
            h_30 = _invert_logt_mono(ts_r, Fr_m[:, 3], f_st)
            f_15 = _eval_logt_mono(ts_s, Fs_m[:, 0], t_sw) if not math.isnan(t_sw) else float("nan")
            h_15 = _invert_logt_mono(ts_r, Fr_m[:, 0], f_15) if not math.isnan(f_15) else float("nan")
            if not (math.isnan(h_15) or math.isnan(h_30)):
                vals[f_st] = math.log10(h_15 / h_30)
        saved_cl = cd["clocks"]["1e-1_vs_1e-4"]
        parts = []
        for idx_s, f_st in [(0, 0.75), (2, 0.65), (4, 0.50)]:
            if f_st in vals and saved_cl["dlogh_mean"][idx_s][0] is not None:
                v_live = vals[f_st]
                v_saved = saved_cl["dlogh_mean"][idx_s][0]
                se_saved = saved_cl["dlogh_se"][idx_s][0]
                assert abs(v_live - v_saved) < 1e-10
                parts.append(f"F={f_st:.2f}: {v_live:+.4f}+/-{se_saved:.4f}")
        print(f"        T={T_c:.2f} (n_traj={cd['n_traj']}, 1e-1 vs 1e-4): " + " | ".join(parts))

    print(f"  Section [2] PASSED in {time.time() - t0:.2f}s.\n")
    return results


# =============================================================================
# SECTION 3: Time-Dependent Szamel (2018) Binary Hard-Sphere Swap-MCT
# (Theorem 4: Reference-Rule Dichotomy & O((tau_alpha/tau_beta)^{-1}) Scaling)
# =============================================================================

def baxter_py_binary(q_grid, phi, ratio, xA=0.5):
    xB = 1.0 - xA
    x = np.array([xA, xB])
    d = np.array([ratio, 1.0])
    n = 6.0 * phi / (np.pi * np.sum(x * d**3))
    rho = n * x
    xi2 = (np.pi / 6.0) * np.sum(rho * d**2)
    xi3 = phi
    denom = (1.0 - xi3) ** 2
    a = (1.0 - xi3 + 3.0 * d * xi2) / denom
    b = -1.5 * (d**2) * xi2 / denom

    nq = len(q_grid)
    ik = 1j * q_grid
    Q = np.zeros((nq, 2, 2), dtype=np.complex128)
    for al in range(2):
        for be in range(2):
            R = 0.5 * (d[al] + d[be])
            L_len = d[be]
            e_m = np.exp(-ik * L_len)
            I0 = (1.0 - e_m) / ik
            I1 = (L_len * e_m - I0) / ik
            I2 = (-(L_len**2) * e_m - 2.0 * I1) / ik
            alpha = a[al] * R + b[al]
            beta_c = 0.5 * a[al]
            integral = np.exp(ik * R) * (beta_c * I2 + alpha * I1)
            Q[:, al, be] = (1.0 if al == be else 0.0) - 2.0 * np.pi * np.sqrt(rho[al] * rho[be]) * integral

    ImC = np.einsum("qga,qgb->qab", Q.conj(), Q).real
    C_sym = np.eye(2)[None, :, :] - ImC
    sx = np.sqrt(x)
    nc = C_sym / (sx[None, :, None] * sx[None, None, :])
    S = np.linalg.inv(ImC) * (sx[None, :, None] * sx[None, None, :])
    return S, nc, n


class SzamelSwapMCT:
    """O(Nq^2) pure-NumPy Szamel (2018) Swap-MCT kernel."""

    def __init__(self, phi, ratio, Nq=64, qmax=40.0, coupled=True):
        self.phi = phi; self.ratio = ratio; self.Nq = Nq; self.qmax = qmax; self.coupled = coupled
        self.dq = qmax / Nq
        self.q = (np.arange(Nq) + 0.5) * self.dq
        self.S, self.nc, self.n = baxter_py_binary(self.q, phi, ratio, xA=0.5)
        self.Sinv = np.linalg.inv(self.S)
        self.V_mat = np.array([[1.0, 0.0], [0.0, 1.0], [1.0, -1.0]])
        self.O_tilde = np.zeros((Nq, 3, 3))
        self.O_tilde[:, 0, 0] = 0.5 * self.q**2
        self.O_tilde[:, 1, 1] = 0.5 * self.q**2
        self.O_tilde[:, 2, 2] = 1.0

        v_inv = np.einsum("qab,b->qa", self.Sinv, np.array([1.0, -1.0]))
        B = np.zeros((Nq, 6, 2))
        B[:, 0, :] = self.nc[:, :, 0]; B[:, 1, :] = self.nc[:, :, 1]
        B[:, 2, 0] = 1.0; B[:, 3, 1] = 1.0; B[:, 4, :] = 1.0; B[:, 5, :] = -v_inv
        self.B = B

        j_idx, l_idx = np.meshgrid(np.arange(Nq), np.arange(Nq), indexing="ij")
        self.u_flat = np.abs(j_idx - l_idx).ravel()
        self.v_flat = np.minimum(Nq, j_idx + l_idx + 1).ravel()
        self.kp_w = (self.q[:, None] * self.q[None, :]) * (self.dq**2) / (8.0 * np.pi**2 * self.n)
        self.dkp = 0.5 * ((self.q**2)[:, None] - (self.q**2)[None, :])
        self.dkp2 = self.dkp * self.dkp

        self.terms_B1 = [[(0.5, 0, 2), (0.5, 2, 0)], [(0.5, 1, 3), (0.5, 3, 1)]]
        self.terms_B0 = [[(1.0, 0, 2), (-1.0, 2, 0)], [(1.0, 1, 3), (-1.0, 3, 1)]]
        self.terms_S = [(1.0, 5, 4), (1.0, 4, 5), (4.0, 2, 2), (-4.0, 3, 3)]

    def _tri(self, A):
        Nq = self.Nq
        w = A.ravel()
        diff = np.bincount(self.u_flat, weights=w, minlength=Nq + 1) - np.bincount(self.v_flat, weights=w, minlength=Nq + 1)
        return np.cumsum(diff[:Nq])

    def eval_M_tilde(self, F):
        BF = np.einsum("qma,qab->qmb", self.B, F)
        G = np.einsum("qmb,qnb->qmn", BF, self.B)
        kp_w, dkp, dkp2 = self.kp_w, self.dkp, self.dkp2
        q = self.q; q2 = q * q; q4 = q2 * q2; inv_q = 1.0 / q

        def psum(ta, tb):
            res = np.zeros((self.Nq, self.Nq))
            for c1, m, r in ta:
                for c2, n, s in tb:
                    res += (c1 * c2) * (G[:, m, n][:, None] * G[:, r, s][None, :])
            return res

        M = np.zeros((self.Nq, 3, 3))
        for a in range(2):
            for b in range(a, 2):
                P00 = psum(self.terms_B0[a], self.terms_B0[b])
                P01 = psum(self.terms_B0[a], self.terms_B1[b])
                P01 = P01 + psum(self.terms_B1[a], self.terms_B0[b]) if a != b else 2.0 * P01
                P11 = psum(self.terms_B1[a], self.terms_B1[b])
                val = inv_q * (self._tri(kp_w * dkp2 * P00) + q2 * self._tri(kp_w * dkp * P01) + q4 * self._tri(kp_w * P11))
                M[:, a, b] = val; M[:, b, a] = val

        M[:, 2, 2] = inv_q * self._tri(kp_w * psum(self.terms_S, self.terms_S))
        if self.coupled:
            for a in range(2):
                val = inv_q * (
                    self._tri(kp_w * dkp * psum(self.terms_B0[a], self.terms_S))
                    + q2 * self._tri(kp_w * psum(self.terms_B1[a], self.terms_S))
                )
                M[:, a, 2] = val; M[:, 2, a] = val
        return M


def find_phi_d_worker(args):
    ratio, swap, coupled, Nq, qmax, lo, hi, n_bis = args
    for step in range(n_bis):
        mid = 0.5 * (lo + hi)
        m = SzamelSwapMCT(mid, ratio, Nq=Nq, qmax=qmax, coupled=coupled)
        F = m.S.copy()
        O, V, S = m.O_tilde, m.V_mat, m.S
        arrested = True
        max_it = 180 if step < 8 else (800 if step < 16 else 4000)
        for _ in range(max_it):
            M = m.eval_M_tilde(F)
            if swap:
                Minv = np.linalg.inv(M + 1e-30 * np.eye(3)[None, :, :])
                OMinvO = np.einsum("qab,qbc,qcd->qad", O, Minv, O)
                K = np.einsum("ai,qab,bj->qij", V, OMinvO, V)
            else:
                M2, O2 = M[:, :2, :2], O[:, :2, :2]
                K = np.einsum("qab,qbc,qcd->qad", O2, np.linalg.inv(M2 + 1e-30 * np.eye(2)[None, :, :]), O2)
            F_new = np.einsum("qab,qbc,qcd->qad", S, np.linalg.inv(S + K), S)
            if np.max(F_new[:, 0, 0] + F_new[:, 1, 1] + 2 * F_new[:, 0, 1]) < 0.05:
                arrested = False; break
            if np.max(np.abs(F_new - F)) < 1e-11:
                break
            F = F_new
        if arrested: hi = mid
        else: lo = mid
    return 0.5 * (lo + hi)


def solve_szamel_fuchs(mct, r_swap, Nt_block=44, h0=1e-4, n_dec=56, tol=1e-10):
    Nq = mct.Nq; swap = (r_swap > 0.0); dim = 3 if swap else 2
    O = mct.O_tilde[:, :dim, :dim]; V = mct.V_mat[:dim, :]; S, Sinv = mct.S, mct.Sinv
    A = np.zeros((Nq, dim, dim))
    A[:, 0, 0] = 0.5 * mct.q**2; A[:, 1, 1] = 0.5 * mct.q**2
    if swap: A[:, 2, 2] = 1.0 / r_swap
    C = np.einsum("qab,bi->qai", O, V)
    B = np.einsum("qai,qij,qbj->qab", C, Sinv, C)

    def get_M(F): return mct.eval_M_tilde(F)[:, :dim, :dim]
    def F_from_Y(Y): return S - np.einsum("qai,qaj->qij", C, Y)

    Y = np.zeros((Nt_block + 1, Nq, dim, 2))
    F = np.zeros((Nt_block + 1, Nq, 2, 2))
    M = np.zeros((Nt_block + 1, Nq, dim, dim))
    dY = np.zeros((Nt_block + 1, Nq, dim, 2))
    dM = np.zeros((Nt_block + 1, Nq, dim, dim))

    F[0] = S.copy(); M[0] = get_M(F[0])
    t_out = [0.0]; F_out = [F[0].copy()]; h = h0

    def step_i(i, h_cur):
        ibar = i // 2
        if i == 1:
            M_cur = M[0].copy(); Y_cur = Y[0].copy()
            for _ in range(25):
                dM1 = 0.5 * (M[0] + M_cur)
                Y_new = np.linalg.solve(A / h_cur + B + dM1, C)
                M_new = get_M(F_from_Y(Y_new))
                if np.max(np.abs(Y_new - Y_cur)) < tol:
                    Y_cur, M_cur = Y_new, M_new; break
                Y_cur, M_cur = Y_new, M_new
            Y[1], F[1], M[1] = Y_cur, F_from_Y(Y_cur), M_cur
            dY[1] = 0.5 * (Y[0] + Y[1]); dM[1] = 0.5 * (M[0] + M[1])
        else:
            hist = np.einsum("qab,qbi->qai", M[1], Y[i - 1]) - np.einsum("qab,qbi->qai", M[i - ibar], Y[ibar])
            if ibar >= 2:
                hist += np.einsum("jqab,jqbi->qai", dM[i - ibar + 1 : i][::-1], Y[2 : ibar + 1] - Y[1 : ibar])
            if i - ibar >= 2:
                hist += np.einsum("jqab,jqbi->qai", M[2 : i - ibar + 1] - M[1 : i - ibar], dY[ibar + 1 : i][::-1])
            LHS_inv = np.linalg.inv(A / h_cur + B + dM[1])
            RHS_base = C + np.einsum("qab,qbi->qai", A / h_cur + dM[1], Y[i - 1]) - hist
            M_cur = 2.0 * M[i - 1] - M[i - 2] if i >= 3 else M[i - 1].copy()
            Y_cur = Y[i - 1].copy()
            for _ in range(18):
                dMi = 0.5 * (M[i - 1] + M_cur)
                RHS = RHS_base - np.einsum("qab,qbi->qai", dMi, Y[1])
                Y_new = np.einsum("qab,qbi->qai", LHS_inv, RHS)
                M_new = get_M(F_from_Y(Y_new))
                if np.max(np.abs(Y_new - Y_cur)) < tol:
                    Y_cur, M_cur = Y_new, M_new; break
                Y_cur, M_cur = Y_new, M_new
            Y[i], F[i], M[i] = Y_cur, F_from_Y(Y_cur), M_cur
            dY[i] = 0.5 * (Y[i - 1] + Y[i]); dM[i] = 0.5 * (M[i - 1] + M[i])

    for i in range(1, Nt_block + 1):
        step_i(i, h); t_out.append(i * h); F_out.append(F[i].copy())
    half = Nt_block // 2
    for _ in range(n_dec):
        for j in range(1, half + 1):
            dY[j] = 0.5 * (dY[2 * j - 1] + dY[2 * j])
            dM[j] = 0.5 * (dM[2 * j - 1] + dM[2 * j])
            Y[j], F[j], M[j] = Y[2 * j], F[2 * j], M[2 * j]
        h *= 2.0
        for i in range(half + 1, Nt_block + 1):
            step_i(i, h); t_out.append(i * h); F_out.append(F[i].copy())
        if np.max(np.abs(F[Nt_block])) < 1e-7:
            break
    return np.array(t_out), np.array(F_out)


def parseval_overlap(q, dq, n_dens, F_hist, a_list):
    F_tot = F_hist[:, :, 0, 0] + F_hist[:, :, 1, 1] + 2.0 * F_hist[:, :, 0, 1]
    Ft = np.empty((F_hist.shape[0], len(a_list)))
    raw0 = np.empty(len(a_list))
    for k, a in enumerate(a_list):
        qa = q * a
        j1_over_qa = (np.sin(qa) - qa * np.cos(qa)) / (qa ** 3)
        w_q = (2.0 * a**3 / np.pi) * (q**2) * j1_over_qa * dq
        qr = (4.0 * np.pi / 3.0) * n_dens * (a**3)
        val = (F_tot @ w_q) / (1.0 - qr)
        raw0[k] = val[0]
        Ft[:, k] = val / val[0]
    return Ft, raw0


def inv_cs(t, y, target):
    m = t > 0; lt = np.log10(t[m]); yv = y[m]
    keep = np.ones(len(yv), dtype=bool); best = yv[0]
    for i in range(1, len(yv)):
        if yv[i] >= best - 1e-14: keep[i] = False
        else: best = yv[i]
    return 10.0 ** float(CubicSpline(yv[keep][::-1], lt[keep][::-1])(target))


def eval_cs(t, y, tv):
    m = t > 0
    return float(CubicSpline(np.log10(t[m]), y[m])(np.log10(tv)))


def _szamel_point_worker(args):
    phi, ratio, Nq, qmax, r_ref, r_sw, Nt_block, phase_match = args
    a_list = np.array([0.15, 0.20, 0.25, 0.30, 0.35]) * (0.5 * (1.0 + ratio))
    mct = SzamelSwapMCT(phi, ratio, Nq=Nq, qmax=qmax)
    h0_s = 1e-4
    t_s, F_s = solve_szamel_fuchs(mct, r_sw, Nt_block=Nt_block, h0=h0_s)
    Ft_s, raw0 = parseval_overlap(mct.q, mct.dq, mct.n, F_s, a_list)
    tau_s = inv_cs(t_s, Ft_s[:, 3], 0.5)

    if phase_match:
        t_r0, F_r0 = solve_szamel_fuchs(mct, r_ref, Nt_block=24, h0=h0_s, tol=1e-9)
        Ft_r0, _ = parseval_overlap(mct.q, mct.dq, mct.n, F_r0, a_list)
        tau_r0 = inv_cs(t_r0, Ft_r0[:, 3], 0.5)
        sp0 = max(tau_r0 / tau_s, 1.0)
        h0_r = h0_s * (sp0 / (2.0 ** int(math.floor(math.log2(sp0)))))
        t_r, F_r = solve_szamel_fuchs(mct, r_ref, Nt_block=Nt_block, h0=h0_r)
        Ft_r, _ = parseval_overlap(mct.q, mct.dq, mct.n, F_r, a_list)
        tau_r = inv_cs(t_r, Ft_r[:, 3], 0.5)
        dlog2 = math.log2(tau_r / h0_r) - math.log2(tau_s / h0_s)
        if abs(dlog2 - round(dlog2)) > 1e-3:
            sp1 = max(tau_r / tau_s, 1.0)
            h0_r = h0_s * (sp1 / (2.0 ** int(math.floor(math.log2(sp1)))))
            t_r, F_r = solve_szamel_fuchs(mct, r_ref, Nt_block=Nt_block, h0=h0_r)
            Ft_r, _ = parseval_overlap(mct.q, mct.dq, mct.n, F_r, a_list)
            tau_r = inv_cs(t_r, Ft_r[:, 3], 0.5)
    else:
        t_r, F_r = solve_szamel_fuchs(mct, r_ref, Nt_block=Nt_block, h0=h0_s)
        Ft_r, _ = parseval_overlap(mct.q, mct.dq, mct.n, F_r, a_list)
        tau_r = inv_cs(t_r, Ft_r[:, 3], 0.5)

    vals = []
    for st in [0.65, 0.50, 0.35, 0.20]:
        ts = inv_cs(t_s, Ft_s[:, 3], st)
        q1 = eval_cs(t_s, Ft_s[:, 0], ts)
        h3 = inv_cs(t_r, Ft_r[:, 3], st)
        h1 = inv_cs(t_r, Ft_r[:, 0], q1)
        vals.append(math.log10(h1 / h3))
    return phi, tau_r, tau_s, vals, raw0


def verify_section_3(n_workers):
    print("=" * 78)
    print("[3] Szamel (2018) Binary Hard-Sphere Swap-MCT (d_L/d_S = 1.2):")
    print("    Baxter PY Validation, Phase Diagram, Reference-Rule Dichotomy & Scaling")
    print("=" * 78)
    t0 = time.time()

    Nq, qmax, ratio = 64, 40.0, 1.2
    q_hc = (np.arange(1, 8001) - 0.5) * 0.05
    S_hc, _, n_hc = baxter_py_binary(q_hc, 0.50, ratio, xA=0.5)
    x = np.array([0.5, 0.5])
    h_q = (S_hc - np.diag(x)[None, :, :]) / (n_hc * x[None, :, None] * x[None, None, :])
    r_test = 0.5
    lanc = np.sinc(q_hc / q_hc[-1])
    g00_in = 1.0 + np.sum(q_hc * np.sin(q_hc * r_test) * h_q[:, 0, 0] * lanc) * 0.05 / (2 * np.pi**2 * r_test)
    g11_in = 1.0 + np.sum(q_hc * np.sin(q_hc * r_test) * h_q[:, 1, 1] * lanc) * 0.05 / (2 * np.pi**2 * r_test)
    print(f"  [3.1] Baxter PY hard-core check at r=0.5: |g_AA|={abs(g00_in):.2e}, |g_BB|={abs(g11_in):.2e}")
    assert abs(g00_in) < 1e-3 and abs(g11_in) < 1e-3

    pd_tasks = [
        (ratio, False, True,  Nq, qmax, 0.513, 0.520, 22),
        (ratio, True,  True,  Nq, qmax, 0.534, 0.541, 22),
        (ratio, True,  False, Nq, qmax, 0.541, 0.549, 20),
    ]
    if n_workers > 1:
        with ProcessPoolExecutor(max_workers=min(n_workers, 3)) as ex:
            phi_d_ord, phi_d_sw, phi_d_sw_unc = list(ex.map(find_phi_d_worker, pd_tasks))
    else:
        phi_d_ord, phi_d_sw, phi_d_sw_unc = [find_phi_d_worker(a) for a in pd_tasks]

    rel_shift = (phi_d_sw - phi_d_ord) / phi_d_ord
    print(f"  [3.1] Szamel (2018) Fig. 1 validation (Nq={Nq}, qmax={qmax}):")
    print(f"        phi_d^ord = {phi_d_ord:.7f}, phi_d^sw = {phi_d_sw:.7f} (+{100*rel_shift:.2f}%), phi_d^sw(uncoupled) = {phi_d_sw_unc:.7f}")
    assert 0.514 < phi_d_ord < 0.517 and 0.535 < phi_d_sw < 0.539 and phi_d_sw_unc > phi_d_sw

    phis_A = [
        0.480, 0.500, 0.510, 0.5145, 0.5180,
        phi_d_sw * (1.0 - 3.0e-2), phi_d_sw * (1.0 - 2.0e-2),
        phi_d_sw * (1.0 - 1.0e-2), phi_d_sw * (1.0 - 5.0e-3),
        phi_d_sw * (1.0 - 1.0e-3),
    ]
    eps_B = [1.0e-1, 3.0e-2, 1.0e-2, 3.0e-3, 1.0e-3, 1.0e-4]
    phis_B = [phi_d_ord * (1.0 - e) for e in eps_B]

    tasks_A = [(p, ratio, Nq, qmax, 1e-4, 1e-1, 44, idx >= 5) for idx, p in enumerate(phis_A)]
    tasks_B = [(p, ratio, Nq, qmax, 0.0,  1e-1, 44, False) for p in phis_B]
    all_tasks = tasks_A + tasks_B

    if n_workers > 1:
        with ProcessPoolExecutor(max_workers=min(n_workers, 8)) as ex:
            all_res = list(ex.map(_szamel_point_worker, all_tasks))
    else:
        all_res = [_szamel_point_worker(a) for a in all_tasks]

    res_A = all_res[: len(tasks_A)]
    res_B = all_res[len(tasks_A) :]

    print("\n  [3.2] Sweep A (Case A: r_ref=1e-4 vs r_sw=1e-1 across phi_d^ord -> phi_d^sw):")
    print("        phi       | eps_sw   | tau_ref   | tau_sw    |  sp    | dlog10h(0.15/0.30) @ F=0.65, 0.50, 0.35, 0.20")
    for phi, tr, ts, vals, _ in res_A:
        eps_sw = (phi_d_sw - phi) / phi_d_sw
        print(f"        {phi:.7f} | {eps_sw:8.2e} | {tr:9.3e} | {ts:9.3e} | {tr/ts:6.1f} | "
              + " ".join(f"{v:+11.7f}" for v in vals))

    d65_A = [r[3][0] for r in res_A]; d50_A = [r[3][1] for r in res_A]
    peak_idx = int(np.argmax(d65_A))
    print(f"        Interior peak at phi={res_A[peak_idx][0]:.4f} (near phi_d^ord={phi_d_ord:.4f}): dlog10h(0.65)={d65_A[peak_idx]:+.6f}")
    assert peak_idx in (2, 3) and d65_A[peak_idx] > 3.0 * d65_A[0]
    assert abs(d65_A[-1]) < 1e-5 and abs(d50_A[-1]) < 1e-5

    eps_gam = np.array([(phi_d_sw - r[0]) / phi_d_sw for r in res_A[6:]])
    ts_gam = np.array([r[2] for r in res_A[6:]])
    gam_mct = -float(np.polyfit(np.log(eps_gam), np.log(ts_gam), 1)[0])
    tr_sl = np.array([res_A[i][1] for i in [5, 6, 7]])
    ts_sl = np.array([res_A[i][2] for i in [5, 6, 7]])
    d50_sl = np.array([abs(res_A[i][3][1]) for i in [5, 6, 7]])
    d65_sl = np.array([abs(res_A[i][3][0]) for i in [5, 6, 7]])
    sl50_tr = float(np.polyfit(np.log(tr_sl), np.log(d50_sl), 1)[0])
    sl50_ts = float(np.polyfit(np.log(ts_sl), np.log(d50_sl), 1)[0])
    sl65_tr = float(np.polyfit(np.log(tr_sl), np.log(d65_sl), 1)[0])
    print(f"        MCT exponent gamma = {gam_mct:.4f}; pre-asymptotic slopes (eps in [1e-2,3e-2]):")
    print(f"          F=0.50: |dlog10h| ~ tau_ref^{sl50_tr:.3f} ~ tau_sw^{sl50_ts:.3f} (asymptotic: -1.000)")
    print(f"          F=0.65: |dlog10h| ~ tau_ref^{sl65_tr:.3f}; saturated finite speedup sp_inf = {res_A[-1][1]/res_A[-1][2]:.1f}")
    assert 2.3 < gam_mct < 2.8 and -1.30 < sl50_tr < -0.90
    assert 820.0 < res_A[-1][1] / res_A[-1][2] < 920.0

    print("\n  [3.3] Sweep B (Case B: r_ref=0 vs r_sw=1e-1 approaching phi_d^ord; NOTE tau_sw = O(1) never becomes slow!):")
    print("        eps_ord  | tau_ref   | tau_sw    |    sp    | dlog10h(0.15/0.30) @ F=0.65, 0.50, 0.35, 0.20")
    for e_b, (phi, tr, ts, vals, _) in zip(eps_B, res_B):
        print(f"        {e_b:8.1e} | {tr:9.3e} | {ts:9.3e} | {tr/ts:8.1f} | "
              + " ".join(f"{v:+11.7f}" for v in vals))
    # Assert strictly nonzero limit AND explicitly verify Caveat (Point 3): tau_sw stays O(1) (~38.5)!
    assert res_B[-1][3][0] > 0.010 and res_B[-1][3][1] > 0.005
    assert res_B[-1][2] < 45.0, "In Case B faster rule tau_sw must remain finite O(1) at phi_d^ord"
    assert res_B[-1][1] / res_B[-1][2] > 5000.0
    print(f"        Case B caveat verified: tau_ref -> {res_B[-1][1]:.2e} while tau_sw saturates at O(1) = {res_B[-1][2]:.2f}.")
    print(f"  Section [3] PASSED in {time.time() - t0:.2f}s.\n")
    return phi_d_ord, phi_d_sw, res_A, res_B


# =============================================================================
# SECTION 4: Exact Momentum-Block Spectral Diagonalization of the 1D Soft-FA
# KCM with Swap Softness Updates (Ghimenti et al. 2026 SI Sec. VI — Theorem 5)
# Explicitly tracks speedup ratios sp(k1), sp(k2) to verify Reviewer Point 3!
# =============================================================================

def verify_section_4():
    print("=" * 78)
    print("[4] Exact Spectral Diagonalization of the 1D Soft-FA KCM (L=5, 1024 states):")
    print("    Theorem 5 Protocol Dichotomy & Explicit Speedup-Collapse Check (Point 3)")
    print("=" * 78)
    t0 = time.time()
    L = 5
    Nst = 4 ** L
    states = np.arange(Nst, dtype=np.int32)
    n_bits = np.array([(states >> i) & 1 for i in range(L)], dtype=np.int8)
    s_bits = np.array([(states >> (L + i)) & 1 for i in range(L)], dtype=np.int8)
    n_tot = np.sum(n_bits, axis=0)
    s_tot = np.sum(s_bits, axis=0)

    def shift_state(st):
        n_p = st & ((1 << L) - 1); s_p = st >> L
        return ((((n_p << 1) | (n_p >> (L - 1))) & ((1 << L) - 1))
                | ((((s_p << 1) | (s_p >> (L - 1))) & ((1 << L) - 1)) << L))

    T_perm = shift_state(states)
    vis = np.zeros(Nst, dtype=bool); orbits = []
    for st in range(Nst):
        if not vis[st]:
            orb = []; cur = st
            while not vis[cur]:
                vis[cur] = True; orb.append(cur); cur = int(T_perm[cur])
            orbits.append(orb)
    orb_id = np.empty(Nst, dtype=np.int32)
    orb_pos = np.empty(Nst, dtype=np.int32)
    orb_len = np.empty(len(orbits), dtype=np.int32)
    for oi, orb in enumerate(orbits):
        orb_len[oi] = len(orb)
        for pi_i, st in enumerate(orb):
            orb_id[st] = oi; orb_pos[st] = pi_i

    valid = np.array([oi for oi in range(len(orbits)) if orb_len[oi] == L], dtype=np.int32)
    oi_to_col = np.full(len(orbits), -1, dtype=np.int32)
    for c, oi in enumerate(valid):
        oi_to_col[oi] = c

    def solve_k(betaJ, betaB, rs, m_idx):
        dim = len(valid); kv = 2.0 * math.pi * m_idx / L
        c_n = math.exp(-betaJ); p_n1 = 1.0 / (1.0 + math.exp(betaJ))
        p_s1 = 1.0 / (1.0 + math.exp(betaB)); p_s0 = 1.0 - p_s1
        log_pi = -betaJ * n_tot - betaB * s_tot; log_pi -= np.max(log_pi)
        pi_all = np.exp(log_pi); pi_all /= np.sum(pi_all); sqrt_pi = np.sqrt(pi_all)
        H = np.zeros((dim, dim), dtype=np.complex128)
        v_obs = np.zeros(dim, dtype=np.complex128)
        exp_ik = np.exp(1j * kv * np.arange(L))
        for col, oi in enumerate(valid):
            rep = orbits[oi][0]; nr, sr = n_bits[:, rep], s_bits[:, rep]
            v_obs[col] = math.sqrt(L) * np.sum((nr - p_n1) * exp_ik) * sqrt_pi[rep]
            diag_v = 0.0
            for i in range(L):
                Ci = float(nr[(i - 1) % L] + nr[(i + 1) % L] + sr[i])
                w_n = Ci if nr[i] == 1 else Ci * c_n
                diag_v -= w_n
                if Ci > 0.0:
                    nbr = rep ^ (1 << i); cj = oi_to_col[orb_id[nbr]]
                    if cj >= 0:
                        H[cj, col] += (Ci * math.sqrt(c_n)) * np.exp(-1j * kv * orb_pos[nbr])
                base_s = (rs + float(nr[i])) * c_n
                w_s = base_s * (p_s0 if sr[i] == 1 else p_s1)
                diag_v -= w_s
                if base_s > 0.0:
                    nbr = rep ^ (1 << (L + i)); cj = oi_to_col[orb_id[nbr]]
                    if cj >= 0:
                        H[cj, col] += (base_s * math.sqrt(p_s0 * p_s1)) * np.exp(-1j * kv * orb_pos[nbr])
            H[col, col] += diag_v
        evals, evecs = eigh(H)
        amps = np.abs(evecs.conj().T @ v_obs) ** 2; amps /= np.sum(amps)
        return evals, amps

    def find_t(ev, am, target):
        lam = np.max(ev[am > 1e-12])
        tg = -math.log(target) / max(-lam, 1e-30)
        lo, hi = math.log10(tg) - 5.0, math.log10(tg) + 5.0
        while np.sum(am * np.exp(ev * 10**lo)) < target: lo -= 4.0
        while np.sum(am * np.exp(ev * 10**hi)) > target: hi += 4.0
        return 10.0 ** brentq(lambda lt: np.sum(am * np.exp(ev * 10**lt)) - target, lo, hi, xtol=1e-12)

    def eval_protocol(label, betaB_fn, bJ_list):
        print(f"  {label}:")
        print("    J/T  | tau0(k1)  | tau10(k1) | sp(0/10,k1) | sp(0/10,k2) | dlog10h(0/10) | dlog10h(0.5/10)")
        rows = []
        for bJ in bJ_list:
            bB = betaB_fn(bJ)
            e0_1, a0_1 = solve_k(bJ, bB, 0.0, 1); e0_2, a0_2 = solve_k(bJ, bB, 0.0, 2)
            e1_1, a1_1 = solve_k(bJ, bB, 0.5, 1); e1_2, a1_2 = solve_k(bJ, bB, 0.5, 2)
            es_1, as_1 = solve_k(bJ, bB, 10.0, 1); es_2, as_2 = solve_k(bJ, bB, 10.0, 2)
            t0_1, t0_2 = find_t(e0_1, a0_1, 0.5), find_t(e0_2, a0_2, 0.5)
            t1_1 = find_t(e1_1, a1_1, 0.5)
            ts_1, ts_2 = find_t(es_1, as_1, 0.5), find_t(es_2, as_2, 0.5)
            v2 = float(np.sum(as_2 * np.exp(es_2 * ts_1)))
            m0 = math.log10(find_t(e0_2, a0_2, v2) / t0_1)
            m1 = math.log10(find_t(e1_2, a1_2, v2) / t1_1)
            sp1, sp2 = t0_1 / ts_1, t0_2 / ts_2
            rows.append((bJ, t0_1, ts_1, t0_1 / t0_2, sp1, sp2, m0, m1))
            print(f"    {bJ:4.1f} | {t0_1:9.2e} | {ts_1:9.2e} |   {sp1:8.5f}  |   {sp2:8.5f}  |  {m0:+10.6f}   |   {m1:+10.6f}")
        return rows

    # Protocol 1: Fixed B/T = 2 (persistent finite speedup > 1, strictly nonzero mismatch)
    r_const = eval_protocol("[4.1] Protocol 1: Fixed B/T = 2 (persistent finite speedup, nonzero limit)", lambda bJ: 2.0, [3.0, 5.0, 7.0, 9.0, 11.0])
    assert abs(r_const[-1][6] - (-0.164021)) < 1e-4
    assert abs(r_const[-1][7] - (-0.147480)) < 1e-4
    assert r_const[-1][4] > 2.35 and r_const[-1][5] > 1.60
    ratio_conv = abs(r_const[2][6] - r_const[3][6]) / abs(r_const[3][6] - r_const[4][6])
    print(f"        Convergence ratio |m(7)-m(9)|/|m(9)-m(11)| = {ratio_conv:.3f} (exact e^2 = {math.e**2:.3f})")
    assert abs(ratio_conv - math.e**2) < 0.25

    # Protocol 2a: Fixed B/J = 2 (mismatch vanishes ONLY because speedup sp -> 1 at fixed k!)
    r_b2 = eval_protocol("[4.2] Protocol 2a: Fixed B/J = 2 (vanishes as tau^-2 because sp -> 1 at fixed k!)", lambda bJ: 2.0 * bJ, [3.0, 4.0, 5.0, 6.0, 7.0])
    sl_b2 = float(np.polyfit(np.log([r[1] for r in r_b2[-3:]]), np.log([abs(r[6]) for r in r_b2[-3:]]), 1)[0])
    print(f"        Fitted power law on J/T in [5,7]: |dlog10h| ~ tau_0^{sl_b2:.4f} (Theorem 5: -2.000); sp(k1)={r_b2[-1][4]:.5f} -> 1")
    assert abs(sl_b2 - (-2.0)) < 0.12
    assert r_b2[-1][4] - 1.0 < 1e-4  # Point 3 verification: swap stops accelerating!
    phi_sq = (1.0 - math.cos(4 * math.pi / 5)) / (1.0 - math.cos(2 * math.pi / 5))
    assert abs(r_b2[-1][3] - phi_sq) < 0.01

    # Protocol 2b: Fixed B/J = 1 (mismatch vanishes as tau^-1 because sp -> 1 at fixed k!)
    r_b1 = eval_protocol("[4.3] Protocol 2b: Fixed B/J = 1 (vanishes as tau^-1 because sp -> 1 at fixed k!)", lambda bJ: 1.0 * bJ, [3.0, 4.0, 5.0, 6.0, 7.0])
    sl_b1 = float(np.polyfit(np.log([r[1] for r in r_b1[-3:]]), np.log([abs(r[6]) for r in r_b1[-3:]]), 1)[0])
    print(f"        Fitted power law on J/T in [5,7]: |dlog10h| ~ tau_0^{sl_b1:.4f} (Theorem 5: -1.000); sp(k1)={r_b1[-1][4]:.5f} -> 1")
    assert abs(sl_b1 - (-1.0)) < 0.10
    assert r_b1[-1][4] - 1.0 < 0.02  # Point 3 verification: swap acceleration collapses!

    print(f"  Section [4] PASSED in {time.time() - t0:.2f}s.\n")


def main():
    t_start = time.time()
    env_w = os.environ.get("VERIFY_WORKERS")
    n_workers = int(env_w) if env_w else min(8, os.cpu_count() or 1)
    print(f"Running PC-007116 verification (n_workers={n_workers}, OPENBLAS_NUM_THREADS={os.environ.get('OPENBLAS_NUM_THREADS')})\n")

    verify_section_1()
    verify_section_2(n_workers)
    verify_section_3(n_workers)
    verify_section_4()

    total_t = time.time() - t_start
    print("=" * 78)
    print(f"ALL PC-007116 VERIFICATIONS PASSED (EXIT 0) in {total_t:.2f}s!")
    print("=" * 78)


if __name__ == "__main__":
    main()
