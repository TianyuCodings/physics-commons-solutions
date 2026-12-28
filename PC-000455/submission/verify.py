#!/usr/bin/env python3
"""
Verification suite for Physics Commons PC-000455:
Origin of the reported half-quantized thermal Hall response in alpha-RuCl3.

Dependencies: Python 3 standard library, numpy, scipy ONLY (no network access).
Verifies all analytical theorems, numerical tables, sign calibrations,
dynamical-stability checks, and mesh/quadrature convergence claims in SOLUTION.md.
Exits with code 0 iff all assertions pass.
"""

import time
import numpy as np
from scipy.linalg import eig
from scipy.integrate import quad
from scipy.optimize import brentq, minimize
from scipy.special import spence, zeta
from scipy.ndimage import distance_transform_edt
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import spsolve

# =============================================================================
# PHYSICAL CONSTANTS & ALPHA-RuCl3 MEASURED PARAMETERS
# =============================================================================
kB = 1.380649e-23            # J/K
hbar = 1.054571817e-34       # J*s
h_planck = 2.0 * np.pi * hbar
d_layer = 5.72e-10           # m (interlayer spacing, Kasahara 2018 / Bruin 2022)
a_lat = 5.98e-10             # m (in-plane lattice constant)
rho = 3888.7                 # kg/m^3 (2 RuCl3 f.u. per cell, M = 207.43 g/mol)

kappa_Q_2D = np.pi**2 * kB**2 / (3.0 * h_planck)      # 9.464312e-13 W/K^2
kappa_HQ_2D = 0.5 * kappa_Q_2D                         # 4.732156e-13 W/K^2
kappa_HQ_3D_over_T = kappa_HQ_2D / d_layer             # 0.827300e-3 W/(K^2 m)

# Measured alpha-RuCl3 elastic moduli (Lebert et al. PRB 2022; Hauspurg et al. PRB 2024)
C11_RU = rho * 4200.0**2     # 68.597 GPa (LA_ab = 4.1-4.9 km/s)
C66_RU = rho * 2450.0**2     # 23.342 GPa (TA_ab = 2.4-2.6 km/s)
C33_RU = rho * 2600.0**2     # 26.288 GPa (LA_c = 2.3-2.9 km/s)
C44_RU = rho * 1350.0**2     #  7.087 GPa (TA_c = 1.35 km/s)
C13_RU = 10.0e9              # 10.000 GPa
v44_RU = np.sqrt(C44_RU / rho)
qz_max_RU = np.pi / d_layer
qp_max_RU = np.sqrt(8.0 * np.pi / (np.sqrt(3.0) * a_lat**2))

# Shragai et al. (Nature 652, 1166, 2026) official supporting data (Pa*s):
# Source: CHiLL-Ramshaw/manuscripts-supporting_data (2026_RuCl3_Viscosity)
SHRAGAI_ULTRASOUND_BC = [
    (2.0,  3.450e-5),   # fig5a-rucl3-eta-ultrasound-temperature.dat (B||c = 12 T)
    (6.75, 0.796e-5),
    (9.0,  3.052e-5),
    (15.0, 2.707e-5),
    (20.0, 2.388e-5),
    (30.0, 1.990e-5),
    (40.0, 1.990e-5),
]
SHRAGAI_PEAK_55DEG_2K = 1.247e-5  # fig4d-rucl3-eta-Bfield-55deg.dat (theta=55 deg, Bc~8.8 T)

S3 = np.block([[np.zeros((3, 3)), 1j * np.eye(3)],
               [-1j * np.eye(3), np.zeros((3, 3))]])


def c2_fast(x):
    """Exact bosonic thermal Hall weight c_2(x) = int_x^inf t^2 e^t/(e^t-1)^2 dt."""
    x = np.asarray(x, dtype=float)
    emx = np.exp(-x)
    return np.where(
        x > 50.0,
        (x * x + 2.0 * x + 2.0) * emx,
        x * x * emx / np.maximum(1.0 - emx, 1e-300)
        - 2.0 * x * np.log1p(-emx)
        + 2.0 * spence(1.0 - emx),
    )


def berry_kubo_3d(q, M_func, A_func):
    """Exact gauge-invariant symplectic Kubo sum-over-states Berry curvature Omega^z."""
    def H_of(qv):
        M = M_func(qv)
        A = A_func(qv)
        return np.block([
            [-(1j / rho) * A, (1j / rho) * np.eye(3)],
            [-1j * (M + (1.0 / rho) * (A.T @ A)), -(1j / rho) * A],
        ])

    H = H_of(q)
    w, V = eig(H)
    order = np.argsort(w.real)
    w = w[order].real
    V = V[:, order]
    Rs = np.empty((6, 6), dtype=complex)
    Ls = np.empty((6, 6), dtype=complex)
    for i in range(6):
        r = V[:, i]
        norm = np.real(np.vdot(r, S3 @ r))
        sgn = 1.0 if norm > 0.0 else -1.0
        r = r / np.sqrt(abs(norm))
        Rs[i] = r
        Ls[i] = sgn * (S3 @ r).conj()
    eps = 1e-6 * np.linalg.norm(q)
    dHx = (H_of(q + np.array([eps, 0.0, 0.0])) - H_of(q - np.array([eps, 0.0, 0.0]))) / (2.0 * eps)
    dHy = (H_of(q + np.array([0.0, eps, 0.0])) - H_of(q - np.array([0.0, eps, 0.0]))) / (2.0 * eps)
    Mx = Ls @ dHx @ Rs.T
    My = Ls @ dHy @ Rs.T
    Omz = np.zeros(3)
    for idx_pos in range(3):
        n = 3 + idx_pos
        s = 0.0j
        for m in range(6):
            if m == n or abs(w[n] - w[m]) < 1e-12 * max(abs(w[n]), 1.0):
                continue
            s += Mx[n, m] * My[m, n] / (w[n] - w[m]) ** 2
        Omz[idx_pos] = -2.0 * np.imag(s)
    return w[3:], Omz


def berry_wilson_3d(q, M_func, A_func, dq_rel=1e-4):
    """Independent gauge-invariant Wilson-loop plaquette Berry curvature Omega^z."""
    def solve_at(qv):
        M = M_func(qv)
        A = A_func(qv)
        H = np.block([
            [-(1j / rho) * A, (1j / rho) * np.eye(3)],
            [-1j * (M + (1.0 / rho) * (A.T @ A)), -(1j / rho) * A],
        ])
        w, V = eig(H)
        order = np.argsort(w.real)
        V = V[:, order]
        Rs = np.empty((6, 6), dtype=complex)
        Ls = np.empty((6, 6), dtype=complex)
        for i in range(6):
            r = V[:, i]
            norm = np.real(np.vdot(r, S3 @ r))
            sgn = 1.0 if norm > 0.0 else -1.0
            r = r / np.sqrt(abs(norm))
            Rs[i] = r
            Ls[i] = sgn * (S3 @ r).conj()
        return Rs, Ls

    dq = dq_rel * np.linalg.norm(q)
    R00, L00 = solve_at(q + np.array([-0.5 * dq, -0.5 * dq, 0.0]))
    R10, L10 = solve_at(q + np.array([+0.5 * dq, -0.5 * dq, 0.0]))
    R11, L11 = solve_at(q + np.array([+0.5 * dq, +0.5 * dq, 0.0]))
    R01, L01 = solve_at(q + np.array([-0.5 * dq, +0.5 * dq, 0.0]))
    Omz = np.zeros(3)
    for idx_pos in range(3):
        n = 3 + idx_pos
        P = (np.dot(L00[n], R10[n]) * np.dot(L10[n], R11[n])
             * np.dot(L11[n], R01[n]) * np.dot(L01[n], R00[n]))
        Omz[idx_pos] = -np.angle(P) / (dq * dq)
    return Omz


def M_iso(q, vT, vL):
    q2 = float(np.dot(q, q))
    return rho * vT**2 * q2 * np.eye(3) + rho * (vL**2 - vT**2) * np.outer(q, q)


def M_trig(q, C14=0.0, C13=C13_RU):
    qx, qy, qz = q
    C12 = C11_RU - 2.0 * C66_RU
    return np.array([
        [C11_RU * qx * qx + C66_RU * qy * qy + C44_RU * qz * qz + 2.0 * C14 * qy * qz,
         (C12 + C66_RU) * qx * qy + 2.0 * C14 * qx * qz,
         (C13 + C44_RU) * qx * qz + 2.0 * C14 * qx * qy],
        [(C12 + C66_RU) * qx * qy + 2.0 * C14 * qx * qz,
         C66_RU * qx * qx + C11_RU * qy * qy + C44_RU * qz * qz - 2.0 * C14 * qy * qz,
         (C13 + C44_RU) * qy * qz + C14 * (qx * qx - qy * qy)],
        [(C13 + C44_RU) * qx * qz + 2.0 * C14 * qx * qy,
         (C13 + C44_RU) * qy * qz + C14 * (qx * qx - qy * qy),
         C44_RU * (qx * qx + qy * qy) + C33_RU * qz * qz],
    ], dtype=float)


def A_E2E2(q, eta_v):
    qx, qy, qz = q
    return 0.5 * eta_v * np.array([
        [0.0, qz * qz, qy * qz],
        [-qz * qz, 0.0, -qx * qz],
        [-qy * qz, qx * qz, 0.0],
    ], dtype=float)


def A_E1E1(q, eta_v):
    qx, qy, _ = q
    qp2 = qx * qx + qy * qy
    return 0.5 * eta_v * np.array([
        [0.0, qp2, 0.0],
        [-qp2, 0.0, 0.0],
        [0.0, 0.0, 0.0],
    ], dtype=float)


def A_A1A2(q, eta_v):
    qx, qy, qz = q
    return 0.5 * eta_v * np.array([
        [0.0, 0.0, qx * qz],
        [0.0, 0.0, qy * qz],
        [-qx * qz, -qy * qz, 0.0],
    ], dtype=float)


