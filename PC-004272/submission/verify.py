r"""
Verification script for Physics Commons PC-4272 (PC-004272):
Material-specific explanation of the separation of d-wave pairing strength and Tc
in underdoped cuprates, directly from published ab initio extended-Hubbard
Hamiltonians (Schmid et al., PRX 13, 041036 (2023) [arXiv:2303.06672]; Moree et al.,
PRB 106, 235150 (2022) [arXiv:2206.01510]).

Self-contained Python 3 script (stdlib + numpy + scipy only, no network, no external files).
Executes:
  1. Exactness, gauge-invariance (in-plane & c-axis), and Matsubara tail convergence tests.
  2. Benchmarks vs Wang et al. (arXiv:2611.39040) Fig. 1, bath convergence (N_b=4 -> N_b=5),
     and CaCuO2 (alpha, xi) interaction scaling vs Schmid et al. (arXiv:2303.06672) Fig. 9a.
  3. Complete T = 0 extended-Hubbard 2x2 ED-CDMFT doping scans across all four published
     ab initio cuprates (CaCuO2, Hg1201, Bi2212, Bi2201) plus CaCuO2 V=0, CaCuO2 delta=0.0,
     Bi2212 apical-O bounds, Bi2201 Table VI d_Oap=2.53 A, exact non-perturbative c-axis
     stiffness D_{s,perp}, stiffness decomposition, and experimental penetration-depth tests.
  4. Exact finite-temperature Boltzmann-Lehmann 2x2 ED-CDMFT superconducting domes
     (T_c^{MF}, bare BKT T_c^{BKT,bare}, classical XY T_c^{XY}, and reduced-core sensitivity)
     across all four ab initio cuprates plus CaCuO2 V=0, paired with layered 3D-XY RG
     (Benfatto, Castellani, Giamarchi, PRL 98, 117008 (2007)) and direct XY Monte Carlo check.
"""
import os
for _var in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS",
             "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "BLIS_NUM_THREADS"):
    os.environ[_var] = "1"

import time
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.linalg import eigsh
from scipy.optimize import least_squares, brentq
from scipy.integrate import solve_ivp


def detect_workers(cap=10):
    """Detect effective CPU quota (respecting Linux cgroup v2/v1 limits)."""
    n_cpu = os.cpu_count() or 4
    try:
        with open("/sys/fs/cgroup/cpu.max") as f:
            parts = f.read().strip().split()
            if parts[0] != "max":
                n_cpu = min(n_cpu, max(1, int(parts[0]) // int(parts[1])))
    except OSError:
        pass
    return max(1, min(cap, n_cpu))


# ==============================================================================
# 1. Exact 2x2 Plaquette Geometry, Constants, and Published Ab Initio Parameters
# ==============================================================================
RHO = np.array([[0, 0], [1, 0], [0, 1], [1, 1]], dtype=float)
K_CLUST = np.array([[0.0, 0.0], [np.pi, 0.0], [0.0, np.pi], [np.pi, np.pi]])
U_K = 0.5 * np.cos(K_CLUST @ RHO.T)

SHELLS = [
    [(1, 0), (-1, 0), (0, 1), (0, -1)],
    [(1, 1), (1, -1), (-1, 1), (-1, -1)],
    [(2, 0), (-2, 0), (0, 2), (0, -2)],
    [(2, 1), (2, -1), (-2, 1), (-2, -1), (1, 2), (1, -2), (-1, 2), (-1, -2)],
    [(2, 2), (2, -2), (-2, 2), (-2, -2)],
    [(3, 0), (-3, 0), (0, 3), (0, -3)],
    [(3, 1), (3, -1), (-3, 1), (-3, -1), (1, 3), (1, -3), (-1, 3), (-1, -3)],
    [(3, 2), (3, -2), (-3, 2), (-3, -2), (2, 3), (2, -3), (-2, 3), (-2, -3)],
    [(3, 3), (3, -3), (-3, 3), (-3, -3)],
]

EV_TO_K = 11604.51812
# SI constant: mu_0 * e^2 / hbar^2 * (1 eV) / (1 nm) in um^-2
C_CONV_EV_NM = 464.5906

# Exact ab initio parameters (in eV) from:
#   Schmid et al., PRX 13, 041036 (2023) [arXiv:2303.06672] Tables I, V, VI, S1
#   Moree et al., PRB 106, 235150 (2022) [arXiv:2206.01510] Tables I, II, App. B
AB_INITIO = {
    "CaCuO2": {
        "t": [-0.5214, 0.1322, -0.0467, 0.0078, -0.0002, -0.0139, 0.0041, 0.0045, -0.0009],
        "U": 4.221,
        "V": [0.969, 0.539, 0.380, 0.316, 0.241, 0.139, 0.127, 0.106, 0.048],
        "t_perp": [-0.053],
        "a_nm": 0.386, "d_nm": 0.318, "N_l": np.inf,
    },
    "CaCuO2_d0": {
        "t": [-0.521, 0.135, -0.046],
        "U": 4.482,
        "V": [1.044, 0.580, 0.410, 0.340, 0.260, 0.150, 0.137, 0.114, 0.052],
        "t_perp": [-0.059],
        "a_nm": 0.386, "d_nm": 0.318, "N_l": np.inf,
    },
    "Hg1201": {
        "t": [-0.5441, 0.1112, -0.0434, 0.0096, -0.0004, -0.0044, 0.0081, -0.0028, -0.0011],
        "U": 3.999,
        "V": [1.002, 0.596, 0.448, 0.389, 0.320, 0.174, 0.165, 0.147, 0.069],
        "t_perp": [0.0],
        "a_nm": 0.388, "d_nm": 0.950, "N_l": 1,
    },
    "Bi2212": {
        "t": [-0.4516, 0.1345, -0.0528, -0.0014, 0.0071, 0.0008, -0.0015, 0.0001, 0.0002],
        "U": 4.226,
        "V": [0.915, 0.518, 0.366, 0.312, 0.253, 0.138, 0.129, 0.115, 0.055],
        "t_perp": [-0.098, -0.001, 0.019, -0.010, 0.007],
        "a_nm": 0.3812, "d_nm": 0.7664, "N_l": 2,
    },
    "Bi2201": {
        "t": [-0.5266, 0.1402, -0.0424, 0.0087, -0.0066, -0.0017, 0.0045, -0.0024, -0.0023],
        "U": 4.393,
        "V": [1.030, 0.602, 0.450, 0.395, 0.334, 0.178, 0.170, 0.156, 0.075],
        "t_perp": [0.0],
        "a_nm": 0.3796, "d_nm": 1.231, "N_l": 1,
    },
    "Bi2201_d253": {
        "t": [-0.513, 0.159, -0.0424, 0.0087, -0.0066, -0.0017, 0.0045, -0.0024, -0.0023],
        "U": 3.994,
        "V": [0.837, 0.447, 0.366, 0.321, 0.271, 0.145, 0.138, 0.127, 0.061],
        "t_perp": [0.0],
        "a_nm": 0.3796, "d_nm": 1.231, "N_l": 1,
    },
}

# Published benchmark datasets (from directly opened sources)
SCHMID_TABLE_II = [
    (0.028, 0.118), (0.045, 0.137), (0.087, 0.133), (0.101, 0.132),
    (0.125, 0.116), (0.167, 0.088), (0.208, 0.062), (0.247, 0.040),
]
INORG_2611_FIG1 = [
    (0.04, 0.085), (0.07, 0.150), (0.08, 0.173), (0.10, 0.201), (0.13, 0.220), (0.16, 0.225),
]
# Panagopoulos et al., PRB 67, 220502(R) (2003) [cond-mat/0304043] Fig. 2a (p, lambda_ab^-2 [um^-2], Tc [K])
HG1201_EXP = [
    (0.075, 26.6, 52.0), (0.090, 29.2, 60.0), (0.150, 34.6, 95.0),
    (0.160, 38.1, 96.0), (0.185, 45.6, 92.0), (0.200, 43.9, 86.0), (0.230, 43.2, 60.0),
]
# Anukool et al., PRB 80, 024516 (2009) [arXiv:0906.1993] Table I & Fig. 4a (p, lambda_ab^-2 [um^-2], Tc [K])
BI2212_EXP = [
    (0.105, 2.8, 65.4), (0.124, 7.1, 77.9), (0.153, 14.5, 86.8), (0.160, 17.0, 87.2),
    (0.182, 19.9, 83.7), (0.188, 23.0, 81.6), (0.194, 23.5, 78.9), (0.207, 23.9, 71.3),
]
# Khasanov et al., PRL 101, 227002 (2008) [arXiv:0806.1907] Table I
BI2201_EXP_OP = (0.160, 7.8, 35.0)


# ==============================================================================
# 2. Tight-Binding, Inter-Plaquette Fock, and Matsubara Quadrature
# ==============================================================================
def build_hop_terms(t_list):
    hop_map = {}
    for s_idx, t_val in enumerate(t_list):
        if abs(t_val) < 1e-12:
            continue
        for dx, dy in SHELLS[s_idx]:
            for j in range(4):
                rx = int(RHO[j, 0]) + dx
                ry = int(RHO[j, 1]) + dy
                ix, iy = rx & 1, ry & 1
                i = ix + 2 * iy
                Rx, Ry = rx - ix, ry - iy
                hop_map.setdefault((i, j), []).append((Rx, Ry, dx, dy, t_val))
    return hop_map


def build_inter_V_terms(V_list):
    inter_map = {}
    for s_idx, V_val in enumerate(V_list):
        if abs(V_val) < 1e-12:
            continue
        for dx, dy in SHELLS[s_idx]:
            for j in range(4):
                rx = int(RHO[j, 0]) + dx
                ry = int(RHO[j, 1]) + dy
                ix, iy = rx & 1, ry & 1
                i = ix + 2 * iy
                Rx, Ry = rx - ix, ry - iy
                if Rx == 0 and Ry == 0:
                    continue
                inter_map.setdefault((i, j), []).append((Rx, Ry, dx, dy, V_val, s_idx))
    return inter_map


def eval_Hk_vk_I(hop_terms, kx_f, ky_f, Ax=0.0):
    Nk = kx_f.shape[0]
    Hk = np.zeros((Nk, 4, 4), dtype=np.complex128)
    vk = np.zeros((Nk, 4, 4), dtype=np.complex128)
    for (i, j), terms in hop_terms.items():
        h_ij = np.zeros(Nk, dtype=np.complex128)
        v_ij = np.zeros(Nk, dtype=np.complex128)
        for Rx, Ry, dx, dy, t_val in terms:
            phase = np.exp(-1j * (kx_f * Rx + ky_f * Ry + Ax * dx))
            val = t_val * phase
            h_ij += val
            v_ij += (-1j * dx) * val
        Hk[:, i, j] = h_ij
        vk[:, i, j] = v_ij
    return Hk, vk


def eval_interlayer_Hk(t_perp_list, kx_f, ky_f):
    Nk = kx_f.shape[0]
    Hp = np.zeros((Nk, 4, 4), dtype=np.complex128)
    if not t_perp_list:
        return Hp
    if abs(t_perp_list[0]) > 1e-12:
        for i in range(4):
            Hp[:, i, i] = t_perp_list[0]
    if len(t_perp_list) > 1:
        H_sub, _ = eval_Hk_vk_I(build_hop_terms(t_perp_list[1:]), kx_f, ky_f, Ax=0.0)
        Hp += H_sub
    return Hp


def eval_inter_fock_from_G(inter_map, kx_f, ky_f, G_k_sum, include_anom=True):
    Nk = kx_f.shape[0]
    S11 = np.zeros((Nk, 4, 4), dtype=np.complex128)
    S22 = np.zeros((Nk, 4, 4), dtype=np.complex128)
    S12 = np.zeros((Nk, 4, 4), dtype=np.complex128)
    chi_sum = np.zeros(9)
    chi_cnt = np.zeros(9)
    for (i, j), terms in inter_map.items():
        for Rx, Ry, dx, dy, V_val, s_idx in terms:
            phase_p = np.exp(+1j * (kx_f * Rx + ky_f * Ry))
            phase_m = np.conj(phase_p)
            chi_up = np.mean(phase_p * G_k_sum[:, i, j])
            chi_dn = -np.mean(phase_m * G_k_sum[:, 4 + j, 4 + i])
            S11[:, i, j] += (-V_val * chi_up) * phase_m
            S22[:, j, i] += (+V_val * chi_dn) * phase_p
            chi_sum[s_idx] += chi_up.real
            chi_cnt[s_idx] += 1
            if include_anom:
                f_ij = np.mean(phase_p * G_k_sum[:, i, 4 + j])
                S12[:, i, j] += (+V_val * f_ij) * phase_m
    S_fock = np.zeros((Nk, 8, 8), dtype=np.complex128)
    S_fock[:, :4, :4] = S11
    S_fock[:, 4:, 4:] = S22
    S_fock[:, :4, 4:] = S12
    S_fock[:, 4:, :4] = np.conj(np.swapaxes(S12, 1, 2))
    return S_fock, np.divide(chi_sum, np.maximum(chi_cnt, 1))


def build_matsubara_quadrature(beta, w_cut=6.5, n_gl=16, n_min=32):
    r"""Hybrid exact Matsubara sum (omega <= w_cut) + Euler-Maclaurin Gauss-Legendre tail."""
    n_ex = max(n_min, int(np.ceil((w_cut * beta / (2.0 * np.pi)) + 0.5)))
    iwn_ex = np.pi * (2 * np.arange(n_ex) + 1) / beta
    w_ex = np.full(n_ex, 1.0 / beta, dtype=np.float64)
    w_mid = 2.0 * np.pi * n_ex / beta
    xq, wq = np.polynomial.legendre.leggauss(n_gl)
    uq = 0.5 * (1.0 + xq)
    iwn_tail = w_mid / uq
    order = np.argsort(iwn_tail)
    iwn_tail = iwn_tail[order]
    w_tail = (wq[order] * w_mid) / (4.0 * np.pi * (uq[order] ** 2))
    return np.concatenate([iwn_ex, iwn_tail]), np.concatenate([w_ex, w_tail]), n_ex


def bare_drude_at_p(t_norm, p_target, Nk=120):
    ks = np.linspace(-np.pi, np.pi, Nk, endpoint=False) + np.pi / Nk
    kx, ky = np.meshgrid(ks, ks, indexing="ij")
    eps = np.zeros_like(kx)
    txx = np.zeros_like(kx)
    for s_idx, tv in enumerate(t_norm):
        if abs(tv) < 1e-12:
            continue
        for dx, dy in SHELLS[s_idx]:
            c = np.cos(kx * dx + ky * dy)
            eps += tv * c
            txx += -(dx * dx) * tv * c
    flat_e = eps.ravel()
    flat_t = txx.ravel()
    order = np.argsort(flat_e)
    n_occ = max(0, min(len(flat_e), int(round(0.5 * (1.0 - p_target) * len(flat_e)))))
    return float(2.0 * np.sum(flat_t[order[:n_occ]]) / len(flat_e))


# ==============================================================================
# 3. Z2 x Z2 Symmetry-Blocked ED Solvers (N_b = 4 Finite-T & T=0; N_b = 5 T=0)
# ==============================================================================
class FastFiniteTED16:
    r"""Z2 x Z2 cluster-momentum-blocked 16-mode Nambu ED solver (T=0 and finite T)."""

    def __init__(self, finite_T_support=True):
        self.finite_T_support = finite_T_support
        all_states = np.arange(1 << 16, dtype=np.int32)
        pop = np.zeros(1 << 16, dtype=np.int8)
        for b in range(16):
            pop += (all_states >> b) & 1
        self.pop_table = pop
        self.low_mask = np.array([(1 << b) - 1 for b in range(16)], dtype=np.int32)

        p4 = [[0, 1, 2, 3], [1, 0, 3, 2], [2, 3, 0, 1], [3, 2, 1, 0]]
        self.perm_state = np.zeros((4, 1 << 16), dtype=np.int32)
        self.perm_sign = np.ones((4, 1 << 16), dtype=np.int8)
        self.perm_state[0] = all_states
        for g in (1, 2, 3):
            pm = [4 * blk + x for blk in range(4) for x in p4[g]]
            new_st = np.zeros(1 << 16, dtype=np.int32)
            inv = np.zeros(1 << 16, dtype=np.int32)
            for b in range(16):
                new_st |= ((all_states >> b) & 1) << pm[b]
            for a in range(16):
                for b in range(a + 1, 16):
                    if pm[a] > pm[b]:
                        inv += ((all_states >> a) & 1) & ((all_states >> b) & 1)
            self.perm_state[g] = new_st
            self.perm_sign[g] = np.where((inv & 1) == 0, 1, -1).astype(np.int8)

        self.chi = np.array([[1, 1, 1, 1], [1, -1, 1, -1], [1, 1, -1, -1], [1, -1, -1, 1]], dtype=np.float64)
        canon = np.min(self.perm_state, axis=0)
        g_map = np.zeros(1 << 16, dtype=np.int8)
        sgn_map = np.ones(1 << 16, dtype=np.int8)
        for g in (3, 2, 1, 0):
            m = self.perm_state[g, canon] == all_states
            g_map[m] = g
            sgn_map[m] = self.perm_sign[g, canon[m]]
        self.g_map = g_map
        self.sgn_map = sgn_map

        if finite_T_support:
            self.therm_N = (6, 7, 8, 9, 10)
            needed = [(N, K) for N in range(5, 12) for K in range(4)]
        else:
            self.therm_N = (8,)
            needed = [(8, 0), (7, 0), (7, 1), (7, 3), (9, 0), (9, 1), (9, 3)]

        self.reps, self.norms, self.rep_idx = {}, {}, {}
        self.diag_U, self.diag_V1, self.diag_V2, self.n_tot_rep = {}, {}, {}, {}
        for N, K in needed:
            st_N = all_states[pop == N]
            reps_all = st_N[canon[st_N] == st_N]
            S_r = np.zeros(len(reps_all), dtype=np.float64)
            for g in range(4):
                S_r += (self.perm_state[g, reps_all] == reps_all) * self.chi[K, g] * self.perm_sign[g, reps_all]
            keep = S_r > 0.5
            reps = reps_all[keep]
            self.reps[(N, K)] = reps
            self.norms[(N, K)] = np.sqrt(4.0 * S_r[keep])
            idx_arr = np.full(1 << 16, -1, dtype=np.int32)
            idx_arr[reps] = np.arange(len(reps), dtype=np.int32)
            self.rep_idx[(N, K)] = idx_arr[canon]
            nup = np.stack([(reps >> i) & 1 for i in range(4)], axis=1).astype(np.float64)
            ndn = np.stack([1 - ((reps >> (8 + i)) & 1) for i in range(4)], axis=1).astype(np.float64)
            nt = nup + ndn
            self.diag_U[(N, K)] = np.sum(nup * ndn, axis=1)
            self.diag_V1[(N, K)] = nt[:, 0] * nt[:, 1] + nt[:, 2] * nt[:, 3] + nt[:, 0] * nt[:, 2] + nt[:, 1] * nt[:, 3]
            self.diag_V2[(N, K)] = nt[:, 0] * nt[:, 3] + nt[:, 1] * nt[:, 2]
            self.n_tot_rep[(N, K)] = np.mean(nt, axis=1)

        self._precompile_hop_ops(needed)
        self._precompile_fermion_ops()

    def _precompile_hop_ops(self, needed):
        def make_pairs_4x4(shape):
            if shape == "diag":
                return [(i, i, 1.0) for i in range(4)]
            elif shape == "nn":
                return [(0, 1, 1.0), (1, 0, 1.0), (2, 3, 1.0), (3, 2, 1.0),
                        (0, 2, 1.0), (2, 0, 1.0), (1, 3, 1.0), (3, 1, 1.0)]
            elif shape == "nnn":
                return [(0, 3, 1.0), (3, 0, 1.0), (1, 2, 1.0), (2, 1, 1.0)]
            return [(0, 1, 1.0), (1, 0, 1.0), (2, 3, 1.0), (3, 2, 1.0),
                    (0, 2, -1.0), (2, 0, -1.0), (1, 3, -1.0), (3, 1, -1.0)]

        op_defs = {}
        for sh in ("diag", "nn", "nnn"):
            p4 = make_pairs_4x4(sh)
            op_defs[f"cc_{sh}"] = [(i, j, w) for i, j, w in p4] + [(8 + i, 8 + j, -w) for i, j, w in p4]
            op_defs[f"bb_{sh}"] = [(4 + i, 4 + j, w) for i, j, w in p4] + [(12 + i, 12 + j, -w) for i, j, w in p4]
            op_defs[f"cb_{sh}"] = (
                [(i, 4 + j, w) for i, j, w in p4] + [(4 + j, i, w) for i, j, w in p4]
                + [(8 + i, 12 + j, -w) for i, j, w in p4] + [(12 + j, 8 + i, -w) for i, j, w in p4]
            )
        p4d = make_pairs_4x4("dwave")
        op_defs["cb_anom"] = (
            [(i, 12 + j, w) for i, j, w in p4d] + [(12 + j, i, w) for i, j, w in p4d]
            + [(4 + i, 8 + j, w) for i, j, w in p4d] + [(8 + j, 4 + i, w) for i, j, w in p4d]
        )

        self.op_mats = {}
        for N, K in needed:
            reps, norms, r_idx = self.reps[(N, K)], self.norms[(N, K)], self.rep_idx[(N, K)]
            dim = len(reps)
            mats = {}
            for name, terms in op_defs.items():
                rows, cols, vals = [], [], []
                for p, q, w in terms:
                    if p == q:
                        rows.append(np.arange(dim, dtype=np.int32))
                        cols.append(np.arange(dim, dtype=np.int32))
                        vals.append(w * ((reps >> p) & 1).astype(np.float64))
                    else:
                        bit_p, bit_q = 1 << p, 1 << q
                        lo, hi = (p, q) if p < q else (q, p)
                        mask_btw = ((1 << hi) - 1) ^ ((1 << (lo + 1)) - 1)
                        src = np.nonzero(((reps & bit_q) != 0) & ((reps & bit_p) == 0))[0].astype(np.int32)
                        if len(src) == 0:
                            continue
                        st_src = reps[src]
                        st_new = (st_src ^ bit_q) | bit_p
                        dst = r_idx[st_new]
                        keep = dst >= 0
                        if not np.any(keep):
                            continue
                        src, st_src, st_new, dst = src[keep], st_src[keep], st_new[keep], dst[keep]
                        sgn_hop = np.where((self.pop_table[st_src & mask_btw] & 1) == 0, 1.0, -1.0)
                        mat_el = w * sgn_hop * self.sgn_map[st_new].astype(np.float64) * self.chi[K, self.g_map[st_new]] * (norms[dst] / norms[src])
                        rows.append(dst); cols.append(src); vals.append(mat_el)
                mat = csr_matrix((np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))), shape=(dim, dim))
                mat.sum_duplicates()
                mats[name] = mat
            self.op_mats[(N, K)] = mats

    def _precompile_fermion_ops(self):
        self.cdag_ops, self.cann_ops = {}, {}
        if self.finite_T_support:
            spec_list = [("0_up", 0, 0), ("M_up", 3, 0), ("X_up", 1, 0), ("X_dn", 1, 8), ("Y_up", 2, 0), ("Y_dn", 2, 8)]
            src_sectors = [(N, K) for N in self.therm_N for K in range(4)]
        else:
            spec_list = [("0_up", 0, 0), ("M_up", 3, 0), ("X_up", 1, 0), ("X_dn", 1, 8)]
            src_sectors = [(8, 0)]

        for N_src, K_src in src_sectors:
            reps_s, norms_s, dim_s = self.reps[(N_src, K_src)], self.norms[(N_src, K_src)], len(self.reps[(N_src, K_src)])
            for label, K_op, offset in spec_list:
                K_dst = K_src ^ K_op
                for dag, N_dst, store in [(True, N_src + 1, self.cdag_ops), (False, N_src - 1, self.cann_ops)]:
                    reps_d, norms_d, ridx_d = self.reps[(N_dst, K_dst)], self.norms[(N_dst, K_dst)], self.rep_idx[(N_dst, K_dst)]
                    rows, cols, vals = [], [], []
                    for i in range(4):
                        p = offset + i; c = U_K[K_op, i]; bit_p = 1 << p
                        src = np.nonzero(((reps_s & bit_p) == 0) if dag else ((reps_s & bit_p) != 0))[0].astype(np.int32)
                        if len(src) == 0:
                            continue
                        st_src = reps_s[src]
                        st_new = (st_src | bit_p) if dag else (st_src ^ bit_p)
                        dst = ridx_d[st_new]
                        keep = dst >= 0
                        if not np.any(keep):
                            continue
                        src, st_src, st_new, dst = src[keep], st_src[keep], st_new[keep], dst[keep]
                        sgn_op = np.where((self.pop_table[st_src & self.low_mask[p]] & 1) == 0, 1.0, -1.0)
                        rows.append(dst); cols.append(src)
                        vals.append(c * sgn_op * self.sgn_map[st_new].astype(np.float64) * self.chi[K_dst, self.g_map[st_new]] * (norms_d[dst] / norms_s[src]))
                    M = csr_matrix((np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))), shape=(len(reps_d), dim_s))
                    M.sum_duplicates()
                    store[(N_src, K_src, label)] = M

    def assemble_H(self, N, K, coeffs, U, V1=0.0, V2=0.0):
        mats = self.op_mats[(N, K)]
        H = None
        for name, val in coeffs.items():
            if abs(val) > 1e-14:
                term = val * mats[name]
                H = term if H is None else (H + term)
        diag_int = U * self.diag_U[(N, K)]
        if abs(V1) > 1e-14:
            diag_int = diag_int + V1 * self.diag_V1[(N, K)]
        if abs(V2) > 1e-14:
            diag_int = diag_int + V2 * self.diag_V2[(N, K)]
        H = H.copy()
        H.setdiag(H.diagonal() + diag_int)
        return H

    @staticmethod
    def params_to_coeffs(params, t_c, mu):
        e0, V0, eM, VM, eX, VX, WX = params
        h_bb = U_K.T @ np.diag([e0, eX, eX, eM]) @ U_K
        t_cb = U_K.T @ np.diag([V0, VX, VX, VM]) @ U_K
        d_cb = U_K.T @ np.diag([0.0, WX, -WX, 0.0]) @ U_K
        h_cc = t_c - mu * np.eye(4)
        return {
            "cc_diag": h_cc[0, 0], "cc_nn": h_cc[0, 1], "cc_nnn": h_cc[0, 3],
            "bb_diag": h_bb[0, 0], "bb_nn": h_bb[0, 1], "bb_nnn": h_bb[0, 3],
            "cb_diag": t_cb[0, 0], "cb_nn": t_cb[0, 1], "cb_nnn": t_cb[0, 3],
            "cb_anom": d_cb[0, 1],
        }

    @staticmethod
    def lanczos_cf(H_mat, v0, z_arr, n_iter=65, sign=+1.0, E_shift=0.0):
        norm2 = float(np.dot(v0, v0))
        if norm2 < 1e-24:
            return np.zeros_like(z_arr, dtype=np.complex128)
        q = v0 / np.sqrt(norm2)
        q_prev = np.zeros_like(q)
        alphas, betas = [], []
        beta_prev = 0.0
        for it in range(n_iter):
            w = H_mat @ q
            if it > 0:
                w -= beta_prev * q_prev
            alpha = float(np.dot(q, w))
            w -= alpha * q
            alphas.append(alpha)
            bv = float(np.linalg.norm(w))
            if bv < 1e-12:
                break
            betas.append(bv)
            q_prev, q, beta_prev = q, w / bv, bv
        m = len(alphas)
        T = np.diag(alphas)
        if m > 1:
            T += np.diag(betas[: m - 1], 1) + np.diag(betas[: m - 1], -1)
        evals, evecs = np.linalg.eigh(T)
        weights = norm2 * (evecs[0, :] ** 2)
        return np.sum(weights[None, :] / (z_arr[:, None] - sign * (evals[None, :] - E_shift)), axis=1)

    def solve_impurity_T0(self, params, t_c, mu, U, V1, V2, iwn, v0_guess=None):
        coeffs = self.params_to_coeffs(params, t_c, mu)
        H8 = self.assemble_H(8, 0, coeffs, U, V1, V2)
        evals, evecs = eigsh(H8, k=1, which="SA", v0=v0_guess, tol=1e-10)
        E0 = float(evals[0]); psi0 = evecs[:, 0]
        prob = psi0 ** 2
        n_avg = float(np.dot(prob, self.n_tot_rep[(8, 0)]))
        docc = float(np.dot(prob, self.diag_U[(8, 0)]) / 4.0)
        z = 1j * iwn
        G_K = {}
        for label, K_op in [("0", 0), ("M", 3)]:
            H9 = self.assemble_H(9, K_op, coeffs, U, V1, V2)
            H7 = self.assemble_H(7, K_op, coeffs, U, V1, V2)
            G_K[label] = (
                self.lanczos_cf(H9, self.cdag_ops[(8, 0, f"{label}_up")] @ psi0, z, 65, +1.0, E0)
                + self.lanczos_cf(H7, self.cann_ops[(8, 0, f"{label}_up")] @ psi0, z, 65, -1.0, E0)
            )
        H9X = self.assemble_H(9, 1, coeffs, U, V1, V2)
        H7X = self.assemble_H(7, 1, coeffs, U, V1, V2)
        vpu = self.cdag_ops[(8, 0, "X_up")] @ psi0; vmu = self.cann_ops[(8, 0, "X_up")] @ psi0
        vpd = self.cdag_ops[(8, 0, "X_dn")] @ psi0; vmd = self.cann_ops[(8, 0, "X_dn")] @ psi0
        GX11 = self.lanczos_cf(H9X, vpu, z, 65, +1.0, E0) + self.lanczos_cf(H7X, vmu, z, 65, -1.0, E0)
        GX22 = self.lanczos_cf(H9X, vpd, z, 65, +1.0, E0) + self.lanczos_cf(H7X, vmd, z, 65, -1.0, E0)
        GXs = self.lanczos_cf(H9X, vpu + vpd, z, 65, +1.0, E0) + self.lanczos_cf(H7X, vmu + vmd, z, 65, -1.0, E0)
        G_K["X11"], G_K["X22"], G_K["X12"] = GX11, GX22, 0.5 * (GXs - GX11 - GX22)
        return G_K, {"E0": E0, "n": n_avg, "docc": docc, "bond_x": -0.5 * float(np.dot(vmu, vmd)), "psi0": psi0, "n_states": 1}

    def solve_impurity_finite_T(self, params, t_c, mu, U, V1, V2, iwn, T, w_cut=4e-4, n_lanczos=50):
        if T <= 1e-6:
            return self.solve_impurity_T0(params, t_c, mu, U, V1, V2, iwn)
        beta = 1.0 / T
        coeffs = self.params_to_coeffs(params, t_c, mu)
        if T < 0.020:
            k_map = {8: 2, 7: 1, 9: 1}
        elif T < 0.032:
            k_map = {8: 3, 7: 2, 9: 2}
        else:
            k_map = {8: 3, 7: 2, 9: 2, 6: 1, 10: 1}
        H_cache = {}
        def get_H(N, K):
            key = (N, K)
            if key not in H_cache:
                H_cache[key] = self.assemble_H(N, K, coeffs, U, V1, V2)
            return H_cache[key]

        all_states = []
        E_min = np.inf
        for N, k_req in k_map.items():
            for K in range(4):
                ev, evec = eigsh(get_H(N, K), k=k_req, which="SA", tol=1e-6)
                order = np.argsort(ev)
                ev, evec = ev[order], evec[:, order]
                if ev[0] < E_min:
                    E_min = float(ev[0])
                for j in range(len(ev)):
                    all_states.append((float(ev[j]), N, K, evec[:, j]))

        raw_w = np.array([np.exp(-beta * (st[0] - E_min)) for st in all_states])
        Z = float(np.sum(raw_w))
        probs = raw_w / Z
        kept = [(probs[i], *all_states[i]) for i in range(len(all_states)) if probs[i] >= w_cut]
        p_sum = sum(x[0] for x in kept)

        z = 1j * iwn
        G0 = np.zeros(len(iwn), dtype=np.complex128)
        GM = np.zeros(len(iwn), dtype=np.complex128)
        GX11 = np.zeros(len(iwn), dtype=np.complex128)
        GX22 = np.zeros(len(iwn), dtype=np.complex128)
        GX12 = np.zeros(len(iwn), dtype=np.complex128)
        n_avg = docc = pair_X = 0.0

        for pm_raw, Em, N, K, psi in kept:
            pm = pm_raw / p_sum
            pr2 = psi ** 2
            n_avg += pm * float(np.dot(pr2, self.n_tot_rep[(N, K)]))
            docc += pm * float(np.dot(pr2, self.diag_U[(N, K)]) / 4.0)
            for label, K_op, accum in [("0", 0, G0), ("M", 3, GM)]:
                K_dst = K ^ K_op
                accum += pm * (
                    self.lanczos_cf(get_H(N + 1, K_dst), self.cdag_ops[(N, K, f"{label}_up")] @ psi, z, n_lanczos, +1.0, Em)
                    + self.lanczos_cf(get_H(N - 1, K_dst), self.cann_ops[(N, K, f"{label}_up")] @ psi, z, n_lanczos, -1.0, Em)
                )
            # Exact C_4 symmetry: for K in (0, 3), X and Y channels are identically equal!
            xy_channels = [("X", 1, +1.0, 1.0)] if K in (0, 3) else [("X", 1, +1.0, 0.5), ("Y", 2, -1.0, 0.5)]
            for tag, K_op, sgn_d, wt_xy in xy_channels:
                K_dst = K ^ K_op
                Hp, Hm = get_H(N + 1, K_dst), get_H(N - 1, K_dst)
                vpu = self.cdag_ops[(N, K, f"{tag}_up")] @ psi; vmu = self.cann_ops[(N, K, f"{tag}_up")] @ psi
                vpd = self.cdag_ops[(N, K, f"{tag}_dn")] @ psi; vmd = self.cann_ops[(N, K, f"{tag}_dn")] @ psi
                g11 = self.lanczos_cf(Hp, vpu, z, n_lanczos, +1.0, Em) + self.lanczos_cf(Hm, vmu, z, n_lanczos, -1.0, Em)
                g22 = self.lanczos_cf(Hp, vpd, z, n_lanczos, +1.0, Em) + self.lanczos_cf(Hm, vmd, z, n_lanczos, -1.0, Em)
                gs = self.lanczos_cf(Hp, vpu + vpd, z, n_lanczos, +1.0, Em) + self.lanczos_cf(Hm, vmu + vmd, z, n_lanczos, -1.0, Em)
                GX11 += wt_xy * pm * g11
                GX22 += wt_xy * pm * g22
                GX12 += wt_xy * pm * sgn_d * 0.5 * (gs - g11 - g22)
                pair_X += wt_xy * pm * sgn_d * float(np.dot(vmu, vmd))

        return {"0": G0, "M": GM, "X11": GX11, "X22": GX22, "X12": GX12}, {
            "E0": E_min, "n": n_avg, "docc": docc, "bond_x": -0.5 * pair_X, "n_states": len(kept), "psi0": None
        }


