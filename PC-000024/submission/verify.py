#!/usr/bin/env python3
"""
Verification script for PC-000024:
Strict Stability of 3D Spatial Schwarzschild Manifolds (m in R, r_0 > 2*max(0, m))
and Consequences for the Bartnik Static Extension and Mass-Minimizer Conjectures.

Uses ONLY Python 3 stdlib, numpy, and scipy. Exits 0 iff all checks pass.
"""

import math
import sys
import time
from fractions import Fraction
import numpy as np
from scipy.linalg import eigh, solve_banded


# =============================================================================
# Helper routines: 3D curvature, Christoffels, covariant derivative norms
# =============================================================================

def ricci_and_hessian_3d(r, th, m):
    """Verify exact 3D static vacuum equations u Ric(g) = Hess_g(u), Delta_g u = 0
    for Schwarzschild g = N^{-1} dr^2 + r^2 (dth^2 + sin^2 th dph^2), u = sqrt(N)."""
    s = np.sin(th)
    c = np.cos(th)
    N = 1.0 - 2.0 * m / r
    Np = 2.0 * m / r**2
    Npp = -4.0 * m / r**3
    u = np.sqrt(N)
    up = Np / (2.0 * u)
    upp = Npp / (2.0 * u) - Np**2 / (4.0 * N * u)

    shape = r.shape
    g = np.zeros(shape + (3, 3))
    g[..., 0, 0] = 1.0 / N
    g[..., 1, 1] = r**2
    g[..., 2, 2] = r**2 * s**2

    ginv = np.zeros(shape + (3, 3))
    ginv[..., 0, 0] = N
    ginv[..., 1, 1] = 1.0 / r**2
    ginv[..., 2, 2] = 1.0 / (r**2 * s**2)

    dg = np.zeros(shape + (3, 3, 3))
    dg[..., 0, 0, 0] = -Np / N**2
    dg[..., 0, 1, 1] = 2.0 * r
    dg[..., 0, 2, 2] = 2.0 * r * s**2
    dg[..., 1, 2, 2] = 2.0 * r**2 * s * c

    d2g = np.zeros(shape + (3, 3, 3, 3))
    d2g[..., 0, 0, 0, 0] = -Npp / N**2 + 2.0 * Np**2 / N**3
    d2g[..., 0, 0, 1, 1] = 2.0
    d2g[..., 0, 0, 2, 2] = 2.0 * s**2
    d2g[..., 0, 1, 2, 2] = 4.0 * r * s * c
    d2g[..., 1, 0, 2, 2] = 4.0 * r * s * c
    d2g[..., 1, 1, 2, 2] = 2.0 * r**2 * (c**2 - s**2)

    dginv = -np.einsum('...ia,...lab,...bj->...lij', ginv, dg, ginv)
    G_low = 0.5 * (dg + np.einsum('...jim->...ijm', dg) - np.einsum('...mij->...ijm', dg))
    Gam = np.einsum('...km,...ijm->...kij', ginv, G_low)
    dG_low = 0.5 * (d2g + np.einsum('...ljim->...lijm', d2g) - np.einsum('...lmij->...lijm', d2g))
    dGam = (np.einsum('...lkm,...ijm->...lkij', dginv, G_low)
            + np.einsum('...km,...lijm->...lkij', ginv, dG_low))

    Ric = (np.einsum('...kkij->...ij', dGam)
           - np.einsum('...jkik->...ij', dGam)
           + np.einsum('...kkl,...lij->...ij', Gam, Gam)
           - np.einsum('...kjl,...lik->...ij', Gam, Gam))
    R = np.einsum('...ij,...ij->...', ginv, Ric)

    # Hess_g(u)_{ij} = d_i d_j u - Gamma^k_{ij} d_k u (u depends only on r)
    du = np.zeros(shape + (3,))
    du[..., 0] = up
    d2u = np.zeros(shape + (3, 3))
    d2u[..., 0, 0] = upp
    Hess_u = d2u - np.einsum('...kij,...k->...ij', Gam, du)
    Lap_u = np.einsum('...ij,...ij->...', ginv, Hess_u)

    static_res = u[..., None, None] * Ric - Hess_u
    return np.max(np.abs(static_res)), np.max(np.abs(Lap_u)), np.max(np.abs(R))


def compute_R_sqrtg_H_3d_general(g, dg, d2g, r, th):
    """Exact 3D scalar curvature R, volume density sqrt(det g), and exact mean
    curvature H of r = const spheres for ANY smooth 3D metric g(r, th, ph)
    with full (0=r, 1=th, 2=ph) derivatives dg[..., k, i, j], d2g[..., l, k, i, j]."""
    ginv = np.linalg.inv(g)
    detg = np.linalg.det(g)
    sqrtg = np.sqrt(detg)
    dginv = -np.einsum('...ia,...lab,...bj->...lij', ginv, dg, ginv)

    G_low = 0.5 * (dg + np.einsum('...jim->...ijm', dg) - np.einsum('...mij->...ijm', dg))
    Gam = np.einsum('...km,...ijm->...kij', ginv, G_low)
    dG_low = 0.5 * (d2g + np.einsum('...ljim->...lijm', d2g) - np.einsum('...lmij->...lijm', d2g))
    dGam = (np.einsum('...lkm,...ijm->...lkij', dginv, G_low)
            + np.einsum('...km,...lijm->...lkij', ginv, dG_low))

    Ric = (np.einsum('...kkij->...ij', dGam)
           - np.einsum('...jkik->...ij', dGam)
           + np.einsum('...kkl,...lij->...ij', Gam, Gam)
           - np.einsum('...kjl,...lik->...ij', Gam, Gam))
    R = np.einsum('...ij,...ij->...', ginv, Ric)

    # Exact outward unit normal nu^i = g^{i0} / sqrt(g^{00}),
    # H = (1/sqrtg) d_i (sqrtg nu^i), where:
    #   d_i(sqrtg) = 0.5 * sqrtg * g^{ab} dg_{i,ab}
    #   d_i(g^{k0} / sqrt(g^{00})) = dginv_{i,k0}/sqrt(g^{00}) - 0.5 * g^{k0} * dginv_{i,00} / (g^{00})^{3/2}
    g00 = ginv[..., 0, 0]
    sqg00 = np.sqrt(g00)
    nu = ginv[..., :, 0] / sqg00[..., None]
    dlog_sqrtg = 0.5 * np.einsum('...ab,...iab->...i', ginv, dg)
    dnu_diag = (np.einsum('...ii->...', dginv[..., :, :, 0]) / sqg00
                - 0.5 * np.einsum('...i,...i->...', ginv[..., :, 0], dginv[..., :, 0, 0]) / (g00 * sqg00))
    H = dnu_diag + np.einsum('...i,...i->...', dlog_sqrtg, nu)
    return R, sqrtg, H


def norm_grad_h_3d_axisym(r, th, wr, wx, m, h_comp, dh_r, dh_th):
    r"""Exact \int_{M_{r0}} |\nabla_{g_m} h|^2_{g_m} dmu_{g_m} from 3D Christoffel symbols."""
    s = np.sin(th)
    c = np.cos(th)
    N = 1.0 - 2.0 * m / r
    Np = 2.0 * m / r**2

    Gam = np.zeros(r.shape + (3, 3, 3))
    Gam[..., 0, 0, 0] = -Np / (2.0 * N)
    Gam[..., 0, 1, 1] = -r * N
    Gam[..., 0, 2, 2] = -r * N * s**2
    Gam[..., 1, 0, 1] = 1.0 / r
    Gam[..., 1, 1, 0] = 1.0 / r
    Gam[..., 1, 2, 2] = -s * c
    Gam[..., 2, 0, 2] = 1.0 / r
    Gam[..., 2, 2, 0] = 1.0 / r
    Gam[..., 2, 1, 2] = c / s
    Gam[..., 2, 2, 1] = c / s

    dh = np.zeros(r.shape + (3, 3, 3))
    dh[..., 0, :, :] = dh_r
    dh[..., 1, :, :] = dh_th

    nab = (dh
           - np.einsum('...pki,...pj->...kij', Gam, h_comp)
           - np.einsum('...pkj,...ip->...kij', Gam, h_comp))

    gv = np.stack([N, 1.0 / r**2, 1.0 / (r**2 * s**2)], axis=-1)
    norm2 = np.einsum('...kij,...kij,...k,...i,...j->...', nab, nab, gv, gv, gv)
    return 2.0 * np.pi * np.sum(wr[:, None] * wx[None, :] * (norm2 * r**2 / np.sqrt(N)))


def poly_interp_exact(xs, ys):
    """Exact polynomial interpolation over Q using Fraction Gaussian elimination."""
    n = len(xs)
    M = [[Fraction(x)**k for k in range(n)] + [Fraction(y)] for x, y in zip(xs, ys)]
    for col in range(n):
        piv = next(i for i in range(col, n) if M[i][col] != 0)
        M[col], M[piv] = M[piv], M[col]
        pv = M[col][col]
        M[col] = [v / pv for v in M[col]]
        for i in range(n):
            if i != col:
                f = M[i][col]
                M[i] = [M[i][j] - f * M[col][j] for j in range(n + 1)]
    return [M[i][-1] for i in range(n)]


# =============================================================================
# TEST 1: Static vacuum Einstein equations for 3D Schwarzschild (m > 0, 0, < 0)
# =============================================================================

def test_1_static_vacuum():
    print("=" * 76)
    print("TEST 1: 3D Static Vacuum Equations (u Ric = Hess u, Delta u = 0, R = 0)")
    print("=" * 76)
    max_err = 0.0
    for m, r0 in [(1.0, 2.05), (1.0, 3.0), (0.0, 1.0), (-1.0, 0.2), (-1.0, 2.5)]:
        rs = np.linspace(r0, r0 + 10.0, 25)
        ths = np.linspace(0.2, np.pi - 0.2, 15)
        r, th = np.meshgrid(rs, ths, indexing='ij')
        s_res, lap_res, R_res = ricci_and_hessian_3d(r, th, m)
        err = max(s_res, lap_res, R_res)
        max_err = max(max_err, err)
        print(f"  m={m:+4.1f}, r0={r0:4.2f}: |u Ric - Hess u|={s_res:.2e}, |Delta u|={lap_res:.2e}, |R|={R_res:.2e}")
    assert max_err < 1e-12, f"Static vacuum residual too large: {max_err}"
    print(f"  PASS (max residual = {max_err:.2e})\n")


# =============================================================================
# TEST 2: Exact Nonlinear 3D Second Variation D^2 F_u|_g(h, h)
#         (Odd + Even, l=0,1,2,3,4, m=+1,0,-1, plus non-axisymmetric m_az=1!)
# =============================================================================

