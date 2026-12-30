#!/usr/bin/env python3
"""
Independent numerical verification for PC-008311 (PC-8311):
"Does backreaction restore a useful strong-field QED expansion at high laser intensity?"

Verifies every analytical identity, spinor-QED integral, asymptotic constant,
Mironov-Meuren-Fedotov bubble-chain resummation integral, coherent-state Fock-space
overlap identity, pulse-envelope factor, intensive-vs-extensive scaling law, and
phase-diagram benchmark reported in SOLUTION.md.

Dependencies: Python 3 stdlib, numpy, scipy (no network access).
"""

import math
import time
import numpy as np
from scipy import integrate, special

ALPHA = 1.0 / 137.035999084
M_EV = 0.51099895e6  # electron rest mass [eV]


# ---------------------------------------------------------------------------
# High-precision special-function helpers (avoiding scipy.special.itairy glitch near z~8)
# ---------------------------------------------------------------------------
_UG48, _WG48 = np.polynomial.legendre.leggauss(48)


def ai1_exact_vec(z_arr):
    """Accurate Ai_1(z) = int_z^inf Ai(x) dx for all z >= 0."""
    z = np.atleast_1d(np.asarray(z_arr, dtype=float))
    out = np.zeros_like(z)
    m1 = z <= 4.0
    if np.any(m1):
        out[m1] = 1.0 / 3.0 - special.itairy(z[m1])[0]
    m2 = (z > 4.0) & (z <= 15.0)
    if np.any(m2):
        zm = z[m2][:, None]
        pts = zm + 7.5 * (_UG48[None, :] + 1.0)
        out[m2] = special.airy(pts)[0] @ (7.5 * _WG48)
    m3 = (z > 15.0) & (z <= 85.0)
    if np.any(m3):
        zm = z[m3]
        x = (2.0 / 3.0) * zm ** 1.5
        out[m3] = (
            np.exp(-x)
            / (2.0 * np.sqrt(np.pi) * zm ** 0.75)
            * (1.0 - 41.0 / (48.0 * x) + 9241.0 / (4608.0 * x ** 2))
        )
    return out[0] if np.isscalar(z_arr) else out


_X120, _W120 = np.polynomial.legendre.leggauss(120)
_S_NODES = np.concatenate([1.0 * (_X120 + 1.0), 2.0 + 4.0 * (_X120 + 1.0)])
_W_NODES = np.concatenate([1.0 * _W120, 4.0 * _W120])
_S3_OVER_3 = _S_NODES ** 3 / 3.0
_PHASE_FP = np.exp(-1j * np.pi / 3.0)


def ritus_fprime_vec(z_arr):
    """
    Derivative of Ritus function f(z) = i int_0^inf dt exp(-i(z t + t^3/3)),
    evaluated via rotated contour t = s exp(-i pi/6) for z <= 35 and exact
    asymptotics for z > 35.
    """
    z = np.atleast_1d(np.asarray(z_arr, dtype=float))
    out = np.empty(z.shape, dtype=complex)
    m_small = z <= 35.0
    if np.any(m_small):
        zs = z[m_small][:, None]
        expo = (
            -_S3_OVER_3[None, :]
            - (0.5 + 1j * 0.5 * np.sqrt(3.0)) * zs * _S_NODES[None, :]
        )
        out[m_small] = _PHASE_FP * ((_S_NODES[None, :] * np.exp(expo)) @ _W_NODES)
    m_mid = (z > 35.0) & (z <= 90.0)
    if np.any(m_mid):
        zm = z[m_mid]
        out[m_mid] = (-1.0 / zm ** 2 - 8.0 / zm ** 5) + 1j * np.pi * special.airy(zm)[1]
    m_big = z > 90.0
    if np.any(m_big):
        zb = z[m_big]
        out[m_big] = (-1.0 / zb ** 2 - 8.0 / zb ** 5) + 0.0j
    return out[0] if np.isscalar(z_arr) else out


_UY180, _WY180 = np.polynomial.legendre.leggauss(180)
_Y_NODES = 6.0 * (_UY180 + 1.0)
_WY_NODES = 6.0 * _WY180
_V_NODES = 4.0 * np.cosh(_Y_NODES) ** 2
_DV_OVER_SQRT = 4.0 * np.cosh(_Y_NODES)

K1_MMF = (
    np.exp(-1j * np.pi / 3.0)
    * (4.0 / (6.0 ** (4.0 / 3.0) * np.sqrt(np.pi)))
    * special.gamma(2.0 / 3.0) ** 2
    / special.gamma(13.0 / 6.0)
)
K2_MMF = 1.5 * K1_MMF


def pi_12_ccf(chi_l):
    """Renormalized on-shell CCF polarization eigenvalues pi_{1,2}(chi_l) = Pi_{1,2}/(alpha m^2)."""
    if chi_l > 1e5:
        return K1_MMF * chi_l ** (2.0 / 3.0), K2_MMF * chi_l ** (2.0 / 3.0)
    zeta = (_V_NODES / chi_l) ** (2.0 / 3.0)
    fp = ritus_fprime_vec(zeta)
    base = (
        (4.0 * chi_l ** (2.0 / 3.0) / (3.0 * np.pi))
        * (_DV_OVER_SQRT / _V_NODES ** (13.0 / 6.0))
        * fp
    )
    p1 = np.sum(_WY_NODES * base * (_V_NODES - 1.0))
    p2 = np.sum(_WY_NODES * base * (_V_NODES + 2.0))
    return p1, p2


