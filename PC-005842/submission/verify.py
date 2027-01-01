#!/usr/bin/env python3
"""
Independent verification script for Physics Commons problem PC-005842 (PC-5842):
Generic back-reaction instability of Cauchy horizons in dynamical semiclassical gravity.

Uses only Python 3 standard library, numpy, and scipy (no network, no external packages).
Verifies all analytic and numerical claims across Theorems 1, 2, 4 and Proposition 3:
  Suite 1 (Theorem 1):     Conormal Fourier asymptotics, Maslov invariance, n=4 L^1_loc criticality
                           for Cauchy horizons admitting returning null geodesics.
  Suite 2 (Theorem 2 &     4D RNdS & RN ODE scattering (8th-order outer asymptotics) for C_tilde,
           Prop. 2(c)):    IR regularity n_ell(w) = O(w), L^infty_loc / L^p_loc regularity of
                           W = omega_U - H vs. C/V^2 stress blow-up, AND persistent-ingoing-radiation
                           counterexamples on massless RN (pure switched-on coherent wave & mixed
                           thermal incoming cancellation at Q/M = 0.99).
  Suite 3 (Proposition 3): Formal leading-order asymptotic analysis of 4D spherical backreaction:
                           bivariate degree-6 jet verification of 9 covariant tensor identities,
                           RNdS background invariants, ALL 7 branches across Regimes II & III
                           (including Regime II nonzero constant c_R*ln(-V) in R for alpha+3*beta!=0
                           and Regime III nonzero A(U) with R_VV ~ 2A/(r_- V) not in L^1_loc),
                           4-component polyhomogeneous consistency for both c_R=0 and c_R!=0,
                           nonlinear Regime I 2D double-null PDE collapse/bounce, and Tipler ODEs.
  Suite 4 (Theorem 4):     Coupled 4D ESU and dynamical bouncing closed FLRW solutions, plus the
                           odd-dipole Cauchy-Schwarz positive-extension obstruction under global
                           Einstein causality vs. bounded pushforward extension under F-locality alone.
"""

import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")

import time
import math
import numpy as np
from scipy.integrate import solve_ivp, quad
from scipy.special import gamma as sp_gamma
from scipy.optimize import brentq
from scipy.interpolate import CubicSpline


# ==============================================================================
# SUITE 1: Theorem 1 — Sharp L^1_loc KRW Upgrade & n = 4 Criticality
# ==============================================================================
def run_suite_1():
    print("\n=== SUITE 1 (Theorem 1): Returning-Geodesic L^1_loc Obstruction & n=4 Criticality ===")

    def ft_conormal(n, tau, mu_maslov=3):
        maslov = np.exp(-0.5j * np.pi * mu_maslov)
        eps = 1.0 / max(tau, 1.0)

        def integrand(t):
            s = t + 1.0j * eps
            chi_s = np.exp(-0.5 * s**2)
            u_s = np.log(s) if n == 2 else s**(-0.5 * (n - 2))
            return maslov * np.exp(-1.0j * s * tau) * chi_s * u_s

        re_v, _ = quad(lambda t: integrand(t).real, -12.0, 12.0, limit=400, epsabs=1e-12, epsrel=1e-11)
        im_v, _ = quad(lambda t: integrand(t).imag, -12.0, 12.0, limit=400, epsabs=1e-12, epsrel=1e-11)
        return re_v + 1.0j * im_v

    taus = [15.0, 40.0, 100.0]
    for n in [2, 3, 4, 5, 6]:
        mags = [abs(ft_conormal(n, t, mu_maslov=3)) for t in taus]
        c_pred = 2.0 * np.pi if n == 2 else 2.0 * np.pi / sp_gamma(0.5 * (n - 2))
        exp_pred = 0.5 * (n - 4)
        ratios = [m / (c_pred * (t ** exp_pred)) for m, t in zip(mags, taus)]
        assert abs(ratios[-1] - 1.0) < 1e-3, f"n={n}: asymptotic ratio mismatch {ratios[-1]}"
        if n < 4:
            assert mags[-1] < mags[0], f"n={n}: expected decay as tau -> +inf"
        elif n == 4:
            assert abs(mags[-1] - 2.0 * np.pi) < 1e-6, f"n=4: expected nonzero limit 2*pi, got {mags[-1]}"
        else:
            assert mags[-1] > mags[0], f"n={n}: expected divergence as tau -> +inf"
        print(f"  [PASS] n={n} (exp={exp_pred:+.1f}): |FT(100)|={mags[-1]:.5f}, ratio={ratios[-1]:.6f}")

    l1_n3, _ = quad(lambda s: s**(-0.5), 0.0, 1.0)
    assert abs(l1_n3 - 2.0) < 1e-10
    l2_trunc = [quad(lambda s: s**(-1.0), eps, 1.0)[0] for eps in [1e-2, 1e-4, 1e-6]]
    assert all(abs(v - math.log(1.0 / eps)) < 1e-9 for v, eps in zip(l2_trunc, [1e-2, 1e-4, 1e-6]))
    print(f"  [PASS] n=3 L^1/L^2 sharpness: ||s^(-1/2)||_L1(0,1)={l1_n3:.6f}, ||s^(-1/2)||_L2(eps,1)^2=ln(1/eps) diverges")


# ==============================================================================
# SUITE 2: Theorem 2 & Proposition 2(c) — 4D RNdS & RN Scattering +
#          L^p_loc vs V^{-2} + Persistent-Ingoing-Radiation Counterexamples
# ==============================================================================
def rnds_params(M, Q, Lam):
    f = lambda r: 1.0 - 2.0*M/r + Q**2/r**2 - (Lam/3.0)*r**2
    fp = lambda r: 2.0*M/r**2 - 2.0*Q**2/r**3 - (2.0*Lam/3.0)*r
    if Lam > 0:
        roots = np.sort(np.real(np.roots([-Lam/3.0, 0.0, 1.0, -2.0*M, Q**2])))
        r_o, r_m, r_p, r_c = roots[0], roots[1], roots[2], roots[3]
        kappas = tuple(0.5 * abs(fp(rh)) for rh in (r_m, r_p, r_c, r_o))
        return (r_m, r_p, r_c, r_o), kappas, f, fp
    else:
        disc = math.sqrt(M**2 - Q**2)
        r_m, r_p = M - disc, M + disc
        return (r_m, r_p, None, None), (0.5*abs(fp(r_m)), 0.5*abs(fp(r_p)), 0.0, 0.0), f, fp


def asymp_g_rn(r, omega, ell, M, Q, order=8):
    """Exact 1/r asymptotic expansion g(r) = sum_{k=0}^order c_k r^{-k} for RN massless outer wave."""
    L = ell * (ell + 1)
    c = [0j] * (order + 1)
    c[0] = 1.0 + 0j
    for n in range(1, order + 1):
        rhs = (n * (n - 1) - L) * c[n - 1]
        if n >= 2:
            rhs += -2.0 * M * ((n - 1)**2) * c[n - 2]
        if n >= 3:
            rhs += (Q**2) * (n - 1) * (n - 2) * c[n - 3]
        c[n] = rhs / (2.0j * omega * n)
    g = sum(c[n] / (r**n) for n in range(order + 1))
    gp = sum(-n * c[n] / (r**(n + 1)) for n in range(1, order + 1))
    return g, gp