class FastED18Nb5:
    r"""Z2 x Z2 symmetry-blocked T=0 ED solver with N_c=4, N_b=5 (2nd bath pole at K=(0,0))."""

    def __init__(self):
        all_states = np.arange(1 << 18, dtype=np.int32)
        pop = np.zeros(1 << 18, dtype=np.int8)
        for b in range(18):
            pop += (all_states >> b) & 1
        self.pop_table = pop
        self.low_mask = np.array([(1 << b) - 1 for b in range(18)], dtype=np.int32)
        p4 = [[0, 1, 2, 3], [1, 0, 3, 2], [2, 3, 0, 1], [3, 2, 1, 0]]
        self.perm_state = np.zeros((4, 1 << 18), dtype=np.int32)
        self.perm_sign = np.ones((4, 1 << 18), dtype=np.int8)
        self.perm_state[0] = all_states
        for g in (1, 2, 3):
            pm = [x for x in p4[g]] + [4 + x for x in p4[g]] + [8] + [9 + x for x in p4[g]] + [13 + x for x in p4[g]] + [17]
            new_st = np.zeros(1 << 18, dtype=np.int32)
            inv = np.zeros(1 << 18, dtype=np.int32)
            for b in range(18):
                new_st |= ((all_states >> b) & 1) << pm[b]
            for a in range(18):
                for b in range(a + 1, 18):
                    if pm[a] > pm[b]:
                        inv += ((all_states >> a) & 1) & ((all_states >> b) & 1)
            self.perm_state[g] = new_st
            self.perm_sign[g] = np.where((inv & 1) == 0, 1, -1).astype(np.int8)
        self.chi = np.array([[1, 1, 1, 1], [1, -1, 1, -1], [1, 1, -1, -1], [1, -1, -1, 1]], dtype=np.float64)
        canon = np.min(self.perm_state, axis=0)
        g_map = np.zeros(1 << 18, dtype=np.int8)
        sgn_map = np.ones(1 << 18, dtype=np.int8)
        for g in (3, 2, 1, 0):
            m = self.perm_state[g, canon] == all_states
            g_map[m] = g; sgn_map[m] = self.perm_sign[g, canon[m]]
        self.g_map = g_map; self.sgn_map = sgn_map

        needed = [(9, 0), (8, 0), (8, 1), (8, 3), (10, 0), (10, 1), (10, 3)]
        self.reps, self.norms, self.rep_idx = {}, {}, {}
        self.diag_U, self.diag_V1, self.diag_V2, self.n_tot_rep = {}, {}, {}, {}
        for N, K in needed:
            st_N = all_states[pop == N]
            reps_all = st_N[canon[st_N] == st_N]
            S_r = np.zeros(len(reps_all), dtype=np.float64)
            for g in range(4):
                S_r += (self.perm_state[g, reps_all] == reps_all) * self.chi[K, g] * self.perm_sign[g, reps_all]
            keep = S_r > 0.5
            reps = reps_all[keep]
            self.reps[(N, K)] = reps; self.norms[(N, K)] = np.sqrt(4.0 * S_r[keep])
            idx_arr = np.full(1 << 18, -1, dtype=np.int32); idx_arr[reps] = np.arange(len(reps), dtype=np.int32)
            self.rep_idx[(N, K)] = idx_arr[canon]
            nup = np.stack([(reps >> i) & 1 for i in range(4)], axis=1).astype(np.float64)
            ndn = np.stack([1 - ((reps >> (9 + i)) & 1) for i in range(4)], axis=1).astype(np.float64)
            nt = nup + ndn
            self.diag_U[(N, K)] = np.sum(nup * ndn, axis=1)
            self.diag_V1[(N, K)] = nt[:, 0] * nt[:, 1] + nt[:, 2] * nt[:, 3] + nt[:, 0] * nt[:, 2] + nt[:, 1] * nt[:, 3]
            self.diag_V2[(N, K)] = nt[:, 0] * nt[:, 3] + nt[:, 1] * nt[:, 2]
            self.n_tot_rep[(N, K)] = np.mean(nt, axis=1)

        def make_pairs_4x4(shape):
            if shape == "diag": return [(i, i, 1.0) for i in range(4)]
            if shape == "nn": return [(0, 1, 1.0), (1, 0, 1.0), (2, 3, 1.0), (3, 2, 1.0), (0, 2, 1.0), (2, 0, 1.0), (1, 3, 1.0), (3, 1, 1.0)]
            if shape == "nnn": return [(0, 3, 1.0), (3, 0, 1.0), (1, 2, 1.0), (2, 1, 1.0)]
            return [(0, 1, 1.0), (1, 0, 1.0), (2, 3, 1.0), (3, 2, 1.0), (0, 2, -1.0), (2, 0, -1.0), (1, 3, -1.0), (3, 1, -1.0)]

        op_defs = {}
        for sh in ("diag", "nn", "nnn"):
            p4 = make_pairs_4x4(sh)
            op_defs[f"cc_{sh}"] = [(i, j, w) for i, j, w in p4] + [(9 + i, 9 + j, -w) for i, j, w in p4]
            op_defs[f"bb_{sh}"] = [(4 + i, 4 + j, w) for i, j, w in p4] + [(13 + i, 13 + j, -w) for i, j, w in p4]
            op_defs[f"cb_{sh}"] = (
                [(i, 4 + j, w) for i, j, w in p4] + [(4 + j, i, w) for i, j, w in p4]
                + [(9 + i, 13 + j, -w) for i, j, w in p4] + [(13 + j, 9 + i, -w) for i, j, w in p4]
            )
        p4d = make_pairs_4x4("dwave")
        op_defs["cb_anom"] = (
            [(i, 13 + j, w) for i, j, w in p4d] + [(13 + j, i, w) for i, j, w in p4d]
            + [(4 + i, 9 + j, w) for i, j, w in p4d] + [(9 + j, 4 + i, w) for i, j, w in p4d]
        )
        op_defs["b2_diag"] = [(8, 8, 1.0), (17, 17, -1.0)]
        op_defs["cb2_0"] = (
            [(i, 8, 0.5) for i in range(4)] + [(8, i, 0.5) for i in range(4)]
            + [(9 + i, 17, -0.5) for i in range(4)] + [(17, 9 + i, -0.5) for i in range(4)]
        )
        self.op_mats = {}
        for N, K in needed:
            reps, norms, r_idx = self.reps[(N, K)], self.norms[(N, K)], self.rep_idx[(N, K)]
            dim = len(reps); mats = {}
            for name, terms in op_defs.items():
                rows, cols, vals = [], [], []
                for p, q, w in terms:
                    if p == q:
                        rows.append(np.arange(dim, dtype=np.int32)); cols.append(np.arange(dim, dtype=np.int32))
                        vals.append(w * ((reps >> p) & 1).astype(np.float64))
                    else:
                        bit_p, bit_q = 1 << p, 1 << q
                        lo, hi = (p, q) if p < q else (q, p)
                        mask_btw = ((1 << hi) - 1) ^ ((1 << (lo + 1)) - 1)
                        src = np.nonzero(((reps & bit_q) != 0) & ((reps & bit_p) == 0))[0].astype(np.int32)
                        if len(src) == 0: continue
                        st_src = reps[src]; st_new = (st_src ^ bit_q) | bit_p; dst = r_idx[st_new]
                        keep = dst >= 0
                        if not np.any(keep): continue
                        src, st_src, st_new, dst = src[keep], st_src[keep], st_new[keep], dst[keep]
                        sgn_hop = np.where((self.pop_table[st_src & mask_btw] & 1) == 0, 1.0, -1.0)
                        rows.append(dst); cols.append(src)
                        vals.append(w * sgn_hop * self.sgn_map[st_new].astype(np.float64) * self.chi[K, self.g_map[st_new]] * (norms[dst] / norms[src]))
                mat = csr_matrix((np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))), shape=(dim, dim))
                mat.sum_duplicates(); mats[name] = mat
            self.op_mats[(N, K)] = mats

        self.cdag_ops, self.cann_ops = {}, {}
        reps9, norms9, dim9 = self.reps[(9, 0)], self.norms[(9, 0)], len(self.reps[(9, 0)])
        for label, K_op, offset in [("0_up", 0, 0), ("M_up", 3, 0), ("X_up", 1, 0), ("X_dn", 1, 9)]:
            for dag, N_dst, store in [(True, 10, self.cdag_ops), (False, 8, self.cann_ops)]:
                reps_d, norms_d, ridx_d = self.reps[(N_dst, K_op)], self.norms[(N_dst, K_op)], self.rep_idx[(N_dst, K_op)]
                rows, cols, vals = [], [], []
                for i in range(4):
                    p = offset + i; c = U_K[K_op, i]; bit_p = 1 << p
                    src = np.nonzero(((reps9 & bit_p) == 0) if dag else ((reps9 & bit_p) != 0))[0].astype(np.int32)
                    st_src = reps9[src]; st_new = (st_src | bit_p) if dag else (st_src ^ bit_p); dst = ridx_d[st_new]
                    keep = dst >= 0
                    src, st_src, st_new, dst = src[keep], st_src[keep], st_new[keep], dst[keep]
                    sgn_op = np.where((self.pop_table[st_src & self.low_mask[p]] & 1) == 0, 1.0, -1.0)
                    rows.append(dst); cols.append(src)
                    vals.append(c * sgn_op * self.sgn_map[st_new].astype(np.float64) * self.chi[K_op, self.g_map[st_new]] * (norms_d[dst] / norms9[src]))
                M = csr_matrix((np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))), shape=(len(reps_d), dim9))
                M.sum_duplicates(); store[label] = M

    def assemble_H(self, N, K, coeffs, U, V1, V2):
        mats = self.op_mats[(N, K)]
        H = None
        for name, val in coeffs.items():
            if abs(val) > 1e-14:
                term = val * mats[name]
                H = term if H is None else (H + term)
        diag_int = U * self.diag_U[(N, K)] + V1 * self.diag_V1[(N, K)] + V2 * self.diag_V2[(N, K)]
        H = H.copy(); H.setdiag(H.diagonal() + diag_int)
        return H

    def solve_impurity(self, p9, t_c, mu, U, V1, V2, iwn, v0_guess=None):
        e01, V01, e02, V02, eM, VM, eX, VX, WX = p9
        h_bb = U_K.T @ np.diag([e01, eX, eX, eM]) @ U_K
        t_cb = U_K.T @ np.diag([V01, VX, VX, VM]) @ U_K
        d_cb = U_K.T @ np.diag([0.0, WX, -WX, 0.0]) @ U_K
        h_cc = t_c - mu * np.eye(4)
        coeffs = {
            "cc_diag": h_cc[0, 0], "cc_nn": h_cc[0, 1], "cc_nnn": h_cc[0, 3],
            "bb_diag": h_bb[0, 0], "bb_nn": h_bb[0, 1], "bb_nnn": h_bb[0, 3],
            "cb_diag": t_cb[0, 0], "cb_nn": t_cb[0, 1], "cb_nnn": t_cb[0, 3],
            "cb_anom": d_cb[0, 1], "b2_diag": e02, "cb2_0": V02,
        }
        evals, evecs = eigsh(self.assemble_H(9, 0, coeffs, U, V1, V2), k=1, which="SA", v0=v0_guess, tol=1e-9)
        E0 = float(evals[0]); psi0 = evecs[:, 0]
        n_avg = float(np.dot(psi0 ** 2, self.n_tot_rep[(9, 0)]))
        z = 1j * iwn; G_K = {}
        for label, K_op in [("0", 0), ("M", 3)]:
            G_K[label] = (
                FastFiniteTED16.lanczos_cf(self.assemble_H(10, K_op, coeffs, U, V1, V2), self.cdag_ops[f"{label}_up"] @ psi0, z, 65, +1.0, E0)
                + FastFiniteTED16.lanczos_cf(self.assemble_H(8, K_op, coeffs, U, V1, V2), self.cann_ops[f"{label}_up"] @ psi0, z, 65, -1.0, E0)
            )
        HpX = self.assemble_H(10, 1, coeffs, U, V1, V2); HmX = self.assemble_H(8, 1, coeffs, U, V1, V2)
        vpu = self.cdag_ops["X_up"] @ psi0; vmu = self.cann_ops["X_up"] @ psi0
        vpd = self.cdag_ops["X_dn"] @ psi0; vmd = self.cann_ops["X_dn"] @ psi0
        GX11 = FastFiniteTED16.lanczos_cf(HpX, vpu, z, 65, +1.0, E0) + FastFiniteTED16.lanczos_cf(HmX, vmu, z, 65, -1.0, E0)
        GX22 = FastFiniteTED16.lanczos_cf(HpX, vpd, z, 65, +1.0, E0) + FastFiniteTED16.lanczos_cf(HmX, vmd, z, 65, -1.0, E0)
        GXs = FastFiniteTED16.lanczos_cf(HpX, vpu + vpd, z, 65, +1.0, E0) + FastFiniteTED16.lanczos_cf(HmX, vmu + vmd, z, 65, -1.0, E0)
        G_K["X11"], G_K["X22"], G_K["X12"] = GX11, GX22, 0.5 * (GXs - GX11 - GX22)
        return G_K, {"n": n_avg, "bond_x": -0.5 * float(np.dot(vmu, vmd)), "psi0": psi0}


