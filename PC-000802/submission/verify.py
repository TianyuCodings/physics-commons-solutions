#!/usr/bin/env python3
"""
Verification script for PC-000802 (Revision 1):
Role of ATP Binding and Hydrolysis in Hsp90 Client Maturation —
Nonequilibrium Markov-Network Reconciliation of Structural Tether-Severing,
Leakage-Capped Cycle Directionality, and External Energy Outsourcing.

Uses ONLY Python standard library and numpy. Deterministic RNG seeds.
Reproduces every quantitative number and asserts every theorem, scope check,
and literature comparison in SOLUTION.md and CHANGES.md.
"""

import time
import numpy as np


def build_Q(n, edges):
    """Construct CTMC generator matrix Q (off-diagonal rates >= 0, rows sum to 0)."""
    Q = np.zeros((n, n), dtype=float)
    for i, j, r in edges:
        if r < 0:
            raise ValueError(f"Negative rate {r} on edge ({i},{j})")
        Q[i, j] += r
    for i in range(n):
        Q[i, i] = -np.sum(Q[i, :])
    return Q


def steady_state(Q):
    """Robustly solve Q^T pi = 0, sum(pi) = 1 via row-equilibrated SVD + LU polish."""
    n = Q.shape[0]
    A = Q.T.copy()
    row_norms = np.max(np.abs(A), axis=1)
    row_norms[row_norms == 0.0] = 1.0
    A_sc = A / row_norms[:, None]
    _, _, vt = np.linalg.svd(A_sc)
    pi = vt[-1, :]
    if np.sum(pi) < 0.0:
        pi = -pi
    pi = pi / np.sum(pi)
    idx = int(np.argmax(pi))
    B = A_sc.copy()
    B[idx, :] = 1.0
    rhs = np.zeros(n)
    rhs[idx] = 1.0
    try:
        pi2 = np.linalg.solve(B, rhs)
        if np.all(pi2 >= -1e-13) and np.linalg.norm(A_sc @ pi2) <= np.linalg.norm(A_sc @ pi):
            pi = np.maximum(pi2, 0.0)
            pi /= np.sum(pi)
    except np.linalg.LinAlgError:
        pass
    pi = np.maximum(pi, 0.0)
    return pi / np.sum(pi)


def Phi(Gamma, dmu):
    """Leakage-capped effective affinity function Phi(Gamma; dmu) in k_B T."""
    return np.log((1.0 + Gamma) / (1.0 + Gamma * np.exp(-dmu)))


# ============================================================================
# SECTION 1: THEOREM 1A — GRAND-CANONICAL EQUILIBRIUM CLOSURE (PURE EXCHANGE)
# ============================================================================
def verify_theorem_1A():
    print("=" * 76)
    print("SECTION 1: THEOREM 1A — EQUILIBRIUM CLOSURE OF PURE NUCLEOTIDE EXCHANGE")
    print("=" * 76)

    # Published open-state nucleotide affinities & physiological ATP/ADP = 10:
    # - Human Hsp90 (Scheibel et al. 1997): Kd_ATP ~ 400 uM, Kd_ADP ~ 10 uM
    # - Yeast Hsp82 (Prodromou 1997; Obermann 1998): Km_ATP = 172 uM, Kd_ATP/Kd_ADP ~ 3
    ratio_ATP_ADP = 10.0
    rho_human = ratio_ATP_ADP * (10.0 / 400.0)   # 0.25
    rho_yeast = ratio_ATP_ADP * (1.0 / 3.0)      # 3.3333...
    print(f"Published open-state equilibrium [O_T]/[O_D] at [ATP]/[ADP]={ratio_ATP_ADP:.0f}:")
    print(f"  Human Hsp90 (Kd_ATP=400 uM, Kd_ADP=10 uM, Scheibel 1997):        rho_T/D = {rho_human:.4f}")
    print(f"  Yeast Hsp82 (Kd_ATP/Kd_ADP ~ 3, Km_ATP=172 uM, Obermann 1998):   rho_T/D = {rho_yeast:.4f}")

    # Test 1: 12-state (4 conformational states x 3 nucleotide states {apo, ATP, ADP})
    # pure-exchange prism with k_hyd = 0, arbitrary strong tether (dG_tether = 6 kBT),
    # and extreme [ATP]/[ADP] ratios (10 and 1e6).
    max_A_obs = 0.0
    max_J_conf = 0.0
    rng = np.random.default_rng(101)
    for ratio_conc in [10.0, 1e6]:
        rho_T = ratio_conc * 0.5   # [ATP]/Kd_O^T
        rho_D = 1.0                # [ADP]/Kd_O^D
        Om = np.zeros(12)
        Om[0:4] = [0.0, 1.0, 3.0, 4.0]
        Om[4:8] = [0.0, 0.5, -1.5, -3.0] - np.log(rho_T)
        Om[8:12] = [0.0, 1.2, 2.5, 3.5] - np.log(rho_D)
        edges = []
        for layer in range(3):
            off = 4 * layer
            for (i, j) in [(0, 1), (1, 2), (2, 3), (3, 0)]:
                k_fwd = 10.0 ** rng.uniform(-1.0, 1.0)
                k_rev = k_fwd * np.exp(Om[off + j] - Om[off + i])
                edges += [(off + i, off + j, k_fwd), (off + j, off + i, k_rev)]
        for s in range(4):
            for layer_nuc in [1, 2]:
                u = s
                v = 4 * layer_nuc + s
                k_on = 10.0 ** rng.uniform(-1.0, 1.5)
                k_off = k_on * np.exp(Om[v] - Om[u])
                edges += [(u, v, k_on), (v, u, k_off)]
        Q = build_Q(12, edges)
        pi = steady_state(Q)
        pi_eq = np.exp(-(Om - np.min(Om)))
        pi_eq /= np.sum(pi_eq)
        assert np.max(np.abs(pi - pi_eq)) < 1e-13, "Failed grand-canonical equilibrium!"
        N = np.zeros((4, 4))
        for i in range(4):
            for j in range(4):
                if i != j:
                    N[i, j] = sum(pi[4 * L + i] * Q[4 * L + i, 4 * L + j] for L in range(3))
        A_obs = np.log((N[0, 1] * N[1, 2] * N[2, 3] * N[3, 0]) /
                       (N[1, 0] * N[2, 1] * N[3, 2] * N[0, 3]))
        J_conf = N[0, 1] - N[1, 0]
        max_A_obs = max(max_A_obs, abs(A_obs))
        max_J_conf = max(max_J_conf, abs(J_conf))

    # Test 2: 10-state Hsp90-client network with k_hyd = 0, extreme client asymmetry
    dG_UM = 3.0
    Om_c = np.array([0.0, dG_UM, -3.5, 4.0, -8.5, -2.0, -0.5, 5.5, -1.0, 6.0])
    edges_c = []
    pairs = [(0, 1), (0, 2), (1, 3), (0, 8), (1, 9), (2, 4), (3, 5), (8, 6), (9, 7),
             (2, 3), (4, 5), (6, 7), (8, 9), (2, 8), (3, 9)]
    for u, v in pairs:
        kf = 10.0 ** rng.uniform(-1.0, 1.0)
        edges_c += [(u, v, kf), (v, u, kf * np.exp(Om_c[v] - Om_c[u]))]
    pi_c = steady_state(build_Q(10, edges_c))
    E_nohyd = (pi_c[1] / pi_c[0]) / np.exp(-dG_UM)
    err_E = abs(E_nohyd - 1.0)

    print(f"Pure nucleotide exchange (k_hyd=0, up to [ATP]/[ADP]=1e6):")
    print(f"  12-state prism: max |Delta G_obs| = {max_A_obs:.2e} kBT, max |J_conf| = {max_J_conf:.2e}")
    print(f"  10-state client network: E = {E_nohyd:.14f} (|E - 1| = {err_E:.2e})")
    assert max_A_obs < 1e-12
    assert max_J_conf < 1e-13
    assert err_E < 1e-12
    print("  [PASS] Theorem 1A verified to machine precision.\n")


# ============================================================================
# SECTION 2: THEOREM 1B — SABATIER GOLDILOCKS CLAMP-STABILITY WINDOW
# ============================================================================
def sabatier_turnover(
    dG_tot, k_hyd=0.0, theta=0.5,
    k_cl0=0.2, k_op0=20.0, k_fC=5.0, k_uC=0.5, k_off_M=20.0, k_op_D=20.0
):
    """Exact steady-state catalytic maturation rate v(dG_tot, k_hyd) in min^-1."""
    k_cl = k_cl0 * np.exp(theta * dG_tot)
    k_op_T = k_op0 * np.exp(-(1.0 - theta) * dG_tot)
    # 5-state CTMC: 0=O_T U, 1=C_T U, 2=C_T M, 3=O_T M, 4=C_D M
    edges = [
        (0, 1, k_cl), (1, 0, k_op_T),
        (1, 2, k_fC), (2, 1, k_uC),
        (2, 3, k_op_T), (3, 2, k_cl),
        (3, 0, k_off_M),
        (2, 4, k_hyd),
        (4, 0, k_op_D),
    ]
    pi = steady_state(build_Q(5, edges))
    v_ctmc = pi[3] * k_off_M + pi[4] * k_op_D

    k_exit_nohyd = k_op_T * k_off_M / (k_off_M + k_cl)
    k_exit_tot = k_exit_nohyd + k_hyd
    tau_0 = (1.0 / k_cl) * (1.0 + (k_op_T / k_fC) * (1.0 + k_uC / k_exit_tot))
    tau_1 = (1.0 / k_fC) * (1.0 + k_uC / k_exit_tot)
    tau_2 = 1.0 / k_exit_tot
    tau_3 = (k_op_T / (k_off_M + k_cl)) / k_exit_tot
    tau_4 = (k_hyd / k_op_D) / k_exit_tot
    v_ana = 1.0 / (tau_0 + tau_1 + tau_2 + tau_3 + tau_4)
    return v_ctmc, v_ana, k_cl, k_op_T