# =============================================================================
# TEST 1: RIBBON BULK-BOUNDARY SIGN CALIBRATION & KUBO vs WILSON CHECK
# =============================================================================
def test_1_sign_calibration():
    print("=" * 78)
    print("TEST 1: RIBBON BULK-BOUNDARY SIGN CALIBRATION & KUBO vs WILSON CHECK")
    print("=" * 78)

    # Check fundamental constants
    assert abs(kappa_Q_2D - 9.464312e-13) / 9.464312e-13 < 1e-6
    assert abs(kappa_HQ_3D_over_T * 1e3 - 0.827300) < 1e-5
    print(f"  kappa_0^2D / T = {kappa_Q_2D:.6e} W/K^2")
    print(f"  kappa_HQ^3D/ T = {kappa_HQ_3D_over_T * 1e3:.6f} mW/(K^2 m) (d = 5.72 A)")

    # Verify c2_fast against numerical quadrature
    for xt in [0.05, 1.0, 5.0, 15.0]:
        vq, _ = quad(lambda t: t * t * np.exp(-t) / (1.0 - np.exp(-t)) ** 2, xt, np.inf, epsrel=1e-13)
        assert abs(float(c2_fast(xt)) - vq) / vq < 1e-12

    # 2D honeycomb lattice with positive Lorentz force g = +0.25 (F = +q v x B, clockwise orbit)
    d1 = np.array([0.0, 1.0 / np.sqrt(3.0)])
    d2 = np.array([-0.5, -0.5 / np.sqrt(3.0)])
    d3 = np.array([0.5, -0.5 / np.sqrt(3.0)])
    deltas = [d1, d2, d3]
    kL, kT, g_hc = 1.0, 0.25, 0.25

    def K_bond(dv):
        n = dv / np.linalg.norm(dv)
        return kL * np.outer(n, n) + kT * (np.eye(2) - np.outer(n, n))

    S4 = np.block([[np.zeros((4, 4)), 1j * np.eye(4)], [-1j * np.eye(4), np.zeros((4, 4))]])
    b1 = np.array([2.0 * np.pi, -2.0 * np.pi / np.sqrt(3.0)])
    b2 = np.array([0.0, 4.0 * np.pi / np.sqrt(3.0)])
    A1 = np.array([[0.0, -g_hc], [g_hc, 0.0]])
    A_mat = np.block([[A1, np.zeros((2, 2))], [np.zeros((2, 2)), A1]])
    K_AA = sum(K_bond(d) for d in deltas)

    N_bz = 24
    Rs_g = np.zeros((N_bz, N_bz, 4, 8), dtype=complex)
    Ls_g = np.zeros((N_bz, N_bz, 4, 8), dtype=complex)
    ws_g = np.zeros((N_bz, N_bz, 4))
    for i in range(N_bz):
        for j in range(N_bz):
            kv = ((i + 0.13) / N_bz) * b1 + ((j + 0.27) / N_bz) * b2
            K_AB = -sum(K_bond(d) * np.exp(1j * np.dot(kv, d)) for d in deltas)
            K = np.block([[K_AA, K_AB], [K_AB.conj().T, K_AA]])
            H = 1j * np.block([[-A_mat, np.eye(4)], [-(K + A_mat.T @ A_mat), -A_mat]])
            w, V = eig(H)
            idx = np.where(w.real > 1e-9)[0]
            idx = idx[np.argsort(w[idx].real)]
            ws_g[i, j] = w[idx].real
            for b_idx, ii in enumerate(idx):
                r = V[:, ii]
                r = r / np.sqrt(np.real(np.vdot(r, S4 @ r)))
                Rs_g[i, j, b_idx] = r
                Ls_g[i, j, b_idx] = (S4 @ r).conj()

    def na_chern(sl):
        tot = 0.0
        for i in range(N_bz):
            for j in range(N_bz):
                ip, jp = (i + 1) % N_bz, (j + 1) % N_bz
                M1 = Ls_g[i, j, sl] @ Rs_g[ip, j, sl].T
                M2 = Ls_g[ip, j, sl] @ Rs_g[ip, jp, sl].T
                M3 = Ls_g[ip, jp, sl] @ Rs_g[i, jp, sl].T
                M4 = Ls_g[i, jp, sl] @ Rs_g[i, j, sl].T
                tot += -np.angle(np.linalg.det(M1 @ M2 @ M3 @ M4))
        return tot / (2.0 * np.pi)

    C_low = na_chern(slice(0, 2))
    C_high = na_chern(slice(2, 4))
    assert abs(C_low - (-1.0)) < 1e-6 and abs(C_high - (+1.0)) < 1e-6

    # Check zigzag ribbon top-edge dispersion dw/dkx < 0 (CCW circulation => kappa_xy > 0!)
    Ny = 16
    w_gap_lo, w_gap_hi = np.max(ws_g[:, :, 1]), np.min(ws_g[:, :, 2])
    K1, K2, K3 = K_bond(d1), K_bond(d2), K_bond(d3)

    def top_edge_freq(kx):
        dim = 4 * Ny
        K = np.zeros((dim, dim), dtype=complex)
        for iy in range(Ny):
            sA, sB = slice(4 * iy, 4 * iy + 2), slice(4 * iy + 2, 4 * iy + 4)
            K[sA, sA] += K1; K[sB, sB] += K1; K[sA, sB] -= K1; K[sB, sA] -= K1
            if iy > 0:
                sBm = slice(4 * (iy - 1) + 2, 4 * (iy - 1) + 4)
                p2, p3 = np.exp(1j * kx * d2[0]), np.exp(1j * kx * d3[0])
                K[sA, sA] += K2 + K3; K[sBm, sBm] += K2 + K3
                K[sA, sBm] -= K2 * p2 + K3 * p3
                K[sBm, sA] -= K2 * p2.conj() + K3 * p3.conj()
        Ar = np.zeros((dim, dim))
        for s in range(2 * Ny):
            Ar[2 * s, 2 * s + 1] = -g_hc
            Ar[2 * s + 1, 2 * s] = +g_hc
        H = 1j * np.block([[-Ar, np.eye(dim)], [-(K + Ar.T @ Ar), -Ar]])
        w, V = eig(H)
        m = w.real > 1e-6
        w, V = w[m].real, V[:, m]
        for wi, vi in zip(w, V.T):
            if w_gap_lo + 0.04 < wi < w_gap_hi - 0.04:
                u = vi[:dim]
                wts = np.array([np.sum(np.abs(u[4 * iy:4 * iy + 4]) ** 2) for iy in range(Ny)])
                yavg = np.sum(np.arange(Ny) * wts) / np.sum(wts)
                if yavg > Ny - 3:
                    return wi
        raise RuntimeError("Top edge mode not found")

    w_top_1 = top_edge_freq(1.5)
    w_top_2 = top_edge_freq(2.0)
    v_top = (w_top_2 - w_top_1) / 0.5
    assert v_top < -0.05, f"Expected CCW top-edge velocity < 0, got {v_top}"
    print(f"  Honeycomb g=+0.25: C_low = {C_low:+.6f}, C_high = {C_high:+.6f}")
    print(f"  Ribbon top-edge velocity dw/dkx = {v_top:+.4f} < 0 (CCW => kappa_xy > 0, confirms QZS '-' sign)")

    # Cross-check Kubo vs Wilson loop on 3D anisotropic RuCl3
    q_chk = np.array([0.4e9, 0.3e9, 0.85e9])
    _, om_k = berry_kubo_3d(q_chk, lambda q: M_trig(q, C14=3.0e9), lambda q: A_E2E2(q, 3.0e-5))
    om_w = berry_wilson_3d(q_chk, lambda q: M_trig(q, C14=3.0e9), lambda q: A_E2E2(q, 3.0e-5))
    rel_kw = np.max(np.abs(om_k - om_w) / np.abs(om_w))
    assert rel_kw < 1e-6
    print(f"  3D Kubo vs Wilson-loop max rel diff = {rel_kw:.2e}  [PASS]\n")