# ==============================================================================
# 4. CDMFT Loop, Stiffness (In-Plane & c-Axis), and XY / RG Phase Ordering
# ==============================================================================
def bath_hyb_K(params, iwn):
    e0, V0, eM, VM, eX, VX, WX = params
    z = 1j * iwn
    return {
        "0": (V0 ** 2) / (z - e0), "M": (VM ** 2) / (z - eM),
        "X11": (VX ** 2) / (z - eX) + (WX ** 2) / (z + eX),
        "X22": (WX ** 2) / (z - eX) + (VX ** 2) / (z + eX),
        "X12": (VX * WX) * (1.0 / (z - eX) - 1.0 / (z + eX)),
    }


def sigma_K_from_imp(G_K, D_K, t_c_K, mu, iwn):
    z = 1j * iwn
    det = G_K["X11"] * G_K["X22"] - G_K["X12"] ** 2
    return {
        "0": (z + mu - t_c_K[0] - D_K["0"]) - 1.0 / G_K["0"],
        "M": (z + mu - t_c_K[3] - D_K["M"]) - 1.0 / G_K["M"],
        "X11": (z + mu - t_c_K[1] - D_K["X11"]) - G_K["X22"] / det,
        "X22": (z - mu + t_c_K[1] - D_K["X22"]) - G_K["X11"] / det,
        "X12": (-D_K["X12"]) + G_K["X12"] / det,
    }


def sigma_K_to_site(S_K):
    Nw = len(S_K["0"])
    S_site = np.zeros((Nw, 8, 8), dtype=np.complex128)
    S11_K = np.stack([S_K["0"], S_K["X11"], S_K["X11"], S_K["M"]], axis=1)
    S22_K = np.stack([-S_K["0"].conj(), S_K["X22"], S_K["X22"], -S_K["M"].conj()], axis=1)
    S12_K = np.stack([np.zeros(Nw), S_K["X12"], -S_K["X12"], np.zeros(Nw)], axis=1)
    S_site[:, :4, :4] = np.einsum("ki,wk,kj->wij", U_K, S11_K, U_K)
    S_site[:, 4:, 4:] = np.einsum("ki,wk,kj->wij", U_K, S22_K, U_K)
    S_site[:, :4, 4:] = np.einsum("ki,wk,kj->wij", U_K, S12_K, U_K)
    S_site[:, 4:, :4] = S_site[:, :4, 4:]
    return S_site


def fit_bath_params(D_target, iwn, params_init, w_cut=3.0, allow_sc=True):
    mask = iwn <= w_cut
    if np.sum(mask) < 4:
        mask[: min(6, len(iwn))] = True
    iw_f = iwn[mask]
    wt = 1.0 / np.sqrt(iw_f + 0.1)
    t0, tM, tX11, tX12 = D_target["0"][mask], D_target["M"][mask], D_target["X11"][mask], D_target["X12"][mask]
    p0 = least_squares(lambda x: np.concatenate([wt * ((x[1] ** 2) / (1j * iw_f - x[0]) - t0).real, wt * ((x[1] ** 2) / (1j * iw_f - x[0]) - t0).imag]), params_init[0:2], method="lm").x
    pM = least_squares(lambda x: np.concatenate([wt * ((x[1] ** 2) / (1j * iw_f - x[0]) - tM).real, wt * ((x[1] ** 2) / (1j * iw_f - x[0]) - tM).imag]), params_init[2:4], method="lm").x
    def rX(x):
        eX, VX, WX = x
        if not allow_sc: WX = 0.0
        z = 1j * iw_f
        d11 = (VX ** 2) / (z - eX) + (WX ** 2) / (z + eX) - tX11
        d12 = (VX * WX) * (1.0 / (z - eX) - 1.0 / (z + eX)) - tX12
        return np.concatenate([wt * d11.real, wt * d11.imag, wt * d12.real])
    if allow_sc:
        pX = least_squares(rX, params_init[4:7], method="lm").x
    else:
        pXn = least_squares(lambda x: rX([x[0], x[1], 0.0]), params_init[4:6], method="lm").x
        pX = np.array([pXn[0], pXn[1], 0.0])
    return np.concatenate([p0, pM, pX])


def solve_extended_cdmft(ed, t_list, U, V_list, mu, T=0.0, include_inter_fock=True,
                         include_anom_fock=True, allow_sc=True, params_init=None,
                         chi_init=None, max_iter=35, min_iter=4, mix=0.5, tol=1.5e-4, Nk_dmft=12):
    V1 = V_list[0] if len(V_list) > 0 else 0.0
    V2 = V_list[1] if len(V_list) > 1 else 0.0
    hop_terms = build_hop_terms(t_list)
    inter_map = build_inter_V_terms(V_list) if (include_inter_fock and any(abs(v) > 1e-12 for v in V_list)) else {}
    ks = np.linspace(-np.pi / 2, np.pi / 2, Nk_dmft, endpoint=False) + 0.5 * np.pi / Nk_dmft
    kx, ky = np.meshgrid(ks, ks, indexing="ij")
    kx_f, ky_f = kx.ravel(), ky.ravel()
    Hk_bare, _ = eval_Hk_vk_I(hop_terms, kx_f, ky_f, Ax=0.0)
    t_c = np.mean(Hk_bare, axis=0).real
    t_c_K = np.diag(U_K @ t_c @ U_K.T)
    Nk = len(kx_f)
    beta_use = (1.0 / T) if T > 1e-6 else 50.0
    iwn_all, w_quad, n_ex = build_matsubara_quadrature(beta_use, w_cut=6.5, n_gl=16, n_min=32)
    iwn = iwn_all[:n_ex]
    iwn_aug = np.append(iwn_all, 1000.0)
    Nw_all = len(iwn_all)
    w_all2 = iwn_all ** 2

    params = np.array([-1.5, 1.0, 1.5, 1.0, 0.2, 0.9, 0.25 if allow_sc else 0.0] if params_init is None else params_init, dtype=float)
    if not allow_sc:
        params[6] = 0.0
    S_fock = np.zeros((Nk, 8, 8), dtype=np.complex128)
    if chi_init is not None and len(inter_map) > 0:
        for (i, j), terms in inter_map.items():
            for Rx, Ry, dx, dy, V_val, s_idx in terms:
                phase_m = np.exp(-1j * (kx_f * Rx + ky_f * Ry))
                chi_0 = chi_init[s_idx]
                S_fock[:, i, j] += (-V_val * chi_0) * phase_m
                S_fock[:, 4 + j, 4 + i] += (+V_val * chi_0) * np.conj(phase_m)
    psi_guess = None
    I4 = np.eye(4); I8 = np.eye(8, dtype=np.complex128)
    H_nambu = np.zeros((Nk, 8, 8), dtype=np.complex128)
    H_nambu[:, :4, :4] = Hk_bare - mu * I4
    H_nambu[:, 4:, 4:] = -Hk_bare + mu * I4
    chi_avg = np.zeros(9); diff = 1.0; df_fock = 0.0; zero_sc_streak = 0

    for it in range(max_iter):
        if T > 1e-6:
            wc = 8e-4 if T >= 0.044 else (6e-4 if it < max_iter - 2 else 4e-4)
            G_K_aug, obs = ed.solve_impurity_finite_T(params, t_c, mu, U, V1, V2, iwn_aug, T=T, w_cut=wc)
        else:
            G_K_aug, obs = ed.solve_impurity_T0(params, t_c, mu, U, V1, V2, iwn_aug, v0_guess=psi_guess)
            psi_guess = obs["psi0"]
        S_K_aug = sigma_K_from_imp(G_K_aug, bath_hyb_K(params, iwn_aug), t_c_K, mu, iwn_aug)
        S_site_aug = sigma_K_to_site(S_K_aug)
        S_K = {k: v[:n_ex] for k, v in S_K_aug.items()}
        S_site_all = S_site_aug[:-1]
        S_inf = S_site_aug[-1].real.astype(np.complex128)

        n_fock_in = (6 if (it == 0 and params_init is not None) else 1) if len(inter_map) > 0 else 1
        for fi_it in range(n_fock_in):
            H_tot_lat = H_nambu + S_fock
            G_loc = np.zeros((n_ex, 8, 8), dtype=np.complex128)
            if len(inter_map) > 0:
                H_eff = H_tot_lat + S_inf[None, :, :]
                ev, evec = np.linalg.eigh(H_eff)
                # Exact spectral identity: combine analytic tail + (-sum_w w_q [G_inf + G_inf^H])
                w_spec = -0.5 * np.tanh(0.5 * beta_use * ev) + np.sum(
                    w_quad[:, None, None] * (2.0 * ev[None, :, :]) / (w_all2[:, None, None] + ev[None, :, :] ** 2), axis=0
                )
                G_k_sum = np.einsum("kai,ki,kbi->kab", evec, w_spec, evec.conj())

            Nw_loop = Nw_all if len(inter_map) > 0 else n_ex
            for s in range(0, Nw_loop, 24):
                e = min(Nw_loop, s + 24)
                ws = iwn_all[s:e]
                G_chunk = np.linalg.inv((1j * ws)[:, None, None, None] * I8 - H_tot_lat[None, :, :, :] - S_site_all[s:e, None, :, :])
                if s < n_ex:
                    e_loc = min(e, n_ex)
                    G_loc[s:e_loc] = np.mean(G_chunk[: e_loc - s], axis=1)
                if len(inter_map) > 0:
                    G_k_sum += np.einsum("w,wkab->kab", w_quad[s:e], G_chunk + np.conj(np.swapaxes(G_chunk, 2, 3)))

            if len(inter_map) > 0:
                S_fock_new, chi_avg = eval_inter_fock_from_G(inter_map, kx_f, ky_f, G_k_sum, include_anom=include_anom_fock)
                df_fock = float(np.max(np.abs(S_fock_new - S_fock)))
                S_fock = (1.0 - mix) * S_fock + mix * S_fock_new
                if df_fock < 5e-5:
                    break

        G11_K = np.einsum("ki,wij,lj->wkl", U_K, G_loc[:, :4, :4], U_K)
        G22_K = np.einsum("ki,wij,lj->wkl", U_K, G_loc[:, 4:, 4:], U_K)
        G12_K = np.einsum("ki,wij,lj->wkl", U_K, G_loc[:, :4, 4:], U_K)
        Gloc_K = {
            "0": G11_K[:, 0, 0], "M": G11_K[:, 3, 3],
            "X11": 0.5 * (G11_K[:, 1, 1] + G11_K[:, 2, 2]),
            "X22": 0.5 * (G22_K[:, 1, 1] + G22_K[:, 2, 2]),
            "X12": 0.5 * (G12_K[:, 1, 1] - G12_K[:, 2, 2]),
        }
        z = 1j * iwn
        det_l = Gloc_K["X11"] * Gloc_K["X22"] - Gloc_K["X12"] ** 2
        D_new = {
            "0": (z + mu - t_c_K[0] - S_K["0"]) - 1.0 / Gloc_K["0"],
            "M": (z + mu - t_c_K[3] - S_K["M"]) - 1.0 / Gloc_K["M"],
            "X11": (z + mu - t_c_K[1] - S_K["X11"]) - Gloc_K["X22"] / det_l,
            "X12": (-S_K["X12"]) + Gloc_K["X12"] / det_l,
        }
        p_fit = fit_bath_params(D_new, iwn, params, w_cut=3.0, allow_sc=allow_sc)
        for idx in (1, 3, 5):
            if p_fit[idx] * params[idx] < 0:
                p_fit[idx] *= -1
                if idx == 5: p_fit[6] *= -1
        diff = float(np.max(np.abs(p_fit - params)))
        params = (1.0 - mix) * params + mix * p_fit
        zero_sc_streak = (zero_sc_streak + 1) if abs(params[6]) < 2e-4 else 0
        if diff < tol and df_fock < 5e-4 and it >= min_iter:
            break
        if T > 1e-6 and zero_sc_streak >= 3 and diff < 2e-3 and it >= max(min_iter, 4):
            params[6] = 0.0
            break

    w0, w1 = iwn[0], iwn[1]
    slope_0 = (S_K["X11"][0].imag / w0 * w1 - S_K["X11"][1].imag / w1 * w0) / (w1 - w0)
    Z_an = float(1.0 / (1.0 - slope_0))
    Sig_an_0 = float((S_K["X12"][0].real * w1 ** 2 - S_K["X12"][1].real * w0 ** 2) / (w1 ** 2 - w0 ** 2))
    return {
        "params": params, "obs": obs, "S_K": S_K, "S_site_all": S_site_all, "S_inf": S_inf,
        "iwn_all": iwn_all, "w_quad": w_quad, "beta_use": beta_use, "T": T, "mu": mu, "diff": diff,
        "chi_avg": chi_avg, "t_c": t_c, "t_c_K": t_c_K, "hop_terms": hop_terms,
        "inter_map": inter_map, "U": U, "V_list": V_list, "include_inter_fock": len(inter_map) > 0,
        "include_anom_fock": include_anom_fock, "Z_an": Z_an, "Delta_sc": Z_an * abs(Sig_an_0),
    }


def compute_stiffness_fast(ed, res, beta_eval=100.0, w_cut=6.5, n_gl=16, Nk_x=80, Nk_y=20, Ax=0.01, compute_bubble=True):
    T = res["T"]; mu = res["mu"]
    beta_e = (1.0 / T) if T > 1e-6 else beta_eval
    reuse = (abs(beta_e - res["beta_use"]) < 1e-9 and abs(w_cut - 6.5) < 1e-9 and n_gl == 16)
    if reuse:
        iwn_all, w_quad = res["iwn_all"], res["w_quad"]
        S_site, S_inf = res["S_site_all"], res["S_inf"]
        Nw_e = len(iwn_all)
    else:
        iwn_all, w_quad, _ = build_matsubara_quadrature(beta_e, w_cut=w_cut, n_gl=n_gl, n_min=32)
        Nw_e = len(iwn_all); iwn_aug = np.append(iwn_all, 1000.0)
        V1 = res["V_list"][0] if len(res["V_list"]) > 0 else 0.0
        V2 = res["V_list"][1] if len(res["V_list"]) > 1 else 0.0
        if T > 1e-6:
            G_K_aug, _ = ed.solve_impurity_finite_T(res["params"], res["t_c"], mu, res["U"], V1, V2, iwn_aug, T=T, w_cut=3e-4)
        else:
            G_K_aug, _ = ed.solve_impurity_T0(res["params"], res["t_c"], mu, res["U"], V1, V2, iwn_aug, v0_guess=res["obs"]["psi0"])
        S_site_aug = sigma_K_to_site(sigma_K_from_imp(G_K_aug, bath_hyb_K(res["params"], iwn_aug), res["t_c_K"], mu, iwn_aug))
        S_site = S_site_aug[:-1]; S_inf = S_site_aug[-1].real.astype(np.complex128)
    w_all2 = iwn_all ** 2

    kx_1d = np.linspace(-np.pi / 2, np.pi / 2, Nk_x, endpoint=False) + 0.5 * np.pi / Nk_x
    ky_1d = np.linspace(-np.pi / 2, np.pi / 2, Nk_y, endpoint=False) + 0.5 * np.pi / Nk_y
    kx, ky = np.meshgrid(kx_1d, ky_1d, indexing="ij")
    kx_f, ky_f = kx.ravel(), ky.ravel(); Nk = len(kx_f)
    I4 = np.eye(4); I8 = np.eye(8, dtype=np.complex128)
    has_fock = res["include_inter_fock"] and len(res["inter_map"]) > 0

    def solve_at_A(A_val, mode="twist", S_fock_init=None, max_fock_iter=6):
        Hk_p, vk_p = eval_Hk_vk_I(res["hop_terms"], kx_f, ky_f, Ax=+A_val)
        Hk_m, vk_m = eval_Hk_vk_I(res["hop_terms"], kx_f, ky_f, Ax=-A_val)
        H_nambu = np.zeros((Nk, 8, 8), dtype=np.complex128)
        H_nambu[:, :4, :4] = Hk_p - mu * I4; H_nambu[:, 4:, 4:] = -Hk_m + mu * I4
        V_op = np.zeros((Nk, 8, 8), dtype=np.complex128)
        V_op[:, :4, :4] = vk_p; V_op[:, 4:, 4:] = vk_m
        if mode == "twist" and abs(A_val) > 0:
            v_diag = np.concatenate([np.exp(-1j * A_val * RHO[:, 0]), np.exp(+1j * A_val * RHO[:, 0])])
            V_mat = np.diag(v_diag)
            Sig_A = np.einsum("ab,wbc,cd->wad", V_mat, S_site, V_mat.conj().T)
            Sig_inf_A = V_mat @ S_inf @ V_mat.conj().T
        else:
            Sig_A, Sig_inf_A = S_site, S_inf
        S_fock_A = np.zeros((Nk, 8, 8), dtype=np.complex128) if S_fock_init is None else S_fock_init.copy()
        for fit in range(max_fock_iter if has_fock else 1):
            H_eff = H_nambu + S_fock_A + Sig_inf_A[None, :, :]
            ev, evec = np.linalg.eigh(H_eff)
            w_spec = -0.5 * np.tanh(0.5 * beta_e * ev) + np.sum(
                w_quad[:, None, None] * (2.0 * ev[None, :, :]) / (w_all2[:, None, None] + ev[None, :, :] ** 2), axis=0
            )
            G_k_sum = np.einsum("kai,ki,kbi->kab", evec, w_spec, evec.conj())
            H_tot_A = H_nambu + S_fock_A
            for s in range(0, Nw_e, 24):
                e = min(Nw_e, s + 24)
                G_chunk = np.linalg.inv((1j * iwn_all[s:e])[:, None, None, None] * I8 - H_tot_A[None, :, :, :] - Sig_A[s:e, None, :, :])
                G_k_sum += np.einsum("w,wkab->kab", w_quad[s:e], G_chunk + np.conj(np.swapaxes(G_chunk, 2, 3)))
            if has_fock:
                S_fock_new, _ = eval_inter_fock_from_G(res["inter_map"], kx_f, ky_f, G_k_sum, include_anom=res["include_anom_fock"])
                df = float(np.max(np.abs(S_fock_new - S_fock_A)))
                S_fock_A = 0.35 * S_fock_A + 0.65 * S_fock_new
                if df < 3e-6 and fit >= 1:
                    break
        return float(np.einsum("kab,kba->", V_op, G_k_sum).real / (4.0 * Nk)), G_k_sum, S_fock_A

    S_fock_guess = None
    if has_fock:
        S_fock_guess = np.zeros((Nk, 8, 8), dtype=np.complex128)
        for (i, j), terms in res["inter_map"].items():
            for Rx, Ry, dx, dy, V_val, s_idx in terms:
                phase_m = np.exp(-1j * (kx_f * Rx + ky_f * Ry))
                chi_0 = res["chi_avg"][s_idx]
                S_fock_guess[:, i, j] += (-V_val * chi_0) * phase_m
                S_fock_guess[:, 4 + j, 4 + i] += (+V_val * chi_0) * np.conj(phase_m)

    mfi_A = 6 if abs(res["params"][6]) > 1e-4 else 10
    _, G_sum_0, S_fock_0 = solve_at_A(0.0, mode="twist", S_fock_init=S_fock_guess, max_fock_iter=6)
    G_loc_0 = np.mean(G_sum_0, axis=0)
    n_latt = float(1.0 + 0.25 * (np.trace(G_loc_0[:4, :4]).real - np.trace(G_loc_0[4:, 4:]).real))
    F_intra = float(4.0 * np.sqrt(2.0) * abs(G_loc_0[0, 5].real))
    F_inter = float(4.0 * np.sqrt(2.0) * abs(np.mean(np.exp(-2j * kx_f) * G_sum_0[:, 1, 4]).real))
    J_tw, _, _ = solve_at_A(Ax, mode="twist", S_fock_init=S_fock_0, max_fock_iter=mfi_A)
    Ds_bu = np.nan
    if compute_bubble:
        J_bu, _, _ = solve_at_A(Ax, mode="bubble", S_fock_init=S_fock_0, max_fock_iter=mfi_A)
        Ds_bu = J_bu / Ax
    return {
        "p_lat": 1.0 - n_latt, "p_imp": 1.0 - res["obs"]["n"],
        "F_imp": float(4.0 * np.sqrt(2.0) * abs(res["obs"]["bond_x"])),
        "F_intra": F_intra, "F_inter": F_inter, "Ds_twist": J_tw / Ax, "Ds_bubble": Ds_bu,
        "S_site": S_site, "S_inf": S_inf, "iwn": iwn_all, "w_quad": w_quad, "beta_e": beta_e,
    }