def scatter_4d_bh_full(omega, ell, M, Q, Lam, mu2=0.0, rtol=1e-9, atol=1e-11):
    """
    Compute 4D RN / RNdS radial scattering amplitudes (T_I, R_I, T_II, R_II),
    Unruh density-of-states integrand n_ell(omega) (Hollands-Klein-Zahn 2006.10991 Eq. (14b)),
    and Wronskian diagnostics w_I = |R_I|^2 + |T_I|^2, w_II = |T_II|^2 - |R_II|^2.
    """
    horizons, kappas, f, fp = rnds_params(M, Q, Lam)
    r_m, r_p, r_c, r_o = horizons
    km, kp, kc, ko = kappas

    def rstar_diffs(r, dm, dp, dc, do):
        if Lam == 0:
            return r + math.log(abs(dp))/(2.0*kp) - math.log(abs(dm))/(2.0*km)
        return (math.log(abs(dp))/(2.0*kp) - math.log(abs(dm))/(2.0*km)
                - math.log(abs(dc))/(2.0*kc) + math.log(abs(do))/(2.0*ko))

    def sig_pair(s):
        if s >= 0.0:
            e = math.exp(-s)
            return 1.0/(1.0 + e), e/(1.0 + e)
        e = math.exp(s)
        return e/(1.0 + e), 1.0/(1.0 + e)

    def eval_reg(s, ra, rb, reg):
        p1, p2 = sig_pair(s)
        d = rb - ra
        da, db = d * p1, d * p2
        r = ra + da if p1 <= 0.5 else rb - db
        if Lam > 0:
            if reg == 'II':
                dm, dp, dc, do = da, -db, r - r_c, r - r_o
                fr = -(Lam / (3.0 * r**2)) * dm * dp * dc * do
                drs = -(3.0 * r**2) / (Lam * d * (r_c - r) * (r - r_o))
            else:
                dm, dp, dc, do = r - r_m, da, -db, r - r_o
                fr = -(Lam / (3.0 * r**2)) * dm * dp * dc * do
                drs = +(3.0 * r**2) / (Lam * d * (r - r_m) * (r - r_o))
        else:
            dm, dp, dc, do = da, -db, 0.0, 0.0
            fr = dm * dp / r**2
            drs = -(r**2) / d
        vof = ell*(ell + 1)/r**2 + fp(r)/r + mu2
        rs = rstar_diffs(r, dm, dp, dc, do)
        return r, fr, drs, vof, rs, dm, dp, dc

    def bc_h(r, fr, rs, rh, dr_h, sign):
        fph = fp(rh)
        v0 = ell*(ell + 1)/rh**2 + fph/rh + mu2
        c1 = v0 / (fph + 2.0j * sign * omega)
        phase = np.exp(1.0j * sign * omega * rs)
        val = phase * (1.0 + c1 * dr_h)
        dval = phase * (1.0j * sign * omega * (1.0 + c1 * dr_h) + c1 * fr)
        return val, dval

    def extract(y_end, r, fr, rs, rh, dr_h):
        psi = y_end[0] + 1.0j * y_end[1]
        chi = y_end[2] + 1.0j * y_end[3]
        up, dup = bc_h(r, fr, rs, rh, dr_h, +1)
        um, dum = bc_h(r, fr, rs, rh, dr_h, -1)
        W = up * dum - um * dup
        return (psi * dum - um * chi) / W, (up * chi - psi * dup) / W

    Smax = 17.0
    # Region II (r_m < r < r_p)
    def rhs_II(s, y):
        r, fr, drs, vof, _, _, _, _ = eval_reg(s, r_m, r_p, 'II')
        coeff = (vof * fr - omega**2) * drs
        return [y[2]*drs, y[3]*drs, coeff*y[0], coeff*y[1]]

    r0, f0, _, _, rs0, _, dp0, _ = eval_reg(+Smax, r_m, r_p, 'II')
    u0, du0 = bc_h(r0, f0, rs0, r_p, dp0, +1)
    sol_II = solve_ivp(rhs_II, [+Smax, -Smax], [u0.real, u0.imag, du0.real, du0.imag],
                       method='DOP853', rtol=rtol, atol=atol)
    r1, f1, _, _, rs1, dm1, _, _ = eval_reg(-Smax, r_m, r_p, 'II')
    T_II, R_II = extract(sol_II.y[:, -1], r1, f1, rs1, r_m, dm1)
    w_II = abs(T_II)**2 - abs(R_II)**2

    # Region I
    if Lam > 0:
        def rhs_I(s, y):
            r, fr, drs, vof, _, _, _, _ = eval_reg(s, r_p, r_c, 'I')
            coeff = (vof * fr - omega**2) * drs
            return [y[2]*drs, y[3]*drs, coeff*y[0], coeff*y[1]]
        r0, f0, _, _, rs0, _, _, dc0 = eval_reg(+Smax, r_p, r_c, 'I')
        u0, du0 = bc_h(r0, f0, rs0, r_c, dc0, +1)
        sol_I = solve_ivp(rhs_I, [+Smax, -Smax], [u0.real, u0.imag, du0.real, du0.imag],
                          method='DOP853', rtol=rtol, atol=atol)
        r1, f1, _, _, rs1, _, dp1, _ = eval_reg(-Smax, r_p, r_c, 'I')
        A_I, B_I = extract(sol_I.y[:, -1], r1, f1, rs1, r_p, dp1)
    else:
        r_max = max(60.0 * M, 25.0 / max(omega, 0.02))
        s_max = math.log(r_max - r_p)

        def rhs_RN_I(s, y):
            dp = math.exp(s)
            r = r_p + dp
            dm = r - r_m
            fr = dp * dm / r**2
            drs = r**2 / dm
            vof = ell*(ell + 1)/r**2 + fp(r)/r + mu2
            coeff = (vof * fr - omega**2) * drs
            return [y[2]*drs, y[3]*drs, coeff*y[0], coeff*y[1]]

        g, gp = asymp_g_rn(r_max, omega, ell, M, Q, order=8)
        rs_max = rstar_diffs(r_max, r_max - r_m, r_max - r_p, 0.0, 0.0)
        u0 = np.exp(1.0j * omega * rs_max) * g
        du0 = np.exp(1.0j * omega * rs_max) * (1.0j * omega * g + f(r_max) * gp)
        sol_I = solve_ivp(rhs_RN_I, [s_max, -Smax], [u0.real, u0.imag, du0.real, du0.imag],
                          method='DOP853', rtol=rtol, atol=atol)
        dp1 = math.exp(-Smax)
        r1 = r_p + dp1
        f1 = dp1 * (r1 - r_m) / r1**2
        rs1 = rstar_diffs(r1, r1 - r_m, dp1, 0.0, 0.0)
        A_I, B_I = extract(sol_I.y[:, -1], r1, f1, rs1, r_p, dp1)

    T_I, R_I = 1.0 / A_I, B_I / A_I
    w_I = abs(R_I)**2 + abs(T_I)**2

    coth_c = 1.0 if Lam == 0 else 1.0 / math.tanh(math.pi * omega / kc)
    coth_p = 1.0 / math.tanh(math.pi * omega / kp)
    csch_p = 1.0 / math.sinh(math.pi * omega / kp)
    coth_m = 1.0 / math.tanh(math.pi * omega / km)
    n_ell = (abs(T_I)**2 * abs(T_II)**2 * coth_c
             + (abs(R_I)**2 * abs(T_II)**2 + abs(R_II)**2) * coth_p
             + 2.0 * csch_p * float(np.real(R_I * np.conj(T_II) * np.conj(R_II)))
             - coth_m)
    return n_ell, w_I, w_II, T_I, R_I, T_II, R_II


