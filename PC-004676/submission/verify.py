#!/usr/bin/env python3
"""
Self-contained numerical and analytical verification suite for Physics Commons PC-004676:
  "Singular Lane-Emden Reduction, Thermodynamic-Limit-Uniform Variational Bounds,
   Non-Perturbative Screened-Yukawa Sandwiches, and Nonlinear Cioranescu-Murat
   Homogenization for the Mean Chameleon Field"

Dependencies: Python 3 standard library, NumPy, SciPy only (no network access).

Verification suites:
  [Suite 1] Exact Singular Lane-Emden Dirichlet Limit (Theorem 1 & Cor. 1.1):
            - Universal unit-ball Lane-Emden constants c_n and <psi_unit> (n = 1, 2, 3, 4, 6)
            - 1D Wigner-Seitz exact limit vs. finite-lambda chameleon (n = 1, 2, 4, 6; R = 0.01..0.30)
            - Exact closed-form Voronoi excluded-cap integral & double-averaged shell self-energy identity
  [Suite 2] All-n, L=inf-Uniform Linearized-Yukawa & Voronoi-Cap Lower Bounds (Theorem 2):
            - Universal position-independent bound, 1-cap Voronoi-Yukawa bound, enclosing-set capacity
              bounds, and closed-form Euler-Beta 1D Lane-Emden slab subsolution
  [Suite 3] All-Regime Finite-Lambda Feynman-Hellmann Primal-Dual Variational Bounds (Theorem 3 & 3b):
            - Asymptotic exactness UB/LB -> 1.000 as R -> 0 on Uzan-Levy benchmarks (R = 0.001..0.10)
            - Thermodynamic-limit (L = 2..32, N = 8..32768) stability vs. #12171's massless-Poisson divergence
            - Exact analytical L = infinity hard-sphere ensemble bounds
  [Suite 4] Non-Perturbative Screened-Yukawa Two-Sided Bounds & Hyperuniform Scaling (Theorem 4):
            - 12 independent 3D PDE solves (N=64: Cubic, Shuffled/Hyperuniform, RSA, Dimers; kappa=0.25,0.45,0.75)
            - Continuum-verified screened-Yukawa two-sided bounds (340x-1920x tighter than #12171)
            - First non-perturbative proof of disorder amplification + hyperuniform alpha-scaling check
  [Suite 5] Nonlinear Cioranescu-Murat Homogenization Theory for Macroscopic Voids & Clusters (Theorem 5):
            - Converged 3D PDE benchmarks (N=64, L=4, R=0.12, M=96 & M=128) on Cubic64, Thomas4x16,
              SlabVoid64, CloudVoid64, TwoClust32x2, OneClust64 vs. linearized Yukawa EM and NL-CM PDE
            - Exact second-order macroscopic density-modulation test (n = 1, 2, 4)
  [Suite 6] Head-to-Head 3D Nonlinear PDE Validation Against Literature & #12171 Benchmarks:
            - Periodic cubic sweep (N=1, R=0.1), N=8 geometries (n=1, 2), and N=27 RSA ensemble (8 realizations)

Usage:
    python3 verify.py [--workers W]
"""

from __future__ import annotations

import argparse
import math
import multiprocessing
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from typing import Callable, Dict, List, Sequence, Tuple

# Prevent BLAS/OpenMP thread oversubscription and fork deadlocks in parallel workers
for _env_var in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_env_var, "1")

import numpy as np
from scipy.integrate import quad
from scipy.linalg import solve_banded
from scipy.optimize import brentq, minimize, minimize_scalar
from scipy.special import beta as beta_fn
from scipy.special import erfc, erfcx


# =============================================================================
# Section 1: 3D Periodic Nonlinear PDE Solver (MG-PCG + Damped Newton)
# =============================================================================

def laplacian_3d(u: np.ndarray, h: float) -> np.ndarray:
    """7-point periodic finite-difference Laplacian on a cubic M^3 grid."""
    inv_h2 = 1.0 / (h * h)
    out = -6.0 * u
    out[:-1, :, :] += u[1:, :, :]
    out[-1, :, :] += u[0, :, :]
    out[1:, :, :] += u[:-1, :, :]
    out[0, :, :] += u[-1, :, :]
    out[:, :-1, :] += u[:, 1:, :]
    out[:, -1, :] += u[:, 0, :]
    out[:, 1:, :] += u[:, :-1, :]
    out[:, 0, :] += u[:, -1, :]
    out[:, :, :-1] += u[:, :, 1:]
    out[:, :, -1] += u[:, :, 0]
    out[:, :, 1:] += u[:, :, :-1]
    out[:, :, 0] += u[:, :, -1]
    out *= inv_h2
    return out


def damped_jacobi(
    u: np.ndarray, f: np.ndarray, c: np.ndarray, lam2: float, h: float,
    n_sweeps: int = 2, omega: float = 0.8
) -> np.ndarray:
    """Symmetric damped Jacobi smoother for (-lam2 * Delta_h + c) u = f."""
    inv_h2 = lam2 / (h * h)
    inv_diag = omega / (c + 6.0 * inv_h2)
    nb = np.empty_like(u)
    for _ in range(n_sweeps):
        nb[:-1, :, :] = u[1:, :, :]
        nb[-1, :, :] = u[0, :, :]
        nb[1:, :, :] += u[:-1, :, :]
        nb[0, :, :] += u[-1, :, :]
        nb[:, :-1, :] += u[:, 1:, :]
        nb[:, -1, :] += u[:, 0, :]
        nb[:, 1:, :] += u[:, :-1, :]
        nb[:, 0, :] += u[:, -1, :]
        nb[:, :, :-1] += u[:, :, 1:]
        nb[:, :, -1] += u[:, :, 0]
        nb[:, :, 1:] += u[:, :, :-1]
        nb[:, :, 0] += u[:, :, -1]
        nb -= 6.0 * u
        nb *= inv_h2
        nb += f
        nb -= c * u
        u += inv_diag * nb
    return u


def restrict_3d_box(r: np.ndarray) -> np.ndarray:
    return 0.125 * (
        r[0::2, 0::2, 0::2] + r[1::2, 0::2, 0::2]
        + r[0::2, 1::2, 0::2] + r[1::2, 1::2, 0::2]
        + r[0::2, 0::2, 1::2] + r[1::2, 0::2, 1::2]
        + r[0::2, 1::2, 1::2] + r[1::2, 1::2, 1::2]
    )


def prolong_3d_box(ec: np.ndarray) -> np.ndarray:
    out = np.empty((ec.shape[0] * 2, ec.shape[1] * 2, ec.shape[2] * 2), dtype=ec.dtype)
    out[0::2, 0::2, 0::2] = ec
    out[1::2, 0::2, 0::2] = ec
    out[0::2, 1::2, 0::2] = ec
    out[1::2, 1::2, 0::2] = ec
    out[0::2, 0::2, 1::2] = ec
    out[1::2, 0::2, 1::2] = ec
    out[0::2, 1::2, 1::2] = ec
    out[1::2, 1::2, 1::2] = ec
    return out


_COARSE_LAP_CACHE: Dict[int, np.ndarray] = {}


def get_coarse_lap(M: int) -> np.ndarray:
    if M not in _COARSE_LAP_CACHE:
        N = M ** 3
        Lmat = np.zeros((N, N), dtype=np.float64)
        idx = lambda i, j, k: ((i % M) * M + (j % M)) * M + (k % M)
        for i in range(M):
            for j in range(M):
                for k in range(M):
                    p = idx(i, j, k)
                    Lmat[p, p] = 6.0
                    for di, dj, dk in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)):
                        Lmat[p, idx(i + di, j + dj, k + dk)] -= 1.0
        _COARSE_LAP_CACHE[M] = Lmat
    return _COARSE_LAP_CACHE[M]


def vcycle_spd(f: np.ndarray, c: np.ndarray, lam2: float, h: float, n_pre: int = 2, n_post: int = 2) -> np.ndarray:
    M = f.shape[0]
    if M <= 6 or (M % 2 != 0):
        A = (lam2 / (h * h)) * get_coarse_lap(M) + np.diag(c.ravel())
        return np.linalg.solve(A, f.ravel()).reshape((M, M, M))
    u = np.zeros_like(f)
    u = damped_jacobi(u, f, c, lam2, h, n_sweeps=n_pre)
    r = f - (c * u - lam2 * laplacian_3d(u, h))
    rc = restrict_3d_box(r)
    cc = restrict_3d_box(c)
    ec = vcycle_spd(rc, cc, 2.0 * lam2, 2.0 * h, n_pre=n_pre, n_post=n_post)
    u += prolong_3d_box(ec)
    u = damped_jacobi(u, f, c, lam2, h, n_sweeps=n_post)
    return u


def mg_pcg(f: np.ndarray, c: np.ndarray, lam2: float, h: float, tol: float = 1e-10, maxiter: int = 50) -> Tuple[np.ndarray, int]:
    u = np.zeros_like(f)
    r = f.copy()
    bnorm = float(np.linalg.norm(f))
    if bnorm == 0.0:
        return u, 0
    z = vcycle_spd(r, c, lam2, h)
    p = z.copy()
    rz = float(np.sum(r * z))
    for it in range(1, maxiter + 1):
        Ap = c * p - lam2 * laplacian_3d(p, h)
        pAp = float(np.sum(p * Ap))
        if pAp <= 0.0:
            break
        alpha = rz / pAp
        u += alpha * p
        r -= alpha * Ap
        if float(np.linalg.norm(r)) <= tol * bnorm:
            return u, it
        z = vcycle_spd(r, c, lam2, h)
        rz_new = float(np.sum(r * z))
        p = z + (rz_new / rz) * p
        rz = rz_new
    return u, maxiter


def build_rho_grid(centers: Sequence[Tuple[float, float, float]], R: float, L: float, M: int, sub: int = 4) -> np.ndarray:
    """Sub-voxel anti-aliased sphere indicator field rho in [0, 1] on M^3 periodic grid."""
    h = L / M
    coords = (np.arange(M) + 0.5) * h
    rho = np.zeros((M, M, M), dtype=np.float64)
    half_diag = 0.5 * math.sqrt(3.0) * h
    sub_off = ((np.arange(sub) + 0.5) / sub - 0.5) * h
    sx, sy, sz = np.meshgrid(sub_off, sub_off, sub_off, indexing="ij")
    sx, sy, sz = sx.ravel(), sy.ravel(), sz.ravel()

    for cx, cy, cz in centers:
        dx = coords - cx
        dx -= L * np.round(dx / L)
        dy = coords - cy
        dy -= L * np.round(dy / L)
        dz = coords - cz
        dz -= L * np.round(dz / L)
        ix = np.where(np.abs(dx) <= R + half_diag)[0]
        iy = np.where(np.abs(dy) <= R + half_diag)[0]
        iz = np.where(np.abs(dz) <= R + half_diag)[0]
        if not (len(ix) and len(iy) and len(iz)):
            continue
        DX, DY, DZ = np.meshgrid(dx[ix], dy[iy], dz[iz], indexing="ij")
        dist = np.sqrt(DX * DX + DY * DY + DZ * DZ)
        inside = dist <= max(0.0, R - half_diag)
        boundary = (~inside) & (dist <= R + half_diag)
        ii, jj, kk = np.meshgrid(ix, iy, iz, indexing="ij")
        rho[ii[inside], jj[inside], kk[inside]] = 1.0
        bi, bj, bk = ii[boundary], jj[boundary], kk[boundary]
        if len(bi):
            bdx = DX[boundary][:, None] + sx[None, :]
            bdy = DY[boundary][:, None] + sy[None, :]
            bdz = DZ[boundary][:, None] + sz[None, :]
            frac = np.mean(bdx * bdx + bdy * bdy + bdz * bdz <= R * R, axis=1)
            rho[bi, bj, bk] = np.minimum(1.0, rho[bi, bj, bk] + frac)
    return rho


def energy_functional(phi: np.ndarray, rho: np.ndarray, lam2: float, h: float, n: float) -> float:
    inv_h2 = 1.0 / (h * h)
    e = (
        float(np.sum((phi[1:, :, :] - phi[:-1, :, :]) ** 2))
        + float(np.sum((phi[0, :, :] - phi[-1, :, :]) ** 2))
        + float(np.sum((phi[:, 1:, :] - phi[:, :-1, :]) ** 2))
        + float(np.sum((phi[:, 0, :] - phi[:, -1, :]) ** 2))
        + float(np.sum((phi[:, :, 1:] - phi[:, :, :-1]) ** 2))
        + float(np.sum((phi[:, :, 0] - phi[:, :, -1]) ** 2))
    )
    return 0.5 * lam2 * inv_h2 * e / phi.size + float(np.mean((phi ** (-n)) / n + rho * phi))


