#!/usr/bin/env python3
"""
Verification script for PC-002232 (PC-2232, issue #11694 revision):
  Microscopic origin of quadratic normal-state resistivity in dilute SrTiO3.

Dependencies: Python 3 stdlib, numpy, scipy ONLY (no numba, no network).
Recomputes from scratch every quantitative bound, closed-form identity,
convergence test, and parameter-sensitivity table reported in SOLUTION.md
and CHANGES.md:
  - Pillar 1: Conditional Kohler variational upper bound R_max(n,T) and
              R_0(n,T) on both published DFT 3-band t2g tight-binding models
              (1912.01509 Table 1; 2210.05753 Eqs. 1-8) across all 35 samples
              of Lin-Fauque-Behnia (1508.07812 Table S1), including full
              inter-band impurity lifetime ratio 1:x:x sensitivity sweep
              (x = 0.03..100 on N=36 and N=48 meshes), exact x_crit, and
              thermal band populations (assuming T-independent tau_i).
  - Pillar 2: Full-quantum 2TO solution across all 5 observables:
              (a) Exact closed-form equipartition Wiedemann-Franz theorem and
                  energy-relaxation rate, plus first-principles audit of
                  Covey & Maslov (arXiv:2604.19037 MT Eqs. 5-14; SM Eqs. 3-151),
                  Allen (1987) DA cross-check, and BG-limit alpha=79.1 check;
              (b) Exact finite-(T/E_F) (arbitrary degeneracy) quantum 2TO DC
                  resistivity with physical w0(n,T);
              (c) Exact closed-form damped-TO1 (gamma_TO > 0) low-T T^4 rate
                  with independent unapproximated spectral-function check;
              (d) Exact T=0 and finite-T Holstein-Allen 2TO optical scattering;
              (e) Convention-independent canonical coupling gamma_n^{2TO}
                  transport-SC-hardening triangle & exact 3D BZ pairing integral.
  - Pillar 3: Parameter-free transport audit of ab initio generalized Rashba
              1-TO coupling (2210.05753) and Toyozawa-Frohlich LO1/LO2/LO3
              scattering (1903.08394 Appendix; audit of 2110.03710).
  - Pillar 4: Exact algebraic lattice-reactance & multiband-Drude extended-Drude
              inversion theorems (Theorems A, B, C) and full 5-sample audit of
              the p=0.39-0.72 optical Gurzhi anomaly in 2402.18767 (using
              strained STO/LSAT soft-mode data from 1511.04521), explicitly
              reporting overshoots (60.7%-197.9%) and all p_el < 1 cases.
"""

import time
import numpy as np
from scipy import integrate, optimize

t_start = time.time()

# Physical constants (CODATA 2018)
E_CHG = 1.602176634e-19       # C
HBAR = 1.054571817e-34        # J s
KB = 1.380649e-23             # J / K
M0 = 9.1093837015e-31         # kg
EPS0 = 8.8541878128e-12       # F / m
MEV_TO_K = E_CHG * 1e-3 / KB  # 11.60451812 K / meV
THZ_TO_MEV = 4.135667696      # meV / THz
PI_KB_SQ = (np.pi * 1.0 / MEV_TO_K) ** 2  # 0.0732929 meV^2 / K^2

# Published SrTiO3 material parameters
A0 = 3.905e-10                # m (cubic lattice constant)
S_TO = 6.6e3                  # m/s (Yamada & Shirane 1969; KMY 2007.14947)
OMEGA0_MEV = 194.4            # meV (KMY 2007.14947 LST plasma scale)
EPS_INF = 5.5                 # high-frequency permittivity (1912.01509)


def safe_x_over_sinh(z):
    az = np.abs(z)
    z_safe = np.where(az > 1e-6, z, 1.0)
    return np.where(az > 1e-6, z_safe / np.sinh(z_safe), 1.0 - z**2 / 6.0)


# =============================================================================
# PILLAR 1: CONDITIONAL KOHLER VARIATIONAL UPPER BOUND
# =============================================================================
LFB_SAMPLES = [
    ("STO-d", 2.40e17, 0.85, 19.3,   5.87,    2.74e-3, 2142),
    ("STO-d", 3.20e17, 0.97, 15.8,   5.75,    1.66e-3, 3464),
    ("STO-d", 4.10e17, 1.14, 10.0,   2.54,    1.21e-3, 2099),
    ("STO-d", 5.90e17, 1.40, 6.13,   1.86,    1.28e-3, 1453),
    ("STO-d", 6.30e17, 1.46, 5.80,   1.84,    8.22e-4, 2238),
    ("STO-d", 7.90e17, 1.74, 4.70,   1.65,    5.76e-4, 2865),
    ("STO-d", 8.30e17, 1.77, 4.45,   1.42,    5.68e-4, 2500),
    ("STO-d", 1.17e18, 1.93, 3.20,   1.10,    5.01e-4, 2196),
    ("STO-d", 1.27e18, 2.01, 3.19,   1.05,    4.41e-4, 2381),
    ("STO-d", 1.40e18, 2.13, 2.64,   0.868,   4.07e-4, 2133),
    ("STO-d", 1.55e18, 2.19, 2.37,   0.837,   5.43e-4, 1541),
    ("STO-d", 2.60e18, 2.89, 1.53,   0.490,   2.59e-4, 1892),
    ("STO-d", 3.20e18, 3.12, 1.29,   0.402,   2.53e-4, 1589),
    ("STO-d", 4.50e18, 3.48, 1.12,   0.326,   2.22e-4, 1468),
    ("STO-d", 5.40e18, 3.69, 0.915,  0.258,   2.18e-4, 1183),
    ("STO-d", 8.30e18, 4.30, 0.620,  0.171,   1.89e-4, 905),
    ("STO-d", 9.60e18, 4.48, 0.518,  0.141,   4.31e-4, 327),
    ("STO-d", 1.06e19, 4.62, 0.540,  0.132,   2.30e-4, 574),
    ("STO-d", 1.24e19, 4.90, 0.412,  0.117,   3.05e-4, 384),
    ("STO-d", 1.70e19, 5.51, 0.300,  0.0775,  1.98e-4, 391),
    ("STO-d", 2.90e19, 7.23, 0.210,  0.0391,  1.66e-4, 236),
    ("STO-d", 3.50e19, 8.13, 0.148,  0.0275,  1.75e-4, 157),
    ("STO-d", 1.14e20, 16.68,0.067,  0.0109,  2.48e-4, 44),
    ("NbSTO", 1.60e18, 2.24, 2.02,   0.964,   1.00e-4, 9640),
    ("NbSTO", 6.20e18, 3.81, 0.800,  0.200,   8.38e-5, 2387),
    ("NbSTO", 2.02e19, 6.13, 0.270,  0.0616,  7.93e-5, 777),
    ("NbSTO", 2.96e19, 7.29, 0.170,  0.0385,  1.28e-4, 301),
    ("NbSTO", 3.05e19, 7.39, 0.175,  0.0405,  1.15e-4, 352),
    ("NbSTO", 3.98e19, 10.28,0.132,  0.0252,  4.90e-5, 514),
    ("NbSTO", 1.88e20, 25.25,0.0438, 6.07e-3, 5.30e-5, 115),
    ("NbSTO", 1.95e20, 26.70,0.0430, 5.99e-3, 5.10e-5, 117),
    ("NbSTO", 2.10e20, 27.98,0.0470, 6.60e-3, 7.10e-5, 93),
    ("NbSTO", 2.60e20, 32.62,0.0380, 5.17e-3, 1.09e-4, 47),
    ("LaSTO", 3.81e20, 43.17,0.0203, 2.76e-3, 1.34e-4, 21),
    ("LaSTO", 3.93e20, 44.33,0.0235, 3.13e-3, 1.21e-4, 26),
]


def bands_vel_GRF(kx, ky, kz, mass_renorm=2.0):
    """3-band t2g tight-binding model from 1912.01509 Table 1 (van der Marel 2011)."""
    t1 = 615.0 / mass_renorm
    t2 = 35.0 / mass_renorm
    xi = 19.3 / mass_renorm
    Delta = -2.2 / mass_renorm
    sx = 4.0 * np.sin(0.5 * kx) ** 2
    sy = 4.0 * np.sin(0.5 * ky) ** 2
    sz = 4.0 * np.sin(0.5 * kz) ** 2
    shape = np.broadcast(kx, ky, kz).shape
    H = np.zeros(shape + (3, 3), dtype=np.complex128)
    H[..., 0, 0] = t1 * (sy + sz) + t2 * sx + Delta
    H[..., 1, 1] = t1 * (sx + sz) + t2 * sy + Delta
    H[..., 2, 2] = t1 * (sx + sy) + t2 * sz - 2.0 * Delta
    H[..., 0, 1] = -0.5j * xi; H[..., 1, 0] = +0.5j * xi
    H[..., 0, 2] = +0.5 * xi;  H[..., 2, 0] = +0.5 * xi
    H[..., 1, 2] = +0.5j * xi; H[..., 2, 1] = -0.5j * xi
    evals, evecs = np.linalg.eigh(H)
    dsx, dsy, dsz = 2.0 * np.sin(kx), 2.0 * np.sin(ky), 2.0 * np.sin(kz)
    dHx = np.stack([t2 * dsx, t1 * dsx, t1 * dsx], axis=-1)
    dHz = np.stack([t1 * dsz, t1 * dsz, t2 * dsz], axis=-1)
    prob = np.abs(evecs) ** 2
    vx = np.einsum("...ob,...o->...b", prob, dHx)
    vz = np.einsum("...ob,...o->...b", prob, dHz)
    return evals, vx, vz