# ---------------------------------------------------------------------------
# TEST 1: On-shell counterterm vanishing & Lawson-Woodward exact vanishing
# ---------------------------------------------------------------------------
def test_1_foundations():
    print("=" * 72)
    print("TEST 1: On-shell counterterm vanishing & Lawson-Woodward theorem")
    print("=" * 72)

    # 1a. Verify F_cl^{mu nu} F_{cl, mu nu} integrated over 4D spacetime vanishes for ANY
    # finite-energy on-shell vacuum Maxwell wavepacket (exact momentum-space identity):
    # For any k with k^2 = 0 and transverse eps(k) (k.eps = 0):
    # (k_mu eps_nu - k_nu eps_mu)(k^mu eps*^nu - k^nu eps*^mu) = 2 k^2 |eps|^2 - 2 |k.eps|^2 = 0.
    rng = np.random.default_rng(42)
    eta = np.diag([1.0, -1.0, -1.0, -1.0])
    max_invar = 0.0
    for _ in range(50):
        k_vec = rng.normal(size=3)
        k0 = np.linalg.norm(k_vec)
        k = np.array([k0, k_vec[0], k_vec[1], k_vec[2]])
        # build two transverse polarization vectors perpendicular to k_vec
        e1_3 = np.cross(k_vec, np.array([0.0, 0.0, 1.0]) if abs(k_vec[2]) < 0.9 * k0 else np.array([1.0, 0.0, 0.0]))
        e1_3 /= np.linalg.norm(e1_3)
        e2_3 = np.cross(k_vec / k0, e1_3)
        eps = np.array([0.0, *(e1_3 + 1j * e2_3) / np.sqrt(2.0)])
        F = np.outer(k, eps) - np.outer(eps, k)
        F_up = eta @ F @ eta
        invar = np.sum(F * np.conj(F_up))
        max_invar = max(max_invar, abs(invar))
    print(f"  Max |(k^eps)_(mu nu) (k^eps*)^(mu nu)| over 50 random on-shell modes = {max_invar:.3e}")
    assert max_invar < 1e-13

    # 1b. Lawson-Woodward check: for a finite-duration pulse a(phi) with a(+-inf)=0,
    # Delta E_coh^(0) = -int dphi J_Volkov^(0) . E_cl = 0 identically.
    # For a transverse plane wave eA_perp(phi) = m a_perp(phi), E_perp = -(m omega/e) a'(phi),
    # pi_perp(phi) = p_perp - m a_perp(phi), so int dphi (p_perp - m a_perp(phi)) . a'_perp(phi) = 0.
    phi = np.linspace(-16.0, 16.0, 40001)
    dphi_w = 2.0
    env = 50.0 * np.exp(-0.5 * (phi / dphi_w) ** 2)
    ax = env * np.cos(3.0 * phi)
    ay = env * np.sin(3.0 * phi)
    dax = env * (-(phi / dphi_w ** 2) * np.cos(3.0 * phi) - 3.0 * np.sin(3.0 * phi))
    day = env * (-(phi / dphi_w ** 2) * np.sin(3.0 * phi) + 3.0 * np.cos(3.0 * phi))
    px, py = 1.7, -0.9
    work = np.trapezoid((px - ax) * dax + (py - ay) * day, phi)
    print(f"  Lawson-Woodward classical work integral int dphi pi_perp . a'_perp = {work:.3e} (rel to a0^2: {abs(work)/2500:.3e})")
    assert abs(work) / 2500.0 < 1e-13

    # 1c. Exact classical relativistic Landau-Lifshitz (LL) ODE in finite CP & LP Gaussian pulses:
    # Verifies exact energy-momentum balance N_A(E) == N_A(Pz) == W_work, the finite-pulse
    # ponderomotive-return factor of 1/2 (dN_A^net/dphi -> (1/3) alpha a_0^4 in CP, NOT 2/3),
    # and the exact LP phase-quadrature factor <sin^2(phi) cos^2(phi)> = 1/8!
    for pol, expected_ratio in [("CP", 1.0), ("LP", 0.125)]:
        a0_ll, dphi_ll, tau0_ll, b0_ll = 50.0, 20.0, 1e-8, 2.0

        def _rhs(phi_v, y_v):
            u0, ux, uy, uz, E_rad, Pz_rad, W_w = y_v
            ku = u0 - uz
            ev = np.exp(-0.5 * (phi_v / dphi_ll) ** 2)
            evp = -(phi_v / dphi_ll ** 2) * ev
            evpp = ((phi_v / dphi_ll ** 2) ** 2 - 1.0 / dphi_ll ** 2) * ev
            cp, sp = np.cos(phi_v), np.sin(phi_v)
            if pol == "CP":
                axp = a0_ll * (evp * cp - ev * sp)
                ayp = a0_ll * (evp * sp + ev * cp)
                axpp = a0_ll * ((evpp - ev) * cp - 2.0 * evp * sp)
                aypp = a0_ll * ((evpp - ev) * sp + 2.0 * evp * cp)
            else:
                axp = a0_ll * (evp * sp + ev * cp)
                ayp = 0.0
                axpp = a0_ll * ((evpp - ev) * sp + 2.0 * evp * cp)
                aypp = 0.0
            ap2 = axp ** 2 + ayp ** 2
            f0 = -(axp * ux + ayp * uy)
            fp0 = -(axpp * ux + aypp * uy)
            du0 = f0 / ku + tau0_ll * (fp0 + ap2 - ku * ap2 * u0)
            dux = -axp + tau0_ll * (-axpp * ku - ku * ap2 * ux)
            duy = -ayp + tau0_ll * (-aypp * ku - ku * ap2 * uy)
            duz = f0 / ku + tau0_ll * (fp0 + ap2 - ku * ap2 * uz)
            return [du0, dux, duy, duz, tau0_ll * ku * ap2 * u0, tau0_ll * ku * ap2 * uz, f0 / ku]

        u0_i = 0.5 * (b0_ll + 1.0 / b0_ll)
        uz_i = 0.5 * (1.0 / b0_ll - b0_ll)
        sol = integrate.solve_ivp(
            _rhs, [-9.0 * dphi_ll, 9.0 * dphi_ll], [u0_i, 0.0, 0.0, uz_i, 0.0, 0.0, 0.0],
            rtol=1e-11, atol=1e-13, method="DOP853",
        )
        u0_f, _, _, uz_f, E_rad, Pz_rad, W_w = sol.y[:, -1]
        N_A_E = (u0_f - u0_i) + E_rad
        N_A_P = (uz_f - uz_i) + Pz_rad
        I4 = a0_ll ** 4 * np.sqrt(np.pi / 2.0) * dphi_ll
        ratio = N_A_E / ((1.0 / 3.0) * (1.5 * tau0_ll) * I4)
        print(
            f"  Finite-pulse LL ({pol}, a0=50): N_A(E)={N_A_E:.6e}, N_A(Pz)={N_A_P:.6e}, "
            f"W_work={W_w:.6e}, N_A/((1/3)alpha I4)={ratio:.6f} (expected {expected_ratio:.3f})"
        )
        assert abs(N_A_E - N_A_P) / N_A_E < 1e-8
        assert abs(N_A_E - W_w) / N_A_E < 1e-7
        assert abs(ratio - expected_ratio) / expected_ratio < 1e-2

    print("  [PASS] Test 1 passed.\n")


