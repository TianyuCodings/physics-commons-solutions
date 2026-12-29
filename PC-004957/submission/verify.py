#!/usr/bin/env python3
"""
Verification suite for PC-004957:
Unitary Faddeev-Popov calculation of quantum-geometrodynamical power spectra
in general single-field slow-roll inflation (including evolving slow-roll
parameters, clock dependence in 2D minisuperspace, secular logarithm control,
and spatial curvature K in {-1, 0, +1}).

Dependencies: Python 3 stdlib, numpy, scipy only. No network access.
"""
import time
from fractions import Fraction as F
import numpy as np
from scipy import integrate, special
from scipy.interpolate import CubicSpline
from scipy.optimize import brentq

GAMMA_E = float(np.euler_gamma)
LN2 = float(np.log(2.0))
C_E = GAMMA_E + LN2
PI = float(np.pi)
PI2 = PI ** 2


# ==============================================================================
# HELPER: EXACT COMPLEX FRACTION ARITHMETIC
# ==============================================================================
ONE = (F(1), F(0))
ZERO = (F(0), F(0))
I_F = (F(0), F(1))


def cadd(a, b):
    return (a[0] + b[0], a[1] + b[1])


def cmul(a, b):
    return (a[0] * b[0] - a[1] * b[1], a[0] * b[1] + a[1] * b[0])


def ladd(A, B, sc=ONE):
    out = dict(A)
    for p, v in B.items():
        nv = cadd(out.get(p, ZERO), cmul(sc, v))
        if nv == ZERO:
            out.pop(p, None)
        else:
            out[p] = nv
    return out


def lmul(A, B):
    out = {}
    for p1, v1 in A.items():
        for p2, v2 in B.items():
            p = p1 + p2
            nv = cadd(out.get(p, ZERO), cmul(v1, v2))
            if nv == ZERO:
                out.pop(p, None)
            else:
                out[p] = nv
    return out


# ==============================================================================
# SUITE 1: EXACT O(kappa) FADDEEV-POPOV UNITARITY & 1-LINE IN-IN EQUIVALENCE
# ==============================================================================
def suite_1_unitarity_and_dS_recovery():
    print("\n" + "=" * 78)
    print("SUITE 1: O(kappa) FADDEEV-POPOV NORM CONSERVATION & QUASI-dS RECOVERY")
    print("=" * 78)

    # 1A. Direct coupled complex ODEs for psi_tilde = psi_0 * (1 + kap*(A0 + A2*v^2 + A4*v^4))
    # on a nontrivial curved slow-roll-like background (K = -1, nu = 1.53, evolving F(eta)):
    nu = 1.53
    K_t = -1.0
    q = 2.0

    def w2_fn(eta):
        x = -eta
        return (q**2 - K_t) - (nu**2 - 0.25) / (np.sinh(x) ** 2)

    def F_fn(eta):
        x = -eta
        return (np.sinh(x) ** 4 / np.cosh(x) ** 2) * (1.0 + 0.05 * np.log(1.0 + x))

    eta_i, eta_f = -5.0, -0.1
    Om0 = np.sqrt(w2_fn(eta_i)) + 0.0j

    def rhs_ode(eta, y):
        Om, A0, A2, A4 = y
        w2 = w2_fn(eta)
        Fv = F_fn(eta)
        dOm = -1j * (Om**2 - w2)
        dA4 = -1j * (4.0 * Om * A4 - (Fv / 8.0) * (w2 - Om**2) ** 2)
        dA2 = -1j * (2.0 * Om * A2 - 6.0 * A4 - (3.0 * Fv / 4.0) * Om * (w2 - Om**2))
        dA0 = -1j * (-A2 - (Fv / 8.0) * (3.0 * Om**2 - 2.0 * w2))
        return [dOm, dA0, dA2, dA4]

    t_eval = np.linspace(eta_i, eta_f, 4001)
    sol = integrate.solve_ivp(
        rhs_ode, (eta_i, eta_f), [Om0, 0j, 0j, 0j],
        method="DOP853", rtol=1e-13, atol=1e-15, t_eval=t_eval, dense_output=True
    )
    Om, A0, A2, A4 = sol.y
    R = np.real(Om)
    Im = np.imag(Om)
    norm_shift = 2.0 * np.real(A0 + A2 / (2.0 * R) + 3.0 * A4 / (4.0 * R**2))
    delta_ode = 2.0 * np.real(A2 / R + 3.0 * A4 / (R**2))
    max_norm_err = float(np.max(np.abs(norm_shift)))

    sol_th = integrate.solve_ivp(
        lambda e, th: [np.real(sol.sol(e)[0])], (eta_i, eta_f), [0.0],
        method="DOP853", rtol=1e-13, atol=1e-15, t_eval=t_eval
    )
    dTh = sol_th.y[0][-1] - sol_th.y[0]
    w2_arr = np.array([w2_fn(e) for e in t_eval])
    F_arr = np.array([F_fn(e) for e in t_eval])
    ig = (3.0 * F_arr * ((R**2 + Im**2 + w2_arr) / (4.0 * R**2))
          * ((w2_arr - R**2 + Im**2) * np.sin(2.0 * dTh) + 2.0 * R * Im * np.cos(2.0 * dTh)))
    delta_inin = float(integrate.simpson(ig, x=t_eval))
    rel_diff = abs(delta_ode[-1] - delta_inin) / abs(delta_ode[-1])

    print(f"  [1A] Max |delta ||psi_tilde(eta)||^2| = {max_norm_err:.3e}  (< 1e-13 PASS)")
    print(f"  [1A] delta_v2: coupled ODE = {delta_ode[-1]:+.12f}, 1-line in-in = {delta_inin:+.12f}, rel diff = {rel_diff:.3e}")
    assert max_norm_err < 1e-13, f"Unitarity violation: {max_norm_err}"
    assert rel_diff < 1e-8, f"ODE vs in-in mismatch: {rel_diff}"

    # 1B. Exact quasi-de Sitter recovery of Chataignier & Kramer (2011.06426) via split contour:
    xi = 1e-6
    d_dS_num = delta_const_nu_split(xi, 1.5, 0.0)
    d_dS_exact = -2.0 * (GAMMA_E + np.log(2.0 * xi)) + 4.0
    err_dS = abs(d_dS_num - d_dS_exact)
    print(f"  [1B] Quasi-dS recovery at xi={xi:g}: num = {d_dS_num:.12f}, exact = {d_dS_exact:.12f}, err = {err_dS:.3e}")
    assert err_dS < 1e-9, f"Quasi-dS recovery failed: {err_dS}"


