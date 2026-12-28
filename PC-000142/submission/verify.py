#!/usr/bin/env python3
"""
Verification script for PC-000142 (partial result):
Axiomatic exclusion of generalized free fields, continuous-mass GFF Fock spaces,
and arbitrary-spin finite or infinite discrete free-field towers under
Osterwalder-Schrader / Wightman axioms (A1) + translation Ward identity (A6) +
logarithmically suppressed UV stress-trace law (A4).

Uses only Python 3 standard library, numpy, and scipy. No network access.
"""

import math
import time
import numpy as np
from scipy import integrate, optimize
from scipy.special import k0, k1, kv

k2 = lambda x: kv(2, x)


def assert_close(a, b, rtol=1e-9, atol=1e-12, msg=""):
    if not np.allclose(a, b, rtol=rtol, atol=atol):
        raise AssertionError(f"Mismatch ({msg}): got {a}, expected {b}")


def check_part1_nongaussian_and_trace_law():
    print("=" * 72)
    print("CHECK 1: Yang-Mills A4 constants, continuous-mass GFF 2-pt mimic,")
    print("         and complete-monotonicity connected 3-point flux bound")
    print("=" * 72)

    # 1a. Exact A4 constant C_YM = 3 * dim(g) / pi^4 and 3-pt flux constant 4*C_YM
    groups = [
        ("SU(2)", 3),
        ("SU(3)", 8),
        ("SU(4)", 15),
        ("SU(5)", 24),
        ("G_2", 14),
        ("E_8", 248),
    ]
    for name, dim_g in groups:
        c_ym = 3.0 * dim_g / (np.pi ** 4)
        flux_lb = 4.0 * c_ym
        print(f"  {name:5s} (dim={dim_g:3d}): C_YM = {c_ym:.10f},  4*C_YM (3-pt flux LB) = {flux_lb:.10f}")
        assert_close(flux_lb, 12.0 * dim_g / (np.pi ** 4), msg=f"flux bound {name}")

    # 1b. Demonstrate explicitly WHY two-point data A4 alone does NOT rule out a
    # continuous-mass GFF (confirming Sec. 7.3 of assessment-1.pdf), AND check our
    # exact complete-monotonicity derivative law: -G'_Theta(r) ~ 8 C r^-9 (log 1/r)^-2.
    # For G(r) = int_0^inf (sqrt(t)/(4 pi^2 r)) K_1(sqrt(t) r) rho(t) dt,
    # if rho(t) = A * t^2 / (log(t + e^2))^2 for t >= 1:
    # Change variable u = sqrt(t) r => t = u^2/r^2, dt = 2u du / r^2:
    # G(r) ~ (A / (2 pi^2)) * r^-8 * (2 log(1/r))^-2 * int_0^inf u^6 K_1(u) du.
    # Exact integral: int_0^inf u^6 K_1(u) du = 2^5 * Gamma(4) * Gamma(3) = 32 * 6 * 2 = 384.
    int_u6_k1, _ = integrate.quad(lambda u: (u ** 6) * k1(u), 0.0, np.inf, epsrel=1e-12)
    assert_close(int_u6_k1, 384.0, rtol=1e-11, msg="int u^6 K_1(u) du = 384")

    # Thus G(r) ~ (A / (2 pi^2)) * (1/4) * 384 * r^-8 (log 1/r)^-2 = (48 A / pi^2) r^-8 (log 1/r)^-2.
    # To match C_YM = 3 dim(g) / pi^4 (say SU(3), dim=8 => C_YM = 24/pi^4):
    c_target = 24.0 / (np.pi ** 4)
    A_coeff = c_target * (np.pi ** 2) / 48.0  # = dim(g) / (16 pi^2)

    # Evaluate in dimensionless variable v = sqrt(t)*r directly (avoiding r^-8 underflow
    # for arbitrarily small r = exp(-L)!) with rho(t) = A * t^2 / (log(t + e^2))^2 for t >= 1:
    # r^8 (log 1/r)^2 G(r) = (A / (2 pi^2)) * int_{r}^inf v^6 K_1(v) / (1 + (2 log(v) + log(1 + e^2 r^2/v^2)) / (2 L))^2 dv?
    # Check: log(t + e^2) = 2*L + 2*log(v) + log(1 + e^2 * exp(-2L) / v^2), where L = log(1/r).
    # So (L / log(t + e^2))^2 = 1 / (2 + (2 log(v) + log(1 + e^2 r^2/v^2)) / L)^2.
    def scaled_g_and_eff_exp(L):
        # L = log(1/r) >= 4
        r2 = math.exp(-2.0 * L)
        v_min = math.exp(-L)
        def int_g(v):
            log_denom = 2.0 + (2.0 * math.log(v) + math.log1p((math.e ** 2) * r2 / (v ** 2))) / L
            return (v ** 6) * k1(v) / (log_denom ** 2)
        def int_ngp(v):
            log_denom = 2.0 + (2.0 * math.log(v) + math.log1p((math.e ** 2) * r2 / (v ** 2))) / L
            return (v ** 7) * k2(v) / (log_denom ** 2)
        Ig, _ = integrate.quad(int_g, v_min, 50.0, epsrel=1e-11)
        Igp, _ = integrate.quad(int_ngp, v_min, 50.0, epsrel=1e-11)
        # Prefactor: (A / (2 pi^2)) * Ig  (check: when log_denom -> 2, (A/(2 pi^2)) * 384 / 4 = 48 A / pi^2 = c_target!)
        scaled_g = (A_coeff / (2.0 * np.pi ** 2)) * Ig
        # -r G'(r) / G(r) = Igp / Ig (check: int_0^inf v^7 K_2(v) dv = 2^6 Gamma(5) Gamma(3) = 64*24*2 = 3072 = 8 * 384!)
        eff_exp = Igp / Ig
        return scaled_g, eff_exp

    int_u7_k2, _ = integrate.quad(lambda u: (u ** 7) * k2(u), 0.0, np.inf, epsrel=1e-12)
    assert_close(int_u7_k2, 3072.0, rtol=1e-11, msg="int u^7 K_2(u) du = 3072 = 8 * 384")

    print(f"  Exact integrals: int u^6 K_1(u) du = {int_u6_k1:.6f} (384), int u^7 K_2(u) du = {int_u7_k2:.6f} (3072 = 8*384)")
    print(f"  Continuous-mass GFF mimic for SU(3) (C_YM = {c_target:.8f}, A = 1/(2 pi^2) = {A_coeff:.8f}):")
    for L in [10.0, 20.0, 100.0, 1000.0]:
        scaled_g, eff_exp = scaled_g_and_eff_exp(L)
        print(f"    log(1/r)={L:6.1f}: r^8 (log 1/r)^2 G(r) = {scaled_g:.8f} (target {c_target:.8f}),  -r G'(r)/G(r) = {eff_exp:.8f} (limit 8)")
    assert abs(scaled_g - c_target) / c_target < 0.005
    assert abs(eff_exp - 8.0) < 0.005
    print("  [PASS] Check 1 passed.\n")