def run_suite_2():
    print("\n=== SUITE 2 (Theorem 2 & Prop. 2(c)): 4D RNdS/RN Scattering, L^p_loc, & Ingoing Radiation ===")
    # 2a. HWZ (1912.06047) RNdS benchmark: r_-=1.95, r_+=2.0, r_c=100.0, conformal mass mu^2 = 2*Lam/3
    r_m0, r_p0, r_c0 = 1.95, 2.0, 100.0
    poly = np.poly([r_m0, r_p0, r_c0, -(r_m0 + r_p0 + r_c0)])
    Lam0 = -3.0 / poly[2]
    M0 = poly[3] * Lam0 / 6.0
    Q0 = math.sqrt(-poly[4] * Lam0 / 3.0)

    ir_ratios_hwz = []
    for w in [2e-4, 5e-4, 1e-3]:
        n0, wI, wII, *_ = scatter_4d_bh_full(w, 0, M0, Q0, Lam0, mu2=2.0*Lam0/3.0, rtol=1e-11, atol=1e-13)
        assert abs(wI - 1.0) < 1e-10 and abs(wII - 1.0) < 1e-9
        ir_ratios_hwz.append(n0 / w)
    assert abs(ir_ratios_hwz[0] - ir_ratios_hwz[1]) / abs(ir_ratios_hwz[0]) < 0.05
    print(f"  [PASS] HWZ RNdS IR regularity: n_0(w)/w -> {ir_ratios_hwz[0]:+.5e} (finite => Delta W in L^inf_loc)")

    w_hwz = np.linspace(0.001, 0.07, 35)
    wn_hwz = []
    max_werr = 0.0
    for w in w_hwz:
        n0, wI, wII, *_ = scatter_4d_bh_full(w, 0, M0, Q0, Lam0, mu2=2.0*Lam0/3.0, rtol=1e-10, atol=1e-12)
        wn_hwz.append(w * n0)
        max_werr = max(max_werr, abs(wI - 1.0), abs(wII - 1.0))
    Ctilde_hwz = float(np.trapezoid(wn_hwz, w_hwz)) / (16.0 * math.pi**2 * r_m0**2)
    assert Ctilde_hwz > 1e-12 and max_werr < 1e-8
    n2_hwz, *_ = scatter_4d_bh_full(0.01, 2, M0, Q0, Lam0, mu2=2.0*Lam0/3.0, rtol=1e-11, atol=1e-13)
    assert abs(0.01 * n2_hwz) < 1e-12
    print(f"  [PASS] HWZ RNdS (r_-=1.95,r_+=2,r_c=100): C_tilde(l=0)={Ctilde_hwz:+.4e} > 0, werr={max_werr:.1e}, |w*n_2|={abs(0.01*n2_hwz):.1e}")

    # 2b. 4D massless RN Unruh & Hartle-Hawking sign transition (ZLO 1906.11303)
    rn_U, rn_HH = {}, {}
    tab_099 = {}
    w_grid_099 = None
    for Q_val, w_max, n_ell_max in [(0.80, 5.0, 4), (0.96, 1.0, 3), (0.965, 1.0, 3), (0.97, 1.0, 3), (0.99, 0.70, 3)]:
        h, k, _, _ = rnds_params(1.0, Q_val, 0.0)
        r_m, kp = h[0], k[1]
        w_grid = np.concatenate([np.geomspace(0.002, 0.08*w_max, 14), np.linspace(0.10*w_max, w_max, 24)])
        if Q_val == 0.99:
            w_grid_099 = w_grid
        Ct_U, Ct_HH = 0.0, 0.0
        werr_q = 0.0
        for ell in range(n_ell_max):
            wn_U, wn_HH, tp2 = [], [], []
            for w in w_grid:
                nl, wI, wII, TI, RI, TII, RII = scatter_4d_bh_full(w, ell, 1.0, Q_val, 0.0, mu2=0.0, rtol=1e-9, atol=1e-11)
                coth_p = 1.0 / math.tanh(math.pi * w / kp)
                t2 = abs(TI)**2 * abs(TII)**2
                wn_U.append(w * nl)
                wn_HH.append(w * (nl + t2 * (coth_p - 1.0)))
                tp2.append(t2)
                werr_q = max(werr_q, abs(wI - 1.0), abs(wII - 1.0))
            Ct_U += (2*ell + 1) / (16.0 * math.pi**2 * r_m**2) * float(np.trapezoid(wn_U, w_grid))
            Ct_HH += (2*ell + 1) / (16.0 * math.pi**2 * r_m**2) * float(np.trapezoid(wn_HH, w_grid))
            if Q_val == 0.99:
                tab_099[ell] = np.array(tp2)
        assert werr_q < 1e-7, f"RN Q={Q_val}: Wronskian error {werr_q}"
        rn_U[Q_val] = Ct_U
        rn_HH[Q_val] = Ct_HH
        print(f"  [PASS] 4D RN Q/M={Q_val:.3f}: C_tilde_U={Ct_U:+.5e}, C_tilde_HH={Ct_HH:+.5e} (werr={werr_q:.1e})")

    assert rn_U[0.80] > 0.0 and rn_U[0.96] > 0.0 and rn_U[0.965] > 0.0
    assert rn_U[0.97] < 0.0 and rn_U[0.99] < 0.0 and rn_HH[0.99] < 0.0
    q_cross_U = 0.965 + 0.005 * rn_U[0.965] / (rn_U[0.965] - rn_U[0.97])
    q_cross_HH = 0.965 + 0.005 * rn_HH[0.965] / (rn_HH[0.965] - rn_HH[0.97])
    assert 0.964 < q_cross_U < 0.967 and 0.966 < q_cross_HH < 0.970
    print(f"  [PASS] 4D RN sign transitions: q_v^U ~= {q_cross_U:.4f} (ZLO: 0.9650), q_y^H ~= {q_cross_HH:.4f} (ZLO: 0.9675)")

    # 2c. IR regularity in RN Q=0.80 & L^p_loc integrability of ln(-V) vs V^{-2} coincidence derivative
    r1 = scatter_4d_bh_full(2e-3, 0, 1.0, 0.80, 0.0, mu2=0.0, rtol=1e-10, atol=1e-12)[0] / 2e-3
    r2 = scatter_4d_bh_full(5e-3, 0, 1.0, 0.80, 0.0, mu2=0.0, rtol=1e-10, atol=1e-12)[0] / 5e-3
    assert abs(r1 - r2) / abs(r1) < 0.02
    for p in [1, 2, 4]:
        lp_num = quad(lambda v: abs(math.log(v))**p, 0.0, 1.0)[0] ** (1.0 / p)
        lp_ref = sp_gamma(p + 1) ** (1.0 / p)
        assert abs(lp_num - lp_ref) < 1e-8
    V_test = -1e-3
    h_fd = 1e-8
    F_pair = lambda v1, v2: 1.0 / math.cosh(math.log(v1 / v2))**2
    d2_num = (F_pair(V_test + h_fd, V_test + h_fd) - F_pair(V_test + h_fd, V_test - h_fd)
              - F_pair(V_test - h_fd, V_test + h_fd) + F_pair(V_test - h_fd, V_test - h_fd)) / (4.0 * h_fd**2)
    assert abs(d2_num - 2.0 / V_test**2) / (2.0 / V_test**2) < 1e-5
    print(f"  [PASS] Bounded F(ln(V1/V2)) gives d_V1 d_V2 F|_{{V1=V2}} = {d2_num:.4e} (ref 2/V^2 = {2.0/V_test**2:.4e})")

    # 2d. Proposition 2(c): Persistent-ingoing-radiation counterexamples on massless RN (Q/M = 0.99)
    h99, k99, _, _ = rnds_params(1.0, 0.99, 0.0)
    r_m99, km99, kp99 = h99[0], k99[0], k99[1]
    T_H99 = kp99 / (2.0 * math.pi)
    Ct_U99 = rn_U[0.99]
    C_U99 = Ct_U99 / (km99**2)

    # (i) Mixed thermal incoming state at temperature T_in on I^-
    def delta_Ct_thermal(T_in):
        tot = 0.0
        for ell, tp2 in tab_099.items():
            x = w_grid_099 / T_in
            bose = np.where(x > 500.0, 0.0, 1.0 / np.expm1(np.minimum(x, 500.0)))
            tot += (2*ell + 1) / (8.0 * math.pi**2 * r_m99**2) * float(np.trapezoid(w_grid_099 * tp2 * bose, w_grid_099))
        return tot

    # Cross-check: T_in = T_H reproduces Hartle-Hawking flux identically
    assert abs((Ct_U99 + delta_Ct_thermal(T_H99)) - rn_HH[0.99]) < 1e-18
    # Strict positivity & monotonicity -> unique cancelling temperature T_in^*
    assert delta_Ct_thermal(0.5 * T_H99) > 0.0 and delta_Ct_thermal(2.0 * T_H99) > delta_Ct_thermal(T_H99)
    T_star = brentq(lambda T: Ct_U99 + delta_Ct_thermal(T), 1e-4, 0.2, xtol=1e-13)
    res_star = Ct_U99 + delta_Ct_thermal(T_star)
    assert abs(res_star) < 1e-18 and T_star > T_H99
    print(f"  [PASS] Prop. 2(c)(ii) Mixed thermal incoming state (RN Q/M=0.99): T_H={T_H99:.5e}, "
          f"T_in^*={T_star:.5e} ({T_star/T_H99:.4f}*T_H), C_tilde(T_in^*)={res_star:+.2e}")

    # (ii) Pure coherent state with smoothly switched-on monochromatic ingoing wave (ell=0, w0=0.15)
    w0 = 0.15
    _, wI0, wII0, TI0, _, TII0, _ = scatter_4d_bh_full(w0, 0, 1.0, 0.99, 0.0, mu2=0.0, rtol=1e-10, atol=1e-12)
    assert abs(wI0 - 1.0) < 1e-9 and abs(wII0 - 1.0) < 1e-9
    H0 = TI0 * TII0
    H0_sq = abs(H0)**2
    theta0 = math.atan2(H0.imag, H0.real)
    # Amplitude whose log-average matches |C_U99|, yielding symmetric oscillation between C_U and +|C_U|
    A0_avg = math.sqrt(-2.0 * Ct_U99 * r_m99**2 / (w0**2 * H0_sq))
    v_samples = np.linspace(100.0, 100.0 + 2.0 * math.pi / w0, 4001)
    dTvv_cl = (A0_avg**2 * w0**2 / r_m99**2) * H0_sq * np.sin(w0 * v_samples - theta0)**2
    assert np.min(dTvv_cl) >= -1e-16  # non-negative for minimal coupling xi=0
    avg_total = Ct_U99 + float(np.trapezoid(dTvv_cl, v_samples) / (v_samples[-1] - v_samples[0]))
    assert abs(avg_total) < 1e-10
    # Verify switched-on causality/Riemann-Lebesgue asymptotic convergence:
    # g(v) = chi_+(v) e^{-i w0 v} with chi_+'(v) = (1/sqrt(2*pi))*exp(-v^2/2) => hat{chi_+'}(k) = exp(-k^2/2).
    # For a causal transfer function H_model(w) = H0 / (1 - i*(w-w0)/gam) (pole in lower half-plane, gam=0.25),
    # verify both causality (vanishing for v << 0) and convergence to -i*w0*H0*e^{-i*w0*v} as v -> +inf.
    gam_c = 0.25

    def switched_on_limit(v_val):
        def rem_re_im(k):
            if abs(k) < 1e-8:
                val = 1j * ((-1j + w0 / gam_c) * H0) * np.exp(-0.5 * k**2 - 1j * (w0 + k) * v_val)
            else:
                psi_k = (-1j * (w0 + k)) * (H0 / (1.0 - 1j * k / gam_c)) * np.exp(-0.5 * k**2)
                psi_0 = (-1j * w0) * H0 * np.exp(-0.5 * k**2)
                val = (1j / k) * (psi_k - psi_0) * np.exp(-1j * (w0 + k) * v_val)
            return val
        r_re, _ = quad(lambda k: rem_re_im(k).real, -10.0, 10.0, limit=300, epsabs=1e-12, epsrel=1e-11)
        r_im, _ = quad(lambda k: rem_re_im(k).imag, -10.0, 10.0, limit=300, epsabs=1e-12, epsrel=1e-11)
        main = (-1j * w0) * H0 * np.exp(-1j * w0 * v_val) * 0.5 * (1.0 + math.erf(v_val / math.sqrt(2.0)))
        return main + (r_re + 1j * r_im) / (2.0 * math.pi)

    err_past = abs(switched_on_limit(-10.0))
    err_v5 = abs(switched_on_limit(5.0) - (-1j * w0 * H0 * np.exp(-1j * w0 * 5.0)))
    err_v30 = abs(switched_on_limit(30.0) - (-1j * w0 * H0 * np.exp(-1j * w0 * 30.0)))
    assert err_past < 1e-14 and err_v30 < 2e-4 and err_v30 < 0.01 * err_v5
    print(f"  [PASS] Prop. 2(c)(i) Pure coherent wave (RN Q/M=0.99, w0=0.15): |T^I T^II|^2={H0_sq:.5f}, "
          f"dT_VV>=0, A0_avg={A0_avg:.4e}, past={err_past:.1e}, transient(v=30)={err_v30:.2e}")