def bands_vel_GTBL(kx, ky, kz, mass_renorm=2.0):
    """6-band spin-orbital t2g model from 2210.05753 Eqs. 1-8 (PBEsol+SOC+AFD)."""
    t1 = 451.0 / mass_renorm
    t2 = 40.0 / mass_renorm
    t3 = 111.0 / mass_renorm
    t4 = 27.0 / mass_renorm
    xi = (28.0 / 3.0) / mass_renorm
    Delta = 17.7 / mass_renorm
    cx, cy, cz = np.cos(kx), np.cos(ky), np.cos(kz)
    sx, sy, sz = np.sin(kx), np.sin(ky), np.sin(kz)
    c0 = 4.0 * t1 + 2.0 * t2 + 4.0 * t3
    txx = -2.0 * t1 * (cy + cz) - 2.0 * t2 * cx - 4.0 * t3 * cy * cz + c0
    tyy = -2.0 * t1 * (cx + cz) - 2.0 * t2 * cy - 4.0 * t3 * cx * cz + c0
    tzz = -2.0 * t1 * (cx + cy) - 2.0 * t2 * cz - 4.0 * t3 * cx * cy + c0 + Delta
    txy, txz, tyz = -4.0 * t4 * sx * sy, -4.0 * t4 * sx * sz, -4.0 * t4 * sy * sz
    shape = np.broadcast(kx, ky, kz).shape
    H = np.zeros(shape + (6, 6), dtype=np.complex128)
    for s0 in (0, 3):
        H[..., s0 + 0, s0 + 0] = txx
        H[..., s0 + 1, s0 + 1] = tyy
        H[..., s0 + 2, s0 + 2] = tzz
        H[..., s0 + 0, s0 + 1] = txy; H[..., s0 + 1, s0 + 0] = txy
        H[..., s0 + 0, s0 + 2] = txz; H[..., s0 + 2, s0 + 0] = txz
        H[..., s0 + 1, s0 + 2] = tyz; H[..., s0 + 2, s0 + 1] = tyz
    H[..., 0, 1] += +1j * xi; H[..., 1, 0] += -1j * xi
    H[..., 3, 4] += -1j * xi; H[..., 4, 3] += +1j * xi
    H[..., 1, 5] += +1j * xi; H[..., 5, 1] += -1j * xi
    H[..., 2, 4] += -1j * xi; H[..., 4, 2] += +1j * xi
    H[..., 0, 5] += -xi;      H[..., 5, 0] += -xi
    H[..., 2, 3] += +xi;      H[..., 3, 2] += +xi
    evals6, evecs6 = np.linalg.eigh(H)
    dHx = np.zeros(shape + (3, 3), dtype=np.float64)
    dHx[..., 0, 0] = 2.0 * t2 * sx
    dHx[..., 1, 1] = 2.0 * t1 * sx + 4.0 * t3 * sx * cz
    dHx[..., 2, 2] = 2.0 * t1 * sx + 4.0 * t3 * sx * cy
    dHx[..., 0, 1] = -4.0 * t4 * cx * sy; dHx[..., 1, 0] = dHx[..., 0, 1]
    dHx[..., 0, 2] = -4.0 * t4 * cx * sz; dHx[..., 2, 0] = dHx[..., 0, 2]
    dHz = np.zeros(shape + (3, 3), dtype=np.float64)
    dHz[..., 0, 0] = 2.0 * t1 * sz + 4.0 * t3 * cy * sz
    dHz[..., 1, 1] = 2.0 * t1 * sz + 4.0 * t3 * cx * sz
    dHz[..., 2, 2] = 2.0 * t2 * sz
    dHz[..., 0, 2] = -4.0 * t4 * sx * cz; dHz[..., 2, 0] = dHz[..., 0, 2]
    dHz[..., 1, 2] = -4.0 * t4 * sy * cz; dHz[..., 2, 1] = dHz[..., 1, 2]
    U_up, U_dn = evecs6[..., 0:3, :], evecs6[..., 3:6, :]
    vx6 = np.real(
        np.einsum("...ib,...ij,...jb->...b", np.conj(U_up), dHx, U_up)
        + np.einsum("...ib,...ij,...jb->...b", np.conj(U_dn), dHx, U_dn)
    )
    vz6 = np.real(
        np.einsum("...ib,...ij,...jb->...b", np.conj(U_up), dHz, U_up)
        + np.einsum("...ib,...ij,...jb->...b", np.conj(U_dn), dHz, U_dn)
    )
    return (
        0.5 * (evals6[..., 0::2] + evals6[..., 1::2]),
        0.5 * (vx6[..., 0::2] + vx6[..., 1::2]),
        0.5 * (vz6[..., 0::2] + vz6[..., 1::2]),
    )


def build_bz_mesh(model_fn, N=48, mass_renorm=2.0):
    """3-panel full-octant [0, pi]^3 Gauss-Legendre mesh resolving both dilute core and outer lobes."""
    n1 = N // 2
    n2 = (3 * N) // 8
    n3 = N - n1 - n2
    g1, w1 = np.polynomial.legendre.leggauss(n1)
    u1, du1 = 0.5 * (g1 + 1.0), 0.5 * w1
    k1, wk1 = 0.55 * (u1 ** 1.6), 0.55 * 1.6 * (u1 ** 0.6) * du1

    g2, w2 = np.polynomial.legendre.leggauss(n2)
    k2 = 0.55 + 0.5 * (1.85 - 0.55) * (g2 + 1.0)
    wk2 = 0.5 * (1.85 - 0.55) * w2

    g3, w3 = np.polynomial.legendre.leggauss(n3)
    k3 = 1.85 + 0.5 * (np.pi - 1.85) * (g3 + 1.0)
    wk3 = 0.5 * (np.pi - 1.85) * w3

    ks = np.concatenate([k1, k2, k3])
    wks = np.concatenate([wk1, wk2, wk3])
    KX, KY, KZ = np.meshgrid(ks, ks, ks, indexing="ij")
    W3 = np.meshgrid(wks, wks, wks, indexing="ij")
    W = W3[0] * W3[1] * W3[2]
    evals, vx, vz = model_fn(KX, KY, KZ, mass_renorm=mass_renorm)
    e0 = model_fn(np.array(0.0), np.array(0.0), np.array(0.0), mass_renorm=mass_renorm)[0][0]
    evals = evals - e0
    vol_fac = 8.0 * 2.0 / ((2.0 * np.pi) ** 3 * A0 ** 3) * 1e-6
    return KX, KY, KZ, W * vol_fac, evals, vx, vz


def solve_mu_and_band_moments(KX, KZ, W, evals, vx, vz, n_target, T_K):
    """Solve mu(n, T) once and return per-band moments for rapid exact 1:x:x sweeps."""
    T_meV = T_K / MEV_TO_K
    def n_of_mu(mu):
        f = 1.0 / (np.exp(np.clip((evals - mu) / T_meV, -80.0, 80.0)) + 1.0)
        return np.sum(W[..., None] * f) - n_target
    mu = optimize.brentq(n_of_mu, -80.0, 200.0, xtol=1e-9)
    f = 1.0 / (np.exp(np.clip((evals - mu) / T_meV, -80.0, 80.0)) + 1.0)
    df = W[..., None] * f * (1.0 - f) / T_meV
    v2_b = np.sum(df * vx**2, axis=(0, 1, 2))
    k2_b = np.sum(df * (KX[..., None] ** 2), axis=(0, 1, 2))
    kv_b = np.sum(df * KX[..., None] * vx, axis=(0, 1, 2))
    n_b = np.sum(W[..., None] * f, axis=(0, 1, 2))
    return mu, v2_b, k2_b, kv_b, n_b


def eval_kohler(KX, KZ, W, evals, vx, vz, n_target, T_K, tau_mode="const", band_tau=(1.0, 1.0, 1.0)):
    T_meV = T_K / MEV_TO_K
    def n_of_mu(mu):
        f = 1.0 / (np.exp(np.clip((evals - mu) / T_meV, -80.0, 80.0)) + 1.0)
        return np.sum(W[..., None] * f) - n_target
    mu = optimize.brentq(n_of_mu, -80.0, 200.0, xtol=1e-9)
    f = 1.0 / (np.exp(np.clip((evals - mu) / T_meV, -80.0, 80.0)) + 1.0)
    df = W[..., None] * f * (1.0 - f) / T_meV
    if tau_mode == "const":
        tau = np.ones_like(evals)
    elif tau_mode == "BH":
        tau = np.maximum(evals, 1e-3) ** 1.5
    elif tau_mode == "band":
        tau = np.broadcast_to(np.array(band_tau)[None, None, None, :], evals.shape)
    else:
        raise ValueError(tau_mode)
    sig0_x = np.sum(df * vx**2 * tau)
    num_x = np.sum(df * (KX[..., None]**2) / tau)
    den_x = np.sum(df * KX[..., None] * vx)
    Rx = sig0_x * num_x / (den_x**2)
    sig0_z = np.sum(df * vz**2 * tau)
    num_z = np.sum(df * (KZ[..., None]**2) / tau)
    den_z = np.sum(df * KZ[..., None] * vz)
    Rz = sig0_z * num_z / (den_z**2)
    return mu, Rx, Rz, 1.0 / sig0_x, num_x / (den_x**2)


