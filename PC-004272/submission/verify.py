r"""
Verification script for Physics Commons PC-4272 (PC-004272, revision of #11934):
Material-specific explanation of the separation of d-wave pairing strength and Tc
in underdoped cuprates, directly from published ab initio extended-Hubbard
Hamiltonians (Schmid et al., PRX 13, 041036 (2023) [arXiv:2303.06672]; Moree et al.,
PRB 106, 235150 (2022) [arXiv:2206.01510]).

Self-contained Python 3 script (stdlib + numpy + scipy only, no network, no external files).
Executes:
  1. Exactness (Nb=4 and Nb=6), exact C4v & ky-reflection symmetries, Matsubara GL-tail
     quadrature, systematic momentum-grid convergence study (48x12 -> 192x96; Nk_dmft
     12 -> 32; c-axis Nk_xy 12 -> 32; finite-T grid convergence), bath convergence
     (Nb=4 -> Nb=5), layered 3D-XY RG / Kosterlitz RG, direct classical XY Monte Carlo
     (2D, Bi2212 bilayer at converged eta_bi=0.053, CaCuO2 3D, isotropic 3D), and
     normal-state gauge-invariance checks on 128x64.
  2. Benchmarks vs Wang et al. (arXiv:2611.39040) Fig. 1 and Schmid et al.
     (arXiv:2303.06672) Table II, Table IV, and Fig. 9a (alpha, xi) scaling on
     converged grids (Nk_dmft=24 C4v, 128x64 Anderson-converged stiffness).
  3. Complete converged T = 0 extended-Hubbard 2x2 ED-CDMFT doping scans across all
     four published ab initio cuprates (CaCuO2, Hg1201, Bi2212, Bi2201) plus CaCuO2 V=0
     and sensitivity variants, exact non-perturbative c-axis stiffness D_{s,perp} (32x16 C4v),
     current-vertex backflow decomposition, and experimental penetration-depth tests.
  4. Near-half-filling diagnostic (p < 0.05): Nb=4 vs Nb=6 (2 independent bath poles
     per antinodal momentum K=X,Y) multi-seed bistability analysis (running from both
     normal/Mott and superconducting seeds at Bi2212 mu=8.00, CaCuO2 mu=7.65, 7.35,
     and across the full near-half-filling coexistence windows), branch selection via
     exact Potthoff SFT + inter-plaquette Fock grand potential omega_SFT cross-checked
     by exact thermodynamic integration omega_TI, doping definition audit (p_imp vs
     p_lat = p_per), and Boltzmann-Lehmann thermal truncation audit above T = 0.056|t1|.
  5. Complete converged finite-temperature Boltzmann-Lehmann 2x2 ED-CDMFT domes on
     Nk_dmft=24 C4v and 128x64 stiffness across all dopings (including stiffness peaks),
     with honest T_c^{MF} lower bounds and transparent peak-doping hierarchy.
"""
import os
for _var in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS",
             "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "BLIS_NUM_THREADS"):
    os.environ[_var] = "1"

import time
import multiprocessing as mp
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.linalg import eigsh
from scipy.optimize import least_squares, brentq
from scipy.integrate import solve_ivp


def detect_workers(cap=20):
    """Detect effective CPU quota (respecting Linux cgroup v2/v1 limits and PC4272_MAX_WORKERS)."""
    env_cap = os.environ.get("PC4272_MAX_WORKERS")
    if env_cap is not None:
        cap = min(cap, max(1, int(env_cap)))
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
# 1. Exact 2x2 Plaquette Geometry, Symmetries, Constants, & Ab Initio Parameters
# ==============================================================================
RHO = np.array([[0, 0], [1, 0], [0, 1], [1, 1]], dtype=float)
K_CLUST = np.array([[0.0, 0.0], [np.pi, 0.0], [0.0, np.pi], [np.pi, np.pi]])
U_K = 0.5 * np.cos(K_CLUST @ RHO.T)

PX_IDX = np.array([1, 0, 3, 2, 5, 4, 7, 6], dtype=np.int32)
PY_IDX = np.array([2, 3, 0, 1, 6, 7, 4, 5], dtype=np.int32)
PXY_IDX = np.array([0, 2, 1, 3, 4, 6, 5, 7], dtype=np.int32)
SGN_D = np.array([1, 1, 1, 1, -1, -1, -1, -1], dtype=np.float64)
SGN_D_MAT = SGN_D[:, None] * SGN_D[None, :]


def apply_op(M, idx, flip_d=False):
    out = M[..., idx, :][..., :, idx]
    if flip_d:
        out = out * SGN_D_MAT
    return out


def _build_c4v_ops():
    ops = []
    for swap in (False, True):
        for sx in (1, -1):
            for sy in (1, -1):
                idx = np.arange(8, dtype=np.int32)
                if swap:
                    idx = idx[PXY_IDX]
                if sx == -1:
                    idx = idx[PX_IDX]
                if sy == -1:
                    idx = idx[PY_IDX]
                ops.append((swap, sx, sy, idx, swap))
    return ops


C4V_OPS = _build_c4v_ops()


def make_c4v_irred_grid(Nk_1d):
    """Exact 1/8th reduced-BZ wedge (0 < ky <= kx < pi/2) with C4v multiplicity weights."""
    assert Nk_1d % 2 == 0
    half = Nk_1d // 2
    ks = np.linspace(0.0, np.pi / 2, half, endpoint=False) + 0.5 * np.pi / Nk_1d
    kx_l, ky_l, wt_l = [], [], []
    for ix in range(half):
        for iy in range(ix + 1):
            kx_l.append(ks[ix]); ky_l.append(ks[iy])
            wt_l.append(4.0 if ix == iy else 8.0)
    wt = np.array(wt_l, dtype=np.float64)
    wt /= np.sum(wt)
    return np.array(kx_l), np.array(ky_l), wt


def symmetrize_Gloc_c4v(G_loc_raw):
    out = np.zeros_like(G_loc_raw)
    for (_, _, _, idx, flip_d) in C4V_OPS:
        out += apply_op(G_loc_raw, idx, flip_d)
    return out / 8.0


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
C_CONV_EV_NM = 464.5906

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

SCHMID_TABLE_II = [
    (0.028, 0.118), (0.045, 0.137), (0.087, 0.133), (0.101, 0.132),
    (0.125, 0.116), (0.167, 0.088), (0.208, 0.062), (0.247, 0.040),
]
INORG_2611_FIG1 = [
    (0.04, 0.085), (0.07, 0.150), (0.08, 0.173), (0.10, 0.201), (0.13, 0.220), (0.16, 0.225),
]
HG1201_EXP = [
    (0.075, 26.6, 52.0), (0.090, 29.2, 60.0), (0.150, 34.6, 95.0),
    (0.160, 38.1, 96.0), (0.185, 45.6, 92.0), (0.200, 43.9, 86.0), (0.230, 43.2, 60.0),
]
BI2212_EXP = [
    (0.105, 2.8, 65.4), (0.124, 7.1, 77.9), (0.153, 14.5, 86.8), (0.160, 17.0, 87.2),
    (0.182, 19.9, 83.7), (0.188, 23.0, 81.6), (0.194, 23.5, 78.9), (0.207, 23.9, 71.3),
]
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



class FastED20Nb6:
    r"""Z2 x Z2 symmetry-blocked T=0 ED solver with Nc=4 cluster + Nb=6 bath orbitals:
      b0 (K=0), bM (K=M), bX1,bX2 (K=X), bY1,bY2 (K=Y).
      Provides 2 independent bath poles in K=X,Y so a Mott insulator's LHB+UHB hybridization
      is represented in the normal state (W1=W2=0) without forcing spurious anomalous coupling.
    """

    def __init__(self):
        N_bits = 20
        all_st = np.arange(1 << N_bits, dtype=np.int32)
        pop = np.zeros(1 << N_bits, dtype=np.int8)
        for b in range(N_bits):
            pop += (all_st >> b) & 1
        self.pop_table = pop
        self.low_mask = np.array([(1 << b) - 1 for b in range(N_bits)], dtype=np.int32)

        p4 = [[0, 1, 2, 3], [1, 0, 3, 2], [2, 3, 0, 1], [3, 2, 1, 0]]
        self.chi = np.array([[1, 1, 1, 1], [1, -1, 1, -1], [1, 1, -1, -1], [1, -1, -1, 1]], dtype=np.float64)
        bath_K = [0, 1, 2, 3, 1, 2]

        self.perm_state = np.zeros((4, 1 << N_bits), dtype=np.int32)
        self.perm_sign = np.ones((4, 1 << N_bits), dtype=np.int8)
        self.perm_state[0] = all_st

        c_perm_lut = np.zeros((4, 16), dtype=np.int32)
        c_inv_lut = np.zeros((4, 16), dtype=np.int8)
        for g in range(4):
            pm = p4[g]
            for v in range(16):
                nv = 0; inv = 0
                for b in range(4):
                    if (v >> b) & 1:
                        nv |= 1 << pm[b]
                for a in range(4):
                    for b in range(a + 1, 4):
                        if pm[a] > pm[b] and ((v >> a) & 1) and ((v >> b) & 1):
                            inv += 1
                c_perm_lut[g, v] = nv
                c_inv_lut[g, v] = 1 if (inv & 1) == 0 else -1

        c_up = all_st & 0xF
        c_dn = (all_st >> 10) & 0xF
        b_mask = all_st & ~((0xF) | (0xF << 10))
        for g in (1, 2, 3):
            new_st = b_mask | c_perm_lut[g, c_up] | (c_perm_lut[g, c_dn] << 10)
            sgn = (c_inv_lut[g, c_up] * c_inv_lut[g, c_dn]).astype(np.int8)
            for idx_b, Kb in enumerate(bath_K):
                if int(self.chi[Kb, g]) == -1:
                    flip = (((all_st >> (4 + idx_b)) & 1) ^ ((all_st >> (14 + idx_b)) & 1)).astype(np.int8)
                    sgn = np.where(flip == 1, -sgn, sgn)
            self.perm_state[g] = new_st
            self.perm_sign[g] = sgn

        canon = np.min(self.perm_state, axis=0)
        g_map = np.zeros(1 << N_bits, dtype=np.int8)
        sgn_map = np.ones(1 << N_bits, dtype=np.int8)
        for g in (3, 2, 1, 0):
            m = self.perm_state[g, canon] == all_st
            g_map[m] = g; sgn_map[m] = self.perm_sign[g, canon[m]]
        self.g_map = g_map; self.sgn_map = sgn_map

        needed = [(10, 0), (10, 3), (9, 0), (9, 1), (9, 2), (9, 3), (11, 0), (11, 1), (11, 2), (11, 3)]
        self.reps, self.norms, self.rep_idx = {}, {}, {}
        self.diag_U, self.diag_V1, self.diag_V2, self.n_tot_rep = {}, {}, {}, {}
        for N, K in needed:
            st_N = all_st[pop == N]
            reps_all = st_N[canon[st_N] == st_N]
            S_r = np.zeros(len(reps_all), dtype=np.float64)
            for g in range(4):
                S_r += (self.perm_state[g, reps_all] == reps_all) * self.chi[K, g] * self.perm_sign[g, reps_all]
            keep = S_r > 0.5
            reps = reps_all[keep]
            self.reps[(N, K)] = reps; self.norms[(N, K)] = np.sqrt(4.0 * S_r[keep])
            idx_arr = np.full(1 << N_bits, -1, dtype=np.int32)
            idx_arr[reps] = np.arange(len(reps), dtype=np.int32)
            self.rep_idx[(N, K)] = idx_arr[canon]
            nup = np.stack([(reps >> i) & 1 for i in range(4)], axis=1).astype(np.float64)
            ndn = np.stack([1 - ((reps >> (10 + i)) & 1) for i in range(4)], axis=1).astype(np.float64)
            nt = nup + ndn
            self.diag_U[(N, K)] = np.sum(nup * ndn, axis=1)
            self.diag_V1[(N, K)] = nt[:, 0]*nt[:, 1] + nt[:, 2]*nt[:, 3] + nt[:, 0]*nt[:, 2] + nt[:, 1]*nt[:, 3]
            self.diag_V2[(N, K)] = nt[:, 0]*nt[:, 3] + nt[:, 1]*nt[:, 2]
            self.n_tot_rep[(N, K)] = np.mean(nt, axis=1)

        def make_pairs_4x4(shape):
            if shape == "diag": return [(i, i, 1.0) for i in range(4)]
            if shape == "nn": return [(0,1,1.0),(1,0,1.0),(2,3,1.0),(3,2,1.0),(0,2,1.0),(2,0,1.0),(1,3,1.0),(3,1,1.0)]
            return [(0,3,1.0),(3,0,1.0),(1,2,1.0),(2,1,1.0)]

        op_defs = {}
        for sh in ("diag", "nn", "nnn"):
            p4s = make_pairs_4x4(sh)
            op_defs[f"cc_{sh}"] = [(i, j, w) for i, j, w in p4s] + [(10 + i, 10 + j, -w) for i, j, w in p4s]
        op_defs["b0_diag"]  = [(4, 4, 1.0), (14, 14, -1.0)]
        op_defs["bM_diag"]  = [(7, 7, 1.0), (17, 17, -1.0)]
        op_defs["bX1_diag"] = [(5, 5, 1.0), (15, 15, -1.0), (6, 6, 1.0), (16, 16, -1.0)]
        op_defs["bX2_diag"] = [(8, 8, 1.0), (18, 18, -1.0), (9, 9, 1.0), (19, 19, -1.0)]

        def cb_norm(K_op, b_idx):
            terms = []
            for i in range(4):
                c = float(U_K[K_op, i])
                terms += [(i, b_idx, c), (b_idx, i, c), (10 + i, 10 + b_idx, -c), (10 + b_idx, 10 + i, -c)]
            return terms

        def cb_anom(bX_idx, bY_idx):
            terms = []
            for K_op, b_idx, sgn_d in [(1, bX_idx, +1.0), (2, bY_idx, -1.0)]:
                for i in range(4):
                    c = sgn_d * float(U_K[K_op, i])
                    terms += [(i, 10 + b_idx, c), (10 + b_idx, i, c), (b_idx, 10 + i, c), (10 + i, b_idx, c)]
            return terms

        op_defs["cb_0"]   = cb_norm(0, 4)
        op_defs["cb_M"]   = cb_norm(3, 7)
        op_defs["cb_X1"]  = cb_norm(1, 5) + cb_norm(2, 6)
        op_defs["cb_X2"]  = cb_norm(1, 8) + cb_norm(2, 9)
        op_defs["cb_an1"] = cb_anom(5, 6)
        op_defs["cb_an2"] = cb_anom(8, 9)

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
        for K_src in (0, 3):
            reps10, norms10, dim10 = self.reps[(10, K_src)], self.norms[(10, K_src)], len(self.reps[(10, K_src)])
            for label, K_op, offset in [("0_up", 0, 0), ("M_up", 3, 0), ("X_up", 1, 0), ("X_dn", 1, 10)]:
                K_dst = K_src ^ K_op
                for dag, N_dst, store in [(True, 11, self.cdag_ops), (False, 9, self.cann_ops)]:
                    reps_d, norms_d, ridx_d = self.reps[(N_dst, K_dst)], self.norms[(N_dst, K_dst)], self.rep_idx[(N_dst, K_dst)]
                    rows, cols, vals = [], [], []
                    for i in range(4):
                        p = offset + i; c = U_K[K_op, i]; bit_p = 1 << p
                        src = np.nonzero(((reps10 & bit_p) == 0) if dag else ((reps10 & bit_p) != 0))[0].astype(np.int32)
                        st_src = reps10[src]; st_new = (st_src | bit_p) if dag else (st_src ^ bit_p); dst = ridx_d[st_new]
                        keep = dst >= 0
                        src, st_src, st_new, dst = src[keep], st_src[keep], st_new[keep], dst[keep]
                        sgn_op = np.where((self.pop_table[st_src & self.low_mask[p]] & 1) == 0, 1.0, -1.0)
                        rows.append(dst); cols.append(src)
                        vals.append(c * sgn_op * self.sgn_map[st_new].astype(np.float64) * self.chi[K_dst, self.g_map[st_new]] * (norms_d[dst] / norms10[src]))
                    M = csr_matrix((np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))), shape=(len(reps_d), dim10))
                    M.sum_duplicates(); store[(K_src, label)] = M

    @staticmethod
    def bath_hyb(p10, iwn):
        e0, V0, eM, VM, eX1, VX1, WX1, eX2, VX2, WX2 = p10
        z = 1j * iwn
        return {
            "0": (V0**2)/(z - e0), "M": (VM**2)/(z - eM),
            "X11": (VX1**2)/(z - eX1) + (WX1**2)/(z + eX1) + (VX2**2)/(z - eX2) + (WX2**2)/(z + eX2),
            "X22": (WX1**2)/(z - eX1) + (VX1**2)/(z + eX1) + (WX2**2)/(z - eX2) + (VX2**2)/(z + eX2),
            "X12": (VX1*WX1)*(1.0/(z - eX1) - 1.0/(z + eX1)) + (VX2*WX2)*(1.0/(z - eX2) - 1.0/(z + eX2)),
        }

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

    def solve_impurity(self, p10, t_c, mu, U, V1, V2, iwn, v0_guess=None, check_both_K=True):
        e0, V0, eM, VM, eX1, VX1, WX1, eX2, VX2, WX2 = p10
        h_cc = t_c - mu * np.eye(4)
        coeffs = {
            "cc_diag": h_cc[0, 0], "cc_nn": h_cc[0, 1], "cc_nnn": h_cc[0, 3],
            "b0_diag": e0, "bM_diag": eM, "bX1_diag": eX1, "bX2_diag": eX2,
            "cb_0": V0, "cb_M": VM, "cb_X1": VX1, "cb_X2": VX2, "cb_an1": WX1, "cb_an2": WX2,
        }
        best = None
        K_list = (0, 3) if (check_both_K or v0_guess is None) else (v0_guess[0],)
        for K_try in K_list:
            vg = v0_guess[1] if (v0_guess is not None and v0_guess[0] == K_try) else None
            ev, evec = eigsh(self.assemble_H(10, K_try, coeffs, U, V1, V2), k=1, which="SA", v0=vg, tol=1e-10)
            if best is None or float(ev[0]) < best[0]:
                best = (float(ev[0]), K_try, evec[:, 0])
        E0, K_gs, psi0 = best
        prob = psi0 ** 2
        n_avg = float(np.dot(prob, self.n_tot_rep[(10, K_gs)]))
        docc = float(np.dot(prob, self.diag_U[(10, K_gs)]) / 4.0)
        z = 1j * iwn; G_K = {}
        for label, K_op in [("0", 0), ("M", 3)]:
            K_dst = K_gs ^ K_op
            G_K[label] = (
                FastFiniteTED16.lanczos_cf(self.assemble_H(11, K_dst, coeffs, U, V1, V2), self.cdag_ops[(K_gs, f"{label}_up")] @ psi0, z, 65, +1.0, E0)
                + FastFiniteTED16.lanczos_cf(self.assemble_H(9, K_dst, coeffs, U, V1, V2), self.cann_ops[(K_gs, f"{label}_up")] @ psi0, z, 65, -1.0, E0)
            )
        K_dstX = K_gs ^ 1
        HpX = self.assemble_H(11, K_dstX, coeffs, U, V1, V2); HmX = self.assemble_H(9, K_dstX, coeffs, U, V1, V2)
        vpu = self.cdag_ops[(K_gs, "X_up")] @ psi0; vmu = self.cann_ops[(K_gs, "X_up")] @ psi0
        vpd = self.cdag_ops[(K_gs, "X_dn")] @ psi0; vmd = self.cann_ops[(K_gs, "X_dn")] @ psi0
        GX11 = FastFiniteTED16.lanczos_cf(HpX, vpu, z, 65, +1.0, E0) + FastFiniteTED16.lanczos_cf(HmX, vmu, z, 65, -1.0, E0)
        if abs(WX1) < 1e-12 and abs(WX2) < 1e-12:
            # Exact normal-state particle-hole Nambu identity: G_{X,22}(iw) = -G_{X,11}(iw)^*, G_{X,12} = 0
            GX22 = -GX11.conj()
            GX12 = np.zeros_like(GX11)
        else:
            GX22 = FastFiniteTED16.lanczos_cf(HpX, vpd, z, 65, +1.0, E0) + FastFiniteTED16.lanczos_cf(HmX, vmd, z, 65, -1.0, E0)
            GXs  = FastFiniteTED16.lanczos_cf(HpX, vpu + vpd, z, 65, +1.0, E0) + FastFiniteTED16.lanczos_cf(HmX, vmu + vmd, z, 65, -1.0, E0)
            GX12 = 0.5 * (GXs - GX11 - GX22)
        G_K["X11"], G_K["X22"], G_K["X12"] = GX11, GX22, GX12
        return G_K, {"E0": E0, "K_gs": K_gs, "n": n_avg, "docc": docc, "bond_x": -0.5 * float(np.dot(vmu, vmd)), "psi0": (K_gs, psi0)}




def build_sft_omega_quadrature(w_max_lin=6.0, n_low=24, n_mid=24, n_hi=24):
    """Piecewise Gauss-Legendre quadrature on omega in (0, inf) for the Potthoff SFT functional."""
    def gl_seg(a, b, n):
        x, w = np.polynomial.legendre.leggauss(n)
        return 0.5 * (b - a) * x + 0.5 * (b + a), 0.5 * (b - a) * w
    w1, wt1 = gl_seg(0.0, 0.5, n_low)
    w2, wt2 = gl_seg(0.5, w_max_lin, n_mid)
    u3, wu3 = gl_seg(0.0, 1.0, n_hi)
    w3 = w_max_lin / u3
    wt3 = wu3 * w_max_lin / (u3 ** 2)
    ws = np.concatenate([w1, w2, w3])
    wts = np.concatenate([wt1, wt2, wt3])
    order = np.argsort(ws)
    return ws[order], wts[order]


def compute_omega_sft_from_imp(G_K_sft, S_site_sft, E0_code, bath_abs_sum, mu,
                               ws, wts, H_tot_lat, wt_k, S_fock, G_k_sum):
    """
    Exact Potthoff SFT + inter-plaquette Fock grand potential per site omega_SFT = Omega_SFT / 4:
      Omega_SFT = (E0_code - 4*mu + sum_a |e_a|)
                  - int_0^inf (dw/pi) avg_k Re ln det[ G_lat^{-1}(k, iw) G_imp(iw) ]
                  - (1/2) avg_k Tr[ Sigma_Fock(k) G_lat(k, tau=0^-) ].
    """
    det_Gimp = (
        G_K_sft["0"] * (-G_K_sft["0"].conj())
        * G_K_sft["M"] * (-G_K_sft["M"].conj())
        * (G_K_sft["X11"] * G_K_sft["X22"] - G_K_sft["X12"] ** 2) ** 2
    )
    logdet_Gimp = np.log(np.abs(det_Gimp))
    Nw = len(ws); I8 = np.eye(8, dtype=np.complex128)
    integrand = np.zeros(Nw, dtype=np.float64)
    for s in range(0, Nw, 18):
        e = min(Nw, s + 18)
        M_lat = (1j * ws[s:e])[:, None, None, None] * I8 - H_tot_lat[None, :, :, :] - S_site_sft[s:e, None, :, :]
        _, ld_lat = np.linalg.slogdet(M_lat)
        integrand[s:e] = np.einsum("k,wk->w", wt_k, ld_lat) + logdet_Gimp[s:e]
    tr_ln_term = float(np.dot(wts, integrand) / np.pi)
    fock_dc = -0.5 * float(np.real(np.einsum("k,kab,kba->", wt_k, S_fock, G_k_sum)))
    Omega_ref = E0_code - 4.0 * mu + bath_abs_sum
    return float((Omega_ref - tr_ln_term + fock_dc) / 4.0)


def compute_omega_sft_nb4(ed4, res, Nk_dmft=24, n_gl_seg=24):
    """Evaluate exact SFT + inter-plaquette Fock grand potential per site for a converged Nb=4 state."""
    mu = res["mu"]; params = res["params"]
    kx_f, ky_f, wt_k = make_c4v_irred_grid(Nk_dmft)
    Hk_bare, _ = eval_Hk_vk_I(res["hop_terms"], kx_f, ky_f, Ax=0.0)
    Nk = len(kx_f); I4 = np.eye(4); I8 = np.eye(8, dtype=np.complex128)
    H_nambu = np.zeros((Nk, 8, 8), dtype=np.complex128)
    H_nambu[:, :4, :4] = Hk_bare - mu * I4; H_nambu[:, 4:, 4:] = -Hk_bare + mu * I4
    iwn_all = res["iwn_all"]; w_quad = res["w_quad"]; beta_use = res["beta_use"]
    w_all2 = iwn_all ** 2; Nw_all = len(iwn_all)
    S_site_all = res["S_site_all"]; S_inf = res["S_inf"]; inter_map = res["inter_map"]
    allow_anom = res["include_anom_fock"] and (abs(params[6]) > 1e-12)
    S_fock = np.zeros((Nk, 8, 8), dtype=np.complex128)
    if len(inter_map) > 0:
        for (i, j), terms in inter_map.items():
            for Rx, Ry, dx, dy, V_val, s_idx in terms:
                phase_m = np.exp(-1j * (kx_f * Rx + ky_f * Ry))
                S_fock[:, i, j] += (-V_val * res["chi_avg"][s_idx]) * phase_m
                S_fock[:, 4 + j, 4 + i] += (+V_val * res["chi_avg"][s_idx]) * np.conj(phase_m)
    G_k_sum = np.zeros((Nk, 8, 8), dtype=np.complex128)
    for _ in range(25 if len(inter_map) > 0 else 1):
        H_tot = H_nambu + S_fock
        ev, evec = np.linalg.eigh(H_tot + S_inf[None, :, :])
        ws_ = -0.5 * np.tanh(0.5 * beta_use * ev) + np.sum(
            w_quad[:, None, None] * (2.0 * ev[None, :, :]) / (w_all2[:, None, None] + ev[None, :, :] ** 2), axis=0
        )
        G_k_sum = np.einsum("kai,ki,kbi->kab", evec, ws_, evec.conj())
        for s in range(0, Nw_all, 24):
            e = min(Nw_all, s + 24)
            Gc = np.linalg.inv((1j * iwn_all[s:e])[:, None, None, None] * I8 - H_tot[None, :, :, :] - S_site_all[s:e, None, :, :])
            G_k_sum += np.einsum("w,wkab->kab", w_quad[s:e], Gc + np.conj(np.swapaxes(Gc, 2, 3)))
        if len(inter_map) > 0:
            Sf_new, _, _ = eval_inter_fock_c4v(inter_map, kx_f, ky_f, wt_k, G_k_sum, include_anom=allow_anom)
            if np.max(np.abs(Sf_new - S_fock)) < 1e-6:
                S_fock = Sf_new; break
            S_fock = 0.5 * S_fock + 0.5 * Sf_new
    ws, wts = build_sft_omega_quadrature(n_low=n_gl_seg, n_mid=n_gl_seg, n_hi=n_gl_seg)
    V1 = res["V_list"][0] if len(res["V_list"]) > 0 else 0.0
    V2 = res["V_list"][1] if len(res["V_list"]) > 1 else 0.0
    G_K_sft, obs = ed4.solve_impurity_T0(params, res["t_c"], mu, res["U"], V1, V2, ws, v0_guess=res["obs"]["psi0"])
    S_site_sft = sigma_K_to_site(sigma_K_from_imp(G_K_sft, bath_hyb_K(params, ws), res["t_c_K"], mu, ws))
    bath_abs = abs(params[0]) + abs(params[2]) + 2.0 * abs(params[4])
    return compute_omega_sft_from_imp(G_K_sft, S_site_sft, obs["E0"], bath_abs, mu, ws, wts, H_nambu + S_fock, wt_k, S_fock, G_k_sum)