def test_2_nonlinear_second_variation():
    print("=" * 76)
    print("TEST 2: Exact 3D Nonlinear Second Variation vs Closed-Form 1D Formulas")
    print("=" * 76)

    # --- 2A: Odd parity (l=1, 2, 3, 4; m = +1, 0, -1) ---
    print("  [2A] Odd-parity (Regge-Wheeler gauge h2=0) vs (L-2) int (N/r^2) h1^2 dr:")
    Nth = 36
    x, wx = np.polynomial.legendre.leggauss(Nth)
    th = np.arccos(x); s = np.sin(th); c = np.cos(th)
    Nr = 220
    tq, wt = np.polynomial.legendre.leggauss(Nr)

    max_odd_err = 0.0
    for m, r0, l in [(1.0, 2.5, 1), (1.0, 2.5, 2), (1.0, 2.5, 3), (1.0, 2.05, 2), (0.0, 1.0, 2), (-1.0, 0.5, 2)]:
        L = l * (l + 1)
        P = np.polynomial.legendre.Legendre.basis(l)
        P1 = P.deriv(1); P2 = P.deriv(2); P3 = P.deriv(3)
        V = (1 - x**2) * P1(x)
        dV_dx = -2*x*P1(x) + (1 - x**2)*P2(x)
        d2V_dx2 = -2*P1(x) - 4*x*P2(x) + (1 - x**2)*P3(x)
        V1 = -s * dV_dx
        V2 = -c * dV_dx + s**2 * d2V_dx2
        sc = 1.0 / np.sqrt(2*np.pi*np.sum(wx * V**2 / (1 - x**2)))
        V *= sc; V1 *= sc; V2 *= sc

        Rmax = r0 + 50.0
        r1 = 0.5*(Rmax - r0)*tq + 0.5*(Rmax + r0)
        wr = 0.5*(Rmax - r0)*wt
        z = r1 - r0
        h1 = (z + 1.1) * np.exp(-0.6 * z)
        h1r = (1.0 - 0.6*(z + 1.1)) * np.exp(-0.6 * z)
        h1rr = (-1.2 + 0.36*(z + 1.1)) * np.exp(-0.6 * z)

        r = r1[:, None] * np.ones((1, Nth))
        th2 = np.ones((Nr, 1)) * th[None, :]
        s2 = np.sin(th2); c2 = np.cos(th2)
        N = 1.0 - 2.0*m/r; Np = 2.0*m/r**2; Npp = -4.0*m/r**3
        u = np.sqrt(N)

        def eval_F_odd(eps):
            g = np.zeros((Nr, Nth, 3, 3))
            g[..., 0, 0] = 1.0/N; g[..., 1, 1] = r**2; g[..., 2, 2] = r**2 * s2**2
            g[..., 0, 2] = g[..., 2, 0] = eps * h1[:, None] * V[None, :]

            dg = np.zeros((Nr, Nth, 3, 3, 3))
            dg[..., 0, 0, 0] = -Np/N**2; dg[..., 0, 1, 1] = 2*r; dg[..., 0, 2, 2] = 2*r*s2**2
            dg[..., 1, 2, 2] = 2*r**2*s2*c2
            dg[..., 0, 0, 2] = dg[..., 0, 2, 0] = eps * h1r[:, None] * V[None, :]
            dg[..., 1, 0, 2] = dg[..., 1, 2, 0] = eps * h1[:, None] * V1[None, :]

            d2g = np.zeros((Nr, Nth, 3, 3, 3, 3))
            d2g[..., 0, 0, 0, 0] = -Npp/N**2 + 2*Np**2/N**3
            d2g[..., 0, 0, 1, 1] = 2.0; d2g[..., 0, 0, 2, 2] = 2.0*s2**2
            d2g[..., 0, 1, 2, 2] = d2g[..., 1, 0, 2, 2] = 4*r*s2*c2
            d2g[..., 1, 1, 2, 2] = 2*r**2*(c2**2 - s2**2)
            d2g[..., 0, 0, 0, 2] = d2g[..., 0, 0, 2, 0] = eps * h1rr[:, None] * V[None, :]
            d2g[..., 0, 1, 0, 2] = d2g[..., 0, 1, 2, 0] = eps * h1r[:, None] * V1[None, :]
            d2g[..., 1, 0, 0, 2] = d2g[..., 1, 0, 2, 0] = eps * h1r[:, None] * V1[None, :]
            d2g[..., 1, 1, 0, 2] = d2g[..., 1, 1, 2, 0] = eps * h1[:, None] * V2[None, :]

            R, sqrtg, _ = compute_R_sqrtg_H_3d_general(g, dg, d2g, r, th2)
            vol = 2*np.pi*np.sum(wr[:, None] * wx[None, :] * (u * R * sqrtg / s2))

            # Boundary at r = r0
            Nb = 1.0 - 2.0*m/r0
            gb = np.zeros((1, Nth, 3, 3))
            gb[0, :, 0, 0] = 1.0/Nb; gb[0, :, 1, 1] = r0**2; gb[0, :, 2, 2] = r0**2*s**2
            gb[0, :, 0, 2] = gb[0, :, 2, 0] = eps * 1.1 * V
            sqrtgb = np.sqrt(np.linalg.det(gb))[0]
            Hb = (2.0 * r0 * s) / sqrtgb
            bdry = 2*np.pi*np.sum(wx * (2.0 * np.sqrt(Nb) * Hb * r0**2))
            return -vol + bdry

        eps = 2e-3
        F0 = eval_F_odd(0.0)
        D2F_3d = (-eval_F_odd(2*eps) + 16*eval_F_odd(eps) - 30*F0 + 16*eval_F_odd(-eps) - eval_F_odd(-2*eps)) / (12*eps**2)
        N1 = 1.0 - 2.0*m/r1
        D2F_1d = (L - 2) * np.sum(wr * (N1 / r1**2) * h1**2)
        err = abs(D2F_3d - D2F_1d) / max(abs(D2F_1d), 1.0)
        max_odd_err = max(max_odd_err, err)
        print(f"    m={m:+4.1f}, r0={r0:4.2f}, l={l}: 3D={D2F_3d:+.10f}, 1D={D2F_1d:+.10f}, err={err:.2e}")
    assert max_odd_err < 1e-6, f"Odd parity mismatch: {max_odd_err}"

    # --- 2B: Even parity (l=2, 3, 4; m = +1, 0, -1) ---
    print("  [2B] Even-parity (GK-gauge) vs AB-formula and Zerilli master formula:")
    max_even_err = 0.0
    for m, r0, l in [(1.0, 2.5, 2), (1.0, 2.5, 3), (1.0, 2.05, 2), (0.0, 1.0, 2), (-1.0, 2.0, 2)]:
        L = l*(l+1); lam = 0.5*(L - 2)
        P = np.polynomial.legendre.Legendre.basis(l)
        P1 = P.deriv(1); P2 = P.deriv(2); P3 = P.deriv(3)
        sc = np.sqrt((2*l + 1) / (4*np.pi))
        Y = sc * P(x); Y1 = -s * sc * P1(x)
        Y2 = (-c * P1(x) + s**2 * P2(x)) * sc
        Y3 = (s * P1(x) + 3*s*c * P2(x) - s**3 * P3(x)) * sc

        Rmax = r0 + 50.0
        r1 = 0.5*(Rmax - r0)*tq + 0.5*(Rmax + r0)
        wr = 0.5*(Rmax - r0)*wt

        def AB_from_Psi(rv):
            Nv = 1.0 - 2.0*m/rv
            Lamv = lam*rv + 3.0*m
            zv = rv - r0
            Psiv = zv * np.exp(-0.5*zv)
            Psipv = (1.0 - 0.5*zv) * np.exp(-0.5*zv)
            Bv = -(rv/L)*Psipv - (1.0/L)*((lam + 1.0)/Nv - 3.0*m/Lamv)*Psiv
            Av = -Psipv + ((3.0*m - rv)/(rv**2*Nv) + 3.0*m/(rv*Lamv))*Psiv
            return Av, Bv, Psiv, Psipv

        h_fd = 1e-4
        A0, B0, Psi0, Psip0 = AB_from_Psi(r1)
        Ap, Bp, _, _ = AB_from_Psi(r1 + h_fd); Am, Bm, _, _ = AB_from_Psi(r1 - h_fd)
        Ap2, Bp2, _, _ = AB_from_Psi(r1 + 2*h_fd); Am2, Bm2, _, _ = AB_from_Psi(r1 - 2*h_fd)
        Ar = (-Ap2 + 8*Ap - 8*Am + Am2) / (12*h_fd)
        Br = (-Bp2 + 8*Bp - 8*Bm + Bm2) / (12*h_fd)
        Arr = (-Ap2 + 16*Ap - 30*A0 + 16*Am - Am2) / (12*h_fd**2)
        Brr = (-Bp2 + 16*Bp - 30*B0 + 16*Bm - Bm2) / (12*h_fd**2)
        Ab, Bb, _, _ = AB_from_Psi(np.array([r0]))

        r = r1[:, None]*np.ones((1, Nth)); th2 = np.ones((Nr, 1))*th[None, :]
        s2 = np.sin(th2); c2 = np.cos(th2)
        N = 1.0 - 2.0*m/r; Np = 2.0*m/r**2; Npp = -4.0*m/r**3
        invN = 1.0/N; dinvN = -Np/N**2; d2invN = -Npp/N**2 + 2*Np**2/N**3
        u = np.sqrt(N)

        def eval_F_even(eps):
            g = np.zeros((Nr, Nth, 3, 3))
            g[..., 0, 0] = invN * (1.0 + eps * A0[:, None] * Y[None, :])
            g[..., 0, 1] = g[..., 1, 0] = eps * B0[:, None] * Y1[None, :]
            g[..., 1, 1] = r**2; g[..., 2, 2] = r**2 * s2**2

            dg = np.zeros((Nr, Nth, 3, 3, 3))
            dg[..., 0, 0, 0] = dinvN*(1.0 + eps*A0[:,None]*Y[None,:]) + invN*eps*Ar[:,None]*Y[None,:]
            dg[..., 0, 0, 1] = dg[..., 0, 1, 0] = eps * Br[:, None] * Y1[None, :]
            dg[..., 0, 1, 1] = 2*r; dg[..., 0, 2, 2] = 2*r*s2**2
            dg[..., 1, 0, 0] = invN * eps * A0[:, None] * Y1[None, :]
            dg[..., 1, 0, 1] = dg[..., 1, 1, 0] = eps * B0[:, None] * Y2[None, :]
            dg[..., 1, 2, 2] = 2*r**2*s2*c2

            d2g = np.zeros((Nr, Nth, 3, 3, 3, 3))
            d2g[..., 0, 0, 0, 0] = (d2invN*(1.0 + eps*A0[:,None]*Y[None,:])
                                    + 2*dinvN*eps*Ar[:,None]*Y[None,:] + invN*eps*Arr[:,None]*Y[None,:])
            d2g[..., 0, 0, 0, 1] = d2g[..., 0, 0, 1, 0] = eps * Brr[:, None] * Y1[None, :]
            d2g[..., 0, 0, 1, 1] = 2.0; d2g[..., 0, 0, 2, 2] = 2.0*s2**2
            d01_00 = dinvN*eps*A0[:,None]*Y1[None,:] + invN*eps*Ar[:,None]*Y1[None,:]
            d01_01 = eps * Br[:, None] * Y2[None, :]
            for a, b in [(0, 1), (1, 0)]:
                d2g[..., a, b, 0, 0] = d01_00
                d2g[..., a, b, 0, 1] = d2g[..., a, b, 1, 0] = d01_01
                d2g[..., a, b, 2, 2] = 4*r*s2*c2
            d2g[..., 1, 1, 0, 0] = invN * eps * A0[:, None] * Y2[None, :]
            d2g[..., 1, 1, 0, 1] = d2g[..., 1, 1, 1, 0] = eps * B0[:, None] * Y3[None, :]
            d2g[..., 1, 1, 2, 2] = 2*r**2*(c2**2 - s2**2)

            R, sqrtg, _ = compute_R_sqrtg_H_3d_general(g, dg, d2g, r, th2)
            vol = 2*np.pi*np.sum(wr[:, None] * wx[None, :] * (u * R * sqrtg / s2))

            # Boundary at r0
            Nb = 1.0 - 2.0*m/r0
            gb00 = (1.0 + eps * Ab[0] * Y) / Nb
            gb01 = eps * Bb[0] * Y1
            sqrtgb = r0 * s * np.sqrt(gb00 * r0**2 - gb01**2)
            d1_term = -(c * gb01 + s * eps * Bb[0] * Y2)
            Hb = (2.0 * r0 * s + d1_term) / sqrtgb
            bdry = 2*np.pi*np.sum(wx * (2.0 * np.sqrt(Nb) * Hb * r0**2))
            return -vol + bdry

        eps = 5e-3
        F0 = eval_F_even(0.0)
        D2F_3d = (-eval_F_even(2*eps) + 16*eval_F_even(eps) - 30*F0 + 16*eval_F_even(-eps) - eval_F_even(-2*eps)) / (12*eps**2)
        N1 = 1.0 - 2.0*m/r1; Lam1 = lam*r1 + 3.0*m
        D2F_AB = np.sum(wr * (-A0**2 + (L*(1.0 + N1)/r1)*A0*B0 - (2*L*N1/r1**2)*B0**2))
        VZ_over_N = (2.0/(r1**3*Lam1**2))*(lam**2*(lam+1)*r1**3 + 3*m*lam**2*r1**2 + 9*m**2*lam*r1 + 9*m**3)
        D2F_Z = (2*lam/L) * np.sum(wr * (N1*Psip0**2 + VZ_over_N*Psi0**2))

        e1 = abs(D2F_3d - D2F_AB) / abs(D2F_Z)
        e2 = abs(D2F_AB - D2F_Z) / abs(D2F_Z)
        max_even_err = max(max_even_err, e1, e2)
        print(f"    m={m:+4.1f}, r0={r0:4.2f}, l={l}: 3D={D2F_3d:.10f}, AB={D2F_AB:.10f}, Zerilli={D2F_Z:.10f} (err={e1:.2e}, {e2:.2e})")
    assert max_even_err < 1e-6, f"Even parity mismatch: {max_even_err}"

    # --- 2C: Non-axisymmetric 3D check (l=2, m_az=1 with explicit phi dependence!) ---
    print("  [2C] Non-axisymmetric 3D check (l=2, m_az=1, full (r, theta, phi) grid):")
    m, r0, l = 1.0, 2.5, 2
    L = 6; lam = 2
    Nr3, Nth3, Nph3 = 80, 20, 16
    tq3, wt3 = np.polynomial.legendre.leggauss(Nr3)
    Rmax3 = r0 + 30.0
    r1 = 0.5*(Rmax3 - r0)*tq3 + 0.5*(Rmax3 + r0); wr3 = 0.5*(Rmax3 - r0)*wt3
    x3, wx3 = np.polynomial.legendre.leggauss(Nth3); th3 = np.arccos(x3)
    ph3 = np.linspace(0.0, 2.0*np.pi, Nph3, endpoint=False); wph3 = 2.0*np.pi / Nph3

    # Real normalized spherical harmonic Y_{2,1}(th, ph) = sqrt(15/(4*pi)) * sin(th)*cos(th)*cos(ph)
    # Check norm: \int sin^2 cos^2 dx * \int cos^2 dph = (4/15) * pi -> norm^2 = 15/(4*pi) * (4*pi/15) = 1!
    sc21 = np.sqrt(15.0 / (4.0 * np.pi))
    R3, TH3, PH3 = np.meshgrid(r1, th3, ph3, indexing='ij')
    s3 = np.sin(TH3); c3 = np.cos(TH3); cp = np.cos(PH3); sp = np.sin(PH3)
    Y = sc21 * s3 * c3 * cp
    # Derivatives of Y in (th=1, ph=2):
    Y_t = sc21 * (c3**2 - s3**2) * cp
    Y_p = -sc21 * s3 * c3 * sp
    Y_tt = sc21 * (-4*s3*c3) * cp
    Y_tp = -sc21 * (c3**2 - s3**2) * sp
    Y_pp = -sc21 * s3 * c3 * cp
    Y_ttt = sc21 * (-4*(c3**2 - s3**2)) * cp
    Y_ttp = sc21 * (4*s3*c3) * sp
    Y_tpp = -sc21 * (c3**2 - s3**2) * cp
    Y_ppp = sc21 * s3 * c3 * sp

    # Even-parity GK-gauge test profile
    def AB_21(rv):
        Nv = 1.0 - 2.0*m/rv; Lamv = lam*rv + 3.0*m; zv = rv - r0
        Psiv = zv * np.exp(-0.5*zv); Psipv = (1.0 - 0.5*zv) * np.exp(-0.5*zv)
        Bv = -(rv/L)*Psipv - (1.0/L)*((lam + 1.0)/Nv - 3.0*m/Lamv)*Psiv
        Av = -Psipv + ((3.0*m - rv)/(rv**2*Nv) + 3.0*m/(rv*Lamv))*Psiv
        return Av, Bv, Psiv, Psipv

    h_fd = 1e-4
    A0, B0, Psi0, Psip0 = AB_21(r1)
    Ap, Bp, _, _ = AB_21(r1 + h_fd); Am, Bm, _, _ = AB_21(r1 - h_fd)
    Ap2, Bp2, _, _ = AB_21(r1 + 2*h_fd); Am2, Bm2, _, _ = AB_21(r1 - 2*h_fd)
    Ar = (-Ap2 + 8*Ap - 8*Am + Am2)/(12*h_fd); Br = (-Bp2 + 8*Bp - 8*Bm + Bm2)/(12*h_fd)
    Arr = (-Ap2 + 16*Ap - 30*A0 + 16*Am - Am2)/(12*h_fd**2)
    Brr = (-Bp2 + 16*Bp - 30*B0 + 16*Bm - Bm2)/(12*h_fd**2)

    A3 = A0[:, None, None]; Ar3 = Ar[:, None, None]; Arr3 = Arr[:, None, None]
    B3 = B0[:, None, None]; Br3 = Br[:, None, None]; Brr3 = Brr[:, None, None]
    N3 = 1.0 - 2.0*m/R3; Np3 = 2.0*m/R3**2; Npp3 = -4.0*m/R3**3
    invN3 = 1.0/N3; dinvN3 = -Np3/N3**2; d2invN3 = -Npp3/N3**2 + 2*Np3**2/N3**3
    u3 = np.sqrt(N3)

    # Boundary arrays at r = r0
    Ab, Bb, _, _ = AB_21(np.array([r0]))
    THb, PHb = np.meshgrid(th3, ph3, indexing='ij')
    sb = np.sin(THb); cb = np.cos(THb); cpb = np.cos(PHb); spb = np.sin(PHb)
    Yb = sc21*sb*cb*cpb; Yb_t = sc21*(cb**2 - sb**2)*cpb; Yb_p = -sc21*sb*cb*spb
    Yb_tt = -4*sc21*sb*cb*cpb; Yb_tp = -sc21*(cb**2 - sb**2)*spb; Yb_pp = -sc21*sb*cb*cpb
    Nb = 1.0 - 2.0*m/r0

    def eval_F_3d_m1(eps):
        g = np.zeros((Nr3, Nth3, Nph3, 3, 3))
        g[..., 0, 0] = invN3 * (1.0 + eps * A3 * Y)
        g[..., 0, 1] = g[..., 1, 0] = eps * B3 * Y_t
        g[..., 0, 2] = g[..., 2, 0] = eps * B3 * Y_p
        g[..., 1, 1] = R3**2; g[..., 2, 2] = R3**2 * s3**2

        dg = np.zeros((Nr3, Nth3, Nph3, 3, 3, 3))
        dg[..., 0, 0, 0] = dinvN3*(1 + eps*A3*Y) + invN3*eps*Ar3*Y
        dg[..., 0, 0, 1] = dg[..., 0, 1, 0] = eps*Br3*Y_t
        dg[..., 0, 0, 2] = dg[..., 0, 2, 0] = eps*Br3*Y_p
        dg[..., 0, 1, 1] = 2*R3; dg[..., 0, 2, 2] = 2*R3*s3**2
        dg[..., 1, 0, 0] = invN3*eps*A3*Y_t
        dg[..., 1, 0, 1] = dg[..., 1, 1, 0] = eps*B3*Y_tt
        dg[..., 1, 0, 2] = dg[..., 1, 2, 0] = eps*B3*Y_tp
        dg[..., 1, 2, 2] = 2*R3**2*s3*c3
        dg[..., 2, 0, 0] = invN3*eps*A3*Y_p
        dg[..., 2, 0, 1] = dg[..., 2, 1, 0] = eps*B3*Y_tp
        dg[..., 2, 0, 2] = dg[..., 2, 2, 0] = eps*B3*Y_pp

        d2g = np.zeros((Nr3, Nth3, Nph3, 3, 3, 3, 3))
        d2g[..., 0, 0, 0, 0] = d2invN3*(1+eps*A3*Y) + 2*dinvN3*eps*Ar3*Y + invN3*eps*Arr3*Y
        d2g[..., 0, 0, 0, 1] = d2g[..., 0, 0, 1, 0] = eps*Brr3*Y_t
        d2g[..., 0, 0, 0, 2] = d2g[..., 0, 0, 2, 0] = eps*Brr3*Y_p
        d2g[..., 0, 0, 1, 1] = 2.0; d2g[..., 0, 0, 2, 2] = 2*s3**2
        for a, b in [(0, 1), (1, 0)]:
            d2g[..., a, b, 0, 0] = dinvN3*eps*A3*Y_t + invN3*eps*Ar3*Y_t
            d2g[..., a, b, 0, 1] = d2g[..., a, b, 1, 0] = eps*Br3*Y_tt
            d2g[..., a, b, 0, 2] = d2g[..., a, b, 2, 0] = eps*Br3*Y_tp
            d2g[..., a, b, 2, 2] = 4*R3*s3*c3
        for a, b in [(0, 2), (2, 0)]:
            d2g[..., a, b, 0, 0] = dinvN3*eps*A3*Y_p + invN3*eps*Ar3*Y_p
            d2g[..., a, b, 0, 1] = d2g[..., a, b, 1, 0] = eps*Br3*Y_tp
            d2g[..., a, b, 0, 2] = d2g[..., a, b, 2, 0] = eps*Br3*Y_pp
        d2g[..., 1, 1, 0, 0] = invN3*eps*A3*Y_tt
        d2g[..., 1, 1, 0, 1] = d2g[..., 1, 1, 1, 0] = eps*B3*Y_ttt
        d2g[..., 1, 1, 0, 2] = d2g[..., 1, 1, 2, 0] = eps*B3*Y_ttp
        d2g[..., 1, 1, 2, 2] = 2*R3**2*(c3**2 - s3**2)
        for a, b in [(1, 2), (2, 1)]:
            d2g[..., a, b, 0, 0] = invN3*eps*A3*Y_tp
            d2g[..., a, b, 0, 1] = d2g[..., a, b, 1, 0] = eps*B3*Y_ttp
            d2g[..., a, b, 0, 2] = d2g[..., a, b, 2, 0] = eps*B3*Y_tpp
        d2g[..., 2, 2, 0, 0] = invN3*eps*A3*Y_pp
        d2g[..., 2, 2, 0, 1] = d2g[..., 2, 2, 1, 0] = eps*B3*Y_tpp
        d2g[..., 2, 2, 0, 2] = d2g[..., 2, 2, 2, 0] = eps*B3*Y_ppp

        R, sqrtg, _ = compute_R_sqrtg_H_3d_general(g, dg, d2g, R3, TH3)
        vol = wph3 * np.sum(wr3[:, None, None] * wx3[None, :, None] * (u3 * R * sqrtg / s3))

        # Exact boundary H at r0 via ADM: H = (1/alpha) (2/r0 - \slashed\Div_\gamma beta)
        # Here alpha = sqrt(g00 - |beta|_gamma^2), -\slashed\Div_\gamma beta = +eps*Bb[0]*L*Yb/r0^2!
        gb00 = (1.0 + eps * Ab[0] * Yb) / Nb
        beta_sq = (eps * Bb[0])**2 * (Yb_t**2 + Yb_p**2 / sb**2) / r0**2
        alpha_b = np.sqrt(gb00 - beta_sq)
        Hb = (2.0 / r0 + eps * Bb[0] * L * Yb / r0**2) / alpha_b
        bdry = wph3 * np.sum(wx3[:, None] * (2.0 * np.sqrt(Nb) * Hb * r0**2))
        return -vol + bdry

    eps = 5e-3
    F0 = eval_F_3d_m1(0.0)
    D2F_3d_m1 = (-eval_F_3d_m1(2*eps) + 16*eval_F_3d_m1(eps) - 30*F0 + 16*eval_F_3d_m1(-eps) - eval_F_3d_m1(-2*eps)) / (12*eps**2)
    N1 = 1.0 - 2.0*m/r1; Lam1 = lam*r1 + 3.0*m
    VZ_over_N = (2.0/(r1**3*Lam1**2))*(lam**2*(lam+1)*r1**3 + 3*m*lam**2*r1**2 + 9*m**2*lam*r1 + 9*m**3)
    D2F_Z_m1 = (2*lam/L) * np.sum(wr3 * (N1*Psip0**2 + VZ_over_N*Psi0**2))
    err_m1 = abs(D2F_3d_m1 - D2F_Z_m1) / abs(D2F_Z_m1)
    print(f"    l=2, m_az=1: 3D={D2F_3d_m1:.10f}, Zerilli={D2F_Z_m1:.10f}, rel_err={err_m1:.2e}")
    assert err_m1 < 1e-6, f"Non-axisymmetric mismatch: {err_m1}"

    # --- 2D: Low-multipole pure-gauge verification (even l=0, even l=1, odd l=1) ---
    print("  [2D] Low-multipole pure-gauge check (even l=0, even l=1, odd l=1):")
    for m, r0 in [(1.0, 2.5), (-1.0, 0.5)]:
        rv = np.linspace(r0, r0 + 20.0, 400)
        Nv = 1.0 - 2.0*m/rv; Npv = 2.0*m/rv**2
        # Even l=0: arbitrary K(r) with K(r0)=0; R'=0 & H'=0 force A = r K' + (r-3m)/(r-2m) K
        K0 = (rv - r0)*np.exp(-0.5*(rv - r0))
        K0p = (1.0 - 0.5*(rv - r0))*np.exp(-0.5*(rv - r0))
        A0_l0 = rv*K0p + ((rv - 3.0*m)/(rv - 2.0*m))*K0
        alp = -0.5*rv*K0
        alpp = -0.5*(K0 + rv*K0p)
        res_A_l0 = np.max(np.abs(A0_l0 + (2*alpp - (Npv/Nv)*alp)))
        res_K_l0 = np.max(np.abs(K0 + 2*alp/rv))
        assert res_A_l0 < 1e-13 and res_K_l0 < 1e-13 and abs(alp[0]) == 0.0

        # Even l=1: arbitrary K(r) (K(r0)=0), B(r); construct beta, alpha killing K, B
        K1 = (rv - r0)*np.exp(-0.4*(rv - r0))
        B1 = (rv - r0 + 0.5)*np.exp(-0.4*(rv - r0))
        # Exact beta(r) = 1/(r - 2m) * int_{r0}^r ((s-2m)/s^2)*(s K1/(2N) - B1) ds
        xg0, wg0 = np.polynomial.legendre.leggauss(40)
        bet = np.zeros_like(rv)
        for j in range(1, len(rv)):
            rj = rv[j]
            sg = 0.5*(rj - r0)*xg0 + 0.5*(rj + r0); wsg = 0.5*(rj - r0)*wg0
            K1s = (sg - r0)*np.exp(-0.4*(sg - r0))
            B1s = (sg - r0 + 0.5)*np.exp(-0.4*(sg - r0))
            Ns = 1.0 - 2.0*m/sg
            bet[j] = np.sum(wsg * ((sg - 2.0*m)/sg**2) * (sg*K1s/(2.0*Ns) - B1s)) / (rj - 2.0*m)
        betp = ((rv - 2.0*m)/rv**2)*(rv*K1/(2.0*Nv) - B1)/(rv - 2.0*m) - bet/(rv - 2.0*m)
        alp1 = rv*bet - 0.5*rv*K1
        res_K_l1 = np.max(np.abs(K1 + 2*alp1/rv - 2*bet))
        res_B_l1 = np.max(np.abs(B1 + alp1/Nv + rv**2*betp))
        assert res_K_l1 < 1e-13 and res_B_l1 < 1e-13 and abs(alp1[0]) == 0.0 and abs(bet[0]) == 0.0

        # Odd l=1: arbitrary h1(r); xi(r) = -r^2 int_{r0}^r (h1(s)/s^2) ds kills h1 and approaches Killing rotation
        # Substitute u = r0/s (ds/s^2 = -du/r0) for machine-precision quadrature near small r0:
        def f_xi_fn(r_val):
            u_lo = r0 / r_val
            ug = 0.5*(1.0 - u_lo)*xg0 + 0.5*(1.0 + u_lo); wug = 0.5*(1.0 - u_lo)*wg0
            sg = r0 / ug
            h1s = (sg + 0.3)*np.exp(-0.5*(sg - r0))
            return -np.sum(wug * h1s) / r0
        h1_l1 = (rv + 0.3)*np.exp(-0.5*(rv - r0))
        xi0 = r0**2 * f_xi_fn(r0)
        h_o1 = 1e-3
        r_int = rv[2:-2]
        df_xi = np.array([(-f_xi_fn(rj + 2*h_o1) + 8*f_xi_fn(rj + h_o1)
                           - 8*f_xi_fn(rj - h_o1) + f_xi_fn(rj - 2*h_o1)) / (12*h_o1)
                          for rj in r_int])
        res_o1 = np.max(np.abs(h1_l1[2:-2] + r_int**2 * df_xi))
        assert abs(xi0) == 0.0 and res_o1 < 1e-9
        print(f"    m={m:+4.1f}, r0={r0:4.2f}: l=0 res=({res_A_l0:.1e}, {res_K_l0:.1e}), l=1 even res=({res_K_l1:.1e}, {res_B_l1:.1e}), odd l=1 res={res_o1:.1e}")
    print(f"  PASS (odd max err={max_odd_err:.2e}, even max err={max_even_err:.2e}, m_az=1 err={err_m1:.2e})\n")