def compute_c_axis_stiffness(res, obs_stiff, t_perp_list, geometry="infinite", Nk_xy=16, Nk_z=12, Az=0.01):
    if not t_perp_list or max(abs(x) for x in t_perp_list) < 1e-12:
        return 0.0
    mu = res["mu"]; beta_e = obs_stiff["beta_e"]
    iwn = obs_stiff["iwn"]; w_quad = obs_stiff["w_quad"]; Nw_e = len(iwn); w2 = iwn ** 2
    S_site = obs_stiff["S_site"]; S_inf = obs_stiff["S_inf"]
    ks = np.linspace(-np.pi / 2, np.pi / 2, Nk_xy, endpoint=False) + 0.5 * np.pi / Nk_xy
    kx, ky = np.meshgrid(ks, ks, indexing="ij")
    kx_f, ky_f = kx.ravel(), ky.ravel(); Nk = len(kx_f)
    Hk_bare, _ = eval_Hk_vk_I(res["hop_terms"], kx_f, ky_f, Ax=0.0)
    H_perp = eval_interlayer_Hk(t_perp_list, kx_f, ky_f)

    S_fock_xy = np.zeros((Nk, 8, 8), dtype=np.complex128)
    if res["include_inter_fock"] and len(res["inter_map"]) > 0:
        for (i, j), terms in res["inter_map"].items():
            for Rx, Ry, dx, dy, V_val, s_idx in terms:
                phase_m = np.exp(-1j * (kx_f * Rx + ky_f * Ry))
                chi_0 = res["chi_avg"][s_idx]
                S_fock_xy[:, i, j] += (-V_val * chi_0) * phase_m
                S_fock_xy[:, 4 + j, 4 + i] += (+V_val * chi_0) * np.conj(phase_m)

    I4 = np.eye(4)
    H_plane = np.zeros((Nk, 8, 8), dtype=np.complex128)
    H_plane[:, :4, :4] = Hk_bare - mu * I4; H_plane[:, 4:, 4:] = -Hk_bare + mu * I4
    H_plane += S_fock_xy

    if geometry == "infinite":
        I8 = np.eye(8, dtype=np.complex128)
        kzs = np.linspace(-np.pi, np.pi, Nk_z, endpoint=False) + np.pi / Nk_z
        J_tot = 0.0
        for kz in kzs:
            H_k = H_plane.copy()
            H_k[:, :4, :4] += 2.0 * np.cos(kz + Az) * H_perp
            H_k[:, 4:, 4:] -= 2.0 * np.cos(kz - Az) * H_perp
            V_z = np.zeros((Nk, 8, 8), dtype=np.complex128)
            V_z[:, :4, :4] = -2.0 * np.sin(kz + Az) * H_perp
            V_z[:, 4:, 4:] = -2.0 * np.sin(kz - Az) * H_perp
            H_eff = H_k + S_inf[None, :, :]
            ev, evec = np.linalg.eigh(H_eff)
            w_spec = -0.5 * np.tanh(0.5 * beta_e * ev) + np.sum(
                w_quad[:, None, None] * (2.0 * ev[None, :, :]) / (w2[:, None, None] + ev[None, :, :] ** 2), axis=0
            )
            G_sum = np.einsum("kai,ki,kbi->kab", evec, w_spec, evec.conj())
            for s in range(0, Nw_e, 24):
                e = min(Nw_e, s + 24)
                G_chunk = np.linalg.inv((1j * iwn[s:e])[:, None, None, None] * I8 - H_k[None, :, :, :] - S_site[s:e, None, :, :])
                G_sum += np.einsum("w,wkab->kab", w_quad[s:e], G_chunk + np.conj(np.swapaxes(G_chunk, 2, 3)))
            J_tot += float(np.einsum("kab,kba->", V_z, G_sum).real)
        return (J_tot / (4.0 * Nk * Nk_z)) / Az

    I16 = np.eye(16, dtype=np.complex128)
    H_bi = np.zeros((Nk, 16, 16), dtype=np.complex128)
    H_bi[:, :8, :8] = H_plane; H_bi[:, 8:, 8:] = H_plane
    ep, em = np.exp(+1j * Az), np.exp(-1j * Az)
    H_bi[:, :4, 8:12] = em * H_perp; H_bi[:, 8:12, :4] = ep * H_perp
    H_bi[:, 4:8, 12:16] = -ep * H_perp; H_bi[:, 12:16, 4:8] = -em * H_perp
    V_z = np.zeros((Nk, 16, 16), dtype=np.complex128)
    V_z[:, :4, 8:12] = (-1j * em) * H_perp; V_z[:, 8:12, :4] = (+1j * ep) * H_perp
    V_z[:, 4:8, 12:16] = (-1j * ep) * H_perp; V_z[:, 12:16, 4:8] = (+1j * em) * H_perp
    S_inf_bi = np.zeros((16, 16), dtype=np.complex128); S_inf_bi[:8, :8] = S_inf; S_inf_bi[8:, 8:] = S_inf
    S_site_bi = np.zeros((Nw_e, 16, 16), dtype=np.complex128); S_site_bi[:, :8, :8] = S_site; S_site_bi[:, 8:, 8:] = S_site
    H_eff = H_bi + S_inf_bi[None, :, :]
    ev, evec = np.linalg.eigh(H_eff)
    w_spec = -0.5 * np.tanh(0.5 * beta_e * ev) + np.sum(
        w_quad[:, None, None] * (2.0 * ev[None, :, :]) / (w2[:, None, None] + ev[None, :, :] ** 2), axis=0
    )
    G_sum = np.einsum("kai,ki,kbi->kab", evec, w_spec, evec.conj())
    for s in range(0, Nw_e, 24):
        e = min(Nw_e, s + 24)
        G_chunk = np.linalg.inv((1j * iwn[s:e])[:, None, None, None] * I16 - H_bi[None, :, :, :] - S_site_bi[s:e, None, :, :])
        G_sum += np.einsum("w,wkab->kab", w_quad[s:e], G_chunk + np.conj(np.swapaxes(G_chunk, 2, 3)))
    return float(np.einsum("kab,kba->", V_z, G_sum).real / (4.0 * Nk)) / Az


def benfatto_3d_rg_Tc(eta, mu_factor=1.0):
    r"""Integrate Benfatto-Castellani-Giamarchi PRL 98, 117008 (2007) Eqs. (10)-(13)."""
    mu = mu_factor * np.pi * np.log(2.0 * np.sqrt(2.0) * np.exp(0.5772156649))
    def is_ordered(T):
        J0 = 1.0 - 0.25 * T
        K0 = np.pi * J0 / T
        gu0 = 2.0 * np.pi * np.exp(-mu / T)
        gJc0 = np.pi * eta * J0 / T
        def rhs(l, y):
            K, gu, Ks, gJc = y
            if K < 0.05 or Ks < 1e-4 or gJc > 1.0:
                return [0.0, 0.0, 0.0, 0.0]
            return [2.0 * gJc * gJc - K * K * gu * gu, (2.0 - K) * gu,
                    -gu * gu * Ks * Ks, (2.0 - 1.0 / (4.0 * K) - Ks / (4.0 * K * K)) * gJc]
        def ev_3d(l, y): return y[3] - 0.5
        def ev_dis(l, y): return y[2] - 0.05
        ev_3d.terminal = True; ev_dis.terminal = True
        sol = solve_ivp(rhs, [0.0, 30.0], [K0, gu0, K0, gJc0], events=[ev_3d, ev_dis], rtol=1e-7, atol=1e-9)
        if eta == 0.0:
            return sol.y[2, -1] > 1.8
        return (len(sol.t_events[0]) > 0) and (sol.y[2, -1] > 0.1)
    lo, hi = 0.2, 2.0
    for _ in range(36):
        mid = 0.5 * (lo + hi)
        if is_ordered(mid): lo = mid
        else: hi = mid
    return 0.5 * (lo + hi)


def kosterlitz_rg_ratio(mu_v_over_J):
    def f(x):
        jsw = 1.0 - 0.25 * x
        u0 = np.pi * jsw / x
        if u0 <= 2.0001: return 1.0
        y0 = np.exp(-mu_v_over_J / x)
        return 2.0 * (np.pi ** 2) * (y0 ** 2) - (np.log(u0 / 2.0) + 2.0 / u0 - 1.0)
    return float(brentq(f, 0.05, 1.12))


def extract_Tc(Ts, Ds_arr, factor):
    diff = factor * Ds_arr - Ts
    if diff[0] <= 0: return 0.0
    idx = np.where(diff <= 0)[0]
    if len(idx) == 0: return float(Ts[-1])
    i1 = int(idx[0]); i0 = i1 - 1
    return float(Ts[i0] + (Ts[i1] - Ts[i0]) * diff[i0] / (diff[i0] - diff[i1]))


