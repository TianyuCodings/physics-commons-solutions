#!/usr/bin/env python3
"""
Verification script for PC-003935:
Unconditional Optical-Weighted p-Harmonic Bochner-Gauss-Bonnet Identities,
Sharp Capacity-Area-Willmore Inequalities, and Schwarzschild-de Sitter Rigidity.

Uses only Python 3 stdlib + numpy + scipy (no network, no sympy).
Exits 0 iff all assertions pass.
"""

import math
import numpy as np
from scipy.optimize import brentq, root
from scipy.integrate import quad


# =============================================================================
# Helper: exact stereographic S^3_+ static triple (Lambda = 3, R = 6)
# g = phi^2 delta, phi(x) = 2 / (1 + |x|^2), u(x) = (1 - |x|^2) / (1 + |x|^2)
# =============================================================================

def s3_phi(x):
    return 2.0 / (1.0 + np.dot(x, x))


def s3_u(x):
    r2 = np.dot(x, x)
    return (1.0 - r2) / (1.0 + r2)


def s3_sqrt_detg(x):
    return s3_phi(x) ** 3


def num_grad(f, x, eps=1e-6):
    g = np.zeros(3)
    for i in range(3):
        e = np.zeros(3)
        e[i] = eps
        g[i] = (f(x + e) - f(x - e)) / (2.0 * eps)
    return g


def num_div_s3(vec_contra_fn, x, eps=1e-5):
    s = 0.0
    for i in range(3):
        e = np.zeros(3)
        e[i] = eps
        vp = s3_sqrt_detg(x + e) * vec_contra_fn(x + e)[i]
        vm = s3_sqrt_detg(x - e) * vec_contra_fn(x - e)[i]
        s += (vp - vm) / (2.0 * eps)
    return s / s3_sqrt_detg(x)


# =============================================================================
# Test 1: Pointwise u-weighted p-harmonic Bochner-Gauss-Bonnet identity
#         (both exact delta = 0 and regularized delta > 0) on a generic
#         non-symmetric, non-umbilic 3-jet on S^3_+ (Lambda = 3).
# =============================================================================

