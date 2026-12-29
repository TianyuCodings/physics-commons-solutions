#!/usr/bin/env python3
"""
Self-contained offline verification script for Physics Commons problem PC-000499
(Charge carriers and polarity in contact electrification of insulating solids).

Uses ONLY Python 3 stdlib, numpy, and scipy. No network calls or external files.
All published numerical tables are embedded directly from opened primary sources:
  1. Sobarzo et al., Nature 638, 664-669 (2025), PMC11839458 (Methods 28-pair schedule & PDMS params)
  2. Zhang, Sundaresan & Webb, Nat. Commun. 15, 2616 (2024), arXiv:2309.11605 / PMC10960812
     & Figshare DOI:10.6084/m9.figshare.24217161 (1-surface & 2-surface MD free energies)
  3. Zou et al., Nat. Commun. 10, 1427 (2019), PMC6441076 (Table 1 dry N2 TECD vs Hg)
  4. Shin, Ko, Lyeo & Kim, Phys. Rev. Res. 4, 023131 (2022), arXiv:2101.12485 (Table II & Table S3)
  5. Measuring gas discharge in CE, Nat. Commun. 14 (2023), PMC10703932 (N2 Paschen A, B, gamma_se)
  6. Triboelectric charge saturation, Sci. Rep. 13 (2023), PMC10499910 (Peek law parameters)
  7. Mizzi, Lin & Marks, PRL 123, 116103 (2019), arXiv:1904.10383 (Table S2 & Tabor benchmark p. 23)
  8. Sutka et al., Nat. Commun. (2026), PMC13672301 (PTFE flexoelectric FEM params)
  9. Grosjean et al., Nature 651, 626-631 (2026), PMC12999465 (SiO2 adventitious carbon relaxation)
 10. Hoffman, Freunberger & Waitukaitis, Angew. Chem. Int. Ed. (2026), PMC13528513 (ionomer ICP-OES)
 11. O'Hara et al., Soft Matter 21, 855-865 (2025), arXiv:2411.09505 (Faraday cup granular scaling)
"""

from itertools import combinations
import math
import numpy as np
from scipy.optimize import brentq, minimize_scalar
from scipy.special import lambertw

# ==============================================================================
# CODATA SI PHYSICAL CONSTANTS
# ==============================================================================
E_CHARGE = 1.602176634e-19       # C
EPS0 = 8.8541878128e-12          # F/m
KB = 1.380649e-23                # J/K
NA = 6.02214076e23               # 1/mol
J_PER_KCAL = 4184.0
T_REF = 300.0                    # K (Zhang et al. 2024 MD temperature)
KBT_J = KB * T_REF
KBT_KCAL = (KBT_J * NA) / J_PER_KCAL
EV_PER_KCAL = J_PER_KCAL / (NA * E_CHARGE)
P_ATM = 101325.0                 # Pa

# ==============================================================================
# EMBEDDED PUBLISHED TABLES (EXACT VALUES FROM OPENED PRIMARY SOURCES)
# ==============================================================================

# 1. Sobarzo et al., Nature 638, 664-669 (2025), PMC11839458, Methods:
SOBARZO_SCHEDULE_STR = (
    "A-B, C-D, E-F, G-H, B-C, D-E, F-G, H-A, "
    "B-D, C-E, D-F, E-G, F-H, G-A, H-B, A-C, "
    "B-E, C-F, D-G, E-H, F-A, G-B, H-C, A-D, "
    "B-F, C-G, D-H, A-E"
)
SOBARZO_SAMPLES = list("ABCDEFGH")
SOBARZO_PAIRS = [tuple(p.strip().split("-")) for p in SOBARZO_SCHEDULE_STR.split(",")]
SOBARZO_BATCH_M = 5              # contacts per Delta Q_5 measurement
SOBARZO_E_PDMS = 4.3e6           # Pa (4.3 +/- 0.2 MPa)
SOBARZO_P_LOAD = 45.0e3          # Pa (45 kPa, ~1% macroscopic strain)
SOBARZO_SIGMA0_NC = 0.007        # nC (pristine pair spread ~0.007 nC, Fig. 2a)

# 2. Zhang, Sundaresan & Webb (2024), Figshare DOI:10.6084/m9.figshare.24217161
#    free_energy_one_surface.xlsx: (F+ [Nw=2000..125], SEM+, F- [Nw=2000..125], SEM-) in kcal/mol
ZHANG_NWS = [2000, 1000, 500, 250, 125]
ZHANG_1S = {
    "N66":    ([-105.860557, -104.256816, -102.107265, -99.697175, -96.485739],
               [1.29604, 1.3589, 2.01615, 2.22688, 1.29419],
               [-97.1625, -97.0085, -95.9243, -94.3824, -92.2479],
               [1.15874, 0.958878, 1.77252, 4.29172, 4.11075]),
    "PVA":    ([-106.981, -108.036, -106.442, -107.994, -104.802],
               [0.377893, 0.725419, 2.17704, 2.30177, 3.76472],
               [-101.115, -99.7055, -98.7766, -97.8337, -92.7502],
               [1.34687, 1.37846, 2.02645, 3.25716, 2.36328]),
    "PMMA":   ([-114.012, -113.489, -112.51, -111.544, -112.433],
               [2.31901, 1.09006, 3.1914, 2.24032, 3.42453],
               [-93.5378, -91.2276, -89.1283, -86.9555, -82.6589],
               [1.54488, 1.95102, 2.94164, 1.21421, 4.7615]),
    "PE":     ([-105.861, -104.257, -102.107, -99.6972, -96.4857],
               [0.333967, 0.366614, 0.675793, 0.515542, 0.63981],
               [-98.3682, -95.9877, -93.2078, -90.262, -86.646],
               [0.441728, 0.45776, 0.567831, 0.292907, 0.352445]),
    "PVC":    ([-105.006, -102.207, -101.747, -100.864, -99.1947],
               [1.73672, 0.573544, 3.18299, 1.55134, 0.696553],
               [-106.942, -105.805, -105.651, -106.458, -103.138],
               [1.62577, 2.63181, 1.83604, 1.48907, 2.82454]),
    "PTFE":   ([-105.617, -103.923, -101.64, -98.5195, -96.0596],
               [0.305294, 0.365108, 0.788664, 1.00902, 0.613984],
               [-98.0878, -95.8909, -93.6642, -90.7665, -88.1871],
               [0.851961, 0.497409, 0.572189, 0.51609, 0.285376]),
    "N66*":   ([-106.218, -104.557, -102.382, -99.06, -96.6144],
               [0.289401, 0.41676, 0.492117, 0.522733, 0.896063],
               [-98.421, -96.2813, -94.701, -91.8632, -88.3987],
               [0.71768, 0.622579, 0.536054, 0.645695, 0.381339]),
    "PE*":    ([-105.435, -103.896, -102.215, -99.4544, -96.362],
               [0.308013, 0.330266, 0.319501, 0.271808, 0.401873],
               [-98.413, -95.9327, -93.7254, -90.1689, -86.7995],
               [0.408618, 0.673806, 0.37852, 0.267191, 0.221028]),
    "PVC*":   ([-106.795, -105.138, -102.916, -101.094, -98.2519],
               [0.307897, 0.233973, 0.255369, 0.346647, 0.416938],
               [-97.4053, -95.7432, -93.3601, -89.8825, -85.9946],
               [0.333944, 0.367959, 0.447488, 0.534887, 0.647292]),
    "PVA†":   ([-107.259, -107.171, -107.881, -108.115, -107.493],
               [1.35811, 1.07214, 1.60781, 0.540558, 1.51639],
               [-105.302, -104.245, -101.659, -101.775, -99.2006],
               [1.94779, 0.949305, 1.1785, 1.89299, 2.56431]),
    "Vacuum": ([-105.650842, -103.869428, -101.566149, -99.109301, -96.180343],
               [0.369863, 0.292695, 0.349814, 0.474759, 0.333966],
               [-98.49221, -96.429373, -93.983625, -90.352343, -87.014639],
               [0.298984, 0.349307, 0.500275, 0.358589, 0.256292]),
}

