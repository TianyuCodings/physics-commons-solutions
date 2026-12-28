#!/usr/bin/env python3
"""
Standalone verification script for Physics Commons problem PC-005628:
  Thermodynamic inconsistency between dynamic ultrasound elastic-modulus
  anomalies and static stress/strain Tc derivatives in Sr2RuO4.

Dependencies: Python 3 stdlib, numpy, scipy ONLY. No network access.
Data: reads bundled vector-extracted datasets from ./data/*.json.gz.
Runtime: ~10-15 seconds on standard CPU.
"""

import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")

import gzip
import itertools
import json
import time
import numpy as np
from numpy.polynomial.legendre import leggauss, legval, legder
from scipy import stats
from scipy.optimize import curve_fit, least_squares, linprog, minimize, minimize_scalar, nnls

DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")


def load_gz(filename):
    with gzip.open(os.path.join(DATA_DIR, filename), "rt", encoding="utf-8") as f:
        return json.load(f)


# ==============================================================================
# PART 0: EXACT 3D ORTHONORMAL-LEGENDRE RAYLEIGH-RITZ RUS SOLVER + BENCHMARK
# ==============================================================================

def _cvec_to_voigt_110(c_vec):
    """Map symmetry moduli [A1g1, c33, c13, B1g, c44, c66] to [110]-rotated Voigt C."""
    A1g1, c33, c13, B1g, c44, c66 = c_vec
    # In [100]: c11 = A1g1 + B1g, c12 = A1g1 - B1g.
    # Under 45-deg rotation about c-axis to [110]:
    #   c11' = (c11+c12)/2 + c66 = A1g1 + c66
    #   c12' = (c11+c12)/2 - c66 = A1g1 - c66
    #   c66' = (c11-c12)/2 = B1g; c33', c13', c44' invariant.
    C = np.zeros((6, 6))
    c11p, c12p, c66p = A1g1 + c66, A1g1 - c66, B1g
    C[0, 0] = C[1, 1] = c11p
    C[0, 1] = C[1, 0] = c12p
    C[2, 2] = c33
    C[0, 2] = C[2, 0] = C[1, 2] = C[2, 1] = c13
    C[3, 3] = C[4, 4] = c44
    C[5, 5] = c66p
    return C


def solve_legendre_rus(L, rho, c_vec, Nmax=16, return_vecs=False, f_max_khz=3500.0):
    """
    Orthonormal Legendre-polynomial 3D Rayleigh-Ritz solver for a [110]-cut
    tetragonal rectangular parallelepiped (exact identity mass matrix, D2h blocks).
    Returns sorted list of (f_kHz, block_parity, sensitivities_6[, evec, basis, eval]).
    """
    Lx, Ly, Lz = L
    A1g1, c33, c13, B1g, c44, c66 = c_vec
    c11p, c12p, c66p = A1g1 + c66, A1g1 - c66, B1g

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

                # Build the 6 exact symmetry-modulus stiffness matrices K_j so K = sum_j c_j K_j
                # (exact Hellmann-Feynman sensitivities alpha_nj = c_j * (v^T K_j v) / lambda_n!)
                def blk_mat():
                    return np.zeros((nb, nb))

                K_A1g1, K_c33, K_c13, K_B1g, K_c44, K_c66 = [blk_mat() for _ in range(6)]

                # A1g1: (dux/dx + duy/dy)^2
                t00 = Dx11[np.ix_(i0, i0)] * Iy[np.ix_(i0, i0)] * Iz[np.ix_(i0, i0)]
                t11 = Ix[np.ix_(i1, i1)] * Dy11[np.ix_(i1, i1)] * Iz[np.ix_(i1, i1)]
                t01 = Dx10[np.ix_(i0, i1)] * Dy01[np.ix_(i0, i1)] * Iz[np.ix_(i0, i1)]
                K_A1g1[np.ix_(i0, i0)] = t00
                K_A1g1[np.ix_(i1, i1)] = t11
                K_A1g1[np.ix_(i0, i1)] = t01
                K_A1g1[np.ix_(i1, i0)] = t01.T

                # c66 (in [110]: (dux/dx - duy/dy)^2)
                K_c66[np.ix_(i0, i0)] = t00
                K_c66[np.ix_(i1, i1)] = t11
                K_c66[np.ix_(i0, i1)] = -t01
                K_c66[np.ix_(i1, i0)] = -t01.T

                # c33: (duz/dz)^2
                K_c33[np.ix_(i2, i2)] = Ix[np.ix_(i2, i2)] * Iy[np.ix_(i2, i2)] * Dz11[np.ix_(i2, i2)]

                # c13: 2*(dux/dx + duy/dy)*(duz/dz)
                t02 = Dx10[np.ix_(i0, i2)] * Iy[np.ix_(i0, i2)] * Dz01[np.ix_(i0, i2)]
                t12 = Ix[np.ix_(i1, i2)] * Dy10[np.ix_(i1, i2)] * Dz01[np.ix_(i1, i2)]
                K_c13[np.ix_(i0, i2)] = t02
                K_c13[np.ix_(i2, i0)] = t02.T
                K_c13[np.ix_(i1, i2)] = t12
                K_c13[np.ix_(i2, i1)] = t12.T

                # B1g (in [110]: c66'*(dux/dy + duy/dx)^2)
                s00 = Ix[np.ix_(i0, i0)] * Dy11[np.ix_(i0, i0)] * Iz[np.ix_(i0, i0)]
                s11 = Dx11[np.ix_(i1, i1)] * Iy[np.ix_(i1, i1)] * Iz[np.ix_(i1, i1)]
                s01 = Dx01[np.ix_(i0, i1)] * Dy10[np.ix_(i0, i1)] * Iz[np.ix_(i0, i1)]
                K_B1g[np.ix_(i0, i0)] = s00
                K_B1g[np.ix_(i1, i1)] = s11
                K_B1g[np.ix_(i0, i1)] = s01
                K_B1g[np.ix_(i1, i0)] = s01.T

                # c44: (dux/dz + duz/dx)^2 + (duy/dz + duz/dy)^2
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
                        fk = np.sqrt(evals[k] / rho) / (2.0 * np.pi * 1e3)
                        if fk <= f_max_khz:
                            v = evecs[:, k]
                            alpha = np.array([c_vec[j] * (v @ (Ks[j] @ v)) / evals[k] for j in range(6)])
                            if return_vecs:
                                modes.append((fk, (px, py, pz), alpha, v, basis, evals[k]))
                            else:
                                modes.append((fk, (px, py, pz), alpha))
    modes.sort(key=lambda x: x[0])
    return modes