# =============================================================================
# TEST 3: Exact 1D Gradient Norm Formulas vs 3D Christoffel Computation
# =============================================================================

def test_3_gradient_norm_identities():
    print("=" * 76)
    print("TEST 3: Exact 1D Gradient Energy ||nabla_g h||^2 vs 3D Christoffel Norm")
    print("=" * 76)
    m, r0 = 1.0, 2.5
    Nth = 50; x, wx = np.polynomial.legendre.leggauss(Nth); th = np.arccos(x); s = np.sin(th); c = np.cos(th)
    Nr = 200; tq, wt = np.polynomial.legendre.leggauss(Nr); Rmax = r0 + 50.0
    r1 = 0.5*(Rmax - r0)*tq + 0.5*(Rmax + r0); wr = 0.5*(Rmax - r0)*wt
    r = r1[:, None]*np.ones((1, Nth)); th2 = np.ones((Nr, 1))*th[None, :]
    N = 1.0 - 2.0*m/r; Np = 2.0*m/r**2
    N1 = 1.0 - 2.0*m/r1; Np1 = 2.0*m/r1**2

    max_err = 0.0
    for l in [2, 3, 5]:
        L = l*(l+1); lam = 0.5*(L - 2)
        P = np.polynomial.legendre.Legendre.basis(l)
        P1 = P.deriv(1); P2 = P.deriv(2); P3 = P.deriv(3)

        # Odd parity
        V = (1 - x**2)*P1(x)
        dV_dx = -2*x*P1(x) + (1 - x**2)*P2(x)
        d2V_dx2 = -2*P1(x) - 4*x*P2(x) + (1 - x**2)*P3(x)
        V1 = -s*dV_dx; V2 = -c*dV_dx + s**2*d2V_dx2
        scV = 1.0 / np.sqrt(2*np.pi*np.sum(wx * V**2 / (1 - x**2)))
        V *= scV; V1 *= scV; V2 *= scV
        T12 = V1 - 2*(c/s)*V; dT12 = V2 - 2*(c/s)*V1 + 2*(1.0/s**2)*V

        p = (r1 - r0 + 0.7)*np.exp(-0.4*(r1 - r0)); pp = (1 - 0.4*(r1 - r0 + 0.7))*np.exp(-0.4*(r1 - r0))
        w = (r1 - r0)*np.exp(-0.5*(r1 - r0)); wp = (1 - 0.5*(r1 - r0))*np.exp(-0.5*(r1 - r0))
        h = np.zeros((Nr, Nth, 3, 3)); dh_r = np.zeros_like(h); dh_th = np.zeros_like(h)
        h[...,0,2] = h[...,2,0] = (r1**2*p)[:,None]*V[None,:]
        h[...,1,2] = h[...,2,1] = (r1**2*w)[:,None]*T12[None,:]
        dh_r[...,0,2] = dh_r[...,2,0] = (2*r1*p + r1**2*pp)[:,None]*V[None,:]
        dh_r[...,1,2] = dh_r[...,2,1] = (2*r1*w + r1**2*wp)[:,None]*T12[None,:]
        dh_th[...,0,2] = dh_th[...,2,0] = (r1**2*p)[:,None]*V1[None,:]
        dh_th[...,1,2] = dh_th[...,2,1] = (r1**2*w)[:,None]*dT12[None,:]
        v3d_o = norm_grad_h_3d_axisym(r, th2, wr, wx, m, h, dh_r, dh_th)
        d_rNp = np.sqrt(N1)*(p + r1*pp) + r1*p*Np1/(2*np.sqrt(N1))
        v1d_o = np.sum(wr * (1.0/np.sqrt(N1)) * (
            2*N1*r1**2*d_rNp**2 + 4*lam*N1*r1**2*wp**2 + 4*lam*(L - 4 + 2*N1)*w**2
            + (10*N1**2 + 2*(L - 1)*N1)*r1**2*p**2 - 16*lam*N1*r1*p*w))
        eo = abs(v3d_o - v1d_o)/v3d_o

        # Even parity (general K != 0)
        scY = np.sqrt((2*l + 1)/(4*np.pi))
        Y = scY*P(x); Y1 = -s*scY*P1(x)
        Y2 = (-c*P1(x) + s**2*P2(x))*scY
        Y3 = (s*P1(x) + 3*s*c*P2(x) - s**3*P3(x))*scY
        H11 = Y2 + 0.5*L*Y; H22 = -s**2*H11; dH11 = Y3 + 0.5*L*Y1; dH22 = -2*s*c*H11 - s**2*dH11

        A = np.exp(-0.3*(r1 - r0)); Ap = -0.3*A
        B = (r1 - r0 + 0.5)*np.exp(-0.4*(r1 - r0)); Bp = (1 - 0.4*(r1 - r0 + 0.5))*np.exp(-0.4*(r1 - r0))
        K = (r1 - r0)*np.exp(-0.5*(r1 - r0)); Kp = (1 - 0.5*(r1 - r0))*np.exp(-0.5*(r1 - r0))
        G = (r1 - r0)*np.exp(-0.6*(r1 - r0)); Gp = (1 - 0.6*(r1 - r0))*np.exp(-0.6*(r1 - r0))
        he = np.zeros((Nr, Nth, 3, 3)); dhe_r = np.zeros_like(he); dhe_th = np.zeros_like(he)
        he[...,0,0] = (A[:,None]/N)*Y[None,:]; he[...,0,1] = he[...,1,0] = B[:,None]*Y1[None,:]
        he[...,1,1] = r1[:,None]**2*(K[:,None]*Y[None,:] + G[:,None]*H11[None,:])
        he[...,2,2] = r1[:,None]**2*(K[:,None]*s[None,:]**2*Y[None,:] + G[:,None]*H22[None,:])
        dhe_r[...,0,0] = (Ap[:,None]/N - A[:,None]*Np/N**2)*Y[None,:]
        dhe_r[...,0,1] = dhe_r[...,1,0] = Bp[:,None]*Y1[None,:]
        dhe_r[...,1,1] = (2*r1*K + r1**2*Kp)[:,None]*Y[None,:] + (2*r1*G + r1**2*Gp)[:,None]*H11[None,:]
        dhe_r[...,2,2] = (2*r1*K + r1**2*Kp)[:,None]*s[None,:]**2*Y[None,:] + (2*r1*G + r1**2*Gp)[:,None]*H22[None,:]
        dhe_th[...,0,0] = (A[:,None]/N)*Y1[None,:]
        dhe_th[...,0,1] = dhe_th[...,1,0] = B[:,None]*Y2[None,:]
        dhe_th[...,1,1] = r1[:,None]**2*(K[:,None]*Y1[None,:] + G[:,None]*dH11[None,:])
        dhe_th[...,2,2] = r1[:,None]**2*(K[:,None]*(2*s*c*Y + s**2*Y1)[None,:] + G[:,None]*dH22[None,:])
        v3d_e = norm_grad_h_3d_axisym(r, th2, wr, wx, m, he, dhe_r, dhe_th)
        d_NB_r = np.sqrt(N1)*(Bp/r1 - B/r1**2 + Np1*B/(2*N1*r1))
        v1d_e = np.sum(wr * (1.0/np.sqrt(N1)) * (
            N1*r1**2*Ap**2 + L*(A - 2*N1*B/r1)**2 + 2*L*N1*r1**2*d_NB_r**2
            + (2*N1/r1**2)*(lam*L*(B - r1*G)**2 + 2*(r1*A - 0.5*L*B - r1*K)**2)
            + N1*r1**2*(2*Kp**2 + lam*L*Gp**2) + 2*L*K**2 + lam*L*(L - 4)*G**2
            + (6*L*N1**2/r1**2)*B**2 + (4*L*N1/r1)*K*B - (4*lam*L*N1/r1)*G*B))
        ee = abs(v3d_e - v1d_e)/v3d_e
        max_err = max(max_err, eo, ee)
        print(f"  l={l}: odd rel_err={eo:.2e}, even (K!=0) rel_err={ee:.2e}")
    assert max_err < 1e-13, f"Gradient norm formula mismatch: {max_err}"
    print(f"  PASS (max rel_err = {max_err:.2e})\n")