def verify_theorem_1B():
    print("=" * 76)
    print("SECTION 2: THEOREM 1B — SABATIER GOLDILOCKS CLAMP-STABILITY WINDOW")
    print("=" * 76)

    dGs = np.linspace(0.0, 16.0, 1601)
    max_err = 0.0
    # Published yeast Hsp82 ATPase benchmarks (Vollmar 2024: basal 1.3,
    # full Aha1+Cdc37+Sba1+Ste11 2.6 min^-1; Lorenz 2014: GR-inhibited 0.2 min^-1; E33A: 0.0 min^-1)
    results = {}
    for k_hyd in [0.0, 0.2, 1.3, 2.6]:
        vs = np.zeros_like(dGs)
        for i, dG in enumerate(dGs):
            vc, va, _, _ = sabatier_turnover(dG, k_hyd=k_hyd)
            if i % 50 == 0:
                max_err = max(max_err, abs(vc - va))
            vs[i] = va
        idx_pk = int(np.argmax(vs))
        v_inf = 0.0 if k_hyd == 0.0 else 1.0 / ((1.0 / 5.0) * (1.0 + 0.5 / k_hyd) + 1.0 / k_hyd + 1.0 / 20.0)
        results[k_hyd] = (vs, dGs[idx_pk], vs[idx_pk], v_inf)
        print(f"k_hyd={k_hyd:4.1f} min^-1 | v(0)={vs[0]:.4f} | peak v={vs[idx_pk]:.4f} at dG*={dGs[idx_pk]:5.2f} kBT | v_inf={v_inf:.4f} min^-1")

    assert max_err < 1e-14, f"Sabatier CTMC mismatch: {max_err}"
    print(f"Max |v_CTMC - v_analytical| = {max_err:.2e}")

    # Goldilocks viability window at threshold k_min = 0.25 min^-1
    k_min = 0.25
    w_e33a = dGs[results[0.0][0] >= k_min]
    w_wt13 = dGs[results[1.3][0] >= k_min]
    w_wt26 = dGs[results[2.6][0] >= k_min]
    print(f"Viability window (v >= {k_min:.2f} min^-1):")
    print(f"  E33A (k_hyd=0.0):       [{w_e33a[0]:.2f}, {w_e33a[-1]:.2f}] kBT (width = {w_e33a[-1]-w_e33a[0]:.2f} kBT; BOUNDED!)")
    print(f"  WT basal (k_hyd=1.3):   [{w_wt13[0]:.2f}, +inf) kBT (v_inf = {results[1.3][3]:.4f} min^-1)")
    print(f"  WT full  (k_hyd=2.6):   [{w_wt26[0]:.2f}, +inf) kBT (v_inf = {results[2.6][3]:.4f} min^-1)")

    # Explicit mutant benchmark points (at dG_tether = 5.0 kBT baseline yeast Hsp82: k_cl = 2.44 min^-1,
    # O(1) min^-1 rate-limiting closing timescale per Hessling 2009 / Schulze 2016)
    v_wt_base = sabatier_turnover(5.0, k_hyd=1.3)[1]
    v_e33a_base = sabatier_turnover(5.0, k_hyd=0.0)[1]
    v_r380a = sabatier_turnover(0.0, k_hyd=0.0)[1]
    v_e33a_p23 = sabatier_turnover(5.0 + 4.5, k_hyd=0.0)[1]
    v_wt_p23 = sabatier_turnover(5.0 + 4.5, k_hyd=1.3)[1]
    v_e33a_supp = sabatier_turnover(5.0 + 4.5 - 3.5, k_hyd=0.0)[1]
    print("Benchmark mutant turnover rates (min^-1):")
    print(f"  D79N / R380A (dG=0.0, k_hyd=0):              v = {v_r380a:.4f} (lethal: under-clamped)")
    print(f"  E33A basal (dG=5.0, k_hyd=0):                v = {v_e33a_base:.4f} (viable at 30C!)")
    print(f"  WT basal (dG=5.0, k_hyd=1.3):                v = {v_wt_base:.4f}")
    print(f"  E33A + p23/stringent (dG=9.5, k_hyd=0):      v = {v_e33a_p23:.4f} (stalled: over-clamped!)")
    print(f"  WT   + p23/stringent (dG=9.5, k_hyd=1.3):    v = {v_wt_p23:.4f} (hydrolysis breaks stall!)")
    print(f"  E33A + suppressor on stringent (dG=6.0, 0):  v = {v_e33a_supp:.4f} (restored into window!)")
    assert v_r380a < k_min and v_e33a_base > k_min and v_e33a_p23 < k_min and v_wt_p23 > k_min and v_e33a_supp > k_min
    print("  [PASS] Theorem 1B verified.\n")


# ============================================================================
# SECTION 3: THEOREM 2 — 8-STATE smFRET PRISM, SCOPE CAVEATS & BENCHMARKS
# ============================================================================
def solve_8state_prism(
    dmu, rho_TD, dG_tether,
    k01_T, k10_T, k12_T, k21_T, k23_T, k32_T, k30_T,
    k01_D, k10_D, k12_D, k23_D, k32_D, k30_D,
    k_hyd, k_ex0, k_ex1=0.0, k_hyd2=0.0
):
    """Solve 8-state mechanochemical prism:
    States 0..3 = ATP-bound (0_T..3_T), states 4..7 = ADP/apo (0_D..3_D).
    Supports exchange at state 0 (k_ex0) and optionally state 1 (k_ex1),
    and hydrolysis at closed state 3 (k_hyd) and/or closed state 2 (k_hyd2).
    """
    k03_T = (k01_T * k12_T * k23_T * k30_T) / (k10_T * k21_T * k32_T)
    G_T = np.array([
        0.0,
        -np.log(k01_T / k10_T),
        -np.log((k01_T * k12_T) / (k10_T * k21_T)),
        -np.log((k01_T * k12_T * k23_T) / (k10_T * k21_T * k32_T)),
    ])
    G_D = np.zeros(4)
    G_D[0] = np.log(rho_TD)
    G_D[1] = G_D[0] - np.log(k01_D / k10_D)
    G_D[3] = G_D[0] + (G_T[3] - G_T[0]) + dG_tether
    G_D[2] = G_D[3] + np.log(k23_D / k32_D)
    k21_D = k12_D * np.exp(G_D[2] - G_D[1])
    k03_D = k30_D * np.exp(-(G_D[3] - G_D[0]))
    k_syn3 = k_hyd * np.exp(-(G_T[3] - G_D[3] + dmu))
    k_syn2 = k_hyd2 * np.exp(-(G_T[2] - G_D[2] + dmu))

    edges = [
        (0, 1, k01_T), (1, 0, k10_T),
        (1, 2, k12_T), (2, 1, k21_T),
        (2, 3, k23_T), (3, 2, k32_T),
        (3, 0, k30_T), (0, 3, k03_T),
        (4, 5, k01_D), (5, 4, k10_D),
        (5, 6, k12_D), (6, 5, k21_D),
        (6, 7, k23_D), (7, 6, k32_D),
        (7, 4, k30_D), (4, 7, k03_D),
        (4, 0, k_ex0), (0, 4, k_ex0 / rho_TD),
    ]
    if k_hyd > 0.0:
        edges += [(3, 7, k_hyd), (7, 3, k_syn3)]
    if k_hyd2 > 0.0:
        edges += [(2, 6, k_hyd2), (6, 2, k_syn2)]
    if k_ex1 > 0.0:
        edges += [(5, 1, k_ex1), (1, 5, k_ex1 * np.exp(G_T[1] - G_D[1]))]

    Q = build_Q(8, edges)
    pi = steady_state(Q)
    N = np.zeros((4, 4))
    for i in range(4):
        for j in range(4):
            if i != j:
                N[i, j] = pi[i] * Q[i, j] + pi[i + 4] * Q[i + 4, j + 4]
    A_obs = np.log((N[0, 1] * N[1, 2] * N[2, 3] * N[3, 0]) /
                   (N[1, 0] * N[2, 1] * N[3, 2] * N[0, 3]))
    J_conf = N[0, 1] - N[1, 0]
    J_hyd3 = pi[3] * k_hyd - pi[7] * k_syn3
    J_hyd2 = pi[2] * k_hyd2 - pi[6] * k_syn2
    J_hyd = J_hyd3 + J_hyd2

    # State-3-only Kirchhoff conductances (branches A = 0-1-2-3, B = 3-0):
    G_A_T = 1.0 / (1.0 / (np.exp(-G_T[0]) * k01_T) + 1.0 / (np.exp(-G_T[1]) * k12_T) + 1.0 / (np.exp(-G_T[2]) * k23_T))
    G_B_T = np.exp(-G_T[3]) * k30_T
    G_A_D = 1.0 / (1.0 / (np.exp(-G_D[0]) * k01_D) + 1.0 / (np.exp(-G_D[1]) * k12_D) + 1.0 / (np.exp(-G_D[2]) * k23_D))
    G_B_D = np.exp(-G_D[3]) * k30_D
    eta_ana = G_A_T / (G_A_T + G_B_T) - G_A_D / (G_A_D + G_B_D)

    # State-2-only Kirchhoff conductances (branches A' = 0-1-2, B' = 2-3-0):
    G_Ap_T = 1.0 / (1.0 / (np.exp(-G_T[0]) * k01_T) + 1.0 / (np.exp(-G_T[1]) * k12_T))
    G_Bp_T = 1.0 / (1.0 / (np.exp(-G_T[2]) * k23_T) + 1.0 / (np.exp(-G_T[3]) * k30_T))
    G_Ap_D = 1.0 / (1.0 / (np.exp(-G_D[0]) * k01_D) + 1.0 / (np.exp(-G_D[1]) * k12_D))
    G_Bp_D = 1.0 / (1.0 / (np.exp(-G_D[2]) * k23_D) + 1.0 / (np.exp(-G_D[3]) * k30_D))
    eta2_ana = G_Ap_T / (G_Ap_T + G_Bp_T) - G_Ap_D / (G_Ap_D + G_Bp_D)

    # Single-edge state-3-only forward/reverse bounds (using k_hyd + k_hyd2 for comparison):
    k_hyd_tot = k_hyd + k_hyd2
    B_fwd = np.log(min(np.exp(dmu), 1.0 + (k_hyd_tot / k30_T) * (1.0 - np.exp(-dmu))))
    B_rev = Phi(G_B_T / G_B_D, dmu)
    return dict(
        Q=Q, pi=pi, N=N, A_obs=A_obs, J_conf=J_conf, J_hyd=J_hyd,
        eta_ana=eta_ana, eta2_ana=eta2_ana, B_fwd=B_fwd, B_rev=B_rev,
        p_AT=G_A_T / (G_A_T + G_B_T), p_AD=G_A_D / (G_A_D + G_B_D),
        p_Ap_T=G_Ap_T / (G_Ap_T + G_Bp_T), p_Ap_D=G_Ap_D / (G_Ap_D + G_Bp_D),
    )