# ---------------------------------------------------------------------------
# TEST 2: Exact high-chi NLC & NBW rates and absorbed laser-photon moments
# ---------------------------------------------------------------------------
def test_2_nlc_nbw_depletion():
    print("=" * 72)
    print("TEST 2: High-chi NLC & NBW rates and absorbed-photon moments")
    print("=" * 72)

    # 2a. Exact Mellin/Bessel identity int_0^inf z^(-1/2) (-Ai'(z)) dz = 1/sqrt(3)
    i_half, err = integrate.quad(lambda z: z ** (-0.5) * (-special.airy(z)[1]), 0.0, 30.0, limit=300)
    exact_i_half = 1.0 / np.sqrt(3.0)
    print(f"  int_0^inf z^(-1/2) (-Ai'(z)) dz = {i_half:.12f}  (exact 1/sqrt(3) = {exact_i_half:.12f})")
    assert abs(i_half - exact_i_half) < 1e-10

    # 2b. Exact NLC LCFA rate and u-moment at chi = 1e2, 1e3, 1e4, 1e5
    c_nlc_exact = 14.0 * special.gamma(2.0 / 3.0) / (9.0 * 3.0 ** (1.0 / 3.0))
    c_u_exact = 0.5 * np.sqrt(3.0)
    c_s_e_mono = c_u_exact / c_nlc_exact
    c_s_e_net = 0.5 * c_s_e_mono
    print(
        f"  C_NLC = {c_nlc_exact:.10f}, C_u = sqrt(3)/2 = {c_u_exact:.10f}, "
        f"<N_A^net>_e/(a0^3/chi^(2/3)) = {c_s_e_net:.10f} (mono <s_e> = {c_s_e_mono:.10f})"
    )

    # High-precision quadrature in t = ln(u) resolving both u ~ 1 (rate) and u ~ chi (u-moment)
    ut_nlc, wt_nlc = np.polynomial.legendre.leggauss(500)
    for chi in [1e3, 1e4, 1e5, 1e6]:
        t_lo, t_hi = np.log(1e-18), np.log(80.0 * chi)
        t_g = 0.5 * (t_hi - t_lo) * ut_nlc + 0.5 * (t_hi + t_lo)
        wt_g = 0.5 * (t_hi - t_lo) * wt_nlc
        u = np.exp(t_g)
        z = (u / chi) ** (2.0 / 3.0)
        m = z <= 80.0
        um, zm, wm = u[m], z[m], wt_g[m]
        ai1_m = ai1_exact_vec(zm)
        aip_m = special.airy(zm)[1]
        bracket = -(ai1_m + (2.0 / zm) * (1.0 + 0.5 * um ** 2 / (1.0 + um)) * aip_m)
        # du = u dt
        dP_dt = bracket * um / (1.0 + um) ** 2
        rate_nlc = np.sum(wm * dP_dt)
        u_mom = np.sum(wm * um * dP_dt)
        print(
            f"    NLC chi={chi:7.0e}: rate/chi^(2/3)={rate_nlc/chi**(2/3):.8f} "
            f"(rel err={(rate_nlc/chi**(2/3)-c_nlc_exact)/c_nlc_exact:+.2e}), "
            f"u_mom/chi={u_mom/chi:.8f} (rel err={(u_mom/chi-c_u_exact)/c_u_exact:+.2e})"
        )
        if chi == 1e6:
            assert abs(rate_nlc / chi ** (2.0 / 3.0) - c_nlc_exact) / c_nlc_exact < 5e-4
            assert abs(u_mom / chi - c_u_exact) / c_u_exact < 1.5e-2

    # 2c. Direct check against Seipt et al. (1605.00633) Eq. (133) CP monochromatic NLC spectrum dP^e/ds
    # Rewrite 1 - 4*(a0^2/(1+a0^2))*t*(1-t) = (1 + 4*a0^2*(t-0.5)^2)/(1+a0^2) to eliminate catastrophic cancellation!
    def seipt_cp_nlc(s, a0, chi):
        mstar2 = 1.0 + a0 ** 2
        b = chi / a0
        u1 = 2.0 * b / mstar2
        fac = (2.0 / s) ** (2.0 / 3.0)
        # Peak in y = t - 0.5 has width dy ~ sqrt(1+a0^2)/(2 a0) * (2/s)^(1/3) * sqrt(eta_cut)
        dy_max = min(0.5, 4.0 * np.sqrt(mstar2) / a0 * (2.0 / s) ** (1.0 / 3.0))
        y = dy_max * _UG48
        wy = dy_max * _WG48
        t = 0.5 + y
        eta = (s / 2.0) ** (2.0 / 3.0) * (1.0 + 4.0 * a0 ** 2 * y ** 2) / mstar2
        m = eta < 45.0
        if not np.any(m):
            return 0.0
        em, tm, wym = eta[m], t[m], wy[m]
        ai, aip, _, _ = special.airy(em)
        u = s * u1 * tm
        br = -ai ** 2 + a0 ** 2 * fac * (1.0 + 0.5 * u ** 2 / (1.0 + u)) * (em * ai ** 2 + aip ** 2)
        return (4.0 / mstar2) * s * fac * np.sum(wym * br / (1.0 + u) ** 2)

    a0_t, chi_t = 1e5, 1e5
    b_t = chi_t / a0_t
    ln_s = np.linspace(np.log(1e2), np.log(1e3 * a0_t ** 3), 400)
    s_g = np.exp(ln_s)
    v_nlc = np.array([seipt_cp_nlc(s, a0_t, chi_t) for s in s_g])
    Z_cp = np.trapezoid(v_nlc * s_g, ln_s)
    S1_cp = np.trapezoid(v_nlc * s_g ** 2, ln_s)
    # Note: dP/dt = 2*omega * dP/dphi => Z_cp * b / chi^(2/3) -> 2*C_NLC, S1_cp / (a0^4/chi) -> sqrt(3)
    print(
        f"  Seipt CP Eq.(133) at a0=1e5, chi=1e5: Z*b/chi^(2/3)={Z_cp*b_t/chi_t**(2/3):.6f} "
        f"(2*C_NLC={2*c_nlc_exact:.6f}), S1/(a0^4/chi)={S1_cp/(a0_t**4/chi_t):.6f} (sqrt(3)={np.sqrt(3):.6f}), "
        f"<s_mono>/(a0^3/chi^(2/3))={(S1_cp/Z_cp)/(a0_t**3/chi_t**(2/3)):.6f} (asymp={c_s_e_mono:.6f})"
    )
    assert abs(Z_cp * b_t / chi_t ** (2.0 / 3.0) - 2.0 * c_nlc_exact) / (2.0 * c_nlc_exact) < 0.02
    assert abs(S1_cp / (a0_t ** 4 / chi_t) - np.sqrt(3)) / np.sqrt(3) < 0.03
    assert abs((S1_cp / Z_cp) / (a0_t ** 3 / chi_t ** (2.0 / 3.0)) - c_s_e_mono) / c_s_e_mono < 0.02

    # 2d. High-chi NBW rate, optical theorem match with pi_{1,2}(chi_l), and absorbed-photon moment
    c_nbw_exact = (
        (5.0 * np.sqrt(3.0) / (2.0 * 6.0 ** (4.0 / 3.0) * np.sqrt(np.pi)))
        * (special.gamma(2.0 / 3.0) ** 2 / special.gamma(13.0 / 6.0))
    )
    c_nbw_beta = (-special.airy(0.0)[1]) * (5.0 / 7.0) * special.beta(2.0 / 3.0, 2.0 / 3.0)
    c_s_g_mono = np.sqrt(3.0) / c_nbw_exact
    c_s_g_net = 0.5 * c_s_g_mono
    print(
        f"  C_NBW (from Pi_avg) = {c_nbw_exact:.10f}, (from Beta) = {c_nbw_beta:.10f}, "
        f"<N_A^net>_g/(a0^3/chi^(2/3)) = {c_s_g_net:.10f} (mono <s_g> = {c_s_g_mono:.10f})"
    )
    assert abs(c_nbw_exact - c_nbw_beta) < 1e-12

    # Polarized NBW rate & absorbed-photon moment via t-substitution f = 1/(1+e^t)
    ut, wt = np.polynomial.legendre.leggauss(220)

    def nbw_pol_rates_and_s(chi_l):
        t_max = max(6.0, np.log(500.0 * chi_l) + 4.0)
        t = 0.5 * t_max * (ut + 1.0)
        w = 0.5 * t_max * wt
        v = 4.0 * np.cosh(0.5 * t) ** 2  # = 1 / (f(1-f))
        zeta = (v / chi_l) ** (2.0 / 3.0)
        m = zeta <= 85.0
        if not np.any(m):
            return 0.0, 0.0, 0.0, 0.0
        zm, wm, vm = zeta[m], w[m], v[m]
        ai1 = ai1_exact_vec(zm)
        aip = special.airy(zm)[1]
        b1 = ai1 + (3.0 / zm - chi_l * np.sqrt(zm)) * aip
        b2 = ai1 + (1.0 / zm - chi_l * np.sqrt(zm)) * aip
        # df = dt / v, factor 2 for symmetry f <-> 1-f
        W1 = 2.0 * np.sum(wm * b1 / vm)
        W2 = 2.0 * np.sum(wm * b2 / vm)
        # s(f) / a0^3 = v / chi_l, so s(f) df / a0^3 = dt / chi_l
        S1 = (2.0 / chi_l) * np.sum(wm * b1)
        S2 = (2.0 / chi_l) * np.sum(wm * b2)
        return W1, W2, S1, S2

    print("  Optical theorem check W_i(chi_l) == -Im pi_i(chi_l) for polarized NBW:")
    for c in [0.5, 2.0, 10.0, 100.0, 1000.0]:
        W1, W2, S1, S2 = nbw_pol_rates_and_s(c)
        p1, p2 = pi_12_ccf(c)
        r1 = W1 / (-p1.imag)
        r2 = W2 / (-p2.imag)
        print(f"    chi_l={c:6.1f}: W1/(-Im pi1)={r1:.9f}, W2/(-Im pi2)={r2:.9f}")
        assert abs(r1 - 1.0) < 1e-6 and abs(r2 - 1.0) < 1e-6

    W1_big, W2_big, S1_big, S2_big = nbw_pol_rates_and_s(1e6)
    W_unp_big = 0.5 * (W1_big + W2_big)
    S_unp_big = 0.5 * (S1_big + S2_big)
    print(
        f"  NBW at chi=1e6: W_unp/chi^(2/3)={W_unp_big/1e4:.8f} (C_NBW={c_nbw_exact:.8f}), "
        f"S_unp_mono={S_unp_big:.8f} (sqrt(3)={np.sqrt(3):.8f}), "
        f"<s_mono>_g/(a0^3/chi^(2/3))={(S_unp_big/W_unp_big)*1e4:.6f} (asymp={c_s_g_mono:.6f})"
    )
    assert abs(W_unp_big / 1e4 - c_nbw_exact) / c_nbw_exact < 2e-3
    assert abs(S_unp_big - np.sqrt(3.0)) / np.sqrt(3.0) < 0.02
    print("  [PASS] Test 2 passed.\n")
    return nbw_pol_rates_and_s


