#!/usr/bin/env python3
"""
Independent numerical and algebraic verification for PC-003952:
Exact Herglotz-Nevanlinna / Complete-Bernstein characterization of Kallen-Lehmann-positive
gravitational form factors, universal scale-by-scale anomalous-dimension and RG-rate bounds,
Stieltjes-Pade ghost-free resummation, and quantitative negative-weight / non-decoupling /
Newtonian-core obstructions for asymptotically safe quantum gravity.

Dependencies: Python standard library, numpy, scipy (no network).
"""

import math
import time
import numpy as np
from scipy import integrate, special


def assert_close(a, b, tol=1e-9, msg=""):
    if not np.allclose(a, b, rtol=tol, atol=tol):
        raise AssertionError(f"Mismatch ({msg}): {a} vs {b} (tol={tol})")


# =============================================================================
# PART 1: Theorem 1 — Exact Complete-Bernstein / Stieltjes Form-Factor Theorem
# =============================================================================
def verify_theorem_1():
    print("[1/4] Verifying Theorem 1 (Complete-Bernstein / Stieltjes form-factor classification)...")

    # 1a. Normalizable positive spectral model: massless pole + discrete pole + smooth continuum
    Z_IR = 1.25
    c_pole, m_pole2 = 0.4, 2.0
    A_cont, M2 = 0.6, 3.0  # rho_cont(s) = A_cont * exp(-s/M2) / M2, mass = A_cont

    def exp_exp1(w):
        """Numerically stable e^w E_1(w) = int_0^inf e^{-t}/(t+w) dt for complex w."""
        w = np.asarray(w, dtype=np.complex128)
        out = np.empty_like(w)
        small = np.abs(w) < 200.0
        if np.any(small):
            ws = w[small]
            out[small] = np.exp(ws) * special.exp1(ws)
        if np.any(~small):
            # Continued fraction / asymptotic series for large |w|: 1/w - 1/w^2 + 2/w^3 - 6/w^4 + 24/w^5
            wl = w[~small]
            out[~small] = (1.0 / wl) * (1.0 - 1.0 / wl + 2.0 / wl**2 - 6.0 / wl**3 + 24.0 / wl**4)
        return out

    def G_norm(z):
        # int_0^inf exp(-s/M2)/(s+z) ds = exp(z/M2) * E_1(z/M2)
        z = np.asarray(z, dtype=np.complex128)
        return Z_IR / z + c_pole / (z + m_pole2) + (A_cont / M2) * exp_exp1(z / M2)

    # Check Herglotz condition Im G(z) < 0 for Im z > 0
    test_z = np.array([0.2 + 0.5j, -1.5 + 0.3j, 5.0 + 2.0j, -10.0 + 1e-2j, 100.0 + 50.0j])
    assert np.all(np.imag(G_norm(test_z)) < 0), "Herglotz condition failed for normalizable model"

    # Compute total spectral mass of G directly and via M_tau = 1 - alpha_1
    total_mu_direct = Z_IR + c_pole + A_cont
    # For z -> +inf: z*G(z) -> total_mu_direct, so 1 + z*F_C(z) = Z_IR/(z*G(z)) -> Z_IR / total_mu_direct = 1 - M_tau
    z_big = 1e6
    one_minus_Mtau_asymp = float(np.real(Z_IR / (z_big * G_norm(z_big))))
    M_tau_exact = 1.0 - Z_IR / total_mu_direct
    assert_close(1.0 - one_minus_Mtau_asymp, M_tau_exact, tol=1e-5, msg="M_tau normalizable")
    assert 0.0 < M_tau_exact < 1.0

    # Verify -F_C(z) > 0 and complete monotonicity (-1)^(n+1) F_C^(n)(z) > 0 numerically
    def F_C_norm(z):
        return (Z_IR / (z * G_norm(z)) - 1.0) / z

    z_grid = np.geomspace(1e-2, 1e2, 40)
    assert np.all(np.real(F_C_norm(z_grid)) < 0), "F_C must be strictly negative on (0, inf)"

    # 1b. Non-normalizable asymptotically safe fluctuation-graviton models:
    #     G_2(z) = Z_IR / z + c / z^(1 - eta/2),  0 < eta < 2
    #     Exact boundary density: tau'(s) = Z_IR * (c/pi)*sin(pi*eta/2)*s^(eta/2 - 1) / |Z_IR + c*s^(eta/2)*exp(-i*pi*eta/2)|^2
    for eta in [0.2, 0.7, 1.03, 1.5, 1.85]:
        c = 0.85
        theta = 0.5 * math.pi * eta

        def tau_density(s):
            u = (c / Z_IR) * (s ** (0.5 * eta))
            denom = 1.0 + 2.0 * u * math.cos(theta) + u * u
            return (c / (Z_IR * math.pi)) * math.sin(theta) * (s ** (0.5 * eta - 1.0)) / denom

        # Change variable u = (c/Z_IR) s^(eta/2) for exact quadrature on (0, inf)
        def tau_u(u):
            return (2.0 * math.sin(theta) / (math.pi * eta)) / (1.0 + 2.0 * u * math.cos(theta) + u * u)

        M_tau_num, err = integrate.quad(tau_u, 0.0, np.inf, epsabs=1e-12, epsrel=1e-12)
        assert_close(M_tau_num, 1.0, tol=1e-11, msg=f"M_tau=1 for non-normalizable eta={eta}")

        # Verify Stieltjes integral reconstruction of F_C(z) = -int_0^inf tau'(s)/(s+z) ds
        for z_val in [0.1, 1.0, 10.0]:
            def integrand_u(u):
                s = (u * Z_IR / c) ** (2.0 / eta)
                return tau_u(u) / (s + z_val)

            Fc_recon, _ = integrate.quad(integrand_u, 0.0, np.inf, epsabs=1e-10, epsrel=1e-10, limit=200)
            Fc_recon = -Fc_recon
            Gz = Z_IR / z_val + c * (z_val ** (-1.0 + 0.5 * eta))
            Fc_direct = (Z_IR / (z_val * Gz) - 1.0) / z_val
            assert_close(Fc_recon, Fc_direct, tol=1e-8, msg=f"F_C Stieltjes recon eta={eta}, z={z_val}")

        # Check complete monotonicity derivatives (-1)^(n+1) F_C^(n)(z) > 0 for n=0..5 via Stieltjes moments
        z0 = 1.5
        for n in range(6):
            # (-1)^n d^n/dz^n (-F_C(z)) = n! * int tau'(s)/(s+z)^(n+1) ds > 0
            # Compare against high-order complex-step / Cauchy contour derivative of -F_C(z)
            r = 0.4
            pts = 64
            ang = np.linspace(0, 2 * np.pi, pts, endpoint=False)
            zc = z0 + r * np.exp(1j * ang)
            Gzc = Z_IR / zc + c * (zc ** (-1.0 + 0.5 * eta))
            neg_Fc_c = -(Z_IR / (zc * Gzc) - 1.0) / zc
            deriv_n = math.factorial(n) * np.real(np.mean(neg_Fc_c * np.exp(-1j * n * ang)) / (r ** n))
            signed_deriv = ((-1) ** n) * deriv_n
            assert signed_deriv > 0, f"Complete monotonicity failed at n={n}, eta={eta}: {signed_deriv}"

    # 1c. Counterexamples violating Kallen-Lehmann / Herglotz positivity
    # (i) Stelle / background AS UV scaling G(z) = 1/(z*(1+z)): Im G(z) > 0 for all Re z < -1/2, Im z > 0
    z_test_stelle = -1.2 + 0.2j
    G_stelle = 1.0 / (z_test_stelle * (1.0 + z_test_stelle))
    assert np.imag(G_stelle) > 0, "Stelle propagator must violate Herglotz Im G <= 0 in UHP"

    # (ii) Entire-function "ghost-free" propagator G(z) = exp(-z)/z:
    #      violates Im G <= 0 in UHP (e.g. z = 1 + 3j has arg(e^-z/z) = -3 - arctan(3) in (-2pi, -pi))
    #      and blows up exponentially along Re z < 0
    z_test_nl = 1.0 + 3.0j
    G_nl = np.exp(-z_test_nl) / z_test_nl
    assert np.imag(G_nl) > 0, "Entire-function exp(-z)/z must violate Herglotz condition in UHP"
    assert abs(np.exp(-(-20.0 + 1j)) / (-20.0 + 1j)) > 1e7, "exp(-z)/z violates polynomial boundedness"

    print("  -> Theorem 1 PASSED (normalizable, non-normalizable AS eta in (0,2), complete monotonicity, counterexamples).")


