#!/usr/bin/env python3
"""
Verification script for Physics Commons PC-000478 (Revision 2):
"Bulk superconducting order parameter of UTe2 at ambient pressure"

Dependencies: Python 3 stdlib, numpy, scipy ONLY. No network access.
Runtime target: < 240 seconds.

Structure:
  Part 0: Published Baselines (Gross 1986 / Ishihara 2023 spherical FS; 4-band BCO FS & lambda_0)
  Part 1: Symmetry Audit of Published 4-Band UTe2 Models (delta*rho_0 vs delta*(rho_0+rho_1))
  Part 2: Exact Asymptotic Immm Nodal-Velocity Theorem, Two-Sided Nodal Lifshitz Thresholds,
          Reviewer Counterexample 1 (alpha_z = 0 Finite-T Crossover), & Experimental Discriminators
          (T_max Fitting-Range Test & Same-Crystal MSF #A1 / Totsuka 2026 Specific-Heat Bound)
  Part 3: Exact Multiband BdG Kubo Dissection of Akuzawa et al. (arXiv:2509.18441)
          (Orbital vs. Bloch-Band Decomposition, k_z-Region Attribution, rho_2 Interband Pairing,
          & Realistic 4-Band Interband Bounds at Delta_0 = 0.35 meV)
  Part 4: Full 7D Joint Ishihara (#A1 MSF) + Hayes (S3 Te-flux) + Specific-Heat Feasibility Map
          for Single-Component B2u (CE2, Regimes A & B, Pareto Bounds) & Exact Clean-to-Dirty
          Abrikosov-Gor'kov + Self-Consistent T-Matrix (SCTMA) MSF-to-CVT Disorder Bridge
          (Equal-Band B2u, Regime A B2u, Off-Plane Nodal B2u, & Pseudo-Nodal Au)
  Part 5: Zero-Free-Parameter Anisotropic London-Doppler Scaling Identity (Hosoi vs. Hayes 2026)
  Part 6: 3-Axis NMR f-Wave W-Term & Leggett Bounds, Ultrasound GL Shear Bounds, & Josephson Audit
"""

import time
import numpy as np
from scipy.integrate import quad
from scipy.interpolate import CubicSpline
from scipy.optimize import brentq
from scipy.special import digamma

# =============================================================================
# 0. PUBLISHED PHYSICAL CONSTANTS & HAMILTONIANS
# =============================================================================
A_LAT = 4.1611
B_LAT = 6.1222
C_LAT = 13.955

# Upper critical fields of clean Tc = 2.1 K MSF UTe2 (Tesla) [Hosoi Nat. Commun. 2026 (2603.11278)]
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


def _build_splines():
    u_grid = np.concatenate([
        np.linspace(0.0, 2.0, 160, endpoint=False),
        np.linspace(2.0, 15.0, 320, endpoint=False),
        np.linspace(15.0, 60.0, 240),
    ])
    y_vals = np.empty_like(u_grid)
    c_vals = np.empty_like(u_grid)
    for i, u in enumerate(u_grid):
        if u == 0.0:
            y_vals[i] = 1.0
            c_vals[i] = 1.0
        else:
            hu = 0.5 * u
            yv, _ = quad(
                lambda t: hu * np.cosh(t) / (np.cosh(hu * np.cosh(t)) ** 2),
                0.0,
                np.arccosh(min(300.0 / hu, 1e6)),
                epsabs=1e-13,
                epsrel=1e-12,
            )
            y_vals[i] = yv
            cv, _ = quad(
                lambda x: (x * x + u * u) / (4.0 * np.cosh(0.5 * np.sqrt(x * x + u * u)) ** 2),
                0.0,
                60.0,
                epsabs=1e-13,
                epsrel=1e-11,
            )
            c_vals[i] = (6.0 / np.pi**2) * cv
    return CubicSpline(u_grid, y_vals), CubicSpline(u_grid, c_vals)


YOSIDA_SPLINE, CV_SPLINE = _build_splines()


def yosida(u):
    u = np.asarray(u, dtype=float)
    out = np.zeros_like(u)
    m = u < 60.0
    out[m] = np.clip(YOSIDA_SPLINE(u[m]), 0.0, 1.0)
    return out


def cv_kernel(u):
    u = np.asarray(u, dtype=float)
    out = np.zeros_like(u)
    m = u < 58.0
    out[m] = np.clip(CV_SPLINE(u[m]), 0.0, 1.0)
    return out


def kogan_gap_T(t, omega_sq_ln_omega, omega_4):
    """Weak-coupling anisotropic gap Psi(t)/T_c [Kogan 2021; Ishihara Nat. Commun. 2023 Eq. S27]."""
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
      - 'WH_sym': D2h-symmetrized WH with H_{U-Te} = (delta/2)*(rho_0+rho_1)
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
    """Exact 3D Fermi surface quadrature mesh in primitive BCO BZ [-pi, pi)^2 x [-2pi, 2pi)."""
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


def eval_lambda_thermo(mesh, irrep, cx, cy, cz, alpha=0.5, alpha_z=0.0, r_band=1.0,
                       eta_sc=1.0, t_fit=(0.05, 0.30), n_pts=16):
    """Evaluate intraband penetration depth exponents, dl(t_hi)/lam(0), bare NMR chi, C_el(0.1Tc)/(gamma*T), dC_wc/(gamma*Tc)."""
    dx, dy, dz = eval_d_fast(mesh, irrep, cx, cy, cz, alpha, alpha_z, r_band)
    d2 = dx * dx + dy * dy + dz * dz
    wn = mesh["wn"]
    norm2 = float(np.dot(wn, d2))
    Omega = np.sqrt(d2 / norm2)
    avg_om2_ln = float(np.dot(wn, Omega * Omega * np.log(np.maximum(Omega, 1e-30))))
    avg_om4 = float(np.dot(wn, Omega**4))
    dC_wc = 1.42613 / avg_om4

    safe_d2 = np.maximum(d2, 1e-30)
    chi = (
        float(np.dot(wn, dx * dx / safe_d2)),
        float(np.dot(wn, dy * dy / safe_d2)),
        float(np.dot(wn, dz * dz / safe_d2)),
    )

    ts = np.geomspace(t_fit[0], t_fit[1], n_pts)
    psis = np.array([eta_sc * kogan_gap_T(t, avg_om2_ln, avg_om4) / t for t in ts])
    Y = yosida(psis[:, None] * Omega[None, :])
    dla = 1.0 / np.sqrt(np.maximum(1.0 - (Y @ mesh["wx"]), 1e-12)) - 1.0
    dlb = 1.0 / np.sqrt(np.maximum(1.0 - (Y @ mesh["wy"]), 1e-12)) - 1.0
    dlc = 1.0 / np.sqrt(np.maximum(1.0 - (Y @ mesh["wz"]), 1e-12)) - 1.0

    logt = np.log(ts)
    lt_c = logt - np.mean(logt)
    denom = float(np.dot(lt_c, lt_c))
    ns = tuple(float(np.dot(lt_c, np.log(np.maximum(arr, 1e-30))) / denom) for arr in (dla, dlb, dlc))
    dls = (float(dla[-1]), float(dlb[-1]), float(dlc[-1]))

    psi01 = eta_sc * kogan_gap_T(0.10, avg_om2_ln, avg_om4) / 0.10
    cv01 = float(np.dot(wn, cv_kernel(psi01 * Omega)))
    return ns, dls, chi, cv01, dC_wc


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


def ag_gammaN_from_Tc_ratio(tc_ratio):
    """Exact Abrikosov-Gor'kov normal-state scattering rate Gamma_N / T_c0 for odd-parity Tc / Tc0."""
    if tc_ratio >= 1.0 - 1e-12:
        return 0.0
    target = -np.log(tc_ratio)
    rho = brentq(lambda r: digamma(0.5 + r) - digamma(0.5) - target, 0.0, 50.0)
    return float(2.0 * np.pi * tc_ratio * rho)


def compress_omega(Omega, wn, wx, wy, wz, n_bins=320):
    """Exact 1D histogram binning of (wn, wx, wy, wz) over Omega (power-spaced near nodes)."""
    om_max = float(np.max(Omega)) * (1.0 + 1e-12)
    u = np.linspace(0.0, 1.0, n_bins + 1)
    edges = om_max * (u ** 2.5)
    idx = np.clip(np.searchsorted(edges, Omega, side="right") - 1, 0, n_bins - 1)
    wn_b = np.bincount(idx, weights=wn, minlength=n_bins)
    wx_b = np.bincount(idx, weights=wx, minlength=n_bins)
    wy_b = np.bincount(idx, weights=wy, minlength=n_bins)
    wz_b = np.bincount(idx, weights=wz, minlength=n_bins)
    om_num = np.bincount(idx, weights=wn * Omega, minlength=n_bins)
    m = wn_b > 0
    return om_num[m] / wn_b[m], wn_b[m], wx_b[m], wy_b[m], wz_b[m]


def solve_gap_sctma_binned(om_b, wn_b, T_over_Tc0, Gamma_N_over_Tc0, delta_s):
    """Exact self-consistent disordered odd-parity (<d>_FS = 0) weak-coupling BCS gap Psi(T, Gamma_N) / T_c0."""
    c_cot = 1.0 / np.tan(delta_s) if abs(delta_s - np.pi / 2.0) > 1e-8 else 0.0
    Gamma_n = Gamma_N_over_Tc0 * (1.0 + c_cot**2)
    T = T_over_Tc0
    n_max = max(int(40.0 / (2.0 * np.pi * T)) + 20, 60)
    w_n = (2.0 * np.arange(n_max) + 1.0) * np.pi * T
    w_cut = (2.0 * n_max) * np.pi * T
    om2 = om_b * om_b
    om2w = wn_b * om2
    om2_norm = float(np.sum(om2w))
    om4_sum = float(np.sum(om2w * om2))

    def gap_res(psi):
        if Gamma_N_over_Tc0 > 0:
            twn = solve_sctma_matsubara(psi * om_b, wn_b, w_n, Gamma_n, c_cot, max_iter=150, tol=1e-10)
        else:
            twn = w_n
        avg_inv = (1.0 / np.sqrt(twn[:, None] ** 2 + (psi**2) * om2[None, :])) @ om2w
        s_val = 2.0 * np.pi * T * np.sum(om2_norm / w_n - avg_inv)
        tail = (
            om2_norm * (Gamma_N_over_Tc0 / w_cut - Gamma_N_over_Tc0**2 / (2.0 * w_cut**2))
            + om4_sum * psi**2 / (4.0 * w_cut**2)
        )
        return (s_val + tail) - om2_norm * (-np.log(T))

    if gap_res(1e-6) >= 0.0:
        return 0.0
    hi = 5.0
    while gap_res(hi) < 0.0:
        hi *= 1.5
    return float(brentq(gap_res, 1e-6, hi, xtol=1e-7, rtol=1e-7))


def rho_s_T0_exact(om_b, wn_b, wx_b, wy_b, wz_b, psi0, Gamma_n, c_cot):
    """Exact T=0 Matsubara integral rho_s(0, Gamma_N) = int_0^inf dw <w_i d^2 / (tw(w)^2 + d^2)^(3/2)>."""
    if Gamma_n == 0.0:
        return np.array([1.0, 1.0, 1.0])
    scale = max(psi0, 0.5)
    th, wth = np.polynomial.legendre.leggauss(64)
    th = 0.25 * np.pi * (th + 1.0)
    wth = 0.25 * np.pi * wth
    w_grid = scale * np.tan(th)
    dw_grid = scale / (np.cos(th) ** 2) * wth
    dmag = psi0 * om_b
    d2 = dmag * dmag
    twn = solve_sctma_matsubara(dmag, wn_b, w_grid, Gamma_n, c_cot, max_iter=200, tol=1e-11)
    kern = d2[None, :] / ((twn[:, None] ** 2 + d2[None, :]) ** 1.5)
    int_k = dw_grid @ kern
    return np.array([float(np.dot(wx_b, int_k)), float(np.dot(wy_b, int_k)), float(np.dot(wz_b, int_k))])