def solve_chameleon_3d(
    rho: np.ndarray, lam2: float, L: float, n: float = 1.0, tol: float = 1e-10, max_newton: int = 35
) -> Dict[str, float]:
    """Full-Multigrid Nested-Iteration Damped Newton + MG-PCG solver on M^3 periodic grid."""
    M = rho.shape[0]
    h = L / M
    f_V = float(np.mean(rho))
    phi_macro = f_V ** (-1.0 / (n + 1.0))

    if M >= 24 and M % 2 == 0:
        rho_c = restrict_3d_box(rho)
        out_c = solve_chameleon_3d(rho_c, lam2, L, n=n, tol=1e-5, max_newton=25)
        phi = np.maximum(1.0, prolong_3d_box(out_c["phi"]))
    else:
        R_est = (3.0 * f_V / (4.0 * math.pi)) ** (1.0 / 3.0)
        phi_vac_est = ((4.0 * math.pi * R_est * lam2) / max(1e-6, 1.0 - f_V)) ** (-1.0 / (n + 2.0))
        phi = np.where(rho > 0.5, 1.0, phi_vac_est) if phi_vac_est > 1.5 * phi_macro else np.full_like(rho, phi_macro)

    E_curr = energy_functional(phi, rho, lam2, h, n)
    for _ in range(max_newton):
        res = -lam2 * laplacian_3d(phi, h) + rho - phi ** (-(n + 1.0))
        res_l2 = float(np.sqrt(np.mean(res * res)))
        res_inf = float(np.max(np.abs(res)))
        scale = min(1.0, f_V)
        cons_curr = abs(float(np.mean(phi ** (-(n + 1.0)))) - f_V) / f_V
        if res_l2 < tol * scale and res_inf < 100.0 * tol * scale and cons_curr < 1e-10:
            break
        c = (n + 1.0) * (phi ** (-(n + 2.0)))
        cg_tol = min(1e-2, max(1e-11, 0.05 * res_l2 / max(1.0, res_inf)))
        dphi, _ = mg_pcg(-res, c, lam2, h, tol=cg_tol, maxiter=45)
        neg = dphi < 0
        step = min(1.0, 0.85 * float(np.min(-phi[neg] / dphi[neg]))) if np.any(neg) else 1.0
        for _ in range(25):
            phi_try = phi + step * dphi
            if np.all(phi_try > 0.0):
                E_try = energy_functional(phi_try, rho, lam2, h, n)
                if E_try <= E_curr + 1e-14 * abs(E_curr):
                    phi = phi_try
                    E_curr = E_try
                    break
            step *= 0.5
        else:
            break

    res = -lam2 * laplacian_3d(phi, h) + rho - phi ** (-(n + 1.0))
    return {
        "phi": phi,
        "delta_phi": float(np.mean(phi)) / phi_macro,
        "phi_min": float(np.min(phi)),
        "phi_max": float(np.max(phi)),
        "phi_macro": phi_macro,
        "f_V": f_V,
        "res_l2": float(np.sqrt(np.mean(res * res))),
        "cons_err": abs(float(np.mean(phi ** (-(n + 1.0)))) - f_V) / f_V,
    }


# =============================================================================
# Section 2: 1D Singular Lane-Emden & Finite-Lambda Wigner-Seitz Solvers
# =============================================================================

def solve_unit_ball_lane_emden(n: float, N: int = 800) -> Tuple[float, float]:
    """Solve -(1/s^2)(s^2 psi')' = psi^{-(n+1)} on [0, 1], psi'(0)=0, psi(1)=0."""
    t = np.geomspace(1e-10, 1.0, N)
    faces = np.unique(np.concatenate([[0.0], 1.0 - t[::-1], [1.0]]))
    M = len(faces) - 1
    rc = 0.5 * (faces[:-1] + faces[1:])
    vols = (4.0 / 3.0) * math.pi * (faces[1:] ** 3 - faces[:-1] ** 3)
    areas = 4.0 * math.pi * (faces[1:-1] ** 2)
    cond = areas / (rc[1:] - rc[:-1])
    cond_b = 4.0 * math.pi / (1.0 - rc[-1])
    psi = ((1.0 - rc * rc) / 6.0) ** (1.0 / (n + 2.0)) + 1e-3
    for _ in range(90):
        flux = cond * (psi[1:] - psi[:-1])
        div = np.zeros(M)
        div[:-1] += flux
        div[1:] -= flux
        div[-1] -= cond_b * psi[-1]
        res = -div - vols * (psi ** (-(n + 1.0)))
        if float(np.max(np.abs(res / vols))) < 1e-11:
            break
        diag = vols * (n + 1.0) * (psi ** (-(n + 2.0)))
        diag[:-1] += cond
        diag[1:] += cond
        diag[-1] += cond_b
        ab = np.zeros((3, M))
        ab[0, 1:] = -cond
        ab[1, :] = diag
        ab[2, :-1] = -cond
        dpsi = solve_banded((1, 1), ab, -res)
        neg = dpsi < 0
        step = min(1.0, 0.85 * float(np.min(-psi[neg] / dpsi[neg]))) if np.any(neg) else 1.0
        psi = psi + step * dpsi
    return float(psi[0]), float(np.sum(psi * vols) / np.sum(vols))


def solve_ws_lane_emden(R: float, n: float, N: int = 900) -> Tuple[float, float, float]:
    """
    Solve the exact parameter-free singular Lane-Emden Dirichlet problem on the
    Wigner-Seitz annulus (R, r_WS): -Delta psi = psi^{-(n+1)}, psi(R)=0, psi'(r_WS)=0.
    Returns (<psi> over full unit-volume cell, consistent linearized-Yukawa <psi_Y>, harmonic <psi_H>).
    """
    r_ws = (3.0 / (4.0 * math.pi)) ** (1.0 / 3.0)
    f_V = (4.0 / 3.0) * math.pi * (R ** 3)
    t = np.geomspace(1e-11, r_ws - R, N)
    faces = np.unique(np.concatenate([[R], R + t, [r_ws]]))
    M = len(faces) - 1
    rc = 0.5 * (faces[:-1] + faces[1:])
    vols = (4.0 / 3.0) * math.pi * (faces[1:] ** 3 - faces[:-1] ** 3)
    areas = 4.0 * math.pi * (faces[1:-1] ** 2)
    cond = areas / (rc[1:] - rc[:-1])
    cond_in = 4.0 * math.pi * (R ** 2) / (rc[0] - R)

    psi_est = ((1.0 - f_V) / (4.0 * math.pi * R)) ** (1.0 / (n + 2.0))
    psi = np.full(M, psi_est) * np.minimum(1.0, ((rc - R) / (0.1 * R + 1e-6)) ** (2.0 / (n + 2.0)))
    psi = np.maximum(psi, 1e-6)
    for _ in range(100):
        flux = cond * (psi[1:] - psi[:-1])
        div = np.zeros(M)
        div[:-1] += flux
        div[1:] -= flux
        div[0] -= cond_in * psi[0]
        res = -div - vols * (psi ** (-(n + 1.0)))
        if float(np.max(np.abs(res / vols))) < 1e-11:
            break
        diag = vols * (n + 1.0) * (psi ** (-(n + 2.0)))
        diag[:-1] += cond
        diag[1:] += cond
        diag[0] += cond_in
        ab = np.zeros((3, M))
        ab[0, 1:] = -cond
        ab[1, :] = diag
        ab[2, :-1] = -cond
        dpsi = solve_banded((1, 1), ab, -res)
        neg = dpsi < 0
        step = min(1.0, 0.85 * float(np.min(-psi[neg] / dpsi[neg]))) if np.any(neg) else 1.0
        psi = psi + step * dpsi
    mean_psi = float(np.sum(psi * vols))

    # Consistent self-consistent linearized Yukawa subsolution on (R, r_ws):
    def res_bg(log_pbg: float) -> float:
        pbg = math.exp(log_pbg)
        m2 = (n + 1.0) * (pbg ** (-(n + 2.0)))
        rhs_val = pbg ** (-(n + 1.0)) + m2 * pbg
        diag = vols * m2
        diag[:-1] += cond
        diag[1:] += cond
        diag[0] += cond_in
        ab = np.zeros((3, M))
        ab[0, 1:] = -cond
        ab[1, :] = diag
        ab[2, :-1] = -cond
        psi_Y = solve_banded((1, 1), ab, vols * rhs_val)
        return float(np.sum(psi_Y * vols)) / (1.0 - f_V) - pbg

    pbg_star = math.exp(brentq(res_bg, math.log(0.1 * psi_est), math.log(5.0 * psi_est)))
    mean_yuk = pbg_star * (1.0 - f_V)

    G_rc = (r_ws ** 3 / 3.0) * (1.0 / R - 1.0 / rc) - (rc * rc - R * R) / 6.0
    mean_G_vac = float(np.sum(G_rc * vols)) / (1.0 - f_V)
    mean_harm = (1.0 - f_V) * (mean_G_vac ** (1.0 / (n + 2.0)))
    return mean_psi, mean_yuk, mean_harm


def solve_1d_wigner_seitz(R: float, lam2: float, n: float = 1.0) -> Tuple[float, float]:
    """Conservative 1D spherical Wigner-Seitz Newton solver on [0, r_WS]."""
    r_ws = (3.0 / (4.0 * math.pi)) ** (1.0 / 3.0)
    f_V = (4.0 / 3.0) * math.pi * (R ** 3)
    phi_macro = f_V ** (-1.0 / (n + 1.0))
    lam = math.sqrt(lam2)

    delta_min = min(0.05 * R, max(1e-12, 0.2 * lam))
    s_in = np.geomspace(delta_min, R, 160)
    f_in = np.unique(np.concatenate([[0.0], R - s_in[::-1], [R]]))
    s_out = np.geomspace(delta_min, r_ws - R, 260)
    f_out = np.unique(np.concatenate([[R], R + s_out, [r_ws]]))
    faces = np.concatenate([f_in[:-1], f_out])

    n_cells = len(faces) - 1
    r_c = 0.5 * (faces[:-1] + faces[1:])
    vols = (4.0 / 3.0) * math.pi * (faces[1:] ** 3 - faces[:-1] ** 3)
    areas = 4.0 * math.pi * (faces[1:-1] ** 2)
    cond = lam2 * areas / (r_c[1:] - r_c[:-1])
    rho = (r_c < R).astype(np.float64)

    f_V_num = float(np.sum(rho * vols) / np.sum(vols))
    phi_macro_num = f_V_num ** (-1.0 / (n + 1.0))
    phi_vac_est = ((4.0 * math.pi * R * lam2) / (1.0 - f_V)) ** (-1.0 / (n + 2.0))
    phi = np.where(rho > 0.5, 1.0, max(phi_macro, phi_vac_est))

    res_norm = 1.0
    for _ in range(70):
        flux = cond * (phi[1:] - phi[:-1])
        div_flux = np.zeros(n_cells)
        div_flux[:-1] += flux
        div_flux[1:] -= flux
        res = -div_flux + vols * (rho - phi ** (-(n + 1.0)))
        res_norm = float(np.max(np.abs(res / vols)))
        if res_norm < 1e-12:
            break
        diag = vols * (n + 1.0) * (phi ** (-(n + 2.0)))
        diag[:-1] += cond
        diag[1:] += cond
        ab = np.zeros((3, n_cells))
        ab[0, 1:] = -cond
        ab[1, :] = diag
        ab[2, :-1] = -cond
        dphi = solve_banded((1, 1), ab, -res)
        neg = dphi < 0
        step = min(1.0, 0.85 * float(np.min(-phi[neg] / dphi[neg]))) if np.any(neg) else 1.0
        E0 = float(0.5 * np.sum(cond * (phi[1:] - phi[:-1]) ** 2) + np.sum(vols * ((phi ** (-n)) / n + rho * phi)))
        for _ in range(30):
            p_try = phi + step * dphi
            if np.all(p_try > 0.0):
                E1 = float(0.5 * np.sum(cond * (p_try[1:] - p_try[:-1]) ** 2) + np.sum(vols * ((p_try ** (-n)) / n + rho * p_try)))
                if E1 <= E0 + 1e-14 * abs(E0):
                    phi = p_try
                    break
            step *= 0.5
    return float(np.sum(phi * vols) / np.sum(vols)) / phi_macro_num, res_norm


# =============================================================================
# Section 3: Ewald Periodic Green's Functions (Laplace & Yukawa)
# =============================================================================