# =============================================================================
# TEST 2: EXACT 3D ISOTROPIC THEOREM (WITH SPIN-1 HELICITY MONOPOLE)
# =============================================================================
def test_2_isotropic_theorem():
    print("=" * 78)
    print("TEST 2: MAGNETIZATION-CURRENT CANCELLATION & EXACT 3D ISOTROPIC THEOREM")
    print("=" * 78)

    # Verify (A_E2E2)_{zz} == 0 identically (single u_z divergence cancellation)
    # and exact match to Shragai's c-axis Faraday EOM: rho*w^2 u = q_z^2 (C44 I + w*eta*sigma_y) u
    for qv in [np.array([1.2e9, -0.7e9, 0.5e9]), np.array([3.1e9, 2.4e9, 0.0])]:
        assert A_E2E2(qv, 3.0e-5)[2, 2] == 0.0
    qz_f, eta_f = 1.0e9, 3.0e-5
    w_f, _ = berry_kubo_3d(np.array([0.0, 0.0, qz_f]), lambda q: M_trig(q, 0.0), lambda q: A_E2E2(q, eta_f))
    # Shragai's EOM eigenvalues satisfy rho*w^2 +- eta*qz^2*w - C44*qz^2 = 0 => w_+ - w_- = eta*qz^2/rho
    dw_shragai = eta_f * qz_f**2 / rho
    assert abs((w_f[1] - w_f[0]) - dw_shragai) / dw_shragai < 1e-10
    print(f"  Verified (A_q^{{E2E2}})_zz == 0 & Shragai c-axis Faraday splitting dw = eta*qz^2/rho (err={abs((w_f[1]-w_f[0])-dw_shragai)/dw_shragai:.1e})")

    T = 10.0
    eta_lin = 1.0e-6

    def kxy_iso_gl(vT, vL, A_builder, nq=20, nth=28):
        xs, wxs = np.polynomial.legendre.leggauss(nq)
        x_nodes, x_wts = 11.0 * (xs + 1.0), 11.0 * wxs
        ts, wts = np.polynomial.legendre.leggauss(nth)
        th1 = 0.5 * (np.pi / 4.0 - 2e-4) * (ts + 1.0) + 1e-4
        th2 = 0.5 * (np.pi / 4.0 - 2e-4) * (ts + 1.0) + (np.pi / 4.0 + 1e-4)
        tw = 0.5 * (np.pi / 4.0 - 2e-4) * wts
        ths = np.concatenate([th1, th2])
        tws = np.concatenate([tw, tw])
        q_scale = kB * T / (hbar * vT)
        tot = 0.0
        for x, wx in zip(x_nodes, x_wts):
            qm = x * q_scale
            ang = 0.0
            for th, wt in zip(ths, tws):
                qv = np.array([qm * np.sin(th), 0.0, qm * np.cos(th)])
                w, om = berry_kubo_3d(qv, lambda q: M_iso(q, vT, vL), lambda q: A_builder(q, eta_lin))
                ang += wt * np.sin(th) * np.sum(c2_fast(hbar * w / (kB * T)) * om)
            tot += wx * (qm**2 * q_scale) * ang
        return -(kB**2 * T / (2.0 * np.pi**2 * hbar)) * tot

    for vT, vL in [(1350.0, 4200.0), (1500.0, 3500.0), (2000.0, 3000.0)]:
        r = vT / vL
        C_deb = (2.0 * np.pi**2 / 15.0) * kB * (kB * T / hbar)**3 * (2.0 / vT**3 + 1.0 / vL**3)
        k_shr = (eta_lin / rho) * C_deb
        R_E2_an = (1.0 / 15.0) * (1.0 + 7.0 * r**2 - 6.0 * r**3 - 2.0 * r**5) / ((1.0 - r**2) * (2.0 + r**3))
        R_E2_TL = (2.0 / 15.0) * ((1.0 + 3.0 * r**2) - r**3 * (3.0 + r**2)) / ((1.0 - r**2) * (2.0 + r**3))
        R_E1_an = 2.0 * R_E2_an
        R_E2_num = kxy_iso_gl(vT, vL, A_E2E2) / k_shr
        R_E1_num = kxy_iso_gl(vT, vL, A_E1E1) / k_shr
        err2 = abs(R_E2_num - R_E2_an) / R_E2_an
        err1 = abs(R_E1_num - R_E1_an) / R_E1_an
        assert err2 < 5e-3 and err1 < 5e-4, f"Mismatch: err2={err2}, err1={err1}"
        mono_frac = (R_E2_TL - R_E2_an) / R_E2_TL * 100.0
        print(f"  vT={vT:4.0f}, vL={vL:4.0f} (r={r:.4f}): "
              f"E2E2 num={R_E2_num:.6f} an={R_E2_an:.6f} (err={err2:.1e}, monopole -{mono_frac:.1f}%) | "
              f"E1E1 num={R_E1_num:.6f} an={R_E1_an:.6f}")

    # Verify A1A2 gives exact 0 in isotropic medium (even at large non-perturbative eta_A1A2)
    qv_t = np.array([0.5e9, 0.3e9, 0.8e9])
    _, om_a1 = berry_kubo_3d(qv_t, lambda q: M_iso(q, 1500.0, 3500.0), lambda q: A_A1A2(q, 3.0e-3))
    om_a1_dimless = np.max(np.abs(om_a1)) * np.dot(qv_t, qv_t)
    assert om_a1_dimless < 1e-8
    print(f"  A1A2 dimensionless Berry curvature |Omega^z| q^2 = {om_a1_dimless:.2e} (exact 0 by mirror symmetry)")

    # Verify exact cancellation of (1-r) factor and universal bounds over nu >= 0 (0 < r <= 1/sqrt(2)) and K > 0 (r < sqrt(3)/2)
    rs_pos_nu = np.linspace(1e-6, 1.0 / np.sqrt(2.0), 1000)
    Rs_pos_nu = (1.0 / 15.0) * (1.0 + rs_pos_nu + 8.0 * rs_pos_nu**2 + 2.0 * rs_pos_nu**3 + 2.0 * rs_pos_nu**4) / (
        (1.0 + rs_pos_nu) * (2.0 + rs_pos_nu**3))
    Rs_orig = (1.0 / 15.0) * (1.0 + 7.0 * rs_pos_nu**2 - 6.0 * rs_pos_nu**3 - 2.0 * rs_pos_nu**5) / (
        (1.0 - rs_pos_nu**2) * (2.0 + rs_pos_nu**3))
    assert np.max(np.abs(Rs_pos_nu - Rs_orig)) < 1e-14
    assert np.all(np.diff(Rs_pos_nu) > 0.0), "R_iso(r) must be strictly increasing on (0, 1/sqrt(2)]"
    r_max_stab = np.sqrt(3.0) / 2.0
    R_max_stab = (1.0 / 15.0) * (1.0 + r_max_stab + 8.0 * r_max_stab**2 + 2.0 * r_max_stab**3 + 2.0 * r_max_stab**4) / (
        (1.0 + r_max_stab) * (2.0 + r_max_stab**3))
    R_nu0_exact = (158.0 - 74.0 * np.sqrt(2.0)) / 465.0
    assert abs(Rs_pos_nu[0] - 1.0 / 30.0) < 1e-6
    assert abs(Rs_pos_nu[-1] - R_nu0_exact) < 1e-12
    print(f"  Universal isotropic bound (nu >= 0): R_iso in [{Rs_pos_nu[0]:.6f}, {Rs_pos_nu[-1]:.6f}] "
          f"(8.72x-30.00x below Shragai); K>0 max = {R_max_stab:.6f} (7.21x below)  [PASS]\n")


# =============================================================================
# TEST 3: EXACT ANTISYMMETRIC KUBO-BASTIN DAMPING IDENTITY
# =============================================================================
def test_3_bastin_damping():
    print("=" * 78)
    print("TEST 3: EXACT ANTISYMMETRIC KUBO-BASTIN DAMPING IDENTITY W(E,G)/W_0 = E^2/(E^2+G^2)")
    print("=" * 78)
    sx = np.array([[0, 1], [1, 0]], dtype=complex)
    sy = np.array([[0, -1j], [1j, 0]], dtype=complex)
    sz = np.array([[1, 0], [0, -1]], dtype=complex)
    I2 = np.eye(2, dtype=complex)
    dx, m, dz = 0.7, 0.3, 0.5
    E = np.sqrt(dx**2 + m**2 + dz**2)
    H0 = dx * sx + m * sy + dz * sz
    vx, vy = sx, sz
    Om_clean = -0.5 * m / E**3

    def bastin_antisym(w, Gam):
        gr = np.linalg.inv((w + 1j * Gam) * I2 - H0)
        ga = gr.conj().T
        dg = gr - ga
        gr2, ga2 = gr @ gr, ga @ ga
        t1 = np.trace(-vx @ gr2 @ vy @ dg + vx @ dg @ vy @ ga2)
        t2 = np.trace(-vy @ gr2 @ vx @ dg + vy @ dg @ vx @ ga2)
        return np.real((t1 - t2) / (8.0 * np.pi))

    for Gam in [0.05, 0.2, 0.5, 1.0, 2.0, 5.0]:
        W_num, _ = quad(lambda w: (-w) * bastin_antisym(w, Gam), -500.0, 500.0,
                        points=[-E, 0.0, E], epsrel=1e-9, limit=300)
        rat = W_num / (E * Om_clean)
        exact = E**2 / (E**2 + Gam**2)
        err = abs(rat - exact) / exact
        assert err < 1e-5, f"Bastin mismatch at Gam={Gam}: {rat} vs {exact}"
        print(f"  Gam/E = {Gam / E:5.3f}: W_Bastin/W_clean = {rat:.6f}, E^2/(E^2+Gam^2) = {exact:.6f} (err={err:.1e})")
    print("  Exact Kubo-Bastin damping identity verified  [PASS]\n")


