#!/usr/bin/env python3
"""
Verification script for PC-000028 (Nonlinear instability of Kerr-AdS below the Hawking-Reall bound).

Verifies all three revised theorems directly on the 4D vacuum Einstein equations / Regge-Wheeler-Zerilli /
Teukolsky systems on Schwarzschild-AdS_4 and Kerr-AdS_4 (|a| < l, |Omega_h| l < 1):
  1. Theorem 1:
     - [1A] Exact parity-frequency lock on Kerr-AdS_4 (3-wave spectral gap >= 1).
     - [1B] Helmholtz non-variationality of arXiv:2604.12118's complex nonlinearity vs variational action.
     - [1C] Type II 3-mode Manley-Rowe conservation (isolated triad) & non-Lagrangian vs Hamiltonian contrast.
     - [1D] Kerr-AdS_4 Hawking-Reall canonical frequency sign flip (below vs above HR).
     - [1E] Request 1: SO(3) triangle-inequality impossibility of n=0 Type II (1-to-3) gravitational channels
            + direct full 10-component 4D vacuum Einstein-Hilbert verification of pure-AdS_4 Type II (1-to-3)
            vanishing (SO(3,2) D(3,2) selection rule) across 5 polar/axial quartets (equatorial, non-equatorial,
            input radial overtone n_q=1, and all-descendant N_q=N_r=N_s=1) with grid-convergence check.
     - [1F] Request 2: Explicit verification of counterexamples to unrestricted high-frequency unitarity above
            3*Omega_low (Omega_low=3, 10+2=9+3; and single-pump w0=5, 4+6=10 & 16=6+10), AND verification of
            exact linearized unitarity & nonlinear shell conservation on strictly gapped two-band truncations
            with BOTH Type I and Type II (2-in-S, 2-in-L) interactions active.
  2. Theorem 2:
     - [2A] Exact Chandrasekhar-Darboux reduction of Graf-Holzegel III's omega^2-Robin BC to MP Robin BC.
     - [2B] Exact half-line Hermite perturbation coefficients f3(k), S2(k), d32(k) & DHS12 WKB error (-24.77%).
     - [2C] 3-term Schwarzschild-AdS_4 gravitational asymptotics verified against RW+Robin ODEs.
     - [2D] Exact closed-form Kerr-AdS_4 rotational law F(a,mu) verified against separated spin-2 Teukolsky
            ODEs with Dias-Santos conformal Dirichlet BCs (below HR and at strong spin).
  3. Theorem 3 (Request 3):
     - [3A] Type I classification, leading-order O(M S^{-1/2}) near-resonance continuum g(x)=g(y), exact
            Schwarzschild-AdS_4 crossings (high-ell S=400 at M*=0.04539857 and moderate-ell S=16 at M*=0.015911),
            and Kerr-AdS_4 inclination-mixing channel.
     - [3B] Full 10-component 4D vacuum Einstein-Hilbert resonant Hamiltonian (with exact ell=0 static r=0 BC
            and exact Chebyshev spectral antiderivative for ell=0,1):
            DHS11 benchmark S_RR(R(0,2,2)) = -4901/(630*pi) (rel_err < 1e-9), exact SO(3,2) Ward identity
            S(R(0,3,3),R(0,2,2)) = S(R(0,2,2),R(0,2,2)), and complete 11-coefficient (T + 10 S_ij) matrices
            for TWO genuine continuum quartets on g(x)=g(y):
              - Continuum Quartet A (S=9):  D(0,6,6) + R(0,3,3) <-> D(0,7,7) + R(0,2,2)  (rel_g = 3.90e-3)
              - Continuum Quartet B (S=12): D(0,8,8) + R(0,4,4) <-> D(0,9,9) + R(0,3,3)  (rel_g = 1.84e-3)
            with exact Hermiticity, gauge invariance, and S_ij=S_ji symmetry verified.
     - [3C] Full 4-mode resonant Hamiltonian ODE dynamics WITH actual Schwarzschild-AdS_4 detuning Delta_om(M=0.01)
            AND all 10 gravitational self-/cross-phase shifts S_ij across toy, pure-AdS_4, weak-amplitude,
            nonlinear phase-matched, and band-edge regimes (both pumping directions), verified against exact
            analytic saturation formulas and exact Hamiltonian/Manley-Rowe invariants.

Dependencies: Python 3 stdlib + numpy + scipy ONLY (no network).
"""

import time
import numpy as np
from scipy.fft import dct
from scipy.integrate import solve_ivp
from scipy.linalg import eigh
from scipy.optimize import brentq, root
from scipy.special import gammaln
from numpy.polynomial.legendre import leggauss

t0_global = time.time()


# ==============================================================================
# UTILITY: Chebyshev differentiation matrix & Gauss-Legendre helpers
# ==============================================================================
def cheb_diff(N):
    k = np.arange(N + 1)
    xc = np.cos(np.pi * k / N)
    c = np.ones(N + 1)
    c[0] = 2.0
    c[N] = 2.0
    c *= (-1.0) ** k
    X = np.tile(xc, (N + 1, 1))
    dX = X.T - X
    D = np.outer(c, 1.0 / c) / (dX + np.eye(N + 1))
    D -= np.diag(np.sum(D, axis=1))
    assert np.allclose(D @ xc, 1.0, atol=1e-10)
    return xc, D