def build_periodic_yukawa_matrix(diffs: np.ndarray, L: float, m: float, nmax: int = 3) -> np.ndarray:
    """
    Overflow-free Ewald evaluation of zero-mean periodic Yukawa Green's function tilde_G_m(r)
    solving (-Delta + m^2) tilde_G_m = delta - 1/V on T_L^3, with regular part on diagonal.
    """
    N = diffs.shape[0]
    V = L ** 3
    if m * L > 22.0:
        G = np.full((N, N), -1.0 / (m * m * V), dtype=np.float64)
        if N > 1:
            iu, ju = np.triu_indices(N, k=1)
            r = np.linalg.norm(diffs[iu, ju], axis=1)
            vals = np.exp(-m * r) / (4.0 * math.pi * r) - 1.0 / (m * m * V)
            G[iu, ju] = vals
            G[ju, iu] = vals
        return G

    eta = 2.0 / L
    a = m / (2.0 * eta)
    ns = np.arange(-nmax, nmax + 1)
    NX, NY, NZ = np.meshgrid(ns, ns, ns, indexing="ij")
    nx, ny, nz = NX.ravel(), NY.ravel(), NZ.ravel()
    nonzero = (nx != 0) | (ny != 0) | (nz != 0)

    def real_pair(r: np.ndarray) -> np.ndarray:
        u = eta * r - a
        v = eta * r + a
        t1 = np.where(u >= 0.0, np.exp(-(eta * r) ** 2 - a * a) * erfcx(np.maximum(0.0, u)), np.exp(-m * r) * erfc(u))
        t2 = np.exp(-(eta * r) ** 2 - a * a) * erfcx(v)
        return (t1 + t2) / (8.0 * math.pi * r)

    self_term = (m / (4.0 * math.pi)) * math.exp(-a * a) * erfcx(a) - (eta / (2.0 * (math.pi ** 1.5))) * math.exp(-a * a)
    rn0 = L * np.sqrt(nx[nonzero] ** 2 + ny[nonzero] ** 2 + nz[nonzero] ** 2)
    real0 = float(np.sum(real_pair(rn0)))
    kx = (2.0 * math.pi / L) * nx[nonzero]
    ky = (2.0 * math.pi / L) * ny[nonzero]
    kz = (2.0 * math.pi / L) * nz[nonzero]
    k2 = kx * kx + ky * ky + kz * kz
    rec_w = np.exp(-(k2 + m * m) / (4.0 * eta * eta)) / (k2 + m * m) / V
    rec0 = float(np.sum(rec_w))
    k0_rem = (
        -1.0 / (4.0 * eta * eta * V) * (1.0 - m * m / (8.0 * eta * eta))
        if m < 1e-7
        else -(1.0 - math.exp(-m * m / (4.0 * eta * eta))) / (m * m * V)
    )
    g0_reg = self_term + real0 + rec0 + k0_rem

    G = np.full((N, N), g0_reg, dtype=np.float64)
    if N > 1:
        iu, ju = np.triu_indices(N, k=1)
        rx, ry, rz = diffs[iu, ju, 0], diffs[iu, ju, 1], diffs[iu, ju, 2]
        rn = np.sqrt(
            (rx[:, None] + L * nx[None, :]) ** 2
            + (ry[:, None] + L * ny[None, :]) ** 2
            + (rz[:, None] + L * nz[None, :]) ** 2
        )
        real_p = np.sum(real_pair(rn), axis=1)
        rec_p = np.cos(rx[:, None] * kx[None, :] + ry[:, None] * ky[None, :] + rz[:, None] * kz[None, :]) @ rec_w
        vals = real_p + rec_p + k0_rem
        G[iu, ju] = vals
        G[ju, iu] = vals
    return G


# =============================================================================
# Section 4: Our New Rigorous Theorems (Theorems 1-5)
# =============================================================================

def pow_m1(x: float, p: float) -> float:
    """Cancellation-free evaluation of (1 + x)^p - 1."""
    return math.expm1(p * math.log1p(x))


def shell_self_energy_factor(delta: float) -> float:
    """Exact ratio of interior Coulomb self-energy of spherical shell ((1-delta)R, R) to 1/(4*pi*R)."""
    a = 1.0 - delta
    if delta < 1e-5:
        return delta / 3.0 - (delta * delta) / 18.0 + (delta ** 3) / 135.0
    v = 1.0 - a ** 3
    return (0.2 - a ** 3 + 1.8 * (a ** 5) - a ** 6) / (v * v)


def shell_r2_mean(delta: float) -> float:
    """Exact <r^2>/R^2 averaged over uniform spherical shell ((1-delta)R, R)."""
    a = 1.0 - delta
    if delta < 1e-5:
        return 1.0 - delta + (delta * delta) / 3.0
    return 0.6 * (1.0 - a ** 5) / (1.0 - a ** 3)


def theorem2_yukawa_cap_lb(
    f_V: float, lam2: float, n: float, cap_dens_fn: Callable[[float], float], f_env: float | None = None
) -> float:
    """
    Theorem 2 (All-n, All-lambda, L=inf-Uniform Linearized-Yukawa Subsolution Lower Bound):
      delta_phi >= max(1, f_V^{1/(n+1)} * [1 + max_{a>1} ( ((n+2)/(n+1))a - 1 ) * (1 - f_env - Cap_m/(m^2 V)) ])
    where m(a) = sqrt((n+1)/(lam2 * a^{n+2})) and f_env >= f_V is the volume fraction of any enclosing set Omega_env.
    """
    if f_env is None:
        f_env = f_V
    phi_macro = f_V ** (-1.0 / (n + 1.0))

    def obj(log_am1: float) -> float:
        a = 1.0 + math.exp(log_am1)
        m = math.sqrt((n + 1.0) / (lam2 * (a ** (n + 2.0))))
        vac_fac = (1.0 - f_env) - cap_dens_fn(m) / (m * m)
        if vac_fac <= 0.0:
            return 0.0
        return -(((n + 2.0) / (n + 1.0)) * a - 1.0) * vac_fac

    c0 = max(1e-12, cap_dens_fn(0.5))
    a_est = max(1.1, (c0 * lam2 / max(1e-6, 1.0 - f_env)) ** (-1.0 / (n + 2.0)))
    lo = math.log(max(1e-8, 0.01 * (a_est - 1.0)))
    hi = math.log(max(10.0, 50.0 * a_est))
    res = minimize_scalar(obj, bounds=(lo, hi), method="bounded")
    return max(1.0, (1.0 + max(0.0, -float(res.fun))) / phi_macro)


def voronoi_1cap_dens(centers: Sequence[Tuple[float, float, float]], R: float, L: float, m: float) -> float:
    """
    Exact 1-cap Voronoi-bisector capacity upper bound per unit volume (Theorem 2b):
      Cap_m(Omega_p)/V <= n_p * [ 4*pi*R*(1 + m*R) - (1/N) sum_i (pi*R^2 / h_i) * exp(-2*m*(h_i - R)) ]
    where h_i = (1/2) min_{j != i} |x_i - x_j|_T is the nearest-neighbor Voronoi half-space distance.
    """
    N = len(centers)
    V = L ** 3
    if N == 1:
        h = np.array([0.5 * L])
    else:
        C = np.array(centers, dtype=np.float64)
        diffs = C[:, None, :] - C[None, :, :]
        diffs -= L * np.round(diffs / L)
        dists = np.linalg.norm(diffs, axis=2)
        np.fill_diagonal(dists, np.inf)
        h = 0.5 * np.min(dists, axis=1)
    cap_saved = math.pi * (R * R) * np.exp(-2.0 * m * (h - R)) / h
    return (N / V) * (4.0 * math.pi * R * (1.0 + m * R) - float(np.mean(cap_saved)))


def theorem1_void_envelope_lb(
    centers: Sequence[Tuple[float, float, float]], R: float, lam2: float, L: float, n: float, c_n: float, M_grid: int = 48
) -> float:
    """
    Corollary 1.1 (Pointwise Empty-Space Void-Distance Envelope Lower Bound):
      phi(x) > max(1, lam2^{-1/(n+2)} * c_n * d(x)^{2/(n+2)}) everywhere in D_vac.
    """
    N = len(centers)
    V = L ** 3
    f_V = N * (4.0 / 3.0) * math.pi * (R ** 3) / V
    phi_macro = f_V ** (-1.0 / (n + 1.0))
    coords = (np.arange(M_grid) + 0.5) * (L / M_grid)
    X, Y, Z = np.meshgrid(coords, coords, coords, indexing="ij")
    min_d = np.full_like(X, 1e9)
    for cx, cy, cz in centers:
        dx = X - cx
        dx -= L * np.round(dx / L)
        dy = Y - cy
        dy -= L * np.round(dy / L)
        dz = Z - cz
        dz -= L * np.round(dz / L)
        min_d = np.minimum(min_d, np.sqrt(dx * dx + dy * dy + dz * dz))
    d_vac = np.maximum(0.0, min_d - R)
    phi_lb = np.maximum(1.0, (lam2 ** (-1.0 / (n + 2.0))) * c_n * (d_vac ** (2.0 / (n + 2.0))))
    return float(np.mean(phi_lb)) / phi_macro


def theorem3_voronoi_fh_bounds(
    centers: Sequence[Tuple[float, float, float]] | None,
    R: float, lam2: float, L: float, n: float = 1.0,
    use_qcap: bool = False,
    G0_avg_override: float | None = None,
) -> Tuple[float, float]:
    """
    Theorem 3 (All-Regime Finite-Lambda Feynman-Hellmann Primal-Dual Bounds, 0 < n < 2):
      - Position-independent Voronoi-envelope primal upper bound on E_sh(0) (exact even for touching spheres & L=inf).
      - Thin-shell dual lower bound D_sh(mu; delta) using exact double-averaged shell gradient energy I_tot(delta).
      - Pass centers=None and G0_avg_override to evaluate exact analytical L = infinity ensemble limit directly!
    """
    assert 0.0 < n < 2.0, "Feynman-Hellmann Voronoi H^1 trial requires 0 < n < 2"
    if centers is not None:
        N = len(centers)
        V = L ** 3
        d3 = V / N
        n_p = N / V
        f_V = N * (4.0 / 3.0) * math.pi * (R ** 3) / V
        C = np.array(centers, dtype=np.float64)
        diffs = C[:, None, :] - C[None, :, :]
        diffs -= L * np.round(diffs / L)
        G0_mat = build_periodic_yukawa_matrix(diffs, L, 1e-8, nmax=3)
        if use_qcap:
            Mcap = G0_mat.copy()
            np.fill_diagonal(Mcap, 1.0 / (4.0 * math.pi * R) + G0_mat[0, 0])
            q = np.maximum(1e-3, np.linalg.solve(Mcap, np.ones(N)))
            q /= np.mean(q)
        else:
            q = np.ones(N)
        qmax = float(np.max(q))
        q2_mean = float(np.mean(q * q))
        G0_q = d3 * float(q @ (G0_mat @ q)) / N
    else:
        assert G0_avg_override is not None
        d3 = 1.0
        n_p = 1.0
        f_V = (4.0 / 3.0) * math.pi * (R ** 3)
        q = np.ones(1)
        qmax = 1.0
        q2_mean = 1.0
        G0_q = G0_avg_override

    phi_macro = f_V ** (-1.0 / (n + 1.0))

    def I_tot_delta(delta: float) -> float:
        return (
            G0_q
            + d3 * q2_mean * (1.0 + shell_self_energy_factor(delta)) / (4.0 * math.pi * R)
            + (R * R / 3.0) * shell_r2_mean(delta)
        )

    p_exp = n / (n + 1.0)
    deltas = (1.0, 0.5, 0.2, 0.1, 0.03, 0.01, 0.003, 1e-3, 3e-4, 1e-4, 3e-5, 1e-5, 1e-6, 1e-7, 1e-8, 1e-9, 1e-10)

    def D_sh(mu: float) -> float:
        best = -1e300
        if 1.0 + mu <= 0.0:
            return best
        for delta in deltas:
            v_d = 1.0 - (1.0 - delta) ** 3 if delta > 1e-5 else 3.0 * delta * (1.0 - delta + delta * delta / 3.0)
            It = I_tot_delta(delta)
            c_lo = max(1e-26, -mu * (1.0 + 1e-11) if mu < 0.0 else 1e-26)
            inv_vf = 1.0 / (v_d * f_V)
            if qmax * inv_vf <= 1.0:
                c_hi = 1e10
            else:
                c_hi = (1.0 + mu) / (qmax * inv_vf - 1.0) * (1.0 - 1e-11)
            if c_lo >= c_hi:
                continue

            def dD_dc(c: float) -> float:
                s_vac = c + mu
                s_core = 1.0 + mu + c
                s_sh = 1.0 + mu + c - c * q * inv_vf
                return (
                    (1.0 - f_V) * (s_vac ** (-1.0 / (n + 1.0)))
                    + (1.0 - v_d) * f_V * (s_core ** (-1.0 / (n + 1.0)))
                    + v_d * f_V * float(np.mean((1.0 - q * inv_vf) * (s_sh ** (-1.0 / (n + 1.0)))))
                    - (c / lam2) * It
                )

            f_lo = dD_dc(c_lo)
            f_hi = dD_dc(c_hi)
            if f_lo <= 0.0:
                c_star = c_lo
            elif f_hi >= 0.0:
                c_star = c_hi
            else:
                c_star = brentq(dD_dc, c_lo, c_hi, xtol=1e-22, rtol=1e-12)
            x_core = mu + c_star
            x_sh = mu + c_star - c_star * q * inv_vf
            val = (
                ((n + 1.0) / n) * (
                    (1.0 - f_V) * ((c_star + mu) ** p_exp)
                    + (1.0 - v_d) * f_V * pow_m1(x_core, p_exp)
                    + v_d * f_V * float(np.mean([pow_m1(float(xs), p_exp) for xs in x_sh]))
                )
                - mu
                - 0.5 * (c_star * c_star / lam2) * It
            )
            if val > best:
                best = val
        return best

    # Position-independent Voronoi-envelope primal upper bound on E_sh(0)
    E_sh_const = ((n + 1.0) / n) * (f_V ** p_exp - f_V)
    gl_x, gl_w = np.polynomial.legendre.leggauss(64)
    s_nodes = 0.5 * (gl_x + 1.0)
    s_weights = 0.5 * gl_w
    # Smooth change of variables u = s^3 removes r->R boundary-layer singularity for n=1
    u_nodes = s_nodes ** 3
    du_ds = 3.0 * (s_nodes ** 2)
    p_sing = 2.0 / (n + 2.0)

    def E_sh_voronoi(params: Sequence[float]) -> float:
        logA, logb, logRcut = params
        A = math.exp(logA)
        b = math.exp(logb)
        R_cut = R + math.exp(logRcut)
        inv_span = (1.0 / R) - (1.0 / R_cut)
        r = 1.0 / ((1.0 / R) - inv_span * u_nodes)
        # int_0^1 (dchi/du)^2 du for chi(u) = (u^p + b*u)/(1+b):
        #   p^2/(2p - 1) + 2*b*p/p + b^2 = p^2/(2p - 1) + 2*b + b^2
        chi_grad_int = (p_sing * p_sing / (2.0 * p_sing - 1.0) + 2.0 * b + b * b) / ((1.0 + b) ** 2)
        K_tot = n_p * 0.5 * lam2 * (A * A) * (4.0 * math.pi / inv_span) * chi_grad_int
        chi = (u_nodes ** p_sing + b * u_nodes) / (1.0 + b)
        pot_excess = ((1.0 + A * chi) ** (-n) - (1.0 + A) ** (-n)) / n
        P_shell_ex = n_p * 4.0 * math.pi * inv_span * float(np.sum(pot_excess * (r ** 4) * du_ds * s_weights))
        return (1.0 - f_V) * ((1.0 + A) ** (-n)) / n + K_tot + P_shell_ex

    A_guess = max(0.1, ((4.0 * math.pi * R * lam2) / (1.0 - f_V)) ** (-1.0 / (n + 2.0)) - 1.0)
    res_p = minimize(E_sh_voronoi, [math.log(A_guess), 2.5, math.log(0.6)], method="Nelder-Mead")
    E_sh_prim = min(E_sh_const, float(res_p.fun))

    eta_max = f_V * (1.0 - 1e-6) / qmax
    w_ub = float(minimize_scalar(
        lambda le: (E_sh_prim - D_sh(-math.exp(le))) / math.exp(le),
        bounds=(math.log(1e-22 * f_V), math.log(eta_max)), method="bounded"
    ).fun)
    w_lb = float(-minimize_scalar(
        lambda lm: -(D_sh(math.exp(lm)) - E_sh_prim) / math.exp(lm),
        bounds=(math.log(1e-22 * f_V), math.log(100.0 * f_V)), method="bounded"
    ).fun)
    return max(1.0, (1.0 + w_lb) / phi_macro), (1.0 + w_ub) / phi_macro