# =============================================================================
# TEST 4: 3D ANISOTROPIC LAYERED ALPHA-RuCl3 (HEXAGONAL vs TRIGONAL R-3 + BZ + DAMPING)
# =============================================================================
def test_4_anisotropic_rucl3():
    print("=" * 78)
    print("TEST 4: 3D ANISOTROPIC LAYERED alpha-RuCl3 (HEXAGONAL vs TRIGONAL R-3, BZ & DAMPING)")
    print("=" * 78)

    # 4a. Verify C3z invariance and Voigt stability of M_trig at C14 = 5 GPa
    ang = 2.0 * np.pi / 3.0
    R3 = np.array([[np.cos(ang), -np.sin(ang), 0.0],
                   [np.sin(ang), np.cos(ang), 0.0],
                   [0.0, 0.0, 1.0]])
    q_c3 = np.array([0.37, -0.51, 0.77])
    err_c3 = np.max(np.abs(R3 @ M_trig(q_c3, 5.0e9) @ R3.T - M_trig(R3 @ q_c3, 5.0e9))) / C11_RU
    assert err_c3 < 1e-14
    C12_RU = C11_RU - 2.0 * C66_RU
    V6 = np.array([
        [C11_RU, C12_RU, C13_RU, 5.0e9, 0, 0],
        [C12_RU, C11_RU, C13_RU, -5.0e9, 0, 0],
        [C13_RU, C13_RU, C33_RU, 0, 0, 0],
        [5.0e9, -5.0e9, 0, C44_RU, 0, 0],
        [0, 0, 0, 0, C44_RU, 5.0e9],
        [0, 0, 0, 0, 5.0e9, C66_RU],
    ])
    assert np.min(np.linalg.eigvalsh(V6)) > 0.0
    print(f"  M_trig C3z rel error = {err_c3:.2e}, min Voigt eig(C14=5 GPa) = {np.min(np.linalg.eigvalsh(V6))/1e9:.3f} GPa > 0")

    # 4b. Verify Weyl-annihilation & mass-inversion sign flip across C14 = 1, 2, 3, 5 GPa
    def get_dirac_weight_sum(C14_GPa):
        C14 = C14_GPa * 1e9
        ths = np.linspace(0.01, np.pi / 2.0 - 0.005, 80)
        phis = np.linspace(0.0, 2.0 * np.pi / 3.0, 60, endpoint=False)
        G = np.zeros((len(ths), len(phis)))
        for i, th in enumerate(ths):
            for j, ph in enumerate(phis):
                q = np.array([np.sin(th) * np.cos(ph), np.sin(th) * np.sin(ph), np.cos(th)])
                ev = np.sort(np.linalg.eigvalsh(M_trig(q, C14)))
                G[i, j] = (ev[1] - ev[0]) / 1e9
        seeds = [(0.0, 0.0)]
        for i in range(1, len(ths) - 1):
            for j in range(len(phis)):
                jm, jp = (j - 1) % len(phis), (j + 1) % len(phis)
                nb = [G[i - 1, jm], G[i - 1, j], G[i - 1, jp], G[i, jm], G[i, jp],
                      G[i + 1, jm], G[i + 1, j], G[i + 1, jp]]
                if G[i, j] <= min(nb) and G[i, j] < 0.6:
                    seeds.append((ths[i], phis[j]))
        axes = []
        for th0, ph0 in seeds:
            if th0 == 0.0:
                axes.append((0.0, 0.0, 1))
                continue
            res = minimize(
                lambda x: (lambda ev: ev[1] - ev[0])(np.sort(np.linalg.eigvalsh(
                    M_trig(np.array([np.sin(x[0]) * np.cos(x[1]), np.sin(x[0]) * np.sin(x[1]), np.cos(x[0])]), C14)))),
                [th0, ph0], method="Nelder-Mead", options={"xatol": 1e-10, "fatol": 1e-3})
            if res.fun < 1e4:
                th_f, ph_f = abs(res.x[0]), res.x[1] % (2.0 * np.pi / 3.0)
                if not any(abs(a[0] - th_f) < 2e-3 and min(abs(a[1] - ph_f),
                           abs(a[1] - ph_f + 2 * np.pi / 3), abs(a[1] - ph_f - 2 * np.pi / 3)) < 2e-2 for a in axes):
                    axes.append((th_f, ph_f, 3))
        tot_wt = 0.0
        axis_info = []
        for th0, ph0, mult in axes:
            q0 = np.array([np.sin(th0) * np.cos(ph0), np.sin(th0) * np.sin(ph0), np.cos(th0)])
            ev, U = np.linalg.eigh(M_trig(q0, C14))
            e1, e2 = U[:, 0], U[:, 1]
            m_u = 2.0 * float(e1 @ A_E2E2(q0, 1.0) @ e2)
            P = np.column_stack([e1, e2])
            eps = 1e-6
            def dxdz(dqx, dqy):
                H2 = P.T @ M_trig(q0 + np.array([dqx, dqy, 0.0]), C14) @ P
                return np.array([H2[0, 1], 0.5 * (H2[0, 0] - H2[1, 1])])
            Jx = (dxdz(eps, 0.0) - dxdz(-eps, 0.0)) / (2.0 * eps)
            Jy = (dxdz(0.0, eps) - dxdz(0.0, -eps)) / (2.0 * eps)
            detJ = Jx[0] * Jy[1] - Jx[1] * Jy[0]
            t1 = np.array([1., 0., 0.]) if th0 < 1e-6 else np.array([np.cos(th0) * np.cos(ph0), np.cos(th0) * np.sin(ph0), -np.sin(th0)])
            t2 = np.array([0., 1., 0.]) if th0 < 1e-6 else np.array([-np.sin(ph0), np.cos(ph0), 0.])
            def dxdz_t(d1, d2):
                H2 = P.T @ M_trig(q0 + d1 * t1 + d2 * t2, C14) @ P
                return np.array([H2[0, 1], 0.5 * (H2[0, 0] - H2[1, 1])])
            Jt1 = (dxdz_t(eps, 0.0) - dxdz_t(-eps, 0.0)) / (2.0 * eps)
            Jt2 = (dxdz_t(0.0, eps) - dxdz_t(0.0, -eps)) / (2.0 * eps)
            sv = np.linalg.svd(np.column_stack([Jt1, Jt2]), compute_uv=False)
            Lam_eff = float(np.sqrt(sv[0] * sv[1]))  # exact SVD geometric-mean cone stiffness (Pa)
            v0 = np.sqrt(ev[0] / rho)
            wt = np.sign(detJ) * m_u * (v44_RU / v0) ** 3
            tot_wt += mult * wt
            axis_info.append((mult, np.degrees(th0), np.degrees(ph0), v0, m_u, int(np.sign(detJ)), Lam_eff, mult * wt))
        return tot_wt, axis_info

    wts_c14 = {}
    for c14g in [1.0, 2.0, 3.0, 5.0]:
        tw, info = get_dirac_weight_sum(c14g)
        wts_c14[c14g] = (tw, info)
        print(f"  Trigonal C14={c14g:3.1f} GPa: {len(info)} axis families, total log-weight W = {tw:+.4f}")
    assert wts_c14[2.0][0] < 0.0 and wts_c14[3.0][0] > 0.0 and wts_c14[5.0][0] > 0.8
    print("  Confirmed acoustic Weyl-annihilation & mass-inversion sign flip between C14=2 and 3 GPa!")

    # 4c. Hexagonal (C14=0) 3D continuum vs BZ-cutoff integral & convergence check
    Delta_a = 0.5 * (C11_RU - C66_RU - (C13_RU + C44_RU)**2 / (C33_RU - C44_RU))
    def sh_minus_sv(r):
        sh = C66_RU * r * r + C44_RU
        tr = (C11_RU * r * r + C44_RU) + (C44_RU * r * r + C33_RU)
        det = (C11_RU * r * r + C44_RU) * (C44_RU * r * r + C33_RU) - (C13_RU + C44_RU)**2 * r * r
        sv = 0.5 * (tr - np.sqrt(tr * tr - 4.0 * det))
        return sh - sv
    r_ring = brentq(sh_minus_sv, 0.1, 2.0)

    def kxy_hex_3d(T, eta_v, bz_cutoff=True, nqz=10):
        qz_hi = min(qz_max_RU, 18.0 * kB * T / (hbar * v44_RU)) if bz_cutoff else 18.0 * kB * T / (hbar * v44_RU)
        qs, wqs = np.polynomial.legendre.leggauss(nqz)
        qz_n, qz_w = 0.5 * qz_hi * (qs + 1.0), 0.5 * qz_hi * wqs
        qp_hi = qp_max_RU if bz_cutoff else 18.0 * kB * T / (hbar * v44_RU)
        tot = 0.0
        for qz, wqz in zip(qz_n, qz_w):
            qp_qbt = np.sqrt(abs(eta_v) * v44_RU * qz / abs(Delta_a)) * qz
            pts = sorted(set([p for p in [0.2 * qp_qbt, qp_qbt, 5.0 * qp_qbt, 25.0 * qp_qbt, 0.2 * qz,
                                          (r_ring - 0.05) * qz, r_ring * qz, (r_ring + 0.05) * qz, 2.0 * qz]
                              if 1e-6 * qz < p < qp_hi]))
            def f_qp(qp):
                w, om = berry_kubo_3d(np.array([qp, 0.0, qz]), lambda q: M_trig(q, 0.0), lambda q: A_E2E2(q, eta_v))
                return qp * np.sum(c2_fast(hbar * w / (kB * T)) * om)
            val_qp, _ = quad(f_qp, 1e-7 * qz, qp_hi, points=pts, epsrel=1e-5, limit=120)
            tot += wqz * val_qp
        return -(kB**2 * T / (2.0 * np.pi**2 * hbar)) * tot

    # Grid convergence check on kxy_hex_3d at T = 20 K (nqz = 8 vs 12)
    k_h8 = kxy_hex_3d(20.0, 2.388e-5, bz_cutoff=True, nqz=8) * 1e3
    k_h12 = kxy_hex_3d(20.0, 2.388e-5, bz_cutoff=True, nqz=12) * 1e3
    conv_hex = abs(k_h12 - k_h8) / abs(k_h12)
    assert conv_hex < 1e-3
    print(f"  Hexagonal BZ 3D quadrature convergence (nqz=8 vs 12 at 20 K): {k_h8:+.5f} vs {k_h12:+.5f} mW/(K m) (err={conv_hex:.1e})")

    # Direct disk verification of central + off-axis Dirac cones at C14 = 5 GPa
    _, axes_5 = wts_c14[5.0]
    def disk_c2Om(th0_deg, ph0_deg, r_disk, qmag, T, eta_v):
        th0, ph0 = np.radians(th0_deg), np.radians(ph0_deg)
        qhat0 = np.array([np.sin(th0) * np.cos(ph0), np.sin(th0) * np.sin(ph0), np.cos(th0)])
        t1 = np.array([1.0, 0.0, 0.0]) if th0 < 1e-6 else np.array([np.cos(th0) * np.cos(ph0), np.cos(th0) * np.sin(ph0), -np.sin(th0)])
        t2 = np.array([0.0, 1.0, 0.0]) if th0 < 1e-6 else np.array([-np.sin(ph0), np.cos(ph0), 0.0])
        psis = np.linspace(0.0, 2.0 * np.pi, 10, endpoint=False)
        def f_r(r):
            s = 0.0
            for ps in psis:
                qh = np.cos(r) * qhat0 + np.sin(r) * (np.cos(ps) * t1 + np.sin(ps) * t2)
                w, om = berry_kubo_3d(qmag * qh, lambda q: M_trig(q, 5.0e9), lambda q: A_E2E2(q, eta_v))
                s += np.sum(c2_fast(hbar * w / (kB * T)) * om)
            return np.sin(r) * (2.0 * np.pi / len(psis)) * s
        val, _ = quad(f_r, 1e-6, r_disk, points=[1e-4, 1e-3, 5e-3, 2e-2], epsrel=1e-4, limit=80)
        return val

    v_c0 = disk_c2Om(0.0, 0.0, 0.08, 1.0e9, 10.0, 3.0e-5)
    x0 = hbar * v44_RU * 1.0e9 / (kB * 10.0)
    dc2 = x0**2 * np.exp(x0) / (np.exp(x0) - 1.0)**2
    dw_0 = (3.0e-5 / (2.0 * rho)) * 1.0e18
    dE_0 = (2.0 * 5.0e9 * 0.08 / (2.0 * rho * v44_RU)) * 1.0e9
    v_c0_an = -np.pi * (hbar * dw_0 / (kB * 10.0)) * dc2 * np.log(1.0 + (dE_0 / dw_0)**2) / 1.0e18
    assert abs(v_c0 - v_c0_an) / abs(v_c0_an) < 0.02
    print(f"  Central Dirac disk check (C14=5 GPa, 10 K): num={v_c0:+.4e}, an={v_c0_an:+.4e} (err={abs(v_c0-v_c0_an)/abs(v_c0_an):.2%})")

    # Direct converged full-sphere numerical quadrature at C14=5 GPa (C3z + inversion: 6x of [0,pi/2]x[0,2pi/3))
    qm_fs, T_fs, eta_fs = 1.5e9, 20.0, 3.0e-4
    edges_fs = [0.0, 0.01, 0.05, 0.2, 0.65, 0.721, 0.78, 0.866, 0.94, np.pi / 2.0]
    def full_sphere_c14(nseg, nph):
        ts, wts = np.polynomial.legendre.leggauss(nseg)
        ths = np.concatenate([0.5 * (b - a) * ts + 0.5 * (a + b) for a, b in zip(edges_fs[:-1], edges_fs[1:])])
        wths = np.concatenate([0.5 * (b - a) * wts for a, b in zip(edges_fs[:-1], edges_fs[1:])])
        phis = np.linspace(0.0, 2.0 * np.pi / 3.0, nph, endpoint=False)
        dph = 2.0 * np.pi / (3.0 * nph)
        s_tot = 0.0
        for th, wth in zip(ths, wths):
            s_ph = 0.0
            for ph in phis:
                qv = qm_fs * np.array([np.sin(th) * np.cos(ph), np.sin(th) * np.sin(ph), np.cos(th)])
                w, om = berry_kubo_3d(qv, lambda q: M_trig(q, 5.0e9), lambda q: A_E2E2(q, eta_fs))
                s_ph += np.sum(c2_fast(hbar * w / (kB * T_fs)) * om)
            s_tot += np.sin(th) * wth * dph * s_ph * 6.0
        return s_tot
    surf_fs_c = full_sphere_c14(6, 24)
    surf_fs = full_sphere_c14(8, 36)
    err_fs_conv = abs(surf_fs - surf_fs_c) / abs(surf_fs)
    assert err_fs_conv < 0.02, f"Full-sphere check did not converge: {err_fs_conv}"
    # Compare against exact SVD-calibrated Dirac-axis sum at r_cut = 0.15 and 0.30 rad
    def dirac_sphere_sum(r_cut):
        s_d = 0.0
        for mult, thd, phd, v0, m_u, sgn, Lam_eff, _ in axes_5:
            x_s = hbar * v0 * qm_fs / (kB * T_fs)
            dc_s = x_s**2 * np.exp(x_s) / (np.exp(x_s) - 1.0)**2
            dw_s = abs(m_u) * (eta_fs / (2.0 * rho)) * qm_fs**2
            dE_s = (Lam_eff * r_cut / (2.0 * rho * v0)) * qm_fs
            s_d += -2.0 * mult * np.pi * sgn * np.sign(m_u) * np.cos(np.radians(thd)) * (hbar * dw_s / (kB * T_fs)) * dc_s * np.log(1.0 + (dE_s / dw_s)**2) / (qm_fs**2)
        return s_d
    fs_d15, fs_d30 = dirac_sphere_sum(0.15), dirac_sphere_sum(0.30)
    assert surf_fs < 0.0, "Direct full-sphere integral at C14=5 GPa must give kxy > 0 (surf < 0)"
    assert 0.50 < fs_d15 / surf_fs < 0.70 and 0.75 < fs_d30 / surf_fs < 0.95
    print(f"  Full-sphere C14=5 GPa check (20 K, eta=3e-4, conv={err_fs_conv:.2%}): num={surf_fs:+.4e} (kxy>0) vs SVD Dirac sum r=0.15:{fs_d15:+.4e} ({fs_d15/surf_fs:.3f}x), r=0.30:{fs_d30:+.4e} ({fs_d30/surf_fs:.3f}x)")

    # Full T-table comparing Hexagonal BZ (C14=0) and SVD-calibrated Trigonal R-3 BZ + Bastin damping (C14=5 GPa, r_cut=0.15 rad)
    # against Shragai's (eta/rho)C_ph and kappa_HQ(T), including BOTH T=2.0 K and T=4.5 K for fig4d (theta=55 deg, measured at 2 K)
    table_pts = [
        (2.0,  3.450e-5, 1.8e7,  "B||c 12T (2K)"),
        (2.0,  1.247e-5, 1.8e7,  "55deg pk (2K)"),
        (4.5,  1.247e-5, 5.8e7,  "55deg 2K@4.5K"),
        (9.0,  3.052e-5, 6.0e8,  "B||c 12T (9K)"),
        (15.0, 2.707e-5, 4.0e9,  "B||c 12T(15K)"),
        (20.0, 2.388e-5, 1.3e10, "B||c 12T(20K)"),
        (30.0, 1.990e-5, 8.0e10, "B||c 12T(30K)"),
    ]
    def eval_trig_5(T, eta_v, Gam, r_cut=0.15):
        k_c, k_d = 0.0, 0.0
        for mult, thd, phd, v0, m_u, sgn, Lam_eff, _ in axes_5:
            cth = np.cos(np.radians(thd))
            sth = max(np.sin(np.radians(thd)), 1e-6)
            q_m = min(qz_max_RU / cth, qp_max_RU / sth)
            x_m = hbar * v0 * q_m / (kB * T)
            def ix(x, Gv):
                q = x * kB * T / (hbar * v0)
                dw = abs(m_u) * (eta_v / (2.0 * rho)) * q**2
                Lw = (Lam_eff * r_cut / (2.0 * rho * v0)) * q
                dc = x**2 * np.exp(x) / (np.exp(x) - 1.0)**2 if x < 50.0 else x**2 * np.exp(-x)
                return x**2 * dc * 0.5 * np.log(1.0 + Lw**2 / (dw**2 + Gv**2))
            Ic, _ = quad(lambda x: ix(x, 0.0), 1e-4, min(x_m, 25.0), epsrel=1e-6)
            Id, _ = quad(lambda x: ix(x, Gam), 1e-4, min(x_m, 25.0), epsrel=1e-6)
            pref = (mult / 2.0) * sgn * m_u * cth * (eta_v / rho) * (kB / (2.0 * np.pi**2)) * (kB * T / (hbar * v0))**3
            k_c += pref * Ic * 1e3
            k_d += pref * Id * 1e3
        return k_c, k_d

    print(f"\n  {'Label':>13s} {'T(K)':>4s} {'eta(1e-5)':>9s} {'k_Shr':>9s} {'k_HexBZ':>9s} {'k_TrCln':>9s} {'k_TrDmp':>9s} {'|Hex|/HQ':>9s} {'TrD/HQ':>9s}")
    for T, eta_v, Gam, lbl in table_pts:
        k_shr_bruin = (eta_v / rho) * (22.87 * T**3) * 1e3
        k_hex_bz = kxy_hex_3d(T, eta_v, bz_cutoff=True, nqz=10) * 1e3
        k_tr_c, k_tr_d = eval_trig_5(T, eta_v, Gam, r_cut=0.15)
        k_hq = kappa_HQ_3D_over_T * T * 1e3
        print(f"  {lbl:>13s} {T:4.1f} {eta_v*1e5:9.3f} {k_shr_bruin:+9.5f} {k_hex_bz:+9.5f} {k_tr_c:+9.5f} {k_tr_d:+9.5f} {abs(k_hex_bz)/k_hq:9.5f} {k_tr_d/k_hq:+9.5f}")
        if T <= 4.5:
            assert abs(k_hex_bz) / k_hq < 0.005, "Low-T hexagonal must be < 0.5% of HQ"
            assert abs(k_tr_d) / k_hq < 0.003, "Low-T trigonal (r_cut=0.15) must be < 0.3% of HQ"

    # Explicit 2x angular-cutoff sensitivity check (r_cut = 0.075, 0.15, 0.30 rad)
    print("  Cutoff sensitivity (r_cut = 0.075 / 0.15 / 0.30 rad, damped C14=5 GPa):")
    for T_s, eta_s, Gam_s, lbl_s in [(2.0, 3.450e-5, 1.8e7, "2K B||c"), (4.5, 1.247e-5, 5.8e7, "4.5K 55deg"), (20.0, 2.388e-5, 1.3e10, "20K B||c")]:
        vs = [eval_trig_5(T_s, eta_s, Gam_s, rc)[1] for rc in (0.075, 0.15, 0.30)]
        hq_s = kappa_HQ_3D_over_T * T_s * 1e3
        print(f"    {lbl_s:10s}: {vs[0]:+.5f} / {vs[1]:+.5f} / {vs[2]:+.5f} mW/(K m)  ({vs[2]/hq_s*100:.3f}% HQ at r_cut=0.30)")
        if T_s <= 4.5:
            assert vs[2] / hq_s < 0.0035
    print("  Verified low-T (2-4.5 K) intrinsic eta_xzyz < 0.5% of kappa_HQ across hexagonal & trigonal R-3  [PASS]\n")