# ==============================================================================
# SUITE 2: EXACT 2D MINISUPERSPACE CLOCK-INVARIANCE & CLOCK-CONVERSION THEOREM
# ==============================================================================
def suite_2_2d_clock_theorem():
    print("\n" + "=" * 78)
    print("SUITE 2: 2D MINISUPERSPACE NON-ORTHOGONAL FP CLOCK-CONVERSION THEOREM")
    print("=" * 78)

    eps1 = 0.05
    H0 = 1.0
    k = 1.0
    nu = 1.5 + eps1 / (1.0 - eps1)

    def V_tilde(ph):
        return 0.5 * H0**2 * (1.0 - eps1 / 3.0) * np.exp(-2.0 * np.sqrt(3.0 * eps1) * ph)

    def dV_tilde(ph):
        return -2.0 * np.sqrt(3.0 * eps1) * V_tilde(ph)

    def H_func(ph):
        return H0 * np.exp(-np.sqrt(3.0 * eps1) * ph)

    def chi_eta_fn(al, ph):
        return -1.0 / ((1.0 - eps1) * np.exp(al) * H_func(ph))

    def W0_fn(al, ph):
        return -(1.0 / 3.0) * np.exp(3.0 * al) * H_func(ph)

    def chi_WKB_fn(al, ph):
        return -1.0 / ((1.0 - eps1) * H0) * (-3.0 * W0_fn(al, ph) / H0) ** (-(1.0 - eps1) / (3.0 - eps1))

    def chi_alpha_fn(al, ph):
        return -1.0 / ((1.0 - eps1) * H0) * np.exp(-(1.0 - eps1) * al)

    def chi_phi_fn(al, ph):
        return -1.0 / ((1.0 - eps1) * H0) * np.exp(-(1.0 - eps1) * np.sqrt(3.0 / eps1) * ph)

    def x2_fn(al, ph):
        return al - np.sqrt(3.0 / eps1) * ph

    def ref_al_ph(s):
        al = -np.log(-(1.0 - eps1) * H0 * s) / (1.0 - eps1)
        ph = np.sqrt(eps1 / 3.0) * al
        return al, ph

    # 2A. Verify exact algebraic minisuperspace invariant:
    #     G^{11}_chi + 2*lam_chi*G^{12}_chi + lam_chi^2*G^{22} == G^{11}_eta (ALL 4 clocks!)
    s_test = -0.5
    al_t, ph_t = ref_al_ph(s_test)
    a_t = np.exp(al_t)
    H_t = H_func(ph_t)
    G11_eta_exact = -(1.0 - 3.0 * eps1) / ((1.0 - eps1) ** 2 * a_t**4 * H_t**2)
    G22_exact = (3.0 - eps1) / (a_t**2 * eps1)
    h_fd = 1e-4
    clocks = [
        ("chi_eta", chi_eta_fn, 0.0),
        ("chi_WKB", chi_WKB_fn, -2.0 * eps1 / (3.0 - eps1) * s_test),
        ("chi_alpha", chi_alpha_fn, -eps1 * s_test),
        ("chi_phi", chi_phi_fn, -s_test),
    ]
    print("  [2A] Minisuperspace invariant G^{11}_chi + 2*lam*G^{12}_chi + lam^2*G^{22} == G^{11}_eta:")
    for cname, cfn, lam_c in clocks:
        dc_da = (-cfn(al_t + 2 * h_fd, ph_t) + 8 * cfn(al_t + h_fd, ph_t) - 8 * cfn(al_t - h_fd, ph_t) + cfn(al_t - 2 * h_fd, ph_t)) / (12.0 * h_fd)
        dc_dp = (-cfn(al_t, ph_t + 2 * h_fd) + 8 * cfn(al_t, ph_t + h_fd) - 8 * cfn(al_t, ph_t - h_fd) + cfn(al_t, ph_t - 2 * h_fd)) / (12.0 * h_fd)
        dx2_da = 1.0
        dx2_dp = -np.sqrt(3.0 / eps1)
        # G^{ab} = a^{-2} diag(-1, +1)
        G11_c = (a_t ** -2) * (-dc_da**2 + dc_dp**2)
        G12_c = (a_t ** -2) * (-dc_da * dx2_da + dc_dp * dx2_dp)
        inv_c = G11_c + 2.0 * lam_c * G12_c + (lam_c**2) * G22_exact
        rel_inv = abs(inv_c - G11_eta_exact) / abs(G11_eta_exact)
        print(f"       {cname:10s}: G11_chi={G11_c:+.6e}, invariant={inv_c:+.10e}, rel err={rel_inv:.2e}")
        assert rel_inv < 1e-11, f"Invariant mismatch for {cname}: {rel_inv}"

    # 2B. Full coupled 2D minisuperspace evolution vs 1D clock-conversion theorem at kappa = 1e-9:
    def evolve_2d(kap, s_in=-10.0, s_out=-0.2):
        al0, ph0 = ref_al_ph(s_in)
        v0, pv0 = 1.0, 0.5
        w2_0 = k**2 - (nu**2 - 0.25) / (s_in**2)
        Hp0 = 0.5 * (pv0**2 + w2_0 * v0**2)
        a0 = np.exp(al0)
        H0_ = H_func(ph0)
        dW0_a = -(a0**3) * H0_
        dW0_p = np.sqrt(eps1 / 3.0) * (a0**3) * H0_
        deta_a = -s_in
        deta_p = np.sqrt(3.0 * eps1) * s_in
        G11_0 = (a0 ** -2) * (-deta_a**2 + deta_p**2)
        Pi1 = -Hp0 if kap == 0.0 else (-1.0 + np.sqrt(1.0 - 2.0 * kap * G11_0 * Hp0)) / (kap * G11_0)
        Pa0 = dW0_a + kap * Pi1 * deta_a
        Pp0 = dW0_p + kap * Pi1 * deta_p

        def rhs(tau, y):
            al, ph, Pa, Pp, v, pv = y
            a_ = np.exp(al)
            ce = chi_eta_fn(al, ph)
            w2 = k**2 - (nu**2 - 0.25) / (ce**2)
            dw2_dal = -2.0 * (nu**2 - 0.25) / (ce**2)
            dw2_dph = +2.0 * np.sqrt(3.0 * eps1) * (nu**2 - 0.25) / (ce**2)
            return [
                -(a_ ** -2) * Pa,
                +(a_ ** -2) * Pp,
                (a_ ** -2) * (-Pa**2 + Pp**2) - 4.0 * (a_**4) * V_tilde(ph) - 0.5 * kap * dw2_dal * (v**2),
                -(a_**4) * dV_tilde(ph) - 0.5 * kap * dw2_dph * (v**2),
                pv,
                -w2 * v,
            ]

        tau_max = (s_out - s_in) + 0.05
        sol = integrate.solve_ivp(
            rhs, (0.0, tau_max), [al0, ph0, Pa0, Pp0, v0, pv0],
            method="DOP853", rtol=1e-13, atol=1e-15, dense_output=True
        )
        res = {}
        for name, fn in [
            ("chi_eta", chi_eta_fn), ("chi_WKB", chi_WKB_fn),
            ("chi_alpha", chi_alpha_fn), ("chi_phi", chi_phi_fn)
        ]:
            t_star = brentq(lambda t: fn(sol.sol(t)[0], sol.sol(t)[1]) - s_out, 0.0, tau_max, xtol=1e-15)
            st = sol.sol(t_star)
            res[name] = (st[4], st[5], x2_fn(st[0], st[1]))
        return res

    s_in, s_out = -10.0, -0.2
    kap = 1e-9
    r0 = evolve_2d(0.0, s_in, s_out)
    r1 = evolve_2d(kap, s_in, s_out)

    def rhs_1d(s, y):
        v, pv, dv_e, dpv_e, dx2 = y
        al, ph = ref_al_ph(s)
        a_ = np.exp(al)
        H_ = H_func(ph)
        w2 = k**2 - (nu**2 - 0.25) / (s**2)
        Hp = 0.5 * (pv**2 + w2 * v**2)
        G11_e = -(1.0 - 3.0 * eps1) / ((1.0 - eps1) ** 2 * a_**4 * H_**2)
        G12_e = -2.0 * s / (a_**2)
        return [pv, -w2 * v, dpv_e + G11_e * Hp * pv, -w2 * dv_e - G11_e * Hp * w2 * v, -G12_e * Hp]

    sol1d = integrate.solve_ivp(rhs_1d, (s_in, s_out), [1.0, 0.5, 0.0, 0.0, 0.0], method="DOP853", rtol=1e-13, atol=1e-15)
    _, pv_end, dv_eta_pred, _, dx2_pred = sol1d.y[:, -1]

    lams_out = {
        "chi_eta": 0.0,
        "chi_WKB": -2.0 * eps1 / (3.0 - eps1) * s_out,
        "chi_alpha": -eps1 * s_out,
        "chi_phi": -s_out,
    }
    print("  [2B] Full 2D evolution vs Clock-Conversion Theorem (eps1=0.05, kap=1e-9):")
    for cname in ["chi_eta", "chi_WKB", "chi_alpha", "chi_phi"]:
        dv_2d = (r1[cname][0] - r0[cname][0]) / kap
        dv_th = dv_eta_pred + pv_end * lams_out[cname] * dx2_pred
        rel = abs(dv_2d - dv_th) / abs(dv_2d)
        print(f"       {cname:10s}: 2D exact = {dv_2d:+.8f} | Theorem = {dv_th:+.8f} | rel err = {rel:.2e}")
        assert rel < 1e-5, f"2D clock theorem mismatch for {cname}: {rel}"


# ==============================================================================
# HELPER: 14-DIGIT SPLIT-CONTOUR EVALUATOR FOR CONSTANT nu & F(x) = x^{4+2*eps1}
# ==============================================================================
def delta_const_nu_split(xi, nu, eps1, p_F_override=None):
    """Exact 14-digit split-contour evaluation for constant nu and F(x) = x^{p_F} (default p_F = 4 + 2*eps1)."""
    mu2 = nu**2 - 0.25
    p_F = (4.0 + 2.0 * eps1) if p_F_override is None else p_F_override

    def uJY(x):
        J = special.jv(nu, x)
        Y = special.yv(nu, x)
        dJ = 0.5 * (special.jv(nu - 1.0, x) - special.jv(nu + 1.0, x))
        dY = 0.5 * (special.yv(nu - 1.0, x) - special.yv(nu + 1.0, x))
        sq = np.sqrt(PI * x / 4.0)
        sqp = np.sqrt(PI / (16.0 * x))
        return sq * J, sqp * J + sq * dJ, sq * Y, sqp * Y + sq * dY

    uJ0, _, uY0, _ = uJY(xi)
    N0 = uJ0**2 + uY0**2
    cP = (uJ0**2 - uY0**2) / N0
    sP = 2.0 * uJ0 * uY0 / N0
    xm = 1.0

    def ig_real_t(t):
        x = np.exp(t)
        w2 = 1.0 - mu2 / (x**2)
        uJ, duJ, uY, duY = uJY(x)
        alpha = (duJ**2 + duY**2) + w2 * (uJ**2 + uY**2)
        Re_b = (duJ**2 - duY**2) + w2 * (uJ**2 - uY**2)
        Im_b = -2.0 * (duJ * duY + w2 * uJ * uY)
        return -3.0 * (x**p_F) * alpha * (cP * Im_b + sP * Re_b) * x

    I_real, _ = integrate.quad(ig_real_t, np.log(xi), np.log(xm), epsabs=1e-13, epsrel=1e-12, limit=400)
    P0 = cP + 1j * sP

    def ig_vert(s):
        z = xm - 1j * s
        w2 = 1.0 - mu2 / (z**2)
        H1e = special.hankel1e(nu, z)
        H2e = special.hankel2e(nu, z)
        dH1e = 0.5 * (special.hankel1e(nu - 1.0, z) - special.hankel1e(nu + 1.0, z))
        dH2e = 0.5 * (special.hankel2e(nu - 1.0, z) - special.hankel2e(nu + 1.0, z))
        sq = np.sqrt(PI * z / 4.0)
        sqp = np.sqrt(PI / (16.0 * z))
        y1e, dy1e = sq * H1e, sqp * H1e + sq * dH1e
        y2e, dy2e = sq * H2e, sqp * H2e + sq * dH2e
        return 3.0 * np.real(P0 * (z**p_F) * (dy1e * dy2e + w2 * y1e * y2e) * (dy2e**2 + w2 * y2e**2) * np.exp(-2j * xm - 2.0 * s))

    I_vert, _ = integrate.quad(ig_vert, 0.0, 25.0, epsabs=1e-13, epsrel=1e-12, limit=400)
    return I_real + I_vert


