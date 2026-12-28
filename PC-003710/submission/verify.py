#!/usr/bin/env python3
"""
Self-contained verification script for PC-003710 (PC-3710):
Gauge-covariant complex Langevin kernels for cold finite-density lattice QCD.

Dependencies: Python 3 standard library, numpy, scipy ONLY (no numba, no network).
Target runtime: ~60-90 seconds (well under 5 minutes).

Verifies four core results:
  [Part 1] Exact SL(3,C) gauge covariance, global invertibility (det H_X != 0 everywhere
           on SL(3,C)^{4V}), unimodularity (det exp(A_X) == 1), Cartan Sym * SO(8,C)
           decomposition (pure complex-noise SO(8,C) boosts with K_X == I_8, div K_X == 0),
           SU(3) d^{abc} identity sum_{b,c} d^{abc} t^c t^b = (5/6) t^a, closed-form
           Frechet-derivative Ito divergence, and exact gauge invariance of (L_K O)[U^g] = (L_K O)[U]
           on a 4D SL(3,C) lattice. Also checks exact pole cancellation for local HDQCD
           fermion-determinant kernels via holomorphic adjugates.
  [Part 2] Exact Non-Abelian Lie-Group Weak-Order-2.0 Curvature Theorem & GL-SRK2 Integrator:
           verifies all four link-local non-Abelian O(eps^2) commutator defects (C_K^{ag},
           F_{curv,(4)}^c, F_{curv,F}^c, M_2^{pk} / V_{1,tot}^c, F_{curv,DF}^c) in both
           fundamental and adjoint representations to <1e-14, verifies exact recovery of
           Ukawa-Fukugita at K=I_8 and non-vanishing -(C_A/12) D_c(k^2) for scalar field-
           dependent kernels, verifies O(N_dof) rank-2 Levy-area covariance, and demonstrates
           global weak order 2.0 (local order ~3.0) of GL-SRK2 on SL(3,C)^2 with a cross-link
           coupled non-scalar matrix-exponential kernel vs order ~1.0 for EM and naive RK2.
  [Part 3] Kernel-Zero Ergodicity Obstruction & Unwanted Schwinger-Dyson Solutions Diagnostics:
           on 1-link SU(3) HDQCD at the determinant-zero threshold c_+ = 1 (exact Weyl
           quadrature), proves a determinant-vanishing kernel H = (det(I+U)/c_0) I_8 admits
           a spurious kernelled SD solution (|L_K P| ~ 0, N_U = 0, wrong <P>) caught by
           the unkernelled SD residual |L_I P| >> 0; on complex 1-link SU(3) (reproducing
           Scherzer et al. beta=i to all digits), proves the Mandl-Seiler-Sexty (2508.14512)
           compact-SU(3) L^2 bound |<P^3>_CL| <= C^{(2)} ||P^3||_{L^2} flags wrong convergence.
  [Part 4] Matched-Control 4D SU(3) Lattice QCD Benchmarks (below the thermal crossover):
           (4A) 4D SU(3) dynamical Nf=4 unimproved staggered QCD on 2^4 (beta=4.8, m=0.1,
                mu=0.45) and
           (4B) 4D SU(3) cold heavy-dense QCD (HDQCD) on 4x2^3 (beta=5.4 < beta_c ~ 5.69,
                kappa=0.12, mu=1.35, Nf=1),
           comparing spatial-accelerated & unimodular d^{abc} matrix-exponential gauge-covariant
           kernels against matched-dt_0, matched-cooling unkernelled CL and exact phase-quenched
           HMC/Metropolis reweighting, with hot/cold starts, autocorrelation-adjusted errors,
           6-window N_U histories, boundary terms B_{1,K}(Y) & B_{1,I}(Y), drift-norm quantiles,
           and compact-SU(3)^{4V} MSS25 L^1/L^inf bounds.
"""

import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
import numpy as np
from scipy.linalg import expm


# =============================================================================
# Core SU(3) / SL(3,C) Linear Algebra & Lattice Primitives
# =============================================================================

def build_su3_algebra():
    lam = np.zeros((8, 3, 3), dtype=np.complex128)
    lam[0, 0, 1] = lam[0, 1, 0] = 1.0
    lam[1, 0, 1] = -1.0j; lam[1, 1, 0] = 1.0j
    lam[2, 0, 0] = 1.0; lam[2, 1, 1] = -1.0
    lam[3, 0, 2] = lam[3, 2, 0] = 1.0
    lam[4, 0, 2] = -1.0j; lam[4, 2, 0] = 1.0j
    lam[5, 1, 2] = lam[5, 2, 1] = 1.0
    lam[6, 1, 2] = -1.0j; lam[6, 2, 1] = 1.0j
    lam[7, 0, 0] = 1.0 / np.sqrt(3.0)
    lam[7, 1, 1] = 1.0 / np.sqrt(3.0)
    lam[7, 2, 2] = -2.0 / np.sqrt(3.0)
    T = 0.5 * lam
    f_abc = np.zeros((8, 8, 8), dtype=np.float64)
    d_abc = np.zeros((8, 8, 8), dtype=np.float64)
    for a in range(8):
        for b in range(8):
            cm = T[a] @ T[b] - T[b] @ T[a]
            am = T[a] @ T[b] + T[b] @ T[a]
            for c in range(8):
                f_abc[a, b, c] = np.real(-2.0j * np.trace(cm @ T[c]))
                d_abc[a, b, c] = np.real(2.0 * np.trace(am @ T[c]))
    return T, f_abc, d_abc


T, F_ABC, D_ABC = build_su3_algebra()
I3 = np.eye(3, dtype=np.complex128)


def det_3x3(A):
    return (A[..., 0, 0] * (A[..., 1, 1] * A[..., 2, 2] - A[..., 1, 2] * A[..., 2, 1])
          - A[..., 0, 1] * (A[..., 1, 0] * A[..., 2, 2] - A[..., 1, 2] * A[..., 2, 0])
          + A[..., 0, 2] * (A[..., 1, 0] * A[..., 2, 1] - A[..., 1, 1] * A[..., 2, 0]))


def adjugate_3x3(A):
    adj = np.empty_like(A)
    a00, a01, a02 = A[..., 0, 0], A[..., 0, 1], A[..., 0, 2]
    a10, a11, a12 = A[..., 1, 0], A[..., 1, 1], A[..., 1, 2]
    a20, a21, a22 = A[..., 2, 0], A[..., 2, 1], A[..., 2, 2]
    adj[..., 0, 0] =  a11 * a22 - a12 * a21
    adj[..., 0, 1] = -(a01 * a22 - a02 * a21)
    adj[..., 0, 2] =  a01 * a12 - a02 * a11
    adj[..., 1, 0] = -(a10 * a22 - a12 * a20)
    adj[..., 1, 1] =  a00 * a22 - a02 * a20
    adj[..., 1, 2] = -(a00 * a12 - a02 * a10)
    adj[..., 2, 0] =  a10 * a21 - a11 * a20
    adj[..., 2, 1] = -(a00 * a21 - a01 * a20)
    adj[..., 2, 2] =  a00 * a11 - a01 * a10
    return adj


def inv_sl3(U):
    return adjugate_3x3(U)


def expm_sl3(X):
    shape = X.shape
    Xf = X.reshape(-1, 3, 3)
    norm = np.max(np.abs(Xf), axis=(-2, -1))
    if not np.all(np.isfinite(norm)) or np.max(norm) > 1e6:
        return np.full(shape, np.nan, dtype=np.complex128)
    s = np.maximum(0, np.ceil(np.log2(np.maximum(norm, 1e-12) * 8.0))).astype(np.int32)
    smax = min(int(np.max(s)), 24)
    s = np.minimum(s, smax)
    A = Xf * (2.0 ** (-s))[:, None, None]
    res = I3[None] + A
    Ak = A
    fact = 1.0
    for k in range(2, 9):
        Ak = Ak @ A
        fact *= k
        res = res + Ak / fact
    for step in range(smax):
        m = s > step
        res[m] = res[m] @ res[m]
    d = det_3x3(res)
    res = res / (d ** (1.0 / 3.0))[:, None, None]
    return res.reshape(shape)


def reproject_su3(U):
    r0 = U[..., 0, :]
    r0 = r0 / np.linalg.norm(r0, axis=-1, keepdims=True)
    r1 = U[..., 1, :]
    r1 = r1 - np.sum(r1 * r0.conj(), axis=-1, keepdims=True) * r0
    r1 = r1 / np.linalg.norm(r1, axis=-1, keepdims=True)
    r2 = np.cross(r0.conj(), r1.conj())
    return np.stack([r0, r1, r2], axis=-2)


def adjoint_rep(g):
    """Exact holomorphic Ad(g)_{ab} = 2 Tr(t^a g t^b g^{-1}) in SO(8, C) for g in SL(3,C)."""
    gi = inv_sl3(g)
    # g t^b g^{-1}
    gtg = np.einsum('...ij,bjk,...kl->...bil', g, T, gi)
    return 2.0 * np.einsum('aij,...bji->...ab', T, gtg)


def expm_and_div_sym8(A, DA):
    """
    Exact vectorized H = exp(A), K = H H^T = exp(2A) (for symmetric A), and Ito divergence
    divK_a = sum_b (D_b K)_{ab} via scaling-and-squaring Frechet derivative.
    A: (..., 8, 8), DA: (..., b, p, q) = D_b A^{pq}.
    """
    orig_shape = A.shape[:-2]
    Af = A.reshape(-1, 8, 8)
    DAf = DA.reshape(-1, 8, 8, 8)
    N = Af.shape[0]
    I8 = np.eye(8, dtype=np.complex128)[None]

    normA = np.max(np.abs(Af), axis=(-2, -1))
    s = max(0, int(np.ceil(np.log2(max(float(np.max(normA)), 1e-12) * 8.0))))
    scale = 2.0 ** (-s)
    M0 = Af * scale
    dM0 = DAf * scale

    pows = [np.broadcast_to(I8, (N, 8, 8))]
    for _ in range(1, 8):
        pows.append(pows[-1] @ M0)
    facts = [1.0]
    for k in range(1, 10):
        facts.append(facts[-1] * k)

    E = I8 + M0
    for k in range(2, 8):
        E = E + pows[k] / facts[k]
    E = E + (pows[7] @ M0) / facts[8]
    H = E.copy()
    for _ in range(s):
        H = H @ H

    dE = np.zeros_like(dM0)
    for j in range(8):
        Rsum = np.zeros((N, 8, 8), dtype=np.complex128)
        for l in range(8 - j):
            Rsum += pows[l] / facts[j + l + 1]
        dE += (pows[j][:, None] @ dM0) @ Rsum[:, None]

    for _ in range(s + 1):
        E1 = E[:, None]
        dE = dE @ E1 + E1 @ dE
        E = E @ E

    divK = np.einsum('nbab->na', dE)
    return H.reshape(orig_shape + (8, 8)), E.reshape(orig_shape + (8, 8)), divK.reshape(orig_shape + (8,))