# =============================================================================
# TEST 5: AUDIT OF DHAKAL ET AL. (arXiv:2407.00660v5, DEC 2026) B || a THEORY
# =============================================================================
def test_5_dhakal_audit():
    print("=" * 78)
    print("TEST 5: EXACT AUDIT OF DHAKAL ET AL. (arXiv:2407.00660v5, DEC 2026) B || a")
    print("=" * 78)
    rlu = 4.0 * np.pi / (np.sqrt(3.0) * 6.0577e-10)
    cZA, cTA, cLA = 837.0, 1483.0, 3575.0
    q_bz_2d = np.sqrt(8.0 * np.pi / (np.sqrt(3.0) * 6.0577e-10**2))
    e_yzyy, e_xxyz, e_xzxy, e_xxxy, e_xyyy = 7.5e-4, 4.0e-4, -4.0e-4, 2.5e-4, 2.5e-4

    # Construct full 4-index Hall viscosity tensor for 2'/m' (B || a)
    T_dh = np.zeros((3, 3, 3, 3))
    def add_c(a, b, d, g, val):
        for i, j in set([(a, b), (b, a)]):
            for k, l in set([(d, g), (g, d)]):
                T_dh[i, j, k, l] += val
                T_dh[k, l, i, j] -= val
    add_c(1, 2, 1, 1, e_yzyy)
    add_c(0, 0, 1, 2, e_xxyz)
    add_c(0, 2, 0, 1, e_xzxy)
    add_c(0, 0, 0, 1, e_xxxy)
    add_c(0, 1, 1, 1, e_xyyy)

    def A_dh(q, T_ten):
        return -np.einsum("abdg,b,g->ad", T_ten, q, q)

    # 5a. Verify exact match with Dhakal Eqs. (B21)-(B23)
    th0 = 0.73; qm0 = 1.0e9
    q2d = np.array([qm0 * np.cos(th0), qm0 * np.sin(th0), 0.0])
    A2 = A_dh(q2d, T_dh)
    eZA = np.array([0., 0., 1.], dtype=complex)
    eTA = np.array([-1j * np.sin(th0), 1j * np.cos(th0), 0.], dtype=complex)
    eLA = np.array([1j * np.cos(th0), 1j * np.sin(th0), 0.], dtype=complex)
    c, s = np.cos(th0), np.sin(th0)
    b21 = (1j / (rho * np.sqrt(cZA * cTA))) * qm0 * (e_xzxy * c**3 - (-e_yzyy + e_xzxy - e_xxyz) * c * s**2)
    b22 = (1j / (rho * np.sqrt(cZA * cLA))) * qm0 * ((2 * e_xzxy - e_xxyz) * c**2 * s - (-e_yzyy) * s**3)
    b23 = (1.0 / (rho * np.sqrt(cTA * cLA))) * qm0 * (-e_xxxy * c**2 - e_xyyy * s**2)
    assert abs(-(eZA.conj() @ A2 @ eTA) / (rho * np.sqrt(cZA * cTA) * qm0) / b21 - 1.0) < 1e-12
    assert abs(-(eZA.conj() @ A2 @ eLA) / (rho * np.sqrt(cZA * cLA) * qm0) / b22 - 1.0) < 1e-12
    assert abs(-(eTA.conj() @ A2 @ eLA) / (rho * np.sqrt(cTA * cLA) * qm0) / b23 - 1.0) < 1e-12
    print("  Tensor A_dh reproduces Dhakal Eqs. (B21)-(B23) to < 1e-12 relative error")

    # 5b. Verify moving-basis omission of O(eta) TA-LA Berry curvature
    g3 = np.diag([1., 1., 1., -1., -1., -1.])
    def H_dh_mov(qx, qy, only_tala=False):
        q = np.hypot(qx, qy)
        cc, ss = qx / q, qy / q
        ez_t = 0.0 if only_tala else (1j / (rho * np.sqrt(cZA * cTA))) * q * (e_xzxy * cc**3 - (-e_yzyy + e_xzxy - e_xxyz) * cc * ss**2)
        ez_l = 0.0 if only_tala else (1j / (rho * np.sqrt(cZA * cLA))) * q * ((2 * e_xzxy - e_xxyz) * cc**2 * ss - (-e_yzyy) * ss**3)
        et_l = (1.0 / (rho * np.sqrt(cTA * cLA))) * q * (-e_xxxy * cc**2 - e_xyyy * ss**2)
        Nb = np.array([[0., ez_t, ez_l], [ez_t, 0., et_l], [ez_l, -et_l, 0.]], dtype=complex)
        Lam = np.diag([cZA * q, cTA * q, cLA * q])
        Hq = np.block([[Lam + 0.5j * (Lam @ Nb + Nb @ Lam), 0.5j * (Lam @ Nb - Nb @ Lam)],
                       [-0.5j * (Lam @ Nb - Nb @ Lam), Lam - 0.5j * (Lam @ Nb + Nb @ Lam)]])
        return Hq, g3 @ Hq

    def berry_mov(qx, qy, only_tala=False):
        _, H = H_dh_mov(qx, qy, only_tala)
        w, V = eig(H)
        o = np.argsort(w.real); w = w[o].real; V = V[:, o]
        Rs, Ls = [], []
        for i in range(6):
            r = V[:, i]
            nrm = np.real(np.vdot(r, g3 @ r))
            sg = 1.0 if nrm > 0 else -1.0
            r = r / np.sqrt(abs(nrm))
            Rs.append(r); Ls.append(sg * (g3 @ r).conj())
        Rs, Ls = np.array(Rs), np.array(Ls)
        dk = 1e-5 * np.hypot(qx, qy)
        dHx = (H_dh_mov(qx + dk, qy, only_tala)[1] - H_dh_mov(qx - dk, qy, only_tala)[1]) / (2 * dk)
        dHy = (H_dh_mov(qx, qy + dk, only_tala)[1] - H_dh_mov(qx, qy - dk, only_tala)[1]) / (2 * dk)
        Mx, My = Ls @ dHx @ Rs.T, Ls @ dHy @ Rs.T
        return np.array([-2.0 * np.imag(sum(Mx[n, m] * My[m, n] / (w[n] - w[m])**2 for m in range(6) if m != n)) for n in [3, 4, 5]])

    def M_2d_dh(q):
        qx, qy, _ = q; q2 = qx * qx + qy * qy
        return rho * np.array([[cTA**2 * q2 + (cLA**2 - cTA**2) * qx * qx, (cLA**2 - cTA**2) * qx * qy, 0.0],
                               [(cLA**2 - cTA**2) * qx * qy, cTA**2 * q2 + (cLA**2 - cTA**2) * qy * qy, 0.0],
                               [0.0, 0.0, cZA**2 * q2]])

    T_tala_only = np.zeros((3, 3, 3, 3))
    for i, j in [(0, 0)]:
        for k, l in [(0, 1), (1, 0)]:
            T_tala_only[i, j, k, l] += e_xxxy; T_tala_only[k, l, i, j] -= e_xxxy
    for i, j in [(0, 1), (1, 0)]:
        for k, l in [(1, 1)]:
            T_tala_only[i, j, k, l] += e_xyyy; T_tala_only[k, l, i, j] -= e_xyyy
    om_mov_tala = berry_mov(0.6e9, 0.8e9, only_tala=True)
    _, om_cart_tala = berry_kubo_3d(np.array([0.6e9, 0.8e9, 0.0]), M_2d_dh, lambda q: A_dh(q, T_tala_only))
    assert np.max(np.abs(om_mov_tala)) < 1e-35 and abs(om_cart_tala[1]) > 1e-20
    print(f"  Moving-basis gauge omission (pure TA-LA): Dhakal Eq.(21) Om_TA={om_mov_tala[1]:+.2e} vs exact Cartesian Om_TA={om_cart_tala[1]:+.4e}")

    # 5c. Exact dynamical instability threshold of Dhakal linearized Eq. (18)
    def min_hq_eig(q_r):
        return min(np.min(np.linalg.eigvalsh(H_dh_mov(q_r * rlu * np.cos(th), q_r * rlu * np.sin(th))[0])) / (cZA * q_r * rlu)
                   for th in np.linspace(0.0, np.pi, 36))
    q_instab = brentq(min_hq_eig, 0.2, 0.45, xtol=1e-4)
    q_T_10K = 3.0 * kB * 10.0 / (hbar * cZA * rlu)
    max_im_040 = max(np.max(np.abs(np.imag(eig(H_dh_mov(0.40 * rlu * np.cos(th), 0.40 * rlu * np.sin(th))[1])[0]))) / (cZA * 0.40 * rlu)
                     for th in np.linspace(0.0, np.pi, 36))
    assert q_instab < q_T_10K < 0.50 and max_im_040 > 0.3
    print(f"  Dhakal Eq.(18) Bogoliubov instability: q_instab = {q_instab:.3f} rlu < q_T(10 K) = {q_T_10K:.3f} rlu (max |Im w|/(cZA q) = {max_im_040:.3f} at 0.40 rlu)")

    # 5d. Compare Dhakal Eq.(27) (q=inf vs q<=BZ) with exact non-perturbative Cartesian 2D (+A^T A, BZ) and 3D!
    q_sm = 0.01 * rlu
    ths_m = np.linspace(0.0, 2.0 * np.pi, 36, endpoint=False)
    Om_th_int = sum((2.0 * np.pi / len(ths_m)) * (berry_mov(q_sm * np.cos(th), q_sm * np.sin(th)) / q_sm) * (rlu**3) for th in ths_m)
    pref_27 = (3.0 / (2.0 * np.pi**3)) * quad(lambda x: x**2 * float(c2_fast(x)), 0.0, 50.0)[0]
    assert abs(pref_27 - 2.00655) < 1e-4
    cs = [cZA, cTA, cLA]

    # Exact 2D Cartesian (+A^T A, BZ cutoff) for Full Dhakal (scale=1.0) and Shragai scale (scale=0.05)
    def eval_2d_cart(scale, nq=18, nth=20):
        qs, wqs = np.polynomial.legendre.leggauss(nq)
        q_n, q_w = 0.5 * q_bz_2d * (qs + 1.0), 0.5 * q_bz_2d * wqs
        ths = np.linspace(0.0, np.pi, nth, endpoint=False)
        Wg = np.zeros((nq, nth, 3)); Og = np.zeros((nq, nth, 3))
        Ts = scale * T_dh
        for iq, qm in enumerate(q_n):
            for it, th in enumerate(ths):
                Wg[iq, it], Og[iq, it] = berry_kubo_3d(np.array([qm * np.cos(th), qm * np.sin(th), 0.0]), M_2d_dh, lambda q: A_dh(q, Ts))
        out = {}
        for T in [2.0, 3.0, 5.0, 10.0]:
            tot = 0.0
            for iq, (qm, wq) in enumerate(zip(q_n, q_w)):
                tot += wq * qm * (2.0 * np.pi / nth) * sum(np.sum(c2_fast(hbar * Wg[iq, it] / (kB * T)) * Og[iq, it]) for it in range(nth))
            out[T] = (-(kB**2 / hbar) * tot / (2.0 * np.pi)**2) / kappa_Q_2D
        return out

    res_2d_full = eval_2d_cart(1.0, nq=18, nth=20)
    res_2d_full_fine = eval_2d_cart(1.0, nq=24, nth=24)
    assert abs(res_2d_full[10.0] - res_2d_full_fine[10.0]) / abs(res_2d_full_fine[10.0]) < 1e-3
    res_2d_shr = eval_2d_cart(0.05, nq=18, nth=20)

    # Exact 3D Cartesian (+A^T A, 3D BZ cutoff) using full upper hemisphere (phi in [0,2pi)) & verified inversion symmetry P
    def sh_minus_sv_5(r):
        sh = C66_RU * r * r + C44_RU
        tr = (C11_RU * r * r + C44_RU) + (C44_RU * r * r + C33_RU)
        det = (C11_RU * r * r + C44_RU) * (C44_RU * r * r + C33_RU) - (C13_RU + C44_RU)**2 * r * r
        return sh - 0.5 * (tr - np.sqrt(tr * tr - 4.0 * det))
    th_ring_5 = np.arctan(brentq(sh_minus_sv_5, 0.1, 2.0))
    q_inv_chk = np.array([0.4e9, 0.3e9, 0.7e9])
    _, oi1 = berry_kubo_3d(q_inv_chk, lambda q: M_trig(q, 0.0), lambda q: A_dh(q, T_dh))
    _, oi2 = berry_kubo_3d(-q_inv_chk, lambda q: M_trig(q, 0.0), lambda q: A_dh(q, T_dh))
    assert np.max(np.abs(oi1 - oi2)) / np.max(np.abs(oi1)) < 1e-12

    def eval_3d_cart(scale, nqs=6, nts=5, nph=23):
        edges = [1e-4, 0.03, th_ring_5 - 0.05, th_ring_5, th_ring_5 + 0.05, np.pi / 2.0 - 1e-4]
        ts, wts = np.polynomial.legendre.leggauss(nts)
        ths = np.concatenate([0.5 * (b - a) * ts + 0.5 * (a + b) for a, b in zip(edges[:-1], edges[1:])])
        wths = np.concatenate([0.5 * (b - a) * wts for a, b in zip(edges[:-1], edges[1:])])
        phis = np.linspace(0.013, 2.0 * np.pi + 0.013, nph, endpoint=False)
        qs, wqs = np.polynomial.legendre.leggauss(nqs)
        Ts = scale * T_dh
        out = {2.0: 0.0, 5.0: 0.0, 10.0: 0.0}
        for th, wth in zip(ths, wths):
            cth, sth = np.cos(th), np.sin(th)
            qmax = min(qz_max_RU / cth, qp_max_RU / sth)
            qedges = [0.0, 0.25 * qmax, qmax]
            qn = np.concatenate([0.5 * (b - a) * qs + 0.5 * (a + b) for a, b in zip(qedges[:-1], qedges[1:])])
            qw = np.concatenate([0.5 * (b - a) * wqs for a, b in zip(qedges[:-1], qedges[1:])])
            for qm, wq in zip(qn, qw):
                sT = {2.0: 0.0, 5.0: 0.0, 10.0: 0.0}
                for ph in phis:
                    qv = qm * np.array([sth * np.cos(ph), sth * np.sin(ph), cth])
                    w, om = berry_kubo_3d(qv, lambda q: M_trig(q, 0.0), lambda q: A_dh(q, Ts))
                    for T in (2.0, 5.0, 10.0):
                        sT[T] += np.sum(c2_fast(hbar * w / (kB * T)) * om)
                jac = 2.0 * wq * qm**2 * wth * sth * (2.0 * np.pi / nph)
                for T in (2.0, 5.0, 10.0):
                    out[T] += jac * sT[T]
        for T in (2.0, 5.0, 10.0):
            k3 = -(kB**2 * T / hbar) * out[T] / (2.0 * np.pi)**3
            out[T] = (k3 * d_layer / T) / kappa_Q_2D
        return out

    res_3d_full_coarse = eval_3d_cart(1.0, nqs=6, nts=5, nph=23)
    res_3d_full = eval_3d_cart(1.0, nqs=8, nts=6, nph=37)
    assert abs(res_3d_full[2.0] - res_3d_full_coarse[2.0]) / abs(res_3d_full[2.0]) < 0.06
    res_3d_shr = eval_3d_cart(0.05, nqs=6, nts=5, nph=23)
    print(f"  3D spherical convergence (Full 2K/10K): coarse={res_3d_full_coarse[2.0]:+.5f}/{res_3d_full_coarse[10.0]:+.5f} vs fine={res_3d_full[2.0]:+.5f}/{res_3d_full[10.0]:+.5f}")

    print(f"  {'T(K)':>4s} | {'Eq27(q=inf)':>11s} {'Eq27(q<=BZ)':>11s} | {'2D_Cart(Full)':>13s} {'2D_Cart(Shr)':>12s} | {'3D_Cart(Full)':>13s} {'3D_Cart(Shr)':>12s}")
    for T in [2.0, 5.0, 10.0]:
        v_inf = sum(-pref_27 * (kB * T / (hbar * cs[b] * rlu))**3 * Om_th_int[b] for b in range(3))
        v_bz = sum(-(3.0 / (2.0 * np.pi**3)) * quad(lambda x: x**2 * float(c2_fast(x)), 0.0,
                   min(hbar * cs[b] * q_bz_2d / (kB * T), 50.0))[0] * (kB * T / (hbar * cs[b] * rlu))**3 * Om_th_int[b] for b in range(3))
        print(f"  {T:4.1f} | {v_inf:+11.5f} {v_bz:+11.5f} | {res_2d_full[T]:+13.5f} {res_2d_shr[T]:+12.5f} | {res_3d_full[T]:+13.5f} {res_3d_shr[T]:+12.5f}")
    assert abs(res_2d_shr[2.0]) / 0.5 < 0.005 and abs(res_3d_full[2.0]) / 0.5 < 0.005 and abs(res_3d_shr[2.0]) / 0.5 < 0.001
    print("  Verified exact 2D & 3D planar-field intrinsic phonon Hall < 0.5% of HQ at 2 K  [PASS]\n")


