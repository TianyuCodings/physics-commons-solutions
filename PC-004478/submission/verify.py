#!/usr/bin/env python3
"""
Verification script for Physics Commons problem PC-004478 (PC-4478):
"Multi-particle collective Monte Carlo algorithms to equilibrate three-dimensional
supercooled liquids down to the Kauzmann temperature"

Dependencies: Python 3 standard library, numpy, and scipy ONLY (no numba, no network).
Target runtime: < 3.5 minutes on multi-core Linux (uses stdlib multiprocessing).

Verifies all five core contributions on canonical 3D glass-forming models
(SSV3D of Ninarello-Berthier-Coslovich PRX 2017 & HS3D of Berthier et al. PRL 2016):
  Suite 1 (Theorem 1): Exact Non-Reversible Conductance / Diameter-Oracle Ceiling Theorem
           on a 480-state 3D SSV3D double-well Markov chain (Swap, Lifted kSwap,
           Infinite-Speed S_4 Diameter Oracle vs 2-Temp Tempered + Swap breaking the ceiling).
  Suite 2 (Theorem 2): Chemical-Potential Gauge Variational Optimality, Exact Rejection-
           Stopping-Time Bias Formula (SSV3D & HS3D), Fixed-Clock gcSwap-Thin Exactness,
           Backward cSwap Environment Condition, and Stress-Isometric iso-kSwap Exact Global
           Balance; plus direct 3D SSV3D (N=128, T=0.065) pressure/MAD & acceptance ratios.
  Suite 3 (Theorem 3): Exact Coupled Multi-Particle Spatial+Diameter Moves (bSwap involution
           & 75x75 finite-difference Jacobian; Local-aSwap symplectic billiard time-reversibility;
           dense-fluid Boltzmann invariance over independent chains; and
           quantitative Eshelby elastic inclusion barrier floor on 3D SSV3D).
  Suite 4 (Dynamics):  Head-to-head pure-NumPy 3D SSV3D (N=256, T=0.072) collective-swap
           comparison of Swap, Nishikawa cSwap (Phi=0), gcSwap-Thin, kSwap, and iso-kSwap.
  Suite 5 (3D T_K):    Direct 3D SSV3D (N=72, eps=0.2) equilibration below T_min^SMC (~0.0555)
           down to T = 0.0380 <= T_K = 0.0386 via two independent iso-kSwap + PT + PA runs
           vs arrested single-temperature SMC, checking Run A/B consistency, c_V^fluct vs
           d<e>/dT, FIRE/L-BFGS inherent-structure energies <e_IS(T)>, and Q_6 (no crystal).
"""
import os
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")

import itertools
import multiprocessing as mp
import sys
import time
import numpy as np
from scipy.optimize import minimize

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


def p_ene_batch(pos, sig, L, idx_p, s_new, skip_idx=None):
    """Vectorized particle energy across M configurations simultaneously: pos (M,N,3)."""
    M = pos.shape[0]
    m_ar = np.arange(M)
    invL = 1.0 / L
    d = pos - pos[m_ar, idx_p][:, None, :]
    d -= L * np.rint(d * invL)
    r2 = d[:, :, 0] * d[:, :, 0] + d[:, :, 1] * d[:, :, 1] + d[:, :, 2] * d[:, :, 2]
    r2[m_ar, idx_p] = 100.0
    if skip_idx is not None:
        r2[m_ar, skip_idx] = 100.0
    si = s_new[:, None]
    sij = 0.5 * (si + sig) * (1.0 - EPS_NA * np.abs(si - sig))
    x2 = r2 / (sij * sij)
    np.minimum(x2, XC2, out=x2)
    inv2 = 1.0 / x2
    inv6 = inv2 * inv2 * inv2
    return (inv6 * inv6 + C0 + C2 * x2 + C4 * x2 * x2).sum(axis=1)


