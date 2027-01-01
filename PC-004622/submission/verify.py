#!/usr/bin/env python3
"""
Verification script for PC-004622 (PC-4622, revised):
Quantitative odd-even staggering of fission charge yields from microscopic dynamics.

Verifies (offline, Python stdlib + numpy/scipy only):
1. Exact general bipartite thermal-HFB/BCS parity-projection determinant identity
   for ARBITRARY non-diagonal canonical overlap matrices O_L[k, l] = <k|Theta_L|l>,
   verified directly against literal full 2^(2M)-dimensional Fock-space enumeration
   (NOT a factorized pair model), including:
   - Reviewer's counterexample: fully occupied (phi_L +/- phi_R)/sqrt(2) orbitals
     (exact Fock = exact determinant = +1; diagonal product formula = 0).
   - Random real symmetric and complex Hermitian non-diagonal O_L at T=0 and T>0.
   - General 2M x 2M O_full with Kramers mixing <k|Theta_L|lbar> != 0 via 4M x 4M det.
   - Automatically diagonal separated-fragment limit delta_p^sep(T).
   - Exact P_{Z_0}-projected deflated HFB vacuum reaching delta_p = -1 (c_odd^2 = 1).
2. Experimental benchmark reconciliation between D. Ramos et al. PRC 107, L021601 (2023)
   (arXiv:2302.13856) and D. Ramos et al. PRC 113, 054611 (2026) (arXiv:2605.27234):
   - Exact agreement (<= 0.18% on Z_H = 50..58; <= 0.09% on Z_H = 51..58) on interpolated delta_Z(Z_H).
   - Exact algebraic annihilation of smooth log-systematics (c0 + c1*Z + c2*Z^2) by T_3.
   - Full uncertainty propagation reconciling plotted 1.8-3.0% elemental error bars
     (exact marker half-height floor 0.2344%) with the 4-10% systematic range stated in
     2605.27234 Sec. II (uncorrelated 4% and 10% bounds + smooth-correlated models +
     overlapping-stencil covariance), confirming that >3 sigma at 11.9 MeV does NOT
     survive uncorrelated 4% systematics while Li et al. (2504.07487) still fails even
     under 10% uncorrelated yield errors.
3. Direct SCIM 1D (arXiv:2608.07137 Fig. 19, particleZ.png; arXiv:2608.07131 Fig. 39)
   local Tracy delta(41.5), delta(42.5) evaluation, global delta_p cross-check, and
   conditional vs. proton-unconditional channel-mixture bounds on w_p.
4. Discrete-Gaussian Poisson summation aliasing theorem (strictly for Gaussians),
   explicit non-Gaussian/log-cubic smooth-envelope audit of Chen et al. (arXiv:2610.28044)
   showing ordering reversal ONLY at T=0.00 and 0.25 MeV (NOT at 0.50 or 0.75 MeV),
   and strictly matched complementary-charge comparisons (52.5 <-> 41.5, 53.5 <-> 40.5,
   and interpolated delta_Z(53)).
"""

import math
from itertools import product
import numpy as np


# =============================================================================
# 1. Published experimental & theoretical datasets (extracted from vector/PNG figures)
# =============================================================================

# Ramos et al., PRC 113, 054611 (2026), arXiv:2605.27234 Fig. 5 (YZ_PRC_multi1.eps)
# Light-half elemental yields (%), symmetric under Z <-> 94 - Z, full sum = 200%.
EXP_82 = {
    32: 0.126, 33: 0.162, 34: 1.064, 35: 2.074, 36: 4.670, 37: 6.473,
    38: 12.568, 39: 12.568, 40: 16.390, 41: 14.353, 42: 14.894, 43: 8.781,
    44: 4.850, 45: 0.613, 46: 0.325, 47: 0.198,
}
EXP_100 = {
    32: 0.270, 33: 0.307, 34: 1.659, 35: 2.849, 36: 4.868, 37: 6.906,
    38: 11.125, 39: 12.694, 40: 15.308, 41: 14.569, 42: 14.226, 43: 8.493,
    44: 4.850, 45: 1.100, 46: 0.595, 47: 0.397,
}
EXP_119 = {
    32: 0.234, 33: 0.126, 34: 1.947, 35: 2.777, 36: 4.904, 37: 7.068,
    38: 10.909, 39: 12.676, 40: 14.299, 41: 14.533, 42: 13.794, 43: 8.637,
    44: 5.157, 45: 1.695, 46: 0.829, 47: 0.847,
}

# Uncontaminated plotted error bars from heavy peak (Z_H = 94 - Z_L) of YZ_PRC_multi1.eps.
# Exact marker half-height = 3.25 pt * (20.0% / 277.25 pt) = 0.2344% (used where bar is inside marker).
MARKER_HALF_Y = 3.25 * (20.0 / 277.25)  # 0.234445%
EXP_82_ERR_PLOT = {
    36: 0.261, 37: MARKER_HALF_Y, 38: 0.252, 39: 0.316, 40: 0.352,
    41: 0.298, 42: 0.397, 43: 0.252, 44: MARKER_HALF_Y, 45: MARKER_HALF_Y,
}
EXP_100_ERR_PLOT = {
    36: MARKER_HALF_Y, 37: MARKER_HALF_Y, 38: MARKER_HALF_Y, 39: 0.271, 40: 0.280,
    41: 0.280, 42: 0.307, 43: MARKER_HALF_Y, 44: MARKER_HALF_Y, 45: MARKER_HALF_Y,
}
EXP_119_ERR_PLOT = {
    36: MARKER_HALF_Y, 37: MARKER_HALF_Y, 38: 0.280, 39: 0.289, 40: 0.361,
    41: 0.325, 42: 0.289, 43: 0.261, 44: MARKER_HALF_Y, 45: MARKER_HALF_Y,
}

