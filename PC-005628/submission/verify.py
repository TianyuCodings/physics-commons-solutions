#!/usr/bin/env python3
"""
Standalone verification script for Physics Commons problem PC-005628
(Revision of issue #11812):
  Thermodynamic inconsistency between dynamic ultrasound elastic-modulus
  anomalies and static stress/strain Tc derivatives in Sr2RuO4.

Dependencies: Python 3 stdlib, numpy, scipy ONLY. No network access.
Data: reads bundled vector-extracted datasets from ./data/*.json.gz.
Runtime: ~30-45 seconds on standard CPU (single-threaded BLAS, deterministic seeds).
"""

import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")

import gzip
import itertools
import json
import time
from pathlib import Path
import numpy as np
from numpy.polynomial.legendre import leggauss, legval, legder
from scipy import stats
from scipy.optimize import curve_fit, least_squares, linprog, minimize, minimize_scalar, nnls

DATA_DIR = Path(__file__).resolve().parent / "data"


def load_gz(filename):
    with gzip.open(DATA_DIR / filename, "rt", encoding="utf-8") as f:
        return json.load(f)


# ==============================================================================
# PART 0: EXACT 3D ORTHONORMAL-LEGENDRE RAYLEIGH-RITZ RUS SOLVER + BENCHMARK
# ==============================================================================

def solve_legendre_rus(L, rho, c_vec, Nmax=16, return_vecs=False, f_max_khz=3500.0):
    """
    Orthonormal Legendre-polynomial 3D Rayleigh-Ritz solver for a [110]-cut
    tetragonal rectangular parallelepiped (exact identity mass matrix, D2h blocks).
    Returns sorted list of (f_kHz, block_parity, sensitivities_6[, evec, basis, eval]).
    """
    Lx, Ly, Lz = L
    n1 = Nmax + 1
    P_norm = np.sqrt((2 * np.arange(n1) + 1) / 2.0)
    nq = Nmax + 4
    xq, wq = leggauss(nq)
    Phi = np.zeros((n1, nq))
    dPhi = np.zeros((n1, nq))
    for n in range(n1):
        c = np.zeros(n + 1)
        c[n] = 1.0
        Phi[n] = P_norm[n] * legval(xq, c)
        dc = legder(c)
        dPhi[n] = P_norm[n] * legval(xq, dc) if len(dc) > 0 else 0.0

    I00 = np.eye(n1)
    D10 = (dPhi * wq[None, :]) @ Phi.T
    D01 = D10.T
    D11 = (dPhi * wq[None, :]) @ dPhi.T
    sx, sy, sz = 2.0 / Lx, 2.0 / Ly, 2.0 / Lz

    modes = []
    for px in (0, 1):
        for py in (0, 1):
            for pz in (0, 1):
                basis = []
                for p in range(n1):
                    for q in range(n1 - p):
                        for r in range(n1 - p - q):
                            if (p % 2 == 1 - px) and (q % 2 == py) and (r % 2 == pz):
                                basis.append((0, p, q, r))
                            if (p % 2 == px) and (q % 2 == 1 - py) and (r % 2 == pz):
                                basis.append((1, p, q, r))
                            if (p % 2 == px) and (q % 2 == py) and (r % 2 == 1 - pz):
                                basis.append((2, p, q, r))
                nb = len(basis)
                comp = np.array([b[0] for b in basis])
                P = np.array([b[1] for b in basis])
                Q = np.array([b[2] for b in basis])
                R = np.array([b[3] for b in basis])

                Ix = I00[P[:, None], P[None, :]]
                Iy = I00[Q[:, None], Q[None, :]]
                Iz = I00[R[:, None], R[None, :]]
                Dx11 = (sx * sx) * D11[P[:, None], P[None, :]]
                Dy11 = (sy * sy) * D11[Q[:, None], Q[None, :]]
                Dz11 = (sz * sz) * D11[R[:, None], R[None, :]]
                Dx10 = sx * D10[P[:, None], P[None, :]]
                Dx01 = sx * D01[P[:, None], P[None, :]]
                Dy10 = sy * D10[Q[:, None], Q[None, :]]
                Dy01 = sy * D01[Q[:, None], Q[None, :]]
                Dz10 = sz * D10[R[:, None], R[None, :]]
                Dz01 = sz * D01[R[:, None], R[None, :]]

                i0 = np.where(comp == 0)[0]
                i1 = np.where(comp == 1)[0]
                i2 = np.where(comp == 2)[0]

                def blk_mat():
                    return np.zeros((nb, nb))

                K_A1g1, K_c33, K_c13, K_B1g, K_c44, K_c66 = [blk_mat() for _ in range(6)]

                t00 = Dx11[np.ix_(i0, i0)] * Iy[np.ix_(i0, i0)] * Iz[np.ix_(i0, i0)]
                t11 = Ix[np.ix_(i1, i1)] * Dy11[np.ix_(i1, i1)] * Iz[np.ix_(i1, i1)]
                t01 = Dx10[np.ix_(i0, i1)] * Dy01[np.ix_(i0, i1)] * Iz[np.ix_(i0, i1)]
                K_A1g1[np.ix_(i0, i0)] = t00
                K_A1g1[np.ix_(i1, i1)] = t11
                K_A1g1[np.ix_(i0, i1)] = t01
                K_A1g1[np.ix_(i1, i0)] = t01.T

                K_c66[np.ix_(i0, i0)] = t00
                K_c66[np.ix_(i1, i1)] = t11
                K_c66[np.ix_(i0, i1)] = -t01
                K_c66[np.ix_(i1, i0)] = -t01.T

                K_c33[np.ix_(i2, i2)] = Ix[np.ix_(i2, i2)] * Iy[np.ix_(i2, i2)] * Dz11[np.ix_(i2, i2)]

                t02 = Dx10[np.ix_(i0, i2)] * Iy[np.ix_(i0, i2)] * Dz01[np.ix_(i0, i2)]
                t12 = Ix[np.ix_(i1, i2)] * Dy10[np.ix_(i1, i2)] * Dz01[np.ix_(i1, i2)]
                K_c13[np.ix_(i0, i2)] = t02
                K_c13[np.ix_(i2, i0)] = t02.T
                K_c13[np.ix_(i1, i2)] = t12
                K_c13[np.ix_(i2, i1)] = t12.T

                s00 = Ix[np.ix_(i0, i0)] * Dy11[np.ix_(i0, i0)] * Iz[np.ix_(i0, i0)]
                s11 = Dx11[np.ix_(i1, i1)] * Iy[np.ix_(i1, i1)] * Iz[np.ix_(i1, i1)]
                s01 = Dx01[np.ix_(i0, i1)] * Dy10[np.ix_(i0, i1)] * Iz[np.ix_(i0, i1)]
                K_B1g[np.ix_(i0, i0)] = s00
                K_B1g[np.ix_(i1, i1)] = s11
                K_B1g[np.ix_(i0, i1)] = s01
                K_B1g[np.ix_(i1, i0)] = s01.T

                K_c44[np.ix_(i0, i0)] = Ix[np.ix_(i0, i0)] * Iy[np.ix_(i0, i0)] * Dz11[np.ix_(i0, i0)]
                K_c44[np.ix_(i1, i1)] = Ix[np.ix_(i1, i1)] * Iy[np.ix_(i1, i1)] * Dz11[np.ix_(i1, i1)]
                K_c44[np.ix_(i2, i2)] = (
                    Dx11[np.ix_(i2, i2)] * Iy[np.ix_(i2, i2)] * Iz[np.ix_(i2, i2)]
                    + Ix[np.ix_(i2, i2)] * Dy11[np.ix_(i2, i2)] * Iz[np.ix_(i2, i2)]
                )
                u02 = Dx01[np.ix_(i0, i2)] * Iy[np.ix_(i0, i2)] * Dz10[np.ix_(i0, i2)]
                u12 = Ix[np.ix_(i1, i2)] * Dy01[np.ix_(i1, i2)] * Dz10[np.ix_(i1, i2)]
                K_c44[np.ix_(i0, i2)] = u02
                K_c44[np.ix_(i2, i0)] = u02.T
                K_c44[np.ix_(i1, i2)] = u12
                K_c44[np.ix_(i2, i1)] = u12.T

                Ks = [K_A1g1, K_c33, K_c13, K_B1g, K_c44, K_c66]
                K_tot = sum(c_vec[j] * Ks[j] for j in range(6))

                evals, evecs = np.linalg.eigh(K_tot)
                for k in range(nb):
                    if evals[k] > 1e6:
                        fk = float(np.sqrt(evals[k] / rho) / (2.0 * np.pi * 1e3))
                        if fk <= f_max_khz:
                            v = evecs[:, k]
                            alpha = np.array([c_vec[j] * (v @ (Ks[j] @ v)) / evals[k] for j in range(6)])
                            if return_vecs:
                                modes.append((fk, (px, py, pz), alpha, v, basis, evals[k]))
                            else:
                                modes.append((fk, (px, py, pz), alpha))
    modes.sort(key=lambda x: x[0])
    return modes


def solve_unblocked_4th_rank(L, rho, c_vec, angles_deg=(0.0, 0.0, 0.0), Nmax=6, n_modes=65):
    """
    Independent unblocked full 4th-rank tensor rotation C'_ijkl = R C R^T solver.
    Used both as the Nmax=6 benchmark (angles=0) and for 3D crystallographic
    misalignment tests (breaking D2h parity at Nmax=10).
    Returns sorted list of (f_kHz, sensitivities_6, evec).
    """
    voigt_map = [(0, 0), (1, 1), (2, 2), (1, 2), (0, 2), (0, 1)]

    def voigt_to_4th(Cv):
        C4 = np.zeros((3, 3, 3, 3))
        for a, (i, j) in enumerate(voigt_map):
            for b, (k, l) in enumerate(voigt_map):
                if Cv[a, b] == 0.0:
                    continue
                for ii, jj in {(i, j), (j, i)}:
                    for kk, ll in {(k, l), (l, k)}:
                        C4[ii, jj, kk, ll] = Cv[a, b]
        return C4

    C0_list = []
    for j in range(6):
        Cv = np.zeros((6, 6))
        if j == 0:
            Cv[0, 0] = Cv[1, 1] = Cv[0, 1] = Cv[1, 0] = 1.0
        elif j == 1:
            Cv[2, 2] = 1.0
        elif j == 2:
            Cv[0, 2] = Cv[2, 0] = Cv[1, 2] = Cv[2, 1] = 1.0
        elif j == 3:
            Cv[0, 0] = Cv[1, 1] = 1.0
            Cv[0, 1] = Cv[1, 0] = -1.0
        elif j == 4:
            Cv[3, 3] = Cv[4, 4] = 1.0
        elif j == 5:
            Cv[5, 5] = 1.0
        C0_list.append(voigt_to_4th(Cv))

    ax, ay, az = np.deg2rad(angles_deg)
    Rx = np.array([[1, 0, 0], [0, np.cos(ax), -np.sin(ax)], [0, np.sin(ax), np.cos(ax)]])
    Ry = np.array([[np.cos(ay), 0, np.sin(ay)], [0, 1, 0], [-np.sin(ay), 0, np.cos(ay)]])
    Rz = np.array([[np.cos(az), -np.sin(az), 0], [np.sin(az), np.cos(az), 0], [0, 0, 1]])
    th45 = np.pi / 4.0
    R45 = np.array([[np.cos(th45), -np.sin(th45), 0], [np.sin(th45), np.cos(th45), 0], [0, 0, 1]])
    R = Rz @ Ry @ Rx @ R45
    Cp_list = [np.einsum("im,jn,ko,lp,mnop->ijkl", R, R, R, R, C0) for C0 in C0_list]

    Lx, Ly, Lz = L
    n1 = Nmax + 1
    P_norm = np.sqrt((2 * np.arange(n1) + 1) / 2.0)
    xq, wq = leggauss(Nmax + 4)
    Phi = np.array([P_norm[n] * legval(xq, np.eye(n1)[n]) for n in range(n1)])
    dPhi = np.array([
        P_norm[n] * (legval(xq, legder(np.eye(n1)[n])) if n > 0 else np.zeros_like(xq))
        for n in range(n1)
    ])
    I00 = np.eye(n1)
    D10 = (dPhi * wq[None, :]) @ Phi.T
    D01 = D10.T
    D11 = (dPhi * wq[None, :]) @ dPhi.T
    scales = [2.0 / Lx, 2.0 / Ly, 2.0 / Lz]

    basis = [(p, q, r) for p in range(n1) for q in range(n1 - p) for r in range(n1 - p - q)]
    M = len(basis)
    P = np.array([b[0] for b in basis])
    Q = np.array([b[1] for b in basis])
    Rm = np.array([b[2] for b in basis])
    Ix = I00[P[:, None], P[None, :]]
    Iy = I00[Q[:, None], Q[None, :]]
    Iz = I00[Rm[:, None], Rm[None, :]]
    Ax = [Ix, scales[0] * D10[P[:, None], P[None, :]], scales[0] * D01[P[:, None], P[None, :]], scales[0] ** 2 * D11[P[:, None], P[None, :]]]
    Ay = [Iy, scales[1] * D10[Q[:, None], Q[None, :]], scales[1] * D01[Q[:, None], Q[None, :]], scales[1] ** 2 * D11[Q[:, None], Q[None, :]]]
    Az = [Iz, scales[2] * D10[Rm[:, None], Rm[None, :]], scales[2] * D01[Rm[:, None], Rm[None, :]], scales[2] ** 2 * D11[Rm[:, None], Rm[None, :]]]
    Mats = [[None] * 3 for _ in range(3)]
    for j in range(3):
        for l in range(3):
            if j == l:
                Mats[j][l] = (Ax[3] if j == 0 else Ax[0]) * (Ay[3] if j == 1 else Ay[0]) * (Az[3] if j == 2 else Az[0])
            else:
                mx = Ax[1] if j == 0 else (Ax[2] if l == 0 else Ax[0])
                my = Ay[1] if j == 1 else (Ay[2] if l == 1 else Ay[0])
                mz = Az[1] if j == 2 else (Az[2] if l == 2 else Az[0])
                Mats[j][l] = mx * my * mz

    def build_K(C4):
        K = np.zeros((3 * M, 3 * M))
        for i in range(3):
            for k in range(3):
                blk = np.zeros((M, M))
                for j in range(3):
                    for l in range(3):
                        if abs(C4[i, j, k, l]) > 1e-12:
                            blk += C4[i, j, k, l] * Mats[j][l]
                K[i * M:(i + 1) * M, k * M:(k + 1) * M] = blk
        return K

    Ks = [build_K(Cp) for Cp in Cp_list]
    K_tot = sum(c_vec[j] * Ks[j] for j in range(6))
    evals, evecs = np.linalg.eigh(K_tot)
    pos = np.where(evals > 1e6)[0][:n_modes]
    out = []
    for k in pos:
        fk = float(np.sqrt(evals[k] / rho) / (2.0 * np.pi * 1e3))
        v = evecs[:, k]
        alpha = np.array([c_vec[j] * (v @ (Ks[j] @ v)) / evals[k] for j in range(6)])
        out.append((fk, alpha, v))
    return out


def calc_tetragonal_bulk_modulus(c_vec):
    """Exact tetragonal isothermal bulk modulus B from [A1g1, c33, c13, ...]."""
    A1, c33, c13 = c_vec[0], c_vec[1], c_vec[2]
    e = np.linalg.solve(np.array([[2.0 * A1, c13], [2.0 * c13, c33]]), np.array([-1.0, -1.0]))
    return float(-1.0 / (2.0 * e[0] + e[1]))