def staples_fwd_bwd(U, Ui):
    W_fwd = np.zeros_like(U)
    W_bwd = np.zeros_like(U)
    for mu in range(4):
        Sf = np.zeros_like(U[mu])
        Sb = np.zeros_like(U[mu])
        for nu in range(4):
            if nu == mu:
                continue
            U_pmu_nu = np.roll(U[nu], -1, axis=mu)
            Ui_pmu_nu = np.roll(Ui[nu], -1, axis=mu)
            U_pnu_mu = np.roll(U[mu], -1, axis=nu)
            Ui_pnu_mu = np.roll(Ui[mu], -1, axis=nu)
            Sf += U_pmu_nu @ Ui_pnu_mu @ Ui[nu]
            Sb += U[nu] @ U_pnu_mu @ Ui_pmu_nu

            Ui_pmu_mnu_nu = np.roll(np.roll(Ui[nu], -1, axis=mu), 1, axis=nu)
            U_pmu_mnu_nu = np.roll(np.roll(U[nu], -1, axis=mu), 1, axis=nu)
            Ui_mnu_mu = np.roll(Ui[mu], 1, axis=nu)
            U_mnu_mu = np.roll(U[mu], 1, axis=nu)
            U_mnu_nu = np.roll(U[nu], 1, axis=nu)
            Ui_mnu_nu = np.roll(Ui[nu], 1, axis=nu)
            Sf += Ui_pmu_mnu_nu @ Ui_mnu_mu @ U_mnu_nu
            Sb += Ui_mnu_nu @ U_mnu_mu @ U_pmu_mnu_nu
        W_fwd[mu] = U[mu] @ Sf
        W_bwd[mu] = Sb @ Ui[mu]
    return W_fwd, W_bwd


def plaquette_avg(U, Ui):
    total = 0.0 + 0.0j
    for mu in range(4):
        for nu in range(mu + 1, 4):
            P = U[mu] @ np.roll(U[nu], -1, axis=mu) @ np.roll(Ui[mu], -1, axis=nu) @ Ui[nu]
            total += 0.5 * np.mean(np.trace(P + inv_sl3(P), axis1=-2, axis2=-1)) / 3.0
    return total / 6.0


def polyakov_loops(U):
    U0 = U[0]
    Nt = U0.shape[0]
    P_all = U0.copy()
    for step in range(1, Nt):
        P_all = P_all @ np.roll(U0, -step, axis=0)
    return P_all


def unitarity_norm(U):
    diff = U @ U.conj().swapaxes(-2, -1) - I3
    return float(np.mean(np.real(np.trace(diff @ diff, axis1=-2, axis2=-1))))


def gauge_cooling(U, n_cool=2, alpha_cool=0.05):
    for _ in range(n_cool):
        M = np.zeros(U.shape[1:], dtype=np.complex128)
        for mu in range(4):
            M += U[mu] @ U[mu].conj().swapaxes(-2, -1) - np.roll(U[mu].conj().swapaxes(-2, -1) @ U[mu], 1, axis=mu)
        Mh = 0.5 * (M + M.conj().swapaxes(-2, -1))
        H = Mh - (np.trace(Mh, axis1=-2, axis2=-1)[..., None, None] / 3.0) * I3
        max_h = float(np.max(np.abs(H)))
        step = alpha_cool if max_h * alpha_cool < 0.2 else 0.2 / max(max_h, 1e-12)
        g = expm_sl3(-step * H)
        gi = inv_sl3(g)
        for mu in range(4):
            U[mu] = g @ U[mu] @ np.roll(gi, -1, axis=mu)
    return U


