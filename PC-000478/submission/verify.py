#!/usr/bin/env python3
"""
Verification script for Physics Commons PC-478:
"Bulk superconducting order parameter of UTe2 at ambient pressure"

Dependencies: Python 3 stdlib, numpy, scipy ONLY. No network access.
Runtime target: < 90 seconds.

Structure:
  Part 0: Published Baselines
    - B1: Gross (1986) / Ishihara (2023) spherical-FS axial point-node penetration depth
    - B2: Christiansen (2025) 4-band BCO tight-binding model (Model C) symmetries,
          Fermi surface, lambda_0 anisotropy, and node locations
    - B3: Hayes (2026) 4-band Doppler + SCTMA thermal conductivity oscillation baseline
    - B4: Hosoi (2026) pseudo-nodal threshold & Matsumura (2023/2025) NMR baseline
  Part 1: Symmetry Audit of Published 4-Band UTe2 Models (delta*rho_0 vs delta*(rho_0+rho_1))
  Part 2: Exact Immm Nodal-Velocity Theorem, Orbital rho_2 Protection, Accidental Line Nodes,
          Topological Nodal Lifshitz Transition at alpha_z^crit, & Single-Component 3-Axis T^2
  Part 3: Internal Mutual Exclusion in B2u (Ishihara Delta_lambda_a vs Hayes kappa_a) &
          Quantitative Closure of the SCTMA Impurity Escape Route
  Part 4: Zero-Free-Parameter Anisotropic London-Doppler Scaling Identity &
          Quantitative Cross-Test of Hosoi (July 2026) vs Hayes (Nov 2026)
  Part 5: 3-Axis NMR f-Wave W-Term & Leggett Wilson-Ratio Bounds, Ultrasound GL Shear Bounds,
          and Interface Little-Group Josephson Selection-Rule Audit
"""

import time
import numpy as np
from scipy.integrate import quad
from scipy.interpolate import CubicSpline
from scipy.optimize import brentq

# =============================================================================
# 0. PUBLISHED PHYSICAL CONSTANTS & HAMILTONIANS
# =============================================================================
# Lattice constants (Angstrom) [Christiansen PRB 2025 (2503.11603); Wang Nat. Phys. 2025 (2503.17761)]
A_LAT = 4.1611
B_LAT = 6.1222
C_LAT = 13.955

# Upper critical fields of clean Tc = 2.1 K MSF UTe2 (Tesla) [Wu 2024; Hosoi Nat. Commun. 2026 (2603.11278)]
HC2_A = 11.7
HC2_B = 23.0
HC2_C = 16.5

# Pauli matrices in sublattice space
R0 = np.eye(2, dtype=complex)
R1 = np.array([[0.0, 1.0], [1.0, 0.0]], dtype=complex)
R2 = np.array([[0.0, -1j], [1j, 0.0]], dtype=complex)
Z2 = np.zeros((2, 2), dtype=complex)

# Mirror and inversion operators in (U1, U2, Te1, Te2) basis [Christiansen 2025 Table I]
OP_MX = np.block([[R0, Z2], [Z2, R0]])
OP_MY = np.block([[R0, Z2], [Z2, R1]])
OP_MZ = np.block([[R1, Z2], [Z2, R0]])
OP_INV = np.block([[R1, Z2], [Z2, R1]])


def _build_yosida_spline():
    u_grid = np.concatenate([
        np.linspace(0.0, 2.0, 160, endpoint=False),
        np.linspace(2.0, 15.0, 320, endpoint=False),
        np.linspace(15.0, 60.0, 240),
    ])
    y_vals = np.empty_like(u_grid)
    for i, u in enumerate(u_grid):
        if u == 0.0:
            y_vals[i] = 1.0
        else:
            hu = 0.5 * u
            val, _ = quad(
                lambda t: hu * np.cosh(t) / (np.cosh(hu * np.cosh(t)) ** 2),
                0.0,
                np.arccosh(min(300.0 / hu, 1e6)),
                epsabs=1e-13,
                epsrel=1e-12,
            )
            y_vals[i] = val
    return CubicSpline(u_grid, y_vals)


YOSIDA_SPLINE = _build_yosida_spline()


def yosida(u):
    u = np.asarray(u, dtype=float)
    out = np.zeros_like(u)
    m = u < 60.0
    out[m] = np.clip(YOSIDA_SPLINE(u[m]), 0.0, 1.0)
    return out


def kogan_gap_T(t, omega_sq_ln_omega, omega_4):
    """Weak-coupling anisotropic gap Psi(t)/T_c [Kogan 2021; Ishihara Nat. Commun. 2023 Eq. S25]."""
    gamma_e = np.euler_gamma
    zeta3 = 1.2020569031595942
    c1 = np.pi * np.exp(-omega_sq_ln_omega - gamma_e)
    arg = np.exp(gamma_e + omega_sq_ln_omega) * np.sqrt(
        8.0 * (1.0 - t) / (7.0 * zeta3 * t) / omega_4
    )
    return c1 * np.tanh(arg)


def eval_H_vec(kx, ky, kz, model="C"):
    """
    4-band normal-state BCO tight-binding Hamiltonian H_N(k) in dimensionless (k_x a, k_y b, k_z c).
      - 'C':      Christiansen et al., PRB 112, 054510 (2025) [2503.11603], H_{U-Te} = delta*(rho_0+rho_1)
      - 'WH':     Wang et al., Nat. Phys. 21, 1555 (2025) [2503.17761] &
                  Hayes et al., Nat. Commun. (2026) [2512.13877], H_{U-Te} = delta*rho_0
      - 'WH_sym': D2h-symmetrized WH with H_{U-Te} = (delta/2)*(rho_0+rho_1) (matched splitting)
    """
    shape = np.broadcast_shapes(np.shape(kx), np.shape(ky), np.shape(kz))
    kx = np.broadcast_to(kx, shape)
    ky = np.broadcast_to(ky, shape)
    kz = np.broadcast_to(kz, shape)
    H = np.zeros(shape + (4, 4), dtype=complex)

    if model == "C":
        mu_U, dU, tU, tpU, tchU, tpchU, tzU = 0.4, 0.35, 0.15, 0.08, 0.01, 0.0, 0.08
        mu_Te, dTe, tTe, tchTe, tzTe, delta = -1.8, -1.5, -1.5, 0.0, -0.05, 0.045
        fU0 = mu_U - 2.0 * tU * np.cos(kx) - 2.0 * tchU * np.cos(ky)
        fU1 = -(
            dU
            + 2.0 * tpU * np.cos(kx)
            + 2.0 * tpchU * np.cos(ky)
            - 4.0 * tzU * np.cos(kx / 2.0) * np.cos(ky / 2.0) * np.cos(kz / 2.0)
        )
        fU2 = -4.0 * tzU * np.cos(kx / 2.0) * np.cos(ky / 2.0) * np.sin(kz / 2.0)
        fTe0 = mu_Te - 2.0 * tchTe * np.cos(kx)
        fTe1 = -(
            dTe
            - tTe * np.cos(ky)
            - 2.0 * tzTe * np.cos(kx / 2.0) * np.cos(ky / 2.0) * np.cos(kz / 2.0)
        )
        fTe2 = -tTe * np.sin(ky)
        HU11, HU12 = fU0, fU1 - 1j * fU2
        HTe11, HTe12 = fTe0, fTe1 - 1j * fTe2
        hyb_sym = True
    elif model in ("WH", "WH_sym"):
        mu_U, dU, tU, tpU, tchU, tpchU, tzU = -0.355, 0.38, 0.17, 0.08, 0.015, 0.01, -0.0375
        mu_Te, dTe, tTe, tchTe, tzTe, delta = -2.25, -1.4, -1.5, 0.0, -0.05, 0.13
        HU11 = mu_U - 2.0 * tU * np.cos(kx) - 2.0 * tchU * np.cos(ky)
        HU12 = (
            -dU
            - 2.0 * tpU * np.cos(kx)
            - 2.0 * tpchU * np.cos(ky)
            - 4.0 * tzU * np.exp(-1j * kz / 2.0) * np.cos(kx / 2.0) * np.cos(ky / 2.0)
        )
        HTe11 = mu_Te - 2.0 * tchTe * np.cos(kx)
        HTe12 = (
            -dTe
            - tTe * np.exp(-1j * ky)
            - 2.0 * tzTe * np.cos(kx / 2.0) * np.cos(ky / 2.0) * np.cos(kz / 2.0)
        )
        hyb_sym = model == "WH_sym"
        if hyb_sym:
            delta = 0.5 * delta
    else:
        raise ValueError(f"Unknown model: {model}")

    H[..., 0, 0] = HU11
    H[..., 1, 1] = HU11
    H[..., 0, 1] = HU12
    H[..., 1, 0] = np.conj(HU12)
    H[..., 2, 2] = HTe11
    H[..., 3, 3] = HTe11
    H[..., 2, 3] = HTe12
    H[..., 3, 2] = np.conj(HTe12)
    if hyb_sym:
        H[..., 0, 2] = delta
        H[..., 0, 3] = delta
        H[..., 1, 2] = delta
        H[..., 1, 3] = delta
        H[..., 2, 0] = delta
        H[..., 3, 0] = delta
        H[..., 2, 1] = delta
        H[..., 3, 1] = delta
    else:
        H[..., 0, 2] = delta
        H[..., 1, 3] = delta
        H[..., 2, 0] = delta
        H[..., 3, 1] = delta
    return H


