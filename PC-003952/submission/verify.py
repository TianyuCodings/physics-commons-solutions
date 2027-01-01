#!/usr/bin/env python3
"""
Independent numerical and algebraic verification for PC-003952 (Revision 1):
- Theorem 1: Form-factor translation of the classical Stieltjes / Complete-Bernstein
  criterion (cf. Umemoto Zenodo 24971735 Lemma 1; Anonymous Zenodo 24767903 Prop. 1),
  including the exact UV-vanishing condition int s dtau(s) = inf when M_tau = 1,
  plus explicit verification of both reviewer edge-case models (dtau = delta(s-1)
  and F_C = -0.5/(1+z)) and the borderline eta_UV = 2 (b_0 = 0) regime.
- Theorem 2: Universal pointwise corridor 0 <= eta_eff(p) <= 2, exact nonlinear
  RG-rate inequality |d eta_eff / d ln p| <= eta_eff(2 - eta_eff), sharp integrated
  crossover bound, gapped Hankel criteria, zero-timelike-root Taylor truncation
  obstruction, and ghost-free [N-1/N] Stieltjes-Pade resummation via the exact
  algebraic product remainder identity.
- Theorem 3: Oehme-Zimmermann negative-weight conservation, exact first-moment
  non-decoupling mass identity for eta_gbar* = -2, sharp Cauchy-Schwarz Newtonian-core
  depth bound (uniquely saturated by Stelle gravity), and Tauberian super-1/r
  short-distance divergence (verified for both smooth and purely discrete measures).
- Literature audit: Knorr (2606.18343), Assant-Litim-Reichert (2606.19321), and
  Umemoto (Zenodo 24971735, Sec. 6) gauge-parameter windows and UV exponent.

Dependencies: Python 3 standard library, numpy, scipy (no network).
"""

import math
import os
import time

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")

import numpy as np
from scipy import integrate, special


def assert_close(a, b, tol=1e-9, msg=""):
    if not np.allclose(a, b, rtol=tol, atol=tol):
        raise AssertionError(f"Mismatch ({msg}): {a} vs {b} (tol={tol})")