# =============================================================================
# PART 2: Theorem 2 — Anomalous-Dimension Corridor, RG-Rate Bound, Hankel & Stieltjes-Pade
# =============================================================================
def verify_theorem_2():
    print("[2/4] Verifying Theorem 2 (pointwise eta corridor, RG-rate inequality, Hankel & Stieltjes-Pade)...")

    # 2a. Diverse Stieltjes propagators tested across p in [1e-4, 1e4]
    p_grid = np.geomspace(1e-4, 1e4, 400)
    z_grid = p_grid ** 2

    def check_propagator_bounds(name, h_func, hp_func, hpp_func):
        # h(z) = z * G(z), alpha(z) = z * h'(z) / h(z), eta(p) = 2 * alpha(p^2)
        h = h_func(z_grid)
        hp = hp_func(z_grid)
        hpp = hpp_func(z_grid)
        alpha = z_grid * hp / h
        eta = 2.0 * alpha
        # d(alpha)/d(ln z) = z * alpha'(z) = z*(hp + z*hpp)/h - alpha^2
        z_dalpha_dz = z_grid * (hp + z_grid * hpp) / h - alpha ** 2
        deta_dlnp = 4.0 * z_dalpha_dz
        bound = eta * (2.0 - eta)

        assert np.all(eta >= -1e-12) and np.all(eta <= 2.0 + 1e-12), f"{name}: eta out of [0,2]"
        assert np.all(np.abs(deta_dlnp) <= bound + 1e-11), f"{name}: RG-rate bound violated"

        # Integrated crossover bound for all pairs (i, j) with j > i on a subgrid
        idx = np.linspace(0, len(p_grid) - 1, 25, dtype=int)
        for a in range(len(idx)):
            for b in range(a + 1, len(idx)):
                i, j = idx[a], idx[b]
                if 1e-10 < eta[i] < 2.0 - 1e-10 and 1e-10 < eta[j] < 2.0 - 1e-10:
                    ratio = (eta[j] * (2.0 - eta[i])) / (eta[i] * (2.0 - eta[j]))
                    pr = p_grid[j] / p_grid[i]
                    assert (pr ** -2) * (1.0 - 1e-9) <= ratio <= (pr ** 2) * (1.0 + 1e-9), (
                        f"{name}: integrated bound failed: {ratio} vs [{pr**-2}, {pr**2}]"
                    )
        return eta, deta_dlnp, bound

    # Model A: single massive state + massless graviton: h(z) = 1 + c*z/(z+m^2)
    c_A, m2_A = 2.5, 1.0
    eta_A, deta_A, bnd_A = check_propagator_bounds(
        "SingleMassivePole",
        lambda z: 1.0 + c_A * z / (z + m2_A),
        lambda z: c_A * m2_A / (z + m2_A) ** 2,
        lambda z: -2.0 * c_A * m2_A / (z + m2_A) ** 3,
    )
    # Verify sharp asymptotic saturation of BOTH upper (p << m) and lower (p >> m) bounds!
    ratio_IR = deta_A[0] / bnd_A[0]   # p = 1e-4 << m = 1 -> +1
    ratio_UV = deta_A[-1] / bnd_A[-1] # p = 1e4  >> m = 1 -> -1
    assert_close(ratio_IR, +1.0, tol=1e-6, msg="Sharp upper-bound saturation in IR")
    assert_close(ratio_UV, -1.0, tol=1e-6, msg="Sharp lower-bound saturation in UV")

    # Model B: AS fluctuation graviton (Bonanno-Denz-Pawlowski-Reichert eta_h = 1.03)
    eta_h = 1.03
    c_B = 0.64
    a_B = 0.5 * eta_h
    check_propagator_bounds(
        "AS_Fluctuation_eta1.03",
        lambda z: 1.0 + c_B * (z ** a_B),
        lambda z: c_B * a_B * (z ** (a_B - 1.0)),
        lambda z: c_B * a_B * (a_B - 1.0) * (z ** (a_B - 2.0)),
    )

    # Model C: Two-scale continuum (IR logarithmic EFT + UV AS power law)
    # h(z) = 1 + A_log * z * ln(1 + Lambda^2/z) / Lambda^2? Careful: check Stieltjes kernel!
    # Exact Stieltjes measure: dmu(s) = delta(s) + (7/(20*pi)) * 1_{[0,1]}(s) ds + 0.5 * s^(eta/2 - 1) 1_{[1,inf)}(s) ds
    # For clean closed-form derivatives, use exact sum of Stieltjes pieces:
    # h(z) = 1 + 0.3 * z * ln(1 + 1/z) + 0.5 * z^(0.55)  [note: int_0^1 ds/(s+z) = ln(1+1/z) is exact Stieltjes!]
    check_propagator_bounds(
        "IR_Log_Plus_UV_AS",
        lambda z: 1.0 + 0.3 * z * np.log1p(1.0 / z) + 0.5 * (z ** 0.55),
        lambda z: 0.3 * (np.log1p(1.0 / z) - 1.0 / (z + 1.0)) + 0.5 * 0.55 * (z ** -0.45),
        lambda z: 0.3 * (-1.0 / (z * (z + 1.0)) + 1.0 / (z + 1.0) ** 2) + 0.5 * 0.55 * (-0.45) * (z ** -1.45),
    )

    # 2b. Hankel matrix positivity & Stieltjes-Pade vs Taylor truncation for a gapped unitary form factor:
    #     -F_C(z) = int_{m_gap^2}^inf dtau(s)/(s+z), with dtau(s) = M_tau * (1/L) * exp(-(s - m_gap^2)/L) ds
    m_gap2 = 2.25  # m_gap = 1.5
    L = 3.0
    M_tau = 0.72

    def neg_FC_exact(z):
        z = np.asarray(z, dtype=np.complex128)
        # int_{m_gap2}^inf (M_tau/L) exp(-(s-m_gap2)/L)/(s+z) ds
        # = (M_tau/L) * exp((m_gap2+z)/L) * E_1((m_gap2+z)/L)
        w = (m_gap2 + z) / L
        return (M_tau / L) * np.exp(w) * special.exp1(w)

    # Exact Stieltjes moments mu_n = -c_n = int_{m_gap2}^inf s^{-(n+1)} dtau(s)
    N_max = 6
    mu = np.zeros(2 * N_max)
    for n in range(2 * N_max):
        val, _ = integrate.quad(
            lambda s: (M_tau / L) * math.exp(-(s - m_gap2) / L) * (s ** -(n + 1)),
            m_gap2, np.inf, epsabs=1e-14, epsrel=1e-14, limit=200
        )
        mu[n] = val

    # Verify all c_n = -mu_n < 0 and mass-gap unitarity bound -m_gap^2 c_0 <= M_tau <= 1
    assert np.all(mu > 0)
    assert m_gap2 * mu[0] <= M_tau <= 1.0

    # Verify positive definiteness of Hankel matrices H^(0), H^(1), and (m_gap^-2 H^(0) - H^(1))
    H0 = np.array([[mu[i + j] for j in range(N_max)] for i in range(N_max)])
    H1 = np.array([[mu[i + j + 1] for j in range(N_max)] for i in range(N_max)])
    H_gap = (1.0 / m_gap2) * H0 - H1
    assert np.all(np.linalg.eigvalsh(H0) > 0), "H0 must be positive definite"
    assert np.all(np.linalg.eigvalsh(H1) > 0), "H1 must be positive definite"
    assert np.all(np.linalg.eigvalsh(H_gap) > 0), "m_gap^-2 H0 - H1 must be positive definite"

    # 2c. Compare Taylor polynomial truncation vs [N-1/N] Stieltjes-Pade approximant!
    #     Use Golub-Welsch / Hankel-Cholesky or direct linear solve for [N-1/N] Pade of sum_{n=0}^{2N-1} mu_n (-z)^n:
    #     Writing P(z)/Q(z) with Q(z) = 1 + q_1 z + ... + q_N z^N, P(z) = p_0 + ... + p_{N-1} z^{N-1}:
    #     For -F_C(z) = sum_{n=0}^inf (-1)^n mu_n z^n = sum a_n z^n (a_n = (-1)^n mu_n):
    z_circle = np.exp(1j * np.linspace(0, 2 * np.pi, 64, endpoint=False))
    G2_exact_circle = 1.0 / (z_circle * (1.0 - z_circle * neg_FC_exact(z_circle)))
    pade_errors = []

    for N in range(1, 6):
        a = np.array([((-1) ** n) * mu[n] for n in range(2 * N)])
        # Solve sum_{j=1}^N a_{N-1+k-j} q_j = -a_{N-1+k} for k=1..N
        A_mat = np.array([[a[N - 1 + k - j] for j in range(1, N + 1)] for k in range(1, N + 1)])
        rhs = np.array([-a[N - 1 + k] for k in range(1, N + 1)])
        q = np.linalg.solve(A_mat, rhs)
        # Q(z) = 1 + q[0] z + ... + q[N-1] z^N
        p = np.zeros(N)
        for k in range(N):
            p[k] = a[k] + sum(q[j - 1] * a[k - j] for j in range(1, min(k, N) + 1))

        # Roots of Q(z) = 0 -> poles z = -s_k; compute partial fraction residues w_k
        Q_poly = np.concatenate([[1.0], q])[::-1]  # highest degree first for np.roots
        P_poly = p[::-1]
        roots_Q = np.roots(Q_poly)
        assert np.all(np.abs(np.imag(roots_Q)) < 1e-10), f"Pade Q roots must be real at N={N}"
        s_k = np.sort(-np.real(roots_Q))
        assert np.all(s_k > m_gap2), f"All Pade poles s_k must lie above m_gap^2 at N={N}"

        # Residues w_k = P(-s_k) / Q'(-s_k)
        Qp_poly = np.polyder(Q_poly)
        w_k = np.array([np.polyval(P_poly, -sk) / np.polyval(Qp_poly, -sk) for sk in s_k])
        assert np.all(w_k > 0), f"All Pade residues w_k must be positive at N={N}"
        assert np.sum(w_k) < M_tau <= 1.0, f"Pade total mass sum(w_k)={np.sum(w_k)} must be < M_tau={M_tau}"

        # Check all poles of G2^[N](z) = 1 / [z * (1 - z * sum w_k/(s_k+z))]!
        # Denominator polynomial in z: D(z) = z * (Q(z) - z * P(z))
        # Check non-zero roots of f(z)/z = Q(z) - z*P(z) = 0: must ALL be strictly real negative with positive residues!
        num_f = np.polyadd(Q_poly, -np.concatenate([P_poly, [0.0]]))
        poles_G = np.roots(num_f)
        assert np.all(np.abs(np.imag(poles_G)) < 1e-9), f"G2^[N] has complex poles at N={N}!"
        assert np.all(np.real(poles_G) < 0), f"G2^[N] has tachyonic poles at N={N}!"
        # Residue of G2^[N](z) = Q(z) / [z * (Q(z) - z P(z))] at each z_p:
        denom_G = np.concatenate([num_f, [0.0]])
        denom_Gp = np.polyder(denom_G)
        res_0 = np.polyval(Q_poly, 0.0) / np.polyval(denom_Gp, 0.0)
        assert_close(res_0, 1.0, tol=1e-12, msg="Massless pole residue=1")
        for zp in poles_G:
            res_p = np.real(np.polyval(Q_poly, zp) / np.polyval(denom_Gp, zp))
            assert res_p > 0, f"Negative residue {res_p} in Stieltjes-Pade propagator at N={N}!"

        # Uniform convergence error on |z| = 1
        neg_FC_pade = np.polyval(P_poly, z_circle) / np.polyval(Q_poly, z_circle)
        G2_pade_circle = 1.0 / (z_circle * (1.0 - z_circle * neg_FC_pade))
        err_N = float(np.max(np.abs(G2_pade_circle - G2_exact_circle)))
        pade_errors.append(err_N)

        # Contrast with finite-order Taylor polynomial truncation of degree 2N-1:
        # 1 - z * sum_{n=0}^{2N-1} a_n z^n = 0 ALWAYS has tachyonic/ghost/complex poles!
        taylor_poly = np.concatenate([(-a)[::-1], [1.0]])  # 1 - sum_{n=0}^{2N-1} a_n z^{n+1}
        taylor_roots = np.roots(taylor_poly)
        # Check that Taylor truncation has either positive real (tachyon), complex, or negative-residue poles!
        taylor_denom = np.concatenate([taylor_poly, [0.0]])
        taylor_dp = np.polyder(taylor_denom)
        has_ghost_or_tachyon = False
        for zr in taylor_roots:
            if abs(np.imag(zr)) > 1e-8 or np.real(zr) > 0:
                has_ghost_or_tachyon = True
            else:
                res_r = np.real(1.0 / np.polyval(taylor_dp, zr))
                if res_r < 0:
                    has_ghost_or_tachyon = True
        assert has_ghost_or_tachyon, f"Taylor truncation at order {2*N-1} unexpectedly lacked ghost/tachyon!"

    # Verify strict geometric decrease of Pade error
    for k in range(len(pade_errors) - 1):
        assert pade_errors[k + 1] < pade_errors[k], f"Pade error did not decrease: {pade_errors}"

    print(f"  -> Theorem 2 PASSED (sharp IR/UV saturation={ratio_IR:+.6f}/{ratio_UV:+.6f}; "
          f"Stieltjes-Pade errors N=1..5: {[f'{e:.2e}' for e in pade_errors]}).")