def test_pointwise_p_bochner_gb():
    print("=" * 72)
    print("TEST 1: Pointwise p-family Bochner-Gauss-Bonnet divergence identity")
    print("=" * 72)

    x0 = np.array([0.21, -0.34, 0.17])
    g0_vec = np.array([0.70, -0.50, 0.90])
    H0_mat = np.array([
        [0.30, -0.40, 0.20],
        [-0.40, -0.70, 0.50],
        [0.20, 0.50, 0.10],
    ])

    def make_dh(params):
        c2, c3x, c3y, c3z = params
        c3 = np.array([c3x, c3y, c3z])

        def dh_fn(x):
            dx = x - x0
            v = np.dot(g0_vec, dx)
            return (
                g0_vec
                + H0_mat @ dx
                + c2 * v * g0_vec
                + v * np.dot(c3, dx) * g0_vec
                + 0.5 * (v ** 2) * c3
            )

        return dh_fn

    test_cases = [
        (1.5, 0.0),
        (1.5, 0.35),
        (2.0, 0.0),
        (2.0, 0.35),
        (3.0, 0.0),
        (3.0, 0.35),
        (5.0, 0.0),
        (5.0, 0.35),
        (10.0, 0.0),
        (10.0, 0.35),
    ]

    max_err = 0.0
    for p_val, delta in test_cases:
        def residual(params):
            dh_fn = make_dh(params)

            def flux(x):
                dh = dh_fn(x)
                phi = s3_phi(x)
                u = s3_u(x)
                grad_c = dh / (phi ** 2)
                norm_gh = np.linalg.norm(dh) / phi
                W = norm_gh / u
                return ((W ** 2 + delta ** 2) ** (0.5 * (p_val - 2.0))) * (grad_c / u)

            def Lp(x):
                return num_div_s3(flux, x, eps=1e-5)

            val = Lp(x0)
            gval = num_grad(Lp, x0, eps=1e-4)
            return np.array([val, gval[0], gval[1], gval[2]])

        # Solve 2nd-order coefficient c2 first, then full 4-vector for robust convergence
        def res_c2(c2_arr):
            return residual([c2_arr[0], 0.0, 0.0, 0.0])[0]

        c2_init = brentq(lambda c: res_c2([c]), -5.0, 5.0)
        sol = root(residual, np.array([c2_init, 0.0, 0.0, 0.0]), method="hybr", tol=1e-11)
        res_norm = float(np.linalg.norm(residual(sol.x)))
        assert res_norm < 1e-6, f"PDE jet residual too large ({res_norm}) for p={p_val}, delta={delta}"

        dh_fn = make_dh(sol.x)

        def W_fn(x):
            dh = dh_fn(x)
            return (np.linalg.norm(dh) / s3_phi(x)) / s3_u(x)

        def nu_contra_fn(x):
            dh = dh_fn(x)
            return dh / (s3_phi(x) * np.linalg.norm(dh))

        def nu_cov_fn(x):
            dh = dh_fn(x)
            return s3_phi(x) * dh / np.linalg.norm(dh)

        def Ztilde_contra(x):
            dW_cov = num_grad(W_fn, x, eps=1e-6)
            phi = s3_phi(x)
            gradW_c = dW_cov / (phi ** 2)
            nu_c = nu_contra_fn(x)
            d_nu_W = np.dot(dW_cov, nu_c)
            W = W_fn(x)
            coeff = (p_val - 2.0) * (W ** 2) / (W ** 2 + delta ** 2)
            return s3_u(x) * (gradW_c + coeff * d_nu_W * nu_c)

        divZ = num_div_s3(Ztilde_contra, x0, eps=1e-4)
        norm_gh0 = np.linalg.norm(dh_fn(x0)) / s3_phi(x0)
        LHS = divZ / norm_gh0

        # Compute H, |A|^2, 2 K_Sigma, and tangential gradients at x0
        phi0 = s3_phi(x0)
        dlogphi0 = num_grad(s3_phi, x0, eps=1e-6) / phi0
        nu_cov0 = nu_cov_fn(x0)
        d_nu_cov = np.zeros((3, 3))
        for i in range(3):
            e = np.zeros(3)
            e[i] = 1e-6
            d_nu_cov[i] = (nu_cov_fn(x0 + e) - nu_cov_fn(x0 - e)) / 2e-6
        nabla_nu = np.zeros((3, 3))
        for i in range(3):
            for j in range(3):
                gam_nu = 0.0
                for k in range(3):
                    gam = (
                        dlogphi0[i] * (1.0 if k == j else 0.0)
                        + dlogphi0[j] * (1.0 if k == i else 0.0)
                        - dlogphi0[k] * (1.0 if i == j else 0.0)
                    )
                    gam_nu += gam * nu_cov0[k]
                nabla_nu[i, j] = d_nu_cov[i, j] - gam_nu

        t1 = np.cross(nu_cov0, np.array([1.0, 0.0, 0.0]))
        t1 = t1 / (phi0 * np.linalg.norm(t1))
        t2 = np.cross(nu_cov0, t1)
        t2 = t2 / (phi0 * np.linalg.norm(t2))
        A = np.array([
            [t1 @ nabla_nu @ t1, t1 @ nabla_nu @ t2],
            [t2 @ nabla_nu @ t1, t2 @ nabla_nu @ t2],
        ])
        H0 = float(np.trace(A))
        A2 = float(np.sum(A ** 2))
        # Ensure genuinely non-umbilic test point
        traceless_A2 = A2 - 0.5 * H0 ** 2
        assert traceless_A2 > 1e-2, f"Test point accidentally umbilic: |mathring A|^2={traceless_A2}"

        # Gauss equation on S^3_+ (R=6, Ric(nu,nu)=2): 2 K_Sigma = 2 + H^2 - |A|^2
        two_K = 2.0 + H0 ** 2 - A2
        u0 = s3_u(x0)
        du0 = num_grad(s3_u, x0, eps=1e-6)
        grad_sig_u_sq = (np.dot(du0, t1) ** 2 + np.dot(du0, t2) ** 2) / (u0 ** 2)

        def uW_fn(x):
            return np.linalg.norm(dh_fn(x)) / s3_phi(x)

        uW0 = uW_fn(x0)
        duW0 = num_grad(uW_fn, x0, eps=1e-6)
        grad_sig_uW_sq = (np.dot(duW0, t1) ** 2 + np.dot(duW0, t2) ** 2) / (uW0 ** 2)

        W0 = W_fn(x0)
        q_delta = ((p_val - 1.0) * W0 ** 2 + delta ** 2) / (W0 ** 2 + delta ** 2)
        RHS = 6.0 - two_K + (1.0 / q_delta) * (H0 ** 2) + grad_sig_uW_sq + grad_sig_u_sq

        diff = abs(LHS - RHS)
        max_err = max(max_err, diff)
        print(
            f"  p={p_val:4.1f}, delta={delta:4.2f} | res={res_norm:.1e} | |A0|^2={traceless_A2:.3f} "
            f"| LHS={LHS:+.8f} | RHS={RHS:+.8f} | err={diff:.2e}"
        )
        assert diff < 1e-5, f"Mismatch for p={p_val}, delta={delta}: {diff}"

    print(f"  PASS (max pointwise error = {max_err:.2e})\n")


# =============================================================================
# Test 2: Exact 6D lift PDE identity div_g(u^{-1} grad(u^2 v)) = u(Delta_6 v - 2 Lam v)
#         and horizon Taylor recursion / boundary expansion W(s, y)
# =============================================================================