def run_pillar1():
    print("=" * 78)
    print("PILLAR 1: CONDITIONAL KOHLER VARIATIONAL BOUND (35 STO SAMPLES)")
    print("=" * 78)
    # 1a. Verify Gamma splittings of Model A (1912.01509) and Model B (2210.05753)
    eA0 = bands_vel_GRF(np.array(0.0), np.array(0.0), np.array(0.0), 2.0)[0]
    eB0_raw = bands_vel_GTBL(np.array(0.0), np.array(0.0), np.array(0.0), 1.0)[0]
    eB0_ren = bands_vel_GTBL(np.array(0.0), np.array(0.0), np.array(0.0), 2.0)[0]
    assert np.allclose(eB0_raw - eB0_raw[0], [0.0, 9.00361, 36.69639], atol=1e-3)
    print(f"Model A (1912.01509, m*/m_th=2) Gamma edges [meV]: {(eA0 - eA0[0]).round(3)} (23.5 K, 182.8 K)")
    print(f"Model B (2210.05753, bare DFT)  Gamma edges [meV]: {(eB0_raw - eB0_raw[0]).round(3)} (exact Eqs. 16-18)")
    print(f"Model B (2210.05753, m*/m_th=2) Gamma edges [meV]: {(eB0_ren - eB0_ren[0]).round(3)} (52.2 K, 212.9 K)")

    # 1b. Grid convergence check (N = 28, 40, 52) on Model A
    conv_vals = []
    for N in (28, 40, 52):
        KX, KY, KZ, W, ev, vx, vz = build_bz_mesh(bands_vel_GRF, N=N)
        _, Rx1, Rz1, _, rh1 = eval_kohler(KX, KZ, W, ev, vx, vz, 1.60e18, 40.0, "const")
        _, _, _, r01, _ = eval_kohler(KX, KZ, W, ev, vx, vz, 1.60e18, 4.0, "const")
        _, Rx2, _, _, rh2 = eval_kohler(KX, KZ, W, ev, vx, vz, 1.88e20, 40.0, "const")
        _, _, _, r02, _ = eval_kohler(KX, KZ, W, ev, vx, vz, 1.88e20, 14.6, "const")
        conv_vals.append((N, Rx1, rh1 / r01, Rx2, rh2 / r02))
        print(f"  Grid N={N:2d}: n=1.60e18 Rm={Rx1:.5f} R0={rh1/r01:.5f} | n=1.88e20 Rm={Rx2:.5f} R0={rh2/r02:.5f}")
    assert abs(conv_vals[1][1] - conv_vals[2][1]) / conv_vals[2][1] < 1e-3
    assert abs(conv_vals[1][2] - conv_vals[2][2]) / conv_vals[2][2] < 1e-2
    assert abs(conv_vals[1][3] - conv_vals[2][3]) / conv_vals[2][3] < 1e-3
    assert abs(conv_vals[1][4] - conv_vals[2][4]) / conv_vals[2][4] < 1e-2

    # Production N=48 meshes for Models A and B, plus N=36 on Model A to match reviewer mesh check
    KX_A36, _, KZ_A36, W_A36, ev_A36, vx_A36, vz_A36 = build_bz_mesh(bands_vel_GRF, N=36)
    KX_A, KY_A, KZ_A, W_A, ev_A, vx_A, vz_A = build_bz_mesh(bands_vel_GRF, N=48)
    KX_B, KY_B, KZ_B, W_B, ev_B, vx_B, vz_B = build_bz_mesh(bands_vel_GTBL, N=48)

    # Umklapp energy thresholds
    eU_cub_A = bands_vel_GRF(np.array(np.pi / 2), np.array(0.0), np.array(0.0), 2.0)[0][0] - eA0[0]
    eU_afd_A = bands_vel_GRF(np.array(np.pi / 4), np.array(np.pi / 4), np.array(np.pi / 4), 2.0)[0][0] - eA0[0]
    eB0_2 = eB0_ren[0]
    eU_cub_B = bands_vel_GTBL(np.array(np.pi / 2), np.array(0.0), np.array(0.0), 2.0)[0][0] - eB0_2
    print(f"Umklapp thresholds (m*/m_th=2): Model A E(G_cub/4)={eU_cub_A:.2f} meV ({eU_cub_A*MEV_TO_K:.0f} K), "
          f"E(G_AFD/4)={eU_afd_A:.1f} meV; Model B E(G_cub/4)={eU_cub_B:.2f} meV ({eU_cub_B*MEV_TO_K:.0f} K)")

    # 1c. Baseline constant-tau_i and Brooks-Herring evaluation (assuming T-independent tau_i)
    n_viol_const_A, n_viol_const_B, n_viol_BH, n_viol_1b = 0, 0, 0, 0
    max_viol = 0.0
    key_rows = []
    # Precompute band moments for fast exact 1:x:x sweeps across all 35 samples
    moments_A36, moments_A48, moments_B48 = [], [], []
    for ser, n_cm3, EF_exp, A_exp, r300, r2K, rrr in LFB_SAMPLES:
        TF_K = EF_exp * MEV_TO_K
        T_ref = max(4.0, 0.05 * TF_K)
        ratio_exp = 1.0 + A_exp * (40.0**2 - 4.0) / (r2K * 1e6)

        mA36_ref = solve_mu_and_band_moments(KX_A36, KZ_A36, W_A36, ev_A36, vx_A36, vz_A36, n_cm3, T_ref)
        mA36_40  = solve_mu_and_band_moments(KX_A36, KZ_A36, W_A36, ev_A36, vx_A36, vz_A36, n_cm3, 40.0)
        moments_A36.append((n_cm3, ratio_exp, mA36_ref, mA36_40))

        mA_ref = solve_mu_and_band_moments(KX_A, KZ_A, W_A, ev_A, vx_A, vz_A, n_cm3, T_ref)
        mA_40  = solve_mu_and_band_moments(KX_A, KZ_A, W_A, ev_A, vx_A, vz_A, n_cm3, 40.0)
        moments_A48.append((n_cm3, ratio_exp, mA_ref, mA_40))

        mB_ref = solve_mu_and_band_moments(KX_B, KZ_B, W_B, ev_B, vx_B, vz_B, n_cm3, T_ref)
        mB_40  = solve_mu_and_band_moments(KX_B, KZ_B, W_B, ev_B, vx_B, vz_B, n_cm3, 40.0)
        moments_B48.append((n_cm3, ratio_exp, mB_ref, mB_40))

        muA_ref = mA_ref[0]
        r0A_c = 1.0 / np.sum(mA_ref[1])
        RxA40 = np.sum(mA_40[1]) * np.sum(mA_40[2]) / (np.sum(mA_40[3]) ** 2)
        R0_A_c = (np.sum(mA_40[2]) / (np.sum(mA_40[3]) ** 2)) / r0A_c

        _, _, _, r0A_bh, _ = eval_kohler(KX_A, KZ_A, W_A, ev_A, vx_A, vz_A, n_cm3, T_ref, "BH")
        _, RxA40_bh, _, _, rhA40_bh = eval_kohler(KX_A, KZ_A, W_A, ev_A, vx_A, vz_A, n_cm3, 40.0, "BH")
        R0_A_bh = rhA40_bh / r0A_bh

        r0B_c = 1.0 / np.sum(mB_ref[1])
        RxB40 = np.sum(mB_40[1]) * np.sum(mB_40[2]) / (np.sum(mB_40[3]) ** 2)
        R0_B_c = (np.sum(mB_40[2]) / (np.sum(mB_40[3]) ** 2)) / r0B_c

        mask_fs = ev_A[..., 0] <= muA_ref
        kmax_fs = np.max(np.sqrt(KX_A[mask_fs]**2 + KY_A[mask_fs]**2 + KZ_A[mask_fs]**2)) if np.any(mask_fs) else 0.0
        k_ratio_afd = kmax_fs / (np.sqrt(3.0) * np.pi / 4.0)

        viol_A = ratio_exp / max(RxA40, R0_A_c)
        if viol_A > 1.0:
            n_viol_const_A += 1
        if ratio_exp > max(RxB40, R0_B_c):
            n_viol_const_B += 1
        if ratio_exp > max(RxA40_bh, R0_A_bh):
            n_viol_BH += 1
        if n_cm3 <= 1.2e18 and viol_A > 1.0:
            n_viol_1b += 1
        max_viol = max(max_viol, viol_A)
        if n_cm3 in (2.40e17, 4.10e17, 8.30e17, 1.17e18, 1.60e18, 6.20e18, 3.98e19, 1.88e20):
            key_rows.append((ser, n_cm3, TF_K, k_ratio_afd, ratio_exp, RxA40, R0_A_c, R0_A_bh, RxA40_bh, RxB40, viol_A))

    print("\nRepresentative samples at T = 40 K (T-independent tau_i; constant & Brooks-Herring):")
    print(f"{'Ser':5s} {'n(cm^-3)':>9s} {'TF(K)':>6s} {'kF/U_AFD':>8s} | {'exp':>6s} | {'A:Rm':>6s} {'A:R0':>6s} {'A:R0BH':>6s} {'A:RmBH':>6s} | {'B:Rm':>6s} | {'Viol':>6s}")
    for row in key_rows:
        print(f"{row[0]:5s} {row[1]:9.2e} {row[2]:6.1f} {row[3]:8.3f} | {row[4]:6.2f} | {row[5]:6.3f} {row[6]:6.3f} {row[7]:6.3f} {row[8]:6.3f} | {row[9]:6.3f} | {row[10]:5.2f}x")
    print(f"Constant-tau_i violations at T=40K: {n_viol_1b}/8 (T=0 single-band); {n_viol_const_A}/35 (Model A), "
          f"{n_viol_const_B}/35 (Model B), {n_viol_BH}/35 (unscreened BH R_max); peak={max_viol:.2f}x.")
    assert n_viol_1b == 8 and n_viol_const_A == 21 and n_viol_const_B == 21 and n_viol_BH == 20

    # 1d. Inter-band impurity lifetime ratio 1:x:x sensitivity sweep (Request 1!)
    def eval_ratio_bound(m_ref, m_40, x):
        tau = np.array([1.0, x, x])
        sig0_ref = np.sum(m_ref[1] * tau)
        sig0_40 = np.sum(m_40[1] * tau)
        num_40 = np.sum(m_40[2] / tau)
        den_40 = np.sum(m_40[3])
        Rm = sig0_40 * num_40 / (den_40 ** 2)
        R0 = sig0_ref * num_40 / (den_40 ** 2)
        return Rm, R0

    # Cross-check cached moment formula against direct eval_kohler at x=10
    _, Rx_dir, _, _, rh_dir = eval_kohler(KX_A, KZ_A, W_A, ev_A, vx_A, vz_A, 1.60e18, 40.0, "band", (1.0, 10.0, 10.0))
    _, _, _, r0_dir, _ = eval_kohler(KX_A, KZ_A, W_A, ev_A, vx_A, vz_A, 1.60e18, 4.0, "band", (1.0, 10.0, 10.0))
    Rm_c, R0_c = eval_ratio_bound(moments_A48[23][2], moments_A48[23][3], 10.0)
    assert abs(Rm_c - Rx_dir) < 1e-12 and abs(R0_c - rh_dir / r0_dir) < 1e-12

    print("\nInter-band impurity lifetime ratio 1:x:x sweep at T = 40 K (max(R_max, R_0), T-independent tau_i):")
    x_grid = (0.03, 0.1, 0.3, 1.0, 3.0, 10.0, 30.0, 100.0)
    print(f"{'x=tau2,3/tau1':>13s} | {'A(N=36) all/1b':>15s} | {'A(N=48) all/1b (peak)':>22s} | {'B(N=48) all/1b (peak)':>22s}")
    counts_A36, counts_A48, counts_B48 = {}, {}, {}
    for x in x_grid:
        cA36 = [0, 0]
        cA48 = [0, 0, 0.0]
        cB48 = [0, 0, 0.0]
        for (n_c, rexp, mr, m40) in moments_A36:
            if rexp > max(eval_ratio_bound(mr, m40, x)):
                cA36[0] += 1
                if n_c <= 1.2e18: cA36[1] += 1
        for (n_c, rexp, mr, m40) in moments_A48:
            v = rexp / max(eval_ratio_bound(mr, m40, x))
            if v > 1.0:
                cA48[0] += 1
                if n_c <= 1.2e18: cA48[1] += 1
            cA48[2] = max(cA48[2], v)
        for (n_c, rexp, mr, m40) in moments_B48:
            v = rexp / max(eval_ratio_bound(mr, m40, x))
            if v > 1.0:
                cB48[0] += 1
                if n_c <= 1.2e18: cB48[1] += 1
            cB48[2] = max(cB48[2], v)
        counts_A36[x] = tuple(cA36)
        counts_A48[x] = (cA48[0], cA48[1])
        counts_B48[x] = (cB48[0], cB48[1])
        print(f"{x:13.2f} | {cA36[0]:2d}/35 ({cA36[1]}/8 1b) | {cA48[0]:2d}/35 ({cA48[1]}/8, {cA48[2]:5.2f}x) | {cB48[0]:2d}/35 ({cB48[1]}/8, {cB48[2]:5.2f}x)")

    # Assert exact reproduction of reviewer's sensitivity check on both N=36 and N=48
    assert [counts_A36[x][0] for x in (1.0, 3.0, 10.0, 30.0, 100.0)] == [21, 18, 11, 1, 0]
    assert [counts_A36[x][1] for x in (1.0, 3.0, 10.0, 30.0, 100.0)] == [8, 8, 7, 0, 0]
    assert [counts_A48[x][0] for x in (1.0, 3.0, 10.0, 30.0, 100.0)] == [21, 18, 11, 1, 0]
    assert [counts_A48[x][1] for x in (1.0, 3.0, 10.0, 30.0, 100.0)] == [8, 8, 7, 0, 0]

    # Exact critical lifetime contrast x_crit where violations vanish at T = 40 K
    for label, moms in [("Model A (N=48)", moments_A48), ("Model B (N=48)", moments_B48)]:
        xc_all = max(
            optimize.brentq(lambda x: rexp - max(eval_ratio_bound(mr, m40, x)), 1.0, 100.0)
            for (_, rexp, mr, m40) in moms if rexp > max(eval_ratio_bound(mr, m40, 1.0))
        )
        xc_1b = max(
            optimize.brentq(lambda x: rexp - max(eval_ratio_bound(mr, m40, x)), 1.0, 100.0)
            for (nc, rexp, mr, m40) in moms if nc <= 1.2e18 and rexp > max(eval_ratio_bound(mr, m40, 1.0))
        )
        print(f"  {label}: violations vanish above x_crit = {xc_all:.2f} (all 35; NbSTO 1.60e18), "
              f"x_crit = {xc_1b:.2f} (8 T=0 single-band samples).")

    # Thermal band populations at T=40 K and T=T_F explaining why x>1 relaxes T=0 single-band bounds
    print("\nThermal band-2/3 occupation & strictly degenerate (T <= T_F) sensitivity:")
    for ser, n_cm3, EF_exp, A_exp, r2K in [
        ("STO-d", 4.10e17, 1.14, 10.0,  1.21e-3),
        ("STO-d", 8.30e17, 1.77, 4.45,  5.68e-4),
        ("STO-d", 1.17e18, 1.93, 3.20,  5.01e-4),
        ("NbSTO", 1.60e18, 2.24, 2.02,  1.00e-4),
        ("NbSTO", 6.20e18, 3.81, 0.800, 8.38e-5),
        ("NbSTO", 3.98e19, 10.28,0.132, 4.90e-5),
    ]:
        TF_K = EF_exp * MEV_TO_K
        T_deg = min(TF_K, 50.0)
        ratio_deg = 1.0 + A_exp * (T_deg**2 - 4.0) / (r2K * 1e6)
        mA_d = solve_mu_and_band_moments(KX_A, KZ_A, W_A, ev_A, vx_A, vz_A, n_cm3, T_deg)
        mB_d = solve_mu_and_band_moments(KX_B, KZ_B, W_B, ev_B, vx_B, vz_B, n_cm3, T_deg)
        RxA = eval_ratio_bound(mA_d, mA_d, 1.0)[0]
        RxB = eval_ratio_bound(mB_d, mB_d, 1.0)[0]
        RxA3 = eval_ratio_bound(mA_d, mA_d, 3.0)[0]
        RxB10 = eval_ratio_bound(mB_d, mB_d, 10.0)[0]
        f2A = mA_d[4][1] / np.sum(mA_d[4])
        f2B = mB_d[4][1] / np.sum(mB_d[4])
        print(f"  {ser:5s} n={n_cm3:.2e} T={T_deg:4.1f}K: exp={ratio_deg:5.2f} | "
              f"A:Rm(1x)={RxA:.3f}, Rm(3x)={RxA3:.3f} (n2/n={100*f2A:4.1f}%) | "
              f"B:Rm(1x)={RxB:.3f}, Rm(10x)={RxB10:.3f} (n2/n={100*f2B:4.1f}%)")
        assert ratio_deg > RxA and ratio_deg > RxB
    # Report 40 K band-2 thermal population for T=0 single-band sample n=4.10e17
    f2_41_A40 = moments_A48[2][3][4][1] / np.sum(moments_A48[2][3][4])
    f2_41_B40 = moments_B48[2][3][4][1] / np.sum(moments_B48[2][3][4])
    print(f"  At T=40K, n=4.10e17 cm^-3 (T=0 single-band): thermal band-2 fraction n2/n = "
          f"{100*f2_41_A40:.1f}% (Model A) and {100*f2_41_B40:.1f}% (Model B).")


