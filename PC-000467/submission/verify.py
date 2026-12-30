#!/usr/bin/env python3
"""
Self-contained verification script for Physics Commons PC-000467 (Revision 3):
  Conditional homogeneous-bounce barriers, conservative resonant-tunneling
  virial bounds, Q-ball two-branch energetics, and unmodified vs. modified-TDGL
  domain-wall collision audit for supercooled 3He-A -> 3He-B in 18-component
  strong-coupling GL/TDGL theory.

Dependencies: Python 3 stdlib, numpy, scipy ONLY. No network access.
Verifies every analytical identity, numerical bound, PDE residual,
Hessian spectrum, Q-ball branch, physical dipole energy scale g_D, and
1+1D TDGL collision run reported in SOLUTION.md and CHANGES.md.
Exits 0 iff all assertions pass.
"""
import os
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"
os.environ["NUMEXPR_NUM_THREADS"] = "1"

import time
import numpy as np
from scipy.optimize import minimize, brentq
from scipy.linalg import solve_banded, cholesky_banded
from scipy.sparse import csc_matrix
from scipy.sparse.linalg import eigsh
from scipy.interpolate import RegularGridInterpolator

# ==============================================================================
# PHYSICAL CONSTANTS & EXACT REGAN-WIMAN-SAULS (PRB 101, 024517, 2020) TABLE 2
# Columns: p[bar], n[nm^-3], m*/m, F0a, Tc[mK], vf[m/s], xi0[nm], b1sc..b5sc
# ==============================================================================
HBAR = 1.054571817e-34
KB = 1.380649e-23
M3 = 5.008237e-27
MU0 = 4.0 * np.pi * 1e-7
ZETA3 = 1.2020569031595942
GAMMA_3HE = 2.037894585e8  # rad / (s T)
BWC = np.array([-1.0, 2.0, 2.0, 2.0, -2.0], dtype=np.float64)

RWS_TABLE = np.array([
    [0.0,  16.28, 2.80, -0.7226, 0.929, 59.03, 77.21, -0.0098, -0.0419, -0.0132, -0.0047, -0.0899],
    [2.0,  17.41, 3.05, -0.7317, 1.181, 55.41, 57.04, -0.0127, -0.0490, -0.0161, -0.0276, -0.1277],
    [4.0,  18.21, 3.27, -0.7392, 1.388, 52.36, 45.85, -0.0155, -0.0562, -0.0184, -0.0514, -0.1602],
    [6.0,  18.85, 3.48, -0.7453, 1.560, 49.77, 38.77, -0.0181, -0.0636, -0.0202, -0.0760, -0.1880],
    [8.0,  19.34, 3.68, -0.7503, 1.705, 47.56, 33.91, -0.0207, -0.0711, -0.0216, -0.1010, -0.2119],
    [10.0, 19.75, 3.86, -0.7544, 1.828, 45.66, 30.37, -0.0231, -0.0786, -0.0226, -0.1260, -0.2324],
    [12.0, 20.16, 4.03, -0.7580, 1.934, 44.00, 27.66, -0.0254, -0.0861, -0.0233, -0.1508, -0.2503],
    [14.0, 20.60, 4.20, -0.7610, 2.026, 42.51, 25.51, -0.0275, -0.0936, -0.0239, -0.1751, -0.2660],
    [16.0, 21.01, 4.37, -0.7637, 2.106, 41.17, 23.76, -0.0295, -0.1011, -0.0243, -0.1985, -0.2801],
    [18.0, 21.44, 4.53, -0.7661, 2.177, 39.92, 22.29, -0.0314, -0.1086, -0.0247, -0.2208, -0.2930],
    [20.0, 21.79, 4.70, -0.7684, 2.239, 38.74, 21.03, -0.0330, -0.1160, -0.0249, -0.2419, -0.3051],
    [22.0, 22.96, 4.86, -0.7705, 2.293, 37.61, 19.94, -0.0345, -0.1233, -0.0252, -0.2614, -0.3167],
    [24.0, 22.36, 5.02, -0.7725, 2.339, 36.53, 18.99, -0.0358, -0.1306, -0.0255, -0.2795, -0.3280],
    [26.0, 22.54, 5.18, -0.7743, 2.378, 35.50, 18.15, -0.0370, -0.1378, -0.0258, -0.2961, -0.3392],
    [28.0, 22.71, 5.34, -0.7758, 2.411, 34.53, 17.41, -0.0381, -0.1448, -0.0262, -0.3114, -0.3502],
    [30.0, 22.90, 5.50, -0.7769, 2.438, 33.63, 16.77, -0.0391, -0.1517, -0.0265, -0.3255, -0.3611],
    [32.0, 23.22, 5.66, -0.7775, 2.463, 32.85, 16.22, -0.0402, -0.1583, -0.0267, -0.3388, -0.3717],
    [34.0, 23.87, 5.82, -0.7775, 2.486, 32.23, 15.76, -0.0413, -0.1645, -0.0268, -0.3518, -0.3815],
], dtype=np.float64)


def row_for_p(p):
    idx = np.where(np.isclose(RWS_TABLE[:, 0], p))[0]
    assert len(idx) == 1, f"Pressure {p} not in RWS_TABLE"
    return RWS_TABLE[idx[0]]


def physical_scales(row, t):
    p, n_nm3, mstar_m, F0a, Tc_mK, vf, xi0_nm = row[:7]
    Tc = Tc_mK * 1e-3
    T = t * Tc
    n_atom = n_nm3 * 1e27
    mstar = mstar_m * M3
    kf = mstar * vf / HBAR
    N0 = mstar * kf / (2.0 * np.pi**2 * HBAR**2)
    xi0 = xi0_nm * 1e-9
    xiGL = np.sqrt(7.0 * ZETA3 / 20.0) * xi0
    xiT = xiGL / np.sqrt(1.0 - t)
    alpha_abs = (1.0 / 3.0) * N0 * (1.0 - t)
    beta0 = (7.0 * ZETA3 / (240.0 * np.pi**2)) * N0 / (KB * Tc)**2
    K1 = (7.0 * ZETA3 / 60.0) * N0 * xi0**2
    tau0_wc = HBAR**2 * (7.0 * ZETA3 / (48.0 * np.pi**2)) * N0 / (KB * Tc)**2
    f_scale = alpha_abs**2 / beta0
    E_scale = f_scale * xiT**3
    Gi = N0 * xi0**3 * (KB * Tc)
    S_scale_over_hbar = (7.0 * np.pi * ZETA3 / (6.0 * np.sqrt(5.0))) * Gi
    # Thuneberg (2001, cond-mat/0005074, Eq. 51 / e.gdsimple) microscopic dipole coupling g_D:
    # g_D = (mu_0/40) * (hbar * gamma * N(0) * ln(1.1339 * 0.45 * kB * T_F / (kB * T_c)))^2,
    # with T_F = 3 * rho / (4 * N(0) * kB * m_3) = 3 * n / (4 * N(0) * kB).
    TF_thu = 3.0 * n_atom / (4.0 * N0 * KB)
    eps_c = 0.45 * KB * TF_thu
    gD_phys = (MU0 / 40.0) * (HBAR * GAMMA_3HE * N0 * np.log(1.1339 * eps_c / (KB * Tc)))**2
    xi_D_thu = np.sqrt(K1 / gD_phys)
    return {
        'p': p, 'n': n_atom, 'Tc': Tc, 'T': T, 'mstar': mstar, 'kf': kf, 'N0': N0, 'vf': vf,
        'F0a': F0a, 'xi0': xi0, 'xiGL': xiGL, 'xiT': xiT, 'K1': K1, 'tau0_wc': tau0_wc,
        'alpha_abs': alpha_abs, 'beta0': beta0, 'Gi': Gi, 'f_scale': f_scale,
        'E_scale_over_kBT': E_scale / (KB * T),
        'S_scale_over_hbar': S_scale_over_hbar,
        'gD_phys': gD_phys, 'gD_dim': gD_phys / alpha_abs, 'xi_D_thu': xi_D_thu,
    }


def bulk_energy_and_grad(A, b):
    """
    Dimensionless 18-component GL bulk free energy density and Wirtinger gradient g
    (satisfying df = 2 Re Tr(g^dag dA)) for batch A of shape (N, 3, 3).
    """
    b1, b2, b3, b4, b5 = b
    At = np.swapaxes(A, -1, -2)
    Ac = np.conj(A)
    Ad = np.swapaxes(Ac, -1, -2)
    AAt = A @ At  # symmetric: (AAt)^T = AAt
    AAd = A @ Ad  # Hermitian: (AAd)^dag = AAd
    tr_AAt = AAt[:, 0, 0] + AAt[:, 1, 1] + AAt[:, 2, 2]
    tr_AAd = (AAd[:, 0, 0] + AAd[:, 1, 1] + AAd[:, 2, 2]).real
    u3 = np.sum(AAt.real**2 + AAt.imag**2, axis=(-2, -1))
    u4 = np.sum(AAd.real**2 + AAd.imag**2, axis=(-2, -1))
    u5 = np.sum(AAd.real**2 - AAd.imag**2, axis=(-2, -1))
    e = (-tr_AAd
         + b1 * (tr_AAt.real**2 + tr_AAt.imag**2)
         + b2 * (tr_AAd * tr_AAd)
         + b3 * u3 + b4 * u4 + b5 * u5)
    g = (-A + 2.0 * (
        b1 * Ac * tr_AAt[:, None, None]
        + b2 * A * tr_AAd[:, None, None]
        + b3 * (AAt @ Ac)
        + b4 * (AAd @ A)
        + b5 * (np.conj(AAd) @ A)
    ))
    return e, g


def bulk_grad_only(A, b):
    """Fast Wirtinger gradient only (for PDE time-stepping loops)."""
    b1, b2, b3, b4, b5 = b
    At = np.swapaxes(A, -1, -2)
    Ac = np.conj(A)
    Ad = np.swapaxes(Ac, -1, -2)
    AAt = A @ At
    AAd = A @ Ad
    tr_AAt = AAt[:, 0, 0] + AAt[:, 1, 1] + AAt[:, 2, 2]
    tr_AAd = (AAd[:, 0, 0] + AAd[:, 1, 1] + AAd[:, 2, 2]).real
    return (-A + 2.0 * (
        b1 * Ac * tr_AAt[:, None, None]
        + b2 * A * tr_AAd[:, None, None]
        + b3 * (AAt @ Ac)
        + b4 * (AAd @ A)
        + b5 * (np.conj(AAd) @ A)
    ))


def bulk_grad_33N(A33, b, gD=0.0):
    """SIMD-contiguous (3, 3, N) Wirtinger gradient for bulk (+ optional dipole) PDE loops."""
    b1, b2, b3, b4, b5 = b
    tb1, tb2, tb3 = 2.0 * b1, 2.0 * b2, 2.0 * b3
    tb4p5 = 2.0 * (b4 + b5)
    tb4m5 = 2.0 * (b4 - b5)
    Ac = np.conj(A33)
    a00, a01, a02 = A33[0, 0], A33[0, 1], A33[0, 2]
    a10, a11, a12 = A33[1, 0], A33[1, 1], A33[1, 2]
    a20, a21, a22 = A33[2, 0], A33[2, 1], A33[2, 2]
    c00, c01, c02 = Ac[0, 0], Ac[0, 1], Ac[0, 2]
    c10, c11, c12 = Ac[1, 0], Ac[1, 1], Ac[1, 2]
    c20, c21, c22 = Ac[2, 0], Ac[2, 1], Ac[2, 2]
    t00 = a00 * a00 + a01 * a01 + a02 * a02
    t11 = a10 * a10 + a11 * a11 + a12 * a12
    t22 = a20 * a20 + a21 * a21 + a22 * a22
    t01 = a00 * a10 + a01 * a11 + a02 * a12
    t02 = a00 * a20 + a01 * a21 + a02 * a22
    t12 = a10 * a20 + a11 * a21 + a12 * a22
    d1 = tb1 * (t00 + t11 + t22)
    m1_00 = tb3 * t00 + d1; m1_11 = tb3 * t11 + d1; m1_22 = tb3 * t22 + d1
    m1_01 = tb3 * t01; m1_02 = tb3 * t02; m1_12 = tb3 * t12
    h00 = a00.real**2 + a00.imag**2 + a01.real**2 + a01.imag**2 + a02.real**2 + a02.imag**2
    h11 = a10.real**2 + a10.imag**2 + a11.real**2 + a11.imag**2 + a12.real**2 + a12.imag**2
    h22 = a20.real**2 + a20.imag**2 + a21.real**2 + a21.imag**2 + a22.real**2 + a22.imag**2
    h01 = a00 * c10 + a01 * c11 + a02 * c12
    h02 = a00 * c20 + a01 * c21 + a02 * c22
    h12 = a10 * c20 + a11 * c21 + a12 * c22
    d2 = tb2 * (h00 + h11 + h22) - (1.0 + (2.0 / 3.0) * gD)
    m2_00 = tb4p5 * h00 + d2; m2_11 = tb4p5 * h11 + d2; m2_22 = tb4p5 * h22 + d2
    m2_01 = tb4p5 * h01.real + 1j * (tb4m5 * h01.imag); m2_10 = np.conj(m2_01)
    m2_02 = tb4p5 * h02.real + 1j * (tb4m5 * h02.imag); m2_20 = np.conj(m2_02)
    m2_12 = tb4p5 * h12.real + 1j * (tb4m5 * h12.imag); m2_21 = np.conj(m2_12)
    out = np.empty_like(A33)
    out[0, 0] = m1_00 * c00 + m1_01 * c10 + m1_02 * c20 + m2_00 * a00 + m2_01 * a10 + m2_02 * a20
    out[0, 1] = m1_00 * c01 + m1_01 * c11 + m1_02 * c21 + m2_00 * a01 + m2_01 * a11 + m2_02 * a21
    out[0, 2] = m1_00 * c02 + m1_01 * c12 + m1_02 * c22 + m2_00 * a02 + m2_01 * a12 + m2_02 * a22
    out[1, 0] = m1_01 * c00 + m1_11 * c10 + m1_12 * c20 + m2_10 * a00 + m2_11 * a10 + m2_12 * a20
    out[1, 1] = m1_01 * c01 + m1_11 * c11 + m1_12 * c21 + m2_10 * a01 + m2_11 * a11 + m2_12 * a21
    out[1, 2] = m1_01 * c02 + m1_11 * c12 + m1_12 * c22 + m2_10 * a02 + m2_11 * a12 + m2_12 * a22
    out[2, 0] = m1_02 * c00 + m1_12 * c10 + m1_22 * c20 + m2_20 * a00 + m2_21 * a10 + m2_22 * a20
    out[2, 1] = m1_02 * c01 + m1_12 * c11 + m1_22 * c21 + m2_20 * a01 + m2_21 * a11 + m2_22 * a21
    out[2, 2] = m1_02 * c02 + m1_12 * c12 + m1_22 * c22 + m2_20 * a02 + m2_21 * a12 + m2_22 * a22
    if gD != 0.0:
        trA = gD * (a00 + a11 + a22)
        out[0, 0] += trA + gD * a00; out[1, 1] += trA + gD * a11; out[2, 2] += trA + gD * a22
        out[0, 1] += gD * a10; out[1, 0] += gD * a01
        out[0, 2] += gD * a20; out[2, 0] += gD * a02
        out[1, 2] += gD * a21; out[2, 1] += gD * a12
    return out


def potential_full_and_grad(A, b, gz=0.0, gD=0.0):
    """Bulk + Zeeman (H along z) + nuclear dipole potential and Wirtinger gradient."""
    e, g = bulk_energy_and_grad(A, b)
    if gz != 0.0:
        e = e + gz * np.sum(np.abs(A[:, 2, :])**2, axis=-1)
        g = g.copy()
        g[:, 2, :] += gz * A[:, 2, :]
    if gD != 0.0:
        trA = A[:, 0, 0] + A[:, 1, 1] + A[:, 2, 2]
        At = np.swapaxes(A, -1, -2)
        trAAc = np.real(np.sum(A * np.conj(At), axis=(-2, -1)))
        trAAd = np.sum(A.real**2 + A.imag**2, axis=(-2, -1))
        e = e + gD * (trA.real**2 + trA.imag**2 + trAAc - (2.0 / 3.0) * trAAd)
        g = g.copy()
        I3 = np.eye(3, dtype=np.complex128)[None, :, :]
        g += gD * (trA[:, None, None] * I3 + At - (2.0 / 3.0) * A)
    return e, g


def ab_params(b):
    b1, b2, b3, b4, b5 = b
    bA = b2 + b4 + b5
    bB = b1 + b2 + (b3 + b4 + b5) / 3.0
    dA = np.sqrt(1.0 / (2.0 * bA))
    dB = np.sqrt(1.0 / (2.0 * bB))
    fA = -1.0 / (4.0 * bA)
    fB = -1.0 / (4.0 * bB)
    yA = np.array([dA / np.sqrt(2.0), dA / np.sqrt(2.0), 0.0, 0.0, 0.0])
    yB = np.array([dB / np.sqrt(3.0), 0.0, dB / np.sqrt(3.0), dB / np.sqrt(3.0), 0.0])
    return yA, yB, fA, fB, bA, bB, dA, dB


def pack5_to_A(y5):
    A = np.zeros((y5.shape[0], 3, 3), dtype=np.complex128)
    A[:, 0, 0] = y5[:, 0]
    A[:, 0, 1] = 1j * y5[:, 1]
    A[:, 1, 2] = y5[:, 2]
    A[:, 2, 1] = -y5[:, 3]
    A[:, 2, 0] = 1j * y5[:, 4]
    return A