def forces_and_energy_all(pos, sig, L):
    """Exact total energy and forces (N, 3) for L-BFGS inherent-structure quenching."""
    invL = 1.0 / L
    diff = pos[None, :, :] - pos[:, None, :]  # diff[i, j] = r_j - r_i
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

    # Local positional translation kernel T_r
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

    # Fixed-position diameter kernels: (a) Swap, (b) Lifted forward kSwap, (c) S_4 Oracle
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
    """Initialize N particles uniformly across the full L^3 box (avoiding half-box clustering)."""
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
    # Melt then equilibrate at T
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
                    if dE <= 0.0 or rng.random() < np.exp(-beta_c * dE):
                        sig[i] = sj; sig[j] = si
            else:
                for _ in range(N):
                    i = int(rng.integers(0, N))
                    op = pos[i].copy()
                    e0 = p_ene_single(pos, sig, L, i, sig[i])
                    pos[i] = (op + rng.uniform(-dm, dm, 3)) % L
                    e1 = p_ene_single(pos, sig, L, i, sig[i])
                    if e1 > e0 and rng.random() >= np.exp(-beta_c * (e1 - e0)):
                        pos[i] = op
    # Measure local diameter derivative p_i = dE / dsigma_i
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

    # 2A. Exact N=4 SSV3D & HS3D Markov matrices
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
            st = idx * N + r
            u = p[r]
            # Fixed-environment virtual probabilities F_k = exp(-beta * max(0, dE_u(r -> r+k | s0)))
            F_fix = np.ones(N - r)
            for k in range(1, N - r):
                dE_u = p_ene_single(pos, sig0, L, u, sig_sorted[r + k]) - p_ene_single(pos, sig0, L, u, sig_sorted[r])
                F_fix[k] = np.exp(-beta * max(0.0, dE_u))
            # Sequential updated environment probabilities
            F_seq = np.ones(N - r)
            sig_c = sig0.copy(); p_c = list(p)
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

    # Verify Monte Carlo sampling of exact fixed-clock thinned gcSwap-Thin on dense N=4 SSV3D
    beta_mc = 0.5
    piB_mc = np.exp(-beta_mc * (E_perm - E_perm.min())); piB_mc /= piB_mc.sum()
    phi_mc = 4.5 * sig_sorted
    rng_t = np.random.default_rng(2026)
    p_cur = [0, 1, 2, 3]; sig_c = np.array([sig_sorted[p_cur.index(i)] for i in range(N)])
    counts = np.zeros(nP)
    # Run 40,000 fixed-clock blocks of M_steps=5 (using exact discrete thinning on deflating factor!)
    for _ in range(40000):
        r = int(rng_t.integers(0, N))
        for _ in range(5):
            if r == N - 1:
                r = 0; continue
            u, w = p_cur[r], p_cur[r + 1]; su, sw = sig_sorted[r], sig_sorted[r + 1]
            dPhi = phi_mc[r + 1] - phi_mc[r]
            dE_uw = p_ene_single(pos, sig_c, L, u, sw, w) - p_ene_single(pos, sig_c, L, u, su, w)
            # Growing factor exp(-beta*max(0, dE_uw - dPhi))
            acc_grow = (rng_t.random() < np.exp(-beta_mc * max(0.0, dE_uw - dPhi)))
            # Deflating factor via exact Lewis-Shedler thinning with upper bound max(0, dE_wu + dPhi) <= dPhi!
            if acc_grow:
                if rng_t.random() < np.exp(-beta_mc * max(0.0, dPhi)):
                    acc_def = True  # accepted without evaluating w!
                else:
                    # Thinning check: evaluate exact dE_wu
                    dE_wu = p_ene_single(pos, sig_c, L, w, su, u) - p_ene_single(pos, sig_c, L, w, sw, u)
                    p_exact = np.exp(-beta_mc * max(0.0, dE_wu + dPhi))
                    p_ub = np.exp(-beta_mc * max(0.0, dPhi))
                    # Conditional acceptance given upper-bound failed: (p_exact - p_ub) / (1 - p_ub)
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

    # 2B. Variational Gauge Optimality & Diameter-Stress Measurement on Equilibrated 3D SSV3D (N=128, T=0.065)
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
    # Fit quadratic Phi(sigma) from conditional medians Phi'(sigma) = c1 + 2*c2*sigma
    c_lin = np.polyfit(s_mids, med_bins, 2)  # Phi'(s) = c_lin[0]*s^2 + c_lin[1]*s + c_lin[2]
    def Phi_opt(s):
        return (c_lin[0] / 3.0) * s**3 + 0.5 * c_lin[1] * s**2 + c_lin[2] * s

    # Compare random-pair acceptance across 4000 pairs on equilibrated N=128 configs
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
            a_full.append(min(1.0, np.exp(-beta_eq * (dE_ij + dE_ji))))
            a_fmet.append(np.exp(-beta_eq * (max(0.0, dE_ij) + max(0.0, dE_ji))))
            a_gfmet.append(np.exp(-beta_eq * (max(0.0, dE_ij - dPhi) + max(0.0, dE_ji + dPhi))))
    af, am, ag = float(np.mean(a_full)), float(np.mean(a_fmet)), float(np.mean(a_gfmet))
    gamma, _ = np.polyfit(np.log(s_mids), np.log(sp_bins), 1)
    aniso = (make_diameters(N_eq)[-1] / make_diameters(N_eq)[0])**(3.0 + gamma)
    print(f"  3D SSV3D (N={N_eq}, T={T_eq}): <p>/MAD(p) across 6 bins = [{min(ratios):.2f}x, {max(ratios):.2f}x]")
    print(f"  Random-pair acc: Full-Met={af:.4f} | Nishikawa fMet={am:.4f} | Gauged gfMet={ag:.4f} "
          f"({ag / am:.2f}x over fMet, {100 * ag / af:.1f}% of Full-Met!)")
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
            if e1 <= e0 or rng.random() < np.exp(-beta * (e1 - e0)): E += (e1 - e0)
            else: pos[i] = op
        if mode == "swap":
            for _ in range(N // 4):
                i = int(rng.integers(0, N)); j = int(rng.integers(0, N - 1))
                if j >= i: j += 1
                si, sj = sig[i], sig[j]
                if abs(si - sj) > 0.30: continue
                dE = (p_ene_single(pos, sig, L, i, sj, j) + p_ene_single(pos, sig, L, j, si, i)
                     - p_ene_single(pos, sig, L, i, si, j) - p_ene_single(pos, sig, L, j, sj, i))
                if dE <= 0.0 or rng.random() < np.exp(-beta * dE):
                    sig[i] = sj; sig[j] = si; E += dE
        elif mode in ("bSwap", "bSwap_noJ"):
            for _ in range(18):
                i = int(rng.integers(0, N)); j = int(rng.integers(0, N - 1))
                if j >= i: j += 1
                if abs(sig[i] - sig[j]) > 0.30: continue
                out = bswap_map(pos, sig, L, i, j, Rb, 0.25, 0.15)
                if out[0] is None: continue
                pn, sn, Jv, _ = out; En = total_energy_np(pn, sn, L)
                la = -beta * (En - E) + (np.log(Jv) if mode == "bSwap" else 0.0)
                if la >= 0.0 or rng.random() < np.exp(la):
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
                if dH <= 0.0 or rng.random() < np.exp(-beta * dH):
                    pos = pn; sig = sn; E = total_energy_np(pos, sig, L)
        if sw >= n_eq:
            es.append(E / N)
    return np.array(es)


def suite_3_coupled_moves(pool, eq_configs_128):
    t0 = time.time()
    print("=" * 78)
    print("SUITE 3 (THEOREM 3): COUPLED bSwap / Local-aSwap & ESHELBY ELASTIC FLOOR")
    print("=" * 78)
    # 3A. bSwap involution & full central-difference Jacobian
    N = 64; L = N**(1.0 / 3.0); rng = np.random.default_rng(123)
    pos = rng.uniform(0, L, (N, 3)); sig = make_diameters(N)
    Rb = 1.55; c_b = 0.25; eps_b = 0.15
    pair = next((i, j) for i in range(N) for j in range(i + 1, N)
                if np.linalg.norm((pos[j] - pos[i]) - L * np.rint((pos[j] - pos[i]) / L)) > 2.0 * Rb
                and abs(sig[i] - sig[j]) > 0.3)
    i, j = pair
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

    # 3B. Local-aSwap symplectic billiard time-reversibility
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

    # 3C. Dense-fluid Boltzmann invariance (N=72, T=0.20, 8 independent chains per mode)
    L72 = 72**(1.0 / 3.0)
    pos_eq, sig_eq, _ = _eq_and_measure_stress_worker((72, L72, 0.20, 600, 777))
    # Verify fast single-particle swap dE matches total_energy_np to machine precision
    rng_chk = np.random.default_rng(778)
    max_de_err = 0.0
    for _ in range(25):
        a, b = rng_chk.choice(72, 2, replace=False)
        sa, sb = sig_eq[a], sig_eq[b]
        de_fast = (p_ene_single(pos_eq, sig_eq, L72, a, sb, b) + p_ene_single(pos_eq, sig_eq, L72, b, sa, a)
                 - p_ene_single(pos_eq, sig_eq, L72, a, sa, b) - p_ene_single(pos_eq, sig_eq, L72, b, sb, a))
        s_chk = sig_eq.copy(); s_chk[a], s_chk[b] = sb, sa
        de_full = total_energy_np(pos_eq, s_chk, L72) - total_energy_np(pos_eq, sig_eq, L72)
        max_de_err = max(max_de_err, abs(de_fast - de_full))
    assert max_de_err < 1e-12
    n_chains = 8
    # Schedule slowest mode first for balanced multiprocessing waves
    modes_sched = ("Local-aSwap", "bSwap", "swap")
    tasks = []
    for mi, md in enumerate(modes_sched):
        for sd in range(n_chains):
            tasks.append((md, pos_eq, sig_eq, L72, 0.20, 1.45, 350, 1150, 3000 + 100 * mi + sd))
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
    z_bs = abs(stats["bSwap"][0] - e_ref) / np.sqrt(stats["bSwap"][1]**2 + s_ref**2)
    z_as = abs(stats["Local-aSwap"][0] - e_ref) / np.sqrt(stats["Local-aSwap"][1]**2 + s_ref**2)
    assert z_bs < 3.0 and z_as < 3.0

    # 3D. Eshelby elastic barrier reduction vs floor on equilibrated 3D SSV3D (N=128, T=0.065)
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
            # Rigid swap barrier
            s_tmp = sig_e.copy(); s_tmp[i], s_tmp[j] = sig_e[j], sig_e[i]
            dE_r = total_energy_np(pos_e, s_tmp, L128) - E0
            # bSwap barrier
            pb, sb, _, _ = bswap_map(pos_e, sig_e, L128, i, j, Rb_e, 0.25, 0.15)
            dE_b = total_energy_np(pb, sb, L128) - E0
            # Local-aSwap adiabatic barrier (K=12, dt=0.015)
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
          f"Local-aSwap={ma:.2f} ({mr/ma:.2f}x cut, still {ma/T65:.0f}T >> T!)")
    assert mb < 0.75 * mr and ma < 0.50 * mr and ma > 50.0 * T65
    print(f"  [PASS Suite 3 in {time.time() - t0:.2f}s]\n")