# =============================================================================
# PART 1: Theorem 1 — Stieltjes / Complete-Bernstein Form-Factor Theorem
#         & Explicit Verification of Edge Cases (Requests 1 & 2)
# =============================================================================
def verify_theorem_1():
    print("[1/4] Verifying Theorem 1 (Stieltjes form-factor theorem, M_tau=1 condition, edge cases)...")

    def exp_exp1(w):
        """Numerically stable e^w E_1(w) = int_0^inf e^{-t}/(t+w) dt for complex w."""
        w = np.asarray(w, dtype=np.complex128)
        out = np.empty_like(w)
        small = np.abs(w) < 200.0
        if np.any(small):
            ws = w[small]
            out[small] = np.exp(ws) * special.exp1(ws)
        if np.any(~small):
            wl = w[~small]
            out[~small] = (1.0 / wl) * (
                1.0 - 1.0 / wl + 2.0 / wl**2 - 6.0 / wl**3 + 24.0 / wl**4
            )
        return out

    # 1a. Normalizable positive spectral model: massless pole + discrete pole + smooth continuum
    Z_IR = 1.25
    c_pole, m_pole2 = 0.4, 2.0
    A_cont, M2 = 0.6, 3.0

    def G_norm(z):
        z = np.asarray(z, dtype=np.complex128)
        return Z_IR / z + c_pole / (z + m_pole2) + (A_cont / M2) * exp_exp1(z / M2)

    test_z = np.array([0.2 + 0.5j, -1.5 + 0.3j, 5.0 + 2.0j, -10.0 + 1e-2j, 100.0 + 50.0j])
    assert np.all(np.imag(G_norm(test_z)) < 0), "Herglotz condition failed for normalizable model"

    total_mu_direct = Z_IR + c_pole + A_cont
    z_big = 1e6
    one_minus_Mtau_asymp = float(np.real(Z_IR / (z_big * G_norm(z_big))))
    M_tau_exact = 1.0 - Z_IR / total_mu_direct
    assert_close(1.0 - one_minus_Mtau_asymp, M_tau_exact, tol=1e-5, msg="M_tau normalizable")
    assert 0.0 < M_tau_exact < 1.0

    def F_C_norm(z):
        return (Z_IR / (z * G_norm(z)) - 1.0) / z

    z_grid = np.geomspace(1e-2, 1e2, 40)
    assert np.all(np.real(F_C_norm(z_grid)) < 0), "F_C must be strictly negative on (0, inf)"

    # 1b. Non-normalizable AS fluctuation-graviton models (M_tau = 1 AND int s dtau = inf):
    #     G_2(z) = Z_IR / z + c / z^(1 - eta/2),  0 < eta < 2
    for eta in [0.2, 0.7, 1.03, 1.5, 1.85]:
        c = 0.85
        theta = 0.5 * math.pi * eta

        def tau_u(u):
            # u = (c/Z_IR) s^(eta/2)
            return (2.0 * math.sin(theta) / (math.pi * eta)) / (
                1.0 + 2.0 * u * math.cos(theta) + u * u
            )

        M_tau_num, _ = integrate.quad(tau_u, 0.0, np.inf, epsabs=1e-12, epsrel=1e-12)
        assert_close(M_tau_num, 1.0, tol=1e-11, msg=f"M_tau=1 for non-normalizable eta={eta}")

        # Verify first moment int_0^S s dtau(s) diverges as S -> inf (scales as S^(1-eta/2))
        first_moments = []
        for S_cut in [1e2, 1e4, 1e6]:
            u_cut = (c / Z_IR) * (S_cut ** (0.5 * eta))
            m1, _ = integrate.quad(
                lambda u: ((u * Z_IR / c) ** (2.0 / eta)) * tau_u(u),
                0.0, u_cut, epsabs=1e-8, epsrel=1e-8, limit=200
            )
            first_moments.append(m1)
        assert first_moments[0] < first_moments[1] < first_moments[2], (
            f"First moment of dtau did not grow monotonically for eta={eta}"
        )
        # Asymptotic ratio for S -> 100*S should approach 100^(1 - eta/2)
        expected_growth = 100.0 ** (1.0 - 0.5 * eta)
        assert first_moments[2] / first_moments[1] > 0.5 * expected_growth, (
            f"First moment growth too slow for eta={eta}"
        )

        # Verify Stieltjes integral reconstruction of F_C(z) = -int_0^inf tau'(s)/(s+z) ds
        for z_val in [0.1, 1.0, 10.0]:
            def integrand_u(u):
                s = (u * Z_IR / c) ** (2.0 / eta)
                return tau_u(u) / (s + z_val)

            Fc_recon, _ = integrate.quad(
                integrand_u, 0.0, np.inf, epsabs=1e-10, epsrel=1e-10, limit=200
            )
            Fc_recon = -Fc_recon
            Gz = Z_IR / z_val + c * (z_val ** (-1.0 + 0.5 * eta))
            Fc_direct = (Z_IR / (z_val * Gz) - 1.0) / z_val
            assert_close(Fc_recon, Fc_direct, tol=1e-8, msg=f"F_C Stieltjes recon eta={eta}, z={z_val}")

        # Complete monotonicity (-1)^(n+1) F_C^(n)(z) > 0 for n=0..5 via Cauchy contour integral
        z0 = 1.5
        for n in range(6):
            r = 0.4
            pts = 64
            ang = np.linspace(0, 2 * np.pi, pts, endpoint=False)
            zc = z0 + r * np.exp(1j * ang)
            Gzc = Z_IR / zc + c * (zc ** (-1.0 + 0.5 * eta))
            neg_Fc_c = -(Z_IR / (zc * Gzc) - 1.0) / zc
            deriv_n = math.factorial(n) * np.real(np.mean(neg_Fc_c * np.exp(-1j * n * ang)) / (r ** n))
            signed_deriv = ((-1) ** n) * deriv_n
            assert signed_deriv > 0, f"Complete monotonicity failed at n={n}, eta={eta}: {signed_deriv}"

    # 1c. REVIEWER REQUEST 1 EDGE CASE: M_tau = 1 with FINITE int s dtau(s) < inf!
    #     (i) Single atom dtau = delta(s - 1): F_C(z) = -1/(1+z), G_2(z) = Z_IR*(1+z)/z = Z_IR/z + Z_IR
    Z_ex1 = 1.7
    F_C_ex1 = lambda z: -1.0 / (1.0 + z)
    G2_ex1 = lambda z: Z_ex1 / (z * (1.0 + z * F_C_ex1(z)))
    G2_ex1_closed = lambda z: Z_ex1 / z + Z_ex1  # b_0 = Z_ex1 / int s dtau = Z_ex1 / 1
    assert_close(G2_ex1(test_z), G2_ex1_closed(test_z), tol=1e-14, msg="Request 1 exact G2 identity")
    # Satisfies (A1)-(A3) and Herglotz Im G2 < 0 in UHP, and -F_C is completely monotonic
    assert np.all(np.imag(G2_ex1(test_z)) < 0), "Request 1 example is Herglotz (with b_0 > 0)"
    assert_close(float(np.real(1e-8 * G2_ex1(1e-8))), Z_ex1, tol=1e-7, msg="Request 1 IR residue")
    # Violates (A4): G2(z) -> b_0 = Z_IR != 0 as z -> +inf
    assert_close(float(np.real(G2_ex1(1e6))), Z_ex1, tol=1e-5, msg="Request 1 UV contact term b_0 = Z_IR")
    assert_close(float(np.real(G2_ex1_closed(1e9))), Z_ex1, tol=1e-8, msg="Request 1 exact limit b_0 = Z_IR")

    #     (ii) Two-atom contact-term check: dtau = 0.5*delta(s-1) + 0.5*delta(s-3)
    #          M_tau = 1, I_1 = int s dtau = 2, I_2 = int s^2 dtau = 5
    #          Exact prediction: b_0 = Z/I_1 = Z/2, total mu = Z*I_2/I_1^2 = 5Z/4 (pole Z at 0, pole Z/4 at s=3/2)
    F_C_two = lambda z: -0.5 / (1.0 + z) - 0.5 / (3.0 + z)
    G2_two = lambda z: Z_ex1 / (z * (1.0 + z * F_C_two(z)))
    G2_two_exact = lambda z: Z_ex1 / z + 0.5 * Z_ex1 + (0.25 * Z_ex1) / (z + 1.5)
    assert_close(G2_two(test_z), G2_two_exact(test_z), tol=1e-13, msg="Two-atom b_0 = Z/I_1 identity")
    assert_close(float(np.real(G2_two(1e6))), 0.5 * Z_ex1, tol=1e-5, msg="Two-atom contact limit b_0")

    # 1d. REVIEWER REQUEST 2 EDGE CASE: F_C(z) = -0.5/(1+z) (dtau = 0.5*delta(s-1), M_tau = 0.5 < 1)
    #     Gives G_2(z) = Z_IR * [1/z + 1/(z+2)]: positive, normalizable, eta_UV = 0, O(1/r) potential!
    Z_ex2 = 1.3
    F_C_ex2 = lambda z: -0.5 / (1.0 + z)
    G2_ex2 = lambda z: Z_ex2 / (z * (1.0 + z * F_C_ex2(z)))
    G2_ex2_closed = lambda z: Z_ex2 * (1.0 / z + 1.0 / (z + 2.0))
    assert_close(G2_ex2(test_z), G2_ex2_closed(test_z), tol=1e-14, msg="Request 2 exact G2 identity")
    assert np.all(np.imag(G2_ex2(test_z)) < 0), "Request 2 example satisfies Herglotz Im G2 < 0"
    assert abs(G2_ex2(1e9)) < 1e-8, "Request 2 satisfies (A4) G2 -> 0"
    # Normalizable spectral measure: total mass = Z/(1-0.5) = 2*Z
    assert_close(float(np.real(1e9 * G2_ex2(1e9))), 2.0 * Z_ex2, tol=1e-7, msg="Request 2 total mass = 2Z")
    # Static potential: -V_2(r) = (Z_ex2/(4*pi*r)) * (1 + exp(-sqrt(2)*r)) -> 2*Z_ex2/(4*pi*r), O(1/r)!
    r_tiny = 1e-6
    neg_V2_ex2 = (Z_ex2 / (4.0 * math.pi * r_tiny)) * (1.0 + math.exp(-math.sqrt(2.0) * r_tiny))
    assert_close(4.0 * math.pi * r_tiny * neg_V2_ex2, 2.0 * Z_ex2, tol=1e-5, msg="Request 2 O(1/r) potential")

    # 1e. Borderline eta_UV = 2 with b_0 = 0 (vanishing UV propagator G_2(z) ~ 1/ln(z) -> 0):
    #     G_2(z) = Z_IR/z + int_2^inf ds / ((s+z) * (ln s)^2)
    def G_log_border(z_real):
        # Substitute s = exp(u), u in [ln 2, inf): int exp(u) / ((exp(u) + z) * u^2) du
        val, _ = integrate.quad(
            lambda u: 1.0 / ((1.0 + z_real * math.exp(-u)) * (u * u)),
            math.log(2.0), np.inf, epsabs=1e-11, epsrel=1e-11, limit=200
        )
        return Z_IR / z_real + val

    # Check G_2(z) -> 0 while eta_eff(p) -> 2
    g_vals = [G_log_border(z0) for z0 in [1e4, 1e8, 1e12]]
    assert g_vals[0] > g_vals[1] > g_vals[2] > 0, "Borderline eta_UV=2 model decays monotonically to 0"
    assert_close(g_vals[2] * math.log(1e12), 1.0, tol=0.1, msg="G_2(z) ~ 1/ln(z) asymptotic")
    # Local effective anomalous dimension at z = 1e12 via finite log difference
    z_hi = 1e12
    h1 = z_hi * G_log_border(z_hi)
    h2 = (1.01 * z_hi) * G_log_border(1.01 * z_hi)
    eta_hi = 2.0 * math.log(h2 / h1) / math.log(1.01)
    assert 1.9 < eta_hi < 2.0, f"Expected eta_eff near 2 for log-decay model, got {eta_hi}"

    # 1f. Non-Herglotz counterexamples (Stelle eta=-2 and entire-function exp(-z)/z)
    z_test_stelle = -1.2 + 0.2j
    assert np.imag(1.0 / (z_test_stelle * (1.0 + z_test_stelle))) > 0, "Stelle must violate Herglotz"
    z_test_nl = 1.0 + 3.0j
    assert np.imag(np.exp(-z_test_nl) / z_test_nl) > 0, "exp(-z)/z must violate Herglotz"
    assert abs(np.exp(-(-20.0 + 1j)) / (-20.0 + 1j)) > 1e7, "exp(-z)/z violates polynomial boundedness"

    print(
        f"  -> Theorem 1 PASSED (normalizable, non-normalizable AS, Request 1 b_0=Z_IR edge case, "
        f"Request 2 M_tau=0.5/eta_UV=0 edge case, borderline eta_UV=2 at eta={eta_hi:.4f}, counterexamples)."
    )