# =============================================================================
# PILLAR 2: FULL-QUANTUM 2TO SOLUTION ACROSS ALL 5 OBSERVABLES & TRIANGLE
# =============================================================================
def exact_2to_rates_deg(z_BG, eta, Nx=36, Nm=20, Np=70):
    gx, wx = np.polynomial.legendre.leggauss(Nx)
    x_arr = 0.5 * z_BG * (gx + 1.0)
    wx_arr = 0.5 * z_BG * wx
    gm, wm = np.polynomial.legendre.leggauss(Nm)
    t_m = 0.5 * (gm + 1.0)
    wt_m = 0.5 * wm
    gp, wp = np.polynomial.legendre.leggauss(Np)

    I_el, I_th, I_vert = 0.0, 0.0, 0.0
    for ix, x in enumerate(x_arr):
        m = 0.5 * x * t_m[:, None]
        vmin = np.log(1e-9 * max(x, 1e-6))
        vmax = np.log(45.0 + x + eta)
        v = 0.5 * (vmax - vmin) * gp[None, :] + 0.5 * (vmax + vmin)
        wv = 0.5 * (vmax - vmin) * wp[None, :]
        dp = np.exp(v)
        p = 0.5 * x + dp
        y, u, yu = p + m, p - m, p**2 - m**2
        e1, e2 = np.sqrt(eta**2 + y**2), np.sqrt(eta**2 + u**2)
        cos12 = np.where(yu > 1e-30, (x**2 - 2.0 * (p**2 + m**2)) / (2.0 * np.maximum(yu, 1e-30)), -1.0)
        pol = 1.0 + cos12**2
        wp_v, wm_v = e1 + e2, e1 - e2

        def safe_k(a, b, w):
            aw = np.abs(w)
            aw_s = np.where(aw > 1e-6, aw, 1.0)
            a_s = np.where(a > 1e-6, a, 1.0)
            b_s = np.where(b > 1e-6, b, 1.0)
            fac_w = np.where(aw > 1e-6, aw_s / (-np.expm1(-aw_s)), 1.0 + 0.5 * aw + aw**2 / 12.0)
            fac_1 = np.where(a > 1e-6, 1.0 / (-np.expm1(-a_s)), 1.0 / np.maximum(a, 1e-30))
            fac_2 = np.where(b > 1e-6, 1.0 / (-np.expm1(-b_s)), 1.0 / np.maximum(b, 1e-30))
            return 2.0 * np.exp(-0.5 * (a + b + aw)) * fac_w * fac_1 * fac_2

        Kp, Km = safe_k(e1, e2, wp_v), safe_k(e1, e2, wm_v)
        jac = 2.0 * (yu / (e1 * e2)) * pol * dp
        w2d = wt_m[:, None] * wv
        I_el += wx_arr[ix] * (x**3) * np.sum(w2d * jac * (Kp + Km))
        val_hor = np.sum(w2d * jac * (Kp * (1.0 - wp_v**2 / (2.0 * np.pi**2)) + Km * (1.0 - wm_v**2 / (2.0 * np.pi**2))))
        val_v = np.sum(w2d * jac * (Kp * wp_v**2 + Km * wm_v**2))
        I_th += wx_arr[ix] * (x**3) * val_hor + wx_arr[ix] * x * (3.0 * z_BG**2 / (4.0 * np.pi**2)) * val_v
        I_vert += wx_arr[ix] * x * (3.0 * z_BG**2 / (4.0 * np.pi**2)) * val_v
    pref = 1.0 / (np.pi**2 * z_BG**3)
    return pref * I_el, pref * I_th, pref * I_vert


def eval_cm_eq142_spheroidal(z_BG, pol_mode="true", Nx=40, Nm=26, Np=70):
    """Evaluate Covey & Maslov SM Eq. (142) integral J_+, J_- directly in prolate spheroidal coords."""
    gx, wx = np.polynomial.legendre.leggauss(Nx)
    x_arr, wx_arr = 0.5 * z_BG * (gx + 1.0), 0.5 * z_BG * wx
    gm, wm = np.polynomial.legendre.leggauss(Nm)
    gp, wp = np.polynomial.legendre.leggauss(Np)
    Jp, Jm = 0.0, 0.0
    for ix, x in enumerate(x_arr):
        m = 0.5 * x * gm[:, None]
        wm_s = 0.5 * x * wm[:, None]
        vmin, vmax = np.log(1e-9 * max(x, 1e-6)), np.log(45.0 + x)
        v = 0.5 * (vmax - vmin) * gp[None, :] + 0.5 * (vmax + vmin)
        wv = 0.5 * (vmax - vmin) * wp[None, :]
        dp = np.exp(v)
        p = 0.5 * x + dp
        y, r = p + m, p - m
        if pol_mode == "true":
            c12 = (x**2 - 2.0 * (p**2 + m**2)) / (2.0 * y * r)
            pol = 1.0 + c12**2
        else:
            txy = (x**2 + 4.0 * p * m) / (2.0 * x * y)
            pol = 1.0 + txy**2

        def bfac(a, b, w):
            aw = np.maximum(w, 1e-30)
            a_s = np.where(a > 1e-6, a, 1.0)
            b_s = np.where(b > 1e-6, b, 1.0)
            w_s = np.where(aw > 1e-6, aw, 1.0)
            fa = np.where(a > 1e-6, 1.0 / (-np.expm1(-a_s)), 1.0 / np.maximum(a, 1e-30))
            fb = np.where(b > 1e-6, 1.0 / (-np.expm1(-b_s)), 1.0 / np.maximum(b, 1e-30))
            fw = np.where(aw > 1e-6, aw / (-np.expm1(-w_s)), 1.0 + 0.5 * aw)
            return np.exp(-0.5 * (a + b + aw)) * fa * fb * fw * aw**2

        tp = bfac(y, r, 2.0 * p)
        tm = bfac(y, r, 2.0 * np.abs(m))
        w2 = wm_s * wv * 2.0 * dp
        Jp += wx_arr[ix] * np.sum(w2 * pol * tp)
        Jm += wx_arr[ix] * np.sum(w2 * pol * tm)
    return Jp, Jm


def exact_2to_nondeg_R_el(n_cm3, mr, T_K, w0_K, Nx=24, Nm=14, Np=44):
    n = n_cm3 * 1e6
    m = mr * M0
    kF = (3.0 * np.pi**2 * n) ** (1.0 / 3.0)
    EF_K = (HBAR**2 * kF**2 / (2.0 * m)) / KB
    TBG = 2.0 * HBAR * S_TO * kF / KB
    z_n = TBG / T_K
    eta = w0_K / T_K
    lam_s = (m * S_TO**2) / (KB * T_K)

    target = (2.0 / 3.0) * (EF_K / T_K) ** 1.5
    def F_half(y):
        if y < -30.0:
            return 0.5 * np.sqrt(np.pi) * np.exp(y)
        val, _ = integrate.quad(
            lambda t: np.sqrt(t) / (np.exp(np.clip(t - y, -100.0, 100.0)) + 1.0),
            0.0, max(y + 35.0, 35.0), epsabs=1e-10, epsrel=1e-10
        )
        return val
    y_cl = np.log(target / (0.5 * np.sqrt(np.pi)))
    y_mu = optimize.brentq(lambda y: F_half(y) - target, min(y_cl, EF_K / T_K) - 5.0, max(y_cl, EF_K / T_K) + 5.0, xtol=1e-10)

    x_max = np.sqrt(8.0 * lam_s * max(y_mu + 28.0, 28.0))
    gx, wx = np.polynomial.legendre.leggauss(Nx)
    x_arr, wx_arr = 0.5 * x_max * (gx + 1.0), 0.5 * x_max * wx
    gm, wm = np.polynomial.legendre.leggauss(Nm)
    t_m, wt_m = 0.5 * (gm + 1.0), 0.5 * wm
    gp, wp = np.polynomial.legendre.leggauss(Np)

    I_el = 0.0
    for ix, x in enumerate(x_arr):
        m_v = 0.5 * x * t_m[:, None]
        vmin = np.log(1e-7 * max(x, 1e-5))
        vmax = np.log(40.0 + x + eta)
        v = 0.5 * (vmax - vmin) * gp[None, :] + 0.5 * (vmax + vmin)
        wv = 0.5 * (vmax - vmin) * wp[None, :]
        dp = np.exp(v)
        p = 0.5 * x + dp
        y, u, yu = p + m_v, p - m_v, p**2 - m_v**2
        e1, e2 = np.sqrt(eta**2 + y**2), np.sqrt(eta**2 + u**2)
        cos12 = np.where(yu > 1e-30, (x**2 - 2.0 * (p**2 + m_v**2)) / (2.0 * np.maximum(yu, 1e-30)), -1.0)
        pol = 1.0 + cos12**2
        wp_v, wm_v = e1 + e2, e1 - e2

        def safe_k_nd(a, b, w):
            aw = np.abs(w)
            emid = x**2 / (8.0 * lam_s) + lam_s * w**2 / (2.0 * x**2)
            L_val = np.logaddexp(0.0, y_mu - emid + 0.5 * aw) - np.logaddexp(0.0, y_mu - emid - 0.5 * aw)
            f_emid = 1.0 / (np.exp(np.clip(emid - y_mu, -100.0, 100.0)) + 1.0)
            aw_s = np.where(aw > 1e-5, aw, 1.0)
            a_s = np.where(a > 1e-6, a, 1.0)
            b_s = np.where(b > 1e-6, b, 1.0)
            fac_w = np.where(aw > 1e-5, L_val / (-np.expm1(-aw_s)), f_emid * (1.0 + 0.5 * aw))
            fac_1 = np.where(a > 1e-6, 1.0 / (-np.expm1(-a_s)), 1.0 / np.maximum(a, 1e-30))
            fac_2 = np.where(b > 1e-6, 1.0 / (-np.expm1(-b_s)), 1.0 / np.maximum(b, 1e-30))
            return 2.0 * np.exp(-0.5 * (a + b + aw)) * fac_w * fac_1 * fac_2

        Kp, Km = safe_k_nd(e1, e2, wp_v), safe_k_nd(e1, e2, wm_v)
        jac = 2.0 * (yu / (e1 * e2)) * pol * dp
        I_el += wx_arr[ix] * (x**3) * np.sum(wt_m[:, None] * wv * jac * (Kp + Km))
    return I_el / (np.pi**2 * z_n**3), y_mu, EF_K, TBG