def eval_sctma_bridge(mesh, irrep, cx, cy, cz, alpha, alpha_z, r_band, tc_ratio, delta_s,
                      eta_sc=1.0, t_fit=(0.05, 0.30), n_pts=10, cv_temps=(0.10, 0.12, 0.33)):
    """
    Full self-consistent odd-parity SCTMA clean-to-dirty calculation:
      - Exact Abrikosov-Gor'kov Gamma_N(Tc/Tc0)
      - Exact self-consistent disordered BCS gap Psi(T, Gamma_N) (optionally rescaled by eta_sc)
      - Exact T=0 superfluid stiffness rho_s(0, Gamma_N) and finite-T Matsubara rho_s(T)
      - Real-frequency SCTMA DOS N(omega) -> finite-T C_el(T)/(gamma_N T) and residual N(0)/N_0
    """
    dx, dy, dz = eval_d_fast(mesh, irrep, cx, cy, cz, alpha, alpha_z, r_band)
    d2 = dx * dx + dy * dy + dz * dz
    wn = mesh["wn"]
    Omega = np.sqrt(d2 / np.dot(wn, d2))
    avg_om2_ln = float(np.dot(wn, Omega * Omega * np.log(np.maximum(Omega, 1e-30))))
    avg_om4 = float(np.dot(wn, Omega**4))

    om_b, wn_b, wx_b, wy_b, wz_b = compress_omega(Omega, wn, mesh["wx"], mesh["wy"], mesh["wz"], n_bins=320)
    GN = ag_gammaN_from_Tc_ratio(tc_ratio)
    c_cot = 1.0 / np.tan(delta_s) if abs(delta_s - np.pi / 2.0) > 1e-8 else 0.0
    Gn = GN * (1.0 + c_cot**2)

    if GN > 0:
        psi_002 = eta_sc * solve_gap_sctma_binned(om_b, wn_b, 0.02 * tc_ratio, GN, delta_s)
        psi_015 = eta_sc * solve_gap_sctma_binned(om_b, wn_b, 0.15 * tc_ratio, GN, delta_s)
        psi_030 = eta_sc * solve_gap_sctma_binned(om_b, wn_b, 0.30 * tc_ratio, GN, delta_s)
        psi_033 = eta_sc * solve_gap_sctma_binned(om_b, wn_b, 0.33 * tc_ratio, GN, delta_s)
        def get_psi(t):
            if t <= 0.15:
                f = (t**2 - 0.02**2) / (0.15**2 - 0.02**2)
                return psi_002 + max(f, 0.0) * (psi_015 - psi_002)
            elif t <= 0.30:
                f = (t**2 - 0.15**2) / (0.30**2 - 0.15**2)
                return psi_015 + f * (psi_030 - psi_015)
            return psi_033
        psi0 = psi_002
        gam0 = float(solve_sctma_matsubara(psi0 * om_b, wn_b, np.array([1e-11]), Gn, c_cot, max_iter=500, tol=1e-12)[0])
        N0_frac = float(np.dot(wn_b, gam0 / np.sqrt(gam0**2 + (psi0 * om_b) ** 2)))
    else:
        def get_psi(t):
            return eta_sc * tc_ratio * kogan_gap_T(t, avg_om2_ln, avg_om4)
        psi0 = get_psi(1e-4)
        gam0, N0_frac = 0.0, 0.0

    rho0 = rho_s_T0_exact(om_b, wn_b, wx_b, wy_b, wz_b, psi0, Gn, c_cot)
    ts = np.geomspace(t_fit[0], t_fit[1], n_pts)
    rhos = np.zeros((3, len(ts)))
    for k, t in enumerate(ts):
        T_abs = t * tc_ratio
        psi = get_psi(t)
        dmag = psi * om_b
        d2_k = dmag * dmag
        if GN > 0:
            n_max = max(int(30.0 / T_abs) + 20, 120)
            w_n = (2.0 * np.arange(n_max) + 1.0) * np.pi * T_abs
            twn = solve_sctma_matsubara(dmag, wn_b, w_n, Gn, c_cot, max_iter=150, tol=1e-10)
            kern = d2_k[None, :] / ((twn[:, None] ** 2 + d2_k[None, :]) ** 1.5)
            w_cut = (2.0 * n_max) * np.pi * T_abs
            sum_k = 2.0 * np.pi * T_abs * np.sum(kern, axis=0) + d2_k / (2.0 * w_cut**2)
            rhos[0, k] = np.dot(wx_b, sum_k)
            rhos[1, k] = np.dot(wy_b, sum_k)
            rhos[2, k] = np.dot(wz_b, sum_k)
        else:
            Y = yosida(dmag / T_abs)
            rhos[0, k] = 1.0 - np.dot(wx_b, Y)
            rhos[1, k] = 1.0 - np.dot(wy_b, Y)
            rhos[2, k] = 1.0 - np.dot(wz_b, Y)

    def fit_range(tmax):
        m = ts <= tmax + 1e-9
        lt = np.log(ts[m])
        lt_c = lt - np.mean(lt)
        den = float(np.dot(lt_c, lt_c))
        exps = []
        for ax in range(3):
            dl = 1.0 / np.sqrt(np.maximum(rhos[ax, m] / rho0[ax], 1e-12)) - 1.0
            exps.append(float(np.dot(lt_c, np.log(np.maximum(dl, 1e-30))) / den))
        return tuple(exps)

    n30 = fit_range(0.30)
    n20 = fit_range(0.20)
    dl30 = tuple(float(1.0 / np.sqrt(np.maximum(rhos[ax, -1] / rho0[ax], 1e-12)) - 1.0) for ax in range(3))

    cv_dict = {}
    if GN == 0.0:
        for tv in cv_temps:
            psi_t = get_psi(tv)
            cv_dict[tv] = float(np.dot(wn_b, cv_kernel((psi_t / (tv * tc_ratio)) * om_b)))
    else:
        g1, w1 = np.polynomial.legendre.leggauss(24)
        g2, w2 = np.polynomial.legendre.leggauss(28)
        x = np.concatenate([0.5 * (g1 + 1.0), 1.0 + 4.5 * (g2 + 1.0)])
        wx = np.concatenate([0.5 * w1, 4.5 * w2])
        k_w = (12.0 / np.pi**2) * (x**2 / np.cosh(x) ** 2) * wx
        assert abs(np.sum(k_w) - 1.0) < 1e-6
        for tv in cv_temps:
            T_abs = tv * tc_ratio
            psi_t = get_psi(tv)
            d2_t = (psi_t * om_b) ** 2
            w_arr = 2.0 * T_abs * x
            tw = w_arr + 1j * max(gam0, 0.5 * GN, 1e-5)
            for _ in range(180):
                z = tw[:, None] ** 2 - d2_t[None, :]
                sq = np.sqrt(z)
                sq = np.where(np.imag(sq) < 0, -sq, sq)
                g0 = (tw[:, None] / sq) @ wn_b
                tw_new = w_arr + 1j * Gn * g0 / (c_cot**2 + g0**2)
                tw_new = np.real(tw_new) + 1j * np.maximum(np.imag(tw_new), 1e-12)
                if np.max(np.abs(tw_new - tw)) / (np.max(np.abs(tw)) + 1e-12) < 1e-8:
                    tw = tw_new
                    break
                tw = 0.5 * tw + 0.5 * tw_new
            z = tw[:, None] ** 2 - d2_t[None, :]
            sq = np.sqrt(z)
            sq = np.where(np.imag(sq) < 0, -sq, sq)
            dos_w = np.real((tw[:, None] / sq) @ wn_b)
            cv_dict[tv] = float(np.dot(k_w, dos_w))

    return {
        "tc_ratio": tc_ratio, "GN_Tc0": GN, "psi0_Tc": psi0 / tc_ratio,
        "gam0_Tc": gam0 / tc_ratio, "N0_frac": N0_frac,
        "n30": n30, "n20": n20, "dl30": dl30, "cv": cv_dict,
    }


def kappa_doppler(dmag, wn, v_curr2, vF_vec, H_tesla, h_hat, T_over_Tc,
                  mode="hayes_iso", dTc_frac=0.005, delta_s=2.0, a_doppler=0.72,
                  Nr=5, Npsi=5, Nw=8, series=True):
    """SCTMA + Doppler + Kubert-Hirschfeld series-resistor vortex-cell thermal conductivity."""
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
        v_rms = np.sqrt(np.array([np.dot(wn, vF_vec[:, i] ** 2) for i in range(3)]))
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


def eval_hayes_osc(mesh, irrep, cx, cy, cz, alpha, alpha_z, r_band=1.0, eta_sc=1.0,
                   Nr=4, Npsi=4, Nw=6):
    wn = mesh["wn"]
    vF = np.stack([mesh["vx"], mesh["vy"], mesh["vz"]], axis=-1)
    dx, dy, dz = eval_d_fast(mesh, irrep, cx, cy, cz, alpha, alpha_z, r_band)
    d2 = dx * dx + dy * dy + dz * dz
    Om = np.sqrt(d2 / np.dot(wn, d2))
    om2ln = float(np.dot(wn, Om * Om * np.log(np.maximum(Om, 1e-30))))
    om4 = float(np.dot(wn, Om**4))
    dmag = eta_sc * kogan_gap_T(0.019, om2ln, om4) * Om
    kb = kappa_doppler(dmag, wn, mesh["vx"] ** 2, vF, 0.100, [0, 1, 0], 0.019,
                       mode="hayes_iso", Nr=Nr, Npsi=Npsi, Nw=Nw)
    kc = kappa_doppler(dmag, wn, mesh["vx"] ** 2, vF, 0.100, [0, 0, 1], 0.019,
                       mode="hayes_iso", Nr=Nr, Npsi=Npsi, Nw=Nw)
    return (kc - kb) / (0.5 * (kc + kb) + 1e-30), kb, kc


# =============================================================================
# AKUZAWA ET AL. (arXiv:2509.18441) 2-ORBITAL MODEL & EXACT BDG KUBO KERNEL
# =============================================================================
def akuzawa_HN(kx, ky, kz):
    mu, t1, t2, t3, t4, t5, t6 = 2.8, 0.75, -1.0, -0.3, -1.4, 1.3, 1.3
    eps0 = 2.0 * t1 * np.cos(kx) + 2.0 * t2 * np.cos(ky) + 2.0 * t3 * np.cos(kz) - mu
    fx = t4 + t5 * np.cos(kx / 2.0) * np.cos(ky / 2.0) * np.cos(kz / 2.0)
    fy = t6 * np.cos(kx / 2.0) * np.cos(ky / 2.0) * np.sin(kz / 2.0)
    return eps0, fx, fy


def akuzawa_dHN_dkc(kx, ky, kz):
    t3, t5, t6 = -0.3, 1.3, 1.3
    return (
        -2.0 * t3 * np.sin(kz),
        -0.5 * t5 * np.cos(kx / 2.0) * np.cos(ky / 2.0) * np.sin(kz / 2.0),
        +0.5 * t6 * np.cos(kx / 2.0) * np.cos(ky / 2.0) * np.cos(kz / 2.0),
    )


def akuzawa_d2HN_dkc2(kx, ky, kz):
    t3, t5, t6 = -0.3, 1.3, 1.3
    return (
        -2.0 * t3 * np.cos(kz),
        -0.25 * t5 * np.cos(kx / 2.0) * np.cos(ky / 2.0) * np.cos(kz / 2.0),
        -0.25 * t6 * np.cos(kx / 2.0) * np.cos(ky / 2.0) * np.sin(kz / 2.0),
    )