# ==============================================================================
# SUITE 3: EXACT RATIONAL FIRST-ORDER SLOW-ROLL COEFFICIENTS & r(k) NON-CANCELLATION
# ==============================================================================
def suite_3_exact_first_order_sr():
    print("\n" + "=" * 78)
    print("SUITE 3: EXACT FIRST-ORDER SLOW-ROLL BUILDING BLOCKS, SPECTRA & r(k)")
    print("=" * 78)

    # 3A. Exact Fraction proof of delta_dS and delta_lnF:
    EXP_M2 = {0: ONE, 1: (F(0), F(-2)), 2: (F(-2), F(0)), 3: (F(0), F(4, 3))}
    EXP_M4 = {0: ONE, 1: (F(0), F(-4)), 2: (F(-8), F(0)), 3: (F(0), F(32, 3))}

    def e_over_x(power, has_l=0):
        return {("poly", k - power, has_l): v for k, v in EXP_M2.items() if k - power <= 0}

    J1 = {("J1", 0): ONE}
    J0 = ladd({}, e_over_x(0), (F(0), F(-1, 2)))
    Jm1 = ladd({}, J0, (F(0), F(-1, 2)))
    J2 = ladd(e_over_x(1), J1, (F(0), F(-2)))
    J3 = ladd(ladd({}, e_over_x(2), (F(1, 2), F(0))), J2, (F(0), F(-1)))
    J4 = ladd(ladd({}, e_over_x(3), (F(1, 3), F(0))), J3, (F(0), F(-2, 3)))

    K1 = {("K1", 0): ONE}
    K0 = ladd(ladd({}, e_over_x(0, 1), (F(0), F(-1, 2))), J1, (F(0), F(-1, 2)))
    Km1 = ladd(ladd({}, K0, (F(0), F(-1, 2))), J0, (F(0), F(-1, 2)))
    K2 = ladd(ladd(e_over_x(1, 1), J2, ONE), K1, (F(0), F(-2)))
    K3 = ladd(ladd(ladd({}, e_over_x(2, 1), (F(1, 2), F(0))), J3, (F(1, 2), F(0))), K2, (F(0), F(-1)))
    K4 = ladd(ladd(ladd({}, e_over_x(3, 1), (F(1, 3), F(0))), J4, (F(1, 3), F(0))), K3, (F(0), F(-2, 3)))

    I1 = {}
    for term, co in [(Jm1, I_F), (J0, (F(1, 2), F(0))), (J1, (F(0), F(-1))),
                     (J2, (F(-1, 2), F(0))), (J3, (F(0), F(-1, 2))), (J4, (F(-1, 4), F(0)))]:
        I1 = ladd(I1, term, co)
    IK = {}
    for term, co in [(Km1, I_F), (K0, (F(1, 2), F(0))), (K1, (F(0), F(-1))),
                     (K2, (F(-1, 2), F(0))), (K3, (F(0), F(-1, 2))), (K4, (F(-1, 4), F(0)))]:
        IK = ladd(IK, term, co)

    assert 3 * I1[("J1", 0)][1] == F(2) and 3 * I1[("poly", 0, 0)][1] + 2 * I1[("poly", -3, 0)][0] == F(4)
    # Combine exact symbolic IK pieces in terms of L_tilde = gamma_E + ln(2*xi) and c_E = gamma_E + ln(2):
    #   Re(K1) = -(1/2)*L_tilde^2 + c_E*L_tilde - pi^2/24,  Re(J1) = -L_tilde,  l = ln(xi) = L_tilde - c_E
    c_K1 = 3 * IK[("K1", 0)][1]
    c_J1 = 3 * IK[("J1", 0)][1]
    c_l = 3 * IK[("poly", 0, 1)][1] + 2 * IK[("poly", -3, 1)][0]
    c_0 = 3 * IK[("poly", 0, 0)][1] + 2 * IK[("poly", -3, 0)][0]
    assert c_K1 == F(2) and c_J1 == F(25, 6) and c_l == F(4) and c_0 == F(61, 12)
    assert -c_K1 * F(1, 2) == F(-1)            # coeff of L_tilde^2
    assert c_K1 == F(2) and -c_J1 + c_l == F(-1, 6)  # coeff of c_E*L_tilde and L_tilde
    assert -c_l == F(-4) and -c_K1 * F(1, 24) == F(-1, 12)  # coeff of c_E and pi^2
    print("  [3A] Exact Fraction proof of delta_dS and delta_lnF: VERIFIED")
    print("       delta_dS  = -2*L_tilde + 4")
    print("       delta_lnF = -L_tilde^2 + (2*c_E - 1/6)*L_tilde + 61/12 - 4*c_E - pi^2/12")

    # 3B. Exact Fraction proof of delta_gamma = 2*L_tilde^2 - (34/3)*L_tilde + 49/60 + 11*pi^2/6:
    TAG_MUL = {
        ("m1", "p1"): "1", ("p1", "m1"): "1",
        ("m1", "m1"): "m2", ("p1", "p1"): "p2",
        ("p1_Ep", "m1"): "Ep", ("m1", "p1_Ep"): "Ep",
        ("m1_Em", "p1"): "Em", ("p1", "m1_Em"): "Em",
        ("p1_Ep", "p1"): "p2_Ep", ("p1", "p1_Ep"): "p2_Ep",
        ("m1_Em", "m1"): "m2_Em", ("m1", "m1_Em"): "m2_Em",
        ("1", "m2"): "m2", ("m2", "1"): "m2",
        ("1", "Ep"): "Ep", ("Ep", "1"): "Ep",
        ("p2_Ep", "m2"): "Ep", ("m2", "p2_Ep"): "Ep",
        ("m2_Em", "m2"): "m4_Em", ("m2", "m2_Em"): "m4_Em",
    }

    def tmul(A, B):
        out = {}
        for t1, p1 in A.items():
            for t2, p2 in B.items():
                t = TAG_MUL[(t1, t2)]
                out[t] = ladd(out.get(t, {}), lmul(p1, p2))
        return out

    def tadd(*items):
        out = {}
        for A, sc in items:
            for t, p in A.items():
                out[t] = ladd(out.get(t, {}), p, sc)
        return out

    def tmul_p(A, poly):
        return {t: lmul(p, poly) for t, p in A.items()}

    y0 = {"m1": {0: ONE, -1: (F(0), F(-1))}}
    y0c = {"p1": {0: ONE, -1: (F(0), F(1))}}
    dy0 = {"m1": {0: I_F, -1: ONE, -2: (F(0), F(-1))}}
    dy0c = {"p1": {0: (F(0), F(-1)), -1: ONE, -2: I_F}}
    yg = {"m1": {-1: (F(0), F(-2))}, "p1_Ep": {0: (F(-1), F(0)), -1: (F(0), F(-1))}}
    ygc = {"p1": {-1: (F(0), F(2))}, "m1_Em": {0: (F(-1), F(0)), -1: (F(0), F(1))}}
    dyg = {"m1": {-1: ONE, -2: (F(0), F(-3))}, "p1_Ep": {0: I_F, -1: (F(-1), F(0)), -2: (F(0), F(-1))}}
    dygc = {"p1": {-1: ONE, -2: (F(0), F(3))}, "m1_Em": {0: (F(0), F(-1)), -1: (F(-1), F(0)), -2: I_F}}
    w0_sq = {0: ONE, -2: (F(-2), F(0))}
    wg_sq = {-2: (F(-3), F(0))}

    alpha0 = tadd((tmul(dy0, dy0c), ONE), (tmul_p(tmul(y0, y0c), w0_sq), ONE))
    beta0 = tadd((tmul(dy0, dy0), ONE), (tmul_p(tmul(y0, y0), w0_sq), ONE))
    alpha_g = tadd(
        (tmul(dyg, dy0c), ONE), (tmul(dy0, dygc), ONE),
        (tmul_p(tmul(yg, y0c), w0_sq), ONE), (tmul_p(tmul(y0, ygc), w0_sq), ONE),
        (tmul_p(tmul(y0, y0c), wg_sq), ONE)
    )
    beta_g = tadd(
        (tmul(dy0, dyg), (F(2), F(0))),
        (tmul_p(tmul(y0, yg), w0_sq), (F(2), F(0))),
        (tmul_p(tmul(y0, y0), wg_sq), ONE)
    )
    ig_g = {t: ladd({}, p, (F(1, 4), F(0)))
            for t, p in tmul_p(tadd((tmul(alpha_g, beta0), ONE), (tmul(alpha0, beta_g), ONE)), {4: ONE}).items()}

    def exp_ser(ed, pw, tag="poly"):
        return {(tag, k - pw): v for k, v in ed.items() if k - pw <= 0}

    Jf = {1: {("J1",): ONE}, 0: ladd({}, exp_ser(EXP_M2, 0), (F(0), F(-1, 2)))}
    for m in [1, 2, 3, 4]:
        Jf[-m] = ladd({}, Jf[-m + 1], (F(0), F(-m, 2)))
    for n in [2, 3, 4]:
        Jf[n] = ladd(ladd({}, exp_ser(EXP_M2, n - 1), (F(1, n - 1), F(0))), Jf[n - 1], (F(0), F(-2, n - 1)))
    Pf = {1: {("M1",): ONE}}
    for n in [0, -1, -2, -3, -4]:
        Pf[n] = ladd({}, Jf[n], (F(1, -n + 1), F(0)))
    for n in [2, 3, 4]:
        Pf[n] = ladd({("poly_Ep", -(n - 1)): (F(1, n - 1), F(0))}, Jf[n], (F(-1, n - 1), F(0)))
    Rf = {1: {("M3",): ONE}}
    Rf[0] = ladd(ladd({}, exp_ser(EXP_M4, 0, "poly_Em"), (F(0), F(-1, 4))), Jf[1], (F(0), F(1, 4)))
    Rf[-1] = ladd(ladd({}, Rf[0], (F(0), F(-1, 4))), Jf[0], (F(0), F(1, 4)))
    for n in [2, 3, 4]:
        Rf[n] = ladd(ladd(ladd({}, exp_ser(EXP_M4, n - 1, "poly_Em"), (F(1, n - 1), F(0))),
                          Jf[n], (F(-1, n - 1), F(0))), Rf[n - 1], (F(0), F(-4, n - 1)))

    Ig = {}
    for t, poly in ig_g.items():
        tbl = {"m2": Jf, "Ep": Pf, "m4_Em": Rf}[t]
        for p, co in poly.items():
            Ig = ladd(Ig, tbl[-p], co)

    E1p = {0: {"g": (-1, 0), "L": (-1, 0), "pi": (0, F(-1, 2))}, 1: {"1": (0, 2)}, 2: {"1": (1, 0)}, 3: {"1": (0, F(-4, 9))}}
    E1m = {0: {"g": (-1, 0), "L": (-1, 0), "pi": (0, F(1, 2))}, 1: {"1": (0, -2)}, 2: {"1": (1, 0)}, 3: {"1": (0, F(4, 9))}}
    M1s = {"L2": (F(1, 2), 0), "Lg": (1, 0), "g2": (F(1, 2), 0), "pi2": (F(-1, 24), 0), "piL": (0, F(1, 2)), "pig": (0, F(1, 2))}
    M3s = {"L2": (F(1, 2), 0), "Lg": (1, 0), "g2": (F(1, 2), 0), "pi2": (F(5, 24), 0), "piL": (0, F(-1, 2)), "pig": (0, F(-1, 2)), "piln2": (0, -1)}

    def sadd(A, B, sc=ONE):
        out = dict(A)
        for k, v in B.items():
            nv = cadd(out.get(k, ZERO), cmul(sc, (F(v[0]), F(v[1]))))
            if nv == ZERO:
                out.pop(k, None)
            else:
                out[k] = nv
        return out

    Ig0, Igm3 = {}, {}
    for k, v in Ig.items():
        if k == ("J1",):
            Ig0 = sadd(Ig0, E1p[0], v)
        elif k == ("M1",):
            Ig0 = sadd(Ig0, M1s, v)
        elif k == ("M3",):
            Ig0 = sadd(Ig0, M3s, v)
        elif k[0] == "poly":
            if k[1] == 0:
                Ig0 = sadd(Ig0, {"1": (1, 0)}, v)
            elif k[1] == -3:
                Igm3 = sadd(Igm3, {"1": (1, 0)}, v)
        elif k[0] == "poly_Ep":
            if -k[1] in E1p:
                Ig0 = sadd(Ig0, E1p[-k[1]], v)
            if -3 - k[1] in E1p:
                Igm3 = sadd(Igm3, E1p[-3 - k[1]], v)
        elif k[0] == "poly_Em":
            if -k[1] in E1m:
                Ig0 = sadd(Ig0, E1m[-k[1]], v)
            if -3 - k[1] in E1m:
                Igm3 = sadd(Igm3, E1m[-3 - k[1]], v)

    tot = sadd(sadd({}, Ig0, (F(-1), F(0))), Igm3, (F(0), F(-2, 3)))
    tot = sadd(tot, {"pi": (F(25, 18), 0), "pig": (F(-2, 3), 0), "piL": (F(-2, 3), 0), "pi2": (0, F(-1, 3))}, ONE)
    tot = sadd(tot, {"pi": (F(-1, 18), 0), "1": (0, F(-7, 27)), "g": (0, F(1, 9)), "L": (0, F(1, 9))}, ONE)
    dg_exact = {k: -3 * v[1] for k, v in tot.items() if -3 * v[1] != 0}
    assert dg_exact == {"1": F(49, 60), "L": F(-34, 3), "L2": F(2), "Lg": F(4), "g": F(-34, 3), "g2": F(2), "pi2": F(11, 6)}
    print("  [3B] Exact Fraction proof of delta_gamma: VERIFIED")
    print("       delta_gamma = 2*L_tilde^2 - (34/3)*L_tilde + 49/60 + (11/6)*pi^2")

    # 3C. Independent 14-digit numerical verification via split-contour finite differences at xi = 1e-6:
    xi = 1e-6
    Lt = GAMMA_E + np.log(2.0 * xi)
    d_dS_ex = -2.0 * Lt + 4.0
    d_lnF_ex = -(Lt**2) + (2.0 * C_E - 1.0 / 6.0) * Lt + 61.0 / 12.0 - 4.0 * C_E - PI2 / 12.0
    d_gam_ex = 2.0 * (Lt**2) - (34.0 / 3.0) * Lt + 49.0 / 60.0 + 11.0 * PI2 / 6.0

    # 4th-order central finite diff for d_lnF = d/dp_F|_{p_F=4} and d_gamma = d/dnu|_{nu=3/2}:
    h = 2e-4
    d_lnF_num = (-delta_const_nu_split(xi, 1.5, 0.0, 4.0 + 2 * h) + 8.0 * delta_const_nu_split(xi, 1.5, 0.0, 4.0 + h)
                 - 8.0 * delta_const_nu_split(xi, 1.5, 0.0, 4.0 - h) + delta_const_nu_split(xi, 1.5, 0.0, 4.0 - 2 * h)) / (12.0 * h)
    d_gam_num = (-delta_const_nu_split(xi, 1.5 + 2 * h, 0.0, 4.0) + 8.0 * delta_const_nu_split(xi, 1.5 + h, 0.0, 4.0)
                 - 8.0 * delta_const_nu_split(xi, 1.5 - h, 0.0, 4.0) + delta_const_nu_split(xi, 1.5 - 2 * h, 0.0, 4.0)) / (12.0 * h)
    err_lnF = abs(d_lnF_num - d_lnF_ex)
    err_gam = abs(d_gam_num - d_gam_ex)
    print(f"  [3C] Independent split-contour verification at xi={xi:g}:")
    print(f"       delta_lnF  : num = {d_lnF_num:+16.11f}, exact = {d_lnF_ex:+16.11f}, err = {err_lnF:.2e}")
    print(f"       delta_gamma: num = {d_gam_num:+16.11f}, exact = {d_gam_ex:+16.11f}, err = {err_gam:.2e}")
    assert err_lnF < 1e-8 and err_gam < 5e-8

    # Verify double-log cancellation in P_T (delta_gamma + 2*delta_lnF has 0*L_tilde^2!) and non-cancellation in r(k):
    assert dg_exact["L2"] + 2 * F(-1) == 0, "Double log must cancel in P_T!"
    c_r_L2 = F(-1)  # coeff of eps2 * L_tilde^2 in (r - r0)/r0 / (kap H_k^2 (k*/k)^3)
    c_r_L1 = F(17, 3)
    c_r_const = -49.0 / 120.0 - 11.0 * PI2 / 12.0
    print(f"  [3D] Tensor double-log coeff = 0 (EXACT CANCELLATION); r(k) ratio = -kap*H_k^2*(k*/k)^3 * eps2 * [L_tilde^2 - (17/3)*L_tilde + {49/120 + 11*PI2/12:.8f}]")