# =============================================================================
# PART 2: Theorem 2 — Anomalous-Dimension Corridor, RG-Rate Bound,
#         Hankel Criteria, Taylor Obstruction & Stieltjes-Pade Resummation
# =============================================================================
def verify_theorem_2():
    print("[2/4] Verifying Theorem 2 (eta corridor, RG-rate bound, Hankel, Taylor obstruction & Stieltjes-Pade)...")

    p_grid = np.geomspace(1e-4, 1e4, 400)
    z_grid = p_grid ** 2

    def check_propagator_bounds(name, h_func, hp_func, hpp_func):
        h = h_func(z_grid)
        hp = hp_func(z_grid)
        hpp = hpp_func(z_grid)
        alpha = z_grid * hp / h
        eta = 2.0 * alpha
        z_dalpha_dz = z_grid * (hp + z_grid * hpp) / h - alpha ** 2
        deta_dlnp = 4.0 * z_dalpha_dz
        bound = eta * (2.0 - eta)

        assert np.all(eta >= -1e-12) and np.all(eta <= 2.0 + 1e-12), f"{name}: eta out of [0,2]"
        assert np.all(np.abs(deta_dlnp) <= bound + 1e-11), f"{name}: RG-rate bound violated"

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
    ratio_IR = deta_A[0] / bnd_A[0]
    ratio_UV = deta_A[-1] / bnd_A[-1]
    assert_close(ratio_IR, +1.0, tol=1e-6, msg="Sharp upper-bound saturation in IR")
    assert_close(ratio_UV, -1.0, tol=1e-6, msg="Sharp lower-bound saturation in UV")

    # Model B: AS fluctuation graviton (BDPR eta_h = 1.03)
    eta_h, c_B = 1.03, 0.64
    a_B = 0.5 * eta_h
    check_propagator_bounds(
        "AS_Fluctuation_eta1.03",
        lambda z: 1.0 + c_B * (z ** a_B),
        lambda z: c_B * a_B * (z ** (a_B - 1.0)),
        lambda z: c_B * a_B * (a_B - 1.0) * (z ** (a_B - 2.0)),
    )

    # Model C: Two-scale continuum (IR log + UV AS power law)
    check_propagator_bounds(
        "IR_Log_Plus_UV_AS",
        lambda z: 1.0 + 0.3 * z * np.log1p(1.0 / z) + 0.5 * (z ** 0.55),
        lambda z: 0.3 * (np.log1p(1.0 / z) - 1.0 / (z + 1.0)) + 0.5 * 0.55 * (z ** -0.45),
        lambda z: 0.3 * (-1.0 / (z * (z + 1.0)) + 1.0 / (z + 1.0) ** 2)
        + 0.5 * 0.55 * (-0.45) * (z ** -1.45),
    )

    # Model D: Reviewer Request 1 contact-term propagator h(z) = Z*(1+z) (b_0 = Z, dmu_cont = 0)
    #          EXACTLY saturates upper bound d eta / d ln p = +eta*(2-eta) at EVERY p > 0!
    eta_D, deta_D, bnd_D = check_propagator_bounds(
        "Request1_ContactTerm",
        lambda z: 1.0 + z,
        lambda z: np.ones_like(z),
        lambda z: np.zeros_like(z),
    )
    assert_close(deta_D, bnd_D, tol=1e-14, msg="Exact pointwise +1 saturation (diff) for b_0>0")
    mid_mask = (p_grid >= 1e-2) & (p_grid <= 1e2)
    assert_close(deta_D[mid_mask] / bnd_D[mid_mask], np.ones(np.sum(mid_mask)), tol=1e-12, msg="Exact pointwise +1 saturation (ratio) for b_0>0")

    # Model E: Reviewer Request 2 normalizable propagator F_C = -0.5/(1+z), h(z) = 1 + z/(z+2)
    eta_E, _, _ = check_propagator_bounds(
        "Request2_Normalizable_Mtau0.5",
        lambda z: 1.0 + z / (z + 2.0),
        lambda z: 2.0 / (z + 2.0) ** 2,
        lambda z: -4.0 / (z + 2.0) ** 3,
    )
    # Exact analytical formula eta_eff(p) = 2*z / ((z+1)*(z+2))
    eta_E_exact = 2.0 * z_grid / ((z_grid + 1.0) * (z_grid + 2.0))
    assert_close(eta_E, eta_E_exact, tol=1e-13, msg="Request 2 exact eta_eff formula")
    assert eta_E[-1] < 1e-7, "Request 2 has eta_UV = 0"

    # 2b. Hankel matrix positivity, zero-timelike-root Taylor obstruction, & [N-1/N] Stieltjes-Pade
    m_gap2 = 2.25  # m_gap = 1.5
    L = 3.0
    M_tau = 0.72

    def neg_FC_exact(z):
        z = np.asarray(z, dtype=np.complex128)
        w = (m_gap2 + z) / L
        return (M_tau / L) * np.exp(w) * special.exp1(w)

    N_max = 6
    mu = np.zeros(2 * N_max)
    for n in range(2 * N_max):
        val, _ = integrate.quad(
            lambda s: (M_tau / L) * math.exp(-(s - m_gap2) / L) * (s ** -(n + 1)),
            m_gap2, np.inf, epsabs=1e-14, epsrel=1e-14, limit=200
        )
        mu[n] = val

    assert np.all(mu > 0)
    assert m_gap2 * mu[0] <= M_tau <= 1.0

    H0 = np.array([[mu[i + j] for j in range(N_max)] for i in range(N_max)])
    H1 = np.array([[mu[i + j + 1] for j in range(N_max)] for i in range(N_max)])
    H_gap = (1.0 / m_gap2) * H0 - H1
    assert np.all(np.linalg.eigvalsh(H0) > 0), "H0 must be positive definite"
    assert np.all(np.linalg.eigvalsh(H1) > 0), "H1 must be positive definite"
    assert np.all(np.linalg.eigvalsh(H_gap) > 0), "m_gap^-2 H0 - H1 must be positive definite"

    z_circle = np.exp(1j * np.linspace(0, 2 * np.pi, 64, endpoint=False))
    G2_exact_circle = 1.0 / (z_circle * (1.0 - z_circle * neg_FC_exact(z_circle)))
    pade_errors = []
    max_rem_err = 0.0

    for N in range(1, 6):
        a = np.array([((-1) ** n) * mu[n] for n in range(2 * N)])
        A_mat = np.array([[a[N - 1 + k - j] for j in range(1, N + 1)] for k in range(1, N + 1)])
        rhs = np.array([-a[N - 1 + k] for k in range(1, N + 1)])
        q = np.linalg.solve(A_mat, rhs)
        p = np.zeros(N)
        for k in range(N):
            p[k] = a[k] + sum(q[j - 1] * a[k - j] for j in range(1, min(k, N) + 1))

        Q_poly = np.concatenate([[1.0], q])[::-1]
        P_poly = p[::-1]
        roots_Q = np.roots(Q_poly)
        assert np.all(np.abs(np.imag(roots_Q)) < 1e-10), f"Pade Q roots must be real at N={N}"
        s_k = np.sort(-np.real(roots_Q))
        assert np.all(s_k > m_gap2), f"All Pade poles s_k must lie strictly above m_gap^2 at N={N}"

        Qp_poly = np.polyder(Q_poly)
        w_k = np.array([np.polyval(P_poly, -sk) / np.polyval(Qp_poly, -sk) for sk in s_k])
        assert np.all(w_k > 0), f"All Pade residues w_k must be positive at N={N}"
        assert np.sum(w_k) < M_tau <= 1.0, f"Pade mass sum(w_k)={np.sum(w_k)} must be < M_tau={M_tau}"

        # Verify EXACT algebraic product remainder identity:
        # M_tau - sum(w_k) == int_{m_gap^2}^inf prod_{k=1}^N (1 - s_k / s)^2 dtau(s) > 0
        rem_direct = M_tau - float(np.sum(w_k))
        rem_integral, _ = integrate.quad(
            lambda s: math.prod((1.0 - sk / s) ** 2 for sk in s_k)
            * (M_tau / L) * math.exp(-(s - m_gap2) / L),
            m_gap2, np.inf, epsabs=1e-14, epsrel=1e-13, limit=300
        )
        rem_err = abs(rem_direct - rem_integral)
        max_rem_err = max(max_rem_err, rem_err)
        assert_close(rem_direct, rem_integral, tol=1e-11, msg=f"Exact product remainder identity N={N}")
        assert rem_integral > 0

        # Check all poles of G2^[N](z): simple, real negative, strictly interlacing s_k, positive residues!
        num_f = np.polyadd(Q_poly, -np.concatenate([P_poly, [0.0]]))
        poles_G = np.roots(num_f)
        assert np.all(np.abs(np.imag(poles_G)) < 1e-9), f"G2^[N] has complex poles at N={N}"
        M_k2 = np.sort(-np.real(poles_G))
        assert np.all(M_k2 > m_gap2), f"G2^[N] poles must lie above m_gap^2 at N={N}"
        # Verify strict interlacing: m_gap^2 < s_1 < M_1^2 < s_2 < ... < s_N < M_N^2
        for idx_k in range(N):
            assert s_k[idx_k] < M_k2[idx_k], f"Interlacing s_k < M_k^2 failed at N={N}, k={idx_k}"
            if idx_k + 1 < N:
                assert M_k2[idx_k] < s_k[idx_k + 1], f"Interlacing M_k^2 < s_(k+1) failed at N={N}, k={idx_k}"

        denom_G = np.concatenate([num_f, [0.0]])
        denom_Gp = np.polyder(denom_G)
        res_0 = np.polyval(Q_poly, 0.0) / np.polyval(denom_Gp, 0.0)
        assert_close(res_0, 1.0, tol=1e-12, msg="Massless pole residue=1")
        res_sum = res_0
        for zp in poles_G:
            res_p = float(np.real(np.polyval(Q_poly, zp) / np.polyval(denom_Gp, zp)))
            assert res_p > 0, f"Negative residue {res_p} in Stieltjes-Pade propagator at N={N}"
            res_sum += res_p
        # Total spectral weight must equal 1 / (1 - sum(w_k))
        assert_close(res_sum, 1.0 / (1.0 - float(np.sum(w_k))), tol=1e-10, msg=f"Pade total weight N={N}")

        neg_FC_pade = np.polyval(P_poly, z_circle) / np.polyval(Q_poly, z_circle)
        G2_pade_circle = 1.0 / (z_circle * (1.0 - z_circle * neg_FC_pade))
        err_N = float(np.max(np.abs(G2_pade_circle - G2_exact_circle)))
        pade_errors.append(err_N)

    for k in range(len(pade_errors) - 1):
        assert pade_errors[k + 1] < pade_errors[k], f"Pade error did not decrease: {pade_errors}"

    # Verify strengthened Taylor truncation theorem for ALL orders M = 0..9:
    # P_M(z) = 1 + sum_{n=0}^M mu_n (-z)^(n+1) has ZERO real timelike roots (z <= 0);
    # every root is either a Euclidean tachyon (z > 0) or non-real complex pair,
    # and every even M has at least one Euclidean tachyon!
    for M in range(10):
        coeffs_asc = [1.0] + [((-1) ** (n + 1)) * mu[n] for n in range(M + 1)]
        t_roots = np.roots(coeffs_asc[::-1])
        has_real_timelike = any(abs(np.imag(r)) < 1e-10 and np.real(r) <= 0.0 for r in t_roots)
        assert not has_real_timelike, f"Taylor truncation M={M} unexpectedly had a timelike root!"
        if M % 2 == 0:
            has_tachyon = any(abs(np.imag(r)) < 1e-10 and np.real(r) > 0.0 for r in t_roots)
            assert has_tachyon, f"Even Taylor truncation M={M} lacked guaranteed Euclidean tachyon!"

    # 2c. Gapped NON-NORMALIZABLE (M_tau = 1, int s dtau = inf, eta_h* = 1) model where 0 in supp(d tilde_tau):
    #     dtau(s) = (1/2) s^(-3/2) ds on [1, inf) => mu_n = 1/(2n + 3),
    #     -F_C(z) = (1/z)*(1 - arctan(sqrt(z))/sqrt(z)), G_2(z) = 1 / (sqrt(z)*arctan(sqrt(z))) ~ 2/(pi*sqrt(z)).
    #     Tests Hankel PD, zero-timelike-root Taylor obstruction, strict pole interlacing,
    #     and exact product remainder identity directly in the M_tau = 1 regime!
    mu_nn = np.array([1.0 / (2.0 * n + 3.0) for n in range(10)])
    assert np.all(mu_nn > 0) and 1.0 * mu_nn[0] <= 1.0
    N_nn_h = 5
    H0_nn = np.array([[mu_nn[i + j] for j in range(N_nn_h)] for i in range(N_nn_h)])
    H1_nn = np.array([[mu_nn[i + j + 1] for j in range(N_nn_h)] for i in range(N_nn_h)])
    Hgap_nn = H0_nn - H1_nn
    assert np.all(np.linalg.eigvalsh(H0_nn) > 0), "M_tau=1 H0 must be positive definite"
    assert np.all(np.linalg.eigvalsh(H1_nn) > 0), "M_tau=1 H1 must be positive definite"
    assert np.all(np.linalg.eigvalsh(Hgap_nn) > 0), "M_tau=1 m_gap^-2 H0 - H1 must be positive definite"
    for M in range(10):
        coeffs_asc_nn = [1.0] + [((-1) ** (n + 1)) * mu_nn[n] for n in range(M + 1)]
        t_roots_nn = np.roots(coeffs_asc_nn[::-1])
        assert not any(abs(np.imag(r)) < 1e-10 and np.real(r) <= 0.0 for r in t_roots_nn), (
            f"M_tau=1 Taylor truncation M={M} unexpectedly had a timelike root!"
        )
        if M % 2 == 0:
            assert any(abs(np.imag(r)) < 1e-10 and np.real(r) > 0.0 for r in t_roots_nn), (
                f"M_tau=1 even Taylor truncation M={M} lacked guaranteed Euclidean tachyon!"
            )

    # Compact contour in C \ (-inf, 0]: circle |z| = 0.5 (strictly separated from branch cut (-inf, -1])
    z_nn_compact = 0.5 * z_circle
    G2_nn_exact = 1.0 / (np.sqrt(z_nn_compact) * np.arctan(np.sqrt(z_nn_compact)))
    pade_nn_errors = []
    for N in range(1, 5):
        a = np.array([((-1) ** n) * mu_nn[n] for n in range(2 * N)])
        A_mat = np.array([[a[N - 1 + k - j] for j in range(1, N + 1)] for k in range(1, N + 1)])
        rhs = np.array([-a[N - 1 + k] for k in range(1, N + 1)])
        q = np.linalg.solve(A_mat, rhs)
        p = np.zeros(N)
        for k in range(N):
            p[k] = a[k] + sum(q[j - 1] * a[k - j] for j in range(1, min(k, N) + 1))
        Q_poly = np.concatenate([[1.0], q])[::-1]
        P_poly = p[::-1]
        s_k = np.sort(-np.real(np.roots(Q_poly)))
        assert np.all(s_k > 1.0), f"Non-normalizable Pade poles must exceed m_gap^2=1 at N={N}"
        Qp_poly = np.polyder(Q_poly)
        w_k = np.array([np.polyval(P_poly, -sk) / np.polyval(Qp_poly, -sk) for sk in s_k])
        assert np.all(w_k > 0) and np.sum(w_k) < 1.0, f"M_tau=1 Pade mass must be strictly < 1 at N={N}"
        # Verify exact product remainder identity: 1 - sum(w_k) = int_0^1 prod (1 - s_k * u^2)^2 du
        # (substituting s = 1/u^2 in int_1^inf prod (1 - s_k/s)^2 * (1/2) s^(-3/2) ds!)
        rem_nn_direct = 1.0 - float(np.sum(w_k))
        rem_nn_int, _ = integrate.quad(
            lambda u: math.prod((1.0 - sk * u * u) ** 2 for sk in s_k),
            0.0, 1.0, epsabs=1e-14, epsrel=1e-13
        )
        max_rem_err = max(max_rem_err, abs(rem_nn_direct - rem_nn_int))
        assert_close(rem_nn_direct, rem_nn_int, tol=1e-12, msg=f"M_tau=1 exact product remainder N={N}")
        assert rem_nn_int > 0
        # Check ghost-free positive residues AND strict interlacing 1 < s_1 < M_1^2 < ... < s_N < M_N^2
        num_f = np.polyadd(Q_poly, -np.concatenate([P_poly, [0.0]]))
        poles_G = np.roots(num_f)
        assert np.all(np.abs(np.imag(poles_G)) < 1e-9) and np.all(np.real(poles_G) < -1.0)
        M_k2_nn = np.sort(-np.real(poles_G))
        for idx_k in range(N):
            assert s_k[idx_k] < M_k2_nn[idx_k], f"M_tau=1 interlacing s_k < M_k^2 failed at N={N}, k={idx_k}"
            if idx_k + 1 < N:
                assert M_k2_nn[idx_k] < s_k[idx_k + 1], f"M_tau=1 interlacing M_k^2 < s_(k+1) failed at N={N}, k={idx_k}"
        denom_Gp = np.polyder(np.concatenate([num_f, [0.0]]))
        res_sum_nn = float(np.real(np.polyval(Q_poly, 0.0) / np.polyval(denom_Gp, 0.0)))
        assert_close(res_sum_nn, 1.0, tol=1e-12, msg=f"M_tau=1 massless residue N={N}")
        for zp in poles_G:
            res_p = float(np.real(np.polyval(Q_poly, zp) / np.polyval(denom_Gp, zp)))
            assert res_p > 0
            res_sum_nn += res_p
        assert_close(res_sum_nn, 1.0 / (1.0 - float(np.sum(w_k))), tol=1e-10, msg=f"M_tau=1 Pade total weight N={N}")
        neg_FC_p = np.polyval(P_poly, z_nn_compact) / np.polyval(Q_poly, z_nn_compact)
        G2_p = 1.0 / (z_nn_compact * (1.0 - z_nn_compact * neg_FC_p))
        pade_nn_errors.append(float(np.max(np.abs(G2_p - G2_nn_exact))))
    for k in range(len(pade_nn_errors) - 1):
        assert pade_nn_errors[k + 1] < pade_nn_errors[k]

    print(
        f"  -> Theorem 2 PASSED (IR/UV saturation={ratio_IR:+.6f}/{ratio_UV:+.6f}, "
        f"contact-term exact +1 saturation, max product-remainder err={max_rem_err:.2e}, "
        f"Pade errors M_tau=0.72: {[f'{e:.2e}' for e in pade_errors]}; "
        f"M_tau=1: {[f'{e:.2e}' for e in pade_nn_errors]})."
    )


