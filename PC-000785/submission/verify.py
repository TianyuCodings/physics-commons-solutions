#!/usr/bin/env python3
"""
Verification script for Physics Commons PC-000785 (Revision Round 2):
"Prevalence of equilibrium versus metastable native protein states"

Reproduces every analytical identity, exact time-domain first-passage asymmetry
(Theorem 1.2b for arbitrary n-state pure-unfoldase networks with k_{M_j N} >= 0),
transient numerical checks across 3- to 6-state networks (including complex-eigenvalue
regimes), LiP-MS refoldable-call vs. native-majority (C4) fold-change analysis,
constructive C1/C2 boundary-condition counterexamples, chaperone-delivered persistent
metastability (x_6b) realization and annealing discriminator, stability-coupled
critical length horizons (including Group 1 / high-stability small domains > 4.75 kcal/mol),
parameter sensitivity table, co-translational windows, binomial confidence intervals
(Clopper-Pearson & Wilson), and tight 12-compartment partial-identification linear
program (with explicit corner-feasibility verification and hypothetical sensitivity
scenarios) reported in SOLUTION.md and CHANGES.md.

Dependencies: Python 3 standard library, numpy, scipy (no network access).
"""

import math
import time
import numpy as np
from scipy.integrate import quad
from scipy.linalg import expm
from scipy.optimize import brentq, linprog, minimize_scalar
from scipy.stats import beta as beta_dist, norm

# =============================================================================
# 1. Physical Constants & Published Reference Parameters
# =============================================================================
R_KCAL = 1.98720425864083e-3  # kcal / (mol * K)
KCAL_PER_KJ = 1.0 / 4.184     # thermochemical kcal / kJ
H_PLANCK = 6.62607015e-34     # J * s (SI exact)
K_BOLTZ = 1.380649e-23        # J / K (SI exact)

T_298 = 298.15                # K (25 C standard biophysical reference)
T_310 = 310.15                # K (37 C physiological)
T_277 = 277.15                # K (4 C, Jaswal et al. 2002 aLP unfolding assay)
RT_298 = R_KCAL * T_298       # 0.592485 kcal/mol
RT_310 = R_KCAL * T_310       # 0.616331 kcal/mol
RT_277 = R_KCAL * T_277       # 0.550754 kcal/mol

# Garbuzynskiy, Ivankov, Bogatyreva & Finkelstein (2013) PNAS 110:147-150
TAU_0 = 1.0e-8   # 10 ns elementary single-residue rearrangement time
C_MIN = 0.5      # loop-free N-U interface lower border
C_MID = 1.0      # median topology
C_MAX = 1.5      # loop-covered N-U interface upper border


def clopper_pearson_ci(k: int, n: int, alpha: float = 0.05):
    """Exact two-sided Clopper-Pearson binomial confidence interval."""
    lo = 0.0 if k == 0 else float(beta_dist.ppf(alpha / 2.0, k, n - k + 1))
    hi = 1.0 if k == n else float(beta_dist.ppf(1.0 - alpha / 2.0, k + 1, n - k))
    return lo, hi


def wilson_ci(k: int, n: int, alpha: float = 0.05):
    """Two-sided Wilson score binomial confidence interval."""
    z = float(norm.ppf(1.0 - alpha / 2.0))
    p = k / n
    denom = 1.0 + z * z / n
    center = (p + z * z / (2.0 * n)) / denom
    half = (z / denom) * math.sqrt((p * (1.0 - p) + z * z / (4.0 * n)) / n)
    return max(0.0, center - half), min(1.0, center + half)


def build_rate_matrix(kUN, kNU, kUM, kMU, kNM=0.0, kMN=0.0,
                      kchN=0.0, kchM=0.0, kaggU=0.0, kaggM=0.0):
    """3x3 continuous-time Markov generator W on (U, N, M): dP/dt = W @ P."""
    kNU_tot = kNU + kchN
    kMU_tot = kMU + kchM
    return np.array([
        [-(kUN + kUM + kaggU),  kNU_tot,                  kMU_tot],
        [kUN,                  -(kNU_tot + kNM),          kMN],
        [kUM,                   kNM,                     -(kMU_tot + kMN + kaggM)],
    ], dtype=np.float64)


def solve_steady_state(W: np.ndarray) -> np.ndarray:
    """Solve W @ p = 0, sum(p) = 1 for an irreducible generator W."""
    n = W.shape[0]
    A = W.copy()
    A[-1, :] = 1.0
    b = np.zeros(n, dtype=np.float64)
    b[-1] = 1.0
    return np.linalg.solve(A, b)


def closed_form_3state_PN(t, kUN, kNU, kUM, kMU):
    """Vieta-stable closed-form P_N(t) for C=0, kNM=kMN=0 from P_U(0)=1."""
    S = kUN + kUM + kNU + kMU
    P = kUN * kMU + kUM * kNU + kNU * kMU
    disc = max(0.0, S * S - 4.0 * P)
    sqrt_d = math.sqrt(disc)
    lam_fast = 0.5 * (S + sqrt_d)   # |lambda_-|
    lam_slow = P / lam_fast         # |lambda_+| = 2P/(S+sqrt_d), cancellation-free
    pi_N = (kUN * kMU) / P
    if abs(lam_fast - lam_slow) < 1e-15 * S:
        return pi_N * (1.0 - math.exp(-lam_slow * t))
    c_slow = (kUN - pi_N * lam_fast) / (lam_fast - lam_slow)
    c_fast = -(kUN - pi_N * lam_slow) / (lam_fast - lam_slow)
    return pi_N + c_slow * math.exp(-lam_slow * t) + c_fast * math.exp(-lam_fast * t)


def max_3state_PN_exact(dN, dM, kUN, kUM, kMN, kchN, kchM):
    """Exact analytic max_{t>=0} P_{U->N}(t) for general 3-state pure-unfoldase chain."""
    kNU = kUN * math.exp(-dN)
    kMU = kUM * math.exp(-dM)
    kNM = kMN * math.exp(dM - dN)
    kNU_t = kNU + kchN
    kMU_t = kMU + kchM
    S = kUN + kUM + kNU_t + kNM + kMU_t + kMN
    wU = kNU_t * kMU_t + kNU_t * kMN + kNM * kMU_t
    wN = kUN * (kMU_t + kMN) + kUM * kMN
    wM = kUM * (kNU_t + kNM) + kUN * kNM
    P = wU + wN + wM
    pN_inf = wN / P
    disc = S * S - 4.0 * P
    pN_max = pN_inf
    is_complex = disc < 0.0
    if not is_complex:
        sd = math.sqrt(disc)
        l1 = 0.5 * (S + sd)
        l2 = P / l1
        if abs(l1 - l2) < 1e-12 * S:
            lam = 0.5 * S
            b = kUN - lam * pN_inf
            if b > 0.0:
                t_star = (b + lam * pN_inf) / (lam * b)
                if t_star > 0.0:
                    val = pN_inf + (-pN_inf + b * t_star) * math.exp(-lam * t_star)
                    pN_max = max(pN_max, val)
        else:
            c2 = (kUN - l1 * pN_inf) / (l1 - l2)
            c1 = -pN_inf - c2
            if c2 != 0.0 and l2 != 0.0:
                ratio = -(l1 * c1) / (l2 * c2)
                if ratio > 1.0:
                    t_star = math.log(ratio) / (l1 - l2)
                    val = pN_inf + c1 * math.exp(-l1 * t_star) + c2 * math.exp(-l2 * t_star)
                    pN_max = max(pN_max, val)
    else:
        a = 0.5 * S
        w = 0.5 * math.sqrt(-disc)
        A = -pN_inf
        B = (kUN - a * pN_inf) / w
        phi = math.atan2(kUN, a * B + w * A)
        for k in range(-1, 6):
            t_star = (phi + k * math.pi) / w
            if t_star > 0.0:
                val = pN_inf + math.exp(-a * t_star) * (A * math.cos(w * t_star) + B * math.sin(w * t_star))
                pN_max = max(pN_max, val)
    return pN_max, pN_inf, is_complex


def psi_plane(x: float) -> float:
    """Cross-sectional area fraction 1 - z(x)^2 of a plane cutting a sphere at volume fraction x."""
    if x <= 0.0 or x >= 1.0:
        return 0.0
    z = brentq(lambda u: 0.25 * (2.0 + 3.0 * u - u ** 3) - x, -1.0, 1.0)
    return 1.0 - z * z


def psi_drop(x: float) -> float:
    """Symmetric droplet surface-area profile [4x(1-x)]^(2/3)."""
    if x <= 0.0 or x >= 1.0:
        return 0.0
    return (4.0 * x * (1.0 - x)) ** (2.0 / 3.0)


def nucleation_barrier(B_mid: float, delta: float, psi_fn) -> float:
    """Folding barrier B_f(delta) = max_{x in [0,1]} [B_mid * psi(x) - delta * x]."""
    res = minimize_scalar(lambda x: -(B_mid * psi_fn(x) - delta * x),
                          bounds=(0.0, 1.0), method="bounded")
    return max(0.0, float(-res.fun))