# ==============================================================================
# 5. Converged Bath Warm-Start Initial Guesses & Parallel Worker Functions
#    (Every point independently runs full ED-CDMFT + exact-tail quadrature +
#     Fock self-consistency and asserts strict fixed-point residual convergence!)
# ==============================================================================
WARM_NB4 = [-0.022622, 0.232846, 0.519952, 0.578148, 0.279343, 0.464086, 0.312727]
WARM_NB5 = [-0.269044, 0.514332, 0.143902, 0.3423, 0.478978, 0.602008, 0.264228, 0.480478, 0.283286]
WARM_T0 = {
    'Bi2201_d253|4.95': {'p': [0.038998, 0.308266, 0.379541, 0.788461, 0.223638, 0.641497, 0.150307], 'c': [0.139238, -0.014414, 0.044747, -0.029394, -0.008709, 0.013006, -0.017539, 0.007249, 0.009092]},
    'Bi2201|5.35': {'p': [0.040041, 0.310185, 0.426668, 0.800522, 0.33444, 0.727995, 0.111496], 'c': [0.139943, 0.001186, 0.03763, -0.027969, -0.014702, 0.012724, -0.015785, 0.005924, 0.012845]},
    'Bi2201|5.7': {'p': [0.044217, 0.316203, 0.42883, 0.789675, 0.312451, 0.702643, 0.176127], 'c': [0.136832, -0.006343, 0.039151, -0.028453, -0.011351, 0.011935, -0.01561, 0.007056, 0.010212]},
    'Bi2201|6.05': {'p': [0.01913, 0.298505, 0.485703, 0.771913, 0.325406, 0.676146, 0.237952], 'c': [0.131024, -0.010221, 0.036123, -0.027467, -0.008223, 0.008555, -0.013259, 0.007871, 0.007781]},
    'Bi2201|6.4': {'p': [0.005587, 0.245583, 0.557664, 0.737616, 0.331519, 0.632219, 0.29339], 'c': [0.121727, -0.013167, 0.030984, -0.025604, -0.00437, 0.004134, -0.010551, 0.008502, 0.005684]},
    'Bi2201|6.75': {'p': [0.015865, 0.240692, 0.576697, 0.666785, 0.338739, 0.571139, 0.347536], 'c': [0.111945, -0.015683, 0.027098, -0.023085, -0.001817, 0.001231, -0.00785, 0.00786, 0.003439]},
    'Bi2201|7.45': {'p': [-0.538003, 0.645405, 0.541025, 0.355583, 0.385176, 0.350191, 0.480819], 'c': [0.081996, -0.018863, 0.014115, -0.015453, 0.004463, -0.002038, -0.002801, 0.004125, 0.000273]},
    'Bi2212_NORM|6.45': {'p': [0.017928, 0.304642, 0.377847, 0.791844, 0.333789, 0.709172, 0.0], 'c': [0.123085, -0.003553, 0.034722, -0.018183, -0.015386, 0.01081, -0.009163, -0.000578, 0.008196]},
    'Bi2212_a095|6.05': {'p': [0.06022, 0.320079, 0.515289, 0.782237, 0.313785, 0.645645, 0.250141], 'c': [0.123847, -0.015613, 0.039821, -0.023141, -0.009289, 0.007163, -0.010961, 0.004933, 0.006451]},
    'Bi2212_a110|7.1': {'p': [0.02516, 0.301414, 0.478988, 0.686338, 0.297262, 0.577012, 0.28014], 'c': [0.112295, -0.016655, 0.033253, -0.019054, -0.0066, 0.002751, -0.007146, 0.004418, 0.004002]},
    'Bi2212|5.25': {'p': [0.023017, 0.290405, 0.441989, 0.833936, 0.381703, 0.73913, 0.009918], 'c': [0.1298, 0.002364, 0.037771, -0.019226, -0.015511, 0.011384, -0.010436, -0.000688, 0.007598]},
    'Bi2212|5.55': {'p': [0.022694, 0.301129, 0.397483, 0.809662, 0.338522, 0.722665, 0.063802], 'c': [0.13022, -0.004613, 0.041478, -0.021514, -0.014216, 0.013312, -0.012427, 0.001001, 0.008016]},
    'Bi2212|6.15': {'p': [0.044198, 0.291651, 0.478279, 0.788105, 0.293825, 0.650624, 0.216562], 'c': [0.124684, -0.01421, 0.039796, -0.022914, -0.009794, 0.008185, -0.0116, 0.004608, 0.006991]},
    'Bi2212|6.45': {'p': [0.039449, 0.309558, 0.51111, 0.741733, 0.314102, 0.616605, 0.269457], 'c': [0.118602, -0.016307, 0.036901, -0.021312, -0.008028, 0.004918, -0.009072, 0.004707, 0.005217]},
    'Bi2212|6.75': {'p': [0.008509, 0.284459, 0.51287, 0.656786, 0.314931, 0.5575, 0.307419], 'c': [0.11013, -0.017409, 0.032187, -0.019238, -0.005657, 0.001222, -0.006504, 0.004964, 0.003477]},
    'Bi2212|7.05': {'p': [-0.01701, 0.263456, 0.477347, 0.552325, 0.299583, 0.483488, 0.352419], 'c': [0.100509, -0.018491, 0.027525, -0.017215, -0.003574, -0.001461, -0.00446, 0.005033, 0.002178]},
    'Bi2212|7.65': {'p': [-0.060252, 0.344382, -0.242272, 0.371621, 0.294671, 0.309515, 0.447624], 'c': [0.080198, -0.018043, 0.019617, -0.012437, -0.0016, -0.003321, -0.001771, 0.003451, 0.000655]},
    'Bi2212|8.0': {'p': [-0.42137, 0.68036, -0.315433, 0.465869, 0.352719, 0.170556, 0.518534], 'c': [0.062266, -0.017702, 0.011144, -0.008283, 0.001558, -0.003172, -0.000371, 0.001508, 5.6e-05]},
    'CaCuO2_NORM|5.75': {'p': [-0.033158, 0.367927, 0.490466, 0.573538, 0.26991, 0.419649, 0.0], 'c': [0.121428, -0.010673, 0.033404, -0.020703, -0.006893, 0.000923, -0.006457, 0.004527, 0.002994]},
    'CaCuO2_V0|0.7': {'p': [0.013986, 0.262094, 0.435513, 0.739981, 0.31048, 0.620899, 0.099822], 'c': [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]},
    'CaCuO2_V0|1.0': {'p': [0.020894, 0.241087, 0.474501, 0.717013, 0.274531, 0.572023, 0.183621], 'c': [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]},
    'CaCuO2_V0|1.3': {'p': [0.016798, 0.26282, 0.490982, 0.66188, 0.28727, 0.532328, 0.246742], 'c': [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]},
    'CaCuO2_V0|1.6': {'p': [-0.028418, 0.246652, 0.482784, 0.578542, 0.281531, 0.476412, 0.291097], 'c': [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]},
    'CaCuO2_V0|1.9': {'p': [-0.058771, 0.302791, 0.480353, 0.431797, 0.302201, 0.382365, 0.375197], 'c': [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]},
    'CaCuO2_V0|2.2': {'p': [-0.442175, 0.602207, 0.437284, 0.277753, 0.35396, 0.298581, 0.441473], 'c': [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]},
    'CaCuO2_d0|6.35': {'p': [0.008334, 0.280523, 0.557944, 0.751975, 0.333486, 0.612717, 0.273438], 'c': [0.122144, -0.012161, 0.032487, -0.023867, -0.006464, 0.004222, -0.009491, 0.006876, 0.005229]},
    'CaCuO2|4.55': {'p': [0.01533, 0.300661, 0.430038, 0.810088, 0.368902, 0.72532, 0.042141], 'c': [0.140943, 0.011766, 0.036697, -0.025676, -0.022006, 0.01618, -0.012248, 0.001333, 0.0129]},
    'CaCuO2|4.9': {'p': [0.013957, 0.296024, 0.408314, 0.790084, 0.331385, 0.711327, 0.084733], 'c': [0.14123, 0.00526, 0.038886, -0.027271, -0.018603, 0.016186, -0.014539, 0.003454, 0.012529]},
    'CaCuO2|5.5': {'p': [0.039538, 0.309363, 0.450218, 0.786157, 0.259155, 0.64613, 0.189237], 'c': [0.137665, -0.007963, 0.041388, -0.028901, -0.011966, 0.013993, -0.015635, 0.006534, 0.009569]},
    'CaCuO2|5.75': {'p': [0.037703, 0.324237, 0.48502, 0.774587, 0.279319, 0.63561, 0.244115], 'c': [0.133992, -0.010595, 0.039602, -0.028262, -0.010254, 0.011974, -0.013768, 0.006923, 0.007649]},
    'CaCuO2|5.95': {'p': [0.015304, 0.311836, 0.527075, 0.758477, 0.308194, 0.628524, 0.275186], 'c': [0.129087, -0.011819, 0.036826, -0.026987, -0.008593, 0.009373, -0.011906, 0.006962, 0.006406]},
    'CaCuO2|6.15': {'p': [-0.003849, 0.280625, 0.562725, 0.732477, 0.319121, 0.60908, 0.299189], 'c': [0.122981, -0.013104, 0.033082, -0.025682, -0.006211, 0.006386, -0.010199, 0.007315, 0.00524]},
    'CaCuO2|6.35': {'p': [-0.016742, 0.255003, 0.57878, 0.696904, 0.320332, 0.578634, 0.329308], 'c': [0.116911, -0.014612, 0.02995, -0.024407, -0.004127, 0.00413, -0.008717, 0.007412, 0.004083]},
    'CaCuO2|6.55': {'p': [-0.015185, 0.251092, 0.607857, 0.622694, 0.330103, 0.519444, 0.379061], 'c': [0.109234, -0.015371, 0.026921, -0.022297, -0.00257, 0.002191, -0.007018, 0.006709, 0.002734]},
    'CaCuO2|6.8': {'p': [-0.055399, 0.347999, 0.59081, 0.53774, 0.337961, 0.456216, 0.415352], 'c': [0.09975, -0.01694, 0.022791, -0.019913, -0.000377, 0.000595, -0.005143, 0.00572, 0.001436]},
    'CaCuO2|7.05': {'p': [-0.477228, 0.666698, 0.576664, 0.426857, 0.369808, 0.380369, 0.462562], 'c': [0.086982, -0.018768, 0.016133, -0.016966, 0.00346, -0.000352, -0.003352, 0.004148, 0.000387]},
    'CaCuO2|7.35': {'p': [-0.586436, 0.70388, -0.275602, 0.330693, 0.406037, 0.300139, 0.490757], 'c': [0.076934, -0.018042, 0.012591, -0.013921, 0.003667, -0.001003, -0.002093, 0.002639, 8e-06]},
    'Hg1201|4.55': {'p': [0.019849, 0.328542, 0.430576, 0.770391, 0.342968, 0.683392, 0.10168], 'c': [0.149548, 0.017784, 0.032545, -0.031148, -0.024795, 0.014283, -0.013933, 0.006239, 0.018857]},
    'Hg1201|5.15': {'p': [0.018508, 0.31689, 0.380318, 0.738306, 0.312054, 0.674714, 0.165719], 'c': [0.146827, 0.004682, 0.037152, -0.032469, -0.017824, 0.014852, -0.015944, 0.008496, 0.013762]},
    'Hg1201|5.45': {'p': [0.011254, 0.31248, 0.401853, 0.727497, 0.309036, 0.668601, 0.200506], 'c': [0.144283, -0.000266, 0.036951, -0.032408, -0.014222, 0.012943, -0.015799, 0.009497, 0.011665]},
    'Hg1201|5.7': {'p': [-0.004193, 0.29259, 0.446192, 0.724808, 0.294433, 0.651292, 0.223787], 'c': [0.140938, -0.003609, 0.035131, -0.032088, -0.010948, 0.010464, -0.015219, 0.010533, 0.010516]},
    'Hg1201|6.2': {'p': [0.008654, 0.238644, 0.553759, 0.718164, 0.303782, 0.607867, 0.311093], 'c': [0.129993, -0.009311, 0.030947, -0.029904, -0.005937, 0.005936, -0.012266, 0.010821, 0.007097]},
    'Hg1201|6.5': {'p': [0.026192, 0.260446, 0.59388, 0.686301, 0.335728, 0.582484, 0.350222], 'c': [0.121666, -0.011786, 0.028068, -0.02746, -0.003793, 0.003407, -0.009797, 0.009802, 0.004794]},
    'Hg1201|6.8': {'p': [-0.13975, 0.446448, 0.626183, 0.600464, 0.344437, 0.500153, 0.400447], 'c': [0.108081, -0.014517, 0.022038, -0.023786, 0.000255, 0.000525, -0.007055, 0.008221, 0.002584]},
    'Hg1201|7.1': {'p': [-0.531091, 0.653457, 0.673221, 0.512768, 0.396564, 0.425954, 0.449784], 'c': [0.094825, -0.016348, 0.016478, -0.020017, 0.003096, -0.001002, -0.004681, 0.006088, 0.001001]},
    'Hubbard_2611|1.2': {'p': [0.002387, 0.271553, 0.398275, 0.659781, 0.291235, 0.615425, 0.199723], 'c': [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]},
    'Hubbard_2611|1.4': {'p': [0.002867, 0.246961, 0.441951, 0.626754, 0.294085, 0.584516, 0.247177], 'c': [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]},
    'Hubbard_2611|1.6': {'p': [0.011859, 0.252889, 0.452961, 0.575809, 0.30012, 0.544496, 0.289972], 'c': [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]},
    'Hubbard_2611|1.8': {'p': [-0.005489, 0.278661, 0.44324, 0.511071, 0.314091, 0.503748, 0.316038], 'c': [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]},
    'Hubbard_2611|2.0': {'p': [-0.044757, 0.290565, 0.42814, 0.376903, 0.314488, 0.412796, 0.376882], 'c': [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]},
    'Hubbard_2611|2.3': {'p': [-0.215594, 0.500294, 0.365484, 0.230554, 0.339856, 0.321757, 0.435481], 'c': [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]},
    'ax_08_10|5.8': {'p': [0.004092, 0.324347, 0.403523, 0.773223, 0.217407, 0.62154, 0.205755], 'c': [0.149501, -0.013866, 0.046325, -0.035325, -0.010186, 0.015392, -0.017489, 0.010472, 0.008091]},
    'ax_10_10|6.15': {'p': [-0.003822, 0.280664, 0.562687, 0.732549, 0.3191, 0.609153, 0.299167], 'c': [0.122989, -0.013103, 0.033086, -0.025684, -0.006214, 0.00639, -0.010202, 0.007315, 0.005242]},
    'ax_12_00|1.8': {'p': [-0.031171, 0.257785, 0.401648, 0.428271, 0.257158, 0.384777, 0.340833], 'c': [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]},
    'ax_12_06|4.6': {'p': [-0.017871, 0.262806, 0.442647, 0.484795, 0.263041, 0.427124, 0.35303], 'c': [0.099774, -0.01531, 0.024187, -0.017963, -0.00202, 0.001502, -0.005385, 0.005074, 0.001859]},
    'ax_12_10|6.6': {'p': [-0.016822, 0.269435, 0.466088, 0.495326, 0.277138, 0.441793, 0.38209], 'c': [0.099882, -0.014957, 0.023668, -0.018333, -0.001711, 0.001049, -0.005193, 0.005285, 0.001695]},
    'ax_12_12|7.35': {'p': [0.000248, 0.274048, 0.524524, 0.59058, 0.288898, 0.506756, 0.355161], 'c': [0.108313, -0.013429, 0.026682, -0.020356, -0.00335, 0.002548, -0.006684, 0.005772, 0.002716]},
}
WARM_FT = {
    'Bi2201|5.35|0.015': {'p': [0.014448, 0.269869, 0.397369, 0.786162, 0.364521, 0.737725, 0.147609], 'c': [0.138419, -0.000341, 0.038533, -0.027828, -0.014969, 0.013682, -0.014828, 0.005442, 0.010427]},
    'Bi2201|5.35|0.025': {'p': [0.01951, 0.324549, 0.334343, 0.757889, 0.335599, 0.725548, 0.062764], 'c': [0.139431, 0.001804, 0.037223, -0.026742, -0.014851, 0.013095, -0.014581, 0.004581, 0.010903]},
    'Bi2201|6.05|0.015': {'p': [0.228265, 0.39787, 0.52568, 0.789721, 0.302018, 0.678229, 0.234025], 'c': [0.131956, -0.010146, 0.035137, -0.028663, -0.007372, 0.007708, -0.014313, 0.009368, 0.00961]},
    'Bi2201|6.05|0.025': {'p': [0.014214, 0.282044, 0.47318, 0.763501, 0.295349, 0.666728, 0.216062], 'c': [0.130795, -0.009954, 0.03471, -0.027742, -0.007507, 0.007539, -0.013604, 0.008664, 0.008918]},
    'Bi2201|6.05|0.035': {'p': [0.027934, 0.359335, 0.183471, 0.598221, 0.215186, 0.635462, 0.090942], 'c': [0.136153, -0.009682, 0.036253, -0.028396, -0.008244, 0.009515, -0.014482, 0.008451, 0.009731]},
    'Bi2201|6.4|0.015': {'p': [0.186668, 0.38361, 0.557645, 0.757318, 0.328182, 0.641741, 0.298532], 'c': [0.123671, -0.013725, 0.032233, -0.026463, -0.004757, 0.004924, -0.011171, 0.008798, 0.005989]},
    'Bi2201|6.4|0.025': {'p': [0.037586, 0.281206, 0.534516, 0.739566, 0.319377, 0.630077, 0.291176], 'c': [0.122564, -0.013451, 0.031681, -0.025882, -0.004696, 0.004567, -0.010811, 0.00851, 0.005755]},
    'Bi2201|6.4|0.035': {'p': [0.026033, 0.335886, 0.44626, 0.718587, 0.277857, 0.619911, 0.251105], 'c': [0.123849, -0.01364, 0.032063, -0.026053, -0.004801, 0.004925, -0.011033, 0.008507, 0.006037]},
    'Bi2201|6.4|0.045': {'p': [0.030602, 0.405632, 0.173069, 0.600142, 0.148745, 0.585873, 0.044083], 'c': [0.131424, -0.014329, 0.034481, -0.027119, -0.005117, 0.00689, -0.012756, 0.008633, 0.007387]},
    'Bi2201|6.75|0.015': {'p': [0.044341, 0.287445, 0.583812, 0.669916, 0.353306, 0.576623, 0.347241], 'c': [0.112494, -0.015551, 0.027732, -0.022968, -0.002402, 0.001438, -0.007709, 0.00757, 0.00324]},
    'Bi2201|6.75|0.025': {'p': [0.017919, 0.307991, 0.555537, 0.66882, 0.341852, 0.576481, 0.337998], 'c': [0.112612, -0.015645, 0.027662, -0.022994, -0.002346, 0.001465, -0.007729, 0.007591, 0.003281]},
    'Bi2201|6.75|0.035': {'p': [-3e-05, 0.350619, 0.503039, 0.664089, 0.317844, 0.573873, 0.318776], 'c': [0.11285, -0.015812, 0.027521, -0.023044, -0.002222, 0.001505, -0.007766, 0.007633, 0.003364]},
    'Bi2201|6.75|0.045': {'p': [-0.011825, 0.39114, 0.368142, 0.620911, 0.262615, 0.557449, 0.278552], 'c': [0.11345, -0.015942, 0.027409, -0.023057, -0.002123, 0.001562, -0.007824, 0.007639, 0.003511]},
    'Bi2201|6.75|0.056': {'p': [0.002239, 0.436331, 0.192541, 0.592392, 0.151032, 0.556973, 0.117592], 'c': [0.118622, -0.015569, 0.028436, -0.023454, -0.002754, 0.002561, -0.008661, 0.007535, 0.004413]},
    'Bi2201|7.45|0.015': {'p': [-0.539014, 0.646304, 0.554449, 0.354217, 0.387079, 0.34994, 0.481687], 'c': [0.081953, -0.01887, 0.014089, -0.015448, 0.004488, -0.002032, -0.002798, 0.004116, 0.000267]},
    'Bi2201|7.45|0.025': {'p': [-0.532944, 0.6441, 0.517591, 0.354526, 0.38213, 0.349644, 0.479387], 'c': [0.081973, -0.018856, 0.014102, -0.015443, 0.004468, -0.002031, -0.002801, 0.004117, 0.000272]},
    'Bi2201|7.45|0.035': {'p': [-0.434298, 0.608606, -0.038212, 0.233085, 0.351439, 0.363836, 0.459197], 'c': [0.083938, -0.018889, 0.01481, -0.016108, 0.004261, -0.002026, -0.003141, 0.004544, 0.000461]},
    'Bi2212|5.55|0.015': {'p': [0.038802, 0.285965, 0.438367, 0.826369, 0.333707, 0.713236, 0.111726], 'c': [0.130598, -0.006121, 0.042266, -0.022697, -0.013923, 0.012947, -0.013379, 0.0022, 0.009055]},
    'Bi2212|5.55|0.025': {'p': [0.030434, 0.325372, 0.374507, 0.792039, 0.316567, 0.709793, 0.000237], 'c': [0.131576, -0.004061, 0.040194, -0.02111, -0.013182, 0.012286, -0.012176, 0.001096, 0.007843]},
    'Bi2212|6.15|0.015': {'p': [0.019309, 0.30842, 0.474898, 0.786788, 0.312641, 0.658237, 0.221243], 'c': [0.125028, -0.014537, 0.041447, -0.022338, -0.010343, 0.00931, -0.011282, 0.003495, 0.006117]},
    'Bi2212|6.15|0.025': {'p': [0.024531, 0.345177, 0.405109, 0.76643, 0.279023, 0.653387, 0.17753], 'c': [0.125942, -0.014644, 0.041395, -0.02256, -0.0101, 0.009557, -0.011686, 0.003667, 0.006607]},
    'Bi2212|6.15|0.035': {'p': [0.029014, 0.379495, 0.21692, 0.662636, 0.165893, 0.593959, 0.000379], 'c': [0.130207, -0.01666, 0.042796, -0.023085, -0.00881, 0.010589, -0.012888, 0.003782, 0.006955]},
    'Bi2212|6.45|0.015': {'p': [0.000855, 0.249336, 0.532394, 0.726801, 0.327848, 0.610397, 0.27054], 'c': [0.11687, -0.01574, 0.035511, -0.020781, -0.00742, 0.003997, -0.008483, 0.004801, 0.004595]},
    'Bi2212|6.45|0.025': {'p': [-0.005261, 0.31591, 0.478205, 0.72864, 0.301127, 0.612474, 0.245233], 'c': [0.117998, -0.016201, 0.035916, -0.021074, -0.007449, 0.004431, -0.008808, 0.00486, 0.004964]},
    'Bi2212|6.45|0.035': {'p': [0.00452, 0.369731, 0.343901, 0.691888, 0.235848, 0.594349, 0.18451], 'c': [0.120272, -0.01668, 0.036776, -0.021382, -0.007564, 0.00539, -0.009374, 0.004732, 0.005409]},
    'Bi2212|6.45|0.045': {'p': [0.023276, 0.416606, 0.196455, 0.640891, 0.153234, 0.580127, 0.002053], 'c': [0.125432, -0.017623, 0.038537, -0.021848, -0.007503, 0.007183, -0.010539, 0.004386, 0.005872]},
    'Bi2212|6.75|0.015': {'p': [0.008723, 0.210285, 0.532277, 0.646479, 0.312799, 0.547988, 0.322502], 'c': [0.109352, -0.017222, 0.031544, -0.019345, -0.005265, 0.00093, -0.006558, 0.00531, 0.003422]},
    'Bi2212|6.75|0.025': {'p': [-0.005099, 0.284705, 0.495758, 0.651794, 0.299784, 0.551441, 0.304819], 'c': [0.109682, -0.01756, 0.031544, -0.019366, -0.005236, 0.000932, -0.006533, 0.005304, 0.003481]},
    'Bi2212|6.75|0.035': {'p': [-0.010291, 0.347314, 0.42935, 0.646932, 0.272234, 0.549851, 0.275464], 'c': [0.110215, -0.017831, 0.03165, -0.019354, -0.00529, 0.001047, -0.006537, 0.00522, 0.003583]},
    'Bi2212|6.75|0.045': {'p': [-0.007054, 0.404856, 0.223264, 0.569767, 0.187455, 0.526327, 0.190117], 'c': [0.112243, -0.018024, 0.03207, -0.019169, -0.005507, 0.001501, -0.006656, 0.004822, 0.003844]},
    'Bi2212|7.05|0.015': {'p': [0.033178, 0.231329, 0.497386, 0.5437, 0.310072, 0.479826, 0.368127], 'c': [0.100708, -0.01823, 0.027935, -0.017267, -0.003873, -0.001265, -0.004536, 0.00496, 0.002161]},
    'Bi2212|7.05|0.025': {'p': [6.8e-05, 0.28688, 0.465826, 0.547068, 0.300273, 0.481088, 0.356482], 'c': [0.100736, -0.018414, 0.027827, -0.017199, -0.003849, -0.001332, -0.004459, 0.004926, 0.002142]},
    'Bi2212|7.05|0.035': {'p': [-0.017744, 0.353597, 0.402691, 0.543428, 0.277082, 0.479197, 0.334055], 'c': [0.100792, -0.018651, 0.027666, -0.017085, -0.003812, -0.001418, -0.004351, 0.004861, 0.002132]},
    'Bi2212|7.05|0.045': {'p': [-0.032952, 0.409572, 0.167915, 0.442167, 0.217497, 0.462708, 0.286601], 'c': [0.101179, -0.018711, 0.027504, -0.016847, -0.00386, -0.001519, -0.004255, 0.004682, 0.002208]},
    'Bi2212|8.0|0.015': {'p': [-0.42191, 0.68132, -0.318055, 0.466719, 0.35422, 0.170659, 0.519115], 'c': [0.06221, -0.017715, 0.011096, -0.008278, 0.001601, -0.003166, -0.000369, 0.0015, 5.6e-05]},
    'Bi2212|8.0|0.025': {'p': [-0.418947, 0.679011, -0.311971, 0.464729, 0.350801, 0.169299, 0.517531], 'c': [0.062233, -0.017666, 0.01116, -0.008257, 0.001513, -0.003175, -0.000366, 0.0015, 5.8e-05]},
    'CaCuO2_V0|0.7|0.015': {'p': [0.09198, 0.318925, 0.494278, 0.771836, 0.325976, 0.624513, 0.152288], 'c': [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]},
    'CaCuO2_V0|0.7|0.025': {'p': [0.026328, 0.281464, 0.404316, 0.722849, 0.293554, 0.607187, 0.00481], 'c': [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]},
    'CaCuO2_V0|1.3|0.015': {'p': [-0.017872, 0.221034, 0.515523, 0.654817, 0.293265, 0.528838, 0.249656], 'c': [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]},
    'CaCuO2_V0|1.3|0.025': {'p': [-0.014719, 0.274861, 0.459806, 0.650219, 0.265709, 0.525539, 0.22575], 'c': [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]},
    'CaCuO2_V0|1.3|0.035': {'p': [-0.001483, 0.322566, 0.290398, 0.591799, 0.180883, 0.491052, 0.147785], 'c': [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]},
    'CaCuO2_V0|1.6|0.015': {'p': [0.00289, 0.184606, 0.519032, 0.567742, 0.297672, 0.468313, 0.314872], 'c': [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]},
    'CaCuO2_V0|1.6|0.025': {'p': [-0.013095, 0.255744, 0.479229, 0.569747, 0.282146, 0.469369, 0.298959], 'c': [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]},
    'CaCuO2_V0|1.6|0.035': {'p': [-0.025719, 0.31344, 0.401265, 0.557463, 0.247015, 0.462005, 0.270414], 'c': [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]},
    'CaCuO2_V0|1.6|0.045': {'p': [-0.027992, 0.359478, 0.186889, 0.478467, 0.15272, 0.435709, 0.185886], 'c': [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]},
    'CaCuO2_V0|2.2|0.015': {'p': [-0.442709, 0.603269, 0.45323, 0.276745, 0.355854, 0.298437, 0.442419], 'c': [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]},
    'CaCuO2_V0|2.2|0.025': {'p': [-0.437858, 0.600628, 0.407752, 0.275736, 0.35047, 0.297801, 0.440003], 'c': [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]},
    'CaCuO2_V0|2.2|0.035': {'p': [-0.306333, 0.537229, -0.053041, 0.231129, 0.304405, 0.303802, 0.410337], 'c': [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]},
    'CaCuO2|4.9|0.015': {'p': [0.020336, 0.279111, 0.442945, 0.817439, 0.330471, 0.703894, 0.129901], 'c': [0.140585, 0.00245, 0.041485, -0.02778, -0.018058, 0.017518, -0.015404, 0.003547, 0.011167]},
    'CaCuO2|4.9|0.025': {'p': [0.022296, 0.343494, 0.435592, 0.814606, 0.292297, 0.68588, 0.000297], 'c': [0.142352, 0.005464, 0.039889, -0.02653, -0.018125, 0.017071, -0.014856, 0.00245, 0.011684]},
    'CaCuO2|5.5|0.015': {'p': [-0.002665, 0.295471, 0.465184, 0.781316, 0.319579, 0.67292, 0.211042], 'c': [0.136351, -0.007093, 0.041078, -0.027953, -0.012895, 0.014134, -0.014101, 0.005521, 0.008601]},
    'CaCuO2|5.5|0.025': {'p': [0.0084, 0.341616, 0.382656, 0.747805, 0.282977, 0.661917, 0.168069], 'c': [0.137707, -0.006981, 0.040717, -0.028401, -0.012724, 0.014365, -0.014364, 0.00597, 0.009132]},
    'CaCuO2|5.5|0.035': {'p': [0.017321, 0.381313, 0.181789, 0.617751, 0.169421, 0.589494, 0.000273], 'c': [0.141363, -0.009205, 0.041634, -0.029182, -0.011195, 0.014829, -0.01522, 0.006642, 0.009304]},
    'CaCuO2|6.15|0.015': {'p': [0.160944, 0.332956, 0.579963, 0.746335, 0.310113, 0.610036, 0.309364], 'c': [0.123444, -0.013459, 0.033044, -0.026387, -0.00594, 0.00641, -0.010701, 0.007957, 0.00556]},
    'CaCuO2|6.15|0.025': {'p': [-0.00321, 0.274365, 0.550203, 0.729671, 0.299235, 0.599482, 0.299594], 'c': [0.122756, -0.013285, 0.032705, -0.025905, -0.005929, 0.00619, -0.010413, 0.007672, 0.005377]},
    'CaCuO2|6.15|0.035': {'p': [-0.003145, 0.342576, 0.452594, 0.708015, 0.251622, 0.585807, 0.256523], 'c': [0.124362, -0.013669, 0.033311, -0.026122, -0.006015, 0.006656, -0.010665, 0.007663, 0.00562]},
    'CaCuO2|6.15|0.045': {'p': [0.006988, 0.414367, 0.178007, 0.590148, 0.130265, 0.556528, 0.061525], 'c': [0.131023, -0.0145, 0.035685, -0.026903, -0.006286, 0.008449, -0.012053, 0.00761, 0.006553]},
    'CaCuO2|6.55|0.015': {'p': [0.029841, 0.264736, 0.602575, 0.648292, 0.345366, 0.542166, 0.367815], 'c': [0.110788, -0.015604, 0.027903, -0.022585, -0.003231, 0.002599, -0.007028, 0.006606, 0.002673]},
    'CaCuO2|6.55|0.025': {'p': [0.002856, 0.308909, 0.571981, 0.649679, 0.333914, 0.543621, 0.357559], 'c': [0.111043, -0.015759, 0.027874, -0.022641, -0.003187, 0.002644, -0.007047, 0.006634, 0.002712]},
    'CaCuO2|6.55|0.035': {'p': [-0.020398, 0.363799, 0.519079, 0.645946, 0.309582, 0.540752, 0.338865], 'c': [0.111283, -0.015962, 0.027733, -0.022672, -0.003056, 0.002675, -0.007058, 0.006662, 0.002769]},
    'CaCuO2|6.55|0.045': {'p': [-0.038522, 0.411005, 0.388604, 0.606352, 0.256258, 0.524341, 0.302304], 'c': [0.111662, -0.016122, 0.027556, -0.022617, -0.002921, 0.002678, -0.007053, 0.006639, 0.002858]},
    'CaCuO2|6.55|0.056': {'p': [-0.032391, 0.451086, 0.196667, 0.559424, 0.150948, 0.518846, 0.185954], 'c': [0.115298, -0.015861, 0.028277, -0.022771, -0.003401, 0.003322, -0.007532, 0.006489, 0.003455]},
    'CaCuO2|6.8|0.015': {'p': [-0.129217, 0.472427, 0.576415, 0.539525, 0.328492, 0.452979, 0.406962], 'c': [0.099052, -0.017615, 0.021804, -0.019839, 0.00054, 0.000502, -0.005006, 0.005681, 0.001358]},
    'CaCuO2|6.8|0.025': {'p': [-0.14212, 0.472346, 0.548391, 0.542115, 0.323041, 0.456064, 0.400163], 'c': [0.099141, -0.017658, 0.021803, -0.019843, 0.000521, 0.000506, -0.004997, 0.005678, 0.001363]},
    'CaCuO2|6.8|0.035': {'p': [-0.149743, 0.477232, 0.498602, 0.540701, 0.30876, 0.456753, 0.387875], 'c': [0.099226, -0.017704, 0.021774, -0.01981, 0.000494, 0.000495, -0.004971, 0.005656, 0.001368]},
    'CaCuO2|6.8|0.045': {'p': [-0.151874, 0.485486, 0.347114, 0.495246, 0.272877, 0.448337, 0.363645], 'c': [0.099323, -0.017693, 0.021741, -0.019685, 0.000386, 0.000417, -0.0049, 0.005591, 0.001379]},
    'CaCuO2|7.05|0.015': {'p': [-0.477694, 0.668026, 0.587924, 0.425831, 0.371586, 0.379846, 0.463661], 'c': [0.086926, -0.018791, 0.016095, -0.016962, 0.003505, -0.000344, -0.003348, 0.004135, 0.000383]},
    'CaCuO2|7.05|0.025': {'p': [-0.472485, 0.665376, 0.556699, 0.424842, 0.366268, 0.379396, 0.460879], 'c': [0.086937, -0.018761, 0.016116, -0.016946, 0.003464, -0.000345, -0.003349, 0.00413, 0.00039]},
    'CaCuO2|7.05|0.035': {'p': [-0.462476, 0.660306, 0.503756, 0.421877, 0.356628, 0.378668, 0.455599], 'c': [0.087004, -0.01869, 0.016189, -0.016917, 0.003355, -0.000352, -0.00335, 0.004123, 0.000402]},
    'CaCuO2|7.35|0.015': {'p': [-0.587744, 0.704595, -0.280614, 0.331637, 0.407766, 0.299852, 0.491445], 'c': [0.076902, -0.01804, 0.012576, -0.013912, 0.003674, -0.001002, -0.00209, 0.002633, 5e-06]},
    'CaCuO2|7.35|0.025': {'p': [-0.583469, 0.702649, -0.266505, 0.328294, 0.403205, 0.299624, 0.489532], 'c': [0.076909, -0.018035, 0.012582, -0.013911, 0.003665, -0.001002, -0.002092, 0.002635, 8e-06]},
    'Hg1201|4.55|0.015': {'p': [-0.00473, 0.26334, 0.315538, 0.698767, 0.354692, 0.69517, 0.112088], 'c': [0.148931, 0.018841, 0.030528, -0.0313, -0.025641, 0.013943, -0.012626, 0.006239, 0.017437]},
    'Hg1201|4.55|0.025': {'p': [0.001607, 0.333559, 0.29772, 0.68909, 0.328788, 0.674756, 0.0054], 'c': [0.149053, 0.019508, 0.029778, -0.029624, -0.024271, 0.012558, -0.011933, 0.005108, 0.016792]},
    'Hg1201|5.7|0.015': {'p': [0.156741, 0.415042, 0.470504, 0.742076, 0.253539, 0.618103, 0.241894], 'c': [0.143297, -0.005872, 0.036952, -0.03333, -0.009937, 0.010693, -0.016542, 0.011714, 0.011849]},
    'Hg1201|5.7|0.025': {'p': [0.039752, 0.320947, 0.415486, 0.714642, 0.227951, 0.600913, 0.2077], 'c': [0.142566, -0.005106, 0.035994, -0.032828, -0.010185, 0.010488, -0.016076, 0.011414, 0.011709]},
    'Hg1201|5.7|0.035': {'p': [0.032128, 0.392645, 0.138071, 0.532106, 0.118251, 0.534935, 0.001905], 'c': [0.146553, -0.008136, 0.038036, -0.033329, -0.008654, 0.011149, -0.016763, 0.011711, 0.011198]},
    'Hg1201|6.2|0.015': {'p': [0.141708, 0.386658, 0.538173, 0.727987, 0.309385, 0.615767, 0.311352], 'c': [0.131933, -0.01016, 0.032825, -0.030375, -0.006582, 0.006879, -0.012548, 0.010659, 0.006932]},
    'Hg1201|6.2|0.025': {'p': [0.044204, 0.313278, 0.519606, 0.716078, 0.302296, 0.608848, 0.304715], 'c': [0.130968, -0.009786, 0.0323, -0.029928, -0.006596, 0.00657, -0.012294, 0.010423, 0.006852]},
    'Hg1201|6.2|0.035': {'p': [0.024894, 0.36246, 0.418432, 0.682855, 0.251775, 0.587888, 0.264075], 'c': [0.132047, -0.010149, 0.032592, -0.030049, -0.006483, 0.006775, -0.012443, 0.010499, 0.006988]},
    'Hg1201|6.2|0.045': {'p': [0.017879, 0.431814, 0.15837, 0.562358, 0.118419, 0.547553, 0.057709], 'c': [0.13802, -0.011274, 0.034519, -0.030885, -0.006208, 0.007995, -0.013728, 0.010895, 0.007821]},
    'Hg1201|6.5|0.015': {'p': [0.02597, 0.301906, 0.596354, 0.687282, 0.349679, 0.586538, 0.348044], 'c': [0.122091, -0.01165, 0.028766, -0.027219, -0.004415, 0.003644, -0.009592, 0.009377, 0.004459]},
    'Hg1201|6.5|0.025': {'p': [0.009497, 0.332854, 0.563453, 0.684706, 0.333995, 0.585645, 0.337631], 'c': [0.122474, -0.011799, 0.028728, -0.02738, -0.004306, 0.003753, -0.009694, 0.009496, 0.004563]},
    'Hg1201|6.5|0.035': {'p': [-0.005228, 0.373459, 0.501065, 0.673086, 0.303529, 0.578829, 0.317148], 'c': [0.122951, -0.011986, 0.028635, -0.027536, -0.004134, 0.003858, -0.009807, 0.009632, 0.0047]},
    'Hg1201|6.5|0.045': {'p': [-0.013269, 0.41483, 0.308284, 0.594174, 0.227414, 0.549269, 0.265445], 'c': [0.124207, -0.01223, 0.028741, -0.027697, -0.003983, 0.004014, -0.009989, 0.009768, 0.004902]},
    'Hg1201|6.5|0.056': {'p': [0.000763, 0.468685, 0.173855, 0.58926, 0.123734, 0.5678, 0.051518], 'c': [0.132026, -0.012145, 0.031027, -0.029143, -0.004792, 0.005871, -0.011647, 0.010342, 0.006249]},
    'Hg1201|6.8|0.015': {'p': [-0.217227, 0.521882, 0.618948, 0.598292, 0.333799, 0.493413, 0.402122], 'c': [0.107559, -0.015104, 0.021234, -0.023908, 0.001144, 0.000525, -0.007086, 0.008354, 0.002574]},
    'Hg1201|6.8|0.025': {'p': [-0.205266, 0.507006, 0.598145, 0.596281, 0.33147, 0.495048, 0.394741], 'c': [0.107703, -0.014857, 0.021507, -0.02377, 0.000759, 0.000498, -0.007018, 0.00824, 0.002555]},
    'Hg1201|6.8|0.035': {'p': [-0.167556, 0.472171, 0.554683, 0.598309, 0.319929, 0.500019, 0.379765], 'c': [0.108215, -0.014717, 0.021802, -0.023811, 0.000437, 0.000558, -0.007025, 0.008233, 0.002594]},
    'Hg1201|6.8|0.045': {'p': [-0.136371, 0.456687, 0.44658, 0.577217, 0.287042, 0.498099, 0.352742], 'c': [0.108947, -0.014622, 0.022086, -0.023876, 0.000122, 0.000625, -0.007044, 0.00825, 0.002667]},
    'Hg1201|6.8|0.056': {'p': [-0.085552, 0.457129, 0.198402, 0.500006, 0.199018, 0.492062, 0.278779], 'c': [0.11226, -0.014085, 0.023247, -0.02423, -0.00096, 0.000966, -0.007348, 0.008364, 0.003082]},
    'Hg1201|7.1|0.015': {'p': [-0.532317, 0.655046, 0.682463, 0.511366, 0.398499, 0.424859, 0.451073], 'c': [0.094742, -0.016373, 0.016439, -0.019998, 0.003134, -0.001003, -0.004667, 0.006067, 0.000993]},
    'Hg1201|7.1|0.025': {'p': [-0.524772, 0.652349, 0.657052, 0.510544, 0.393189, 0.424839, 0.448351], 'c': [0.09477, -0.016348, 0.016454, -0.019996, 0.003106, -0.000998, -0.004675, 0.006069, 0.001005]},
    'Hg1201|7.1|0.035': {'p': [-0.512974, 0.648119, 0.625268, 0.511941, 0.385039, 0.425444, 0.44394], 'c': [0.094852, -0.016297, 0.016497, -0.02, 0.003043, -0.000986, -0.004692, 0.006076, 0.001026]},
    'Hg1201|7.1|0.045': {'p': [-0.486516, 0.637341, 0.540658, 0.496739, 0.365038, 0.421063, 0.434086], 'c': [0.094816, -0.016206, 0.016517, -0.019936, 0.002945, -0.001013, -0.004683, 0.006055, 0.001044]},
}

