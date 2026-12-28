#!/usr/bin/env python3
"""
Verification script for Physics Commons PC-000785:
"Prevalence of equilibrium versus metastable native protein states"

Reproduces every analytical identity, numerical bound, constructive boundary-
condition counterexample, critical length horizon, parameter sensitivity table,
co-translational window, binomial confidence interval (Clopper-Pearson & Wilson),
and tight partial-identification linear program (with explicit corner-feasibility
verification) reported in SOLUTION.md.

Dependencies: Python 3 standard library, numpy, scipy (no network access).
"""

import math
import time
import numpy as np
from scipy.linalg import expm
from scipy.optimize import brentq, linprog, minimize_scalar
from scipy.stats import beta as beta_dist, norm

# =============================================================================
# 1. Physical Constants & Published Reference Parameters
# =============================================================================
R_KCAL = 1.98720425864083e-3  # kcal / (mol * K)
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
    print("THEOREM 1: 3-STATE & N-STATE IDENTIFIABILITY, MATRIX-TREE & COUNTEREXAMPLES")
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

    # 1B. 3-state Matrix-Tree Unfoldase Identity & N-state Generalization + Transient Bound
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

    # All-time transient passive n-state bound: P_{U->N}(t) <= exp(dN)/(1+exp(dN))
    max_trans_viol = -np.inf
    for _ in range(1000):
        n = 5
        G = np.zeros(n)
        G[1:] = rng.uniform(-4.0, 4.0, size=n - 1)
        dN = -G[1]
        bound_t = math.exp(dN) / (1.0 + math.exp(dN))
        B = rng.uniform(0.0, 4.0, size=(n, n))
        B = 0.5 * (B + B.T)
        W = np.zeros((n, n))
        for i in range(n):
            for j in range(n):
                if i != j:
                    W[j, i] = math.exp(-B[i, j] + G[i])
        for i in range(n):
            W[i, i] = -np.sum(W[:, i]) + W[i, i]
        rate_scale = float(np.max(np.abs(np.diag(W))))
        eU = np.zeros(n)
        eU[0] = 1.0
        for t_s in (0.1 / rate_scale, 1.0 / rate_scale, 10.0 / rate_scale):
            pN = float((expm(W * t_s) @ eU)[1])
            max_trans_viol = max(max_trans_viol, pN - bound_t)

    print(f"[1B] 3-state Matrix-Tree identity max rel err (10,000 trials, kNM>0): {max_id_err:.3e}")
    print(f"     3-state unfoldase bound max rel violation:                       {max_rel_viol_3:.3e}")
    print(f"     n=6 general network unfoldase bound max rel viol (2,000 trials): {max_rel_viol_n:.3e}")
    print(f"     n=5 all-time passive transient bound max viol (1,000 trials):    {max_trans_viol:.3e}")
    print(f"     ATP unfoldase inverts P_N/P_M > 1 when G_M < G_N < G_U:          {n_inverted_NM} trials (max={max_ratio_NM:.2e})")
    assert max_id_err < 1e-13
    assert max_rel_viol_3 <= 1e-12
    assert max_rel_viol_n <= 1e-11
    assert max_trans_viol <= 1e-12
    assert n_inverted_NM > 0

    # 1C. Constructive Boundary-Condition Counterexamples (when C1 or C2 fails at G_N = +1 RT > G_U = 0)
    # Counterexample (C1): Active foldase / confinement cage accelerates U -> N
    W_cage = np.array([
        [-(1e-3 + 0.1 + 1e-3), 1e-3 * math.exp(1.0), 1e-3 * math.exp(-2.0)],
        [1e-3 + 0.1,          -1e-3 * math.exp(1.0), 0.0],
        [1e-3,                 0.0,                 -1e-3 * math.exp(-2.0)],
    ], dtype=np.float64)
    p_cage = solve_steady_state(W_cage)

    # Counterexample (C2): 4-state partial-unfolding ratchet M --(ATP)--> I -> N (I != U)
    G4 = np.array([0.0, 1.0, -3.0, 2.0])  # U=0, N=+1 (Regime IVa), M=-3, I=+2
    W_ratchet = np.zeros((4, 4), dtype=np.float64)
    for i, j, r_ij in [(0, 2, 10.0), (3, 1, 100.0), (0, 1, 1e-4), (3, 0, 1e-2), (2, 3, 1e-5)]:
        W_ratchet[j, i] += r_ij
        W_ratchet[i, j] += r_ij * math.exp(G4[j] - G4[i])
    W_ratchet[3, 2] += 10.0  # ATP-driven partial unfolding M -> I
    for i in range(4):
        W_ratchet[i, i] = -np.sum(W_ratchet[:, i]) + W_ratchet[i, i]
    p_ratchet = solve_steady_state(W_ratchet)
    print(f"[1C] Constructive Boundary Counterexamples at G_N = +1 RT > G_U = 0 (exp(dN)={math.exp(-1.0):.4f}):")
    print(f"     (C1 violated) 3-state active foldase/cage (U->N):   P_N^NESS={p_cage[1]:.4f} (>0.5), P_N/P_U={p_cage[1]/p_cage[0]:.2f}")
    print(f"     (C2 violated) 4-state partial-unfold ratchet M->I:  P_N^NESS={p_ratchet[1]:.4f} (>0.5), P_N/P_U={p_ratchet[1]/p_ratchet[0]:.1f}")
    assert p_cage[1] > 0.80 and p_ratchet[1] > 0.70

    # 1D. Biophysically anchored regime realizations (T = 298.15 K, t_obs = 7200 s = 2 h)
    t_obs = 7200.0
    print("\n[1D] Biophysically Anchored 4-Regime Realizations (t_obs = 2 h = 7,200 s):")

    # Regime I (small equilibrium domain, e.g. Tsuboyama natural domain: Delta_N = 4.0 kcal/mol)
    dN_I = 4.0 / RT_298
    kUN_I = (1.0 / TAU_0) * math.exp(-10.0 / RT_298)
    kNU_I = kUN_I * math.exp(-dN_I)
    pN_I = closed_form_3state_PN(t_obs, kUN_I, kNU_I, 1e-10, 1e-2)
    piN_I = math.exp(dN_I) / (1.0 + math.exp(dN_I))
    print(f"  Regime I   (Equilibrium fast):         pi_N={piN_I:.6f}, Y_spont(2h)={pN_I:.6f}")
    assert piN_I > 0.998 and pN_I > 0.998

    # Regime II (entanglement-trapped global minimum, Nissley 2022 / Jiang 2025)
    dN_II, dM_II = 10.0 / RT_298, 6.0 / RT_298
    kUN_II = (1.0 / TAU_0) * math.exp(-13.0 / RT_298)
    kNU_II = kUN_II * math.exp(-dN_II)
    kUM_II = (1.0 / TAU_0) * math.exp(-11.5 / RT_298)
    kMU_II = kUM_II * math.exp(-dM_II)
    piN_II = math.exp(dN_II) / (1.0 + math.exp(dN_II) + math.exp(dM_II))
    pN_II_spont = closed_form_3state_PN(t_obs, kUN_II, kNU_II, kUM_II, kMU_II)
    pN_II_chap = closed_form_3state_PN(t_obs, kUN_II, kNU_II + 1e-5, kUM_II, kMU_II + 0.05)
    W_II = build_rate_matrix(kUN_II, kNU_II, kUM_II, kMU_II)
    pN_II_post24 = (expm(W_II * 86400.0) @ np.array([0.0, pN_II_chap, 1.0 - pN_II_chap]))[1]
    print(f"  Regime II  (Entanglement trap):        pi_N={piN_II:.6f}, Y_spont(2h)={pN_II_spont:.4f}, "
          f"Y_chap(2h)={pN_II_chap:.6f}, post-ATP(24h)={pN_II_post24:.6f}")
    assert piN_II > 0.998 and pN_II_spont < 0.15 and pN_II_chap > 0.99 and pN_II_post24 > 0.99

    # Regime III (serpin-like hidden metastable state, anchored to a1-AT, Rao & Gosavi 2018)
    dN_III, dM_III = 11.0 / RT_298, 18.0 / RT_298
    kUN_III = (1.0 / TAU_0) * math.exp(-14.0 / RT_298)
    kNU_III = kUN_III * math.exp(-dN_III)
    kUM_III = (1.0 / TAU_0) * math.exp(-17.5 / RT_298)
    kMU_III = kUM_III * math.exp(-dM_III)
    piN_III = math.exp(dN_III) / (1.0 + math.exp(dN_III) + math.exp(dM_III))
    pN_III_refold = closed_form_3state_PN(t_obs, kUN_III, kNU_III, kUM_III, kMU_III)
    k_eq_III = (kUM_III / (kUN_III + kUM_III)) * kNU_III
    pN_III_bio = math.exp(-k_eq_III * t_obs)
    print(f"  Regime III (Serpin-like a1-AT):        pi_N={piN_III:.3e}, Y_spont(2h)={pN_III_refold:.6f}, "
          f"S_bio(2h)={pN_III_bio:.6f}")
    assert piN_III < 1e-4 and pN_III_refold > 0.99 and pN_III_bio > 0.99999

    # Regime IVa (alpha-lytic protease, Sohl et al. 1998 & Jaswal et al. 2002; Eyring at 4 C)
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

    # Regime IVb (Goloubinoff 2018 ATP-pumped metastable state, G_M < G_N < G_U)
    dN_IVb, dM_IVb = 6.0 / RT_298, 10.0 / RT_298
    kUN_IVb = (1.0 / TAU_0) * math.exp(-10.5 / RT_298)
    kNU_IVb = kUN_IVb * math.exp(-dN_IVb)
    kUM_IVb = (1.0 / TAU_0) * math.exp(-9.0 / RT_298)
    kMU_IVb = kUM_IVb * math.exp(-dM_IVb)
    piN_IVb = math.exp(dN_IVb) / (1.0 + math.exp(dN_IVb) + math.exp(dM_IVb))
    pN_IVb_spont = closed_form_3state_PN(t_obs, kUN_IVb, kNU_IVb, kUM_IVb, kMU_IVb)
    pN_IVb_chap = closed_form_3state_PN(t_obs, kUN_IVb, kNU_IVb + 1e-4, kUM_IVb, kMU_IVb + 0.5)
    k_eq_IVb = (kUM_IVb / (kUN_IVb + kUM_IVb)) * kNU_IVb
    pN_IVb_post2h = piN_IVb + (pN_IVb_chap - piN_IVb) * math.exp(-k_eq_IVb * t_obs)
    pN_IVb_post24h = piN_IVb + (pN_IVb_chap - piN_IVb) * math.exp(-k_eq_IVb * 86400.0)
    print(f"  Regime IVb (ATP-pumped metastable):    pi_N={piN_IVb:.3e}, Y_spont(2h)={pN_IVb_spont:.4f}, "
          f"Y_chap+ATP(2h)={pN_IVb_chap:.4f}, post-ATP(2h)={pN_IVb_post2h:.4f}, "
          f"post-ATP(24h)={pN_IVb_post24h:.4f} (tau_decay={1.0/k_eq_IVb:.0f} s)")
    assert piN_IVb < 2e-3 and pN_IVb_spont < 0.15 and pN_IVb_chap > 0.90 and pN_IVb_post24h < 0.01