def bulk5_eg(y5, b):
    """Exact closed-form real-algebra bulk energy & gradient on the invariant 5-comp subspace."""
    b1, b2, b3, b4, b5 = b
    a1, a2, a3, a4, a5 = y5[:, 0], y5[:, 1], y5[:, 2], y5[:, 3], y5[:, 4]
    s0 = a1 * a1 + a2 * a2
    s2 = a4 * a4 + a5 * a5
    d0 = a1 * a1 - a2 * a2
    d2 = a4 * a4 - a5 * a5
    q3 = a3 * a3
    p_m = a1 * a5 - a2 * a4
    p_p = a1 * a5 + a2 * a4
    tr_d = s0 + q3 + s2
    tr_t = d0 + q3 + d2
    e = (-tr_d
         + b1 * tr_t * tr_t
         + b2 * tr_d * tr_d
         + b3 * (d0 * d0 + q3 * q3 + d2 * d2 + 2.0 * p_m * p_m)
         + b4 * (s0 * s0 + q3 * q3 + s2 * s2 + 2.0 * p_p * p_p)
         + b5 * (s0 * s0 + q3 * q3 + s2 * s2 - 2.0 * p_p * p_p))
    b45 = b4 + b5
    b4m5 = b4 - b5
    c1 = 4.0 * b1 * tr_t
    c2 = 4.0 * b2 * tr_d
    g5 = np.empty_like(y5)
    g5[:, 0] = (-2.0 + c1 + c2 + 4.0 * b3 * d0 + 4.0 * b45 * s0) * a1 + 4.0 * (b3 * p_m + b4m5 * p_p) * a5
    g5[:, 1] = (-2.0 - c1 + c2 - 4.0 * b3 * d0 + 4.0 * b45 * s0) * a2 + 4.0 * (-b3 * p_m + b4m5 * p_p) * a4
    g5[:, 2] = (-2.0 + c1 + c2 + 4.0 * (b3 + b45) * q3) * a3
    g5[:, 3] = (-2.0 + c1 + c2 + 4.0 * b3 * d2 + 4.0 * b45 * s2) * a4 + 4.0 * (-b3 * p_m + b4m5 * p_p) * a2
    g5[:, 4] = (-2.0 - c1 + c2 - 4.0 * b3 * d2 + 4.0 * b45 * s2) * a5 + 4.0 * (b3 * p_m + b4m5 * p_p) * a1
    return e, g5


def bulk5_hess(y5, b, eps=1e-6):
    H = np.zeros((y5.shape[0], 5, 5), dtype=np.float64)
    for c in range(5):
        yp = y5.copy(); yp[:, c] += eps
        ym = y5.copy(); ym[:, c] -= eps
        _, gp = bulk5_eg(yp, b)
        _, gm = bulk5_eg(ym, b)
        H[:, :, c] = (gp - gm) / (2.0 * eps)
    return H


def make_radial_grid(N, Rmax, dim, stretch=1.4, use_harmonic_tail=True):
    Omega_d = 4.0 * np.pi if dim == 3 else 2.0 * np.pi**2
    s = np.linspace(0.0, 1.0, N)
    r = Rmax * (0.3 * s + 0.7 * (s ** stretch))
    dr = np.diff(r)
    r_mid = 0.5 * (r[:-1] + r[1:])
    vol_seg = Omega_d * (r[1:]**dim - r[:-1]**dim) / dim
    grad_w = vol_seg / (dr**2)
    vol_node = np.zeros(N)
    vol_node[0] = Omega_d * (r_mid[0]**dim) / dim
    vol_node[1:-1] = Omega_d * (r_mid[1:]**dim - r_mid[:-1]**dim) / dim
    vol_node[-1] = Omega_d * (Rmax**dim - r_mid[-1]**dim) / dim
    tail_w = Omega_d * (dim - 2) * (Rmax**(dim - 2)) if use_harmonic_tail else 0.0
    return r, dr, grad_w, vol_node, tail_w, Omega_d


def assemble_banded_5(H_loc, dg, w_up, w_dn, n_free):
    """Vectorized assembly of 5-component block-tridiagonal Jacobian in LAPACK banded format."""
    bw = 5
    ab = np.zeros((2 * bw + 1, 5 * n_free), dtype=np.float64)
    H_d = H_loc.copy()
    H_d[:, np.arange(5), np.arange(5)] += dg[:, None]
    base_idx = 5 * np.arange(n_free)
    for rl in range(5):
        for cl in range(5):
            ab[bw + rl - cl, base_idx + cl] = H_d[:, rl, cl]
    ab[0, 5:] = w_up
    ab[2 * bw, :-5] = w_dn
    return ab


def newton_polish_5(y5_init, b, r, grad_w, vol_node, tail_w, yA, fA, dim,
                    use_harmonic_tail=True, max_iter=35, tol=1e-12):
    N = len(r)
    n_free = N if use_harmonic_tail else N - 1
    y = y5_init.copy()
    if not use_harmonic_tail:
        y[-1] = yA

    def residual(yv):
        _, g5 = bulk5_eg(yv, b)
        F = vol_node[:, None] * g5
        dy = yv[1:] - yv[:-1]
        F[:-1] -= 2.0 * grad_w[:, None] * dy
        F[1:] += 2.0 * grad_w[:, None] * dy
        if use_harmonic_tail:
            F[-1] += 2.0 * tail_w * (yv[-1] - yA)
        return F[:n_free]

    bw = 5
    inv_v = 1.0 / vol_node[:n_free]
    dg = np.zeros(n_free, dtype=np.float64)
    dg[1:] += 2.0 * grad_w[:n_free - 1]
    dg[:min(n_free, N - 1)] += 2.0 * grad_w[:min(n_free, N - 1)]
    if use_harmonic_tail:
        dg[-1] += 2.0 * tail_w
    dg *= inv_v
    w_up = np.repeat(-2.0 * grad_w[:n_free - 1] * inv_v[:-1], 5)
    w_dn = np.repeat(-2.0 * grad_w[:n_free - 1] * inv_v[1:], 5)

    iters = 0
    for it in range(max_iter):
        F = residual(y)
        F_eq = F * inv_v[:, None]
        if float(np.max(np.abs(F_eq))) < tol:
            break
        H_loc = bulk5_hess(y[:n_free], b)
        ab = assemble_banded_5(H_loc, dg, w_up, w_dn, n_free)
        dy_step = -solve_banded((bw, bw), ab, F_eq.ravel()).reshape(n_free, 5)
        max_step = float(np.max(np.abs(dy_step)))
        if max_step < 0.05:
            y[:n_free] += dy_step
        else:
            alpha = min(1.0, 0.25 / max_step)
            norm0 = float(np.linalg.norm(F_eq))
            for _ in range(10):
                y_try = y.copy()
                y_try[:n_free] += alpha * dy_step
                if float(np.linalg.norm(residual(y_try) * inv_v[:, None])) < norm0 or alpha < 1e-3:
                    y = y_try
                    break
                alpha *= 0.5
        iters = it + 1

    dy = y[1:] - y[:-1]
    G = float(np.sum(grad_w * np.sum(dy**2, axis=1)))
    if use_harmonic_tail:
        G += float(tail_w * np.sum((y[-1] - yA)**2))
    e, _ = bulk5_eg(y, b)
    V = float(np.sum(vol_node * (e - fA)))
    E = G + V
    vir = abs((dim - 2.0) * G + dim * V) / max(1e-15, (dim - 2.0) * G)

    A_full = pack5_to_A(y)
    _, gA_full = bulk_energy_and_grad(A_full, b)
    F18 = 2.0 * vol_node[:, None, None] * gA_full
    dA = A_full[1:] - A_full[:-1]
    F18[:-1] -= 2.0 * grad_w[:, None, None] * dA
    F18[1:] += 2.0 * grad_w[:, None, None] * dA
    if use_harmonic_tail:
        F18[-1] += 2.0 * tail_w * (A_full[-1] - pack5_to_A(yA[None])[0])
    res18 = float(np.max(np.abs(F18[:n_free]) / (2.0 * vol_node[:n_free, None, None])))
    return {'E': E, 'G': G, 'V': V, 'vir': vir, 'res18': res18, 'iters': iters, 'r': r, 'y': y, 'e': e}


def solve_bounce_5(b, dim=3, N=350, Rmax=120.0, R0=None, stretch=1.4,
                   use_harmonic_tail=True, y_warm=None, r_warm=None):
    yA, yB, fA, fB, _, _, _, _ = ab_params(b)
    r, dr, grad_w, vol_node, tail_w, Omega_d = make_radial_grid(N, Rmax, dim, stretch, use_harmonic_tail)
    n_free = N if use_harmonic_tail else N - 1

    if y_warm is not None and r_warm is not None:
        def interp_warm(rw):
            yi = np.empty((N, 5), dtype=np.float64)
            for c in range(5):
                yi[:, c] = np.interp(r, rw, y_warm[:, c])
                beyond = r > rw[-1]
                if np.any(beyond):
                    yi[beyond, c] = yA[c] + (y_warm[-1, c] - yA[c]) * (rw[-1] / r[beyond])**(dim - 2)
            return yi

        y0 = interp_warm(r_warm)
        # Project warm start onto target virial manifold before Newton polish
        dy0 = y0[1:] - y0[:-1]
        G0 = float(np.sum(grad_w * np.sum(dy0**2, axis=1))) + (float(tail_w * np.sum((y0[-1] - yA)**2)) if use_harmonic_tail else 0.0)
        e0, _ = bulk5_eg(y0, b)
        V0 = float(np.sum(vol_node * (e0 - fA)))
        if V0 < -1e-6:
            lam_w = np.sqrt(dim * (-V0) / ((dim - 2.0) * G0))
            if abs(lam_w - 1.0) > 0.05 and 0.25 < lam_w < 4.0:
                y0 = interp_warm(r_warm / lam_w)
        out = newton_polish_5(y0, b, r, grad_w, vol_node, tail_w, yA, fA, dim, use_harmonic_tail, max_iter=40)
        if out['res18'] < 1e-10 and out['V'] < -1e-6:
            return out

    if R0 is None:
        R0 = max(6.0, 1.0 * (dim - 1) * abs(fB) / max(1e-6, fA - fB))
    if R0 > 0.45 * Rmax:
        Rmax = max(Rmax, 3.0 * R0)
        r, dr, grad_w, vol_node, tail_w, Omega_d = make_radial_grid(N, Rmax, dim, stretch, use_harmonic_tail)

    c_d = (2.0 / dim) * ((dim - 2.0) / dim) ** ((dim - 2.0) / 2.0)
    w_pre = np.sqrt(vol_node[:n_free] + 1e-6 * np.mean(vol_node))
    R_cur = R0
    for _ in range(15):
        prof = 0.5 * (1.0 - np.tanh((r - R_cur) / 2.5))
        y0 = (1.0 - prof[:, None]) * yA[None] + prof[:, None] * yB[None]
        e0, _ = bulk5_eg(y0, b)
        if float(np.sum(vol_node * (e0 - fA))) < -1e-2:
            break
        R_cur *= 1.35

    def unpack_u(u):
        yv = np.empty((N, 5), dtype=np.float64)
        yv[:n_free] = yA[None] + u.reshape(n_free, 5) / w_pre[:, None]
        if not use_harmonic_tail:
            yv[-1] = yA
        return yv

    def obj_grad(u):
        yv = unpack_u(u)
        dy = yv[1:] - yv[:-1]
        G = float(np.sum(grad_w * np.sum(dy**2, axis=1)))
        if use_harmonic_tail:
            G += float(tail_w * np.sum((yv[-1] - yA)**2))
        e, g5 = bulk5_eg(yv, b)
        V = float(np.sum(vol_node * (e - fA)))
        if V >= -1e-12:
            return 1e12, np.zeros_like(u)
        negV = -V
        val = c_d * G**(dim / 2.0) / negV**((dim - 2.0) / 2.0)
        gG = np.zeros_like(yv)
        gG[:-1] -= 2.0 * grad_w[:, None] * dy
        gG[1:] += 2.0 * grad_w[:, None] * dy
        if use_harmonic_tail:
            gG[-1] += 2.0 * tail_w * (yv[-1] - yA)
        gV = vol_node[:, None] * g5
        gy = ((dim / 2.0) * val / G) * gG + (((dim - 2.0) / 2.0) * val / negV) * gV
        return float(val), (gy[:n_free] / w_pre[:, None]).ravel()

    u0 = ((y0[:n_free] - yA[None]) * w_pre[:, None]).ravel()
    res = minimize(obj_grad, u0, jac=True, method='L-BFGS-B',
                   options={'maxiter': 800, 'ftol': 1e-14, 'gtol': 1e-9, 'maxcor': 35})
    y_lb = unpack_u(res.x)
    dy = y_lb[1:] - y_lb[:-1]
    G = float(np.sum(grad_w * np.sum(dy**2, axis=1))) + (float(tail_w * np.sum((y_lb[-1] - yA)**2)) if use_harmonic_tail else 0.0)
    e, _ = bulk5_eg(y_lb, b)
    V = float(np.sum(vol_node * (e - fA)))
    lam = np.sqrt(dim * (-V) / ((dim - 2.0) * G))
    r_p = r / lam
    grad_w_p = grad_w / (lam**(dim - 2))
    vol_node_p = vol_node / (lam**dim)
    tail_w_p = Omega_d * (dim - 2) * (r_p[-1]**(dim - 2)) if use_harmonic_tail else 0.0
    return newton_polish_5(y_lb, b, r_p, grad_w_p, vol_node_p, tail_w_p, yA, fA, dim, use_harmonic_tail, max_iter=35)


# ==============================================================================
# SUITE 1: BULK A-PHASE SPECTRUM, NO-SPINODAL, VOLOVIK VALLEY, NO 3RD MINIMUM
# ==============================================================================
def suite1_bulk_stability():
    print("\n[Suite 1] Bulk A-phase 18x18 Hessian, Volovik flat valley & global minima search")
    rng_f = np.random.default_rng(101)
    A_chk = rng_f.standard_normal((200, 3, 3)) + 1j * rng_f.standard_normal((200, 3, 3))
    b_chk = BWC + 0.37 * row_for_p(34.0)[7:12]
    e_fast, g_fast = bulk_energy_and_grad(A_chk, b_chk)
    b1, b2, b3, b4, b5 = b_chk
    At = np.swapaxes(A_chk, -1, -2); Ad = np.conj(At)
    AAt = A_chk @ At; AAd = A_chk @ Ad
    e_ref = (-np.real(np.trace(AAd, axis1=-2, axis2=-1))
             + b1 * np.abs(np.trace(AAt, axis1=-2, axis2=-1))**2
             + b2 * np.real(np.trace(AAd, axis1=-2, axis2=-1))**2
             + b3 * np.real(np.einsum('nij,nji->n', AAt, np.conj(AAt)))
             + b4 * np.real(np.einsum('nij,nji->n', AAd, AAd))
             + b5 * np.real(np.einsum('nij,nji->n', AAd, np.conj(AAd))))
    g_ref = (-A_chk + 2.0 * (b1 * np.conj(A_chk) * np.trace(AAt, axis1=-2, axis2=-1)[:, None, None]
                             + b2 * A_chk * np.real(np.trace(AAd, axis1=-2, axis2=-1))[:, None, None]
                             + b3 * (AAt @ np.conj(A_chk)) + b4 * (AAd @ A_chk) + b5 * (np.conj(A_chk) @ At @ A_chk)))
    assert float(np.max(np.abs(e_fast - e_ref)) / np.max(np.abs(e_ref))) < 1e-14
    assert float(np.max(np.abs(g_fast - g_ref)) / np.max(np.abs(g_ref))) < 1e-14
    assert float(np.max(np.abs(bulk_grad_only(A_chk, b_chk) - g_ref)) / np.max(np.abs(g_ref))) < 1e-14
    g33_chk = bulk_grad_33N(np.ascontiguousarray(A_chk.transpose(1, 2, 0)), b_chk, gD=0.0).transpose(2, 0, 1)
    assert float(np.max(np.abs(g33_chk - g_ref)) / np.max(np.abs(g_ref))) < 1e-13
    _, g_dip_ref = potential_full_and_grad(A_chk, b_chk, gz=0.0, gD=0.02)
    g33_dip = bulk_grad_33N(np.ascontiguousarray(A_chk.transpose(1, 2, 0)), b_chk, gD=0.02).transpose(2, 0, 1)
    assert float(np.max(np.abs(g33_dip - g_dip_ref)) / np.max(np.abs(g_dip_ref))) < 1e-13

    max_spec_err = 0.0
    min_soft_mass2 = 1e99
    eps = 1e-6
    for row in RWS_TABLE:
        for t in (0.01, 0.3, 0.6):
            b = BWC + t * row[7:12]
            b1, b2, b3, b4, b5 = b
            b245 = b2 + b4 + b5
            dA = np.sqrt(1.0 / (2.0 * b245))
            A_A = np.zeros((3, 3), dtype=np.complex128)
            A_A[0, 0] = dA / np.sqrt(2.0); A_A[0, 1] = 1j * dA / np.sqrt(2.0)
            H = np.zeros((18, 18))
            for c in range(18):
                Ap = A_A.copy(); Am = A_A.copy()
                ri = c // 9; ij = c % 9; ci, cj = ij // 3, ij % 3
                d = eps if ri == 0 else 1j * eps
                Ap[ci, cj] += d; Am[ci, cj] -= d
                _, gp = bulk_energy_and_grad(Ap[None], b)
                _, gm = bulk_energy_and_grad(Am[None], b)
                H[:, c] = 2.0 * np.concatenate([(gp[0] - gm[0]).real.ravel(),
                                                (gp[0] - gm[0]).imag.ravel()]) / (2.0 * eps)
            evals_num = np.sort(np.linalg.eigvalsh(0.5 * (H + H.T)))
            evals_th = np.sort(np.array(
                [0.0] * 5
                + [-2.0 * (b4 + b5) / b245] * 4
                + [4.0 * (b1 + b3) / b245] * 2
                + [2.0 * (b3 - b4 - b5) / b245] * 4
                + [4.0] * 1
                + [-4.0 * b5 / b245] * 2
            ))
            max_spec_err = max(max_spec_err, float(np.max(np.abs(evals_num - evals_th))))
            min_soft_mass2 = min(min_soft_mass2, -2.0 * (b4 + b5) / b245)
    assert max_spec_err < 1e-8, f"Spectrum mismatch: {max_spec_err}"
    assert min_soft_mass2 > 0.0, "Spinodal found!"
    print(f"  PASS: All 18 Hessian eigenvalues match closed form across 54 (P,T) pts (max err {max_spec_err:.2e});")
    print(f"        min soft-mode eigenvalue at T=0.01 Tc: {min_soft_mass2:.6f} > 0 (NO bulk spinodal).")

    ths = np.linspace(0.0, 0.5 * np.pi, 40)
    max_val_err = 0.0
    for b in [BWC, BWC + 0.3 * row_for_p(34.0)[7:12]]:
        b1, b2, b3, b4, b5 = b
        As = np.zeros((len(ths), 3, 3), dtype=np.complex128)
        As[:, 0, 0] = 1.0 / np.sqrt(2.0)
        As[:, 0, 1] = 1j * np.cos(ths) / np.sqrt(2.0)
        As[:, 1, 2] = np.sin(ths) / np.sqrt(2.0)
        e, _ = bulk_energy_and_grad(As, b)
        beta_num = e + 1.0
        beta_th = (b2 + b4 + b5) - (b4 + b5) * np.sin(ths)**2 + (b1 + 0.5 * (b3 + b4 + b5)) * np.sin(ths)**4
        max_val_err = max(max_val_err, float(np.max(np.abs(beta_num - beta_th))))
    assert max_val_err < 1e-14
    print(f"  PASS: Exact Volovik valley formula beta(theta) verified to {max_val_err:.2e} (identically flat at weak coupling).")

    rng_chk = np.random.default_rng(7)
    y_chk = rng_chk.standard_normal((500, 5))
    e5_f, g5_f = bulk5_eg(y_chk, b_chk)
    e18_r, g18_r = bulk_energy_and_grad(pack5_to_A(y_chk), b_chk)
    g5_r = np.column_stack([2*g18_r[:,0,0].real, 2*g18_r[:,0,1].imag, 2*g18_r[:,1,2].real,
                            -2*g18_r[:,2,1].real, 2*g18_r[:,2,0].imag])
    assert float(np.max(np.abs(e5_f - e18_r))) < 1e-12 and float(np.max(np.abs(g5_f - g5_r))) < 1e-12

    rng = np.random.default_rng(2026)
    total_other = 0
    for p_t, t_t in [(22.0, 0.5), (34.0, 0.3), (34.0, 0.6)]:
        b = BWC + t_t * row_for_p(p_t)[7:12]
        _, _, fA, fB, _, _, _, _ = ab_params(b)
        def fg(x):
            A = (x[:9] + 1j * x[9:]).reshape(1, 3, 3)
            e, g = bulk_energy_and_grad(A, b)
            return float(e[0]), 2.0 * np.concatenate([g[0].real.ravel(), g[0].imag.ravel()])
        nA = nB = nO = 0
        for _ in range(120):
            r = minimize(fg, 0.4 * rng.standard_normal(18), jac=True, method='BFGS',
                         options={'gtol': 1e-10, 'maxiter': 500})
            if abs(r.fun - fB) < 1e-6: nB += 1
            elif abs(r.fun - fA) < 1e-6: nA += 1
            else: nO += 1
        total_other += nO
        print(f"  Multi-start (P={p_t:4.1f}, T/Tc={t_t}): 120 starts -> B:{nB}, A:{nA}, other:{nO}")
    assert total_other == 0, "Unexpected third local minimum found!"
    print("  PASS: Zero third local minima ('A'' subphases) in 360 random 18-component starts.")