def eval_dH_dk(kx, ky, kz, model="C", eps=1e-6):
    """Physical group-velocity operator dH/dk_phys in eV*Angstrom."""
    dHx = (eval_H_vec(kx + eps, ky, kz, model) - eval_H_vec(kx - eps, ky, kz, model)) / (2 * eps) * A_LAT
    dHy = (eval_H_vec(kx, ky + eps, kz, model) - eval_H_vec(kx, ky - eps, kz, model)) / (2 * eps) * B_LAT
    dHz = (eval_H_vec(kx, ky, kz + eps, model) - eval_H_vec(kx, ky, kz - eps, model)) / (2 * eps) * C_LAT
    return dHx, dHy, dHz


def build_fs_mesh(model="C", Nxy=96, Nz=64):
    """
    Exact 3D Fermi surface quadrature mesh in primitive BCO BZ [-pi, pi)^2 x [-2pi, 2pi)
    using marching squares per kz-slice + 3 clamped Newton polish steps and exact
    surface measure dS/|v_F| = dl_xy * dk_z / |v_{F,perp}|.
    """
    gx_inc = np.linspace(-np.pi, np.pi, Nxy + 1)
    gy_inc = np.linspace(-np.pi, np.pi, Nxy + 1)
    gz = np.linspace(-2.0 * np.pi, 2.0 * np.pi, Nz, endpoint=False)
    dx, dy, dz = 2.0 * np.pi / Nxy, 2.0 * np.pi / Nxy, 4.0 * np.pi / Nz
    dkz_phys = dz / C_LAT
    KX, KY = np.meshgrid(gx_inc, gy_inc, indexing="ij")
    all_k, all_dl, all_b = [], [], []

    for kz in gz:
        E = np.linalg.eigvalsh(eval_H_vec(KX, KY, kz, model))
        for b in range(4):
            Eb = E[..., b]
            if Eb.min() >= 0.0 or Eb.max() <= 0.0:
                continue
            e00, e10, e11, e01 = Eb[:-1, :-1], Eb[1:, :-1], Eb[1:, 1:], Eb[:-1, 1:]
            cmin = np.minimum(np.minimum(e00, e10), np.minimum(e11, e01))
            cmax = np.maximum(np.maximum(e00, e10), np.maximum(e11, e01))
            ci, cj = np.where((cmin <= 0.0) & (cmax >= 0.0))
            for i, j in zip(ci, cj):
                vals = (e00[i, j], e10[i, j], e11[i, j], e01[i, j])
                coords = (
                    (gx_inc[i], gy_inc[j]),
                    (gx_inc[i + 1], gy_inc[j]),
                    (gx_inc[i + 1], gy_inc[j + 1]),
                    (gx_inc[i], gy_inc[j + 1]),
                )
                pe = []
                for ai, bi in ((0, 1), (1, 2), (2, 3), (3, 0)):
                    va, vb = vals[ai], vals[bi]
                    if (va <= 0.0 < vb) or (vb <= 0.0 < va):
                        t = -va / (vb - va)
                        pe.append(
                            (
                                coords[ai][0] + t * (coords[bi][0] - coords[ai][0]),
                                coords[ai][1] + t * (coords[bi][1] - coords[ai][1]),
                            )
                        )
                if len(pe) == 2:
                    (x1, y1), (x2, y2) = pe
                    all_k.append((0.5 * (x1 + x2), 0.5 * (y1 + y2), kz))
                    all_dl.append(np.hypot((x2 - x1) / A_LAT, (y2 - y1) / B_LAT))
                    all_b.append(b)
                elif len(pe) == 4:
                    for (x1, y1), (x2, y2) in ((pe[0], pe[1]), (pe[2], pe[3])):
                        all_k.append((0.5 * (x1 + x2), 0.5 * (y1 + y2), kz))
                        all_dl.append(np.hypot((x2 - x1) / A_LAT, (y2 - y1) / B_LAT))
                        all_b.append(b)

    pts = np.array(all_k, dtype=float)
    dls = np.array(all_dl, dtype=float)
    bands = np.array(all_b, dtype=int)
    idx = np.arange(len(pts))
    max_step = 0.5 * min(dx, dy)
    for _ in range(6):
        ev, vec = np.linalg.eigh(eval_H_vec(pts[:, 0], pts[:, 1], pts[:, 2], model))
        E_err = ev[idx, bands]
        vs = vec[idx, :, bands]
        dHx, dHy, _ = eval_dH_dk(pts[:, 0], pts[:, 1], pts[:, 2], model)
        gx_d = np.real(np.einsum("mi,mij,mj->m", vs.conj(), dHx, vs)) / A_LAT
        gy_d = np.real(np.einsum("mi,mij,mj->m", vs.conj(), dHy, vs)) / B_LAT
        g2 = np.maximum(gx_d**2 + gy_d**2, 1e-12)
        ds_x = -E_err * gx_d / g2
        ds_y = -E_err * gy_d / g2
        sc = np.minimum(1.0, max_step / np.maximum(np.hypot(ds_x, ds_y), 1e-30))
        pts[:, 0] += ds_x * sc
        pts[:, 1] += ds_y * sc

    ev, vec = np.linalg.eigh(eval_H_vec(pts[:, 0], pts[:, 1], pts[:, 2], model))
    E_err = ev[idx, bands]
    vs = vec[idx, :, bands]
    dHx, dHy, dHz = eval_dH_dk(pts[:, 0], pts[:, 1], pts[:, 2], model)
    vx = np.real(np.einsum("mi,mij,mj->m", vs.conj(), dHx, vs))
    vy = np.real(np.einsum("mi,mij,mj->m", vs.conj(), dHy, vs))
    vz = np.real(np.einsum("mi,mij,mj->m", vs.conj(), dHz, vs))
    vperp = np.hypot(vx, vy)
    w_dos = dls * dkz_phys / vperp / ((2.0 * np.pi) ** 3)
    wn = w_dos / np.sum(w_dos)
    wx = wn * vx**2
    wx /= np.sum(wx)
    wy = wn * vy**2
    wy /= np.sum(wy)
    wz = wn * vz**2
    wz /= np.sum(wz)

    kx, ky, kz = pts[:, 0], pts[:, 1], pts[:, 2]
    b_uniq = np.unique(bands)
    return {
        "model": model,
        "pts": pts,
        "bands": bands,
        "b_uniq": b_uniq,
        "band_mask0": bands == b_uniq[0],
        "vx": vx,
        "vy": vy,
        "vz": vz,
        "w_dos": w_dos,
        "wn": wn,
        "wx": wx,
        "wy": wy,
        "wz": wz,
        "fx1": np.sin(kx / 2.0) * np.cos(ky / 2.0) * np.cos(kz / 2.0),
        "fx2": np.sin(kx),
        "fy1": np.cos(kx / 2.0) * np.sin(ky / 2.0) * np.cos(kz / 2.0),
        "fy2": np.sin(ky),
        "fz1": np.cos(kx / 2.0) * np.cos(ky / 2.0) * np.sin(kz / 2.0),
        "fz2": np.sin(kz),
        "W": np.sin(kx / 2.0) * np.sin(ky / 2.0) * np.sin(kz / 2.0),
        "vs": vs,
        "max_E_err": float(np.max(np.abs(E_err))),
    }