def test_6d_lift_and_horizon_recursion():
    print("=" * 72)
    print("TEST 2: 6D lift identity, horizon Taylor recursion, and W(s,y) expansion")
    print("=" * 72)

    # Part 2A: Verify div_g(u^{-1} grad(u^2 v)) = u (u^{-3} div_g(u^3 grad v) - 2 Lam v)
    # for an arbitrary smooth function v on S^3_+ (Lambda = 3).
    x0 = np.array([0.18, -0.27, 0.31])

    def v_fn(x):
        return 1.3 + 0.7 * x[0] - 0.5 * x[1] ** 2 + 0.9 * x[0] * x[2] + 0.4 * math.sin(x[1] + x[2])

    def grad_v_cov(x):
        c = 0.4 * math.cos(x[1] + x[2])
        return np.array([0.7 + 0.9 * x[2], -x[1] + c, 0.9 * x[0] + c])

    def grad_u_cov(x):
        r2 = np.dot(x, x)
        return (-4.0 / ((1.0 + r2) ** 2)) * x

    def flux_h(x):
        u = s3_u(x)
        dh_cov = (u ** 2) * grad_v_cov(x) + 2.0 * u * v_fn(x) * grad_u_cov(x)
        return (dh_cov / (s3_phi(x) ** 2)) / u

    def flux_v6(x):
        return (s3_u(x) ** 3) * (grad_v_cov(x) / (s3_phi(x) ** 2))

    lhs_6d = num_div_s3(flux_h, x0, eps=1e-5)
    rhs_6d = s3_u(x0) * (num_div_s3(flux_v6, x0, eps=1e-5) / (s3_u(x0) ** 3) - 6.0 * v_fn(x0))
    err_6d = abs(lhs_6d - rhs_6d)
    print(f"  2A. 6D lift identity: LHS={lhs_6d:+.12f}, RHS={rhs_6d:+.12f}, err={err_6d:.2e}")
    assert err_6d < 1e-9

    # Part 2B: Verify horizon Taylor recursion against exact SdS Gaussian normal expansion
    # Metric: g = ds^2 + rho(s)^2 g_{S^2}, u = u(s), s = dist from cosmological horizon S_c
    # Recursion from static equations:
    #   d_s^2 u + 2 A(s) d_s u = -Lam u,
    #   d_s(u A) = u (rho^{-2} - Lam - 2 A^2),
    #   d_s rho = rho A.
    Lam = 3.0
    m = 0.12
    r0 = m ** (1.0 / 3.0)
    rc = brentq(lambda r: 1.0 - r ** 2 - 2.0 * m / r, r0, 1.0)
    umax = math.sqrt(1.0 - r0 ** 2 - 2.0 * m / r0)
    kc = (3.0 * rc ** 2 - 1.0) / (2.0 * rc * umax)

    # Compute exact SdS solution rho(s), u(s) by integrating ds = -dr / sqrt(1 - r^2 - 2m/r)
    # Using power series in s via our lower-triangular recursion up to order s^9:
    # rho(s) = sum_{k>=0} rho_{2k} s^{2k}, A(s) = sum_{k>=0} a_{2k+1} s^{2k+1}, u(s) = sum_{k>=0} u_{2k+1} s^{2k+1}
    N = 10  # polynomials of degree up to N-1
    rho_c = np.zeros(N)
    u_c = np.zeros(N)
    a_c = np.zeros(N)
    rho_c[0] = rc
    u_c[1] = kc

    def poly_mul(p, q, deg):
        return sum(p[i] * q[deg - i] for i in range(deg + 1))

    # Compute inv_rho2 series iteratively: rho^2 * inv_rho2 = 1
    inv_rho2 = np.zeros(N)
    inv_rho2[0] = 1.0 / (rc ** 2)

    for k in range(4):  # k = 0, 1, 2, 3 -> determines u_{2k+1}, a_{2k+1}, rho_{2k+2}
        if k >= 1:
            # From u'' + 2 A u' = -Lam u at order s^{2k-1}:
            # (2k+1)(2k) u_{2k+1} + 2 * coeff_{2k-1}(A * u') = -Lam u_{2k-1}
            u_prime = np.zeros(N)
            for j in range(1, N):
                u_prime[j - 1] = j * u_c[j]
            au_term = poly_mul(a_c, u_prime, 2 * k - 1)
            u_c[2 * k + 1] = (-Lam * u_c[2 * k - 1] - 2.0 * au_term) / ((2 * k + 1) * (2 * k))

        # Update inv_rho2 at order 2k from rho^2 * inv_rho2 = 1
        if k >= 1:
            rho2_c = np.zeros(N)
            for j in range(2 * k + 1):
                rho2_c[j] = poly_mul(rho_c, rho_c, j)
            s_sum = sum(rho2_c[j] * inv_rho2[2 * k - j] for j in range(1, 2 * k + 1))
            inv_rho2[2 * k] = -s_sum / rho2_c[0]

        # From d_s(u A) = u (inv_rho2 - Lam - 2 A^2) at order s^{2k+1}:
        # LHS coeff of s^{2k+1} is (2k+2) * coeff_{2k+2}(u * A)
        # = (2k+2) * (u_1 a_{2k+1} + sum_{j=1}^k u_{2j+1} a_{2(k-j)+1})
        rhs_factor = inv_rho2.copy()
        rhs_factor[0] -= Lam
        a2_c = np.zeros(N)
        for j in range(2 * k + 1):
            a2_c[j] = poly_mul(a_c, a_c, j)
        rhs_factor -= 2.0 * a2_c
        rhs_val = poly_mul(u_c, rhs_factor, 2 * k + 1)
        lower_ua = sum(u_c[2 * j + 1] * a_c[2 * (k - j) + 1] for j in range(1, k + 1))
        a_c[2 * k + 1] = (rhs_val / (2 * k + 2) - lower_ua) / u_c[1]

        # From d_s rho = rho * A at order s^{2k+1}:
        # (2k+2) rho_{2k+2} = coeff_{2k+1}(rho * A)
        if 2 * k + 2 < N:
            rho_c[2 * k + 2] = poly_mul(rho_c, a_c, 2 * k + 1) / (2 * k + 2)

    # Compare recursion series at s_test = 0.05 against exact SdS ODE integration!
    s_test = 0.05
    # Exact: s(r) = int_r^{rc} dr' / sqrt(1 - r'^2 - 2m/r'), use substitution r' = rc - tau^2
    # to eliminate the integrable square-root endpoint singularity at r' = rc!
    def s_of_r(r):
        tau_max = math.sqrt(rc - r)
        def integrand(tau):
            t = rc - tau * tau
            val_f = 1.0 - t * t - 2.0 * m / t
            # val_f = (rc - t) * (t^2 + rc*t + rc^2 - 1)/t ... wait:
            # 1 - t^2 - 2m/t = (rc - t) * (rc*t^2 + (rc^2 - 1)*t + 2m) / (rc * t)
            # No, direct factorization: (1 - t^2 - 2m/t) = ((rc - t)/t) * (t*(rc + t) - 2m/rc)?
            # Check: (rc - t)*(t*(rc+t) - (1-rc^2)) = (rc-t)*(rc*t + t^2 - 1 + rc^2)
            # = rc^2*t + rc*t^2 - rc + rc^3 - rc*t^2 - t^3 + t - rc^2*t = t - t^3 - (rc - rc^3) = t - t^3 - 2m!
            # EXACT! So (1 - t^2 - 2m/t) / (rc - t) = (rc^2 + rc*t + t^2 - 1) / t!
            q_smooth = (rc * rc + rc * t + t * t - 1.0) / t
            return 2.0 / math.sqrt(q_smooth)
        val, _ = quad(integrand, 0.0, tau_max, epsabs=1e-14, epsrel=1e-14)
        return val

    r_exact = brentq(lambda r: s_of_r(r) - s_test, r0, rc - 1e-12, xtol=1e-15)
    u_exact = math.sqrt(1.0 - r_exact ** 2 - 2.0 * m / r_exact) / umax
    rho_rec = sum(rho_c[j] * (s_test ** j) for j in range(N))
    u_rec = sum(u_c[j] * (s_test ** j) for j in range(N))
    err_rho = abs(rho_rec - r_exact)
    err_u = abs(u_rec - u_exact)
    print(f"  2B. Horizon recursion at s={s_test}: rho_err={err_rho:.2e}, u_err={err_u:.2e}")
    assert err_rho < 1e-11 and err_u < 1e-11

    # Part 2C: Verify exact W(r, y) boundary expansion on SdS (constant W0)
    # AND on off-center optical-harmonic function on S^3_+ (non-constant W0)!
    rb = brentq(lambda r: 1.0 - r ** 2 - 2.0 * m / r, 1e-9, r0)
    C2 = umax * 4.0 * math.pi * rb * rc / (rc - rb)
    W0 = C2 / (4.0 * math.pi * rc ** 2)
    K_Sc = 1.0 / (rc ** 2)
    h_val = (1.0 / r_exact - 1.0 / rc) / (1.0 / rb - 1.0 / rc)
    W_exact = C2 / (4.0 * math.pi * r_exact ** 2)
    slope_pred = (Lam - K_Sc) / kc
    slope_exact = (W_exact - W0) / h_val
    W_quad = W0 + slope_pred * h_val + (4.0 * math.pi * (umax ** 2) / C2) * (h_val ** 2)
    err_W = abs(W_exact - W_quad)
    print(
        f"  2C. SdS W(r,y) expansion: slope_pred={slope_pred:.8f}, "
        f"slope_num={slope_exact:.8f}, exact_quad_err={err_W:.2e}"
    )
    assert err_W < 1e-13

    # Non-constant W0 check on S^3_+ (Lam=3, K_{S_c}=1, kc=1) with off-center H^3 Green's function
    a0 = 0.25
    alpha0 = 0.7

    def h_s3_ra(r, alpha):
        R = (1.0 - math.sin(r)) / math.cos(r)
        # |x - a|^2 = R^2 + a0^2 - 2 a0 R cos(alpha), 1 - R^2 = 2 sin(r)/(1 + sin(r))
        d2 = R * R + a0 * a0 - 2.0 * a0 * R * math.cos(alpha)
        sh2 = d2 * (1.0 + math.sin(r)) / (2.0 * math.sin(r) * (1.0 - a0 * a0))
        ch = 1.0 + 2.0 * sh2
        sh = 2.0 * math.sqrt(sh2 * (1.0 + sh2))
        return 1.0 / (sh * (ch + sh))

    def W_s3_ra(r, alpha):
        # Compute analytical derivatives of h_s3_ra via complex-step differentiation (machine precision!)
        h_eps = 1e-12
        def h_cplx(rc_z, al_z):
            sr = np.sin(rc_z)
            cr = np.cos(rc_z)
            R = (1.0 - sr) / cr
            d2 = R * R + a0 * a0 - 2.0 * a0 * R * np.cos(al_z)
            sh2 = d2 * (1.0 + sr) / (2.0 * sr * (1.0 - a0 * a0))
            ch = 1.0 + 2.0 * sh2
            sh = 2.0 * np.sqrt(sh2 * (1.0 + sh2))
            return 1.0 / (sh * (ch + sh))

        dh_dr = float(np.imag(h_cplx(r + 1j * h_eps, alpha)) / h_eps)
        dh_da = float(np.imag(h_cplx(r, alpha + 1j * h_eps)) / h_eps)
        norm_gh = math.sqrt(dh_dr ** 2 + (dh_da / math.cos(r)) ** 2)
        return norm_gh / math.sin(r)

    def W0_s3(alpha):
        D = 1.0 + a0 * a0 - 2.0 * a0 * math.cos(alpha)
        return ((1.0 - a0 * a0) / D) ** 2

    # Analytical Delta_{S^2} W0 and |grad W0|^2 for W0 = (1-a0^2)^2 / D^2
    D0 = 1.0 + a0 * a0 - 2.0 * a0 * math.cos(alpha0)
    w0_val = W0_s3(alpha0)
    dD = 2.0 * a0 * math.sin(alpha0)
    d2D = 2.0 * a0 * math.cos(alpha0)
    dw0 = -2.0 * w0_val * dD / D0
    d2w0 = w0_val * (6.0 * (dD / D0) ** 2 - 2.0 * d2D / D0)
    lap_w0 = d2w0 + (math.cos(alpha0) / math.sin(alpha0)) * dw0
    pred_nc = (3.0 - 1.0) - lap_w0 / (2.0 * w0_val) + (dw0 ** 2) / (4.0 * w0_val ** 2)
    r_nc = 5e-3
    s1 = (W_s3_ra(r_nc, alpha0) - w0_val) / h_s3_ra(r_nc, alpha0)
    s2 = (W_s3_ra(0.5 * r_nc, alpha0) - w0_val) / h_s3_ra(0.5 * r_nc, alpha0)
    slope_nc = (4.0 * s2 - s1) / 3.0
    err_nc = abs(slope_nc - pred_nc)
    print(
        f"  2D. Non-constant W0 expansion on S^3_+: slope_pred={pred_nc:.10f}, "
        f"slope_num={slope_nc:.10f}, err={err_nc:.2e}"
    )
    assert err_nc < 1e-9
    print("  PASS\n")