# ---------------------------------------------------------------------------
# TEST 3: MMF (2003.06909) bubble-chain resummation & trident depletion
# ---------------------------------------------------------------------------
def test_3_mmf_bubble_resummation(nbw_pol_rates_and_s):
    print("=" * 72)
    print("TEST 3: Mironov-Meuren-Fedotov bubble resummation & trident depletion")
    print("=" * 72)

    # 3a. Verify low-chi_l Heisenberg-Euler limits of pi_{1,2}(chi_l)
    p1_he, p2_he = pi_12_ccf(0.005)
    he1_exact = -4.0 / (45.0 * np.pi)
    he2_exact = -7.0 / (45.0 * np.pi)
    print(
        f"  HE limit chi_l=0.005: Re(pi1)/chi^2={p1_he.real/0.005**2:.8f} (exact {he1_exact:.8f}), "
        f"Re(pi2)/chi^2={p2_he.real/0.005**2:.8f} (exact {he2_exact:.8f})"
    )
    assert abs(p1_he.real / 0.005 ** 2 - he1_exact) / abs(he1_exact) < 5e-4
    assert abs(p2_he.real / 0.005 ** 2 - he2_exact) / abs(he2_exact) < 5e-4

    # 3b. Verify delta M^(II) photon-emission channel reduction (MMF Eq. 630-631)
    c_m0 = np.exp(-1j * np.pi / 3.0) * (28.0 * 3.0 ** (1.0 / 6.0) / 27.0) * special.gamma(2.0 / 3.0)
    c_m2 = (
        np.exp(1j * 5.0 * np.pi / 6.0)
        * (3.0 ** (5.0 / 6.0) / (2.0 * np.sqrt(np.pi)))
        * special.gamma(5.0 / 6.0)
        * (3.0 * np.sqrt(K1_MMF) + np.sqrt(K2_MMF))
    )
    frac_im_reduction = (-c_m2.imag * np.sqrt(ALPHA)) / (-c_m0.imag)
    print(f"  MMF M^(0) coeff  = {c_m0.real:+.6f} {c_m0.imag:+.6f}i (published: +0.843 - 1.461i)")
    print(f"  MMF dM^(II) coeff= {c_m2.real:+.6f} {c_m2.imag:+.6f}i (published: -0.995 + 1.72i)")
    print(f"  dM^(II) NLC rate modification at g >> 1: {100*frac_im_reduction:+.2f}% (reduces depletion)")
    assert abs(c_m0.real - 0.8432) < 1e-3 and abs(c_m2.real - (-0.995)) < 2e-3
    assert frac_im_reduction < 0.0  # confirms suppression, not enhancement

    # 3c. Reproduce MMF Eq. (680) C_{1,2}^(III) over (0, inf) with analytic upper tail
    chi_lo = np.linspace(1e-5, 0.05, 150)
    ln_hi = np.linspace(np.log(0.05), np.log(1e5), 400)
    chi_hi = np.exp(ln_hi)

    p1_lo, p2_lo = zip(*[pi_12_ccf(c) for c in chi_lo])
    p1_lo, p2_lo = np.array(p1_lo), np.array(p2_lo)
    p1_hi, p2_hi = zip(*[pi_12_ccf(c) for c in chi_hi])
    p1_hi, p2_hi = np.array(p1_hi), np.array(p2_hi)

    v1_lo = (1.0 / (2.0 * np.pi)) * (p1_lo / chi_lo ** 2) * special.exp1(1j * ALPHA * p1_lo / chi_lo ** (2.0 / 3.0))
    v2_lo = (1.0 / (2.0 * np.pi)) * (p2_lo / chi_lo ** 2) * special.exp1(1j * ALPHA * p2_lo / chi_lo ** (2.0 / 3.0))
    v1_hi = (1.0 / (2.0 * np.pi)) * (p1_hi / chi_hi) * special.exp1(1j * ALPHA * p1_hi / chi_hi ** (2.0 / 3.0))
    v2_hi = (1.0 / (2.0 * np.pi)) * (p2_hi / chi_hi) * special.exp1(1j * ALPHA * p2_hi / chi_hi ** (2.0 / 3.0))

    chi_max = 1e5
    tail1 = (1.0 / (2.0 * np.pi)) * K1_MMF * special.exp1(1j * ALPHA * K1_MMF) * 3.0 * chi_max ** (-1.0 / 3.0)
    tail2 = (1.0 / (2.0 * np.pi)) * K2_MMF * special.exp1(1j * ALPHA * K2_MMF) * 3.0 * chi_max ** (-1.0 / 3.0)

    C1_III = np.trapezoid(v1_lo, chi_lo) + np.trapezoid(v1_hi, ln_hi) + tail1
    C2_III = np.trapezoid(v2_lo, chi_lo) + np.trapezoid(v2_hi, ln_hi) + tail2
    C_III = C1_III + C2_III
    print(f"  MMF Eq.(680) C1^(III) = {C1_III.real:+.6f} {C1_III.imag:+.6f}i  (published: -0.0395 - 0.472i)")
    print(f"  MMF Eq.(680) C2^(III) = {C2_III.real:+.6f} {C2_III.imag:+.6f}i  (published: -0.0634 - 0.703i)")
    print(f"  MMF Eq.(688) Sum      = {C_III.real:+.6f} {C_III.imag:+.6f}i  (published: -0.103  - 1.18i)")
    assert abs(C1_III.imag - (-0.472)) < 2e-3 and abs(C2_III.imag - (-0.703)) < 2e-3

    # 3d. Exact pair-cut bubble-resummed trident laser-photon absorption constant K_trid & C_trid
    k1_arr = np.zeros_like(chi_hi)
    k2_arr = np.zeros_like(chi_hi)
    r_pair_arr = np.zeros_like(chi_hi)
    for idx, c in enumerate(chi_hi):
        p1, p2 = p1_hi[idx], p2_hi[idx]
        _, _, s1, s2 = nbw_pol_rates_and_s(c)
        re_e1_1 = special.exp1(1j * ALPHA * p1 / c ** (2.0 / 3.0)).real
        re_e1_2 = special.exp1(1j * ALPHA * p2 / c ** (2.0 / 3.0)).real
        k1_arr[idx] = (1.0 / (2.0 * np.pi)) * (s1 / c) * re_e1_1
        k2_arr[idx] = (1.0 / (2.0 * np.pi)) * (s2 / c) * re_e1_2
        r_pair_arr[idx] = (1.0 / (2.0 * np.pi)) * ((-p1.imag * re_e1_1 - p2.imag * re_e1_2) / c)

    tail_k1 = (1.0 / (2.0 * np.pi)) * np.sqrt(3.0) * special.exp1(1j * ALPHA * K1_MMF).real / chi_max
    tail_k2 = (1.0 / (2.0 * np.pi)) * np.sqrt(3.0) * special.exp1(1j * ALPHA * K2_MMF).real / chi_max
    K_trid_1 = np.trapezoid(k1_arr, ln_hi) + tail_k1
    K_trid_2 = np.trapezoid(k2_arr, ln_hi) + tail_k2
    K_trid_mono = K_trid_1 + K_trid_2
    K_trid_net = 0.5 * K_trid_mono
    R_pair = np.trapezoid(r_pair_arr, ln_hi)
    C_trid_mono = 4.0 * np.sqrt(2.0) * K_trid_mono
    C_trid_net = 0.5 * C_trid_mono
    enh_ratio_g1 = K_trid_mono / np.sqrt(ALPHA)

    print(f"  Pair-cut trident rate coeff R_pair = {R_pair:.6f} ({100*R_pair/(-C_III.imag):.2f}% of -Im C_III)")
    print(f"  K_trid^net = {K_trid_net:.6f} (mono: K1={K_trid_1:.6f}, K2={K_trid_2:.6f}, K_mono={K_trid_mono:.6f})")
    print(f"  Effective <N_A^net>_trid/a0^3 = {K_trid_net/R_pair:.6f} (mono <s_trid>/a0^3 = {K_trid_mono/R_pair:.6f})")
    print(f"  C_trid^net = 4*sqrt(2)*K_trid^net = {C_trid_net:.6f} (mono C_trid = {C_trid_mono:.6f})")
    print(f"  Trident/NLC depletion enhancement ratio = (K_trid^mono/sqrt(alpha)) g^(3/2) = {enh_ratio_g1:.4f} * g^(3/2)")
    print(
        f"  At eps_E=1, kappa_perp=1: delta_depl^net(trid,resum) = {C_trid_net * ALPHA**3:.6e} << 1 "
        f"(in-pulse mono: {C_trid_mono * ALPHA**3:.6e})"
    )
    assert 0.38 < K_trid_net < 0.395 and 2.15 < C_trid_net < 2.23
    assert C_trid_net * ALPHA ** 3 < 1e-6
    print("  [PASS] Test 3 passed.\n")
    return K_trid_net, C_trid_net, -C_III.imag