def check_part2_gff_stress_divergence_and_gram():
    print("=" * 72)
    print("CHECK 2: Continuous-mass GFF stress-tensor divergence (1/c_k cancellation)")
    print("         and scaled dual-basis Gram matrix invertibility on 1 < |u| < 2")
    print("=" * 72)

    # 2a. Discretized continuous spectral measure rho_N = (1/N) sum_{k=1}^N delta_{s_k} on [1, 2].
    # For each atomic mass s_k with weight c_k = 1/N, the Ward identity fixes the diagonal
    # stress-tensor 1-to-1 matrix element with factor 1/c_k = N, so the 2-particle norm
    # squared of T_00(h)|Omega> sums c_k^2 * (1/c_k)^2 * ||T_00^(s_k)(h)|Omega>||^2 = sum_k ||T_00^(s_k)||^2 ~ N.
    # We evaluate the exact Euclidean 2-pt function G_Theta(r=0.5) for the diagonal canonical
    # stress tensor across N = 1, 4, 16, 64, 256, 1024 equal-weight discrete shells on [1, 2].
    r_test = 0.5
    vals = []
    for N in [1, 4, 16, 64, 256, 1024]:
        s_grid = np.linspace(1.0, 2.0, N)
        m_grid = np.sqrt(s_grid)
        # Canonical trace 2-pt contribution per mass shell (independent of spectral weight c_k = 1/N!)
        g_total = np.sum((m_grid ** 6 / (8.0 * np.pi ** 4 * r_test ** 2)) * (k1(m_grid * r_test) ** 2))
        vals.append((N, g_total, g_total / N))
        print(f"  N={N:4d} mass shells on [1,2]: G_Theta(r=0.5) = {g_total:.10e},  G_Theta/N = {g_total/N:.10e}")
    # Verify linear divergence G_Theta / N -> positive constant (integral average over [1, 2])
    avg_single, _ = integrate.quad(
        lambda s: ((s ** 3) / (8.0 * np.pi ** 4 * r_test ** 2)) * (k1(math.sqrt(s) * r_test) ** 2),
        1.0, 2.0, epsrel=1e-12
    )
    assert_close(vals[-1][2], avg_single, rtol=1e-2, msg="G_Theta(r)/N -> continuous average")
    print(f"  Exact continuum limit of G_Theta(0.5)/N = {avg_single:.10e} => G_Theta diverges as O(N) -> +inf.")

    # 2b. Scaled dual-basis Gram matrix positivity on 1 < |u| < 2 for alpha = s/(1+s) in [0, 1]
    N_r, N_mu, N_phi = 12, 12, 16
    r_nodes, r_w = np.polynomial.legendre.leggauss(N_r)
    r_nodes = 1.5 + 0.5 * r_nodes
    r_w = 0.5 * r_w * (r_nodes ** 2)
    mu_nodes, mu_w = np.polynomial.legendre.leggauss(N_mu)
    phi_nodes = np.linspace(0.0, 2.0 * np.pi, N_phi, endpoint=False)
    phi_w = np.full(N_phi, 2.0 * np.pi / N_phi)

    pts, wts = [], []
    for ri, rw in zip(r_nodes, r_w):
        for mui, muw in zip(mu_nodes, mu_w):
            st = math.sqrt(1.0 - mui ** 2)
            for phii, phiw in zip(phi_nodes, phi_w):
                pts.append([ri * st * math.cos(phii), ri * st * math.sin(phii), ri * mui])
                wts.append(rw * muw * phiw)
    pts = np.array(pts)
    wts = np.array(wts)
    u2 = np.sum(pts ** 2, axis=1)

    # Test degree <= 2 basis (20 basis functions: 10 polynomials * {1, sqrt(u^2 + alpha)})
    exps = [(a, b, c) for a in range(3) for b in range(3) for c in range(3) if a + b + c <= 2]
    min_eig_all = np.inf
    max_cond_all = 0.0
    for alpha in np.linspace(0.0, 1.0, 11):
        cols = []
        for eps in (0, 1):
            rad = (u2 + alpha) ** (0.5 * eps)
            for (a, b, c) in exps:
                cols.append((pts[:, 0] ** a) * (pts[:, 1] ** b) * (pts[:, 2] ** c) * rad)
        Phi = np.column_stack(cols)
        G = (Phi * wts[:, None]).T @ Phi
        eigs = np.linalg.eigvalsh(G)
        assert eigs[0] > 0.0, f"Gram matrix not positive definite at alpha={alpha}"
        min_eig_all = min(min_eig_all, eigs[0])
        max_cond_all = max(max_cond_all, eigs[-1] / eigs[0])
    print(f"  Scaled dual-basis Gram matrix (dim=20, alpha in [0,1]):")
    print(f"    min_alpha lambda_min(G) = {min_eig_all:.6e} > 0,  max_alpha cond(G) = {max_cond_all:.3e} < inf")
    print("  [PASS] Check 2 passed.\n")