def gamma_opt_2to_T0(W_opt, eta0=0.0, Nx=40, Nm=24):
    if W_opt <= 2.0 * eta0:
        return 0.0
    X_max = min(1.0, np.sqrt(max(0.0, W_opt**2 - 4.0 * eta0**2)))
    if X_max <= 0.0:
        return 0.0
    gx, wx = np.polynomial.legendre.leggauss(Nx)
    X_arr, wX_arr = 0.5 * X_max * (gx + 1.0), 0.5 * X_max * wx
    gm, wm = np.polynomial.legendre.leggauss(Nm)
    gp, wp = np.polynomial.legendre.leggauss(Nm)
    tot = 0.0
    for ix, X in enumerate(X_arr):
        num = 0.25 * W_opt**2 - 0.25 * X**2 - eta0**2
        den = 1.0 - (X / W_opt) ** 2
        if num <= 0.0 or den <= 0.0:
            continue
        M_max = min(0.5 * X, np.sqrt(num / den))
        M = 0.5 * M_max * (gm + 1.0)[:, None]
        wM = 0.5 * M_max * wm[:, None]
        P_max = 0.5 * W_opt * np.sqrt(np.maximum(0.0, 1.0 - 4.0 * eta0**2 / (W_opt**2 - 4.0 * M**2)))
        P = 0.5 * (P_max - 0.5 * X) * (gp[None, :] + 1.0) + 0.5 * X
        wP = 0.5 * (P_max - 0.5 * X) * wp[None, :]
        Y, U, YU = P + M, P - M, P**2 - M**2
        e1, e2 = np.sqrt(eta0**2 + Y**2), np.sqrt(eta0**2 + U**2)
        cos12 = np.where(YU > 1e-30, (X**2 - 2.0 * (P**2 + M**2)) / (2.0 * np.maximum(YU, 1e-30)), -1.0)
        pol = 1.0 + cos12**2
        tot += wX_arr[ix] * np.sum(wM * wP * 4.0 * X**2 * (YU / (e1 * e2)) * pol * np.maximum(0.0, 1.0 - (e1 + e2) / W_opt))
    return tot / (np.pi**2)


def gamma_opt_2to_finiteT(w_over_T, z_BG, eta, Nx=24, Nm=14, Np=44):
    gx, wx = np.polynomial.legendre.leggauss(Nx)
    x_arr, wx_arr = 0.5 * z_BG * (gx + 1.0), 0.5 * z_BG * wx
    gm, wm = np.polynomial.legendre.leggauss(Nm)
    t_m, wt_m = 0.5 * (gm + 1.0), 0.5 * wm
    gp, wp = np.polynomial.legendre.leggauss(Np)

    def xcoth(z):
        az = np.abs(z)
        az_s = np.where(az > 1e-5, az, 1.0)
        return np.where(az > 1e-5, az_s * (1.0 + np.exp(-az_s)) / (-np.expm1(-az_s)), 2.0 + az**2 / 6.0)

    I_tot = 0.0
    for ix, x in enumerate(x_arr):
        m_v = 0.5 * x * t_m[:, None]
        vmin = np.log(1e-7 * max(x, 1e-5))
        vmax = np.log(40.0 + x + eta + w_over_T)
        v = 0.5 * (vmax - vmin) * gp[None, :] + 0.5 * (vmax + vmin)
        wv = 0.5 * (vmax - vmin) * wp[None, :]
        dp = np.exp(v)
        p = 0.5 * x + dp
        y, u, yu = p + m_v, p - m_v, p**2 - m_v**2
        e1, e2 = np.sqrt(eta**2 + y**2), np.sqrt(eta**2 + u**2)
        cos12 = np.where(yu > 1e-30, (x**2 - 2.0 * (p**2 + m_v**2)) / (2.0 * np.maximum(yu, 1e-30)), -1.0)
        pol = 1.0 + cos12**2

        def safe_term(nu):
            e1_s = np.where(e1 > 1e-6, e1, 1.0)
            e2_s = np.where(e2 > 1e-6, e2, 1.0)
            f1 = np.where(e1 > 1e-6, 1.0 / (-np.expm1(-e1_s)), 1.0 / np.maximum(e1, 1e-30))
            f2 = np.where(e2 > 1e-6, 1.0 / (-np.expm1(-e2_s)), 1.0 / np.maximum(e2, 1e-30))
            if w_over_T < 1e-5:
                nu_s = np.where(nu > 1e-6, nu, 1.0)
                fw = np.where(nu > 1e-6, nu_s / (-np.expm1(-nu_s)), 1.0 + 0.5 * nu)
                return 2.0 * np.exp(-0.5 * (e1 + e2 + nu)) * fw * f1 * f2
            ex = np.exp(0.5 * (nu - e1 - e2))
            num = 2.0 * w_over_T * (1.0 + np.exp(-nu)) + (-np.expm1(-nu)) * (-xcoth(w_over_T + nu) + xcoth(w_over_T - nu))
            return 0.5 * ex * f1 * f2 * (num / w_over_T)

        Tp, Tm = safe_term(e1 + e2), safe_term(np.abs(e1 - e2))
        jac = 2.0 * (yu / (e1 * e2)) * pol * dp
        I_tot += wx_arr[ix] * (x**3) * np.sum(wt_m[:, None] * wv * jac * (Tp + Tm))
    return I_tot / (np.pi**2 * z_BG**3)


def Phi_damped(r_BG_w0, Nx=24, Nm=16, Np=48):
    gx, wx = np.polynomial.legendre.leggauss(Nx)
    x_arr, wx_arr = 0.5 * r_BG_w0 * (gx + 1.0), 0.5 * r_BG_w0 * wx
    gm, wm = np.polynomial.legendre.leggauss(Nm)
    t_m, wt_m = 0.5 * (gm + 1.0), 0.5 * wm
    gp, wp = np.polynomial.legendre.leggauss(Np)
    I_tot = 0.0
    for ix, x in enumerate(x_arr):
        m_v = 0.5 * x * t_m[:, None]
        vmin, vmax = np.log(1e-6 * max(x, 1e-4)), np.log(20.0 + x)
        v = 0.5 * (vmax - vmin) * gp[None, :] + 0.5 * (vmax + vmin)
        wv = 0.5 * (vmax - vmin) * wp[None, :]
        dp = np.exp(v)
        p = 0.5 * x + dp
        y, u, yu = p + m_v, p - m_v, p**2 - m_v**2
        cos12 = np.where(yu > 1e-30, (x**2 - 2.0 * (p**2 + m_v**2)) / (2.0 * np.maximum(yu, 1e-30)), -1.0)
        pol = 1.0 + cos12**2
        val = np.sum(wt_m[:, None] * wv * 2.0 * yu * pol * dp / ((1.0 + y**2) ** 2 * (1.0 + u**2) ** 2))
        I_tot += wx_arr[ix] * (x**3) * val
    return I_tot / (np.pi * r_BG_w0**4 / 32.0)