# Ramos et al., PRC 107, L021601 (2023), arXiv:2302.13856 Fig. 1 (dz_Z_Pu_extra_sq.eps)
# Directly extracted interpolated local even-odd effect delta_Z(Z_H) (%) for 240Pu.
# E_Bf = 3.4, 5.0, 5.9 MeV correspond to exact same E* bins as Ex = 8.2, 10.0, 11.9 MeV in 2605.27234.
RAMOS2023_DZ_34 = {
    50: 26.32, 51: 11.88, 52: 7.67, 53: 8.12, 54: 7.67, 55: 9.87, 56: 12.03, 57: 11.43, 58: 8.97,
}
RAMOS2023_DZ_50 = {
    50: 16.39, 51: 8.22, 52: 6.02, 53: 4.91, 54: 3.51, 55: 4.36, 56: 5.51, 57: 4.96, 58: 3.16,
}
RAMOS2023_DZ_59 = {
    49: 4.11, 50: 9.57, 51: 5.66, 52: 4.46, 53: 2.41, 54: 0.70, 55: 2.06, 56: 3.76, 57: 3.81,
}
# Published error bars in dz_Z_Pu_extra_sq.eps at E_Bf = 5.9 MeV (negative => hidden inside marker half-height 1.83%)
RAMOS2023_ERR_59 = {
    49: 4.96, 50: 3.11, 51: 1.95, 52: -1.83, 53: -1.83, 54: -1.83, 55: -1.83, 56: -1.83, 57: 1.95,
}
# Schmitt 1984 (E_Bf = 0.6 MeV, Ex = 6.5 MeV) in Ramos 2023 dz_Z_Pu_extra_sq.eps:
RAMOS2023_SCHMITT_DZ = {53: (13.43, 1.10), 54: (11.53, -1.83), 55: (12.73, -1.83), 56: (13.78, -1.83)}

# Schmitt et al. (NPA 430, 21 (1984)) light-peak yields from Ramos 2026 Fig. 5 (Z_L = 35..42 only)
SCHMITT_65 = {
    35: 1.929, 36: 5.031, 37: 6.762, 38: 13.379,
    39: 12.784, 40: 18.031, 41: 14.641, 42: 17.256,
}

# Li et al. (PRC 2025, arXiv:2504.07487 Fig. 4a, fig4.eps): Generalized TDGCM (25 trajectories + DPNP)
LI2025_GTDGCM = {
    34: 0.25, 35: 1.04, 36: 3.95, 37: 4.35, 38: 4.48, 39: 5.54,
    40: 14.41, 41: 19.70, 42: 32.94, 43: 10.44, 44: 2.63,
}

# Carpentier et al. (arXiv:2608.07137 Fig. 19, particleZ.png, c_#=495): direct circle-center extraction (%)
# Note: yields for Z_l <= 39 and Z_l >= 45 are <= 0.3% (<= 0.1% for Z_l <= 39).
SCIM2026_PARTICLEZ = {40: 3.037, 41: 4.813, 42: 58.995, 43: 15.117, 44: 17.453}
SCIM2026_ADIA_PARTICLEZ = {40: 2.874, 41: 1.098, 42: 64.790, 43: 11.472, 44: 19.509}
# Individual channel c_odd^2 from Carpentier et al. (arXiv:2608.07131 Fig. 39, odd_Yz.png)
SCIM_ODD_YZ_495 = {"Adia": 0.1257, "p1/2": 0.4794, "p3/2": 0.4331, "p5/2": 0.4606, "p7/2": 0.4911, "p9/2": 0.1399}
SCIM_ODD_YZ_520 = {"Adia": 0.0010, "p1/2": 0.5520, "p3/2": 0.3477, "p5/2": 0.5236, "p7/2": 0.5043, "p9/2": 0.0060}

# Chen et al. (arXiv:2610.28044 Fig. 1a & 1d, figure1_2.pdf): Thermal DPNP (heavy fragment, 100%)
CHEN2026_SC = {
    0.00: {49: 0.053, 50: 1.775, 51: 5.142, 52: 39.038, 53: 17.874, 54: 26.609, 55: 5.690, 56: 3.169, 57: 0.476},
    0.25: {49: 0.098, 50: 3.514, 51: 13.929, 52: 40.494, 53: 24.445, 54: 14.559, 55: 2.516, 56: 0.413, 57: 0.024},
    0.50: {48: 0.000, 49: 0.006, 50: 1.158, 51: 13.180, 52: 43.926, 53: 34.612, 54: 6.708, 55: 0.401, 56: 0.009},
    0.75: {49: 0.036, 50: 1.194, 51: 10.933, 52: 35.133, 53: 37.252, 54: 13.517, 55: 1.830, 56: 0.101, 57: 0.002},
    1.00: {49: 0.178, 50: 2.255, 51: 12.575, 52: 30.983, 53: 33.580, 54: 16.322, 55: 3.680, 56: 0.399, 57: 0.021},
}
CHEN2026_FB = {
    0.00: {50: 1.117, 51: 17.745, 52: 71.718, 53: 9.112, 54: 0.307, 55: 0.001},
    0.25: {49: 0.001, 50: 0.929, 51: 14.904, 52: 62.824, 53: 19.752, 54: 1.555, 55: 0.035},
    0.50: {49: 0.007, 50: 0.915, 51: 12.283, 52: 47.173, 53: 33.240, 54: 6.029, 55: 0.346, 56: 0.007},
    0.75: {49: 0.041, 50: 1.321, 51: 11.872, 52: 36.622, 53: 36.121, 54: 12.340, 55: 1.597, 56: 0.084, 57: 0.001},
    1.00: {48: 0.007, 49: 0.178, 50: 2.255, 51: 12.575, 52: 30.983, 53: 33.580, 54: 16.322, 55: 3.680, 56: 0.399, 57: 0.017},
}


# =============================================================================
# Helper utilities
# =============================================================================

def mirror_full(half_dict):
    full = dict(half_dict)
    for z, y in half_dict.items():
        full[94 - z] = y
    return full


def tracy_delta(Y, min_y=0.01):
    res = {}
    for Z in sorted(Y):
        if all((Z + k) in Y and Y[Z + k] > min_y for k in range(4)):
            val = (((-1) ** (Z + 1)) / 8.0) * (
                math.log(Y[Z + 3]) - math.log(Y[Z]) - 3.0 * (math.log(Y[Z + 2]) - math.log(Y[Z + 1]))
            )
            res[Z + 1.5] = val
    return res


def tracy_cov(Y, cov_logY, z_mid_list):
    """Exact linear propagation of full covariance matrix of ln Y(Z) into Tracy delta(Z+3/2)."""
    zs_all = sorted(Y.keys())
    idx_map = {z: i for i, z in enumerate(zs_all)}
    m = len(z_mid_list)
    vals = np.zeros(m)
    J = np.zeros((m, len(zs_all)))
    for r, zm in enumerate(z_mid_list):
        Z = int(round(zm - 1.5))
        s = ((-1) ** (Z + 1)) / 8.0
        vals[r] = s * (math.log(Y[Z + 3]) - math.log(Y[Z]) - 3.0 * (math.log(Y[Z + 2]) - math.log(Y[Z + 1])))
        J[r, idx_map[Z]] = -s
        J[r, idx_map[Z + 1]] = +3.0 * s
        J[r, idx_map[Z + 2]] = -3.0 * s
        J[r, idx_map[Z + 3]] = +s
    cov_d = J @ cov_logY @ J.T
    return vals, np.sqrt(np.diag(cov_d)), cov_d