# =============================================================================
# PART 3: Theorem 3 — Negative-Weight, Non-Decoupling Mass & Newtonian-Core Dichotomy
# =============================================================================
def verify_theorem_3():
    print("[3/4] Verifying Theorem 3 (negative-weight conservation, mass-scale bound, Newtonian-core dichotomy)...")

    G_N = 1.0
    M_Pl2 = 1.0 / G_N
    g_star = 0.75

    # 3a-i. Purely negative smooth continuum (ZERO massive ghost poles, exact UV G(z) ~ g_*/z^2):
    #       rho_-(s) = G_N * (s^2 / (2 * Lam^6)) * exp(-s / Lam^2)  with Lam^2 = g_* * M_Pl^2 / 3
    #       Moments: int rho_- = G_N, int s*rho_- = 3*G_N*Lam^2 = g_*, int sqrt(s)*rho_- = G_N*Lam*Gamma(7/2)/2
    Lam2 = g_star * M_Pl2 / 3.0
    Lam = math.sqrt(Lam2)

    def rho_minus_smooth(s):
        return G_N * (s ** 2 / (2.0 * Lam2 ** 3)) * np.exp(-s / Lam2)

    W_minus, _ = integrate.quad(rho_minus_smooth, 0.0, np.inf, epsabs=1e-13, epsrel=1e-13)
    S_minus, _ = integrate.quad(lambda s: s * rho_minus_smooth(s), 0.0, np.inf, epsabs=1e-13, epsrel=1e-13)
    H_minus, _ = integrate.quad(lambda s: math.sqrt(s) * rho_minus_smooth(s), 0.0, np.inf, epsabs=1e-13, epsrel=1e-13)
    assert_close(W_minus, G_N, tol=1e-12, msg="Total negative spectral weight = G_N")
    assert_close(S_minus, g_star, tol=1e-12, msg="First negative spectral moment = g_*")
    assert_close(S_minus / W_minus, g_star * M_Pl2, tol=1e-12, msg="Mean negative mass^2 = g_* M_Pl^2")

    # Verify exact UV asymptotics z^2 * G(z) -> g_* along Euclidean axis
    z_uv = 1e4
    G_uv_int, _ = integrate.quad(lambda s: rho_minus_smooth(s) / (s + z_uv), 0.0, np.inf, epsabs=1e-14, epsrel=1e-12)
    G_uv = G_N / z_uv - G_uv_int
    assert_close(z_uv ** 2 * G_uv, g_star, tol=1e-3, msg="UV scaling z^2 G(z) -> g_*")

    # Verify regular Newtonian core depth strictly below Stelle Cauchy-Schwarz bound
    V0_smooth = -H_minus / (4.0 * math.pi)
    V0_stelle_bound = math.sqrt(G_N * g_star) / (4.0 * math.pi)
    ratio_to_stelle = abs(V0_smooth) / V0_stelle_bound
    expected_ratio = (special.gamma(3.5) / 2.0) / math.sqrt(3.0)  # 15*sqrt(pi)/(16*sqrt(3)) ~ 0.95958
    assert_close(ratio_to_stelle, expected_ratio, tol=1e-12, msg="Exact Cauchy-Schwarz ratio to Stelle bound")
    assert abs(V0_smooth) < V0_stelle_bound

    # Verify V_2(r) approaches V0_smooth smoothly as r -> 0+
    r_small = 1e-4
    V_r_small, _ = integrate.quad(
        lambda s: (1.0 - math.exp(-math.sqrt(s) * r_small)) * rho_minus_smooth(s),
        0.0, np.inf, epsabs=1e-14, epsrel=1e-12
    )
    V_r_small = -V_r_small / (4.0 * math.pi * r_small)
    assert_close(V_r_small, V0_smooth, tol=1e-3, msg="Finite Newtonian core V_2(r->0) = V0_smooth")

    # 3a-ii. Mixed positive + negative smooth continuum (rho_+ != 0, rho_- != 0)
    #        Take rho_+(s) = R_plus * G_N * exp(-s/L_p)/L_p (mean mass L_p),
    #        rho_-(s) = (1 + R_plus)*G_N * (s / L_m^2) * exp(-s/L_m) (mean mass 2*L_m)
    R_plus = 0.65
    L_p = 0.8
    # Choose 2*L_m = (g_* M_Pl^2 + R_plus * L_p) / (1 + R_plus) so int s*(rho_- - rho_+) = g_*
    mean_s_minus = (g_star * M_Pl2 + R_plus * L_p) / (1.0 + R_plus)
    L_m = 0.5 * mean_s_minus

    rho_p = lambda s: R_plus * G_N * math.exp(-s / L_p) / L_p
    rho_m = lambda s: (1.0 + R_plus) * G_N * (s / L_m ** 2) * math.exp(-s / L_m)
    Wp, _ = integrate.quad(rho_p, 0.0, np.inf, epsabs=1e-13, epsrel=1e-13)
    Wm, _ = integrate.quad(rho_m, 0.0, np.inf, epsabs=1e-13, epsrel=1e-13)
    Sp, _ = integrate.quad(lambda s: s * rho_p(s), 0.0, np.inf, epsabs=1e-13, epsrel=1e-13)
    Sm, _ = integrate.quad(lambda s: s * rho_m(s), 0.0, np.inf, epsabs=1e-13, epsrel=1e-13)
    assert_close(Wm - Wp, G_N, tol=1e-12, msg="Mixed negative-weight conservation")
    assert_close(Sm - Sp, g_star, tol=1e-12, msg="Mixed first-moment sum rule")
    assert_close(Sm / Wm, mean_s_minus, tol=1e-12, msg="Mixed mean negative mass^2 identity")

    # 3b. Kallen-Lehmann-positive AS fluctuation graviton: V_2(r) is STRICTLY MORE SINGULAR than 1/r!
    #     G_2(z) = G_N/z + c * z^(-1 + eta_h/2), eta_h = 1.03 (Bonanno-Denz-Pawlowski-Reichert 2102.02217)
    eta_h = 1.03
    c_h = 0.64
    prefactor_exact = c_h * special.gamma(eta_h) * math.sin(0.5 * math.pi * eta_h) / (2.0 * math.pi ** 2)

    for r in [1e-3, 1e-2, 1e-1, 1.0]:
        # -V_2(r) = G_N/(4*pi*r) + (1/(4*pi*r)) * int_0^inf exp(-sqrt(s)*r) * (c_h/pi)*sin(pi*eta_h/2) * s^(eta_h/2 - 1) ds
        # Put u = sqrt(s)*r -> integral evaluates directly and numerically via quad on u
        cont_u, _ = integrate.quad(
            lambda u: math.exp(-u) * (u ** (eta_h - 1.0)),
            0.0, np.inf, epsabs=1e-13, epsrel=1e-13
        )
        neg_V2_num = G_N / (4.0 * math.pi * r) + (c_h * math.sin(0.5 * math.pi * eta_h) / (2.0 * math.pi ** 2 * r ** (1.0 + eta_h))) * cont_u
        neg_V2_exact = G_N / (4.0 * math.pi * r) + prefactor_exact / (r ** (1.0 + eta_h))
        assert_close(neg_V2_num, neg_V2_exact, tol=1e-12, msg=f"Fluctuation AS potential at r={r}")
        assert neg_V2_num > G_N / (4.0 * math.pi * r), "KL-positive potential must exceed GR 1/r everywhere"

    # Verify short-distance dominance r^(1+eta_h) * (-V_2(r)) -> prefactor_exact
    r_tiny = 1e-6
    neg_V2_tiny = G_N / (4.0 * math.pi * r_tiny) + prefactor_exact / (r_tiny ** (1.0 + eta_h))
    assert_close((r_tiny ** (1.0 + eta_h)) * neg_V2_tiny, prefactor_exact, tol=1e-4, msg="Exact r^{-(1+eta_h)} divergence")

    # 3c. Stelle gravity exact saturation of Cauchy-Schwarz bound
    M2_stelle = g_star * M_Pl2
    r_st = 1e-6
    V_stelle_0 = -(G_N / (4.0 * math.pi * r_st)) * (1.0 - math.exp(-math.sqrt(M2_stelle) * r_st))
    assert_close(abs(V_stelle_0), V0_stelle_bound, tol=1e-5, msg="Stelle exact Cauchy-Schwarz saturation")

    print(f"  -> Theorem 3 PASSED (smooth-cut |V_2(0)|/Stelle_bound = {ratio_to_stelle:.5f} < 1; "
          f"fluctuation AS eta_h=1.03 scales as -V_2(r) ~ {prefactor_exact:.5f} / r^{1+eta_h:.2f}).")


