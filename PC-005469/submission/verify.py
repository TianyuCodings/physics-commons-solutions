#!/usr/bin/env python3
"""
Self-contained verification script for Physics Commons PC-005469 (PC-5469, issue #11949):
  Existence and superconducting role of the bonding d_{3z^2-r^2} gamma Fermi-surface
  pocket in pressurized bulk La3Ni2O7.

Dependencies: Python 3 standard library + numpy + scipy only (no network access, no external files).
Uses exact D4h irreducible-Brillouin-zone (IBZ) and bilayer mirror symmetry (verified to ~1e-15
against full-BZ reference in Section 1) with Anderson/Pulay DIIS fixed-point acceleration.

Reproduces every analytical identity, published benchmark, parameter-resolved Boltzmann & FLEX
Hall-sign analysis (including explicit positive-R_H gamma-free regimes), Matsubara-cutoff-converged
(Nw = 256 -> 512 -> 1024 -> 2048 -> 4096) 81.2 K critical submersion depth and s_+- vs d_{x^2-y^2}
competition, 32x32 Nw=2048 high-resolution audit & 4-probe discriminant matrix, exact enhancement
and contrast ratios, and converged 116.0 K bulk phase diagrams, double-counting decomposition,
FLEX T_c fits, and Jiang et al. (arXiv:2409.17861) pressure series reported in SOLUTION.md,
README.md, and CHANGES.md.
"""
import os
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"
os.environ["NUMEXPR_NUM_THREADS"] = "1"
os.environ.setdefault("MALLOC_MMAP_THRESHOLD_", "268435456")
os.environ.setdefault("MALLOC_TRIM_THRESHOLD_", "-1")
os.environ.setdefault("MALLOC_TOP_PAD_", "67108864")

import time
import multiprocessing as mp
from concurrent.futures import ProcessPoolExecutor, wait, FIRST_COMPLETED
import numpy as np
from scipy.fft import fft, ifft, fft2, ifft2, rfft, irfft, rfft2, irfft2, fftshift, ifftshift

# ==============================================================================
# 1. PHYSICAL CONSTANTS & PUBLISHED BULK HIGH-PRESSURE WANNIER TB MODELS (eV)
# ==============================================================================
E_CHG = 1.602176634e-19       # C
PHI0  = 2.067833848e-15       # T m^2
EPS0  = 8.8541878128e-12      # F / m
KB_EV = 8.617333262e-5        # eV / K

# Luo et al., PRL 131, 126001 (2023) [arXiv:2305.15564], Table 1 (GGA-PBE, 29.5 GPa)
LUO_GGA = dict(
    t1x=-0.483, t1z=-0.110, t2x=0.069, t2z=-0.017, t3=0.239, t4=-0.034,
    tpx=0.005, tpz=-0.635, ex=0.776, ez=0.409
)
# Wang, Zhang, Jiang (2025) [arXiv:2412.20465], Table 1 (Hybrid HSE06, HP bulk)
WANG_HSE = dict(
    t1x=-0.6003, t1z=-0.149, t2x=0.0391, t2z=-0.0007, t3=0.2679, t4=-0.072,
    tpx=0.038, tpz=-0.999, ex=1.2193, ez=0.0048
)
# Jiang et al., PRL 134, 076001 (2025) [arXiv:2409.17861], Tables 1 & 2 (GGA, 14.1-90 GPa)
JIANG_PRESSURE = {
    14.1: (dict(ex=0.728, ez=0.402, t1x=-0.470, t1z=-0.118, t3=0.235, tpx=0.008, tpz=-0.623, t2x=0.071, t2z=-0.018, t4=-0.036), 3.756, 20.020),
    29.8: (dict(ex=0.769, ez=0.417, t1x=-0.501, t1z=-0.126, t3=0.249, tpx=0.010, tpz=-0.651, t2x=0.072, t2z=-0.018, t4=-0.036), 3.686, 19.591),
    50.0: (dict(ex=0.833, ez=0.437, t1x=-0.535, t1z=-0.139, t3=0.269, tpx=0.010, tpz=-0.698, t2x=0.073, t2z=-0.016, t4=-0.042), 3.605, 18.976),
    90.0: (dict(ex=0.918, ez=0.461, t1x=-0.593, t1z=-0.155, t3=0.293, tpx=0.008, tpz=-0.753, t2x=0.071, t2z=-0.016, t4=-0.046), 3.450, 18.402),
}

TB_KEYS = ['t1x','t1z','t2x','t2z','t3','t4','tpx','tpz','ex','ez']
PERM = [0, 2, 1, 3]
PAIRS8 = [(0,0),(0,2),(2,0),(2,2),(1,1),(1,3),(3,1),(3,3)]
PA8 = np.array([p[0] for p in PAIRS8])
PB8 = np.array([p[1] for p in PAIRS8])
PA4 = PA8[:4]
PB4 = PB8[:4]

# Bilayer mirror symmetry (layer 0 <-> layer 1): exact 8 layer-0 matrix elements
L0_ROWS = np.array([0, 0, 0, 0, 2, 2, 2, 2])
L0_COLS = np.array([0, 1, 2, 3, 0, 1, 2, 3])
MAP44_TO_8 = np.array([
    [0, 1, 2, 3],
    [1, 0, 3, 2],
    [4, 5, 6, 7],
    [5, 4, 7, 6],
], dtype=np.int64)
S8_MAT = np.array([1.0, 1.0, -1.0, -1.0, -1.0, -1.0, 1.0, 1.0])
T8_PERM = np.array([0, 1, 4, 5, 2, 3, 6, 7], dtype=np.int64)
P4_T = np.array([0, 2, 1, 3], dtype=np.int64)
G_ROWS = np.array([[0, 0, 2, 2], [0, 0, 2, 2]], dtype=np.int64)
G_COLS = np.array([[0, 2, 0, 2], [1, 3, 1, 3]], dtype=np.int64)
F8_TO_VEC0 = np.array([[0, 2, 4, 6], [1, 3, 5, 7]], dtype=np.int64)
IDX32_MAT = np.arange(32, dtype=np.int64).reshape(2, 2, 2, 2, 2).transpose(2, 0, 4, 1, 3).ravel()
_SWAP_L = (1, 0, 3, 2)
_P8_IDX = {p: i for i, p in enumerate(PAIRS8)}
PERM32 = np.array([
    (_P8_IDX[(_SWAP_L[d], _SWAP_L[c])] * 8 + _P8_IDX[(_SWAP_L[b], _SWAP_L[a])])
    if (d & 1) else (_P8_IDX[(d, c)] * 8 + _P8_IDX[(b, a)])
    for (a, b) in PAIRS8[:4] for (c, d) in PAIRS8
], dtype=np.int64)
_IBZ_CACHE = {}
_DCT_CACHE = {}

def get_dct_mats(Nk):
    if Nk in _DCT_CACHE:
        return _DCT_CACHE[Nk]
    hk = Nk // 2
    m = hk + 1
    k = np.arange(m)[:, None]
    j = np.arange(m)[None, :]
    C = 2.0 * np.cos(np.pi * k * j / hk)
    C[:, 0] = 1.0
    C[:, -1] = (-1.0) ** np.arange(m)
    C = np.ascontiguousarray(C)
    C_T = np.ascontiguousarray(C.T)
    C_inv = np.ascontiguousarray(C / Nk)
    C_inv_T = np.ascontiguousarray(C_inv.T)
    ks = np.arange(1, hk)[:, None]
    js = np.arange(1, hk)[None, :]
    S = np.ascontiguousarray(2.0 * np.sin(np.pi * ks * js / hk))
    S_T = np.ascontiguousarray(S.T)
    S_inv = np.ascontiguousarray(S / Nk)
    S_inv_T = np.ascontiguousarray(S_inv.T)
    res = (C, C_T, C_inv, C_inv_T, S, S_T, S_inv, S_inv_T)
    _DCT_CACHE[Nk] = res
    return res