def eval_d_fast(mesh, irrep, cx, cy, cz, alpha=0.5, alpha_z=0.0, r_band=1.0):
    X = alpha * mesh["fx2"] + (1.0 - alpha) * mesh["fx1"]
    Y = alpha * mesh["fy2"] + (1.0 - alpha) * mesh["fy1"]
    Z = alpha_z * mesh["fz2"] + (1.0 - alpha_z) * mesh["fz1"]
    W = mesh["W"]
    if irrep == "Au":
        dx, dy, dz = cx * X, cy * Y, cz * Z
    elif irrep == "B1u":
        dx, dy, dz = cx * Y, cy * X, cz * W
    elif irrep == "B2u":
        dx, dy, dz = cx * Z, cy * W, cz * X
    elif irrep == "B3u":
        dx, dy, dz = cx * W, cy * Z, cz * Y
    else:
        raise ValueError(irrep)
    if r_band != 1.0:
        sc = np.where(mesh["band_mask0"], 1.0, r_band)
        dx, dy, dz = dx * sc, dy * sc, dz * sc
    return dx, dy, dz


def eval_lambda_chi(mesh, irrep, cx, cy, cz, alpha=0.5, alpha_z=0.0, r_band=1.0,
                    t_fit=(0.05, 0.30), n_pts=16):
    dx, dy, dz = eval_d_fast(mesh, irrep, cx, cy, cz, alpha, alpha_z, r_band)
    d2 = dx * dx + dy * dy + dz * dz
    wn = mesh["wn"]
    norm2 = np.dot(wn, d2)
    Omega = np.sqrt(d2 / norm2)
    avg_om2_ln = np.dot(wn, Omega * Omega * np.log(np.maximum(Omega, 1e-30)))
    avg_om4 = np.dot(wn, Omega**4)

    safe_d2 = np.maximum(d2, 1e-30)
    chi = (
        float(np.dot(wn, dx * dx / safe_d2)),
        float(np.dot(wn, dy * dy / safe_d2)),
        float(np.dot(wn, dz * dz / safe_d2)),
    )

    ts = np.geomspace(t_fit[0], t_fit[1], n_pts)
    psis = np.array([kogan_gap_T(t, avg_om2_ln, avg_om4) / t for t in ts])
    U = psis[:, None] * Omega[None, :]
    Y = yosida(U)
    dla = 1.0 / np.sqrt(np.maximum(1.0 - (Y @ mesh["wx"]), 1e-12)) - 1.0
    dlb = 1.0 / np.sqrt(np.maximum(1.0 - (Y @ mesh["wy"]), 1e-12)) - 1.0
    dlc = 1.0 / np.sqrt(np.maximum(1.0 - (Y @ mesh["wz"]), 1e-12)) - 1.0

    logt = np.log(ts)
    lt_c = logt - np.mean(logt)
    denom = np.dot(lt_c, lt_c)
    ns = tuple(float(np.dot(lt_c, np.log(arr)) / denom) for arr in (dla, dlb, dlc))
    dls = (float(dla[-1]), float(dlb[-1]), float(dlc[-1]))
    return ns, dls, chi, float(np.min(Omega) / np.max(Omega))


def solve_sctma_matsubara(dmag, wn, w_n, Gamma_n, c_cot, max_iter=120, tol=1e-10):
    w_n = np.asarray(w_n, dtype=float)
    d2 = dmag * dmag
    twn = w_n + Gamma_n / (1.0 + c_cot**2)
    for _ in range(max_iter):
        gn = (twn[:, None] / np.sqrt(twn[:, None] ** 2 + d2[None, :])) @ wn
        twn_new = w_n + Gamma_n * gn / (c_cot**2 + gn**2)
        if np.max(np.abs(twn_new - twn)) / (np.max(twn) + 1e-12) < tol:
            return twn_new
        twn = 0.5 * twn + 0.5 * twn_new
    return twn


def eval_lambda_sctma(mesh, irrep, cx, cy, cz, alpha, alpha_z, dTc_frac, delta_s,
                      t_fit=(0.05, 0.30), n_pts=7):
    dx, dy, dz = eval_d_fast(mesh, irrep, cx, cy, cz, alpha, alpha_z)
    d2 = dx * dx + dy * dy + dz * dz
    wn = mesh["wn"]
    Omega = np.sqrt(d2 / np.dot(wn, d2))
    avg_om2_ln = np.dot(wn, Omega * Omega * np.log(np.maximum(Omega, 1e-30)))
    avg_om4 = np.dot(wn, Omega**4)

    c_cot = 1.0 / np.tan(delta_s) if abs(delta_s - np.pi / 2.0) > 1e-8 else 0.0
    Gamma_N = (4.0 / np.pi) * dTc_frac
    Gamma_n = Gamma_N * (1.0 + c_cot**2)

    psi0 = kogan_gap_T(1e-4, avg_om2_ln, avg_om4)
    gam0 = float(solve_sctma_matsubara(psi0 * Omega, wn, np.array([1e-10]), Gamma_n, c_cot)[0])
    N0_frac = float(np.dot(wn, gam0 / np.sqrt(gam0**2 + (psi0 * Omega) ** 2)))

    ts = np.geomspace(t_fit[0], t_fit[1], n_pts)
    all_ts = np.concatenate([[0.015], ts])
    rhos = np.zeros((3, len(all_ts)))
    for k, t in enumerate(all_ts):
        psi = kogan_gap_T(t, avg_om2_ln, avg_om4)
        dmag = psi * Omega
        d2_k = dmag * dmag
        n_max = min(int(25.0 / t) + 15, 500)
        w_n = (2.0 * np.arange(n_max) + 1.0) * np.pi * t
        twn = solve_sctma_matsubara(dmag, wn, w_n, Gamma_n, c_cot)
        kern = d2_k[None, :] / ((twn[:, None] ** 2 + d2_k[None, :]) ** 1.5)
        w_cut = (2.0 * n_max) * np.pi * t
        sum_k = 2.0 * np.pi * t * np.sum(kern, axis=0) + d2_k / (2.0 * w_cut**2)
        rhos[0, k] = np.dot(mesh["wx"], sum_k)
        rhos[1, k] = np.dot(mesh["wy"], sum_k)
        rhos[2, k] = np.dot(mesh["wz"], sum_k)

    logt = np.log(ts)
    lt_c = logt - np.mean(logt)
    denom = np.dot(lt_c, lt_c)
    ns = []
    for ax in range(3):
        dl = 1.0 / np.sqrt(np.maximum(rhos[ax, 1:] / rhos[ax, 0], 1e-12)) - 1.0
        ns.append(float(np.dot(lt_c, np.log(dl)) / denom))
    return tuple(ns), gam0, N0_frac