def exact_cycle_ratio_8state(Q):
    """Exact non-Markovian macrostate cycle-completion affinity ln(P_cw / P_ccw)
    via the exact 2-state renewal chain on {0_T, 0_D} at winding hits w = +-4."""
    er = -np.diag(Q)
    P = Q.copy()
    np.fill_diagonal(P, 0.0)
    P /= er[:, None]
    idx = lambda s, w: (w + 3) * 8 + s
    A = np.eye(56)
    B_rhs = np.zeros((56, 4))
    for w in range(-3, 4):
        for s in range(8):
            row = idx(s, w)
            for sp in range(8):
                p = P[s, sp]
                if p == 0.0:
                    continue
                d = (sp % 4 - s % 4) % 4
                dw = 1 if d == 1 else (-1 if d == 3 else 0)
                wn = w + dw
                if wn == 4:
                    B_rhs[row, 0 if sp == 0 else 1] += p
                elif wn == -4:
                    B_rhs[row, 2 if sp == 0 else 3] += p
                else:
                    A[row, idx(sp, wn)] -= p
    H = np.linalg.solve(A, B_rhs)
    r0T, r0D = idx(0, 0), idx(4, 0)
    M01 = H[r0T, 1] + H[r0T, 3]
    M10 = H[r0D, 0] + H[r0D, 2]
    nu0 = M10 / (M01 + M10)
    nu1 = M01 / (M01 + M10)
    p_cw = nu0 * (H[r0T, 0] + H[r0T, 1]) + nu1 * (H[r0D, 0] + H[r0D, 1])
    return float(np.log(p_cw / (1.0 - p_cw)))