# ==============================================================================
# SUITE 2: WEAK-COUPLING (beta_45=0, V_bar=0) TWO-SCALE HARMONIC-TAIL FLOOR
# ==============================================================================
def suite2_weak_coupling_floor():
    print("\n[Suite 2] Weak-coupling (beta_45=0, V_bar=0) two-scale bounce floor & 18-comp Hessian")
    wc = {}
    for dim in (3, 4):
        prev = None
        vals = []
        for (N, Rmax) in [(250, 80.0), (400, 150.0), (600, 250.0), (1000, 450.0)]:
            out = solve_bounce_5(BWC, dim=dim, N=N, Rmax=Rmax, R0=6.0, stretch=1.5,
                                 use_harmonic_tail=True,
                                 y_warm=(prev['y'] if prev else None),
                                 r_warm=(prev['r'] if prev else None))
            assert out['res18'] < 1e-11, f"d={dim} N={N} res18={out['res18']}"
            assert out['vir'] < (3e-3 if N == 250 else 1e-3), f"d={dim} N={N} vir={out['vir']}"
            vals.append(out['E'])
            prev = out
            print(f"  d={dim} N={N:4d} Rmax={out['r'][-1]:5.1f}: E={out['E']:12.6f}, vir={out['vir']:.2e}, res18={out['res18']:.2e}")
        rel_conv = abs(vals[-1] - vals[-2]) / vals[-1]
        assert rel_conv < 2e-4, f"d={dim} convergence {rel_conv}"
        yA = ab_params(BWC)[0]
        dnorm = np.linalg.norm(prev['y'] - yA[None], axis=1)
        mask = (prev['r'] > 100.0) & (prev['r'] < 400.0)
        slope = float(np.polyfit(np.log(prev['r'][mask]), np.log(dnorm[mask]), 1)[0])
        assert abs(slope + (dim - 2)) < 2e-3, f"d={dim} tail slope {slope}"
        print(f"  PASS d={dim}: converged E={vals[-1]:.6f} (conv {rel_conv:.2e}), tail slope={slope:.6f} (theory -{dim-2}.0)")
        wc[dim] = prev

    out80 = solve_bounce_5(BWC, dim=3, N=80, Rmax=80.0, stretch=1.3,
                           y_warm=wc[3]['y'], r_warm=wc[3]['r'])
    A80 = pack5_to_A(out80['y'])
    r80 = out80['r']; dr80 = np.diff(r80); rm80 = 0.5 * (r80[:-1] + r80[1:])
    gw80 = (4.0 * np.pi * (r80[1:]**3 - r80[:-1]**3) / 3.0) / dr80**2
    vn80 = np.zeros(80); vn80[0] = 4*np.pi*rm80[0]**3/3; vn80[1:-1] = 4*np.pi*(rm80[1:]**3-rm80[:-1]**3)/3; vn80[-1] = 4*np.pi*(r80[-1]**3-rm80[-1]**3)/3
    tw80 = 4.0 * np.pi * r80[-1]
    eps = 1e-6
    Hloc = np.zeros((80, 18, 18))
    for c in range(18):
        Ap = A80.copy(); Am = A80.copy()
        ri = c // 9; ij = c % 9; ci, cj = ij // 3, ij % 3
        d = eps if ri == 0 else 1j * eps
        Ap[:, ci, cj] += d; Am[:, ci, cj] -= d
        _, gp = bulk_energy_and_grad(Ap, BWC)
        _, gm = bulk_energy_and_grad(Am, BWC)
        gp18 = 2.0 * np.stack([gp.real, gp.imag], axis=1).reshape(80, 18)
        gm18 = 2.0 * np.stack([gm.real, gm.imag], axis=1).reshape(80, 18)
        Hloc[:, :, c] = vn80[:, None] * (gp18 - gm18) / (2.0 * eps)
    H_full = np.zeros((1440, 1440))
    for i in range(80):
        dg = (2*gw80[i-1] if i > 0 else 0) + (2*gw80[i] if i < 79 else 0) + (2*tw80 if i == 79 else 0)
        blk = Hloc[i].copy(); blk[np.arange(18), np.arange(18)] += dg
        H_full[18*i:18*(i+1), 18*i:18*(i+1)] = blk
    for i in range(79):
        w = -2.0 * gw80[i]; idx = np.arange(18)
        H_full[18*i + idx, 18*(i+1) + idx] = w
        H_full[18*(i+1) + idx, 18*i + idx] = w
    inv_sm = np.repeat(1.0 / np.sqrt(2.0 * vn80), 18)
    H_sym = 0.5 * ((H_full * inv_sm[:, None]) * inv_sm[None, :] + ((H_full * inv_sm[:, None]) * inv_sm[None, :]).T)
    ev = np.linalg.eigvalsh(H_sym)
    n_neg = int(np.sum(ev < -1e-6))
    n_zero = int(np.sum(np.abs(ev) <= 1e-6))
    assert n_neg == 1 and n_zero == 2, f"Expected index-1 + 2 zero modes, got neg={n_neg}, zero={n_zero}"
    print(f"  PASS: Full 18-component radial Hessian (1440x1440) has EXACTLY 1 negative eigenvalue ({ev[0]:.6f}),")
    print(f"        2 symmetry zero modes ({ev[1]:.2e}, {ev[2]:.2e}), and 1437 strictly positive eigenvalues (>= {ev[3]:.6f}).")

    def check_angular_harmonics(b_cur, dim, N_list, Rmax, y_w, r_w, label):
        Omega_d = 4.0 * np.pi if dim == 3 else 2.0 * np.pi**2
        l1_ev0 = []
        last_summary = None
        for N in N_list:
            out = solve_bounce_5(b_cur, dim=dim, N=N, Rmax=Rmax, stretch=1.4,
                                 use_harmonic_tail=True, y_warm=y_w, r_warm=r_w)
            assert out['res18'] < 1e-10, f"{label} N={N} res18={out['res18']}"
            y_w, r_w = out['y'], out['r']
            A = pack5_to_A(out['y'])
            r = out['r']; dr = np.diff(r); rm = 0.5 * (r[:-1] + r[1:])
            gw = (Omega_d * (r[1:]**dim - r[:-1]**dim) / dim) / (dr**2)
            vn = np.zeros(N)
            vn[0] = Omega_d * (rm[0]**dim) / dim
            vn[1:-1] = Omega_d * (rm[1:]**dim - rm[:-1]**dim) / dim
            vn[-1] = Omega_d * (r[-1]**dim - rm[-1]**dim) / dim
            w_cent = np.zeros(N)
            if dim == 3:
                w_cent[1:-1] = Omega_d * (rm[1:] - rm[:-1])
                w_cent[-1] = Omega_d * (r[-1] - rm[-1])
            else:
                w_cent[1:-1] = Omega_d * 0.5 * (rm[1:]**2 - rm[:-1]**2)
                w_cent[-1] = Omega_d * 0.5 * (r[-1]**2 - rm[-1]**2)
            Hloc = np.zeros((N, 18, 18))
            for c in range(18):
                Ap = A.copy(); Am = A.copy()
                ri = c // 9; ij = c % 9; ci, cj = ij // 3, ij % 3
                d_step = eps if ri == 0 else 1j * eps
                Ap[:, ci, cj] += d_step; Am[:, ci, cj] -= d_step
                _, gp = bulk_energy_and_grad(Ap, b_cur)
                _, gm = bulk_energy_and_grad(Am, b_cur)
                gp18 = 2.0 * np.stack([gp.real, gp.imag], axis=1).reshape(N, 18)
                gm18 = 2.0 * np.stack([gm.real, gm.imag], axis=1).reshape(N, 18)
                Hloc[:, :, c] = vn[:, None] * (gp18 - gm18) / (2.0 * eps)
            Hloc = 0.5 * (Hloc + np.swapaxes(Hloc, -1, -2))

            dA_dr = np.zeros_like(A)
            dA_dr[1:-1] = (A[2:] - A[:-2]) / (r[2:, None, None] - r[:-2, None, None])
            dA_dr[-1] = (A[-1] - A[-2]) / (r[-1] - r[-2])
            psi_tr = (np.sqrt(2.0 * vn[1:, None]) * np.stack([dA_dr[1:].real, dA_dr[1:].imag], axis=1).reshape(N - 1, 18)).ravel()
            psi_tr /= np.linalg.norm(psi_tr)

            spec = {}
            for l in (0, 1, 2):
                i0 = 0 if l == 0 else 1
                M = N - i0
                inv_s = 1.0 / np.sqrt(2.0 * vn[i0:])
                tw_l = Omega_d * (l + dim - 2) * (r[-1]**(dim - 2))
                cent = l * (l + dim - 2)
                dg_all = np.zeros(M)
                for k in range(M):
                    i = i0 + k
                    dg_all[k] = ((2.0 * gw[i - 1] if i > 0 else 0.0)
                                 + (2.0 * gw[i] if i < N - 1 else 0.0)
                                 + (2.0 * tw_l if i == N - 1 else 0.0)
                                 + (2.0 * cent * w_cent[i] if l >= 1 else 0.0))
                blks = Hloc[i0:].copy()
                blks[:, np.arange(18), np.arange(18)] += dg_all[:, None]
                blks *= (inv_s**2)[:, None, None]
                base = 18 * np.arange(M)
                rr_b, cc_b = np.meshgrid(np.arange(18), np.arange(18), indexing='ij')
                k_idx = np.arange(M - 1); c_idx = np.arange(18)
                w_off = -2.0 * gw[i0:N - 1] * inv_s[:-1] * inv_s[1:]
                r_off = (18 * k_idx[:, None] + c_idx[None]).ravel()
                c_off = (18 * (k_idx + 1)[:, None] + c_idx[None]).ravel()
                d_off = np.repeat(w_off, 18)

                ab = np.zeros((19, 18 * M))
                for rl in range(18):
                    for cl in range(rl + 1):
                        ab[rl - cl, base + cl] = blks[:, rl, cl]
                ab[18, r_off] = d_off
                sigma = -0.25 if l == 0 else -1e-2
                ab_sh = ab.copy(); ab_sh[0, :] -= sigma
                cholesky_banded(ab_sh, lower=True)
                if l >= 1:
                    cholesky_banded(ab, lower=True)
                H_sp = csc_matrix(
                    (np.concatenate([blks.ravel(), d_off, d_off]),
                     (np.concatenate([(base[:, None, None] + rr_b[None]).ravel(), r_off, c_off]),
                      np.concatenate([(base[:, None, None] + cc_b[None]).ravel(), c_off, r_off]))),
                    shape=(18 * M, 18 * M),
                )
                ev_l, vecs_l = eigsh(H_sp, k=5, sigma=sigma, which='LM', tol=1e-11)
                order = np.argsort(ev_l)
                ev_l = ev_l[order]; vecs_l = vecs_l[:, order]
                ov_l = float(abs(np.dot(vecs_l[:, 0], psi_tr))) if l == 1 else None
                spec[l] = (ev_l, ov_l)
            assert spec[0][0][0] < -1e-3 and abs(spec[0][0][1]) < 1e-6 and abs(spec[0][0][2]) < 1e-6 and spec[0][0][3] > 1e-5
            assert spec[1][0][0] > 0.0 and spec[1][0][1] > spec[1][0][0]
            assert spec[2][0][0] > 1e-4
            l1_ev0.append(spec[1][0][0])
            last_summary = (N, spec)
        N_fin, sp = last_summary
        assert sp[1][1] > 0.9999, f"{label} l=1 translation overlap {sp[1][1]}"
        conv_str = ""
        if len(l1_ev0) >= 2:
            rat = l1_ev0[-2] / l1_ev0[-1]
            assert 3.5 < rat < 4.5, f"{label} l=1 O(1/N^2) ratio {rat}"
            conv_str = f", O(1/N^2) ratio={rat:.2f}"
        print(f"  PASS Angular stability [{label}, d={dim}, N={N_fin} ({18*N_fin}x{18*N_fin})]:")
        print(f"        l=0: index-1 ({sp[0][0][0]:.5f}), 2 zeros ({sp[0][0][1]:.2e}), next={sp[0][0][3]:.3e};")
        print(f"        l=1 (Cholesky SPD): trans mode={sp[1][0][0]:.3e} (ov(A')={sp[1][1]:.6f}{conv_str}), next={sp[1][0][1]:.3e};")
        print(f"        l=2 (Cholesky SPD => ALL l>=2 SPD): min={sp[2][0][0]:.3e} > 0.")

    check_angular_harmonics(BWC, 3, [120, 240, 480], 120.0, wc[3]['y'], wc[3]['r'], "Weak coupling")
    check_angular_harmonics(BWC, 4, [120, 240, 480], 120.0, wc[4]['y'], wc[4]['r'], "Weak coupling")
    b34_03_ang = BWC + 0.30 * row_for_p(34.0)[7:12]
    o34_ang = solve_bounce_5(b34_03_ang, dim=3, N=250, Rmax=120.0, stretch=1.4, y_warm=wc[3]['y'], r_warm=wc[3]['r'])
    check_angular_harmonics(b34_03_ang, 3, [300], 120.0, o34_ang['y'], o34_ang['r'], "34 bar, 0.30 Tc")
    return wc