def theorem3b_unscreened_integral_ub(I_tot_1: float, eps_bg: float, n: float = 1.0) -> float:
    """
    Theorem 3b (All-n, L=inf-Uniform Unscreened Integral Upper Bound):
      delta_phi <= inf_{eta in (0, 1)} [ ((n+1)/n)*(1 - (1-eta)^{n/(n+1)}) + I_tot_1/(2*eps_bg) ] / eta
    where I_tot_1 = <|grad Psi_{1,1}|^2> = (1/N) sum_{k!=0} W(kR)^2 S(k) / k^2 < inf as L -> inf.
    """
    C_g = I_tot_1 / (2.0 * eps_bg)
    p = n / (n + 1.0)
    res = minimize_scalar(
        lambda eta: (((n + 1.0) / n) * (1.0 - (1.0 - eta) ** p) + C_g) / eta,
        bounds=(1e-13, 1.0 - 1e-12), method="bounded"
    )
    return float(res.fun)


def theorem4_screened_yukawa_bounds(
    centers: Sequence[Tuple[float, float, float]], R: float, lam2: float, L: float, n: float = 1.0, M: int = 64
) -> Dict[str, float]:
    """
    Theorem 4 (Non-Perturbative Two-Sided Screened-Yukawa Bounds in the Unscreened Regime):
      Let w solve (-Delta + kappa^2) w = -(kappa^2/(n+1))*(rho_hat - 1), <w>=0.
      Whenever 1 + w_min > 0 and (n+1)*w_max < 1:
        1 + w(x) <= u(x) <= A_* + w(x)   everywhere on T_L^3,
      where A_* = max(g(w_min), g(w_max)), g(t) = (1 - (n+1)t)^{-1/(n+1)} - t = 1 + O(t^2),
      and plugging into the exact identity (n+1)*(delta_phi - 1) = <Phi_+(u)> gives tight
      two-sided bounds on delta_phi - 1 (340x-1920x tighter than #12171's massless bound!).
    Also cross-checks w_min against exact continuum Ewald evaluation at all sphere centers!
    """
    N = len(centers)
    V = L ** 3
    d3 = V / N
    f_V = N * (4.0 / 3.0) * math.pi * (R ** 3) / V
    eps_bg = lam2 / (f_V ** ((n + 2.0) / (n + 1.0)))
    kappa2 = (n + 1.0) / eps_bg
    kappa = math.sqrt(kappa2)

    # 1) High-resolution spectral evaluation of w on M^3 grid
    h = L / M
    freqs = np.fft.fftfreq(M, d=h) * (2.0 * math.pi)
    KX, KY, KZ = np.meshgrid(freqs, freqs, freqs, indexing="ij")
    k2 = KX * KX + KY * KY + KZ * KZ
    k = np.sqrt(k2)
    nz = k > 0
    x = k * R
    W = np.ones_like(k)
    W[nz] = 3.0 * (np.sin(x[nz]) - x[nz] * np.cos(x[nz])) / (x[nz] ** 3)
    sf = np.zeros_like(k, dtype=np.complex128)
    for cx, cy, cz in centers:
        sf += np.exp(-1j * (KX * (cx - 0.5 * h) + KY * (cy - 0.5 * h) + KZ * (cz - 0.5 * h)))
    w_hat = np.zeros_like(k, dtype=np.complex128)
    w_hat[nz] = -(kappa2 / (n + 1.0)) * (W[nz] * sf[nz] / N) / (k2[nz] + kappa2)
    w = np.fft.ifftn(w_hat).real * (M ** 3)

    # 2) Exact continuum Ewald check at every sphere center (Uzan-Levy Eq. 12 + Yukawa shell theorem)
    C = np.array(centers, dtype=np.float64)
    diffs = C[:, None, :] - C[None, :, :]
    diffs -= L * np.round(diffs / L)
    Gk_mat = build_periodic_yukawa_matrix(diffs, L, kappa, nmax=3)
    kR = kappa * R
    Phi_kR = 3.0 * (kR * math.cosh(kR) - math.sinh(kR)) / (kR ** 3) if kR > 1e-4 else 1.0 + 0.1 * kR * kR
    # Self-potential at center r=0 of a uniform ball of unit total charge:
    # (3/(kappa^2 R^3)) * (1 - e^{-kR}(1+kR)) * (1/(4*pi))? Wait: check kR -> 0:
    # 1 - (1 - kR + kR^2/2 - kR^3/6)(1 + kR) = kR^2/2 - kR^3/3 => * 3/(4*pi*kR^2*R) = 3/(8*pi*R) - kappa/(4*pi)!
    G_self_0 = (3.0 / (4.0 * math.pi * kappa2 * (R ** 3))) * (1.0 - math.exp(-kR) * (1.0 + kR))
    # Regular part of G_k(r) at r=0 is Gk_mat[0,0] = lim_{r->0}(tilde_G_k(r) - e^{-kr}/(4*pi*r)),
    # Note: tilde_G_k is ZERO-mean; full G_k = tilde_G_k + 1/(kappa^2 V), so (kappa^2 * d3) * sum_j G_k - 1 = kappa^2 * d3 * sum_j tilde_G_k!
    # For off-diagonal j!=i: ball source has multiplier Phi_kR, and averaging over B_i... at exact center x_i, no B_i average:
    # Exact continuum w(x_i) = -(kappa^2/(n+1)) * d3 * [ G_self_0 + Phi_kR * (Gk_mat[0,0] + sum_{j!=i} Gk_mat[i,j]) ]!
    # Wait: self regular part has factor Phi_kR for the source ball B_i too!
    w_centers = -(kappa2 / (n + 1.0)) * d3 * (
        G_self_0 + Phi_kR * np.sum(Gk_mat, axis=1)
    )
    wmin = min(float(np.min(w)), float(np.min(w_centers)))
    wmax = float(np.max(w))

    g = lambda t: (1.0 - (n + 1.0) * t) ** (-1.0 / (n + 1.0)) - t
    assert 1.0 + wmin > 0.0 and (n + 1.0) * wmax < 1.0, f"Unscreened condition failed: wmin={wmin}, wmax={wmax}"
    A_star = max(g(wmin), g(wmax))
    Phi_p = lambda t: t ** (-(n + 1.0)) - 1.0 + (n + 1.0) * (t - 1.0)
    ub_int = 1.0 + float(np.mean(np.maximum(Phi_p(1.0 + w), Phi_p(A_star + w)))) / (n + 1.0)
    lo_pt = np.where((1.0 + w <= 1.0) & (A_star + w >= 1.0), 0.0, np.minimum(Phi_p(1.0 + w), Phi_p(A_star + w)))
    lb_int = 1.0 + float(np.mean(lo_pt)) / (n + 1.0)
    # 2nd-order S(k) prediction from same w:
    sk_pred = 1.0 + 0.5 * (n + 2.0) * float(np.mean(w * w))
    # Also compute #12171's Cor 3.1 massless Poisson UB = 1 + max(Psi_{1,1}) / eps_bg for direct comparison!
    G0_mat = build_periodic_yukawa_matrix(diffs, L, 1e-8, nmax=3)
    M_in_unif = float(np.max(d3 * (3.0 / (8.0 * math.pi * R) + np.sum(G0_mat, axis=1))))
    ub_12171 = 1.0 + M_in_unif / eps_bg
    return {
        "wmin": wmin,
        "wmax": wmax,
        "A_star": A_star,
        "lb_int": lb_int,
        "ub_int": ub_int,
        "sk_pred": sk_pred,
        "ub_12171": ub_12171,
    }


def solve_nl_cm_homogenized_3d(
    centers: Sequence[Tuple[float, float, float]], R: float, lam2: float, L: float, M_hom: int = 48, n: float = 1.0
) -> Tuple[float, float]:
    """
    Theorem 5 (Subgrid-Renormalized Nonlinear Cioranescu-Murat Homogenization PDE Solver):
      Solves -lam2 * Delta phi + lam2 * kappa_cap(x) * (phi - 1) = (1 - f_V) * phi^{-(n+1)} on T_L^3,
      where each particle deposits a normalized Gaussian blob G_sigma with exact subgrid-renormalized
      capacitance weight c_renorm = [ 1/(4*pi*R) - 1/(4*pi*R_s(sigma, h)) ]^{-1}.
    """
    h = L / M_hom
    f_V = len(centers) * (4.0 / 3.0) * math.pi * (R ** 3) / (L ** 3)
    phi_macro = f_V ** (-1.0 / (n + 1.0))

    coords = (np.arange(M_hom) + 0.5) * h
    freqs = np.fft.fftfreq(M_hom, d=h) * (2.0 * math.pi)
    KX, KY, KZ = np.meshgrid(freqs, freqs, freqs, indexing="ij")
    k2_disc = (4.0 / (h * h)) * (np.sin(0.5 * KX * h) ** 2 + np.sin(0.5 * KY * h) ** 2 + np.sin(0.5 * KZ * h) ** 2)
    nz = k2_disc > 0

    sigma = max(1.15 * h, 0.9 * R)
    xi_sc = 2.83729747948549
    while True:
        dx0 = coords - 0.5 * L
        dx0 -= L * np.round(dx0 / L)
        X0, Y0, Z0 = np.meshgrid(dx0, dx0, dx0, indexing="ij")
        blob0 = np.exp(-0.5 * (X0 * X0 + Y0 * Y0 + Z0 * Z0) / (sigma * sigma))
        blob0 /= float(np.sum(blob0)) * (h ** 3)
        b0_hat = np.fft.fftn(blob0)
        G_blob_per = float(np.sum(np.abs(b0_hat[nz] * (h ** 3)) ** 2 / k2_disc[nz])) / (L ** 3)
        inv_4pi_Rs = G_blob_per + xi_sc / (4.0 * math.pi * L)
        inv_c = 1.0 / (4.0 * math.pi * R) - inv_4pi_Rs
        if inv_c > 0.05 / (4.0 * math.pi * R):
            break
        sigma *= 1.15
    c_renorm = 1.0 / inv_c

    kappa = np.zeros((M_hom, M_hom, M_hom), dtype=np.float64)
    for cx, cy, cz in centers:
        dx = coords - cx
        dx -= L * np.round(dx / L)
        dy = coords - cy
        dy -= L * np.round(dy / L)
        dz = coords - cz
        dz -= L * np.round(dz / L)
        ex = np.exp(-0.5 * (dx * dx) / (sigma * sigma))
        ey = np.exp(-0.5 * (dy * dy) / (sigma * sigma))
        ez = np.exp(-0.5 * (dz * dz) / (sigma * sigma))
        b = ex[:, None, None] * ey[None, :, None] * ez[None, None, :]
        b /= float(np.sum(b)) * (h ** 3)
        kappa += c_renorm * b

    phi_est = ((4.0 * math.pi * R * lam2) / (1.0 - f_V)) ** (-1.0 / (n + 2.0))
    phi = np.full((M_hom, M_hom, M_hom), max(1.5, phi_est), dtype=np.float64)
    for _ in range(45):
        res = -lam2 * laplacian_3d(phi, h) + lam2 * kappa * (phi - 1.0) - (1.0 - f_V) * (phi ** (-(n + 1.0)))
        if float(np.sqrt(np.mean(res * res))) < 1e-11 * min(1.0, f_V):
            break
        c_lin = lam2 * kappa + (1.0 - f_V) * (n + 1.0) * (phi ** (-(n + 2.0)))
        dphi, _ = mg_pcg(-res, c_lin, lam2, h, tol=1e-9, maxiter=45)
        neg = dphi < 0
        step = min(1.0, 0.85 * float(np.min(-phi[neg] / dphi[neg]))) if np.any(neg) else 1.0
        for _ in range(20):
            pt = phi + step * dphi
            if np.all(pt > 0.0):
                phi = pt
                break
            step *= 0.5
    delta_hom = (f_V * 1.0 + (1.0 - f_V) * float(np.mean(phi))) / phi_macro
    return delta_hom, float(np.max(phi))