def kappa_doppler(dmag, wn, v_curr2, vF_vec, H_tesla, h_hat, T_over_Tc,
                  mode="hayes_iso", dTc_frac=0.005, delta_s=2.0, a_doppler=0.72,
                  Nr=5, Npsi=5, Nw=8, series=True):
    """
    SCTMA + Doppler + Kubert-Hirschfeld vortex-cell thermal conductivity kappa/kappa_N.
      - mode='hayes_iso': Hayes 2026 Eq. (8)-(9) isotropic vortex lattice, anisotropy in v_F(k)
      - mode='aniso_gl':  Anisotropic London/GL vortex lattice (exact Hosoi 2026 calibration)
    """
    h_hat = np.asarray(h_hat, dtype=float)
    h_hat /= np.linalg.norm(h_hat)
    e1 = np.array([1.0, 0.0, 0.0]) if abs(h_hat[0]) < 0.9 else np.array([0.0, 1.0, 0.0])
    e1 = e1 - np.dot(e1, h_hat) * h_hat
    e1 /= np.linalg.norm(e1)
    e2 = np.cross(h_hat, e1)

    Delta_0 = float(np.max(dmag))
    if mode == "hayes_iso":
        v_iso = np.sqrt(np.dot(wn, np.sum(vF_vec**2, axis=1)) / 3.0)
        v_norm = vF_vec / v_iso
        Hc2_eff = (HC2_A * HC2_B * HC2_C) ** (1.0 / 3.0)
    else:
        v_rms = np.sqrt(
            np.array([np.dot(wn, vF_vec[:, i] ** 2) for i in range(3)])
        )
        v_norm = vF_vec / v_rms[None, :]
        Hc2_eff = 1.0 / np.sqrt(
            (h_hat[0] / HC2_A) ** 2 + (h_hat[1] / HC2_B) ** 2 + (h_hat[2] / HC2_C) ** 2
        )

    E_H = a_doppler * Delta_0 * np.sqrt(H_tesla / Hc2_eff) if H_tesla > 0 else 0.0
    c_cot = 1.0 / np.tan(delta_s) if abs(delta_s - np.pi / 2.0) > 1e-8 else 0.0
    Gamma_N = (4.0 / np.pi) * dTc_frac
    Gamma_n = Gamma_N * (1.0 + c_cot**2)

    xg, wg = np.polynomial.legendre.leggauss(Nw)
    x = 3.5 * (xg + 1.0)
    wx_quad = 3.5 * wg
    w_freq = 2.0 * T_over_Tc * x
    th_w = (8.0 * x**2 / np.cosh(x) ** 2) * wx_quad
    th_norm = 2.0 * np.pi**2 / 3.0
    d2 = dmag * dmag
    w_curr = wn * (v_curr2 / np.dot(wn, v_curr2))

    if H_tesla == 0.0:
        tw = w_freq + 1j * max(Gamma_N, 1e-6)
        for _ in range(70):
            z = tw[:, None] ** 2 - d2[None, :]
            sq = np.sqrt(z)
            sq = np.where(np.imag(sq) < 0, -sq, sq)
            g0 = (tw[:, None] / sq) @ wn
            tw_new = w_freq + 1j * Gamma_n * g0 / (c_cot**2 + g0**2)
            tw_new = np.real(tw_new) + 1j * np.maximum(np.imag(tw_new), 1e-12)
            if np.max(np.abs(tw_new - tw)) / (np.max(np.abs(tw)) + 1e-12) < 1e-6:
                tw = tw_new
                break
            tw = 0.5 * tw + 0.5 * tw_new
        z = tw[:, None] ** 2 - d2[None, :]
        sq = np.sqrt(z)
        sq = np.where(np.imag(sq) < 0, -sq, sq)
        K = (1.0 / (2.0 * np.maximum(np.imag(sq), 1e-14))) * (
            1.0 + (np.abs(tw[:, None]) ** 2 - d2[None, :]) / np.maximum(np.abs(z), 1e-18)
        )
        return float(np.sum(th_w * (K @ w_curr)) / (th_norm / Gamma_N))

    rho_min = min(0.5, np.sqrt(H_tesla / Hc2_eff))
    rg, wrg = np.polynomial.legendre.leggauss(Nr)
    rhos = 0.5 * (1.0 - rho_min) * rg + 0.5 * (1.0 + rho_min)
    w_rho = 0.5 * (1.0 - rho_min) * wrg * (2.0 * rhos)
    w_rho /= np.sum(w_rho)
    psis = np.linspace(0.0, np.pi, Npsi, endpoint=False) + 0.5 * np.pi / Npsi
    ve1, ve2 = v_norm @ e1, v_norm @ e2
    kap_loc = np.zeros((Nr, Npsi))

    for ip, psi in enumerate(psis):
        v_psi = ve1 * np.cos(psi) + ve2 * np.sin(psi)
        for ir, rho in enumerate(rhos):
            dw = (E_H / rho) * v_psi
            tw = w_freq + 1j * max(Gamma_N, 1e-6)
            for _ in range(60):
                ew = tw[:, None] - dw[None, :]
                z = ew**2 - d2[None, :]
                sq = np.sqrt(z)
                sq = np.where(np.imag(sq) < 0, -sq, sq)
                g0 = (ew / sq) @ wn
                tw_new = w_freq + 1j * Gamma_n * g0 / (c_cot**2 + g0**2)
                tw_new = np.real(tw_new) + 1j * np.maximum(np.imag(tw_new), 1e-12)
                if np.max(np.abs(tw_new - tw)) / (np.max(np.abs(tw)) + 1e-12) < 1e-5:
                    tw = tw_new
                    break
                tw = 0.5 * tw + 0.5 * tw_new
            ew = tw[:, None] - dw[None, :]
            z = ew**2 - d2[None, :]
            sq = np.sqrt(z)
            sq = np.where(np.imag(sq) < 0, -sq, sq)
            K = (1.0 / (2.0 * np.maximum(np.imag(sq), 1e-14))) * (
                1.0 + (np.abs(ew) ** 2 - d2[None, :]) / np.maximum(np.abs(z), 1e-18)
            )
            kap_loc[ir, ip] = np.sum(th_w * (K @ w_curr)) / (th_norm / Gamma_N)

    W2 = w_rho[:, None] * (np.ones(Npsi)[None, :] / Npsi)
    if series:
        return float(1.0 / np.sum(W2 / np.maximum(kap_loc, 1e-30)))
    return float(np.sum(W2 * kap_loc))