def akuzawa_kubo_dissection(N=48, mode="akuzawa_tx", Delta0=0.2):
    """
    Exact bulk BdG Kubo c-axis Meissner kernel on octant [0,pi]x[0,pi]x[0,2pi] (= (2N)^3 full BZ).
    Splits K_para into orbital basis (eps0, fx, fy) AND Bloch-band basis (intraband vs interband)
    AND k_z regions (near kz=0,2pi vs near kz=pi).
    """
    kx = np.linspace(0.0, np.pi, N, endpoint=False) + 0.5 * np.pi / N
    ky = np.linspace(0.0, np.pi, N, endpoint=False) + 0.5 * np.pi / N
    kz = np.linspace(0.0, 2.0 * np.pi, N, endpoint=False) + np.pi / N
    KX, KY, KZ = np.meshgrid(kx, ky, kz, indexing="ij")
    KX, KY, KZ = KX.ravel(), KY.ravel(), KZ.ravel()
    Nk = len(KX)

    eps0, fx, fy = akuzawa_HN(KX, KY, KZ)
    de0, dfx, dfy = akuzawa_dHN_dkc(KX, KY, KZ)
    d2e0, d2fx, d2fy = akuzawa_d2HN_dkc2(KX, KY, KZ)

    r = np.hypot(fx, fy)
    ephi = (fx + 1j * fy) / np.maximum(r, 1e-30)
    U_N = np.zeros((Nk, 2, 2), dtype=complex)
    U_N[:, 0, 0] = 1.0 / np.sqrt(2.0)
    U_N[:, 1, 0] = ephi / np.sqrt(2.0)
    U_N[:, 0, 1] = 1.0 / np.sqrt(2.0)
    U_N[:, 1, 1] = -ephi / np.sqrt(2.0)
    U_Nd = np.swapaxes(U_N.conj(), 1, 2)

    if mode.startswith("akuzawa"):
        dx, dy, dz = np.sin(KZ), np.zeros_like(KX), np.sin(KX)
    else:
        dx = np.cos(KX / 2.0) * np.cos(KY / 2.0) * np.sin(KZ / 2.0)
        dy = np.sin(KX / 2.0) * np.sin(KY / 2.0) * np.sin(KZ / 2.0)
        dz = np.sin(KX)
    dmag = np.sqrt(dx * dx + dy * dy + dz * dz)

    V_e0 = np.zeros((Nk, 2, 2), dtype=complex)
    V_e0[:, 0, 0] = de0
    V_e0[:, 1, 1] = de0
    V_fx = np.zeros((Nk, 2, 2), dtype=complex)
    V_fx[:, 0, 1] = dfx
    V_fx[:, 1, 0] = dfx
    V_fy = np.zeros((Nk, 2, 2), dtype=complex)
    V_fy[:, 0, 1] = -1j * dfy
    V_fy[:, 1, 0] = +1j * dfy
    V_tot = V_e0 + V_fx + V_fy

    V_band = U_Nd @ V_tot @ U_N
    V_bi = np.zeros_like(V_band)
    V_bi[:, 0, 0] = V_band[:, 0, 0]
    V_bi[:, 1, 1] = V_band[:, 1, 1]
    V_intra = U_N @ V_bi @ U_Nd
    V_inter = V_tot - V_intra

    D2 = np.zeros((Nk, 2, 2), dtype=complex)
    D2[:, 0, 0] = d2e0
    D2[:, 1, 1] = d2e0
    D2[:, 0, 1] = d2fx - 1j * d2fy
    D2[:, 1, 0] = d2fx + 1j * d2fy

    mask_kz0 = (KZ < 0.5 * np.pi) | (KZ > 1.5 * np.pi)
    mask_kzpi = ~mask_kz0

    Tc = Delta0 / 1.764
    Ts = np.array([0.0, 0.08, 0.11, 0.15, 0.20, 0.25, 0.30])
    names = ["K_dia", "K_tot", "K_e0", "K_fx", "K_fy", "K_fxy", "K_intra", "K_inter",
             "K_tot_kz0", "K_tot_kzpi", "K_intra_kzpi"]
    res = {nm: np.zeros(len(Ts)) for nm in names}
    chunk = 32768

    for it, T_rel in enumerate(Ts):
        T = T_rel * Tc
        D_T = Delta0 * np.tanh(1.74 * np.sqrt(max(1.0 / T_rel - 1.0, 0.0))) if T_rel > 0 else Delta0
        for s in range(0, Nk, chunk):
            e = min(s + chunk, Nk)
            m = e - s
            H4 = np.zeros((m, 4, 4), dtype=complex)
            H4[:, 0, 0] = eps0[s:e]
            H4[:, 1, 1] = eps0[s:e]
            H4[:, 0, 1] = fx[s:e] - 1j * fy[s:e]
            H4[:, 1, 0] = fx[s:e] + 1j * fy[s:e]
            H4[:, 2:, 2:] = -H4[:, :2, :2]
            if mode.endswith("_tx"):
                H4[:, 0, 3] = D_T * dmag[s:e]
                H4[:, 1, 2] = D_T * dmag[s:e]
                H4[:, 3, 0] = D_T * dmag[s:e]
                H4[:, 2, 1] = D_T * dmag[s:e]
            else:
                H4[:, 0, 2] = D_T * dmag[s:e]
                H4[:, 1, 3] = D_T * dmag[s:e]
                H4[:, 2, 0] = D_T * dmag[s:e]
                H4[:, 3, 1] = D_T * dmag[s:e]

            ev, ec = np.linalg.eigh(H4)
            ecd = np.swapaxes(ec.conj(), 1, 2)
            nf = (ev < 0).astype(float) if T == 0 else 1.0 / (np.exp(np.clip(ev / T, -500, 500)) + 1.0)
            dE = ev[:, None, :] - ev[:, :, None]
            dnf = nf[:, None, :] - nf[:, :, None]
            L = np.zeros_like(dE)
            small = np.abs(dE) < 1e-10
            L[~small] = dnf[~small] / dE[~small]
            if T > 0:
                df = -1.0 / (4.0 * T * np.cosh(np.clip(ev / (2.0 * T), -200, 200)) ** 2)
                L[small] = (0.5 * (df[:, :, None] + df[:, None, :]))[small]

            K_dia_op = np.zeros((m, 4, 4), dtype=complex)
            K_dia_op[:, :2, :2] = D2[s:e]
            K_dia_op[:, 2:, 2:] = -D2[s:e]
            Kd_k = 0.5 * np.sum(nf * np.real(np.diagonal(ecd @ K_dia_op @ ec, axis1=1, axis2=2)), axis=1)
            res["K_dia"][it] += np.sum(Kd_k)

            def acc(V2, key, key0=None, keypi=None):
                J4 = np.zeros((m, 4, 4), dtype=complex)
                J4[:, :2, :2] = V2
                J4[:, 2:, 2:] = V2
                M = ecd @ J4 @ ec
                val_k = 0.5 * np.real(np.sum(L * (np.abs(M) ** 2), axis=(1, 2)))
                res[key][it] += np.sum(val_k)
                if key0 is not None:
                    res[key0][it] += np.sum(val_k[mask_kz0[s:e]])
                if keypi is not None:
                    res[keypi][it] += np.sum(val_k[mask_kzpi[s:e]])

            acc(V_tot[s:e], "K_tot", "K_tot_kz0", "K_tot_kzpi")
            acc(V_e0[s:e], "K_e0")
            acc(V_fx[s:e], "K_fx")
            acc(V_fy[s:e], "K_fy")
            acc(V_fx[s:e] + V_fy[s:e], "K_fxy")
            acc(V_intra[s:e], "K_intra", None, "K_intra_kzpi")
            acc(V_inter[s:e], "K_inter")

    for nm in names:
        res[nm] /= Nk
    return Ts, res


def akuzawa_rho2_kubo(N=28, c_r2=0.5, Delta0=0.2):
    """Exact 8x8 spin-full BdG Kubo test with Christiansen-style sublattice-antisymmetric tau_y pairing at az=0."""
    kx = np.linspace(0.0, np.pi, N, endpoint=False) + 0.5 * np.pi / N
    ky = np.linspace(0.0, np.pi, N, endpoint=False) + 0.5 * np.pi / N
    kz = np.linspace(0.0, 2.0 * np.pi, N, endpoint=False) + np.pi / N
    KX, KY, KZ = np.meshgrid(kx, ky, kz, indexing="ij")
    KX, KY, KZ = KX.ravel(), KY.ravel(), KZ.ravel()
    Nk = len(KX)

    eps0, fx, fy = akuzawa_HN(KX, KY, KZ)
    de0, dfx, dfy = akuzawa_dHN_dkc(KX, KY, KZ)
    r = np.hypot(fx, fy)
    ephi = (fx + 1j * fy) / np.maximum(r, 1e-30)
    U_N = np.zeros((Nk, 2, 2), dtype=complex)
    U_N[:, 0, 0] = 1.0 / np.sqrt(2.0)
    U_N[:, 1, 0] = ephi / np.sqrt(2.0)
    U_N[:, 0, 1] = 1.0 / np.sqrt(2.0)
    U_N[:, 1, 1] = -ephi / np.sqrt(2.0)
    U_Nd = np.swapaxes(U_N.conj(), 1, 2)

    V_tot = np.zeros((Nk, 2, 2), dtype=complex)
    V_tot[:, 0, 0] = de0
    V_tot[:, 1, 1] = de0
    V_tot[:, 0, 1] = dfx - 1j * dfy
    V_tot[:, 1, 0] = dfx + 1j * dfy
    V_band = U_Nd @ V_tot @ U_N
    V_bi = np.zeros_like(V_band)
    V_bi[:, 0, 0] = V_band[:, 0, 0]
    V_bi[:, 1, 1] = V_band[:, 1, 1]
    V_intra = U_N @ V_bi @ U_Nd
    V_inter = V_tot - V_intra

    Z = np.cos(KX / 2.0) * np.cos(KY / 2.0) * np.sin(KZ / 2.0)
    W = np.sin(KX / 2.0) * np.sin(KY / 2.0) * np.sin(KZ / 2.0)
    X = np.sin(KX)

    Tc = Delta0 / 1.764
    Ts = np.array([0.0, 0.08, 0.12, 0.18, 0.25, 0.30])
    res = {k: np.zeros(len(Ts)) for k in ("K_tot", "K_intra", "K_inter")}
    chunk = 8192
    for it, T_rel in enumerate(Ts):
        T = T_rel * Tc
        D_T = Delta0 * np.tanh(1.74 * np.sqrt(max(1.0 / T_rel - 1.0, 0.0))) if T_rel > 0 else Delta0
        for s in range(0, Nk, chunk):
            e = min(s + chunk, Nk)
            m = e - s
            H8 = np.zeros((m, 8, 8), dtype=complex)
            for sp in (0, 2):
                H8[:, sp, sp] = eps0[s:e]
                H8[:, sp + 1, sp + 1] = eps0[s:e]
                H8[:, sp, sp + 1] = fx[s:e] - 1j * fy[s:e]
                H8[:, sp + 1, sp] = fx[s:e] + 1j * fy[s:e]
            H8[:, 4:, 4:] = -H8[:, :4, :4]
            dx_c, dy_c, dz_c = D_T * Z[s:e], D_T * W[s:e], D_T * X[s:e]
            H8[:, 0, 4] = -dx_c + 1j * dy_c
            H8[:, 1, 5] = -dx_c + 1j * dy_c
            H8[:, 0, 5] = +1j * D_T * c_r2
            H8[:, 1, 4] = -1j * D_T * c_r2
            H8[:, 2, 6] = +dx_c + 1j * dy_c
            H8[:, 3, 7] = +dx_c + 1j * dy_c
            H8[:, 2, 7] = -1j * D_T * c_r2
            H8[:, 3, 6] = +1j * D_T * c_r2
            H8[:, 0, 6] = dz_c
            H8[:, 1, 7] = dz_c
            H8[:, 2, 4] = dz_c
            H8[:, 3, 5] = dz_c
            H8[:, 4:, :4] = np.swapaxes(H8[:, :4, 4:].conj(), 1, 2)

            ev, ec = np.linalg.eigh(H8)
            ecd = np.swapaxes(ec.conj(), 1, 2)
            nf = (ev < 0).astype(float) if T == 0 else 1.0 / (np.exp(np.clip(ev / T, -500, 500)) + 1.0)
            dE = ev[:, None, :] - ev[:, :, None]
            dnf = nf[:, None, :] - nf[:, :, None]
            L = np.zeros_like(dE)
            small = np.abs(dE) < 1e-10
            L[~small] = dnf[~small] / dE[~small]
            if T > 0:
                df = -1.0 / (4.0 * T * np.cosh(np.clip(ev / (2.0 * T), -200, 200)) ** 2)
                L[small] = (0.5 * (df[:, :, None] + df[:, None, :]))[small]
            for key, V2 in [("K_tot", V_tot[s:e]), ("K_intra", V_intra[s:e]), ("K_inter", V_inter[s:e])]:
                J8 = np.zeros((m, 8, 8), dtype=complex)
                for blk in (0, 2, 4, 6):
                    J8[:, blk:blk + 2, blk:blk + 2] = V2
                M = ecd @ J8 @ ec
                res[key][it] += 0.25 * float(np.sum(np.real(np.sum(L * (np.abs(M) ** 2), axis=(1, 2)))))
    for k in res:
        res[k] /= Nk
    return Ts, res


