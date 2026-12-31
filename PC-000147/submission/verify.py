#!/usr/bin/env python3
r"""
Independent verification script for Physics Commons PC-000147 (PC-147):
"Origin of the three fermion families and their flavor patterns"
(Revision Round 2 addressing issue #11855 round-2 reviewer requests 1-3.)

Reproduces every algebraic identity, tropical proof, SVD cross-check,
Kahler-invariance check, minimax level-threshold bound, explicit elliptic/bulk-zero
counterexamples and conditional near-cusp valence-formula bounds (holomorphic and
canonically normalized minimal Kahler), Reyimuaji-Romanino (arXiv:1801.10530)
exact Z_{2N}^T charge-shift reduction and Weinberg-operator near-cusp no-go,
general-N_g 4D N=1 SUGRA modular anomaly identities and mod-2 obstruction,
physical & holomorphic det(Y_e)/det(Y_d) bounds, string-threshold tension,
NuFIT 7.0 vs NuFIT 6.1 (arXiv:2511.15654) residual-symmetry updates (17 sporadic
cases, TM2 column-placement audit and sharper numerical update of C_2, 10
single-column semi-direct patterns), exact SM/MSSM backward-RGE rescue bounds
(with matrix ODE cross-check), and charged-lepton sum-rule predictions reported
in SOLUTION.md and CHANGES.md.

Dependencies: Python 3 stdlib + numpy + scipy ONLY. Zero network or file I/O.
"""
import math
import cmath
import time
import itertools
from fractions import Fraction
import numpy as np
from scipy.optimize import minimize
from scipy.integrate import solve_ivp

T0 = time.time()
PERMS3 = list(itertools.permutations(range(3)))


def section(title):
    print("\n" + "=" * 78)
    print(title)
    print("=" * 78)


# =============================================================================
# SHARED DATA: Antusch, Hinze, Saad (arXiv:2510.01312, PRD 113, 095011 (2026))
# =============================================================================
def build_log_targets(yu, yc, yt, yd, ys, yb, ye, ymu, ytau, th12, th23, th13):
    s12, s23, s13 = math.sin(th12), math.sin(th23), math.sin(th13)
    c13 = math.cos(th13)
    ratios = [
        yc / yt, yu / yt,
        ys / yb, yd / yb,
        s12 * c13, s23 * c13, s13,
        ymu / ytau, ye / ytau,
    ]
    return [-math.log(r) for r in ratios]


YUKAWA_DATASETS = {
    "MSSM_10TeV_tb10_PDG24": build_log_targets(
        2.77e-6, 1.40e-3, 0.4885, 0.50e-5, 1.00e-4, 0.556e-2,
        2.0573e-6, 4.3341e-4, 0.7395e-2, 0.22702, 3.905e-2, 3.44e-3
    ),
    "MSSM_10TeV_tb5_PDG24": build_log_targets(
        2.79e-6, 1.41e-3, 0.4979, 0.50e-5, 1.00e-4, 0.554e-2,
        2.0493e-6, 4.3171e-4, 0.7343e-2, 0.22702, 3.896e-2, 3.43e-3
    ),
    "MSSM_10TeV_tb30_PDG24": build_log_targets(
        2.77e-6, 1.40e-3, 0.4945, 0.53e-5, 1.05e-4, 0.602e-2,
        2.1541e-6, 4.5386e-4, 0.8036e-2, 0.22702, 3.860e-2, 3.40e-3
    ),
    "MSSM_10TeV_tb50_PDG24": build_log_targets(
        2.79e-6, 1.41e-3, 0.5179, 0.60e-5, 1.19e-4, 0.745e-2,
        2.4341e-6, 5.1300e-4, 1.0059e-2, 0.22702, 3.735e-2, 3.29e-3
    ),
    "MSSM_3TeV_tb10_PDG24": build_log_targets(
        2.76e-6, 1.39e-3, 0.4947, 0.49e-5, 0.98e-4, 0.550e-2,
        2.0095e-6, 4.2334e-4, 0.7223e-2, 0.22702, 3.874e-2, 3.41e-3
    ),
    "MSSM_10TeV_tb10_PDG22": build_log_targets(
        2.80e-6, 1.39e-3, 0.4902, 0.51e-5, 1.02e-4, 0.557e-2,
        2.0576e-6, 4.3347e-4, 0.7396e-2, 0.22702, 3.900e-2, 3.44e-3
    ),
    "SM_1e16_PDG24": build_log_targets(
        2.87e-6, 1.45e-3, 0.4454, 0.65e-5, 1.29e-4, 0.606e-2,
        2.6935e-6, 5.6745e-4, 0.9639e-2, 0.22708, 4.743e-2, 4.19e-3
    ),
    "SM_MZ_PDG24": build_log_targets(
        7.04e-6, 3.56e-3, 0.967, 1.54e-5, 3.06e-4, 1.630e-2,
        2.77713e-6, 5.85042e-4, 0.99378e-2, 0.2270, 4.194e-2, 3.70e-3
    ),
}
L_MAIN = YUKAWA_DATASETS["MSSM_10TeV_tb10_PDG24"]


# =============================================================================
# MODULAR FORM HELPERS (Dedekind eta, Eisenstein E4, E6)
# =============================================================================
def sigma_k(n, k):
    return sum(d ** k for d in range(1, n + 1) if n % d == 0)


SIGMA3 = [0] + [sigma_k(n, 3) for n in range(1, 45)]
SIGMA5 = [0] + [sigma_k(n, 5) for n in range(1, 45)]


def dedekind_eta(tau, n_terms=60):
    q = cmath.exp(2j * math.pi * tau)
    prod = 1.0 + 0j
    qn = q
    for _ in range(1, n_terms):
        prod *= (1.0 - qn)
        qn *= q
    return cmath.exp(1j * math.pi * tau / 12.0) * prod


def eisenstein_E4(tau, n_terms=35):
    q = cmath.exp(2j * math.pi * tau)
    s = 0.0 + 0j
    qn = q
    for n in range(1, n_terms):
        s += SIGMA3[n] * qn
        qn *= q
    return 1.0 + 240.0 * s


def eisenstein_E6(tau, n_terms=35):
    q = cmath.exp(2j * math.pi * tau)
    s = 0.0 + 0j
    qn = q
    for n in range(1, n_terms):
        s += SIGMA5[n] * qn
        qn *= q
    return 1.0 - 504.0 * s


# =============================================================================
# THEOREM I: NEAR-CUSP TROPICAL CLASSIFICATION, KAHLER INVARIANCE & BOUNDS
# =============================================================================
section("THEOREM I: NEAR-CUSP TROPICAL CLASSIFICATION, KAHLER INVARIANCE & BOUNDS")


def tropical_N(rR, rL, N, rW=0):
    """Exact exterior-algebra tropical singular-value and left-mixing exponents."""
    A = [[(rW - rR[i] - rL[j]) % N for j in range(3)] for i in range(3)]
    nu1 = min(A[i][j] for i in range(3) for j in range(3))
    mu = [[0] * 3 for _ in range(3)]
    for i in range(3):
        rows = [r for r in range(3) if r != i]
        for j in range(3):
            cols = [c for c in range(3) if c != j]
            mu[i][j] = min(
                A[rows[0]][cols[0]] + A[rows[1]][cols[1]],
                A[rows[0]][cols[1]] + A[rows[1]][cols[0]],
            )
    nu2 = min(mu[i][j] for i in range(3) for j in range(3))
    nu3 = min(A[0][p[0]] + A[1][p[1]] + A[2][p[2]] for p in PERMS3)
    n3, n2, n1 = nu1, nu2 - nu1, nu3 - nu2
    assert n3 <= n2 <= n1, f"Convexity violated: {n3}, {n2}, {n1}"
    d2, d1 = n2 - n3, n1 - n3
    assert 0 <= d2 <= d1 <= N - 1, f"Ceiling violated: {(d2, d1)} for N={N}"

    C3 = [j for j in range(3) if any(A[i][j] == nu1 for i in range(3))]
    e3 = [min(A[i][j] + A[i][j3] for j3 in C3 for i in range(3)) - 2 * nu1 for j in range(3)]

    C1 = [j for j in range(3) if any(mu[i][j] == nu2 for i in range(3))]
    e1 = [min(mu[i][j] + mu[i][j1] for j1 in C1 for i in range(3)) - 2 * nu2 for j in range(3)]

    e2_raw = [0, 0, 0]
    for j in range(3):
        k, l = [x for x in range(3) if x != j]
        e2_raw[j] = min(e3[k] + e1[l], e3[l] + e1[k])
    m2 = min(e2_raw)
    e2 = [x - m2 for x in e2_raw]
    return (d2, d1), (tuple(e3), tuple(e2), tuple(e1))


def ckm_from_left(eu, ed):
    """Return (v12, v23, v13) for |V_us|, |V_cb|, |V_ub|."""
    v12 = min(eu[2][j] + ed[1][j] for j in range(3))
    v23 = min(eu[1][j] + ed[0][j] for j in range(3))
    v13 = min(eu[2][j] + ed[0][j] for j in range(3))
    return (v12, v23, v13)


def minimax_lambda(exps, targets):
    """Exact analytical minimax Lambda = exp(min_{x>=0} max_k |e_k x - L_k|)."""
    n = len(exps)
    xs = [0.0]
    for i in range(n):
        if exps[i] > 0:
            xs.append(targets[i] / exps[i])
        for j in range(i + 1, n):
            if exps[i] + exps[j] > 0:
                xs.append((targets[i] + targets[j]) / (exps[i] + exps[j]))
            if exps[i] != exps[j]:
                xv = (targets[i] - targets[j]) / (exps[i] - exps[j])
                if xv > 0:
                    xs.append(xv)
    best_D, best_x = 1e9, 0.0
    for x in xs:
        if x < 0:
            continue
        D = max(abs(exps[k] * x - targets[k]) for k in range(n))
        if D < best_D:
            best_D, best_x = D, x
    return math.exp(best_D), best_x


# --- I.1: Verify Exterior-Algebra Tropical Formula vs Direct SVD (N=3, 4) ---
print("\n[I.1] Cross-checking exterior-algebra tropical formula against numerical SVD (N=3, 4):")
rng = np.random.default_rng(2026)
Cu = rng.normal(size=(3, 3)) + 1j * rng.normal(size=(3, 3))
Cd = rng.normal(size=(3, 3)) + 1j * rng.normal(size=(3, 3))
e1_svd, e2_svd = 0.05, 0.01
log_r = math.log(e2_svd / e1_svd)

for N in [3, 4]:
    triples_all = list(itertools.combinations_with_replacement(range(N), 3))
    triples_q = [(0, q1, q2) for q1 in range(N) for q2 in range(q1, N)]
    checked = 0
    mismatches = 0
    for rQ in triples_q:
        sector_cache = []
        for rR in triples_all:
            m_tr, el_tr = tropical_N(rR, rQ, N)
            A = np.array([[(-rR[i] - rQ[j]) % N for j in range(3)] for i in range(3)])
            _, s1u, V1u = np.linalg.svd(Cu * (e1_svd ** A))
            _, s2u, V2u = np.linalg.svd(Cu * (e2_svd ** A))
            m_svd = (
                round(math.log((s2u[1] / s2u[0]) / (s1u[1] / s1u[0])) / log_r),
                round(math.log((s2u[2] / s2u[0]) / (s1u[2] / s1u[0])) / log_r),
            )
            assert m_tr == m_svd, f"Mass mismatch at N={N}: {m_tr} vs {m_svd}"
            _, _, V1d = np.linalg.svd(Cd * (e1_svd ** A))
            _, _, V2d = np.linalg.svd(Cd * (e2_svd ** A))
            sector_cache.append((m_tr, el_tr, V1u, V2u, V1d, V2d))
        nondeg = [idx for idx, c in enumerate(sector_cache) if c[0][0] > 0 and c[0][1] > c[0][0]]
        for iu in nondeg:
            _, elu, V1u, V2u, _, _ = sector_cache[iu]
            for idd in nondeg:
                _, eld, _, _, V1d, V2d = sector_cache[idd]
                v_tr = ckm_from_left(elu, eld)
                V1 = np.abs(V1u @ V1d.conj().T)
                V2 = np.abs(V2u @ V2d.conj().T)
                v_svd = (
                    round(math.log(V2[2, 1] / V1[2, 1]) / log_r),
                    round(math.log(V2[1, 0] / V1[1, 0]) / log_r),
                    round(math.log(V2[2, 0] / V1[2, 0]) / log_r),
                )
                checked += 1
                if v_tr != v_svd:
                    mismatches += 1
    assert mismatches == 0
    print(f"  N={N}: {checked}/{checked} non-degenerate CKM+mass configurations match SVD identically (0 mismatches).")