# ==============================================================================
# 4. Exact C4v CDMFT, Converged Stiffness (128x64), c-Axis (32x16), & XY/RG
# ==============================================================================
def eval_inter_fock_c4v(inter_map, kx_f, ky_f, wt_k, G_k_sum, include_anom=True):
    Nk = len(kx_f)
    G_ops = [apply_op(G_k_sum, idx, flip_d) for (_, _, _, idx, flip_d) in C4V_OPS]
    S11 = np.zeros((Nk, 4, 4), dtype=np.complex128)
    S22 = np.zeros((Nk, 4, 4), dtype=np.complex128)
    S12 = np.zeros((Nk, 4, 4), dtype=np.complex128)
    chi_sum = np.zeros(9); chi_cnt = np.zeros(9); bond_vec = []
    for (i, j), terms in inter_map.items():
        for Rx, Ry, dx, dy, V_val, s_idx in terms:
            chi_up = 0.0j; chi_dn = 0.0j; f_ij = 0.0j
            for g_i, (swap, sx, sy, _, _) in enumerate(C4V_OPS):
                kxg = (ky_f if swap else kx_f) * sx
                kyg = (kx_f if swap else ky_f) * sy
                ph_p = np.exp(+1j * (kxg * Rx + kyg * Ry))
                Gg = G_ops[g_i]
                chi_up += np.sum(wt_k * ph_p * Gg[:, i, j])
                chi_dn -= np.sum(wt_k * np.conj(ph_p) * Gg[:, 4 + j, 4 + i])
                if include_anom:
                    f_ij += np.sum(wt_k * ph_p * Gg[:, i, 4 + j])
            chi_up /= 8.0; chi_dn /= 8.0; f_ij /= 8.0
            bond_vec.extend([chi_up, chi_dn, f_ij])
            phase_p0 = np.exp(+1j * (kx_f * Rx + ky_f * Ry)); phase_m0 = np.conj(phase_p0)
            S11[:, i, j] += (-V_val * chi_up) * phase_m0
            S22[:, j, i] += (+V_val * chi_dn) * phase_p0
            chi_sum[s_idx] += chi_up.real; chi_cnt[s_idx] += 1
            if include_anom:
                S12[:, i, j] += (+V_val * f_ij) * phase_m0
    S_fock = np.zeros((Nk, 8, 8), dtype=np.complex128)
    S_fock[:, :4, :4] = S11; S_fock[:, 4:, 4:] = S22
    S_fock[:, :4, 4:] = S12; S_fock[:, 4:, :4] = np.conj(np.swapaxes(S12, 1, 2))
    return S_fock, np.divide(chi_sum, np.maximum(chi_cnt, 1)), np.array(bond_vec, dtype=np.complex128)


def solve_extended_cdmft_c4v(ed, t_list, U, V_list, mu, T=0.0, include_inter_fock=True,
                             include_anom_fock=True, allow_sc=True, params_init=None,
                             chi_init=None, max_iter=35, min_iter=4, mix=0.55, tol=2.0e-4, Nk_dmft=24):
    """Exact C4v-symmetrized 2x2 extended-Hubbard CDMFT (Nk_dmft=24 uses only 78 irred. k-pts)."""
    V1 = V_list[0] if len(V_list) > 0 else 0.0
    V2 = V_list[1] if len(V_list) > 1 else 0.0
    hop_terms = build_hop_terms(t_list)
    inter_map = build_inter_V_terms(V_list) if (include_inter_fock and any(abs(v) > 1e-12 for v in V_list)) else {}
    kx_f, ky_f, wt_k = make_c4v_irred_grid(Nk_dmft)
    Hk_bare, _ = eval_Hk_vk_I(hop_terms, kx_f, ky_f, Ax=0.0)
    tc_8 = np.zeros((8, 8), dtype=np.complex128); tc_8[:4, :4] = np.einsum("k,kab->ab", wt_k, Hk_bare)
    t_c = symmetrize_Gloc_c4v(tc_8)[:4, :4].real
    t_c_K = np.diag(U_K @ t_c @ U_K.T)
    Nk = len(kx_f)
    beta_use = (1.0 / T) if T > 1e-6 else 50.0
    if T > 1e-6:
        iwn_all, w_quad, n_ex = build_matsubara_quadrature(beta_use, w_cut=3.0, n_gl=14, n_min=10)
    else:
        iwn_all, w_quad, n_ex = build_matsubara_quadrature(beta_use, w_cut=6.5, n_gl=16, n_min=32)
    iwn = iwn_all[:n_ex]; iwn_aug = np.append(iwn_all, 1000.0); Nw_all = len(iwn_all); w_all2 = iwn_all ** 2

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
    H_nambu[:, :4, :4] = Hk_bare - mu * I4; H_nambu[:, 4:, 4:] = -Hk_bare + mu * I4
    chi_avg = np.zeros(9); bond_vec = None; diff = 1.0; df_fock = 0.0; zero_sc_streak = 0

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
        S_site_all = S_site_aug[:-1]; S_inf = S_site_aug[-1].real.astype(np.complex128)

        n_fock_in = (6 if (it == 0 and params_init is not None) else 1) if len(inter_map) > 0 else 1
        for fi_it in range(n_fock_in):
            H_tot_lat = H_nambu + S_fock
            G_loc = np.zeros((n_ex, 8, 8), dtype=np.complex128)
            if len(inter_map) > 0:
                H_eff = H_tot_lat + S_inf[None, :, :]
                ev, evec = np.linalg.eigh(H_eff)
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
                    G_loc[s:e_loc] = symmetrize_Gloc_c4v(np.einsum("k,wkab->wab", wt_k, G_chunk[: e_loc - s]))
                if len(inter_map) > 0:
                    G_k_sum += np.einsum("w,wkab->kab", w_quad[s:e], G_chunk + np.conj(np.swapaxes(G_chunk, 2, 3)))

            if len(inter_map) > 0:
                S_fock_new, chi_avg, bond_vec = eval_inter_fock_c4v(inter_map, kx_f, ky_f, wt_k, G_k_sum, include_anom=include_anom_fock)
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
        z = 1j * iwn; det_l = Gloc_K["X11"] * Gloc_K["X22"] - Gloc_K["X12"] ** 2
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
        "chi_avg": chi_avg, "bond_vec": bond_vec, "t_c": t_c, "t_c_K": t_c_K, "hop_terms": hop_terms,
        "inter_map": inter_map, "U": U, "V_list": V_list, "include_inter_fock": len(inter_map) > 0,
        "include_anom_fock": include_anom_fock, "Z_an": Z_an, "Delta_sc": Z_an * abs(Sig_an_0),
    }


