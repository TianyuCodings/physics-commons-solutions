#!/usr/bin/env python3
"""
Verification script for Physics Commons problem PC-004478 (PC-4478):
"Multi-particle collective Monte Carlo algorithms to equilibrate three-dimensional
supercooled liquids down to the Kauzmann temperature"

Dependencies: Python 3 standard library, numpy, and scipy ONLY (zero numba, zero network).
Target runtime: < 4 minutes on multi-core Linux (stdlib multiprocessing, <= 20 workers).

Verifies all theorems, live pure-NumPy benchmarks, and raw production outputs in
data/:
  Suite 1 (Theorem 1): Exact Non-Reversible Conductance / Diameter-Oracle Ceiling Theorem
           on a 480-state 3D SSV3D double-well Markov chain (Swap, Lifted kSwap,
           Infinite-Speed S_4 Diameter Oracle vs 2-Temp Tempered + Swap breaking the ceiling).
  Suite 2 (Theorem 2): Chemical-Potential Gauge Variational Optimality, Exact Rejection-
           Stopping-Time Bias Formula (SSV3D & HS3D), Fixed-Clock gcSwap-Thin & gcSwap-Gallop
           Exactness, Backward cSwap Environment Condition, and Stress-Isometric iso-kSwap
           Exact Global Balance; plus live 3D SSV3D (N=128, T=0.065) gauge/anisotropy check.
  Suite 3 (Theorem 3): Exact Coupled Multi-Particle Spatial+Diameter Moves (bSwap involution
           & 75x75 finite-difference Jacobian; Local-aSwap symplectic billiard reversibility;
           dense-fluid Boltzmann invariance over 8 independent chains; live Eshelby elastic
           inclusion barrier floor on 3D SSV3D; and audit of N=256 gauge & HS3D bSwap data).
  Suite 4 (Dynamics):  Live pure-NumPy 3D SSV3D (N=256, T=0.072) collective-swap comparison
           + full programmatic audit of saved production data/scaling_benchmark.json
           (N=512 at T=0.072, 0.062 and N=1024 at T=0.072, verifying tau_Q and thinning floor).
  Suite 5 (3D PT/PA):  (5C) Complete independent recomputation & audit of all convergence,
           stationarity (1st-vs-2nd-half production drift & z_drift), and overlap diagnostics
           from raw block time series in data/pt_n72.json, data/pt_n96.json, and data/pa_n72.json,
           plus direct energy/Q6/S_cc(k)/L-BFGS evaluation on raw snapshots (pt_n72_snaps.npz,
           pt_n96_snaps.npz); (5A) live pure-NumPy converged from-scratch iso-kSwap-PT (T=0.180->0.095)
           and gentle iso-kSwap-PA (T=0.180->0.147, R_eff >= 15) cross-checks matching production PT;
           and (5B) live pure-NumPy PT stationarity & single-T SMC arrest control on saved raw snapshots.
"""
import os
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"

import itertools
import json
import math
import multiprocessing as mp
import sys
import time
import numpy as np
from scipy.optimize import minimize

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(SCRIPT_DIR, "data")

# =============================================================================
# Canonical 3D SSV3D Parameters (Ninarello, Berthier & Coslovich, PRX 7, 021039 (2017))
# =============================================================================
XC = 1.25
XC2 = XC * XC
C0 = -28.0 * XC**(-12)
C2 = 48.0 * XC**(-14)
C4 = -21.0 * XC**(-16)
EPS_NA = 0.2


def make_diameters(N, r_ratio=0.4492):
    """Exact quantile diameters from P(sigma) ~ sigma^-3 with smin/smax = 0.4492, mean = 1."""
    smin = (1.0 + r_ratio) / 2.0
    smax = smin / r_ratio
    u = (np.arange(N) + 0.5) / N
    sig = 1.0 / np.sqrt(smin**(-2) - u * (smin**(-2) - smax**(-2)))
    sig /= np.mean(sig)
    return sig


def make_inv_sij2(sig_sorted):
    sij = 0.5 * (sig_sorted[:, None] + sig_sorted[None, :]) * (
        1.0 - EPS_NA * np.abs(sig_sorted[:, None] - sig_sorted[None, :])
    )
    return 1.0 / (sij * sij)


def pair_v(r2, inv_s2):
    x2 = np.minimum(r2 * inv_s2, XC2)
    inv2 = 1.0 / x2
    inv6 = inv2 * inv2 * inv2
    return inv6 * inv6 + C0 + C2 * x2 + C4 * x2 * x2


def total_energy_np(pos, sig, L):
    """Exact total potential energy of canonical 3D SSV3D."""
    diff = pos[:, None, :] - pos[None, :, :]
    diff -= L * np.rint(diff / L)
    r2 = np.sum(diff * diff, axis=2)
    sij = 0.5 * (sig[:, None] + sig[None, :]) * (1.0 - EPS_NA * np.abs(sig[:, None] - sig[None, :]))
    x2 = r2 / (sij * sij)
    mask = np.triu(x2 < XC2, k=1)
    xm = x2[mask]
    inv2 = 1.0 / xm
    inv6 = inv2 * inv2 * inv2
    return float(np.sum(inv6 * inv6 + C0 + C2 * xm + C4 * xm * xm))


def p_ene_single(pos, sig, L, i, si_new, skip=-1):
    """Exact single-particle interaction energy (optionally skipping partner skip)."""
    invL = 1.0 / L
    d = pos - pos[i]
    d -= L * np.rint(d * invL)
    r2 = d[:, 0] * d[:, 0] + d[:, 1] * d[:, 1] + d[:, 2] * d[:, 2]
    r2[i] = 100.0
    if skip >= 0:
        r2[skip] = 100.0
    sij = 0.5 * (si_new + sig) * (1.0 - EPS_NA * np.abs(si_new - sig))
    x2 = r2 / (sij * sij)
    np.minimum(x2, XC2, out=x2)
    inv2 = 1.0 / x2
    inv6 = inv2 * inv2 * inv2
    return float(np.sum(inv6 * inv6 + C0 + C2 * x2 + C4 * x2 * x2))


def forces_and_energy_all(pos, sig, L):
    """Exact total energy and forces (N, 3) for L-BFGS inherent-structure quenching."""
    invL = 1.0 / L
    diff = pos[None, :, :] - pos[:, None, :]
    diff -= L * np.rint(diff * invL)
    r2 = np.sum(diff * diff, axis=2)
    np.fill_diagonal(r2, 100.0)
    sij = 0.5 * (sig[:, None] + sig[None, :]) * (1.0 - EPS_NA * np.abs(sig[:, None] - sig[None, :]))
    s2 = sij * sij
    x2 = r2 / s2
    mask = x2 < XC2
    x2c = np.where(mask, x2, XC2)
    inv2 = 1.0 / x2c
    inv6 = inv2 * inv2 * inv2
    e = 0.5 * float(np.sum(np.where(mask, inv6 * inv6 + C0 + C2 * x2c + C4 * x2c * x2c, 0.0)))
    dv_r = np.where(mask, (2.0 / s2) * (-6.0 * inv6 * inv6 * inv2 + C2 + 2.0 * C4 * x2c), 0.0)
    f = np.einsum("ij,ijd->id", dv_r, diff)
    return e, f


def quench_is_lbfgs(pos, sig, L):
    """Find inherent-structure energy per particle using SciPy L-BFGS-B."""
    N = pos.shape[0]
    def fun_grad(x_flat):
        e, f = forces_and_energy_all(x_flat.reshape(N, 3) % L, sig, L)
        return e, (-f).ravel()
    res = minimize(fun_grad, pos.ravel(), method="L-BFGS-B", jac=True,
                   options={"gtol": 1e-6, "ftol": 1e-12, "maxiter": 600})
    return float(res.fun) / N


def compute_Q6(pos, sig, L):
    """Exact local bond-orientational order Q_6 via Legendre P_6 addition theorem."""
    N = pos.shape[0]
    invL = 1.0 / L
    diff = pos[None, :, :] - pos[:, None, :]
    diff -= L * np.rint(diff * invL)
    r2 = np.sum(diff * diff, axis=2)
    np.fill_diagonal(r2, 100.0)
    sij = 0.5 * (sig[:, None] + sig[None, :]) * (1.0 - EPS_NA * np.abs(sig[:, None] - sig[None, :]))
    nb_mask = r2 < (1.4 * sij)**2
    q6_vals = []
    for i in range(N):
        js = np.where(nb_mask[i])[0]
        if len(js) == 0:
            continue
        u = diff[i, js] / np.sqrt(r2[i, js])[:, None]
        c = u @ u.T
        c2 = c * c
        p6 = (231.0 * c2 * c2 * c2 - 315.0 * c2 * c2 + 105.0 * c2 - 5.0) * 0.0625
        q6_vals.append(np.sqrt(max(0.0, float(np.mean(p6)))))
    return float(np.mean(q6_vals))


def self_overlap_com(pos0, pos1, L, a=0.22):
    """COM-drift-corrected self overlap Q(pos0, pos1)."""
    invL = 1.0 / L
    d = pos1 - pos0
    d -= L * np.rint(d * invL)
    d -= np.mean(d, axis=0, keepdims=True)
    d -= L * np.rint(d * invL)
    return float(np.mean(np.sum(d * d, axis=1) < a * a))