# ==============================================================================
# SUITE 3: Proposition 3 — Formal Leading-Order Asymptotic Analysis of 4D
#          Spherical Backreaction across (alpha, beta) in R^2
# ==============================================================================
class Jet2D:
    """Truncated bivariate Taylor jet of total degree <= 6 for automatic 6th-order differentiation."""
    D = 6

    def __init__(self, c=None):
        self.c = np.zeros((self.D + 1, self.D + 1), dtype=float) if c is None else np.array(c, dtype=float)

    @classmethod
    def const(cls, val):
        c = np.zeros((cls.D + 1, cls.D + 1), dtype=float)
        c[0, 0] = float(val)
        return cls(c)

    def val(self):
        return float(self.c[0, 0])

    def __add__(self, o):
        if not isinstance(o, Jet2D):
            r = self.c.copy(); r[0, 0] += o; return Jet2D(r)
        return Jet2D(self.c + o.c)
    __radd__ = __add__

    def __sub__(self, o):
        if not isinstance(o, Jet2D):
            r = self.c.copy(); r[0, 0] -= o; return Jet2D(r)
        return Jet2D(self.c - o.c)

    def __rsub__(self, o):
        r = -self.c.copy(); r[0, 0] += o; return Jet2D(r)

    def __neg__(self):
        return Jet2D(-self.c)

    def __mul__(self, o):
        if not isinstance(o, Jet2D):
            return Jet2D(self.c * o)
        D = self.D
        r = np.zeros((D + 1, D + 1), dtype=float)
        for i in range(D + 1):
            for j in range(D + 1 - i):
                s = 0.0
                for a in range(i + 1):
                    for b in range(j + 1):
                        s += self.c[a, b] * o.c[i - a, j - b]
                r[i, j] = s
        return Jet2D(r)
    __rmul__ = __mul__

    def inv(self):
        D = self.D
        a0 = self.c[0, 0]
        r = np.zeros((D + 1, D + 1), dtype=float)
        r[0, 0] = 1.0 / a0
        for deg in range(1, D + 1):
            for i in range(deg + 1):
                j = deg - i
                s = 0.0
                for a in range(i + 1):
                    for b in range(j + 1):
                        if a == 0 and b == 0:
                            continue
                        s += self.c[a, b] * r[i - a, j - b]
                r[i, j] = -s / a0
        return Jet2D(r)

    def exp(self):
        D = self.D
        e0 = math.exp(self.c[0, 0])
        dx = Jet2D(self.c.copy()); dx.c[0, 0] = 0.0
        res = Jet2D.const(1.0)
        term = Jet2D.const(1.0)
        for k in range(1, D + 1):
            term = (term * dx) * (1.0 / k)
            res = res + term
        return res * e0

    def du(self):
        D = self.D
        r = np.zeros((D + 1, D + 1), dtype=float)
        for i in range(D):
            for j in range(D - i):
                r[i, j] = (i + 1) * self.c[i + 1, j]
        return Jet2D(r)

    def dv(self):
        D = self.D
        r = np.zeros((D + 1, D + 1), dtype=float)
        for i in range(D + 1):
            for j in range(D - i):
                r[i, j] = (j + 1) * self.c[i, j + 1]
        return Jet2D(r)