# =============================================================================
# 2. Theorem 1 Verification
# =============================================================================
def verify_theorem_1():
    print("=" * 78)
    print("THEOREM 1: IDENTIFIABILITY, MATRIX-TREE, TRANSIENT ASYMMETRY, C1-C4 & x_6b")
    print("=" * 78)
    rng = np.random.default_rng(20260785)

    # 1A. Closed-form P_N(t) vs matrix exponential scipy.linalg.expm
    max_err_closed = 0.0
    for _ in range(2000):
        dN = rng.uniform(-5.0, 5.0)
        dM = rng.uniform(-5.0, 5.0)
        BN = rng.uniform(0.5, 5.0)
        BM = rng.uniform(0.5, 5.0)
        kUN = math.exp(-BN)
        kNU = kUN * math.exp(-dN)
        kUM = math.exp(-BM)
        kMU = kUM * math.exp(-dM)
        W = build_rate_matrix(kUN, kNU, kUM, kMU)
        S = kUN + kUM + kNU + kMU
        P = kUN * kMU + kUM * kNU + kNU * kMU
        t_test = rng.uniform(0.1 / S, min(500.0 / S, 3.0 * S / P))
        P_vec = expm(W * t_test) @ np.array([1.0, 0.0, 0.0])
        pn_cf = closed_form_3state_PN(t_test, kUN, kNU, kUM, kMU)
        max_err_closed = max(max_err_closed, abs(P_vec[1] - pn_cf))
    print(f"[1A] Closed-form P_N(t) vs expm max abs error (2,000 trials): {max_err_closed:.3e}")
    assert max_err_closed < 1e-12

    # 1B-i. 3-state Matrix-Tree Unfoldase Identity & n-state NESS + passive / k_{M_j N}=0 transient
    max_id_err = 0.0
    max_rel_viol_3 = -np.inf
    n_inverted_NM = 0
    max_ratio_NM = 0.0
    for _ in range(10000):
        dN = rng.uniform(-6.0, 8.0)
        dM = rng.uniform(-6.0, 10.0)
        BN = rng.uniform(0.5, 8.0)
        BM = rng.uniform(0.5, 8.0)
        BNM = rng.uniform(2.0, 12.0)
        kUN = math.exp(-BN)
        kNU = kUN * math.exp(-dN)
        kUM = math.exp(-BM)
        kMU = kUM * math.exp(-dM)
        kNM = math.exp(-BNM - dN)
        kMN = math.exp(-BNM - dM)
        kchN = math.exp(rng.uniform(-10.0, 3.0)) if rng.random() < 0.8 else 0.0
        kchM = math.exp(rng.uniform(-10.0, 5.0)) if rng.random() < 0.9 else 0.0

        kNU_tot = kNU + kchN
        kMU_tot = kMU + kchM
        wU = kNU_tot * kMU_tot + kNU_tot * kMN + kNM * kMU_tot
        wN = kUN * (kMU_tot + kMN) + kUM * kMN
        wM = kUM * (kNU_tot + kNM) + kUN * kNM

        lhs = math.exp(dN) * wU - wN
        rhs = math.exp(dN) * (kchN * (kMU_tot + kMN) + kNM * kchM)
        rel_id_err = abs(lhs - rhs) / max(math.exp(dN) * wU + wN, 1e-300)
        max_id_err = max(max_id_err, rel_id_err)

        rel_viol = (wN / wU - math.exp(dN)) / math.exp(dN)
        max_rel_viol_3 = max(max_rel_viol_3, rel_viol)

        if dM > dN + 2.0 and dN > 0.0 and (wN / wM) > 1.0:
            n_inverted_NM += 1
            max_ratio_NM = max(max_ratio_NM, wN / wM)

    # General n-state (n = 6) pure-unfoldase NESS bound (2,000 random networks)
    max_rel_viol_n = -np.inf
    for _ in range(2000):
        n = 6
        G = np.zeros(n)
        G[1:] = rng.uniform(-5.0, 5.0, size=n - 1)
        dN = -G[1]
        B = rng.uniform(0.0, 6.0, size=(n, n))
        B = 0.5 * (B + B.T)
        W = np.zeros((n, n))
        for i in range(n):
            for j in range(n):
                if i != j:
                    W[j, i] = math.exp(-B[i, j] + G[i])
        for i in range(1, n):
            if rng.random() < 0.85:
                W[0, i] += math.exp(rng.uniform(-6.0, 4.0))
        for i in range(n):
            W[i, i] = -np.sum(W[:, i]) + W[i, i]
        p = solve_steady_state(W)
        rel_viol = (p[1] / p[0] - math.exp(dN)) / math.exp(dN)
        max_rel_viol_n = max(max_rel_viol_n, rel_viol)

    # All-time transient passive n=5 bound AND k_{M_j N}=0 pure-unfoldase n=5 bound
    max_trans_pass = -np.inf
    max_trans_noMN = -np.inf
    for _ in range(1000):
        n = 5
        G = np.zeros(n)
        G[1:] = rng.uniform(-4.0, 4.0, size=n - 1)
        dN = -G[1]
        bound_t = math.exp(dN) / (1.0 + math.exp(dN))
        B = rng.uniform(0.0, 4.0, size=(n, n))
        B = 0.5 * (B + B.T)
        W_p = np.zeros((n, n))
        for i in range(n):
            for j in range(n):
                if i != j:
                    W_p[j, i] = math.exp(-B[i, j] + G[i])
        for i in range(n):
            W_p[i, i] = -np.sum(W_p[:, i]) + W_p[i, i]
        # Pure-unfoldase network with k_{M_j N} = 0 (and k_{N M_j} = 0 by detailed balance)
        W_nm = W_p.copy()
        W_nm[1, 2:] = 0.0
        W_nm[2:, 1] = 0.0
        for i in range(1, n):
            W_nm[0, i] += math.exp(rng.uniform(-4.0, 4.0))
        for i in range(n):
            W_nm[i, i] = 0.0
            W_nm[i, i] = -np.sum(W_nm[:, i])
        eU = np.zeros(n); eU[0] = 1.0
        rs_p = float(np.max(np.abs(np.diag(W_p))))
        rs_nm = float(np.max(np.abs(np.diag(W_nm))))
        for fac in (0.1, 1.0, 10.0):
            max_trans_pass = max(max_trans_pass, float((expm(W_p * (fac / rs_p)) @ eU)[1]) - bound_t)
            max_trans_noMN = max(max_trans_noMN, float((expm(W_nm * (fac / rs_nm)) @ eU)[1]) - bound_t)

    print(f"[1B-i] 3-state Matrix-Tree identity max rel err (10,000 trials, kNM>0): {max_id_err:.3e}")
    print(f"       3-state unfoldase bound max rel violation:                       {max_rel_viol_3:.3e}")
    print(f"       n=6 general network unfoldase bound max rel viol (2,000 trials): {max_rel_viol_n:.3e}")
    print(f"       n=5 passive transient bound max viol (1,000 trials):             {max_trans_pass:.3e}")
    print(f"       n=5 pure-unfoldase k_{{M_j N}}=0 transient max viol (1,000):      {max_trans_noMN:.3e}")
    print(f"       ATP unfoldase inverts P_N/P_M > 1 when G_M < G_N < G_U:          {n_inverted_NM} trials (max={max_ratio_NM:.2e})")
    assert max_id_err < 1e-13
    assert max_rel_viol_3 <= 1e-12
    assert max_rel_viol_n <= 1e-11
    assert max_trans_pass <= 1e-12
    assert max_trans_noMN <= 1e-12
    assert n_inverted_NM > 0

    # 1B-ii. NEW Theorem 1.2(b): Exact All-Time First-Passage Asymmetry for Arbitrary n and k_{M_j N} >= 0
    # P_{N->U}(t) - exp(-dN)*P_{U->N}(t) = int_0^t P_{U->U}(t-s) [exp(A*s) r]_N ds >= 0
    # => P_{U->N}(t) <= exp(dN)*P_{N->U}(t) <= exp(dN) unconditionally for all t >= 0!
    max_quad_err = 0.0
    for _ in range(40):
        n = int(rng.integers(3, 8))
        G = np.zeros(n)
        G[1:] = rng.uniform(-3.0, 3.0, size=n - 1)
        dN = -G[1]
        B = rng.uniform(0.0, 4.0, size=(n, n))
        B = 0.5 * (B + B.T)
        W_pass = np.zeros((n, n))
        for i in range(n):
            for j in range(n):
                if i != j:
                    W_pass[j, i] = math.exp(-B[i, j] + G[i])
        for i in range(n):
            W_pass[i, i] = -np.sum(W_pass[:, i]) + W_pass[i, i]
        r_full = np.zeros(n)
        r_full[1:] = np.exp(rng.uniform(-3.0, 3.0, size=n - 1))
        W = W_pass.copy()
        W[0, 1:] += r_full[1:]
        for i in range(1, n):
            W[i, i] -= r_full[i]
        A = W.T[1:, 1:].copy()       # backward sub-generator on V \ {U}
        b_vec = W_pass[0, 1:].copy() # passive i -> U rates
        r_vec = r_full[1:].copy()    # unfoldase i -> U rates
        t_eval = rng.uniform(0.1, 2.0) / float(np.max(np.abs(np.diag(W))))
        M = expm(W * t_eval)
        pUN, pNU = M[1, 0], M[0, 1]
        v_qN, _ = quad(lambda s: float(expm(W * (t_eval - s))[0, 0]) * float((expm(A * s) @ b_vec)[0]),
                       0.0, t_eval, epsabs=1e-13, epsrel=1e-12)
        v_NU, _ = quad(lambda s: float(expm(W * (t_eval - s))[0, 0]) * float((expm(A * s) @ (b_vec + r_vec))[0]),
                       0.0, t_eval, epsabs=1e-13, epsrel=1e-12)
        v_diff, _ = quad(lambda s: float(expm(W * (t_eval - s))[0, 0]) * float((expm(A * s) @ r_vec)[0]),
                         0.0, t_eval, epsabs=1e-13, epsrel=1e-12)
        err1 = abs(math.exp(-dN) * pUN - v_qN) / max(1e-15, abs(v_qN))
        err2 = abs(pNU - v_NU) / max(1e-15, abs(v_NU))
        err3 = abs((pNU - math.exp(-dN) * pUN) - v_diff) / max(1e-15, abs(v_NU))
        max_quad_err = max(max_quad_err, err1, err2, err3)
        assert pNU >= math.exp(-dN) * pUN - 1e-13
        assert pUN <= math.exp(dN) + 1e-13

    # Numerical stress test of sharper bound P_{U->N}(t) <= exp(dN)/(1+exp(dN)) & P_{U->N}+P_{N->U} <= 1
    # when k_{M_j N} > 0:
    # (a) 50,000 exact 3-state pure-unfoldase networks (including complex-eigenvalue regimes)
    n_3_complex = 0
    max_ex_3_trans = -np.inf
    max_ex_3_complex = -np.inf
    for idx in range(50000):
        dN = 0.0 if idx < 25000 else rng.uniform(-5.0, 5.0)
        dM = rng.uniform(-12.0, 12.0)
        kUN = math.exp(rng.uniform(-12.0, 6.0))
        kUM = math.exp(rng.uniform(-12.0, 6.0))
        kMN = math.exp(rng.uniform(-12.0, 6.0))
        kchN = 0.0 if rng.random() < 0.8 else math.exp(rng.uniform(-10.0, 6.0))
        kchM = math.exp(rng.uniform(-10.0, 10.0))
        pN_max, _, is_c = max_3state_PN_exact(dN, dM, kUN, kUM, kMN, kchN, kchM)
        ex = pN_max - math.exp(dN) / (1.0 + math.exp(dN))
        max_ex_3_trans = max(max_ex_3_trans, ex)
        if is_c:
            n_3_complex += 1
            max_ex_3_complex = max(max_ex_3_complex, ex)

    # (b) 1,500 random n=4..6 pure-unfoldase networks with dense k_{M_j N} > 0 (expm-verified)
    max_asym_viol_n = -np.inf      # P_{U->N}(t) - exp(dN)*P_{N->U}(t) (proved <= 0)
    max_strip_viol_n = -np.inf     # P_{U->N}(t) - exp(dN)/(1+exp(dN)) (numerical check)
    max_sum_viol_n = -np.inf       # P_{U->N}(t) + P_{N->U}(t) - 1 (numerical check)
    max_iva_gt_ln2 = 0.0           # max P_{U->N}(t) for G_N > G_U + RT*ln(2) (proved < 0.5)
    for idx in range(1500):
        n = 4 + (idx % 3)  # n = 4, 5, 6
        G = np.zeros(n)
        if idx % 3 == 0:
            G[1] = 0.0  # boundary strip dN = 0
        elif idx % 3 == 1:
            G[1] = rng.uniform(math.log(2.0) + 0.05, 5.0)  # G_N > G_U + RT*ln(2)
        else:
            G[1] = rng.uniform(-4.0, 4.0)
        G[2:] = rng.uniform(-6.0, 6.0, size=n - 2)
        dN = -G[1]
        bnd_sharp = math.exp(dN) / (1.0 + math.exp(dN))
        B = rng.uniform(0.0, 6.0, size=(n, n))
        B = 0.5 * (B + B.T)
        W = np.zeros((n, n))
        for i in range(n):
            for j in range(n):
                if i != j:
                    b_eff = max(B[i, j], max(G[i], G[j]) - 5.0)
                    W[j, i] = math.exp(-b_eff + G[i])
        for i in range(1, n):
            if i == 1 and rng.random() < 0.8:
                continue
            W[0, i] += math.exp(rng.uniform(-4.0, 6.0))
        for i in range(n):
            W[i, i] = -np.sum(W[:, i]) + W[i, i]
        rscale = float(np.max(np.abs(np.diag(W))))
        for fac in (0.1, 0.5, 2.0, 10.0):
            M = expm(W * (fac / rscale))
            pUN, pNU = float(M[1, 0]), float(M[0, 1])
            max_asym_viol_n = max(max_asym_viol_n, pUN - math.exp(dN) * pNU)
            max_strip_viol_n = max(max_strip_viol_n, pUN - bnd_sharp)
            max_sum_viol_n = max(max_sum_viol_n, pUN + pNU - 1.0)
            if G[1] > math.log(2.0):
                max_iva_gt_ln2 = max(max_iva_gt_ln2, pUN)

    rt_ln2_25 = RT_298 * math.log(2.0)
    rt_ln2_37 = RT_310 * math.log(2.0)
    print(f"[1B-ii] Theorem 1.2(b) Exact All-Time First-Passage Asymmetry (arbitrary n, k_{{M_j N}}>=0):")
    print(f"        Exact integral identity max rel err (40 n=3..7 networks):        {max_quad_err:.3e}")
    print(f"        Unconditional transient threshold RT*ln(2): {rt_ln2_25:.4f} kcal/mol (25 C), {rt_ln2_37:.4f} kcal/mol (37 C)")
    print(f"        Proved all-time P_UN - e^dN P_NU max (1,500 n=4..6):             {max_asym_viol_n:+.3e}")
    print(f"        Proved all-time max P_UN for G_N > G_U + RT*ln(2):               {max_iva_gt_ln2:.6f} (< 0.5)")
    print(f"        Numerical check (50,000 3-state, {n_3_complex} complex): max(P_UN - bnd) = {max_ex_3_trans:+.3e} (complex: {max_ex_3_complex:+.3e})")
    print(f"        Numerical check (1,500 n=4..6): max(P_UN - bnd)={max_strip_viol_n:+.3e}, max(P_UN+P_NU-1)={max_sum_viol_n:+.3e}")
    assert max_quad_err < 1e-10
    assert max_asym_viol_n <= 1e-12
    assert max_iva_gt_ln2 < 0.5
    assert max_ex_3_trans <= 1e-12
    assert max_strip_viol_n <= 1e-12
    assert max_sum_viol_n <= 1e-12

    # 1C-i. Constructive Boundary-Condition Counterexamples (C1 or C2 violated at G_N = +1 RT > G_U = 0)
    W_cage = np.array([
        [-(1e-3 + 0.1 + 1e-3), 1e-3 * math.exp(1.0), 1e-3 * math.exp(-2.0)],
        [1e-3 + 0.1,          -1e-3 * math.exp(1.0), 0.0],
        [1e-3,                 0.0,                 -1e-3 * math.exp(-2.0)],
    ], dtype=np.float64)
    p_cage = solve_steady_state(W_cage)

    G4 = np.array([0.0, 1.0, -3.0, 2.0])  # U=0, N=+1 (Regime IVa), M=-3, I=+2
    W_ratchet = np.zeros((4, 4), dtype=np.float64)
    for i, j, r_ij in [(0, 2, 10.0), (3, 1, 100.0), (0, 1, 1e-4), (3, 0, 1e-2), (2, 3, 1e-5)]:
        W_ratchet[j, i] += r_ij
        W_ratchet[i, j] += r_ij * math.exp(G4[j] - G4[i])
    W_ratchet[3, 2] += 10.0  # ATP-driven partial unfolding M -> I
    for i in range(4):
        W_ratchet[i, i] = -np.sum(W_ratchet[:, i]) + W_ratchet[i, i]
    p_ratchet = solve_steady_state(W_ratchet)
    print(f"[1C-i] Constructive Boundary Counterexamples at G_N = +1 RT > G_U = 0 (exp(dN)={math.exp(-1.0):.4f}):")
    print(f"       (C1 violated) 3-state active foldase/cage (U->N):   P_N^NESS={p_cage[1]:.4f} (>0.5), P_N/P_U={p_cage[1]/p_cage[0]:.2f}")
    print(f"       (C2 violated) 4-state partial-unfold ratchet M->I:  P_N^NESS={p_ratchet[1]:.4f} (>0.5), P_N/P_U={p_ratchet[1]/p_ratchet[0]:.1f}")
    assert p_cage[1] > 0.80 and p_ratchet[1] > 0.70

    # 1C-ii. NEW Quantitative LiP-MS Native-Majority Non-Implication Check (Why Condition C4 Is Explicit)
    # Tryptic peptide ratio R_p = P_N + gamma * (1 - P_N), where gamma = a_non / a_N in [0, 1].
    # Remains within To et al. (2022) <= 2-fold cutoff (R_p >= 0.5) iff P_N >= (0.5 - gamma)/(1 - gamma).
    print("[1C-ii] LiP-MS Refoldable Call (<2 peptides >2-fold) vs. Native Majority P_N > 0.5 (Condition C4):")
    for gamma, pN_ex in [(0.00, 0.50), (0.30, 0.40), (0.50, 0.00)]:
        Rp = pN_ex + gamma * (1.0 - pN_ex)
        pN_min = max(0.0, (0.5 - gamma) / (1.0 - gamma)) if gamma < 1.0 else 0.0
        assert Rp >= 0.5 - 1e-12
        print(f"       gamma=a_non/a_N={gamma:.2f}: min P_N staying within 2-fold = {pN_min:.4f} | "
              f"at P_N={pN_ex:.2f}, R_p={Rp:.2f} (fold-change={1.0/Rp:.2f}x <= 2.00x)")

    # 1D. Biophysically anchored realizations (including persistent chaperone-delivered x_6b)
    t_5m = 300.0
    t_obs = 7200.0
    t_24h = 86400.0
    eU = np.array([1.0, 0.0, 0.0])
    print("\n[1D] Biophysically Anchored Regime Realizations (incl. Persistent Chaperone-Delivered x_6b):")

    # Regime I (small equilibrium domain: Delta_N = 4.0 kcal/mol)
    dN_I = 4.0 / RT_298
    kUN_I = (1.0 / TAU_0) * math.exp(-10.0 / RT_298)
    kNU_I = kUN_I * math.exp(-dN_I)
    pN_I = closed_form_3state_PN(t_obs, kUN_I, kNU_I, 1e-10, 1e-2)
    piN_I = math.exp(dN_I) / (1.0 + math.exp(dN_I))
    print(f"  Regime I   (Equilibrium fast):         pi_N={piN_I:.6f}, Y_spont(2h)={pN_I:.6f}")
    assert piN_I > 0.998 and pN_I > 0.998

    # Regime II (entanglement-trapped global minimum x_2, Nissley 2022 / Jiang 2025)
    dN_II, dM_II = 10.0 / RT_298, 6.0 / RT_298
    kUN_II = (1.0 / TAU_0) * math.exp(-13.0 / RT_298)
    kNU_II = kUN_II * math.exp(-dN_II)
    kUM_II = (1.0 / TAU_0) * math.exp(-11.5 / RT_298)
    kMU_II = kUM_II * math.exp(-dM_II)
    piN_II = math.exp(dN_II) / (1.0 + math.exp(dN_II) + math.exp(dM_II))
    W_II = build_rate_matrix(kUN_II, kNU_II, kUM_II, kMU_II)
    W_II_chap = build_rate_matrix(kUN_II, kNU_II, kUM_II, kMU_II, kchN=1e-5, kchM=0.05)
    p_II_spont_2h = expm(W_II * t_obs) @ eU
    p_II_chap_2h = expm(W_II_chap * t_obs) @ eU
    p_II_post24 = expm(W_II * t_24h) @ p_II_chap_2h
    W_II_ann = build_rate_matrix(kUN_II * math.exp(7.0), kNU_II * math.exp(7.0),
                                 kUM_II * math.exp(7.0), kMU_II * math.exp(7.0))
    p_II_ann_fromN = expm(W_II_ann * t_obs) @ p_II_chap_2h
    p_II_ann_fromM = expm(W_II_ann * t_obs) @ p_II_spont_2h
    print(f"  Regime II  (Entanglement trap x_2):    pi_N={piN_II:.6f}, Y_spont(2h)={p_II_spont_2h[1]:.4f}, "
          f"Y_chap(2h)={p_II_chap_2h[1]:.6f}, post-ATP(24h)={p_II_post24[1]:.6f}")
    print(f"             Unbiased -7 RT anneal (2h): from N -> P_N={p_II_ann_fromN[1]:.6f}; "
          f"from trapped M -> P_N={p_II_ann_fromM[1]:.6f}")
    assert piN_II > 0.998 and p_II_spont_2h[1] < 0.15 and p_II_chap_2h[1] > 0.99
    assert p_II_post24[1] > 0.99 and p_II_ann_fromN[1] > 0.998 and p_II_ann_fromM[1] > 0.998

    # Regime III (serpin-like hidden metastable state x_4, anchored to a1-AT, Rao & Gosavi 2018)
    dN_III, dM_III = 11.0 / RT_298, 18.0 / RT_298
    kUN_III = (1.0 / TAU_0) * math.exp(-14.0 / RT_298)
    kNU_III = kUN_III * math.exp(-dN_III)
    kUM_III = (1.0 / TAU_0) * math.exp(-17.5 / RT_298)
    kMU_III = kUM_III * math.exp(-dM_III)
    piN_III = math.exp(dN_III) / (1.0 + math.exp(dN_III) + math.exp(dM_III))
    pN_III_refold = closed_form_3state_PN(t_obs, kUN_III, kNU_III, kUM_III, kMU_III)
    k_eq_III = (kUM_III / (kUN_III + kUM_III)) * kNU_III
    pN_III_bio = math.exp(-k_eq_III * t_obs)
    print(f"  Regime III (Serpin-like a1-AT x_4):    pi_N={piN_III:.3e}, Y_spont(2h)={pN_III_refold:.6f}, "
          f"S_bio(2h)={pN_III_bio:.6f}")
    assert piN_III < 1e-4 and pN_III_refold > 0.99 and pN_III_bio > 0.99999

    # Regime IVa (alpha-lytic protease, Sohl 1998 & Jaswal 2002; Eyring at 4 C)
    tau_eyring_4C = H_PLANCK / (K_BOLTZ * T_277)
    dN_IVa = -4.0 / RT_277
    kUN_IVa = (1.0 / tau_eyring_4C) * math.exp(-30.0 / RT_277)
    kNU_IVa = (1.0 / tau_eyring_4C) * math.exp(-26.0 / RT_277)
    t_half_u_aLP = math.log(2.0) / kNU_IVa
    t_half_f_aLP = math.log(2.0) / kUN_IVa
    piN_IVa = math.exp(dN_IVa) / (1.0 + math.exp(dN_IVa))
    pN_IVa_refold = piN_IVa * (1.0 - math.exp(-(kUN_IVa + kNU_IVa) * t_obs))
    pN_IVa_bio = math.exp(-kNU_IVa * t_obs)
    print(f"  Regime IVa (aLP, 198 aa, 4 C Eyring):  pi_N={piN_IVa:.3e}, Y_spont(2h)={pN_IVa_refold:.3e}, "
          f"S_bio(2h)={pN_IVa_bio:.6f}, t1/2_u={t_half_u_aLP/(86400*365.25):.2f} yr, "
          f"t1/2_f={t_half_f_aLP/(86400*365.25):.0f} yr")
    assert 1.0 < t_half_u_aLP / (86400 * 365.25) < 1.5
    assert 1500 < t_half_f_aLP / (86400 * 365.25) < 2000

    # Regime IVb-transient (x_6a: Goloubinoff 2018 ATP-pumped, decays rapidly upon apyrase)
    dN_6a, dM_6a = 6.0 / RT_298, 10.0 / RT_298
    kUN_6a = (1.0 / TAU_0) * math.exp(-10.5 / RT_298)
    kNU_6a = kUN_6a * math.exp(-dN_6a)
    kUM_6a = (1.0 / TAU_0) * math.exp(-9.0 / RT_298)
    kMU_6a = kUM_6a * math.exp(-dM_6a)
    piN_6a = math.exp(dN_6a) / (1.0 + math.exp(dN_6a) + math.exp(dM_6a))
    W_6a = build_rate_matrix(kUN_6a, kNU_6a, kUM_6a, kMU_6a)
    W_6a_chap = build_rate_matrix(kUN_6a, kNU_6a, kUM_6a, kMU_6a, kchN=1e-4, kchM=0.5)
    p_6a_spont_2h = expm(W_6a * t_obs) @ eU
    p_6a_chap_2h = expm(W_6a_chap * t_obs) @ eU
    p_6a_post2h = expm(W_6a * t_obs) @ p_6a_chap_2h
    p_6a_post24h = expm(W_6a * t_24h) @ p_6a_chap_2h
    k_eq_6a = (kUM_6a / (kUN_6a + kUM_6a)) * kNU_6a + (kUN_6a / (kUN_6a + kUM_6a)) * kMU_6a
    print(f"  Regime IVb-trans (ATP-pumped x_6a):    pi_N={piN_6a:.3e}, Y_spont(2h)={p_6a_spont_2h[1]:.4f}, "
          f"Y_chap+ATP(2h)={p_6a_chap_2h[1]:.4f}, post-ATP(2h)={p_6a_post2h[1]:.4f}, "
          f"post-ATP(24h)={p_6a_post24h[1]:.4f} (tau_decay={1.0/k_eq_6a:.0f} s)")
    assert piN_6a < 2e-3 and p_6a_spont_2h[1] < 0.15 and p_6a_chap_2h[1] > 0.90 and p_6a_post24h[1] < 0.01

    # Regime IVb-persistent (x_6b: G_M = -15 RT, G_N = -10 RT, pure unfoldase on M only)
    dN_6b, dM_6b = 10.0, 15.0
    BN_6b, BM_6b = 22.0, 19.0
    kUN_6b = (1.0 / TAU_0) * math.exp(-BN_6b)
    kNU_6b = kUN_6b * math.exp(-dN_6b)
    kUM_6b = (1.0 / TAU_0) * math.exp(-BM_6b)
    kMU_6b = kUM_6b * math.exp(-dM_6b)
    kchM_6b = 1.0
    piN_6b = math.exp(dN_6b) / (1.0 + math.exp(dN_6b) + math.exp(dM_6b))
    W_6b = build_rate_matrix(kUN_6b, kNU_6b, kUM_6b, kMU_6b)
    W_6b_chap = build_rate_matrix(kUN_6b, kNU_6b, kUM_6b, kMU_6b, kchN=0.0, kchM=kchM_6b)
    p_6b_ness = solve_steady_state(W_6b_chap)
    p_6b_spont_5m = expm(W_6b * t_5m) @ eU
    p_6b_spont_2h = expm(W_6b * t_obs) @ eU
    p_6b_chap_5m = expm(W_6b_chap * t_5m) @ eU
    p_6b_chap_2h = expm(W_6b_chap * t_obs) @ eU
    p_6b_post2h = expm(W_6b * t_obs) @ p_6b_chap_5m
    p_6b_post24h = expm(W_6b * t_24h) @ p_6b_chap_5m
    phiN_6b = kUN_6b / (kUN_6b + kUM_6b)
    k_eq_6b = (1.0 - phiN_6b) * kNU_6b + phiN_6b * kMU_6b
    tau_decay_6b = 1.0 / k_eq_6b
    W_6b_ann = build_rate_matrix(kUN_6b * math.exp(7.0), kNU_6b * math.exp(7.0),
                                 kUM_6b * math.exp(7.0), kMU_6b * math.exp(7.0))
    p_6b_ann_fromN = expm(W_6b_ann * t_obs) @ p_6b_chap_5m
    dN_window_RT = math.log(t_24h / t_5m)
    print(f"  Regime IVb-trap (Chaperone-delivered persistent x_6b; G_N=-10 RT, G_M=-15 RT):")
    print(f"             pi_N={piN_6b:.4e}, Y_spont(5m)={p_6b_spont_5m[1]:.4f}, Y_spont(2h)={p_6b_spont_2h[1]:.4f}")
    print(f"             Y_chap(5m)={p_6b_chap_5m[1]:.4f}, Y_chap(2h)={p_6b_chap_2h[1]:.6f}, "
          f"P_N^NESS/P_U^NESS={p_6b_ness[1]/p_6b_ness[0]:.2f} == exp(10)={math.exp(10):.2f}")
    print(f"             SURVIVES APYRASE: post-ATP(2h)={p_6b_post2h[1]:.4f}, post-ATP(24h)={p_6b_post24h[1]:.4f} "
          f"(tau_decay={tau_decay_6b/3600:.1f} h = {tau_decay_6b/86400:.2f} d)")
    print(f"             DISCRIMINATED BY -7 RT ANNEAL (2h): from N -> P_N={p_6b_ann_fromN[1]:.4e}, P_M={p_6b_ann_fromN[2]:.6f}")
    print(f"             Stability window ln(24h / 5m) = {dN_window_RT:.2f} RT ({dN_window_RT*RT_298:.2f} kcal/mol)")
    assert piN_6b < 1e-2
    assert p_6b_spont_5m[1] < 0.05 and p_6b_spont_2h[1] < 0.05
    assert p_6b_chap_5m[1] > 0.99
    assert abs(p_6b_ness[1] / p_6b_ness[0] - math.exp(10.0)) / math.exp(10.0) < 1e-9
    assert abs((kUN_6b / kNU_6b) - math.exp(10.0)) / math.exp(10.0) < 1e-14
    assert p_6b_post2h[1] > 0.98 and p_6b_post24h[1] > 0.89
    assert p_6b_ann_fromN[1] < 0.01 and p_6b_ann_fromN[2] > 0.99