# ==============================================================================
# SUITE 3: FULL (P, T) PHASE DIAGRAM, NON-THIN-WALL RATIO, TIAN ET AL., BCS, H
# ==============================================================================
def suite3_phase_diagram(wc):
    print("\n[Suite 3] (P, T) conditional bounds, non-thin-wall ratios, Tian eta(p), BCS T=0 & H")
    sc0 = physical_scales(row_for_p(0.0), 0.3)
    sc34 = physical_scales(row_for_p(34.0), 0.3)
    tau_ratio = sc34['tau0_wc'] / (5.0 * HBAR**2 * sc34['beta0'])
    s_pref = 7.0 * np.pi * ZETA3 / (6.0 * np.sqrt(5.0))
    assert abs(tau_ratio - 1.0) < 1e-14
    print(f"  Gi(0 bar) = {sc0['Gi']:.2f}, Gi(34 bar) = {sc34['Gi']:.2f}; tau0_wc / (3 hbar^2 beta_B^wc) = {tau_ratio:.12f}; S_pref = {s_pref:.6f}")

    row34 = row_for_p(34.0); bsc34 = row34[7:12]
    db_wc = BWC[0] + BWC[2]/3.0 - (2.0/3.0)*(BWC[3] + BWC[4])
    db_sc = bsc34[0] + bsc34[2]/3.0 - (2.0/3.0)*(bsc34[3] + bsc34[4])
    t_AB_34 = -db_wc / db_sc
    b_TAB = BWC + t_AB_34 * bsc34
    yA_tab, yB_tab, _, fB_tab, _, _, _, _ = ab_params(b_TAB)
    s1d = np.linspace(-30.0, 30.0, 400); ds1d = s1d[1] - s1d[0]
    prof = 0.5 * (1.0 + np.tanh(s1d / 2.5))
    y0_1d = (1.0 - prof[:, None]) * yB_tab[None] + prof[:, None] * yA_tab[None]
    def obj1d(x):
        y = y0_1d.copy(); y[1:-1] = x.reshape(-1, 5)
        dy = (y[1:] - y[:-1]) / ds1d
        Eg = ds1d * np.sum(dy**2)
        e, g5 = bulk5_eg(y, b_TAB)
        w = np.full(len(s1d), ds1d); w[0] = 0.5*ds1d; w[-1] = 0.5*ds1d
        Eb = np.sum(w * (e - fB_tab))
        g = w[:, None] * g5; g[:-1] -= 2.0 * dy; g[1:] += 2.0 * dy
        return float(Eg + Eb), g[1:-1].ravel()
    res1d = minimize(obj1d, y0_1d[1:-1].ravel(), jac=True, method='L-BFGS-B',
                     options={'ftol': 1e-15, 'gtol': 1e-11})
    sig_iso1 = res1d.fun / abs(fB_tab)
    print(f"  P=34 bar T_AB/Tc={t_AB_34:.4f}: K=1 planar tension sigma_iso1/|f_B| = {sig_iso1:.6f}")

    prev3 = wc[3]; prev4 = wc[4]
    print("  P=34 bar RWS (eta=1) non-thin-wall 18-component bounces vs thin-wall:")
    _, _, fA0, fB0, _, _, _, _ = ab_params(BWC)
    df0 = fA0 - fB0; sig0 = sig_iso1 * abs(fB0)
    E3_tw0 = (16.0 * np.pi / 3.0) * sig0**3 / df0**2
    S4_tw0 = (27.0 * np.pi**2 / 2.0) * sig0**4 / df0**3
    print(f"    t=0.00: E3_ntw={wc[3]['E']:7.2f} (ntw/TW={wc[3]['E']/E3_tw0:.4f}), "
          f"S4_ntw={wc[4]['E']:8.2f} (ntw/TW={wc[4]['E']/S4_tw0:.4f}), S4_hb(cond LB)={wc[4]['E']*sc34['S_scale_over_hbar']:.4e}")
    min_E3_kT = 1e99
    Rc3_prev = 2.0 * sig0 / df0
    Rc4_prev = 3.0 * sig0 / df0
    for t in [0.05, 0.10, 0.20, 0.30, 0.40, 0.50, 0.60, 0.70]:
        b = BWC + t * bsc34
        sc = physical_scales(row34, t)
        _, _, fA, fB, _, _, _, _ = ab_params(b)
        df = fA - fB; sig_tw = sig_iso1 * abs(fB)
        E3_tw = (16.0 * np.pi / 3.0) * sig_tw**3 / df**2
        S4_tw = (27.0 * np.pi**2 / 2.0) * sig_tw**4 / df**3
        Rc3 = 2.0 * sig_tw / df
        Rc4 = 3.0 * sig_tw / df
        Rm3 = max(120.0, 1.8 * Rc3 + 60.0) if t >= 0.40 else max(140.0, 2.5 * Rc3 + 80.0)
        Rm4 = max(120.0, 1.8 * Rc4 + 60.0) if t >= 0.40 else max(140.0, 2.5 * Rc4 + 80.0)
        st3 = 1.05 if Rc3 > 25.0 else 1.4
        st4 = 1.05 if Rc4 > 25.0 else 1.4
        N3 = 800 if t >= 0.60 else 600
        N4 = 1200 if t >= 0.70 else (800 if t >= 0.50 else 600)
        o3 = solve_bounce_5(b, dim=3, N=N3, Rmax=Rm3, R0=Rc3, stretch=st3,
                            y_warm=prev3['y'], r_warm=prev3['r'] * (Rc3 / Rc3_prev))
        o4 = solve_bounce_5(b, dim=4, N=N4, Rmax=Rm4, R0=Rc4, stretch=st4,
                            y_warm=prev4['y'], r_warm=prev4['r'] * (Rc4 / Rc4_prev))
        assert o3['res18'] < 1e-10 and o4['res18'] < 1e-10, f"Residual at t={t}: {o3['res18']}, {o4['res18']}"
        prev3 = o3; prev4 = o4; Rc3_prev = Rc3; Rc4_prev = Rc4
        E3_kT = o3['E'] * sc['E_scale_over_kBT']
        bB_rat = (b[0] + b[1] + (b[2] + b[3] + b[4]) / 3.0) / (5.0 / 3.0)
        S4_hb_wc = o4['E'] * sc['S_scale_over_hbar']
        S4_hb_sc = S4_hb_wc * np.sqrt(bB_rat)
        min_E3_kT = min(min_E3_kT, E3_kT)
        if t in (0.10, 0.20, 0.30, 0.50, 0.60, 0.70):
            print(f"    t={t:.2f}: E3_kT(cond LB)={E3_kT:.4e} (ntw/TW={o3['E']/E3_tw:.4f}), "
                  f"S4_hb(cond LB,sc)={S4_hb_sc:.4e} (ntw/TW={o4['E']/S4_tw:.4f}), res18={max(o3['res18'],o4['res18']):.1e}")

    print("  Pressure scan at t=0.20 (3D thermal cond LB) and T->0 (4D quantum cond LB):")
    prev_E3_p = 1e99; prev_S4_p = 1e99
    warm_p = wc[3]
    for p_t in (0.0, 10.0, 20.0, 22.0, 24.0, 28.0, 34.0):
        row_p = row_for_p(p_t); sc_p = physical_scales(row_p, 0.20)
        b_p = BWC + 0.20 * row_p[7:12]
        o3_p = solve_bounce_5(b_p, dim=3, N=600, Rmax=140.0, y_warm=warm_p['y'], r_warm=warm_p['r'])
        assert o3_p['res18'] < 1e-10
        warm_p = o3_p
        E3_p = o3_p['E'] * sc_p['E_scale_over_kBT']
        S4_p = wc[4]['E'] * sc_p['S_scale_over_hbar']
        assert E3_p < prev_E3_p and S4_p < prev_S4_p, f"Non-monotone pressure trend at P={p_t}"
        prev_E3_p = E3_p; prev_S4_p = S4_p
        print(f"    P={p_t:4.1f} bar (Gi={sc_p['Gi']:7.2f}): E3/kT(t=0.20, cond LB)={E3_p:.4e}, S4/hb(T->0, cond LB)={S4_p:.4e}")

    sc34_03 = physical_scales(row34, 0.30)
    b34_03 = BWC + 0.30 * bsc34
    gz_phys = (7*ZETA3/(48*np.pi**2)) * sc34_03['N0'] * (GAMMA_3HE * HBAR)**2 / ((1.0 + sc34_03['F0a']) * KB * sc34_03['Tc'])**2
    o3_H0 = solve_bounce_5(b34_03, dim=3, N=300, Rmax=140.0, y_warm=warm_p['y'], r_warm=warm_p['r'])
    yA_h, _, fA_h, _, _, _, _, _ = ab_params(b34_03)
    rh, _, gwh, vnh, twh, _ = make_radial_grid(300, 140.0, 3, 1.4, True)
    yh = np.column_stack([np.interp(rh, o3_H0['r'], o3_H0['y'][:, c]) for c in range(5)])
    hmask = np.array([0.0, 0.0, 0.0, 1.0, 1.0])
    n_h = len(rh)
    inv_vh = 1.0 / vnh
    dgh = np.zeros(n_h); dgh[1:] += 2.0 * gwh; dgh[:-1] += 2.0 * gwh; dgh[-1] += 2.0 * twh; dgh *= inv_vh
    wuh = np.repeat(-2.0 * gwh * inv_vh[:-1], 5)
    wdh = np.repeat(-2.0 * gwh * inv_vh[1:], 5)
    E_H_vals = []
    for H_mT in (50.0, 100.0, 150.0, 200.0):
        gz_dim = gz_phys * (H_mT * 1e-3)**2 / sc34_03['alpha_abs']
        for _ in range(25):
            _, g5 = bulk5_eg(yh, b34_03)
            F = vnh[:, None] * (g5 + 2.0 * gz_dim * hmask[None] * yh)
            dy = yh[1:] - yh[:-1]
            F[:-1] -= 2.0 * gwh[:, None] * dy; F[1:] += 2.0 * gwh[:, None] * dy
            F[-1] += 2.0 * twh * (yh[-1] - yA_h)
            F_eq = F * inv_vh[:, None]
            if float(np.max(np.abs(F_eq))) < 1e-11:
                break
            Hl = bulk5_hess(yh, b34_03)
            Hl[:, np.arange(5), np.arange(5)] += 2.0 * gz_dim * hmask[None]
            ab = assemble_banded_5(Hl, dgh, wuh, wdh, n_h)
            st = -solve_banded((5, 5), ab, F_eq.ravel()).reshape(n_h, 5)
            yh = yh + min(1.0, 0.2 / max(1e-12, float(np.max(np.abs(st))))) * st
        assert float(np.max(np.abs(F_eq))) < 1e-10
        dy = yh[1:] - yh[:-1]
        Gh = float(np.sum(gwh * np.sum(dy**2, axis=1)) + twh * np.sum((yh[-1] - yA_h)**2))
        eh, _ = bulk5_eg(yh, b34_03)
        Vh = float(np.sum(vnh * (eh + gz_dim * np.sum(hmask[None] * yh**2, axis=1) - fA_h)))
        E_H_vals.append(Gh + Vh)
    gz_dim_200 = gz_phys * (0.200)**2 / sc34_03['alpha_abs']
    assert o3_H0['E'] < E_H_vals[0] < E_H_vals[1] < E_H_vals[2] < E_H_vals[3]
    print(f"  PASS Magnetic field (P=34 bar, t=0.30, gz(200mT)/|a|={gz_dim_200:.4f}): "
          f"E3(0,50,100,150,200 mT) = {o3_H0['E']:.2f}, {E_H_vals[0]:.2f}, {E_H_vals[1]:.2f}, {E_H_vals[2]:.2f}, {E_H_vals[3]:.2f} (+{(E_H_vals[3]/o3_H0['E']-1)*100:.1f}% at 200 mT).")

    S4_min_T0 = wc[4]['E'] * sc34['S_scale_over_hbar']
    assert 2.49e5 < min_E3_kT < 2.51e5
    assert 9.78e4 < S4_min_T0 < 9.80e4
    print(f"  PASS: Conditional 3D thermal LB (RWS, P=34 bar, t=0.20) = {min_E3_kT:.4e} (spherical UB = {(5/3)**1.5 * min_E3_kT:.4e});")
    print(f"        Conditional 4D quantum LB (T->0, P=34 bar) = {S4_min_T0:.4e} (stretched-O4 UB = {(5/3)**1.5 * S4_min_T0:.4e}).")

    for p_t, t_AB_exp in [(24.0, 0.946), (34.0, 0.776)]:
        row = row_for_p(p_t); bsc = row[7:12]
        dbs = bsc[0] + bsc[2]/3.0 - (2.0/3.0)*(bsc[3] + bsc[4])
        eta_p = np.log(-db_wc / dbs) / np.log(t_AB_exp)
        b_t = BWC + (0.20 ** eta_p) * bsc
        sc = physical_scales(row, 0.20)
        o3_t = solve_bounce_5(b_t, dim=3, N=350, Rmax=150.0, y_warm=wc[3]['y'], r_warm=wc[3]['r'])
        assert o3_t['res18'] < 1e-10
        E3_tian = o3_t['E'] * sc['E_scale_over_kBT']
        assert E3_tian > 1.8e5
        print(f"  Tian eta({p_t:.0f} bar)={eta_p:.3f}, t=0.20: E3_kT(cond LB)={E3_tian:.4e}")

    for p_t in (0.0, 22.0, 34.0):
        row = row_for_p(p_t); bsc = row[7:12]
        cache = {'o3': wc[3], 'o4': wc[4]}
        def diff_fn(t):
            b = BWC + t * bsc
            sc = physical_scales(row, t)
            bB_rat = (b[0] + b[1] + (b[2] + b[3] + b[4]) / 3.0) / (5.0 / 3.0)
            o3 = solve_bounce_5(b, dim=3, N=250, Rmax=120.0, y_warm=cache['o3']['y'], r_warm=cache['o3']['r'])
            o4 = solve_bounce_5(b, dim=4, N=250, Rmax=120.0, y_warm=cache['o4']['y'], r_warm=cache['o4']['r'])
            cache['o3'] = o3; cache['o4'] = o4
            return o4['E'] * sc['S_scale_over_hbar'] * np.sqrt(bB_rat) - o3['E'] * sc['E_scale_over_kBT']
        t_star = brentq(diff_fn, 0.08, 0.18, xtol=2e-4)
        print(f"  Crossover P={p_t:4.1f} bar: T*/Tc = {t_star:.4f} (T* = {t_star*row[4]:.3f} mK)")
        assert 0.11 < t_star < 0.14

    x = np.linspace(0.0, 1.0 - 1e-12, 100000)
    g = 1.5 * (1.0 - x**2)
    rat_num = float(np.exp(-np.trapezoid(g * np.log(g), x)))
    rat_ex = float(np.exp(5.0 / 3.0) / 6.0)
    dmax_ex = float(0.5 * np.exp(5.0 / 6.0))
    assert abs(rat_num - rat_ex) < 1e-8
    assert abs((2.0 / 3.0) * dmax_ex**2 - rat_ex) < 1e-14
    assert (1.0 - rat_ex) < (1.0 / 6.0)
    print(f"  PASS: Exact T=0 BCS ratio f_A/f_B = e^(5/3)/6 = {rat_ex:.6f} "
          f"(Delta_max,A/Delta_B = (1/2)e^(5/6) = {dmax_ex:.6f}; df/|fB| = {1-rat_ex:.5f} < GL 0.16667).")
    return sig_iso1