def compute_4d_spherical_tensors(s, r):
    """
    Compute 4D spherically symmetric double-null tensors (G_ab, I_ab, J_ab, R, boxR, Ric2, Weyl2, K)
    for ds^2 = -2 e^{2s(u,v)} du dv + r(u,v)^2 dOmega_2^2 matching Juarez-Aubry (2509.02051 Sec. 1).
    """
    e2s = (s * 2.0).exp()
    em2s = (s * (-2.0)).exp()
    em4s = em2s * em2s
    inv_r = r.inv()
    inv_r2 = inv_r * inv_r
    inv_r4 = inv_r2 * inv_r2

    su, sv, suv = s.du(), s.dv(), s.du().dv()
    ru, rv, ruu, rvv, ruv = r.du(), r.dv(), r.du().du(), r.dv().dv(), r.du().dv()

    R_uu = (-2.0) * inv_r * (ruu - 2.0 * su * ru)
    R_vv = (-2.0) * inv_r * (rvv - 2.0 * sv * rv)
    R_uv = (-2.0) * suv - 2.0 * inv_r * ruv
    R_tt = 1.0 + 2.0 * em2s * (r * ruv + ru * rv)
    R = (-2.0) * em2s * R_uv + 2.0 * inv_r2 * R_tt

    G_uu = R_uu
    G_vv = R_vv
    G_uv = R_uv + 0.5 * e2s * R
    G_tt = R_tt - 0.5 * r * r * R

    def hess(f):
        fu, fv = f.du(), f.dv()
        return (fu.du() - 2.0 * su * fu,
                fv.dv() - 2.0 * sv * fv,
                fu.dv(),
                (-1.0) * em2s * r * (rv * fu + ru * fv))

    def box_scalar(f):
        huu, hvv, huv, htt = hess(f)
        return (-2.0) * em2s * huv + 2.0 * inv_r2 * htt

    def cov_div(T_uu, T_vv, T_uv, T_tt):
        D_vuu = T_uu.dv()
        D_uuv = T_uv.du() - 2.0 * su * T_uv
        D_uvv = T_vv.du()
        D_vuv = T_uv.dv() - 2.0 * sv * T_uv
        D_tut = (-1.0)*(ru*inv_r)*T_tt - em2s*r*rv*T_uu - em2s*r*ru*T_uv
        D_tvt = (-1.0)*(rv*inv_r)*T_tt - em2s*r*rv*T_uv - em2s*r*ru*T_vv
        div_u = (-1.0)*em2s*(D_vuu + D_uuv) + 2.0*inv_r2*D_tut
        div_v = (-1.0)*em2s*(D_uvv + D_vuv) + 2.0*inv_r2*D_tvt
        return div_u, div_v

    def box_sym2(T_uu, T_vv, T_uv, T_tt):
        D_uuu = T_uu.du() - 4.0*su*T_uu
        D_uvv = T_vv.du()
        D_uuv = T_uv.du() - 2.0*su*T_uv
        D_utt = T_tt.du() - 2.0*(ru*inv_r)*T_tt
        D_vuu = T_uu.dv()
        D_vvv = T_vv.dv() - 4.0*sv*T_vv
        D_vuv = T_uv.dv() - 2.0*sv*T_uv
        D_vtt = T_tt.dv() - 2.0*(rv*inv_r)*T_tt
        D_tut = (-1.0)*(ru*inv_r)*T_tt - em2s*r*rv*T_uu - em2s*r*ru*T_uv
        D_tvt = (-1.0)*(rv*inv_r)*T_tt - em2s*r*rv*T_uv - em2s*r*ru*T_vv
        gu_ang, gv_ang = em2s * r * rv, em2s * r * ru
        hu, hv = ru * inv_r, rv * inv_r
        box_uu = (-1.0)*em2s*(D_uuu.dv() + D_vuu.du() - 4.0*su*D_vuu) + 2.0*inv_r2*((-1.0)*gu_ang*D_uuu - gv_ang*D_vuu - 2.0*hu*D_tut)
        box_vv = (-1.0)*em2s*(D_vvv.du() + D_uvv.dv() - 4.0*sv*D_uvv) + 2.0*inv_r2*((-1.0)*gv_ang*D_vvv - gu_ang*D_uvv - 2.0*hv*D_tvt)
        box_uv = (-1.0)*em2s*(D_uuv.dv() - 2.0*sv*D_uuv + D_vuv.du() - 2.0*su*D_vuv) + 2.0*inv_r2*((-1.0)*gu_ang*D_uuv - gv_ang*D_vuv - hu*D_tvt - hv*D_tut)
        box_tt = (-1.0)*em2s*(D_utt.dv() - 2.0*hv*D_utt + D_vtt.du() - 2.0*hu*D_vtt) + inv_r2*((-2.0)*gu_ang*D_utt - 2.0*gv_ang*D_vtt - 2.0*gu_ang*D_tut - 2.0*gv_ang*D_tvt)
        return box_uu, box_vv, box_uv, box_tt

    R_uvuv = (-2.0) * e2s * suv
    R_utut = (-1.0) * r * (ruu - 2.0 * su * ru)
    R_vtvt = (-1.0) * r * (rvv - 2.0 * sv * rv)
    R_utvt = (-1.0) * r * ruv
    K_sph = (1.0 + 2.0 * em2s * ru * rv) * inv_r2

    Ric_up_uu = em4s * R_vv
    Ric_up_vv = em4s * R_uu
    Ric_up_uv = em4s * R_uv
    Ric_up_tt = inv_r4 * R_tt

    C_uu = em4s * R_uu * R_uvuv + 2.0 * Ric_up_tt * R_utut
    C_vv = em4s * R_vv * R_uvuv + 2.0 * Ric_up_tt * R_vtvt
    C_uv = (-1.0) * Ric_up_uv * R_uvuv + 2.0 * Ric_up_tt * R_utvt
    C_tt = Ric_up_uu * R_utut + 2.0 * Ric_up_uv * R_utvt + Ric_up_vv * R_vtvt + Ric_up_tt * (r*r*r*r*K_sph)

    Ric2 = 2.0 * em4s * (R_uu * R_vv + R_uv * R_uv) + 2.0 * inv_r4 * R_tt * R_tt
    K = (4.0 * em4s * em4s * R_uvuv * R_uvuv
         + 16.0 * em4s * inv_r4 * (R_utut * R_vtvt + R_utvt * R_utvt)
         + 4.0 * K_sph * K_sph)
    Weyl2 = K - 2.0 * Ric2 + (1.0 / 3.0) * R * R

    R_huu, R_hvv, R_huv, R_htt = hess(R)
    boxR = box_scalar(R)
    bR_uu, bR_vv, bR_uv, bR_tt = box_sym2(R_uu, R_vv, R_uv, R_tt)

    I_uu = R_huu - bR_uu - 2.0 * C_uu
    I_vv = R_hvv - bR_vv - 2.0 * C_vv
    I_uv = R_huv + 0.5 * e2s * boxR - bR_uv - 0.5 * e2s * Ric2 - 2.0 * C_uv
    I_tt = R_htt - 0.5 * r * r * boxR - bR_tt + 0.5 * r * r * Ric2 - 2.0 * C_tt

    J_uu = 2.0 * R_huu - 2.0 * R * R_uu
    J_vv = 2.0 * R_hvv - 2.0 * R * R_vv
    J_uv = 2.0 * R_huv + 2.0 * e2s * boxR - 0.5 * e2s * R * R - 2.0 * R * R_uv
    J_tt = 2.0 * R_htt - 2.0 * r * r * boxR + 0.5 * r * r * R * R - 2.0 * R * R_tt

    trC = (-2.0) * em2s * C_uv + 2.0 * inv_r2 * C_tt
    trI = (-2.0) * em2s * I_uv + 2.0 * inv_r2 * I_tt
    trJ = (-2.0) * em2s * J_uv + 2.0 * inv_r2 * J_tt
    divG = cov_div(G_uu, G_vv, G_uv, G_tt)
    divI = cov_div(I_uu, I_vv, I_uv, I_tt)
    divJ = cov_div(J_uu, J_vv, J_uv, J_tt)

    return {
        'R': R, 'boxR': boxR, 'Ric2': Ric2, 'Weyl2': Weyl2, 'K': K,
        'G': (G_uu, G_vv, G_uv, G_tt), 'I': (I_uu, I_vv, I_uv, I_tt), 'J': (J_uu, J_vv, J_uv, J_tt),
        'checks': {
            'trC - Ric2': (trC - Ric2).val(),
            'trI + 2boxR': (trI + 2.0*boxR).val(),
            'trJ + 6boxR': (trJ + 6.0*boxR).val(),
            'divG_u': divG[0].val(), 'divG_v': divG[1].val(),
            'divI_u': divI[0].val(), 'divI_v': divI[1].val(),
            'divJ_u': divJ[0].val(), 'divJ_v': divJ[1].val(),
        }
    }


def rnds_background_jet(M, Q, Lam, U0, V0, a1=0.1):
    """Construct analytic RNdS inner Kruskal double-null background jet at (U0, V0)."""
    horizons, kappas, _, _ = rnds_params(M, Q, Lam)
    r_m = horizons[0]
    km = kappas[0]
    N = 14
    a = np.zeros(N + 1)
    a[0] = r_m
    a[1] = a1

    def poly_mul(p, q, deg):
        out = np.zeros(deg + 1)
        for i in range(deg + 1):
            for j in range(deg + 1 - i):
                out[i + j] += p[i] * q[j]
        return out

    for n in range(2, N + 1):
        r2 = poly_mul(a, a, n)
        r4 = poly_mul(r2, r2, n)
        lhs_known = 2.0 * km * sum(k * a[k] * r2[n - k] for k in range(1, n))
        rhs_known = (Lam / 3.0) * r4[n] - r2[n]
        coeff_an = 2.0 * km * n * r_m**2 - ((4.0 * Lam / 3.0) * r_m**3 - 2.0 * r_m + 2.0 * M)
        a[n] = (rhs_known - lhs_known) / coeff_an

    x_j = Jet2D()
    x_j.c[0, 0] = U0 * V0
    x_j.c[1, 0] = V0
    x_j.c[0, 1] = U0
    x_j.c[1, 1] = 1.0
    r_j = Jet2D.const(a[N])
    drdx_j = Jet2D.const(N * a[N])
    for k in range(N - 1, -1, -1):
        r_j = r_j * x_j + a[k]
        if k >= 1:
            drdx_j = drdx_j * x_j + k * a[k]
    e2s_j = drdx_j * (1.0 / km)
    e0 = e2s_j.val()
    w_j = (e2s_j - e0) * (1.0 / e0)
    log_j = Jet2D.const(math.log(e0))
    pw = Jet2D.const(1.0)
    for k in range(1, Jet2D.D + 1):
        pw = pw * w_j
        log_j = log_j + pw * (((-1.0)**(k - 1)) / k)
    s_j = log_j * 0.5
    return s_j, r_j, r_m, km


def jet_power_log(U0, V0, pU, pV, has_log=1):
    """Jet2D of (-U)^pU * (-V)^pV * (ln(-V))^has_log at (U0 < 0, V0 < 0)."""
    D = Jet2D.D
    u_c = np.zeros(D + 1)
    for i in range(D + 1):
        if i <= pU:
            u_c[i] = math.comb(pU, i) * ((-1.0)**i) * ((-U0)**(pU - i))
    v_pow = Jet2D()
    for j in range(min(D, pV) + 1):
        v_pow.c[0, j] = math.comb(pV, j) * ((-1.0)**j) * ((-V0)**(pV - j))
    if has_log:
        ln_v = Jet2D()
        ln_v.c[0, 0] = math.log(-V0)
        for j in range(1, D + 1):
            ln_v.c[0, j] = -1.0 / (j * ((-V0)**j))
        v_j = v_pow * ln_v
    else:
        v_j = v_pow
    u_j = Jet2D()
    for i in range(D + 1):
        u_j.c[i, 0] = u_c[i]
    return u_j * v_j


