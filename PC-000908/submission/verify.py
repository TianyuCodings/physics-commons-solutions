#!/usr/bin/env python3
"""
Self-contained verification script for PC-908:
Universal Magnetotransport Bounds, Exact All-Orders-in-B Collapse, and
Realistic Cuprate 2D-YSYK Audit for Local-Self-Energy Strange Metals.

Dependencies: Python 3 standard library, numpy, scipy ONLY (no numba, no network, no external files).
"""

from collections import defaultdict
from fractions import Fraction
import math
import time
import numpy as np
from scipy import integrate, optimize, signal, special


# =============================================================================
# SECTION 1: THEOREM 1 — BOSONIC THERMAL-KERNEL IDENTITY, KARAMATA MAJORIZATION,
#            EXACT RATIONAL BERNSTEIN-SIMPLEX PROOF OF C_NB <= 1/14, & MODELS
# =============================================================================

def verify_theorem_1():
    print("=" * 78)
    print("SECTION 1: THEOREM 1 — BOSONIC THERMAL-KERNEL & MAJORIZATION BOUNDS")
    print("=" * 78)

    # 1A. Verify exact kernel identity K(x, y) / K(x, 0) = 1 / (1 - tanh^2(x/2) tanh^2(y/2))
    max_ker_err = 0.0
    for x in [1e-3, 0.05, 0.2, 0.7, 1.5, 3.0, 6.0, 12.0]:
        for y in [-8.0, -2.5, -0.4, 0.0, 0.4, 2.5, 8.0]:
            nB = 1.0 / np.expm1(x)
            f_m = 1.0 / (np.exp(np.clip(x - y, -500, 500)) + 1.0)
            f_p = 1.0 / (np.exp(np.clip(x + y, -500, 500)) + 1.0)
            K_xy = 2.0 * nB + f_m + f_p
            K_x0 = 2.0 / np.sinh(x)
            lhs = K_xy / K_x0
            rhs = 1.0 / (1.0 - (np.tanh(0.5 * x) ** 2) * (np.tanh(0.5 * y) ** 2))
            max_ker_err = max(max_ker_err, abs(lhs - rhs) / abs(rhs))
    print(f"[1A] Exact kernel identity max relative error: {max_ker_err:.3e}")
    assert max_ker_err < 1e-13

    # 1B. Verify exact closed-form Karamata majorization upper bounds at a = 1 (f_0(u) = 1 - u^2)
    #     I_k(1) = (2k)!! / (2k+1)!! = 2^{2k} (k!)^2 / (2k+1)!
    #     Ratio U_k = I_k(1) / I_1(1)^k = (3/2)^k * (2k)!! / (2k+1)!!
    ug, wg = np.polynomial.legendre.leggauss(128)
    ug = 0.5 * (ug + 1.0)
    wg = 0.5 * wg
    f0 = 1.0 - ug**2
    for k in range(1, 6):
        Ik_num = float(np.dot(wg, f0**k))
        Ik_exact = (2**(2*k) * math.factorial(k)**2) / math.factorial(2*k + 1)
        assert abs(Ik_num - Ik_exact) < 1e-14
        Uk = Fraction(3, 2)**k * Fraction(2**(2*k) * math.factorial(k)**2, math.factorial(2*k + 1))
        print(f"[1B] Sharp upper bound k={k}: I_{k}(1)={Fraction(2**(2*k)*math.factorial(k)**2, math.factorial(2*k+1))}, "
              f"max(I_{k}/I_1^{k}) = {Uk} = {float(Uk):.10f}")
    assert Fraction(3, 2)**2 * Fraction(8, 15) == Fraction(6, 5)
    assert Fraction(3, 2)**3 * Fraction(16, 35) == Fraction(54, 35)
    assert Fraction(3, 2)**4 * Fraction(128, 315) == Fraction(72, 35)

    # 1C. Exact arbitrary-precision rational proof of C_NB[nu] = I_3 I_1 / I_2^2 - 1 <= 1/14
    #     for ALL concave non-increasing non-negative functions f(v) of v = u^2 on [0, 1]
    #     (hence ALL causal local electron-boson measures nu on [0, 1]).
    #     By Choquet representation f(v) = int psi_s(u)/(1-s^2) dmu(s),
    #     15 I_2[f]^2 - 14 I_3[f] I_1[f] >= 0 follows from non-negativity of the
    #     symmetrized 4-linear kernel M(a,b,c,d) on the simplex 0 <= a <= b <= c <= d <= 1.
    def p_add(A, B, scale=Fraction(1)):
        R = defaultdict(Fraction, A)
        for m, c in B.items():
            R[m] += c * scale
            if R[m] == 0:
                del R[m]
        return dict(R)

    def p_mul(A, B):
        R = defaultdict(Fraction)
        for m1, c1 in A.items():
            for m2, c2 in B.items():
                m = tuple(x + y for x, y in zip(m1, m2))
                R[m] += c1 * c2
        return {m: c for m, c in R.items() if c != 0}

    def p_pow(A, k):
        dim = len(next(iter(A)))
        R = {(0,) * dim: Fraction(1)}
        for _ in range(k):
            R = p_mul(R, A)
        return R

    def var4(idx):
        m = [0, 0, 0, 0]
        m[idx] = 1
        return {tuple(m): Fraction(1)}

    ONE4 = {(0, 0, 0, 0): Fraction(1)}

    def I1_p(ix):
        x = var4(ix)
        return p_add({(0, 0, 0, 0): Fraction(2, 3)}, p_pow(x, 3), Fraction(-2, 3))

    def I2_p(ix, iy):
        x, y = var4(ix), var4(iy)
        res = {(0, 0, 0, 0): Fraction(8, 15)}
        res = p_add(res, p_mul(p_pow(x, 3), p_add(ONE4, p_pow(y, 2), Fraction(-1))), Fraction(-2, 3))
        res = p_add(res, p_pow(y, 3), Fraction(-2, 3))
        res = p_add(res, p_pow(y, 5), Fraction(2, 15))
        return res

    def I3_p(ix, iy, iz):
        x, y, z = var4(ix), var4(iy), var4(iz)
        om_y2 = p_add(ONE4, p_pow(y, 2), Fraction(-1))
        om_z2 = p_add(ONE4, p_pow(z, 2), Fraction(-1))
        p1 = p_add(p_add(y, p_pow(y, 3), Fraction(-1, 3)), p_pow(x, 3), Fraction(-2, 3))
        p1 = p_mul(p1, p_mul(om_y2, om_z2))

        def F2(v):
            return p_add(p_add(v, p_pow(v, 3), Fraction(-2, 3)), p_pow(v, 5), Fraction(1, 5))

        p2 = p_mul(p_add(F2(z), F2(y), Fraction(-1)), om_z2)
        p3 = {(0, 0, 0, 0): Fraction(16, 35)}
        p3 = p_add(p3, z, Fraction(-1))
        p3 = p_add(p3, p_pow(z, 3), Fraction(1))
        p3 = p_add(p3, p_pow(z, 5), Fraction(-3, 5))
        p3 = p_add(p3, p_pow(z, 7), Fraction(1, 7))
        return p_add(p_add(p1, p2), p3)

    # Cross-check exact rational polynomials against numerical quadrature at (0.2, 0.4, 0.7)
    def eval4(P, vals):
        return sum(float(c) * (vals[0]**m[0]) * (vals[1]**m[1]) * (vals[2]**m[2]) * (vals[3]**m[3])
                   for m, c in P.items())

    psi_u = lambda u, s: min(1.0 - s**2, 1.0 - u**2)
    v1_q = integrate.quad(lambda u: psi_u(u, 0.2), 0.0, 1.0, points=[0.2])[0]
    v2_q = integrate.quad(lambda u: psi_u(u, 0.2) * psi_u(u, 0.4), 0.0, 1.0, points=[0.2, 0.4])[0]
    v3_q = integrate.quad(lambda u: psi_u(u, 0.2) * psi_u(u, 0.4) * psi_u(u, 0.7), 0.0, 1.0, points=[0.2, 0.4, 0.7])[0]
    assert abs(eval4(I1_p(0), [0.2, 0.4, 0.7, 0.9]) - v1_q) < 1e-14
    assert abs(eval4(I2_p(0, 1), [0.2, 0.4, 0.7, 0.9]) - v2_q) < 1e-14
    assert abs(eval4(I3_p(0, 1, 2), [0.2, 0.4, 0.7, 0.9]) - v3_q) < 1e-14

    M = p_add(p_add(p_mul(I2_p(0, 1), I2_p(2, 3)), p_mul(I2_p(0, 2), I2_p(1, 3))),
              p_mul(I2_p(0, 3), I2_p(1, 2)))
    M = p_add({}, M, Fraction(5))
    T3 = p_add(p_add(p_mul(I3_p(0, 1, 2), I1_p(3)), p_mul(I3_p(0, 1, 3), I1_p(2))),
               p_add(p_mul(I3_p(0, 2, 3), I1_p(1)), p_mul(I3_p(1, 2, 3), I1_p(0))))
    M = p_add(M, T3, Fraction(-7, 2))
    deg = max(sum(m) for m in M)

    def var5(idx):
        m = [0, 0, 0, 0, 0]
        m[idx] = 1
        return {tuple(m): Fraction(1)}

    A5 = var5(0)
    B5 = p_add(A5, var5(1))
    C5 = p_add(B5, var5(2))
    D5 = p_add(C5, var5(3))
    S5 = p_add(D5, var5(4))
    Ap = [p_pow(A5, k) for k in range(deg + 1)]
    Bp = [p_pow(B5, k) for k in range(deg + 1)]
    Cp = [p_pow(C5, k) for k in range(deg + 1)]
    Dp = [p_pow(D5, k) for k in range(deg + 1)]
    Sp = [p_pow(S5, k) for k in range(deg + 1)]

    M_bary = {}
    for m, c in M.items():
        k = sum(m)
        term = p_mul(p_mul(p_mul(Ap[m[0]], Bp[m[1]]), p_mul(Cp[m[2]], Dp[m[3]])), Sp[deg - k])
        M_bary = p_add(M_bary, term, c)

    neg_coeffs = [c for c in M_bary.values() if c < 0]
    min_pos = min(M_bary.values())
    assert len(neg_coeffs) == 0 and M_bary.get((0, 0, 0, 0, deg), Fraction(0)) == 0
    print(f"[1C] Exact rational Bernstein-simplex proof of C_NB <= 1/14 (deg={deg}): "
          f"{len(M_bary)} nonzero terms, {len(neg_coeffs)} negative, min positive coeff = {min_pos}")

    # 1D. Canonical physical models table + pure conformal SYK_4 concavity/Stieltjes check
    print("\n[1D] Exact Transport Moments & High-Field Saturation Ratios Across Canonical Models:")
    print(f"  {'Model':34s} | {'I1':>8s} | {'rH=I2/I1^2':>10s} | {'C_NB':>9s} | {'I3/I1^3':>9s} | {'I_{-1}':>8s} | {'rho_sat':>9s}")
    print("  " + "-" * 98)

    def eval_y_model(name, g_y):
        w = lambda y: 1.0 / (4.0 * np.cosh(0.5 * y) ** 2)
        I1 = integrate.quad(lambda y: w(y) / g_y(y), -50.0, 50.0, epsabs=1e-13, epsrel=1e-12)[0]
        I2 = integrate.quad(lambda y: w(y) / g_y(y) ** 2, -50.0, 50.0, epsabs=1e-13, epsrel=1e-12)[0]
        I3 = integrate.quad(lambda y: w(y) / g_y(y) ** 3, -50.0, 50.0, epsabs=1e-13, epsrel=1e-12)[0]
        Im1 = integrate.quad(lambda y: w(y) * g_y(y), -50.0, 50.0, epsabs=1e-13, epsrel=1e-12)[0]
        rH = I2 / I1**2
        CNB = I3 * I1 / I2**2 - 1.0
        K3 = I3 / I1**3
        rsat = I1 * Im1
        assert 2.0 / 3.0 - 1e-12 <= I1 <= 1.0 + 1e-12
        assert 1.0 - 1e-12 <= rH <= 1.2 + 1e-12
        assert -1e-12 <= CNB <= 1.0 / 14.0 + 1e-12
        assert 1.0 - 1e-12 <= K3 <= 54.0 / 35.0 + 1e-12
        print(f"  {name:34s} | {I1:8.6f} | {rH:10.6f} | {CNB:9.6f} | {K3:9.6f} | {Im1:8.6f} | {rsat:9.6f}")
        return I1, rH, CNB, K3, Im1, rsat

    eval_y_model("Elastic / classical (a=0)", lambda y: 1.0)
    g0_syk = float(np.real(special.gamma(0.75) / special.gamma(0.25)))
    eval_y_model("Conformal SYK_4 (Delta=1/4)",
                 lambda y: float(np.real(special.gamma(0.75 - 1j*y/(2*np.pi)) /
                                         special.gamma(0.25 - 1j*y/(2*np.pi)))) / g0_syk)
    fl_stats = eval_y_model("Fermi liquid (1 + y^2/pi^2)", lambda y: 1.0 + y**2 / np.pi**2)
    assert abs(fl_stats[0] - np.pi**2 / 12.0) < 1e-10
    assert abs(fl_stats[5] - np.pi**2 / 9.0) < 1e-10
    eval_y_model("Underdamped YSYK (Kleger-Boyack)", lambda y: np.log(3.0 + 2.0 * np.cosh(y)) / np.log(5.0))

    # Overdamped z=2 YSYK critical boson B(xT) propto arctan(x / r_mb):
    v = ug**2
    x_pts = np.linspace(1e-6, 40.0, 4000)
    dx = x_pts[1] - x_pts[0]
    tx2 = np.tanh(0.5 * x_pts) ** 2
    for r_mb in [2.0, 0.5, 0.2, 0.05]:
        wt_x = np.arctan(x_pts / r_mb) * (2.0 / np.sinh(x_pts)) * dx
        wt_x /= np.sum(wt_x)
        g_u = (1.0 / (1.0 - np.outer(v, tx2))) @ wt_x
        f_u = 1.0 / g_u
        I1 = float(np.dot(wg, f_u))
        I2 = float(np.dot(wg, f_u**2))
        I3 = float(np.dot(wg, f_u**3))
        Im1 = float(np.dot(wg, g_u))
        rH = I2 / I1**2
        CNB = I3 * I1 / I2**2 - 1.0
        K3 = I3 / I1**3
        rsat = I1 * Im1
        assert 2.0 / 3.0 <= I1 <= 1.0 and 1.0 <= rH <= 1.2 and 0.0 <= CNB <= 1.0 / 14.0
        print(f"  {f'Overdamped z=2 YSYK (r={r_mb:.2f})':34s} | {I1:8.6f} | {rH:10.6f} | {CNB:9.6f} | {K3:9.6f} | {Im1:8.6f} | {rsat:9.6f}")

    # Extremal high-energy Einstein boson (a -> 1):
    print(f"  {'Einstein high-E limit (a->1)':34s} | {2/3:8.6f} | {6/5:10.6f} | {1/14:9.6f} | {54/35:9.6f} | {'div':>8s} | {'div':>9s}")

    # Direct check of conformal SYK_4 concavity in v = u^2 and positive Stieltjes measure via NNLS
    u_test = np.linspace(0.01, 0.99, 250)
    v_test = u_test**2
    y_test = 2.0 * np.arctanh(u_test)
    g_syk = np.real(special.gamma(0.75 - 1j*y_test/(2*np.pi)) / special.gamma(0.25 - 1j*y_test/(2*np.pi))) / g0_syk
    f_syk = 1.0 / g_syk
    d1 = np.diff(f_syk) / np.diff(v_test)
    d2 = np.diff(d1) / np.diff(0.5 * (v_test[:-1] + v_test[1:]))
    assert np.max(d1) < 0.0 and np.max(d2) < 0.0
    a_nnls = np.linspace(0.0, 0.9999, 200)
    w_nnls, _ = optimize.nnls(1.0 / (1.0 - np.outer(v_test, a_nnls)), g_syk)
    nnls_err = float(np.max(np.abs((1.0 / (1.0 - np.outer(v_test, a_nnls))) @ w_nnls - g_syk)))
    print(f"[1E] Pure conformal SYK_4 (non-flat DOS): strictly decreasing & concave in v=u^2 "
          f"(max d2f/dv2={np.max(d2):.4f}), Stieltjes NNLS max err={nnls_err:.2e}")
    assert nnls_err < 1e-4