def verify_theorem_2():
    print("=" * 76)
    print("SECTION 3: THEOREM 2 — 8-STATE smFRET PRISM, SCOPE CAVEATS & INVERSION")
    print("=" * 76)

    # Part A: Conditional lower bounds under localized state-0 exchange AND state-3-only hydrolysis
    dmu_phys = 20.0
    print(f"Conditional lower bounds under state-0-only exchange & state-3-only hydrolysis (dmu = {dmu_phys:.0f} kBT):")
    for label, dG_meas in [
        ("Vollmar 2024 noise floor threshold (|Delta G_obs| = 1.0 kBT)", 1.0),
        ("Vollmar 2024 Ste11+Cdc37+Aha1+Sba1+ATP (|Delta G_obs| = 2.1 kBT)", 2.1),
        ("Ratzke 2014 Hsp90+p23+ATP (|Delta G_obs| > 3.0 kBT)", 3.0),
    ]:
        Gamma_min = (np.exp(dG_meas) - 1.0) / (1.0 - np.exp(-dmu_phys))
        phi_min = Gamma_min / (1.0 + Gamma_min)
        frac_dmu = dG_meas / dmu_phys
        G_15 = (np.exp(dG_meas) - 1.0) / (1.0 - np.exp(-15.0))
        G_25 = (np.exp(dG_meas) - 1.0) / (1.0 - np.exp(-25.0))
        rel_shift = abs(G_15 - G_25) / Gamma_min
        assert rel_shift < 1e-5
        print(f"  {label}:")
        print(f"    Gamma_sev > {Gamma_min:7.3f} | phi_hyd > {100*phi_min:6.2f}% | |Delta G_obs|/dmu = {100*frac_dmu:5.2f}% "
              f"(dmu in [15,25]: {100*dG_meas/25.0:5.2f}%-{100*dG_meas/15.0:5.2f}%, rel shift in Gamma_sev = {rel_shift:.2e})")

    # Explicit twofold-increase threshold-crossing check (addressing Reviewer Request #1):
    # A shift of <= ln 2 = 0.6931 kBT in B_fwd does NOT prevent crossing 1.0 kBT!
    B_G1 = np.log(1.0 + 1.0 * (1.0 - np.exp(-dmu_phys)))
    B_G2 = np.log(1.0 + 2.0 * (1.0 - np.exp(-dmu_phys)))
    r_kh04 = solve_8state_prism(
        dmu=20.0, rho_TD=3.33, dG_tether=5.5,
        k01_T=9.0, k10_T=2.5, k12_T=11.0, k21_T=1.2, k23_T=11.0, k32_T=1.2, k30_T=0.22,
        k01_D=6.0, k10_D=3.0, k12_D=0.05, k23_D=0.4, k32_D=0.25, k30_D=30.0,
        k_hyd=0.4, k_ex0=120.0
    )
    r_kh08 = solve_8state_prism(
        dmu=20.0, rho_TD=3.33, dG_tether=5.5,
        k01_T=9.0, k10_T=2.5, k12_T=11.0, k21_T=1.2, k23_T=11.0, k32_T=1.2, k30_T=0.22,
        k01_D=6.0, k10_D=3.0, k12_D=0.05, k23_D=0.4, k32_D=0.25, k30_D=30.0,
        k_hyd=0.8, k_ex0=120.0
    )
    print(f"Twofold-increase 1.0 kBT crossing check (max shift in B_fwd <= ln 2 = {np.log(2.0):.4f} kBT):")
    print(f"  Upper bound B_fwd: Gamma_sev 1.0 -> 2.0 lifts B_fwd from {B_G1:.4f} to {B_G2:.4f} kBT (crosses 1.0 kBT)")
    print(f"  Full-complex benchmark: k_hyd 0.4 -> 0.8 min^-1 lifts A_obs from {r_kh04['A_obs']:.4f} to {r_kh08['A_obs']:.4f} kBT (crosses 1.0 kBT)")
    assert B_G1 < 1.0 < B_G2
    assert r_kh04["A_obs"] < 1.0 < r_kh08["A_obs"]

    # Part B: Monte Carlo verification over 10,000 random localized-exchange, state-3-only prisms
    rng = np.random.default_rng(202604)
    tested = 0
    tested_nm = 0
    viol_fwd = viol_rev = viol_dmu = viol_ep = viol_stoich = viol_nm_bfwd = 0
    max_eta_err = 0.0
    max_nm_minus_bfwd = -1e9
    for _ in range(10000):
        dmu = rng.uniform(0.5, 16.0)
        rho_TD = 10.0 ** rng.uniform(-1.5, 1.5)
        dG_tether = rng.uniform(-3.0, 7.0)
        ks = 10.0 ** rng.uniform(-1.5, 1.5, 13)
        k_hyd = 10.0 ** rng.uniform(-1.5, 1.5)
        k_ex0 = 10.0 ** rng.uniform(-1.0, 2.0)
        k01_T, k10_T, k12_T, k21_T, k23_T, k32_T, k30_T, k01_D, k10_D, k12_D, k23_D, k32_D, k30_D = ks
        k03_T = (k01_T * k12_T * k23_T * k30_T) / (k10_T * k21_T * k32_T)
        if k03_T > 1e7 or k03_T < 1e-7:
            continue
        res = solve_8state_prism(dmu, rho_TD, dG_tether, *ks, k_hyd, k_ex0, k_ex1=0.0, k_hyd2=0.0)
        if np.linalg.norm(res["Q"].T @ res["pi"]) > 1e-10 or res["J_hyd"] < 1e-9:
            continue
        tested += 1
        if res["J_hyd"] >= 1e-5:
            max_eta_err = max(max_eta_err, abs(res["J_conf"] / res["J_hyd"] - res["eta_ana"]))
        if res["A_obs"] > res["B_fwd"] + 1e-9:
            viol_fwd += 1
        if -res["A_obs"] > res["B_rev"] + 1e-9:
            viol_rev += 1
        if abs(res["A_obs"]) > dmu + 1e-9:
            viol_dmu += 1
        if res["J_conf"] * res["A_obs"] > res["J_hyd"] * dmu + 1e-9:
            viol_ep += 1
        if abs(res["J_conf"]) > res["J_hyd"] * (1.0 + 1e-8):
            viol_stoich += 1
        if tested_nm < 1000 and res["J_hyd"] >= 1e-8 and dmu <= 14.0:
            try:
                A_cyc = exact_cycle_ratio_8state(res["Q"])
                if np.isfinite(A_cyc):
                    tested_nm += 1
                    max_nm_minus_bfwd = max(max_nm_minus_bfwd, A_cyc - res["B_fwd"])
                    if A_cyc > res["B_fwd"] + 1e-7:
                        viol_nm_bfwd += 1
            except np.linalg.LinAlgError:
                pass

    print(f"Monte Carlo audit on 8-state prism (ex0 only, state-3 hyd only, {tested} trials):")
    print(f"  Max |eta_mech - (p_A^T - p_A^D)| = {max_eta_err:.2e}")
    print(f"  Violations: fwd={viol_fwd}, rev={viol_rev}, |A_obs|>dmu={viol_dmu}, EP={viol_ep}, |J_conf|>J_hyd={viol_stoich}")
    print(f"  Non-Markovian cycle-completion check ({tested_nm} trials): viol(A_cyc > B_fwd)={viol_nm_bfwd} (max A_cyc - B_fwd = {max_nm_minus_bfwd:+.5f})")
    assert max_eta_err < 1e-6 and viol_fwd == 0 and viol_rev == 0 and viol_dmu == 0 and viol_ep == 0 and viol_stoich == 0
    assert viol_nm_bfwd == 0

    # Part C: Topological sensitivity 1 — multi-site open exchange (ex0+ex1, state-3 hyd only)
    rng2 = np.random.default_rng(202605)
    tested2 = 0
    v2_dmu = v2_ep = v2_stoich = n2_exceed_B_fwd = 0
    max2_exceed = -1e9
    for _ in range(5000):
        dmu = rng2.uniform(0.5, 16.0)
        rho_TD = 10.0 ** rng2.uniform(-1.5, 1.5)
        dG_tether = rng2.uniform(-3.0, 7.0)
        ks = 10.0 ** rng2.uniform(-1.5, 1.5, 13)
        k_hyd = 10.0 ** rng2.uniform(-1.5, 1.5)
        k_ex0 = 10.0 ** rng2.uniform(-1.0, 2.0)
        k_ex1 = 10.0 ** rng2.uniform(-1.0, 2.0)
        k03_T = (ks[0] * ks[2] * ks[4] * ks[6]) / (ks[1] * ks[3] * ks[5])
        if k03_T > 1e7 or k03_T < 1e-7:
            continue
        res = solve_8state_prism(dmu, rho_TD, dG_tether, *ks, k_hyd, k_ex0, k_ex1=k_ex1, k_hyd2=0.0)
        if np.linalg.norm(res["Q"].T @ res["pi"]) > 1e-10 or res["J_hyd"] < 1e-9:
            continue
        tested2 += 1
        if abs(res["A_obs"]) > dmu + 1e-9:
            v2_dmu += 1
        if res["J_conf"] * res["A_obs"] > res["J_hyd"] * dmu + 1e-9:
            v2_ep += 1
        if abs(res["J_conf"]) > res["J_hyd"] * (1.0 + 1e-8):
            v2_stoich += 1
        ex = res["A_obs"] - res["B_fwd"]
        max2_exceed = max(max2_exceed, ex)
        if ex > 1e-9:
            n2_exceed_B_fwd += 1
    print(f"Topological sensitivity 1 — multi-site open exchange (ex0+ex1, state-3 hyd, {tested2} trials):")
    print(f"  General thermodynamic bound violations: |A_obs|>dmu={v2_dmu}, EP={v2_ep}, |J_conf|>J_hyd={v2_stoich}")
    print(f"  Exceed single-edge B_fwd(k_hyd/k30_T):  {n2_exceed_B_fwd}/{tested2} ({100*n2_exceed_B_fwd/tested2:.2f}%, max +{max2_exceed:.3f} kBT)")
    assert v2_dmu == 0 and v2_ep == 0 and v2_stoich == 0 and n2_exceed_B_fwd > 0

    # Part D: Topological sensitivity 2 — state-2 hydrolysis with exchange ONLY at state 0 (Reviewer Request #2)
    # D1: State-2-only hydrolysis (k_hyd2 > 0, k_hyd3 = 0, k_ex1 = 0)
    rng3 = np.random.default_rng(202606)
    tested3 = 0
    v3_dmu = v3_ep = v3_stoich = n3_exceed = n3_gt21_lt717 = 0
    max3_exceed = -1e9
    max3_eta_err = 0.0
    for _ in range(5000):
        dmu = rng3.uniform(5.0, 20.0)
        rho_TD = 10.0 ** rng3.uniform(-1.5, 1.5)
        dG_tether = rng3.uniform(-2.0, 7.0)
        ks = 10.0 ** rng3.uniform(-1.5, 1.5, 13)
        k_hyd2 = 10.0 ** rng3.uniform(-1.5, 1.5)
        k_ex0 = 10.0 ** rng3.uniform(-1.0, 2.0)
        k03_T = (ks[0] * ks[2] * ks[4] * ks[6]) / (ks[1] * ks[3] * ks[5])
        if k03_T > 1e7 or k03_T < 1e-7:
            continue
        res = solve_8state_prism(dmu, rho_TD, dG_tether, *ks, k_hyd=0.0, k_ex0=k_ex0, k_ex1=0.0, k_hyd2=k_hyd2)
        if np.linalg.norm(res["Q"].T @ res["pi"]) > 1e-10 or res["J_hyd"] < 1e-9:
            continue
        tested3 += 1
        if res["J_hyd"] >= 1e-5:
            max3_eta_err = max(max3_eta_err, abs(res["J_conf"] / res["J_hyd"] - res["eta2_ana"]))
        if abs(res["A_obs"]) > dmu + 1e-9:
            v3_dmu += 1
        if res["J_conf"] * res["A_obs"] > res["J_hyd"] * dmu + 1e-9:
            v3_ep += 1
        if abs(res["J_conf"]) > res["J_hyd"] * (1.0 + 1e-8):
            v3_stoich += 1
        ex = res["A_obs"] - res["B_fwd"]
        max3_exceed = max(max3_exceed, ex)
        if ex > 1e-9:
            n3_exceed += 1
        if res["A_obs"] > 2.1 and (k_hyd2 / ks[6]) < 7.17:
            n3_gt21_lt717 += 1

    print(f"Topological sensitivity 2a — state-2-only hydrolysis (ex0 only, {tested3} trials):")
    print(f"  General thermodynamic violations: |A_obs|>dmu={v3_dmu}, EP={v3_ep}, |J_conf|>J_hyd={v3_stoich}")
    print(f"  Exact (0,2)-split Kirchhoff stoichiometry max |eta_mech - (p_A'^T - p_A'^D)| = {max3_eta_err:.2e}")
    print(f"  Exceed state-3 bound B_fwd(k_hyd2/k30_T): {n3_exceed}/{tested3} ({100*n3_exceed/tested3:.2f}%, max +{max3_exceed:.3f} kBT)")
    print(f"  A_obs > 2.1 kBT with k_hyd2/k30_T < 7.17: {n3_gt21_lt717}/{tested3}")
    assert v3_dmu == 0 and v3_ep == 0 and v3_stoich == 0 and max3_eta_err < 1e-6
    assert n3_exceed > 0 and n3_gt21_lt717 > 0

    # D2: Joint state-2 + state-3 hydrolysis (k_hyd2 > 0, k_hyd3 > 0, k_ex1 = 0)
    rng4 = np.random.default_rng(202607)
    tested4 = 0
    v4_dmu = v4_ep = v4_stoich = n4_exceed = n4_gt21_lt717 = 0
    max4_exceed = -1e9
    for _ in range(5000):
        dmu = rng4.uniform(5.0, 20.0)
        rho_TD = 10.0 ** rng4.uniform(-1.5, 1.5)
        dG_tether = rng4.uniform(-2.0, 7.0)
        ks = 10.0 ** rng4.uniform(-1.5, 1.5, 13)
        k_hyd2 = 10.0 ** rng4.uniform(-1.5, 1.5)
        k_hyd3 = 10.0 ** rng4.uniform(-1.5, 1.5)
        k_ex0 = 10.0 ** rng4.uniform(-1.0, 2.0)
        k03_T = (ks[0] * ks[2] * ks[4] * ks[6]) / (ks[1] * ks[3] * ks[5])
        if k03_T > 1e7 or k03_T < 1e-7:
            continue
        res = solve_8state_prism(dmu, rho_TD, dG_tether, *ks, k_hyd=k_hyd3, k_ex0=k_ex0, k_ex1=0.0, k_hyd2=k_hyd2)
        if np.linalg.norm(res["Q"].T @ res["pi"]) > 1e-10 or res["J_hyd"] < 1e-9:
            continue
        tested4 += 1
        if abs(res["A_obs"]) > dmu + 1e-9:
            v4_dmu += 1
        if res["J_conf"] * res["A_obs"] > res["J_hyd"] * dmu + 1e-9:
            v4_ep += 1
        if abs(res["J_conf"]) > res["J_hyd"] * (1.0 + 1e-8):
            v4_stoich += 1
        ex = res["A_obs"] - res["B_fwd"]
        max4_exceed = max(max4_exceed, ex)
        if ex > 1e-9:
            n4_exceed += 1
        if res["A_obs"] > 2.1 and ((k_hyd2 + k_hyd3) / ks[6]) < 7.17:
            n4_gt21_lt717 += 1

    print(f"Topological sensitivity 2b — joint state-2+3 hydrolysis (ex0 only, {tested4} trials):")
    print(f"  General thermodynamic violations: |A_obs|>dmu={v4_dmu}, EP={v4_ep}, |J_conf|>J_hyd={v4_stoich}")
    print(f"  Exceed B_fwd((k_hyd2+k_hyd3)/k30_T):      {n4_exceed}/{tested4} ({100*n4_exceed/tested4:.2f}%, max +{max4_exceed:.3f} kBT)")
    print(f"  A_obs > 2.1 kBT with k_hyd_tot/k30 < 7.17:{n4_gt21_lt717}/{tested4}")
    assert v4_dmu == 0 and v4_ep == 0 and v4_stoich == 0 and n4_exceed > 0 and n4_gt21_lt717 > 0

    # Part E: Parameter-anchored 8-state benchmarks matching Vollmar et al. (2024) Fig. 3g & Fig. 4:
    #   - Bare yeast Hsp90 + ATP: exp 1.3 +- 0.3 ATP/min, |Delta G_obs| < 1 kBT
    #   - Hsp90 + Cdc37 + Ste11 + Aha1 + ATP (no Sba1): exp 2.2 +- 0.2 ATP/min, |Delta G_obs| < 1 kBT
    #   - Full Hsp90 + Cdc37 + Ste11 + Aha1 + Sba1 + ATP: exp 2.6 +- 0.3 ATP/min, |Delta G_obs| = 2.1 kBT
    #   - Full + ATPgammaS / E33A: k_hyd = 0 => Delta G_obs = 0
    #   - Alternative topology (state-2-only hydrolysis, ex0 only): J_hyd = 2.60 ATP/min,
    #     Delta G_obs = 2.257 kBT > 2.1 kBT with k_hyd2/k30_T = 1.80 << 7.17!
    bm_bare = solve_8state_prism(
        dmu=20.0, rho_TD=3.33, dG_tether=4.5,
        k01_T=6.0, k10_T=3.0, k12_T=4.5, k21_T=1.5, k23_T=4.5, k32_T=1.5, k30_T=1.8,
        k01_D=6.0, k10_D=3.0, k12_D=0.6, k23_D=1.0, k32_D=2.5, k30_D=20.0,
        k_hyd=2.8, k_ex0=120.0
    )
    bm_no_sba1 = solve_8state_prism(
        dmu=20.0, rho_TD=3.33, dG_tether=4.5,
        k01_T=6.0, k10_T=3.0, k12_T=10.0, k21_T=1.5, k23_T=10.0, k32_T=1.5, k30_T=1.8,
        k01_D=6.0, k10_D=3.0, k12_D=0.6, k23_D=1.0, k32_D=2.5, k30_D=20.0,
        k_hyd=5.2, k_ex0=120.0
    )
    bm_full = solve_8state_prism(
        dmu=20.0, rho_TD=3.33, dG_tether=5.5,
        k01_T=9.0, k10_T=2.5, k12_T=11.0, k21_T=1.2, k23_T=11.0, k32_T=1.2, k30_T=0.22,
        k01_D=6.0, k10_D=3.0, k12_D=0.05, k23_D=0.4, k32_D=0.25, k30_D=30.0,
        k_hyd=4.6, k_ex0=120.0
    )
    bm_atpgs = solve_8state_prism(
        dmu=20.0, rho_TD=3.33, dG_tether=5.5,
        k01_T=9.0, k10_T=2.5, k12_T=11.0, k21_T=1.2, k23_T=11.0, k32_T=1.2, k30_T=0.22,
        k01_D=6.0, k10_D=3.0, k12_D=0.05, k23_D=0.4, k32_D=0.25, k30_D=30.0,
        k_hyd=0.0, k_ex0=120.0
    )
    bm_hyd2 = solve_8state_prism(
        dmu=20.0, rho_TD=3.33, dG_tether=2.5,
        k01_T=45.0, k10_T=9.0, k12_T=54.0, k21_T=6.75, k23_T=1.125, k32_T=2.25, k30_T=13.5,
        k01_D=27.0, k10_D=13.5, k12_D=0.225, k23_D=36.0, k32_D=4.5, k30_D=90.0,
        k_hyd=0.0, k_ex0=540.0, k_ex1=0.0, k_hyd2=24.3
    )
    print("Vollmar 2024 parameter-anchored 8-state benchmarks (rates in min^-1):")
    for name, r in [
        ("Bare Hsp90 + ATP (state-3 hyd)", bm_bare),
        ("Cdc37+Ste11+Aha1+ATP (no Sba1)", bm_no_sba1),
        ("Full +Sba1+ATP (state-3 hyd)", bm_full),
        ("Full + ATPgammaS / E33A (k_hyd=0)", bm_atpgs),
        ("State-2-only hyd (ex0, k/k30=1.80)", bm_hyd2),
    ]:
        eta_str = f"{r['J_conf']/r['J_hyd']:+.3f}" if r["J_hyd"] > 1e-12 else "  n/a (J=0)"
        print(f"  {name:35s}: J_hyd={r['J_hyd']:5.2f} ATP/min | A_obs={r['A_obs']:6.3f} kBT | B_fwd={r['B_fwd']:5.3f} kBT | eta={eta_str}")
    A_cyc_full = exact_cycle_ratio_8state(bm_full["Q"])
    A_cyc_hyd2 = exact_cycle_ratio_8state(bm_hyd2["Q"])
    print(f"  Full (state-3 hyd) non-Markovian cycle ratio:  A_cyc = {A_cyc_full:.3f} kBT (A_obs = {bm_full['A_obs']:.3f} < B_fwd = {bm_full['B_fwd']:.3f} kBT)")
    print(f"  State-2-only hyd non-Markovian cycle ratio:    A_cyc = {A_cyc_hyd2:.3f} kBT (A_obs = {bm_hyd2['A_obs']:.3f} > 2.1 kBT > B_fwd(1.80) = {bm_hyd2['B_fwd']:.3f} kBT)")
    assert 1.0 <= bm_bare["J_hyd"] <= 1.6 and abs(bm_bare["A_obs"]) < 1.0
    assert 2.0 <= bm_no_sba1["J_hyd"] <= 2.4 and abs(bm_no_sba1["A_obs"]) < 1.0
    assert 2.3 <= bm_full["J_hyd"] <= 2.9 and 1.9 <= bm_full["A_obs"] <= 2.3 and A_cyc_full < bm_full["B_fwd"]
    assert abs(bm_atpgs["A_obs"]) < 1e-12
    assert 2.3 <= bm_hyd2["J_hyd"] <= 2.9 and bm_hyd2["A_obs"] > 2.1 and bm_hyd2["A_obs"] > bm_hyd2["B_fwd"] and A_cyc_hyd2 > 2.1
    assert abs(bm_hyd2["J_conf"] / bm_hyd2["J_hyd"] - bm_hyd2["eta2_ana"]) < 1e-10
    print("  [PASS] Theorem 2 verified.\n")


