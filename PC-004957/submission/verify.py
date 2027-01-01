#!/usr/bin/env python3
"""
Verification suite for PC-004957 (revised):
Unitary Faddeev-Popov calculation of quantum-geometrodynamical power spectra
in general single-field slow-roll inflation (including evolving slow-roll
parameters, clock dependence in 2D minisuperspace, secular logarithm control,
exact O(kappa^2) WDW reduction & power counting, general-nu transport
normalization, Gribov-horizon breakdown analysis, and spatial curvature
K in {-1, 0, +1}).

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
    c_K1 = 3 * IK[("K1", 0)][1]
    c_J1 = 3 * IK[("J1", 0)][1]
    c_l = 3 * IK[("poly", 0, 1)][1] + 2 * IK[("poly", -3, 1)][0]
    c_0 = 3 * IK[("poly", 0, 0)][1] + 2 * IK[("poly", -3, 0)][0]
    assert c_K1 == F(2) and c_J1 == F(25, 6) and c_l == F(4) and c_0 == F(61, 12)
    assert -c_K1 * F(1, 2) == F(-1)
    assert c_K1 == F(2) and -c_J1 + c_l == F(-1, 6)
    assert -c_l == F(-4) and -c_K1 * F(1, 24) == F(-1, 12)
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

    assert dg_exact["L2"] + 2 * F(-1) == 0, "Double log must cancel in P_T!"
    print(f"  [3D] Tensor double-log coeff = 0 (EXACT CANCELLATION); r(k) ratio = -kap*H_k^2*(k*/k)^3 * eps2 * [L_tilde^2 - (17/3)*L_tilde + {49/120 + 11*PI2/12:.8f}]")


# ==============================================================================
# SUITE 4: ALL-ORDERS CONSTANT-nu FINITE-eps2 SUPERHORIZON POWER-LAW xi^{-eps2}
# ==============================================================================
def C_IR_exact(nu):
    return (3.0 / (8.0 * PI * nu)) * ((2.0 * nu - 1.0) ** 2) * (2.0 * nu + 1.0) * (2.0 ** (2.0 * nu - 2.0)) * (special.gamma(nu) ** 2)


def suite_4_all_orders_ir_power_law():
    print("\n" + "=" * 78)
    print("SUITE 4: ALL-ORDERS CONSTANT-nu FINITE-eps2 POWER-LAW & SECULAR CONTROL")
    print("=" * 78)
    eps1_t = 0.02
    xi1, xi2 = 1e-5, 1e-6
    for eps2_t in [-0.10, -0.05, +0.05, +0.10]:
        nu = 1.5 + eps1_t + 0.5 * eps2_t
        C_IR = C_IR_exact(nu)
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

    assert abs(r_st[5.0][0] - r_st[5.0][1]) / abs(r_st[5.0][1]) < 0.015
    assert abs(r_st[5.0][2] - r_st[5.0][3]) / abs(r_st[5.0][3]) < 0.02
    assert abs(r_ch[5.0][0] - r_ch[5.0][1]) / abs(r_ch[5.0][1]) < 0.02
    assert r_st[55.0][2] / r_st[55.0][0] > 150.0
    assert abs(r_hy[55.0][2] - r_hy[50.0][2]) < 0.25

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

    # 7A. Verify exact all-orders analytical U_S - U_T identity against Thavanesan-Werth-Handley (2009.05573) Eq. (11):
    print("  [7A] Exact all-orders curved-FLRW (U_S - U_T) identity vs Thavanesan-Werth-Handley (2009.05573) Eq. (11):")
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
        print(f"       K={K:+d}: wS2_exact = {wS2_ex:+14.8f}, Eq.(11) fd = {wS2_fd:+14.8f}, diff = {diff:.2e}")
        assert diff < 1e-5

    eps_V = 0.02
    lam = np.sqrt(2.0 * eps_V)
    V_pl = lambda p: np.exp(-lam * p)
    dV_pl = lambda p: -lam * np.exp(-lam * p)
    ddV_pl = lambda p: (lam**2) * np.exp(-lam * p)
    q = 60.0
    print(f"  [7B] Curved power-law V=exp(-sqrt(2*{eps_V}) phi) [eps2=0 at K=0] at q={q:g}:")
    pred_k = 4.0 * eps_V / (q**2)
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


# ==============================================================================
# SUITE 8: TRANSPORT PDE, GENERAL-nu NORMALIZATION, EXACT O(kappa^2) WDW
#          REDUCTION & POWER COUNTING, BOREL SERIES & GRIBOV-HORIZON BREAKDOWN
# ==============================================================================
def build_fock_ops(n_max_even=12):
    N_full = n_max_even + 12
    a = np.zeros((N_full, N_full), dtype=np.complex128)
    for n in range(1, N_full):
        a[n - 1, n] = np.sqrt(n)
    ad = a.T.conj()
    w = (a + ad) / np.sqrt(2.0)
    p = (a - ad) / (1j * np.sqrt(2.0))
    w2 = w @ w
    w3 = w2 @ w
    w4 = w2 @ w2
    w5 = w4 @ w
    w6 = w4 @ w2
    p2 = p @ p
    D = 0.5 * (w @ p + p @ w)
    K3 = w3 @ p + p @ w3
    K5 = w5 @ p + p @ w5
    sl0 = slice(0, n_max_even + 2)
    assert np.allclose(K3[sl0, sl0], (w2 @ D + D @ w2)[sl0, sl0])
    assert np.allclose((D @ w4 + w4 @ D)[sl0, sl0], K5[sl0, sl0])
    assert np.allclose((w4 @ D + w2 @ D @ w2 + D @ w4)[sl0, sl0], 1.5 * K5[sl0, sl0])
    even_idx = np.arange(0, n_max_even + 2, 2)
    return dict(
        w2=w2, w4=w4, w6=w6, p2=p2, D=D, K3=K3, K5=K5,
        w2p2_ac=w2 @ p2 + p2 @ w2, D2=D @ D, Dp2_ac=D @ p2 + p2 @ D, p4=p2 @ p2,
        w2K3_ac=w2 @ K3 + K3 @ w2, Dw4_ac=D @ w4 + w4 @ D, DK3_ac=D @ K3 + K3 @ D,
        p2w4_ac=p2 @ w4 + w4 @ p2, p2K3_ac=p2 @ K3 + K3 @ p2,
        N=ad @ a, even_idx=even_idx
    )


def exact_BD_R_I(x, nu):
    J = special.jv(nu, x)
    Y = special.yv(nu, x)
    dJ = 0.5 * (special.jv(nu - 1.0, x) - special.jv(nu + 1.0, x))
    dY = 0.5 * (special.yv(nu - 1.0, x) - special.yv(nu + 1.0, x))
    sq = np.sqrt(PI * x / 4.0)
    sqp = np.sqrt(PI / (16.0 * x))
    uJ, duJ = sq * J, sqp * J + sq * dJ
    uY, duY = sq * Y, sqp * Y + sq * dY
    denom = uJ**2 + uY**2
    R0 = 0.5 / denom
    I0 = (uJ * duJ + uY * duY) / denom
    w2 = 1.0 - (nu**2 - 0.25) / (x**2)
    return R0, I0, w2


def solve_fock_phase_removed(nu, p_F, x_start=0.05, x_list=(1e-2, 3e-3, 1e-3, 3e-4, 1e-4, 3e-5, 1e-5)):
    """Zero-cancellation exact perturbative Fock evolution in the exact BD + phase-removed frame."""
    ops = build_fock_ops(n_max_even=10)
    even_idx = ops["even_idx"]
    n_st = len(even_idx)
    N_even = np.diag(ops["N"])[even_idx].real

    def sl(M):
        return M[np.ix_(even_idx, even_idx)]

    w2_e, K3_e, K5_e = sl(ops["w2"]), sl(ops["K3"]), sl(ops["K5"])
    w2p2_e, D2_e, Dp2_e, p4_e = sl(ops["w2p2_ac"]), sl(ops["D2"]), sl(ops["Dp2_ac"]), sl(ops["p4"])
    w2K3_e, Dw4_e, DK3_e, p2w4_e, p2K3_e = (
        sl(ops["w2K3_ac"]), sl(ops["Dw4_ac"]), sl(ops["DK3_ac"]), sl(ops["p2w4_ac"]), sl(ops["p2K3_ac"])
    )
    w2_m, w4_m, D_m, p2_m = ops["w2"], ops["w4"], ops["D"], ops["p2"]

    Delta = 2.0 * nu + 1.0 - p_F
    pow4 = 2.0 * nu + Delta
    pow6 = 2.0 * nu + 2.0 * Delta

    t_start = -np.log(x_start)
    t_eval = np.array([-np.log(x) for x in x_list])
    t_end = float(np.max(t_eval))

    c0 = np.zeros(n_st, dtype=np.complex128)
    c0[0] = 1.0

    def get_W(x, phi_N, s4, s6_tr, s6_h3):
        R0, I0, om2 = exact_BD_R_I(x, nu)
        A = (I0**2 + om2) / (2.0 * R0)
        B = -I0
        C = 0.5 * R0
        F_val = x**p_F
        FA = F_val * A

        dp4s = -0.5 * FA * (A * (x ** (pow4 + 1.0)))
        dp6ts = (16.0 * (C * (x ** (1.0 - 2.0 * nu))) * (s4**2)
                 - 4.0 * (FA * (x ** Delta)) * (x * B) * s4)
        dp6hs = +0.5 * ((FA * (x ** Delta)) ** 2) * (A * (x ** (2.0 * nu + 1.0)))

        xW1 = ((4.0 * (C * (x ** (1.0 - pow4))) * s4 - 0.5 * FA * (x * B)) * K3_e
               - 0.5 * (x * F_val) * ((B**2) * D2_e + (A * C) * w2p2_e + (B * C) * Dp2_e + (C**2) * p4_e))

        xC_phi4 = (C * (x ** (1.0 - pow4))) * s4
        xC_phi6_tr = (C * (x ** (1.0 - pow6))) * s6_tr
        xFB_phi4 = (F_val * (x ** (1.0 - pow4))) * B * s4
        xW2_tr = (6.0 * xC_phi6_tr * K5_e
                  - 2.0 * (FA * xC_phi4) * w2K3_e
                  - 2.0 * (xFB_phi4 * B) * Dw4_e
                  - 2.0 * (F_val * B * xC_phi4) * DK3_e
                  - 2.0 * (xFB_phi4 * C) * p2w4_e
                  - 2.0 * (F_val * C * xC_phi4) * p2K3_e)

        M_mat = B * D_m + C * p2_m
        M2_mat = M_mat @ M_mat
        M3_mat = M2_mat @ M_mat
        T_A2 = sl(w4_m @ M_mat + w2_m @ M_mat @ w2_m + M_mat @ w4_m)
        T_A1 = sl(w2_m @ M2_mat + M_mat @ w2_m @ M_mat + M2_mat @ w2_m)
        T_A0 = sl(M3_mat)
        xC_phi6_h3 = (C * (x ** (1.0 - pow6))) * s6_h3
        xW2_h3 = (6.0 * xC_phi6_h3 * K5_e
                  + 0.5 * (x * (FA**2)) * T_A2
                  + 0.5 * (x * F_val * FA) * T_A1
                  + 0.5 * (x * (F_val**2)) * T_A0)

        ph = np.exp(-1j * phi_N * N_even)
        return (R0, dp4s, dp6ts, dp6hs,
                (ph[:, None]) * xW1 * (ph[None, :].conj()),
                (ph[:, None]) * xW2_tr * (ph[None, :].conj()),
                (ph[:, None]) * xW2_h3 * (ph[None, :].conj()))

    def rhs(t, y):
        x = np.exp(-t)
        phi_N, s4, s6_tr, s6_h3 = y[0].real, y[1].real, y[2].real, y[3].real
        c1 = y[4 : 4 + n_st]
        R0, dp4s, dp6ts, dp6hs, xW1_I, xW2_tr_I, xW2_h3_I = get_W(x, phi_N, s4, s6_tr, s6_h3)
        return np.concatenate([
            [-x * R0, -pow4 * s4 - dp4s, -pow6 * s6_tr - dp6ts, -pow6 * s6_h3 - dp6hs],
            -1j * (xW1_I @ c0),
            -1j * (xW1_I @ c1 + xW2_tr_I @ c0),
            -1j * (xW2_h3_I @ c0),
        ])

    y0 = np.zeros(4 + 3 * n_st, dtype=np.complex128)
    sol = integrate.solve_ivp(rhs, (t_start, t_end), y0, method="DOP853", t_eval=t_eval, rtol=1e-12, atol=1e-14)

    out = []
    for k_idx, x in enumerate(x_list):
        phi_N = sol.y[0, k_idx].real
        c1 = sol.y[4 : 4 + n_st, k_idx]
        c2_tr = sol.y[4 + n_st : 4 + 2 * n_st, k_idx]
        c2_h3 = sol.y[4 + 2 * n_st : 4 + 3 * n_st, k_idx]
        ph = np.exp(-1j * phi_N * N_even)
        w2_I = (ph[:, None]) * w2_e * (ph[None, :].conj())
        norm2 = 2.0 * np.real(np.vdot(c0, c2_tr)) + np.real(np.vdot(c1, c1))
        d1 = 4.0 * np.real(np.vdot(c0, w2_I @ c1))
        d2_tr = 4.0 * np.real(np.vdot(c0, w2_I @ c2_tr)) + 2.0 * np.real(np.vdot(c1, w2_I @ c1))
        d2_h3 = 4.0 * np.real(np.vdot(c0, w2_I @ c2_h3))
        out.append((x, d1, d2_tr, d2_h3, norm2))
    return out


def suite_8_transport_o2_and_gribov_breakdown():
    print("\n" + "=" * 78)
    print("SUITE 8: TRANSPORT PDE, nu!=3/2 NORMALIZATION, O(kappa^2) WDW & GRIBOV HORIZON")
    print("=" * 78)

    # 8A. Exact O(kappa^2) Hermitian reduction of the 2nd-order WDW equation:
    eta0 = -0.7
    F_dS = lambda e: e**4
    dF_dS = lambda e: 4.0 * (e**3)
    ddF_dS = lambda e: 12.0 * (e**2)
    Q0_dS = lambda e: (9.0 / 8.0) * (e**2)
    ops_s = build_fock_ops(n_max_even=8)
    w2_s, p2_s = ops_s["w2"], ops_s["p2"]
    H_op = lambda e: 0.5 * (p2_s + (1.0 - 2.0 / (e**2)) * w2_s)
    dH_op = lambda e: 0.5 * (4.0 / (e**3)) * w2_s
    ddH_op = lambda e: 0.5 * (-12.0 / (e**4)) * w2_s

    def M_inv_op(e, kap):
        Fv, Qv, Hv = F_dS(e), Q0_dS(e), H_op(e)
        M1 = 0.5 * Fv * Hv
        M2 = -0.375 * (Fv**2) * (Hv @ Hv) + 0.5 * Fv * Qv * np.eye(Hv.shape[0])
        return np.eye(Hv.shape[0]) - kap * M1 + (kap**2) * (M1 @ M1 - M2)

    def Heff_op(e, kap):
        Fv, dFv, ddFv, Qv = F_dS(e), dF_dS(e), ddF_dS(e), Q0_dS(e)
        Hv, dHv, ddHv = H_op(e), dH_op(e), ddH_op(e)
        FFH_pp = (dFv**2 + Fv * ddFv) * Hv + 3.0 * Fv * dFv * dHv + (Fv**2) * ddHv
        H1 = -0.5 * Fv * (Hv @ Hv) + Qv * np.eye(Hv.shape[0])
        H2 = 0.5 * (Fv**2) * (Hv @ Hv @ Hv) - Fv * Qv * Hv - 0.25 * FFH_pp - (0.125j) * (Fv**2) * (Hv @ dHv - dHv @ Hv)
        return Hv + kap * H1 + (kap**2) * H2

    herm_err = float(np.max(np.abs(Heff_op(eta0, 0.1)[:8, :8] - Heff_op(eta0, 0.1)[:8, :8].conj().T)))
    print(f"  [8A] Exact O(kappa^2) WDW effective Hamiltonian Hermiticity error = {herm_err:.2e}")
    assert herm_err < 1e-14
    h = 1e-5
    ratios = []
    for kap in [1e-2, 1e-3, 1e-4]:
        def Dt(X_fn, e):
            return (X_fn(e + h) - X_fn(e - h)) / (2.0 * h) - 1j * (X_fn(e) @ Heff_op(e, kap))
        Dt_Minv = Dt(lambda ee: M_inv_op(ee, kap), eta0)
        Dt_FDt = Dt(lambda ee: F_dS(ee) * Dt(lambda e2: M_inv_op(e2, kap), ee), eta0)
        Minv0 = M_inv_op(eta0, kap)
        R_op = 1j * Dt_Minv - H_op(eta0) @ Minv0 - 0.5 * kap * Dt_FDt - kap * Q0_dS(eta0) * Minv0
        rn = float(np.max(np.abs(R_op[:4, :4])))
        ratios.append(rn / (kap**3))
        print(f"       kap={kap:.0e}: max |WDW residual| = {rn:.3e}  (res / kap^3 = {rn / kap**3:.3f})")
    assert max(ratios) / min(ratios) < 1.25  # strictly O(kappa^3) residual!
    # Also verify superhorizon power-suppression (O(x^{2*nu-1}) -> 0) of the non-H^3 O(kappa^2) WDW terms
    # (-F Q0 H, -(1/4)(F(FH)')', -(i/8) F^2 [H, H']) in the exact BD frame U(x) for de Sitter (nu = 3/2):
    w2_e8, D_e8, p2_e8 = ops_s["w2"][:8, :8], ops_s["D"][:8, :8], ops_s["p2"][:8, :8]
    norms_td = []
    for x_t in [1e-2, 1e-3]:
        R0, I0, om2 = exact_BD_R_I(x_t, 1.5)
        A_, B_, C_ = (I0**2 + om2) / (2.0 * R0), -I0, 0.5 * R0
        H_bd = A_ * w2_e8 + B_ * D_e8 + C_ * p2_e8
        dH_bd = -(2.0 / (x_t**3 * R0)) * w2_e8          # dH/deta = +2/eta^3 v^2 = -2/(x^3 R0) w^2
        ddH_bd = -(6.0 / (x_t**4 * R0)) * w2_e8         # d^2H/deta^2 = -6/eta^4 v^2 = -6/(x^4 R0) w^2
        Fv, dFv, ddFv, Qv = x_t**4, -4.0 * x_t**3, 12.0 * x_t**2, 1.125 * x_t**2
        FFH_pp = (dFv**2 + Fv * ddFv) * H_bd + 3.0 * Fv * dFv * dH_bd + (Fv**2) * ddH_bd
        # Exact [H_bd, dH_bd] = [H, dH]_BD: since [p_v^2/2, v^2] = -2i(-I0/R0 w^2 + D),
        # [H, dH/deta]_BD = (-2/x^3) * (-2i) * (-I0/R0 w^2 + D) = +4i/x^3 (-I0/R0 w^2 + D)
        comm_bd = (4j / (x_t**3)) * ((-I0 / R0) * w2_e8 + D_e8)
        H2_td = -Fv * Qv * H_bd - 0.25 * FFH_pp - (0.125j) * (Fv**2) * comm_bd
        norms_td.append(float(np.max(np.abs(H2_td[:4, :4]))))
    # Expect x^{2*nu - 1} = x^2 scaling => ratio norms_td[0] / norms_td[1] ~ 100!
    ratio_td = norms_td[0] / norms_td[1]
    print(f"       Non-H^3 O(kappa^2) WDW terms in BD frame: |H2_td(1e-2)|={norms_td[0]:.2e}, |H2_td(1e-3)|={norms_td[1]:.2e} (ratio={ratio_td:.1f}, x^2 -> 0!)")
    assert 90.0 < ratio_td < 110.0 and norms_td[1] < 1e-4

    # 8B. General-nu normalization (nu = 1.50, 1.60, 1.75) and O(kappa^2) LL vs NLL power counting at Delta_rho = 0:
    print("  [8B] Leading-log (Delta_rho=0) transport normalization & O(kappa^2) H^3 power counting:")
    x_grid = [1e-2, 3e-3, 1e-3, 3e-4, 1e-4, 3e-5, 1e-5]
    for nu in [1.50, 1.60, 1.75]:
        p_F = 2.0 * nu + 1.0
        c_R = PI / ((2.0 ** (2.0 * nu - 1.0)) * (special.gamma(nu) ** 2))
        cir = C_IR_exact(nu)
        gam = cir / 3.0
        ll2 = 15.0 * (gam**2)  # = (5/3) * C_IR(nu)^2
        c_h3_exact = (45.0 * ((2.0 * nu - 1.0) ** 3) * (2.0 * nu + 1.0)) / (256.0 * nu * (c_R**2))
        res = solve_fock_phase_removed(nu, p_F, x_start=0.05, x_list=x_grid)
        dNs = np.array([np.log(0.05 / r[0]) for r in res[-4:]])
        c1_fit = np.polyfit(dNs, [r[1] for r in res[-4:]], 1)
        c2t_fit = np.polyfit(dNs, [r[2] for r in res[-4:]], 2)
        c2h_fit = np.polyfit(dNs, [r[3] for r in res[-4:]], 2)
        max_n2 = max(abs(r[4]) for r in res)
        err1 = abs(c1_fit[0] - cir) / cir
        err2 = abs(c2t_fit[0] - ll2) / ll2
        err_h3_nll = abs(c2h_fit[1] - c_h3_exact) / c_h3_exact
        print(f"       nu={nu:.2f} (1/c_R={1/c_R:.6f}): d1/dN={c1_fit[0]:.7f} (C_IR={cir:.7f}, err={err1:.1e}) | "
              f"d2_tr/dN^2={c2t_fit[0]:.7f} (5/3*C_IR^2={ll2:.7f}, err={err2:.1e}) | "
              f"d2_H3: {c2h_fit[0]:+.1e}*dN^2 + {c2h_fit[1]:.5f}*dN (ana NLL={c_h3_exact:.5f}) | norm2={max_n2:.1e}")
        assert err1 < 1e-6 and err2 < 1e-6 and abs(c2h_fit[0]) < 1e-5 and err_h3_nll < 1e-4 and max_n2 < 1e-11

    # 8C. Finite Delta_rho > 0 (eps2 != 0): O(kappa^2) H^3 scales as xi^{-2*Delta} with O(Delta) ratio to d2_tr:
    print("  [8C] Finite Delta_rho > 0 (eps2 != 0): exact xi^{-2*Delta} scaling & O(Delta) ratio of O(kappa^2) H^3:")
    for eps2 in [0.05, 0.10, 0.20]:
        eps1 = 0.02
        nu = 1.5 + eps1 + 0.5 * eps2
        p_F = 4.0 + 2.0 * eps1
        Delta = eps2
        c_R = PI / ((2.0 ** (2.0 * nu - 1.0)) * (special.gamma(nu) ** 2))
        cir = C_IR_exact(nu)
        gam_full = (cir / 3.0) * (1.0 - Delta / ((2.0 * nu + 1.0) * (2.0 * nu + Delta)))
        c_h3_ana = (45.0 / 4.0) * (((2.0 * nu - 1.0) / (4.0 * c_R)) ** 2) * ((2.0 * nu - 1.0) / 2.0) * (1.0 + 1.0 / (2.0 * (nu + Delta)))
        res = solve_fock_phase_removed(nu, p_F, x_start=0.02, x_list=[1e-6, 1e-10, 1e-15])
        x, d1, d2_tr, d2_h3, n2 = res[-1]
        tau1 = (x**(-Delta) - 0.02**(-Delta)) / Delta
        tau2 = (x**(-2.0 * Delta) - 0.02**(-2.0 * Delta)) / (2.0 * Delta)
        pred_h3 = c_h3_ana * tau2
        rel_h3 = abs(d2_h3 - pred_h3) / abs(pred_h3)
        asymp_ratio = c_h3_ana * Delta / (30.0 * gam_full**2)
        print(f"       Delta={Delta:.2f} (nu={nu:.3f}, x=1e-15): d2_H3 err={rel_h3:.2e} | "
              f"d2_H3/d2_tr={d2_h3/d2_tr:.5f} (asymp O(Delta) pred={asymp_ratio:.5f})")
        assert rel_h3 < 1e-3 and abs(d2_h3 / d2_tr - asymp_ratio) / asymp_ratio < 0.65

    # 8D. All-orders (2m+1)!! moment hierarchy & Borel singularity / optimal truncation:
    ops_b = build_fock_ops(n_max_even=16)
    eidx = ops_b["even_idx"]
    M_gen = -0.5j * ops_b["K3"][np.ix_(eidx, eidx)]
    w2_b = ops_b["w2"][np.ix_(eidx, eidx)]
    c0 = np.zeros(len(eidx), dtype=np.complex128)
    c0[0] = 1.0
    cs = [c0]
    for m in range(1, 6):
        cs.append((M_gen @ cs[-1]) / m)
    print("  [8D] All-orders leading-log transport series sum (2m+1)!! (Lambda/3)^m & Borel singularity:")
    for m in range(6):
        val = sum(2.0 * np.real(np.vdot(cs[j], w2_b @ cs[m - j])) for j in range(m + 1))
        df = 1
        for k in range(1, 2 * m + 2, 2):
            df *= k
        assert abs(val - df) / df < 1e-12
    print("       Fock generator verified through m=5: coeffs = [1, 3, 15, 105, 945, 10395] == (2m+1)!! (rel err < 1e-12)")
    # Compare Cauchy PV of Borel integral vs optimal truncation at Lambda = 0.06 (tilde_Lambda = 0.02, pole at t* = 25):
    Lam = 0.06
    tLam = Lam / 3.0
    t_star = 1.0 / (2.0 * tLam)  # = 25.0
    pv_val, _ = integrate.quad(lambda t: -(2.0 / np.sqrt(PI)) * (np.sqrt(t) * np.exp(-t)) / (2.0 * tLam),
                               0.0, 80.0, weight="cauchy", wvar=t_star, epsabs=1e-13, epsrel=1e-12, limit=400)
    # Optimal truncation m_opt = 23:
    opt_sum = 0.0
    df = 1.0
    for m in range(24):
        if m > 0:
            df *= (2 * m + 1)
        opt_sum += df * (tLam**m)
    borel_amb = np.sqrt(27.0 * PI / 2.0) * (Lam ** (-1.5)) * np.exp(-1.5 / Lam)
    diff_pv = abs(pv_val - opt_sum)
    print(f"       Lambda={Lam}: PV Borel = {pv_val:.12f}, opt trunc (m<=23) = {opt_sum:.12f}, "
          f"|diff| = {diff_pv:.2e} vs Borel amb = {borel_amb:.2e}")
    assert diff_pv < borel_amb

    # 8E. Quantitative verification of Gribov-horizon breakdown (1 + 2 kap F H <= 0 => imaginary sqrt):
    print("  [8E] Gribov-horizon breakdown (superhorizon <H>_0 < 0 and 1 + 2*kap*F*H < 0 => imaginary H_eff):")
    x_sh = 1e-4
    eps_chi = 1e-6
    for nu in [1.50, 1.60, 1.75]:
        R0, I0, om2 = exact_BD_R_I(x_sh, nu)
        A_val = (I0**2 + om2) / (2.0 * R0)
        C_val = 0.5 * R0
        H_exp = 0.5 * (A_val + C_val)
        c_R = PI / ((2.0 ** (2.0 * nu - 1.0)) * (special.gamma(nu) ** 2))
        H_asymp = -(2.0 * nu - 1.0) / (8.0 * c_R) * (x_sh ** (-2.0 * nu - 1.0))
        rel_H = abs(H_exp - H_asymp) / abs(H_asymp)
        F_sh = x_sh ** (2.0 * nu + 1.0)
        w_hor = np.sqrt(2.0 * c_R / ((2.0 * nu - 1.0) * eps_chi))
        rad_below = 1.0 + 2.0 * eps_chi * F_sh * A_val * (0.5 * w_hor) ** 2
        rad_above = 1.0 + 2.0 * eps_chi * F_sh * A_val * (1.5 * w_hor) ** 2
        Heff_above = (np.sqrt(complex(rad_above)) - 1.0) / (eps_chi * F_sh)
        Lam_hor_w1 = 1.5 * (1.0 - 1.0 / (w_hor**2))  # Lambda = 3 * tLam where w(tLam; w0=1) hits w_hor!
        print(f"       nu={nu:.2f}: <H>_0={H_exp:.3e} (<0, asymp err={rel_H:.1e}) | w_hor={w_hor:.1f} | "
              f"1+2kFH(1.5 w_hor)={rad_above:+.3f} => Im(H_eff)={Heff_above.imag:.2e} != 0 | Lambda_hor(w0=1)={Lam_hor_w1:.6f}")
        assert H_exp < 0.0 and rel_H < 1e-4 and rad_below > 0.0 and rad_above < 0.0 and abs(Heff_above.imag) > 0.0


if __name__ == "__main__":
    t0 = time.perf_counter()
    suite_1_unitarity_and_dS_recovery()
    suite_2_2d_clock_theorem()
    suite_3_exact_first_order_sr()
    suite_4_all_orders_ir_power_law()
    suite_5_evolving_slow_roll()
    suite_6_curved_de_sitter()
    suite_7_curved_slow_roll()
    suite_8_transport_o2_and_gribov_breakdown()
    elapsed = time.perf_counter() - t0
    print("\n" + "=" * 78)
    print(f"ALL 8 VERIFICATION SUITES PASSED IN {elapsed:.2f} s (exit code 0)")
    print("=" * 78)