# =============================================================================
# SECTION 2: THEOREM 2 — EXACT 2D STOKES HALL IDENTITY & ALL-T NO-GO BOUND
# =============================================================================

def build_band_tables(t=1.0, tp=0.0, tpp=0.0, Nk=800, nE=600, nE_fast=120):
    k = np.linspace(0.0, np.pi, Nk, endpoint=False) + 0.5 * np.pi / Nk
    kx, ky = np.meshgrid(k, k, indexing='ij')
    cx, sx = np.cos(kx), np.sin(kx)
    cy, sy = np.cos(ky), np.sin(ky)
    c2x, s2x = np.cos(2.0 * kx), np.sin(2.0 * kx)
    c2y, s2y = np.cos(2.0 * ky), np.sin(2.0 * ky)

    eps = -2.0 * t * (cx + cy) - 4.0 * tp * cx * cy - 2.0 * tpp * (c2x + c2y)
    vx = 2.0 * t * sx + 4.0 * tp * sx * cy + 4.0 * tpp * s2x
    vy = 2.0 * t * sy + 4.0 * tp * cx * sy + 4.0 * tpp * s2y
    exx = 2.0 * t * cx + 4.0 * tp * cx * cy + 8.0 * tpp * c2x
    eyy = 2.0 * t * cy + 4.0 * tp * cx * cy + 8.0 * tpp * c2y
    exy = -4.0 * tp * sx * sy
    detH = exx * eyy - exy**2

    e_gam = -4.0 * t - 4.0 * tp - 4.0 * tpp
    e_M = 4.0 * t - 4.0 * tp - 4.0 * tpp
    e_X = 4.0 * tp - 4.0 * tpp
    emin_ex = min(float(np.min(eps)) - 1e-6, e_gam)
    emax_ex = max(float(np.max(eps)) + 1e-6, e_M)

    edges = np.linspace(emin_ex, emax_ex, nE + 1)
    dE = edges[1] - edges[0]
    E_grid = 0.5 * (edges[:-1] + edges[1:])

    eps_flat = eps.ravel()
    vx2_flat = (0.5 * (vx**2 + vy**2)).ravel()
    detH_flat = detH.ravel()
    hall_flat = (2.0 * vx * vy * exy - vx**2 * eyy - vy**2 * exx).ravel()
    Ntot = eps_flat.size

    idx = np.clip(np.floor((eps_flat - emin_ex) / dE).astype(np.int64), 0, nE - 1)
    N0 = np.bincount(idx, minlength=nE) / (Ntot * dE)
    Phi0 = np.bincount(idx, weights=vx2_flat, minlength=nE) / (Ntot * dE)
    Phi1_dir = (np.pi**2 / 3.0) * np.bincount(idx, weights=hall_flat, minlength=nE) / (Ntot * dE)

    detH_bin = np.bincount(idx, weights=detH_flat, minlength=nE) / Ntot
    cum_detH = np.cumsum(detH_bin) - 0.5 * detH_bin
    Phi1_stokes = -(2.0 * np.pi**2 / 3.0) * cum_detH

    # Exact total BZ integral of det(D^2 eps) must vanish identically by periodicity:
    bz_detH_mean = float(np.mean(detH_flat))

    inv_m_gam = abs(2.0 * t + 4.0 * tp + 8.0 * tpp)
    inv_m_M = abs(-2.0 * t + 4.0 * tp - 8.0 * tpp)
    M_band_edge = (2.0 * np.pi**2 / 3.0) * max(inv_m_gam, inv_m_M)
    interior = slice(2, nE - 2)
    M_band_num = float(np.max(np.abs(Phi1_stokes[interior]) / np.maximum(Phi0[interior], 1e-12)))
    M_band = max(M_band_edge, M_band_num)
    rel_stokes_err = float(np.linalg.norm(Phi1_dir - Phi1_stokes) / np.linalg.norm(Phi1_stokes))

    # Smooth Gaussian-broadened pointwise check of Stokes identity (eliminating bin noise):
    eta = 0.04
    test_Es = np.linspace(emin_ex + 0.5, emax_ex - 0.5, 9)
    max_pt_err = 0.0
    for Et in test_Es:
        d_g = np.exp(-0.5 * ((Et - eps_flat) / eta) ** 2) / (np.sqrt(2.0 * np.pi) * eta)
        th_g = 0.5 * special.erfc((eps_flat - Et) / (np.sqrt(2.0) * eta))
        p_dir = (np.pi**2 / 3.0) * float(np.mean(hall_flat * d_g))
        p_stk = -(2.0 * np.pi**2 / 3.0) * float(np.mean(detH_flat * th_g))
        max_pt_err = max(max_pt_err, abs(p_dir - p_stk))

    mid_mask = (E_grid > emin_ex + 0.3) & (E_grid < emax_ex - 0.3)
    E_mid = E_grid[mid_mask]
    P1_mid = Phi1_stokes[mid_mask]
    zc = np.where(np.diff(np.sign(P1_mid)) != 0)[0]
    i0 = zc[0]
    E0 = float(E_mid[i0] - P1_mid[i0] * (E_mid[i0+1] - E_mid[i0]) / (P1_mid[i0+1] - P1_mid[i0]))

    n_cum = np.cumsum(N0 * dE) - 0.5 * N0 * dE
    n_at_E0 = float(np.interp(E0, E_grid, n_cum))
    n_at_vHS = float(np.interp(e_X, E_grid, n_cum))

    step = max(1, nE // nE_fast)
    E_fast = E_grid.reshape(-1, step).mean(axis=1)
    w_N0_fast = (N0 * dE).reshape(-1, step).sum(axis=1)
    w_N0_fast /= w_N0_fast.sum()

    return {
        't': t, 'tp': tp, 'tpp': tpp, 'E': E_grid, 'dE': dE, 'emin': emin_ex, 'emax': emax_ex,
        'N0': N0, 'Phi0': Phi0, 'Phi1': Phi1_stokes, 'Phi1_dir': Phi1_dir,
        'E_fast': E_fast, 'w_N0_fast': w_N0_fast,
        'M_band': M_band, 'M_band_edge': M_band_edge, 'M_band_num': M_band_num,
        'rel_stokes_err': rel_stokes_err, 'max_pt_err': max_pt_err, 'bz_detH_mean': bz_detH_mean,
        'E0': E0, 'p0': 1.0 - 2.0 * n_at_E0,
        'E_vHS': e_X, 'p_vHS': 1.0 - 2.0 * n_at_vHS, 'n_cum': n_cum
    }


def verify_theorem_2():
    print("\n" + "=" * 78)
    print("SECTION 2: THEOREM 2 — EXACT 2D STOKES HALL IDENTITY & ALL-T NO-GO BOUND")
    print("=" * 78)
    b_sq = build_band_tables(1.0, 0.0, 0.0, Nk=600, nE=600)
    b_nd = build_band_tables(1.0, -0.1364, 0.0682, Nk=600, nE=600)
    b_bi = build_band_tables(1.0, -0.30, 0.0, Nk=600, nE=600)

    for name, b in [
        ("Square (t'=0, t''=0)", b_sq),
        ("Nd-LSCO (Grissonnanche 2021)", b_nd),
        ("Bi2212-like (t'=-0.30, t''=0)", b_bi),
    ]:
        assert abs(b['bz_detH_mean']) < 1e-12
        assert b['max_pt_err'] < 1e-5
        print(f"  {name:30s} | E_vHS={b['E_vHS']:+6.3f} (p_vHS={b['p_vHS']:+6.4f}) | "
              f"E0={b['E0']:+6.3f} (p0={b['p0']:+6.4f}) | M_band={b['M_band']:7.4f} (edge={b['M_band_edge']:7.4f}) | "
              f"Stokes_pt_err={b['max_pt_err']:.2e} | BZ_detH={abs(b['bz_detH_mean']):.1e}")

    # Verify exact parabolic-band Drude prefactors (g_s = 2, hbar = e = 1):
    # eps(k) = k^2 / (2m), mu = 1.0, m = 0.5, gamma = 0.1 => tau = 1/(2 gamma) = 5.0
    m = 0.5
    mu = 1.0
    gam = 0.1
    Phi0_par = mu / (2.0 * np.pi)
    Phi1_par = -np.pi * mu / (3.0 * m)
    sig_xx_kubo = 2.0 * np.pi * Phi0_par * (1.0 / (2.0 * np.pi * gam))
    sig_xy_kubo = 2.0 * Phi1_par * (3.0 / (8.0 * np.pi**2 * gam**2))
    n_tot = 2.0 * (m * mu / (2.0 * np.pi))
    tau = 1.0 / (2.0 * gam)
    sig_xx_drude = n_tot * tau / m
    sig_xy_drude = -sig_xx_drude * (tau / m)
    assert abs(sig_xx_kubo - sig_xx_drude) < 1e-14
    assert abs(sig_xy_kubo - sig_xy_drude) < 1e-14
    M_par = abs(Phi1_par) / Phi0_par
    cot_exact = abs(sig_xx_kubo / sig_xy_kubo)
    cot_bound = (np.pi**2 / M_par) * gam
    assert abs(cot_exact / cot_bound - 4.0 / 3.0) < 1e-14
    print(f"[2B] Parabolic Drude prefactor check (g_s=2): sig_xx={sig_xx_kubo:.6f} (Drude {sig_xx_drude:.6f}), "
          f"sig_xy/B={sig_xy_kubo:.6f} (Drude {sig_xy_drude:.6f}), cot/bound={cot_exact/cot_bound:.6f} (exact 4/3)")

    # Verify exact low-T disorder slope-ratio corollary for arbitrary finite Gamma_0 > 0:
    # gamma(w, T) = Gamma_0 + c_1 * T * g(w/T) with small T/Gamma_0 -> 0:
    Gamma0 = 1.0
    c1 = 0.5
    y_grid, wy_grid = np.polynomial.legendre.leggauss(200)
    y_pts = 25.0 * y_grid
    w_df = 25.0 * wy_grid / (4.0 * np.cosh(0.5 * y_pts) ** 2)
    g_y = np.log(3.0 + 2.0 * np.cosh(y_pts)) / np.log(5.0)
    for T_small in [1e-2, 1e-3, 1e-4]:
        gam_w = Gamma0 + c1 * T_small * g_y
        s_xx = float(np.dot(w_df, 1.0 / gam_w))
        s_xy = float(np.dot(w_df, 1.0 / gam_w**2))
        drho_rel = (1.0 / s_xx - Gamma0) / Gamma0
        dcot_rel = ((s_xx / s_xy) - Gamma0) / Gamma0
        ratio = dcot_rel / drho_rel
        print(f"[2C] Finite-disorder low-T slope-ratio check (T/Gamma0={T_small:.0e}): "
              f"(dcot/cot0)/(drho/rho0) = {ratio:.8f} (exact limit 1.00000000)")
        if T_small == 1e-4:
            assert abs(ratio - 1.0) < 1e-3

    return b_sq, b_nd, b_bi


# =============================================================================
# SECTION 3: THEOREM 3 — EXACT ALL-ORDERS-IN-B BASTIN-TO-FERMI-SURFACE COLLAPSE
#            & HIGH-FIELD MAGNETORESISTANCE SATURATION SANDWICH
# =============================================================================

def verify_theorem_3():
    print("\n" + "=" * 78)
    print("SECTION 3: THEOREM 3 — EXACT ALL-ORDERS-IN-B BASTIN COLLAPSE & MR SATURATION")
    print("=" * 78)

    # 3A. Numerically verify Guo et al. PRX 2024 Sec. II.F (eq:sigmaxy) double-frequency Bastin integral
    #     equals the exact Fermi-surface integral int (-f'(z)) wc / (wc^2 + 4 gamma(z)^2) dz
    #     across weak, intermediate, and high magnetic fields for TWO strongly causal self-energies
    #     with large Re Sigma^R (Z != 1) and particle-hole asymmetry!
    T = 1.0
    f_fd = lambda z: 1.0 / (np.exp(np.clip(z / T, -500, 500)) + 1.0)
    fp_fd = lambda z: -1.0 / (4.0 * T * np.cosh(np.clip(z / (2.0 * T), -300, 300))**2)

    def test_bastin_case(SigmaR, label, wc_list):
        for wc in wc_list:
            def integrate_u(u):
                L = 0.5 * u + 14.0 * T
                s, ws = np.polynomial.legendre.leggauss(180)
                s = L * s
                ws = L * ws
                z1 = s + 0.5 * u
                z2 = s - 0.5 * u
                Z1 = z1 - SigmaR(z1)
                Z2 = z2 - SigmaR(z2)
                E1, g1 = np.real(Z1), -np.imag(Z1)
                E2, g2 = np.real(Z2), -np.imag(Z2)
                K12 = (g1 + g2) / ((E1 - E2 - wc)**2 + (g1 + g2)**2)
                K21 = (g1 + g2) / ((E2 - E1 - wc)**2 + (g1 + g2)**2)
                return float(np.dot(ws, ((f_fd(z2) - f_fd(z1)) / u**2) * (K12 - K21)))

            u_pts = sorted(list(set([1e-5, 0.25 * wc, wc, 2.0 * wc, 6.0, 25.0, 120.0, 500.0])))
            val = sum(integrate.quad(integrate_u, a, b, epsabs=1e-9, epsrel=1e-7, limit=80)[0]
                      for a, b in zip(u_pts[:-1], u_pts[1:]))
            sig_bastin = -val / np.pi
            sig_fs = integrate.quad(lambda z: (-fp_fd(z)) * wc / (wc**2 + 4.0 * (-np.imag(SigmaR(z)))**2),
                                    -35.0 * T, 35.0 * T, epsabs=1e-12, epsrel=1e-11)[0]
            rel_err = abs(sig_bastin - sig_fs) / sig_fs
            print(f"  [3A] {label:32s} | wc={wc:4.1f} | FS={sig_fs:.7f} | Bastin={sig_bastin:.7f} | rel_err={rel_err:.2e}")
            assert rel_err < 1e-3

    # Causal self-energy 1: Z(0) = 1/(1 + 0.8/1.5) = 0.652, g(0)=0.2 -> g(inf)=1.0
    test_bastin_case(lambda z: -1j * 0.2 - 1j * 0.8 * z / (z + 1j * 1.5),
                     "Causal dispersive (Z=0.652)", [0.1, 0.5, 2.0, 10.0])
    # Causal self-energy 2: strongly particle-hole asymmetric causal Lorentzian
    test_bastin_case(lambda z: -1j * 0.3 + 2.0 / (z - 0.7 + 1j * 1.2),
                     "Asymmetric causal Lorentzian", [0.5, 3.0])

    # 3B. Exact All-Field Kohler Scaling & Two-Sided MR Sandwich 1 <= rho(B)/rho(0) <= I_1 I_{-1}
    print("\n[3B] All-Field Kohler Curve rho_xx(B,T)/rho_xx(0,T) vs X = wc/(2 gamma_0(T)):")
    y_grid, wy = np.polynomial.legendre.leggauss(240)
    # Transform y in [-35, 35] so int (-f'(y)) dy = 1 - 2e^{-35} = 1 to machine precision
    y_pts = 35.0 * y_grid
    w_pts = 35.0 * wy / (4.0 * np.cosh(0.5 * y_pts) ** 2)

    g_models = {
        "Underdamped YSYK (KB)": np.log(3.0 + 2.0 * np.cosh(y_pts)) / np.log(5.0),
        "Fermi liquid (1+y^2/pi^2)": 1.0 + y_pts**2 / np.pi**2,
        "Conformal SYK_4": np.real(special.gamma(0.75 - 1j*y_pts/(2*np.pi)) /
                                   special.gamma(0.25 - 1j*y_pts/(2*np.pi))) / float(np.real(special.gamma(0.75)/special.gamma(0.25))),
    }
    Xs = [0.0, 0.2, 0.5, 1.0, 2.0, 5.0, 20.0, 200.0]
    for name, g_arr in g_models.items():
        I1 = float(np.dot(w_pts, 1.0 / g_arr))
        I2 = float(np.dot(w_pts, 1.0 / g_arr**2))
        I3 = float(np.dot(w_pts, 1.0 / g_arr**3))
        Im1 = float(np.dot(w_pts, g_arr))
        rho_sat = I1 * Im1
        CNB = I3 * I1 / I2**2 - 1.0
        vals = []
        for X in Xs:
            A_X = float(np.dot(w_pts, g_arr / (g_arr**2 + X**2)))
            B_X = float(np.dot(w_pts, X / (g_arr**2 + X**2)))
            r_B = I1 * A_X / (A_X**2 + B_X**2)
            assert 1.0 - 1e-12 <= r_B <= rho_sat + 1e-12
            # Verify exact variance identity: rho(inf) - rho(B) = I1 * E[g |1 - v/c|^2]
            v_c = 1.0 / (g_arr - 1j * X)
            c_m = A_X + 1j * B_X
            var_id = I1 * float(np.dot(w_pts, g_arr * np.abs(1.0 - v_c / c_m)**2))
            assert abs((rho_sat - r_B) - var_id) < 1e-11
            vals.append(r_B)
        # Check low-X slope matches C_NB * tan^2(Theta_H):
        X_s = 1e-3
        A_s = float(np.dot(w_pts, g_arr / (g_arr**2 + X_s**2)))
        B_s = float(np.dot(w_pts, X_s / (g_arr**2 + X_s**2)))
        mr_s = I1 * A_s / (A_s**2 + B_s**2) - 1.0
        tan2_s = (B_s / A_s)**2
        assert abs(mr_s / tan2_s - CNB) < 1e-5
        print(f"  {name:26s} | X=1:{vals[3]:.5f}, X=5:{vals[5]:.5f}, X=200:{vals[7]:.5f} "
              f"| exact sat I1*I_{{-1}}={rho_sat:.6f} | low-B MR/tan^2={mr_s/tan2_s:.6f} (C_NB={CNB:.6f})")


# =============================================================================
# SECTION 4: SELF-CONSISTENT 2D-YSYK CUPRATE AUDIT & AHN ET AL. ENTROPY TEST
# =============================================================================

_BOSON_DOS_CACHE = {}


def get_boson_dos(J=1.0, nb=100):
    if (J, nb) not in _BOSON_DOS_CACHE:
        q1 = np.linspace(0.0, np.pi, 120, endpoint=False) + 0.5 * np.pi / 120
        qx, qy = np.meshgrid(q1, q1, indexing='ij')
        eb_flat = (2.0 * J * (2.0 - np.cos(qx) - np.cos(qy))).ravel()
        edges = np.linspace(0.0, 8.0 * J, nb + 1)
        deb = edges[1] - edges[0]
        Eb = 0.5 * (edges[:-1] + edges[1:])
        idx_b = np.clip(np.floor(eb_flat / deb).astype(np.int64), 0, nb - 1)
        w_Nb = np.bincount(idx_b, minlength=nb) / eb_flat.size
        _BOSON_DOS_CACHE[(J, nb)] = (Eb, w_Nb)
    return _BOSON_DOS_CACHE[(J, nb)]


def solve_ysyk_matsubara(band, T, gp, n_target, mb0_sq=None, mb_sq_fixed=None,
                         v=0.0, J=1.0, Nf=512, mu_init=None, tol=1e-6, max_iter=150,
                         compute_free_energy=False):
    E = band['E_fast']
    w_N0 = band['w_N0_fast']
    M = 2 * Nf
    j_tau = np.arange(M)
    n_fft = np.concatenate([np.arange(0, Nf), np.arange(-Nf, 0)])
    wn_fft = (2 * n_fft + 1) * np.pi * T
    Wm_fft = 2 * n_fft * np.pi * T

    f_fac_fwd = np.exp(-1j * np.pi * n_fft / M)
    f_fac_inv = np.exp(+1j * np.pi * n_fft / M)
    t_fac_fwd = np.exp(-1j * np.pi * (j_tau + 0.5) / M)
    t_fac_inv = np.exp(+1j * np.pi * (j_tau + 0.5) / M)
    inv_iwn = 1.0 / (1j * wn_fft)

    mu = float(np.interp(n_target, band['n_cum'], band['E'])) if mu_init is None else float(mu_init)
    Sigma = -0.15j * np.sign(wn_fft)
    Pi = np.zeros(M, dtype=np.float64)

    def eval_G_and_n(mu_val, Sig_pos):
        z = 1j * wn_fft[:Nf] + mu_val - Sig_pos
        inv_d = 1.0 / (z[:, None] - E[None, :])
        G_pos = inv_d @ w_N0
        z0 = 1j * wn_fft[:Nf] + mu_val
        inv_d0 = 1.0 / (z0[:, None] - E[None, :])
        G0_pos = inv_d0 @ w_N0
        f0 = 1.0 / (np.exp(np.clip((E - mu_val) / T, -500, 500)) + 1.0)
        n_val = float(np.dot(w_N0, f0)) + 2.0 * T * float(np.sum(np.real(G_pos - G0_pos)))
        dG_pos = -(inv_d**2) @ w_N0
        dG0_pos = -(inv_d0**2) @ w_N0
        dn_dmu = float(np.dot(w_N0, f0 * (1.0 - f0) / T)) + 2.0 * T * float(np.sum(np.real(dG_pos - dG0_pos)))
        return G_pos, n_val, max(dn_dmu, 1e-4)

    mix = 0.5
    diff = 1.0
    for it in range(max_iter):
        Sig_pos = Sigma[:Nf]
        G_pos, n_cur, dn_dmu = eval_G_and_n(mu, Sig_pos)
        dmu = np.clip((n_target - n_cur) / dn_dmu, -0.3, 0.3)
        mu += dmu
        if abs(dmu) > 1e-5:
            G_pos, n_cur, _ = eval_G_and_n(mu, Sig_pos)

        G_fft = np.concatenate([G_pos, np.conj(G_pos[::-1])])
        dG_fft = G_fft - inv_iwn
        G_tau = np.real(-0.5 + T * t_fac_fwd * np.fft.fft(dG_fft * f_fac_fwd))

        Pi_tau = 2.0 * (gp**2) * G_tau * G_tau[::-1]
        Pi_new = np.real((1.0 / T) * f_fac_inv * np.fft.ifft(Pi_tau))
        Pi = Pi_new.copy() if it == 0 else ((1.0 - mix) * Pi + mix * Pi_new)

        if mb_sq_fixed is not None:
            mb_sq_eff = mb_sq_fixed
            z_b = Wm_fft**2 + mb_sq_eff - (Pi - Pi[0])
        else:
            mb_sq_raw = float(mb0_sq - Pi[0])
            if it < 12 and mb_sq_raw < 1e-4:
                mb_sq_eff = 1e-4
                z_b = Wm_fft**2 + mb_sq_eff - (Pi - Pi[0])
            elif mb_sq_raw <= 1e-9:
                return {'converged': False, 'mb_sq': mb_sq_raw, 'mu': mu, 'Pi0': float(Pi[0])}
            else:
                mb_sq_eff = mb_sq_raw
                z_b = Wm_fft**2 + mb0_sq - Pi

        zp = z_b + 4.0 * J
        D_fft = (2.0 / (np.pi * zp)) * special.ellipk((4.0 * J / zp)**2)
        D_tau = np.real(T * np.fft.fft(D_fft * f_fac_fwd))

        Sig_tau = (gp**2) * G_tau * D_tau
        Sig_new = (1.0 / T) * f_fac_inv * np.fft.ifft(Sig_tau * t_fac_inv) + (v**2) * G_fft

        diff = float(max(np.max(np.abs(Sig_new - Sigma)), np.max(np.abs(Pi_new - Pi)), abs(n_cur - n_target)))
        Sigma = (1.0 - mix) * Sigma + mix * Sig_new
        if diff < tol and it >= 6:
            break

    mb0_use = (Pi[0] + mb_sq_fixed) if mb_sq_fixed is not None else mb0_sq
    F_LW = np.nan
    ward_err = np.nan
    if compute_free_energy:
        x_f = (E - mu) / T
        ln1pe = np.maximum(0.0, -x_f) + np.log1p(np.exp(-np.abs(x_f)))
        Omega0_f = -2.0 * T * float(np.dot(w_N0, ln1pe))
        z0 = 1j * wn_fft[:Nf, None] + mu - E[None, :]
        dOmega_f = -4.0 * T * float(np.sum(np.real(np.log(1.0 - Sigma[:Nf, None] / z0)) @ w_N0))

        q1 = np.linspace(0.0, np.pi, 24, endpoint=False) + 0.5 * np.pi / 24
        qx, qy = np.meshgrid(q1, q1, indexing='ij')
        eb_c = (2.0 * J * (2.0 - np.cos(qx) - np.cos(qy))).ravel()
        wb_bare = np.sqrt(mb0_use + eb_c)
        Omega0_b = float(np.mean(0.5 * wb_bare + T * np.log1p(-np.exp(-np.clip(wb_bare / T, 1e-12, 500)))))
        dOmega_b = 0.5 * T * float(np.mean(np.log(np.maximum(1e-14, 1.0 - Pi[0] / (mb0_use + eb_c)))))
        z0_bm = Wm_fft[1:Nf, None]**2 + mb0_use + eb_c[None, :]
        dOmega_b += T * float(np.sum(np.mean(np.log(np.maximum(1e-14, 1.0 - Pi[1:Nf, None] / z0_bm)), axis=1)))

        Tr_PiD = T * float(np.sum(Pi * D_fft))
        Tr_SigG = T * float(np.sum(np.real(Sigma * G_fft)))
        Tr_G2 = T * float(np.sum(np.real(G_fft * G_fft)))
        Omega_LW = Omega0_f + dOmega_f + Omega0_b + dOmega_b - 2.0 * Tr_SigG + (v**2) * Tr_G2
        F_LW = Omega_LW + 2.0 * mu * n_cur
        ward_err = abs(2.0 * (Tr_SigG - (v**2) * Tr_G2) + Tr_PiD)

    return {
        'converged': diff < tol, 'iters': it + 1, 'mu': mu,
        'mb_sq': float(mb_sq_eff), 'mb': float(np.sqrt(max(0.0, mb_sq_eff))),
        'Pi0': float(Pi[0]), 'mb0_sq': float(mb0_use), 'F_LW': F_LW, 'ward_err': ward_err
    }


def solve_ysyk_real_axis(band, T, gp, mu, mb_sq, v=0.0, J=1.0,
                         Nw=1536, w_max=15.0, SigR_init=None, tol=1e-5, max_iter=100):
    E = band['E_fast']
    w_N0 = band['w_N0_fast']
    Eb, w_Nb = get_boson_dos(J, nb=100)

    dw = 2.0 * w_max / Nw
    w = (np.arange(Nw) - Nw // 2) * dw
    idx0 = Nw // 2
    f_FD = 1.0 / (np.exp(np.clip(w / T, -500, 500)) + 1.0)
    dt = 2.0 * np.pi / (Nw * dw)

    causal_mask = np.zeros(Nw, dtype=np.float64)
    causal_mask[0] = 0.5
    causal_mask[1:Nw // 2] = 1.0

    def to_t(h_w):
        return (dw / (2.0 * np.pi)) * np.fft.fft(np.fft.ifftshift(h_w))

    def from_t_causal(R_t):
        return np.fft.fftshift((Nw * dt) * np.fft.ifft(R_t * causal_mask))

    eta = 1e-4
    SigR = (-0.1j * np.ones(Nw, dtype=np.complex128)) if SigR_init is None else SigR_init.copy()
    dPiR = np.zeros(Nw, dtype=np.complex128)
    nz = np.arange(Nw) != idx0
    x_b = w[nz] / (2.0 * T)
    coth_half = np.where(np.abs(x_b) < 20.0, 1.0 / np.tanh(np.where(np.abs(x_b) < 20.0, x_b, 1.0)), np.sign(x_b))
    b_fac_nz = 0.5 * (coth_half + 1.0)

    mix = 0.5
    diff = 1.0
    for it in range(max_iter):
        zf = w + 1j * eta + mu - SigR
        GR = (1.0 / (zf[:, None] - E[None, :])) @ w_N0
        AG = np.maximum(-np.imag(GR) / np.pi, 0.0)

        A_G_t = to_t(AG)
        a_G_t = to_t(f_FD * AG)
        g_pi_t = np.conj(a_G_t) * A_G_t - np.conj(A_G_t) * a_G_t
        PiR_new = from_t_causal(2.0 * (gp**2) * (2.0 * np.pi)**2 * 1j * g_pi_t)
        dPiR_new = PiR_new - np.real(PiR_new[idx0])
        dPiR = dPiR_new if it == 0 else ((1.0 - mix) * dPiR + mix * dPiR_new)

        zb = -(w + 1j * eta)**2 + mb_sq - dPiR
        DR = (1.0 / (zb[:, None] + Eb[None, :])) @ w_Nb
        BD = np.imag(DR) / np.pi

        BD_nB = np.empty_like(BD)
        BD_nB[nz] = BD[nz] * b_fac_nz
        BD_nB[idx0] = 0.5 * (BD[idx0 + 1] - BD[idx0 - 1]) / dw * T

        B_nB_t = to_t(BD_nB)
        B_t = to_t(BD)
        SigR_new = from_t_causal(-1j * (2.0 * np.pi)**2 * (gp**2) * (B_nB_t * A_G_t - B_t * a_G_t)) + (v**2) * GR

        diff = float(np.max(np.abs(SigR_new - SigR)))
        SigR = (1.0 - mix) * SigR + mix * SigR_new
        if diff < tol and it >= 4:
            break

    return {'converged': diff < tol, 'iters': it + 1, 'w': w, 'dw': dw, 'SigR': SigR}


def compute_kubo_refined(band, T, mu, w, dw, SigR):
    E = band['E']
    dE = band['dE']
    Phi0 = band['Phi0']
    Phi1 = band['Phi1']
    emin, emax = band['emin'], band['emax']

    df = 1.0 / (4.0 * T * np.cosh(np.clip(w / (2.0 * T), -300, 300))**2)
    mask = df > 1e-12
    wm = w[mask]
    dfm = df[mask]
    Sig_re = np.real(SigR[mask])
    gamma = np.maximum(-np.imag(SigR[mask]), 1e-12)

    center = wm + mu - Sig_re
    diff_E = center[:, None] - E[None, :]
    A = (gamma[:, None] / np.pi) / (diff_E**2 + gamma[:, None]**2)

    int_A2 = (A**2) @ (Phi0 * dE)
    int_A3 = (A**3) @ (Phi1 * dE)

    sig_xx = float(2.0 * np.pi * np.sum(dfm * int_A2) * dw)
    sig_xy_over_B = float(2.0 * np.sum(dfm * int_A3) * dw)
    rho_xx = 1.0 / sig_xx
    R_H = sig_xy_over_B / (sig_xx**2)
    cot_TH_B = sig_xx / sig_xy_over_B

    Sig_re_all = np.real(SigR)
    gamma_all = np.maximum(-np.imag(SigR), 1e-12)
    c_all = w + mu - Sig_re_all
    dist = np.maximum(0.0, np.maximum(emin - c_all, c_all - emax))
    gamma_eff = float(np.min(gamma_all + (dist**2) / gamma_all))
    gamma_0 = float(-np.imag(SigR[len(w)//2]))
    bound_cot = (np.pi**2 / band['M_band']) * gamma_eff
    bound_ratio = abs(cot_TH_B) / bound_cot
    assert bound_ratio >= 1.0 - 1e-6  # Theorem 2B must hold at EVERY T!

    in_band = (dist[mask] == 0.0) & (np.abs(wm) <= 5.0 * T)
    df_ib = dfm[in_band]
    norm_ib = float(np.sum(df_ib) * dw)
    gr = gamma[in_band] / gamma_0
    I1_s = float(np.sum(df_ib / gr) * dw) / norm_ib
    I2_s = float(np.sum(df_ib / gr**2) * dw) / norm_ib
    I3_s = float(np.sum(df_ib / gr**3) * dw) / norm_ib
    rH_s = I2_s / (I1_s**2)
    CNB_s = I3_s * I1_s / (I2_s**2) - 1.0

    return {
        'sig_xx': sig_xx, 'sig_xy_over_B': sig_xy_over_B,
        'rho_xx': rho_xx, 'R_H': R_H, 'cot_TH_B': cot_TH_B,
        'gamma_0': gamma_0, 'gamma_eff': gamma_eff,
        'bound_cot': bound_cot, 'bound_ratio': bound_ratio,
        'rH_spec': rH_s, 'CNB_spec': CNB_s
    }


def scan_ysyk(band, gp, n_target, v=0.0, Ts=None):
    if Ts is None:
        Ts = np.geomspace(0.025, 0.85, 8)
    rm_qcp = solve_ysyk_matsubara(band, T=0.015, gp=gp, n_target=n_target, mb_sq_fixed=1e-4, v=v, Nf=512)
    mb0_c_sq = rm_qcp['Pi0'] + 2e-4

    rows = []
    mu_prev = rm_qcp['mu']
    SigR_prev = None
    for T_val in Ts:
        Nf_use = 1024 if T_val < 0.04 else 512
        rm = solve_ysyk_matsubara(band, T=T_val, gp=gp, n_target=n_target, mb0_sq=mb0_c_sq,
                                  v=v, Nf=Nf_use, mu_init=mu_prev)
        mu_prev = rm['mu']
        rr = solve_ysyk_real_axis(band, T=T_val, gp=gp, mu=rm['mu'], mb_sq=rm['mb_sq'],
                                  v=v, Nw=1536, w_max=15.0, SigR_init=SigR_prev)
        SigR_prev = rr['SigR']
        tr = compute_kubo_refined(band, T_val, rm['mu'], rr['w'], rr['dw'], rr['SigR'])
        tr['T'] = T_val
        tr['mu'] = rm['mu']
        tr['mb'] = rm['mb']
        rows.append(tr)

    Ts_a = np.array([r['T'] for r in rows])
    rhos = np.array([r['rho_xx'] for r in rows])
    cots = np.array([r['cot_TH_B'] for r in rows])
    RHs = np.array([r['R_H'] for r in rows])
    n_rho = np.gradient(np.log(rhos), np.log(Ts_a))
    n_cot = np.gradient(np.log(np.abs(cots)), np.log(Ts_a))
    n_str = np.sqrt((n_rho - 1.0)**2 + (n_cot - 2.0)**2)
    sm = (np.abs(n_rho - 1.0) <= 0.20) & (np.sign(cots) == np.sign(cots[0]))
    if np.any(sm):
        idx_b = np.where(sm)[0][np.argmax(n_cot[sm])]
        mx_nc = float(n_cot[idx_b])
        T_b = float(Ts_a[idx_b])
        mn_ns = float(np.min(n_str[sm]))
    else:
        mx_nc, T_b, mn_ns = float(np.max(n_cot)), float(Ts_a[np.argmax(n_cot)]), float(np.min(n_str))

    return {
        'mb0_c_sq': mb0_c_sq, 'Ts': Ts_a, 'rhos': rhos, 'cots': cots, 'RHs': RHs,
        'n_rho': n_rho, 'n_cot': n_cot, 'n_str': n_str,
        'max_ncot': mx_nc, 'T_best': T_b, 'min_nstr': mn_ns,
        'min_bnd': min(r['bound_ratio'] for r in rows), 'rows': rows
    }


def compute_lw_entropy(band, gp, n_target, mb0_sq, Ts_s):
    ss = []
    ward_max = 0.0
    for T in Ts_s:
        dT = 0.04 * T
        Nf = 1024 if T < 0.08 else 512
        rm = solve_ysyk_matsubara(band, T - dT, gp, n_target, mb0_sq=mb0_sq, Nf=Nf, compute_free_energy=True)
        rp = solve_ysyk_matsubara(band, T + dT, gp, n_target, mb0_sq=mb0_sq, Nf=Nf, compute_free_energy=True)
        ward_max = max(ward_max, rm['ward_err'], rp['ward_err'])
        ss.append(-(rp['F_LW'] - rm['F_LW']) / (2.0 * dT))
    ss = np.array(ss)
    n_s = np.gradient(np.log(ss), np.log(Ts_s))
    return ss, n_s, ward_max


def scan_underdamped_kb(band, lam, n_target, w_D=2.5, w_env=4.5, Ts=None):
    if Ts is None:
        Ts = np.geomspace(0.025, 0.80, 9)
    Nw = 2048
    w_max = 16.0
    dw = 2.0 * w_max / Nw
    w = (np.arange(Nw) - Nw // 2) * dw
    env = 1.0 / (1.0 + (w / w_env) ** 6)
    E = band['E_fast']
    w_N0 = band['w_N0_fast']
    rows = []
    for T_val in Ts:
        x = np.abs(w) / T_val
        xc = np.minimum(x, 300.0)
        log_term = x + np.log(1.0 + 3.0 * np.exp(-xc) + np.exp(-2.0 * xc))
        im_sig = -np.pi * lam * T_val * np.minimum(log_term, w_D / T_val) * env
        re_sig = -np.imag(signal.hilbert(im_sig))
        SigR = re_sig + 1j * im_sig
        f_odd = -0.5 * np.tanh(np.clip(w / (2.0 * T_val), -300, 300))

        def n_of_mu(mu_v):
            zf = w + mu_v - SigR
            GR = (1.0 / (zf[:, None] - E[None, :])) @ w_N0
            AG = np.maximum(-np.imag(GR) / np.pi, 0.0)
            return 0.5 + float(np.sum(AG * f_odd) * dw) - n_target

        mu0 = float(np.interp(n_target, band['n_cum'], band['E']))
        mu = optimize.brentq(n_of_mu, mu0 - 1.5, mu0 + 1.5, xtol=1e-7)
        tr = compute_kubo_refined(band, T_val, mu, w, dw, SigR)
        tr['T'] = T_val
        tr['mu'] = mu
        rows.append(tr)

    Ts_a = np.array([r['T'] for r in rows])
    rhos = np.array([r['rho_xx'] for r in rows])
    cots = np.array([r['cot_TH_B'] for r in rows])
    RHs = np.array([r['R_H'] for r in rows])
    n_rho = np.gradient(np.log(rhos), np.log(Ts_a))
    n_cot = np.gradient(np.log(np.abs(cots)), np.log(Ts_a))
    n_str = np.sqrt((n_rho - 1.0)**2 + (n_cot - 2.0)**2)
    sm = (np.abs(n_rho - 1.0) <= 0.20) & (np.sign(cots) == np.sign(cots[0]))
    return {
        'Ts': Ts_a, 'rhos': rhos, 'RHs': RHs, 'n_rho': n_rho, 'n_cot': n_cot, 'n_str': n_str,
        'max_ncot': float(np.max(n_cot[sm])), 'min_nstr': float(np.min(n_str[sm])),
        'min_bnd': min(r['bound_ratio'] for r in rows), 'rows': rows
    }


def verify_section_4(b_sq, b_nd, b_bi):
    print("\n" + "=" * 78)
    print("SECTION 4: SELF-CONSISTENT 2D-YSYK CUPRATE AUDIT & AHN ET AL. ENTROPY TEST")
    print("=" * 78)

    # 4A. Benchmark QCP bare boson mass vs Valentinis et al. PRR 2026 (Sec. III, gp=2, J=1)
    print("[4A] Benchmark vs Valentinis et al. PRR 2026 published QCP (mb0/t)^2 (gp=2, J=1):")
    pub_mb0 = {0.30: 1.375, 0.35: 1.565, 0.40: 1.740, 0.45: 1.918, 0.475: 2.000}
    for n_v, pub in pub_mb0.items():
        rm = solve_ysyk_matsubara(b_sq, T=0.015, gp=2.0, n_target=n_v, mb_sq_fixed=1e-4, Nf=512)
        rel = abs(rm['Pi0'] - pub) / pub
        print(f"  n={n_v:.3f}: Pi(0)={rm['Pi0']:.4f} vs published={pub:.3f} (rel diff={100*rel:.2f}%)")
        assert rel < 0.02

    # 4B. Overdamped 2D-YSYK on Square (v=0, 0.3, 0.8), Nd-LSCO (Grissonnanche 2021), Bi2212-like
    print("\n[4B] Overdamped Self-Consistent 2D-YSYK Magnetotransport Audit (gp=2, J=1):")
    Ts = np.geomspace(0.025, 0.85, 8)
    configs = [
        ("Square (t'=0) p=0.100, v=0", b_sq, 0.450, 0.0),
        ("Square (t'=0) p=0.050, v=0", b_sq, 0.475, 0.0),
        ("Square (t'=0) p=0.100, v=0.3", b_sq, 0.450, 0.3),
        ("Square (t'=0) p=0.100, v=0.8", b_sq, 0.450, 0.8),
        ("Nd-LSCO (Griss.21) p=0.150", b_nd, 0.425, 0.0),
        ("Nd-LSCO (Griss.21) p=0.248", b_nd, 0.376, 0.0),
        ("Bi2212 (t'=-0.30)  p=0.150", b_bi, 0.425, 0.0),
        ("Bi2212 (t'=-0.30)  p=0.274", b_bi, 0.363, 0.0),
    ]
    saved = {}
    for label, band, n_v, v_v in configs:
        res = scan_ysyk(band, gp=2.0, n_target=n_v, v=v_v, Ts=Ts)
        saved[label] = res
        print(f"  {label:30s} | mb0c^2={res['mb0_c_sq']:.4f} | R_H:{res['RHs'][0]:+.4f}->{res['RHs'][-1]:+.4f} "
              f"| max n_cot(SM)={res['max_ncot']:.3f} | min n_str={res['min_nstr']:.3f} | min_bnd={res['min_bnd']:.2f}")
        # Verify finite-T metallic rH_spec stays inside Theorem 1 [1, 6/5] at low T:
        assert 1.0 - 1e-4 <= res['rows'][0]['rH_spec'] <= 1.2 + 1e-4
        # On realistic hole-doped cuprates (Nd-LSCO & Bi2212 at p=0.15..0.274), R_H > 0 and INCREASES with T:
        if "Nd-LSCO" in label or "Bi2212" in label:
            assert res['RHs'][0] > 0.0 and res['RHs'][-1] > res['RHs'][0]
            assert res['max_ncot'] < 1.25  # nowhere near T^2!

    # Print detailed T-dependence for Square p=0.10 vs Nd-LSCO p=0.248:
    for key in ["Square (t'=0) p=0.100, v=0", "Nd-LSCO (Griss.21) p=0.248"]:
        r = saved[key]
        print(f"\n  Detailed T-scan [{key}]:")
        for i in range(len(Ts)):
            row = r['rows'][i]
            print(f"    T={Ts[i]:5.3f} | rho={r['rhos'][i]:.4f} | R_H={r['RHs'][i]:+.4f} | "
                  f"n_rho={r['n_rho'][i]:5.2f} | n_cot={r['n_cot'][i]:5.2f} | n_str={r['n_str'][i]:5.2f} | "
                  f"rH_spec={row['rH_spec']:.4f} | bnd={row['bound_ratio']:5.2f}")

    # 4C. Kleger-Boyack (Nov 2026) underdamped critical 2D-YSYK (lam=0.23, w_D=2.5t=0.4 eV):
    print("\n[4C] Underdamped Critical 2D-YSYK (Kleger & Boyack Nov 2026: lam=0.23, w_D=2.5t):")
    for label, band, p_v in [
        ("KB-Underdamped Square  p=0.050", b_sq, 0.050),
        ("KB-Underdamped Nd-LSCO p=0.150", b_nd, 0.150),
        ("KB-Underdamped Nd-LSCO p=0.248", b_nd, 0.248),
    ]:
        rk = scan_underdamped_kb(band, lam=0.23, n_target=0.5 * (1.0 - p_v), w_D=2.5, w_env=4.5)
        print(f"  {label:32s} | R_H:{rk['RHs'][0]:+.4f}->{rk['RHs'][-1]:+.4f} | "
              f"n_rho:[{rk['n_rho'].min():.2f},{rk['n_rho'].max():.2f}] | "
              f"max n_cot(SM)={rk['max_ncot']:.3f} | min n_str={rk['min_nstr']:.3f} | "
              f"rH_spec={rk['rows'][0]['rH_spec']:.4f} | min_bnd={rk['min_bnd']:.2f}")
        assert rk['min_bnd'] >= 1.0
        if "Nd-LSCO" in label:
            assert rk['RHs'][0] > 0.0 and rk['RHs'][-1] > rk['RHs'][0]
            assert rk['max_ncot'] < 1.05  # strictly sublinear / linear on Nd-LSCO!

    # 4D. Exact Central-Difference Luttinger-Ward Entropy s(T) & n_s(T) (Testing Ahn et al. Nov 2026):
    print("\n[4D] Exact Luttinger-Ward Thermodynamic Entropy s(T) & n_s = d ln s / d ln T:")
    Ts_s = np.array([0.03, 0.06, 0.12, 0.25, 0.50, 0.80])
    for label, band, n_v, key in [
        ("Square  p=0.100 (n=0.450)", b_sq, 0.450, "Square (t'=0) p=0.100, v=0"),
        ("Nd-LSCO p=0.248 (n=0.376)", b_nd, 0.376, "Nd-LSCO (Griss.21) p=0.248"),
    ]:
        mb0_sq = saved[key]['mb0_c_sq']
        ss, n_s, werr = compute_lw_entropy(band, 2.0, n_v, mb0_sq, Ts_s)
        print(f"  {label} (Ward trace err={werr:.2e}):")
        for T, sv, ns in zip(Ts_s, ss, n_s):
            print(f"    T={T:5.3f} | s(T)={sv:.5f} | s/T={sv/T:.4f} | n_s={ns:.3f}")
        assert np.all(n_s > 0.5) and np.all(n_s < 1.0)  # strictly < 1 (vs Ahn et al. n_s = 2!)
        # Verify MFL logarithmic enhancement of s/T as T decreases:
        assert ss[0] / Ts_s[0] > ss[-1] / Ts_s[-1]


if __name__ == "__main__":
    t_start = time.time()
    verify_theorem_1()
    b_sq, b_nd, b_bi = verify_theorem_2()
    verify_theorem_3()
    verify_section_4(b_sq, b_nd, b_bi)
    elapsed = time.time() - t_start
    print("\n" + "=" * 78)
    print(f"ALL THEOREMS AND QUANTITATIVE AUDITS PASSED WITH ZERO ERRORS ({elapsed:.2f}s).")
    print("=" * 78)