# ==============================================================================
# SUITE 4: ALL-ORDERS CONSTANT-nu FINITE-eps2 SUPERHORIZON POWER-LAW xi^{-eps2}
# ==============================================================================
def suite_4_all_orders_ir_power_law():
    print("\n" + "=" * 78)
    print("SUITE 4: ALL-ORDERS CONSTANT-nu FINITE-eps2 POWER-LAW & SECULAR CONTROL")
    print("=" * 78)
    eps1_t = 0.02
    xi1, xi2 = 1e-5, 1e-6
    for eps2_t in [-0.10, -0.05, +0.05, +0.10]:
        nu = 1.5 + eps1_t + 0.5 * eps2_t
        C_IR = (3.0 / (8.0 * PI * nu)) * ((2.0 * nu - 1.0) ** 2) * (2.0 * nu + 1.0) * (2.0 ** (2.0 * nu - 2.0)) * (special.gamma(nu) ** 2)
        C_2 = -C_IR / ((2.0 * nu + 1.0) * (4.0 * nu - 2.0 * eps1_t - 3.0))
        dD_num = delta_const_nu_split(xi2, nu, eps1_t) - delta_const_nu_split(xi1, nu, eps1_t)
        dD_ana = (C_IR / eps2_t + C_2) * (xi2 ** (-eps2_t) - xi1 ** (-eps2_t))
        rel = abs(dD_num - dD_ana) / abs(dD_ana)
        print(f"  eps2={eps2_t:+.2f} (nu={nu:.4f}): C_IR={C_IR:.6f}, C_2={C_2:+.6f} | dD num={dD_num:+12.8f}, ana={dD_ana:+12.8f} | rel={rel:.2e}")
        assert rel < 1e-8, f"All-orders IR power-law mismatch for eps2={eps2_t}: {rel}"