def ramos2023_interpolated_deltaZ(Y):
    """Ramos et al. PRC 107, L021601 (2023) SM Eqs. (5)-(7): tanh-corrected 2-point interpolation."""
    dt = {zm: math.tanh(v) for zm, v in tracy_delta(Y, min_y=1e-6).items()}
    return {Z: 0.5 * (dt[Z - 0.5] + dt[Z + 0.5]) for Z in range(48, 61) if (Z - 0.5) in dt and (Z + 0.5) in dt}


def stats_1d(Y):
    tot = sum(Y.values())
    even = sum(v for z, v in Y.items() if z % 2 == 0)
    odd = sum(v for z, v in Y.items() if z % 2 == 1)
    mu = sum(z * v for z, v in Y.items()) / tot
    var = sum(((z - mu) ** 2) * v for z, v in Y.items()) / tot
    sd = math.sqrt(var)
    skew = sum(((z - mu) ** 3) * v for z, v in Y.items()) / (tot * sd ** 3)
    kurt = sum(((z - mu) ** 4) * v for z, v in Y.items()) / (tot * sd ** 4) - 3.0
    return tot, (even - odd) / tot, mu, var, skew, kurt


def discrete_gaussian_aliasing(mu, var):
    zs = np.arange(int(round(mu)) - 30, int(round(mu)) + 31)
    p = np.exp(-0.5 * ((zs - mu) ** 2) / var)
    p /= p.sum()
    exact_sum = float(np.sum(((-1) ** zs) * p))
    num = sum(2.0 * math.exp(-0.5 * ((2 * k + 1) ** 2) * (math.pi ** 2) * var) * math.cos((2 * k + 1) * math.pi * mu) for k in range(8))
    den = 1.0 + sum(2.0 * math.exp(-2.0 * (m ** 2) * (math.pi ** 2) * var) * math.cos(2.0 * m * math.pi * mu) for m in range(1, 8))
    poisson_exact = num / den
    leading = 2.0 * math.exp(-0.5 * (math.pi ** 2) * var) * math.cos(math.pi * mu)
    return exact_sum, poisson_exact, leading


# =============================================================================
# TEST 1: Exact Non-Diagonal Bipartite Thermal-HFB/BCS Parity Theorem
#         (Verified against LITERAL 2^(2M)-dimensional Fock space!)
# =============================================================================

def exact_full_fock_generating_fn(u, v, f, O_full, theta_L, theta_R=0.0):
    """
    Literal full 2^(2M)-dimensional Fock-space computation of
        Z~(theta_L, theta_R) = Tr(D * exp(i*theta_L*N_L + i*theta_R*N_R))
    for ANY 2M x 2M Hermitian spatial overlap matrix O_full (0 <= O_full <= I_{2M})
    in interleaved canonical basis (0, 0bar, 1, 1bar, ..., M-1, (M-1)bar).
    Does NOT assume O_full is diagonal or block-diagonal.
    """
    M = len(u)
    dim = 2 * M
    # Exact compression of single-particle operator exp(i theta_L Theta_L + i theta_R Theta_R)
    # onto canonical space V_can (since Theta_L^2 = Theta_L in the full continuum space!):
    g_cc = np.exp(1j * theta_R) * np.eye(dim) + (np.exp(1j * theta_L) - np.exp(1j * theta_R)) * O_full

    pair_states = []
    for k in range(M):
        pair_states.append([
            ((1.0 - f[k]) ** 2, [(0b00, u[k]), (0b11, v[k])]),
            (f[k] ** 2,         [(0b00, -v[k]), (0b11, u[k])]),
            (f[k] * (1.0 - f[k]), [(0b10, 1.0)]),
            (f[k] * (1.0 - f[k]), [(0b01, 1.0)]),
        ])

    def bits_to_idx(mask):
        return [i for i in range(dim) if (mask >> i) & 1]

    total = 0.0 + 0.0j
    for choice in product(range(4), repeat=M):
        w = 1.0
        vec = {0: 1.0}
        for k, ch in enumerate(choice):
            wk, terms = pair_states[k][ch]
            w *= wk
            if w == 0.0:
                break
            nxt = {}
            for mask, amp in vec.items():
                for bits, c in terms:
                    add = 0
                    if bits & 0b10:
                        add |= (1 << (2 * k))
                    if bits & 0b01:
                        add |= (1 << (2 * k + 1))
                    nxt[mask | add] = nxt.get(mask | add, 0.0) + amp * c
            vec = nxt
        if w == 0.0:
            continue
        items = list(vec.items())
        expval = 0.0 + 0.0j
        for mI, cI in items:
            idxI = bits_to_idx(mI)
            for mJ, cJ in items:
                idxJ = bits_to_idx(mJ)
                if len(idxI) != len(idxJ):
                    continue
                me = 1.0 if len(idxI) == 0 else np.linalg.det(g_cc[np.ix_(idxI, idxJ)])
                expval += np.conj(cI) * cJ * me
        total += w * expval
    return total


def embed_block_O(O_L):
    """Build time-reversal-invariant 2M x 2M O_full with <k|Theta_L|lbar> = 0, <kbar|Theta_L|lbar> = O_L[l, k]."""
    M = O_L.shape[0]
    O_full = np.zeros((2 * M, 2 * M), dtype=complex)
    for k in range(M):
        for l in range(M):
            O_full[2 * k, 2 * l] = O_L[k, l]
            O_full[2 * k + 1, 2 * l + 1] = O_L[l, k]
    return O_full


def exact_det_generating_fn(u, v, f, O_L, theta_L, theta_R=0.0):
    """
    Exact M x M determinant identity (valid for arbitrary non-diagonal Hermitian O_L
    when <k|Theta_L|lbar> = 0):
        Z~(theta_L, theta_R) = det[I + (n - i*kap)(K - I)] * det[I + (n + i*kap)(K - I)]
    where K = exp(i*theta_R)*I + (exp(i*theta_L) - exp(i*theta_R))*O_L.
    """
    M = len(u)
    K = np.exp(1j * theta_R) * np.eye(M) + (np.exp(1j * theta_L) - np.exp(1j * theta_R)) * O_L
    n = (1.0 - f) * (v ** 2) + f * (u ** 2)
    kap = (1.0 - 2.0 * f) * u * v
    N_m = np.diag(n)
    Kap_m = np.diag(kap)
    return np.linalg.det(np.eye(M) + (N_m - 1j * Kap_m) @ (K - np.eye(M))) * \
           np.linalg.det(np.eye(M) + (N_m + 1j * Kap_m) @ (K - np.eye(M)))