# ============================================================================
# SECTION 4: THEOREM 3 — CLIENT ENRICHMENT DUALITY (C_T vs C_D) & XU (2020)
# ============================================================================
def solve_10state_client(
    dmu, dG_UM, rho_TD, r_free, dG_tether,
    dGb_UT, dGb_MT, dGb_UD, dGb_MD,
    ddG_cl_U, ddG_cl_M, ddG_teth_M,
    k_on_UT, k_on_MT, k_on_UD, k_on_MD,
    k_cl_TU, k_cl_TM, k_cl_DU, k_cl_DM,
    k_hyd_U, k_hyd_M,
    k_sol=0.0, k_fold_OT=0.0, k_fold_CT=0.0, k_fold_CD=0.0, k_fold_OD=0.0
):
    c_OT = r_free / (1.0 + r_free)
    c_OD = 1.0 / (1.0 + r_free)
    dmu_eff = dmu + np.log(r_free / rho_TD)

    Om = np.zeros(10)
    Om[0], Om[1] = 0.0, dG_UM
    Om[2], Om[3] = Om[0] + dGb_UT, Om[1] + dGb_MT
    Om[8], Om[9] = Om[0] + np.log(rho_TD) + dGb_UD, Om[1] + np.log(rho_TD) + dGb_MD
    Om[4], Om[5] = Om[2] - dG_tether + ddG_cl_U, Om[3] - dG_tether + ddG_cl_M
    Om[6], Om[7] = Om[8] + ddG_cl_U, Om[9] + ddG_cl_M + ddG_teth_M

    k_off_UT, k_off_MT = k_on_UT * np.exp(dGb_UT), k_on_MT * np.exp(dGb_MT)
    k_off_UD, k_off_MD = k_on_UD * np.exp(dGb_UD), k_on_MD * np.exp(dGb_MD)
    k_op_TU, k_op_TM = k_cl_TU * np.exp(Om[4] - Om[2]), k_cl_TM * np.exp(Om[5] - Om[3])
    k_op_DU, k_op_DM = k_cl_DU * np.exp(Om[6] - Om[8]), k_cl_DM * np.exp(Om[7] - Om[9])
    k_syn_U = k_hyd_U * np.exp(-(Om[4] - Om[6] + dmu))
    k_syn_M = k_hyd_M * np.exp(-(Om[5] - Om[7] + dmu))

    edges = [
        (0, 2, k_on_UT * c_OT), (2, 0, k_off_UT),
        (1, 3, k_on_MT * c_OT), (3, 1, k_off_MT),
        (0, 8, k_on_UD * c_OD), (8, 0, k_off_UD),
        (1, 9, k_on_MD * c_OD), (9, 1, k_off_MD),
        (2, 4, k_cl_TU), (4, 2, k_op_TU),
        (3, 5, k_cl_TM), (5, 3, k_op_TM),
        (8, 6, k_cl_DU), (6, 8, k_op_DU),
        (9, 7, k_cl_DM), (7, 9, k_op_DM),
        (4, 6, k_hyd_U), (6, 4, k_syn_U),
        (5, 7, k_hyd_M), (7, 5, k_syn_M),
    ]
    for (u, v), kr in [((0, 1), k_sol), ((2, 3), k_fold_OT), ((4, 5), k_fold_CT),
                       ((6, 7), k_fold_CD), ((8, 9), k_fold_OD)]:
        if kr > 0.0:
            edges += [(u, v, kr), (v, u, kr * np.exp(Om[v] - Om[u]))]

    Q = build_Q(10, edges)
    pi = steady_state(Q)
    K_eq = np.exp(-dG_UM)
    E_num = (pi[1] / pi[0]) / K_eq

    k_hyd_eff_U = k_hyd_U / (1.0 + (k_syn_U / k_op_DU) * (1.0 + k_cl_DU / k_off_UD))
    k_hyd_eff_M = k_hyd_M / (1.0 + (k_syn_M / k_op_DM) * (1.0 + k_cl_DM / k_off_MD))
    k_esc_TU = k_op_TU * k_off_UT / (k_off_UT + k_cl_TU)
    k_esc_TM = k_op_TM * k_off_MT / (k_off_MT + k_cl_TM)
    G_U = k_hyd_eff_U / k_esc_TU
    G_M = k_hyd_eff_M / k_esc_TM
    lnE_CT = Phi(G_M, dmu_eff) - Phi(G_U, dmu_eff)

    k_esc_DU = k_op_DU * k_off_UD / (k_off_UD + k_cl_DU)
    k_esc_DM = k_op_DM * k_off_MD / (k_off_MD + k_cl_DM)
    k_syn_eff_U = k_syn_U / (1.0 + (k_hyd_U / k_op_TU) * (1.0 + k_cl_TU / k_off_UT))
    k_syn_eff_M = k_syn_M / (1.0 + (k_hyd_M / k_op_TM) * (1.0 + k_cl_TM / k_off_MT))
    Lam_U = (k_syn_eff_U / k_esc_DU) * np.exp(dmu_eff)
    Lam_M = (k_syn_eff_M / k_esc_DM) * np.exp(dmu_eff)
    lnE_CD = Phi(Lam_U, dmu_eff) - Phi(Lam_M, dmu_eff)

    J_hyd_tot = (pi[4] * k_hyd_U - pi[6] * k_syn_U) + (pi[5] * k_hyd_M - pi[7] * k_syn_M)
    return dict(Q=Q, E_num=E_num, lnE_num=np.log(E_num), lnE_CT=lnE_CT, lnE_CD=lnE_CD,
                G_U=G_U, G_M=G_M, Lam_U=Lam_U, Lam_M=Lam_M, J_hyd=J_hyd_tot, pi=pi)