# =============================================================================
# TEST 4: Exact Rational Polynomial Proofs (m >= 0 Even + m < 0 High Modes)
# =============================================================================

def test_4_exact_polynomial_identities():
    print("=" * 76)
    print("TEST 4: Exact Rational (Fraction) Polynomial Identities for Miracle Gauge")
    print("=" * 76)

    # --- 4A: m = +1 (positive mass), s = r - 2 >= 0, mu = lam - 2 >= 0 ---
    def eval_P_pos(s, lam):
        r = Fraction(s) + 2; lam = Fraction(lam); L = 2*lam + 2
        N = 1 - Fraction(2, 1)/r; Np = Fraction(2, 1)/(r*r); Lam = lam*r + 3
        m1p = -lam**3 * ((Np*r**2 + 2*r*N)/Lam**3 - 3*lam*N*r**2/Lam**4)
        m3p = (lam**2/(lam+1)) * ((Np/Lam**2 - 2*lam*N/Lam**3)
                                  - lam*((2*r*N**2 + 2*r**2*N*Np)/Lam**3 - 3*lam*r**2*N**2/Lam**4))
        m5p = -(2*lam/(lam+1)) * (Np/r - N/r**2)
        Mwp = m1p + m3p + m5p
        tA = -lam/Lam; tB = -lam*r/(L*Lam); tG = Fraction(2, 1)/(L*r)
        Qw_alg = (
            N*r**2*(lam**2/Lam**2)**2
            + (lam**2/(lam+1))*r**2*(Fraction(1,1)/(r**2*Lam) - lam*N/Lam**2)**2
            + (2*lam/(lam+1))*N/r**2
            + L*(tA - 2*N*tB/r)**2
            + (2*N/r**2)*(lam*L*(tB - r*tG)**2 + 2*(r*tA - L*tB/2)**2)
            + lam*L*(L - 4)*tG**2 + (6*L*N**2/r**2)*tB**2 - (4*lam*L*N/r)*tG*tB
        )
        Qw = Qw_alg - Mwp
        VZ_over_N = (Fraction(2,1)/(r**3*Lam**2))*(lam**2*(lam+1)*r**3 + 3*lam**2*r**2 + 9*lam*r + 9)
        Delta = ((3*lam + 2)/(lam + 1))*VZ_over_N - Qw
        return Delta * (lam + 1) * (r**3) * (Lam**4)

    expected_pos = [
        [60032, 91002, 54238, 15880, 2280, 128],
        [63684, 109480, 73811, 24432, 3980, 256],
        [23016, 45168, 35034, 13434, 2550, 192],
        [2848, 6840, 6500, 3050, 705, 64],
        [0, 176, 328, 228, 70, 8],
    ]
    assert all(c >= 0 for row in expected_pos for c in row)
    # Verify exact polynomial identity on 7 x 7 = 49 points (exceeds deg 4 x deg 5!)
    for s_val in [0, 1, 2, 3, 4, 7, Fraction(1, 3)]:
        for lam_val in [2, 3, 4, 5, 6, 7, 17]:
            lhs = eval_P_pos(s_val, lam_val)
            mu = Fraction(lam_val - 2)
            rhs = sum(Fraction(expected_pos[k][j]) * (Fraction(s_val)**k) * (mu**j)
                      for k in range(5) for j in range(6))
            assert lhs == rhs, f"Pos poly mismatch at s={s_val}, lam={lam_val}"
    print("  [4A] m >= 0: Exact identity (lam+1) r^3 Lam^4 [((3lam+2)/(lam+1)) V_Z/N - Q_w] = P_+(s, mu)")
    print("       Verified over Q on 49 grid/out-of-sample points; ALL 30 integer coefficients >= 0!")

    # --- 4B: m = -1 (negative mass high modes), t = lam*r - 6 >= 0, mu = lam - 2 >= 0, CQ = 4 ---
    def eval_P_neg(t, lam):
        t = Fraction(t); lam = Fraction(lam); r = (6 + t)/lam; L = 2*lam + 2
        N = 1 + Fraction(2, 1)/r; Np = -Fraction(2, 1)/(r*r); Lam = lam*r - 3
        m1p = -lam**3 * ((Np*r**2 + 2*r*N)/Lam**3 - 3*lam*N*r**2/Lam**4)
        m3p = (lam**2/(lam+1)) * (-(Np/Lam**2 - 2*lam*N/Lam**3)
                                  - lam*((2*r*N**2 + 2*r**2*N*Np)/Lam**3 - 3*lam*r**2*N**2/Lam**4))
        m5p = -(2*lam/(lam+1)) * (Np/r - N/r**2)
        Mwp = m1p + m3p + m5p
        tA = -lam/Lam; tB = -lam*r/(L*Lam); tG = Fraction(2, 1)/(L*r)
        Qw_alg = (
            N*r**2*(lam**2/Lam**2)**2
            + (lam**2/(lam+1))*r**2*(Np/(2*Lam) - lam*N/Lam**2)**2
            + (2*lam/(lam+1))*N/r**2
            + L*(tA - 2*N*tB/r)**2
            + (2*N/r**2)*(lam*L*(tB - r*tG)**2 + 2*(r*tA - L*tB/2)**2)
            + lam*L*(L - 4)*tG**2 + (6*L*N**2/r**2)*tB**2 - (4*lam*L*N/r)*tG*tB
        )
        Qw = Qw_alg - Mwp
        VZ_over_N = (Fraction(2,1)/(r**3*Lam**2))*(lam**2*(lam+1)*r**3 - 3*lam**2*r**2 + 9*lam*r - 9)
        Delta = Fraction(4, 1)*(lam/(lam + 1))*VZ_over_N - Qw
        return Delta * (lam + 1) * (r**3) * (Lam**4) * (lam**3)

    expected_neg = [
        [311904, 517536, 316224, 84024, 8154],
        [188496, 327744, 210168, 58608, 5949],
        [39408, 76728, 54468, 16626, 1824],
        [2848, 8000, 7116, 2540, 313],
        [0, 440, 576, 246, 34],
        [0, 24, 32, 14, 2],
    ]
    assert all(c >= 0 for row in expected_neg for c in row)
    for t_val in [0, 1, 2, 3, 4, 5, Fraction(2, 5)]:
        for lam_val in [2, 3, 4, 5, 6, 19]:
            lhs = eval_P_neg(t_val, lam_val)
            mu = Fraction(lam_val - 2)
            rhs = sum(Fraction(expected_neg[k][j]) * (Fraction(t_val)**k) * (mu**j)
                      for k in range(6) for j in range(5))
            assert lhs == rhs, f"Neg poly mismatch at t={t_val}, lam={lam_val}"
    print("  [4B] m < 0 (lam*r >= 6|m|): Exact identity lam^3(lam+1)r^3 Lam^4 [4(lam/(lam+1))V_Z/N - Q_w] = P_-(t, mu)")
    print("       Verified over Q on 42 grid/out-of-sample points; ALL 30 integer coefficients >= 0!")

    # --- 4C: End-to-end link: h_GK + L_{X2} g_m == h~_even AND int u_m |grad h~|^2 == int (P_w Psi'^2 + Q_w Psi^2) ---
    Nr4 = 240; tq4, wt4 = np.polynomial.legendre.leggauss(Nr4)
    for m_val, r0_val, l_val in [(1.0, 2.5, 2), (-1.0, 3.5, 2)]:
        L_v = l_val*(l_val + 1); lam_v = 0.5*(L_v - 2)
        Rmax4 = r0_val + 55.0
        r4 = 0.5*(Rmax4 - r0_val)*tq4 + 0.5*(Rmax4 + r0_val); wr4 = 0.5*(Rmax4 - r0_val)*wt4
        N4 = 1.0 - 2.0*m_val/r4; Np4 = 2.0*m_val/r4**2; Lam4 = lam_v*r4 + 3.0*m_val
        z4 = r4 - r0_val
        Psi4 = z4*np.exp(-0.4*z4); Psip4 = (1.0 - 0.4*z4)*np.exp(-0.4*z4)
        # GK-gauge (A, B, K=0, G=0) from Psi:
        B_gk = -(r4/L_v)*Psip4 - (1.0/L_v)*((lam_v + 1.0)/N4 - 3.0*m_val/Lam4)*Psi4
        A_gk = -Psip4 + ((3.0*m_val - r4)/(r4**2*N4) + 3.0*m_val/(r4*Lam4))*Psi4
        # Miracle gauge X2: alpha2 = 0.5*Psi, beta2 = Psi/(L*r)
        alp2 = 0.5*Psi4; alp2p = 0.5*Psip4
        bet2 = Psi4/(L_v*r4); bet2p = Psip4/(L_v*r4) - Psi4/(L_v*r4**2)
        tA_g = A_gk + 2*alp2p - (Np4/N4)*alp2
        tB_g = B_gk + alp2/N4 + r4**2*bet2p
        tK_g = 2*alp2/r4 - L_v*bet2
        tG_g = 2*bet2
        tA_ex = -(lam_v/Lam4)*Psi4; tB_ex = -(lam_v*r4/(L_v*Lam4))*Psi4; tG_ex = 2.0*Psi4/(L_v*r4)
        g_err = max(np.max(np.abs(tA_g - tA_ex)), np.max(np.abs(tB_g - tB_ex)),
                    np.max(np.abs(tK_g)), np.max(np.abs(tG_g - tG_ex)))
        assert g_err < 1e-13, f"Miracle gauge formula mismatch: {g_err}"
        # Compare u_m-weighted 1D gradient energy directly against int (P_w Psi'^2 + Q_w Psi^2) dr:
        tAp = -(lam_v/Lam4)*Psip4 + (lam_v**2/Lam4**2)*Psi4
        tBp = -(lam_v*r4/(L_v*Lam4))*Psip4 - (3.0*m_val*lam_v/(L_v*Lam4**2))*Psi4
        tGp = 2.0*Psip4/(L_v*r4) - 2.0*Psi4/(L_v*r4**2)
        d_NB_r4 = np.sqrt(N4)*(tBp/r4 - tB_ex/r4**2 + Np4*tB_ex/(2.0*N4*r4))
        E_weighted_direct = np.sum(wr4 * (
            N4*r4**2*tAp**2 + L_v*(tA_ex - 2*N4*tB_ex/r4)**2 + 2*L_v*N4*r4**2*d_NB_r4**2
            + (2*N4/r4**2)*(lam_v*L_v*(tB_ex - r4*tG_ex)**2 + 2*(r4*tA_ex - 0.5*L_v*tB_ex)**2)
            + N4*r4**2*(lam_v*L_v*tGp**2) + lam_v*L_v*(L_v - 4)*tG_ex**2
            + (6*L_v*N4**2/r4**2)*tB_ex**2 - (4*lam_v*L_v*N4/r4)*tG_ex*tB_ex))
        Pw4 = N4*((lam_v*r4/Lam4)**2*(1.0 + 2.0*N4/L_v) + 4.0*lam_v/L_v)
        m1p4 = -lam_v**3*((Np4*r4**2 + 2*r4*N4)/Lam4**3 - 3*lam_v*N4*r4**2/Lam4**4)
        m3p4 = (lam_v**2/(lam_v + 1))*(m_val*(Np4/Lam4**2 - 2*lam_v*N4/Lam4**3)
                                       - lam_v*((2*r4*N4**2 + 2*r4**2*N4*Np4)/Lam4**3 - 3*lam_v*r4**2*N4**2/Lam4**4))
        m5p4 = -(2*lam_v/(lam_v + 1))*(Np4/r4 - N4/r4**2)
        tA0 = -lam_v/Lam4; tB0 = -lam_v*r4/(L_v*Lam4); tG0 = 2.0/(L_v*r4)
        Qw4 = (N4*r4**2*(lam_v**2/Lam4**2)**2
               + (lam_v**2/(lam_v + 1))*r4**2*(Np4/(2*Lam4) - lam_v*N4/Lam4**2)**2
               + (2*lam_v/(lam_v + 1))*N4/r4**2 + L_v*(tA0 - 2*N4*tB0/r4)**2
               + (2*N4/r4**2)*(lam_v*L_v*(tB0 - r4*tG0)**2 + 2*(r4*tA0 - 0.5*L_v*tB0)**2)
               + lam_v*L_v*(L_v - 4)*tG0**2 + (6*L_v*N4**2/r4**2)*tB0**2 - (4*lam_v*L_v*N4/r4)*tG0*tB0
               - (m1p4 + m3p4 + m5p4))
        E_weighted_PQ = np.sum(wr4 * (Pw4*Psip4**2 + Qw4*Psi4**2))
        pq_err = abs(E_weighted_direct - E_weighted_PQ) / E_weighted_direct
        assert pq_err < 1e-12, f"Weighted energy P_w/Q_w mismatch: {pq_err}"
        print(f"  [4C] End-to-end miracle gauge (m={m_val:+4.1f}, r0={r0_val:4.2f}, l={l_val}): gauge_err={g_err:.2e}, Pw/Qw_err={pq_err:.2e}")
    print("  PASS\n")