def autocorr_time(x):
    x = np.asarray(x, dtype=np.float64)
    n = len(x)
    if n < 10:
        return 0.5
    xc = x - np.mean(x)
    var = float(np.dot(xc, xc) / n)
    if var < 1e-18:
        return 0.5
    tau = 0.5
    for lag in range(1, min(n // 3, 60) + 1):
        rho = float(np.dot(xc[:-lag], xc[lag:]) / (n * var))
        if rho <= 0.0:
            break
        tau += rho
        if lag >= 6.0 * tau:
            break
    return max(0.5, tau)


# =============================================================================
# PART 1: Exact SL(3,C) Kernel Algebra, Global Invertibility, Cartan Split,
#         Frechet Divergence, & Exact Generator Gauge Invariance
# =============================================================================

def verify_part1():
    print("=" * 78)
    print("[PART 1] Exact SL(3,C) Gauge Covariance, Global Invertibility & Frechet Div")
    print("=" * 78)
    rng = np.random.default_rng(20261)

    # 1.1 Exact holomorphic orthogonality Ad(g) in SO(8,C) on wildly non-unitary SL(3,C)
    g_wild = expm_sl3(1j * np.einsum('na,aij->nij', 0.9 * (rng.normal(size=(50, 8)) + 1j * rng.normal(size=(50, 8))), T))
    Ad_g = adjoint_rep(g_wild)
    orth_err = float(np.max(np.abs(np.einsum('nba,nbc->nac', Ad_g, Ad_g) - np.eye(8)[None])))
    det_ad_err = float(np.max(np.abs(np.linalg.det(Ad_g) - 1.0)))
    max_nu_g = float(np.max(np.real(np.trace((g_wild @ g_wild.conj().swapaxes(-2, -1) - I3) ** 2, axis1=-2, axis2=-1))))
    print(f"  1.1 Ad(g) in SO(8,C) on 50 non-unitary SL(3,C) (max N_U={max_nu_g:.1f}): "
          f"||Ad^T Ad - I||={orth_err:.2e}, |det Ad - 1|={det_ad_err:.2e}")
    assert orth_err < 1e-11 and det_ad_err < 1e-11

    # 1.2 SU(3) d^{abc} identity: sum_{b,c} d^{abc} t^c t^b = (5/6) t^a
    d_id_err = float(np.max(np.abs(np.einsum('abc,cij,bjk->aik', D_ABC, T, T) - (5.0 / 6.0) * T)))
    print(f"  1.2 Exact SU(3) identity sum_{{b,c}} d^{{abc}} t^c t^b = (5/6) t^a: err={d_id_err:.2e}")
    assert d_id_err < 1e-14

    # 1.3 4D SL(3,C) lattice covariance of H_X = g_mu * exp(alpha_X) * exp(A_X), K_X, divK_X, and (L_K P)
    Nt, Ns = 2, 2
    U = expm_sl3(1j * np.einsum('...a,aij->...ij', 0.35 * (rng.normal(size=(4, Nt, Ns, Ns, Ns, 8))
                                                           + 0.7j * rng.normal(size=(4, Nt, Ns, Ns, Ns, 8))), T))
    g_lat = expm_sl3(1j * np.einsum('...a,aij->...ij', 0.45 * (rng.normal(size=(Nt, Ns, Ns, Ns, 8))
                                                               + 0.6j * rng.normal(size=(Nt, Ns, Ns, Ns, 8))), T))
    gi_lat = inv_sl3(g_lat)
    U_g = np.empty_like(U)
    for mu in range(4):
        U_g[mu] = g_lat @ U[mu] @ np.roll(gi_lat, -1, axis=mu)
    Ad_lat = adjoint_rep(g_lat)  # (Nt, Ns, Ns, Ns, 8, 8)

    def eval_full_exp_kernel(U_in, beta=4.8, g0=1.0, gs=2.0, c_sc=0.12 + 0.05j, gB=0.06 + 0.02j):
        Ui = inv_sl3(U_in)
        Wf, Wb = staples_fwd_bwd(U_in, Ui)
        Fg = 1j * (beta / 6.0) * np.einsum('aij,...ji->...a', T, Wf - Wb)
        alpha = (c_sc / 36.0) * np.trace(Wf + Wb, axis1=-2, axis2=-1)
        D_alpha = (1j * c_sc / 36.0) * np.einsum('aij,...ji->...a', T, Wf - Wb)
        Bc = (2.0 / 6.0) * np.einsum('aij,...ji->...a', T, Wf + Wb)
        DB = (2.0j / 6.0) * (np.einsum('cij,bjk,...ki->...bc', T, T, Wf)
                           - np.einsum('bij,cjk,...ki->...bc', T, T, Wb))
        A = gB * np.einsum('abc,...c->...ab', D_ABC, Bc)
        DA = gB * np.einsum('pqc,...bc->...bpq', D_ABC, DB)
        H0, K0, divK0 = expm_and_div_sym8(A, DA)
        g_arr = np.empty((4, Nt, Ns, Ns, Ns), dtype=np.complex128)
        g_arr[0] = g0; g_arr[1:] = gs
        ea = g_arr * np.exp(alpha)
        e2a = ea ** 2
        H = ea[..., None, None] * H0
        K = e2a[..., None, None] * K0
        divK = e2a[..., None] * (divK0 + 2.0 * np.einsum('...ab,...b->...a', K0, D_alpha))
        Feff = np.einsum('...ab,...b->...a', K, Fg) + divK
        # Compute L_K P
        V_lat = Nt * Ns ** 3
        inv36V = 1.0 / (36.0 * V_lat)
        DP = (1j * inv36V) * np.einsum('aij,...ji->...a', T, Wf - Wb)
        trK = np.trace(K, axis1=-2, axis2=-1)
        kd = np.einsum('...ab,abc->...c', K, D_ABC)
        trW = np.trace(Wf + Wb, axis1=-2, axis2=-1)
        tr_tW = np.einsum('cij,...ji->...c', T, Wf + Wb)
        d2K = -inv36V * np.sum((1.0 / 6.0) * trK * trW + 0.5 * np.sum(kd * tr_tW, axis=-1))
        LKP = d2K + np.sum(Feff * DP)
        return H, K, divK, Feff, LKP, H0

    H1, K1, dK1, F1, LKP1, H0_1 = eval_full_exp_kernel(U)
    H2, K2, dK2, F2, LKP2, _ = eval_full_exp_kernel(U_g)

    # Check covariance: H[U^g] = Ad(g_x) H[U] Ad(g_x)^T, divK[U^g] = Ad(g_x) divK[U], (L_K P)[U^g] = (L_K P)[U]
    H_cov_err = float(np.max(np.abs(H2 - np.einsum('...ac,...cd,...bd->...ab', Ad_lat[None], H1, Ad_lat[None]))))
    K_cov_err = float(np.max(np.abs(K2 - np.einsum('...ac,...cd,...bd->...ab', Ad_lat[None], K1, Ad_lat[None]))))
    dK_cov_err = float(np.max(np.abs(dK2 - np.einsum('...ab,...b->...a', Ad_lat[None], dK1))))
    LKP_inv_err = float(abs(LKP2 - LKP1))
    det_unimod_err = float(np.max(np.abs(np.linalg.det(H0_1) - 1.0)))
    min_det_H = float(np.min(np.abs(np.linalg.det(H1))))
    print(f"  1.3 4D SL(3,C) gauge covariance: H err={H_cov_err:.2e}, K err={K_cov_err:.2e}, "
          f"divK err={dK_cov_err:.2e}, |(L_K P)[U^g]-(L_K P)[U]|={LKP_inv_err:.2e}")
    print(f"      Global invertibility: |det exp(A_X) - 1|={det_unimod_err:.2e}, min|det H_X|={min_det_H:.4f} > 0")
    assert H_cov_err < 1e-11 and K_cov_err < 1e-11 and dK_cov_err < 1e-10 and LKP_inv_err < 1e-10
    assert det_unimod_err < 1e-12 and min_det_H > 0.1

    # 1.4 Finite-difference check of closed-form Frechet divergence divK_X^a on link (0,0,0,0,0)
    eps = 1e-6
    divK_fd = np.zeros(8, dtype=np.complex128)
    for b in range(8):
        Up = U.copy(); Up[0, 0, 0, 0, 0] = expm(1j * eps * T[b]) @ U[0, 0, 0, 0, 0]
        Um = U.copy(); Um[0, 0, 0, 0, 0] = expm(-1j * eps * T[b]) @ U[0, 0, 0, 0, 0]
        _, Kp, _, _, _, _ = eval_full_exp_kernel(Up)
        _, Km, _, _, _, _ = eval_full_exp_kernel(Um)
        divK_fd += (Kp[0, 0, 0, 0, 0, :, b] - Km[0, 0, 0, 0, 0, :, b]) / (2.0 * eps)
    fd_err = float(np.max(np.abs(divK_fd - dK1[0, 0, 0, 0, 0])))
    print(f"  1.4 Closed-form Frechet divK vs central finite difference: err={fd_err:.2e}")
    assert fd_err < 1e-8

    # 1.5 Cartan Sym * SO(8,C) decomposition: antisymmetric A_f^{ab} = i alpha_f f^{abc} Q^c => K = H H^T == I_8!
    Ui = inv_sl3(U)
    Wf, Wb = staples_fwd_bwd(U, Ui)
    Qc = np.einsum('aij,ji->a', T, (Wf[0, 0, 0, 0, 0] - Wb[0, 0, 0, 0, 0]) / (1.0j))
    A_so8 = 0.15j * np.einsum('abc,c->ab', F_ABC, Qc)
    H_so8 = expm(A_so8)
    K_so8 = H_so8 @ H_so8.T
    so8_err = float(np.max(np.abs(K_so8 - np.eye(8))))
    im_so8 = float(np.linalg.norm(H_so8.imag))
    print(f"  1.5 Pure complex-noise SO(8,C) boost H=exp(i alpha_f f^{{abc}} Q^c): ||H H^T - I_8||={so8_err:.2e}, ||Im H||_F={im_so8:.3f}")
    assert so8_err < 1e-13 and im_so8 > 0.1

    # 1.6 Exact pole cancellation for holomorphic local HDQCD determinant kernel via adjugate
    P_test = expm(1j * np.einsum('a,aij->ij', 0.5 * (rng.normal(size=8) + 0.5j * rng.normal(size=8)), T))
    cp = 1.0
    Ap = I3 + cp * P_test
    dp = det_3x3(Ap)
    adj_Ap = adjugate_3x3(Ap)
    D_dp = 1j * cp * np.einsum('aij,ji->a', T, P_test @ adj_Ap)
    # Check K * (2 D ln det) + D(K) with K = dp^2 I_8 equals 4 dp D_dp with zero division!
    lhs_pole = (dp ** 2) * (2.0 * D_dp / dp) + 2.0 * dp * D_dp
    rhs_poly = 4.0 * dp * D_dp
    pole_err = float(np.max(np.abs(lhs_pole - rhs_poly)))
    print(f"  1.6 Exact holomorphic determinant pole cancellation (adjugate): err={pole_err:.2e}")
    assert pole_err < 1e-13


# =============================================================================
# PART 2: Exact Non-Abelian Lie-Group Weak-Order-2.0 Curvature Theorem & GL-SRK2
# =============================================================================

def verify_part2():
    print("\n" + "=" * 78)
    print("[PART 2] Non-Abelian Lie-Group Weak-Order-2.0 Curvature Theorem & GL-SRK2")
    print("=" * 78)
    rng = np.random.default_rng(20262)

    # 2.1 Verify all 3 non-Abelian operator commutator defects on BOTH fundamental and adjoint reps!
    T_adj = -1j * F_ABC
    F_v = rng.normal(size=8) + 1j * rng.normal(size=8)
    H_m = 0.25 * (rng.normal(size=(8, 8)) + 1j * rng.normal(size=(8, 8))) + np.eye(8)
    K_m = H_m @ H_m.T
    DH_t = 0.15 * (rng.normal(size=(8, 8, 8)) + 1j * rng.normal(size=(8, 8, 8)))
    DK_t = np.einsum('mja,ka->mjk', DH_t, H_m) + np.einsum('ja,mka->mjk', H_m, DH_t)

    # Compute exact theoretical curvature tensors
    A_ade = np.einsum('ab,cd,bce->ade', K_m, K_m, F_ABC)
    C1 = 0.5 * np.einsum('ade,adg->ge', A_ade, F_ABC)
    C2 = np.einsum('ade,edg->ag', A_ade, F_ABC)
    C_tot = (3.0 * C1 + 2.0 * C2) / 6.0
    C_sym = 0.5 * (C_tot + C_tot.T)
    F_c4 = 0.5 * np.einsum('ag,agc->c', C_tot, F_ABC)
    F_c3F = (1.0 / 6.0) * np.einsum('i,kl,ikm,mlc->c', F_v, K_m, F_ABC, F_ABC)
    M2 = np.einsum('im,mjk,ijp->pk', K_m, DK_t, F_ABC)
    M2_sym = 0.5 * (M2 + M2.T)
    V1_tot = (1.0 / 6.0) * np.einsum('im,mjk,ijp,pkc->c', K_m, DK_t, F_ABC, F_ABC)

    for rname, Rep in [('fund', T), ('adj', T_adj)]:
        # 4th order defect
        MK = np.einsum('ab,aij,bjk->ik', K_m, Rep, Rep)
        T1 = MK @ MK
        T2 = np.einsum('ac,bd,aij,bjk,ckl,dlm->im', K_m, K_m, Rep, Rep, Rep, Rep)
        T3 = np.einsum('ad,bc,aij,bjk,ckl,dlm->im', K_m, K_m, Rep, Rep, Rep, Rep)
        d4 = (1.0 / 6.0) * (2.0 * T1 - T2 - T3)
        p4 = -np.einsum('ag,gij,ajk->ik', C_sym, Rep, Rep) + 1j * np.einsum('c,cij->ij', F_c4, Rep)
        e4 = float(np.max(np.abs(d4 - p4)))

        # 3rd order F*K defect
        def op3_mat(idx_order, coeff):
            a, b, c = idx_order
            return -1j * np.einsum(f'ijk,{c}xy,{b}yz,{a}zw->xw', coeff, Rep, Rep, Rep)
        FK3 = np.einsum('i,jk->ijk', F_v, K_m)
        d3F = 0.5 * (op3_mat('ijk', FK3) + op3_mat('jki', FK3)) - (1.0 / 3.0) * (op3_mat('ijk', FK3) + op3_mat('jik', FK3) + op3_mat('jki', FK3))
        p3F = 1j * np.einsum('c,cij->ij', F_c3F, Rep)
        e3F = float(np.max(np.abs(d3F - p3F)))

        # 3rd order K*DK defect
        S_t = np.einsum('im,ja,mka->ijk', K_m, H_m, DH_t)
        d3K = -1j * np.einsum('im,mjk,kxy,jyz,izw->xw', K_m, DK_t, Rep, Rep, Rep)
        sym3K = sum((1.0 / 3.0) * op3_mat(o, S_t) for o in ['ijk', 'ikj', 'jik', 'kij', 'jki', 'kji'])
        p3K = -np.einsum('pk,kxy,pyz->xz', M2_sym, Rep, Rep) + 1j * np.einsum('c,cij->ij', V1_tot, Rep)
        e3K = float(np.max(np.abs((d3K - sym3K) - p3K)))
        print(f"  2.1 [{rname:4s}] Exact defects: 4th-order err={e4:.2e}, 3rd(F*K) err={e3F:.2e}, 3rd(K*DK) err={e3K:.2e}")
        assert e4 < 1e-13 and e3F < 1e-13 and e3K < 1e-13

    # Verify Jacobi cancellation (C_tot nonsymmetric yet F_c4 == 0 identically!), plus non-zero M2_sym & V1_tot,
    # Ukawa-Fukugita K=I_8 limits, and scalar field-dep limit V1 = -(C_A/12) D(k^2)
    c_asym = float(np.linalg.norm(C_tot - C_tot.T))
    fc4_norm = float(np.linalg.norm(F_c4))
    m2s_norm = float(np.linalg.norm(M2_sym))
    v1_norm = float(np.linalg.norm(V1_tot))
    print(f"      Jacobi cancellation: ||C_K - C_K^T||={c_asym:.4f} > 0 yet ||F_c4||={fc4_norm:.2e} == 0; "
          f"||M2_sym||={m2s_norm:.4f}, ||V1_tot||={v1_norm:.4f} > 0")
    A_id = np.einsum('ab,cd,bce->ade', np.eye(8), np.eye(8), F_ABC)
    C_id = (1.5 * np.einsum('ade,adg->ge', A_id, F_ABC) + 2.0 * np.einsum('ade,edg->ag', A_id, F_ABC)) / 6.0
    uf_diff_err = float(np.max(np.abs(C_id + 0.25 * np.eye(8))))
    uf_drift_err = float(np.max(np.abs((1.0 / 6.0) * np.einsum('i,kl,ikm,mlc->c', F_v, np.eye(8), F_ABC, F_ABC) + 0.5 * F_v)))
    k_val = 1.7 + 0.3j
    dk_vec = rng.normal(size=8) + 1j * rng.normal(size=8)
    DK_sc = np.einsum('m,jk->mjk', dk_vec, np.eye(8))
    V1_sc = (1.0 / 6.0) * np.einsum('im,mjk,ijp,pkc->c', k_val * np.eye(8), DK_sc, F_ABC, F_ABC)
    sc_err = float(np.max(np.abs(V1_sc + 0.5 * k_val * dk_vec)))
    print(f"      K=I_8 Ukawa-Fukugita limits: C_K=-I/4 err={uf_diff_err:.2e}, F_3F=-F/2 err={uf_drift_err:.2e}; "
          f"scalar V_1=-(C_A/12)D(k^2) err={sc_err:.2e}")
    assert c_asym > 0.1 and fc4_norm < 1e-13 and m2s_norm > 0.05 and v1_norm > 0.05
    assert uf_diff_err < 1e-14 and uf_drift_err < 1e-14 and sc_err < 1e-14

    # 2.2 Weak-order-2.0 convergence scaling on SL(3,C)^2 with cross-link coupled non-scalar matrix-exp kernel!
    beta_c, cp_c, cm_c, c2_c = 1.2 + 0.4j, 0.5 + 0.3j, 0.2 - 0.15j, 0.35 + 0.2j
    c_sc, g_B = 0.12 + 0.05j, 0.15 + 0.04j

    def batch_H_F(U_b, need_F=True):
        U1, U2 = U_b[:, 0], U_b[:, 1]
        U1i, U2i = inv_sl3(U1), inv_sl3(U2)
        Wf = np.stack([U1 @ U2, U2 @ U1], axis=1)
        Wb = np.stack([U2i @ U1i, U1i @ U2i], axis=1)
        alpha = (c_sc / 6.0) * np.trace(Wf + Wb, axis1=-2, axis2=-1)
        Bc = (2.0 / 3.0) * np.einsum('aij,bnji->bna', T, Wf + Wb)
        A = g_B * np.einsum('abc,mnc->mnab', D_ABC, Bc)
        if not need_F:
            shape = A.shape[:-2]
            Af = A.reshape(-1, 8, 8)
            s = max(0, int(np.ceil(np.log2(max(float(np.max(np.abs(Af))), 1e-12) * 8.0))))
            M0 = Af * (2.0 ** (-s))
            H = np.eye(8, dtype=np.complex128)[None] + M0
            P = M0; fact = 1.0
            for k in range(2, 9):
                P = P @ M0; fact *= k; H = H + P / fact
            for _ in range(s):
                H = H @ H
            return np.exp(alpha)[..., None, None] * H.reshape(shape + (8, 8))
        D_alpha = (1j * c_sc / 6.0) * np.einsum('aij,bnji->bna', T, Wf - Wb)
        DB = (2j / 3.0) * (np.einsum('cij,bjk,mnki->mnbc', T, T, Wf) - np.einsum('bij,cjk,mnki->mnbc', T, T, Wb))
        DA = g_B * np.einsum('pqc,mnbc->mnbpq', D_ABC, DB)
        H0_b, K0_b, divK0_b = expm_and_div_sym8(A, DA)
        ea = np.exp(alpha); e2a = ea ** 2
        H_b = ea[..., None, None] * H0_b
        K_b = e2a[..., None, None] * K0_b
        divK_b = e2a[..., None] * (divK0_b + 2.0 * np.einsum('mnab,mnb->mna', K0_b, D_alpha))
        F_raw = np.zeros((U_b.shape[0], 2, 8), dtype=np.complex128)
        F_raw[:, 0] = 1j * np.einsum('aij,mji->ma', T, (beta_c / 3.0) * (Wf[:, 0] - Wb[:, 0]) + cp_c * U1 - cm_c * U1i)
        F_raw[:, 1] = 1j * np.einsum('aij,mji->ma', T, (beta_c / 3.0) * (Wf[:, 1] - Wb[:, 1]) + c2_c * U2)
        return np.einsum('mnab,mnb->mna', K_b, F_raw) + divK_b, H_b, K_b

    def batch_obs(U_b):
        U1, U2 = U_b[:, 0], U_b[:, 1]
        U2i = inv_sl3(U2)
        return (np.trace(U1 @ U2 @ U1, axis1=-2, axis2=-1)
                + 0.5 * np.trace(U1 @ U1, axis1=-2, axis2=-1) * np.trace(U2i, axis1=-2, axis2=-1)
                + 0.3 * np.trace(U1 @ U2i @ U1 @ U2, axis1=-2, axis2=-1))

    U0 = np.stack([
        expm(1j * np.einsum('a,aij->ij', 0.25 * (rng.normal(size=8) + 0.5j * rng.normal(size=8)), T)),
        expm(1j * np.einsum('a,aij->ij', 0.25 * (rng.normal(size=8) + 0.5j * rng.normal(size=8)), T)),
    ], axis=0)

    # Fast vectorized L_K and L_K^2 on U0 (only ~0.5s via batched finite differences!)
    def batch_L_K_on_fn(fn, U_list, h=2e-4):
        """Evaluate (L_K fn)(U) for a batch of M configurations U_list (M, 2, 3, 3)."""
        M = U_list.shape[0]
        F_b, _, K_b = batch_H_F(U_list, need_F=True)
        # Build all shifted configs for D_i (32 per config) and D_a D_b on same link (2 * (8 + 28*4) = 240 per config)
        # Total = 273 * M configs -> fast in pure vectorized numpy!
        f_base = fn(U_list)
        out = np.zeros(M, dtype=np.complex128)
        exp_p = np.array([expm(1j * h * T[a]) for a in range(8)])
        exp_m = np.array([expm(-1j * h * T[a]) for a in range(8)])
        for X in range(2):
            # 1st derivatives & diagonal 2nd derivatives
            for a in range(8):
                Up = U_list.copy(); Up[:, X] = exp_p[a][None] @ U_list[:, X]
                Um = U_list.copy(); Um[:, X] = exp_m[a][None] @ U_list[:, X]
                fp, fm = fn(Up), fn(Um)
                out += F_b[:, X, a] * (fp - fm) / (2.0 * h)
                out += K_b[:, X, a, a] * (fp - 2.0 * f_base + fm) / (h ** 2)
            # Off-diagonal 2nd derivatives (symmetric in a,b, factor 2!)
            for a in range(8):
                for b in range(a + 1, 8):
                    Upp = U_list.copy(); Upp[:, X] = (exp_p[b] @ exp_p[a])[None] @ U_list[:, X]
                    Upm = U_list.copy(); Upm[:, X] = (exp_m[b] @ exp_p[a])[None] @ U_list[:, X]
                    Ump = U_list.copy(); Ump[:, X] = (exp_p[b] @ exp_m[a])[None] @ U_list[:, X]
                    Umm = U_list.copy(); Umm[:, X] = (exp_m[b] @ exp_m[a])[None] @ U_list[:, X]
                    d2 = (fn(Upp) - fn(Upm) - fn(Ump) + fn(Umm)) / (4.0 * h ** 2)
                    # Note: 2 * K[a,b] * sym(D_a D_b), where D_a D_b + D_b D_a = 2 D_a D_b - [D_a, D_b]
                    # Wait! exp(i t t^b) exp(i s t^a) gives D_a D_b! Symmetrizing by swapping (a,b) is exact:
                    Upp2 = U_list.copy(); Upp2[:, X] = (exp_p[a] @ exp_p[b])[None] @ U_list[:, X]
                    Upm2 = U_list.copy(); Upm2[:, X] = (exp_m[a] @ exp_p[b])[None] @ U_list[:, X]
                    Ump2 = U_list.copy(); Ump2[:, X] = (exp_p[a] @ exp_m[b])[None] @ U_list[:, X]
                    Umm2 = U_list.copy(); Umm2[:, X] = (exp_m[a] @ exp_m[b])[None] @ U_list[:, X]
                    d2b = (fn(Upp2) - fn(Upm2) - fn(Ump2) + fn(Umm2)) / (4.0 * h ** 2)
                    out += K_b[:, X, a, b] * (d2 + d2b)
        return out

    f0 = batch_obs(U0[None])[0]
    Lf0 = batch_L_K_on_fn(batch_obs, U0[None], h=1e-4)[0]
    L2f0 = batch_L_K_on_fn(lambda V: batch_L_K_on_fn(batch_obs, V, h=5e-4), U0[None], h=1e-3)[0]

    # Local curvature tensors & control variate derivatives at U0
    F0_b, H0_b, K0_b = batch_H_F(U0[None], need_F=True)
    F0, H0, K0 = F0_b[0], H0_b[0], K0_b[0]
    h_fd = 1e-6
    DK0 = np.zeros((2, 8, 8, 8), dtype=np.complex128)
    DH0 = np.zeros((2, 8, 8, 8), dtype=np.complex128)
    DF0 = np.zeros((2, 8, 8), dtype=np.complex128)
    for X in range(2):
        for m in range(8):
            Up = U0.copy(); Up[X] = expm(1j * h_fd * T[m]) @ U0[X]
            Um = U0.copy(); Um[X] = expm(-1j * h_fd * T[m]) @ U0[X]
            Fp, Hp, Kp = batch_H_F(Up[None], True)
            Fm, Hm, Km = batch_H_F(Um[None], True)
            DK0[X, m] = (Kp[0, X] - Km[0, X]) / (2 * h_fd)
            DH0[X, m] = (Hp[0, X] - Hm[0, X]) / (2 * h_fd)
            DF0[X, m] = (Fp[0, X] - Fm[0, X]) / (2 * h_fd)
    T_mil = np.einsum('xma,xmia->xi', H0, DH0)
    S_curv = np.zeros((2, 8, 8), dtype=np.complex128)
    F_curv = np.zeros((2, 8), dtype=np.complex128)
    H_T_inv = np.zeros((2, 8, 8), dtype=np.complex128)
    for X in range(2):
        K, F, DK, DF = K0[X], F0[X], DK0[X], DF0[X]
        A_a = np.einsum('ab,cd,bce->ade', K, K, F_ABC)
        Ct = (1.5 * np.einsum('ade,adg->ge', A_a, F_ABC) + 2.0 * np.einsum('ade,edg->ag', A_a, F_ABC)) / 6.0
        M2x = np.einsum('im,mjk,ijp->pk', K, DK, F_ABC)
        S_curv[X] = 0.5 * (Ct + Ct.T) + 0.5 * (M2x + M2x.T)
        F_curv[X] = (0.5 * np.einsum('ag,agc->c', Ct, F_ABC)
                     + (1.0 / 6.0) * np.einsum('i,kl,ikm,mlc->c', F, K, F_ABC, F_ABC)
                     + (1.0 / 6.0) * np.einsum('im,mjk,ijp,pkc->c', K, DK, F_ABC, F_ABC)
                     + 0.5 * np.einsum('jm,mi,jic->c', K, DF, F_ABC))
        H_T_inv[X] = np.linalg.inv(H0[X].T)

    # Zero-mean control variate derivatives Df0, D2f0_sym
    Df0 = np.zeros((2, 8), dtype=np.complex128)
    D2f0 = np.zeros((16, 16), dtype=np.complex128)
    h_c = 1e-4
    for i in range(16):
        lx, ax = i // 8, i % 8
        Up = U0.copy(); Up[lx] = expm(1j * h_c * T[ax]) @ U0[lx]
        Um = U0.copy(); Um[lx] = expm(-1j * h_c * T[ax]) @ U0[lx]
        Df0[lx, ax] = (batch_obs(Up[None])[0] - batch_obs(Um[None])[0]) / (2 * h_c)
    for i in range(16):
        lx, ax = i // 8, i % 8
        for j in range(i, 16):
            ly, ay = j // 8, j % 8
            def sh2(s, t):
                Up = U0.copy()
                if lx == ly:
                    Up[lx] = expm(1j * t * T[ay]) @ expm(1j * s * T[ax]) @ U0[lx]
                else:
                    Up[lx] = expm(1j * s * T[ax]) @ U0[lx]
                    Up[ly] = expm(1j * t * T[ay]) @ U0[ly]
                return batch_obs(Up[None])[0]
            val = (sh2(h_c, h_c) - sh2(h_c, -h_c) - sh2(-h_c, h_c) + sh2(-h_c, -h_c)) / (4 * h_c ** 2)
            D2f0[i, j] = D2f0[j, i] = val

    eps_list = [0.04, 0.02, 0.01]
    N_pairs = 4000
    orders = {}
    for scheme in ['EM', 'naive_RK2', 'GL_SRK2']:
        errs = []
        for eps in eps_list:
            rng_s = np.random.default_rng(777)
            zh = rng_s.normal(size=(N_pairs, 2, 8))
            uh = rng_s.normal(size=(N_pairs, 2, 8))
            vh = rng_s.normal(size=(N_pairs, 2, 8))
            wh = rng_s.normal(size=(N_pairs, 2, 8))
            z = np.concatenate([zh, -zh], axis=0)
            u = np.concatenate([uh, uh], axis=0)
            v = np.concatenate([vh, vh], axis=0)
            w = np.concatenate([wh, wh], axis=0)
            N = 2 * N_pairs
            sq = np.sqrt(2.0 * eps)
            Hz = np.einsum('nab,mnb->mna', H0, z)
            U0_b = np.broadcast_to(U0[None], (N, 2, 3, 3))
            if scheme == 'EM':
                Xi = eps * F0[None] + sq * Hz
            elif scheme == 'naive_RK2':
                sh = rng_s.choice([-1.0, 1.0], size=(N_pairs, 2, 8))
                s = np.concatenate([sh, sh], axis=0)
                Hs = np.einsum('nab,mnb->mna', H0, s)
                V = expm_sl3(1j * np.einsum('mna,aij->mnij', eps * F0[None] + sq * Hz, T)) @ U0_b
                Vp = expm_sl3(1j * np.einsum('mna,aij->mnij', eps * F0[None] + sq * Hs, T)) @ U0_b
                Vm = expm_sl3(1j * np.einsum('mna,aij->mnij', eps * F0[None] - sq * Hs, T)) @ U0_b
                Fv, _, _ = batch_H_F(V, True)
                Hp = batch_H_F(Vp, False); Hm = batch_H_F(Vm, False)
                Xi = (0.5 * eps * (F0[None] + Fv)
                      + 0.25 * sq * np.einsum('mnab,mnb->mna', Hp + Hm + 2 * H0[None], z)
                      + 0.25 * sq * np.einsum('mnab,mnb->mna', Hp - Hm, s * (z ** 2 - 1.0)))
            else:
                Hu = np.einsum('nab,mnb->mna', H0, u)
                Hv = np.einsum('nab,mnb->mna', H0, v)
                Hw = np.einsum('nab,mnb->mna', H0, w)
                V = expm_sl3(1j * np.einsum('mna,aij->mnij', eps * F0[None] + sq * Hz, T)) @ U0_b
                Fv, _, _ = batch_H_F(V, True)
                Vp_w = expm_sl3(1j * np.einsum('mna,aij->mnij', eps * F0[None] + sq * Hw, T)) @ U0_b
                Vm_w = expm_sl3(1j * np.einsum('mna,aij->mnij', eps * F0[None] - sq * Hw, T)) @ U0_b
                dH_LK = 0.5 * (batch_H_F(Vp_w, False) + batch_H_F(Vm_w, False)) - H0[None]
                delta = np.sqrt(eps)
                def dir_dH(Hq):
                    Up = expm_sl3(1j * np.einsum('mna,aij->mnij', delta * Hq, T)) @ U0_b
                    Um = expm_sl3(1j * np.einsum('mna,aij->mnij', -delta * Hq, T)) @ U0_b
                    return (batch_H_F(Up, False) - batch_H_F(Um, False)) / (2.0 * delta)
                Xi_mil = eps * (
                    np.einsum('mnab,mnb->mna', dir_dH(Hz), z) - T_mil[None]
                    + (1.0 / np.sqrt(2.0)) * (np.einsum('mnab,mnb->mna', dir_dH(Hu), v)
                                            - np.einsum('mnab,mnb->mna', dir_dH(Hv), u))
                )
                curv_mat = np.einsum('nab,nbc->nac', S_curv, H_T_inv)
                Xi = (0.5 * eps * (F0[None] + Fv) + sq * Hz
                      + 0.5 * sq * np.einsum('mnab,mnb->mna', dH_LK, z)
                      + Xi_mil + 0.5 * sq * eps * np.einsum('nab,mnb->mna', curv_mat, z)
                      + (eps ** 2) * F_curv[None])
            Un = expm_sl3(1j * np.einsum('mna,aij->mnij', Xi, T)) @ U0_b
            vals = batch_obs(Un)
            Xi1 = (sq * Hz).reshape(N, 16)
            cv = (np.einsum('mi,i->m', Xi1, Df0.reshape(16))
                  + 0.5 * np.einsum('mi,mj,ij->m', Xi1, Xi1, D2f0)
                  - eps * np.sum(K0[0] * D2f0[:8, :8] + K0[1] * D2f0[8:, 8:]))
            diff_p = 0.5 * ((vals - cv)[:N_pairs] + (vals - cv)[N_pairs:]) - (f0 + eps * Lf0 + 0.5 * eps ** 2 * L2f0)
            errs.append((eps, float(abs(np.mean(diff_p))), float(np.sqrt(np.var(diff_p.real) + np.var(diff_p.imag)) / np.sqrt(N_pairs))))
        g_ord = float(np.log(errs[1][1] / errs[2][1]) / np.log(errs[1][0] / errs[2][0]) - 1.0)
        orders[scheme] = g_ord
        print(f"  2.2 [{scheme:9s}] local errs: eps=0.04->{errs[0][1]:.3e}, 0.02->{errs[1][1]:.3e}, "
              f"0.01->{errs[2][1]:.3e} => global weak order = {g_ord:.2f}")
    assert orders['EM'] < 1.15 and orders['naive_RK2'] < 1.65 and orders['GL_SRK2'] > 1.85


# =============================================================================
# PART 3: Kernel-Zero Ergodicity Obstruction & MSS25 L^p Unwanted-SD Diagnostics
# =============================================================================

def exact_su3_1link(beta_g, cp=0.0, cm=0.0, p=2, ngrid=120):
    th = np.linspace(0, 2 * np.pi, ngrid, endpoint=False)
    t1, t2 = np.meshgrid(th, th, indexing='ij')
    t3 = -(t1 + t2)
    z1, z2, z3 = np.exp(1j * t1), np.exp(1j * t2), np.exp(1j * t3)
    haar = np.abs((z1 - z2) * (z2 - z3) * (z3 - z1)) ** 2
    haar /= np.sum(haar)
    trU = z1 + z2 + z3
    trUi = 1 / z1 + 1 / z2 + 1 / z3
    detp = (1 + cp * z1) * (1 + cp * z2) * (1 + cp * z3)
    detm = (1 + cm / z1) * (1 + cm / z2) * (1 + cm / z3)
    rho_raw = np.exp(beta_g * (trU + trUi)) * (detp * detm) ** p
    Z = np.sum(haar * rho_raw)
    rho = rho_raw / Z
    P = trU / 3.0
    C1 = float(np.sum(haar * np.abs(rho)))
    C2 = float(np.sqrt(np.sum(haar * np.abs(rho) ** 2)))
    P3_L2 = float(np.sqrt(np.sum(haar * np.abs(P ** 3) ** 2)))
    return {'P': complex(np.sum(haar * rho * P)), 'TrU': complex(np.sum(haar * rho * trU)),
            'C1': C1, 'C2': C2, 'MSS25_L2_P3': C2 * P3_L2}


def verify_part3():
    print("\n" + "=" * 78)
    print("[PART 3] Kernel-Zero Ergodicity Obstruction & MSS25 L^p Diagnostics (1-link SU(3))")
    print("=" * 78)

    # 3.1 Reproduce Scherzer et al. (1910.09427) beta=i exact value & MSS25 L^2 bound violation on wrong convergence
    ex_sch = exact_su3_1link(1.0j)
    print(f"  3.1 Exact 1-link SU(3) (beta=i, Scherzer et al. 1910.09427): <Tr U>={ex_sch['TrU']:.5f} (ref: -0.6649+0.7928i)")
    assert abs(ex_sch['TrU'] - (-0.66492 + 0.79277j)) < 2e-4

    # 3.2 Determinant-zero obstruction at cp=1.0, cm=0.01, beta_g=0.5, p=2:
    # detp kernel H = (det(I+U)/3.5) I_8 from anti-start traps inside det(I+U)<0 => |L_K P| ~ 0, N_U = 0, YET |L_I P| >> 0!
    ex_pole = exact_su3_1link(0.5, cp=1.0, cm=0.01, p=2)
    rng = np.random.default_rng(20263)
    nchains = 48
    U0 = np.diag([-1.0, -1.0, 1.0]).astype(np.complex128)
    U = reproject_su3(expm_sl3(1j * np.einsum('na,aij->nij', 0.2 * rng.normal(size=(nchains, 8)), T)) @ U0[None])
    dt, c_norm = 5e-4, 3.5
    P_s, LK_s, LI_s, nu_s = [], [], [], []
    for step in range(4000):
        Ui = inv_sl3(U)
        Fg = 1j * 0.5 * np.einsum('aij,nji->na', T, U - Ui)
        Ap = I3[None] + 1.0 * U; Am = I3[None] + 0.01 * Ui
        dp = det_3x3(Ap); dm = det_3x3(Am)
        D_dp = 1j * 1.0 * np.einsum('aij,nji->na', T, U @ adjugate_3x3(Ap))
        D_dm = -1j * 0.01 * np.einsum('aij,nji->na', T, adjugate_3x3(Am) @ Ui)
        F_raw = Fg + 2.0 * (D_dp / dp[:, None] + D_dm / dm[:, None])
        sc = 1.0 / c_norm
        h = sc * dp
        F_eff = (h ** 2)[:, None] * (Fg + 2.0 * D_dm / dm[:, None]) + 4.0 * (sc ** 2) * dp[:, None] * D_dp
        z = rng.normal(size=(nchains, 8))
        xi = dt * F_eff + np.sqrt(2.0 * dt) * h[:, None] * z
        U = expm_sl3(1j * np.einsum('na,aij->nij', xi, T)) @ U
        if step >= 1000 and step % 20 == 0:
            trU = np.trace(U, axis1=1, axis2=2) / 3.0
            dP = (1j / 3.0) * np.einsum('aij,nji->na', T, U)
            LI = -(4.0 / 3.0) * trU + np.sum(F_raw * dP, axis=1)
            LK = (h ** 2) * (-(4.0 / 3.0) * trU) + np.sum(F_eff * dP, axis=1)
            nu = np.real(np.trace((U @ U.conj().swapaxes(-2, -1) - I3[None]) ** 2, axis1=1, axis2=2))
            P_s.append(trU); LK_s.append(LK); LI_s.append(LI); nu_s.append(nu)
    P_mean = float(np.mean(P_s).real)
    LK_abs = float(abs(np.mean(LK_s)))
    LI_abs = float(abs(np.mean(LI_s)))
    nu_max = float(np.max(nu_s))
    print(f"  3.2 Determinant-zero obstruction (detp kernel, anti-start): "
          f"<P>={P_mean:+.4f} vs exact {ex_pole['P'].real:+.4f}; "
          f"N_U_max={nu_max:.2e}, |<L_K P>|={LK_abs:.4f} (spurious SD!), |<L_I P>|={LI_abs:.2f} (CAUGHT!)")
    assert abs(P_mean - ex_pole['P'].real) > 0.5 and LK_abs < 0.05 and LI_abs > 1.0 and LI_abs > 100.0 * LK_abs and nu_max < 1e-4

    # 3.3 MSS25 L^2 bound violation on Scherzer et al. beta_g = 1.0j with phase kernel phi = -0.20
    # (where |<L_K P>| shrinks ~10x relative to unkernelled, yet <P> is still wrong and MSS25 L^2 flags it!)
    U = reproject_su3(expm_sl3(1j * np.einsum('na,aij->nij', rng.normal(size=(48, 8)), T)))
    h0 = np.exp(-0.20j)
    P3_c, LK_c = [], []
    for step in range(6000):
        Ui = inv_sl3(U)
        Fg = 1j * (1.0j) * np.einsum('aij,nji->na', T, U - Ui)
        F_eff = (h0 ** 2) * Fg
        xi = 1e-3 * F_eff + np.sqrt(2e-3) * h0 * rng.normal(size=(48, 8))
        # Guard extreme single-step kick
        mx = np.max(np.abs(xi), axis=1)
        bad = mx > 2.5
        if np.any(bad):
            xi[bad] *= (2.5 / mx[bad, None])
        U = expm_sl3(1j * np.einsum('na,aij->nij', xi, T)) @ U
        if step >= 1500 and step % 20 == 0:
            trU = np.trace(U, axis1=1, axis2=2) / 3.0
            dP = (1j / 3.0) * np.einsum('aij,nji->na', T, U)
            P3_c.append(trU ** 3)
            LK_c.append((h0 ** 2) * (-(4.0 / 3.0) * trU) + np.sum(F_eff * dP, axis=1))
    p3_abs = float(abs(np.mean(P3_c)))
    print(f"  3.3 MSS25 L^2 bound (Scherzer beta=i, phi=-0.20): |<P^3>_CL|={p3_abs:.3f} > C^(2)||P^3||_2={ex_sch['MSS25_L2_P3']:.3f} [VIOLATION DETECTED!]")
    assert p3_abs > ex_sch['MSS25_L2_P3']


# =============================================================================
# PART 4: Matched-Control 4D SU(3) Lattice QCD Benchmarks (Staggered + HDQCD)
# =============================================================================

def build_staggered_tables(Nt, Ns):
    V = Nt * Ns ** 3
    idx_map = np.arange(V, dtype=np.int32).reshape(Nt, Ns, Ns, Ns)
    fwd = np.zeros((4, V), dtype=np.int32)
    eta = np.zeros((4, V), dtype=np.float64)
    for t in range(Nt):
        for x in range(Ns):
            for y in range(Ns):
                for z in range(Ns):
                    s = idx_map[t, x, y, z]
                    fwd[0, s] = idx_map[(t + 1) % Nt, x, y, z]
                    fwd[1, s] = idx_map[t, (x + 1) % Ns, y, z]
                    fwd[2, s] = idx_map[t, x, (y + 1) % Ns, z]
                    fwd[3, s] = idx_map[t, x, y, (z + 1) % Ns]
                    eta[0, s] = -1.0 if t == Nt - 1 else 1.0
                    eta[1, s] = (-1.0) ** t
                    eta[2, s] = (-1.0) ** (t + x)
                    eta[3, s] = (-1.0) ** (t + x + y)
    return V, fwd, eta


def staggered_force(U, beta, m_q, mu_q, tables):
    V, fwd, eta = tables
    Nt, Ns = U.shape[1], U.shape[2]
    Ui = inv_sl3(U)
    Wf, Wb = staples_fwd_bwd(U, Ui)
    Fg = 1j * (beta / 6.0) * np.einsum('aij,...ji->...a', T, Wf - Wb)

    M = np.zeros((V, V, 3, 3), dtype=np.complex128)
    s_arr = np.arange(V)
    M[s_arr, s_arr] = m_q * I3
    Uf = U.reshape(4, V, 3, 3); Uif = Ui.reshape(4, V, 3, 3)
    for mu in range(4):
        ep = np.exp(mu_q) if mu == 0 else 1.0
        em = np.exp(-mu_q) if mu == 0 else 1.0
        fs = fwd[mu]
        M[s_arr, fs] += (0.5 * ep) * eta[mu, :, None, None] * Uf[mu]
        M[fs, s_arr] -= (0.5 * em) * eta[mu, :, None, None] * Uif[mu]
    Mmat = M.transpose(0, 2, 1, 3).reshape(3 * V, 3 * V)
    Minv = np.linalg.inv(Mmat)
    sgn, lad = np.linalg.slogdet(Mmat)
    G = Minv.reshape(V, 3, V, 3).transpose(0, 2, 1, 3)
    Ff_f = np.zeros((4, V, 8), dtype=np.complex128)
    for mu in range(4):
        ep = np.exp(mu_q) if mu == 0 else 1.0
        em = np.exp(-mu_q) if mu == 0 else 1.0
        fs = fwd[mu]
        mat = ep * (Uf[mu] @ G[fs, s_arr]) + em * (G[s_arr, fs] @ Uif[mu])
        Ff_f[mu] = 0.5j * eta[mu, :, None] * np.einsum('aij,nji->na', T, mat)
    pbp = np.trace(Minv) / V
    f0 = fwd[0]
    nq = (0.5 / V) * np.sum(eta[0] * (np.exp(mu_q) * np.trace(G[f0, s_arr] @ Uf[0], axis1=-2, axis2=-1)
                                    + np.exp(-mu_q) * np.trace(G[s_arr, f0] @ Uif[0], axis1=-2, axis2=-1)))
    return Fg, Ff_f.reshape(4, Nt, Ns, Ns, Ns, 8), Wf, Wb, sgn, lad, pbp, nq


def hdqcd_force(U, beta, kappa, mu_q, Nf=1):
    Nt = U.shape[1]
    Ui = inv_sl3(U)
    Wf, Wb = staples_fwd_bwd(U, Ui)
    Fg = 1j * (beta / 6.0) * np.einsum('aij,...ji->...a', T, Wf - Wb)
    h = (2.0 * kappa) ** Nt
    cp, cm, p = h * np.exp(mu_q * Nt), h * np.exp(-mu_q * Nt), 2 * Nf
    P_all = polyakov_loops(U); Pi_all = inv_sl3(P_all)
    Ap = I3 + cp * P_all; Am = I3 + cm * Pi_all
    dp = det_3x3(Ap); dm = det_3x3(Am)
    D_dp = 1j * cp * np.einsum('aij,...ji->...a', T, P_all @ adjugate_3x3(Ap))
    D_dm = -1j * cm * np.einsum('aij,...ji->...a', T, adjugate_3x3(Am) @ Pi_all)
    Ff = np.zeros_like(Fg)
    Ff[0] = p * (D_dp / dp[..., None] + D_dm / dm[..., None])
    return Fg, Ff, Wf, Wb, P_all[0], Pi_all[0], dp[0], dm[0]


def _worker_4d_job(args):
    kind, label, cfg, dt, nsteps, burn, n_cool, start, seed = args
    rng = np.random.default_rng(seed)
    if kind == 'STAG':
        Nt, Ns, beta, m_q, mu_q = 2, 2, 4.8, 0.1, 0.45
        tables = build_staggered_tables(Nt, Ns)
    else:
        Nt, Ns, beta, kappa, mu_q, Nf = 4, 2, 5.4, 0.12, 1.35, 1
        h = (2.0 * kappa) ** Nt
        cp, cm, p = h * np.exp(mu_q * Nt), h * np.exp(-mu_q * Nt), 2 * Nf

    shape = (4, Nt, Ns, Ns, Ns, 3, 3)
    if start == 'cold':
        U = np.broadcast_to(I3, shape).copy()
    else:
        U = reproject_su3(expm_sl3(1j * np.einsum('...a,aij->...ij', rng.normal(size=(4, Nt, Ns, Ns, Ns, 8)), T)))

    ktype = cfg['type']
    V_lat = Nt * Ns ** 3
    inv36V = 1.0 / (36.0 * V_lat)

    def eval_step(U_cur):
        if kind == 'STAG':
            Fg, Ff, Wf, Wb, _, _, pbp, nq = staggered_force(U_cur, beta, m_q, mu_q, tables)
            obs_extra = (pbp, nq)
        else:
            Fg, Ff, Wf, Wb, P0, Pi0, dp0, dm0 = hdqcd_force(U_cur, beta, kappa, mu_q, Nf)
            obs_extra = (P0, Pi0, dp0, dm0)
        F_raw = Fg + Ff
        if ktype == 'none':
            Hd = np.ones((4, Nt, Ns, Ns, Ns), dtype=np.complex128)
            return F_raw, F_raw, None, Hd, Hd ** 2, Wf, Wb, obs_extra
        elif ktype == 'aniso':
            Hd = np.empty((4, Nt, Ns, Ns, Ns), dtype=np.complex128)
            Hd[0] = cfg['g0']; Hd[1:] = cfg['gs']
            Kd = Hd ** 2
            return F_raw, Kd[..., None] * F_raw, None, Hd, Kd, Wf, Wb, obs_extra
        else:  # aniso_d_exp
            sc = cfg['gB'] / 6.0
            Bc = 2.0 * np.einsum('aij,...ji->...a', T, Wf + Wb)
            DB = 2j * (np.einsum('cij,bjk,...ki->...bc', T, T, Wf) - np.einsum('bij,cjk,...ki->...bc', T, T, Wb))
            A = sc * np.einsum('abc,...c->...ab', D_ABC, Bc)
            DA = sc * np.einsum('pqc,...bc->...bpq', D_ABC, DB)
            Hm, Km, divK = expm_and_div_sym8(A, DA)
            ga = np.empty((4, Nt, Ns, Ns, Ns), dtype=np.complex128)
            ga[0] = cfg['g0']; ga[1:] = cfg['gs']
            Hm = ga[..., None, None] * Hm
            Km = (ga ** 2)[..., None, None] * Km
            divK = (ga ** 2)[..., None] * divK
            return F_raw, np.einsum('...ab,...b->...a', Km, F_raw) + divK, Hm, None, Km, Wf, Wb, obs_extra

    meas_every = max(1, (nsteps - burn) // 120)
    pl_s, o2_s, nq_s, nu_s, nk_s, li_s, lk_s = [], [], [], [], [], [], []
    for step in range(nsteps):
        F_raw1, F1, Hm1, Hd1, K1, Wf1, Wb1, ex1 = eval_step(U)
        z = rng.normal(size=(4, Nt, Ns, Ns, Ns, 8))
        noise_inc = (np.sqrt(2.0 * dt) * Hd1[..., None] * z) if Hm1 is None else (np.sqrt(2.0 * dt) * np.einsum('...ab,...b->...a', Hm1, z))
        U_pred = expm_sl3(1j * np.einsum('...a,aij->...ij', dt * F1 + noise_inc, T)) @ U
        _, F2, _, _, _, _, _, _ = eval_step(U_pred)
        U = expm_sl3(1j * np.einsum('...a,aij->...ij', 0.5 * dt * (F1 + F2) + noise_inc, T)) @ U
        if n_cool > 0:
            U = gauge_cooling(U, n_cool=n_cool, alpha_cool=0.05)
        if step >= burn and (step - burn) % meas_every == 0:
            pl1 = np.sum(np.trace(Wf1 + Wb1, axis1=-2, axis2=-1)) / (144.0 * V_lat)
            DP1 = (1j * inv36V) * np.einsum('aij,...ji->...a', T, Wf1 - Wb1)
            li1 = -(16.0 / 3.0) * pl1 + np.sum(F_raw1 * DP1)
            if Hm1 is None:
                d2k1 = -(4.0 / 3.0) * inv36V * np.sum(K1 * np.trace(Wf1 + Wb1, axis1=-2, axis2=-1))
            else:
                trK = np.trace(K1, axis1=-2, axis2=-1)
                kd = np.einsum('...ab,abc->...c', K1, D_ABC)
                trW = np.trace(Wf1 + Wb1, axis1=-2, axis2=-1)
                tr_tW = np.einsum('cij,...ji->...c', T, Wf1 + Wb1)
                d2k1 = -inv36V * np.sum((1.0 / 6.0) * trK * trW + 0.5 * np.sum(kd * tr_tW, axis=-1))
            lk1 = d2k1 + np.sum(F1 * DP1)
            if kind == 'STAG':
                o2, nq = ex1[0], ex1[1]
            else:
                P0, Pi0, dp0, dm0 = ex1
                o2 = np.mean(np.trace(P0, axis1=-2, axis2=-1)) / 3.0
                nq = p * np.mean(cp * np.trace(adjugate_3x3(I3 + cp * P0) @ P0, axis1=-2, axis2=-1) / dp0
                               - cm * np.trace(adjugate_3x3(I3 + cm * Pi0) @ Pi0, axis1=-2, axis2=-1) / dm0)
            nk = float(np.max(np.sum(np.abs(F1.real) + np.abs(F1.imag), axis=-1)))
            pl_s.append(float(pl1.real)); o2_s.append(float(o2.real)); nq_s.append(float(nq.real))
            nu_s.append(unitarity_norm(U)); nk_s.append(nk)
            li_s.append(float(li1.real)); lk_s.append(float(lk1.real))

    pl_a, o2_a, nq_a, nu_a, li_a, lk_a = map(np.array, (pl_s, o2_s, nq_s, nu_s, li_s, lk_s))
    n = len(pl_a)
    edges = [int(j * n // 6) for j in range(7)]
    nu_w6 = [float(np.mean(nu_a[edges[j]:edges[j + 1]])) for j in range(6)]
    se = lambda a: float(np.std(a, ddof=1) * np.sqrt(2.0 * autocorr_time(a) / n))
    return {
        'kind': kind, 'label': label, 'start': start, 'n': n,
        'P': float(pl_a.mean()), 'P_se': se(pl_a), 'tau_P': autocorr_time(pl_a),
        'O2': float(o2_a.mean()), 'O2_se': se(o2_a),
        'nq': float(nq_a.mean()), 'nq_se': se(nq_a),
        'NU_mean': float(nu_a.mean()), 'NU_w6': nu_w6,
        'NK_q99': float(np.quantile(nk_s, 0.99)), 'NK_max': float(np.max(nk_s)),
        'B1_K': float(lk_a.mean()), 'B1_K_se': se(lk_a),
        'B1_I': float(li_a.mean()), 'B1_I_se': se(li_a),
    }


def _worker_rw(args):
    kind, seed = args
    rng = np.random.default_rng(seed)
    if kind == 'STAG':
        Nt, Ns, beta, m_q, mu_q = 2, 2, 4.8, 0.1, 0.45
        tables = build_staggered_tables(Nt, Ns)
        V = tables[0]
        U = reproject_su3(expm_sl3(1j * np.einsum('...a,aij->...ij', rng.normal(size=(4, Nt, Ns, Ns, Ns, 8)), T)))
        ws, pls, o2s, nqs = [], [], [], []
        for sw in range(260):
            U_old = U.copy()
            pi = rng.normal(size=(4, Nt, Ns, Ns, Ns, 8))
            Fg, Ff, _, _, sgn0, lad0, pbp0, nq0 = staggered_force(U_old, beta, m_q, mu_q, tables)
            Sg0 = -6.0 * beta * V * plaquette_avg(U_old, U_old.conj().swapaxes(-2, -1)).real
            H0 = 0.5 * float(np.sum(pi ** 2)) + Sg0 - lad0
            Uc = U_old.copy(); Fc = (Fg + Ff).real
            pi = pi + 0.5 * 0.08 * Fc
            for md in range(10):
                Uc = reproject_su3(expm_sl3(1j * np.einsum('...a,aij->...ij', 0.08 * pi, T)) @ Uc)
                Fg, Ff, _, _, sgn1, lad1, pbp1, nq1 = staggered_force(Uc, beta, m_q, mu_q, tables)
                Fc = (Fg + Ff).real
                pi = pi + (0.5 if md == 9 else 1.0) * 0.08 * Fc
            Sg1 = -6.0 * beta * V * plaquette_avg(Uc, Uc.conj().swapaxes(-2, -1)).real
            if (0.5 * float(np.sum(pi ** 2)) + Sg1 - lad1 - H0) < 0 or rng.uniform() < np.exp(-(0.5 * float(np.sum(pi ** 2)) + Sg1 - lad1 - H0)):
                U, sgn0, pbp0, nq0 = Uc, sgn1, pbp1, nq1
            if sw >= 60:
                ws.append(sgn0); pls.append(plaquette_avg(U, U.conj().swapaxes(-2, -1))); o2s.append(pbp0); nqs.append(nq0)
    else:
        Nt, Ns, beta, kappa, mu_q, Nf = 4, 2, 5.4, 0.12, 1.35, 1
        h = (2.0 * kappa) ** Nt; cp, cm, p = h * np.exp(mu_q * Nt), h * np.exp(-mu_q * Nt), 2 * Nf
        U = np.broadcast_to(I3, (4, Nt, Ns, Ns, Ns, 3, 3)).copy()
        idx = np.indices((Nt, Ns, Ns, Ns)); parity = np.sum(idx, axis=0) % 2
        ws, pls, o2s, nqs = [], [], [], []
        for sw in range(900):
            for mu in (1, 2, 3):
                for par in (0, 1):
                    Ui = U.conj().swapaxes(-2, -1)
                    Sf = np.zeros_like(U[mu])
                    for nu in range(4):
                        if nu == mu: continue
                        Sf += np.roll(U[nu], -1, axis=mu) @ np.roll(Ui[mu], -1, axis=nu) @ Ui[nu]
                        Sf += np.roll(np.roll(Ui[nu], -1, axis=mu), 1, axis=nu) @ np.roll(Ui[mu], 1, axis=nu) @ np.roll(U[nu], 1, axis=nu)
                    m = (parity == par); nm = int(np.sum(m))
                    U_old = U[mu][m]
                    U_new = reproject_su3(expm_sl3(1j * np.einsum('na,aij->nij', rng.normal(scale=0.30, size=(nm, 8)), T)) @ U_old)
                    dSg = -(beta / 3.0) * np.real(np.trace((U_new - U_old) @ Sf[m], axis1=-2, axis2=-1))
                    acc = np.log(rng.uniform(size=nm)) < -dSg
                    U[mu][m] = np.where(acc[:, None, None], U_new, U_old)
            for t in range(Nt):
                Ui = U.conj().swapaxes(-2, -1); Sf = np.zeros_like(U[0, t])
                for nu in (1, 2, 3):
                    Sf += U[nu, (t + 1) % Nt] @ np.roll(Ui[0, t], -1, axis=nu - 1) @ Ui[nu, t]
                    Sf += np.roll(Ui[nu, (t + 1) % Nt], 1, axis=nu - 1) @ np.roll(Ui[0, t], 1, axis=nu - 1) @ np.roll(U[nu, t], 1, axis=nu - 1)
                Pr = np.broadcast_to(I3, U[0, t].shape).copy()
                for st in range(1, Nt): Pr = Pr @ U[0, (t + st) % Nt]
                U_old = U[0, t]; P_old = U_old @ Pr
                d_old = (det_3x3(I3 + cp * P_old) * det_3x3(I3 + cm * P_old.conj().swapaxes(-2, -1))) ** p
                U_new = reproject_su3(expm_sl3(1j * np.einsum('...a,aij->...ij', rng.normal(scale=0.30, size=(Ns, Ns, Ns, 8)), T)) @ U_old)
                P_new = U_new @ Pr
                d_new = (det_3x3(I3 + cp * P_new) * det_3x3(I3 + cm * P_new.conj().swapaxes(-2, -1))) ** p
                dS = -(beta / 3.0) * np.real(np.trace((U_new - U_old) @ Sf, axis1=-2, axis2=-1)) - (np.log(np.abs(d_new)) - np.log(np.abs(d_old)))
                acc = np.log(rng.uniform(size=(Ns, Ns, Ns))) < -dS
                U[0, t] = np.where(acc[..., None, None], U_new, U_old)
            if sw >= 200 and sw % 5 == 0:
                Ui = U.conj().swapaxes(-2, -1)
                P0 = polyakov_loops(U)[0]; Pi0 = P0.conj().swapaxes(-2, -1)
                dp0 = det_3x3(I3 + cp * P0); dm0 = det_3x3(I3 + cm * Pi0)
                ds = (dp0 * dm0) ** p
                ws.append(np.prod(ds / np.abs(ds)))
                pls.append(plaquette_avg(U, Ui))
                o2s.append(np.mean(np.trace(P0, axis1=-2, axis2=-1)) / 3.0)
                nqs.append(p * np.mean(cp * np.trace(adjugate_3x3(I3 + cp * P0) @ P0, axis1=-2, axis2=-1) / dp0
                                     - cm * np.trace(adjugate_3x3(I3 + cm * Pi0) @ Pi0, axis1=-2, axis2=-1) / dm0))
    return kind, np.array(ws), np.array(pls), np.array(o2s), np.array(nqs)


def verify_part4():
    print("\n" + "=" * 78)
    print("[PART 4] Matched-Control 4D SU(3) Lattice QCD Benchmarks (Staggered & Cold HDQCD)")
    print("=" * 78)

    # Self-contained verification (~30s in parallel) of matched-control hot+cold runs (dt=1e-3, n_cool=4, tau_0=4.0)
    jobs_4d = [
        # 4A: 2^4 Dynamical Nf=4 Staggered QCD (beta=4.8, m=0.1, mu=0.45), matched dt=1e-3, n_cool=4
        ('STAG', 'none',       {'type': 'none'}, 1e-3, 4000, 1200, 4, 'cold', 301),
        ('STAG', 'none',       {'type': 'none'}, 1e-3, 4000, 1200, 4, 'hot',  302),
        ('STAG', 'sp1.8',      {'type': 'aniso', 'g0': 1.0, 'gs': 1.8}, 1e-3, 4000, 1200, 4, 'cold', 303),
        ('STAG', 'sp1.8',      {'type': 'aniso', 'g0': 1.0, 'gs': 1.8}, 1e-3, 4000, 1200, 4, 'hot',  304),
        ('STAG', 'sp1.8_dexp', {'type': 'aniso_d_exp', 'g0': 1.0, 'gs': 1.8, 'gB': 0.03}, 1e-3, 1200, 400, 4, 'cold', 305),
        ('STAG', 'sp1.8_dexp', {'type': 'aniso_d_exp', 'g0': 1.0, 'gs': 1.8, 'gB': 0.03}, 1e-3, 1200, 400, 4, 'hot',  306),
        ('STAG', 'sp0.5_rev',  {'type': 'aniso', 'g0': 1.0, 'gs': 0.5}, 1e-3, 4000, 1200, 4, 'cold', 307),
        # 4B: 4x2^3 Cold HDQCD (beta=5.4 < beta_c, kappa=0.12, mu=1.35, Nf=1), matched dt=1e-3, n_cool=4
        ('HDQCD', 'none',       {'type': 'none'}, 1e-3, 4000, 1200, 4, 'cold', 401),
        ('HDQCD', 'none',       {'type': 'none'}, 1e-3, 4000, 1200, 4, 'hot',  402),
        ('HDQCD', 'sp1.8',      {'type': 'aniso', 'g0': 1.0, 'gs': 1.8}, 1e-3, 4000, 1200, 4, 'cold', 403),
        ('HDQCD', 'sp1.8',      {'type': 'aniso', 'g0': 1.0, 'gs': 1.8}, 1e-3, 4000, 1200, 4, 'hot',  404),
        ('HDQCD', 'sp1.8_dexp', {'type': 'aniso_d_exp', 'g0': 1.0, 'gs': 1.8, 'gB': 0.03}, 1e-3, 1000, 300, 4, 'cold', 405),
        ('HDQCD', 'sp1.8_dexp', {'type': 'aniso_d_exp', 'g0': 1.0, 'gs': 1.8, 'gB': 0.03}, 1e-3, 1000, 300, 4, 'hot',  406),
    ]
    rw_jobs = [('STAG', 51), ('STAG', 52), ('HDQCD', 61), ('HDQCD', 62)]

    n_workers = min(os.cpu_count() or 4, len(jobs_4d) + len(rw_jobs))
    rw_data = {'STAG': [], 'HDQCD': []}
    cl_res = []
    with ProcessPoolExecutor(max_workers=n_workers) as ex:
        f_rw = [ex.submit(_worker_rw, j) for j in rw_jobs]
        f_cl = [ex.submit(_worker_4d_job, j) for j in jobs_4d]
        for fut in f_rw:
            k, w, p, o2, nq = fut.result()
            rw_data[k].append((w, p, o2, nq))
        for fut in f_cl:
            cl_res.append(fut.result())

    # Combine RW streams and compute jackknife estimates + MSS25 C^{(1)} = 1 / |<e^{i theta}>_PQ|
    rw_ref = {}
    for k in ('STAG', 'HDQCD'):
        w = np.concatenate([x[0] for x in rw_data[k]])
        pl = np.concatenate([x[1] for x in rw_data[k]])
        o2 = np.concatenate([x[2] for x in rw_data[k]])
        nq = np.concatenate([x[3] for x in rw_data[k]])
        B = 10; n = (len(w) // B) * B; bs = n // B
        w, pl, o2, nq = w[:n], pl[:n], o2[:n], nq[:n]
        def jk(a):
            full = float(np.real(np.mean(w * a) / np.mean(w)))
            blks = np.array([np.real(np.mean(np.delete(w, slice(b*bs, (b+1)*bs)) * np.delete(a, slice(b*bs, (b+1)*bs)))
                                   / np.mean(np.delete(w, slice(b*bs, (b+1)*bs)))) for b in range(B)])
            return full, float(np.sqrt((B - 1) / B * np.sum((blks - np.mean(blks)) ** 2)))
        ph = abs(np.mean(w))
        rw_ref[k] = {'P': jk(pl), 'O2': jk(o2), 'nq': jk(nq), 'phase': float(ph), 'C1': float(1.0 / ph)}

    for k, o2name in [('STAG', 'pbp'), ('HDQCD', 'Poly')]:
        ref = rw_ref[k]
        print(f"\n  --- {k} Exact RW (<e^iθ>={ref['phase']:.4f}, MSS25 C^(1)={ref['C1']:.4f}): "
              f"P={ref['P'][0]:.5f}({ref['P'][1]:.5f}), {o2name}={ref['O2'][0]:.5f}({ref['O2'][1]:.5f}), "
              f"nq={ref['nq'][0]:.5f}({ref['nq'][1]:.5f}) ---")
        print(f"  {'Kernel':11s} {'St':4s} {'P (SE)':16s} {o2name+' (SE)':16s} {'nq (SE)':16s} {'NU w1->w6':17s} {'B1_K (SE)':15s} {'B1_I (SE)':15s} {'MSS25':6s}")
        for r in cl_res:
            if r['kind'] != k:
                continue
            # MSS25 L^1/L^inf check on P (sup_{SU(3)^{4V}} |P| = 1.0): |<P>_CL| <= C^{(1)} * 1.0
            # Sharper MSS25 check on f = P - 0.25 (since on SU(3), Re Tr(U)/3 in [-0.5, 1.0], |P - 0.25| <= 0.75!):
            mss_ok = (abs(r['P'] - 0.25) <= ref['C1'] * 0.75)
            print(f"  {r['label']:11s} {r['start']:4s} {r['P']:.4f}({r['P_se']:.4f})   "
                  f"{r['O2']:.4f}({r['O2_se']:.4f})   {r['nq']:.4f}({r['nq_se']:.4f})   "
                  f"{r['NU_w6'][0]:.4f}->{r['NU_w6'][-1]:.4f}  "
                  f"{r['B1_K']:+.4f}({r['B1_K_se']:.4f}) {r['B1_I']:+.4f}({r['B1_I_se']:.4f}) {'PASS' if mss_ok else 'FAIL'}")
            assert mss_ok

    # Quantitative verification checks on Part 4 runs:
    hd_none_cold = [r for r in cl_res if r['kind'] == 'HDQCD' and r['label'] == 'none' and r['start'] == 'cold'][0]
    hd_none_hot  = [r for r in cl_res if r['kind'] == 'HDQCD' and r['label'] == 'none' and r['start'] == 'hot'][0]
    hd_sp18_cold = [r for r in cl_res if r['kind'] == 'HDQCD' and r['label'] == 'sp1.8' and r['start'] == 'cold'][0]
    hd_sp18_hot  = [r for r in cl_res if r['kind'] == 'HDQCD' and r['label'] == 'sp1.8' and r['start'] == 'hot'][0]
    hd_dexp_hot  = [r for r in cl_res if r['kind'] == 'HDQCD' and r['label'] == 'sp1.8_dexp' and r['start'] == 'hot'][0]
    spread_none = abs(hd_none_cold['P'] - hd_none_hot['P'])
    spread_sp18 = abs(hd_sp18_cold['P'] - hd_sp18_hot['P'])
    print(f"\n  HDQCD cold-hot plaquette spread at tau_0=4.0: none={spread_none:.4f} vs sp1.8={spread_sp18:.4f}; "
          f"hot N_U(w6): none={hd_none_hot['NU_w6'][-1]:.5f}, sp1.8={hd_sp18_hot['NU_w6'][-1]:.5f}, sp1.8_dexp={hd_dexp_hot['NU_w6'][-1]:.5f}")
    assert spread_sp18 < 0.5 * spread_none and hd_sp18_hot['NU_w6'][-1] < 1.0 and hd_dexp_hot['NU_w6'][-1] < hd_none_hot['NU_w6'][-1]

    st_none_hot = [r for r in cl_res if r['kind'] == 'STAG' and r['label'] == 'none' and r['start'] == 'hot'][0]
    st_sp18 = [r for r in cl_res if r['kind'] == 'STAG' and r['label'] == 'sp1.8']
    st_sp18_hot = [r for r in st_sp18 if r['start'] == 'hot'][0]
    st_rev  = [r for r in cl_res if r['kind'] == 'STAG' and r['label'] == 'sp0.5_rev'][0]
    P_pool = 0.5 * (st_sp18[0]['P'] + st_sp18[1]['P'])
    P_se = 0.5 * np.sqrt(st_sp18[0]['P_se'] ** 2 + st_sp18[1]['P_se'] ** 2)
    z_st = abs(P_pool - rw_ref['STAG']['P'][0]) / np.sqrt(P_se ** 2 + rw_ref['STAG']['P'][1] ** 2)
    print(f"  STAG pooled sp1.8 P={P_pool:.5f}({P_se:.5f}) vs Exact RW {rw_ref['STAG']['P'][0]:.5f}({rw_ref['STAG']['P'][1]:.5f}) (|z|={z_st:.2f} sigma); "
          f"hot N_U(w6): none={st_none_hot['NU_w6'][-1]:.4f} vs sp1.8={st_sp18_hot['NU_w6'][-1]:.4f}; "
          f"reverse-aniso sp0.5_rev pbp={st_rev['O2']:.4f} vs Exact {rw_ref['STAG']['O2'][0]:.4f}")
    assert z_st < 3.0 and st_sp18_hot['NU_w6'][-1] < st_none_hot['NU_w6'][-1] and abs(st_rev['O2'] - rw_ref['STAG']['O2'][0]) > 0.05


def main():
    t0 = time.time()
    verify_part1()
    verify_part2()
    verify_part3()
    verify_part4()
    print("\n" + "=" * 78)
    print(f"ALL VERIFICATION CHECKS PASSED in {time.time() - t0:.1f}s!")
    print("=" * 78)


if __name__ == '__main__':
    main()