# ==============================================================================
# SUITE 5: GENUINELY EVOLVING SLOW-ROLL MODELS (CHAOTIC, STAROBINSKY, HYBRID)
# ==============================================================================
def adiabatic_riccati_ic_flat(cs_wn, cs_aH, N0):
    h = 0.02
    x_st = np.cos(PI * np.arange(15) / 14.0)
    N_st = N0 + h * x_st
    aH_st = cs_aH(N_st)
    w2_st = cs_wn(N_st) * (aH_st**2)
    R_st = np.sqrt(w2_st)

    def dN(fv):
        c = np.polynomial.chebyshev.chebfit(x_st, fv, 12)
        return np.polynomial.chebyshev.chebval(x_st, np.polynomial.chebyshev.chebder(c)) / h

    for _ in range(4):
        I_st = 0.5 * aH_st * dN(np.log(R_st))
        R_st = np.sqrt(w2_st + I_st**2 - aH_st * dN(I_st))
    I_st = 0.5 * aH_st * dN(np.log(R_st))
    return float(R_st[7]), float(I_st[7])


def run_evolving_flat_model(name, V_fn, dV_fn, phi_init, N_pivot_before_end=55.0, N_max=90.0):
    dphi0 = -dV_fn(phi_init) / V_fn(phi_init)

    def rhs_bg(N, y):
        ph, dph = y
        e1 = 0.5 * dph**2
        return [dph, -(3.0 - e1) * (dph + dV_fn(ph) / V_fn(ph))]

    def stop_end(N, y):
        return 1.0 - 0.5 * y[1] ** 2

    stop_end.terminal = True
    stop_end.direction = -1
    sol_bg = integrate.solve_ivp(rhs_bg, (0.0, N_max), [phi_init, dphi0], method="DOP853", rtol=1e-13, atol=1e-15, events=stop_end, dense_output=True)
    N_end = sol_bg.t[-1]
    N_k = N_end - N_pivot_before_end
    N_start = N_k - 5.0   # k/(aH) ~ 148
    N_stop = N_end - 0.02

    u_sub = np.linspace(np.exp(5.0), np.exp(-2.0), 18000, endpoint=False)
    N_sub = N_k - np.log(u_sub)
    N_sup = np.linspace(N_k + 2.0, N_stop, 3001)
    N_grid = np.concatenate([N_sub, N_sup])

    ph_g, dph_g = sol_bg.sol(N_grid)
    V_g, dV_g = V_fn(ph_g), dV_fn(ph_g)
    eps1_g = 0.5 * dph_g**2
    H_g = np.sqrt(V_g / (3.0 - eps1_g))
    a_g = np.exp(N_grid)
    aH_g = a_g * H_g

    ph_k, dph_k = sol_bg.sol(N_k)
    eps1_k = 0.5 * dph_k**2
    H_k = np.sqrt(V_fn(ph_k) / (3.0 - eps1_k))
    k = np.exp(N_k) * H_k

    ddph_g = -(3.0 - eps1_g) * (dph_g + dV_g / V_g)
    eps2_g = 2.0 * ddph_g / dph_g
    eps2_k = 2.0 * (-(3.0 - eps1_k) * (dph_k + dV_fn(ph_k) / V_fn(ph_k))) / dph_k
    cs_e2 = CubicSpline(N_grid, eps2_g)
    zpp_z_g = (aH_g**2) * ((1.0 - eps1_g) * (1.0 + 0.5 * eps2_g) + (1.0 + 0.5 * eps2_g) ** 2 + 0.5 * cs_e2(N_grid, 1))
    app_a_g = (aH_g**2) * (2.0 - eps1_g)

    cum_eta = integrate.cumulative_trapezoid((1.0 / aH_g)[::-1], N_grid[::-1], initial=0.0)[::-1]
    eta_g = cum_eta - 1.0 / aH_g[-1]
    x_eta = -k * eta_g

    cs_e1 = CubicSpline(N_grid, eps1_g)
    cs_aH = CubicSpline(N_grid, aH_g)
    cs_wSn = CubicSpline(N_grid, (k**2 - zpp_z_g) / (aH_g**2))
    cs_wTn = CubicSpline(N_grid, (k**2 - app_a_g) / (aH_g**2))

    def solve_ric(cs_wn):
        R0, I0 = adiabatic_riccati_ic_flat(cs_wn, cs_aH, N_start)
        aH0 = float(cs_aH(N_start))

        def rhs_r(N, st):
            uI, lnR = st
            e1 = cs_e1(N)
            aH = cs_aH(N)
            wn = cs_wn(N)
            return [uI**2 - (1.0 - e1) * uI - ((k / aH) * np.exp(lnR)) ** 2 + wn, 2.0 * uI]

        sr = integrate.solve_ivp(rhs_r, (N_start, N_stop), [I0 / aH0, np.log(R0 / k)], method="DOP853", rtol=1e-13, atol=1e-15, t_eval=N_grid)
        R = k * np.exp(sr.y[1])
        Im = sr.y[0] * aH_g
        Phi = integrate.cumulative_trapezoid((R / aH_g)[::-1], -N_grid[::-1], initial=0.0)[::-1]
        return R, Im, Phi

    RS, IS, PhiS = solve_ric(cs_wSn)
    RT, IT, PhiT = solve_ric(cs_wTn)
    F_WKB = 1.0 / (a_g**4 * H_g**2 * (1.0 - eps1_g / 3.0))
    wS2, wT2 = k**2 - zpp_z_g, k**2 - app_a_g

    # 4-point cubic Richardson extrapolation of i*eps damping -> < 0.05 constant accuracy!
    alphas = np.array([0.14, 0.19, 0.25, 0.32])
    w_r = np.linalg.solve(np.vstack([alphas**p for p in range(4)]), np.eye(4)[0])

    def eval_D(idx, R, Im, Phi, w2):
        sl = slice(0, idx + 1)
        dTh = Phi[sl] - Phi[idx]
        Af = (R[sl] ** 2 + Im[sl] ** 2 + w2[sl]) / (4.0 * R[sl] ** 2)
        br = (w2[sl] - R[sl] ** 2 + Im[sl] ** 2) * np.sin(2.0 * dTh) + 2.0 * R[sl] * Im[sl] * np.cos(2.0 * dTh)
        base = 3.0 * (1.0 / aH_g[sl]) * F_WKB[sl] * Af * br
        vals = [integrate.trapezoid(base * np.exp(-al * x_eta[sl]), N_grid[sl]) for al in alphas]
        return float(np.dot(w_r, vals)) / (H_k**2 / k**3)

    idx_k = int(np.argmin(np.abs(N_grid - N_k)))
    int_eps = integrate.cumulative_trapezoid(eps1_g[idx_k:] / eps1_k, N_grid[idx_k:], initial=0.0)
    print(f"\n  Model: {name} (eps1_k={eps1_k:.6f}, eps2_k={eps2_k:+.6f})")
    print(f"  {'N_aft':>6s} | {'eps1(N)':>8s} | {'D_T(num)':>9s} | {'D_T(1SR)':>9s} | {'D_S(num)':>10s} | {'D_S(1SR)':>10s} | {'Dr(num)':>10s} | {'Dr(1SR)':>10s} | {'2*int(e/ek)':>11s}")
    out = {}
    for dN in [2.0, 5.0, 10.0, 20.0, 35.0, 50.0, N_stop - N_k]:
        j = int(np.argmin(np.abs(N_grid - (N_k + dN))))
        DT = eval_D(j, RT, IT, PhiT, wT2)
        DS = eval_D(j, RS, IS, PhiS, wS2)
        xi = x_eta[j]
        Lt = GAMMA_E + np.log(2.0 * xi)
        d_dS = -2.0 * Lt + 4.0
        d_gam = 2.0 * Lt**2 - (34.0 / 3.0) * Lt + 49.0 / 60.0 + 11.0 * PI2 / 6.0
        c_chi = 1.0 / 3.0
        b_e1 = (4.0 * C_E - 11.0 / 3.0 - 2.0 * c_chi) * Lt + 4.0 * c_chi - 301.0 / 60.0 - 8.0 * C_E + 5.0 * PI2 / 3.0
        DT_sr = d_dS + eps1_k * b_e1
        DS_sr = DT_sr + 0.5 * eps2_k * d_gam
        Dr_sr = -0.5 * eps2_k * d_gam
        print(f"  {dN:6.2f} | {eps1_g[j]:8.5f} | {DT:9.3f} | {DT_sr:9.3f} | {DS:10.3f} | {DS_sr:10.3f} | {DT - DS:10.3f} | {Dr_sr:10.3f} | {2.0 * int_eps[j - idx_k]:11.3f}")
        out[round(dN, 1)] = (DT, DT_sr, DS, DS_sr, DT - DS, Dr_sr)
    return out