def exact_4M_nambu_det(u, v, f, O_full, theta_L, theta_R=0.0):
    """
    Completely general 4M x 4M Nambu determinant identity valid even when <k|Theta_L|lbar> != 0:
        [Z~(theta_L, theta_R)]^2 = det(M_4M).
    """
    M = len(u)
    dim = 2 * M
    g_cc = np.exp(1j * theta_R) * np.eye(dim) + (np.exp(1j * theta_L) - np.exp(1j * theta_R)) * O_full
    rho = np.zeros((dim, dim), dtype=complex)
    kap = np.zeros((dim, dim), dtype=complex)
    for k in range(M):
        nk = (1.0 - f[k]) * (v[k] ** 2) + f[k] * (u[k] ** 2)
        kk = (1.0 - 2.0 * f[k]) * u[k] * v[k]
        rho[2 * k, 2 * k] = nk
        rho[2 * k + 1, 2 * k + 1] = nk
        kap[2 * k, 2 * k + 1] = kk
        kap[2 * k + 1, 2 * k] = -kk
    I = np.eye(dim)
    M4 = np.block([
        [(I - rho) + rho @ g_cc, kap @ (I - g_cc.T)],
        [kap.conj().T @ (g_cc - I), (I - rho.T) + rho.T @ g_cc.T],
    ])
    return np.linalg.det(M4)


def verify_quantum_parity_theorem():
    print("=== [1] Exact Bipartite Thermal-HFB/BCS Parity Theorem (Full 2^(2M) Fock Check) ===")

    # 1A. Reviewer's exact counterexample: |1>=(phi_L+phi_R)/sqrt(2), |2>=(phi_L-phi_R)/sqrt(2), v_1=v_2=1
    u_ce = np.array([0.0, 0.0])
    v_ce = np.array([1.0, 1.0])
    f_ce = np.array([0.0, 0.0])
    O_ce = np.array([[0.5, 0.5], [0.5, 0.5]])
    dp_fock_ce = exact_full_fock_generating_fn(u_ce, v_ce, f_ce, embed_block_O(O_ce), np.pi, 0.0).real
    dp_det_ce = exact_det_generating_fn(u_ce, v_ce, f_ce, O_ce, np.pi, 0.0).real
    # Equivalent T=0 form |det[u + i*v*(I - 2*O_L)]|^2
    dp_t0_ce = abs(np.linalg.det(np.diag(u_ce) + 1j * np.diag(v_ce) @ (np.eye(2) - 2.0 * O_ce))) ** 2
    # Naive diagonal product formula (uses only diagonal d_k = O_L[k, k])
    d_ce = np.diag(O_ce)
    dp_diag_naive = float(np.prod(1.0 - 4.0 * (v_ce ** 2) * d_ce * (1.0 - d_ce)))
    print(f"  [1A] Reviewer counterexample (v=[1,1], O=[[0.5,0.5],[0.5,0.5]]):")
    print(f"       Exact 2^4 Fock = {dp_fock_ce:+.12f}")
    print(f"       Exact det      = {dp_det_ce:+.12f} (T=0 form = {dp_t0_ce:+.12f}, err={abs(dp_fock_ce - dp_det_ce):.2e})")
    print(f"       Naive diag prod= {dp_diag_naive:+.12f} (FAILS by {abs(dp_fock_ce - dp_diag_naive):.1f} because O_12=0.5 != 0)")
    assert abs(dp_fock_ce - 1.0) < 1e-14
    assert abs(dp_det_ce - 1.0) < 1e-14
    assert abs(dp_t0_ce - 1.0) < 1e-14
    assert abs(dp_diag_naive - 0.0) < 1e-14

    # 1B. General non-diagonal real symmetric & complex Hermitian O_L (M=3, T=0 and finite T)
    rng = np.random.default_rng(2026)
    M = 3
    v3 = np.array([0.91, 0.63, 0.28])
    u3 = np.sqrt(1.0 - v3 ** 2)
    Ek3 = np.array([1.6, 1.05, 1.4])
    A_r = rng.normal(size=(M, M))
    Q_r, _ = np.linalg.qr(A_r)
    O_real = Q_r @ np.diag([0.15, 0.52, 0.88]) @ Q_r.T
    A_c = rng.normal(size=(M, M)) + 1j * rng.normal(size=(M, M))
    U_c, _ = np.linalg.qr(A_c)
    O_comp = U_c @ np.diag([0.12, 0.57, 0.91]) @ U_c.conj().T

    for label, O_L in [("Non-diag real sym O_L", O_real), ("Non-diag complex Herm O_L", O_comp)]:
        O_full = embed_block_O(O_L)
        for T in [0.0, 0.25, 0.50, 1.00]:
            f3 = np.zeros(M) if T == 0.0 else 1.0 / (1.0 + np.exp(Ek3 / T))
            # Exact even-total-Z parity delta_p(T) = (Z~(pi,0) + Z~(0,pi)) / (1 + Z~(pi,pi))
            z_p0_f = exact_full_fock_generating_fn(u3, v3, f3, O_full, np.pi, 0.0)
            z_0p_f = exact_full_fock_generating_fn(u3, v3, f3, O_full, 0.0, np.pi)
            z_pp_f = exact_full_fock_generating_fn(u3, v3, f3, O_full, np.pi, np.pi)
            dp_fock = ((z_p0_f + z_0p_f) / (1.0 + z_pp_f)).real

            z_p0_d = exact_det_generating_fn(u3, v3, f3, O_L, np.pi, 0.0)
            z_0p_d = exact_det_generating_fn(u3, v3, f3, O_L, 0.0, np.pi)
            z_pp_d = float(np.prod((1.0 - 2.0 * f3) ** 2))
            dp_det = ((z_p0_d + z_0p_d) / (1.0 + z_pp_d)).real
            err = abs(dp_fock - dp_det)
            assert err < 1e-13, f"{label} T={T}: err={err}"
            # Verify positivity of Z~(pi,0) = |det|^2 >= 0
            assert z_p0_d.real >= -1e-15 and abs(z_p0_d.imag) < 1e-14
        # Also verify at arbitrary complex gauge angles (theta_L=1.2, theta_R=0.7)
        f3 = 1.0 / (1.0 + np.exp(Ek3 / 0.50))
        zg_f = exact_full_fock_generating_fn(u3, v3, f3, O_full, 1.2, 0.7)
        zg_d = exact_det_generating_fn(u3, v3, f3, O_L, 1.2, 0.7)
        err_g = abs(zg_f - zg_d)
        print(f"  [1B] {label:25s}: T=0..1.0 delta_p & general (1.2,0.7) max err = {err_g:.2e}")
        assert err_g < 1e-13

    # 1C. Completely general 2M x 2M Hermitian O_full WITH Kramers mixing <k|Theta_L|lbar> != 0
    B_rand = rng.normal(size=(2 * M, 2 * M)) + 1j * rng.normal(size=(2 * M, 2 * M))
    Q_b, _ = np.linalg.qr(B_rand)
    O_gen = Q_b @ np.diag([0.05, 0.22, 0.48, 0.63, 0.81, 0.96]) @ Q_b.conj().T
    f3 = 1.0 / (1.0 + np.exp(Ek3 / 0.50))
    err_4m_pi = abs(exact_full_fock_generating_fn(u3, v3, f3, O_gen, np.pi, 0.0) ** 2
                    - exact_4M_nambu_det(u3, v3, f3, O_gen, np.pi, 0.0))
    err_4m_gen = abs(exact_full_fock_generating_fn(u3, v3, f3, O_gen, 1.2, 0.7) ** 2
                     - exact_4M_nambu_det(u3, v3, f3, O_gen, 1.2, 0.7))
    print(f"  [1C] General 2M x 2M O_full (with Kramers mixing): |Z~^2 - det(M_4M)| = {err_4m_pi:.2e} at (pi,0), {err_4m_gen:.2e} at (1.2,0.7)")
    assert err_4m_pi < 1e-14 and err_4m_gen < 1e-14

    # 1D. Separated-fragment limit (d_k in {0,1} => O_L = diag(d_k) automatically!)
    O_sep = np.diag([1.0, 1.0, 0.0])
    for T in [0.25, 0.50, 0.75, 1.00]:
        f3 = 1.0 / (1.0 + np.exp(Ek3 / T))
        z_p0 = exact_full_fock_generating_fn(u3, v3, f3, embed_block_O(O_sep), np.pi, 0.0).real
        z_0p = exact_full_fock_generating_fn(u3, v3, f3, embed_block_O(O_sep), 0.0, np.pi).real
        z_pp = exact_full_fock_generating_fn(u3, v3, f3, embed_block_O(O_sep), np.pi, np.pi).real
        dp_fock = (z_p0 + z_0p) / (1.0 + z_pp)
        chi_L = float(np.prod(np.tanh(Ek3[:2] / (2.0 * T)) ** 2))
        chi_H = float(np.prod(np.tanh(Ek3[2:] / (2.0 * T)) ** 2))
        dp_sep = (chi_L + chi_H) / (1.0 + chi_L * chi_H)
        assert abs(dp_fock - dp_sep) < 1e-14
    print("  [1D] Separated-fragment limit delta_p^sep(T) = (chi_L + chi_H)/(1 + chi_L*chi_H): verified to <1e-14")

    # 1E. Exact P_{Z_0}-projected deflated/orthogonal HFB vacuum reaches delta_p = -1 (c_odd^2 = 1)!
    # Explains microscopically why SCIM Part II proton Continuous-Deflation vacua cross c_odd^2 > 0.50!
    u_def = np.array([math.sqrt(0.5), math.sqrt(0.5)])
    v_def = np.array([math.sqrt(0.5), -math.sqrt(0.5)])  # relative pi pairing sign flip
    O_ce_full = embed_block_O(O_ce)
    thetas = 2.0 * np.pi * np.arange(8) / 8.0
    num_z2_d = np.mean([np.exp(-2j * th) * exact_det_generating_fn(u_def, v_def, np.zeros(2), O_ce, th + np.pi, th) for th in thetas]).real
    den_z2_d = np.mean([np.exp(-2j * th) * exact_det_generating_fn(u_def, v_def, np.zeros(2), O_ce, th, th) for th in thetas]).real
    num_z2_f = np.mean([np.exp(-2j * th) * exact_full_fock_generating_fn(u_def, v_def, np.zeros(2), O_ce_full, th + np.pi, th) for th in thetas]).real
    den_z2_f = np.mean([np.exp(-2j * th) * exact_full_fock_generating_fn(u_def, v_def, np.zeros(2), O_ce_full, th, th) for th in thetas]).real
    dp_def_z2 = num_z2_d / den_z2_d
    dp_def_z2_f = num_z2_f / den_z2_f
    dp_def_unproj = exact_det_generating_fn(u_def, v_def, np.zeros(2), O_ce, np.pi, 0.0).real
    print(f"  [1E] Deflated HFB vacuum (v=[+1/sqrt2,-1/sqrt2], O_12=0.5): unproj delta_p={dp_def_unproj:+.6f}, P_{{Z=2}} det={dp_def_z2:+.6f}, Fock={dp_def_z2_f:+.6f} (c_odd^2={(1-dp_def_z2)/2:.6f})")
    assert abs(dp_def_unproj - 0.0) < 1e-14
    assert abs(dp_def_z2 - (-1.0)) < 1e-14 and abs(dp_def_z2_f - (-1.0)) < 1e-14