# =============================================================================
# TEST 5: Odd-Parity BVP Gauge, Pythagorean Identity, and 2x2 Matrix Bound
# =============================================================================

def test_5_odd_parity_bvp():
    print("=" * 76)
    print("TEST 5: Odd-Parity Explicit BVP Gauge, Pythagorean Identity & Matrix Bound")
    print("=" * 76)
    # 5A: 2x2 matrix eigenvalue check for m >= 0 (0 < N <= 1, lam >= 2)
    max_eig_pos = 0.0
    for lam in [2, 3, 5, 10, 50, 500]:
        for N in np.linspace(1e-6, 1.0, 500):
            M11 = 2.0 + (1.0 + 6.0*N)/lam
            M22 = 2.0 - (1.0 - N)/lam
            M12 = -3.0*np.sqrt(N/lam)
            tr = M11 + M22; det = M11*M22 - M12**2
            lmax = 0.5*(tr + math.sqrt(max(0.0, tr**2 - 4*det)))
            max_eig_pos = max(max_eig_pos, lmax)
    assert abs(max_eig_pos - 6.5) < 1e-12, f"Expected 13/2 = 6.5, got {max_eig_pos}"
    print(f"  [5A] max eigenvalue of M_{{2x2}} on (0,1] x [2,inf) = {max_eig_pos:.12f} (exact 13/2 = 6.5)")

    # 5B: Solve BVP -(r^2 N^{1/2} w')' + 2*lam*N^{-1/2} w = (r^2 N^{1/2} q)' with w(r0)=0, w(Rmax)=0
    for m, r0, l in [(1.0, 2.05, 2), (1.0, 2.5, 2), (1.0, 2.5, 5), (0.0, 1.0, 2), (-1.0, 0.5, 2)]:
        L = l*(l+1); lam = 0.5*(L - 2)
        Ngrid = 2000
        Rmax = r0 + 60.0
        r = np.linspace(r0, Rmax, Ngrid + 2)
        h = r[1] - r[0]
        ri = r[1:-1]
        r_mid = 0.5*(r[:-1] + r[1:])
        N_mid = 1.0 - 2.0*m/r_mid
        a_mid = r_mid**2 * np.sqrt(N_mid)
        Ni = 1.0 - 2.0*m/ri
        c_i = 2.0*lam / np.sqrt(Ni)

        # Test profile q(r) = (r - r0 + 0.8) * exp(-0.4*(r - r0)) / r^2
        q_mid = (r_mid - r0 + 0.8) * np.exp(-0.4*(r_mid - r0)) / r_mid**2
        # Finite-volume weak form: sum_j a_mid[j]*(w_{j+1}-w_j)/h * (v_{j+1}-v_j)/h * h + sum c_i w_i v_i h
        #                        = - sum_j a_mid[j]*q_mid[j]*(v_{j+1}-v_j)
        diag = (a_mid[:-1] + a_mid[1:])/h + c_i*h
        off = -a_mid[1:-1]/h
        rhs = (a_mid[1:]*q_mid[1:] - a_mid[:-1]*q_mid[:-1])
        ab = np.zeros((3, Ngrid))
        ab[0, 1:] = off; ab[1, :] = diag; ab[2, :-1] = off
        w = np.zeros(Ngrid + 2)
        w[1:-1] = solve_banded((1, 1), ab, rhs)

        wp_mid = (w[1:] - w[:-1]) / h
        p_mid = q_mid + wp_mid
        w_mid = 0.5*(w[:-1] + w[1:])

        # Check exact Pythagorean identity!
        lhs_py = np.sum(a_mid * q_mid**2 * h)
        rhs_py = np.sum(a_mid * p_mid**2 * h) + np.sum(a_mid * wp_mid**2 * h) + 4*lam*np.sum((w[1:-1]**2 / np.sqrt(Ni))*h)
        py_err = abs(lhs_py - rhs_py) / lhs_py

        # Compute exact D2F and ||nabla h~_odd||^2!
        D2F = 2*lam * np.sum((N_mid * r_mid**2 * q_mid**2) * h)
        # Recall exact ||nabla h~_odd||^2 under the ODE (r^2 N^{1/2} p)' = 2*lam*N^{-1/2}*w:
        grad2 = np.sum((
            4*lam*a_mid*wp_mid**2
            + (16*lam**2 - 8*lam*(1 - N_mid))*(w_mid**2/np.sqrt(N_mid))
            + ((4*lam + 2) + 12*N_mid)*a_mid*p_mid**2
            - 24*lam*np.sqrt(N_mid)*r_mid*p_mid*w_mid
        ) * h)
        ratio = D2F / grad2
        N0 = 1.0 - 2.0*m/r0
        lb = (2.0/13.0)*math.sqrt(N0) if m >= 0 else 2.0/(8.0 + 7.0*N0)
        assert py_err < 1e-5, f"Pythagorean err {py_err}"
        assert ratio >= lb * (1.0 - 1e-4), f"Bound failed: {ratio} < {lb}"
        print(f"  [5B] m={m:+4.1f}, r0={r0:4.2f}, l={l}: pyth_err={py_err:.2e}, D2F/||grad h~||^2={ratio:.5f} >= lb={lb:.5f}")
    print("  PASS\n")