def run_pillar2():
    print("\n" + "=" * 78)
    print("PILLAR 2: EXACT FULL-QUANTUM 2TO SOLUTION & TRANSPORT-SC-HARDENING TRIANGLE")
    print("=" * 78)

    # 2a. Exact equipartition Wiedemann-Franz & energy-relaxation theorems + 2604.19037 audit
    J_eq_num, _ = integrate.quad(lambda p: p**3 / (np.sinh(0.5 * p) ** 2 * np.sinh(p)), 0.0, 60.0, epsabs=1e-13, epsrel=1e-13)
    J_eq_exact = 2.0 * np.pi**2 - np.pi**4 / 8.0
    c_vert = 6.0 / np.pi**2 - 3.0 / 8.0
    c_WF = 4.0 / np.pi**2 - 1.0 / 4.0
    assert abs(J_eq_num - J_eq_exact) < 1e-13
    r_el_sm, r_th_sm, r_v_sm = exact_2to_rates_deg(1e-3, 0.0, Nx=36, Nm=20, Np=75)
    r_el_bg, r_th_bg, r_v_bg = exact_2to_rates_deg(40.0, 0.0, Nx=45, Nm=22, Np=75)
    assert abs((r_th_sm / r_el_sm - 1.0) / 1e-3 - c_WF) / c_WF < 2e-3
    assert abs((r_v_sm / 1e-3) - c_vert) / c_vert < 1e-3
    alpha_KMY = r_el_bg * np.pi**2 * 40.0**3
    c_E_BG = r_v_bg * 40.0
    c_WF_BG = (r_th_bg / r_el_bg) / 40.0**2

    # Direct check of Covey & Maslov (arXiv:2604.19037) actual equations:
    # MT Eq. (13) / SM Eq. (151): 4*beta/pi^4, where beta = int_0^inf y^3 e^{2y}/((e^y-1)^2(e^{2y}-1)) dy = J_eq/8
    beta_CM, _ = integrate.quad(lambda y: y**3 * np.exp(2.0 * y) / ((np.exp(y) - 1.0) ** 2 * (np.exp(2.0 * y) - 1.0)), 0.0, 50.0, epsabs=1e-13, epsrel=1e-13)
    assert abs(beta_CM - J_eq_exact / 8.0) < 1e-13
    cm_coeff = 4.0 * beta_CM / np.pi**4
    assert abs(c_vert / cm_coeff - 6.0) < 1e-12

    # Verify exact step-by-step error chain in 2604.19037 + BG-limit alpha = 79.1 reproduction
    Jp_tr, Jm_tr = eval_cm_eq142_spheroidal(45.0, "true")
    Jp_cm, Jm_cm = eval_cm_eq142_spheroidal(45.0, "cm_txy")
    c_BG_exact = (3.0 / (2.0 * np.pi**4)) * (Jp_tr + Jm_tr)
    alpha_CM_repro = Jp_cm - Jm_cm  # SM Eq. (142) as written (1+t_{x,y}^2 and negative Omega_- term)
    assert abs(alpha_CM_repro - 79.06) < 0.1
    assert abs(c_BG_exact - c_E_BG) / c_E_BG < 1e-3
    # Verify single-phonon DA Allen (1987) benchmark showing same n = E_F m k_F/(3 pi^2) factor-of-2 error in SM Eq. (17)->(19),(24)
    m_t, kF_t, D_t, rho_t, s_t = 1.3, 0.7, 2.1, 3.4, 0.5
    EF_t, n_t, TBG_t, EDA_t = kF_t**2 / (2.0 * m_t), kF_t**3 / (3.0 * np.pi**2), 2.0 * s_t * kF_t, rho_t * s_t**3 / (m_t * D_t**2)
    da_from_SM16 = (D_t**2 * s_t**2 * m_t**2 * EF_t / (2.0 * np.pi**5 * rho_t * n_t)) * ((2.0 * kF_t) ** 4 / (4.0 * s_t**2))
    da_exact_Allen = (3.0 / (8.0 * np.pi**3)) * TBG_t**3 / EDA_t
    da_CM_SM24 = (3.0 / (4.0 * np.pi**3)) * TBG_t**3 / EDA_t
    assert abs(da_from_SM16 - da_exact_Allen) < 1e-12
    assert abs(da_CM_SM24 / da_exact_Allen - 2.0) < 1e-12

    print(f"Exact J_eq = 2*pi^2 - pi^4/8 = {J_eq_exact:.12f} (quad diff {abs(J_eq_num - J_eq_exact):.1e})")
    print(f"Exact equipartition WF coeff:    c_WF   = 4/pi^2 - 1/4 = {c_WF:.8f} (num z=1e-3: {(r_th_sm/r_el_sm-1)/1e-3:.6f})")
    print(f"Exact equipartition ERR coeff:   c_vert = 6/pi^2 - 3/8 = {c_vert:.8f} (num z=1e-3: {r_v_sm/1e-3:.6f})")
    print(f"Covey-Maslov (2604.19037 MT Eq. 13 / SM Eq. 151): beta = J_eq/8 = {beta_CM:.8f}, 4*beta/pi^4 = {cm_coeff:.8f} == c_vert / {c_vert/cm_coeff:.6f}")
    print(f"  Error chain: SM(130)->(131)[x2] * SM(139)->(140)[x1/2] * SM(140)->(142)[x2, n=EF*m*kF/(3pi^2)] * SM(142)[x2/3, 1+t^2] * SM(142)->(150)[x1/8, (2y)^3] = 1/6")
    print(f"  DA Allen (1987) cross-check: SM(16) = Allen = 3/(8pi^3)={da_exact_Allen:.6f}, while SM(24) = 3/(4pi^3)={da_CM_SM24:.6f} (2.000x via same n error)")
    print(f"  BG limit (MT Eq. 12 / SM Eq. 147): CM SM(142) as written gives J_+-J_- = {Jp_cm:.2f}-{Jm_cm:.2f} = {alpha_CM_repro:.2f} (CM quotes 79.1; 3*alpha/pi^4={3*alpha_CM_repro/np.pi**4:.4f})")
    print(f"  Exact BG limit: (3/2pi^4)*(J_++J_-) = (3/2pi^4)*({Jp_tr:.2f}+{Jm_tr:.2f}) = {c_BG_exact:.4f} (Zyuzin 2611.11225: 19.5/(2pi^2/3) = {19.5/(2*np.pi**2/3):.4f})")
    print(f"Exact BG limits (z=40): alpha_KMY = {alpha_KMY:.2f}, c_E_BG = {c_E_BG:.4f}, (L0/L)/z^2 = {c_WF_BG:.5f}")

    # 2b. Exact finite-(T/E_F) nondegenerate quantum 2TO DC resistivity across STO
    r_nd_hi, _, _, _ = exact_2to_nondeg_R_el(4.1e17, 1.8, 5e5, 0.0, Nx=36, Nm=16, Np=60)
    assert abs(r_nd_hi - 1.0) < 0.01  # confirms exact classical high-T limit
    print(f"\nNon-degenerate quantum 2TO benchmark (T=5e5 K, w0=0): R_nd = {r_nd_hi:.5f} (classical limit 1.0)")
    print("Exact finite-(T/E_F) quantum 2TO vs experiment (KMY g2=0.60 a0^3, K1=5.3e-20 meV^2 cm^3):")
    print(f"{'Sample':13s} {'T(K)':>4s} {'T/EF':>5s} {'w0(K)':>5s} | {'R_nd':>7s} {'R_dg':>7s} | {'rho/exp':>7s} | {'alpha':>5s} | {'L0/L_dg':>7s}")
    K1_cons = 5.3e-20
    for label, n_cm3, mr, A_exp, Ts in [
        ("STO-d  4.1e17", 4.10e17, 1.50, 10.0,  (4.0, 10.0, 20.0, 40.0, 60.0)),
        ("NbSTO 1.60e18", 1.60e18, 2.20, 2.02,  (4.0, 10.0, 20.0, 40.0)),
        ("NbSTO 3.98e19", 3.98e19, 3.50, 0.132, (10.0, 20.0, 40.0)),
        ("NbSTO 1.80e20", 1.80e20, 4.00, 0.040, (10.0, 20.0, 30.0, 40.0)),
        ("NbSTO 3.10e20", 3.10e20, 4.00, 0.033, (10.0, 20.0, 30.0, 40.0)),
    ]:
        E0_K = 209.0 * (1.8 / mr)
        A_cl = ((mr * M0 * KB) / ((n_cm3 * 1e6) * E_CHG**2 * HBAR * E0_K)) * 1e8
        w0_n = np.sqrt(1.0 + K1_cons * n_cm3)
        for T in Ts:
            w0_T_K = np.sqrt(w0_n**2 + (0.063 * T) ** 2) * MEV_TO_K
            r_nd, _, efk, tbg = exact_2to_nondeg_R_el(n_cm3, mr, T, w0_T_K)
            r_dg, r_th, _ = exact_2to_rates_deg(tbg / T, w0_T_K / T, Nx=24, Nm=14, Np=44)
            r_hi, *_ = exact_2to_nondeg_R_el(n_cm3, mr, T * 1.05, np.sqrt(w0_n**2 + (0.063 * T * 1.05) ** 2) * MEV_TO_K, Nx=20, Nm=12, Np=36)
            r_lo, *_ = exact_2to_nondeg_R_el(n_cm3, mr, T * 0.95, np.sqrt(w0_n**2 + (0.063 * T * 0.95) ** 2) * MEV_TO_K, Nx=20, Nm=12, Np=36)
            alpha = 2.0 + np.log(r_hi / r_lo) / np.log(1.05 / 0.95)
            L0_L = r_th / r_dg if r_dg > 1e-30 else np.nan
            print(f"{label:13s} {T:4.0f} {T/efk:5.2f} {w0_T_K:5.1f} | {r_nd:7.4f} {r_dg:7.4f} | {A_cl*r_nd/A_exp:7.4f} | {alpha:5.2f} | {L0_L:7.2f}")

    # 2c. Exact damped-TO1 (gamma_TO > 0) low-T T^4 rate + direct spectral verification
    g1, w1 = np.polynomial.legendre.leggauss(180)
    vs, ws = 22.0 * g1, 22.0 * w1
    V1, V2 = np.meshgrid(vs, vs, indexing="ij")
    W1, W2 = np.meshgrid(ws, ws, indexing="ij")
    I_freq_num = np.sum(W1 * W2 * 0.5 * safe_x_over_sinh(V1) * safe_x_over_sinh(V2) * safe_x_over_sinh(V1 + V2))
    assert abs(I_freq_num - np.pi**4 / 15.0) < 1e-12
    w0_d, gam_d = 100.0, 0.05
    A1v = (1.0 / np.pi) * gam_d / ((V1**2 - w0_d**2) ** 2 + (V1 * gam_d) ** 2)
    A2v = (1.0 / np.pi) * gam_d / ((V2**2 - w0_d**2) ** 2 + (V2 * gam_d) ** 2)
    I_dir = np.sum(W1 * W2 * A1v * A2v * safe_x_over_sinh(0.5 * V1) * safe_x_over_sinh(0.5 * V2) * safe_x_over_sinh(0.5 * (V1 + V2)))
    I_pred = (8.0 * np.pi**2 / 15.0) * (gam_d**2 / w0_d**8)
    assert abs(I_dir / I_pred - 1.0) < 0.01
    phi_41 = Phi_damped(23.28 / 11.605)
    R_damp_4K = (np.pi / 15.0) * (23.28 * (0.2 * MEV_TO_K) ** 2 * 4.0**2 / 11.605**5) * phi_41
    print(f"\nDamped-TO1 low-T theorem: I_freq = pi^4/15 = {np.pi**4/15:.10f} (diff {abs(I_freq_num - np.pi**4/15):.1e}), "
          f"direct spectral ratio (w0=100T) = {I_dir/I_pred:.5f}")
    print(f"  STO 4.1e17 at T=4K (gamma_TO=0.2meV): Phi(T_BG/w0)={phi_41:.4f}, R_el(damped T^4)={R_damp_4K:.3e}")

    # 2d. Exact T=0 and finite-T Holstein-Allen 2TO optical scattering rate
    C_opt_exact = (25.0 - 16.0 * np.log(2.0)) / (1260.0 * np.pi**2)
    g_w05 = gamma_opt_2to_T0(0.5, 0.0, Nx=36, Nm=24)
    g_w2000 = gamma_opt_2to_T0(2000.0, 0.0, Nx=36, Nm=24)
    assert abs(g_w05 / 0.5**5 - C_opt_exact) / C_opt_exact < 1e-4
    assert abs(g_w2000 / 2000.0 - 1.0 / (4.0 * np.pi**2)) / (1.0 / (4.0 * np.pi**2)) < 2e-3
    r_dc_chk, _, _ = exact_2to_rates_deg(1.0, 0.5, Nx=24, Nm=14, Np=44)
    g_ha_0 = gamma_opt_2to_finiteT(0.0, 1.0, 0.5)
    assert abs(g_ha_0 - r_dc_chk) / r_dc_chk < 1e-5
    g_b18_0 = (30.0**2 / 179.0) / MEV_TO_K * gamma_opt_2to_finiteT(0.0, 176.0 / 30.0, 110.0 / 30.0)
    g_b18_6 = (30.0**2 / 179.0) / MEV_TO_K * gamma_opt_2to_finiteT(6.3 * MEV_TO_K / 30.0, 176.0 / 30.0, 110.0 / 30.0)
    print(f"\nExact 2TO optical rate (T=0): C_opt = (25-16 ln 2)/(1260 pi^2) = {C_opt_exact:.9f} (num w=0.5: {g_w05/0.5**5:.9f})")
    print(f"  High-w slope = 1/(4 pi^2) = {1/(4*np.pi**2):.6f} (num w=2000: {g_w2000/2000.0:.6f})")
    print(f"  bLaSTO18 (T=30K, w0=9.5meV): Delta Gamma_opt^{{2TO}}(6.3meV) = {g_b18_6 - g_b18_0:.3e} meV (exp ~ 2.0 meV)")

    # 2e. Exact 1/tau_E^{2TO} vs 2501.15771 pump-probe Gamma_E = 0.025-0.045 THz
    K_to_THz = KB / (2.0 * np.pi * HBAR) * 1e-12
    _, _, rv_b18_30 = exact_2to_rates_deg(175.8 / 30.0, 112.4 / 30.0, Nx=24, Nm=14, Np=44)
    _, _, rv_b73_30 = exact_2to_rates_deg(280.7 / 30.0, 152.4 / 30.0, Nx=24, Nm=14, Np=44)
    gE_b18 = rv_b18_30 * (30.0**2 / 179.0) * K_to_THz
    gE_b73 = rv_b73_30 * (30.0**2 / 199.0) * K_to_THz
    print(f"  2501.15771 ERR at T=30K: bLaSTO18 Gamma_E^{{2TO}}={gE_b18:.2e} THz, bLaSTO73={gE_b73:.2e} THz (exp 0.025-0.045 THz)")

    # 2f. Exact 3D BZ pairing integral L_BZ & canonical coupling triangle across all 2TO papers
    hs_a0 = (HBAR * S_TO / (1e-3 * E_CHG)) / A0  # 11.125 meV
    gu, wu = np.polynomial.legendre.leggauss(44)
    u_g, du_g = 0.5 * (gu + 1.0), 0.5 * wu
    q_g, wq_g = np.pi * u_g**3, np.pi * 3.0 * u_g**2 * du_g
    QX, QY, QZ = np.meshgrid(q_g, q_g, q_g, indexing="ij")
    W3 = np.meshgrid(wq_g, wq_g, wq_g, indexing="ij")
    W_bz = W3[0] * W3[1] * W3[2]
    q2_sin = 4.0 * (np.sin(0.5 * QX) ** 2 + np.sin(0.5 * QY) ** 2 + np.sin(0.5 * QZ) ** 2)
    L_sin_1 = (2.0 * hs_a0**3 / np.pi) * np.sum(W_bz / (1.0 + hs_a0**2 * q2_sin) ** 1.5)
    L_flat20_1 = (2.0 * hs_a0**3 / np.pi) * np.sum(W_bz / (1.0 + hs_a0**2 * q2_sin / (1.0 + hs_a0**2 * q2_sin / 20.0**2)) ** 1.5)
    L_flat20_2 = (2.0 * hs_a0**3 / np.pi) * np.sum(W_bz / (2.0**2 + hs_a0**2 * q2_sin / (1.0 + hs_a0**2 * q2_sin / 20.0**2)) ** 1.5)
    L_KF_anal = np.log(5.76 * hs_a0 / 1.0)
    assert abs(L_sin_1 - L_KF_anal) / L_KF_anal < 2e-3
    qD = (6.0 * np.pi**2) ** (1.0 / 3.0)
    L_VCC_1 = ((hs_a0 * qD / 20.0) ** 3) * np.log(20.0 / 1.0)
    print(f"\n3D BZ pairing integral L_BZ(w0=1 meV): L_sin={L_sin_1:.3f} (KF anal={L_KF_anal:.3f}), "
          f"L_flat(20meV)={L_flat20_1:.3f}, L_VCC(c_bar)={L_VCC_1:.2f} ({L_VCC_1/L_flat20_1:.2f}x overestimate)")

    print("\nConvention-independent 2TO coupling unification (gamma_n = d(hbar w0)^2 / dn_e):")
    print(f"{'Source / Fit':28s} | {'gamma_n [meV^2 cm^3]':>20s} | {'E0(1e18)[K]':>11s} | {'lam(1e18,sin)':>13s} | {'lam(1e18,flat)':>14s} | {'lam(4e19,flat)':>14s}")
    a0_cm = 3.90e-8  # 3.9 A used in KMY/NF/KF/VCC
    kF_18 = (3.0 * np.pi**2 * 1e24) ** (1.0 / 3.0)
    TBG_18 = 2.0 * HBAR * S_TO * kF_18 / KB
    kF_4e19 = (3.0 * np.pi**2 * 4e25) ** (1.0 / 3.0)
    TBG_4e19 = 2.0 * HBAR * S_TO * kF_4e19 / KB

    def E0_from_gamma(gamma_meV2_cm3, mr):
        gam_SI = gamma_meV2_cm3 * (1e-3 * E_CHG) ** 2 * 1e-6  # J^2 m^3
        return (16.0 * np.pi * HBAR**6 * S_TO**4 / (mr * M0 * gam_SI**2)) / KB

    entries = [
        ("Exp hardening (Devreese)",  5.30e-20),
        ("Exp hardening (Bauerle)",   1.80e-19),
        ("KMY (2007.14947, g2=0.60)", 0.60 * a0_cm**3 * OMEGA0_MEV**2 / (2.0 * np.pi)),
        ("VCC (2106.11295, g=0.72)",  0.72 * a0_cm**3 * OMEGA0_MEV**2 / (2.0 * np.pi)),
        ("KMY massive (g2=0.92)",     0.92 * a0_cm**3 * OMEGA0_MEV**2 / (2.0 * np.pi)),
        ("Quantum 2TO fit (4.1e17)",  6.74e-19),
        ("NF (2103.11425, lam=0.88)", 2.0 * 0.88 * a0_cm**3 * 100.0**2),
        ("KF (2106.09530, lam=1.10)", 2.0 * 1.10 * a0_cm**3 * 100.0**2),
    ]
    for name, gn in entries:
        E0_18 = E0_from_gamma(gn, 1.8)
        E0_4e19 = E0_from_gamma(gn, 3.5)
        l_18_s = (TBG_18 / (2.0 * np.pi**3 * E0_18)) * L_sin_1
        l_18_f = (TBG_18 / (2.0 * np.pi**3 * E0_18)) * L_flat20_1
        l_4e19_f = (TBG_4e19 / (2.0 * np.pi**3 * E0_4e19)) * L_flat20_2
        print(f"{name:28s} | {gn:20.2e} | {E0_18:11.1f} | {l_18_s:13.4f} | {l_18_f:14.4f} | {l_4e19_f:14.4f}")
    assert abs(E0_from_gamma(entries[2][1], 1.8) - 191.9) < 0.5
    assert abs(E0_from_gamma(0.575 * a0_cm**3 * OMEGA0_MEV**2 / (2.0 * np.pi), 1.8) - 209.0) < 0.5


