#!/usr/bin/env python3
"""
Self-contained verification script for Physics Commons PC-008691 (PC-8691, issue #15187):
"gamma-band configuration that maximizes Tc in strained La1.5Pr1.5Ni2O7 films"

Dependencies: Python 3 standard library, numpy, scipy ONLY (no numba, no network).
Reproduces and verifies all 8 quantitative result suites in SOLUTION.md on converged
momentum meshes (48x48x16 baseline with 64x64x16 and 48x48x24 convergence checks):
  Suite 1: 6-component real-FFT static chi0(0,0) vs analytic Lindhard, full complex chi0, & 1/8-wedge + 8x8 solver
  Suite 2: Converged 2D benchmark (48x48x1) of Ryee et al., PRL 135, 236003 (2025) [arXiv:2506.21480]
  Suite 3: Converged 3D Wz-scaling & L1-L2 crystal-field phase diagram (SLAO -2.0%, 48x48x16)
  Suite 4: Full dynamic Matsubara-frequency 3D matrix-RPA linearized Eliashberg (16x16x8, Nwf=18)
  Suite 5: Converged physical tuning knobs (48x48x16): epitaxial strain, rigid-band doping
           (DOP20_W16, DOP20_W24, DOP25_W16), and U=0.85 eV non-Stoner control
  Suite 6: Cross-Hamiltonian (diag, Wang 2604.02191, Gu 2306.07275 BCT), U/V/T & DMFT/ARPES (48x48x16)
  Suite 7: 3D momentum-mesh convergence & uncertainty audit (24x24x12 -> 32x32x16 -> 48x48x16 -> 64x64x16
           and out-of-plane Nz in {12, 16, 24} check) for doping & crystal-field sweeps
  Suite 8: Analytic 3D DOS relation N_gamma(EF)/D0 = (1/pi)*arccos(-zeta) & 3D Boltzmann Hall R_H (192x192x16)
"""
import os
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"

import gc
import time
import multiprocessing
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from numpy.polynomial.legendre import leggauss
from scipy.fft import rfftn, irfftn, fftn, ifftn
from scipy.optimize import brentq
from scipy.sparse.linalg import LinearOperator, eigs

# ==============================================================================
# 1. Published DFT-MLWF Tight-Binding Parameters (eV)
# ==============================================================================
# Ryee, Witt, Sangiovanni, Wehling, PRL 135, 236003 (2025) [arXiv:2506.21480], Table S1
RYEE_TABLE = {
    -3.00: dict(e0=0.7306, tx1=-0.4999, tx2=0.0727, tx3=-0.0544, tz1=-0.0825, tz2=-0.0142,
                txp=-0.0021, txp1=-0.0036, txp2=0.0018, tzp=-0.6408, tzp1=0.0049, tzp2=0.0080,
                txz1=0.2084, txz3=0.0242, txzp1=-0.0276),
    -2.50: dict(e0=0.6467, tx1=-0.4925, tx2=0.0714, tx3=-0.0524, tz1=-0.0870, tz2=-0.0141,
                txp=-0.0023, txp1=-0.0035, txp2=0.0019, tzp=-0.6424, tzp1=0.0074, tzp2=0.0086,
                txz1=0.2103, txz3=0.0235, txzp1=-0.0286),
    -2.25: dict(e0=0.6045, tx1=-0.4884, tx2=0.0708, tx3=-0.0514, tz1=-0.0892, tz2=-0.0142,
                txp=-0.0023, txp1=-0.0033, txp2=0.0019, tzp=-0.6418, tzp1=0.0087, tzp2=0.0086,
                txz1=0.2113, txz3=0.0232, txzp1=-0.0291),
    -2.00: dict(e0=0.5556, tx1=-0.4829, tx2=0.0700, tx3=-0.0501, tz1=-0.0914, tz2=-0.0143,
                txp=-0.0025, txp1=-0.0031, txp2=0.0020, tzp=-0.6406, tzp1=0.0102, tzp2=0.0088,
                txz1=0.2124, txz3=0.0228, txzp1=-0.0291),
    -1.50: dict(e0=0.4963, tx1=-0.4756, tx2=0.0690, tx3=-0.0489, tz1=-0.0947, tz2=-0.0148,
                txp=-0.0029, txp1=-0.0031, txp2=0.0021, tzp=-0.6380, tzp1=0.0126, tzp2=0.0088,
                txz1=0.2145, txz3=0.0226, txzp1=-0.0295),
    -1.00: dict(e0=0.4308, tx1=-0.4666, tx2=0.0677, tx3=-0.0477, tz1=-0.0998, tz2=-0.0158,
                txp=-0.0036, txp1=-0.0032, txp2=0.0023, tzp=-0.6265, tzp1=0.0165, tzp2=0.0084,
                txz1=0.2178, txz3=0.0226, txzp1=-0.0302),
     0.00: dict(e0=0.3049, tx1=-0.4486, tx2=0.0656, tx3=-0.0455, tz1=-0.1085, tz2=-0.0174,
                txp=-0.0052, txp1=-0.0031, txp2=0.0027, tzp=-0.6048, tzp1=0.0235, tzp2=0.0077,
                txz1=0.2227, txz3=0.0224, txzp1=-0.0307),
     1.00: dict(e0=0.1891, tx1=-0.4313, tx2=0.0637, tx3=-0.0430, tz1=-0.1162, tz2=-0.0184,
                txp=-0.0062, txp1=-0.0030, txp2=0.0030, tzp=-0.5909, tzp1=0.0283, tzp2=0.0072,
                txz1=0.2253, txz3=0.0221, txzp1=-0.0309),
}

# Wang, Wang, Zhang, Jiang [arXiv:2604.02191], Table 2 (SLAO strained film)
WANG_2604_SLAO = dict(
    e0=0.9416 - 0.3072, tx1=-0.4732, tx2=0.0779, tx3=0.0, tz1=-0.0759, tz2=-0.0154,
    txp=0.0081, txp1=0.0, txp2=0.0, tzp=-0.5868, tzp1=0.0, tzp2=0.0,
    txz1=0.2022, txz3=0.0, txzp1=-0.0263,
)

# Bonding-antibonding unitary transform A_BA: [x+, z+, x-, z-] = A_BA [x_t, z_t, x_b, z_b]
A_BA = np.array([[1, 0, 1, 0], [0, 1, 0, 1], [1, 0, -1, 0], [0, 1, 0, -1]], dtype=np.float64) / np.sqrt(2.0)
A2_BA = np.kron(A_BA, A_BA)

# Exact intra-layer (V=0) 8-channel index set and C4v mirror sign tables
_IDX8 = [0, 1, 4, 5, 10, 11, 14, 15]
_S4 = np.array([-1.0, 1.0, -1.0, 1.0], dtype=np.float64)
_S4_MAT = _S4[:, None] * _S4[None, :]
_S6 = np.array([1.0, 1.0, 1.0, 1.0, -1.0, -1.0], dtype=np.float64)
_S8 = np.array([1.0, -1.0, -1.0, 1.0, 1.0, -1.0, -1.0, 1.0], dtype=np.float64)
_S8_MAT = _S8[:, None] * _S8[None, :]
_SA = np.array([1.0, -1.0, -1.0, 1.0], dtype=np.float64)
_SA_MAT = _SA[:, None] * _SA[None, :]
_SE = np.array([1.0, -1.0, 1.0], dtype=np.float64)
_SE_MAT = _SE[:, None] * _SE[None, :]


def interp_ryee_params(strain):
    keys = sorted(RYEE_TABLE.keys())
    if strain <= keys[0]:
        return dict(RYEE_TABLE[keys[0]])
    if strain >= keys[-1]:
        return dict(RYEE_TABLE[keys[-1]])
    for k1, k2 in zip(keys[:-1], keys[1:]):
        if k1 <= strain <= k2:
            w = (strain - k1) / (k2 - k1)
            return {k: (1.0 - w) * RYEE_TABLE[k1][k] + w * RYEE_TABLE[k2][k] for k in RYEE_TABLE[k1]}
    raise ValueError(strain)


def build_H_3d(p, kx, ky, kz, Wz=0.0, model="inter", delta_ez=0.0,
               bct_sz24=0.0, bct_sz22=0.0, bct_eta=1.0):
    cx, cy = np.cos(kx), np.cos(ky)
    c2x, c2y = np.cos(2.0 * kx), np.cos(2.0 * ky)
    cz = np.cos(kz)

    h11 = 0.5 * p["e0"] + 2.0 * p["tx1"] * (cx + cy) + 4.0 * p["tx2"] * cx * cy + 2.0 * p["tx3"] * (c2x + c2y)
    h22 = -0.5 * p["e0"] + delta_ez + 2.0 * p["tz1"] * (cx + cy) + 4.0 * p["tz2"] * cx * cy
    h12 = 2.0 * p["txz1"] * (cx - cy) + 2.0 * p["txz3"] * (c2x - c2y)
    h13 = p["txp"] + 2.0 * p["txp1"] * (cx + cy) + 4.0 * p["txp2"] * cx * cy
    h14 = 2.0 * p["txzp1"] * (cx - cy)
    h24 = (p["tzp"] + 2.0 * p["tzp1"] * (cx + cy) + 4.0 * p["tzp2"] * cx * cy).astype(np.complex128)

    if model == "diag":
        if Wz != 0.0:
            h22 = h22 + 0.5 * Wz * cz
    elif model == "inter":
        if Wz != 0.0:
            h24 = h24 + (0.5 * Wz) * np.exp(1j * kz)
    elif model == "bct":
        # 2*pi-periodic 1st-BZ [-pi, pi]^2 BCT form factor: cos(kx_bz/2)*cos(ky_bz/2) = |cos(kx/2)*cos(ky/2)|
        fxy = (1.0 - bct_eta) * np.abs(np.cos(0.5 * kx) * np.cos(0.5 * ky)) + bct_eta
        h22 = h22 + 8.0 * bct_sz22 * cz * fxy
        h24 = h24 + 4.0 * bct_sz24 * np.exp(-1j * kz) * fxy
    else:
        raise ValueError(f"Unknown model: {model}")

    H = np.zeros(kx.shape + (4, 4), dtype=np.complex128)
    H[..., 0, 0] = h11; H[..., 2, 2] = h11
    H[..., 1, 1] = h22; H[..., 3, 3] = h22
    H[..., 0, 1] = h12; H[..., 1, 0] = h12; H[..., 2, 3] = h12; H[..., 3, 2] = h12
    H[..., 0, 2] = h13; H[..., 2, 0] = h13
    H[..., 0, 3] = h14; H[..., 3, 0] = h14; H[..., 1, 2] = h14; H[..., 2, 1] = h14
    H[..., 1, 3] = h24; H[..., 3, 1] = np.conj(h24)
    return H


def find_mu(evals, n_target, T):
    def occ(mu):
        x = np.clip((evals - mu) / T, -500.0, 500.0)
        return 2.0 * np.mean(np.sum(1.0 / (np.exp(x) + 1.0), axis=-1))
    return brentq(lambda mu: occ(mu) - n_target, evals.min() - 1.0, evals.max() + 1.0, xtol=1e-12)


def find_mu_weighted(evals_half, kz_wts, n_target, T):
    w_norm = kz_wts / np.sum(kz_wts)
    def occ(mu):
        x = np.clip((evals_half - mu) / T, -500.0, 500.0)
        s = np.sum(1.0 / (np.exp(x) + 1.0), axis=-1)
        return 2.0 * float(np.tensordot(np.mean(s, axis=(0, 1)), w_norm, axes=1))
    return brentq(lambda mu: occ(mu) - n_target, evals_half.min() - 1.0, evals_half.max() + 1.0, xtol=1e-12)


def build_vertices(U, J, V=0.0):
    Up = U - 2.0 * J
    Gsp = np.zeros((4, 4, 4, 4), dtype=np.float64)
    Gch = np.zeros((4, 4, 4, 4), dtype=np.float64)
    for (a, b) in [(0, 1), (2, 3)]:
        Gsp[a, a, a, a] = U; Gch[a, a, a, a] = U
        Gsp[b, b, b, b] = U; Gch[b, b, b, b] = U
        for (i, j) in [(a, b), (b, a)]:
            Gsp[i, j, i, j] = Up
            Gch[i, j, i, j] = -Up + 2.0 * J
            Gsp[i, i, j, j] = J
            Gch[i, i, j, j] = 2.0 * Up - J
            Gsp[i, j, j, i] = J
            Gch[i, j, j, i] = J
    if V != 0.0:
        for i in (0, 1):
            for j in (2, 3):
                for (a, b) in [(i, j), (j, i)]:
                    Gsp[a, b, a, b] = V
                    Gch[a, b, a, b] = -V
                    Gch[a, a, b, b] = 2.0 * V
    return Gsp.reshape(16, 16), Gch.reshape(16, 16)


def make_tau_quad_half(beta, n_panel=8):
    if beta / 2.0 > 35.0:
        edges_half = [0.0, 1.0, 6.0, 24.0, beta / 2.0] if n_panel <= 8 else [0.0, 0.5, 2.5, 12.0, 35.0, beta / 2.0]
    elif beta / 2.0 > 12.0:
        edges_half = [0.0, 0.5, 2.5, 12.0, beta / 2.0]
    else:
        edges_half = [0.0, 0.05 * beta, 0.18 * beta, 0.5 * beta]
    x, w = leggauss(n_panel)
    taus, wts = [], []
    for a, b in zip(edges_half[:-1], edges_half[1:]):
        taus.append(0.5 * (b - a) * x + 0.5 * (b + a))
        wts.append(0.5 * (b - a) * w)
    return np.concatenate(taus), np.concatenate(wts)


def make_tau_quad(beta, n_panel=12):
    th, wh = make_tau_quad_half(beta, n_panel=n_panel)
    return np.concatenate([th, beta - th[::-1]]), np.concatenate([wh, wh[::-1]])