# ---------------------------------------------------------------------------
# TEST 4: 3D Gaussian pulse integrals, intensive-vs-extensive waist scaling, LP/CP
# ---------------------------------------------------------------------------
def test_4_pulse_scaling(K_trid, C_trid):
    print("=" * 72)
    print("TEST 4: 3D Gaussian pulse integrals, intensive vs extensive scaling, LP/CP")
    print("=" * 72)

    # 4a. Direct numerical 3D integration of CP Gaussian pulse energy E_L and N_L
    # |E|^2 = E0^2 exp(-2 r^2 / w0^2) exp(-phi^2 / dphi^2), dz = dphi/omega
    w0, dphi_val = 3.7, 15.0
    I_r, _ = integrate.quad(lambda r: 2.0 * np.pi * r * np.exp(-2.0 * (r / w0) ** 2), 0.0, 20.0 * w0)
    I_phi, _ = integrate.quad(lambda p: np.exp(-(p / dphi_val) ** 2), -10.0 * dphi_val, 10.0 * dphi_val)
    vol_num = I_r * I_phi
    vol_ana = 0.5 * np.pi ** 1.5 * w0 ** 2 * dphi_val
    assert abs(vol_num - vol_ana) / vol_ana < 1e-12

    # Absorbed photon envelope integrals: int exp(-3/2 phi^2/dphi^2) dphi and int exp(-2 phi^2/dphi^2) dphi
    I_env3, _ = integrate.quad(lambda p: np.exp(-1.5 * (p / dphi_val) ** 2), -10.0 * dphi_val, 10.0 * dphi_val)
    I_env4, _ = integrate.quad(lambda p: np.exp(-2.0 * (p / dphi_val) ** 2), -10.0 * dphi_val, 10.0 * dphi_val)
    I_env23, _ = integrate.quad(lambda p: np.exp(-(1.0 / 3.0) * (p / dphi_val) ** 2), -15.0 * dphi_val, 15.0 * dphi_val)
    assert abs(I_env3 - np.sqrt(2.0 * np.pi / 3.0) * dphi_val) / I_env3 < 1e-12
    assert abs(I_env4 - np.sqrt(np.pi / 2.0) * dphi_val) / I_env4 < 1e-12
    assert abs(I_env23 - np.sqrt(3.0 * np.pi) * dphi_val) / I_env23 < 1e-12

    # Check exact cancellation of dphi in delta_depl^net(e), delta_depl^net(gamma), delta_depl^net(trid)
    # Using numerical ratio (sqrt(3)/4 * I_env3) / (vol_ana / (4 pi w0^2))
    pref_e_num = (0.25 * np.sqrt(3.0) * I_env3) / ((0.5 * np.pi ** 1.5 * dphi_val) / (4.0 * np.pi))
    pref_e_ana = 2.0 * np.sqrt(2.0)
    print(f"  CP Gaussian pulse net NLC depletion prefactor: num={pref_e_num:.10f}, exact 2*sqrt(2)={pref_e_ana:.10f}")
    assert abs(pref_e_num - pref_e_ana) < 1e-11

    # 4b. Verify exact LP/CP cycle-average ratios (accounting for A_perp ~ sin(phi) vs E_perp ~ cos(phi)):
    # High-chi NLC/NBW: <sin^2(phi)|cos(phi)|>/<cos^2(phi)> = 4/(3 pi); classical NLC & trident: <sin^2 cos^2>/<cos^2> = 1/4
    avg_cos2, _ = integrate.quad(lambda x: np.cos(x) ** 2, 0, 2 * np.pi)
    avg_sin2_cos, _ = integrate.quad(lambda x: (np.sin(x) ** 2) * abs(np.cos(x)), 0, 2 * np.pi)
    avg_sin2_cos2, _ = integrate.quad(lambda x: (np.sin(x) ** 2) * (np.cos(x) ** 2), 0, 2 * np.pi)
    lp_cp_nlc = (avg_sin2_cos / (2 * np.pi)) / (avg_cos2 / (2 * np.pi))
    lp_cp_trid = (avg_sin2_cos2 / (2 * np.pi)) / (avg_cos2 / (2 * np.pi))
    print(f"  LP/CP net ratio (high-chi NLC/NBW) = {lp_cp_nlc:.10f} (exact 4/(3pi) = {4/(3*np.pi):.10f})")
    print(f"  LP/CP net ratio (trident & cl.NLC) = {lp_cp_trid:.10f} (exact 1/4     = 0.2500000000)")
    assert abs(lp_cp_nlc - 4.0 / (3.0 * np.pi)) < 1e-12
    assert abs(lp_cp_trid - 0.25) < 1e-12

    # 4c. Intensive vs extensive waist scaling test (fixed E0/E_S=0.1, g=2, N_b=1, vary kappa_perp)
    eps_E = 0.1
    g_fixed = 2.0
    print("  Intensive g vs extensive delta_depl as transverse waist kappa_perp -> inf:")
    for kp in [1.0, 10.0, 100.0, 1000.0]:
        d_trid = C_trid * ALPHA ** 3 * eps_E ** 2 / kp ** 2
        g_bar = g_fixed * (1.0 - d_trid) ** (2.0 / 3.0)
        print(f"    kappa_perp={kp:6.1f}: g={g_fixed:.6f}, delta_trid={d_trid:.3e}, g_bar/g={g_bar/g_fixed:.12f}")
        assert abs(g_bar / g_fixed - 1.0) < 1e-7
    print("  [PASS] Test 4 passed.\n")