# ==============================================================================
# SUITE 4: 1D ANISOTROPIC WALL & 2D AXISYMMETRIC ANISOTROPIC BOUNCE
# ==============================================================================
def suite4_anisotropic_2d(wc):
    print("\n[Suite 4] 1D anisotropic wall tension & 2D axisymmetric (rho, z) bounce")
    row34 = row_for_p(34.0); bsc34 = row34[7:12]
    db_wc = BWC[0] + BWC[2]/3.0 - (2.0/3.0)*(BWC[3] + BWC[4])
    db_sc = bsc34[0] + bsc34[2]/3.0 - (2.0/3.0)*(bsc34[3] + bsc34[4])
    b_TAB = BWC + (-db_wc / db_sc) * bsc34
    yA_t, yB_t, _, fB_t, _, _, _, _ = ab_params(b_TAB)
    A_A_t = pack5_to_A(yA_t[None])[0]; A_B_t = pack5_to_A(yB_t[None])[0]
    s1 = np.linspace(-25.0, 25.0, 240); ds1 = s1[1] - s1[0]
    prof = 0.5 * (1.0 + np.tanh(s1 / 2.5))
    A0_1 = (1.0 - prof[:, None, None]) * A_B_t[None] + prof[:, None, None] * A_A_t[None]
    rng_w = np.random.default_rng(11)
    A0_1[1:-1] += 1e-3 * prof[1:-1, None, None] * (1.0 - prof[1:-1, None, None]) * (
        rng_w.standard_normal((len(s1)-2, 3, 3)) + 1j * rng_w.standard_normal((len(s1)-2, 3, 3))
    )
    wall_sigs = {}
    for label, n_hat in [('theta=0 (n||l=z)', np.array([0., 0., 1.])),
                         ('theta=90, phi=0 (n||x)', np.array([1., 0., 0.])),
                         ('theta=90, phi=90 (n||y)', np.array([0., 1., 0.]))]:
        M_stiff = np.eye(3) + 2.0 * np.outer(n_hat, n_hat)
        n_fr = len(s1) - 2
        def obj_w18(x):
            A = np.empty((len(s1), 3, 3), dtype=np.complex128)
            A[0] = A_B_t; A[-1] = A_A_t
            xr = x.reshape(n_fr, 2, 3, 3)
            A[1:-1] = xr[:, 0] + 1j * xr[:, 1]
            dA = (A[1:] - A[:-1]) / ds1
            MdA = np.einsum('jk,nak->naj', M_stiff, dA)
            Eg = float(ds1 * np.real(np.sum(np.conj(dA) * MdA)))
            e, gp = bulk_energy_and_grad(A, b_TAB)
            w = np.full(len(s1), ds1); w[0] = 0.5*ds1; w[-1] = 0.5*ds1
            Eb = float(np.sum(w * (e - fB_t)))
            g = 2.0 * w[:, None, None] * gp
            g[:-1] -= 2.0 * MdA; g[1:] += 2.0 * MdA
            return Eg + Eb, np.stack([g[1:-1].real, g[1:-1].imag], axis=1).ravel()
        x0_w = np.stack([A0_1[1:-1].real, A0_1[1:-1].imag], axis=1).ravel()
        res_w = minimize(obj_w18, x0_w, jac=True, method='L-BFGS-B',
                         options={'maxiter': 600, 'ftol': 1e-13, 'gtol': 1e-8, 'maxcor': 25})
        wall_sigs[label] = res_w.fun / abs(fB_t)
        print(f"  18-comp 1D planar wall {label:24s}: sigma/|f_B| = {wall_sigs[label]:.5f}")
    assert wall_sigs['theta=90, phi=0 (n||x)'] < wall_sigs['theta=0 (n||l=z)'] < wall_sigs['theta=90, phi=90 (n||y)']

    def solve_2d_5(b, Nr, Nz, Rmax, R0, warm=None, maxiter=700):
        yA, yB, fA, fB, _, _, _, _ = ab_params(b)
        rho = Rmax * (0.25*np.linspace(0, 1, Nr) + 0.75*np.linspace(0, 1, Nr)**1.25)
        z = Rmax * (0.25*np.linspace(0, 1, Nz) + 0.75*np.linspace(0, 1, Nz)**1.25)
        dr = np.diff(rho); dz = np.diff(z)
        rm = 0.5*(rho[:-1]+rho[1:]); zm = 0.5*(z[:-1]+z[1:])
        wr = np.zeros(Nr); wr[0] = 0.5*rm[0]**2; wr[1:-1] = 0.5*(rm[1:]**2-rm[:-1]**2); wr[-1] = 0.5*(Rmax**2-rm[-1]**2)
        wz = np.zeros(Nz); wz[0] = zm[0]; wz[1:-1] = zm[1:]-zm[:-1]; wz[-1] = Rmax - zm[-1]
        gr_2d = 4*np.pi * ((0.5*(rho[1:]**2-rho[:-1]**2))/dr**2)[:, None] * wz[None, :]
        gz_2d = 4*np.pi * wr[:, None] * (1.0/dz)[None, :]
        vol_2d = 4*np.pi * wr[:, None] * wz[None, :]
        Kr = np.array([2.0, 2.0, 1.0, 2.0, 2.0])[None, None, :]
        Kz = np.array([1.0, 1.0, 3.0, 1.0, 1.0])[None, None, :]
        nfr = Nr - 1; nfz = Nz - 1
        w_pre = np.sqrt(vol_2d[:nfr, :nfz] + 1e-5 * np.mean(vol_2d))
        if warm is not None:
            ro, zo, yo = warm
            y0 = np.empty((Nr, Nz, 5))
            RR, ZZ = np.meshgrid(np.minimum(rho, ro[-1]), np.minimum(z, zo[-1]), indexing='ij')
            pts = np.stack([RR.ravel(), ZZ.ravel()], axis=-1)
            for c in range(5):
                y0[:, :, c] = RegularGridInterpolator((ro, zo), yo[:, :, c])(pts).reshape(Nr, Nz)
            y0[-1, :] = yA; y0[:, -1] = yA
        else:
            RR, ZZ = np.meshgrid(rho, z, indexing='ij')
            rad = np.sqrt(RR**2 + ZZ**2)
            R_cur = R0
            for _ in range(10):
                prof = 0.5 * (1.0 - np.tanh((rad - R_cur) / 2.5))
                y0 = (1.0 - prof[:, :, None]) * yA[None, None] + prof[:, :, None] * yB[None, None]
                y0[-1, :] = yA; y0[:, -1] = yA
                e0, _ = bulk5_eg(y0.reshape(-1, 5), b)
                if float(np.sum(vol_2d * (e0.reshape(Nr, Nz) - fA))) < -1.0:
                    break
                R_cur *= 1.3
        c3 = 2.0 / (3.0 * np.sqrt(3.0))
        def unpack(u):
            y = np.empty((Nr, Nz, 5)); y[-1, :] = yA; y[:, -1] = yA
            y[:nfr, :nfz] = yA[None, None] + u.reshape(nfr, nfz, 5) / w_pre[:, :, None]
            return y
        def fg(u):
            y = unpack(u)
            dyr = y[1:] - y[:-1]; dyz = y[:, 1:] - y[:, :-1]
            G = float(np.sum(gr_2d[:, :, None] * Kr * dyr**2) + np.sum(gz_2d[:, :, None] * Kz * dyz**2))
            e, g5 = bulk5_eg(y.reshape(-1, 5), b)
            e = e.reshape(Nr, Nz); g5 = g5.reshape(Nr, Nz, 5)
            V = float(np.sum(vol_2d * (e - fA)))
            if V >= -1e-10: return 1e12, np.zeros_like(u)
            val = c3 * G**1.5 / (-V)**0.5
            gG = np.zeros_like(y)
            tr = 2.0 * gr_2d[:, :, None] * Kr * dyr; gG[:-1] -= tr; gG[1:] += tr
            tz = 2.0 * gz_2d[:, :, None] * Kz * dyz; gG[:, :-1] -= tz; gG[:, 1:] += tz
            gy = (1.5 * val / G) * gG + (0.5 * val / (-V)) * (vol_2d[:, :, None] * g5)
            return float(val), (gy[:nfr, :nfz] / w_pre[:, :, None]).ravel()
        u0 = ((y0[:nfr, :nfz] - yA[None, None]) * w_pre[:, :, None]).ravel()
        res = minimize(fg, u0, jac=True, method='L-BFGS-B',
                       options={'maxiter': maxiter, 'ftol': 1e-13, 'gtol': 1e-6, 'maxcor': 25})
        y = unpack(res.x)
        dyr = y[1:] - y[:-1]; dyz = y[:, 1:] - y[:, :-1]
        G = float(np.sum(gr_2d[:, :, None] * Kr * dyr**2) + np.sum(gz_2d[:, :, None] * Kz * dyz**2))
        e, _ = bulk5_eg(y.reshape(-1, 5), b)
        V = float(np.sum(vol_2d * (e.reshape(Nr, Nz) - fA)))
        lam = np.sqrt(3.0 * (-V) / G)
        rho_p = rho / lam; z_p = z / lam
        thr = 0.2 * float(np.max(np.abs(y[:, :, 2])))
        R_hr = float(np.interp(thr, np.abs(y[:, 0, 2])[::-1], rho_p[::-1]))
        R_hz = float(np.interp(thr, np.abs(y[0, :, 2])[::-1], z_p[::-1]))
        return float(c3 * G**1.5 / (-V)**0.5), R_hr / R_hz, (rho, z, y)

    for label, b_cur, Rm, R0_g, E1_ref in [
        ("Weak coupling (T->0)", BWC, 100.0, 5.0, wc[3]['E']),
        ("P=34 bar, T=0.30 Tc", BWC + 0.30 * bsc34, 70.0, 10.0,
         solve_bounce_5(BWC + 0.30 * bsc34, dim=3, N=350, Rmax=140.0, y_warm=wc[3]['y'], r_warm=wc[3]['r'])['E']),
    ]:
        E53 = (5.0 / 3.0)**1.5 * E1_ref
        E35, asp35, w35 = solve_2d_5(b_cur, 35, 35, Rm, R0_g, maxiter=500)
        E50, asp50, _ = solve_2d_5(b_cur, 50, 50, Rm, R0_g, warm=w35, maxiter=350)
        rel_diff = abs(E50 - E35) / E50
        assert E1_ref < E50 < E53, f"Sandwich violated: {E1_ref}, {E50}, {E53}"
        assert rel_diff < 1e-2, f"2D grid convergence {rel_diff}"
        print(f"  PASS 2D {label}: 35x35={E35:.4f}, 50x50={E50:.4f} (conv {rel_diff:.2e}), "
              f"E2D/E53={E50/E53:.4f}, halo_rho/z={asp50:.3f} (sandwich {E1_ref:.2f} < {E50:.2f} < {E53:.2f})")


# ==============================================================================
# SUITE 5: 3+1D & 1+1D VIRIAL NO-GO (CONSERVATIVE, Gamma=gamma=0), POHOZAEV, K_GAMMA
# ==============================================================================
def suite5_resonant_nogo():
    print("\n[Suite 5] Conservative TDGL virial no-go (gamma=Gamma=0), Dirichlet Pohozaev, K_Gamma & Tye-Wohns")
    b_t = BWC + 0.4 * row_for_p(34.0)[7:12]
    gz_v = 0.05; gD_v = 0.02
    bA = b_t[1] + b_t[3] + b_t[4]; dA0 = np.sqrt(1.0 / (2.0 * bA))
    Ag = np.zeros((3, 3), dtype=np.complex128); Ag[0, 1] = dA0/np.sqrt(2); Ag[0, 2] = 1j*dA0/np.sqrt(2)
    def min_vac(x):
        A = (x[:9] + 1j * x[9:]).reshape(1, 3, 3)
        e, g = potential_full_and_grad(A, b_t, gz=gz_v, gD=gD_v)
        return float(e[0]), 2.0 * np.concatenate([g[0].real.ravel(), g[0].imag.ravel()])
    rv = minimize(min_vac, np.concatenate([Ag.real.ravel(), Ag.imag.ravel()]),
                  jac=True, method='BFGS', options={'gtol': 1e-13})
    A_vac = (rv.x[:9] + 1j * rv.x[9:]).reshape(3, 3)
    f_vac = float(potential_full_and_grad(A_vac[None], b_t, gz=gz_v, gD=gD_v)[0][0])

    rng = np.random.default_rng(77)
    M_pert = 0.15 * (rng.standard_normal((3, 3)) + 1j * rng.standard_normal((3, 3)))
    K_orb = np.array([3.0, 1.0, 1.0])[None, None, :]

    N = 256; L = 32.0; x = np.linspace(-L, L, N, endpoint=False); dx = x[1] - x[0]
    d1x = lambda f: (-np.roll(f,-2,0) + 8*np.roll(f,-1,0) - 8*np.roll(f,1,0) + np.roll(f,2,0)) / (12*dx)
    d2x = lambda f: (-np.roll(f,-2,0) + 16*np.roll(f,-1,0) - 30*f + 16*np.roll(f,1,0) - np.roll(f,2,0)) / (12*dx**2)
    for Gamma in (0.0, 0.25):
        A = A_vac[None] + np.exp(-(x / 3.0)**2)[:, None, None] * M_pert[None]
        V = np.zeros_like(A)
        def rhs(Av, Vv):
            _, g = potential_full_and_grad(Av, b_t, gz=gz_v, gD=gD_v)
            return Vv, 2j * Gamma * Vv + K_orb * d2x(Av) - g
        def diag(Av, Vv):
            Ax = d1x(Av); dA = Av - A_vac[None]
            T = float(dx * np.sum(np.abs(Vv)**2))
            G = float(dx * np.sum(K_orb * np.abs(Ax)**2))
            e, _ = potential_full_and_grad(Av, b_t, gz=gz_v, gD=gD_v)
            P = float(dx * np.sum(e - f_vac))
            KG = float(dx * np.real(np.sum(1j * Gamma * (Vv * np.conj(dA) - dA * np.conj(Vv)))))
            W = float(dx * np.sum(2.0 * np.real(np.conj(Vv) * (x[:, None, None] * Ax))
                                  - 2.0 * Gamma * np.imag(np.conj(dA) * (x[:, None, None] * Ax))))
            return T, G, P, KG, W
        dt = 0.002; nsteps = 800
        T0, G0, P0, KG0, W0 = diag(A, V); E0 = T0 + G0 + P0
        rhs_int = 0.0
        for n in range(nsteps):
            Tn, Gn, Pn, KGn, _ = diag(A, V)
            rhs_int += (0.5 if n == 0 else 1.0) * dt * (E0 - 2.0 * Tn - KGn - 2.0 * Gn)
            k1a, k1v = rhs(A, V)
            k2a, k2v = rhs(A + 0.5*dt*k1a, V + 0.5*dt*k1v)
            k3a, k3v = rhs(A + 0.5*dt*k2a, V + 0.5*dt*k2v)
            k4a, k4v = rhs(A + dt*k3a, V + dt*k3v)
            A += (dt / 6.0) * (k1a + 2*k2a + 2*k3a + k4a)
            V += (dt / 6.0) * (k1v + 2*k2v + 2*k3v + k4v)
        Tf, Gf, _, KGf, Wf = diag(A, V)
        rhs_int += 0.5 * dt * (E0 - 2.0 * Tf - KGf - 2.0 * Gf)
        rel = abs((Wf - W0) - rhs_int) / (abs(Wf - W0) + abs(rhs_int))
        assert rel < 5e-4, f"1+1D virial rel={rel}"
        print(f"  PASS 1+1D anisotropic virial (Gamma={Gamma:.2f}, gz={gz_v}, gD={gD_v}): rel_err={rel:.2e}")

    Nr = 250; Rmax = 24.0; r = np.linspace(0.0, Rmax, Nr); dr = r[1] - r[0]
    A3 = A_vac[None] + np.exp(-(r / 3.0)**2)[:, None, None] * M_pert[None]
    V3 = np.zeros_like(A3)
    wt3 = 4.0 * np.pi * r**2 * dr; wt3[0] = 0.0; wt3[-1] *= 0.5
    def lap3(Av):
        L3 = np.zeros_like(Av)
        L3[0] = 6.0 * (Av[1] - Av[0]) / dr**2
        L3[1:-1] = (Av[2:] - 2*Av[1:-1] + Av[:-2]) / dr**2 + (2.0 / r[1:-1, None, None]) * (Av[2:] - Av[:-2]) / (2*dr)
        return L3
    def diag3(Av, Vv):
        Ar = np.zeros_like(Av); Ar[1:-1] = (Av[2:] - Av[:-2]) / (2*dr)
        T = float(np.sum(wt3 * np.sum(np.abs(Vv)**2, axis=(1, 2))))
        G = float(np.sum(wt3 * np.sum(np.abs(Ar)**2, axis=(1, 2))))
        e, _ = potential_full_and_grad(Av, b_t, gz=gz_v, gD=gD_v)
        P = float(np.sum(wt3 * (e - f_vac)))
        W = float(np.sum(wt3 * 2.0 * np.real(np.sum(np.conj(Vv) * (r[:, None, None] * Ar), axis=(1, 2)))))
        return T, G, P, W
    dt3 = 0.002; nsteps3 = 600
    T0, G0, P0, W0 = diag3(A3, V3); E0 = T0 + G0 + P0
    int3 = 0.0
    for n in range(nsteps3):
        Tn, Gn, _, _ = diag3(A3, V3)
        int3 += (0.5 if n == 0 else 1.0) * dt3 * (3.0 * E0 - 6.0 * Tn - 2.0 * Gn)
        def rhs3(Av, Vv):
            _, g = potential_full_and_grad(Av, b_t, gz=gz_v, gD=gD_v)
            acc = lap3(Av) - g; acc[-1] = 0.0
            return Vv, acc
        k1a, k1v = rhs3(A3, V3)
        k2a, k2v = rhs3(A3 + 0.5*dt3*k1a, V3 + 0.5*dt3*k1v)
        k3a, k3v = rhs3(A3 + 0.5*dt3*k2a, V3 + 0.5*dt3*k2v)
        k4a, k4v = rhs3(A3 + dt3*k3a, V3 + dt3*k3v)
        A3 += (dt3 / 6.0) * (k1a + 2*k2a + 2*k3a + k4a)
        V3 += (dt3 / 6.0) * (k1v + 2*k2v + 2*k3v + k4v)
    Tf, Gf, _, Wf = diag3(A3, V3)
    int3 += 0.5 * dt3 * (3.0 * E0 - 6.0 * Tf - 2.0 * Gf)
    rel3 = abs((Wf - W0) - int3) / (abs(Wf - W0) + abs(int3))
    assert rel3 < 5e-4, f"3+1D virial rel={rel3}"
    print(f"  PASS 3+1D radial 18-component virial (d=3): rel_err={rel3:.2e}")

    Nb = 201; Lb = 6.0; xb = np.linspace(-Lb, Lb, Nb); dxb = xb[1] - xb[0]
    Ab = np.cos(0.5 * np.pi * xb / Lb)[:, None, None] * (0.4 * A_vac[None])
    Vb = np.zeros_like(Ab)
    def diag_box(Av, Vv):
        Ax = np.zeros_like(Av)
        Ax[1:-1] = (Av[2:] - Av[:-2]) / (2*dxb)
        Ax[0] = (-3*Av[0] + 4*Av[1] - Av[2]) / (2*dxb)
        Ax[-1] = (3*Av[-1] - 4*Av[-2] + Av[-3]) / (2*dxb)
        w = np.full(Nb, dxb); w[0] = 0.5*dxb; w[-1] = 0.5*dxb
        T = float(np.sum(w * np.sum(np.abs(Vv)**2, axis=(1, 2))))
        G = float(np.sum(w * np.sum(K_orb * np.abs(Ax)**2, axis=(1, 2))))
        e, _ = potential_full_and_grad(Av, b_t, gz=gz_v, gD=gD_v)
        P = float(np.sum(w * (e - f_vac)))
        W = float(np.sum(w * 2.0 * np.real(np.sum(np.conj(Vv) * (xb[:, None, None] * Ax), axis=(1, 2)))))
        Bp = Lb * (-float(np.sum(K_orb*np.abs(Ax[0])**2)) - f_vac) + Lb * (-float(np.sum(K_orb*np.abs(Ax[-1])**2)) - f_vac)
        return T, G, P, W, Bp
    dtb = 0.001; T0, G0, P0, W0, B0 = diag_box(Ab, Vb); E0 = T0 + G0 + P0
    intb = 0.0
    for n in range(800):
        Tn, Gn, _, _, Bn = diag_box(Ab, Vb)
        intb += (0.5 if n == 0 else 1.0) * dtb * (E0 - 2*Tn - 2*Gn - Bn)
        def rhsb(Av, Vv):
            _, g = potential_full_and_grad(Av, b_t, gz=gz_v, gD=gD_v)
            acc = np.zeros_like(Av)
            acc[1:-1] = K_orb * (Av[2:] - 2*Av[1:-1] + Av[:-2]) / dxb**2 - g[1:-1]
            return Vv, acc
        k1a, k1v = rhsb(Ab, Vb)
        k2a, k2v = rhsb(Ab + 0.5*dtb*k1a, Vb + 0.5*dtb*k1v)
        k3a, k3v = rhsb(Ab + 0.5*dtb*k2a, Vb + 0.5*dtb*k2v)
        k4a, k4v = rhsb(Ab + dtb*k3a, Vb + dtb*k3v)
        Ab += (dtb / 6.0) * (k1a + 2*k2a + 2*k3a + k4a)
        Vb += (dtb / 6.0) * (k1v + 2*k2v + 2*k3v + k4v)
    Tf, Gf, _, Wf, Bf = diag_box(Ab, Vb)
    intb += 0.5 * dtb * (E0 - 2*Tf - 2*Gf - Bf)
    relb = abs((Wf - W0) - intb) / (abs(Wf - W0) + abs(intb))
    assert relb < 2e-4
    print(f"  PASS 1+1D Dirichlet-box Pohozaev sign check: rel_err={relb:.2e}")

    for p_t in (0.0, 22.0, 34.0):
        sc = physical_scales(row_for_p(p_t), 0.3)
        EF = 0.5 * sc['mstar'] * sc['vf']**2
        L_log = np.log(EF / (KB * sc['Tc']))
        Gamma_ph = (HBAR / 12.0) * (sc['N0'] / EF) * L_log
        L_min = np.pi * np.sqrt(4.0 * sc['K1'] * sc['tau0_wc'] / (3.0 * Gamma_ph**2))
        f_max = (Gamma_ph / sc['tau0_wc']) / (2.0 * np.pi)
        print(f"  K_Gamma small-region exclusion P={p_t:4.1f} bar: L_min=R_min={L_min*1e6:.2f} um "
              f"(no-log {L_min*L_log*1e6:.1f} um), f_max={f_max*1e-6:.2f} MHz")

    W = np.linspace(0.0, np.pi, 200001)
    for (Th, Ph) in [(3.0, 5.0), (10.0, 10.0), (100.0, 20.0)]:
        PW = 4.0 / (((Th*Ph + 1/(Th*Ph))*np.cos(W))**2 + ((Th/Ph + Ph/Th)*np.sin(W))**2)
        num = float(np.trapezoid(PW, W) / np.pi)
        ex = 4.0 / (Th**2 + Ph**2 + Th**(-2) + Ph**(-2))
        assert abs(num - ex) / ex < 1e-13
    print("  PASS: Tye-Wohns phase average <P(W)> = 4/(Th^2 + Ph^2 + Th^-2 + Ph^-2) verified to < 1e-13.")