_ED_W = None
def _get_ed():
    global _ED_W
    if _ED_W is None:
        _ED_W = FastFiniteTED16(finite_T_support=True)
    return _ED_W


def _worker_T0_one(job):
    """Independently verify full T=0 ED-CDMFT fixed point + stiffness + c-axis response."""
    tag, t_norm, U_n, V_n, tp_n, geom, t1_eV, d_nm, mu, inc_f, inc_a, allow_sc, do_bu = job
    ed = _get_ed()
    w = WARM_T0.get(f"{tag}|{round(mu, 3)}")
    p_init = w["p"] if w is not None else None
    c_init = w["c"] if w is not None else None
    r = solve_extended_cdmft(ed, t_norm, U_n, V_n, mu=mu, T=0.0,
                             include_inter_fock=inc_f, include_anom_fock=inc_a,
                             allow_sc=allow_sc, params_init=p_init, chi_init=c_init,
                             max_iter=20, min_iter=0 if p_init is not None else 4,
                             mix=0.55, tol=2.5e-4, Nk_dmft=12)
    st = compute_stiffness_fast(ed, r, beta_eval=80.0, w_cut=6.5, n_gl=16, Nk_x=48, Nk_y=12, compute_bubble=do_bu)
    Ds_z = 0.0
    if geom in ("infinite", "bilayer") and len(tp_n) > 0 and max(abs(x) for x in tp_n) > 1e-12:
        Ds_z = compute_c_axis_stiffness(r, st, tp_n, geometry=geom, Nk_xy=12, Nk_z=16 if geom == "infinite" else 12, Az=0.01)
    C_m = C_CONV_EV_NM * t1_eV / d_nm
    return {
        "tag": tag, "mu": mu, "diff": r["diff"], "p_imp": st["p_imp"], "p_lat": st["p_lat"],
        "docc": r["obs"]["docc"], "E_U": U_n * t1_eV * r["obs"]["docc"],
        "F_imp": st["F_imp"], "F_in": st["F_intra"], "F_out": st["F_inter"],
        "Z_an": r["Z_an"], "Dsc_meV": r["Delta_sc"] * t1_eV * 1000.0,
        "Ds_tw": st["Ds_twist"], "Ds_bu": st["Ds_bubble"], "Ds_z": Ds_z,
        "eta": (Ds_z / st["Ds_twist"]) if st["Ds_twist"] > 1e-5 else 0.0,
        "lam_inv2": C_m * st["Ds_twist"],
        "D_drude": bare_drude_at_p(t_norm, max(0.0, st["p_lat"])),
        "S_inf_01": float(st["S_inf"][0, 1].real), "S_inf_05": float(st["S_inf"][0, 5].real),
        "params": [float(x) for x in r["params"]],
    }


def _worker_finiteT_one(job):
    """Independently verify one (tag, mu, T) Boltzmann-Lehmann finite-T ED-CDMFT fixed point."""
    tag, t_norm, U_n, V_n, tp_n, geom, mu, T, inc_f, p_init, c_init = job
    ed = _get_ed()
    r = solve_extended_cdmft(ed, t_norm, U_n, V_n, mu=mu, T=T,
                             include_inter_fock=inc_f, include_anom_fock=inc_f,
                             params_init=p_init, chi_init=c_init,
                             max_iter=6 if p_init is not None else 18,
                             min_iter=0 if p_init is not None else 4,
                             mix=0.65, tol=4.5e-4, Nk_dmft=10)
    is_norm = (abs(r["params"][6]) < 5e-4 and abs(r["Delta_sc"]) < 5e-4)
    st = compute_stiffness_fast(ed, r, w_cut=6.5, n_gl=16,
                                Nk_x=36 if is_norm else 48, Nk_y=10 if is_norm else 12,
                                compute_bubble=False)
    Ds_z = 0.0
    if (not is_norm) and geom in ("infinite", "bilayer") and len(tp_n) > 0 and max(abs(x) for x in tp_n) > 1e-12:
        Ds_z = compute_c_axis_stiffness(r, st, tp_n, geometry=geom, Nk_xy=12, Nk_z=12, Az=0.01)
    return {
        "tag": tag, "mu": mu, "T": T, "diff": r["diff"], "p_lat": st["p_lat"],
        "F_in": st["F_intra"], "Ds_tw": st["Ds_twist"], "Ds_z": Ds_z,
        "eta": (Ds_z / st["Ds_twist"]) if st["Ds_twist"] > 1e-5 else 0.0,
    }


def make_T0_jobs(tag, mat_key, mus, alpha=1.0, xi=1.0, inc_f=True, inc_a=True, allow_sc=True, do_bu=True):
    m = AB_INITIO[mat_key]
    t1 = abs(m["t"][0])
    t_n = [x / t1 for x in m["t"]]
    U_n = alpha * m["U"] / t1
    V_n = [xi * x / t1 for x in m["V"]] if xi > 1e-12 else []
    tp_n = [x / t1 for x in m["t_perp"]]
    geom = "infinite" if np.isinf(m["N_l"]) else ("bilayer" if m["N_l"] == 2 else "single")
    return [(tag, t_n, U_n, V_n, tp_n, geom, t1, m["d_nm"], mu,
             inc_f and (xi > 1e-12), inc_a and (xi > 1e-12), allow_sc, do_bu) for mu in mus]


def _worker_xy_mc(job):
    """Vectorized checkerboard Metropolis + over-relaxation classical XY MC."""
    kind = job[0]
    if kind == "2d":
        _, n_l, eta, L, T, n_th, n_m, seed = job
        rng = np.random.default_rng(seed)
        th = rng.uniform(-np.pi, np.pi, size=(n_l, L, L))
        z, x, y = np.indices((n_l, L, L))
        m0 = ((z + x + y) & 1) == 0; m1 = ~m0
        beta = 1.0 / T; step = min(np.pi, 1.8 * np.sqrt(T))
        def lfield(a):
            c = np.cos(a); s = np.sin(a)
            hx = np.roll(c, 1, 1) + np.roll(c, -1, 1) + np.roll(c, 1, 2) + np.roll(c, -1, 2)
            hy = np.roll(s, 1, 1) + np.roll(s, -1, 1) + np.roll(s, 1, 2) + np.roll(s, -1, 2)
            if n_l == 2 and eta > 0:
                hx[0] += eta * c[1]; hy[0] += eta * s[1]
                hx[1] += eta * c[0]; hy[1] += eta * s[0]
            return hx, hy
        def swp():
            for mk in (m0, m1):
                hx, hy = lfield(th)
                e0 = -(hx[mk] * np.cos(th[mk]) + hy[mk] * np.sin(th[mk]))
                tn = th[mk] + rng.uniform(-step, step, size=e0.shape)
                e1 = -(hx[mk] * np.cos(tn) + hy[mk] * np.sin(tn))
                acc = (e1 <= e0) | (rng.random(size=e0.shape) < np.exp(-beta * (e1 - e0)))
                v = th[mk]; v[acc] = tn[acc]; th[mk] = v
            for _ in range(3):
                for mk in (m0, m1):
                    hx, hy = lfield(th)
                    th[mk] = 2.0 * np.arctan2(hy[mk], hx[mk]) - th[mk]
        for _ in range(n_th): swp()
        cs = 0.0; s2 = 0.0
        for _ in range(n_m):
            swp()
            dx = th - np.roll(th, -1, 1); dy = th - np.roll(th, -1, 2)
            cs += 0.5 * (np.sum(np.cos(dx)) + np.sum(np.cos(dy)))
            s2 += 0.5 * (np.sum(np.sin(dx)) ** 2 + np.sum(np.sin(dy)) ** 2)
        return ("2d", n_l, eta, L, T, float((cs / n_m - beta * (s2 / n_m)) / (L * L)))
    else:
        _, eta, L, Lz, T, n_th, n_m, seed = job
        rng = np.random.default_rng(seed)
        th = rng.uniform(-np.pi, np.pi, size=(Lz, L, L))
        z, x, y = np.indices((Lz, L, L))
        m0 = ((z + x + y) & 1) == 0; m1 = ~m0
        beta = 1.0 / T; step = min(np.pi, 1.8 * np.sqrt(T))
        def lfield3(a):
            c = np.cos(a); s = np.sin(a)
            hx = np.roll(c, 1, 1) + np.roll(c, -1, 1) + np.roll(c, 1, 2) + np.roll(c, -1, 2) + eta * (np.roll(c, 1, 0) + np.roll(c, -1, 0))
            hy = np.roll(s, 1, 1) + np.roll(s, -1, 1) + np.roll(s, 1, 2) + np.roll(s, -1, 2) + eta * (np.roll(s, 1, 0) + np.roll(s, -1, 0))
            return hx, hy
        def swp3():
            for mk in (m0, m1):
                hx, hy = lfield3(th)
                e0 = -(hx[mk] * np.cos(th[mk]) + hy[mk] * np.sin(th[mk]))
                tn = th[mk] + rng.uniform(-step, step, size=e0.shape)
                e1 = -(hx[mk] * np.cos(tn) + hy[mk] * np.sin(tn))
                acc = (e1 <= e0) | (rng.random(size=e0.shape) < np.exp(-beta * (e1 - e0)))
                v = th[mk]; v[acc] = tn[acc]; th[mk] = v
            for _ in range(3):
                for mk in (m0, m1):
                    hx, hy = lfield3(th)
                    th[mk] = 2.0 * np.arctan2(hy[mk], hx[mk]) - th[mk]
        for _ in range(n_th): swp3()
        m2s = 0.0; m4s = 0.0
        for _ in range(n_m):
            swp3()
            mx = np.mean(np.cos(th)); my = np.mean(np.sin(th))
            m2 = mx * mx + my * my; m2s += m2; m4s += m2 * m2
        binder = 1.0 - (m4s / n_m) / (2.0 * (m2s / n_m) ** 2 + 1e-18)
        return ("3d", eta, L, Lz, T, float(binder))