# =============================================================================
# TEST 6: GENERALIZED COEXISTING BULK + CHIRAL EDGE BEM (HALASZ 2025 / PRL 2026)
# =============================================================================
def test_6_coexisting_bem():
    print("=" * 78)
    print("TEST 6: GENERALIZED COEXISTING BULK + CHIRAL EDGE BEM & 2-GEOMETRY SEPARATION")
    print("=" * 78)

    def smooth_clover(rho_cut, n_tot):
        phis = np.linspace(0.0, 2.0 * np.pi, n_tot, endpoint=False)
        rs = 0.5 * (rho_cut + (1.0 - rho_cut) * (np.cos(2.0 * phis)**2)**2)
        return np.column_stack([rs * np.cos(phis), rs * np.sin(phis)])

    def solve_bem(pts, kxx, kxy_bulk, k_edge, ell):
        N = len(pts)
        p_next = np.roll(pts, -1, axis=0)
        mid = 0.5 * (pts + p_next)
        diff = p_next - pts
        d = np.linalg.norm(diff, axis=1)
        G = np.zeros((N, N)); dG = np.zeros((N, N))
        for j in range(N):
            Rj = mid[j]
            for k in range(N):
                if k == j:
                    G[j, k] = (d[k] / (2.0 * np.pi)) * (np.log(d[k] / 2.0) - 1.0)
                    dG[j, k] = -0.5
                else:
                    v1, v2 = pts[k] - Rj, p_next[k] - Rj
                    dG[j, k] = np.arctan2(v1[0] * v2[1] - v1[1] * v2[0], v1[0] * v2[0] + v1[1] * v2[1]) / (2.0 * np.pi)
                    g1 = mid[k] - (0.5 / np.sqrt(3.0)) * diff[k]
                    g2 = mid[k] + (0.5 / np.sqrt(3.0)) * diff[k]
                    G[j, k] = (d[k] / (4.0 * np.pi)) * (np.log(np.linalg.norm(g1 - Rj)) + np.log(np.linalg.norm(g2 - Rj)))
        D = np.zeros((N, N))
        for j in range(N):
            jm, jp = (j - 1) % N, (j + 1) % N
            D[j, j] = 1.0 / (d[j] + d[jm]) - 1.0 / (d[j] + d[jp])
            D[j, jp] = +1.0 / (d[j] + d[jp])
            D[j, jm] = -1.0 / (d[j] + d[jm])
        ell_s = ell if k_edge >= 0.0 else -ell
        M_edge = k_edge * (D @ np.linalg.inv(np.eye(N) + ell_s * D)) if abs(k_edge) > 0.0 else np.zeros((N, N))
        phis = np.arctan2(mid[:, 1], mid[:, 0])
        rs = np.linalg.norm(mid, axis=1)
        is_bath = (rs > 0.48) & (np.abs(phis) < 0.08)
        is_heat = (rs > 0.48) & (np.abs(np.abs(phis) - np.pi) < 0.08)
        p_val = 1.0 / np.sum(d[is_heat])
        A_sys = np.zeros((2 * N, 2 * N)); b_sys = np.zeros(2 * N)
        A_sys[:N, :N] = dG; A_sys[:N, N:] = -G
        M_bc = kxy_bulk * D + M_edge
        for j in range(N):
            if is_bath[j]:
                A_sys[N + j, j] = 1.0
            else:
                A_sys[N + j, :N] = M_bc[j, :]
                A_sys[N + j, N + j] = kxx
                b_sys[N + j] = p_val if is_heat[j] else 0.0
        Tb = np.linalg.solve(A_sys, b_sys)[:N]
        jA = np.argmin(np.abs(phis - np.pi / 2.0) + (rs < 0.48) * 10.0)
        jB = np.argmin(np.abs(phis + np.pi / 2.0) + (rs < 0.48) * 10.0)
        return Tb[jA], Tb[jB]

    def antisym_Lam(pts, kb, ke, ell):
        Ap, Bp = solve_bem(pts, 1.0, +kb, +ke, ell)
        Am, Bm = solve_bem(pts, 1.0, -kb, -ke, ell)
        return -0.5 * ((Ap - Bp) - (Am - Bm))

    kb_true, ke_true, ell0 = 0.005, 0.005, 0.30
    thetas = {}
    Lams_tot = {}
    for rho_c in [1.0, 0.20, 0.10]:
        pts120 = smooth_clover(rho_c, 120)
        pts200 = smooth_clover(rho_c, 200)
        Lb_120 = antisym_Lam(pts120, kb_true, 0.0, ell0)
        Lb_200 = antisym_Lam(pts200, kb_true, 0.0, ell0)
        Le_120 = antisym_Lam(pts120, 0.0, ke_true, ell0)
        Le_200 = antisym_Lam(pts200, 0.0, ke_true, ell0)
        Lt_200 = antisym_Lam(pts200, kb_true, ke_true, ell0)
        conv_e = abs(Le_200 - Le_120) / abs(Le_200)
        add_err = abs(Lt_200 - (Lb_200 + Le_200)) / abs(Lt_200)
        assert conv_e < 0.01 and add_err < 5e-3
        thetas[rho_c] = Le_200 / ke_true
        Lams_tot[rho_c] = Lt_200
        print(f"  rho={rho_c:4.2f}: Lam_bulk/kb={Lb_200/kb_true:.5f} | theta(ell=0.3D)={thetas[rho_c]:.4f} (N=120->200 err={conv_e:.2e}) | add_err={add_err:.2e}")

    # Test exact 2-geometry algebraic separation between rho1=1.0 and rho2=0.10!
    th1, th2 = thetas[1.0], thetas[0.10]
    L1, L2 = Lams_tot[1.0], Lams_tot[0.10]
    ke_rec = (L2 - L1) / (th2 - th1)
    kb_rec = (th2 * L1 - th1 * L2) / (th2 - th1)
    err_ke = abs(ke_rec - ke_true) / ke_true
    err_kb = abs(kb_rec - kb_true) / kb_true
    assert err_ke < 0.025 and err_kb < 0.025
    print(f"  2-geometry algebraic recovery (rho=1.0 vs 0.10): ke_rec={ke_rec:.5f} (true {ke_true}, err={err_ke:.2%}), kb_rec={kb_rec:.5f} (true {kb_true}, err={err_kb:.2%})  [PASS]\n")


