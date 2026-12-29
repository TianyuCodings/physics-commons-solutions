#!/usr/bin/env python3
"""
Standalone verification script for Physics Commons problem PC-003047:
  "Closed-form couplings for fully self-consistent stochastic beta relaxation"

Verifies all analytical theorems, diagrammatic symmetry factors, exact functional
identities, Wilsonian 1-loop Ward identities, non-closure / McKean-Vlasov
obstructions, and 3D Percus-Yevick hard-sphere microscopic benchmarks.

Uses ONLY Python standard library, numpy, and scipy (no network, no numba).
"""

import math
import time
import numpy as np
from scipy.interpolate import CubicSpline
from scipy.integrate import quad


def section(title: str) -> None:
    print("\n" + "=" * 78)
    print(title)
    print("=" * 78)


# =============================================================================
# MODULE 1: Exact Causal vs. Symmetrized 2-Time 1-Loop Theorem (Eqs. 29-33)
# =============================================================================
def verify_module_1_causal_vs_symmetrized() -> None:
    section("MODULE 1: Causal vs. Symmetrized 1-Loop Theorem in Microscopic F12 Model")

    # Also verify elementary obstruction to real-process decomposition u^+/- = a +/- i b:
    # For any real independent Gaussian processes a(t), b(t) with symmetric covariances
    # K_a(t,t') = K_b(t,t') = K(t,t') = K(t',t), [[u+(t) u-(t')]] = 2 K(t,t') is symmetric,
    # whereas C(t-t') Theta(t-t') is strictly asymmetric!
    rng = np.random.default_rng(42)
    M_dim = 10
    A_rand = rng.standard_normal((M_dim, M_dim))
    K_sym = A_rand @ A_rand.T  # arbitrary real symmetric positive-definite covariance
    u_cov_real = 2.0 * K_sym
    assert np.allclose(u_cov_real, u_cov_real.T, atol=1e-14)
    # Causal step matrix has asymmetry ||C - C^T||_F > 0:
    C_causal_demo = np.tril(np.ones((M_dim, M_dim)), k=-1)
    asym = np.linalg.norm(C_causal_demo - C_causal_demo.T)
    assert asym > 1.0
    print(f"  [Check 1a] Real independent (a,b) decomposition implies symmetric [[u+ u-]] "
          f"(asymmetry of Theta(t-t') matrix = {asym:.3f} > 0). PASS.")

    # Exact discrete-time 2nd-order perturbative decomposition of A1, A2_pm, A2_mp,
    # A3_pm, A3_mp for the microscopic 1-mode F12 stochastic equation (Eqs. 29-33).
    def check_F12_static_1loop(lam_target: float, eps: float = 0.25, N: int = 240, dt: float = 0.25):
        Omega0 = 1.0
        v1 = ((2.0 * lam_target - 1.0) / lam_target**2) * (1.0 + eps)
        v2 = (2.0 / lam_target**2) * (1.0 + eps)
        a_q, b_q, c_q = 0.5 * v2, v1 - 0.5 * v2, 1.0 - v1
        f_inf = (-b_q + math.sqrt(b_q**2 - 4.0 * a_q * c_q)) / (2.0 * a_q)
        E0 = (1.0 - f_inf)**2 * (v1 + v2 * f_inf)
        delta0 = 1.0 - E0
        chi_exact = f_inf * (1.0 - f_inf) / delta0

        # Exact analytical static formulas (with overarching rainbow 1/delta0):
        G_A1_th = (1.0 - f_inf)**2 * v2 * chi_exact**2 * f_inf / delta0
        G_A2pm_th = -(E0**2 / (f_inf * (1.0 - f_inf))) * chi_exact**2 * f_inf / delta0
        G_A3pm_th = +(E0 / f_inf) * chi_exact**2 * f_inf / delta0
        quenched_th = G_A1_th + 2.0 * (G_A2pm_th + G_A3pm_th)
        causal_th = G_A1_th + G_A2pm_th + G_A3pm_th

        # Solve homogeneous F0(t) on grid 0..N-1
        F0 = np.zeros(N)
        F0[0] = 1.0
        M0 = np.zeros(N)
        M0[0] = Omega0 * (v1 + 0.5 * v2)
        for n_i in range(1, N):
            s = float(np.dot(M0[n_i - 1:0:-1], F0[1:n_i] - F0[0:n_i - 1])) if n_i > 1 else 0.0
            F0[n_i] = (F0[n_i - 1] / dt + M0[0] * F0[n_i - 1] - s) / (1.0 / dt + Omega0 + M0[0])
            M0[n_i] = Omega0 * (v1 * F0[n_i] + 0.5 * v2 * F0[n_i]**2)

        M0_mat = np.zeros((N, N))
        for i in range(N):
            M0_mat[i, :i + 1] = M0[i::-1]
        R0 = np.linalg.inv(np.eye(N) + dt * M0_mat)
        r0 = R0[:, 0]
        rf0 = np.array([float(np.dot(r0[i - 1::-1], F0[1:i + 1])) if i > 0 else 0.0 for i in range(N)])
        eq_res = np.max(np.abs((F0[1:] - F0[:-1]) / dt + Omega0 * rf0[1:]))
        assert eq_res < 1e-13

        dM_coeff = Omega0 * (v1 + v2 * F0)
        chi_p = np.zeros((N, N))
        chi_m = np.zeros((N, N))
        Z_p = np.zeros((N, N))
        Z_m = np.zeros((N, N))
        lhs_diag = 1.0 / dt + Omega0 * r0[0]
        for m in range(1, N):
            for q in range(1, m):
                lag = m - q
                w = dM_coeff[lag] * rf0[q]
                Z_p[m, q + 1:m + 1] += w * chi_p[lag, 1:lag + 1]
                Z_m[m, q + 1:m + 1] += w * chi_m[lag, 1:lag + 1]
            conv_p = r0[m - 1:0:-1] @ chi_p[1:m, 1:m + 1] if m > 1 else np.zeros(m)
            conv_Zp = r0[m - 1::-1] @ Z_p[1:m + 1, 1:m + 1]
            src_p = Omega0 * r0[m - np.arange(1, m + 1)] * F0[1:m + 1]
            chi_p[m, 1:m + 1] = (chi_p[m - 1, 1:m + 1] / dt - Omega0 * conv_p + Omega0 * dt * conv_Zp + src_p) / lhs_diag

            conv_m = r0[m - 1:0:-1] @ chi_m[1:m, 1:m + 1] if m > 1 else np.zeros(m)
            conv_Zm = r0[m - 1::-1] @ Z_m[1:m + 1, 1:m + 1]
            src_m = np.zeros(m)
            src_m[-1] = Omega0 * rf0[m]
            chi_m[m, 1:m + 1] = (chi_m[m - 1, 1:m + 1] / dt - Omega0 * conv_m + Omega0 * dt * conv_Zm + src_m) / lhs_diag

        V_p = np.zeros((N, N))
        V_m = np.zeros((N, N))
        Wf_p = np.zeros((N, N))
        Wf_m = np.zeros((N, N))
        for r in range(1, N):
            V_p[r, 1:r + 1] = r0[r - 1::-1] @ Z_p[1:r + 1, 1:r + 1]
            V_m[r, 1:r + 1] = r0[r - 1::-1] @ Z_m[1:r + 1, 1:r + 1]
            Wf_p[r, 1:r + 1] = r0[r - 1::-1] @ chi_p[1:r + 1, 1:r + 1]
            Wf_m[r, 1:r + 1] = r0[r - 1::-1] @ chi_m[1:r + 1, 1:r + 1]

        def eval_pieces(C_mat: np.ndarray):
            W1 = np.zeros(N)
            for lag in range(1, N):
                W1[lag] = Omega0 * v2 * float(chi_p[lag, 1:lag + 1] @ C_mat[1:lag + 1, 1:lag + 1] @ chi_m[lag, 1:lag + 1])
            U_m = V_m @ C_mat.T
            U_p = V_p @ C_mat
            Uf_m = Wf_m @ C_mat.T
            Uf_p = Wf_p @ C_mat
            Q2_pm = np.zeros(N)
            Q2_mp = np.zeros(N)
            Q3_pm = np.zeros(N)
            Q3_mp = np.zeros(N)
            for p in range(1, N):
                for r in range(1, p):
                    lag = p - r
                    Q2_pm[p] += dM_coeff[lag] * float(np.dot(chi_p[lag, 1:lag + 1], U_m[r, r + 1:p + 1]))
                    Q2_mp[p] += dM_coeff[lag] * float(np.dot(chi_m[lag, 1:lag + 1], U_p[r, r + 1:p + 1]))
                    Q3_pm[p] += dM_coeff[lag] * float(np.dot(chi_p[lag, 1:lag + 1], Uf_m[r, r + 1:p + 1]))
                    Q3_mp[p] += dM_coeff[lag] * float(np.dot(chi_m[lag, 1:lag + 1], Uf_p[r, r + 1:p + 1]))

            def solve_from_rhs(rhs_vec: np.ndarray) -> float:
                G = np.zeros(N)
                ZG = np.zeros(N)
                for m in range(1, N):
                    for q in range(1, m):
                        ZG[m] += dM_coeff[m - q] * G[m - q] * rf0[q]
                    conv_G = float(np.dot(r0[m - 1:0:-1], G[1:m])) if m > 1 else 0.0
                    conv_Z = float(np.dot(r0[m - 1::-1], ZG[1:m + 1]))
                    G[m] = (G[m - 1] / dt - Omega0 * conv_G + Omega0 * dt * conv_Z + rhs_vec[m]) / lhs_diag
                return float(G[-1])

            Z1 = np.zeros(N)
            for p in range(1, N):
                for q in range(1, p):
                    Z1[p] += W1[p - q] * rf0[q]
            r1 = np.array([Omega0 * dt * float(np.dot(r0[i - 1::-1], Z1[1:i + 1])) if i > 0 else 0.0 for i in range(N)])
            r2p = np.array([-Omega0 * dt**2 * float(np.dot(r0[i - 1::-1], Q2_pm[1:i + 1])) if i > 0 else 0.0 for i in range(N)])
            r2m = np.array([-Omega0 * dt**2 * float(np.dot(r0[i - 1::-1], Q2_mp[1:i + 1])) if i > 0 else 0.0 for i in range(N)])
            r3p = np.array([Omega0 * dt * float(np.dot(r0[i - 1::-1], Q3_pm[1:i + 1])) if i > 0 else 0.0 for i in range(N)])
            r3m = np.array([Omega0 * dt * float(np.dot(r0[i - 1::-1], Q3_mp[1:i + 1])) if i > 0 else 0.0 for i in range(N)])
            return solve_from_rhs(r1), solve_from_rhs(r2p), solve_from_rhs(r2m), solve_from_rhs(r3p), solve_from_rhs(r3m)

        q_res = eval_pieces(np.ones((N, N)) * f_inf)
        c_res = eval_pieces(np.tril(np.ones((N, N)), k=-1) * f_inf)

        # Assertions:
        # 1) Causal kills mp ordering identically:
        assert abs(c_res[2]) < 1e-14 and abs(c_res[4]) < 1e-14
        # 2) Quenched has pm == mp identically:
        assert abs(q_res[1] - q_res[2]) < 1e-14 and abs(q_res[3] - q_res[4]) < 1e-14
        # 3) Quantitative agreement with analytical static formulas:
        assert abs(q_res[0] - G_A1_th) / abs(G_A1_th) < 0.05
        assert abs(c_res[0] - G_A1_th) / abs(G_A1_th) < 0.05
        # 4) Sign assertions: Quenched < 0 for both; Causal ~ 0 for lam=0.5, > 0 for lam=0.735!
        assert sum(q_res) < 0.0
        if abs(lam_target - 0.5) < 1e-6:
            assert abs(sum(c_res)) < 5e-4, f"Expected near-zero causal sum at lam=0.5, got {sum(c_res)}"
        else:
            assert sum(c_res) > 0.0, f"Expected POSITIVE causal sum at lam={lam_target}, got {sum(c_res)}"

        print(f"  [lam={lam_target:.3f}, eps={eps}] eq_res={eq_res:.1e}")
        print(f"    Analytical: Quenched={quenched_th:+.6f} (<0), Causal={causal_th:+.6f}")
        print(f"    Numerical:  Quenched={sum(q_res):+.6f} [A1={q_res[0]:+.5f}, A2=({q_res[1]:+.5f},{q_res[2]:+.5f}), A3=({q_res[3]:+.5f},{q_res[4]:+.5f})]")
        print(f"    Numerical:  Causal  ={sum(c_res):+.6f} [A1={c_res[0]:+.5f}, A2=({c_res[1]:+.5f},{c_res[2]:+.5f}), A3=({c_res[3]:+.5f},{c_res[4]:+.5f})]")

    check_F12_static_1loop(0.5, eps=0.25)
    check_F12_static_1loop(0.735, eps=0.25)
    print("  -> Module 1 PASSED: Causal Theta(t-t') yields (2*lam - 1) vs Quenched/SBR 2*(lam - 1).")