# =============================================================================
# Test 3: Theorem 2 (Optical-capacity concavity inequalities) & Theorem 3
#         (p-family Area-Willmore inequality) calibration across all SdS & Nariai
# =============================================================================

def test_sds_calibration():
    print("=" * 72)
    print("TEST 3: Exact SdS & Nariai calibration of Theorems 2 & 3")
    print("=" * 72)

    Lam = 3.0
    m_max = 1.0 / (3.0 * math.sqrt(3.0))
    fracs = [0.02, 0.1, 0.3, 0.5, 0.8, 0.95, 0.999]

    print("  3A. Theorem 2 (p = 2 capacity-area-surface-gravity & Green-kernel equalities):")
    for frac in fracs:
        m = frac * m_max
        r0 = m ** (1.0 / 3.0)
        rb = brentq(lambda r: 1.0 - r ** 2 - 2.0 * m / r, 1e-12, r0, xtol=1e-15)
        rc = brentq(lambda r: 1.0 - r ** 2 - 2.0 * m / r, r0, 1.0, xtol=1e-15)
        umax = math.sqrt(1.0 - r0 ** 2 - 2.0 * m / r0)
        kb = (1.0 - 3.0 * rb ** 2) / (2.0 * rb * umax)
        kc = (3.0 * rc ** 2 - 1.0) / (2.0 * rc * umax)
        Ab = 4.0 * math.pi * rb ** 2
        Ac = 4.0 * math.pi * rc ** 2
        C2 = umax * 4.0 * math.pi * rb * rc / (rc - rb)
        inv_diff = 1.0 / rb - 1.0 / rc

        def A_of_s(s):
            inv_r = 1.0 / rc + s * inv_diff
            return 4.0 * math.pi / (inv_r ** 2)

        # (i) Horizon-weighted integrals
        int_s_A2, _ = quad(lambda s: s * (A_of_s(s) ** 2), 0.0, 1.0, epsabs=1e-13, epsrel=1e-13)
        int_1ms_A2, _ = quad(lambda s: (1.0 - s) * (A_of_s(s) ** 2), 0.0, 1.0, epsabs=1e-13, epsrel=1e-13)
        lhs_b = (Lam / C2) * int_s_A2
        lhs_c = (Lam / C2) * int_1ms_A2
        err_b = abs(lhs_b - kb * Ab) / (kb * Ab)
        err_c = abs(lhs_c - kc * Ac) / (kc * Ac)
        assert err_b < 1e-11 and err_c < 1e-11

        # (ii) Green-kernel bound: max achieved at s0 = h_2(r0)
        s0 = (1.0 / r0 - 1.0 / rc) / inv_diff
        int_G_A2, _ = quad(
            lambda s: (min(s0, s) - s0 * s) * (A_of_s(s) ** 2),
            0.0,
            1.0,
            points=[s0],
            epsabs=1e-13,
            epsrel=1e-13,
        )
        err_G = abs(C2 ** 2 - 2.0 * Lam * int_G_A2) / (C2 ** 2)
        assert err_G < 1e-11

        # (iii) Explicit lower bounds
        Amin = min(Ab, Ac)
        lb1 = 0.5 * math.sqrt(Lam) * Amin
        lb2 = Lam * (Amin ** 2) / (2.0 * kb * Ab)
        lb3 = Lam * (Amin ** 2) / (2.0 * kc * Ac)
        assert C2 >= max(lb1, lb2, lb3) - 1e-12

        print(
            f"    m/mmax={frac:5.3f} | rel_err_b={err_b:.1e} | rel_err_c={err_c:.1e} "
            f"| rel_err_G={err_G:.1e} | C2={C2:.4f} >= max_lb={max(lb1, lb2, lb3):.4f}"
        )

    # Nariai calibration (m = m_max): A(s) = 4 pi / Lam, kb = kc = sqrt(Lam), C2 = 2 pi / sqrt(Lam)
    A_nar = 4.0 * math.pi / Lam
    C2_nar = 2.0 * math.pi / math.sqrt(Lam)
    k_nar = math.sqrt(Lam)
    assert abs((Lam / C2_nar) * 0.5 * (A_nar ** 2) - k_nar * A_nar) < 1e-14
    assert abs(C2_nar ** 2 - 2.0 * Lam * (1.0 / 8.0) * (A_nar ** 2)) < 1e-14
    assert abs(C2_nar - 0.5 * math.sqrt(Lam) * A_nar) < 1e-14
    print("    Nariai limit: all Theorem 2(i)-(iii) equalities verified to < 1e-14!")

    # Part 3B: Theorem 3 (p-family Area-Willmore exact equality on SdS for all p > 1)
    print("  3B. Theorem 3 (p-family Area-Willmore exact equality on SdS):")
    p_values = [1.25, 1.5, 2.0, 3.0, 5.0, 10.0, 50.0, 200.0]
    for frac in [0.1, 0.5, 0.9]:
        m = frac * m_max
        r0 = m ** (1.0 / 3.0)
        rb = brentq(lambda r: 1.0 - r ** 2 - 2.0 * m / r, 1e-12, r0, xtol=1e-15)
        rc = brentq(lambda r: 1.0 - r ** 2 - 2.0 * m / r, r0, 1.0, xtol=1e-15)
        max_p_err = 0.0
        for p in p_values:
            # ds/dr = |h_p'(r)|
            if abs(p - 3.0) < 1e-12:
                norm_c = 1.0 / math.log(rc / rb)
                ds_dr = lambda r: norm_c / r
            else:
                q = (3.0 - p) / (p - 1.0)
                norm_c = q / (rb ** (-q) - rc ** (-q))
                ds_dr = lambda r, q=q, nc=norm_c: nc * (r ** (-(q + 1.0)))

            # int_M 2 Lam |grad h_p| dmu = int_{rb}^{rc} 2 Lam (4 pi r^2) ds_dr dr
            # int_M (1/(p-1)) H^2 |grad h_p| dmu = int_{rb}^{rc} (1/(p-1)) (16 pi (1 - r^2 - 2m/r)) ds_dr dr
            area_term, _ = quad(lambda r: 2.0 * Lam * 4.0 * math.pi * (r ** 2) * ds_dr(r), rb, rc, epsabs=1e-12, epsrel=1e-12)
            will_term, _ = quad(
                lambda r: (1.0 / (p - 1.0)) * 16.0 * math.pi * max(0.0, 1.0 - r ** 2 - 2.0 * m / r) * ds_dr(r),
                rb,
                rc,
                epsabs=1e-12,
                epsrel=1e-12,
            )
            total = area_term + will_term
            err = abs(total - 8.0 * math.pi) / (8.0 * math.pi)
            max_p_err = max(max_p_err, err)
            assert err < 1e-10, f"Theorem 3 mismatch for m/mmax={frac}, p={p}: {err}"
            if p == 200.0:
                # Verify p -> infinity limit approaches MKNI area average (Ab + Ac + sqrt(Ab Ac))/3 = 4 pi / Lam
                int_dh_inf = area_term / (2.0 * Lam)
                mkni_avg = (4.0 * math.pi / 3.0) * (rb ** 2 + rc ** 2 + rb * rc)
                assert abs(mkni_avg - 4.0 * math.pi / Lam) < 1e-12
                assert abs(int_dh_inf - mkni_avg) / mkni_avg < 0.015
        print(f"    m/mmax={frac:4.2f} | all p in {p_values} match 8*pi (max rel err = {max_p_err:.2e})")

    print("  PASS\n")