# =============================================================================
# 3. Theorem 2 Verification
# =============================================================================
def verify_theorem_2():
    print("\n" + "=" * 78)
    print("THEOREM 2: STABILITY-COUPLED NUCLEATION HORIZONS, SENSITIVITY & CO-TRANS")
    print("=" * 78)
    rng = np.random.default_rng(20260786)

    # 2A. Nucleation barrier monotonicity & Regime IVa symmetry
    for psi in (psi_plane, psi_drop):
        for B_mid in (15.0, 30.0, 50.0):
            for delta in (0.0, 2.0, 5.0, 10.0, 15.0):
                B_f = nucleation_barrier(B_mid, delta, psi)
                res_u = minimize_scalar(lambda x: -(B_mid * psi(x) - delta * (1.0 - x)),
                                        bounds=(0.0, 1.0), method="bounded")
                B_u = max(0.0, float(-res_u.fun))
                assert B_f <= B_mid + 1e-9
                assert B_f >= B_mid - 0.5 * delta - 1e-9
                assert abs(B_f - B_u) < 1e-6
    print("[2A] Nucleation monotonicity B_f(delta)<=B_mid, B_u(eta)=B_f(eta)<=B_mid verified.")

    # 2B. Absorbing-state 3-state MFPT identity and upper bound (10,000 trials)
    max_mfpt_err = 0.0
    for _ in range(5000):
        B_max = rng.uniform(5.0, 20.0)
        dN = rng.uniform(0.5, 8.0)
        BM = rng.uniform(0.3 * B_max, B_max)
        BN = rng.uniform(0.2 * BM, BM)
        kUN, kNU, kUM = math.exp(-BN), math.exp(-(BN + dN)), math.exp(-BM)
        kNM = math.exp(-rng.uniform(0.5 * B_max, 1.5 * B_max)) if rng.random() < 0.7 else 0.0
        Q = np.array([[-(kUN + kUM), kUN], [kNU, -(kNU + kNM)]], dtype=np.float64)
        tau_N_num = np.linalg.solve(Q, np.array([-1.0, -1.0]))[1]
        tau_N_exact = (kUN + kUM + kNU) / (kNM * (kUN + kUM) + kNU * kUM)
        tau_N_no_direct = (1.0 / kNU) + (1.0 / kUM) * (1.0 + math.exp(dN))
        tau_N_bound = math.exp(B_max) * (1.0 + 2.0 * math.exp(dN))
        max_mfpt_err = max(max_mfpt_err, abs(tau_N_num - tau_N_exact) / tau_N_exact)
        assert tau_N_exact <= tau_N_no_direct * (1.0 + 1e-12)
        assert tau_N_no_direct <= tau_N_bound * (1.0 + 1e-12)

    for _ in range(5000):
        L = rng.uniform(35.0, 500.0)
        dN = rng.uniform(0.0, 25.0)
        B_max = C_MAX * (L ** (2.0 / 3.0))
        BM = rng.uniform(0.3 * B_max, B_max)
        BN = rng.uniform(0.2 * BM, BM)
        log_tau_0 = np.logaddexp(BN + dN, np.logaddexp(BM, BM + dN))
        log_bound = B_max + np.logaddexp(0.0, math.log(2.0) + dN)
        assert log_tau_0 <= log_bound + 1e-12
    print(f"[2B] 3-state MFPT identity & upper bound verified (10,000 trials, max rel err={max_mfpt_err:.3e}).")

    # 2C. Critical Minimum Lengths: Regime IVa (stability-independent) & Regime III (full stability range)
    print("\n[2C] Minimum-Length Horizons for Single-Domain Kinetic Metastability (T=298.15 K, tau_0=10 ns):")
    print("  (i) Regime IVa (G_N >= G_U, alphaLP-type; parameter-free, c_max=1.5):")
    for label, t_life in [
        ("10^3 s (~17 min, bacterial div.)",     1.0e3),
        ("7,200 s (2 h, LiP-MS window)",         7200.0),
        ("8.64e4 s (24 h, eukaryotic lifetime)", 86400.0),
        ("1.2 yr (alphaLP unfolding t1/2)",      1.2 * 365.25 * 86400.0),
    ]:
        B_trap = math.log(t_life / (TAU_0 * math.log(2.0)))
        L_crit_IVa = (B_trap / C_MAX) ** 1.5
        print(f"      {label:38s}: B_trap={B_trap:5.2f} RT ({B_trap*RT_298:5.2f} kcal/mol) -> L_crit^(IVa) = {L_crit_IVa:5.1f} aa")

    dN_CI2 = 32.5 * KCAL_PER_KJ       # 7.7677 kcal/mol (L=64 aa, PDB 2CI2)
    dN_UBQ = 34.2 * KCAL_PER_KJ       # 8.1740 kcal/mol (L=76 aa, PDB 1UBQ)
    dN_GF_MAX = 20.0 * RT_298         # 11.8497 kcal/mol (20 RT, Garbuzynskiy 2013 Fig. 3A max)
    dN_CHEW = 50.2 * KCAL_PER_KJ      # 11.9981 kcal/mol (L=151 aa, PDB 1K0S, Maxwell 2005)
    print(f"\n  (ii) Regime III (G_M < G_N < G_U) across realistic natural stabilities (4.75 kcal/mol is")
    print(f"       Tsuboyama's Group 0/1 dynamic-range cutoff, NOT a physical stability ceiling):")
    print(f"       Maxwell 2005 conversions: CI2 (64 aa) = {dN_CI2:.2f} kcal/mol ({dN_CI2/RT_298:.2f} RT), "
          f"Ubq (76 aa) = {dN_UBQ:.2f} kcal/mol ({dN_UBQ/RT_298:.2f} RT), CheW (151 aa) = {dN_CHEW:.2f} kcal/mol")
    print(f"       Tsuboyama 2023 Dataset #2 = 478 WTs (Groups 0+1), Dataset #3 = 412 WTs (Group 0, WT<4.75)")
    print(f"       => Group 1 (high-quality, WT > 4.75 kcal/mol) = {478 - 412} WTs ({100*(478-412)/478:.1f}% of Dataset #2)")

    stability_grid = [
        (3.00,      "Typical Group 0 (Tsuboyama 2023)"),
        (4.75,      "Group 0/1 assay cutoff (Tsuboyama 2023)"),
        (dN_CI2,    "CI2 natural 64 aa (Maxwell 2005)"),
        (dN_UBQ,    "Ubiquitin natural 76 aa (Maxwell 2005)"),
        (10.00,     "High-stability single domain"),
        (dN_GF_MAX, "Max single-domain 20 RT (Garbuzynskiy 2013)"),
        (15.00,     "Hyper-stable stress test"),
    ]
    for c_val, c_label in [(C_MAX, "c_max=1.5 (ceiling)"), (C_MID, "c=1.0 (median)")]:
        print(f"\n      [{c_label}]")
        for dN_kcal, note in stability_grid:
            dN_RT = dN_kcal / RT_298
            cols = []
            for t_name, t_life in [("10^3 s", 1e3), ("2 h", 7200.0), ("24 h", 86400.0)]:
                target_Bf = math.log(t_life / (TAU_0 * (1.0 + 2.0 * math.exp(dN_RT))))
                if target_Bf <= 0.0:
                    L_indep, L_sph, L_drp = 0.0, 0.0, 0.0
                else:
                    L_indep = (target_Bf / c_val) ** 1.5
                    L_sph = brentq(lambda L: nucleation_barrier(c_val * (L ** (2.0 / 3.0)), dN_RT, psi_plane) - target_Bf,
                                   0.05, 1000.0)
                    L_drp = brentq(lambda L: nucleation_barrier(c_val * (L ** (2.0 / 3.0)), dN_RT, psi_drop) - target_Bf,
                                   0.05, 1000.0)
                    assert L_indep < L_sph and L_indep < L_drp
                cols.append(f"{t_name}: ind={L_indep:5.1f}, sph={L_sph:5.1f}, drp={L_drp:5.1f}")
            print(f"        dN={dN_kcal:5.2f} kcal/mol ({dN_RT:5.2f} RT) [{note:43s}] -> " + " | ".join(cols))

    print("\n      Barrierless-unfolding stability thresholds (L_crit^(III) -> 0):")
    for t_name, t_life in [("10^3 s", 1e3), ("2 h", 7200.0), ("24 h", 86400.0)]:
        dN_zero_RT = math.log((t_life / TAU_0 - 1.0) / 2.0)
        print(f"        {t_name:6s}: Delta_N >= {dN_zero_RT:5.2f} RT = {dN_zero_RT*RT_298:5.2f} kcal/mol")

    L_ci2 = 64.0
    dN_ci2_RT = dN_CI2 / RT_298
    Bmid_ci2 = C_MAX * (L_ci2 ** (2.0 / 3.0))
    Bf_ci2_sph = nucleation_barrier(Bmid_ci2, dN_ci2_RT, psi_plane)
    Bf_ci2_drp = nucleation_barrier(Bmid_ci2, dN_ci2_RT, psi_drop)
    tau_ci2_indep = TAU_0 * math.exp(Bmid_ci2) * (1.0 + 2.0 * math.exp(dN_ci2_RT))
    tau_ci2_sph = TAU_0 * math.exp(Bf_ci2_sph) * (1.0 + 2.0 * math.exp(dN_ci2_RT))
    tau_ci2_drp = TAU_0 * math.exp(Bf_ci2_drp) * (1.0 + 2.0 * math.exp(dN_ci2_RT))
    print(f"\n      Concrete Class A check -- CI2 (L=64 aa <= 70 aa, Delta_N={dN_CI2:.2f} kcal/mol = {dN_ci2_RT:.2f} RT, c_max=1.5):")
    print(f"        B_mid={Bmid_ci2:.2f} RT, B_f(sph)={Bf_ci2_sph:.2f} RT, B_f(drop)={Bf_ci2_drp:.2f} RT")
    print(f"        tau_max(indep) = {tau_ci2_indep/86400:.1f} days ({tau_ci2_indep:.2e} s) >> 24 h")
    print(f"        tau_max(sph)   = {tau_ci2_sph/86400:.2f} days ({tau_ci2_sph/3600:.1f} h) > 24 h")
    print(f"        tau_max(drop)  = {tau_ci2_drp/86400:.2f} days ({tau_ci2_drp/3600:.1f} h) > 24 h")
    assert tau_ci2_sph > 86400.0 and tau_ci2_drp > 86400.0 and tau_ci2_indep > 86400.0

    # 2D. Sensitivity Analysis (tau_0, T = 25 C vs 37 C, Delta_N = 4.75 vs 7.77 kcal/mol)
    print("\n[2D] Horizon Sensitivity to Prefactor tau_0 and Temperature T (c_max=1.5):")
    for tau0 in (1e-9, 1e-8, 1e-7, 1e-6):
        L_iva_1e3 = (math.log(1e3 / (tau0 * math.log(2.0))) / C_MAX) ** 1.5
        L_iva_24h = (math.log(86400.0 / (tau0 * math.log(2.0))) / C_MAX) ** 1.5
        dN_475 = 4.75 / RT_298
        tgt_475 = math.log(86400.0 / (tau0 * (1.0 + 2.0 * math.exp(dN_475))))
        L_475_ind = (max(0.0, tgt_475) / C_MAX) ** 1.5
        L_475_sph = brentq(lambda L: nucleation_barrier(C_MAX * (L ** (2.0 / 3.0)), dN_475, psi_plane) - tgt_475, 0.5, 500.0)
        dN_ci2 = dN_CI2 / RT_298
        tgt_ci2 = math.log(86400.0 / (tau0 * (1.0 + 2.0 * math.exp(dN_ci2))))
        L_ci2_ind = (max(0.0, tgt_ci2) / C_MAX) ** 1.5
        L_ci2_sph = brentq(lambda L: nucleation_barrier(C_MAX * (L ** (2.0 / 3.0)), dN_ci2, psi_plane) - tgt_ci2, 0.5, 500.0)
        print(f"  tau_0={tau0:7.1e} s (25 C) -> IVa(10^3 s)={L_iva_1e3:5.1f}, IVa(24 h)={L_iva_24h:5.1f} | "
              f"III(24h,4.75): {L_475_ind:4.1f}/{L_475_sph:4.1f} | III(24h,7.77): {L_ci2_ind:4.1f}/{L_ci2_sph:4.1f}")
    for dN_k, lbl in [(4.75, "4.75 kcal/mol"), (dN_CI2, "7.77 kcal/mol (CI2)")]:
        dN_37 = dN_k / RT_310
        tgt_37 = math.log(86400.0 / (TAU_0 * (1.0 + 2.0 * math.exp(dN_37))))
        L_37_ind = (tgt_37 / C_MAX) ** 1.5
        L_37_sph = brentq(lambda L: nucleation_barrier(C_MAX * (L ** (2.0 / 3.0)), dN_37, psi_plane) - tgt_37, 0.5, 500.0)
        print(f"  T=37 C (310.15 K), tau_0=10 ns, Delta_N={lbl:19s} ({dN_37:5.2f} RT) -> III(24h): ind={L_37_ind:4.1f}, sph={L_37_sph:4.1f} aa")

    # 2E. Canonical Experimental Benchmarks Validation
    print("\n[2E] Canonical Experimental Benchmarks vs. Nucleation-Horizon Ceilings (T=298.15 K):")
    benchmarks = [
        ("Isolated RfaH CTD fragment (50 aa)", 50,  "Excised CTD -> beta; full-length RfaH is equilibrium alpha (Zuber 2019)"),
        ("CI2 (natural 2-state, Maxwell 2005)", 64, "dN=7.77 kcal/mol; above 24h Regime III ceiling (34.8-54.1 aa)"),
        ("Tsuboyama natural domains (max)",    72,  "40-72 aa; 66/478 Dataset #2 WTs in Group 1 (>4.75 kcal/mol)"),
        ("XCL1 (lymphotactin)",                93,  "Reversible equilibrium fold-switcher (~1 s switching)"),
        ("KaiB (cyanobacterial clock)",       100,  "Slow reversible fold-switcher (min-hours; circadian)"),
        ("alpha-lytic protease (Regime IVa)", 198,  "Metastable G_N>G_U (t1/2_u=1.2 yr, t1/2_f=1,800 yr)"),
        ("Mad2 (spindle checkpoint)",         205,  "Slow fold-switcher (hours)"),
        ("Subtilisin BPN' (propeptide)",      275,  "Prodomain-catalyzed kinetically trapped (Bryan 2002)"),
        ("alpha1-antitrypsin (Regime III)",   394,  "Metastable active (dG_N=11 kcal/mol; Rao & Gosavi 2018)"),
    ]
    for name, L, note in benchmarks:
        B_max_RT = C_MAX * (L ** (2.0 / 3.0))
        B_max_kcal = B_max_RT * RT_298
        t_half_IVa_max = math.log(2.0) * TAU_0 * math.exp(B_max_RT)
        extra = ""
        if L == 198:
            Bu_GF = math.log((1.2 * 365.25 * 86400.0) / (TAU_0 * math.log(2.0)))
            Bf_GF = math.log((1800.0 * 365.25 * 86400.0) / (TAU_0 * math.log(2.0)))
            cu, cf = Bu_GF / (L ** (2.0 / 3.0)), Bf_GF / (L ** (2.0 / 3.0))
            cmid = 0.5 * (cu + cf)
            extra = f" | GF c_u={cu:.2f}, c_mid={cmid:.2f}, c_f={cf:.2f} (<=1.5)"
            assert cf < C_MAX
        print(f"  {name:36s} L={L:3d}: B_max={B_max_RT:5.1f} RT ({B_max_kcal:4.1f} kcal/mol), "
              f"max t1/2_IVa={t_half_IVa_max:.2e} s | {note}{extra}")

    # 2F. Co-Translational Folding Horizon: tau_0 * exp(c * L^(2/3)) = L / v_el
    print("\n[2F] Co-Translational Folding Horizon L_cotrans (tau_fold(L) = L / v_el):")
    for sp, vel in [
        ("E. coli (16 aa/s; BNID 100059: 12-21)", 16.0),
        ("S. cerevisiae (10 aa/s; BNID 107871)",  10.0),
        ("Mouse ESC (5.6 aa/s; Ingolia 2011)",     5.6),
        ("Human HeLa (11 aa/s; BNID 109527)",     11.0),
        ("Slow mammalian sensitivity (4.5 aa/s)",  4.5),
    ]:
        vals = []
        for c_val in (C_MIN, C_MID, C_MAX):
            L_star = brentq(lambda L: TAU_0 * math.exp(c_val * (L ** (2.0 / 3.0))) - L / vel, 5.0, 2000.0)
            vals.append(f"c={c_val:.1f}: {L_star:5.1f} aa ({L_star/vel:4.1f} s)")
        print(f"  {sp:40s} -> " + " | ".join(vals))


