#!/usr/bin/env python3
"""
Self-contained verification script for Physics Commons PC-008691 (PC-8691):
"gamma-band configuration that maximizes Tc in strained La1.5Pr1.5Ni2O7 films"

Dependencies: Python 3 standard library, numpy, scipy ONLY (no numba, no network).
Reproduces and verifies all 8 quantitative result suites in SOLUTION.md:
  Suite 1: Composite Gauss-Legendre chi0(0,0) vs exact analytic Lindhard formula
  Suite 2: 2D benchmark reproduction of Ryee et al., PRL 135, 236003 (2025) [arXiv:2506.21480]
  Suite 3: 3D kz-bandwidth scaling & full L1-L2 Lifshitz phase diagram (SLAO -2.0%)
  Suite 4: Full dynamic Matsubara-frequency 3D matrix-RPA linearized Eliashberg verification
  Suite 5: Physical tuning knobs: epitaxial strain (Ryee Table S1) & carrier/oxygen doping
  Suite 6: Cross-Hamiltonian (diag, Wang 2604.02191, Gu 2306.07275 BCT), U/J/V/T & DMFT/ARPES robustness
  Suite 7: 3D momentum-mesh convergence (24x24x12 vs 32x32x16)
  Suite 8: Exact 3D DOS relation N_gamma(EF)/D0 = (1/pi)*arccos(-zeta) & 3D Boltzmann Hall R_H
"""
import os
os.environ.setdefault("OMP_NUM_THREADS", "2")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "2")
os.environ.setdefault("MKL_NUM_THREADS", "2")

import time
import multiprocessing
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from numpy.polynomial.legendre import leggauss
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
        fxy = (1.0 - bct_eta) * np.cos(0.5 * kx) * np.cos(0.5 * ky) + bct_eta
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
    return brentq(lambda mu: occ(mu) - n_target, evals.min() - 1.0, evals.max() + 1.0, xtol=1e-11)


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


def make_tau_quad(beta, n_panel=12):
    if beta / 2.0 > 35.0:
        edges_half = [0.0, 0.5, 2.5, 12.0, 35.0, beta / 2.0]
    elif beta / 2.0 > 12.0:
        edges_half = [0.0, 0.5, 2.5, 12.0, beta / 2.0]
    else:
        edges_half = [0.0, 0.05 * beta, 0.18 * beta, 0.5 * beta]
    x, w = leggauss(n_panel)
    taus, wts = [], []
    for a, b in zip(edges_half[:-1], edges_half[1:]):
        taus.append(0.5 * (b - a) * x + 0.5 * (b + a))
        wts.append(0.5 * (b - a) * w)
    th, wh = np.concatenate(taus), np.concatenate(wts)
    return np.concatenate([th, beta - th[::-1]]), np.concatenate([wh, wh[::-1]])


def compute_chi0_3d(xi, evecs, T, M_b=1, n_panel=12):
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