# ==============================================================================
# 6. Main Verification Suite
# ==============================================================================
def main():
    t_start = time.time()
    n_workers = detect_workers(cap=10)
    print(f"PC-004272 Verification Suite (workers={n_workers}, numpy={np.__version__})\n", flush=True)

    # --------------------------------------------------------------------------
    # SECTION 1: Exactness, Quadrature Convergence, and Layered-XY RG Checks
    # --------------------------------------------------------------------------
    print("=" * 78)
    print("SECTION 1: EXACTNESS, QUADRATURE, AND LAYERED-XY RG CHECKS")
    print("=" * 78)
    ed0 = FastFiniteTED16(finite_T_support=False)
    # 1a. Non-interacting U=0, V=0 exactness check
    t_test = [-1.0, 0.3, -0.2]
    hop_test = build_hop_terms(t_test)
    ks16 = np.linspace(-np.pi / 2, np.pi / 2, 16, endpoint=False) + 0.5 * np.pi / 16
    kx16, ky16 = np.meshgrid(ks16, ks16, indexing="ij")
    Hk16, _ = eval_Hk_vk_I(hop_test, kx16.ravel(), ky16.ravel())
    tc16 = np.mean(Hk16, axis=0).real; tcK16 = np.diag(U_K @ tc16 @ U_K.T)
    iw_u0 = np.pi * (2 * np.arange(30) + 1) / 40.0
    p_u0 = np.array([-1.2, 0.8, 1.3, 0.9, 0.1, 0.7, 0.0])
    G_u0, _ = ed0.solve_impurity_T0(p_u0, tc16, -0.5, 0.0, 0.0, 0.0, iw_u0)
    S_u0 = sigma_K_from_imp(G_u0, bath_hyb_K(p_u0, iw_u0), tcK16, -0.5, iw_u0)
    max_sig_u0 = max(float(np.max(np.abs(v))) for v in S_u0.values())
    print(f"  [1a] U=0, V=0 exactness: max |Sigma(iwn)| = {max_sig_u0:.3e}")
    assert max_sig_u0 < 1e-9, f"U=0 check failed: {max_sig_u0}"

    # 1b. Benfatto-Castellani-Giamarchi (cond-mat/0609287 Eqs. 10-13) + Kosterlitz RG
    r_bcg_2d = benfatto_3d_rg_Tc(0.0, 1.0)
    r_bcg_ca = benfatto_3d_rg_Tc(0.0064, 1.0)
    r_krg_xy = kosterlitz_rg_ratio(np.pi ** 2 / 4.0)
    r_krg_low = kosterlitz_rg_ratio(1.0)
    print(f"  [1b] Layered 3D-XY RG (0609287): T_KT/J(eta=0)={r_bcg_2d:.4f}, T_c/J(eta=0.0064)={r_bcg_ca:.4f} (boost={r_bcg_ca/r_bcg_2d:.3f}x)")
    print(f"       1-loop Kosterlitz RG: mu_v=(pi^2/4)J -> {r_krg_xy:.4f} (exact 2D XY MC=0.8929); mu_v=1.0*J -> {r_krg_low:.4f}")
    assert 1.05 < r_bcg_2d < 1.13 and 1.25 < r_bcg_ca / r_bcg_2d < 1.40

    # 1c. Bath-size convergence benchmark (Nb=4 vs Nb=5 with 2nd K=(0,0) pole) on CaCuO2 (intra V1, V2)
    m_ca = AB_INITIO["CaCuO2"]; t1_ca = abs(m_ca["t"][0])
    t_ca = [x / t1_ca for x in m_ca["t"]]; U_ca = m_ca["U"] / t1_ca; V_ca = [x / t1_ca for x in m_ca["V"]]
    r4_b = solve_extended_cdmft(ed0, t_ca, U_ca, V_ca[:2], mu=6.00, T=0.0, include_inter_fock=False,
                                params_init=WARM_NB4, min_iter=1, max_iter=20, tol=2e-4)
    st4_b = compute_stiffness_fast(ed0, r4_b, beta_eval=100.0, w_cut=6.5, n_gl=16, Nk_x=64, Nk_y=16, compute_bubble=False)
    st4_w12 = compute_stiffness_fast(ed0, r4_b, beta_eval=100.0, w_cut=12.0, n_gl=24, Nk_x=64, Nk_y=16, compute_bubble=False)
    quad_err_p = abs(st4_b["p_lat"] - st4_w12["p_lat"])
    quad_err_d = abs(st4_b["Ds_twist"] - st4_w12["Ds_twist"])
    print(f"  [1c] Matsubara GL-tail check (w_cut=6.5 vs 12.0): |dp_lat|={quad_err_p:.2e}, |dDs|={quad_err_d:.2e}")
    assert quad_err_p < 5e-4 and quad_err_d < 5e-4

    # Nb=5 check at exact same point (mu=6.00, CaCuO2 intra V1,V2)
    ed5 = FastED18Nb5()
    hop_ca = build_hop_terms(t_ca)
    Hk_ca, _ = eval_Hk_vk_I(hop_ca, kx16.ravel(), ky16.ravel())
    tc_ca = np.mean(Hk_ca, axis=0).real; tcK_ca = np.diag(U_K @ tc_ca @ U_K.T)
    iwn5, wq5, nex5 = build_matsubara_quadrature(50.0, w_cut=6.5, n_gl=16, n_min=32)
    iw5 = iwn5[:nex5]
    p9 = np.array(WARM_NB5, dtype=float)
    I4 = np.eye(4); I8 = np.eye(8, dtype=np.complex128)
    Hn_ca = np.zeros((len(kx16.ravel()), 8, 8), dtype=np.complex128)
    Hn_ca[:, :4, :4] = Hk_ca - 6.00 * I4; Hn_ca[:, 4:, 4:] = -Hk_ca + 6.00 * I4
    def hyb5(q9, ws):
        z = 1j * ws
        return {"0": (q9[1]**2)/(z-q9[0]) + (q9[3]**2)/(z-q9[2]), "M": (q9[5]**2)/(z-q9[4]),
                "X11": (q9[7]**2)/(z-q9[6]) + (q9[8]**2)/(z+q9[6]),
                "X22": (q9[8]**2)/(z-q9[6]) + (q9[7]**2)/(z+q9[6]),
                "X12": (q9[7]*q9[8])*(1.0/(z-q9[6]) - 1.0/(z+q9[6]))}
    pg5 = None
    for it in range(16):
        G5, obs5 = ed5.solve_impurity(p9, tc_ca, 6.00, U_ca, V_ca[0], V_ca[1], iw5, v0_guess=pg5)
        pg5 = obs5["psi0"]
        S5K = sigma_K_from_imp(G5, hyb5(p9, iw5), tcK_ca, 6.00, iw5)
        S5s = sigma_K_to_site(S5K)
        Gl5 = np.zeros((nex5, 8, 8), dtype=np.complex128)
        for s in range(0, nex5, 24):
            e = min(nex5, s + 24)
            Gl5[s:e] = np.mean(np.linalg.inv((1j * iw5[s:e])[:, None, None, None] * I8 - Hn_ca[None, :, :, :] - S5s[s:e, None, :, :]), axis=1)
        G11K = np.einsum("ki,wij,lj->wkl", U_K, Gl5[:, :4, :4], U_K)
        G22K = np.einsum("ki,wij,lj->wkl", U_K, Gl5[:, 4:, 4:], U_K)
        G12K = np.einsum("ki,wij,lj->wkl", U_K, Gl5[:, :4, 4:], U_K)
        GK5 = {"0": G11K[:, 0, 0], "M": G11K[:, 3, 3], "X11": 0.5*(G11K[:,1,1]+G11K[:,2,2]),
               "X22": 0.5*(G22K[:,1,1]+G22K[:,2,2]), "X12": 0.5*(G12K[:,1,1]-G12K[:,2,2])}
        z5 = 1j * iw5; det5 = GK5["X11"]*GK5["X22"] - GK5["X12"]**2
        Dt5 = {"0": (z5+6.0-tcK_ca[0]-S5K["0"])-1.0/GK5["0"], "M": (z5+6.0-tcK_ca[3]-S5K["M"])-1.0/GK5["M"],
               "X11": (z5+6.0-tcK_ca[1]-S5K["X11"])-GK5["X22"]/det5, "X12": -S5K["X12"]+GK5["X12"]/det5}
        mk = iw5 <= 3.0; iwf = iw5[mk]; wt = 1.0 / np.sqrt(iwf + 0.1)
        q0 = least_squares(lambda x: np.concatenate([wt*((x[1]**2)/(1j*iwf-x[0])+(x[3]**2)/(1j*iwf-x[2])-Dt5["0"][mk]).real, wt*((x[1]**2)/(1j*iwf-x[0])+(x[3]**2)/(1j*iwf-x[2])-Dt5["0"][mk]).imag]), p9[0:4], method="lm").x
        qM = least_squares(lambda x: np.concatenate([wt*((x[1]**2)/(1j*iwf-x[0])-Dt5["M"][mk]).real, wt*((x[1]**2)/(1j*iwf-x[0])-Dt5["M"][mk]).imag]), p9[4:6], method="lm").x
        qX = least_squares(lambda x: np.concatenate([wt*((x[1]**2)/(1j*iwf-x[0])+(x[2]**2)/(1j*iwf+x[0])-Dt5["X11"][mk]).real, wt*((x[1]**2)/(1j*iwf-x[0])+(x[2]**2)/(1j*iwf+x[0])-Dt5["X11"][mk]).imag, wt*((x[1]*x[2])*(1.0/(1j*iwf-x[0])-1.0/(1j*iwf+x[0]))-Dt5["X12"][mk]).real]), p9[6:9], method="lm").x
        pf5 = np.concatenate([q0, qM, qX])
        for idx in (1, 3, 5, 7):
            if pf5[idx] * p9[idx] < 0:
                pf5[idx] *= -1
                if idx == 7: pf5[8] *= -1
        d5 = float(np.max(np.abs(pf5 - p9)))
        p9 = 0.5 * p9 + 0.5 * pf5
        if d5 < 2.5e-4 and it >= 1:
            break
    assert d5 < 5e-4, f"Nb=5 fixed-point residual {d5}"
    iwn_e5, wq_e5, _ = build_matsubara_quadrature(100.0, w_cut=6.5, n_gl=16, n_min=32)
    G5e, obs5e = ed5.solve_impurity(p9, tc_ca, 6.00, U_ca, V_ca[0], V_ca[1], np.append(iwn_e5, 1000.0), v0_guess=pg5)
    S5_aug = sigma_K_to_site(sigma_K_from_imp(G5e, hyb5(p9, np.append(iwn_e5, 1000.0)), tcK_ca, 6.00, np.append(iwn_e5, 1000.0)))
    S5_e, S5_inf = S5_aug[:-1], S5_aug[-1].real.astype(np.complex128)
    # Eval F_in and Ds_twist for Nb=5
    kx80 = np.linspace(-np.pi/2, np.pi/2, 80, endpoint=False) + 0.5*np.pi/80
    ky20 = np.linspace(-np.pi/2, np.pi/2, 20, endpoint=False) + 0.5*np.pi/20
    kxg, kyg = np.meshgrid(kx80, ky20, indexing="ij"); kxf, kyf = kxg.ravel(), kyg.ravel(); Nk5 = len(kxf)
    def eval_nb5_A(Av):
        Hkp, vkp = eval_Hk_vk_I(hop_ca, kxf, kyf, Ax=+Av); Hkm, vkm = eval_Hk_vk_I(hop_ca, kxf, kyf, Ax=-Av)
        Hn = np.zeros((Nk5, 8, 8), dtype=np.complex128); Hn[:,:4,:4] = Hkp - 6.0*I4; Hn[:,4:,4:] = -Hkm + 6.0*I4
        Vop = np.zeros((Nk5, 8, 8), dtype=np.complex128); Vop[:,:4,:4] = vkp; Vop[:,4:,4:] = vkm
        if abs(Av) > 0:
            Vm = np.diag(np.concatenate([np.exp(-1j*Av*RHO[:,0]), np.exp(+1j*Av*RHO[:,0])]))
            SA = np.einsum("ab,wbc,cd->wad", Vm, S5_e, Vm.conj().T); SiA = Vm @ S5_inf @ Vm.conj().T
        else:
            SA, SiA = S5_e, S5_inf
        He = Hn + SiA[None,:,:]; ev, evec = np.linalg.eigh(He)
        Gs = np.einsum("kai,ki,kbi->kab", evec, -0.5*np.tanh(50.0*ev), evec.conj())
        for s in range(0, len(iwn_e5), 20):
            e = min(len(iwn_e5), s + 20)
            Gi = (1j*iwn_e5[s:e])[:,None,None,None]*I8 - He[None,:,:,:]
            dG = np.linalg.inv(Gi - (SA[s:e]-SiA[None,:,:])[:,None,:,:]) - np.linalg.inv(Gi)
            Gs += np.einsum("w,wkab->kab", wq_e5[s:e], dG + np.conj(np.swapaxes(dG, 2, 3)))
        return float(np.einsum("kab,kba->", Vop, Gs).real / (4.0*Nk5)), np.mean(Gs, axis=0)
    _, Gl5_0 = eval_nb5_A(0.0); J5_a, _ = eval_nb5_A(0.01)
    p_lat5 = 1.0 - float(1.0 + 0.25*(np.trace(Gl5_0[:4,:4]).real - np.trace(Gl5_0[4:,4:]).real))
    F_in5 = float(4.0*np.sqrt(2.0)*abs(Gl5_0[0, 5].real)); Ds5 = J5_a / 0.01
    print(f"  [1d] Bath convergence CaCuO2 (mu=6.00, intra V1,V2):")
    print(f"       Nb=4: p_imp={st4_b['p_imp']:.4f}, p_lat={st4_b['p_lat']:.4f} | F_in={st4_b['F_intra']:.4f}, Ds={st4_b['Ds_twist']:.4f}")
    print(f"       Nb=5: p_imp={1-obs5e['n']:.4f}, p_lat={p_lat5:.4f} | F_in={F_in5:.4f}, Ds={Ds5:.4f} "
          f"(dF={abs(F_in5-st4_b['F_intra'])/st4_b['F_intra']*100:.1f}%, dDs={abs(Ds5-st4_b['Ds_twist'])/st4_b['Ds_twist']*100:.1f}%)")
    assert abs(F_in5 - st4_b["F_intra"]) / st4_b["F_intra"] < 0.04
    assert abs(Ds5 - st4_b["Ds_twist"]) / st4_b["Ds_twist"] < 0.08

    # --------------------------------------------------------------------------
    # SECTION 2 & 3: All 57 Parallel T = 0 Production Jobs + 24 Parallel XY MC Jobs
    # --------------------------------------------------------------------------
    t0_jobs = (
        make_T0_jobs("CaCuO2", "CaCuO2", [6.35, 6.55, 6.80, 7.05, 7.35, 6.15, 5.95, 5.75, 5.50, 4.90, 4.55])
        + make_T0_jobs("CaCuO2_NORM", "CaCuO2", [5.75], allow_sc=False, do_bu=False)
        + make_T0_jobs("Hg1201", "Hg1201", [6.20, 6.50, 6.80, 7.10, 5.70, 5.45, 5.15, 4.55])
        + make_T0_jobs("CaCuO2_d0", "CaCuO2_d0", [6.35], do_bu=False)
        + make_T0_jobs("Bi2201_d253", "Bi2201_d253", [4.95], do_bu=False)
        + make_T0_jobs("Bi2212", "Bi2212", [6.75, 7.05, 7.65, 8.00, 6.45, 6.15, 5.55, 5.25])
        + make_T0_jobs("Bi2212_NORM", "Bi2212", [6.45], allow_sc=False, do_bu=False)
        + make_T0_jobs("Bi2212_a095", "Bi2212", [6.05], alpha=0.95, xi=0.95, do_bu=False)
        + make_T0_jobs("Bi2212_a110", "Bi2212", [7.10], alpha=1.10, xi=1.10, do_bu=False)
        + make_T0_jobs("Bi2201", "Bi2201", [6.40, 6.75, 7.45, 6.05, 5.70, 5.35])
        + make_T0_jobs("CaCuO2_V0", "CaCuO2", [1.60, 1.90, 2.20, 1.30, 1.00, 0.70], xi=0.0, inc_f=False, inc_a=False)
        + [("Hubbard_2611", [-1.0, 0.3, -0.2], 8.0, [], [], "single", 0.38, 0.7664, mu, False, False, True, True)
           for mu in [1.80, 2.00, 2.30, 1.60, 1.40, 1.20]]
        + sum([make_T0_jobs(tag_ax, "CaCuO2", [mu], alpha=a, xi=x, do_bu=False) for tag_ax, a, x, mu in [
            ("ax_08_10", 0.8, 1.0, 5.80), ("ax_10_10", 1.0, 1.0, 6.15), ("ax_12_10", 1.2, 1.0, 6.60),
            ("ax_12_00", 1.2, 0.0, 1.80), ("ax_12_06", 1.2, 0.6, 4.60), ("ax_12_12", 1.2, 1.2, 7.35),
        ]], [])
    )

    # Classical XY Monte Carlo jobs for direct r_XY = T_c / J_par verification (all 24 parallelized)
    xy_jobs = []
    for L in (12, 24):
        for T in (0.86, 0.92, 0.98):
            xy_jobs.append(("2d", 1, 0.0, L, T, 400, 900, 100 + L))
        for T in (1.06, 1.16, 1.28):
            xy_jobs.append(("2d", 2, 0.037, L, T, 400, 900, 200 + L))
    for L, Lz in ((10, 10), (14, 14)):
        for T in (2.12, 2.20, 2.28):
            xy_jobs.append(("3d", 1.0, L, Lz, T, 450, 900, 300 + L))
    for L, Lz in ((12, 4), (24, 8)):
        for T in (1.02, 1.08, 1.14):
            xy_jobs.append(("3d", 0.006, L, Lz, T, 750, 1400, 400 + L))

    t1_mark = time.time()
    pool = ProcessPoolExecutor(max_workers=n_workers)
    try:
        xy_res = list(pool.map(_worker_xy_mc, xy_jobs))
        t_xy_s = time.time() - t1_mark
        g2d = defaultdict(list); g3d = defaultdict(list)
        for item in xy_res:
            if item[0] == "2d": g2d[(item[1], item[2], item[3])].append((item[4], item[5]))
            else: g3d[(item[1], item[2], item[3])].append((item[4], item[5]))
        def _bkt_extrap(n_l, eta):
            tcs = {}
            for L in (12, 24):
                pts = sorted(g2d[(n_l, eta, L)])
                Ts = np.array([p[0] for p in pts]); Us = np.array([p[1] for p in pts])
                diff = Us - (2.0 / np.pi) * Ts
                idxs = np.where(diff <= 0)[0]
                assert len(idxs) > 0 and idxs[0] > 0, f"BKT crossing not bracketed: {diff}"
                i1 = int(idxs[0]); i0 = i1 - 1
                tcs[L] = Ts[i0] + (Ts[i1] - Ts[i0]) * diff[i0] / (diff[i0] - diff[i1])
            inv1 = 1.0 / (np.log(12) ** 2); inv2 = 1.0 / (np.log(24) ** 2)
            return float(tcs[24] - (tcs[12] - tcs[24]) * inv2 / (inv1 - inv2))
        def _binder_cross(eta, s1, s2):
            p1 = sorted(g3d[(eta, *s1)]); p2 = sorted(g3d[(eta, *s2)])
            Ts = np.array([x[0] for x in p1])
            diff = np.array([x[1] for x in p2]) - np.array([x[1] for x in p1])
            idxs = np.where(diff <= 0)[0]
            assert len(idxs) > 0 and idxs[0] > 0, f"Binder crossing not bracketed: {diff}"
            i1 = int(idxs[0]); i0 = i1 - 1
            return float(Ts[i0] + (Ts[i1] - Ts[i0]) * diff[i0] / (diff[i0] - diff[i1]))
        mc_2d = _bkt_extrap(1, 0.0)
        mc_bi = _bkt_extrap(2, 0.037)
        mc_3d_iso = _binder_cross(1.0, (10, 10), (14, 14))
        mc_3d_ca = _binder_cross(0.006, (12, 4), (24, 8))
        print(f"  [1e] Classical XY MC ({t_xy_s:.1f}s): 2D XY={mc_2d:.4f} (exact 0.8929), "
              f"Bi2212 bilayer(eta=0.037)={mc_bi:.4f} (+{(mc_bi/0.8929-1)*100:.1f}%), "
              f"CaCuO2 3D-XY(eta=0.006)={mc_3d_ca:.4f} (+{(mc_3d_ca/0.8929-1)*100:.1f}%), "
              f"iso 3D-XY={mc_3d_iso:.4f} (exact 2.2018)", flush=True)
        assert 0.85 < mc_2d < 0.95 and 0.98 < mc_bi < 1.10 and 1.02 < mc_3d_ca < 1.16 and 2.10 < mc_3d_iso < 2.28

        t0_mark = time.time()
        t0_results = list(pool.map(_worker_T0_one, t0_jobs))
    except Exception:
        pool.shutdown(wait=False)
        raise
    by_tag = defaultdict(list)
    for r in t0_results:
        by_tag[r["tag"]].append(r)
    t0_map = {(r["tag"], round(r["mu"], 3)): r for r in t0_results}
    max_t0_res = max(r["diff"] for r in t0_results)
    print(f"\nCompleted {len(t0_results)} T=0 calculations in {time.time() - t0_mark:.1f}s (max fixed-point residual={max_t0_res:.2e}).", flush=True)
    assert max_t0_res < 3.0e-4, f"T=0 fixed-point residual too large: {max_t0_res}"

    # Normal-state gauge check assertions
    ca_n = by_tag["CaCuO2_NORM"][0]; bi_n = by_tag["Bi2212_NORM"][0]
    print(f"  [1f] Normal-state gauge invariance: CaCuO2 Ds_par={ca_n['Ds_tw']:.5f}, Ds_perp={ca_n['Ds_z']:.2e} | "
          f"Bi2212 Ds_par={bi_n['Ds_tw']:.5f}, Ds_perp={bi_n['Ds_z']:.2e}")
    assert abs(ca_n["Ds_tw"]) < 5e-3 and abs(ca_n["Ds_z"]) < 5e-6
    assert abs(bi_n["Ds_tw"]) < 5e-3 and abs(bi_n["Ds_z"]) < 1e-6

    # SECTION 2 printouts
    print("\n" + "=" * 78)
    print("SECTION 2: PUBLISHED BENCHMARKS (arXiv:2611.39040 & arXiv:2303.06672)")
    print("=" * 78)
    h26 = sorted(by_tag["Hubbard_2611"], key=lambda x: x["p_lat"])
    p26 = np.array([x["p_lat"] for x in h26]); d26 = np.array([x["Ds_tw"] for x in h26])
    print("  [2a] Generic Hubbard (U=8, t'=-0.3, t''=0.2, V=0) vs Wang et al. (2611.39040) iNORG Fig. 1:")
    max_rel_26 = 0.0
    for p, di in INORG_2611_FIG1:
        dt = float(np.interp(p, p26, d26))
        rel = (dt - di) / di * 100.0
        max_rel_26 = max(max_rel_26, abs(rel))
        print(f"       p={p:.2f}: iNORG={di:.3f} | ED-CDMFT={dt:.3f} ({rel:+.1f}%)")
    assert max_rel_26 < 20.0

    ca_rows = sorted(by_tag["CaCuO2"], key=lambda x: x["p_lat"])
    v0_rows = sorted(by_tag["CaCuO2_V0"], key=lambda x: x["p_lat"])
    p_ca = np.array([x["p_lat"] for x in ca_rows]); f_ca = np.array([x["F_in"] for x in ca_rows]); ds_ca = np.array([x["Ds_tw"] for x in ca_rows])
    p_v0 = np.array([x["p_lat"] for x in v0_rows]); f_v0 = np.array([x["F_in"] for x in v0_rows])
    print("\n  [2b] Ab Initio CaCuO2 F_SC(delta) vs Schmid et al. (2303.06672) Table II:")
    errs_ext, errs_v0 = [], []
    for d, fs in SCHMID_TABLE_II:
        fe = float(np.interp(d, p_ca, f_ca)); fv = float(np.interp(d, p_v0, f_v0)); ds = float(np.interp(d, p_ca, ds_ca))
        errs_ext.append(fe - fs); errs_v0.append(fv - fs)
        print(f"       delta={d:.3f}: Schmid={fs:.3f} | ExtHubb F_in={fe:.3f} ({fe-fs:+.3f}) | V=0 F_in={fv:.3f} ({fv-fs:+.3f}) | Ds={ds:.4f}")
    rmse_ext = float(np.sqrt(np.mean(np.array(errs_ext) ** 2)))
    rmse_v0 = float(np.sqrt(np.mean(np.array(errs_v0) ** 2)))
    print(f"       RMSE(ExtHubb V1..V9) = {rmse_ext:.4f} vs RMSE(V=0) = {rmse_v0:.4f} (improvement {rmse_v0/rmse_ext:.2f}x)")
    assert rmse_ext < 0.020 and rmse_v0 / rmse_ext > 2.2

    eu_ca = np.array([x["E_U"] for x in ca_rows])
    c2_eu, c1_eu, c0_eu = np.polyfit(p_ca, eu_ca, 2)
    print(f"  [2c] CaCuO2 E_U(delta) fit: {c0_eu:.4f} + ({c1_eu:.4f})*d + ({c2_eu:.4f})*d^2 eV (Schmid Table IV: 0.3412 - 0.2249*d - 1.4749*d^2 eV)")
    assert c2_eu < -0.4 and -0.35 < c1_eu < -0.10

    # Static Fock signature in Sigma_inf for CaCuO2 (mu=6.55)
    r_sig = t0_map[("CaCuO2", 6.55)]
    print(f"  [2d] Exact static self-energy Sigma_inf in CaCuO2 (mu=6.55, p_lat={r_sig['p_lat']:.3f}): "
          f"Sigma11_01(inf)={r_sig['S_inf_01']:+.4f}|t1| (Fock hopping boost), "
          f"Sigma12_01(inf)={r_sig['S_inf_05']:+.4f}|t1| (NN repulsive pair-breaking)")
    assert r_sig["S_inf_01"] < -0.25 and abs(r_sig["S_inf_05"]) > 0.04

    print("\n  [2e] CaCuO2 (alpha, xi) scaling (dual opposite role of V_ij vs Schmid Fig. 9a):")
    ax_tags = ["ax_08_10", "ax_10_10", "ax_12_10", "ax_12_00", "ax_12_06", "ax_12_12"]
    ax_map = {t: by_tag[t][0] for t in ax_tags}
    for t, a, x in [("ax_08_10",0.8,1.0),("ax_10_10",1.0,1.0),("ax_12_10",1.2,1.0),("ax_12_00",1.2,0.0),("ax_12_06",1.2,0.6),("ax_12_12",1.2,1.2)]:
        r = ax_map[t]
        print(f"       a={a:.1f}, xi={x:.1f} | p_lat={r['p_lat']:.3f} | F_in={r['F_in']:.4f} | Ds={r['Ds_tw']:.4f} | Z={r['Z_an']:.3f} | Dsc={r['Dsc_meV']:5.1f}meV | docc={r['docc']:.4f}")
    # Verify opposite dual role of V_ij (xi: 0.0 -> 1.2 at alpha=1.2): F_in drops while Ds & docc rise!
    assert ax_map["ax_12_12"]["F_in"] < ax_map["ax_12_00"]["F_in"] - 0.025
    assert ax_map["ax_12_12"]["Ds_tw"] > ax_map["ax_12_00"]["Ds_tw"] * 1.12
    assert ax_map["ax_12_12"]["docc"] > ax_map["ax_12_00"]["docc"] * 1.25

    # --------------------------------------------------------------------------
    # SECTION 3: T = 0 Material-Specific Stiffness, Decomposition, & Experiments
    # --------------------------------------------------------------------------
    print("\n" + "=" * 78)
    print("SECTION 3: T = 0 MATERIAL-SPECIFIC TABLES, DECOMPOSITION, & PENETRATION DEPTH")
    print("=" * 78)
    for tag in ["CaCuO2", "CaCuO2_V0", "Hg1201", "Bi2212", "Bi2201"]:
        rows = sorted(by_tag[tag], key=lambda x: x["p_lat"])
        print(f"\n  --- {tag} (T=0) ---")
        print(f"  {'mu':>5s} | {'p_imp':>5s} {'p_lat':>5s} | {'F_in':>5s} {'Dsc_mV':>6s} {'Z_an':>5s} | {'Ds_tw':>6s} {'Ds_bu':>6s} {'tw/bu':>5s} {'tw/ZD':>5s} | {'Ds_z':>7s} {'lam^-2':>6s}")
        for r in rows:
            zd = r["Z_an"] * r["D_drude"]
            tw_bu = r["Ds_tw"] / r["Ds_bu"] if abs(r["Ds_bu"]) > 1e-6 else 0.0
            tw_zd = r["Ds_tw"] / zd if zd > 1e-6 else 0.0
            print(f"  {r['mu']:5.2f} | {r['p_imp']:5.3f} {r['p_lat']:5.3f} | {r['F_in']:5.3f} {r['Dsc_meV']:6.1f} {r['Z_an']:5.3f} | "
                  f"{r['Ds_tw']:6.4f} {r['Ds_bu']:6.4f} {tw_bu:5.3f} {tw_zd:5.2f} | {r['Ds_z']:7.5f} {r['lam_inv2']:6.1f}")

    # Verify stiffness decomposition breakdown at underdoping vs optimal doping
    r_ca_ud = t0_map[("CaCuO2", 7.35)]; r_ca_opt = t0_map[("CaCuO2", 5.75)]
    r_bi_ud = t0_map[("Bi2212", 8.00)]; r_bi_opt = t0_map[("Bi2212", 6.15)]
    assert (r_ca_ud["Ds_tw"] / r_ca_ud["Ds_bu"]) < 0.30 and (r_ca_opt["Ds_tw"] / r_ca_opt["Ds_bu"]) > 0.75
    assert (r_bi_ud["Ds_tw"] / r_bi_ud["Ds_bu"]) < 0.20 and (t0_map[("Bi2212", 6.45)]["Ds_tw"] / (t0_map[("Bi2212", 6.45)]["Z_an"] * t0_map[("Bi2212", 6.45)]["D_drude"])) > 0.80

    # CaCuO2 falsifiable predictions (lambda_ab, lambda_c/lambda_ab)
    ca_opt = t0_map[("CaCuO2", 5.95)]
    gam_ca = (AB_INITIO["CaCuO2"]["a_nm"] / AB_INITIO["CaCuO2"]["d_nm"]) * np.sqrt(ca_opt["Ds_tw"] / ca_opt["Ds_z"])
    lam_ca_nm = 1000.0 / np.sqrt(ca_opt["lam_inv2"])
    # Bi2212 intrabilayer Josephson length xi_J / a = 1 / sqrt(2 * eta_bi)
    bi_opt = t0_map[("Bi2212", 6.45)]
    xi_J_bi = 1.0 / np.sqrt(2.0 * bi_opt["eta"])
    print(f"\n  [3a] Interlayer predictions: CaCuO2 (p={ca_opt['p_lat']:.3f}) eta={ca_opt['eta']:.5f}, "
          f"lambda_ab(0)={lam_ca_nm:.1f} nm (lam^-2={ca_opt['lam_inv2']:.1f} um^-2), lambda_c/lambda_ab={gam_ca:.1f}")
    print(f"       Bi2212 (p={bi_opt['p_lat']:.3f}) eta_bi={bi_opt['eta']:.5f}, Josephson length xi_J/a={xi_J_bi:.2f} "
          f"(Bi2212 apical-O bounds at p~0.14: a095 lam^-2={by_tag['Bi2212_a095'][0]['lam_inv2']:.1f}, "
          f"a110 lam^-2={by_tag['Bi2212_a110'][0]['lam_inv2']:.1f} um^-2)")
    print(f"       CaCuO2 delta=0.0 screening check (p_lat={by_tag['CaCuO2_d0'][0]['p_lat']:.3f}): Ds={by_tag['CaCuO2_d0'][0]['Ds_tw']:.4f}, lam^-2={by_tag['CaCuO2_d0'][0]['lam_inv2']:.1f} um^-2")
    print(f"       Bi2201 Table VI (d_Oap=2.53 A, p_lat={by_tag['Bi2201_d253'][0]['p_lat']:.3f}): Ds={by_tag['Bi2201_d253'][0]['Ds_tw']:.4f}, lam^-2={by_tag['Bi2201_d253'][0]['lam_inv2']:.1f} um^-2")

    # Point-by-point experimental penetration depth comparison & BKT-bound audit
    hg_rows = sorted(by_tag["Hg1201"], key=lambda x: x["p_lat"])
    bi_rows = sorted(by_tag["Bi2212"], key=lambda x: x["p_lat"])
    p_hg = np.array([x["p_lat"] for x in hg_rows]); l_hg = np.array([x["lam_inv2"] for x in hg_rows]); d_hg = np.array([x["Ds_tw"] for x in hg_rows])
    p_bi = np.array([x["p_lat"] for x in bi_rows]); l_bi = np.array([x["lam_inv2"] for x in bi_rows]); d_bi = np.array([x["Ds_tw"] for x in bi_rows])

    print("\n  [3b] Point-by-point Hg1201 lambda_ab^-2(0, p) vs Panagopoulos et al. (cond-mat/0304043):")
    hg_ratios = []
    for p, le, tc in HG1201_EXP:
        lt = float(np.interp(p, p_hg, l_hg))
        C_hg = C_CONV_EV_NM * abs(AB_INITIO["Hg1201"]["t"][0]) / AB_INITIO["Hg1201"]["d_nm"]
        J0_e = 0.25 * abs(AB_INITIO["Hg1201"]["t"][0]) * EV_TO_K * (le / C_hg)
        hg_ratios.append(lt / le)
        print(f"       p={p:.3f}: exp={le:5.1f} um^-2 (Tc={tc:4.1f}K, Tc/J0={tc/J0_e:.3f}) | theory={lt:5.1f} um^-2 | ratio={lt/le:.2f}x")
    assert all(0.95 < r < 2.25 for r in hg_ratios)

    print("\n  [3c] Point-by-point Bi2212 lambda_ab^-2(0, p) vs Anukool et al. (arXiv:0906.1993) & BKT-bound audit:")
    C_bi = C_CONV_EV_NM * abs(AB_INITIO["Bi2212"]["t"][0]) / AB_INITIO["Bi2212"]["d_nm"]
    for p, le, tc in BI2212_EXP:
        lt = float(np.interp(p, p_bi, l_bi))
        J0_e = 0.25 * abs(AB_INITIO["Bi2212"]["t"][0]) * EV_TO_K * (le / C_bi)
        print(f"       p={p:.3f}: exp={le:5.1f} um^-2 (Tc={tc:4.1f}K, Tc/J0={tc/J0_e:.3f}) | theory={lt:5.1f} um^-2 | ratio={lt/le:.2f}x")
    # Per-plane physical stiffness ratio Hg1201 / Bi2212 at p=0.16 (experimental optimal doping) & p=0.08
    ds_phys_hg = abs(AB_INITIO["Hg1201"]["t"][0]) * float(np.interp(0.16, p_hg, d_hg))
    ds_phys_bi = abs(AB_INITIO["Bi2212"]["t"][0]) * float(np.interp(0.16, p_bi, d_bi))
    print(f"       Per-plane D_{{s,phys}} ratio Hg1201/Bi2212 at p=0.16: theory={ds_phys_hg/ds_phys_bi:.2f}x "
          f"(at p=0.08: {(abs(AB_INITIO['Hg1201']['t'][0])*float(np.interp(0.08,p_hg,d_hg)))/(abs(AB_INITIO['Bi2212']['t'][0])*float(np.interp(0.08,p_bi,d_bi))):.2f}x; exp at p=0.16: 2.74x)")
    assert ds_phys_hg / ds_phys_bi > 1.75

    # --------------------------------------------------------------------------
    # SECTION 4: Exact Finite-Temperature Superconducting Domes (All 4 Cuprates)
    # --------------------------------------------------------------------------
    print("\n" + "=" * 78)
    print("SECTION 4: FINITE-TEMPERATURE SUPERCONDUCTING DOMES (EXACT BOLTZMANN-LEHMANN ED)")
    print("=" * 78)
    dome_mus = {
        "CaCuO2":    [7.35, 7.05, 6.80, 6.55, 6.15, 5.50, 4.90],
        "CaCuO2_V0": [2.20, 1.60, 1.30, 0.70],
        "Hg1201":    [7.10, 6.80, 6.50, 6.20, 5.70, 4.55],
        "Bi2212":    [8.00, 7.05, 6.75, 6.45, 6.15, 5.55],
        "Bi2201":    [7.45, 6.75, 6.40, 6.05, 5.35],
    }
    # Underdoped CaCuO2 point where we explicitly sweep up to T=0.056 to bound T_c^MF > 339 K:
    full_mf_set = {("CaCuO2", 6.55)}
    T_grid_fT = [0.015, 0.025, 0.035, 0.045, 0.056]

    # Flatten ALL (tag, mu, T) finite-T points across workers for maximum parallel utilization!
    fT_jobs = []
    for tag, mus in dome_mus.items():
        mat_key = "CaCuO2" if tag == "CaCuO2_V0" else tag
        m = AB_INITIO[mat_key]; t1 = abs(m["t"][0])
        t_n = [x / t1 for x in m["t"]]; U_n = m["U"] / t1
        V_n = [] if tag == "CaCuO2_V0" else [x / t1 for x in m["V"]]
        tp_n = [x / t1 for x in m["t_perp"]]
        geom = "infinite" if np.isinf(m["N_l"]) else ("bilayer" if m["N_l"] == 2 else "single")
        inc_f = (tag != "CaCuO2_V0")
        for mu in mus:
            for T in T_grid_fT:
                key = f"{tag}|{round(mu, 3)}|{round(T, 4)}"
                if key in WARM_FT:
                    w = WARM_FT[key]
                    fT_jobs.append((tag, t_n, U_n, V_n, tp_n, geom, mu, T, inc_f, w["p"], w["c"]))
    # Schedule heaviest (highest-T) points first for optimal load balancing across workers
    fT_jobs.sort(key=lambda j: -j[7])

    t2_mark = time.time()
    try:
        fT_pts = list(pool.map(_worker_finiteT_one, fT_jobs))
    finally:
        pool.shutdown(wait=True)
    curve_map = defaultdict(list)
    for pt in fT_pts:
        curve_map[(pt["tag"], round(pt["mu"], 3))].append(pt)
    for k in curve_map:
        curve_map[k].sort(key=lambda x: x["T"])
    max_ft_res = max(pt["diff"] for pt in fT_pts)
    med_ft_res = float(np.median([pt["diff"] for pt in fT_pts]))
    print(f"Completed {len(fT_pts)} finite-T points across 28 doping curves in {time.time() - t2_mark:.1f}s "
          f"(median residual={med_ft_res:.2e}, max near Tc_MF={max_ft_res:.2e}).\n", flush=True)
    assert med_ft_res < 5.0e-4 and max_ft_res < 5.0e-3, f"Finite-T fixed-point residual too large: med={med_ft_res}, max={max_ft_res}"

    # Exact classical XY prefactors r_XY = T_c^XY / J_par:
    #   N_l=1 (2D XY, Hasenbusch cond-mat/0502556): 0.8929
    #   N_l=2 (coupled bilayer XY at eta_bi~0.045, direct MC): 1.035
    #   N_l=inf (anisotropic 3D XY at eta~0.0065, direct MC & 0609287 RG): 1.090
    r_XY_map = {"CaCuO2": 1.090, "CaCuO2_V0": 1.090, "Hg1201": 0.8929, "Bi2212": 1.035, "Bi2201": 0.8929}
    dome_peaks = {}

    for tag in ["CaCuO2", "CaCuO2_V0", "Hg1201", "Bi2212", "Bi2201"]:
        mat_key = "CaCuO2" if tag == "CaCuO2_V0" else tag
        t1_K = abs(AB_INITIO[mat_key]["t"][0]) * EV_TO_K
        r_xy = r_XY_map[tag]
        print(f"  === FINITE-T DOME: {tag} (|t1|={t1_K:.0f} K, r_XY={r_xy:.3f}) ===")
        print(f"  {'mu':>5s} | {'p0_lat':>6s} {'pT_lat':>6s} | {'F_in(0)':>7s} {'Ds(0)':>6s} | "
              f"{'Tc_MF':>7s} | {'Tc_BKT':>6s} {'(K)':>5s} | {'Tc_XY':>6s} {'(K)':>5s} | {'Tc_lowV':>5s}K | {'TcXY/J0':>7s}")
        best_xy = (0.0, 0.0); best_f = (0.0, 0.0); best_lv = (0.0, 0.0); best_ds = (0.0, 0.0)
        for mu in dome_mus[tag]:
            r0 = t0_map[(tag, round(mu, 3))]
            pts = curve_map[(tag, round(mu, 3))]
            Ts = np.array([0.0] + [p["T"] for p in pts])
            Ds = np.array([r0["Ds_tw"]] + [p["Ds_tw"] for p in pts])
            Fs = np.array([r0["F_in"]] + [p["F_in"] for p in pts])
            pT = pts[min(1, len(pts) - 1)]["p_lat"]
            # Check T_c^MF (exact if SC vanished, otherwise lower bound > Ts[-1])
            if Fs[-1] <= 0.015:
                idx = int(np.where(Fs <= 0.015)[0][0]); i0 = idx - 1
                tc_mf = Ts[i0] + (Ts[idx] - Ts[i0]) * (Fs[i0] - 0.015) / max(Fs[i0] - Fs[idx], 1e-12)
                mf_str = f"{tc_mf*t1_K:6.0f}K"
            else:
                mf_str = f">{Ts[-1]*t1_K:5.0f}K"
            tc_bkt = extract_Tc(Ts, Ds, np.pi / 8.0)
            tc_xy = extract_Tc(Ts, Ds, r_xy / 4.0)
            tc_lowV = extract_Tc(Ts, Ds, (r_krg_low * (r_xy / 0.8929)) / 4.0)
            J0_K = 0.25 * t1_K * r0["Ds_tw"]
            if tc_xy * t1_K > best_xy[0]: best_xy = (tc_xy * t1_K, r0["p_lat"])
            if tc_lowV * t1_K > best_lv[0]: best_lv = (tc_lowV * t1_K, r0["p_lat"])
            if r0["F_in"] > best_f[0]: best_f = (r0["F_in"], r0["p_lat"])
            if r0["Ds_tw"] > best_ds[0]: best_ds = (r0["Ds_tw"], r0["p_lat"])
            print(f"  {mu:5.2f} | {r0['p_lat']:6.3f} {pT:6.3f} | {r0['F_in']:7.4f} {r0['Ds_tw']:6.4f} | "
                  f"{mf_str:>7s} | {tc_bkt:6.4f} {tc_bkt*t1_K:5.0f} | {tc_xy:6.4f} {tc_xy*t1_K:5.0f} | "
                  f"{tc_lowV*t1_K:5.0f}K | {(tc_xy*t1_K)/max(J0_K,1e-9):7.3f}")
        dome_peaks[tag] = {"xy": best_xy, "lv": best_lv, "f": best_f, "ds": best_ds}
        print(f"    -> Peaks: F_in={best_f[0]:.4f}@p={best_f[1]:.3f} | Tc_XY={best_xy[0]:.1f}K@p={best_xy[1]:.3f} | "
              f"Tc_lowV={best_lv[0]:.1f}K@p={best_lv[1]:.3f} | Ds(0)={best_ds[0]:.4f}@p={best_ds[1]:.3f}\n")

    # Core physics assertions across all domes!
    # 1. Exact rightward-shift hierarchy p(F_peak) <= p(Tc_XY_peak) <= p(Tc_lowV_peak) <= p(Ds_peak)
    #    with strict separation p(Tc_lowV_peak) > p(F_peak) + 0.02 and p(Ds_peak) > p(F_peak) + 0.02 in ALL 4 cuprates!
    for tag in ("CaCuO2", "Hg1201", "Bi2212", "Bi2201"):
        pf = dome_peaks[tag]["f"][1]; pxy = dome_peaks[tag]["xy"][1]
        plv = dome_peaks[tag]["lv"][1]; pds = dome_peaks[tag]["ds"][1]
        assert pxy >= pf - 1e-6, f"{tag}: expected p(Tc_XY)={pxy} >= p(F)={pf}"
        assert plv > pf + 0.020, f"{tag}: expected p(Tc_lowV)={plv} > p(F)={pf} + 0.02"
        assert pds > pf + 0.020, f"{tag}: expected p(Ds)={pds} > p(F)={pf} + 0.02"
    # 2. Dual opposite role of V_ij on CaCuO2: V1..V9 lowers peak F_in while RAISING peak Ds(0) and Tc_XY!
    assert dome_peaks["CaCuO2"]["f"][0] < dome_peaks["CaCuO2_V0"]["f"][0] - 0.03
    assert dome_peaks["CaCuO2"]["ds"][0] > dome_peaks["CaCuO2_V0"]["ds"][0] * 1.15
    assert dome_peaks["CaCuO2"]["xy"][0] > dome_peaks["CaCuO2_V0"]["xy"][0] + 15.0
    # 3. Underdoped CaCuO2 (p=0.001, 0.027) retains high F_in while Tc_XY is severely suppressed!
    r_ca_u0 = t0_map[("CaCuO2", 7.35)]; r_ca_u1 = t0_map[("CaCuO2", 7.05)]
    pts_u0 = curve_map[("CaCuO2", 7.35)]
    tc_u0 = extract_Tc(np.array([0.0] + [p["T"] for p in pts_u0]),
                       np.array([r_ca_u0["Ds_tw"]] + [p["Ds_tw"] for p in pts_u0]), 1.090 / 4.0) * abs(AB_INITIO["CaCuO2"]["t"][0]) * EV_TO_K
    assert r_ca_u0["F_in"] / dome_peaks["CaCuO2"]["f"][0] > 0.80
    assert r_ca_u1["F_in"] / dome_peaks["CaCuO2"]["f"][0] > 0.90
    assert tc_u0 / dome_peaks["CaCuO2"]["xy"][0] < 0.45

    print("=" * 78)
    print(f"ALL VERIFICATION CHECKS PASSED! Total wall time: {time.time() - t_start:.1f}s")
    print("=" * 78)


if __name__ == "__main__":
    main()