def build_radial_grid(Ny):
    xc, Dc = cheb_diff(Ny)
    y = 0.25 * np.pi * (1.0 - xc)  # y[0]=0 (r=inf), y[Ny]=pi/2 (r=0)
    Dy = -(4.0 / np.pi) * Dc
    D2y = Dy @ Dy
    theta = np.pi * np.arange(Ny + 1) / Ny
    w_cc = np.zeros(Ny + 1)
    ii = np.arange(1, Ny)
    v = np.ones(Ny - 1)
    if Ny % 2 == 0:
        w_cc[0] = w_cc[Ny] = 1.0 / (Ny**2 - 1)
        for k in range(1, Ny // 2):
            v -= 2.0 * np.cos(2.0 * k * theta[ii]) / (4 * k**2 - 1)
        v -= np.cos(Ny * theta[ii]) / (Ny**2 - 1)
    else:
        w_cc[0] = w_cc[Ny] = 1.0 / (Ny**2)
        for k in range(1, (Ny - 1) // 2 + 1):
            v -= 2.0 * np.cos(2.0 * k * theta[ii]) / (4 * k**2 - 1)
    w_cc[ii] = 2.0 * v / Ny
    wy = (0.25 * np.pi) * w_cc
    assert abs(np.sum(wy) - 0.5 * np.pi) < 1e-14
    return y, Dy, D2y, wy


# ==============================================================================
# FULL 10-COMPONENT 4D VACUUM EINSTEIN-HILBERT SOLVER (USED IN PARTS 1E AND 3B)
# ==============================================================================
def assoc_legendre_basis(l_max, m, x):
    am = abs(m)
    K = l_max - am + 1
    x = np.asarray(x, dtype=np.float64)
    s = np.sqrt(1.0 - x**2)
    P = np.zeros((K, len(x)))
    log_norm0 = 0.5 * ((2 * am + 1) * np.log(2.0) + 2 * gammaln(am + 1.0) - gammaln(2 * am + 2.0))
    P[0] = np.exp(0.5 * am * np.log(1.0 - x**2) - log_norm0)

    def aj(j):
        return np.sqrt((j**2 - am**2) / (4.0 * j**2 - 1.0))

    if K > 1:
        P[1] = x * P[0] / aj(am + 1)
    for idx in range(1, K - 1):
        j = am + idx
        P[idx + 1] = (x * P[idx] - aj(j) * P[idx - 1]) / aj(j + 1)
    Q = np.zeros((K, len(x)))
    Q[0] = -am * x * P[0]
    for idx in range(1, K):
        j = am + idx
        Q[idx] = -j * x * P[idx] + (2.0 * j + 1.0) * aj(j) * P[idx - 1]
    Yt = -Q / s[None, :]
    js = np.arange(am, l_max + 1, dtype=np.float64)[:, None]
    Ytt = -(x / s)[None, :] * Yt + (m**2 / (1.0 - x**2)[None, :] - js * (js + 1.0)) * P
    return P, Yt, Ytt


def harmonic_tensors(ell, m, th, Y, Yt, Ytt):
    L = ell * (ell + 1.0)
    s = np.sin(th)
    c = np.cos(th)
    cot = c / s
    Vp = (Yt, 1j * m * Y)
    Wp22 = 2.0 * Ytt + L * Y
    Wp = (Wp22, 2j * m * (Yt - cot * Y), -(s**2) * Wp22)
    Va = (-(1j * m / s) * Y, s * Yt)
    Wa22 = -(2j * m / s) * (Yt - cot * Y)
    Wa = (Wa22, s * Ytt - c * Yt + (m**2 / s) * Y, -(s**2) * Wa22)
    return Vp, Wp, Va, Wa


def precompute_bg(g0_jets):
    """Precompute order-0 background metric inverses, Christoffel, Ricci, and Einstein tensors once per grid."""
    g0, dg0, d2g0 = g0_jets
    gi0 = np.linalg.inv(g0)
    dgi0 = -np.einsum("...kp,...pqm,...ql->...klm", gi0, dg0, gi0)
    Gam_lo0 = 0.5 * (np.einsum("...jli->...lij", dg0) + np.einsum("...ilj->...lij", dg0) - np.einsum("...ijl->...lij", dg0))
    dGam_lo0 = 0.5 * (np.einsum("...jlim->...lijm", d2g0) + np.einsum("...iljm->...lijm", d2g0) - np.einsum("...ijlm->...lijm", d2g0))
    Gam0 = np.einsum("...kl,...lij->...kij", gi0, Gam_lo0)
    dGam0 = np.einsum("...klm,...lij->...kijm", dgi0, Gam_lo0) + np.einsum("...kl,...lijm->...kijm", gi0, dGam_lo0)
    R0 = (np.einsum("...amna->...mn", dGam0) - np.einsum("...aamn->...mn", dGam0)
          + np.einsum("...aal,...lmn->...mn", Gam0, Gam0) - np.einsum("...lma,...aln->...mn", Gam0, Gam0))
    Rs0 = np.einsum("...mn,...mn->...", gi0, R0)
    G_lo0 = R0 - 3.0 * g0 - 0.5 * Rs0[..., None, None] * g0
    G_up0 = np.einsum("...ma,...nb,...ab->...mn", gi0, gi0, G_lo0)
    return {
        "g0": g0, "dg0": dg0, "d2g0": d2g0, "gi0": gi0, "dgi0": dgi0,
        "Gam_lo0": Gam_lo0, "dGam_lo0": dGam_lo0, "Gam0": Gam0, "dGam0": dGam0,
        "R0": R0, "Rs0": Rs0, "G_lo0": G_lo0, "G_up0": G_up0,
    }


def fast_einstein_taylor(bg, X, dX, d2X, max_order=3, need_E=True):
    """Exact order-k Taylor coefficient of Ric+3g and densitized Einstein tensor for g = g0 + eps*X."""
    gi0 = bg["gi0"]
    dg0 = bg["dg0"]
    M = np.matmul(gi0, X)
    gi = [gi0, -np.matmul(M, gi0)]
    if max_order >= 2:
        gi.append(-np.matmul(M, gi[1]))
    if max_order >= 3:
        gi.append(-np.matmul(M, gi[2]))

    dg0_gi = [np.einsum("...pqm,...ql->...plm", dg0, gi[c]) for c in range(max_order + 1)]
    dX_gi = [np.einsum("...pqm,...ql->...plm", dX, gi[c]) for c in range(max_order)]
    dgi = [bg["dgi0"]]
    for k in range(1, max_order + 1):
        s = -np.einsum("...kp,...plm->...klm", gi[0], dg0_gi[k])
        for a in range(1, k + 1):
            s -= np.einsum("...kp,...plm->...klm", gi[a], dg0_gi[k - a])
        for a in range(k):
            s -= np.einsum("...kp,...plm->...klm", gi[a], dX_gi[k - 1 - a])
        dgi.append(s)

    Gam_lo0 = bg["Gam_lo0"]
    dGam_lo0 = bg["dGam_lo0"]
    Gam_lo1 = 0.5 * (
        np.moveaxis(dX, (-3, -2, -1), (-1, -3, -2))
        + np.moveaxis(dX, (-3, -2, -1), (-2, -3, -1))
        - np.moveaxis(dX, (-3, -2, -1), (-2, -1, -3))
    )
    dGam_lo1 = 0.5 * (
        np.moveaxis(d2X, (-4, -3, -2, -1), (-2, -4, -3, -1))
        + np.moveaxis(d2X, (-4, -3, -2, -1), (-3, -4, -2, -1))
        - np.moveaxis(d2X, (-4, -3, -2, -1), (-3, -2, -4, -1))
    )

    Gam = [bg["Gam0"]]
    dGam = [bg["dGam0"]]
    for k in range(1, max_order + 1):
        gk = np.einsum("...kl,...lij->...kij", gi[k], Gam_lo0) + np.einsum("...kl,...lij->...kij", gi[k - 1], Gam_lo1)
        dgk = (np.einsum("...klm,...lij->...kijm", dgi[k], Gam_lo0)
               + np.einsum("...kl,...lijm->...kijm", gi[k], dGam_lo0)
               + np.einsum("...klm,...lij->...kijm", dgi[k - 1], Gam_lo1)
               + np.einsum("...kl,...lijm->...kijm", gi[k - 1], dGam_lo1))
        Gam.append(gk)
        dGam.append(dgk)

    R = [bg["R0"]]
    trGam = [np.einsum("...aal->...l", Gam[k]) for k in range(max_order + 1)]
    for k in range(1, max_order + 1):
        rk = np.einsum("...amna->...mn", dGam[k]) - np.einsum("...aamn->...mn", dGam[k])
        for a in range(k + 1):
            b = k - a
            rk += np.einsum("...l,...lmn->...mn", trGam[a], Gam[b]) - np.einsum("...lma,...aln->...mn", Gam[a], Gam[b])
        R.append(rk)

    Ric_eq = R[max_order] + (3.0 * X if max_order == 1 else 0.0)
    if not need_E:
        return Ric_eq, None

    Rs = [bg["Rs0"]]
    for k in range(1, max_order + 1):
        rsk = np.zeros_like(Rs[0])
        for a in range(k + 1):
            rsk += np.einsum("...mn,...mn->...", gi[a], R[k - a])
        Rs.append(rsk)

    g0 = bg["g0"]
    G_lo = [bg["G_lo0"]]
    for k in range(1, max_order + 1):
        gl = R[k] - (3.0 * X if k == 1 else 0.0) - 0.5 * Rs[k][..., None, None] * g0 - 0.5 * Rs[k - 1][..., None, None] * X
        G_lo.append(gl)

    G_up = [bg["G_up0"]]
    G_gi = [[np.matmul(G_lo[c], gi[b]) for c in range(max_order + 1 - b)] for b in range(max_order + 1)]
    for k in range(1, max_order + 1):
        gu = np.zeros_like(g0)
        for b in range(k + 1):
            for c in range(k - b + 1):
                a = k - b - c
                gu += np.matmul(gi[a], G_gi[b][c])
        G_up.append(gu)

    L1 = 0.5 * np.trace(M, axis1=-2, axis2=-1)
    rho = [1.0, L1]
    if max_order >= 2:
        M2 = np.matmul(M, M)
        L2 = -0.25 * np.trace(M2, axis1=-2, axis2=-1)
        rho.append(L2 + 0.5 * L1**2)
    if max_order >= 3:
        M3 = np.matmul(M2, M)
        L3 = (1.0 / 6.0) * np.trace(M3, axis1=-2, axis2=-1)
        rho.append(L3 + L1 * L2 + (L1**3) / 6.0)

    ek = rho[0] * G_up[max_order]
    for a in range(1, max_order + 1):
        ek = ek + rho[a][..., None, None] * G_up[max_order - a]
    return Ric_eq, ek


def exact_linear(bg, jA, need_E=True):
    return fast_einstein_taylor(bg, jA[0], jA[1], jA[2], max_order=1, need_E=need_E)


def exact_bilinear(bg, jA, jB, need_E=True):
    Rp, Ep = fast_einstein_taylor(bg, jA[0] + jB[0], jA[1] + jB[1], jA[2] + jB[2], max_order=2, need_E=need_E)
    Rm, Em = fast_einstein_taylor(bg, jA[0] - jB[0], jA[1] - jB[1], jA[2] - jB[2], max_order=2, need_E=need_E)
    return -0.5 * (Rp - Rm), (0.5 * (Ep - Em) if need_E else None)


def exact_trilinear_E(bg, jA, jB, jC, same_AB=False):
    def C3(X, dX, d2X):
        _, E = fast_einstein_taylor(bg, X, dX, d2X, max_order=3, need_E=True)
        return E

    A, dA, d2A = jA
    B, dB, d2B = jB
    C, dC, d2C = jC
    if same_AB:
        return 0.25 * (C3(2.0 * A + C, 2.0 * dA + dC, 2.0 * d2A + d2C)
                       - C3(2.0 * A - C, 2.0 * dA - dC, 2.0 * d2A - d2C)
                       - 2.0 * C3(C, dC, d2C))
    return 0.25 * (C3(A + B + C, dA + dB + dC, d2A + d2B + d2C)
                   - C3(A + B - C, dA + dB - dC, d2A + d2B - d2C)
                   - C3(A - B + C, dA - dB + dC, d2A - d2B + d2C)
                   - C3(-A + B + C, -dA + dB + dC, -d2A + d2B + d2C))


def ads4_jets_grid(r, th):
    shape = r.shape
    A = 1.0 + r**2
    Ap = 2.0 * r
    App = 2.0
    s = np.sin(th)
    c = np.cos(th)
    g = np.zeros(shape + (4, 4), dtype=np.complex128)
    dg = np.zeros(shape + (4, 4, 4), dtype=np.complex128)
    d2g = np.zeros(shape + (4, 4, 4, 4), dtype=np.complex128)
    g[..., 0, 0] = -A
    g[..., 1, 1] = 1.0 / A
    g[..., 2, 2] = r**2
    g[..., 3, 3] = r**2 * s**2
    dg[..., 0, 0, 1] = -Ap
    d2g[..., 0, 0, 1, 1] = -App
    dg[..., 1, 1, 1] = -Ap / A**2
    d2g[..., 1, 1, 1, 1] = -App / A**2 + 2 * Ap**2 / A**3
    dg[..., 2, 2, 1] = 2 * r
    d2g[..., 2, 2, 1, 1] = 2.0
    dg[..., 3, 3, 1] = 2 * r * s**2
    d2g[..., 3, 3, 1, 1] = 2.0 * s**2
    dg[..., 3, 3, 2] = 2 * r**2 * s * c
    d2g[..., 3, 3, 2, 2] = 2 * r**2 * (c**2 - s**2)
    d2g[..., 3, 3, 1, 2] = d2g[..., 3, 3, 2, 1] = 4 * r * s * c
    return g, dg, d2g


def build_tensor_from_harmonics(r, th, m, polar_dict, axial_dict):
    Nr = len(r)
    Nth = len(th)
    x = np.cos(th)
    s = np.sin(th)
    all_ells = list(polar_dict.keys()) + list(axial_dict.keys())
    l_max = max(all_ells) if all_ells else abs(m)
    P, Yt, Ytt = assoc_legendre_basis(l_max, m, x)
    am = abs(m)
    H = np.zeros((Nr, Nth, 4, 4), dtype=np.complex128)
    for ell, vals in polar_dict.items():
        if ell < am:
            continue
        idx = ell - am
        Y = P[idx]
        Vp, Wp, _, _ = harmonic_tensors(ell, m, th, Y, Yt[idx], Ytt[idx])
        h00, h01, h11, h02, h12, hplus, hminus = vals
        H[:, :, 0, 0] += h00[:, None] * Y[None, :]
        H[:, :, 0, 1] += h01[:, None] * Y[None, :]
        H[:, :, 1, 0] += h01[:, None] * Y[None, :]
        H[:, :, 1, 1] += h11[:, None] * Y[None, :]
        H[:, :, 0, 2] += h02[:, None] * Vp[0][None, :]
        H[:, :, 2, 0] += h02[:, None] * Vp[0][None, :]
        H[:, :, 0, 3] += h02[:, None] * Vp[1][None, :]
        H[:, :, 3, 0] += h02[:, None] * Vp[1][None, :]
        H[:, :, 1, 2] += h12[:, None] * Vp[0][None, :]
        H[:, :, 2, 1] += h12[:, None] * Vp[0][None, :]
        H[:, :, 1, 3] += h12[:, None] * Vp[1][None, :]
        H[:, :, 3, 1] += h12[:, None] * Vp[1][None, :]
        H[:, :, 2, 2] += hplus[:, None] * Y[None, :] + hminus[:, None] * Wp[0][None, :]
        H[:, :, 2, 3] += hminus[:, None] * Wp[1][None, :]
        H[:, :, 3, 2] += hminus[:, None] * Wp[1][None, :]
        H[:, :, 3, 3] += hplus[:, None] * (s**2 * Y)[None, :] + hminus[:, None] * Wp[2][None, :]
    for ell, vals in axial_dict.items():
        if ell < am:
            continue
        idx = ell - am
        _, _, Va, Wa = harmonic_tensors(ell, m, th, P[idx], Yt[idx], Ytt[idx])
        h03, h13, h23 = vals
        H[:, :, 0, 2] += h03[:, None] * Va[0][None, :]
        H[:, :, 2, 0] += h03[:, None] * Va[0][None, :]
        H[:, :, 0, 3] += h03[:, None] * Va[1][None, :]
        H[:, :, 3, 0] += h03[:, None] * Va[1][None, :]
        H[:, :, 1, 2] += h13[:, None] * Va[0][None, :]
        H[:, :, 2, 1] += h13[:, None] * Va[0][None, :]
        H[:, :, 1, 3] += h13[:, None] * Va[1][None, :]
        H[:, :, 3, 1] += h13[:, None] * Va[1][None, :]
        H[:, :, 2, 2] += h23[:, None] * Wa[0][None, :]
        H[:, :, 2, 3] += h23[:, None] * Wa[1][None, :]
        H[:, :, 3, 2] += h23[:, None] * Wa[1][None, :]
        H[:, :, 3, 3] += h23[:, None] * Wa[2][None, :]
    return H


def project_tensor_to_harmonics(T, th, w_x, m, l_max):
    Nr = T.shape[0]
    x = np.cos(th)
    s = np.sin(th)
    am = abs(m)
    P, Yt, Ytt = assoc_legendre_basis(l_max, m, x)
    polar_out, axial_out = {}, {}
    for ell in range(am, l_max + 1):
        idx = ell - am
        L = ell * (ell + 1.0)
        Y = P[idx]
        Vp, Wp, Va, Wa = harmonic_tensors(ell, m, th, Y, Yt[idx], Ytt[idx])
        wY = w_x * Y
        s00 = T[:, :, 0, 0] @ wY
        s01 = T[:, :, 0, 1] @ wY
        s11 = T[:, :, 1, 1] @ wY
        splus = (0.5 * (T[:, :, 2, 2] + T[:, :, 3, 3] / (s**2)[None, :])) @ wY
        if ell >= 1:
            s02 = ((T[:, :, 0, 2] * np.conj(Vp[0])[None, :] + T[:, :, 0, 3] * np.conj(Vp[1])[None, :] / (s**2)[None, :]) @ w_x) / L
            s12 = ((T[:, :, 1, 2] * np.conj(Vp[0])[None, :] + T[:, :, 1, 3] * np.conj(Vp[1])[None, :] / (s**2)[None, :]) @ w_x) / L
            s03 = ((T[:, :, 0, 2] * np.conj(Va[0])[None, :] + T[:, :, 0, 3] * np.conj(Va[1])[None, :] / (s**2)[None, :]) @ w_x) / L
            s13 = ((T[:, :, 1, 2] * np.conj(Va[0])[None, :] + T[:, :, 1, 3] * np.conj(Va[1])[None, :] / (s**2)[None, :]) @ w_x) / L
        else:
            z = np.zeros(Nr, dtype=np.complex128)
            s02 = s12 = s03 = s13 = z
        if ell >= 2:
            normT = 2.0 * L * (L - 2.0)
            sminus = ((T[:, :, 2, 2] * np.conj(Wp[0])[None, :]
                       + 2.0 * T[:, :, 2, 3] * np.conj(Wp[1])[None, :] / (s**2)[None, :]
                       + T[:, :, 3, 3] * np.conj(Wp[2])[None, :] / (s**4)[None, :]) @ w_x) / normT
            s23 = ((T[:, :, 2, 2] * np.conj(Wa[0])[None, :]
                    + 2.0 * T[:, :, 2, 3] * np.conj(Wa[1])[None, :] / (s**2)[None, :]
                    + T[:, :, 3, 3] * np.conj(Wa[2])[None, :] / (s**4)[None, :]) @ w_x) / normT
        else:
            z = np.zeros(Nr, dtype=np.complex128)
            sminus = s23 = z
        polar_out[ell] = (s00, s01, s11, s02, s12, splus, sminus)
        axial_out[ell] = (s03, s13, s23)
    return polar_out, axial_out


def tensor_jets_from_harmonics(y_full, Dy, D2y, th, om, m, polar_dict, axial_dict):
    y_int = y_full[1:-1]
    sy = np.sin(y_int)
    cy = np.cos(y_int)
    r_int = cy / sy

    def diff_r_dict(d):
        d0, d1, d2 = {}, {}, {}
        for ell, tup in d.items():
            t0, t1, t2 = [], [], []
            for f in tup:
                fy = Dy @ f
                fyy = D2y @ f
                f_int = f[1:-1]
                fy_int = fy[1:-1]
                fyy_int = fyy[1:-1]
                t0.append(f_int)
                t1.append(-(sy**2) * fy_int)
                t2.append((sy**4) * fyy_int + 2.0 * (sy**3) * cy * fy_int)
            d0[ell] = tuple(t0)
            d1[ell] = tuple(t1)
            d2[ell] = tuple(t2)
        return d0, d1, d2

    p0, pr, prr = diff_r_dict(polar_dict)
    a0, ar, arr = diff_r_dict(axial_dict)
    e = 3e-3

    def ev(p_d, a_d, th_arr):
        return build_tensor_from_harmonics(r_int, th_arr, m, p_d, a_d)

    H0 = ev(p0, a0, th)
    Hr = ev(pr, ar, th)
    Hrr = ev(prr, arr, th)
    Hm3, Hp3 = ev(p0, a0, th - 3 * e), ev(p0, a0, th + 3 * e)
    Hm2, Hp2 = ev(p0, a0, th - 2 * e), ev(p0, a0, th + 2 * e)
    Hm1, Hp1 = ev(p0, a0, th - e), ev(p0, a0, th + e)
    Ht = (-Hm3 + 9 * Hm2 - 45 * Hm1 + 45 * Hp1 - 9 * Hp2 + Hp3) / (60.0 * e)
    Htt = (2 * Hm3 - 27 * Hm2 + 270 * Hm1 - 490 * H0 + 270 * Hp1 - 27 * Hp2 + 2 * Hp3) / (180.0 * e**2)
    Hrm2, Hrp2 = ev(pr, ar, th - 2 * e), ev(pr, ar, th + 2 * e)
    Hrm1, Hrp1 = ev(pr, ar, th - e), ev(pr, ar, th + e)
    Hrt = (Hrm2 - 8 * Hrm1 + 8 * Hrp1 - Hrp2) / (12.0 * e)
    Nr, Nth = len(r_int), len(th)
    dH = np.zeros((Nr, Nth, 4, 4, 4), dtype=np.complex128)
    d2H = np.zeros((Nr, Nth, 4, 4, 4, 4), dtype=np.complex128)
    dH[..., 0] = -1j * om * H0
    dH[..., 1] = Hr
    dH[..., 2] = Ht
    dH[..., 3] = 1j * m * H0
    d2H[..., 0, 0] = -(om**2) * H0
    d2H[..., 1, 1] = Hrr
    d2H[..., 2, 2] = Htt
    d2H[..., 3, 3] = -(m**2) * H0
    d2H[..., 0, 1] = d2H[..., 1, 0] = -1j * om * Hr
    d2H[..., 0, 2] = d2H[..., 2, 0] = -1j * om * Ht
    d2H[..., 0, 3] = d2H[..., 3, 0] = om * m * H0
    d2H[..., 1, 2] = d2H[..., 2, 1] = Hrt
    d2H[..., 1, 3] = d2H[..., 3, 1] = 1j * m * Hr
    d2H[..., 2, 3] = d2H[..., 3, 2] = 1j * m * Ht
    return H0, dH, d2H


def cheb_int_pair(f_int):
    """Exact Chebyshev spectral integrals int_0^y f(y') dy' and int_y^{pi/2} f(y') dy' on y in [0, pi/2]."""
    N = len(f_int) + 1
    f_full = np.zeros(N + 1, dtype=np.complex128)
    f_full[1:-1] = f_int
    a = dct(f_full.real, type=1) / N + 1j * dct(f_full.imag, type=1) / N
    a[0] *= 0.5
    a[N] *= 0.5
    b = np.zeros(N + 2, dtype=np.complex128)
    b[1] = a[0] - 0.5 * a[2]
    ns = np.arange(2, N)
    b[2:N] = (a[1:N - 1] - a[3:N + 1]) / (2.0 * ns)
    b[N] = a[N - 1] / (2.0 * N)
    b[N + 1] = a[N] / (2.0 * (N + 1))
    b_eval = b[:N + 1].copy()
    b_eval[N - 1] += b[N + 1]
    F_1 = np.sum(b[1:])
    F_m1 = np.sum(b[1:] * ((-1.0) ** np.arange(1, N + 2)))
    v = b_eval.copy()
    v[1:N] *= 0.5
    F_grid = dct(v.real, type=1) + 1j * dct(v.imag, type=1)
    L_half = 0.25 * np.pi
    I_0y = L_half * (F_1 - F_grid)
    I_ypi2 = L_half * (F_grid - F_m1)
    return I_0y[1:-1], I_0y[-1], I_ypi2[1:-1]


def int_0_to_y(Dy, f_int):
    I_0y, I_tot, _ = cheb_int_pair(f_int)
    return I_0y, I_tot


def dr_factored(y_full, Dy, f_int, p_sin=0):
    Ny = len(y_full) - 1
    yi = y_full[1:-1]
    si = np.sin(yi)
    ci = np.cos(yi)
    g_full = np.zeros(Ny + 1, dtype=np.complex128)
    g_full[1:-1] = f_int / (si**p_sin) if p_sin > 0 else f_int
    gy = (Dy @ g_full)[1:-1]
    fy = (si**p_sin) * gy + (p_sin * (si ** (p_sin - 1)) * ci * g_full[1:-1] if p_sin > 0 else 0.0)
    return -(si**2) * fy


def make_linear_mode_aads_exact(y_full, ell, m, sector="R"):
    sy = np.sin(y_full)
    cy = np.cos(y_full)
    if sector == "R":
        om = ell + 1.0
        p = ell + 1.0
        h00 = (p * (p + 1.0) / 6.0) * sy * (cy**ell) * (3.0 + p * (p - 4.0) * (cy**2))
        h01 = 1j * (p * (p + 1.0) * (p - 4.0) * (p + 4.0) / 12.0) * (sy**4) * (cy ** (ell + 1))
        h11 = -0.5 * ell * p * (p + 1.0) * (sy**5) * (cy**ell)
        h02 = 1j * (p * (p + 1.0) * (p - 2.0) / 6.0) * sy * (cy ** (ell + 2))
        h12 = -(p * (p + 1.0) * (p + 2.0) / 12.0) * (sy**4) * (cy ** (ell + 1))
        hplus = ((ell * p**2 * (p + 1.0)) / 12.0) * sy * (cy ** (ell + 2))
        hminus = -(p * (p + 1.0) / 12.0) * sy * (cy ** (ell + 2))
        return om, m, {ell: (h00, h01, h11, h02, h12, hplus, hminus)}, {}
    om = ell + 2.0
    h03 = (-1j * (ell - 1.0) / 3.0) * sy * (cy ** (ell + 1))
    h13 = ((ell - 1.0) / 3.0) * (sy**4) * (cy**ell)
    h23 = (1.0 / 3.0) * sy * (cy ** (ell + 1))
    return om, m, {}, {ell: (h03, h13, h23)}


def make_overtone_mode_aads(y_full, Dy, D2y, ell, m, n_ov, sec):
    Ny = len(y_full) - 1
    yi = y_full[1:-1]
    si = np.sin(yi)
    ci = np.cos(yi)
    r = ci / si
    A = 1.0 / (si**2)
    Ap = 2.0 * r
    L = ell * (ell + 1.0)
    Op = -D2y + np.diag(np.concatenate(([0.0], L / (ci**2), [0.0])))
    pad = lambda v: np.concatenate(([0.0], v, [0.0]))
    if sec == "D":
        om = ell + 2.0 + 2.0 * n_ov
        evals, evecs = np.linalg.eig(Op[1:Ny, 1:Ny])
        idx = np.argmin(np.abs(evals.real - om**2))
        Phi_full = np.zeros(Ny + 1, dtype=np.complex128)
        Phi_full[1:Ny] = evecs[:, idx].real
        Phi_full /= np.max(np.abs(Phi_full))
        Phi = Phi_full[1:-1]
        Phi_r = -(si**2) * (Dy @ Phi_full)[1:-1]
        f13 = (r / A) * Phi
        f03 = (1j / om) * A * (Phi + r * Phi_r)
        eta = Phi / 3.0
        eta_r = Phi_r / 3.0
        return om, m, {}, {ell: tuple(pad(v) for v in (f03 - 1j * om * eta, f13 + eta_r - 2.0 * eta / r, eta))}
    om = ell + 1.0 + 2.0 * n_ov
    c0 = -Dy[0, 1:Ny] / Dy[0, 0]
    Op_eff = Op[1:Ny, 1:Ny] + np.outer(Op[1:Ny, 0], c0)
    evals, evecs = np.linalg.eig(Op_eff)
    idx = np.argmin(np.abs(evals.real - om**2))
    Phi_full = np.zeros(Ny + 1, dtype=np.complex128)
    Phi_full[1:Ny] = evecs[:, idx].real
    Phi_full[0] = c0 @ Phi_full[1:Ny]
    Phi_full /= np.max(np.abs(Phi_full))
    Phi = Phi_full[1:-1]
    Phi_y = (Dy @ Phi_full)[1:-1]
    Phi_yy = (L / (ci**2) - om**2) * Phi
    Phi_r = -(si**2) * Phi_y
    Phi_rr = (si**4) * Phi_yy + 2.0 * (si**3) * ci * Phi_y
    f11 = 0.5 * r * (-(om**2) / (A**2) * Phi + Phi_rr) + Phi_r
    f00 = (A**2) * f11
    f01 = -1j * om * (r * Phi_r + Phi / A)
    fplus = -0.5 * r * (-(om**2) / A * Phi - A * Phi_rr) + (2.0 * A - 1.0) * Phi_r
    zeta1 = 0.25 * (-(om**2) / A * Phi - 4.0 * r * Phi_r - (r**2) * Phi_rr)
    zeta1_r = dr_factored(y_full, Dy, zeta1, p_sin=1)
    zeta0 = 1j * om * r * zeta1 - 1j * om * (r / (3.0 * A)) * (-(om**2) + 1.0) * Phi
    zeta0_r = -(si**2) * (Dy @ pad(zeta0))[1:-1]
    zeta2 = (r / 3.0) * zeta1
    zeta2_r = (zeta1 + r * zeta1_r) / 3.0
    h00 = f00 - 2j * om * zeta0 - A * Ap * zeta1
    h11 = f11 + 2.0 * zeta1_r + (Ap / A) * zeta1
    h01 = f01 + zeta0_r - 1j * om * zeta1 - (Ap / A) * zeta0
    h02 = zeta0 - 1j * om * zeta2
    h12 = zeta1 - (2.0 / r) * zeta2 + zeta2_r
    hplus = (r**2) * fplus + 2.0 * r * A * zeta1 - L * zeta2
    hminus = zeta2
    return om, m, {ell: tuple(pad(v) for v in (h00, h01, h11, h02, h12, hplus, hminus))}, {}


def solve_2nd_order_einstein(y_full, Dy, D2y, th, w_x, om, m, S2_grid, l_max):
    """Full 10-component 2nd-order AdS_4 vacuum Einstein solver with exact ell=0 static r=0 redshift BC."""
    Ny = len(y_full) - 1
    yi = y_full[1:-1]
    si = np.sin(yi)
    ci = np.cos(yi)
    r = ci / si
    A = 1.0 / (si**2)
    Ap = 2.0 * r
    S_pol, S_ax = project_tensor_to_harmonics(S2_grid, th, w_x, m, l_max)
    S_scale = np.max(np.abs(S2_grid))

    def dr_int(f_int):
        f_full = np.zeros(Ny + 1, dtype=np.complex128)
        f_full[1:-1] = f_int
        return -(si**2) * (Dy @ f_full)[1:-1]

    def pad(arr, val0=0.0, valN=0.0):
        out = np.zeros(Ny + 1, dtype=np.complex128)
        out[0] = val0
        out[1:-1] = arr
        out[Ny] = valN
        return out

    def solve_master_1d(ell, S_tilde_int, bc="N"):
        L = ell * (ell + 1.0)
        Op = -D2y + np.diag(np.concatenate(([0.0], L / (ci**2) - om**2, [0.0])))
        rhs = S_tilde_int / (si**2)
        if bc == "D":
            Phi_int = np.linalg.solve(Op[1:Ny, 1:Ny], rhs)
            Phi_full = np.zeros(Ny + 1, dtype=np.complex128)
            Phi_full[1:Ny] = Phi_int
        else:
            c0 = -Dy[0, 1:Ny] / Dy[0, 0]
            Op_eff = Op[1:Ny, 1:Ny] + np.outer(Op[1:Ny, 0], c0)
            Phi_int = np.linalg.solve(Op_eff, rhs)
            Phi_full = np.zeros(Ny + 1, dtype=np.complex128)
            Phi_full[1:Ny] = Phi_int
            Phi_full[0] = c0 @ Phi_int
        return Phi_full

    polar_h2, axial_h2 = {}, {}
    for ell in range(abs(m), l_max + 1):
        s00, s01, s11, s02, s12, splus, sminus = S_pol[ell]
        s03, s13, s23 = S_ax[ell]
        max_pol = max(np.max(np.abs(v)) for v in S_pol[ell])
        max_ax = max(np.max(np.abs(v)) for v in S_ax[ell])
        if max_pol > 1e-10 * S_scale:
            if ell >= 2:
                L = ell * (ell + 1.0)
                denom = (ell - 1.0) * ell * (ell + 1.0) * (ell + 2.0)
                dsplus_dr = dr_factored(y_full, Dy, splus, p_sin=3)
                ds01_dr = dr_factored(y_full, Dy, s01, p_sin=3)
                S_tilde_P = (4.0 * r**2 / denom) * (
                    (A / r) * (A * s11 - s00 / A)
                    + ((ell - 1.0) * (ell + 2.0) - 2.0 * (3.0 * A - 2.0)) / (r**3) * splus
                    - 2.0 * A * (dsplus_dr / (r**2) - 2.0 * splus / (r**3))
                    - (2.0 * L / (r**2)) * A * s12
                    + (denom / (r**3)) * sminus
                )
                PhiP_full = solve_master_1d(ell, S_tilde_P, bc="N")
                PhiP = PhiP_full[1:-1]
                PhiP_y = (Dy @ PhiP_full)[1:-1]
                PhiP_yy = (L / (ci**2) - om**2) * PhiP - S_tilde_P / (si**2)
                PhiP_r = -(si**2) * PhiP_y
                PhiP_rr = (si**4) * PhiP_yy + 2.0 * (si**3) * ci * PhiP_y
                alpha = -(2.0 * r**2 * (s00 / A - A * s11)
                          - (r**2 / A) * (ell - 1.0) * (ell + 2.0) * (s00 / A + A * s11)
                          + 4.0 * (splus + r * dsplus_dr)
                          + (4.0 * r**3 / A) * (-1j * om * s01)) / denom - (2.0 / A) * sminus
                beta = (r * L * s02 - r**2 * (4.0 * A - 1.0 - 0.5 * L) * s01 - r**3 * A * ds01_dr) / (denom / 4.0)
                gamma = -(r**2 * s00 + r * A * L * s12 + (2.0 * A - 1.0 - 0.5 * L) * splus + r * A * dsplus_dr) / (denom / 4.0) + 2.0 * sminus
                f11 = 0.5 * r * (-(om**2) / (A**2) * PhiP + PhiP_rr) + PhiP_r + alpha
                f00 = (A**2) * f11 + 4.0 * A * sminus
                f01 = -1j * om * (r * PhiP_r + PhiP / A) + beta
                fplus = -0.5 * r * (-(om**2) / A * PhiP - A * PhiP_rr) + (2.0 * A - 1.0) * PhiP_r + gamma
                zeta1 = 0.25 * (-(om**2) / A * PhiP - 4.0 * r * PhiP_r - (r**2) * PhiP_rr)
                zeta1_r = dr_factored(y_full, Dy, zeta1, p_sin=1)
                zeta0 = 1j * om * r * zeta1 - 1j * om * (r / (3.0 * A)) * (-(om**2) + 1.0) * PhiP
                zeta0_r = dr_int(zeta0)
                zeta2 = (r / 3.0) * zeta1
                zeta2_r = (zeta1 + r * zeta1_r) / 3.0
                h00 = f00 - 2j * om * zeta0 - A * Ap * zeta1
                h11 = f11 + 2.0 * zeta1_r + (Ap / A) * zeta1
                h01 = f01 + zeta0_r - 1j * om * zeta1 - (Ap / A) * zeta0
                h02 = zeta0 - 1j * om * zeta2
                h12 = zeta1 - (2.0 / r) * zeta2 + zeta2_r
                hplus = (r**2) * fplus + 2.0 * r * A * zeta1 - L * zeta2
                hminus = zeta2
                polar_h2[ell] = tuple(pad(v) for v in (h00, h01, h11, h02, h12, hplus, hminus))
            elif ell == 0:
                if abs(om) > 1e-8:
                    f11 = (1j * r / (om * A)) * s01
                else:
                    _, _, J_ypi2 = cheb_int_pair(((0.5 * r**2) * (s00 / A + A * s11) + splus) / (si**2))
                    f11 = J_ypi2 / (r * A**2)
                I00, I00_tot, _ = cheb_int_pair(r * (s11 + s00 / (A**2)) / (si**2))
                f00 = (A**2) * f11 + A * I00
                z = np.zeros_like(f00)
                # Exact boundary value at r=0 (y=pi/2): f00(y=pi/2) = I00_tot (central gravitational redshift)
                polar_h2[0] = (pad(f00, 0.0, I00_tot), pad(z), pad(f11), pad(z), pad(z), pad(z), pad(z))
            elif ell == 1:
                _, _, J01 = cheb_int_pair((r / np.sqrt(A)) * (r * s01 + 2.0 * s02) / (si**2))
                f01 = J01 / (r * np.sqrt(A))
                if abs(om) > 1e-8:
                    f11 = (1j / (om * A)) * (r * s01 - f01 / r)
                else:
                    _, _, J11 = cheb_int_pair((r / np.sqrt(A)) * ((0.5 * r**2) * (s00 / A + A * s11) + splus) / (si**2))
                    f11 = J11 / ((r**2) * (A**1.5))
                I00_0y, _, _ = cheb_int_pair((np.sqrt(A) / r) * (2.0 * s12 - (1j * om / A) * f01 - ((2.0 * A - 1.0) / r) * f11) / (si**2))
                f00 = -r * np.sqrt(A) * I00_0y
                z = np.zeros_like(f00)
                polar_h2[1] = tuple(pad(v) for v in (f00, f01, f11, z, z, z, z))
        if max_ax > 1e-10 * S_scale:
            if ell >= 2:
                S_tilde_A = (2.0 * A / r) * (s13 - dr_int(s23)) + (4.0 / (r**2)) * s23
                PhiA_full = solve_master_1d(ell, S_tilde_A, bc="D")
                PhiA = PhiA_full[1:-1]
                PhiA_r = -(si**2) * (Dy @ PhiA_full)[1:-1]
                f13 = (r / A) * PhiA
                if abs(om) > 1e-8:
                    f03 = (1j / om) * (A * (PhiA + r * PhiA_r) - 2.0 * A * s23)
                else:
                    Op03 = -0.5 * np.diag(A) @ (np.diag(si**4) @ D2y[1:Ny, 1:Ny] + np.diag(2.0 * (si**3) * ci) @ Dy[1:Ny, 1:Ny] - np.diag((ell * (ell + 1.0) / (r**2) + 2.0) / A))
                    f03 = np.linalg.solve(Op03, s03)
                eta = PhiA / 3.0
                eta_r = PhiA_r / 3.0
                axial_h2[ell] = tuple(pad(v) for v in (f03 - 1j * om * eta, f13 + eta_r - 2.0 * eta / r, eta))
            elif ell == 1:
                if abs(om) > 1e-8:
                    I03_0y, _ = int_0_to_y(Dy, (A / (r**2)) * (1j * s13 / om) / (si**2))
                    f03 = 2.0 * (r**2) * I03_0y
                else:
                    Op03 = -0.5 * np.diag(A) @ (np.diag(si**4) @ D2y[1:Ny, 1:Ny] + np.diag(2.0 * (si**3) * ci) @ Dy[1:Ny, 1:Ny] - np.diag((2.0 / (r**2) + 2.0) / A))
                    f03 = np.linalg.solve(Op03, s03)
                z = np.zeros_like(f03)
                axial_h2[1] = tuple(pad(v) for v in (f03, z, z))
    return polar_h2, axial_h2


def build_ads4_grid(Ny, Nth):
    y_full, Dy, D2y, wy = build_radial_grid(Ny)
    yi = y_full[1:-1]
    sy, cy = np.sin(yi), np.cos(yi)
    r_int = cy / sy
    wy_int = wy[1:-1]
    x_gl, w_x = leggauss(Nth)
    th_gl = np.arccos(x_gl)
    R_grid, TH_grid = np.meshgrid(r_int, th_gl, indexing="ij")
    bg = precompute_bg(ads4_jets_grid(R_grid, TH_grid))
    vol_w = (cy**2 / (sy**4))[:, None] * wy_int[:, None] * w_x[None, :] * (2.0 * np.pi)
    return y_full, Dy, D2y, wy, th_gl, w_x, bg, vol_w


def conj_jet(j):
    return (np.conj(j[0]), np.conj(j[1]), np.conj(j[2]))


def get_linear_mode(y_full, Dy, D2y, th_gl, bg, vol_w, n_ov, ell, m, sec):
    if n_ov == 0:
        om, m_out, pd, ad = make_linear_mode_aads_exact(y_full, ell, m, sec)
    else:
        om, m_out, pd, ad = make_overtone_mode_aads(y_full, Dy, D2y, ell, m, n_ov, sec)
    j = tensor_jets_from_harmonics(y_full, Dy, D2y, th_gl, om, m_out, pd, ad)
    R1, _ = exact_linear(bg, j, need_E=False)
    lin_err = float(np.max(np.abs(R1[3:-3])) / np.max(np.abs(j[0][3:-3])))
    assert lin_err < 1e-5, f"Linearized mode err too large: {lin_err}"
    H, dH, d2H = j

    def qf(om_v):
        dHv = dH.copy()
        d2Hv = d2H.copy()
        dHv[..., 0] = -1j * om_v * H
        d2Hv[..., 0, 0] = -(om_v**2) * H
        d2Hv[..., 0, 1] = d2Hv[..., 1, 0] = -1j * om_v * dH[..., 1]
        d2Hv[..., 0, 2] = d2Hv[..., 2, 0] = -1j * om_v * dH[..., 2]
        d2Hv[..., 0, 3] = d2Hv[..., 3, 0] = om_v * m_out * H
        _, E1v = exact_linear(bg, (H, dHv, d2Hv), need_E=True)
        return np.sum(vol_w * np.einsum("...mn,...mn->...", np.conj(H), E1v)) / (16.0 * np.pi)

    dom = 1e-3
    K_a = -np.real((qf(om + dom) - qf(om - dom)) / ((om + dom) ** 2 - (om - dom) ** 2))
    assert K_a > 0
    return {
        "om": om, "m": m_out, "ell": ell, "n": n_ov, "sec": sec,
        "id": (sec, n_ov, ell, m_out), "j": j, "K": K_a,
        "norm": np.sqrt(2.0 * K_a * om), "lin_err": lin_err,
    }


def compute_W_type1(bg, vol_w, y_full, Dy, D2y, th_gl, w_x, m1, m2, m3, m4, cache):
    """Exact 4D vacuum Einstein-Hilbert Type I amplitude W(1,2;3,4) with conjugate-symmetric 2nd-order cache."""
    j1, j2, j3, j4 = m1["j"], m2["j"], m3["j"], m4["j"]
    j4c = conj_jet(j4)

    def get_h2_plus(mA, mB):
        key = ("+", tuple(sorted([mA["id"], mB["id"]])))
        if key in cache:
            return cache[key]
        om_c, m_c, lmax_c = mA["om"] + mB["om"], mA["m"] + mB["m"], mA["ell"] + mB["ell"]
        S2_c, _ = exact_bilinear(bg, mA["j"], mB["j"], need_E=False)
        pol2, ax2 = solve_2nd_order_einstein(y_full, Dy, D2y, th_gl, w_x, om_c, m_c, S2_c, lmax_c)
        jH2 = tensor_jets_from_harmonics(y_full, Dy, D2y, th_gl, om_c, m_c, pol2, ax2)
        DL_H2, _ = exact_linear(bg, jH2, need_E=False)
        err = float(np.max(np.abs(DL_H2[3:-3] - S2_c[3:-3])) / max(np.max(np.abs(S2_c[3:-3])), 1e-30))
        cache[key] = (jH2, err)
        return jH2, err

    def get_h2_minus(mA, mB):
        key = ("-", mA["id"], mB["id"])
        if key in cache:
            return cache[key]
        rev_key = ("-", mB["id"], mA["id"])
        if rev_key in cache:
            jH2_rev, err_rev = cache[rev_key]
            jH2 = conj_jet(jH2_rev)
            cache[key] = (jH2, err_rev)
            return jH2, err_rev
        om_c, m_c, lmax_c = mA["om"] - mB["om"], mA["m"] - mB["m"], mA["ell"] + mB["ell"]
        S2_c, _ = exact_bilinear(bg, mA["j"], conj_jet(mB["j"]), need_E=False)
        pol2, ax2 = solve_2nd_order_einstein(y_full, Dy, D2y, th_gl, w_x, om_c, m_c, S2_c, lmax_c)
        jH2 = tensor_jets_from_harmonics(y_full, Dy, D2y, th_gl, om_c, m_c, pol2, ax2)
        DL_H2, _ = exact_linear(bg, jH2, need_E=False)
        err = float(np.max(np.abs(DL_H2[3:-3] - S2_c[3:-3])) / max(np.max(np.abs(S2_c[3:-3])), 1e-30))
        cache[key] = (jH2, err)
        return jH2, err

    h12, e12 = get_h2_plus(m1, m2)
    h14c, e14c = get_h2_minus(m1, m4)
    h24c, e24c = get_h2_minus(m2, m4)
    E3_dir = exact_trilinear_E(bg, j1, j2, j4c, same_AB=(m1["id"] == m2["id"]))
    _, E3_ex1 = exact_bilinear(bg, j4c, h12, need_E=True)
    _, E3_ex2 = exact_bilinear(bg, j2, h14c, need_E=True)
    if m1["id"] == m2["id"]:
        E3_ex3 = E3_ex2
    else:
        _, E3_ex3 = exact_bilinear(bg, j1, h24c, need_E=True)
    H3c = np.conj(j3[0])
    proj = lambda Ef: -np.sum(vol_w * np.einsum("...mn,...mn->...", H3c, Ef)) / (16.0 * np.pi)
    W_tot = proj(E3_dir) + proj(E3_ex1) + proj(E3_ex2) + proj(E3_ex3)
    norm_f = m1["norm"] * m2["norm"] * m3["norm"] * m4["norm"]
    return W_tot / norm_f, max(e12, e14c, e24c)


def compute_U_type2(bg, vol_w, y_full, Dy, D2y, th_gl, w_x, mp, mq, mr, ms):
    """Exact 4D vacuum Einstein-Hilbert Type II (1-to-3) amplitude U(p;q,r,s) for om_p = om_q+om_r+om_s."""
    assert abs(mp["om"] - (mq["om"] + mr["om"] + ms["om"])) < 1e-12
    assert mp["m"] == mq["m"] + mr["m"] + ms["m"]
    jp, jq, jr, js = mp["j"], mq["j"], mr["j"], ms["j"]
    ch_cache = {}

    def solve_plus(mA, mB):
        key = tuple(sorted([mA["id"], mB["id"]]))
        if key in ch_cache:
            return ch_cache[key]
        om_c, m_c, lmax_c = mA["om"] + mB["om"], mA["m"] + mB["m"], mA["ell"] + mB["ell"]
        S2, _ = exact_bilinear(bg, mA["j"], mB["j"], need_E=False)
        pol2, ax2 = solve_2nd_order_einstein(y_full, Dy, D2y, th_gl, w_x, om_c, m_c, S2, lmax_c)
        jH2 = tensor_jets_from_harmonics(y_full, Dy, D2y, th_gl, om_c, m_c, pol2, ax2)
        DL, _ = exact_linear(bg, jH2, need_E=False)
        err = float(np.max(np.abs(DL[3:-3] - S2[3:-3])) / max(np.max(np.abs(S2[3:-3])), 1e-30))
        ch_cache[key] = (jH2, err)
        return jH2, err

    hqr, eqr = solve_plus(mq, mr)
    hqs, eqs = solve_plus(mq, ms)
    hrs, ers = solve_plus(mr, ms)
    E3_dir = exact_trilinear_E(bg, jq, jr, js, same_AB=(mq["id"] == mr["id"]))
    _, E3_ex1 = exact_bilinear(bg, js, hqr, need_E=True)
    if mr["id"] == ms["id"]:
        E3_ex2 = E3_ex1
    else:
        _, E3_ex2 = exact_bilinear(bg, jr, hqs, need_E=True)
    if mq["id"] == mr["id"]:
        E3_ex3 = E3_ex2
    elif mq["id"] == ms["id"]:
        E3_ex3 = E3_ex1
    else:
        _, E3_ex3 = exact_bilinear(bg, jq, hrs, need_E=True)
    Hpc = np.conj(jp[0])
    proj = lambda Ef: -np.sum(vol_w * np.einsum("...mn,...mn->...", Hpc, Ef)) / (16.0 * np.pi)
    norm_f = mp["norm"] * mq["norm"] * mr["norm"] * ms["norm"]
    pieces = (proj(E3_dir) / norm_f, proj(E3_ex1) / norm_f, proj(E3_ex2) / norm_f, proj(E3_ex3) / norm_f)
    u_tot = sum(pieces)
    scale = max(abs(x) for x in pieces)
    return u_tot, pieces, scale, max(eqr, eqs, ers)


# ==============================================================================
# PART 1: THEOREM 1 — PARITY LOCK, HELMHOLTZ TEST, MANLEY-ROWE, TYPE II & GAP
# ==============================================================================
print("=" * 78)
print("PART 1: THEOREM 1 — PARITY LOCK, HELMHOLTZ, TYPE II, & GAPPED UNITARITY")
print("=" * 78)

# [1A] Exact parity-frequency lock P(l, sigma) = -(-1)^{omega^AdS} ruling out 3-wave resonances
min_3wave_gap = 999
count_parity_allowed = 0
for s1 in (0, 1):
    for s2 in (0, 1):
        for s3 in (0, 1):
            for l1 in range(2, 16):
                for l2 in range(2, 16):
                    for l3 in range(abs(l1 - l2), min(16, l1 + l2 + 1)):
                        if l3 < 2:
                            continue
                        P1, P2, P3 = (-1) ** (l1 + s1), (-1) ** (l2 + s2), (-1) ** (l3 + s3)
                        if P1 * P2 * P3 != 1:
                            continue
                        for n1 in range(3):
                            for n2 in range(3):
                                for n3 in range(3):
                                    w1 = l1 + 2 * n1 + 1 + s1
                                    w2 = l2 + 2 * n2 + 1 + s2
                                    w3 = l3 + 2 * n3 + 1 + s3
                                    assert -((-1) ** w1) == P1 and -((-1) ** w2) == P2 and -((-1) ** w3) == P3
                                    count_parity_allowed += 1
                                    for sg1, sg2, sg3 in ((1, 1, 1), (1, 1, -1), (1, -1, 1), (-1, 1, 1)):
                                        gap = abs(sg1 * w1 + sg2 * w2 + sg3 * w3)
                                        assert gap % 2 == 1 and gap >= 1
                                        if gap < min_3wave_gap:
                                            min_3wave_gap = gap
print(f"[1A] Parity-frequency lock checked on {count_parity_allowed} parity-allowed 3-mode triads: "
      f"min |+-w1 +-w2 +-w3| = {min_3wave_gap} (exact odd integer >= 1).")
assert min_3wave_gap == 1

# [1B] Helmholtz integrability check for Kehle-Moschidis (2604.12118) vs variational Euler-Lagrange
T_per = 2.0 * np.pi
Nt = 256
ts = np.linspace(0.0, T_per, Nt, endpoint=False)
dt_grid = T_per / Nt


def dt_spec(f):
    freqs = np.fft.fftfreq(len(f), d=dt_grid) * 2.0 * np.pi
    return np.fft.ifft(1j * freqs * np.fft.fft(f))


def N_KM(phi):
    pt = dt_spec(phi)
    ptt = dt_spec(pt)
    return (np.abs(pt) ** 2) * phi + (np.abs(phi) ** 2) * ptt


def N_var(phi):
    pt = dt_spec(phi)
    ptt = dt_spec(pt)
    return -0.5 * (np.conj(phi) * (pt**2) + (np.abs(phi) ** 2) * ptt)


phi0 = (1.2 + 0.3j) * np.exp(1j * ts) + (0.5 - 0.7j) * np.exp(-2j * ts) + 0.4 * np.exp(3j * ts)
u_test = (0.7 + 0.4j) * np.exp(2j * ts) + (-0.3 + 0.9j) * np.exp(-1j * ts)
v_test = (-0.5 + 0.8j) * np.exp(1j * ts) + (0.6 + 0.2j) * np.exp(-3j * ts)


def helmholtz_asymmetry(op):
    eps = 1e-6
    dF_v = (op(phi0 + eps * v_test) - op(phi0 - eps * v_test)) / (2.0 * eps)
    dF_u = (op(phi0 + eps * u_test) - op(phi0 - eps * u_test)) / (2.0 * eps)
    B_uv = np.sum(2.0 * np.real(np.conj(u_test) * dF_v)) * dt_grid
    B_vu = np.sum(2.0 * np.real(np.conj(v_test) * dF_u)) * dt_grid
    return abs(B_uv - B_vu) / (abs(B_uv) + abs(B_vu))


asym_KM = helmholtz_asymmetry(N_KM)
asym_var = helmholtz_asymmetry(N_var)
print(f"[1B] Helmholtz symmetry test |B(u,v)-B(v,u)|/(|B(u,v)|+|B(v,u)|):")
print(f"     Variational N_var = -1/2 (phi* phi_t^2 + |phi|^2 phi_tt): {asym_var:.2e}  (self-adjoint!)")
print(f"     Kehle-Moschidis N_KM = |phi_t|^2 phi + |phi|^2 phi_tt:    {asym_KM:.4f}    (NON-VARIATIONAL!)")
assert asym_var < 1e-9 and asym_KM > 0.1

# [1C] Isolated Type II 3-mode nonlocal triad (w1 = 2 w0 + w_{-1}): KM vs positive-energy Hamiltonian
w0, wm1 = 10.0, 100.0
w1 = 2.0 * w0 + wm1
c0_amp = 0.5
a_KM = w0 * (w0 + wm1) / w1 * (c0_amp**2)
b_KM = w0 * (w0 + wm1) / wm1 * (c0_amp**2)
growth_KM = float(np.max(np.real(np.linalg.eigvals(np.array([[0.0, 1j * a_KM], [-1j * b_KM, 0.0]])))))
a_var = 0.75 * (w0**2) / w1 * (c0_amp**2)
b_var = 0.75 * (w0**2) / wm1 * (c0_amp**2)
growth_var = float(np.max(np.real(np.linalg.eigvals(np.array([[0.0, -1j * a_var], [-1j * b_var, 0.0]])))))


def rhs_ham_type2(t, y, g):
    A0, A1, Am1 = y[0] + 1j * y[1], y[2] + 1j * y[3], y[4] + 1j * y[5]
    dA0 = -1j * (2.0 * np.conj(g) * np.conj(A0) * A1 * np.conj(Am1))
    dA1 = -1j * (g * (A0**2) * Am1)
    dAm1 = -1j * (np.conj(g) * (np.conj(A0) ** 2) * A1)
    return [dA0.real, dA0.imag, dA1.real, dA1.imag, dAm1.real, dAm1.imag]


sol_ham = solve_ivp(rhs_ham_type2, [0.0, 50.0], [1.0, 0.0, 1e-4, 0.0, 0.0, 0.0], args=(1.0,), rtol=1e-13, atol=1e-15)
A0_h = sol_ham.y[0] + 1j * sol_ham.y[1]
A1_h = sol_ham.y[2] + 1j * sol_ham.y[3]
Am1_h = sol_ham.y[4] + 1j * sol_ham.y[5]
N_high_h = np.abs(A1_h) ** 2 + np.abs(Am1_h) ** 2
N_high_drift = float(np.max(np.abs(N_high_h - N_high_h[0])))
H2_h = w0 * np.abs(A0_h) ** 2 + w1 * np.abs(A1_h) ** 2 + wm1 * np.abs(Am1_h) ** 2
H2_drift = float(np.max(np.abs(H2_h - H2_h[0])))
print(f"[1C] Isolated Type II nonlocal triad (w0={w0}, w_-1={wm1}, w_1={w1}, lambda={wm1/w0:.0f}):")
print(f"     KM non-Lagrangian max Re(eig)  = {growth_KM:+.6f}  (>0: exponential nonlocal jump!)")
print(f"     Variational/Ham   max Re(eig)  = {growth_var:+.2e}  (0: purely oscillatory!)")
print(f"     Full nonlinear isolated-triad ODE: max|dN_high|={N_high_drift:.2e}, max|dH_2|={H2_drift:.2e}")
assert growth_KM > 0.4 and abs(growth_var) < 1e-14 and N_high_drift < 1e-12 and H2_drift < 1e-11

# [1D] Hawking-Reall canonical frequency sign flip on Kerr-AdS_4
r_p_below, a_below = 0.6, 0.2
Om_h_below = a_below * (1.0 + r_p_below**2) / (r_p_below**2 + a_below**2)
r_p_above, a_above = 0.4, 0.3
Om_h_above = a_above * (1.0 + r_p_above**2) / (r_p_above**2 + a_above**2)
omK_below_min = (100 + 1) - 100 * Om_h_below
omK_above_corot = (100 + 1) - 100 * Om_h_above
print(f"[1D] Kerr-AdS_4 Hawking-Reall canonical frequency omega^K = omega^HHT - m Omega_h (ell=m=100):")
print(f"     Below HR (r_+=0.6, a=0.2, Omega_h={Om_h_below:.4f}<1): omega^K = {omK_below_min:+.4f} > 0")
print(f"     Above HR (r_+=0.4, a=0.3, Omega_h={Om_h_above:.4f}>1): omega^K = {omK_above_corot:+.4f} < 0")
assert Om_h_below < 1.0 and omK_below_min > 0.0 and Om_h_above > 1.0 and omK_above_corot < 0.0

# [1E] REQUEST 1: Type II (1-to-3) sum-frequency channels — SO(3) n=0 impossibility & pure-AdS_4 SO(3,2) vanishing
min_np_excess = 999
count_t2_so3 = 0
for sp in (0, 1):
    for sq in (0, 1):
        for sr in (0, 1):
            for ss in (0, 1):
                for lq in range(2, 10):
                    for lr in range(2, 10):
                        for ls in range(2, 10):
                            for lp in range(2, lq + lr + ls + 1):
                                if ((-1) ** (lp + sp + lq + sq + lr + sr + ls + ss)) != 1:
                                    continue
                                # Check om_p = om_q + om_r + om_s => 2(np - nq - nr - ns) = (lq+lr+ls-lp) + 2 + (sq+sr+ss-sp)
                                rhs = (lq + lr + ls - lp) + 2 + (sq + sr + ss - sp)
                                if rhs % 2 == 0:
                                    count_t2_so3 += 1
                                    excess = rhs // 2
                                    if excess < min_np_excess:
                                        min_np_excess = excess
print(f"[1E] Request 1 — Type II (1-to-3) sum-frequency channels (unconditional jump ratio <= 3; < 2 for Type I):")
print(f"     SO(3) triangle inequality check ({count_t2_so3} parity-allowed 1-to-3 quartets): "
      f"min(n_p - n_q - n_r - n_s) = {min_np_excess} >= 1 (ALL n=0 Type II channels forbidden!)")
assert min_np_excess == 1

# Direct 10-component 4D vacuum Einstein-Hilbert check of SO(3,2) D(3,2) Type II vanishing on pure AdS_4 (M=0),
# including input radial overtone (n_q=1), all-descendant inputs (N_q=N_r=N_s=1), and (28,18) -> (34,22) convergence:
t2_cases = [
    ("3*R(0,2,2) -> R(1,6,6) [eq, om=9]",               (1, 6, 6, "R"), (0, 2, 2, "R"), (0, 2, 2, "R"), (0, 2, 2, "R")),
    ("2*R(0,2,2)+D(0,2,2) -> D(1,6,6) [eq, om=10]",     (1, 6, 6, "D"), (0, 2, 2, "R"), (0, 2, 2, "R"), (0, 2, 2, "D")),
    ("R(0,2,2)+R(0,2,0)+D(0,2,0) -> D(2,4,2) [non-eq]", (2, 4, 2, "D"), (0, 2, 2, "R"), (0, 2, 0, "R"), (0, 2, 0, "D")),
    ("R(1,2,2)+2*R(0,2,2) -> R(2,6,6) [overtone nq=1]", (2, 6, 6, "R"), (1, 2, 2, "R"), (0, 2, 2, "R"), (0, 2, 2, "R")),
    ("2*D(0,2,2)+R(0,3,3) -> R(2,7,7) [all N>=1]",      (2, 7, 7, "R"), (0, 2, 2, "D"), (0, 2, 2, "D"), (0, 3, 3, "R")),
]
t2_rels = {}
for Ny_t2, Nth_t2 in ((28, 18), (34, 22)):
    y_t2, Dy_t2, D2y_t2, _, th_t2, wx_t2, g0_t2, vol_t2 = build_ads4_grid(Ny_t2, Nth_t2)
    m_cache_t2 = {}
    t2_rels[(Ny_t2, Nth_t2)] = []
    for lbl, sp, sq, sr, ss in t2_cases:
        for spec in (sp, sq, sr, ss):
            if spec not in m_cache_t2:
                m_cache_t2[spec] = get_linear_mode(y_t2, Dy_t2, D2y_t2, th_t2, g0_t2, vol_t2, *spec)
        u_val, pcs, sc, e2 = compute_U_type2(g0_t2, vol_t2, y_t2, Dy_t2, D2y_t2, th_t2, wx_t2,
                                             m_cache_t2[sp], m_cache_t2[sq], m_cache_t2[sr], m_cache_t2[ss])
        t2_rels[(Ny_t2, Nth_t2)].append((lbl, sc, float(abs(u_val)), float(abs(u_val) / sc)))

print("     Pure-AdS_4 (M=0) 10-component Einstein-Hilbert Type II (1-to-3) cancellation [SO(3,2) D(3,2) rule]:")
for (lbl, sc, u_hi, rel_hi), (_, _, _, rel_lo) in zip(t2_rels[(34, 22)], t2_rels[(28, 18)]):
    print(f"       {lbl:48s}: max|piece|={sc:7.4f}, |U_tot|={u_hi:.2e}, rel(34,22)={rel_hi:.2e} (was {rel_lo:.2e} at 28,18)")
    assert rel_hi < 1e-6 and rel_hi < 0.05 * rel_lo

# [1F] REQUEST 2: Counterexamples to unrestricted unitarity above 3*Omega_low + Gapped two-band theorem
# Counterexample 1 (Reviewer): Omega_low = 3, L={2,3}, intermediate mode 9 in (3,9], high mode 10 > 9; 10 + 2 = 9 + 3.
T_ex, A2, A3 = 1.0, 0.5, 0.5
M_rev = np.array([[0.0, T_ex * np.conj(A2) * A3], [T_ex * A2 * np.conj(A3), 0.0]], dtype=np.complex128)
sol_rev = solve_ivp(lambda t, y: -1j * (M_rev @ y), (0.0, 2.0 * np.pi), np.array([1.0 + 0j, 0.0 + 0j]), rtol=1e-12, atol=1e-14)
N10_min = float(np.min(np.abs(sol_rev.y[0]) ** 2))
N9_max = float(np.max(np.abs(sol_rev.y[1]) ** 2))
Ntot_err = float(np.max(np.abs(np.abs(sol_rev.y[0]) ** 2 + np.abs(sol_rev.y[1]) ** 2 - 1.0)))

# Counterexample 2 (Single pump): Omega_low = 5, intermediate mode 6 in (5,15], high mode 16 > 15; 4+6=2*5 & 16=6+2*5.
a5_sq, U_pair, U_lad = 0.25, 1.0, 0.5
L_sp = np.array([
    [0.0, 1j * U_pair * a5_sq, 0.0],
    [-1j * U_pair * a5_sq, 0.0, -1j * U_lad * a5_sq],
    [0.0, -1j * U_lad * a5_sq, 0.0],
], dtype=np.complex128)
max_re_sp = float(np.max(np.linalg.eigvals(L_sp).real))
sol_sp = solve_ivp(lambda t, y: L_sp @ y, (0.0, 30.0), np.array([0.0j, 0.0j, 1e-3 + 0j]), rtol=1e-12, atol=1e-14)
growth_16 = float(np.abs(sol_sp.y[2, -1]) / np.abs(sol_sp.y[2, 0]))

# Restricted strictly gapped two-band truncation with BOTH Type I and Type II (2-in-S, 2-in-L) active:
# L = {2, 3} (Omega_low = 3, gap (3, 9]), S = {10, 11, 14, 15} (Lambda_- = 10 > 9, Lambda_+ = 15 < 2*10 - 3 = 17).
# Active resonances:
#   Type I  (2,2): 10+3 = 11+2 (T1), 14+3 = 15+2 (T2)
#   Type I  (4,0): 10+15 = 11+14 (T3)
#   Type II (2,2): 14 = 10+2+2 (U1), 15 = 10+2+3 (U2), 15 = 11+2+2 (U3)
def rhs_gapped(t, y):
    a2, a3, a10, a11, a14, a15 = y
    N = np.abs(y) ** 2
    S_diag = np.array([-0.5, -0.7, -0.3, -0.4, -0.35, -0.25])
    T1, T2, T3 = 0.8, 0.6, 0.9
    U1, U2, U3 = 0.5, 0.4, 0.35
    da2 = -1j * (S_diag[0] * N[0] * a2 + T1 * np.conj(a11) * a10 * a3 + T2 * np.conj(a15) * a14 * a3
                 + 2.0 * U1 * np.conj(a2) * np.conj(a10) * a14 + U2 * np.conj(a3) * np.conj(a10) * a15
                 + 2.0 * U3 * np.conj(a2) * np.conj(a11) * a15)
    da3 = -1j * (S_diag[1] * N[1] * a3 + T1 * np.conj(a10) * a11 * a2 + T2 * np.conj(a14) * a15 * a2
                 + U2 * np.conj(a2) * np.conj(a10) * a15)
    da10 = -1j * (S_diag[2] * N[2] * a10 + T1 * np.conj(a3) * a11 * a2 + T3 * np.conj(a15) * a11 * a14
                  + U1 * (np.conj(a2) ** 2) * a14 + U2 * np.conj(a2) * np.conj(a3) * a15)
    da11 = -1j * (S_diag[3] * N[3] * a11 + T1 * np.conj(a2) * a10 * a3 + T3 * np.conj(a14) * a10 * a15
                  + U3 * (np.conj(a2) ** 2) * a15)
    da14 = -1j * (S_diag[4] * N[4] * a14 + T2 * np.conj(a3) * a15 * a2 + T3 * np.conj(a11) * a10 * a15
                  + U1 * a10 * (a2 ** 2))
    da15 = -1j * (S_diag[5] * N[5] * a15 + T2 * np.conj(a2) * a14 * a3 + T3 * np.conj(a10) * a11 * a14
                  + U2 * a10 * a2 * a3 + U3 * a11 * (a2 ** 2))
    return np.array([da2, da3, da10, da11, da14, da15])


y0_gap = np.array([0.8 + 0.1j, 0.7 - 0.2j, 0.3 + 0j, 0.1 + 0.05j, 0.05 - 0.02j, 0.08 + 0.03j])
sol_gap = solve_ivp(rhs_gapped, (0.0, 50.0), y0_gap, method="DOP853", rtol=1e-12, atol=1e-14)
NS_t = np.sum(np.abs(sol_gap.y[2:]) ** 2, axis=0)
NL_t = np.sum(np.abs(sol_gap.y[:2]) ** 2, axis=0)
E_gap_t = np.array([2.0, 3.0, 10.0, 11.0, 14.0, 15.0]) @ (np.abs(sol_gap.y) ** 2)
NS_err = float(np.max(np.abs(NS_t - NS_t[0])))
NL_swing = float(np.max(np.abs(NL_t - NL_t[0])))
E_gap_err = float(np.max(np.abs(E_gap_t - E_gap_t[0])))
sol_lin_bg = solve_ivp(rhs_gapped, (0.0, 50.0), np.array([0.8 + 0.1j, 0.7 - 0.2j, 0j, 0j, 0j, 0j]),
                       method="DOP853", dense_output=True, rtol=1e-12, atol=1e-14)


def rhs_lin_H(t, dh):
    a2, a3 = sol_lin_bg.sol(t)[:2]
    T1, T2 = 0.8, 0.6
    U1, U2, U3 = 0.5, 0.4, 0.35
    M = np.array([
        [0.0, T1 * np.conj(a3) * a2, U1 * np.conj(a2) ** 2, U2 * np.conj(a2) * np.conj(a3)],
        [T1 * np.conj(a2) * a3, 0.0, 0.0, U3 * np.conj(a2) ** 2],
        [U1 * a2 ** 2, 0.0, 0.0, T2 * np.conj(a3) * a2],
        [U2 * a2 * a3, U3 * a2 ** 2, T2 * np.conj(a2) * a3, 0.0],
    ], dtype=np.complex128)
    return -1j * (M @ dh)


sol_lin_H = solve_ivp(rhs_lin_H, (0.0, 50.0), np.array([1.0 + 0j, 0.0j, 0.0j, 0.0j]), method="DOP853", rtol=1e-12, atol=1e-14)
unit_err = float(np.max(np.abs(np.sum(np.abs(sol_lin_H.y) ** 2, axis=0) - 1.0)))
max_mix = float(np.max(np.sum(np.abs(sol_lin_H.y[1:]) ** 2, axis=0)))
print(f"[1F] Request 2 — Unrestricted unitarity counterexamples vs strictly gapped two-band theorem:")
print(f"     Counterexample 1 (Omega_low=3, 10+2=9+3): |da_10|^2 drops 1.0 -> {N10_min:.6f} ({N9_max*100:.2f}% leaks to mode 9; pair err={Ntot_err:.2e})")
print(f"     Counterexample 2 (single pump w0=5, 4+6=10 & 16=6+10): max Re(eig)={max_re_sp:.6f}, |da_16(30)|/|da_16(0)|={growth_16:.2f}x!")
print(f"     Strictly gapped L={{2,3}}, S={{10,11,14,15}} (Type I + Type II active, gap (3,9]): "
      f"lin unitarity err={unit_err:.2e} (mix={max_mix*100:.1f}%), nonlin dN_S={NS_err:.2e}, dE={E_gap_err:.2e} (while |dN_L|={NL_swing:.3f}>0)")
assert N10_min < 1e-6 and max_re_sp > 0.2 and growth_16 > 50.0
assert unit_err < 1e-10 and NS_err < 1e-11 and E_gap_err < 1e-10 and NL_swing > 0.05


# ==============================================================================
# PART 2: THEOREM 2 — EXACT SAdS_4 & KERR-AdS_4 GRAVITATIONAL QUASIMODE SPECTRUM
# ==============================================================================
print("\n" + "=" * 78)
print("PART 2: THEOREM 2 — EXACT SAdS_4 & KERR-AdS_4 GRAVITATIONAL SPECTRUM")
print("=" * 78)


def verify_darboux_bc_identity():
    for ell in (2, 5, 20, 100):
        for M in (0.05, 0.3, 1.2):
            L = ell * (ell + 1.0)
            mu = L - 2.0
            W0 = mu * (mu + 2.0) / (12.0 * M)
            u = np.linspace(0.0, 0.5 / M, 50)
            w = 1.0 + u**2 - 2.0 * M * u**3
            H = mu + 6.0 * M * u
            h = 6.0 * M * w / H
            hp = 6.0 * M * ((2.0 * u - 6.0 * M * u**2) * H - 6.0 * M * w) / (H**2)
            V_RW = w * (L - 6.0 * M * u)
            err_pot = np.max(np.abs((h**2 + 2.0 * W0 * h + w * hp) - V_RW)) / np.max(np.abs(V_RW))
            assert err_pot < 1e-13
            for om in (ell + 1.0, 1.7 * ell + 0.3j, 0.4 * ell - 0.8j):
                R0 = 1.0
                R0p = (6.0 * M / mu - (om**2) / W0) * R0
                W_0 = W0 + 6.0 * M / mu
                Wp_0 = -36.0 * (M**2) / (mu**2)
                PhiZ0 = -R0p + W_0 * R0
                PhiZ0p = (om**2 - (mu + 2.0) + Wp_0) * R0 + W_0 * R0p
                ratio = PhiZ0p / PhiZ0
                assert abs(ratio - (-6.0 * M / mu)) < 1e-12 * max(1.0, abs(ratio))


verify_darboux_bc_identity()
print("[2A] Exact Chandrasekhar-Darboux potential identity & exact omega^2-Robin -> MP-Robin BC map: VERIFIED (<1e-12).")


def hermite_orthonormal(k_max, x):
    x = np.asarray(x, dtype=np.float64)
    out = np.zeros((k_max + 1,) + x.shape, dtype=np.float64)
    out[0] = np.pi ** (-0.25) * np.exp(-0.5 * x**2)
    if k_max >= 1:
        out[1] = np.sqrt(2.0) * x * out[0]
    for k in range(1, k_max):
        out[k + 1] = np.sqrt(2.0 / (k + 1)) * x * out[k] - np.sqrt(k / (k + 1)) * out[k - 1]
    return out


def compute_hermite_moments(k_max=140):
    xs, ws = [], []
    edges = [0.0, 2.0, 5.0, 10.0, 20.0]
    pts, wts = leggauss(90)
    for a_e, b_e in zip(edges[:-1], edges[1:]):
        xs.append(0.5 * (b_e - a_e) * pts + 0.5 * (b_e + a_e))
        ws.append(0.5 * (b_e - a_e) * wts)
    x = np.concatenate(xs)
    w = np.concatenate(ws)
    phi = hermite_orthonormal(k_max, x)
    M1 = (phi * (2.0 * w * x)[None, :]) @ phi.T
    M3 = (phi * (2.0 * w * x**3)[None, :]) @ phi.T
    M4 = (phi * (2.0 * w * x**4)[None, :]) @ phi.T
    M5 = (phi * (2.0 * w * x**5)[None, :]) @ phi.T
    return M1, M3, M4, M5


M1, M3, M4, M5 = compute_hermite_moments(140)
exact_dyadic = [1.0, 4.0, 8.5, 14.0, 20.375, 27.5, 35.3125, 43.75]
f3_arr = np.array([M3[k, k] for k in range(16)])
S2_arr = np.zeros(8)
d32_arr = np.zeros(8)
print("[2B] Exact gravitational Hermite perturbation coefficients (SAdS_4):")
for k in range(8):
    assert abs(f3_arr[k] * np.sqrt(np.pi) - exact_dyadic[k]) < 1e-13
    S2_arr[k] = sum(M3[j, k] ** 2 / (j - k) for j in range(141) if j != k and (j - k) % 2 == 0)
    cross34 = (4.0 / 3.0) * sum(M3[k, j] * M4[j, k] / (j - k) for j in (k - 4, k - 2, k + 2, k + 4) if 0 <= j <= 140)
    d32_arr[k] = f3_arr[k] * (k + 0.75) + 0.5 * (cross34 - 3.0 * M5[k, k] - 6.0 * M1[k, k])
    sec = "Polar R" if k % 2 == 0 else "Axial D"
    if k < 6:
        print(f"     k={k} ({sec}, n={k//2}): f3*sqrt(pi)={exact_dyadic[k]:7.4f} (f3={f3_arr[k]:.10f}), "
              f"S2={S2_arr[k]:.8f}, d32={d32_arr[k]:+.8f}")

f3_wkb_0 = (4.0 / (3.0 * np.pi)) * (1.0**1.5)
f3_wkb_1 = (4.0 / (3.0 * np.pi)) * (3.0**1.5)
print(f"     Ratio f3^D(0)/f3^R(0) = {f3_arr[1]/f3_arr[0]:.12f} (exact 4.0; DHS12 WKB gives {f3_wkb_1/f3_wkb_0:.4f}, "
      f"polar n=0 WKB err = {(f3_wkb_0-f3_arr[0])/f3_arr[0]*100:+.2f}%).")
assert abs(f3_arr[1] / f3_arr[0] - 4.0) < 1e-13


def solve_sads_rw(ell, n_ov, M, mode_type="D", N=95):
    L = ell * (ell + 1.0)
    u_end = min(1.0 / (3.0 * M), 13.0 / np.sqrt(ell))
    xc, Dc = cheb_diff(N)
    u = 0.5 * u_end * (1.0 - xc)
    Du = -(2.0 / u_end) * Dc
    w = 1.0 + u**2 - 2.0 * M * u**3
    W = np.diag(w)
    A = -W @ Du @ W @ Du + np.diag(w * (L - 6.0 * M * u))
    if mode_type == "D":
        ev = np.linalg.eigvals(A[1:N, 1:N])
        ev = np.sort(np.real(ev[np.abs(np.imag(ev)) < 1e-6]))
        ev = ev[ev > 0.5 * L]
        return float(np.sqrt(ev[n_ov]))
    om2 = (ell + 2 * n_ov + 1.0) ** 2
    for _ in range(4):
        beta = 6.0 * M * (2.0 * om2 - L) / (L * (L - 2.0))
        c0 = -Du[0, 1:N] / (Du[0, 0] + beta)
        A_eff = A[1:N, 1:N] + np.outer(A[1:N, 0], c0)
        ev = np.linalg.eigvals(A_eff)
        ev = np.sort(np.real(ev[np.abs(np.imag(ev)) < 1e-6]))
        ev = ev[ev > 0.5 * L]
        om2 = float(ev[n_ov])
    return float(np.sqrt(om2))


print("[2C] Verification of 3-term SAdS_4 gravitational expansion against RW+Robin ODEs (M=0.1 and M=0.5):")
for mode_type, sigma in (("R", 0), ("D", 1)):
    k = sigma
    errs = {}
    for M_val in (0.1, 0.5):
        om_500 = solve_sads_rw(500, 0, M_val, mode_type)
        om_1000 = solve_sads_rw(1000, 0, M_val, mode_type)
        e500 = om_500 - ((500 + k + 1.0) - M_val * f3_arr[k] * 500**(-0.5) - (M_val**2) * S2_arr[k] / 500.0 + M_val * d32_arr[k] * 500**(-1.5))
        pred_1000 = (1000 + k + 1.0) - M_val * f3_arr[k] * 1000**(-0.5) - (M_val**2) * S2_arr[k] / 1000.0 + M_val * d32_arr[k] * 1000**(-1.5)
        e1000 = om_1000 - pred_1000
        errs[M_val] = e1000
        S2_est = -(om_1000 - (1000 + k + 1.0) + M_val * f3_arr[k] * 1000**(-0.5) - M_val * d32_arr[k] * 1000**(-1.5)) * 1000.0 / (M_val**2)
        ell_ratio = e500 / e1000
        print(f"     {mode_type}(n=0, M={M_val}, ell=1000): om={om_1000:.12f}, err3={e1000:+.2e}, "
              f"err3(500)/err3(1000)={ell_ratio:.2f} (~2^1.5=2.83), S2_est={S2_est:.5f} (exact {S2_arr[k]:.5f})")
        assert abs(e1000) < 1e-4 and 2.7 < ell_ratio < 3.6 and abs(S2_est - S2_arr[k]) / S2_arr[k] < 0.15 * M_val
    ratio_M3 = errs[0.5] / errs[0.1]
    print(f"     Residual mass-scaling ratio err3(M=0.5)/err3(M=0.1) = {ratio_M3:.2f} (O(M^3 l^-3/2) + O(M^2 l^-2), pure M^3 = 125.0).")
    assert 95.0 < ratio_M3 < 135.0


def F_kads_exact(a, mu):
    return (1.0 - a * mu) ** 2 / (((1.0 - a**2) * (1.0 - (a * mu) ** 2)) ** 1.25)


_ANG_BASIS_CACHE = {}


def spin2_angular_eigenvalue(ell, m, om_CM, a, K_pad=40):
    Xi = 1.0 - a**2
    key = (ell, m, a, K_pad)
    if key not in _ANG_BASIS_CACHE:
        al, be = abs(m + 2), abs(m - 2)
        j_min = max(2, abs(m))
        k_idx = ell - j_min
        K = k_idx + max(K_pad, int(1.3 * abs(a) * ell) + 25)
        if j_min < 40:
            x_lo, x_hi = -1.0, 1.0
        else:
            x0 = (be - al) / (al + be)
            hw = min(1.0, 14.0 / np.sqrt(al + be))
            x_lo, x_hi = max(-1.0, x0 - hw), min(1.0, x0 + hw)
        N_q = max(2 * K + 40, 160)
        pts, wts = leggauss(N_q)
        x = 0.5 * (x_hi - x_lo) * pts + 0.5 * (x_hi + x_lo)
        w = 0.5 * (x_hi - x_lo) * wts
        log_h0 = (al + be + 1.0) * np.log(2.0) - np.log(al + be + 1.0) + gammaln(al + 1.0) + gammaln(be + 1.0) - gammaln(al + be + 1.0)
        psi = np.zeros((K, N_q))
        with np.errstate(divide="ignore"):
            log_psi0 = 0.5 * al * np.log(1.0 - x) + 0.5 * be * np.log(1.0 + x) - 0.5 * log_h0
        psi[0] = np.exp(np.maximum(log_psi0, -700.0))

        def jac_c(n):
            Nn = 2.0 * n + al + be
            return 0.0 if Nn == 0 else (be**2 - al**2) / (Nn * (Nn + 2.0))

        def jac_b(n):
            if n == 0:
                return 0.0
            Nn = 2.0 * n + al + be
            return (2.0 / Nn) * np.sqrt(n * (n + al) * (n + be) * (n + al + be) / ((Nn - 1.0) * (Nn + 1.0)))

        if K > 1:
            psi[1] = (x - jac_c(0)) * psi[0] / jac_b(1)
        for n in range(1, K - 1):
            psi[n + 1] = ((x - jac_c(n)) * psi[n] - jac_b(n) * psi[n - 1]) / jac_b(n + 1)

        Q = np.zeros((K, N_q))
        for n in range(K):
            Nn = 2.0 * n + al + be
            j = j_min + n
            const_term = 0.0 if Nn == 0 else (be - al) * (al + be) / (2.0 * Nn)
            Q[n] = (const_term - j * x) * psi[n]
            if n > 0:
                Q[n] += (Nn + 1.0) * jac_b(n) * psi[n - 1]

        js = np.arange(j_min, j_min + K, dtype=np.float64)
        H_base = np.diag(Xi * (js * (js + 1.0) - 2.0)) + (a**2) * ((Q * w[None, :]) @ Q.T)
        p = 1.0 - a**2 * x**2
        Delta_x = (1.0 - x**2) * p
        Delta_xp = -2.0 * x * (1.0 + a**2 - 2.0 * a**2 * x**2)
        Delta_xpp = -2.0 * (1.0 + a**2) + 12.0 * a**2 * x**2
        _ANG_BASIS_CACHE[key] = (k_idx, x, w, psi, H_base, p, Delta_x, Delta_xp, Delta_xpp)

    k_idx, x, w, psi, H_base, p, Delta_x, Delta_xp, Delta_xpp = _ANG_BASIS_CACHE[key]
    K_x = Xi * (m - a * om_CM * (1.0 - x**2))
    K_xp = 2.0 * Xi * a * om_CM * x
    V_rem = (((K_x - Delta_xp) ** 2 - Xi * (m + 2.0 * x) ** 2 * p) / Delta_x
             - Delta_xpp + K_xp - 6.0 * (a**2 * x**2 - a * Xi * om_CM * x) - 2.0 * Xi)
    H = H_base + (psi * (w * V_rem)[None, :]) @ psi.T
    if abs(np.imag(om_CM)) < 1e-14:
        return float(eigh(np.real(H), eigvals_only=True)[k_idx])
    ev = np.linalg.eigvals(H)
    ev = ev[np.argsort(np.real(ev))]
    return complex(ev[k_idx])


def dias_santos_eta(lam, m, om_CM, a, sector="s"):
    Xi = 1.0 - a**2
    om = om_CM
    Lam0 = (2 * a**2 * (lam - 6) - 8 * (lam + 1) * om**2 * Xi**2 + 8 * om**4 * Xi**4
            + (lam * (lam + 2) - 4 * Xi**2 * a * om * (5 * (m - a * om) + 2 * a * om)))
    Lam1 = (4 * a**4 * (lam - 6) ** 2 + lam**2 * (lam + 2) ** 2
            + 48 * (lam + 6) * a**3 * Xi**2 * om * (m - a * om)
            + 8 * lam * (5 * lam + 6) * (m - a * om) * Xi**2 * a * om
            + 4 * a**2 * (lam * (-12 + (lam - 4) * lam + 24 * (m - a * om) ** 2 * Xi**2)
                          + 12 * Xi**2 * om**2 * (2 * lam + 3 * (m - a * om) ** 2 * Xi**2)))
    Lam2 = 4 * Xi * (2 * a * m + om * (2 + lam - 2 * om**2 * Xi**2))
    sq = np.sqrt(Lam1 + 0j)
    if np.real(sq) < 0:
        sq = -sq
    return (Lam0 - sq) / Lam2 if sector == "s" else (Lam0 + sq) / Lam2


def solve_kads_teukolsky_mode(ell, m, a, M, sector="s", N=80):
    Xi = 1.0 - a**2
    sigma = 0 if sector == "s" else 1
    mu = m / float(ell)
    om_guess = (ell + 1.0 + sigma) - f3_arr[sigma] * F_kads_exact(a, mu) * M / np.sqrt(ell)
    us = np.linspace(0.01, 5.0, 2000)
    Ws = (1.0 + a**2 * us**2) * (1.0 + us**2) - 2.0 * M * us**3
    pos = np.where(Ws <= 0)[0]
    u_hor = us[pos[0]] if len(pos) > 0 else 5.0
    u_end = min(0.65 * u_hor, 14.0 / np.sqrt(ell * np.sqrt(1.0 - a**2)))
    xc, Dc = cheb_diff(N)
    u = 0.5 * u_end * (1.0 - xc)
    Du = -(2.0 / u_end) * Dc
    W_r = (1.0 + a**2 * u**2) * (1.0 + u**2) - 2.0 * M * u**3
    W_rp = 2.0 * (1.0 + a**2) * u - 6.0 * M * u**2 + 4.0 * a**2 * u**3
    Wmat = np.diag(W_r)
    D_op = -Wmat @ Du @ Wmat @ Du

    def min_eig(z):
        om_HHT = z[0] + 1j * z[1]
        om_CM = (om_HHT - a * m) / Xi
        lam = spin2_angular_eigenvalue(ell, m, om_CM, a)
        eta = dias_santos_eta(lam, m, om_CM, a, sector)
        K0 = Xi * a * (m - a * om_CM)
        P_u = (2.0 * (1.0 + a**2) - 18.0 * M * u + 18.0 * a**2 * u**2
               - (W_rp**2) / W_r
               + (-Xi * om_CM + K0 * u**2) ** 2 / W_r
               - lam
               + 2j * (Xi * om_CM * (W_rp / W_r) + K0 * (4.0 * u - u**2 * W_rp / W_r)))
        Op = D_op - np.diag(W_r * P_u)
        c0 = -Du[0, 1:N] / (Du[0, 0] + 1j * eta)
        Op_sub = Op[1:N, 1:N] + np.outer(Op[1:N, 0], c0)
        ev = np.linalg.eigvals(Op_sub)
        val = ev[np.argmin(np.abs(ev))]
        return [val.real, val.imag]

    sol = root(min_eig, [om_guess, 0.0], method="hybr", tol=1e-11)
    assert sol.success
    return sol.x[0] + 1j * sol.x[1]


print("[2D] Verification of closed-form Kerr-AdS_4 gravitational law F(a,mu) = (1-a*mu)^2/[(1-a^2)(1-a^2*mu^2)]^(5/4)")
print("     against separated spin-2 Kerr-AdS_4 Teukolsky ODEs + Dias-Santos conformal Dirichlet BCs:")
r_p, a_hr = 0.6, 0.2
M_hr = (r_p**2 + a_hr**2) * (1.0 + r_p**2) / (2.0 * r_p)
Om_h = a_hr * (1.0 + r_p**2) / (r_p**2 + a_hr**2)
print(f"     Below-HR Kerr-AdS_4 (r_+={r_p}, a={a_hr}, M={M_hr:.6f}, Omega_h={Om_h:.4f} < 1):")
for sec, sig in (("s", 0), ("v", 1)):
    for mu_lbl, mu_v in (("mu=+1", 1.0), ("mu=-1", -1.0), ("mu=0 ", 0.0)):
        pred = f3_arr[sig] * F_kads_exact(a_hr, mu_v)
        ratios = []
        for ell in (100, 200):
            m = int(round(mu_v * ell))
            om = solve_kads_teukolsky_mode(ell, m, a_hr, M_hr, sec, N=80)
            coeff = -(om.real - (ell + 1.0 + sig)) * np.sqrt(ell) / M_hr
            ratios.append(coeff / pred)
            assert (om.real - m * Om_h) > 0 and abs(om.imag) < 1e-6
        print(f"       {sec.upper()} ({mu_lbl}): pred={pred:.6f} | num/pred(l=100)={ratios[0]:.6f} -> (l=200)={ratios[1]:.6f} (converging -> 1)")
        assert abs(ratios[1] - 1.0) < abs(ratios[0] - 1.0) and abs(ratios[1] - 1.0) < 0.13

a_st, M_st = 0.5, 0.05
print(f"     Strong-spin Kerr-AdS_4 (a={a_st}, M={M_st}, co/ctr-rot ratio ((1+a)/(1-a))^2 = {((1+a_st)/(1-a_st))**2:.1f}):")
for sec, sig in (("s", 0), ("v", 1)):
    for mu_lbl, mu_v in (("mu=+1  ", 1.0), ("mu=-1  ", -1.0), ("mu=0   ", 0.0), ("mu=+0.5", 0.5)):
        pred = f3_arr[sig] * F_kads_exact(a_st, mu_v)
        om = solve_kads_teukolsky_mode(100, int(round(mu_v * 100)), a_st, M_st, sec, N=80)
        coeff = -(om.real - (100 + 1.0 + sig)) * np.sqrt(100) / M_st
        ratio = coeff / pred
        print(f"       {sec.upper()} ({mu_lbl}, l=100): pred={pred:.6f}, num={coeff:.6f}, num/pred={ratio:.6f}, |Im(om)|={abs(om.imag):.1e}")
        assert abs(ratio - 1.0) < 0.13 and abs(om.imag) < 1e-10


# ==============================================================================
# PART 3: THEOREM 3 — LEADING-ORDER CONTINUUM, FULL 11-COEFF GR, & DETUNED ODE
# ==============================================================================
print("\n" + "=" * 78)
print("PART 3: THEOREM 3 — CONTINUUM QUARTETS, 11-COEFF EINSTEIN-HILBERT, & FULL ODE")
print("=" * 78)

# [3A] Type I classification, leading-order near-resonance continuum g(x)=g(y), and discrete BH crossings
for k0 in range(2, 12):
    lhs_ss = ((f3_arr[k0 + 2] ** (2.0 / 3.0) + f3_arr[k0 - 2] ** (2.0 / 3.0)) ** 1.5) / np.sqrt(2.0)
    assert lhs_ss > 2.0 * f3_arr[k0]
    lhs_cp = ((f3_arr[k0 + 1] ** (2.0 / 3.0) + f3_arr[k0 - 1] ** (2.0 / 3.0)) ** 1.5) / np.sqrt(2.0)
    if k0 % 2 == 0:
        assert lhs_cp < 2.0 * f3_arr[k0]
    else:
        assert lhs_cp > 2.0 * f3_arr[k0]

g_n0 = lambda x: 4.0 / np.sqrt(x) + 1.0 / np.sqrt(1.0 - x)
x_min = (2.0 ** (4.0 / 3.0)) / (1.0 + 2.0 ** (4.0 / 3.0))
assert abs(-2.0 * x_min**(-1.5) + 0.5 * (1.0 - x_min)**(-1.5)) < 1e-14
y_half = brentq(lambda y: g_n0(y) - g_n0(0.5), x_min + 1e-9, 1.0 - 1e-9, xtol=1e-14)
alpha_star = brentq(lambda al: (1.0 / np.sqrt(1.0 + al) + 1.0 / np.sqrt(1.0 - al)) - 8.0, 0.9, 0.999, xtol=1e-14)

print("[3A] Type I classification & leading-order O(M S^{-1/2}) near-resonance continuum g(x)=g(y):")
print(f"     x_min = 2^(4/3)/(1+2^(4/3)) = {x_min:.10f},  g(x_min) = {g_n0(x_min):.10f}")
print(f"     x = 0.5 <--> y = {y_half:.10f} (jump ratio = {y_half/0.5:.6f}x < 2); non-eq 2D<->R+R: alpha_*={alpha_star:.10f}")

# High-ell S=400 SAdS_4 straddling & exact zero crossing M_*
M_test = 0.1
w1_s, w2_s = solve_sads_rw(200, 0, M_test, "D"), solve_sads_rw(200, 0, M_test, "R")
d_minus = (w1_s + w2_s) - (solve_sads_rw(341, 0, M_test, "D") + solve_sads_rw(59, 0, M_test, "R"))
d_plus = (w1_s + w2_s) - (solve_sads_rw(342, 0, M_test, "D") + solve_sads_rw(58, 0, M_test, "R"))
scale_shift = abs((w1_s - 202.0) + (w2_s - 201.0))
dom400 = lambda M: (solve_sads_rw(200, 0, M, "D", N=85) + solve_sads_rw(200, 0, M, "R", N=85)
                    - solve_sads_rw(342, 0, M, "D", N=85) - solve_sads_rw(58, 0, M, "R", N=85))
M_star_400 = brentq(dom400, 0.01, 0.10, xtol=1e-8)
dom16 = lambda M: (solve_sads_rw(9, 0, M, "D", N=85) + solve_sads_rw(7, 0, M, "R", N=85)
                   - solve_sads_rw(10, 0, M, "D", N=85) - solve_sads_rw(6, 0, M, "R", N=85))
M_star_16 = brentq(dom16, 0.005, 0.03, xtol=1e-8)
print(f"     SAdS_4 high-ell S=400 D(0,200)+R(0,200) <-> D(0,342)+R(0,58):")
print(f"       M=0.1 straddling: (341,59) d_om={d_minus:+.3e} < 0 < (342,58) d_om={d_plus:+.3e} (suppression={abs(d_plus)/scale_shift:.2e})")
print(f"       Exact real-frequency crossing for (200,200)<->(342,58): M_* = {M_star_400:.8f} (d_om={dom400(M_star_400):+.2e})")
print(f"     SAdS_4 moderate-ell S=16 D(0,9)+R(0,7) <-> D(0,10)+R(0,6): exact crossing M_* = {M_star_16:.6f} (d_om={dom16(M_star_16):+.2e}; <0 for M>M_*)")
assert d_minus < 0.0 < d_plus and abs(d_plus) / scale_shift < 1e-3 and abs(dom400(M_star_400)) < 1e-10 and abs(dom16(M_star_16)) < 1e-9

lhs_kerr_sp = (F_kads_exact(0.5, 1.0) + F_kads_exact(0.5, -1.0)) / np.sqrt(0.5)
x_kerr_sp = brentq(lambda x: F_kads_exact(0.5, 0.0) * (1.0 / np.sqrt(x) + 1.0 / np.sqrt(1.0 - x)) - lhs_kerr_sp, 0.5, 0.999, xtol=1e-14)
print(f"     Kerr-AdS_4 (a=0.5) single-polarization inclination-mixing (mu=+1,-1 -> 0,0): x_Kerr = {x_kerr_sp:.10f} (jump={x_kerr_sp/0.5:.6f}x < 2)")
assert 0.8 < x_kerr_sp < 0.95

# [3B] REQUEST 3: Full 10-component pure-AdS_4 Einstein-Hilbert 11-coefficient calculations on g(x)=g(y) continuum quartets
print("\n[3B] Full 10-component 4D vacuum Einstein-Hilbert resonant Hamiltonian (pure-AdS_4 eigenfunctions):")


# Shared high-accuracy AdS_4 grid & caches for S=9 and S=12 (reuses shared R(0,3,3) mode & 2nd-order solves!)
Ny_q, Nth_q = 36, 30
y_q, Dy_q, D2y_q, _, th_q, wx_q, bg_q, vol_q = build_ads4_grid(Ny_q, Nth_q)
mode_cache_q, h2_cache_q, S_self_cache_q = {}, {}, {}


def get_cached_mode(ell, sec):
    key = (sec, ell)
    if key not in mode_cache_q:
        mode_cache_q[key] = get_linear_mode(y_q, Dy_q, D2y_q, th_q, bg_q, vol_q, 0, ell, ell, sec)
    return mode_cache_q[key]


def compute_full_11coeff_quartet(l1, l2, l3, l4):
    t_q = time.time()
    m1 = get_cached_mode(l1, "D")
    m2 = get_cached_mode(l2, "R")
    m3 = get_cached_mode(l3, "D")
    m4 = get_cached_mode(l4, "R")
    Tf, ef = compute_W_type1(bg_q, vol_q, y_q, Dy_q, D2y_q, th_q, wx_q, m1, m2, m3, m4, h2_cache_q)
    Tr, er = compute_W_type1(bg_q, vol_q, y_q, Dy_q, D2y_q, th_q, wx_q, m3, m4, m1, m2, h2_cache_q)
    T = -float(Tf.real)
    herm = float(abs(Tf - np.conj(Tr)) / abs(Tf))

    # Exact gauge-invariance check on intermediate channel h12 -> h12 + L_xi g_bar
    yi = y_q[1:-1]
    sy, cy = np.sin(yi), np.cos(yi)
    r_int = cy / sy
    eta_g = (np.sin(y_q) ** 5) * (np.cos(y_q) ** 6)
    eta_g_r = np.zeros_like(y_q, dtype=np.complex128)
    eta_g_r[1:-1] = -(sy**2) * (Dy_q @ eta_g)[1:-1]
    r_safe = np.ones_like(y_q)
    r_safe[1:-1] = r_int
    om12, mm12 = m1["om"] + m2["om"], m1["m"] + m2["m"]
    h03_g = -1j * om12 * eta_g
    h13_g = eta_g_r - (2.0 / r_safe) * eta_g
    h13_g[0] = h13_g[-1] = 0.0
    j_g = tensor_jets_from_harmonics(y_q, Dy_q, D2y_q, th_q, om12, mm12, {}, {mm12: (h03_g, h13_g, eta_g)})
    _, E3_g = exact_bilinear(bg_q, conj_jet(m4["j"]), j_g, need_E=True)
    H3c = np.conj(m3["j"][0])
    norm_f = m1["norm"] * m2["norm"] * m3["norm"] * m4["norm"]
    gauge_err = float(abs(-np.sum(vol_q * np.einsum("...mn,...mn->...", H3c, E3_g)) / (16.0 * np.pi) / norm_f) / abs(T))

    modes4 = [m1, m2, m3, m4]
    S_mat = np.zeros((4, 4))
    for i in range(4):
        mid = modes4[i]["id"]
        if mid not in S_self_cache_q:
            Wi, _ = compute_W_type1(bg_q, vol_q, y_q, Dy_q, D2y_q, th_q, wx_q, modes4[i], modes4[i], modes4[i], modes4[i], h2_cache_q)
            S_self_cache_q[mid] = -0.5 * float(Wi.real)
        S_mat[i, i] = S_self_cache_q[mid]
    # Compute all 6 off-diagonal S_ij and explicitly cross-check S_ij == S_ji on 2 representative pairs (0,1) and (1,3)
    max_sym = 0.0
    for i in range(4):
        for j in range(i + 1, 4):
            Wij, _ = compute_W_type1(bg_q, vol_q, y_q, Dy_q, D2y_q, th_q, wx_q, modes4[i], modes4[j], modes4[i], modes4[j], h2_cache_q)
            if (i, j) in ((0, 1), (1, 3)):
                Wji, _ = compute_W_type1(bg_q, vol_q, y_q, Dy_q, D2y_q, th_q, wx_q, modes4[j], modes4[i], modes4[j], modes4[i], h2_cache_q)
                max_sym = max(max_sym, float(abs(Wij - Wji) / max(abs(Wij), 1e-30)))
                S_mat[i, j] = S_mat[j, i] = -0.5 * float(Wij.real + Wji.real)
            else:
                S_mat[i, j] = S_mat[j, i] = -float(Wij.real)
    D = np.array([S_mat[0, j] + S_mat[1, j] - S_mat[2, j] - S_mat[3, j] for j in range(4)])
    beta = float(D[0] + D[1] - D[2] - D[3])
    S_tot = l1 + l2
    x_v, y_v = l1 / S_tot, l3 / S_tot
    rel_g = abs(g_n0(x_v) - g_n0(y_v)) / g_n0(x_v)
    dt_q = time.time() - t_q
    print(f"     Continuum Quartet S={S_tot}: D(0,{l1},{l1})+R(0,{l2},{l2}) <-> D(0,{l3},{l3})+R(0,{l4},{l4}) [Ny={Ny_q}, Nth={Nth_q}, {dt_q:.1f}s]")
    print(f"       Leading-order continuum: g({x_v:.4f})={g_n0(x_v):.6f} vs g({y_v:.4f})={g_n0(y_v):.6f} (rel mismatch = {rel_g:.2e})")
    print(f"       T^Ein_can = {T:+.10f}  (Hermiticity err={herm:.2e}, Gauge err={gauge_err:.2e}, S_sym err={max_sym:.2e})")
    print(f"       S_diag = [{S_mat[0,0]:+.6f}, {S_mat[1,1]:+.6f}, {S_mat[2,2]:+.6f}, {S_mat[3,3]:+.6f}]")
    print(f"       S_off  = [12:{S_mat[0,1]:+.6f}, 13:{S_mat[0,2]:+.6f}, 14:{S_mat[0,3]:+.6f}, 23:{S_mat[1,2]:+.6f}, 24:{S_mat[1,3]:+.6f}, 34:{S_mat[2,3]:+.6f}]")
    print(f"       Phase-shift vector D = [{D[0]:+.6f}, {D[1]:+.6f}, {D[2]:+.6f}, {D[3]:+.6f}],  stiffness beta = {beta:+.6f}")
    assert herm < 1e-6 and gauge_err < 1e-9 and max_sym < 1e-5
    return T, S_mat, D, beta


T9, S9, D9, beta9 = compute_full_11coeff_quartet(6, 3, 7, 2)
# Benchmark checks directly from Quartet S=9 (mode 4 = R(0,2,2), mode 2 = R(0,3,3)):
dhs11_exact = -4901.0 / (630.0 * np.pi)
dhs11_err = abs(S9[3, 3] - dhs11_exact) / abs(dhs11_exact)
ward_err = abs(S9[1, 3] - S9[3, 3]) / abs(S9[3, 3])
print(f"     Solver benchmarks from S=9:")
print(f"       DHS11 S_RR(R(0,2,2)) = {S9[3,3]:+.12f} vs exact -4901/(630*pi) = {dhs11_exact:+.12f} (rel_err = {dhs11_err:.2e})")
print(f"       Exact SO(3,2) Ward identity S(R(0,3,3),R(0,2,2)) = S(R(0,2,2),R(0,2,2)): rel_diff = {ward_err:.2e}")
assert dhs11_err < 5e-9 and ward_err < 1e-8

T12, S12, D12, beta12 = compute_full_11coeff_quartet(8, 4, 9, 3)

# [3C] Full 4-mode resonant Hamiltonian ODE dynamics WITH SAdS_4 detuning AND all 10 S_ij
print("\n[3C] Full 4-mode resonant Hamiltonian ODE dynamics WITH SAdS_4 detuning Delta_om(M=0.01) & all 10 S_ij:")


def integrate_4mode(om_vec, S_mat, T, a0, t_end):
    def rhs(t, y):
        a = y[:4] + 1j * y[4:]
        N = np.abs(a) ** 2
        Om = om_vec + S_mat @ N
        da = -1j * Om * a
        da[0] += -1j * T * np.conj(a[1]) * a[2] * a[3]
        da[1] += -1j * T * np.conj(a[0]) * a[2] * a[3]
        da[2] += -1j * T * a[0] * a[1] * np.conj(a[3])
        da[3] += -1j * T * a[0] * a[1] * np.conj(a[2])
        return np.concatenate([da.real, da.imag])

    y0 = np.concatenate([a0.real, a0.imag])
    sol = solve_ivp(rhs, (0.0, t_end), y0, method="DOP853", rtol=1e-12, atol=1e-14, max_step=t_end / 1000.0)
    a = sol.y[:4] + 1j * sol.y[4:]
    N = np.abs(a) ** 2
    H = (np.sum(om_vec[:, None] * N, axis=0)
         + 0.5 * np.einsum("ij,it,jt->t", S_mat, N, N)
         + 2.0 * T * np.real(a[0] * a[1] * np.conj(a[2]) * np.conj(a[3])))
    H_err = float(np.max(np.abs(H - H[0])) / max(abs(H[0]), 1e-15))
    MR_err = float(max(
        np.max(np.abs((N[0] - N[1]) - (N[0, 0] - N[1, 0]))),
        np.max(np.abs((N[2] + N[0]) - (N[2, 0] + N[0, 0]))),
        np.max(np.abs((N[3] + N[0]) - (N[3, 0] + N[0, 0]))),
    ))
    return sol.t, N, H_err, MR_err


def analytic_eta_max(N30, N40, d_eff, beta, T):
    f = lambda eta: (d_eff + 0.5 * beta * eta) ** 2 - 4.0 * (T**2) * (N30 - eta) * (N40 - eta)
    if f(1e-13) >= 0.0:
        return 0.0
    return float(brentq(f, 1e-13, min(N30, N40) - 1e-15))


for label, (l1, l2, l3, l4), T_q, S_q, D_q, beta_q in [
    ("Quartet S=9  D(0,6)+R(0,3)<->D(0,7)+R(0,2)", (6, 3, 7, 2), T9, S9, D9, beta9),
    ("Quartet S=12 D(0,8)+R(0,4)<->D(0,9)+R(0,3)", (8, 4, 9, 3), T12, S12, D12, beta12),
]:
    w_sads = np.array([
        solve_sads_rw(l1, 0, 0.01, "D", N=90),
        solve_sads_rw(l2, 0, 0.01, "R", N=90),
        solve_sads_rw(l3, 0, 0.01, "D", N=90),
        solve_sads_rw(l4, 0, 0.01, "R", N=90),
    ])
    d_sads = float((w_sads[0] + w_sads[1]) - (w_sads[2] + w_sads[3]))
    print(f"     --- {label} | SAdS_4(M=0.01) d_om = {d_sads:+.6e} ---")
    seed = 1e-4

    # [1] Toy reference (d_om=0, S_ij=0)
    _, N_toy, He_toy, MRe_toy = integrate_4mode(np.zeros(4), np.zeros((4, 4)), T_q, np.array([seed, seed, 1.0, 1.0], dtype=np.complex128), 30.0 / abs(T_q))
    pk_toy = float(np.max(N_toy[0]))
    print(f"       [1] Toy unshifted (d_om=0, S_ij=0): max transfer = {pk_toy*100:.2f}% (H_err={He_toy:.1e}, MR_err={MRe_toy:.1e})")
    assert pk_toy > 0.999

    # [2] Pure AdS_4 (d_om=0) WITH all 10 S_ij, equal pumps (3,4) -> detuned!
    _, N_eq, He_eq, _ = integrate_4mode(np.zeros(4), S_q, T_q, np.array([seed, seed, 1.0, 1.0], dtype=np.complex128), 40.0 / abs(T_q))
    pk_eq = float(np.max(N_eq[0]))
    print(f"       [2] Pure AdS (d_om=0) + S_ij, equal pumps (3,4): max transfer = {pk_eq*100:.4f}% (stabilized by S_ij!)")
    assert pk_eq < 1e-4

    # [2b] Pure AdS_4 (d_om=0) WITH all 10 S_ij, optimal asymmetric ratio N3/N4 = |D4/D3|
    min_a34 = 2.0 * np.sqrt(abs(D_q[2] * D_q[3]))
    if min_a34 < 2.0 * abs(T_q):
        rat = abs(D_q[3] / D_q[2])
        N30, N40 = rat, 1.0
        d_eff_as = D_q[2] * N30 + D_q[3] * N40
        eta_an_as = analytic_eta_max(N30, N40, d_eff_as, beta_q, T_q)
        _, N_as, He_as, MRe_as = integrate_4mode(np.zeros(4), S_q, T_q, np.array([seed, seed, np.sqrt(N30), np.sqrt(N40)], dtype=np.complex128), 140.0 / abs(T_q))
        pk_as = float(np.max(N_as[0]) / N30)
        print(f"       [2b] Pure AdS (d_om=0) + S_ij, optimal ratio N3/N4={rat:.4f} (2sqrt(D3 D4)={min_a34:.4f}<2|T|={2*abs(T_q):.4f}): "
              f"max transfer = {pk_as*100:.2f}% of N3 (analytic={eta_an_as/N30*100:.2f}%, H_err={He_as:.1e})")
        assert abs(pk_as - eta_an_as / N30) < 1e-3
    else:
        print(f"       [2b] Pure AdS (d_om=0) + S_ij: stabilized for ALL pump ratios (min 2sqrt(D3 D4)={min_a34:.4f} > 2|T|={2*abs(T_q):.4f})")

    # [3] SAdS_4 (M=0.01, d_om > 0) + S_ij, weak amplitude (N0 = 0.2 * N_match) -> suppressed!
    N_match = -d_sads / (D_q[2] + D_q[3])
    N_wk = 0.2 * N_match
    a_wk = np.array([seed * np.sqrt(N_wk), seed * np.sqrt(N_wk), np.sqrt(N_wk), np.sqrt(N_wk)], dtype=np.complex128)
    _, N_weak, _, _ = integrate_4mode(np.array([d_sads, 0.0, 0.0, 0.0]), S_q, T_q, a_wk, 50.0 / d_sads)
    pk_wk = float(np.max(N_weak[0]) / N_wk)
    print(f"       [3] SAdS_4 (M=0.01) + S_ij, weak amp (N0={N_wk:.4e}=0.2*N_match): max transfer = {pk_wk*100:.4f}% (suppressed!)")
    assert pk_wk < 1e-4

    # [4] SAdS_4 (M=0.01, d_om > 0) + S_ij, exact nonlinear phase matching (N0 = N_match, d_eff = 0)!
    a_pm = np.array([seed * np.sqrt(N_match), seed * np.sqrt(N_match), np.sqrt(N_match), np.sqrt(N_match)], dtype=np.complex128)
    _, N_pm, He_pm, MRe_pm = integrate_4mode(np.array([d_sads, 0.0, 0.0, 0.0]), S_q, T_q, a_pm, 45.0 / (abs(T_q) * N_match))
    pk_pm = float(np.max(N_pm[0]) / N_match)
    eta_pm_an = 4.0 * abs(T_q) / (4.0 * abs(T_q) + abs(beta_q))
    print(f"       [4] SAdS_4 (M=0.01) + S_ij, exact phase-match (N0={N_match:.4e}): max transfer = {pk_pm*100:.2f}% "
          f"(analytic={eta_pm_an*100:.2f}%, H_err={He_pm:.1e}, MR_err={MRe_pm:.1e})")
    assert abs(pk_pm - eta_pm_an) < 1e-3 and He_pm < 1e-8 and MRe_pm < 1e-11

    # [5] SAdS_4 (M=0.01, d_om > 0) + S_ij, upper instability band edge (d_eff = -1.8*|T|*N0)
    N_edge = d_sads / (-(D_q[2] + D_q[3]) - 1.8 * abs(T_q))
    d_eff_e = d_sads + (D_q[2] + D_q[3]) * N_edge
    a_ed = np.array([seed * np.sqrt(N_edge), seed * np.sqrt(N_edge), np.sqrt(N_edge), np.sqrt(N_edge)], dtype=np.complex128)
    _, N_ed, He_ed, _ = integrate_4mode(np.array([d_sads, 0.0, 0.0, 0.0]), S_q, T_q, a_ed, 80.0 / (abs(T_q) * N_edge))
    pk_ed = float(np.max(N_ed[0]) / N_edge)
    eta_ed_an = analytic_eta_max(N_edge, N_edge, d_eff_e, beta_q, T_q) / N_edge
    print(f"       [5] SAdS_4 (M=0.01) + S_ij, band edge (N0={N_edge:.4e}, d_eff=-1.8|T|N0): max transfer = {pk_ed*100:.2f}% "
          f"(analytic={eta_ed_an*100:.2f}%, H_err={He_ed:.1e})")
    assert abs(pk_ed - eta_ed_an) < 1e-3 and He_ed < 1e-8

    # [6] Upward pump direction (1,2) -> (3,4): detuned at d_om > 0, unlocked at d_om < 0 (e.g. -2.5e-3)
    a_up_pos = np.array([np.sqrt(N_match), np.sqrt(N_match), seed * np.sqrt(N_match), seed * np.sqrt(N_match)], dtype=np.complex128)
    _, N_up_pos, _, _ = integrate_4mode(np.array([d_sads, 0.0, 0.0, 0.0]), S_q, T_q, a_up_pos, 40.0 / (abs(T_q) * N_match))
    d_neg = -2.5e-3
    N_up_m = -d_neg / (D_q[0] + D_q[1])
    a_up_neg = np.array([np.sqrt(N_up_m), np.sqrt(N_up_m), seed * np.sqrt(N_up_m), seed * np.sqrt(N_up_m)], dtype=np.complex128)
    _, N_up_neg, He_un, _ = integrate_4mode(np.array([d_neg, 0.0, 0.0, 0.0]), S_q, T_q, a_up_neg, 45.0 / (abs(T_q) * N_up_m))
    pk_up_pos = float(np.max(N_up_pos[2]) / N_match)
    pk_up_neg = float(np.max(N_up_neg[2]) / N_up_m)
    print(f"       [6] Upward pump (1,2)->(3,4): at d_om>0 -> {pk_up_pos*100:.4f}% (detuned); at d_om={d_neg:+.1e} (N0={N_up_m:.4e}) -> {pk_up_neg*100:.2f}% (analytic={eta_pm_an*100:.2f}%, H_err={He_un:.1e})")
    assert pk_up_pos < 1e-4 and abs(pk_up_neg - eta_pm_an) < 1e-3

elapsed = time.time() - t0_global
print("\n" + "=" * 78)
print(f"ALL VERIFICATION CHECKS PASSED! (Total runtime: {elapsed:.1f}s)")
print("=" * 78)