# =============================================================================
# PART 3: Theorem 3 — Negative-Weight Conservation, Non-Decoupling Mass Bound
#         & Newtonian-Core Dichotomy (Smooth & Purely Discrete Tauberian Checks)
# =============================================================================
def verify_theorem_3():
    print("[3/4] Verifying Theorem 3 (negative weight, mass bound, Cauchy-Schwarz core, Tauberian potential)...")

    G_N = 1.0
    M_Pl2 = 1.0 / G_N
    g_star = 0.75

    # 3a-i. Purely negative pole-free L^1 continuum (mu_+ = 0, z^2 G(z) -> g_*)
    Lam2 = g_star * M_Pl2 / 3.0

    def rho_minus_smooth(s):
        return G_N * (s ** 2 / (2.0 * Lam2 ** 3)) * np.exp(-s / Lam2)

    W_minus, _ = integrate.quad(rho_minus_smooth, 0.0, np.inf, epsabs=1e-13, epsrel=1e-13)
    S_minus, _ = integrate.quad(lambda s: s * rho_minus_smooth(s), 0.0, np.inf, epsabs=1e-13, epsrel=1e-13)
    H_minus, _ = integrate.quad(lambda s: math.sqrt(s) * rho_minus_smooth(s), 0.0, np.inf, epsabs=1e-13, epsrel=1e-13)
    assert_close(W_minus, G_N, tol=1e-12, msg="Total negative spectral weight = G_N")
    assert_close(S_minus, g_star, tol=1e-12, msg="First negative spectral moment = g_*")
    assert_close(S_minus / W_minus, g_star * M_Pl2, tol=1e-12, msg="Mean negative mass^2 = g_* M_Pl^2")

    z_uv = 1e4
    G_uv_int, _ = integrate.quad(lambda s: rho_minus_smooth(s) / (s + z_uv), 0.0, np.inf, epsabs=1e-14, epsrel=1e-12)
    G_uv = G_N / z_uv - G_uv_int
    assert_close(z_uv ** 2 * G_uv, g_star, tol=1e-3, msg="UV scaling z^2 G(z) -> g_*")

    V0_smooth = -H_minus / (4.0 * math.pi)
    V0_stelle_bound = math.sqrt(G_N * g_star) / (4.0 * math.pi)
    ratio_to_stelle = abs(V0_smooth) / V0_stelle_bound
    expected_ratio = (special.gamma(3.5) / 2.0) / math.sqrt(3.0)
    assert_close(ratio_to_stelle, expected_ratio, tol=1e-12, msg="Exact Cauchy-Schwarz ratio to Stelle")
    assert abs(V0_smooth) < V0_stelle_bound

    r_small = 1e-4
    V_r_small, _ = integrate.quad(
        lambda s: (1.0 - math.exp(-math.sqrt(s) * r_small)) * rho_minus_smooth(s),
        0.0, np.inf, epsabs=1e-14, epsrel=1e-12
    )
    V_r_small = -V_r_small / (4.0 * math.pi * r_small)
    assert_close(V_r_small, V0_smooth, tol=1e-3, msg="Finite Newtonian core V_2(r->0) = V0_smooth")

    # 3a-ii. Mixed positive + negative smooth continuum (mu_+ != 0, mu_- != 0)
    R_plus = 0.65
    L_p = 0.8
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

    # 3b-i. Smooth KL-positive fluctuation-AS graviton (eta_h = 1.03): super-1/r divergence
    eta_h = 1.03
    c_h = 0.64
    prefactor_exact = c_h * special.gamma(eta_h) * math.sin(0.5 * math.pi * eta_h) / (2.0 * math.pi ** 2)

    for r in [1e-3, 1e-2, 1e-1, 1.0]:
        cont_u, _ = integrate.quad(
            lambda u: math.exp(-u) * (u ** (eta_h - 1.0)),
            0.0, np.inf, epsabs=1e-13, epsrel=1e-13
        )
        neg_V2_num = G_N / (4.0 * math.pi * r) + (
            c_h * math.sin(0.5 * math.pi * eta_h) / (2.0 * math.pi ** 2 * r ** (1.0 + eta_h))
        ) * cont_u
        neg_V2_exact = G_N / (4.0 * math.pi * r) + prefactor_exact / (r ** (1.0 + eta_h))
        assert_close(neg_V2_num, neg_V2_exact, tol=1e-12, msg=f"Fluctuation AS potential at r={r}")
        assert neg_V2_num > G_N / (4.0 * math.pi * r)

    # 3b-ii. Purely atomic (zero-density!) non-normalizable measure verifying Tauberian theorem:
    #        dmu = G_N * delta_0 + sum_{n=1}^inf w_n delta_{n^2}, w_n = (2*c_h*sin(pi*eta_h/2)/pi) * n^(eta_h - 1)
    #        Sum converges to G_2(z) ~ c_h * z^(-1 + eta_h/2) and -V_2(r) ~ prefactor_exact / r^(1+eta_h)
    r_disc = 1e-3
    n_arr = np.arange(1, 50000, dtype=np.float64)
    w_n = (2.0 * c_h * math.sin(0.5 * math.pi * eta_h) / math.pi) * (n_arr ** (eta_h - 1.0))
    # Tail beyond N=50000 for exp(-n*r_disc) is < exp(-50) ~ 2e-22
    neg_V2_disc = (G_N + float(np.sum(w_n * np.exp(-n_arr * r_disc)))) / (4.0 * math.pi * r_disc)
    ratio_taub = (r_disc ** (1.0 + eta_h)) * neg_V2_disc / prefactor_exact
    assert_close(ratio_taub, 1.0, tol=5e-3, msg="Purely discrete Tauberian short-distance limit")

    # 3c. Stelle gravity exact saturation of Cauchy-Schwarz core bound
    M2_stelle = g_star * M_Pl2
    r_st = 1e-6
    V_stelle_0 = -(G_N / (4.0 * math.pi * r_st)) * (1.0 - math.exp(-math.sqrt(M2_stelle) * r_st))
    assert_close(abs(V_stelle_0), V0_stelle_bound, tol=1e-5, msg="Stelle exact Cauchy-Schwarz saturation")

    print(
        f"  -> Theorem 3 PASSED (smooth-cut |V_2(0)|/Stelle = {ratio_to_stelle:.5f} < 1; "
        f"smooth & purely-discrete Tauberian ratio = {ratio_taub:.5f} -> 1 for -V_2 ~ {prefactor_exact:.5f}/r^{1+eta_h:.2f})."
    )