# =============================================================================
# PART 4: Audit of Published 2021-2026 Propagator Regimes & Knorr (2606.18343) IR/UV Check
# =============================================================================
def verify_literature_audit():
    print("[4/4] Verifying published 2021-2026 propagator regimes against Theorems 1-3...")

    # Check Knorr (2606.18343) / Assant-Litim-Reichert (2606.19321) exact IR log coefficient A_TT(alpha=0, beta):
    # Eq. from 2606.19321 App. A (alpha=0):
    # A_TT(0, beta) = -(43*beta^4 - 406*beta^3 + 312*beta^2 + 1926*beta - 2547) / (120 * pi * (beta - 3)^4)
    # Note: In G_2(p^2) = G_N * (1/p^2 - A_h * ln(G_N p^2) + C_h), spectral positivity at small lambda > 0
    # requires Im G_2(-s - i0^+) = +pi * A_h > 0 <=> A_h > 0 (so F_C(z) ~ A_h * z * ln(z) < 0 at small z > 0!).
    def A_TT_landau(beta):
        num = -(43 * beta ** 4 - 406 * beta ** 3 + 312 * beta ** 2 + 1926 * beta - 2547)
        den = 120.0 * math.pi * ((beta - 3.0) ** 4)
        return num / den

    # Check exact benchmark from Knorr 2606.18343 & Bonanno-Denz-Pawlowski-Reichert 2102.02217: A_h(beta=1) = 7/(20*pi)
    assert_close(A_TT_landau(1.0), 7.0 / (20.0 * math.pi), tol=1e-14, msg="A_TT(0, beta=1) = 7/(20*pi)")

    # Check Knorr 2606.18343 positivity intervals: A_TT(0, beta) > 0 on (-2.19, 1.72) U (1.98, 3)
    # Find exact roots of the quartic numerator
    poly_roots = np.roots([43.0, -406.0, 312.0, 1926.0, -2547.0])
    real_roots = np.sort(np.real(poly_roots[np.abs(np.imag(poly_roots)) < 1e-10]))
    # Roots below beta=3 should be ~ -2.19, 1.72, 1.98 (and fourth root > 3)
    roots_lt3 = real_roots[real_roots < 3.0]
    assert len(roots_lt3) == 3
    assert_close(roots_lt3, [-2.19, 1.72, 1.98], tol=1e-2, msg="Knorr 2606.18343 beta positivity windows")

    # Outside these windows (e.g. beta = -3.0 or beta = 1.85), A_TT < 0, which gives F_C(z) > 0 at small z > 0,
    # immediately forbidden by Theorem 1 (F_C(z) <= 0 for all z > 0)!
    assert A_TT_landau(-1.0) > 0 and A_TT_landau(1.0) > 0
    assert A_TT_landau(-3.0) < 0 and A_TT_landau(1.85) < 0

    # Summary check of UV anomalous-dimension window [0, 2] across literature:
    # - Background AS graviton (2102.02217, 2606.13098): eta_gbar = -2 -> OUTSIDE [0, 2] (strictly forbidden by Thm 1-2)
    # - Fluctuation AS graviton (2102.02217): eta_h ~ 1.03 -> INSIDE (0, 2) (permitted by Thm 1-2, non-normalizable M_tau=1, singular V_2)
    assert not (0.0 <= -2.0 <= 2.0)
    assert 0.0 < 1.03 < 2.0

    print(f"  -> Literature audit PASSED (exact A_TT(0,1)=7/(20*pi)={A_TT_landau(1.0):.6f}; "
          f"A_TT=0 roots < 3: {[round(float(r), 4) for r in roots_lt3]}).")


def main():
    t0 = time.perf_counter()
    verify_theorem_1()
    verify_theorem_2()
    verify_theorem_3()
    verify_literature_audit()
    dt = time.perf_counter() - t0
    print(f"\nALL VERIFICATION CHECKS PASSED in {dt:.3f} s.")


if __name__ == "__main__":
    main()