# =============================================================================
# 3. Theorem 2 Verification
# =============================================================================
def verify_theorem_2():
    print("\n" + "=" * 78)
    print("THEOREM 2: NUCLEATION-HORIZON LENGTH BOUNDS, SENSITIVITY & CO-TRANSLATIONAL")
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

    # 2C. Critical Minimum Lengths for Regime IVa and Regime III
    print("\n[2C] Minimum-Length Horizons for Single-Domain Kinetic Metastability (T=298.15 K, tau_0=10 ns):")
    print("  (i) Regime IVa (G_N >= G_U, alphaLP-type; c_max=1.5):")
    for label, t_life in [
        ("10^3 s (~17 min, bacterial div.)",    1.0e3),
        ("7,200 s (2 h, LiP-MS window)",        7200.0),
        ("8.64e4 s (24 h, eukaryotic lifetime)", 86400.0),
        ("1.2 yr (alphaLP unfolding t1/2)",     1.2 * 365.25 * 86400.0),
    ]:
        B_trap = math.log(t_life / (TAU_0 * math.log(2.0)))
        L_crit_IVa = (B_trap / C_MAX) ** 1.5
        print(f"      {label:38s}: B_trap={B_trap:5.2f} RT ({B_trap*RT_298:5.2f} kcal/mol) -> L_crit^(IVa) = {L_crit_IVa:5.1f} aa")

    print("\n  (ii) Regime III (G_M < G_N < G_U, serpin-type; anchored to Tsuboyama 2023 natural small domains):")
    print("       Model-independent bound: tau_max = tau_0 * exp(c*L^(2/3)) * (1 + 2*exp(dN))")
    print("       Spherical-plane bound:   tau_max = tau_0 * exp(B_f(dN; c*L^(2/3))) * (1 + 2*exp(dN))")
    for c_val, c_label in [(C_MAX, "c_max=1.5 (ceiling)"), (C_MID, "c=1.0 (median)")]:
        for dN_kcal in (3.0, 4.75):
            dN_RT = dN_kcal / RT_298
            cols = []
            for t_name, t_life in [("2 h", 7200.0), ("24 h", 86400.0)]:
                target_Bf = math.log(t_life / (TAU_0 * (1.0 + 2.0 * math.exp(dN_RT))))
                L_indep = (max(0.0, target_Bf) / c_val) ** 1.5
                L_sph = brentq(lambda L: nucleation_barrier(c_val * (L ** (2.0 / 3.0)), dN_RT, psi_plane) - target_Bf,
                               10.0, 500.0)
                L_drp = brentq(lambda L: nucleation_barrier(c_val * (L ** (2.0 / 3.0)), dN_RT, psi_drop) - target_Bf,
                               10.0, 500.0)
                assert L_indep < L_sph and L_indep < L_drp
                cols.append(f"{t_name}: indep={L_indep:5.1f} aa, sph={L_sph:5.1f} aa, drop={L_drp:5.1f} aa")
            print(f"      {c_label:20s}, Delta_N={dN_kcal:4.2f} kcal/mol ({dN_RT:4.2f} RT) -> " + " | ".join(cols))

    # 2D. Sensitivity Analysis (tau_0, T = 25 C vs 37 C, Delta_N = 3.0 / 4.75 / 7.0 kcal/mol)
    print("\n[2D] Horizon Sensitivity to Prefactor tau_0, Temperature T, and Stability Delta_N (c_max=1.5):")
    for tau0 in (1e-9, 1e-8, 1e-7, 1e-6):
        L_iva_1e3 = (math.log(1e3 / (tau0 * math.log(2.0))) / C_MAX) ** 1.5
        L_iva_24h = (math.log(86400.0 / (tau0 * math.log(2.0))) / C_MAX) ** 1.5
        dN_475 = 4.75 / RT_298
        tgt = math.log(86400.0 / (tau0 * (1.0 + 2.0 * math.exp(dN_475))))
        L_iii_ind = (max(0.0, tgt) / C_MAX) ** 1.5
        L_iii_sph = brentq(lambda L: nucleation_barrier(C_MAX * (L ** (2.0 / 3.0)), dN_475, psi_plane) - tgt,
                           5.0, 500.0)
        print(f"  tau_0={tau0:7.1e} s (25 C) -> IVa(10^3 s)={L_iva_1e3:5.1f} aa, IVa(24 h)={L_iva_24h:5.1f} aa | "
              f"III(24 h, 4.75 kcal): indep={L_iii_ind:4.1f} aa, sph={L_iii_sph:4.1f} aa")
    # Temperature shift 25 C -> 37 C and high-stability stress test (7.0 kcal/mol) at tau_0 = 10 ns
    dN_37 = 4.75 / RT_310
    tgt_37 = math.log(86400.0 / (TAU_0 * (1.0 + 2.0 * math.exp(dN_37))))
    L_37_ind = (tgt_37 / C_MAX) ** 1.5
    L_37_sph = brentq(lambda L: nucleation_barrier(C_MAX * (L ** (2.0 / 3.0)), dN_37, psi_plane) - tgt_37, 5.0, 500.0)
    dN_70 = 7.0 / RT_298
    tgt_70 = math.log(86400.0 / (TAU_0 * (1.0 + 2.0 * math.exp(dN_70))))
    L_70_ind = (tgt_70 / C_MAX) ** 1.5
    L_70_sph = brentq(lambda L: nucleation_barrier(C_MAX * (L ** (2.0 / 3.0)), dN_70, psi_plane) - tgt_70, 5.0, 500.0)
    print(f"  T=37 C (310.15 K), tau_0=10 ns, Delta_N=4.75 kcal/mol ({dN_37:.2f} RT) -> III(24 h): indep={L_37_ind:4.1f} aa, sph={L_37_sph:4.1f} aa")
    print(f"  T=25 C (298.15 K), tau_0=10 ns, Delta_N=7.00 kcal/mol ({dN_70:.2f} RT) -> III(24 h): indep={L_70_ind:4.1f} aa, sph={L_70_sph:4.1f} aa")

    # 2E. Experimental Benchmarks Validation
    print("\n[2E] Canonical Experimental Benchmarks vs. Nucleation-Horizon Ceilings (T=298.15 K):")
    benchmarks = [
        ("Isolated RfaH CTD (alpha->beta)",   50,  "Cannot stay trapped isolated; fast -> beta"),
        ("Tsuboyama natural domains (max)",   72,  "331 natural 40-72 aa reversible two-state"),
        ("XCL1 (lymphotactin)",               93,  "Reversible equilibrium (~1 s switching)"),
        ("KaiB (cyanobacterial clock)",      100,  "Slow switch (min-hours; circadian)"),
        ("alpha-lytic protease (Regime IVa)", 198, "Metastable (t1/2_u=1.2 yr, t1/2_f=1800 yr)"),
        ("Mad2 (spindle checkpoint)",        205,  "Slow switch (hours, dG~1.24 kcal/mol)"),
        ("Subtilisin BPN' (propeptide)",     275,  "Prodomain-catalyzed kinetically trapped"),
        ("alpha1-antitrypsin (Regime III)",  394,  "Metastable (dG_N=11, dG_L>18 kcal/mol)"),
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
        print(f"  {name:35s} L={L:3d}: B_max={B_max_RT:5.1f} RT ({B_max_kcal:4.1f} kcal/mol), "
              f"max t1/2_IVa={t_half_IVa_max:.2e} s | {note}{extra}")

    # 2F. Co-Translational Folding Horizon: tau_0 * exp(c * L^(2/3)) = L / v_el
    print("\n[2F] Co-Translational Folding Horizon L_cotrans (tau_fold(L) = L / v_el):")
    for sp, vel in [
        ("E. coli (16 aa/s; range 12-21)",   16.0),
        ("S. cerevisiae (10 aa/s)",          10.0),
        ("H. sapiens (4.5 aa/s; range 3-6)",  4.5),
        ("Mouse ESC (5.6 aa/s; Ingolia 2011)", 5.6),
    ]:
        vals = []
        for c_val in (C_MIN, C_MID, C_MAX):
            L_star = brentq(lambda L: TAU_0 * math.exp(c_val * (L ** (2.0 / 3.0))) - L / vel, 5.0, 2000.0)
            vals.append(f"c={c_val:.1f}: {L_star:5.1f} aa ({L_star/vel:4.1f} s)")
        print(f"  {sp:36s} -> " + " | ".join(vals))


# =============================================================================
# 4. Theorem 3 Verification (Published N=786 2x2 Table, CIs & Tight LP)
# =============================================================================
def verify_theorem_3():
    print("\n" + "=" * 78)
    print("THEOREM 3: PUBLISHED N=786 2x2 TRUTH TABLE, BINOMIAL CIs & TIGHT LP BOUNDS")
    print("=" * 78)

    # Published paired GroEL vs DnaK 5-min cohort from To et al. (2022) PNAS 119(48):e2210536119
    # Fig. 5E: N = 786 proteins quantified with >=2 peptides in BOTH GroEL and DnaK conditions:
    # 105 chaperone-nonrefolders compared against the other 681 proteins (105 + 681 = 786);
    # 60 GroEL-fastidious, 37 DnaK-fastidious => 681 - 60 - 37 = 584 both GroEL+ and DnaK+.
    n_ecoli = 786
    k_both_yes = 584    # Refold with BOTH GroEL/ES and DnaK/J/E
    k_gro_fast = 60     # GroEL-fastidious (GroEL+, DnaK-)
    k_dnak_fast = 37    # DnaK-fastidious (GroEL-, DnaK+)
    k_cnr = 105         # Chaperone-nonrefolders (GroEL-, DnaK-)
    assert k_both_yes + k_gro_fast + k_dnak_fast + k_cnr == n_ecoli
    assert k_both_yes + k_gro_fast + k_dnak_fast == 681  # matches To 2022 "other 681 proteins"

    k_gro_total = k_both_yes + k_gro_fast     # 644 / 786 = 81.93% (85% in full N=998 GroEL cohort)
    k_dnak_total = k_both_yes + k_dnak_fast   # 621 / 786 = 79.01% (matches 79% in full N=901 DnaK cohort)
    k_union_chap = n_ecoli - k_cnr            # 681 / 786 = 86.64%
    k_iva_max = k_cnr + k_gro_fast            # 165 / 786 = 20.99% (max G_N >= G_U under C1-C3)

    # Rat hippocampus (Tarbox, Branch & Fried 2025 Sci. Adv., N = 2,429, 72% refoldable)
    n_rat = 2429
    k_rat_ref = round(0.72 * n_rat)  # 1749

    print("[3A] To et al. (2022) PNAS Fig. 5E Paired 2x2 Truth Table (N = 786 E. coli proteins):")
    rows = [
        ("Both GroEL+ & DnaK+",                   k_both_yes,   n_ecoli),
        ("GroEL-fastidious (GroEL+, DnaK-)",      k_gro_fast,   n_ecoli),
        ("DnaK-fastidious  (GroEL-, DnaK+)",      k_dnak_fast,  n_ecoli),
        ("Chaperone-nonrefolders (GroEL-,DnaK-)", k_cnr,        n_ecoli),
        ("GroEL total (paired N=786)",            k_gro_total,  n_ecoli),
        ("DnaK total (Thm 1.2 G_N<G_U, C1-C3)",   k_dnak_total, n_ecoli),
        ("Union (GroEL U DnaK)",                  k_union_chap, n_ecoli),
        ("Max f_IVa (G_N>=G_U under C1-C3)",      k_iva_max,    n_ecoli),
        ("Rat hippocampus (Tarbox 2025, N=2429)", k_rat_ref,    n_rat),
    ]
    for label, k, n in rows:
        cp = clopper_pearson_ci(k, n)
        wi = wilson_ci(k, n)
        print(f"  {label:38s}: {k:4d}/{n:<4d} = {100*k/n:5.2f}%  "
              f"CP 95% CI [{100*cp[0]:5.2f}%, {100*cp[1]:5.2f}%] | Wilson [{100*wi[0]:5.2f}%, {100*wi[1]:5.2f}%]")

    # 3B. 10-compartment Partial-Identification Linear Program (E. coli cyto-serum)
    # x = [x0:I_ref, x1:I_agg, x2:II_chap, x3:II_cnr, x4:III_ref, x5:III_agg,
    #      x6:IVb_chap, x7:IVb_cnr, x8:IVa_gro, x9:IVa_cnr]
    R_spont = 0.60            # To et al. 2022 5-min cyto-serum intrinsic refoldability (N=1,080)
    f_cnr = k_cnr / n_ecoli   # 105 / 786 = 13.3588%
    f_gro_fast = k_gro_fast / n_ecoli  # 60 / 786 = 7.6336%
    f_ppt = 0.115             # To et al. 2021 JACS lysate precipitation fraction
    f_floor_ecoli = 1.0 / 4300.0  # >= 1 verified metastable fold-switcher (RfaH) in ~4,300 E. coli genes

    def solve_lp_bounds(r_spont=R_spont, cnr=f_cnr, gro_fast=f_gro_fast, ppt=f_ppt,
                        extra_ub=None, extra_eq=None):
        A_eq = [
            [1, 1, 1, 1, 1, 1, 1, 1, 1, 1],  # sum(x) = 1
            [1, 0, 0, 0, 1, 0, 0, 0, 0, 0],  # spontaneous refolding = r_spont
            [0, 0, 0, 1, 0, 0, 0, 1, 0, 1],  # chaperone-nonrefolders = cnr
        ]
        b_eq = [1.0, r_spont, cnr]
        if extra_eq:
            for row, val in extra_eq:
                A_eq.append(row)
                b_eq.append(val)

        A_ub = [
            [0, 0, 0, 0, 0, 0, 0, 0, 1, 0],        # x8 <= gro_fast (Thm 1.2 under C1-C3)
            [0, 1, 0, 0, 0, 1, 0, 0, 0, 0],        # x1 + x5 <= ppt (To 2021 precipitation ceiling)
            [0, 0, 0, 0, -1, -1, -1, -1, -1, -1],  # f_meta >= 1/4300
        ]
        b_ub = [gro_fast, ppt, -f_floor_ecoli]
        if extra_ub:
            for row, val in extra_ub:
                A_ub.append(row)
                b_ub.append(val)

        A_eq_arr = np.asarray(A_eq, dtype=np.float64)
        b_eq_arr = np.asarray(b_eq, dtype=np.float64)
        A_ub_arr = np.asarray(A_ub, dtype=np.float64)
        b_ub_arr = np.asarray(b_ub, dtype=np.float64)

        targets = {
            "f_IVa (G_N>=G_U)":        [0, 0, 0, 0, 0, 0, 0, 0, 1, 1],
            "f_IV  (NR-metastable)":   [0, 0, 0, 0, 0, 0, 1, 1, 1, 1],
            "f_II_sol (soluble trap)": [0, 0, 1, 0, 0, 0, 0, 0, 0, 0],
            "f_III (dark-meta)":       [0, 0, 0, 0, 1, 1, 0, 0, 0, 0],
            "f_meta (total)":          [0, 0, 0, 0, 1, 1, 1, 1, 1, 1],
            "f_eq   (global min)":     [1, 1, 1, 1, 0, 0, 0, 0, 0, 0],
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
            # Explicitly verify tightness via feasible corner distributions x* in Delta_9
            for sol, target_val in ((rmin.x, float(rmin.fun)), (rmax.x, float(-rmax.fun))):
                assert np.all(sol >= -1e-12) and np.all(sol <= 1.0 + 1e-12)
                eq_res = float(np.max(np.abs(A_eq_arr @ sol - b_eq_arr)))
                ub_res = float(np.max(A_ub_arr @ sol - b_ub_arr))
                obj_res = abs(float(c_arr @ sol) - target_val)
                assert eq_res < 1e-12 and ub_res < 1e-12 and obj_res < 1e-12
                max_feas_resid = max(max_feas_resid, eq_res, max(0.0, ub_res), obj_res)
            out[name] = (float(rmin.fun), float(-rmax.fun), rmin.x, rmax.x)
        return out, max_feas_resid

    H_cat = [
        ([0, 0, 0, 0, 0, 0, 1, 0, 0, 0], 0.0),  # H_cat: no ATP-pumped Regime IVb
        ([0, 0, 0, 0, 0, 0, 0, 0, 1, 0], 0.0),  # H_cat: no GroEL-pumped Regime IVa
    ]
    lp_tier0, res0 = solve_lp_bounds()
    lp_tier1, res1 = solve_lp_bounds(extra_eq=H_cat)
    lp_tier2, res2 = solve_lp_bounds(
        extra_eq=H_cat,
        extra_ub=[([0, 0, 0, 0, 1, 1, 0, 0, 0, 0], 0.04)],  # conditional PDB fold-switching prior <= 4%
    )

    print("\n[3B] Tight LP Partial-Identification Intervals (Harmonized E. coli 5-min Baseline, N=786):")
    for title, res, resid in [
        ("Tier 0 (Minimal-Assumption: To 2022 + Thm 1.2 under C1-C3)", lp_tier0, res0),
        ("Tier 1 (Passive Annealing H_cat: post-ATP persistent)",      lp_tier1, res1),
        ("Tier 2 (H_cat + conditional fold-switching prior f_III<=4%)", lp_tier2, res2),
    ]:
        print(f"\n  {title} [max corner-feasibility resid = {resid:.2e}]:")
        for k, (lo, hi, _, _) in res.items():
            print(f"    {k:25s}: [{100*lo:6.2f}%, {100*hi:6.2f}%]")

    # Algebraic assertions on LP extreme points
    assert abs(lp_tier0["f_IVa (G_N>=G_U)"][1] - k_iva_max / n_ecoli) < 1e-9
    assert abs(lp_tier0["f_IV  (NR-metastable)"][1] - (1.0 - R_spont)) < 1e-9
    assert abs(lp_tier1["f_IV  (NR-metastable)"][1] - f_cnr) < 1e-9
    expected_min_sol_trap = (1.0 - R_spont - f_cnr) - f_ppt  # 0.266412 - 0.115 = 0.151412
    assert abs(lp_tier1["f_II_sol (soluble trap)"][0] - expected_min_sol_trap) < 1e-9
    assert abs(lp_tier1["f_eq   (global min)"][0] - expected_min_sol_trap) < 1e-9
    assert abs(lp_tier2["f_meta (total)"][1] - (f_cnr + 0.04)) < 1e-9
    assert abs(lp_tier2["f_eq   (global min)"][0] - (1.0 - f_cnr - 0.04)) < 1e-9

    # Cohort-harmonization & 95% CI sensitivity checks
    lp_t1_2h, _ = solve_lp_bounds(r_spont=0.67, extra_eq=H_cat)
    lp_t1_rib, _ = solve_lp_bounds(ppt=0.025, extra_eq=H_cat)
    _, cnr_hi = clopper_pearson_ci(k_cnr, n_ecoli)
    _, iva_hi = clopper_pearson_ci(k_iva_max, n_ecoli)
    print("\n[3C] LP Sensitivity (Cohort Harmonization & 95% Clopper-Pearson Upper Bounds):")
    print(f"  To 2021 2-h R_spont=67% (Tier 1):  f_II_sol in [{100*lp_t1_2h['f_II_sol (soluble trap)'][0]:5.2f}%, "
          f"{100*lp_t1_2h['f_II_sol (soluble trap)'][1]:5.2f}%], f_meta <= {100*lp_t1_2h['f_meta (total)'][1]:5.2f}%")
    print(f"  Ribosome-depleted ppt=2.5% (T1):   f_II_sol in [{100*lp_t1_rib['f_II_sol (soluble trap)'][0]:5.2f}%, "
          f"{100*lp_t1_rib['f_II_sol (soluble trap)'][1]:5.2f}%]")
    print(f"  95% CI upper endpoints (N=786):    Tier 0 f_IVa <= {100*iva_hi:.2f}%, Tier 1 f_IV <= {100*cnr_hi:.2f}%, "
          f"Tier 2 f_meta <= {100*(cnr_hi + 0.04):.2f}% (f_eq >= {100*(1.0 - cnr_hi - 0.04):.2f}%)")

    # 3D. Additive independent multi-domain scaling law
    print("\n[3D] Independent Multi-Domain Scaling f_meta^(indep)(D) = 1 - (1 - p)^D:")
    for p in (0.005, 0.02, 0.05, 0.10):
        vals = [f"D={D}: {100*(1 - (1-p)**D):.2f}%" for D in (1, 2, 3, 5)]
        print(f"  per-domain p_meta={100*p:4.1f}% -> " + ", ".join(vals))

    # 3E. Human serpin lower bound (Law et al. 2006 Genome Biol. 7(5):216: 36 total, 27 inhibitory)
    print(f"\n[3E] Human serpin floor (Law 2006): 36/20,000 = {100*36/20000:.3f}% total "
          f"(27/20,000 = {100*27/20000:.3f}% inhibitory)")


if __name__ == "__main__":
    t0 = time.perf_counter()
    verify_theorem_1()
    verify_theorem_2()
    verify_theorem_3()
    elapsed = time.perf_counter() - t0
    print(f"\nALL VERIFICATION CHECKS PASSED SUCCESSFULLY in {elapsed:.2f} s.")