def project_3d_k(D, sector="A1g"):
    D = 0.5 * (D + np.swapaxes(D, -1, -2))
    S = np.array([-1.0, 1.0, -1.0, 1.0])
    D_mir = np.transpose(D, (1, 0, 2, 3, 4)) * (S[None, None, None, :, None] * S[None, None, None, None, :])
    D = 0.5 * (D + (1.0 if sector == "A1g" else -1.0) * D_mir)
    Nx, Ny, Nz = D.shape[:3]
    ix, iy, iz = (-np.arange(Nx)) % Nx, (-np.arange(Ny)) % Ny, (-np.arange(Nz)) % Nz
    D = 0.5 * (D + D[ix])
    D = 0.5 * (D + D[:, iy])
    P = [2, 3, 0, 1]
    return 0.5 * (D + D[:, :, iz][:, :, :, P][:, :, :, :, P])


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
# 2. 3D Matrix-RPA Solvers (Static-Vertex Exact-Matsubara-Summed & Full Dynamic)
# ==============================================================================
def solve_rpa_3d_static(p, Wz=0.0, model="inter", delta_ez=0.0,
                        bct_sz24=0.0, bct_sz22=0.0, bct_eta=1.0,
                        U=0.96, J=0.16, V=0.0, T=1.0 / 140.0,
                        Nx=24, Nz=12, n_target=3.0, Z_x=1.0, Z_z=1.0):
    Ny = Nx
    kxs = np.linspace(0, 2.0 * np.pi, Nx, endpoint=False)
    kzs = np.linspace(0, 2.0 * np.pi, Nz, endpoint=False)
    kx, ky, kz = np.meshgrid(kxs, kxs, kzs, indexing="ij")

    H = build_H_3d(p, kx, ky, kz, Wz=Wz, model=model, delta_ez=delta_ez,
                   bct_sz24=bct_sz24, bct_sz22=bct_sz22, bct_eta=bct_eta)
    if Z_x != 1.0 or Z_z != 1.0:
        sz = np.sqrt(np.array([Z_x, Z_z, Z_x, Z_z]))
        H = H * (sz[None, None, None, :, None] * sz[None, None, None, None, :])
    evals, evecs = np.linalg.eigh(H)
    mu = find_mu(evals, n_target, T)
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
    dos_gamma = float(np.mean(df[..., 0]))

    chi0 = compute_chi0_3d(xi, evecs, T, M_b=1, n_panel=12)[0]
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
    Vmat = (1.5 * Gsp + 0.5 * Gch)[None, None, None] \
           + 3.0 * np.einsum("ab,xyzbc,cd->xyzad", Gsp, chi_sp, Gsp, optimize=True) \
           - 1.0 * np.einsum("ab,xyzbc,cd->xyzad", Gch, chi_ch, Gch, optimize=True)
    Gam_s = Vmat.reshape(Nx, Ny, Nz, 4, 4, 4, 4)

    # 3D Janus BCS diagnostic (bonding/antibonding d_{z^2} decomposition)
    Gam_ba = np.einsum("ab,xyzbc,dc->xyzad", A2_BA, Vmat, A2_BA).reshape(Nx, Ny, Nz, 4, 4, 4, 4)
    Vpb_zp = float(np.mean(Gam_ba[:, :, :, 1, 1, 1, 1].real))
    Vpb_zm = float(np.mean(Gam_ba[:, :, :, 3, 3, 3, 3].real))
    Vpf_pm = float(np.mean(Gam_ba[:, :, :, 1, 3, 3, 1].real))
    Vpf_mp = float(np.mean(Gam_ba[:, :, :, 3, 1, 1, 3].real))

    f = 1.0 / (np.exp(np.clip(xi / T, -500.0, 500.0)) + 1.0)
    sum_xi = xi[..., :, None] + xi[..., None, :]
    num = 1.0 - f[..., :, None] - f[..., None, :]
    lim = (1.0 / T) * f[..., :, None] * (1.0 - f[..., :, None])
    K_band = np.where(np.abs(sum_xi) < 1e-8, lim,
                      np.divide(num, sum_xi, out=np.zeros_like(num), where=np.abs(sum_xi) >= 1e-8))

    evecs_ba = np.einsum("ia,xyzab->xyzib", A_BA, evecs)
    w_zp = np.abs(evecs_ba[:, :, :, 1, :]) ** 2
    w_zm = np.abs(evecs_ba[:, :, :, 3, :]) ** 2
    K_diag = np.diagonal(K_band, axis1=-2, axis2=-1)
    chip_zp = float(0.5 * np.mean(np.sum(K_diag * w_zp ** 2, axis=-1)))
    chip_zm = float(0.5 * np.mean(np.sum(K_diag * w_zm ** 2, axis=-1)))
    l_pb_p, l_pb_m = Vpb_zp * chip_zp, Vpb_zm * chip_zm
    l_pf_pm, l_pf_mp = Vpf_pm * chip_zm, Vpf_mp * chip_zp
    disc = (l_pb_p + l_pb_m) ** 2 + 4.0 * (l_pf_pm * l_pf_mp - l_pb_p * l_pb_m)
    lam_bcs = float(0.5 * (-(l_pb_p + l_pb_m) + np.sqrt(max(0.0, disc))))

    Gam_r = np.fft.fftn(Gam_s, axes=(0, 1, 2))
    Ntot = Nx * Ny * Nz
    Gam_r_mat = np.transpose(Gam_r, (0, 1, 2, 3, 6, 4, 5)).reshape(Ntot, 16, 16)
    dim = Ntot * 16

    def solve_sec(sector):
        def mv(v):
            D = project_3d_k(v.reshape(Nx, Ny, Nz, 4, 4), sector=sector)
            D_band = np.einsum("xyzia,xyzij,xyzjb->xyzab", evecs.conj(), D, evecs, optimize=True)
            F = np.einsum("xyzia,xyzab,xyzjb->xyzij", evecs, K_band * D_band, evecs.conj(), optimize=True)
            F_r = np.fft.fftn(F, axes=(0, 1, 2)).reshape(Ntot, 16, 1)
            R_r = (Gam_r_mat @ F_r).reshape(Nx, Ny, Nz, 4, 4)
            R = (-1.0 / (2.0 * Ntot)) * np.fft.ifftn(R_r, axes=(0, 1, 2))
            return project_3d_k(R, sector=sector).reshape(dim)

        op = LinearOperator((dim, dim), matvec=mv, dtype=np.complex128)
        v0 = np.zeros((Nx, Ny, Nz, 4, 4), dtype=np.complex128)
        if sector == "A1g":
            v0[..., 1, 3] = 1.0; v0[..., 3, 1] = 1.0
        else:
            df_k = np.cos(kx) - np.cos(ky)
            v0[..., 1, 1] = df_k; v0[..., 3, 3] = df_k
        v0 = project_3d_k(v0, sector=sector).reshape(dim)
        vals, _ = eigs(op, k=2, which="LR", v0=v0, tol=1e-5, ncv=12, maxiter=80)
        return float(np.max(vals.real))

    return dict(Eg_min=Eg_min, Eg_mid=Eg_mid, Eg_max=Eg_max, Wz_eff=Wz_eff,
                zeta=zeta, f_kz=f_kz, dos_gamma=dos_gamma, stoner=stoner,
                lam_A1g=solve_sec("A1g"), lam_B1g=solve_sec("B1g"), lam_bcs=lam_bcs,
                Vpb=Vpb_zp, Vpf=Vpf_pm, chip_zp=chip_zp)