def eval_4band_interband_fs(mesh, model, alpha=1.0, alpha_z=0.0, pair_mat="I4", Delta0_list=(0.015, 0.001, 0.00035)):
    """Exact FS + transverse-xi 4-band BdG Kubo evaluation of |dK_inter / dK_intra| down to Delta0 = 0.35 meV."""
    pts, bands, w_dos = mesh["pts"], mesh["bands"], mesh["w_dos"]
    M_fs = len(pts)
    HN = eval_H_vec(pts[:, 0], pts[:, 1], pts[:, 2], model)
    evN, UN = np.linalg.eigh(HN)
    UNd = np.swapaxes(UN.conj(), 1, 2)
    dHx, _, dHz = eval_dH_dk(pts[:, 0], pts[:, 1], pts[:, 2], model)
    Vba = UNd @ dHx @ UN
    Vbc = UNd @ dHz @ UN

    kx, ky, kz = pts[:, 0], pts[:, 1], pts[:, 2]
    X = alpha * np.sin(kx) + (1.0 - alpha) * np.sin(kx / 2.0) * np.cos(ky / 2.0) * np.cos(kz / 2.0)
    Z = alpha_z * np.sin(kz) + (1.0 - alpha_z) * np.cos(kx / 2.0) * np.cos(ky / 2.0) * np.sin(kz / 2.0)
    W = np.sin(kx / 2.0) * np.sin(ky / 2.0) * np.sin(kz / 2.0)
    dmag = np.sqrt(Z * Z + W * W + X * X)
    dmag /= np.sqrt(np.dot(mesh["wn"], dmag * dmag))

    ug, wg = np.polynomial.legendre.leggauss(20)
    s_grid = 18.0 * np.sinh(3.0 * ug) / np.sinh(3.0)
    ds_grid = 18.0 * 3.0 * np.cosh(3.0 * ug) / np.sinh(3.0) * wg
    Ts_rel = np.array([0.05, 0.08, 0.12, 0.18, 0.25, 0.30])
    out = []

    if pair_mat == "I4":
        idx = np.arange(M_fs)
        for Delta0 in Delta0_list:
            Tc = Delta0 / 1.764
            d_k = Delta0 * dmag
            dK_in = {"a": np.zeros(len(Ts_rel)), "c": np.zeros(len(Ts_rel))}
            dK_ex = {"a": np.zeros(len(Ts_rel)), "c": np.zeros(len(Ts_rel))}
            for it, tr in enumerate(Ts_rel):
                T = tr * Tc
                Y_k = yosida(d_k / T)
                for ax, Vb in [("a", Vba), ("c", Vbc)]:
                    v_d2 = np.real(Vb[idx, bands, bands]) ** 2
                    dK_in[ax][it] = -float(np.dot(w_dos, v_d2 * Y_k))
                xis = s_grid * T
                dxis = ds_grid * T
                E0 = np.sqrt(xis[None, :] ** 2 + d_k[:, None] ** 2)
                f0 = 1.0 / (np.exp(np.clip(E0 / T, -500, 500)) + 1.0)
                for m in range(4):
                    mask_m = bands != m
                    if not np.any(mask_m):
                        continue
                    xi_m = evN[mask_m, m][:, None] + xis[None, :]
                    d_m = d_k[mask_m][:, None]
                    E_m = np.sqrt(xi_m**2 + d_m**2)
                    E0_m = E0[mask_m]
                    f0_m = f0[mask_m]
                    kern_k = np.sum(
                        dxis[None, :]
                        * (-2.0 * f0_m * (E0_m + (xis[None, :] * xi_m + d_m**2) / np.maximum(E0_m, 1e-30))
                           / (E_m**2 - E0_m**2)),
                        axis=1,
                    )
                    for ax, Vb in [("a", Vba), ("c", Vbc)]:
                        v_nm2 = np.abs(Vb[mask_m, bands[mask_m], m]) ** 2
                        dK_ex[ax][it] += float(np.dot(w_dos[mask_m], v_nm2 * kern_k))
            nc_in = float(np.polyfit(np.log(Ts_rel), np.log(np.abs(dK_in["c"])), 1)[0])
            nc_ex = float(np.polyfit(np.log(Ts_rel), np.log(np.abs(dK_ex["c"])), 1)[0])
            out.append((Delta0, abs(dK_ex["a"][-1]) / abs(dK_in["a"][-1]), abs(dK_ex["c"][-1]) / abs(dK_in["c"][-1]), nc_in, nc_ex))
    else:
        M_orb = np.block([[R1, Z2], [Z2, R1]])
        M_band = np.einsum("mji,jk,mkl->mil", UN.conj(), M_orb, UN)
        def split_V(Vb):
            Vi = np.zeros_like(Vb)
            for b in range(4):
                Vi[:, b, b] = Vb[:, b, b]
            return Vi, Vb - Vi
        Vbc_in, Vbc_ex = split_V(Vbc)
        Vba_in, Vba_ex = split_V(Vba)
        ug2, wg2 = np.polynomial.legendre.leggauss(14)
        s2 = 16.0 * np.sinh(2.8 * ug2) / np.sinh(2.8)
        ds2 = 16.0 * 2.8 * np.cosh(2.8 * ug2) / np.sinh(2.8) * wg2
        Ts2 = np.array([0.0, 0.08, 0.15, 0.30])
        for Delta0 in Delta0_list:
            Tc = Delta0 / 1.764
            Tmax = 0.30 * Tc
            xis = s2 * Tmax
            dxis = ds2 * Tmax
            Nxi = len(xis)
            H8 = np.zeros((M_fs, Nxi, 8, 8), dtype=complex)
            for b in range(4):
                H8[:, :, b, b] = evN[:, b][:, None] + xis[None, :]
                H8[:, :, b + 4, b + 4] = -(evN[:, b][:, None] + xis[None, :])
            Dm = (Delta0 * dmag)[:, None, None, None] * M_band[:, None, :, :]
            H8[:, :, :4, 4:] = Dm
            H8[:, :, 4:, :4] = np.swapaxes(Dm.conj(), -1, -2)
            ev, ec = np.linalg.eigh(H8)
            ecd = np.swapaxes(ec.conj(), -1, -2)
            def proj(V4):
                J8 = np.zeros((M_fs, 1, 8, 8), dtype=complex)
                J8[:, 0, :4, :4] = V4
                J8[:, 0, 4:, 4:] = V4
                return np.abs(ecd @ J8 @ ec) ** 2
            M2 = {"ain": proj(Vba_in), "aex": proj(Vba_ex), "cin": proj(Vbc_in), "cex": proj(Vbc_ex)}
            vals = {k: np.zeros(len(Ts2)) for k in M2}
            for it, tr in enumerate(Ts2):
                T = tr * Tc
                nf = (ev < 0).astype(float) if T == 0 else 1.0 / (np.exp(np.clip(ev / T, -500, 500)) + 1.0)
                dE = ev[:, :, None, :] - ev[:, :, :, None]
                dnf = nf[:, :, None, :] - nf[:, :, :, None]
                L = np.zeros_like(dE)
                small = np.abs(dE) < 1e-12
                L[~small] = dnf[~small] / dE[~small]
                if T > 0:
                    df = -1.0 / (4.0 * T * np.cosh(np.clip(ev / (2.0 * T), -200, 200)) ** 2)
                    L[small] = (0.5 * (df[:, :, :, None] + df[:, :, None, :]))[small]
                for k in M2:
                    vals[k][it] = float(np.dot(w_dos, (0.5 * np.sum(L * M2[k], axis=(-1, -2))) @ dxis))
            ra = abs(vals["aex"][-1] - vals["aex"][0]) / abs(vals["ain"][-1] - vals["ain"][0])
            rc = abs(vals["cex"][-1] - vals["cex"][0]) / abs(vals["cin"][-1] - vals["cin"][0])
            nc_in = float(np.polyfit(np.log(Ts2[1:]), np.log(np.abs(vals["cin"][1:] - vals["cin"][0])), 1)[0])
            out.append((Delta0, ra, rc, nc_in, np.nan))
    return out