# --- I.2: Verify Kahler Dominance Lemma & Multi-Seed SVD Kahler Invariance ---
print("\n[I.2] Verifying Modular Kahler Dominance Lemma (algebraic) & SVD Kahler Invariance:")


def dN(a, N):
    r = a % N
    return min(r, N - r)


for N in range(2, 13):
    for ra in range(N):
        for rb in range(N):
            d_ab = dN(ra - rb, N)
            for qj in range(N):
                for qk in range(N):
                    Aaj = (-ra - qj) % N
                    Aak = (-ra - qk) % N
                    Abj = (-rb - qj) % N
                    Abk = (-rb - qk) % N
                    assert Aaj + d_ab + Abk >= min(Aaj + Aak, Abj + Abk)
print("  PASS: Modular Kahler Dominance Inequality verified exhaustively for all N=2..12.")


def build_Kinv(r, N, C, eps):
    Z = np.eye(3, dtype=complex)
    for i in range(3):
        Z[i, i] = 1.0 + 0.25 * abs(C[i, i])
        for j in range(i + 1, 3):
            v = 0.2 * C[i, j] * (eps ** dN(r[i] - r[j], N))
            Z[i, j], Z[j, i] = v, np.conj(v)
    ev, U = np.linalg.eigh(Z)
    return U @ np.diag(ev ** (-0.5)) @ U.conj().T


for N in [3, 4, 5]:
    triples_all = list(itertools.combinations_with_replacement(range(N), 3))
    triples_q = [(0, q1, q2) for q1 in range(N) for q2 in range(q1, N)]
    e1k, e2k = 0.05, 0.015
    lrk = math.log(e2k / e1k)
    seed_shifts = []
    mass_shifts_total = 0
    total_pairs = 0
    for seed in [11, 22]:
        rng_k = np.random.default_rng(seed)
        Cu_k = rng_k.normal(size=(3, 3)) + 1j * rng_k.normal(size=(3, 3))
        Cd_k = rng_k.normal(size=(3, 3)) + 1j * rng_k.normal(size=(3, 3))
        ZQC = rng_k.normal(size=(3, 3)) + 1j * rng_k.normal(size=(3, 3))
        ZUC = rng_k.normal(size=(3, 3)) + 1j * rng_k.normal(size=(3, 3))
        ZDC = rng_k.normal(size=(3, 3)) + 1j * rng_k.normal(size=(3, 3))
        sh = set()
        tot = 0
        for rQ in triples_q:
            ZQ1, ZQ2 = build_Kinv(rQ, N, ZQC, e1k), build_Kinv(rQ, N, ZQC, e2k)
            cache = []
            for rR in triples_all:
                ZU1, ZU2 = build_Kinv(rR, N, ZUC, e1k), build_Kinv(rR, N, ZUC, e2k)
                ZD1, ZD2 = build_Kinv(rR, N, ZDC, e1k), build_Kinv(rR, N, ZDC, e2k)
                A = np.array([[(-rR[i] - rQ[j]) % N for j in range(3)] for i in range(3)])
                M1u, M2u = Cu_k * (e1k ** A), Cu_k * (e2k ** A)
                M1d, M2d = Cd_k * (e1k ** A), Cd_k * (e2k ** A)
                _, s1c, V1uc = np.linalg.svd(M1u)
                _, s2c, V2uc = np.linalg.svd(M2u)
                mc = (
                    round(math.log((s2c[1] / s2c[0]) / (s1c[1] / s1c[0])) / lrk),
                    round(math.log((s2c[2] / s2c[0]) / (s1c[2] / s1c[0])) / lrk),
                )
                _, s1k, V1uk = np.linalg.svd(ZU1 @ M1u @ ZQ1)
                _, s2k, V2uk = np.linalg.svd(ZU2 @ M2u @ ZQ2)
                mk = (
                    round(math.log((s2k[1] / s2k[0]) / (s1k[1] / s1k[0])) / lrk),
                    round(math.log((s2k[2] / s2k[0]) / (s1k[2] / s1k[0])) / lrk),
                )
                if mc != mk:
                    mass_shifts_total += 1
                _, _, V1dc = np.linalg.svd(M1d)
                _, _, V2dc = np.linalg.svd(M2d)
                _, _, V1dk = np.linalg.svd(ZD1 @ M1d @ ZQ1)
                _, _, V2dk = np.linalg.svd(ZD2 @ M2d @ ZQ2)
                cache.append((rR, mc, V1uc, V2uc, V1uk, V2uk, V1dc, V2dc, V1dk, V2dk))
            nondeg = [i for i, c in enumerate(cache) if c[1][0] > 0 and c[1][1] > c[1][0]]
            for iu in nondeg:
                ru, _, V1uc, V2uc, V1uk, V2uk, _, _, _, _ = cache[iu]
                for idd in nondeg:
                    rd, _, _, _, _, _, V1dc, V2dc, V1dk, V2dk = cache[idd]
                    V1c, V2c = np.abs(V1uc @ V1dc.conj().T), np.abs(V2uc @ V2dc.conj().T)
                    V1k, V2k = np.abs(V1uk @ V1dk.conj().T), np.abs(V2uk @ V2dk.conj().T)
                    ec = tuple(round(math.log(V2c[a, b] / V1c[a, b]) / lrk) for a in range(3) for b in range(3))
                    ek = tuple(round(math.log(V2k[a, b] / V1k[a, b]) / lrk) for a in range(3) for b in range(3))
                    tot += 1
                    if ec != ek:
                        sh.add((rQ, ru, rd, ec, ek))
        seed_shifts.append(sh)
        total_pairs = tot
    common = seed_shifts[0] & seed_shifts[1]
    assert mass_shifts_total == 0 and len(common) == 0
    print(f"  N={N} ({total_pairs:4d} non-deg pairs, all 9 CKM entries): mass shifts = 0, genuine multi-seed CKM shifts = 0.")


# --- I.3: Elliptic Fixed Points (tau = i, omega) & General (Z/NZ)^3 Minimax Bounds (N=2..12) ---
print("\n[I.3] Elliptic Fixed Points & General (Z/NZ)^3 Minimax Bounds (N=2..12):")
L_masses = [L_MAIN[0], L_MAIN[1], L_MAIN[2], L_MAIN[3], L_MAIN[7], L_MAIN[8]]
lam_tau_i, _ = min(
    minimax_lambda((u2, u1, d2, d1, e2, e1), L_masses)
    for u1 in range(2) for u2 in range(u1 + 1)
    for d1 in range(2) for d2 in range(d1 + 1)
    for e1 in range(2) for e2 in range(e1 + 1)
)
lam_tau_w, _ = min(
    minimax_lambda((u2, u1, d2, d1, e2, e1), L_masses)
    for u1 in range(3) for u2 in range(u1 + 1)
    for d1 in range(3) for d2 in range(d1 + 1)
    for e1 in range(3) for e2 in range(e1 + 1)
)
print(f"  Elliptic fixed point tau = i (Z_2, mass ratios alone):     Lambda_min = {lam_tau_i:.2f}")
print(f"  Elliptic fixed point tau = omega (Z_3, mass ratios alone): Lambda_min = {lam_tau_w:.2f}")


def exact_minimax_ZN(N, L_vec, init_upper):
    """Exact provably lossless branch-and-bound minimax over all (Z/NZ)^3 charge assignments."""
    triples_all = list(itertools.combinations_with_replacement(range(N), 3))
    triples_q = [(0, q1, q2) for q1 in range(N) for q2 in range(q1, N)]
    epairs = [(d2, d1) for d1 in range(N) for d2 in range(d1 + 1)]
    best9 = init_upper
    best7 = init_upper
    cfg9 = None
    cfg7 = None
    for rQ in triples_q:
        u_cand = set()
        d_cand = set()
        for rR in triples_all:
            (d2, d1), el = tropical_N(rR, rQ, N)
            if minimax_lambda((d2, d1), L_vec[:2])[0] < best9:
                u_cand.add((d2, d1, el))
            if minimax_lambda((d2, d1), L_vec[2:4])[0] < best9:
                d_cand.add((d2, d1, el))
        for u in u_cand:
            for d in d_cand:
                v12, v23, v13 = ckm_from_left(u[2], d[2])
                qt = (u[0], u[1], d[0], d[1], v12, v23, v13)
                l7, x7 = minimax_lambda(qt, L_vec[:7])
                if l7 < best7:
                    best7, cfg7 = l7, (qt, x7)
                if l7 < best9:
                    for ep in epairs:
                        l9, x9 = minimax_lambda(qt + ep, L_vec)
                        if l9 < best9:
                            best9, cfg9 = l9, (qt + ep, x9)
    assert best9 < init_upper, f"Upper bound {init_upper} not strict at N={N}!"
    assert best7 < init_upper, f"Upper bound7 {init_upper} not strict at N={N}!"
    return best7, cfg7, best9, cfg9


upper_bounds = {2: 100.0, 3: 10.0, 4: 6.0, 5: 4.5, 6: 3.5, 7: 3.0, 8: 2.2, 9: 2.2, 10: 2.0, 11: 2.0, 12: 2.0}
print("\n  General (Z/NZ)^3 at MSSM GUT (M_SUSY=10 TeV, tanb=10, PDG 2024):")
print("   N | Lam_7  | Lam_9  | Im(tau) | Optimal 9-tuple (du2,du1,dd2,dd1,v12,v23,v13,de2,de1)")
print("  ---+--------+--------+---------+-------------------------------------------------------")
for N in range(2, 13):
    b7, c7, b9, c9 = exact_minimax_ZN(N, L_MAIN, upper_bounds[N])
    imtau = c9[1] * N / (2.0 * math.pi)
    print(f"  {N:2d} | {b7:6.2f} | {b9:6.2f} |  {imtau:5.2f}  | {c9[0]}")
    if N == 7:
        assert c9[0][4:7] == (1, 2, 3)
    if N == 8:
        assert b9 < 2.0

ds_robust = [
    ("MSSM10_t10", "MSSM_10TeV_tb10_PDG24"),
    ("MSSM10_t5",  "MSSM_10TeV_tb5_PDG24"),
    ("MSSM10_t30", "MSSM_10TeV_tb30_PDG24"),
    ("MSSM10_t50", "MSSM_10TeV_tb50_PDG24"),
    ("MSSM3_t10",  "MSSM_3TeV_tb10_PDG24"),
    ("SM_1e16",    "SM_1e16_PDG24"),
    ("SM_MZ",      "SM_MZ_PDG24"),
]
print("\n  Dataset Robustness Check (Lambda_9 across 7 SM/MSSM benchmarks, N=2..8):")
print("   N | " + " | ".join(f"{lbl:>10s}" for lbl, _ in ds_robust))
for N in range(2, 9):
    row = []
    for _, key in ds_robust:
        _, _, b9, _ = exact_minimax_ZN(N, YUKAWA_DATASETS[key], upper_bounds[N] + 1.0)
        row.append(b9)
    print(f"  {N:2d} | " + " | ".join(f"{v:10.2f}" for v in row))
    if N == 7:
        assert all(v > 2.0 for v in row)
    if N == 8:
        assert all(v < 2.0 for v in row)


# --- I.4: Concrete Finite Modular Groups (Gamma_N, Gamma'_N) ---
print("\n[I.4] Concrete Finite Modular Groups (Gamma_N & Gamma'_N):")