def main():
    t_start = time.time()
    print("=" * 78)
    print("PC-478 VERIFICATION SUITE: Bulk Superconducting Order Parameter of UTe2")
    print("=" * 78)

    # =========================================================================
    # PART 0: PUBLISHED BASELINES
    # =========================================================================
    print("\n--- PART 0: PUBLISHED BASELINES ---")

    # B1. Gross (1986) / Ishihara (2023) spherical-FS axial point-node penetration depth
    z_gl, wz_gl = np.polynomial.legendre.leggauss(400)
    sin2 = 1.0 - z_gl**2
    Om_sph = np.sqrt(1.5) * np.sqrt(sin2)
    w_sph = 0.5 * wz_gl
    om2ln_s = float(np.sum(w_sph * Om_sph**2 * np.log(np.maximum(Om_sph, 1e-30))))
    om4_s = float(np.sum(w_sph * Om_sph**4))
    ts_b1 = np.geomspace(0.02, 0.30, 30)
    dl_par, dl_perp = [], []
    for t in ts_b1:
        Y = yosida(kogan_gap_T(t, om2ln_s, om4_s) * Om_sph / t)
        r_par = 1.0 - np.sum(w_sph * z_gl**2 * Y) / np.sum(w_sph * z_gl**2)
        r_perp = 1.0 - np.sum(w_sph * 0.5 * sin2 * Y) / np.sum(w_sph * 0.5 * sin2)
        dl_par.append(1.0 / np.sqrt(r_par) - 1.0)
        dl_perp.append(1.0 / np.sqrt(r_perp) - 1.0)
    dl_par, dl_perp = np.array(dl_par), np.array(dl_perp)
    m_asy = ts_b1 <= 0.08
    m_exp = ts_b1 >= 0.05
    n_par_asy = float(np.polyfit(np.log(ts_b1[m_asy]), np.log(dl_par[m_asy]), 1)[0])
    n_perp_asy = float(np.polyfit(np.log(ts_b1[m_asy]), np.log(dl_perp[m_asy]), 1)[0])
    n_par_exp = float(np.polyfit(np.log(ts_b1[m_exp]), np.log(dl_par[m_exp]), 1)[0])
    n_perp_exp = float(np.polyfit(np.log(ts_b1[m_exp]), np.log(dl_perp[m_exp]), 1)[0])
    print(f"[B1] Spherical axial baseline [0.02,0.08] Tc: n_par={n_par_asy:.3f}, n_perp={n_perp_asy:.3f}")
    print(f"[B1] Spherical axial baseline [0.05,0.30] Tc: n_par={n_par_exp:.3f}, n_perp={n_perp_exp:.3f}")
    assert abs(n_par_asy - 2.0) < 0.02 and abs(n_perp_asy - 4.0) < 0.03

    # Build high-res meshes (Nxy=96, Nz=64) for penetration depth / NMR and medium meshes (Nxy=64, Nz=40) for Doppler
    mC_hi = build_fs_mesh("C", Nxy=96, Nz=64)
    mWHs_hi = build_fs_mesh("WH_sym", Nxy=96, Nz=64)
    mWH_hi = build_fs_mesh("WH", Nxy=96, Nz=64)
    mC_med = build_fs_mesh("C", Nxy=72, Nz=48)
    mWHs_med = build_fs_mesh("WH_sym", Nxy=72, Nz=48)
    mWH_med = build_fs_mesh("WH", Nxy=72, Nz=48)

    for tag, m in [("Model C (Christiansen 2025)", mC_hi),
                   ("Model WH_sym (D2h-sym WH)", mWHs_hi),
                   ("Model WH (Wang/Hayes orig)", mWH_hi)]:
        wn = m["wn"]
        vx2, vy2, vz2 = np.dot(wn, m["vx"] ** 2), np.dot(wn, m["vy"] ** 2), np.dot(wn, m["vz"] ** 2)
        lam = 1.0 / np.sqrt(np.array([vx2, vy2, vz2]))
        lam /= lam[1]
        df = [float(np.sum(wn[m["bands"] == b])) for b in m["b_uniq"]]
        print(f"[B2] {tag:28s}: M={len(wn):5d}, max|E|={m['max_E_err']:.2e} eV, "
              f"DOS fracs=({df[0]:.3f},{df[1]:.3f}), lam0(a:b:c)={lam[0]:.2f}:1.00:{lam[2]:.2f}")
        assert m["max_E_err"] < 1e-4

    # =========================================================================
    # PART 1: SYMMETRY AUDIT OF PUBLISHED 4-BAND UTe2 MODELS
    # =========================================================================
    print("\n--- PART 1: SYMMETRY AUDIT (H_U-Te = delta*rho_0 vs delta*(rho_0+rho_1)) ---")
    g_s = np.linspace(-np.pi, np.pi, 24, endpoint=False)
    KXs, KYs, KZs = np.meshgrid(g_s, g_s, 2.0 * g_s, indexing="ij")
    sym_errs = {}
    for mname in ("C", "WH", "WH_sym"):
        H0 = eval_H_vec(KXs, KYs, KZs, mname)
        Hmy = eval_H_vec(KXs, -KYs, KZs, mname)
        Hmz = eval_H_vec(KXs, KYs, -KZs, mname)
        Hi = eval_H_vec(-KXs, -KYs, -KZs, mname)
        E0 = np.linalg.eigvalsh(H0)
        Emy = np.linalg.eigvalsh(Hmy)
        Emz = np.linalg.eigvalsh(Hmz)
        Ei = np.linalg.eigvalsh(Hi)
        # Matrix commutator error on deterministic grid
        H_my_tr = np.einsum("ab,...bc,cd->...ad", OP_MY, H0, OP_MY.conj().T)
        H_mz_tr = np.einsum("ab,...bc,cd->...ad", OP_MZ, H0, OP_MZ.conj().T)
        e_mat_my = float(np.max(np.abs(H_my_tr - Hmy)))
        e_mat_mz = float(np.max(np.abs(H_mz_tr - Hmz)))
        e_eig_my = float(np.max(np.abs(E0 - Emy)))
        e_eig_mz = float(np.max(np.abs(E0 - Emz)))
        e_eig_i = float(np.max(np.abs(E0 - Ei)))
        # Also evaluate max |E(My/Mz) - E| specifically ON the Fermi surface!
        m_hi = {"C": mC_hi, "WH": mWH_hi, "WH_sym": mWHs_hi}[mname]
        pfs = m_hi["pts"]
        E_fs0 = np.linalg.eigvalsh(eval_H_vec(pfs[:, 0], pfs[:, 1], pfs[:, 2], mname))
        E_fsmz = np.linalg.eigvalsh(eval_H_vec(pfs[:, 0], pfs[:, 1], -pfs[:, 2], mname))
        idx_fs = np.arange(len(pfs))
        e_fs_mz = float(np.max(np.abs(E_fs0[idx_fs, m_hi["bands"]] - E_fsmz[idx_fs, m_hi["bands"]])))
        sym_errs[mname] = (max(e_mat_my, e_mat_mz), max(e_eig_my, e_eig_mz), e_fs_mz, e_eig_i)
        print(f"  {mname:6s}: max||M H M^dag - H||={sym_errs[mname][0]:.3e} eV, "
              f"BZ max|dE(My/Mz)|={sym_errs[mname][1]*1e3:.2f} meV, "
              f"FS max|dE(Mz)|={e_fs_mz*1e3:.2f} meV, max|dE(I)|={e_eig_i:.2e} eV")

    assert sym_errs["C"][0] < 1e-14 and sym_errs["C"][1] < 1e-13
    assert sym_errs["WH_sym"][0] < 1e-14 and sym_errs["WH_sym"][1] < 1e-13
    assert sym_errs["WH"][0] > 0.129 and sym_errs["WH"][1] > 0.020 and sym_errs["WH"][2] > 0.020

    # Spurious v_{F,z} at symmetry-imposed b-axis nodes (kx=0, kz=0 and kz=2pi) in Model WH vs WH_sym
    for mname in ("WH", "WH_sym"):
        for kz_val, ktag in [(0.0, "kz=0"), (2.0 * np.pi, "kz=2pi")]:
            ky_r = brentq(lambda y: np.linalg.eigvalsh(eval_H_vec(0.0, y, kz_val, mname))[3], 0.1, np.pi - 0.01)
            _, vec = np.linalg.eigh(eval_H_vec(0.0, ky_r, kz_val, mname))
            u = vec[:, 3]
            dHx, dHy, dHz = eval_dH_dk(0.0, ky_r, kz_val, mname)
            vf = [float(np.real(u.conj() @ dH @ u)) for dH in (dHx, dHy, dHz)]
            print(f"  {mname:6s} b-axis node ({ktag:6s}): ky={ky_r/np.pi:.5f}*pi, vF=({vf[0]:+.2e}, {vf[1]:+.4f}, {vf[2]:+.4e}) eV*A")
            if mname == "WH_sym":
                assert abs(vf[2]) < 1e-12
            else:
                assert abs(vf[2]) > 0.025

    # Compare artificial nc lowering in WH vs WH_sym for B2u (1,1,1) at az=0
    for alpha in (0.0, 1.0):
        ns_wh, _, _, _ = eval_lambda_chi(mWH_hi, "B2u", 1, 1, 1, alpha, 0.0)
        ns_whs, _, _, _ = eval_lambda_chi(mWHs_hi, "B2u", 1, 1, 1, alpha, 0.0)
        print(f"  B2u (1,1,1) alpha={alpha:.1f}, az=0.0: WH n=({ns_wh[0]:.2f},{ns_wh[1]:.2f},{ns_wh[2]:.2f}) vs "
              f"WH_sym n=({ns_whs[0]:.2f},{ns_whs[1]:.2f},{ns_whs[2]:.2f}) [spurious d(n_c)={ns_whs[2]-ns_wh[2]:+.2f}]")
        assert ns_whs[2] - ns_wh[2] > 1.0

    # =========================================================================
    # PART 2: EXACT Immm NODAL-VELOCITY THEOREM, ORBITAL rho_2, ACCIDENTAL LINE NODES,
    #         LIFSHITZ TRANSITION AT alpha_z^crit, & SINGLE-COMPONENT 3-AXIS T^2
    # =========================================================================
    print("\n--- PART 2: Immm NODAL THEOREM, LIFSHITZ TRANSITION & SINGLE-COMPONENT 3-AXIS T^2 ---")

    # 2a. BCO non-mirror velocity at kx=pi, kz=0 and C2y/C2x protection at (pi, ky*, pi) / (kx*, pi, pi)
    ky_pi = brentq(lambda y: np.linalg.eigvalsh(eval_H_vec(np.pi, y, 0.0, "C"))[1], 0.1, np.pi - 0.01)
    _, vec_p0 = np.linalg.eigh(eval_H_vec(np.pi, ky_pi, 0.0, "C"))
    dHx, dHy, dHz = eval_dH_dk(np.pi, ky_pi, 0.0, "C")
    vf_p0 = [float(np.real(vec_p0[:, 1].conj() @ dH @ vec_p0[:, 1])) for dH in (dHx, dHy, dHz)]
    _, vec_pp = np.linalg.eigh(eval_H_vec(np.pi, ky_pi, np.pi, "C"))
    dHx, dHy, dHz = eval_dH_dk(np.pi, ky_pi, np.pi, "C")
    vf_pp = [float(np.real(vec_pp[:, 1].conj() @ dH @ vec_pp[:, 1])) for dH in (dHx, dHy, dHz)]
    print(f"  [2a] Model C at (pi, {ky_pi/np.pi:.4f}pi, 0) : vF=({vf_p0[0]:+.4f}, {vf_p0[1]:+.4f}, {vf_p0[2]:+.2e}) [vx!=0 by BCO!]")
    print(f"  [2a] Model C at (pi, {ky_pi/np.pi:.4f}pi, pi): vF=({vf_pp[0]:+.2e}, {vf_pp[1]:+.4f}, {vf_pp[2]:+.2e}) [vx=vz=0 by C2y!]")
    assert abs(vf_p0[0]) > 0.08 and abs(vf_p0[2]) < 1e-12
    assert abs(vf_pp[0]) < 1e-12 and abs(vf_pp[2]) < 1e-12

    # 2b. Christiansen Table III orbital-sublattice rho_2 terms vanish identically on kz=0, 2pi
    O_Z_U_rho2 = np.block([[R2, Z2], [Z2, Z2]])
    O_Z_Te_rho2 = np.block([[Z2, Z2], [Z2, R2]])
    O_Z_UTe = np.block([[Z2, R0 - R1], [R0 - R1, Z2]])
    pts_c, vs_c = mC_hi["pts"], mC_hi["vs"]
    mask_mz = np.abs(np.sin(pts_c[:, 2] / 2.0)) < 1e-10
    p_u2 = np.real(np.einsum("mi,ij,mj->m", vs_c.conj(), O_Z_U_rho2, vs_c))
    p_te2 = np.cos(pts_c[:, 0] / 2) * np.sin(pts_c[:, 1] / 2) * np.sin(pts_c[:, 2] / 2) * np.real(
        np.einsum("mi,ij,mj->m", vs_c.conj(), O_Z_Te_rho2, vs_c)
    )
    p_ute = np.cos(pts_c[:, 0] / 2) * np.sin(pts_c[:, 1] / 2) * np.cos(pts_c[:, 2] / 2) * np.real(
        np.einsum("mi,ij,mj->m", vs_c.conj(), O_Z_UTe, vs_c)
    )
    max_mz_proj = max(np.max(np.abs(p_u2[mask_mz])), np.max(np.abs(p_te2[mask_mz])), np.max(np.abs(p_ute[mask_mz])))
    print(f"  [2b] Max |<u_n| O_Z^(sublattice) |u_n>| on M_z planes (kz=0,2pi): {max_mz_proj:.3e} (exact 0)")
    assert max_mz_proj < 1e-14

    # 2c. Accidental vertical line nodes when c_W = 0, az = 0, alpha in {0, 1}
    ns_ln0, _, _, _ = eval_lambda_chi(mC_hi, "B2u", 1.0, 0.0, 1.0, alpha=0.0, alpha_z=0.0)
    ns_ln1, _, _, _ = eval_lambda_chi(mC_hi, "B2u", 1.0, 0.0, 1.0, alpha=1.0, alpha_z=0.0)
    print(f"  [2c] Accidental vertical line nodes (B2u, c_y=0, az=0): a=0 -> n={tuple(round(x,2) for x in ns_ln0)}, a=1 -> n={tuple(round(x,2) for x in ns_ln1)}")
    assert ns_ln0[0] < 1.25 and ns_ln1[1] < 1.35

    # 2d. Exact analytical Nodal Lifshitz threshold alpha_z^crit and off-plane node v_{F,z} != 0
    for mname in ("C", "WH_sym"):
        for irrep in ("B2u", "B3u"):
            grid = np.linspace(0.01, np.pi - 0.01, 400)
            if irrep == "B2u":
                E2pi = np.linalg.eigvalsh(eval_H_vec(0.0, grid, 2.0 * np.pi, mname))
                b_idx = next(b for b in range(4) if E2pi[:, b].min() < 0 < E2pi[:, b].max())
                k_2pi = brentq(lambda y: np.linalg.eigvalsh(eval_H_vec(0.0, y, 2.0 * np.pi, mname))[b_idx], 0.01, np.pi - 0.01)
            else:
                E2pi = np.linalg.eigvalsh(eval_H_vec(grid, 0.0, 2.0 * np.pi, mname))
                b_idx = next(b for b in range(4) if E2pi[:, b].min() < 0 < E2pi[:, b].max())
                k_2pi = brentq(lambda x: np.linalg.eigvalsh(eval_H_vec(x, 0.0, 2.0 * np.pi, mname))[b_idx], 0.01, np.pi - 0.01)
            az_crit = float(np.cos(0.5 * k_2pi) / (2.0 + np.cos(0.5 * k_2pi)))

            # Off-plane node at az = 0.70
            az_test = 0.70
            def f_kz(kz):
                if irrep == "B2u":
                    kp = brentq(lambda y: np.linalg.eigvalsh(eval_H_vec(0.0, y, kz, mname))[b_idx], 0.01, np.pi - 0.01)
                else:
                    kp = brentq(lambda x: np.linalg.eigvalsh(eval_H_vec(x, 0.0, kz, mname))[b_idx], 0.01, np.pi - 0.01)
                return 2.0 * az_test * np.cos(0.5 * kz) + (1.0 - az_test) * np.cos(0.5 * kp)
            kz_s = brentq(f_kz, 0.01, 2.0 * np.pi - 1e-6)
            if irrep == "B2u":
                kp_s = brentq(lambda y: np.linalg.eigvalsh(eval_H_vec(0.0, y, kz_s, mname))[b_idx], 0.01, np.pi - 0.01)
                kvec = (0.0, kp_s, kz_s)
            else:
                kp_s = brentq(lambda x: np.linalg.eigvalsh(eval_H_vec(x, 0.0, kz_s, mname))[b_idx], 0.01, np.pi - 0.01)
                kvec = (kp_s, 0.0, kz_s)
            _, vec_s = np.linalg.eigh(eval_H_vec(*kvec, mname))
            u_s = vec_s[:, b_idx]
            dHx, dHy, dHz = eval_dH_dk(*kvec, mname)
            vz_s = float(np.real(u_s.conj() @ dHz @ u_s))
            print(f"  [2d] Lifshitz {mname:6s} {irrep}: k_perp(2pi)={k_2pi/np.pi:.5f}pi -> az_crit={az_crit:.4f}; "
                  f"at az=0.70: kz*={kz_s/np.pi:.4f}pi, vFz={vz_s:+.4f} eV*A")
            assert 0.20 < az_crit < 0.35 and abs(vz_s) > 0.25

    # 2e. Explicit single-component TRS-preserving realizations of 3-axis n ~ 2.1 (refuting Ishihara 2023)
    print("  [2e] Single-component TRS-preserving 3-axis T^2 realizations (alpha_z > alpha_z^crit, small alpha):")
    single_comp_cases = [
        ("Model C      B2u (az=0.95, a=0.00)", mC_hi,   "B2u", -0.45, -0.71, -0.63, 0.00, 0.95, 1.66),
        ("Model WH_sym B2u (az=0.67, a=0.10)", mWHs_hi, "B2u",  0.71,  0.78, -0.74, 0.10, 0.67, 1.42),
        ("Model C      B3u (az=0.64, a=0.10)", mC_hi,   "B3u",  0.81, -0.78, -0.72, 0.10, 0.64, 1.67),
        ("Model WH_sym B3u (az=0.53, a=0.22)", mWHs_hi, "B3u", -0.33, -0.50,  0.24, 0.22, 0.53, 0.99),
    ]
    for lbl, mesh, ir, cx, cy, cz, a, az, rb in single_comp_cases:
        ns, dls, chi, _ = eval_lambda_chi(mesh, ir, cx, cy, cz, a, az, rb)
        print(f"       {lbl}: n=({ns[0]:.2f},{ns[1]:.2f},{ns[2]:.2f}), dl@0.3Tc=({dls[0]:.3f},{dls[1]:.3f},{dls[2]:.3f}), chi=({chi[0]:.2f},{chi[1]:.2f},{chi[2]:.2f})")
        assert max(ns) < 2.28 and min(ns) > 1.95 and min(chi) > 0.15

    # Compare standard az=0 (Hayes Table I) where nc >= 4.4 in D2h-symmetric models
    ns_c_a0, _, _, _ = eval_lambda_chi(mC_hi, "B2u", 1, 1, 1, 0.0, 0.0)
    ns_c_a1, _, _, _ = eval_lambda_chi(mC_hi, "B2u", 1, 1, 1, 1.0, 0.0)
    ns_w_a0, _, _, _ = eval_lambda_chi(mWHs_hi, "B2u", 1, 1, 1, 0.0, 0.0)
    ns_w_a1, _, _, _ = eval_lambda_chi(mWHs_hi, "B2u", 1, 1, 1, 1.0, 0.0)
    print(f"  [2f] Standard az=0 (1,1,1) B2u: C(a=0)->{tuple(round(x,2) for x in ns_c_a0)}, C(a=1)->{tuple(round(x,2) for x in ns_c_a1)}; "
          f"WH_sym(a=0)->{tuple(round(x,2) for x in ns_w_a0)}, WH_sym(a=1)->{tuple(round(x,2) for x in ns_w_a1)}")
    assert ns_c_a0[2] > 5.5 and ns_c_a1[2] > 5.0 and ns_w_a0[2] > 5.0 and ns_w_a1[2] > 5.0

    # =========================================================================
    # PART 3: INTERNAL MUTUAL EXCLUSION IN B2u (ISHIHARA vs HAYES) & SCTMA CLOSURE
    # =========================================================================
    print("\n--- PART 3: B2u INTERNAL MUTUAL EXCLUSION (ISHIHARA vs HAYES) & SCTMA CLOSURE ---")

    # 3a. Hayes Eq. (8)-(9) Doppler oscillation sign at a=1.0 (Hayes) vs a=0.0 (Ishihara) + B3u baseline
    for mname, mesh_d, mesh_l in [("WH", mWH_med, mWH_hi), ("WH_sym", mWHs_med, mWHs_hi), ("C", mC_med, mC_hi)]:
        wn = mesh_d["wn"]
        vF = np.stack([mesh_d["vx"], mesh_d["vy"], mesh_d["vz"]], axis=-1)
        print(f"  [3a] Model {mname:6s} (Hayes Eq.8-9, T=40 mK, H=100 mT):")
        for ir, a, az in [("B2u", 1.0, 0.0), ("B2u", 0.0, 0.0), ("B2u", 1.0, 0.7), ("B2u", 0.0, 0.7), ("B3u", 1.0, 0.0)]:
            dx, dy, dz = eval_d_fast(mesh_d, ir, 1, 1, 1, a, az)
            d2 = dx * dx + dy * dy + dz * dz
            Om = np.sqrt(d2 / np.dot(wn, d2))
            dmag = kogan_gap_T(0.019, np.dot(wn, Om * Om * np.log(np.maximum(Om, 1e-30))), np.dot(wn, Om**4)) * Om
            kb = kappa_doppler(dmag, wn, mesh_d["vx"] ** 2, vF, 0.100, [0, 1, 0], 0.019, mode="hayes_iso", Nr=4, Npsi=4, Nw=6)
            kc = kappa_doppler(dmag, wn, mesh_d["vx"] ** 2, vF, 0.100, [0, 0, 1], 0.019, mode="hayes_iso", Nr=4, Npsi=4, Nw=6)
            osc = (kc - kb) / (0.5 * (kc + kb) + 1e-30)
            ns, _, _, _ = eval_lambda_chi(mesh_l, ir, 1, 1, 1, a, az)
            print(f"       {ir} a={a:.1f}, az={az:.1f}: kb={kb:.2e}, kc={kc:.2e}, Osc={osc:+.3f} | clean n=({ns[0]:.2f},{ns[1]:.2f},{ns[2]:.2f})")
            if ir == "B2u" and a == 1.0:
                assert osc > 0.3 and ns[0] > 4.2
            if ir == "B2u" and a == 0.0:
                assert osc < -1.0 and ns[0] < 2.40

    # 3a-ii. Directly verify Hayes Osc < 0 on the EXACT [2e] Ishihara-matching B2u states!
    print("  [3a-ii] Hayes Osc directly at the [2e] Ishihara-matching single-component B2u states:")
    for lbl, mesh_d, cx, cy, cz, a, az, rb in [
        ("Model C      B2u (az=0.95, a=0.00)", mC_med,   -0.45, -0.71, -0.63, 0.00, 0.95, 1.66),
        ("Model WH_sym B2u (az=0.67, a=0.10)", mWHs_med,  0.71,  0.78, -0.74, 0.10, 0.67, 1.42),
    ]:
        wn = mesh_d["wn"]
        vF = np.stack([mesh_d["vx"], mesh_d["vy"], mesh_d["vz"]], axis=-1)
        dx, dy, dz = eval_d_fast(mesh_d, "B2u", cx, cy, cz, a, az, rb)
        d2 = dx * dx + dy * dy + dz * dz
        Om = np.sqrt(d2 / np.dot(wn, d2))
        dmag = kogan_gap_T(0.019, np.dot(wn, Om * Om * np.log(np.maximum(Om, 1e-30))), np.dot(wn, Om**4)) * Om
        kb = kappa_doppler(dmag, wn, mesh_d["vx"] ** 2, vF, 0.100, [0, 1, 0], 0.019, mode="hayes_iso", Nr=4, Npsi=4, Nw=6)
        kc = kappa_doppler(dmag, wn, mesh_d["vx"] ** 2, vF, 0.100, [0, 0, 1], 0.019, mode="hayes_iso", Nr=4, Npsi=4, Nw=6)
        osc = (kc - kb) / (0.5 * (kc + kb) + 1e-30)
        print(f"          {lbl}: kb={kb:.2e}, kc={kc:.2e}, Osc={osc:+.3f} (WRONG SIGN for Hayes 2026!)")
        assert osc < -1.0

    # 3b. SCTMA impurity closure on B2u (a=1.0, az=0.0) in Model C (and WH_sym residual DOS)
    print("  [3b] SCTMA impurity effect on B2u (a=1.0, az=0.0) [Model C]:")
    mC_imp = build_fs_mesh("C", Nxy=48, Nz=32)
    for dTc, ds, tag in [(0.005, 2.0, "MSF 0.5% dTc, ds=2.0"),
                         (0.005, np.pi / 2.0, "MSF 0.5% dTc, unitary"),
                         (0.05, np.pi / 2.0, "5% dTc, unitary"),
                         (0.20, np.pi / 2.0, "CVT 20% dTc, unitary")]:
        ns_i, gam0, N0f = eval_lambda_sctma(mC_imp, "B2u", 1, 1, 1, 1.0, 0.0, dTc, ds)
        print(f"       {tag:22s}: n=({ns_i[0]:.2f},{ns_i[1]:.2f},{ns_i[2]:.2f}), gamma0/Tc={gam0:.4f}, N(0)/N_0={N0f:.4f}")
        if dTc == 0.005 and ds == 2.0:
            assert ns_i[0] > 4.5 and ns_i[2] > 4.5 and N0f < 1e-4
        if dTc == 0.005 and abs(ds - np.pi / 2.0) < 1e-6:
            assert ns_i[0] > 2.7 and N0f > 0.06
        if dTc == 0.05:
            assert N0f > 0.19

    # =========================================================================
    # PART 4: ANISOTROPIC LONDON-DOPPLER SCALING IDENTITY & HOSOI vs HAYES
    # =========================================================================
    print("\n--- PART 4: EXACT LONDON-DOPPLER SCALING & HOSOI (JULY 2026) vs HAYES (NOV 2026) ---")
    h_star_ratio = 0.015  # Hosoi et al. (2603.11278) experimental kink H_a* / H_c2^a = 0.015
    Ha_star_mT = h_star_ratio * HC2_A * 1e3
    Hc_star_mT = h_star_ratio * HC2_C * 1e3
    EH_over_Dmin_100 = np.sqrt((0.100 / HC2_C) / h_star_ratio)
    gapped_area_frac = 1.0 - EH_over_Dmin_100**2
    # Weak-coupling BCS Delta_0 = 1.764 Tc (Tc = 2.1 K -> 3.70 K); strong coupling 2.0 Tc -> 4.20 K
    Dmin_over_T_40mK_wc = 0.10 * 1.764 * 2.1 / 0.040
    Deff_R_over_T = (1.0 - EH_over_Dmin_100) * Dmin_over_T_40mK_wc
    print(f"  [4a] Exact threshold scaling: H_a*={Ha_star_mT:.1f} mT -> H_c*=(Hc2^c/Hc2^a)*H_a*={Hc_star_mT:.1f} mT")
    print(f"  [4a] At Hayes H=100 mT || c, T=40 mK: H/H_c*={100.0/Hc_star_mT:.3f}, E_H^(b)/D_min={EH_over_Dmin_100:.3f}, "
          f"gapped cell area={100*gapped_area_frac:.1f}%, Delta_eff(R)/T={Deff_R_over_T:.2f}")
    assert abs(Hc_star_mT - 247.5) < 0.2 and abs(EH_over_Dmin_100 - 0.6356) < 0.002 and gapped_area_frac > 0.59

    # Calibrated SCTMA series-resistor suppression of kappa_a(100 mT, 40 mK) by Delta_min/Delta_0 = 0.10
    for mname, mesh in [("C", mC_med), ("WH_sym", mWHs_med)]:
        wn = mesh["wn"]
        vF = np.stack([mesh["vx"], mesh["vy"], mesh["vz"]], axis=-1)
        mask_b = (np.abs(mesh["pts"][:, 0]) < 0.2) & (np.abs(np.sin(mesh["pts"][:, 2] / 2.0)) < 0.2)
        vy_node = float(np.max(np.abs(mesh["vy"][mask_b])))
        vy_rms = float(np.sqrt(np.dot(wn, mesh["vy"] ** 2)))
        dx, dy, dz = eval_d_fast(mesh, "B2u", 1, 1, 1, 1.0, 0.0)
        d2 = dx * dx + dy * dy + dz * dz
        Om = np.sqrt(d2 / np.dot(wn, d2))
        d_b2u = kogan_gap_T(0.019, np.dot(wn, Om * Om * np.log(np.maximum(Om, 1e-30))), np.dot(wn, Om**4)) * Om
        D0 = float(np.max(d_b2u))
        d_pseudo = np.sqrt(d_b2u**2 + (0.10 * D0) ** 2)
        a_cal = 0.10 / (np.sqrt(h_star_ratio) * (vy_node / vy_rms))
        kc_true = kappa_doppler(d_b2u, wn, mesh["vx"] ** 2, vF, 0.100, [0, 0, 1], 0.019, mode="aniso_gl", a_doppler=a_cal, Nr=5, Npsi=5, Nw=8)
        kc_pseu = kappa_doppler(d_pseudo, wn, mesh["vx"] ** 2, vF, 0.100, [0, 0, 1], 0.019, mode="aniso_gl", a_doppler=a_cal, Nr=5, Npsi=5, Nw=8)
        supp = kc_true / kc_pseu
        # Also check penetration depth exponents of b-axis pseudo-nodal Au
        ns_au_p, _, _, _ = eval_lambda_chi(mC_hi if mname == "C" else mWHs_hi, "Au", 1.0, 0.1, 1.0, 0.5, 0.0)
        print(f"  [4b] Calibrated {mname:6s} (a_cal={a_cal:.4f}): kc_true={kc_true:.2e}, kc_pseudo={kc_pseu:.2e} "
              f"(suppression={supp:.0f}x) | pseudo-b Au n=({ns_au_p[0]:.2f},{ns_au_p[1]:.2f},{ns_au_p[2]:.2f})")
        assert supp > 100.0 and ns_au_p[0] > 2.5 and ns_au_p[2] > 4.0

    # =========================================================================
    # PART 5: 3-AXIS NMR W-TERM & LEGGETT BOUNDS, ULTRASOUND GL SHEAR BOUNDS,
    #         AND JOSEPHSON INTERFACE LITTLE-GROUP AUDIT
    # =========================================================================
    print("\n--- PART 5: NMR f-WAVE / LEGGETT BOUNDS, ULTRASOUND GL BOUNDS & JOSEPHSON AUDIT ---")

    # 5a. NMR <W^2> vs <sin^2 kx> and required f-wave amplitude cy/cz in B2u
    for mname, mesh in [("C", mC_hi), ("WH_sym", mWHs_hi)]:
        wn = mesh["wn"]
        w2 = float(np.dot(wn, mesh["W"] ** 2))
        x2 = float(np.dot(wn, mesh["fx2"] ** 2))
        # Find exact cy (with cx=cz=1, a=1, az=0) for bare f_b = 0.020 and f_b = 0.100
        def fb_of_cy(cy, a=1.0, az=0.0):
            dx, dy, dz = eval_d_fast(mesh, "B2u", 1.0, cy, 1.0, a, az)
            return float(np.dot(wn, dy * dy / np.maximum(dx * dx + dy * dy + dz * dz, 1e-30)))
        cy_02 = brentq(lambda c: fb_of_cy(c) - 0.020, 0.01, 5.0)
        cy_10 = brentq(lambda c: fb_of_cy(c) - 0.100, 0.01, 5.0)
        print(f"  [5a] {mname:6s}: <W^2>={w2:.4f} vs <sin^2 kx>={x2:.4f} (ratio {x2/w2:.2f}x); "
              f"B2u(a=1,az=0,cx=cz=1): f_b=0.020 -> cy={cy_02:.3f}, f_b=0.100 -> cy={cy_10:.3f}")
        assert x2 / w2 > 7.0 and cy_02 > 0.25 and cy_10 > 0.90

    # Leggett Fermi-liquid Wilson-ratio check (Matsumura 2023: R_a = 27.3, dchi_a/chi_Na = 0.13)
    R_a = 27.3
    dchi_a_exp = 0.13
    fa_min_leggett = dchi_a_exp / (R_a - dchi_a_exp * (R_a - 1.0))
    dchi_a_if_fa035 = (R_a * 0.35) / (1.0 + (R_a - 1.0) * 0.35)
    print(f"  [5b] Leggett FL renormalization (R_a={R_a}): dchi_a/chi_Na=0.13 -> bare f_a>={fa_min_leggett:.4f}; "
          f"if bare f_a=0.35 & no Van Vleck, dchi_a/chi_Na={dchi_a_if_fa035:.3f} (requires >=80% interband/VV background)")
    assert abs(fa_min_leggett - 0.00544) < 1e-4 and dchi_a_if_fa035 > 0.90

    # 5c. Theuss (2024) Ultrasound GL shear-to-compressional coupling bounds
    c33 = 89.5e9
    dc33 = 4.4e-5 * c33
    print("  [5c] Ultrasound GL shear bounds |g_sh/g_3|*sqrt(b/b_sh) (Theuss 2024: dc33/c33=-44 ppm; shear <0.19 / 0.41 ppm):")
    for lbl, c_sh in [("c44 (Au+B3u, B1u+B2u)", 27.5e9),
                      ("c55 (Au+B2u, B1u+B3u)", 51.5e9),
                      ("c66 (Au+B1u, B2u+B3u)", 29.0e9)]:
        b_mean = float(np.sqrt(0.19e-6 * c_sh / dc33))
        b_max = float(np.sqrt(0.41e-6 * c_sh / dc33))
        print(f"       {lbl:24s}: < {b_mean:.4f} (0.19 ppm mean) / < {b_max:.4f} (0.41 ppm max)")
        assert b_mean < 0.051 and b_max < 0.075

    # 5d. Exact interface little-group Josephson selection-rule audit (Li PNAS 2025 vs Gu Science 2025)
    # Characters of odd-parity irreps under D2h generators: (Mx, My, Mz, C2z=Mx*My)
    chars = {
        "Au":  {"Mx": -1, "My": -1, "Mz": -1, "C2z": +1},
        "B1u": {"Mx": +1, "My": +1, "Mz": -1, "C2z": +1},
        "B2u": {"Mx": +1, "My": -1, "Mz": +1, "C2z": -1},
        "B3u": {"Mx": -1, "My": +1, "Mz": +1, "C2z": -1},
    }
    # First-order s-wave Josephson coupling allowed iff irrep reduces to trivial (+1) under ALL preserved interface ops:
    # (001): preserves C2v = {Mx, My, C2z}; (1-10): preserves Cs = {Mz}; (0-11): preserves Cs = {Mx}
    allowed_001 = [ir for ir, c in chars.items() if c["Mx"] == 1 and c["My"] == 1 and c["C2z"] == 1]
    allowed_1m10 = [ir for ir, c in chars.items() if c["Mz"] == 1]
    allowed_0m11 = [ir for ir, c in chars.items() if c["Mx"] == 1]
    print(f"  [5d] First-order s-wave Josephson selection rules: (001)={allowed_001}, (1-10)={allowed_1m10}, (0-11)={allowed_0m11}")
    # Jointly satisfying Li 2025 [(001) != 0, (1-10) = 0] AND Gu 2025 [(0-11) = 0]:
    joint_josephson = [ir for ir in chars if (ir in allowed_001) and (ir not in allowed_1m10) and (ir not in allowed_0m11)]
    print(f"  [5d] Irreps jointly satisfying Li (001!=0, 1-10=0) & Gu (0-11=0): {joint_josephson} (EMPTY SET!)")
    assert allowed_001 == ["B1u"] and allowed_1m10 == ["B2u", "B3u"] and allowed_0m11 == ["B1u", "B2u"]
    assert joint_josephson == []

    print("\n" + "=" * 78)
    print(f"ALL VERIFICATIONS PASSED in {time.time() - t_start:.1f}s.")
    print("=" * 78)


if __name__ == "__main__":
    main()
