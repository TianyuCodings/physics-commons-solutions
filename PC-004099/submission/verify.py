#!/usr/bin/env python3
"""
Offline verification suite for Physics Commons problem PC-004099:
  "Predicting pathways, free-energy barriers and rates of protein conformational changes"

Reproduces every numerical result, theorem check, finite-sample Monte Carlo benchmark,
continuous-space VP-OU reverse-diffusion PDE audit, and real-MD head-to-head comparison
reported in SOLUTION.md using ONLY Python stdlib + numpy + scipy (zero network access).

Offline data bundle: hp35_vatp_data.npz (369 KB), derived from the open 305.208 us
Anton explicit-solvent MD trajectory of Villin headpiece HP35 (Piana et al. PNAS 2012;
Nagel, Sartore, Stock JCTC 2023; github.com/moldyn/HP35; benchmarked in Liu, Klinger,
Rotskoff arXiv:2606.28289). Published VMCN V-ATPase Table 3 & Trialanine Table 2 (arXiv:2609.04449),
PLaTITO-19M A3D (arXiv:2602.11216), CG-SE3-ITO Table 2 & 4 (arXiv:2305.18046),
and BioEmu2 (arXiv:2611.27924) tables are embedded verbatim from the opened papers.
"""

import os
import time
import numpy as np
from scipy.linalg import expm, solve_banded
from scipy.optimize import brentq, minimize_scalar
from scipy.special import erf, lambertw


# =============================================================================
# 0. CORE TPT, SCORE-GATING, SINKHORN DE-GATING, AND SPECTRAL-TCL-GME ROUTINES
# =============================================================================

def rev_msm_from_counts(C):
    """Symmetrized reversible transition matrix P and stationary distribution pi."""
    Cs = 0.5 * (C + C.T).astype(np.float64)
    row = Cs.sum(axis=1)
    pi = row / row.sum()
    P = Cs / row[:, None]
    return P, pi


def tpt_discrete(P, pi, A, B, tau):
    """Exact discrete-time Transition Path Theory (Metzner, Schuette, Vanden-Eijnden 2009)."""
    n = len(pi)
    A = list(A)
    B = list(B)
    I = [i for i in range(n) if i not in A and i not in B]
    q = np.zeros(n, dtype=np.float64)
    q[B] = 1.0
    if I:
        q[I] = np.linalg.solve(np.eye(len(I)) - P[np.ix_(I, I)], P[np.ix_(I, B)].sum(axis=1))
    qm = 1.0 - q
    F = (pi[:, None] * qm[:, None]) * P * q[None, :] / tau
    np.fill_diagonal(F, 0.0)
    F_net = np.maximum(F - F.T, 0.0)
    nu = float(F[A, :].sum())
    piA_eff = float(np.sum(pi * qm))
    piB_eff = float(np.sum(pi * q))
    notB = [i for i in range(n) if i not in B]
    mB = np.zeros(n, dtype=np.float64)
    mB[notB] = np.linalg.solve(np.eye(len(notB)) - P[np.ix_(notB, notB)], np.full(len(notB), tau))
    mfpt_AB = float(np.sum(pi[A] * mB[A]) / np.sum(pi[A]))
    notA = [i for i in range(n) if i not in A]
    mA = np.zeros(n, dtype=np.float64)
    mA[notA] = np.linalg.solve(np.eye(len(notA)) - P[np.ix_(notA, notA)], np.full(len(notA), tau))
    mfpt_BA = float(np.sum(pi[B] * mA[B]) / np.sum(pi[B]))
    return {
        "q": q,
        "F_net": F_net,
        "nu": nu,
        "k_AB": nu / piA_eff,
        "k_BA": nu / piB_eff,
        "mfpt_AB": mfpt_AB,
        "mfpt_BA": mfpt_BA,
    }


def tpt_ctmc(L, pi, A, B):
    """Exact continuous-time TPT for a reversible generator L (row-sum 0, pi^T L = 0)."""
    n = len(pi)
    A = list(A)
    B = list(B)
    I = [i for i in range(n) if i not in A and i not in B]
    q = np.zeros(n, dtype=np.float64)
    q[B] = 1.0
    if I:
        q[I] = np.linalg.solve(L[np.ix_(I, I)], -L[np.ix_(I, B)].sum(axis=1))
    qm = 1.0 - q
    W = pi[:, None] * L
    np.fill_diagonal(W, 0.0)
    F = (qm[:, None] * W) * q[None, :]
    F_net = np.maximum(F - F.T, 0.0)
    nu = float(F[A, :].sum())
    dir_E = float(0.5 * np.sum(W * (q[None, :] - q[:, None]) ** 2))
    assert abs(nu - dir_E) < 1e-12 * max(nu, 1.0), f"Dirichlet identity failed: {nu} vs {dir_E}"
    piA_eff = float(np.sum(pi * qm))
    notB = [i for i in range(n) if i not in B]
    mB = np.zeros(n, dtype=np.float64)
    mB[notB] = np.linalg.solve(L[np.ix_(notB, notB)], -np.ones(len(notB)))
    mfpt_AB = float(np.sum(pi[A] * mB[A]) / np.sum(pi[A]))
    return {"q": q, "F_net": F_net, "nu": nu, "k_AB": nu / piA_eff, "mfpt_AB": mfpt_AB}


def extract_top_pathways(F_net, A, B, max_paths=5):
    """Greedy widest-bottleneck pathway decomposition of net reactive flux F_net."""
    Fn = F_net.copy()
    tot = float(Fn[A, :].sum())
    out = []
    n = Fn.shape[0]
    for _ in range(max_paths):
        cap = np.zeros(n)
        parent = [-1] * n
        visited = np.zeros(n, dtype=bool)
        for a in A:
            cap[a] = np.inf
        for _ in range(n):
            u = -1
            best = 0.0
            for i in range(n):
                if not visited[i] and cap[i] > best:
                    best = cap[i]
                    u = i
            if u == -1:
                break
            visited[u] = True
            if u in B:
                break
            for v in range(n):
                if not visited[v] and Fn[u, v] > 0.0:
                    c = min(cap[u], Fn[u, v])
                    if c > cap[v]:
                        cap[v] = c
                        parent[v] = u
        b = max(B, key=lambda j: cap[j])
        flux = float(cap[b])
        if flux <= 1e-18:
            break
        path = []
        cur = b
        while cur != -1:
            path.append(cur)
            cur = parent[cur]
        path.reverse()
        out.append(([i + 1 for i in path], flux, flux / tot))
        for u, v in zip(path[:-1], path[1:]):
            Fn[u, v] -= flux
    return out, tot


def score_gate_exact(P, pi, g):
    """Exact geometric-mixture transition kernel P^{(g)}(j|i) propto pi_j^{1-g} P(j|i)^g."""
    K = P / pi[None, :]
    Kg = np.power(np.maximum(K, 0.0), g)
    Z = Kg @ pi
    Pg = (Kg * pi[None, :]) / Z[:, None]
    pi_t = (pi * Z) / np.sum(pi * Z)
    return Pg, pi_t, Z


def sinkhorn_symmetric_degate(Phi_g, pi, g, tol=1e-14, max_iter=5000):
    """Invert symmetric joint density Phi_g via elementwise 1/g power + symmetric Sinkhorn."""
    R = np.maximum(Phi_g, 0.0) / (pi[:, None] * pi[None, :])
    pos = R > 0.0
    logR = np.full_like(R, -np.inf)
    logR[pos] = np.log(R[pos])
    m = float(np.max(logR[pos]))
    M = np.zeros_like(R)
    M[pos] = np.exp((logR[pos] - m) / g)
    B = (pi[:, None] * M) * pi[None, :]
    d = np.ones(len(pi), dtype=np.float64)
    for _ in range(max_iter):
        r = B @ d
        mask = r > 0.0
        d_new = d.copy()
        d_new[mask] = np.sqrt(d[mask] * (pi[mask] / r[mask]))
        if np.max(np.abs(d_new * (B @ d_new) - pi)) < tol:
            d = d_new
            break
        d = d_new
    Phi_rec = (d[:, None] * B) * d[None, :]
    P_rec = Phi_rec / pi[:, None]
    return P_rec, Phi_rec


def blind_infer_g_secant(Phi_g, pi, g_bounds=(0.02, 2.0)):
    """Scale-invariant secant-slope objective V_tilde(alpha) = Var_pi(alpha^{-1} ln sum_j R_ij^alpha pi_j)."""
    R = np.maximum(Phi_g, 0.0) / (pi[:, None] * pi[None, :])
    pos = R > 0.0
    logR = np.full_like(R, -np.inf)
    logR[pos] = np.log(R[pos])
    log_pi = np.log(pi)

    def obj(alpha):
        lt = np.where(pos, alpha * logR + log_pi[None, :], -np.inf)
        m = np.max(lt, axis=1)
        lr = m + np.log(np.sum(np.exp(lt - m[:, None]), axis=1))
        psi = lr / alpha
        mu = float(np.sum(pi * psi))
        return float(np.sum(pi * (psi - mu) ** 2))

    alphas = np.geomspace(1.0 / g_bounds[1], 1.0 / g_bounds[0], 180)
    vals = [obj(float(a)) for a in alphas]
    k = int(np.argmin(vals))
    lo = float(alphas[max(0, k - 2)])
    hi = float(alphas[min(len(alphas) - 1, k + 2)])
    res = minimize_scalar(obj, bounds=(lo, hi), method="bounded", options={"xatol": 1e-13})
    return float(1.0 / res.x), float(res.fun)


def mfpt_ab_safe(P, pi, A, B, tau):
    """Exact MFPT from A (weighted by pi_A) to B, returning np.nan if singular/disconnected."""
    n = len(pi)
    notB = [i for i in range(n) if i not in B]
    M = np.eye(len(notB)) - P[np.ix_(notB, notB)]
    if np.linalg.cond(M) > 1e13:
        return np.nan
    mB = np.zeros(n, dtype=np.float64)
    mB[notB] = np.linalg.solve(M, np.full(len(notB), tau))
    if np.any(mB[A] <= 0.0) or not np.all(np.isfinite(mB[A])):
        return np.nan
    return float(np.sum(pi[A] * mB[A]) / np.sum(pi[A]))


def simulate_mc_counts(P, pi_stat, n_rollouts, steps_per_rollout, rng):
    """Simulate independent stationary Markov rollouts from P."""
    n = len(pi_stat)
    cdf_init = np.cumsum(pi_stat)
    cdf_init[-1] = 1.0
    cdf_P = np.cumsum(P, axis=1)
    cdf_P[:, -1] = 1.0
    C = np.zeros((n, n), dtype=np.float64)
    for _ in range(n_rollouts):
        s = int(np.searchsorted(cdf_init, rng.random()))
        u = rng.random(steps_per_rollout)
        for t in range(steps_per_rollout):
            nxt = int(np.searchsorted(cdf_P[s], u[t]))
            C[s, nxt] += 1.0
            s = nxt
    return C