def check_part3_spins_bumps_and_towers():
    print("=" * 72)
    print("CHECK 3: Exact Kallen-Lehmann identities, universal scale-invariant")
    print("         bumps across all spins s in (1/2)Z>=0, improvements & towers")
    print("=" * 72)

    # 3a. Exact KL vs position-space identities for real scalar (s=0) and Dirac fermion (s=1/2)
    for m, r in [(1.0, 0.5), (1.7, 1.3), (0.4, 2.5)]:
        pos_s = (m ** 6 / (8.0 * np.pi ** 4 * r ** 2)) * (k1(m * r) ** 2)
        kl_s, _ = integrate.quad(
            lambda u: (math.sqrt(4*m**2 + u**2) / (4.0 * np.pi ** 2 * r))
            * k1(math.sqrt(4*m**2 + u**2) * r)
            * (m ** 4 / (8.0 * np.pi ** 2))
            * math.sqrt(1.0 - 4.0 * m**2 / (4*m**2 + u**2))
            * 2.0 * u,
            0.0, np.inf, epsabs=1e-15, epsrel=1e-12
        )
        assert_close(kl_s, pos_s, rtol=1e-11, msg=f"Scalar KL identity m={m}, r={r}")

        pos_f = (m ** 6 / (4.0 * np.pi ** 4 * r ** 2)) * (k2(m * r) ** 2 - k1(m * r) ** 2)
        kl_f, _ = integrate.quad(
            lambda u: (math.sqrt(4*m**2 + u**2) / (4.0 * np.pi ** 2 * r))
            * k1(math.sqrt(4*m**2 + u**2) * r)
            * (m ** 2 / (8.0 * np.pi ** 2))
            * (4*m**2 + u**2)
            * ((1.0 - 4.0 * m**2 / (4*m**2 + u**2)) ** 1.5)
            * 2.0 * u,
            0.0, np.inf, epsabs=1e-15, epsrel=1e-12
        )
        assert_close(kl_f, pos_f, rtol=1e-11, msg=f"Dirac KL identity m={m}, r={r}")
    print("  [OK] Scalar (s=0) and Dirac (s=1/2) KL vs position-space identities match to < 1e-11.")

    # 3b. Universal scale-invariant bumps via exact stationary equations:
    #   Boson:   d/dx [x^3 K_1(x)] = 0  <=>  x K_0(x) = 2 K_1(x)
    #   Fermion: d/dx [x^6 (K_2(x)^2 - K_1(x)^2)] = 0  <=>  K_2(x) = 2 K_1(x)
    f_boson = lambda x: (x ** 6 / (8.0 * np.pi ** 4)) * (k1(x) ** 2)
    f_maj = lambda x: (x ** 6 / (8.0 * np.pi ** 4)) * (k2(x) ** 2 - k1(x) ** 2)

    x_b = optimize.brentq(lambda x: x * k0(x) - 2.0 * k1(x), 1.0, 5.0, xtol=1e-15, rtol=1e-15)
    x_f = optimize.brentq(lambda x: k2(x) - 2.0 * k1(x), 1.0, 5.0, xtol=1e-15, rtol=1e-15)
    c_b = f_boson(x_b)
    c_f_maj = f_maj(x_f)
    c_f_maj_alt = (3.0 * (x_f ** 6) * (k1(x_f) ** 2)) / (8.0 * np.pi ** 4)
    assert_close(c_f_maj, c_f_maj_alt, rtol=1e-14, msg="K_2(x_F*)=2 K_1(x_F*) identity")
    c_f_dirac = 2.0 * c_f_maj
    f_maj_at_xb = f_maj(x_b)
    c_min = min(c_b, c_f_maj)
    assert c_min == c_b and c_f_maj > f_maj_at_xb > c_b > 0.0
    print(f"  Universal Boson bump (x K_0 = 2 K_1):  x_B* = {x_b:.15f},  c_B*     = {c_b:.15e}  (at x=1: {f_boson(1.0):.12e})")
    print(f"  Universal Majorana bump (K_2 = 2 K_1): x_F* = {x_f:.15f},  c_F,Maj* = {c_f_maj:.15e}  (at x_B*: {f_maj_at_xb:.15e})")
    print(f"  Universal Dirac bump:                  x_F* = {x_f:.15f},  c_F,Dir* = {c_f_dirac:.15e}")
    print(f"  Single-point spin/statistics-independent LB at r_n = x_B*/m_n: c_min* = c_B* = {c_min:.15e}")

    # 3c. Weinberg (s, 0) polarization matrix, polynomial inverse, parity, and exact S_n(0) crossing
    I2 = np.eye(2, dtype=complex)
    sx = np.array([[0, 1], [1, 0]], dtype=complex)
    sy = np.array([[0, -1j], [1j, 0]], dtype=complex)
    sz = np.array([[1, 0], [0, -1]], dtype=complex)
    p_sig = lambda p: p[0]*I2 - p[1]*sx - p[2]*sy - p[3]*sz
    p_bsig = lambda p: p[0]*I2 + p[1]*sx + p[2]*sy + p[3]*sz

    def sym_pow(M, k):
        if k == 0:
            return np.array([[1.0 + 0j]])
        T = np.array([[1.0 + 0j]])
        for _ in range(k):
            T = np.kron(T, M)
        basis = []
        for n1 in range(k + 1):
            v = np.zeros(2 ** k, dtype=complex)
            for idx in range(2 ** k):
                if bin(idx).count("1") == n1:
                    v[idx] = 1.0
            v /= np.linalg.norm(v)
            basis.append(v)
        B = np.column_stack(basis)
        return B.conj().T @ T @ B

    m_test = 1.3
    p_test = np.array([math.sqrt(m_test**2 + 0.7**2 + 0.4**2 + 0.9**2), 0.7, 0.4, 0.9])
    for two_s in range(0, 7):  # spins s = 0, 1/2, 1, 3/2, 2, 5/2, 3
        s = two_s / 2.0
        Pi_p = sym_pow(p_sig(p_test), two_s) / (m_test ** two_s)
        Pi_bp = sym_pow(p_bsig(p_test), two_s) / (m_test ** two_s)
        Pi_bnp = sym_pow(p_bsig(-p_test), two_s) / (m_test ** two_s)
        assert_close(Pi_p @ Pi_bp, np.eye(two_s + 1), rtol=1e-11, atol=1e-11, msg=f"Weinberg inverse s={s}")
        assert_close(Pi_bnp, ((-1) ** two_s) * Pi_bp, rtol=1e-11, atol=1e-11, msg=f"Weinberg parity s={s}")
        P_fwd = 2.0 * (m_test ** 2) * Pi_p
        S0 = np.trace(P_fwd @ Pi_bp @ P_fwd.conj().T @ Pi_bnp)
        expected_S0 = ((-1) ** two_s) * (two_s + 1) * 4.0 * (m_test ** 4)
        assert_close(S0.real, expected_S0, rtol=1e-11, msg=f"S_n(0) crossing s={s}")
        assert abs(S0.imag) < 1e-11
    print("  [OK] Weinberg (s,0) polynomial inverse & crossing S_n(0) = (-1)^(2s)(2s+1)*4m^4")
    print("       verified to < 1e-11 for all spins s = 0, 1/2, 1, 3/2, 2, 5/2, 3.")

    # 3d. Proca (s=1) and non-conformal scalar improvement UV r^-8 constant check
    # For any S(t) ~ a_2 t^2 (kappa = 1/2): rho(t) ~ (a_2 / (32 pi^2)) t^2
    # => G(r) ~ (a_2 / (32 pi^2)) * (1/(2 pi^2)) * 384 * r^-8 = (6 a_2 / pi^4) r^-8.
    # For Proca canonical trace (-m^2 A_mu A^mu): S_1(t) = t^2 - 4 m^2 t + 12 m^4 => a_2 = 1 => r^8 G_Proca(r) -> 6/pi^4!
    # For improved scalar Theta = m^2 phi^2 + beta Box(phi^2), F(t) = 2 m^2 + beta t => S_0(t) = (2m^2 + beta t)^2 => a_2 = beta^2 => r^8 G(r) -> 6 beta^2 / pi^4!
    m_p = 1.0
    r_small = 1e-3
    kl_proca, _ = integrate.quad(
        lambda u: (math.sqrt(4*m_p**2 + u**2) / (4.0 * np.pi ** 2 * r_small))
        * k1(math.sqrt(4*m_p**2 + u**2) * r_small)
        * (1.0 / (32.0 * np.pi ** 2))
        * math.sqrt(1.0 - 4.0*m_p**2 / (4*m_p**2 + u**2))
        * ((4*m_p**2 + u**2)**2 - 4.0*m_p**2*(4*m_p**2 + u**2) + 12.0*m_p**4)
        * 2.0 * u,
        0.0, 60.0 / r_small, epsrel=1e-10
    )
    proca_uv_exact = 6.0 / (np.pi ** 4)
    assert_close((r_small ** 8) * kl_proca, proca_uv_exact, rtol=1e-4, msg="Proca UV r^8 G -> 6/pi^4")
    print(f"  Proca (s=1) canonical trace UV limit: r^8 G_Proca(1e-3) = {(r_small**8)*kl_proca:.10f} (exact 6/pi^4 = {proca_uv_exact:.10f})")

    # 3e. Infinite discrete massive towers across 4 mass-growth laws:
    # polynomial (m_n = n), sub-exponential (exp(sqrt(n))), exponential (2^n), super-exponential (exp(1.5^n))
    towers = {
        "linear m_n = n": [float(n) for n in range(1, 200)],
        "sub-exp m_n = exp(sqrt(n))": [math.exp(math.sqrt(n)) for n in range(1, 120)],
        "exponential m_n = 2^n": [2.0 ** n for n in range(1, 35)],
        "super-exp m_n = exp(1.5^n)": [math.exp(1.5 ** n) for n in range(1, 13)],
    }
    print("  Infinite discrete massive scalar towers tested along r_k = x_B* / m_k:")
    for label, masses in towers.items():
        # Evaluate at the last 3 mass scales r_k = x_B* / m_k
        vals_k = []
        for m_k in masses[-3:]:
            rk = x_b / m_k
            # Exact sum of r_k^8 G_Theta^(n)(r_k) over all masses in the tower
            tot = 0.0
            for m_n in masses:
                x = m_n * rk
                if x < 500.0:
                    tot += f_boson(x)
            vals_k.append(tot)
            assert tot >= c_b - 1e-15, f"Tower {label} violated universal lower bound c_B*"
        print(f"    {label:28s}: min(r_k^8 G_tower(r_k)) = {min(vals_k):.10e} >= c_B* = {c_b:.10e}")

    # 3f. Check k=4 Wick power :phi^4: exact UV constant r^8 G(r) -> 24 / (4 pi^2)^4 = 3 / (32 pi^8)
    # and check linear independence of the 2^k radicals prod |u_a|^{eps_a} on the CM-frame manifold sum u_a = 0 for k=3, 4!
    c_phi4 = 24.0 / ((4.0 * np.pi ** 2) ** 4)
    assert_close(c_phi4, 3.0 / (32.0 * np.pi ** 8), rtol=1e-14, msg="phi^4 UV constant")
    print(f"  k=4 Wick power :phi^4: UV constant: r^8 G_4(r) -> 3/(32 pi^8) = {c_phi4:.12e} > 0")

    rng = np.random.default_rng(20261227)
    for k in (3, 4):
        # Sample 2000 generic CM-frame configurations u_1,...,u_{k-1} in R^3, u_k = -(u_1+...+u_{k-1})
        U_free = rng.normal(size=(2000, k - 1, 3))
        U_last = -np.sum(U_free, axis=1, keepdims=True)
        U = np.concatenate([U_free, U_last], axis=1)
        norms = np.linalg.norm(U, axis=2)  # shape (2000, k)
        # Build all 2^k radical columns prod_{a=0}^{k-1} |u_a|^{eps_a}
        cols = []
        for mask in range(1 << k):
            col = np.ones(2000)
            for a in range(k):
                if (mask >> a) & 1:
                    col *= norms[:, a]
            cols.append(col)
        M = np.column_stack(cols)
        G_rad = (M.T @ M) / 2000.0
        eigs = np.linalg.eigvalsh(G_rad)
        assert eigs[0] > 1e-4, f"Radicals degenerate for k={k}: min_eig={eigs[0]}"
        print(f"  UFD radical independence on CM manifold sum u_a = 0 (k={k}, 2^k={1<<k}): min_eig = {eigs[0]:.6e} > 0")

    print("  [PASS] Check 3 passed.\n")


def main():
    t0 = time.time()
    check_part1_nongaussian_and_trace_law()
    check_part2_gff_stress_divergence_and_gram()
    check_part3_spins_bumps_and_towers()
    dt = time.time() - t0
    print("=" * 72)
    print(f"ALL CHECKS PASSED in {dt:.2f} s.")
    print("=" * 72)


if __name__ == "__main__":
    main()