# =============================================================================
# Test 4: Strict inequality check on a non-symmetric optical-harmonic solution
#         (off-center annular shell in S^3_+ where u is NOT constant on level sets)
# =============================================================================

def test_strict_inequality_nonsymmetric():
    print("=" * 72)
    print("TEST 4: Strict inequality verification on off-center static shell")
    print("=" * 72)

    # On S^3_+ (Lambda = 3), the optical metric g_bar = u^{-2} g is literally hyperbolic
    # 3-space H^3 (Poincare ball model: g_bar = (2/(1-r^2))^2 delta)!
    # Proof: phi / u = (2/(1+r^2)) / ((1-r^2)/(1+r^2)) = 2 / (1 - r^2)!
    # Therefore EVERY H^3-harmonic function solves div_g(u^{-1} grad h) = 0 EXACTLY!
    # Take the H^3 Green's function centered at an OFF-CENTER point a = (0, 0, a0), a0 = 0.25!
    # The H^3 hyperbolic distance rho(x, a) from a satisfies:
    #   sinh^2(rho/2) = |x - a|^2 / ((1 - |x|^2)(1 - |a|^2))
    # and the exact H^3-harmonic radial function is f(rho) = coth(rho) - 1!
    # Its level sets Sigma_s are hyperbolic spheres centered at a (which are Euclidean spheres
    # NOT concentric with the origin!), so u is NON-CONSTANT on every Sigma_s!
    # We verify on a shell rho in [rho1, rho2] that:
    # (1) div_g(u^{-1} grad h) = 0 holds identically to machine precision;
    # (2) Cauchy-Schwarz deficit int W^{-1} dA - A^2 / C > 0 strictly;
    # (3) F'(s) = 2 Lam A - 8 pi + int (H^2 + |grad_Sig |grad h||^2/|grad h|^2 + |grad_Sig u|^2/u^2) dA
    #     holds EXACTLY, with strictly positive gradient deficit terms!

    a = np.array([0.0, 0.0, 0.25])
    a2 = float(np.dot(a, a))

    def sinh_half_rho_sq(x):
        r2 = np.dot(x, x)
        return np.dot(x - a, x - a) / ((1.0 - r2) * (1.0 - a2))

    def h_offcenter(x):
        sh2 = sinh_half_rho_sq(x)
        # cosh(rho) = 1 + 2 sh2, sinh(rho) = 2 sqrt(sh2 (1 + sh2))
        ch = 1.0 + 2.0 * sh2
        sh = 2.0 * math.sqrt(sh2 * (1.0 + sh2))
        return ch / sh - 1.0  # coth(rho) - 1

    # (1) Check div_g(u^{-1} grad h) = 0 at a generic point using analytical grad h
    x_test = np.array([0.15, -0.22, 0.41])

    def grad_h_offcenter_cov(x):
        r2 = float(np.dot(x, x))
        d2 = float(np.dot(x - a, x - a))
        denom = (1.0 - r2) * (1.0 - a2)
        sh2 = d2 / denom
        # d(sh2)/dx = 2(x - a)/denom + 2 d2 x / ((1 - r2)^2 (1 - a2))
        dsh2 = 2.0 * (x - a) / denom + 2.0 * sh2 * x / (1.0 - r2)
        # h = (1 + 2 sh2) / (2 sqrt(sh2 (1 + sh2))) - 1
        # dh/d(sh2) = -1 / (4 (sh2 (1 + sh2))^(3/2))
        dh_dsh2 = -0.25 / ((sh2 * (1.0 + sh2)) ** 1.5)
        return dh_dsh2 * dsh2

    def flux_off(x):
        return (grad_h_offcenter_cov(x) / (s3_phi(x) ** 2)) / s3_u(x)

    pde_res = abs(num_div_s3(flux_off, x_test, eps=1e-6))
    print(f"  4A. Exact off-center optical-harmonic PDE residual: {pde_res:.2e}")
    assert pde_res < 1e-9

    # (2) Evaluate exact Cauchy-Schwarz deficit and F'(s) on the hyperbolic sphere rho = rho0 = 0.8
    # Using Mobius isometry of Poincare ball mapping 0 -> a:
    # T_a(y) = ((1 - |a|^2) y + (1 + |y|^2 + 2 a.y) a) / (1 + |a|^2 |y|^2 + 2 a.y)
    # A hyperbolic sphere of radius rho0 around a is T_a(R * S^2) where R = tanh(rho0 / 2)!
    rho0 = 0.8
    R = math.tanh(rho0 / 2.0)

    def mobius(y):
        y2 = np.dot(y, y)
        ay = np.dot(a, y)
        return ((1.0 - a2) * y + (1.0 + y2 + 2.0 * ay) * a) / (1.0 + a2 * y2 + 2.0 * ay)

    # Parameterize T_a(R (sin th cos ph, sin th sin ph, cos th)) by theta in (0, pi) (axisymmetric!)
    # Check area element dA_g = u^2 dA_{g_bar} = u^2 * sinh^2(rho0) * 2 pi sin(th) dth!
    # WAIT: T_a is an ISOMETRY of H^3 = (B^3, g_bar), so dA_{g_bar} = sinh^2(rho0) sin(th) dth dph,
    # and |grad_{g_bar} h|_{g_bar} = |f'(rho0)| = 1 / sinh^2(rho0) is CONSTANT on Sigma!
    # Therefore:
    #   |grad_g h|_g = u^{-1} |grad_{g_bar} h|_{g_bar} = 1 / (u sinh^2(rho0))!
    #   W = |grad_g h|_g / u = 1 / (u^2 sinh^2(rho0))!
    #   C = int W dA_g = int (1/(u^2 sinh^2(rho0))) * u^2 sinh^2(rho0) dOmega = 4 pi!
    #   A = int u^2 sinh^2(rho0) dOmega!
    #   int W^{-1} dA_g = int u^4 sinh^4(rho0) dOmega!
    sh0 = math.sinh(rho0)
    ch0 = math.cosh(rho0)

    def u_on_sphere(th):
        y = np.array([R * math.sin(th), 0.0, R * math.cos(th)])
        x = mobius(y)
        return s3_u(x)

    # Integrate over theta in [0, pi]
    A_val, _ = quad(lambda th: 2.0 * math.pi * (sh0 ** 2) * (u_on_sphere(th) ** 2) * math.sin(th), 0.0, math.pi)
    C_val, _ = quad(lambda th: 2.0 * math.pi * math.sin(th), 0.0, math.pi)  # = 4 pi
    int_Winv, _ = quad(lambda th: 2.0 * math.pi * (sh0 ** 4) * (u_on_sphere(th) ** 4) * math.sin(th), 0.0, math.pi)

    cs_deficit = int_Winv - (A_val ** 2) / C_val
    print(f"  4B. Off-center sphere rho={rho0}: C={C_val:.6f}, A={A_val:.6f}, CS deficit = {cs_deficit:.6e} > 0")
    assert cs_deficit > 1e-4

    # Verify F'(s) identity integrated on the off-center sphere rho0!
    # In H^3 = (B^3, g_bar), cosh(d_{H^3}(0, x)) = (1+|x|^2)/(1-|x|^2) = 1 / u(x).
    # By the hyperbolic law of cosines around a (with rho_a = 2 atanh(|a|)):
    #   1 / u(rho, th) = cosh(rho_a) cosh(rho) + sinh(rho_a) sinh(rho) cos(th).
    # Unit normal in +h direction is nu_g = -(1/u) d/drho (since g = u^2 g_bar).
    # Area element dA_g = u^2 sinh^2(rho) dOmega, so
    #   H_g = (1/dA_g) nu_g(dA_g) = -(2/u) coth(rho) - (2/u^2) du/drho.
    rho_a = 2.0 * math.atanh(math.sqrt(a2))
    ca, sa = math.cosh(rho_a), math.sinh(rho_a)

    def u_and_derivs(rho, th):
        ch, sh = math.cosh(rho), math.sinh(rho)
        inv_u = ca * ch + sa * sh * math.cos(th)
        u = 1.0 / inv_u
        d_inv_drho = ca * sh + sa * ch * math.cos(th)
        d_inv_dth = -sa * sh * math.sin(th)
        du_drho = -d_inv_drho * (u ** 2)
        du_dth = -d_inv_dth * (u ** 2)
        return u, du_drho, du_dth

    # Cross-check hyperbolic law of cosines against Mobius formula
    assert abs(u_and_derivs(rho0, 0.73)[0] - u_on_sphere(0.73)) < 1e-14

    def F_of_rho(rho):
        sh, ch = math.sinh(rho), math.cosh(rho)

        def integrand(th):
            u, du_drho, _ = u_and_derivs(rho, th)
            H = -2.0 * (ch / sh) / u - 2.0 * du_drho / (u ** 2)
            # -u W H dA_g = -u * (1/(u^2 sh^2)) * H * (u^2 sh^2) dOmega = -u H dOmega
            return -u * H * 2.0 * math.pi * math.sin(th)

        val, _ = quad(integrand, 0.0, math.pi, epsabs=1e-13, epsrel=1e-13)
        return val

    eps_r = 1e-6
    dF_ds_num = -(sh0 ** 2) * (F_of_rho(rho0 + eps_r) - F_of_rho(rho0 - eps_r)) / (2.0 * eps_r)

    def rhs_integrand(th):
        u, du_drho, du_dth = u_and_derivs(rho0, th)
        H = -2.0 * (ch0 / sh0) / u - 2.0 * du_drho / (u ** 2)
        term_H2 = (H ** 2) * (u ** 2) * (sh0 ** 2)
        term_grad = 2.0 * ((du_dth ** 2) / (u ** 2))
        return (term_H2 + term_grad) * 2.0 * math.pi * math.sin(th)

    int_pos, _ = quad(rhs_integrand, 0.0, math.pi, epsabs=1e-13, epsrel=1e-13)
    int_grad_only, _ = quad(
        lambda th: 2.0 * ((u_and_derivs(rho0, th)[2] ** 2) / (u_and_derivs(rho0, th)[0] ** 2))
        * 2.0 * math.pi * math.sin(th),
        0.0,
        math.pi,
        epsabs=1e-13,
        epsrel=1e-13,
    )
    rhs_val = 6.0 * A_val - 8.0 * math.pi + int_pos
    err_F = abs(dF_ds_num - rhs_val)
    print(
        f"  4C. Integrated F'(s) on off-center sphere: LHS={dF_ds_num:+.10f}, "
        f"RHS={rhs_val:+.10f}, err={err_F:.2e}, grad_deficit={int_grad_only:.6f} > 0"
    )
    assert err_F < 1e-8 and int_grad_only > 0.1
    print("  PASS\n")