def main():
    t_start = time.time()
    print("=" * 80)
    print("PC-000478 VERIFICATION SUITE (REV. 2): Bulk Order Parameter of UTe2")
    print("=" * 80)

    # =========================================================================
    # PART 0: PUBLISHED BASELINES
    # =========================================================================
    print("\n--- PART 0: PUBLISHED BASELINES ---")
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
    cv_sph_01 = float(np.sum(w_sph * cv_kernel((kogan_gap_T(0.10, om2ln_s, om4_s) / 0.10) * Om_sph)))
    dC_sph = 1.42613 / om4_s
    print(f"[B1] Spherical axial [0.02,0.08]Tc: n_par={n_par_asy:.3f}, n_perp={n_perp_asy:.3f} | "
          f"[0.05,0.30]Tc: n_par={n_par_exp:.3f}, n_perp={n_perp_exp:.3f}")
    print(f"[B1] Spherical axial dl@0.3Tc=(par:{dl_par[-1]:.4f}, perp:{dl_perp[-1]:.4f}), "
          f"C_el(0.1Tc)/(gamma*T)={cv_sph_01:.4f}, dC_wc/(gamma*Tc)={dC_sph:.3f}")
    assert abs(n_par_asy - 2.0) < 0.02 and abs(n_perp_asy - 4.0) < 0.03

    mC_hi = build_fs_mesh("C", Nxy=96, Nz=64)
    mWHs_hi = build_fs_mesh("WH_sym", Nxy=96, Nz=64)
    mWH_hi = build_fs_mesh("WH", Nxy=96, Nz=64)
    mC_med = build_fs_mesh("C", Nxy=72, Nz=48)
    mWHs_med = build_fs_mesh("WH_sym", Nxy=72, Nz=48)
    mWH_med = build_fs_mesh("WH", Nxy=72, Nz=48)
    mWHs_128 = build_fs_mesh("WH_sym", Nxy=128, Nz=96)
    mC_48 = build_fs_mesh("C", Nxy=48, Nz=32)
    mWHs_48 = build_fs_mesh("WH_sym", Nxy=48, Nz=32)

    for tag, m in [("Model C (Christiansen 2025)", mC_hi),
                   ("Model WH_sym (D2h-sym WH)", mWHs_hi),
                   ("Model WH (Wang/Hayes orig)", mWH_hi)]:
        wn = m["wn"]
        vx2, vy2, vz2 = np.dot(wn, m["vx"] ** 2), np.dot(wn, m["vy"] ** 2), np.dot(wn, m["vz"] ** 2)
        lam = 1.0 / np.sqrt(np.array([vx2, vy2, vz2]))
        lam /= lam[1]
        df = [float(np.sum(wn[m["bands"] == b])) for b in m["b_uniq"]]
        print(f"[B2] {tag:28s}: M={len(wn):5d}, max|E|={m['max_E_err']:.2e} eV, "
              f"DOS=({df[0]:.3f},{df[1]:.3f}), lam0(a:b:c)={lam[0]:.2f}:1.00:{lam[2]:.2f}")
        assert m["max_E_err"] < 1e-4

    # =========================================================================
    # PART 1: SYMMETRY AUDIT OF PUBLISHED 4-BAND HAMILTONIANS
    # =========================================================================
    print("\n--- PART 1: SYMMETRY AUDIT (H_U-Te = delta*rho_0 vs delta*(rho_0+rho_1)) ---")
    g_s = np.linspace(-np.pi, np.pi, 24, endpoint=False)
    KXs, KYs, KZs = np.meshgrid(g_s, g_s, 2.0 * g_s, indexing="ij")
    for mname in ("C", "WH", "WH_sym"):
        H0 = eval_H_vec(KXs, KYs, KZs, mname)
        Hmy = eval_H_vec(KXs, -KYs, KZs, mname)
        Hmz = eval_H_vec(KXs, KYs, -KZs, mname)
        E0 = np.linalg.eigvalsh(H0)
        Emy = np.linalg.eigvalsh(Hmy)
        Emz = np.linalg.eigvalsh(Hmz)
        Ei = np.linalg.eigvalsh(eval_H_vec(-KXs, -KYs, -KZs, mname))
        H_my_tr = np.einsum("ab,...bc,cd->...ad", OP_MY, H0, OP_MY.conj().T)
        H_mz_tr = np.einsum("ab,...bc,cd->...ad", OP_MZ, H0, OP_MZ.conj().T)
        e_mat = max(float(np.max(np.abs(H_my_tr - Hmy))), float(np.max(np.abs(H_mz_tr - Hmz))))
        e_bz = max(float(np.max(np.abs(E0 - Emy))), float(np.max(np.abs(E0 - Emz))))
        m_hi = {"C": mC_hi, "WH": mWH_hi, "WH_sym": mWHs_hi}[mname]
        pfs = m_hi["pts"]
        E_fs0 = np.linalg.eigvalsh(eval_H_vec(pfs[:, 0], pfs[:, 1], pfs[:, 2], mname))
        E_fsmz = np.linalg.eigvalsh(eval_H_vec(pfs[:, 0], pfs[:, 1], -pfs[:, 2], mname))
        idx_fs = np.arange(len(pfs))
        e_fs = float(np.max(np.abs(E_fs0[idx_fs, m_hi["bands"]] - E_fsmz[idx_fs, m_hi["bands"]])))
        print(f"  {mname:6s}: max||M H M^dag-H||={e_mat:.3e} eV, BZ max|dE|={e_bz*1e3:.2f} meV, "
              f"FS max|dE(Mz)|={e_fs*1e3:.2f} meV, max|dE(I)|={float(np.max(np.abs(E0-Ei))):.2e} eV")
        if mname == "WH":
            assert e_mat > 0.129 and e_fs > 0.025
        else:
            assert e_mat < 1e-14 and e_fs < 1e-13

    for mname in ("WH", "WH_sym"):
        for kz_val, ktag in [(0.0, "kz=0"), (2.0 * np.pi, "kz=2pi")]:
            ky_r = brentq(lambda y: np.linalg.eigvalsh(eval_H_vec(0.0, y, kz_val, mname))[3], 0.1, np.pi - 0.01)
            _, vec = np.linalg.eigh(eval_H_vec(0.0, ky_r, kz_val, mname))
            u = vec[:, 3]
            dHx, dHy, dHz = eval_dH_dk(0.0, ky_r, kz_val, mname)
            vf = [float(np.real(u.conj() @ dH @ u)) for dH in (dHx, dHy, dHz)]
            print(f"  {mname:6s} b-axis node ({ktag:6s}): ky={ky_r/np.pi:.5f}pi, vF=({vf[0]:+.2e}, {vf[1]:+.4f}, {vf[2]:+.4e}) eV*A")
            assert (abs(vf[2]) < 1e-12) if mname == "WH_sym" else (abs(vf[2]) > 0.025)

    for alpha in (0.0, 1.0):
        ns_wh, _, _, _, _ = eval_lambda_thermo(mWH_hi, "B2u", 1, 1, 1, alpha, 0.0)
        ns_whs, _, _, _, _ = eval_lambda_thermo(mWHs_hi, "B2u", 1, 1, 1, alpha, 0.0)
        print(f"  B2u(1,1,1) a={alpha:.1f}, az=0: WH n=({ns_wh[0]:.2f},{ns_wh[1]:.2f},{ns_wh[2]:.2f}) vs "
              f"WH_sym n=({ns_whs[0]:.2f},{ns_whs[1]:.2f},{ns_whs[2]:.2f}) [spurious dn_c={ns_whs[2]-ns_wh[2]:+.2f}]")
        assert ns_whs[2] - ns_wh[2] > 1.0

    # =========================================================================
    # PART 2: ASYMPTOTIC Immm NODAL THEOREM, TWO-SIDED LIFSHITZ THRESHOLDS,
    #         REVIEWER CE1 (alpha_z=0), & EXPERIMENTAL DISCRIMINATORS (POINT 1)
    # =========================================================================
    print("\n--- PART 2: ASYMPTOTIC Immm NODAL THEOREM, LIFSHITZ INTERVALS, & REVIEWER CE1 ---")
    ky_pi = brentq(lambda y: np.linalg.eigvalsh(eval_H_vec(np.pi, y, 0.0, "C"))[1], 0.1, np.pi - 0.01)
    _, vec_p0 = np.linalg.eigh(eval_H_vec(np.pi, ky_pi, 0.0, "C"))
    dHx, dHy, dHz = eval_dH_dk(np.pi, ky_pi, 0.0, "C")
    vf_p0 = [float(np.real(vec_p0[:, 1].conj() @ dH @ vec_p0[:, 1])) for dH in (dHx, dHy, dHz)]
    _, vec_pp = np.linalg.eigh(eval_H_vec(np.pi, ky_pi, np.pi, "C"))
    dHx, dHy, dHz = eval_dH_dk(np.pi, ky_pi, np.pi, "C")
    vf_pp = [float(np.real(vec_pp[:, 1].conj() @ dH @ vec_pp[:, 1])) for dH in (dHx, dHy, dHz)]
    print(f"  [2a] Model C (pi,{ky_pi/np.pi:.4f}pi,0) : vF=({vf_p0[0]:+.4f},{vf_p0[1]:+.4f},{vf_p0[2]:+.2e}) [BCO vx!=0]")
    print(f"  [2a] Model C (pi,{ky_pi/np.pi:.4f}pi,pi): vF=({vf_pp[0]:+.2e},{vf_pp[1]:+.4f},{vf_pp[2]:+.2e}) [C2y vz=0]")
    assert abs(vf_p0[0]) > 0.08 and abs(vf_p0[2]) < 1e-12 and abs(vf_pp[2]) < 1e-12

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
    print(f"  [2b] Max |<u_n| O_Z^(rho2) |u_n>| on M_z planes (kz=0,2pi): {max_mz_proj:.3e}")
    assert max_mz_proj < 1e-14

    ns_ln0, _, _, _, _ = eval_lambda_thermo(mC_hi, "B2u", 1.0, 0.0, 1.0, alpha=0.0, alpha_z=0.0)
    ns_ln1, _, _, _, _ = eval_lambda_thermo(mC_hi, "B2u", 1.0, 0.0, 1.0, alpha=1.0, alpha_z=0.0)
    print(f"  [2c] Accidental vertical line nodes (B2u, c_y=0, az=0): a=0 -> n={tuple(round(x,2) for x in ns_ln0)}, a=1 -> n={tuple(round(x,2) for x in ns_ln1)}")
    assert ns_ln0[0] < 1.25 and ns_ln1[1] < 1.35

    # 2d. Exact two-sided Nodal Lifshitz intervals (az_crit_minus, az_crit_plus)
    for mname in ("C", "WH_sym"):
        for irrep in ("B2u", "B3u"):
            grid = np.linspace(0.01, np.pi - 0.01, 400)
            kps = {}
            for kz_val, ktag in [(0.0, "0"), (2.0 * np.pi, "2pi")]:
                if irrep == "B2u":
                    E = np.linalg.eigvalsh(eval_H_vec(0.0, grid, kz_val, mname))
                    b_idx = next(b for b in range(4) if E[:, b].min() < 0 < E[:, b].max())
                    kps[ktag] = (brentq(lambda y: np.linalg.eigvalsh(eval_H_vec(0.0, y, kz_val, mname))[b_idx], 0.01, np.pi - 0.01), b_idx)
                else:
                    E = np.linalg.eigvalsh(eval_H_vec(grid, 0.0, kz_val, mname))
                    b_idx = next(b for b in range(4) if E[:, b].min() < 0 < E[:, b].max())
                    kps[ktag] = (brentq(lambda x: np.linalg.eigvalsh(eval_H_vec(x, 0.0, kz_val, mname))[b_idx], 0.01, np.pi - 0.01), b_idx)
            c0 = np.cos(0.5 * kps["0"][0])
            c2 = np.cos(0.5 * kps["2pi"][0])
            az_minus = float(-c0 / (2.0 - c0))
            az_plus = float(c2 / (2.0 + c2))
            b_idx = kps["2pi"][1]
            az_test = 0.70
            def f_kz(kz):
                kp = (brentq(lambda y: np.linalg.eigvalsh(eval_H_vec(0.0, y, kz, mname))[b_idx], 0.01, np.pi - 0.01)
                      if irrep == "B2u"
                      else brentq(lambda x: np.linalg.eigvalsh(eval_H_vec(x, 0.0, kz, mname))[b_idx], 0.01, np.pi - 0.01))
                return 2.0 * az_test * np.cos(0.5 * kz) + (1.0 - az_test) * np.cos(0.5 * kp)
            kz_s = brentq(f_kz, 0.01, 2.0 * np.pi - 1e-6)
            kp_s = (brentq(lambda y: np.linalg.eigvalsh(eval_H_vec(0.0, y, kz_s, mname))[b_idx], 0.01, np.pi - 0.01)
                    if irrep == "B2u"
                    else brentq(lambda x: np.linalg.eigvalsh(eval_H_vec(x, 0.0, kz_s, mname))[b_idx], 0.01, np.pi - 0.01))
            kv = (0.0, kp_s, kz_s) if irrep == "B2u" else (kp_s, 0.0, kz_s)
            _, vec_s = np.linalg.eigh(eval_H_vec(*kv, mname))
            _, _, dHz = eval_dH_dk(*kv, mname)
            vz_s = float(np.real(vec_s[:, b_idx].conj() @ dHz @ vec_s[:, b_idx]))
            print(f"  [2d] Two-sided Lifshitz {mname:6s} {irrep}: ({az_minus:+.4f}, {az_plus:+.4f}); "
                  f"at az=+0.70: kz*={kz_s/np.pi:.4f}pi, vFz={vz_s:+.4f} eV*A")
            assert -0.90 < az_minus < -0.35 and 0.20 < az_plus < 0.35 and abs(vz_s) > 0.25

    # 2e. Equal-coefficient (1,1,1) az=0 benchmark vs Reviewer Counterexample 1 (CE1) & T_max test!
    ns_c0, _, _, _, _ = eval_lambda_thermo(mC_hi, "B2u", 1, 1, 1, 0.0, 0.0)
    ns_c1, _, _, _, _ = eval_lambda_thermo(mC_hi, "B2u", 1, 1, 1, 1.0, 0.0)
    ns_w0, _, _, _, _ = eval_lambda_thermo(mWHs_hi, "B2u", 1, 1, 1, 0.0, 0.0)
    ns_w1, _, _, _, _ = eval_lambda_thermo(mWHs_hi, "B2u", 1, 1, 1, 1.0, 0.0)
    print(f"  [2e] Equal-coeff (1,1,1), r_band=1, az=0 benchmark: C(a=0)->n_c={ns_c0[2]:.2f}, C(a=1)->{ns_c1[2]:.2f}, "
          f"WH_sym(a=0)->{ns_w0[2]:.2f}, WH_sym(a=1)->{ns_w1[2]:.2f}")
    assert min(ns_c0[2], ns_c1[2], ns_w0[2], ns_w1[2]) > 5.4

    # Reproduce Reviewer CE1 exactly!
    ns_ce1, dl_ce1, chi_ce1, cv_ce1, dC_ce1 = eval_lambda_thermo(mWHs_hi, "B2u", -0.09, 1.04, -0.59, 0.03, 0.0, 2.42)
    ns_ce1_20, _, _, _, _ = eval_lambda_thermo(mWHs_hi, "B2u", -0.09, 1.04, -0.59, 0.03, 0.0, 2.42, t_fit=(0.05, 0.20))
    ns_ce1_10, _, _, _, _ = eval_lambda_thermo(mWHs_hi, "B2u", -0.09, 1.04, -0.59, 0.03, 0.0, 2.42, t_fit=(0.05, 0.10))
    ns_ce1_lo, _, _, _, _ = eval_lambda_thermo(mWHs_hi, "B2u", -0.09, 1.04, -0.59, 0.03, 0.0, 2.42, t_fit=(0.015, 0.05))
    print(f"  [2e] REVIEWER CE1 (WH_sym, az=0, a=0.03, r=2.42, c=(-0.09,1.04,-0.59)):")
    print(f"       [0.05,0.30]Tc: n=({ns_ce1[0]:.2f},{ns_ce1[1]:.2f},{ns_ce1[2]:.2f}), dl@0.3=({dl_ce1[0]:.3f},{dl_ce1[1]:.3f},{dl_ce1[2]:.3f})")
    print(f"       T_max drift (Ishihara NC23 Fig. S9): n_c = {ns_ce1[2]:.2f} (0.30) -> {ns_ce1_20[2]:.2f} (0.20) -> {ns_ce1_10[2]:.2f} (0.10) -> {ns_ce1_lo[2]:.2f} ([0.015,0.05])")
    print(f"       Thermodynamics: C_el(0.1Tc)/(gamma*T)={cv_ce1:.3f} (4.8x #A1 0.066 / 5.3x Totsuka 0.06), dC_wc/(gamma*Tc)={dC_ce1:.2f}, chi=({chi_ce1[0]:.3f},{chi_ce1[1]:.3f},{chi_ce1[2]:.3f})")
    assert abs(ns_ce1[0] - 2.19) < 0.02 and abs(ns_ce1[1] - 2.11) < 0.02 and abs(ns_ce1[2] - 2.15) < 0.02
    assert ns_ce1_lo[2] > 5.0 and cv_ce1 > 0.30

    # 2f. True asymptotic off-plane nodal states (az > az_crit) with T_max stability & low C_el(0.1Tc)!
    print("  [2f] True asymptotic off-plane nodal states (az > az_crit+, small alpha):")
    true_cases = [
        ("Model C      B2u (a=0.15, az=0.63, r=1.00)", mC_hi,   "B2u",  0.54, -0.41, -0.74, 0.15, 0.63, 1.00),
        ("Model C      B2u (a=0.00, az=0.95, r=1.66)", mC_hi,   "B2u", -0.45, -0.71, -0.63, 0.00, 0.95, 1.66),
        ("Model WH_sym B2u (a=0.10, az=0.67, r=1.42)", mWHs_hi, "B2u",  0.71,  0.78, -0.74, 0.10, 0.67, 1.42),
        ("Model C      B3u (a=0.10, az=0.64, r=1.67)", mC_hi,   "B3u",  0.81, -0.78, -0.72, 0.10, 0.64, 1.67),
        ("Model WH_sym B3u (a=0.22, az=0.53, r=0.99)", mWHs_hi, "B3u", -0.33, -0.50,  0.24, 0.22, 0.53, 0.99),
    ]
    for lbl, mesh, ir, cx, cy, cz, a, az, rb in true_cases:
        ns, dls, chi, cv01, dC = eval_lambda_thermo(mesh, ir, cx, cy, cz, a, az, rb)
        ns20, _, _, _, _ = eval_lambda_thermo(mesh, ir, cx, cy, cz, a, az, rb, t_fit=(0.05, 0.20))
        ns10, _, _, _, _ = eval_lambda_thermo(mesh, ir, cx, cy, cz, a, az, rb, t_fit=(0.05, 0.10))
        print(f"       {lbl}: n[0.30]=({ns[0]:.2f},{ns[1]:.2f},{ns[2]:.2f}), n[0.20]=({ns20[0]:.2f},{ns20[1]:.2f},{ns20[2]:.2f}), "
              f"n[0.10]=({ns10[0]:.2f},{ns10[1]:.2f},{ns10[2]:.2f}), C0.1={cv01:.3f}, dC={dC:.2f}, dl03=({dls[0]:.3f},{dls[1]:.3f},{dls[2]:.3f})")
        assert max(ns) < 2.20 and min(ns) > 1.98 and cv01 < 0.12 and ns10[2] < 2.25

    # =========================================================================
    # PART 3: EXACT MULTIBAND BDG KUBO DISSECTION OF arXiv:2509.18441 (POINT 3)
    # =========================================================================
    print("\n--- PART 3: EXACT MULTIBAND BDG KUBO ANALYSIS OF arXiv:2509.18441 ---")
    # 3a. Normal-state gauge invariance check (Delta=0, T=0.25, N=36^3)
    Ng = 36
    gkx = np.linspace(-np.pi, np.pi, Ng, endpoint=False)
    gky = np.linspace(-np.pi, np.pi, Ng, endpoint=False)
    gkz = np.linspace(-2.0 * np.pi, 2.0 * np.pi, Ng, endpoint=False)
    KXg, KYg, KZg = np.meshgrid(gkx, gky, gkz, indexing="ij")
    KXg, KYg, KZg = KXg.ravel(), KYg.ravel(), KZg.ravel()
    e0g, fxg, fyg = akuzawa_HN(KXg, KYg, KZg)
    de0g, dfxg, dfyg = akuzawa_dHN_dkc(KXg, KYg, KZg)
    d2e0g, d2fxg, d2fyg = akuzawa_d2HN_dkc2(KXg, KYg, KZg)
    H2g = np.zeros((len(KXg), 2, 2), dtype=complex)
    H2g[:, 0, 0] = e0g; H2g[:, 1, 1] = e0g; H2g[:, 0, 1] = fxg - 1j * fyg; H2g[:, 1, 0] = fxg + 1j * fyg
    V2g = np.zeros_like(H2g)
    V2g[:, 0, 0] = de0g; V2g[:, 1, 1] = de0g; V2g[:, 0, 1] = dfxg - 1j * dfyg; V2g[:, 1, 0] = dfxg + 1j * dfyg
    D2g = np.zeros_like(H2g)
    D2g[:, 0, 0] = d2e0g; D2g[:, 1, 1] = d2e0g; D2g[:, 0, 1] = d2fxg - 1j * d2fyg; D2g[:, 1, 0] = d2fxg + 1j * d2fyg
    evg, ecg = np.linalg.eigh(H2g)
    Tg = 0.25
    nfg = 1.0 / (np.exp(evg / Tg) + 1.0)
    ecgd = np.swapaxes(ecg.conj(), 1, 2)
    Kdia_g = float(np.mean(np.sum(nfg * np.real(np.diagonal(ecgd @ D2g @ ecg, axis1=1, axis2=2)), axis=1)))
    dEg = evg[:, None, :] - evg[:, :, None]
    dnfg = nfg[:, None, :] - nfg[:, :, None]
    Lg = np.zeros_like(dEg)
    smg = np.abs(dEg) < 1e-10
    Lg[~smg] = dnfg[~smg] / dEg[~smg]
    dfg = -1.0 / (4.0 * Tg * np.cosh(evg / (2.0 * Tg)) ** 2)
    Lg[smg] = (0.5 * (dfg[:, :, None] + dfg[:, None, :]))[smg]
    Kpara_g = float(np.mean(np.real(np.sum(Lg * (np.abs(ecgd @ V2g @ ecg) ** 2), axis=(1, 2)))))
    print(f"  [3a] Normal-state gauge invariance (Delta=0, T=0.25, 36^3): Kdia={Kdia_g:+.8f}, Kpara={Kpara_g:+.8f}, sum={Kdia_g+Kpara_g:+.2e}")
    assert abs(Kdia_g + Kpara_g) < 1e-7

    # 3b. Akuzawa 2-orbital B2u nodal velocities at kz=0, pi, 2pi + exact Kubo dissection (96^3 effective BZ)
    ky_scan = np.linspace(0.0, np.pi, 1000)
    for kz_v, ktag in [(0.0, "kz=0"), (np.pi, "kz=pi"), (2.0 * np.pi, "kz=2pi")]:
        e0s, fxs, fys = akuzawa_HN(0.0, ky_scan, kz_v)
        Ep = e0s + np.hypot(fxs, fys)
        idx_s = np.where(np.diff(np.sign(Ep)) != 0)[0][0]
        ky0 = brentq(lambda y: akuzawa_HN(0.0, y, kz_v)[0] + np.hypot(*akuzawa_HN(0.0, y, kz_v)[1:]), ky_scan[idx_s], ky_scan[idx_s + 1])
        _, fxp, fyp = akuzawa_HN(0.0, ky0, kz_v)
        de0p, dfxp, dfyp = akuzawa_dHN_dkc(0.0, ky0, kz_v)
        rp = np.hypot(fxp, fyp)
        vc_in = de0p + (fxp * dfxp + fyp * dfyp) / rp
        vc_ex = abs(fxp * dfyp - fyp * dfxp) / rp
        print(f"  [3b] Akuzawa FS (kx=0,{ktag:6s}): ky={ky0/np.pi:.4f}pi, v_c(intraband)={vc_in:+.4f}, |v_c(interband)|={vc_ex:.4f}, 2|f|={2*rp:.3f}")
        if ktag == "kz=pi":
            assert abs(vc_in) > 0.40
        else:
            assert abs(vc_in) < 1e-12

    def fit_k(Ts_k, arr):
        return float(np.polyfit(np.log(Ts_k[1:]), np.log(np.maximum(np.abs(arr[1:] - arr[0]), 1e-20)), 1)[0])

    for lbl, mode_k in [("Akuzawa B2u (az=1, tx, has kz=+-pi nodes) [96^3 eff]", "akuzawa_tx"),
                        ("B2u az=0 (tx, ONLY kz=0,2pi nodes)        [96^3 eff]", "az0_tx")]:
        Ts_k, rk = akuzawa_kubo_dissection(N=48, mode=mode_k, Delta0=0.2)
        Ds = rk["K_dia"] + rk["K_tot"]
        dlam = 1.0 / np.sqrt(Ds / Ds[0]) - 1.0
        n_lam = float(np.polyfit(np.log(Ts_k[1:]), np.log(dlam[1:]), 1)[0])
        d_tot = rk["K_tot"][-1] - rk["K_tot"][0]
        d_in = rk["K_intra"][-1] - rk["K_intra"][0]
        d_ex = rk["K_inter"][-1] - rk["K_inter"][0]
        d_e0 = rk["K_e0"][-1] - rk["K_e0"][0]
        d_fx = rk["K_fx"][-1] - rk["K_fx"][0]
        d_fy = rk["K_fy"][-1] - rk["K_fy"][0]
        d_fxy = rk["K_fxy"][-1] - rk["K_fxy"][0]
        d_z0 = rk["K_tot_kz0"][-1] - rk["K_tot_kz0"][0]
        d_zpi = rk["K_tot_kzpi"][-1] - rk["K_tot_kzpi"][0]
        print(f"  [3b] {lbl}: n_lam={n_lam:.2f}, intraband_frac={100*d_in/d_tot:.2f}%, |inter/tot|={abs(d_ex/d_tot):.2e}")
        print(f"       Orbital: e0={d_e0:+.2e}(n={fit_k(Ts_k,rk['K_e0']):.2f}), fx={d_fx:+.2e}(n={fit_k(Ts_k,rk['K_fx']):.2f}), "
              f"fy={d_fy:+.2e}(n={fit_k(Ts_k,rk['K_fy']):.2f}), fxy={d_fxy:+.2e}(n={fit_k(Ts_k,rk['K_fxy']):.2f})")
        print(f"       k_z split: near kz=0,2pi={d_z0:+.2e}(n={fit_k(Ts_k,rk['K_tot_kz0']):.2f}) | "
              f"near kz=+-pi={d_zpi:+.2e}(n={fit_k(Ts_k,rk['K_tot_kzpi']):.2f}, share={100*d_zpi/d_tot:.1f}%)")
        assert abs(d_in / d_tot - 1.0) < 0.005 and abs(d_ex / d_tot) < 0.002
        if mode_k == "akuzawa_tx":
            assert fit_k(Ts_k, rk["K_fx"]) < 2.2 and fit_k(Ts_k, rk["K_fy"]) > 3.5 and fit_k(Ts_k, rk["K_tot_kz0"]) > 4.2
        else:
            assert fit_k(Ts_k, rk["K_fxy"]) > 3.5

    # 3b-ii. Akuzawa az=0 with sublattice-antisymmetric rho_2 (tau_y) interband pairing
    Ts_r2, r2 = akuzawa_rho2_kubo(N=36, c_r2=0.5, Delta0=0.2)
    dr2_t = r2["K_tot"][-1] - r2["K_tot"][0]
    dr2_in = r2["K_intra"][-1] - r2["K_intra"][0]
    dr2_ex = r2["K_inter"][-1] - r2["K_inter"][0]
    print(f"  [3b-ii] Akuzawa az=0 + rho_2 (c_r2=0.5, 8x8 BdG): dK_tot={dr2_t:+.3e}(n={fit_k(Ts_r2,r2['K_tot']):.2f}), "
          f"dK_intra={dr2_in:+.3e}(n={fit_k(Ts_r2,r2['K_intra']):.2f}), |inter/tot|={abs(dr2_ex/dr2_t):.2e}")
    assert fit_k(Ts_r2, r2["K_tot"]) > 3.5 and abs(dr2_ex / dr2_t) < 5e-3

    # 3c. Exact 4-band UTe2 (Model C & WH_sym) FS-transverse Kubo interband scaling down to Delta0 = 0.35 meV!
    print("  [3c] Exact 4-band UTe2 FS-transverse Kubo |dK_inter / dK_intra| down to physical Delta0 = 0.35 meV:")
    for mname, mesh, pm in [("C", mC_med, "I4"), ("WH_sym", mWHs_med, "I4"), ("C", mC_48, "rho1"), ("WH_sym", mWHs_48, "rho1")]:
        rows = eval_4band_interband_fs(mesh, mname, alpha=1.0, alpha_z=0.0, pair_mat=pm, Delta0_list=(0.015, 0.001, 0.00035))
        s_rows = ", ".join(f"D0={d0*1e3:.2f}meV->(a:{ra:.2e},c:{rc:.2e})" for d0, ra, rc, _, _ in rows)
        print(f"       Model {mname:6s} ({pm:4s}): {s_rows}")
        assert rows[-1][1] < 1e-4 and rows[-1][2] < 1e-4

    # =========================================================================
    # PART 4: FULL 7D JOINT ISHIHARA + HAYES + SPECIFIC-HEAT MAP (POINT 2) & SCTMA
    # =========================================================================
    print("\n--- PART 4: JOINT ISHIHARA + HAYES + SPECIFIC-HEAT MAP (CE2, REGIMES A & B) & SCTMA ---")
    # 4a. Equal-band (1,1,1), r_band=1 benchmark oscillation sign vs alpha
    for mname, mesh_d, mesh_l in [("WH", mWH_med, mWH_hi), ("WH_sym", mWHs_med, mWHs_hi), ("C", mC_med, mC_hi)]:
        print(f"  [4a] Equal-band (1,1,1) r_band=1 benchmark, Model {mname:6s}:")
        for ir, a, az in [("B2u", 1.0, 0.0), ("B2u", 0.0, 0.0), ("B2u", 1.0, 0.7), ("B2u", 0.0, 0.7), ("B3u", 1.0, 0.0)]:
            osc, kb, kc = eval_hayes_osc(mesh_d, ir, 1, 1, 1, a, az)
            ns, _, _, cv01, _ = eval_lambda_thermo(mesh_l, ir, 1, 1, 1, a, az)
            print(f"       {ir} a={a:.1f}, az={az:.1f}: Osc={osc:+.3f} | n=({ns[0]:.2f},{ns[1]:.2f},{ns[2]:.2f}), C0.1={cv01:.3f}")
            if ir == "B2u" and a == 1.0:
                assert osc > 0.3 and ns[0] > 4.2
            if ir == "B2u" and a == 0.0:
                assert osc < -1.0 and ns[0] < 2.40

    # 4b. Reviewer Counterexample 2 (CE2, Regime A), Model C Regime-A analog, & Regime B strong-coupling point!
    print("  [4b] Joint Ishihara + Hayes (Osc > 0) realizations across full 7D B2u parameter space:")
    # CE2 on 128x96 mesh (matching reviewer's mesh!)
    ns_ce2, dl_ce2, chi_ce2, cv_ce2, dC_ce2 = eval_lambda_thermo(mWHs_128, "B2u", -0.808, 0.620, -0.268, 1.0, 0.376, 3.83)
    ns_ce2_20, _, _, _, _ = eval_lambda_thermo(mWHs_128, "B2u", -0.808, 0.620, -0.268, 1.0, 0.376, 3.83, t_fit=(0.05, 0.20))
    ns_ce2_10, _, _, _, _ = eval_lambda_thermo(mWHs_128, "B2u", -0.808, 0.620, -0.268, 1.0, 0.376, 3.83, t_fit=(0.05, 0.10))
    ns_ce2_lo, _, _, _, _ = eval_lambda_thermo(mWHs_128, "B2u", -0.808, 0.620, -0.268, 1.0, 0.376, 3.83, t_fit=(0.015, 0.05))
    osc_ce2_4, _, _ = eval_hayes_osc(mWHs_128, "B2u", -0.808, 0.620, -0.268, 1.0, 0.376, 3.83, Nr=4, Npsi=4, Nw=6)
    osc_ce2_6, _, _ = eval_hayes_osc(mWHs_128, "B2u", -0.808, 0.620, -0.268, 1.0, 0.376, 3.83, Nr=6, Npsi=6, Nw=8)
    print(f"       REVIEWER CE2 (WH_sym, Regime A, 128x96): n=({ns_ce2[0]:.2f},{ns_ce2[1]:.2f},{ns_ce2[2]:.2f}), "
          f"Osc(4,4,6)={osc_ce2_4:+.3f}, Osc(6,6,8)={osc_ce2_6:+.3f} [CONFIRMS Osc > 0!]")
    print(f"         T_max drift: n_a={ns_ce2[0]:.2f}->{ns_ce2_20[0]:.2f}->{ns_ce2_10[0]:.2f}->{ns_ce2_lo[0]:.2f}, "
          f"n_c={ns_ce2[2]:.2f}->{ns_ce2_20[2]:.2f}->{ns_ce2_10[2]:.2f}->{ns_ce2_lo[2]:.2f}")
    print(f"         Cost: C_el(0.1Tc)/(gamma*T)={cv_ce2:.3f} (5.4x #A1 0.066 / 5.9x Totsuka 0.06), dC_wc={dC_ce2:.2f}, dl03=({dl_ce2[0]:.3f},{dl_ce2[1]:.3f},{dl_ce2[2]:.3f})")
    assert abs(ns_ce2[0] - 2.06) < 0.02 and abs(ns_ce2[1] - 2.11) < 0.02 and abs(ns_ce2[2] - 2.18) < 0.02
    assert osc_ce2_4 > 0.15 and osc_ce2_6 > 0.25 and cv_ce2 > 0.34 and ns_ce2_lo[0] > 4.5 and ns_ce2_lo[2] > 5.0

    # Additional Regime A (Model WH_sym lowest-C0.1 with nonzero chi_b & Model C analog) + Regime B (strong-coupling freeze-out)
    joint_cases = [
        ("Regime A WH_sym (a=0.47, az=0.31, r=1.98, eta=0.94)", mWHs_hi, -0.68, -0.38, -0.62, 0.47, 0.31, 1.98, 0.94),
        ("Regime A Model C (a=1.00, az=-0.18, r=0.20, eta=0.80)", mC_hi, -0.95, +0.12, -0.28, 1.00, -0.18, 0.20, 0.80),
        ("Regime B WH_sym (a=0.74, az=0.50, r=1.17, eta=1.82)", mWHs_hi, -0.08, +0.07, +0.99, 0.74, 0.50, 1.17, 1.82),
    ]
    for lbl, mh, cx, cy, cz, a, az, rb, eta in joint_cases:
        ns, dl, chi, cv01, dC = eval_lambda_thermo(mh, "B2u", cx, cy, cz, a, az, rb, eta)
        ns_lo, _, _, _, _ = eval_lambda_thermo(mh, "B2u", cx, cy, cz, a, az, rb, eta, t_fit=(0.015, 0.05))
        osc, _, _ = eval_hayes_osc(mh, "B2u", cx, cy, cz, a, az, rb, eta)
        print(f"       {lbl}:")
        print(f"         n=({ns[0]:.2f},{ns[1]:.2f},{ns[2]:.2f}), n_lo=({ns_lo[0]:.2f},{ns_lo[1]:.2f},{ns_lo[2]:.2f}), Osc={osc:+.3f}, "
              f"C0.1={cv01:.4f}, dC={dC:.2f}, dl03=({dl[0]:.4f},{dl[1]:.4f},{dl[2]:.4f}), chi=({chi[0]:.2f},{chi[1]:.2f},{chi[2]:.2f})")
        assert osc > 0.25
        if "Regime A" in lbl:
            assert cv01 > 0.20 and max(ns_lo[0], ns_lo[2]) > 3.5
        else:
            assert cv01 < 0.02 and dl[0] < 0.003 and dl[2] < 0.006

    # 4c. Contrast Pareto-minimal C_el(0.1Tc) points (az=0 vs az>az_crit vs alpha>=0.50) at realistic dl_a>=0.02, dl_c>=0.04
    print("  [4c] Verified 7D Pareto-boundary benchmark points (n in [1.85,2.33], dl_a>=0.02, dl_c>=0.04):")
    pareto_pts = [
        ("WH_sym az=0 Pareto min",       mWHs_hi, mWHs_med, -0.06, -0.86, -0.50, 0.48,  0.00, 2.68, 1.51),
        ("WH_sym az>az_crit Pareto min", mWHs_hi, mWHs_med, +0.13, -0.69, +0.71, 0.08,  0.71, 1.17, 1.65),
        ("WH_sym alpha>=0.50 Pareto min",mWHs_hi, mWHs_med, +0.90, -0.31, +0.29, 0.50,  0.36, 2.29, 2.20),
        ("Model C az>az_crit Pareto min",mC_hi,   mC_med,   -0.46, +0.45, -0.76, 0.04,  0.90, 0.57, 1.56),
        ("Model C alpha>=0.50 Pareto min",mC_hi,  mC_med,   +0.98, -0.10, +0.19, 0.51,  0.38, 3.20, 1.82),
    ]
    for lbl, mh, md, cx, cy, cz, a, az, rb, eta in pareto_pts:
        ns, dl, _, cv01, dC = eval_lambda_thermo(mh, "B2u", cx, cy, cz, a, az, rb, eta)
        ns10, _, _, _, _ = eval_lambda_thermo(mh, "B2u", cx, cy, cz, a, az, rb, eta, t_fit=(0.05, 0.10))
        osc, _, _ = eval_hayes_osc(md, "B2u", cx, cy, cz, a, az, rb, eta)
        print(f"       {lbl:32s}: C0.1={cv01:.3f}, dC={dC:.2f}, Osc={osc:+.3f}, n[0.30]=({ns[0]:.2f},{ns[1]:.2f},{ns[2]:.2f}), "
              f"n[0.10]=({ns10[0]:.2f},{ns10[1]:.2f},{ns10[2]:.2f}), dl03=({dl[0]:.3f},{dl[1]:.3f},{dl[2]:.3f})")
        if "az>az_crit" in lbl:
            assert cv01 < 0.035 and osc < -0.5
        else:
            assert cv01 > 0.15

    # 4d. Exact clean-to-dirty AG + self-consistent SCTMA bridge (MSF #A1 Tc=2.10 K -> CVT #B1 1.75 K, #C1 1.65 K)
    print("  [4d] Exact AG + self-consistent SCTMA disorder bridge (MSF #A1 Tc=2.10 K -> CVT #B1 1.75 K, #C1 1.65 K):")
    gn_b1 = ag_gammaN_from_Tc_ratio(1.75 / 2.10)
    gn_c1 = ag_gammaN_from_Tc_ratio(1.65 / 2.10)
    print(f"       Exact AG Gamma_N/Tc0: MSF 0.5%={ag_gammaN_from_Tc_ratio(0.995):.5f}, "
          f"CVT #B1(1.75/2.10)={gn_b1:.5f}, CVT #C1(1.65/2.10)={gn_c1:.5f}")
    assert abs(gn_b1 - 0.20634) < 1e-3 and abs(gn_c1 - 0.26291) < 1e-3

    # Continuity check: C_el(T -> 0)/(gamma_N T) == N(0)/N_0 and unitary impurity-band minimum at 0.1 Tc
    r_chk = eval_sctma_bridge(mC_hi, "B2u", 1, 1, 1, 1.0, 0.0, 1.0, 0.995, np.pi / 2.0,
                              cv_temps=(0.005, 0.05, 0.10, 0.12, 0.33))
    print(f"       Unitary 0.5% continuity check (Model C B2u a=1): N(0)/N0={r_chk['N0_frac']:.4f}, "
          f"C(0.005Tc)={r_chk['cv'][0.005]:.4f}, C(0.10Tc)={r_chk['cv'][0.10]:.4f}, C(0.33Tc)={r_chk['cv'][0.33]:.3f}")
    assert abs(r_chk["cv"][0.005] - r_chk["N0_frac"]) < 1e-3 and r_chk["N0_frac"] > 0.06

    # (i) Equal-band B2u (a=1, az=0): MSF #A1-allowed disorder (<=1% dTc, all phase shifts) vs CVT (#B1, #C1)
    print("       (i) Equal-band B2u (a=1, az=0) [WH_sym] across MSF #A1 & CVT #B1/#C1 disorder:")
    eq_cases = [
        ("MSF 0.2% ds=1.45",     0.998,      1.45),
        ("MSF 0.2% Unitary",     0.998,      np.pi / 2.0),
        ("MSF 0.5% Born",        0.995,      0.3),
        ("MSF 0.5% Hayes ds=2",  0.995,      2.0),
        ("MSF 0.5% ds=1.50",     0.995,      1.50),
        ("MSF 0.5% Unitary",     0.995,      np.pi / 2.0),
        ("MSF 1.0% ds=1.45",     0.990,      1.45),
        ("MSF 2.0% ds=1.45",     0.980,      1.45),
        ("MSF 2.0% Unitary",     0.980,      np.pi / 2.0),
        ("CVT #B1 1.75K Born",   1.75 / 2.1, 0.3),
        ("CVT #B1 1.75K ds=2.0", 1.75 / 2.1, 2.0),
        ("CVT #B1 1.75K Unit",   1.75 / 2.1, np.pi / 2.0),
        ("CVT #C1 1.65K ds=2.0", 1.65 / 2.1, 2.0),
        ("CVT #C1 1.65K Unit",   1.65 / 2.1, np.pi / 2.0),
    ]
    for tag, tcr, ds in eq_cases:
        r = eval_sctma_bridge(mWHs_hi, "B2u", 1, 1, 1, 1.0, 0.0, 1.0, tcr, ds)
        print(f"           {tag:21s}: n30=({r['n30'][0]:.2f},{r['n30'][1]:.2f},{r['n30'][2]:.2f}) "
              f"n20=({r['n20'][0]:.2f},{r['n20'][1]:.2f},{r['n20'][2]:.2f}) "
              f"dl30=({r['dl30'][0]:.3f},{r['dl30'][1]:.3f},{r['dl30'][2]:.3f}) | "
              f"N0={r['N0_frac']:.4f} C0.1={r['cv'][0.10]:.4f} C0.33={r['cv'][0.33]:.3f}")
        if tag == "MSF 0.5% Hayes ds=2":
            assert r["n30"][0] > 4.2 and r["n30"][2] > 5.0 and r["N0_frac"] < 1e-4
        if tag == "MSF 0.5% Unitary":
            assert r["n30"][0] > 2.8 and r["N0_frac"] > 0.06 and r["dl30"][2] < 0.015
        if tag == "MSF 1.0% ds=1.45":
            assert r["n30"][0] > 2.35 and r["n20"][0] < 1.85 and r["dl30"][2] < 0.015
        if tag == "MSF 2.0% ds=1.45":
            assert r["N0_frac"] > 0.045 and r["cv"][0.10] > 0.075 and r["dl30"][2] < 0.015
        if tag == "CVT #B1 1.75K ds=2.0":
            assert r["n30"][0] < 2.05 and r["n30"][1] < 1.65 and r["cv"][0.33] > 0.50
        if tag == "CVT #C1 1.65K Unit":
            assert 2.10 < r["n30"][2] < 2.20 and r["N0_frac"] > 0.42

    # (ii) Model C equal-band B2u check at MSF 0.5% & CVT #B1/#C1
    print("       (ii) Equal-band B2u (a=1, az=0) [Model C] check:")
    for tag, tcr, ds in [("MSF 0.5% Hayes ds=2", 0.995, 2.0), ("MSF 0.5% Unitary", 0.995, np.pi / 2.0),
                         ("MSF 1.0% ds=1.45", 0.990, 1.45), ("CVT #B1 1.75K Unit", 1.75 / 2.1, np.pi / 2.0)]:
        r = eval_sctma_bridge(mC_hi, "B2u", 1, 1, 1, 1.0, 0.0, 1.0, tcr, ds)
        print(f"           {tag:21s}: n30=({r['n30'][0]:.2f},{r['n30'][1]:.2f},{r['n30'][2]:.2f}) "
              f"n20=({r['n20'][0]:.2f},{r['n20'][1]:.2f},{r['n20'][2]:.2f}) "
              f"dl30=({r['dl30'][0]:.3f},{r['dl30'][1]:.3f},{r['dl30'][2]:.3f}) | "
              f"N0={r['N0_frac']:.4f} C0.1={r['cv'][0.10]:.4f} C0.33={r['cv'][0.33]:.3f}")
        if tag == "MSF 0.5% Unitary":
            assert r["n30"][0] > 2.8 and r["N0_frac"] > 0.06

    # (iii) Regime A CE2 & low-C B2u [WH_sym]: disorder monotonically INCREASES C_el(0.1Tc)/(gamma T)
    print("       (iii) Regime A B2u [WH_sym] under MSF & CVT disorder (C0.1 never decreases):")
    for cname, cx, cy, cz, a, az, rb, eta, c_clean in [
        ("CE2",   -0.808,  0.620, -0.268, 1.00, 0.376, 3.83, 1.00, 0.355),
        ("Low-C", -0.68,  -0.38,  -0.62,  0.47, 0.31,  1.98, 0.94, 0.228),
    ]:
        for tag, tcr, ds in [("MSF 0.5% ds=2.0", 0.995, 2.0), ("MSF 0.5% Unit", 0.995, np.pi / 2.0),
                             ("CVT #B1 ds=2.0", 1.75 / 2.1, 2.0), ("CVT #C1 Unit", 1.65 / 2.1, np.pi / 2.0)]:
            r = eval_sctma_bridge(mWHs_hi, "B2u", cx, cy, cz, a, az, rb, tcr, ds, eta_sc=eta)
            print(f"           {cname:5s} {tag:15s}: n30=({r['n30'][0]:.2f},{r['n30'][1]:.2f},{r['n30'][2]:.2f}) "
                  f"dl30=({r['dl30'][0]:.3f},{r['dl30'][1]:.3f},{r['dl30'][2]:.3f}) | "
                  f"N0={r['N0_frac']:.4f} C0.1={r['cv'][0.10]:.4f} C0.33={r['cv'][0.33]:.3f}")
            assert r["cv"][0.10] > c_clean

    # (iv) True off-plane nodal B2u [Model C] & Hosoi pseudo-nodal Au (b-axis 0.1) [Model C]: MSF #A1 vs CVT #B1/#C1
    print("       (iv) True off-plane B2u & Hosoi pseudo-nodal Au [Model C] across MSF #A1 -> CVT #B1/#C1:")
    for cname, ir, cx, cy, cz, a, az in [
        ("Off-plane B2u",  "B2u", 0.54, -0.41, -0.74, 0.15, 0.63),
        ("Pseudo-nodal Au", "Au", 1.00,  0.10,  1.00, 0.50, 0.00),
    ]:
        for tag, tcr, ds in [("Clean", 1.000, np.pi / 2.0), ("MSF 0.5% ds=2.0", 0.995, 2.0),
                             ("MSF 0.5% Unit", 0.995, np.pi / 2.0), ("CVT #B1 ds=2.0", 1.75 / 2.1, 2.0),
                             ("CVT #B1 Unit", 1.75 / 2.1, np.pi / 2.0), ("CVT #C1 Unit", 1.65 / 2.1, np.pi / 2.0)]:
            r = eval_sctma_bridge(mC_hi, ir, cx, cy, cz, a, az, 1.0, tcr, ds)
            print(f"           {cname:15s} {tag:15s}: n30=({r['n30'][0]:.2f},{r['n30'][1]:.2f},{r['n30'][2]:.2f}) "
                  f"dl30=({r['dl30'][0]:.3f},{r['dl30'][1]:.3f},{r['dl30'][2]:.3f}) | "
                  f"N0={r['N0_frac']:.4f} C0.1={r['cv'][0.10]:.4f} C0.33={r['cv'][0.33]:.3f}")
            if cname == "Pseudo-nodal Au" and tag == "MSF 0.5% Unit":
                assert r["n30"][2] > 3.0 and r["dl30"][2] < 0.012 and r["N0_frac"] > 0.07
            if cname == "Pseudo-nodal Au" and tag == "CVT #B1 Unit":
                assert r["n30"][2] < 2.20 and r["N0_frac"] > 0.40
            if cname == "Off-plane B2u" and tag == "MSF 0.5% ds=2.0":
                assert r["n30"][2] < 2.10 and r["cv"][0.10] < 0.055

    # =========================================================================
    # PART 5: ANISOTROPIC LONDON-DOPPLER SCALING IDENTITY (HOSOI vs HAYES 2026)
    # =========================================================================
    print("\n--- PART 5: EXACT LONDON-DOPPLER SCALING & HOSOI (JULY 2026) vs HAYES (NOV 2026) ---")
    h_star_ratio = 0.015
    Ha_star_mT = h_star_ratio * HC2_A * 1e3
    Hc_star_mT = h_star_ratio * HC2_C * 1e3
    EH_over_Dmin_100 = np.sqrt((0.100 / HC2_C) / h_star_ratio)
    gapped_area_frac = 1.0 - EH_over_Dmin_100**2
    Dmin_over_T_40mK_wc = 0.10 * 1.764 * 2.1 / 0.040
    Deff_R_over_T = (1.0 - EH_over_Dmin_100) * Dmin_over_T_40mK_wc
    print(f"  [5a] H_a*={Ha_star_mT:.1f} mT -> H_c*=(Hc2^c/Hc2^a)*H_a*={Hc_star_mT:.1f} mT; "
          f"at 100 mT || c: E_H^(b)/D_min={EH_over_Dmin_100:.4f}, gapped area={100*gapped_area_frac:.1f}%, Delta_eff(R)/T={Deff_R_over_T:.2f}")
    assert abs(Hc_star_mT - 247.5) < 0.2 and abs(EH_over_Dmin_100 - 0.6356) < 0.002 and gapped_area_frac > 0.59

    for mname, mesh, mhi in [("C", mC_med, mC_hi), ("WH_sym", mWHs_med, mWHs_hi)]:
        wn = mesh["wn"]
        vF = np.stack([mesh["vx"], mesh["vy"], mesh["vz"]], axis=-1)
        mask_b = (np.abs(mesh["pts"][:, 0]) < 0.2) & (np.abs(np.sin(mesh["pts"][:, 2] / 2.0)) < 0.2)
        vy_node = float(np.max(np.abs(mesh["vy"][mask_b])))
        vy_rms = float(np.sqrt(np.dot(wn, mesh["vy"] ** 2)))
        dx, dy, dz = eval_d_fast(mesh, "B2u", 1, 1, 1, 1.0, 0.0)
        d2 = dx * dx + dy * dy + dz * dz
        Om = np.sqrt(d2 / np.dot(wn, d2))
        d_b2u = kogan_gap_T(0.019, float(np.dot(wn, Om * Om * np.log(np.maximum(Om, 1e-30)))), float(np.dot(wn, Om**4))) * Om
        D0 = float(np.max(d_b2u))
        d_pseudo = np.sqrt(d_b2u**2 + (0.10 * D0) ** 2)
        a_cal = 0.10 / (np.sqrt(h_star_ratio) * (vy_node / vy_rms))
        kc_true = kappa_doppler(d_b2u, wn, mesh["vx"] ** 2, vF, 0.100, [0, 0, 1], 0.019, mode="aniso_gl", a_doppler=a_cal, Nr=5, Npsi=5, Nw=8)
        kc_pseu = kappa_doppler(d_pseudo, wn, mesh["vx"] ** 2, vF, 0.100, [0, 0, 1], 0.019, mode="aniso_gl", a_doppler=a_cal, Nr=5, Npsi=5, Nw=8)
        supp = kc_true / kc_pseu
        ns_au_p, _, _, _, _ = eval_lambda_thermo(mhi, "Au", 1.0, 0.1, 1.0, 0.5, 0.0)
        print(f"  [5b] Calibrated {mname:6s} (a_cal={a_cal:.4f}): kc_true={kc_true:.2e}, kc_pseudo={kc_pseu:.2e} "
              f"(supp={supp:.0f}x) | equal-band pseudo-b Au n=({ns_au_p[0]:.2f},{ns_au_p[1]:.2f},{ns_au_p[2]:.2f})")
        assert supp > 100.0 and ns_au_p[0] > 2.5 and ns_au_p[2] > 4.0

    # =========================================================================
    # PART 6: NMR W-TERM & LEGGETT BOUNDS, ULTRASOUND GL SHEAR, & JOSEPHSON AUDIT
    # =========================================================================
    print("\n--- PART 6: NMR f-WAVE / LEGGETT, ULTRASOUND GL SHEAR, & JOSEPHSON AUDIT ---")
    for mname, mesh in [("C", mC_hi), ("WH_sym", mWHs_hi)]:
        wn = mesh["wn"]
        w2 = float(np.dot(wn, mesh["W"] ** 2))
        x2 = float(np.dot(wn, mesh["fx2"] ** 2))
        def fb_of_cy(cy):
            dx, dy, dz = eval_d_fast(mesh, "B2u", 1.0, cy, 1.0, 1.0, 0.0)
            return float(np.dot(wn, dy * dy / np.maximum(dx * dx + dy * dy + dz * dz, 1e-30)))
        cy_02 = brentq(lambda c: fb_of_cy(c) - 0.020, 0.01, 5.0)
        cy_10 = brentq(lambda c: fb_of_cy(c) - 0.100, 0.01, 5.0)
        print(f"  [6a] {mname:6s}: <W^2>={w2:.4f} vs <sin^2 kx>={x2:.4f} ({x2/w2:.2f}x); "
              f"B2u(a=1,az=0): f_b=0.020 -> cy={cy_02:.3f}, f_b=0.100 -> cy={cy_10:.3f}")
        assert x2 / w2 > 7.0 and cy_02 > 0.25 and cy_10 > 0.90

    R_a = 27.3
    dchi_a_exp = 0.13
    fa_min_leggett = dchi_a_exp / (R_a - dchi_a_exp * (R_a - 1.0))
    dchi_a_if_fa035 = (R_a * 0.35) / (1.0 + (R_a - 1.0) * 0.35)
    print(f"  [6b] Leggett FL (R_a={R_a}): dchi_a/chi_Na=0.13 -> bare f_a>={fa_min_leggett:.5f}; "
          f"if f_a=0.35 & no VV, dchi_a/chi_Na={dchi_a_if_fa035:.3f}")
    assert abs(fa_min_leggett - 0.00544) < 1e-4 and dchi_a_if_fa035 > 0.90

    c33 = 89.5e9
    dc33 = 4.4e-5 * c33
    print("  [6c] Ultrasound GL shear bounds |g_sh/g_3|*sqrt(b/b_sh) (Theuss 2024):")
    for lbl, c_sh in [("c44 (Au+B3u, B1u+B2u)", 27.5e9),
                      ("c55 (Au+B2u, B1u+B3u)", 51.5e9),
                      ("c66 (Au+B1u, B2u+B3u)", 29.0e9)]:
        b_mean = float(np.sqrt(0.19e-6 * c_sh / dc33))
        b_max = float(np.sqrt(0.41e-6 * c_sh / dc33))
        print(f"       {lbl:24s}: < {b_mean:.4f} (0.19 ppm mean) / < {b_max:.4f} (0.41 ppm max)")
        assert b_mean < 0.051 and b_max < 0.075

    chars = {
        "Au":  {"Mx": -1, "My": -1, "Mz": -1, "C2z": +1},
        "B1u": {"Mx": +1, "My": +1, "Mz": -1, "C2z": +1},
        "B2u": {"Mx": +1, "My": -1, "Mz": +1, "C2z": -1},
        "B3u": {"Mx": -1, "My": +1, "Mz": +1, "C2z": -1},
    }
    allowed_001 = [ir for ir, c in chars.items() if c["Mx"] == 1 and c["My"] == 1 and c["C2z"] == 1]
    allowed_1m10 = [ir for ir, c in chars.items() if c["Mz"] == 1]
    allowed_0m11 = [ir for ir, c in chars.items() if c["Mx"] == 1]
    joint_josephson = [ir for ir in chars if (ir in allowed_001) and (ir not in allowed_1m10) and (ir not in allowed_0m11)]
    print(f"  [6d] Josephson selection rules: (001)={allowed_001}, (1-10)={allowed_1m10}, (0-11)={allowed_0m11}, joint={joint_josephson}")
    assert allowed_001 == ["B1u"] and allowed_1m10 == ["B2u", "B3u"] and allowed_0m11 == ["B1u", "B2u"] and joint_josephson == []

    print("\n" + "=" * 80)
    print(f"ALL VERIFICATIONS PASSED in {time.time() - t_start:.1f}s.")
    print("=" * 80)


if __name__ == "__main__":
    main()