def compute_chi0_3d_full(xi, evecs, T, M_b=1, n_panel=10):
    """Full complex Matsubara-frequency 3D susceptibility (used for dynamic Eliashberg & Suite 1 check)."""
    beta = 1.0 / T
    Nx, Ny, Nz, _ = xi.shape
    taus, wts = make_tau_quad(beta, n_panel=n_panel)
    Ntau = len(taus)

    pos = xi >= 0
    xi_p = np.where(pos, xi, 0.0)
    xi_m = np.where(pos, 0.0, xi)
    val_p = -np.exp(-taus[:, None, None, None, None] * xi_p[None]) / (1.0 + np.exp(-beta * xi_p[None]))
    val_m = -np.exp((beta - taus)[:, None, None, None, None] * xi_m[None]) / (1.0 + np.exp(beta * xi_m[None]))
    gb_t = np.where(pos[None], val_p, val_m)

    G_kt = np.einsum("xyzib,txyzb,xyzjb->txyzij", evecs, gb_t, evecs.conj(), optimize=True)
    G_rt = np.fft.ifftn(G_kt, axes=(1, 2, 3))
    ix, iy, iz = (-np.arange(Nx)) % Nx, (-np.arange(Ny)) % Ny, (-np.arange(Nz)) % Nz
    G_mrt = G_rt[::-1][:, ix][:, :, iy][:, :, :, iz]

    m_arr = np.arange(M_b)
    P_mt = wts[None, :] * np.exp(1j * 2.0 * np.pi * m_arr[:, None] * (taus[None, :] / beta))

    Nr = Nx * Ny * Nz
    Gr = G_rt.reshape(Ntau, Nr, 4, 4)
    Gmr = G_mrt.reshape(Ntau, Nr, 4, 4)
    chi0_q = np.zeros((M_b, Nx, Ny, Nz, 16, 16), dtype=np.complex128)
    for l1 in range(4):
        for l3 in range(4):
            A = Gr[:, :, l1, l3][:, :, None, None] * Gmr
            C = (P_mt @ A.reshape(Ntau, Nr * 16)).reshape(M_b, Nx, Ny, Nz, 4, 4)
            Cq = np.fft.fftn(C, axes=(1, 2, 3))
            for l2 in range(4):
                for l4 in range(4):
                    chi0_q[:, :, :, :, 4 * l1 + l2, 4 * l3 + l4] = Cq[:, :, :, :, l4, l2]
    return chi0_q


def compute_chi0_3d_static_fast(xi_half, evecs_half, Nx, Ny, Nz, T, n_panel=8, tau_chunk=8):
    """
    Exact static chi0(q, iv=0) on half-kz grid (Nx, Ny, Nz//2+1, 16, 16), exploiting:
      (1) Time-reversal H(-k) = H^*(k) => G(r, tau) purely real (real FFTs).
      (2) Layer-swap P H(k) P = H^*(k) + Hermiticity => 6 independent G entries (00,11,02,13,01,03).
      (3) tau <-> beta-tau quadrature symmetry and chunked BLAS batched matmul.
    """
    beta = 1.0 / T
    th, wh = make_tau_quad_half(beta, n_panel=n_panel)
    Ht = len(th)

    Nzh = Nz // 2 + 1
    Nr = Nx * Ny * Nz
    Nk_half = Nx * Ny * Nzh

    pairs = [(0, 0), (1, 1), (0, 2), (1, 3), (0, 1), (0, 3)]
    P6 = np.empty((4, Nk_half, 6), dtype=np.complex128)
    U_flat = evecs_half.reshape(Nk_half, 4, 4)
    Uc_flat = U_flat.conj()
    for c, (i, j) in enumerate(pairs):
        for b in range(4):
            P6[b, :, c] = U_flat[:, i, b] * Uc_flat[:, j, b]
    del U_flat, Uc_flat

    xi_flat = xi_half.reshape(Nk_half, 4)
    pos = xi_flat >= 0.0
    xi_p = np.where(pos, xi_flat, 0.0)
    xi_m = np.where(pos, 0.0, xi_flat)
    denom_p = 1.0 / (1.0 + np.exp(-beta * xi_p))
    denom_m = 1.0 / (1.0 + np.exp(beta * xi_m))

    ix = (-np.arange(Nx)) % Nx
    iy = (-np.arange(Ny)) % Ny
    iz = (-np.arange(Nz)) % Nz
    rx, ry, rz = np.meshgrid(ix, iy, iz, indexing="ij")
    idx_mr = (rx * (Ny * Nz) + ry * Nz + rz).ravel()
    del rx, ry, rz

    def expand_16(c6):
        c6m = c6[:, idx_mr, :]
        G = np.empty((c6.shape[0], Nr, 16), dtype=np.float64)
        G[:, :, 0]  = c6[:, :, 0];  G[:, :, 1]  = c6[:, :, 4];  G[:, :, 2]  = c6[:, :, 2];  G[:, :, 3]  = c6[:, :, 5]
        G[:, :, 4]  = c6m[:, :, 4]; G[:, :, 5]  = c6[:, :, 1];  G[:, :, 6]  = c6[:, :, 5];  G[:, :, 7]  = c6[:, :, 3]
        G[:, :, 8]  = c6m[:, :, 2]; G[:, :, 9]  = c6m[:, :, 5]; G[:, :, 10] = c6[:, :, 0];  G[:, :, 11] = c6m[:, :, 4]
        G[:, :, 12] = c6m[:, :, 5]; G[:, :, 13] = c6m[:, :, 3]; G[:, :, 14] = c6[:, :, 4];  G[:, :, 15] = c6[:, :, 1]
        return G

    C_r = np.zeros((Nr, 16, 16), dtype=np.float64)
    for t0 in range(0, Ht, tau_chunk):
        t1 = min(Ht, t0 + tau_chunk)
        tc, wc = th[t0:t1], wh[t0:t1]
        nc = t1 - t0

        gp1 = -np.exp(-tc[:, None, None] * xi_p[None]) * denom_p[None]
        gm1 = -np.exp((beta - tc)[:, None, None] * xi_m[None]) * denom_m[None]
        gb1 = np.where(pos[None], gp1, gm1)

        t2 = beta - tc
        gp2 = -np.exp(-t2[:, None, None] * xi_p[None]) * denom_p[None]
        gm2 = -np.exp((beta - t2)[:, None, None] * xi_m[None]) * denom_m[None]
        gb2 = np.where(pos[None], gp2, gm2)

        G_kt1 = np.zeros((nc, Nk_half, 6), dtype=np.complex128)
        G_kt2 = np.zeros((nc, Nk_half, 6), dtype=np.complex128)
        for b in range(4):
            G_kt1 += gb1[:, :, b, None] * P6[b][None]
            G_kt2 += gb2[:, :, b, None] * P6[b][None]

        c6_1 = irfftn(G_kt1.reshape(nc, Nx, Ny, Nzh, 6), s=(Nx, Ny, Nz), axes=(1, 2, 3), workers=1).reshape(nc, Nr, 6)
        c6_2 = irfftn(G_kt2.reshape(nc, Nx, Ny, Nzh, 6), s=(Nx, Ny, Nz), axes=(1, 2, 3), workers=1).reshape(nc, Nr, 6)
        del G_kt1, G_kt2

        G_r1 = expand_16(c6_1)
        G_r2 = expand_16(c6_2)
        del c6_1, c6_2

        G_mr1 = G_r1[:, idx_mr, :]
        G_mr2 = G_r2[:, idx_mr, :]

        wG1 = np.transpose(G_r1 * wc[:, None, None], (1, 2, 0))
        wG2 = np.transpose(G_r2 * wc[:, None, None], (1, 2, 0))
        C_r += wG1 @ np.transpose(G_mr2, (1, 0, 2))
        C_r += wG2 @ np.transpose(G_mr1, (1, 0, 2))
        del G_r1, G_r2, G_mr1, G_mr2, wG1, wG2

    del P6
    C_r_perm = np.ascontiguousarray(
        np.transpose(C_r.reshape(Nx, Ny, Nz, 4, 4, 4, 4), (0, 1, 2, 3, 6, 4, 5)).reshape(Nx, Ny, Nz, 16, 16)
    )
    del C_r
    chi0_half = rfftn(C_r_perm, axes=(0, 1, 2), workers=1)
    del C_r_perm
    return chi0_half