def fit_irls(X, y, kind="huber", k=1.345):
    """Huber or Tukey biweight IRLS with Huber asymptotic covariance."""
    b = np.linalg.lstsq(X, y, rcond=None)[0]
    for _ in range(50):
        r = y - X @ b
        sig = max(float(np.median(np.abs(r))) / 0.67448975, 1e-6)
        u = r / (k * sig)
        w = (
            np.where(np.abs(u) <= 1.0, 1.0, 1.0 / np.abs(u))
            if kind == "huber"
            else np.where(np.abs(u) < 1.0, (1.0 - u ** 2) ** 2, 0.0)
        )
        b_new = np.linalg.lstsq(X.T @ (w[:, None] * X), X.T @ (w * y), rcond=None)[0]
        if np.max(np.abs(b_new - b)) < 1e-10:
            b = b_new
            break
        b = b_new
    r = y - X @ b
    sig = max(float(np.median(np.abs(r))) / 0.67448975, 1e-6)
    u = r / (k * sig)
    if kind == "huber":
        psi = np.where(np.abs(u) <= 1.0, r, k * sig * np.sign(r))
        dpsi = np.where(np.abs(u) <= 1.0, 1.0, 0.0)
    else:
        psi = np.where(np.abs(u) < 1.0, r * (1.0 - u ** 2) ** 2, 0.0)
        dpsi = np.where(np.abs(u) < 1.0, (1.0 - u ** 2) * (1.0 - 5.0 * u ** 2), 0.0)
    m_dp = float(np.mean(dpsi))
    k_corr = 1.0 + (X.shape[1] / len(y)) * float(np.var(dpsi)) / (m_dp ** 2)
    s_psi = float(np.sqrt(np.sum(psi ** 2) / (len(y) - X.shape[1])))
    se_asym = (k_corr * s_psi / m_dp) * np.sqrt(np.diag(np.linalg.inv(X.T @ X)))
    return b, se_asym, w


def fit_l1_lp(X, y):
    """Exact L1 / LAD regression via HiGHS linear programming."""
    n_r, p_c = X.shape
    res_lp = linprog(
        np.concatenate([np.zeros(p_c), np.ones(2 * n_r)]),
        A_eq=np.hstack([X, np.eye(n_r), -np.eye(n_r)]),
        b_eq=y,
        bounds=[(None, None)] * p_c + [(0.0, None)] * (2 * n_r),
        method="highs",
    )
    return res_lp.x[:p_c]