# ==============================================================================
# SUITE 6: Q-BALLS (HONG 1988; AUTTI ET AL. 2018) — TWO-BRANCH BARRIER & SYMMETRY
# ==============================================================================
def suite6_qballs(sig_iso1, wc):
    print("\n[Suite 6] Q-ball stabilizer algebra, dipole breaking, & two-branch catalytic barrier Delta E(Q)")
    def skew(ax):
        e = np.zeros((3, 3), dtype=np.complex128)
        if ax == 0: e[1, 2] = -1; e[2, 1] = 1
        elif ax == 1: e[2, 0] = -1; e[0, 2] = 1
        else: e[0, 1] = -1; e[1, 0] = 1
        return e
    A_A = np.zeros((3, 3), dtype=np.complex128); A_A[0, 0] = 1/np.sqrt(2); A_A[0, 1] = 1j/np.sqrt(2)
    gens = [lambda A: skew(0)@A, lambda A: skew(1)@A, lambda A: skew(2)@A,
            lambda A: -A@skew(0), lambda A: -A@skew(1), lambda A: -A@skew(2), lambda A: 1j*A]
    M = np.column_stack([np.concatenate([fn(A_A).real.ravel(), fn(A_A).imag.ravel()]) for fn in gens])
    svals = np.linalg.svd(M, compute_uv=False)
    assert int(np.sum(svals < 1e-12)) == 2
    print("  PASS: dim(h_A) = 2 (5 NG modes + 2 unbroken generators S_d, L_l+N).")

    thL = np.arccos(-0.25)
    def rodrigues(axis, th):
        n = axis / np.linalg.norm(axis)
        K = n[0]*skew(0) + n[1]*skew(1) + n[2]*skew(2)
        return np.eye(3) + np.sin(th)*K + (1.0 - np.cos(th))*(K @ K)
    def f_dip(A):
        return float(abs(np.trace(A))**2 + np.real(np.trace(A @ np.conj(A))) - (2.0/3.0)*np.real(np.trace(A @ A.conj().T)))
    alphas = np.linspace(0.0, 2.0 * np.pi, 721)
    rng_q = np.random.default_rng(42)
    min_var_T1 = 1e99; min_var_T2 = 1e99; max_quat_err = 0.0
    test_axes = [np.array([1.,0.,0.]), np.array([0.,1.,0.]), np.array([0.,0.,1.]), np.array([1.,1.,1.])]
    for _ in range(96):
        test_axes.append(rng_q.standard_normal(3))
    for n_raw in test_axes:
        n_vec = n_raw / np.linalg.norm(n_raw)
        RL = rodrigues(n_vec, thL)
        f1 = [f_dip(rodrigues(np.array([1.,0.,0.]), a) @ RL) for a in alphas]
        f2 = [f_dip(np.exp(1j*a) * (RL @ rodrigues(np.array([0.,0.,1.]), -a))) for a in alphas]
        v1 = max(f1) - min(f1); v2 = max(f2) - min(f2)
        min_var_T1 = min(min_var_T1, v1); min_var_T2 = min(min_var_T2, v2)
        max_quat_err = max(max_quat_err, abs(v1 - max(4.5, 12.5*n_vec[0]**4)), abs(v2 - max(4.5, 12.5*n_vec[2]**4)))
    assert min_var_T1 >= 4.499 and min_var_T2 >= 4.499 and max_quat_err < 1e-3
    R_pi = np.diag([-1.0, 1.0, -1.0])
    f_pi_cycle = [f_dip(rodrigues(np.array([1.,0.,0.]), a) @ R_pi) for a in alphas]
    assert max(f_pi_cycle) - min(f_pi_cycle) < 1e-12
    eps_t = 1e-4
    curv_pi = (f_dip(rodrigues(np.array([0.,1.,0.]), np.pi+eps_t)) - 2*f_dip(R_pi) + f_dip(rodrigues(np.array([0.,1.,0.]), np.pi-eps_t))) / eps_t**2
    assert curv_pi < -10.0

    A_lock = np.zeros((3, 3), dtype=np.complex128); A_lock[2, 0] = 1/np.sqrt(2); A_lock[2, 1] = 1j/np.sqrt(2)
    assert np.linalg.norm((skew(2)@A_lock) + (-A_lock@skew(2)) + 1j*A_lock) < 1e-14
    RL_gen = rodrigues(np.array([1., 2., 3.]), thL)
    f_tdip = [f_dip(np.exp(1j*a) * (rodrigues(np.array([0.,0.,1.]), a) @ RL_gen @ rodrigues(np.array([0.,0.,1.]), -a))) for a in alphas]
    assert max(f_tdip) - min(f_tdip) < 1e-13
    A_pl_lock = np.zeros((3, 3), dtype=np.complex128); A_pl_lock[2, 0] = 1/np.sqrt(2); A_pl_lock[1, 2] = 1/np.sqrt(2)
    fz_tdip = [float(np.sum(np.abs((np.exp(1j*a) * (rodrigues(np.array([0.,0.,1.]), a) @ A_pl_lock @ rodrigues(np.array([0.,0.,1.]), -a)))[0, :])**2)) for a in alphas]
    assert abs((max(fz_tdip) - min(fz_tdip)) - 0.5) < 1e-4
    print(f"  PASS: Dipole variation on 100 Leggett-min B orientations >= {min_var_T1:.3f} (T1), {min_var_T2:.3f} (T2) (max err {max_quat_err:.2e});")
    print(f"        theta=pi family is dipole max (curv={curv_pi:.2f}); dipole-locked T_dip preserves f_dipole (<1e-13, Zeeman wall delta={max(fz_tdip)-min(fz_tdip):.4f}).")

    qmax2 = 3125.0 / 23328.0
    qmax = np.sqrt(qmax2)
    C_asymp = 10.0 * np.sqrt(30.0) / 81.0
    print(f"  Thin-wall two-branch Q-ball barrier (r*=5/6, E_fold/Ec=125/108={125/108:.5f}, asymp coeff 10*sqrt(30)/81={C_asymp:.6f}):")
    tw_bar = {}
    for frac in (0.10, 0.50, 0.80, 0.90, 0.95, 0.99, 0.995, 0.999):
        q2 = (frac * qmax)**2
        f_r = lambda r_v: 2.0 * r_v**5 * (1.0 - r_v) - q2
        r_min = brentq(f_r, 1e-12, 5.0/6.0)
        r_max = brentq(f_r, 5.0/6.0, 1.0)
        E_min = 3*r_min**2 - 2*r_min**3 + q2 / r_min**3
        E_max = 3*r_max**2 - 2*r_max**3 + q2 / r_max**3
        dE = E_max - E_min
        tw_bar[frac] = (E_min, E_max, dE)
        if frac in (0.50, 0.80, 0.90, 0.95, 0.99, 0.995):
            print(f"    Q/Q_max={frac:.3f}: E_Qball/Ec={E_min:.6f}, E_saddle/Ec={E_max:.6f}, DeltaE_bar/Ec={dE:.4e}")
    assert abs(tw_bar[0.995][2] - 2.39287e-4) < 1e-7
    assert abs(tw_bar[0.999][2] / (C_asymp * (1.0 - 0.999)**1.5) - 1.0) < 2e-3

    row34 = row_for_p(34.0)
    print("  Thin-wall Q_max(T)/hbar along P=34 bar (decreases on supercooling as df^(-5/2)):")
    q_prev = 1e99
    for t in (0.70, 0.50, 0.30, 0.20, 0.10, 0.00):
        b = BWC + t * row34[7:12]
        sc = physical_scales(row34, max(t, 1e-6))
        _, _, fA, fB, _, bB, _, dB = ab_params(b)
        df = fA - fB; sig = sig_iso1 * abs(fB)
        Rc = 2.0 * sig / df; Ec = (16.0*np.pi/3.0) * sig**3 / df**2
        cB = (2.0/3.0) * dB**2
        Q_dim_tw = np.sqrt(qmax2 * 4.0 * cB * (4.0*np.pi/3.0 * Rc**3) * Ec)
        Q_hbar = Q_dim_tw * sc['S_scale_over_hbar'] * np.sqrt(bB / (5.0/3.0))
        assert Q_hbar < q_prev
        q_prev = Q_hbar
        if t in (0.70, 0.30, 0.00):
            print(f"    T/Tc={t:.2f}: Q_dim_tw={Q_dim_tw:8.2f}, Q_max/hbar={Q_hbar:.3e}")

    b34 = BWC + 0.30 * row34[7:12]
    yA, _, fA, _, bA, bB, _, _ = ab_params(b34)
    w_bulk = np.sqrt(-(b34[3] + b34[4]) / bA)
    qmask = np.array([0.0, 0.0, 1.0, 1.0, 1.0])
    N_q = 300; Rmax_q = 120.0
    o0 = solve_bounce_5(b34, dim=3, N=N_q, Rmax=Rmax_q, stretch=1.4, y_warm=wc[3]['y'], r_warm=wc[3]['r'])
    r, _, gw, vn, tw, _ = make_radial_grid(N_q, Rmax_q, 3, 1.4, True)
    y_cur = np.column_stack([np.interp(r, o0['r'], o0['y'][:, c]) for c in range(5)])
    S0 = skew(0)
    inv_vq = 1.0 / vn
    dgq = np.zeros(N_q); dgq[1:] += 2.0 * gw; dgq[:-1] += 2.0 * gw; dgq[-1] += 2.0 * tw; dgq *= inv_vq
    wuq = np.repeat(-2.0 * gw * inv_vq[:-1], 5)
    wdq = np.repeat(-2.0 * gw * inv_vq[1:], 5)
    w2_grid = np.concatenate([
        np.linspace(0.0, 0.018, 19),
        np.linspace(0.0185, 0.0220, 36),
        np.linspace(0.023, 0.090, 68),
    ])
    branch = []
    max_res18_q = 0.0
    for w2 in w2_grid:
        for _ in range(35):
            _, g5 = bulk5_eg(y_cur, b34)
            F = vn[:, None] * (g5 - 2.0 * w2 * qmask[None] * y_cur)
            dy = y_cur[1:] - y_cur[:-1]
            F[:-1] -= 2.0 * gw[:, None] * dy; F[1:] += 2.0 * gw[:, None] * dy
            F[-1] += 2.0 * tw * (y_cur[-1] - yA)
            Feq = F * inv_vq[:, None]
            if float(np.max(np.abs(Feq))) < 1e-12:
                break
            Hloc = bulk5_hess(y_cur, b34)
            Hloc[:, np.arange(5), np.arange(5)] -= 2.0 * w2 * qmask[None]
            ab = assemble_banded_5(Hloc, dgq, wuq, wdq, N_q)
            step = -solve_banded((5, 5), ab, Feq.ravel()).reshape(N_q, 5)
            ms = float(np.max(np.abs(step)))
            y_cur = y_cur + (1.0 if ms < 0.05 else min(1.0, 0.15 / ms)) * step
        A_qb = pack5_to_A(y_cur)
        _, gA_qb = bulk_energy_and_grad(A_qb, b34)
        TT_Aqb = -(S0 @ (S0 @ A_qb))
        F18_q = 2.0 * vn[:, None, None] * (gA_qb - w2 * TT_Aqb)
        dAq = A_qb[1:] - A_qb[:-1]
        F18_q[:-1] -= 2.0 * gw[:, None, None] * dAq; F18_q[1:] += 2.0 * gw[:, None, None] * dAq
        F18_q[-1] += 2.0 * tw * (A_qb[-1] - pack5_to_A(yA[None])[0])
        res18_q = float(np.max(np.abs(F18_q) / (2.0 * vn[:, None, None])))
        assert res18_q < 1e-10, f"Q-ball 18-comp residual {res18_q}"
        max_res18_q = max(max_res18_q, res18_q)
        dy = y_cur[1:] - y_cur[:-1]
        G = float(np.sum(gw * np.sum(dy**2, axis=1)) + tw * np.sum((y_cur[-1] - yA)**2))
        e, _ = bulk5_eg(y_cur, b34)
        V = float(np.sum(vn * (e - fA)))
        I_q = float(np.sum(vn * np.sum(qmask[None] * y_cur**2, axis=1)))
        E_phys = G + V + w2 * I_q
        Q = 2.0 * np.sqrt(w2) * I_q
        branch.append((w2, Q, E_phys, I_q, y_cur.copy()))

    E0_q = branch[0][2]
    w2s = np.array([x[0] for x in branch])
    Qs = np.array([x[1] for x in branch])
    Es = np.array([x[2] / E0_q for x in branch])
    imax = int(np.argmax(Qs))
    imin = imax + int(np.argmin(Qs[imax:]))
    Q_max = Qs[imax]; Q_min = Qs[imin]
    sc34_03 = physical_scales(row34, 0.30)
    Q_max_hbar = Q_max * sc34_03['S_scale_over_hbar'] * np.sqrt(bB / (5.0/3.0))
    diff_ev = Es[imax:imin+1] * E0_q - w_bulk * Qs[imax:imin+1]
    idx_e = int(np.where(diff_ev > 0)[0][0])
    Q_evap = float(np.interp(0.0, [diff_ev[idx_e-1], diff_ev[idx_e]], [Qs[imax+idx_e-1], Qs[imax+idx_e]]))
    E_evap = float(np.interp(0.0, [diff_ev[idx_e-1], diff_ev[idx_e]], [Es[imax+idx_e-1], Es[imax+idx_e]]))
    print(f"  Non-thin-wall 18-comp Q-ball (P=34 bar, 0.30 Tc, max res18={max_res18_q:.2e}, w_bulk={w_bulk:.5f}):")
    print(f"    Fold max: Q_max={Q_max:.3f} (Q_max/hbar={Q_max_hbar:.3e}), w^2_*={w2s[imax]:.5f}, E_fold/E0={Es[imax]:.5f}")
    print(f"    Lower turn: Q_min={Q_min:.3f} ({Q_min/Q_max:.3f} Q_max), E_min/E0={Es[imin]:.5f}; evap threshold Q_evap={Q_evap:.2f} (E/E0={E_evap:.4f})")
    Q_sad, E_sad = Qs[:imax+1], Es[:imax+1]
    Q_min_b, E_min_b = Qs[imax:imin+1][::-1], Es[imax:imin+1][::-1]
    ntw_bar = {}
    for frac in (0.70, 0.80, 0.90, 0.95, 0.99, 0.995):
        qt = frac * Q_max
        es_t = float(np.interp(qt, Q_sad, E_sad))
        em_t = float(np.interp(qt, Q_min_b, E_min_b))
        ntw_bar[frac] = es_t - em_t
        if frac in (0.70, 0.90, 0.99, 0.995):
            print(f"    NTW Q/Q_max={frac:.3f}: E_Qball/E0={em_t:.6f}, E_saddle/E0={es_t:.6f}, DeltaE_bar/E0={es_t-em_t:.4e}")
    assert abs(Es[imax] - 1.168645) < 5e-4
    assert 2.0e-4 < ntw_bar[0.995] < 3.5e-4

    def fixedQ_neg_count(idx_pt):
        w2_p, Q_p, _, Iq_p, y_p = branch[idx_pt]
        Hloc = bulk5_hess(y_p, b34)
        Hloc[:, np.arange(5), np.arange(5)] -= 2.0 * w2_p * qmask[None]
        H_w = np.zeros((5*N_q, 5*N_q))
        for i in range(N_q):
            dg = (2*gw[i-1] if i > 0 else 0) + (2*gw[i] if i < N_q-1 else 0) + (2*tw if i == N_q-1 else 0)
            blk = vn[i] * Hloc[i]; blk[np.arange(5), np.arange(5)] += dg
            H_w[5*i:5*(i+1), 5*i:5*(i+1)] = blk
        for i in range(N_q - 1):
            w_o = -2.0 * gw[i]; idx_c = np.arange(5)
            H_w[5*i + idx_c, 5*(i+1) + idx_c] = w_o
            H_w[5*(i+1) + idx_c, 5*i + idx_c] = w_o
        grad_I = (2.0 * vn[:, None] * qmask[None] * y_p).ravel()
        H_Q = H_w + (2.0 * w2_p / Iq_p) * np.outer(grad_I, grad_I)
        inv_s = np.repeat(1.0 / np.sqrt(vn), 5)
        H_sym = 0.5 * ((H_Q * inv_s[:, None]) * inv_s[None, :] + ((H_Q * inv_s[:, None]) * inv_s[None, :]).T)
        ev = np.linalg.eigvalsh(H_sym)
        return int(np.sum(ev < -1e-7)), float(ev[0])

    nneg_sad, ev0_sad = fixedQ_neg_count(10)
    nneg_qb1, ev0_qb1 = fixedQ_neg_count(imax + 15)
    nneg_qb2, ev0_qb2 = fixedQ_neg_count(imin - 5)
    assert nneg_sad == 1 and nneg_qb1 == 0 and nneg_qb2 == 0
    print(f"  PASS Fixed-Q radial Hessian: saddle branch has 1 neg mode ({ev0_sad:.5f}); "
          f"Q-ball branch is strictly SPD (min eval {ev0_qb1:.5f} near Q_max, {ev0_qb2:.5f} near Q_min).")