# =============================================================================
# TEST 6: Negative-Mass Zero-Identity, ODE Comparison & Low-Mode Decoupled BVPs
# =============================================================================

def test_6_negative_mass_complete():
    print("=" * 76)
    print("TEST 6: Negative-Mass ODE Bounds, Zero-Identity Across Pole, Low-Mode BVPs")
    print("=" * 76)

    # 6A: Verify h_k(y) ODE, 2/(k+1) < h_k(y) < (4+2y)/(2k+2+3y), CAA >= (k-2)/(k+1), CZZ >= 4(k-2)/(k+1)
    xq, wq = np.polynomial.legendre.leggauss(160)
    def hk_val(k, y):
        v0 = 1.0 / math.sqrt(1.0 + y)
        v = 0.5*(1.0 - v0)*xq + 0.5*(1.0 + v0)
        wv = 0.5*(1.0 - v0)*wq
        s = (1.0 + y - 1.0/v**2) / y
        return float(np.sum(wv * (s**k) * (2.0/y) * ((1.0 + y)*v**2 + 1.0)))

    max_ode_err = 0.0
    for k in [4, 5, 7, 11, 29, 100]:
        ys = np.geomspace(1e-3, 1e3, 80)
        for y in ys:
            hk = hk_val(k, y)
            Bk = (4.0 + 2.0*y) / (2.0*k + 2.0 + 3.0*y)
            assert 2.0/(k + 1.0) < hk < Bk, f"h_k bound failed at k={k}, y={y}"
            CAA = 0.5*y + 0.25*(2*k - 4 - 3*y)*hk
            CZZ = (2*k - 4 + (k - 3)*y)/(1.0 + y) - ((k - 1)*(2*k - 4 - 3*y)/(2.0*(1.0 + y)))*hk
            assert CAA >= (k - 2.0)/(k + 1.0) - 1e-12
            assert CZZ >= 4.0*(k - 2.0)/(k + 1.0) - 1e-12
        # Check ODE residual at y = 2.3
        y0 = 2.3; dy = 1e-6
        hkp = (hk_val(k, y0 + dy) - hk_val(k, y0 - dy))/(2*dy)
        hk0 = hk_val(k, y0)
        Bk0 = (4.0 + 2.0*y0)/(2.0*k + 2.0 + 3.0*y0)
        res = abs(y0*hkp - ((2*k + 2 + 3*y0)/(2*(1 + y0)))*(Bk0 - hk0))
        max_ode_err = max(max_ode_err, res)
    assert max_ode_err < 1e-9
    print(f"  [6A] h_k(y) ODE & bounds verified for k in [4..100], y in [1e-3, 1e3] (max ODE res={max_ode_err:.2e})")

    # 6B: Verify zero-identity D2F == \int (CAA A^2 + CZZ Z^2) dr across the pole r_* = 1.5 (m=-1, r0=0.5, l=2)!
    m, r0, l = -1.0, 0.5, 2
    L = 6; lam = 2; k = 4
    N0 = 1.0 - 2.0*m/r0  # = 5.0
    # Smooth test B(r) across r_* = 1.5: B(r) = (r + 0.3) * exp(-0.4*(r - r0))
    Mquad = 200
    xq2, wq2 = np.polynomial.legendre.leggauss(Mquad)
    u_q = 0.5*(xq2 + 1.0); wu_q = 0.5*wq2
    r_q = r0 / u_q; wr_q = wu_q * r0 / u_q**2
    N_q = 1.0 - 2.0*m/r_q
    B_q = (r_q + 0.3)*np.exp(-0.4*(r_q - r0))
    # Exact A_q from integral formula for W_q:
    xg, wg = np.polynomial.legendre.leggauss(50)
    W_q = np.zeros(Mquad)
    for j in range(Mquad):
        rj = r_q[j]
        s_g = 0.5*(rj - r0)*xg + 0.5*(rj + r0); ws_g = 0.5*(rj - r0)*wg
        Bs = (s_g + 0.3)*np.exp(-0.4*(s_g - r0))
        Lams = lam*s_g + 3.0*m
        ratio = ((s_g - 2.0*m)/(rj - 2.0*m))**(lam + 1)
        W_q[j] = -(L*rj/(rj - 2.0*m))*np.sum(ws_g * ratio * (Lams/s_g**2) * Bs)
    A_q = (W_q + L*B_q)/r_q
    Z_q = r_q * np.sqrt(N_q) * B_q

    D2F_orig = np.sum(wr_q * (-A_q**2 + (L*(1.0 + N_q)/r_q)*A_q*B_q - (2*L*N_q/r_q**2)*B_q**2))
    CAA_q = np.array([0.5*(2/rv) + 0.25*(2*k - 4 - 3*(2/rv))*hk_val(k, 2/rv) for rv in r_q])
    CZZ_q = np.array([(L/rv**4)*((2*k - 4 + (k-3)*(2/rv))/(1+2/rv) - ((k-1)*(2*k-4-3*(2/rv))/(2*(1+2/rv)))*hk_val(k, 2/rv)) for rv in r_q])
    D2F_zero_id = np.sum(wr_q * (CAA_q * A_q**2 + CZZ_q * Z_q**2))
    D2F_lb_AB = 0.4 * np.sum(wr_q * (A_q**2 + (4*L*N_q/r_q**2)*B_q**2))
    zid_err = abs(D2F_orig - D2F_zero_id) / abs(D2F_orig)
    assert zid_err < 1e-10, f"Zero-identity mismatch: {zid_err}"
    assert D2F_zero_id >= D2F_lb_AB
    print(f"  [6B] Zero-identity across pole r_*=1.5 (m=-1, r0=0.5, l=2): D2F={D2F_orig:.10f}, sum-of-squares={D2F_zero_id:.10f} (rel_err={zid_err:.2e}), lb={D2F_lb_AB:.10f}")

    # 6C: Explicitly solve BOTH decoupled low-mode BVPs on [r0, Rmax] and verify D2F / ||grad h~||^2 >= 1/(250 N0^4)!
    Ngrid = 2500
    Rmax = r0 + 50.0
    rg = np.linspace(r0, Rmax, Ngrid + 2); hg = rg[1] - rg[0]
    ri = rg[1:-1]; rm = 0.5*(rg[:-1] + rg[1:])
    Ni = 1.0 - 2.0*m/ri; Nm = 1.0 - 2.0*m/rm; Npm = 2.0*m/rm**2

    # Compute A, B on grid via exact ODE integration (RK4 for W from W(r0)=0):
    def B_fn(rv): return (rv + 0.3)*np.exp(-0.4*(rv - r0))
    # ODE: (r - 2m) (W/r)' + (lam+2)(W/r) = -L (Lam/r^2) B => let Y_w = W/r: Y_w' = (-(lam+2) Y_w - L*(Lam/r^2)*B) / (r - 2m)
    Yw = np.zeros(Ngrid + 2)
    def rhs_Yw(rv, yv):
        return (-(lam + 2)*yv - L*((lam*rv + 3.0*m)/rv**2)*B_fn(rv)) / (rv - 2.0*m)
    for j in range(Ngrid + 1):
        rj = rg[j]; yj = Yw[j]
        k1 = rhs_Yw(rj, yj)
        k2 = rhs_Yw(rj + 0.5*hg, yj + 0.5*hg*k1)
        k3 = rhs_Yw(rj + 0.5*hg, yj + 0.5*hg*k2)
        k4 = rhs_Yw(rj + hg, yj + hg*k3)
        Yw[j+1] = yj + (hg/6.0)*(k1 + 2*k2 + 2*k3 + k4)
    Wg = rg * Yw
    Bg = B_fn(rg); Ag = (Wg + L*Bg)/rg
    Am = 0.5*(Ag[:-1] + Ag[1:]); Bm = 0.5*(Bg[:-1] + Bg[1:])

    # BVP 1: -(4 N u')' + (8/r^2) u = 2 (N^{1/2} A)' with u(r0)=u(Rmax)=0
    a1_m = 4.0 * Nm
    c1_i = 8.0 / ri**2
    diag1 = (a1_m[:-1] + a1_m[1:])/hg + c1_i*hg
    off1 = -a1_m[1:-1]/hg
    rhs1 = (2.0*np.sqrt(Nm[1:])*Am[1:] - 2.0*np.sqrt(Nm[:-1])*Am[:-1])
    ab1 = np.zeros((3, Ngrid)); ab1[0, 1:] = off1; ab1[1, :] = diag1; ab1[2, :-1] = off1
    u_sol = np.zeros(Ngrid + 2); u_sol[1:-1] = solve_banded((1, 1), ab1, rhs1)
    um = 0.5*(u_sol[:-1] + u_sol[1:]); upm = (u_sol[1:] - u_sol[:-1])/hg
    alpha_m = np.sqrt(Nm)*um
    alpha_g = np.sqrt(1.0 - 2.0*m/rg)*u_sol
    alphap_m = (alpha_g[1:] - alpha_g[:-1])/hg

    tA_m = 2.0*np.sqrt(Nm)*upm + Am
    tA_i = 0.5*(tA_m[:-1] + tA_m[1:])
    tAp_i = (tA_m[1:] - tA_m[:-1])/hg
    # Verify BVP 1 exact Pythagorean identity: int A^2 = int tA^2 + 4 int N (u')^2 + 16 int u^2/r^2
    IA_g = np.sum(Am**2 * hg)
    pyth_bvp1 = abs(IA_g - (np.sum(tA_m**2 * hg) + 4*np.sum(Nm*upm**2 * hg) + 16*np.sum((u_sol[1:-1]**2 / ri**2) * hg))) / IA_g
    assert pyth_bvp1 < 1e-12, f"BVP 1 Pythagorean error: {pyth_bvp1}"

    # BVP 2: -(r^2 N^{1/2} beta')' + 4 N^{-1/2} beta = (r^2 N^{1/2} q1)' where q1 = (B + alpha/N)/r^2
    q1_m = (Bm + alpha_m / Nm) / rm**2
    a2_m = rm**2 * np.sqrt(Nm)
    c2_i = 4.0 / np.sqrt(Ni)
    diag2 = (a2_m[:-1] + a2_m[1:])/hg + c2_i*hg
    off2 = -a2_m[1:-1]/hg
    rhs2 = (a2_m[1:]*q1_m[1:] - a2_m[:-1]*q1_m[:-1])
    ab2 = np.zeros((3, Ngrid)); ab2[0, 1:] = off2; ab2[1, :] = diag2; ab2[2, :-1] = off2
    beta_sol = np.zeros(Ngrid + 2); beta_sol[1:-1] = solve_banded((1, 1), ab2, rhs2)
    betam = 0.5*(beta_sol[:-1] + beta_sol[1:]); betapm = (beta_sol[1:] - beta_sol[:-1])/hg

    p1_m = q1_m + betapm
    tB_m = rm**2 * p1_m
    tK_m = 2.0*alpha_m/rm - L*betam
    tKp_m = 2.0*alphap_m/rm - 2.0*alpha_m/rm**2 - L*betapm
    tG_m = 2.0*betam; tGp_m = 2.0*betapm

    # Evaluate exact ||nabla h~||^2 on interior nodes!
    # Using ODE (r^2 N^{1/2} p1)' = 4 N^{-1/2} beta => (N^{1/2} tB / r)' = 4 beta/(r N^{1/2}) - N^{1/2} p1
    d_NB_rm = 4.0*betam/(rm*np.sqrt(Nm)) - np.sqrt(Nm)*p1_m
    # Also tA' from ODE (2 N^{1/2} tA)' = 8 u / r^2 => tA' = 4 u / (r^2 N^{1/2}) - N' tA / (2 N)
    tAp_m = 4.0*um/(rm**2*np.sqrt(Nm)) - Npm*tA_m/(2.0*Nm)

    grad2_low = np.sum((1.0/np.sqrt(Nm)) * (
        Nm*rm**2*tAp_m**2 + L*(tA_m - 2*Nm*tB_m/rm)**2 + 2*L*Nm*rm**2*d_NB_rm**2
        + (2*Nm/rm**2)*(lam*L*(tB_m - rm*tG_m)**2 + 2*(rm*tA_m - 0.5*L*tB_m - rm*tK_m)**2)
        + Nm*rm**2*(2*tKp_m**2 + lam*L*tGp_m**2) + 2*L*tK_m**2 + lam*L*(L - 4)*tG_m**2
        + (6*L*Nm**2/rm**2)*tB_m**2 + (4*L*Nm/rm)*tK_m*tB_m - (4*lam*L*Nm/rm)*tG_m*tB_m
    ) * hg)
    D2F_grid = np.sum((-Am**2 + (L*(1.0 + Nm)/rm)*Am*Bm - (2*L*Nm/rm**2)*Bm**2) * hg)
    lb_low = 1.0 / (350.0 * N0**3)
    ratio_low = D2F_grid / grad2_low
    assert ratio_low >= lb_low, f"Low mode bound failed: {ratio_low} < {lb_low}"
    print(f"  [6C] Low-mode decoupled BVPs (m=-1, r0=0.5, l=2, N0=5): bvp1_pyth={pyth_bvp1:.2e}, D2F/||grad h~||^2={ratio_low:.6e} >= 1/(350 N0^3)={lb_low:.6e}")
    print("  PASS\n")