def run_suite_3():
    print("\n=== SUITE 3 (Proposition 3): Formal Leading-Order 4D Backreaction Analysis ===")
    # 3a. Generic smooth 4D spherical metric: all 9 covariant tensor identities
    rng = np.random.default_rng(42)
    sc = np.zeros((Jet2D.D + 1, Jet2D.D + 1))
    rc = np.zeros((Jet2D.D + 1, Jet2D.D + 1))
    for i in range(Jet2D.D + 1):
        for j in range(Jet2D.D + 1 - i):
            sc[i, j] = rng.normal(0.0, 0.2)
            rc[i, j] = rng.normal(0.0, 0.2)
    sc[0, 0], rc[0, 0] = 0.3, 2.5
    gen_res = compute_4d_spherical_tensors(Jet2D(sc), Jet2D(rc))
    max_id_err = max(abs(v) for v in gen_res['checks'].values())
    assert max_id_err < 1e-13, f"Covariant identity residual {max_id_err}"
    print(f"  [PASS] Generic 4D spherical metric: all 9 covariant identities hold to {max_id_err:.2e}")

    # 3b. RNdS background Einstein-Maxwell + curvature invariants
    M, Q, Lam = 1.0, 0.9, 0.05
    U0 = -0.5
    s0, r0, r_m, km = rnds_background_jet(M, Q, Lam, U0, -0.02)
    bg = compute_4d_spherical_tensors(s0, r0)
    rv = r0.val()
    e2s = math.exp(2.0 * s0.val())
    e_uv = abs(bg['G'][2].val() - (Lam + Q**2 / rv**4) * e2s)
    e_tt = abs(bg['G'][3].val() + Lam * rv**2 - Q**2 / rv**2)
    R_ref = 4.0 * Lam
    Ric2_ref = 4.0 * Lam**2 + 4.0 * Q**4 / rv**8
    Weyl2_ref = 48.0 * (M / rv**3 - Q**2 / rv**4)**2
    K_ref = Weyl2_ref + 2.0 * Ric2_ref - R_ref**2 / 3.0
    assert max(e_uv, e_tt) < 1e-14
    assert abs(bg['R'].val() - R_ref) < 1e-14
    assert abs(bg['Ric2'].val() - Ric2_ref) < 1e-12
    assert abs(bg['Weyl2'].val() - Weyl2_ref) < 1e-12
    assert abs(bg['K'].val() - K_ref) < 1e-11
    print(f"  [PASS] RNdS background EFE (<{max(e_uv,e_tt):.1e}) and curvature invariants (R,Ric2,Weyl2,K <1e-11)")

    # 3c. Nonlinear 4th-order V^{-2} balance across ALL Regime II & Regime III branches:
    # Master equation: (alpha + 2*beta)*c_R + (4*alpha*e^{-2s0}/r_-)*A'(U) = C,
    #                  B'(U) = -2*A'(U)/r_- - (e^{2s0}/4)*c_R.
    # With A(U) = cA*(-U)^pU_A, B(U) = cB*(-U):
    C_flux = 1e-2
    e2s0 = 0.1 / km
    Vs = [-1e-2, -1e-3, -1e-4, -1e-5]

    branches = [
        # (label, alpha, beta, cR, pU_A, cA_override)
        ("Reg II (a=1,b=0.25, c_R=0 choice)", 1.0, 0.25, 0.0, 1, None),
        ("Reg II (a=1,b=0.25, c_R=+0.004!=0)", 1.0, 0.25, +0.004, 1, None),
        ("Reg II (a=1,b=0.25, c_R=C/(a+2b), A=0)", 1.0, 0.25, C_flux / 1.5, 1, None),
        ("Reg II-Bach (a=1,b=-1/3, c_R=0)", 1.0, -1.0/3.0, 0.0, 1, None),
        ("Reg III (a=0,b=1, A=0 choice)", 0.0, 1.0, C_flux / 2.0, 1, 0.0),
        ("Reg III (a=0,b=1, A(U)=cA*(-U)!=0)", 0.0, 1.0, C_flux / 2.0, 1, -0.005),
        ("Reg III (a=0,b=1, const A(U)=A0!=0)", 0.0, 1.0, C_flux / 2.0, 0, +0.003),
    ]

    for label, alpha, beta, cR, pU_A, cA_ovr in branches:
        if alpha != 0.0:
            cA = -(r_m * e2s0 / (4.0 * alpha)) * (C_flux - (alpha + 2.0 * beta) * cR)
            cB = -2.0 * cA / r_m + (e2s0 / 4.0) * cR
        else:
            cA = cA_ovr
            cB = (-2.0 * cA / r_m if pU_A == 1 else 0.0) + (e2s0 / 4.0) * cR

        errs, R_vals, boxR_vals, Ric2_vals, K_vals, vRvv_vals = [], [], [], [], [], []
        for V0 in Vs:
            sb, rb, _, _ = rnds_background_jet(M, Q, Lam, U0, V0)
            dr = jet_power_log(U0, V0, pU_A, 1, 1) * cA
            ds = jet_power_log(U0, V0, 1, 1, 1) * cB
            t = compute_4d_spherical_tensors(sb + ds, rb + dr)
            H_vv = alpha * t['I'][1].val() + beta * t['J'][1].val()
            errs.append(abs(V0**2 * H_vv + C_flux))
            R_vals.append(t['R'].val())
            boxR_vals.append(t['boxR'].val())
            Ric2_vals.append(t['Ric2'].val())
            K_vals.append(t['K'].val())
            vRvv_vals.append(V0 * t['G'][1].val())

        # Check O(V*ln|V|) convergence of V^2 H_vv + C -> 0
        assert errs[-1] < 1e-5 and errs[-1] < 0.25 * errs[-2], f"{label}: pole match failed {errs}"
        # Check absence of V^{-1} pole in boxR: |V * boxR| decreases as V -> 0^-
        v_boxR = [abs(v * b) for v, b in zip(Vs, boxR_vals)]
        assert v_boxR[-1] < 0.2 * v_boxR[-2], f"{label}: unexpected 1/V pole in boxR {v_boxR}"
        # Check dR / d(ln(-V)) matches cR
        slope_R = (R_vals[-1] - R_vals[-2]) / (-math.log(10.0))
        assert abs(slope_R - cR) < 2e-4, f"{label}: R slope {slope_R} vs cR {cR}"
        # Check V * R_VV -> 2*A(U0)/r_-
        A_val = cA * ((-U0)**pU_A)
        vRvv_pred = 2.0 * A_val / r_m
        assert abs(vRvv_vals[-1] - vRvv_pred) < 2e-5, f"{label}: V*R_vv {vRvv_vals[-1]} vs {vRvv_pred}"
        # Quadratic curvature invariants diverge monotonically in EVERY branch
        assert K_vals[-1] > K_vals[-2] > K_vals[-3] and Ric2_vals[-1] > Ric2_vals[-2] > Ric2_vals[-3]
        print(f"  [PASS] {label}: |V^2H+C|={errs[-1]:.2e}, dR/dln|V|={slope_R:+.5f}, "
              f"V*R_vv={vRvv_vals[-1]:+.2e}, |V*boxR|={v_boxR[-1]:.2e}")

    # 3d. Subleading 4-component polyhomogeneous consistency in Regime II for BOTH c_R=0 and c_R!=0
    def lin_at(cA1, cB1, cA2, cB2, V0):
        sb, rb, _, _ = rnds_background_jet(M, Q, Lam, U0, V0)
        eps = 1e-7
        dr = jet_power_log(U0, V0, 1, 1, 1)*cA1 + jet_power_log(U0, V0, 2, 2, 1)*cA2
        ds = jet_power_log(U0, V0, 1, 1, 1)*cB1 + jet_power_log(U0, V0, 2, 2, 1)*cB2
        tp = compute_4d_spherical_tensors(sb + ds*eps, rb + dr*eps)
        tm = compute_4d_spherical_tensors(sb - ds*eps, rb - dr*eps)
        return {k: [(tp[k][idx].val() - tm[k][idx].val())/(2*eps) for idx in range(4)] for k in ('I', 'J')}

    alpha, beta = 1.0, 0.25
    comb = lambda L: np.array([alpha*L['I'][2] + beta*L['J'][2], alpha*L['I'][3] + beta*L['J'][3]])
    sA_v = (comb(lin_at(0, 0, 1, 0, -1e-4)) - comb(lin_at(0, 0, 1, 0, -1e-3))) / math.log(10.0)
    sB_v = (comb(lin_at(0, 0, 0, 1, -1e-4)) - comb(lin_at(0, 0, 0, 1, -1e-3))) / math.log(10.0)
    mat2 = np.column_stack([sA_v, sB_v])
    for tag, cR_test in [("c_R=0", 0.0), ("c_R=+0.004", +0.004)]:
        cA1 = -(r_m * e2s0 / (4.0 * alpha)) * (C_flux - (alpha + 2.0 * beta) * cR_test)
        cB1 = -2.0 * cA1 / r_m + (e2s0 / 4.0) * cR_test
        s0_v = (comb(lin_at(cA1, cB1, 0, 0, -1e-4)) - comb(lin_at(cA1, cB1, 0, 0, -1e-3))) / math.log(10.0)
        cA2, cB2 = -np.linalg.solve(mat2, s0_v)
        L_m4 = lin_at(cA1, cB1, cA2, cB2, -1e-4)
        L_m5 = lin_at(cA1, cB1, cA2, cB2, -1e-5)
        drift_uv = abs((alpha*L_m5['I'][2] + beta*L_m5['J'][2]) - (alpha*L_m4['I'][2] + beta*L_m4['J'][2]))
        drift_tt = abs((alpha*L_m5['I'][3] + beta*L_m5['J'][3]) - (alpha*L_m4['I'][3] + beta*L_m4['J'][3]))
        raw_uv = abs(s0_v[0]) * math.log(10.0)
        raw_tt = abs(s0_v[1]) * math.log(10.0)
        assert drift_uv < 1e-2 * raw_uv and drift_tt < 1e-2 * raw_tt, (tag, drift_uv, raw_uv, drift_tt, raw_tt)
        print(f"  [PASS] 4-comp polyhomogeneous consistency ({tag}): UV {raw_uv:.2e}->{drift_uv:.2e}, tt {raw_tt:.2e}->{drift_tt:.2e}")

    # 3e. Nonlinear Regime I (alpha=beta=0): 1D affine Raychaudhuri + 2D double-null PDE + Tipler Jacobi
    for mu in [+0.05, +0.30, -0.05]:
        def hit0(l, y): return y[0]
        hit0.terminal = True; hit0.direction = -1
        def bnc(l, y): return y[1]
        bnc.terminal = False; bnc.direction = +1
        sol = solve_ivp(lambda l, y: [y[1], -mu*y[0]/l**2], [-1.0, -1e-11], [0.5, -0.1],
                        method='DOP853', events=[hit0, bnc], rtol=1e-12, atol=1e-14)
        lf = sol.t[-1]
        if 1.0 - 4.0*mu > 0:
            sq = math.sqrt(1.0 - 4.0*mu)
            pp, pm = 0.5*(1.0 + sq), 0.5*(1.0 - sq)
            cp, cm = np.linalg.solve([[1.0, 1.0], [-pp, -pm]], [0.5, -0.1])
            r_ref = cp * (-lf)**pp + cm * (-lf)**pm
        else:
            w = 0.5 * math.sqrt(4.0*mu - 1.0)
            A, B = 0.5, (0.1 - 0.25) / w
            r_ref = math.sqrt(-lf) * (A*math.cos(w*math.log(-lf)) + B*math.sin(w*math.log(-lf)))
        assert abs(sol.y[0, -1] - r_ref) / max(1.0, abs(r_ref)) < 1e-12
        if mu > 0.25:
            assert len(sol.t_events[0]) == 1 and sol.t_events[0][0] < 0.0
        elif mu < 0.0:
            assert len(sol.t_events[1]) == 1 and sol.y[0, -1] > 0.5

    def solve_2d_dn(Q_val, mu_eff):
        disc = math.sqrt(1.0 - Q_val**2)
        rm, rp = 1.0 - disc, 1.0 + disc
        km_v, kp_v = (rp - rm)/(2.0*rm**2), (rp - rm)/(2.0*rp**2)

        def rn_uv(UV):
            r_v = brentq(lambda r: (r - rm)*((rp - r)/(rp - rm))**(-km_v/kp_v)*math.exp(-2*km_v*(r - rm)) - UV,
                         rm + 1e-15, rp - 1e-12, xtol=1e-14)
            fr = (r_v - rm)*(r_v - rp)/r_v**2
            return r_v, 0.5*math.log(-fr/(2.0*km_v**2*UV))

        U0_g, U1_g, V0_g = -0.2, -0.05, -0.5
        nU, nV = 21, 500
        Ug = np.linspace(U0_g, U1_g, nU)
        dU = Ug[1] - Ug[0]
        sg = np.linspace(0.0, 16.0, nV)
        Vg = V0_g * np.exp(-sg)
        s_sp = np.linspace(0.0, 16.0, 120)
        sig_sp = CubicSpline(s_sp, [rn_uv(U0_g*V0_g*math.exp(-sv))[1] for sv in s_sp])
        dsig_sp = sig_sp.derivative(1)
        r_arr = np.zeros((nU, nV))
        sig_arr = np.zeros((nU, nV))
        for i, U in enumerate(Ug):
            r_arr[i, 0], sig_arr[i, 0] = rn_uv(U * V0_g)
        r_init, _ = rn_uv(U0_g * V0_g)
        drds0 = (rn_uv(U0_g*V0_g*math.exp(-1e-6))[0] - rn_uv(U0_g*V0_g*math.exp(1e-6))[0]) / 2e-6

        def stop_r(s, y): return y[0] - 5e-3
        stop_r.terminal = True; stop_r.direction = -1
        sol0 = solve_ivp(lambda s, y: [y[1], -y[1] + 2.0*float(dsig_sp(s))*y[1] - mu_eff*rm**2/max(y[0], 1e-6)],
                         [0.0, 16.0], [r_init, drds0], t_eval=sg, method='RK45', events=stop_r, rtol=1e-10, atol=1e-12)
        nVe = len(sol0.t)
        r_arr[0, :nVe] = sol0.y[0]
        sig_arr[0, :nVe] = sig_sp(sg[:nVe])
        crashed = len(sol0.t_events[0]) > 0
        bounced = False
        j_end = nVe - 1
        for j in range(nVe - 1):
            dV = Vg[j + 1] - Vg[j]
            for i in range(nU - 1):
                r00, r10, r01 = r_arr[i, j], r_arr[i+1, j], r_arr[i, j+1]
                s00, s10, s01 = sig_arr[i, j], sig_arr[i+1, j], sig_arr[i, j+1]
                r11, s11 = r10 + r01 - r00, s10 + s01 - s00
                if min(r00, r10, r01, r11) < 5e-3:
                    crashed = True; j_end = j; break
                for _ in range(4):
                    rm_m = 0.25*(r00 + r10 + r01 + r11)
                    sm_m = 0.25*(s00 + s10 + s01 + s11)
                    rU = 0.5*((r10 - r00) + (r11 - r01)) / dU
                    rV = 0.5*((r01 - r00) + (r11 - r10)) / dV
                    e2sm = math.exp(2.0*sm_m)
                    Fr = -(2.0*rU*rV + e2sm*(1.0 - Q_val**2/rm_m**2)) / (2.0*rm_m)
                    Fs = +(2.0*rU*rV + e2sm*(1.0 - 2.0*Q_val**2/rm_m**2)) / (2.0*rm_m**2)
                    r11 = r10 + r01 - r00 + dU * dV * Fr
                    s11 = s10 + s01 - s00 + dU * dV * Fs
                if r11 < 5e-3 or not math.isfinite(r11):
                    crashed = True; j_end = j; break
                r_arr[i+1, j+1], sig_arr[i+1, j+1] = r11, s11
            if crashed and j_end == j:
                break
            if not bounced and (r_arr[nU//2, j+1] - r_arr[nU//2, j]) > 0.0:
                bounced = True
        im, jc = nU // 2, max(2, min(j_end - 1, nVe - 2) // 2)
        rVm = (r_arr[im, jc] - r_arr[im, jc-1]) / (Vg[jc] - Vg[jc-1])
        rVp = (r_arr[im, jc+1] - r_arr[im, jc]) / (Vg[jc+1] - Vg[jc])
        rVV = (rVp - rVm) / (0.5*(Vg[jc+1] - Vg[jc-1]))
        sV = (sig_arr[im, jc+1] - sig_arr[im, jc-1]) / (Vg[jc+1] - Vg[jc-1])
        Gvv_num = -(2.0/r_arr[im, jc]) * (rVV - 2.0*sV*0.5*(rVm + rVp))
        Tvv_ref = 2.0 * mu_eff * rm**2 / (r_arr[im, jc]**2 * Vg[jc]**2)
        crel = abs(Gvv_num - Tvv_ref) / max(1.0, abs(Tvv_ref))
        return r_arr[im, min(j_end, nVe - 1)], crashed, bounced, crel

    r_ctrl, cr_ctrl, bn_ctrl, _ = solve_2d_dn(0.80, 0.0)
    r_pos, cr_pos, bn_pos, c_pos = solve_2d_dn(0.80, +0.05)
    r_neg, cr_neg, bn_neg, c_neg = solve_2d_dn(0.99, -0.05)
    assert (not cr_ctrl) and (not bn_ctrl) and abs(r_ctrl - 0.4) < 1e-4
    assert cr_pos and (not bn_pos) and c_pos < 1e-3
    assert (not cr_neg) and bn_neg and r_neg > 1.0 and c_neg < 1e-3
    print(f"  [PASS] Nonlinear Regime I 2D double-null PDE: control stable, C>0 crashes (err={c_pos:.1e}), C<0 bounces (err={c_neg:.1e})")

    # Tipler Jacobi-field ODE dichotomy (strong in Regime I vs weak in Regimes II & III for both A=0 and A!=0)
    def tip(R_fn):
        sol = solve_ivp(lambda l, y: [y[1], -0.5*R_fn(l)*y[0]], [-0.1, -1e-9], [1.0, 0.0],
                        method='DOP853', rtol=1e-11, atol=1e-13)
        return sol.y[0, -1], sol.y[1, -1]
    xIp, _ = tip(lambda l: +0.2 / l**2)
    xIn, _ = tip(lambda l: -0.2 / l**2)
    x_1ov, _ = tip(lambda l: +0.2 / l)
    x_log2, dx_log2 = tip(lambda l: +0.2 * math.log(-l)**2)
    assert xIp < 0.2 and xIn > 4.0 and 0.9 < x_1ov < 1.1 and 0.9 < x_log2 < 1.1 and abs(dx_log2) < 0.5
    print(f"  [PASS] Tipler Jacobi dichotomy: Reg I ({xIp:.3f} / {xIn:.2f}), 1/l ({x_1ov:.5f}), ln^2|l| ({x_log2:.5f}, x'={dx_log2:.4f})")


# ==============================================================================
# SUITE 4: Theorem 4 — Coupled 4D Branched-Cover Admissibility Dichotomy
# ==============================================================================
def run_suite_4():
    print("\n=== SUITE 4 (Theorem 4): Coupled 4D Branched-Cover Solutions & Causality Dichotomy ===")
    # 4a. Coupled 4D Einstein Static Universe (Sanders 2007.14311) with nonzero I_ab, J_ab, <T_ab>, Lam
    for alpha, beta in [(0.0, 0.0), (1e-5, -2e-5), (-1e-4, 2e-5)]:
        K = 1.0 / (360.0 * math.pi**2) - 8.0 * (alpha + 3.0 * beta)
        assert K > 0.0
        a2 = 4.0 * math.pi * K
        Lam = 1.5 / a2
        res00 = (3.0/a2 - Lam) - 8.0*math.pi*(1.0/(480.0*math.pi**2*a2**2) - 6.0*(alpha + 3.0*beta)/a2**2)
        resii = (-1.0/a2 + Lam) - 8.0*math.pi*(1.0/(1440.0*math.pi**2*a2**2) - 2.0*(alpha + 3.0*beta)/a2**2)
        assert max(abs(res00), abs(resii)) < 1e-12
    print("  [PASS] Coupled 4D ESU (R x S^3_a, omega^(inf)) satisfies full 4th-order SEFE to <1e-12")

    # 4b. Dynamical non-singular bouncing closed FLRW (Kontou-Meda 2612.37425, C_omega=0)
    gam, a0 = +0.001, 0.02
    rhs0 = 1.0/(960.0*math.pi**2*a0**4) + 3.0*gam/a0**4 - 3.0/a0**2
    a2_0 = math.sqrt(rhs0 * a0**6 / (3.0 * gam))

    def flrw_rhs(eta, y):
        a, a1, a2, a3 = y
        lhs = -6.0 * (a2 / a + 1.0) / a**2
        tr_anom = (a**2 + a1**2) * (a1**2 - a * a2) / (240.0 * math.pi**2 * a**8)
        rest = gam * (12.0*a2/a**5 - 36.0*a1**2*a2/a**7 + 6.0*(3.0*a2**2 - 2.0*a1**2 + 4.0*a1*a3)/a**6)
        a4 = -(lhs - tr_anom - rest) * a**5 / (6.0 * gam)
        return [a1, a2, a3, a4]

    def eres(y):
        a, a1, a2, a3 = y
        return (3.0*(a**2 + a1**2)/a**4 - (a**2 + a1**2)**2/(960.0*math.pi**2*a**8)
                - 3.0*gam/a**7*(a**3 - 2.0*a*a1**2 - a*a2**2 + 2.0*a*a1*a3 - 4.0*a1**2*a2))

    sol_f = solve_ivp(flrw_rhs, [0.0, 1.55], [a0, 0.0, a2_0, 0.0], method='DOP853', rtol=1e-12, atol=1e-14)
    max_er = max(abs(eres(sol_f.y[:, k])) for k in range(sol_f.y.shape[1]))
    assert a2_0 > 0.0 and sol_f.y[0, -1] > 5.0 * a0 and max_er < 1e-8, (a2_0, sol_f.y[0, -1], max_er)
    print(f"  [PASS] Dynamical bouncing closed FLRW (2612.37425): a(0)={a0} -> a(1.55)={sol_f.y[0,-1]:.4f}, E-constraint<{max_er:.1e}")

    # 4c. Odd-dipole Cauchy-Schwarz obstruction under global Einstein causality vs. bounded pushforward
    L_box = 16.0
    Nfft = 1 << 16
    dx = 2.0 * L_box / Nfft
    x = -L_box + dx * np.arange(Nfft)
    k = 2.0 * np.pi * np.fft.fftfreq(Nfft, d=dx)
    dk = 2.0 * np.pi / (2.0 * L_box)
    phi0 = np.exp(-(x - 0.1)**2)
    slope_ref = 2.0 * (phi0[np.argmin(np.abs(x))] ** 2) / math.pi

    def ramp(t):
        out = np.zeros_like(t)
        m = (t > 0.0) & (t < 1.0)
        out[m] = 0.5 - 0.5 * np.cos(np.pi * t[m])
        out[t >= 1.0] = 1.0
        return out

    causal_ratios, push_ratios = [], []
    ns_list = [10, 40, 160, 640]
    for n in ns_list:
        wn = np.where(x > 1.0/n, (1.0/np.maximum(x, 1e-12))*ramp((x - 1.0/n)/(1.0/n))*ramp((1.0 - x)/0.5), 0.0)
        wn_neg = np.where(-x > 1.0/n, (1.0/np.maximum(-x, 1e-12))*ramp((-x - 1.0/n)/(1.0/n))*ramp((1.0 + x)/0.5), 0.0)
        Gn = wn - wn_neg
        I_c = float(np.sum(phi0 * wn) * dx)
        I_p = float(np.sum(phi0 * Gn) * dx)
        Ghat = np.fft.fft(Gn) * dx
        var_v = float(0.5 / (2.0 * np.pi) * np.sum(np.abs(Ghat)**2 / np.sqrt(k**2 + 1.0)) * dk)
        causal_ratios.append(I_c**2 / var_v)
        push_ratios.append(I_p**2 / var_v)

    assert causal_ratios[0] < causal_ratios[1] < causal_ratios[2] < causal_ratios[3]
    emp_slope = (causal_ratios[-1] - causal_ratios[-2]) / math.log(4.0)
    assert abs(emp_slope - slope_ref) / slope_ref < 0.08
    assert max(push_ratios) < 0.05 and push_ratios[-1] < push_ratios[0]
    print(f"  [PASS] Odd-dipole CS obstruction: causal ratio grows as {emp_slope:.3f}*ln(n) (ref {slope_ref:.3f}), pushforward <= {max(push_ratios):.3e}")


def main():
    t0 = time.time()
    print("==========================================================================")
    print(" PC-005842 Independent Verification Suite (Theorems 1, 2, 4 & Prop. 3)")
    print("==========================================================================")
    run_suite_1()
    run_suite_2()
    run_suite_3()
    run_suite_4()
    print("==========================================================================")
    print(f" ALL VERIFICATION CHECKS PASSED (exit 0) in {time.time() - t0:.2f}s")
    print("==========================================================================")


if __name__ == "__main__":
    main()