# =============================================================================
# TEST 2: Ramos 2023 vs Ramos 2026 Cross-Check & Error-Bar Reconciliation
# =============================================================================

def verify_ramos_reconciliation_and_li2025():
    print("\n=== [2] Ramos 2023 vs Ramos 2026 Cross-Check, Error Reconciliation & Li 2025 Audit ===")

    # 2A. Cross-check Ramos 2026 (2605.27234) Y(Z) against Ramos 2023 (PRC 107, L021601) delta_Z(Z_H)
    max_diff = 0.0
    for name, exp_h, r23 in [
        ("Ex=8.2 MeV (E_Bf=3.4)", EXP_82, RAMOS2023_DZ_34),
        ("Ex=10.0 MeV (E_Bf=5.0)", EXP_100, RAMOS2023_DZ_50),
        ("Ex=11.9 MeV (E_Bf=5.9)", EXP_119, RAMOS2023_DZ_59),
    ]:
        dZ_calc = ramos2023_interpolated_deltaZ(mirror_full(exp_h))
        diffs = [abs(dZ_calc[Z] * 100.0 - r23[Z]) for Z in r23 if 50 <= Z <= 58]
        diffs51 = [abs(dZ_calc[Z] * 100.0 - r23[Z]) for Z in r23 if 51 <= Z <= 58]
        md = max(diffs)
        md51 = max(diffs51)
        max_diff = max(max_diff, md)
        assert md51 < 0.095, f"Unexpected Z_H=51..58 discrepancy vs Ramos 2023: {md51}"
        print(f"  [2A] {name}: max |delta_Z(2605.27234) - delta_Z(Ramos 2023)| on Z_H=50..58 = {md:.2f}% (51..58: {md51:.2f}%, points={len(diffs)})")
    assert max_diff < 0.20, f"Unexpected discrepancy vs Ramos 2023: {max_diff}"

    # 2B. Algebraic proof: T_3 annihilates c0 + c1*Z + c2*Z^2 identically
    Y_smooth = {z: math.exp(0.7 - 0.13 * z + 0.021 * (z ** 2)) for z in range(34, 48)}
    max_t3_quad = max(abs(v) for v in tracy_delta(Y_smooth, min_y=0.0).values())
    print(f"  [2B] Exact cancellation of smooth log-systematics c0+c1*Z+c2*Z^2 in T_3: max|T_3| = {max_t3_quad:.2e}")
    assert max_t3_quad < 1e-14

    # 2C. Full error-bar reconciliation & Li 2025 chi^2/6 across all uncertainty scenarios
    z_grid = [37.5, 38.5, 39.5, 40.5, 41.5, 42.5, 43.5]
    tr_li = tracy_delta(LI2025_GTDGCM)
    li_vec = np.array([tr_li[z] for z in z_grid[:6]])

    for label, exp_h, err_p in [
        ("Ex=8.2 MeV", EXP_82, EXP_82_ERR_PLOT),
        ("Ex=10.0 MeV", EXP_100, EXP_100_ERR_PLOT),
        ("Ex=11.9 MeV", EXP_119, EXP_119_ERR_PLOT),
    ]:
        full = mirror_full(exp_h)
        tot_full = sum(full.values())
        assert abs(tot_full - 200.0) < 0.1
        _, dp_full, _, _, _, _ = stats_1d(full)
        light = {z: y for z, y in exp_h.items() if z <= 46}
        _, _, mu_L, var_L, _, _ = stats_1d(light)

        zs_all = sorted(exp_h.keys())
        Zvec = np.array(zs_all, dtype=float)
        sig_plot = np.array([err_p.get(z, MARKER_HALF_Y) / exp_h[z] for z in zs_all])
        K_smooth = np.exp(-0.5 * ((Zvec[:, None] - Zvec[None, :]) ** 2) / (3.0 ** 2))

        scenarios = [
            ("Plotted (0.234% floor)", np.diag(sig_plot ** 2)),
            ("4% uncorr floor", np.diag(np.maximum(sig_plot, 0.04) ** 2)),
            ("4% uncorr + plot quad", np.diag(sig_plot ** 2 + 0.04 ** 2)),
            ("10% uncorr floor", np.diag(np.maximum(sig_plot, 0.10) ** 2)),
            ("4% smooth-corr (l=3)+plot", np.diag(sig_plot ** 2) + (0.04 ** 2) * K_smooth),
            ("10% smooth-corr (l=3)+plot", np.diag(sig_plot ** 2) + (0.10 ** 2) * K_smooth),
        ]
        print(f"\n  [2C] {label} (sum={tot_full:.2f}%, global delta_p={dp_full*100:.2f}%, light-peak var={var_L:.3f}):")
        for sname, cov in scenarios:
            vals, sigs, cov_d = tracy_cov(exp_h, cov, z_grid)
            snrs = vals / sigs
            diff = li_vec - vals[:6]
            chi2_diag = float(np.sum((diff / sigs[:6]) ** 2) / 6.0)
            chi2_full = float((diff @ np.linalg.solve(cov_d[:6, :6], diff)) / 6.0)
            sigs_str = "[" + ", ".join(f"{s*100:.2f}" for s in sigs) + "]"
            print(f"       {sname:26s} | sig(37.5..43.5)%={sigs_str} | SNR=[{float(np.min(snrs)):.2f},{float(np.max(snrs)):.2f}] | Li2025 chi2/6: diag={chi2_diag:5.2f}, full={chi2_full:6.2f}")
            # Verify Li 2025 fails EVEN under 10% uncorrelated floor!
            assert chi2_diag > 3.5 and chi2_full > 35.0
            # Verify >3 sigma at 11.9 MeV does NOT survive uncorrelated 4% floor!
            if label == "Ex=11.9 MeV" and "4% uncorr" in sname:
                assert np.max(snrs) < 3.0, f"Expected all SNRs < 3 at 11.9 MeV under 4% uncorr, got {snrs}"
        # Print exact point values once
        vals0, sigs0, _ = tracy_cov(exp_h, np.diag(sig_plot ** 2), z_grid)
        vals4, sigs4, _ = tracy_cov(exp_h, np.diag(np.maximum(sig_plot, 0.04) ** 2), z_grid)
        print("       Point table (Z+3/2 | delta | err_plot | err_4%uncorr | Li2025):")
        for i, z in enumerate(z_grid):
            lv = tr_li[z] * 100.0 if z in tr_li else float("nan")
            print(f"         {z:4.1f}: {vals0[i]*100:+6.2f}% | +/-{sigs0[i]*100:4.2f}% ({vals0[i]/sigs0[i]:.2f}sig) | +/-{sigs4[i]*100:4.2f}% ({vals4[i]/sigs4[i]:.2f}sig) | Li={lv:+6.2f}%")