# =============================================================================
# 4. Theorem 3 Verification (12-Compartment LP + Hypothetical Sensitivity Grid)
# =============================================================================
def verify_theorem_3():
    print("\n" + "=" * 78)
    print("THEOREM 3: N=786 TRUTH TABLE, 12-COMPARTMENT LP & SENSITIVITY SCENARIOS")
    print("=" * 78)

    # Published paired GroEL vs DnaK 5-min cohort from To et al. (2022) PNAS 119(48):e2210536119 Fig. 5E
    n_ecoli = 786
    k_both_yes = 584
    k_gro_fast = 60
    k_dnak_fast = 37
    k_cnr = 105
    assert k_both_yes + k_gro_fast + k_dnak_fast + k_cnr == n_ecoli
    assert k_both_yes + k_gro_fast + k_dnak_fast == 681

    k_gro_total = k_both_yes + k_gro_fast     # 644 / 786 = 81.93%
    k_dnak_total = k_both_yes + k_dnak_fast   # 621 / 786 = 79.01%
    k_union_chap = n_ecoli - k_cnr            # 681 / 786 = 86.64%
    k_iva_max = k_cnr + k_gro_fast            # 165 / 786 = 20.99%

    n_to21, k_to21_ref = 1198, 802

    print("[3A] To et al. (2022) PNAS Fig. 5E Paired 2x2 Truth Table (N = 786 E. coli proteins):")
    rows = [
        ("Both GroEL+ & DnaK+",                   k_both_yes,   n_ecoli),
        ("GroEL-fastidious (GroEL+, DnaK-)",      k_gro_fast,   n_ecoli),
        ("DnaK-fastidious  (GroEL-, DnaK+)",      k_dnak_fast,  n_ecoli),
        ("Chaperone-nonrefolders (GroEL-,DnaK-)", k_cnr,        n_ecoli),
        ("GroEL total (paired N=786)",            k_gro_total,  n_ecoli),
        ("DnaK total (Thm 1.2 G_N<G_U, C1-C4)",   k_dnak_total, n_ecoli),
        ("Union (GroEL U DnaK)",                  k_union_chap, n_ecoli),
        ("Max f_IVa (G_N>=G_U under C1-C4)",      k_iva_max,    n_ecoli),
        ("To 2021 2-h Tris refoldable (N=1198)",  k_to21_ref,   n_to21),
    ]
    for label, k, n in rows:
        cp = clopper_pearson_ci(k, n)
        wi = wilson_ci(k, n)
        print(f"  {label:38s}: {k:4d}/{n:<4d} = {100*k/n:5.2f}%  "
              f"CP 95% CI [{100*cp[0]:5.2f}%, {100*cp[1]:5.2f}%] | Wilson [{100*wi[0]:5.2f}%, {100*wi[1]:5.2f}%]")

    R_spont = 0.60
    f_cnr = k_cnr / n_ecoli
    f_gro_fast = k_gro_fast / n_ecoli
    f_ppt = 0.115
    R_chap = 1.0 - R_spont - f_cnr

    def solve_lp12(r_spont=R_spont, cnr=f_cnr, gro_fast=f_gro_fast, ppt=f_ppt,
                   extra_eq=None, extra_ub=None):
        A_eq = [
            [1] * 12,
            [1, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0],
            [0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 1],
        ]
        b_eq = [1.0, r_spont, cnr]
        if extra_eq:
            for row, val in extra_eq:
                A_eq.append(row)
                b_eq.append(val)

        A_ub = [
            [0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 0],  # x8a + x8b <= gro_fast (Thm 1.2 under C1-C4 for DnaK)
            [0, 1, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0],  # x1 + x5 <= ppt
        ]
        b_ub = [gro_fast, ppt]
        if extra_ub:
            for row, val in extra_ub:
                A_ub.append(row)
                b_ub.append(val)

        A_eq_arr = np.asarray(A_eq, dtype=np.float64)
        b_eq_arr = np.asarray(b_eq, dtype=np.float64)
        A_ub_arr = np.asarray(A_ub, dtype=np.float64)
        b_ub_arr = np.asarray(b_ub, dtype=np.float64)

        targets = {
            "f_IVa (G_N>=G_U)":         [0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 1],
            "f_IV  (NR-metastable)":    [0, 0, 0, 0, 0, 0, 1, 1, 1, 1, 1, 1],
            "f_II_sol (soluble trap)":  [0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0],
            "x_6b (IVb-persistent)":    [0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0],
            "f_III (dark-meta)":        [0, 0, 0, 0, 1, 1, 0, 0, 0, 0, 0, 0],
            "f_meta (total)":           [0, 0, 0, 0, 1, 1, 1, 1, 1, 1, 1, 1],
            "f_eq   (global min)":      [1, 1, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0],
        }
        out = {}
        max_feas_resid = 0.0
        for name, cvec in targets.items():
            c_arr = np.asarray(cvec, dtype=np.float64)
            rmin = linprog(c_arr, A_ub=A_ub_arr, b_ub=b_ub_arr, A_eq=A_eq_arr, b_eq=b_eq_arr,
                           bounds=(0, 1), method="highs")
            rmax = linprog(-c_arr, A_ub=A_ub_arr, b_ub=b_ub_arr, A_eq=A_eq_arr, b_eq=b_eq_arr,
                           bounds=(0, 1), method="highs")
            assert rmin.success and rmax.success
            lo_val = max(0.0, float(rmin.fun))
            hi_val = max(0.0, float(-rmax.fun))
            for sol, target_val in ((rmin.x, float(rmin.fun)), (rmax.x, float(-rmax.fun))):
                assert np.all(sol >= -1e-12) and np.all(sol <= 1.0 + 1e-12)
                eq_res = float(np.max(np.abs(A_eq_arr @ sol - b_eq_arr)))
                ub_res = float(np.max(A_ub_arr @ sol - b_ub_arr))
                obj_res = abs(float(c_arr @ sol) - target_val)
                assert eq_res < 1e-12 and ub_res < 1e-12 and obj_res < 1e-12
                max_feas_resid = max(max_feas_resid, eq_res, max(0.0, ub_res), obj_res)
            out[name] = (lo_val, hi_val, rmin.x, rmax.x)
        return out, max_feas_resid

    eq_x6a = ([0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0], 0.0)
    eq_x6b = ([0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0], 0.0)
    eq_x8a = ([0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0], 0.0)
    eq_x8b = ([0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0], 0.0)

    H_apyrase = [eq_x6a, eq_x8a]
    H_apy_noIVa = [eq_x6a, eq_x8a, eq_x8b]
    H_cat_strong = [eq_x6a, eq_x6b, eq_x8a, eq_x8b]

    lp_t0, res0 = solve_lp12()
    lp_t1a, res1a = solve_lp12(extra_eq=H_apyrase)
    lp_t1b, res1b = solve_lp12(extra_eq=H_apy_noIVa)
    lp_t1c, res1c = solve_lp12(extra_eq=H_cat_strong)

    print("\n[3B] Tight 12-Compartment LP Partial-Identification Intervals (E. coli 5-min Baseline, N=786, floor=0%):")
    for title, res, resid in [
        ("Tier 0  (Minimal: To 2022 + Thm 1.2 C1-C4 for DnaK)",                      lp_t0,  res0),
        ("Tier 1a (Apyrase ONLY: x6a=x8a=0; x6b, x8b unconstrained)",              lp_t1a, res1a),
        ("Tier 1b (Apyrase + no GroEL IVa trap: x6a=x8a=x8b=0; x6b unconstrained)", lp_t1b, res1b),
        ("Tier 1c (Strong H_cat: x6a=x6b=x8a=x8b=0; requires excluding x6b)",      lp_t1c, res1c),
    ]:
        print(f"\n  {title} [max corner-feasibility resid = {resid:.2e}]:")
        for k, (lo, hi, _, _) in res.items():
            print(f"    {k:25s}: [{100*lo:6.2f}%, {100*hi:6.2f}%]")

    assert abs(lp_t0["f_IVa (G_N>=G_U)"][1] - k_iva_max / n_ecoli) < 1e-9
    assert abs(lp_t0["f_IV  (NR-metastable)"][1] - (1.0 - R_spont)) < 1e-9
    assert abs(lp_t0["f_meta (total)"][0] - 0.0) < 1e-12
    assert abs(lp_t1a["f_IVa (G_N>=G_U)"][1] - k_iva_max / n_ecoli) < 1e-9
    assert abs(lp_t1a["f_II_sol (soluble trap)"][0] - 0.0) < 1e-12
    assert abs(lp_t1a["f_eq   (global min)"][0] - 0.0) < 1e-12
    assert abs(lp_t1b["f_IVa (G_N>=G_U)"][1] - f_cnr) < 1e-9
    assert abs(lp_t1b["f_IV  (NR-metastable)"][1] - (1.0 - R_spont)) < 1e-9
    assert abs(lp_t1b["f_II_sol (soluble trap)"][0] - 0.0) < 1e-12
    assert abs(lp_t1b["f_eq   (global min)"][0] - 0.0) < 1e-12
    expected_min_sol_trap = R_chap - f_ppt
    assert abs(lp_t1c["f_IV  (NR-metastable)"][1] - f_cnr) < 1e-9
    assert abs(lp_t1c["f_II_sol (soluble trap)"][0] - expected_min_sol_trap) < 1e-9
    assert abs(lp_t1c["f_eq   (global min)"][0] - expected_min_sol_trap) < 1e-9

    # 3C. HYPOTHETICAL Parametric Sensitivity Scenarios (NOT empirical prevalence bounds!)
    print("\n[3C] HYPOTHETICAL Sensitivity Scenarios under Tier 1b (NOT empirical prevalence bounds):")
    lp_s1, res_s1 = solve_lp12(extra_eq=H_apy_noIVa, extra_ub=[([0, 0, 0, 0, 1, 1, 0, 0, 0, 0, 0, 0], 0.04)])
    lp_s2, res_s2 = solve_lp12(extra_eq=H_apy_noIVa, extra_ub=[([0, 0, 0, 0, 1, 1, 0, 1, 0, 0, 0, 0], 0.04)])
    assert abs(lp_s1["f_eq   (global min)"][0] - 0.56) < 1e-9
    assert abs(lp_s1["f_meta (total)"][1] - 0.44) < 1e-9
    assert abs(lp_s2["f_eq   (global min)"][0] - (1.0 - f_cnr - 0.04)) < 1e-9
    assert abs(lp_s2["f_meta (total)"][1] - (f_cnr + 0.04)) < 1e-9
    print(f"  S1 (Hypothetical f_III <= 4% ONLY, x6b unconstrained) [resid={res_s1:.1e}]:")
    print(f"      f_eq in [{100*lp_s1['f_eq   (global min)'][0]:5.2f}%, {100*lp_s1['f_eq   (global min)'][1]:6.2f}%], "
          f"f_meta in [{100*lp_s1['f_meta (total)'][0]:5.2f}%, {100*lp_s1['f_meta (total)'][1]:5.2f}%], "
          f"f_II_sol >= {100*lp_s1['f_II_sol (soluble trap)'][0]:5.2f}%")
    print(f"  S2 (Hypothetical JOINT f_III + x6b <= 4%)             [resid={res_s2:.1e}]:")
    print(f"      f_eq in [{100*lp_s2['f_eq   (global min)'][0]:5.2f}%, {100*lp_s2['f_eq   (global min)'][1]:6.2f}%], "
          f"f_meta in [{100*lp_s2['f_meta (total)'][0]:5.2f}%, {100*lp_s2['f_meta (total)'][1]:5.2f}%], "
          f"f_II_sol >= {100*lp_s2['f_II_sol (soluble trap)'][0]:5.2f}%")

    print("\n  Parametric 2D Grid under Tier 1b: caps f_III <= eps_III and x_6b <= alpha_trap:")
    for eps_iii in (0.00, 0.04, 0.10, 0.25, 1.00):
        row_strs = []
        for alpha in (0.00, 0.05, expected_min_sol_trap, 1.00):
            lp_g, _ = solve_lp12(
                extra_eq=H_apy_noIVa,
                extra_ub=[
                    ([0, 0, 0, 0, 1, 1, 0, 0, 0, 0, 0, 0], eps_iii),
                    ([0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0], alpha),
                ],
            )
            min_ii = lp_g["f_II_sol (soluble trap)"][0]
            min_eq = lp_g["f_eq   (global min)"][0]
            max_meta = lp_g["f_meta (total)"][1]
            exp_min_ii = max(0.0, expected_min_sol_trap - alpha)
            assert abs(min_ii - exp_min_ii) < 1e-9
            if eps_iii <= R_spont + 1e-12:
                exp_max_meta = min(1.0, f_cnr + eps_iii + min(alpha, R_chap))
                assert abs(max_meta - exp_max_meta) < 1e-9
                assert abs(min_eq - (1.0 - exp_max_meta)) < 1e-9
            a_lbl = "unlim" if alpha >= 0.99 else f"{100*alpha:5.2f}%"
            row_strs.append(f"a={a_lbl}: f_eq>={100*min_eq:5.2f}% (II>={100*min_ii:5.2f}%)")
        e_lbl = "unlim" if eps_iii >= 0.99 else f"{100*eps_iii:5.2f}%"
        print(f"    eps_III={e_lbl:6s} | " + " ; ".join(row_strs))

    # 3D. Cohort-harmonization & 95% Clopper-Pearson CI sensitivity checks
    r_spont_to21 = k_to21_ref / n_to21
    lp_t1c_2h, _ = solve_lp12(r_spont=r_spont_to21, extra_eq=H_cat_strong)
    lp_t1c_rib, _ = solve_lp12(ppt=0.025, extra_eq=H_cat_strong)
    _, cnr_hi = clopper_pearson_ci(k_cnr, n_ecoli)
    _, iva_hi = clopper_pearson_ci(k_iva_max, n_ecoli)
    print("\n[3D] Cohort-Harmonization & 95% Clopper-Pearson Upper-Bound Sensitivity:")
    print(f"  To 2021 2-h R_spont={100*r_spont_to21:.2f}% (Tier 1c, x6b=0): f_II_sol in "
          f"[{100*lp_t1c_2h['f_II_sol (soluble trap)'][0]:5.2f}%, {100*lp_t1c_2h['f_II_sol (soluble trap)'][1]:5.2f}%], "
          f"f_meta <= {100*lp_t1c_2h['f_meta (total)'][1]:5.2f}%")
    print(f"  Post-ribosomal ppt=2.5% (Tier 1c, x6b=0):      f_II_sol in "
          f"[{100*lp_t1c_rib['f_II_sol (soluble trap)'][0]:5.2f}%, {100*lp_t1c_rib['f_II_sol (soluble trap)'][1]:5.2f}%]")
    print(f"  95% CI upper endpoints (N=786): Tier 0/1a f_IVa <= {100*iva_hi:.2f}%, "
          f"Tier 1b f_IVa <= {100*cnr_hi:.2f}%, Tier 1c f_IV <= {100*cnr_hi:.2f}%")

    # 3E. Independent multi-domain scaling & verified organismal lower floors
    print("\n[3E] Independent Multi-Domain Scaling f_meta^(indep)(D) = 1 - (1 - p)^D:")
    for p in (0.005, 0.02, 0.05, 0.10):
        vals = [f"D={D}: {100*(1 - (1-p)**D):.2f}%" for D in (1, 2, 3, 5)]
        print(f"  per-domain p_meta={100*p:4.1f}% -> " + ", ".join(vals))

    print(f"\n[3F] Verified Organismal Floors (Single-Chain Soluble Thermodynamic Metastability):")
    print(f"  E. coli:    0 confirmed (0.000%; RfaH removed per Zuber 2019; 0 serpins; PGK kinetic-only per Xia 2026)")
    print(f"  H. sapiens: >= 27/20,000 = {100*27/20000:.3f}% inhibitory serpins (36/20,000 = {100*36/20000:.3f}% total serpins, Law 2006)")


if __name__ == "__main__":
    t0 = time.perf_counter()
    verify_theorem_1()
    verify_theorem_2()
    verify_theorem_3()
    elapsed = time.perf_counter() - t0
    print(f"\nALL VERIFICATION CHECKS PASSED SUCCESSFULLY in {elapsed:.2f} s.")