# =============================================================================
# Test 5: Theorem 4 (Separating MAX(u) MKNI area inequality and rigidity)
# =============================================================================

def test_separating_max_mkni():
    print("=" * 72)
    print("TEST 5: Separating MAX(u) MKNI bound via virtual-mass monotonicity")
    print("=" * 72)

    Lam = 3.0
    m_max = 1.0 / (3.0 * math.sqrt(3.0))
    grid = np.linspace(0.01, 0.999, 40) * m_max

    r_minus = []
    r_plus = []
    for m in grid:
        r0 = m ** (1.0 / 3.0)
        rb = brentq(lambda r: 1.0 - r ** 2 - 2.0 * m / r, 1e-12, r0, xtol=1e-15)
        rc = brentq(lambda r: 1.0 - r ** 2 - 2.0 * m / r, r0, 1.0, xtol=1e-15)
        r_minus.append(rb)
        r_plus.append(rc)

    # Check strict monotonicity of r_-(m) (increasing) and r_+(m) (decreasing)
    assert all(r_minus[i] < r_minus[i + 1] for i in range(len(grid) - 1))
    assert all(r_plus[i] > r_plus[i + 1] for i in range(len(grid) - 1))

    # Check 4 pi (r_-(m_b)^2 + r_+(m_c)^2 + r_-(m_b) r_+(m_c)) <= 12 pi / Lam for all m_b <= m_c,
    # with equality iff m_b == m_c!
    max_val = 0.0
    min_strict_gap = 1e9
    for i in range(len(grid)):
        for j in range(i, len(grid)):
            rb = r_minus[i]
            rc = r_plus[j]
            val = 4.0 * math.pi * (rb ** 2 + rc ** 2 + rb * rc)
            bound = 12.0 * math.pi / Lam
            if i == j:
                assert abs(val - bound) < 1e-12
            else:
                assert val < bound
                min_strict_gap = min(min_strict_gap, bound - val)
            max_val = max(max_val, val)

    print(
        f"  Verified over {len(grid)*(len(grid)+1)//2} pairs (m_b <= m_c): "
        f"max={max_val:.12f} == 12*pi/Lam={12*math.pi/Lam:.12f}, "
        f"min strict gap (m_b < m_c) = {min_strict_gap:.4e} > 0"
    )
    print("  PASS\n")


if __name__ == "__main__":
    test_pointwise_p_bochner_gb()
    test_6d_lift_and_horizon_recursion()
    test_sds_calibration()
    test_strict_inequality_nonsymmetric()
    test_separating_max_mkni()
    print("=" * 72)
    print("ALL VERIFICATION TESTS PASSED (EXIT 0).")
    print("=" * 72)