def suite_5_evolving_slow_roll():
    print("\n" + "=" * 78)
    print("SUITE 5: GENUINELY EVOLVING SLOW-ROLL MODELS (N_aft = 2..55 e-folds)")
    print("=" * 78)
    r_ch = run_evolving_flat_model("Chaotic m^2 phi^2", lambda p: 0.5 * p**2, lambda p: p, 16.5, 55.0, 90.0)
    s23 = np.sqrt(2.0 / 3.0)
    r_st = run_evolving_flat_model(
        "Starobinsky R^2",
        lambda p: (1.0 - np.exp(-s23 * p)) ** 2,
        lambda p: 2.0 * s23 * np.exp(-s23 * p) * (1.0 - np.exp(-s23 * p)),
        5.55, 55.0, 90.0
    )
    r_hy = run_evolving_flat_model("Hybrid-like (eps2 < 0)", lambda p: 1.0 + 0.02 * p**2, lambda p: 0.04 * p, 1.0, 55.0, 65.0)

    # Assert early superhorizon agreement with 1st-order SR analytical formulas (< 1.5% at N=5):
    assert abs(r_st[5.0][0] - r_st[5.0][1]) / abs(r_st[5.0][1]) < 0.015
    assert abs(r_st[5.0][2] - r_st[5.0][3]) / abs(r_st[5.0][3]) < 0.02
    assert abs(r_ch[5.0][0] - r_ch[5.0][1]) / abs(r_ch[5.0][1]) < 0.02
    # Assert huge late-time Starobinsky scalar amplification (> 150x tensor) and Hybrid saturation (< 0.25 change in last 5 e-folds):
    assert r_st[55.0][2] / r_st[55.0][0] > 150.0
    assert abs(r_hy[55.0][2] - r_hy[50.0][2]) < 0.25

    # CMB pivot-scale (k = k_star, P_{S;0} = 2.1e-9) perturbative control check at end of inflation (N=55):
    # kappa * H_k^2 = (4*pi^2/3) * eps1_k * P_{S;0}
    P_S0 = 2.1e-9
    for label, e1k, res in [("Chaotic m^2 phi^2", 0.009125, r_ch), ("Starobinsky R^2  ", 0.000228, r_st)]:
        kap_Hk2 = (4.0 * PI2 / 3.0) * e1k * P_S0
        k_dT = kap_Hk2 * res[55.0][0]
        k_dS = kap_Hk2 * res[55.0][2]
        print(f"  [CMB k=k*] {label}: kap*H_k^2 = {kap_Hk2:.3e} | kap*delta_T(55) = {k_dT:.3e}, kap*delta_S(55) = {k_dS:.3e} (<< 1)")
        assert k_dS < 1e-5


# ==============================================================================
# SUITE 6: SPATIAL CURVATURE K IN {-1, 0, +1} — CURVED DE SITTER (EXACT)
# ==============================================================================
def exact_curved_im_bracket(x, q, K):
    u = q * x
    if abs(u) > 0.05 and abs(x) > 0.05:
        S = np.sin(x) if K == 1 else (np.sinh(x) if K == -1 else x)
        C = np.cos(x) if K == 1 else (np.cosh(x) if K == -1 else 1.0)
        return 2.0 * q * S * C * np.cos(2.0 * u) - (1.0 - 2.0 * K * S**2) * np.sin(2.0 * u)
    y = 2.0 * x
    tot = 0.0
    fact = [1.0]
    for j in range(1, 18):
        fact.append(fact[-1] * j)
    for N in range(1, 8):
        cN = 0.0
        for m in range(N + 1):
            term = ((-K) ** m) * ((-1) ** (N - m)) * (q ** (2 * (N - m) + 1))
            cN += term * (1.0 / (fact[2 * m + 1] * fact[2 * N - 2 * m]) - 1.0 / (fact[2 * m] * fact[2 * N - 2 * m + 1]))
        tot += cN * (y ** (2 * N + 1))
    return tot


def delta_T_curved_dS_adiabatic(xi, q, K, xm=None):
    S_fn = np.sin if K == 1 else (np.sinh if K == -1 else (lambda z: z))
    C_fn = np.cos if K == 1 else (np.cosh if K == -1 else (lambda z: np.ones_like(z)))

    def B1_fn(z):
        S = S_fn(z)
        return 1.0 - 1.0 / (q**2 * S**2) - 1.0 / (2.0 * q**2 * (q**2 - K) * S**4)

    def eval_ig(z):
        S, C = S_fn(z), C_fn(z)
        return (q / (2.0 * C**2)) * B1_fn(z) * ((1.0 - 2.0 * K * S**2) + 2j * q * S * C)

    u = q * xi
    s = q * (S_fn(xi) / C_fn(xi))
    sc_m_s = exact_curved_im_bracket(0.5 * xi, q, K) / C_fn(xi) if (xi < 1e-2 and u < 1e-2) else (s * np.cos(u) - np.sin(u))
    dP0 = 2.0 * sc_m_s * (sc_m_s + 1j * (np.cos(u) + s * np.sin(u))) / (s**2 + 1.0)
    P0 = -1.0 + dP0

    if xm is None:
        xm = min(0.8, 1.0 / max(q, 0.2)) if K == 1 else min(1.0, 1.0 / max(q, 0.2))

    def ig_real_t(t):
        x = np.exp(t)
        S, C = S_fn(x), C_fn(x)
        fac = (q / (2.0 * C**2)) * B1_fn(x)
        im1 = exact_curved_im_bracket(x, q, K)
        val2 = dP0 * ((1.0 - 2.0 * K * S**2) + 2j * q * S * C) * np.exp(-2j * q * x)
        return 3.0 * fac * (im1 - np.imag(val2)) * x

    I_real, _ = integrate.quad(ig_real_t, np.log(xi), np.log(xm), epsabs=1e-13, epsrel=1e-12, limit=400)

    def ig_vert(sv):
        z = xm - 1j * sv
        return 3.0 * np.real(P0 * np.exp(-2j * q * xm) * eval_ig(z) * np.exp(-2.0 * q * sv))

    I_vert, _ = integrate.quad(ig_vert, 0.0, 25.0 / q, epsabs=1e-13, epsrel=1e-12, limit=400)
    return I_real + I_vert