def project_3d_k_half(D_half, Nz, sector="A1g"):
    D = 0.5 * (D_half + np.swapaxes(D_half, -1, -2))
    S = np.array([-1.0, 1.0, -1.0, 1.0])
    D_mir = np.transpose(D, (1, 0, 2, 3, 4)) * (S[None, None, None, :, None] * S[None, None, None, None, :])
    D = 0.5 * (D + (1.0 if sector == "A1g" else -1.0) * D_mir)
    Nx, Ny = D.shape[:2]
    ix = (-np.arange(Nx)) % Nx
    iy = (-np.arange(Ny)) % Ny
    D = 0.5 * (D + D[ix])
    D = 0.5 * (D + D[:, iy])
    P = [2, 3, 0, 1]
    D = 0.5 * (D + D.conj()[..., P, :][..., :, P])
    D[:, :, 0] = D[:, :, 0].real
    if Nz % 2 == 0:
        D[:, :, Nz // 2] = D[:, :, Nz // 2].real
    return D


def project_3d_wk(D, sector="A1g"):
    D = 0.5 * (D + np.swapaxes(D, -1, -2))
    S = np.array([-1.0, 1.0, -1.0, 1.0])
    D_mir = np.transpose(D, (0, 2, 1, 3, 4, 5)) * (S[None, None, None, None, :, None] * S[None, None, None, None, None, :])
    D = 0.5 * (D + (1.0 if sector == "A1g" else -1.0) * D_mir)
    Nx, Ny, Nz = D.shape[1], D.shape[2], D.shape[3]
    ix, iy, iz = (-np.arange(Nx)) % Nx, (-np.arange(Ny)) % Ny, (-np.arange(Nz)) % Nz
    D = 0.5 * (D + D[:, ix])
    D = 0.5 * (D + D[:, :, iy])
    P = [2, 3, 0, 1]
    return 0.5 * (D + D[:, :, :, iz][:, :, :, :, P][:, :, :, :, :, P])


# ==============================================================================
# 2. 3D Matrix-RPA Solvers (Converged Static-Vertex & Full Dynamic Eliashberg)
# ==============================================================================
def _solve_rpa_3d_static_wedge(p, Wz=0.0, model="inter", delta_ez=0.0,
                               bct_sz24=0.0, bct_sz22=0.0, bct_eta=1.0,
                               U=0.96, J=0.16, T=1.0 / 140.0,
                               Nx=48, Nz=16, n_target=3.0, Z_x=1.0, Z_z=1.0,
                               n_panel=8, compute_B1g=True):
    """
    Exact 1/8-BZ C4v-wedge + 8x8 intra-layer (V=0) + layer-swap-reduced static 3D matrix-RPA solver.
    Mathematically identical (to machine precision ~1e-13 in chi0/vertices and Arnoldi tol in eigs)
    to the full 16x16 BZ solver for V=0.
    """
    Ny = Nx
    Nzh = Nz // 2 + 1
    hN = Nx // 2 + 1
    kxs = np.linspace(0, 2.0 * np.pi, Nx, endpoint=False)
    kzs_h = np.linspace(0, 2.0 * np.pi, Nz, endpoint=False)[:Nzh]

    kz_wts = np.full(Nzh, 2.0, dtype=np.float64)
    kz_wts[0] = 1.0
    if Nz % 2 == 0:
        kz_wts[-1] = 1.0
    w_norm = kz_wts / Nz

    wi, wj = np.triu_indices(hN)
    Nw = len(wi)
    mx = np.where((wi == 0) | ((Nx % 2 == 0) & (wi == Nx // 2)), 1.0, 2.0)
    my = np.where((wj == 0) | ((Nx % 2 == 0) & (wj == Nx // 2)), 1.0, 2.0)
    w_xy_norm = (mx * my * np.where(wi == wj, 1.0, 2.0)) / (Nx * Ny)
    w_2d = w_xy_norm[:, None] * w_norm[None, :]

    kx_w = np.broadcast_to(kxs[wi][:, None], (Nw, Nzh))
    ky_w = np.broadcast_to(kxs[wj][:, None], (Nw, Nzh))
    kz_w = np.broadcast_to(kzs_h[None, :], (Nw, Nzh))

    H_w = build_H_3d(p, kx_w, ky_w, kz_w, Wz=Wz, model=model, delta_ez=delta_ez,
                     bct_sz24=bct_sz24, bct_sz22=bct_sz22, bct_eta=bct_eta)
    if Z_x != 1.0 or Z_z != 1.0:
        sz = np.sqrt(np.array([Z_x, Z_z, Z_x, Z_z]))
        H_w = H_w * (sz[None, None, :, None] * sz[None, None, None, :])
    evals_w, evecs_w = np.linalg.eigh(H_w)
    del H_w

    def occ_w(mu_val):
        x = np.clip((evals_w - mu_val) / T, -500.0, 500.0)
        return 2.0 * float(np.sum(w_2d * np.sum(1.0 / (np.exp(x) + 1.0), axis=-1)))

    mu = brentq(lambda m: occ_w(m) - n_target, evals_w.min() - 1.0, evals_w.max() + 1.0, xtol=1e-12)
    xi_w = evals_w - mu

    kzf = np.linspace(0, 2.0 * np.pi, 256, endpoint=False)
    HM = build_H_3d(p, np.full_like(kzf, np.pi), np.full_like(kzf, np.pi), kzf,
                    Wz=Wz, model=model, delta_ez=delta_ez,
                    bct_sz24=bct_sz24, bct_sz22=bct_sz22, bct_eta=bct_eta)
    if Z_x != 1.0 or Z_z != 1.0:
        sz = np.sqrt(np.array([Z_x, Z_z, Z_x, Z_z]))
        HM = HM * (sz[None, :, None] * sz[None, None, :])
    eM_kz = np.linalg.eigvalsh(HM)[:, 0] - mu
    Eg_max, Eg_min = float(np.max(eM_kz)), float(np.min(eM_kz))
    Eg_mid = 0.5 * (Eg_max + Eg_min)
    Wz_eff = Eg_max - Eg_min
    f_kz = float(np.mean(eM_kz > 0.0))
    zeta = Eg_mid / (0.5 * Wz_eff) if Wz_eff > 1e-9 else (1e3 if Eg_mid > 0 else -1e3)

    df_w = (1.0 / (4.0 * T)) / np.cosh(np.clip(xi_w / (2.0 * T), -250.0, 250.0)) ** 2
    dos_gamma = float(np.sum(w_2d * df_w[..., 0]))
    del df_w

    # Exact 8x8 static chi0 on 1/8 wedge via 6-component real FFT + layer-swap + C4v real-space wedge
    beta = 1.0 / T
    th, wh = make_tau_quad_half(beta, n_panel=n_panel)
    Ht = len(th)
    Nk_w = Nw * Nzh
    pairs = [(0, 0), (1, 1), (0, 2), (1, 3), (0, 1), (0, 3)]
    U_wf = evecs_w.reshape(Nk_w, 4, 4)
    Uc_wf = U_wf.conj()
    P6_w = np.empty((Nk_w, 4, 6), dtype=np.complex128)
    for c, (i, j) in enumerate(pairs):
        P6_w[:, :, c] = U_wf[:, i, :] * Uc_wf[:, j, :]
    P6_wf = P6_w.view(np.float64)
    del U_wf, Uc_wf

    xi_wf = xi_w.reshape(Nk_w, 4)
    pos = xi_wf >= 0.0
    xi_p = np.where(pos, xi_wf, 0.0)
    xi_m = np.where(pos, 0.0, xi_wf)
    denom_p = 1.0 / (1.0 + np.exp(-beta * xi_p))
    denom_m = 1.0 / (1.0 + np.exp(beta * xi_m))

    ix_map = np.minimum(np.arange(Nx), (-np.arange(Nx)) % Nx)
    iz_neg = (-np.arange(Nz)) % Nz
    Nr_w = Nw * Nz
    C00_w = np.zeros((Nr_w, 4, 4), dtype=np.float64)
    C01_w = np.zeros((Nr_w, 3, 3), dtype=np.float64)

    tau_chunk = 8
    G_q = np.empty((2 * tau_chunk, hN, hN, Nzh, 6), dtype=np.complex128)
    for t0i in range(0, Ht, tau_chunk):
        t1i = min(Ht, t0i + tau_chunk)
        tc, wc = th[t0i:t1i], wh[t0i:t1i]
        nc = t1i - t0i
        t_both = np.concatenate([tc, beta - tc])
        gp = -np.exp(-t_both[:, None, None] * xi_p[None]) * denom_p[None]
        gm = -np.exp((beta - t_both)[:, None, None] * xi_m[None]) * denom_m[None]
        gb = np.where(pos[None], gp, gm)

        G_wt = (np.transpose(gb, (1, 0, 2)) @ P6_wf).view(np.complex128)
        G_wt = np.transpose(G_wt, (1, 0, 2)).reshape(2 * nc, Nw, Nzh, 6)
        gq = G_q[:2 * nc]
        gq[:, wi, wj] = G_wt
        gq[:, wj, wi] = G_wt * _S6[None, None, None, :]
        c6 = irfftn(gq[:, ix_map][:, :, ix_map], s=(Nx, Ny, Nz), axes=(1, 2, 3), workers=1)
        c6_w = c6[:, wi, wj].reshape(2, nc, Nw, Nz, 6)
        c6_1, c6_2 = c6_w[0], c6_w[1]

        c4_1m = c6_1[:, :, iz_neg, 4]; c4_2m = c6_2[:, :, iz_neg, 4]
        c0_1m = c6_1[:, :, iz_neg, 0]; c0_2m = c6_2[:, :, iz_neg, 0]
        c1_1m = c6_1[:, :, iz_neg, 1]; c1_2m = c6_2[:, :, iz_neg, 1]
        A1 = np.stack([c6_1[..., 0], c6_1[..., 4], c4_1m, c6_1[..., 1]], axis=-1).reshape(nc, Nr_w, 4)
        A2 = np.stack([c6_2[..., 0], c6_2[..., 4], c4_2m, c6_2[..., 1]], axis=-1).reshape(nc, Nr_w, 4)
        B1 = np.stack([c0_1m, c4_1m, c6_1[..., 4], c1_1m], axis=-1).reshape(nc, Nr_w, 4)
        B2 = np.stack([c0_2m, c4_2m, c6_2[..., 4], c1_2m], axis=-1).reshape(nc, Nr_w, 4)
        wA1 = np.transpose(A1 * wc[:, None, None], (1, 2, 0))
        wA2 = np.transpose(A2 * wc[:, None, None], (1, 2, 0))
        C00_w += wA1 @ np.transpose(B2, (1, 0, 2)) + wA2 @ np.transpose(B1, (1, 0, 2))

        E1 = c6_1[..., [2, 5, 3]].reshape(nc, Nr_w, 3)
        E2 = c6_2[..., [2, 5, 3]].reshape(nc, Nr_w, 3)
        wE1 = np.transpose(E1 * wc[:, None, None], (1, 2, 0))
        wE2 = np.transpose(E2 * wc[:, None, None], (1, 2, 0))
        C01_w += wE1 @ np.transpose(E2, (1, 0, 2)) + wE2 @ np.transpose(E1, (1, 0, 2))
    del G_q, P6_w, P6_wf

    C00_wq = np.empty((hN, hN, Nz, 4, 4), dtype=np.float64)
    C00_wr = C00_w.reshape(Nw, Nz, 4, 4)
    C00_wq[wi, wj] = C00_wr
    C00_wq[wj, wi] = C00_wr * _SA_MAT[None, None]
    C00_full = C00_wq[ix_map][:, ix_map]
    del C00_w, C00_wq, C00_wr

    C01_wq = np.empty((hN, hN, Nz, 3, 3), dtype=np.float64)
    C01_wr = C01_w.reshape(Nw, Nz, 3, 3)
    C01_wq[wi, wj] = C01_wr
    C01_wq[wj, wi] = C01_wr * _SE_MAT[None, None]
    idx4 = [0, 1, 1, 2]
    C01_full = C01_wq[ix_map][:, ix_map][..., idx4, :][..., :, idx4]
    del C01_w, C01_wq, C01_wr

    C00_p = np.ascontiguousarray(np.transpose(C00_full.reshape(Nx, Ny, Nz, 2, 2, 2, 2), (0, 1, 2, 3, 6, 4, 5)).reshape(Nx, Ny, Nz, 4, 4))
    C01_p = np.ascontiguousarray(np.transpose(C01_full.reshape(Nx, Ny, Nz, 2, 2, 2, 2), (0, 1, 2, 3, 6, 4, 5)).reshape(Nx, Ny, Nz, 4, 4))
    del C00_full, C01_full
    blk00 = rfftn(C00_p, axes=(0, 1, 2), workers=1)
    blk01 = rfftn(C01_p, axes=(0, 1, 2), workers=1)
    del C00_p, C01_p

    c_w = np.empty((Nw, Nzh, 8, 8), dtype=np.complex128)
    b00_w = blk00[wi, wj]
    b01_w = blk01[wi, wj]
    c_w[..., :4, :4] = b00_w
    c_w[..., :4, 4:] = b01_w
    c_w[..., 4:, :4] = b01_w.conj()
    c_w[..., 4:, 4:] = b00_w.conj()
    del blk00, blk01, b00_w, b01_w

    Gsp, Gch = build_vertices(U, J, 0.0)
    Gsp8 = np.ascontiguousarray(Gsp[np.ix_(_IDX8, _IDX8)])
    Gch8 = np.ascontiguousarray(Gch[np.ix_(_IDX8, _IDX8)])
    I8 = np.eye(8, dtype=np.complex128)
    stoner = max(0.0, float(np.max(np.linalg.eigvals(c_w @ Gsp8).real)))
    if stoner >= 0.999:
        return dict(Eg_min=Eg_min, Eg_mid=Eg_mid, Eg_max=Eg_max, Wz_eff=Wz_eff,
                    zeta=zeta, f_kz=f_kz, dos_gamma=dos_gamma, stoner=stoner,
                    lam_A1g=np.nan, lam_B1g=np.nan, lam_bcs=np.nan,
                    Vpb=np.nan, Vpf=np.nan, chip_zp=np.nan)

    chi_sp_w = np.linalg.solve(I8 - c_w @ Gsp8, c_w)
    chi_ch_w = np.linalg.solve(I8 + c_w @ Gch8, c_w)
    del c_w
    V_w = (1.5 * Gsp8 + 0.5 * Gch8)[None, None] \
          + 3.0 * (Gsp8 @ chi_sp_w @ Gsp8) \
          - 1.0 * (Gch8 @ chi_ch_w @ Gch8)
    del chi_sp_w, chi_ch_w

    # Exact full-BZ mean of Vmat from 1/8 wedge before BA basis rotation
    V8_mean = np.tensordot(w_2d, V_w.real, axes=([0, 1], [0, 1])) * (0.5 * (1.0 + _S8_MAT))
    Vmat_mean = np.zeros((16, 16), dtype=np.float64)
    Vmat_mean[np.ix_(_IDX8, _IDX8)] = V8_mean
    Gam_ba_mean = (A2_BA @ Vmat_mean @ A2_BA.T).reshape(4, 4, 4, 4)
    Vpb_zp = float(Gam_ba_mean[1, 1, 1, 1])
    Vpb_zm = float(Gam_ba_mean[3, 3, 3, 3])
    Vpf_pm = float(Gam_ba_mean[1, 3, 3, 1])
    Vpf_mp = float(Gam_ba_mean[3, 1, 1, 3])
    del V8_mean, Vmat_mean, Gam_ba_mean

    f_w = 1.0 / (np.exp(np.clip(xi_w / T, -500.0, 500.0)) + 1.0)
    sum_xi = xi_w[..., :, None] + xi_w[..., None, :]
    num = 1.0 - f_w[..., :, None] - f_w[..., None, :]
    lim = (1.0 / T) * f_w[..., :, None] * (1.0 - f_w[..., :, None])
    K_band_w = np.where(np.abs(sum_xi) < 1e-8, lim,
                        np.divide(num, sum_xi, out=np.zeros_like(num), where=np.abs(sum_xi) >= 1e-8))

    evecs_ba_w = A_BA @ evecs_w
    w_zp = np.abs(evecs_ba_w[:, :, 1, :]) ** 2
    w_zm = np.abs(evecs_ba_w[:, :, 3, :]) ** 2
    K_diag = np.diagonal(K_band_w, axis1=-2, axis2=-1)
    chip_zp = float(0.5 * np.sum(w_2d * np.sum(K_diag * w_zp ** 2, axis=-1)))
    chip_zm = float(0.5 * np.sum(w_2d * np.sum(K_diag * w_zm ** 2, axis=-1)))
    l_pb_p, l_pb_m = Vpb_zp * chip_zp, Vpb_zm * chip_zm
    l_pf_pm, l_pf_mp = Vpf_pm * chip_zm, Vpf_mp * chip_zp
    disc = (l_pb_p + l_pb_m) ** 2 + 4.0 * (l_pf_pm * l_pf_mp - l_pb_p * l_pb_m)
    lam_bcs = float(0.5 * (-(l_pb_p + l_pb_m) + np.sqrt(max(0.0, disc))))
    del evecs_ba_w, w_zp, w_zm, K_diag, f_w, sum_xi, num, lim

    # Only irfftn top 2 blocks (00 and 01 -> 32 real channels instead of 256)
    V00_q = np.empty((hN, hN, Nzh, 4, 4), dtype=np.complex128)
    V01_q = np.empty((hN, hN, Nzh, 4, 4), dtype=np.complex128)
    V00_q[wi, wj] = V_w[..., :4, :4]; V00_q[wj, wi] = V_w[..., :4, :4] * _S8_MAT[:4, :4][None, None]
    V01_q[wi, wj] = V_w[..., :4, 4:]; V01_q[wj, wi] = V_w[..., :4, 4:] * _S8_MAT[:4, 4:][None, None]
    del V_w
    V00_r = irfftn(V00_q[ix_map][:, ix_map], s=(Nx, Ny, Nz), axes=(0, 1, 2), workers=1)
    V01_r = irfftn(V01_q[ix_map][:, ix_map], s=(Nx, Ny, Nz), axes=(0, 1, 2), workers=1)
    del V00_q, V01_q
    Ntot = Nx * Ny * Nz
    Gam00_mat = np.ascontiguousarray(np.transpose(V00_r.reshape(Ntot, 2, 2, 2, 2), (0, 1, 4, 2, 3)).reshape(Ntot, 4, 4))
    Gam01_mat = np.ascontiguousarray(np.transpose(V01_r.reshape(Ntot, 2, 2, 2, 2), (0, 1, 4, 2, 3)).reshape(Ntot, 4, 4))
    del V00_r, V01_r

    evecs_dag_w = np.swapaxes(evecs_w.conj(), -1, -2).copy()
    P_col = [2, 3, 0, 1]
    diag_mask_w = (wi == wj)
    S_top = _S4[:2, None] * _S4[None, :]
    dim_w = Nw * Nzh * 8
    F_q_buf = np.empty((hN, hN, Nzh, 2, 4), dtype=np.complex128)

    def solve_sec_w(sector):
        sig = 1.0 if sector == "A1g" else -1.0
        diag_keep = (sig * _S4_MAT) > 0.0
        sig_Stop = sig * S_top

        def proj_w(v_top):
            D = np.empty((Nw, Nzh, 4, 4), dtype=np.complex128)
            D[..., :2, :] = v_top
            D[..., 2:, :] = v_top.conj()[..., :, P_col]
            D = 0.5 * (D + np.swapaxes(D, -1, -2))
            D[diag_mask_w] *= diag_keep
            D[:, 0] = D[:, 0].real
            if Nz % 2 == 0:
                D[:, Nz // 2] = D[:, Nz // 2].real
            return D

        def mv(v):
            D = proj_w(v.reshape(Nw, Nzh, 2, 4))
            F_w = evecs_w @ (K_band_w * (evecs_dag_w @ D @ evecs_w)) @ evecs_dag_w
            F_top_w = F_w[..., :2, :]
            F_q_buf[wi, wj] = F_top_w
            F_q_buf[wj, wi] = F_top_w * sig_Stop[None, None]
            F_top_r = irfftn(F_q_buf[ix_map][:, ix_map], s=(Nx, Ny, Nz), axes=(0, 1, 2), workers=1)
            F00_r = np.ascontiguousarray(F_top_r[..., :2]).reshape(Ntot, 4, 1)
            F01_r = np.ascontiguousarray(F_top_r[..., 2:]).reshape(Ntot, 4, 1)
            R_top_r = np.empty((Ntot, 2, 4), dtype=np.float64)
            R_top_r[:, :, :2] = (Gam00_mat @ F00_r).reshape(Ntot, 2, 2)
            R_top_r[:, :, 2:] = (Gam01_mat @ F01_r).reshape(Ntot, 2, 2)
            R_top_full = (-0.5) * rfftn(R_top_r.reshape(Nx, Ny, Nz, 2, 4), axes=(0, 1, 2), workers=1)
            return proj_w(R_top_full[wi, wj])[..., :2, :].reshape(dim_w)

        op = LinearOperator((dim_w, dim_w), matvec=mv, dtype=np.complex128)
        v0 = np.zeros((Nw, Nzh, 2, 4), dtype=np.complex128)
        if sector == "A1g":
            v0[..., 1, 3] = 1.0
        else:
            df_k = np.cos(kxs[wi]) - np.cos(kxs[wj])
            v0[..., 1, 1] = df_k[:, None]
        v0 = proj_w(v0)[..., :2, :].reshape(dim_w)
        vals, _ = eigs(op, k=1, which="LR", v0=v0, tol=1e-5, ncv=8, maxiter=80)
        return float(vals[0].real)

    lam_A1g = solve_sec_w("A1g")
    lam_B1g = solve_sec_w("B1g") if compute_B1g else np.nan
    del Gam00_mat, Gam01_mat, evecs_w, evecs_dag_w, K_band_w, F_q_buf
    return dict(Eg_min=Eg_min, Eg_mid=Eg_mid, Eg_max=Eg_max, Wz_eff=Wz_eff,
                zeta=zeta, f_kz=f_kz, dos_gamma=dos_gamma, stoner=stoner,
                lam_A1g=lam_A1g, lam_B1g=lam_B1g, lam_bcs=lam_bcs,
                Vpb=Vpb_zp, Vpf=Vpf_pm, chip_zp=chip_zp)


def solve_rpa_3d_static(p, Wz=0.0, model="inter", delta_ez=0.0,
                        bct_sz24=0.0, bct_sz22=0.0, bct_eta=1.0,
                        U=0.96, J=0.16, V=0.0, T=1.0 / 140.0,
                        Nx=48, Nz=16, n_target=3.0, Z_x=1.0, Z_z=1.0,
                        n_panel=8, compute_B1g=True, use_wedge=True):
    if use_wedge and V == 0.0:
        return _solve_rpa_3d_static_wedge(
            p, Wz=Wz, model=model, delta_ez=delta_ez,
            bct_sz24=bct_sz24, bct_sz22=bct_sz22, bct_eta=bct_eta,
            U=U, J=J, T=T, Nx=Nx, Nz=Nz, n_target=n_target, Z_x=Z_x, Z_z=Z_z,
            n_panel=n_panel, compute_B1g=compute_B1g,
        )
    Ny = Nx
    Nzh = Nz // 2 + 1
    kxs = np.linspace(0, 2.0 * np.pi, Nx, endpoint=False)
    kzs_h = np.linspace(0, 2.0 * np.pi, Nz, endpoint=False)[:Nzh]
    kx, ky, kz = np.meshgrid(kxs, kxs, kzs_h, indexing="ij")

    kz_wts = np.full(Nzh, 2.0, dtype=np.float64)
    kz_wts[0] = 1.0
    if Nz % 2 == 0:
        kz_wts[-1] = 1.0
    w_norm = kz_wts / Nz

    H = build_H_3d(p, kx, ky, kz, Wz=Wz, model=model, delta_ez=delta_ez,
                   bct_sz24=bct_sz24, bct_sz22=bct_sz22, bct_eta=bct_eta)
    if Z_x != 1.0 or Z_z != 1.0:
        sz = np.sqrt(np.array([Z_x, Z_z, Z_x, Z_z]))
        H = H * (sz[None, None, None, :, None] * sz[None, None, None, None, :])
    evals, evecs = np.linalg.eigh(H)
    del H
    mu = find_mu_weighted(evals, kz_wts, n_target, T)
    xi = evals - mu

    kzf = np.linspace(0, 2.0 * np.pi, 256, endpoint=False)
    HM = build_H_3d(p, np.full_like(kzf, np.pi), np.full_like(kzf, np.pi), kzf,
                    Wz=Wz, model=model, delta_ez=delta_ez,
                    bct_sz24=bct_sz24, bct_sz22=bct_sz22, bct_eta=bct_eta)
    if Z_x != 1.0 or Z_z != 1.0:
        sz = np.sqrt(np.array([Z_x, Z_z, Z_x, Z_z]))
        HM = HM * (sz[None, :, None] * sz[None, None, :])
    eM_kz = np.linalg.eigvalsh(HM)[:, 0] - mu
    Eg_max, Eg_min = float(np.max(eM_kz)), float(np.min(eM_kz))
    Eg_mid = 0.5 * (Eg_max + Eg_min)
    Wz_eff = Eg_max - Eg_min
    f_kz = float(np.mean(eM_kz > 0.0))
    zeta = Eg_mid / (0.5 * Wz_eff) if Wz_eff > 1e-9 else (1e3 if Eg_mid > 0 else -1e3)

    df = (1.0 / (4.0 * T)) / np.cosh(np.clip(xi / (2.0 * T), -250.0, 250.0)) ** 2
    dos_gamma = float(np.tensordot(np.mean(df[..., 0], axis=(0, 1)), w_norm, axes=1))
    del df

    chi0 = compute_chi0_3d_static_fast(xi, evecs, Nx, Ny, Nz, T, n_panel=n_panel)
    Gsp, Gch = build_vertices(U, J, V)
    I16 = np.eye(16, dtype=np.complex128)
    stoner = float(np.max(np.linalg.eigvals(chi0 @ Gsp).real))
    if stoner >= 0.999:
        return dict(Eg_min=Eg_min, Eg_mid=Eg_mid, Eg_max=Eg_max, Wz_eff=Wz_eff,
                    zeta=zeta, f_kz=f_kz, dos_gamma=dos_gamma, stoner=stoner,
                    lam_A1g=np.nan, lam_B1g=np.nan, lam_bcs=np.nan,
                    Vpb=np.nan, Vpf=np.nan, chip_zp=np.nan)

    chi_sp = np.linalg.solve(I16 - chi0 @ Gsp, chi0)
    chi_ch = np.linalg.solve(I16 + chi0 @ Gch, chi0)
    del chi0
    Vmat = (1.5 * Gsp + 0.5 * Gch)[None, None, None] \
           + 3.0 * (Gsp @ chi_sp @ Gsp) \
           - 1.0 * (Gch @ chi_ch @ Gch)
    del chi_sp, chi_ch
    Gam_s = Vmat.reshape(Nx, Ny, Nzh, 4, 4, 4, 4)

    # Linear BZ-average BEFORE rotating to BA basis (mathematically identical, >1000x faster)
    def wmean_kz(arr):
        return np.tensordot(np.mean(arr, axis=(0, 1)), w_norm, axes=(0, 0))
    Vmat_mean = wmean_kz(Vmat.real)
    Gam_ba_mean = (A2_BA @ Vmat_mean @ A2_BA.T).reshape(4, 4, 4, 4)
    Vpb_zp = float(Gam_ba_mean[1, 1, 1, 1])
    Vpb_zm = float(Gam_ba_mean[3, 3, 3, 3])
    Vpf_pm = float(Gam_ba_mean[1, 3, 3, 1])
    Vpf_mp = float(Gam_ba_mean[3, 1, 1, 3])
    del Vmat_mean, Gam_ba_mean

    f = 1.0 / (np.exp(np.clip(xi / T, -500.0, 500.0)) + 1.0)
    sum_xi = xi[..., :, None] + xi[..., None, :]
    num = 1.0 - f[..., :, None] - f[..., None, :]
    lim = (1.0 / T) * f[..., :, None] * (1.0 - f[..., :, None])
    K_band = np.where(np.abs(sum_xi) < 1e-8, lim,
                      np.divide(num, sum_xi, out=np.zeros_like(num), where=np.abs(sum_xi) >= 1e-8))

    evecs_ba = A_BA @ evecs
    w_zp = np.abs(evecs_ba[:, :, :, 1, :]) ** 2
    w_zm = np.abs(evecs_ba[:, :, :, 3, :]) ** 2
    K_diag = np.diagonal(K_band, axis1=-2, axis2=-1)
    chip_zp = float(0.5 * wmean_kz(np.sum(K_diag * w_zp ** 2, axis=-1)))
    chip_zm = float(0.5 * wmean_kz(np.sum(K_diag * w_zm ** 2, axis=-1)))
    l_pb_p, l_pb_m = Vpb_zp * chip_zp, Vpb_zm * chip_zm
    l_pf_pm, l_pf_mp = Vpf_pm * chip_zm, Vpf_mp * chip_zp
    disc = (l_pb_p + l_pb_m) ** 2 + 4.0 * (l_pf_pm * l_pf_mp - l_pb_p * l_pb_m)
    lam_bcs = float(0.5 * (-(l_pb_p + l_pb_m) + np.sqrt(max(0.0, disc))))
    del evecs_ba, w_zp, w_zm, K_diag, f, sum_xi, num, lim

    Ntot = Nx * Ny * Nz
    Gam_r = irfftn(Gam_s, s=(Nx, Ny, Nz), axes=(0, 1, 2), workers=1)
    del Gam_s, Vmat
    Gam_r_mat = np.ascontiguousarray(np.transpose(Gam_r, (0, 1, 2, 3, 6, 4, 5)).reshape(Ntot, 16, 16))
    del Gam_r
    dim = Nx * Ny * Nzh * 16
    evecs_dag = np.swapaxes(evecs.conj(), -1, -2).copy()

    def solve_sec(sector):
        def mv(v):
            D = project_3d_k_half(v.reshape(Nx, Ny, Nzh, 4, 4), Nz, sector=sector)
            D_band = evecs_dag @ D @ evecs
            F = evecs @ (K_band * D_band) @ evecs_dag
            F_r = irfftn(F, s=(Nx, Ny, Nz), axes=(0, 1, 2), workers=1).reshape(Ntot, 16, 1)
            R_r = (Gam_r_mat @ F_r).reshape(Nx, Ny, Nz, 4, 4)
            R = (-0.5) * rfftn(R_r, axes=(0, 1, 2), workers=1)
            return project_3d_k_half(R, Nz, sector=sector).reshape(dim)

        op = LinearOperator((dim, dim), matvec=mv, dtype=np.complex128)
        v0 = np.zeros((Nx, Ny, Nzh, 4, 4), dtype=np.complex128)
        if sector == "A1g":
            v0[..., 1, 3] = 1.0; v0[..., 3, 1] = 1.0
        else:
            df_k = np.cos(kx) - np.cos(ky)
            v0[..., 1, 1] = df_k; v0[..., 3, 3] = df_k
        v0 = project_3d_k_half(v0, Nz, sector=sector).reshape(dim)
        vals, _ = eigs(op, k=1, which="LR", v0=v0, tol=1e-5, ncv=8, maxiter=80)
        return float(vals[0].real)

    lam_A1g = solve_sec("A1g")
    lam_B1g = solve_sec("B1g") if compute_B1g else np.nan
    del Gam_r_mat, evecs, evecs_dag, K_band
    gc.collect()
    return dict(Eg_min=Eg_min, Eg_mid=Eg_mid, Eg_max=Eg_max, Wz_eff=Wz_eff,
                zeta=zeta, f_kz=f_kz, dos_gamma=dos_gamma, stoner=stoner,
                lam_A1g=lam_A1g, lam_B1g=lam_B1g, lam_bcs=lam_bcs,
                Vpb=Vpb_zp, Vpf=Vpf_pm, chip_zp=chip_zp)


def _compute_chi0_3d_dyn_8(xi, evecs, T, M_b=36, n_panel=8):
    """Exact 8x8 intra-layer dynamic chi0(iv_m, q) via 6-component real G(r,tau) + layer-swap symmetry."""
    beta = 1.0 / T
    Nx, Ny, Nz, _ = xi.shape
    Nzh = Nz // 2 + 1
    Nr = Nx * Ny * Nz
    Nk_half = Nx * Ny * Nzh

    taus, wts = make_tau_quad(beta, n_panel=n_panel)
    Ntau = len(taus)

    xi_h = xi[:, :, :Nzh].reshape(Nk_half, 4)
    U_h = evecs[:, :, :Nzh].reshape(Nk_half, 4, 4)
    Uc_h = U_h.conj()
    pairs = [(0, 0), (1, 1), (0, 2), (1, 3), (0, 1), (0, 3)]
    P6 = np.empty((Nk_half, 4, 6), dtype=np.complex128)
    for c, (i, j) in enumerate(pairs):
        P6[:, :, c] = U_h[:, i, :] * Uc_h[:, j, :]
    P6_f = P6.view(np.float64)

    pos = xi_h >= 0.0
    xi_p = np.where(pos, xi_h, 0.0)
    xi_m = np.where(pos, 0.0, xi_h)
    denom_p = 1.0 / (1.0 + np.exp(-beta * xi_p))
    denom_m = 1.0 / (1.0 + np.exp(beta * xi_m))
    gp = -np.exp(-taus[:, None, None] * xi_p[None]) * denom_p[None]
    gm = -np.exp((beta - taus)[:, None, None] * xi_m[None]) * denom_m[None]
    gb = np.where(pos[None], gp, gm)

    G_kt = (np.transpose(gb, (1, 0, 2)) @ P6_f).view(np.complex128)
    G_kt = np.transpose(G_kt, (1, 0, 2)).reshape(Ntau, Nx, Ny, Nzh, 6)
    c6 = irfftn(G_kt, s=(Nx, Ny, Nz), axes=(1, 2, 3), workers=1).reshape(Ntau, Nr, 6)

    ix, iy, iz = (-np.arange(Nx)) % Nx, (-np.arange(Ny)) % Ny, (-np.arange(Nz)) % Nz
    rx, ry, rz = np.meshgrid(ix, iy, iz, indexing="ij")
    idx_mr = (rx * (Ny * Nz) + ry * Nz + rz).ravel()

    c4_m = c6[:, idx_mr, 4]
    A = np.empty((Ntau, Nr, 4), dtype=np.float64)
    A[:, :, 0] = c6[:, :, 0]; A[:, :, 1] = c6[:, :, 4]; A[:, :, 2] = c4_m; A[:, :, 3] = c6[:, :, 1]
    B = A[::-1][:, idx_mr, :]

    m_arr = np.arange(M_b)
    P_mt = wts[None, :] * np.exp(1j * 2.0 * np.pi * m_arr[:, None] * (taus[None, :] / beta))

    AB = (A[:, :, :, None] * B[:, :, None, :]).reshape(Ntau, Nr * 16)
    C00 = (P_mt @ AB).reshape(M_b, Nx, Ny, Nz, 2, 2, 2, 2)
    C00_p = np.ascontiguousarray(np.transpose(C00, (0, 1, 2, 3, 4, 7, 5, 6)).reshape(M_b, Nx, Ny, Nz, 4, 4))
    blk00 = fftn(C00_p, axes=(1, 2, 3), workers=1)

    E = c6[:, :, [2, 5, 3]]
    EE = (E[:, :, :, None] * E[::-1][:, :, None, :]).reshape(Ntau, Nr * 9)
    C01_3 = (P_mt @ EE).reshape(M_b, Nx, Ny, Nz, 3, 3)
    idx4 = [0, 1, 1, 2]
    C01 = C01_3[:, :, :, :, idx4, :][:, :, :, :, :, idx4].reshape(M_b, Nx, Ny, Nz, 2, 2, 2, 2)
    C01_p = np.ascontiguousarray(np.transpose(C01, (0, 1, 2, 3, 4, 7, 5, 6)).reshape(M_b, Nx, Ny, Nz, 4, 4))
    blk01 = fftn(C01_p, axes=(1, 2, 3), workers=1)

    chi0_8 = np.empty((M_b, Nx, Ny, Nz, 8, 8), dtype=np.complex128)
    chi0_8[..., :4, :4] = blk00
    chi0_8[..., :4, 4:] = blk01
    chi0_8[..., 4:, :4] = blk01[:, ix][:, :, iy][:, :, :, iz]
    chi0_8[..., 4:, 4:] = blk00[:, ix][:, :, iy][:, :, :, iz]
    return chi0_8


def solve_rpa_3d_dynamic(p, Wz=0.16, model="inter", delta_ez=0.0,
                         U=0.96, J=0.16, V=0.0, T=1.0 / 140.0,
                         Nx=16, Nz=8, Nwf=18, n_target=3.0, n_panel=8):
    Ny = Nx
    kxs = np.linspace(0, 2.0 * np.pi, Nx, endpoint=False)
    kzs = np.linspace(0, 2.0 * np.pi, Nz, endpoint=False)
    kx, ky, kz = np.meshgrid(kxs, kxs, kzs, indexing="ij")

    H = build_H_3d(p, kx, ky, kz, Wz=Wz, model=model, delta_ez=delta_ez)
    evals, evecs = np.linalg.eigh(H)
    mu = find_mu(evals, n_target, T)
    xi = evals - mu

    kzf = np.linspace(0, 2.0 * np.pi, 256, endpoint=False)
    HM = build_H_3d(p, np.full_like(kzf, np.pi), np.full_like(kzf, np.pi), kzf,
                    Wz=Wz, model=model, delta_ez=delta_ez)
    eM_kz = np.linalg.eigvalsh(HM)[:, 0] - mu
    Eg_max, Eg_min = float(np.max(eM_kz)), float(np.min(eM_kz))
    Eg_mid = 0.5 * (Eg_max + Eg_min)
    Wz_eff = Eg_max - Eg_min
    zeta = Eg_mid / (0.5 * Wz_eff) if Wz_eff > 1e-9 else 0.0
    f_kz = float(np.mean(eM_kz > 0.0))

    M_b = 2 * Nwf
    Gsp, Gch = build_vertices(U, J, V)
    ix, iy, iz = (-np.arange(Nx)) % Nx, (-np.arange(Ny)) % Ny, (-np.arange(Nz)) % Nz
    Lf = 4 * Nwf
    Ntot = Nx * Ny * Nz
    Gam_stat = (1.5 * Gsp + 0.5 * Gch).reshape(4, 4, 4, 4)

    if V == 0.0 and model != "bct":
        chi0_8 = _compute_chi0_3d_dyn_8(xi, evecs, T, M_b=M_b, n_panel=n_panel)
        Gsp8 = np.ascontiguousarray(Gsp[np.ix_(_IDX8, _IDX8)])
        Gch8 = np.ascontiguousarray(Gch[np.ix_(_IDX8, _IDX8)])
        I8 = np.eye(8, dtype=np.complex128)

        hN = Nx // 2 + 1
        wi, wj = np.triu_indices(hN)
        Nw = len(wi)
        c_w = chi0_8[:, wi, wj]
        stoner = max(0.0, float(np.max(np.linalg.eigvals(c_w[0] @ Gsp8).real)))
        chi_sp_w = np.linalg.solve(I8 - c_w @ Gsp8, c_w)
        chi_ch_w = np.linalg.solve(I8 + c_w @ Gch8, c_w)
        Vdyn_w = 3.0 * (Gsp8 @ chi_sp_w @ Gsp8) - 1.0 * (Gch8 @ chi_ch_w @ Gch8)
        del chi0_8, c_w, chi_sp_w, chi_ch_w

        ix_map = np.minimum(np.arange(Nx), (-np.arange(Nx)) % Nx)
        V00_q = np.empty((M_b, hN, hN, Nz, 4, 4), dtype=np.complex128)
        V01_q = np.empty((M_b, hN, hN, Nz, 4, 4), dtype=np.complex128)
        V00_q[:, wi, wj] = Vdyn_w[..., :4, :4]; V00_q[:, wj, wi] = Vdyn_w[..., :4, :4] * _S8_MAT[:4, :4][None, None, None]
        V01_q[:, wi, wj] = Vdyn_w[..., :4, 4:]; V01_q[:, wj, wi] = Vdyn_w[..., :4, 4:] * _S8_MAT[:4, 4:][None, None, None]
        del Vdyn_w
        V00_f = V00_q[:, ix_map][:, :, ix_map]
        V01_f = V01_q[:, ix_map][:, :, ix_map]
        del V00_q, V01_q

        Gam00_dyn = np.transpose(V00_f.reshape(M_b, Nx, Ny, Nz, 2, 2, 2, 2), (0, 1, 2, 3, 4, 7, 5, 6)).reshape(M_b, Nx, Ny, Nz, 4, 4)
        Gam01_dyn = np.transpose(V01_f.reshape(M_b, Nx, Ny, Nz, 2, 2, 2, 2), (0, 1, 2, 3, 4, 7, 5, 6)).reshape(M_b, Nx, Ny, Nz, 4, 4)
        del V00_f, V01_f

        Gam00_pad = np.zeros((Lf, Nx, Ny, Nz, 4, 4), dtype=np.complex64)
        Gam00_pad[:M_b] = Gam00_dyn.astype(np.complex64)
        Gam00_pad[Lf - (M_b - 1):] = Gam00_dyn[1:][::-1][:, ix][:, :, iy][:, :, :, iz].conj().astype(np.complex64)
        Gam01_pad = np.zeros((Lf, Nx, Ny, Nz, 4, 4), dtype=np.complex64)
        Gam01_pad[:M_b] = Gam01_dyn.astype(np.complex64)
        Gam01_pad[Lf - (M_b - 1):] = Gam01_dyn[1:][::-1][:, ix][:, :, iy][:, :, :, iz].conj().astype(np.complex64)
        del Gam00_dyn, Gam01_dyn

        Gam00_tr_mat = np.ascontiguousarray(fftn(Gam00_pad, axes=(0, 1, 2, 3), workers=1)).reshape(Lf * Ntot, 4, 4)
        Gam01_tr_mat = np.ascontiguousarray(fftn(Gam01_pad, axes=(0, 1, 2, 3), workers=1)).reshape(Lf * Ntot, 4, 4)
        del Gam00_pad, Gam01_pad

        n_f = np.arange(-Nwf, Nwf)
        wn = (2 * n_f + 1) * np.pi * T
        xi_w = xi[wi, wj]
        evecs_w = evecs[wi, wj]
        denom_w = 1.0 / (1j * wn[:, None, None, None] - xi_w[None])
        G_kw_w = np.einsum("kzib,wkzb,kzjb->wkzij", evecs_w, denom_w, evecs_w.conj(), optimize=True)
        G_mk_mw_T_w = np.swapaxes(G_kw_w[::-1][:, :, iz], -1, -2).copy()

        mx = np.where((wi == 0) | ((Nx % 2 == 0) & (wi == Nx // 2)), 1.0, 2.0)
        my = np.where((wj == 0) | ((Nx % 2 == 0) & (wj == Nx // 2)), 1.0, 2.0)
        w_pair = mx * my
        is_off = (wi != wj)
        P_col = [2, 3, 0, 1]
        diag_mask_w = (wi == wj)
        S_top = _S4[:2, None] * _S4[None, :]
        shape_w = (Nwf, Nw, Nz, 2, 4)
        dim_w = Nwf * Nw * Nz * 8
        F_q_buf = np.empty((2 * Nwf, hN, hN, Nz, 2, 4), dtype=np.complex64)
        F_pad_buf = np.zeros((Lf, Nx, Ny, Nz, 2, 4), dtype=np.complex64)

        def solve_sec_w(sector):
            sig = 1.0 if sector == "A1g" else -1.0
            sig_S4 = sig * _S4_MAT
            sig_Stop32 = (sig * S_top).astype(np.float32)
            diag_keep = sig_S4 > 0.0
            sum_wt = w_pair[:, None, None] * (1.0 + np.where(is_off[:, None, None], sig_S4[None], 0.0))

            def proj_w(v_top):
                D = np.empty((Nwf, Nw, Nz, 4, 4), dtype=np.complex128)
                D[..., :2, :] = v_top
                D[..., 2:, :] = v_top[:, :, iz][..., :, P_col]
                D = 0.5 * (D + np.swapaxes(D, -1, -2))
                D[:, diag_mask_w] *= diag_keep
                return D

            def mv(vec):
                D_pos = proj_w(vec.reshape(shape_w))
                D_full = np.concatenate([D_pos[::-1], D_pos], axis=0)
                F_w = G_kw_w @ D_full @ G_mk_mw_T_w
                F_sum = np.einsum("wkzij,kij->ij", F_w, sum_wt)
                R_stat = np.einsum("abcd,bc->ad", Gam_stat, F_sum)
                F_top_w = F_w[..., :2, :].astype(np.complex64)
                F_q_buf[:, wi, wj] = F_top_w
                F_q_buf[:, wj, wi] = F_top_w * sig_Stop32[None, None, None]
                F_pad_buf[:2 * Nwf] = F_q_buf[:, ix_map][:, :, ix_map]
                F_top_tr = fftn(F_pad_buf, axes=(0, 1, 2, 3), workers=1)
                F00_tr = np.ascontiguousarray(F_top_tr[..., :2]).reshape(Lf * Ntot, 4, 1)
                F01_tr = np.ascontiguousarray(F_top_tr[..., 2:]).reshape(Lf * Ntot, 4, 1)
                R_top_tr = np.empty((Lf * Ntot, 2, 4), dtype=np.complex64)
                R_top_tr[:, :, :2] = (Gam00_tr_mat @ F00_tr).reshape(Lf * Ntot, 2, 2)
                R_top_tr[:, :, 2:] = (Gam01_tr_mat @ F01_tr).reshape(Lf * Ntot, 2, 2)
                R_top_full = ifftn(R_top_tr.reshape(Lf, Nx, Ny, Nz, 2, 4), axes=(0, 1, 2, 3), workers=1)[:2 * Nwf].astype(np.complex128)
                R_top_w = R_top_full[:, wi, wj] + R_stat[None, None, None, :2, :]
                R_top_w *= (-T / (2.0 * Ntot))
                R_top_pos = 0.5 * (R_top_w[Nwf:] + R_top_w[:Nwf][::-1])
                return proj_w(R_top_pos)[..., :2, :].reshape(dim_w)

            op = LinearOperator((dim_w, dim_w), matvec=mv, dtype=np.complex128)
            v0 = np.zeros(shape_w, dtype=np.complex128)
            wf_w = 1.0 / (1.0 + (wn[Nwf:] / 0.5) ** 2)
            if sector == "A1g":
                v0[:, :, :, 1, 3] = wf_w[:, None, None]
            else:
                df_k = (np.cos(kxs[wi]) - np.cos(kxs[wj]))[None, :, None]
                v0[:, :, :, 1, 1] = wf_w[:, None, None] * df_k
            v0 = proj_w(v0)[..., :2, :].reshape(dim_w)
            vals, vecs = eigs(op, k=2, which="LR", v0=v0, tol=1e-5, ncv=10, maxiter=60)
            idx = int(np.argmax(vals.real))
            return float(vals[idx].real), proj_w(vecs[:, idx].reshape(shape_w))

        lam_A1g, D_A1g_w = solve_sec_w("A1g")
        lam_B1g, _ = solve_sec_w("B1g")
        idx_M = Nw - 1
        D0_M_ba = np.einsum("ia,zab,jb->zij", A_BA, D_A1g_w[0, idx_M], A_BA)
        dzp_abs = np.abs(D0_M_ba[:, 1, 1])
        gap_aniso = float(np.max(dzp_abs) / (np.min(dzp_abs) + 1e-12))
        return dict(delta_ez=delta_ez, Eg_min=Eg_min, Eg_max=Eg_max, zeta=zeta, f_kz=f_kz,
                    stoner=stoner, lam_A1g=lam_A1g, lam_B1g=lam_B1g, gap_aniso=gap_aniso)

    chi0_q = compute_chi0_3d_full(xi, evecs, T, M_b=M_b, n_panel=n_panel)
    I16 = np.eye(16, dtype=np.complex128)
    stoner = float(np.max(np.linalg.eigvals(chi0_q[0] @ Gsp).real))

    chi_sp = np.linalg.solve(I16 - chi0_q @ Gsp, chi0_q)
    chi_ch = np.linalg.solve(I16 + chi0_q @ Gch, chi0_q)
    Vdyn = 3.0 * (Gsp @ chi_sp @ Gsp) - 1.0 * (Gch @ chi_ch @ Gch)
    Gam_dyn = np.transpose(Vdyn.reshape(M_b, Nx, Ny, Nz, 4, 4, 4, 4), (0, 1, 2, 3, 4, 7, 5, 6)).reshape(M_b, Nx, Ny, Nz, 16, 16)
    del chi_sp, chi_ch, Vdyn

    Gam_pad = np.zeros((Lf, Nx, Ny, Nz, 16, 16), dtype=np.complex64)
    Gam_pad[:M_b] = Gam_dyn.astype(np.complex64)
    Gam_pad[Lf - (M_b - 1):] = Gam_dyn[1:][::-1][:, ix][:, :, iy][:, :, :, iz].conj().astype(np.complex64)
    del Gam_dyn
    Gam_tr_mat = np.fft.fftn(Gam_pad, axes=(0, 1, 2, 3)).astype(np.complex64).reshape(Lf * Ntot, 16, 16)
    del Gam_pad

    n_f = np.arange(-Nwf, Nwf)
    wn = (2 * n_f + 1) * np.pi * T
    denom = 1.0 / (1j * wn[:, None, None, None, None] - xi[None])
    G_kw = np.einsum("xyzib,wxyzb,xyzjb->wxyzij", evecs, denom, evecs.conj(), optimize=True)
    G_mk_mw_T = np.swapaxes(G_kw[::-1][:, ix][:, :, iy][:, :, :, iz], -1, -2).copy()

    shape_half = (Nwf, Nx, Ny, Nz, 4, 4)
    dim = Nwf * Ntot * 16

    def solve_sec(sector):
        def mv(v):
            D_pos = project_3d_wk(v.reshape(shape_half), sector=sector)
            D_full = np.concatenate([D_pos[::-1], D_pos], axis=0)
            F = G_kw @ D_full @ G_mk_mw_T
            R_stat = np.einsum("abcd,bc->ad", Gam_stat, np.sum(F, axis=(0, 1, 2, 3)))
            F_pad = np.zeros((Lf, Nx, Ny, Nz, 16), dtype=np.complex64)
            F_pad[:2 * Nwf] = F.reshape(2 * Nwf, Nx, Ny, Nz, 16).astype(np.complex64)
            F_tr = np.fft.fftn(F_pad, axes=(0, 1, 2, 3)).astype(np.complex64).reshape(Lf * Ntot, 16, 1)
            R_tr = (Gam_tr_mat @ F_tr).reshape(Lf, Nx, Ny, Nz, 4, 4)
            R_full = np.fft.ifftn(R_tr, axes=(0, 1, 2, 3))[:2 * Nwf].astype(np.complex128)
            R_full += R_stat[None, None, None, None, :, :]
            R_full *= (-T / (2.0 * Ntot))
            R_pos = 0.5 * (R_full[Nwf:] + R_full[:Nwf][::-1])
            return project_3d_wk(R_pos, sector=sector).reshape(dim)

        op = LinearOperator((dim, dim), matvec=mv, dtype=np.complex128)
        v0 = np.zeros(shape_half, dtype=np.complex128)
        wf_w = 1.0 / (1.0 + (wn[Nwf:] / 0.5) ** 2)
        if sector == "A1g":
            v0[:, :, :, :, 1, 3] = wf_w[:, None, None, None]
            v0[:, :, :, :, 3, 1] = wf_w[:, None, None, None]
        else:
            df_k = (np.cos(kx) - np.cos(ky))[None]
            v0[:, :, :, :, 1, 1] = wf_w[:, None, None, None] * df_k
            v0[:, :, :, :, 3, 3] = wf_w[:, None, None, None] * df_k
        v0 = project_3d_wk(v0, sector=sector).reshape(dim)
        vals, vecs = eigs(op, k=2, which="LR", v0=v0, tol=1e-5, ncv=10, maxiter=60)
        idx = int(np.argmax(vals.real))
        return float(vals[idx].real), vecs[:, idx].reshape(shape_half)

    lam_A1g, D_A1g = solve_sec("A1g")
    lam_B1g, _ = solve_sec("B1g")
    D0_ba = np.einsum("ia,xyzab,jb->xyzij", A_BA, D_A1g[0], A_BA)
    dzp_abs = np.abs(D0_ba[Nx // 2, Ny // 2, :, 1, 1])
    gap_aniso = float(np.max(dzp_abs) / (np.min(dzp_abs) + 1e-12))
    gc.collect()
    return dict(delta_ez=delta_ez, Eg_min=Eg_min, Eg_max=Eg_max, zeta=zeta, f_kz=f_kz,
                stoner=stoner, lam_A1g=lam_A1g, lam_B1g=lam_B1g, gap_aniso=gap_aniso)


def _worker_static(kw):
    os.environ["OMP_NUM_THREADS"] = "1"
    os.environ["OPENBLAS_NUM_THREADS"] = "1"
    os.environ["MKL_NUM_THREADS"] = "1"
    tag = kw.pop("tag")
    res = solve_rpa_3d_static(**kw)
    res["tag"] = tag
    return res


def _worker_dynamic(kw):
    os.environ["OMP_NUM_THREADS"] = "1"
    os.environ["OPENBLAS_NUM_THREADS"] = "1"
    os.environ["MKL_NUM_THREADS"] = "1"
    return solve_rpa_3d_dynamic(**kw)


def _worker_hall(args):
    os.environ["OMP_NUM_THREADS"] = "1"
    os.environ["OPENBLAS_NUM_THREADS"] = "1"
    os.environ["MKL_NUM_THREADS"] = "1"
    p, d = args
    return d, compute_smooth_hall(p, Wz=0.16, dez=d, Nx=192, Nz=16, T=0.020)


def compute_smooth_hall(p, Wz=0.16, dez=0.0, n_t=3.0, Nx=192, Nz=16, T=0.020):
    kxs = np.linspace(0, 2.0 * np.pi, Nx, endpoint=False)
    kzs = np.linspace(0, 2.0 * np.pi, Nz, endpoint=False)
    kx, ky, kz = np.meshgrid(kxs, kxs, kzs, indexing="ij")
    dk = 2.0 * np.pi / Nx
    H = build_H_3d(p, kx, ky, kz, Wz=Wz, model="inter", delta_ez=dez)
    evals = np.linalg.eigvalsh(H)
    mu = find_mu(evals, n_t, T)
    xi = evals - mu
    eM = xi[Nx // 2, Nx // 2, :, 0]
    Eg_max, Eg_min = float(np.max(eM)), float(np.min(eM))
    Wz_eff = Eg_max - Eg_min
    zeta = 0.5 * (Eg_max + Eg_min) / (0.5 * Wz_eff) if Wz_eff > 1e-9 else 0.0
    f_kz = float(np.mean(eM > 0.0))
    df = (1.0 / (4.0 * T)) / np.cosh(np.clip(xi / (2.0 * T), -250.0, 250.0)) ** 2
    dos_g = float(np.mean(df[..., 0]))
    vx = (np.roll(xi, -1, 0) - np.roll(xi, 1, 0)) / (2.0 * dk)
    vy = (np.roll(xi, -1, 1) - np.roll(xi, 1, 1)) / (2.0 * dk)
    myy = (np.roll(xi, -1, 1) - 2.0 * xi + np.roll(xi, 1, 1)) / (dk ** 2)
    mxy = (np.roll(np.roll(xi, -1, 0), -1, 1) - np.roll(np.roll(xi, -1, 0), 1, 1)
           - np.roll(np.roll(xi, 1, 0), -1, 1) + np.roll(np.roll(xi, 1, 0), 1, 1)) / (4.0 * dk ** 2)
    sxx = sum(float(np.mean(df[..., b] * vx[..., b] ** 2)) for b in range(4))
    sxy_b = [-float(np.mean(df[..., b] * (vx[..., b] ** 2 * myy[..., b] - vx[..., b] * vy[..., b] * mxy[..., b])))
             for b in range(4)]
    RH = sum(sxy_b) / (sxx ** 2 + 1e-18)
    return dict(zeta=zeta, f_kz=f_kz, dos_g=dos_g, sxy_g=sxy_b[0], sxy_ab=sum(sxy_b[1:]), RH=RH)


# ==============================================================================
# 3. Main Verification Driver (All 8 Suites)
# ==============================================================================
def main():
    t_start = time.time()
    p_slao = RYEE_TABLE[-2.00]
    p_25 = RYEE_TABLE[-2.50]
    T = 1.0 / 140.0
    # Single bounded worker pool across all suites for low-RAM execution (<1.5 GiB RSS)
    n_workers = min(4, max(1, os.cpu_count() or 1))
    ctx = multiprocessing.get_context("spawn")

    print("=" * 84, flush=True)
    print("PC-008691 VERIFICATION SUITE — Converged 3D gamma-Band Lifshitz Topology & Pairing", flush=True)
    print("=" * 84, flush=True)

    # ------------------------------------------------------------------
    # SUITE 1: Exactness of 6-component real-FFT static chi0 vs analytic Lindhard & full complex chi0
    # ------------------------------------------------------------------
    kxs = np.linspace(0, 2.0 * np.pi, 16, endpoint=False)
    kzs = np.linspace(0, 2.0 * np.pi, 8, endpoint=False)
    kx, ky, kz = np.meshgrid(kxs, kxs, kzs, indexing="ij")
    H = build_H_3d(p_slao, kx, ky, kz, Wz=0.16, model="inter")
    ev, Uv = np.linalg.eigh(H)
    mu = find_mu(ev, 3.0, T)
    xi = ev - mu
    chi0_full12 = compute_chi0_3d_full(xi, Uv, T, M_b=1, n_panel=12)[0]
    chi0_fast12 = compute_chi0_3d_static_fast(xi[:, :, :5], Uv[:, :, :5], 16, 16, 8, T, n_panel=12)
    chi0_fast8 = compute_chi0_3d_static_fast(xi[:, :, :5], Uv[:, :, :5], 16, 16, 8, T, n_panel=8)
    err_sym = float(np.max(np.abs(chi0_fast12 - chi0_full12[:, :, :5])))
    err_np8 = float(np.max(np.abs(chi0_fast8 - chi0_fast12)))

    f = 1.0 / (np.exp(np.clip(xi / T, -500.0, 500.0)) + 1.0)
    dE = xi[..., :, None] - xi[..., None, :]
    df_dE = -f * (1.0 - f) / T
    L = np.where(np.abs(dE) < 1e-10, df_dE[..., :, None],
                 np.divide(f[..., :, None] - f[..., None, :], dE, out=np.zeros_like(dE), where=np.abs(dE) >= 1e-10))
    chi0_exact0 = -np.einsum("xyzao,xyzco,xyzdn,xyzbn,xyzon->abcd",
                             Uv, Uv.conj(), Uv, Uv.conj(), L, optimize=True).reshape(16, 16) / (16 * 16 * 8)
    err_lindhard = float(np.max(np.abs(chi0_fast12[0, 0, 0] - chi0_exact0)))
    r_w = solve_rpa_3d_static(p_slao, Wz=0.16, model="inter", delta_ez=-0.12, U=0.96, J=0.16, T=T, Nx=16, Nz=8, use_wedge=True)
    r_f = solve_rpa_3d_static(p_slao, Wz=0.16, model="inter", delta_ez=-0.12, U=0.96, J=0.16, T=T, Nx=16, Nz=8, use_wedge=False)
    err_wedge_v = max(abs(r_w[k] - r_f[k]) for k in ("stoner", "Vpb", "Vpf", "chip_zp", "lam_bcs"))
    err_wedge_l = max(abs(r_w["lam_A1g"] - r_f["lam_A1g"]), abs(r_w["lam_B1g"] - r_f["lam_B1g"]))
    print(f"\n[Suite 1] 6-component real-FFT chi0 & 1/8-wedge solver verification (16x16x8, Wz=0.16 eV):", flush=True)
    print(f"  vs analytic Lindhard chi0(0,0)      [n_panel=12]: {err_lindhard:.3e}")
    print(f"  vs full complex 3D chi0(q,0)        [n_panel=12]: {err_sym:.3e}")
    print(f"  n_panel=8 vs n_panel=12 max diff    [all q]     : {err_np8:.3e}")
    print(f"  1/8-wedge+8x8 vs full 16x16 solver  [St/V/lam]  : {err_wedge_v:.3e} / {err_wedge_l:.3e}")
    assert err_lindhard < 1e-12, f"Lindhard error too large: {err_lindhard}"
    assert err_sym < 1e-13, f"6-component symmetry reduction mismatch: {err_sym}"
    assert err_np8 < 1e-6, f"n_panel=8 quadrature error too large: {err_np8}"
    assert err_wedge_v < 1e-12 and err_wedge_l < 1e-6, f"Wedge solver mismatch: {err_wedge_v}, {err_wedge_l}"

    with ProcessPoolExecutor(max_workers=n_workers, mp_context=ctx) as ex:
        # ------------------------------------------------------------------
        # SUITE 2: Converged 2D Benchmark (48x48x1) — Ryee et al. (PRL 135, 236003, 2025)
        # ------------------------------------------------------------------
        eps_2d = [-3.0, -2.5, -2.25, -2.0, -1.5, -1.0, 0.0, 1.0]
        jobs_s2 = [dict(tag=eps, p=RYEE_TABLE[eps], Wz=0.0, model="inter", Nx=48, Nz=1, U=0.96, J=0.16, T=T)
                   for eps in eps_2d]
        res_s2 = list(ex.map(_worker_static, jobs_s2))
        print("\n[Suite 2] Converged 2D Benchmark (48x48x1, Ryee et al. PRL 135, 236003, 2025 Table S1):", flush=True)
        for r in res_s2:
            sym = "s_pm(A1g)" if r["lam_A1g"] >= r["lam_B1g"] else "d_x2-y2(B1g)"
            print(f"  eps={r['tag']:+5.2f}% | Eg={r['Eg_mid']:+.4f} eV | St={r['stoner']:.3f} | "
                  f"A1g={r['lam_A1g']:.4f} B1g={r['lam_B1g']:.4f} [{sym}]")
        best_2d = max(res_s2, key=lambda x: x["lam_A1g"])
        r_0pct = [r for r in res_s2 if r["tag"] == 0.0][0]
        r_1pct = [r for r in res_s2 if r["tag"] == 1.0][0]
        assert best_2d["tag"] == -2.25, f"2D peak expected at -2.25%, got {best_2d['tag']}"
        assert r_0pct["lam_B1g"] > r_0pct["lam_A1g"] and r_1pct["lam_B1g"] > r_1pct["lam_A1g"]

        # ------------------------------------------------------------------
        # SUITE 3: Converged 3D Wz-Scaling & Crystal-Field Phase Diagram (48x48x16, SLAO -2.0%)
        # ------------------------------------------------------------------
        Wz_specs = {
            0.00: [-0.15, -0.10, -0.06, -0.03, 0.00],
            0.06: [-0.12, -0.08, -0.06, 0.05],
            0.12: [-0.15, -0.10, -0.08, -0.04, 0.16],
            0.16: [-0.26, -0.18, -0.15, -0.12, -0.08, -0.04, 0.00, 0.08, 0.22, 0.24, 0.46],
            0.22: [-0.22, -0.18, -0.12, -0.08, 0.34],
            0.30: [-0.26, -0.22, -0.18, -0.14, 0.48],
        }
        jobs_s3 = [dict(tag=(Wz, d), p=p_slao, Wz=Wz, model="inter", delta_ez=d,
                        Nx=48, Nz=(1 if Wz == 0.0 else (16 if abs(Wz - 0.16) < 1e-6 else 12)),
                        U=0.96, J=0.16, T=T, compute_B1g=(abs(Wz - 0.16) < 1e-6))
                   for Wz, dlist in Wz_specs.items() for d in dlist]
        res_s3 = list(ex.map(_worker_static, jobs_s3))

        print("\n[Suite 3] Converged 3D Wz-Scaling Across L1 and L2 (48x48x16 at Wz=0.16, 48x48x12 other Wz, SLAO -2.0%, n=3.0):", flush=True)
        peak_lams = []
        for Wz in Wz_specs:
            rows = sorted([r for r in res_s3 if abs(r["tag"][0] - Wz) < 1e-6], key=lambda x: x["Eg_mid"])
            best = max(rows, key=lambda x: x["lam_A1g"])
            peak_lams.append(best["lam_A1g"])
            if Wz == 0.0:
                print(f"  Wz=0.00 eV (2D, 48x48x1) | PEAK: A1g={best['lam_A1g']:.4f} at Eg={best['Eg_mid']:+.4f} eV")
            else:
                r_L1 = min(rows, key=lambda x: abs(x["zeta"] + 1.0))
                open_rows = [x for x in rows if x["zeta"] >= 1.0]
                r_L2 = min(open_rows, key=lambda x: x["zeta"]) if open_rows else min(rows, key=lambda x: abs(x["zeta"] - 1.0))
                ratio = r_L2["lam_A1g"] / best["lam_A1g"]
                print(f"  Wz={Wz:.2f} eV | PEAK: A1g={best['lam_A1g']:.4f} at zeta={best['zeta']:+.2f}, f_kz={best['f_kz']:.2f} "
                      f"(Eg=[{best['Eg_min']:+.3f},{best['Eg_max']:+.3f}]) | L1({r_L1['zeta']:+.2f})={r_L1['lam_A1g']:.4f} | "
                      f"L2({r_L2['zeta']:+.2f})={r_L2['lam_A1g']:.4f} (L2/opt={ratio:.3f})")
                assert -0.90 < best["zeta"] < -0.15, f"Peak zeta not in lower closed pocket for Wz={Wz}: {best['zeta']}"
                assert 0.20 <= best["f_kz"] <= 0.45, f"Peak f_kz out of range for Wz={Wz}: {best['f_kz']}"
                idx_b = rows.index(best)
                assert 0 < idx_b < len(rows) - 1, f"Peak not strictly bracketed for Wz={Wz}"
                if Wz >= 0.16:
                    assert ratio < 0.35, f"Expected strong L2 suppression (<0.35) at Wz={Wz}, got {ratio}"
        for a, b in zip(peak_lams[:-1], peak_lams[1:]):
            assert a > b, f"Expected monotonic suppression of peak lambda with Wz: {peak_lams}"

        rows_16 = sorted([r for r in res_s3 if abs(r["tag"][0] - 0.16) < 1e-6], key=lambda x: x["Eg_mid"])
        print("\n  Detail at Wz = 0.16 eV (48x48x16, Microscopic 3D Janus Decomposition):")
        for r in rows_16:
            reg = "SUB " if r["Eg_max"] < 0 else ("OPEN" if r["Eg_min"] > 0 else "CLSD")
            print(f"    d={r['tag'][1]:+5.2f} | Eg=[{r['Eg_min']:+.4f},{r['Eg_max']:+.4f}] z={r['zeta']:+5.2f} f={r['f_kz']:.2f} | "
                  f"A1g={r['lam_A1g']:.4f} B1g={r['lam_B1g']:.4f} BCS={r['lam_bcs']:.4f} | "
                  f"Vpb={r['Vpb']:.3f} Vpf={r['Vpf']:.3f} cp+={r['chip_zp']:.3f} | {reg}")
        r_opt16 = max(rows_16, key=lambda x: x["lam_A1g"])
        r_l2_16 = [r for r in rows_16 if abs(r["tag"][1] - 0.24) < 1e-6][0]
        r_op_16 = rows_16[-1]
        r_slao_n3 = [r for r in rows_16 if abs(r["tag"][1]) < 1e-6][0]
        assert r_l2_16["Vpb"] / r_opt16["Vpb"] > 1.75, "Expected >1.75x pair-breaking surge from OPT to L2"
        assert r_l2_16["Vpf"] < 0.85 * r_opt16["Vpf"], "Expected >15% pair-forming drop from OPT to L2 at fixed n=3"
        assert abs(r_opt16["lam_bcs"] - r_opt16["lam_A1g"]) / r_opt16["lam_A1g"] < 0.12
        assert r_l2_16["lam_A1g"] / r_opt16["lam_A1g"] < 0.28
        assert r_op_16["lam_B1g"] > r_op_16["lam_A1g"], "Expected B1g > A1g deep inside open cylinder"

        # ------------------------------------------------------------------
        # SUITE 4: Full Dynamic Matsubara-Frequency 3D Linearized Eliashberg
        # ------------------------------------------------------------------
        dez_dyn = [-0.22, -0.16, -0.12, -0.04, 0.08, 0.28, 0.50]
        jobs_s4 = [dict(p=p_slao, Wz=0.16, model="inter", delta_ez=d, U=0.96, J=0.16, T=T,
                        Nx=16, Nz=8, Nwf=18, n_panel=8) for d in dez_dyn]
        res_s4 = list(ex.map(_worker_dynamic, jobs_s4))
        print("\n[Suite 4] Full Dynamic Matsubara-Frequency 3D Eliashberg (Wz=0.16 eV, 16x16x8, Nwf=18):", flush=True)
        for r in res_s4:
            reg = "SUB " if r["Eg_max"] < 0 else ("OPEN" if r["Eg_min"] > 0 else "CLSD")
            print(f"  d={r['delta_ez']:+5.2f} | z={r['zeta']:+5.2f} f={r['f_kz']:.2f} | St={r['stoner']:.3f} | "
                  f"A1g_dyn={r['lam_A1g']:.4f} B1g_dyn={r['lam_B1g']:.4f} | kz_aniso={r['gap_aniso']:.3f} | {reg}")
        best_dyn = max(res_s4, key=lambda x: x["lam_A1g"])
        r_dyn_l1 = [r for r in res_s4 if r["delta_ez"] == -0.16][0]
        r_dyn_l2 = [r for r in res_s4 if r["delta_ez"] == 0.28][0]
        r_dyn_op = [r for r in res_s4 if r["delta_ez"] == 0.50][0]
        assert -0.90 < best_dyn["zeta"] < 0.0
        assert best_dyn["lam_A1g"] > r_dyn_l1["lam_A1g"]
        assert r_dyn_l2["lam_A1g"] / best_dyn["lam_A1g"] < 0.45
        assert r_dyn_op["lam_B1g"] > r_dyn_op["lam_A1g"]
        assert best_dyn["gap_aniso"] < 1.08 and r_dyn_l2["gap_aniso"] > 1.25

        # ------------------------------------------------------------------
        # SUITE 5: Converged Physical Tuning Knobs (48x48x16) — Strain & Rigid-Band Doping
        # ------------------------------------------------------------------
        eps_s5_new = [-3.0, -2.75, -2.5, -2.25, -1.5, -1.0, 0.0]
        jobs_s5 = [dict(tag=("STRAIN", eps), p=interp_ryee_params(eps), Wz=0.16, model="inter",
                        Nx=48, Nz=16, U=0.96, J=0.16, T=T, compute_B1g=(eps == 0.0)) for eps in eps_s5_new]
        for nt in [3.20, 3.10, 3.05, 2.95, 2.90, 2.85, 2.75, 2.70, 2.60, 2.50]:
            jobs_s5.append(dict(tag=("DOP20_W16", nt), p=p_slao, Wz=0.16, model="inter",
                                n_target=nt, Nx=48, Nz=16, U=0.96, J=0.16, T=T, compute_B1g=(nt == 2.50)))
        for nt in [3.20, 3.10, 3.05, 3.00, 2.90, 2.80, 2.60, 2.50]:
            jobs_s5.append(dict(tag=("DOP20_W24", nt), p=p_slao, Wz=0.24, model="inter",
                                n_target=nt, Nx=48, Nz=16, U=0.96, J=0.16, T=T, compute_B1g=(nt == 2.50)))
        for nt in [3.15, 3.05, 2.95, 2.90, 2.85, 2.80, 2.75, 2.70, 2.65, 2.60, 2.50]:
            jobs_s5.append(dict(tag=("DOP25_W16", nt), p=p_25, Wz=0.16, model="inter",
                                n_target=nt, Nx=48, Nz=16, U=0.96, J=0.16, T=T, compute_B1g=(nt == 2.50)))
        # Non-Stoner control at U = 0.85 eV (confirms gradual decay past L2 is not a Stoner artifact)
        for nt in [2.90, 2.65, 2.60]:
            jobs_s5.append(dict(tag=("DOP25_U85", nt), p=p_25, Wz=0.16, model="inter",
                                n_target=nt, Nx=48, Nz=16, U=0.85, J=0.85/6.0, T=T, compute_B1g=False))
        res_s5 = list(ex.map(_worker_static, jobs_s5))

        # Reuse eps=-2.00 (n=3.0) from Suite 3 and eps=-2.50 (n=3.0) from Strain
        r_st20 = dict(r_slao_n3); r_st20["tag"] = ("STRAIN", -2.0)
        st_rows = sorted([r for r in res_s5 if r["tag"][0] == "STRAIN"] + [r_st20], key=lambda x: x["tag"][1])
        best_st = max(st_rows, key=lambda x: x["lam_A1g"])
        r_st25 = [r for r in st_rows if abs(r["tag"][1] + 2.5) < 1e-6][0]

        print("\n[Suite 5] Converged Physical Tuning Knobs (48x48x16, Strain & Rigid-Band Doping):", flush=True)
        print("  Epitaxial strain (Wz=0.16 eV, n=3.0): " + ", ".join(
            f"{r['tag'][1]:+.2f}%:{r['lam_A1g']:.3f}(z={r['zeta']:+.2f})" for r in st_rows))
        assert best_st["tag"][1] == -2.50, f"Expected 3D strain peak at -2.50%, got {best_st['tag'][1]}"
        assert st_rows[-1]["lam_A1g"] / best_st["lam_A1g"] < 0.30, "Expected strong suppression at 0.0% strain"

        r_dop20_n3 = dict(r_slao_n3); r_dop20_n3["tag"] = ("DOP20_W16", 3.00)
        r_dop25_n3 = dict(r_st25); r_dop25_n3["tag"] = ("DOP25_W16", 3.00)
        dop_map = {
            "DOP20_W16": sorted([r for r in res_s5 if r["tag"][0] == "DOP20_W16"] + [r_dop20_n3], key=lambda x: -x["tag"][1]),
            "DOP20_W24": sorted([r for r in res_s5 if r["tag"][0] == "DOP20_W24"], key=lambda x: -x["tag"][1]),
            "DOP25_W16": sorted([r for r in res_s5 if r["tag"][0] == "DOP25_W16"] + [r_dop25_n3], key=lambda x: -x["tag"][1]),
        }
        for key in ["DOP20_W16", "DOP20_W24", "DOP25_W16"]:
            rows = dop_map[key]
            best = max(rows, key=lambda x: x["lam_A1g"])
            r_l2 = min(rows, key=lambda x: abs(x["zeta"] - 1.0))
            r_deep = rows[-1]
            print(f"  {key:9s} | PEAK: A1g={best['lam_A1g']:.4f} at n={best['tag'][1]:.2f} (xh={3-best['tag'][1]:+.2f}, z={best['zeta']:+.2f}, f={best['f_kz']:.2f}, Vpb={best['Vpb']:.2f}, Vpf={best['Vpf']:.2f}) | "
                  f"L2(n={r_l2['tag'][1]:.2f}, z={r_l2['zeta']:+.2f}): A1g={r_l2['lam_A1g']:.4f} ({r_l2['lam_A1g']/best['lam_A1g']*100:.1f}%, Vpb={r_l2['Vpb']:.2f}, Vpf={r_l2['Vpf']:.2f}) | "
                  f"DEEP(n={r_deep['tag'][1]:.2f}, z={r_deep['zeta']:+.2f}): A1g={r_deep['lam_A1g']:.4f}")
            print("    " + ", ".join(f"n={r['tag'][1]:.2f}:{r['lam_A1g']:.3f}(z={r['zeta']:+.2f})" for r in rows))
            assert -1.0 < best["zeta"] < 1.0, f"Doping peak for {key} should lie strictly inside closed 3D pocket!"
            assert r_deep["lam_A1g"] < 0.50 * best["lam_A1g"], f"Expected strong decay deep in open cylinder for {key}"

        # Verify the key converged doping physics (contrast with old coarse-mesh claims):
        d25_by_n = {r["tag"][1]: r for r in dop_map["DOP25_W16"]}
        d20_by_n = {r["tag"][1]: r for r in dop_map["DOP20_W16"]}
        d24_by_n = {r["tag"][1]: r for r in dop_map["DOP20_W24"]}
        assert 1.55 < d25_by_n[2.85]["lam_A1g"] < 1.75, "DOP25_W16 n=2.85 converged value should be ~1.65 (not 2.07)"
        assert d25_by_n[2.65]["lam_A1g"] / max(r["lam_A1g"] for r in dop_map["DOP25_W16"]) > 0.60, "DOP25_W16 persists at L2 (>60% of peak)"
        assert d20_by_n[2.75]["lam_A1g"] / max(r["lam_A1g"] for r in dop_map["DOP20_W16"]) > 0.50, "DOP20_W16 persists across L2 (>50% of peak)"
        assert d24_by_n[2.60]["lam_A1g"] / max(r["lam_A1g"] for r in dop_map["DOP20_W24"]) < 0.45, "DOP20_W24 suppressed at L2 (<45%)"
        assert d25_by_n[2.65]["Vpf"] > 3.70, "beta-vHS keeps Vpf elevated across L2 under hole doping"

        u85_rows = {r["tag"][1]: r for r in res_s5 if r["tag"][0] == "DOP25_U85"}
        print(f"  DOP25_U85 (non-Stoner control, St<={max(r['stoner'] for r in u85_rows.values()):.3f}) | "
              f"n=2.90: {u85_rows[2.90]['lam_A1g']:.4f} | L2(n=2.65, z={u85_rows[2.65]['zeta']:+.2f}): "
              f"{u85_rows[2.65]['lam_A1g']:.4f} ({u85_rows[2.65]['lam_A1g']/u85_rows[2.90]['lam_A1g']*100:.1f}%) | "
              f"n=2.60: {u85_rows[2.60]['lam_A1g']:.4f} ({u85_rows[2.60]['lam_A1g']/u85_rows[2.90]['lam_A1g']*100:.1f}%)")
        assert u85_rows[2.65]["lam_A1g"] / u85_rows[2.90]["lam_A1g"] > 0.60

        # ------------------------------------------------------------------
        # SUITE 6: Cross-Hamiltonian, U/V/T & DMFT/ARPES Renormalization Robustness (48x48x16)
        # ------------------------------------------------------------------
        specs_s6 = [
            ("diag_Wz16",  p_slao,         dict(Wz=0.16, model="diag",  U=0.96, J=0.16, V=0.0,  T=T),           [-0.16, -0.12, -0.08, 0.24]),
            ("Wang2604",   WANG_2604_SLAO, dict(Wz=0.16, model="inter", U=0.90, J=0.15, V=0.0,  T=T),           [-0.04,  0.00,  0.04, 0.36]),
            ("Gu_BCT_0.5", p_slao,         dict(Wz=0.0,  model="bct", bct_sz24=-0.031, bct_sz22=-0.006, bct_eta=0.5, U=0.96, J=0.16, T=T), [-0.15, -0.12, -0.08, 0.30]),
            ("U0.85",      p_slao,         dict(Wz=0.16, model="inter", U=0.85, J=0.85/6, V=0.0, T=T),          [-0.16, -0.12, -0.08, 0.24]),
            ("V0.10U",     p_slao,         dict(Wz=0.16, model="inter", U=0.90, J=0.15, V=0.09, T=T),           [-0.16, -0.12, -0.08, 0.24]),
            ("T40K",       p_slao,         dict(Wz=0.16, model="inter", U=0.88, J=0.88/6, V=0.0, T=1.0/290.0),  [-0.16, -0.12, -0.08, 0.24]),
            ("DMFT_2608",  p_slao,         dict(Wz=0.25, model="inter", U=0.32, J=0.32/6, T=1.0/420.0, Z_x=1/2.53, Z_z=1/3.29), [-0.40, -0.36, -0.32, 0.36]),
            ("ARPES_ren",  p_slao,         dict(Wz=0.35, model="inter", U=0.22, J=0.22/6, T=1.0/550.0, Z_x=1/3.5,  Z_z=1/5.0),  [-0.54, -0.50, -0.46, 0.46]),
        ]
        jobs_s6 = [dict(tag=(lbl, d), p=pp, delta_ez=d, Nx=48, Nz=16, compute_B1g=False, **kw)
                   for lbl, pp, kw, dlist in specs_s6 for d in dlist]
        res_s6 = list(ex.map(_worker_static, jobs_s6))

        print("\n[Suite 6] Converged Cross-Hamiltonian, U/V/T & DMFT/ARPES Robustness (48x48x16, bracketed peaks):", flush=True)
        for lbl, _, _, _ in specs_s6:
            rows = sorted([r for r in res_s6 if r["tag"][0] == lbl], key=lambda x: x["tag"][1])
            best = max(rows, key=lambda x: x["lam_A1g"])
            r_l2 = max(rows, key=lambda x: x["zeta"])
            ratio = r_l2["lam_A1g"] / best["lam_A1g"]
            idx_b = rows.index(best)
            print(f"  {lbl:10s} | Wz={best['Wz_eff']*1e3:5.1f} meV | OPT: A1g={best['lam_A1g']:.4f} at "
                  f"zeta={best['zeta']:+.2f}, f={best['f_kz']:.2f}, Eg=[{best['Eg_min']*1e3:+6.1f},{best['Eg_max']*1e3:+5.1f}] meV | "
                  f"L2(z={r_l2['zeta']:+.2f})/opt={ratio:.3f}")
            assert 0 < idx_b < len(rows) - 1, f"Robustness check {lbl} peak not bracketed: d={best['tag'][1]}"
            assert -0.75 <= best["zeta"] <= -0.45, f"Robustness check {lbl} peak zeta out of range: {best['zeta']}"
            assert ratio < 0.30, f"Robustness check {lbl} L2 suppression too weak: {ratio}"
            if lbl in ("DMFT_2608", "ARPES_ren"):
                assert -66.0 <= best["Eg_min"] * 1e3 <= -55.0
                assert 10.0 <= best["Eg_max"] * 1e3 <= 18.0

        # ------------------------------------------------------------------
        # SUITE 7: 3D Momentum-Mesh Convergence & Uncertainty Audit
        #          (24x24x12 -> 32x32x16 -> 48x48x16 -> 64x64x16 + Nz=24 check)
        # ------------------------------------------------------------------
        conv_pts = [
            ("DOP25_n295", p_25,   0.16, 0.00, 2.95),
            ("DOP25_n290", p_25,   0.16, 0.00, 2.90),
            ("DOP25_n285", p_25,   0.16, 0.00, 2.85),
            ("DOP25_n265", p_25,   0.16, 0.00, 2.65),
            ("DOP25_n260", p_25,   0.16, 0.00, 2.60),
            ("DOP20_n305", p_slao, 0.16, 0.00, 3.05),
            ("DOP20_n300", p_slao, 0.16, 0.00, 3.00),
            ("DOP20_n275", p_slao, 0.16, 0.00, 2.75),
            ("DOP24_n305", p_slao, 0.24, 0.00, 3.05),
            ("DOP24_n260", p_slao, 0.24, 0.00, 2.60),
            ("CF_OPT",     p_slao, 0.16, -0.12, 3.00),
            ("CF_L2",      p_slao, 0.16, +0.24, 3.00),
        ]
        jobs_s7 = []
        for lbl, pp, Wz, dez, nt in conv_pts:
            for Nx, Nz in [(24, 12), (32, 16), (64, 16)]:
                jobs_s7.append(dict(tag=(lbl, Nx, Nz), p=pp, Wz=Wz, model="inter", delta_ez=dez,
                                    n_target=nt, Nx=Nx, Nz=Nz, U=0.96, J=0.16, T=T, compute_B1g=False))
        for lbl, nt in [("DOP25_n285", 2.85), ("DOP25_n265", 2.65)]:
            for Nz_chk in (12, 24):
                jobs_s7.append(dict(tag=(lbl, 48, Nz_chk), p=p_25, Wz=0.16, model="inter",
                                    n_target=nt, Nx=48, Nz=Nz_chk, U=0.96, J=0.16, T=T, compute_B1g=False))
        res_s7 = list(ex.map(_worker_static, jobs_s7))

        c_map = {r["tag"]: r for r in res_s7}
        r48_lookup = {
            "DOP25_n295": d25_by_n[2.95], "DOP25_n290": d25_by_n[2.90], "DOP25_n285": d25_by_n[2.85],
            "DOP25_n265": d25_by_n[2.65], "DOP25_n260": d25_by_n[2.60],
            "DOP20_n305": d20_by_n[3.05], "DOP20_n300": d20_by_n[3.00], "DOP20_n275": d20_by_n[2.75],
            "DOP24_n305": d24_by_n[3.05], "DOP24_n260": d24_by_n[2.60],
            "CF_OPT": [r for r in rows_16 if abs(r["tag"][1] + 0.12) < 1e-6][0],
            "CF_L2":  r_l2_16,
        }
        print("\n[Suite 7] 3D Momentum-Mesh Convergence & Uncertainty Audit (24 -> 32 -> 48 -> 64):", flush=True)
        max_dlam_48_64 = 0.0
        max_dz_48_64 = 0.0
        for lbl, _, _, _, _ in conv_pts:
            r24 = c_map[(lbl, 24, 12)]
            r32 = c_map[(lbl, 32, 16)]
            r48 = r48_lookup[lbl]
            r64 = c_map[(lbl, 64, 16)]
            dl = abs(r64["lam_A1g"] - r48["lam_A1g"])
            dz = abs(r64["zeta"] - r48["zeta"])
            max_dlam_48_64 = max(max_dlam_48_64, dl)
            max_dz_48_64 = max(max_dz_48_64, dz)
            print(f"  {lbl:10s} | 24x12: {r24['lam_A1g']:.3f}(z={r24['zeta']:+.2f}) | "
                  f"32x16: {r32['lam_A1g']:.3f}(z={r32['zeta']:+.2f}) | "
                  f"48x16: {r48['lam_A1g']:.3f}(z={r48['zeta']:+.2f}) | "
                  f"64x16: {r64['lam_A1g']:.3f}(z={r64['zeta']:+.2f}) | |64-48|={dl:.3f}, dz={dz:.3f}")
        nz12_285 = abs(c_map[("DOP25_n285", 48, 12)]["lam_A1g"] - r48_lookup["DOP25_n285"]["lam_A1g"])
        nz24_285 = abs(c_map[("DOP25_n285", 48, 24)]["lam_A1g"] - r48_lookup["DOP25_n285"]["lam_A1g"])
        nz12_265 = abs(c_map[("DOP25_n265", 48, 12)]["lam_A1g"] - r48_lookup["DOP25_n265"]["lam_A1g"])
        nz24_265 = abs(c_map[("DOP25_n265", 48, 24)]["lam_A1g"] - r48_lookup["DOP25_n265"]["lam_A1g"])
        print(f"  Out-of-plane Nz convergence (48x48x[12,16,24]): n=2.85 max|diff|={max(nz12_285,nz24_285):.2e}, n=2.65 max|diff|={max(nz12_265,nz24_265):.2e}")
        print(f"  Max |lam(64)-lam(48)| = {max_dlam_48_64:.4f}, Max |zeta(64)-zeta(48)| = {max_dz_48_64:.4f}")
        assert max(nz12_285, nz24_285) < 1e-3 and max(nz12_265, nz24_265) < 1.5e-3, "Out-of-plane Nz not converged"
        assert max_dlam_48_64 < 0.07 and max_dz_48_64 < 0.03, "In-plane 48->64 convergence outside tolerance"
        # Confirm reviewer's exact 32x32x16 checkpoints are reproduced
        assert abs(c_map[("DOP25_n285", 32, 16)]["lam_A1g"] - 1.47) < 0.01
        assert abs(c_map[("DOP25_n265", 32, 16)]["lam_A1g"] - 1.28) < 0.01
        assert abs(c_map[("DOP25_n295", 32, 16)]["lam_A1g"] - 1.70) < 0.01
        # Confirm converged 64x64x16 ratios
        assert c_map[("CF_L2", 64, 16)]["lam_A1g"] / c_map[("CF_OPT", 64, 16)]["lam_A1g"] < 0.28
        assert c_map[("DOP25_n265", 64, 16)]["lam_A1g"] / c_map[("DOP25_n290", 64, 16)]["lam_A1g"] > 0.65

        # ------------------------------------------------------------------
        # SUITE 8: Exact 3D DOS Law & Smooth 3D Boltzmann Hall Sign Reversal
        # ------------------------------------------------------------------
        print("\n[Suite 8] Dense-Grid (192x192x16, T=20 meV) 3D DOS & Boltzmann Hall R_H:", flush=True)
        h_dez = list(ex.map(_worker_hall, [(p_slao, d) for d in [-0.24, -0.12, -0.06, 0.00, 0.08, 0.24, 0.36]]))
        D0 = h_dez[-1][1]["dos_g"]
        for d, h in h_dez:
            f_exact = 0.0 if h["zeta"] <= -1.0 else (1.0 if h["zeta"] >= 1.0 else float(np.arccos(-h["zeta"]) / np.pi))
            print(f"  d={d:+5.2f} | z={h['zeta']:+5.2f} | DOSg/D0={h['dos_g']/D0:.3f} (arccos/pi={f_exact:.3f}) | "
                  f"sxy_g={h['sxy_g']:+.4f} sxy_ab={h['sxy_ab']:+.4f} | RH={h['RH']:+.4f}")
        h_map = dict(h_dez)
        assert h_map[-0.12]["RH"] < -0.04 and h_map[0.00]["RH"] < 0.0
        assert h_map[0.24]["RH"] > +0.05 and h_map[0.36]["RH"] > +0.10
        assert abs(h_map[-0.12]["dos_g"] / D0 - np.arccos(0.69) / np.pi) < 0.06

    print("\n" + "=" * 84)
    print(f"ALL 8 VERIFICATION SUITES PASSED IN {time.time() - t_start:.1f}s (exit 0)")
    print("=" * 84)


if __name__ == "__main__":
    main()