# =============================================================================
# TEST 3: SCIM 1D Direct Local Tracy Evaluation & Conditional Channel Bounds
# =============================================================================

def verify_scim_audit_and_bounds():
    print("\n=== [3] SCIM 1D (2608.07137 / 2608.07131) Direct Local Tracy & Channel Bounds ===")
    # 3A. Direct local Tracy from particleZ.png (Fig. 19 of 2608.07137, c_#=495)
    tr_scim = tracy_delta(SCIM2026_PARTICLEZ)
    tr_adia = tracy_delta(SCIM2026_ADIA_PARTICLEZ)
    # Propagate conservative +/- 0.10% (2-pixel) digitization uncertainty
    dy = 0.10
    sig_scim = {
        Z + 1.5: (1.0 / 8.0) * math.sqrt(sum((c * dy / SCIM2026_PARTICLEZ[Z + k]) ** 2 for k, c in [(0, 1), (1, 3), (2, 3), (3, 1)]))
        for Z in (40, 41)
    }
    tot_s, dp_s, mu_s, var_s, _, _ = stats_1d(SCIM2026_PARTICLEZ)
    tot_a, dp_a, mu_a, var_a, _, _ = stats_1d(SCIM2026_ADIA_PARTICLEZ)
    s415_tot = math.hypot(0.0559, sig_scim[41.5])
    s425_tot = math.hypot(0.0559, sig_scim[42.5])
    print(f"  [3A] Direct SCIM 1D (particleZ.png, Z_l=40..44): sum={tot_s:.2f}%, delta_p={dp_s*100:+.2f}%, mu={mu_s:.3f}, var={var_s:.3f}")
    print(f"       Local Tracy SCIM:      delta(41.5) = {tr_scim[41.5]*100:+.2f}% +/- {sig_scim[41.5]*100:.2f}%, delta(42.5) = {tr_scim[42.5]*100:+.2f}% +/- {sig_scim[42.5]*100:.2f}%")
    print(f"       Local Tracy Adiabatic: delta(41.5) = {tr_adia[41.5]*100:+.2f}%, delta(42.5) = {tr_adia[42.5]*100:+.2f}%")
    print(f"       SCIM vs Ramos 2026 (matched 41.5, 42.5): even under 10% uncorr yield err (sig=5.59%, with dig. err in quad.), residuals are {(tr_scim[41.5]-0.0919)/s415_tot:.1f}sig..{(tr_scim[41.5]-0.0434)/s415_tot:.1f}sig at 41.5 and {(tr_scim[42.5]-0.0625)/s425_tot:.1f}sig..{(tr_scim[42.5]-0.0461)/s425_tot:.1f}sig at 42.5")
    assert abs(tr_scim[41.5] - 0.7392) < 0.005 and abs(tr_scim[42.5] - 0.6716) < 0.005

    # 3B. Verify Assumption A empirically against particleZ.png using odd_Yz.png (c_#=495)
    w_adia = 0.158
    w_n = 0.415 + 0.203 + 0.000  # 0.618
    w_p12, w_p52, w_p72 = 0.021, 0.175, 0.028
    w_p = w_p12 + w_p52 + w_p72  # 0.224
    assert abs(w_adia + w_n + w_p - 1.0) < 1e-12

    c_odd_mix_495 = (
        (w_adia + w_n) * SCIM_ODD_YZ_495["Adia"]
        + w_p12 * SCIM_ODD_YZ_495["p1/2"]
        + w_p52 * SCIM_ODD_YZ_495["p5/2"]
        + w_p72 * SCIM_ODD_YZ_495["p7/2"]
    )
    dp_mix_495 = 1.0 - 2.0 * c_odd_mix_495
    # With tail Z_l=39 (0.093%) and Z_l=45 (~0.30%), particleZ.png global delta_p is +59.28% (40..44 only: +59.91%)
    print(f"  [3B] Empirical check of Assumption A at c_#=495:")
    print(f"       Flux-weighted mixture from odd_Yz.png (assuming neutron=Adia): delta_p = {dp_mix_495*100:+.2f}%")
    print(f"       Directly measured from particleZ.png (Z_l=40..44):             delta_p = {dp_s*100:+.2f}% (diff = {abs(dp_s - dp_mix_495)*100:.2f}%)")
    assert abs(dp_s - dp_mix_495) < 0.005

    # 3C. Conditional bounds under Assumption A for three proton-sector lower floors delta_min:
    #     (i) delta_min = -1.0 (unconditional mathematical floor for ANY proton channel!)
    #     (ii) delta_min = -0.104 (observed post-scission minimum in odd_Yz.png: p1/2 at c_#=520 has c_odd^2=0.552)
    #     (iii) delta_min = 0.0 (conditional on delta_p^(p) >= 0; holds at c_#=495, violated at c_#=520!)
    dp_adia_495 = 1.0 - 2.0 * SCIM_ODD_YZ_495["Adia"]  # 0.7486
    dp_adia_520 = 1.0 - 2.0 * SCIM_ODD_YZ_520["Adia"]  # 0.9980
    dp_min_520_obs = 1.0 - 2.0 * SCIM_ODD_YZ_520["p1/2"]  # -0.1040

    benchmarks = [
        ("239Pu(n_th,f) Boucheneb 1991 (6.5 MeV)", 0.1180),
        ("240Pu Ramos 2026 (8.2 MeV)", stats_1d(mirror_full(EXP_82))[1]),
        ("240Pu Ramos 2026 (10.0 MeV)", stats_1d(mirror_full(EXP_100))[1]),
        ("240Pu Ramos 2026 (11.9 MeV)", stats_1d(mirror_full(EXP_119))[1]),
    ]
    print(f"  [3C] Conditional channel-mixture bounds (Assumption A: bar_delta_p^(N) = delta_p^adia):")
    for tag, dp_a_val, dmin in [
        ("c_#=495, proton-unconditional (delta_min = -1.000)", dp_adia_495, -1.0),
        ("c_#=520, proton-unconditional (delta_min = -1.000)", dp_adia_520, -1.0),
        ("c_#=520, odd_Yz.png floor     (delta_min = -0.104)", dp_adia_520, dp_min_520_obs),
        ("c_#=495, nonnegative proton   (delta_min =  0.000)", dp_adia_495, 0.0),
        ("c_#=520, nonnegative proton   (delta_min =  0.000)", dp_adia_520, 0.0),
    ]:
        dp_lb = (1.0 - w_p) * dp_a_val + w_p * dmin
        wps = [(dp_a_val - dp_e) / (dp_a_val - dmin) for _, dp_e in benchmarks]
        print(f"       {tag}: delta_p^SCIM >= {dp_lb*100:+5.2f}% | w_p^min = {[round(x*100,1) for x in wps]}% ({wps[0]/w_p:.2f}x..{wps[-1]/w_p:.2f}x SCIM)")
        assert dp_lb > 0.35 and min(wps) > 0.36