# =============================================================================
# PART 4: Literature Audit — ALR (2606.19321), Knorr (2606.18343) & Umemoto (Zenodo 24971735)
# =============================================================================
def verify_literature_audit():
    print("[4/4] Verifying published 2021-2026 propagator regimes (ALR, Knorr, Umemoto)...")

    # 4a. Landau-gauge IR log coefficient A_TT(alpha=0, beta) from ALR (2606.19321 App. C)
    #     and Knorr (2606.18343 Eqs. (8), (10)), also audited in Umemoto (Zenodo 24971735 Sec. 6(b)).
    def A_TT_landau(beta):
        num = -(43 * beta ** 4 - 406 * beta ** 3 + 312 * beta ** 2 + 1926 * beta - 2547)
        den = 120.0 * math.pi * ((beta - 3.0) ** 4)
        return num / den

    assert_close(A_TT_landau(1.0), 7.0 / (20.0 * math.pi), tol=1e-14, msg="A_TT(0, beta=1) = 7/(20*pi)")

    poly_roots = np.roots([43.0, -406.0, 312.0, 1926.0, -2547.0])
    real_roots = np.sort(np.real(poly_roots[np.abs(np.imag(poly_roots)) < 1e-10]))
    roots_lt3 = real_roots[real_roots < 3.0]
    assert len(roots_lt3) == 3
    assert_close(roots_lt3, [-2.1921, 1.7231, 1.9764], tol=1e-4, msg="Knorr/Umemoto beta window roots")

    assert A_TT_landau(-1.0) > 0 and A_TT_landau(1.0) > 0
    assert A_TT_landau(-3.0) < 0 and A_TT_landau(1.85) < 0

    # 4b. Cross-check Umemoto (Zenodo 24971735, Eq. (10)) UV phase & anomalous dimension
    #     for Knorr's analytic propagator at g_* = 1/2:
    #     theta_beta(inf) = (g_*/96)*(-12*bt^2 + 192*bt - 41), bt = 2/(3 - beta), eta_UV = 2*theta_beta(inf)/pi
    g_star_knorr = 0.5

    def eta_uv_knorr(beta):
        bt = 2.0 / (3.0 - beta)
        theta_inf = (g_star_knorr / 96.0) * (-12.0 * bt**2 + 192.0 * bt - 41.0)
        return 2.0 * theta_inf / math.pi

    # Compare with Umemoto p. 11: alpha_beta = eta_UV / 2 = 0.08621, 0.48907, 0.88696, 1.12569 at beta=-1, 2.0, 2.5, 2.8
    for beta_val, alpha_ref in [(-1.0, 0.08621), (2.0, 0.48907), (2.5, 0.88696), (2.8, 1.12569)]:
        assert_close(0.5 * eta_uv_knorr(beta_val), alpha_ref, tol=1e-5, msg=f"Umemoto Eq. (10) beta={beta_val}")

    # Solve eta_UV(beta) = 2 (Theorem 2 upper ceiling <=> theta_beta(inf) = pi):
    # -12*bt^2 + 192*bt - 41 = 192*pi  =>  12*bt^2 - 192*bt + (41 + 192*pi) = 0
    bt_roots = np.roots([12.0, -192.0, 41.0 + 192.0 * math.pi])
    beta_viol = np.sort(3.0 - 2.0 / bt_roots)
    assert_close(beta_viol, [2.5823, 2.8216], tol=1e-4, msg="Umemoto UV ceiling crossing beta_1, beta_2")
    # At beta = 2.8, eta_UV = 2.25138 > 2, directly violating Theorem 2's eta_eff <= 2 ceiling!
    assert eta_uv_knorr(2.8) > 2.0

    # Summary anomalous-dimension corridor checks:
    assert not (0.0 <= -2.0 <= 2.0)  # Background AS (eta_gbar = -2) excluded
    assert 0.0 < 1.03 < 2.0          # Fluctuation AS (BDPR eta_h = 1.03) inside (0, 2)

    print(
        f"  -> Literature audit PASSED (A_TT(0,1)={A_TT_landau(1.0):.6f}; "
        f"IR roots={[round(float(r), 4) for r in roots_lt3]}; "
        f"Knorr/Umemoto eta_UV>2 window={[round(float(r), 4) for r in beta_viol]}, eta_UV(2.8)={eta_uv_knorr(2.8):.4f})."
    )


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