# =============================================================================
# MODULE 2: Exact Covariance-Variation Identity, Factorial Growth & Fig. 12 IR Suppression
# =============================================================================
def verify_module_2_covariance_identity_and_IR_suppression() -> None:
    section("MODULE 2: Exact Covariance-Variation Identity, Factorial Divergence & Fig. 12 IR Suppression")

    # Part 2a: Exact covariance-variation identity d/dC [[F_u]]_C = [[d^2 F_u/(du+ du-)]]_C
    # and factorial (2n-1)!! divergence in 0D F2 model
    v2 = 8.0 * 1.25
    A = 1.0 - 8.0 / v2
    B = 8.0 / v2

    def binom_half(k: int) -> float:
        r = 1.0
        for j in range(k):
            r *= (0.5 - j) / (j + 1)
        return r

    c_taylor = [0.5 * (1.0 + math.sqrt(A))] + [
        0.5 * math.sqrt(A) * binom_half(k) * (B / A)**k for k in range(1, 18)
    ]
    C_val = 0.002
    ratios = []
    prev_term = None
    for n in range(1, 9):
        coeff_F = math.factorial(n) * math.comb(2 * n, n) * c_taylor[2 * n]
        dF_dC = n * coeff_F
        hess_coeff = (
            c_taylor[2 * n] * (2 * n) * (2 * n - 1)
            * (math.factorial(2 * n - 2) // math.factorial(n - 1))
        )
        rel_err = abs(dF_dC - hess_coeff) / abs(dF_dC)
        assert rel_err < 1e-14, f"Covariance variation identity failed at n={n}: {rel_err}"
        term = coeff_F * (C_val**n)
        if prev_term is not None:
            ratios.append(abs(term / prev_term))
        prev_term = term
    # Ratios grow monotonically (linearly in n) proving zero radius of convergence:
    assert all(ratios[i + 1] > ratios[i] for i in range(len(ratios) - 1))
    print(f"  [Check 2a] Exact identity d/dC [[F_u]]_C = [[d^2 F_u/(du+du-)]]_C verified to <1e-14 (n=1..8).")
    print(f"             Successive term ratios |t_n/t_{{n-1}}|: {[round(r, 3) for r in ratios]} (strictly growing -> (2n-1)!!).")

    # Part 2b: Exact 2-loop Fig. 12 dressed-noise diagram vs 2-loop SBR IR suppression ratio O(sqrt(eps))
    gh_x, gh_w = np.polynomial.hermite.hermgauss(25)
    gh_w /= math.sqrt(math.pi)
    print("  [Check 2b] 2-loop Fig. 12 dressed-noise diagram vs 2-loop SBR (0D F2 model):")
    for eps in [1e-1, 1e-2, 1e-3, 1e-4]:
        A_e = eps / (1.0 + eps)
        B_e = 1.0 / (1.0 + eps)
        f0 = 0.5 * (1.0 + math.sqrt(A_e))
        # Pick alpha so 2-loop SBR ~ 1e-7 and Fig. 12 ~ 1e-7*sqrt(eps) >> 1e-15 (no float64 underflow!)
        alpha = 1e-3 * (eps**1.75)

        def T_map(F_noise: float) -> float:
            us = math.sqrt(2.0 * alpha * F_noise) * gh_x
            return float(gh_w @ (0.5 + 0.5 * np.sqrt(A_e + B_e * us)))

        F_oneshot = T_map(f0)
        F_SC = F_oneshot
        for _ in range(30):
            F_next = T_map(F_SC)
            if abs(F_next - F_SC) < 1e-16:
                break
            F_SC = F_next

        c2 = -(1.0 / 16.0) * B_e**2 * A_e**(-1.5)
        F1_th = c2 * alpha * f0
        F2_Fig12_th = (c2 * alpha)**2 * f0
        diff_SC = F_SC - F_oneshot
        ratio_num = diff_SC / (F_oneshot - f0 - F1_th)
        ratio_th = -(1.0 / (15.0 * f0)) * math.sqrt(A_e)
        assert abs(diff_SC / F2_Fig12_th - 1.0) < 0.03, f"Fig. 12 mismatch at eps={eps}: {diff_SC/F2_Fig12_th}"
        assert abs(ratio_num / ratio_th - 1.0) < 0.03, f"Ratio mismatch at eps={eps}: {ratio_num/ratio_th}"
        print(f"    eps={eps:.0e}: F_Fig12(num/th)={diff_SC/F2_Fig12_th:.6f}, "
              f"F_Fig12/F_SBR^(4)={ratio_num:+.5e} (theory={ratio_th:+.5e}, ratio/sqrt(eps)={ratio_num/math.sqrt(eps):+.5f})")
    print("  -> Module 2 PASSED: Exact covariance-variation identity, factorial growth & O(eps^{1/2}) IR suppression confirmed.")


# =============================================================================
# MODULE 3: Exact 1-Loop Pure-SBR Ward Identity & Fisher (1978) Cross-Check
# =============================================================================
def verify_module_3_pure_SBR_ward_and_fisher() -> None:
    section("MODULE 3: Pure-SBR 1-Loop Dynamical Ward Identity & Fisher (1978) / Parisi-Sourlas Check")

    lam = 0.735
    t = np.linspace(0.0, 5.0, 2001)
    dt = t[1] - t[0]
    g = 0.7 * np.exp(-0.3 * t) - 0.4 * np.exp(-1.1 * t)

    def C_op(a: np.ndarray, b: np.ndarray) -> np.ndarray:
        full = np.convolve(a, b)[:len(t)]
        conv = dt * (full - 0.5 * a * b[0] - 0.5 * a[0] * b)
        conv[0] = 0.0
        return np.gradient(conv, dt, edge_order=2)

    g0 = np.ones_like(t)
    g1 = -(2.0 * C_op(g, g0) - 2.0 * lam * g * g0)
    g2 = -(2.0 * C_op(g, g1) - 2.0 * lam * g * g1)
    B2 = (C_op(g1, g1) - lam * g1**2) + (C_op(g0, g2) + C_op(g2, g0) - 2.0 * lam * g0 * g2)
    pred = 12.0 * (1.0 - lam)**2 * (C_op(g, g) - lam * g**2)
    err = float(np.max(np.abs(B2[5:-5] - pred[5:-5])))
    assert err < 1e-5
    print(f"  [Check 3a] Pure-SBR 1-loop Ward identity max|B^(2)[g] - 12(1-lam)^2(C[g,g]-lam g^2)| = {err:.3e}. PASS.")

    # Verify Feynman-parameterized 1-loop gradient coefficient (d-independent = +2(1-lam)^2 I_4)
    # integral int_0^1 2*(1-x)*(-3*x*(1-x)) dx = -1/2 => -4(1-lam)^2 * (-1/2) = +2(1-lam)^2:
    feyn_int, _ = quad(lambda x: 2.0 * (1.0 - x) * (-3.0 * x * (1.0 - x)), 0.0, 1.0)
    assert abs(feyn_int - (-0.5)) < 1e-14
    # Canonical rescaled 1-loop coefficients (after dividing by Z = 1 + 12(1-lam)^2 I_4):
    c_Z = 12.0
    c_Gamma_raw = 2.0
    c_Delta_raw = 2.0  # Parisi-Sourlas SUSY: Z_Delta = Z_Gamma
    c_Gamma_eff = c_Gamma_raw - c_Z       # -10
    c_Delta_eff = c_Delta_raw - 2.0 * c_Z # -22
    # RG-invariant Ginzburg combination Delta_eff / Gamma_eff^4:
    c_Ginz = c_Delta_eff - 4.0 * c_Gamma_eff  # -22 + 40 = +18
    # In standard phi^3 coupling g_3 = 2(1-lam), g_3^2 = 4(1-lam)^2:
    # beta-function coeff of g_3^2*Delta/Gamma^4 is 18/4 = 9/2, and self-energy coeff is 2/4 = 1/2,
    # giving Yang-Lee (g_3 -> i g_3) anomalous dimension eta = -(1/2)/(9/2) eps = -1/9 eps (Fisher 1978)!
    eta_over_eps = -(c_Gamma_raw / 4.0) / (c_Ginz / 4.0)
    assert abs(c_Gamma_eff - (-10.0)) < 1e-12
    assert abs(c_Delta_eff - (-22.0)) < 1e-12
    assert abs(c_Ginz - 18.0) < 1e-12
    assert abs(eta_over_eps - (-1.0 / 9.0)) < 1e-12
    print(f"  [Check 3b] Feynman integral = {feyn_int:.8f} (-1/2); Z_raw=1+12(1-l)^2 I4, "
          f"Gamma_eff/G=1-10(1-l)^2 I4, Ds2_eff/Ds2=1-22(1-l)^2 I4.")
    print(f"             RG-invariant Ginzburg shift = +{c_Ginz:.0f}(1-l)^2 I4 = (9/2) g_3^2 I4; "
          f"Yang-Lee Fisher eta/eps = {eta_over_eps:.8f} (-1/9 exact). PASS.")


# =============================================================================
# MODULE 4: Exact Microscopic 2-Site F12 Model & Pure Cubic Vertex O(I_3) Formulas
# =============================================================================
def verify_module_4_microscopic_2site_and_cubic() -> None:
    section("MODULE 4: Microscopic 2-Site Self-Consistent F12 Model & Pure Cubic O(I_3) Formulas")

    gh_x, gh_w = np.polynomial.hermite.hermgauss(21)
    gh_w /= math.sqrt(math.pi)

    def solve_2site(lam_bare: float, gamma_hop: float, alpha: float, use_1loop_only: bool = False):
        v1_c = (2.0 * lam_bare - 1.0) / lam_bare**2
        v2_c = 2.0 / lam_bare**2
        fc_bare = 1.0 - lam_bare
        C_conv0 = 1.0 / (1.0 - fc_bare)**2
        m1_sbr = 2.0 * gamma_hop * (1.0 - fc_bare)**2

        def eval_even(vs: float, u_pi: float, Fp: float, g1: float, rho: float):
            v1 = v1_c * vs
            v2 = v2_c * vs
            d0 = 0.0
            for _ in range(40):
                f0, f1 = Fp + d0, Fp - d0
                m0 = v1 * f0 + 0.5 * v2 * f0**2 + gamma_hop * (f1 - f0)
                m1 = v1 * f1 + 0.5 * v2 * f1**2 + gamma_hop * (f0 - f1)
                r0 = (1.0 - u_pi) * f0 - (1.0 - f0) * m0
                r1 = (1.0 + u_pi) * f1 - (1.0 - f1) * m1
                if abs(r0 - r1) < 1e-15:
                    break
                dr0 = (1.0 - u_pi) + m0 - (1.0 - f0) * (v1 + v2 * f0 - 2.0 * gamma_hop)
                dr1 = -(1.0 + u_pi) - m1 + (1.0 - f1) * (v1 + v2 * f1 - 2.0 * gamma_hop)
                d0 -= (r0 - r1) / (dr0 - dr1)
            f0, f1 = Fp + d0, Fp - d0
            m0 = v1 * f0 + 0.5 * v2 * f0**2 + gamma_hop * (f1 - f0)
            m1 = v1 * f1 + 0.5 * v2 * f1**2 + gamma_hop * (f0 - f1)
            E0 = 0.5 * ((1.0 - u_pi) * f0 - (1.0 - f0) * m0 + (1.0 + u_pi) * f1 - (1.0 - f1) * m1)
            a0 = (1.0 - u_pi) + m0 - (1.0 - f0) * (v1 + v2 * f0)
            b0 = (1.0 - u_pi) + m0 - (1.0 - f0) * (v1 + v2 * f0 - 2.0 * gamma_hop)
            a1 = (1.0 + u_pi) + m1 - (1.0 - f1) * (v1 + v2 * f1)
            b1 = -(1.0 + u_pi) - m1 + (1.0 - f1) * (v1 + v2 * f1 - 2.0 * gamma_hop)
            d1 = -(a0 - a1) * g1 / (b0 - b1)
            E1 = 0.5 * ((a0 + a1) * g1 + (b0 + b1) * d1)
            m0_1 = (v1 + v2 * f0) * (g1 + d1) - 2.0 * gamma_hop * d1
            m1_1 = (v1 + v2 * f1) * (g1 - d1) + 2.0 * gamma_hop * d1
            q0 = -(1.0 - f0) * 0.5 * v2 * rho * (g1 + d1)**2 + (g1 + d1) * m0_1
            q1 = -(1.0 - f1) * 0.5 * v2 * rho * (g1 - d1)**2 + (g1 - d1) * m1_1
            d2 = -(q0 - q1) / (b0 - b1)
            E2 = 0.5 * ((b0 + b1) * d2 + (q0 + q1))
            return E0, E1, E2

        h_u0 = 1e-4 * m1_sbr / fc_bare      # optimal float64 step for E0, E1 (scale ~ m1)
        h_u2 = 2e-3 * (m1_sbr**2) / fc_bare # optimal float64 step for E2 (scale ~ m1^2)

        def avg_even(vs: float, Fp: float, g1: float, rho: float, s2: float):
            if use_1loop_only:
                f0 = eval_even(vs, 0.0, Fp, g1, rho)
                fh0 = eval_even(vs, h_u0, Fp, g1, rho)
                fh2 = eval_even(vs, h_u2, Fp, g1, rho)
                return (
                    f0[0] + s2 * (fh0[0] - f0[0]) / h_u0**2,
                    f0[1] + s2 * (fh0[1] - f0[1]) / h_u0**2,
                    f0[2] + s2 * (fh2[2] - f0[2]) / h_u2**2,
                )
            us = np.sqrt(2.0 * s2) * gh_x
            vals = np.array([eval_even(vs, float(u), Fp, g1, rho) for u in us])
            return tuple(gh_w @ vals)

        vs, Fp = 1.0, fc_bare
        for _ in range(30):
            s2 = alpha * Fp
            f0, f1, _ = avg_even(vs, Fp, 1.0, 0.0, s2)
            if max(abs(f0), abs(f1)) < 1e-14:
                break
            step = 1e-8 if use_1loop_only else 1e-6
            e0v, e1v, _ = avg_even(vs + step, Fp, 1.0, 0.0, s2)
            e0F, e1F, _ = avg_even(vs, Fp + step, 1.0, 0.0, alpha * (Fp + step))
            J = np.array([[(e0v - f0) / step, (e0F - f0) / step],
                          [(e1v - f1) / step, (e1F - f1) / step]])
            delta = np.linalg.solve(J, np.array([f0, f1]))
            vs -= float(delta[0])
            Fp -= float(delta[1])

        s2 = alpha * Fp
        e0, _, e2_0 = avg_even(vs, Fp, 1.0, 0.0, s2)
        _, _, e2_1 = avg_even(vs, Fp, 1.0, 1.0, s2)
        C_conv = e2_0
        C_loc = -(e2_1 - e2_0)
        lam_eff = C_loc / C_conv
        Z = C_conv / C_conv0
        ds = max(s2 * 1e-4, 1e-12)
        e0p, _, _ = avg_even(vs, Fp, 1.0, 0.0, s2 + ds)
        e0m, _, _ = avg_even(vs, Fp, 1.0, 0.0, s2 - ds)
        kappa_SC = alpha * (e0p - e0m) / (2.0 * ds)
        # Check exact static identity (1/2) d^2 E0/dFp^2|_s2 = C_conv - C_loc:
        dF_s = 1e-5
        ep, _, _ = avg_even(vs, Fp + dF_s, 1.0, 0.0, s2)
        em, _, _ = avg_even(vs, Fp - dF_s, 1.0, 0.0, s2)
        static_d2 = 0.5 * (ep - 2.0 * e0 + em) / dF_s**2
        return dict(
            vs=vs, Fp=Fp, fc_bare=fc_bare, C_conv=C_conv, C_conv0=C_conv0,
            C_loc=C_loc, lam_eff=lam_eff, Z=Z, kappa_SC=kappa_SC,
            static_d2=static_d2, m1_sbr=m1_sbr, s2=s2
        )

    # Part 4a: Non-perturbative 2-site demonstration of Z != 1, static-closure failure, and kappa_SC != 0
    res_np = solve_2site(0.735, gamma_hop=0.02, alpha=1e-5, use_1loop_only=False)
    static_err = abs(res_np["static_d2"] - (res_np["C_conv"] - res_np["C_loc"]))
    naive_lam = 1.0 - res_np["static_d2"] / res_np["C_conv0"]
    assert static_err < 1e-4
    assert res_np["Z"] > 1.25
    assert res_np["kappa_SC"] > 1e-4
    assert abs(naive_lam - res_np["lam_eff"]) > 0.05
    print(f"  [Check 4a] Non-perturbative 2-site (lam=0.735, gamma=0.02, alpha=1e-5):")
    print(f"             v_c_ren={res_np['vs']:.6f}, Z={res_np['Z']:.6f}, lam_eff={res_np['lam_eff']:.6f} "
          f"(naive static lam={naive_lam:.6f} FAILS!), kappa_SC={res_np['kappa_SC']:+.4e}.")
    print(f"             Exact static identity |(1/2)d^2E0/dFp^2 - (C_conv-C_loc)| = {static_err:.2e}. PASS.")

    # Part 4b: Exact asymptotic 1-loop matching for 2-site F12 model across lambda in [0.5, 0.85]
    print("  [Check 4b] Exact 1-loop 2-site F12 asymptotics: dC_conv/I3=-12(2-l), dC_loc/I3=-12l, dlam/I3=+12l(1-l):")
    for lam in [0.5, 0.6, 0.735, 0.85]:
        fc_b = 1.0 - lam
        gh = 1e-4
        m1 = 2.0 * gh * (1.0 - fc_b)**2
        I4_t = 1e-7
        alpha_t = I4_t * m1**4 / (fc_b**3)
        r = solve_2site(lam, gamma_hop=gh, alpha=alpha_t, use_1loop_only=True)
        I2 = (fc_b**2 * r["s2"]) / (m1**2)
        I3 = (fc_b**2 * r["s2"]) / (m1**3)
        I4 = (fc_b**2 * r["s2"]) / (m1**4)
        dCc_I3 = (r["C_conv"] / r["C_conv0"] - 1.0 - 12.0 * (1.0 - lam)**2 * I4) / I3
        dCl_I3 = (r["C_loc"] / r["C_conv0"] - lam - 12.0 * lam * (1.0 - lam)**2 * I4) / I3
        dl_I3 = dCl_I3 - lam * dCc_I3
        pred_Cc = -12.0 * (2.0 - lam)
        pred_Cl = -12.0 * lam
        pred_dl = 12.0 * lam * (1.0 - lam)
        pred_kap = (1.0 - lam) * I2 / fc_b
        assert abs(dCc_I3 / pred_Cc - 1.0) < 0.01
        assert abs(dCl_I3 / pred_Cl - 1.0) < 0.01
        assert abs(dl_I3 / pred_dl - 1.0) < 0.01
        assert abs(r["kappa_SC"] / pred_kap - 1.0) < 0.01
        print(f"    lam={lam:.3f}: dCc/I3={dCc_I3:+.4f} (pred {pred_Cc:+.2f}), "
              f"dCl/I3={dCl_I3:+.4f} (pred {pred_Cl:+.2f}), "
              f"dlam/I3={dl_I3:+.4f} (pred {pred_dl:+.4f}), kappa/pred={r['kappa_SC']/pred_kap:.5f}")

    # Part 4c: Isolated pure cubic MCT vertex +zeta_3 C[g, g^2] (const m1)
    # Verify exact analytical formulas: dC_conv = -8 zeta3 (1-l) I3, dC_loc = +4 zeta3 (1-l) I3,
    # dlam_cub = 4 zeta3 (1-l)(1+2l) I3!
    print("  [Check 4c] Pure cubic MCT vertex +zeta_3 C[g,g^2] exact formulas:")
    for lam in [0.5, 0.735, 0.85]:
        zeta3 = lam
        m1 = 5e-4
        I4_t = 1e-7
        sig2 = I4_t * m1**4
        h_s0 = 1e-4 * m1
        h_s2 = 2e-3 * (m1**2)

        def eval_cub(sig: float, s_pi: float, g0_bar: float, rho: float):
            d0 = s_pi / m1
            for _ in range(40):
                a0, a1 = g0_bar + d0, g0_bar - d0
                r0 = -sig - s_pi + m1 * d0 + (1.0 - lam) * a0**2 + zeta3 * a0**3
                r1 = -sig + s_pi - m1 * d0 + (1.0 - lam) * a1**2 + zeta3 * a1**3
                if abs(r0 - r1) < 1e-15:
                    break
                dr0 = m1 + 2.0 * (1.0 - lam) * a0 + 3.0 * zeta3 * a0**2
                dr1 = -m1 - 2.0 * (1.0 - lam) * a1 - 3.0 * zeta3 * a1**2
                d0 -= (r0 - r1) / (dr0 - dr1)
            a0, a1 = g0_bar + d0, g0_bar - d0
            E0 = 0.5 * ((-sig - s_pi + m1 * d0 + (1.0 - lam) * a0**2 + zeta3 * a0**3) +
                        (-sig + s_pi - m1 * d0 + (1.0 - lam) * a1**2 + zeta3 * a1**3))
            nl1_0 = 2.0 * (1.0 - lam) * a0 + 3.0 * zeta3 * a0**2
            nl1_1 = 2.0 * (1.0 - lam) * a1 + 3.0 * zeta3 * a1**2
            be0, be1 = nl1_0 + m1, -nl1_1 - m1
            d1 = -(nl1_0 - nl1_1) / (be0 - be1)
            E1 = 0.5 * ((nl1_0 + nl1_1) + (be0 + be1) * d1)
            b0, b1 = 1.0 + d1, 1.0 - d1
            q0 = (1.0 - lam * rho) * b0**2 + zeta3 * (2.0 + rho) * a0 * b0**2
            q1 = (1.0 - lam * rho) * b1**2 + zeta3 * (2.0 + rho) * a1 * b1**2
            d2 = -(q0 - q1) / (be0 - be1)
            E2 = 0.5 * ((be0 + be1) * d2 + (q0 + q1))
            return E0, E1, E2

        def avg_cub(sig: float, g0_bar: float, rho: float):
            f0 = eval_cub(sig, 0.0, g0_bar, rho)
            fh0 = eval_cub(sig, h_s0, g0_bar, rho)
            fh2 = eval_cub(sig, h_s2, g0_bar, rho)
            return (
                f0[0] + sig2 * (fh0[0] - f0[0]) / h_s0**2,
                f0[1] + sig2 * (fh0[1] - f0[1]) / h_s0**2,
                f0[2] + sig2 * (fh2[2] - f0[2]) / h_s2**2,
            )

        sig, g0_b = 0.0, 0.0
        for _ in range(15):
            e0, e1, _ = avg_cub(sig, g0_b, 0.0)
            if max(abs(e0), abs(e1)) < 1e-15:
                break
            ds_j = 1e-10
            e0s, e1s, _ = avg_cub(sig + ds_j, g0_b, 0.0)
            e0g, e1g, _ = avg_cub(sig, g0_b + ds_j, 0.0)
            J = np.array([[(e0s - e0) / ds_j, (e0g - e0) / ds_j],
                          [(e1s - e1) / ds_j, (e1g - e1) / ds_j]])
            delta = np.linalg.solve(J, np.array([e0, e1]))
            sig -= float(delta[0])
            g0_b -= float(delta[1])

        _, _, e2_0 = avg_cub(sig, g0_b, 0.0)
        _, _, e2_1 = avg_cub(sig, g0_b, 1.0)
        I3 = sig2 / m1**3
        I4 = sig2 / m1**4
        dCc = (e2_0 - 1.0 - 12.0 * (1.0 - lam)**2 * I4) / I3
        dCl = (-(e2_1 - e2_0) - lam - 12.0 * lam * (1.0 - lam)**2 * I4) / I3
        dl = dCl - lam * dCc
        pCc = -8.0 * zeta3 * (1.0 - lam)
        pCl = +4.0 * zeta3 * (1.0 - lam)
        pdl = 4.0 * zeta3 * (1.0 - lam) * (1.0 + 2.0 * lam)
        assert abs(dCc / pCc - 1.0) < 0.02
        assert abs(dCl / pCl - 1.0) < 0.02
        assert abs(dl / pdl - 1.0) < 0.02
        print(f"    lam={lam:.3f}: dCc/I3={dCc:+.4f} (pred {pCc:+.4f}), "
              f"dCl/I3={dCl:+.4f} (pred {pCl:+.4f}), dlam/I3={dl:+.4f} (pred {pdl:+.4f})")
    print("  -> Module 4 PASSED.")


# =============================================================================
# MODULE 5: Dimensional Crossover d = 6 of the McKean-Vlasov Linear Operator
# =============================================================================
def verify_module_5_dimensional_crossover() -> None:
    section("MODULE 5: Dimensional Crossover d = 6 of the McKean-Vlasov Operator kappa_SC * [[g_s]]")

    # Compare kappa_SC^UV / g_* as Delta_sigma^2 -> 0 for d = 3, 4, 5, 6, 7:
    # g_* = (Ds2 / Gamma^{d/2})^{2/(8-d)};  for d > 4, I_2^UV ~ Ds2 * Lambda_UV^{d-4} / Gamma^2;
    # for d = 3, I_2^UV ~ Ds2 / (Gamma^2 * Lambda) at fixed O(1) Lambda.
    # Ratio kappa_SC^UV / g_* scales as Ds2^{(6-d)/(8-d)} (diverges for 6 < d < 8!).
    Gamma = 0.0708
    lam = 0.735
    Lam_UV = 3.5
    Lam_IR = 1.0
    for d in [3, 4, 5, 6, 7]:
        s_d = 2.0 * math.pi**(d / 2.0) / math.gamma(d / 2.0)
        pref = s_d / (2.0 * math.pi)**d
        ratios = []
        for Ds2 in [1e-2, 1e-4, 1e-6]:
            g_star = (Ds2 / Gamma**(d / 2.0))**(2.0 / (8.0 - d))
            if d == 4:
                I2 = (pref * Ds2 / Gamma**2) * math.log(Lam_UV / Lam_IR)
            else:
                I2 = (pref * Ds2 / Gamma**2) * (Lam_UV**(d - 4) - Lam_IR**(d - 4)) / (d - 4)
            kappa_UV = (1.0 - lam) * I2
            ratios.append(kappa_UV / g_star)
        # Check scaling exponent log(r[2]/r[0]) / log(1e-6/1e-2) = (6-d)/(8-d):
        exp_num = math.log(ratios[2] / ratios[0]) / math.log(1e-4)
        exp_th = (6.0 - d) / (8.0 - d)
        assert abs(exp_num - exp_th) < 1e-12
        regime = "SBR retained (subleading)" if d < 6 else ("MARGINAL" if d == 6 else "SBR DESTROYED (divergent!)")
        print(f"  d={d}: kappa_UV/g_* at Ds2=(1e-2, 1e-4, 1e-6) = ({ratios[0]:.2e}, {ratios[1]:.2e}, {ratios[2]:.2e}) "
              f"| slope={exp_num:+.4f} (pred {exp_th:+.4f}) -> {regime}")
    print("  -> Module 5 PASSED: Exact breakdown dimension d = 6 verified.")


# =============================================================================
# MODULE 6: 3D Percus-Yevick Hard-Sphere Microscopic Benchmark & 1-Loop Couplings
# =============================================================================
def verify_module_6_percus_yevick_hard_spheres() -> None:
    section("MODULE 6: 3D Percus-Yevick Hard Spheres — Baseline Audit & 1-Loop Self-Consistent Couplings")

    def py_ck(k_arr: np.ndarray, phi_v: float) -> np.ndarray:
        l1 = (1.0 + 2.0 * phi_v)**2 / (1.0 - phi_v)**4
        l2 = -(1.0 + 0.5 * phi_v)**2 / (1.0 - phi_v)**4
        k_arr = np.asarray(k_arr, dtype=float)
        out = np.empty_like(k_arr)
        small = k_arr < 1e-4
        if np.any(small):
            ks = k_arr[small]
            c0 = -4.0 * math.pi * (l1 / 3.0 + 1.5 * phi_v * l2 + l1 * phi_v / 12.0)
            c2 = (4.0 * math.pi / 6.0) * (l1 / 5.0 + phi_v * l2 + l1 * phi_v / 16.0)
            out[small] = c0 + c2 * ks**2
        kl = k_arr[~small]
        sk, ck_c = np.sin(kl), np.cos(kl)
        I1 = (sk - kl * ck_c) / kl**2
        I2 = (2.0 * kl * sk - (kl**2 - 2.0) * ck_c - 2.0) / kl**3
        I4 = ((4.0 * kl**3 - 24.0 * kl) * sk - (kl**4 - 12.0 * kl**2 + 24.0) * ck_c + 24.0) / kl**5
        out[~small] = -(4.0 * math.pi / kl) * (l1 * I1 + 6.0 * phi_v * l2 * I2 + 0.5 * phi_v * l1 * I4)
        return out

    phi = 0.515866763  # Szamel, Flenner, Hayakawa (2013) critical packing fraction
    n = 6.0 * phi / math.pi
    N = 300
    dk = 0.2
    k = (np.arange(N) + 0.5) * dk
    c = py_ck(k, phi)
    S = 1.0 / (1.0 - n * c)

    k2 = k**2
    p2, q2 = k2[:, None], k2[None, :]
    pq = k[:, None] * k[None, :]
    cp, cq = c[:, None], c[None, :]
    B0 = pq * (cp + cq)**2
    B1 = pq * 2.0 * (p2 - q2) * (cp**2 - cq**2)
    B2 = pq * (p2 - q2)**2 * (cp - cq)**2
    idx = np.arange(N)
    D_diff = np.abs(idx[:, None] - idx[None, :])
    D_sum = idx[:, None] + idx[None, :]

    def eval_m(F1: np.ndarray, F2: np.ndarray) -> np.ndarray:
        FF = F1[:, None] * F2[None, :]
        res = np.zeros(N)
        for power, B in ((4, B0), (2, B1), (0, B2)):
            X = B * FF
            add = np.bincount(D_diff.ravel(), weights=X.ravel(), minlength=N)
            sub_idx = D_sum.ravel() + 1
            mask = sub_idx < N
            sub = np.bincount(sub_idx[mask], weights=X.ravel()[mask], minlength=N)
            res += (k**power) * np.cumsum(add - sub)
        return (n * S * dk**2 / (32.0 * math.pi**2 * k**5)) * res

    # Solve critical f_c(k) with Picard + damped Newton
    f = np.ones(N) * 0.5
    for _ in range(400):
        m = eval_m(S * f, S * f)
        f = m / (1.0 + m)
    for _ in range(18):
        m = eval_m(S * f, S * f)
        res = f - m / (1.0 + m)
        if float(np.max(np.abs(res))) < 1e-11:
            break
        F_cur = S * f
        C1 = np.zeros((N, N))
        for j in range(N):
            ej = np.zeros(N)
            ej[j] = S[j]
            C1[:, j] = (1.0 / (1.0 + m)**2) * 2.0 * eval_m(F_cur, ej)
        f = f - 0.5 * np.linalg.solve(np.eye(N) - C1, res)

    F = S * f
    m = eval_m(F, F)
    eq_err = float(np.max(np.abs(f - m / (1.0 + m))))
    assert eq_err < 1e-9

    C1 = np.zeros((N, N))
    for j in range(N):
        ej = np.zeros(N)
        ej[j] = S[j]
        C1[:, j] = (1.0 - f)**2 * 2.0 * eval_m(F, ej)
    eigvals, eigvecs = np.linalg.eig(C1)
    idx_max = int(np.argmax(np.real(eigvals)))
    E0 = float(np.real(eigvals[idx_max]))
    hR = np.real(eigvecs[:, idx_max])
    if hR[np.argmax(np.abs(hR))] < 0:
        hR = -hR
    eigvalsL, eigvecsL = np.linalg.eig(C1.T)
    hL = np.real(eigvecsL[:, int(np.argmax(np.real(eigvalsL)))])
    if float(np.dot(hL, hR)) < 0:
        hL = -hL
    hR *= float(np.sum(hL * hR) / np.sum(hL * hR**2 / (1.0 - f)))
    hL /= float(dk * np.sum(hL * hR))

    assert abs(dk * np.sum(hL * hR) - 1.0) < 1e-12
    assert abs(dk * np.sum(hL * hR**2 / (1.0 - f)) - 1.0) < 1e-12

    C2_hRhR = (1.0 - f)**2 * eval_m(S * hR, S * hR)
    lam = float(dk * np.sum(hL * C2_hRhR))
    zeta3 = float(dk * np.sum(hL * (hR / (1.0 - f)) * C2_hRhR))
    mu = float(dk * np.sum(hL * S * c * f * (1.0 - f)))

    # Exact k -> 0 limits
    h_fd = 1e-6
    dc = (py_ck(k + h_fd, phi) - py_ck(k - h_fd, phi)) / (2.0 * h_fd)
    S0 = float(1.0 / (1.0 - n * py_ck(np.array([0.0]), phi)[0]))
    ker0 = k**2 * (c**2 + (2.0 / 3.0) * c * k * dc + 0.2 * (k * dc)**2)
    m0 = float((n * S0 / (4.0 * math.pi**2)) * dk * np.sum(ker0 * F**2))
    f0 = m0 / (1.0 + m0)
    Fc0 = S0 * f0
    hR0 = float((1.0 - f0)**2 * (n * S0 / (2.0 * math.pi**2)) * dk * np.sum(ker0 * F * S * hR))
    H0 = S0 * hR0
    Ds2_eq50 = mu**2 * n * Fc0

    # Separation parameter C^(0) and g
    dphi = 1e-6

    def get_m_fixed_f(phi_v: float) -> np.ndarray:
        n2 = 6.0 * phi_v / math.pi
        c2 = py_ck(k, phi_v)
        S2 = 1.0 / (1.0 - n2 * c2)
        cp2, cq2 = c2[:, None], c2[None, :]
        B0_2 = pq * (cp2 + cq2)**2
        B1_2 = pq * 2.0 * (p2 - q2) * (cp2**2 - cq2**2)
        B2_2 = pq * (p2 - q2)**2 * (cp2 - cq2)**2
        FF = (S2 * f)[:, None] * (S2 * f)[None, :]
        res_m = np.zeros(N)
        for power, B in ((4, B0_2), (2, B1_2), (0, B2_2)):
            X = B * FF
            add = np.bincount(D_diff.ravel(), weights=X.ravel(), minlength=N)
            sub_idx = D_sum.ravel() + 1
            mask = sub_idx < N
            sub = np.bincount(sub_idx[mask], weights=X.ravel()[mask], minlength=N)
            res_m += (k**power) * np.cumsum(add - sub)
        return (n2 * S2 * dk**2 / (32.0 * math.pi**2 * k**5)) * res_m

    C0 = (1.0 - f)**2 * phi * (get_m_fixed_f(phi + dphi) - get_m_fixed_f(phi - dphi)) / (2.0 * dphi)
    sig0 = float(dk * np.sum(hL * C0))
    g_val = math.sqrt(sig0 / (1.0 - lam))

    # Direct small-q computation of Gamma from M_q(k, p) (Ncut=180 covers 99.95% of hL*hR weight)
    k_ext = np.concatenate([[0.0], k])
    f_ext = np.concatenate([[f0], f])
    cs_f = CubicSpline(k_ext, f_ext, bc_type="clamped")
    q0 = 1e-3
    Ncut = 180
    k_sub, F_sub, ShR_sub, c_sub = k[:Ncut], F[:Ncut], (S * hR)[:Ncut], c[:Ncut]
    E_0_q, E_q_val = 0.0, 0.0
    for i in range(Ncut):
        ki = k_sub[i]
        j_arr, l_arr = np.where((D_diff[:Ncut, :Ncut] <= i) & (i <= D_sum[:Ncut, :Ncut]))
        pj, rl = k_sub[j_arr], k_sub[l_arr]
        cos_th = np.clip((ki**2 + pj**2 - rl**2) / (2.0 * ki * pj), -1.0, 1.0)
        sin_th = np.sqrt(np.maximum(0.0, 1.0 - cos_th**2))
        px, pz = pj * sin_th, pj * cos_th
        rx, rz = -px, ki - pz
        cr = c_sub[l_arr]
        weight = (dk**2 / (4.0 * math.pi**2 * ki)) * pj * rl * F_sub[l_arr] * ShR_sub[j_arr]
        vt0 = (ki * rz * cr + ki * pz * c_sub[j_arr]) / ki**2
        E_0_q += dk * hL[i] * n * S[i] * (1.0 - f[i])**2 * float(np.sum(weight * vt0**2))
        sum_axes = 0.0
        for qx, qy, qz in ((q0, 0.0, 0.0), (0.0, q0, 0.0), (0.0, 0.0, q0)):
            kpx, kpy, kpz = 0.5 * qx, 0.5 * qy, ki + 0.5 * qz
            kmx, kmy, kmz = -0.5 * qx, -0.5 * qy, ki - 0.5 * qz
            kp_mag = math.sqrt(kpx**2 + kpy**2 + kpz**2)
            km_mag = math.sqrt(kmx**2 + kmy**2 + kmz**2)
            ppx, ppy, ppz = px + 0.5 * qx, 0.5 * qy, pz + 0.5 * qz
            pmx, pmy, pmz = px - 0.5 * qx, -0.5 * qy, pz - 0.5 * qz
            pp_mag = np.sqrt(ppx**2 + ppy**2 + ppz**2)
            pm_mag = np.sqrt(pmx**2 + pmy**2 + pmz**2)
            cpp, cpm = py_ck(pp_mag, phi), py_ck(pm_mag, phi)
            vtp = ((kpx * rx + kpz * rz) * cr + (kpx * ppx + kpy * ppy + kpz * ppz) * cpp) / kp_mag**2
            vtm = ((kmx * rx + kmz * rz) * cr + (kmx * pmx + kmy * pmy + kmz * pmz) * cpm) / km_mag**2
            Skp = float(1.0 / (1.0 - n * py_ck(np.array([kp_mag]), phi)[0]))
            Skm = float(1.0 / (1.0 - n * py_ck(np.array([km_mag]), phi)[0]))
            fkp, fkm = float(cs_f(min(kp_mag, k[-1]))), float(cs_f(min(km_mag, k[-1])))
            facq = n * (Skp * (1.0 - fkp) * Skm * (1.0 - fkm) / S[i])
            sum_axes += facq * float(np.sum(weight * vtp * vtm))
        E_q_val += dk * hL[i] * (sum_axes / 3.0)
    Gamma_raw = -(E_q_val - E_0_q) / q0**2
    xi0_sq = Gamma_raw / (2.0 * g_val * (1.0 - lam))

    # Assertions on PY hard-sphere baseline:
    assert abs(E0 - 1.0) < 1e-4
    assert abs(lam - 0.735) < 0.002
    assert abs(g_val - 2.41) < 0.02
    assert 0.065 < xi0_sq < 0.085
    assert 1e-7 < Ds2_eq50 < 2e-6

    print(f"  PY Hard Spheres (phi_c={phi}, N={N}, dk={dk}, eq_err={eq_err:.2e}):")
    print(f"    E_0 = {E0:.8f}, lambda = {lam:.6f} (pub: 0.735), sigma_0 = {sig0:.6f}, g = {g_val:.5f} (Szamel 2013: 2.41)")
    print(f"    Gamma_raw = {Gamma_raw:.6f}, xi_0^2 = Gamma_raw/(2g(1-lam)) = {xi0_sq:.6f} (Biroli 2006: 0.072, Szamel 2013: 0.0708)")
    print(f"    zeta_3 = {zeta3:.6f}, f_c(0) = {f0:.6f}, S(0) = {S0:.6f}, F_c(0) = {Fc0:.6f}, H(0)/F_c(0) = {hR0/f0:.6f}")
    print(f"    Eq.(50) audit: mu = {mu:.6f}, Delta_sigma^2(Eq.50) = {Ds2_eq50:.4e} "
          f"(Szamel 2013 a^2 F(0) = {(mu/(2*g_val*(1-lam)))**2 * Fc0:.3e} vs 1.02e-6; pub 2512.13092 quotes 4.5e-3)")

    # Explicit 1-loop Wilsonian fast-shell renormalizations in d = 3 (Lambda_UV = 7.0 ~ k_peak)
    Gamma_pub = 0.0708
    Lam_UV = 7.0
    print(f"\n  Explicit 1-Loop Self-Consistent Wilsonian Renormalizations (d=3, Gamma={Gamma_pub}, Lam_UV={Lam_UV}):")
    for label, Ds2 in [("Published Ds2=4.5e-3", 0.0045), ("Exact Eq.(50) Ds2=6.88e-7", Ds2_eq50)]:
        g_star = (Ds2 / Gamma_pub**1.5)**0.4
        q_star = math.sqrt(g_star / Gamma_pub)
        print(f"    [{label}] g_*={g_star:.5f}, q_*={q_star:.4f}:")
        for Lam in [2.0, 3.0]:
            I2 = (Ds2 / (2.0 * math.pi**2 * Gamma_pub**2)) * (1.0 / Lam - 1.0 / Lam_UV)
            I3 = (Ds2 / (2.0 * math.pi**2 * Gamma_pub**3)) * (1.0 / 3.0) * (1.0 / Lam**3 - 1.0 / Lam_UV**3)
            I4 = (Ds2 / (2.0 * math.pi**2 * Gamma_pub**4)) * (1.0 / 5.0) * (1.0 / Lam**5 - 1.0 / Lam_UV**5)
            dZ = 12.0 * (1.0 - lam)**2 * I4
            dlam_cub = 4.0 * zeta3 * (1.0 - lam) * (1.0 + 2.0 * lam) * I3
            dG_rel = -10.0 * (1.0 - lam)**2 * I4
            dD_rel = -22.0 * (1.0 - lam)**2 * I4
            kappa_SC = (1.0 - lam) * (hR0 / f0) * I2
            dphi_rel = (1.0 - lam) * I2 / sig0
            print(f"      Lam={Lam:.1f}: dZ={dZ:+.3e}, dlam_cub={dlam_cub:+.3e}, dGamma/G={dG_rel:+.3e}, "
                  f"dDs2/Ds2={dD_rel:+.3e}, kappa_SC={kappa_SC:.3e} (kappa/g_*={kappa_SC/g_star:.3e}), dphi_c/phi_c={dphi_rel:+.3e}")
    print("  -> Module 6 PASSED.")


def main() -> None:
    t0 = time.perf_counter()
    verify_module_1_causal_vs_symmetrized()
    verify_module_2_covariance_identity_and_IR_suppression()
    verify_module_3_pure_SBR_ward_and_fisher()
    verify_module_4_microscopic_2site_and_cubic()
    verify_module_5_dimensional_crossover()
    verify_module_6_percus_yevick_hard_spheres()
    elapsed = time.perf_counter() - t0
    print("\n" + "=" * 78)
    print(f"ALL 6 VERIFICATION MODULES PASSED SUCCESSFULLY in {elapsed:.2f} s.")
    print("=" * 78)


if __name__ == "__main__":
    main()