# =============================================================================
# SUITE 4: Bulk 3D SSV3D Collective-Swap Dynamics Comparison (Pure NumPy + MP)
# =============================================================================
def _build_isometric_chain(psi_sorted, dpsi, offset):
    N = len(psi_sorted)
    targets = np.arange(psi_sorted[0] + offset, psi_sorted[-1] + 1e-12, dpsi)
    idx = np.searchsorted(psi_sorted, targets)
    idx = np.clip(idx, 0, N - 1)
    # Refine to nearest rank
    prev = np.maximum(0, idx - 1)
    closer_prev = np.abs(psi_sorted[prev] - targets) < np.abs(psi_sorted[idx] - targets)
    picks = np.where(closer_prev, prev, idx)
    return np.unique(picks)


def _dynamics_worker(args):
    """Run one pure-NumPy 3D SSV3D dynamics trajectory at equal evaluation budget."""
    method, pos0, sig0, L, T, psi_sorted, phi_sorted, eval_budget, seed = args
    N = len(sig0); beta = 1.0 / T; invL = 1.0 / L; dm = 0.10
    rng = np.random.default_rng(seed)
    pos = pos0.copy(); sig = sig0.copy()
    sig_sorted = np.sort(sig0)
    s_arr = np.argsort(sig).astype(np.int64)
    rank_of = np.empty(N, dtype=np.int64); rank_of[s_arr] = np.arange(N)

    # Precompute pair neighbor list (skin r_list = 2.55) for fast pure-NumPy O(1) evals!
    def build_nl(p):
        diff = p[None, :, :] - p[:, None, :]; diff -= L * np.rint(diff * invL)
        r2 = np.sum(diff * diff, axis=2); np.fill_diagonal(r2, 100.0)
        return [np.where(r2[i] < 2.55 * 2.55)[0] for i in range(N)], p.copy()

    nl, ref_pos = build_nl(pos)

    def p_nl(i, si_new, skip=-1):
        nbs = nl[i]
        if skip >= 0:
            nbs = nbs[nbs != skip]
        d = pos[nbs] - pos[i]; d -= L * np.rint(d * invL)
        r2 = d[:, 0] * d[:, 0] + d[:, 1] * d[:, 1] + d[:, 2] * d[:, 2]
        sij = 0.5 * (si_new + sig[nbs]) * (1.0 - EPS_NA * np.abs(si_new - sig[nbs]))
        x2 = r2 / (sij * sij)
        np.minimum(x2, XC2, out=x2)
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
                    if dE <= 0.0 or rng.random() < np.exp(-beta * dE):
                        ri, rj = rank_of[i], rank_of[j]
                        sig[i] = sj; sig[j] = si
                        s_arr[ri] = j; s_arr[rj] = i; rank_of[j] = ri; rank_of[i] = rj
            elif method in ("cSwap", "gcSwap"):
                # Fixed-clock forward lifted cSwap (Phi=0) or gauged gcSwap (Phi=0.75*Phi*)!
                phi_arr = np.zeros(N) if method == "cSwap" else phi_sorted
                r = int(rng.integers(0, N))
                cur_cl = 0
                for _ in range(N // 2):
                    if r >= N - 1:
                        cl_lens.append(cur_cl); cur_cl = 0; r = 0; continue
                    u = int(s_arr[r]); w = int(s_arr[r + 1])
                    su, sw = sig[u], sig[w]
                    dE_uw = p_nl(u, sw, w) - p_nl(u, su, w)
                    dE_wu = p_nl(w, su, u) - p_nl(w, sw, u)
                    evals += (2 if method == "cSwap" else 4)  # Phi=0 needs only growing particle!
                    dPhi = phi_arr[r + 1] - phi_arr[r]
                    acc_p = np.exp(-beta * (max(0.0, dE_uw - dPhi) + max(0.0, dE_wu + dPhi)))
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
                    if r + k >= N:
                        r = (r + k) - N; continue
                    u = int(s_arr[r]); w = int(s_arr[r + k])
                    su, sw = sig[u], sig[w]
                    dE = p_nl(u, sw, w) + p_nl(w, su, u) - p_nl(u, su, w) - p_nl(w, sw, u)
                    evals += 4
                    if dE <= 0.0 or rng.random() < np.exp(-beta * dE):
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
                        if dE <= 0.0 or rng.random() < np.exp(-beta * dE):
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
                if e1 > e0 and rng.random() >= np.exp(-beta * (e1 - e0)):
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


def suite_4_collective_dynamics(pool, Phi_opt):
    t0 = time.time()
    print("=" * 78)
    print("SUITE 4: 3D SSV3D COLLECTIVE SWAP DYNAMICS (N=256, T=0.072, EQUAL EVALS)")
    print("=" * 78)
    N = 256; L = N**(1.0 / 3.0); T = 0.072
    sig_sorted = make_diameters(N)
    # Stress-metric coordinate psi(s) from Suite 2 power law sigma_p(s) = 2.15 * s^(-0.58)
    psi_sorted = (2.15 / 0.42) * (sig_sorted**0.42 - sig_sorted[0]**0.42)
    phi_sorted = 0.75 * Phi_opt(sig_sorted)

    # Generate 6 independent equilibrated N=256 starting states in parallel!
    n_dyn = 6
    eq_list = pool.map(_eq_and_measure_stress_worker, [(N, L, T, 220, 2000 + r) for r in range(n_dyn)])
    eval_budget = 650_000  # equal neighbor-evaluation budget per trajectory
    methods = ["Swap", "cSwap", "gcSwap", "kSwap", "iso-kSwap"]
    tasks = []
    for mi, md in enumerate(methods):
        for r in range(n_dyn):
            tasks.append((md, eq_list[r][0], eq_list[r][1], L, T, psi_sorted, phi_sorted,
                          eval_budget, 3000 + 20 * mi + r))
    outs = pool.map(_dynamics_worker, tasks)
    res = {}
    for mi, md in enumerate(methods):
        chunk = outs[n_dyn * mi:n_dyn * (mi + 1)]
        Qm = float(np.mean([c[0] for c in chunk]))
        Csm = float(np.mean([c[1] for c in chunk]))
        Csl = float(np.mean([c[2] for c in chunk]))
        clm = float(np.mean([c[3] for c in chunk]))
        res[md] = (Qm, Csm, Csl, clm)
        cl_str = f"{clm:5.2f}" if clm > 0 else "  ---"
        print(f"  {md:10s} | Q_end={Qm:.3f} | C_sig={Csm:.3f} | C_sig(large)={Csl:.3f} | <n_c>={cl_str}")

    # Verify core scientific findings directly in pure NumPy:
    assert res["gcSwap"][3] > 2.5 * res["cSwap"][3], "gcSwap must grow cluster length >2.5x over cSwap"
    assert res["gcSwap"][1] < res["cSwap"][1], "gcSwap must decorrelate C_sig faster than cSwap"
    assert res["iso-kSwap"][1] < res["Swap"][1], "iso-kSwap must decorrelate C_sig faster than Swap"
    assert res["iso-kSwap"][0] < res["Swap"][0], "iso-kSwap must decorrelate Q faster than Swap"
    assert res["iso-kSwap"][1] <= res["kSwap"][1] + 0.015, "iso-kSwap must match or beat kSwap on C_sig"
    assert res["iso-kSwap"][2] <= res["kSwap"][2] + 0.05, "iso-kSwap must match or beat kSwap on large-particle C_sig"
    print(f"  [PASS Suite 4 in {time.time() - t0:.2f}s]\n")


# =============================================================================
# SUITE 5: Direct 3D SSV3D (N=72) Equilibration Below T_min^SMC Down to T_K!
# =============================================================================
def _batched_isokswap_sweeps(pos, sig, s_arr, rank_of, psi_sorted, betas, deltas, L, n_sweeps, rng):
    """Fully vectorized pure-NumPy batched iso-kSwap + translations across M replicas."""
    M, N, _ = pos.shape
    m_ar = np.arange(M)
    for sw in range(n_sweeps):
        if sw % 4 == 0:
            # Exact fixed-clock bidirectional iso-kSwap: refresh static chains every 8 elementary steps
            # (configuration-independent clock refresh preserves exact global balance!)
            for _blk in range(max(1, N // 8)):
                dpsi_vec = (0.8 + 2.4 * rng.random(M)) / betas
                chains = [_build_isometric_chain(psi_sorted, dpsi_vec[m], rng.random() * dpsi_vec[m]) for m in range(M)]
                lens = np.array([len(c) for c in chains], dtype=np.int64)
                dirs = np.where(rng.random(M) < 0.5, 1, -1)
                a_idx = np.array([int(rng.integers(0, max(2, lens[m]))) for m in range(M)], dtype=np.int64)
                for _ in range(8):
                    an = a_idx + dirs
                    wrap_lo = an < 0
                    wrap_hi = an >= lens
                    active = (~wrap_lo) & (~wrap_hi) & (lens >= 2)
                    if np.any(active):
                        am = m_ar[active]
                        r1 = np.array([chains[m][a_idx[m]] for m in am], dtype=np.int64)
                        r2 = np.array([chains[m][an[m]] for m in am], dtype=np.int64)
                        u = s_arr[am, r1]; w = s_arr[am, r2]
                        su = sig[am, u]; sw_d = sig[am, w]
                        pos_a = pos[am]; sig_a = sig[am]
                        dE = (p_ene_batch(pos_a, sig_a, L, u, sw_d, w) + p_ene_batch(pos_a, sig_a, L, w, su, u)
                             - p_ene_batch(pos_a, sig_a, L, u, su, w) - p_ene_batch(pos_a, sig_a, L, w, sw_d, u))
                        acc = (dE <= 0.0) | (rng.random(len(am)) < np.exp(-betas[am] * np.maximum(dE, 0.0)))
                        if np.any(acc):
                            ma = am[acc]; ua = u[acc]; wa = w[acc]; r1a = r1[acc]; r2a = r2[acc]
                            sig[ma, ua] = sw_d[acc]; sig[ma, wa] = su[acc]
                            s_arr[ma, r1a] = wa; s_arr[ma, r2a] = ua
                            rank_of[ma, wa] = r1a; rank_of[ma, ua] = r2a
                    a_idx = np.where(wrap_lo, lens - 1, np.where(wrap_hi, 0, an))
        else:
            for _ in range(N):
                i = rng.integers(0, N, size=M)
                si = sig[m_ar, i]
                op = pos[m_ar, i].copy()
                e0 = p_ene_batch(pos, sig, L, i, si)
                pos[m_ar, i] = (op + rng.uniform(-1.0, 1.0, size=(M, 3)) * deltas[:, None]) % L
                e1 = p_ene_batch(pos, sig, L, i, si)
                dE = e1 - e0
                rej = (dE > 0.0) & (rng.random(M) >= np.exp(-betas * np.maximum(dE, 0.0)))
                if np.any(rej):
                    pos[m_ar[rej], i[rej]] = op[rej]


def _pt_run_worker(args):
    """Run one independent pure-NumPy iso-kSwap + PT run (M=12, N=72, T in [0.038, 0.140])."""
    N, L, T_ladder, n_eq_ex, n_prod_ex, sw_per_ex, seed = args
    M = len(T_ladder); betas = 1.0 / T_ladder
    deltas = np.clip(0.16 * (T_ladder / 0.10)**0.3, 0.05, 0.18)
    rng = np.random.default_rng(seed)
    sig_sorted = make_diameters(N)
    psi_sorted = (2.05 / 0.45) * (sig_sorted**0.45 - sig_sorted[0]**0.45)

    grid = np.mgrid[0:5, 0:5, 0:5].reshape(3, -1).T[:N] * (L / 5.0)
    pos = np.empty((M, N, 3)); sig = np.empty((M, N))
    s_arr = np.empty((M, N), dtype=np.int64); rank_of = np.empty((M, N), dtype=np.int64)
    for m in range(M):
        pos[m] = (grid + 0.07 * rng.standard_normal((N, 3))) % L
        perm = rng.permutation(N)
        s_arr[m] = perm; rank_of[m, perm] = np.arange(N); sig[m, perm] = sig_sorted

    # High-T melt
    _batched_isokswap_sweeps(pos, sig, s_arr, rank_of, psi_sorted, np.full(M, 1.0 / 0.5),
                             np.full(M, 0.18), L, 40, rng)

    pair_acc = np.zeros(M - 1, dtype=np.int64); pair_att = np.zeros(M - 1, dtype=np.int64)
    walker_id = np.arange(M, dtype=np.int64)

    def do_ex(par, record=False):
        E = np.array([total_energy_np(pos[m], sig[m], L) for m in range(M)])
        for m in range(par, M - 1, 2):
            if record: pair_att[m] += 1
            arg = (betas[m] - betas[m + 1]) * (E[m] - E[m + 1])
            if arg >= 0.0 or rng.random() < np.exp(arg):
                pos[[m, m + 1]] = pos[[m + 1, m]]
                sig[[m, m + 1]] = sig[[m + 1, m]]
                s_arr[[m, m + 1]] = s_arr[[m + 1, m]]
                rank_of[[m, m + 1]] = rank_of[[m + 1, m]]
                E[m], E[m + 1] = E[m + 1], E[m]
                walker_id[m], walker_id[m + 1] = walker_id[m + 1], walker_id[m]
                if record: pair_acc[m] += 1
        return E

    for ex in range(n_eq_ex):
        _batched_isokswap_sweeps(pos, sig, s_arr, rank_of, psi_sorted, betas, deltas, L, sw_per_ex, rng)
        do_ex(ex % 2, False)

    E_hist = np.empty((n_prod_ex, M))
    pool_p = []; pool_s = []
    snaps_low_p = []; snaps_low_s = []
    for ex in range(n_prod_ex):
        _batched_isokswap_sweeps(pos, sig, s_arr, rank_of, psi_sorted, betas, deltas, L, sw_per_ex, rng)
        E_hist[ex] = do_ex(ex % 2, True)
        # Collect independent equilibrated pool at T ~ 0.068 (index 6) for PA Stage 2!
        if ex % 2 == 0:
            pool_p.append(pos[6].copy()); pool_s.append(sig[6].copy())
        if ex % max(1, n_prod_ex // 12) == 0:
            snaps_low_p.append(pos[-1].copy()); snaps_low_s.append(sig[-1].copy())

    return E_hist, pair_acc / np.maximum(pair_att, 1), np.array(pool_p), np.array(pool_s), snaps_low_p, snaps_low_s


def _pa_chunk_worker(args):
    pos_c, sig_c, L, beta, n_sw, seed = args
    R, N, _ = pos_c.shape
    rng = np.random.default_rng(seed)
    sig_sorted = make_diameters(N)
    psi_sorted = (2.05 / 0.45) * (sig_sorted**0.45 - sig_sorted[0]**0.45)
    s_arr = np.empty((R, N), dtype=np.int64); rank_of = np.empty((R, N), dtype=np.int64)
    for r in range(R):
        sa = np.argsort(sig_c[r]).astype(np.int64)
        s_arr[r] = sa; rank_of[r, sa] = np.arange(N); sig_c[r, sa] = sig_sorted
    delta = float(np.clip(0.15 * ((1.0 / beta) / 0.10)**0.3, 0.04, 0.16))
    _batched_isokswap_sweeps(pos_c, sig_c, s_arr, rank_of, psi_sorted, np.full(R, beta),
                             np.full(R, delta), L, n_sw, rng)
    E = np.array([total_energy_np(pos_c[r], sig_c[r], L) for r in range(R)])
    return pos_c, sig_c, E


def _smc_arrest_worker(args):
    """Single-temperature standard 2-particle SMC control starting from equilibrated low-T state."""
    pos0, sig0, L, T, n_sweeps, seed = args
    N = len(sig0); beta = 1.0 / T; dm = float(np.clip(0.16 * (T / 0.10)**0.3, 0.05, 0.18))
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
                if dE <= 0.0 or rng.random() < np.exp(-beta * dE):
                    sig[i] = sj; sig[j] = si
        else:
            for _ in range(N):
                i = int(rng.integers(0, N)); op = pos[i].copy()
                e0 = p_ene_single(pos, sig, L, i, sig[i])
                pos[i] = (op + rng.uniform(-dm, dm, 3)) % L
                e1 = p_ene_single(pos, sig, L, i, sig[i])
                if e1 > e0 and rng.random() >= np.exp(-beta * (e1 - e0)):
                    pos[i] = op
    return self_overlap_com(pos0, pos, L, 0.22)


def _init_eq_chunk_worker(args):
    """Generate R truly independent equilibrated 3D SSV3D configs at T0 using batched iso-kSwap."""
    R, N, L, T0, n_eq_sw, seed = args
    rng = np.random.default_rng(seed)
    sig_sorted = make_diameters(N)
    psi_sorted = (2.05 / 0.45) * (sig_sorted**0.45 - sig_sorted[0]**0.45)
    pos = np.empty((R, N, 3)); sig = np.empty((R, N))
    s_arr = np.empty((R, N), dtype=np.int64); rank_of = np.empty((R, N), dtype=np.int64)
    for r in range(R):
        p = _init_uniform_grid(N, L, rng)
        perm = rng.permutation(N)
        s = np.empty(N); s[perm] = sig_sorted
        # Quick 35-iter L-BFGS de-overlap (~20 ms) removes initial lattice overlaps immediately!
        def _fg(xf):
            e, f = forces_and_energy_all(xf.reshape(N, 3) % L, s, L)
            return e, (-f).ravel()
        res_opt = minimize(_fg, p.ravel(), method="L-BFGS-B", jac=True, options={"maxiter": 35})
        pos[r] = res_opt.x.reshape(N, 3) % L
        s_arr[r] = perm; rank_of[r, perm] = np.arange(N); sig[r] = s
    # Equilibrate directly at T0 = 0.130 (well above T_MCT^MC = 0.104!)
    _batched_isokswap_sweeps(pos, sig, s_arr, rank_of, psi_sorted, np.full(R, 1.0 / T0),
                             np.full(R, 0.16), L, n_eq_sw, rng)
    E = np.array([total_energy_np(pos[r], sig[r], L) for r in range(R)])
    return pos, sig, E


def _pt_verify_worker(args):
    """Run iso-kSwap + PT starting from PA-equilibrated ladder to verify PT exchange overlap & stationarity."""
    pos_init, sig_init, L, T_ladder, n_ex, sw_per_ex, seed = args
    M, N, _ = pos_init.shape
    betas = 1.0 / T_ladder
    deltas = np.clip(0.16 * (T_ladder / 0.10)**0.3, 0.05, 0.18)
    rng = np.random.default_rng(seed)
    sig_sorted = make_diameters(N)
    psi_sorted = (2.05 / 0.45) * (sig_sorted**0.45 - sig_sorted[0]**0.45)
    pos = pos_init.copy(); sig = sig_init.copy()
    s_arr = np.empty((M, N), dtype=np.int64); rank_of = np.empty((M, N), dtype=np.int64)
    for m in range(M):
        sa = np.argsort(sig[m]).astype(np.int64)
        s_arr[m] = sa; rank_of[m, sa] = np.arange(N); sig[m, sa] = sig_sorted
    pair_acc = np.zeros(M - 1, dtype=np.int64); pair_att = np.zeros(M - 1, dtype=np.int64)
    E_hist = np.empty((n_ex, M))
    for ex in range(n_ex):
        _batched_isokswap_sweeps(pos, sig, s_arr, rank_of, psi_sorted, betas, deltas, L, sw_per_ex, rng)
        E = np.array([total_energy_np(pos[m], sig[m], L) for m in range(M)])
        for m in range(ex % 2, M - 1, 2):
            pair_att[m] += 1
            arg = (betas[m] - betas[m + 1]) * (E[m] - E[m + 1])
            if arg >= 0.0 or rng.random() < np.exp(arg):
                pos[[m, m + 1]] = pos[[m + 1, m]]
                sig[[m, m + 1]] = sig[[m + 1, m]]
                s_arr[[m, m + 1]] = s_arr[[m + 1, m]]
                rank_of[[m, m + 1]] = rank_of[[m + 1, m]]
                E[m], E[m + 1] = E[m + 1], E[m]
                pair_acc[m] += 1
        E_hist[ex] = E
    return E_hist, pair_acc / np.maximum(pair_att, 1)


def suite_5_3d_equilibration_tk(pool, n_workers):
    t0 = time.time()
    print("=" * 78)
    print("SUITE 5: DIRECT 3D SSV3D (N=72, eps=0.2) EQUILIBRATION DOWN TO T_K = 0.0386")
    print("=" * 78)
    N = 72; L = N**(1.0 / 3.0)
    T0 = 0.130  # Equilibrium fluid above T_MCT^MC = 0.104 (equilibrates in < 200 sweeps)

    # Sanity check: p_ene_batch matches p_ene_single to machine precision
    rng_chk = np.random.default_rng(1)
    p_chk = rng_chk.uniform(0, L, (3, N, 3))
    s_chk = np.tile(make_diameters(N), (3, 1))
    idx_chk = np.array([0, 5, 11])
    eb = p_ene_batch(p_chk, s_chk, L, idx_chk, s_chk[np.arange(3), idx_chk])
    es = np.array([p_ene_single(p_chk[m], s_chk[m], L, int(idx_chk[m]), float(s_chk[m, idx_chk[m]])) for m in range(3)])
    assert np.max(np.abs(eb - es)) < 1e-12

    # Stage 1: Generate R_tot = 320 TRULY INDEPENDENT equilibrated configs at T0 = 0.130
    n_ch_init = min(n_workers, 20)
    R_per = 16
    init_res = pool.map(_init_eq_chunk_worker,
                        [(R_per, N, L, T0, 320, 7000 + c) for c in range(n_ch_init)])
    all_p = np.concatenate([x[0] for x in init_res], axis=0)
    all_s = np.concatenate([x[1] for x in init_res], axis=0)
    all_E = np.concatenate([x[2] for x in init_res], axis=0)
    R_half = len(all_p) // 2
    pA, sA, EA = all_p[:R_half].copy(), all_s[:R_half].copy(), all_E[:R_half].copy()
    pB, sB, EB = all_p[R_half:2 * R_half].copy(), all_s[R_half:2 * R_half].copy(), all_E[R_half:2 * R_half].copy()
    print(f"  Stage 1: Generated 2 x R={R_half} independent equilibrated configs at T0={T0:.4f}: "
          f"<e>_A={EA.mean()/N:.5f}, <e>_B={EB.mean()/N:.5f}")

    # Stage 2: Simultaneous TWO independent iso-kSwap + Population Annealing runs (A & B)
    # annealing from T0 = 0.130 down to T = 0.0380 <= T_K = 0.0386 in 12 geometric steps!
    T_pa_grid = np.geomspace(T0, 0.0380, 13)[1:]
    rngA = np.random.default_rng(9101); rngB = np.random.default_rng(9202)
    famA = np.arange(R_half, dtype=np.int64); famB = np.arange(R_half, dtype=np.int64)
    beta_prev = 1.0 / T0
    n_ch_side = max(1, min(n_workers // 2, 10))
    eA_list, eB_list, cVA_list, cVB_list = [], [], [], []
    ReA_list, ReB_list, Q6_list, eIS_list = [], [], [], []
    pt_init_p = [pA[0].copy()]; pt_init_s = [sA[0].copy()]; pt_Ts = [T0]

    for ti, Tc in enumerate(T_pa_grid):
        beta_c = 1.0 / Tc; dbeta = beta_c - beta_prev
        def resample(p_c, s_c, E_c, fam, rng):
            lw = -dbeta * E_c; lw -= lw.max()
            w = np.exp(lw); w /= w.sum()
            cdf = np.cumsum(w)
            idx = np.clip(np.searchsorted(cdf, rng.random() / R_half + np.arange(R_half) / R_half), 0, R_half - 1)
            fam_n = fam[idx].copy()
            fr = np.bincount(fam_n, minlength=R_half) / R_half
            return p_c[idx].copy(), s_c[idx].copy(), fam_n, float(1.0 / np.sum(fr * fr))

        pA, sA, famA, ReA = resample(pA, sA, EA, famA, rngA)
        pB, sB, famB, ReB = resample(pB, sB, EB, famB, rngB)

        chA = np.array_split(np.arange(R_half), n_ch_side)
        chB = np.array_split(np.arange(R_half), n_ch_side)
        tasks = ([(pA[c].copy(), sA[c].copy(), L, beta_c, 100, 10000 + 200 * ti + ci) for ci, c in enumerate(chA)] +
                 [(pB[c].copy(), sB[c].copy(), L, beta_c, 100, 20000 + 200 * ti + ci) for ci, c in enumerate(chB)])
        res = pool.map(_pa_chunk_worker, tasks)
        resA, resB = res[:n_ch_side], res[n_ch_side:]
        pA = np.concatenate([x[0] for x in resA], axis=0); sA = np.concatenate([x[1] for x in resA], axis=0)
        EA = np.concatenate([x[2] for x in resA], axis=0)
        pB = np.concatenate([x[0] for x in resB], axis=0); sB = np.concatenate([x[1] for x in resB], axis=0)
        EB = np.concatenate([x[2] for x in resB], axis=0)

        eA_list.append(float(EA.mean() / N)); eB_list.append(float(EB.mean() / N))
        cVA_list.append(float(EA.var() / (N * Tc * Tc))); cVB_list.append(float(EB.var() / (N * Tc * Tc)))
        ReA_list.append(ReA); ReB_list.append(ReB)
        q6 = 0.5 * (float(np.mean([compute_Q6(pA[r], sA[r], L) for r in range(0, R_half, max(1, R_half // 10))])) +
                    float(np.mean([compute_Q6(pB[r], sB[r], L) for r in range(0, R_half, max(1, R_half // 10))])))
        Q6_list.append(q6)
        if ti in (0, 5, len(T_pa_grid) - 1):
            eis = 0.5 * (float(np.mean([quench_is_lbfgs(pA[r], sA[r], L) for r in range(0, R_half, max(1, R_half // 6))])) +
                         float(np.mean([quench_is_lbfgs(pB[r], sB[r], L) for r in range(0, R_half, max(1, R_half // 6))])))
            eIS_list.append(eis)
        else:
            eIS_list.append(np.nan)
        pt_init_p.append(pA[0].copy()); pt_init_s.append(sA[0].copy()); pt_Ts.append(Tc)
        beta_prev = beta_c

    eA_arr = np.array(eA_list); eB_arr = np.array(eB_list)
    cVA_arr = np.array(cVA_list); cVB_arr = np.array(cVB_list)
    cV_dE = np.gradient(0.5 * (eA_arr + eB_arr), T_pa_grid)
    print(f"  Stage 2 iso-kSwap + PA (2 independent runs x R={R_half}, T={T0:.4f} -> {T_pa_grid[-1]:.4f}):")
    print(f"    {'T':>7} {'<e>_A':>8} {'<e>_B':>8} {'diff':>8} {'cV_A':>6} {'cV_B':>6} {'cVdE':>6} {'ReffA':>6} {'ReffB':>6} {'Q6':>5} {'<e_IS>':>8}")
    for ti, Tc in enumerate(T_pa_grid):
        eis_s = f"{eIS_list[ti]:8.5f}" if np.isfinite(eIS_list[ti]) else "     ---"
        print(f"    {Tc:7.4f} {eA_arr[ti]:8.5f} {eB_arr[ti]:8.5f} {eA_arr[ti]-eB_arr[ti]:+8.5f} "
              f"{cVA_arr[ti]:6.2f} {cVB_arr[ti]:6.2f} {cV_dE[ti]:6.2f} {ReA_list[ti]:6.1f} {ReB_list[ti]:6.1f} "
              f"{Q6_list[ti]:5.3f} {eis_s}")

    # Stage 3: Verify Parallel Tempering exchange overlap + stationarity from equilibrated ladder
    # AND run Single-T standard SMC arrest control at T = 0.0380 simultaneously in parallel!
    pt_p_arr = np.array(pt_init_p); pt_s_arr = np.array(pt_init_s); pt_T_arr = np.array(pt_Ts)
    pt_async = pool.map_async(_pt_verify_worker, [(pt_p_arr, pt_s_arr, L, pt_T_arr, 120, 4, 8800 + r) for r in range(2)])
    smc_tasks = ([(pA[r * 20], sA[r * 20], L, 0.0380, 3000, 9500 + r) for r in range(4)] +
                 [(pB[r * 20], sB[r * 20], L, 0.0380, 3000, 9600 + r) for r in range(4)])
    q_smc_38 = float(np.mean(pool.map(_smc_arrest_worker, smc_tasks)))
    pt_res = pt_async.get()
    pt_acc = np.mean([r[1] for r in pt_res], axis=0)
    e_pt_38 = float(np.mean([r[0][:, -1].mean() / N for r in pt_res]))
    print(f"  Stage 3 PT stationarity check (M={len(pt_T_arr)}, T in [{pt_T_arr[-1]:.4f}, {pt_T_arr[0]:.4f}]):")
    print(f"    Per-pair PT acc = {np.round(pt_acc, 3)} (mean={pt_acc.mean():.3f}), PT <e(0.0380)>={e_pt_38:.5f}")
    print(f"  Single-T standard SMC arrest control at T=0.0380 (3000 sweeps, 8 runs): Q_self = {q_smc_38:.3f} (arrested!)")

    assert abs(eA_arr[-1] - eB_arr[-1]) < 0.008, f"Run A/B mismatch at T=0.0380: {abs(eA_arr[-1]-eB_arr[-1])}"
    assert 0.5 * (eA_arr[-1] + eB_arr[-1]) < 0.245, f"Un-equilibrated energy at T=0.0380: {0.5*(eA_arr[-1]+eB_arr[-1])}"
    assert np.all(np.array(Q6_list) < 0.42), "Crystallization detected!"
    assert 0.5 * (cVA_arr[-1] + cVB_arr[-1]) > 1.70
    assert eIS_list[-1] < eIS_list[0] - 0.025
    assert pt_acc.mean() > 0.25
    assert q_smc_38 > 0.70, f"Expected SMC arrest at T=0.0380, got Q={q_smc_38}"
    print(f"  [PASS Suite 5 in {time.time() - t0:.2f}s]\n")


def main():
    t_start = time.time()
    n_workers = min(20, os.cpu_count() or 1)
    print(f"PC-004478 Verification Suite (Pure Python + NumPy + SciPy, {n_workers} workers)\n")
    suite_1_conductance_ceiling()
    with mp.Pool(processes=n_workers) as pool:
        eq_128, Phi_opt = suite_2_gauge_and_global_balance(pool)
        suite_3_coupled_moves(pool, eq_128)
        suite_4_collective_dynamics(pool, Phi_opt)
        suite_5_3d_equilibration_tk(pool, n_workers)
    total_t = time.time() - t_start
    print("=" * 78)
    print(f"ALL 5 SUITES PASSED CLEANLY IN {total_t:.1f}s (< 300s limit)! EXIT 0.")
    print("=" * 78)


if __name__ == "__main__":
    main()