# =============================================================================
# PILLAR 3: AB INITIO GENERALIZED RASHBA 1-TO & MEASURED LO1/LO2/LO3 AUDIT
# =============================================================================
def kF_Fk(ka):
    t4, xi = 27.0, 28.0 / 3.0
    x = ka / np.sqrt(2.0)
    return np.sqrt(2.0) * np.sin(x) / np.sqrt(1.0 + (4.0 * t4 * np.sin(x) ** 2 / xi) ** 2)


def rashba_1to_transport(n_cm3, mr, T_K, w0_n_meV, mode="exact_R"):
    n = n_cm3 * 1e6
    kF = (3.0 * np.pi**2 * n) ** (1.0 / 3.0)
    ka = kF * A0
    NF_cell = (mr * M0 * kF / (2.0 * np.pi**2 * HBAR**2)) * (A0**3) * (1e-3 * E_CHG)
    TBG_meV = 2.0 * HBAR * S_TO * kF / (1e-3 * E_CHG)
    w0_T = np.sqrt(w0_n_meV**2 + (0.063 * T_K) ** 2)
    T_meV = T_K / MEV_TO_K
    gA0, gB0, gC0 = (170.0, 26.7, 23.6) if mode.endswith("_R") else (65.0, 36.7, 23.6)
    exact_mid = mode.startswith("exact")

    def integrand_el(z):
        wq = np.sqrt(w0_T**2 + (TBG_meV * z) ** 2)
        x = wq / T_meV
        bf = (0.5 * x / np.sinh(0.5 * x)) ** 2 if x < 100.0 else 0.0
        k_eff = ka * np.sqrt(max(0.0, 1.0 - z**2)) if exact_mid else ka
        fk = kF_Fk(k_eff)
        w_ang = ((1.0 / 3.0) * gA0**2 + (2.0 / 5.0) * gB0**2 + (2.0 / 5.0) * gC0**2) if exact_mid else (
            (2.0 / 3.0) * gA0**2 + (2.0 / 3.0) * gB0**2 + (2.0 / 3.0) * gC0**2
        )
        return 4.0 * z**3 * (w_ang * fk**2 / wq**2) * bf

    val_el, _ = integrate.quad(integrand_el, 0.0, 1.0, epsabs=1e-12, epsrel=1e-10)
    gam_meV = 2.0 * np.pi * T_meV * NF_cell * val_el
    return (mr * M0 / (n * E_CHG**2)) * (gam_meV * 1e-3 * E_CHG / HBAR) * 1e8


def run_pillar3():
    print("\n" + "=" * 78)
    print("PILLAR 3: AB INITIO GENERALIZED RASHBA 1-TO (2210.05753) & LO1/LO2/LO3 AUDIT")
    print("=" * 78)
    # 3a. Verify exact transverse orthogonal angular averages <A>=1/3, <B>=2/5, <C>=2/5
    g_th, w_th = np.polynomial.legendre.leggauss(24)
    ths = np.arccos(g_th)
    phs = np.linspace(0, 2 * np.pi, 32, endpoint=False)
    psis = np.linspace(0, 2 * np.pi, 32, endpoint=False)
    TH, PH, PSI = np.meshgrid(ths, phs, psis, indexing="ij")
    W_ang = np.meshgrid(0.5 * w_th, np.ones(32) / 32, np.ones(32) / 32, indexing="ij")
    W_ang = W_ang[0] * W_ang[1] * W_ang[2]
    ux, uy, uz = np.sin(TH) * np.cos(PH), np.sin(TH) * np.sin(PH), np.cos(TH)
    vx = np.cos(PSI) * np.cos(TH) * np.cos(PH) - np.sin(PSI) * np.sin(PH)
    vy = np.cos(PSI) * np.cos(TH) * np.sin(PH) + np.sin(PSI) * np.cos(PH)
    vz = -np.cos(PSI) * np.sin(TH)
    ang_A = np.sum(W_ang * ((ux**2 + uy**2) - (uy * vx - ux * vy) ** 2))
    ang_B = np.sum(W_ang * (uz**2 * (1.0 + vz**2)))
    ang_C = np.sum(W_ang * ((ux**2 + uy**2) * (1.0 - vz**2)))
    assert abs(ang_A - 1.0 / 3.0) < 1e-10 and abs(ang_B - 0.4) < 1e-10 and abs(ang_C - 0.4) < 1e-10
    print(f"Exact transverse orthogonal angular averages: <A>={ang_A:.8f} (1/3), <B>={ang_B:.8f} (2/5), <C>={ang_C:.8f} (2/5)")

    # 3b. Benchmark lambda_BCS peak against 2210.05753 (lambda_max = 0.13 at n_opt ~ 7e19 cm^-3)
    kas = np.linspace(0.05, 1.0, 200)
    lams = []
    for ka in kas:
        kF = ka / A0
        NF_c = (2.0 * M0 * kF / (2.0 * np.pi**2 * HBAR**2)) * (A0**3) * (1e-3 * E_CHG)
        lams.append((2.0 / 3.0) * NF_c * (170.0 * kF_Fk(ka)) ** 2 / (1.0 + 1.64 * ka**3))
    i_opt = int(np.argmax(lams))
    n_opt = (kas[i_opt] / A0) ** 3 / (3.0 * np.pi**2) * 1e-6
    assert abs(lams[i_opt] - 0.133) < 0.01
    print(f"Benchmark 2210.05753 (m*=2.0 m0): lambda_BCS_max = {lams[i_opt]:.4f} at n_opt = {n_opt:.2e} cm^-3 (paper: 0.13 at ~7e19)")

    # 3c. Transport ratio rho_1TO / rho_exp across STO densities
    print("\nParameter-free generalized Rashba 1-TO resistivity vs experiment:")
    print(f"{'Sample':13s} {'T(K)':>4s} | {'R(exact)/exp':>12s} {'alpha_1TO':>9s} | {'R(upper)/exp':>12s} | {'Slater/exp':>10s}")
    for label, n_cm3, mr, A_exp in [
        ("STO-d  4.1e17", 4.10e17, 1.5, 10.0),
        ("STO-d 1.17e18", 1.17e18, 1.8, 3.20),
        ("NbSTO 1.60e18", 1.60e18, 2.2, 2.02),
        ("NbSTO 3.98e19", 3.98e19, 3.5, 0.132),
        ("NbSTO 1.80e20", 1.80e20, 4.0, 0.040),
    ]:
        w0_n = np.sqrt(1.0 + 5.3e-20 * n_cm3)
        for T in (10.0, 20.0, 40.0):
            r_ex = rashba_1to_transport(n_cm3, mr, T, w0_n, "exact_R")
            r_ub = rashba_1to_transport(n_cm3, mr, T, w0_n, "upper_R")
            r_sl = rashba_1to_transport(n_cm3, mr, T, w0_n, "exact_S1")
            r_hi = rashba_1to_transport(n_cm3, mr, T * 1.05, w0_n, "exact_R")
            r_lo = rashba_1to_transport(n_cm3, mr, T * 0.95, w0_n, "exact_R")
            alpha = np.log(r_hi / r_lo) / np.log(1.05 / 0.95)
            rho_exp = A_exp * T**2
            print(f"{label:13s} {T:4.0f} | {r_ex/rho_exp:12.5f} {alpha:9.2f} | {r_ub/rho_exp:12.5f} | {r_sl/rho_exp:10.5f}")
            assert r_ex / rho_exp < 0.07

    # 3d. Toyozawa-Frohlich LO1/LO2/LO3 benchmark (1903.08394 Appendix & 1912.01509 Table 1)
    wT_lo = np.array([1.0, 21.7, 67.4])
    wL_lo = np.array([21.3, 58.7, 98.1])
    toyozawa_1 = []
    for j in range(3):
        deps_wL = EPS_INF * (2.0 * wL_lo[j]**2 / (wL_lo[j]**2 - wT_lo[j]**2)) * np.prod(
            [(wL_lo[j]**2 - wL_lo[k]**2) / (wL_lo[j]**2 - wT_lo[k]**2) for k in range(3) if k != j]
        )
        w_SI = wL_lo[j] * 1e-3 * E_CHG / HBAR
        toyozawa_1.append((E_CHG**2 / (4.0 * np.pi * EPS0 * HBAR)) * np.sqrt(1.0 * M0 / (2.0 * HBAR * w_SI)) * (2.0 / deps_wL))
    print(f"\nToyozawa-Frohlich couplings (1903.08394 App., m_b=1.0 m0): {[round(float(a), 3) for a in toyozawa_1]} (conservative upper bound: [0.02, 0.48, 1.83])")
    LO_modes = ((21.3, 0.02), (58.7, 0.48), (98.1, 1.83))
    print("Measured LO1+LO2+LO3 Frohlich upper bound (alpha_LO1=0.02, LO2=0.48, LO3=1.83):")
    for label, n_cm3, mr, EF_meV, A_exp in [
        ("STO-d  4.1e17", 4.10e17, 1.5, 1.14, 10.0),
        ("NbSTO 3.98e19", 3.98e19, 3.5, 10.28, 0.132),
        ("NbSTO 1.80e20", 1.80e20, 4.0, 25.0, 0.040),
    ]:
        n = n_cm3 * 1e6
        vals = []
        for T in (20.0, 40.0, 60.0):
            T_meV = T / MEV_TO_K
            tot = 0.0
            for hw, al in LO_modes:
                x = hw / T_meV
                g_lp = 2.0 * al * hw / np.expm1(x) if x < 100.0 else 0.0
                g_dg = 0.5 * al * hw * np.sqrt(hw / EF_meV) * x / (np.sinh(0.5 * x) ** 2) if x < 100.0 else 0.0
                tot += (mr * M0 / (n * E_CHG**2)) * (max(g_lp, g_dg) * 1e-3 * E_CHG / HBAR) * 1e8
            vals.append(tot / (A_exp * T**2))
            if T <= 40.0:
                assert vals[-1] < 0.06
        print(f"  {label:13s}: rho_LO/rho_exp = {vals[0]:.2e} (20K), {vals[1]:.2e} (40K), {vals[2]:.2e} (60K)")