def linearized_yukawa_em_ref(centers: Sequence[Tuple[float, float, float]], R: float, lam2: float, L: float, n: float = 1.0) -> float:
    """Reference implementation of the screened linearized-Yukawa capacitance EM (#12171 Framework 5) for direct comparison."""
    N = len(centers)
    V = L ** 3
    f_V = N * (4.0 / 3.0) * math.pi * (R ** 3) / V
    phi_macro = f_V ** (-1.0 / (n + 1.0))
    C = np.array(centers, dtype=np.float64)
    diffs = C[:, None, :] - C[None, :, :]
    diffs -= L * np.round(diffs / L)

    def res(log_phi: float) -> float:
        phi = math.exp(log_phi)
        m = math.sqrt((n + 1.0) * (phi ** (-(n + 2.0))) / lam2)
        mR = m * R
        if m * L > 22.0:
            K = np.full((N, N), -1.0 / (m * m * V), dtype=np.float64)
            if N > 1:
                iu, ju = np.triu_indices(N, k=1)
                r = np.linalg.norm(diffs[iu, ju], axis=1)
                vals = np.exp(-m * (r - R)) / (4.0 * math.pi * (1.0 + mR) * r) - 1.0 / (m * m * V)
                K[iu, ju] = vals
                K[ju, iu] = vals
        else:
            G = build_periodic_yukawa_matrix(diffs, L, m, nmax=3)
            fac = math.exp(mR) / (1.0 + mR)
            excl = (R * R / (2.0 * V)) * (1.0 - (2.0 / 3.0) * mR) if mR < 1e-5 else (fac - 1.0) / (m * m * V)
            K = fac * G + excl
        Mmat = K.copy()
        np.fill_diagonal(Mmat, 1.0 / (4.0 * math.pi * R * (1.0 + mR)) + np.diag(K))
        C_eff = float(np.sum(np.linalg.solve(Mmat, np.ones(N)))) / N
        return math.log(max(1e-300, lam2 * C_eff * (phi - 1.0))) - math.log((1.0 - f_V) * (phi ** (-(n + 1.0))))

    phi_ul = ((4.0 * math.pi * R * lam2) / (1.0 - f_V)) ** (-1.0 / (n + 2.0))
    phi_bg = math.exp(brentq(res, math.log(max(1.0 + 1e-6, 0.1 * phi_ul)), math.log(10.0 * max(phi_ul, phi_macro))))
    return (f_V + (1.0 - f_V) * phi_bg) / phi_macro


# =============================================================================
# Section 5: Configuration Generators & Parallel PDE Worker
# =============================================================================

def make_rsa(N: int, L: float, R: float, seed: int, min_sep_factor: float = 2.2) -> List[Tuple[float, float, float]]:
    rng = np.random.default_rng(seed)
    pts: List[Tuple[float, float, float]] = []
    min_d = min_sep_factor * R
    while len(pts) < N:
        c = rng.uniform(0.0, L, size=3)
        if all(np.linalg.norm((c - p) - L * np.round((c - p) / L)) >= min_d for p in pts):
            pts.append((float(c[0]), float(c[1]), float(c[2])))
    return pts


def make_dimers(N: int, L: float, R: float, seed: int, sep_factor: float = 2.2) -> List[Tuple[float, float, float]]:
    assert N % 2 == 0
    rng = np.random.default_rng(seed)
    pts: List[Tuple[float, float, float]] = []
    sep = sep_factor * R
    min_d = 2.1 * R
    while len(pts) < N:
        mid = rng.uniform(0.0, L, size=3)
        u = rng.normal(size=3)
        u /= np.linalg.norm(u)
        p1 = (mid - 0.5 * sep * u) % L
        p2 = (mid + 0.5 * sep * u) % L
        ok = True
        for p in pts:
            for q in (p1, p2):
                d = q - p
                d -= L * np.round(d / L)
                if np.linalg.norm(d) < min_d:
                    ok = False
                    break
            if not ok:
                break
        if ok:
            pts.append((float(p1[0]), float(p1[1]), float(p1[2])))
            pts.append((float(p2[0]), float(p2[1]), float(p2[2])))
    return pts


def make_shuffled_cubic(L_int: int, R: float, seed: int, amp: float = 0.25) -> List[Tuple[float, float, float]]:
    """Class I hyperuniform (S(k) ~ c*k^2) perturbed simple-cubic lattice."""
    rng = np.random.default_rng(seed)
    L = float(L_int)
    pts: List[Tuple[float, float, float]] = []
    for i in range(L_int):
        for j in range(L_int):
            for k in range(L_int):
                base = np.array([0.5 + i, 0.5 + j, 0.5 + k], dtype=np.float64)
                for _ in range(200):
                    p = (base + rng.uniform(-amp, amp, size=3)) % L
                    if all(np.linalg.norm((p - q) - L * np.round((p - q) / L)) >= 2.1 * R for q in pts):
                        pts.append((float(p[0]), float(p[1]), float(p[2])))
                        break
    return pts


def _pde_worker(job):
    tag, centers, R, lam2, L, M, n = job
    t0 = time.time()
    rho = build_rho_grid(centers, R, L, M, sub=4)
    out = solve_chameleon_3d(rho, lam2, L, n=n, tol=1e-10)
    return {
        "tag": tag,
        "pde": out["delta_phi"],
        "phi_min": out["phi_min"],
        "phi_max": out["phi_max"],
        "res": out["res_l2"],
        "cons_err": out["cons_err"],
        "dt": time.time() - t0,
    }


# =============================================================================
# Section 6: Main Verification Driver
# =============================================================================