# ---------------------------------------------------------------------------
# TEST 5: Coherent-state orthogonality vs field-depletion dichotomy
# ---------------------------------------------------------------------------
def test_5_coherent_orthogonality():
    print("=" * 72)
    print("TEST 5: Coherent-state orthogonality vs field-depletion dichotomy")
    print("=" * 72)

    # Exact Fock-space verification of |<z | E_-^s | z>|^2 -> exp(-s^2/(4 N_L)),
    # |<z_f | E_-^s | z>|^2 -> 1 - O(s^2/N_L^2), and unitarity sum_k |<z_k | E_-^s | z>|^2 = 1.
    for N_L, s in [(400.0, 20), (1600.0, 40), (3600.0, 60)]:
        # Fixed D_orth = s^2/(4 N_L) = 0.25 while s/N_L -> 0!
        D_orth = s ** 2 / (4.0 * N_L)
        z = np.sqrt(N_L)
        dim = int(N_L + 10.0 * np.sqrt(N_L) + s + 50)
        n = np.arange(dim)
        c = np.exp(-0.5 * N_L + n * np.log(z) - 0.5 * special.gammaln(n + 1))
        psi = np.zeros(dim)
        psi[: dim - s] = c[s:]
        ov_undepl = float(np.dot(c, psi) ** 2)
        zf = np.sqrt(N_L - s)
        cf = np.exp(-0.5 * (N_L - s) + n * np.log(zf) - 0.5 * special.gammaln(n + 1))
        ov_depl = float(np.dot(cf, psi) ** 2)

        # Displaced Fock states |z_k> = D(z) |k> via exact recurrence
        zk = c.copy()
        psum = 0.0
        p_k = []
        for k in range(12):
            pk = float(np.dot(zk, psi) ** 2)
            p_k.append(pk)
            psum += pk
            zk_next = np.zeros(dim)
            zk_next[1:] = np.sqrt(np.arange(1, dim)) * zk[:-1]
            zk_next -= z * zk
            zk = zk_next / np.sqrt(k + 1)

        poiss0 = np.exp(-D_orth)
        poiss1 = D_orth * np.exp(-D_orth)
        print(
            f"  N_L={N_L:6.0f}, s={s:2d} (s/N_L={s/N_L:.4f}, D_orth={D_orth:.2f}): "
            f"P(z->z)={ov_undepl:.6f} [e^-D={poiss0:.6f}], P(z->z_f)={ov_depl:.6f}, "
            f"P(k=1)={p_k[1]:.6f} [Poiss={poiss1:.6f}], sum_k P_k={psum:.10f}"
        )
        assert abs(ov_undepl - poiss0) < 2e-3
        assert ov_depl > 0.999
        assert abs(psum - 1.0) < 1e-8

    # Check high-D_orth case (D_orth = 9.0, s/N_L = 0.12): exponential suppression of exclusive overlap,
    # yet total inclusive sum over displaced Fock states stays 1!
    N_L, s = 2500.0, 300
    D_orth = s ** 2 / (4.0 * N_L)
    z = np.sqrt(N_L)
    dim = 3600
    n = np.arange(dim)
    c = np.exp(-0.5 * N_L + n * np.log(z) - 0.5 * special.gammaln(n + 1))
    psi = np.zeros(dim)
    psi[: dim - s] = c[s:]
    ov_undepl = float(np.dot(c, psi) ** 2)
    zf = np.sqrt(N_L - s)
    cf = np.exp(-0.5 * (N_L - s) + n * np.log(zf) - 0.5 * special.gammaln(n + 1))
    ov_depl = float(np.dot(cf, psi) ** 2)
    print(
        f"  Orthogonality regime N_L={N_L:.0f}, s={s} (D_orth={D_orth:.1f}, s/N_L={s/N_L:.2f}): "
        f"P(z->z)={ov_undepl:.3e} [e^-D={np.exp(-D_orth):.3e}], P(z->z_f)={ov_depl:.6f}"
    )
    assert ov_undepl < 2e-4 and ov_depl > 0.995
    print("  [PASS] Test 5 passed.\n")