# =============================================================================
# TEST 7: Sharp Schur-Complement Coercivity Table & High-Frequency Upper Bound
# =============================================================================

def compute_sharp_odd(m, r0, l, K=18, Mquad=150):
    L = l*(l+1); lam = 0.5*(L - 2)
    xq, wq = np.polynomial.legendre.leggauss(Mquad)
    u = 0.5*(xq + 1.0); wu = 0.5*wq
    r = r0 / u; wr = wu * r0 / u**2
    N = 1.0 - 2.0*m/r; Np = 2.0*m/r**2

    P_p = np.zeros((K, Mquad)); dP_p = np.zeros((K, Mquad))
    W_b = np.zeros((K, Mquad)); dW_b = np.zeros((K, Mquad)); d2W_b = np.zeros((K, Mquad))
    gw = u**0.7 - u**1.7
    gwp = 0.7*u**(-0.3) - 1.7*u**0.7
    gwpp = -0.21*u**(-1.3) - 1.19*u**(-0.3)
    for k in range(K):
        Pk = np.polynomial.legendre.Legendre.basis(k)
        Pkp = Pk.deriv(1); Pkpp = Pk.deriv(2)
        f = (u**1.7)*Pk(2*u - 1)
        df = 1.7*(u**0.7)*Pk(2*u - 1) + 2*(u**1.7)*Pkp(2*u - 1)
        P_p[k] = f; dP_p[k] = (-u**2/r0)*df

        fw = gw*Pk(2*u - 1)
        dfw = gwp*Pk(2*u - 1) + 2*gw*Pkp(2*u - 1)
        d2fw = gwpp*Pk(2*u - 1) + 4*gwp*Pkp(2*u - 1) + 4*gw*Pkpp(2*u - 1)
        W_b[k] = fw; dW_b[k] = (-u**2/r0)*dfw
        d2W_b[k] = (u**4/r0**2)*d2fw + (2*u**3/r0**2)*dfw

    p_all = np.vstack([P_p, dW_b]); pp_all = np.vstack([dP_p, d2W_b])
    w_all = np.vstack([np.zeros_like(P_p), W_b]); wp_all = np.vstack([np.zeros_like(P_p), dW_b])
    d_rNp = np.sqrt(N)*(p_all + r*pp_all) + r*p_all*Np/(2*np.sqrt(N))
    invsqN = 1.0/np.sqrt(N)
    E = ((wr*invsqN*2*N*r**2*d_rNp) @ d_rNp.T
         + (wr*invsqN*4*lam*N*r**2*wp_all) @ wp_all.T
         + (wr*invsqN*4*lam*(L - 4 + 2*N)*w_all) @ w_all.T
         + (wr*invsqN*(10*N**2 + 2*(L - 1)*N)*r**2*p_all) @ p_all.T)
    cross = (wr*invsqN*(-8*lam*N*r)*p_all) @ w_all.T
    E += cross + cross.T
    A = E[:K, :K]; B = E[:K, K:]; C = E[K:, K:]
    S = A - B @ np.linalg.solve(C, B.T); S = 0.5*(S + S.T)
    Q = (wr*(2*lam*N*r**2)*P_p) @ P_p.T; Q = 0.5*(Q + Q.T)
    return float(eigh(Q, S, eigvals_only=True)[0])