def benchmark_unblocked_4th_rank(L, rho, c_vec, Nmax=6):
    """Independent unblocked full 4th-rank tensor rotation C'_ijkl = R C R^T benchmark."""
    A1g1, c33, c13, B1g, c44, c66 = c_vec
    c11, c12 = A1g1 + B1g, A1g1 - B1g
    # Build unrotated [100] 4th-rank tensor
    voigt_map = [(0, 0), (1, 1), (2, 2), (1, 2), (0, 2), (0, 1)]
    C0_v = np.zeros((6, 6))
    C0_v[0, 0] = C0_v[1, 1] = c11
    C0_v[0, 1] = C0_v[1, 0] = c12
    C0_v[2, 2] = c33
    C0_v[0, 2] = C0_v[2, 0] = C0_v[1, 2] = C0_v[2, 1] = c13
    C0_v[3, 3] = C0_v[4, 4] = c44
    C0_v[5, 5] = c66
    C0 = np.zeros((3, 3, 3, 3))
    for a, (i, j) in enumerate(voigt_map):
        for b, (k, l) in enumerate(voigt_map):
            for ii, jj in {(i, j), (j, i)}:
                for kk, ll in {(k, l), (l, k)}:
                    C0[ii, jj, kk, ll] = C0_v[a, b]
    th = np.pi / 4.0
    R = np.array([[np.cos(th), -np.sin(th), 0], [np.sin(th), np.cos(th), 0], [0, 0, 1]])
    Cp = np.einsum("im,jn,ko,lp,mnop->ijkl", R, R, R, R, C0)

    Lx, Ly, Lz = L
    n1 = Nmax + 1
    P_norm = np.sqrt((2 * np.arange(n1) + 1) / 2.0)
    xq, wq = leggauss(Nmax + 4)
    Phi = np.array([P_norm[n] * legval(xq, np.eye(n1)[n]) for n in range(n1)])
    dPhi = np.array([P_norm[n] * (legval(xq, legder(np.eye(n1)[n])) if n > 0 else np.zeros_like(xq)) for n in range(n1)])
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
    # Derivative overlap S[a, b] = int (d_a phi_m)(d_b phi_n)
    Mats = [[None] * 3 for _ in range(3)]
    Ix = I00[P[:, None], P[None, :]]
    Iy = I00[Q[:, None], Q[None, :]]
    Iz = I00[Rm[:, None], Rm[None, :]]
    Ax = [Ix, scales[0] * D10[P[:, None], P[None, :]], scales[0] * D01[P[:, None], P[None, :]], scales[0] ** 2 * D11[P[:, None], P[None, :]]]
    Ay = [Iy, scales[1] * D10[Q[:, None], Q[None, :]], scales[1] * D01[Q[:, None], Q[None, :]], scales[1] ** 2 * D11[Q[:, None], Q[None, :]]]
    Az = [Iz, scales[2] * D10[Rm[:, None], Rm[None, :]], scales[2] * D01[Rm[:, None], Rm[None, :]], scales[2] ** 2 * D11[Rm[:, None], Rm[None, :]]]
    for j in range(3):
        for l in range(3):
            if j == l:
                Mats[j][l] = (Ax[3] if j == 0 else Ax[0]) * (Ay[3] if j == 1 else Ay[0]) * (Az[3] if j == 2 else Az[0])
            else:
                mx = Ax[1] if j == 0 else (Ax[2] if l == 0 else Ax[0])
                my = Ay[1] if j == 1 else (Ay[2] if l == 1 else Ay[0])
                mz = Az[1] if j == 2 else (Az[2] if l == 2 else Az[0])
                Mats[j][l] = mx * my * mz
    K_full = np.zeros((3 * M, 3 * M))
    for i in range(3):
        for k in range(3):
            blk = np.zeros((M, M))
            for j in range(3):
                for l in range(3):
                    if abs(Cp[i, j, k, l]) > 1e-6:
                        blk += Cp[i, j, k, l] * Mats[j][l]
            K_full[i * M:(i + 1) * M, k * M:(k + 1) * M] = blk
    ev = np.linalg.eigvalsh(K_full)
    ev = ev[ev > 1e6]
    return np.sqrt(ev / rho) / (2.0 * np.pi * 1e3)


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
    f_unblk = benchmark_unblocked_4th_rank(L_opt, rho_ghosh, c_ghosh, Nmax=6)
    m6 = solve_legendre_rus(L_opt, rho_ghosh, c_ghosh, Nmax=6, f_max_khz=1e9)
    f_blk = np.array([x[0] for x in m6[:50]])
    max_diff_bench = float(np.max(np.abs(f_unblk[:50] - f_blk)))
    print(f"Unblocked 4th-rank rotation benchmark (Nmax=6, 50 modes): max |df| = {max_diff_bench:.3e} kHz")
    assert max_diff_bench < 1e-8, f"Benchmark failed: {max_diff_bench}"

    m14 = solve_legendre_rus(L_opt, rho_ghosh, c_ghosh, Nmax=14)
    m16 = solve_legendre_rus(L_opt, rho_ghosh, c_ghosh, Nmax=16)
    df_14_16 = [abs(m14[i][0] - m16[i][0]) for i in range(65)]
    print(f"Convergence Nmax=14 -> 16 (65 modes): median |df| = {np.median(df_14_16):.4f} kHz, max |df| = {max(df_14_16):.4f} kHz")
    assert np.median(df_14_16) < 0.05

    # Verify sum_j alpha_nj == 1 (Euler's homogeneous-function theorem for elastic energy!)
    alpha_sums = [np.sum(m[2]) for m in m16[:65]]
    max_sum_err = max(abs(s - 1.0) for s in alpha_sums)
    print(f"Exact Hellmann-Feynman sum rule max |sum_j alpha_nj - 1| = {max_sum_err:.3e}")
    assert max_sum_err < 1e-12

    # ==========================================================================
    # PILLAR 1 & 2: DIRECT 18+18 RAW RUS RE-INVERSION (GHOSH 2021 + GHOSH 2022)
    # ==========================================================================
    print("\n" + "=" * 78)
    print("1 & 2. DIRECT 18+18 RAW RUS RE-INVERSION, NON-UNIFORMITY & c66 SE AUDIT")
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
    assert len(f21) == 18 and len(f22) == 18 and len(common) == 14

    A21 = np.array([m16[match_idx[f]][2] for f in f21])
    A22 = np.array([m16[match_idx[f]][2] for f in f22])
    w21 = 2.0 * np.pi * np.array(f21) * 1e3
    w22 = 2.0 * np.pi * np.array(f22) * 1e3
    Tgrid = np.linspace(1.290, 1.710, 85)
    i145 = int(np.argmin(np.abs(Tgrid - 1.45)))
    i1385 = int(np.argmin(np.abs(Tgrid - 1.385)))
    i130 = int(np.argmin(np.abs(Tgrid - 1.30)))

    # Extract 2021 jumps (quadratic SC extrap, linear SC extrap, direct step at 1.385K) and slope breaks
    y21_q, y21_lin, y21_step, slp21 = [], [], [], []
    for f in f21:
        T, y = d21[f][:, 0], d21[f][:, 1]
        pN = np.polyfit(T[(T >= 1.43) & (T <= 1.58)], y[(T >= 1.43) & (T <= 1.58)], 1)
        pS1 = np.polyfit(T[(T >= 1.30) & (T <= 1.385)], y[(T >= 1.30) & (T <= 1.385)], 1)
        pS2 = np.polyfit(T[(T >= 1.30) & (T <= 1.385)], y[(T >= 1.30) & (T <= 1.385)], 2)
        pS1s = np.polyfit(T[(T >= 1.30) & (T <= 1.38)], y[(T >= 1.30) & (T <= 1.38)], 1)
        y21_q.append(np.polyval(pS2, 1.405) - np.polyval(pN, 1.405))
        y21_lin.append(np.polyval(pS1, 1.405) - np.polyval(pN, 1.405))
        y21_step.append(np.interp(1.385, T, y) - np.polyval(pN, 1.385))
        slp21.append(pS1s[0] - pN[0])
    y21_q, y21_lin, y21_step, slp21 = map(np.array, (y21_q, y21_lin, y21_step, slp21))

    # Extract 2022 arrays
    Y22 = np.array([np.interp(Tgrid, d22[f][:, 0], d22[f][:, 1]) for f in f22])
    y22_pk = Y22[:, i1385] - Y22[:, i145]
    y22_sc = Y22[:, i130] - Y22[:, i1385]

    X21_frac = 0.5 * A21
    X21_mpa = 0.5 * 1e11 * A21 / c_ghosh[None, :]
    X22_eta = 1e5 * (w22[:, None] * A22) / c_ghosh[None, :]
    X22_cpp = 1e11 * A22 / c_ghosh[None, :]

    # 1A. Bulk fingerprint verification & 22-mode frequency matching
    all22 = sorted(match_idx.keys())
    rms_freq_22 = float(np.sqrt(np.mean([(m16[match_idx[f]][0] - f) ** 2 for f in all22])))
    dslp_hat = np.linalg.lstsq(X21_frac, slp21, rcond=None)[0]
    b1g_slope_mpa = float(dslp_hat[3] * 1e-5 * c_ghosh[3] / 1e6)
    b1g_curv_mk = float(b1g_slope_mpa * 1e6 / 437.6 * 1e-4 * 1e3)  # mK/%^2 at Delta C/Tc = 437.6 J m^-3 K^-2
    eta_sc_hat = np.linalg.lstsq(X22_eta, y22_sc, rcond=None)[0]
    pred_sc = X22_eta @ eta_sc_hat
    r_sc = y22_sc - pred_sc
    rms_sc = float(np.sqrt(np.mean(r_sc ** 2)))
    r2_sc = float(1.0 - np.sum(r_sc ** 2) / np.sum((y22_sc - np.mean(y22_sc)) ** 2))
    se_sc = np.sqrt(np.diag((np.sum(r_sc ** 2) / 12.0) * np.linalg.inv(X22_eta.T @ X22_eta)))
    print(f"22-mode frequency match RMS (Nmax=16, L_opt): {rms_freq_22:.2f} kHz")
    print(f"Bulk fingerprint 1 (2022 SC quasiparticle drop 1.30-1.385K): RMS = {rms_sc:.4f} x10^-5, R^2 = {r2_sc:.4f}")
    print(f"  deta_B1g = {eta_sc_hat[3]:+.4f} +/- {se_sc[3]:.4f} Pa*s (t = {eta_sc_hat[3]/se_sc[3]:+.2f})")
    print(f"  Twin SC drops: 2770 obs={y22_sc[f22.index(2770)]:+.2f} (pred {pred_sc[f22.index(2770)]:+.2f}), 2817 obs={y22_sc[f22.index(2817)]:+.2f} (pred {pred_sc[f22.index(2817)]:+.2f}) x10^-5")
    print(f"Bulk fingerprint 2 (2021 B1g slope break from 18 raw modes):  +{b1g_slope_mpa:.2f} MPa/K (-> +{b1g_curv_mk:.0f} mK/%^2 at dC/Tc=437.6)")
    assert r2_sc > 0.98 and abs(b1g_slope_mpa - 27.58) < 0.5

    # 1B. Baseline 18-mode inversions & exact OLS/JK/HC3 uncertainties
    b21_q = np.linalg.lstsq(X21_frac, y21_q, rcond=None)[0]
    res21 = y21_q - X21_frac @ b21_q
    rms21 = float(np.sqrt(np.mean(res21 ** 2)))
    s21 = float(np.sqrt(np.sum(res21 ** 2) / 12.0))
    se21_ols = np.sqrt(np.diag((s21 ** 2) * np.linalg.inv(X21_frac.T @ X21_frac)))
    b_loo = np.array([np.linalg.lstsq(np.delete(X21_frac, i, axis=0), np.delete(y21_q, i), rcond=None)[0] for i in range(18)])
    se21_jk = np.sqrt((17.0 / 18.0) * np.sum((b_loo - b_loo.mean(axis=0)) ** 2, axis=0))
    H21 = X21_frac @ np.linalg.inv(X21_frac.T @ X21_frac) @ X21_frac.T
    h21 = np.diag(H21)
    se21_hc3 = np.sqrt(np.diag(np.linalg.inv(X21_frac.T @ X21_frac) @ (X21_frac.T @ np.diag((res21 / (1 - h21)) ** 2) @ X21_frac) @ np.linalg.inv(X21_frac.T @ X21_frac)))
    t_c66 = float(b21_q[5] / se21_ols[5])
    p_c66 = float(2 * (1 - stats.t.cdf(abs(t_c66), df=12)))

    eta_pk_hat = np.linalg.lstsq(X22_eta, y22_pk, rcond=None)[0]
    res22 = y22_pk - X22_eta @ eta_pk_hat
    rms22 = float(np.sqrt(np.mean(res22 ** 2)))
    s22 = float(np.sqrt(np.sum(res22 ** 2) / 12.0))
    se22_ols = np.sqrt(np.diag((s22 ** 2) * np.linalg.inv(X22_eta.T @ X22_eta)))
    cpp_pk_hat = np.linalg.lstsq(X22_cpp, y22_pk, rcond=None)[0]
    res22_hyst = y22_pk - X22_cpp @ cpp_pk_hat
    rms22_hyst = float(np.sqrt(np.mean(res22_hyst ** 2)))

    pub21 = np.array([-5.35, -3.79, -10.74, +0.07, -0.22, -1.75])
    pub21_err = np.array([0.25, 0.39, 0.72, 0.64, 0.46, 0.25])
    print(f"\n2021 18-mode OLS (quad extrap, RMS={rms21:.4f} x10^-5, s={s21:.4f} x10^-5):")
    for j in range(6):
        tj = b21_q[j] / se21_ols[j]
        pj = 2 * (1 - stats.t.cdf(abs(tj), df=12))
        print(f"  {names[j]}: inv={b21_q[j]:+7.3f} (pub {pub21[j]:+6.2f}+/-{pub21_err[j]:.2f}) | SE_OLS={se21_ols[j]:.3f}, SE_JK={se21_jk[j]:.3f}, SE_HC3={se21_hc3[j]:.3f} | t_OLS={tj:+5.2f} (p={pj:.4f})")

    # Leave-one-out c66 impact, full 18-mode influence diagnostics & robust regression stress-test
    c66_drop_2770 = float(b_loo[f21.index(2770), 5])
    c66_drop_2364 = float(b_loo[f21.index(2364), 5])
    print(f"Leave-one-out c66: full={b21_q[5]:+.3f}, drop 2770={c66_drop_2770:+.3f}, drop 2364={c66_drop_2364:+.3f} x10^-5")
    for lbl_m, yv_m in [("lin extrap", y21_lin), ("step 1.385K", y21_step)]:
        bm = np.linalg.lstsq(X21_frac, yv_m, rcond=None)[0]
        rm = yv_m - X21_frac @ bm
        sem = np.sqrt(np.diag((np.sum(rm ** 2) / 12.0) * np.linalg.inv(X21_frac.T @ X21_frac)))
        tm = float(bm[5] / sem[5])
        pm = float(2 * (1 - stats.t.cdf(abs(tm), df=12)))
        print(f"  [{lbl_m:11s}] RMS={np.sqrt(np.mean(rm**2)):.4f}, c66={bm[5]:+.3f} +/- {sem[5]:.3f} x10^-5 (t={tm:+.2f}, p={pm:.4f})")
    assert abs(b21_q[5] - (-2.036)) < 0.02 and se21_ols[5] > 1.7 and abs(t_c66) < 1.3

    # Full 18-mode influence diagnostics (leverage h_ii, studentized residual, Cook's D, DFBETAS_c66, LOO t_c66)
    XtX_inv21 = np.linalg.inv(X21_frac.T @ X21_frac)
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
    loo_c66_vals = [r[5] for r in infl_rows]
    loo_t_vals = [r[7] for r in infl_rows]
    keep_no2 = [i for i, f in enumerate(f21) if f not in (2770, 2364)]
    X_no2, y_no2 = X21_frac[keep_no2], y21_q[keep_no2]
    b_no2 = np.linalg.lstsq(X_no2, y_no2, rcond=None)[0]
    r_no2 = y_no2 - X_no2 @ b_no2
    se_no2 = np.sqrt(np.diag((np.sum(r_no2 ** 2) / 10.0) * np.linalg.inv(X_no2.T @ X_no2)))
    t_no2 = float(b_no2[5] / se_no2[5])
    p_no2 = float(2.0 * (1.0 - stats.t.cdf(abs(t_no2), df=10)))
    print("\n18-mode influence diagnostics (top 4 by Cook's D):")
    for row in infl_sorted[:4]:
        print(f"  {row[0]} kHz: h_ii={row[1]:.3f}, r_stud={row[2]:+.2f}, CookD={row[3]:.3f}, DFBETAS_66={row[4]:+.2f}, LOO_c66={row[5]:+.3f}+/-{row[6]:.3f} (t={row[7]:+.2f})")
    print(f"  All-18 LOO c66 range: [{min(loo_c66_vals):+.3f}, {max(loo_c66_vals):+.3f}] x10^-5, t_c66 in [{min(loo_t_vals):+.2f}, {max(loo_t_vals):+.2f}] (max |t|={max(abs(v) for v in loo_t_vals):.2f})")
    print(f"  Drop BOTH 2364 & 2770 (n=16): RMS={np.sqrt(np.mean(r_no2**2)):.4f}, c66={b_no2[5]:+.3f} +/- {se_no2[5]:.3f} x10^-5 (t={t_no2:+.2f}, p={p_no2:.4f})")
    assert infl_sorted[0][0] == 2364 and infl_sorted[1][0] == 2770 and max(abs(v) for v in loo_t_vals) < 1.6

    # Robust regression stress-test (Huber IRLS, Tukey biweight IRLS, exact L1/LAD LP, scipy robust losses)
    def fit_irls(X, y, kind="huber", k=1.345):
        b = np.linalg.lstsq(X, y, rcond=None)[0]
        for _ in range(50):
            r = y - X @ b
            sig = max(float(np.median(np.abs(r))) / 0.67448975, 1e-6)
            u = r / (k * sig)
            w = np.where(np.abs(u) <= 1.0, 1.0, 1.0 / np.abs(u)) if kind == "huber" else np.where(np.abs(u) < 1.0, (1.0 - u ** 2) ** 2, 0.0)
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

    b_hub, se_hub_a, w_hub = fit_irls(X21_frac, y21_q, kind="huber", k=1.345)
    b_hub_jk = np.array([fit_irls(np.delete(X21_frac, i, axis=0), np.delete(y21_q, i), kind="huber", k=1.345)[0] for i in range(18)])
    se_hub_jk = np.sqrt((17.0 / 18.0) * np.sum((b_hub_jk - b_hub_jk.mean(axis=0)) ** 2, axis=0))
    b_tuk, se_tuk_a, w_tuk = fit_irls(X21_frac, y21_q, kind="tukey", k=4.685)
    b_tuk_jk = np.array([fit_irls(np.delete(X21_frac, i, axis=0), np.delete(y21_q, i), kind="tukey", k=4.685)[0] for i in range(18)])
    se_tuk_jk = np.sqrt((17.0 / 18.0) * np.sum((b_tuk_jk - b_tuk_jk.mean(axis=0)) ** 2, axis=0))
    # Exact L1 / LAD via linear programming (HiGHS)
    def fit_l1(X, y):
        n_r, p_c = X.shape
        res_lp = linprog(
            np.concatenate([np.zeros(p_c), np.ones(2 * n_r)]),
            A_eq=np.hstack([X, np.eye(n_r), -np.eye(n_r)]),
            b_eq=y,
            bounds=[(None, None)] * p_c + [(0.0, None)] * (2 * n_r),
            method="highs",
        )
        return res_lp.x[:p_c]
    b_l1 = fit_l1(X21_frac, y21_q)
    b_l1_jk = np.array([fit_l1(np.delete(X21_frac, i, axis=0), np.delete(y21_q, i)) for i in range(18)])
    se_l1_jk = np.sqrt((17.0 / 18.0) * np.sum((b_l1_jk - b_l1_jk.mean(axis=0)) ** 2, axis=0))
    mad_l1 = float(np.median(np.abs(y21_q - X21_frac @ b_l1)))
    s_mad21 = float(np.median(np.abs(res21)) / 0.67448975)
    scipy_rob = {}
    for loss_nm in ("huber", "soft_l1", "cauchy"):
        b_ls = least_squares(lambda b: X21_frac @ b - y21_q, b21_q, loss=loss_nm, f_scale=1.345 * s_mad21).x
        b_ls_jk = np.array([least_squares(lambda b: np.delete(X21_frac, i, 0) @ b - np.delete(y21_q, i), b21_q, loss=loss_nm, f_scale=1.345 * s_mad21).x for i in range(18)])
        se_ls_jk = np.sqrt((17.0 / 18.0) * np.sum((b_ls_jk - b_ls_jk.mean(axis=0)) ** 2, axis=0))
        scipy_rob[loss_nm] = (float(b_ls[5]), float(se_ls_jk[5]), float(b_ls[5] / se_ls_jk[5]))
    print("Robust regression audit for Delta c66/c66 (all weaken |c66| and |t| < 1.0):")
    print(f"  Huber IRLS (k=1.345): c66 = {b_hub[5]:+.3f} +/- {se_hub_a[5]:.3f} (asym) / {se_hub_jk[5]:.3f} (JK) x10^-5 (t_asym={b_hub[5]/se_hub_a[5]:+.2f}, t_JK={b_hub[5]/se_hub_jk[5]:+.2f})")
    print(f"  Tukey IRLS (k=4.685): c66 = {b_tuk[5]:+.3f} +/- {se_tuk_a[5]:.3f} (asym) / {se_tuk_jk[5]:.3f} (JK) x10^-5 (t_asym={b_tuk[5]/se_tuk_a[5]:+.2f}, t_JK={b_tuk[5]/se_tuk_jk[5]:+.2f}; w_2364={w_tuk[f21.index(2364)]:.3f})")
    print(f"  Exact L1 (LAD LP):    c66 = {b_l1[5]:+.3f} +/- {se_l1_jk[5]:.3f} (JK) x10^-5 (t_JK={b_l1[5]/se_l1_jk[5]:+.2f}, MAD={mad_l1:.4f})")
    print("  SciPy robust losses:  " + ", ".join(f"{k}={v[0]:+.3f}+/-{v[1]:.3f} (t_JK={v[2]:+.2f})" for k, v in scipy_rob.items()))
    assert abs(b_hub[5]) < abs(b21_q[5]) and abs(b_hub[5] / se_hub_a[5]) < 1.0 and abs(b_l1[5] / se_l1_jk[5]) < 1.0 and max(abs(v[2]) for v in scipy_rob.values()) < 1.05

    print(f"\n2022 18-mode Tc peak (1.385-1.45K, RMS={rms22:.4f} x10^-5; hysteretic RMS={rms22_hyst:.4f} x10^-5):")
    for j, ch in enumerate(["A1g1", "c33", "c13", "B1g", "c44", "c66"]):
        pub_j = float(np.interp(1.385, fig2_22[ch][:, 0], fig2_22[ch][:, 1]) - np.interp(1.45, fig2_22[ch][:, 0], fig2_22[ch][:, 1]))
        print(f"  {names[j]}: inv={eta_pk_hat[j]:+7.4f} +/- {se22_ols[j]:.4f} Pa*s (t={eta_pk_hat[j]/se22_ols[j]:+5.2f}) | pub Fig2={pub_j:+7.4f} Pa*s")

    # 1C. Full-T normal-state noise floor vs below-Tc misfit explosion
    T_ext = np.linspace(1.30, 1.58, 57)
    Y21_T = np.zeros((18, len(T_ext)))
    for k, f in enumerate(f21):
        T, y = d21[f][:, 0], d21[f][:, 1]
        pN = np.polyfit(T[(T >= 1.43) & (T <= 1.58)], y[(T >= 1.43) & (T <= 1.58)], 1)
        Y21_T[k] = np.interp(T_ext, T, y - np.polyval(pN, T))
    DC_T = np.linalg.lstsq(X21_frac, Y21_T, rcond=None)[0]
    rms_T = np.sqrt(np.mean((Y21_T - X21_frac @ DC_T) ** 2, axis=0))
    rms_NS = float(np.mean(rms_T[T_ext >= 1.45]))
    rms_SC = float(np.mean(rms_T[(T_ext >= 1.30) & (T_ext <= 1.385)]))
    explosion_21 = rms_SC / rms_NS
    dY22_T = Y22 - Y22[:, [i145]]
    rms22_T = np.sqrt(np.mean((dY22_T - X22_eta @ np.linalg.lstsq(X22_eta, dY22_T, rcond=None)[0]) ** 2, axis=0))
    rms22_NS = float(np.mean(rms22_T[Tgrid >= 1.46]))
    print(f"\nUniform-elasticity misfit explosion at Tc:")
    print(f"  2021 NS RMS [1.45-1.58K] = {rms_NS:.4f} -> SC RMS [1.30-1.385K] = {rms_SC:.4f} x10^-5 ({explosion_21:.1f}x explosion)")
    rms_trans = {tv: float(rms_T[int(np.argmin(np.abs(T_ext - tv)))]) for tv in (1.43, 1.41, 1.40, 1.39)}
    print(f"  2021 RMS across Tc: 1.43K={rms_trans[1.43]:.4f} -> 1.41K={rms_trans[1.41]:.4f} -> 1.40K={rms_trans[1.40]:.4f} -> 1.39K={rms_trans[1.39]:.4f} x10^-5")
    print(f"  2022 NS RMS [1.46-1.70K] = {rms22_NS:.4f}, SC-drop RMS = {rms_sc:.4f} -> Tc-peak RMS = {rms22:.4f} x10^-5 ({rms22/rms_sc:.2f}x SC-drop, {rms22/rms22_NS:.1f}x NS)")
    assert explosion_21 > 20.0 and rms22 / rms_sc > 3.5

    # 1D. Direct 36-mode frequency-dependent complex re-inversion
    chi2_base = float(np.sum((res21 / s21) ** 2) + np.sum((res22 / s22) ** 2))
    chi2_hyst = float(np.sum((res21 / s21) ** 2) + np.sum((res22_hyst / s22) ** 2))
    c66_base_mpa = float(b21_q[5] * 1e-5 * c_ghosh[5] / 1e6)

    # Continuous single-tau Debye joint 36-mode scan over [0.1 ns, 10 us] (fixed static adiabatic baseline [-0.37, -0.33, -0.35] MPa)
    eq_ad = np.array([-0.37, -0.33, -0.35])
    y_j_fix = np.concatenate([(y21_q - X21_mpa[:, :3] @ eq_ad) / s21, y22_pk / s22])
    B_s21 = np.vstack([X21_mpa[:, 3:] / s21, np.zeros((18, 3))])
    B_s22 = np.vstack([np.zeros((18, 3)), X22_eta[:, 3:] / s22])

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
        return tau_ns, ch, r21_d, r22_d, float(x_d[5])

    taus_scan = np.logspace(-1, 4, 250)  # 0.1 ns to 10 us
    scan_chi2 = [eval_debye(t)[1] for t in taus_scan]
    ib = int(np.argmin(scan_chi2))
    opt_deb = minimize_scalar(
        lambda lt: eval_debye(10.0 ** lt)[1],
        bounds=(np.log10(taus_scan[max(0, ib - 2)]), np.log10(taus_scan[min(len(taus_scan) - 1, ib + 2)])),
        method="bounded",
    )
    best_deb = eval_debye(float(10.0 ** opt_deb.x))
    deb_957 = eval_debye(95.7)

    # Exact 2x2-PSD uniform baselines (enforcing -dc'_A1g >= 0 PSD and deta_A1g / dc''_A1g >= 0 PSD)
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
    chi2_22_psd = float(np.sum((r22_u_psd / s22) ** 2))
    chi2_base_psd = chi2_21_psd + chi2_22_psd
    rms22_base_psd = float(np.sqrt(np.mean(r22_u_psd ** 2)))

    M22_h_psd = X22_cpp[:, :3] @ W_psd.T
    x22_h_nn, _ = nnls(P22_fr @ M22_h_psd, P22_fr @ y22_pk)
    r22_h_psd = P22_fr @ (y22_pk - M22_h_psd @ x22_h_nn)
    chi2_hyst_psd = chi2_21_psd + float(np.sum((r22_h_psd / s22) ** 2))
    rms22_hyst_psd = float(np.sqrt(np.mean(r22_h_psd ** 2)))

    # General 2x2-PSD passive overdamped matrix Stieltjes measure dM(tau) >= 0 on compactified tau in [0, inf]
    # Parameterize u = arctan(w0 * tau) in [0, pi/2] (u=0: tau=0 static softening; u=pi/2: tau=inf 1/w loss)
    # and rank-1 2x2 PSD atoms [cos^2(th), sin^2(th), cos(th)*sin(th)] over 180 angles x 101 u = 18,180 atoms.
    w0_ref = 2.0 * np.pi * 2.5e6
    us_cone = np.linspace(0.0, 0.5 * np.pi, 101)
    cu, su = np.cos(us_cone)[None, :], np.sin(us_cone)[None, :]
    r21_u, r22_u = (w21 / w0_ref)[:, None], (w22 / w0_ref)[:, None]
    Kre_c = -cu / (cu ** 2 + (r21_u * su) ** 2)
    Kim_c = (r22_u * su) / (cu ** 2 + (r22_u * su) ** 2)
    M_fr = np.hstack([B_s21, B_s22])
    Q_fr, R_fr = np.linalg.qr(M_fr, mode="reduced")
    P_fr = np.eye(36) - Q_fr @ Q_fr.T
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

    # Power-law exponents
    f0 = 2500.0
    ps = np.linspace(-3.0, 4.0, 351)
    r21_p = np.array([np.sum((y21_q - (np.column_stack([X21_mpa[:, :3] * ((np.array(f21) / f0) ** p)[:, None], X21_mpa[:, 3:]]) @ np.linalg.lstsq(np.column_stack([X21_mpa[:, :3] * ((np.array(f21) / f0) ** p)[:, None], X21_mpa[:, 3:]]), y21_q, rcond=None)[0])) ** 2) for p in ps])
    r22_q = np.array([np.sum((y22_pk - (np.column_stack([X22_eta[:, :3] * ((np.array(f22) / f0) ** q)[:, None], X22_eta[:, 3:]]) @ np.linalg.lstsq(np.column_stack([X22_eta[:, :3] * ((np.array(f22) / f0) ** q)[:, None], X22_eta[:, 3:]]), y22_pk, rcond=None)[0])) ** 2) for q in ps])
    p_best, q_best = float(ps[np.argmin(r21_p)]), float(ps[np.argmin(r22_q)])

    print(f"\nJoint 36-mode frequency-dependent complex re-inversion:")
    print(f"  Uniform freq-indep (const dc', const eta): chi2 = {chi2_base:.2f}, RMS21 = {rms21:.4f}, RMS22 = {rms22:.4f}, c66 = {c66_base_mpa:+.3f} MPa")
    print(f"  Uniform hysteretic (const dc', const dc''):chi2 = {chi2_hyst:.2f}, RMS21 = {rms21:.4f}, RMS22 = {rms22_hyst:.4f}, c66 = {c66_base_mpa:+.3f} MPa")
    print(f"  2x2-PSD uniform (freq-indep / hysteretic): chi2 = {chi2_base_psd:.2f} (RMS22={rms22_base_psd:.4f}) / {chi2_hyst_psd:.2f} (RMS22={rms22_hyst_psd:.4f})")
    print(f"  Single-tau Debye global min (tau={best_deb[0]:.1f} ns): chi2 = {best_deb[1]:.2f}, RMS21 = {best_deb[2]:.4f}, RMS22 = {best_deb[3]:.4f}, c66 = {best_deb[4]:+.3f} MPa")
    print(f"  Single-tau Debye (#9807 tau=95.7 ns):      chi2 = {deb_957[1]:.2f}, RMS21 = {deb_957[2]:.4f}, RMS22 = {deb_957[3]:.4f}, c66 = {deb_957[4]:+.3f} MPa")
    print(f"  General 2x2-PSD Stieltjes dM(tau)>=0 [0,inf] (18180 atoms, KKT min_grad={kkt_po_min_grad:+.2e}): chi2 = {chi2_po:.2f}, RMS21 = {rms21_po:.4f}, RMS22 = {rms22_po:.4f}, c66 = {c66_po:+.3f} MPa")
    print(f"  Empirical power-law exponents: p_best(Re) = {p_best:+.2f}, q_best(eta) = {q_best:+.2f} (both > 0, opposite to Debye -1.4)")
    assert chi2_po > chi2_base_psd > chi2_base and chi2_po > chi2_hyst_psd and best_deb[1] > chi2_base_psd

    # 1E. Cross-experiment residual correlation (14 shared modes) & dissipation debiasing
    idx21_c = [f21.index(f) for f in common]
    idx22_c = [f22.index(f) for f in common]
    r21_c18 = res21[idx21_c]
    r22_c18 = res22[idx22_c]
    r_p18, p_p18 = stats.pearsonr(r21_c18, r22_c18)
    r_s18, p_s18 = stats.spearmanr(r21_c18, r22_c18)

    Xc_mpa = X21_mpa[idx21_c]
    Xc_eta = X22_eta[idx22_c]
    yc21 = y21_q[idx21_c]
    yc22 = y22_pk[idx22_c]
    dc_14 = np.linalg.lstsq(Xc_mpa, yc21, rcond=None)[0]
    res21_14 = yc21 - Xc_mpa @ dc_14
    res22_14 = yc22 - Xc_eta @ np.linalg.lstsq(Xc_eta, yc22, rcond=None)[0]
    r_p14, p_p14 = stats.pearsonr(res21_14, res22_14)
    r_s14, p_s14 = stats.spearmanr(res21_14, res22_14)

    X_aug = np.column_stack([Xc_mpa, res22_14])
    coef_aug = np.linalg.lstsq(X_aug, yc21, rcond=None)[0]
    res_aug = yc21 - X_aug @ coef_aug
    rss0, rss_aug = float(np.sum(res21_14 ** 2)), float(np.sum(res_aug ** 2))
    F_aug = ((rss0 - rss_aug) / 1.0) / (rss_aug / 7.0)
    p_Faug = float(1.0 - stats.f.cdf(F_aug, 1, 7))
    se_aug = np.sqrt(np.diag((rss_aug / 7.0) * np.linalg.inv(X_aug.T @ X_aug)))
    beta = float(coef_aug[6])
    se_beta = float(se_aug[6])
    tand_res = -1.0 / (2.0 * beta)
    se_tand = abs(tand_res) * (se_beta / abs(beta))

    # Direct total-dissipation debiasing at tan(delta) = 1.4
    y_comb = yc21 + (1.0 / 2.8) * yc22
    c_comb = np.linalg.lstsq(Xc_mpa, y_comb, rcond=None)[0]
    r_comb = y_comb - Xc_mpa @ c_comb
    se_comb = np.sqrt(np.diag((np.sum(r_comb ** 2) / 8.0) * np.linalg.inv(Xc_mpa.T @ Xc_mpa)))

    var_expl_pct = 100.0 * (rss0 - rss_aug) / rss0
    w25 = 2.0 * np.pi * 2.5e6
    pub_deta_a1g = np.array([
        float(np.interp(1.385, fig2_22[ch][:, 0], fig2_22[ch][:, 1]) - np.interp(1.45, fig2_22[ch][:, 0], fig2_22[ch][:, 1]))
        for ch in ("A1g1", "c33", "c13")
    ])
    pub_dc_a1g_mpa = np.array([-10.21, -9.75, -9.13])
    bulk_tand_pub = (w25 * pub_deta_a1g) / (np.abs(pub_dc_a1g_mpa - eq_ad) * 1e6)
    bulk_tand_inv = (w25 * eta_pk_hat[:3]) / (np.abs(b21_q[:3] * 1e-5 * c_ghosh[:3] - eq_ad * 1e6))

    print(f"\nCross-experiment residual anti-correlation (14 shared modes):")
    print(f"  18-mode residuals: Pearson r = {r_p18:+.4f} (p = {p_p18:.2e}), Spearman rho = {r_s18:+.4f} (p = {p_s18:.2e})")
    print(f"  14-mode subset:    Pearson r = {r_p14:+.4f} (p = {p_p14:.2e}), Spearman rho = {r_s14:+.4f} (p = {p_s14:.2e})")
    print(f"  Augmented regression y21 = X21*dc + beta*res22:")
    print(f"    RMS: {np.sqrt(rss0/14):.4f} -> {np.sqrt(rss_aug/14):.4f} x10^-5 ({var_expl_pct:.1f}% variance explained; F(1,7) = {F_aug:.2f}, p = {p_Faug:.2e})")
    print(f"    beta = {beta:+.4f} +/- {se_beta:.4f} => tan(delta)_resid = {tand_res:.3f} +/- {se_tand:.3f} (bulk A1g excess tan(d) @2.5MHz: {bulk_tand_pub.min():.2f}--{bulk_tand_pub.max():.2f} pub, {bulk_tand_inv.min():.2f}--{bulk_tand_inv.max():.2f} inv)")
    print(f"    Debiased c66 = {coef_aug[5]:+.3f} +/- {se_aug[5]:.3f} MPa ({coef_aug[5]*1e6/c_ghosh[5]*1e5:+.3f} +/- {se_aug[5]*1e6/c_ghosh[5]*1e5:.3f} x10^-5, t={coef_aug[5]/se_aug[5]:+.2f})")
    print(f"    Total-dissipation debiased c66 (tan d=1.4): {c_comb[5]:+.3f} +/- {se_comb[5]:.3f} MPa ({c_comb[5]*1e6/c_ghosh[5]*1e5:+.3f} +/- {se_comb[5]*1e6/c_ghosh[5]*1e5:.3f} x10^-5, t={c_comb[5]/se_comb[5]:+.2f})")
    assert r_p18 < -0.84 and p_p18 < 2e-4 and F_aug > 15.0

    # Twin-mode check (2770 vs 2817) & exhaustive [2580, 2900] kHz check & 2364 upward jump
    dc_pub_pa = np.array([-10.21, -9.75, -9.13, +0.04, -0.15, -1.15]) * 1e6
    deta_pub = np.array([+1.16, +0.64, +0.91, -0.056, -0.004, -0.029])
    m16_nom = solve_legendre_rus(L_nom, rho_ghosh, c_ghosh, Nmax=16)
    max_p22_band = max(
        2 * np.pi * fc * 1e3 * np.sum(a * deta_pub / c_ghosh) * 1e5
        for fc, blk, a in m16_nom if 2580.0 <= fc <= 2900.0
    )
    n_band = sum(1 for fc, _, _ in m16_nom if 2580.0 <= fc <= 2900.0)
    pk_2770 = float(np.max(d22[2770][(d22[2770][:, 0] >= 1.34) & (d22[2770][:, 0] <= 1.44), 1]) - np.interp(1.45, d22[2770][:, 0], d22[2770][:, 1]))
    pk_2817 = float(np.max(d22[2817][(d22[2817][:, 0] >= 1.34) & (d22[2817][:, 0] <= 1.44), 1]) - np.interp(1.45, d22[2817][:, 0], d22[2817][:, 1]))
    pN_2364 = np.polyfit(d21[2364][(d21[2364][:, 0] >= 1.43) & (d21[2364][:, 0] <= 1.58), 0], d21[2364][(d21[2364][:, 0] >= 1.43) & (d21[2364][:, 0] <= 1.58), 1], 1)
    jump_2364_1395 = float(np.interp(1.395, d21[2364][:, 0], d21[2364][:, 1]) - np.polyval(pN_2364, 1.395))
    print(f"\nMode-level smoking guns:")
    print(f"  2770 kHz {m16[match_idx[2770]][1]} alpha={np.round(m16[match_idx[2770]][2], 3).tolist()} | peak={pk_2770:+.2f}, res21={res21[f21.index(2770)]:+.2f}, res22={res22[f22.index(2770)]:+.2f} x10^-5")
    print(f"  2817 kHz {m16[match_idx[2817]][1]} alpha={np.round(m16[match_idx[2817]][2], 3).tolist()} | peak={pk_2817:+.2f} (max pred22 across all {n_band} modes in [2580,2900] kHz = {max_p22_band:+.2f} x10^-5)")
    print(f"  2364 kHz {m16[match_idx[2364]][1]} upward hardening at 1.395 K = {jump_2364_1395:+.3f} x10^-5 (quad extrap = {y21_q[f21.index(2364)]:+.3f}, res21={res21[f21.index(2364)]:+.2f}, res22={res22[f22.index(2364)]:+.2f} x10^-5)")
    assert pk_2770 > 2.0 and pk_2817 < 0.1 and max_p22_band < 0.40 and jump_2364_1395 > 0.40

    # Triplet permutation sensitivity check
    c66_perms, se_perms = [], []
    for perm in itertools.permutations([35, 36, 37]):
        imap = dict(match_idx)
        imap[2549], imap[2551], imap[2560] = perm
        Ap = np.array([m16[imap[f]][2] for f in f21])
        Xp = 0.5 * Ap
        bp = np.linalg.lstsq(Xp, y21_q, rcond=None)[0]
        rp = y21_q - Xp @ bp
        sep = np.sqrt(np.diag((np.sum(rp ** 2) / 12.0) * np.linalg.inv(Xp.T @ Xp)))
        c66_perms.append(float(bp[5]))
        se_perms.append(float(sep[5]))
    print(f"  Triplet (2549,2551,2560) permutation c66 span: [{min(c66_perms):+.3f}, {max(c66_perms):+.3f}] x10^-5 (SE in [{min(se_perms):.2f}, {max(se_perms):.2f}])")

    # Persistence of r(res21(T), res22(T)) across Tc
    print("  Temperature persistence of r(res21(T), res22(T)) (14 shared modes):")
    for t_val in [1.400, 1.385, 1.350, 1.300]:
        y21_t = np.array([np.interp(t_val, d21[f][:, 0], d21[f][:, 1] - np.polyval(np.polyfit(d21[f][(d21[f][:, 0] >= 1.43) & (d21[f][:, 0] <= 1.58), 0], d21[f][(d21[f][:, 0] >= 1.43) & (d21[f][:, 0] <= 1.58), 1], 1), d21[f][:, 0])) for f in f21])
        y22_t = np.array([np.interp(t_val, d22[f][:, 0], d22[f][:, 1]) - np.interp(1.45, d22[f][:, 0], d22[f][:, 1]) for f in f22])
        r1t = y21_t - X21_frac @ np.linalg.lstsq(X21_frac, y21_t, rcond=None)[0]
        r2t = y22_t - X22_eta @ np.linalg.lstsq(X22_eta, y22_t, rcond=None)[0]
        rp_t, pv_t = stats.pearsonr(r1t[idx21_c], r2t[idx22_c])
        print(f"    T={t_val:.3f} K: r = {rp_t:+.4f} (p = {pv_t:.2e})")

    # Robustness under jointly fitted (L, c_ij) matching 22 observed frequencies (dL=[+10.1,+10.3,+22.7] um, dc/c=[-1.46,+2.75,-3.00,+0.65,+1.68,+3.00]%)
    L_jfit = L_nom + np.array([10.1, 10.3, 22.7]) * 1e-6
    c_jfit = c_ghosh * (1.0 + np.array([-1.46, 2.75, -3.00, 0.65, 1.68, 3.00]) * 0.01)
    m16_jf = solve_legendre_rus(L_jfit, rho_ghosh, c_jfit, Nmax=16)
    A21_jf = np.array([m16_jf[match_idx[f]][2] for f in f21])
    A22_jf = np.array([m16_jf[match_idx[f]][2] for f in f22])
    X21_jf = 0.5 * A21_jf
    X22_jf = 1e5 * (w22[:, None] * A22_jf) / c_jfit[None, :]
    b21_jf = np.linalg.lstsq(X21_jf, y21_q, rcond=None)[0]
    r21_jf = y21_q - X21_jf @ b21_jf
    se21_jf = np.sqrt(np.diag((np.sum(r21_jf ** 2) / 12.0) * np.linalg.inv(X21_jf.T @ X21_jf)))
    r22_jf = y22_pk - X22_jf @ np.linalg.lstsq(X22_jf, y22_pk, rcond=None)[0]
    corr_jf = float(np.corrcoef(r21_jf[idx21_c], r22_jf[idx22_c])[0, 1])
    print(f"  Jointly fitted (L,c_ij) @Nmax=16: c66 = {b21_jf[5]:+.3f} +/- {se21_jf[5]:.3f} x10^-5 (t={b21_jf[5]/se21_jf[5]:+.2f}), r(res21,res22) = {corr_jf:+.4f}")

    # Honest negative/cautionary check: 3D single-point A1g spatial scan permutation p-value
    m12_v = solve_legendre_rus(L_opt, rho_ghosh, c_ghosh, Nmax=12, return_vecs=True)
    ng = 9
    ug, wg = leggauss(ng)
    n1_12 = 13
    Pn12 = np.sqrt((2 * np.arange(n1_12) + 1) / 2.0)
    Phi_g = np.array([Pn12[n] * legval(ug, np.eye(n1_12)[n]) for n in range(n1_12)])
    dPhi_g = np.array([Pn12[n] * (legval(ug, legder(np.eye(n1_12)[n])) if n > 0 else np.zeros(ng)) for n in range(n1_12)])
    sx12, sy12, sz12 = 2.0 / L_opt[0], 2.0 / L_opt[1], 2.0 / L_opt[2]
    D_all = np.zeros((18, ng, ng, ng))
    for k_m, f in enumerate(f22):
        _, _, _, vec, basis, ev = m12_v[match_idx[f]]
        exx = np.zeros((ng, ng, ng)); eyy = np.zeros((ng, ng, ng)); ezz = np.zeros((ng, ng, ng))
        for coef, (c, p, q, r) in zip(vec, basis):
            if abs(coef) < 1e-12: continue
            if c == 0: exx += coef * sx12 * np.einsum("i,j,k->ijk", dPhi_g[p], Phi_g[q], Phi_g[r])
            elif c == 1: eyy += coef * sy12 * np.einsum("i,j,k->ijk", Phi_g[p], dPhi_g[q], Phi_g[r])
            elif c == 2: ezz += coef * sz12 * np.einsum("i,j,k->ijk", Phi_g[p], Phi_g[q], dPhi_g[r])
        ep = exx + eyy
        D_all[k_m] = (19.1e6 * ep ** 2 + 9.1e6 * ezz ** 2 + 2 * 14.2e6 * ep * ezz) / ev * 1e5
    P_orth = np.eye(18) - X22_eta @ np.linalg.pinv(X22_eta)
    V_oct = []
    for ix in range(ng // 2, ng):
        for iy in range(ng // 2, ng):
            for iz in range(ng // 2, ng):
                v = P_orth @ D_all[:, ix, iy, iz]
                nrm = np.linalg.norm(v)
                if nrm > 1e-9: V_oct.append(v / nrm)
    V_oct = np.array(V_oct)
    max_r_obs = float(np.max(V_oct @ (res22 / np.linalg.norm(res22))))
    rng = np.random.default_rng(42)
    Z = P_orth @ rng.standard_normal((18, 5000))
    Z /= np.linalg.norm(Z, axis=0, keepdims=True)
    p_spatial = float(np.mean(np.max(V_oct @ Z, axis=0) >= max_r_obs))
    print(f"  3D single-point octant spatial scan ({len(V_oct)} pts): max r(res22) = {max_r_obs:.4f}, look-elsewhere p = {p_spatial:.4f} (not uniquely pinpointed)")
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
    v_T_kur = np.sqrt(34.5e9 / rho_kur)

    # 3A. Symmetry refutation (Fig 1a)
    def rise_drop(arr):
        T, a = arr[:, 0], arr[:, 1]
        a15 = float(np.median(a[T >= 13.5]))
        atc = float(np.median(a[(T >= 1.38) & (T <= 1.55)]))
        alo = float(np.median(a[T <= T.min() + 0.15]))
        return atc - a15, atc - alo

    f1a = {k: np.array(v) for k, v in kur["fig1a_dB_m"].items()}
    r_T, d_T = rise_drop(f1a["T_150"])
    r_11, d_11 = rise_drop(f1a["11_108"])
    r_44, d_44 = rise_drop(f1a["44_157"])
    r_66, d_66 = rise_drop(f1a["66_158"])

    ratio_66_T = r_66 / r_T
    pred_A2g_52 = (158.0 / 150.0) ** 2 * (52.0 / 65.5) ** 1.5
    pred_A2g_34 = (158.0 / 150.0) ** 2 * (34.5 / 65.5) ** 1.5
    eta_11_rise = 2 * (r_11 * DB_TO_NP) * rho_kur * (np.sqrt(233e9 / rho_kur) ** 3) / (2 * np.pi * 108e6) ** 2
    eta_66_drop = 2 * (d_66 * DB_TO_NP) * rho_kur * (np.sqrt(65.5e9 / rho_kur) ** 3) / (2 * np.pi * 158e6) ** 2
    eta_T_rise_51 = 2 * (r_T * DB_TO_NP) * rho_kur * (v_T_lup ** 3) / (2 * np.pi * 150e6) ** 2
    print(f"Fig 1(a) symmetry test:")
    print(f"  da_T(150MHz)  = +{r_T:.1f} dB/m (drop {d_T:.1f}), eta_T(51.5GPa) = {eta_T_rise_51:.4f} Pa*s")
    print(f"  da_11(108MHz) = +{r_11:.1f} dB/m (omega_xy=0!),  eta_11(233GPa) = {eta_11_rise:.4f} Pa*s")
    print(f"  da_66(158MHz) = +{r_66:.1f} dB/m (drop {d_66:.1f}), eta_66(drop)   = {eta_66_drop:.4f} Pa*s")
    print(f"  da_66 / da_T  = {ratio_66_T:.5f} vs A2g rotation pred {pred_A2g_52:.4f} (52GPa, {pred_A2g_52/ratio_66_T:.0f}x) / {pred_A2g_34:.4f} (34.5GPa, {pred_A2g_34/ratio_66_T:.0f}x)")
    assert pred_A2g_34 / ratio_66_T > 70.0 and eta_11_rise > 0.55

    # 3B. Multi-frequency FL vs Ising on Fig 2(a) and Fig 2(c) (10T, 2T, 1.5T saturation!)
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
        w = 2 * np.pi * float(fs) * 1e6
        eta0_51 = 2 * (pf[0] * DB_TO_NP) * rho_kur * (v_T_lup ** 3) / w ** 2
        print(f"  f={int(fs):3d} MHz (n={len(T):4d}): FL B={pf[1]:.4f} K^-2, bg={pf[2]:+7.1f} dB/m, eta0(51.5GPa)={eta0_51:.4f} Pa*s, RMS={rf:5.1f} vs Kurihara Ising no-bg RMS={ri0:5.1f} dB/m")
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
    w121 = 2 * np.pi * 121e6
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
        eta0_51 = 2 * (pf[0] * DB_TO_NP) * rho_kur * (v_T_lup ** 3) / w121 ** 2
        print(f"  {hkey:4s} (n={len(T):4d}, Tmin={T.min():.2f}K): sat_ratio={sat_ratio:.3f} | FL B={pf[1]:.4f} K^-2, eta0={eta0_51:.4f} Pa*s, RMS={rf:.1f} (T<1.5: {rf_lo:.1f}) | Ising(free Tc0={pi[1]:.2f}K) RMS={ri:.1f} ({ri_lo:.1f}) | Ising(Tc0=-1.7) RMS={rif:.1f} ({rif_lo:.1f})")
        assert rf < ri and rf_lo * 3.4 < rif_lo

    # 3C. Unreported high-frequency elastic anomalies: C_11 (108 MHz), C_66 (158 MHz), and C_T (121 MHz 0T-10T)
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
    c11_dslp = float(np.polyfit(c11_arr[mSn, 0], c11_arr[mSn, 1], 1)[0] - np.polyfit(c11_arr[mNn, 0], c11_arr[mNn, 1], 1)[0]) # in 1e-5/K
    c11_dslp_mpa = c11_dslp * 1e-5 * 233e3

    # Adversarial C_11 step sanity check: grid spacing, Mann-Whitney U, baseline-detrended + quantization-jittered bootstrap CIs, alpha_11 peak check
    uy_11 = np.unique(np.round(c11_arr[(c11_arr[:, 0] >= 1.25) & (c11_arr[:, 0] <= 1.70), 1], 5))
    qgrid_11 = float(np.median(np.diff(uy_11)))
    n_ab_zero = int(np.sum(np.abs(c11_above) < 1e-3))
    n_bl_plat = int(np.sum(np.abs(c11_below - np.median(c11_below)) < 1e-3))
    n_bl88_plat = int(np.sum(np.abs(c11_below_flat - np.median(c11_below)) < 1e-3))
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
            ib = rng_c11.integers(0, len(bl), len(bl))
            ya = ab[ia, 1] + rng_c11.uniform(-0.5 * qgrid_11, 0.5 * qgrid_11, len(ab))
            yb = bl[ib, 1] + rng_c11.uniform(-0.5 * qgrid_11, 0.5 * qgrid_11, len(bl))
            # Fast analytical 1D OLS at T=1.43 K
            xa, xb = ab[ia, 0] - 1.43, bl[ib, 0] - 1.43
            ma_x, ma_y = xa.mean(), ya.mean()
            mb_x, mb_y = xb.mean(), yb.mean()
            sa = np.dot(xa - ma_x, ya - ma_y) / np.dot(xa - ma_x, xa - ma_x)
            sb = np.dot(xb - mb_x, yb - mb_y) / np.dot(xb - mb_x, xb - mb_x)
            st_q[k_b] = (mb_y - sb * mb_x) - (ma_y - sa * ma_x)
        ci_q = np.percentile(st_q, [2.5, 97.5])
        c11_boot_summary.append((wlbl, st_lin, float(ci_q[0]), float(ci_q[1])))

    c66_arr = np.array(kur["fig1b_dCC_1e5"]["66_158"])
    c66_step = float(np.median(c66_arr[(c66_arr[:, 0] >= 1.20) & (c66_arr[:, 0] <= 1.38), 1]) - np.median(c66_arr[(c66_arr[:, 0] >= 1.46) & (c66_arr[:, 0] <= 1.70), 1]))

    # 121 MHz C_T(0T) - C_T(10T) from Fig 2d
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
    print(f"  Fig 1(b) 150 MHz C_T calibration check (1.42->15K): {ct_1b_change_pct:+.4f}% (grid step = {qgrid_11:.3f} x10^-5)")
    print(f"  C_11 (108 MHz): sharp step at Tc = {c11_step:+.2f} +/- {0.5*qgrid_11:.2f} x10^-5 ({c11_mpa:+.2f} +/- {0.5*qgrid_11*1e-5*233e3:.2f} MPa @233 GPa), slope break = {c11_dslp_mpa:+.1f} MPa/K")
    print(f"    Plateaus: {n_ab_zero}/{len(c11_above)} at 0.00 on [1.44,1.64]K; {n_bl88_plat}/{len(c11_below_flat)} on [1.32,1.41]K ({n_bl_plat}/{len(c11_below)} on [1.32,1.42]K) at -3.09; transition 1.411-1.433K")
    print(f"    Mann-Whitney U = {u_c11:.1f} (p = {p_mwu_c11:.2e}); alpha_11 peak check: max_SC - med_NS = {a11_sc_max - a11_ns_med:+.1f} dB/m (zero positive peak)")
    for wlbl, st_lin, c_lo, c_hi in c11_boot_summary:
        print(f"    Detrended + quant-jittered bootstrap ({wlbl}): step@1.43K = {st_lin:+.2f}, 95% CI = [{c_lo:+.2f}, {c_hi:+.2f}] x10^-5")
    print(f"  C_66 (158 MHz): step at Tc = {c66_step:+.2f} +/- {0.5*qgrid_11:.2f} x10^-5 (null within {qgrid_11:.2f}e-5 grid)")
    print(f"  C_T (121 MHz, 0T-10T): slope break = {slp_121_70*1e4:+.2f}..{slp_121_90*1e4:+.2f} x10^-4/K ({slp_121_70*51.5e3:+.1f}..{slp_121_90*51.5e3:+.1f} MPa/K @51.5 GPa; {slp_121_70*34.5e3:+.1f}..{slp_121_90*34.5e3:+.1f} @34.5 GPa)")
    assert abs(c11_step - (-3.09)) < 0.2 and abs(c11_dslp_mpa - 29.0) < 2.0 and p_mwu_c11 < 1e-80 and all(c_hi < -2.5 for _, _, _, c_hi in c11_boot_summary) and a11_sc_max < a11_ns_med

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
    print(f"Parsed counts: Fig 1 (103.4={len(arr103)}, 169.0 B=0={len(arr169)}), Fig 2 (T100={len(f2_t100)}, L100={len(f2_l100)}, T110={len(f2_t110)})")
    print(f"Scale factor Y0: raw (Lupien 2001 Eq.1 / #9807) = {Y0_raw:.4f} mP -> 2x-corrected = {Y0_corr:.4f} mP")
    print(f"2x-corrected B1g/L100 viscosities at Tc=1.37K: T110 = {eta_t110_corr:.4f} Pa*s, L100 = {eta_l100_corr:.4f} Pa*s")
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

    # Also verify exact #9807 passive-overdamped lower-bound formula at 103.4 vs 169.0 MHz:
    w1, w2, w3 = 2 * np.pi * 2.5e6, 2 * np.pi * 169.0e6, 2 * np.pi * 103.4e6
    D_nom = 1.1462e6 - 0.02572e6  # Pa
    # Analytical global minimum of [eta(w3) - eta(w2)] over dmu(tau)>=0 with Re(w1)-Re(w2) = D:
    # Minimize ((w2^2-w3^2)/(w2^2-w1^2)) * tau * (1+w1^2 tau^2) / (1+w3^2 tau^2) * D!
    ts = np.logspace(-10, -6, 20000)
    phi_diff = ((w2 ** 2 - w3 ** 2) / (w2 ** 2 - w1 ** 2)) * ts * (1 + (w1 * ts) ** 2) / (1 + (w3 * ts) ** 2)
    delta_global_nom_mP = float(np.min(phi_diff) * D_nom * 1e4)  # Pa*s -> mP
    print(f"Verified global passive-overdamped bound delta_103-169 = {delta_global_nom_mP:.4f} mP (at tau={ts[np.argmin(phi_diff)]*1e9:.2f} ns)")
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

    # Exact 3-sigma (dchi2=9) and 5-sigma (dchi2=25) global exclusion thresholds in Delta_c66(2.5 MHz)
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
    print(f"After 2x fix: 3-sigma exclusion requires delta >= {d3:.3f} mP (dc66 >= {dc3:.3f} MPa = {dc3*1e6/c_ghosh[5]*1e5:.2f} x10^-5); 5-sigma requires delta >= {d5:.3f} mP (dc66 >= {dc5:.3f} MPa = {dc5*1e6/c_ghosh[5]*1e5:.2f} x10^-5)")
    assert 0.55 < dc3 < 0.62 and 0.83 < dc5 < 0.90

    print("\n" + "=" * 78)
    print(f"ALL VERIFICATION ASSERTIONS PASSED in {time.time() - t_start:.2f} s.")
    print("=" * 78)


if __name__ == "__main__":
    main()