def verify_theorem_3():
    print("=" * 76)
    print("SECTION 4: THEOREM 3 — SYMMETRIC TETHER-SEVERING, DUALITY & XU (2020)")
    print("=" * 76)

    # Part A: Exact Symmetric Tether-Severing No-Enrichment test
    res_sym = solve_10state_client(
        dmu=20.0, dG_UM=3.0, rho_TD=3.33, r_free=3.33, dG_tether=5.0,
        dGb_UT=-2.0, dGb_MT=-2.0, dGb_UD=2.0, dGb_MD=2.0,
        ddG_cl_U=0.0, ddG_cl_M=0.0, ddG_teth_M=0.0,
        k_on_UT=2.0, k_on_MT=2.0, k_on_UD=2.0, k_on_MD=2.0,
        k_cl_TU=2.0, k_cl_TM=2.0, k_cl_DU=0.05, k_cl_DM=0.05,
        k_hyd_U=2.6, k_hyd_M=2.6,
        k_sol=1e-4, k_fold_CT=100.0, k_fold_CD=1e-4
    )
    print(f"Symmetric tether-severing (dmu=20 kBT, k_hyd=2.6 min^-1, 10^6x CT folding catalysis):")
    print(f"  J_hyd = {res_sym['J_hyd']:.4f} min^-1 | Gamma_tilde_U = {res_sym['G_U']:.2f} = Gamma_tilde_M = {res_sym['G_M']:.2f}")
    print(f"  E = {res_sym['E_num']:.14f} (|E - 1| = {abs(res_sym['E_num']-1.0):.2e})")
    assert abs(res_sym["E_num"] - 1.0) < 1e-12 and res_sym["J_hyd"] > 0.01

    # Kinetic speedup vs thermodynamic enrichment separation (tight clamp dG_tether = 10 kBT):
    idx_abs = [0, 2, 3, 4, 5, 6, 7, 8, 9]
    r_tight_e33a = solve_10state_client(
        dmu=20.0, dG_UM=3.0, rho_TD=3.33, r_free=3.33, dG_tether=10.0,
        dGb_UT=-2.0, dGb_MT=-2.0, dGb_UD=2.0, dGb_MD=2.0,
        ddG_cl_U=0.0, ddG_cl_M=0.0, ddG_teth_M=0.0,
        k_on_UT=2.0, k_on_MT=2.0, k_on_UD=2.0, k_on_MD=2.0,
        k_cl_TU=2.0, k_cl_TM=2.0, k_cl_DU=0.05, k_cl_DM=0.05,
        k_hyd_U=0.0, k_hyd_M=0.0, k_sol=1e-4, k_fold_CT=100.0
    )
    r_tight_wt = solve_10state_client(
        dmu=20.0, dG_UM=3.0, rho_TD=3.33, r_free=3.33, dG_tether=10.0,
        dGb_UT=-2.0, dGb_MT=-2.0, dGb_UD=2.0, dGb_MD=2.0,
        ddG_cl_U=0.0, ddG_cl_M=0.0, ddG_teth_M=0.0,
        k_on_UT=2.0, k_on_MT=2.0, k_on_UD=2.0, k_on_MD=2.0,
        k_cl_TU=2.0, k_cl_TM=2.0, k_cl_DU=0.05, k_cl_DM=0.05,
        k_hyd_U=2.6, k_hyd_M=2.6, k_sol=1e-4, k_fold_CT=100.0
    )
    mfpt_e33a = float(np.linalg.solve(r_tight_e33a["Q"][np.ix_(idx_abs, idx_abs)], -np.ones(9))[0])
    mfpt_wt = float(np.linalg.solve(r_tight_wt["Q"][np.ix_(idx_abs, idx_abs)], -np.ones(9))[0])
    trap_e33a = 100.0 * (r_tight_e33a["pi"][4] + r_tight_e33a["pi"][5])
    trap_wt = 100.0 * (r_tight_wt["pi"][4] + r_tight_wt["pi"][5])
    speedup = mfpt_e33a / mfpt_wt
    print(f"Tight-clamp symmetric tether-severing kinetic speedup vs E=1 (dG_tether=10 kBT):")
    print(f"  E33A (k_hyd=0.0): MFPT(U->M) = {mfpt_e33a:11.2f} min | trapped={trap_e33a:5.2f}% | E={r_tight_e33a['E_num']:.12f}")
    print(f"  WT   (k_hyd=2.6): MFPT(U->M) = {mfpt_wt:11.2f} min | trapped={trap_wt:5.2f}% | E={r_tight_wt['E_num']:.12f} (speedup={speedup:.1f}x, E=1!)")
    assert abs(r_tight_wt["E_num"] - 1.0) < 1e-11 and speedup > 4000.0

    # Part B: 500-trial random machine-precision verification of CT & CD master formulas
    # + 1,000-trial verification of CT+CD+sol and 5-rung convex hull
    rng = np.random.default_rng(30303)
    max_err_CT = 0.0
    max_err_CD = 0.0
    viol_sol = 0
    viol_5rung = 0
    for trial in range(1000):
        dmu = rng.uniform(2.0, 12.0)
        dG_UM = rng.uniform(-3.0, 4.0)
        rho_TD = 10.0 ** rng.uniform(-1.0, 1.0)
        r_free = rho_TD * (10.0 ** rng.uniform(-0.5, 0.5)) if trial < 500 else rho_TD
        dG_tether = rng.uniform(1.0, 5.0)
        dGb_UT, dGb_MT = rng.uniform(-2.5, 2.0, 2)
        dGb_UD, dGb_MD = rng.uniform(-2.0, 2.5, 2)
        ddG_cl_U, ddG_cl_M, ddG_teth_M = rng.uniform(-1.5, 1.5, 3)
        k_ons = 10.0 ** rng.uniform(-1.0, 1.0, 4)
        k_cls = 10.0 ** rng.uniform(-1.0, 1.0, 4)
        k_hyds = 10.0 ** rng.uniform(-1.2, 1.2, 2)
        kw = dict(
            dmu=dmu, dG_UM=dG_UM, rho_TD=rho_TD, r_free=r_free, dG_tether=dG_tether,
            dGb_UT=dGb_UT, dGb_MT=dGb_MT, dGb_UD=dGb_UD, dGb_MD=dGb_MD,
            ddG_cl_U=ddG_cl_U, ddG_cl_M=ddG_cl_M, ddG_teth_M=ddG_teth_M,
            k_on_UT=k_ons[0], k_on_MT=k_ons[1], k_on_UD=k_ons[2], k_on_MD=k_ons[3],
            k_cl_TU=k_cls[0], k_cl_TM=k_cls[1], k_cl_DU=k_cls[2], k_cl_DM=k_cls[3],
            k_hyd_U=k_hyds[0], k_hyd_M=k_hyds[1],
        )
        rCT = solve_10state_client(**kw, k_fold_CT=2.0)
        rCD = solve_10state_client(**kw, k_fold_CD=2.0)
        if trial < 500:
            max_err_CT = max(max_err_CT, abs(rCT["lnE_num"] - rCT["lnE_CT"]))
            max_err_CD = max(max_err_CD, abs(rCD["lnE_num"] - rCD["lnE_CD"]))
        k_s = 10.0 ** rng.uniform(-3.0, 0.5)
        rCTs = solve_10state_client(**kw, k_sol=k_s, k_fold_CT=2.0)
        lo_s, hi_s = min(0.0, rCT["lnE_CT"]), max(0.0, rCT["lnE_CT"])
        if rCTs["lnE_num"] < lo_s - 1e-8 or rCTs["lnE_num"] > hi_s + 1e-8:
            viol_sol += 1
        rOT = solve_10state_client(**kw, k_fold_OT=2.0)
        rOD = solve_10state_client(**kw, k_fold_OD=2.0)
        kr5 = 10.0 ** rng.uniform(-2.0, 1.5, 5)
        r5 = solve_10state_client(**kw, k_sol=kr5[0], k_fold_OT=kr5[1],
                                  k_fold_CT=kr5[2], k_fold_CD=kr5[3], k_fold_OD=kr5[4])
        singles = [0.0, rOT["lnE_num"], rCT["lnE_CT"], rCD["lnE_CD"], rOD["lnE_num"]]
        if r5["lnE_num"] < min(singles) - 1e-8 or r5["lnE_num"] > max(singles) + 1e-8:
            viol_5rung += 1

    print(f"Exact duality master formulas (500 random 10-state CTMCs):")
    print(f"  Max |lnE_CT_num - [Phi(G_M) - Phi(G_U)]|     = {max_err_CT:.2e}")
    print(f"  Max |lnE_CD_num - [Phi(Lam_U) - Phi(Lam_M)]| = {max_err_CD:.2e}")
    print(f"  Monotonicity & 5-rung convex hull (1,000 trials): viol_sol={viol_sol}, viol_5rung={viol_5rung}")
    assert max_err_CT < 1e-9 and max_err_CD < 1e-9 and viol_sol == 0 and viol_5rung == 0

    # Part C: Published-parameter client-class benchmarks
    r_gate_only = solve_10state_client(
        dmu=20.0, dG_UM=3.0, rho_TD=3.33, r_free=3.33, dG_tether=4.5,
        dGb_UT=-2.0, dGb_MT=-2.0, dGb_UD=2.0, dGb_MD=2.0,
        ddG_cl_U=0.0, ddG_cl_M=0.0, ddG_teth_M=0.0,
        k_on_UT=2.0, k_on_MT=2.0, k_on_UD=2.0, k_on_MD=2.0,
        k_cl_TU=2.0, k_cl_TM=2.0, k_cl_DU=0.05, k_cl_DM=0.05,
        k_hyd_U=0.2, k_hyd_M=2.6, k_fold_CT=5.0
    )
    r_CT_full = solve_10state_client(
        dmu=20.0, dG_UM=3.0, rho_TD=3.33, r_free=3.33, dG_tether=4.5,
        dGb_UT=-3.0, dGb_MT=1.0, dGb_UD=1.0, dGb_MD=3.0,
        ddG_cl_U=0.0, ddG_cl_M=-6.0, ddG_teth_M=6.0,
        k_on_UT=5.0, k_on_MT=0.5, k_on_UD=0.5, k_on_MD=5.0,
        k_cl_TU=2.0, k_cl_TM=2.0, k_cl_DU=0.05, k_cl_DM=0.05,
        k_hyd_U=0.2, k_hyd_M=2.6, k_fold_CT=5.0
    )
    r_CD_pink1 = solve_10state_client(
        dmu=20.0, dG_UM=3.0, rho_TD=3.33, r_free=3.33, dG_tether=5.0,
        dGb_UT=-3.5, dGb_MT=1.5, dGb_UD=1.0, dGb_MD=2.5,
        ddG_cl_U=0.0, ddG_cl_M=0.0, ddG_teth_M=0.0,
        k_on_UT=8.0, k_on_MT=0.1, k_on_UD=0.2, k_on_MD=2.0,
        k_cl_TU=2.0, k_cl_TM=2.0, k_cl_DU=0.05, k_cl_DM=0.05,
        k_hyd_U=2.6, k_hyd_M=2.6, k_fold_CD=5.0
    )
    r_unfold = solve_10state_client(
        dmu=20.0, dG_UM=3.0, rho_TD=3.33, r_free=3.33, dG_tether=4.5,
        dGb_UT=-3.5, dGb_MT=1.0, dGb_UD=1.0, dGb_MD=2.5,
        ddG_cl_U=0.0, ddG_cl_M=0.0, ddG_teth_M=0.0,
        k_on_UT=5.0, k_on_MT=1.0, k_on_UD=1.0, k_on_MD=1.0,
        k_cl_TU=2.0, k_cl_TM=2.0, k_cl_DU=0.05, k_cl_DM=0.05,
        k_hyd_U=2.6, k_hyd_M=0.2, k_fold_CT=5.0
    )
    print("Client-class remodeling benchmarks (anchored to Lorenz 2014 / Vollmar 2024 / Tian 2025):")
    print(f"  CT pure ATPase gating (0.2 vs 2.6 min^-1):  G_U={r_gate_only['G_U']:6.2f}, G_M={r_gate_only['G_M']:6.2f} => E={r_gate_only['E_num']:7.2f} (ln E={r_gate_only['lnE_num']:+.3f} kBT)")
    print(f"  CT gating + p23 maturation clamp (GR):      G_U={r_CT_full['G_U']:6.2f}, G_M={r_CT_full['G_M']:6.1f} => E={r_CT_full['E_num']:7.2f} (ln E={r_CT_full['lnE_num']:+.3f} kBT)")
    print(f"  CD post-hyd (Tian 2025 PINK1, k_hyd blind): Lam_U={r_CD_pink1['Lam_U']:6.1f}, Lam_M={r_CD_pink1['Lam_M']:5.2f} => E={r_CD_pink1['E_num']:7.2f} (ln E={r_CD_pink1['lnE_num']:+.3f} kBT)")
    print(f"  CT active unfolding (Hsp70-like):           G_U={r_unfold['G_U']:6.1f}, G_M={r_unfold['G_M']:6.2f} => E={r_unfold['E_num']:7.4f} (ln E={r_unfold['lnE_num']:+.3f} kBT)")
    assert r_gate_only["E_num"] > 1.0 and r_CT_full["E_num"] > 10.0 and r_CD_pink1["E_num"] > 10.0 and r_unfold["E_num"] < 0.1

    # Part D: Quantitative comparison with H. Xu (2020, Biophys. J. 119, 1538, Table 1, v-Src):
    # At [ATP]=250 uM, [ADP]=[Pi]=1 uM, client-blind hydrolysis k_hyd^d = k_hyd^m = 0.33 s^-1:
    # Open binding affinity bias (k_off_d = 5.6e-3 s^-1 vs k_off_m = 0.62 s^-1, 110.7x) forces
    # non-hydrolytic reopening asymmetry via cycle closure (k_op_Td = 5.4e-3 vs k_op_Tm = 5e-5 s^-1, 108x).
    kf1_xu, kr1_xu = 6.7e-4 * 250.0, 0.145
    k_cl_xu, k_hyd_xu = 0.33, 0.33
    k_off_d_xu, k_off_m_xu = 5.6e-3, 0.62
    k_op_Td_xu, k_op_Tm_xu = 5.4e-3, 5.0e-5
    k_unb_d_xu = k_off_d_xu + kr1_xu * k_off_d_xu / (k_off_d_xu + kf1_xu)
    k_unb_m_xu = k_off_m_xu + kr1_xu * k_off_m_xu / (k_off_m_xu + kf1_xu)
    k_esc_Td_xu = k_op_Td_xu * k_unb_d_xu / (k_unb_d_xu + k_cl_xu)
    k_esc_Tm_xu = k_op_Tm_xu * k_unb_m_xu / (k_unb_m_xu + k_cl_xu)
    gamma_ratio_xu = (k_hyd_xu / k_esc_Tm_xu) / (k_hyd_xu / k_esc_Td_xu)
    p_rel_d_xu = k_off_d_xu / (k_off_d_xu + kf1_xu)
    p_rel_m_xu = k_off_m_xu / (k_off_m_xu + kf1_xu)
    print(f"Comparison with H. Xu (2020, Biophys. J. 119, 1538, Table 1 v-Src, client-blind k_hyd=0.33 s^-1):")
    print(f"  Cycle-closure-forced T-arm escape asymmetry: k_esc_Td={k_esc_Td_xu:.3e} vs k_esc_Tm={k_esc_Tm_xu:.3e} s^-1")
    print(f"  => Gamma_tilde^m / Gamma_tilde^d = {gamma_ratio_xu:.2f} (Delta Phi = +{np.log(gamma_ratio_xu):.3f} kBT)")
    print(f"  Plus post-hydrolysis open-apo release/re-capture bias: p_rel(m)/p_rel(d) = {p_rel_m_xu:.4f}/{p_rel_d_xu:.4f} = {p_rel_m_xu/p_rel_d_xu:.2f}x")
    assert gamma_ratio_xu > 4.0 and (p_rel_m_xu / p_rel_d_xu) > 20.0
    print("  [PASS] Theorem 3 verified.\n")