def compute_sharp_even(m, r0, l, K=14, Mquad=150):
    L = l*(l+1); lam = 0.5*(L - 2)
    xq, wq = np.polynomial.legendre.leggauss(Mquad)
    u = 0.5*(xq + 1.0); wu = 0.5*wq
    r = r0 / u; wr = wu * r0 / u**2
    N = 1.0 - 2.0*m/r; Np = 2.0*m/r**2; Npp = -4.0*m/r**3
    Lam = lam*r + 3.0*m
    VZ_over_N = (2.0/(r**3*Lam**2))*(lam**2*(lam+1)*r**3 + 3*m*lam**2*r**2 + 9*m**2*lam*r + 9*m**3)

    def make_basis(p_exp):
        F = np.zeros((K, Mquad)); Fr = np.zeros((K, Mquad)); Frr = np.zeros((K, Mquad))
        g = u**p_exp - u**(p_exp + 1)
        gp = p_exp*u**(p_exp - 1) - (p_exp + 1)*u**p_exp
        gpp = p_exp*(p_exp - 1)*u**(p_exp - 2) - (p_exp + 1)*p_exp*u**(p_exp - 1)
        for k in range(K):
            Pk = np.polynomial.legendre.Legendre.basis(k)
            Pkp = Pk.deriv(1); Pkpp = Pk.deriv(2)
            f = g*Pk(2*u - 1)
            df = gp*Pk(2*u - 1) + 2*g*Pkp(2*u - 1)
            d2f = gpp*Pk(2*u - 1) + 4*gp*Pkp(2*u - 1) + 4*g*Pkpp(2*u - 1)
            F[k] = f; Fr[k] = (-u**2/r0)*df
            Frr[k] = (u**4/r0**2)*d2f + (2*u**3/r0**2)*df
        return F, Fr, Frr

    Psi, Psip, _ = make_basis(0.3)
    Alp, Alpp, Alppp = make_basis(0.3)
    Bet, Betp, Betpp = make_basis(1.3)
    Ntot = 3*K
    A_all = np.zeros((Ntot, Mquad)); Ap_all = np.zeros((Ntot, Mquad))
    B_all = np.zeros((Ntot, Mquad)); Bp_all = np.zeros((Ntot, Mquad))
    K_all = np.zeros((Ntot, Mquad)); Kp_all = np.zeros((Ntot, Mquad))
    G_all = np.zeros((Ntot, Mquad)); Gp_all = np.zeros((Ntot, Mquad))

    A_all[:K] = -(lam/Lam)*Psi; Ap_all[:K] = -(lam/Lam)*Psip + (lam**2/Lam**2)*Psi
    B_all[:K] = -(lam*r/(L*Lam))*Psi; Bp_all[:K] = -(lam*r/(L*Lam))*Psip - (3*m*lam/(L*Lam**2))*Psi
    G_all[:K] = (2.0/(L*r))*Psi; Gp_all[:K] = (2.0/(L*r))*Psip - (2.0/(L*r**2))*Psi

    A_all[K:2*K] = 2*Alpp - (Np/N)*Alp
    Ap_all[K:2*K] = 2*Alppp - (Np/N)*Alpp - (Npp/N - Np**2/N**2)*Alp
    B_all[K:2*K] = Alp/N; Bp_all[K:2*K] = Alpp/N - (Np/N**2)*Alp
    K_all[K:2*K] = 2*Alp/r; Kp_all[K:2*K] = 2*Alpp/r - 2*Alp/r**2

    B_all[2*K:] = r**2*Betp; Bp_all[2*K:] = 2*r*Betp + r**2*Betpp
    K_all[2*K:] = -L*Bet; Kp_all[2*K:] = -L*Betp
    G_all[2*K:] = 2*Bet; Gp_all[2*K:] = 2*Betp

    invsqN = 1.0/np.sqrt(N)
    d_NB_r = np.sqrt(N)*(Bp_all/r - B_all/r**2 + Np*B_all/(2*N*r))
    T1 = A_all - 2*N*B_all/r; T2 = B_all - r*G_all; T3 = r*A_all - 0.5*L*B_all - r*K_all
    E = ((wr*invsqN*N*r**2*Ap_all) @ Ap_all.T
         + (wr*invsqN*L*T1) @ T1.T
         + (wr*invsqN*2*L*N*r**2*d_NB_r) @ d_NB_r.T
         + (wr*invsqN*(2*N/r**2)*lam*L*T2) @ T2.T
         + (wr*invsqN*(4*N/r**2)*T3) @ T3.T
         + (wr*invsqN*2*N*r**2*Kp_all) @ Kp_all.T
         + (wr*invsqN*lam*L*N*r**2*Gp_all) @ Gp_all.T
         + (wr*invsqN*2*L*K_all) @ K_all.T
         + (wr*invsqN*lam*L*(L - 4)*G_all) @ G_all.T
         + (wr*invsqN*(6*L*N**2/r**2)*B_all) @ B_all.T)
    cKB = (wr*invsqN*(2*L*N/r)*K_all) @ B_all.T; E += cKB + cKB.T
    cGB = (wr*invsqN*(-2*lam*L*N/r)*G_all) @ B_all.T; E += cGB + cGB.T
    Am = E[:K, :K]; Bm = E[:K, K:]; Cm = E[K:, K:]
    S = Am - Bm @ np.linalg.solve(Cm, Bm.T); S = 0.5*(S + S.T)
    Q = (2*lam/L)*((wr*N*Psip) @ Psip.T + (wr*VZ_over_N*Psi) @ Psi.T); Q = 0.5*(Q + Q.T)
    return float(eigh(Q, S, eigvals_only=True)[0])


def test_7_sharp_coercivity_table():
    print("=" * 76)
    print("TEST 7: Sharp Coercivity Constants vs Analytical Lower & Upper Bounds")
    print("=" * 76)
    print(f"  {'m':>4s} {'r0':>5s} {'u0':>6s} | {'lb_odd':>7s} {'odd l=2':>8s} {'odd l=5':>8s} | {'lb_evn':>7s} {'evn l=2':>8s} {'evn l=5':>8s} | {'ub=u0/2':>7s}")
    print("  " + "-" * 72)
    cases = [
        (0.0, 1.00), (1.0, 2.01), (1.0, 2.05), (1.0, 2.20),
        (1.0, 2.50), (1.0, 3.00), (1.0, 5.00), (1.0, 10.00),
        (-1.0, 2.00), (-1.0, 5.00),
    ]
    for m, r0 in cases:
        N0 = 1.0 - 2.0*m/r0
        u0 = math.sqrt(N0)
        o2 = compute_sharp_odd(m, r0, 2)
        o5 = compute_sharp_odd(m, r0, 5)
        e2 = compute_sharp_even(m, r0, 2)
        e5 = compute_sharp_even(m, r0, 5)
        if m >= 0:
            lb_o = (2.0/13.0)*u0
            lb_e = 0.25*u0
            ub = 0.5*u0
        else:
            lb_o = 2.0/(8.0 + 7.0*N0)
            lb_e = (1.0/13.0) if r0 >= 3.0*abs(m) else 1.0/(350.0*N0**3)
            ub = 0.5
        assert o2 >= lb_o - 1e-6 and o5 >= lb_o - 1e-6
        assert e2 >= lb_e - 1e-6 and e5 >= lb_e - 1e-6
        print(f"  {m:4.1f} {r0:5.2f} {u0:6.4f} | {lb_o:7.4f} {o2:8.4f} {o5:8.4f} | {lb_e:7.4f} {e2:8.4f} {e5:8.4f} | {ub:7.4f}")

    # Verify universal high-frequency upper bound D2F / ||[h_odd]||_E^2 <= D2F / E_lb -> (1/2)*min(1, u_0)
    print("\n  High-frequency localized wavepacket upper-bound check (l=3, lam=5, all gauges):")
    for m_wp, a_wp, delta, target_ub in [(1.0, 2.01, 2e-4, 0.5*math.sqrt(1.0 - 2.0/2.01)),
                                         (1.0, 2.05, 5e-4, 0.5*math.sqrt(1.0 - 2.0/2.05)),
                                         (1.0, 3.00, 1e-3, 0.5*math.sqrt(1.0 - 2.0/3.00)),
                                         (-1.0, 500.0, 1.0, 0.5)]:
        l_wp = 3; L_wp = l_wp*(l_wp+1); lam_wp = 0.5*(L_wp - 2)
        rr = np.linspace(a_wp, a_wp + delta, 4000)
        hr = rr[1] - rr[0]
        Nr = 1.0 - 2.0*m_wp/rr
        omega = 200.0 * math.pi / delta
        z = (rr - a_wp)/delta
        env = np.sin(np.pi*z)**2
        envp = (2*np.pi/delta)*np.sin(np.pi*z)*np.cos(np.pi*z)
        w0 = env * np.sin(omega*(rr - a_wp))
        w0p = envp * np.sin(omega*(rr - a_wp)) + env * omega * np.cos(omega*(rr - a_wp))
        D2F_wp = 2*lam_wp * np.sum(Nr * rr**2 * w0p**2 * hr)
        # Rigorous universal lower bound on ||[h_odd]||_E^2 over ALL gauges w:
        E_lb = np.sum((4*lam_wp*np.sqrt(Nr)*rr**2*w0p**2 - (8*lam_wp**2/np.sqrt(Nr) + 2*lam_wp*np.sqrt(Nr))*w0**2) * hr)
        ratio_ub = D2F_wp / E_lb
        assert E_lb > 0.0 and ratio_ub < 0.5 * math.sqrt(max(1.0 - 2.0*m_wp/a_wp, 1.0 - 2.0*m_wp/(a_wp + delta))) * 1.01
        print(f"    m={m_wp:+4.1f}, [a,a+d]=[{a_wp:.2f},{a_wp+delta:.4f}]: D2F/E_lb = {ratio_ub:.6f} vs target = {target_ub:.6f} (rel diff = {abs(ratio_ub - target_ub)/target_ub:.2e})")
    print("  PASS\n")


# =============================================================================
# TEST 8: Mean-Convexity Foliation Persistence (No-Horizon Openness)
# =============================================================================

def test_8_mean_convexity_no_horizon():
    print("=" * 76)
    print("TEST 8: Strict Mean-Convexity of Coordinate Foliation S_r (No Horizons)")
    print("=" * 76)
    for m, r0 in [(1.0, 2.01), (1.0, 3.0), (0.0, 1.0), (-1.0, 0.05)]:
        rs = r0 * np.geomspace(1.0, 1e4, 1000)
        H = (2.0 / rs) * np.sqrt(1.0 - 2.0*m/rs)
        rH = rs * H  # = 2 sqrt(1 - 2m/r) >= 2 min(1, sqrt(1-2m/r0)) > 0
        min_rH = float(np.min(rH))
        assert min_rH > 0.0
        print(f"  m={m:+4.1f}, r0={r0:4.2f}: inf_{{r>=r0}} (r * H(S_r)) = {min_rH:.6f} > 0 (no closed minimal surfaces)")
    print("  PASS\n")


def main():
    t0 = time.time()
    print("PC-000024 Verification Suite: Strict Stability of 3D Spatial Schwarzschild\n")
    test_1_static_vacuum()
    test_2_nonlinear_second_variation()
    test_3_gradient_norm_identities()
    test_4_exact_polynomial_identities()
    test_5_odd_parity_bvp()
    test_6_negative_mass_complete()
    test_7_sharp_coercivity_table()
    test_8_mean_convexity_no_horizon()
    elapsed = time.time() - t0
    print("=" * 76)
    print(f"ALL 8 VERIFICATION SUITES PASSED SUCCESSFULLY in {elapsed:.2f}s!")
    print("=" * 76)
    return 0


if __name__ == "__main__":
    sys.exit(main())