# =============================================================================
# PILLAR 4: EXACT EXTENDED-DRUDE INVERSION THEOREMS & 2402.18767 AUDIT
# =============================================================================
W_LO_STO = np.array([21.3, 58.7, 98.1])


def cochran_S2(w_TO1):
    wT = np.array([w_TO1, 21.7, 67.4])
    S2 = np.zeros(3)
    for j in range(3):
        num = np.prod(W_LO_STO**2 - wT[j] ** 2)
        den = np.prod([wT[k] ** 2 - wT[j] ** 2 for k in range(3) if k != j])
        S2[j] = EPS_INF * num / den
    return S2


SAMPLES_24 = [
    ("bLaSTO18", 1.79e20, 100.0, 20.0, 3.85e5, 4.11, 6.3, 0.049, 0.46),
    ("NdSTO25",  2.50e20, 194.0,  0.0, 3.75e5, 4.12, 7.0, 0.035, 0.53),
    ("LaSTO27",  2.71e20, 100.0,  0.0, 4.30e5, 4.54, 9.0, 0.025, 0.70),
    ("LaSTO72",  7.17e20,  66.0,  0.0, 6.95e5, 9.09, 9.0, 0.030, 0.39),
    ("bLaSTO73", 7.29e20, 100.0, 20.0, 15.8e5, 4.53, 9.0, 0.020, 0.72),
]


def run_pillar4():
    print("\n" + "=" * 78)
    print("PILLAR 4: EXACT LATTICE-REACTANCE & MULTIBAND EXTENDED-DRUDE AUDIT (2402.18767)")
    print("=" * 78)

    # 4a. Machine-precision verification of Theorems A, B, C
    G0_t, hwp_t, w1_t = 4.11, 343.0, 10.0
    gam_t = np.array([2.5, 2.0, 3.0])
    S2_t = cochran_S2(w1_t)
    wT_t = np.array([w1_t, 21.7, 67.4])
    eps0_t = EPS_INF + np.sum(S2_t / wT_t**2)
    bA_anal = G0_t * (
        2.0 * (eps0_t - 1.0) / hwp_t**2
        - (G0_t / hwp_t**2) * np.sum(S2_t * gam_t / wT_t**4)
        - (G0_t**2 * (eps0_t - 1.0) ** 2) / hwp_t**4
    )
    dw = 1e-4
    def g_lat(w):
        ew = EPS_INF + np.sum(S2_t / (wT_t**2 - w**2 - 1j * w * gam_t))
        return np.real(1.0 / (1.0 / (G0_t - 1j * w) - 1j * w * (ew - 1.0) / hwp_t**2))
    bA_num = (g_lat(dw) - g_lat(0.0)) / dw**2
    assert abs(bA_anal - bA_num) / bA_anal < 1e-5

    ws_b, Gs_b = np.array([0.45, 0.35, 0.20]), np.array([3.0, 6.0, 12.0])
    S1, S2, S3 = np.sum(ws_b / Gs_b), np.sum(ws_b / Gs_b**2), np.sum(ws_b / Gs_b**3)
    bB_anal = (S1 * S3 - S2**2) / S1**3
    bB_num = (np.real(1.0 / np.sum(ws_b / (Gs_b - 1j * dw))) - 1.0 / S1) / dw**2
    assert abs(bB_anal - bB_num) / bB_anal < 1e-5

    a1_t, a2_t = (eps0_t - 1.0) / hwp_t**2, np.sum(S2_t * gam_t / wT_t**4) / hwp_t**2
    bC_anal = bB_anal + (2.0 * S2 / S1**3) * a1_t - (1.0 / S1**2) * a2_t - (1.0 / S1**3) * a1_t**2
    def g_comb(w):
        ew = EPS_INF + np.sum(S2_t / (wT_t**2 - w**2 - 1j * w * gam_t))
        return np.real(1.0 / (np.sum(ws_b / (Gs_b - 1j * w)) - 1j * w * (ew - 1.0) / hwp_t**2))
    bC_num = (g_comb(dw) - g_comb(0.0)) / dw**2
    assert abs(bC_anal - bC_num) / bC_anal < 1e-5
    print(f"Theorem A (Lattice):  anal={bA_anal:.10f}, num={bA_num:.10f}, rel_err={abs(bA_anal-bA_num)/bA_anal:.2e}")
    print(f"Theorem B (3-Band):   anal={bB_anal:.10f}, num={bB_num:.10f}, rel_err={abs(bB_anal-bB_num)/bB_anal:.2e}")
    print(f"Theorem C (Combined): anal={bC_anal:.10f}, num={bC_num:.10f}, rel_err={abs(bC_anal-bC_num)/bC_anal:.2e}")

    # 4b. Full 5-sample sensitivity audit using Marsik 2016 (1511.04521) strained STO/LSAT soft mode
    lo_fracs, hi_fracs = [], []
    n_overshoot, n_pel_lt1, n_pel_ge1 = 0, 0, 0
    for label, w_buf, K1, gam1 in [
        ("Marsik strained (w_buf=11.2meV=90cm^-1, K1=5.3e-20, gam=2.5meV)", 11.2, 5.3e-20, 2.5),
        ("Marsik strained + strong hardening (w_buf=11.2meV, K1=1.8e-19)", 11.2, 1.8e-19, 2.5),
        ("Mild strain relaxation (w_buf=10.5meV, K1=5.3e-20, gam=2.5meV)", 10.5, 5.3e-20, 2.5),
    ]:
        print(f"\n--- {label} ---")
        print(f"{'Sample':9s} {'wTO1':>5s} {'eps_eff':>7s} | {'b_exp':>5s} {'b_lat0':>6s} {'b_fit':>6s} {'frac':>6s} | {'p_exp':>5s} {'p_el':>7s}")
        bf = {}
        for name, n_cm3, d_f, d_b, sig0, G0, wmax, b_exp, p_exp in SAMPLES_24:
            hwp = HBAR * np.sqrt(sig0 * (G0 * 1e-3 * E_CHG / HBAR) / EPS0) / (1e-3 * E_CHG)
            w1 = np.sqrt(w_buf**2 + K1 * n_cm3)
            S2_f, S2_b = cochran_S2(w1), cochran_S2(w_buf)
            wT_f, wT_b = np.array([w1, 21.7, 67.4]), np.array([w_buf, 21.7, 67.4])
            gam_v = np.array([gam1, 2.0, 3.0])
            eps0_eff = (EPS_INF + np.sum(S2_f / wT_f**2) - 1.0) + (d_b / d_f) * (EPS_INF + np.sum(S2_b / wT_b**2) - 1.0) + 1.0
            a1 = (eps0_eff - 1.0) / hwp**2
            a2 = (np.sum(S2_f * gam_v / wT_f**4) + (d_b / d_f) * np.sum(S2_b * gam_v / wT_b**4)) / hwp**2
            b0 = 2.0 * G0 * a1 - G0**2 * a2 - G0**3 * a1**2
            ws = np.linspace(1.65, wmax, 50)
            ef_w = EPS_INF + np.sum(S2_f[:, None] / (wT_f[:, None] ** 2 - ws[None, :] ** 2 - 1j * ws[None, :] * gam_v[:, None]), axis=0)
            eb_w = EPS_INF + np.sum(S2_b[:, None] / (wT_b[:, None] ** 2 - ws[None, :] ** 2 - 1j * ws[None, :] * gam_v[:, None]), axis=0)
            chi_w = (ef_w - 1.0) + (d_b / d_f) * (eb_w - 1.0)
            G_eff = np.real(1.0 / (1.0 / (G0 - 1j * ws) - 1j * ws * chi_w / hwp**2))
            b_fit = np.sum((G_eff - G0) * ws**2) / np.sum(ws**4)
            bf[name] = b_fit
            frac = b_fit / b_exp
            if name in ("bLaSTO18", "NdSTO25", "LaSTO27"):
                lo_fracs.append(100.0 * frac)
            else:
                hi_fracs.append(100.0 * frac)
            if frac >= 1.0:
                p_str = " oversh"
                n_overshoot += 1
            else:
                p_el = p_exp / np.sqrt(1.0 - frac)
                p_str = f"{p_el:7.3f}"
                if p_el < 1.0:
                    n_pel_lt1 += 1
                else:
                    n_pel_ge1 += 1
            print(f"{name:9s} {w1:5.2f} {eps0_eff:7.1f} | {b_exp:5.3f} {b0:6.4f} {b_fit:6.4f} {100*frac:5.1f}% | {p_exp:5.2f} {p_str}")
        jump = bf["LaSTO72"] - bf["bLaSTO73"]
        print(f"  Disorder jump Delta b (LaSTO72 - bLaSTO73) = {jump:+.4f} meV^-1 (exp = +0.0100 meV^-1)")
        assert jump > 0.0

    print(f"\nOptics summary across all 15 sample-parameter cases:")
    print(f"  bLaSTO18/NdSTO25/LaSTO27 fitted fraction of b_exp: {min(lo_fracs):.1f}% to {max(lo_fracs):.1f}% (4/9 cases overshoot b_exp)")
    print(f"  LaSTO72/bLaSTO73 fitted fraction of b_exp:         {min(hi_fracs):.1f}% to {max(hi_fracs):.1f}%")
    print(f"  Breakdown of 15 cases: {n_pel_lt1} stay at p_el < 1, {n_pel_ge1} yield finite p_el >= 1, {n_overshoot} overshoot b_exp (b_fit > b_exp).")
    assert abs(min(lo_fracs) - 60.7) < 0.2 and abs(max(lo_fracs) - 197.9) < 0.2
    assert n_pel_lt1 == 8 and n_pel_ge1 == 3 and n_overshoot == 4

    # 4c. Reproduce 120K turnover peak in bLaSTO18 near f ~ 1.95 THz (Fig. 3a of 2402.18767)
    fs = np.linspace(0.0, 2.2, 45)
    ws_f = fs * THZ_TO_MEV
    S2_120 = cochran_S2(12.1)
    wT_120 = np.array([12.1, 21.7, 67.4])
    gam_120 = np.array([4.0, 2.0, 3.0])
    ef_120 = EPS_INF + np.sum(S2_120[:, None] / (wT_120[:, None] ** 2 - ws_f[None, :] ** 2 - 1j * ws_f[None, :] * gam_120[:, None]), axis=0)
    G_120 = np.real(1.0 / (1.0 / (10.0 - 1j * ws_f) - 1j * ws_f * (ef_120 - 1.0) / 297.0**2))
    f_peak = fs[int(np.argmax(G_120))]
    assert 1.75 <= f_peak <= 2.10
    print(f"\nbLaSTO18 120 K turnover check (Fig. 3a): predicted peak at f = {f_peak:.2f} THz (exp ~ 1.95 THz)")


if __name__ == "__main__":
    run_pillar1()
    run_pillar2()
    run_pillar3()
    run_pillar4()
    print("\n" + "=" * 78)
    print(f"ALL CHECKS PASSED CLEANLY in {time.time() - t_start:.2f} s.")
    print("=" * 78)