# ============================================================================
# SECTION 5: THEOREM 4 — EXTERNAL ENERGY INJECTION (CK2/PP5 & 2-ATPASE GR)
# ============================================================================
def verify_theorem_4A():
    print("=" * 76)
    print("SECTION 5A: THEOREM 4A — HYDROLYSIS-DEAD Hsp90-E33A + CK2/PP5 KINASE CYCLE")
    print("=" * 76)

    dmu_PTM = 20.0
    dG_UM = 3.0
    rho_P0_eq = 1.0
    c_P, c_0 = 0.9, 0.1
    dmu_eff = dmu_PTM + np.log((c_P / c_0) / rho_P0_eq)

    dG_tether = 4.0
    dGb_UP, dGb_MP = -3.0, 0.0
    dGb_U0, dGb_M0 = 1.0, 3.0
    ddG_cl_U, ddG_cl_M = 0.0, -3.0

    Om = np.zeros(10)
    Om[0], Om[1] = 0.0, dG_UM
    Om[2], Om[3] = Om[0] + dGb_UP, Om[1] + dGb_MP
    Om[8], Om[9] = Om[0] + np.log(rho_P0_eq) + dGb_U0, Om[1] + np.log(rho_P0_eq) + dGb_M0
    Om[4], Om[5] = Om[2] - dG_tether + ddG_cl_U, Om[3] - dG_tether + ddG_cl_M
    Om[6], Om[7] = Om[8] - dG_tether + ddG_cl_U, Om[9] - dG_tether + ddG_cl_M

    k_on = 1.0
    k_off_UP, k_off_MP = k_on * np.exp(dGb_UP), k_on * np.exp(dGb_MP)
    k_off_U0, k_off_M0 = k_on * np.exp(dGb_U0), k_on * np.exp(dGb_M0)
    k_cl_PU, k_cl_PM, k_cl_0U, k_cl_0M = 1.5, 1.5, 0.5, 0.5
    k_op_PU, k_op_PM = k_cl_PU * np.exp(Om[4] - Om[2]), k_cl_PM * np.exp(Om[5] - Om[3])
    k_op_0U, k_op_0M = k_cl_0U * np.exp(Om[6] - Om[8]), k_cl_0M * np.exp(Om[7] - Om[9])

    k_PP5_U, k_PP5_M = 0.05, 5.0
    k_rev_U = k_PP5_U * np.exp(-(Om[4] - Om[6] + dmu_PTM))
    k_rev_M = k_PP5_M * np.exp(-(Om[5] - Om[7] + dmu_PTM))

    base = [
        (0, 2, k_on * c_P), (2, 0, k_off_UP),
        (1, 3, k_on * c_P), (3, 1, k_off_MP),
        (0, 8, k_on * c_0), (8, 0, k_off_U0),
        (1, 9, k_on * c_0), (9, 1, k_off_M0),
        (2, 4, k_cl_PU), (4, 2, k_op_PU),
        (3, 5, k_cl_PM), (5, 3, k_op_PM),
        (8, 6, k_cl_0U), (6, 8, k_op_0U),
        (9, 7, k_cl_0M), (7, 9, k_op_0M),
        (4, 5, 5.0), (5, 4, 5.0 * np.exp(Om[5] - Om[4])),
    ]
    K_eq = np.exp(-dG_UM)
    pi_no_pp5 = steady_state(build_Q(10, base))
    E_no_pp5 = (pi_no_pp5[1] / pi_no_pp5[0]) / K_eq

    pi_pp5 = steady_state(build_Q(10, base + [(4, 6, k_PP5_U), (6, 4, k_rev_U),
                                              (5, 7, k_PP5_M), (7, 5, k_rev_M)]))
    E_pp5_num = (pi_pp5[1] / pi_pp5[0]) / K_eq

    k_PP5_eff_U = k_PP5_U / (1.0 + (k_rev_U / k_op_0U) * (1.0 + k_cl_0U / k_off_U0))
    k_PP5_eff_M = k_PP5_M / (1.0 + (k_rev_M / k_op_0M) * (1.0 + k_cl_0M / k_off_M0))
    k_esc_PU = k_op_PU * k_off_UP / (k_off_UP + k_cl_PU)
    k_esc_PM = k_op_PM * k_off_MP / (k_off_MP + k_cl_PM)
    G_PP5_U = k_PP5_eff_U / k_esc_PU
    G_PP5_M = k_PP5_eff_M / k_esc_PM
    E_pp5_ana = np.exp(Phi(G_PP5_M, dmu_eff) - Phi(G_PP5_U, dmu_eff))
    rel_err = abs(E_pp5_num - E_pp5_ana) / E_pp5_ana

    k_PP5_open_U, k_PP5_open_M = 0.05, 5.0
    k_rev_open_U = k_PP5_open_U * np.exp(-(Om[2] - Om[8] + dmu_PTM))
    k_rev_open_M = k_PP5_open_M * np.exp(-(Om[3] - Om[9] + dmu_PTM))
    pi_open = steady_state(build_Q(10, base + [(2, 8, k_PP5_open_U), (8, 2, k_rev_open_U),
                                               (3, 9, k_PP5_open_M), (9, 3, k_rev_open_M)]))
    E_open_num = (pi_open[1] / pi_open[0]) / K_eq
    G_open_U = (k_PP5_open_U / (1.0 + k_rev_open_U / k_off_U0)) / k_off_UP
    G_open_M = (k_PP5_open_M / (1.0 + k_rev_open_M / k_off_M0)) / k_off_MP
    E_open_ana = np.exp(Phi(G_open_M, dmu_eff) - Phi(G_open_U, dmu_eff))
    rel_err_open = abs(E_open_num - E_open_ana) / E_open_ana

    print(f"Hydrolysis-dead Hsp90-E33A (k_hyd^Hsp90 = 0):")
    print(f"  Without client-bound PP5 (in vitro or client-free PP5 only): E = {E_no_pp5:.12f}")
    print(f"  Open-state maturation-unmasked PP5 (O_P->O_0): Gamma_open^U = {G_open_U:.4f}, Gamma_open^M = {G_open_M:.4f}")
    print(f"    E_num = {E_open_num:.6f}, E_ana = {E_open_ana:.6f} (ln E = +{np.log(E_open_num):.4f} kBT, rel_err = {rel_err_open:.2e})")
    print(f"  Closed-state maturation-unmasked PP5 (C_P->C_0): Gamma_PP5^U = {G_PP5_U:.3f}, Gamma_PP5^M = {G_PP5_M:.3f}")
    print(f"    E_num = {E_pp5_num:.6f}, E_ana = {E_pp5_ana:.6f} (ln E = +{np.log(E_pp5_num):.4f} kBT, rel_err = {rel_err:.2e})")
    assert abs(E_no_pp5 - 1.0) < 1e-10 and rel_err_open < 1e-11 and rel_err < 1e-11 and E_open_num > 2.0 and E_pp5_num > 100.0
    print("  [PASS] Theorem 4A verified.\n")