def solve_rpa_3d_dynamic(p, Wz=0.16, model="inter", delta_ez=0.0,
                         U=0.96, J=0.16, V=0.0, T=1.0 / 140.0,
                         Nx=16, Nz=8, Nwf=20, n_target=3.0, n_panel=10):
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
    chi0_q = compute_chi0_3d(xi, evecs, T, M_b=M_b, n_panel=n_panel)
    Gsp, Gch = build_vertices(U, J, V)
    I16 = np.eye(16, dtype=np.complex128)
    stoner = float(np.max(np.linalg.eigvals(chi0_q[0] @ Gsp).real))

    chi_sp = np.linalg.solve(I16 - chi0_q @ Gsp, chi0_q)
    chi_ch = np.linalg.solve(I16 + chi0_q @ Gch, chi0_q)
    Gam_stat = (1.5 * Gsp + 0.5 * Gch).reshape(4, 4, 4, 4)
    Vdyn = 3.0 * np.einsum("ab,mxyzbc,cd->mxyzad", Gsp, chi_sp, Gsp, optimize=True) \
           - 1.0 * np.einsum("ab,mxyzbc,cd->mxyzad", Gch, chi_ch, Gch, optimize=True)
    Gam_dyn = np.transpose(Vdyn.reshape(M_b, Nx, Ny, Nz, 4, 4, 4, 4), (0, 1, 2, 3, 4, 7, 5, 6)).reshape(M_b, Nx, Ny, Nz, 16, 16)
    del chi_sp, chi_ch, Vdyn

    ix, iy, iz = (-np.arange(Nx)) % Nx, (-np.arange(Ny)) % Ny, (-np.arange(Nz)) % Nz
    Lf = 4 * Nwf
    Gam_pad = np.zeros((Lf, Nx, Ny, Nz, 16, 16), dtype=np.complex64)
    Gam_pad[:M_b] = Gam_dyn.astype(np.complex64)
    Gam_pad[Lf - (M_b - 1):] = Gam_dyn[1:][::-1][:, ix][:, :, iy][:, :, :, iz].conj().astype(np.complex64)
    del Gam_dyn
    Ntot = Nx * Ny * Nz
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
    return dict(delta_ez=delta_ez, Eg_min=Eg_min, Eg_max=Eg_max, zeta=zeta, f_kz=f_kz,
                stoner=stoner, lam_A1g=lam_A1g, lam_B1g=lam_B1g, gap_aniso=gap_aniso)


def _worker_static(kw):
    os.environ["OMP_NUM_THREADS"] = "2"
    os.environ["OPENBLAS_NUM_THREADS"] = "2"
    tag = kw.pop("tag")
    res = solve_rpa_3d_static(**kw)
    res["tag"] = tag
    return res