# =============================================================================
# TEST 7: 2D P1 FEM KNUDSEN PHONON BOUNDARY-SCATTERING AUDIT (PRL 136, 226301)
# =============================================================================
def test_7_knudsen_fem():
    print("=" * 78)
    print("TEST 7: 2D P1 FEM KNUDSEN BOUNDARY-SCATTERING AUDIT IN FIB CONSTRICTION")
    print("=" * 78)

    # Precompute averaged P1 element matrices preserving 90-deg symmetry
    J_sk = np.array([[0.0, 1.0], [-1.0, 0.0]])
    splits = [
        (np.array([[-1., -1.], [1., 0.], [0., 1.]]), [0, 1, 2]),
        (np.array([[1., 1.], [-1., 0.], [0., -1.]]), [3, 2, 1]),
        (np.array([[-1., 0.], [1., -1.], [0., 1.]]), [0, 1, 3]),
        (np.array([[0., -1.], [1., 0.], [-1., 1.]]), [0, 3, 2]),
    ]
    A_sym = np.zeros((4, 4)); A_skew = np.zeros((4, 4))
    for g, idx in splits:
        for a in range(3):
            for b in range(3):
                A_sym[idx[a], idx[b]] += 0.25 * np.dot(g[a], g[b])
                A_skew[idx[a], idx[b]] += 0.25 * (g[a] @ J_sk @ g[b])

    def build_mask(N, rho_cut):
        xs = (np.arange(N) + 0.5) / N - 0.5
        X, Y = np.meshgrid(xs, xs, indexing="ij")
        mask = np.ones((N, N), dtype=bool)
        if rho_cut < 0.999:
            r = np.hypot(X, Y)
            d_diag = np.abs(np.abs(X) - np.abs(Y)) / np.sqrt(2.0)
            r_neck = 0.5 * rho_cut
            w_w = np.maximum(1.5 / N, (r - r_neck) * np.tan(np.radians(15.0)))
            mask[(r > r_neck) & (d_diag < w_w)] = False
        return mask

    def solve_fem(mask, kxx_f, kxy_f, N):
        na = np.zeros((N + 1, N + 1), dtype=bool)
        na[:-1, :-1] |= mask; na[1:, :-1] |= mask; na[:-1, 1:] |= mask; na[1:, 1:] |= mask
        nid = -np.ones((N + 1, N + 1), dtype=int)
        coords = np.argwhere(na)
        ndof = len(coords)
        nid[coords[:, 0], coords[:, 1]] = np.arange(ndof)
        ci, cj = np.where(mask)
        nc = np.stack([nid[ci, cj], nid[ci + 1, cj], nid[ci, cj + 1], nid[ci + 1, cj + 1]], axis=1)
        kx_c, ky_c = kxx_f[ci, cj], kxy_f[ci, cj]
        rows, cols, vals = [], [], []
        for a in range(4):
            for b in range(4):
                rows.append(nc[:, a]); cols.append(nc[:, b])
                vals.append(kx_c * A_sym[a, b] + ky_c * A_skew[a, b])
        A_m = coo_matrix((np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))), shape=(ndof, ndof)).tolil()
        ys = np.arange(N + 1) / N - 0.5
        rhs = np.zeros(ndof)
        h_nodes = [nid[0, iy] for iy in range(N + 1) if nid[0, iy] >= 0 and abs(ys[iy]) <= 0.12]
        b_nodes = [nid[N, iy] for iy in range(N + 1) if nid[N, iy] >= 0 and abs(ys[iy]) <= 0.12]
        wh = np.ones(len(h_nodes)); wh[0] = 0.5; wh[-1] = 0.5; wh /= np.sum(wh)
        for ii, w in zip(h_nodes, wh):
            rhs[ii] = w
        for ii in b_nodes:
            A_m.rows[ii] = [ii]; A_m.data[ii] = [1.0]; rhs[ii] = 0.0
        T_sol = spsolve(A_m.tocsr(), rhs)
        Tg = np.full((N + 1, N + 1), np.nan)
        Tg[coords[:, 0], coords[:, 1]] = T_sol
        return Tg

    # Run l_bulk/D = 0.05 (50 um on 1 mm crystal, Bruin 2022 at 2 K) at N = 100
    N = 100; l_D = 0.05; kxy0 = 0.01; lam0 = kxy0 / (1.0 + kxy0**2)
    print(f"  Knudsen audit (l_bulk/D = {l_D}, N = {N}):")
    print(f"  {'rho':>5s} {'kxx_eff':>8s} | {'lam(t^0)':>8s} {'kxy(t^0)':>8s} | {'lam(t^1)':>8s} {'kxy(t^1)':>8s} | {'lam(t^2)':>8s} {'kxy(t^2)':>8s}")
    res_tbl = {}
    for rho_c in [1.0, 0.5, 0.2, 0.10, 0.06]:
        mask = build_mask(N, rho_c)
        T0_u = solve_fem(mask, np.ones((N, N)), np.zeros((N, N)), N)
        iL, iR = int(0.15 * N), int(0.85 * N)
        chi = T0_u[iL, N // 2] - T0_u[iR, N // 2]
        dist = distance_transform_edt(np.pad(mask, 1, constant_values=False))[1:-1, 1:-1] / N
        lr = 1.0 / (1.0 + l_D / np.maximum(2.0 * dist, 0.5 / N))
        T0 = solve_fem(mask, lr, np.zeros((N, N)), N)
        kxx_eff = chi / (T0[iL, N // 2] - T0[iR, N // 2])
        row = []
        for pw in [0, 1, 2]:
            Tp = solve_fem(mask, lr, +kxy0 * (lr**pw), N)
            Tm = solve_fem(mask, lr, -kxy0 * (lr**pw), N)
            Lam = 0.5 * ((Tp[N // 2, 0] - Tp[N // 2, N]) - (Tm[N // 2, 0] - Tm[N // 2, N]))
            row.append((Lam / lam0, (kxx_eff**2) * Lam / kxy0))
        res_tbl[rho_c] = (kxx_eff, row)
        print(f"  {rho_c:5.2f} {kxx_eff:8.4f} | {row[0][0]:8.3f} {row[0][1]:8.4f} | {row[1][0]:8.3f} {row[1][1]:8.4f} | {row[2][0]:8.3f} {row[2][1]:8.4f}")

    # Verify mesh convergence at rho = 0.10 (N = 60 vs 100 vs 140)
    kxy_t0_mesh = []
    for Nm in [60, 100, 140]:
        mm = build_mask(Nm, 0.10)
        Tu = solve_fem(mm, np.ones((Nm, Nm)), np.zeros((Nm, Nm)), Nm)
        iL, iR = int(0.15 * Nm), int(0.85 * Nm)
        chi_m = Tu[iL, Nm // 2] - Tu[iR, Nm // 2]
        dm = distance_transform_edt(np.pad(mm, 1, constant_values=False))[1:-1, 1:-1] / Nm
        lrm = 1.0 / (1.0 + l_D / np.maximum(2.0 * dm, 0.5 / Nm))
        Tm0 = solve_fem(mm, lrm, np.zeros((Nm, Nm)), Nm)
        kxx_m = chi_m / (Tm0[iL, Nm // 2] - Tm0[iR, Nm // 2])
        Tp = solve_fem(mm, lrm, +kxy0 * np.ones((Nm, Nm)), Nm)
        Tm = solve_fem(mm, lrm, -kxy0 * np.ones((Nm, Nm)), Nm)
        Lm = 0.5 * ((Tp[Nm // 2, 0] - Tp[Nm // 2, Nm]) - (Tm[Nm // 2, 0] - Tm[Nm // 2, Nm]))
        kxy_t0_mesh.append((kxx_m**2) * Lm / kxy0)
    err_mesh = abs(kxy_t0_mesh[2] - kxy_t0_mesh[1]) / kxy_t0_mesh[2]
    assert err_mesh < 0.02
    print(f"  FEM mesh convergence (rho=0.10, tau^0 kxy_eff): N=60:{kxy_t0_mesh[0]:.4f}, N=100:{kxy_t0_mesh[1]:.4f}, N=140:{kxy_t0_mesh[2]:.4f} (100->140 err={err_mesh:.2%})")

    # Verify key discriminator bounds:
    # tau^0 lam_yx enhances by >4x, YET kxy_eff shifts by <20%; tau^1 and tau^2 SUPPRESS kxy_eff!
    rat_lam_t0 = res_tbl[0.06][1][0][0] / res_tbl[1.0][1][0][0]
    rat_kxy_t0 = res_tbl[0.06][1][0][1] / res_tbl[1.0][1][0][1]
    rat_kxy_t1 = res_tbl[0.06][1][1][1] / res_tbl[1.0][1][1][1]
    rat_kxy_t2 = res_tbl[0.06][1][2][1] / res_tbl[1.0][1][2][1]
    assert rat_lam_t0 > 4.0 and 0.9 < rat_kxy_t0 < 1.25
    assert rat_kxy_t1 < 0.65 and rat_kxy_t2 < 0.35
    print(f"  Ratio (rho=0.06 / rho=1.00): lam(t^0)={rat_lam_t0:.2f}x | kxy_eff(t^0)={rat_kxy_t0:.2f}x, kxy_eff(t^1)={rat_kxy_t1:.2f}x, kxy_eff(t^2)={rat_kxy_t2:.2f}x  [PASS]\n")


if __name__ == "__main__":
    t0 = time.time()
    test_1_sign_calibration()
    test_2_isotropic_theorem()
    test_3_bastin_damping()
    test_4_anisotropic_rucl3()
    test_5_dhakal_audit()
    test_6_coexisting_bem()
    test_7_knudsen_fem()
    dt = time.time() - t0
    print("=" * 78)
    print(f"ALL 7 VERIFICATION MODULES PASSED CLEANLY IN {dt:.1f} SECONDS!")
    print("=" * 78)