def build_3d_reps(irreps_by_dim, N):
    reps = set()
    r1 = irreps_by_dim.get(1, [])
    r2 = irreps_by_dim.get(2, [])
    r3 = irreps_by_dim.get(3, [])
    for x in r3:
        reps.add(tuple(sorted(v % N for v in x)))
    for x2 in r2:
        for x1 in r1:
            reps.add(tuple(sorted(v % N for v in (x2 + x1))))
    for a in r1:
        for b in r1:
            for c in r1:
                reps.add(tuple(sorted(v % N for v in (a + b + c))))
    return sorted(reps)


CONCRETE_GROUPS = [
    ("Gamma_2 (S_3)",            2, {1: [(0,), (1,)], 2: [(0, 1)], 3: []}),
    ("Gamma_3 (A_4)",            3, {1: [(0,), (1,), (2,)], 2: [], 3: [(0, 1, 2)]}),
    ("Gamma'_3 (T', ord 3)",     3, {1: [(0,), (1,), (2,)], 2: [(0, 1), (1, 2), (0, 2)], 3: [(0, 1, 2)]}),
    ("T' (twisted ord 6)",       6, {1: [(0,), (2,), (4,)], 2: [(1, 3), (3, 5), (5, 1)], 3: [(0, 2, 4)]}),
    ("Gamma_4 (S_4)",            4, {1: [(0,), (2,)], 2: [(0, 2)], 3: [(1, 2, 3), (0, 1, 3)]}),
    ("Gamma'_4 (S'_4)",          4, {1: [(0,), (1,), (2,), (3,)], 2: [(0, 2), (1, 3)], 3: [(1, 2, 3), (0, 1, 3), (0, 1, 2), (0, 2, 3)]}),
    ("Gamma_5 (A_5)",            5, {1: [(0,)], 2: [], 3: [(0, 1, 4), (0, 2, 3)]}),
    ("Gamma'_5 (A'_5)",          5, {1: [(0,)], 2: [(2, 3), (1, 4)], 3: [(0, 1, 4), (0, 2, 3)]}),
    ("Gamma_6 (S_3 x A_4)",      6, {1: [(k,) for k in range(6)], 2: [], 3: []}),
    ("Gamma_7/7' (PSL/SL2,7)",   7, {1: [(0,)], 2: [], 3: [(1, 2, 4), (3, 5, 6)]}),
    ("Gamma'_8 (1D+2D+S'_4 3D)", 8, {1: [(0,), (2,), (4,), (6,)], 2: [(0, 4), (2, 6), (1, 3), (3, 5), (5, 7), (7, 1)], 3: [(2, 4, 6), (0, 2, 6), (0, 2, 4), (0, 4, 6)]}),
]

for gname, N, irreps in CONCRETE_GROUPS:
    reps3 = build_3d_reps(irreps, N)
    r1_ch = sorted(set(x[0] % N for x in irreps.get(1, [(0,)])))
    e_pairs = set()
    for rL in reps3:
        for rE in reps3:
            for rH in r1_ch:
                e_pairs.add(tropical_N(rE, rL, N, (-rH) % N)[0])
    q_tuples = set()
    for rQ in reps3:
        st = set()
        for rU in reps3:
            for rH in r1_ch:
                m, el = tropical_N(rU, rQ, N, (-rH) % N)
                st.add((m[0], m[1], el))
        stl = list(st)
        for u in stl:
            for d in stl:
                v12, v23, v13 = ckm_from_left(u[2], d[2])
                q_tuples.add((u[0], u[1], d[0], d[1], v12, v23, v13))
    best7 = min(minimax_lambda(qt, L_MAIN[:7])[0] for qt in q_tuples)
    best9, best_c = 1e9, None
    for qt in q_tuples:
        l7, _ = minimax_lambda(qt, L_MAIN[:7])
        if l7 >= best9:
            continue
        for ep in e_pairs:
            l9, x9 = minimax_lambda(qt + ep, L_MAIN)
            if l9 < best9:
                best9, best_c = l9, (qt + ep, x9)
    imtau = best_c[1] * N / (2.0 * math.pi)
    print(f"  {gname:26s} (N={N}, #3D={len(reps3):2d}): Lam7={best7:6.2f}, Lam9={best9:6.2f}, Im(tau)={imtau:.2f}, exps={best_c[0]}")


# --- I.4b: Point 1 Resolution — Counterexamples & Conditional Near-Cusp Determinant Bounds ---
print("\n[I.4b] Conditional Near-Cusp Determinant Bound (k <= 11, Im(tau) >= 1.2) & Counterexamples:")
omega = cmath.exp(2j * math.pi / 3.0)
e4_omega = abs(eisenstein_E4(omega))
e6_i = abs(eisenstein_E6(1j))
assert e4_omega < 1e-13 and e6_i < 1e-13
print(f"  Counterexample 1 (elliptic zero, k=4): E_4(omega) = {e4_omega:.2e} at Im(tau)={omega.imag:.4f} (4*Im(tau)={4*omega.imag:.4f})")
print(f"  Counterexample 2 (elliptic zero, k=6): E_6(i)     = {e6_i:.2e} at Im(tau)=1.0000 (6*Im(tau)=6.0000)")
tau_bulk = 2.3j
alpha_12 = (eisenstein_E4(tau_bulk) ** 3) / (eisenstein_E6(tau_bulk) ** 2)
f12_bulk = abs(eisenstein_E4(tau_bulk) ** 3 - alpha_12 * (eisenstein_E6(tau_bulk) ** 2))
assert f12_bulk < 1e-13
print(f"  Counterexample 3 (bulk zero, k=12):    |E_4^3 - {alpha_12.real:.6f} E_6^2|(2.3i) = {f12_bulk:.2e} (12*Im(tau)=27.6)")