def _worker_dynamic(kw):
    os.environ["OMP_NUM_THREADS"] = "2"
    os.environ["OPENBLAS_NUM_THREADS"] = "2"
    return solve_rpa_3d_dynamic(**kw)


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
    n_workers = min(12, os.cpu_count() or 1)
    ctx = multiprocessing.get_context("spawn")

    print("=" * 78, flush=True)
    print("PC-008691 VERIFICATION SUITE — 3D gamma-Band Lifshitz Topology & Pairing", flush=True)
    print("=" * 78, flush=True)

    # ------------------------------------------------------------------
    # SUITE 1: Exactness of composite Gauss-Legendre chi0(0,0) vs analytic Lindhard
    # ------------------------------------------------------------------
    kxs = np.linspace(0, 2.0 * np.pi, 16, endpoint=False)
    kx, ky, kz = np.meshgrid(kxs, kxs, np.array([0.0]), indexing="ij")
    H = build_H_3d(p_slao, kx, ky, kz, Wz=0.0, model="inter")
    ev, Uv = np.linalg.eigh(H)
    T = 1.0 / 140.0
    mu = find_mu(ev, 3.0, T)
    xi = ev - mu
    chi0_gl = compute_chi0_3d(xi, Uv, T, M_b=1, n_panel=12)[0, 0, 0, 0]
    # Exact analytic Lindhard formula at q=0, iv=0
    f = 1.0 / (np.exp(np.clip(xi / T, -500.0, 500.0)) + 1.0)
    dE = xi[..., :, None] - xi[..., None, :]
    df_dE = -f * (1.0 - f) / T
    L = np.where(np.abs(dE) < 1e-10, df_dE[..., :, None],
                 np.divide(f[..., :, None] - f[..., None, :], dE, out=np.zeros_like(dE), where=np.abs(dE) >= 1e-10))
    chi0_exact = -np.einsum("xyzao,xyzco,xyzdn,xyzbn,xyzon->abcd",
                            Uv, Uv.conj(), Uv, Uv.conj(), L, optimize=True).reshape(16, 16) / (16 * 16)
    err_chi0 = float(np.max(np.abs(chi0_gl - chi0_exact)))
    print(f"\n[Suite 1] Composite GL chi0(0,0) vs exact Lindhard max error: {err_chi0:.3e}")
    assert err_chi0 < 1e-12, f"chi0 quadrature error too large: {err_chi0}"

    # ------------------------------------------------------------------
    # SUITE 2: 2D Ryee et al. (PRL 135, 236003, 2025) benchmark reproduction
    # ------------------------------------------------------------------
    eps_2d = [-3.0, -2.5, -2.25, -2.0, -1.5, -1.0, 0.0, 1.0]
    jobs_s2 = [dict(tag=eps, p=RYEE_TABLE[eps], Wz=0.0, model="inter", Nx=24, Nz=1, U=0.96, J=0.16, T=T)
               for eps in eps_2d]
    with ProcessPoolExecutor(max_workers=n_workers, mp_context=ctx) as ex:
        res_s2 = list(ex.map(_worker_static, jobs_s2))
    print("\n[Suite 2] 2D Benchmark (Ryee et al. PRL 135, 236003, 2025 Table S1):")
    for r in res_s2:
        sym = "s_pm(A1g)" if r["lam_A1g"] >= r["lam_B1g"] else "d_x2-y2(B1g)"
        print(f"  eps={r['tag']:+5.2f}% | Eg={r['Eg_mid']:+.4f} eV | St={r['stoner']:.3f} | "
              f"A1g={r['lam_A1g']:.4f} B1g={r['lam_B1g']:.4f} [{sym}]")
    best_2d = max(res_s2, key=lambda x: x["lam_A1g"])
    r_0pct = [r for r in res_s2 if r["tag"] == 0.0][0]
    assert best_2d["tag"] == -2.25, f"2D peak expected at -2.25%, got {best_2d['tag']}"
    assert r_0pct["lam_B1g"] > r_0pct["lam_A1g"], "Expected d_{x2-y2} > s_pm at 0.0% strain in 2D"

    # ------------------------------------------------------------------
    # SUITE 3: 3D Wz scaling & full L1-L2 phase diagram at SLAO (-2.0%)
    # ------------------------------------------------------------------
    Wz_specs = {
        0.00: [-0.15, -0.10, -0.06, -0.03, 0.00, 0.10],
        0.06: [-0.15, -0.10, -0.08, -0.06, -0.03, 0.05, 0.10],
        0.12: [-0.18, -0.15, -0.12, -0.10, -0.08, 0.00, 0.16, 0.28],
        0.16: [-0.26, -0.22, -0.18, -0.15, -0.12, -0.10, -0.08, -0.03, 0.00, 0.05, 0.10, 0.16, 0.22, 0.28, 0.36, 0.46],
        0.22: [-0.22, -0.18, -0.15, -0.12, -0.10, 0.00, 0.28, 0.36],
        0.30: [-0.26, -0.22, -0.18, -0.15, -0.12, 0.00, 0.46],
    }
    Wz_list = list(Wz_specs.keys())
    jobs_s3 = [dict(tag=(Wz, d), p=p_slao, Wz=Wz, model="inter",
                    delta_ez=d, Nx=24, Nz=(1 if Wz == 0.0 else 12), U=0.96, J=0.16, T=T)
               for Wz, dlist in Wz_specs.items() for d in dlist]
    with ProcessPoolExecutor(max_workers=n_workers, mp_context=ctx) as ex:
        res_s3 = list(ex.map(_worker_static, jobs_s3))

    print("\n[Suite 3] 3D Wz-Scaling Across L1 (zeta=-1) and L2 (zeta=+1) at SLAO (-2.0%):", flush=True)
    peak_lams = []
    for Wz in Wz_list:
        rows = sorted([r for r in res_s3 if abs(r["tag"][0] - Wz) < 1e-6], key=lambda x: x["Eg_mid"])
        best = max(rows, key=lambda x: x["lam_A1g"])
        peak_lams.append(best["lam_A1g"])
        if Wz == 0.0:
            print(f"  Wz=0.00 eV (2D) | PEAK: A1g={best['lam_A1g']:.4f} at Eg={best['Eg_mid']:+.4f} eV")
        else:
            r_L1 = min(rows, key=lambda x: abs(x["zeta"] + 1.0))
            r_L2 = min(rows, key=lambda x: abs(x["zeta"] - 1.0))
            ratio = r_L2["lam_A1g"] / best["lam_A1g"]
            print(f"  Wz={Wz:.2f} eV | PEAK: A1g={best['lam_A1g']:.4f} at zeta={best['zeta']:+.2f}, f_kz={best['f_kz']:.2f} "
                  f"(Eg=[{best['Eg_min']:+.3f},{best['Eg_max']:+.3f}]) | L1({r_L1['zeta']:+.2f})={r_L1['lam_A1g']:.4f} | "
                  f"L2({r_L2['zeta']:+.2f})={r_L2['lam_A1g']:.4f} (L2/opt={ratio:.3f})")
            assert -0.90 < best["zeta"] < -0.10, f"Peak zeta not in lower closed pocket for Wz={Wz}: {best['zeta']}"
            assert 0.20 <= best["f_kz"] <= 0.45, f"Peak f_kz out of range for Wz={Wz}: {best['f_kz']}"
            if Wz >= 0.12:
                assert ratio < 0.30, f"Expected strong L2 suppression (<0.30) at Wz={Wz}, got {ratio}"
    for a, b in zip(peak_lams[:-1], peak_lams[1:]):
        assert a > b, f"Expected monotonic suppression of peak lambda with Wz: {peak_lams}"

    rows_16 = sorted([r for r in res_s3 if abs(r["tag"][0] - 0.16) < 1e-6], key=lambda x: x["Eg_mid"])
    print("\n  Detail at Wz = 0.16 eV (Microscopic 3D Janus Decomposition):")
    for r in rows_16:
        reg = "SUB " if r["Eg_max"] < 0 else ("OPEN" if r["Eg_min"] > 0 else "CLSD")
        print(f"    d={r['tag'][1]:+5.2f} | Eg=[{r['Eg_min']:+.4f},{r['Eg_max']:+.4f}] z={r['zeta']:+5.2f} f={r['f_kz']:.2f} | "
              f"A1g={r['lam_A1g']:.4f} B1g={r['lam_B1g']:.4f} BCS={r['lam_bcs']:.4f} | "
              f"Vpb={r['Vpb']:.3f} Vpf={r['Vpf']:.3f} cp+={r['chip_zp']:.3f} | {reg}")
    r_opt16 = max(rows_16, key=lambda x: x["lam_A1g"])
    r_l2_16 = min(rows_16, key=lambda x: abs(x["zeta"] - 1.0))
    r_op_16 = rows_16[-1]
    assert r_l2_16["Vpb"] / r_opt16["Vpb"] > 1.75, "Expected >1.75x pair-breaking surge from OPT to L2"
    assert r_l2_16["Vpf"] < r_opt16["Vpf"], "Expected pair-forming drop from OPT to L2"
    assert abs(r_opt16["lam_bcs"] - r_opt16["lam_A1g"]) / r_opt16["lam_A1g"] < 0.10, "3D BCS-Janus mismatch at OPT"
    assert r_op_16["lam_B1g"] > r_op_16["lam_A1g"], "Expected B1g > A1g deep inside open cylinder"

    # ------------------------------------------------------------------
    # SUITE 4: Full Dynamic Matsubara-Frequency 3D Linearized Eliashberg
    # ------------------------------------------------------------------
    dez_dyn = [-0.22, -0.16, -0.12, -0.04, 0.08, 0.28, 0.50]
    jobs_s4 = [dict(p=p_slao, Wz=0.16, model="inter", delta_ez=d, U=0.96, J=0.16, T=T,
                    Nx=16, Nz=8, Nwf=18, n_panel=8) for d in dez_dyn]
    with ProcessPoolExecutor(max_workers=min(4, n_workers), mp_context=ctx) as ex:
        res_s4 = list(ex.map(_worker_dynamic, jobs_s4))
    print("\n[Suite 4] Exact Full Dynamic Matsubara-Frequency 3D Eliashberg (Wz=0.16 eV, 16x16x8, Nwf=18):", flush=True)
    for r in res_s4:
        reg = "SUB " if r["Eg_max"] < 0 else ("OPEN" if r["Eg_min"] > 0 else "CLSD")
        print(f"  d={r['delta_ez']:+5.2f} | z={r['zeta']:+5.2f} f={r['f_kz']:.2f} | St={r['stoner']:.3f} | "
              f"A1g_dyn={r['lam_A1g']:.4f} B1g_dyn={r['lam_B1g']:.4f} | kz_aniso={r['gap_aniso']:.3f} | {reg}", flush=True)
    best_dyn = max(res_s4, key=lambda x: x["lam_A1g"])
    r_dyn_l1 = [r for r in res_s4 if r["delta_ez"] == -0.16][0]
    r_dyn_l2 = [r for r in res_s4 if r["delta_ez"] == 0.28][0]
    r_dyn_op = [r for r in res_s4 if r["delta_ez"] == 0.50][0]
    assert -0.90 < best_dyn["zeta"] < 0.0, f"Dynamic 3D peak not in lower closed pocket: {best_dyn['zeta']}"
    assert best_dyn["lam_A1g"] > r_dyn_l1["lam_A1g"], "Dynamic 3D interior closed pocket should beat L1"
    assert r_dyn_l2["lam_A1g"] / best_dyn["lam_A1g"] < 0.45, "Dynamic 3D should show strong suppression at L2"
    assert r_dyn_op["lam_B1g"] > r_dyn_op["lam_A1g"], "Dynamic 3D should switch to B1g deep in open cylinder"
    assert best_dyn["gap_aniso"] < 1.08 and r_dyn_l2["gap_aniso"] > 1.25, "Expected kz gap anisotropy jump at L2"

    # ------------------------------------------------------------------
    # SUITE 5: Physical Tuning Knobs (Epitaxial Strain & Carrier Doping)
    # ------------------------------------------------------------------
    eps_s5 = [-3.0, -2.75, -2.5, -2.25, -2.0, -1.5, -1.0, 0.0]
    jobs_s5 = [dict(tag=("STRAIN", eps), p=interp_ryee_params(eps), Wz=0.16, model="inter",
                    Nx=24, Nz=12, U=0.96, J=0.16, T=T) for eps in eps_s5]
    for nt in [3.20, 3.15, 3.10, 3.00, 2.90, 2.80, 2.70, 2.60]:
        jobs_s5.append(dict(tag=("DOP20_W16", nt), p=p_slao, Wz=0.16, model="inter",
                            n_target=nt, Nx=24, Nz=12, U=0.96, J=0.16, T=T))
        jobs_s5.append(dict(tag=("DOP20_W24", nt), p=p_slao, Wz=0.24, model="inter",
                            n_target=nt, Nx=24, Nz=12, U=0.96, J=0.16, T=T))
    for nt in [3.10, 3.00, 2.90, 2.85, 2.70, 2.60]:
        jobs_s5.append(dict(tag=("DOP25_W16", nt), p=RYEE_TABLE[-2.50], Wz=0.16, model="inter",
                            n_target=nt, Nx=24, Nz=12, U=0.96, J=0.16, T=T))
    with ProcessPoolExecutor(max_workers=n_workers, mp_context=ctx) as ex:
        res_s5 = list(ex.map(_worker_static, jobs_s5))

    st_rows = [r for r in res_s5 if r["tag"][0] == "STRAIN"]
    best_st = max(st_rows, key=lambda x: x["lam_A1g"])
    print("\n[Suite 5] Physical Tuning Knobs (Strain & Carrier/Oxygen Doping):")
    print("  Epitaxial strain (Wz=0.16 eV): " + ", ".join(
        f"{r['tag'][1]:+.2f}%:{r['lam_A1g']:.3f}(z={r['zeta']:+.2f})" for r in st_rows))
    assert best_st["tag"][1] == -2.50, f"Expected 3D strain peak at -2.50%, got {best_st['tag'][1]}"
    for key in ["DOP20_W16", "DOP20_W24", "DOP25_W16"]:
        rows = sorted([r for r in res_s5 if r["tag"][0] == key], key=lambda x: 3.0 - x["tag"][1])
        best = max(rows, key=lambda x: x["lam_A1g"])
        r_open = rows[-1]
        print(f"  {key:9s} | PEAK: A1g={best['lam_A1g']:.4f} at x_h={3.0-best['tag'][1]:+.2f}, z={best['zeta']:+.2f}, "
              f"f={best['f_kz']:.2f} | OPEN(x_h={3.0-r_open['tag'][1]:+.2f}, z={r_open['zeta']:+.2f}): A1g={r_open['lam_A1g']:.4f}")
        assert -1.0 < best["zeta"] < 1.0, f"Doping peak for {key} should remain inside closed 3D pocket!"
        assert r_open["lam_A1g"] < 0.60 * best["lam_A1g"], f"Expected collapse in open cylinder for {key}"

    # ------------------------------------------------------------------
    # SUITE 6: Cross-Hamiltonian, U/J/V/T & DMFT/ARPES Renormalization Robustness
    # ------------------------------------------------------------------
    jobs_s6 = []
    specs_s6 = [
        ("diag_Wz16",  p_slao,         dict(Wz=0.16, model="diag", U=0.96, J=0.16, V=0.0,  T=T),           [-0.18, -0.12, -0.04, 0.24]),
        ("Wang2604",   WANG_2604_SLAO, dict(Wz=0.16, model="inter", U=0.90, J=0.15, V=0.0, T=T),           [-0.08,  0.00,  0.06, 0.36]),
        ("Gu_BCT_0.5", p_slao,         dict(Wz=0.0,  model="bct", bct_sz24=-0.031, bct_sz22=-0.006, bct_eta=0.5, U=0.96, J=0.16, T=T), [-0.22, -0.12, 0.00, 0.30]),
        ("U0.85",      p_slao,         dict(Wz=0.16, model="inter", U=0.85, J=0.85/6, V=0.0, T=T),         [-0.18, -0.12, 0.24]),
        ("V0.10U",     p_slao,         dict(Wz=0.16, model="inter", U=0.90, J=0.15, V=0.09, T=T),          [-0.18, -0.12, 0.24]),
        ("T40K",       p_slao,         dict(Wz=0.16, model="inter", U=0.88, J=0.88/6, V=0.0, T=1.0/290.0), [-0.18, -0.12, 0.24]),
        ("DMFT_2608",  p_slao,         dict(Wz=0.25, model="inter", U=0.32, J=0.32/6, T=1.0/420.0, Z_x=1/2.53, Z_z=1/3.29), [-0.50, -0.42, -0.36, -0.30, 0.36]),
        ("ARPES_ren",  p_slao,         dict(Wz=0.35, model="inter", U=0.22, J=0.22/6, T=1.0/550.0, Z_x=1/3.5,  Z_z=1/5.0),  [-0.60, -0.50, -0.42, 0.46]),
    ]
    for lbl, pp, kw, dlist in specs_s6:
        for d in dlist:
            jobs_s6.append(dict(tag=(lbl, d), p=pp, delta_ez=d, Nx=24, Nz=12, **kw))
    with ProcessPoolExecutor(max_workers=n_workers, mp_context=ctx) as ex:
        res_s6 = list(ex.map(_worker_static, jobs_s6))

    print("\n[Suite 6] Cross-Hamiltonian, Interaction & DMFT/ARPES Renormalization Robustness:", flush=True)
    for lbl, _, _, _ in specs_s6:
        rows = [r for r in res_s6 if r["tag"][0] == lbl]
        best = max(rows, key=lambda x: x["lam_A1g"])
        r_l2 = max(rows, key=lambda x: x["zeta"])
        ratio = r_l2["lam_A1g"] / best["lam_A1g"]
        print(f"  {lbl:10s} | Wz={best['Wz_eff']*1e3:5.1f} meV | PEAK: A1g={best['lam_A1g']:.4f} at "
              f"zeta={best['zeta']:+.2f}, f={best['f_kz']:.2f}, Eg=[{best['Eg_min']*1e3:+6.1f},{best['Eg_max']*1e3:+5.1f}] meV | "
              f"L2/opt={ratio:.3f}", flush=True)
        assert -0.75 <= best["zeta"] <= -0.35, f"Robustness check {lbl} peak zeta out of range: {best['zeta']}"
        assert ratio < 0.28, f"Robustness check {lbl} L2 suppression too weak: {ratio}"
        if lbl in ("DMFT_2608", "ARPES_ren"):
            assert -65.0 <= best["Eg_min"] * 1e3 <= -50.0, f"{lbl} Eg_min={best['Eg_min']*1e3:.1f} meV out of ARPES window"
            assert 10.0 <= best["Eg_max"] * 1e3 <= 25.0, f"{lbl} Eg_max={best['Eg_max']*1e3:.1f} meV out of ARPES window"

    # ------------------------------------------------------------------
    # SUITE 7: 3D Mesh Convergence (24x24x12 vs 32x32x16)
    # ------------------------------------------------------------------
    conv_pts = [("SUB", -0.22), ("OPT", -0.12), ("MID", 0.00), ("L2", 0.24)]
    jobs_s7 = [dict(tag=lbl, p=p_slao, Wz=0.16, model="inter", delta_ez=d, Nx=32, Nz=16, U=0.96, J=0.16, T=T)
               for lbl, d in conv_pts]
    with ProcessPoolExecutor(max_workers=min(4, n_workers), mp_context=ctx) as ex:
        res_s7 = list(ex.map(_worker_static, jobs_s7))
    print("\n[Suite 7] 3D Momentum-Mesh Convergence (24x24x12 vs 32x32x16 at Wz=0.16 eV):", flush=True)
    m32 = {r["tag"]: r for r in res_s7}
    for lbl, d in conv_pts:
        r24 = min(rows_16, key=lambda x: abs(x["tag"][1] - d))
        r32 = m32[lbl]
        print(f"  {lbl:4s} (d={d:+5.2f}): [24x12] A1g={r24['lam_A1g']:.4f} | [32x16] A1g={r32['lam_A1g']:.4f} (St={r32['stoner']:.3f})")
    assert m32["OPT"]["lam_A1g"] > m32["SUB"]["lam_A1g"] and m32["OPT"]["lam_A1g"] > m32["MID"]["lam_A1g"]
    assert m32["L2"]["lam_A1g"] / m32["OPT"]["lam_A1g"] < 0.25

    # ------------------------------------------------------------------
    # SUITE 8: Exact 3D DOS Law & Smooth 3D Boltzmann Hall Sign Reversal
    # ------------------------------------------------------------------
    print("\n[Suite 8] Dense-Grid (192x192x16, T=20 meV) 3D DOS & Boltzmann Hall R_H:")
    h_dez = [(d, compute_smooth_hall(p_slao, Wz=0.16, dez=d, Nx=192, Nz=16, T=0.020))
             for d in [-0.24, -0.12, -0.06, 0.00, 0.08, 0.24, 0.36]]
    D0 = h_dez[-1][1]["dos_g"]
    for d, h in h_dez:
        f_exact = 0.0 if h["zeta"] <= -1.0 else (1.0 if h["zeta"] >= 1.0 else float(np.arccos(-h["zeta"]) / np.pi))
        print(f"  d={d:+5.2f} | z={h['zeta']:+5.2f} | DOSg/D0={h['dos_g']/D0:.3f} (arccos/pi={f_exact:.3f}) | "
              f"sxy_g={h['sxy_g']:+.4f} sxy_ab={h['sxy_ab']:+.4f} | RH={h['RH']:+.4f}")
    h_map = dict(h_dez)
    assert h_map[-0.12]["RH"] < -0.04 and h_map[0.00]["RH"] < 0.0, "Expected RH < 0 in lower closed 3D pocket"
    assert h_map[0.24]["RH"] > +0.05 and h_map[0.36]["RH"] > +0.10, "Expected RH > 0 at L2 and open cylinder"
    assert abs(h_map[-0.12]["dos_g"] / D0 - np.arccos(0.69) / np.pi) < 0.06, "3D DOS arccos law check failed"

    print("\n" + "=" * 78)
    print(f"ALL 8 VERIFICATION SUITES PASSED IN {time.time() - t_start:.1f}s (exit 0)")
    print("=" * 78)


if __name__ == "__main__":
    main()