# ---------------------------------------------------------------------------
# TEST 6: Complete 7-benchmark phase-diagram table & shower upper bound
# ---------------------------------------------------------------------------
def test_6_benchmarks_and_bounds(K_trid_net, C_trid_net, im_c_iii):
    print("=" * 72)
    print("TEST 6: Complete 7-benchmark phase diagram, RR & shower cascade bounds")
    print("=" * 72)

    c_nlc = 14.0 * special.gamma(2.0 / 3.0) / (9.0 * 3.0 ** (1.0 / 3.0))

    # (label, omega_eV, eps_E, E_GeV, kappa_perp, dphi, N_b, expected_regime)
    benchmarks = [
        ("B1 (Fedotov Tab.1a)", 1.55, 1e-3, 800.0, 2 * np.pi, 20 * np.pi, 1.0, "IIIa"),
        ("B2 (Fedotov Tab.1b)", 1.55, 1e-2, 80.0, 2 * np.pi, 20 * np.pi, 1.0, "IIIa"),
        ("B3 (Fedotov Tab.1c)", 1.55, 1e-1, 8.0, 2 * np.pi, 20 * np.pi, 1.0, "IIIb"),
        ("B4 (Fedotov Tab.1d)", 1.55, 1.0, 0.8, 2 * np.pi, 20 * np.pi, 1.0, "IIIb/Schwinger"),
        ("B5 (XUV no-cascade RN)", 155.0, 0.05, 65.6, 2 * np.pi, 4.0, 1.0, "IIIa (no RR)"),
        ("B6 (High-E non-LCFA)", 1.55, 1e-5, 80000.0, 2 * np.pi, 20 * np.pi, 1.0, "II"),
        ("B7 (10 nC dense bunch)", 1.55, 1e-1, 8.0, 2 * np.pi, 20 * np.pi, 6.24e10, "IV"),
    ]

    header = (
        f"{'Benchmark':23s} | {'a0':8s} | {'chi':7s} | {'g':5s} | {'a0/chi^1/3':10s} | "
        f"{'P_NLC':7s} | {'d_NLC':8s} | {'d_trid':8s} | {'D_orth(e)':9s} | {'D_orth(t)':9s} | {'Regime'}"
    )
    print(header)
    print("-" * len(header))

    for name, w_eV, eps_E, E_GeV, kp, dphi, N_b, reg in benchmarks:
        m_over_w = M_EV / w_eV
        gamma = (E_GeV * 1e9) / M_EV
        a0 = eps_E * m_over_w
        b = 2.0 * gamma / m_over_w
        chi = a0 * b
        g = ALPHA * chi ** (2.0 / 3.0)
        lcfa = a0 / chi ** (1.0 / 3.0)
        N_L = (np.sqrt(np.pi) / (8.0 * ALPHA)) * a0 ** 2 * m_over_w ** 2 * kp ** 2 * dphi
        P_nlc = c_nlc * np.sqrt(3.0 * np.pi) * (ALPHA * chi ** (2.0 / 3.0) / b) * dphi
        P_trid = im_c_iii * np.sqrt(2.0 * np.pi) * (ALPHA ** 2 * a0) * dphi
        # Finite-pulse asymptotic net absorbed laser photon counts (after ponderomotive return)
        N_A_nlc = 0.5 * np.sqrt(np.pi / 2.0) * (ALPHA * a0 ** 4 / chi) * dphi
        N_A_trid = K_trid_net * np.sqrt(np.pi / 2.0) * (ALPHA ** 2 * a0 ** 4) * dphi
        d_nlc = N_b * N_A_nlc / N_L
        d_trid = N_b * N_A_trid / N_L
        D_orth_nlc = (N_b * N_A_nlc) ** 2 / (4.0 * N_L)
        D_orth_trid = (N_b * N_A_trid) ** 2 / (4.0 * N_L)

        # Verify closed-form formulas match N_A^net / N_L identically!
        d_nlc_cf = N_b * 2.0 * np.sqrt(2.0) * ALPHA ** 3.5 * eps_E ** 2 / (g ** 1.5 * kp ** 2)
        d_trid_cf = N_b * C_trid_net * ALPHA ** 3 * eps_E ** 2 / kp ** 2
        D_orth_nlc_cf = (N_b ** 2) * (0.25 * np.sqrt(np.pi)) * (ALPHA ** 6 * eps_E ** 6 / (g ** 3 * kp ** 2)) * (m_over_w ** 4) * dphi
        assert abs(d_nlc - d_nlc_cf) / d_nlc < 1e-12
        assert abs(d_trid - d_trid_cf) / d_trid < 1e-12
        assert abs(D_orth_nlc - D_orth_nlc_cf) / D_orth_nlc < 1e-12

        print(
            f"{name:23s} | {a0:8.2e} | {chi:7.1f} | {g:5.2f} | {lcfa:10.1f} | "
            f"{P_nlc:7.2e} | {d_nlc:8.2e} | {d_trid:8.2e} | {D_orth_nlc:9.2e} | {D_orth_trid:9.2e} | {reg}"
        )

        # Specific regime assertions
        if "B1" in name:
            assert g > 1.5 and lcfa > 20 and d_trid < 5e-14 and D_orth_trid < 2e-7
        elif "B3" in name:
            assert g > 1.5 and d_trid < 5e-10 and D_orth_nlc > 3.2e2 and D_orth_trid > 1.0e5
        elif "B5" in name:
            dphi_f_III = 1.0 / (ALPHA * a0)
            assert g > 3.5 and lcfa > 6.5 and P_nlc < 1.0 and P_trid < 0.2 and dphi / dphi_f_III > 4.5 and d_trid < 1e-10
            print(f"    -> B5 no-cascade check: P_NLC={P_nlc:.3f} < 1, P_trid={P_trid:.3f} < 1, dphi/dphi_f^(III)={dphi/dphi_f_III:.2f}")
        elif "B6" in name:
            assert lcfa < 0.3
        elif "B7" in name:
            assert g > 1.5 and d_trid > 10.0

    # Uniform LCFA bound on single-electron net absorption function h_e^net(chi) = (1/(alpha a0^4)) dN_A^net(e)/dphi:
    ut_h, wt_h = np.polynomial.legendre.leggauss(300)
    chi_scan = [1e-3, 1e-2, 0.1, 0.5, 1.0, 2.0, 10.0, 100.0, 1000.0]
    h_vals = []
    for c in chi_scan:
        t_lo, t_hi = np.log(1e-12 * c), np.log(80.0 * c)
        tg = 0.5 * (t_hi - t_lo) * ut_h + 0.5 * (t_hi + t_lo)
        wg = 0.5 * (t_hi - t_lo) * wt_h
        u = np.exp(tg)
        z = (u / c) ** (2.0 / 3.0)
        m = z <= 80.0
        um, zm, wm = u[m], z[m], wg[m]
        br = -(ai1_exact_vec(zm) + (2.0 / zm) * (1.0 + 0.5 * um ** 2 / (1.0 + um)) * special.airy(zm)[1])
        # Factor 1/2 from exact finite-pulse net absorption N_A^net = (a0^3 / (2 chi)) u
        h_e_net = 0.5 * np.sum(wm * um ** 2 * br / (1.0 + um) ** 2) / (c ** 2)
        h_vals.append(h_e_net)
    # Verify strict monotonicity and supremum = 1/3 (exact classical Larmor finite-pulse limit chi -> 0+)
    assert all(h_vals[i] > h_vals[i + 1] for i in range(len(h_vals) - 1))
    assert abs(h_vals[0] - 1.0 / 3.0) < 2e-3 and h_vals[0] < 1.0 / 3.0
    h_at_1 = h_vals[chi_scan.index(1.0)]
    print(f"\n  Uniform LCFA net absorption bound: sup_(chi>0) h_e^net(chi) = h_e^net(0+) = 1/3 = {1/3:.6f} (h(1e-3)={h_vals[0]:.6f}, h(1)={h_at_1:.6f})")

    # Single-electron arbitrary-RR bound (M=1, any chi > 0) & traveling-wave shower bound (M <= chi_0):
    d_1e_rr_kp1 = (4.0 * np.sqrt(2.0) / 3.0) * ALPHA ** 2
    d_1e_rr_kp2pi = d_1e_rr_kp1 / (2.0 * np.pi) ** 2
    c_shower = (4.0 * np.sqrt(2.0) / 3.0) * np.sqrt(ALPHA)  # delta_shower <= c_shower * g_0^(3/2) * eps_E^2 / kp^2
    g_fed = ALPHA * (3131.1) ** (2.0 / 3.0)
    d_sh_b3 = c_shower * (g_fed ** 1.5) * (0.1 ** 2) / (2.0 * np.pi) ** 2
    d_sh_b4 = c_shower * (g_fed ** 1.5) * (1.0 ** 2) / (2.0 * np.pi) ** 2
    print(
        f"  Single-electron arbitrary-RR bound (M=1, eps_E<=1): delta_1e <= (4*sqrt(2)/3)*alpha^2/kp^2 = "
        f"{d_1e_rr_kp1:.3e} (kp=1), {d_1e_rr_kp2pi:.3e} (kp=2pi)"
    )
    print(
        f"  Traveling-wave shower bound (M<=chi_0): delta_shower <= {c_shower:.4f} * g_0^(3/2) * eps_E^2 / kp^2 "
        f"-> B3: {d_sh_b3:.2e}, B4: {d_sh_b4:.2e} (both << 1, and -> 0 as kp -> inf)"
    )
    assert d_1e_rr_kp1 < 1.1e-4 and d_sh_b3 < 1e-4 and d_sh_b4 < 1e-2

    # Critical bunch multiplicity N_b^crit for net O(1) depletion at kappa_perp = 2*pi:
    for eps_E in [1e-3, 1e-2, 1e-1, 1.0]:
        nb_trid = (2.0 * np.pi) ** 2 / (C_trid_net * ALPHA ** 3 * eps_E ** 2)
        nb_nlc_g1 = (2.0 * np.pi) ** 2 / (2.0 * np.sqrt(2.0) * ALPHA ** 3.5 * eps_E ** 2)
        print(
            f"  Critical bunch multiplicity (kp=2pi, eps_E={eps_E:5.0e}): "
            f"N_b^crit(trid,resum)={nb_trid:.3e}, N_b^crit(1-loop NLC, g=1)={nb_nlc_g1:.3e}"
        )
    print("  [PASS] Test 6 passed.\n")


def main():
    t0 = time.time()
    test_1_foundations()
    nbw_fn = test_2_nlc_nbw_depletion()
    K_trid_net, C_trid_net, im_c_iii = test_3_mmf_bubble_resummation(nbw_fn)
    test_4_pulse_scaling(K_trid_net, C_trid_net)
    test_5_coherent_orthogonality()
    test_6_benchmarks_and_bounds(K_trid_net, C_trid_net, im_c_iii)
    print("=" * 72)
    print(f"ALL 6 VERIFICATION SUITES PASSED in {time.time() - t0:.2f} s.")
    print("=" * 72)


if __name__ == "__main__":
    main()