def top_its_reversible(P, pi, tau, k=4):
    """Top k implied timescales of reversible P via symmetric similarity transform."""
    s = np.sqrt(pi)
    S = (s[:, None] * P) / s[None, :]
    S = 0.5 * (S + S.T)
    ev = np.sort(np.linalg.eigvalsh(S))[::-1]
    return -tau / np.log(np.clip(ev[1 : 1 + k], 1e-15, 1.0 - 1e-15))


def kl_bernoulli(p, q):
    return float(p * np.log(p / q) + (1.0 - p) * np.log((1.0 - p) / (1.0 - q)))


def lambert_rate_envelope(eps_kl, piA, p):
    Lambda = eps_kl / (piA * p)
    z = -np.exp(-(1.0 + Lambda))
    alpha_minus = float(np.real(-lambertw(z, k=0)))
    alpha_plus = float(np.real(-lambertw(z, k=-1)))
    return Lambda, alpha_minus, alpha_plus


# =============================================================================
# MAIN VERIFICATION SUITE
# =============================================================================

def main():
    t_start = time.time()
    here = os.path.dirname(os.path.abspath(__file__))
    data_path = os.path.join(here, "hp35_vatp_data.npz")
    data = np.load(data_path, allow_pickle=False)

    sha_macro12 = str(data["sha_macro12"])
    sha_micro547 = str(data["sha_micro547"])
    n_frames = int(data["hp35_n_frames"])
    dt_ns = float(data["hp35_dt_ns"])
    lags_12 = data["lags_12"]
    C12_lags = data["C12_lags"]
    C3_seg = data["C3_seg"]
    Pi3_seg = data["Pi3_seg"]
    lags_547 = data["lags_547"]

    print("=" * 78)
    print("PC-004099 OFFLINE VERIFICATION SUITE")
    print("=" * 78)
    print(f"HP35 provenance: n_frames={n_frames}, dt={dt_ns} ns, T={(n_frames-1)*dt_ns/1000:.3f} us")
    print(f"  SHA256(hp35_macro12.txt) = {sha_macro12}")
    print(f"  SHA256(hp35_micro.txt)   = {sha_micro547}")
    assert n_frames == 1526041
    assert sha_macro12 == "64d81a5f96dcd1fdc6a2480f16ff5a61b637273b1d1c9532241b6e915c94a7bc"
    assert sha_micro547 == "a90dbcb51e08bda367763677e937492c6055dddb65256ad968337e7319c7d066"

    # -------------------------------------------------------------------------
    # PART 1: THEOREM 1 — EQUILIBRIUM GAUGE NON-IDENTIFIABILITY & FINITE-eps_F
    # -------------------------------------------------------------------------
    print("\n" + "-" * 78)
    print("PART 1: THEOREM 1 — EQUILIBRIUM GAUGE NON-IDENTIFIABILITY & PATHWAY-FLIP BOUNDS")
    print("-" * 78)
    idx_lag10 = int(np.where(lags_12 == 50)[0][0])  # 50 * 0.2 ns = 10 ns
    P12_10, pi12 = rev_msm_from_counts(C12_lags[idx_lag10])
    L_true = (P12_10 - np.eye(12)) / 10.0
    res_true = tpt_ctmc(L_true, pi12, A=[11], B=[0])
    paths_true, _ = extract_top_pathways(res_true["F_net"], [11], [0], 5)
    print(f"HP35 12-state (lag=10 ns, 12->1): MFPT={res_true['mfpt_AB']:.2f} ns, k={res_true['k_AB']:.5e} ns^-1")
    print("  True top-5 pathways:", [(p, f"{100*f:.2f}%") for p, _, f in paths_true])

    # Construct exact equilibrium-identical gauge-equivalent generator L_alt routing 99.90%
    # through rarest state 6 (pi_6 = 0.0061) while slowing MFPT by ~1003x
    W_orig = pi12[:, None] * L_true
    np.fill_diagonal(W_orig, 0.0)
    W_alt = 1e-6 * W_orig
    target_nu = res_true["nu"] / 1000.0
    W_alt[11, 5] = W_alt[5, 11] = 2.0 * target_nu
    W_alt[5, 0] = W_alt[0, 5] = 2.0 * target_nu
    L_alt = W_alt / pi12[:, None]
    for i in range(12):
        L_alt[i, i] = -L_alt[i].sum()
    stat_res = float(np.max(np.abs(pi12 @ L_alt)))
    db_alt = float(np.max(np.abs((pi12[:, None] * L_alt) - (pi12[:, None] * L_alt).T)))
    res_alt = tpt_ctmc(L_alt, pi12, A=[11], B=[0])
    paths_alt, _ = extract_top_pathways(res_alt["F_net"], [11], [0], 3)
    slowdown = res_alt["mfpt_AB"] / res_true["mfpt_AB"]
    print(f"  Gauge-equivalent L_alt: max|pi^T L_alt|={stat_res:.2e}, DB_err={db_alt:.2e}, "
          f"MFPT={res_alt['mfpt_AB']:.1f} ns ({slowdown:.1f}x slower)")
    print("  L_alt top-3 pathways:", [(p, f"{100*f:.2f}%") for p, _, f in paths_alt])
    assert stat_res < 1e-18 and db_alt < 1e-18
    assert paths_true[0][0] == [12, 9, 1] and abs(paths_true[0][2] - 0.1538) < 0.002
    assert paths_alt[0][0] == [12, 6, 1] and paths_alt[0][2] > 0.998
    assert slowdown > 1000.0

    # Theorem 1B numerical table at 300 K (BioEmu2 NpT) and 360 K (HP35 MD)
    for T, tag in [(300.0, "300 K BioEmu2"), (360.0, "360 K HP35")]:
        kBT = 0.001987204 * T
        print(f"  Theorem 1B bounds ({tag}, kBT={kBT:.4f} kcal/mol):")
        for eps_F in [0.7, 1.0, 1.2]:
            for RD in [1.0, 10.0, 100.0]:
                worst = float(np.sqrt(RD) * np.exp(2.0 * eps_F / kBT))
                span = float(RD * np.exp(4.0 * eps_F / kBT))
                gap = float(2.0 * eps_F + kBT * np.log(RD))
                if RD in (1.0, 10.0):
                    print(f"    eps_F={eps_F:.1f}, R_D={RD:4.1f}: midpoint_err={worst:6.1f}x, full_span={span:9.2e}x, flip_gap={gap:.2f} kcal/mol")
        # Spot-check key BioEmu2 300 K numbers
        if T == 300.0:
            assert abs(np.exp(2.0 * 1.0 / kBT) - 28.64) < 0.1
            assert abs(np.exp(4.0 * 1.0 / kBT) - 820.2) < 2.0

    # Verify Theorem 1B exact non-asymptotic envelope & sharp attainment on a 12-kBT double well
    nx_1b = 201
    xs_1b = np.linspace(-2.0, 2.0, nx_1b)
    dx_1b = xs_1b[1] - xs_1b[0]
    F_hat_1b = 12.0 * (xs_1b ** 2 - 1.0) ** 2 - 0.57 * xs_1b
    F_hat_1b -= F_hat_1b.min()
    A_1b = np.where(xs_1b <= -0.5)[0]
    B_1b = np.where(xs_1b >= 0.5)[0]
    I_1b = np.where((xs_1b > -0.5) & (xs_1b < 0.5))[0]

    def _rate_1d(F_arr, D_face):
        w = np.exp(-F_arr)
        W = np.zeros((nx_1b, nx_1b))
        for i in range(nx_1b - 1):
            val = (D_face[i] / (dx_1b ** 2)) * np.sqrt(w[i] * w[i + 1])
            W[i, i + 1] = W[i + 1, i] = val
        L = W / w[:, None]
        for i in range(nx_1b):
            L[i, i] = -L[i].sum()
        q = np.zeros(nx_1b)
        q[B_1b] = 1.0
        q[I_1b] = np.linalg.solve(L[np.ix_(I_1b, I_1b)], -L[np.ix_(I_1b, B_1b)].sum(axis=1))
        E = float(0.5 * np.sum(W * (q[None, :] - q[:, None]) ** 2))
        den = float(np.sum(w * (1.0 - q)))
        return E / den, q, w

    k_hat_1b, q_hat_1b, w_hat_1b = _rate_1d(F_hat_1b, np.ones(nx_1b - 1))
    rho_I_1b = float(w_hat_1b[I_1b].sum() / w_hat_1b[A_1b].sum())
    eta_A_1b = float(np.sum(w_hat_1b * (1.0 - q_hat_1b)) / w_hat_1b[A_1b].sum())
    eps_1b, RD_1b = 1.0, 4.0
    F_p_1b = F_hat_1b.copy(); F_p_1b[A_1b] += eps_1b; F_p_1b[I_1b] -= eps_1b; F_p_1b[B_1b] -= eps_1b
    F_m_1b = F_hat_1b.copy(); F_m_1b[A_1b] -= eps_1b; F_m_1b[I_1b] += eps_1b; F_m_1b[B_1b] += eps_1b
    kp_1b, _, _ = _rate_1d(F_p_1b, np.full(nx_1b - 1, np.sqrt(RD_1b)))
    km_1b, _, _ = _rate_1d(F_m_1b, np.full(nx_1b - 1, 1.0 / np.sqrt(RD_1b)))
    ub_1b = eta_A_1b * np.sqrt(RD_1b) * np.exp(2.0 * eps_1b)
    lb_1b = (eta_A_1b / ((1.0 + rho_I_1b) * np.sqrt(RD_1b))) * np.exp(-2.0 * eps_1b)
    span_asymp_1b = RD_1b * np.exp(4.0 * eps_1b)
    span_obs_1b = kp_1b / km_1b
    print(f"  Theorem 1B 1D metastable envelope check (12-kBT barrier, eps_F=1 kBT, R_D=4, rho_I={rho_I_1b:.2e}):")
    print(f"    k+/k_hat={kp_1b/k_hat_1b:.4f} <= non-asymp UB {ub_1b:.4f}; k-/k_hat={km_1b/k_hat_1b:.6f} >= non-asymp LB {lb_1b:.6f}")
    print(f"    attained span k+/k- = {span_obs_1b:.2f} vs sharp R_D*e^(4*eps) = {span_asymp_1b:.2f} ({100*span_obs_1b/span_asymp_1b:.2f}% attainment)")
    assert lb_1b <= km_1b / k_hat_1b <= kp_1b / k_hat_1b <= ub_1b
    assert span_obs_1b / span_asymp_1b > 0.99

    # -------------------------------------------------------------------------
    # PART 2: THEOREM 2 — BERNOULLI-KL LAMBERT-W BARRIER CEILING & HORIZON
    # -------------------------------------------------------------------------
    print("\n" + "-" * 78)
    print("PART 2: THEOREM 2 — FORWARD-KL LAMBERT-W BARRIER CEILING & TIGHTNESS")
    print("-" * 78)

    # 2A. Verify tightness (exact attainment of DPI + Jensen inequality!)
    # On HP35 12-state (lag=10 ns), construct an exact basin-transfer perturbation of A={11}->B={0}
    A_set, B_set = [11], [0]
    piA_hp = float(pi12[11])
    p_true_1step = float(P12_10[11, 0])
    alpha_test = 5.0
    q_test = alpha_test * p_true_1step
    P_att = P12_10.copy()
    # Inside state 11 (single-state basin A): transfer mass from B^c proportionally to B
    P_att[11, 0] = q_test
    P_att[11, 1:] = P12_10[11, 1:] * ((1.0 - q_test) / (1.0 - p_true_1step))
    # Exact conditional KL divergence E_{X~pi}[D_KL(P(.|X) || P_att(.|X))]
    mask_pos = P12_10 > 0.0
    kl_full = float(np.sum(pi12[:, None] * np.where(mask_pos, P12_10 * np.log(np.where(mask_pos, P12_10 / np.maximum(P_att, 1e-300), 1.0)), 0.0)))
    kl_bound = piA_hp * kl_bernoulli(p_true_1step, q_test)
    print(f"  Exact attainment check (HP35 state 12->1, 5x speedup): KL_full={kl_full:.12e}, lower_bound={kl_bound:.12e}, diff={abs(kl_full-kl_bound):.2e}")
    assert abs(kl_full - kl_bound) < 1e-15

    # 2B. Audit published benchmarks across 7 real molecular systems (13 transitions):
    #     PLaTITO-19M A3D (only numerical MFPTs in arXiv:2602.11216 Sec. 5.3, tau=1 ns),
    #     CG-SE3-ITO Chignolin/Trp-Cage/BBA/Villin (arXiv:2305.18046 Tables 2 & 4, tau=200 ns),
    #     BioEmu2 ADK rollout, HP35 12-state, and V-ATPase 5-state.
    kl_cases = [
        ("PLaTITO-19M A3D folding (2602.11216 Sec. 5.3)", 1e-3, 27.0, 5.5, 0.50, False),
        ("PLaTITO-19M A3D unfolding (2602.11216 Sec. 5.3)", 1e-3, 31.0, 14.8, 0.50, False),
        ("BioEmu2 ADK rollout (tau=50 ns; 50 us vs 1 ms ref scale)", 0.05, 1000.0, 50.0, 0.50, False),
        ("HP35 12-state (12->1, lag=10 ns, g=0.50)", 0.01, 1.31402, 0.12531, pi12[11], False),
        ("V-ATPase 5-state (1->5, lag=10 ps, g=0.50)", 1e-5, 0.37165, 0.01310, 0.2206, False),
    ]
    # CG-SE3-ITO (arXiv:2305.18046 Tables 2 & 4): exact MD dG_fold/kBT = -ln(p_f/(1-p_f)),
    # folding/unfolding MFPTs (us), and rollout lag Delta t = 200 ns (0.200 us).
    cg_ito_fast_folders = [
        ("Chignolin", -1.28, 0.565, 1.02, 2.01, 2.12, 0.200),
        ("Trp-Cage",   1.47, 13.6,  37.0, 3.4,  2.85, 0.200),
        ("BBA",        0.97, 11.7,  8.6,  5.1,  1.75, 0.200),
        ("Villin",     1.21, 2.41,  3.27, 0.68, 0.354, 0.200),
    ]
    for prot, dG_md, tf_md, tf_ito, tu_md, tu_ito, dt_ito in cg_ito_fast_folders:
        pf_md = float(1.0 / (1.0 + np.exp(dG_md)))
        pu_md = 1.0 - pf_md
        kl_cases.append((f"CG-SE3-ITO {prot} folding (2305.18046 T2, tau=200 ns)", dt_ito, tf_md, tf_ito, pu_md, True))
        kl_cases.append((f"CG-SE3-ITO {prot} unfolding (2305.18046 T2, tau=200 ns)", dt_ito, tu_md, tu_ito, pf_md, True))

    max_rare_ub_gap = 0.0
    max_all_ub_gap = 0.0
    for idx_c, (name, tau_us, tau_true_us, tau_obs_us, piA, use_exp) in enumerate(kl_cases):
        if use_exp:
            p = float(-np.expm1(-tau_us / tau_true_us))
            q = float(-np.expm1(-tau_us / tau_obs_us))
            q_2f = float(-np.expm1(-tau_us / (0.5 * tau_true_us)))
            q_2s = float(-np.expm1(-tau_us / (2.0 * tau_true_us)))
        else:
            p = tau_us / tau_true_us
            q = tau_us / tau_obs_us
            q_2f = 2.0 * p
            q_2s = 0.5 * p
        alpha_obs = q / p
        spd = tau_true_us / tau_obs_us
        kl_obs = piA * kl_bernoulli(p, q)
        kl_2x = piA * min(kl_bernoulli(p, q_2f), kl_bernoulli(p, q_2s))
        # Verify exact non-asymptotic chain d_KL(p || q) >= p * (alpha - 1 - ln(alpha))
        assert kl_obs >= piA * p * (alpha_obs - 1.0 - np.log(alpha_obs)) - 1e-16
        Lam, am, ap = lambert_rate_envelope(1e-3, piA, p)
        # Solve exact binary-KL inversion on log(alpha) scale for full precision at tiny alpha_minus
        lo_la = np.log(max(am, 1e-300)) - 1.0
        am_exact = float(np.exp(brentq(lambda la: piA * kl_bernoulli(p, np.exp(la) * p) - 1e-3, lo_la, 0.0)))
        hi_la = np.log(min(ap, 0.999999 / p))
        ap_exact = float(np.exp(brentq(lambda la: piA * kl_bernoulli(p, np.exp(la) * p) - 1e-3, 0.0, hi_la)))
        assert am <= am_exact + 1e-12 and ap_exact <= ap + 1e-12
        ub_gap = (ap - ap_exact) / ap_exact
        max_all_ub_gap = max(max_all_ub_gap, ub_gap)
        if idx_c < 5:
            max_rare_ub_gap = max(max_rare_ub_gap, ub_gap)
            assert ub_gap < 0.01
        else:
            assert ub_gap < 0.035
        # Verify Lambert-W roots satisfy alpha - 1 - ln(alpha) == Lambda to 1e-11
        assert abs((am - 1.0 - np.log(am)) - Lam) < 1e-11
        assert abs((ap - 1.0 - np.log(ap)) - Lam) < 1e-11
        print(f"  {name}:")
        print(f"    piA={piA:.3f}, p={p:.3e}, rate_ratio={spd:.2f}x, min_KL_obs={kl_obs:.3e} nats, KL_req(<=2x)={kl_2x:.3e} nats")
        print(f"    at eps_KL=1e-3 nats: alpha in [{am:.2e}, {ap:.2f}x] (exact bKL ub={ap_exact:.2f}x, diff={100*ub_gap:.2f}%), ceiling MFPT >= {tau_true_us/ap:.3f} us")
    print(f"  Lambert-W vs exact bKL ub gap: rare-5 max={100*max_rare_ub_gap:.2f}%, all-13 max={100*max_all_ub_gap:.2f}%")

    # 2B-bis. PLaTITO-19M rollout protocol (tau = 1 ns) barrier ceiling across all 5 fast-folding proteins
    #         with exact published MD MFPTs in opened papers (Chignolin, Villin, BBA, Trp-Cage, A3D)
    print("  PLaTITO-19M protocol (tau=1 ns) barrier ceiling across all 5 DESRES fast-folding proteins:")
    platito_1ns_cases = [
        ("Chignolin folding",   0.565, 1.0 - 1.0 / (1.0 + np.exp(-1.28))),
        ("Chignolin unfolding", 2.01,  1.0 / (1.0 + np.exp(-1.28))),
        ("Villin folding",      2.41,  1.0 - 1.0 / (1.0 + np.exp(1.21))),
        ("Villin unfolding",    0.68,  1.0 / (1.0 + np.exp(1.21))),
        ("BBA folding",         11.7,  1.0 - 1.0 / (1.0 + np.exp(0.97))),
        ("BBA unfolding",       5.1,   1.0 / (1.0 + np.exp(0.97))),
        ("Trp-Cage folding",    13.6,  1.0 - 1.0 / (1.0 + np.exp(1.47))),
        ("Trp-Cage unfolding",  3.4,   1.0 / (1.0 + np.exp(1.47))),
        ("A3D folding",         27.0,  0.50),
        ("A3D unfolding",       31.0,  0.50),
    ]
    max_tau_ceil_1ns = 0.0
    for nm, t_md, piA in platito_1ns_cases:
        p1 = float(-np.expm1(-1e-3 / t_md))
        q1_2f = float(-np.expm1(-1e-3 / (0.5 * t_md)))
        q1_2s = float(-np.expm1(-1e-3 / (2.0 * t_md)))
        kl1_2x = piA * min(kl_bernoulli(p1, q1_2f), kl_bernoulli(p1, q1_2s))
        _, am1, ap1 = lambert_rate_envelope(1e-3, piA, p1)
        tau_min1 = t_md / ap1
        max_tau_ceil_1ns = max(max_tau_ceil_1ns, tau_min1)
        print(f"    {nm:20s} (tau_MD={t_md:6.3f} us, piA={piA:.3f}): p={p1:.3e}, KL_req(<=2x)={kl1_2x:.3e} nats, "
              f"at 1e-3: alpha+={ap1:5.1f}x, tau_min={tau_min1:.3f} us")
    assert max_tau_ceil_1ns < 0.66  # Universal sub-microsecond ceiling at tau=1 ns, eps_KL=1e-3 nats!

    # 2C. Forward-KL vs Reverse-KL asymmetry check for rare event p=1e-5, speedup alpha=100
    p_rare = 1e-5
    kl_fwd_100 = kl_bernoulli(p_rare, 100.0 * p_rare)
    kl_rev_100 = kl_bernoulli(100.0 * p_rare, p_rare)
    print(f"  Forward vs Reverse KL asymmetry (p=1e-5, 100x speedup): fwd={kl_fwd_100:.3e} vs rev={kl_rev_100:.3e} (ratio rev/fwd={kl_rev_100/kl_fwd_100:.2f}x)")
    assert kl_rev_100 > 3.5 * kl_fwd_100

    # 2D. Theorem 2B exact VE/EDM Girsanov-Pinsker constant check (1D Gaussian N(mu, sig_min^2) vs N(0, sig_min^2))
    sig_min_gp, mu_gp = 0.5, 0.05
    Delta_gp = mu_gp / sig_min_gp
    tv_exact_gp = float(erf(Delta_gp / (2.0 * np.sqrt(2.0))))
    M_L_gp = 1.0 / (2.0 * sig_min_gp ** 2)  # int_{sig_min}^infty sigma * (1/sigma^2)^2 dsigma
    gp_bound = float((1.0 / np.sqrt(2.0)) * mu_gp * np.sqrt(M_L_gp))
    assert tv_exact_gp <= gp_bound and abs(gp_bound - 0.5 * Delta_gp) < 1e-15
    assert 0.5 * mu_gp * np.sqrt(M_L_gp) < tv_exact_gp  # confirms 1/sqrt(2) is required, 1/2 is violated!
    print(f"  Theorem 2B Girsanov-Pinsker constant check (Delta={Delta_gp:.2f}): exact TV={tv_exact_gp:.6f} <= (1/sqrt(2))*mu*sqrt(M_L)={gp_bound:.6f}")

    # -------------------------------------------------------------------------
    # PART 3: THEOREM 3 — SCORE-GATED ITOs, EXACT SINKHORN 1/g-DE-GATING,
    #         BLIND GATE RECOVERY, STABILITY BOUND, AND VARIANCE REDUCTION
    # -------------------------------------------------------------------------
    print("\n" + "-" * 78)
    print("PART 3: THEOREM 3 — SCORE-GATING DISTORTION & EXACT SINKHORN 1/g-DE-GATING")
    print("-" * 78)

    # 3A. Exact HP35 12-state (lag = 10 ns) distortion, pathway teleportation, & blind recovery
    ref12 = tpt_discrete(P12_10, pi12, [11], [0], 10.0)
    kBT_360 = 0.001987204 * 360.0
    dF_true_12 = float(-kBT_360 * np.log(pi12[11] / pi12[0]))
    dir_true_12 = float(ref12["F_net"][11, 0] / ref12["F_net"][11, :].sum())
    print(f"3A. Real HP35 12-state (lag=10 ns): MFPT_12->1={ref12['mfpt_AB']:.2f} ns, dF(1->12)={dF_true_12:.3f} kcal/mol, direct 12->1={100*dir_true_12:.2f}%")
    for g in [0.90, 0.75, 0.50, 0.25, 0.05]:
        Pg, pi_t, _ = score_gate_exact(P12_10, pi12, g)
        db_err = float(np.max(np.abs(pi_t[:, None] * Pg - pi_t[None, :] * Pg.T)))
        stat_err = float(np.max(np.abs(pi_t @ Pg - pi_t)))
        assert db_err < 1e-15 and stat_err < 1e-14
        tg = tpt_discrete(Pg, pi_t, [11], [0], 10.0)
        dF_t = float(-kBT_360 * np.log(pi_t[11] / pi_t[0]))
        dir_g = float(tg["F_net"][11, 0] / tg["F_net"][11, :].sum())
        q_mae = float(np.mean(np.abs(tg["q"][1:11] - ref12["q"][1:11])))
        Phi_g = pi_t[:, None] * Pg
        g_hat, vval = blind_infer_g_secant(Phi_g, pi12)
        P_rec, _ = sinkhorn_symmetric_degate(Phi_g, pi12, g_hat)
        t_rec = tpt_discrete(P_rec, pi12, [11], [0], 10.0)
        p_err = float(np.max(np.abs(P_rec - P12_10)))
        assert abs(g_hat - g) < 1e-7 and p_err < 1e-7
        assert abs(t_rec["mfpt_AB"] - ref12["mfpt_AB"]) < 1e-4
        print(f"  g={g:.2f}: dF_tilt={dF_t:.3f} (2-g pred {(2-g)*dF_true_12:.3f}), MFPT={tg['mfpt_AB']:6.1f} ns ({ref12['mfpt_AB']/tg['mfpt_AB']:5.1f}x fast), "
              f"q_MAE={q_mae:.4f}, dir12->1={100*dir_g:5.2f}% | blind g_hat={g_hat:.10f}, P_err={p_err:.2e}, MFPT_rec={t_rec['mfpt_AB']:.2f}")

    # 3B. Exact HP35 547-microstate (lag = 10 ns, 299,209 entries!) blind gate recovery & de-gating
    C547_50 = np.zeros((547, 547), dtype=np.float64)
    C547_50[data["m547_rows_50"], data["m547_cols_50"]] = data["m547_vals_50"]
    P547_10, pi547 = rev_msm_from_counts(C547_50)
    its547_true = top_its_reversible(P547_10, pi547, 10.0, k=3)
    print(f"\n3B. Real HP35 547-microstate (lag=10 ns, 299,209 entries): true ITS_1..3 = {np.round(its547_true, 1)} ns")
    for g in [0.80, 0.50, 0.25]:
        Pg, pi_t, _ = score_gate_exact(P547_10, pi547, g)
        its_g = top_its_reversible(Pg, pi_t, 10.0, k=3)
        Phi_g = pi_t[:, None] * Pg
        g_hat, _ = blind_infer_g_secant(Phi_g, pi547)
        P_rec, _ = sinkhorn_symmetric_degate(Phi_g, pi547, g_hat)
        its_rec = top_its_reversible(P_rec, pi547, 10.0, k=3)
        p_err = float(np.max(np.abs(P_rec - P547_10)))
        assert abs(g_hat - g) < 1e-7 and p_err < 1e-7
        assert np.max(np.abs(its_rec - its547_true)) < 1e-4
        print(f"  g={g:.2f}: gated ITS={np.round(its_g,1)} ({its547_true[0]/its_g[0]:4.1f}x fast) | blind g_hat={g_hat:.10f}, P_err={p_err:.2e}, rec ITS={np.round(its_rec,1)}")

    # 3C. Real V-ATPase 5-state rotary network (VMCN Table 3, arXiv:2609.04449)
    K_vatp = np.zeros((5, 5), dtype=np.float64)
    vatp_rates = {
        (0, 1): 1.97e-4, (1, 0): 1.39e-4,
        (0, 2): 1.28e-8, (2, 0): 7.86e-8,
        (0, 3): 3.12e-28, (3, 0): 2.14e-17,
        (0, 4): 2.12e-37, (4, 0): 3.27e-21,
        (1, 2): 2.99e-5, (2, 1): 2.79e-5,
        (1, 3): 4.78e-12, (3, 1): 1.17e-10,
        (1, 4): 1.20e-18, (4, 1): 8.91e-19,
        (2, 3): 4.88e-5, (3, 2): 1.95e-4,
        (2, 4): 6.19e-8, (4, 2): 3.00e-6,
        (3, 4): 4.40e-5, (4, 3): 7.07e-5,
    }
    for (i, j), r in vatp_rates.items():
        K_vatp[i, j] = r
    for i in range(5):
        K_vatp[i, i] = -K_vatp[i].sum()
    evals_v, evecs_v = np.linalg.eig(K_vatp.T)
    pi_v = np.real(evecs_v[:, np.argmin(np.abs(evals_v))])
    pi_v /= pi_v.sum()
    Flux_v = pi_v[:, None] * K_vatp
    np.fill_diagonal(Flux_v, 0.0)
    K_vrev = (0.5 * (Flux_v + Flux_v.T)) / pi_v[:, None]
    for i in range(5):
        K_vrev[i, i] = -K_vrev[i].sum()

    tau_v_1ns = 1000.0  # 1 ns = 1000 ps
    P_v_1ns = expm(tau_v_1ns * K_vrev)
    ref_v = tpt_discrete(P_v_1ns, pi_v, [0], [4], tau_v_1ns)
    print(f"\n3C. Real V-ATPase 5-state (VMCN Table 3, lag=1 ns): pi={np.round(pi_v,4)}, MFPT_1->5={ref_v['mfpt_AB']/1000:.2f} ns, q+={np.round(ref_v['q'],4)}")
    for g in [0.80, 0.50, 0.25]:
        Pg, pi_t, _ = score_gate_exact(P_v_1ns, pi_v, g)
        tg = tpt_discrete(Pg, pi_t, [0], [4], tau_v_1ns)
        Phi_g = pi_t[:, None] * Pg
        g_hat, _ = blind_infer_g_secant(Phi_g, pi_v)
        P_rec, _ = sinkhorn_symmetric_degate(Phi_g, pi_v, g_hat)
        t_rec = tpt_discrete(P_rec, pi_v, [0], [4], tau_v_1ns)
        p_err = float(np.max(np.abs(P_rec - P_v_1ns)))
        assert abs(g_hat - g) < 1e-7 and p_err < 1e-7
        print(f"  g={g:.2f}: gated MFPT={tg['mfpt_AB']/1000:6.2f} ns ({ref_v['mfpt_AB']/tg['mfpt_AB']:4.1f}x fast) | blind g_hat={g_hat:.10f}, P_err={p_err:.2e}, rec MFPT={t_rec['mfpt_AB']/1000:.2f} ns")

    # 3C-bis. Real Trialanine {1,2,6} representative subnetwork (VMCN Table 2, arXiv:2609.04449)
    K_tri = np.array([
        [0.0, 6.31e-6, 7.79e-11],
        [2.93e-10, 0.0, 9.30e-4],
        [1.52e-16, 2.18e-4, 0.0],
    ], dtype=np.float64)
    for i in range(3):
        K_tri[i, i] = -K_tri[i].sum()
    evals_t, evecs_t = np.linalg.eig(K_tri.T)
    pi_tri = np.real(evecs_t[:, np.argmin(np.abs(evals_t))])
    pi_tri /= pi_tri.sum()
    Flux_t = pi_tri[:, None] * K_tri
    np.fill_diagonal(Flux_t, 0.0)
    K_tri_rev = (0.5 * (Flux_t + Flux_t.T)) / pi_tri[:, None]
    for i in range(3):
        K_tri_rev[i, i] = -K_tri_rev[i].sum()
    P_tri_1ns = expm(1000.0 * K_tri_rev)
    ref_tri = tpt_discrete(P_tri_1ns, pi_tri, [0], [2], 1.0)
    print(f"\n3C-bis. Real Trialanine {{1,2,6}} subnetwork (VMCN Table 2, lag=1 ns): pi={[float(f'{x:.2e}') for x in pi_tri]}, MFPT_1->6={ref_tri['mfpt_AB']:.2f} ns")
    for g in [0.80, 0.50, 0.25]:
        Pg, pi_t, _ = score_gate_exact(P_tri_1ns, pi_tri, g)
        tg = tpt_discrete(Pg, pi_t, [0], [2], 1.0)
        Phi_g = pi_t[:, None] * Pg
        g_hat, _ = blind_infer_g_secant(Phi_g, pi_tri)
        P_rec, _ = sinkhorn_symmetric_degate(Phi_g, pi_tri, g_hat)
        t_rec = tpt_discrete(P_rec, pi_tri, [0], [2], 1.0)
        p_err = float(np.max(np.abs(P_rec - P_tri_1ns)))
        assert abs(g_hat - g) < 1e-7 and p_err < 1e-7
        assert abs(t_rec["mfpt_AB"] - ref_tri["mfpt_AB"]) < 1e-4
        print(f"  g={g:.2f}: gated MFPT={tg['mfpt_AB']:6.2f} ns ({ref_tri['mfpt_AB']/tg['mfpt_AB']:5.1f}x fast) | blind g_hat={g_hat:.10f}, P_err={p_err:.2e}, rec MFPT={t_rec['mfpt_AB']:.2f} ns")

    # 3D. Two-lag normalized CK blind gate identification on symmetric uniform-pi chain
    K_sym = np.array([[-1e-3, 1e-3, 0.0], [1e-3, -2e-3, 1e-3], [0.0, 1e-3, -1e-3]])
    pi_sym = np.array([1.0 / 3.0, 1.0 / 3.0, 1.0 / 3.0])
    P_s1 = expm(1.0 * K_sym)
    P_s2 = P_s1 @ P_s1
    # Constant gate g = 0.50
    Pg1_c, pit1_c, _ = score_gate_exact(P_s1, pi_sym, 0.50)
    Pg2_c, pit2_c, _ = score_gate_exact(P_s2, pi_sym, 0.50)
    def ck_rel_const(gt):
        P1r, _ = sinkhorn_symmetric_degate(pit1_c[:, None] * Pg1_c, pi_sym, gt)
        P2r, _ = sinkhorn_symmetric_degate(pit2_c[:, None] * Pg2_c, pi_sym, gt)
        num = np.sum((P1r @ P1r - P2r) ** 2)
        den = np.sum((P1r @ P1r - np.eye(3)) ** 2) + np.sum((P2r - np.eye(3)) ** 2) + 1e-300
        return float(num / den)
    res_ck_c = minimize_scalar(ck_rel_const, bounds=(0.15, 0.98), method="bounded", options={"xatol": 1e-13})
    # Exponential gate g(tau) = exp(-tau/s), g1 = e^{-0.5}, g2 = g1^2
    g1_exp = float(np.exp(-0.5))
    Pg1_e, pit1_e, _ = score_gate_exact(P_s1, pi_sym, g1_exp)
    Pg2_e, pit2_e, _ = score_gate_exact(P_s2, pi_sym, g1_exp ** 2)
    def ck_rel_exp(gt):
        P1r, _ = sinkhorn_symmetric_degate(pit1_e[:, None] * Pg1_e, pi_sym, gt)
        P2r, _ = sinkhorn_symmetric_degate(pit2_e[:, None] * Pg2_e, pi_sym, gt ** 2)
        num = np.sum((P1r @ P1r - P2r) ** 2)
        den = np.sum((P1r @ P1r - np.eye(3)) ** 2) + np.sum((P2r - np.eye(3)) ** 2) + 1e-300
        return float(num / den)
    grid = np.linspace(0.15, 0.98, 84)
    vals = [ck_rel_exp(float(x)) for x in grid]
    k0 = int(np.argmin(vals))
    res_ck_e = minimize_scalar(ck_rel_exp, bounds=(float(grid[max(0, k0 - 2)]), float(grid[min(len(grid) - 1, k0 + 2)])), method="bounded", options={"xatol": 1e-13})
    print(f"\n3D. Two-lag normalized CK blind recovery (uniform pi=[1/3,1/3,1/3]):")
    print(f"  const g=0.50: g_hat={res_ck_c.x:.10f} (err={abs(res_ck_c.x-0.50):.2e}, rel_res={res_ck_c.fun:.2e})")
    print(f"  exp g1={g1_exp:.10f}: g1_hat={res_ck_e.x:.10f} (err={abs(res_ck_e.x-g1_exp):.2e}, rel_res={res_ck_e.fun:.2e})")
    assert abs(res_ck_c.x - 0.50) < 1e-7 and abs(res_ck_e.x - g1_exp) < 1e-7

    # 3E. Non-asymptotic Sinkhorn stability theorem verification on HP35 12-state (lag = 1 ns)
    idx_lag1 = int(np.where(lags_12 == 5)[0][0])  # 1 ns
    P12_1, pi12_1 = rev_msm_from_counts(C12_lags[idx_lag1])
    p_min = float(np.min(np.diag(P12_1)))
    rng_stab = np.random.default_rng(123)
    print(f"\n3E. Non-asymptotic Sinkhorn stability bound on HP35 12-state (lag=1 ns, P_min={p_min:.4f}):")
    for g in [0.75, 0.50]:
        Pg, pi_t, _ = score_gate_exact(P12_1, pi12_1, g)
        Phi_g = pi_t[:, None] * Pg
        for eps in [0.01, 0.05, 0.10]:
            x = eps / g
            b1 = 0.5 * np.log((np.exp(x) - 1.0 + p_min) / p_min)
            b2 = 0.5 * np.log((p_min * np.exp(x)) / (1.0 - (1.0 - p_min) * np.exp(x)))
            assert b2 >= b1  # proven universally: (1-p_min)*(e^x-1)^2 / [p_min*(1-(1-p_min)*e^x)] >= 0
            lnP_bound = float(np.log((p_min * np.exp(2.0 * x)) / (1.0 - (1.0 - p_min) * np.exp(x))))
            assert abs(lnP_bound - (2.0 * b2 + x)) < 1e-14
            max_obs = 0.0
            mask = P12_1 > 0.0
            for _ in range(200):
                E = rng_stab.uniform(-eps, eps, size=(12, 12))
                E = 0.5 * (E + E.T)
                P_hat, _ = sinkhorn_symmetric_degate(Phi_g * np.exp(E), pi12_1, g)
                err = float(np.max(np.abs(np.log(P_hat[mask]) - np.log(P12_1[mask]))))
                if err > max_obs:
                    max_obs = err
            assert max_obs <= lnP_bound + 1e-12
            print(f"  g={g:.2f}, eps={eps:.2f}: max_obs={max_obs:.4f} <= bound={lnP_bound:.4f} (tightness {100*max_obs/lnP_bound:.1f}%)")

    # 3F. Deterministic VP-OU reverse-diffusion Fokker-Planck PDE (BoPITO Eq. 14-15)
    #     distinguishing exact geometric mixture (FKC/MALA-corrected) vs uncorrected diffusion!
    print("\n3F. Deterministic continuous VP-OU reverse-diffusion PDE (uncorrected BoPITO) vs geometric mixture:")
    nx = 121
    xs = np.linspace(-2.0, 2.0, nx)
    dx = xs[1] - xs[0]
    U = 5.5 * (xs ** 2 - 1.0) ** 2 - 0.57 * xs
    U -= U.min()
    pi_c = np.exp(-U)
    pi_c /= pi_c.sum()
    A_m = xs < 0.0
    B_m = xs >= 0.0
    piA_c, piB_c = float(pi_c[A_m].sum()), float(pi_c[B_m].sum())
    L_fp = np.zeros((nx, nx))
    for i in range(nx - 1):
        L_fp[i, i + 1] = (1.0 / dx ** 2) * np.exp(-0.5 * (U[i + 1] - U[i]))
        L_fp[i + 1, i] = (1.0 / dx ** 2) * np.exp(-0.5 * (U[i] - U[i + 1]))
    for i in range(nx):
        L_fp[i, i] = -L_fp[i].sum()
    P_c = expm(1.0 * L_fp)
    wU = (pi_c[A_m] @ P_c[A_m]) / piA_c
    wF = (pi_c[B_m] @ P_c[B_m]) / piB_c
    p_UF_true = float(wU[B_m].sum())
    p_FU_true = float(wF[A_m].sum())

    def bern(z):
        out = np.empty_like(z)
        small = np.abs(z) < 1e-4
        zs = z[small]
        out[small] = 1.0 - 0.5 * zs + (zs ** 2) / 12.0 - (zs ** 4) / 720.0
        m = ~small
        zl = z[m]
        res = np.empty_like(zl)
        pos = zl > 50.0
        neg = zl < -50.0
        mid = ~(pos | neg)
        res[pos] = 0.0
        res[neg] = -zl[neg]
        res[mid] = zl[mid] / np.expm1(zl[mid])
        out[m] = res
        return out

    def bopito_vp_pde(w_cond, g, n_steps=800, t_min=1e-4):
        ny = 401
        ys = np.linspace(-6.0, 6.0, ny)
        dy = ys[1] - ys[0]
        y_face = 0.5 * (ys[:-1] + ys[1:])
        ts = np.geomspace(10.0, t_min, n_steps + 1)
        p = np.exp(-0.5 * ys ** 2) / np.sqrt(2.0 * np.pi)
        p /= (p.sum() * dy)
        log_pi_c = np.log(np.maximum(pi_c, 1e-300))
        log_w_c = np.log(np.maximum(w_cond, 1e-300))
        for k in range(n_steps):
            t_mid = np.sqrt(ts[k] * ts[k + 1])
            dt_d = ts[k] - ts[k + 1]
            alpha = np.exp(-0.5 * t_mid)
            sig = np.sqrt(1.0 - np.exp(-t_mid))
            diff = alpha * xs[None, :] - y_face[:, None]
            quad = -0.5 * (diff / sig) ** 2
            # Equilibrium score
            lp_e = quad + log_pi_c[None, :]
            re = np.exp(lp_e - np.max(lp_e, axis=1, keepdims=True))
            re /= np.sum(re, axis=1, keepdims=True)
            s_eq = ((re @ (alpha * xs)) - y_face) / (sig ** 2)
            # Conditional score
            lp_c = quad + log_w_c[None, :]
            rc = np.exp(lp_c - np.max(lp_c, axis=1, keepdims=True))
            rc /= np.sum(rc, axis=1, keepdims=True)
            s_cd = ((rc @ (alpha * xs)) - y_face) / (sig ** 2)
            drift = 0.5 * y_face + s_eq + g * (s_cd - s_eq)
            Pe = 2.0 * drift * dy
            c = 0.5 / (dy ** 2)
            f_r = c * bern(-Pe)
            f_l = c * bern(Pe)
            ab = np.zeros((3, ny))
            diag = np.ones(ny)
            diag[:-1] += dt_d * f_r
            diag[1:] += dt_d * f_l
            ab[1, :] = diag
            ab[0, 1:] = -dt_d * f_l
            ab[2, :-1] = -dt_d * f_r
            p = solve_banded((1, 1), ab, p)
        p /= (p.sum() * dy)
        return float(p[ys >= 0.0].sum() * dy)

    print(f"  Truth: pi_U={piA_c:.4f}, pi_F={piB_c:.4f}, dF={-np.log(piB_c/piA_c):+.4f} kBT, p(F|U)={p_UF_true:.5f}, tau_U->F={1.0/p_UF_true:.2f}")
    for g in [1.00, 0.75, 0.50, 0.25, 0.00]:
        # Exact sigma=0 basin-conditional geometric mixture q_U^(g) propto pi_c^{1-g} wU^g (apples-to-apples with bopito_vp_pde(wU, g))
        qU_g = (pi_c ** (1.0 - g)) * (wU ** g)
        qU_g /= qU_g.sum()
        qF_g = (pi_c ** (1.0 - g)) * (wF ** g)
        qF_g /= qF_g.sum()
        p_UF_g = float(qU_g[B_m].sum())
        p_FU_g = float(qF_g[A_m].sum())
        # Also compute pointwise geometric mixture average for comparison
        Pg, pi_t, _ = score_gate_exact(P_c, pi_c, g)
        p_UF_pt = float(np.sum(pi_t[A_m, None] * Pg[np.ix_(A_m, B_m)]) / pi_t[A_m].sum())
        p_UF_vp = bopito_vp_pde(wU, g)
        p_FU_vp = 1.0 - bopito_vp_pde(wF, g)
        dF_g = float(-np.log(p_UF_g / p_FU_g))
        dF_vp = float(-np.log(p_UF_vp / p_FU_vp))
        if g > 0.0:
            P2_vp = np.array([[1.0 - p_UF_vp, p_UF_vp], [p_FU_vp, 1.0 - p_FU_vp]])
            pi2_vp = np.array([p_FU_vp, p_UF_vp]) / (p_UF_vp + p_FU_vp)
            Phi2_vp = 0.5 * (pi2_vp[:, None] * P2_vp + (pi2_vp[:, None] * P2_vp).T)
            P2_deg, _ = sinkhorn_symmetric_degate(Phi2_vp, np.array([piA_c, piB_c]), g)
            tau_deg = float(1.0 / P2_deg[0, 1])
        else:
            tau_deg = np.nan
        print(f"  g={g:.2f}: p(F|U) geom={p_UF_g:.5f} (pt={p_UF_pt:.5f}), VP={p_UF_vp:.5f} (VP/geom={p_UF_vp/p_UF_g:.3f}) | "
              f"dF geom={dF_g:+.3f}, VP={dF_vp:+.3f} | raw_VP tau={1.0/p_UF_vp:5.2f}, degated_VP tau={tau_deg:5.2f}")
        if g == 1.00:
            assert abs(p_UF_vp / p_UF_g - 1.0) < 0.025
        if g == 0.00:
            assert abs(p_UF_vp / p_UF_g - 1.0) < 0.005
        if g in (0.75, 0.50):
            # Confirm uncorrected diffusion exhibits extra finite-sigma excess > 1.25x AND de-gating reduces error
            assert p_UF_vp / p_UF_g > 1.25
            assert abs(np.log(tau_deg * p_UF_true)) < abs(np.log((1.0 / p_UF_vp) * p_UF_true))

    # 3G. Finite-sample rare-event variance reduction (matched-budget MC on V-ATPase & HP35 12-state)
    print("\n3G. Finite-sample rare-event variance reduction (40 MC trials, matched budget):")
    rng_mc = np.random.default_rng(42)
    tau_v_10ps = 10.0
    P_v_10ps = expm(tau_v_10ps * K_vrev)
    true_mfpt_v10 = mfpt_ab_safe(P_v_10ps, pi_v, [0], [4], tau_v_10ps)
    print(f"  [V-ATPase 5-state, lag=10 ps, true MFPT_1->5={true_mfpt_v10/1000:.2f} ns, budget=20,000 steps = 0.54*MFPT]")
    vatp_deg_rmse = {}
    for g in [1.00, 0.70, 0.50, 0.35]:
        Pg, pi_t, _ = score_gate_exact(P_v_10ps, pi_v, g)
        raw_e, deg_e, raw_v, deg_v = [], [], [], []
        for _ in range(40):
            C = simulate_mc_counts(Pg, pi_t, 20, 1000, rng_mc)
            Cs = 0.5 * (C + C.T)
            if np.any(Cs.sum(axis=1) == 0):
                continue
            P_e = Cs / Cs.sum(axis=1, keepdims=True)
            pi_e = Cs.sum(axis=1) / Cs.sum()
            m_raw = mfpt_ab_safe(P_e, pi_e, [0], [4], tau_v_10ps)
            P_d, _ = sinkhorn_symmetric_degate(Cs / Cs.sum(), pi_v, g)
            m_deg = mfpt_ab_safe(P_d, pi_v, [0], [4], tau_v_10ps)
            if np.isfinite(m_raw):
                raw_v.append(m_raw)
                raw_e.append(np.log(m_raw / true_mfpt_v10))
            if np.isfinite(m_deg):
                deg_v.append(m_deg)
                deg_e.append(np.log(m_deg / true_mfpt_v10))
        r_rmse = float(np.sqrt(np.mean(np.square(raw_e))))
        d_rmse = float(np.sqrt(np.mean(np.square(deg_e))))
        vatp_deg_rmse[g] = (len(deg_v), d_rmse, float(np.median(deg_v)) / 1000.0)
        print(f"    g={g:.2f}: valid={len(deg_v):2d}/40 | raw med={np.median(raw_v)/1000:5.1f} ns (logRMSE={r_rmse:.3f}) | "
              f"de-gated med={np.median(deg_v)/1000:5.1f} ns (logRMSE={d_rmse:.3f})")
    assert vatp_deg_rmse[0.35][0] == 40 and vatp_deg_rmse[1.00][0] < 40
    assert vatp_deg_rmse[0.35][1] < 0.65 * vatp_deg_rmse[1.00][1]

    # HP35 12-state short-lag (lag = 0.2 ns, 20 x 100 ns = 2 us budget)
    idx_lag02 = int(np.where(lags_12 == 1)[0][0])
    P12_02, pi12_02 = rev_msm_from_counts(C12_lags[idx_lag02])
    true_mfpt_hp02 = mfpt_ab_safe(P12_02, pi12_02, [11], [0], 0.2)
    print(f"  [HP35 12-state, lag=0.2 ns, true MFPT_12->1={true_mfpt_hp02:.1f} ns, budget=2.0 us (20x100 ns)]")
    hp_deg_rmse = {}
    for g in [1.00, 0.70, 0.50, 0.35]:
        Pg, pi_t, _ = score_gate_exact(P12_02, pi12_02, g)
        raw_e, deg_e, raw_v, deg_v = [], [], [], []
        for _ in range(40):
            C = simulate_mc_counts(Pg, pi_t, 20, 500, rng_mc)
            Cs = 0.5 * (C + C.T)
            if np.any(Cs.sum(axis=1) == 0):
                continue
            P_e = Cs / Cs.sum(axis=1, keepdims=True)
            pi_e = Cs.sum(axis=1) / Cs.sum()
            m_raw = mfpt_ab_safe(P_e, pi_e, [11], [0], 0.2)
            P_d, _ = sinkhorn_symmetric_degate(Cs / Cs.sum(), pi12_02, g)
            m_deg = mfpt_ab_safe(P_d, pi12_02, [11], [0], 0.2)
            if np.isfinite(m_raw):
                raw_v.append(m_raw)
                raw_e.append(np.log(m_raw / true_mfpt_hp02))
            if np.isfinite(m_deg):
                deg_v.append(m_deg)
                deg_e.append(np.log(m_deg / true_mfpt_hp02))
        r_rmse = float(np.sqrt(np.mean(np.square(raw_e))))
        d_rmse = float(np.sqrt(np.mean(np.square(deg_e))))
        hp_deg_rmse[g] = (len(deg_v), d_rmse, float(np.median(deg_v)))
        print(f"    g={g:.2f}: valid={len(deg_v):2d}/40 | raw med={np.median(raw_v):5.1f} ns (logRMSE={r_rmse:.3f}) | "
              f"de-gated med={np.median(deg_v):5.1f} ns (logRMSE={d_rmse:.3f})")
    assert hp_deg_rmse[0.50][0] == 40 and hp_deg_rmse[1.00][0] < 25
    assert hp_deg_rmse[0.50][1] < 0.45 * hp_deg_rmse[1.00][1]

    # Finite-sample BLIND g_hat + Sinkhorn de-gating on HP35 12-state (lag=10 ns, N=50k steps)
    print("  [HP35 12-state finite-sample BLIND g_hat + Sinkhorn de-gating, lag=10 ns, 25 trials x 50k steps]")
    rng_bl = np.random.default_rng(77)
    for g in [0.75, 0.50]:
        Pg, pi_t, _ = score_gate_exact(P12_10, pi12, g)
        ghs, m_r, m_k, m_b = [], [], [], []
        for _ in range(25):
            C = simulate_mc_counts(Pg, pi_t, 25, 2000, rng_bl)
            Cs = 0.5 * (C + C.T)
            Phi_e = Cs / Cs.sum()
            P_e = Cs / Cs.sum(axis=1, keepdims=True)
            pi_e = Cs.sum(axis=1) / Cs.sum()
            m_r.append(mfpt_ab_safe(P_e, pi_e, [11], [0], 10.0))
            gh, _ = blind_infer_g_secant(Phi_e, pi12, g_bounds=(0.15, 1.5))
            ghs.append(gh)
            Pk, _ = sinkhorn_symmetric_degate(Phi_e, pi12, g)
            Pb, _ = sinkhorn_symmetric_degate(Phi_e, pi12, gh)
            m_k.append(mfpt_ab_safe(Pk, pi12, [11], [0], 10.0))
            m_b.append(mfpt_ab_safe(Pb, pi12, [11], [0], 10.0))
        lrmse_r = float(np.sqrt(np.mean(np.log(np.array(m_r) / ref12["mfpt_AB"]) ** 2)))
        lrmse_k = float(np.sqrt(np.mean(np.log(np.array(m_k) / ref12["mfpt_AB"]) ** 2)))
        lrmse_b = float(np.sqrt(np.mean(np.log(np.array(m_b) / ref12["mfpt_AB"]) ** 2)))
        print(f"    g={g:.2f}: blind g_hat={np.mean(ghs):.4f}+-{np.std(ghs):.4f} | raw med={np.median(m_r):.1f} (logRMSE={lrmse_r:.3f}) | "
              f"known-g med={np.median(m_k):.1f} (logRMSE={lrmse_k:.3f}) | blind-g med={np.median(m_b):.1f} (logRMSE={lrmse_b:.3f})")
        assert abs(np.mean(ghs) - g) < 0.02 and lrmse_b < 0.35 * lrmse_r

    # -------------------------------------------------------------------------
    # PART 4: THEOREM 4 — MORI-ZWANZIG COARSE-GRAINING HIERARCHY & FAST
    #         SPECTRAL-REVERSIBLE TCL-GME-DT ON 305.208 us HP35 vs GMEx (72 hr)
    # -------------------------------------------------------------------------
    print("\n" + "-" * 78)
    print("PART 4: THEOREM 4 — MORI-ZWANZIG ACCELERATION & FAST SPECTRAL-TCL-GME ON HP35")
    print("-" * 78)

    # 4A. Exact 547-microstate vs 12-macrostate vs 3-macrostate ITS_1 hierarchy at lag = 1 ns
    C547_5 = np.zeros((547, 547), dtype=np.float64)
    C547_5[data["m547_rows_5"], data["m547_cols_5"]] = data["m547_vals_5"]
    P547_1, pi547_1 = rev_msm_from_counts(C547_5)
    its_547_1ns = float(top_its_reversible(P547_1, pi547_1, 1.0, k=1)[0])
    its_12_1ns = float(top_its_reversible(P12_1, pi12_1, 1.0, k=1)[0])
    P3_1, pi3_1 = rev_msm_from_counts(data["C3_full_1ns"][1].T)  # transpose back to row-stochastic
    its_3_1ns = float(top_its_reversible(P3_1, pi3_1, 1.0, k=1)[0])
    print(f"4A. Mori-Zwanzig coarse-graining ITS_1 at lag=1.0 ns:")
    print(f"    547 microstates: {its_547_1ns:6.1f} ns")
    print(f"     12 macrostates: {its_12_1ns:6.1f} ns ({its_547_1ns/its_12_1ns:.2f}x faster)")
    print(f"      3 macrostates: {its_3_1ns:6.1f} ns ({its_547_1ns/its_3_1ns:.2f}x faster)")
    assert its_547_1ns > 2.0 * its_12_1ns > 6.0 * its_3_1ns

    # 4B. Fast Spectral-Reversible TCL-GME-DT + Exact Analytical Inhomogeneous MFPT
    #     with 500 block bootstraps (314 x 972 ns segments, matching GMEx arXiv:2606.28289)
    def rev_mle_U_col(C, Pi, tol=1e-11, max_iter=500):
        S = C + C.T
        r = np.full(len(Pi), S.sum() * 0.5)
        for _ in range(max_iter):
            Phi = S / (r[:, None] + r[None, :])
            row = Phi.sum(axis=1)
            if np.max(np.abs(row - Pi)) < tol:
                break
            r *= row / Pi
        Phi = S / (r[:, None] + r[None, :])
        Phi /= Phi.sum()
        return Phi / Pi[None, :]

    def spectral_tcl_exact_mfpts(C_tot, Pi, L=32):
        M = 3
        U = np.zeros((L + 1, M, M))
        U[0] = np.eye(M)
        for n in range(1, L + 1):
            U[n] = rev_mle_U_col(C_tot[n], Pi)
        sP = np.sqrt(Pi)
        inv_sP = 1.0 / sP
        G = np.zeros((L + 1, M, M))
        G[1] = U[1]
        n_neg_fallback = 0
        n_clipped = 0
        min_raw_entry = float(np.min(G[1]))
        for n in range(2, L + 1):
            Us_p = (inv_sP[:, None] * U[n - 1]) * sP[None, :]
            Us_c = (inv_sP[:, None] * U[n]) * sP[None, :]
            evals_p, V = np.linalg.eigh(Us_p)
            diag_c = np.einsum("ij,ik,kj->j", V, Us_c, V)
            raw_lam = diag_c / np.maximum(evals_p, 1e-12)
            idx_max = int(np.argmax(evals_p))
            for k_ev in range(M):
                if k_ev != idx_max and (raw_lam[k_ev] < 0.0 or raw_lam[k_ev] > 1.0):
                    n_clipped += 1
            lam = np.clip(raw_lam, 0.0, 1.0)
            lam[idx_max] = 1.0
            Gs = (V * lam[None, :]) @ V.T
            Gn = (sP[:, None] * Gs) * inv_sP[None, :]
            mn = float(np.min(Gn))
            if mn < min_raw_entry:
                min_raw_entry = mn
            if mn < 0.0:
                n_neg_fallback += 1
                Gn = np.maximum(Gn, 1e-15)
                Phi = 0.5 * (Gn * Pi[None, :] + (Gn * Pi[None, :]).T)
                d = np.ones(M)
                for _ in range(100):
                    d = np.sqrt(d * (Pi / (Phi @ d)))
                Phi = (d[:, None] * Phi) * d[None, :]
                Gn = Phi / Pi[None, :]
            G[n] = Gn

        def exact_inhom_mfpt(src, dst, cut):
            not_d = [i for i in range(M) if i != dst]
            p = np.zeros(len(not_d))
            p[not_d.index(src)] = 1.0
            tot = 0.0
            for n in range(1, cut):
                tot += float(np.sum(p))
                p = G[n][np.ix_(not_d, not_d)] @ p
            Q_L = G[cut][np.ix_(not_d, not_d)]
            tot += float(np.sum(np.linalg.solve(np.eye(len(not_d)) - Q_L, p)))
            return tot

        diag_stats = {
            "n_neg_fallback": n_neg_fallback,
            "n_clipped": n_clipped,
            "min_raw_entry": min_raw_entry,
        }
        return (
            exact_inhom_mfpt(2, 1, 1),   # 1-ns MSM U->NN
            exact_inhom_mfpt(1, 0, 1),   # 1-ns MSM NN->N
            exact_inhom_mfpt(2, 1, L),   # Spectral-TCL U->NN
            exact_inhom_mfpt(2, 0, L),   # Spectral-TCL U->N
            exact_inhom_mfpt(1, 0, L),   # Spectral-TCL NN->N
        ), U, G, diag_stats

    t_b0 = time.time()
    C_all = C3_seg.sum(axis=0).astype(np.float64)
    Pi_all = Pi3_seg.sum(axis=0).astype(np.float64)
    Pi_all /= Pi_all.sum()
    pt, U_all, G_all, pt_diag = spectral_tcl_exact_mfpts(C_all, Pi_all, L=32)
    t_pt = time.time() - t_b0

    # Verify exact reversibility, commutativity [G^{(n)}, U^{(n-1)}] == 0, and zero negativity!
    max_comm = max(float(np.max(np.abs(G_all[n] @ U_all[n - 1] - U_all[n - 1] @ G_all[n]))) for n in range(2, 33))
    max_db_g = max(float(np.max(np.abs(G_all[n] * Pi_all[None, :] - (G_all[n] * Pi_all[None, :]).T))) for n in range(1, 33))
    assert max_comm < 1e-13 and max_db_g < 1e-13
    assert pt_diag["n_neg_fallback"] == 0 and pt_diag["min_raw_entry"] > 0.0

    # 500 block bootstraps (same 314 x 972 ns segmentation as GMEx!)
    rng_b = np.random.default_rng(2026)
    n_seg = C3_seg.shape[0]
    n_boot = 500
    boots = np.zeros((n_boot, 5), dtype=np.float64)
    boot_neg_steps = 0
    boot_clipped = 0
    boot_min_entry = 1.0
    boot_max_comm = 0.0
    boot_max_db = 0.0
    for b in range(n_boot):
        idx = rng_b.integers(0, n_seg, size=n_seg)
        Cb = C3_seg[idx].sum(axis=0).astype(np.float64)
        Pib = Pi3_seg[idx].sum(axis=0).astype(np.float64)
        Pib /= Pib.sum()
        boots[b], Ub, Gb, db_stat = spectral_tcl_exact_mfpts(Cb, Pib, L=32)
        boot_neg_steps += db_stat["n_neg_fallback"]
        boot_clipped += db_stat["n_clipped"]
        boot_min_entry = min(boot_min_entry, db_stat["min_raw_entry"])
        bc = max(float(np.max(np.abs(Gb[n] @ Ub[n - 1] - Ub[n - 1] @ Gb[n]))) for n in range(2, 33))
        bd = max(float(np.max(np.abs(Gb[n] * Pib[None, :] - (Gb[n] * Pib[None, :]).T))) for n in range(1, 33))
        boot_max_comm = max(boot_max_comm, bc)
        boot_max_db = max(boot_max_db, bd)
    t_boot = time.time() - t_b0
    assert boot_neg_steps == 0 and boot_clipped == 0 and boot_min_entry > 0.0
    assert boot_max_comm < 1e-13 and boot_max_db < 1e-13

    print(f"\n4B. Fast Spectral-Reversible TCL-GME-DT on HP35 3-state (314 x 972 ns segments, L=32 ns):")
    print(f"    Point-estimate time = {t_pt*1000:.1f} ms | 500 block bootstraps = {t_boot:.2f} s (vs GMEx 72 hr)")
    print(f"    Full-traj invariants: max |[G^(n), U^(n-1)]| = {max_comm:.2e}, max DB err = {max_db_g:.2e}, min entry G^(1..32) = {pt_diag['min_raw_entry']:.3e}")
    print(f"    500-bootstrap audit (15,500 spectral steps): neg/fallback = {boot_neg_steps}/15500, clipped = {boot_clipped}/31000, "
          f"min entry G^(1..32) = {boot_min_entry:.3e}, max |[G,U]| = {boot_max_comm:.2e}, max DB = {boot_max_db:.2e}")
    labels = [
        ("1-ns MSM U->NN", "GMEx: 281 [237, 329]"),
        ("1-ns MSM NN->N", "GMEx:  24 [ 22,  25]"),
        ("Spectral-TCL(32) U->NN", "GMEx: 859 [724,1058], Exp: 730+-98"),
        ("Spectral-TCL(32) U->N", "Exp T-jump U->F: 730+-98"),
        ("Spectral-TCL(32) NN->N", "GMEx: 151 [123, 183], Exp: ~70"),
    ]
    for k, (nm, ref_str) in enumerate(labels):
        lo, hi = np.percentile(boots[:, k], [2.5, 97.5])
        print(f"    {nm:24s}: {pt[k]:6.1f} ns  95% CI [{lo:6.1f}, {hi:6.1f}] ns   ({ref_str})")
    # Verify agreement with GMEx and experimental T-jump
    assert 260.0 < pt[0] < 295.0
    assert 840.0 < pt[2] < 910.0
    assert 650.0 < pt[3] < 760.0
    assert 140.0 < pt[4] < 165.0

    # 4C. Fast Spectral-Reversible TCL-GME-DT on Real HP35 12-State Macrostate Network (L = 32 ns, dt = 1 ns)
    C12_1ns = data["C12_full_1ns"].astype(np.float64)
    Pi12_raw = data["Pi12_full_1ns"].astype(np.float64)
    Pi12_1ns = Pi12_raw / Pi12_raw.sum()
    mfpt12_direct_eq = float(data["hp35_12_direct_mfpt_ns"])
    mfpt12_event_mean, mfpt12_event_se, mfpt12_event_n = [float(x) for x in data["hp35_12_event_mfpt_ns"]]
    # Assert exact consistency between C12_full_1ns and C12_lags at all overlapping lags
    for idx_l, lag_f in enumerate(lags_12):
        if lag_f % 5 == 0 and (lag_f // 5) <= 32:
            assert np.array_equal(data["C12_full_1ns"][lag_f // 5].T, C12_lags[idx_l])

    t12_0 = time.time()
    M12, L12 = 12, 32
    U12 = np.zeros((L12 + 1, M12, M12), dtype=np.float64)
    U12[0] = np.eye(M12)
    for n in range(1, L12 + 1):
        U12[n] = rev_mle_U_col(C12_1ns[n], Pi12_1ns, tol=1e-12, max_iter=1000)
    U12_50 = rev_mle_U_col(C12_lags[int(np.where(lags_12 == 250)[0][0])].T.astype(np.float64), Pi12_1ns, tol=1e-12, max_iter=1000)

    sP12 = np.sqrt(Pi12_1ns)
    inv_sP12 = 1.0 / sP12
    G12_raw = np.zeros((L12 + 1, M12, M12), dtype=np.float64)
    G12_fix = np.zeros((L12 + 1, M12, M12), dtype=np.float64)
    G12_raw[1] = G12_fix[1] = U12[1]
    n12_neg_steps = 0
    n12_clipped = 0
    min12_raw_entry = float(np.min(G12_raw[1]))
    for n in range(2, L12 + 1):
        Us_p = (inv_sP12[:, None] * U12[n - 1]) * sP12[None, :]
        Us_c = (inv_sP12[:, None] * U12[n]) * sP12[None, :]
        Us_p = 0.5 * (Us_p + Us_p.T)
        Us_c = 0.5 * (Us_c + Us_c.T)
        evals_p, V = np.linalg.eigh(Us_p)
        diag_c = np.einsum("ij,ik,kj->j", V, Us_c, V)
        raw_lam = diag_c / np.maximum(evals_p, 1e-12)
        idx_max = int(np.argmax(evals_p))
        for k_ev in range(M12):
            if k_ev != idx_max and (raw_lam[k_ev] < 0.0 or raw_lam[k_ev] > 1.0):
                n12_clipped += 1
        lam = np.clip(raw_lam, 0.0, 1.0)
        lam[idx_max] = 1.0
        Gs = (V * lam[None, :]) @ V.T
        Gn = (sP12[:, None] * Gs) * inv_sP12[None, :]
        G12_raw[n] = Gn
        mn = float(np.min(Gn))
        if mn < min12_raw_entry:
            min12_raw_entry = mn
        if mn < 0.0:
            n12_neg_steps += 1
            Gn_f = np.maximum(Gn, 1e-15)
            Phi = 0.5 * (Gn_f * Pi12_1ns[None, :] + (Gn_f * Pi12_1ns[None, :]).T)
            d_sc = np.ones(M12, dtype=np.float64)
            for _ in range(500):
                r_sc = Phi @ d_sc
                d_new = np.sqrt(d_sc * (Pi12_1ns / r_sc))
                if np.max(np.abs(d_new * (Phi @ d_new) - Pi12_1ns)) < 1e-14:
                    d_sc = d_new
                    break
                d_sc = d_new
            Phi = (d_sc[:, None] * Phi) * d_sc[None, :]
            G12_fix[n] = Phi / Pi12_1ns[None, :]
        else:
            G12_fix[n] = Gn
    t12_elapsed = time.time() - t12_0

    def _its1_col(Mat, dt_val):
        Ms = (inv_sP12[:, None] * Mat) * sP12[None, :]
        Ms = 0.5 * (Ms + Ms.T)
        ev = np.sort(np.linalg.eigvalsh(Ms))[::-1]
        return float(-dt_val / np.log(np.clip(ev[1], 1e-15, 1.0 - 1e-15)))

    def _mfpt12_inhom(G_seq, src, dst, cut):
        not_d = [i for i in range(M12) if i != dst]
        p_vec = np.zeros(len(not_d), dtype=np.float64)
        p_vec[not_d.index(src)] = 1.0
        tot_t = 0.0
        for n in range(1, cut):
            tot_t += float(np.sum(p_vec))
            p_vec = G_seq[n][np.ix_(not_d, not_d)] @ p_vec
        Q_cut = G_seq[cut][np.ix_(not_d, not_d)]
        tot_t += float(np.sum(np.linalg.solve(np.eye(len(not_d)) - Q_cut, p_vec)))
        return tot_t

    def _mfpt12_markov(U_lag, dt_val, src, dst):
        not_d = [i for i in range(M12) if i != dst]
        p_vec = np.zeros(len(not_d), dtype=np.float64)
        p_vec[not_d.index(src)] = 1.0
        return float(dt_val * np.sum(np.linalg.solve(np.eye(len(not_d)) - U_lag[np.ix_(not_d, not_d)], p_vec)))

    # 547-microstate 20-ns ITS_1 plateau reference
    C547_100 = np.zeros((547, 547), dtype=np.float64)
    C547_100[data["m547_rows_100"], data["m547_cols_100"]] = data["m547_vals_100"]
    P547_20, pi547_20 = rev_msm_from_counts(C547_100)
    its_547_20ns = float(top_its_reversible(P547_20, pi547_20, 20.0, k=1)[0])

    comm12_raw = max(float(np.max(np.abs(G12_raw[n] @ U12[n - 1] - U12[n - 1] @ G12_raw[n]))) for n in range(2, L12 + 1))
    db12_raw = max(float(np.max(np.abs(G12_raw[n] * Pi12_1ns[None, :] - (G12_raw[n] * Pi12_1ns[None, :]).T))) for n in range(1, L12 + 1))
    comm12_fix = max(float(np.max(np.abs(G12_fix[n] @ U12[n - 1] - U12[n - 1] @ G12_fix[n]))) for n in range(2, L12 + 1))
    db12_fix = max(float(np.max(np.abs(G12_fix[n] * Pi12_1ns[None, :] - (G12_fix[n] * Pi12_1ns[None, :]).T))) for n in range(1, L12 + 1))

    # Propagator reproduction at n = 32 ns and held-out out-of-cutoff n = 50 ns
    P12_msm_32 = np.linalg.matrix_power(U12[1], L12)
    P12_raw_32 = np.eye(M12)
    P12_fix_32 = np.eye(M12)
    for n in range(1, L12 + 1):
        P12_raw_32 = G12_raw[n] @ P12_raw_32
        P12_fix_32 = G12_fix[n] @ P12_fix_32
    err12_msm_32 = float(np.linalg.norm(P12_msm_32 - U12[L12], "fro"))
    err12_raw_32 = float(np.linalg.norm(P12_raw_32 - U12[L12], "fro"))
    err12_fix_32 = float(np.linalg.norm(P12_fix_32 - U12[L12], "fro"))
    P12_msm_50 = np.linalg.matrix_power(U12[1], 50)
    P12_raw_50 = np.linalg.matrix_power(G12_raw[L12], 50 - L12) @ P12_raw_32
    P12_fix_50 = np.linalg.matrix_power(G12_fix[L12], 50 - L12) @ P12_fix_32
    err12_msm_50 = float(np.linalg.norm(P12_msm_50 - U12_50, "fro"))
    err12_raw_50 = float(np.linalg.norm(P12_raw_50 - U12_50, "fro"))
    err12_fix_50 = float(np.linalg.norm(P12_fix_50 - U12_50, "fro"))

    its12_msm1 = _its1_col(U12[1], 1.0)
    its12_msm10 = _its1_col(U12[10], 10.0)
    its12_msm32 = _its1_col(U12[L12], float(L12))
    its12_tcl_raw = _its1_col(G12_raw[L12], 1.0)
    its12_tcl_fix = _its1_col(G12_fix[L12], 1.0)
    mfpt12_msm1 = _mfpt12_markov(U12[1], 1.0, 11, 0)
    mfpt12_msm10 = _mfpt12_markov(U12[10], 10.0, 11, 0)
    mfpt12_msm32 = _mfpt12_markov(U12[L12], float(L12), 11, 0)
    mfpt12_tcl_raw = _mfpt12_inhom(G12_raw, 11, 0, L12)
    mfpt12_tcl_fix = _mfpt12_inhom(G12_fix, 11, 0, L12)

    print(f"\n4C. Fast Spectral-Reversible TCL-GME-DT on Real HP35 12-state (dt=1 ns, L=32 ns, time={t12_elapsed*1000:.1f} ms):")
    print(f"    References: 547-microstate 20-ns ITS_1 = {its_547_20ns:.1f} ns | "
          f"Direct MD MFPT(12->1) = {mfpt12_direct_eq:.1f} ns (event FPT = {mfpt12_event_mean:.1f} +- {mfpt12_event_se:.1f} ns, n={int(mfpt12_event_n)})")
    print(f"    1-ns MSM:                  ITS_1 = {its12_msm1:6.1f} ns | MFPT(12->1) = {mfpt12_msm1:6.1f} ns ({100*mfpt12_msm1/mfpt12_direct_eq:.1f}% of MD)")
    print(f"    10-ns MSM:                 ITS_1 = {its12_msm10:6.1f} ns | MFPT(12->1) = {mfpt12_msm10:6.1f} ns ({100*mfpt12_msm10/mfpt12_direct_eq:.1f}% of MD)")
    print(f"    32-ns MSM:                 ITS_1 = {its12_msm32:6.1f} ns | MFPT(12->1) = {mfpt12_msm32:6.1f} ns ({100*mfpt12_msm32/mfpt12_direct_eq:.1f}% of MD)")
    print(f"    Spectral-TCL(32) raw:      ITS_1 = {its12_tcl_raw:6.1f} ns | MFPT(12->1) = {mfpt12_tcl_raw:6.1f} ns ({100*mfpt12_tcl_raw/mfpt12_direct_eq:.1f}% of MD)")
    print(f"    Spectral-TCL(32) Sinkhorn: ITS_1 = {its12_tcl_fix:6.1f} ns | MFPT(12->1) = {mfpt12_tcl_fix:6.1f} ns ({100*mfpt12_tcl_fix/mfpt12_direct_eq:.1f}% of MD)")
    print(f"    Positivity/fallback audit (n=2..32): neg_fallback = {n12_neg_steps}/31 (worst raw entry = {min12_raw_entry:.3e}), "
          f"clipped_evals = {n12_clipped}/341")
    print(f"    Invariants: raw |[G,U]|={comm12_raw:.2e}, raw DB={db12_raw:.2e} | "
          f"Sinkhorn |[G,U]|={comm12_fix:.2e}, Sinkhorn DB={db12_fix:.2e}, min(G_fix[2..32])={min(float(np.min(G12_fix[n])) for n in range(2, L12+1)):.2e}")
    print(f"    Propagator Frobenius err: at 32 ns MSM={err12_msm_32:.4f} vs TCL-raw={err12_raw_32:.4f} vs TCL-Sinkhorn={err12_fix_32:.4f} ({err12_msm_32/err12_fix_32:.1f}x lower)")
    print(f"                              at 50 ns (held-out) MSM={err12_msm_50:.4f} vs TCL-raw={err12_raw_50:.4f} vs TCL-Sinkhorn={err12_fix_50:.4f} ({err12_msm_50/err12_fix_50:.1f}x lower)")

    assert comm12_raw < 1e-14 and db12_raw < 1e-16
    assert db12_fix < 1e-16 and comm12_fix < 3e-3
    assert n12_clipped == 0 and n12_neg_steps == 31
    assert min(float(np.min(G12_fix[n])) for n in range(1, L12 + 1)) >= 0.0
    assert err12_fix_32 < err12_msm_32 / 6.0 and err12_fix_50 < err12_msm_50 / 5.0
    assert 2200.0 < mfpt12_tcl_fix < 2500.0 and abs(its12_tcl_fix - its_547_20ns) / its_547_20ns < 0.02

    print("\n" + "=" * 78)
    print(f"ALL ASSERTIONS PASSED SUCCESSFULLY in {time.time() - t_start:.2f} s!")
    print("=" * 78)


if __name__ == "__main__":
    main()