def compute_stiffness_converged(ed, res, beta_eval=80.0, w_cut=2.0, n_gl=14, Nk_x=128, Nk_y=64, Ax=0.01,
                                compute_bubble=True, use_sym=True, S_override=None):
    """Exact ky/kx-symmetrized stiffness with BLAS phase-cached Anderson Fock convergence (< 2e-6)."""
    T = res["T"]; mu = res["mu"]
    beta_e = (1.0 / T) if T > 1e-6 else beta_eval
    if S_override is not None:
        iwn_all, w_quad, S_site, S_inf = S_override
    else:
        iwn_all, w_quad, _ = build_matsubara_quadrature(beta_e, w_cut=w_cut, n_gl=n_gl, n_min=20)
        iwn_aug = np.append(iwn_all, 1000.0)
        V1 = res["V_list"][0] if len(res["V_list"]) > 0 else 0.0
        V2 = res["V_list"][1] if len(res["V_list"]) > 1 else 0.0
        if T > 1e-6:
            G_K_aug, _ = ed.solve_impurity_finite_T(res["params"], res["t_c"], mu, res["U"], V1, V2, iwn_aug, T=T, w_cut=4e-4)
        else:
            G_K_aug, _ = ed.solve_impurity_T0(res["params"], res["t_c"], mu, res["U"], V1, V2, iwn_aug, v0_guess=res["obs"]["psi0"])
        S_site_aug = sigma_K_to_site(sigma_K_from_imp(G_K_aug, bath_hyb_K(res["params"], iwn_aug), res["t_c_K"], mu, iwn_aug))
        S_site = S_site_aug[:-1]; S_inf = S_site_aug[-1].real.astype(np.complex128)
    Nw_e = len(iwn_all); w_all2 = iwn_all ** 2
    I4 = np.eye(4); I8 = np.eye(8, dtype=np.complex128)
    has_fock = res["include_inter_fock"] and len(res["inter_map"]) > 0
    inc_a = res["include_anom_fock"]

    bond_meta = []
    if has_fock:
        for (i, j), terms in res["inter_map"].items():
            for Rx, Ry, dx, dy, V_val, s_idx in terms:
                bond_meta.append((i, j, Rx, Ry, V_val, s_idx))
    Nb_meta = len(bond_meta)

    def make_phase_cache(kx_f, ky_f, sym_mode):
        uniq_R = sorted(set((Rx, Ry) for (_, _, Rx, Ry, _, _) in bond_meta))
        r_to_idx = {R: idx for idx, R in enumerate(uniq_R)}
        b_ridx = np.array([r_to_idx[(Rx, Ry)] for (_, _, Rx, Ry, _, _) in bond_meta], dtype=np.int32)
        b_i = np.array([b[0] for b in bond_meta], dtype=np.int32)
        b_j = np.array([b[1] for b in bond_meta], dtype=np.int32)
        b_V = np.array([b[4] for b in bond_meta], dtype=np.float64)
        R_arr = np.array(uniq_R, dtype=np.float64)
        ph_p0 = np.exp(+1j * (R_arr[:, 0:1] * kx_f[None, :] + R_arr[:, 1:2] * ky_f[None, :]))
        ph_m0 = np.conj(ph_p0)
        signs = [(1, 1), (-1, 1), (1, -1), (-1, -1)] if sym_mode == "quad" else ([(1, 1), (1, -1)] if sym_mode == "halfy" else [(1, 1)])
        ph_sym = [np.exp(+1j * (sx * R_arr[:, 0:1] * kx_f[None, :] + sy * R_arr[:, 1:2] * ky_f[None, :])) for sx, sy in signs]
        return b_ridx, b_i, b_j, b_V, ph_p0, ph_m0, ph_sym

    def eval_bonds_from_G(G_k_sum, sym_mode, cache):
        b_ridx, b_i, b_j, _, _, _, ph_sym = cache
        if sym_mode == "quad":
            G_list = [G_k_sum, apply_op(G_k_sum, PX_IDX), apply_op(G_k_sum, PY_IDX), apply_op(apply_op(G_k_sum, PX_IDX), PY_IDX)]
        elif sym_mode == "halfy":
            G_list = [G_k_sum, apply_op(G_k_sum, PY_IDX)]
        else:
            G_list = [G_k_sum]
        Nk = G_k_sum.shape[0]; inv_n = 1.0 / (len(G_list) * Nk)
        Nu = ph_sym[0].shape[0]
        F_p = np.zeros((Nu, 8, 8), dtype=np.complex128)
        F_m = np.zeros((Nu, 8, 8), dtype=np.complex128)
        for ph_g, Gg in zip(ph_sym, G_list):
            Gm = Gg.reshape(Nk, 64)
            F_p += (ph_g @ Gm).reshape(Nu, 8, 8)
            F_m += (np.conj(ph_g) @ Gm).reshape(Nu, 8, 8)
        F_p *= inv_n; F_m *= inv_n
        vec = np.empty(3 * Nb_meta, dtype=np.complex128)
        vec[0::3] = F_p[b_ridx, b_i, b_j]
        vec[1::3] = -F_m[b_ridx, 4 + b_j, 4 + b_i]
        vec[2::3] = F_p[b_ridx, b_i, 4 + b_j] if inc_a else 0.0
        return vec

    def fock_from_vec(vec, cache):
        b_ridx, b_i, b_j, b_V, ph_p0, ph_m0, _ = cache
        Nu, Nk = ph_p0.shape
        C11 = np.zeros((Nu, 4, 4), dtype=np.complex128)
        C22 = np.zeros((Nu, 4, 4), dtype=np.complex128)
        np.add.at(C11, (b_ridx, b_i, b_j), -b_V * vec[0::3])
        np.add.at(C22, (b_ridx, b_j, b_i), +b_V * vec[1::3])
        Sf = np.zeros((Nk, 8, 8), dtype=np.complex128)
        Sf[:, :4, :4] = (ph_m0.T @ C11.reshape(Nu, 16)).reshape(Nk, 4, 4)
        Sf[:, 4:, 4:] = (ph_p0.T @ C22.reshape(Nu, 16)).reshape(Nk, 4, 4)
        if inc_a:
            C12 = np.zeros((Nu, 4, 4), dtype=np.complex128)
            np.add.at(C12, (b_ridx, b_i, b_j), +b_V * vec[2::3])
            S12 = (ph_m0.T @ C12.reshape(Nu, 16)).reshape(Nk, 4, 4)
            Sf[:, :4, 4:] = S12
            Sf[:, 4:, :4] = np.conj(np.swapaxes(S12, 1, 2))
        return Sf

    def solve_grid(A_val, mode, kx_f, ky_f, sym_mode, vec_init, max_iter=10):
        Nk = len(kx_f)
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

        cache = make_phase_cache(kx_f, ky_f, sym_mode) if has_fock else None
        vec = vec_init.copy() if (has_fock and vec_init is not None) else None
        xs_hist, fs_hist = [], []
        n_it = max_iter if has_fock else 1
        for fit in range(n_it):
            S_fock_A = fock_from_vec(vec, cache) if has_fock else np.zeros((Nk, 8, 8), dtype=np.complex128)
            H_eff = H_nambu + S_fock_A + Sig_inf_A[None, :, :]
            ev, evec = np.linalg.eigh(H_eff)
            w_spec = -0.5 * np.tanh(0.5 * beta_e * ev) + np.sum(
                w_quad[:, None, None] * (2.0 * ev[None, :, :]) / (w_all2[:, None, None] + ev[None, :, :] ** 2), axis=0
            )
            G_k_sum = np.einsum("kai,ki,kbi->kab", evec, w_spec, evec.conj())
            H_tot_A = H_nambu + S_fock_A
            for s in range(0, Nw_e, 16):
                e = min(Nw_e, s + 16)
                G_chunk = np.linalg.inv((1j * iwn_all[s:e])[:, None, None, None] * I8 - H_tot_A[None, :, :, :] - Sig_A[s:e, None, :, :])
                G_k_sum += np.einsum("w,wkab->kab", w_quad[s:e], G_chunk + np.conj(np.swapaxes(G_chunk, 2, 3)))
            if not has_fock:
                break
            vec_new = eval_bonds_from_G(G_k_sum, sym_mode, cache)
            r_vec = vec_new - vec
            err = float(np.max(np.abs(r_vec)))
            if err < 2e-6 and (fit >= 1 or (A_val == 0.0 and err < 1e-6)):
                vec = vec_new; break
            xs_hist.append(vec.copy()); fs_hist.append(r_vec.copy())
            if len(xs_hist) > 4:
                xs_hist.pop(0); fs_hist.pop(0)
            if len(xs_hist) >= 2:
                m_h = len(xs_hist) - 1
                dF = np.column_stack([np.concatenate([(fs_hist[k+1]-fs_hist[k]).real, (fs_hist[k+1]-fs_hist[k]).imag]) for k in range(m_h)])
                dX = np.column_stack([np.concatenate([(xs_hist[k+1]-xs_hist[k]).real, (xs_hist[k+1]-xs_hist[k]).imag]) for k in range(m_h)])
                f_cur = np.concatenate([r_vec.real, r_vec.imag])
                gam, _, _, _ = np.linalg.lstsq(dF, f_cur, rcond=1e-10)
                x_cur = np.concatenate([vec.real, vec.imag])
                x_nxt = x_cur + 0.85 * f_cur - (dX + 0.85 * dF) @ gam
                half_n = len(vec)
                vec = x_nxt[:half_n] + 1j * x_nxt[half_n:]
            else:
                vec = 0.25 * vec + 0.75 * vec_new
        return float(np.einsum("kab,kba->", V_op, G_k_sum).real / (4.0 * Nk)), G_k_sum, vec

    vec0_init = None
    if has_fock:
        if res.get("bond_vec") is not None:
            vec0_init = res["bond_vec"].copy()
        else:
            v0 = []
            for (i, j, Rx, Ry, V_val, s_idx) in bond_meta:
                c0 = res["chi_avg"][s_idx]; v0.extend([c0, c0, 0.0])
            vec0_init = np.array(v0, dtype=np.complex128)

    if use_sym:
        kx_q = np.linspace(0.0, np.pi / 2, Nk_x // 2, endpoint=False) + 0.5 * np.pi / Nk_x
        ky_q = np.linspace(0.0, np.pi / 2, Nk_y // 2, endpoint=False) + 0.5 * np.pi / Nk_y
        kxg, kyg = np.meshgrid(kx_q, ky_q, indexing="ij")
        _, G_sum_0, vec_0 = solve_grid(0.0, "twist", kxg.ravel(), kyg.ravel(), "quad", vec0_init, max_iter=8)
        G_loc_raw = np.mean(G_sum_0, axis=0)
        G_loc_0 = 0.25 * (G_loc_raw + apply_op(G_loc_raw, PX_IDX) + apply_op(G_loc_raw, PY_IDX) + apply_op(apply_op(G_loc_raw, PX_IDX), PY_IDX))
        F_inter = float(4.0 * np.sqrt(2.0) * abs(0.5 * (np.mean(np.exp(-2j * kxg.ravel()) * G_sum_0[:, 1, 4]).real
                                                        + np.mean(np.exp(+2j * kxg.ravel()) * apply_op(G_sum_0, PX_IDX)[:, 1, 4]).real)))
        kx_1d = np.linspace(-np.pi / 2, np.pi / 2, Nk_x, endpoint=False) + 0.5 * np.pi / Nk_x
        kxh, kyh = np.meshgrid(kx_1d, ky_q, indexing="ij")
        kxh_f, kyh_f = kxh.ravel(), kyh.ravel()
        sm_A = "halfy"
    else:
        kx_1d = np.linspace(-np.pi / 2, np.pi / 2, Nk_x, endpoint=False) + 0.5 * np.pi / Nk_x
        ky_1d = np.linspace(-np.pi / 2, np.pi / 2, Nk_y, endpoint=False) + 0.5 * np.pi / Nk_y
        kxh, kyh = np.meshgrid(kx_1d, ky_1d, indexing="ij")
        kxh_f, kyh_f = kxh.ravel(), kyh.ravel()
        _, G_sum_0, vec_0 = solve_grid(0.0, "twist", kxh_f, kyh_f, "full", vec0_init, max_iter=8)
        G_loc_0 = np.mean(G_sum_0, axis=0)
        F_inter = float(4.0 * np.sqrt(2.0) * abs(np.mean(np.exp(-2j * kxh_f) * G_sum_0[:, 1, 4]).real))
        sm_A = "full"

    n_latt = float(1.0 + 0.25 * (np.trace(G_loc_0[:4, :4]).real - np.trace(G_loc_0[4:, 4:]).real))
    F_intra = float(4.0 * np.sqrt(2.0) * abs(G_loc_0[0, 5].real))
    mfi_A = 10 if abs(res["params"][6]) > 1e-4 else 12
    J_tw, _, _ = solve_grid(Ax, "twist", kxh_f, kyh_f, sm_A, vec_0, max_iter=mfi_A)
    Ds_bu = np.nan
    if compute_bubble:
        J_bu, _, _ = solve_grid(Ax, "bubble", kxh_f, kyh_f, sm_A, vec_0, max_iter=mfi_A)
        Ds_bu = J_bu / Ax
    return {
        "p_lat": 1.0 - n_latt, "p_imp": 1.0 - res["obs"]["n"],
        "F_imp": float(4.0 * np.sqrt(2.0) * abs(res["obs"]["bond_x"])),
        "F_intra": F_intra, "F_inter": F_inter, "Ds_twist": J_tw / Ax, "Ds_bubble": Ds_bu,
        "S_site": S_site, "S_inf": S_inf, "iwn": iwn_all, "w_quad": w_quad, "beta_e": beta_e,
        "vec_0": vec_0, "bond_meta": bond_meta,
    }


def compute_c_axis_c4v(res, obs_stiff, t_perp_list, geometry="infinite", Nk_xy=32, Nk_z=16, Az=0.01):
    """Exact C4v-symmetrized c-axis superfluid stiffness (Nk_xy=32 uses only 136 irred. k-pts)."""
    if not t_perp_list or max(abs(x) for x in t_perp_list) < 1e-12:
        return 0.0
    mu = res["mu"]; beta_e = obs_stiff["beta_e"]
    iwn = obs_stiff["iwn"]; w_quad = obs_stiff["w_quad"]; Nw_e = len(iwn); w2 = iwn ** 2
    S_site = obs_stiff["S_site"]; S_inf = obs_stiff["S_inf"]
    kx_f, ky_f, wt_k = make_c4v_irred_grid(Nk_xy)
    Nk = len(kx_f)
    Hk_bare, _ = eval_Hk_vk_I(res["hop_terms"], kx_f, ky_f, Ax=0.0)
    H_perp = eval_interlayer_Hk(t_perp_list, kx_f, ky_f)

    S_fock_xy = np.zeros((Nk, 8, 8), dtype=np.complex128)
    if res["include_inter_fock"] and len(res["inter_map"]) > 0 and obs_stiff.get("vec_0") is not None:
        vec0 = obs_stiff["vec_0"]
        for idx_b, (i, j, Rx, Ry, V_val, s_idx) in enumerate(obs_stiff["bond_meta"]):
            cu, cd, fi = vec0[3*idx_b], vec0[3*idx_b+1], vec0[3*idx_b+2]
            ph_p = np.exp(+1j * (kx_f * Rx + ky_f * Ry)); ph_m = np.conj(ph_p)
            S_fock_xy[:, i, j] += (-V_val * cu) * ph_m
            S_fock_xy[:, 4 + j, 4 + i] += (+V_val * cd) * ph_p
            if res["include_anom_fock"]:
                S_fock_xy[:, i, 4 + j] += (+V_val * fi) * ph_m
        S_fock_xy[:, 4:, :4] = np.conj(np.swapaxes(S_fock_xy[:, :4, 4:], 1, 2))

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
            J_tot += float(np.einsum("k,kab,kba->", wt_k, V_z, G_sum).real)
        return (J_tot / (4.0 * Nk_z)) / Az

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
    return float(np.einsum("k,kab,kba->", wt_k, V_z, G_sum).real / 4.0) / Az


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

WARM_NB4 = [-0.022622, 0.232846, 0.519952, 0.578148, 0.279343, 0.464086, 0.312727]
WARM_NB5 = [-0.269044, 0.514332, 0.143902, 0.3423, 0.478978, 0.602008, 0.264228, 0.480478, 0.283286]
WARM_NB6_V2 = {
    'Bi2212|MottVM0|7.85': {'p': [-0.42264823, 0.7135441, 0.886515, 1.458e-05, 1.80947725, 0.50906705, 0.0, -0.3356343, 0.60883852, 0.0], 'c': [0.05620683, -0.01627458, 0.00917938, -0.00636573, 0.0007166, -0.00313115, -0.00012055, 0.00088894, 6.428e-05]},
    'Bi2212|MottVM0|8.00': {'p': [-0.60507238, 0.75474748, 0.886515, 1.5e-05, 2.39564383, 0.65507892, 0.0, -0.52734463, 0.67047466, 0.0], 'c': [0.05624444, -0.01627371, 0.00916498, -0.00636058, 0.00067229, -0.0031083, -0.00014843, 0.00088472, 7.184e-05]},
    'Bi2212|MottVM0|8.05': {'p': [-0.66865165, 0.76479342, 0.886515, 1.5e-05, 2.57248624, 0.69722233, 0.0, -0.59783565, 0.6879934, 0.0], 'c': [0.05626545, -0.01627142, 0.00916909, -0.00636454, 0.00066664, -0.00310297, -0.00015472, 0.00088402, 7.341e-05]},
    'Bi2212|MottVM0|8.10': {'p': [-0.73161536, 0.77292132, 0.886515, 1.5e-05, 2.73847216, 0.73614404, 0.0, -0.66947946, 0.70385024, 0.0], 'c': [0.05627538, -0.01626685, 0.00917128, -0.00636593, 0.00066142, -0.0030982, -0.0001596, 0.00088286, 7.461e-05]},
    'Bi2212|MottVM0|8.13': {'p': [-0.76874137, 0.77694399, 0.886515, 1.5e-05, 2.8325064, 0.75804977, 0.0, -0.71263637, 0.71262568, 0.0], 'c': [0.05627772, -0.01626344, 0.009172, -0.006366, 0.00065851, -0.00309561, -0.00016202, 0.00088206, 7.519e-05]},
    'Bi2212|MottVM0|8.15': {'p': [-0.79333325, 0.7793195, 0.886515, 1.5e-05, 2.89296128, 0.77214052, 0.0, -0.74161519, 0.71822808, 0.0], 'c': [0.05627834, -0.016261, 0.00917237, -0.00636588, 0.00065667, -0.00309399, -0.00016349, 0.00088152, 7.554e-05]},
    'Bi2212|MottVM0|8.16': {'p': [-0.80546892, 0.78040423, 0.886515, 1.5e-05, 2.92232923, 0.77898987, 0.0, -0.75602353, 0.72093078, 0.0], 'c': [0.05627837, -0.01625974, 0.00917251, -0.00636576, 0.00065578, -0.00309321, -0.00016418, 0.00088125, 7.57e-05]},
    'Bi2212|MottVM0|8.17': {'p': [-0.81757059, 0.78143508, 0.886515, 1.5e-05, 2.95128204, 0.78575143, 0.0, -0.77047646, 0.72359372, 0.0], 'c': [0.05627829, -0.01625846, 0.00917265, -0.00636564, 0.00065491, -0.00309246, -0.00016484, 0.00088099, 7.586e-05]},
    'Bi2212|MottVM0|8.20': {'p': [-0.85343078, 0.78418117, 0.886515, 1.5e-05, 3.03508186, 0.80539498, 0.0, -0.81376756, 0.73128084, 0.0], 'c': [0.05627741, -0.01625457, 0.00917301, -0.00636519, 0.00065242, -0.00309032, -0.0001667, 0.00088021, 7.629e-05]},
    'Bi2212|NORM_neg|8.00': {'p': [-0.25246896, 0.62327844, -0.20230939, 0.46460805, 1.50771909, 0.45150754, 0.0, -0.25414676, 0.54900346, 0.0], 'c': [0.05766554, -0.01588019, 0.01039083, -0.0065199, -0.00028323, -0.00337314, -0.00015248, 0.0010892, 0.00010604]},
    'Bi2212|NORM_neg|8.05': {'p': [-0.3101028, 0.64705499, -0.23270755, 0.47143369, 1.73702454, 0.50294872, 0.0, -0.30231321, 0.57057776, 0.0], 'c': [0.05656446, -0.01612202, 0.00950247, -0.00642052, 0.00041858, -0.00322714, -0.0001481, 0.0009546, 8.428e-05]},
    'Bi2212|NORM_neg|8.10': {'p': [-0.36947453, 0.6679339, -0.26541696, 0.47482691, 1.92900859, 0.55230521, 0.0, -0.35680441, 0.59173261, 0.0], 'c': [0.05631593, -0.01620565, 0.00925613, -0.00640672, 0.00061765, -0.00317913, -0.00015619, 0.00091636, 8.024e-05]},
    'Bi2212|NORM_neg|8.15': {'p': [-0.43336126, 0.68710303, -0.30020091, 0.4755385, 2.10913355, 0.59978414, 0.0, -0.41822084, 0.61263079, 0.0], 'c': [0.05632101, -0.01623849, 0.00920726, -0.00641809, 0.00066383, -0.00316325, -0.00016647, 0.00090898, 8.12e-05]},
    'Bi2212|NORM_neg|8.20': {'p': [-0.50195006, 0.70446158, -0.33635605, 0.47375044, 2.2856766, 0.64545644, 0.0, -0.48637147, 0.63307271, 0.0], 'c': [0.0563752, -0.01625426, 0.00920683, -0.00643163, 0.00067006, -0.00315578, -0.00017557, 0.00090878, 8.302e-05]},
    'Bi2212|SC_pos|7.65': {'p': [-0.22453835, 0.54091842, 0.47452298, 0.37358908, 1.00810114, 0.58850292, -0.27501533, -0.34253714, 0.54768903, -0.33935923], 'c': [0.08231173, -0.01937711, 0.01884571, -0.01351055, -0.00013373, -0.00300289, -0.00238622, 0.00376309, 0.00087025]},
    'Bi2212|SC|6.45': {'p': [0.01932956, 0.2907609, 0.43058719, 0.75931942, 0.60363041, 0.82953379, -0.13216837, -0.13907029, 0.35956269, -0.278665], 'c': [0.12236128, -0.01372269, 0.03840856, -0.02179008, -0.00966513, 0.00766218, -0.01097257, 0.00405809, 0.00654929]},
    'Bi2212|SC|7.65': {'p': [-0.05090462, 0.33277018, -0.14909735, 0.28251114, 0.92828742, 0.58842873, 0.27112069, -0.32772784, 0.52588756, 0.35725464], 'c': [0.08638657, -0.01825804, 0.02151776, -0.01421431, -0.00207319, -0.00282743, -0.00290337, 0.00405156, 0.00124269]},
    'Bi2212|SC|7.85': {'p': [-0.2270829, 0.54840111, -0.19951165, 0.34577644, 1.07835082, 0.56905831, 0.25412435, -0.34450065, 0.54879896, 0.29838725], 'c': [0.07669143, -0.0188757, 0.01673529, -0.01204039, 0.00014196, -0.00326294, -0.00176596, 0.00314984, 0.0006097]},
    'Bi2212|SC|8.00': {'p': [-0.35885425, 0.63951344, -0.24832762, 0.40342089, 1.37009786, 0.57762835, 0.21959741, -0.3848907, 0.58013512, 0.22830338], 'c': [0.0677138, -0.01844813, 0.01277928, -0.00983569, 0.00148528, -0.00322408, -0.00096195, 0.00209462, 0.0002509]},
    'Bi2212|SC|8.05': {'p': [-0.39330186, 0.65792776, -0.26663821, 0.42357188, 1.52243106, 0.58507109, 0.19656539, -0.40123836, 0.5915968, 0.19471011], 'c': [0.06471016, -0.01797241, 0.01174531, -0.0089678, 0.00144753, -0.00319839, -0.00071658, 0.00173335, 0.00017576]},
    'Bi2212|SC|8.10': {'p': [-0.42390078, 0.67407571, -0.28598836, 0.44427596, 1.7290027, 0.59621463, 0.16040298, -0.41895514, 0.60367898, 0.15085303], 'c': [0.06150353, -0.01736765, 0.01072181, -0.00801133, 0.00125465, -0.0031735, -0.00048337, 0.00137986, 0.00012178]},
    'Bi2212|SC|8.13': {'p': [-0.44081569, 0.68305888, -0.29815243, 0.45695456, 1.89100144, 0.60505179, 0.1269728, -0.4303809, 0.61118204, 0.11557255], 'c': [0.05944579, -0.01693974, 0.0100991, -0.00738524, 0.00106041, -0.00316252, -0.00034976, 0.00117597, 9.972e-05]},
    'Bi2212|SC|8.15': {'p': [-0.45142727, 0.68880322, -0.30646508, 0.46560705, 2.02079599, 0.61170001, 0.09377049, -0.4381565, 0.61616853, 0.08336793], 'c': [0.05799119, -0.01662137, 0.00967342, -0.0069372, 0.00089144, -0.00315877, -0.00026249, 0.00104428, 8.927e-05]},
    'Bi2212|SC|8.16': {'p': [-0.45658477, 0.69161858, -0.31070666, 0.46997025, 2.09356644, 0.61532079, 0.06959589, -0.44215207, 0.61866268, 0.0611357], 'c': [0.05723969, -0.01645221, 0.00945794, -0.00670397, 0.00079395, -0.00315841, -0.00021969, 0.00098057, 8.538e-05]},
    'Bi2212|SC|8.17': {'p': [-0.46173745, 0.69440715, -0.31503885, 0.47431351, 2.17187907, 0.61918112, 0.02713902, -0.44631171, 0.62116131, 0.02355462], 'c': [0.05647821, -0.01627774, 0.00924258, -0.0064664, 0.00068808, -0.00315929, -0.00017788, 0.00091914, 8.242e-05]},
    'Bi2212|SC|8.20': {'p': [-0.50192252, 0.70446046, -0.33634736, 0.47375844, 2.28568184, 0.64546085, 0.00089902, -0.48635146, 0.63307567, 0.00080728], 'c': [0.05637541, -0.0162543, 0.00920688, -0.00643169, 0.00067008, -0.00315578, -0.00017558, 0.00090879, 8.302e-05]},
    'CaCuO2|NORM_neg|7.65': {'p': [-0.54239128, 0.69761878, -0.24732291, 0.37871296, 2.08391778, 0.73780173, 0.0, -0.43326107, 0.63062663, 0.0], 'c': [0.06646097, -0.01577432, 0.00950766, -0.01015297, 0.00180205, -0.00188185, -0.00120632, 0.00137823, 0.00014883]},
    'CaCuO2|NORM_neg|7.70': {'p': [-0.606087, 0.7092451, -0.27350149, 0.36982818, 2.2085407, 0.77970928, 0.0, -0.50434895, 0.65292676, 0.0], 'c': [0.0665516, -0.01576185, 0.00954326, -0.01015918, 0.00178425, -0.0018672, -0.00121226, 0.00137567, 0.00015048]},
    'CaCuO2|NORM_neg|7.75': {'p': [-0.67463472, 0.71964715, -0.29916157, 0.35782556, 2.3284179, 0.81982754, 0.0, -0.58340419, 0.67489476, 0.0], 'c': [0.06662568, -0.01574836, 0.00957462, -0.01016227, 0.00176823, -0.0018542, -0.00121688, 0.00137263, 0.00015171]},
    'CaCuO2|NORM_neg|7.80': {'p': [-0.74618526, 0.72835039, -0.32284278, 0.34268881, 2.44040312, 0.85751526, 0.0, -0.66889055, 0.69599459, 0.0], 'c': [0.06668713, -0.01573443, 0.00960261, -0.01016341, 0.00175392, -0.00184261, -0.00122053, 0.00136945, 0.00015263]},
    'CaCuO2|NORM|7.35': {'p': [-0.287353, 0.629208, -0.120568, 0.374483, 1.170398, 0.493311, 0.0, -0.181007, 0.515838, 0.0], 'c': [0.06864421, -0.01600154, 0.01016739, -0.0109765, 0.00264195, -0.00179962, -0.00129044, 0.0013936, 0.00011532]},
    'CaCuO2|NORM|7.50': {'p': [-0.39045665, 0.66133029, -0.17608548, 0.38815154, 1.68055086, 0.60871493, 0.0, -0.27346724, 0.56723607, 0.0], 'c': [0.06638092, -0.01573884, 0.0094859, -0.01020257, 0.00198909, -0.00193183, -0.00119627, 0.00136151, 0.00014442]},
    'CaCuO2|NORM|7.60': {'p': [-0.48489122, 0.68536468, -0.22186029, 0.38462153, 1.95580858, 0.69476182, 0.0, -0.37101284, 0.60855826, 0.0], 'c': [0.0663814, -0.01573606, 0.00947778, -0.01017755, 0.00184428, -0.00195022, -0.00121561, 0.0014005, 0.00015875]},
    'CaCuO2|NORM|7.65': {'p': [-0.76747288, 0.74802621, 1.43968457, 0.17315957, 2.44923576, 0.83662072, 0.0, -0.64241462, 0.70282351, 0.0], 'c': [0.06646097, -0.01577432, 0.00950766, -0.01015297, 0.00180205, -0.00188185, -0.00120632, 0.00137823, 0.00014883]},
    'CaCuO2|NORM|7.70': {'p': [-0.82557837, 0.75194562, 1.45961744, 0.24857883, 2.54805637, 0.86984006, 0.0, -0.7185249, 0.71979316, 0.0], 'c': [0.0665516, -0.01576185, 0.00954326, -0.01015918, 0.00178425, -0.0018672, -0.00121226, 0.00137567, 0.00015048]},
    'CaCuO2|NORM|7.75': {'p': [-0.88247747, 0.75436225, 1.47913342, 0.30514156, 2.63337299, 0.89981291, 0.0, -0.79552521, 0.73520497, 0.0], 'c': [0.06662568, -0.01574836, 0.00957462, -0.01016227, 0.00176823, -0.0018542, -0.00121688, 0.00137263, 0.00015171]},
    'CaCuO2|NORM|7.80': {'p': [-0.93758333, 0.75537927, 1.49933345, 0.35210369, 2.7049511, 0.92668522, 0.0, -0.87266889, 0.74914699, 0.0], 'c': [0.06668713, -0.01573443, 0.00960261, -0.01016341, 0.00175392, -0.00184261, -0.00122053, 0.00136945, 0.00015263]},
    'CaCuO2|SC_neg|6.55': {'p': [0.00053737, 0.27396821, 0.54537252, 0.74260853, 0.75739128, 0.80232026, 0.20112227, -0.23532189, 0.45694177, 0.38888142], 'c': [0.12106582, -0.01282003, 0.03183701, -0.02563256, -0.0064657, 0.00645718, -0.01036566, 0.00732856, 0.0056936]},
    'CaCuO2|SC_neg|7.05': {'p': [-0.20354116, 0.48309547, 0.64932121, 0.62123428, 1.02595213, 0.71494117, 0.26442378, -0.3432148, 0.53747736, 0.41367338], 'c': [0.10055605, -0.01690475, 0.02191134, -0.02065982, -0.00021257, 0.00119004, -0.00587266, 0.00599222, 0.00205381]},
    'CaCuO2|SC_neg|7.35': {'p': [-0.41220866, 0.62054054, -0.13165571, 0.21426693, 1.28389905, 0.71179787, 0.2674153, -0.42176387, 0.58416726, 0.37828141], 'c': [0.08848466, -0.01836332, 0.01630459, -0.01778009, 0.0027601, -0.0001349, -0.00398772, 0.00449135, 0.00086396]},
    'CaCuO2|SC_neg|7.50': {'p': [-0.52853421, 0.66434229, -0.20115991, 0.27028702, 1.51985426, 0.72786685, 0.2482057, -0.47852911, 0.61420271, 0.32286372], 'c': [0.08111116, -0.01796161, 0.01370532, -0.01531884, 0.00312132, -0.00073613, -0.0028512, 0.00321995, 0.00037182]},
    'CaCuO2|SC_neg|7.60': {'p': [-0.5951621, 0.68849713, -0.2406651, 0.30381734, 1.75306497, 0.75384638, 0.21184641, -0.52156111, 0.63738298, 0.26160657], 'c': [0.07578741, -0.01734147, 0.01202053, -0.01348464, 0.00295573, -0.00114384, -0.00216721, 0.00241493, 0.00019777]},
    'CaCuO2|SC_neg|7.65': {'p': [-0.62592114, 0.69948843, -0.2604016, 0.32013706, 1.90350055, 0.77237708, 0.18214844, -0.54474419, 0.64990455, 0.21969464], 'c': [0.07304135, -0.01693331, 0.01121729, -0.01252382, 0.00272713, -0.00136103, -0.00185759, 0.00205651, 0.00015772]},
    'CaCuO2|SC_neg|7.70': {'p': [-0.65513997, 0.70982312, -0.28016887, 0.33618603, 2.08385994, 0.79483429, 0.13897578, -0.56900232, 0.66292008, 0.16400502], 'c': [0.0702328, -0.01646014, 0.01044362, -0.0115306, 0.00238838, -0.00159705, -0.00156969, 0.00173925, 0.00014631]},
    'CaCuO2|SC_neg|7.75': {'p': [-0.68336795, 0.71964411, -0.30012236, 0.35188245, 2.30229467, 0.82171009, 0.0586157, -0.59486545, 0.67648011, 0.06780904], 'c': [0.06734336, -0.01591834, 0.0096989, -0.01049671, 0.00192407, -0.00186241, -0.00130265, 0.00147294, 0.00016136]},
    'CaCuO2|SC_neg|7.80': {'p': [-0.74618754, 0.72835042, -0.32284323, 0.34268773, 2.44040007, 0.85751543, 0.00057202, -0.66889282, 0.69599466, 0.00066786], 'c': [0.0667975, -0.01580981, 0.00956286, -0.01029604, 0.00180938, -0.00191415, -0.00125527, 0.00142806, 0.0001679]},
    'CaCuO2|SC_pos|7.35': {'p': [-0.51675016, 0.6558956, 0.78889625, 0.4994377, 1.39434661, 0.71394566, 0.27417663, -0.45849049, 0.6040494, 0.35893682], 'c': [0.08518803, -0.01815435, 0.01519249, -0.01643721, 0.00297555, -0.00030878, -0.0033358, 0.00370681, 0.00050292]},
    'CaCuO2|SC_pos|7.50': {'p': [-0.6471365, 0.70527932, 1.00838293, 0.39667131, 1.76476662, 0.75099302, 0.2282546, -0.53935437, 0.64840115, 0.27113564], 'c': [0.07618641, -0.01735189, 0.01220301, -0.01348537, 0.00297974, -0.00102936, -0.00214924, 0.00236247, 0.00015334]},
    'CaCuO2|SC_pos|7.60': {'p': [-0.72747749, 0.73499936, 1.276837, 0.274067, 2.17831213, 0.8019448, 0.13984178, -0.60364314, 0.68393342, 0.15641133], 'c': [0.06960935, -0.01635659, 0.01031647, -0.01124962, 0.00232685, -0.00158137, -0.00147616, 0.00162747, 0.00011795]},
}
WARM_T0 = {
    'Bi2201_d253|4.95': {'p': [0.040281, 0.288272, 0.461113, 0.817088, 0.316889, 0.71849, 0.181522], 'c': [0.136627, -0.011926, 0.042686, -0.028708, -0.009672, 0.011997, -0.016683, 0.007065, 0.009869]},
    'Bi2201|5.35': {'p': [0.029113, 0.301046, 0.404277, 0.790721, 0.338481, 0.732959, 0.109974], 'c': [0.139698, 0.001057, 0.037894, -0.027768, -0.014726, 0.013018, -0.015672, 0.00558, 0.01212]},
    'Bi2201|5.7': {'p': [0.035529, 0.296031, 0.437464, 0.786228, 0.307784, 0.700331, 0.174509], 'c': [0.137026, -0.005647, 0.038012, -0.028612, -0.011109, 0.01132, -0.015615, 0.00754, 0.010636]},
    'Bi2201|6.05': {'p': [0.036552, 0.289203, 0.500414, 0.777343, 0.315412, 0.672324, 0.241382], 'c': [0.131107, -0.010193, 0.035758, -0.027751, -0.008, 0.008253, -0.013539, 0.008304, 0.008333]},
    'Bi2201|6.4': {'p': [0.023928, 0.264827, 0.555937, 0.73877, 0.331526, 0.632254, 0.295271], 'c': [0.122359, -0.013215, 0.031631, -0.025667, -0.004762, 0.004443, -0.010657, 0.008355, 0.00577]},
    'Bi2201|6.75': {'p': [-0.000721, 0.251816, 0.570769, 0.66699, 0.335161, 0.570897, 0.342147], 'c': [0.111975, -0.015723, 0.027048, -0.023056, -0.001764, 0.001222, -0.007828, 0.007837, 0.003454]},
    'Bi2201|7.45': {'p': [-0.538389, 0.645443, 0.541046, 0.355613, 0.385183, 0.350142, 0.480844], 'c': [0.081996, -0.018862, 0.014118, -0.015452, 0.004458, -0.002039, -0.0028, 0.004125, 0.000273]},
    'Bi2212_NORM|6.15': {'p': [-0.016656, 0.342592, 0.462837, 0.606301, 0.325558, 0.498247, 0.0], 'c': [0.116961, -0.013654, 0.035486, -0.017475, -0.00819, -0.000403, -0.005686, 0.003196, 0.003501]},
    'Bi2212_a095|6.05': {'p': [0.023921, 0.286199, 0.514568, 0.776131, 0.316694, 0.643186, 0.247457], 'c': [0.123172, -0.01546, 0.03938, -0.022836, -0.009135, 0.006848, -0.010694, 0.004838, 0.006215]},
    'Bi2212_a110|7.1': {'p': [0.016656, 0.28291, 0.477953, 0.683586, 0.294194, 0.574385, 0.279077], 'c': [0.111941, -0.016644, 0.032867, -0.019061, -0.006381, 0.002552, -0.007096, 0.004567, 0.003921]},
    'Bi2212|5.25': {'p': [0.022993, 0.289581, 0.433812, 0.829739, 0.38229, 0.73993, 0.009934], 'c': [0.129738, 0.002269, 0.037776, -0.019248, -0.015498, 0.011398, -0.010406, -0.000668, 0.007549]},
    'Bi2212|5.55': {'p': [0.024946, 0.29852, 0.406006, 0.813139, 0.334651, 0.721849, 0.061107], 'c': [0.130468, -0.004188, 0.041195, -0.021527, -0.014116, 0.013007, -0.012687, 0.001093, 0.00824]},
    'Bi2212|6.15': {'p': [0.026129, 0.292112, 0.471906, 0.7848, 0.29812, 0.653258, 0.212554], 'c': [0.124721, -0.014237, 0.040104, -0.022682, -0.009904, 0.008402, -0.011447, 0.004292, 0.006789]},
    'Bi2212|6.45': {'p': [0.01928, 0.282287, 0.510214, 0.736878, 0.312006, 0.612886, 0.266861], 'c': [0.118031, -0.016219, 0.036337, -0.02121, -0.007744, 0.004576, -0.00894, 0.004837, 0.005089]},
    'Bi2212|6.6': {'p': [0.015235, 0.276722, 0.51638, 0.700175, 0.313732, 0.585921, 0.289391], 'c': [0.114196, -0.016914, 0.03424, -0.020304, -0.006635, 0.002804, -0.007706, 0.00499, 0.004241]},
    'Bi2212|6.75': {'p': [0.010997, 0.274838, 0.512519, 0.65606, 0.312374, 0.554919, 0.310575], 'c': [0.110088, -0.017484, 0.032164, -0.01931, -0.005635, 0.001236, -0.006526, 0.005026, 0.003447]},
    'Bi2212|7.05': {'p': [-0.007306, 0.277995, 0.478897, 0.551365, 0.30353, 0.483372, 0.351292], 'c': [0.100658, -0.018383, 0.027782, -0.017106, -0.003843, -0.001377, -0.004384, 0.004864, 0.002113]},
    'Bi2212|7.65': {'p': [-0.117425, 0.424596, -0.240872, 0.371942, 0.288108, 0.306975, 0.444497], 'c': [0.080049, -0.018162, 0.019365, -0.012402, -0.001395, -0.003353, -0.001752, 0.003456, 0.000652]},
    'Bi2212|8.0': {'p': [-0.421511, 0.680403, -0.315433, 0.465894, 0.352632, 0.170535, 0.518534], 'c': [0.062272, -0.0177, 0.011149, -0.008283, 0.001552, -0.003173, -0.000371, 0.001509, 5.6e-05]},
    'CaCuO2_NORM|5.75': {'p': [-0.033749, 0.372026, 0.4908, 0.575933, 0.27543, 0.424387, 0.0], 'c': [0.121382, -0.010636, 0.033413, -0.020662, -0.006938, 0.000905, -0.006454, 0.004499, 0.003013]},
    'CaCuO2_V0|0.7': {'p': [0.022588, 0.262358, 0.448113, 0.746615, 0.30617, 0.618861, 0.104996], 'c': [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]},
    'CaCuO2_V0|1.0': {'p': [0.018888, 0.255598, 0.466659, 0.714954, 0.278694, 0.573685, 0.182762], 'c': [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]},
    'CaCuO2_V0|1.3': {'p': [0.006732, 0.244802, 0.491992, 0.660054, 0.283214, 0.530436, 0.244885], 'c': [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]},
    'CaCuO2_V0|1.6': {'p': [-0.014666, 0.247674, 0.48728, 0.577232, 0.286028, 0.475126, 0.294737], 'c': [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]},
    'CaCuO2_V0|1.9': {'p': [-0.143184, 0.391917, 0.471935, 0.429773, 0.294888, 0.379142, 0.37261], 'c': [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]},
    'CaCuO2_V0|2.2': {'p': [-0.442718, 0.602201, 0.437213, 0.277789, 0.353866, 0.298588, 0.441478], 'c': [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]},
    'CaCuO2_d0|6.35': {'p': [0.018794, 0.270271, 0.559347, 0.753544, 0.327044, 0.608758, 0.278641], 'c': [0.122305, -0.012267, 0.032584, -0.024051, -0.006493, 0.004286, -0.009663, 0.00702, 0.005386]},
    'CaCuO2|4.55': {'p': [0.018153, 0.303213, 0.44997, 0.818055, 0.366759, 0.723908, 0.042681], 'c': [0.141243, 0.012098, 0.036474, -0.025752, -0.022081, 0.015919, -0.012346, 0.001466, 0.013378]},
    'CaCuO2|4.9': {'p': [0.019361, 0.303803, 0.432374, 0.805782, 0.328134, 0.71042, 0.085567], 'c': [0.141246, 0.004949, 0.039526, -0.027275, -0.018759, 0.016713, -0.014617, 0.003252, 0.012396]},
    'CaCuO2|5.5': {'p': [0.019526, 0.295984, 0.451892, 0.781592, 0.272596, 0.652686, 0.193341], 'c': [0.137448, -0.007324, 0.040619, -0.028788, -0.012173, 0.013823, -0.015125, 0.006565, 0.009466]},
    'CaCuO2|5.62': {'p': [0.021522, 0.291455, 0.47466, 0.779139, 0.274955, 0.644975, 0.217226], 'c': [0.135608, -0.00875, 0.039678, -0.028589, -0.011106, 0.012579, -0.014507, 0.006966, 0.008899]},
    'CaCuO2|5.75': {'p': [0.022533, 0.28865, 0.500661, 0.774586, 0.281724, 0.637215, 0.241968], 'c': [0.133247, -0.010071, 0.038499, -0.028164, -0.010003, 0.011194, -0.013669, 0.007221, 0.008172]},
    'CaCuO2|5.95': {'p': [0.01863, 0.279494, 0.538863, 0.760205, 0.29987, 0.624947, 0.276733], 'c': [0.128594, -0.011721, 0.036108, -0.027126, -0.008242, 0.00886, -0.012057, 0.007376, 0.006796]},
    'CaCuO2|6.15': {'p': [0.012103, 0.272441, 0.565947, 0.733354, 0.315292, 0.605276, 0.305831], 'c': [0.123224, -0.01318, 0.033393, -0.025803, -0.006389, 0.006518, -0.010342, 0.00734, 0.005347]},
    'CaCuO2|6.35': {'p': [-0.001365, 0.267907, 0.579529, 0.696444, 0.323337, 0.577496, 0.3308], 'c': [0.117254, -0.014544, 0.030445, -0.024328, -0.004499, 0.00433, -0.008695, 0.007189, 0.004045]},
    'CaCuO2|6.55': {'p': [-0.020555, 0.272961, 0.579627, 0.652042, 0.327992, 0.542842, 0.355786], 'c': [0.11061, -0.015949, 0.027306, -0.02275, -0.002607, 0.002457, -0.007132, 0.006875, 0.002857]},
    'CaCuO2|6.8': {'p': [-0.21781, 0.500432, 0.576883, 0.536012, 0.327624, 0.452686, 0.4131], 'c': [0.099507, -0.017352, 0.022173, -0.019922, 0.000176, 0.000487, -0.005128, 0.005815, 0.001453]},
    'CaCuO2|7.05': {'p': [-0.478559, 0.666614, 0.576721, 0.427136, 0.369657, 0.380558, 0.462469], 'c': [0.087013, -0.018762, 0.016155, -0.016971, 0.00344, -0.000357, -0.003355, 0.004156, 0.000388]},
    'CaCuO2|7.35': {'p': [-0.586474, 0.70394, -0.275658, 0.330745, 0.40607, 0.300099, 0.490771], 'c': [0.076932, -0.018041, 0.012591, -0.01392, 0.003665, -0.001004, -0.002093, 0.002639, 9e-06]},
    'Hg1201|4.55': {'p': [0.015602, 0.307925, 0.406899, 0.747693, 0.336802, 0.681772, 0.100384], 'c': [0.149896, 0.019003, 0.030619, -0.031417, -0.025087, 0.013455, -0.013327, 0.006706, 0.01927]},
    'Hg1201|5.15': {'p': [0.0251, 0.307597, 0.414359, 0.745512, 0.294062, 0.669196, 0.155637], 'c': [0.147594, 0.005492, 0.03605, -0.032757, -0.017269, 0.013898, -0.016561, 0.00916, 0.014816]},
    'Hg1201|5.45': {'p': [0.024088, 0.306881, 0.423754, 0.736901, 0.278297, 0.651699, 0.197329], 'c': [0.145177, -0.000605, 0.037003, -0.032921, -0.013595, 0.012811, -0.016606, 0.010181, 0.012388]},
    'Hg1201|5.7': {'p': [0.021682, 0.288476, 0.464462, 0.73605, 0.280121, 0.639293, 0.235928], 'c': [0.14139, -0.004092, 0.035682, -0.032423, -0.010886, 0.010722, -0.015602, 0.0108, 0.010778]},
    'Hg1201|6.2': {'p': [0.021582, 0.269929, 0.554472, 0.718148, 0.310306, 0.612046, 0.309008], 'c': [0.130468, -0.00925, 0.031472, -0.029817, -0.006315, 0.006148, -0.012224, 0.010577, 0.007089]},
    'Hg1201|6.5': {'p': [-0.004074, 0.257379, 0.588945, 0.684789, 0.328377, 0.580611, 0.345009], 'c': [0.121543, -0.011845, 0.027788, -0.027474, -0.003521, 0.003319, -0.00983, 0.009887, 0.004885]},
    'Hg1201|6.8': {'p': [-0.252111, 0.496063, 0.624413, 0.603569, 0.343925, 0.503895, 0.400687], 'c': [0.108699, -0.014451, 0.022319, -0.023903, -1e-05, 0.00052, -0.007129, 0.008343, 0.002663]},
    'Hg1201|7.1': {'p': [-0.53244, 0.653248, 0.67317, 0.513007, 0.396401, 0.426182, 0.449676], 'c': [0.094857, -0.016342, 0.016497, -0.020023, 0.003079, -0.001006, -0.004684, 0.006097, 0.001004]},
    'Hubbard_2611|1.2': {'p': [0.02059, 0.267274, 0.406693, 0.667282, 0.269593, 0.608038, 0.199167], 'c': [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]},
    'Hubbard_2611|1.4': {'p': [0.008816, 0.261875, 0.435991, 0.629955, 0.288869, 0.582659, 0.247814], 'c': [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]},
    'Hubbard_2611|1.6': {'p': [0.003723, 0.259811, 0.449203, 0.575093, 0.30416, 0.546335, 0.287036], 'c': [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]},
    'Hubbard_2611|1.8': {'p': [-0.011747, 0.261645, 0.442701, 0.508593, 0.309987, 0.501281, 0.317309], 'c': [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]},
    'Hubbard_2611|2.0': {'p': [-0.025399, 0.279034, 0.428608, 0.375259, 0.318152, 0.411574, 0.379717], 'c': [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]},
    'Hubbard_2611|2.3': {'p': [-0.240956, 0.533599, 0.360253, 0.23133, 0.332692, 0.319979, 0.433062], 'c': [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]},
    'ax_08_10|5.8': {'p': [0.020433, 0.307051, 0.458469, 0.800702, 0.245752, 0.651484, 0.213968], 'c': [0.148719, -0.013073, 0.046188, -0.035201, -0.010446, 0.014914, -0.018074, 0.010478, 0.00981]},
    'ax_10_10|6.15': {'p': [0.012103, 0.272441, 0.565949, 0.733355, 0.315294, 0.605278, 0.30583], 'c': [0.123223, -0.01318, 0.033393, -0.025803, -0.006389, 0.006518, -0.010342, 0.00734, 0.005347]},
    'ax_12_00|1.8': {'p': [-0.034906, 0.267563, 0.380151, 0.472879, 0.249065, 0.408945, 0.308722], 'c': [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]},
    'ax_12_06|4.6': {'p': [-0.020282, 0.272469, 0.426805, 0.521136, 0.263478, 0.449317, 0.329399], 'c': [0.100574, -0.016181, 0.024255, -0.018197, -0.001918, 0.001427, -0.005272, 0.005157, 0.001834]},
    'ax_12_10|6.6': {'p': [-0.023782, 0.285997, 0.45478, 0.532471, 0.279813, 0.463728, 0.35928], 'c': [0.10032, -0.015773, 0.023546, -0.018463, -0.001544, 0.000906, -0.005014, 0.005337, 0.001622]},
    'ax_12_12|7.35': {'p': [0.00051, 0.279173, 0.502828, 0.620615, 0.291195, 0.528698, 0.33642], 'c': [0.109129, -0.014167, 0.026925, -0.020666, -0.003375, 0.002655, -0.006668, 0.005893, 0.002752]},
}
WARM_FT = {
    'Bi2201|5.35|0.015': {'p': [0.028817, 0.275338, 0.438914, 0.80642, 0.342534, 0.732433, 0.139205], 'c': [0.139331, 0.000189, 0.038432, -0.028024, -0.014493, 0.013078, -0.015939, 0.005829, 0.01196]},
    'Bi2201|5.35|0.025': {'p': [0.028826, 0.325019, 0.356531, 0.76429, 0.331392, 0.727498, 0.053156], 'c': [0.140107, 0.002897, 0.036415, -0.026813, -0.015062, 0.012468, -0.014721, 0.004789, 0.012057]},
    'Bi2201|5.35|0.035': {'p': [0.037614, 0.374099, 0.240152, 0.683302, 0.245634, 0.679746, 3.9e-05], 'c': [0.143495, -0.001134, 0.039446, -0.028729, -0.01288, 0.013887, -0.016785, 0.00628, 0.011592]},
    'Bi2201|5.7|0.015': {'p': [0.124363, 0.376267, 0.459791, 0.799501, 0.310537, 0.70662, 0.183369], 'c': [0.138056, -0.005945, 0.038618, -0.029233, -0.011024, 0.011657, -0.016122, 0.007945, 0.010924]},
    'Bi2201|5.7|0.025': {'p': [0.031769, 0.322878, 0.372052, 0.757092, 0.28897, 0.69358, 0.135897], 'c': [0.137955, -0.005259, 0.038137, -0.028512, -0.011271, 0.011733, -0.015706, 0.007285, 0.010722]},
    'Bi2201|5.7|0.035': {'p': [0.034748, 0.374027, 0.176676, 0.618326, 0.171921, 0.611898, 0.00014], 'c': [0.142207, -0.008938, 0.039946, -0.029775, -0.009054, 0.01246, -0.016683, 0.00832, 0.010014]},
    'Bi2201|6.05|0.015': {'p': [0.0952, 0.340903, 0.510027, 0.784557, 0.319034, 0.677025, 0.245846], 'c': [0.131748, -0.01037, 0.036155, -0.028058, -0.008037, 0.008511, -0.013745, 0.00844, 0.00842]},
    'Bi2201|6.05|0.025': {'p': [0.032849, 0.313066, 0.459444, 0.764413, 0.299503, 0.668031, 0.222825], 'c': [0.131732, -0.010267, 0.035909, -0.027858, -0.007993, 0.008465, -0.013669, 0.008331, 0.008441]},
    'Bi2201|6.05|0.035': {'p': [0.029897, 0.371652, 0.156095, 0.588675, 0.143114, 0.574541, 0.000633], 'c': [0.138264, -0.012806, 0.037997, -0.029022, -0.00677, 0.010138, -0.015055, 0.0089, 0.008532]},
    'Bi2201|6.4|0.015': {'p': [0.032184, 0.242803, 0.574445, 0.73805, 0.33829, 0.629833, 0.30358], 'c': [0.121912, -0.013107, 0.031495, -0.025539, -0.004726, 0.004301, -0.010566, 0.008305, 0.005671]},
    'Bi2201|6.4|0.025': {'p': [0.021353, 0.2926, 0.533051, 0.735671, 0.322808, 0.631944, 0.285725], 'c': [0.122667, -0.01327, 0.031701, -0.025719, -0.004798, 0.004535, -0.0107, 0.00836, 0.005832]},
    'Bi2201|6.4|0.035': {'p': [0.018729, 0.346284, 0.444083, 0.715175, 0.285047, 0.624037, 0.24959], 'c': [0.123913, -0.013463, 0.032018, -0.02595, -0.004883, 0.004918, -0.010911, 0.008409, 0.006054]},
    'Bi2201|6.4|0.045': {'p': [0.026684, 0.408791, 0.169395, 0.60402, 0.143288, 0.578994, 0.001423], 'c': [0.131559, -0.014257, 0.034269, -0.027042, -0.005169, 0.007066, -0.012471, 0.008561, 0.006985]},
    'Bi2201|6.75|0.015': {'p': [0.00853, 0.218187, 0.588993, 0.6592, 0.339718, 0.563943, 0.351702], 'c': [0.111532, -0.015533, 0.026987, -0.022904, -0.001779, 0.001136, -0.007767, 0.007762, 0.003378]},
    'Bi2201|6.75|0.025': {'p': [-0.007059, 0.284286, 0.55597, 0.662043, 0.328469, 0.567, 0.338359], 'c': [0.111875, -0.015734, 0.026964, -0.022973, -0.00174, 0.001173, -0.00778, 0.007794, 0.003434]},
    'Bi2201|6.75|0.035': {'p': [-0.016954, 0.339245, 0.501885, 0.658732, 0.306961, 0.566435, 0.317336], 'c': [0.112269, -0.01589, 0.026953, -0.023006, -0.001738, 0.001239, -0.007789, 0.007788, 0.003499]},
    'Bi2201|6.75|0.045': {'p': [-0.021229, 0.385284, 0.366718, 0.617325, 0.257128, 0.553961, 0.276867], 'c': [0.113091, -0.015973, 0.027042, -0.023022, -0.001825, 0.00137, -0.007833, 0.007736, 0.003623]},
    'Bi2201|6.75|0.056': {'p': [0.002749, 0.437809, 0.187038, 0.598028, 0.142011, 0.561111, 0.069784], 'c': [0.119462, -0.015437, 0.028532, -0.023508, -0.002844, 0.002704, -0.008792, 0.007528, 0.004608]},
    'Bi2201|7.45|0.015': {'p': [-0.540609, 0.646231, 0.554545, 0.354195, 0.386943, 0.349905, 0.48173], 'c': [0.081973, -0.018866, 0.014108, -0.01545, 0.004467, -0.002041, -0.002796, 0.004123, 0.00027]},
    'Bi2201|7.45|0.025': {'p': [-0.534312, 0.643989, 0.517562, 0.354462, 0.38196, 0.349612, 0.479434], 'c': [0.081996, -0.018853, 0.014121, -0.015447, 0.004449, -0.00204, -0.002801, 0.004124, 0.000275]},
    'Bi2201|7.45|0.035': {'p': [-0.436398, 0.608109, -0.038055, 0.232985, 0.351398, 0.364165, 0.459285], 'c': [0.083996, -0.018877, 0.014853, -0.01612, 0.004221, -0.00204, -0.003145, 0.004564, 0.000465]},
    'Bi2201|7.45|0.045': {'p': [-0.396514, 0.588808, -0.013895, 0.27083, 0.323736, 0.356136, 0.444555], 'c': [0.083972, -0.018699, 0.014933, -0.015959, 0.004006, -0.002089, -0.003103, 0.004503, 0.000477]},
    'Bi2201|7.45|0.056': {'p': [-0.32581, 0.553771, 0.010218, 0.320435, 0.26465, 0.33689, 0.413483], 'c': [0.083806, -0.01841, 0.014968, -0.015582, 0.003644, -0.002239, -0.002975, 0.004358, 0.000486]},
    'Bi2212|5.55|0.015': {'p': [0.023183, 0.271204, 0.428286, 0.821611, 0.329634, 0.716615, 0.095276], 'c': [0.130473, -0.005884, 0.042282, -0.022202, -0.013708, 0.013152, -0.013294, 0.001672, 0.008255]},
    'Bi2212|5.55|0.025': {'p': [0.027879, 0.32303, 0.370001, 0.792785, 0.318295, 0.712151, 6.1e-05], 'c': [0.131174, -0.004562, 0.040713, -0.020925, -0.012974, 0.012548, -0.01223, 0.000859, 0.007469]},
    'Bi2212|6.15|0.015': {'p': [0.034012, 0.270338, 0.503288, 0.790799, 0.310527, 0.65331, 0.230511], 'c': [0.124165, -0.014094, 0.039935, -0.022593, -0.009966, 0.008141, -0.011306, 0.00429, 0.006687]},
    'Bi2212|6.15|0.025': {'p': [0.024665, 0.321113, 0.421663, 0.76919, 0.27785, 0.647916, 0.184949], 'c': [0.125424, -0.014314, 0.040276, -0.022724, -0.00985, 0.008735, -0.0116, 0.00423, 0.006882]},
    'Bi2212|6.15|0.035': {'p': [0.028433, 0.375082, 0.206956, 0.653615, 0.158816, 0.581545, 0.0], 'c': [0.130338, -0.016269, 0.041828, -0.023251, -0.008746, 0.010229, -0.012596, 0.004206, 0.006871]},
    'Bi2212|6.45|0.015': {'p': [0.023713, 0.254825, 0.530231, 0.734175, 0.320363, 0.609195, 0.278203], 'c': [0.117624, -0.016037, 0.036225, -0.021091, -0.007754, 0.004441, -0.008834, 0.004792, 0.004953]},
    'Bi2212|6.45|0.025': {'p': [0.017486, 0.311283, 0.48436, 0.733449, 0.300749, 0.612261, 0.254453], 'c': [0.118349, -0.016336, 0.036402, -0.021261, -0.007734, 0.004676, -0.008996, 0.004842, 0.005169]},
    'Bi2212|6.45|0.035': {'p': [0.016537, 0.365569, 0.363571, 0.701031, 0.243583, 0.597089, 0.196688], 'c': [0.119984, -0.016683, 0.036817, -0.021443, -0.007733, 0.005306, -0.00933, 0.004771, 0.00547]},
    'Bi2212|6.45|0.045': {'p': [0.025269, 0.4145, 0.196816, 0.640673, 0.153754, 0.578904, 0.000771], 'c': [0.125234, -0.017509, 0.038327, -0.021806, -0.00763, 0.007055, -0.010373, 0.0044, 0.005924]},
    'Bi2212|6.6|0.015': {'p': [0.021014, 0.247709, 0.53364, 0.694692, 0.319844, 0.580745, 0.29945], 'c': [0.113867, -0.016718, 0.034161, -0.020206, -0.006639, 0.002718, -0.007638, 0.004954, 0.004137]},
    'Bi2212|6.6|0.025': {'p': [0.012037, 0.307146, 0.495247, 0.699076, 0.304785, 0.586124, 0.279531], 'c': [0.114406, -0.017012, 0.03427, -0.020321, -0.006641, 0.002856, -0.007728, 0.00498, 0.004294]},
    'Bi2212|6.6|0.035': {'p': [0.007695, 0.361741, 0.413661, 0.685842, 0.268192, 0.581283, 0.242527], 'c': [0.115223, -0.017277, 0.034413, -0.020402, -0.006648, 0.003105, -0.007849, 0.004948, 0.004482]},
    'Bi2212|6.6|0.045': {'p': [0.017565, 0.413697, 0.188216, 0.615439, 0.142356, 0.552587, 0.017804], 'c': [0.120809, -0.017904, 0.035758, -0.020577, -0.006811, 0.004848, -0.00882, 0.00442, 0.005174]},
    'Bi2212|6.6|0.056': {'p': [0.022056, 0.4514, 0.210499, 0.656043, 0.163204, 0.595427, 0.000515], 'c': [0.121638, -0.017656, 0.036007, -0.020689, -0.006997, 0.005176, -0.008992, 0.004297, 0.005237]},
    'Bi2212|6.75|0.015': {'p': [0.017611, 0.243992, 0.527462, 0.649122, 0.316443, 0.549335, 0.31975], 'c': [0.109889, -0.01727, 0.032156, -0.019252, -0.005661, 0.001226, -0.006515, 0.004996, 0.003392]},
    'Bi2212|6.75|0.025': {'p': [0.00626, 0.306178, 0.493732, 0.655149, 0.304279, 0.554428, 0.30253], 'c': [0.110194, -0.017565, 0.03214, -0.019294, -0.005628, 0.001236, -0.006516, 0.005012, 0.003471]},
    'Bi2212|6.75|0.035': {'p': [-0.001954, 0.361478, 0.426585, 0.648945, 0.275031, 0.552422, 0.273327], 'c': [0.110634, -0.017818, 0.032127, -0.019306, -0.005603, 0.001303, -0.006539, 0.00499, 0.003587]},
    'Bi2212|6.75|0.045': {'p': [-0.002309, 0.409616, 0.224431, 0.571412, 0.189372, 0.527589, 0.191218], 'c': [0.112409, -0.018034, 0.032318, -0.019171, -0.005665, 0.001641, -0.006669, 0.004722, 0.003849]},
    'Bi2212|6.75|0.056': {'p': [0.010239, 0.4502, 0.198633, 0.626897, 0.148592, 0.566429, 0.00095], 'c': [0.116653, -0.018051, 0.033339, -0.019359, -0.006077, 0.003029, -0.007478, 0.004283, 0.004437]},
    'Bi2212|7.05|0.015': {'p': [0.00281, 0.239731, 0.491371, 0.536764, 0.306045, 0.475097, 0.362024], 'c': [0.100542, -0.018053, 0.027891, -0.017068, -0.003938, -0.001308, -0.004427, 0.004833, 0.002104]},
    'Bi2212|7.05|0.025': {'p': [-0.014251, 0.314264, 0.46, 0.545756, 0.295062, 0.478669, 0.347486], 'c': [0.100628, -0.018376, 0.027729, -0.017035, -0.003847, -0.001399, -0.00435, 0.004827, 0.002104]},
    'Bi2212|7.05|0.035': {'p': [-0.03016, 0.373842, 0.395722, 0.541478, 0.270235, 0.476025, 0.325727], 'c': [0.100677, -0.018637, 0.027536, -0.016953, -0.003759, -0.001478, -0.004272, 0.004789, 0.002117]},
    'Bi2212|7.05|0.045': {'p': [-0.038568, 0.420377, 0.164527, 0.441547, 0.211888, 0.460139, 0.28004], 'c': [0.101165, -0.018687, 0.02746, -0.016745, -0.003855, -0.001534, -0.004202, 0.004607, 0.0022]},
    'Bi2212|7.05|0.056': {'p': [-0.036434, 0.45552, 0.15259, 0.509716, 0.142064, 0.474519, 0.189995], 'c': [0.103031, -0.018734, 0.027548, -0.016476, -0.003957, -0.001207, -0.004336, 0.004268, 0.002458]},
    'Bi2212|7.65|0.015': {'p': [-0.217061, 0.508939, -0.246181, 0.373526, 0.290094, 0.309433, 0.444876], 'c': [0.080401, -0.018217, 0.019459, -0.012427, -0.001464, -0.003361, -0.001756, 0.003471, 0.000657]},
    'Bi2212|7.65|0.025': {'p': [-0.136528, 0.459553, -0.223283, 0.357627, 0.284675, 0.306139, 0.437507], 'c': [0.079492, -0.018648, 0.018739, -0.01227, -0.000977, -0.003506, -0.001578, 0.003385, 0.00056]},
    'Bi2212|7.65|0.035': {'p': [-0.17612, 0.512665, -0.111162, 0.305073, 0.270029, 0.290467, 0.433468], 'c': [0.077901, -0.018908, 0.017736, -0.011893, -0.000418, -0.003567, -0.001374, 0.003191, 0.000454]},
    'Bi2212|7.65|0.045': {'p': [-0.196644, 0.536578, -0.062417, 0.313739, 0.231499, 0.271354, 0.413224], 'c': [0.077069, -0.018887, 0.017223, -0.011493, -0.000304, -0.003634, -0.001207, 0.002995, 0.000401]},
    'Bi2212|7.65|0.056': {'p': [-0.201753, 0.545468, -0.029438, 0.350331, 0.175281, 0.256259, 0.385108], 'c': [0.07722, -0.018765, 0.017131, -0.011178, -0.000467, -0.003694, -0.001123, 0.002842, 0.00042]},
    'Bi2212|8.0|0.015': {'p': [-0.422436, 0.681236, -0.317613, 0.466687, 0.353727, 0.170637, 0.519159], 'c': [0.062246, -0.017712, 0.011123, -0.008284, 0.00158, -0.00317, -0.000371, 0.001507, 5.5e-05]},
    'Bi2212|8.0|0.025': {'p': [-0.419328, 0.678949, -0.311686, 0.46474, 0.350533, 0.16918, 0.517649], 'c': [0.062255, -0.017661, 0.01118, -0.00826, 0.001494, -0.003178, -0.000366, 0.001504, 5.7e-05]},
    'Bi2212|8.0|0.035': {'p': [-0.413689, 0.674888, -0.296243, 0.458548, 0.343518, 0.164913, 0.514252], 'c': [0.062295, -0.017557, 0.011301, -0.008193, 0.001298, -0.003212, -0.000346, 0.001497, 5.8e-05]},
    'Bi2212|8.0|0.045': {'p': [-0.407515, 0.670122, -0.262141, 0.444706, 0.326367, 0.148975, 0.506223], 'c': [0.061934, -0.017326, 0.011305, -0.007941, 0.000994, -0.003288, -0.000276, 0.001441, 5.6e-05]},
    'Bi2212|8.0|0.056': {'p': [-0.396472, 0.663018, -0.208777, 0.42869, 0.277053, 0.090718, 0.485782], 'c': [0.060928, -0.016821, 0.011118, -0.007301, 0.000419, -0.003482, -0.000115, 0.001311, 6.1e-05]},
    'CaCuO2_V0|0.7|0.015': {'p': [0.022688, 0.236872, 0.483966, 0.760104, 0.314592, 0.620616, 0.134444], 'c': [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]},
    'CaCuO2_V0|0.7|0.025': {'p': [0.02403, 0.283288, 0.400473, 0.721155, 0.296005, 0.609516, 0.001148], 'c': [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]},
    'CaCuO2_V0|1.0|0.015': {'p': [0.020051, 0.227073, 0.503223, 0.72325, 0.293675, 0.576577, 0.201895], 'c': [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]},
    'CaCuO2_V0|1.0|0.025': {'p': [0.018867, 0.281697, 0.415221, 0.697592, 0.255595, 0.5642, 0.153679], 'c': [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]},
    'CaCuO2_V0|1.0|0.035': {'p': [0.024666, 0.325409, 0.267957, 0.630881, 0.163417, 0.515137, 0.000524], 'c': [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]},
    'CaCuO2_V0|1.3|0.015': {'p': [0.008906, 0.21434, 0.518616, 0.659236, 0.295494, 0.529149, 0.257582], 'c': [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]},
    'CaCuO2_V0|1.3|0.025': {'p': [0.005073, 0.271916, 0.465585, 0.654003, 0.270735, 0.526745, 0.233846], 'c': [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]},
    'CaCuO2_V0|1.3|0.035': {'p': [0.005871, 0.320995, 0.296476, 0.596118, 0.181154, 0.489177, 0.153464], 'c': [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]},
    'CaCuO2_V0|1.3|0.045': {'p': [0.013487, 0.359608, 0.207905, 0.570859, 0.137791, 0.495744, 0.000669], 'c': [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]},
    'CaCuO2_V0|1.6|0.015': {'p': [-0.006079, 0.213512, 0.512663, 0.567539, 0.295738, 0.46862, 0.308097], 'c': [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]},
    'CaCuO2_V0|1.6|0.025': {'p': [-0.020728, 0.277395, 0.472661, 0.569527, 0.278673, 0.469203, 0.292169], 'c': [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]},
    'CaCuO2_V0|1.6|0.035': {'p': [-0.031113, 0.325355, 0.395621, 0.556259, 0.244033, 0.461585, 0.265425], 'c': [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]},
    'CaCuO2_V0|1.6|0.045': {'p': [-0.028389, 0.362619, 0.185588, 0.478185, 0.15245, 0.436036, 0.183986], 'c': [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]},
    'CaCuO2_V0|1.6|0.056': {'p': [-0.016723, 0.393425, 0.185451, 0.535986, 0.118182, 0.478545, 0.009367], 'c': [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]},
    'CaCuO2_V0|1.9|0.015': {'p': [-0.193796, 0.427465, 0.480443, 0.430277, 0.296571, 0.379695, 0.373478], 'c': [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]},
    'CaCuO2_V0|1.9|0.025': {'p': [-0.11916, 0.377089, 0.440891, 0.43975, 0.286603, 0.384352, 0.360295], 'c': [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]},
    'CaCuO2_V0|1.9|0.035': {'p': [-0.121801, 0.395597, 0.352825, 0.427701, 0.261958, 0.381389, 0.341205], 'c': [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]},
    'CaCuO2_V0|1.9|0.045': {'p': [-0.107443, 0.402432, 0.101892, 0.339542, 0.203222, 0.370407, 0.298716], 'c': [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]},
    'CaCuO2_V0|1.9|0.056': {'p': [-0.096509, 0.41547, 0.118821, 0.413484, 0.132016, 0.378377, 0.236481], 'c': [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]},
    'CaCuO2_V0|2.2|0.015': {'p': [-0.444514, 0.603112, 0.453483, 0.277035, 0.355758, 0.298677, 0.442276], 'c': [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]},
    'CaCuO2_V0|2.2|0.025': {'p': [-0.439222, 0.600419, 0.407768, 0.27581, 0.350361, 0.297936, 0.439955], 'c': [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]},
    'CaCuO2_V0|2.2|0.035': {'p': [-0.308783, 0.536793, -0.052982, 0.231153, 0.30428, 0.303901, 0.410502], 'c': [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]},
    'CaCuO2_V0|2.2|0.045': {'p': [-0.280366, 0.517146, -0.022109, 0.263239, 0.266004, 0.293231, 0.38925], 'c': [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]},
    'CaCuO2_V0|2.2|0.056': {'p': [-0.241386, 0.494552, 0.009013, 0.313485, 0.192325, 0.273972, 0.352315], 'c': [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]},
    'CaCuO2|4.9|0.015': {'p': [0.02, 0.269644, 0.467693, 0.820549, 0.327461, 0.70872, 0.119757], 'c': [0.141071, 0.003693, 0.040242, -0.027815, -0.018281, 0.016698, -0.015289, 0.003818, 0.012382]},
    'CaCuO2|4.9|0.025': {'p': [0.021325, 0.331445, 0.394744, 0.785974, 0.31929, 0.701894, 0.0], 'c': [0.141515, 0.0064, 0.037943, -0.02617, -0.018649, 0.016032, -0.013389, 0.002421, 0.011894]},
    'CaCuO2|5.5|0.015': {'p': [0.020502, 0.262484, 0.495771, 0.796233, 0.290332, 0.658043, 0.218218], 'c': [0.136583, -0.007085, 0.040366, -0.028646, -0.012372, 0.013561, -0.014919, 0.006488, 0.009395]},
    'CaCuO2|5.5|0.025': {'p': [0.018959, 0.328793, 0.378351, 0.749447, 0.2388, 0.634533, 0.148322], 'c': [0.1386, -0.007529, 0.040936, -0.028859, -0.011982, 0.014246, -0.015367, 0.006528, 0.009496]},
    'CaCuO2|5.5|0.035': {'p': [0.02112, 0.382546, 0.177801, 0.607104, 0.125864, 0.553161, 0.0], 'c': [0.142093, -0.011645, 0.042133, -0.02992, -0.009371, 0.01402, -0.015874, 0.00769, 0.008533]},
    'CaCuO2|5.62|0.015': {'p': [0.0226, 0.258018, 0.514418, 0.790286, 0.291208, 0.64936, 0.23689], 'c': [0.134766, -0.008419, 0.039348, -0.028407, -0.011266, 0.012286, -0.01431, 0.006879, 0.008864]},
    'CaCuO2|5.62|0.025': {'p': [0.01993, 0.323687, 0.412134, 0.754501, 0.247072, 0.630887, 0.185215], 'c': [0.136536, -0.009067, 0.039986, -0.028696, -0.010924, 0.012895, -0.014692, 0.006985, 0.008898]},
    'CaCuO2|5.62|0.035': {'p': [0.019601, 0.381991, 0.170911, 0.596971, 0.120442, 0.545149, 0.000344], 'c': [0.140776, -0.012637, 0.041356, -0.029589, -0.008727, 0.013188, -0.015325, 0.007814, 0.008134]},
    'CaCuO2|5.75|0.015': {'p': [0.026178, 0.257217, 0.534513, 0.78218, 0.294703, 0.639792, 0.257264], 'c': [0.132527, -0.009765, 0.038184, -0.028005, -0.01009, 0.010923, -0.013529, 0.007165, 0.008163]},
    'CaCuO2|5.75|0.025': {'p': [0.020376, 0.319702, 0.452062, 0.758159, 0.261061, 0.628338, 0.219878], 'c': [0.133939, -0.010334, 0.038738, -0.028267, -0.009894, 0.01143, -0.01379, 0.007247, 0.008173]},
    'CaCuO2|5.75|0.035': {'p': [0.017617, 0.381415, 0.165064, 0.586837, 0.115454, 0.5364, 0.00051], 'c': [0.138991, -0.013511, 0.040327, -0.029103, -0.008069, 0.012206, -0.014625, 0.007869, 0.007681]},
    'CaCuO2|5.95|0.015': {'p': [0.027327, 0.252013, 0.564374, 0.763012, 0.310227, 0.625206, 0.288159], 'c': [0.127999, -0.011498, 0.035878, -0.026975, -0.008265, 0.008654, -0.011945, 0.007317, 0.006733]},
    'CaCuO2|5.95|0.025': {'p': [0.015384, 0.31045, 0.506238, 0.751969, 0.285816, 0.620748, 0.262862], 'c': [0.129055, -0.011884, 0.036246, -0.0272, -0.008207, 0.008998, -0.012123, 0.007396, 0.006834]},
    'CaCuO2|5.95|0.035': {'p': [0.013137, 0.376401, 0.204132, 0.598856, 0.139833, 0.537339, 0.123177], 'c': [0.133809, -0.013844, 0.037812, -0.027906, -0.00738, 0.01014, -0.013015, 0.007731, 0.00693]},
    'CaCuO2|5.95|0.045': {'p': [0.016521, 0.422932, 0.178573, 0.611351, 0.129123, 0.568189, 0.000785], 'c': [0.136127, -0.01378, 0.038418, -0.02821, -0.00758, 0.010815, -0.013448, 0.007676, 0.007186]},
    'CaCuO2|6.15|0.015': {'p': [0.020324, 0.243982, 0.587501, 0.732193, 0.324648, 0.603442, 0.315362], 'c': [0.122664, -0.012973, 0.033228, -0.02562, -0.006404, 0.006359, -0.010224, 0.007243, 0.005236]},
    'CaCuO2|6.15|0.025': {'p': [0.007781, 0.302974, 0.543209, 0.729172, 0.304937, 0.602973, 0.296713], 'c': [0.123479, -0.013272, 0.033427, -0.025838, -0.006373, 0.00657, -0.010371, 0.007355, 0.005393]},
    'CaCuO2|6.15|0.035': {'p': [0.002524, 0.3602, 0.447485, 0.70656, 0.258837, 0.589063, 0.257727], 'c': [0.124774, -0.013626, 0.033773, -0.026062, -0.006352, 0.006936, -0.010578, 0.007428, 0.00558]},
    'CaCuO2|6.15|0.045': {'p': [0.009038, 0.420995, 0.174452, 0.594955, 0.1212, 0.549634, 0.003198], 'c': [0.131355, -0.014595, 0.035803, -0.026852, -0.006435, 0.008725, -0.011846, 0.007484, 0.006256]},
    'CaCuO2|6.35|0.015': {'p': [0.005361, 0.231706, 0.6012, 0.689885, 0.330883, 0.571728, 0.340936], 'c': [0.11658, -0.014301, 0.03025, -0.0241, -0.004478, 0.004154, -0.008577, 0.007083, 0.003927]},
    'CaCuO2|6.35|0.025': {'p': [-0.006162, 0.301316, 0.563082, 0.692539, 0.31605, 0.574773, 0.325518], 'c': [0.117294, -0.014571, 0.030417, -0.024282, -0.004499, 0.004323, -0.008671, 0.007154, 0.004044]},
    'CaCuO2|6.35|0.035': {'p': [-0.014616, 0.358165, 0.498226, 0.685248, 0.28696, 0.570868, 0.300026], 'c': [0.118031, -0.014794, 0.03056, -0.024403, -0.004524, 0.004511, -0.008751, 0.007181, 0.004162]},
    'CaCuO2|6.35|0.045': {'p': [-0.015906, 0.408113, 0.293466, 0.606151, 0.20477, 0.542257, 0.233619], 'c': [0.119985, -0.015045, 0.031008, -0.024542, -0.004623, 0.004915, -0.008961, 0.007135, 0.004395]},
    'CaCuO2|6.35|0.056': {'p': [-0.000756, 0.457825, 0.193968, 0.618182, 0.131558, 0.572444, 0.001128], 'c': [0.126593, -0.014933, 0.033053, -0.025449, -0.005532, 0.006837, -0.010279, 0.007099, 0.005397]},
    'CaCuO2|6.55|0.015': {'p': [-0.009309, 0.229734, 0.603537, 0.637968, 0.333742, 0.531667, 0.369119], 'c': [0.109845, -0.015614, 0.027155, -0.022484, -0.002625, 0.00231, -0.00704, 0.00675, 0.002763]},
    'CaCuO2|6.55|0.025': {'p': [-0.028628, 0.310042, 0.568396, 0.641726, 0.321678, 0.534557, 0.355744], 'c': [0.110246, -0.015863, 0.027147, -0.022553, -0.002583, 0.002352, -0.00704, 0.006774, 0.002802]},
    'CaCuO2|6.55|0.035': {'p': [-0.04327, 0.368511, 0.514076, 0.639083, 0.299127, 0.53304, 0.335885], 'c': [0.110621, -0.016053, 0.027128, -0.022572, -0.002562, 0.002412, -0.007032, 0.006758, 0.002846]},
    'CaCuO2|6.55|0.045': {'p': [-0.052053, 0.413758, 0.382902, 0.600861, 0.25003, 0.520033, 0.29941], 'c': [0.111243, -0.016167, 0.027165, -0.022538, -0.002607, 0.002495, -0.007031, 0.006692, 0.002927]},
    'CaCuO2|6.55|0.056': {'p': [-0.035534, 0.452831, 0.194594, 0.5591, 0.148969, 0.519279, 0.18021], 'c': [0.115305, -0.015837, 0.028201, -0.022728, -0.003353, 0.003287, -0.007521, 0.006471, 0.003512]},
    'CaCuO2|6.8|0.015': {'p': [-0.250902, 0.519698, 0.584944, 0.536482, 0.32912, 0.453147, 0.414253], 'c': [0.099611, -0.017376, 0.022198, -0.019941, 0.000164, 0.000482, -0.005134, 0.005834, 0.001457]},
    'CaCuO2|6.8|0.025': {'p': [-0.180564, 0.475013, 0.556988, 0.537375, 0.323719, 0.453939, 0.407816], 'c': [0.099411, -0.017428, 0.022085, -0.019917, 0.000257, 0.00048, -0.005103, 0.005803, 0.001438]},
    'CaCuO2|6.8|0.035': {'p': [-0.152363, 0.462473, 0.503318, 0.540516, 0.309498, 0.456842, 0.391711], 'c': [0.099374, -0.017616, 0.021911, -0.019889, 0.000387, 0.000466, -0.005041, 0.005764, 0.001416]},
    'CaCuO2|6.8|0.045': {'p': [-0.151381, 0.476628, 0.350942, 0.496424, 0.273163, 0.448456, 0.36575], 'c': [0.099391, -0.017666, 0.021793, -0.019739, 0.000357, 0.00039, -0.004943, 0.005666, 0.001408]},
    'CaCuO2|6.8|0.056': {'p': [-0.122768, 0.4783, 0.156567, 0.445068, 0.197223, 0.441094, 0.305053], 'c': [0.100973, -0.017308, 0.022325, -0.019586, -0.000329, 0.000413, -0.004963, 0.005503, 0.001598]},
    'CaCuO2|7.05|0.015': {'p': [-0.480454, 0.667527, 0.588002, 0.426498, 0.371397, 0.380435, 0.463421], 'c': [0.087003, -0.018773, 0.016146, -0.016975, 0.003456, -0.000358, -0.003353, 0.004157, 0.000385]},
    'CaCuO2|7.05|0.025': {'p': [-0.474714, 0.664736, 0.556848, 0.425451, 0.366155, 0.37993, 0.46074], 'c': [0.087015, -0.018744, 0.016168, -0.01696, 0.003415, -0.000359, -0.003354, 0.004152, 0.000392]},
    'CaCuO2|7.05|0.035': {'p': [-0.463843, 0.659586, 0.504675, 0.422185, 0.356828, 0.378954, 0.45587], 'c': [0.087065, -0.018675, 0.016234, -0.01693, 0.003313, -0.000364, -0.003355, 0.004143, 0.000404]},
    'CaCuO2|7.05|0.045': {'p': [-0.342736, 0.601317, 0.033999, 0.27768, 0.311653, 0.380048, 0.426543], 'c': [0.088697, -0.018374, 0.017094, -0.017245, 0.002603, -0.000459, -0.003549, 0.004399, 0.000583]},
    'CaCuO2|7.05|0.056': {'p': [-0.286526, 0.568057, 0.05661, 0.336101, 0.249935, 0.363052, 0.390429], 'c': [0.088748, -0.018079, 0.017196, -0.016845, 0.00218, -0.000604, -0.003399, 0.004212, 0.000587]},
    'CaCuO2|7.35|0.015': {'p': [-0.588228, 0.704686, -0.280732, 0.331798, 0.407789, 0.299731, 0.49152], 'c': [0.076899, -0.018039, 0.012579, -0.01391, 0.003668, -0.001006, -0.002088, 0.002633, 7e-06]},
    'CaCuO2|7.35|0.025': {'p': [-0.583902, 0.70273, -0.266663, 0.328471, 0.403225, 0.299507, 0.489607], 'c': [0.076907, -0.018034, 0.012585, -0.013909, 0.003659, -0.001006, -0.002091, 0.002636, 9e-06]},
    'CaCuO2|7.35|0.035': {'p': [-0.581543, 0.701265, -0.219695, 0.312931, 0.398037, 0.298404, 0.487752], 'c': [0.076803, -0.018009, 0.012563, -0.013865, 0.003632, -0.001011, -0.002078, 0.002618, 8e-06]},
    'CaCuO2|7.35|0.045': {'p': [-0.582309, 0.699734, -0.114148, 0.279402, 0.387288, 0.28889, 0.484737], 'c': [0.076152, -0.017882, 0.012394, -0.013607, 0.003547, -0.001051, -0.001989, 0.002504, -7e-06]},
    'CaCuO2|7.35|0.056': {'p': [-0.549354, 0.685061, -0.07087, 0.296481, 0.34468, 0.273832, 0.467249], 'c': [0.075995, -0.017691, 0.012423, -0.013392, 0.003331, -0.00113, -0.001936, 0.002444, 9e-06]},
    'Hg1201|4.55|0.015': {'p': [0.01649, 0.272513, 0.446432, 0.766223, 0.341776, 0.684002, 0.123232], 'c': [0.149671, 0.018595, 0.030906, -0.031659, -0.024956, 0.013561, -0.013734, 0.006976, 0.019418]},
    'Hg1201|4.55|0.025': {'p': [0.01289, 0.33814, 0.354335, 0.71874, 0.319419, 0.666326, 0.002937], 'c': [0.149576, 0.019948, 0.029391, -0.029884, -0.024297, 0.012062, -0.012301, 0.005483, 0.017757]},
    'Hg1201|5.15|0.015': {'p': [0.036632, 0.288872, 0.450833, 0.761869, 0.300463, 0.670901, 0.177702], 'c': [0.147319, 0.005083, 0.036324, -0.0329, -0.017136, 0.013932, -0.016746, 0.00929, 0.014704]},
    'Hg1201|5.15|0.025': {'p': [0.020892, 0.336724, 0.358346, 0.716434, 0.277917, 0.660454, 0.118272], 'c': [0.148188, 0.006295, 0.035561, -0.032564, -0.017608, 0.013919, -0.016255, 0.008934, 0.01507]},
    'Hg1201|5.15|0.035': {'p': [0.019457, 0.388434, 0.155025, 0.567723, 0.144359, 0.568636, 9.1e-05], 'c': [0.15171, -0.001157, 0.039159, -0.034517, -0.012848, 0.014765, -0.018388, 0.01101, 0.012666]},
    'Hg1201|5.45|0.015': {'p': [0.028587, 0.284177, 0.460119, 0.751636, 0.290461, 0.655196, 0.216834], 'c': [0.144696, -0.000554, 0.037045, -0.032838, -0.01375, 0.012763, -0.016524, 0.010075, 0.012313]},
    'Hg1201|5.45|0.025': {'p': [0.021152, 0.334473, 0.360315, 0.706307, 0.254075, 0.639395, 0.163654], 'c': [0.145915, -0.000619, 0.037013, -0.032988, -0.013479, 0.01297, -0.016712, 0.010233, 0.012478]},
    'Hg1201|5.45|0.035': {'p': [0.018407, 0.386816, 0.13598, 0.545016, 0.126086, 0.550061, 0.000249], 'c': [0.149616, -0.005512, 0.038751, -0.034256, -0.010158, 0.013204, -0.01772, 0.011687, 0.011078]},
    'Hg1201|5.7|0.015': {'p': [0.023157, 0.255577, 0.498374, 0.746675, 0.293656, 0.642767, 0.25112], 'c': [0.140639, -0.003795, 0.035426, -0.032232, -0.011044, 0.010513, -0.015432, 0.010659, 0.010743]},
    'Hg1201|5.7|0.025': {'p': [0.020641, 0.321498, 0.411791, 0.714697, 0.259262, 0.629464, 0.213472], 'c': [0.142104, -0.004343, 0.035907, -0.032537, -0.010757, 0.010919, -0.015728, 0.010871, 0.010779]},
    'Hg1201|5.7|0.035': {'p': [0.01708, 0.386138, 0.129637, 0.532875, 0.114597, 0.535204, 0.000503], 'c': [0.146776, -0.008207, 0.03775, -0.03354, -0.008355, 0.011613, -0.01669, 0.01184, 0.009813]},
    'Hg1201|6.2|0.015': {'p': [0.095925, 0.325253, 0.559338, 0.72347, 0.311296, 0.615979, 0.309611], 'c': [0.131172, -0.009432, 0.031753, -0.030115, -0.006319, 0.006348, -0.01239, 0.010749, 0.00718]},
    'Hg1201|6.2|0.025': {'p': [0.015925, 0.299772, 0.528926, 0.712172, 0.300505, 0.609438, 0.299669], 'c': [0.130735, -0.00933, 0.031519, -0.02985, -0.006307, 0.006206, -0.012241, 0.010591, 0.007108]},
    'Hg1201|6.2|0.035': {'p': [0.009785, 0.359614, 0.418025, 0.677077, 0.252007, 0.590681, 0.259989], 'c': [0.132084, -0.009734, 0.031877, -0.030094, -0.006208, 0.006529, -0.012426, 0.010736, 0.00719]},
    'Hg1201|6.2|0.045': {'p': [0.010581, 0.428202, 0.147119, 0.558755, 0.115432, 0.548858, 0.002258], 'c': [0.138665, -0.010808, 0.033855, -0.031122, -0.006041, 0.00813, -0.013719, 0.011221, 0.007668]},
    'Hg1201|6.5|0.015': {'p': [0.000796, 0.223638, 0.611508, 0.680186, 0.336135, 0.574846, 0.354401], 'c': [0.120667, -0.011669, 0.027565, -0.027164, -0.003483, 0.003093, -0.009675, 0.009713, 0.004751]},
    'Hg1201|6.5|0.025': {'p': [-0.009067, 0.290127, 0.57548, 0.679756, 0.322992, 0.576893, 0.341818], 'c': [0.121347, -0.011833, 0.02768, -0.027352, -0.0035, 0.003243, -0.009763, 0.009818, 0.004852]},
    'Hg1201|6.5|0.035': {'p': [-0.016846, 0.348322, 0.511533, 0.67053, 0.296478, 0.573177, 0.319414], 'c': [0.122129, -0.011976, 0.027823, -0.027503, -0.00355, 0.003422, -0.009843, 0.009886, 0.004955]},
    'Hg1201|6.5|0.045': {'p': [-0.018813, 0.4016, 0.31406, 0.593178, 0.225425, 0.547829, 0.266491], 'c': [0.123742, -0.012156, 0.028193, -0.027684, -0.003645, 0.003703, -0.009999, 0.009954, 0.00511]},
    'Hg1201|6.5|0.056': {'p': [-0.001824, 0.465261, 0.169113, 0.587889, 0.122197, 0.569905, 0.001327], 'c': [0.132304, -0.011899, 0.030668, -0.029249, -0.00471, 0.00583, -0.011654, 0.010527, 0.006349]},
    'Hg1201|6.8|0.015': {'p': [-0.284292, 0.510339, 0.63162, 0.604051, 0.345598, 0.504212, 0.402004], 'c': [0.108775, -0.014467, 0.022342, -0.023919, -2e-05, 0.000517, -0.007133, 0.008359, 0.002664]},
    'Hg1201|6.8|0.025': {'p': [-0.210566, 0.472147, 0.609791, 0.601824, 0.340321, 0.503343, 0.397507], 'c': [0.108609, -0.014443, 0.022287, -0.023885, 8e-06, 0.000521, -0.007117, 0.008325, 0.002659]},
    'Hg1201|6.8|0.035': {'p': [-0.124807, 0.415902, 0.562533, 0.607823, 0.327079, 0.510391, 0.380353], 'c': [0.109081, -0.014499, 0.022388, -0.024053, -4e-05, 0.000639, -0.007164, 0.008388, 0.002719]},
    'Hg1201|6.8|0.045': {'p': [-0.114183, 0.430947, 0.455452, 0.584955, 0.291952, 0.505037, 0.353938], 'c': [0.109566, -0.014506, 0.022471, -0.024063, -0.000175, 0.000684, -0.007155, 0.008374, 0.002771]},
    'Hg1201|6.8|0.056': {'p': [-0.080029, 0.449616, 0.200589, 0.500678, 0.201275, 0.49353, 0.281307], 'c': [0.112369, -0.014074, 0.023333, -0.024299, -0.001015, 0.00095, -0.007392, 0.008432, 0.003143]},
    'Hg1201|7.1|0.015': {'p': [-0.535298, 0.654096, 0.682219, 0.512401, 0.398118, 0.42585, 0.450646], 'c': [0.094839, -0.016354, 0.016489, -0.020022, 0.003092, -0.00101, -0.004679, 0.006095, 0.000999]},
    'Hg1201|7.1|0.025': {'p': [-0.527353, 0.65137, 0.656928, 0.511539, 0.392871, 0.425803, 0.44797], 'c': [0.094866, -0.016329, 0.016503, -0.02002, 0.003065, -0.001005, -0.004687, 0.006097, 0.00101]},
    'Hg1201|7.1|0.035': {'p': [-0.514774, 0.647045, 0.625309, 0.512862, 0.384851, 0.426351, 0.443661], 'c': [0.094943, -0.01628, 0.016544, -0.020023, 0.003006, -0.000993, -0.004704, 0.006103, 0.001031]},
    'Hg1201|7.1|0.045': {'p': [-0.487202, 0.636142, 0.541128, 0.497611, 0.365049, 0.421865, 0.43394], 'c': [0.094894, -0.016191, 0.016557, -0.019956, 0.002913, -0.001019, -0.004693, 0.006079, 0.001048]},
    'Hg1201|7.1|0.056': {'p': [-0.349054, 0.574777, 0.119391, 0.354676, 0.301193, 0.412387, 0.398725], 'c': [0.095822, -0.015883, 0.016962, -0.020089, 0.002447, -0.001111, -0.004817, 0.00622, 0.00122]},
}


_ED_W = None
_ED6_W = None

def _get_ed():
    global _ED_W
    if _ED_W is None:
        _ED_W = FastFiniteTED16(finite_T_support=True)
    return _ED_W

def _get_ed6():
    global _ED6_W
    if _ED6_W is None:
        _ED6_W = FastED20Nb6()
    return _ED6_W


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


def _worker_grid_conv(job):
    """Run one momentum-grid convergence test case."""
    kind = job[0]
    ed = _get_ed()
    if kind == "kgrid":
        _, mat, mu, nk_dmft, grids = job
        m = AB_INITIO[mat]; t1 = abs(m["t"][0])
        t_n = [x/t1 for x in m["t"]]; U_n = m["U"]/t1; V_n = [x/t1 for x in m["V"]]
        w = WARM_T0[f"{mat}|{round(mu, 3)}"]
        r = solve_extended_cdmft_c4v(ed, t_n, U_n, V_n, mu=mu, T=0.0, params_init=w["p"], chi_init=w["c"],
                                     max_iter=25, min_iter=1, mix=0.55, tol=1.5e-4, Nk_dmft=nk_dmft)
        iwn_g, wq_g, _ = build_matsubara_quadrature(80.0, w_cut=2.0, n_gl=14, n_min=20)
        iwn_ga = np.append(iwn_g, 1000.0)
        Gg, _ = ed.solve_impurity_T0(r["params"], r["t_c"], r["mu"], r["U"], r["V_list"][0] if r["V_list"] else 0.0,
                                     r["V_list"][1] if len(r["V_list"]) > 1 else 0.0, iwn_ga, v0_guess=r["obs"]["psi0"])
        Sg_aug = sigma_K_to_site(sigma_K_from_imp(Gg, bath_hyb_K(r["params"], iwn_ga), r["t_c_K"], r["mu"], iwn_ga))
        s_ov_g = (iwn_g, wq_g, Sg_aug[:-1], Sg_aug[-1].real.astype(np.complex128))
        out = []
        for nx, ny in grids:
            st = compute_stiffness_converged(None, r, beta_eval=80.0, w_cut=2.0, n_gl=14, Nk_x=nx, Nk_y=ny, compute_bubble=False, S_override=s_ov_g)
            out.append((nx, ny, st["p_lat"], st["F_intra"], st["Ds_twist"]))
        return ("kgrid", mat, mu, nk_dmft, out)
    elif kind == "fT_kgrid":
        _, mat, mu, T, grids = job
        m = AB_INITIO[mat]; t1 = abs(m["t"][0])
        t_n = [x/t1 for x in m["t"]]; U_n = m["U"]/t1; V_n = [x/t1 for x in m["V"]]
        w = WARM_FT[f"{mat}|{round(mu, 3)}|{round(T, 4)}"]
        r = solve_extended_cdmft_c4v(ed, t_n, U_n, V_n, mu=mu, T=T, params_init=w["p"], chi_init=w["c"],
                                     max_iter=8, min_iter=0, mix=0.60, tol=3.5e-4, Nk_dmft=24)
        s_ov = (r["iwn_all"], r["w_quad"], r["S_site_all"], r["S_inf"])
        out = []
        for nx, ny in grids:
            st = compute_stiffness_converged(None, r, Nk_x=nx, Nk_y=ny, compute_bubble=False, S_override=s_ov)
            out.append((nx, ny, st["Ds_twist"]))
        return ("fT_kgrid", mat, mu, T, out)
    elif kind == "caxis":
        _, mat, mu, geom, nk_list = job
        m = AB_INITIO[mat]; t1 = abs(m["t"][0])
        t_n = [x/t1 for x in m["t"]]; U_n = m["U"]/t1; V_n = [x/t1 for x in m["V"]]; tp_n = [x/t1 for x in m["t_perp"]]
        w = WARM_T0[f"{mat}|{round(mu, 3)}"]
        r = solve_extended_cdmft_c4v(ed, t_n, U_n, V_n, mu=mu, T=0.0, params_init=w["p"], chi_init=w["c"],
                                     max_iter=15, min_iter=0, mix=0.55, tol=2.0e-4, Nk_dmft=24)
        st = compute_stiffness_converged(ed, r, beta_eval=80.0, w_cut=2.0, n_gl=14, Nk_x=64, Nk_y=32, compute_bubble=False)
        out = [(nxy, nz, compute_c_axis_c4v(r, st, tp_n, geometry=geom, Nk_xy=nxy, Nk_z=nz, Az=0.01)) for nxy, nz in nk_list]
        return ("caxis", mat, mu, geom, out)


def _worker_T0_one(job):
    """Independently verify full converged T=0 ED-CDMFT fixed point + 128x64 stiffness + 32x16 c-axis."""
    tag, t_norm, U_n, V_n, tp_n, geom, t1_eV, d_nm, mu, inc_f, inc_a, allow_sc, do_bu = job
    ed = _get_ed()
    w = WARM_T0.get(f"{tag}|{round(mu, 3)}")
    p_init = w["p"] if w is not None else None
    c_init = w["c"] if w is not None else None
    r = solve_extended_cdmft_c4v(ed, t_norm, U_n, V_n, mu=mu, T=0.0,
                                 include_inter_fock=inc_f, include_anom_fock=inc_a,
                                 allow_sc=allow_sc, params_init=p_init, chi_init=c_init,
                                 max_iter=20, min_iter=0 if p_init is not None else 4,
                                 mix=0.55, tol=2.5e-4, Nk_dmft=24)
    st = compute_stiffness_converged(ed, r, beta_eval=80.0, w_cut=2.0, n_gl=14, Nk_x=128, Nk_y=64, compute_bubble=do_bu)
    Ds_z = 0.0
    if geom in ("infinite", "bilayer") and len(tp_n) > 0 and max(abs(x) for x in tp_n) > 1e-12:
        Ds_z = compute_c_axis_c4v(r, st, tp_n, geometry=geom, Nk_xy=32, Nk_z=16, Az=0.01)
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
    """Independently verify one converged (tag, mu, T) Boltzmann-Lehmann finite-T point on 128x64."""
    tag, t_norm, U_n, V_n, tp_n, geom, mu, T, inc_f, p_init, c_init = job
    ed = _get_ed()
    r = solve_extended_cdmft_c4v(ed, t_norm, U_n, V_n, mu=mu, T=T,
                                 include_inter_fock=inc_f, include_anom_fock=inc_f,
                                 params_init=p_init, chi_init=c_init,
                                 max_iter=8 if p_init is not None else 20,
                                 min_iter=0 if p_init is not None else 4,
                                 mix=0.60, tol=4.0e-4, Nk_dmft=24)
    is_norm = (abs(r["params"][6]) < 5e-4 and abs(r["Delta_sc"]) < 5e-4)
    nx, ny = (64, 32) if is_norm else ((128, 64) if T <= 0.016 else (96, 48))
    st = compute_stiffness_converged(None, r, Nk_x=nx, Nk_y=ny, compute_bubble=False,
                                     S_override=(r["iwn_all"], r["w_quad"], r["S_site_all"], r["S_inf"]))
    Ds_z = 0.0  # Section 5 uses T=0 converged r_XY_map (c-axis verified at 32x16 in T=0 table)
    return {
        "tag": tag, "mu": mu, "T": T, "diff": r["diff"], "p_lat": st["p_lat"],
        "F_in": st["F_intra"], "Ds_tw": st["Ds_twist"], "Ds_z": Ds_z,
        "eta": (Ds_z / st["Ds_twist"]) if st["Ds_twist"] > 1e-5 else 0.0,
    }


def _worker_nb4_hf(job):
    """Test Nb=4 normal-Mott vs tiny-seed vs strong-seed branch behavior + exact SFT grand potential."""
    mat, mu = job
    ed = _get_ed()
    m = AB_INITIO[mat]; t1 = abs(m["t"][0])
    t_n = [x/t1 for x in m["t"]]; U_n = m["U"]/t1; V_n = [x/t1 for x in m["V"]]
    rn = solve_extended_cdmft_c4v(ed, t_n, U_n, V_n, mu=mu, T=0.0, allow_sc=False, max_iter=45, mix=0.5, tol=2e-4, Nk_dmft=24)
    stn = compute_stiffness_converged(ed, rn, beta_eval=80.0, w_cut=2.0, n_gl=14, Nk_x=64, Nk_y=32, compute_bubble=False)
    om_n = compute_omega_sft_nb4(ed, rn, Nk_dmft=24)
    pt = rn["params"].copy(); pt[6] = 0.005
    rt = solve_extended_cdmft_c4v(ed, t_n, U_n, V_n, mu=mu, T=0.0, allow_sc=True, params_init=pt, chi_init=rn["chi_avg"], max_iter=55, mix=0.5, tol=2e-4, Nk_dmft=24)
    stt = compute_stiffness_converged(ed, rt, beta_eval=80.0, w_cut=2.0, n_gl=14, Nk_x=64, Nk_y=32, compute_bubble=False)
    om_t = compute_omega_sft_nb4(ed, rt, Nk_dmft=24)
    ps = rn["params"].copy(); ps[6] = 0.50
    rs = solve_extended_cdmft_c4v(ed, t_n, U_n, V_n, mu=mu, T=0.0, allow_sc=True, params_init=ps, chi_init=rn["chi_avg"], max_iter=55, mix=0.5, tol=2e-4, Nk_dmft=24)
    sts = compute_stiffness_converged(ed, rs, beta_eval=80.0, w_cut=2.0, n_gl=14, Nk_x=64, Nk_y=32, compute_bubble=False)
    om_s = compute_omega_sft_nb4(ed, rs, Nk_dmft=24)
    return {
        "mat": mat, "mu": mu,
        "norm": (stn["p_imp"], stn["p_lat"], rn["Z_an"], rn["params"][4], rn["params"][5], om_n),
        "tiny": (stt["p_imp"], stt["p_lat"], stt["F_intra"], stt["Ds_twist"], rt["params"][5], rt["params"][6], om_t),
        "strg": (sts["p_imp"], sts["p_lat"], sts["F_intra"], sts["Ds_twist"], rs["params"][5], rs["params"][6], om_s),
    }


def _solve_nb6_core(ed6, mat, mu, p10_init, chi_init, allow_sc=True, Nk_dmft=24,
                    max_iter=12, min_iter=1, mix=0.45, tol=2.0e-4, eval_stiff=True,
                    track_w=False, n_gl_sft=24):
    """Converged Nb=6 (2 poles per K=X,Y) CDMFT + exact Potthoff SFT+Fock omega_SFT + 96x48 stiffness."""
    m = AB_INITIO[mat]; t1 = abs(m["t"][0])
    t_n = [x/t1 for x in m["t"]]; U_n = m["U"]/t1; V_n = [x/t1 for x in m["V"]]
    V1, V2 = V_n[0], V_n[1]
    hop_terms = build_hop_terms(t_n)
    inter_map = build_inter_V_terms(V_n)
    kx_f, ky_f, wt_k = make_c4v_irred_grid(Nk_dmft)
    Hk_bare, _ = eval_Hk_vk_I(hop_terms, kx_f, ky_f, Ax=0.0)
    tc_8 = np.zeros((8, 8), dtype=np.complex128); tc_8[:4, :4] = np.einsum("k,kab->ab", wt_k, Hk_bare)
    t_c = symmetrize_Gloc_c4v(tc_8)[:4, :4].real; t_c_K = np.diag(U_K @ t_c @ U_K.T)
    Nk = len(kx_f); beta_use = 50.0
    iwn_all, w_quad, n_ex = build_matsubara_quadrature(beta_use, w_cut=6.5, n_gl=16, n_min=32)
    iwn = iwn_all[:n_ex]; iwn_aug = np.append(iwn_all, 1000.0); Nw_all = len(iwn_all); w_all2 = iwn_all ** 2
    I4 = np.eye(4); I8 = np.eye(8, dtype=np.complex128)
    H_nambu = np.zeros((Nk, 8, 8), dtype=np.complex128)
    H_nambu[:, :4, :4] = Hk_bare - mu * I4; H_nambu[:, 4:, 4:] = -Hk_bare + mu * I4

    p10 = np.array(p10_init, dtype=float)
    if not allow_sc:
        p10[6] = 0.0; p10[9] = 0.0
    S_fock = np.zeros((Nk, 8, 8), dtype=np.complex128)
    if chi_init is not None:
        for (i, j), terms in inter_map.items():
            for Rx, Ry, dx, dy, V_val, s_idx in terms:
                phase_m = np.exp(-1j * (kx_f * Rx + ky_f * Ry))
                S_fock[:, i, j] += (-V_val * chi_init[s_idx]) * phase_m
                S_fock[:, 4 + j, 4 + i] += (+V_val * chi_init[s_idx]) * np.conj(phase_m)

    # Pre-build combined frequency grid so converged warm starts need only ONE Lanczos solve!
    ws_sft, wts_sft = build_sft_omega_quadrature(n_low=n_gl_sft, n_mid=n_gl_sft, n_hi=n_gl_sft)
    iwn_s, wq_s, _ = build_matsubara_quadrature(80.0, w_cut=2.0, n_gl=14, n_min=20)
    iwn_sa = np.append(iwn_s, 1000.0)
    n1 = len(iwn_aug); n2 = len(ws_sft)
    iwn_comb = np.concatenate([iwn_aug, ws_sft, iwn_sa])

    psi_g = None; diff = 1.0; df = 1.0; bond_vec = None; chi_avg = np.zeros(9)
    G_k_sum = None; w_hist = [(0, float(p10[6]), float(p10[9]))]
    G_comb = None; S_comb = None; S_site_comb = None; obs_f = None; reused_comb = False
    for it in range(max_iter):
        use_comb_now = (it == 0 and not track_w)
        iw_call = iwn_comb if use_comb_now else iwn_aug
        G_call, obs = ed6.solve_impurity(p10, t_c, mu, U_n, V1, V2, iw_call, v0_guess=psi_g, check_both_K=(it == 0))
        psi_g = obs["psi0"]
        S_call = sigma_K_from_imp(G_call, ed6.bath_hyb(p10, iw_call), t_c_K, mu, iw_call)
        S_site_call = sigma_K_to_site(S_call)
        S_K = {k: v[:n_ex] for k, v in S_call.items()}
        S_site_all = S_site_call[:Nw_all]; S_inf = S_site_call[n1 - 1].real.astype(np.complex128)
        for fi in range(25 if it == 0 else 2):
            H_tot = H_nambu + S_fock
            G_loc = np.zeros((n_ex, 8, 8), dtype=np.complex128)
            ev, evec = np.linalg.eigh(H_tot + S_inf[None, :, :])
            ws_ = -0.5 * np.tanh(0.5 * beta_use * ev) + np.sum(w_quad[:, None, None] * (2.0 * ev[None, :, :]) / (w_all2[:, None, None] + ev[None, :, :] ** 2), axis=0)
            G_k_sum = np.einsum("kai,ki,kbi->kab", evec, ws_, evec.conj())
            for s in range(0, Nw_all, 24):
                e = min(Nw_all, s + 24)
                Gc = np.linalg.inv((1j * iwn_all[s:e])[:, None, None, None] * I8 - H_tot[None, :, :, :] - S_site_all[s:e, None, :, :])
                if s < n_ex:
                    el = min(e, n_ex)
                    G_loc[s:el] = symmetrize_Gloc_c4v(np.einsum("k,wkab->wab", wt_k, Gc[:el - s]))
                G_k_sum += np.einsum("w,wkab->kab", w_quad[s:e], Gc + np.conj(np.swapaxes(Gc, 2, 3)))
            Sf_new, chi_avg, bond_vec = eval_inter_fock_c4v(inter_map, kx_f, ky_f, wt_k, G_k_sum, include_anom=allow_sc)
            df = float(np.max(np.abs(Sf_new - S_fock)))
            S_fock = (1.0 - mix) * S_fock + mix * Sf_new
            if df < (1e-6 if use_comb_now else 2e-5):
                if use_comb_now:
                    S_fock = Sf_new
                break
        G11_K = np.einsum("ki,wij,lj->wkl", U_K, G_loc[:, :4, :4], U_K)
        G22_K = np.einsum("ki,wij,lj->wkl", U_K, G_loc[:, 4:, 4:], U_K)
        G12_K = np.einsum("ki,wij,lj->wkl", U_K, G_loc[:, :4, 4:], U_K)
        GK = {"0": G11_K[:, 0, 0], "M": G11_K[:, 3, 3], "X11": 0.5 * (G11_K[:, 1, 1] + G11_K[:, 2, 2]),
              "X22": 0.5 * (G22_K[:, 1, 1] + G22_K[:, 2, 2]), "X12": 0.5 * (G12_K[:, 1, 1] - G12_K[:, 2, 2])}
        z = 1j * iwn; det_l = GK["X11"] * GK["X22"] - GK["X12"] ** 2
        Dn = {"0": (z + mu - t_c_K[0] - S_K["0"]) - 1.0 / GK["0"], "M": (z + mu - t_c_K[3] - S_K["M"]) - 1.0 / GK["M"],
              "X11": (z + mu - t_c_K[1] - S_K["X11"]) - GK["X22"] / det_l, "X12": (-S_K["X12"]) + GK["X12"] / det_l}
        mk = iwn <= 3.0; iwf = iwn[mk]; wt = 1.0 / np.sqrt(iwf + 0.1)
        q0 = least_squares(lambda x: np.concatenate([wt*((x[1]**2)/(1j*iwf-x[0])-Dn["0"][mk]).real, wt*((x[1]**2)/(1j*iwf-x[0])-Dn["0"][mk]).imag]), p10[0:2], method="lm").x
        qM = least_squares(lambda x: np.concatenate([wt*((x[1]**2)/(1j*iwf-x[0])-Dn["M"][mk]).real, wt*((x[1]**2)/(1j*iwf-x[0])-Dn["M"][mk]).imag]), p10[2:4], method="lm").x
        if allow_sc:
            def rX(x):
                e1, V1b, W1, e2, V2b, W2 = x; zf = 1j * iwf
                d11 = (V1b**2)/(zf-e1) + (W1**2)/(zf+e1) + (V2b**2)/(zf-e2) + (W2**2)/(zf+e2) - Dn["X11"][mk]
                d12 = (V1b*W1)*(1.0/(zf-e1)-1.0/(zf+e1)) + (V2b*W2)*(1.0/(zf-e2)-1.0/(zf+e2)) - Dn["X12"][mk]
                return np.concatenate([wt*d11.real, wt*d11.imag, wt*d12.real])
            qX = least_squares(rX, p10[4:10], method="lm").x
        else:
            def rXn(x):
                e1, V1b, e2, V2b = x; zf = 1j * iwf
                d11 = (V1b**2)/(zf-e1) + (V2b**2)/(zf-e2) - Dn["X11"][mk]
                return np.concatenate([wt*d11.real, wt*d11.imag])
            qXn = least_squares(rXn, [p10[4], p10[5], p10[7], p10[8]], method="lm").x
            qX = np.array([qXn[0], qXn[1], 0.0, qXn[2], qXn[3], 0.0])
        pf = np.concatenate([q0, qM, qX])
        for idx, wi in [(1, None), (3, None), (5, 6), (8, 9)]:
            if pf[idx] * p10[idx] < 0:
                pf[idx] *= -1
                if wi is not None: pf[wi] *= -1
        diff = float(np.max(np.abs(pf - p10)))
        if use_comb_now and diff < tol and df < 2e-5 and it + 1 >= min_iter:
            G_comb, S_comb, S_site_comb, obs_f = G_call, S_call, S_site_call, obs
            reused_comb = True
            break
        p10 = (1.0 - mix) * p10 + mix * pf
        if track_w:
            w_hist.append((it + 1, float(p10[6]), float(p10[9])))
        if diff < tol and df < 2e-4 and it + 1 >= min_iter:
            break

    if not reused_comb:
        G_comb, obs_f = ed6.solve_impurity(p10, t_c, mu, U_n, V1, V2, iwn_comb, v0_guess=psi_g, check_both_K=True)
        S_comb = sigma_K_from_imp(G_comb, ed6.bath_hyb(p10, iwn_comb), t_c_K, mu, iwn_comb)
        S_site_comb = sigma_K_to_site(S_comb)
        S_K = {k: v[:n_ex] for k, v in S_comb.items()}
        S_site_all = S_site_comb[:Nw_all]; S_inf = S_site_comb[n1 - 1].real.astype(np.complex128)
        for _ in range(25):
            H_tot = H_nambu + S_fock
            ev, evec = np.linalg.eigh(H_tot + S_inf[None, :, :])
            ws_ = -0.5 * np.tanh(0.5 * beta_use * ev) + np.sum(w_quad[:, None, None] * (2.0 * ev[None, :, :]) / (w_all2[:, None, None] + ev[None, :, :] ** 2), axis=0)
            G_k_sum = np.einsum("kai,ki,kbi->kab", evec, ws_, evec.conj())
            for s in range(0, Nw_all, 24):
                e = min(Nw_all, s + 24)
                Gc = np.linalg.inv((1j * iwn_all[s:e])[:, None, None, None] * I8 - H_tot[None, :, :, :] - S_site_all[s:e, None, :, :])
                G_k_sum += np.einsum("w,wkab->kab", w_quad[s:e], Gc + np.conj(np.swapaxes(Gc, 2, 3)))
            Sf_new, chi_avg, bond_vec = eval_inter_fock_c4v(inter_map, kx_f, ky_f, wt_k, G_k_sum, include_anom=allow_sc)
            df = float(np.max(np.abs(Sf_new - S_fock)))
            S_fock = 0.5 * S_fock + 0.5 * Sf_new
            if df < 1e-6:
                S_fock = Sf_new; break

    G_K_sft = {k: v[n1:n1 + n2] for k, v in G_comb.items()}
    S_site_sft = S_site_comb[n1:n1 + n2]
    bath_abs = abs(p10[0]) + abs(p10[2]) + 2.0 * abs(p10[4]) + 2.0 * abs(p10[7])
    omega_sft = compute_omega_sft_from_imp(G_K_sft, S_site_sft, obs_f["E0"], bath_abs, mu, ws_sft, wts_sft, H_nambu + S_fock, wt_k, S_fock, G_k_sum)

    p_imp = float(1.0 - obs_f["n"])
    n_lat_dmft = float(1.0 + 0.5 * np.real(np.einsum("k,kii->", wt_k, G_k_sum[:, :4, :4])))
    p_lat = 1.0 - n_lat_dmft; F_in = 0.0; F_imp = 0.0; Ds_tw = 0.0
    if eval_stiff:
        Ss_aug = S_site_comb[n1 + n2:]
        res_nb6 = {
            "T": 0.0, "mu": mu, "params": [0] * 6 + [max(abs(p10[6]), abs(p10[9]))],
            "obs": obs_f, "t_c": t_c, "t_c_K": t_c_K, "hop_terms": hop_terms, "inter_map": inter_map,
            "U": U_n, "V_list": V_n, "include_inter_fock": True, "include_anom_fock": allow_sc,
            "chi_avg": chi_avg, "bond_vec": bond_vec,
        }
        st = compute_stiffness_converged(None, res_nb6, beta_eval=80.0, w_cut=2.0, n_gl=14, Nk_x=96, Nk_y=48,
                                         compute_bubble=False, S_override=(iwn_s, wq_s, Ss_aug[:-1], Ss_aug[-1].real.astype(np.complex128)))
        p_lat = float(st["p_lat"]); F_in = float(st["F_intra"]); F_imp = float(st["F_imp"]); Ds_tw = float(st["Ds_twist"])

    w0, w1 = iwn[0], iwn[1]
    sl = (S_K["X11"][0].imag / w0 * w1 - S_K["X11"][1].imag / w1 * w0) / (w1 - w0)
    Z_an = float(1.0 / (1.0 - sl))
    Sig0 = float((S_K["X12"][0].real * w1 ** 2 - S_K["X12"][1].real * w0 ** 2) / (w1 ** 2 - w0 ** 2))
    return {
        "mat": mat, "mu": mu, "it": it + 1, "diff": diff, "df_fock": df,
        "p_imp": p_imp, "p_lat": p_lat, "F_imp": F_imp, "F_in": F_in, "Ds_tw": Ds_tw,
        "Dsc_meV": Z_an * abs(Sig0) * t1 * 1000.0, "Z_an": Z_an, "K_gs": int(obs_f["K_gs"]),
        "eM": float(p10[2]), "VM": float(p10[3]), "W1": float(p10[6]), "W2": float(p10[9]),
        "omega_sft": omega_sft, "w_hist": w_hist, "p10": p10.tolist(),
    }


def _worker_nb6_one(job):
    """Independently verify one converged Nb=6 (Nk_dmft=24) branch fixed point + exact omega_SFT."""
    mat, branch, mu, allow_sc, eval_stiff = job
    ed6 = _get_ed6()
    key = f"{mat}|{branch}|{mu:.2f}"
    w6 = WARM_NB6_V2[key]
    r = _solve_nb6_core(ed6, mat, mu, w6["p"], w6["c"], allow_sc=allow_sc, Nk_dmft=24,
                        max_iter=8, min_iter=1, mix=0.45, tol=2.0e-4, eval_stiff=eval_stiff)
    r["branch"] = branch
    return r


def _worker_nb6_cross(job):
    """Unassisted cross-seed convergence / local-stability test in Nb=6 (Nk_dmft=24)."""
    label, mat, mu, seed_key, w_override, max_iter, min_iter, mix, tol, eval_stiff = job
    ed6 = _get_ed6()
    w6 = WARM_NB6_V2[seed_key]
    p_in = list(w6["p"])
    if w_override is not None:
        p_in[6] = w_override; p_in[9] = w_override
    r = _solve_nb6_core(ed6, mat, mu, p_in, w6["c"], allow_sc=True, Nk_dmft=24,
                        max_iter=max_iter, min_iter=min_iter, mix=mix, tol=tol,
                        eval_stiff=eval_stiff, track_w=True)
    r["label"] = label
    return r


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
    n_workers = detect_workers(cap=20)
    print(f"PC-004272 Verification Suite (Rev. 2 #11934 | workers={n_workers}, numpy={np.__version__})\n", flush=True)

    print("=" * 78)
    print("SECTION 1: EXACTNESS, SYMMETRY, QUADRATURE, GRID CONVERGENCE, & XY MC")
    print("=" * 78)
    global _ED_W, _ED6_W
    ed0 = FastFiniteTED16(finite_T_support=True)
    ed6_chk = FastED20Nb6()
    _ED_W = ed0; _ED6_W = ed6_chk

    # [1a] Exactness checks: U=0, V=0 for Nb=4 and Nb=6 + Nb=6(decoupled 2nd pole) vs Nb=4 interacting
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
    p10_u0 = np.array([-1.2, 0.8, 1.3, 0.9, 0.3, 0.6, 0.2, -0.5, 0.5, 0.1])
    G6_u0, _ = ed6_chk.solve_impurity(p10_u0, tc16, -0.5, 0.0, 0.0, 0.0, iw_u0)
    S6_u0 = sigma_K_from_imp(G6_u0, ed6_chk.bath_hyb(p10_u0, iw_u0), tcK16, -0.5, iw_u0)
    max_sig6_u0 = max(float(np.max(np.abs(v))) for v in S6_u0.values())
    p4_c = np.array([-0.4, 0.6, 0.5, 0.5, 0.3, 0.4, 0.35])
    p6_c = np.array([-0.4, 0.6, 0.5, 0.5, 0.3, 0.4, 0.35, -1.0, 0.0, 0.0])
    G4_c, _ = ed0.solve_impurity_T0(p4_c, tc16, 4.0, 8.0, 1.8, 1.0, iw_u0)
    G6_c, _ = ed6_chk.solve_impurity(p6_c, tc16, 4.0, 8.0, 1.8, 1.0, iw_u0)
    diff_46 = max(float(np.max(np.abs(G4_c[k] - G6_c[k]))) for k in G4_c)
    print(f"  [1a] Exactness: Nb=4 U=V=0 max|Sigma|={max_sig_u0:.3e} | Nb=6 U=V=0 max|Sigma|={max_sig6_u0:.3e} | Nb=6(decoupled) vs Nb=4 (U=8,V1=1.8,V2=1.0) max|dG|={diff_46:.3e}")
    assert max_sig_u0 < 1e-9 and max_sig6_u0 < 1e-8 and diff_46 < 1e-8

    # [1a-sft] Exactness of Potthoff SFT + inter-plaquette Fock grand potential (U=V=0 & anomalous BCS-HF)
    kx_t, ky_t, wt_t = make_c4v_irred_grid(24)
    Hk_t, _ = eval_Hk_vk_I(hop_test, kx_t, ky_t)
    tc_t8 = np.zeros((8, 8), dtype=np.complex128); tc_t8[:4, :4] = np.einsum("k,kab->ab", wt_t, Hk_t)
    tc_t = symmetrize_Gloc_c4v(tc_t8)[:4, :4].real; tcK_t = np.diag(U_K @ tc_t @ U_K.T)
    ws_q, wts_q = build_sft_omega_quadrature(n_low=24, n_mid=24, n_hi=24)
    I4_t = np.eye(4, dtype=np.complex128)
    Hn_t = np.zeros((len(kx_t), 8, 8), dtype=np.complex128)
    Hn_t[:, :4, :4] = Hk_t - (-0.5) * I4_t; Hn_t[:, 4:, 4:] = -Hk_t + (-0.5) * I4_t
    om_ex_u0 = float(0.5 * np.einsum("k,ka->", wt_t, np.minimum(np.linalg.eigvalsh(Hk_t + 0.5 * np.eye(4)), 0.0)))
    G4_sft, o4_sft = ed0.solve_impurity_T0(np.array([-0.7, 0.8, 1.1, 0.6, 0.25, 0.55, 0.33]), tc_t, -0.5, 0.0, 0.0, 0.0, ws_q)
    S4_sft = sigma_K_to_site(sigma_K_from_imp(G4_sft, bath_hyb_K(np.array([-0.7, 0.8, 1.1, 0.6, 0.25, 0.55, 0.33]), ws_q), tcK_t, -0.5, ws_q))
    om_sft4 = compute_omega_sft_from_imp(G4_sft, S4_sft, o4_sft["E0"], 0.7 + 1.1 + 0.5, -0.5, ws_q, wts_q, Hn_t, wt_t, np.zeros_like(Hn_t), np.zeros_like(Hn_t))
    G6_sft, o6_sft = ed6_chk.solve_impurity(p10_u0, tc_t, -0.5, 0.0, 0.0, 0.0, ws_q)
    S6_sft = sigma_K_to_site(sigma_K_from_imp(G6_sft, ed6_chk.bath_hyb(p10_u0, ws_q), tcK_t, -0.5, ws_q))
    om_sft6 = compute_omega_sft_from_imp(G6_sft, S6_sft, o6_sft["E0"], abs(p10_u0[0]) + abs(p10_u0[2]) + 2*abs(p10_u0[4]) + 2*abs(p10_u0[7]), -0.5, ws_q, wts_q, Hn_t, wt_t, np.zeros_like(Hn_t), np.zeros_like(Hn_t))
    # Pure anomalous BCS inter-plaquette Fock test (U=0, attractive V1=-2.5)
    inter_bcs = build_inter_V_terms([-2.5])
    Hn_b = np.zeros((len(kx_t), 8, 8), dtype=np.complex128)
    Hn_b[:, :4, :4] = Hk_t - (-0.3) * I4_t; Hn_b[:, 4:, 4:] = -Hk_t + (-0.3) * I4_t
    Sf_b = np.zeros_like(Hn_b)
    Sf_b[:, 0, 5] = Sf_b[:, 1, 4] = Sf_b[:, 2, 7] = Sf_b[:, 3, 6] = 0.2
    Sf_b[:, 0, 6] = Sf_b[:, 2, 4] = Sf_b[:, 1, 7] = Sf_b[:, 3, 5] = -0.2
    Sf_b[:, 4:, :4] = np.conj(np.swapaxes(Sf_b[:, :4, 4:], 1, 2))
    for _ in range(100):
        ev_b, evec_b = np.linalg.eigh(Hn_b + Sf_b)
        Gk_b = np.einsum("kai,ki,kbi->kab", evec_b, -0.5 * np.tanh(250.0 * ev_b), evec_b.conj())
        Sf_bn, _, _ = eval_inter_fock_c4v(inter_bcs, kx_t, ky_t, wt_t, Gk_b, include_anom=True)
        if np.max(np.abs(Sf_bn - Sf_b)) < 1e-12:
            Sf_b = Sf_bn; break
        Sf_b = 0.5 * Sf_b + 0.5 * Sf_bn
    ev_b, evec_b = np.linalg.eigh(Hn_b + Sf_b)
    Gk_b = np.einsum("kai,ki,kbi->kab", evec_b, -0.5 * np.tanh(250.0 * ev_b), evec_b.conj())
    om_bcs_ex = (float(np.einsum("k,ka->", wt_t, np.minimum(ev_b, 0.0))) - 4.0 * (-0.3) - 0.5 * float(np.real(np.einsum("k,kab,kba->", wt_t, Sf_b, Gk_b)))) / 4.0
    G6_b, o6_b = ed6_chk.solve_impurity(p10_u0, tc_t, -0.3, 0.0, 0.0, 0.0, ws_q)
    S6_b = sigma_K_to_site(sigma_K_from_imp(G6_b, ed6_chk.bath_hyb(p10_u0, ws_q), tcK_t, -0.3, ws_q))
    om_bcs_sft = compute_omega_sft_from_imp(G6_b, S6_b, o6_b["E0"], abs(p10_u0[0]) + abs(p10_u0[2]) + 2*abs(p10_u0[4]) + 2*abs(p10_u0[7]), -0.3, ws_q, wts_q, Hn_b + Sf_b, wt_t, Sf_b, Gk_b)
    err_sft4 = abs(om_sft4 - om_ex_u0); err_sft6 = abs(om_sft6 - om_ex_u0); err_bcs = abs(om_bcs_sft - om_bcs_ex)
    print(f"  [1a-sft] SFT+Fock exactness: U=V=0 |dOm|(Nb=4)={err_sft4:.2e}, (Nb=6)={err_sft6:.2e} | BCS-HF (max|S12|={np.max(np.abs(Sf_b[:,:4,4:])):.3f}) |dOm|={err_bcs:.2e}")
    assert err_sft4 < 1e-8 and err_sft6 < 1e-8 and err_bcs < 1e-9

    # [1b] Exact C4v & ky-reflection symmetry verification (Hg1201 mu=5.45)
    m_hg = AB_INITIO["Hg1201"]; t1_hg = abs(m_hg["t"][0])
    t_hg = [x/t1_hg for x in m_hg["t"]]; U_hg = m_hg["U"]/t1_hg; V_hg = [x/t1_hg for x in m_hg["V"]]
    w_hg = WARM_T0["Hg1201|5.45"]
    r_sym = solve_extended_cdmft_c4v(ed0, t_hg, U_hg, V_hg, mu=5.45, T=0.0, params_init=w_hg["p"], chi_init=w_hg["c"], max_iter=5, min_iter=0, tol=2.5e-4, Nk_dmft=24)
    st_sym = compute_stiffness_converged(ed0, r_sym, beta_eval=80.0, w_cut=2.5, n_gl=18, Nk_x=48, Nk_y=24, compute_bubble=False, use_sym=True)
    st_nosym = compute_stiffness_converged(ed0, r_sym, beta_eval=80.0, w_cut=2.5, n_gl=18, Nk_x=48, Nk_y=24, compute_bubble=False, use_sym=False)
    sym_err = abs(st_sym["Ds_twist"] - st_nosym["Ds_twist"])
    print(f"  [1b] Exact ky/kx symmetry check (Hg1201 mu=5.45, 48x24): |dDs_tw| = {sym_err:.2e}")
    assert sym_err < 1e-11

    # [1c] Layered 3D-XY RG (cond-mat/0609287 Eqs. 10-13) + 1-loop Kosterlitz RG
    r_bcg_2d = benfatto_3d_rg_Tc(0.0, 1.0)
    r_bcg_ca = benfatto_3d_rg_Tc(0.0065, 1.0)
    r_krg_xy = kosterlitz_rg_ratio(np.pi ** 2 / 4.0)
    r_krg_low = kosterlitz_rg_ratio(1.0)
    print(f"  [1c] Layered 3D-XY RG (0609287): T_KT/J(eta=0)={r_bcg_2d:.4f}, T_c/J(eta=0.0065)={r_bcg_ca:.4f} (boost={r_bcg_ca/r_bcg_2d:.3f}x)")
    print(f"       1-loop Kosterlitz RG: mu_v=(pi^2/4)J -> {r_krg_xy:.4f} (exact 2D XY MC=0.8929); assumed mu_v=1.0*J -> {r_krg_low:.4f}")
    assert 1.05 < r_bcg_2d < 1.13 and 1.25 < r_bcg_ca / r_bcg_2d < 1.40

    # [1d] Matsubara GL-tail quadrature check (w_cut=2.5, n_gl=18 vs 6.5, 16 vs 12.0, 24)
    m_ca = AB_INITIO["CaCuO2"]; t1_ca = abs(m_ca["t"][0])
    t_ca = [x / t1_ca for x in m_ca["t"]]; U_ca = m_ca["U"] / t1_ca; V_ca = [x / t1_ca for x in m_ca["V"]]
    r4_b = solve_extended_cdmft_c4v(ed0, t_ca, U_ca, V_ca[:2], mu=6.00, T=0.0, include_inter_fock=False,
                                    params_init=WARM_NB4, min_iter=1, max_iter=20, tol=2e-4, Nk_dmft=24)
    st_w20 = compute_stiffness_converged(ed0, r4_b, beta_eval=100.0, w_cut=2.0, n_gl=14, Nk_x=96, Nk_y=48, compute_bubble=False)
    st_w65 = compute_stiffness_converged(ed0, r4_b, beta_eval=100.0, w_cut=6.5, n_gl=16, Nk_x=96, Nk_y=48, compute_bubble=False)
    st_w12 = compute_stiffness_converged(ed0, r4_b, beta_eval=100.0, w_cut=12.0, n_gl=24, Nk_x=96, Nk_y=48, compute_bubble=False)
    print(f"  [1d] Matsubara GL-tail check: w_cut=2.0(gl=14) vs 12.0(gl=24) |dp_lat|={abs(st_w20['p_lat']-st_w12['p_lat']):.2e}, "
          f"|dDs|={abs(st_w20['Ds_twist']-st_w12['Ds_twist']):.2e} (6.5 vs 12.0: |dDs|={abs(st_w65['Ds_twist']-st_w12['Ds_twist']):.2e})")
    assert abs(st_w20["p_lat"] - st_w12["p_lat"]) < 5e-5 and abs(st_w20["Ds_twist"] - st_w12["Ds_twist"]) < 5e-5

    # [1f-a] Nb=5 (2nd bath pole at K=0) check at CaCuO2 mu=6.00 (intra V1, V2)
    ed5 = FastED18Nb5()
    hop_ca = build_hop_terms(t_ca)
    kx24, ky24, wt24 = make_c4v_irred_grid(24)
    Hk_ca, _ = eval_Hk_vk_I(hop_ca, kx24, ky24)
    tc8 = np.zeros((8, 8), dtype=np.complex128); tc8[:4, :4] = np.einsum("k,kab->ab", wt24, Hk_ca)
    tc_ca = symmetrize_Gloc_c4v(tc8)[:4, :4].real; tcK_ca = np.diag(U_K @ tc_ca @ U_K.T)
    iwn5, wq5, nex5 = build_matsubara_quadrature(50.0, w_cut=6.5, n_gl=16, n_min=32)
    iw5 = iwn5[:nex5]; p9 = np.array(WARM_NB5, dtype=float)
    I4 = np.eye(4); I8 = np.eye(8, dtype=np.complex128)
    Hn_ca = np.zeros((len(kx24), 8, 8), dtype=np.complex128)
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
            Gc5 = np.linalg.inv((1j * iw5[s:e])[:, None, None, None] * I8 - Hn_ca[None, :, :, :] - S5s[s:e, None, :, :])
            Gl5[s:e] = symmetrize_Gloc_c4v(np.einsum("k,wkab->wab", wt24, Gc5))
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
    iwn_e5, wq_e5, _ = build_matsubara_quadrature(100.0, w_cut=2.0, n_gl=14, n_min=20)
    G5e, obs5e = ed5.solve_impurity(p9, tc_ca, 6.00, U_ca, V_ca[0], V_ca[1], np.append(iwn_e5, 1000.0), v0_guess=pg5)
    S5_aug = sigma_K_to_site(sigma_K_from_imp(G5e, hyb5(p9, np.append(iwn_e5, 1000.0)), tcK_ca, 6.00, np.append(iwn_e5, 1000.0)))
    res5 = {"T": 0.0, "mu": 6.00, "params": [0]*6 + [p9[8]], "obs": obs5e, "t_c": tc_ca, "t_c_K": tcK_ca,
            "hop_terms": hop_ca, "inter_map": {}, "U": U_ca, "V_list": V_ca[:2], "include_inter_fock": False, "include_anom_fock": False}
    st5 = compute_stiffness_converged(None, res5, beta_eval=100.0, w_cut=2.0, n_gl=14, Nk_x=96, Nk_y=48, compute_bubble=False,
                                      S_override=(iwn_e5, wq_e5, S5_aug[:-1], S5_aug[-1].real.astype(np.complex128)))
    print(f"  [1f-a] K=0 bath check CaCuO2 (mu=6.00, intra V1,V2, 96x48):")
    print(f"         Nb=4: p_imp={st_w20['p_imp']:.4f}, p_lat={st_w20['p_lat']:.4f} | F_in={st_w20['F_intra']:.4f}, Ds={st_w20['Ds_twist']:.4f}")
    print(f"         Nb=5: p_imp={st5['p_imp']:.4f}, p_lat={st5['p_lat']:.4f} | F_in={st5['F_intra']:.4f}, Ds={st5['Ds_twist']:.4f} "
          f"(dF={abs(st5['F_intra']-st_w20['F_intra'])/st_w20['F_intra']*100:.1f}%, dDs={abs(st5['Ds_twist']-st_w20['Ds_twist'])/st_w20['Ds_twist']*100:.1f}%)", flush=True)

    # Parallel pool for: XY MC, Grid Convergence [1e], 59 T=0 jobs, Near-HF diagnostics, 155 finite-T jobs
    xy_jobs = []
    for L in (12, 24):
        for T in (0.86, 0.92, 0.98):
            xy_jobs.append(("2d", 1, 0.0, L, T, 400, 900, 100 + L))
        for T in (1.06, 1.16, 1.28):
            xy_jobs.append(("2d", 2, 0.053, L, T, 400, 900, 200 + L))
    for L, Lz in ((10, 10), (14, 14)):
        for T in (2.12, 2.20, 2.28):
            xy_jobs.append(("3d", 1.0, L, Lz, T, 450, 900, 300 + L))
    for L, Lz in ((12, 4), (24, 8)):
        for T in (1.02, 1.08, 1.14):
            xy_jobs.append(("3d", 0.006, L, Lz, T, 750, 1400, 400 + L))

    grids_conv = [(48, 12), (64, 32), (96, 48), (128, 64), (192, 96)]
    grid_jobs = [
        ("kgrid", "Hg1201", 5.45, 12, grids_conv),
        ("kgrid", "Hg1201", 5.15, 12, grids_conv),
        ("kgrid", "CaCuO2", 5.75, 12, grids_conv),
        ("kgrid", "Hg1201", 5.45, 24, grids_conv),
        ("kgrid", "Hg1201", 5.15, 24, grids_conv),
        ("kgrid", "CaCuO2", 5.75, 24, grids_conv),
        ("kgrid", "Hg1201", 5.45, 32, [(128, 64)]),
        ("kgrid", "CaCuO2", 5.75, 32, [(128, 64)]),
        ("fT_kgrid", "Hg1201", 5.45, 0.015, [(48, 12), (64, 32), (96, 48), (128, 64)]),
        ("fT_kgrid", "Hg1201", 5.45, 0.025, [(48, 12), (64, 32), (96, 48), (128, 64)]),
        ("caxis", "CaCuO2", 5.95, "infinite", [(12, 16), (24, 16), (32, 16)]),
        ("caxis", "Bi2212", 6.45, "bilayer", [(12, 16), (24, 16), (32, 16)]),
    ]

    t0_jobs = (
        make_T0_jobs("CaCuO2", "CaCuO2", [6.35, 6.55, 6.80, 7.05, 7.35, 6.15, 5.95, 5.75, 5.62, 5.50, 4.90, 4.55])
        + make_T0_jobs("CaCuO2_NORM", "CaCuO2", [5.75], allow_sc=False, do_bu=False)
        + make_T0_jobs("Hg1201", "Hg1201", [6.20, 6.50, 6.80, 7.10, 5.70, 5.45, 5.15, 4.55])
        + make_T0_jobs("CaCuO2_d0", "CaCuO2_d0", [6.35], do_bu=False)
        + make_T0_jobs("Bi2201_d253", "Bi2201_d253", [4.95], do_bu=False)
        + make_T0_jobs("Bi2212", "Bi2212", [6.75, 6.60, 7.05, 7.65, 8.00, 6.45, 6.15, 5.55, 5.25])
        + make_T0_jobs("Bi2212_NORM", "Bi2212", [6.15], allow_sc=False, do_bu=False)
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

    nb4_hf_jobs = [("Bi2212", 8.00), ("CaCuO2", 7.65), ("CaCuO2", 7.35)]
    # Multi-branch Nb=6 (Nk_dmft=24) verification jobs covering all near-half-filling, bistable, and finite-doping points
    nb6_hf_jobs = (
        [("Bi2212", "SC", mu, True, True) for mu in (6.45, 7.65, 7.85, 8.00, 8.05, 8.10, 8.13, 8.15, 8.16, 8.17, 8.20)]
        + [("Bi2212", "SC_pos", 7.65, True, True)]
        + [("Bi2212", "MottVM0", mu, False, True) for mu in (7.85, 8.00, 8.05, 8.10, 8.13, 8.15, 8.16, 8.17, 8.20)]
        + [("Bi2212", "NORM_neg", mu, False, True) for mu in (8.00, 8.05, 8.10, 8.15, 8.20)]
        + [("CaCuO2", "SC_neg", mu, True, True) for mu in (6.55, 7.05, 7.35, 7.50, 7.60, 7.65, 7.70, 7.75, 7.80)]
        + [("CaCuO2", "SC_pos", mu, True, True) for mu in (7.35, 7.50, 7.60)]
        + [("CaCuO2", "NORM", mu, False, mu >= 7.65) for mu in (7.35, 7.50, 7.60, 7.65, 7.70, 7.75, 7.80)]
        + [("CaCuO2", "NORM_neg", mu, False, True) for mu in (7.65, 7.70, 7.75, 7.80)]
    )
    # Direct unassisted cross-seed & local-stability tests (submitted FIRST in pool to avoid straggling)
    nb6_cross_jobs = [
        # (label, mat, mu, seed_key, w_override, max_iter, min_iter, mix, tol, eval_stiff)
        ("Bi2212_8.00_from_7.85SC",   "Bi2212", 8.00, "Bi2212|SC|7.85",       None,  36, 4, 0.65, 2.0e-4, True),
        ("Bi2212_8.00_from_MottVM0",  "Bi2212", 8.00, "Bi2212|MottVM0|8.00",  0.004, 16, 16, 0.65, 1.0e-6, True),
        ("Bi2212_8.00_from_NORMneg",  "Bi2212", 8.00, "Bi2212|NORM_neg|8.00", 0.004, 36, 4, 0.65, 2.0e-4, True),
        ("CaCuO2_7.65_from_MottPos",  "CaCuO2", 7.65, "CaCuO2|NORM|7.65",     0.005, 16, 16, 0.65, 1.0e-6, True),
        ("CaCuO2_7.65_from_NORMneg",  "CaCuO2", 7.65, "CaCuO2|NORM|7.50",     0.005, 42, 4, 0.65, 2.0e-4, True),
        ("CaCuO2_7.05_from_MottPos",  "CaCuO2", 7.05, "CaCuO2|NORM|7.65",     0.005, 32, 4, 0.65, 2.0e-4, True),
    ]

    dome_mus = {
        "CaCuO2":    [7.35, 7.05, 6.80, 6.55, 6.35, 6.15, 5.95, 5.75, 5.62, 5.50, 4.90],
        "CaCuO2_V0": [2.20, 1.90, 1.60, 1.30, 1.00, 0.70],
        "Hg1201":    [7.10, 6.80, 6.50, 6.20, 5.70, 5.45, 5.15, 4.55],
        "Bi2212":    [8.00, 7.65, 7.05, 6.75, 6.60, 6.45, 6.15, 5.55],
        "Bi2201":    [7.45, 6.75, 6.40, 6.05, 5.70, 5.35],
    }
    T_grid_fT = [0.015, 0.025, 0.035, 0.045, 0.056]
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
    fT_jobs.sort(key=lambda j: -j[7])

    # Unified forked ProcessPoolExecutor (zero worker ED rebuilds, zero inter-stage barriers)
    mp_ctx = mp.get_context("fork") if "fork" in mp.get_all_start_methods() else None
    t_pool0 = time.time()
    pool = ProcessPoolExecutor(max_workers=n_workers, mp_context=mp_ctx)
    try:
        # Submit heaviest jobs first to minimize tail straggling
        fut_nb6x = [pool.submit(_worker_nb6_cross, j) for j in nb6_cross_jobs]
        fut_gc   = [pool.submit(_worker_grid_conv, j) for j in grid_jobs]
        fut_ft   = [pool.submit(_worker_finiteT_one, j) for j in fT_jobs]
        fut_t0   = [pool.submit(_worker_T0_one, j) for j in t0_jobs]
        fut_nb6  = [pool.submit(_worker_nb6_one, j) for j in nb6_hf_jobs]
        fut_nb4  = [pool.submit(_worker_nb4_hf, j) for j in nb4_hf_jobs]
        fut_xy   = [pool.submit(_worker_xy_mc, j) for j in xy_jobs]

        nb6_cross_res = [f.result() for f in fut_nb6x]
        gc_res        = [f.result() for f in fut_gc]
        fT_pts        = [f.result() for f in fut_ft]
        t0_results    = [f.result() for f in fut_t0]
        nb6_hf_res    = [f.result() for f in fut_nb6]
        nb4_hf_res    = [f.result() for f in fut_nb4]
        xy_res        = [f.result() for f in fut_xy]
    finally:
        pool.shutdown(wait=True)
    t_pool_s = time.time() - t_pool0

    # Print [1e] Momentum-grid convergence results
    print(f"\n  [1e] Momentum-grid convergence study (unified parallel pool: {t_pool_s:.1f}s total):")
    for item in gc_res:
        if item[0] == "kgrid":
            _, mat, mu, nkd, rows = item
            if len(rows) > 1:
                ref = rows[-1][4]
                line = " | ".join(f"{nx}x{ny}={ds:.5f}({(ds-ref)/ref*100:+.2f}%)" for nx, ny, _, _, ds in rows)
                print(f"       {mat:6s} mu={mu:.2f} (Nk_dmft={nkd:2d}): {line}")
                ds_128 = [x[4] for x in rows if x[0] == 128 and x[1] == 64][0]
                assert abs(ds_128 - ref) / ref < 0.002, f"128x64 not converged vs 192x96: {ds_128} vs {ref}"
            else:
                nx, ny, pl, fi, ds = rows[0]
                print(f"       {mat:6s} mu={mu:.2f} (Nk_dmft={nkd:2d}, {nx}x{ny}): p_lat={pl:.5f}, F_in={fi:.5f}, Ds={ds:.5f}")
        elif item[0] == "fT_kgrid":
            _, mat, mu, T, rows = item
            ref = rows[-1][2]
            line = " | ".join(f"{nx}x{ny}={ds:.5f}({(ds-ref)/ref*100:+.2f}%)" for nx, ny, ds in rows)
            print(f"       Finite-T {mat} mu={mu:.2f} T={T:.3f} (Nk_dmft=24): {line}")
        elif item[0] == "caxis":
            _, mat, mu, geom, rows = item
            ref = rows[-1][2]
            line = " | ".join(f"{nxy}x{nz}={dz:.6f}({(dz-ref)/ref*100:+.2f}%)" for nxy, nz, dz in rows)
            print(f"       c-axis {mat} mu={mu:.2f} ({geom}): {line}")

    # Print [1f-b] Classical XY MC results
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
            i1 = int(np.where(diff <= 0)[0][0]); i0 = i1 - 1
            tcs[L] = Ts[i0] + (Ts[i1] - Ts[i0]) * diff[i0] / (diff[i0] - diff[i1])
        inv1 = 1.0 / (np.log(12) ** 2); inv2 = 1.0 / (np.log(24) ** 2)
        return float(tcs[24] - (tcs[12] - tcs[24]) * inv2 / (inv1 - inv2))
    def _binder_cross(eta, s1, s2):
        p1 = sorted(g3d[(eta, *s1)]); p2 = sorted(g3d[(eta, *s2)])
        Ts = np.array([x[0] for x in p1])
        diff = np.array([x[1] for x in p2]) - np.array([x[1] for x in p1])
        i1 = int(np.where(diff <= 0)[0][0]); i0 = i1 - 1
        return float(Ts[i0] + (Ts[i1] - Ts[i0]) * diff[i0] / (diff[i0] - diff[i1]))
    mc_2d = _bkt_extrap(1, 0.0)
    mc_bi = _bkt_extrap(2, 0.053)
    mc_3d_iso = _binder_cross(1.0, (10, 10), (14, 14))
    mc_3d_ca = _binder_cross(0.006, (12, 4), (24, 8))
    print(f"\n  [1f-b] Classical XY MC: 2D XY={mc_2d:.4f} (exact 0.8929), "
          f"Bi2212 bilayer(eta=0.053)={mc_bi:.4f} (+{(mc_bi/0.89294-1)*100:.1f}%), "
          f"CaCuO2 3D-XY(eta=0.006)={mc_3d_ca:.4f} (+{(mc_3d_ca/0.89294-1)*100:.1f}%), "
          f"iso 3D-XY={mc_3d_iso:.4f} (exact 2.2018)")
    assert 0.85 < mc_2d < 0.95 and 0.99 < mc_bi < 1.10 and 1.02 < mc_3d_ca < 1.16 and 2.10 < mc_3d_iso < 2.28

    by_tag = defaultdict(list)
    for r in t0_results:
        by_tag[r["tag"]].append(r)
    t0_map = {(r["tag"], round(r["mu"], 3)): r for r in t0_results}
    max_t0_res = max(r["diff"] for r in t0_results)
    print(f"\nCompleted {len(t0_results)} converged T=0 points (Nk_dmft=24, 128x64, c-axis 32x16; max residual={max_t0_res:.2e}).")
    assert max_t0_res < 3.0e-4, f"T=0 fixed-point residual too large: {max_t0_res}"

    ca_n = by_tag["CaCuO2_NORM"][0]; bi_n = by_tag["Bi2212_NORM"][0]
    print(f"  [1g] Normal-state gauge invariance (128x64): CaCuO2 Ds_par={ca_n['Ds_tw']:.6f}, Ds_perp={ca_n['Ds_z']:.2e} | "
          f"Bi2212 Ds_par={bi_n['Ds_tw']:.6f}, Ds_perp={bi_n['Ds_z']:.2e}")
    assert abs(ca_n["Ds_tw"]) < 5e-4 and abs(ca_n["Ds_z"]) < 5e-6
    assert abs(bi_n["Ds_tw"]) < 5e-4 and abs(bi_n["Ds_z"]) < 1e-6

    # SECTION 2: Published Benchmarks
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

    r_sig = t0_map[("CaCuO2", 6.55)]
    print(f"  [2d] Static self-energy Sigma_inf in CaCuO2 (mu=6.55, p_lat={r_sig['p_lat']:.3f}): "
          f"Sigma11_01(inf)={r_sig['S_inf_01']:+.4f}|t1|, Sigma12_01(inf)={r_sig['S_inf_05']:+.4f}|t1|")
    assert r_sig["S_inf_01"] < -0.25 and abs(r_sig["S_inf_05"]) > 0.04

    print("\n  [2e] CaCuO2 (alpha, xi) scaling (dual opposite role of V_ij vs Schmid Fig. 9a):")
    ax_tags = ["ax_08_10", "ax_10_10", "ax_12_10", "ax_12_00", "ax_12_06", "ax_12_12"]
    ax_map = {t: by_tag[t][0] for t in ax_tags}
    for t, a, x in [("ax_08_10",0.8,1.0),("ax_10_10",1.0,1.0),("ax_12_10",1.2,1.0),("ax_12_00",1.2,0.0),("ax_12_06",1.2,0.6),("ax_12_12",1.2,1.2)]:
        r = ax_map[t]
        print(f"       a={a:.1f}, xi={x:.1f} | p_lat={r['p_lat']:.3f} | F_in={r['F_in']:.4f} | Ds={r['Ds_tw']:.4f} | Z={r['Z_an']:.3f} | Dsc={r['Dsc_meV']:5.1f}meV | docc={r['docc']:.4f}")
    assert ax_map["ax_12_12"]["F_in"] < ax_map["ax_12_00"]["F_in"] - 0.025
    assert ax_map["ax_12_12"]["Ds_tw"] > ax_map["ax_12_00"]["Ds_tw"] * 1.15
    assert ax_map["ax_12_12"]["docc"] > ax_map["ax_12_00"]["docc"] * 1.25

    # SECTION 3: T = 0 Material-Specific Tables & Experimental Penetration Depths
    print("\n" + "=" * 78)
    print("SECTION 3: CONVERGED T = 0 TABLES (Nk_dmft=24, 128x64, c-axis 32x16)")
    print("=" * 78)
    for tag in ["CaCuO2", "CaCuO2_V0", "Hg1201", "Bi2212", "Bi2201"]:
        rows = sorted(by_tag[tag], key=lambda x: x["p_lat"])
        print(f"\n  --- {tag} (T=0; * denotes p < 0.04 Nb=4 Mott-boundary regime, see Sec. 4) ---")
        print(f"  {'mu':>5s} | {'p_imp':>5s} {'p_lat':>5s} | {'F_in':>6s} {'Dsc_mV':>6s} {'Z_an':>5s} | {'Ds_tw':>6s} {'Ds_bu':>6s} {'tw/bu':>5s} {'tw/ZD':>5s} | {'Ds_z':>7s} {'lam^-2':>6s}")
        for r in rows:
            zd = r["Z_an"] * r["D_drude"]
            tw_bu = r["Ds_tw"] / r["Ds_bu"] if abs(r["Ds_bu"]) > 1e-6 else 0.0
            tw_zd = r["Ds_tw"] / zd if zd > 1e-6 else 0.0
            fl = " *" if r["p_lat"] < 0.04 else ""
            print(f"  {r['mu']:5.2f} | {r['p_imp']:5.3f} {r['p_lat']:5.3f} | {r['F_in']:6.4f} {r['Dsc_meV']:6.1f} {r['Z_an']:5.3f} | "
                  f"{r['Ds_tw']:6.4f} {r['Ds_bu']:6.4f} {tw_bu:5.3f} {tw_zd:5.2f} | {r['Ds_z']:7.5f} {r['lam_inv2']:6.1f}{fl}")

    ca_opt = t0_map[("CaCuO2", 5.95)]
    gam_ca = (AB_INITIO["CaCuO2"]["a_nm"] / AB_INITIO["CaCuO2"]["d_nm"]) * np.sqrt(ca_opt["Ds_tw"] / ca_opt["Ds_z"])
    lam_ca_nm = 1000.0 / np.sqrt(ca_opt["lam_inv2"])
    bi_opt = t0_map[("Bi2212", 6.45)]
    xi_J_bi = 1.0 / np.sqrt(2.0 * bi_opt["eta"])
    print(f"\n  [3a] Interlayer predictions: CaCuO2 (p={ca_opt['p_lat']:.3f}) eta={ca_opt['eta']:.5f}, "
          f"lambda_ab(0)={lam_ca_nm:.1f} nm (lam^-2={ca_opt['lam_inv2']:.1f} um^-2), lambda_c/lambda_ab={gam_ca:.1f}")
    print(f"       Bi2212 (p={bi_opt['p_lat']:.3f}) eta_bi={bi_opt['eta']:.5f}, Josephson length xi_J/a={xi_J_bi:.2f} "
          f"(apical-O bounds: a095 lam^-2={by_tag['Bi2212_a095'][0]['lam_inv2']:.1f}, a110 lam^-2={by_tag['Bi2212_a110'][0]['lam_inv2']:.1f} um^-2)")
    print(f"       CaCuO2 delta=0.0 screening (p_lat={by_tag['CaCuO2_d0'][0]['p_lat']:.3f}): Ds={by_tag['CaCuO2_d0'][0]['Ds_tw']:.4f}, lam^-2={by_tag['CaCuO2_d0'][0]['lam_inv2']:.1f} um^-2")
    print(f"       Bi2201 Table VI (d_Oap=2.53 A, p_lat={by_tag['Bi2201_d253'][0]['p_lat']:.3f}): Ds={by_tag['Bi2201_d253'][0]['Ds_tw']:.4f}, lam^-2={by_tag['Bi2201_d253'][0]['lam_inv2']:.1f} um^-2")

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
    assert all(0.90 < r < 2.15 for r in hg_ratios)

    print("\n  [3c] Point-by-point Bi2212 lambda_ab^-2(0, p) vs Anukool et al. (arXiv:0906.1993) & BKT-bound audit:")
    C_bi = C_CONV_EV_NM * abs(AB_INITIO["Bi2212"]["t"][0]) / AB_INITIO["Bi2212"]["d_nm"]
    for p, le, tc in BI2212_EXP:
        lt = float(np.interp(p, p_bi, l_bi))
        J0_e = 0.25 * abs(AB_INITIO["Bi2212"]["t"][0]) * EV_TO_K * (le / C_bi)
        print(f"       p={p:.3f}: exp={le:5.1f} um^-2 (Tc={tc:4.1f}K, Tc/J0={tc/J0_e:.3f}) | theory={lt:5.1f} um^-2 | ratio={lt/le:.2f}x")
    ds_phys_hg = abs(AB_INITIO["Hg1201"]["t"][0]) * float(np.interp(0.16, p_hg, d_hg))
    ds_phys_bi = abs(AB_INITIO["Bi2212"]["t"][0]) * float(np.interp(0.16, p_bi, d_bi))
    ds_phys_hg08 = abs(AB_INITIO["Hg1201"]["t"][0]) * float(np.interp(0.08, p_hg, d_hg))
    ds_phys_bi08 = abs(AB_INITIO["Bi2212"]["t"][0]) * float(np.interp(0.08, p_bi, d_bi))
    print(f"       Per-plane D_{{s,phys}} ratio Hg1201/Bi2212 at p=0.16: theory={ds_phys_hg/ds_phys_bi:.2f}x "
          f"(at p=0.08: {ds_phys_hg08/ds_phys_bi08:.2f}x; exp at p=0.16: 2.74x)")
    assert ds_phys_hg / ds_phys_bi > 1.90

    # SECTION 4: Near-Half-Filling Multi-Seed Bistability & Grand-Potential Decision
    print("\n" + "=" * 78)
    print("SECTION 4: NEAR-HALF-FILLING BISTABILITY & SFT GRAND-POTENTIAL ANALYSIS")
    print("=" * 78)
    print("  [4a] Nb=4 branch/seed sensitivity (Nk_dmft=24, with omega_SFT) & doping-identity audit:")
    m_bi = AB_INITIO["Bi2212"]; t1_bi = abs(m_bi["t"][0])
    r_bi8 = solve_extended_cdmft_c4v(ed0, [x/t1_bi for x in m_bi["t"]], m_bi["U"]/t1_bi, [x/t1_bi for x in m_bi["V"]],
                                     mu=8.00, T=0.0, params_init=WARM_T0["Bi2212|8.0"]["p"], chi_init=WARM_T0["Bi2212|8.0"]["c"],
                                     max_iter=3, min_iter=0, tol=2.5e-4, Nk_dmft=24)
    ks_p = np.linspace(-np.pi, np.pi, 32, endpoint=False) + np.pi / 32
    kxp, kyp = np.meshgrid(ks_p, ks_p, indexing="ij"); kxpf, kypf = kxp.ravel(), kyp.ravel()
    Hk_p, _ = eval_Hk_vk_I(r_bi8["hop_terms"], kxpf, kypf, Ax=0.0)
    S0_bi = r_bi8["S_site_all"][0]
    H_nb_p = np.zeros((len(kxpf), 8, 8), dtype=np.complex128)
    H_nb_p[:, :4, :4] = Hk_p - 8.0 * np.eye(4); H_nb_p[:, 4:, 4:] = -Hk_p + 8.0 * np.eye(4)
    G_w0 = np.linalg.inv(1j * r_bi8["iwn_all"][0] * np.eye(8) - H_nb_p - S0_bi[None, :, :])
    ph_per = np.exp(-1j * (kxpf[:, None] * RHO[None, :, 0] + kypf[:, None] * RHO[None, :, 1]))
    g_per_avg = np.mean(0.25 * np.einsum("ki,kij,kj->k", ph_per, G_w0[:, :4, :4], np.conj(ph_per)))
    g_tr_avg = np.mean(0.25 * np.trace(G_w0[:, :4, :4], axis1=1, axis2=2))
    per_diff = abs(g_per_avg - g_tr_avg)
    print(f"       Doping identity check (Bi2212 mu=8.00, 32x32 full BZ): |<G_per(k,iw0)> - (1/4)Tr G_loc(iw0)| = {per_diff:.2e} => p_per == p_lat identically")
    assert per_diff < 1e-13
    for r in nb4_hf_res:
        n = r["norm"]; ti = r["tiny"]; st = r["strg"]
        print(f"       {r['mat']} mu={r['mu']:.2f} (Nb=4):")
        print(f"         NORM     : p_imp={n[0]:+.4f} p_lat={n[1]:+.4f} Z={n[2]:.3f} eX={n[3]:+.3f} VX={n[4]:.3f} om_SFT={n[5]:+.6f}")
        print(f"         TINY_SEED: p_imp={ti[0]:+.4f} p_lat={ti[1]:+.4f} F_in={ti[2]:.4f} Ds={ti[3]:.4f} VX={ti[4]:.3f} WX={ti[5]:.3f} om_SFT={ti[6]:+.6f} (dOm={ti[6]-n[5]:+.6f})")
        print(f"         STRG_SEED: p_imp={st[0]:+.4f} p_lat={st[1]:+.4f} F_in={st[2]:.4f} Ds={st[3]:.4f} VX={st[4]:.3f} WX={st[5]:.3f} om_SFT={st[6]:+.6f} (dOm={st[6]-n[5]:+.6f})")
        if (r["mat"], round(r["mu"], 3)) in t0_map:
            sc = t0_map[(r["mat"], round(r["mu"], 3))]
            print(f"         SC_CONT  : p_imp={sc['p_imp']:+.4f} p_lat={sc['p_lat']:+.4f} F_in={sc['F_in']:.4f} Ds={sc['Ds_tw']:.4f} VX={sc['params'][5]:.3f} WX={sc['params'][6]:.3f}")

    print("\n  [4b-1] Nb=6 (Nk_dmft=24, 96x48 stiffness) UNASSISTED cross-seed & local-stability tests:")
    nb6x_map = {r["label"]: r for r in nb6_cross_res}
    for r in nb6_cross_res:
        w0_i = r["w_hist"][0]; wf_i = r["w_hist"][-1]
        flow = f"W:({w0_i[1]:+.4f},{w0_i[2]:+.4f})->({wf_i[1]:+.4f},{wf_i[2]:+.4f})"
        print(f"       {r['label']:26s} it={r['it']:2d} d={r['diff']:.1e} | p_lat={r['p_lat']:+.4f} F_in={r['F_in']:.4f} Ds={r['Ds_tw']:.5f} "
              f"eM={r['eM']:+.2f} VM={r['VM']:.3f} om_SFT={r['omega_sft']:+.6f} | {flow}")

    # Verify reviewer's exact bistability finding at Bi2212 mu=8.00 and CaCuO2 mu=7.65, plus uniqueness at CaCuO2 mu=7.05
    r_bi8_sc = nb6x_map["Bi2212_8.00_from_7.85SC"]
    r_bi8_m0 = nb6x_map["Bi2212_8.00_from_MottVM0"]
    r_bi8_nn = nb6x_map["Bi2212_8.00_from_NORMneg"]
    r_ca765_m0 = nb6x_map["CaCuO2_7.65_from_MottPos"]
    r_ca765_nn = nb6x_map["CaCuO2_7.65_from_NORMneg"]
    r_ca705_m0 = nb6x_map["CaCuO2_7.05_from_MottPos"]

    assert 0.055 < r_bi8_sc["F_in"] < 0.068 and 0.010 < r_bi8_sc["p_lat"] < 0.017 and abs(r_bi8_sc["W1"]) > 0.18
    assert abs(r_bi8_nn["F_in"] - r_bi8_sc["F_in"]) < 1e-3 and abs(r_bi8_nn["omega_sft"] - r_bi8_sc["omega_sft"]) < 1e-5
    assert r_bi8_m0["F_in"] < 0.002 and abs(r_bi8_m0["w_hist"][-1][1]) < abs(r_bi8_m0["w_hist"][4][1]) and abs(r_bi8_m0["w_hist"][-1][2]) < abs(r_bi8_m0["w_hist"][4][2]) and r_bi8_m0["Ds_tw"] < 2e-5
    assert r_bi8_sc["omega_sft"] < r_bi8_m0["omega_sft"] - 0.004
    assert r_ca765_m0["F_in"] < 0.002 and abs(r_ca765_m0["w_hist"][-1][1]) < abs(r_ca765_m0["w_hist"][4][1]) and abs(r_ca765_m0["w_hist"][-1][2]) < abs(r_ca765_m0["w_hist"][4][2]) and r_ca765_m0["Ds_tw"] < 2e-5
    assert 0.055 < r_ca765_nn["F_in"] < 0.068 and 0.003 < r_ca765_nn["p_lat"] < 0.008 and r_ca765_nn["omega_sft"] < r_ca765_m0["omega_sft"] - 0.0018

    nb6_map = {(r["mat"], r["branch"], round(r["mu"], 3)): r for r in nb6_hf_res}
    max_nb6_res = max(r["diff"] for r in nb6_hf_res)
    assert max_nb6_res < 5e-4, f"Nb=6 max residual too large: {max_nb6_res}"
    # Verify CaCuO2 mu=7.05 uniqueness from Mott seed vs SC warm start
    r_ca705_sc = nb6_map[("CaCuO2", "SC_neg", 7.05)]
    assert abs(r_ca705_m0["F_in"] - r_ca705_sc["F_in"]) < 5e-4 and abs(r_ca705_m0["Ds_tw"] - r_ca705_sc["Ds_tw"]) < 5e-4

    print(f"\n  [4b-2] Nb=6 Bi2212 coexistence & grand-potential decision (Nk_dmft=24; max residual={max_nb6_res:.1e}):")
    print(f"         {'mu':>5s} | {'SC p_imp':>8s} {'SC p_lat':>8s} {'F_in':>6s} {'Ds':>7s} {'om_SC':>10s} | "
          f"{'Mott(VM=0) p':>12s} {'om_Mott':>10s} | {'dOm(SC-M)':>10s} | {'Winner':>8s}")
    for mu in (7.85, 8.00, 8.05, 8.10, 8.13, 8.15, 8.16, 8.17, 8.20):
        rs = nb6_map[("Bi2212", "SC", mu)]; rm = nb6_map[("Bi2212", "MottVM0", mu)]
        dom = rs["omega_sft"] - rm["omega_sft"]
        win = "SC" if (rs["F_in"] > 0.005 and dom < 0) else "Mott"
        print(f"         {mu:5.2f} | {rs['p_imp']:+8.4f} {rs['p_lat']:+8.4f} {rs['F_in']:6.4f} {rs['Ds_tw']:7.5f} {rs['omega_sft']:+10.6f} | "
              f"{rm['p_lat']:+12.4f} {rm['omega_sft']:+10.6f} | {dom:+10.6f} | {win:>8s}")
    d16 = nb6_map[("Bi2212", "SC", 8.16)]["omega_sft"] - nb6_map[("Bi2212", "MottVM0", 8.16)]["omega_sft"]
    d17 = nb6_map[("Bi2212", "SC", 8.17)]["omega_sft"] - nb6_map[("Bi2212", "MottVM0", 8.17)]["omega_sft"]
    mu_c_bi = 8.16 + 0.01 * d16 / (d16 - d17)
    assert d16 < 0 < d17 and 8.160 < mu_c_bi < 8.168
    # Exact thermodynamic integration cross-check from common Mott endpoint mu=8.20 -> 8.00 (consistent 96x48, beta=80)
    mus_ti_bi_neg = [8.00, 8.05, 8.10, 8.15, 8.20]
    dn_bi_neg_lat = [nb6_map[("Bi2212", "NORM_neg", m)]["p_lat"] - nb6_map[("Bi2212", "SC", m)]["p_lat"] for m in mus_ti_bi_neg]
    dn_bi_neg_imp = [nb6_map[("Bi2212", "NORM_neg", m)]["p_imp"] - nb6_map[("Bi2212", "SC", m)]["p_imp"] for m in mus_ti_bi_neg]
    ti_bi_neg_lat = float(np.trapezoid(dn_bi_neg_lat, mus_ti_bi_neg))
    ti_bi_neg_imp = float(np.trapezoid(dn_bi_neg_imp, mus_ti_bi_neg))
    mus_ti_bi_vm0 = [8.00, 8.05, 8.10, 8.13, 8.15, 8.16, 8.17, 8.20]
    off_bi_820 = nb6_map[("Bi2212", "SC", 8.20)]["omega_sft"] - nb6_map[("Bi2212", "MottVM0", 8.20)]["omega_sft"]
    dn_bi_vm0_lat = [nb6_map[("Bi2212", "MottVM0", m)]["p_lat"] - nb6_map[("Bi2212", "SC", m)]["p_lat"] for m in mus_ti_bi_vm0]
    dn_bi_vm0_imp = [nb6_map[("Bi2212", "MottVM0", m)]["p_imp"] - nb6_map[("Bi2212", "SC", m)]["p_imp"] for m in mus_ti_bi_vm0]
    ti_bi_vm0_lat = float(np.trapezoid(dn_bi_vm0_lat, mus_ti_bi_vm0)) + off_bi_820
    ti_bi_vm0_imp = float(np.trapezoid(dn_bi_vm0_imp, mus_ti_bi_vm0)) + off_bi_820
    # Also compute TI crossing vs Mott(VM=0) and TI at mu=8.13 (p_lat=+0.0004)
    ti_bi_810_lat = float(np.trapezoid(dn_bi_vm0_lat[2:], mus_ti_bi_vm0[2:])) + off_bi_820
    ti_bi_813_lat = float(np.trapezoid(dn_bi_vm0_lat[3:], mus_ti_bi_vm0[3:])) + off_bi_820
    ti_bi_805_imp = float(np.trapezoid(dn_bi_vm0_imp[1:], mus_ti_bi_vm0[1:])) + off_bi_820
    ti_bi_810_imp = float(np.trapezoid(dn_bi_vm0_imp[2:], mus_ti_bi_vm0[2:])) + off_bi_820
    ti_bi_813_imp = float(np.trapezoid(dn_bi_vm0_imp[3:], mus_ti_bi_vm0[3:])) + off_bi_820
    mu_c_bi_ti_lat = 8.10 + 0.03 * (-ti_bi_810_lat) / (ti_bi_813_lat - ti_bi_810_lat)
    mu_c_bi_ti_imp = 8.05 + 0.05 * (-ti_bi_805_imp) / (ti_bi_810_imp - ti_bi_805_imp)
    # Quantify CDMFT SFT non-stationarity residual d(om_SFT)/dmu + n_lat (explaining the 4x SFT-vs-TI gap)
    sl_bi_sc = -(nb6_map[("Bi2212", "SC", 8.05)]["omega_sft"] - nb6_map[("Bi2212", "SC", 8.00)]["omega_sft"]) / 0.05
    nl_bi_sc = 1.0 - 0.5 * (nb6_map[("Bi2212", "SC", 8.00)]["p_lat"] + nb6_map[("Bi2212", "SC", 8.05)]["p_lat"])
    sl_bi_m0 = -(nb6_map[("Bi2212", "MottVM0", 8.05)]["omega_sft"] - nb6_map[("Bi2212", "MottVM0", 8.00)]["omega_sft"]) / 0.05
    nl_bi_m0 = 1.0 - 0.5 * (nb6_map[("Bi2212", "MottVM0", 8.00)]["p_lat"] + nb6_map[("Bi2212", "MottVM0", 8.05)]["p_lat"])
    print(f"         -> Bi2212 crossings vs Mott(VM=0): mu_c^SFT = {mu_c_bi:.4f}, mu_c^TI(n_lat) = {mu_c_bi_ti_lat:.4f}, mu_c^TI(n_imp) = {mu_c_bi_ti_imp:.4f} "
          f"(at mu=8.13 [p_lat=+0.0004]: F_in={nb6_map[('Bi2212','SC',8.13)]['F_in']:.4f}, Ds={nb6_map[('Bi2212','SC',8.13)]['Ds_tw']:.5f}, "
          f"dOm_SFT={nb6_map[('Bi2212','SC',8.13)]['omega_sft']-nb6_map[('Bi2212','MottVM0',8.13)]['omega_sft']:+.6f}, dOm_TI={ti_bi_813_lat:+.6f}/{ti_bi_813_imp:+.6f})")
    print(f"         -> Bi2212 TI cross-check (mu=8.20->8.00, 8-pt): vs Mott(VM=0) dOm_TI(n_lat)={ti_bi_vm0_lat:+.6f}, dOm_TI(n_imp)={ti_bi_vm0_imp:+.6f} | "
          f"vs NORM(eM<0) dOm_TI(n_lat)={ti_bi_neg_lat:+.6f}, dOm_TI(n_imp)={ti_bi_neg_imp:+.6f} (ALL < 0 => SC wins)")
    print(f"         -> Bi2212 SFT non-stationarity (8.00->8.05): SC -dOm/dmu={sl_bi_sc:.4f} vs n_lat={nl_bi_sc:.4f} (res={nl_bi_sc-sl_bi_sc:+.4f}) | "
          f"Mott -dOm/dmu={sl_bi_m0:.4f} vs n_lat={nl_bi_m0:.4f} (res={nl_bi_m0-sl_bi_m0:+.4f})")
    assert ti_bi_vm0_lat < -0.0008 and ti_bi_vm0_imp < -0.0005 and ti_bi_neg_lat < -0.0010 and 8.08 < mu_c_bi_ti_imp < mu_c_bi_ti_lat < 8.13
    r_bi765 = nb6_map[("Bi2212", "SC", 7.65)]; r_bi765p = nb6_map[("Bi2212", "SC_pos", 7.65)]; r_bi645 = nb6_map[("Bi2212", "SC", 6.45)]
    print(f"         -> Bi2212 finite-doping Nb=6: mu=7.65 SC(eM<0) p_lat={r_bi765['p_lat']:+.4f} F_in={r_bi765['F_in']:.4f} Ds={r_bi765['Ds_tw']:.5f} om={r_bi765['omega_sft']:+.6f} "
          f"(beats SC(eM>0) om={r_bi765p['omega_sft']:+.6f}) | mu=6.45 p_lat={r_bi645['p_lat']:+.4f} F_in={r_bi645['F_in']:.4f} Ds={r_bi645['Ds_tw']:.5f} (lam^-2={C_CONV_EV_NM*t1_bi/m_bi['d_nm']*r_bi645['Ds_tw']:.1f} um^-2)")

    print(f"\n  [4b-3] Nb=6 CaCuO2 multi-branch coexistence & grand-potential decision (Nk_dmft=24):")
    print(f"         {'mu':>5s} | {'SC(eM<0) p':>10s} {'F_in':>6s} {'Ds':>7s} {'om_neg':>10s} | "
          f"{'SC(eM>0) p':>10s} {'F_in':>6s} {'om_pos':>10s} | {'NORM p':>7s} {'om_NM':>10s} | {'Winner':>8s}")
    for mu in (7.35, 7.50, 7.60, 7.65, 7.70, 7.75, 7.80):
        r1 = nb6_map[("CaCuO2", "SC_neg", mu)]
        r2 = nb6_map.get(("CaCuO2", "SC_pos", mu))
        rn = nb6_map[("CaCuO2", "NORM", mu)]
        s2 = f"{r2['p_lat']:+10.4f} {r2['F_in']:6.4f} {r2['omega_sft']:+10.6f}" if r2 else f"{'---':>10s} {'---':>6s} {'---':>10s}"
        win = "SC(eM<0)" if (r1["F_in"] > 0.005 and r1["omega_sft"] < rn["omega_sft"]) else "Mott"
        print(f"         {mu:5.2f} | {r1['p_lat']:+10.4f} {r1['F_in']:6.4f} {r1['Ds_tw']:7.5f} {r1['omega_sft']:+10.6f} | "
              f"{s2} | {rn['p_lat']:+7.4f} {rn['omega_sft']:+10.6f} | {win:>8s}")
    mus_ti_ca = [7.65, 7.70, 7.75, 7.80]
    off_ca_780 = nb6_map[("CaCuO2", "SC_neg", 7.80)]["omega_sft"] - nb6_map[("CaCuO2", "NORM", 7.80)]["omega_sft"]
    dn_ca_lat = [nb6_map[("CaCuO2", "NORM", m)]["p_lat"] - nb6_map[("CaCuO2", "SC_neg", m)]["p_lat"] for m in mus_ti_ca]
    dn_ca_imp = [nb6_map[("CaCuO2", "NORM", m)]["p_imp"] - nb6_map[("CaCuO2", "SC_neg", m)]["p_imp"] for m in mus_ti_ca]
    ti_ca_lat = float(np.trapezoid(dn_ca_lat, mus_ti_ca)) + off_ca_780
    ti_ca_imp = float(np.trapezoid(dn_ca_imp, mus_ti_ca)) + off_ca_780
    dn_ca_n_lat = [nb6_map[("CaCuO2", "NORM_neg", m)]["p_lat"] - nb6_map[("CaCuO2", "SC_neg", m)]["p_lat"] for m in mus_ti_ca]
    dn_ca_n_imp = [nb6_map[("CaCuO2", "NORM_neg", m)]["p_imp"] - nb6_map[("CaCuO2", "SC_neg", m)]["p_imp"] for m in mus_ti_ca]
    ti_ca_n_lat = float(np.trapezoid(dn_ca_n_lat, mus_ti_ca))
    ti_ca_n_imp = float(np.trapezoid(dn_ca_n_imp, mus_ti_ca))
    ti_ca_770_lat = float(np.trapezoid(dn_ca_lat[1:], mus_ti_ca[1:])) + off_ca_780
    ti_ca_770_imp = float(np.trapezoid(dn_ca_imp[1:], mus_ti_ca[1:])) + off_ca_780
    ti_ca_770_n_lat = float(np.trapezoid(dn_ca_n_lat[1:], mus_ti_ca[1:]))
    sl_ca_sc = -(nb6_map[("CaCuO2", "SC_neg", 7.70)]["omega_sft"] - nb6_map[("CaCuO2", "SC_neg", 7.65)]["omega_sft"]) / 0.05
    nl_ca_sc = 1.0 - 0.5 * (nb6_map[("CaCuO2", "SC_neg", 7.65)]["p_lat"] + nb6_map[("CaCuO2", "SC_neg", 7.70)]["p_lat"])
    sl_ca_nm = -(nb6_map[("CaCuO2", "NORM", 7.70)]["omega_sft"] - nb6_map[("CaCuO2", "NORM", 7.65)]["omega_sft"]) / 0.05
    nl_ca_nm = 1.0 - 0.5 * (nb6_map[("CaCuO2", "NORM", 7.65)]["p_lat"] + nb6_map[("CaCuO2", "NORM", 7.70)]["p_lat"])
    r_ca705 = nb6_map[("CaCuO2", "SC_neg", 7.05)]; r_ca655 = nb6_map[("CaCuO2", "SC_neg", 6.55)]
    print(f"         -> CaCuO2 TI cross-check (mu=7.80->7.65): vs Mott(eM>0)+off dOm_TI(n_lat)={ti_ca_lat:+.6f}, dOm_TI(n_imp)={ti_ca_imp:+.6f} | "
          f"vs NORM(eM<0) dOm_TI(n_lat)={ti_ca_n_lat:+.6f}, dOm_TI(n_imp)={ti_ca_n_imp:+.6f} (ALL < 0 => SC(eM<0) wins)")
    print(f"         -> CaCuO2 TI at mu=7.70 [p_lat=+0.0011]: vs Mott(eM>0) dOm_TI={ti_ca_770_lat:+.6f}/{ti_ca_770_imp:+.6f}, vs NORM(eM<0) {ti_ca_770_n_lat:+.6f} (ALL < 0 => SC wins)")
    print(f"         -> CaCuO2 SFT non-stationarity (7.65->7.70): SC -dOm/dmu={sl_ca_sc:.4f} vs n_lat={nl_ca_sc:.4f} (res={nl_ca_sc-sl_ca_sc:+.4f}) | "
          f"Mott -dOm/dmu={sl_ca_nm:.4f} vs n_lat={nl_ca_nm:.4f} (res={nl_ca_nm-sl_ca_nm:+.4f})")
    print(f"         -> CaCuO2 finite-doping Nb=6 (unique SC): mu=7.05 p_lat={r_ca705['p_lat']:+.4f} F_in={r_ca705['F_in']:.4f} Ds={r_ca705['Ds_tw']:.5f} -> "
          f"mu=6.55 p_lat={r_ca655['p_lat']:+.4f} F_in={r_ca655['F_in']:.4f} ({(r_ca655['F_in']/r_ca705['F_in']-1)*100:+.1f}%) Ds={r_ca655['Ds_tw']:.5f} ({(r_ca655['Ds_tw']/r_ca705['Ds_tw']-1)*100:+.1f}%)")
    assert nb6_map[("CaCuO2", "SC_neg", 7.35)]["omega_sft"] < nb6_map[("CaCuO2", "SC_pos", 7.35)]["omega_sft"] - 0.001
    assert nb6_map[("CaCuO2", "SC_neg", 7.65)]["omega_sft"] < nb6_map[("CaCuO2", "NORM", 7.65)]["omega_sft"] - 0.0018
    assert ti_ca_lat < -0.0002 and ti_ca_imp < -0.0001 and ti_ca_n_lat < -0.0003 and ti_ca_n_imp < -0.0003 and ti_ca_770_lat < 0 and ti_ca_770_imp < 0
    assert nb6_map[("CaCuO2", "SC_neg", 7.80)]["F_in"] < 0.002 and nb6_map[("CaCuO2", "SC_neg", 7.80)]["Ds_tw"] < 1e-5
    assert r_ca655["Ds_tw"] > r_ca705["Ds_tw"] * 1.50 and r_ca655["F_in"] < r_ca705["F_in"]

    # [4b-4] SFT quadrature convergence check (n_gl=24 vs 40) on Bi2212 mu=8.00 SC & Mott
    q40_sc = _solve_nb6_core(ed6_chk, "Bi2212", 8.00, WARM_NB6_V2["Bi2212|SC|8.00"]["p"], WARM_NB6_V2["Bi2212|SC|8.00"]["c"],
                             allow_sc=True, Nk_dmft=24, max_iter=1, min_iter=1, eval_stiff=False, n_gl_sft=40)["omega_sft"]
    q40_m0 = _solve_nb6_core(ed6_chk, "Bi2212", 8.00, WARM_NB6_V2["Bi2212|MottVM0|8.00"]["p"], WARM_NB6_V2["Bi2212|MottVM0|8.00"]["c"],
                             allow_sc=False, Nk_dmft=24, max_iter=1, min_iter=1, eval_stiff=False, n_gl_sft=40)["omega_sft"]
    dq_sc = abs(q40_sc - nb6_map[("Bi2212", "SC", 8.00)]["omega_sft"])
    dq_m0 = abs(q40_m0 - nb6_map[("Bi2212", "MottVM0", 8.00)]["omega_sft"])
    print(f"  [4b-4] SFT quadrature audit (Bi2212 mu=8.00, n_gl=24 vs 40): |dOm_SC|={dq_sc:.2e}, |dOm_Mott|={dq_m0:.2e}")
    assert dq_sc < 1e-8 and dq_m0 < 1e-8

    # [4c] High-T Boltzmann-Lehmann excited-state truncation audit (explaining T_c^MF lower bounds)
    ed_ft = ed0
    w_bl = WARM_FT["CaCuO2|6.55|0.056"]
    coeffs_bl = ed_ft.params_to_coeffs(w_bl["p"], tc_ca, 6.55)
    ev_bl = []
    for N_s in (6, 7, 8, 9, 10):
        for K_s in range(4):
            H_s = ed_ft.assemble_H(N_s, K_s, coeffs_bl, U_ca, V_ca[0], V_ca[1])
            evs = eigsh(H_s, k=min(12, H_s.shape[0] - 2), which="SA", return_eigenvectors=False, tol=1e-5)
            for j_s, e_s in enumerate(sorted(evs)):
                ev_bl.append((float(e_s), N_s, K_s, j_s))
    ev_bl.sort(); E0_bl = ev_bl[0][0]
    k_def = {8: 3, 7: 2, 9: 2, 6: 1, 10: 1}
    print("\n  [4c] Boltzmann-Lehmann thermal truncation audit (CaCuO2 mu=6.55, p=0.075):")
    for T_chk in (0.035, 0.045, 0.056, 0.070, 0.090):
        ws = np.array([np.exp(-(e - E0_bl) / T_chk) for e, _, _, _ in ev_bl])
        pr = ws / np.sum(ws)
        n_gt = int(np.sum(pr >= 1e-3))
        w_cov = sum(pr[i] for i, (_, N_s, _, j_s) in enumerate(ev_bl) if j_s < k_def.get(N_s, 0))
        print(f"       T={T_chk:.3f} ({T_chk*t1_ca*EV_TO_K:5.0f}K): states(p>=1e-3)={n_gt:3d}, default_kmap_Z_cov={w_cov:.4f}")

    # SECTION 5: Converged Finite-Temperature Superconducting Domes & Peak-Doping Hierarchy
    print("\n" + "=" * 78)
    print("SECTION 5: CONVERGED FINITE-TEMPERATURE DOMES (128x64 T<=0.015, 96x48 T>=0.025)")
    print("=" * 78)
    curve_map = defaultdict(list)
    for pt in fT_pts:
        curve_map[(pt["tag"], round(pt["mu"], 3))].append(pt)
    for k in curve_map:
        curve_map[k].sort(key=lambda x: x["T"])
    max_ft_res = max(pt["diff"] for pt in fT_pts)
    med_ft_res = float(np.median([pt["diff"] for pt in fT_pts]))
    print(f"Completed {len(fT_pts)} converged finite-T points across {len(curve_map)} doping curves "
          f"(median residual={med_ft_res:.2e}, max={max_ft_res:.2e}).\n")
    assert med_ft_res < 4.0e-4 and max_ft_res < 3.0e-3, f"Finite-T residual too large: med={med_ft_res}, max={max_ft_res}"

    r_XY_map = {"CaCuO2": 1.090, "CaCuO2_V0": 1.090, "Hg1201": 0.8929, "Bi2212": 1.035, "Bi2201": 0.8929}
    dome_peaks = {}

    for tag in ["CaCuO2", "CaCuO2_V0", "Hg1201", "Bi2212", "Bi2201"]:
        mat_key = "CaCuO2" if tag == "CaCuO2_V0" else tag
        t1_K = abs(AB_INITIO[mat_key]["t"][0]) * EV_TO_K
        r_xy = r_XY_map[tag]
        print(f"  === FINITE-T DOME: {tag} (|t1|={t1_K:.0f} K, r_XY={r_xy:.4f}; * denotes p<0.04 Nb=4 Mott-boundary regime) ===")
        print(f"  {'mu':>5s} | {'p0_lat':>6s} {'pT_lat':>6s} | {'F_in(0)':>7s} {'Ds(0)':>6s} | "
              f"{'Tc_MF':>7s} | {'Tc_BKT':>6s} {'(K)':>5s} | {'Tc_XY':>6s} {'(K)':>5s} | {'Tc_lowV':>6s} | {'TcXY/J0':>7s}")
        best = {k: (0.0, 0.0) for k in ("f", "bkt", "xy", "lv", "ds")}
        best_rel = {k: (0.0, 0.0) for k in ("f", "bkt", "xy", "lv", "ds")}
        for mu in dome_mus[tag]:
            r0 = t0_map[(tag, round(mu, 3))]
            pts = curve_map[(tag, round(mu, 3))]
            Ts = np.array([0.0] + [p["T"] for p in pts])
            Ds = np.array([r0["Ds_tw"]] + [p["Ds_tw"] for p in pts])
            Fs = np.array([r0["F_in"]] + [p["F_in"] for p in pts])
            pT = pts[min(1, len(pts) - 1)]["p_lat"]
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
            p0 = r0["p_lat"]
            fl = " *" if p0 < 0.04 else ""
            for key, val in [("f", r0["F_in"]), ("bkt", tc_bkt*t1_K), ("xy", tc_xy*t1_K), ("lv", tc_lowV*t1_K), ("ds", r0["Ds_tw"])]:
                if val > best[key][0]: best[key] = (val, p0)
                if p0 >= 0.04 and val > best_rel[key][0]: best_rel[key] = (val, p0)
            print(f"  {mu:5.2f} | {p0:6.3f} {pT:6.3f} | {r0['F_in']:7.4f} {r0['Ds_tw']:6.4f} | "
                  f"{mf_str:>7s} | {tc_bkt:6.4f} {tc_bkt*t1_K:5.1f} | {tc_xy:6.4f} {tc_xy*t1_K:5.1f} | "
                  f"{tc_lowV*t1_K:5.1f}K | {(tc_xy*t1_K)/max(J0_K,1e-9):7.3f}{fl}")
        # Verify ALL-doping peak equals full T=0 table peak for Ds(0) and F_in(0)
        all_t0_ds = max((r["Ds_tw"], r["p_lat"]) for r in by_tag[tag])
        assert abs(best["ds"][0] - all_t0_ds[0]) < 1e-9, f"{tag}: dome Ds peak differs from full T=0 scan!"
        assert best == best_rel, f"{tag}: peak shifts when excluding p<0.04!"
        dome_peaks[tag] = best
        print(f"    -> Peaks (all computed dopings = p>=0.04): F_in={best['f'][0]:.4f}@p={best['f'][1]:.3f} | "
              f"Tc_BKT={best['bkt'][0]:.1f}K@p={best['bkt'][1]:.3f} | Tc_XY={best['xy'][0]:.1f}K@p={best['xy'][1]:.3f} | "
              f"Tc_lowV={best['lv'][0]:.1f}K@p={best['lv'][1]:.3f} | Ds(0)={best['ds'][0]:.4f}@p={best['ds'][1]:.3f}\n")

    # Core physics assertions across all converged domes:
    # 1. Exact hierarchy: p(F_in) == p(Tc_BKT) <= p(Tc_XY) <= p(Tc_lowV) <= p(Ds(0))
    for tag in ("CaCuO2", "Hg1201", "Bi2212", "Bi2201"):
        pf = dome_peaks[tag]["f"][1]; pbkt = dome_peaks[tag]["bkt"][1]
        pxy = dome_peaks[tag]["xy"][1]; plv = dome_peaks[tag]["lv"][1]; pds = dome_peaks[tag]["ds"][1]
        assert abs(pbkt - pf) < 1e-6, f"{tag}: expected bare BKT peak {pbkt} == F_in peak {pf}"
        assert pxy > pf + 0.008, f"{tag}: expected parameter-free XY peak {pxy} > F_in peak {pf}"
        assert plv > pf + 0.020, f"{tag}: expected assumed low-mu_v peak {plv} > F_in peak {pf} + 0.02"
        assert pds > pf + 0.040, f"{tag}: expected Ds(0) peak {pds} > F_in peak {pf} + 0.04"

    # 2. Dual opposite role of V_ij on CaCuO2: V1..V9 lowers peak F_in while RAISING peak Ds(0), Tc_XY, Tc_lowV!
    assert dome_peaks["CaCuO2"]["f"][0] < dome_peaks["CaCuO2_V0"]["f"][0] - 0.03
    assert dome_peaks["CaCuO2"]["ds"][0] > dome_peaks["CaCuO2_V0"]["ds"][0] * 1.20
    assert dome_peaks["CaCuO2"]["xy"][0] > dome_peaks["CaCuO2_V0"]["xy"][0] + 25.0
    assert dome_peaks["CaCuO2"]["lv"][0] > dome_peaks["CaCuO2_V0"]["lv"][0] + 15.0

    # 3. Reliable underdoped CaCuO2 (p=0.053) retains 97.6% of peak F_in while Ds(0) is 51.7% of peak!
    r_ca_u = t0_map[("CaCuO2", 6.80)]
    assert r_ca_u["F_in"] / dome_peaks["CaCuO2"]["f"][0] > 0.95
    assert r_ca_u["Ds_tw"] / dome_peaks["CaCuO2"]["ds"][0] < 0.55

    print("=" * 78)
    print(f"ALL VERIFICATION CHECKS PASSED! Total wall time: {time.time() - t_start:.1f}s")
    print("=" * 78)


if __name__ == "__main__":
    main()