# ==============================================================================
# SUITE 7: DOMAIN-WALL COLLISIONS — PHYSICAL DIPOLE SCALE g_D, UNMODIFIED
#          TDGL (V_sub=0) BASELINES, & MODIFIED-MODEL (AD HOC V_sub) AUDIT
# ==============================================================================
def suite7_soliton_collisions():
    print("\n[Suite 7] Domain-wall collisions: physical dipole scale g_D, unmodified TDGL (V_sub=0), & modified-model (V_sub) audit")
    row34 = row_for_p(34.0); sc34 = physical_scales(row34, 0.30); sc34_10 = physical_scales(row34, 0.10)
    c_T = sc34['vf'] / np.sqrt(5.0)
    v_L = (1.764 * KB * sc34['Tc']) / (HBAR * sc34['kf'])
    xi_D_nom = 10e-6
    ratio_xi_nom = xi_D_nom / sc34['xiT']
    b34 = BWC + 0.30 * row34[7:12]
    b34_10 = BWC + 0.10 * row34[7:12]
    _, _, fA34, fB34, _, _, dA34, _ = ab_params(b34)
    _, _, fA10, fB10, _, _, dA10, _ = ab_params(b34_10)
    dfAB34 = fA34 - fB34
    dfAB10 = fA10 - fB10
    sigma_D_over_fB = (8.0 * dA34**2 / ratio_xi_nom) / abs(fB34)
    gamma_crit_3d = (2.0 / 3.0) * (1.0 / sigma_D_over_fB)
    print(f"  External-to-TDGL scales at P=34 bar, 0.30 Tc: xi(T)={sc34['xiT']*1e9:.2f} nm, xi_D(nom)/xi(T)={ratio_xi_nom:.1f},")
    print(f"    sigma_D/sigma_AB~{sigma_D_over_fB:.2e}, unaccel 3D boost floor gamma_crit>{gamma_crit_3d:.1f}; c_T={c_T:.2f} m/s, v_L={v_L*1e2:.2f} cm/s (v_L/c_T={v_L/c_T:.3e}).")
    assert v_L / c_T < 5e-3 and gamma_crit_3d > 20.0

    # Part 7A: Exact physical nuclear dipole energy scale g_D (Thuneberg 2001, cond-mat/0005074, Eq. e.gdsimple)
    print("  Physical nuclear dipole scale g_D (Thuneberg cond-mat/0005074) vs Delta f_AB:")
    for p_d in (0.0, 18.0, 22.0, 34.0):
        row_d = row_for_p(p_d)
        sc_d = physical_scales(row_d, 0.30)
        b_d = BWC + 0.30 * row_d[7:12]
        _, _, fAd, fBd, _, _, dAd, _ = ab_params(b_d)
        dfD_over_dfAB = (sc_d['gD_dim'] * dAd**2) / (fAd - fBd)
        print(f"    P={p_d:4.1f} bar: gD/N0={sc_d['gD_phys']/sc_d['N0']:.3e}, xi_D={sc_d['xi_D_thu']*1e6:5.2f} um, "
              f"gD/|a|(0.3Tc)={sc_d['gD_dim']:.3e}, dfD_max/dfAB(0.3Tc)={dfD_over_dfAB:.3e}")
    dfD_ratio_30 = (sc34['gD_dim'] * dA34**2) / dfAB34
    dfD_ratio_10 = (sc34_10['gD_dim'] * dA10**2) / dfAB10
    gD_nom_30 = (sc34['xiT'] / xi_D_nom)**2
    dfD_nom_30 = (gD_nom_30 * dA34**2) / dfAB34
    ratio_Vsub_lo = 0.20 / dfD_ratio_30
    ratio_Vsub_hi = 1.00 / dfD_ratio_30
    ratio_Vsub_10 = 0.50 / dfD_ratio_10
    assert 3.0e-5 < dfD_ratio_30 < 3.5e-5 and 1.7e-5 < dfD_ratio_10 < 2.1e-5
    assert ratio_Vsub_lo > 5e3 and ratio_Vsub_hi > 2.5e4
    print(f"    P=34 bar, 0.10 Tc: gD/|a|={sc34_10['gD_dim']:.3e}, dfD_max/dfAB={dfD_ratio_10:.3e} (0.50*dfAB is {ratio_Vsub_10:.2e}x dipole scale).")
    print(f"    P=34 bar, 0.30 Tc: nominal xi_D=10 um gives gD/|a|={gD_nom_30:.3e}, dfD_max/dfAB={dfD_nom_30:.3e};")
    print(f"    PASS: Assumed V_sub (0.20-1.00 df_AB) exceeds physical dipole scale by {ratio_Vsub_lo:.2e}x to {ratio_Vsub_hi:.2e}x!")

    # Cyclic A sub-phase triple (all 3 are dipole-locked d||l) & dipole-unlocked A_M (d perp l)
    AL_u = (1.0 / np.sqrt(2.0)) * np.outer([1.,0.,0.], [0.,1.,0.] + 1j*np.array([0.,0.,1.]))
    AR_u = (1.0 / np.sqrt(2.0)) * np.outer([0.,1.,0.], [0.,0.,1.] + 1j*np.array([1.,0.,0.]))
    AM_u = (1.0 / np.sqrt(2.0)) * np.outer([0.,0.,1.], [1.,0.,0.] + 1j*np.array([0.,1.,0.]))
    AM_unlk_u = (1.0 / np.sqrt(2.0)) * np.outer([1/np.sqrt(2),1/np.sqrt(2),0.], [1.,0.,0.] + 1j*np.array([0.,1.,0.]))

    def f_dip_unit(M):
        return float(abs(np.trace(M))**2 + np.real(np.trace(M @ np.conj(M))) - (2.0/3.0)*np.real(np.trace(M @ M.conj().T)))
    assert abs(f_dip_unit(AL_u) + 2.0/3.0) < 1e-14 and abs(f_dip_unit(AM_u) + 2.0/3.0) < 1e-14 and abs(f_dip_unit(AR_u) + 2.0/3.0) < 1e-14
    assert abs(f_dip_unit(AM_unlk_u) - 1.0/3.0) < 1e-14 and abs((f_dip_unit(AM_unlk_u) - f_dip_unit(AM_u)) - 1.0) < 1e-14

    # Part 7B: Structural obstruction in bulk physical GL (f_bulk + f_dipole + f_field):
    # (i) Exact stationary dipole-unlocked bulk A saddle (||grad|| < 1e-14) has 1 unstable dipole-locking mode
    #     lambda_dip = -6*gD/|a| (and 4 SO(3)_{S+L}xU(1)_N Goldstone zero modes), NOT a metastable sub-phase;
    # (ii) All bulk A-phase local minima under f_bulk + f_dipole + f_field are strictly degenerate (zero elevated A sub-phases);
    # (iii) Inflating g_D to 0.05 (~2.3e4 x phys) destroys linear stability of dipole-locked A-phase itself.
    gD30 = sc34['gD_dim']
    b1_34, b2_34, b3_34, b4_34, b5_34 = b34

    def fast_fg_bulk1(x, gz_ms, gD_v):
        A = (x[:9] + 1j * x[9:]).reshape(3, 3)
        At = A.T; Ac = A.conj(); Ad = Ac.T
        AAt = A @ At; AAd = A @ Ad
        tr_AAt = AAt[0, 0] + AAt[1, 1] + AAt[2, 2]
        tr_AAd = (AAd[0, 0] + AAd[1, 1] + AAd[2, 2]).real
        u3 = float(np.sum(AAt.real**2 + AAt.imag**2))
        u4 = float(np.sum(AAd.real**2 + AAd.imag**2))
        u5 = float(np.sum(AAd.real**2 - AAd.imag**2))
        e = (-tr_AAd + b1_34 * (tr_AAt.real**2 + tr_AAt.imag**2) + b2_34 * tr_AAd * tr_AAd
             + b3_34 * u3 + b4_34 * u4 + b5_34 * u5)
        g = (-A + 2.0 * (b1_34 * Ac * tr_AAt + b2_34 * A * tr_AAd
                         + b3_34 * (AAt @ Ac) + (b4_34 * AAd + b5_34 * AAd.T) @ A))
        if gz_ms != 0.0:
            e += gz_ms * float(np.sum(A[2].real**2 + A[2].imag**2))
            g[2] += gz_ms * A[2]
        if gD_v != 0.0:
            trA = A[0, 0] + A[1, 1] + A[2, 2]
            trAAc = float(np.real(np.sum(A * Ad)))
            e += gD_v * (trA.real**2 + trA.imag**2 + trAAc - (2.0 / 3.0) * tr_AAd)
            g += gD_v * (At - (2.0 / 3.0) * A)
            g[0, 0] += gD_v * trA; g[1, 1] += gD_v * trA; g[2, 2] += gD_v * trA
        return e, 2.0 * np.concatenate([g.real.ravel(), g.imag.ravel()])

    def hess18_full(A0, gD_v):
        eps = 1e-6; H = np.zeros((18, 18))
        x0 = np.concatenate([A0.real.ravel(), A0.imag.ravel()])
        for c in range(18):
            xp = x0.copy(); xm = x0.copy()
            xp[c] += eps; xm[c] -= eps
            _, gp = fast_fg_bulk1(xp, 0.0, gD_v)
            _, gm = fast_fg_bulk1(xm, 0.0, gD_v)
            H[:, c] = (gp - gm) / (2.0 * eps)
        return 0.5 * (H + H.T)

    def newton_stat_18(A0, gD_v):
        x = np.concatenate([A0.real.ravel(), A0.imag.ravel()])
        for _ in range(12):
            _, g = fast_fg_bulk1(x, 0.0, gD_v)
            if float(np.linalg.norm(g)) < 1e-14:
                break
            H = hess18_full((x[:9] + 1j * x[9:]).reshape(3, 3), gD_v)
            x = x - np.linalg.lstsq(H, g, rcond=1e-10)[0]
        _, g = fast_fg_bulk1(x, 0.0, gD_v)
        return (x[:9] + 1j * x[9:]).reshape(3, 3), float(np.linalg.norm(g))

    def min_full_A(A0, gD_v):
        r = minimize(fast_fg_bulk1, np.concatenate([A0.real.ravel(), A0.imag.ravel()]),
                     args=(0.0, gD_v), jac=True, method='BFGS', options={'gtol': 1e-13})
        return (r.x[:9] + 1j * r.x[9:]).reshape(3, 3)

    A_lock_eq, grad_lock = newton_stat_18(dA34 * AM_u, gD30)
    ev_lock = np.sort(np.linalg.eigvalsh(hess18_full(A_lock_eq, gD30)))
    A_unlk_sad, grad_unlk = newton_stat_18((dA34 * np.sqrt(1.0 - gD30 / 3.0)) * AM_unlk_u, gD30)
    ev_unlk = np.sort(np.linalg.eigvalsh(hess18_full(A_unlk_sad, gD30)))
    A_lock_big = min_full_A(dA34 * AM_u, 0.05)
    ev_big = np.sort(np.linalg.eigvalsh(hess18_full(A_lock_big, 0.05)))
    sv_big = np.linalg.svd(A_lock_big, compute_uv=False)
    n_neg_lock = int(np.sum(ev_lock < -1e-8))
    n_zero_lock = int(np.sum(np.abs(ev_lock) < 1e-8))
    n_neg_unlk = int(np.sum(ev_unlk < -1e-8))
    n_zero_unlk = int(np.sum(np.abs(ev_unlk) < 1e-8))
    n_neg_big = int(np.sum(ev_big < -1e-8))
    assert grad_lock < 1e-13 and grad_unlk < 1e-13
    assert n_neg_lock == 0 and n_zero_lock == 3 and abs(ev_lock[3] / (6.0 * gD30) - 1.0) < 1e-3
    assert n_neg_unlk == 1 and n_zero_unlk == 4 and abs(ev_unlk[0] / (-6.0 * gD30) - 1.0) < 1e-3
    assert n_neg_big >= 2
    print(f"  PASS Bulk dipole Hessian (34 bar, 0.30 Tc): eq locked A (||g||={grad_lock:.1e}) has {n_neg_lock} neg, {n_zero_lock} zero, +6gD={ev_lock[3]:.3e} (x2);")
    print(f"        exact stationary unlocked A saddle (||g||={grad_unlk:.1e}) has {n_neg_unlk} neg ({ev_unlk[0]:.3e} = -6gD), {n_zero_unlk} zero modes;")
    print(f"        inflated gD=0.05 (2.32e4x phys) destabilizes locked A itself ({n_neg_big} neg modes, s2/s1={sv_big[1]/sv_big[0]:.3f}).")

    rng_ms = np.random.default_rng(7)
    gz_100mT = ((7*ZETA3/(48*np.pi**2)) * sc34['N0'] * (GAMMA_3HE * HBAR)**2
                / ((1.0 + sc34['F0a']) * KB * sc34['Tc'])**2) * (0.100**2) / sc34['alpha_abs']
    for lbl_ms, gz_ms in [("H=0, gD=phys", 0.0), ("H=100mT, gD=phys", gz_100mT)]:
        eA_ms = []; eB_ms = []
        for _ in range(80):
            r = minimize(fast_fg_bulk1, 0.4*rng_ms.standard_normal(18), args=(gz_ms, gD30),
                         jac=True, method='BFGS', options={'gtol': 1e-11, 'maxiter': 500})
            Af = (r.x[:9] + 1j*r.x[9:]).reshape(3, 3)
            sv = np.linalg.svd(Af, compute_uv=False)
            if sv[2] / sv[0] > 0.5: eB_ms.append(r.fun)
            else: eA_ms.append(r.fun)
        spA = float(np.ptp(eA_ms))
        assert len(eA_ms) > 10 and spA < 1e-7
        print(f"  PASS 80-start bulk GL+dipole+Zeeman ({lbl_ms}): nB={len(eB_ms)}, nA={len(eA_ms)}, A-min spread={spA:.2e} (ZERO elevated A sub-phases).")

    # Benchmark A: Fixed-l pure d-vector twist dipole-soliton collision (rank-1 excursion -> zero B nucleation)
    K_orb = np.array([3.0, 1.0, 1.0])[None, None, :]
    N_d = 240; L_d = 100.0; xd = np.linspace(-L_d, L_d, N_d, endpoint=False); dxd = xd[1] - xd[0]
    d2xd = lambda f: (np.roll(f, -1, 0) - 2*f + np.roll(f, 1, 0)) / dxd**2
    rng_s = np.random.default_rng(99)
    seed_s = 1e-4 * (rng_s.standard_normal((N_d, 3, 3)) + 1j * rng_s.standard_normal((N_d, 3, 3)))
    xi_D_test = 30.0; gD_s = 2.0 / (xi_D_test**2); c_sol = np.sqrt(2.0); v_frac = 0.98
    v = v_frac * c_sol; gam = 1.0 / np.sqrt(1.0 - v_frac**2); x0_d = 35.0
    uL = np.clip(gam * (xd + x0_d) / xi_D_test, -40, 40)
    uR = np.clip(gam * (xd - x0_d) / xi_D_test, -40, 40)
    th0 = 2.0 * np.arctan(np.exp(uL)) - 2.0 * np.arctan(np.exp(uR))
    dth_dt = (-v * gam / xi_D_test) / np.cosh(uL) - (v * gam / xi_D_test) / np.cosh(uR)
    A = np.zeros((N_d, 3, 3), dtype=np.complex128); V = np.zeros_like(A)
    c0 = np.cos(th0); s0 = np.sin(th0)
    A[:, 0, 0] = (dA34/np.sqrt(2))*s0; A[:, 0, 1] = 1j*(dA34/np.sqrt(2))*s0
    A[:, 2, 0] = (dA34/np.sqrt(2))*c0; A[:, 2, 1] = 1j*(dA34/np.sqrt(2))*c0
    V[:, 0, 0] = (dA34/np.sqrt(2))*c0*dth_dt; V[:, 0, 1] = 1j*(dA34/np.sqrt(2))*c0*dth_dt
    V[:, 2, 0] = -(dA34/np.sqrt(2))*s0*dth_dt; V[:, 2, 1] = -1j*(dA34/np.sqrt(2))*s0*dth_dt
    A += seed_s * np.exp(-(xd / 20.0)**2)[:, None, None]
    dt_d = min(0.03, 0.15 * dxd / np.sqrt(3.0))
    nsteps_d = int((x0_d / v + 30.0) / dt_d)
    _, g = potential_full_and_grad(A, b34, gz=0.0, gD=gD_s)
    acc = K_orb * d2xd(A) - g
    for _ in range(nsteps_d):
        Vh = V + 0.5 * dt_d * acc; A = A + dt_d * Vh
        _, g = potential_full_and_grad(A, b34, gz=0.0, gD=gD_s)
        acc = K_orb * d2xd(A) - g; V = Vh + 0.5 * dt_d * acc
    eb_d, _ = bulk_energy_and_grad(A, b34)
    assert float(np.mean(eb_d[np.abs(xd) < 35.0] < 0.5 * (fA34 + fB34))) == 0.0
    print("  PASS Benchmark A (fixed-l d-twist soliton, xi_D=30 xi, v=0.98 c_sol, dV=0): ZERO B-nucleation (rank-1).")

    # Benchmark B: YTS App. A naive & absolute basin of attraction under RWS strong-coupling GL
    rng_y = np.random.default_rng(123)
    def rand_A(dA_v):
        d = rng_y.standard_normal(3); d /= np.linalg.norm(d)
        u = rng_y.standard_normal(3); u /= np.linalg.norm(u)
        v_o = rng_y.standard_normal(3); v_o -= np.dot(v_o, u)*u; v_o /= np.linalg.norm(v_o)
        return (dA_v / np.sqrt(2.0)) * np.outer(d, u + 1j * v_o)
    print("  YTS App. A naive-B vs absolute-B basin fractions (400 random A-triples, rho=0.5, RWS 34 bar):")
    for t_v in (0.00, 0.30, 0.50, 0.70):
        b_c = BWC + t_v * row34[7:12]
        _, _, fAc, fBc, _, _, dAc, _ = ab_params(b_c)
        A_batch = np.empty((400, 3, 3), dtype=np.complex128)
        for k in range(400):
            AL_r, AM_r, AR_r = rand_A(dAc), rand_A(dAc), rand_A(dAc)
            A_batch[k, :, 0] = 0.5 * (AL_r[:, 0] + AR_r[:, 0])
            A_batch[k, :, 1:] = AL_r[:, 1:] + AR_r[:, 1:] - AM_r[:, 1:]
        e0_b, _ = bulk_energy_and_grad(A_batch, b_c)
        n_abs = int(np.sum(e0_b < fAc))
        A_gf = A_batch.copy()
        for _ in range(300):
            A_gf -= 0.05 * bulk_grad_only(A_gf, b_c)
        ef_b, _ = bulk_energy_and_grad(A_gf, b_c)
        n_B = int(np.sum(ef_b < 0.5 * (fAc + fBc)))
        assert n_B > 15 and n_abs == 0
        print(f"    T/Tc={t_v:.2f}: naive-B = {n_B}/400 ({100*n_B/400:.1f}%), abs-B (V<fA) = {n_abs}/400")

    AL34, AM34, AR34 = dA34 * AL_u, dA34 * AM_u, dA34 * AR_u
    A_hct = np.column_stack([0.5*(AL34[:, 0] + AR34[:, 0]), AL34[:, 1:] + AR34[:, 1:] - AM34[:, 1:]])
    for name_0d, M0, expect_B in [
        ("(AL+AM)/2", 0.5*(AL34+AM34), False),
        ("(AL+AM+AR)/3", (AL34+AM34+AR34)/3.0, False),
        ("AL+AR-AM", AL34+AR34-AM34, False),
        ("half-CT(rho=0.5)", A_hct, True),
    ]:
        Agf = M0[None].copy()
        for _ in range(400):
            Agf -= 0.05 * bulk_grad_only(Agf, b34)
        ef0 = float(bulk_energy_and_grad(Agf, b34)[0][0])
        got_B = ef0 < 0.5 * (fA34 + fB34)
        assert got_B == expect_B, f"0D flow mismatch for {name_0d}: {ef0}"
    print("  PASS Cyclic triple 0D flow (34 bar, 0.30 Tc): (AL+AM)/2, (AL+AM+AR)/3, AL+AR-AM -> A; half-CT(rho=0.5) -> B.")

    def run_yts_cyclic(t_val, dV_ratio, mode='cyclic', dxs_t=0.25, T_end=145.0,
                       gamma_damp=0.0, overdamped=False, gD_dim=0.0, unlocked_AM=False):
        b_c = BWC + t_val * row34[7:12]
        _, yB_c, fA_c, fB_c, _, _, dA_c, _ = ab_params(b_c)
        df_c = fA_c - fB_c
        AL_c = dA_c * AL_u
        AR_c = dA_c * AR_u
        AM_c = dA_c * (AM_unlk_u if unlocked_AM else AM_u)
        dV = dV_ratio * df_c
        s_in2 = (0.25 * dA_c)**2; s_out2 = (0.45 * dA_c)**2
        c_bar = 1.6 * dV; c_in = c_bar - dV
        if dV_ratio > 0.0:
            A_B_chk = pack5_to_A(yB_c[None])[0]
            for M_chk in (AL_c, AR_c, A_B_chk):
                d2_chk = float(np.sum(np.abs(M_chk - AM_c)**2))
                val_chk = c_bar * np.exp(-d2_chk / s_out2) - c_in * np.exp(-d2_chk / s_in2)
                assert 0.0 <= val_chk < 1e-5 * max(1.0, abs(df_c))

        L_s = 60.0 if overdamped else (75.0 if gamma_damp >= 1.0 else 110.0)
        x0_c = 12.0 if overdamped else 50.0
        N_s = int(round(2.0 * L_s / dxs_t)) + 1
        xs = np.linspace(-L_s, L_s, N_s); dxs = xs[1] - xs[0]
        sL = 0.5 * (1.0 - np.tanh((xs + x0_c) / 4.0))
        sR = 0.5 * (1.0 + np.tanh((xs - x0_c) / 4.0))
        if mode == 'single':
            A_s = AM_c[None] + sL[:, None, None] * (AL_c - AM_c)[None]
        elif mode == 'sym':
            A_s = AM_c[None] + sL[:, None, None] * (AL_c - AM_c)[None] + sR[:, None, None] * (AL_c - AM_c)[None]
        else:
            A_s = AM_c[None] + sL[:, None, None] * (AL_c - AM_c)[None] + sR[:, None, None] * (AR_c - AM_c)[None]
        inv_dx2 = 1.0 / (dxs * dxs)
        K_orb33 = np.array([3.0, 1.0, 1.0])[None, :, None]
        A33 = np.ascontiguousarray(A_s.transpose(1, 2, 0))
        AM33 = AM_c[:, :, None]
        L_buf = np.empty_like(A33)

        def lap33(F):
            L_buf[:, :, 1:-1] = (F[:, :, 2:] - 2.0 * F[:, :, 1:-1] + F[:, :, :-2]) * inv_dx2
            L_buf[:, :, 0] = 2.0 * (F[:, :, 1] - F[:, :, 0]) * inv_dx2
            L_buf[:, :, -1] = 2.0 * (F[:, :, -2] - F[:, :, -1]) * inv_dx2
            return L_buf

        def sub_grad33(Av):
            diff = Av - AM33
            d2 = np.sum(diff.real**2 + diff.imag**2, axis=(0, 1))
            w = (-c_bar / s_out2) * np.exp(-d2 / s_out2) + (c_in / s_in2) * np.exp(-d2 / s_in2)
            return w[None, None, :] * diff

        def sub_en(Av):
            if dV == 0.0:
                return 0.0
            diff = Av - AM_c[None]
            d2 = np.sum(diff.real**2 + diff.imag**2, axis=(-2, -1))
            return c_bar * np.exp(-d2 / s_out2) - c_in * np.exp(-d2 / s_in2)

        if overdamped:
            dt_o = 0.005
            for _ in range(5000):
                acc_o = K_orb33 * lap33(A33) - bulk_grad_33N(A33, b_c, gD=gD_dim)
                if dV != 0.0:
                    acc_o -= sub_grad33(A33)
                A33 += dt_o * acc_o
            eb_f, _ = bulk_energy_and_grad(np.ascontiguousarray(A33.transpose(2, 0, 1)), b_c)
            fin_bw = float(np.sum(eb_f < 0.5 * (fA_c + fB_c))) * dxs
            return 0.0, fin_bw, 0.0, 0.0

        V33 = np.zeros_like(A33)

        def tot_E(Av33, Vv33):
            Av = np.ascontiguousarray(Av33.transpose(2, 0, 1))
            Vv = np.ascontiguousarray(Vv33.transpose(2, 0, 1))
            dAx_f = (Av[1:] - Av[:-1]) / dxs
            eb_e, _ = potential_full_and_grad(Av, b_c, gz=0.0, gD=gD_dim)
            return float(dxs * (np.sum(Vv.real**2 + Vv.imag**2)
                                + np.sum(K_orb * (dAx_f.real**2 + dAx_f.imag**2))
                                + np.sum(eb_e + sub_en(Av) - fA_c)))

        E0_s = tot_E(A33, V33)
        dt_s = 0.22 * dxs / np.sqrt(3.0)
        nsteps_s = int(T_end / dt_s)
        s_trk2 = (0.30 * dA_c)**2; mask_neg = xs < 0.0
        t_h = []; x_h = []; best_iso = 0.0
        acc33 = K_orb33 * lap33(A33) - bulk_grad_33N(A33, b_c, gD=gD_dim)
        if dV != 0.0:
            acc33 -= sub_grad33(A33)
        if gamma_damp != 0.0:
            acc33 -= gamma_damp * V33
        half_dt = 0.5 * dt_s
        for st in range(nsteps_s):
            V33 += half_dt * acc33
            A33 += dt_s * V33
            acc33 = K_orb33 * lap33(A33) - bulk_grad_33N(A33, b_c, gD=gD_dim)
            if dV != 0.0:
                acc33 -= sub_grad33(A33)
            if gamma_damp != 0.0:
                acc33 -= gamma_damp * V33
            V33 += half_dt * acc33
            if st % 40 == 0 or st == nsteps_s - 1:
                A_tmp = np.ascontiguousarray(A33.transpose(2, 0, 1))
                eb_t, _ = bulk_energy_and_grad(A_tmp, b_c)
                if np.any(eb_t < 0.5 * (fA_c + fB_c)):
                    sv = np.linalg.svd(A_tmp[int(np.argmin(eb_t))], compute_uv=False)
                    best_iso = max(best_iso, float(sv[-1] / sv[0]))
                diff_n = A_tmp[mask_neg] - AM_c[None]
                d2M = np.sum(diff_n.real**2 + diff_n.imag**2, axis=(-2, -1))
                t_h.append((st + 1) * dt_s)
                x_h.append(-float(np.sum(np.exp(-d2M / s_trk2)) * dxs))
        E_fin = tot_E(A33, V33)
        dE_rel = abs(E_fin - E0_s) / max(1e-12, abs(E0_s))
        eb_f, _ = bulk_energy_and_grad(np.ascontiguousarray(A33.transpose(2, 0, 1)), b_c)
        fin_bw = float(np.sum(eb_f < 0.5 * (fA_c + fB_c))) * dxs
        t_a = np.array(t_h); x_a = np.array(x_h)
        msk = (x_a > -30.0) & (x_a < -8.0)
        v_coll = float(np.polyfit(t_a[np.where(msk)[0][-5:]], x_a[np.where(msk)[0][-5:]], 1)[0]) if np.sum(msk) >= 3 else 0.0
        return v_coll, fin_bw, best_iso, dE_rel

    # Part 7C: UNMODIFIED 18-component bosonic TDGL baselines (V_sub = 0, with and without physical f_dipole)
    print("  UNMODIFIED 18-component bosonic TDGL baselines (V_sub = 0, K_orb=[3,1,1]):")
    _, bw_u10, _, de_u10 = run_yts_cyclic(0.10, 0.0, T_end=145.0)
    _, bw_u30, _, de_u30 = run_yts_cyclic(0.30, 0.0, T_end=150.0)
    _, bw_dp_lk, _, de_dpl = run_yts_cyclic(0.30, 0.0, T_end=150.0, gD_dim=sc34['gD_dim'], unlocked_AM=False)
    _, bw_dp_un30, _, de_dpu30 = run_yts_cyclic(0.30, 0.0, T_end=150.0, gD_dim=sc34['gD_dim'], unlocked_AM=True)
    _, bw_dp_un10, _, de_dpu10 = run_yts_cyclic(0.10, 0.0, T_end=145.0, gD_dim=sc34_10['gD_dim'], unlocked_AM=True)
    assert bw_u10 == 0.0 and bw_u30 == 0.0 and bw_dp_lk == 0.0 and bw_dp_un30 == 0.0 and bw_dp_un10 == 0.0
    print(f"    PASS V_sub=0, gD=0: T=0.10 Tc -> Bw={bw_u10:.1f} (dE/E={de_u10:.1e}); T=0.30 Tc -> Bw={bw_u30:.1f} (dE/E={de_u30:.1e}).")
    print(f"    PASS V_sub=0, physical f_dipole: locked 0.30 Tc -> Bw={bw_dp_lk:.1f}; "
          f"unlocked AM 0.30 Tc (gD={sc34['gD_dim']:.2e}) -> Bw={bw_dp_un30:.1f}; "
          f"unlocked AM 0.10 Tc (gD={sc34_10['gD_dim']:.2e}) -> Bw={bw_dp_un10:.1f}.")

    # Part 7E: MODIFIED TDGL model with ad hoc phenomenological potential V_sub(A) > 0 (NOT part of physical bulk GL/TDGL)
    print("  MODIFIED TDGL model with ad hoc phenomenological potential V_sub (Delta V = 0.20-1.00 df_AB, ~6.1e3-3.1e4x dipole scale):")
    vc1, bw1, _, de1 = run_yts_cyclic(0.10, 0.50, mode='single')
    vc2, bw2, _, de2 = run_yts_cyclic(0.10, 0.50, mode='sym')
    _, bw3, _, _ = run_yts_cyclic(0.30, 1.00, mode='cyclic', overdamped=True)
    assert bw1 == 0.0 and bw2 == 0.0 and bw3 == 0.0 and de1 < 1e-3 and de2 < 1e-3
    print(f"    PASS Modified-model controls: single wall (v/cT={vc1:.3f}, dE/E={de1:.1e}), sym A_L|A_M|A_L (v/cT={vc2:.3f}, dE/E={de2:.1e}), "
          f"overdamped cyclic -> ALL 0.0 B-width.")

    vc_10c, bw_10c, iso_10c, de_10c = run_yts_cyclic(0.10, 0.50, dxs_t=0.25)
    vc_10f, bw_10f, iso_10f, de_10f = run_yts_cyclic(0.10, 0.50, dxs_t=0.15)
    assert bw_10c > 150.0 and bw_10f > 150.0 and iso_10f > 0.95 and de_10f < 5e-4
    assert abs(bw_10f - bw_10c) / bw_10f < 0.02
    print(f"    PASS Modified-model nucleation [T=0.10 Tc, dV/df=0.50]: dx=0.25 -> Bw={bw_10c:.1f} (s3/s1={iso_10c:.3f}, v/cT={vc_10c:.3f}); "
          f"dx=0.15 -> Bw={bw_10f:.1f} (s3/s1={iso_10f:.3f}, dE/E={de_10f:.1e}, grid diff {abs(bw_10f-bw_10c)/bw_10f*100:.2f}%).")

    vc_30lo, bw_30lo, _, de_30lo = run_yts_cyclic(0.30, 0.20, T_end=150.0)
    vc_30hi, bw_30hi, iso_30hi, de_30hi = run_yts_cyclic(0.30, 0.50, T_end=150.0)
    assert bw_30lo == 0.0 and bw_30hi > 150.0 and iso_30hi > 0.95
    print(f"    PASS Modified-model dV threshold [T=0.30 Tc, x0=50]: dV/df=0.20 -> Bw={bw_30lo:.1f}; "
          f"dV/df=0.50 -> Bw={bw_30hi:.1f} (s3/s1={iso_30hi:.3f}, v/cT={vc_30hi:.3f}, dE/E={de_30hi:.1e}).")

    vc_40, bw_40, iso_40, de_40 = run_yts_cyclic(0.40, 1.00, T_end=150.0)
    vc_50, bw_50, _, de_50 = run_yts_cyclic(0.50, 1.00, T_end=150.0)
    assert bw_40 > 150.0 and iso_40 > 0.95 and bw_50 == 0.0
    print(f"    PASS Modified-model T threshold [dV/df=1.00, x0=50]: T=0.40 Tc -> Bw={bw_40:.1f} (s3/s1={iso_40:.3f}, dE/E={de_40:.1e}); "
          f"T=0.50 Tc -> Bw={bw_50:.1f}.")

    vc_g15, bw_g15, iso_g15, _ = run_yts_cyclic(0.30, 1.00, T_end=350.0, gamma_damp=1.5)
    vc_g20, bw_g20, _, _ = run_yts_cyclic(0.30, 1.00, T_end=350.0, gamma_damp=2.0)
    assert bw_g15 > 35.0 and iso_g15 > 0.99 and bw_g20 == 0.0 and 0.18 < vc_g15 < 0.25 and 0.12 < vc_g20 < 0.18
    print(f"    PASS Modified-model speed cutoff [T=0.30 Tc, dV/df=1.00]: g=1.5 (v/cT={vc_g15:.3f}) -> Bw={bw_g15:.1f} (s3/s1={iso_g15:.3f}); "
          f"g=2.0 (v/cT={vc_g20:.3f}) -> Bw={bw_g20:.1f}.")
    print("  CONCLUSION Suite 7: Unmodified 18-component bosonic TDGL (V_sub=0, with or without physical f_dipole) yields ZERO B-phase width;")
    print("    nucleation appears ONLY in the modified model with ad hoc V_sub (6.1e3-3.1e4x physical dipole scale).")
    print("    Wall-collision nucleation in physical bosonic TDGL remains NEITHER ESTABLISHED NOR RULED OUT.")


if __name__ == '__main__':
    t0 = time.time()
    print("=========================================================================")
    print("PC-000467 VERIFICATION SUITE (REVISION 3): 18-COMPONENT GL/TDGL ANALYSIS")
    print("=========================================================================")
    suite1_bulk_stability()
    wc = suite2_weak_coupling_floor()
    sig_iso1 = suite3_phase_diagram(wc)
    suite4_anisotropic_2d(wc)
    suite5_resonant_nogo()
    suite6_qballs(sig_iso1, wc)
    suite7_soliton_collisions()
    print("\n=========================================================================")
    print(f"ALL 7 VERIFICATION SUITES PASSED in {time.time() - t0:.1f} s.")
    print("=========================================================================")