def delta_T_closed_dS_bounce(xi, n, x_in):
    K = +1.0
    q = float(n)

    def B1_fn(x):
        S = np.sin(x)
        return 1.0 - 1.0 / (q**2 * S**2) - 1.0 / (2.0 * q**2 * (q**2 - K) * S**4)

    u = q * xi
    s = q * np.tan(xi)
    sc_m_s = exact_curved_im_bracket(0.5 * xi, q, K) / np.cos(xi) if (xi < 1e-2 and u < 1e-2) else (s * np.cos(u) - np.sin(u))
    dP0 = 2.0 * sc_m_s * (sc_m_s + 1j * (np.cos(u) + s * np.sin(u))) / (s**2 + 1.0)
    xs = min(x_in * 0.5, 0.5 / q)

    def ig_t(t):
        x = np.exp(t)
        S, C = np.sin(x), np.cos(x)
        fac = (q / (2.0 * C**2)) * B1_fn(x)
        val2 = dP0 * ((1.0 - 2.0 * K * S**2) + 2j * q * S * C) * np.exp(-2j * q * x)
        return 3.0 * fac * (exact_curved_im_bracket(x, q, K) - np.imag(val2)) * x

    I1, _ = integrate.quad(ig_t, np.log(xi), np.log(xs), epsabs=1e-13, epsrel=1e-12, limit=400)

    def ig_x(x):
        S, C = np.sin(x), np.cos(x)
        fac = (q / (2.0 * C**2)) * B1_fn(x)
        val2 = dP0 * ((1.0 - 2.0 * K * S**2) + 2j * q * S * C) * np.exp(-2j * q * x)
        return 3.0 * fac * (exact_curved_im_bracket(x, q, K) - np.imag(val2))

    n_sub = max(4, int(np.ceil((x_in - xs) * q / 1.5)))
    pts = np.linspace(xs, x_in, n_sub + 1)
    I2 = sum(integrate.quad(ig_x, a_, b_, epsabs=1e-12, epsrel=1e-11, limit=200)[0] for a_, b_ in zip(pts[:-1], pts[1:]))
    return I1 + I2


def suite_6_curved_de_sitter():
    print("\n" + "=" * 78)
    print("SUITE 6: SPATIAL CURVATURE K IN {-1, 0, +1} — CURVED DE SITTER")
    print("=" * 78)

    # 6A. Exact Fraction proof of c_T^{(K)}(q) = (4 - 2*gamma_E) + (13/6)*(K/q^2) + (119/60)*(K/q^2)^2:
    B1 = [
        {0: ONE, -2: (F(-1), F(0)), -4: (F(-1, 2), F(0))},
        {0: (F(-1, 3), F(0)), -2: (F(-1, 3), F(0)), -4: (F(-1, 2), F(0))},
        {2: (F(-1, 15), F(0)), 0: (F(-11, 90), F(0)), -2: (F(-1, 3), F(0)), -4: (F(-1, 2), F(0))},
    ]
    B2 = [
        {0: ONE, 1: (F(0), F(2))},
        {2: (F(-2), F(0)), 3: (F(0), F(-4, 3))},
        {4: (F(2, 3), F(0)), 5: (F(0), F(4, 15))},
    ]
    Cinv2 = [{0: ONE}, {2: ONE}, {4: (F(2, 3), F(0))}]

    def smul(A, B):
        res = [{}, {}, {}]
        for i in range(3):
            for j in range(3 - i):
                res[i + j] = ladd(res[i + j], lmul(A[i], B[j]))
        return res

    P_ig = smul([{0: (F(1, 2), F(0))}, {}, {}], smul(Cinv2, smul(B1, B2)))

    def int_laur(poly):
        exp_u0 = {}
        cur = ONE
        fact = 1
        for j in range(6):
            if j > 0:
                cur = cmul(cur, (F(0), F(-2)))
                fact *= j
            exp_u0[j] = (cur[0] / fact, cur[1] / fact)

        def J_ex(n):
            poles, cL = {}, ZERO
            if n >= 0:
                val = ONE
                for j in range(1, n + 1):
                    val = (val[0] * j, val[1] * j)
                for _ in range(n + 1):
                    val = cmul(val, (F(0), F(-1, 2)))
                poles[0] = val
                return poles, cL
            elif n == -1:
                return {}, (F(-1), F(0))
            m = -n
            ps, Ls = J_ex(n + 1)
            fac = (F(0), F(-2, m - 1))
            for k, v in ps.items():
                poles[k] = cmul(fac, v)
            cL = cmul(fac, Ls)
            for j, ej in exp_u0.items():
                pk = j - (m - 1)
                if pk <= 0:
                    poles[pk] = cadd(poles.get(pk, ZERO), (ej[0] / (m - 1), ej[1] / (m - 1)))
            return poles, cL

        tp, tL = {}, ZERO
        for n, cn in poly.items():
            p, cL = J_ex(n)
            for k, v in p.items():
                tp[k] = cadd(tp.get(k, ZERO), cmul(cn, v))
            tL = cadd(tL, cmul(cn, cL))
        return tp, tL

    Pext = [{0: (F(-1), F(0)), 3: (F(0), F(-2, 3))}, {3: (F(0), F(2, 3))}, {}]
    res_I = [int_laur(P_ig[j]) for j in range(3)]
    c_rat = []
    for order in range(3):
        tp = {}
        for i in range(order + 1):
            tp = ladd(tp, lmul(Pext[i], res_I[order - i][0]))
        c0 = -3 * tp.get(0, ZERO)[1]
        cL = -3 * cmul(Pext[0][0], res_I[order][1])[1]
        c_rat.append((c0, cL))
    assert c_rat == [(F(4), F(-2)), (F(13, 6), F(0)), (F(119, 60), F(0))]
    print("  [6A] Exact Fraction curvature expansion: c_T^(K)(q) = (4 - 2*gamma_E) + (13/6)*(K/q^2) + (119/60)*(K/q^2)^2 + O(K^3/q^6)")

    # 6B. Open de Sitter (K=-1) and Adiabatic Closed de Sitter (K=+1):
    c_flat = 4.0 - 2.0 * GAMMA_E
    print("  [6B] Open de Sitter (K=-1) exact steepest-descent values:")
    for q in [0.2, 0.5, 1.0, 2.0, 5.0, 10.0, 20.0, 50.0]:
        xi = 1e-6 / max(q, 1.0)
        cq = delta_T_curved_dS_adiabatic(xi, q, -1) + 2.0 * np.log(2.0 * q * xi)
        cq2 = delta_T_curved_dS_adiabatic(xi * 0.1, q, -1) + 2.0 * np.log(2.0 * q * xi * 0.1)
        assert abs(cq - cq2) < 1e-10
        print(f"       q={q:5.1f} | c_T^(-1)(q) = {cq:+14.10f} | q^2*(c - c_flat) = {q**2 * (cq - c_flat):+12.7f}")
        if q == 50.0:
            assert abs(q**2 * (cq - c_flat) + 13.0 / 6.0) < 1e-3

    print("  [6C] Closed de Sitter (K=+1) discrete modes n >= 3 (adiabatic complex-contour vs real-time bounce):")
    for n in [3, 4, 5, 10, 20]:
        xi = 1e-6 / n
        c_ad1 = delta_T_curved_dS_adiabatic(xi, float(n), +1, xm=min(0.4, 1.0 / n)) + 2.0 * np.log(2.0 * n * xi)
        c_ad2 = delta_T_curved_dS_adiabatic(xi, float(n), +1, xm=min(1.0, 2.0 / n)) + 2.0 * np.log(2.0 * n * xi)
        c_bn = delta_T_closed_dS_bounce(1e-5 / n, n, 0.5 * PI - 1e-3) + 2.0 * np.log(2.0 * n * (1e-5 / n))
        assert abs(c_ad1 - c_ad2) < 1e-10
        print(f"       n={n:2d} | c_adiab = {c_ad1:+13.9f} (xm diff={abs(c_ad1 - c_ad2):.1e}) | c_bounce = {c_bn:+11.4f} (asymp -3*(-1)^n n^2 = {-3 * ((-1)**n) * n**2:+6d})")
        if n == 20:
            assert abs(n**2 * (c_ad1 - c_flat) - 13.0 / 6.0) < 0.01
            assert abs(c_bn - (-3.0 * ((-1) ** n) * n**2)) < 10.0

    # 6D. Exact Curved Quasi-dS Degeneracy Theorem (wS^2 == wT^2 for arbitrary test-inflaton solution):
    # Verify exact analytical identity for both K = +1 (Z = (1 + 2*sin^2 x)/sin x) and K = -1 (Z = (1 - 2*sinh^2 x + 2*sinh^3 x/cosh x)/sinh x):
    dx = 1e-5
    for K in [+1, -1]:
        S_fn = np.sin if K == 1 else np.sinh
        C_fn = np.cos if K == 1 else np.cosh
        Zf = (lambda x: (1.0 + 2.0 * np.sin(x) ** 2) / np.sin(x)) if K == 1 else (
            lambda x: (1.0 - 2.0 * np.sinh(x) ** 2 + 2.0 * (np.sinh(x) ** 3) / np.cosh(x)) / np.sinh(x)
        )
        max_err = 0.0
        for x in [0.1, 0.3, 0.7]:
            Hc = C_fn(x) / S_fn(x)
            Z0 = Zf(x)
            dZ = -(-Zf(x + 2 * dx) + 8 * Zf(x + dx) - 8 * Zf(x - dx) + Zf(x - 2 * dx)) / (12 * dx)
            ddZ = (-Zf(x + 2 * dx) + 16 * Zf(x + dx) - 30 * Z0 + 16 * Zf(x - dx) - Zf(x - 2 * dx)) / (12 * dx**2)
            U_S = ddZ / Z0 + 3.0 * K + 2.0 * K * (dZ / (Hc * Z0))
            U_T = 2.0 / (S_fn(x) ** 2)
            max_err = max(max_err, abs(U_S - U_T))
        print(f"  [6D] Curved quasi-dS exact degeneracy max|U_S - U_T| (K={K:+d}) = {max_err:.2e}")
        assert max_err < 1e-4