def main():
    t_start = time.time()
    c_ghosh = np.array([190.8, 257.2, 85.0, 53.1, 69.5, 65.5]) * 1e9
    L_nom = np.array([1.50e-3, 1.60e-3, 1.44e-3])
    L_opt = np.array([1.499411e-3, 1.598092e-3, 1.438176e-3])
    rho_ghosh = 5956.2
    names = ["A1g1", "c33 ", "c13 ", "B1g ", "c44 ", "c66 "]

    print("=" * 78)
    print("0. RAYLEIGH-RITZ SOLVER BENCHMARK & CONVERGENCE")
    print("=" * 78)
    m6_unblk = solve_unblocked_4th_rank(L_opt, rho_ghosh, c_ghosh, (0.0, 0.0, 0.0), Nmax=6, n_modes=50)
    f_unblk = np.array([x[0] for x in m6_unblk])
    m6_blk = solve_legendre_rus(L_opt, rho_ghosh, c_ghosh, Nmax=6, f_max_khz=1e9)
    f_blk = np.array([x[0] for x in m6_blk[:50]])
    max_diff_bench = float(np.max(np.abs(f_unblk - f_blk)))
    print(f"Unblocked 4th-rank rotation benchmark (Nmax=6, 50 modes): max |df| = {max_diff_bench:.3e} kHz")
    assert max_diff_bench < 1e-8, f"Benchmark failed: {max_diff_bench}"

    m14 = solve_legendre_rus(L_opt, rho_ghosh, c_ghosh, Nmax=14)
    m16 = solve_legendre_rus(L_opt, rho_ghosh, c_ghosh, Nmax=16)
    df_14_16 = [abs(m14[i][0] - m16[i][0]) for i in range(65)]
    print(f"Convergence Nmax=14 -> 16 (65 modes): median |df| = {np.median(df_14_16):.4f} kHz, max |df| = {max(df_14_16):.4f} kHz")
    assert np.median(df_14_16) < 0.05

    alpha_sums = [np.sum(m[2]) for m in m16[:65]]
    max_sum_err = max(abs(s - 1.0) for s in alpha_sums)
    print(f"Exact Hellmann-Feynman sum rule max |sum_j alpha_nj - 1| = {max_sum_err:.3e}")
    assert max_sum_err < 1e-12

    # ==========================================================================
    # PILLAR 1: 36-MODE COMPLEX RUS RE-INVERSION & DISPERSION SIGNIFICANCE TESTS
    # ==========================================================================
    print("\n" + "=" * 78)
    print("1. 36-MODE RUS RE-INVERSION & DISPERSION SIGNIFICANCE TESTS (POINT 1)")
    print("=" * 78)
    ghosh = load_gz("ghosh_rus_raw.json.gz")
    d21 = {int(k): np.array(v) for k, v in ghosh["extdata2_2021"].items()}
    d22 = {int(k): np.array(v) for k, v in ghosh["figSI_2022"].items()}
    fig2_22 = {k: np.array(v) for k, v in ghosh["fig2_2022"].items()}

    match_idx = {
        1679: 10, 1736: 14, 1850: 16, 1871: 17, 2063: 23, 2073: 24,
        2129: 25, 2151: 26, 2169: 27, 2364: 29, 2484: 32, 2495: 33,
        2542: 34, 2549: 35, 2551: 36, 2560: 37, 2573: 38, 2764: 44,
        2770: 45, 2789: 46, 2817: 47, 3134: 58,
    }
    f21 = sorted(d21.keys())
    f22 = sorted(d22.keys())
    common = sorted(set(f21) & set(f22))
    all22 = sorted(match_idx.keys())
    idx21_c = [f21.index(f) for f in common]
    idx22_c = [f22.index(f) for f in common]
    assert len(f21) == 18 and len(f22) == 18 and len(common) == 14

    A21 = np.array([m16[match_idx[f]][2] for f in f21])
    A22 = np.array([m16[match_idx[f]][2] for f in f22])
    w21 = 2.0 * np.pi * np.array(f21) * 1e3
    w22 = 2.0 * np.pi * np.array(f22) * 1e3
    Tgrid = np.linspace(1.290, 1.710, 85)
    i145 = int(np.argmin(np.abs(Tgrid - 1.45)))
    i1385 = int(np.argmin(np.abs(Tgrid - 1.385)))
    i130 = int(np.argmin(np.abs(Tgrid - 1.30)))

    y21_q, y21_lin, y21_step, slp21, ns_rms21, sc_pt_sig21 = [], [], [], [], [], []
    T_ext = np.linspace(1.30, 1.58, 57)
    Y21_T = np.zeros((18, len(T_ext)))
    for k, f in enumerate(f21):
        T, y = d21[f][:, 0], d21[f][:, 1]
        mN = (T >= 1.43) & (T <= 1.58)
        mS = (T >= 1.30) & (T <= 1.385)
        pN = np.polyfit(T[mN], y[mN], 1)
        pS1 = np.polyfit(T[mS], y[mS], 1)
        pS2 = np.polyfit(T[mS], y[mS], 2)
        pS1s = np.polyfit(T[(T >= 1.30) & (T <= 1.38)], y[(T >= 1.30) & (T <= 1.38)], 1)
        ns_rms21.append(float(np.sqrt(np.mean((y[mN] - np.polyval(pN, T[mN])) ** 2))))
        sc_pt_sig21.append(float(np.std(y[mS] - np.polyval(pS2, T[mS]), ddof=3)))
        y21_q.append(np.polyval(pS2, 1.405) - np.polyval(pN, 1.405))
        y21_lin.append(np.polyval(pS1, 1.405) - np.polyval(pN, 1.405))
        y21_step.append(np.interp(1.385, T, y) - np.polyval(pN, 1.385))
        slp21.append(pS1s[0] - pN[0])
        Y21_T[k] = np.interp(T_ext, T, y - np.polyval(pN, T))
    y21_q, y21_lin, y21_step, slp21, ns_rms21, sc_pt_sig21 = map(
        np.array, (y21_q, y21_lin, y21_step, slp21, ns_rms21, sc_pt_sig21)
    )

    Y22 = np.array([np.interp(Tgrid, d22[f][:, 0], d22[f][:, 1]) for f in f22])
    y22_pk = Y22[:, i1385] - Y22[:, i145]
    y22_sc = Y22[:, i130] - Y22[:, i1385]

    X21_frac = 0.5 * A21
    X21_mpa = 0.5 * 1e11 * A21 / c_ghosh[None, :]
    X22_eta = 1e5 * (w22[:, None] * A22) / c_ghosh[None, :]
    X22_cpp = 1e11 * A22 / c_ghosh[None, :]

    # 1A. Bulk fingerprint checks (2022 SC quasiparticle drop & 2021 B1g slope break)
    rms_freq_22 = float(np.sqrt(np.mean([(m16[match_idx[f]][0] - f) ** 2 for f in all22])))
    dslp_hat = np.linalg.lstsq(X21_frac, slp21, rcond=None)[0]
    r_slp = slp21 - X21_frac @ dslp_hat
    unexpl_slp = float(100.0 * np.sum(r_slp ** 2) / np.sum(slp21 ** 2))
    b1g_slope_mpa = float(dslp_hat[3] * 1e-5 * c_ghosh[3] / 1e6)
    b1g_curv_mk = float(b1g_slope_mpa * 1e6 / 437.6 * 1e-4 * 1e3)
    eta_sc_hat = np.linalg.lstsq(X22_eta, y22_sc, rcond=None)[0]
    pred_sc = X22_eta @ eta_sc_hat
    r_sc = y22_sc - pred_sc
    rms_sc = float(np.sqrt(np.mean(r_sc ** 2)))
    r2_sc = float(1.0 - np.sum(r_sc ** 2) / np.sum((y22_sc - np.mean(y22_sc)) ** 2))
    unexpl_sc = float(100.0 * np.sum(r_sc ** 2) / np.sum(y22_sc ** 2))
    se_sc = np.sqrt(np.diag((np.sum(r_sc ** 2) / 12.0) * np.linalg.inv(X22_eta.T @ X22_eta)))
    print(f"22-mode frequency match RMS (Nmax=16, L_opt): {rms_freq_22:.2f} kHz")
    print(f"Bulk fingerprint 1 (2022 SC quasiparticle drop): RMS={rms_sc:.4f} x10^-5, R^2={r2_sc:.4f}, unexpl power={unexpl_sc:.2f}%")
    print(f"  deta_B1g = {eta_sc_hat[3]:+.4f} +/- {se_sc[3]:.4f} Pa*s (t = {eta_sc_hat[3]/se_sc[3]:+.2f})")
    print(f"  Twin SC drops: 2770 obs={y22_sc[f22.index(2770)]:+.2f} (pred {pred_sc[f22.index(2770)]:+.2f}), 2817 obs={y22_sc[f22.index(2817)]:+.2f} (pred {pred_sc[f22.index(2817)]:+.2f}) x10^-5")
    print(f"Bulk fingerprint 2 (2021 B1g slope break): +{b1g_slope_mpa:.2f} MPa/K (-> +{b1g_curv_mk:.0f} mK/%^2), unexpl power={unexpl_slp:.2f}%")
    assert r2_sc > 0.98 and unexpl_sc < 1.0 and abs(b1g_slope_mpa - 27.58) < 0.5

    # Baseline 18-mode OLS
    b21_q = np.linalg.lstsq(X21_frac, y21_q, rcond=None)[0]
    res21 = y21_q - X21_frac @ b21_q
    rms21 = float(np.sqrt(np.mean(res21 ** 2)))
    s21 = float(np.sqrt(np.sum(res21 ** 2) / 12.0))
    eta_pk_hat = np.linalg.lstsq(X22_eta, y22_pk, rcond=None)[0]
    res22 = y22_pk - X22_eta @ eta_pk_hat
    rms22 = float(np.sqrt(np.mean(res22 ** 2)))
    s22 = float(np.sqrt(np.sum(res22 ** 2) / 12.0))
    cpp_pk_hat = np.linalg.lstsq(X22_cpp, y22_pk, rcond=None)[0]
    res22_hyst = y22_pk - X22_cpp @ cpp_pk_hat
    rms22_hyst = float(np.sqrt(np.mean(res22_hyst ** 2)))

    # 1B. Direct 36-mode complex models & exact significance tests (Reviewer Point 1)
    chi2_base = float(np.sum((res21 / s21) ** 2) + np.sum((res22 / s22) ** 2))
    chi2_hyst = float(np.sum((res21 / s21) ** 2) + np.sum((res22_hyst / s22) ** 2))
    c66_base_mpa = float(b21_q[5] * 1e-5 * c_ghosh[5] / 1e6)

    eq_ad = np.array([-0.37, -0.33, -0.35])
    y_j_fix = np.concatenate([(y21_q - X21_mpa[:, :3] @ eq_ad) / s21, y22_pk / s22])
    B_s21 = np.vstack([X21_mpa[:, 3:] / s21, np.zeros((18, 3))])
    B_s22 = np.vstack([np.zeros((18, 3)), X22_eta[:, 3:] / s22])
    M_unif = np.block([[X21_mpa / s21, np.zeros((18, 6))], [np.zeros((18, 6)), X22_eta / s22]])
    Q_u, _ = np.linalg.qr(M_unif, mode="reduced")
    P_u_perp = np.eye(36) - Q_u @ Q_u.T

    def eval_debye(tau_ns):
        tau = tau_ns * 1e-9
        B_a1g = np.vstack([
            (X21_mpa[:, :3] * (-1.0 / (1.0 + (w21 * tau) ** 2))[:, None]) / s21,
            (X22_cpp[:, :3] * ((w22 * tau) / (1.0 + (w22 * tau) ** 2))[:, None]) / s22,
        ])
        M_d = np.hstack([B_a1g, B_s21, B_s22])
        x_d = np.linalg.lstsq(M_d, y_j_fix, rcond=None)[0]
        p_d = M_d @ x_d
        ch = float(np.sum((p_d - y_j_fix) ** 2))
        r21_d = float(np.sqrt(np.mean(((p_d[:18] - y_j_fix[:18]) * s21) ** 2)))
        r22_d = float(np.sqrt(np.mean(((p_d[18:] - y_j_fix[18:]) * s22) ** 2)))
        return tau_ns, ch, r21_d, r22_d, float(x_d[5]), p_d

    taus_scan = np.logspace(-1, 4, 250)
    scan_chi2 = [eval_debye(t)[1] for t in taus_scan]
    ib = int(np.argmin(scan_chi2))
    opt_deb = minimize_scalar(
        lambda lt: eval_debye(10.0 ** lt)[1],
        bounds=(np.log10(taus_scan[max(0, ib - 2)]), np.log10(taus_scan[min(len(taus_scan) - 1, ib + 2)])),
        method="bounded",
    )
    best_deb = eval_debye(float(10.0 ** opt_deb.x))
    deb_957 = eval_debye(95.7)
    p_chi2_deb = float(1.0 - stats.chi2.cdf(best_deb[1], df=26))
    dchi2_deb = best_deb[1] - chi2_base
    daic_deb = (best_deb[1] + 20.0) - (chi2_base + 24.0)
    dbic_deb = (best_deb[1] + 10.0 * np.log(36.0)) - (chi2_base + 12.0 * np.log(36.0))

    # 2x2-PSD uniform baselines and 2x2-PSD single-tau Debye
    angles_psd = np.linspace(0.0, np.pi, 180, endpoint=False)
    W_psd = np.array([[np.cos(th) ** 2, np.sin(th) ** 2, np.cos(th) * np.sin(th)] for th in angles_psd])
    Q21_fr, _ = np.linalg.qr(X21_mpa[:, 3:], mode="reduced")
    P21_fr = np.eye(18) - Q21_fr @ Q21_fr.T
    M21_u_psd = -X21_mpa[:, :3] @ W_psd.T
    x21_u_nn, _ = nnls(P21_fr @ M21_u_psd, P21_fr @ y21_q)
    r21_u_psd = P21_fr @ (y21_q - M21_u_psd @ x21_u_nn)
    chi2_21_psd = float(np.sum((r21_u_psd / s21) ** 2))

    Q22_fr, _ = np.linalg.qr(X22_eta[:, 3:], mode="reduced")
    P22_fr = np.eye(18) - Q22_fr @ Q22_fr.T
    M22_u_psd = X22_eta[:, :3] @ W_psd.T
    x22_u_nn, _ = nnls(P22_fr @ M22_u_psd, P22_fr @ y22_pk)
    r22_u_psd = P22_fr @ (y22_pk - M22_u_psd @ x22_u_nn)
    chi2_base_psd = chi2_21_psd + float(np.sum((r22_u_psd / s22) ** 2))
    rms22_base_psd = float(np.sqrt(np.mean(r22_u_psd ** 2)))

    M22_h_psd = X22_cpp[:, :3] @ W_psd.T
    x22_h_nn, _ = nnls(P22_fr @ M22_h_psd, P22_fr @ y22_pk)
    r22_h_psd = P22_fr @ (y22_pk - M22_h_psd @ x22_h_nn)
    chi2_hyst_psd = chi2_21_psd + float(np.sum((r22_h_psd / s22) ** 2))
    rms22_hyst_psd = float(np.sqrt(np.mean(r22_h_psd ** 2)))

    M_fr = np.hstack([B_s21, B_s22])
    Q_fr, R_fr = np.linalg.qr(M_fr, mode="reduced")
    P_fr = np.eye(36) - Q_fr @ Q_fr.T

    def eval_debye_psd(tau_ns):
        tau = tau_ns * 1e-9
        B_a = np.vstack([
            (X21_mpa[:, :3] * (-1.0 / (1.0 + (w21 * tau) ** 2))[:, None]) / s21,
            (X22_cpp[:, :3] * ((w22 * tau) / (1.0 + (w22 * tau) ** 2))[:, None]) / s22,
        ])
        Ma = B_a @ W_psd.T
        xn, _ = nnls(P_fr @ Ma, P_fr @ y_j_fix)
        return float(np.sum((P_fr @ (y_j_fix - Ma @ xn)) ** 2))

    taus_psd_sc = np.logspace(0.5, 3.0, 80)
    ib_p = int(np.argmin([eval_debye_psd(t) for t in taus_psd_sc]))
    opt_dp = minimize_scalar(
        lambda lt: eval_debye_psd(10.0 ** lt),
        bounds=(np.log10(taus_psd_sc[max(0, ib_p - 2)]), np.log10(taus_psd_sc[min(len(taus_psd_sc) - 1, ib_p + 2)])),
        method="bounded",
    )
    tau_deb_psd = float(10.0 ** opt_dp.x)
    chi2_deb_psd = float(eval_debye_psd(tau_deb_psd))
    p_chi2_deb_psd = float(1.0 - stats.chi2.cdf(chi2_deb_psd, df=26))

    # Cole-Cole scan (alpha in [0, 0.8], 11 params, dof=25)
    best_cc = (1e18, 0.0, 0.0)
    for alp in np.linspace(0.0, 0.8, 17):
        for t_ns in np.logspace(0.5, 3.0, 41):
            tau = t_ns * 1e-9
            z21 = 1.0 / (1.0 + (1j * w21 * tau) ** (1.0 - alp))
            z22 = 1.0 / (1.0 + (1j * w22 * tau) ** (1.0 - alp))
            B_cc = np.vstack([
                (X21_mpa[:, :3] * (-np.real(z21))[:, None]) / s21,
                (X22_cpp[:, :3] * (-np.imag(z22))[:, None]) / s22,
            ])
            M_cc = np.hstack([B_cc, B_s21, B_s22])
            x_cc = np.linalg.lstsq(M_cc, y_j_fix, rcond=None)[0]
            ch_cc = float(np.sum((M_cc @ x_cc - y_j_fix) ** 2))
            if ch_cc < best_cc[0]:
                best_cc = (ch_cc, t_ns, alp)

    # General 2x2-PSD passive overdamped Stieltjes measure dM(tau) >= 0 on [0, inf]
    w0_ref = 2.0 * np.pi * 2.5e6
    us_cone = np.linspace(0.0, 0.5 * np.pi, 101)
    cu, su = np.cos(us_cone)[None, :], np.sin(us_cone)[None, :]
    r21_u, r22_u = (w21 / w0_ref)[:, None], (w22 / w0_ref)[:, None]
    Kre_c = -cu / (cu ** 2 + (r21_u * su) ** 2)
    Kim_c = (r22_u * su) / (cu ** 2 + (r22_u * su) ** 2)
    M_cone = np.hstack([
        np.vstack([((X21_mpa[:, :3] @ wv) / s21)[:, None] * Kre_c, ((X22_cpp[:, :3] @ wv) / s22)[:, None] * Kim_c])
        for wv in W_psd
    ])
    x_po_nn, _ = nnls(P_fr @ M_cone, P_fr @ y_j_fix)
    x_po_fr = np.linalg.solve(R_fr, Q_fr.T @ (y_j_fix - M_cone @ x_po_nn))
    p_po = M_cone @ x_po_nn + M_fr @ x_po_fr
    chi2_po = float(np.sum((p_po - y_j_fix) ** 2))
    rms21_po = float(np.sqrt(np.mean(((p_po[:18] - y_j_fix[:18]) * s21) ** 2)))
    rms22_po = float(np.sqrt(np.mean(((p_po[18:] - y_j_fix[18:]) * s22) ** 2)))
    c66_po = float(x_po_fr[2])
    kkt_po_min_grad = float(np.min(M_cone.T @ (p_po - y_j_fix)))
    assert kkt_po_min_grad > -1e-12, f"NNLS KKT violation: {kkt_po_min_grad}"

    # Parametric bootstrap for single-tau Debye (H0 = Debye MLE, N=2000 fixed-sigma, N=1000 exact split self-normalized)
    rng_p1 = np.random.default_rng(2026)
    taus_fast = np.logspace(-1, 4, 200)
    Q_deb_arr = []
    for t_ns in taus_fast:
        tau = t_ns * 1e-9
        B_a = np.vstack([
            (X21_mpa[:, :3] * (-1.0 / (1.0 + (w21 * tau) ** 2))[:, None]) / s21,
            (X22_cpp[:, :3] * ((w22 * tau) / (1.0 + (w22 * tau) ** 2))[:, None]) / s22,
        ])
        Qd, _ = np.linalg.qr(np.hstack([B_a, B_s21, B_s22]), mode="reduced")
        Q_deb_arr.append(Qd)
    Q_deb_arr = np.array(Q_deb_arr)

    N_deb = 2000
    p_deb_mle = best_deb[5]
    Y_star_deb = p_deb_mle[:, None] + rng_p1.standard_normal((36, N_deb))
    R_u_deb = P_u_perp @ Y_star_deb
    chi2_u_star = np.sum(R_u_deb ** 2, axis=0)
    proj_deb = np.einsum("tij,ib->tjb", Q_deb_arr, Y_star_deb)
    chi2_d_star = np.min(np.sum(Y_star_deb ** 2, axis=0)[None, :] - np.sum(proj_deb ** 2, axis=1), axis=0)
    dchi2_deb_fixed = chi2_d_star - chi2_u_star
    p_boot_deb_fixed = float(np.mean(dchi2_deb_fixed >= dchi2_deb))

    # Exact split self-normalized Debye bootstrap (re-normalizing each draw by its uniform s21*, s22*, N=500)
    taus_split = np.logspace(-0.5, 3.5, 60)
    dchi2_deb_split = np.empty(500)
    for b in range(500):
        yb = Y_star_deb[:, b]
        ru = R_u_deb[:, b]
        s1b = float(np.sqrt(np.sum(ru[:18] ** 2) / 12.0))
        s2b = float(np.sqrt(np.sum(ru[18:] ** 2) / 12.0))
        w_sc = np.concatenate([np.full(18, 1.0 / s1b), np.full(18, 1.0 / s2b)])
        yb_s = yb * w_sc
        best_c = 1e18
        for t_ns in taus_split:
            tau = t_ns * 1e-9
            B_a = np.vstack([
                (X21_mpa[:, :3] * (-1.0 / (1.0 + (w21 * tau) ** 2))[:, None]) / (s21 * s1b),
                (X22_cpp[:, :3] * ((w22 * tau) / (1.0 + (w22 * tau) ** 2))[:, None]) / (s22 * s2b),
            ])
            M_db = np.hstack([B_a, B_s21 * w_sc[:, None], B_s22 * w_sc[:, None]])
            xb = np.linalg.lstsq(M_db, yb_s, rcond=None)[0]
            c = float(np.sum((M_db @ xb - yb_s) ** 2))
            if c < best_c:
                best_c = c
        dchi2_deb_split[b] = best_c - 24.0
    p_boot_deb_split = float(np.mean(dchi2_deb_split >= dchi2_deb))

    # Parametric bootstrap for general 2x2-PSD Stieltjes (H0 = Stieltjes MLE, N=1000, coarse 1476-atom cone verified to 0.07 chi2)
    angles_c = np.linspace(0.0, np.pi, 36, endpoint=False)
    W_c = np.array([[np.cos(th) ** 2, np.sin(th) ** 2, np.cos(th) * np.sin(th)] for th in angles_c])
    us_c = np.linspace(0.0, 0.5 * np.pi, 41)
    cu_c, su_c = np.cos(us_c)[None, :], np.sin(us_c)[None, :]
    M_cone_c = np.hstack([
        np.vstack([
            ((X21_mpa[:, :3] @ wv) / s21)[:, None] * (-cu_c / (cu_c ** 2 + (r21_u * su_c) ** 2)),
            ((X22_cpp[:, :3] @ wv) / s22)[:, None] * ((r22_u * su_c) / (cu_c ** 2 + (r22_u * su_c) ** 2)),
        ])
        for wv in W_c
    ])
    PM_cone_c = P_fr @ M_cone_c
    PM21_u_c = P21_fr @ (-X21_mpa[:, :3] @ W_c.T) / s21
    PM22_u_c = P22_fr @ (X22_eta[:, :3] @ W_c.T) / s22
    chi2_po_coarse = float(np.sum((P_fr @ (y_j_fix - M_cone_c @ nnls(PM_cone_c, P_fr @ y_j_fix)[0])) ** 2))
    assert abs(chi2_po_coarse - chi2_po) < 0.1

    rng_st = np.random.default_rng(202602)
    N_st = 1000
    d_st_u_fix, d_st_p_fix, d_st_u_self, d_st_p_self = [np.empty(N_st) for _ in range(4)]
    for b in range(N_st):
        yb = p_po + rng_st.standard_normal(36)
        ru = P_u_perp @ yb
        cu_b = float(np.sum(ru ** 2))
        xn_b, _ = nnls(PM_cone_c, P_fr @ yb)
        cs_b = float(np.sum((P_fr @ (yb - M_cone_c @ xn_b)) ** 2))
        x1_b, _ = nnls(PM21_u_c, P21_fr @ yb[:18])
        x2_b, _ = nnls(PM22_u_c, P22_fr @ yb[18:])
        r1p = float(np.sum((P21_fr @ yb[:18] - PM21_u_c @ x1_b) ** 2))
        r2p = float(np.sum((P22_fr @ yb[18:] - PM22_u_c @ x2_b) ** 2))
        d_st_u_fix[b] = cs_b - cu_b
        d_st_p_fix[b] = cs_b - (r1p + r2p)
        # Split self-normalized
        s1b = float(np.sqrt(np.sum(ru[:18] ** 2) / 12.0))
        s2b = float(np.sqrt(np.sum(ru[18:] ** 2) / 12.0))
        w_sc = np.concatenate([np.full(18, 1.0 / s1b), np.full(18, 1.0 / s2b)])
        yb_s = yb * w_sc
        Qf_s, _ = np.linalg.qr(M_fr * w_sc[:, None], mode="reduced")
        Pf_s = np.eye(36) - Qf_s @ Qf_s.T
        M_cs = M_cone_c * w_sc[:, None]
        xn_bs, _ = nnls(Pf_s @ M_cs, Pf_s @ yb_s)
        cs_bs = float(np.sum((Pf_s @ (yb_s - M_cs @ xn_bs)) ** 2))
        cp_bs = r1p / (s1b ** 2) + r2p / (s2b ** 2)
        d_st_u_self[b] = cs_bs - 24.0
        d_st_p_self[b] = cs_bs - cp_bs

    dchi2_po_u = chi2_po - chi2_base
    dchi2_po_p = chi2_po - chi2_base_psd
    p_st_u_fix = float(np.mean(d_st_u_fix >= dchi2_po_u))
    p_st_p_fix = float(np.mean(d_st_p_fix >= dchi2_po_p))
    p_st_u_self = float(np.mean(d_st_u_self >= dchi2_po_u))
    p_st_p_self = float(np.mean(d_st_p_self >= dchi2_po_p))

    # Power-law exact profile F-tests and 95% CIs (single-channel & joint 36-mode)
    f0 = 2500.0
    def rss_pow21(p):
        Xp = np.column_stack([X21_mpa[:, :3] * ((np.array(f21) / f0) ** p)[:, None], X21_mpa[:, 3:]])
        return float(np.sum((y21_q - Xp @ np.linalg.lstsq(Xp, y21_q, rcond=None)[0]) ** 2))

    def rss_pow22(q):
        Xq = np.column_stack([X22_eta[:, :3] * ((np.array(f22) / f0) ** q)[:, None], X22_eta[:, 3:]])
        return float(np.sum((y22_pk - Xq @ np.linalg.lstsq(Xq, y22_pk, rcond=None)[0]) ** 2))

    ps_grid = np.linspace(-6.0, 8.0, 1401)
    r21_ps = np.array([rss_pow21(p) for p in ps_grid])
    r22_qs = np.array([rss_pow22(q) for q in ps_grid])
    p_best, r21_pmin = float(ps_grid[np.argmin(r21_ps)]), float(np.min(r21_ps))
    q_best, r22_qmin = float(ps_grid[np.argmin(r22_qs)]), float(np.min(r22_qs))
    F_crit_1_11 = float(stats.f.ppf(0.95, 1, 11))
    ci_p = ps_grid[((r21_ps - r21_pmin) / (r21_pmin / 11.0)) <= F_crit_1_11]
    ci_q = ps_grid[((r22_qs - r22_qmin) / (r22_qmin / 11.0)) <= F_crit_1_11]
    F_p_m14 = float(((rss_pow21(-1.4) - r21_pmin) / 1.0) / (r21_pmin / 11.0))
    p_p_m14 = float(1.0 - stats.f.cdf(F_p_m14, 1, 11))
    F_q_m14 = float(((rss_pow22(-1.4) - r22_qmin) / 1.0) / (r22_qmin / 11.0))
    p_q_m14 = float(1.0 - stats.f.cdf(F_q_m14, 1, 11))
    chi2_pq_min = r21_pmin / (s21 ** 2) + r22_qmin / (s22 ** 2)
    chi2_pq_m14 = rss_pow21(-1.4) / (s21 ** 2) + rss_pow22(-1.4) / (s22 ** 2)
    F_pq_m14 = float(((chi2_pq_m14 - chi2_pq_min) / 2.0) / (chi2_pq_min / 22.0))
    p_pq_m14 = float(1.0 - stats.f.cdf(F_pq_m14, 2, 22))
    F_pq_0 = float(((chi2_base - chi2_pq_min) / 2.0) / (chi2_pq_min / 22.0))
    p_pq_0 = float(1.0 - stats.f.cdf(F_pq_0, 2, 22))

    print("\nJoint 36-mode complex models (errors scaled to uniform s21, s22 -> chi2_unif = 24.00 on dof=24):")
    print(f"  Uniform freq-indep (12 params, dof=24):  chi2={chi2_base:.2f}, RMS21={rms21:.4f}, RMS22={rms22:.4f}, AIC={chi2_base+24:.2f}, BIC={chi2_base+12*np.log(36):.2f}, c66={c66_base_mpa:+.3f} MPa")
    print(f"  Uniform hysteretic (12 params, dof=24):  chi2={chi2_hyst:.2f}, RMS21={rms21:.4f}, RMS22={rms22_hyst:.4f}")
    print(f"  2x2-PSD uniform (freq-indep/hysteretic): chi2={chi2_base_psd:.2f} (RMS22={rms22_base_psd:.4f}) / {chi2_hyst_psd:.2f} (RMS22={rms22_hyst_psd:.4f})")
    print(f"  Single-tau Debye (10 params, dof=26, tau={best_deb[0]:.1f} ns): chi2={best_deb[1]:.2f} (p_chi2={p_chi2_deb:.3f}), dchi2={dchi2_deb:+.2f}, dAIC={daic_deb:+.2f}, dBIC={dbic_deb:+.2f}, c66={best_deb[4]:+.3f} MPa")
    print(f"    2x2-PSD Single-tau Debye (tau={tau_deb_psd:.1f} ns): chi2={chi2_deb_psd:.2f} (dof=26, p_chi2={p_chi2_deb_psd:.3f}); Cole-Cole (11 params, dof=25): tau={best_cc[1]:.1f} ns, alpha={best_cc[2]:.2f}, chi2={best_cc[0]:.2f}")
    print(f"    Debye parametric bootstrap (H0=Debye MLE): fixed-sigma (N=2000) p={p_boot_deb_fixed:.4f} (med dchi2={np.median(dchi2_deb_fixed):+.2f}); split self-norm (N=500) p={p_boot_deb_split:.4f} (med={np.median(dchi2_deb_split):+.2f})")
    print(f"  General 2x2-PSD Stieltjes [0,inf] (18180 atoms, KKT min_grad={kkt_po_min_grad:+.2e}): chi2={chi2_po:.2f}, RMS21={rms21_po:.4f}, RMS22={rms22_po:.4f}, c66={c66_po:+.3f} MPa")
    print(f"    Stieltjes bootstrap (H0=Stieltjes MLE, N={N_st}): vs unif (dchi2={dchi2_po_u:+.2f}) p_fix={p_st_u_fix:.4f}, p_self={p_st_u_self:.4f} | vs PSD-unif (dchi2={dchi2_po_p:+.2f}) p_fix={p_st_p_fix:.4f}, p_self={p_st_p_self:.4f}")
    print(f"  Power-law scans: Re p_best={p_best:+.2f} (95% CI [{ci_p[0]:+.2f}, >{ci_p[-1]:+.1f}]; test p=-1.4: F(1,11)={F_p_m14:.2f}, p={p_p_m14:.4f})")
    print(f"                   Im q_best={q_best:+.2f} (95% CI [{ci_q[0]:+.2f}, >{ci_q[-1]:+.1f}]; test q=-1.4: F(1,11)={F_q_m14:.2f}, p={p_q_m14:.4f})")
    print(f"                   Joint 36-mode test (p,q)=(-1.4,-1.4): F(2,22)={F_pq_m14:.2f}, p={p_pq_m14:.4f}; test (0,0): F(2,22)={F_pq_0:.2f}, p={p_pq_0:.4f}")
    print(f"  => CONCLUSION (Point 1): 36-mode Ghosh dataset does NOT statistically exclude passive overdamped A1g dispersion (self-norm bootstrap p >= {min(p_boot_deb_split, p_st_u_self, p_st_p_self):.4f}, power-law joint p = {p_pq_m14:.4f}).")
    assert p_chi2_deb > 0.35 and p_boot_deb_fixed > 0.20 and p_boot_deb_split > 0.25
    assert p_st_u_fix > 0.05 and p_st_p_self > 0.05 and p_pq_m14 > 0.20

    # ==========================================================================
    # PILLAR 2A: c66 vs A1g SIGNIFICANCE, CONSTRAINED 4-PARAM FIT & NOISE MODELS (POINT 2)
    # ==========================================================================
    print("\n" + "=" * 78)
    print("2A. c66 vs A1g SIGNIFICANCE, CONSTRAINED FIT & NOISE MODELS (POINT 2)")
    print("=" * 78)
    XtX_inv21 = np.linalg.inv(X21_frac.T @ X21_frac)
    cov21 = (s21 ** 2) * XtX_inv21
    se21_ols = np.sqrt(np.diag(cov21))
    b_loo = np.array([np.linalg.lstsq(np.delete(X21_frac, i, axis=0), np.delete(y21_q, i), rcond=None)[0] for i in range(18)])
    se21_jk = np.sqrt((17.0 / 18.0) * np.sum((b_loo - b_loo.mean(axis=0)) ** 2, axis=0))
    H21 = X21_frac @ XtX_inv21 @ X21_frac.T
    h21 = np.diag(H21)
    se21_hc3 = np.sqrt(np.diag(XtX_inv21 @ (X21_frac.T @ np.diag((res21 / (1.0 - h21)) ** 2) @ X21_frac) @ XtX_inv21))

    se22_ols = np.sqrt(np.diag((s22 ** 2) * np.linalg.inv(X22_eta.T @ X22_eta)))
    pub21 = np.array([-5.35, -3.79, -10.74, +0.07, -0.22, -1.75])
    pub21_err = np.array([0.25, 0.39, 0.72, 0.64, 0.46, 0.25])
    print(f"2021 18-mode 6-param OLS (dof=12, RMS={rms21:.4f}, s={s21:.4f} x10^-5):")
    for j in range(6):
        tj = b21_q[j] / se21_ols[j]
        pj = 2.0 * (1.0 - stats.t.cdf(abs(tj), df=12))
        print(f"  {names[j]}: inv={b21_q[j]:+7.3f} (pub {pub21[j]:+6.2f}+/-{pub21_err[j]:.2f}) | SE_OLS={se21_ols[j]:.3f}, SE_JK={se21_jk[j]:.3f}, SE_HC3={se21_hc3[j]:.3f} | t_OLS={tj:+5.2f} (p={pj:.4f})")

    # Joint F-tests and bulk modulus dB/B
    F_all6 = float(((np.sum(y21_q ** 2) - np.sum(res21 ** 2)) / 6.0) / (np.sum(res21 ** 2) / 12.0))
    p_all6 = float(1.0 - stats.f.cdf(F_all6, 6, 12))
    rss_noA1g = float(np.sum((y21_q - X21_frac[:, 3:] @ np.linalg.lstsq(X21_frac[:, 3:], y21_q, rcond=None)[0]) ** 2))
    F_A1g_6 = float(((rss_noA1g - np.sum(res21 ** 2)) / 3.0) / (np.sum(res21 ** 2) / 12.0))
    p_A1g_6 = float(1.0 - stats.f.cdf(F_A1g_6, 3, 12))
    gB = np.zeros(6)
    for j in range(3):
        cp = c_ghosh.copy(); cp[j] *= 1.0 + 1e-6
        cm = c_ghosh.copy(); cm[j] *= 1.0 - 1e-6
        gB[j] = (np.log(calc_tetragonal_bulk_modulus(cp)) - np.log(calc_tetragonal_bulk_modulus(cm))) / 2e-6
    dB_6 = float(gB @ b21_q)
    seB_6 = float(np.sqrt(gB @ cov21 @ gB))
    tB_6 = dB_6 / seB_6
    pB_6 = float(2.0 * (1.0 - stats.t.cdf(abs(tB_6), df=12)))
    D_inv = np.diag(1.0 / np.sqrt(np.diag(XtX_inv21)))
    corr_b = D_inv @ XtX_inv21 @ D_inv
    print(f"  Overall F(6,12)={F_all6:.2f} (p={p_all6:.2e}) | Joint A1g F(3,12)={F_A1g_6:.2f} (p={p_A1g_6:.4f}) | Bulk dB/B={dB_6:+.3f}+/-{seB_6:.3f} x10^-5 (t={tB_6:+.2f}, p={pB_6:.4f})")
    print(f"  Collinearity: corr(A1g1,c13)={corr_b[0,2]:+.3f}, corr(c33,c13)={corr_b[1,2]:+.3f}, corr(c66,B1g)={corr_b[5,3]:+.3f}, corr(c66,c44)={corr_b[5,4]:+.3f}, corr(c66,A1g1)={corr_b[5,0]:+.3f}")

    # Constrained 4-parameter fit fixing B1g = c44 = 0 (dof = 14)
    cols4 = [0, 1, 2, 5]
    X4 = X21_frac[:, cols4]
    XtX4_inv = np.linalg.inv(X4.T @ X4)
    b4 = np.linalg.lstsq(X4, y21_q, rcond=None)[0]
    r4 = y21_q - X4 @ b4
    s4 = float(np.sqrt(np.sum(r4 ** 2) / 14.0))
    cov4 = (s4 ** 2) * XtX4_inv
    se4_ols = np.sqrt(np.diag(cov4))
    b4_loo = np.array([np.linalg.lstsq(np.delete(X4, i, axis=0), np.delete(y21_q, i), rcond=None)[0] for i in range(18)])
    se4_jk = np.sqrt((17.0 / 18.0) * np.sum((b4_loo - b4_loo.mean(axis=0)) ** 2, axis=0))
    h4 = np.diag(X4 @ XtX4_inv @ X4.T)
    se4_hc3 = np.sqrt(np.diag(XtX4_inv @ (X4.T @ np.diag((r4 / (1.0 - h4)) ** 2) @ X4) @ XtX4_inv))
    t4_c66 = float(b4[3] / se4_ols[3])
    p4_c66 = float(2.0 * (1.0 - stats.t.cdf(abs(t4_c66), df=14)))
    rss_c66only = float(np.sum((y21_q - X21_frac[:, [5]] @ np.linalg.lstsq(X21_frac[:, [5]], y21_q, rcond=None)[0]) ** 2))
    F_A1g_4 = float(((rss_c66only - np.sum(r4 ** 2)) / 3.0) / (np.sum(r4 ** 2) / 14.0))
    p_A1g_4 = float(1.0 - stats.f.cdf(F_A1g_4, 3, 14))
    gB4 = gB[cols4]
    dB_4 = float(gB4 @ b4)
    seB_4 = float(np.sqrt(gB4 @ cov4 @ gB4))
    print(f"\nConstrained 4-param OLS (fixing B1g=c44=0, dof=14, RMS={np.sqrt(np.mean(r4**2)):.4f}, s={s4:.4f} x10^-5):")
    for m, j in enumerate(cols4):
        tm = b4[m] / se4_ols[m]
        pm = 2.0 * (1.0 - stats.t.cdf(abs(tm), df=14))
        print(f"  {names[j]}: {b4[m]:+7.3f} +/- {se4_ols[m]:.3f} (OLS, t={tm:+5.2f}, p={pm:.4f}) | SE_JK={se4_jk[m]:.3f} (t={b4[m]/se4_jk[m]:+5.2f}) | SE_HC3={se4_hc3[m]:.3f}")
    print(f"  4-param Joint A1g F(3,14)={F_A1g_4:.2f} (p={p_A1g_4:.4f}) | Bulk dB/B={dB_4:+.3f}+/-{seB_4:.3f} (t={dB_4/seB_4:+.2f})")
    for lbl_m, yv_m in [("lin extrap", y21_lin), ("step 1.385K", y21_step)]:
        bm6 = np.linalg.lstsq(X21_frac, yv_m, rcond=None)[0]
        rm6 = yv_m - X21_frac @ bm6
        sem6 = np.sqrt(np.diag((np.sum(rm6 ** 2) / 12.0) * XtX_inv21))
        bm4 = np.linalg.lstsq(X4, yv_m, rcond=None)[0]
        rm4 = yv_m - X4 @ bm4
        sem4 = np.sqrt(np.diag((np.sum(rm4 ** 2) / 14.0) * XtX4_inv))
        print(f"  [{lbl_m:11s}] 6-param c66={bm6[5]:+.3f}+/-{sem6[5]:.3f} (t={bm6[5]/sem6[5]:+.2f}) | 4-param c66={bm4[3]:+.3f}+/-{sem4[3]:.3f} (t={bm4[3]/sem4[3]:+.2f}, p={2*(1-stats.t.cdf(abs(bm4[3]/sem4[3]), df=14)):.4f})")
    assert abs(b21_q[5] / se21_ols[5] - (-1.12)) < 0.02 and abs(t4_c66 - (-1.72)) < 0.03

    # Alternative noise model: normal-state scatter WLS & heteroscedasticity checks
    W_ns = np.diag(1.0 / (ns_rms21 ** 2))
    cov_ns_raw = np.linalg.inv(X21_frac.T @ W_ns @ X21_frac)
    b_wls_ns = cov_ns_raw @ (X21_frac.T @ W_ns @ y21_q)
    chi2_wls_ns = float(np.sum(((y21_q - X21_frac @ b_wls_ns) / ns_rms21) ** 2))
    birge_ns = float(np.sqrt(chi2_wls_ns / 12.0))
    se_wls_ns_birge = np.sqrt(np.diag(cov_ns_raw)) * birge_ns
    print(f"\nAlternative noise model (per-mode pre-Tc NS scatter WLS):")
    print(f"  sigma_NS in [{ns_rms21.min():.4f}, {ns_rms21.max():.4f}] (med {np.median(ns_rms21):.4f} x10^-5); chi2={chi2_wls_ns:.1f} on 12 dof (Birge={birge_ns:.1f})")
    print(f"  Birge-scaled WLS c66 = {b_wls_ns[5]:+.3f} +/- {se_wls_ns_birge[5]:.3f} x10^-5 (t={b_wls_ns[5]/se_wls_ns_birge[5]:+.2f})")
    alpha_a1g_sum = A21[:, 0] + A21[:, 1] + A21[:, 2]
    df_match21 = np.array([m16[match_idx[f]][0] - f for f in f21])
    het_pvals = []
    for lbl_h, v_h in [("alpha_A1g", alpha_a1g_sum), ("|y21|", np.abs(y21_q)), ("f_obs", np.array(f21)), ("|df_match|", np.abs(df_match21)), ("sigma_NS", ns_rms21)]:
        rh, ph = stats.pearsonr(np.abs(res21), v_h)
        het_pvals.append(ph)
    print(f"  Heteroscedasticity check: |res21| vs (alpha_A1g, |y21|, f_obs, |df|, sigma_NS) all p >= {min(het_pvals):.3f} (no significant heteroscedasticity)")

    # Influence diagnostics & robust regression stress-test (6-param AND 4-param!)
    cooks_d = (res21 ** 2 / (6.0 * (s21 ** 2))) * (h21 / (1.0 - h21) ** 2)
    infl_rows = []
    for i in range(18):
        Xi = np.delete(X21_frac, i, axis=0)
        yi = np.delete(y21_q, i)
        bi = b_loo[i]
        ri = yi - Xi @ bi
        si = float(np.sqrt(np.sum(ri ** 2) / 11.0))
        sei = np.sqrt(np.diag((si ** 2) * np.linalg.inv(Xi.T @ Xi)))
        r_stud = float(res21[i] / (si * np.sqrt(1.0 - h21[i])))
        dfb66 = float((b21_q[5] - bi[5]) / (si * np.sqrt(XtX_inv21[5, 5])))
        infl_rows.append((f21[i], float(h21[i]), r_stud, float(cooks_d[i]), dfb66, float(bi[5]), float(sei[5]), float(bi[5] / sei[5])))
    infl_sorted = sorted(infl_rows, key=lambda x: -x[3])
    keep_no2 = [i for i, f in enumerate(f21) if f not in (2770, 2364)]
    X_no2, y_no2 = X21_frac[keep_no2], y21_q[keep_no2]
    b_no2 = np.linalg.lstsq(X_no2, y_no2, rcond=None)[0]
    r_no2 = y_no2 - X_no2 @ b_no2
    se_no2 = np.sqrt(np.diag((np.sum(r_no2 ** 2) / 10.0) * np.linalg.inv(X_no2.T @ X_no2)))
    X_no2_4 = X_no2[:, cols4]
    b_no2_4 = np.linalg.lstsq(X_no2_4, y_no2, rcond=None)[0]
    r_no2_4 = y_no2 - X_no2_4 @ b_no2_4
    se_no2_4 = np.sqrt(np.diag((np.sum(r_no2_4 ** 2) / 12.0) * np.linalg.inv(X_no2_4.T @ X_no2_4)))

    b_hub, se_hub_a, _ = fit_irls(X21_frac, y21_q, "huber", 1.345)
    b_hub_jk = np.array([fit_irls(np.delete(X21_frac, i, 0), np.delete(y21_q, i), "huber", 1.345)[0] for i in range(18)])
    se_hub_jk = np.sqrt((17.0 / 18.0) * np.sum((b_hub_jk - b_hub_jk.mean(axis=0)) ** 2, axis=0))
    b_tuk, se_tuk_a, w_tuk = fit_irls(X21_frac, y21_q, "tukey", 4.685)
    b_tuk_jk = np.array([fit_irls(np.delete(X21_frac, i, 0), np.delete(y21_q, i), "tukey", 4.685)[0] for i in range(18)])
    se_tuk_jk = np.sqrt((17.0 / 18.0) * np.sum((b_tuk_jk - b_tuk_jk.mean(axis=0)) ** 2, axis=0))
    b_l1 = fit_l1_lp(X21_frac, y21_q)
    b_l1_jk = np.array([fit_l1_lp(np.delete(X21_frac, i, 0), np.delete(y21_q, i)) for i in range(18)])
    se_l1_jk = np.sqrt((17.0 / 18.0) * np.sum((b_l1_jk - b_l1_jk.mean(axis=0)) ** 2, axis=0))

    b_hub4, se_hub4_a, _ = fit_irls(X4, y21_q, "huber", 1.345)
    b_hub4_jk = np.array([fit_irls(np.delete(X4, i, 0), np.delete(y21_q, i), "huber", 1.345)[0] for i in range(18)])
    se_hub4_jk = np.sqrt((17.0 / 18.0) * np.sum((b_hub4_jk - b_hub4_jk.mean(axis=0)) ** 2, axis=0))
    b_tuk4, se_tuk4_a, _ = fit_irls(X4, y21_q, "tukey", 4.685)
    b_tuk4_jk = np.array([fit_irls(np.delete(X4, i, 0), np.delete(y21_q, i), "tukey", 4.685)[0] for i in range(18)])
    se_tuk4_jk = np.sqrt((17.0 / 18.0) * np.sum((b_tuk4_jk - b_tuk4_jk.mean(axis=0)) ** 2, axis=0))
    b_l1_4 = fit_l1_lp(X4, y21_q)
    b_l1_4_jk = np.array([fit_l1_lp(np.delete(X4, i, 0), np.delete(y21_q, i)) for i in range(18)])
    se_l1_4_jk = np.sqrt((17.0 / 18.0) * np.sum((b_l1_4_jk - b_l1_4_jk.mean(axis=0)) ** 2, axis=0))

    print("\nInfluence & robust regression comparison (6-param vs 4-param):")
    for row in infl_sorted[:2]:
        print(f"  Top Cook's D: {row[0]} kHz (h_ii={row[1]:.3f}, r_stud={row[2]:+.2f}, D={row[3]:.3f}, DFBETAS_66={row[4]:+.2f}, LOO c66={row[5]:+.3f}+/-{row[6]:.3f}, t={row[7]:+.2f})")
    print(f"  Drop 2364 & 2770 (n=16): 6-param c66={b_no2[5]:+.3f}+/-{se_no2[5]:.3f} (t={b_no2[5]/se_no2[5]:+.2f}), A1g t=({b_no2[0]/se_no2[0]:+.2f}, {b_no2[1]/se_no2[1]:+.2f}, {b_no2[2]/se_no2[2]:+.2f})")
    print(f"                           4-param c66={b_no2_4[3]:+.3f}+/-{se_no2_4[3]:.3f} (t={b_no2_4[3]/se_no2_4[3]:+.2f}), A1g t=({b_no2_4[0]/se_no2_4[0]:+.2f}, {b_no2_4[1]/se_no2_4[1]:+.2f}, {b_no2_4[2]/se_no2_4[2]:+.2f})")
    print(f"  6-param robust c66: Huber={b_hub[5]:+.3f}+/-{se_hub_a[5]:.3f} (t={b_hub[5]/se_hub_a[5]:+.2f}, JK {b_hub[5]/se_hub_jk[5]:+.2f}), Tukey={b_tuk[5]:+.3f}+/-{se_tuk_a[5]:.3f} (t={b_tuk[5]/se_tuk_a[5]:+.2f}, JK {b_tuk[5]/se_tuk_jk[5]:+.2f}; w_2364={w_tuk[f21.index(2364)]:.3f}), L1={b_l1[5]:+.3f}+/-{se_l1_jk[5]:.3f} (t_JK={b_l1[5]/se_l1_jk[5]:+.2f})")
    print(f"  6-param robust A1g t_asym: Huber=({b_hub[0]/se_hub_a[0]:+.2f}, {b_hub[1]/se_hub_a[1]:+.2f}, {b_hub[2]/se_hub_a[2]:+.2f}), Tukey=({b_tuk[0]/se_tuk_a[0]:+.2f}, {b_tuk[1]/se_tuk_a[1]:+.2f}, {b_tuk[2]/se_tuk_a[2]:+.2f})")
    print(f"  4-param robust c66: Huber={b_hub4[3]:+.3f}+/-{se_hub4_a[3]:.3f} (t={b_hub4[3]/se_hub4_a[3]:+.2f}, JK {b_hub4[3]/se_hub4_jk[3]:+.2f}), Tukey={b_tuk4[3]:+.3f}+/-{se_tuk4_a[3]:.3f} (t={b_tuk4[3]/se_tuk4_a[3]:+.2f}, JK {b_tuk4[3]/se_tuk4_jk[3]:+.2f}), L1={b_l1_4[3]:+.3f}+/-{se_l1_4_jk[3]:.3f} (t_JK={b_l1_4[3]/se_l1_4_jk[3]:+.2f})")
    print(f"  4-param robust A1g t_JK:   Huber=({b_hub4[0]/se_hub4_jk[0]:+.2f}, {b_hub4[1]/se_hub4_jk[1]:+.2f}, {b_hub4[2]/se_hub4_jk[2]:+.2f}), Tukey=({b_tuk4[0]/se_tuk4_jk[0]:+.2f}, {b_tuk4[1]/se_tuk4_jk[1]:+.2f}, {b_tuk4[2]/se_tuk4_jk[2]:+.2f})")

    print(f"\n2022 18-mode Tc peak (1.385-1.45K, RMS={rms22:.4f} x10^-5; hysteretic RMS={rms22_hyst:.4f} x10^-5):")
    for j, ch in enumerate(["A1g1", "c33", "c13", "B1g", "c44", "c66"]):
        pub_j = float(np.interp(1.385, fig2_22[ch][:, 0], fig2_22[ch][:, 1]) - np.interp(1.45, fig2_22[ch][:, 0], fig2_22[ch][:, 1]))
        print(f"  {names[j]}: inv={eta_pk_hat[j]:+7.4f} +/- {se22_ols[j]:.4f} Pa*s (t={eta_pk_hat[j]/se22_ols[j]:+5.2f}) | pub Fig2={pub_j:+7.4f} Pa*s")

    # ==========================================================================
    # PILLAR 2B: BELOW-Tc SIGNAL POWER & SYSTEMATIC AUDIT OF TECHNICAL CAUSES (POINT 3)
    # ==========================================================================
    print("\n" + "=" * 78)
    print("2B. SIGNAL POWER DECOMPOSITION & TECHNICAL-CAUSE AUDIT (POINT 3)")
    print("=" * 78)
    DC_T = np.linalg.lstsq(X21_frac, Y21_T, rcond=None)[0]
    sig_rms_T = np.sqrt(np.mean(Y21_T ** 2, axis=0))
    res_rms_T = np.sqrt(np.mean((Y21_T - X21_frac @ DC_T) ** 2, axis=0))
    m_ns_T = T_ext >= 1.45
    m_sc_T = (T_ext >= 1.30) & (T_ext <= 1.385)
    sig_NS = float(np.mean(sig_rms_T[m_ns_T]))
    res_NS = float(np.mean(res_rms_T[m_ns_T]))
    sig_SC = float(np.mean(sig_rms_T[m_sc_T]))
    res_SC = float(np.mean(res_rms_T[m_sc_T]))
    unexpl_NS_T = float(100.0 * np.sum((Y21_T[:, m_ns_T] - X21_frac @ DC_T[:, m_ns_T]) ** 2) / np.sum(Y21_T[:, m_ns_T] ** 2))
    unexpl_SC_T = float(100.0 * np.sum((Y21_T[:, m_sc_T] - X21_frac @ DC_T[:, m_sc_T]) ** 2) / np.sum(Y21_T[:, m_sc_T] ** 2))
    unexpl_21 = float(100.0 * np.sum(res21 ** 2) / np.sum(y21_q ** 2))
    unexpl_22 = float(100.0 * np.sum(res22 ** 2) / np.sum(y22_pk ** 2))
    print(f"Above Tc [1.45-1.58K]: signal RMS={sig_NS:.4f}, resid RMS={res_NS:.4f} x10^-5 ({unexpl_NS_T:.1f}% unexplained ~ white noise 12/18=66.7%)")
    print(f"Below Tc [1.30-1.385K]: signal RMS={sig_SC:.4f}, resid RMS={res_SC:.4f} x10^-5 ({unexpl_SC_T:.2f}% of signal power unexplained)")
    print(f"2021 jump y21_q: unexpl power={unexpl_21:.2f}% | 2022 Tc peak: unexpl power={unexpl_22:.2f}% | vs 2022 SC drop={unexpl_sc:.2f}%, 2021 slope={unexpl_slp:.2f}%")
    assert abs(unexpl_SC_T - 17.86) < 0.2 and abs(unexpl_21 - 27.28) < 0.2 and abs(unexpl_22 - 26.28) < 0.2

    # Cross-experiment correlation & dissipation debiasing (14 shared modes)
    r_p18, p_p18 = stats.pearsonr(res21[idx21_c], res22[idx22_c])
    r_s18, p_s18 = stats.spearmanr(res21[idx21_c], res22[idx22_c])
    Xc_mpa, Xc_eta = X21_mpa[idx21_c], X22_eta[idx22_c]
    yc21, yc22 = y21_q[idx21_c], y22_pk[idx22_c]
    res21_14 = yc21 - Xc_mpa @ np.linalg.lstsq(Xc_mpa, yc21, rcond=None)[0]
    res22_14 = yc22 - Xc_eta @ np.linalg.lstsq(Xc_eta, yc22, rcond=None)[0]
    r_p14, p_p14 = stats.pearsonr(res21_14, res22_14)
    X_aug = np.column_stack([Xc_mpa, res22_14])
    coef_aug = np.linalg.lstsq(X_aug, yc21, rcond=None)[0]
    res_aug = yc21 - X_aug @ coef_aug
    rss0, rss_aug = float(np.sum(res21_14 ** 2)), float(np.sum(res_aug ** 2))
    F_aug = ((rss0 - rss_aug) / 1.0) / (rss_aug / 7.0)
    p_Faug = float(1.0 - stats.f.cdf(F_aug, 1, 7))
    se_aug = np.sqrt(np.diag((rss_aug / 7.0) * np.linalg.inv(X_aug.T @ X_aug)))
    tand_res = float(-1.0 / (2.0 * coef_aug[6]))
    se_tand = float(abs(tand_res) * (se_aug[6] / abs(coef_aug[6])))
    print(f"Cross-experiment residual correlation (14 shared): Pearson r={r_p18:+.4f} (p={p_p18:.2e}), Spearman rho={r_s18:+.4f} (p={p_s18:.2e}); 14-mode r={r_p14:+.4f}")
    print(f"  Augmented regression: RMS {np.sqrt(rss0/14):.4f}->{np.sqrt(rss_aug/14):.4f} ({100*(rss0-rss_aug)/rss0:.1f}% var, F(1,7)={F_aug:.2f}, p={p_Faug:.2e}), tan(d)_resid={tand_res:.3f}+/-{se_tand:.3f}")
    y_comb = yc21 + (1.0 / 2.8) * yc22
    c_comb = np.linalg.lstsq(Xc_mpa, y_comb, rcond=None)[0]
    r_comb = y_comb - Xc_mpa @ c_comb
    se_comb = np.sqrt(np.diag((np.sum(r_comb ** 2) / 8.0) * np.linalg.inv(Xc_mpa.T @ Xc_mpa)))
    print(f"  Debiased c66={coef_aug[5]*1e6/c_ghosh[5]*1e5:+.3f}+/-{se_aug[5]*1e6/c_ghosh[5]*1e5:.3f} x10^-5 (t={coef_aug[5]/se_aug[5]:+.2f}); total-diss (tan d=1.4) c66={c_comb[5]*1e6/c_ghosh[5]*1e5:+.3f}+/-{se_comb[5]*1e6/c_ghosh[5]*1e5:.3f} x10^-5 (t={c_comb[5]/se_comb[5]:+.2f})")

    # Point 3 Test A: Mode-assignment sensitivity (dropping |df|>10, 8, 7 kHz + reassignment search within +-25 kHz)
    print("\nPoint 3 Test A — Mode assignment (10-22 kHz mismatched modes & +-25 kHz reassignments):")
    for thresh in (10.0, 8.0, 7.0):
        k21 = [i for i, f in enumerate(f21) if abs(m16[match_idx[f]][0] - f) <= thresh]
        k22 = [i for i, f in enumerate(f22) if abs(m16[match_idx[f]][0] - f) <= thresh]
        X1k = X21_frac[k21]
        Y1k = Y21_T[np.ix_(k21, m_sc_T)]
        uTk = float(100.0 * np.sum((Y1k - X1k @ np.linalg.lstsq(X1k, Y1k, rcond=None)[0]) ** 2) / np.sum(Y1k ** 2))
        yk = y21_q[k21]
        bk = np.linalg.lstsq(X1k, yk, rcond=None)[0]
        rk = yk - X1k @ bk
        u21k = float(100.0 * np.sum(rk ** 2) / np.sum(yk ** 2))
        X2k = X22_eta[k22]
        yk2 = y22_pk[k22]
        rk2 = yk2 - X2k @ np.linalg.lstsq(X2k, yk2, rcond=None)[0]
        u22k = float(100.0 * np.sum(rk2 ** 2) / np.sum(yk2 ** 2))
        ck = sorted(set(f21[i] for i in k21) & set(f22[i] for i in k22))
        rck, pck = stats.pearsonr([rk[k21.index(f21.index(f))] for f in ck], [rk2[k22.index(f22.index(f))] for f in ck])
        print(f"  Drop |df|>{thresh:4.1f} kHz (n21={len(k21)}, n22={len(k22)}): unexpl T_SC={uTk:.2f}%, y21={u21k:.2f}%, y22={u22k:.2f}%, r({len(ck)})={rck:+.3f} (p={pck:.2e})")
        assert uTk > 20.0

    # Constrained vs unconstrained +-25 kHz reassignment search (deterministic)
    rng_a = np.random.default_rng(77)
    cands25 = {f: [j for j in range(len(m16)) if abs(m16[j][0] - f) <= 25.0] for f in all22}
    def run_reassign(with_sc_constraint):
        def sc_fn(imap):
            A1 = np.array([m16[imap[f]][2] for f in f21])
            A2 = np.array([m16[imap[f]][2] for f in f22])
            X1, X2 = 0.5 * A1, 1e5 * (w22[:, None] * A2) / c_ghosh[None, :]
            if np.linalg.cond(X1) > 1e6 or np.linalg.cond(X2) > 1e6:
                return 1e9
            u1 = float(100.0 * np.sum((y21_q - X1 @ np.linalg.lstsq(X1, y21_q, rcond=None)[0]) ** 2) / np.sum(y21_q ** 2))
            u2 = float(100.0 * np.sum((y22_pk - X2 @ np.linalg.lstsq(X2, y22_pk, rcond=None)[0]) ** 2) / np.sum(y22_pk ** 2))
            if not with_sc_constraint:
                return u1
            usc = float(100.0 * np.sum((y22_sc - X2 @ np.linalg.lstsq(X2, y22_sc, rcond=None)[0]) ** 2) / np.sum(y22_sc ** 2))
            return u1 + u2 + 100.0 * max(0.0, usc - 2.0)

        best_m, best_v = dict(match_idx), sc_fn(match_idx)
        for tr in range(100):
            cur = dict(match_idx)
            if tr > 0:
                for _ in range(5):
                    f = all22[int(rng_a.integers(0, len(all22)))]
                    if len(cands25[f]) > 1:
                        nj = cands25[f][int(rng_a.integers(0, len(cands25[f])))]
                        used = {v: k for k, v in cur.items()}
                        if nj not in used:
                            cur[f] = nj
                        elif cur[f] in cands25[used[nj]]:
                            cur[used[nj]], cur[f] = cur[f], nj
            cv = sc_fn(cur)
            imp = True
            while imp:
                imp = False
                for f in all22:
                    used = {v: k for k, v in cur.items()}
                    for j in cands25[f]:
                        if j == cur[f]:
                            continue
                        cand = dict(cur)
                        if j not in used:
                            cand[f] = j
                        elif cur[f] in cands25[used[j]]:
                            cand[used[j]], cand[f] = cur[f], j
                        else:
                            continue
                        v = sc_fn(cand)
                        if v < cv - 1e-9:
                            cur, cv, imp = cand, v, True
                            break
            if cv < best_v:
                best_m, best_v = cur, cv
        A1 = np.array([m16[best_m[f]][2] for f in f21])
        A2 = np.array([m16[best_m[f]][2] for f in f22])
        X1, X2 = 0.5 * A1, 1e5 * (w22[:, None] * A2) / c_ghosh[None, :]
        uT = float(100.0 * np.sum((Y21_T[:, m_sc_T] - X1 @ np.linalg.lstsq(X1, Y21_T[:, m_sc_T], rcond=None)[0]) ** 2) / np.sum(Y21_T[:, m_sc_T] ** 2))
        r1 = y21_q - X1 @ np.linalg.lstsq(X1, y21_q, rcond=None)[0]
        r2 = y22_pk - X2 @ np.linalg.lstsq(X2, y22_pk, rcond=None)[0]
        u1 = float(100.0 * np.sum(r1 ** 2) / np.sum(y21_q ** 2))
        u2 = float(100.0 * np.sum(r2 ** 2) / np.sum(y22_pk ** 2))
        usc = float(100.0 * np.sum((y22_sc - X2 @ np.linalg.lstsq(X2, y22_sc, rcond=None)[0]) ** 2) / np.sum(y22_sc ** 2))
        uslp = float(100.0 * np.sum((slp21 - X1 @ np.linalg.lstsq(X1, slp21, rcond=None)[0]) ** 2) / np.sum(slp21 ** 2))
        rc = float(np.corrcoef(r1[idx21_c], r2[idx22_c])[0, 1])
        frms = float(np.sqrt(np.mean([(m16[best_m[f]][0] - f) ** 2 for f in all22])))
        return frms, uT, u1, u2, usc, uslp, rc

    ra_con = run_reassign(True)
    ra_unc = run_reassign(False)
    print(f"  Reassign +-25 kHz (preserving SC drop <2%): fRMS={ra_con[0]:.2f} kHz | T_SC={ra_con[1]:.2f}%, y21={ra_con[2]:.2f}%, y22={ra_con[3]:.2f}%, SCdrop={ra_con[4]:.2f}%, slp={ra_con[5]:.2f}%, r={ra_con[6]:+.3f}")
    print(f"  Reassign +-25 kHz (unconstrained min y21):  fRMS={ra_unc[0]:.2f} kHz | T_SC={ra_unc[1]:.2f}%, y21={ra_unc[2]:.2f}%, y22={ra_unc[3]:.2f}%, SCdrop={ra_unc[4]:.2f}%, slp={ra_unc[5]:.2f}% (destroys bulk observables!)")
    assert ra_con[1] > 14.0 and ra_unc[4] > 20.0

    # Triplet permutation sensitivity check
    c66_perms = []
    for perm in itertools.permutations([35, 36, 37]):
        imap = dict(match_idx)
        imap[2549], imap[2551], imap[2560] = perm
        Xp = 0.5 * np.array([m16[imap[f]][2] for f in f21])
        bp = np.linalg.lstsq(Xp, y21_q, rcond=None)[0]
        c66_perms.append(float(bp[5]))
    print(f"  Triplet (2549,2551,2560) permutation c66 span: [{min(c66_perms):+.3f}, {max(c66_perms):+.3f}] x10^-5")

    # Point 3 Test B: Sensitivity matrix (eigenvector-tracked L, c_ij MC & Nmax=10 3D misalignment)
    print("\nPoint 3 Test B — Sensitivity matrix (dimensions, moduli, 3D misalignment, general dA):")
    m12_ref = solve_legendre_rus(L_opt, rho_ghosh, c_ghosh, Nmax=12, return_vecs=True)
    ref_v12 = {f: (m12_ref[match_idx[f]][1], m12_ref[match_idx[f]][3]) for f in all22}
    rng_mc = np.random.default_rng(42)
    for lbl_mc, dL_m, dc_m in [("L+-20um, c+-3%", 20e-6, 0.03), ("L+-40um, c+-5%", 40e-6, 0.05)]:
        uT_mc, u21_mc, u22_mc, r_mc = [], [], [], []
        for _ in range(30):
            Lt = L_nom + rng_mc.uniform(-dL_m, dL_m, 3)
            ct = c_ghosh * (1.0 + rng_mc.uniform(-dc_m, dc_m, 6))
            mv = solve_legendre_rus(Lt, rho_ghosh, ct, Nmax=12, return_vecs=True)
            by_blk = {}
            for m in mv:
                by_blk.setdefault(m[1], []).append(m)
            trk = {f: max(by_blk[ref_v12[f][0]], key=lambda m: abs(np.dot(ref_v12[f][1], m[3]))) for f in all22}
            X1m = 0.5 * np.array([trk[f][2] for f in f21])
            X2m = 1e5 * (w22[:, None] * np.array([trk[f][2] for f in f22])) / ct[None, :]
            uT_mc.append(float(100.0 * np.sum((Y21_T[:, m_sc_T] - X1m @ np.linalg.lstsq(X1m, Y21_T[:, m_sc_T], rcond=None)[0]) ** 2) / np.sum(Y21_T[:, m_sc_T] ** 2)))
            r1m = y21_q - X1m @ np.linalg.lstsq(X1m, y21_q, rcond=None)[0]
            r2m = y22_pk - X2m @ np.linalg.lstsq(X2m, y22_pk, rcond=None)[0]
            u21_mc.append(float(100.0 * np.sum(r1m ** 2) / np.sum(y21_q ** 2)))
            u22_mc.append(float(100.0 * np.sum(r2m ** 2) / np.sum(y22_pk ** 2)))
            r_mc.append(float(np.corrcoef(r1m[idx21_c], r2m[idx22_c])[0, 1]))
        print(f"  Eigenvector-tracked MC ({lbl_mc}, n=30): T_SC=[{min(uT_mc):.2f}%, {max(uT_mc):.2f}%], y21=[{min(u21_mc):.2f}%, {max(u21_mc):.2f}%], y22=[{min(u22_mc):.2f}%, {max(u22_mc):.2f}%], r=[{min(r_mc):+.3f}, {max(r_mc):+.3f}]")
        assert min(uT_mc) > 16.0

    # Jointly fitted (L, c_ij) at Nmax=16
    L_jfit = L_nom + np.array([10.1, 10.3, 22.7]) * 1e-6
    c_jfit = c_ghosh * (1.0 + np.array([-1.46, 2.75, -3.00, 0.65, 1.68, 3.00]) * 0.01)
    m16_jf = solve_legendre_rus(L_jfit, rho_ghosh, c_jfit, Nmax=16)
    X21_jf = 0.5 * np.array([m16_jf[match_idx[f]][2] for f in f21])
    X22_jf = 1e5 * (w22[:, None] * np.array([m16_jf[match_idx[f]][2] for f in f22])) / c_jfit[None, :]
    uT_jf = float(100.0 * np.sum((Y21_T[:, m_sc_T] - X21_jf @ np.linalg.lstsq(X21_jf, Y21_T[:, m_sc_T], rcond=None)[0]) ** 2) / np.sum(Y21_T[:, m_sc_T] ** 2))
    b21_jf = np.linalg.lstsq(X21_jf, y21_q, rcond=None)[0]
    r21_jf = y21_q - X21_jf @ b21_jf
    se21_jf = np.sqrt(np.diag((np.sum(r21_jf ** 2) / 12.0) * np.linalg.inv(X21_jf.T @ X21_jf)))
    r22_jf = y22_pk - X22_jf @ np.linalg.lstsq(X22_jf, y22_pk, rcond=None)[0]
    f_rms_jf = float(np.sqrt(np.mean([(m16_jf[match_idx[f]][0] - f) ** 2 for f in all22])))
    print(f"  Jointly fitted (L, c_ij) @Nmax=16 (fRMS={f_rms_jf:.2f} kHz): T_SC={uT_jf:.2f}%, c66={b21_jf[5]:+.3f}+/-{se21_jf[5]:.3f} (t={b21_jf[5]/se21_jf[5]:+.2f}), r={np.corrcoef(r21_jf[idx21_c], r22_jf[idx22_c])[0,1]:+.4f}")

    # 3D crystallographic misalignment at Nmax=10 (unblocked, breaking D2h parity)
    m0_10 = solve_unblocked_4th_rank(L_opt, rho_ghosh, c_ghosh, (0.0, 0.0, 0.0), Nmax=10, n_modes=65)
    vref_10 = {f: m0_10[match_idx[f]][2] for f in all22}
    for angs in [(2.0, 2.0, 2.0), (5.0, 5.0, 5.0)]:
        mr = solve_unblocked_4th_rank(L_opt, rho_ghosh, c_ghosh, angs, Nmax=10, n_modes=65)
        X1r = 0.5 * np.array([max(mr, key=lambda m: abs(np.dot(vref_10[f], m[2])))[1] for f in f21])
        X2r = 1e5 * (w22[:, None] * np.array([max(mr, key=lambda m: abs(np.dot(vref_10[f], m[2])))[1] for f in f22])) / c_ghosh[None, :]
        uTr = float(100.0 * np.sum((Y21_T[:, m_sc_T] - X1r @ np.linalg.lstsq(X1r, Y21_T[:, m_sc_T], rcond=None)[0]) ** 2) / np.sum(Y21_T[:, m_sc_T] ** 2))
        r1r = y21_q - X1r @ np.linalg.lstsq(X1r, y21_q, rcond=None)[0]
        r2r = y22_pk - X2r @ np.linalg.lstsq(X2r, y22_pk, rcond=None)[0]
        rscr = y22_sc - X2r @ np.linalg.lstsq(X2r, y22_sc, rcond=None)[0]
        print(f"  3D misalignment {angs} deg (@Nmax=10): T_SC={uTr:.2f}%, y21={100*np.sum(r1r**2)/np.sum(y21_q**2):.2f}%, y22={100*np.sum(r2r**2)/np.sum(y22_pk**2):.2f}%, SCdrop={100*np.sum(rscr**2)/np.sum(y22_sc**2):.2f}%, r={np.corrcoef(r1r[idx21_c], r2r[idx22_c])[0,1]:+.3f}")
        assert uTr > 17.0

    # General zero-sum sensitivity-matrix error simulation (showing degeneracy with r<0!)
    P21_perp = np.eye(18) - X21_frac @ np.linalg.pinv(X21_frac)
    P22_perp = np.eye(18) - X22_eta @ np.linalg.pinv(X22_eta)
    rng_da = np.random.default_rng(123)
    for sigA in (0.05, 0.10):
        u21s, u22s, uscs, rcs = [], [], [], []
        for _ in range(400):
            dA_all = {}
            for f in all22:
                v = rng_da.normal(0.0, sigA, 6)
                v -= np.mean(v)
                dA_all[f] = v
            r1s = P21_perp @ (0.5 * np.array([dA_all[f] for f in f21]) @ b21_q)
            r2s = P22_perp @ ((1e5 * (w22[:, None] * np.array([dA_all[f] for f in f22])) / c_ghosh[None, :]) @ eta_pk_hat)
            rscs = P22_perp @ ((1e5 * (w22[:, None] * np.array([dA_all[f] for f in f22])) / c_ghosh[None, :]) @ eta_sc_hat)
            u21s.append(100.0 * np.sum(r1s ** 2) / np.sum(y21_q ** 2))
            u22s.append(100.0 * np.sum(r2s ** 2) / np.sum(y22_pk ** 2))
            uscs.append(100.0 * np.sum(rscs ** 2) / np.sum(y22_sc ** 2))
            rcs.append(float(np.corrcoef(r1s[idx21_c], r2s[idx22_c])[0, 1]))
        print(f"  Isotropic dA error sim (sigma_A={sigA:.2f}): med unexpl y21={np.median(u21s):.2f}%, y22={np.median(u22s):.2f}%, SCdrop={np.median(uscs):.2f}%, med r={np.median(rcs):+.3f}")

    # Point 3 Test C: Multi-sweep T-shift and curve-scatter propagation
    print("\nPoint 3 Test C — Multi-sweep T offsets & curve-scatter propagation:")
    Ts_sc = T_ext[m_sc_T]
    def fit_with_dT(dT_vec):
        Y_sh = np.zeros((18, len(Ts_sc)))
        for k, f in enumerate(f21):
            T, y = d21[f][:, 0], d21[f][:, 1]
            pN = np.polyfit(T[(T >= 1.43) & (T <= 1.58)], y[(T >= 1.43) & (T <= 1.58)], 1)
            Y_sh[k] = np.interp(Ts_sc + dT_vec[k], T, y - np.polyval(pN, T))
        r = Y_sh - X21_frac @ np.linalg.lstsq(X21_frac, Y_sh, rcond=None)[0]
        return float(100.0 * np.sum(r ** 2) / np.sum(Y_sh ** 2))
    res_dT10 = minimize(fit_with_dT, np.zeros(18), bounds=[(-0.010, 0.010)] * 18, method="L-BFGS-B")
    res_dT20 = minimize(fit_with_dT, np.zeros(18), bounds=[(-0.020, 0.020)] * 18, method="L-BFGS-B")
    rng_dig = np.random.default_rng(101)
    sim_rss = []
    for _ in range(500):
        dy = np.zeros(18)
        for k, f in enumerate(f21):
            T = d21[f][:, 0]
            mN = (T >= 1.43) & (T <= 1.58)
            mS = (T >= 1.30) & (T <= 1.385)
            eN = rng_dig.normal(0.0, ns_rms21[k], np.sum(mN))
            eS = rng_dig.normal(0.0, sc_pt_sig21[k], np.sum(mS))
            dy[k] = np.polyval(np.polyfit(T[mS], eS, 2), 1.405) - np.polyval(np.polyfit(T[mN], eN, 1), 1.405)
        sim_rss.append(float(np.sum((P21_perp @ dy) ** 2)))
    sim_rms = float(np.sqrt(np.mean(sim_rss) / 18.0))
    same_sweep_dt = float(np.max(np.abs(d21[2364][:, 0] - d21[2770][:, 0])))
    print(f"  18 free per-mode T shifts: +-10 mK -> T_SC={res_dT10.fun:.2f}%, +-20 mK -> T_SC={res_dT20.fun:.2f}% (2364 & 2770 same-sweep max|dT|={same_sweep_dt:.2e} K)")
    print(f"  Propagated curve-scatter noise in y21_q residual RMS: {sim_rms:.4f} x10^-5 ({100*(sim_rms/rms21)**2:.2f}% of observed residual variance)")
    assert res_dT10.fun > 12.0 and (sim_rms / rms21) ** 2 < 0.03

    # Mode-level anomalies (2770 vs 2817, 2364 upward jump, and 3D single-point octant scan p-value)
    deta_pub = np.array([+1.16, +0.64, +0.91, -0.056, -0.004, -0.029])
    m16_nom = solve_legendre_rus(L_nom, rho_ghosh, c_ghosh, Nmax=16)
    max_p22_band = max(
        2.0 * np.pi * fc * 1e3 * np.sum(a * deta_pub / c_ghosh) * 1e5
        for fc, _, a in m16_nom if 2580.0 <= fc <= 2900.0
    )
    pk_2770 = float(np.max(d22[2770][(d22[2770][:, 0] >= 1.34) & (d22[2770][:, 0] <= 1.44), 1]) - np.interp(1.45, d22[2770][:, 0], d22[2770][:, 1]))
    pk_2817 = float(np.max(d22[2817][(d22[2817][:, 0] >= 1.34) & (d22[2817][:, 0] <= 1.44), 1]) - np.interp(1.45, d22[2817][:, 0], d22[2817][:, 1]))
    pN_2364 = np.polyfit(d21[2364][(d21[2364][:, 0] >= 1.43) & (d21[2364][:, 0] <= 1.58), 0], d21[2364][(d21[2364][:, 0] >= 1.43) & (d21[2364][:, 0] <= 1.58), 1], 1)
    jump_2364_1395 = float(np.interp(1.395, d21[2364][:, 0], d21[2364][:, 1]) - np.polyval(pN_2364, 1.395))
    print(f"\nMode-level anomalies:")
    print(f"  2770 kHz (df={m16[match_idx[2770]][0]-2770:+.2f} kHz): peak={pk_2770:+.2f}, res21={res21[f21.index(2770)]:+.2f}, res22={res22[f22.index(2770)]:+.2f} x10^-5")
    print(f"  2817 kHz (df={m16[match_idx[2817]][0]-2817:+.2f} kHz): peak={pk_2817:+.2f} (max pred22 in [2580,2900] kHz = {max_p22_band:+.2f} x10^-5)")
    print(f"  2364 kHz (df={m16[match_idx[2364]][0]-2364:+.2f} kHz): upward jump @1.395K = {jump_2364_1395:+.3f} (quad extrap={y21_q[f21.index(2364)]:+.3f}, res21={res21[f21.index(2364)]:+.2f}, res22={res22[f22.index(2364)]:+.2f} x10^-5)")
    assert pk_2770 > 2.0 and pk_2817 < 0.1 and max_p22_band < 0.40 and jump_2364_1395 > 0.40

    # 3D single-point octant scan permutation p-value (honest negative localization check)
    ng = 9
    ug, _ = leggauss(ng)
    n1_12 = 13
    Pn12 = np.sqrt((2 * np.arange(n1_12) + 1) / 2.0)
    Phi_g = np.array([Pn12[n] * legval(ug, np.eye(n1_12)[n]) for n in range(n1_12)])
    dPhi_g = np.array([Pn12[n] * (legval(ug, legder(np.eye(n1_12)[n])) if n > 0 else np.zeros(ng)) for n in range(n1_12)])
    sx12, sy12, sz12 = 2.0 / L_opt[0], 2.0 / L_opt[1], 2.0 / L_opt[2]
    D_all = np.zeros((18, ng, ng, ng))
    for k_m, f in enumerate(f22):
        _, _, _, vec, basis, ev = m12_ref[match_idx[f]]
        exx = np.zeros((ng, ng, ng)); eyy = np.zeros((ng, ng, ng)); ezz = np.zeros((ng, ng, ng))
        for coef, (c, p, q, r) in zip(vec, basis):
            if abs(coef) < 1e-12:
                continue
            if c == 0:
                exx += coef * sx12 * np.einsum("i,j,k->ijk", dPhi_g[p], Phi_g[q], Phi_g[r])
            elif c == 1:
                eyy += coef * sy12 * np.einsum("i,j,k->ijk", Phi_g[p], dPhi_g[q], Phi_g[r])
            elif c == 2:
                ezz += coef * sz12 * np.einsum("i,j,k->ijk", Phi_g[p], Phi_g[q], dPhi_g[r])
        ep = exx + eyy
        D_all[k_m] = (19.1e6 * ep ** 2 + 9.1e6 * ezz ** 2 + 2.0 * 14.2e6 * ep * ezz) / ev * 1e5
    V_oct = []
    for ix in range(ng // 2, ng):
        for iy in range(ng // 2, ng):
            for iz in range(ng // 2, ng):
                v = P22_perp @ D_all[:, ix, iy, iz]
                nrm = np.linalg.norm(v)
                if nrm > 1e-9:
                    V_oct.append(v / nrm)
    V_oct = np.array(V_oct)
    max_r_obs = float(np.max(V_oct @ (res22 / np.linalg.norm(res22))))
    rng_sp = np.random.default_rng(42)
    Z = P22_perp @ rng_sp.standard_normal((18, 5000))
    Z /= np.linalg.norm(Z, axis=0, keepdims=True)
    p_spatial = float(np.mean(np.max(V_oct @ Z, axis=0) >= max_r_obs))
    print(f"  3D single-point octant scan ({len(V_oct)} pts): max r(res22)={max_r_obs:.4f}, look-elsewhere p={p_spatial:.4f}")
    assert p_spatial > 0.05

    # ==========================================================================
    # PILLAR 3: FOUR-WAY QUANTITATIVE AUDIT OF KURIHARA ET AL. (2026) [2607.01720]
    # ==========================================================================
    print("\n" + "=" * 78)
    print("3. QUANTITATIVE AUDIT OF KURIHARA ET AL. (2026) [arXiv:2607.01720]")
    print("=" * 78)
    kur = load_gz("kurihara_2026_raw.json.gz")
    DB_TO_NP = np.log(10.0) / 20.0
    rho_kur = 5960.0
    v_T_lup = np.sqrt(51.5e9 / rho_kur)

    def rise_drop(arr):
        T, a = arr[:, 0], arr[:, 1]
        a15 = float(np.median(a[T >= 13.5]))
        atc = float(np.median(a[(T >= 1.38) & (T <= 1.55)]))
        alo = float(np.median(a[T <= T.min() + 0.15]))
        return atc - a15, atc - alo

    f1a = {k: np.array(v) for k, v in kur["fig1a_dB_m"].items()}
    r_T, d_T = rise_drop(f1a["T_150"])
    r_11, d_11 = rise_drop(f1a["11_108"])
    r_66, d_66 = rise_drop(f1a["66_158"])

    ratio_66_T = r_66 / r_T
    pred_A2g_52 = (158.0 / 150.0) ** 2 * (52.0 / 65.5) ** 1.5
    pred_A2g_34 = (158.0 / 150.0) ** 2 * (34.5 / 65.5) ** 1.5
    eta_11_rise = 2.0 * (r_11 * DB_TO_NP) * rho_kur * (np.sqrt(233e9 / rho_kur) ** 3) / (2.0 * np.pi * 108e6) ** 2
    eta_66_drop = 2.0 * (d_66 * DB_TO_NP) * rho_kur * (np.sqrt(65.5e9 / rho_kur) ** 3) / (2.0 * np.pi * 158e6) ** 2
    eta_T_rise_51 = 2.0 * (r_T * DB_TO_NP) * rho_kur * (v_T_lup ** 3) / (2.0 * np.pi * 150e6) ** 2
    print(f"Fig 1(a) symmetry test:")
    print(f"  da_T(150MHz)  = +{r_T:.1f} dB/m (drop {d_T:.1f}), eta_T(51.5GPa) = {eta_T_rise_51:.4f} Pa*s")
    print(f"  da_11(108MHz) = +{r_11:.1f} dB/m (omega_xy=0!),  eta_11(233GPa) = {eta_11_rise:.4f} Pa*s")
    print(f"  da_66(158MHz) = +{r_66:.1f} dB/m (drop {d_66:.1f}), eta_66(drop)   = {eta_66_drop:.4f} Pa*s")
    print(f"  da_66 / da_T  = {ratio_66_T:.5f} vs A2g rotation pred {pred_A2g_52:.4f} (52GPa, {pred_A2g_52/ratio_66_T:.0f}x) / {pred_A2g_34:.4f} (34.5GPa, {pred_A2g_34/ratio_66_T:.0f}x)")
    assert pred_A2g_34 / ratio_66_T > 70.0 and eta_11_rise > 0.55

    def f_fl(t, a0, B, bg):
        return bg + a0 / (1.0 + B * t ** 2)

    def f_ising(t, c, Tc0, bg):
        return bg + c / (t - Tc0)

    def f_ising_fix(t, c, bg):
        return bg + c / (t + 1.7)

    print("\nFig 2(a) multi-frequency normal-state [1.5, 15.0K] FL vs Ising fits:")
    for fs in ["150", "121", "72", "40"]:
        arr = np.array(kur["fig2a_alpha_freq_dB_m"][fs])
        m = (arr[:, 0] >= 1.50) & (arr[:, 0] <= 15.0)
        T, a = arr[m, 0], arr[m, 1]
        pf, _ = curve_fit(f_fl, T, a, p0=[a.max() - a.min(), 0.08, a.min()], maxfev=10000)
        pi0, _ = curve_fit(lambda t, c, Tc0: c / (t - Tc0), T, a, p0=[10000, -1.7], bounds=([0, -20], [1e7, 1.4]), maxfev=10000)
        rf = float(np.sqrt(np.mean((a - f_fl(T, *pf)) ** 2)))
        ri0 = float(np.sqrt(np.mean((a - pi0[0] / (T - pi0[1])) ** 2)))
        w = 2.0 * np.pi * float(fs) * 1e6
        eta0_51 = 2.0 * (pf[0] * DB_TO_NP) * rho_kur * (v_T_lup ** 3) / w ** 2
        print(f"  f={int(fs):3d} MHz (n={len(T):4d}): FL B={pf[1]:.4f} K^-2, bg={pf[2]:+7.1f} dB/m, eta0={eta0_51:.4f} Pa*s, RMS={rf:5.1f} vs Ising RMS={ri0:5.1f} dB/m")
        assert rf < ri0

    print("\nFig 3 tau(T) normal-state [1.5, 15.0K] FL+bg vs Kurihara linear-T Ising:")
    for fs in ["150", "121", "72", "40"]:
        arr = np.array(kur["fig3_tau_ns"][fs])
        m = (arr[:, 0] >= 1.50) & (arr[:, 0] <= 15.0) & (arr[:, 1] > 0.005)
        T, tau = arr[m, 0], arr[m, 1]
        p_lin, _ = curve_fit(lambda t, c0, c1: 1.0 / (c0 + c1 * t), T, tau, p0=[5.0, 2.5])
        p_flbg, _ = curve_fit(lambda t, c0, c2, tb: 1.0 / (c0 + c2 * t ** 2) + tb, T, tau, p0=[7.0, 0.5, 0.01], bounds=([0, 0, -0.05], [50, 20, 0.08]))
        rms_l = float(np.sqrt(np.mean((tau - 1.0 / (p_lin[0] + p_lin[1] * T)) ** 2)) * 1e3)
        rms_fb = float(np.sqrt(np.mean((tau - (1.0 / (p_flbg[0] + p_flbg[1] * T ** 2) + p_flbg[2])) ** 2)) * 1e3)
        print(f"  f={int(fs):3d} MHz: Ising(Tc0={-p_lin[0]/p_lin[1]:+.2f}K) RMS={rms_l:.3f} ps vs FL+bg(B={p_flbg[1]/p_flbg[0]:.4f} K^-2, tau_bg={p_flbg[2]*1e3:+.2f} ps) RMS={rms_fb:.3f} ps")
        assert rms_fb < rms_l

    print("\nFig 2(c) 121 MHz high-field (Tmin..15K) T->0 saturation test (FL vs Kurihara Ising):")
    w121 = 2.0 * np.pi * 121e6
    for hkey in ["10T", "2.0T", "1.5T"]:
        arr = np.array(kur["fig2c_alpha_H_121MHz_dB_m"][hkey])
        T, a = arr[:, 0], arr[:, 1]
        a15 = float(np.median(a[T >= 13.5]))
        a142 = float(np.median(a[(T >= 1.38) & (T <= 1.52)]))
        alo = float(np.median(a[T <= T.min() + 0.15]))
        sat_ratio = (alo - a15) / (a142 - a15)
        pf, _ = curve_fit(f_fl, T, a, p0=[8000, 0.08, a15], maxfev=10000)
        pi, _ = curve_fit(f_ising, T, a, p0=[20000, -1.7, a15], bounds=([0, -30, -1e5], [1e8, 0.2, 1e5]), maxfev=10000)
        pif, _ = curve_fit(f_ising_fix, T, a, p0=[20000, a15])
        m_lo = T <= 1.5
        rf, rf_lo = float(np.sqrt(np.mean((a - f_fl(T, *pf)) ** 2))), float(np.sqrt(np.mean((a[m_lo] - f_fl(T[m_lo], *pf)) ** 2)))
        ri, ri_lo = float(np.sqrt(np.mean((a - f_ising(T, *pi)) ** 2))), float(np.sqrt(np.mean((a[m_lo] - f_ising(T[m_lo], *pi)) ** 2)))
        rif, rif_lo = float(np.sqrt(np.mean((a - f_ising_fix(T, *pif)) ** 2))), float(np.sqrt(np.mean((a[m_lo] - f_ising_fix(T[m_lo], *pif)) ** 2)))
        eta0_51 = 2.0 * (pf[0] * DB_TO_NP) * rho_kur * (v_T_lup ** 3) / w121 ** 2
        print(f"  {hkey:4s} (n={len(T):4d}, Tmin={T.min():.2f}K): sat_ratio={sat_ratio:.3f} | FL B={pf[1]:.4f}, eta0={eta0_51:.4f}, RMS={rf:.1f} (T<1.5: {rf_lo:.1f}) | Ising(free Tc0={pi[1]:.2f}K) RMS={ri:.1f} ({ri_lo:.1f}) | Ising(-1.7) RMS={rif:.1f} ({rif_lo:.1f})")
        assert rf < ri and rf_lo * 3.4 < rif_lo

    # Unreported high-frequency elastic anomalies: C_11 (108 MHz), C_66 (158 MHz), C_T (121 MHz 0T-10T)
    ct_1b = np.array(kur["fig1b_dCC_1e5"]["T_150"])
    ct_1b_change_pct = float((np.median(ct_1b[ct_1b[:, 0] >= 14.0, 1]) - np.median(ct_1b[(ct_1b[:, 0] >= 1.38) & (ct_1b[:, 0] <= 1.50), 1])) * 1e-3)
    c11_arr = np.array(kur["fig1b_dCC_1e5"]["11_108"])
    c11_above = c11_arr[(c11_arr[:, 0] >= 1.44) & (c11_arr[:, 0] <= 1.64), 1]
    c11_below = c11_arr[(c11_arr[:, 0] >= 1.32) & (c11_arr[:, 0] <= 1.42), 1]
    c11_below_flat = c11_arr[(c11_arr[:, 0] >= 1.32) & (c11_arr[:, 0] <= 1.41), 1]
    c11_step = float(np.median(c11_below) - np.median(c11_above))
    c11_mpa = c11_step * 1e-5 * 233e3
    mNn = (c11_arr[:, 0] >= 1.46) & (c11_arr[:, 0] <= 2.2)
    mSn = (c11_arr[:, 0] >= 1.00) & (c11_arr[:, 0] <= 1.38)
    c11_dslp_mpa = float((np.polyfit(c11_arr[mSn, 0], c11_arr[mSn, 1], 1)[0] - np.polyfit(c11_arr[mNn, 0], c11_arr[mNn, 1], 1)[0]) * 1e-5 * 233e3)

    uy_11 = np.unique(np.round(c11_arr[(c11_arr[:, 0] >= 1.25) & (c11_arr[:, 0] <= 1.70), 1], 5))
    qgrid_11 = float(np.median(np.diff(uy_11)))
    u_c11, p_mwu_c11 = stats.mannwhitneyu(c11_below, c11_above, alternative="two-sided")
    a11_arr = f1a["11_108"]
    a11_ns_med = float(np.median(a11_arr[(a11_arr[:, 0] >= 1.45) & (a11_arr[:, 0] <= 1.65), 1]))
    a11_sc_max = float(np.max(a11_arr[(a11_arr[:, 0] >= 1.30) & (a11_arr[:, 0] <= 1.44), 1]))
    rng_c11 = np.random.default_rng(12345)
    c11_boot_summary = []
    for wlbl, (a1, a2), (b1, b2) in [
        ("narrow [1.32,1.42] vs [1.44,1.64]", (1.44, 1.64), (1.32, 1.42)),
        ("wide   [1.00,1.42] vs [1.44,2.20]", (1.44, 2.20), (1.00, 1.42)),
        ("full   [0.80,1.42] vs [1.44,2.50]", (1.44, 2.50), (0.80, 1.42)),
    ]:
        ab = c11_arr[(c11_arr[:, 0] >= a1) & (c11_arr[:, 0] <= a2)]
        bl = c11_arr[(c11_arr[:, 0] >= b1) & (c11_arr[:, 0] <= b2)]
        st_lin = float(np.polyval(np.polyfit(bl[:, 0], bl[:, 1], 1), 1.43) - np.polyval(np.polyfit(ab[:, 0], ab[:, 1], 1), 1.43))
        st_q = np.empty(2000)
        for k_b in range(2000):
            ia = rng_c11.integers(0, len(ab), len(ab))
            ib_k = rng_c11.integers(0, len(bl), len(bl))
            ya = ab[ia, 1] + rng_c11.uniform(-0.5 * qgrid_11, 0.5 * qgrid_11, len(ab))
            yb = bl[ib_k, 1] + rng_c11.uniform(-0.5 * qgrid_11, 0.5 * qgrid_11, len(bl))
            xa, xb = ab[ia, 0] - 1.43, bl[ib_k, 0] - 1.43
            ma_x, ma_y = xa.mean(), ya.mean()
            mb_x, mb_y = xb.mean(), yb.mean()
            sa = np.dot(xa - ma_x, ya - ma_y) / np.dot(xa - ma_x, xa - ma_x)
            sb = np.dot(xb - mb_x, yb - mb_y) / np.dot(xb - mb_x, xb - mb_x)
            st_q[k_b] = (mb_y - sb * mb_x) - (ma_y - sa * ma_x)
        ci_q = np.percentile(st_q, [2.5, 97.5])
        c11_boot_summary.append((wlbl, st_lin, float(ci_q[0]), float(ci_q[1])))

    c66_arr = np.array(kur["fig1b_dCC_1e5"]["66_158"])
    c66_step = float(np.median(c66_arr[(c66_arr[:, 0] >= 1.20) & (c66_arr[:, 0] <= 1.38), 1]) - np.median(c66_arr[(c66_arr[:, 0] >= 1.46) & (c66_arr[:, 0] <= 1.70), 1]))

    c0d = np.array(kur["fig2d_CT_H_121MHz_1e10Pa"]["0T"])
    c10d = np.array(kur["fig2d_CT_H_121MHz_1e10Pa"]["10T"])
    Tg = np.linspace(0.35, 14.5, 284)
    def smooth_med(arr, grid, hw=0.05):
        return np.array([np.median(arr[np.abs(arr[:, 0] - t) <= hw, 1]) if np.any(np.abs(arr[:, 0] - t) <= hw) else np.nan for t in grid])
    y0d, y10d = smooth_med(c0d, Tg), smooth_med(c10d, Tg)
    mal = (Tg >= 2.0) & (Tg <= 14.0) & np.isfinite(y0d) & np.isfinite(y10d)
    diff_0_10 = (y0d - (y10d - np.median(y10d[mal] - y0d[mal]))) / 3.445
    ms_90 = (Tg >= 0.90) & (Tg <= 1.38) & np.isfinite(diff_0_10)
    ms_70 = (Tg >= 0.70) & (Tg <= 1.38) & np.isfinite(diff_0_10)
    slp_121_90 = float(np.polyfit(Tg[ms_90], diff_0_10[ms_90], 1)[0])
    slp_121_70 = float(np.polyfit(Tg[ms_70], diff_0_10[ms_70], 1)[0])
    print(f"\nHigh-frequency elastic anomalies extracted from Kurihara Figs 1(b) & 2(d):")
    print(f"  Fig 1(b) 150 MHz C_T calibration check (1.42->15K): {ct_1b_change_pct:+.4f}% (grid={qgrid_11:.3f} x10^-5)")
    print(f"  C_11 (108 MHz): sharp step = {c11_step:+.2f} +/- {0.5*qgrid_11:.2f} x10^-5 ({c11_mpa:+.2f} +/- {0.5*qgrid_11*1e-5*233e3:.2f} MPa @233 GPa), slope break = {c11_dslp_mpa:+.1f} MPa/K")
    print(f"    Mann-Whitney U={u_c11:.1f} (p={p_mwu_c11:.2e}); alpha_11 max_SC - med_NS = {a11_sc_max - a11_ns_med:+.1f} dB/m (zero positive peak)")
    for wlbl, st_lin, c_lo, c_hi in c11_boot_summary:
        print(f"    Detrended + quant-jittered bootstrap ({wlbl}): step@1.43K = {st_lin:+.2f}, 95% CI = [{c_lo:+.2f}, {c_hi:+.2f}] x10^-5")
    print(f"  C_66 (158 MHz): step = {c66_step:+.2f} +/- {0.5*qgrid_11:.2f} x10^-5")
    print(f"  C_T (121 MHz, 0T-10T): slope break = {slp_121_70*1e4:+.2f}..{slp_121_90*1e4:+.2f} x10^-4/K ({slp_121_70*51.5e3:+.1f}..{slp_121_90*51.5e3:+.1f} MPa/K @51.5 GPa; {slp_121_70*34.5e3:+.1f}..{slp_121_90*34.5e3:+.1f} @34.5 GPa)")
    assert abs(c11_step - (-3.09)) < 0.2 and p_mwu_c11 < 1e-80 and a11_sc_max < a11_ns_med

    # ==========================================================================
    # PILLAR 4: FACTOR-OF-2 LUPIEN (2001) FIX & REVISED #9807 c66 AUDIT
    # ==========================================================================
    print("\n" + "=" * 78)
    print("4. LUPIEN (2001) FACTOR-OF-2 VISCOSITY FIX & REVISED #9807 c66 AUDIT")
    print("=" * 78)
    lup = load_gz("lupien_2001_raw.json.gz")
    arr103 = np.array(lup["fig1_t100_103p4"])
    arr169 = np.array(lup["fig1_t100_169p0_b0"])
    f2_t100 = np.array(lup["fig2_t100_169p0_mP_raw"])
    f2_l100 = np.array(lup["fig2_l100_82p9_mP_raw"])
    f2_t110 = np.array(lup["fig2_t110_38p55_mP_raw"])

    m_sc = (f2_t100[:, 0] >= 0.5) & (f2_t100[:, 0] <= 1.95)
    Y0_raw = float(np.median(f2_t100[m_sc, 1] / np.interp(f2_t100[m_sc, 0], arr169[:, 0], arr169[:, 1])))
    Y0_corr = 2.0 * Y0_raw
    eta_l100_corr = 2.0 * float(np.interp(1.37, f2_l100[:, 0], f2_l100[:, 1])) / 1e4
    eta_t110_corr = 2.0 * float(np.interp(1.37, f2_t110[:, 0], f2_t110[:, 1])) / 1e4
    print(f"Scale factor Y0: raw = {Y0_raw:.4f} mP -> 2x-corrected = {Y0_corr:.4f} mP")
    print(f"2x-corrected viscosities at Tc=1.37K: T110 = {eta_t110_corr:.4f} Pa*s, L100 = {eta_l100_corr:.4f} Pa*s")
    assert abs(Y0_raw - 3.236) < 0.01 and abs(eta_t110_corr - 0.500) < 0.02

    T103, y103 = arr103[:, 0], arr103[:, 1]
    y169_at_103 = np.interp(T103, arr169[:, 0], arr169[:, 1])
    m_ns = (T103 >= 1.46) & (T103 <= 1.99)
    m_sc1 = (T103 >= 1.15) & (T103 <= 1.35)
    m_sc2 = (T103 >= 1.00) & (T103 <= 1.35)
    diff_sc2 = y103[m_sc2] - y169_at_103[m_sc2]
    print(f"Empirical y103 - y169 on [1.00, 1.35]K (n={np.sum(m_sc2)}): {np.mean(diff_sc2):+.4f} +/- {np.std(diff_sc2)/np.sqrt(len(diff_sc2)):.4f}")

    m_joint = m_ns | m_sc1
    y103_j, y169_j, is_sc = y103[m_joint], y169_at_103[m_joint], m_sc1[m_joint]

    def profile_chi2(Y0, delta_130, sigma_y=0.010, allow_kappa=True):
        dvec = np.where(is_sc, delta_130, 0.0)
        def obj(params):
            eps = params[0]
            kap = params[1] if allow_kappa else 1.0
            pred = kap * (y169_j + (dvec - eps * (1.0 - y169_j)) / (Y0 - eps))
            return float(np.sum(((y103_j - pred) / sigma_y) ** 2))
        best = 1e18
        for eps0 in [-10.0, -1.0, 0.0, 0.5, 1.5, Y0 * 0.5]:
            if eps0 >= Y0 - 0.05:
                continue
            bnds = [(-500.0, Y0 - 0.05), (0.98, 1.02)] if allow_kappa else [(-500.0, Y0 - 0.05)]
            x0 = [eps0, 1.0] if allow_kappa else [eps0]
            res = minimize(obj, x0, bounds=bnds, method="L-BFGS-B")
            if res.fun < best:
                best = float(res.fun)
        return best

    w1, w2, w3 = 2.0 * np.pi * 2.5e6, 2.0 * np.pi * 169.0e6, 2.0 * np.pi * 103.4e6
    D_nom = 1.1462e6 - 0.02572e6
    ts = np.logspace(-10, -6, 20000)
    phi_diff = ((w2 ** 2 - w3 ** 2) / (w2 ** 2 - w1 ** 2)) * ts * (1.0 + (w1 * ts) ** 2) / (1.0 + (w3 * ts) ** 2)
    delta_global_nom_mP = float(np.min(phi_diff) * D_nom * 1e4)
    assert abs(delta_global_nom_mP - 0.5216) < 0.001

    scenarios = [
        ("Null (delta=0)",             0.0000),
        ("Extreme -2sig/+50% global",  0.3632),
        ("Conserv -1sig/+25% global",  0.4424),
        ("Nominal global bound",       0.5216),
        ("Conserv -1sig/+25% constr",  0.7398),
        ("Nominal constrained bound",  0.9988),
        ("Single-Debye (tau=6.25ns)",  2.5310),
    ]
    print(f"\nProfiled chi^2 (n={len(y103_j)}, sigma_y=0.010, kappa in [0.98, 1.02]):")
    chi2_null = profile_chi2(Y0_corr, 0.0, allow_kappa=True)
    for cname, d130 in scenarios:
        cr = profile_chi2(Y0_raw, d130, allow_kappa=True)
        cc = profile_chi2(Y0_corr, d130, allow_kappa=True)
        ratio = cr / cc if d130 > 0 else 1.0
        print(f"  {cname:27s} (delta={d130:.4f} mP): raw chi2={cr:8.1f} -> 2x-corr chi2={cc:8.1f} (reduction {ratio:5.2f}x)")

    def find_dc66_thresh(target_dchi2):
        lo, hi = 0.05, 0.60
        for _ in range(30):
            mid = 0.5 * (lo + hi)
            if profile_chi2(Y0_corr, mid, allow_kappa=True) - chi2_null < target_dchi2:
                lo = mid
            else:
                hi = mid
        d_th = 0.5 * (lo + hi)
        return d_th, d_th / delta_global_nom_mP * (D_nom / 1e6) + 0.02572

    d3, dc3 = find_dc66_thresh(9.0)
    d5, dc5 = find_dc66_thresh(25.0)
    se6_c66_mpa = float(se21_ols[5] * 1e-5 * c_ghosh[5] / 1e6)
    se4_c66_mpa = float(se4_ols[3] * 1e-5 * c_ghosh[5] / 1e6)
    print(f"After 2x fix: 3-sigma exclusion requires delta >= {d3:.3f} mP (dc66 >= {dc3:.3f} MPa = {dc3*1e6/c_ghosh[5]*1e5:.2f} x10^-5); 5-sigma requires delta >= {d5:.3f} mP (dc66 >= {dc5:.3f} MPa = {dc5*1e6/c_ghosh[5]*1e5:.2f} x10^-5)")
    print(f"  Compare Ghosh c66 lack-of-fit SE: +/-{se6_c66_mpa:.3f} MPa (6-param) / +/-{se4_c66_mpa:.3f} MPa (4-param B1g=c44=0)")
    assert 0.55 < dc3 < 0.62 and 0.83 < dc5 < 0.90

    print("\n" + "=" * 78)
    print(f"ALL VERIFICATION ASSERTIONS PASSED in {time.time() - t_start:.2f} s.")
    print("=" * 78)


if __name__ == "__main__":
    main()