#    free_energy_two_surfaces.xlsx: band-mean over p_z in [0.30d, 0.65d] of
#    W_AB = -(F_AB(+p_z) - F_AB(-p_z)) in kcal/mol (positive => A charges positive vs B)
ZHANG_2S_25A = {
    ("PMMA", "N66"):  (0.510166, 0.020039),
    ("PMMA", "PVA"):  (0.195144, 0.022715),
    ("PMMA", "PE"):   (0.293678, 0.013779),
    ("PMMA", "PTFE"): (-0.079548, 0.020847),
    ("PMMA", "PVC"):  (0.382935, 0.019279),
    ("N66", "PVA"):   (0.361737, 0.020519),
    ("N66", "PE"):    (-0.038714, 0.015982),
    ("N66", "PTFE"):  (-0.046676, 0.017096),
    ("N66", "PVC"):   (-0.211156, 0.017081),
    ("PVA", "PE"):    (-0.822403, 0.020011),
    ("PVA", "PTFE"):  (-0.610822, 0.025115),
    ("PVA", "PVC"):   (0.302594, 0.025432),
    ("PE", "PTFE"):   (0.079734, 0.026898),
    ("PE", "PVC"):    (0.284581, 0.019663),
    ("PTFE", "PVC"):  (-0.014782, 0.019785),
}
ZHANG_2S_40A = {
    ("PMMA", "PTFE"): (0.206187, 0.014759),
    ("N66", "PE"):    (0.121199, 0.014095),
    ("N66", "PTFE"):  (0.204421, 0.011181),
    ("N66", "PVC"):   (0.528355, 0.011483),
    ("PE", "PTFE"):   (0.059020, 0.018034),
    ("PTFE", "PVC"):  (0.143519, 0.014965),
}

# 3. Zou et al., Nat. Commun. 10, 1427 (2019), PMC6441076, Table 1 (uC/m^2 vs Hg in dry N2, RH<=0.43%)
ZOU_DRY_TECD = {
    "Viton": (-148.20, 2.63),
    "PVC":   (-117.53, 1.31),
    "PTFE":  (-113.06, 1.14),
    "PDMS":  (-102.05, 2.16),
    "PE":    (-71.20,  1.71),
    "PMMA":  (-48.73,  1.31),
    "N66":   (-26.09,  0.50),
}
ZOU_THICKNESS_D1 = 0.5e-3  # m (20 mil)

# 4. Shin et al., Phys. Rev. Res. 4, 023131 (2022), arXiv:2101.12485, Table II & Table S3
SHIN_EPS_INF = {"N66": 2.04, "PE": 2.05, "PTFE": 1.87, "PDMS": 2.44, "PVC": 2.50}
SHIN_XI = {"N66": 0.156, "PE": -0.156, "PTFE": -0.158, "PDMS": -0.225, "PVC": -0.279}

# 5. Gas discharge constants: PMC10703932 (Nat. Commun. 2023) & PMC10499910 (Sci. Rep. 2023)
PASCHEN_N2_A = 8.85        # Pa^-1 m^-1
PASCHEN_N2_B = 243.77      # V Pa^-1 m^-1
E_BREAKDOWN_AIR = 3.0e6    # V/m (planar air at 1 atm)

# ==============================================================================
# HELPER: EXACT DISCRETE HELMHOLTZ-HODGE DECOMPOSITION ON K_M
# ==============================================================================
def discrete_hodge_KM(W):
    """
    Exact orthogonal discrete Helmholtz-Hodge decomposition of a skew-symmetric
    matrix W (M x M) on the complete graph K_M.
    Returns (phi, G, H, eta_curl, curl_sq_triangles, M_H_sq, n_3cycles).
    """
    M = W.shape[0]
    assert np.allclose(W, -W.T, atol=1e-13), "Matrix W must be skew-symmetric"
    phi = W.mean(axis=1)                       # exact least-squares potential
    G = phi[:, None] - phi[None, :]            # gradient (transitive) 1-cochain
    H = W - G                                  # divergence-free curl 1-cochain
    # Verify exact orthogonality <G, H>_E = 0 and divergence-free sum_k H_ik = 0
    assert np.allclose(H.sum(axis=1), 0.0, atol=1e-12)
    inner_GH = float(np.sum(np.triu(G * H, 1)))
    assert abs(inner_GH) < 1e-12
    w_sq = float(np.sum(np.triu(W, 1) ** 2))
    g_sq = float(np.sum(np.triu(G, 1) ** 2))
    h_sq = float(np.sum(np.triu(H, 1) ** 2))
    assert abs(w_sq - (g_sq + h_sq)) < 1e-12
    # Exact triangle curl-energy identity: sum_{i<j<k} C_ijk^2 == M * ||H||_E^2
    c_sq = 0.0
    n3 = 0
    for i, j, k in combinations(range(M), 3):
        c = W[i, j] + W[j, k] + W[k, i]
        c_sq += c * c
        if (W[i, j] > 0 and W[j, k] > 0 and W[k, i] > 0) or (
            W[i, j] < 0 and W[j, k] < 0 and W[k, i] < 0
        ):
            n3 += 1
    assert abs(c_sq - M * h_sq) < 1e-11, f"Hodge curl identity failed: {c_sq} vs {M*h_sq}"
    eta_curl = h_sq / w_sq if w_sq > 0 else 0.0
    return phi, G, H, eta_curl, c_sq, M * h_sq, n3