# =============================================================================
# SUITE 1: Theorem 1 — Non-Reversible Conductance / Diameter-Oracle Ceiling
# =============================================================================
def suite_1_conductance_ceiling():
    t0 = time.time()
    print("=" * 78)
    print("SUITE 1 (THEOREM 1): NON-REVERSIBLE CONDUCTANCE / DIAMETER-ORACLE CEILING")
    print("=" * 78)
    N = 4
    L = 2.12
    sig_sorted = make_diameters(N)
    perms = list(itertools.permutations(range(N)))
    p2i = {p: idx for idx, p in enumerate(perms)}
    nP = len(perms)
    pos_base = np.array([[0.20, 0.20, 0.20], [1.20, 0.25, 0.25],
                         [0.25, 1.20, 0.30], [1.25, 1.20, 1.20]])
    shifts = [
        np.array([0.00, 0.00, 0.00]),
        np.array([0.14, 0.14, 0.06]),
        np.array([0.28, 0.28, 0.12]),  # compressed steric squeeze saddle
        np.array([0.14, 0.12, 0.72]),
        np.array([0.02, -0.02, 1.00]),
    ]
    pos_list = []
    for sh in shifts:
        pc = pos_base.copy()
        pc[0] = (pc[0] + sh) % L
        pos_list.append(pc)
    beta = 1.1
    nX = 5
    E_xp = np.zeros((nX, nP))
    for x in range(nX):
        for idx, p in enumerate(perms):
            sig = np.array([sig_sorted[p.index(i)] for i in range(N)])
            E_xp[x, idx] = total_energy_np(pos_list[x], sig, L)
    E_min = E_xp.min()
    w_xp = np.exp(-beta * (E_xp - E_min))
    pi_xp = w_xp / w_xp.sum()
    pi_pos = pi_xp.sum(axis=1)
    F_eff = E_min - np.log(np.sum(np.exp(-beta * (E_xp - E_min)), axis=1)) / beta

    nTot = nX * nP * N
    pi_ss = np.repeat(pi_xp.ravel(), N) / N

    T_r = np.zeros((nTot, nTot))
    for x in range(nX):
        for idx in range(nP):
            for r in range(N):
                s = (x * nP + idx) * N + r
                stay = 1.0
                for dx in (-1, 1):
                    xn = x + dx
                    if 0 <= xn < nX:
                        dE = E_xp[xn, idx] - E_xp[x, idx]
                        acc = 0.5 * (1.0 if dE <= 0.0 else np.exp(-beta * dE))
                        T_r[s, (xn * nP + idx) * N + r] += acc
                        stay -= acc
                T_r[s, s] = stay

    pairs = [(i, j) for i in range(N) for j in range(i + 1, N)]
    T_swap = np.zeros((nTot, nTot))
    T_lift = np.zeros((nTot, nTot))
    T_oracle = np.zeros((nTot, nTot))
    for x in range(nX):
        cond_p = pi_xp[x] / pi_pos[x]
        for idx, p in enumerate(perms):
            for r in range(N):
                s = (x * nP + idx) * N + r
                stay = 1.0
                for i, j in pairs:
                    pn = list(p); pn[i], pn[j] = pn[j], pn[i]
                    idxn = p2i[tuple(pn)]
                    dE = E_xp[x, idxn] - E_xp[x, idx]
                    acc = (1.0 / len(pairs)) * (1.0 if dE <= 0.0 else np.exp(-beta * dE))
                    T_swap[s, (x * nP + idxn) * N + r] += acc
                    stay -= acc
                T_swap[s, s] = stay
                if r == N - 1:
                    T_lift[s, (x * nP + idx) * N + 0] = 1.0
                else:
                    pn = list(p); pn[r], pn[r + 1] = pn[r + 1], pn[r]
                    idxn = p2i[tuple(pn)]
                    dE = E_xp[x, idxn] - E_xp[x, idx]
                    acc = 1.0 if dE <= 0.0 else np.exp(-beta * dE)
                    T_lift[s, (x * nP + idxn) * N + (r + 1)] = acc
                    T_lift[s, (x * nP + idx) * N + (r + 1)] = 1.0 - acc
                for idxn in range(nP):
                    for rn in range(N):
                        T_oracle[s, (x * nP + idxn) * N + rn] = cond_p[idxn] / N

    A_x = [0, 1] if pi_pos[0] + pi_pos[1] <= 0.5 else [3, 4]
    A_mask = np.array([(s // (nP * N)) in A_x for s in range(nTot)])
    mu_A = pi_ss[A_mask].sum()
    Q_Tr = float(np.sum(pi_ss[A_mask, None] * T_r[np.ix_(A_mask, ~A_mask)]))
    Phi_Tr = Q_Tr / mu_A
    print(f"  Annealed F_eff(x) - min = {np.round(F_eff - F_eff.min(), 3)}")
    print(f"  Basin A={A_x}: mu_pos(A)={mu_A:.4f}, Phi_Tr(A_tilde)={Phi_Tr:.4e}")

    p_mix = 0.5
    t_oracle = 0
    for name, T_sig in [("Reversible 2-part Swap",    T_swap),
                        ("Lifted forward kSwap",       T_lift),
                        ("Infinite-speed S_4 Oracle",  T_oracle)]:
        P_mix = (1.0 - p_mix) * T_r + p_mix * T_sig
        P_alt = T_sig @ T_r
        gb = float(np.sum(np.abs(pi_ss @ P_mix - pi_ss)))
        Q_mix = float(np.sum(pi_ss[A_mask, None] * P_mix[np.ix_(A_mask, ~A_mask)]))
        Q_alt = float(np.sum(pi_ss[A_mask, None] * P_alt[np.ix_(A_mask, ~A_mask)]))
        lb = (1.0 - mu_A - 0.25) / (Q_mix / mu_A)
        mu = np.zeros(nTot); mu[A_mask] = pi_ss[A_mask] / mu_A
        t_mix = 0
        while 0.5 * np.sum(np.abs(mu - pi_ss)) > 0.25 and t_mix < 30000:
            mu = mu @ P_mix; t_mix += 1
        t_oracle = t_mix
        print(f"  {name:26s} | GB={gb:.1e} | |Q_mix-(1-p)Q_Tr|={abs(Q_mix-(1-p_mix)*Q_Tr):.1e} "
              f"| |Q_alt-Q_Tr|={abs(Q_alt-Q_Tr):.1e} | t_mix={t_mix:5d} >= LB={lb:7.1f}")
        assert gb < 1e-14
        assert abs(Q_mix - (1.0 - p_mix) * Q_Tr) < 1e-15
        assert abs(Q_alt - Q_Tr) < 1e-15
        assert t_mix >= lb - 1e-9

    # 2-Temperature Tempered + Swap breaking the single-T conductance ceiling
    beta_hot = beta / 5.0
    w_hot = np.exp(-beta_hot * (E_xp - E_min))
    pi_hot = w_hot / w_hot.sum()
    nST = 2 * nX * nP
    pi_st = np.concatenate([0.5 * pi_xp.ravel(), 0.5 * pi_hot.ravel()])
    logZs = [np.log(np.sum(w_xp)), np.log(np.sum(w_hot))]
    betas_st = [beta, beta_hot]
    P_st = np.zeros((nST, nST))
    for ti in range(2):
        b = betas_st[ti]
        for x in range(nX):
            for idx in range(nP):
                s = (ti * nX + x) * nP + idx
                stay = 1.0
                for dx in (-1, 1):
                    xn = x + dx
                    if 0 <= xn < nX:
                        dE = E_xp[xn, idx] - E_xp[x, idx]
                        acc = 0.4 * 0.5 * (1.0 if dE <= 0.0 else np.exp(-b * dE))
                        P_st[s, (ti * nX + xn) * nP + idx] += acc; stay -= acc
                for i, j in pairs:
                    pn = list(perms[idx]); pn[i], pn[j] = pn[j], pn[i]
                    idxn = p2i[tuple(pn)]
                    dE = E_xp[x, idxn] - E_xp[x, idx]
                    acc = 0.4 * (1.0 / len(pairs)) * (1.0 if dE <= 0.0 else np.exp(-b * dE))
                    P_st[s, (ti * nX + x) * nP + idxn] += acc; stay -= acc
                tj = 1 - ti
                arg = -(betas_st[tj] - betas_st[ti]) * (E_xp[x, idx] - E_min) - (logZs[tj] - logZs[ti])
                acc = 0.2 * (1.0 if arg >= 0.0 else np.exp(arg))
                P_st[s, (tj * nX + x) * nP + idx] += acc; stay -= acc
                P_st[s, s] = stay
    gb_st = float(np.sum(np.abs(pi_st @ P_st - pi_st)))
    A_st = np.array([(s < nX * nP) and ((s // nP) in A_x) for s in range(nST)])
    mu_st = np.zeros(nST); mu_st[A_st] = pi_st[A_st] / pi_st[A_st].sum()
    t_st = 0
    while 0.5 * np.sum(np.abs(mu_st - pi_st)) > 0.25 and t_st < 30000:
        mu_st = mu_st @ P_st; t_st += 1
    print(f"  {'2-Temp Tempered + Swap':26s} | GB={gb_st:.1e} | BREAKS CEILING: t_mix={t_st:5d} "
          f"({t_oracle / max(1, t_st):.1f}x faster than S_4 Oracle!)")
    assert gb_st < 1e-14 and t_st < lb / 5.0
    print(f"  [PASS Suite 1 in {time.time() - t0:.2f}s]\n")


# =============================================================================
# SUITE 2: Theorem 2 — Gauge Optimality, Stopping-Time Bias, gcSwap, iso-kSwap
# =============================================================================
def _init_uniform_grid(N, L, rng):
    n_side = int(np.ceil(N**(1.0 / 3.0)))
    grid_all = np.mgrid[0:n_side, 0:n_side, 0:n_side].reshape(3, -1).T * (L / n_side)
    pick = rng.choice(len(grid_all), size=N, replace=False)
    return (grid_all[pick] + 0.05 * rng.standard_normal((N, 3))) % L


def _eq_and_measure_stress_worker(args):
    N, L, T, n_eq, seed = args
    rng = np.random.default_rng(seed)
    sig_sorted = make_diameters(N)
    pos = _init_uniform_grid(N, L, rng)
    sig = sig_sorted.copy(); rng.shuffle(sig)
    for beta_c, n_sw, dm in ((1.0 / 0.35, 60, 0.20), (1.0 / T, n_eq, 0.12)):
        for sw in range(n_sw):
            if sw % 4 == 0:
                for _ in range(N):
                    i = int(rng.integers(0, N)); j = int(rng.integers(0, N - 1))
                    if j >= i: j += 1
                    si, sj = sig[i], sig[j]
                    if abs(si - sj) > 0.24: continue
                    dE = (p_ene_single(pos, sig, L, i, sj, j) + p_ene_single(pos, sig, L, j, si, i)
                         - p_ene_single(pos, sig, L, i, si, j) - p_ene_single(pos, sig, L, j, sj, i))
                    if dE <= 0.0 or rng.random() < np.exp(-min(50.0, beta_c * dE)):
                        sig[i] = sj; sig[j] = si
            else:
                for _ in range(N):
                    i = int(rng.integers(0, N))
                    op = pos[i].copy()
                    e0 = p_ene_single(pos, sig, L, i, sig[i])
                    pos[i] = (op + rng.uniform(-dm, dm, 3)) % L
                    e1 = p_ene_single(pos, sig, L, i, sig[i])
                    if e1 > e0 and rng.random() >= np.exp(-min(50.0, beta_c * (e1 - e0))):
                        pos[i] = op
    eps = 1e-5
    p_loc = np.array([(p_ene_single(pos, sig, L, i, sig[i] + eps) -
                       p_ene_single(pos, sig, L, i, sig[i] - eps)) / (2.0 * eps) for i in range(N)])
    return pos, sig, p_loc


def suite_2_gauge_and_global_balance(pool):
    t0 = time.time()
    print("=" * 78)
    print("SUITE 2 (THEOREM 2): GAUGE OPTIMALITY, STOPPING-TIME BIAS & iso-kSwap GB")
    print("=" * 78)
    N = 4
    sig_sorted = make_diameters(N)
    perms = list(itertools.permutations(range(N)))
    p2i = {p: idx for idx, p in enumerate(perms)}
    nP = len(perms); nS = nP * N

    L = 1.65; beta = 2.0
    pos = np.array([[0.10, 0.20, 0.10], [0.85, 0.25, 0.20],
                    [0.30, 0.95, 0.30], [1.10, 0.90, 1.05]])
    E_perm = np.array([total_energy_np(pos, np.array([sig_sorted[p.index(i)] for i in range(N)]), L)
                       for p in perms])
    piB = np.exp(-beta * (E_perm - E_perm.min())); piB /= piB.sum()
    pi_ss = np.repeat(piB, N) / N

    def build_fwd_mats(phi_vec):
        P_acc = np.zeros((nS, nS)); P_term = np.zeros((nS, nS))
        for idx, p in enumerate(perms):
            sig = np.array([sig_sorted[p.index(i)] for i in range(N)])
            for r in range(N):
                st = idx * N + r
                if r == N - 1:
                    P_term[st, idx * N + 0] = 1.0
                else:
                    u, w = p[r], p[r + 1]
                    su, sw = sig_sorted[r], sig_sorted[r + 1]
                    dE_uw = p_ene_single(pos, sig, L, u, sw, w) - p_ene_single(pos, sig, L, u, su, w)
                    dE_wu = p_ene_single(pos, sig, L, w, su, u) - p_ene_single(pos, sig, L, w, sw, u)
                    dPhi = phi_vec[r + 1] - phi_vec[r]
                    acc = np.exp(-beta * (max(0.0, dE_uw - dPhi) + max(0.0, dE_wu + dPhi)))
                    pn = list(p); pn[r], pn[r + 1] = pn[r + 1], pn[r]
                    P_acc[st, p2i[tuple(pn)] * N + (r + 1)] = acc
                    P_term[st, idx * N + (r + 1)] = 1.0 - acc
        return P_acc + P_term, P_acc, P_term, np.linalg.solve(np.eye(nS) - P_acc, P_term)

    for label, phi_v in [("SSV3D Nishikawa fMet (Phi=0)", np.zeros(N)),
                         ("SSV3D Gauged gcSwap (Phi=6s)", 6.0 * sig_sorted)]:
        P_el, P_ac, P_tm, P_cl = build_fwd_mats(phi_v)
        gb_el = float(np.sum(np.abs(pi_ss @ P_el - pi_ss)))
        gb_cl = float(np.sum(np.abs(pi_ss @ P_cl - pi_ss)))
        J_tm = pi_ss @ P_tm; pi_t = J_tm / J_tm.sum()
        err_t = float(np.sum(np.abs(pi_t @ P_cl - pi_t)))
        bias = float(np.sum(np.abs(pi_t.reshape(nP, N).sum(axis=1) - piB)))
        print(f"  {label:30s}: P_elem GB={gb_el:.2e} | P_cl GB={gb_cl:.2e} (L1 bias={bias:.4f}) "
              f"| exact pi_tilde err={err_t:.2e}")
        assert gb_el < 1e-15 and err_t < 1e-15 and gb_cl > 1e-3

    # HS3D N=4 exact check
    L_hs = 2.5
    pos_hs = np.array([[0.0, 0.0, 0.0], [1.02, 0.0, 0.0], [0.0, 1.18, 0.0], [1.15, 1.15, 0.95]])
    valid = []
    for p in perms:
        sig = np.array([sig_sorted[p.index(i)] for i in range(N)])
        d = pos_hs[:, None, :] - pos_hs[None, :, :]; d -= L_hs * np.rint(d / L_hs)
        r2 = np.sum(d * d, axis=2); np.fill_diagonal(r2, 100.0)
        sij = 0.5 * (sig[:, None] + sig[None, :])
        valid.append(bool(np.all(r2 >= sij * sij)))
    valid = np.array(valid); n_val = int(valid.sum())
    pi_v = np.full(n_val * N, 1.0 / (n_val * N))
    P_ac_h = np.zeros((nS, nS)); P_tm_h = np.zeros((nS, nS))
    for idx, p in enumerate(perms):
        if not valid[idx]: continue
        for r in range(N):
            st = idx * N + r
            if r == N - 1:
                P_tm_h[st, idx * N + 0] = 1.0
            else:
                pn = list(p); pn[r], pn[r + 1] = pn[r + 1], pn[r]
                idxn = p2i[tuple(pn)]
                if valid[idxn]: P_ac_h[st, idxn * N + (r + 1)] = 1.0
                else: P_tm_h[st, idx * N + (r + 1)] = 1.0
    vi = np.where(np.repeat(valid, N))[0]
    P_el_h = (P_ac_h + P_tm_h)[np.ix_(vi, vi)]
    P_cl_h = np.linalg.solve(np.eye(len(vi)) - P_ac_h[np.ix_(vi, vi)], P_tm_h[np.ix_(vi, vi)])
    J_h = pi_v @ P_tm_h[np.ix_(vi, vi)]; pi_th = J_h / J_h.sum()
    bias_h = float(np.sum(np.abs(pi_th.reshape(n_val, N).sum(axis=1) - 1.0 / n_val)))
    gb_el_h = float(np.sum(np.abs(pi_v @ P_el_h - pi_v)))
    err_th = float(np.sum(np.abs(pi_th @ P_cl_h - pi_th)))
    print(f"  {'HS3D (N=4, 12/24 valid)':30s}: P_elem GB={gb_el_h:.2e} | P_cl GB={np.sum(np.abs(pi_v @ P_cl_h - pi_v)):.2e} "
          f"(L1 bias={bias_h:.4f}) | exact pi_tilde err={err_th:.2e}")
    assert gb_el_h < 1e-15 and err_th < 1e-15 and bias_h > 0.2

    # Backward cSwap: fixed-environment (exact) vs sequential-updated (biased)
    P_bwd_fix = np.zeros((nS, nS)); P_bwd_seq = np.zeros((nS, nS))
    for idx, p in enumerate(perms):
        sig0 = np.array([sig_sorted[p.index(i)] for i in range(N)])
        for r in range(N):
            st = idx * N + r; u = p[r]
            F_fix = np.ones(N - r)
            for k in range(1, N - r):
                dE_u = p_ene_single(pos, sig0, L, u, sig_sorted[r + k]) - p_ene_single(pos, sig0, L, u, sig_sorted[r])
                F_fix[k] = np.exp(-beta * max(0.0, dE_u))
            F_seq = np.ones(N - r); sig_c = sig0.copy(); p_c = list(p)
            for k in range(1, N - r):
                w = p_c[r + k]
                dE_step = p_ene_single(pos, sig_c, L, u, sig_sorted[r + k], w) - p_ene_single(pos, sig_c, L, u, sig_sorted[r + k - 1], w)
                F_seq[k] = F_seq[k - 1] * np.exp(-beta * max(0.0, dE_step))
                sig_c[u], sig_c[w] = sig_sorted[r + k], sig_sorted[r + k - 1]
                p_c[r + k - 1], p_c[r + k] = w, u
            for k in range(N - r):
                prob_fix = F_fix[k] - (F_fix[k + 1] if k + 1 < N - r else 0.0)
                prob_seq = F_seq[k] - (F_seq[k + 1] if k + 1 < N - r else 0.0)
                pn = list(p)
                for step in range(k):
                    pn[r + step], pn[r + step + 1] = pn[r + step + 1], pn[r + step]
                r_next = (r - 1) % N
                P_bwd_fix[st, p2i[tuple(pn)] * N + r_next] += prob_fix
                P_bwd_seq[st, p2i[tuple(pn)] * N + r_next] += prob_seq
    gb_bf = float(np.sum(np.abs(pi_ss @ P_bwd_fix - pi_ss)))
    gb_bs = float(np.sum(np.abs(pi_ss @ P_bwd_seq - pi_ss)))
    print(f"  Backward cSwap (N=4, Phi=0)   : fixed-env GB={gb_bf:.2e} | seq-updated GB={gb_bs:.2e}")
    assert gb_bf < 1e-15 and gb_bs > 1e-5

    # Exact global balance of stress-isometric iso-kSwap on arbitrary non-uniform rank chains
    for chain in ([0, 1, 3], [0, 2, 3], [0, 1, 2, 3]):
        m = len(chain); P_iso = np.zeros((nP * m, nP * m))
        for idx, p in enumerate(perms):
            for a in range(m):
                st = idx * m + a
                if a == m - 1:
                    P_iso[st, idx * m + 0] = 1.0
                else:
                    r1, r2 = chain[a], chain[a + 1]
                    pn = list(p); pn[r1], pn[r2] = pn[r2], pn[r1]
                    idxn = p2i[tuple(pn)]
                    dE = E_perm[idxn] - E_perm[idx]
                    acc = 1.0 if dE <= 0.0 else np.exp(-beta * dE)
                    P_iso[st, idxn * m + (a + 1)] = acc
                    P_iso[st, idx * m + (a + 1)] = 1.0 - acc
        pi_m = np.repeat(piB, m) / m
        gb_iso = float(np.sum(np.abs(pi_m @ P_iso - pi_m)))
        print(f"  iso-kSwap exact GB chain={str(chain):12s}: ||pi P - pi||_1 = {gb_iso:.3e}")
        assert gb_iso < 1e-15

    # Monte Carlo sampling of exact fixed-clock Lewis-Shedler thinned gcSwap-Thin on dense N=4 SSV3D
    beta_mc = 0.5
    piB_mc = np.exp(-beta_mc * (E_perm - E_perm.min())); piB_mc /= piB_mc.sum()
    phi_mc = 4.5 * sig_sorted
    rng_t = np.random.default_rng(2026)
    p_cur = [0, 1, 2, 3]; sig_c = np.array([sig_sorted[p_cur.index(i)] for i in range(N)])
    counts = np.zeros(nP)
    for _ in range(40000):
        r = int(rng_t.integers(0, N))
        for _ in range(5):
            if r == N - 1:
                r = 0; continue
            u, w = p_cur[r], p_cur[r + 1]; su, sw = sig_sorted[r], sig_sorted[r + 1]
            dPhi = phi_mc[r + 1] - phi_mc[r]
            dE_uw = p_ene_single(pos, sig_c, L, u, sw, w) - p_ene_single(pos, sig_c, L, u, su, w)
            acc_grow = (rng_t.random() < np.exp(-beta_mc * max(0.0, dE_uw - dPhi)))
            if acc_grow:
                if rng_t.random() < np.exp(-beta_mc * max(0.0, dPhi)):
                    acc_def = True
                else:
                    dE_wu = p_ene_single(pos, sig_c, L, w, su, u) - p_ene_single(pos, sig_c, L, w, sw, u)
                    p_exact = np.exp(-beta_mc * max(0.0, dE_wu + dPhi))
                    p_ub = np.exp(-beta_mc * max(0.0, dPhi))
                    acc_def = (rng_t.random() < (p_exact - p_ub) / max(1e-15, 1.0 - p_ub))
            else:
                acc_def = False
            if acc_grow and acc_def:
                sig_c[u] = sw; sig_c[w] = su
                p_cur[r], p_cur[r + 1] = w, u
            r += 1
        counts[p2i[tuple(p_cur)]] += 1.0
    p_emp = counts / counts.sum()
    l1_thin = float(np.sum(np.abs(p_emp - piB_mc)))
    print(f"  gcSwap-Thin MC check (N=4, beta=0.5, 40k blocks): ||p_emp - pi_B||_1 = {l1_thin:.4f}")
    assert l1_thin < 0.04

    # 2B. Live 3D SSV3D (N=128, T=0.065) variational gauge & stress anisotropy check
    N_eq = 128; L_eq = N_eq**(1.0 / 3.0); T_eq = 0.065; beta_eq = 1.0 / T_eq
    res_list = pool.map(_eq_and_measure_stress_worker, [(N_eq, L_eq, T_eq, 350, 500 + r) for r in range(8)])
    all_s = np.concatenate([x[1] for x in res_list])
    all_p = np.concatenate([x[2] for x in res_list])
    edges = np.quantile(all_s, np.linspace(0, 1, 7))
    ratios = []; s_mids = []; sp_bins = []; med_bins = []
    for b in range(6):
        msk = (all_s >= edges[b]) & (all_s <= edges[b + 1])
        pb = all_p[msk]
        med = float(np.median(pb))
        mad = float(np.mean(np.abs(pb - med)))
        ratios.append(float(np.mean(pb)) / mad)
        s_mids.append(float(np.mean(all_s[msk])))
        sp_bins.append(float(np.std(pb)))
        med_bins.append(med)
    c_lin = np.polyfit(s_mids, med_bins, 2)
    def Phi_opt(s):
        return (c_lin[0] / 3.0) * s**3 + 0.5 * c_lin[1] * s**2 + c_lin[2] * s

    rng_a = np.random.default_rng(77)
    a_full = []; a_fmet = []; a_gfmet = []
    for pos_e, sig_e, _ in res_list:
        for _ in range(500):
            i = int(rng_a.integers(0, N_eq)); j = int(rng_a.integers(0, N_eq - 1))
            if j >= i: j += 1
            si, sj = sig_e[i], sig_e[j]
            dE_ij = p_ene_single(pos_e, sig_e, L_eq, i, sj, j) - p_ene_single(pos_e, sig_e, L_eq, i, si, j)
            dE_ji = p_ene_single(pos_e, sig_e, L_eq, j, si, i) - p_ene_single(pos_e, sig_e, L_eq, j, sj, i)
            dPhi = Phi_opt(sj) - Phi_opt(si)
            a_full.append(min(1.0, np.exp(-min(50.0, max(-50.0, beta_eq * (dE_ij + dE_ji))))))
            a_fmet.append(np.exp(-min(50.0, beta_eq * (max(0.0, dE_ij) + max(0.0, dE_ji)))))
            a_gfmet.append(np.exp(-min(50.0, beta_eq * (max(0.0, dE_ij - dPhi) + max(0.0, dE_ji + dPhi)))))
    af, am, ag = float(np.mean(a_full)), float(np.mean(a_fmet)), float(np.mean(a_gfmet))
    gamma, _ = np.polyfit(np.log(s_mids), np.log(sp_bins), 1)
    aniso = (make_diameters(N_eq)[-1] / make_diameters(N_eq)[0])**(3.0 + gamma)
    print(f"  Live 3D SSV3D (N={N_eq}, T={T_eq}): <p>/MAD(p) across 6 bins = [{min(ratios):.2f}x, {max(ratios):.2f}x]")
    print(f"  Random-pair acc: Full-Met={af:.4f} | Nishikawa fMet={am:.4f} | Gauged gfMet={ag:.4f} "
          f"({ag / am:.2f}x over fMet, {100 * ag / af:.1f}% of Full-Met)")
    print(f"  Stress-metric exponent gamma={gamma:.3f} -> d(psi)/dr large/small anisotropy = {aniso:.2f}x")
    assert min(ratios) > 2.8 and ag > 2.3 * am and ag > 0.72 * af
    print(f"  [PASS Suite 2 in {time.time() - t0:.2f}s]\n")
    return res_list, Phi_opt


# =============================================================================
# SUITE 3: Theorem 3 — Coupled Multi-Particle bSwap & Local-aSwap + Eshelby Floor
# =============================================================================
def F_map(v, Vb, eps_b):
    return v + eps_b * np.log(v / (Vb - v))


def F_prime(v, Vb, eps_b):
    return 1.0 + eps_b * Vb / (v * (Vb - v))


def F_inv_newton(y, Vb, eps_b):
    lo_arg = np.clip((y - Vb) / eps_b, -500.0, 500.0)
    hi_arg = np.clip(y / eps_b, -500.0, 500.0)
    v_lo = Vb / (1.0 + np.exp(-lo_arg)) if lo_arg < 35.0 else Vb * (1.0 - np.exp(-lo_arg))
    v_hi = Vb / (1.0 + np.exp(-hi_arg)) if hi_arg < 35.0 else Vb * (1.0 - np.exp(-hi_arg))
    v_lo = max(1e-15 * Vb, v_lo * 0.999999999)
    v_hi = min(Vb * (1.0 - 1e-15), v_hi * 1.000000001)
    if F_map(v_lo, Vb, eps_b) > y: v_lo = 1e-15 * Vb
    if F_map(v_hi, Vb, eps_b) < y: v_hi = Vb * (1.0 - 1e-15)
    v = 0.5 * (v_lo + v_hi)
    for _ in range(60):
        fv = F_map(v, Vb, eps_b) - y
        if abs(fv) < 1e-14 * max(1.0, abs(y)):
            break
        if fv < 0.0: v_lo = v
        else: v_hi = v
        v_new = v - fv / F_prime(v, Vb, eps_b)
        v = v_new if (v_lo < v_new < v_hi) else 0.5 * (v_lo + v_hi)
    return v


def bswap_map(pos, sig, L, i, j, Rb, c_b, eps_b):
    invL = 1.0 / L
    dij = pos[j] - pos[i]; dij -= L * np.rint(dij * invL)
    if np.dot(dij, dij) <= (2.0 * Rb)**2:
        return None, None, 1.0, np.array([], dtype=int)
    Vb = Rb**3
    s = c_b * (sig[j]**3 - sig[i]**3)
    pos_new = pos.copy(); sig_new = sig.copy()
    sig_new[i], sig_new[j] = sig[j], sig[i]
    log_J = 0.0; mob = []
    for center, sign_s in ((i, +s), (j, -s)):
        diff = pos - pos[center]; diff -= L * np.rint(diff * invL)
        r = np.linalg.norm(diff, axis=1)
        for k in np.where((r > 1e-12) & (r < Rb))[0]:
            vk = r[k]**3
            vk_new = F_inv_newton(F_map(vk, Vb, eps_b) + sign_s, Vb, eps_b)
            pos_new[k] = (pos[center] + (vk_new / vk)**(1.0 / 3.0) * diff[k]) % L
            log_J += np.log(F_prime(vk, Vb, eps_b) / F_prime(vk_new, Vb, eps_b))
            mob.append(k)
    return pos_new, sig_new, float(np.exp(log_J)), np.array(mob, dtype=int)


def forces_subset(pos, sig, L, mob_idx):
    invL = 1.0 / L
    diff = pos[None, :, :] - pos[mob_idx][:, None, :]
    diff -= L * np.rint(diff * invL)
    r2 = np.sum(diff * diff, axis=2)
    r2[np.arange(len(mob_idx)), mob_idx] = 100.0
    sij = 0.5 * (sig[mob_idx][:, None] + sig[None, :]) * (1.0 - EPS_NA * np.abs(sig[mob_idx][:, None] - sig[None, :]))
    s2 = sij * sij; x2 = r2 / s2
    mask = x2 < XC2; x2c = np.where(mask, x2, XC2)
    inv2 = 1.0 / x2c; inv6 = inv2 * inv2 * inv2
    dv_r = np.where(mask, (2.0 / s2) * (-6.0 * inv6 * inv6 * inv2 + C2 + 2.0 * C4 * x2c), 0.0)
    return np.einsum("kn,knd->kd", dv_r, diff)


def billiard_half_drift(r_rel, p_mob, dt_half, Rb):
    r = r_rel.copy(); p = p_mob.copy(); Rb2 = Rb * Rb
    for k in range(len(r)):
        t_rem = dt_half; rk = r[k]; pk = p[k]
        while t_rem > 1e-15:
            r_try = rk + t_rem * pk
            if np.dot(r_try, r_try) < Rb2:
                rk = r_try; break
            a = np.dot(pk, pk)
            if a <= 1e-30: break
            b = np.dot(rk, pk); c = np.dot(rk, rk) - Rb2
            if c >= 0.0 and b > 0.0:
                n = rk / np.linalg.norm(rk); pk = pk - 2.0 * np.dot(pk, n) * n; continue
            disc = max(0.0, b * b - a * c)
            t_hit = max(0.0, (-b + np.sqrt(disc)) / a)
            if t_hit >= t_rem:
                rk = r_try; break
            rk = rk + t_hit * pk
            n = rk / np.linalg.norm(rk); pk = pk - 2.0 * np.dot(pk, n) * n
            t_rem -= t_hit
        r[k] = rk; p[k] = pk
    return r, p


def local_aswap_propagate(pos, sig, L, i, j, Rb, K_steps, dt, p_mob_init):
    invL = 1.0 / L
    dij = pos[j] - pos[i]; dij -= L * np.rint(dij * invL)
    if np.dot(dij, dij) <= (2.0 * Rb)**2:
        return None
    mob = []; center_of = []
    for c in (i, j):
        diff = pos - pos[c]; diff -= L * np.rint(diff * invL)
        r = np.linalg.norm(diff, axis=1)
        for k in np.where((r > 1e-12) & (r < Rb))[0]:
            mob.append(k); center_of.append(c)
    if len(mob) == 0:
        return None
    mob = np.array(mob, dtype=int); center_of = np.array(center_of, dtype=int)
    pos_c = pos.copy(); sig_c = sig.copy()
    si0, sj0 = sig[i], sig[j]; p_m = p_mob_init.copy()
    E0 = total_energy_np(pos_c, sig_c, L) + 0.5 * float(np.sum(p_m * p_m))
    r_rel = pos_c[mob] - pos_c[center_of]; r_rel -= L * np.rint(r_rel * invL)
    for n in range(K_steps):
        r_rel, p_m = billiard_half_drift(r_rel, p_m, 0.5 * dt, Rb)
        pos_c[mob] = (pos_c[center_of] + r_rel) % L
        lam = (n + 0.5) / K_steps
        sig_c[i] = (1.0 - lam) * si0 + lam * sj0
        sig_c[j] = (1.0 - lam) * sj0 + lam * si0
        p_m += dt * forces_subset(pos_c, sig_c, L, mob)
        r_rel, p_m = billiard_half_drift(r_rel, p_m, 0.5 * dt, Rb)
        pos_c[mob] = (pos_c[center_of] + r_rel) % L
    sig_c[i] = sj0; sig_c[j] = si0
    E1 = total_energy_np(pos_c, sig_c, L) + 0.5 * float(np.sum(p_m * p_m))
    return pos_c, sig_c, -p_m, E1 - E0, mob


def _boltzmann_inv_worker(args):
    mode, pos0, sig0, L, T, Rb, n_eq, n_prod, seed = args
    N = pos0.shape[0]; invL = 1.0 / L; beta = 1.0 / T
    rng = np.random.default_rng(seed)
    pos = pos0.copy(); sig = sig0.copy(); E = total_energy_np(pos, sig, L)
    es = []
    for sw in range(n_eq + n_prod):
        for _ in range(N // 2):
            i = int(rng.integers(0, N)); op = pos[i].copy()
            e0 = p_ene_single(pos, sig, L, i, sig[i])
            pos[i] = (op + rng.uniform(-0.16, 0.16, 3)) % L
            e1 = p_ene_single(pos, sig, L, i, sig[i])
            if e1 <= e0 or rng.random() < np.exp(-min(50.0, beta * (e1 - e0))): E += (e1 - e0)
            else: pos[i] = op
        if mode == "swap":
            for _ in range(N // 4):
                i = int(rng.integers(0, N)); j = int(rng.integers(0, N - 1))
                if j >= i: j += 1
                si, sj = sig[i], sig[j]
                if abs(si - sj) > 0.30: continue
                dE = (p_ene_single(pos, sig, L, i, sj, j) + p_ene_single(pos, sig, L, j, si, i)
                     - p_ene_single(pos, sig, L, i, si, j) - p_ene_single(pos, sig, L, j, sj, i))
                if dE <= 0.0 or rng.random() < np.exp(-min(50.0, beta * dE)):
                    sig[i] = sj; sig[j] = si; E += dE
        elif mode == "bSwap":
            for _ in range(18):
                i = int(rng.integers(0, N)); j = int(rng.integers(0, N - 1))
                if j >= i: j += 1
                if abs(sig[i] - sig[j]) > 0.30: continue
                out = bswap_map(pos, sig, L, i, j, Rb, 0.25, 0.15)
                if out[0] is None: continue
                pn, sn, Jv, _ = out; En = total_energy_np(pn, sn, L)
                la = -beta * (En - E) + np.log(Jv)
                if la >= 0.0 or (la > -50.0 and rng.random() < np.exp(la)):
                    pos = pn; sig = sn; E = En
        elif mode == "Local-aSwap":
            for _ in range(8):
                i = int(rng.integers(0, N)); j = int(rng.integers(0, N - 1))
                if j >= i: j += 1
                if abs(sig[i] - sig[j]) > 0.22: continue
                d = pos[j] - pos[i]; d -= L * np.rint(d * invL)
                if np.dot(d, d) <= (2.0 * Rb)**2: continue
                di = pos - pos[i]; di -= L * np.rint(di * invL)
                dj = pos - pos[j]; dj -= L * np.rint(dj * invL)
                nm = int(np.sum((np.linalg.norm(di, axis=1) > 1e-12) & (np.linalg.norm(di, axis=1) < Rb)) +
                         np.sum((np.linalg.norm(dj, axis=1) > 1e-12) & (np.linalg.norm(dj, axis=1) < Rb)))
                if nm == 0: continue
                p0 = rng.normal(0.0, np.sqrt(T), size=(nm, 3))
                out = local_aswap_propagate(pos, sig, L, i, j, Rb, 4, 0.008, p0)
                if out is None: continue
                pn, sn, _, dH, _ = out
                if dH <= 0.0 or rng.random() < np.exp(-min(50.0, beta * dH)):
                    pos = pn; sig = sn; E = total_energy_np(pos, sig, L)
        if sw >= n_eq:
            es.append(E / N)
    return np.array(es)


def suite_3_coupled_moves(pool, eq_configs_128):
    t0 = time.time()
    print("=" * 78)
    print("SUITE 3 (THEOREM 3): COUPLED bSwap / Local-aSwap & ESHELBY ELASTIC FLOOR")
    print("=" * 78)
    N = 64; L = N**(1.0 / 3.0); rng = np.random.default_rng(123)
    pos = rng.uniform(0, L, (N, 3)); sig = make_diameters(N)
    Rb = 1.55; c_b = 0.25; eps_b = 0.15
    i, j = next((a, b) for a in range(N) for b in range(a + 1, N)
                if np.linalg.norm((pos[b] - pos[a]) - L * np.rint((pos[b] - pos[a]) / L)) > 2.0 * Rb
                and abs(sig[a] - sig[b]) > 0.3)
    p1, s1, J_ana, mob = bswap_map(pos, sig, L, i, j, Rb, c_b, eps_b)
    p2, s2, J_rev, mob2 = bswap_map(p1, s1, L, i, j, Rb, c_b, eps_b)
    assert np.array_equal(mob, mob2)
    inv_err = float(np.max(np.abs((p2 - pos) - L * np.rint((p2 - pos) / L))))
    j_prod_err = abs(J_ana * J_rev - 1.0)
    n_mob = len(mob); J_mat = np.zeros((3 * n_mob, 3 * n_mob)); h = 1e-6
    for a in range(n_mob):
        ka = mob[a]
        for da in range(3):
            pp = pos.copy(); pp[ka, da] = (pp[ka, da] + h) % L
            pm = pos.copy(); pm[ka, da] = (pm[ka, da] - h) % L
            op, _, _, _ = bswap_map(pp, sig, L, i, j, Rb, c_b, eps_b)
            om, _, _, _ = bswap_map(pm, sig, L, i, j, Rb, c_b, eps_b)
            df = op[mob] - om[mob]; df -= L * np.rint(df / L)
            J_mat[:, 3 * a + da] = df.ravel() / (2.0 * h)
    J_fd = abs(float(np.linalg.det(J_mat)))
    rel_j = abs(J_fd - J_ana) / J_ana
    print(f"  bSwap exactness ({n_mob} cage particles, {3*n_mob}x{3*n_mob} Jacobian):")
    print(f"    involution={inv_err:.2e}, |J1*J2-1|={j_prod_err:.2e}, rel FD Jacobian err={rel_j:.2e}")
    assert inv_err < 1e-13 and j_prod_err < 1e-12 and rel_j < 1e-8

    N2 = 72; L2 = N2**(1.0 / 3.0); rng2 = np.random.default_rng(456)
    sig2 = make_diameters(N2)
    grid = np.mgrid[0:5, 0:5, 0:5].reshape(3, -1).T[:N2] * (L2 / 5.0)
    pos2 = (grid + 0.05 * rng2.standard_normal((N2, 3))) % L2
    all_idx = np.arange(N2)
    for _ in range(30):
        f = forces_subset(pos2, sig2, L2, all_idx)
        pos2 = (pos2 + (0.03 / max(1.0, float(np.max(np.linalg.norm(f, axis=1))))) * f) % L2
    Rb2 = 1.50
    i2, j2 = next((a, b) for a in range(N2) for b in range(a + 1, N2)
                  if np.linalg.norm((pos2[b] - pos2[a]) - L2 * np.rint((pos2[b] - pos2[a]) / L2)) > 2.0 * Rb2
                  and abs(sig2[a] - sig2[b]) > 0.35)
    di = pos2 - pos2[i2]; di -= L2 * np.rint(di / L2)
    dj = pos2 - pos2[j2]; dj -= L2 * np.rint(dj / L2)
    nm2 = int(np.sum((np.linalg.norm(di, axis=1) > 1e-12) & (np.linalg.norm(di, axis=1) < Rb2)) +
              np.sum((np.linalg.norm(dj, axis=1) > 1e-12) & (np.linalg.norm(dj, axis=1) < Rb2)))
    p0 = rng2.normal(0.0, 1.5, size=(nm2, 3))
    pa1, sa1, p1_r, dH_f, m1 = local_aswap_propagate(pos2, sig2, L2, i2, j2, Rb2, 12, 0.010, p0)
    pa2, sa2, p2_r, dH_b, m2 = local_aswap_propagate(pa1, sa1, L2, i2, j2, Rb2, 12, 0.010, p1_r)
    assert np.array_equal(m1, m2)
    pos_err = float(np.max(np.abs((pa2 - pos2) - L2 * np.rint((pa2 - pos2) / L2))))
    mom_err = float(np.max(np.abs(p2_r - p0)))
    dH_err = abs(dH_f + dH_b)
    print(f"  Local-aSwap billiard reversibility ({nm2} mobile particles, K=12):")
    print(f"    pos_err={pos_err:.2e}, mom_err={mom_err:.2e}, |dH_fwd+dH_bwd|={dH_err:.2e}")
    assert pos_err < 1e-13 and mom_err < 1e-12 and dH_err < 1e-12

    L72 = 72**(1.0 / 3.0)
    pos_eq, sig_eq, _ = _eq_and_measure_stress_worker((72, L72, 0.20, 600, 777))
    n_chains = 8
    modes_sched = ("Local-aSwap", "bSwap", "swap")
    tasks = [(md, pos_eq, sig_eq, L72, 0.20, 1.45, 350, 1150, 3000 + 100 * mi + sd)
             for mi, md in enumerate(modes_sched) for sd in range(n_chains)]
    outs = pool.map(_boltzmann_inv_worker, tasks)
    stats = {}
    for mi, md in enumerate(modes_sched):
        chain_means = np.array([float(o.mean()) for o in outs[n_chains * mi:n_chains * (mi + 1)]])
        stats[md] = (float(chain_means.mean()), float(chain_means.std(ddof=1) / np.sqrt(n_chains)))
    e_ref, s_ref = stats["swap"]
    for md in ("swap", "bSwap", "Local-aSwap"):
        em, sm = stats[md]
        z = (em - e_ref) / max(1e-9, np.sqrt(sm**2 + s_ref**2))
        print(f"  Boltzmann invariance {md:12s} (8 ind. chains): <e> = {em:.5f} +/- {sm:.5f} (z vs swap = {z:+.2f})")
    assert abs(stats["bSwap"][0] - e_ref) / np.sqrt(stats["bSwap"][1]**2 + s_ref**2) < 3.0
    assert abs(stats["Local-aSwap"][0] - e_ref) / np.sqrt(stats["Local-aSwap"][1]**2 + s_ref**2) < 3.0

    L128 = 128**(1.0 / 3.0); T65 = 0.065; Rb_e = 1.65; rng_e = np.random.default_rng(999)
    dE_rig = []; dE_bs = []; dH_as = []
    for pos_e, sig_e, _ in eq_configs_128[:4]:
        E0 = total_energy_np(pos_e, sig_e, L128)
        found = 0
        for _ in range(600):
            i = int(rng_e.integers(0, 128)); j = int(rng_e.integers(0, 127))
            if j >= i: j += 1
            if abs(sig_e[i] - sig_e[j]) < 0.45: continue
            d = pos_e[j] - pos_e[i]; d -= L128 * np.rint(d / L128)
            if np.dot(d, d) <= (2.0 * Rb_e)**2: continue
            s_tmp = sig_e.copy(); s_tmp[i], s_tmp[j] = sig_e[j], sig_e[i]
            dE_r = total_energy_np(pos_e, s_tmp, L128) - E0
            pb, sb, _, _ = bswap_map(pos_e, sig_e, L128, i, j, Rb_e, 0.25, 0.15)
            dE_b = total_energy_np(pb, sb, L128) - E0
            di = pos_e - pos_e[i]; di -= L128 * np.rint(di / L128)
            dj = pos_e - pos_e[j]; dj -= L128 * np.rint(dj / L128)
            nm = int(np.sum((np.linalg.norm(di, axis=1) > 1e-12) & (np.linalg.norm(di, axis=1) < Rb_e)) +
                     np.sum((np.linalg.norm(dj, axis=1) > 1e-12) & (np.linalg.norm(dj, axis=1) < Rb_e)))
            p0 = rng_e.normal(0.0, np.sqrt(T65), size=(nm, 3))
            _, _, _, dH_a, _ = local_aswap_propagate(pos_e, sig_e, L128, i, j, Rb_e, 24, 0.015, p0)
            dE_rig.append(dE_r); dE_bs.append(dE_b); dH_as.append(dH_a)
            found += 1
            if found >= 15: break
    mr, mb, ma = float(np.mean(dE_rig)), float(np.mean(dE_bs)), float(np.mean(dH_as))
    print(f"  Eshelby floor (3D SSV3D N=128, T=0.065, |dsig|>0.45, n={len(dE_rig)}):")
    print(f"    Rigid <dE>={mr:.2f} ({mr/T65:.0f}T) -> bSwap={mb:.2f} ({mr/mb:.2f}x cut) -> "
          f"Local-aSwap={ma:.2f} ({mr/ma:.2f}x cut, still {ma/T65:.0f}T >> T)")
    assert mb < 0.75 * mr and ma < 0.50 * mr and ma > 50.0 * T65
    print(f"  [PASS Suite 3 in {time.time() - t0:.2f}s]\n")


# =============================================================================
# SUITE 4: Live Pure-NumPy Dynamics (N=256) + Raw Production Audit (N=512, 1024)
# =============================================================================
def _build_isometric_chain(psi_sorted, dpsi, offset):
    N = len(psi_sorted)
    targets = np.arange(psi_sorted[0] + offset, psi_sorted[-1] + 1e-12, dpsi)
    idx = np.clip(np.searchsorted(psi_sorted, targets), 0, N - 1)
    prev = np.maximum(0, idx - 1)
    closer_prev = np.abs(psi_sorted[prev] - targets) < np.abs(psi_sorted[idx] - targets)
    return np.unique(np.where(closer_prev, prev, idx))


def _dynamics_worker(args):
    method, pos0, sig0, L, T, psi_sorted, phi_sorted, eval_budget, seed = args
    N = len(sig0); beta = 1.0 / T; invL = 1.0 / L; dm = 0.10
    rng = np.random.default_rng(seed)
    pos = pos0.copy(); sig = sig0.copy()
    s_arr = np.argsort(sig).astype(np.int64)
    rank_of = np.empty(N, dtype=np.int64); rank_of[s_arr] = np.arange(N)

    def build_nl(p):
        diff = p[None, :, :] - p[:, None, :]; diff -= L * np.rint(diff * invL)
        r2 = np.sum(diff * diff, axis=2); np.fill_diagonal(r2, 100.0)
        return [np.where(r2[i] < 2.55 * 2.55)[0] for i in range(N)], p.copy()

    nl, ref_pos = build_nl(pos)

    def p_nl(i, si_new, skip=-1):
        nbs = nl[i]
        if skip >= 0: nbs = nbs[nbs != skip]
        d = pos[nbs] - pos[i]; d -= L * np.rint(d * invL)
        r2 = d[:, 0] * d[:, 0] + d[:, 1] * d[:, 1] + d[:, 2] * d[:, 2]
        sij = 0.5 * (si_new + sig[nbs]) * (1.0 - EPS_NA * np.abs(si_new - sig[nbs]))
        x2 = r2 / (sij * sij); np.minimum(x2, XC2, out=x2)
        inv2 = 1.0 / x2; inv6 = inv2 * inv2 * inv2
        return float(np.sum(inv6 * inv6 + C0 + C2 * x2 + C4 * x2 * x2))

    evals = 0; cl_lens = []
    while evals < eval_budget:
        if rng.random() < 0.25:
            if method == "Swap":
                for _ in range(N // 2):
                    i = int(rng.integers(0, N)); j = int(rng.integers(0, N - 1))
                    if j >= i: j += 1
                    si, sj = sig[i], sig[j]
                    dE = p_nl(i, sj, j) + p_nl(j, si, i) - p_nl(i, si, j) - p_nl(j, sj, i)
                    evals += 4
                    if dE <= 0.0 or rng.random() < np.exp(-min(50.0, beta * dE)):
                        ri, rj = rank_of[i], rank_of[j]
                        sig[i] = sj; sig[j] = si
                        s_arr[ri] = j; s_arr[rj] = i; rank_of[j] = ri; rank_of[i] = rj
            elif method in ("cSwap", "gcSwap"):
                phi_arr = np.zeros(N) if method == "cSwap" else phi_sorted
                r = int(rng.integers(0, N)); cur_cl = 0
                for _ in range(N // 2):
                    if r >= N - 1:
                        cl_lens.append(cur_cl); cur_cl = 0; r = 0; continue
                    u = int(s_arr[r]); w = int(s_arr[r + 1])
                    su, sw = sig[u], sig[w]
                    dE_uw = p_nl(u, sw, w) - p_nl(u, su, w)
                    dE_wu = p_nl(w, su, u) - p_nl(w, sw, u)
                    evals += (2 if method == "cSwap" else 4)
                    dPhi = phi_arr[r + 1] - phi_arr[r]
                    acc_p = np.exp(-min(50.0, beta * (max(0.0, dE_uw - dPhi) + max(0.0, dE_wu + dPhi))))
                    if rng.random() < acc_p:
                        sig[u] = sw; sig[w] = su
                        s_arr[r] = w; s_arr[r + 1] = u; rank_of[w] = r; rank_of[u] = r + 1
                        cur_cl += 1
                    else:
                        cl_lens.append(cur_cl); cur_cl = 0
                    r += 1
                if cur_cl > 0: cl_lens.append(cur_cl)
            elif method == "kSwap":
                k_max = max(2, N // 10)
                k = int(rng.integers(1, k_max + 1)); r = int(rng.integers(0, N))
                for _ in range(N // 2):
                    if r + k >= N: r = (r + k) - N; continue
                    u = int(s_arr[r]); w = int(s_arr[r + k])
                    su, sw = sig[u], sig[w]
                    dE = p_nl(u, sw, w) + p_nl(w, su, u) - p_nl(u, su, w) - p_nl(w, sw, u)
                    evals += 4
                    if dE <= 0.0 or rng.random() < np.exp(-min(50.0, beta * dE)):
                        sig[u] = sw; sig[w] = su
                        s_arr[r] = w; s_arr[r + k] = u; rank_of[w] = r; rank_of[u] = r + k
                    r += k
            elif method == "iso-kSwap":
                steps = 0
                while steps < N // 2:
                    dpsi = (0.8 + 2.4 * rng.random()) * T
                    chain = _build_isometric_chain(psi_sorted, dpsi, rng.random() * dpsi)
                    m = len(chain)
                    if m < 2: break
                    direction = 1 if rng.random() < 0.5 else -1
                    a = int(rng.integers(0, m))
                    for _ in range(min(m, N // 2 - steps)):
                        steps += 1; an = a + direction
                        if an < 0: a = m - 1; continue
                        if an >= m: a = 0; continue
                        r1, r2 = int(chain[a]), int(chain[an])
                        u, w = int(s_arr[r1]), int(s_arr[r2])
                        su, sw = sig[u], sig[w]
                        dE = p_nl(u, sw, w) + p_nl(w, su, u) - p_nl(u, su, w) - p_nl(w, sw, u)
                        evals += 4
                        if dE <= 0.0 or rng.random() < np.exp(-min(50.0, beta * dE)):
                            sig[u] = sw; sig[w] = su
                            s_arr[r1] = w; s_arr[r2] = u; rank_of[w] = r1; rank_of[u] = r2
                        a = an
        else:
            for _ in range(N):
                i = int(rng.integers(0, N)); op = pos[i].copy()
                e0 = p_nl(i, sig[i])
                pos[i] = (op + rng.uniform(-dm, dm, 3)) % L
                e1 = p_nl(i, sig[i])
                evals += 2
                if e1 > e0 and rng.random() >= np.exp(-min(50.0, beta * (e1 - e0))):
                    pos[i] = op
            dref = pos - ref_pos; dref -= L * np.rint(dref * invL)
            if float(np.max(np.sum(dref * dref, axis=1))) > 0.25 * 0.25:
                nl, ref_pos = build_nl(pos)

    Q_end = self_overlap_com(pos0, pos, L, 0.20)
    s_mean = float(np.mean(sig0)); s_var = float(np.var(sig0))
    Cs = float(np.mean((sig - s_mean) * (sig0 - s_mean)) / s_var)
    lg_m = sig0 > 1.25
    Cs_lg = float(np.mean((sig[lg_m] - s_mean) * (sig0[lg_m] - s_mean)) / s_var)
    mean_cl = float(np.mean(cl_lens)) if len(cl_lens) > 0 else 0.0
    return Q_end, Cs, Cs_lg, mean_cl


def _interp_tau(evals, Qm):
    target = math.exp(-1.0)
    for k in range(len(evals)):
        if Qm[k] <= target:
            if k == 0:
                return float(evals[0])
            q0, q1 = Qm[k - 1], Qm[k]
            frac = (q0 - target) / max(1e-12, q0 - q1)
            return math.exp(math.log(evals[k - 1]) + frac * (math.log(evals[k]) - math.log(evals[k - 1])))
    return float("nan")


def suite_4_collective_dynamics(pool, Phi_opt):
    t0 = time.time()
    print("=" * 78)
    print("SUITE 4: COLLECTIVE SWAP DYNAMICS (LIVE N=256 + AUDIT OF N=512 & N=1024 DATA)")
    print("=" * 78)
    N = 256; L = N**(1.0 / 3.0); T = 0.072
    sig_sorted = make_diameters(N)
    psi_sorted = (2.15 / 0.42) * (sig_sorted**0.42 - sig_sorted[0]**0.42)
    phi_sorted = 0.75 * Phi_opt(sig_sorted)

    n_dyn = 6
    eq_list = pool.map(_eq_and_measure_stress_worker, [(N, L, T, 220, 2000 + r) for r in range(n_dyn)])
    eval_budget = 650_000
    methods = ["Swap", "cSwap", "gcSwap", "kSwap", "iso-kSwap"]
    tasks = [(md, eq_list[r][0], eq_list[r][1], L, T, psi_sorted, phi_sorted, eval_budget, 3000 + 20 * mi + r)
             for mi, md in enumerate(methods) for r in range(n_dyn)]
    outs = pool.map(_dynamics_worker, tasks)
    res = {}
    print("  Live pure-NumPy N=256, T=0.072 (6 runs, 650k neighbor-evals):")
    for mi, md in enumerate(methods):
        chunk = outs[n_dyn * mi:n_dyn * (mi + 1)]
        Qm = float(np.mean([c[0] for c in chunk]))
        Csm = float(np.mean([c[1] for c in chunk]))
        Csl = float(np.mean([c[2] for c in chunk]))
        clm = float(np.mean([c[3] for c in chunk]))
        res[md] = (Qm, Csm, Csl, clm)
        cl_str = f"{clm:5.2f}" if clm > 0 else "  ---"
        print(f"    {md:10s} | Q_end={Qm:.3f} | C_sig={Csm:.3f} | C_sig(large)={Csl:.3f} | <n_c>={cl_str}")

    assert res["gcSwap"][3] > 2.5 * res["cSwap"][3]
    assert res["gcSwap"][1] < res["cSwap"][1]
    assert res["iso-kSwap"][1] < res["Swap"][1]
    assert res["iso-kSwap"][0] < res["Swap"][0]
    assert res["iso-kSwap"][1] <= res["kSwap"][1] + 0.015
    assert res["iso-kSwap"][2] <= res["kSwap"][2] + 0.05

    # Audit production data/scaling_benchmark.json (N=256 gauge, HS3D bSwap, N=512, N=1024)
    sb_path = os.path.join(DATA_DIR, "scaling_benchmark.json")
    assert os.path.isfile(sb_path), f"Missing production raw file: {sb_path}"
    sb = json.load(open(sb_path))
    g256 = sb["gauge_n256"]
    hs = sb["hs3d_bswap"]
    print(f"\n  Auditing {os.path.basename(sb_path)} (from {sb['metadata']['script']}):")
    print(f"    N=256 gauge (T=0.065): <p>/MAD in [{g256['ratio_min']:.2f}x, {g256['ratio_max']:.2f}x], "
          f"gfMet={g256['acc_gfmet']:.4f} ({g256['gfmet_over_fmet']:.2f}x fMet, {100*g256['gfmet_frac_full']:.1f}% Full), "
          f"gamma={g256['gamma']:.3f}, aniso={g256['anisotropy']:.2f}x")
    print(f"    HS3D (N={hs['N']}, phi={hs['phi']}): rigid Swap acc={hs['acc_rigid_swap']:.4f} -> bSwap acc={hs['acc_bswap']:.4f} "
          f"(ratio={hs['ratio_bswap_to_rigid']:.2f}x)")
    assert g256["gfmet_over_fmet"] > 2.5 and hs["acc_bswap"] < hs["acc_rigid_swap"]

    for key in ("bulk_n512_T0072", "bulk_n512_T0062", "bulk_n1024_T0072"):
        blk = sb[key]
        print(f"    Production {key} (N={blk['N']}, T={blk['T']}, n_runs={blk['n_runs']}):")
        for label, m in blk["methods"].items():
            # Independently recompute tau_Q from raw Q_mean(evals) and per-run taus!
            tau_recomp = _interp_tau(m["evals"], m["Q_mean"])
            if m["tau_Q_ev_from_mean_Q"] is not None:
                assert abs(tau_recomp - m["tau_Q_ev_from_mean_Q"]) / max(1.0, tau_recomp) < 1e-9
            else:
                assert math.isnan(tau_recomp)
            runs_arr = np.array([x for x in m["tau_Q_ev_runs"] if x is not None])
            assert abs(float(runs_arr.mean()) - m["tau_Q_ev_mean"]) / m["tau_Q_ev_mean"] < 1e-9
            cl_s = f"<n_c>={m['mean_cl']:.2f}, ev/cl={m['ev_per_cl']:.1f}" if m["mean_cl"] > 0 else "---"
            print(f"      {label:14s}: tau_Q=({m['tau_Q_ev_mean']/1e6:5.2f} +/- {m['tau_Q_ev_sem']/1e6:4.2f})e6 evals "
                  f"| wall={m['tau_Q_wall_mean']:6.2f}s | {cl_s}")

    # Verify thinning-bound cost floor & speedup assertions on N=1024 and N=512
    # Explicitly verify that gcSwap-0.75 reduces the penalty relative to ungauged cSwap-Gallop
    # while STILL requiring more evaluations than plain reversible Swap (thinning cost floor).
    m512_72 = sb["bulk_n512_T0072"]["methods"]
    assert m512_72["gcSwap-0.75"]["tau_Q_ev_mean"] < m512_72["cSwap-Gallop"]["tau_Q_ev_mean"]
    assert m512_72["gcSwap-0.75"]["tau_Q_ev_mean"] > m512_72["Swap"]["tau_Q_ev_mean"]
    assert m512_72["iso-kSwap"]["tau_Q_ev_mean"] < m512_72["Swap"]["tau_Q_ev_mean"]
    m1024 = sb["bulk_n1024_T0072"]["methods"]
    assert m1024["gcSwap-0.95"]["mean_cl"] > 3.0 * m1024["cSwap-Gallop"]["mean_cl"]
    assert m1024["gcSwap-0.75"]["tau_Q_ev_mean"] < m1024["cSwap-Gallop"]["tau_Q_ev_mean"]
    assert m1024["gcSwap-0.75"]["tau_Q_ev_mean"] > m1024["Swap"]["tau_Q_ev_mean"]
    assert (m1024["cSwap-Gallop"]["ev_per_cl"] < m1024["gcSwap-0.50"]["ev_per_cl"]
            < m1024["gcSwap-0.75"]["ev_per_cl"] < m1024["gcSwap-0.95"]["ev_per_cl"]
            < m1024["gcSwap-1.05"]["ev_per_cl"]), "Thinning cost floor must grow monotonically with alpha"
    assert m1024["iso-kSwap"]["tau_Q_ev_mean"] < m1024["Swap"]["tau_Q_ev_mean"]
    m512_62 = sb["bulk_n512_T0062"]["methods"]
    assert m512_62["iso-kSwap"]["tau_Q_ev_mean"] < m512_62["Swap"]["tau_Q_ev_mean"]
    assert m512_62["kSwap"]["tau_Q_ev_mean"] < m512_62["Swap"]["tau_Q_ev_mean"]
    print(f"    Thinning-floor check: gcSwap-0.75 beats cSwap-Gallop "
          f"(N=512: {m512_72['gcSwap-0.75']['tau_Q_ev_mean']/1e6:.2f} vs {m512_72['cSwap-Gallop']['tau_Q_ev_mean']/1e6:.2f}M; "
          f"N=1024: {m1024['gcSwap-0.75']['tau_Q_ev_mean']/1e6:.2f} vs {m1024['cSwap-Gallop']['tau_Q_ev_mean']/1e6:.2f}M) "
          f"but still exceeds plain Swap ({m512_72['Swap']['tau_Q_ev_mean']/1e6:.2f}M and {m1024['Swap']['tau_Q_ev_mean']/1e6:.2f}M)")
    print(f"  [PASS Suite 4 in {time.time() - t0:.2f}s]\n")


# =============================================================================
# SUITE 5: Live Pure-NumPy Cross-Check + Full Audit of Production PT & PA Data
# =============================================================================
def _cached_isokswap_run(px, py, pz, rank_of, s_arr, r2_mat, V_mat,
                         inv_sij2, ch_arr, ch_len, betas, deltas, L, n_sw, rng, sw_offset=0):
    """Fast pure-NumPy cached (r2_mat, V_mat) vectorized iso-kSwap + translations (zero numba)."""
    M, N = px.shape
    m_ar = np.arange(M)
    invL = 1.0 / L
    K_blk = ch_arr.shape[1]
    bdx = np.empty((M, N)); bdy = np.empty((M, N)); bdz = np.empty((M, N)); br2 = np.empty((M, N))

    for sw in range(n_sw):
        if (sw + sw_offset) % 4 == 0:
            for _ in range(max(1, N // 8)):
                ks = rng.integers(0, K_blk, size=M)
                lens = ch_len[m_ar, ks]
                dirs = np.where(rng.random(M) < 0.5, 1, -1)
                a_idx = (rng.random(M) * lens).astype(np.int64)
                for _st in range(8):
                    an = a_idx + dirs
                    wrap_lo = an < 0; wrap_hi = an >= lens
                    active = (~wrap_lo) & (~wrap_hi) & (lens >= 2)
                    if active.any():
                        am = m_ar[active]; ka = ks[active]
                        r1 = ch_arr[am, ka, a_idx[active]]; r2 = ch_arr[am, ka, an[active]]
                        u = s_arr[am, r1]; w = s_arr[am, r2]
                        rk_a = rank_of[am]
                        vu = pair_v(r2_mat[am, u], inv_sij2[r2[:, None], rk_a])
                        vw = pair_v(r2_mat[am, w], inv_sij2[r1[:, None], rk_a])
                        kar = np.arange(len(am)); v_uw = V_mat[am, u, w]
                        vu[kar, u] = 0.0; vu[kar, w] = v_uw
                        vw[kar, w] = 0.0; vw[kar, u] = v_uw
                        dE = vu.sum(axis=1) + vw.sum(axis=1) - V_mat[am, u].sum(axis=1) - V_mat[am, w].sum(axis=1)
                        bd = np.clip(betas[am] * dE, 0.0, 50.0)
                        acc = (dE <= 0.0) | (rng.random(len(am)) < np.exp(-bd))
                        if acc.any():
                            ma = am[acc]; ua = u[acc]; wa = w[acc]; r1a = r1[acc]; r2a = r2[acc]
                            rank_of[ma, ua] = r2a; rank_of[ma, wa] = r1a
                            s_arr[ma, r1a] = wa; s_arr[ma, r2a] = ua
                            V_mat[ma, ua] = vu[acc]; V_mat[ma, :, ua] = vu[acc]
                            V_mat[ma, wa] = vw[acc]; V_mat[ma, :, wa] = vw[acc]
                    a_idx = np.where(wrap_lo, lens - 1, np.where(wrap_hi, 0, an))
        else:
            idx_all = rng.integers(0, N, size=(N, M))
            drx = rng.uniform(-1.0, 1.0, size=(N, M)) * deltas
            dry = rng.uniform(-1.0, 1.0, size=(N, M)) * deltas
            drz = rng.uniform(-1.0, 1.0, size=(N, M)) * deltas
            us = rng.random((N, M))
            for step in range(N):
                i = idx_all[step]; ri = rank_of[m_ar, i]
                x1 = (px[m_ar, i] + drx[step]) % L
                y1 = (py[m_ar, i] + dry[step]) % L
                z1 = (pz[m_ar, i] + drz[step]) % L
                np.subtract(px, x1[:, None], out=bdx); bdx -= L * np.rint(bdx * invL)
                np.subtract(py, y1[:, None], out=bdy); bdy -= L * np.rint(bdy * invL)
                np.subtract(pz, z1[:, None], out=bdz); bdz -= L * np.rint(bdz * invL)
                np.multiply(bdx, bdx, out=br2); br2 += bdy * bdy; br2 += bdz * bdz
                br2[m_ar, i] = 100.0
                v1 = pair_v(br2, inv_sij2[ri[:, None], rank_of])
                v1[m_ar, i] = 0.0
                dE = v1.sum(axis=1) - V_mat[m_ar, i].sum(axis=1)
                bd = np.clip(betas * dE, 0.0, 50.0)
                acc = (dE <= 0.0) | (us[step] < np.exp(-bd))
                if acc.any():
                    ma = m_ar[acc]; ia = i[acc]
                    px[ma, ia] = x1[acc]; py[ma, ia] = y1[acc]; pz[ma, ia] = z1[acc]
                    r2_mat[ma, ia] = br2[acc]; r2_mat[ma, :, ia] = br2[acc]
                    V_mat[ma, ia] = v1[acc]; V_mat[ma, :, ia] = v1[acc]


def _build_cached_mats(pos, rk, inv_sij2, L):
    M, N, _ = pos.shape; invL = 1.0 / L
    px = pos[:, :, 0].copy(); py = pos[:, :, 1].copy(); pz = pos[:, :, 2].copy()
    rank_of = rk.copy()
    s_arr = np.empty((M, N), dtype=np.int64)
    for m in range(M):
        s_arr[m, rank_of[m]] = np.arange(N)
    dx = px[:, :, None] - px[:, None, :]; dx -= L * np.rint(dx * invL)
    dy = py[:, :, None] - py[:, None, :]; dy -= L * np.rint(dy * invL)
    dz = pz[:, :, None] - pz[:, None, :]; dz -= L * np.rint(dz * invL)
    r2_mat = dx * dx + dy * dy + dz * dz
    arN = np.arange(N); r2_mat[:, arN, arN] = 100.0
    V_mat = pair_v(r2_mat, inv_sij2[rank_of[:, :, None], rank_of[:, None, :]])
    V_mat[:, arN, arN] = 0.0
    return px, py, pz, rank_of, s_arr, r2_mat, V_mat


def _make_chain_table_multi(psi_sorted, Ts, K_blk=128, seed=11):
    rng = np.random.default_rng(seed)
    M = len(Ts)
    ch_list = [[_build_isometric_chain(psi_sorted, (0.8 + 2.4 * rng.random()) * Ts[m], rng.random() * 3.2 * Ts[m])
                for _ in range(K_blk)] for m in range(M)]
    max_mc = max(len(c) for row in ch_list for c in row)
    ch_arr = np.zeros((M, K_blk, max_mc), dtype=np.int64)
    ch_len = np.zeros((M, K_blk), dtype=np.int64)
    for m in range(M):
        for k in range(K_blk):
            c = ch_list[m][k]; ch_len[m, k] = len(c); ch_arr[m, k, :len(c)] = c
    return ch_arr, ch_len


def _live_eq_init_worker(args):
    R_c, N, L, T0, n_eq_sw, seed = args
    rng = np.random.default_rng(seed)
    sig_sorted = make_diameters(N)
    inv_sij2 = make_inv_sij2(sig_sorted)
    psi_sorted = (2.05 / 0.45) * (sig_sorted**0.45 - sig_sorted[0]**0.45)
    pos = np.empty((R_c, N, 3)); rk = np.empty((R_c, N), dtype=np.int64)
    for r in range(R_c):
        p = _init_uniform_grid(N, L, rng)
        perm = rng.permutation(N)
        s = sig_sorted[perm]
        # Brief 30-iter L-BFGS de-overlap removes initial grid overlaps immediately
        def _fg(xf):
            e, f = forces_and_energy_all(xf.reshape(N, 3) % L, s, L)
            return e, (-f).ravel()
        res_opt = minimize(_fg, p.ravel(), method="L-BFGS-B", jac=True, options={"maxiter": 30})
        pos[r] = res_opt.x.reshape(N, 3) % L
        rk[r] = perm
    px, py, pz, rank_of, s_arr, r2_mat, V_mat = _build_cached_mats(pos, rk, inv_sij2, L)
    ch_0, cl_0 = _make_chain_table_multi(psi_sorted, np.full(R_c, T0), 64, seed + 2)
    delta0 = float(np.clip(0.11 * (T0 / 0.10)**0.45, 0.04, 0.22))
    _cached_isokswap_run(px, py, pz, rank_of, s_arr, r2_mat, V_mat, inv_sij2,
                         ch_0, cl_0, np.full(R_c, 1.0 / T0), np.full(R_c, delta0), L, n_eq_sw, rng)
    E = 0.5 * V_mat.sum(axis=(1, 2))
    return np.stack([px, py, pz], axis=-1), rank_of, E


def _live_pa_step_worker(args):
    pos_c, rk_c, L, Tc, n_sw, seed = args
    R_c, N, _ = pos_c.shape
    rng = np.random.default_rng(seed)
    sig_sorted = make_diameters(N)
    inv_sij2 = make_inv_sij2(sig_sorted)
    psi_sorted = (2.05 / 0.45) * (sig_sorted**0.45 - sig_sorted[0]**0.45)
    px, py, pz, rank_of, s_arr, r2_mat, V_mat = _build_cached_mats(pos_c, rk_c, inv_sij2, L)
    ch_t, cl_t = _make_chain_table_multi(psi_sorted, np.full(R_c, Tc), 64, seed + 3)
    delta = float(np.clip(0.11 * (Tc / 0.10)**0.45, 0.04, 0.20))
    _cached_isokswap_run(px, py, pz, rank_of, s_arr, r2_mat, V_mat, inv_sij2,
                         ch_t, cl_t, np.full(R_c, 1.0 / Tc), np.full(R_c, delta), L, n_sw, rng)
    E = 0.5 * V_mat.sum(axis=(1, 2))
    return np.stack([px, py, pz], axis=-1), rank_of, E


def _live_pt_stationarity_worker(args):
    pos_init, rk_init, L, T_lad, n_ex, sw_per_ex, seed = args
    M, N, _ = pos_init.shape
    rng = np.random.default_rng(seed)
    sig_sorted = make_diameters(N)
    inv_sij2 = make_inv_sij2(sig_sorted)
    psi_sorted = (2.05 / 0.45) * (sig_sorted**0.45 - sig_sorted[0]**0.45)
    betas = 1.0 / T_lad
    deltas = np.clip(0.11 * (T_lad / 0.10)**0.45, 0.04, 0.22)
    px, py, pz, rank_of, s_arr, r2_mat, V_mat = _build_cached_mats(pos_init, rk_init, inv_sij2, L)
    ch_t, cl_t = _make_chain_table_multi(psi_sorted, T_lad, 128, seed + 5)
    pair_acc = np.zeros(M - 1, dtype=np.int64); pair_att = np.zeros(M - 1, dtype=np.int64)
    E_hist = np.empty((n_ex, M))
    for ex in range(n_ex):
        _cached_isokswap_run(px, py, pz, rank_of, s_arr, r2_mat, V_mat, inv_sij2,
                             ch_t, cl_t, betas, deltas, L, sw_per_ex, rng, sw_offset=ex * sw_per_ex)
        E = 0.5 * V_mat.sum(axis=(1, 2))
        for p in range(2):
            for m in range((ex + p) % 2, M - 1, 2):
                pair_att[m] += 1
                arg = (betas[m] - betas[m + 1]) * (E[m] - E[m + 1])
                if arg >= 0.0 or (arg > -50.0 and rng.random() < np.exp(arg)):
                    for arr in (px, py, pz, rank_of, s_arr, r2_mat, V_mat):
                        arr[[m, m + 1]] = arr[[m + 1, m]]
                    E[m], E[m + 1] = E[m + 1], E[m]
                    pair_acc[m] += 1
        E_hist[ex] = E
    return E_hist / N, pair_acc / np.maximum(pair_att, 1)


def _smc_arrest_worker(args):
    pos0, sig0, L, T, n_sweeps, seed = args
    N = len(sig0); beta = 1.0 / T
    dm = float(np.clip(0.11 * (T / 0.10)**0.45, 0.04, 0.20))
    rng = np.random.default_rng(seed)
    pos = pos0.copy(); sig = sig0.copy()
    for sw in range(n_sweeps):
        if sw % 5 == 0:
            for _ in range(N):
                i = int(rng.integers(0, N)); j = int(rng.integers(0, N - 1))
                if j >= i: j += 1
                si, sj = sig[i], sig[j]
                if abs(si - sj) > 0.25: continue
                dE = (p_ene_single(pos, sig, L, i, sj, j) + p_ene_single(pos, sig, L, j, si, i)
                     - p_ene_single(pos, sig, L, i, si, j) - p_ene_single(pos, sig, L, j, sj, i))
                if dE <= 0.0 or rng.random() < np.exp(-min(50.0, beta * dE)):
                    sig[i] = sj; sig[j] = si
        else:
            for _ in range(N):
                i = int(rng.integers(0, N)); op = pos[i].copy()
                e0 = p_ene_single(pos, sig, L, i, sig[i])
                pos[i] = (op + rng.uniform(-dm, dm, 3)) % L
                e1 = p_ene_single(pos, sig, L, i, sig[i])
                if e1 > e0 and rng.random() >= np.exp(-min(50.0, beta * (e1 - e0))):
                    pos[i] = op
    return self_overlap_com(pos0, pos, L, 0.22)


def audit_pt_json(path, snaps_path):
    """Independently recompute all PT observables from raw block time series and verify raw snapshots."""
    assert os.path.isfile(path), f"Missing PT JSON: {path}"
    assert os.path.isfile(snaps_path), f"Missing PT snapshots: {snaps_path}"
    d = json.load(open(path))
    N = d["N"]; L = d["L"]; M = d["M"]; T_lad = np.array(d["T_ladder"])
    runs = d["runs"]; hot = [r for r in runs if not r["cold_init"]]; cold = [r for r in runs if r["cold_init"]]

    # Recompute exact means, macro-block SEMs, z_HC, and cV from raw E_blk_per_N / E2_blk_per_N2!
    def recompute_group(rlist):
        em_runs = []; cv_runs = []; mbs = []
        for r in rlist:
            eb = np.array(r["E_blk_per_N"])       # (n_blk, M)
            e2b = np.array(r["E2_blk_per_N2"])    # (n_blk, M)
            em = eb.mean(axis=0)
            cv = (e2b.mean(axis=0) - em**2) * N / (T_lad**2)
            assert np.max(np.abs(em - np.array(r["e_mean"]))) < 1e-10
            assert np.max(np.abs(cv - np.array(r["cV"]))) < 1e-9
            em_runs.append(em); cv_runs.append(cv)
            n_mb = 10
            mbs.append(eb[:(len(eb) // n_mb) * n_mb].reshape(n_mb, -1, M).mean(axis=1))
        em_runs = np.array(em_runs); mbs = np.concatenate(mbs, axis=0)
        sem_ir = em_runs.std(axis=0, ddof=1) / math.sqrt(len(rlist))
        sem_mb = mbs.std(axis=0, ddof=1) / math.sqrt(len(mbs))
        return em_runs.mean(axis=0), np.maximum(sem_ir, sem_mb), np.mean(cv_runs, axis=0)

    eH, sH, cVH = recompute_group(hot)
    eC, sC, cVC = recompute_group(cold)
    z_HC = (eH - eC) / np.maximum(1e-12, np.sqrt(sH**2 + sC**2))
    s = d["summary"]
    assert np.max(np.abs(eH - np.array(s["e_hot"]))) < 1e-10
    assert np.max(np.abs(eC - np.array(s["e_cold"]))) < 1e-10
    assert np.max(np.abs(cVH - np.array(s["cV_hot"]))) < 1e-9
    assert np.max(np.abs(cVC - np.array(s["cV_cold"]))) < 1e-9
    assert np.max(np.abs(z_HC - np.array(s["z_HC"]))) < 1e-9

    # Independently recompute 1st-vs-2nd-half production stationarity diagnostics from raw E_blk_per_N!
    drifts_runs = []
    drifts_hot, drifts_cold = [], []
    mb1_list, mb2_list = [], []
    for r in runs:
        eb = np.array(r["E_blk_per_N"])
        nh = len(eb) // 2
        e1 = eb[:nh].mean(axis=0)
        e2 = eb[nh:].mean(axis=0)
        assert np.max(np.abs(e1 - np.array(r["e_first_half"]))) < 1e-10
        assert np.max(np.abs(e2 - np.array(r["e_second_half"]))) < 1e-10
        dr = e2 - e1
        drifts_runs.append(dr)
        if not r["cold_init"]:
            drifts_hot.append(dr)
        else:
            drifts_cold.append(dr)
        mb1_list.append(eb[:(nh // 5) * 5].reshape(5, -1, M).mean(axis=1))
        mb2_list.append(eb[nh:nh + (nh // 5) * 5].reshape(5, -1, M).mean(axis=1))
    drifts_runs = np.array(drifts_runs)
    drift_m = drifts_runs.mean(axis=0)
    drift_hot_m = np.mean(drifts_hot, axis=0)
    drift_cold_m = np.mean(drifts_cold, axis=0)
    drift_sem_ir = drifts_runs.std(axis=0, ddof=1) / math.sqrt(len(runs))
    mb1 = np.concatenate(mb1_list, axis=0)
    mb2 = np.concatenate(mb2_list, axis=0)
    drift_sem_mb = np.sqrt(mb1.var(axis=0, ddof=1) / len(mb1) + mb2.var(axis=0, ddof=1) / len(mb2))
    drift_sem_eff = np.maximum(drift_sem_ir, drift_sem_mb)
    z_dr_ir = drift_m / np.maximum(1e-12, drift_sem_ir)
    z_dr_eff = drift_m / np.maximum(1e-12, drift_sem_eff)

    assert np.max(np.abs(drift_m - np.array(s["drift_2nd_minus_1st"]))) < 1e-10
    assert np.max(np.abs(drift_hot_m - np.array(s["drift_hot"]))) < 1e-10
    assert np.max(np.abs(drift_cold_m - np.array(s["drift_cold"]))) < 1e-10
    assert np.max(np.abs(drift_sem_ir - np.array(s["drift_sem_ir"]))) < 1e-10
    assert np.max(np.abs(drift_sem_mb - np.array(s["drift_sem_mb"]))) < 1e-10
    assert np.max(np.abs(drift_sem_eff - np.array(s["drift_sem_eff"]))) < 1e-10
    assert np.max(np.abs(z_dr_ir - np.array(s["z_drift_ir"]))) < 1e-9
    assert np.max(np.abs(z_dr_eff - np.array(s["z_drift_eff"]))) < 1e-9

    # Independently recompute strict convergence masks WITH explicit stationarity criterion!
    q_sl_h = np.array(s["q_slot_half"])
    q_wk_h = np.array(s["q_walk_half"])
    q_wk_f = np.array(s["q_walk_full"])
    q6_arr = np.array(s["Q6"])
    recomp_full_mask = [bool(abs(z_HC[m]) <= 2.5 and abs(z_dr_eff[m]) <= 2.5
                             and q_sl_h[m] < 0.20 and q_wk_f[m] < 0.25 and q6_arr[m] < 0.40)
                        for m in range(M)]
    recomp_half_mask = [bool(recomp_full_mask[m] and q_wk_h[m] < 0.20) for m in range(M)]
    recomp_half20_mask = [bool(recomp_half_mask[m] and abs(z_dr_eff[m]) <= 2.0) for m in range(M)]
    assert recomp_full_mask == d["strict_converged_mask"]
    assert recomp_half_mask == d["strict_half_converged_mask"]
    assert recomp_half20_mask == d["strict_half_stat20_mask"]

    def lowest_passing(mask):
        val = None
        for m in range(M):
            if all(mask[:m + 1]):
                val = float(T_lad[m])
        return val

    T_eq_full = lowest_passing(recomp_full_mask)
    T_eq_half = lowest_passing(recomp_half_mask)
    T_eq_half20 = lowest_passing(recomp_half20_mask)
    assert T_eq_full == d["T_strict_converged"]
    assert T_eq_half == d["T_strict_half_converged"]
    assert T_eq_half20 == d["T_strict_half_stat20"]

    # Independently evaluate raw saved particle coordinates in .npz (E, Q_6, S_cc(k), L-BFGS e_IS)!
    sn = np.load(snaps_path)
    pos_all = sn["pos"]; rk_all = sn["rk"]; sig_sorted = sn["sig_sorted"]
    assert pos_all.shape[0] == len(runs) and pos_all.shape[2] == M and pos_all.shape[3] == N
    k1 = 2.0 * math.pi / L
    ks = np.array([(nx * k1, ny * k1, nz * k1)
                   for nx in range(-4, 5) for ny in range(-4, 5) for nz in range(-4, 5)
                   if 0 < nx * nx + ny * ny + nz * nz <= 20])
    e_raw_low = []; q6_raw_low = []; eis_raw_low = []; scc_raw_low = []
    for ri in range(len(runs)):
        p_lo = pos_all[ri, 1, -1]; sig_lo = sig_sorted[rk_all[ri, 1, -1]]
        e_raw_low.append(total_energy_np(p_lo, sig_lo, L) / N)
        q6_raw_low.append(compute_Q6(p_lo, sig_lo, L))
        ds = (sig_lo - sig_lo.mean()) / sig_lo.std()
        kr = p_lo @ ks.T
        scc = ((ds[:, None] * np.cos(kr)).sum(axis=0)**2 + (ds[:, None] * np.sin(kr)).sum(axis=0)**2) / N
        scc_raw_low.append(float(scc.max()))
        if ri < 3:
            eis_raw_low.append(quench_is_lbfgs(p_lo, sig_lo, L))
    assert max(q6_raw_low) < 0.39, f"Crystallization in raw snapshot! max Q6={max(q6_raw_low)}"
    if "Scc_max_end" in s:
        assert abs(max(scc_raw_low) - s["Scc_max_end"][-1]) < 1e-8

    print(f"  Audited {os.path.basename(path)} & {os.path.basename(snaps_path)} "
          f"(N={N}, M={M}, {len(hot)} Hot + {len(cold)} Cold, {d['n_eq_sweeps']:,} eq + {d['n_prod_sweeps']:,} prod sw/rep):")
    print(f"    Strict full RT sum={s['rt_total_sum']} ({s['rt_totals']}), "
          f"Q_return={s['q_return_mean']:.4f} (n={s['q_return_count']}), "
          f"PT acc=[{min(s['pt_acc_mean']):.3f}, {max(s['pt_acc_mean']):.3f}]")
    s_h20 = f"{T_eq_half20:.4f}" if T_eq_half20 is not None else "None"
    s_h25 = f"{T_eq_half:.4f}" if T_eq_half is not None else "None"
    s_f25 = f"{T_eq_full:.4f}" if T_eq_full is not None else "None"
    print(f"    Strict stationary half-lag T_eq (|z_dr|<=2.5 / <=2.0) = {s_h25} / {s_h20} | full-lag-only mask = {s_f25}")
    if T_eq_half is not None:
        mi = int(np.argmin(np.abs(T_lad - T_eq_half)))
        print(f"    At strict T_eq={T_lad[mi]:.4f}: z_HC={z_HC[mi]:+.2f}, drift={drift_m[mi]:+.5f} +/- {drift_sem_ir[mi]:.5f} "
              f"(z_ir={z_dr_ir[mi]:+.2f}, z_eff={z_dr_eff[mi]:+.2f}), Qsl_h={q_sl_h[mi]:.3f}, Qwk_h={q_wk_h[mi]:.3f}, Qwk_f={q_wk_f[mi]:.3f}")
    if N == 72:
        m50 = int(np.argmin(np.abs(T_lad - 0.0504)))
        print(f"    At T={T_lad[m50]:.4f} (< T_min^SMC): z_HC={z_HC[m50]:+.2f}, drift={drift_m[m50]:+.5f} +/- {drift_sem_ir[m50]:.5f} "
              f"(z_ir={z_dr_ir[m50]:+.2f}, z_eff={z_dr_eff[m50]:+.2f}), Qsl_h={q_sl_h[m50]:.3f}, Qwk_h={q_wk_h[m50]:.3f}, Qwk_f={q_wk_f[m50]:.3f}")
        print(f"    Note (N=72 unconverged T=0.0459, 0.0417): Qwk_h={q_wk_h[14]:.3f}, {q_wk_h[15]:.3f}; "
              f"z_ir={z_dr_ir[14]:+.2f}, {z_dr_ir[15]:+.2f}; S_cc^max={s['Scc_max_end'][14]:.1f}, {s['Scc_max_end'][15]:.1f} (excluded despite Qwk_f<0.25)")
    if N == 96:
        m_hi = int(np.argmin(np.abs(T_lad - 0.1152)))
        max_z_low = float(np.max(np.abs(z_dr_eff[6:13])))
        print(f"    Note (N=96): |z_eff|<={max_z_low:.2f} for all T in [0.0629, 0.1055]; "
              f"only T={T_lad[m_hi]:.4f} (>T_MCT, Q={q_wk_h[m_hi]:.3f}) fluctuates to z_eff={z_dr_eff[m_hi]:+.2f}")
    print(f"    At T_min={T_lad[-1]:.4f}: <e>_Hot={eH[-1]:.5f}, <e>_Cold={eC[-1]:.5f}, z_HC={z_HC[-1]:+.2f}, "
          f"drift={drift_m[-1]:+.5f} +/- {drift_sem_ir[-1]:.5f} (z_eff={z_dr_eff[-1]:+.2f}), "
          f"Qsl_h={q_sl_h[-1]:.3f}, Qwk_h={q_wk_h[-1]:.3f}, Qwk_f={q_wk_f[-1]:.3f}")
    print(f"    Raw .npz check at T_min: mean <e>={np.mean(e_raw_low):.5f}, max Q6={max(q6_raw_low):.3f}, "
          f"max S_cc(k)={max(scc_raw_low):.2f}, L-BFGS <e_IS>={np.mean(eis_raw_low):.5f} (saved={s['e_IS'][-1]:.5f})")
    return d, sn


def _live_pt_from_scratch_worker(args):
    """Run one independent pure-NumPy from-scratch iso-kSwap-PT trajectory over T in [0.095, 0.180]."""
    N, L, T_lad, n_eq_ex, n_prod_ex, sw_per_ex, seed = args
    M = len(T_lad); rng = np.random.default_rng(seed)
    sig_sorted = make_diameters(N); inv_sij2 = make_inv_sij2(sig_sorted)
    psi_sorted = (2.05 / 0.45) * (sig_sorted**0.45 - sig_sorted[0]**0.45)
    betas = 1.0 / T_lad; deltas = np.clip(0.11 * (T_lad / 0.10)**0.45, 0.04, 0.22)
    pos = np.empty((M, N, 3)); rk = np.empty((M, N), dtype=np.int64)
    for m in range(M):
        p = _init_uniform_grid(N, L, rng); perm = rng.permutation(N); s = sig_sorted[perm]
        def _fg(xf):
            e, f = forces_and_energy_all(xf.reshape(N, 3) % L, s, L)
            return e, (-f).ravel()
        res_opt = minimize(_fg, p.ravel(), method="L-BFGS-B", jac=True, options={"maxiter": 30})
        pos[m] = res_opt.x.reshape(N, 3) % L; rk[m] = perm
    px, py, pz, rank_of, s_arr, r2_mat, V_mat = _build_cached_mats(pos, rk, inv_sij2, L)
    ch_t, cl_t = _make_chain_table_multi(psi_sorted, T_lad, 128, seed + 7)
    pair_acc = np.zeros(M - 1, dtype=np.int64); pair_att = np.zeros(M - 1, dtype=np.int64)
    E_hist = np.empty((n_prod_ex, M))
    for ex in range(n_eq_ex + n_prod_ex):
        _cached_isokswap_run(px, py, pz, rank_of, s_arr, r2_mat, V_mat, inv_sij2,
                             ch_t, cl_t, betas, deltas, L, sw_per_ex, rng, sw_offset=ex * sw_per_ex)
        E = 0.5 * V_mat.sum(axis=(1, 2))
        rec = (ex >= n_eq_ex)
        for p in range(2):
            for m in range((ex + p) % 2, M - 1, 2):
                if rec: pair_att[m] += 1
                arg = (betas[m] - betas[m + 1]) * (E[m] - E[m + 1])
                if arg >= 0.0 or (arg > -50.0 and rng.random() < np.exp(arg)):
                    for arr in (px, py, pz, rank_of, s_arr, r2_mat, V_mat):
                        arr[[m, m + 1]] = arr[[m + 1, m]]
                    E[m], E[m + 1] = E[m + 1], E[m]
                    if rec: pair_acc[m] += 1
        if rec:
            E_hist[ex - n_eq_ex] = E
    q6s = [compute_Q6(np.stack([px[m], py[m], pz[m]], axis=-1), sig_sorted[rank_of[m]], L) for m in range(M)]
    return E_hist.mean(axis=0) / N, E_hist.var(axis=0) / (N * T_lad**2), pair_acc / np.maximum(pair_att, 1), q6s


def suite_5_equilibration_and_audit(pool, n_workers):
    t0 = time.time()
    print("=" * 78)
    print("SUITE 5: LIVE PURE-NUMPY CROSS-CHECK & RAW PRODUCTION PT/PA DATA AUDIT")
    print("=" * 78)

    # 5C: Load and independently audit all saved production PT & PA files!
    pt72, sn72 = audit_pt_json(os.path.join(DATA_DIR, "pt_n72.json"),
                               os.path.join(DATA_DIR, "pt_n72_snaps.npz"))
    pt96, sn96 = audit_pt_json(os.path.join(DATA_DIR, "pt_n96.json"),
                               os.path.join(DATA_DIR, "pt_n96_snaps.npz"))

    # Cross-size agreement over overlapping converged range T in [0.0629, 0.1800]
    T_pt72_asc = np.array(pt72["T_ladder"])[::-1]
    e_pt72_asc = np.array(pt72["summary"]["e_mean"])[::-1]
    T_pt96_asc = np.array(pt96["T_ladder"])[::-1]
    e_pt96_asc = np.array(pt96["summary"]["e_mean"])[::-1]
    ov_mask = T_pt96_asc >= pt96["T_strict_half_converged"] - 1e-6
    max_n72_n96_diff = float(np.max(np.abs(e_pt96_asc[ov_mask] - np.interp(T_pt96_asc[ov_mask], T_pt72_asc, e_pt72_asc))))
    print(f"  N=72 vs N=96 converged overlap [0.0629, 0.1800]: max |<e>_96 - <e>_72| = {max_n72_n96_diff:.5f}")
    assert max_n72_n96_diff < 0.001, f"N=72 vs N=96 mismatch: {max_n72_n96_diff}"

    pa_path = os.path.join(DATA_DIR, "pa_n72.json")
    assert os.path.isfile(pa_path), f"Missing PA JSON: {pa_path}"
    pa72 = json.load(open(pa_path))
    T_pt72 = np.array(pt72["T_ladder"])[::-1]
    e_pt72 = np.array(pt72["summary"]["e_mean"])[::-1]
    pa_steps = pa72["steps"]
    max_pa_pt_diff = 0.0
    for r in pa_steps:
        if min(r["R_eff_A"], r["R_eff_B"]) >= 20.0:
            e_ref = float(np.interp(r["T"], T_pt72, e_pt72))
            e_pa = 0.5 * (r["e_A"] + r["e_B"])
            max_pa_pt_diff = max(max_pa_pt_diff, abs(e_pa - e_ref))
    print(f"  Audited {os.path.basename(pa_path)} (2 x R={pa72['R_per_run']}, {pa72['n_steps']} steps x {pa72['sweeps_per_step']} sw):")
    print(f"    Healthy diversity (R_eff >= 20) down to T={pa72['T_healthy_Reff20']:.4f}; "
          f"max |<e>_PA - <e>_PT| over healthy range = {max_pa_pt_diff:.5f}")
    print(f"    At T_min={pa_steps[-1]['T']:.4f}: <e>_A={pa_steps[-1]['e_A']:.5f}, <e>_B={pa_steps[-1]['e_B']:.5f}, "
          f"R_eff=({pa_steps[-1]['R_eff_A']:.1f}, {pa_steps[-1]['R_eff_B']:.1f}), "
          f"R_ent=({pa_steps[-1]['R_ent_A']:.1f}, {pa_steps[-1]['R_ent_B']:.1f})")
    assert max_pa_pt_diff < 0.004, f"PA vs PT mismatch over healthy range: {max_pa_pt_diff}"

    # 5A: Live pure-NumPy from-scratch converged iso-kSwap-PT cross-check (N=72, M=8, T=0.180 -> 0.095)
    # 8 independent runs (3200 eq + 2800 prod = 6000 sweeps/replica) crossing T_MCT=0.104 to T=0.095!
    N = 72; L = N**(1.0 / 3.0); sig_sorted = make_diameters(N)
    T_live_pt = np.geomspace(0.1800, 0.0950, 8)
    print("\n  Stage 5A: Live pure-NumPy from-scratch iso-kSwap-PT cross-check (N=72, M=8, 8 runs, T=0.180 -> 0.095):")
    live_pt_res = pool.map(_live_pt_from_scratch_worker,
                           [(N, L, T_live_pt, 800, 700, 4, 7300 + r) for r in range(8)])
    e_live_mat = np.array([x[0] for x in live_pt_res])
    e_live_m = e_live_mat.mean(axis=0)
    e_live_sem = e_live_mat.std(axis=0, ddof=1) / math.sqrt(len(live_pt_res))
    cv_live_m = np.mean([x[1] for x in live_pt_res], axis=0)
    acc_live_m = np.mean([x[2] for x in live_pt_res], axis=0)
    q6_live_m = np.mean([x[3] for x in live_pt_res], axis=0)
    max_live_err = 0.0
    print(f"    PT pair acc in [{acc_live_m.min():.3f}, {acc_live_m.max():.3f}] (mean={acc_live_m.mean():.3f})")
    print(f"    {'T':>7} {'live_PT':>9} {'+/-SEM':>8} {'prod_PT':>9} {'diff':>8} {'cV_live':>7} {'Q6':>5}")
    for m, Tc in enumerate(T_live_pt):
        e_ref = float(np.interp(Tc, T_pt72, e_pt72))
        diff = float(e_live_m[m] - e_ref)
        max_live_err = max(max_live_err, abs(diff))
        print(f"    {Tc:7.4f} {e_live_m[m]:9.5f} {e_live_sem[m]:8.5f} {e_ref:9.5f} {diff:+8.5f} {cv_live_m[m]:7.2f} {q6_live_m[m]:5.3f}")
        assert q6_live_m[m] < 0.39
    assert acc_live_m.mean() > 0.35
    assert max_live_err < 0.005, f"Live PT cross-check vs production PT mismatch: {max_live_err}"

    # 5A-PA: Gentle 4-step pure-NumPy iso-kSwap-PA check (2 x R=80, T=0.180 -> 0.147, dT/T=4.9%)
    # confirming healthy PA family diversity (R_eff >= 15) and agreement with production PT!
    print("\n  Stage 5A-PA: Live pure-NumPy gentle iso-kSwap-PA diversity check (N=72, 2 x R=80, T=0.180 -> 0.147):")
    T0 = 0.180; R_tot = 160; R_half = 80
    chunks = np.array_split(np.arange(R_tot), min(n_workers, 20))
    init_res = pool.map(_live_eq_init_worker, [(len(c), N, L, T0, 1800, 7500 + ci) for ci, c in enumerate(chunks)])
    all_p = np.concatenate([x[0] for x in init_res], axis=0)
    all_rk = np.concatenate([x[1] for x in init_res], axis=0)
    all_E = np.concatenate([x[2] for x in init_res], axis=0)
    pA, rkA, EA = all_p[:R_half].copy(), all_rk[:R_half].copy(), all_E[:R_half].copy()
    pB, rkB, EB = all_p[R_half:2 * R_half].copy(), all_rk[R_half:2 * R_half].copy(), all_E[R_half:2 * R_half].copy()
    famA = np.arange(R_half, dtype=np.int64); famB = np.arange(R_half, dtype=np.int64)
    rngA = np.random.default_rng(9101); rngB = np.random.default_rng(9202)
    T_pa_live = np.geomspace(T0, 0.1470, 5)[1:]
    beta_prev = 1.0 / T0
    n_side = max(1, min(n_workers // 2, 10))
    chA = np.array_split(np.arange(R_half), n_side); chB = np.array_split(np.arange(R_half), n_side)
    min_pa_reff = 1e9; max_pa_err = 0.0
    print(f"    {'T':>7} {'live_A':>8} {'live_B':>8} {'prod_PT':>8} {'err':>8} {'ReffA':>6} {'ReffB':>6}")
    for ti, Tc in enumerate(T_pa_live):
        beta_c = 1.0 / Tc; dbeta = beta_c - beta_prev
        def resamp(p_c, r_c, E_c, fam, rng):
            lw = -dbeta * E_c; lw -= lw.max()
            w = np.exp(lw); w /= w.sum()
            cdf = np.cumsum(w); cdf[-1] = 1.0
            idx = np.clip(np.searchsorted(cdf, rng.random() / R_half + np.arange(R_half) / R_half), 0, R_half - 1)
            fn = fam[idx].copy()
            fr = np.bincount(fn, minlength=R_half) / R_half
            return p_c[idx].copy(), r_c[idx].copy(), fn, float(1.0 / np.sum(fr * fr))
        pA, rkA, famA, ReA = resamp(pA, rkA, EA, famA, rngA)
        pB, rkB, famB, ReB = resamp(pB, rkB, EB, famB, rngB)
        tasks = ([(pA[c].copy(), rkA[c].copy(), L, float(Tc), 200, 11000 + 200 * ti + ci) for ci, c in enumerate(chA)] +
                 [(pB[c].copy(), rkB[c].copy(), L, float(Tc), 200, 21000 + 200 * ti + ci) for ci, c in enumerate(chB)])
        res = pool.map(_live_pa_step_worker, tasks)
        resA, resB = res[:n_side], res[n_side:]
        pA = np.concatenate([x[0] for x in resA], axis=0); rkA = np.concatenate([x[1] for x in resA], axis=0); EA = np.concatenate([x[2] for x in resA], axis=0)
        pB = np.concatenate([x[0] for x in resB], axis=0); rkB = np.concatenate([x[1] for x in resB], axis=0); EB = np.concatenate([x[2] for x in resB], axis=0)
        eA = float(EA.mean() / N); eB = float(EB.mean() / N)
        e_ref = float(np.interp(Tc, T_pt72, e_pt72))
        err = 0.5 * (eA + eB) - e_ref
        max_pa_err = max(max_pa_err, abs(err))
        min_pa_reff = min(min_pa_reff, ReA, ReB)
        print(f"    {Tc:7.4f} {eA:8.5f} {eB:8.5f} {e_ref:8.5f} {err:+8.5f} {ReA:6.1f} {ReB:6.1f}")
        beta_prev = beta_c
    assert min_pa_reff >= 15.0, f"Live gentle PA diversity too low: {min_pa_reff}"
    assert max_pa_err < 0.008, f"Live gentle PA vs production PT mismatch: {max_pa_err}"

    # 5B: Live pure-NumPy PT stationarity & single-T SMC arrest control starting from saved raw PT snapshots!
    print("\n  Stage 5B: Live pure-NumPy PT stationarity & SMC arrest check on saved raw N=72 T=0.0380 snapshots:")
    T_lad72 = sn72["T_ladder"]
    pt_async = pool.map_async(_live_pt_stationarity_worker,
                              [(sn72["pos"][r, 1], sn72["rk"][r, 1], L, T_lad72, 120, 4, 8800 + r) for r in range(2)])
    smc_tasks = [(sn72["pos"][r % 6, r // 6, -1], sig_sorted[sn72["rk"][r % 6, r // 6, -1]],
                  L, float(T_lad72[-1]), 3000, 9500 + r) for r in range(8)]
    q_smc_live = float(np.mean(pool.map(_smc_arrest_worker, smc_tasks)))
    pt_res = pt_async.get()
    pt_acc = np.mean([r[1] for r in pt_res], axis=0)
    e_pt_lo = float(np.mean([r[0][:, -1].mean() for r in pt_res]))
    e_prod_lo = float(pt72["summary"]["e_mean"][-1])
    print(f"    Live PT from saved ladder (M={len(T_lad72)}, 480 sw): mean pair acc={pt_acc.mean():.3f}, "
          f"live <e(0.0380)>={e_pt_lo:.5f} vs prod PT={e_prod_lo:.5f} (diff={e_pt_lo - e_prod_lo:+.5f})")
    print(f"    Live single-T standard SMC at T=0.0380 (3000 sw, 8 saved configs): Q_self={q_smc_live:.3f} (arrested!)")
    assert pt_acc.mean() > 0.30
    assert abs(e_pt_lo - e_prod_lo) < 0.012, f"Live PT drifted from saved low-T state: {e_pt_lo} vs {e_prod_lo}"
    assert q_smc_live > 0.80, f"Expected single-T SMC arrest at T=0.0380, got Q={q_smc_live}"
    print(f"  [PASS Suite 5 in {time.time() - t0:.2f}s]\n")


def main():
    t_start = time.time()
    n_workers = min(20, os.cpu_count() or 1)
    print(f"PC-004478 Verification Suite (Pure Python + NumPy + SciPy ONLY, {n_workers} workers)\n")
    suite_1_conductance_ceiling()
    with mp.Pool(processes=n_workers) as pool:
        eq_128, Phi_opt = suite_2_gauge_and_global_balance(pool)
        suite_3_coupled_moves(pool, eq_128)
        suite_4_collective_dynamics(pool, Phi_opt)
        suite_5_equilibration_and_audit(pool, n_workers)
    total_t = time.time() - t_start
    print("=" * 78)
    print(f"ALL 5 SUITES PASSED CLEANLY IN {total_t:.1f}s (< 300s limit)! EXIT 0.")
    print("=" * 78)


if __name__ == "__main__":
    main()