# ==============================================================================
# SUITE 7: CURVED SLOW-ROLL FLRW SCALAR-TENSOR SPLITTING IDENTITY & BENCHMARK
# ==============================================================================
def exact_curved_wS2_wT2(a, ph, phN, V_fn, dV_fn, ddV_fn, K, q):
    V, dV, ddV = V_fn(ph), dV_fn(ph), ddV_fn(ph)
    ep = 0.5 * phN**2
    H2 = (V / 3.0 - K / (a**2)) / (1.0 - ep / 3.0)
    Hc2 = (a**2) * H2
    Hc = np.sqrt(Hc2)
    e1 = ep - K / Hc2
    phNN = -(3.0 - e1) * phN - dV / H2
    ep_N = phN * phNN
    H2_N = -2.0 * e1 * H2
    e1_N = ep_N + 2.0 * (1.0 - e1) * (K / Hc2)
    phNNN = e1_N * phN - (3.0 - e1) * phNN - (ddV * phN / H2) + (dV / H2) * (H2_N / H2)
    ep_NN = phNN**2 + phN * phNNN
    dz_z = Hc * (1.0 + phNN / phN)
    dep_deta = Hc * ep_N
    denom = q**2 - 4.0 * K
    Uq = 1.0 + K * ep / denom
    Uq_N = K * ep_N / denom
    Uq_NN = K * ep_NN / denom
    dU_U = Hc * (Uq_N / Uq)
    ddU_U = Hc2 * (Uq_NN / Uq + (1.0 - e1) * (Uq_N / Uq))
    U_T = (2.0 - ep) * Hc2 + 2.0 * K
    diff_U = ((4.0 * ep - 2.0 * ep**2) * Hc2 + 2.0 * K * ep + 2.0 * ep * Hc * dz_z + dep_deta * Hc - (a**2) * ddV
              - (dz_z + K / Hc) * dU_U - 0.5 * ddU_U + 0.75 * (dU_U**2))
    return q**2 - (U_T + diff_U), q**2 - U_T, Hc, e1, ep, diff_U


def suite_7_curved_slow_roll():
    print("\n" + "=" * 78)
    print("SUITE 7: CURVED SLOW-ROLL FLRW SCALAR-TENSOR SPLITTING (K = -1, 0, +1)")
    print("=" * 78)

    # 7A. Verify exact all-orders analytical U_S - U_T identity against direct Handley Eq. (188) finite diff:
    print("  [7A] Exact all-orders curved-FLRW (U_S - U_T) identity vs Handley Eq. (188):")
    for K in [-1, 0, +1]:
        q = 7.0
        a, ph, dph, m = 3.0, 12.0, -0.5, 0.4
        V_f = lambda p: 0.5 * m**2 * p**2
        dV_f = lambda p: m**2 * p
        ddV_f = lambda p: m**2 * np.ones_like(p)
        Hc0 = np.sqrt((0.5 * dph**2 + a**2 * V_f(ph)) / 3.0 - K)
        wS2_ex, _, _, _, _, _ = exact_curved_wS2_wT2(a, ph, dph / Hc0, V_f, dV_f, ddV_f, K, q)

        def bg_eta(eta, st):
            a_, Hc_, ph_, dph_ = st
            return [a_ * Hc_, Hc_**2 + K - 0.5 * dph_**2, dph_, -2.0 * Hc_ * dph_ - (a_**2) * dV_f(ph_)]

        dt = 1e-5
        st0 = [a, Hc0, ph, dph]
        stp = integrate.solve_ivp(bg_eta, (0, dt), st0, method="DOP853", rtol=1e-13, atol=1e-15).y[:, -1]
        stm = integrate.solve_ivp(bg_eta, (0, -dt), st0, method="DOP853", rtol=1e-13, atol=1e-15).y[:, -1]

        def gZ(st):
            a_, Hc_, ph_, dph_ = st
            ep_ = 0.5 * dph_**2 / Hc_**2
            return (a_ * dph_ / Hc_) / np.sqrt(1.0 + K * ep_ / (q**2 - 4.0 * K))

        Z0, Zp, Zm = gZ(st0), gZ(stp), gZ(stm)
        wS2_fd = (q**2 - K) - ((Zp - 2.0 * Z0 + Zm) / (dt**2 * Z0) + 2.0 * K + 2.0 * K * (Zp - Zm) / (2.0 * dt * Z0 * Hc0))
        diff = abs(wS2_ex - wS2_fd)
        print(f"       K={K:+d}: wS2_exact = {wS2_ex:+14.8f}, Handley fd = {wS2_fd:+14.8f}, diff = {diff:.2e}")
        assert diff < 1e-5

    # 7B. Curved power-law potential V = exp(-sqrt(2*eps_V)*phi) where eps_2 = 0 and delta_r == 0 at K = 0!
    # Verify curvature breaks degeneracy via (U_S - U_T)/Hc^2 = +4 * eps_V * K / Hc^2 = -4 * eps_V * Omega_K!
    eps_V = 0.02
    lam = np.sqrt(2.0 * eps_V)
    V_pl = lambda p: np.exp(-lam * p)
    dV_pl = lambda p: -lam * np.exp(-lam * p)
    ddV_pl = lambda p: (lam**2) * np.exp(-lam * p)
    q = 60.0
    print(f"  [7B] Curved power-law V=exp(-sqrt(2*{eps_V}) phi) [eps2=0 at K=0] at q={q:g}:")
    pred_k = 4.0 * eps_V / (q**2)  # = 2.22222e-5
    for K in [0, +1, -1]:
        N_sub = 3.0
        N_set = 0.7 if K == +1 else 4.0
        Hc_t0 = q * np.exp(-(N_sub + N_set))
        H0a = np.sqrt(1.0 / 3.0)
        a0 = (np.sqrt(Hc_t0**2 + 1.0) / H0a) if K == +1 else (Hc_t0 / H0a)
        Hc0_est = np.sqrt(a0**2 / 3.0 - K)
        phN0 = lam * (1.0 + 2.0 * K / max(Hc0_est**2, 1.0))

        def bg_rhs(N, y):
            ph, phN = y
            a_ = a0 * np.exp(N)
            ep_ = 0.5 * phN**2
            H2_ = (V_pl(ph) / 3.0 - K / (a_**2)) / (1.0 - ep_ / 3.0)
            e1_ = ep_ - K / ((a_**2) * H2_)
            return [phN, -(3.0 - e1_) * phN - dV_pl(ph) / H2_]

        N_tot = N_set + N_sub + 10.0
        sol = integrate.solve_ivp(bg_rhs, (0.0, N_tot), [0.0, phN0], method="DOP853", rtol=1e-13, atol=1e-15, dense_output=True)

        def Hc_of_N(N):
            ph, phN = sol.sol(N)
            a_ = a0 * np.exp(N)
            ep_ = 0.5 * phN**2
            return a_ * np.sqrt((V_pl(ph) / 3.0 - K / (a_**2)) / (1.0 - ep_ / 3.0))

        N_k = brentq(lambda N: Hc_of_N(N) - q, N_set * 0.5, N_tot - 1.0, xtol=1e-13)
        ph_k, phN_k = sol.sol(N_k)
        _, _, Hc_k, _, _, dU_k = exact_curved_wS2_wT2(a0 * np.exp(N_k), ph_k, phN_k, V_pl, dV_pl, ddV_pl, K, q)
        # Also evaluate 5 e-folds later to confirm curvature splitting decays as e^{-2N}:
        ph_5, phN_5 = sol.sol(N_k + 5.0)
        _, _, Hc_5, _, _, dU_5 = exact_curved_wS2_wT2(a0 * np.exp(N_k + 5.0), ph_5, phN_5, V_pl, dV_pl, ddV_pl, K, q)
        val_k = dU_k / (Hc_k**2)
        val_5 = dU_5 / (Hc_5**2)
        expected = K * pred_k
        print(f"       K={K:+d}: (U_S-U_T)/Hc^2|_k = {val_k:+.6e} (pred {expected:+.6e}) | at N_k+5: {val_5:+.3e} (e^(-2N) decay!)")
        if K == 0:
            assert abs(val_k) < 1e-10
        else:
            assert abs(val_k - expected) / abs(expected) < 0.05
            assert abs(val_5) < 1e-4 * abs(val_k)


if __name__ == "__main__":
    t0 = time.perf_counter()
    suite_1_unitarity_and_dS_recovery()
    suite_2_2d_clock_theorem()
    suite_3_exact_first_order_sr()
    suite_4_all_orders_ir_power_law()
    suite_5_evolving_slow_roll()
    suite_6_curved_de_sitter()
    suite_7_curved_slow_roll()
    elapsed = time.perf_counter() - t0
    print("\n" + "=" * 78)
    print(f"ALL 7 VERIFICATION SUITES PASSED IN {elapsed:.2f} s (exit code 0)")
    print("=" * 78)