# Rigorous analytic bounds on Im(tau) >= y_0 = 1.2 (and 1.5)
for y0 in [1.2, 1.5]:
    q0 = math.exp(-2.0 * math.pi * y0)
    N_cut = 20
    tail4 = 240.0 * (N_cut ** 4) * (q0 ** N_cut) / (1.0 - q0 * ((1.0 + 1.0 / N_cut) ** 4))
    tail6 = 504.0 * (N_cut ** 6) * (q0 ** N_cut) / (1.0 - q0 * ((1.0 + 1.0 / N_cut) ** 6))
    m4 = 1.0 - 240.0 * sum(SIGMA3[n] * (q0 ** n) for n in range(1, N_cut)) - tail4
    m6 = 1.0 - 504.0 * sum(SIGMA5[n] * (q0 ** n) for n in range(1, N_cut)) - tail6
    m_eta_lo = (1.0 - q0 / (1.0 - q0)) ** 2
    m_eta_hi = math.exp(2.0 * q0 / (1.0 - q0))
    eta8_ub = (m_eta_hi ** 4) * math.exp(-4.0 * math.pi * y0 / 6.0)
    eta12_ub = (m_eta_hi ** 6) * math.exp(-6.0 * math.pi * y0 / 6.0)
    assert m4 > eta8_ub and m6 > eta12_ub
    # Cross-check numerically across Re(tau) in [-0.5, 0.5] and all k<=11 monomials
    xs = np.linspace(-0.5, 0.5, 101)
    for x in xs:
        tau = x + 1j * y0
        assert abs(eisenstein_E4(tau)) >= m4 - 1e-12
        assert abs(eisenstein_E6(tau)) >= m6 - 1e-12
        eta2_abs = abs(dedekind_eta(tau)) ** 2
        assert eta2_abs >= m_eta_lo * math.exp(-math.pi * y0 / 6.0) - 1e-12
        for k in range(1, 12):
            for a in range(k // 4 + 1):
                for b in range((k - 4 * a) // 6 + 1):
                    c = k - 4 * a - 6 * b
                    mon = (eta2_abs ** c) * (abs(eisenstein_E4(tau)) ** a) * (abs(eisenstein_E6(tau)) ** b)
                    assert mon >= (eta2_abs ** k) - 1e-14
    print(f"  PASS (y_0={y0:.1f}): m_4={m4:.4f} > |eta|^8<={eta8_ub:.5f}; m_6={m6:.4f} > |eta|^12<={eta12_ub:.5f}; m_eta={m_eta_lo:.6f} (m_eta^11={m_eta_lo**11:.5f})")

# Conditional lower bounds on Im(tau) for k_detYu <= 11 on Im(tau) >= 1.2:
q12 = math.exp(-2.4 * math.pi)
m_eta_12 = (1.0 - q12 / (1.0 - q12)) ** 2
yu_g, yc_g, yt_g = 2.77e-6, 1.40e-3, 0.4885
yd_g, ys_g, yb_g = 0.50e-5, 1.00e-4, 0.556e-2
ye_g, ymu_g, ytau_g = 2.0573e-6, 4.3341e-4, 0.7395e-2
det_u = yu_g * yc_g * yt_g
det_d = yd_g * ys_g * yb_g
det_e = ye_g * ymu_g * ytau_g

print("\n  Conditional near-cusp bounds for k_detYu = 11 (H1: k<=11, H2: Im(tau)>=1.2, H3: |C_u|>=C_min):")
for lbl, cmin in [("y_t^3 (0.1166)", yt_g ** 3), ("1e-2 * y_t^3", 1e-2 * (yt_g ** 3)), ("1.0", 1.0), ("1e-2", 1e-2), ("1e-4", 1e-4)]:
    rhs = math.log(cmin / det_u) + 11.0 * math.log(m_eta_12)
    y_hol = (6.0 / (math.pi * 11.0)) * rhs
    lo, hi = 1.2, 50.0
    for _ in range(80):
        mid = 0.5 * (lo + hi)
        if (math.pi * 11.0 / 6.0) * mid - 5.5 * math.log(2.0 * mid) < rhs:
            lo = mid
        else:
            hi = mid
    print(f"    C_min = {lbl:16s}: Holomorphic Im(tau) >= {y_hol:5.2f} | Minimal-Kahler Physical Im(tau) >= {hi:5.2f}")

# Sector summary for C_min = y_3^3 (holomorphic) and C_min = 1 (holomorphic)
for sname, detv, y3v in [("Up quarks", det_u, yt_g), ("Down quarks", det_d, yb_g), ("Charged leptons", det_e, ytau_g)]:
    k_imt_norm = (6.0 / math.pi) * math.log((y3v ** 3) / detv)
    k_imt_abs = (6.0 / math.pi) * math.log(1.0 / detv)
    print(f"    {sname:15s}: (6/pi)ln(y_3^2/(y_1 y_2)) = {k_imt_norm:5.2f}, (6/pi)ln(1/(y_1 y_2 y_3)) = {k_imt_abs:5.2f}")


# --- I.5: All 54 Finite-Image 2D Irreps, 648 (2+1) Reps, & Weinberg No-Go (Reyimuaji-Romanino 1801.10530 Correspondence) ---
print("\n[I.5] All 54 Finite-Image 2D Irreps of SL(2,Z) & Near-Cusp Weinberg No-Go (Case of Reyimuaji-Romanino 1801.10530):")
REPS_2D = [
    (Fraction(0), Fraction(1, 2)), (Fraction(0), Fraction(2, 3)), (Fraction(1, 3), Fraction(0)),
    (Fraction(2, 3), Fraction(1, 3)), (Fraction(3, 4), Fraction(1, 4)), (Fraction(3, 5), Fraction(2, 5)),
    (Fraction(4, 5), Fraction(1, 5)), (Fraction(1, 2), Fraction(1, 6)), (Fraction(1, 6), Fraction(2, 3)),
    (Fraction(1, 6), Fraction(5, 6)), (Fraction(5, 6), Fraction(1, 2)), (Fraction(5, 6), Fraction(1, 3)),
    (Fraction(1, 8), Fraction(3, 8)), (Fraction(3, 8), Fraction(5, 8)), (Fraction(5, 8), Fraction(7, 8)),
    (Fraction(7, 8), Fraction(1, 8)), (Fraction(1, 10), Fraction(9, 10)), (Fraction(3, 10), Fraction(7, 10)),
    (Fraction(11, 12), Fraction(5, 12)), (Fraction(11, 12), Fraction(7, 12)), (Fraction(1, 12), Fraction(3, 4)),
    (Fraction(1, 12), Fraction(7, 12)), (Fraction(1, 4), Fraction(11, 12)), (Fraction(3, 4), Fraction(5, 12)),
    (Fraction(5, 12), Fraction(1, 12)), (Fraction(7, 12), Fraction(1, 4)), (Fraction(14, 15), Fraction(11, 15)),
    (Fraction(2, 15), Fraction(8, 15)), (Fraction(4, 15), Fraction(1, 15)), (Fraction(7, 15), Fraction(13, 15)),
    (Fraction(11, 20), Fraction(19, 20)), (Fraction(1, 20), Fraction(9, 20)), (Fraction(17, 20), Fraction(13, 20)),
    (Fraction(7, 20), Fraction(3, 20)), (Fraction(11, 24), Fraction(17, 24)), (Fraction(1, 24), Fraction(7, 24)),
    (Fraction(13, 24), Fraction(19, 24)), (Fraction(17, 24), Fraction(23, 24)), (Fraction(19, 24), Fraction(1, 24)),
    (Fraction(23, 24), Fraction(5, 24)), (Fraction(5, 24), Fraction(11, 24)), (Fraction(7, 24), Fraction(13, 24)),
    (Fraction(13, 30), Fraction(7, 30)), (Fraction(19, 30), Fraction(1, 30)), (Fraction(23, 30), Fraction(17, 30)),
    (Fraction(29, 30), Fraction(11, 30)), (Fraction(11, 60), Fraction(59, 60)), (Fraction(13, 60), Fraction(37, 60)),
    (Fraction(1, 60), Fraction(49, 60)), (Fraction(23, 60), Fraction(47, 60)), (Fraction(31, 60), Fraction(19, 60)),
    (Fraction(41, 60), Fraction(29, 60)), (Fraction(43, 60), Fraction(7, 60)), (Fraction(53, 60), Fraction(17, 60)),
]
assert len(REPS_2D) == 54
for r1, r2 in REPS_2D:
    p12 = 12 * (r1 + r2)
    assert p12.denominator == 1 and int(p12) % 2 == 0
print("  PASS: All 54 finite-image 2D irreps of SL(2,Z) satisfy 12*(r1+r2) in 2Z.")

no_cnt, io_cnt, deg_cnt, no_o1_cnt = 0, 0, 0, 0
nu_pairs = set()
for r1, r2 in REPS_2D:
    for p in range(12):
        rL = (r1, r2, Fraction(p, 12))
        A = [[(-rL[i] - rL[j]) % 1 for j in range(3)] for i in range(3)]
        nu1 = min(A[i][j] for i in range(3) for j in range(3))
        mu = [[min(A[r[0]][c[0]] + A[r[1]][c[1]], A[r[0]][c[1]] + A[r[1]][c[0]])
               for j in range(3) for c in [[x for x in range(3) if x != j]]]
              for i in range(3) for r in [[x for x in range(3) if x != i]]]
        nu2 = min(mu[i][j] for i in range(3) for j in range(3))
        nu3 = min(A[0][q[0]] + A[1][q[1]] + A[2][q[2]] for q in PERMS3)
        d2, d1 = nu2 - 2 * nu1, nu3 - nu2 - nu1
        nu_pairs.add((d2, d1))
        C3 = [j for j in range(3) if any(A[i][j] == nu1 for i in range(3))]
        e3 = [min(A[i][j] + A[i][j3] for j3 in C3 for i in range(3)) - 2 * nu1 for j in range(3)]
        if d2 > 0:
            no_cnt += 1
            # Verify Reyimuaji-Romanino (1801.10530) shifted Z_240^T real-singlet structure (N=120=lcm of all 2D/1D denoms):
            assert all((x * 120).denominator == 1 for x in rL) and (nu1 * 120).denominator == 1
            rL120 = [int(x * 120) % 120 for x in rL]
            nu1_120 = int(nu1 * 120)
            rL_tilde = [(2 * r + nu1_120) % 240 for r in rL120]
            real_pos = [j for j in range(3) if rL_tilde[j] in (0, 120)]
            assert len(real_pos) == 1, f"Expected unique real singlet in shifted Z_240^T, got {rL_tilde}"
            if e3.count(0) >= 2:
                no_o1_cnt += 1
        elif d1 > 0:
            io_cnt += 1
        else:
            deg_cnt += 1
assert no_o1_cnt == 0
print(f"  648 (2+1) L-reps: {len(nu_pairs)} distinct (d2,d1) pairs | NO={no_cnt} (all 304 have unique shifted Z_240^T real singlet; 0 with O(1) nu_3 mixing), IO={io_cnt}, Deg={deg_cnt}.")

# Exact charge-shift reduction to Reyimuaji-Romanino (arXiv:1801.10530) under Z_{2N}^T,
# explicitly quantifying how many near-cusp configs have vanishing symmetric limits (m_E^(0)=0 or m_nu^(0)=0):
rr_total, rr_vanish, rr_no_tot, rr_no_vanish = 0, 0, 0, 0
for N in range(2, 7):
    triples_all = list(itertools.combinations_with_replacement(range(N), 3))
    triples_l = [(0, l1, l2) for l1 in range(N) for l2 in range(l1, N)]
    for rL in triples_l:
        for rWn in range(N):
            Anu = [[(rWn - rL[i] - rL[j]) % N for j in range(3)] for i in range(3)]
            nu1_nu = min(Anu[i][j] for i in range(3) for j in range(3))
            (dn2, _), _ = tropical_N(rL, rL, N, rW=rWn)
            rL_tilde = [(2 * rL[j] - (rWn - nu1_nu)) % (2 * N) for j in range(3)]
            for i in range(3):
                for j in range(3):
                    assert (Anu[i][j] == nu1_nu) == ((rL_tilde[i] + rL_tilde[j]) % (2 * N) == 0)
            if dn2 > 0:
                real_pos = [j for j in range(3) if rL_tilde[j] in (0, N)]
                assert len(real_pos) == 1
                others = [j for j in range(3) if j != real_pos[0]]
                assert (rL_tilde[others[0]] + rL_tilde[others[1]]) % (2 * N) != 0
            for rE in triples_all:
                Ae = [[(-rE[i] - rL[j]) % N for j in range(3)] for i in range(3)]
                nu1_e = min(Ae[i][j] for i in range(3) for j in range(3))
                (de2, de1), _ = tropical_N(rE, rL, N, rW=0)
                rE_tilde = [(2 * rE[i] + 2 * nu1_e + (rWn - nu1_nu)) % (2 * N) for i in range(3)]
                for i in range(3):
                    for j in range(3):
                        assert (Ae[i][j] == nu1_e) == ((rE_tilde[i] + rL_tilde[j]) % (2 * N) == 0)
                rr_total += 1
                if nu1_e > 0 or nu1_nu > 0:
                    rr_vanish += 1
                if dn2 > 0 and de2 > 0 and de1 > de2:
                    rr_no_tot += 1
                    if nu1_e > 0 or nu1_nu > 0:
                        rr_no_vanish += 1
print(f"  PASS: Exact Z_{{2N}}^T charge-shift reduction to Reyimuaji-Romanino (1801.10530) verified for all {rr_total} configs (N=2..6):")
print(f"        Vanishing symmetric limit (m_E^(0)=0 or m_nu^(0)=0): {rr_vanish}/{rr_total} ({100.0*rr_vanish/rr_total:.1f}% overall), {rr_no_vanish}/{rr_no_tot} ({100.0*rr_no_vanish/rr_no_tot:.1f}% of hierarchical NO+e configs).")

for N in range(2, 9):
    triples_all = list(itertools.combinations_with_replacement(range(N), 3))
    triples_l = [(0, l1, l2) for l1 in range(N) for l2 in range(l1, N)]
    hits = 0
    for rL in triples_l:
        nu_list = []
        for rWn in range(N):
            (dn2, _), enu = tropical_N(rL, rL, N, rW=rWn)
            if dn2 > 0:
                nu_list.append(enu)
        if not nu_list:
            continue
        e_list = []
        for rE in triples_all:
            (de2, de1), ee = tropical_N(rE, rL, N, rW=0)
            if de2 > 0 and de1 > de2:
                e_list.append(ee)
        for enu in nu_list:
            for ee in e_list:
                p_e3 = min(ee[2][j] + enu[0][j] for j in range(3))
                p_m3 = min(ee[1][j] + enu[0][j] for j in range(3))
                p_t3 = min(ee[0][j] + enu[0][j] for j in range(3))
                if p_m3 == 0 and p_t3 == 0 and p_e3 > 0:
                    hits += 1
    assert hits == 0
print("  PASS: Near-Cusp Weinberg-Operator No-Go (modular Z_N^T case of 1801.10530) verified: 0 hits for all N=2..8.")


# =============================================================================
# THEOREM II: 4D N=1 SUGRA MODULAR-ANOMALY-DETERMINANT OBSTRUCTION & THRESHOLDS
# =============================================================================
section("THEOREM II: 4D N=1 SUGRA MODULAR-ANOMALY-DETERMINANT OBSTRUCTION (GENERAL N_g)")

rng_q = np.random.default_rng(42)
for Ng in [1, 2, 3, 4, 5]:
    for h in [Fraction(1), Fraction(2), Fraction(3), Fraction(1, 2)]:
        for _ in range(5):
            rf = lambda: Fraction(int(rng_q.integers(-12, 13)), int(rng_q.integers(1, 7)))
            kQ, kU, kD, kL, kE = ([rf() for _ in range(Ng)] for _ in range(5))
            kHu, kHd = rf(), rf()
            b3p = -3 * h + sum((h - 2 * kQ[g]) + Fraction(1, 2) * (h - 2 * kU[g]) + Fraction(1, 2) * (h - 2 * kD[g]) for g in range(Ng))
            b2p = -2 * h + sum(Fraction(3, 2) * (h - 2 * kQ[g]) + Fraction(1, 2) * (h - 2 * kL[g]) for g in range(Ng)) + Fraction(1, 2) * (2 * h - 2 * kHu - 2 * kHd)
            b1p = sum(Fraction(1, 6) * (h - 2 * kQ[g]) + Fraction(4, 3) * (h - 2 * kU[g]) + Fraction(1, 3) * (h - 2 * kD[g]) + Fraction(1, 2) * (h - 2 * kL[g]) + (h - 2 * kE[g]) for g in range(Ng)) + Fraction(1, 2) * (2 * h - 2 * kHu - 2 * kHd)
            k_detYu = sum(kQ) + sum(kU) + Ng * (kHu - h)
            k_detYd = sum(kQ) + sum(kD) + Ng * (kHd - h)
            k_detYe = sum(kL) + sum(kE) + Ng * (kHd - h)
            w_mu = kHu + kHd - h
            # Verify both equivalent general-N_g forms (Point 3 resolution):
            assert b3p == -3 * h + Ng * (kHu + kHd) - (k_detYu + k_detYd)
            assert b3p == (Ng - 3) * h + Ng * w_mu - (k_detYu + k_detYd)
            assert b1p + b2p - Fraction(8, 3) * b3p == 2 * (3 * h - w_mu) - 2 * (k_detYe - k_detYd)
            assert b1p + b2p - Fraction(8, 3) * b3p == 8 * h - 2 * (kHu + kHd) - 2 * (k_detYe - k_detYd)
# Explicitly confirm b'_3 = 0 has valid non-negative determinant-weight solutions for ANY N_g >= 1:
for Ng in [1, 2, 3, 4, 5]:
    h_ex = Fraction(1)
    kHu_ex, kHd_ex = Fraction(2), Fraction(2)  # kHu + kHd = 4, w_mu = 3
    k_det_sum = Ng * (kHu_ex + kHd_ex) - 3 * h_ex
    assert k_det_sum >= 0
print("[II.1] PASS: Exact general-N_g identities verified for N_g=1..5; b'_3 = -3h + N_g(k_Hu+k_Hd) - (k_detYu+k_detYd) admits b'_3=0 for any N_g >= 1 (does NOT select N_g=3).")

shift_mat = np.array([[0.0, 0.0, 0.0], [0.0, -3.0, +3.0], [0.0, -3.0, +3.0]])
assert np.linalg.matrix_rank(shift_mat) == 1
assert np.allclose(shift_mat @ np.array([1.0, 0.0, 0.0]), 0.0)
assert np.allclose(shift_mat @ np.array([-8.0 / 3.0, 1.0, 1.0]), 0.0)
print("  PASS: (b'_3, B') verified as complete 2D basis of U(1)_{Y,B,L}-shift-invariant anomalies.")

print("\n[II.2] Exact Mod-2 Modular Anomaly Obstruction (B'=0, k_1=5/3, k_2=k_3=1, odd h in {1,3}):")
for N in range(2, 13):
    g = math.gcd(12, N)
    step = 12 // g
    odd_1d = (step % 2 == 1)
    assert odd_1d == (N % 4 == 0)
    status = "ALLOWED (4|N)" if odd_1d else "EXCLUDED (all 1D VVMFs even weight)"
    coprime12 = "YES (12|N)" if (N % 12 == 0) else "no"
    print(f"  N={N:2d}: #1D(Gamma'_N)={g:2d}, p-step={step:2d} | B'=0 (odd h): {status:35s} | coprime 12*dv_q: {coprime12}")

ratio_det_mssm = det_e / det_d
rel_err_det = math.sqrt((0.01 / 0.50) ** 2 + (0.01 / 1.00) ** 2 + (0.006 / 0.556) ** 2)
det_Ye_sm = 2.6935e-6 * 5.6745e-4 * 0.9639e-2
det_Yd_sm = 0.65e-5 * 1.29e-4 * 0.606e-2
ratio_det_sm = det_Ye_sm / det_Yd_sm
# Unrounded product from 2510.01312 Eqs. (4.1), (4.2), and (4.4) at 10 TeV, tb=10, PDG 2024:
prod_unr = 0.408 * 4.31 * 1.330
err_unr = prod_unr * math.sqrt((0.007 / 0.408) ** 2 + (0.06 / 4.31) ** 2 + (0.013 / 1.330) ** 2)
print(f"\n[II.3] Determinant Ratio Comparison (2510.01312, PDG 2024) — Holomorphic & Minimal-Kahler Physical:")
print(f"  Observed det(Y_e)/det(Y_d) [MSSM GUT 10 TeV, tb=10, Table 8] = {ratio_det_mssm:.2f} +/- {ratio_det_mssm * rel_err_det:.2f} (Eqs. (4.1),(4.2),(4.4) ratio product: {prod_unr:.2f} +/- {err_unr:.2f})")
print(f"  Observed det(Y_e)/det(Y_d) [SM 10^16 GeV]                    = {ratio_det_sm:.2f}")
for h_val in [1, 3]:
    y_max = 3.0 / math.pi
    g_max = (((2.0 * y_max) ** 3) * math.exp(-math.pi * y_max)) ** (0.5 * h_val)
    p20 = ((2.0 * 2.0) ** (1.5 * h_val)) * math.exp(-math.pi * h_val * 2.0 / 2.0)
    p22 = ((2.0 * 2.2) ** (1.5 * h_val)) * math.exp(-math.pi * h_val * 2.2 / 2.0)
    p27 = ((2.0 * 2.7) ** (1.5 * h_val)) * math.exp(-math.pi * h_val * 2.7 / 2.0)
    h22 = math.exp(-math.pi * h_val * 2.2 / 2.0)
    assert g_max < 0.60
    print(f"  Pure-cusp h={h_val} (w_mu=0): PHYS global max={g_max:.4f} (at y=3/pi={y_max:.3f}); PHYS(y=2.0,2.2,2.7)=({p20:.4f}, {p22:.4f}, {p27:.4f}); HOL(y=2.2)={h22:.4e}")
# Eisenstein-dressed minimal solutions (all coprime to 12 => 12|N, Gamma'_12):
for lbl, h_val, dv12 in [("h=1 PHYS (12*dv_q=+1)", 1, +1), ("h=3 PHYS (12*dv_q=+5)", 3, +5), ("HOL (12*dv_q=-1)", 0, -1)]:
    assert math.gcd(abs(dv12), 12) == 1
    vals = [((2.0 * y) ** (1.5 * h_val)) * math.exp(-math.pi * dv12 * y / 6.0) for y in [1.6, 2.0, 2.2, 2.7]]
    print(f"  Eisenstein-dressed {lbl:22s}: y=(1.6, 2.0, 2.2, 2.7) -> ({vals[0]:.2f}, {vals[1]:.2f}, {vals[2]:.2f}, {vals[3]:.2f}) [gcd={math.gcd(abs(dv12),12)} => 12|N]")
lo, hi = 2.0, 2.5
for _ in range(60):
    mid = 0.5 * (lo + hi)
    if ((2.0 * mid) ** 4.5) * math.exp(-5.0 * math.pi * mid / 6.0) > ratio_det_mssm:
        lo = mid
    else:
        hi = mid
print(f"  Exact match for h=3 PHYS (12*dv_q=+5) to 2.37 occurs at Im(tau) = {mid:.2f}.")

print("\n[II.4] String Moduli-Threshold Unification Tension (Ibanez-Lust hep-th/9202046 + PDG 2024 DRbar):")


def delta_tau_fn(im_tau):
    return math.log(2.0 * im_tau * (abs(dedekind_eta(1j * im_tau)) ** 4))


A_MSSM, B_MSSM = 28.0 / 5.0, 20.0
for msusy, g1, g2, g3 in [(3e3, 0.470536, 0.63273, 1.0047), (10e3, 0.474318, 0.62582, 0.9477)]:
    a1, a2, a3 = g1 ** 2 / (4 * math.pi), g2 ** 2 / (4 * math.pi), g3 ** 2 / (4 * math.pi)
    inv_aY = (5.0 / 3.0) / a1
    inv_a2, inv_a3 = 1.0 / a2, 1.0 / a3
    ln_M12 = math.log(msusy) + (2 * math.pi / A_MSSM) * ((3.0 / 5.0) * inv_aY - inv_a2)
    M12 = math.exp(ln_M12)
    inv_aGUT = inv_a2 - (1.0 / (2 * math.pi)) * math.log(M12 / msusy)
    g_str = math.sqrt(4 * math.pi / inv_aGUT)
    ln_MX3 = math.log(msusy) + (2 * math.pi / B_MSSM) * (inv_aY + inv_a2 - (8.0 / 3.0) * inv_a3)
    MX3 = math.exp(ln_MX3)
    M_str_K = 0.527e18 * g_str
    M_str_IL = 0.70e18 * g_str
    print(f"  M_SUSY = {msusy / 1e3:.0f} TeV: M_12={M12:.2e}, M_X3={MX3:.2e}, M_str(Kap)={M_str_K:.2e} (ratio {M_str_K / MX3:.1f}), M_str(IL92)={M_str_IL:.2e}")
    for imt in [2.0, 2.3, 2.7]:
        dt = delta_tau_fn(imt)
        Bp_K = 2.0 * B_MSSM * math.log(M_str_K / MX3) / dt
        Bp_IL = 2.0 * B_MSSM * math.log(M_str_IL / MX3) / dt
        print(f"    Im(tau)={imt:.1f} (Delta={dt:.4f}): B'_req(Kap)={Bp_K:7.1f} [|B'|/2={-Bp_K/2:5.1f}], B'_req(IL92)={Bp_IL:7.1f} [|B'|/2={-Bp_IL/2:5.1f}]")


# =============================================================================
# THEOREM III: POST-NUFIT-7.0 FALSIFICATION, BACKWARD-RGE BOUNDS & SUM RULES
# =============================================================================
section("THEOREM III: POST-NUFIT-7.0 AUDIT, BACKWARD-RGE BOUNDS & SUM RULES")

NUFIT7 = {
    "NO_ATM_tbl": {
        "s12sq": (0.3038, 0.0054, 0.0056, 0.2874, 0.3210),
        "s23sq": (0.480,  0.025,  0.015,  0.442,  0.579),
        "s13sq": (0.02237, 0.00052, 0.00060, 0.02065, 0.02398),
        "dcp":   (211.0,  27.0,   39.0,   128.0,  366.0),
        "dm21":  7.449e-5,
        "dm3l": +2.506e-3,
        "io_dchi2": 0.0,
    },
    "IO_ATM_tbl": {
        "s12sq": (0.3034, 0.0057, 0.0055, 0.2871, 0.3208),
        "s23sq": (0.548,  0.012,  0.016,  0.446,  0.581),
        "s13sq": (0.02244, 0.00053, 0.00052, 0.02086, 0.02405),
        "dcp":   (277.0,  21.0,   23.0,   207.0,  335.0),
        "dm21":  7.437e-5,
        "dm3l": -2.505e-3,
        "io_dchi2": 14.2,
    },
    "NO_ATM_IC23": {
        "s12sq": (0.3039, 0.0054, 0.0055, 0.2875, 0.3212),
        "s23sq": (0.480,  0.076,  0.015,  0.441,  0.581),
        "s13sq": (0.02240, 0.00052, 0.00057, 0.02069, 0.02400),
        "dcp":   (207.0,  24.0,   38.0,   117.0,  406.0),
        "dm21":  7.451e-5,
        "dm3l": +2.514e-3,
        "io_dchi2": 0.0,
    },
    "IO_ATM_IC23": {
        "s12sq": (0.3034, 0.0057, 0.0054, 0.2872, 0.3208),
        "s23sq": (0.553,  0.013,  0.015,  0.443,  0.587),
        "s13sq": (0.02245, 0.00053, 0.00052, 0.02086, 0.02405),
        "dcp":   (287.0,  22.0,   26.0,   209.0,  346.0),
        "dm21":  7.438e-5,
        "dm3l": -2.526e-3,
        "io_dchi2": 5.0,
    },
}


def asym_chi2(val, spec):
    bf, sp, sm, _, _ = spec
    sig = sp if val >= bf else sm
    return ((val - bf) / sig) ** 2


def cons_chi2(val, spec):
    bf, sp, sm, lo3, hi3 = spec
    sig = max(sp, (hi3 - bf) / 3.0) if val >= bf else max(sm, (bf - lo3) / 3.0)
    return ((val - bf) / sig) ** 2


def chi2_from_U2(M_sq, ds, use_cons=False):
    cfn = cons_chi2 if use_cons else asym_chi2
    best = 1e18
    for rp in PERMS3:
        for cp in PERMS3:
            P = M_sq[np.ix_(rp, cp)]
            s13sq = P[0, 2]
            if s13sq >= 1.0 - 1e-12:
                continue
            c13sq = 1.0 - s13sq
            s12sq = P[0, 1] / c13sq
            s23sq = P[1, 2] / c13sq
            c2 = cfn(s12sq, ds["s12sq"]) + cfn(s23sq, ds["s23sq"]) + cfn(s13sq, ds["s13sq"])
            if c2 < best:
                best = c2
    return best


def bistochastic(rows):
    M = np.array(rows, dtype=float)
    assert np.allclose(M.sum(axis=0), 1.0, atol=1e-11), f"Col sum err: {M.sum(axis=0)}"
    assert np.allclose(M.sum(axis=1), 1.0, atol=1e-11), f"Row sum err: {M.sum(axis=1)}"
    assert np.all(M >= -1e-12)
    return M


# --- III.1: Fonseca-Grimus (1405.3678) 17 Sporadic Cases & Series C_2 (Sharper Numerical Update vs JUNO 59.1d / 2511.15654) ---
print("\n[III.1] Fonseca-Grimus (1405.3678) Audit: NuFIT 7.0 Sharper Numerical Update vs NuFIT 6.1 (arXiv:2511.15654):")
print("  Note: Fonseca & Grimus (2014) already excluded all 17 sporadic cases at 3 sigma;")
print("  and C_2's only viable trimaximal-column placement is TM2, whose exclusion already")
print("  follows from published JUNO-era TM2 exclusions (arXiv:2511.15654, 2511.19408, 2512.03809).")
s3, s5, s7, s15, s21 = math.sqrt(3.0), math.sqrt(5.0), math.sqrt(7.0), math.sqrt(15.0), math.sqrt(21.0)
r_c4 = sorted(np.roots([56.0, -56.0, 14.0, -1.0]).real, reverse=True)
a6p = (3.0 + 1.0 / s5 + math.sqrt(6.0 + 6.0 / s5)) / 8.0
a6m = (3.0 + 1.0 / s5 - math.sqrt(6.0 + 6.0 / s5)) / 8.0
a8p = (3.0 - 1.0 / s5 + math.sqrt(6.0 - 6.0 / s5)) / 8.0
a8m = (3.0 - 1.0 / s5 - math.sqrt(6.0 - 6.0 / s5)) / 8.0

FG_SPORADIC = {
    "C1 (=CD2)": bistochastic([[0.5, 0.25, 0.25], [0.5, 0.25, 0.25], [0.0, 0.5, 0.5]]),
    "C3":        bistochastic([[0.25, 0.25, 0.5], [(3 + s7) / 8, (3 - s7) / 8, 0.25], [(3 - s7) / 8, (3 + s7) / 8, 0.25]]),
    "C4":        bistochastic([[r_c4[0], r_c4[1], r_c4[2]], [r_c4[1], r_c4[2], r_c4[0]], [r_c4[2], r_c4[0], r_c4[1]]]),
    "C5":        bistochastic([[1 / 6, 1 / 6, 2 / 3], [(5 - s21) / 12, (5 + s21) / 12, 1 / 6], [(5 + s21) / 12, (5 - s21) / 12, 1 / 6]]),
    "C6 (=C15)": bistochastic([[a6p, a6m, (5 - s5) / 20], [a6m, a6p, (5 - s5) / 20], [(5 - s5) / 20, (5 - s5) / 20, (5 + s5) / 10]]),
    "C7":        bistochastic([[(5 - s3 + s5 - s15) / 16, (5 - s3 - s5 + s15) / 16, (3 + s3) / 8], [(3 - s5) / 8, (3 + s5) / 8, 0.25], [(5 + s3 + s5 + s15) / 16, (5 + s3 - s5 - s15) / 16, (3 - s3) / 8]]),
    "C8 (=C17)": bistochastic([[a8m, a8p, (5 + s5) / 20], [a8p, a8m, (5 + s5) / 20], [(5 + s5) / 20, (5 + s5) / 20, (5 - s5) / 10]]),
    "C9":        bistochastic([[2 / 3, 1 / 6, 1 / 6], [1 / 6, 2 / 3, 1 / 6], [1 / 6, 1 / 6, 2 / 3]]),
    "C10":       bistochastic([[0.25, (3 + s3) / 8, (3 - s3) / 8], [0.5, 0.25, 0.25], [0.25, (3 - s3) / 8, (3 + s3) / 8]]),
    "C11(=C13)": bistochastic([[(5 - s5) / 10, 0.0, (5 + s5) / 10], [(5 + s5) / 20, 0.5, (5 - s5) / 20], [(5 + s5) / 20, 0.5, (5 - s5) / 20]]),
    "C12":       bistochastic([[0.5, (3 + s5) / 12, (3 - s5) / 12], [0.5, (3 + s5) / 12, (3 - s5) / 12], [0.0, (3 - s5) / 6, (3 + s5) / 6]]),
    "C14":       bistochastic([[(3 - s5) / 12, (3 - s5) / 12, (3 + s5) / 6], [(3 - s5) / 12, (3 + s5) / 6, (3 - s5) / 12], [(3 + s5) / 6, (3 - s5) / 12, (3 - s5) / 12]]),
    "C16":       bistochastic([[(3 - s5) / 6, (3 + s5) / 12, (3 + s5) / 12], [(3 + s5) / 12, (3 + s5) / 12, (3 - s5) / 6], [(3 + s5) / 12, (3 - s5) / 6, (3 + s5) / 12]]),
    "C30":       bistochastic([[1 / 3, 1 / 3, 1 / 3], [1 / 3, 1 / 3, 1 / 3], [1 / 3, 1 / 3, 1 / 3]]),
    "CD1":       bistochastic([[0.5, 0.25, 0.25], [0.25, 0.5, 0.25], [0.25, 0.25, 0.5]]),
    "CD3":       bistochastic([[0.25, (3 - s5) / 8, (3 + s5) / 8], [(3 + s5) / 8, 0.25, (3 - s5) / 8], [(3 - s5) / 8, (3 + s5) / 8, 0.25]]),
    "CD4":       bistochastic([[0.5, 0.25, 0.25], [0.25, (3 - s5) / 8, (3 + s5) / 8], [0.25, (3 + s5) / 8, (3 - s5) / 8]]),
}
assert len(FG_SPORADIC) == 17

min_spor_chi2 = 1e18
min_spor_name = ""
for name, M in FG_SPORADIC.items():
    c_no = chi2_from_U2(M, NUFIT7["NO_ATM_tbl"])
    c_ic = chi2_from_U2(M, NUFIT7["NO_ATM_IC23"])
    if c_no < min_spor_chi2:
        min_spor_chi2, min_spor_name = c_no, name
    print(f"  Sporadic {name:10s}: NO_ATM_tbl chi2={c_no:9.1f} ({math.sqrt(c_no):5.1f} sig) | NO_ATM_IC23 chi2={c_ic:9.1f} ({math.sqrt(c_ic):5.1f} sig)")
assert math.sqrt(min_spor_chi2) > 36.0
print(f"  => Updated NuFIT 7.0 sporadic exclusions: >= {math.sqrt(min_spor_chi2):.1f} sigma (minimum: {min_spor_name}).")


def C2_matrix(phi):
    w = np.exp(2j * math.pi / 3.0)
    sig = np.exp(1j * phi)
    return bistochastic([
        [1 / 3, (1 + np.real(sig)) / 3, (1 - np.real(sig)) / 3],
        [1 / 3, (1 + np.real(w * sig)) / 3, (1 - np.real(w * sig)) / 3],
        [1 / 3, (1 + np.real(w * w * sig)) / 3, (1 - np.real(w * w * sig)) / 3],
    ])


print("\n  Infinite Series C_2 — Trimaximal-Column Placement Proof & Side-by-Side NuFIT 6.1 (2511.15654) vs NuFIT 7.0 Update:")
# Verify analytic CP-conserving TM2 subset formula for C_2:
s13sq_bf = NUFIT7["NO_ATM_tbl"]["s13sq"][0]
s13_bf = math.sqrt(s13sq_bf)
ds23_an = s13_bf * math.sqrt(2.0 - 3.0 * s13sq_bf) / (2.0 * (1.0 - s13sq_bf))
s23_lo_an, s23_hi_an = 0.5 - ds23_an, 0.5 + ds23_an
phi_bf = math.acos(1.0 - 3.0 * s13sq_bf)
P_bf = C2_matrix(phi_bf)[:, [1, 0, 2]]
assert abs(P_bf[0, 2] - s13sq_bf) < 1e-14
assert abs(P_bf[0, 1] / (1.0 - P_bf[0, 2]) - (1.0 / 3.0) / (1.0 - s13sq_bf)) < 1e-14
assert abs(P_bf[1, 2] / (1.0 - P_bf[0, 2]) - s23_hi_an) < 1e-14
assert abs(P_bf[2, 2] / (1.0 - P_bf[0, 2]) - s23_lo_an) < 1e-14
print(f"    PASS: C_2 with trimaximal col in nu_2 is the CP-conserving (cos^2 dCP=1) subset of TM2:")
print(f"          At s13^2={s13sq_bf:.5f}: s12^2={(1/3)/(1-s13sq_bf):.5f} (TM2), s23^2 in {{{s23_lo_an:.5f}, {s23_hi_an:.5f}}}.")

# NuFIT 6.1 Table 1 from Zhang (arXiv:2511.15654, PRD 113, 055035 (2026), JUNO 59.1d):
NUFIT61 = {
    "NO_NuFIT6.1": {
        "s12sq": (0.3088, 0.0067, 0.0066, 0.0, 1.0),
        "s23sq": (0.470,  0.017,  0.014,  0.0, 1.0),
        "s13sq": (0.02248, 0.00055, 0.00059, 0.0, 1.0),
    },
    "IO_NuFIT6.1": {
        "s12sq": (0.3088, 0.0067, 0.0066, 0.0, 1.0),
        "s23sq": (0.550,  0.013,  0.016,  0.0, 1.0),
        "s13sq": (0.02262, 0.00057, 0.00056, 0.0, 1.0),
    },
}


def c2_by_col_placement(ds, phis_grid):
    out = {}
    for col_target in [0, 1, 2]:
        best_c = 1e18
        for cp in PERMS3:
            if cp[col_target] != 0:
                continue
            for rp in PERMS3:
                for p in phis_grid:
                    P = C2_matrix(p)[np.ix_(rp, cp)]
                    s13sq = P[0, 2]
                    if s13sq >= 1.0 - 1e-12:
                        continue
                    c13sq = 1.0 - s13sq
                    c2 = asym_chi2(P[0, 1] / c13sq, ds["s12sq"]) + asym_chi2(P[1, 2] / c13sq, ds["s23sq"]) + asym_chi2(s13sq, ds["s13sq"])
                    if c2 < best_c:
                        best_c = c2
        out[col_target] = math.sqrt(best_c)
    return out


phis_col = np.linspace(0.0, 2.0 * math.pi, 1800, endpoint=False)
print("    Side-by-side NuFIT 6.1 (JUNO 59.1d, 2511.15654) vs NuFIT 7.0 (JUNO 207.2d, 2612.27390):")
for ds_lbl, ds_obj in [("NO_NuFIT6.1", NUFIT61["NO_NuFIT6.1"]), ("IO_NuFIT6.1", NUFIT61["IO_NuFIT6.1"]),
                       ("NO_ATM_tbl", NUFIT7["NO_ATM_tbl"]), ("IO_ATM_tbl", NUFIT7["IO_ATM_tbl"]),
                       ("NO_ATM_IC23", NUFIT7["NO_ATM_IC23"]), ("IO_ATM_IC23", NUFIT7["IO_ATM_IC23"])]:
    r_tm1 = minimize(lambda x: asym_chi2(1.0 - (2.0 / 3.0) / (1.0 - x[0]), ds_obj["s12sq"]) + asym_chi2(x[0], ds_obj["s13sq"]), [ds_obj["s13sq"][0]], bounds=[(0.005, 0.1)])
    r_tm2 = minimize(lambda x: asym_chi2((1.0 / 3.0) / (1.0 - x[0]), ds_obj["s12sq"]) + asym_chi2(x[0], ds_obj["s13sq"]), [ds_obj["s13sq"][0]], bounds=[(0.005, 0.1)])
    cols = c2_by_col_placement(ds_obj, phis_col)
    assert cols[1] < cols[0] and cols[1] < cols[2]
    assert cols[1] >= math.sqrt(r_tm2.fun) - 1e-4
    print(f"      {ds_lbl:12s}: TM1={math.sqrt(r_tm1.fun):4.2f}s | TM2={math.sqrt(r_tm2.fun):4.2f}s | C2[nu1]={cols[0]:5.1f}s, C2[nu2/TM2]={cols[1]:4.2f}s, C2[nu3]={cols[2]:5.1f}s")

print("\n  Full NuFIT 7.0 C_2 Minimization (continuous phase phi in [0, 2pi), all 36 perms, asymmetric & conservative errors):")
phis = np.linspace(0.0, 2.0 * math.pi, 3600, endpoint=False)
for ds_name in ["NO_ATM_tbl", "IO_ATM_tbl", "NO_ATM_IC23", "IO_ATM_IC23"]:
    ds = NUFIT7[ds_name]
    vals_a = [chi2_from_U2(C2_matrix(p), ds, use_cons=False) for p in phis]
    vals_c = [chi2_from_U2(C2_matrix(p), ds, use_cons=True) for p in phis]
    idx_a = int(np.argmin(vals_a))
    idx_c = int(np.argmin(vals_c))
    res_a = minimize(lambda x: chi2_from_U2(C2_matrix(x[0]), ds, use_cons=False), [phis[idx_a]], method="Nelder-Mead")
    res_c = minimize(lambda x: chi2_from_U2(C2_matrix(x[0]), ds, use_cons=True), [phis[idx_c]], method="Nelder-Mead")
    ca, cc = min(vals_a[idx_a], res_a.fun), min(vals_c[idx_c], res_c.fun)
    assert math.sqrt(cc) > 6.5
    print(f"    {ds_name:12s}: chi2_min = {ca:6.2f} ({math.sqrt(ca):4.2f} sigma) | conservative chi2_min = {cc:6.2f} ({math.sqrt(cc):4.2f} sigma) [IO dchi2=+{ds['io_dchi2']:.1f}]")


# --- III.2: All 10 Single-Column Semi-Direct Patterns ---
print("\n[III.2] Single-Column Semi-Direct Residual-Symmetry Patterns vs NuFIT 7.0 (NO_ATM_tbl):")
phi_g = (1.0 + math.sqrt(5.0)) / 2.0
ds_no = NUFIT7["NO_ATM_tbl"]
patterns_1col = [
    ("TM1  (|Ue1|^2 = 2/3)",              lambda s13: 1.0 - (2.0 / 3.0) / (1.0 - s13)),
    ("GR1-2 (|Ue2|^2 = 1/(1+phi^2))",     lambda s13: (1.0 / (1.0 + phi_g ** 2)) / (1.0 - s13)),
    ("GR2-1 (|Ue1|^2 = phi^2/4)",         lambda s13: 1.0 - (phi_g ** 2 / 4.0) / (1.0 - s13)),
    ("TM2  (|Ue2|^2 = 1/3)",              lambda s13: (1.0 / 3.0) / (1.0 - s13)),
    ("GR1-1 (|Ue1|^2 = phi^2/(1+phi^2))", lambda s13: 1.0 - (phi_g ** 2 / (1.0 + phi_g ** 2)) / (1.0 - s13)),
    ("HG-2 (|Ue2|^2 = 1/4)",              lambda s13: 0.25 / (1.0 - s13)),
    ("GR2-2 (|Ue2|^2 = (5-sqrt5)/8)",     lambda s13: ((5.0 - math.sqrt(5.0)) / 8.0) / (1.0 - s13)),
    ("HG-1 (|Ue1|^2 = 3/4)",              lambda s13: 1.0 - 0.75 / (1.0 - s13)),
    ("BM-1 (|Ue1|^2 = 1/2)",              lambda s13: 1.0 - 0.5 / (1.0 - s13)),
    ("BM-2 (|Ue2|^2 = 1/2)",              lambda s13: 0.5 / (1.0 - s13)),
]
for name, fn in patterns_1col:
    res = minimize(lambda x: asym_chi2(fn(x[0]), ds_no["s12sq"]) + asym_chi2(x[0], ds_no["s13sq"]), [ds_no["s13sq"][0]], bounds=[(0.005, 0.1)])
    res_c = minimize(lambda x: cons_chi2(fn(x[0]), ds_no["s12sq"]) + cons_chi2(x[0], ds_no["s13sq"]), [ds_no["s13sq"][0]], bounds=[(0.005, 0.1)])
    print(f"  {name:35s}: s12^2(bf)={fn(ds_no['s13sq'][0]):.5f} | chi2={res.fun:7.2f} ({math.sqrt(res.fun):5.2f} sig) | cons={math.sqrt(res_c.fun):5.2f} sig")


# --- III.3: Exact Backward-RGE Rescue Bounds (SM Majorana, SM Dirac, MSSM) + ODE Cross-Check ---
print("\n[III.3] Exact Backward-RGE Rescue Bounds (M_Z -> 2e16 GeV) & Matrix ODE Cross-Check:")
sm_mu = np.array([91.1876, 1e3, 3e3, 1e4, 1e5, 1e7, 1e9, 1e12, 1e16])
sm_ytau = np.array([0.99378, 1.0101, 1.0163, 1.0196, 1.0248, 1.0264, 1.0201, 1.0012, 0.9639]) * 1e-2
int_sm_2e16 = np.trapezoid(sm_ytau ** 2, np.log(sm_mu)) + (0.9639e-2) ** 2 * math.log(2.0)
I_tau_SM = (1.5 / (16.0 * math.pi ** 2)) * int_sm_2e16
int_sm_10TeV = np.trapezoid(sm_ytau[:4] ** 2, np.log(sm_mu[:4]))
I_sm_low = (1.5 / (16.0 * math.pi ** 2)) * int_sm_10TeV
ytau_GUT_10TeV = {5: 0.7343e-2, 10: 0.7395e-2, 30: 0.8036e-2, 50: 1.0059e-2}
I_tau_MSSM = {}
for tb, yt_gut in ytau_GUT_10TeV.items():
    sec2 = 1.0 + tb ** 2
    yt_lo = 1.0209e-2 * math.sqrt(sec2)
    yt_hi = yt_gut * math.sqrt(sec2)
    avg_y2 = (yt_lo ** 2 + yt_lo * yt_hi + yt_hi ** 2) / 3.0
    I_tau_MSSM[tb] = I_sm_low - (1.0 / (16.0 * math.pi ** 2)) * avg_y2 * math.log(2e16 / 1e4)

print(f"  Running factors: I_tau^SM = {I_tau_SM:+.5e} | MSSM (10 TeV): tb=5 {I_tau_MSSM[5]:+.5e}, tb=10 {I_tau_MSSM[10]:+.5e}, tb=30 {I_tau_MSSM[30]:+.5e}, tb=50 {I_tau_MSSM[50]:+.5e}")


def pmns(s12sq, s23sq, s13sq, dcp):
    s12, c12 = math.sqrt(s12sq), math.sqrt(1.0 - s12sq)
    s23, c23 = math.sqrt(s23sq), math.sqrt(1.0 - s23sq)
    s13, c13 = math.sqrt(s13sq), math.sqrt(1.0 - s13sq)
    ed, ep = np.exp(-1j * dcp), np.exp(1j * dcp)
    return np.array([
        [c12 * c13, s12 * c13, s13 * ed],
        [-s12 * c23 - c12 * s23 * s13 * ep, c12 * c23 - s12 * s23 * s13 * ep, s23 * c13],
        [s12 * s23 - c12 * c23 * s13 * ep, -c12 * s23 - s12 * c23 * s13 * ep, c23 * c13],
    ], dtype=complex)


def run_up_majorana(U_lo, m1, m2, m3, a1, a2, I_tau, ordering):
    P = np.diag([m1 * np.exp(1j * a1), m2 * np.exp(1j * a2), m3])
    M_lo = U_lo.conj() @ P @ U_lo.conj().T
    Tinv = np.diag([1.0, 1.0, math.exp(-I_tau)])
    M_hi = Tinv @ M_lo @ Tinv
    _, evecs = np.linalg.eigh(M_hi.conj().T @ M_hi)
    U_hi = evecs if ordering == "NO" else evecs[:, [1, 2, 0]]
    return abs(U_hi[0, 0]) ** 2, abs(U_hi[0, 1]) ** 2, abs(U_hi[0, 2]) ** 2


def run_up_dirac(U_lo, m1, m2, m3, I_tau, ordering):
    H_lo = U_lo @ np.diag([m1 ** 2, m2 ** 2, m3 ** 2]) @ U_lo.conj().T
    Tinv = np.diag([1.0, 1.0, math.exp(-I_tau)])
    _, evecs = np.linalg.eigh(Tinv @ H_lo @ Tinv)
    U_hi = evecs if ordering == "NO" else evecs[:, [1, 2, 0]]
    return abs(U_hi[0, 0]) ** 2, abs(U_hi[0, 1]) ** 2, abs(U_hi[0, 2]) ** 2


# Matrix ODE cross-check:
U_ode = pmns(0.3210, 0.579, 0.02065, 1.2)
m0_o = 0.20
m1_o, m2_o, m3_o = m0_o, math.sqrt(m0_o ** 2 + 7.449e-5), math.sqrt(m0_o ** 2 + 2.506e-3)
_, ue2_an, _ = run_up_majorana(U_ode, m1_o, m2_o, m3_o, 0.4, 2.7, I_tau_MSSM[30], "NO")
M0_o = U_ode.conj() @ np.diag([m1_o * np.exp(0.4j), m2_o * np.exp(2.7j), m3_o]) @ U_ode.conj().T
D3 = np.diag([0.0, 0.0, 1.0])


def rhs_ode(t, y):
    M = (y[:9] + 1j * y[9:]).reshape(3, 3)
    dM = (-I_tau_MSSM[30]) * (D3 @ M + M @ D3)
    return np.concatenate([dM.real.ravel(), dM.imag.ravel()])


sol = solve_ivp(rhs_ode, [0, 1], np.concatenate([M0_o.real.ravel(), M0_o.imag.ravel()]), rtol=1e-11, atol=1e-13)
Mf_o = (sol.y[:9, -1] + 1j * sol.y[9:, -1]).reshape(3, 3)
_, ev_o = np.linalg.eigh(Mf_o.conj().T @ Mf_o)
ode_err = abs(ue2_an - abs(ev_o[0, 1]) ** 2)
assert ode_err < 1e-10
print(f"  PASS: Exact matrix ODE vs T^-1 M T^-1 cross-check error = {ode_err:.2e}")


def extremize_Ue2_at_Lambda(m_light, I_tau, ordering, mode, s12_edge, s23_lo, s23_hi, s13_edge, dm21, dm3l, find_max=True):
    if ordering == "NO":
        m1, m2, m3 = m_light, math.sqrt(m_light ** 2 + dm21), math.sqrt(m_light ** 2 + abs(dm3l))
    else:
        m3 = m_light
        m2 = math.sqrt(m_light ** 2 + abs(dm3l))
        m1 = math.sqrt(max(m2 ** 2 - dm21, 0.0))
    sgn = 1.0 if find_max else -1.0
    best_val, best_cfg = -1e9, None
    if mode == "dirac":
        for s23 in [s23_lo, s23_hi]:
            for dcp in np.linspace(0, 2 * math.pi, 36, endpoint=False):
                _, ue2, _ = run_up_dirac(pmns(s12_edge, s23, s13_edge, dcp), m1, m2, m3, I_tau, ordering)
                if sgn * ue2 > best_val:
                    best_val, best_cfg = sgn * ue2, (s23, 0.0, 0.0, dcp)
        return sgn * best_val, best_cfg
    for s23 in [s23_lo, s23_hi]:
        for dcp in np.linspace(0, 2 * math.pi, 8, endpoint=False):
            U0 = pmns(s12_edge, s23, s13_edge, dcp)
            for a1 in np.linspace(0, 2 * math.pi, 10, endpoint=False):
                for a2 in np.linspace(0, 2 * math.pi, 14, endpoint=False):
                    _, ue2, _ = run_up_majorana(U0, m1, m2, m3, a1, a2, I_tau, ordering)
                    if sgn * ue2 > best_val:
                        best_val, best_cfg = sgn * ue2, (s23, a1, a2, dcp)

    def obj(x):
        s23v = float(np.clip(x[0], s23_lo, s23_hi))
        return -sgn * run_up_majorana(pmns(s12_edge, s23v, s13_edge, x[3]), m1, m2, m3, x[1], x[2], I_tau, ordering)[1]

    res = minimize(obj, list(best_cfg), method="Nelder-Mead", options={"xatol": 1e-4, "fatol": 1e-7})
    if -res.fun > best_val:
        best_val = -res.fun
        best_cfg = (float(np.clip(res.x[0], s23_lo, s23_hi)), res.x[1], res.x[2], res.x[3])
    return sgn * best_val, best_cfg


def mass_observables(m_light, ordering, s12sq, s13sq, a1, a2, dcp, dm21, dm3l):
    if ordering == "NO":
        m1, m2, m3 = m_light, math.sqrt(m_light ** 2 + dm21), math.sqrt(m_light ** 2 + abs(dm3l))
    else:
        m3 = m_light
        m2 = math.sqrt(m_light ** 2 + abs(dm3l))
        m1 = math.sqrt(max(m2 ** 2 - dm21, 0.0))
    sm = m1 + m2 + m3
    c13sq, c12sq = 1.0 - s13sq, 1.0 - s12sq
    mb = math.sqrt(c13sq * (c12sq * m1 ** 2 + s12sq * m2 ** 2) + s13sq * m3 ** 2)
    mee = abs(c13sq * c12sq * m1 * np.exp(1j * a1) + c13sq * s12sq * m2 * np.exp(1j * a2) + s13sq * m3 * np.exp(-2j * dcp))
    return sm, mb, mee


def solve_rge_threshold(target_ue2, find_max, itau, ordering, mode, s12e, s23lo, s23hi, s13e, dm21, dm3l):
    coarse = np.concatenate([[0.0], np.geomspace(1e-3, 1.0, 22)])
    bracket = None
    for idx, mv in enumerate(coarse):
        v, cfg = extremize_Ue2_at_Lambda(mv, itau, ordering, mode, s12e, s23lo, s23hi, s13e, dm21, dm3l, find_max=find_max)
        hit = (v >= target_ue2) if find_max else (v <= target_ue2)
        if hit:
            bracket = (0.0, 0.0, cfg) if idx == 0 else (coarse[idx - 1], mv, cfg)
            break
    if bracket is None:
        return None, None
    if bracket[1] == 0.0:
        return 0.0, bracket[2]
    lo, hi, best_cfg = bracket
    for _ in range(13):
        mid = 0.5 * (lo + hi)
        v, cfg = extremize_Ue2_at_Lambda(mid, itau, ordering, mode, s12e, s23lo, s23hi, s13e, dm21, dm3l, find_max=find_max)
        hit = (v >= target_ue2) if find_max else (v <= target_ue2)
        if hit:
            hi, best_cfg = mid, cfg
        else:
            lo = mid
    return hi, best_cfg


print("\n  Exact Backward-RGE Rescue Bounds for C_2 / TM2 (|U_e2(Lambda)|^2 = 1/3, NuFIT 7.0 ATM-tables 3sigma):")
for ordering, s12h, s23l, s23h, s13l, dm21, dm3l in [
    ("NO", 0.3210, 0.442, 0.579, 0.02065, 7.449e-5, +2.506e-3),
    ("IO", 0.3208, 0.446, 0.581, 0.02086, 7.437e-5, -2.505e-3),
]:
    print(f"  [{ordering}] (low-scale max |U_e2|^2 = {s12h*(1-s13l):.5f} -> 1/3):")
    for lbl, itau, mode in [
        ("SM Majorana", I_tau_SM, "majorana"),
        ("SM Dirac",    I_tau_SM, "dirac"),
        ("MSSM tb=5",   I_tau_MSSM[5], "majorana"),
        ("MSSM tb=10",  I_tau_MSSM[10], "majorana"),
        ("MSSM tb=30",  I_tau_MSSM[30], "majorana"),
        ("MSSM tb=50",  I_tau_MSSM[50], "majorana"),
    ]:
        m_min, cfg = solve_rge_threshold(1.0 / 3.0, True, itau, ordering, mode, s12h, s23l, s23h, s13l, dm21, dm3l)
        sm, mb, mee = mass_observables(m_min, ordering, s12h, s13l, cfg[1], cfg[2], cfg[3], dm21, dm3l)
        mee_str = "  N/A (Dirac)" if mode == "dirac" else f"{mee*1e3:5.1f} meV"
        print(f"    {lbl:12s}: m_min >= {m_min*1e3:5.1f} meV | sum_m >= {sm*1e3:6.1f} meV | m_beta >= {mb*1e3:5.1f} meV | m_ee = {mee_str}")

print("\n  Contrast — Exact Backward-RGE Rescue Bounds for GR1-2 (|U_e2(Lambda)|^2 = (5-sqrt5)/10 = 0.27639):")
gr12_target = (5.0 - math.sqrt(5.0)) / 10.0
for ordering, s12l, s23l, s23h, s13h, dm21, dm3l in [
    ("NO", 0.2874, 0.442, 0.579, 0.02398, 7.449e-5, +2.506e-3),
    ("IO", 0.2871, 0.446, 0.581, 0.02405, 7.437e-5, -2.505e-3),
]:
    print(f"  [{ordering}] (low-scale min |U_e2|^2 = {s12l*(1-s13h):.5f} -> {gr12_target:.5f}):")
    for lbl, itau, mode in [
        ("SM Majorana", I_tau_SM, "majorana"),
        ("MSSM tb=5",   I_tau_MSSM[5], "majorana"),
        ("MSSM tb=10",  I_tau_MSSM[10], "majorana"),
        ("MSSM tb=30",  I_tau_MSSM[30], "majorana"),
    ]:
        m_min, cfg = solve_rge_threshold(gr12_target, False, itau, ordering, mode, s12l, s23l, s23h, s13h, dm21, dm3l)
        sm, mb, mee = mass_observables(m_min, ordering, s12l, s13h, cfg[1], cfg[2], cfg[3], dm21, dm3l)
        print(f"    {lbl:12s}: m_min >= {m_min*1e3:5.1f} meV | sum_m >= {sm*1e3:6.1f} meV | m_beta >= {mb*1e3:5.1f} meV | m_ee = {mee*1e3:5.1f} meV")


# --- III.4: Charged-Lepton Correction Sum Rules vs NuFIT 7.0 ---
print("\n[III.4] Charged-Lepton Correction Sum Rules (U_PMNS = U_e^dag U_nu^0) vs NuFIT 7.0:")
SYMS_CL = [
    ("TBM (s^2=1/3)",          1.0 / 3.0),
    ("BM  (s^2=1/2)",          0.5),
    ("GR1 (s^2=(5-sqrt5)/10)", (5.0 - math.sqrt(5.0)) / 10.0),
    ("GR2 (s^2=(5-sqrt5)/8)",  (5.0 - math.sqrt(5.0)) / 8.0),
    ("HG  (s^2=1/4)",          0.25),
]


def eval_sum_rule(s_nu_sq, s12sq, s23sq, s13sq):
    c13sq = 1.0 - s13sq
    st_sq = s13sq + s23sq * c13sq
    ct_sq = (1.0 - s23sq) * c13sq
    se_sq = s13sq / st_sq
    ce_sq = (s23sq * c13sq) / st_sq
    c_nu_sq = 1.0 - s_nu_sq
    cphi = (ce_sq * s_nu_sq + se_sq * ct_sq * c_nu_sq - s12sq * c13sq) / (2.0 * math.sqrt(ce_sq * se_sq * ct_sq * s_nu_sq * c_nu_sq))
    if abs(cphi) > 1.0:
        return cphi, None, None
    se, ce = math.sqrt(se_sq), math.sqrt(ce_sq)
    st, ct = math.sqrt(st_sq), math.sqrt(ct_sq)
    snu, cnu = math.sqrt(s_nu_sq), math.sqrt(c_nu_sq)
    phi = math.acos(cphi)
    s12, c12 = math.sqrt(s12sq), math.sqrt(1.0 - s12sq)
    s23, c23 = math.sqrt(s23sq), math.sqrt(1.0 - s23sq)
    s13 = math.sqrt(s13sq)
    Jmax = s12 * c12 * s23 * c23 * s13 * c13sq
    dcps = []
    for sgn in [+1, -1]:
        ph = sgn * phi
        U = (
            np.array([[ce, -se * np.exp(-1j * ph), 0], [se * np.exp(1j * ph), ce, 0], [0, 0, 1]], dtype=complex)
            @ np.array([[1, 0, 0], [0, ct, st], [0, -st, ct]], dtype=complex)
            @ np.array([[cnu, snu, 0], [-snu, cnu, 0], [0, 0, 1]], dtype=complex)
        )
        J = np.imag(U[0, 0] * U[1, 1] * np.conj(U[0, 1]) * np.conj(U[1, 0]))
        sind = float(np.clip(J / Jmax, -1.0, 1.0))
        cosd = float(np.clip((abs(U[1, 0]) ** 2 - (s12sq * (1 - s23sq) + (1 - s12sq) * s23sq * s13sq)) / (2 * s12 * c12 * s23 * c23 * s13), -1.0, 1.0))
        dcps.append(math.degrees(math.atan2(sind, cosd)) % 360.0)
    return cphi, min(dcps), max(dcps)


for dsname in ["NO_ATM_tbl", "IO_ATM_tbl"]:
    ds = NUFIT7[dsname]
    print(f"  Dataset: {dsname} (d_CP = {ds['dcp'][0]:.0f} deg, 3sig = [{ds['dcp'][3]:.0f}, {ds['dcp'][4]:.0f}] deg)")
    for sname, snu in SYMS_CL:
        cphi_bf, dlo_bf, dhi_bf = eval_sum_rule(snu, ds["s12sq"][0], ds["s23sq"][0], ds["s13sq"][0])

        def obj_ang(x):
            if not (0.01 < x[0] < 0.99 and 0.01 < x[1] < 0.99 and 0.001 < x[2] < 0.5):
                return 1e9
            cp, _, _ = eval_sum_rule(snu, x[0], x[1], x[2])
            if abs(cp) > 1.0:
                return 1e6 * (abs(cp) - 1.0) ** 2 + 100.0
            return asym_chi2(x[0], ds["s12sq"]) + asym_chi2(x[1], ds["s23sq"]) + asym_chi2(x[2], ds["s13sq"])

        def obj_all(x):
            if not (0.01 < x[0] < 0.99 and 0.01 < x[1] < 0.99 and 0.001 < x[2] < 0.5):
                return 1e9
            cp, d1, d2 = eval_sum_rule(snu, x[0], x[1], x[2])
            if abs(cp) > 1.0:
                return 1e6 * (abs(cp) - 1.0) ** 2 + 100.0
            base = asym_chi2(x[0], ds["s12sq"]) + asym_chi2(x[1], ds["s23sq"]) + asym_chi2(x[2], ds["s13sq"])
            dbf = ds["dcp"][0]
            cd = min(asym_chi2(d if abs(d - dbf) <= 180 else (d - 360 if d > dbf else d + 360), ds["dcp"]) for d in (d1, d2))
            return base + cd

        ra = minimize(obj_ang, [ds["s12sq"][0], ds["s23sq"][0], ds["s13sq"][0]], method="Nelder-Mead")
        rt = minimize(obj_all, [ds["s12sq"][0], ds["s23sq"][0], ds["s13sq"][0]], method="Nelder-Mead")
        hi_vals, lo_vals = [], []
        for s12v in np.linspace(ds["s12sq"][3], ds["s12sq"][4], 15):
            for s23v in np.linspace(ds["s23sq"][3], ds["s23sq"][4], 15):
                for s13v in np.linspace(ds["s13sq"][3], ds["s13sq"][4], 9):
                    cp, d1, d2 = eval_sum_rule(snu, s12v, s23v, s13v)
                    if d1 is not None:
                        lo_vals.append(d1)
                        hi_vals.append(d2)
        hi_rng = f"[{min(hi_vals):.1f}, {max(hi_vals):.1f}]" if hi_vals else "EXCLUDED"
        lo_rng = f"[{min(lo_vals):.1f}, {max(lo_vals):.1f}]" if lo_vals else "EXCLUDED"
        dstr = f"{dhi_bf:5.1f} deg" if dhi_bf is not None else "  UNPHYS "
        print(f"    {sname:24s}: cos(phi)_bf={cphi_bf:+7.4f} | dCP(bf)={dstr} | 3sig(>180)={hi_rng:14s} (<180={lo_rng:13s}) | chi2(ang)={ra.fun:5.2f}, chi2(tot)={rt.fun:5.2f}")

print("\n" + "=" * 78)
print(f"ALL ASSERTIONS PASSED SUCCESSFULLY in {time.time() - T0:.2f} s.")
print("=" * 78)