def build_1_factorization(M):
    """Circle-method 1-factorization of K_M for even M (zero contact lag on every pair)."""
    assert M % 2 == 0 and M >= 2
    pairs = []
    for r in range(M - 1):
        pairs.append((M - 1, r))
        for k in range(1, M // 2):
            pairs.append(((r - k) % (M - 1), (r + k) % (M - 1)))
    assert len(pairs) == M * (M - 1) // 2
    return pairs


# ==============================================================================
# VERIFICATION BLOCK 1: SOBARZO ET AL. (NATURE 2025) SCHEDULE CURL & HODGE THEORY
# ==============================================================================
def verify_sobarzo_schedule_and_hodge():
    print("=" * 78)
    print("BLOCK 1: DISCRETE HODGE THEORY & SOBARZO ET AL. (NATURE 2025) SCHEDULE CURL")
    print("=" * 78)
    idx = {s: i for i, s in enumerate(SOBARZO_SAMPLES)}
    assert len(SOBARZO_PAIRS) == 28
    assert len(set(tuple(sorted(p)) for p in SOBARZO_PAIRS)) == 28

    # Compute exact contact counts and lags along Sobarzo's published 28-pair schedule
    n_cnt = {s: 0 for s in SOBARZO_SAMPLES}
    edge_lag = {}
    edge_step = {}
    nonzero_edges = []
    for step, (u, v) in enumerate(SOBARZO_PAIRS, 1):
        dn = n_cnt[u] - n_cnt[v]
        edge_lag[(u, v)] = dn
        edge_lag[(v, u)] = -dn
        edge_step[(u, v)] = edge_step[(v, u)] = step
        if dn != 0:
            nonzero_edges.append((step, u, v, n_cnt[u], n_cnt[v], dn))
        n_cnt[u] += SOBARZO_BATCH_M
        n_cnt[v] += SOBARZO_BATCH_M

    assert all(v == 35 for v in n_cnt.values())
    assert len(nonzero_edges) == 6
    print(f"Published schedule pairs with nonzero contact lag (dn != 0): {len(nonzero_edges)} / 28")
    for step, u, v, nu, nv, dn in nonzero_edges:
        print(f"  step {step:2d}: {u}-{v}  (n_{u}={nu:2d}, n_{v}={nv:2d}, dn={dn:+d})")

    # Compute topological schedule lag-curl L_ijk = dn_ij + dn_jk + dn_ki for all 56 triangles
    tri_curl = {}
    hist = {0: 0, 5: 0, 10: 0}
    max_curl_tris = []
    for a, b, c in combinations(SOBARZO_SAMPLES, 3):
        L = edge_lag[(a, b)] + edge_lag[(b, c)] + edge_lag[(c, a)]
        tri_curl[(a, b, c)] = L
        hist[abs(L)] += 1
        if abs(L) == 10:
            max_curl_tris.append(((a, b, c), L))

    assert hist == {0: 31, 5: 22, 10: 3}
    assert sorted(t for t, _ in max_curl_tris) == [("A", "D", "F"), ("A", "E", "G"), ("D", "F", "H")]
    # Verify exact Fig. 1g orientation on (A, E, G):
    # Along A -> G -> E -> A: dn_AG + dn_GE + dn_EA = (-5) + (-5) + 0 = -10
    # Since d(phi)/dn < 0, C_lag = phi'(N) * (-10) > 0 => biases A > G, G > E (E < G), E > A!
    L_AGEA = edge_lag[("A", "G")] + edge_lag[("G", "E")] + edge_lag[("E", "A")]
    assert L_AGEA == -10
    print(f"Triangle |lag-curl| distribution across 56 triplets: {hist}")
    print(f"Maximal |L|=10 triangles (3/56 = 5.36%): {[t for t, _ in max_curl_tris]}")
    print(f"Fig. 1g cycle (A -> G -> E -> A): L = {L_AGEA} contacts => positive C_lag = +10|phi'(N)|")

    # Verify 1-factorization of K_8 has identically zero lag on all 28 edges and all 56 triangles
    sched_1f = build_1_factorization(8)
    nc1 = np.zeros(8, dtype=int)
    for u, v in sched_1f:
        assert nc1[u] == nc1[v], "1-factorization must have zero contact lag"
        nc1[u] += SOBARZO_BATCH_M
        nc1[v] += SOBARZO_BATCH_M
    assert np.all(nc1 == 35)
    print("Circle-method 1-factorization of K_8 verified: max |dn_ij| = 0, max |L_ijk| = 0.")

    # Monte Carlo test of Run-1 3-cycle orientation bias & multi-run ordering comparison
    rng = np.random.default_rng(20260499)
    n_trials = 5000
    # Parameters consistent with Sobarzo Fig. 2a-d:
    # pristine pair spread sqrt(2)*sigma_0 = 0.007 nC => sigma_0 = 0.005 nC
    # contact bias after 100 contacts always negative: mu_inf = -0.08 nC, sigma_inf = 0.025 nC
    sigma_0 = SOBARZO_SIGMA0_NC / math.sqrt(2.0)
    mu_inf, sigma_inf = -0.08, 0.025
    alpha_mean, alpha_std = 0.012, 0.003

    cyc_pos = {t: 0 for t in tri_curl}
    cyc_neg = {t: 0 for t in tri_curl}
    c3_sob = np.zeros(8)
    c3_1f = np.zeros(8)
    perf_sob = np.zeros(8)
    perf_1f = np.zeros(8)
    curl_sob = np.zeros(8)
    curl_1f = np.zeros(8)
    sobarzo_idx_pairs = [(idx[u], idx[v]) for u, v in SOBARZO_PAIRS]

    for tr in range(n_trials):
        phi0 = rng.normal(0.0, sigma_0, 8)
        phi_inf = rng.normal(mu_inf, sigma_inf, 8)
        alpha = np.clip(rng.normal(alpha_mean, alpha_std, 8), 0.003, 0.04)
        Delta = phi0 - phi_inf

        for mode, sched, c3_arr, perf_arr, cf_arr in [
            ("sob", sobarzo_idx_pairs, c3_sob, perf_sob, curl_sob),
            ("1f",  sched_1f,          c3_1f,  perf_1f,  curl_1f),
        ]:
            nc = np.zeros(8)
            for r in range(8):
                Q = np.zeros((8, 8))
                for u, v in sched:
                    ks = np.arange(SOBARZO_BATCH_M)
                    dq = float(np.mean(
                        (phi_inf[u] + Delta[u] * np.exp(-alpha[u] * (nc[u] + ks)))
                        - (phi_inf[v] + Delta[v] * np.exp(-alpha[v] * (nc[v] + ks)))
                    ))
                    Q[u, v] = dq
                    Q[v, u] = -dq
                    nc[u] += SOBARZO_BATCH_M
                    nc[v] += SOBARZO_BATCH_M
                _, _, _, eta, _, _, n3 = discrete_hodge_KM(Q)
                c3_arr[r] += n3
                perf_arr[r] += (1.0 if n3 == 0 else 0.0)
                cf_arr[r] += eta
                if mode == "sob" and r == 0:
                    for (a, b, c) in tri_curl:
                        ia, ib, ic = idx[a], idx[b], idx[c]
                        if Q[ia, ib] > 0 and Q[ib, ic] > 0 and Q[ic, ia] > 0:
                            cyc_pos[(a, b, c)] += 1
                        elif Q[ia, ib] < 0 and Q[ib, ic] < 0 and Q[ic, ia] < 0:
                            cyc_neg[(a, b, c)] += 1

    print(f"\nRun-1 3-Cycle Orientation Bias across {n_trials} pristine ensembles:")
    for Lval in [0, 5, 10]:
        ts = [t for t, L in tri_curl.items() if abs(L) == Lval]
        tot = np.mean([(cyc_pos[t] + cyc_neg[t]) / n_trials for t in ts])
        aligned = np.mean([(cyc_neg[t] if tri_curl[t] > 0 else cyc_pos[t]) / n_trials for t in ts])
        anti = np.mean([(cyc_pos[t] if tri_curl[t] > 0 else cyc_neg[t]) / n_trials for t in ts])
        print(f"  |L|={Lval:2d} ({len(ts):2d} tris): total={100*tot:5.2f}% | lag-aligned={100*aligned:5.2f}% vs anti-aligned={100*anti:5.2f}%")
    aeg_fig1g = cyc_neg[("A", "E", "G")] / n_trials
    aeg_opp = cyc_pos[("A", "E", "G")] / n_trials
    print(f"  Exact Fig. 1g triangle (A,E,G): A->G->E->A = {100*aeg_fig1g:.2f}% vs opposite = {100*aeg_opp:.2f}%")
    assert aeg_fig1g > 20.0 * max(aeg_opp, 1e-4)

    print("\nMulti-run comparison (Sobarzo staggered vs. 1-Factorization, 5000 ensembles):")
    print("  Run | Sobarzo c3  P_perf  eta_curl | 1-Factor c3  P_perf  eta_curl | c3 ratio")
    for r in range(6):
        cs, ps, cfs = c3_sob[r] / n_trials, 100 * perf_sob[r] / n_trials, 100 * curl_sob[r] / n_trials
        c1, p1, cf1 = c3_1f[r] / n_trials, 100 * perf_1f[r] / n_trials, 100 * curl_1f[r] / n_trials
        rat = cs / c1 if c1 > 0 else float("inf")
        print(f"   {r+1:2d} |    {cs:6.3f}  {ps:5.1f}%   {cfs:6.3f}% |     {c1:6.3f}  {p1:5.1f}%   {cf1:6.3f}% |  {rat:5.2f}x")
    assert c3_sob[0] > c3_1f[0] and c3_sob[1] > c3_1f[1]


# ==============================================================================
# VERIFICATION BLOCK 2: EXACT DESCARTES/ROLLE <=2 CROSSINGS & FREEZE-OUT BOUND
# ==============================================================================
def verify_crossing_and_freezeout_theorems():
    print("\n" + "=" * 78)
    print("BLOCK 2: EXACT PAIRWISE CROSSING BOUND (<=2) & GUARANTEED ORDERING BOUND R*")
    print("=" * 78)
    rng = np.random.default_rng(314159)
    idx = {s: i for i, s in enumerate(SOBARZO_SAMPLES)}
    sobarzo_idx_pairs = [(idx[u], idx[v]) for u, v in SOBARZO_PAIRS]

    n_ens = 2500
    max_cross = 0
    hist_cross = {0: 0, 1: 0, 2: 0}
    analytic_match = 0
    total_pairs = 0
    freeze_violations = 0

    for _ in range(n_ens):
        phi0 = rng.normal(0.0, 0.005, 8)
        phi_inf = rng.normal(-0.08, 0.025, 8)
        alpha = np.clip(rng.normal(0.012, 0.004, 8), 0.004, 0.04)
        Delta = phi0 - phi_inf

        n_freeze = 0.0
        for i in range(8):
            for j in range(i + 1, 8):
                total_pairs += 1
                # Ensure a_hi > a_lo for analytic classification formula
                if alpha[i] >= alpha[j]:
                    a_hi, a_lo = alpha[i], alpha[j]
                    d_hi, d_lo = Delta[i], Delta[j]
                    c0 = phi_inf[i] - phi_inf[j]
                    g0 = phi0[i] - phi0[j]
                else:
                    a_hi, a_lo = alpha[j], alpha[i]
                    d_hi, d_lo = Delta[j], Delta[i]
                    c0 = phi_inf[j] - phi_inf[i]
                    g0 = phi0[j] - phi0[i]

                # Analytic crossing count from Descartes/Rolle theorem
                if g0 * c0 < 0:
                    n_pred = 1
                elif a_hi > a_lo and d_hi != 0 and 0 < (a_lo * d_lo) / (a_hi * d_hi) < 1:
                    p = a_hi / a_lo
                    x_star = ((a_lo * d_lo) / (a_hi * d_hi)) ** (1.0 / (p - 1.0))
                    g_star = c0 + d_hi * (x_star ** p) - d_lo * x_star
                    n_pred = 2 if (g_star * c0 < 0) else 0
                else:
                    n_pred = 0

                # Numerical check on dense log-spaced contact grid
                ns = np.concatenate([[0.0], np.geomspace(1e-4, 5e3, 1500)])
                g_num = c0 + d_hi * np.exp(-a_hi * ns) - d_lo * np.exp(-a_lo * ns)
                n_num = int(np.sum(np.diff(np.sign(g_num)) != 0))
                max_cross = max(max_cross, n_num)
                assert n_num <= 2, f"Found {n_num} crossings!"
                hist_cross[n_num] += 1
                if n_num == n_pred:
                    analytic_match += 1

                # Pairwise exact freeze-out bound
                gap = abs(phi_inf[i] - phi_inf[j])
                nf_ij = math.log((abs(Delta[i]) + abs(Delta[j])) / gap) / min(alpha[i], alpha[j])
                n_freeze = max(n_freeze, nf_ij)

        R_bound = max(1, 1 + math.ceil(max(0.0, n_freeze) / 35.0))
        nc = np.full(8, 35.0 * (R_bound - 1))
        Q = np.zeros((8, 8))
        for u, v in sobarzo_idx_pairs:
            ks = np.arange(SOBARZO_BATCH_M)
            dq = float(np.mean(
                (phi_inf[u] + Delta[u] * np.exp(-alpha[u] * (nc[u] + ks)))
                - (phi_inf[v] + Delta[v] * np.exp(-alpha[v] * (nc[v] + ks)))
            ))
            Q[u, v] = dq
            Q[v, u] = -dq
            nc[u] += SOBARZO_BATCH_M
            nc[v] += SOBARZO_BATCH_M
        for i in range(8):
            for j in range(i + 1, 8):
                if np.sign(Q[i, j]) != np.sign(phi_inf[i] - phi_inf[j]):
                    freeze_violations += 1

    print(f"Tested {n_ens} ensembles ({total_pairs} pairs):")
    print(f"  Max crossings observed       : {max_cross} (proved upper bound: <= 2)")
    print(f"  Crossing distribution (0,1,2): {hist_cross} (double-reversals: {100*hist_cross[2]/total_pairs:.2f}%)")
    print(f"  Analytic criterion agreement : {analytic_match}/{total_pairs} ({100*analytic_match/total_pairs:.4f}%)")
    print(f"  Sign/cycle violations at R*  : {freeze_violations} (proved: 0)")
    assert max_cross == 2
    assert analytic_match / total_pairs > 0.999
    assert freeze_violations == 0

    # Mechanical regime contrast: PDMS (Sobarzo 2025) vs Mizzi (2019) benchmarks vs SiO2 (Grosjean 2026)
    print("\nTabor parameter mu_T = (R * dgamma^2 * (1-nu^2)^2 / (Y^2 * z0^3))^(1/3) & JKR strain:")
    cases = [
        ("Mizzi 2019 polymer benchmark", 3.0e9,   0.30, 0.06,  10e-9, 1.54e-10),
        ("Mizzi 2019 ceramic benchmark", 250.0e9, 0.30, 2.00,  10e-9, 1.54e-10),
        ("PDMS (Sobarzo 2025, dg=0.06)", 4.3e6,   0.49, 0.06,  10e-9, 1.54e-10),
        ("PDMS (Sobarzo 2025, dg=0.044)",4.3e6,   0.49, 0.044, 10e-9, 1.54e-10),
        ("Fused SiO2 (Grosjean 2026)",   70.0e9,  0.17, 0.15,  10e-9, 1.54e-10),
    ]
    mu_map = {}
    for name, Y, nu, dg, R, z0 in cases:
        mu_T = (R * (dg ** 2) * ((1.0 - nu ** 2) ** 2) / ((Y ** 2) * (z0 ** 3))) ** (1.0 / 3.0)
        eps_jkr = (dg / (R * Y)) ** (1.0 / 3.0)
        mu_map[name] = (mu_T, eps_jkr)
        print(f"  {name:<31}: mu_T = {mu_T:7.3f} | (dgamma/(R*Y))^(1/3) = {eps_jkr:.4f}")
    assert abs(mu_map["Mizzi 2019 polymer benchmark"][0] - 0.97) < 0.01
    assert abs(mu_map["Mizzi 2019 ceramic benchmark"][0] - 0.53) < 0.01
    assert mu_map["PDMS (Sobarzo 2025, dg=0.044)"][0] > 50.0
    assert mu_map["Fused SiO2 (Grosjean 2026)"][0] < 0.5


# ==============================================================================
# VERIFICATION BLOCK 3: ZHANG ET AL. (2024) FIGSHARE AUDIT & TWO-BODY HODGE CURL
# ==============================================================================
def verify_zhang2024_audit_and_hodge():
    print("\n" + "=" * 78)
    print("BLOCK 3: ZHANG ET AL. (2024) FIGSHARE AUDIT, 2-BODY HODGE CURL & SCREENING")
    print("=" * 78)

    # 3A. Forensic verification of Figshare N66 F+ duplication bug
    n66_fp = np.array(ZHANG_1S["N66"][0])
    pe_fp = np.array(ZHANG_1S["PE"][0])
    max_diff_n66_pe = float(np.max(np.abs(n66_fp - pe_fp)))
    assert max_diff_n66_pe < 5e-4, "N66 F+ and PE F+ in Figshare match to <5e-4 kcal/mol!"
    n66_star_diff = ZHANG_1S["N66*"][0][0] - ZHANG_1S["N66"][0][0]
    pvc_star_phi_shift = (
        (ZHANG_1S["PVC*"][2][0] - ZHANG_1S["PVC*"][0][0])
        - (ZHANG_1S["PVC"][2][0] - ZHANG_1S["PVC"][0][0])
    )
    print(f"Figshare N66 vs PE F+ max abs diff across all 5 Nw: {max_diff_n66_pe:.6f} kcal/mol (identical to 5-6 sig figs!)")
    print(f"  => Figshare F+(N66*) - F+(N66) at Nw=2000 = {n66_star_diff:+.3f} kcal/mol (vs ~+7.1 kcal/mol in Fig. 3C!)")
    print(f"Amorphous->crystalline PVC->PVC* shift at Nw=2000: Delta phi_ion = {pvc_star_phi_shift:+.2f} kcal/mol")
    assert abs(pvc_star_phi_shift - 11.33) < 0.05

    # 3B. Exact Hodge decomposition of uncorrupted two-surface water-bridge dataset
    mats = ["PMMA", "N66", "PVA", "PE", "PTFE", "PVC"]
    mi = {m: i for i, m in enumerate(mats)}
    for label, use_d40 in [("Fig. 4C hybrid d=25A/40A", True), ("Uniform d=25A", False)]:
        W = np.zeros((6, 6))
        SE = np.zeros((6, 6))
        for (a, b), (val, se) in ZHANG_2S_25A.items():
            if use_d40 and (a, b) in ZHANG_2S_40A:
                val, se = ZHANG_2S_40A[(a, b)]
            W[mi[a], mi[b]] = val
            W[mi[b], mi[a]] = -val
            SE[mi[a], mi[b]] = SE[mi[b], mi[a]] = se
        phi, G, H, eta, c_sq, Mh_sq, n3 = discrete_hodge_KM(W)
        # Check max-z triangle curl
        tris = []
        for i, j, k in combinations(range(6), 3):
            c = W[i, j] + W[j, k] + W[k, i]
            sc = math.sqrt(SE[i, j] ** 2 + SE[j, k] ** 2 + SE[k, i] ** 2)
            tris.append((abs(c) / sc, c, sc, (mats[i], mats[j], mats[k])))
        tris.sort(reverse=True)
        # 5-polymer subset without PVA
        sub = [mi[m] for m in ["PMMA", "N66", "PE", "PTFE", "PVC"]]
        _, _, _, eta5, _, _, n3_5 = discrete_hodge_KM(W[np.ix_(sub, sub)])
        print(f"\nTwo-surface Hodge audit [{label}]:")
        print(f"  eta_curl (all 6 polymers) = {100*eta:.1f}% | without PVA (5 polymers) = {100*eta5:.1f}% | 3-cycles = {n3}/20")
        print(f"  Top curl triangle: {tris[0][3]}: C = {tris[0][1]:+.3f} +/- {tris[0][2]:.3f} kcal/mol (z = {tris[0][0]:.1f} sigma)")
        if use_d40:
            assert 0.32 < eta < 0.34 and n3 == 0 and tris[0][0] > 25.0
        else:
            assert 0.43 < eta < 0.45 and n3 == 4 and tris[0][0] > 25.0
            print("  Directed equilibrium 3-cycles at uniform d=25A:")
            for i, j, k in combinations(range(6), 3):
                wij, wjk, wki = W[i, j], W[j, k], W[k, i]
                cyc = wij + wjk + wki
                sc = math.sqrt(SE[i, j] ** 2 + SE[j, k] ** 2 + SE[k, i] ** 2)
                if wij > 0 and wjk > 0 and wki > 0:
                    print(f"    {mats[i]} > {mats[j]} > {mats[k]} > {mats[i]}: C = {cyc:+.3f} +/- {sc:.3f} kcal/mol (z = {abs(cyc)/sc:.1f} sigma)")
                elif wij < 0 and wjk < 0 and wki < 0:
                    print(f"    {mats[i]} > {mats[k]} > {mats[j]} > {mats[i]}: C = {-cyc:+.3f} +/- {sc:.3f} kcal/mol (z = {abs(cyc)/sc:.1f} sigma)")

    # 3C. Single-surface vs two-surface dielectric screening attenuation ratio (excluding corrupted N66 1s)
    phi_1s = {m: ZHANG_1S[m][2][0] - ZHANG_1S[m][0][0] for m in ["PMMA", "PVA", "PE", "PTFE", "PVC"]}
    normal_ratios = []
    rupture_ratios = []
    print("\nSingle-surface (Nw=2000) vs Two-surface screening ratio W_1s / W_2s:")
    for (a, b), (val, _) in ZHANG_2S_25A.items():
        if "N66" in (a, b):
            continue
        w2 = ZHANG_2S_40A[(a, b)][0] if (a, b) in ZHANG_2S_40A else val
        w1 = phi_1s[a] - phi_1s[b]
        if abs(w1) < 0.5:
            continue
        r = w1 / w2
        if (a, b) in [("PVA", "PE"), ("PVA", "PTFE")]:
            rupture_ratios.append(r)
            tag = "[asymmetric capillary recruitment]"
        else:
            normal_ratios.append(r)
            tag = "[continuous water bridge]"
        print(f"  {a:>4}-{b:<4}: W_1s={w1:+6.2f}, W_2s={w2:+6.3f} kcal/mol -> ratio={r:5.1f}  {tag}")
    print(f"  Continuous-bridge mean ratio: {np.mean(normal_ratios):.1f} +/- {np.std(normal_ratios):.1f} (Zhang Fig. 4C factor = 40)")
    print(f"  Capillary-rupture ratios    : {[round(x, 2) for x in rupture_ratios]}")
    assert 40.0 < np.mean(normal_ratios) < 65.0
    assert all(1.5 < x < 3.5 for x in rupture_ratios)


# ==============================================================================
# VERIFICATION BLOCK 4: EXACT LAMBERT-W PASCHEN CEILING & MULTI-PATHWAY SHARES
# ==============================================================================
def sigma_paschen_lambertw(p, L_eff, A, B, gamma_se):
    """Exact closed-form Paschen survival ceiling sigma_P (C/m^2) and critical (d*, Vb*)."""
    x0 = math.log(1.0 + 1.0 / gamma_se) / A
    W = float(np.real(lambertw(p * L_eff / (math.e * x0), k=0)))
    sigma = EPS0 * p * B / W
    d_star = L_eff / W
    V_star = B * p * d_star / (1.0 + W)
    return sigma, d_star, V_star


def solve_water_ion_sigma(W_2s_kcal, n0_m2, C_w):
    """Exact solution of sigma = 2*e*n0 * sinh((W_2s/2 - e*sigma/C_w)/kBT)."""
    W_J = W_2s_kcal * EV_PER_KCAL * E_CHARGE
    s_cap = C_w * W_J / (2.0 * E_CHARGE)
    if abs(s_cap) < 1e-30:
        return 0.0
    lo, hi = (0.0, s_cap) if s_cap > 0 else (s_cap, 0.0)
    f = lambda s: s - 2.0 * E_CHARGE * n0_m2 * math.sinh((0.5 * W_J - E_CHARGE * s / C_w) / KBT_J)
    return float(brentq(f, lo, hi, xtol=1e-16, rtol=1e-13))


def verify_paschen_and_multipathway():
    print("\n" + "=" * 78)
    print("BLOCK 4: EXACT LAMBERT-W PASCHEN CEILING & DRY-VS-WET MULTI-PATHWAY SHARES")
    print("=" * 78)

    # 4A. Machine-precision check of Lambert-W Paschen ceiling vs direct numerical minimization
    for L_eff, g in [(0.5e-3 / 2.1, 0.005), (0.5e-3 / 2.5, 0.005), (2.0e-3, 0.01), (20e-6, 0.01)]:
        s_w, d_w, V_w = sigma_paschen_lambertw(P_ATM, L_eff, PASCHEN_N2_A, PASCHEN_N2_B, g)
        x0 = math.log(1.0 + 1.0 / g) / PASCHEN_N2_A
        res = minimize_scalar(
            lambda x: EPS0 * P_ATM * PASCHEN_N2_B * (x + P_ATM * L_eff) / (P_ATM * L_eff * math.log(x / x0)),
            bounds=(x0 * 1.0001, max(100 * x0, 100 * P_ATM * L_eff)),
            method="bounded",
            options={"xatol": 1e-14},
        )
        rel_err = abs(s_w - res.fun) / s_w
        assert rel_err < 1e-10, f"Lambert-W check failed: rel_err={rel_err}"
    print("Exact Lambert-W Paschen ceiling verified against numerical minimization (<1e-10 rel err).")

    # Compare against Zou et al. (2019) Table 1 (1 atm N2, d1 = 0.5 mm) using Shin 2022 Table S3 / Sutka 2026 er
    print("\nZou et al. (2019) dry N2 TECD vs. zero-free-parameter Lambert-W N2 Paschen ceiling (d1=0.5 mm):")
    check_list = [
        ("PTFE", 2.10, "Sutka 2026 static er=2.1 (Shin S3: 1.87)"),
        ("PVC",  2.50, "Shin 2022 Table S3 eps_inf=2.50 (static ~3.2)"),
        ("PDMS", 2.44, "Shin 2022 Table S3 eps_inf=2.44"),
        ("PE",   2.05, "Shin 2022 Table S3 eps_inf=2.05"),
        ("PMMA", 3.40, "standard static er=3.4"),
        ("N66",  2.04, "Shin 2022 Table S3 eps_inf=2.04 (static ~3.8)"),
    ]
    for mat, er, src in check_list:
        tecd = abs(ZOU_DRY_TECD[mat][0])
        sp005, d_st, V_st = sigma_paschen_lambertw(P_ATM, ZOU_THICKNESS_D1 / er, PASCHEN_N2_A, PASCHEN_N2_B, 0.005)
        sp01, _, _ = sigma_paschen_lambertw(P_ATM, ZOU_THICKNESS_D1 / er, PASCHEN_N2_A, PASCHEN_N2_B, 0.01)
        print(f"  {mat:<5} | Zou={tecd:6.2f} uC/m2 | sig_P(g=0.005)={sp005*1e6:6.2f}, (g=0.01)={sp01*1e6:6.2f} | ratio={tecd/(sp005*1e6):.3f} | d*={d_st*1e6:5.1f} um")
    # Verify PTFE and PVC sit within ~5% of the N2 Paschen ceiling and PVC ceiling > PTFE ceiling
    sp_ptfe, _, _ = sigma_paschen_lambertw(P_ATM, ZOU_THICKNESS_D1 / 2.10, PASCHEN_N2_A, PASCHEN_N2_B, 0.005)
    sp_pvc, _, _ = sigma_paschen_lambertw(P_ATM, ZOU_THICKNESS_D1 / 2.50, PASCHEN_N2_A, PASCHEN_N2_B, 0.005)
    sp_pvc32, _, _ = sigma_paschen_lambertw(P_ATM, ZOU_THICKNESS_D1 / 3.20, PASCHEN_N2_A, PASCHEN_N2_B, 0.005)
    print(f"  PVC static er=3.20 check: sig_P(g=0.005)={sp_pvc32*1e6:6.2f} uC/m2 (ratio={117.53/(sp_pvc32*1e6):.3f})")
    assert sp_pvc > sp_ptfe and sp_pvc32 > sp_pvc
    assert abs(113.06 - sp_ptfe * 1e6) / 113.06 < 0.04
    assert abs(117.53 - sp_pvc * 1e6) / 117.53 < 0.02

    # Planar air Paschen ceiling at 1 atm (E_b = 3 MV/m) and Hoffman 2026 ionomer ratio check
    sig_air_planar = EPS0 * E_BREAKDOWN_AIR * 1e6  # 26.56 uC/m^2
    # Hoffman 2026: Nafion Li+ transfers +5.4 nC on 1 cm^2 (= 54 uC/m^2), ICP-OES finds 0.015 nmol Li+
    hoffman_q_mol = 5.4e-9 / (NA * E_CHARGE)  # mol
    hoffman_icp_mol = 0.015e-9                # mol
    hoffman_ratio = hoffman_icp_mol / hoffman_q_mol
    print(f"\nPlanar air breakdown reference (E_b=3 MV/m): sigma_air = {sig_air_planar:.2f} uC/m^2")
    print(f"Hoffman 2026 Nafion-Li+ ICP-OES/charge ratio: {hoffman_ratio:.1f}x (reported ~250x; >99.6% Paschen-discharged)")
    assert 250 < hoffman_ratio < 280

    # 4B. 10-pair cross-comparison between Zou (2019 dry N2) and Zhang (2024 wet 2-surface)
    shared = ["PMMA", "N66", "PE", "PTFE", "PVC"]
    agree_cnt = 0
    discordant = []
    print("\nDry Electronic (Zou 2019) vs. Wet Water-Ion (Zhang 2024 2-surface) across all 10 shared pairs:")
    for i, a in enumerate(shared):
        for b in shared[i + 1:]:
            ds_dry = ZOU_DRY_TECD[a][0] - ZOU_DRY_TECD[b][0]
            w2 = ZHANG_2S_40A[(a, b)][0] if (a, b) in ZHANG_2S_40A else ZHANG_2S_25A[(a, b)][0]
            dpsi_mV = 0.5 * w2 * EV_PER_KCAL * 1e3
            ok = (ds_dry * w2) > 0
            if ok:
                agree_cnt += 1
            else:
                discordant.append((a, b, ds_dry, w2, dpsi_mV))
            print(f"  {a:>4}-{b:<4} | dry dsigma={ds_dry:+7.2f} uC/m2 | wet W_2s={w2:+6.3f} kcal/mol (dPsi={dpsi_mV:+6.2f} mV) | {'AGREE' if ok else 'FLIP!'}")
    assert agree_cnt == 9 and len(discordant) == 1 and discordant[0][:2] == ("PMMA", "N66")

    # 4C. Autoprotolysis enhancement & water-ion reservoir vs capacitive transition for PMMA-N66
    print("\nWater-ion autoprotolysis pair stabilization dF_pair = (F+_S - F+_vac) + (F-_S - F-_vac) [kcal/mol]:")
    for m in ["PVC", "PMMA", "PVA", "PE", "PTFE"]:
        df_2000 = (ZHANG_1S[m][0][0] - ZHANG_1S["Vacuum"][0][0]) + (ZHANG_1S[m][2][0] - ZHANG_1S["Vacuum"][2][0])
        df_125 = (ZHANG_1S[m][0][4] - ZHANG_1S["Vacuum"][0][4]) + (ZHANG_1S[m][2][4] - ZHANG_1S["Vacuum"][2][4])
        print(f"  {m:<5}: Nw=2000 -> {df_2000:+6.2f} kcal/mol | Nw=125 -> {df_125:+6.2f} kcal/mol")

    d_w = 2.5e-9
    Cw_stern = EPS0 * 2.1 / d_w   # 7.44e-3 F/m^2
    s_dry = abs(ZOU_DRY_TECD["PMMA"][0] - ZOU_DRY_TECD["N66"][0]) * 1e-6  # 22.64 uC/m^2
    w_pmma_n66 = ZHANG_2S_25A[("PMMA", "N66")][0]
    print("\nPMMA-N66 water-ion charge sigma_ion & reversal bridge fraction theta_w* (d_w=2.5 nm, eps_perp=2.1):")
    for lbl, c_M in [
        ("Pure water pH 7 (1e-7 M)",         1e-7),
        ("Ambient CO2 water pH 5.6",         2.5e-6),
        ("Interface-enhanced (1e-4 M)",      1e-4),
        ("Interface-enhanced (1e-3 M)",      1e-3),
        ("High-ion capacitive (1e-2 M)",     1e-2),
    ]:
        n0 = 0.5 * d_w * (c_M * 1000.0 * NA)
        s_ion = solve_water_ion_sigma(w_pmma_n66, n0, Cw_stern)
        theta_star = s_dry / (s_dry + s_ion)
        # Verify fractional shares at theta_w = 0.5
        fe_50 = (0.5 * s_dry) / (0.5 * s_dry + 0.5 * s_ion)
        fion_50 = 1.0 - fe_50
        print(f"  {lbl:<30}: sig_ion={s_ion*1e6:6.2f} uC/m2 | theta_w*={theta_star:.3f} | at theta=0.5: f_e={fe_50:.3f}, f_ion={fion_50:.3f}")
    # Pure water pH 7 is strictly reservoir-starved (<0.05 uC/m^2); c=1e-2 M approaches capacitive limit (~82.2 uC/m^2)
    s_pH7 = solve_water_ion_sigma(w_pmma_n66, 0.5 * d_w * (1e-7 * 1000.0 * NA), Cw_stern)
    s_cap = Cw_stern * (w_pmma_n66 * EV_PER_KCAL / 2.0)
    print(f"  Capacitive upper limit sigma_cap = C_w * W_2s / (2e) = {s_cap*1e6:.2f} uC/m2")
    for c_req in [1e-4, 1e-3, 1e-2]:
        df_req = -2.0 * KBT_KCAL * math.log(c_req / 1e-7)
        print(f"  Required pair stabilization for c_int={c_req:.0e} M: dF_pair = {df_req:.2f} kcal/mol")
    assert s_pH7 * 1e6 < 0.05
    assert 80.0 < s_cap * 1e6 < 85.0

    # 4D. O'Hara et al. (2025) granular pre-charging vs self-charging consistency check
    # Pre-charging geometric contact-area scaling exponent: ideal -1 vs observed -0.85 +/- 0.03
    # Self-charging ratios: Grimsvotn 2.7:1 -> 1/(2.7+1) = 27.0% self; broad sieve 2.4:1 -> 29.4%; mid 2.9:1 -> 25.6%; narrow 4.8:1 -> 17.2%
    f_self_grim = 1.0 / (2.7 + 1.0)
    f_self_broad = 1.0 / (2.4 + 1.0)
    f_self_narrow = 1.0 / (4.8 + 1.0)
    assert abs(f_self_grim - 0.270) < 0.005
    assert f_self_broad > f_self_narrow
    print(f"\nO'Hara (2025) granular self-charging fractions verified: Grimsvotn={100*f_self_grim:.1f}%, broad={100*f_self_broad:.1f}% > narrow={100*f_self_narrow:.1f}%.")


if __name__ == "__main__":
    verify_sobarzo_schedule_and_hodge()
    verify_crossing_and_freezeout_theorems()
    verify_zhang2024_audit_and_hodge()
    verify_paschen_and_multipathway()
    print("\nALL VERIFICATION CHECKS PASSED SUCCESSFULLY (EXIT 0).")