def _detect_workers(cap=20):
    n = os.cpu_count() or 1
    try:
        with open("/sys/fs/cgroup/cpu.max") as f:
            parts = f.read().split()
        if len(parts) == 2 and parts[0] != "max":
            n = min(n, max(1, int(parts[0]) // int(parts[1])))
    except OSError:
        pass
    return max(1, min(cap, n))

# ==============================================================================
# 2. HAMILTONIAN, INTERACTIONS, IBZ MAPS, AND EXACT ULTRA-FAST FLEX CORE
# ==============================================================================
def build_Hk(params, Nk):
    k = 2.0 * np.pi * np.arange(Nk) / Nk
    kx, ky = np.meshgrid(k, k, indexing='ij')
    cx, cy = np.cos(kx), np.cos(ky)
    Tx = 2*params['t1x']*(cx + cy) + 4*params['t2x']*cx*cy + params['ex']
    Tz = 2*params['t1z']*(cx + cy) + 4*params['t2z']*cx*cy + params['ez']
    V  = 2*params['t3']*(cx - cy)
    Vp = 2*params['t4']*(cx - cy)
    Hk = np.zeros((Nk, Nk, 4, 4), dtype=np.float64)
    Hk[:, :, 0, 0] = Tx; Hk[:, :, 1, 1] = Tx
    Hk[:, :, 2, 2] = Tz; Hk[:, :, 3, 3] = Tz
    Hk[:, :, 0, 1] = params['tpx']; Hk[:, :, 1, 0] = params['tpx']
    Hk[:, :, 2, 3] = params['tpz']; Hk[:, :, 3, 2] = params['tpz']
    Hk[:, :, 0, 2] = V;  Hk[:, :, 2, 0] = V
    Hk[:, :, 1, 3] = V;  Hk[:, :, 3, 1] = V
    Hk[:, :, 0, 3] = Vp; Hk[:, :, 3, 0] = Vp
    Hk[:, :, 1, 2] = Vp; Hk[:, :, 2, 1] = Vp
    return Hk, kx, ky

def build_Us_Uc_8(U, J):
    Up = U - 2*J; Jp = J
    layer = [0, 1, 0, 1]
    Us = np.zeros((8, 8), dtype=np.float64)
    Uc = np.zeros((8, 8), dtype=np.float64)
    for I, (a, b) in enumerate(PAIRS8):
        for J_, (c, d) in enumerate(PAIRS8):
            if layer[a] != layer[c]:
                continue
            if a == b == c == d:
                Us[I, J_] = U; Uc[I, J_] = U
            elif a == b and c == d and a != c:
                Us[I, J_] = J; Uc[I, J_] = 2*Up - J
            elif a == c and b == d and a != b:
                Us[I, J_] = Up; Uc[I, J_] = -Up + 2*J
            elif a == d and b == c and a != b:
                Us[I, J_] = Jp; Uc[I, J_] = Jp
    return Us, Uc

def find_bare_mu(E, T, target_n=3.0):
    lo, hi = -3.0, 3.0
    for _ in range(70):
        mid = 0.5*(lo + hi)
        n = 8.0 * np.mean(1.0 / (np.exp(np.clip((E - mid)/T, -60, 60)) + 1.0))
        if n < target_n: lo = mid
        else: hi = mid
    return 0.5*(lo + hi)

def get_ibz_maps(Nk):
    if Nk in _IBZ_CACHE:
        return _IBZ_CACHE[Nk]
    h = Nk // 2
    ibz_x, ibz_y = [], []
    coord_to_ibz = {}
    for ix in range(h + 1):
        for iy in range(ix + 1):
            coord_to_ibz[(ix, iy)] = len(ibz_x)
            ibz_x.append(ix); ibz_y.append(iy)
    ibz_x = np.array(ibz_x, dtype=np.int64)
    ibz_y = np.array(ibz_y, dtype=np.int64)

    full_idx = np.empty((Nk, Nk), dtype=np.int64)
    full_swap = np.empty((Nk, Nk), dtype=bool)
    for kx in range(Nk):
        ax = kx if kx <= h else Nk - kx
        for ky in range(Nk):
            ay = ky if ky <= h else Nk - ky
            if ax >= ay:
                full_idx[kx, ky] = coord_to_ibz[(ax, ay)]
                full_swap[kx, ky] = False
            else:
                full_idx[kx, ky] = coord_to_ibz[(ay, ax)]
                full_swap[kx, ky] = True

    s_orb = np.array([-1.0, -1.0, 1.0, 1.0])
    s_p8 = np.array([s_orb[a]*s_orb[b] for a, b in PAIRS8])
    S48 = np.outer(s_p8, s_p8)[:4, :]

    sign8 = np.where(full_swap[:, :, None], S8_MAT[None, None], 1.0)
    sign48 = np.where(full_swap[:, :, None, None], S48[None, None], 1.0)
    counts = np.bincount(full_idx.ravel(), minlength=len(ibz_x)).astype(np.float64)
    weights = counts / (Nk * Nk)

    res = (ibz_x, ibz_y, full_idx, sign8, sign48, weights)
    _IBZ_CACHE[Nk] = res
    return res

def fourier_interp_2d(arr_k, Nk_fine):
    Nk = arr_k.shape[0]
    rest = arr_k.shape[2:]
    arr_r = ifft2(arr_k, axes=(0, 1), workers=1)
    pad_r = np.zeros((Nk_fine, Nk_fine) + rest, dtype=np.complex128)
    h = Nk // 2
    pad_r[:h, :h] = arr_r[:h, :h]; pad_r[:h, -h:] = arr_r[:h, -h:]
    pad_r[-h:, :h] = arr_r[-h:, :h]; pad_r[-h:, -h:] = arr_r[-h:, -h:]
    pad_r[h, :h] = pad_r[-h, :h] = 0.5 * arr_r[h, :h]
    pad_r[h, -h:] = pad_r[-h, -h:] = 0.5 * arr_r[h, -h:]
    pad_r[:h, h] = pad_r[:h, -h] = 0.5 * arr_r[:h, h]
    pad_r[-h:, h] = pad_r[-h:, -h] = 0.5 * arr_r[-h:, h]
    pad_r[h, h] = pad_r[h, -h] = pad_r[-h, h] = pad_r[-h, -h] = 0.25 * arr_r[h, h]
    return fft2(pad_r, axes=(0, 1), workers=1)

def warm_interp_sigma8(Sig8_pos_c, Nk_c, Nw_f, Nk_f):
    hc = Sig8_pos_c.shape[0]
    hf = Nw_f // 2
    ibz_xf, ibz_yf, _, _, _, _ = get_ibz_maps(Nk_f)
    if Nk_c == Nk_f:
        Sig_f = np.zeros((hf, len(ibz_xf), 8), dtype=np.complex128)
        Sig_f[:hc] = Sig8_pos_c
        tail = Sig8_pos_c[-1]
        for m in range(hc, hf):
            Sig_f[m] = tail * ((2*hc - 1) / (2*m + 1))
        return Sig_f
    _, _, full_idx_c, sign8_c, _, _ = get_ibz_maps(Nk_c)
    Sig_f = np.zeros((hf, len(ibz_xf), 8), dtype=np.complex128)
    for iw in range(hc):
        arr_k = Sig8_pos_c[iw, full_idx_c] * sign8_c
        arr_f = fourier_interp_2d(arr_k, Nk_f)
        Sig_f[iw] = arr_f[ibz_xf, ibz_yf]
    tail = Sig_f[hc - 1]
    for m in range(hc, hf):
        Sig_f[m] = tail * ((2*hc - 1) / (2*m + 1))
    return Sig_f

def fast_occ_ibz(Hk_i, Sig8_pos_i, E_ref_i, mu, T, Nw, weights, need_G=True):
    """Exact bilayer-mirror 2x(2x2) analytic inversion of G(k, iw_n) on the IBZ."""
    h = Nw // 2
    wn_pos = (2*np.arange(h) + 1) * np.pi * T
    ek_i = E_ref_i - mu
    n_ref = 2.0 * float(np.sum(weights[:, None] * (1.0 / (np.exp(np.clip(ek_i / T, -60, 60)) + 1.0))))
    iw_mu = 1j * wn_pos[:, None] + mu

    ax_s = iw_mu - (Hk_i[:, 0, 0] + Hk_i[:, 0, 1])[None] - (Sig8_pos_i[:, :, 0] + Sig8_pos_i[:, :, 1])
    az_s = iw_mu - (Hk_i[:, 2, 2] + Hk_i[:, 2, 3])[None] - (Sig8_pos_i[:, :, 6] + Sig8_pos_i[:, :, 7])
    bx_s = -(Hk_i[:, 0, 2] + Hk_i[:, 0, 3])[None] - (Sig8_pos_i[:, :, 2] + Sig8_pos_i[:, :, 3])
    cx_s = -(Hk_i[:, 2, 0] + Hk_i[:, 2, 1])[None] - (Sig8_pos_i[:, :, 4] + Sig8_pos_i[:, :, 5])
    invd_s = 1.0 / (ax_s * az_s - bx_s * cx_s)
    gxx_s, gzz_s = az_s * invd_s, ax_s * invd_s

    ax_a = iw_mu - (Hk_i[:, 0, 0] - Hk_i[:, 0, 1])[None] - (Sig8_pos_i[:, :, 0] - Sig8_pos_i[:, :, 1])
    az_a = iw_mu - (Hk_i[:, 2, 2] - Hk_i[:, 2, 3])[None] - (Sig8_pos_i[:, :, 6] - Sig8_pos_i[:, :, 7])
    bx_a = -(Hk_i[:, 0, 2] - Hk_i[:, 0, 3])[None] - (Sig8_pos_i[:, :, 2] - Sig8_pos_i[:, :, 3])
    cx_a = -(Hk_i[:, 2, 0] - Hk_i[:, 2, 1])[None] - (Sig8_pos_i[:, :, 4] - Sig8_pos_i[:, :, 5])
    invd_a = 1.0 / (ax_a * az_a - bx_a * cx_a)
    gxx_a, gzz_a = az_a * invd_a, ax_a * invd_a

    tr_G_i = (gxx_s + gzz_s + gxx_a + gzz_a).real
    tr_ref_i = np.sum(1.0 / (1j * wn_pos[:, None, None] - ek_i[None]), axis=-1).real
    dn = 4.0 * T * float(np.sum(weights * np.sum(tr_G_i - tr_ref_i, axis=0)))
    if not need_G:
        return float(n_ref + dn), None
    gxz_s, gzx_s = -bx_s * invd_s, -cx_s * invd_s
    gxz_a, gzx_a = -bx_a * invd_a, -cx_a * invd_a
    G8 = np.empty_like(Sig8_pos_i)
    G8[:, :, 0] = 0.5 * (gxx_s + gxx_a); G8[:, :, 1] = 0.5 * (gxx_s - gxx_a)
    G8[:, :, 2] = 0.5 * (gxz_s + gxz_a); G8[:, :, 3] = 0.5 * (gxz_s - gxz_a)
    G8[:, :, 4] = 0.5 * (gzx_s + gzx_a); G8[:, :, 5] = 0.5 * (gzx_s - gzx_a)
    G8[:, :, 6] = 0.5 * (gzz_s + gzz_a); G8[:, :, 7] = 0.5 * (gzz_s - gzz_a)
    return float(n_ref + dn), G8[:, :, MAP44_TO_8]

def G_pos_ibz_to_rtau8(G_pos_i, E_ref_i, U_ref_i, mu, T, Nk, Nw):
    """Exact IBZ -> positive-quadrant (Nk//2+1)^2 real-space Green's function via 2D Type-I DCT."""
    h = Nw // 2
    beta = 1.0 / T
    m = Nk // 2 + 1
    _, _, full_idx, sign8, _, _ = get_ibz_maps(Nk)
    _, _, C_inv, C_inv_T, _, _, _, _ = get_dct_mats(Nk)

    wn_pos = (2*np.arange(h) + 1) * np.pi * T
    ek_i = E_ref_i - mu
    inv_iw = 1.0 / (1j * wn_pos[:, None, None] - ek_i[None])
    U_pair = U_ref_i[:, L0_ROWS, :] * U_ref_i[:, L0_COLS, :]
    Gref8_pos_ki = U_pair @ inv_iw.transpose(1, 2, 0)
    dG8_pos_ki = G_pos_i[:, :, L0_ROWS, L0_COLS].transpose(1, 2, 0) - Gref8_pos_ki

    dG_pad = np.zeros((len(ek_i), 8, Nw), dtype=np.complex128)
    dG_pad[:, :, :h] = dG8_pos_ki
    phase_inv = np.exp(-1j * np.pi * np.arange(Nw) / Nw)
    dG_tau_i = (2.0 * T * (fft(dG_pad, axis=-1, workers=1) * phase_inv[None, None, :]).real)

    tau = np.arange(Nw, dtype=np.float64) * (beta / Nw)
    pos = ek_i >= 0.0
    e_pos = np.where(pos, ek_i, 0.0)
    e_neg = np.where(pos, 0.0, ek_i)
    gb = np.where(pos[:, :, None],
                  -np.exp(-e_pos[:, :, None] * tau[None, None, :]) / (1.0 + np.exp(-beta * e_pos[:, :, None])),
                  -np.exp(e_neg[:, :, None] * (beta - tau[None, None, :])) / (1.0 + np.exp(beta * e_neg[:, :, None])))
    G_tau8_i = (U_pair @ gb + dG_tau_i).transpose(2, 0, 1)

    fq = full_idx[:m, :m]
    sq = sign8[:m, :m, :]
    G_kq = np.ascontiguousarray((G_tau8_i[:, fq] * sq[None]).transpose(0, 3, 1, 2))
    G_qtau8 = ((C_inv @ G_kq) @ C_inv_T).transpose(0, 2, 3, 1)
    G_qtau = G_qtau8[:, :, :, MAP44_TO_8]
    rho_loc = np.eye(4) + G_qtau[0, 0, 0]
    return G_qtau, rho_loc, float(2.0 * np.trace(rho_loc))

def compute_chi0_ibz(G_qtau, T, blk=128):
    """Exact half-tau + bilayer-mirror + positive-quadrant DCT-I bare susceptibility chi0 on IBZ."""
    Nw, m = G_qtau.shape[0], G_qtau.shape[1]
    Nk = 2 * (m - 1)
    h = Nw // 2
    beta = 1.0 / T
    ibz_x, ibz_y, _, _, _, _ = get_ibz_maps(Nk)
    C, C_T, _, _, _, _, _, _ = get_dct_mats(Nk)
    Nibz = len(ibz_x)
    chi_ibz_t = np.empty((Nw, Nibz, 32), dtype=np.float64)
    for t0_i in range(0, h + 1, blk):
        t1_i = min(t0_i + blk, h + 1)
        G_p = G_qtau[t0_i:t1_i]
        t_neg = (-np.arange(t0_i, t1_i)) % Nw
        G_n = G_qtau[t_neg]
        if t0_i == 0:
            G_n = G_n.copy()
            G_n[0] = -G_n[0]
            G_n[0, 0, 0] -= np.eye(4)
        c_blk = G_p[:, :, :, PB4[:, None], PB8[None, :]] * G_n[:, :, :, PA8[None, :], PA4[:, None]]
        if t0_i == 0:
            G_r_bm = -G_qtau[0].copy()
            G_r_bm[0, 0] -= np.eye(4)
            c_0m = G_r_bm[:, :, PB4[:, None], PB8[None, :]] * G_qtau[0][:, :, PA8[None, :], PA4[:, None]]
            c_blk[0] = 0.5 * (c_blk[0] + c_0m)
        c_blk_t = np.ascontiguousarray(c_blk.reshape(t1_i - t0_i, m, m, 32).transpose(0, 3, 1, 2))
        c_q = (C @ c_blk_t) @ C_T
        chi_ibz_t[t0_i:t1_i] = c_q[:, :, ibz_x, ibz_y].transpose(0, 2, 1)

    chi_ibz_t[Nw-1:h:-1] = chi_ibz_t[1:h][:, :, PERM32]
    chi_w = (beta / Nw) * np.conj(rfft(chi_ibz_t, axis=0, workers=1))
    c_top = chi_w.reshape(h + 1, Nibz, 4, 8)

    chi0_ibz = np.empty((h + 1, Nibz, 8, 8), dtype=np.complex128)
    chi0_ibz[:, :, :4, :] = c_top
    chi0_ibz[:, :, 4:, 4:] = c_top[:, :, :, :4]
    chi0_ibz[:, :, 4:, :4] = c_top[:, :, :, 4:]
    return chi0_ibz

def compute_Sigma_FLEX_ibz(G_qtau, chi0_ibz, U, J, T, stoner_cap=0.988, blk=128):
    """Exact bilayer-mirror 2x(4x4) RPA + half-tau + positive-quadrant DCT-I FLEX self-energy."""
    Nw, m = G_qtau.shape[0], G_qtau.shape[1]
    Nk = 2 * (m - 1)
    h = Nw // 2
    beta = 1.0 / T
    ibz_x, ibz_y, full_idx, _, sign48, _ = get_ibz_maps(Nk)
    C, C_T, C_inv, C_inv_T, _, _, _, _ = get_dct_mats(Nk)
    Nibz = len(ibz_x)
    Us8, Uc8 = build_Us_Uc_8(U, J)
    Us4, Uc4 = Us8[:4, :4], Uc8[:4, :4]
    A, B = chi0_ibz[:, :, :4, :4], chi0_ibz[:, :, :4, 4:]
    Cp, Cm = A + B, A - B
    alpha_s = float(max(np.linalg.eigvals(Cp[0] @ Us4).real.max(), np.linalg.eigvals(Cm[0] @ Us4).real.max()))
    scale_U = 1.0 if alpha_s <= stoner_cap else stoner_cap / alpha_s
    Us4_e = Us4 * scale_U
    I4 = np.eye(4)[None, None, :, :]
    csp = np.linalg.solve(I4 - Cp @ Us4_e, Cp)
    csm = np.linalg.solve(I4 - Cm @ Us4_e, Cm)
    ccp = np.linalg.solve(I4 + Cp @ Uc4, Cp)
    ccm = np.linalg.solve(I4 + Cm @ Uc4, Cm)
    Vp = 1.5 * (Us4_e @ csp @ Us4_e) + 0.5 * (Uc4 @ ccp @ Uc4) - (Us4_e @ Cp @ Us4_e)
    Vm = 1.5 * (Us4_e @ csm @ Us4_e) + 0.5 * (Uc4 @ ccm @ Uc4) - (Us4_e @ Cm @ Us4_e)
    Vn_top = np.concatenate([0.5 * (Vp + Vm), 0.5 * (Vp - Vm)], axis=-1)

    Vn48_i = np.ascontiguousarray(Vn_top.reshape(h + 1, Nibz, 32)[:, :, IDX32_MAT].transpose(1, 2, 0))
    Vn48_it = (T * Nw) * irfft(np.conj(Vn48_i), n=Nw, axis=-1, workers=1).transpose(2, 0, 1)
    G_24 = np.ascontiguousarray(G_qtau[:, :, :, G_ROWS, G_COLS].transpose(0, 3, 4, 1, 2))
    Sig8_it = np.empty((Nw, 8, Nibz), dtype=np.float64)
    I_vec0 = np.array([1.0, 0.0, 0.0, 1.0])
    fq = full_idx[:m, :m]
    s48_q = sign48.reshape(Nk, Nk, 32)[:m, :m, :][:, :, IDX32_MAT]
    for t0_i in range(0, h + 1, blk):
        t1_i = min(t0_i + blk, h + 1)
        B_n = t1_i - t0_i
        Vn_qt = np.ascontiguousarray((Vn48_it[t0_i:t1_i][:, fq] * s48_q[None]).transpose(0, 3, 1, 2))
        V_r = ((C_inv @ Vn_qt) @ C_inv_T).reshape(B_n, 2, 4, 4, m, m)
        Sig_24 = np.einsum('blijxy,bljxy->blixy', V_r, G_24[t0_i:t1_i])
        if t0_i == 0:
            Sig_24[0, 0, :, 0, 0] += 0.5 * (V_r[0, 0, :, :, 0, 0] @ I_vec0)
        Sig8_rt = np.ascontiguousarray(Sig_24.transpose(0, 2, 1, 3, 4).reshape(B_n, 8, m, m))
        Sig8_kt = (C @ Sig8_rt) @ C_T
        Sig8_it[t0_i:t1_i] = Sig8_kt[:, :, ibz_x, ibz_y]

        j_lo = 1 if t0_i == 0 else t0_i
        j_hi = min(h, t1_i)
        if j_hi > j_lo:
            s_lo, s_hi = j_lo - t0_i, j_hi - t0_i
            G_m = G_24[Nw - j_lo : Nw - j_hi : -1][:, :, P4_T]
            Sig_m = np.einsum('blijxy,bljxy->blixy', V_r[s_lo:s_hi], G_m)[:, :, P4_T]
            Sig8_m_rt = np.ascontiguousarray(Sig_m.transpose(0, 2, 1, 3, 4).reshape(j_hi - j_lo, 8, m, m))
            Sig8_m_kt = (C @ Sig8_m_rt) @ C_T
            Sig8_it[Nw - j_lo : Nw - j_hi : -1] = Sig8_m_kt[:, :, ibz_x, ibz_y]

    phase_fwd = np.exp(+1j * np.pi * np.arange(Nw) / Nw)
    Sig8_iw = beta * fftshift(ifft(np.ascontiguousarray(Sig8_it.transpose(2, 1, 0)) * phase_fwd[None, None, :], axis=-1, workers=1), axes=-1)
    Sig8_iw = 0.5 * (Sig8_iw + Sig8_iw[:, :, ::-1].conj())
    Sig8_pos_i = Sig8_iw[:, :, h:].transpose(2, 0, 1).copy()
    return Sig8_pos_i, alpha_s, scale_U

def run_flex(params, U, J, T=0.01, Nk=24, Nw=256, target_n=3.0, fix_mu=None,
             scheme="full_dyn", max_iter=55, mix=0.35, tol=5e-4, m_diis=5,
             init_sig8=None, init_mu=None):
    Hk, _, _ = build_Hk(params, Nk)
    E0, U0 = np.linalg.eigh(Hk)
    ibz_x, ibz_y, full_idx, sign8, _, weights = get_ibz_maps(Nk)
    Hk_i = Hk[ibz_x, ibz_y]
    E0_i, U0_i = E0[ibz_x, ibz_y], U0[ibz_x, ibz_y]
    Nibz = len(ibz_x)
    h = Nw // 2
    wn_pos = (2*np.arange(h) + 1) * np.pi * T
    mu = fix_mu if fix_mu is not None else (init_mu if init_mu is not None else find_bare_mu(E0, T, target_n))

    if init_sig8 is not None:
        Sig8_pos_i = init_sig8.copy()
    else:
        Sig8_pos_i = np.zeros((h, Nibz, 8), dtype=np.complex128)
        init_im = -0.12 / (1.0 + (wn_pos / 0.8)**2)
        Sig8_pos_i[:, :, 0] = 1j * init_im[:, None]
        Sig8_pos_i[:, :, 6] = 1j * init_im[:, None]

    Sigma_HF = np.zeros((4, 4), dtype=np.float64)
    Up = U - 2*J
    intra_mask8 = np.array([1.0, 0.0, 1.0, 0.0, 1.0, 0.0, 1.0, 0.0])

    E_ref_i, U_ref_i = E0_i, U0_i
    xs, fs = [], []
    for it in range(max_iter):
        if scheme == "HF_dyn":
            E_ref_i, U_ref_i = np.linalg.eigh(Hk_i + Sigma_HF[None])
        Sig_tot8 = Sig8_pos_i.copy()
        Sig_tot8[:, :, 0] += Sigma_HF[0, 0]
        Sig_tot8[:, :, 6] += Sigma_HF[2, 2]

        if fix_mu is None:
            n_cur, G_pos_i = fast_occ_ibz(Hk_i, Sig_tot8, E_ref_i, mu, T, Nw, weights, need_G=True)
            if abs(n_cur - target_n) > 3e-4:
                dmu = 0.03 * np.sign(target_n - n_cur)
                n_2, _ = fast_occ_ibz(Hk_i, Sig_tot8, E_ref_i, mu + dmu, T, Nw, weights, need_G=False)
                if abs(n_2 - n_cur) > 1e-8:
                    mu = float(np.clip(mu + dmu * (target_n - n_cur) / (n_2 - n_cur), mu - 0.5, mu + 0.5))
                n_cur, G_pos_i = fast_occ_ibz(Hk_i, Sig_tot8, E_ref_i, mu, T, Nw, weights, need_G=True)
                if abs(n_cur - target_n) > 1.5e-3:
                    lo, hi = mu - 0.6, mu + 0.6
                    for _ in range(9):
                        mid = 0.5*(lo + hi)
                        nm, _ = fast_occ_ibz(Hk_i, Sig_tot8, E_ref_i, mid, T, Nw, weights, need_G=False)
                        if nm < target_n: lo = mid
                        else: hi = mid
                    mu = 0.5*(lo + hi)
                    n_cur, G_pos_i = fast_occ_ibz(Hk_i, Sig_tot8, E_ref_i, mu, T, Nw, weights, need_G=True)
        else:
            _, G_pos_i = fast_occ_ibz(Hk_i, Sig_tot8, E_ref_i, mu, T, Nw, weights, need_G=True)

        G_rtau, rho_loc, n_tot = G_pos_ibz_to_rtau8(G_pos_i, E_ref_i, U_ref_i, mu, T, Nk, Nw)
        chi0_ibz = compute_chi0_ibz(G_rtau, T)
        cap = 0.94 if (it < 3 and init_sig8 is None) else 0.988
        Sig_raw8, alpha_s, scale_U = compute_Sigma_FLEX_ibz(G_rtau, chi0_ibz, U, J, T, stoner_cap=cap)

        nx = 0.5 * (rho_loc[0, 0] + rho_loc[1, 1])
        nz = 0.5 * (rho_loc[2, 2] + rho_loc[3, 3])
        S_HF_new = np.diag([U*nx + (2*Up - J)*nz, U*nx + (2*Up - J)*nz,
                            U*nz + (2*Up - J)*nx, U*nz + (2*Up - J)*nx])

        if scheme == "full_dyn":
            Sig_tgt8, S_HF_use = Sig_raw8, np.zeros((4, 4))
        elif scheme == "sub_Re":
            Sig_tgt8, S_HF_use = Sig_raw8 - Sig_raw8[0].real[None], np.zeros((4, 4))
        elif scheme == "interlayer":
            Sig_tgt8, S_HF_use = Sig_raw8 - (Sig_raw8[0].real * intra_mask8[None])[None], np.zeros((4, 4))
        elif scheme == "HF_dyn":
            Sig_tgt8, S_HF_use = Sig_raw8, S_HF_new
        else:
            raise ValueError(scheme)

        diff = float(np.max(np.abs(Sig_tgt8 - Sig8_pos_i)) + np.max(np.abs(S_HF_use - Sigma_HF)))
        if diff < tol and scale_U == 1.0 and abs(n_tot - (target_n if fix_mu is None else n_tot)) < 2e-3:
            break

        if scale_U < 1.0 or (it < 2 and init_sig8 is None):
            xs.clear(); fs.clear()
            w_m = 0.25 if (it < 2 and init_sig8 is None) else mix
            Sig8_pos_i = (1.0 - w_m) * Sig8_pos_i + w_m * Sig_tgt8
            Sigma_HF = (1.0 - w_m) * Sigma_HF + w_m * S_HF_use
        else:
            x_cur = np.concatenate([Sig8_pos_i.real.ravel(), Sig8_pos_i.imag.ravel(), np.diag(Sigma_HF)])
            g_cur = np.concatenate([Sig_tgt8.real.ravel(), Sig_tgt8.imag.ravel(), np.diag(S_HF_use)])
            f_cur = g_cur - x_cur
            xs.append(x_cur); fs.append(f_cur)
            if len(xs) > m_diis:
                xs.pop(0); fs.pop(0)
            m = len(xs)
            if m == 1:
                x_new = x_cur + mix * f_cur
            else:
                F = np.column_stack(fs)
                A = F.T @ F
                reg = 1e-9 * max(np.trace(A) / m, 1e-12)
                M = np.zeros((m + 1, m + 1))
                M[:m, :m] = A + reg * np.eye(m)
                M[:m, m] = 1.0; M[m, :m] = 1.0
                rhs = np.zeros(m + 1); rhs[m] = 1.0
                try:
                    c = np.linalg.solve(M, rhs)[:m]
                    x_bar = sum(c[j] * xs[j] for j in range(m))
                    f_bar = sum(c[j] * fs[j] for j in range(m))
                    x_new = x_bar + mix * f_bar
                    if np.linalg.norm(x_new - x_cur) > 5.0 * np.linalg.norm(f_cur):
                        x_new = x_cur + mix * f_cur
                        xs = [x_cur]; fs = [f_cur]
                except np.linalg.LinAlgError:
                    x_new = x_cur + mix * f_cur
            n_sp = Sig8_pos_i.size
            Sig8_pos_i = x_new[:n_sp].reshape(Sig8_pos_i.shape) + 1j * x_new[n_sp:2*n_sp].reshape(Sig8_pos_i.shape)
            Sigma_HF = np.diag(x_new[2*n_sp:])

    iM_ibz = Nibz - 1
    s0 = Sig8_pos_i[0, iM_ibz]
    s1 = Sig8_pos_i[1, iM_ibz]
    sr0 = Sig_raw8[0, iM_ibz]
    Re_Sig_z_intra_M = float(sr0[6].real)
    Re_Sig_z_inter_M = float(sr0[7].real)
    Re_Sig_gamma_M   = float((s0[6] + s0[7]).real + Sigma_HF[2, 2])
    Im_Sig_gamma_0   = float((s0[6] + s0[7]).imag)
    Im_Sig_gamma_1   = float((s1[6] + s1[7]).imag)
    Z_gamma_M = float(1.0 / (1.0 - (Im_Sig_gamma_1 - Im_Sig_gamma_0) / (2 * np.pi * T)))
    Eg0_M = params['ez'] + params['tpz'] - 4*params['t1z'] + 4*params['t2z']
    Eg_bare_M = float(Eg0_M - (find_bare_mu(E0, T, target_n) if fix_mu is None else fix_mu))
    Eg_pole_M = float(Eg0_M + Re_Sig_gamma_M - mu)
    Eg_qp_M   = float(Z_gamma_M * Eg_pole_M)

    Sig_tot_0 = (Sig8_pos_i[0, full_idx] * sign8)[:, :, MAP44_TO_8] + Sigma_HF[None, None]
    Sig_tot_1 = (Sig8_pos_i[1, full_idx] * sign8)[:, :, MAP44_TO_8] + Sigma_HF[None, None]
    gam_x_mean = float(-np.mean(Sig_tot_0[:, :, 0, 0].imag))
    gam_z_mean = float(-np.mean(Sig_tot_0[:, :, 2, 2].imag))

    return dict(
        G_pos_i=G_pos_i, chi0_ibz=chi0_ibz, Sig8_pos_i=Sig8_pos_i, Sigma_HF=Sigma_HF,
        Sig_tot_0=Sig_tot_0, Sig_tot_1=Sig_tot_1, Nk=Nk, Nw=Nw,
        mu=float(mu), n_tot=float(n_tot), alpha_s=alpha_s,
        Eg_bare_M=Eg_bare_M, Eg_pole_M=Eg_pole_M, Eg_qp_M=Eg_qp_M,
        Re_Sig_z_intra_M=Re_Sig_z_intra_M, Re_Sig_z_inter_M=Re_Sig_z_inter_M,
        Z_gamma_M=Z_gamma_M, gam_z_over_x=gam_z_mean / max(gam_x_mean, 1e-12),
        converged=(diff < tol and scale_U == 1.0), iters=it+1, diff=diff
    )

def build_V_pair_half(chi0_ibz, U, J, T, Nk, Nw, blk=128):
    """Build half-tau (j=0..Nw/2) singlet pairing kernel on positive quadrant (Nk//2+1)^2 via DCT-I."""
    h = Nw // 2
    m = Nk // 2 + 1
    ibz_x, _, full_idx, _, sign48, _ = get_ibz_maps(Nk)
    _, _, C_inv, C_inv_T, _, _, _, _ = get_dct_mats(Nk)
    Us8, Uc8 = build_Us_Uc_8(U, J)
    Us4, Uc4 = Us8[:4, :4], Uc8[:4, :4]
    A, B = chi0_ibz[:, :, :4, :4], chi0_ibz[:, :, :4, 4:]
    Cp, Cm = A + B, A - B
    alpha_s = float(max(np.linalg.eigvals(Cp[0] @ Us4).real.max(), np.linalg.eigvals(Cm[0] @ Us4).real.max()))
    if alpha_s >= 0.9995:
        return None, None, None, alpha_s

    I4 = np.eye(4)[None, None, :, :]
    csp = np.linalg.solve(I4 - Cp @ Us4, Cp)
    csm = np.linalg.solve(I4 - Cm @ Us4, Cm)
    ccp = np.linalg.solve(I4 + Cp @ Uc4, Cp)
    ccm = np.linalg.solve(I4 + Cm @ Uc4, Cm)
    Vp = 1.5 * (Us4 @ csp @ Us4) - 0.5 * (Uc4 @ ccp @ Uc4)
    Vm = 1.5 * (Us4 @ csm @ Us4) - 0.5 * (Uc4 @ ccm @ Uc4)
    Vdyn_top = np.concatenate([0.5 * (Vp + Vm), 0.5 * (Vp - Vm)], axis=-1)
    cs00, cs01 = 0.5 * (csp + csm), 0.5 * (csp - csm)
    chi_s_i = np.empty_like(chi0_ibz)
    chi_s_i[:, :, :4, :4] = cs00; chi_s_i[:, :, :4, 4:] = cs01
    chi_s_i[:, :, 4:, 4:] = cs00; chi_s_i[:, :, 4:, :4] = cs01
    Vstat_8 = 0.5 * (Us8 + Uc8)

    Nibz = len(ibz_x)
    Vdyn48_i = np.ascontiguousarray(Vdyn_top.reshape(h + 1, Nibz, 32)[:, :, IDX32_MAT].transpose(1, 2, 0))
    Vdyn48_it = (T * Nw) * irfft(np.conj(Vdyn48_i), n=Nw, axis=-1, workers=1).transpose(2, 0, 1)
    del Vdyn_top, Vdyn48_i, ccp, ccm
    V_mat0_half = np.empty((h + 1, 2, 4, 4, m, m), dtype=np.float64)
    fq = full_idx[:m, :m]
    s48_q = sign48.reshape(Nk, Nk, 32)[:m, :m, :][:, :, IDX32_MAT]
    for t0_i in range(0, h + 1, blk):
        t1_i = min(t0_i + blk, h + 1)
        B_n = t1_i - t0_i
        Vq_b = np.ascontiguousarray((Vdyn48_it[t0_i:t1_i][:, fq] * s48_q[None]).transpose(0, 3, 1, 2))
        V_mat0_half[t0_i:t1_i] = ((C_inv @ Vq_b) @ C_inv_T).reshape(B_n, 2, 4, 4, m, m)
    del Vdyn48_it
    Vstat_mat0 = Vstat_8[:4, :].reshape(2, 2, 2, 2, 2).transpose(2, 0, 4, 1, 3).reshape(2, 4, 4)
    return V_mat0_half, Vstat_mat0, chi_s_i, alpha_s

def solve_eliashberg_krylov(G_pos_i, chi0_ibz, U, J, T, Nk, Nw, sym="A1g", m_kry=9, v_pair=None):
    h = Nw // 2
    beta = 1.0 / T
    ibz_x, ibz_y, full_idx, _, _, weights = get_ibz_maps(Nk)
    if v_pair is None:
        V_mat0_half, Vstat_mat0, _, alpha_s = build_V_pair_half(chi0_ibz, U, J, T, Nk, Nw)
    else:
        V_mat0_half, Vstat_mat0, _, alpha_s = v_pair
    if V_mat0_half is None:
        return np.nan, alpha_s
    blk = 128

    h_k = Nk // 2
    sym_sign8 = np.empty((Nk, Nk, 8), dtype=np.float64)
    chi_d = 1.0 if sym in ("A1g", "B2g") else -1.0
    sg = 1.0 if sym in ("A1g", "B1g") else -1.0
    for kx in range(Nk):
        sx = 1.0 if (kx == 0 or kx == h_k) else (1.0 if kx < h_k else sg)
        if sg < 0 and (kx == 0 or kx == h_k): sx = 0.0
        ax = kx if kx <= h_k else Nk - kx
        for ky in range(Nk):
            sy = 1.0 if (ky == 0 or ky == h_k) else (1.0 if ky < h_k else sg)
            if sg < 0 and (ky == 0 or ky == h_k): sy = 0.0
            ay = ky if ky <= h_k else Nk - ky
            if ax >= ay:
                sym_sign8[kx, ky] = sx * sy
            else:
                sym_sign8[kx, ky] = sx * sy * chi_d * S8_MAT

    Nibz = len(ibz_x)
    ibz_mask = np.ones((Nibz, 8), dtype=np.float64)
    for k_idx, (ix, iy) in enumerate(zip(ibz_x, ibz_y)):
        if sg < 0 and (ix == 0 or ix == h_k or iy == 0 or iy == h_k):
            ibz_mask[k_idx] = 0.0
        if ix == iy:
            for c in range(8):
                if chi_d * S8_MAT[c] < 0:
                    ibz_mask[k_idx, c] = 0.0

    G_neg_i_T = G_pos_i.conj().swapaxes(-1, -2)
    phase_inv = np.exp(-1j * np.pi * np.arange(Nw) / Nw)
    phase_fwd = np.exp(+1j * np.pi * np.arange(Nw) / Nw)

    def apply_K(Phi8_i):
        Phi8_s = 0.5 * (Phi8_i + Phi8_i[:, :, T8_PERM])
        Phi44_i = Phi8_s[:, :, MAP44_TO_8]
        F_pos_i = G_pos_i @ Phi44_i @ G_neg_i_T
        F8_pos = F_pos_i[:, :, L0_ROWS, L0_COLS]
        F8_neg = F8_pos[::-1].conj()

        if sym in ("A1g", "B1g"):
            loc_mask = np.array([1.,1.,0.,0.,0.,0.,1.,1.]) if sym == "A1g" else np.array([0.,0.,1.,1.,1.,1.,0.,0.])
            F8_loc = T * np.sum(weights[None, :, None] * (F8_pos.real + F8_neg.real), axis=(0, 1)) * loc_mask
            F44_loc = F8_loc[MAP44_TO_8]
            F_loc_vec0 = F44_loc[[0, 2]][:, [0, 2, 1, 3]].reshape(2, 2, 2).transpose(1, 0, 2).reshape(2, 4, 1)
            Phi_stat_blk = -(Vstat_mat0 @ F_loc_vec0).reshape(2, 2, 2)
            Phi_stat8 = Phi_stat_blk.transpose(1, 2, 0).reshape(8)
        else:
            Phi_stat8 = np.zeros(8)

        F_pad = np.zeros((Nibz, 8, Nw), dtype=np.complex128)
        F_pad[:, :, :h] = F8_pos.transpose(1, 2, 0)
        F8_tau_i = 2.0 * T * (fft(F_pad, axis=-1, workers=1) * phase_inv[None, None, :]).real
        F8_ti = F8_tau_i.transpose(2, 0, 1)

        # Exact half-tau antisymmetry + positive-quadrant DCT-I (A1g/B1g) or interior DST-I (B2g)
        C, C_T, C_inv, C_inv_T, S, S_T, S_inv, S_inv_T = get_dct_mats(Nk)
        m = h_k + 1
        Phi8_it = np.empty((Nw, 8, Nibz), dtype=np.float64)
        if sym in ("A1g", "B1g"):
            fq = full_idx[:m, :m]
            sq = sym_sign8[:m, :m, :]
            for t0_i in range(0, h + 1, blk):
                t1_i = min(t0_i + blk, h + 1)
                B_n = t1_i - t0_i
                F8_kt = np.ascontiguousarray((F8_ti[t0_i:t1_i][:, fq] * sq[None]).transpose(0, 3, 1, 2))
                F8_rt = (C_inv @ F8_kt) @ C_inv_T
                Phi_24 = -np.einsum('blijxy,bljxy->blixy', V_mat0_half[t0_i:t1_i], F8_rt[:, F8_TO_VEC0])
                Phi8_rt = np.ascontiguousarray(Phi_24.transpose(0, 2, 1, 3, 4).reshape(B_n, 8, m, m))
                Phi8_kt = (C @ Phi8_rt) @ C_T
                Phi8_it[t0_i:t1_i] = Phi8_kt[:, :, ibz_x, ibz_y]
        else:
            fi = full_idx[1:h_k, 1:h_k]
            si = sym_sign8[1:h_k, 1:h_k, :]
            V_in = V_mat0_half[:, :, :, :, 1:h_k, 1:h_k]
            for t0_i in range(0, h + 1, blk):
                t1_i = min(t0_i + blk, h + 1)
                B_n = t1_i - t0_i
                F8_kt = np.ascontiguousarray((F8_ti[t0_i:t1_i][:, fi] * si[None]).transpose(0, 3, 1, 2))
                F8_rt = -(S_inv @ F8_kt) @ S_inv_T
                Phi_24 = -np.einsum('blijxy,bljxy->blixy', V_in[t0_i:t1_i], F8_rt[:, F8_TO_VEC0])
                Phi8_rt = np.ascontiguousarray(Phi_24.transpose(0, 2, 1, 3, 4).reshape(B_n, 8, h_k - 1, h_k - 1))
                Phi8_kt = np.zeros((B_n, 8, m, m), dtype=np.float64)
                Phi8_kt[:, :, 1:h_k, 1:h_k] = -(S @ Phi8_rt) @ S_T
                Phi8_it[t0_i:t1_i] = Phi8_kt[:, :, ibz_x, ibz_y]
        Phi8_it[Nw-1:h:-1] = -Phi8_it[1:h, T8_PERM, :]

        Phi8_iw = beta * fftshift(ifft(np.ascontiguousarray(Phi8_it.transpose(2, 1, 0)) * phase_fwd[None, None, :], axis=-1, workers=1), axes=-1).real
        Phi8_out = Phi8_iw[:, :, h:].transpose(2, 0, 1) + Phi_stat8[None, None, :]
        Phi8_out = 0.5 * (Phi8_out + Phi8_out[:, :, T8_PERM])
        return Phi8_out * ibz_mask[None]

    k = 2.0 * np.pi * np.arange(Nk) / Nk
    kx_i = k[ibz_x]; ky_i = k[ibz_y]
    w_env = 1.0 / (1.0 + (np.arange(h) / 10.0)**2)[:, None]
    Phi0 = np.zeros((h, Nibz, 8), dtype=np.float64)
    if sym == "A1g":
        Phi0[:, :, 7] = w_env
        Phi0[:, :, 1] = 0.5 * w_env
        Phi0[:, :, 6] = 0.2 * w_env * (np.cos(kx_i) + np.cos(ky_i))[None]
    elif sym == "B1g":
        f = (np.cos(kx_i) - np.cos(ky_i))[None] * w_env
        Phi0[:, :, 0] = f; Phi0[:, :, 1] = 0.4 * f
    elif sym == "B2g":
        f = (np.sin(kx_i) * np.sin(ky_i))[None] * w_env
        Phi0[:, :, 0] = f; Phi0[:, :, 1] = 0.4 * f
    Phi0 *= ibz_mask[None]

    sw = np.sqrt(weights)[None, :, None]
    inv_sw = (1.0 / np.sqrt(weights))[None, :, None]
    v_ritz = (Phi0 * sw).ravel()
    v_ritz /= np.linalg.norm(v_ritz)
    shape_i = (h, Nibz, 8)

    for _ in range(2):
        Q = [v_ritz]
        H = np.zeros((m_kry + 1, m_kry))
        q = v_ritz; m_act = m_kry
        for j in range(m_kry):
            w = (apply_K(q.reshape(shape_i) * inv_sw) * sw).ravel()
            for i in range(j + 1):
                H[i, j] = np.dot(Q[i], w); w = w - H[i, j] * Q[i]
            for i in range(j + 1):
                dh = np.dot(Q[i], w); H[i, j] += dh; w = w - dh * Q[i]
            h_next = np.linalg.norm(w); H[j + 1, j] = h_next
            if h_next < 1e-12:
                m_act = j + 1; break
            q = w / h_next; Q.append(q)
        evals, evecs = np.linalg.eig(H[:m_act, :m_act])
        idx = np.argmax(evals.real)
        lam = float(evals[idx].real)
        v_ritz = sum(evecs[i, idx].real * Q[i] for i in range(m_act))
        v_ritz /= np.linalg.norm(v_ritz)
        res_norm = abs(H[m_act, m_act-1] * evecs[m_act-1, idx].real) if m_act < H.shape[0] else 0.0
        if res_norm < 5e-3:
            break
    return lam, alpha_s

def solve_static_fs_rpa(params, U_rpa, J_rpa, T=0.01, Nk=32, target_n=3.0, fs_win=0.06):
    Hk, _, _ = build_Hk(params, Nk)
    E, Uvec = np.linalg.eigh(Hk)
    mu = find_bare_mu(E, T, target_n)
    ek = E - mu
    Nw = 512
    ibz_x, ibz_y, full_idx, _, sign48, weights = get_ibz_maps(Nk)
    _, G_pos_i = fast_occ_ibz(Hk[ibz_x, ibz_y], np.zeros((Nw//2, len(ibz_x), 8), dtype=np.complex128), E[ibz_x, ibz_y], mu, T, Nw, weights)
    G0_rt, _, _ = G_pos_ibz_to_rtau8(G_pos_i, E[ibz_x, ibz_y], Uvec[ibz_x, ibz_y], mu, T, Nk, Nw)
    chi0_i = compute_chi0_ibz(G0_rt, T)[0].real  # (Nibz, 8, 8)
    Us8, Uc8 = build_Us_Uc_8(U_rpa, J_rpa)
    I8 = np.eye(8)[None]
    alpha_s = float(np.linalg.eigvals(chi0_i @ Us8).real.max())
    if alpha_s >= 0.999:
        return np.nan, np.nan, np.nan
    chi_s = np.linalg.solve(I8 - chi0_i @ Us8, chi0_i)
    chi_c = np.linalg.solve(I8 + chi0_i @ Uc8, chi0_i)
    V_i = 1.5 * (Us8 @ chi_s @ Us8) - 0.5 * (Uc8 @ chi_c @ Uc8) + 0.5 * (Us8 + Uc8)
    # Reconstruct full BZ V_q0 (Nk, Nk, 8, 8) using exact bilayer & D4h symmetry
    V48 = V_i[:, :4, :][full_idx] * sign48
    V_q0 = np.empty((Nk, Nk, 8, 8), dtype=np.float64)
    V_q0[:, :, :4, :] = V48
    V_q0[:, :, 4:, 4:] = V48[:, :, :, :4]
    V_q0[:, :, 4:, :4] = V48[:, :, :, 4:]
    pts = np.argwhere(np.abs(ek) < fs_win)
    M = len(pts)
    e_pts = ek[pts[:, 0], pts[:, 1], pts[:, 2]]
    w_pts = np.where(np.abs(e_pts) < 1e-7, 1.0/(4*T), np.tanh(e_pts/(2*T))/(2*e_pts)) / (Nk*Nk)
    u_L = Uvec[pts[:, 0], pts[:, 1], :, pts[:, 2]][:, PERM].reshape(M, 2, 2)
    ix, iy = pts[:, 0], pts[:, 1]
    V_pair = V_q0[(ix[:, None] - ix[None, :]) % Nk, (iy[:, None] - iy[None, :]) % Nk]
    P_ij = (u_L[:, None, :, :, None] * u_L[None, :, :, None, :]).reshape(M, M, 8)
    A_ij = np.einsum('ijk,ijkl,ijl->ij', P_ij, V_pair, P_ij.transpose(1, 0, 2), optimize=True)
    sw = np.sqrt(w_pts)
    K_sym = -0.5 * (sw[:, None] * A_ij * sw[None, :] + (sw[:, None] * A_ij * sw[None, :]).T)
    evals, evecs = np.linalg.eigh(K_sym)
    pt_map = {(int(ix[m]), int(iy[m]), int(pts[m, 2])): m for m in range(M)}
    idx_mx = np.array([pt_map[(int((-ix[m]) % Nk), int(iy[m]), int(pts[m, 2]))] for m in range(M)])
    idx_sw = np.array([pt_map[(int(iy[m]), int(ix[m]), int(pts[m, 2]))] for m in range(M)])
    lam_a1 = lam_b1 = lam_b2 = -9.9
    for idx_e in range(M - 1, max(M - 30, -1), -1):
        v = evecs[:, idx_e]
        s_mx = float(np.dot(v, v[idx_mx])); s_sw = float(np.dot(v, v[idx_sw]))
        if s_mx > 0.7 and s_sw > 0.7 and lam_a1 < -9: lam_a1 = float(evals[idx_e])
        elif s_mx > 0.7 and s_sw < -0.7 and lam_b1 < -9: lam_b1 = float(evals[idx_e])
        elif s_mx < -0.7 and s_sw > 0.7 and lam_b2 < -9: lam_b2 = float(evals[idx_e])
    return lam_a1, lam_b1, lam_b2

# ==============================================================================
# 3. FULL-BZ REFERENCE CHECK (SMALL GRID) FOR SECTION 1 SYMMETRY VERIFICATION
# ==============================================================================
def verify_ibz_equivalence():
    Nk, Nw, T = 16, 64, 0.02
    U, J = 1.2, 0.12
    Hk, _, _ = build_Hk(WANG_HSE, Nk)
    E0, U0 = np.linalg.eigh(Hk)
    mu = find_bare_mu(E0, T, 3.0)
    ibz_x, ibz_y, full_idx, sign8, _, weights = get_ibz_maps(Nk)
    h = Nw // 2
    wn_pos = (2*np.arange(h) + 1) * np.pi * T
    # Full-BZ reference G_w, G_rtau, chi0, Sigma
    I4 = np.eye(4, dtype=np.complex128)[None, None, None]
    G_pos_ref = np.linalg.inv((1j*wn_pos[:, None, None, None, None] + mu)*I4 - Hk[None])
    G_w_ref = np.concatenate([G_pos_ref[::-1].conj(), G_pos_ref], axis=0)
    wn = (2*np.arange(-h, h) + 1) * np.pi * T
    ek = E0 - mu
    U_T = U0.swapaxes(-1, -2)
    Gref_w = (U0[None] * (1.0/(1j*wn[:, None, None, None] - ek[None]))[:, :, :, None, :]) @ U_T[None]
    phase = np.exp(-1j*np.pi*np.arange(Nw)/Nw)[:, None, None, None, None]
    dG_tau = (T * phase * fft(ifftshift(G_w_ref - Gref_w, axes=0), axis=0, workers=1)).real
    beta = 1.0 / T
    tau = np.arange(Nw, dtype=np.float64) * (beta / Nw)
    pos = ek >= 0.0
    gb = np.where(pos[None], -np.exp(-np.where(pos, ek, 0.0)[None]*tau[:,None,None,None])/(1+np.exp(-beta*np.where(pos, ek, 0.0)[None])),
                  -np.exp(np.where(pos, 0.0, ek)[None]*(beta-tau[:,None,None,None]))/(1+np.exp(beta*np.where(pos, 0.0, ek)[None])))
    G_rt_ref = ifft2((U0[None]*gb[:, :, :, None, :])@U_T[None] + dG_tau, axes=(1, 2), workers=1).real

    idx_mr = (-np.arange(Nk)) % Nk
    G_mr_t = G_rt_ref[:, idx_mr][:, :, idx_mr]
    G_neg = np.empty_like(G_rt_ref); G_neg[1:] = G_mr_t[Nw-1:0:-1]; G_neg[0] = -G_mr_t[0]; G_neg[0,0,0] -= np.eye(4)
    G_r_bm = -G_rt_ref[0].copy(); G_r_bm[0,0] -= np.eye(4)
    chi_rt = G_rt_ref[:, :, :, PB8[:, None], PB8[None, :]] * G_neg[:, :, :, PA8[None, :], PA8[:, None]]
    chi_0m = G_r_bm[:, :, PB8[:, None], PB8[None, :]] * G_mr_t[0][:, :, PA8[None, :], PA8[:, None]]
    chi_rt[0] = 0.5*(chi_rt[0] + chi_0m)
    chi0_ref = fft2((beta/Nw)*np.conj(rfft(chi_rt, axis=0, workers=1)), axes=(1, 2), workers=1)

    Us8, Uc8 = build_Us_Uc_8(U, J)
    I8 = np.eye(8)[None, None, None]
    cs_r = np.linalg.solve(I8 - chi0_ref @ Us8, chi0_ref)
    cc_r = np.linalg.solve(I8 + chi0_ref @ Uc8, chi0_ref)
    Vn_r = 1.5*(Us8 @ cs_r @ Us8) + 0.5*(Uc8 @ cc_r @ Uc8) - (Us8 @ chi0_ref @ Us8)
    Vn_rt = (T*Nw)*irfft(np.conj(ifft2(Vn_r, axes=(1,2), workers=1)), n=Nw, axis=0, workers=1)
    V_mat = Vn_rt.reshape(Nw,Nk,Nk,2,2,2,2,2,2).transpose(0,1,2,3,6,4,8,5,7).reshape(Nw,Nk,Nk,2,2,4,4)
    G_blk = G_rt_ref[:,:,:,PERM][:,:,:,:,PERM].reshape(Nw,Nk,Nk,2,2,2,2).transpose(0,1,2,3,5,4,6).reshape(Nw,Nk,Nk,2,2,4,1)
    Sig_rt = (V_mat @ G_blk).reshape(Nw,Nk,Nk,2,2,2,2).transpose(0,1,2,3,5,4,6).reshape(Nw,Nk,Nk,4,4)[:,:,:,PERM][:,:,:,:,PERM]
    I_vec = np.eye(4)[np.ix_(PERM,PERM)].reshape(2,2,2,2).transpose(0,2,1,3).reshape(2,2,4,1)
    Sig_rt[0,0,0] += 0.5*(V_mat[0,0,0]@I_vec).reshape(2,2,2,2).transpose(0,2,1,3).reshape(4,4)[np.ix_(PERM,PERM)]
    pf = np.exp(+1j*np.pi*np.arange(Nw)/Nw)[:,None,None,None,None]
    Sig_ref = beta*fftshift(ifft(fft2(Sig_rt*pf, axes=(1,2), workers=1), axis=0, workers=1), axes=0)
    Sig_ref = 0.5*(Sig_ref + Sig_ref[::-1].conj())

    # IBZ+bilayer ultra solver
    _, G_pos_i = fast_occ_ibz(Hk[ibz_x, ibz_y], np.zeros((h, len(ibz_x), 8), dtype=np.complex128), E0[ibz_x, ibz_y], mu, T, Nw, weights)
    G_rt_u, _, _ = G_pos_ibz_to_rtau8(G_pos_i, E0[ibz_x, ibz_y], U0[ibz_x, ibz_y], mu, T, Nk, Nw)
    chi0_u = compute_chi0_ibz(G_rt_u, T)
    Sig_u, _, _ = compute_Sigma_FLEX_ibz(G_rt_u, chi0_u, U, J, T, stoner_cap=0.988)

    err_even = max(float(np.max(np.abs(G_rt_ref - G_rt_ref[:, idx_mr]))),
                   float(np.max(np.abs(G_rt_ref - G_rt_ref[:, :, idx_mr]))))
    err_G = max(err_even, float(np.max(np.abs(G_rt_ref[:, :Nk//2+1, :Nk//2+1] - G_rt_u))))
    err_c = float(np.max(np.abs(chi0_ref[:, ibz_x, ibz_y] - chi0_u)))
    err_S = float(np.max(np.abs(Sig_ref[h:, ibz_x, ibz_y][:, :, L0_ROWS, L0_COLS] - Sig_u)))
    return max(err_G, err_c, err_S)

# ==============================================================================
# 4. EXACT ANALYTIC BOLTZMANN + FLEX-RENORMALIZED TRANSPORT & NMR OBSERVABLES
# ==============================================================================
def analytic_bands_and_derivs(params, Nk=256):
    k = np.linspace(-np.pi, np.pi, Nk, endpoint=False)
    kx, ky = np.meshgrid(k, k, indexing='ij')
    cx, cy, sx, sy = np.cos(kx), np.cos(ky), np.sin(kx), np.sin(ky)

    def blk(t1x, t2x, ex_b, t1z, t2z, ez_b, t3_b):
        a = 2*t1x*(cx + cy) + 4*t2x*cx*cy + ex_b
        d = 2*t1z*(cx + cy) + 4*t2z*cx*cy + ez_b
        b = 2*t3_b*(cx - cy)
        ax = -2*t1x*sx - 4*t2x*sx*cy; ay = -2*t1x*sy - 4*t2x*cx*sy
        dx = -2*t1z*sx - 4*t2z*sx*cy; dy = -2*t1z*sy - 4*t2z*cx*sy
        bx = -2*t3_b*sx; by = +2*t3_b*sy
        s, sx1, sy1 = 0.5*(a+d), 0.5*(ax+dx), 0.5*(ay+dy)
        m, mx1, my1 = 0.5*(a-d), 0.5*(ax-dx), 0.5*(ay-dy)
        R = np.sqrt(np.maximum(m*m + b*b, 1e-24))
        Rx, Ry = (m*mx1 + b*bx)/R, (m*my1 + b*by)/R
        return (s-R, 0.5*(1+m/R), sx1-Rx, sy1-Ry), (s+R, 0.5*(1-m/R), sx1+Rx, sy1+Ry)

    g, a = blk(params['t1x'], params['t2x'], params['ex']+params['tpx'],
               params['t1z'], params['t2z'], params['ez']+params['tpz'], params['t3']+params['t4'])
    b, d = blk(params['t1x'], params['t2x'], params['ex']-params['tpx'],
               params['t1z'], params['t2z'], params['ez']-params['tpz'], params['t3']-params['t4'])
    bands = [g, a, b, d]
    return tuple(np.stack([x[i] for x in bands], axis=0) for i in range(4))

def compute_boltzmann_probes(params, T_K=100.0, target_n=3.0, gz_gx=1.0, zz_zx=1.0,
                             a_A=3.726, c_A=19.746, Nk=256):
    T = T_K * KB_EV
    E, wz, vx, vy = analytic_bands_and_derivs(params, Nk=Nk)
    mu = find_bare_mu(E, T, target_n)
    ek = E - mu
    df = 1.0 / (4.0 * T * np.cosh(np.clip(ek / (2*T), -40, 40))**2)
    Zb = (1.0 - wz) + wz * zz_zx
    tau = 1.0 / ((1.0 - wz) + wz * gz_gx)
    vx_e, vy_e = Zb * vx, Zb * vy
    lx, ly = tau * vx_e, tau * vy_e
    dk = 2.0 * np.pi / Nk
    dlx_dx = (np.roll(lx, -1, axis=1) - np.roll(lx, 1, axis=1)) / (2*dk)
    dlx_dy = (np.roll(lx, -1, axis=2) - np.roll(lx, 1, axis=2)) / (2*dk)
    dly_dx = (np.roll(ly, -1, axis=1) - np.roll(ly, 1, axis=1)) / (2*dk)
    dly_dy = (np.roll(ly, -1, axis=2) - np.roll(ly, 1, axis=2)) / (2*dk)
    sxx_b = 2.0 * np.mean(df * vx_e * lx, axis=(1, 2))
    sxy_b = -np.mean(df * tau * (vx_e*(vx_e*dly_dy - vy_e*dly_dx) +
                                 vy_e*(vy_e*dlx_dx - vx_e*dlx_dy)), axis=(1, 2))
    sig_xx = float(np.sum(sxx_b))
    sig_xy = float(np.sum(sxy_b))
    a_m, c_m = a_A * 1e-10, c_A * 1e-10
    R_H = ((a_m*a_m*0.5*c_m) / E_CHG) * 1e9 * (sig_xy / (sig_xx**2))
    wp2 = (E_CHG / (EPS0 * 0.5 * c_m)) * float(np.sum(2.0 * np.mean(df * vx * vx_e, axis=(1, 2))))
    occ = 2.0 * np.mean(1.0 / (np.exp(np.clip(ek/T, -60, 60)) + 1.0), axis=(1, 2))
    F_sc = PHI0 / (a_m * a_m) * 1e-3
    Eg_M = params['ez'] + params['tpz'] - 4*params['t1z'] + 4*params['t2z'] - mu
    wz_a = float(np.sum(df[1]*wz[1]) / np.sum(df[1]))
    wz_b = float(np.sum(df[2]*wz[2]) / np.sum(df[2]))
    v2_a = float(np.sum(df[1]*(vx[1]**2 + vy[1]**2)) / np.sum(df[1]))
    v2_b = float(np.sum(df[2]*(vx[2]**2 + vy[2]**2)) / np.sum(df[2]))
    return dict(
        Eg_meV=Eg_M*1e3, mu=mu, R_H=R_H, wp_eV=float(np.sqrt(max(wp2, 0.0))),
        p_gamma=float(2.0 - occ[0]), sxy_bands=tuple(float(x) for x in sxy_b),
        F_alpha=float((occ[1]/2.0)*F_sc), F_beta=float(((2.0-occ[2])/2.0)*F_sc), F_gamma=float(((2.0-occ[0])/2.0)*F_sc),
        wz_alpha=wz_a, wz_beta=wz_b, v2_alpha=v2_a, v2_beta=v2_b
    )

def compute_flex_observables(params, res, U, J, T, Nk_fine=160, a_A=3.726, c_A=19.746, chi_s_i=None):
    Nk, Nw = res['Nk'], res['Nw']
    Sig_tot_0 = res['Sig_tot_0']
    Sig_tot_1 = res['Sig_tot_1']
    mu = res['mu']
    ReS = fourier_interp_2d(0.5*(Sig_tot_0.real + Sig_tot_0.real.swapaxes(-1,-2)), Nk_fine).real
    ImS0 = fourier_interp_2d(0.5*(Sig_tot_0.imag + Sig_tot_0.imag.swapaxes(-1,-2)), Nk_fine).real
    ImS1 = fourier_interp_2d(0.5*(Sig_tot_1.imag + Sig_tot_1.imag.swapaxes(-1,-2)), Nk_fine).real
    Slope = (ImS1 - ImS0) / (2.0 * np.pi * T)
    Hk_f, _, _ = build_Hk(params, Nk_fine)
    I4 = np.eye(4)[None, None]
    ev_z, U_z = np.linalg.eigh(I4 - Slope)
    ev_z = np.maximum(ev_z, 1.0)
    Z_half = np.einsum('ijam,ijm,ijbm->ijab', U_z, 1.0/np.sqrt(ev_z), U_z)
    H_qp = 0.5*(Z_half @ (Hk_f + ReS - mu*I4) @ Z_half + (Z_half @ (Hk_f + ReS - mu*I4) @ Z_half).swapaxes(-1,-2))
    Gam_mat = -0.5*(Z_half @ ImS0 @ Z_half + (Z_half @ ImS0 @ Z_half).swapaxes(-1,-2))

    S_tr = np.array([[1,1,0,0],[0,0,1,1],[1,-1,0,0],[0,0,1,-1]], dtype=np.float64) / np.sqrt(2.0)
    H_sa = S_tr @ H_qp @ S_tr.T
    Gam_sa = S_tr @ Gam_mat @ S_tr.T
    dk = 2.0 * np.pi / Nk_fine
    dHsa_x = (np.roll(H_sa, -1, axis=0) - np.roll(H_sa, 1, axis=0)) / (2*dk)
    dHsa_y = (np.roll(H_sa, -1, axis=1) - np.roll(H_sa, 1, axis=1)) / (2*dk)

    E_b = np.zeros((4, Nk_fine, Nk_fine))
    vx_b = np.zeros((4, Nk_fine, Nk_fine))
    vy_b = np.zeros((4, Nk_fine, Nk_fine))
    gam_b = np.zeros((4, Nk_fine, Nk_fine))
    for blk, idxs in [(0, (0, 1)), (2, (2, 3))]:
        ev2, uv2 = np.linalg.eigh(H_sa[:, :, blk:blk+2, blk:blk+2])
        G2 = Gam_sa[:, :, blk:blk+2, blk:blk+2]
        dx2 = dHsa_x[:, :, blk:blk+2, blk:blk+2]
        dy2 = dHsa_y[:, :, blk:blk+2, blk:blk+2]
        for m, b_out in enumerate(idxs):
            u = uv2[:, :, :, m]
            E_b[b_out]   = ev2[:, :, m]
            vx_b[b_out]  = np.einsum('ija,ijab,ijb->ij', u, dx2, u)
            vy_b[b_out]  = np.einsum('ija,ijab,ijb->ij', u, dy2, u)
            gam_b[b_out] = np.maximum(np.einsum('ija,ijab,ijb->ij', u, G2, u), 1e-4)

    tau_s = 1.0 / (2.0 * gam_b)
    df_s = 1.0 / (4.0 * T * np.cosh(np.clip(E_b / (2*T), -40, 40))**2)
    lx, ly = tau_s * vx_b, tau_s * vy_b
    dlx_dx = (np.roll(lx, -1, axis=1) - np.roll(lx, 1, axis=1)) / (2*dk)
    dlx_dy = (np.roll(lx, -1, axis=2) - np.roll(lx, 1, axis=2)) / (2*dk)
    dly_dx = (np.roll(ly, -1, axis=1) - np.roll(ly, 1, axis=1)) / (2*dk)
    dly_dy = (np.roll(ly, -1, axis=2) - np.roll(ly, 1, axis=2)) / (2*dk)
    sig_xx = float(np.sum(2.0 * np.mean(df_s * vx_b * lx, axis=(1, 2))))
    sig_xy = float(np.sum(-np.mean(df_s * tau_s * (vx_b*(vx_b*dly_dy - vy_b*dly_dx) +
                                                   vy_b*(vy_b*dlx_dx - vx_b*dlx_dy)), axis=(1, 2))))
    a_m, c_m = a_A * 1e-10, c_A * 1e-10
    R_H_flex = ((a_m*a_m*0.5*c_m) / E_CHG) * 1e9 * (sig_xy / (sig_xx**2))
    wp2_flex = (E_CHG / (EPS0 * 0.5 * c_m)) * float(np.sum(2.0 * np.mean(df_s * vx_b**2, axis=(1, 2))))
    occ_b = 2.0 * np.mean(1.0 / (np.exp(np.clip(E_b/T, -60, 60)) + 1.0), axis=(1, 2))
    F_sc = PHI0 / (a_m * a_m) * 1e-3

    _, _, _, _, _, weights = get_ibz_maps(Nk)
    if chi_s_i is None:
        Us8, _ = build_Us_Uc_8(U, J)
        I8 = np.eye(8)[None, None, :, :]
        chi0_i = res['chi0_ibz']
        chi_s_i = np.linalg.solve(I8 - chi0_i @ Us8, chi0_i)
    cs0 = chi_s_i[0, 0].real
    chi_q0 = float(np.sum(cs0[np.ix_([0,3,4,7],[0,3,4,7])]))
    h = Nw // 2
    wt = np.empty(h + 1)
    wt[0] = 1.0
    wt[1:h] = 2.0 * np.where(np.arange(1, h) % 2 == 0, 1.0, -1.0)
    wt[h] = 1.0 if h % 2 == 0 else -1.0
    chi_s_mean = np.tensordot(weights, chi_s_i.real, axes=(0, 1))
    cs_mid = T * np.tensordot(wt, chi_s_mean, axes=(0, 0))
    T1T_xx = float((cs_mid[0,0] + cs_mid[4,4]) / (np.pi * T * T))
    T1T_zz = float((cs_mid[3,3] + cs_mid[7,7]) / (np.pi * T * T))
    T1T_zz_int = float((cs_mid[3,7] + cs_mid[7,3]) / (np.pi * T * T))
    return dict(
        R_H=R_H_flex, wp=float(np.sqrt(max(wp2_flex, 0.0))),
        p_g=float(2.0 - occ_b[0]),
        F=(float((occ_b[1]/2)*F_sc), float(((2-occ_b[2])/2)*F_sc), float(((2-occ_b[0])/2)*F_sc)),
        chi0=chi_q0, T1T_xx=T1T_xx, T1T_zz=T1T_zz, T1T_zz_int=T1T_zz_int,
        R_NMR=T1T_zz / max(T1T_xx, 1e-9)
    )

# ==============================================================================
# 5. PARALLEL WORKER TASKS
# ==============================================================================
def yigao_worker(_):
    t0 = time.time()
    Nk_b, Nw_b, T_b = 32, 512, 0.007
    Hk_h, _, _ = build_Hk(WANG_HSE, Nk_b)
    Eh, Uh = np.linalg.eigh(Hk_h)
    ibz_x, ibz_y, _, _, _, weights = get_ibz_maps(Nk_b)
    _, G_pos_i = fast_occ_ibz(Hk_h[ibz_x, ibz_y], np.zeros((Nw_b//2, len(ibz_x), 8), dtype=np.complex128), Eh[ibz_x, ibz_y], 0.0, T_b, Nw_b, weights)
    G0h_rt, _, nh0 = G_pos_ibz_to_rtau8(G_pos_i, Eh[ibz_x, ibz_y], Uh[ibz_x, ibz_y], 0.0, T_b, Nk_b, Nw_b)
    chi0h = compute_chi0_ibz(G0h_rt, T_b)
    Us1_yg, _ = build_Us_Uc_8(1.0, 1.0/6.0)
    Uc_yg = float(1.0 / np.linalg.eigvals(chi0h[0] @ Us1_yg).real.max())
    vp = build_V_pair_half(chi0h, 1.70, 1.70/6.0, T_b, Nk_b, Nw_b)
    ls_17, as_17 = solve_eliashberg_krylov(G_pos_i, chi0h, 1.70, 1.70/6.0, T_b, Nk_b, Nw_b, sym="A1g", m_kry=10, v_pair=vp)
    ld1_17, _    = solve_eliashberg_krylov(G_pos_i, chi0h, 1.70, 1.70/6.0, T_b, Nk_b, Nw_b, sym="B1g", m_kry=10, v_pair=vp)
    ld2_17, _    = solve_eliashberg_krylov(G_pos_i, chi0h, 1.70, 1.70/6.0, T_b, Nk_b, Nw_b, sym="B2g", m_kry=10, v_pair=vp)
    return dict(nh0=nh0, Uc=Uc_yg, alpha_s=as_17, s=ls_17, d1=ld1_17, d2=ld2_17, dt=time.time()-t0)

def _eval_res_record(tag, par, U, J, T, Nk, Nw, sch, res, a_A, c_A, do_d2):
    vp = build_V_pair_half(res['chi0_ibz'], U, J, T, Nk, Nw)
    ls, a_s = solve_eliashberg_krylov(res['G_pos_i'], res['chi0_ibz'], U, J, T, Nk, Nw, sym="A1g", m_kry=8, v_pair=vp)
    ld1, _  = solve_eliashberg_krylov(res['G_pos_i'], res['chi0_ibz'], U, J, T, Nk, Nw, sym="B1g", m_kry=7, v_pair=vp)
    ld2 = solve_eliashberg_krylov(res['G_pos_i'], res['chi0_ibz'], U, J, T, Nk, Nw, sym="B2g", m_kry=7, v_pair=vp)[0] if do_d2 else np.nan
    obs = compute_flex_observables(par, res, U, J, T, Nk_fine=160, a_A=a_A, c_A=c_A, chi_s_i=vp[2])
    return dict(
        tag=tag, scheme=sch, T=T, Nk=Nk, Nw=Nw, conv=res['converged'], iters=res['iters'],
        alpha_s=a_s, Eg_bare=res['Eg_bare_M']*1e3, Eg_pole=res['Eg_pole_M']*1e3, Eg_qp=res['Eg_qp_M']*1e3,
        ReS_intra=res['Re_Sig_z_intra_M']*1e3, ReS_inter=res['Re_Sig_z_inter_M']*1e3,
        Z_g=res['Z_gamma_M'], gam_z_over_x=res['gam_z_over_x'],
        s=ls, d1=ld1, d2=ld2, obs=obs
    )

def flex_parent_worker(job):
    """Run ONLY the warm-started FLEX ladder so heavy 32x32 / Nw=4096 children launch immediately."""
    tag, par, U, J, T, Nk, sch, nw_list, eval_nws, a_A, c_A, do_rpa, do_d2, return_sig, mix_v = job
    t0 = time.time()
    saved = {}
    sig, mu = None, None
    for Nw in nw_list:
        isig = warm_interp_sigma8(sig, Nk, Nw, Nk) if sig is not None else None
        tol_v = 5e-4 if Nw in eval_nws else 1.5e-3
        res = run_flex(par, U, J, T=T, Nk=Nk, Nw=Nw, target_n=3.0, scheme=sch,
                       max_iter=55, mix=mix_v, tol=tol_v, m_diis=5, init_sig8=isig, init_mu=mu)
        sig, mu = res['Sig8_pos_i'], res['mu']
        if Nw in eval_nws:
            saved[Nw] = dict(
                Sig8_pos_i=res['Sig8_pos_i'], Sigma_HF=res['Sigma_HF'],
                Sig_tot_0=res['Sig_tot_0'], Sig_tot_1=res['Sig_tot_1'],
                mu=res['mu'], converged=res['converged'], iters=res['iters'],
                Eg_bare_M=res['Eg_bare_M'], Eg_pole_M=res['Eg_pole_M'], Eg_qp_M=res['Eg_qp_M'],
                Re_Sig_z_intra_M=res['Re_Sig_z_intra_M'], Re_Sig_z_inter_M=res['Re_Sig_z_inter_M'],
                Z_gamma_M=res['Z_gamma_M'], gam_z_over_x=res['gam_z_over_x']
            )
    return dict(tag=tag, saved=saved, Sig8_final=sig, mu_final=mu, Nk_final=Nk, dt=time.time()-t0)

def eval_saved_worker(job):
    """Evaluate Eliashberg + FLEX observables in parallel from a saved converged FLEX state."""
    tag, par, U, J, T, Nk, Nw, sch, st, a_A, c_A, do_d2 = job
    Hk, _, _ = build_Hk(par, Nk)
    E0, U0 = np.linalg.eigh(Hk)
    ibz_x, ibz_y, _, _, _, weights = get_ibz_maps(Nk)
    Hk_i = Hk[ibz_x, ibz_y]
    Sigma_HF = st['Sigma_HF']
    if sch == "HF_dyn":
        E_ref_i, U_ref_i = np.linalg.eigh(Hk_i + Sigma_HF[None])
    else:
        E_ref_i, U_ref_i = E0[ibz_x, ibz_y], U0[ibz_x, ibz_y]
    Sig_tot8 = st['Sig8_pos_i'].copy()
    Sig_tot8[:, :, 0] += Sigma_HF[0, 0]
    Sig_tot8[:, :, 6] += Sigma_HF[2, 2]
    _, G_pos_i = fast_occ_ibz(Hk_i, Sig_tot8, E_ref_i, st['mu'], T, Nw, weights)
    G_rtau, _, _ = G_pos_ibz_to_rtau8(G_pos_i, E_ref_i, U_ref_i, st['mu'], T, Nk, Nw)
    chi0_ibz = compute_chi0_ibz(G_rtau, T)
    res = dict(st, G_pos_i=G_pos_i, chi0_ibz=chi0_ibz, Nk=Nk, Nw=Nw)
    return _eval_res_record(tag, par, U, J, T, Nk, Nw, sch, res, a_A, c_A, do_d2)

def ladder_worker(job):
    """Run a warm-started Matsubara ladder (Nk, Nw_list), evaluating Eliashberg on eval_nws."""
    tag, par, U, J, T, Nk, sch, nw_list, eval_nws, a_A, c_A, do_rpa, do_d2, return_sig, mix_v = job
    t0 = time.time()
    out = {}
    sig, mu = None, None
    for Nw in nw_list:
        isig = warm_interp_sigma8(sig, Nk, Nw, Nk) if sig is not None else None
        tol_v = 5e-4 if Nw in eval_nws else 1.5e-3
        res = run_flex(par, U, J, T=T, Nk=Nk, Nw=Nw, target_n=3.0, scheme=sch,
                       max_iter=55, mix=mix_v, tol=tol_v, m_diis=5, init_sig8=isig, init_mu=mu)
        sig, mu = res['Sig8_pos_i'], res['mu']
        if Nw in eval_nws:
            rec = _eval_res_record(tag, par, U, J, T, Nk, Nw, sch, res, a_A, c_A, do_d2)
            if do_rpa and Nw == nw_list[-1]:
                Hk, _, _ = build_Hk(par, Nk)
                E0, U0 = np.linalg.eigh(Hk)
                mu0 = find_bare_mu(E0, T, 3.0)
                ibz_x, ibz_y, _, _, _, weights = get_ibz_maps(Nk)
                _, G0_i = fast_occ_ibz(Hk[ibz_x, ibz_y], np.zeros((Nw//2, len(ibz_x), 8), dtype=np.complex128), E0[ibz_x, ibz_y], mu0, T, Nw, weights)
                G0_rt, _, _ = G_pos_ibz_to_rtau8(G0_i, E0[ibz_x, ibz_y], U0[ibz_x, ibz_y], mu0, T, Nk, Nw)
                chi0_b = compute_chi0_ibz(G0_rt, T)
                Us1, _ = build_Us_Uc_8(1.0, 0.1)
                Uc_b = float(1.0 / np.linalg.eigvals(chi0_b[0] @ Us1).real.max())
                Ua = 0.88 * Uc_b
                vp0 = build_V_pair_half(chi0_b, Ua, 0.1*Ua, T, Nk, Nw)
                rpa_s, _  = solve_eliashberg_krylov(G0_i, chi0_b, Ua, 0.1*Ua, T, Nk, Nw, sym="A1g", m_kry=9, v_pair=vp0)
                rpa_d1, _ = solve_eliashberg_krylov(G0_i, chi0_b, Ua, 0.1*Ua, T, Nk, Nw, sym="B1g", m_kry=9, v_pair=vp0)
                fs_s, fs_d1, fs_d2 = solve_static_fs_rpa(par, Ua, 0.1*Ua, T=T, Nk=32, target_n=3.0)
                rec['rpa'] = (rpa_s, rpa_d1)
                rec['fs']  = (fs_s, fs_d1, fs_d2)
            out[Nw] = rec
    ret = dict(tag=tag, data=out, dt=time.time()-t0)
    if return_sig:
        ret['Sig8_final'] = sig
        ret['mu_final'] = mu
        ret['Nk_final'] = Nk
    return ret

def warm32_worker(job):
    tag, par, U, J, T, Nw, sch, Sig_c, Nk_c, mu_c = job
    t0 = time.time()
    Sig0 = warm_interp_sigma8(Sig_c, Nk_c, Nw, 32)
    res = run_flex(par, U, J, T=T, Nk=32, Nw=Nw, target_n=3.0, scheme=sch,
                   max_iter=25, mix=0.35, tol=6e-4, m_diis=5, init_sig8=Sig0, init_mu=mu_c)
    vp = build_V_pair_half(res['chi0_ibz'], U, J, T, 32, Nw)
    ls, a_s = solve_eliashberg_krylov(res['G_pos_i'], res['chi0_ibz'], U, J, T, 32, Nw, sym="A1g", m_kry=8, v_pair=vp)
    ld1, _  = solve_eliashberg_krylov(res['G_pos_i'], res['chi0_ibz'], U, J, T, 32, Nw, sym="B1g", m_kry=7, v_pair=vp)
    obs = compute_flex_observables(par, res, U, J, T, Nk_fine=160, chi_s_i=vp[2])
    return dict(
        tag=tag, scheme=sch, T=T, Nk=32, Nw=Nw, conv=res['converged'], iters=res['iters'],
        alpha_s=a_s, Eg_bare=res['Eg_bare_M']*1e3, Eg_qp=res['Eg_qp_M']*1e3,
        ReS_inter=res['Re_Sig_z_inter_M']*1e3, Z_g=res['Z_gamma_M'],
        s=ls, d1=ld1, obs=obs, dt=time.time()-t0
    )

# ==============================================================================
# 6. MAIN VERIFICATION PIPELINE
# ==============================================================================
def main():
    t_start = time.time()
    n_workers = _detect_workers(cap=20)

    print("================================================================================", flush=True)
    print("SECTION 1: EXACT ANALYTICAL IDENTITIES, SYMMETRY AUDIT & TB PROVENANCE", flush=True)
    print("================================================================================", flush=True)
    U_t, J_t = 3.0, 0.5; Up_t = U_t - 2*J_t; Jp_t = J_t
    W = np.zeros((2,2,2,2))
    for a in range(2):
        for b in range(2):
            for c in range(2):
                for d in range(2):
                    if a==b==c==d: W[a,b,c,d] = U_t
                    elif a==c and b==d and a!=b: W[a,b,c,d] = Up_t
                    elif a==d and b==c and a!=b: W[a,b,c,d] = J_t
                    elif a==b and c==d and a!=c: W[a,b,c,d] = Jp_t
    rng = np.random.default_rng(42)
    Gp = rng.normal(size=(2,2)); Gp = 0.5*(Gp + Gp.T)
    Gm = rng.normal(size=(2,2)); Gm = 0.5*(Gm + Gm.T)
    Sig2_exact = np.zeros((2,2))
    for i in range(2):
        for j in range(2):
            Sig2_exact[i,j] = (-2.0*np.einsum('bcd,aef,ca,de,fb->', W[i], W[:,:,j,:], Gp, Gp, Gm)
                               +1.0*np.einsum('bcd,aef,ce,da,fb->', W[i], W[:,:,j,:], Gp, Gp, Gm))
    chi0_2 = np.zeros((4,4)); Us_2 = np.zeros((4,4)); Uc_2 = np.zeros((4,4))
    for a in range(2):
        for b in range(2):
            for c in range(2):
                for d in range(2):
                    I, J_ = 2*a+b, 2*c+d
                    chi0_2[I,J_] = -Gp[b,d]*Gm[c,a]
                    if a==b==c==d: Us_2[I,J_] = Uc_2[I,J_] = U_t
                    elif a==b and c==d and a!=c: Us_2[I,J_] = J_t; Uc_2[I,J_] = 2*Up_t - J_t
                    elif a==c and b==d and a!=b: Us_2[I,J_] = Up_t; Uc_2[I,J_] = -Up_t + 2*J_t
                    elif a==d and b==c and a!=b: Us_2[I,J_] = Uc_2[I,J_] = Jp_t
    V2_exact = (0.5*(Us_2 @ chi0_2 @ Us_2) + 0.5*(Uc_2 @ chi0_2 @ Uc_2)).reshape(2,2,2,2)
    V2_naive = (0.75*(Us_2 @ chi0_2 @ Us_2) + 0.25*(Uc_2 @ chi0_2 @ Uc_2)).reshape(2,2,2,2)
    err_wick2 = np.max(np.abs(np.einsum('icaj,ca->ij', V2_exact, Gp) - Sig2_exact))
    err_naive = np.max(np.abs(np.einsum('icaj,ca->ij', V2_naive, Gp) - Sig2_exact))
    assert err_wick2 < 1e-14 and err_naive > 1.0
    V1_s = (0.5*(Us_2 + Uc_2)).reshape(2,2,2,2)
    F_t = np.array([[0.3, 0.7], [0.7, 0.5]])
    Phi1 = -np.einsum('icdj,cd->ij', V1_s, F_t)
    err_pair1 = max(abs(Phi1[0,0] - (-U_t*0.3 - Jp_t*0.5)), abs(Phi1[0,1] - (-(Up_t + J_t)*0.7)))
    assert err_pair1 < 1e-14
    err_ibz = verify_ibz_equivalence()
    assert err_ibz < 1e-14
    sq = dict(t1x=-0.5, t1z=-0.1, t2x=0.0, t2z=0.0, t3=0.0, t4=0.0, tpx=0.0, tpz=0.0, ex=0.0, ez=50.0)
    r_e = compute_boltzmann_probes(sq, T_K=50.0, target_n=0.2, Nk=256)
    r_0 = compute_boltzmann_probes(sq, T_K=50.0, target_n=2.0, Nk=256)
    r_h = compute_boltzmann_probes(sq, T_K=50.0, target_n=3.8, Nk=256)
    assert r_e['R_H'] < -4.0 and abs(r_0['R_H']) < 1e-10 and r_h['R_H'] > 4.0
    print(f"  [PASS] Kanamori 2nd-order FLEX Wick error = {err_wick2:.2e} (naive 3/4S+1/4C error = {err_naive:.2f})")
    print(f"  [PASS] Kanamori 1st-order singlet pairing vertex error = {err_pair1:.2e}")
    print(f"  [PASS] Exact D4h-IBZ + bilayer-mirror FLEX equivalence error = {err_ibz:.2e}")
    print(f"  [PASS] 1-band square-lattice Hall sign: n=0.1 -> R_H={r_e['R_H']:+.3f}, n=1.0 -> {r_0['R_H']:+.1e}, n=1.9 -> {r_h['R_H']:+.3f} mm3/C")
    for name, par in [("Luo2023_GGA (2305.15564)", LUO_GGA), ("Wang2025_HSE06 (2412.20465)", WANG_HSE)]:
        Hk, _, _ = build_Hk(par, 128)
        E, _ = np.linalg.eigh(Hk)
        n0 = 8.0 * np.mean(E < 0.0)
        mu3 = find_bare_mu(E, 0.001, 3.0)
        eg0 = par['ez'] + par['tpz'] - 4*par['t1z'] + 4*par['t2z']
        print(f"  [TB] {name:28s}: n(mu=0)={n0:.4f}, mu(n=3)={mu3:+.4f} eV | Eg(M,mu=0)={eg0*1e3:+.1f} meV, Eg(M)-mu={(eg0-mu3)*1e3:+.1f} meV")

    print("\n================================================================================", flush=True)
    print("SECTION 2: PARAMETER-RESOLVED BOLTZMANN HALL-SIGN ANALYSIS (Nk=256, T=100 K)", flush=True)
    print("================================================================================", flush=True)
    # Explicit positive-R_H gamma-free regimes (no universal Hall-sign theorem!)
    p_dez080 = dict(LUO_GGA); p_dez080['ez'] = LUO_GGA['ez'] - 0.80
    p_dez100 = dict(LUO_GGA); p_dez100['ez'] = LUO_GGA['ez'] - 1.00
    r_ce80 = compute_boltzmann_probes(p_dez080, gz_gx=0.5, zz_zx=1.0, target_n=3.0)
    r_ce100 = compute_boltzmann_probes(p_dez100, gz_gx=0.5, zz_zx=1.0, target_n=3.0)
    assert r_ce80['p_gamma'] < 1e-4 and r_ce80['R_H'] > 0.009
    assert r_ce100['p_gamma'] < 1e-4 and r_ce100['R_H'] > 0.014
    print(f"  Positive-R_H gamma-free regimes at n=3.0 (Gz/Gx=0.5, Zz/Zx=1.0):")
    print(f"    Luo GGA dez=-0.80 eV: Eg={r_ce80['Eg_meV']:+6.1f} meV, p_g={r_ce80['p_gamma']:.4f} | R_H={r_ce80['R_H']:+.4f} mm3/C | sxy(a,b)=({r_ce80['sxy_bands'][1]:+.4f}, {r_ce80['sxy_bands'][2]:+.4f}), wz(a,b)=({r_ce80['wz_alpha']:.3f}, {r_ce80['wz_beta']:.3f})")
    print(f"    Luo GGA dez=-1.00 eV: Eg={r_ce100['Eg_meV']:+6.1f} meV, p_g={r_ce100['p_gamma']:.4f} | R_H={r_ce100['R_H']:+.4f} mm3/C | sxy(a,b)=({r_ce100['sxy_bands'][1]:+.4f}, {r_ce100['sxy_bands'][2]:+.4f}), wz(a,b)=({r_ce100['wz_alpha']:.3f}, {r_ce100['wz_beta']:.3f})")

    print("  Path 1 (Crystal-field dez on Luo GGA, n=3.0):")
    print(f"    {'dez':>6} {'Eg':>7} {'p_g':>5} | {'(0.5,1)':>9} {'(1,1)':>9} {'(2,1)':>9} {'(4,1)':>9} {'(4,0.5)':>9}")
    for dez in [0.00, -0.45, -0.65, -0.80, -1.00]:
        p = dict(LUO_GGA); p['ez'] = LUO_GGA['ez'] + dez
        rs = [compute_boltzmann_probes(p, gz_gx=g, zz_zx=z) for g, z in [(0.5,1.0),(1.0,1.0),(2.0,1.0),(4.0,1.0),(4.0,0.5)]]
        if rs[1]['Eg_meV'] < 0:
            assert rs[1]['R_H'] < 0.0 and rs[2]['R_H'] < -0.08 and rs[4]['R_H'] < -0.25
        print(f"    {dez:+6.2f} {rs[1]['Eg_meV']:+7.1f} {rs[1]['p_gamma']:5.3f} | " + " ".join(f"{r['R_H']:+9.4f}" for r in rs))

    print("  Path 2 (Interlayer |t_perp^z| on Luo GGA, n=3.0):")
    print(f"    {'tpz':>6} {'Eg':>7} {'p_g':>5} | {'(0.5,1)':>9} {'(1,1)':>9} {'(2,1)':>9} {'(4,0.5)':>9} | {'(Fa, Fb, Fg) kT':>19} {'wp(eV)':>6}")
    for tpz in [-0.635, -0.80, -0.90, -1.00, -1.20]:
        p = dict(LUO_GGA); p['tpz'] = tpz
        rs = [compute_boltzmann_probes(p, gz_gx=g, zz_zx=z) for g, z in [(0.5,1.0),(1.0,1.0),(2.0,1.0),(4.0,0.5)]]
        if rs[1]['Eg_meV'] < 0:
            assert rs[0]['R_H'] < -0.14 and rs[1]['R_H'] < -0.15 and rs[3]['R_H'] < -0.20
        r1 = rs[1]
        print(f"    {tpz:+6.3f} {r1['Eg_meV']:+7.1f} {r1['p_gamma']:5.3f} | " + " ".join(f"{r['R_H']:+9.4f}" for r in rs) +
              f" | ({r1['F_alpha']:4.2f}, {r1['F_beta']:5.2f}, {r1['F_gamma']:4.2f}) {r1['wp_eV']:6.3f}")

    print("  Path 3 (Luo GGA -> Wang HSE06, n=3.0):")
    for s_val in [0.0, 0.2, 0.6, 1.0]:
        p = {k: (1-s_val)*LUO_GGA[k] + s_val*WANG_HSE[k] for k in TB_KEYS}
        rs = [compute_boltzmann_probes(p, gz_gx=g, zz_zx=z) for g, z in [(0.5,1.0),(1.0,1.0),(2.0,1.0),(4.0,1.0),(4.0,0.5)]]
        r1 = rs[1]
        print(f"    s={s_val:3.1f} Eg={r1['Eg_meV']:+6.1f} p_g={r1['p_gamma']:.3f} | " +
              " ".join(f"{r['R_H']:+8.4f}" for r in rs) +
              f" | wz=({r1['wz_alpha']:.3f},{r1['wz_beta']:.3f}) <v2>=({r1['v2_alpha']:.3f},{r1['v2_beta']:.3f})")
    print("  Doping sweeps (n in [2.7, 3.2]) across all three gamma-free baselines:")
    for name, p in [("Wang_HSE", WANG_HSE), ("Luo_dez-0.80", p_dez080), ("Luo_tpz-1.00", {**LUO_GGA, 'tpz': -1.00})]:
        line = []
        for nt in [2.7, 2.9, 3.0, 3.1, 3.2]:
            r05 = compute_boltzmann_probes(p, target_n=nt, gz_gx=0.5, zz_zx=1.0)
            r10 = compute_boltzmann_probes(p, target_n=nt, gz_gx=1.0, zz_zx=1.0)
            r30 = compute_boltzmann_probes(p, target_n=nt, gz_gx=3.0, zz_zx=0.6)
            line.append(f"n={nt:.1f}:({r05['R_H']:+.3f}/{r10['R_H']:+.3f}/{r30['R_H']:+.3f})")
        print(f"    {name:13s} [(0.5,1)/(1,1)/(3,0.6)]: " + " ".join(line))
    assert compute_boltzmann_probes(WANG_HSE, target_n=3.1, gz_gx=0.5, zz_zx=1.0)['R_H'] > 0.0
    assert compute_boltzmann_probes(p_dez080, target_n=3.2, gz_gx=1.0, zz_zx=1.0)['R_H'] > 0.0
    print("  [PASS] Boltzmann Hall-sign map verified: positive R_H occurs without gamma at Gz/Gx<1 or n>=3.1-3.2; R_H<0 holds at n=3.0 for Gz/Gx>=1, Zz/Zx<=1.")

    print("\n================================================================================", flush=True)
    print("SECTION 3: MATSUBARA-CONVERGED FLEX + ELIASHBERG SUITE (PARALLEL PIPELINE)", flush=True)
    print("================================================================================", flush=True)
    def tpz_p(val):
        p = dict(WANG_HSE); p['tpz'] = val; return p
    def s_p(sv):
        return {k: (1-sv)*LUO_GGA[k] + sv*WANG_HSE[k] for k in TB_KEYS}

    p_dez055 = dict(LUO_GGA); p_dez055['ez'] = LUO_GGA['ez'] - 0.55
    p_dez015 = dict(LUO_GGA); p_dez015['ez'] = LUO_GGA['ez'] - 0.15
    j14, a14, c14 = JIANG_PRESSURE[14.1]
    j90, a90, c90 = JIANG_PRESSURE[90.0]

    # Priority-scheduled parallel FLEX/RPA pipeline: submit heavy 81.2 K parents first,
    # dispatch their 32x32 Nw=2048 & Nw=4096 children with highest priority as soon as ready,
    # and backfill short 116 K / 174 K jobs so all workers stay saturated with minimal tail!
    parent81_jobs = [
        ("M_HSE_sub_81K",  WANG_HSE,    3.0, 0.3, 0.007, 24, "sub_Re",   [256, 512, 1024, 2048], {256, 512, 1024, 2048}, 3.726, 19.746, False, False, True,  0.35),
        ("M_HSE_ful_81K",  WANG_HSE,    3.0, 0.3, 0.007, 24, "full_dyn", [256, 512, 1024, 2048], {256, 512, 1024, 2048}, 3.726, 19.746, False, False, True,  0.35),
        ("M_Luo_sub_81K",  LUO_GGA,     3.0, 0.3, 0.007, 24, "sub_Re",   [512, 1024, 2048],      {512, 1024, 2048},      3.726, 19.746, False, False, True,  0.35),
        ("M_Luo_ful_81K",  LUO_GGA,     3.0, 0.3, 0.007, 24, "full_dyn", [256, 512, 1024, 2048], {256, 512, 1024, 2048}, 3.726, 19.746, False, False, True,  0.35),
        ("M_HSE_1.10_81K", tpz_p(-1.10),3.0, 0.3, 0.007, 24, "sub_Re",   [512, 1024, 2048],      {1024, 2048},           3.726, 19.746, False, False, True,  0.35),
    ]
    other_jobs = [
        # Remaining 81.2 K critical submersion sweep ladders
        ("M_HSE_1.60_81K", tpz_p(-1.60),3.0, 0.3, 0.007, 24, "sub_Re",   [256, 512, 1024, 2048], {256, 512, 1024, 2048}, 3.726, 19.746, False, False, False, 0.35),
        ("M_HSE_1.15_81K", tpz_p(-1.15),3.0, 0.3, 0.007, 24, "sub_Re",   [512, 1024, 2048],      {512, 1024, 2048},      3.726, 19.746, False, False, False, 0.35),
        ("M_HSE_1.25_81K", tpz_p(-1.25),3.0, 0.3, 0.007, 24, "sub_Re",   [512, 2048],            {512, 2048},            3.726, 19.746, False, False, False, 0.35),
        ("M_HSE_2.20_81K", tpz_p(-2.20),3.0, 0.3, 0.007, 24, "sub_Re",   [512, 2048],            {2048},                 3.726, 19.746, False, False, False, 0.35),
        # Group A & B (116 K, Nw=1024, warm-started from fast Nw=256 FLEX-only)
        ("A_Luo_subRe",    LUO_GGA,     3.0, 0.3, 0.010, 24, "sub_Re",   [256, 1024],            {1024},                 3.726, 19.746, True,  True,  False, 0.35),
        ("A_Luo_fulDyn",   LUO_GGA,     3.0, 0.3, 0.010, 24, "full_dyn", [256, 1024],            {1024},                 3.726, 19.746, False, True,  False, 0.35),
        ("A_Luo_inter",    LUO_GGA,     3.0, 0.3, 0.010, 24, "interlayer",[256, 1024],           {1024},                 3.726, 19.746, False, True,  False, 0.35),
        ("A_Luo_HFdyn",    LUO_GGA,     3.0, 0.3, 0.010, 24, "HF_dyn",   [256, 1024],            {1024},                 3.726, 19.746, False, True,  False, 0.35),
        ("B_s0.2_sub",     s_p(0.2),    3.0, 0.3, 0.010, 24, "sub_Re",   [256, 1024],            {1024},                 3.726, 19.746, True,  False, False, 0.35),
        ("B_s0.2_ful",     s_p(0.2),    3.0, 0.3, 0.010, 24, "full_dyn", [256, 1024],            {1024},                 3.726, 19.746, False, False, False, 0.35),
        ("B_s0.6_sub",     s_p(0.6),    3.0, 0.3, 0.010, 24, "sub_Re",   [256, 1024],            {1024},                 3.726, 19.746, True,  False, False, 0.35),
        ("B_s0.6_ful",     s_p(0.6),    3.0, 0.3, 0.010, 24, "full_dyn", [256, 1024],            {1024},                 3.726, 19.746, False, False, False, 0.35),
        ("B_s1.0_sub",     WANG_HSE,    3.0, 0.3, 0.010, 24, "sub_Re",   [256, 1024],            {1024},                 3.726, 19.746, True,  True,  False, 0.35),
        ("B_s1.0_ful",     WANG_HSE,    3.0, 0.3, 0.010, 24, "full_dyn", [256, 1024],            {1024},                 3.726, 19.746, False, True,  False, 0.35),
        ("P1_dez055_sub",  p_dez055,    3.0, 0.3, 0.010, 24, "sub_Re",   [256, 1024],            {1024},                 3.726, 19.746, False, False, False, 0.25),
        ("P1_dez015_ful",  p_dez015,    3.0, 0.3, 0.010, 24, "full_dyn", [256, 1024],            {1024},                 3.726, 19.746, False, False, False, 0.35),
        ("P1_dez080_sub",  p_dez080,    3.0, 0.3, 0.010, 24, "sub_Re",   [256, 1024],            {1024},                 3.726, 19.746, False, False, False, 0.30),
        # Group C (116 K, Nw=1024) for comparison with old Nw=256 -167 meV
        ("C_HSE_1.15_116", tpz_p(-1.15),3.0, 0.3, 0.010, 24, "sub_Re",   [256, 1024],            {1024},                 3.726, 19.746, False, False, False, 0.35),
        ("C_HSE_1.30_116", tpz_p(-1.30),3.0, 0.3, 0.010, 24, "sub_Re",   [256, 1024],            {1024},                 3.726, 19.746, False, False, False, 0.35),
        ("C_HSE_2.20_116", tpz_p(-2.20),3.0, 0.3, 0.010, 24, "sub_Re",   [256, 1024],            {1024},                 3.726, 19.746, False, False, False, 0.35),
        # Group D (174.1 K, Nw=1024) for converged FLEX T_c fits
        ("D_HSE_sub_174",  WANG_HSE,    3.0, 0.3, 0.015, 24, "sub_Re",   [256, 1024],            {1024},                 3.726, 19.746, False, False, False, 0.35),
        ("D_HSE_ful_174",  WANG_HSE,    3.0, 0.3, 0.015, 24, "full_dyn", [256, 1024],            {1024},                 3.726, 19.746, False, False, False, 0.35),
        ("D_Luo_sub_174",  LUO_GGA,     3.0, 0.3, 0.015, 24, "sub_Re",   [256, 1024],            {1024},                 3.726, 19.746, False, False, False, 0.35),
        ("D_Luo_ful_174",  LUO_GGA,     3.0, 0.3, 0.015, 24, "full_dyn", [256, 1024],            {1024},                 3.726, 19.746, False, False, False, 0.35),
        # Group E (Jiang et al. pressure series at 116 K, Nw=1024)
        ("E_P14.1_sub",    j14,         3.0, 0.3, 0.010, 24, "sub_Re",   [256, 1024],            {1024},                 a14,   c14,    False, False, False, 0.35),
        ("E_P14.1_ful",    j14,         3.0, 0.3, 0.010, 24, "full_dyn", [256, 1024],            {1024},                 a14,   c14,    False, False, False, 0.35),
        ("E_P90.0_sub",    j90,         3.0, 0.3, 0.010, 24, "sub_Re",   [256, 1024],            {1024},                 a90,   c90,    False, False, False, 0.35),
        ("E_P90.0_ful",    j90,         3.0, 0.3, 0.010, 24, "full_dyn", [256, 1024],            {1024},                 a90,   c90,    False, False, False, 0.35),
    ]

    t_p0 = time.time()
    rmap = {}
    cmap32 = {}
    hse_4k = None
    yg = None
    # Use spawn context (avoids fork-after-OpenBLAS pthread deadlocks) and ProcessPoolExecutor
    # (never silently hangs if a worker exits unexpectedly). Decouple FLEX parent ladders from
    # Eliashberg evaluation so heavy 32x32 Nw=2048 and 24x24 Nw=4096 jobs launch immediately.
    p81_meta = {j[0]: j for j in parent81_jobs}
    with ProcessPoolExecutor(max_workers=n_workers, mp_context=mp.get_context("spawn")) as pool:
        hi_queue = [("p81", j[0], flex_parent_worker, (j,)) for j in parent81_jobs]
        lo_queue = [("oth", j[0], ladder_worker, (j,)) for j in other_jobs] + [("yg", "yigao", yigao_worker, (None,))]
        active = {}
        warm_spec = {
            "M_HSE_sub_81K":  [("Wang_HSE_sub",  WANG_HSE,    "sub_Re"), ("Wang_HSE_1.05", tpz_p(-1.05), "sub_Re")],
            "M_HSE_ful_81K":  [("Wang_HSE_ful",  WANG_HSE,    "full_dyn")],
            "M_Luo_sub_81K":  [("Luo_GGA_sub",   LUO_GGA,     "sub_Re")],
            "M_Luo_ful_81K":  [("Luo_GGA_ful",   LUO_GGA,     "full_dyn")],
            "M_HSE_1.10_81K": [("Wang_HSE_1.10", tpz_p(-1.10),"sub_Re")],
        }
        while hi_queue or lo_queue or active:
            while len(active) < n_workers and (hi_queue or lo_queue):
                kind, key, fn, arg = hi_queue.pop(0) if hi_queue else lo_queue.pop(0)
                active[pool.submit(fn, *arg)] = (kind, key)
            done_futs, _ = wait(active.keys(), return_when=FIRST_COMPLETED)
            for fut in done_futs:
                kind, key = active.pop(fut)
                res = fut.result()
                if kind == "yg":
                    yg = res
                elif kind == "p81":
                    rmap[key] = {}
                    # Launch heaviest 32x32 / Nw=4096 children with highest priority first!
                    for wkey, wpar, wsch in warm_spec[key]:
                        hi_queue.insert(0, ("w32", wkey, warm32_worker, ((wkey, wpar, 3.0, 0.3, 0.007, 2048, wsch, res['Sig8_final'], res['Nk_final'], res['mu_final']),)))
                    if key == "M_HSE_sub_81K":
                        hi_queue.insert(0, ("4k", "HSE_4k", _run_hse_4k_worker, ((res['Sig8_final'], res['mu_final']),)))
                    # Fan out Eliashberg+observables for each saved Nw in parallel!
                    _, jpar, jU, jJ, jT, jNk, jsch, _, _, ja, jc, _, jd2, _, _ = p81_meta[key]
                    for nw_s in sorted(res['saved'].keys(), reverse=True):
                        lo_queue.insert(0, ("ev", (key, nw_s), eval_saved_worker, ((key, jpar, jU, jJ, jT, jNk, nw_s, jsch, res['saved'][nw_s], ja, jc, jd2),)))
                elif kind == "ev":
                    ptag, pnw = key
                    rmap[ptag][pnw] = res
                elif kind == "oth":
                    rmap[key] = res['data']
                elif kind == "w32":
                    cmap32[key] = res
                elif kind == "4k":
                    hse_4k = res

    print(f"  Completed ALL {1 + len(rmap) + len(cmap32) + 1} parallel FLEX/RPA pipelines ({n_workers} workers) in {time.time()-t_p0:.1f}s!", flush=True)

    print("\n--- Published Benchmark: Yi Gao (arXiv:2502.19840) Bare Matsubara RPA (32x32, Nw=512) ---")
    assert 1.85 < yg['Uc'] < 2.00 and yg['s'] > 1.0 and yg['s'] > yg['d1'] > yg['d2']
    print(f"  [PASS] Wang HSE06 (mu=0, n={yg['nh0']:.3f}, T=0.007 eV, J=U/6): U_c={yg['Uc']:.4f} eV | U=1.70 (a_s={yg['alpha_s']:.4f}): s+-={yg['s']:.4f}, d1={yg['d1']:.4f}, d2={yg['d2']:.4f}")

    print("\n--- Group M: Matsubara-Cutoff Convergence & 81.2 K (T=0.007 eV) Critical Depth (Nk=24) ---")
    print("  1) Convergence ladder on Wang_HSE sub_Re, Wang_HSE(tpz=-1.60) sub_Re, & Wang_HSE full_dyn:")
    for label, tag, nws in [
        ("Wang_HSE sub_Re",  "M_HSE_sub_81K",  [256, 512, 1024, 2048]),
        ("HSE tpz=-1.60 sub","M_HSE_1.60_81K", [256, 512, 1024, 2048]),
        ("Wang_HSE full_dyn","M_HSE_ful_81K",  [256, 512, 1024, 2048]),
        ("Luo_GGA full_dyn", "M_Luo_ful_81K",  [256, 512, 1024, 2048]),
        ("Luo_GGA sub_Re",   "M_Luo_sub_81K",  [512, 1024, 2048]),
    ]:
        for Nw in nws:
            r = rmap[tag][Nw]; o = r['obs']
            assert r['conv'], f"{tag} Nw={Nw} failed"
            print(f"    {label:18s} Nw={Nw:4d} ({r['iters']:2d}it): a_s={r['alpha_s']:.4f} Eg_qp={r['Eg_qp']:+7.1f} Zg={r['Z_g']:.3f} ReS_int={r['ReS_inter']:+7.1f} | s+-={r['s']:.4f} d1={r['d1']:.4f} | RH={o['R_H']:+.4f} R_NMR={o['R_NMR']:.2f}")
    assert hse_4k['conv']
    print(f"    {'Wang_HSE sub_Re':18s} Nw=4096 ({hse_4k['iters']:2d}it): a_s={hse_4k['alpha_s']:.4f} Eg_qp={hse_4k['Eg_qp']:+7.1f} Zg={hse_4k['Z_g']:.3f} ReS_int={hse_4k['ReS_inter']:+7.1f} | s+-={hse_4k['s']:.4f} d1={hse_4k['d1']:.4f} | RH={hse_4k['obs']['R_H']:+.4f} R_NMR={hse_4k['obs']['R_NMR']:.2f}")
    s_512, s_1k, s_2k, s_4k = rmap["M_HSE_sub_81K"][512]['s'], rmap["M_HSE_sub_81K"][1024]['s'], rmap["M_HSE_sub_81K"][2048]['s'], hse_4k['s']
    s_ext = s_4k - (s_2k - s_4k) / 3.0
    print(f"    => 1/Nw^2 Richardson check (HSE sub_Re, 81.2 K): s(2048)={s_2k:.4f}, s(4096)={s_4k:.4f}, extrap={s_ext:.4f} (Nw=2048 within {abs(s_2k-s_ext)/s_ext*100:.2f}%)")
    # Confirm reviewer's 256->512 drops and collapse of spurious Nw=256 full_dyn d-wave takeover!
    assert abs(rmap["M_HSE_sub_81K"][256]['s'] - 1.314) < 0.005 and abs(rmap["M_HSE_sub_81K"][512]['s'] - 1.178) < 0.005
    assert abs(rmap["M_HSE_1.60_81K"][256]['s'] - 1.102) < 0.005 and abs(rmap["M_HSE_1.60_81K"][512]['s'] - 0.748) < 0.005
    assert rmap["M_HSE_ful_81K"][256]['d1'] > rmap["M_HSE_ful_81K"][256]['s']
    assert rmap["M_HSE_ful_81K"][2048]['s'] > 2.5 * rmap["M_HSE_ful_81K"][2048]['d1']

    print("\n  2) Converged 81.2 K (T=0.007 eV, Nw=2048, Nk=24) Critical Submersion Depth Sweep (Wang_HSE sub_Re):")
    sweep_tags = [("M_HSE_sub_81K",-0.999),("M_HSE_1.10_81K",-1.10),("M_HSE_1.15_81K",-1.15),("M_HSE_1.25_81K",-1.25),("M_HSE_1.60_81K",-1.60),("M_HSE_2.20_81K",-2.20)]
    for tag, tpz in sweep_tags:
        r = rmap[tag][2048]; o = r['obs']
        assert r['conv'] and r['s'] > 2.5 * r['d1']
        print(f"    tpz={tpz:6.3f} eV: Eg0={r['Eg_bare']:+7.1f} -> Eg_qp={r['Eg_qp']:+7.1f} meV (Zg={r['Z_g']:.3f}) | s+-={r['s']:.4f} d1={r['d1']:.4f} | RH={o['R_H']:+.4f} T1T_zz={o['T1T_zz']:5.2f} R_NMR={o['R_NMR']:.2f}")
    # Critical depth across Nw at 81.2 K
    for Nw, tags_nw in [
        (512,  [("M_HSE_1.15_81K", -1.15), ("M_HSE_1.25_81K", -1.25)]),
        (1024, [("M_HSE_1.10_81K", -1.10), ("M_HSE_1.15_81K", -1.15)]),
        (2048, [("M_HSE_1.10_81K", -1.10), ("M_HSE_1.15_81K", -1.15)]),
    ]:
        (t1_tag, t1), (t2_tag, t2) = tags_nw
        r1, r2 = rmap[t1_tag][Nw], rmap[t2_tag][Nw]
        assert r1['s'] >= 1.0 >= r2['s']
        f = (1.0 - r1['s']) / (r2['s'] - r1['s'])
        eg_c = r1['Eg_qp'] + f*(r2['Eg_qp'] - r1['Eg_qp'])
        eb_c = r1['Eg_bare'] + f*(r2['Eg_bare'] - r1['Eg_bare'])
        tc   = t1 + f*(t2 - t1)
        print(f"    => 81.2 K (Nk=24, Nw={Nw:4d}) lambda_s+-=1.00: tpz_c={tc:.4f} eV, Eg_qp^crit={eg_c:.1f} meV, Eg_bare^crit={eb_c:.1f} meV")
        if Nw == 2048:
            assert -120.0 < eg_c < -105.0

    print("\n--- Group F: High-Resolution Audit (32x32, Nw=2048, T=81.2 K) & 4-Probe Discriminant Matrix ---")
    for key in ["Luo_GGA_sub", "Luo_GGA_ful", "Wang_HSE_sub", "Wang_HSE_ful", "Wang_HSE_1.05", "Wang_HSE_1.10"]:
        r = cmap32[key]; o = r['obs']
        assert r['conv'], f"32x32 {key} failed"
        print(f"  {key:14s} (32x32, Nw=2048, {r['iters']:2d}it): a_s={r['alpha_s']:.4f} Eg_qp={r['Eg_qp']:+6.1f} ReS_int={r['ReS_inter']:+6.1f} Zg={r['Z_g']:.3f} | "
              f"s+-={r['s']:.4f} d1={r['d1']:.4f} | RH={o['R_H']:+.4f} wp={o['wp']:.3f} T1T_zz={o['T1T_zz']:5.2f} T1T_int={o['T1T_zz_int']:+6.2f} R_NMR={o['R_NMR']:.2f} F=({o['F'][0]:.2f},{o['F'][1]:.2f},{o['F'][2]:.2f})")
    r32_1, r32_2 = cmap32["Wang_HSE_1.05"], cmap32["Wang_HSE_1.10"]
    assert r32_1['s'] > 1.0 > r32_2['s']
    f32 = (1.0 - r32_1['s']) / (r32_2['s'] - r32_1['s'])
    eg32_c = r32_1['Eg_qp'] + f32 * (r32_2['Eg_qp'] - r32_1['Eg_qp'])
    eb32_c = r32_1['Eg_bare'] + f32 * (r32_2['Eg_bare'] - r32_1['Eg_bare'])
    tpz32_c = -1.05 + f32 * (-1.10 - (-1.05))
    print(f"  => 81.2 K (32x32, Nw=2048) lambda_s+-=1.00: tpz_c={tpz32_c:.4f} eV, Eg_qp^crit={eg32_c:.1f} meV, Eg_bare^crit={eb32_c:.1f} meV")
    assert -110.0 < eg32_c < -95.0
    assert cmap32["Wang_HSE_sub"]['s'] > 1.10 and cmap32["Wang_HSE_sub"]['s'] > 1.45 * cmap32["Luo_GGA_sub"]['s']
    assert cmap32["Wang_HSE_ful"]['s'] < 0.60 and cmap32["Wang_HSE_ful"]['s'] > 2.5 * cmap32["Wang_HSE_ful"]['d1']
    assert cmap32["Wang_HSE_sub"]['obs']['R_NMR'] / cmap32["Wang_HSE_ful"]['obs']['R_NMR'] > 12.0
    assert cmap32["Luo_GGA_sub"]['obs']['R_NMR'] / cmap32["Wang_HSE_ful"]['obs']['R_NMR'] > 50.0

    print("\n--- Group A: Double-Counting Decomposition on Luo GGA (T=116.0 K, 24x24, Nw=1024) ---")
    for tag in ["A_Luo_subRe", "A_Luo_fulDyn", "A_Luo_inter", "A_Luo_HFdyn"]:
        r = rmap[tag][1024]; o = r['obs']
        assert r['conv']
        print(f"  {tag:13s} ({r['iters']:2d}it): a_s={r['alpha_s']:.4f} Eg_qp={r['Eg_qp']:+6.1f} meV (p_g={o['p_g']:.3f}) ReS_int={r['ReS_inter']:+6.1f} Zg={r['Z_g']:.3f} | s+-={r['s']:.4f} d1={r['d1']:.4f} d2={r['d2']:.4f} | RH={o['R_H']:+.4f} R_NMR={o['R_NMR']:.2f}")
    assert rmap["A_Luo_subRe"][1024]['ReS_inter'] < -300.0
    assert rmap["A_Luo_subRe"][1024]['s'] > rmap["A_Luo_fulDyn"][1024]['s']
    assert rmap["A_Luo_HFdyn"][1024]['Eg_qp'] < 0.0 and rmap["A_Luo_HFdyn"][1024]['s'] > rmap["A_Luo_subRe"][1024]['s']

    print("\n--- Group B: 4-Method GGA -> HSE06 Lifshitz Phase Diagram (T=116.0 K, 24x24, Nw=1024) ---")
    print(f"  {'s':>4} {'Eg0':>6} | {'FS(s/d1/d2)':>17} | {'RPA88(s/d1)':>11} | {'subFLEX(Eg_qp, s/d1, RH, RNMR)':>32} | {'fulFLEX(Eg_qp, s/d1, RH, RNMR)':>32}")
    for s_val in [0.0, 0.2, 0.6, 1.0]:
        rs = rmap["A_Luo_subRe"][1024] if s_val == 0.0 else rmap[f"B_s{s_val:.1f}_sub"][1024]
        rf = rmap["A_Luo_fulDyn"][1024] if s_val == 0.0 else rmap[f"B_s{s_val:.1f}_ful"][1024]
        assert rs['conv'] and rf['conv']
        fs = rs['fs']; br = rs['rpa']; os_, of_ = rs['obs'], rf['obs']
        print(f"  {s_val:4.1f} {rs['Eg_bare']:+6.1f} | {fs[0]:5.2f}/{fs[1]:5.2f}/{fs[2]:5.2f} | {br[0]:5.2f}/{br[1]:5.2f} | "
              f"{rs['Eg_qp']:+6.1f} {rs['s']:5.3f}/{rs['d1']:5.3f} {os_['R_H']:+6.3f} {os_['R_NMR']:4.2f} | "
              f"{rf['Eg_qp']:+6.1f} {rf['s']:5.3f}/{rf['d1']:5.3f} {of_['R_H']:+6.3f} {of_['R_NMR']:4.2f}")
    p1s, p1f, p180 = rmap["P1_dez055_sub"][1024], rmap["P1_dez015_ful"][1024], rmap["P1_dez080_sub"][1024]
    assert p1s['conv'] and p1f['conv'] and p180['conv']
    print(f"  Path 1 domes (Luo_dez, Nw=1024): sub_Re (dez=-0.55): Eg_qp={p1s['Eg_qp']:+5.1f} meV, s+-={p1s['s']:.4f} (d1={p1s['d1']:.4f}), RH={p1s['obs']['R_H']:+.3f}, R_NMR={p1s['obs']['R_NMR']:.2f}")
    print(f"                                   full_dyn (dez=-0.15): Eg_qp={p1f['Eg_qp']:+5.1f} meV, s+-={p1f['s']:.4f} (d1={p1f['d1']:.4f}), RH={p1f['obs']['R_H']:+.3f}, R_NMR={p1f['obs']['R_NMR']:.2f}")
    print(f"  FLEX check at Boltzmann counterexample (Luo dez=-0.80 sub_Re): Eg_qp={p180['Eg_qp']:+5.1f} meV (p_g={p180['obs']['p_g']:.4f}), <ImSz>/<ImSx>={p180['gam_z_over_x']:.2f}, RH_FLEX={p180['obs']['R_H']:+.4f} mm3/C, s+-={p180['s']:.4f}")
    assert rmap["B_s1.0_sub"][1024]['s'] > 1.05 and rmap["B_s1.0_sub"][1024]['s'] > 1.55 * rmap["A_Luo_subRe"][1024]['s']
    assert rmap["B_s0.2_ful"][1024]['s'] > rmap["A_Luo_fulDyn"][1024]['s'] and rmap["B_s0.2_ful"][1024]['s'] > rmap["B_s1.0_ful"][1024]['s']
    assert p180['gam_z_over_x'] > 3.0 and p180['obs']['R_H'] < -0.15

    print("\n--- Group C: 116.0 K Converged Critical Submersion Depth (Nw=1024, Nk=24; vs old Nw=256) ---")
    for tag, tpz in [("B_s1.0_sub",-0.999),("C_HSE_1.15_116",-1.15),("C_HSE_1.30_116",-1.30),("C_HSE_2.20_116",-2.20)]:
        r = rmap[tag][1024]; o = r['obs']
        assert r['conv'] and r['s'] > 3.0 * r['d1']
        print(f"  tpz={tpz:6.3f} eV: Eg0={r['Eg_bare']:+7.1f} -> Eg_qp={r['Eg_qp']:+7.1f} meV (Zg={r['Z_g']:.3f}) | s+-={r['s']:.4f} d1={r['d1']:.4f} | RH={o['R_H']:+.4f} R_NMR={o['R_NMR']:.2f}")
    rc1, rc2 = rmap["B_s1.0_sub"][1024], rmap["C_HSE_1.15_116"][1024]
    fc = (1.0 - rc1['s']) / (rc2['s'] - rc1['s'])
    eg116_c = rc1['Eg_qp'] + fc * (rc2['Eg_qp'] - rc1['Eg_qp'])
    eb116_c = rc1['Eg_bare'] + fc * (rc2['Eg_bare'] - rc1['Eg_bare'])
    print(f"  => 116.0 K (Nk=24, Nw=1024) lambda_s+-=1.00: Eg_qp^crit={eg116_c:.1f} meV, Eg_bare^crit={eb116_c:.1f} meV (vs underconverged Nw=256: -167.0 meV)")
    assert -105.0 < eg116_c < -94.0

    print("\n--- Group D: Converged Temperature Scaling & FLEX T_c (Nk=24, Nw=1024; 81.2 / 116.0 / 174.1 K) ---")
    def tc_fit(name, pts):
        Ts = np.array([t for t, _, _ in pts])
        ls = np.array([s for _, s, _ in pts])
        ld = np.array([d for _, _, d in pts])
        bs, as_ = np.polyfit(np.log(Ts), ls, 1)
        bd, ad  = np.polyfit(np.log(Ts), ld, 1)
        tc_s = np.exp((1.0 - as_) / bs) / KB_EV if bs < 0 else 0.0
        tc_d = np.exp((1.0 - ad) / bd) / KB_EV if bd < 0 else 0.0
        print(f"  {name:8s}: " + " | ".join(f"{t/KB_EV:5.1f}K: s={s:.4f}, d1={d:.4f}" for t, s, d in pts))
        print(f"            => log-T fit: T_c(s+-) = {tc_s:.1f} K, T_c(d_x2-y2) = {tc_d:.2f} K")
        return tc_s, tc_d

    tc_hs, _ = tc_fit("HSE_sub", [(0.007, rmap["M_HSE_sub_81K"][1024]['s'], rmap["M_HSE_sub_81K"][1024]['d1']),
                                  (0.010, rmap["B_s1.0_sub"][1024]['s'],    rmap["B_s1.0_sub"][1024]['d1']),
                                  (0.015, rmap["D_HSE_sub_174"][1024]['s'], rmap["D_HSE_sub_174"][1024]['d1'])])
    tc_hf, tc_hfd = tc_fit("HSE_ful", [(0.007, rmap["M_HSE_ful_81K"][1024]['s'], rmap["M_HSE_ful_81K"][1024]['d1']),
                                       (0.010, rmap["B_s1.0_ful"][1024]['s'],    rmap["B_s1.0_ful"][1024]['d1']),
                                       (0.015, rmap["D_HSE_ful_174"][1024]['s'], rmap["D_HSE_ful_174"][1024]['d1'])])
    tc_ls, _ = tc_fit("Luo_sub", [(0.007, rmap["M_Luo_sub_81K"][1024]['s'], rmap["M_Luo_sub_81K"][1024]['d1']),
                                  (0.010, rmap["A_Luo_subRe"][1024]['s'],   rmap["A_Luo_subRe"][1024]['d1']),
                                  (0.015, rmap["D_Luo_sub_174"][1024]['s'], rmap["D_Luo_sub_174"][1024]['d1'])])
    tc_lf, _ = tc_fit("Luo_ful", [(0.007, rmap["M_Luo_ful_81K"][1024]['s'], rmap["M_Luo_ful_81K"][1024]['d1']),
                                  (0.010, rmap["A_Luo_fulDyn"][1024]['s'],  rmap["A_Luo_fulDyn"][1024]['d1']),
                                  (0.015, rmap["D_Luo_ful_174"][1024]['s'], rmap["D_Luo_ful_174"][1024]['d1'])])
    print(f"  HSE_sub thermal squeezing (Nw=1024): Z_g(174.1K->81.2K) = {rmap['D_HSE_sub_174'][1024]['Z_g']:.3f} -> {rmap['M_HSE_sub_81K'][1024]['Z_g']:.3f}, Eg_qp = {rmap['D_HSE_sub_174'][1024]['Eg_qp']:+.1f} -> {rmap['M_HSE_sub_81K'][1024]['Eg_qp']:+.1f} meV")
    assert tc_hs > 150.0 and tc_ls > tc_lf and tc_hf < 1.0 and tc_hfd < 1.0

    print("\n--- Group E: Jiang et al. (arXiv:2409.17861) Bulk Pressure Series (T=116.0 K, Nw=1024) ---")
    for P in [14.1, 90.0]:
        rs, rf = rmap[f"E_P{P:.1f}_sub"][1024], rmap[f"E_P{P:.1f}_ful"][1024]
        assert rs['conv'] and rf['conv']
        print(f"  P={P:4.1f} GPa (Eg0={rs['Eg_bare']:+5.1f}) | subRe: s+-={rs['s']:.4f} d1={rs['d1']:.4f} Zg={rs['Z_g']:.3f} RH={rs['obs']['R_H']:+.4f} R_NMR={rs['obs']['R_NMR']:.2f} | "
              f"full: Eg_qp={rf['Eg_qp']:+5.1f} ReS_int={rf['ReS_inter']:+6.1f} s+-={rf['s']:.4f} RH={rf['obs']['R_H']:+.4f} R_NMR={rf['obs']['R_NMR']:.2f}")
    assert rmap["E_P14.1_sub"][1024]['obs']['R_H'] > 0.0 and rmap["E_P14.1_ful"][1024]['obs']['R_H'] < 0.0
    assert rmap["E_P90.0_sub"][1024]['s'] > rmap["E_P14.1_sub"][1024]['s']

    print("\n--- Summary of Derived Ratios & Converged Gamma-Free FLEX Bounds ---")
    enh24_sub = rmap["M_HSE_sub_81K"][2048]['s'] / rmap["M_Luo_sub_81K"][2048]['s']
    enh32_sub = cmap32["Wang_HSE_sub"]['s'] / cmap32["Luo_GGA_sub"]['s']
    enh24_ful = rmap["M_HSE_sub_81K"][2048]['s'] / rmap["M_Luo_ful_81K"][2048]['s']
    enh32_ful = cmap32["Wang_HSE_sub"]['s'] / cmap32["Luo_GGA_ful"]['s']
    enh116_sub = rmap["B_s1.0_sub"][1024]['s'] / rmap["A_Luo_subRe"][1024]['s']
    dom24_deep = rmap["M_HSE_2.20_81K"][2048]['s'] / rmap["M_HSE_2.20_81K"][2048]['d1']
    dom32_ful = cmap32["Wang_HSE_ful"]['s'] / cmap32["Wang_HSE_ful"]['d1']
    rnmr_m = cmap32["Luo_GGA_sub"]['obs']['R_NMR']
    rnmr_s = cmap32["Wang_HSE_sub"]['obs']['R_NMR']
    rnmr_d = cmap32["Wang_HSE_ful"]['obs']['R_NMR']
    t1_m = cmap32["Luo_GGA_sub"]['obs']['T1T_zz']
    t1_s = cmap32["Wang_HSE_sub"]['obs']['T1T_zz']
    t1_d = cmap32["Wang_HSE_ful"]['obs']['T1T_zz']
    gfree_rhs = []
    for tag, d_nw in rmap.items():
        nw_max = max(d_nw.keys())
        r = d_nw[nw_max]
        if r['Eg_qp'] < 0.0:
            gfree_rhs.append((f"{tag}@Nw{nw_max}", r['obs']['R_H']))
    for key, r in cmap32.items():
        if r['Eg_qp'] < 0.0:
            gfree_rhs.append((f"32x32:{key}", r['obs']['R_H']))
    rh_min = min(gfree_rhs, key=lambda x: x[1])
    rh_max = max(gfree_rhs, key=lambda x: x[1])
    print(f"  Enhancement Wang_HSE sub_Re / Luo_GGA sub_Re (81.2 K, Nw=2048): 24x24={enh24_sub:.4f}x ({enh24_sub:.2f}x), 32x32={enh32_sub:.4f}x ({enh32_sub:.2f}x)")
    print(f"  Enhancement Wang_HSE sub_Re / Luo_GGA full_dyn (81.2 K, Nw=2048): 24x24={enh24_ful:.4f}x ({enh24_ful:.2f}x), 32x32={enh32_ful:.4f}x ({enh32_ful:.2f}x)")
    print(f"  Enhancement Wang_HSE sub_Re / Luo_GGA sub_Re (116.0 K, Nw=1024, 24x24): {enh116_sub:.4f}x ({enh116_sub:.2f}x)")
    print(f"  No d-wave takeover (81.2 K, Nw=2048): s+-/d1 = {dom24_deep:.2f}x (tpz=-2.20 sub_Re, 24x24), {dom32_ful:.2f}x (Wang_HSE full_dyn, 32x32)")
    print(f"  4-probe R_NMR contrasts (32x32, 2048, 81.2 K): shallow/deep={rnmr_s/rnmr_d:.2f}x, metallic/shallow={rnmr_m/rnmr_s:.2f}x, metallic/deep={rnmr_m/rnmr_d:.1f}x")
    print(f"  4-probe [1/(T1T)]_zz contrasts (32x32, 2048, 81.2 K): shallow/deep={t1_s/t1_d:.2f}x, metallic/shallow={t1_m/t1_s:.1f}x, metallic/deep={t1_m/t1_d:.1f}x")
    print(f"  Converged gamma-free FLEX R_H range ({len(gfree_rhs)} points): [{rh_min[1]:+.4f} ({rh_min[0]}), {rh_max[1]:+.4f} ({rh_max[0]})] mm3/C")
    assert 1.50 < enh24_sub < 1.53 and 1.49 < enh32_sub < 1.51
    assert 1.75 < enh24_ful < 1.78 and 1.69 < enh32_ful < 1.72
    assert 1.62 < enh116_sub < 1.65
    assert dom24_deep > 2.8 and dom32_ful > 3.1
    assert all(val < -0.10 for _, val in gfree_rhs)

    print(f"\nALL VERIFICATION CHECKS PASSED! Total wall time: {time.time()-t_start:.1f}s", flush=True)

def _run_hse_4k_worker(args):
    sig2k, mu2k = args
    s0 = warm_interp_sigma8(sig2k, 24, 4096, 24)
    r4 = run_flex(WANG_HSE, 3.0, 0.3, T=0.007, Nk=24, Nw=4096, target_n=3.0, scheme="sub_Re",
                  max_iter=20, mix=0.35, tol=6e-4, m_diis=5, init_sig8=s0, init_mu=mu2k)
    vp4 = build_V_pair_half(r4['chi0_ibz'], 3.0, 0.3, 0.007, 24, 4096)
    ls4, a4 = solve_eliashberg_krylov(r4['G_pos_i'], r4['chi0_ibz'], 3.0, 0.3, 0.007, 24, 4096, sym="A1g", m_kry=8, v_pair=vp4)
    ld4, _  = solve_eliashberg_krylov(r4['G_pos_i'], r4['chi0_ibz'], 3.0, 0.3, 0.007, 24, 4096, sym="B1g", m_kry=7, v_pair=vp4)
    ob4 = compute_flex_observables(WANG_HSE, r4, 3.0, 0.3, 0.007, Nk_fine=160, chi_s_i=vp4[2])
    return dict(conv=r4['converged'], iters=r4['iters'], alpha_s=a4, Eg_qp=r4['Eg_qp_M']*1e3,
                Z_g=r4['Z_gamma_M'], ReS_inter=r4['Re_Sig_z_inter_M']*1e3, s=ls4, d1=ld4, obs=ob4)

if __name__ == "__main__":
    main()