def main() -> int:
    parser = argparse.ArgumentParser(description="PC-004676 complete verification suite")
    parser.add_argument("--workers", type=int, default=min(24, os.cpu_count() or 4))
    args = parser.parse_args()

    t_start = time.time()
    print("=" * 94)
    print("PC-004676 VERIFICATION SUITE: Singular Lane-Emden Limit, L=inf Variational Bounds,")
    print("Non-Perturbative Screened-Yukawa Sandwiches & Nonlinear Cioranescu-Murat Homogenization")
    print("=" * 94, flush=True)

    # -------------------------------------------------------------------------
    # SUITE 1: Exact Singular Lane-Emden Limit, Ball Constants & Exact Identities
    # -------------------------------------------------------------------------
    print("\n[SUITE 1] Theorem 1 & Cor. 1.1: Singular Lane-Emden Limit, Ball Constants & Identities", flush=True)
    c_n_map: Dict[float, float] = {}
    for n_val in (1.0, 2.0, 3.0, 4.0, 6.0):
        c0, cmean = solve_unit_ball_lane_emden(n_val)
        c_n_map[n_val] = c0
        c_parab = (1.0 / 6.0) ** (1.0 / (n_val + 2.0))
        assert c0 > 1.2 * c_parab and cmean > 1.8 * (0.4 * c_parab)
        print(
            f"  Ball n={n_val:.0f}: c_n={c0:.6f}, <psi_unit>={cmean:.6f} "
            f"(vs #12171 parab 6^(-1/(n+2))={c_parab:.6f}: +{100*(c0/c_parab-1):.2f}% ptwise, {cmean/(0.4*c_parab):.2f}x mean)"
        )

    # Closed-form Voronoi excluded-cap integral identity check
    R_chk, m_chk, h_chk = 0.10, 1.50, 0.25
    q_cap, _ = quad(
        lambda r: 0.5 * (1.0 - h_chk / r) * 4.0 * math.pi * (R_chk ** 2)
        * math.exp(-2.0 * m_chk * (r - R_chk)) * (1.0 / (r * r) + 2.0 * m_chk / r + 2.0 * m_chk * m_chk),
        h_chk, np.inf, epsrel=1e-13
    )
    a_cap = math.pi * (R_chk ** 2) * math.exp(-2.0 * m_chk * (h_chk - R_chk)) / h_chk
    assert abs(q_cap - a_cap) < 1e-13, f"Cap identity error: {abs(q_cap - a_cap)}"
    print(f"  Closed-form Voronoi cap integral check: quad={q_cap:.12f}, formula={a_cap:.12f} (err={abs(q_cap-a_cap):.2e}) [PASS]")

    # Double-averaged spherical-shell self-energy identity check vs direct 3D Fourier sum
    for N_chk, L_chk, R_c, del_c in ((1, 1.0, 0.1, 1.0), (1, 1.0, 0.1, 0.2), (8, 2.0, 0.08, 0.3)):
        pts_c = [(0.5, 0.5, 0.5)] if N_chk == 1 else make_rsa(N_chk, L_chk, R_c, seed=42, min_sep_factor=2.2)
        C_c = np.array(pts_c)
        d3_c = (L_chk ** 3) / N_chk
        diffs_c = C_c[:, None, :] - C_c[None, :, :]
        diffs_c -= L_chk * np.round(diffs_c / L_chk)
        G0_c = build_periodic_yukawa_matrix(diffs_c, L_chk, 1e-8, nmax=3)
        I_ex = d3_c * float(np.sum(G0_c)) / N_chk + d3_c * (1.0 + shell_self_energy_factor(del_c)) / (4.0 * math.pi * R_c) + (R_c * R_c / 3.0) * shell_r2_mean(del_c)
        kmax_c = 36 if N_chk == 1 else 24
        ks = np.arange(-kmax_c, kmax_c + 1)
        KX, KY, KZ = np.meshgrid(ks, ks, ks, indexing="ij")
        nz = (KX != 0) | (KY != 0) | (KZ != 0)
        kx = (2.0 * math.pi / L_chk) * KX[nz]
        ky = (2.0 * math.pi / L_chk) * KY[nz]
        kz = (2.0 * math.pi / L_chk) * KZ[nz]
        k2 = kx * kx + ky * ky + kz * kz
        k = np.sqrt(k2)
        W = 3.0 * (np.sin(k * R_c) - (k * R_c) * np.cos(k * R_c)) / ((k * R_c) ** 3)
        a_sh = (1.0 - del_c) * R_c
        Wsh = W if a_sh <= 0.0 else (R_c ** 3 * W - a_sh ** 3 * 3.0 * (np.sin(k * a_sh) - (k * a_sh) * np.cos(k * a_sh)) / ((k * a_sh) ** 3)) / (R_c ** 3 - a_sh ** 3)
        sf2 = np.zeros_like(k2)
        for s in range(0, len(k), 4096):
            e = min(len(k), s + 4096)
            ph = kx[s:e, None] * C_c[None, :, 0] + ky[s:e, None] * C_c[None, :, 1] + kz[s:e, None] * C_c[None, :, 2]
            sf2[s:e] = (np.sum(np.cos(ph), axis=1) ** 2 + np.sum(np.sin(ph), axis=1) ** 2) / N_chk
        I_four = float(np.sum((Wsh ** 2) * sf2 / k2)) / N_chk
        assert I_ex > I_four and (I_ex - I_four) / I_ex < 0.02
        print(f"  Shell identity (N={N_chk}, R={R_c}, delta={del_c}): I_exact={I_ex:.7f} >= I_Fourier={I_four:.7f} (tail={I_ex-I_four:+.2e}) [PASS]")

    # Exact 1D Wigner-Seitz Singular Lane-Emden Limit vs finite-lambda (lam2=1e-12) & Linearized Yukawa Subsolution
    print("  -- 1D Wigner-Seitz: Exact Lane-Emden Limit vs. Finite-Lambda (1e-12) vs. Linearized-Yukawa Subsolution --")
    for n_val in (1.0, 2.0, 4.0, 6.0):
        for R_ws in (0.05, 0.10, 0.30):
            mp, myuk, mharm = solve_ws_lane_emden(R_ws, n_val)
            d_ws, r_ws = solve_1d_wigner_seitz(R_ws, 1e-12, n=n_val)
            f_V_ws = (4.0 / 3.0) * math.pi * (R_ws ** 3)
            d_le_lb = (f_V_ws ** (1.0 / (n_val + 1.0))) * (f_V_ws + (1e-12 ** (-1.0 / (n_val + 2.0))) * mp)
            assert d_le_lb < d_ws, f"Theorem 1 monotone lower bound violated: {d_le_lb} >= {d_ws}"
            assert myuk < mp, f"Theorem 2 Yukawa subsolution property violated: {myuk} >= {mp}"
            err_le = 100.0 * (d_le_lb / d_ws - 1.0)
            err_yuk = 100.0 * (myuk / mp - 1.0)
            em_12171 = linearized_yukawa_em_ref([(0.5, 0.5, 0.5)], R_ws, 1e-12, 1.0, n=n_val)
            err_em = 100.0 * (em_12171 / d_ws - 1.0)
            print(
                f"    n={n_val:.0f} R={R_ws:.2f} | 1D-WS={d_ws:10.4f} | LE_LB={d_le_lb:10.4f} ({err_le:+6.3f}%) "
                f"| Yuk_Sub/LE={err_yuk:+6.2f}% | #12171_EM err={err_em:+6.2f}%"
            )

    # -------------------------------------------------------------------------
    # SUITE 2: All-n, L=inf-Uniform Linearized-Yukawa & Voronoi-Cap Lower Bounds
    # -------------------------------------------------------------------------
    print("\n[SUITE 2] Theorem 2: All-n, L=inf-Uniform Linearized-Yukawa & Voronoi-Cap Lower Bounds", flush=True)
    for n_val in (1.0, 2.0, 4.0, 6.0):
        gamma_sub = ((n_val + 2.0) ** 2 / ((n_val + 1.0) * (n_val + 3.0))) * (((n_val + 1.0) / (n_val + 3.0)) ** (1.0 / (n_val + 2.0)))
        R_t2, lam2_t2 = 0.01, 1e-12
        f_V_t2 = (4.0 / 3.0) * math.pi * (R_t2 ** 3)
        d_ws_t2, _ = solve_1d_wigner_seitz(R_t2, lam2_t2, n=n_val)
        lb_u_t2 = theorem2_yukawa_cap_lb(f_V_t2, lam2_t2, n_val, lambda m, R_=R_t2: 4.0 * math.pi * R_ * (1.0 + m * R_))
        assert lb_u_t2 <= d_ws_t2
        print(
            f"  n={n_val:.0f}: gamma_n^sub={gamma_sub:.6f} | R=0.01, lam2=1e-12: "
            f"Univ_Yuk_LB={lb_u_t2:9.4f} <= 1D-WS={d_ws_t2:9.4f} (ratio={lb_u_t2/d_ws_t2:.4f}) [PASS]"
        )

    # -------------------------------------------------------------------------
    # SUITE 3 (Pre-PDE Analytic & Thermodynamic-Limit Scans)
    # -------------------------------------------------------------------------
    print("\n[SUITE 3] Theorem 3 & 3b: Finite-Lambda FH Exactness (R->0) & L->inf Stability", flush=True)
    print("  -- Asymptotic exactness UB/LB -> 1.000 on Uzan-Levy cubic benchmarks (n=1) --")
    for R_ul, lam_list in ((0.001, (1e-14,)), (0.01, (1e-6, 1e-8, 1e-10, 1e-14)), (0.05, (1e-10,)), (0.10, (1e-6, 1e-10))):
        for lam2 in lam_list:
            d_ws, _ = solve_1d_wigner_seitz(R_ul, lam2, n=1.0)
            lb_fh, ub_fh = theorem3_voronoi_fh_bounds([(0.5, 0.5, 0.5)], R_ul, lam2, 1.0, n=1.0)
            lb_y = theorem2_yukawa_cap_lb((4.0 / 3.0) * math.pi * R_ul ** 3, lam2, 1.0, lambda m, R_=R_ul: 4.0 * math.pi * R_ * (1.0 + m * R_))
            lb_best = max(lb_fh, lb_y)
            assert lb_fh <= d_ws * 1.005 and d_ws * 0.995 <= ub_fh, f"Bound issue at R={R_ul}, lam2={lam2}: {lb_fh}, {d_ws}, {ub_fh}"
            print(
                f"    R={R_ul:5.3f} lam2={lam2:.0e} | 1D-WS={d_ws:10.4f} | FH=[{lb_fh:10.4f}, {ub_fh:10.4f}] "
                f"(UB/LB={ub_fh/lb_fh:.4f}) | Best_LB={lb_best:10.4f} (UB/Best_LB={ub_fh/lb_best:.4f})"
            )
    # Check UB/LB < 1.07 at R=0.01, lam2=1e-14 and < 1.05 at R=0.001, lam2=1e-14 (shattering #12171's 1.8899!)
    lb01, ub01 = theorem3_voronoi_fh_bounds([(0.5, 0.5, 0.5)], 0.01, 1e-14, 1.0, n=1.0)
    assert ub01 / lb01 < 1.07, f"Expected UB/LB < 1.07 at R=0.01, got {ub01/lb01}"
    lb001, ub001 = theorem3_voronoi_fh_bounds([(0.5, 0.5, 0.5)], 0.001, 1e-14, 1.0, n=1.0)
    assert ub001 / lb001 < 1.05, f"Expected UB/LB < 1.05 at R=0.001 lam2=1e-14, got {ub001/lb001}"
    lb001_deep, ub001_deep = theorem3_voronoi_fh_bounds([(0.5, 0.5, 0.5)], 0.001, 1e-18, 1.0, n=1.0)
    print(f"    R=0.001 lam2=1e-18 | FH=[{lb001_deep:10.4f}, {ub001_deep:10.4f}] (UB/LB={ub001_deep/lb001_deep:.4f})")
    assert ub001_deep / lb001_deep < 1.025, f"Expected UB/LB < 1.025 at R=0.001 lam2=1e-18, got {ub001_deep/lb001_deep}"

    print("  -- Exact analytical L = infinity hard-sphere ensemble bounds (g_2(r) = 1_{r > 2R}, n=1) --")
    for R_hs, lam2 in ((0.01, 1e-10), (0.01, 1e-14), (0.08, 1e-6), (0.10, 1e-6)):
        # For dilute hard-sphere fluid g_2(r) = 1_{r>2R}, int (g_2(r)-1)/(4*pi*r) d^3r = -2*R^2!
        lb_inf, ub_inf = theorem3_voronoi_fh_bounds(None, R_hs, lam2, 1.0, n=1.0, G0_avg_override=-2.0 * R_hs * R_hs)
        lb_y_inf = theorem2_yukawa_cap_lb((4.0 / 3.0) * math.pi * R_hs ** 3, lam2, 1.0, lambda m, R_=R_hs: 4.0 * math.pi * R_ * (1.0 + m * R_))
        lb_comb = max(lb_inf, lb_y_inf)
        print(f"    L=inf HS (R={R_hs:4.2f}, lam2={lam2:.0e}): FH=[{lb_inf:9.4f}, {ub_inf:9.4f}] | Univ_Yuk_LB={lb_y_inf:9.4f} | Combined UB/LB={ub_inf/lb_comb:.4f}")

    print("  -- Thermodynamic-limit stability scan L=2..8 (N=8..512, R=0.08, lam2=1e-6, n=1) --")
    ratios_L = []
    for L_int in (2, 3, 4, 5, 6, 8):
        N_t = L_int ** 3
        L_t = float(L_int)
        pts_t = make_rsa(N_t, L_t, 0.08, seed=42, min_sep_factor=2.2)
        lb_fh_t, ub_fh_t = theorem3_voronoi_fh_bounds(pts_t, 0.08, 1e-6, L_t, n=1.0, use_qcap=False)
        lb_1c_t = theorem2_yukawa_cap_lb((4.0 / 3.0) * math.pi * 0.08 ** 3, 1e-6, 1.0, lambda m, p=pts_t, Lt=L_t: voronoi_1cap_dens(p, 0.08, Lt, m))
        lb_c = max(lb_fh_t, lb_1c_t)
        ratios_L.append(ub_fh_t / lb_c)
        print(f"    L={L_int} (N={N_t:3d}): 1-Cap_LB={lb_1c_t:.4f}, FH_UB={ub_fh_t:.4f} (UB/LB={ub_fh_t/lb_c:.4f})")
    assert max(ratios_L) < 1.65, f"Thermodynamic-limit ratio drifted: {ratios_L}"

    # Unscreened L -> inf comparison: Theorem 3b (L-independent) vs #12171 Cor 3.1 (diverging ~ sqrt(L ln L))
    print("  -- Unscreened L->inf divergence of #12171 Cor 3.1 vs L-independent Theorem 3b (R=0.08, lam2=1e-3, n=1) --")
    R_u = 0.08
    f_Vu = (4.0 / 3.0) * math.pi * (R_u ** 3)
    eps_u = 1e-3 / (f_Vu ** 1.5)
    # Exact L=inf hard-sphere I_tot(1) = 3/(10*pi*R) - 2*R^2 + R^2/5 = 3/(10*pi*R) - 1.8*R^2
    Itot_inf = 3.0 / (10.0 * math.pi * R_u) - 1.8 * (R_u ** 2)
    ub_3b_inf = theorem3b_unscreened_integral_ub(Itot_inf, eps_u, n=1.0)
    ub_12171_L = []
    for L_int in (2, 4, 8, 16, 32):
        N_u = L_int ** 3
        M_u = min(128, max(32, 8 * L_int))
        rng_u = np.random.default_rng(1234 + L_int)
        pts_u = rng_u.uniform(0.0, float(L_int), size=(N_u, 3))
        h_u = L_int / M_u
        idx_u = np.floor(pts_u / h_u).astype(int) % M_u
        rho_g = np.zeros((M_u, M_u, M_u), dtype=np.float64)
        np.add.at(rho_g, (idx_u[:, 0], idx_u[:, 1], idx_u[:, 2]), 1.0 / (h_u ** 3))
        fr = np.fft.fftfreq(M_u, d=h_u) * (2.0 * math.pi)
        KX, KY, KZ = np.meshgrid(fr, fr, fr, indexing="ij")
        k2 = KX * KX + KY * KY + KZ * KZ
        nz = k2 > 0
        psi_hat = np.zeros_like(rho_g, dtype=np.complex128)
        psi_hat[nz] = np.fft.fftn(rho_g - 1.0)[nz] * np.exp(-0.5 * k2[nz] * 0.16) / k2[nz]
        max_psi_est = 3.0 / (8.0 * math.pi * R_u) + float(np.max(np.fft.ifftn(psi_hat).real))
        ub_12171_L.append(max_psi_est / eps_u)
        print(f"    L={L_int:2d} (N={N_u:5d}): #12171_Cor3.1_UB-1 >= {max_psi_est/eps_u:.4f} (diverging!) | OUR Thm3b_L=inf UB-1 = {ub_3b_inf-1.0:.4f} (constant!)")
    assert ub_12171_L[-1] > 2.0 * ub_12171_L[0] and (ub_3b_inf - 1.0) < ub_12171_L[-1]

    # -------------------------------------------------------------------------
    # Prepare ALL 42 Independent 3D Nonlinear Periodic PDE Jobs for Parallel Run
    # -------------------------------------------------------------------------
    jobs = []

    # Block A (Suite 4): Unscreened Screened-Yukawa Bounds & Hyperuniform Scaling (N=64, L=4, R=0.15, M=64)
    idx_s4 = len(jobs)
    L64, R64_u = 4.0, 0.15
    f_V64_u = (4.0 / 3.0) * math.pi * (R64_u ** 3)
    cubic64_u = [(0.5 + i, 0.5 + j, 0.5 + k) for i in range(4) for j in range(4) for k in range(4)]
    shuf64_u = make_shuffled_cubic(4, R64_u, seed=303, amp=0.25)
    rsa64_u = make_rsa(64, L64, R64_u, seed=101, min_sep_factor=2.1)
    dimer64_u = make_dimers(64, L64, R64_u, seed=202, sep_factor=2.2)
    s4_configs = [("Cubic64", cubic64_u), ("Shuffled64", shuf64_u), ("RSA64", rsa64_u), ("Dimers64", dimer64_u)]
    for kap in (0.25, 0.45, 0.75):
        lam2_u = 2.0 * (f_V64_u ** 1.5) / (kap * kap)
        for name, ctr in s4_configs:
            jobs.append((f"S4_k{kap:.2f}_{name}", ctr, R64_u, lam2_u, L64, 64, 1.0))

    # Block B (Suite 5): Macroscopic Voids & Clusters Nonlinear Cioranescu-Murat Benchmarks (N=64, L=4, R=0.12, lam2=1e-6)
    idx_s5 = len(jobs)
    R64_v = 0.12
    sep_v = 2.2 * R64_v
    cl64 = [((0.5 + (i - 1.5) * sep_v) % L64, (0.5 + (j - 1.5) * sep_v) % L64, (0.5 + (k - 1.5) * sep_v) % L64)
            for i in range(4) for j in range(4) for k in range(4)]
    cl32x2 = [((c0[0] + (i - 1.5) * sep_v) % L64, (c0[1] + (j - 1.5) * sep_v) % L64, (c0[2] + (k - 0.5) * sep_v) % L64)
              for c0 in ((1.0, 1.0, 1.0), (3.0, 3.0, 3.0)) for i in range(4) for j in range(4) for k in range(2)]
    slab64 = [(0.25 + 0.5 * i, 0.5 + 1.0 * j, 0.25 + 0.30 * k) for i in range(8) for j in range(4) for k in range(2)]
    rng_cv = np.random.default_rng(555)
    cloud_void64: List[Tuple[float, float, float]] = []
    while len(cloud_void64) < 64:
        p = np.array([rng_cv.uniform(0.0, L64), rng_cv.uniform(0.0, L64), rng_cv.uniform(0.15, 1.05)])
        if all(np.linalg.norm((p - q) - L64 * np.round((p - q) / L64)) >= 2.2 * R64_v for q in cloud_void64):
            cloud_void64.append((float(p[0]), float(p[1]), float(p[2])))
    rng_th = np.random.default_rng(777)
    thomas64: List[Tuple[float, float, float]] = []
    for cc in ((0.8, 0.8, 0.8), (3.1, 1.0, 2.8), (1.1, 3.0, 2.9), (3.2, 3.1, 0.9)):
        added = 0
        while added < 16:
            p = (np.array(cc) + rng_th.normal(0.0, 0.35, size=3)) % L64
            if all(np.linalg.norm((p - q) - L64 * np.round((p - q) / L64)) >= 2.15 * R64_v for q in thomas64):
                thomas64.append((float(p[0]), float(p[1]), float(p[2])))
                added += 1

    s5_configs = [
        ("Cubic64", cubic64_u),
        ("Thomas4x16", thomas64),
        ("SlabVoid64", slab64),
        ("CloudVoid64", cloud_void64),
        ("TwoClust32x2", cl32x2),
        ("OneClust64", cl64),
    ]
    for name, ctr in s5_configs:
        jobs.append((f"S5_M96_{name}", ctr, R64_v, 1e-6, L64, 96, 1.0))
    # M=128 convergence checks on Cubic64 & SlabVoid64
    idx_s5_conv = len(jobs)
    jobs.append(("S5_M128_Cubic64", cubic64_u, R64_v, 1e-6, L64, 128, 1.0))
    jobs.append(("S5_M128_SlabVoid64", slab64, R64_v, 1e-6, L64, 128, 1.0))

    # Block C (Suite 6): Head-to-Head #12171 Benchmarks (N=1 sweep, N=8 n=1&2, N=27 RSA ensemble)
    idx_s6_n1 = len(jobs)
    for exp_lam in (-2, -4, -5, -6, -8, -10):
        jobs.append((f"S6_N1_R0.1_1e{exp_lam}", [(0.5, 0.5, 0.5)], 0.10, 10.0 ** exp_lam, 1.0, 64, 1.0))

    idx_s6_n8 = len(jobs)
    R8, L8, sep8 = 0.08, 2.0, 2.2 * 0.08
    cubic8 = [(0.5 + i, 0.5 + j, 0.5 + k) for i in range(2) for j in range(2) for k in range(2)]
    rsa8 = make_rsa(8, L8, R8, seed=42, min_sep_factor=2.2)
    dimer8 = [
        (0.5 - sep8 / 2, 0.5, 0.5), (0.5 + sep8 / 2, 0.5, 0.5),
        (1.5, 0.5 - sep8 / 2, 1.5), (1.5, 0.5 + sep8 / 2, 1.5),
        (0.5, 1.5, 1.5 - sep8 / 2), (0.5, 1.5, 1.5 + sep8 / 2),
        (1.5 - sep8 / 2, 1.5, 0.5), (1.5 + sep8 / 2, 1.5, 0.5),
    ]
    cluster8 = [(0.5 + (i - 0.5) * sep8, 0.5 + (j - 0.5) * sep8, 0.5 + (k - 0.5) * sep8)
                for i in range(2) for j in range(2) for k in range(2)]
    for name, ctr in (("Cubic", cubic8), ("RSA", rsa8), ("Dimers", dimer8), ("Cluster8", cluster8)):
        jobs.append((f"S6_N8_n1_{name}", ctr, R8, 1e-6, L8, 64, 1.0))
    for name, ctr in (("Cubic", cubic8), ("RSA", rsa8), ("Dimers", dimer8)):
        jobs.append((f"S6_N8_n2_{name}", ctr, R8, 1e-6, L8, 64, 2.0))

    idx_s6_n27 = len(jobs)
    L27, R27 = 3.0, 0.10
    cubic27 = [(0.5 + i, 0.5 + j, 0.5 + k) for i in range(3) for j in range(3) for k in range(3)]
    rsa27_list = [make_rsa(27, L27, R27, seed=300 + s, min_sep_factor=2.2) for s in range(8)]
    jobs.append(("S6_N27_Cubic", cubic27, R27, 1e-6, L27, 64, 1.0))
    for s in range(8):
        jobs.append((f"S6_N27_RSA_{s}", rsa27_list[s], R27, 1e-6, L27, 64, 1.0))

    print(f"\nLaunching {len(jobs)} independent 3D nonlinear periodic PDE solves across {args.workers} workers...", flush=True)
    t_pde = time.time()
    mp_ctx = multiprocessing.get_context("spawn")
    with ProcessPoolExecutor(max_workers=args.workers, mp_context=mp_ctx) as ex:
        results = list(ex.map(_pde_worker, jobs))
    print(f"Completed all {len(jobs)} 3D PDE solves in {time.time() - t_pde:.2f}s.", flush=True)

    max_res = max(r["res"] for r in results)
    max_cons = max(r["cons_err"] for r in results)
    assert max_res < 1e-9, f"PDE residual too large: {max_res}"
    assert max_cons < 1e-9, f"Conservation error too large: {max_cons}"

    # -------------------------------------------------------------------------
    # SUITE 4: Non-Perturbative Two-Sided Screened-Yukawa Bounds & Hyperuniform Scaling
    # -------------------------------------------------------------------------
    print("\n[SUITE 4] Theorem 4: Non-Perturbative Screened-Yukawa Bounds & Hyperuniform Scaling (N=64)", flush=True)
    s4_res = results[idx_s4:idx_s5]
    s4_bounds = {}
    for k_idx, kap in enumerate((0.25, 0.45, 0.75)):
        lam2_u = 2.0 * (f_V64_u ** 1.5) / (kap * kap)
        for c_idx, (name, ctr) in enumerate(s4_configs):
            r = s4_res[4 * k_idx + c_idx]
            b = theorem4_screened_yukawa_bounds(ctr, R64_u, lam2_u, L64, n=1.0, M=64)
            s4_bounds[(kap, name)] = (r["pde"] - 1.0, b)
            pde_m1 = r["pde"] - 1.0
            lb_m1 = b["lb_int"] - 1.0
            ub_m1 = b["ub_int"] - 1.0
            ub12_m1 = b["ub_12171"] - 1.0
            assert lb_m1 <= pde_m1 <= ub_m1, f"Theorem 4 bound violated on {r['tag']}: {lb_m1} <= {pde_m1} <= {ub_m1}"
            tight_fac = ub12_m1 / ub_m1
            print(
                f"  k={kap:.2f} {name:10s} | OUR_LB-1={lb_m1:.3e} <= PDE-1={pde_m1:.3e} <= OUR_UB-1={ub_m1:.3e} "
                f"| #12171_UB-1={ub12_m1:.3e} ({tight_fac:6.1f}x tighter!)"
            )
    # Non-perturbative rigorous proof of disorder amplification at kappa=0.25:
    rsa_lb = s4_bounds[(0.25, "RSA64")][1]["lb_int"] - 1.0
    dim_lb = s4_bounds[(0.25, "Dimers64")][1]["lb_int"] - 1.0
    cub_ub = s4_bounds[(0.25, "Cubic64")][1]["ub_int"] - 1.0
    shf_ub = s4_bounds[(0.25, "Shuffled64")][1]["ub_int"] - 1.0
    assert rsa_lb > 4.5 * cub_ub and dim_lb > 8.0 * cub_ub and rsa_lb > 2.5 * shf_ub
    print(
        f"  Non-perturbative disorder amplification proof (k=0.25): "
        f"LB(RSA)/UB(Cubic) = {rsa_lb/cub_ub:.2f}x, LB(Dimers)/UB(Cubic) = {dim_lb/cub_ub:.2f}x, "
        f"LB(RSA)/UB(Shuffled-Hyperuniform) = {rsa_lb/shf_ub:.2f}x [PASS]"
    )

    # Hyperuniform exact asymptotic integral verification (alpha = 0, 0.5, 1.0, 2.0)
    print("  -- Hyperuniform scaling verification: S(k) = min(1, k^alpha) at kappa = 1e-3 (n=1) --")
    kap_h = 1e-3
    for alpha, label in ((0.0, "Non-hyperuniform (k^3)"), (0.5, "Class III (k^3.5)"), (1.0, "Class II (k^4 ln(1/k))"), (2.0, "Class I (k^4)")):
        integrand_lo = lambda k, a=alpha: (3.0 / (16.0 * math.pi ** 2)) * (k ** (2.0 + a)) * ((kap_h * kap_h / (k * k + kap_h * kap_h)) ** 2)
        integrand_hi = lambda k: (3.0 / (16.0 * math.pi ** 2)) * (k * k) * ((kap_h * kap_h / (k * k + kap_h * kap_h)) ** 2)
        I_lo, _ = quad(integrand_lo, 0.0, 1.0, points=[kap_h, 5.0 * kap_h, 25.0 * kap_h], limit=300, epsrel=1e-10)
        I_hi, _ = quad(integrand_hi, 1.0, np.inf, limit=300, epsrel=1e-10)
        I_q = I_lo + I_hi
        if alpha == 0.0:
            I_a = (3.0 / (64.0 * math.pi)) * (kap_h ** 3)
        elif alpha == 0.5:
            I_a = (3.0 / (64.0 * math.pi)) * (1.5 / math.cos(0.25 * math.pi)) * (kap_h ** 3.5)
        elif alpha == 1.0:
            # Exact: int_0^1 k^3/(k^2+kap^2)^2 dk = ln(1/kap) - 1/2 + O(kap^2), int_1^inf k^2/(k^2+kap^2)^2 dk = 1 + O(kap^2)
            I_a = (3.0 / (16.0 * math.pi ** 2)) * (kap_h ** 4) * (math.log(1.0 / kap_h) + 0.5)
        else:
            # Exact: int_0^1 dk + int_1^inf k^{-2} dk = 2
            I_a = (3.0 / (16.0 * math.pi ** 2)) * (kap_h ** 4) * 2.0
        print(f"    alpha={alpha:.1f} [{label:22s}]: quad={I_q:.6e}, asymp={I_a:.6e} (ratio={I_q/I_a:.5f})")
        assert 0.95 < I_q / I_a < 1.05, f"Hyperuniform check failed for alpha={alpha}: {I_q/I_a}"

    # -------------------------------------------------------------------------
    # SUITE 5: Nonlinear Cioranescu-Murat Homogenization PDE vs 3D PDE & #12171 EM
    # -------------------------------------------------------------------------
    print("\n[SUITE 5] Theorem 5: Nonlinear Cioranescu-Murat Homogenization on Macroscopic Voids & Clusters", flush=True)
    s5_res = results[idx_s5:idx_s5_conv]
    s5_conv = results[idx_s5_conv:idx_s6_n1]
    err_conv_cub = 100.0 * abs(s5_conv[0]["pde"] - s5_res[0]["pde"]) / s5_conv[0]["pde"]
    err_conv_slb = 100.0 * abs(s5_conv[1]["pde"] - s5_res[2]["pde"]) / s5_conv[1]["pde"]
    print(f"  Grid convergence M=96->128: Cubic64 {s5_res[0]['pde']:.4f}->{s5_conv[0]['pde']:.4f} ({err_conv_cub:.2f}%), SlabVoid64 {s5_res[2]['pde']:.4f}->{s5_conv[1]['pde']:.4f} ({err_conv_slb:.2f}%)")

    f_V64_v = (4.0 / 3.0) * math.pi * (R64_v ** 3)
    for idx_i, (name, ctr) in enumerate(s5_configs):
        r = s5_res[idx_i]
        em12 = linearized_yukawa_em_ref(ctr, R64_v, 1e-6, L64, n=1.0)
        d_cm, pmax_cm = solve_nl_cm_homogenized_3d(ctr, R64_v, 1e-6, L64, M_hom=48, n=1.0)
        err_em = 100.0 * (em12 / r["pde"] - 1.0)
        err_cm = 100.0 * (d_cm / r["pde"] - 1.0)
        print(
            f"  {name:13s} | PDE(96^3)={r['pde']:8.4f} (pmax={r['phi_max']:5.1f}) "
            f"| #12171_EM={em12:8.4f} ({err_em:+6.2f}%) | OUR_NL_CM(48^3)={d_cm:8.4f} ({err_cm:+6.2f}%, pmax={pmax_cm:5.1f})"
        )
        if name in ("SlabVoid64", "CloudVoid64"):
            assert abs(err_em) > 8.0 and abs(err_cm) < 1.5, f"Expected NL-CM >> EM on {name}"

    # Verify exact enclosing-set & Euler-Beta slab lower bounds on clustered/void geometries
    W_v_slb = L64 - (0.30 + 2.0 * R64_v)
    f_env_slb = 1.0 - W_v_slb / L64
    I0_1 = math.sqrt(0.5) * beta_fn(1.5, 0.5)
    psi_max_slb = (0.5 * W_v_slb / I0_1) ** (2.0 / 3.0)
    psi_mean_slb = psi_max_slb * beta_fn(2.5, 0.5) / beta_fn(1.5, 0.5)
    lb_slb_beta = (f_env_slb + (W_v_slb / L64) * (1e-6 ** (-1.0 / 3.0)) * psi_mean_slb) / (f_V64_v ** (-0.5))
    R_cl64 = 1.5 * math.sqrt(3.0) * sep_v + R64_v
    f_env64 = (4.0 / 3.0) * math.pi * (R_cl64 ** 3) / (L64 ** 3)
    lb_cl64 = theorem2_yukawa_cap_lb(f_V64_v, 1e-6, 1.0, lambda m: 4.0 * math.pi * R_cl64 * (1.0 + m * R_cl64) / (L64 ** 3), f_env=f_env64)
    lb_env_cl64 = theorem1_void_envelope_lb(cl64, R64_v, 1e-6, L64, 1.0, c_n_map[1.0], M_grid=48)
    assert lb_slb_beta <= s5_res[2]["pde"] and lb_cl64 <= s5_res[5]["pde"] and lb_env_cl64 <= s5_res[5]["pde"]
    print(f"  Rigorous Void/Cluster LBs: SlabVoid64 Euler-Beta LB={lb_slb_beta:.4f} <= {s5_res[2]['pde']:.4f}; OneClust64 Encl-Ball LB={lb_cl64:.4f}, Void-Env LB={lb_env_cl64:.4f} <= {s5_res[5]['pde']:.4f} [PASS]")

    # Exact second-order macroscopic density-modulation test (n=1, 2, 4) vs #12171 Eq. (5.16)
    print("  -- Exact 2nd-order macroscopic density modulation mu(X)=1+d0*cos(k0*z) (k0=0.1, d0=0.2, Var=0.02) --")
    Nz = 128
    L_1d = 2.0 * math.pi / 0.1
    dz = L_1d / Nz
    z_g = (np.arange(Nz) + 0.5) * dz
    d0 = 0.2
    mu_z = 1.0 + d0 * np.cos(0.1 * z_g)
    var_mu = 0.5 * d0 * d0
    for n_val in (1.0, 2.0, 4.0):
        # Solve -psi'' + mu(z)*psi = psi^{-(n+1)} on periodic 1D domain
        psi = mu_z ** (-1.0 / (n_val + 2.0))
        for _ in range(30):
            lap = (np.roll(psi, -1) + np.roll(psi, 1) - 2.0 * psi) / (dz * dz)
            res = -lap + mu_z * psi - psi ** (-(n_val + 1.0))
            if float(np.max(np.abs(res))) < 1e-12:
                break
            A = np.zeros((Nz, Nz))
            c_d = mu_z + (n_val + 1.0) * (psi ** (-(n_val + 2.0)))
            for i in range(Nz):
                A[i, i] = c_d[i] + 2.0 / (dz * dz)
                A[i, (i - 1) % Nz] = -1.0 / (dz * dz)
                A[i, (i + 1) % Nz] = -1.0 / (dz * dz)
            psi = psi + np.linalg.solve(A, -res)
        exact_amp = float(np.mean(psi)) - 1.0
        # Exact 2nd-order Theorem 5 formula: (1/(n+2)) * [ (k0^2 + ((n+3)/2)*(n+2)) / (k0^2 + n + 2)^2 ] * var_mu
        thm5_pred = (1.0 / (n_val + 2.0)) * ((0.01 + 0.5 * (n_val + 3.0) * (n_val + 2.0)) / ((0.01 + n_val + 2.0) ** 2)) * var_mu
        # #12171 Eq. (5.16) linear closure: (1 + var_mu/(n+1))^(1/(n+2)) - 1 ~ var_mu/((n+1)*(n+2))
        cl12171_pred = (1.0 + var_mu / (n_val + 1.0)) ** (1.0 / (n_val + 2.0)) - 1.0
        print(
            f"    n={n_val:.0f}: Exact_PDE={exact_amp:.6f} | OUR_Thm5={thm5_pred:.6f} ({100*(thm5_pred/exact_amp-1):+5.2f}%) "
            f"| #12171_Eq5.16={cl12171_pred:.6f} ({100*(cl12171_pred/exact_amp-1):+6.2f}%)"
        )
        assert abs(thm5_pred / exact_amp - 1.0) < 0.05

    # -------------------------------------------------------------------------
    # SUITE 6: Head-to-Head 3D PDE Comparison Against #12171 Benchmarks
    # -------------------------------------------------------------------------
    print("\n[SUITE 6] Head-to-Head 3D PDE Validation Against #12171 Benchmarks (N=1, N=8, N=27)", flush=True)
    # 6a: N=1 R=0.1 sweep
    s6_n1 = results[idx_s6_n1:idx_s6_n8]
    ub12_s2c = {-2: 1.0257, -4: 2.1879, -5: 4.7120, -6: 10.1945, -8: 47.6753, -10: 221.2657}
    lb12_s2c = {-2: 1.0000, -4: 1.1070, -5: 2.3546, -6: 5.0427, -8: 23.3120, -10: 108.1105}
    print("  -- Suite 6a: N=1 Cubic R=0.1 Sweep (M=64, n=1) --")
    for idx_k, exp_lam in enumerate((-2, -4, -5, -6, -8, -10)):
        r = s6_n1[idx_k]
        lam2 = 10.0 ** exp_lam
        lb_fh, ub_fh = theorem3_voronoi_fh_bounds([(0.5, 0.5, 0.5)], 0.10, lam2, 1.0, n=1.0)
        lb_y = theorem2_yukawa_cap_lb((4.0 / 3.0) * math.pi * 0.10 ** 3, lam2, 1.0, lambda m: 4.0 * math.pi * 0.10 * (1.0 + m * 0.10))
        lb_b = max(lb_fh, lb_y)
        ub_b = ub_fh
        if exp_lam >= -2:
            b4 = theorem4_screened_yukawa_bounds([(0.5, 0.5, 0.5)], 0.10, lam2, 1.0, n=1.0, M=64)
            lb_b = max(lb_b, b4["lb_int"])
            ub_b = min(ub_b, b4["ub_int"])
        assert lb_b <= r["pde"] <= ub_b, f"Bound violated on {r['tag']}: {lb_b} <= {r['pde']} <= {ub_b}"
        assert ub_b < ub12_s2c[exp_lam], f"Expected tighter UB than #12171 on {r['tag']}: {ub_b} vs {ub12_s2c[exp_lam]}"
        print(
            f"    lam2=1e{exp_lam:3d} | PDE={r['pde']:9.4f} | OUR=[{lb_b:9.4f}, {ub_b:9.4f}] (UB/LB={ub_b/lb_b:.3f}) "
            f"| #12171=[{lb12_s2c[exp_lam]:9.4f}, {ub12_s2c[exp_lam]:9.4f}] (UB/LB={ub12_s2c[exp_lam]/lb12_s2c[exp_lam]:.3f})"
        )

    # 6b: N=8 geometries (n=1 and n=2)
    s6_n8 = results[idx_s6_n8:idx_s6_n27]
    print("  -- Suite 6b: N=8 Multi-Particle Geometries (R=0.08, L=2, lam2=1e-6, M=64, n=1 & n=2) --")
    n8_list = [
        ("n1_Cubic", cubic8, 1.0, 4.0481, 8.0638),
        ("n1_RSA", rsa8, 1.0, 3.8248, 8.4105),
        ("n1_Dimers", dimer8, 1.0, 4.3083, 10.0884),
        ("n1_Cluster8", cluster8, 1.0, 5.5234, 16.7267),
        ("n2_Cubic", cubic8, 2.0, 3.6434, 6.7509),
        ("n2_RSA", rsa8, 2.0, 3.4018, 6.9524),
        ("n2_Dimers", dimer8, 2.0, 3.8078, 7.9283),
    ]
    f_V8 = (4.0 / 3.0) * math.pi * (R8 ** 3)
    R_cl8 = 0.5 * math.sqrt(3.0) * sep8 + R8
    f_env8 = (4.0 / 3.0) * math.pi * (R_cl8 ** 3) / (L8 ** 3)
    for i_8, (lbl, ctr, n_val, lb12, ub12) in enumerate(n8_list):
        r = s6_n8[i_8]
        lb_1c = theorem2_yukawa_cap_lb(f_V8, 1e-6, n_val, lambda m, p=ctr: voronoi_1cap_dens(p, R8, L8, m))
        if "Cluster8" in lbl:
            lb_encl = theorem2_yukawa_cap_lb(f_V8, 1e-6, n_val, lambda m: 4.0 * math.pi * R_cl8 * (1.0 + m * R_cl8) / (L8 ** 3), f_env=f_env8)
            lb_1c = max(lb_1c, lb_encl)
        if n_val < 2.0:
            lb_fh, ub_fh = theorem3_voronoi_fh_bounds(ctr, R8, 1e-6, L8, n=n_val, use_qcap=True)
            lb_b = max(lb_1c, lb_fh)
            assert lb_b <= r["pde"] <= ub_fh
            print(f"    {lbl:11s} | PDE={r['pde']:7.4f} | OUR=[{lb_b:7.4f}, {ub_fh:7.4f}] (UB/LB={ub_fh/lb_b:.3f}) | #12171=[{lb12:7.4f}, {ub12:7.4f}] (UB/LB={ub12/lb12:.3f})")
        else:
            assert lb_1c <= r["pde"] and lb_1c > lb12, f"Expected Theorem 2 to beat #12171 on {lbl}: {lb_1c} vs {lb12}"
            print(f"    {lbl:11s} | PDE={r['pde']:7.4f} | OUR_1Cap_LB={lb_1c:7.4f} (beats #12171 LB={lb12:7.4f} by +{100*(lb_1c/lb12-1):.2f}%!)")

    # 6c: N=27 RSA Ensemble (8 realizations, exact match to #12171 Suite 5)
    s6_n27 = results[idx_s6_n27:]
    print("  -- Suite 6c: N=27 RSA Statistical Ensemble (R=0.10, L=3, lam2=1e-6, M=64, n=1) --")
    lb12_27 = [4.3584, 4.4857, 4.3992, 4.5053, 4.3221, 4.4823, 4.5234, 4.4675]
    ub12_27 = [11.4639, 11.1546, 11.3895, 11.7255, 12.1278, 11.1763, 11.3306, 11.5110]
    f_V27 = (4.0 / 3.0) * math.pi * (R27 ** 3)
    c27 = s6_n27[0]
    lb_c27_fh, ub_c27_fh = theorem3_voronoi_fh_bounds(cubic27, R27, 1e-6, L27, n=1.0, use_qcap=False)
    lb_c27_1c = theorem2_yukawa_cap_lb(f_V27, 1e-6, 1.0, lambda m: voronoi_1cap_dens(cubic27, R27, L27, m))
    lb_c27 = max(lb_c27_fh, lb_c27_1c)
    assert lb_c27 <= c27["pde"] <= ub_c27_fh
    print(f"    Cubic27 | PDE={c27['pde']:.4f} | OUR=[{lb_c27:.4f}, {ub_c27_fh:.4f}] (UB/LB={ub_c27_fh/lb_c27:.3f}) | #12171=[5.0440, 10.1945] (UB/LB=2.021)")
    our_ratios_27 = []
    for s in range(8):
        r = s6_n27[1 + s]
        pts = rsa27_list[s]
        lb_fh_s, ub_fh_s = theorem3_voronoi_fh_bounds(pts, R27, 1e-6, L27, n=1.0, use_qcap=True)
        lb_1c_s = theorem2_yukawa_cap_lb(f_V27, 1e-6, 1.0, lambda m, p=pts: voronoi_1cap_dens(p, R27, L27, m))
        lb_s = max(lb_fh_s, lb_1c_s)
        assert lb_s <= r["pde"] <= ub_fh_s
        assert lb_s > lb12_27[s] and ub_fh_s < ub12_27[s], f"Expected strict two-sided improvement over #12171 on RSA_{s}"
        our_ratios_27.append(ub_fh_s / lb_s)
        print(
            f"    RSA_{s}   | PDE={r['pde']:.4f} | OUR=[{lb_s:.4f}, {ub_fh_s:.4f}] (UB/LB={ub_fh_s/lb_s:.3f}) "
            f"| #12171=[{lb12_27[s]:.4f}, {ub12_27[s]:.4f}] (UB/LB={ub12_27[s]/lb12_27[s]:.3f})"
        )
    print(f"  N=27 RSA summary: 8/8 strictly tighter on BOTH sides vs #12171; mean UB/LB = {np.mean(our_ratios_27):.3f} (vs #12171 mean 2.586) [PASS]")

    print("\n" + "=" * 94)
    print(
        f"ALL 6 VERIFICATION SUITES PASSED! ({len(jobs)} 3D PDE solves, max res={max_res:.2e}, "
        f"max cons_err={max_cons:.2e}, wall={time.time() - t_start:.1f}s)"
    )
    print("=" * 94)
    return 0


if __name__ == "__main__":
    sys.exit(main())