# =============================================================================
# TEST 4: Chen et al. (2610.28044) Matched-Charge, Non-Gaussian & Ordering Audit
# =============================================================================

def verify_chen2026_audit():
    print("\n=== [4] Chen et al. (arXiv:2610.28044) Matched-Charge, Non-Gaussian & Ordering Audit ===")
    # 4A. Exact discrete-Gaussian Poisson summation & Tracy annihilation (strictly on Gaussians)
    for mu, var in [(51.898, 0.3151), (52.338, 0.7167), (40.002, 5.601)]:
        ex, poi, lead = discrete_gaussian_aliasing(mu, var)
        assert abs(ex - poi) < 1e-13
        Y_g = {z: math.exp(-0.5 * ((z - mu) ** 2) / var) for z in range(int(round(mu)) - 4, int(round(mu)) + 5)}
        max_tr = max(abs(v) for v in tracy_delta(Y_g, min_y=1e-30).values())
        assert max_tr < 1e-14
    print("  [4A] Discrete-Gaussian Poisson summation (<1e-13) and Tracy annihilation (<1e-14): verified.")

    # 4B. Direct non-Gaussian analysis (skewness, kurtosis, TV distance to Gaussian, smooth log-cubic fit)
    print("\n  [4B] Full temperature audit of Chen et al. SC vs FB:")
    print("       T    | Kind | Ye-Yo  |  var  |  skew  |  kurt  |  TV_G  | G_alias | CubEnv_eo | Cub_eps | d(51.5) | d(52.5) | d(53.5)")
    tr_sc_all, tr_fb_all = {}, {}
    for T in [0.00, 0.25, 0.50, 0.75, 1.00]:
        for kind, dct, store in [("SC", CHEN2026_SC[T], tr_sc_all), ("FB", CHEN2026_FB[T], tr_fb_all)]:
            tot, eo, mu, var, skew, kurt = stats_1d(dct)
            zs_all = sorted(dct.keys())
            g = np.array([math.exp(-0.5 * ((z - mu) ** 2) / var) for z in zs_all])
            g /= g.sum()
            p = np.array([dct[z] / tot for z in zs_all])
            tv = 0.5 * float(np.sum(np.abs(p - g)))
            g_al, _, _ = discrete_gaussian_aliasing(mu, var)
            # Fit non-Gaussian smooth log-cubic + parity on points Y > 0.1%
            zs_f = [z for z in zs_all if dct[z] > 0.1]
            z0 = np.array(zs_f, dtype=float) - 52.0
            ylog = np.array([math.log(dct[z]) for z in zs_f])
            X3 = np.column_stack([np.ones_like(z0), z0, z0 ** 2, z0 ** 3, (-1) ** np.array(zs_f)])
            c3, *_ = np.linalg.lstsq(X3, ylog, rcond=None)
            p_sm = np.exp(X3[:, :4] @ c3[:4])
            p_sm /= p_sm.sum()
            cub_eo = float(sum(((-1) ** z) * p_sm[i] for i, z in enumerate(zs_f)))
            cub_eps = math.tanh(c3[4])
            tr = tracy_delta(dct, min_y=0.01)
            store[T] = tr
            d515 = tr.get(51.5, float("nan")) * 100.0
            d525 = tr.get(52.5, float("nan")) * 100.0
            d535 = tr.get(53.5, float("nan")) * 100.0
            print(f"       {T:4.2f} |  {kind}  | {eo*100:+6.2f}%| {var:5.3f} | {skew:+6.3f} | {kurt:+6.3f} | {tv:6.4f} | {g_al*100:+6.2f}% |  {cub_eo*100:+6.2f}%  | {cub_eps*100:+6.2f}% | {d515:+6.2f}% | {d525:+6.2f}% | {d535:+6.2f}%")

    # Verify ordering reversal ONLY at T = 0.00 and 0.25 MeV, NOT at 0.50 or 0.75 MeV!
    assert stats_1d(CHEN2026_FB[0.00])[1] > stats_1d(CHEN2026_SC[0.00])[1]
    assert tr_fb_all[0.00][52.5] < tr_sc_all[0.00][52.5]
    assert stats_1d(CHEN2026_FB[0.25])[1] > stats_1d(CHEN2026_SC[0.25])[1]
    assert tr_fb_all[0.25][52.5] < tr_sc_all[0.25][52.5]
    assert stats_1d(CHEN2026_FB[0.50])[1] > stats_1d(CHEN2026_SC[0.50])[1]
    assert tr_fb_all[0.50][52.5] > tr_sc_all[0.50][52.5]  # NO reversal at T = 0.50 MeV!
    assert stats_1d(CHEN2026_FB[0.75])[1] > stats_1d(CHEN2026_SC[0.75])[1]
    assert tr_fb_all[0.75][52.5] > tr_sc_all[0.75][52.5]  # NO reversal at T = 0.75 MeV!
    print("  [4C] Ordering verified: reverses ONLY at T=0.00 & 0.25 MeV; does NOT reverse at T=0.50 & 0.75 MeV.")

    # 4D. Strictly matched complementary-charge comparisons (Z_H = 94 - Z_L):
    #     delta(52.5) <-> delta(41.5); delta(53.5) <-> delta(40.5); interpolated delta_Z(53) <-> Ramos 2023 delta_Z(53)
    tr_82 = tracy_delta(EXP_82)
    tr_100 = tracy_delta(EXP_100)
    tr_119 = tracy_delta(EXP_119)
    tr_sch = tracy_delta(SCHMITT_65)
    dZ53_sc0 = 0.5 * (math.tanh(tr_sc_all[0.00][52.5]) + math.tanh(tr_sc_all[0.00][53.5]))
    dZ53_sc50 = 0.5 * (math.tanh(tr_sc_all[0.50][52.5]) + math.tanh(tr_sc_all[0.50][53.5]))
    print("\n  [4D] Strictly matched complementary-charge comparisons for Chen et al. SC:")
    print(f"       Z_H=52.5 <-> Z_L=41.5: SC(T=0)={tr_sc_all[0.00][52.5]*100:+.2f}%, SC(T=0.50)={tr_sc_all[0.50][52.5]*100:+.2f}% vs Ramos 2026 (8.2/10.0/11.9 MeV) = {tr_82[41.5]*100:+.2f}% / {tr_100[41.5]*100:+.2f}% / {tr_119[41.5]*100:+.2f}%")
    print(f"       Z_H=53.5 <-> Z_L=40.5: SC(T=0)={tr_sc_all[0.00][53.5]*100:+.2f}%, SC(T=0.50)={tr_sc_all[0.50][53.5]*100:+.2f}% vs Schmitt 1984 (6.5 MeV) = {tr_sch[40.5]*100:+.2f}%, Ramos 2026 = {tr_82[40.5]*100:+.2f}% / {tr_100[40.5]*100:+.2f}% / {tr_119[40.5]*100:+.2f}%")
    print(f"       Interpolated delta_Z(53): SC(T=0)={dZ53_sc0*100:+.2f}%, SC(T=0.50)={dZ53_sc50*100:+.2f}% vs Ramos 2023 Schmitt(6.5 MeV)={RAMOS2023_SCHMITT_DZ[53][0]:+.2f}+/-{RAMOS2023_SCHMITT_DZ[53][1]:.2f}%, Ramos 2023 (8.2/10.0/11.9)={RAMOS2023_DZ_34[53]:+.2f}%/{RAMOS2023_DZ_50[53]:+.2f}%/{RAMOS2023_DZ_59[53]:+.2f}%")
    assert abs(tr_sc_all[0.00][52.5] / tr_82[41.5] - 5.42) < 0.05
    assert abs(dZ53_sc0 * 100.0 / RAMOS2023_SCHMITT_DZ[53][0] - 3.10) < 0.05


if __name__ == "__main__":
    verify_quantum_parity_theorem()
    verify_ramos_reconciliation_and_li2025()
    verify_scim_audit_and_bounds()
    verify_chen2026_audit()
    print("\nALL VERIFICATIONS PASSED.")