def verify_theorem_4B():
    print("=" * 76)
    print("SECTION 5B: THEOREM 4B — TWO-ATPASE GR CASCADE (Hsp70/Hsp40 + Hsp90/Hop/p23)")
    print("=" * 76)

    dmu_70 = 20.0
    dmu_90 = 20.0
    dG_UM = -2.0
    K_eq = np.exp(-dG_UM)
    k_sol = 0.01
    sol_edges = [(0, 1, k_sol), (1, 0, k_sol * np.exp(dG_UM))]
    w_sol = k_sol * np.exp(dG_UM)

    def build_70(active=True, nef_scale=1.0):
        if not active:
            return []
        rho70 = 3.0
        cT, cD = rho70 / (1.0 + rho70), 1.0 / (1.0 + rho70)
        dGb_UT, dGb_MT = 0.0, 0.5
        dGb_UD, dGb_MD = -4.0, 2.0
        Om = {0: 0.0, 1: dG_UM, 2: dGb_UT, 3: dG_UM + dGb_MT,
              4: np.log(rho70) + dGb_UD, 5: dG_UM + np.log(rho70) + dGb_MD}
        k_on, k_on_D = 5.0, 0.5 * nef_scale
        k_hyd_U, k_hyd_M = 5.0, 0.01
        return [
            (0, 2, k_on * cT), (2, 0, k_on * np.exp(dGb_UT)),
            (1, 3, k_on * cT), (3, 1, k_on * np.exp(dGb_MT)),
            (0, 4, k_on_D * cD), (4, 0, k_on_D * np.exp(dGb_UD)),
            (1, 5, k_on_D * cD), (5, 1, k_on_D * np.exp(dGb_MD)),
            (2, 3, 5.0), (3, 2, 5.0 * np.exp(Om[3] - Om[2])),
            (2, 4, k_hyd_U), (4, 2, k_hyd_U * np.exp(-(Om[2] - Om[4] + dmu_70))),
            (3, 5, k_hyd_M), (5, 3, k_hyd_M * np.exp(-(Om[3] - Om[5] + dmu_70))),
        ]

    def build_90(mode="WT"):
        if mode == "none":
            return []
        rho90 = 3.33
        cT, cD = rho90 / (1.0 + rho90), 1.0 / (1.0 + rho90)
        dG_tether = 5.0
        dGb_UT, dGb_MT = -2.0, 0.5
        dGb_UD, dGb_MD = 1.0, 2.5
        ddG_cl_U, ddG_cl_M = 0.0, -4.0
        if mode == "E33A_supp":
            dG_tether = 2.0
            ddG_cl_M = -1.0
        Om = {0: 0.0, 1: dG_UM, 6: dGb_UT, 7: dG_UM + dGb_MT,
              12: np.log(rho90) + dGb_UD, 13: dG_UM + np.log(rho90) + dGb_MD}
        Om[8] = Om[6] - dG_tether + ddG_cl_U
        Om[9] = Om[7] - dG_tether + ddG_cl_M
        Om[10] = Om[12] + ddG_cl_U
        Om[11] = Om[13] + ddG_cl_M + (4.0 if mode != "E33A_supp" else 1.0)

        if mode == "D93N":
            cT, cD = 0.0, 1.0
            k_cl_TU, k_cl_TM, k_hyd_U, k_hyd_M = 0.0, 0.0, 0.0, 0.0
        elif mode == "E47A":
            k_cl_TU, k_cl_TM, k_hyd_U, k_hyd_M = 2.0, 2.0, 0.0, 0.0
        elif mode == "WT":
            k_cl_TU, k_cl_TM, k_hyd_U, k_hyd_M = 2.0, 2.0, 0.2, 2.6
        elif mode == "E33A_supp":
            k_cl_TU, k_cl_TM, k_hyd_U, k_hyd_M = 10.0, 10.0, 0.0, 0.0

        k_on = 5.0
        k_cl_DU, k_cl_DM = (0.0, 0.0) if mode == "D93N" else (0.05, 0.05)
        k_op_TU, k_op_TM = k_cl_TU * np.exp(Om[8] - Om[6]), k_cl_TM * np.exp(Om[9] - Om[7])
        k_op_DU, k_op_DM = k_cl_DU * np.exp(Om[10] - Om[12]), k_cl_DM * np.exp(Om[11] - Om[13])
        k_syn_U = k_hyd_U * np.exp(-(Om[8] - Om[10] + dmu_90))
        k_syn_M = k_hyd_M * np.exp(-(Om[9] - Om[11] + dmu_90))
        edges_90 = [
            (0, 12, k_on * cD), (12, 0, k_on * np.exp(dGb_UD)),
            (1, 13, k_on * cD), (13, 1, k_on * np.exp(dGb_MD)),
        ]
        if mode != "D93N":
            edges_90 += [
                (0, 6, k_on * cT), (6, 0, k_on * np.exp(dGb_UT)),
                (1, 7, k_on * cT), (7, 1, k_on * np.exp(dGb_MT)),
                (6, 8, k_cl_TU), (8, 6, k_op_TU),
                (7, 9, k_cl_TM), (9, 7, k_op_TM),
                (12, 10, k_cl_DU), (10, 12, k_op_DU),
                (13, 11, k_cl_DM), (11, 13, k_op_DM),
                (8, 9, 5.0), (9, 8, 5.0 * np.exp(Om[9] - Om[8])),
                (8, 10, k_hyd_U), (10, 8, k_syn_U),
                (9, 11, k_hyd_M), (11, 9, k_syn_M),
            ]
        return edges_90

    def solve_sub(edges):
        nodes = sorted({0, 1} | {u for u, v, r in edges if r > 0} | {v for u, v, r in edges if r > 0})
        idx_map = {s: i for i, s in enumerate(nodes)}
        sub = [(idx_map[u], idx_map[v], r) for u, v, r in edges if r > 0]
        pi_sub = steady_state(build_Q(len(nodes), sub))
        pi = np.zeros(14)
        for s, i in idx_map.items():
            pi[s] = pi_sub[i]
        return pi

    def schur_channel(ch_edges):
        if not ch_edges:
            return 0.0, 1.0
        nodes = sorted({u for u, v, r in ch_edges if r > 0} | {v for u, v, r in ch_edges if r > 0})
        m = {s: i for i, s in enumerate(nodes)}
        Q = build_Q(len(nodes), [(m[u], m[v], r) for u, v, r in ch_edges if r > 0])
        iU, iM = m[0], m[1]
        I = [i for i in range(len(nodes)) if i not in (iU, iM)]
        Q_eff = Q[np.ix_([iU, iM], [iU, iM])] - Q[np.ix_([iU, iM], I)] @ np.linalg.solve(Q[np.ix_(I, I)], Q[np.ix_(I, [iU, iM])])
        W_UM, W_MU = Q_eff[0, 1], Q_eff[1, 0]
        if abs(W_MU) < 1e-18:
            return 0.0, 1.0
        return W_MU, (W_UM / W_MU) / K_eq

    max_schur_err = 0.0
    configs = [
        ("Apo GR (equilibrium)", False, "none", 1.0),
        ("GR + Hsp70/Hsp40 (inactivated)", True, "none", 1.0),
        ("GR + Hsp70 + Hsp90-D93N", True, "D93N", 1.0),
        ("GR + Hsp70 + Hsp90-E47A (in vitro stall)", True, "E47A", 1.0),
        ("GR + Hsp70 + Hsp90-WT (hydrolysis rescue)", True, "WT", 1.0),
        ("GR + Hsp70 + E33A+suppressor (in vivo NEF)", True, "E33A_supp", 10.0),
    ]
    summary = {}
    for label, h70_on, mode, nef in configs:
        e70 = build_70(active=h70_on, nef_scale=nef)
        e90 = build_90(mode=mode)
        pi = solve_sub(sol_edges + e70 + e90)
        E_num = (pi[1] / pi[0]) / K_eq
        w70, E70 = schur_channel(e70)
        w90, E90 = schur_channel(e90)
        E_ana = (w_sol * 1.0 + w70 * E70 + w90 * E90) / (w_sol + w70 + w90)
        err = abs(E_num - E_ana)
        max_schur_err = max(max_schur_err, err)
        f_free_ratio = pi[1] / (pi[0] + pi[1])
        f_M_free = pi[1]
        f_H70_trap = pi[4]
        f_CT_M = pi[9]
        summary[mode if h70_on else "apo"] = (E_num, f_free_ratio, f_M_free, E90, f_CT_M)
        print(f"  {label:44s}: E={E_num:6.4f} (err={err:.1e}) | E90={E90:6.2f} | [M]/([U]+[M])={f_free_ratio:.3f} | freeM={f_M_free:.4f} | H70·U={f_H70_trap:.3f} | C_T·M={f_CT_M:.3f}")

    assert max_schur_err < 1e-11
    assert summary["none"][0] < 1.0
    assert summary["D93N"][0] < 1.0
    assert abs(summary["E47A"][3] - 1.0) < 1e-12 and summary["E47A"][2] < 1e-3
    assert summary["WT"][0] > 1.0 and summary["WT"][3] > 1.0
    assert abs(summary["E33A_supp"][3] - 1.0) < 1e-12 and summary["E33A_supp"][2] > 50.0 * summary["E47A"][2]
    print(f"Max Schur-complement counter-pumping formula error = {max_schur_err:.2e}")
    print(f"Exact free-M rescue ratios vs E47A ({summary['E47A'][2]:.2e}): "
          f"WT = {summary['WT'][2]/summary['E47A'][2]:.1f}x, "
          f"E33A+suppressor = {summary['E33A_supp'][2]/summary['E47A'][2]:.1f}x")

    rho70, rho90 = 3.0, 3.33
    cD70, cT90 = 1.0 / (1.0 + rho70), rho90 / (1.0 + rho90)
    ratio_6_over_4 = (cT90 * np.exp(-(-2.0))) / (cD70 * np.exp(-(-4.0)))
    k_hop = 20.0
    e_hop = [(4, 6, k_hop), (6, 4, k_hop / ratio_6_over_4)]
    print(f"Direct Hop-bridge handoff robustness test (k_hop = {k_hop:.0f} min^-1, passive edge 4<->6):")
    hop_summary = {}
    for label, mode, nef in [
        ("E47A + Hop bridge", "E47A", 1.0),
        ("WT + Hop bridge", "WT", 1.0),
        ("E33A+suppressor + Hop bridge (in vivo NEF)", "E33A_supp", 10.0),
    ]:
        pi_h = solve_sub(sol_edges + build_70(True, nef) + build_90(mode) + e_hop)
        Eh = (pi_h[1] / pi_h[0]) / K_eq
        hop_summary[mode] = (Eh, pi_h[1], pi_h[9])
        print(f"  {label:44s}: E={Eh:6.4f} | freeM={pi_h[1]:.4f} | H70·U={pi_h[4]:.3f} | C_T·M={pi_h[9]:.3f}")
    assert hop_summary["E47A"][1] < 1e-3 and hop_summary["E47A"][2] > 0.95
    assert hop_summary["WT"][0] > 3.0 and hop_summary["E33A_supp"][0] > 1.05 and hop_summary["E33A_supp"][1] > 100.0 * hop_summary["E47A"][1]
    print("  [PASS] Theorem 4B verified.\n")


if __name__ == "__main__":
    t0 = time.perf_counter()
    verify_theorem_1A()
    verify_theorem_1B()
    verify_theorem_2()
    verify_theorem_3()
    verify_theorem_4A()
    verify_theorem_4B()
    dt = time.perf_counter() - t0
    print("=" * 76)
    print(f"ALL THEOREMS (1A, 1B, 2, 3, 4A, 4B) PASSED IN {dt:.2f} s.")
    print("=" * 76)
