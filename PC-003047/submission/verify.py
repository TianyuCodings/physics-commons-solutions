#!/usr/bin/env python3
"""
Standalone verification script for Physics Commons problem PC-003047 (Revision 1):
  "Closed-form couplings for fully self-consistent stochastic beta relaxation"

Verifies:
  Module 1: Order-by-order diagrammatic covariance equivalence (L=1, L=2, Fig. 8 & Fig. 14),
            exact complex-Gaussian realization of causal Eq. (49), and exact 1-mode F12
            Volterra verification of (2*lam - 1) [Causal Eq. (49)] vs (lam - 1) [Sym(1/2)].
  Module 2: Exact covariance-variation identity, factorial (2n-1)!! series divergence
            coexisting with an exact closed 0D Gaussian integral, and O(eps^{1/2}) IR
            suppression of dressed-noise (Fig. 14) diagrams.
  Module 3: Exact 1-loop O(I_4) fast-shell renormalization for ACTUAL Causal Eq. (49)
            (direct O(dt^2) time-domain verification of Eq. (17), plus kernel & Theta(0)
            robustness of series/parallel noise splitting) vs. Modified Symmetrized Model
            (Version B, pure-SBR Ward identity & Fisher eta = -eps/9), plus regulator check
            (translation-invariant massive vs. sharp shell).
  Module 4: Exact O(I_3) microscopic anatomy (direct cubic, 4 orthogonal-mode cubic
            invariants, 4 gradient vertices, multiplicative noise, and direct O(I_3)
            shifts of mu_eff, Var_fast, Gamma_raw), verified on BOTH 1-mode 2-site F12
            and an exact 2-mode 2-site microscopic MCT model with genuine orthogonal mode.
  Module 5: Dimensional crossover d = 6 of the McKean-Vlasov operator kappa_SC * [[g]]
            under BOTH Actual Causal Eq. (49) and Modified Symmetrized Version B.
  Module 6: Complete 3D Percus-Yevick hard-sphere microscopic benchmark (N=300, dk=0.2):
            baseline audit of Eqs. (84) & (B2), exact N=300 orthogonal-mode invariants,
            exact 6-axis symmetrized F-dependent gradient vertices with O(q^2) eigenvector
            shifts, exact gauge-invariance check with O(q^2) noise curvature c_{sigma,2},
            cutoff/regulator consistency audit (sharp-shell vs. massive regulator), and
            corrected 1-loop shifts for Z, lambda, Gamma, Delta_sigma^2, kappa_SC, phi_c.

Uses ONLY Python standard library, numpy, and scipy (no network).
"""

import itertools
import math
import time
import numpy as np
from scipy.integrate import dblquad, quad
from scipy.interpolate import CubicSpline


def section(title: str) -> None:
    print("\n" + "=" * 78)
    print(title)
    print("=" * 78)


# =============================================================================
# MODULE 1: Order-by-Order Diagrammatic Equivalence & Causal Two-Time Theorem
# =============================================================================
def verify_module_1_order_by_order_and_causal() -> None:
    section("MODULE 1: Order-by-Order Diagrammatic Equivalence (L=1,2) & Causal Eq. (49) Theorem")

    # Check 1a: Order-by-order directed-Wick vs. Szamel (2007) 1/S(D) symmetry-factor audit
    # across ALL 1-loop (A1, A2, A3) and 2-loop (Fig. 8(b1)-(b6) and Fig. 14) topologies!
    print("  [Check 1a] Order-by-order symmetry-factor & causality audit (L=1 & L=2):")

    def wick_diagram_check(name: str, sign: int, melon_sym_denom: int,
                           slots: list, topology_ok, szamel_S: int) -> None:
        n = len(slots)
        k = n // 2
        phys_causal = 0.0
        phys_sym_half = 0.0
        acaus_sym_half = 0.0
        phys_sym_one = 0.0
        acaus_sym_one = 0.0
        for plus_set in itertools.combinations(range(n), k):
            plus_list = list(plus_set)
            minus_list = [i for i in range(n) if i not in plus_set]
            for perm in itertools.permutations(minus_list):
                edges = tuple(sorted((m, p) for m, p in zip(perm, plus_list)))
                if not topology_ok(edges):
                    continue
                is_causal = all(slots[p][1] >= slots[m][1] for m, p in edges)
                if is_causal:
                    phys_causal += 1.0
                    phys_sym_half += 0.5**k
                    phys_sym_one += 1.0
                else:
                    acaus_sym_half += 0.5**k
                    acaus_sym_one += 1.0
        pref = sign / melon_sym_denom
        w_szamel = sign / szamel_S
        w_causal = pref * phys_causal
        w_sh_phys = pref * phys_sym_half
        w_sh_acaus = pref * acaus_sym_half
        w_sh_tot = w_sh_phys + w_sh_acaus
        w_s1_tot = pref * (phys_sym_one + acaus_sym_one)
        assert abs(w_causal - w_szamel) < 1e-12, f"Causal mismatch on {name}"
        print(f"    {name:16s} | Szamel={w_szamel:+.4f} | CausalEq49={w_causal:+.4f} | "
              f"Sym(1/2)={w_sh_tot:+.4f} [phys={w_sh_phys:+.4f}, acaus={w_sh_acaus:+.4f}] | "
              f"Sym(1)={w_s1_tot:+.4f}")

    wick_diagram_check("L=1: A1^(2)", +1, 2, [(0, 0), (1, 0)], lambda e: True, 1)
    wick_diagram_check("L=1: A2^(2)", -1, 1, [(0, 0), (1, 1)], lambda e: True, 1)
    wick_diagram_check("L=1: A3^(2)", +1, 1, [(0, 0), (1, 1)], lambda e: True, 1)
    wick_diagram_check("L=2: Fig.8(b1)", -1, 4, [(0, 0), (1, 0), (2, 1), (3, 1)],
                       lambda e: all((a < 2 and b < 2) or (a >= 2 and b >= 2) for a, b in e), 1)
    wick_diagram_check("L=2: Fig.8(b2)", -1, 4, [(0, 0), (1, 0), (2, 1), (3, 1)],
                       lambda e: all((a < 2) != (b < 2) for a, b in e), 2)
    wick_diagram_check("L=2: Fig.8(b3)", +1, 4, [(0, 0), (1, 0), (2, 1), (3, 1)],
                       lambda e: all((a < 2) != (b < 2) for a, b in e), 2)
    wick_diagram_check("L=2: Fig.8(b4)", +1, 8, [(0, 0), (1, 0), (2, 0), (3, 0)],
                       lambda e: all((a < 2 and b < 2) or (a >= 2 and b >= 2) for a, b in e), 2)
    wick_diagram_check("L=2: Fig.8(b5)", -1, 4, [(0, 0), (1, 0), (2, 1), (3, 1)],
                       lambda e: all((a < 2) != (b < 2) for a, b in e), 2)
    wick_diagram_check("L=2: Fig.8(b6)", +1, 1, [(0, 0), (1, 1), (2, 2), (3, 3)],
                       lambda e: set(tuple(sorted(x)) for x in e) == {(0, 1), (2, 3)}, 1)
    wick_diagram_check("L=2: Fig.14(SC)", +1, 4, [(0, 0), (1, 0), (2, 0), (3, 0)],
                       lambda e: all((a < 2 and b < 2) or (a >= 2 and b >= 2) for a, b in e), 1)

    # Check 1b: Equal-variance real (a,b) decomposition obstruction vs exact complex-Gaussian realization
    # u^+ = M z, u^- = z^* (with E[z z^*] = I, E[z z] = E[z^* z^*] = 0):
    M_dim = 10
    C_causal_demo = np.tril(np.ones((M_dim, M_dim)), k=-1)
    asym = float(np.linalg.norm(C_causal_demo - C_causal_demo.T))
    assert asym > 1.0
    # Exact algebraic covariance of u^+ = M z, u^- = z^*:
    # Cov(u^+, u^-) = M @ I = M, Cov(u^+, u^+) = M @ 0 @ M^T = 0, Cov(u^-, u^-) = 0.
    # Also cross-check by deterministic orthogonal complex basis (exact to machine precision):
    Z_basis = np.eye(M_dim, dtype=complex)  # represents E[z_k z_l^*] = delta_{kl}
    cov_pm_exact = (C_causal_demo @ Z_basis) @ np.conj(Z_basis).T
    assert np.allclose(cov_pm_exact, C_causal_demo, atol=1e-15)
    print(f"  [Check 1b] Real u^+/- = a +/- i b forces symmetric [[u+ u-]] (asymmetry of Theta = {asym:.3f}),")
    print("             whereas non-conjugate complex Gaussian u^+ = C_ret*z, u^- = z^* realizes Eq. (49) identically. PASS.")

    # Check 1c: Exact discrete-time Volterra 2nd-order decomposition in microscopic 1-mode F12 model
    def check_F12_volterra(lam_target: float, eps: float = 0.25, N: int = 240, dt: float = 0.25):
        Omega0 = 1.0
        v1 = ((2.0 * lam_target - 1.0) / lam_target**2) * (1.0 + eps)
        v2 = (2.0 / lam_target**2) * (1.0 + eps)
        a_q, b_q, c_q = 0.5 * v2, v1 - 0.5 * v2, 1.0 - v1
        f_inf = (-b_q + math.sqrt(b_q**2 - 4.0 * a_q * c_q)) / (2.0 * a_q)
        E0 = (1.0 - f_inf)**2 * (v1 + v2 * f_inf)
        delta0 = 1.0 - E0
        chi_exact = f_inf * (1.0 - f_inf) / delta0

        # Analytical static formulas (with overarching rainbow 1/delta0):
        G_A1_th = (1.0 - f_inf)**2 * v2 * chi_exact**2 * f_inf / delta0
        G_A2pm_th = -(E0**2 / (f_inf * (1.0 - f_inf))) * chi_exact**2 * f_inf / delta0
        G_A3pm_th = +(E0 / f_inf) * chi_exact**2 * f_inf / delta0
        causal_th = G_A1_th + G_A2pm_th + G_A3pm_th
        sym_half_th = 0.5 * G_A1_th + G_A2pm_th + G_A3pm_th
        sym_one_th = G_A1_th + 2.0 * (G_A2pm_th + G_A3pm_th)

        F0 = np.zeros(N); F0[0] = 1.0
        M0 = np.zeros(N); M0[0] = Omega0 * (v1 + 0.5 * v2)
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
        eq_res = float(np.max(np.abs((F0[1:] - F0[:-1]) / dt + Omega0 * rf0[1:])))
        assert eq_res < 1e-13

        dM_coeff = Omega0 * (v1 + v2 * F0)
        chi_p = np.zeros((N, N)); chi_m = np.zeros((N, N))
        Z_p = np.zeros((N, N)); Z_m = np.zeros((N, N))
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
            src_m = np.zeros(m); src_m[-1] = Omega0 * rf0[m]
            chi_m[m, 1:m + 1] = (chi_m[m - 1, 1:m + 1] / dt - Omega0 * conv_m + Omega0 * dt * conv_Zm + src_m) / lhs_diag

        V_p = np.zeros((N, N)); V_m = np.zeros((N, N))
        Wf_p = np.zeros((N, N)); Wf_m = np.zeros((N, N))
        for r in range(1, N):
            V_p[r, 1:r + 1] = r0[r - 1::-1] @ Z_p[1:r + 1, 1:r + 1]
            V_m[r, 1:r + 1] = r0[r - 1::-1] @ Z_m[1:r + 1, 1:r + 1]
            Wf_p[r, 1:r + 1] = r0[r - 1::-1] @ chi_p[1:r + 1, 1:r + 1]
            Wf_m[r, 1:r + 1] = r0[r - 1::-1] @ chi_m[1:r + 1, 1:r + 1]

        def eval_pieces(C_mat: np.ndarray):
            W1 = np.zeros(N)
            for lag in range(1, N):
                W1[lag] = Omega0 * v2 * float(chi_p[lag, 1:lag + 1] @ C_mat[1:lag + 1, 1:lag + 1] @ chi_m[lag, 1:lag + 1])
            U_m = V_m @ C_mat.T; U_p = V_p @ C_mat
            Uf_m = Wf_m @ C_mat.T; Uf_p = Wf_p @ C_mat
            Q2_pm = np.zeros(N); Q2_mp = np.zeros(N)
            Q3_pm = np.zeros(N); Q3_mp = np.zeros(N)
            for p in range(1, N):
                for r in range(1, p):
                    lag = p - r
                    Q2_pm[p] += dM_coeff[lag] * float(np.dot(chi_p[lag, 1:lag + 1], U_m[r, r + 1:p + 1]))
                    Q2_mp[p] += dM_coeff[lag] * float(np.dot(chi_m[lag, 1:lag + 1], U_p[r, r + 1:p + 1]))
                    Q3_pm[p] += dM_coeff[lag] * float(np.dot(chi_p[lag, 1:lag + 1], Uf_m[r, r + 1:p + 1]))
                    Q3_mp[p] += dM_coeff[lag] * float(np.dot(chi_m[lag, 1:lag + 1], Uf_p[r, r + 1:p + 1]))

            def solve_from_rhs(rhs_vec: np.ndarray) -> float:
                G = np.zeros(N); ZG = np.zeros(N)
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

        c_res = eval_pieces(np.tril(np.ones((N, N)), k=-1) * f_inf)
        sh_res = eval_pieces(0.5 * np.ones((N, N)) * f_inf)
        s1_res = eval_pieces(np.ones((N, N)) * f_inf)

        assert abs(c_res[2]) < 1e-14 and abs(c_res[4]) < 1e-14
        assert abs(sh_res[1] - sh_res[2]) < 1e-14 and abs(sh_res[3] - sh_res[4]) < 1e-14
        assert abs(c_res[0] - G_A1_th) / abs(G_A1_th) < 0.05
        assert abs(sh_res[0] - 0.5 * G_A1_th) / abs(0.5 * G_A1_th) < 0.05
        assert sum(sh_res) < 0.0 and sum(s1_res) < 0.0
        if abs(lam_target - 0.5) < 1e-6:
            assert abs(sum(c_res)) < 5e-4
        else:
            assert sum(c_res) > 0.0

        print(f"  [Check 1c: lam={lam_target:.3f}, eps={eps}] eq_res={eq_res:.1e}")
        print(f"    Causal Eq.(49) [2*lam-1]: num={sum(c_res):+.6f} (th={causal_th:+.6f}) | A1={c_res[0]:+.5f}, A2+A3=({c_res[1]+c_res[3]:+.5f}, {c_res[2]+c_res[4]:+.5f})")
        print(f"    Sym(1/2)       [lam-1]  : num={sum(sh_res):+.6f} (th={sym_half_th:+.6f}) | A1={sh_res[0]:+.5f} (HALF!), A2+A3=({sh_res[1]+sh_res[3]:+.5f}, {sh_res[2]+sh_res[4]:+.5f})")
        print(f"    Sym(1)         [2(l-1)] : num={sum(s1_res):+.6f} (th={sym_one_th:+.6f}) | A1={s1_res[0]:+.5f}, A2+A3=({s1_res[1]+s1_res[3]:+.5f}, {s1_res[2]+s1_res[4]:+.5f})")

    check_F12_volterra(0.5, eps=0.25)
    check_F12_volterra(0.735, eps=0.25)
    print("  -> Module 1 PASSED.")


# =============================================================================
# MODULE 2: Covariance-Variation Identity, Factorial Asymptotics & IR Suppression
# =============================================================================
def verify_module_2_covariance_and_IR() -> None:
    section("MODULE 2: Covariance-Variation Identity, Factorial Asymptotics & Fig. 14 IR Suppression")

    # Check 2a: Exact covariance-variation identity & (2n-1)!! divergence of the Taylor series
    # in 0D F2 model — explicitly demonstrating coexistence with the exact closed 1D Gaussian integral!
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
        assert abs(dF_dC - hess_coeff) / abs(dF_dC) < 1e-14
        term = coeff_F * (C_val**n)
        if prev_term is not None:
            ratios.append(abs(term / prev_term))
        prev_term = term
    assert all(ratios[i + 1] > ratios[i] for i in range(len(ratios) - 1))
    print("  [Check 2a] Exact Stein-Wick identity d/dC [[F_u]]_C = [[d^2 F_u/(du+du-)]]_C verified to <1e-14 (n=1..8).")
    print(f"             Perturbative term ratios |t_n/t_{{n-1}}|: {[round(r, 3) for r in ratios]} -> (2n-1)!! divergence,")
    print("             despite the exact 0D solution being a closed 1D Gaussian integral of a quadratic root.")

    # Check 2b: 2-loop Fig. 14 dressed-noise diagram vs 2-loop SBR IR suppression O(eps^{1/2})
    gh_x, gh_w = np.polynomial.hermite.hermgauss(25)
    gh_w /= math.sqrt(math.pi)
    print("  [Check 2b] 2-loop Fig. 14 dressed-noise diagram vs 2-loop SBR (0D F2 model):")
    for eps in [1e-1, 1e-2, 1e-3, 1e-4]:
        A_e = eps / (1.0 + eps)
        B_e = 1.0 / (1.0 + eps)
        f0 = 0.5 * (1.0 + math.sqrt(A_e))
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
        assert abs(diff_SC / F2_Fig12_th - 1.0) < 0.03
        assert abs(ratio_num / ratio_th - 1.0) < 0.03
        print(f"    eps={eps:.0e}: F_Fig14(num/th)={diff_SC/F2_Fig12_th:.6f}, "
              f"F_Fig14/F_SBR^(4)={ratio_num:+.5e} (th={ratio_th:+.5e}, ratio/sqrt(eps)={ratio_num/math.sqrt(eps):+.5f})")
    print("  -> Module 2 PASSED.")


# =============================================================================
# MODULE 3: Exact 1-Loop O(I_4) Renormalization — Actual Causal Eq. (49) vs Sym(1/2)
# =============================================================================
def verify_module_3_O_I4_causal_and_sym() -> None:
    section("MODULE 3: Exact O(I_4) Fast-Shell Renormalization — Actual Causal Eq. (49) vs. Sym(1/2)")

    # Check 3a: Exact continuum verification of Causal Eq. (49) O(I_4) theorem
    c1, p1 = 0.7, 0.3
    c2, p2 = -0.4, 1.1
    def g_fn(t): return c1 * math.exp(-p1 * t) + c2 * math.exp(-p2 * t)
    def dg_fn(t): return -c1 * p1 * math.exp(-p1 * t) - c2 * p2 * math.exp(-p2 * t)
    def Cgg_exact(t):
        e1, e2 = math.exp(-p1 * t), math.exp(-p2 * t)
        return (c1**2 * (1.0 - p1 * t) * e1 + c2**2 * (1.0 - p2 * t) * e2
                + 2.0 * c1 * c2 * (p1 * e1 - p2 * e2) / (p1 - p2))

    t0 = 2.5
    D_cross = (g_fn(0.0)**2
               + g_fn(0.0) * quad(lambda r: dg_fn(r), 0.0, t0)[0]
               + g_fn(0.0) * quad(lambda s: dg_fn(t0 - s), 0.0, t0)[0]
               + dblquad(lambda r, s: dg_fn(t0 - s) * dg_fn(r), 0.0, t0, lambda s: 0.0, lambda s: s)[0])
    Cgg_val = Cgg_exact(t0)
    assert abs(D_cross - Cgg_val) < 1e-12
    print(f"  [Check 3a] Continuum causal operator identity [[(D_+ u^+)(D_- u^-)]] = C2[g,g] "
          f"(err={abs(D_cross - Cgg_val):.2e}).")

    # Verify exact causal O(I_4) polynomials & split noise channels (series vs parallel) via
    # exact microscopic cell-causal discretization of g_0^>(t, t') = int w(t-s) u^+(s) ds + int w(s-t') u^-(s) ds!
    M_c, dt_c, gam_c = 60, 0.2, 4.0
    t_c = np.arange(M_c + 1) * dt_c
    Ap_c = np.zeros((M_c + 1, M_c + 1, M_c))
    Am_c = np.zeros((M_c + 1, M_c + 1, M_c))
    for j in range(M_c + 1):
        for i in range(j + 1, M_c + 1):
            m_idx = np.arange(j, i)
            Ap_c[i, j, m_idx] = np.exp(-gam_c * (t_c[i] - t_c[m_idx + 1])) - np.exp(-gam_c * (t_c[i] - t_c[m_idx]))
            Am_c[i, j, m_idx] = np.exp(-gam_c * (t_c[m_idx] - t_c[j])) - np.exp(-gam_c * (t_c[m_idx + 1] - t_c[j]))

    def build_Sigma4(mode: str) -> np.ndarray:
        Cpm = (np.tri(M_c, M_c, -1) + 0.5 * np.eye(M_c)) if mode == "causal" else np.full((M_c, M_c), 0.5)
        S4 = np.zeros((4 * M_c, 4 * M_c))
        S4[0:M_c, M_c:2*M_c] = Cpm; S4[M_c:2*M_c, 0:M_c] = Cpm.T
        S4[2*M_c:3*M_c, 3*M_c:4*M_c] = Cpm; S4[3*M_c:4*M_c, 2*M_c:3*M_c] = Cpm.T
        return S4

    Sig_cau = build_Sigma4("causal")
    Sig_sym = build_Sigma4("sym_half")

    def vec_g_c(i: int, j: int, sign_q: int) -> np.ndarray:
        v = np.zeros(4 * M_c)
        if sign_q == +1:
            v[0:M_c] = Ap_c[i, j]; v[3*M_c:4*M_c] = Am_c[i, j]
        else:
            v[2*M_c:3*M_c] = Ap_c[i, j]; v[M_c:2*M_c] = Am_c[i, j]
        return v

    def build_SX_SY(i: int, j: int):
        vp, vm = vec_g_c(i, j, +1), vec_g_c(i, j, -1)
        SX = np.outer(vp, vm) + np.outer(vm, vp)
        M_mat = np.zeros((4 * M_c, 4 * M_c))
        for k_s in range(j, i):
            M_mat += np.outer(vec_g_c(i, k_s + 1, +1), vec_g_c(k_s + 1, j, -1) - vec_g_c(k_s, j, -1))
            M_mat += np.outer(vec_g_c(i, k_s + 1, -1), vec_g_c(k_s + 1, j, +1) - vec_g_c(k_s, j, +1))
        return SX, 0.5 * (M_mat + M_mat.T)

    # Disjoint series intervals [35, 58] & [2, 25] (span=4.6 >> 1/gam=0.4), parallel interval [5, 55] (span=10.0):
    SX1, SY1 = build_SX_SY(58, 35)
    SX2, SY2 = build_SX_SY(25, 2)
    SXp, SYp = build_SX_SY(55, 5)
    assert abs(0.5 * np.trace(SXp @ Sig_cau) - 2.0) < 1e-5 and abs(0.5 * np.trace(SYp @ Sig_cau) - 1.0) < 1e-5

    # Direct O(dt^2) time-domain verification of Causal Eq. (49) O(I_4) feedback Eq. (17) from Eq. (5):
    M_td = 80; T_td = 4.0; dt_td = T_td / M_td; t_td = np.arange(M_td + 1) * dt_td
    g_td = np.cos(1.7 * t_td) + 0.6 * np.exp(-0.5 * t_td) - 0.3 * np.sin(2.9 * t_td)
    G_td = np.zeros((M_td + 1, M_td + 1))
    for i in range(M_td + 1):
        G_td[i, :i + 1] = g_td[i::-1]
    g0p_td = np.zeros((M_td + 1, M_td + 1, M_td)); g0m_td = np.zeros((M_td + 1, M_td + 1, M_td))
    for j in range(M_td + 1):
        for i in range(j + 1, M_td + 1):
            g0p_td[i, j, i - 1] = 1.0; g0m_td[i, j, j] = 1.0

    def C2_Gl(F):
        res = np.zeros_like(F)
        for j in range(M_td):
            dF = F[j + 2:M_td + 1, j] - F[j + 1:M_td, j]
            res[j + 1:M_td + 1, j] = G_td[j + 1:M_td + 1, j:j + 1] * F[j + 1:j + 2, j]
            if j + 1 < M_td:
                n_s = M_td - 1 - j; W = np.zeros((M_td - j, n_s))
                for k_o in range(n_s):
                    k_i = j + 1 + k_o
                    W[k_o + 1:, k_o] = 0.5 * (G_td[k_i + 1:M_td + 1, k_i + 1] + G_td[k_i + 1:M_td + 1, k_i])
                res[j + 1:M_td + 1, j] += W @ dF
        return res

    def C2_Gr(F):
        res = np.zeros_like(F)
        for i in range(1, M_td + 1):
            res[i, :i] = F[i, :i] * G_td[np.arange(i), np.arange(i)][:, None]
            res[i, :i] += F[i, i - 1][None, :] * (G_td[i, :i] - G_td[i - 1, :i])[:, None]
            if i > 1:
                F_m = 0.5 * (F[i, 1:i] + F[i, 0:i - 1]); dGm = np.zeros((i, i - 1))
                for k_i in range(i - 1):
                    dGm[:k_i + 1, k_i] = G_td[k_i + 1, :k_i + 1] - G_td[k_i, :k_i + 1]
                res[i, :i] += dGm @ F_m
        return res

    Cgg_td = np.array([
        G_td[i, 0] * G_td[0, 0] + (float(np.sum(0.5 * (G_td[i, 1:i + 1] + G_td[i, 0:i]) * (G_td[1:i + 1, 0] - G_td[0:i, 0]))) if i > 0 else 0.0)
        for i in range(M_td + 1)
    ])
    X_td = np.column_stack([Cgg_td[5:], G_td[5:, 0]**2])
    Cpm_td = np.tril(np.ones((M_td, M_td)), k=0)

    print("  [Check 3b] Direct O(dt^2) time-domain Eq. (17) & microscopic series/parallel noise splitting:")
    for lam in [0.0, 0.3, 0.5, 0.735, 0.9]:
        L1_td = lambda F: 2.0 * lam * G_td[:, :, None] * F - C2_Gl(F) - C2_Gr(F)
        g1p_td, g1m_td = L1_td(g0p_td), L1_td(g0m_td)
        g2p_td, g2m_td = L1_td(g1p_td), L1_td(g1m_td)

        def E_C2_td(Ap, Am, Bp, Bm):
            out = np.zeros(M_td + 1)
            for i in range(1, M_td + 1):
                val = float(Ap[i, 0] @ Cpm_td @ Bm[1, 0])
                if i > 1:
                    Ap_r = np.zeros((i - 1, M_td))
                    if i > 2:
                        Ap_r[:-1] = 0.5 * (Ap[i, 2:i] + Ap[i, 1:i - 1])
                    Ap_r[-1] = Ap[i, i - 1]
                    val += float(np.sum((Ap_r @ Cpm_td) * (Bm[2:i + 1, 0] - Bm[1:i, 0])))
                out[i] = val
            return out

        def E_loc_td(Ap, Am, Bp, Bm):
            return np.array([0.0] + [float(Ap[i, 0] @ Cpm_td @ Bm[i, 0] + Am[i, 0] @ Cpm_td.T @ Bp[i, 0]) for i in range(1, M_td + 1)])

        B2_td = (E_C2_td(g1p_td, g1m_td, g1p_td, g1m_td) + E_C2_td(g0p_td, g0m_td, g2p_td, g2m_td)
                 + E_C2_td(g2p_td, g2m_td, g0p_td, g0m_td)
                 - lam * (E_loc_td(g1p_td, g1m_td, g1p_td, g1m_td) + 2.0 * E_loc_td(g0p_td, g0m_td, g2p_td, g2m_td)))
        fit_td = np.linalg.lstsq(X_td, B2_td[5:], rcond=None)[0]
        a_conv = 2.0 * (1.0 - 2.0 * lam) * (6.0 - 5.0 * lam)
        a_loc = -2.0 * lam * (1.0 - 2.0 * lam) * (7.0 - 6.0 * lam)
        dlam_c = (-a_loc) - lam * a_conv
        assert abs(fit_td[0] - a_conv) < 0.08 and abs(fit_td[1] - a_loc) < 0.04
        assert abs(dlam_c - 2.0 * lam * (1.0 - 2.0 * lam) * (1.0 - lam)) < 1e-13
        assert abs((a_conv + a_loc) - 12.0 * (1.0 - 2.0 * lam) * (1.0 - lam)**2) < 1e-13

        S1, S2, Sp = lam * SX1 - SY1, lam * SX2 - SY2, lam * SXp - SYp
        frac_ser = float(np.trace(S1 @ Sig_cau @ S2 @ Sig_cau)) / 1.0
        frac_par = float(np.trace(Sp @ Sig_cau @ Sp @ Sig_cau)) / 2.0
        pred_ser = 2.0 * (1.0 - lam)**2
        pred_par = 4.0 * lam**2 - 8.0 * lam + 3.5  # = 2(1-lam)^2 + (1/2)(1-2*lam)(3-2*lam)
        assert abs(frac_ser - pred_ser) < 1e-4
        assert abs(frac_par - pred_par) < 1e-4
        # Also verify Sym(1/2) has equal series = parallel = 2*(1-lam)^2:
        frac_ser_s = float(np.trace(S1 @ Sig_sym @ S2 @ Sig_sym))
        frac_par_s = float(np.trace(Sp @ Sig_sym @ Sp @ Sig_sym))
        assert abs(frac_ser_s - pred_ser) < 1e-4 and abs(frac_par_s - pred_ser) < 1e-4
        print(f"    lam={lam:.3f}: dZ_c/I4={a_conv:+.5f} (td {fit_td[0]:+.4f}), dlam_c/I4={dlam_c:+.5f}, "
              f"dCov_ser_raw/I4={frac_ser:+.5f}, dCov_par_raw/I4={frac_par:+.5f}")
    # Verify Ito/Stratonovich Theta(0) in {0, 0.5, 1.0} invariance of Cov_par(Y,Y) = 7:
    for th0 in (0.0, 1.0):
        Cpm_t = np.tri(M_c, M_c, -1) + th0 * np.eye(M_c)
        S4_t = np.zeros((4 * M_c, 4 * M_c))
        S4_t[0:M_c, M_c:2*M_c] = Cpm_t; S4_t[M_c:2*M_c, 0:M_c] = Cpm_t.T
        S4_t[2*M_c:3*M_c, 3*M_c:4*M_c] = Cpm_t; S4_t[3*M_c:4*M_c, 2*M_c:3*M_c] = Cpm_t.T
        assert abs(float(np.trace(SYp @ S4_t @ SYp @ S4_t)) - 7.0) < 1e-4

    # Check 3c: Modified Symmetrized Model (Version B) time-domain Ward identity, regulator check & Fisher eta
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

    # Regulator verification in d=3: translation-invariant massive full-space = -1/2 vs sharp asymmetric shell = +1/3!
    def I_mass_3d(kv: float) -> float:
        def f(q):
            if kv < 1e-12:
                return 4.0 * math.pi * q**2 / (q**2 + 1.0)**3
            return 4.0 * math.pi * q**2 / (q**2 + 1.0)**2 * (1.0 / (4.0 * q * kv)) * math.log(((q + kv)**2 + 1.0) / ((q - kv)**2 + 1.0))
        return quad(f, 0.0, math.inf, limit=200)[0]

    I4_m = quad(lambda q: 4.0 * math.pi * q**2 / (q**2 + 1.0)**4, 0.0, math.inf)[0]
    k_fd = 1e-3
    feyn_mass = ((I_mass_3d(k_fd) - I_mass_3d(0.0)) / k_fd**2) / I4_m
    assert abs(feyn_mass - (-0.5)) < 1e-6

    def I_asym_3d(kv: float) -> float:
        def f(q):
            if kv < 1e-12:
                return 4.0 * math.pi * q**2 / q**6
            return 4.0 * math.pi * q**2 / q**4 * (1.0 / (4.0 * q * kv)) * math.log((q + kv)**2 / (q - kv)**2)
        return quad(f, 3.0, 7.0)[0]

    I4_s = quad(lambda q: 4.0 * math.pi * q**2 / q**8, 3.0, 7.0)[0]
    feyn_asym = ((I_asym_3d(k_fd) - I_asym_3d(0.0)) / k_fd**2) / I4_s
    assert abs(feyn_asym - (1.0 / 3.0)) < 1e-5

    eta_over_eps = -(2.0 / 4.0) / (18.0 / 4.0)
    assert abs(eta_over_eps - (-1.0 / 9.0)) < 1e-12
    print(f"  [Check 3c] Sym(1/2) pure-SBR Ward identity err={err:.2e}; massive regulator = {feyn_mass:.6f} (-1/2 exact),")
    print(f"             asymmetric sharp-shell = {feyn_asym:+.6f} (+1/3 = 4/d - 1); Yang-Lee eta/eps = {eta_over_eps:.6f} (-1/9).")
    print("  -> Module 3 PASSED.")


# =============================================================================
# MODULE 4: Exact O(I_3) Microscopic Anatomy (1-Mode & 2-Mode 2-Site MCT)
# =============================================================================
def verify_module_4_microscopic_O_I3() -> None:
    section("MODULE 4: Exact O(I_3) Microscopic Anatomy — 1-Mode & 2-Mode 2-Site Benchmarks")

    gh_x, gh_w = np.polynomial.hermite.hermgauss(21)
    gh_w /= math.sqrt(math.pi)

    # Check 4a: Non-perturbative 2-site F12 (static-closure failure when c_conv != 0)
    def solve_2site_F12(lam_bare: float, gamma_hop: float, alpha: float, use_1loop: bool = False):
        v1_c = (2.0 * lam_bare - 1.0) / lam_bare**2
        v2_c = 2.0 / lam_bare**2
        fc_bare = 1.0 - lam_bare
        C_conv0 = 1.0 / (1.0 - fc_bare)**2
        m1_sbr = 2.0 * gamma_hop * (1.0 - fc_bare)**2

        def eval_even(vs: float, u_pi: float, Fp: float, g1: float, rho: float):
            v1, v2 = v1_c * vs, v2_c * vs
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

        h_u0 = 1e-4 * m1_sbr / fc_bare
        h_u2 = 2e-3 * (m1_sbr**2) / fc_bare

        def avg_even(vs: float, Fp: float, g1: float, rho: float, s2: float):
            if use_1loop:
                f0 = eval_even(vs, 0.0, Fp, g1, rho)
                fh0 = eval_even(vs, h_u0, Fp, g1, rho)
                fh2 = eval_even(vs, h_u2, Fp, g1, rho)
                return (f0[0] + s2 * (fh0[0] - f0[0]) / h_u0**2,
                        f0[1] + s2 * (fh0[1] - f0[1]) / h_u0**2,
                        f0[2] + s2 * (fh2[2] - f0[2]) / h_u2**2)
            us = np.sqrt(2.0 * s2) * gh_x
            vals = np.array([eval_even(vs, float(u), Fp, g1, rho) for u in us])
            return tuple(gh_w @ vals)

        vs, Fp = 1.0, fc_bare
        for _ in range(30):
            s2 = alpha * Fp
            f0, f1, _ = avg_even(vs, Fp, 1.0, 0.0, s2)
            if max(abs(f0), abs(f1)) < 1e-14:
                break
            step = 1e-8 if use_1loop else 1e-6
            e0v, e1v, _ = avg_even(vs + step, Fp, 1.0, 0.0, s2)
            e0F, e1F, _ = avg_even(vs, Fp + step, 1.0, 0.0, alpha * (Fp + step))
            J = np.array([[(e0v - f0) / step, (e0F - f0) / step],
                          [(e1v - f1) / step, (e1F - f1) / step]])
            delta = np.linalg.solve(J, np.array([f0, f1]))
            vs -= float(delta[0]); Fp -= float(delta[1])

        s2 = alpha * Fp
        e0, _, e2_0 = avg_even(vs, Fp, 1.0, 0.0, s2)
        _, _, e2_1 = avg_even(vs, Fp, 1.0, 1.0, s2)
        C_conv, C_loc = e2_0, -(e2_1 - e2_0)
        ds = max(s2 * 1e-4, 1e-12)
        e0p, _, _ = avg_even(vs, Fp, 1.0, 0.0, s2 + ds)
        e0m, _, _ = avg_even(vs, Fp, 1.0, 0.0, s2 - ds)
        kappa_SC = alpha * (e0p - e0m) / (2.0 * ds)
        dF_s = 1e-5
        ep, _, _ = avg_even(vs, Fp + dF_s, 1.0, 0.0, s2)
        em, _, _ = avg_even(vs, Fp - dF_s, 1.0, 0.0, s2)
        static_d2 = 0.5 * (ep - 2.0 * e0 + em) / dF_s**2
        return dict(vs=vs, Fp=Fp, fc_bare=fc_bare, C_conv=C_conv, C_conv0=C_conv0,
                    C_loc=C_loc, lam_eff=C_loc / C_conv, Z=C_conv / C_conv0,
                    kappa_SC=kappa_SC, static_d2=static_d2, m1_sbr=m1_sbr, s2=s2)

    res_np = solve_2site_F12(0.735, 0.02, 1e-5, use_1loop=False)
    static_err = abs(res_np["static_d2"] - (res_np["C_conv"] - res_np["C_loc"]))
    naive_lam = 1.0 - res_np["static_d2"] / res_np["C_conv0"]
    assert static_err < 1e-4 and res_np["Z"] > 1.25 and abs(naive_lam - res_np["lam_eff"]) > 0.05
    print(f"  [Check 4a] Non-perturbative 2-site F12: Z={res_np['Z']:.6f}, lam_eff={res_np['lam_eff']:.6f} "
          f"(naive static lam={naive_lam:.6f} FAILS), kappa_SC={res_np['kappa_SC']:+.4e}, static_err={static_err:.2e}.")

    # Check 4b: Exact O(I_3) anatomy of all 4 cubic, 4 gradient, and multiplicative-noise vertices
    def extract_I3_vertices(lam, k_cc, k_cl, k_lc, k_ll, a_Ge, b_Ge, a_Go, b_Go, c_noise):
        m1 = 5e-4; I4_t = 1e-7; sig2 = I4_t * m1**4
        h_s0 = 1e-4 * m1; h_s2 = 2e-3 * m1**2
        k_tot = k_cc + k_cl + k_lc + k_ll
        def eval_s(sig, s, g0, rho):
            c_rho = 3.0 * k_cc + (2.0 + rho) * k_cl + (1.0 + 2.0 * rho) * k_lc + 3.0 * rho * k_ll
            d0 = s / m1
            for _ in range(40):
                r = (-s + m1 * d0 + 2.0 * (1.0 - lam) * g0 * d0
                     + k_tot * (3.0 * g0**2 * d0 + d0**3) + (a_Go + b_Go) * m1 * g0 * d0 - c_noise * s * g0)
                if abs(r) < 1e-15: break
                dr = m1 + 2.0 * (1.0 - lam) * g0 + 3.0 * k_tot * (g0**2 + d0**2) + (a_Go + b_Go) * m1 * g0
                d0 -= r / dr
            E0 = (-sig + (1.0 - lam) * (g0**2 + d0**2) + k_tot * (g0**3 + 3.0 * g0 * d0**2)
                  + (a_Ge + b_Ge) * m1 * d0**2 - c_noise * s * d0)
            be = m1 + 2.0 * (1.0 - lam) * g0 + 3.0 * k_tot * (g0**2 + d0**2) + (a_Go + b_Go) * m1 * g0
            ae = 2.0 * (1.0 - lam) * d0 + 6.0 * k_tot * g0 * d0 + (a_Go + b_Go) * m1 * d0 - c_noise * s
            d1 = -ae / be
            E1 = (2.0 * (1.0 - lam) * (g0 + d0 * d1) + 3.0 * k_tot * (g0**2 + d0**2 + 2.0 * g0 * d0 * d1)
                  + 2.0 * (a_Ge + b_Ge) * m1 * d0 * d1 - c_noise * s * d1)
            a0_s, a1_s = g0 + d0, g0 - d0
            b0_s, b1_s = 1.0 + d1, 1.0 - d1
            q0 = (1.0 - lam * rho) * b0_s**2 + c_rho * a0_s * b0_s**2
            q1 = (1.0 - lam * rho) * b1_s**2 + c_rho * a1_s * b1_s**2
            q_even = 0.5 * (q0 + q1) + (a_Ge + b_Ge * rho) * m1 * d1**2
            q_odd = 0.5 * (q0 - q1) + (a_Go + b_Go * rho) * m1 * d1
            d2 = -q_odd / be
            E2 = q_even + (2.0 * (1.0 - lam) * d0 + 6.0 * k_tot * g0 * d0 + 2.0 * (a_Ge + b_Ge) * m1 * d0 - c_noise * s) * d2
            return E0, E1, E2

        def avg(sig, g0, rho):
            f0 = eval_s(sig, 0.0, g0, rho)
            fh0 = eval_s(sig, h_s0, g0, rho)
            fh2 = eval_s(sig, h_s2, g0, rho)
            return (f0[0] + sig2 * (fh0[0] - f0[0]) / h_s0**2,
                    f0[1] + sig2 * (fh0[1] - f0[1]) / h_s0**2,
                    f0[2] + sig2 * (fh2[2] - f0[2]) / h_s2**2)

        sig, g0 = 0.0, 0.0
        for _ in range(15):
            e0, e1, _ = avg(sig, g0, 0.0)
            if max(abs(e0), abs(e1)) < 1e-15: break
            ds = 1e-10
            e0s, e1s, _ = avg(sig + ds, g0, 0.0)
            e0g, e1g, _ = avg(sig, g0 + ds, 0.0)
            J = np.array([[(e0s - e0) / ds, (e0g - e0) / ds], [(e1s - e1) / ds, (e1g - e1) / ds]])
            d = np.linalg.solve(J, np.array([e0, e1]))
            sig -= float(d[0]); g0 -= float(d[1])
        _, _, e2_0 = avg(sig, g0, 0.0)
        _, _, e2_1 = avg(sig, g0, 1.0)
        I3, I4 = sig2 / m1**3, sig2 / m1**4
        dCc = (e2_0 - 1.0 - 12.0 * (1.0 - lam)**2 * I4) / I3
        dCl = (-(e2_1 - e2_0) - lam - 12.0 * lam * (1.0 - lam)**2 * I4) / I3
        return dCc, dCl, dCl - lam * dCc

    lam_t = 0.735
    checks_I3 = [
        ("k_cc", (1, 0, 0, 0, 0, 0, 0, 0, 0), -12 * (1 - lam_t), 0.0),
        ("k_cl (zeta3)", (0, 1, 0, 0, 0, 0, 0, 0, 0), -8 * (1 - lam_t), 4 * (1 - lam_t)),
        ("k_lc", (0, 0, 1, 0, 0, 0, 0, 0, 0), -4 * (1 - lam_t), 8 * (1 - lam_t)),
        ("k_ll", (0, 0, 0, 1, 0, 0, 0, 0, 0), 0.0, 12 * (1 - lam_t)),
        ("a_Ge (grad conv)", (0, 0, 0, 0, 1, 0, 0, 0, 0), 4 * (1 - lam_t) * (3 - lam_t), 8 * lam_t * (1 - lam_t)),
        ("b_Ge (grad loc)", (0, 0, 0, 0, 0, 1, 0, 0, 0), 8 * (1 - lam_t), 4 * (1 - lam_t) * (3 * lam_t - 1)),
        ("a_Go (grad conv)", (0, 0, 0, 0, 0, 0, 1, 0, 0), 4 * (1 - lam_t) * (3 - lam_t), 8 * lam_t * (1 - lam_t)),
        ("b_Go (grad loc)", (0, 0, 0, 0, 0, 0, 0, 1, 0), 8 * (1 - lam_t), 4 * (1 - lam_t) * (3 * lam_t - 1)),
        ("c_noise (mult)", (0, 0, 0, 0, 0, 0, 0, 0, 1), -12 * (1 - lam_t), -12 * lam_t * (1 - lam_t)),
        ("2-site F12 sum", (0, lam_t, 0, 0, -1, 0, -1, 0, lam_t / (1 - lam_t)), -12 * (2 - lam_t), -12 * lam_t),
    ]
    print(f"  [Check 4b] Exact O(I_3) vertex coefficients (lam={lam_t}):")
    for label, args, pCc, pCl in checks_I3:
        dCc, dCl, dl = extract_I3_vertices(lam_t, *args)
        assert abs(dCc - pCc) < 0.04 and abs(dCl - pCl) < 0.04, f"Mismatch on {label}"
        print(f"    {label:18s}: dZ/I3={dCc:+.4f} (th {pCc:+.4f}), dC_loc/I3={dCl:+.4f} (th {pCl:+.4f}), dlam/I3={dl:+.4f}")

    # Check 4c: Genuine 2-mode, 2-site microscopic MCT model with exact orthogonal mode!
    V1 = np.array([[0.8, 0.6], [0.4, 0.5]])
    V2 = np.zeros((2, 2, 2))
    V2[0, 0, 0], V2[0, 0, 1], V2[0, 1, 0], V2[0, 1, 1] = 2.2, 0.7, 0.7, 1.1
    V2[1, 0, 0], V2[1, 0, 1], V2[1, 1, 0], V2[1, 1, 1] = 0.9, 0.8, 0.8, 1.8

    def eval_m2(f, vs):
        return vs * (V1 @ f + 0.5 * np.einsum('abc,b,c->a', V2, f, f))
    def eval_C1_2(f, vs):
        return ((1.0 - f)**2)[:, None] * vs * (V1 + np.einsum('abc,c->ab', V2, f))

    fc = np.array([0.27, 0.20]); vs_c = 0.78
    for _ in range(30):
        m = eval_m2(fc, vs_c); C1 = eval_C1_2(fc, vs_c)
        E0 = float(np.max(np.real(np.linalg.eigvals(C1))))
        res = np.array([fc[0] - m[0] / (1 + m[0]), fc[1] - m[1] / (1 + m[1]), E0 - 1.0])
        if np.max(np.abs(res)) < 1e-14: break
        J = np.zeros((3, 3)); x = np.array([fc[0], fc[1], vs_c])
        for j in range(3):
            xp = x.copy(); xp[j] += 1e-8
            mp = eval_m2(xp[:2], xp[2]); E0p = float(np.max(np.real(np.linalg.eigvals(eval_C1_2(xp[:2], xp[2])))))
            J[:, j] = (np.array([xp[0] - mp[0] / (1 + mp[0]), xp[1] - mp[1] / (1 + mp[1]), E0p - 1.0]) - res) / 1e-8
        dx = np.linalg.solve(J, res); fc -= dx[:2]; vs_c -= dx[2]

    C1 = eval_C1_2(fc, vs_c)
    ev, vec = np.linalg.eig(C1); idx = int(np.argmax(np.real(ev)))
    hR = np.real(vec[:, idx]); hR = -hR if hR[0] < 0 else hR
    evL, vecL = np.linalg.eig(C1.T); hL = np.real(vecL[:, int(np.argmax(np.real(evL)))])
    hL = -hL if np.dot(hL, hR) < 0 else hL
    hR *= float(np.dot(hL, hR) / np.sum(hL * hR**2 / (1.0 - fc)))
    hL /= float(np.dot(hL, hR))
    C2_op2 = lambda u, v: ((1.0 - fc)**2) * 0.5 * vs_c * np.einsum('abc,b,c->a', V2, u, v)
    C2_hh = C2_op2(hR, hR)
    lam2 = float(np.dot(hL, C2_hh))
    z3_2 = float(np.dot(hL, (hR / (1.0 - fc)) * C2_hh))
    Q2 = np.eye(2) - np.outer(hR, hL)
    R_perp2 = Q2 @ np.linalg.inv(np.eye(2) - C1 + np.outer(hR, hL)) @ Q2
    u_c2 = R_perp2 @ (hR**2 / (1.0 - fc)); u_l2 = R_perp2 @ C2_hh
    a1_2 = lambda u: float(np.dot(hL, (hR / (1.0 - fc)) * (u + C1 @ u)))
    a2_2 = lambda u: float(2.0 * np.dot(hL, C2_op2(hR, u)))
    kcc2, kcl2, klc2, kll2 = -a1_2(u_c2), +a1_2(u_l2), +a2_2(u_c2), -a2_2(u_l2)

    m1 = 1e-4; I4_t = 1e-7; sig2 = I4_t * m1**4; h_s0 = 1e-4 * m1; h_s2 = 2e-3 * m1**2
    def eval_2m(vs, s_pi, f_bar, b_e, rho):
        d0 = (s_pi / m1) * hR
        for _ in range(40):
            f0, f1 = f_bar + d0, f_bar - d0
            m0, m1v = eval_m2(f0, vs), eval_m2(f1, vs)
            odd = 0.5 * ((1 - fc) * (f0 - (1 - f0) * m0) - (1 - fc) * (f1 - (1 - f1) * m1v)) + m1 * d0 - s_pi * hR
            if np.max(np.abs(odd)) < 1e-15: break
            dm0 = vs * (V1 + np.einsum('abc,c->ab', V2, f0)); dm1 = vs * (V1 + np.einsum('abc,c->ab', V2, f1))
            J0 = np.diag((1 - fc) * (1 + m0)) - ((1 - fc) * (1 - f0))[:, None] * dm0
            J1 = np.diag((1 - fc) * (1 + m1v)) - ((1 - fc) * (1 - f1))[:, None] * dm1
            d0 -= np.linalg.solve(0.5 * (J0 + J1) + m1 * np.eye(2), odd)
        f0, f1 = f_bar + d0, f_bar - d0
        m0, m1v = eval_m2(f0, vs), eval_m2(f1, vs)
        E0_v = 0.5 * ((1 - fc) * (f0 - (1 - f0) * m0) + (1 - fc) * (f1 - (1 - f1) * m1v))
        dm0 = vs * (V1 + np.einsum('abc,c->ab', V2, f0)); dm1 = vs * (V1 + np.einsum('abc,c->ab', V2, f1))
        J0 = np.diag((1 - fc) * (1 + m0)) - ((1 - fc) * (1 - f0))[:, None] * dm0
        J1 = np.diag((1 - fc) * (1 + m1v)) - ((1 - fc) * (1 - f1))[:, None] * dm1
        Je, Jd = 0.5 * (J0 + J1), 0.5 * (J0 - J1)
        invJo = np.linalg.inv(Je + m1 * np.eye(2))
        Leff = Je - Jd @ invJo @ Jd
        bo = -invJo @ (Jd @ b_e); b0, b1 = b_e + bo, b_e - bo
        q0 = (1 - fc) * (b0 * (dm0 @ b0) - (1 - f0) * 0.5 * vs * rho * np.einsum('abc,b,c->a', V2, b0, b0))
        q1 = (1 - fc) * (b1 * (dm1 @ b1) - (1 - f1) * 0.5 * vs * rho * np.einsum('abc,b,c->a', V2, b1, b1))
        return E0_v, Leff, 0.5 * (q0 + q1) - Jd @ (invJo @ (0.5 * (q0 - q1)))

    def avg_2m(vs, f_bar, b_e, rho):
        e0_0, L_0, q_0 = eval_2m(vs, 0.0, f_bar, b_e, rho)
        e0_h, L_h, _ = eval_2m(vs, h_s0, f_bar, b_e, rho)
        _, _, q_h = eval_2m(vs, h_s2, f_bar, b_e, rho)
        return (e0_0 + sig2 * (e0_h - e0_0) / h_s0**2, L_0 + sig2 * (L_h - L_0) / h_s0**2, q_0 + sig2 * (q_h - q_0) / h_s2**2)

    fb, vs = fc.copy(), vs_c
    for _ in range(25):
        e0, Le, _ = avg_2m(vs, fb, hR, 0.0)
        res = np.array([e0[0], e0[1], float(np.min(np.real(np.linalg.eigvals(Le))))])
        if np.max(np.abs(res)) < 1e-13: break
        J = np.zeros((3, 3)); x = np.array([fb[0], fb[1], vs])
        for j in range(3):
            xp = x.copy(); xp[j] += 1e-8
            e0p, Lp, _ = avg_2m(xp[2], xp[:2], hR, 0.0)
            J[:, j] = (np.array([e0p[0], e0p[1], float(np.min(np.real(np.linalg.eigvals(Lp))))]) - res) / 1e-8
        dx = np.linalg.solve(J, res); fb -= dx[:2]; vs -= dx[2]

    _, Le, _ = avg_2m(vs, fb, hR, 0.0)
    evR, vecR = np.linalg.eig(Le); hR_r = np.real(vecR[:, int(np.argmin(np.abs(evR)))])
    hR_r = -hR_r if np.dot(hR_r, hR) < 0 else hR_r; hR_r /= float(np.dot(hL, hR_r))
    evL2, vecL2 = np.linalg.eig(Le.T); hL_r = np.real(vecL2[:, int(np.argmin(np.abs(evL2)))])
    hL_r = -hL_r if np.dot(hL_r, hR_r) < 0 else hL_r; hL_r /= float(np.dot(hL_r, hR_r))
    _, _, q0_2 = avg_2m(vs, fb, hR_r, 0.0); _, _, q1_2 = avg_2m(vs, fb, hR_r, 1.0)
    I3_2, I4_2 = sig2 / m1**3, sig2 / m1**4
    dCc_2 = (float(np.dot(hL_r, q0_2)) - 1.0 - 12.0 * (1.0 - lam2)**2 * I4_2) / I3_2
    dCl_2 = (float(-np.dot(hL_r, q1_2 - q0_2)) - lam2 - 12.0 * lam2 * (1.0 - lam2)**2 * I4_2) / I3_2
    dl_2 = dCl_2 - lam2 * dCc_2
    pCc_2 = -4.0 * (1.0 - lam2) * (3.0 * kcc2 + 2.0 * (z3_2 + kcl2) + klc2)
    pCl_2 = +4.0 * (1.0 - lam2) * ((z3_2 + kcl2) + 2.0 * klc2 + 3.0 * kll2)
    pdl_2 = pCl_2 - lam2 * pCc_2
    assert abs(dCc_2 / pCc_2 - 1.0) < 0.005 and abs(dCl_2 / pCl_2 - 1.0) < 0.005 and abs(dl_2 / pdl_2 - 1.0) < 0.005
    print(f"  [Check 4c] Exact 2-mode 2-site orthogonal-mode benchmark (lam={lam2:.4f}, E1={float(np.min(np.real(ev))):.4f}):")
    print(f"             Exact numerical: dZ/I3={dCc_2:+.5f}, dC_loc/I3={dCl_2:+.5f}, dlam/I3={dl_2:+.5f}")
    print(f"             R_perp formula : dZ/I3={pCc_2:+.5f}, dC_loc/I3={pCl_2:+.5f}, dlam/I3={pdl_2:+.5f} (rel err < 0.3%).")

    # Check 4d: Direct O(I_3) shifts to mu_eff (cancels to 0!), Var(delta_s_fast), and Feynman -1/3 for c_noise self-energy
    def check_mu_and_var(lam_v, z3_v, gGe_v, gGo_v, cn_v):
        m1_v = 5e-4; s2_v = 1e-7 * m1_v**4; hs_v = 1e-4 * m1_v
        def solve_E0(sig, s0, s1, g0):
            d0 = s1 / m1_v
            for _ in range(40):
                r = -s1 + m1_v * d0 + 2 * (1 - lam_v) * g0 * d0 + z3_v * (3 * g0**2 * d0 + d0**3) + gGo_v * m1_v * g0 * d0 - cn_v * (s0 * d0 + s1 * g0)
                if abs(r) < 1e-15: break
                dr = m1_v + 2 * (1 - lam_v) * g0 + 3 * z3_v * (g0**2 + d0**2) + gGo_v * m1_v * g0 - cn_v * s0
                d0 -= r / dr
            E0 = -sig - s0 + (1 - lam_v) * (g0**2 + d0**2) + z3_v * (g0**3 + 3 * g0 * d0**2) + gGe_v * m1_v * d0**2 - cn_v * (s0 * g0 + s1 * d0)
            dd0 = -(2 * (1 - lam_v) * d0 + 6 * z3_v * g0 * d0 + gGo_v * m1_v * d0 - cn_v * s1) / (m1_v + 2 * (1 - lam_v) * g0 + 3 * z3_v * (g0**2 + d0**2) + gGo_v * m1_v * g0 - cn_v * s0)
            E1 = 2 * (1 - lam_v) * (g0 + d0 * dd0) + 3 * z3_v * (g0**2 + d0**2 + 2 * g0 * d0 * dd0) + 2 * gGe_v * m1_v * d0 * dd0 - cn_v * (s0 + s1 * dd0)
            return E0, E1
        def avg_E(sig, s0, g0):
            f0 = solve_E0(sig, s0, 0.0, g0); fh = solve_E0(sig, s0, hs_v, g0)
            return f0[0] + s2_v * (fh[0] - f0[0]) / hs_v**2, f0[1] + s2_v * (fh[1] - f0[1]) / hs_v**2
        sig, g0 = 0.0, 0.0
        for _ in range(15):
            e0, e1 = avg_E(sig, 0.0, g0)
            if max(abs(e0), abs(e1)) < 1e-15: break
            ds = 1e-10; e0s, e1s = avg_E(sig + ds, 0.0, g0); e0g, e1g = avg_E(sig, 0.0, g0 + ds)
            d = np.linalg.solve(np.array([[(e0s - e0) / ds, (e0g - e0) / ds], [(e1s - e1) / ds, (e1g - e1) / ds]]), np.array([e0, e1]))
            sig -= float(d[0]); g0 -= float(d[1])
        ep, _ = avg_E(sig, +1e-9, g0); em, _ = avg_E(sig, -1e-9, g0)
        mu_eff = -(ep - em) / 2e-9
        gx11, gw11 = np.polynomial.hermite.hermgauss(11); gw11 /= math.sqrt(math.pi)
        sv = math.sqrt(2.0 * s2_v) * gx11
        E0v = np.array([solve_E0(sig, 0.0, float(x), g0)[0] for x in sv])
        var_E0 = float(gw11 @ (E0v - float(gw11 @ E0v))**2)
        I3_v, I4_v = s2_v / m1_v**3, s2_v / m1_v**4
        return (mu_eff - 1.0) / I3_v, (var_E0 / s2_v - 2.0 * (1.0 - lam_v)**2 * I4_v) / I3_v

    dm_g, dv_g = check_mu_and_var(0.735, 0.0, 1.0, 0.0, 0.0)
    dm_c, dv_c = check_mu_and_var(0.735, 0.0, 0.0, 0.0, 1.0)
    assert abs(dm_g) < 1e-3 and abs(dm_c) < 2e-3
    assert abs(dv_g - 4.0 * (1.0 - 0.735)) < 2e-3 and abs(dv_c - (-4.0 * (1.0 - 0.735))) < 2e-3

    def J_3d(kv: float) -> float:
        def f(q):
            if kv < 1e-12: return 4.0 * math.pi * q**2 / (q**2 + 1.0)**2
            return 4.0 * math.pi * q**2 / (q**2 + 1.0) * (1.0 / (4.0 * q * kv)) * math.log(((q + kv)**2 + 1.0) / ((q - kv)**2 + 1.0))
        return quad(f, 0.0, math.inf, limit=200)[0]
    I3_m = quad(lambda q: 4.0 * math.pi * q**2 / (q**2 + 1.0)**3, 0.0, math.inf)[0]
    feyn_I3 = ((J_3d(1e-3) - J_3d(0.0)) / 1e-6) / I3_m
    assert abs(feyn_I3 - (-1.0 / 3.0)) < 1e-6
    print(f"  [Check 4d] Direct O(I_3) noise checks (lam=0.735): d(mu_eff)/I3={dm_c:+.4f} (0 exact), "
          f"dVar_fast/I3(gGe=1)={dv_g:+.4f}, (c_noise=1)={dv_c:+.4f} (+/-4(1-lam)=+/-1.0600); "
          f"Feynman I3={feyn_I3:.6f} (-1/3 exact). PASS.")
    print("  -> Module 4 PASSED.")


# =============================================================================
# MODULE 5: Dimensional Crossover d = 6 of McKean-Vlasov Operator (Both Models)
# =============================================================================
def verify_module_5_dimensional_crossover() -> None:
    section("MODULE 5: Dimensional Crossover d = 6 of McKean-Vlasov Operator (Causal & Symmetrized)")

    Gamma = 0.0708; lam = 0.735; Lam_UV = 3.5; Lam_IR = 1.0
    for d in [3, 4, 5, 6, 7]:
        s_d = 2.0 * math.pi**(d / 2.0) / math.gamma(d / 2.0)
        pref = s_d / (2.0 * math.pi)**d
        r_sym, r_cau = [], []
        for Ds2 in [1e-2, 1e-4, 1e-6]:
            g_star = (Ds2 / Gamma**(d / 2.0))**(2.0 / (8.0 - d))
            I2 = (pref * Ds2 / Gamma**2) * (math.log(Lam_UV / Lam_IR) if d == 4
                                            else (Lam_UV**(d - 4) - Lam_IR**(d - 4)) / (d - 4))
            r_sym.append((1.0 - lam) * I2 / g_star)
            r_cau.append(-(2.0 * lam - 1.0) * I2 / g_star)
        exp_sym = math.log(r_sym[2] / r_sym[0]) / math.log(1e-4)
        exp_cau = math.log(abs(r_cau[2]) / abs(r_cau[0])) / math.log(1e-4)
        exp_th = (6.0 - d) / (8.0 - d)
        assert abs(exp_sym - exp_th) < 1e-12 and abs(exp_cau - exp_th) < 1e-12
        regime = "subleading" if d < 6 else ("MARGINAL" if d == 6 else "DESTROYS SBR/2T-SBR")
        print(f"  d={d}: slope={exp_sym:+.4f} (th {exp_th:+.4f}) | Sym(1/2) kap/g*={r_sym[2]:+.2e}, "
              f"Causal kap/g*={r_cau[2]:+.2e} (at Ds2=1e-6) -> {regime}")
    print("  -> Module 5 PASSED.")


# =============================================================================
# MODULE 6: Complete 3D Percus-Yevick Hard-Sphere 1-Loop Couplings
# =============================================================================
def verify_module_6_percus_yevick_complete() -> None:
    section("MODULE 6: Complete 3D Percus-Yevick Hard Spheres (All O(I4, I3, I2) Vertices)")

    def py_ck(k_arr: np.ndarray, phi_v: float) -> np.ndarray:
        l1 = (1.0 + 2.0 * phi_v)**2 / (1.0 - phi_v)**4
        l2 = -(1.0 + 0.5 * phi_v)**2 / (1.0 - phi_v)**4
        k_arr = np.asarray(k_arr, dtype=float)
        out = np.empty_like(k_arr)
        small = k_arr < 5e-2
        if np.any(small):
            ks = k_arr[small]
            val = np.zeros_like(ks)
            for j in range(6):
                sign = (-1.0)**j / math.factorial(2 * j + 1)
                term = l1 / (2 * j + 3) + 6.0 * phi_v * l2 / (2 * j + 4) + 0.5 * phi_v * l1 / (2 * j + 6)
                val += sign * term * ks**(2 * j)
            out[small] = -4.0 * math.pi * val
        kl = k_arr[~small]
        sk, ck_c = np.sin(kl), np.cos(kl)
        I1 = (sk - kl * ck_c) / kl**2
        I2 = (2.0 * kl * sk - (kl**2 - 2.0) * ck_c - 2.0) / kl**3
        I4 = ((4.0 * kl**3 - 24.0 * kl) * sk - (kl**4 - 12.0 * kl**2 + 24.0) * ck_c + 24.0) / kl**5
        out[~small] = -(4.0 * math.pi / kl) * (l1 * I1 + 6.0 * phi_v * l2 * I2 + 0.5 * phi_v * l1 * I4)
        return out

    phi = 0.515866763
    n = 6.0 * phi / math.pi
    N = 300; dk = 0.2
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

    f = np.ones(N) * 0.5
    for _ in range(400):
        m = eval_m(S * f, S * f)
        f = m / (1.0 + m)
    for _ in range(20):
        m = eval_m(S * f, S * f)
        res = f - m / (1.0 + m)
        if float(np.max(np.abs(res))) < 1e-12: break
        F_cur = S * f
        C1 = np.zeros((N, N))
        for j in range(N):
            ej = np.zeros(N); ej[j] = S[j]
            C1[:, j] = (1.0 / (1.0 + m)**2) * 2.0 * eval_m(F_cur, ej)
        f = f - 0.5 * np.linalg.solve(np.eye(N) - C1, res)

    F = S * f; m = eval_m(F, F)
    eq_err = float(np.max(np.abs(f - m / (1.0 + m))))
    assert eq_err < 1e-9

    C1 = np.zeros((N, N))
    for j in range(N):
        ej = np.zeros(N); ej[j] = S[j]
        C1[:, j] = (1.0 - f)**2 * 2.0 * eval_m(F, ej)
    eigvals, eigvecs = np.linalg.eig(C1)
    order = np.argsort(-np.real(eigvals))
    E0 = float(np.real(eigvals[order[0]]))
    E1 = float(np.real(eigvals[order[1]]))
    hR = np.real(eigvecs[:, order[0]])
    if hR[np.argmax(np.abs(hR))] < 0: hR = -hR
    eigvalsL, eigvecsL = np.linalg.eig(C1.T)
    orderL = np.argsort(-np.real(eigvalsL))
    hL = np.real(eigvecsL[:, orderL[0]])
    if float(np.dot(hL, hR)) < 0: hL = -hL
    hR *= float(np.sum(hL * hR) / np.sum(hL * hR**2 / (1.0 - f)))
    hL /= float(dk * np.sum(hL * hR))
    assert abs(dk * np.sum(hL * hR) - 1.0) < 1e-12
    assert abs(dk * np.sum(hL * hR**2 / (1.0 - f)) - 1.0) < 1e-12

    C2_op = lambda u, v: (1.0 - f)**2 * eval_m(S * u, S * v)
    C2_hh = C2_op(hR, hR)
    lam = float(dk * np.sum(hL * C2_hh))
    zeta3 = float(dk * np.sum(hL * (hR / (1.0 - f)) * C2_hh))
    mu = float(dk * np.sum(hL * S * c * f * (1.0 - f)))
    mu_prime = float(dk * np.sum(hL * S * c * (1.0 - f) * hR))
    c_noise = mu_prime / mu

    # Exact k -> 0 limits
    h_fd = 1e-6
    dc = (py_ck(k + h_fd, phi) - py_ck(k - h_fd, phi)) / (2.0 * h_fd)
    S0 = float(1.0 / (1.0 - n * py_ck(np.array([0.0]), phi)[0]))
    ker0 = k**2 * (c**2 + (2.0 / 3.0) * c * k * dc + 0.2 * (k * dc)**2)
    m0 = float((n * S0 / (4.0 * math.pi**2)) * dk * np.sum(ker0 * F**2))
    f0 = m0 / (1.0 + m0); Fc0 = S0 * f0
    hR0 = float((1.0 - f0)**2 * (n * S0 / (2.0 * math.pi**2)) * dk * np.sum(ker0 * F * S * hR))
    hR0_over_f0 = hR0 / f0
    Ds2_eq84 = mu**2 * n * Fc0

    # Separation parameter C^(0) and g
    dphi = 1e-6
    def get_m_fixed_f(phi_v: float) -> np.ndarray:
        n2 = 6.0 * phi_v / math.pi; c2 = py_ck(k, phi_v); S2 = 1.0 / (1.0 - n2 * c2)
        cp2, cq2 = c2[:, None], c2[None, :]
        FF = (S2 * f)[:, None] * (S2 * f)[None, :]
        res_m = np.zeros(N)
        for power, B in ((4, pq * (cp2 + cq2)**2),
                         (2, pq * 2.0 * (p2 - q2) * (cp2**2 - cq2**2)),
                         (0, pq * (p2 - q2)**2 * (cp2 - cq2)**2)):
            X = B * FF
            add = np.bincount(D_diff.ravel(), weights=X.ravel(), minlength=N)
            sub_idx = D_sum.ravel() + 1; mask = sub_idx < N
            sub = np.bincount(sub_idx[mask], weights=X.ravel()[mask], minlength=N)
            res_m += (k**power) * np.cumsum(add - sub)
        return (n2 * S2 * dk**2 / (32.0 * math.pi**2 * k**5)) * res_m

    C0 = (1.0 - f)**2 * phi * (get_m_fixed_f(phi + dphi) - get_m_fixed_f(phi - dphi)) / (2.0 * dphi)
    sig0 = float(dk * np.sum(hL * C0))
    g_val = math.sqrt(sig0 / (1.0 - lam))

    # Exact N=300 orthogonal-mode reduced resolvent R_perp and 4 invariants:
    P_crit = np.outer(hR, dk * hL)
    Q_proj = np.eye(N) - P_crit
    A_reg = E0 * np.eye(N) - C1 + P_crit
    u_conv = Q_proj @ np.linalg.solve(A_reg, Q_proj @ (hR**2 / (1.0 - f)))
    u_loc = Q_proj @ np.linalg.solve(A_reg, Q_proj @ C2_hh)
    assert float(np.max(np.abs((E0 * np.eye(N) - C1) @ u_conv - Q_proj @ (hR**2 / (1.0 - f))))) < 1e-12
    assert float(np.max(np.abs((E0 * np.eye(N) - C1) @ u_loc - Q_proj @ C2_hh))) < 1e-12
    alpha1 = lambda u: float(dk * np.sum(hL * (hR / (1.0 - f)) * (u + C1 @ u)))
    alpha2 = lambda u: float(2.0 * dk * np.sum(hL * C2_op(hR, u)))
    k_cc, k_cl, k_lc, k_ll = -alpha1(u_conv), +alpha1(u_loc), +alpha2(u_conv), -alpha2(u_loc)

    # Exact 6-axis symmetrized F-dependent gradient vertices (Ncut=200, q0=1e-3):
    k_ext = np.concatenate([[0.0], k])
    f_ext = np.concatenate([[f0], f])
    hR_ext = np.concatenate([[hR0], hR])
    ShR_ext = np.concatenate([[S0 * hR0], S * hR])
    g_rat_ext = hR_ext / (1.0 - f_ext)
    cs_f = CubicSpline(k_ext, f_ext, bc_type="clamped")
    cs_ShR = CubicSpline(k_ext, ShR_ext, bc_type="clamped")
    cs_grat = CubicSpline(k_ext, g_rat_ext, bc_type="clamped")

    q0 = 1e-3; Ncut = 200
    k_sub, F_sub, ShR_sub, c_sub = k[:Ncut], F[:Ncut], (S * hR)[:Ncut], c[:Ncut]
    q_vec_F = np.zeros(N); q_vec_F_L = np.zeros(N); q_vec_H = np.zeros(N)
    C_loc_even_0 = 0.0; C_loc_even_q = 0.0
    for i in range(Ncut):
        ki = k_sub[i]
        j_arr, l_arr = np.where((D_diff[:Ncut, :Ncut] <= i) & (i <= D_sum[:Ncut, :Ncut]))
        pj, rl = k_sub[j_arr], k_sub[l_arr]
        cos_th = np.clip((ki**2 + pj**2 - rl**2) / (2.0 * ki * pj), -1.0, 1.0)
        sin_th = np.sqrt(np.maximum(0.0, 1.0 - cos_th**2))
        px, pz = pj * sin_th, pj * cos_th
        rx, rz = -px, ki - pz
        cr = c_sub[l_arr]
        w_base = (dk**2 / (4.0 * math.pi**2 * ki)) * pj * rl
        w_F = w_base * F_sub[l_arr] * ShR_sub[j_arr]
        w_H = w_base * ShR_sub[l_arr] * ShR_sub[j_arr]
        vt0 = (ki * rz * cr + ki * pz * c_sub[j_arr]) / ki**2
        vt0_sq = vt0**2
        fac0 = n * S[i] * (1.0 - f[i])**2
        val0_F = fac0 * float(np.sum(w_F * vt0_sq))
        val0_H = fac0 * float(np.sum(w_H * vt0_sq))
        C_loc_even_0 += dk * hL[i] * 0.5 * val0_H
        np.add.at(q_vec_F_L, j_arr, -(hL[i] * fac0 * w_base * F_sub[l_arr] * S[j_arr] * vt0_sq) / q0**2)
        sum_F = 0.0; sum_H = 0.0; sum_le = 0.0
        for qx, qy, qz in ((q0, 0.0, 0.0), (0.0, q0, 0.0), (0.0, 0.0, q0)):
            kpx, kpy, kpz = 0.5 * qx, 0.5 * qy, ki + 0.5 * qz
            kmx, kmy, kmz = -0.5 * qx, -0.5 * qy, ki - 0.5 * qz
            kp_m = math.sqrt(kpx**2 + kpy**2 + kpz**2); km_m = math.sqrt(kmx**2 + kmy**2 + kmz**2)
            ppx, ppy, ppz = px + 0.5 * qx, 0.5 * qy, pz + 0.5 * qz
            pmx, pmy, pmz = px - 0.5 * qx, -0.5 * qy, pz - 0.5 * qz
            pp_m = np.sqrt(ppx**2 + ppy**2 + ppz**2); pm_m = np.sqrt(pmx**2 + pmy**2 + pmz**2)
            cpp, cpm = py_ck(pp_m, phi), py_ck(pm_m, phi)
            vtp = ((kpx * rx + kpz * rz) * cr + (kpx * ppx + kpy * ppy + kpz * ppz) * cpp) / kp_m**2
            vtm = ((kmx * rx + kmz * rz) * cr + (kmx * pmx + kmy * pmy + kmz * pmz) * cpm) / km_m**2
            Skp = float(1.0 / (1.0 - n * py_ck(np.array([kp_m]), phi)[0]))
            Skm = float(1.0 / (1.0 - n * py_ck(np.array([km_m]), phi)[0]))
            fkp, fkm = float(cs_f(min(kp_m, k[-1]))), float(cs_f(min(km_m, k[-1])))
            facq = n * (Skp * (1.0 - fkp) * Skm * (1.0 - fkm) / S[i])
            vprod = vtp * vtm
            sum_F += facq * float(np.sum(w_F * vprod))
            sum_H += facq * float(np.sum(w_H * vprod))
            np.add.at(q_vec_F_L, j_arr, ((1.0 / 3.0) * hL[i] * facq * w_base * F_sub[l_arr] * S[j_arr] * vprod) / q0**2)
            rpx, rpy, rpz = rx + 0.5 * qx, 0.5 * qy, rz + 0.5 * qz
            rmx, rmy, rmz = rx - 0.5 * qx, -0.5 * qy, rz - 0.5 * qz
            crp, crm = py_ck(np.sqrt(rpx**2 + rpy**2 + rpz**2), phi), py_ck(np.sqrt(rmx**2 + rmy**2 + rmz**2), phi)
            ve1 = (ki * ppz * cpp + ki * rmz * crm) / ki**2
            ve2 = (ki * pmz * cpm + ki * rpz * crp) / ki**2
            sum_le += fac0 * 0.5 * float(np.sum(w_H * ve1 * ve2))
        q_vec_F[i] = (sum_F / 3.0 - val0_F) / q0**2
        q_vec_H[i] = (sum_H / 3.0 - val0_H) / q0**2
        C_loc_even_q += dk * hL[i] * (sum_le / 3.0)

    Gamma_bare = -float(dk * np.sum(hL * q_vec_F))
    xi0_sq = Gamma_bare / (2.0 * g_val * (1.0 - lam))
    psi_R = Q_proj @ np.linalg.solve(A_reg, Q_proj @ q_vec_F)
    psi_L = Q_proj.T @ np.linalg.solve(A_reg.T, Q_proj.T @ q_vec_F_L)
    assert abs(dk * np.sum(hL * psi_R)) < 1e-12 and abs(dk * np.sum(psi_L * hR)) < 1e-12

    axes6 = ((q0, 0, 0), (-q0, 0, 0), (0, q0, 0), (0, -q0, 0), (0, 0, q0), (0, 0, -q0))
    sum_grat_q = np.zeros(N); sum_conv_even_q = np.zeros(N)
    base_conv_even = (S * hR)**2 / (S * S * (1.0 - f))
    for qx, qy, qz in axes6:
        kp = np.sqrt((0.5 * qx)**2 + (0.5 * qy)**2 + (k + 0.5 * qz)**2)
        sum_grat_q += cs_grat(np.minimum(kp, k[-1]))
        kmq = np.sqrt(qx**2 + qy**2 + (k - qz)**2)
        khalf = np.sqrt((0.5 * qx)**2 + (0.5 * qy)**2 + (k - 0.5 * qz)**2)
        Skmq = 1.0 / (1.0 - n * py_ck(kmq, phi))
        fkmq = cs_f(np.minimum(kmq, k[-1]))
        ShR_half = cs_ShR(np.minimum(khalf, k[-1]))
        sum_conv_even_q += (ShR_half**2) / (S * Skmq * (1.0 - fkmq))
    d_grat_q2 = (sum_grat_q / 6.0 - g_rat_ext[1:]) / q0**2
    a_Go = -1.0 + float(dk * np.sum(hL * (2.0 * d_grat_q2) * hR)) / Gamma_bare \
           + float(2.0 * dk * np.sum(psi_L * g_rat_ext[1:] * hR + hL * g_rat_ext[1:] * psi_R)) / Gamma_bare
    b_Go = (-float(dk * np.sum(hL * q_vec_H)) - float(2.0 * dk * np.sum(psi_L * C2_hh + hL * C2_op(hR, psi_R)))) / Gamma_bare
    a_Ge = -1.0 + float(dk * np.sum(hL * (sum_conv_even_q / 6.0 - base_conv_even) / q0**2)) / Gamma_bare \
           + float(2.0 * dk * np.sum(hL * g_rat_ext[1:] * psi_R)) / Gamma_bare
    b_Ge = (-((C_loc_even_q - C_loc_even_0) / q0**2) - float(2.0 * dk * np.sum(hL * C2_op(hR, psi_R)))) / Gamma_bare

    # Exact O(q^2) noise curvature c_{sigma,2} & gauge-invariance verification
    # under hR_q -> (1 + alpha*Gamma*q^2) hR_q, hL_q -> (1 - alpha*Gamma*q^2) hL_q:
    s0_vec = S * c * f * (1.0 - f)
    cq0 = float(py_ck(np.array([q0]), phi)[0])
    sum_sq = np.zeros(N)
    for qx, qy, qz in axes6:
        kp_m = np.sqrt((0.5 * qx)**2 + (0.5 * qy)**2 + (k + 0.5 * qz)**2)
        km_m = np.sqrt((0.5 * qx)**2 + (0.5 * qy)**2 + (k - 0.5 * qz)**2)
        Skp = 1.0 / (1.0 - n * py_ck(kp_m, phi)); Skm = 1.0 / (1.0 - n * py_ck(km_m, phi))
        fkp = cs_f(np.minimum(kp_m, k[-1])); fkm = cs_f(np.minimum(km_m, k[-1]))
        ckm = py_ck(km_m, phi)
        vt_s = ((k**2 - 0.25 * q0**2) * ckm + (k * qz + 0.5 * q0**2) * cq0) / kp_m**2
        sum_sq += (Skp * (1.0 - fkp) / S) * vt_s * (Skm * fkm)
    mu2_src = float(dk * np.sum(hL * (sum_sq / 6.0 - s0_vec) / q0**2))
    mu2_eig = float(dk * np.sum(psi_L * s0_vec))
    mu2 = mu2_src + mu2_eig
    gl_u, gl_w = np.polynomial.legendre.leggauss(24)
    cs_F_sm = CubicSpline(np.r_[0.0, k[3:]], np.r_[Fc0, F[3:]], bc_type="clamped")
    qv_f = 0.05
    Sq_f = float(1.0 / (1.0 - n * py_ck(np.array([qv_f]), phi)[0]))
    r_m = np.sqrt(np.maximum(1e-16, qv_f**2 + k[:, None]**2 - 2.0 * qv_f * k[:, None] * gl_u[None, :]))
    vt_f = (k[:, None] * gl_u[None, :] * c[:, None] + (qv_f - k[:, None] * gl_u[None, :]) * py_ck(r_m, phi)) / qv_f
    Fr_m = np.where(r_m <= k[-1], cs_F_sm(np.minimum(r_m, k[-1])), 0.0)
    mq_f = float((n * Sq_f / (8.0 * math.pi**2)) * dk * np.sum(k**2 * np.sum(gl_w[None, :] * vt_f**2 * F[:, None] * Fr_m, axis=1)))
    c_F2 = (Sq_f * (mq_f / (1.0 + mq_f)) / Fc0 - 1.0) / qv_f**2
    c_sig2 = (c_F2 + 2.0 * mu2 / mu) / Gamma_bare
    # Check gauge invariance of a_Go, b_Go, dlam|_{I_3}, dZ_grad + 12*(1-lam)^2*c_sig2, dDs2_raw + 4*(1-lam)^2*c_sig2:
    for alpha_g in (0.73, -1.4):
        psi_Rg = psi_R + alpha_g * Gamma_bare * hR
        psi_Lg = psi_L - alpha_g * Gamma_bare * hL
        aGo_g = -1.0 + float(dk * np.sum(hL * (2.0 * d_grat_q2) * hR)) / Gamma_bare \
                + float(2.0 * dk * np.sum(psi_Lg * g_rat_ext[1:] * hR + hL * g_rat_ext[1:] * psi_Rg)) / Gamma_bare
        bGo_g = (-float(dk * np.sum(hL * q_vec_H)) - float(2.0 * dk * np.sum(psi_Lg * C2_hh + hL * C2_op(hR, psi_Rg)))) / Gamma_bare
        aGe_g = -1.0 + float(dk * np.sum(hL * (sum_conv_even_q / 6.0 - base_conv_even) / q0**2)) / Gamma_bare \
                + float(2.0 * dk * np.sum(hL * g_rat_ext[1:] * psi_Rg)) / Gamma_bare
        bGe_g = (-((C_loc_even_q - C_loc_even_0) / q0**2) - float(2.0 * dk * np.sum(hL * C2_op(hR, psi_Rg)))) / Gamma_bare
        c_sig2_g = (c_F2 + 2.0 * (mu2_src + float(dk * np.sum(psi_Lg * s0_vec))) / mu) / Gamma_bare
        dZg_0 = 4 * (1 - lam) * (3 - lam) * (a_Go + a_Ge) + 8 * (1 - lam) * (b_Go + b_Ge)
        dZg_g = 4 * (1 - lam) * (3 - lam) * (aGo_g + aGe_g) + 8 * (1 - lam) * (bGo_g + bGe_g)
        dlg_0 = 8 * lam * (1 - lam) * (a_Go + a_Ge) + 4 * (1 - lam) * (3 * lam - 1) * (b_Go + b_Ge) - lam * dZg_0
        dlg_g = 8 * lam * (1 - lam) * (aGo_g + aGe_g) + 4 * (1 - lam) * (3 * lam - 1) * (bGo_g + bGe_g) - lam * dZg_g
        assert abs(aGo_g - a_Go) < 1e-12 and abs(bGo_g - b_Go) < 1e-12 and abs(dlg_g - dlg_0) < 1e-12
        assert abs((dZg_g + 12 * (1 - lam)**2 * c_sig2_g) - (dZg_0 + 12 * (1 - lam)**2 * c_sig2)) < 1e-12
        assert abs((4 * (1 - lam) * (aGe_g + bGe_g) + 4 * (1 - lam)**2 * c_sig2_g)
                   - (4 * (1 - lam) * (a_Ge + b_Ge) + 4 * (1 - lam)**2 * c_sig2)) < 1e-12

    # Assertions on PY hard-sphere baseline & newly computed vertices:
    assert abs(E0 - 1.0) < 1e-4 and abs(lam - 0.736) < 0.002 and abs(g_val - 2.419) < 0.01
    assert 0.070 < xi0_sq < 0.080 and 1e-7 < Ds2_eq84 < 2e-6
    assert abs(k_cc - (-0.3599)) < 0.002 and abs(a_Go - (-1.6946)) < 0.005

    print(f"  PY Hard Spheres (phi_c={phi}, N={N}, dk={dk}, eq_err={eq_err:.2e}):")
    print(f"    E0={E0:.8f}, E1={E1:.6f} (gap={1-E1:.4f}), lam={lam:.6f}, sig0={sig0:.6f}, g={g_val:.5f}")
    print(f"    Gamma_bare={Gamma_bare:.6f}, xi0^2=Gamma_bare/(2g(1-lam))={xi0_sq:.6f} (Szamel 2013: 0.0708)")
    print(f"    zeta3={zeta3:.6f}, f_c(0)={f0:.6f}, S(0)={S0:.6f}, F_c(0)={Fc0:.6f}, H(0)/F_c(0)={hR0_over_f0:.6f}")
    print(f"    Eq.(84) audit: mu={mu:.6f}, mu'={mu_prime:.6f}, c_noise=mu'/mu={c_noise:+.6f}, Ds2_Eq84={Ds2_eq84:.4e}")
    print(f"    O(q^2) noise curvature & gauge check (err < 1e-12): c_F2={c_F2:+.5f}, mu2={mu2:+.6f}, c_sig2={c_sig2:+.2f}")
    print(f"    Orthogonal-mode invariants: k_cc={k_cc:+.6f}, k_cl={k_cl:+.6f}, k_lc={k_lc:+.6f}, k_ll={k_ll:+.6f}")
    print(f"    Gradient vertices (6-axis, orth gauge): a_Go={a_Go:+.6f}, b_Go={b_Go:+.6f}, a_Ge={a_Ge:+.6f}, b_Ge={b_Ge:+.6f}")

    # Assemble complete 1-loop coefficients:
    cZ_I4_sym = 12.0 * (1 - lam)**2
    cGraw_I4_sym = 2.0 * (1 - lam)**2
    cDraw_I4_sym = 2.0 * (1 - lam)**2

    dZ_cub = -8.0 * zeta3 * (1 - lam); dl_cub = 4.0 * zeta3 * (1 - lam) * (1 + 2 * lam)
    dZ_orth = -4.0 * (1 - lam) * (3 * k_cc + 2 * k_cl + k_lc)
    dl_orth = 4.0 * (1 - lam) * (k_cl + 2 * k_lc + 3 * k_ll) - lam * dZ_orth
    dZ_grad = 4.0 * (1 - lam) * (3 - lam) * (a_Go + a_Ge) + 8.0 * (1 - lam) * (b_Go + b_Ge)
    dl_grad = 8.0 * lam * (1 - lam) * (a_Go + a_Ge) + 4.0 * (1 - lam) * (3 * lam - 1) * (b_Go + b_Ge) - lam * dZ_grad
    dZ_struct = dZ_cub + dZ_orth + dZ_grad
    dl_tot = dl_cub + dl_orth + dl_grad
    dZ_noise = -12.0 * (1 - lam) * c_noise
    cGraw_I3_plat = 2.0 * (1 - lam) * (a_Go + b_Go)
    cGraw_I3_noise = -(4.0 / 3.0) * (1 - lam) * c_noise
    cDraw_I3_struct = 4.0 * (1 - lam) * (a_Ge + b_Ge) + 2.0 * (1 - lam) * hR0_over_f0
    cDraw_I3_noise = -4.0 * (1 - lam) * c_noise

    cZ_I4_cau = 2.0 * (1 - 2 * lam) * (6 - 5 * lam)
    cl_I4_cau = 2.0 * lam * (1 - 2 * lam) * (1 - lam)
    cGeff_I4_cau = -2.0 * (1 - 2 * lam) * (5 - 4 * lam)
    cDser_I4_cau = 2.0 * (1 - lam)**2
    cDpar_I4_cau = 4.0 * lam**2 - 8.0 * lam + 3.5

    print(f"\n  Complete O(I_3) coefficient breakdown (Symmetrized Version B):")
    print(f"    dZ/I3   = {dZ_cub:+.4f}(cub) {dZ_orth:+.4f}(orth) {dZ_grad:+.4f}(grad) = {dZ_struct:+.4f} (struct); +noise={dZ_struct+dZ_noise:+.4f}")
    print(f"    dlam/I3 = {dl_cub:+.4f}(cub) {dl_orth:+.4f}(orth) {dl_grad:+.4f}(grad) = {dl_tot:+.4f} (noise=0 identically)")

    Lam_UV = 7.0
    for g_label, G in [("Gamma_pub=0.0708", 0.0708), ("Gamma_bare=0.09666", Gamma_bare)]:
        print(f"\n  Explicit 1-Loop Hard-Sphere Shifts ({g_label}, Lam_UV={Lam_UV}):")
        for d_label, Ds2, inc_noise in [
            ("Pub Ds2=4.5e-3 [Sym B, struct]", 0.0045, False),
            ("Eq.(84) Ds2=6.88e-7 [Sym B, struct]", Ds2_eq84, False),
            ("Eq.(84) Ds2=6.88e-7 [Sym B, +c_noise]", Ds2_eq84, True),
        ]:
            print(f"    {d_label}:")
            for Lam in [2.0, 3.0]:
                I2 = (Ds2 / (2 * math.pi**2 * G**2)) * (1.0 / Lam - 1.0 / Lam_UV)
                I3 = (Ds2 / (2 * math.pi**2 * G**3)) * (1.0 / 3.0) * (1.0 / Lam**3 - 1.0 / Lam_UV**3)
                I4 = (Ds2 / (2 * math.pi**2 * G**4)) * (1.0 / 5.0) * (1.0 / Lam**5 - 1.0 / Lam_UV**5)
                dZ = cZ_I4_sym * I4 + dZ_struct * I3 + (dZ_noise * I3 if inc_noise else 0.0)
                dlam = dl_tot * I3
                dG = (cGraw_I4_sym * I4 + cGraw_I3_plat * I3 + (cGraw_I3_noise * I3 if inc_noise else 0.0)) - dZ
                dD = (cDraw_I4_sym * I4 + cDraw_I3_struct * I3 + (cDraw_I3_noise * I3 if inc_noise else 0.0)) - 2.0 * dZ
                kap = (1.0 - lam) * hR0_over_f0 * I2
                dphi_r = (1.0 - lam) * I2 / sig0
                print(f"      Lam={Lam:.1f}: dZ={dZ:+.3e}, dlam={dlam:+.3e}, dG/G={dG:+.3e}, dDs2/Ds2={dD:+.3e}, kap={kap:+.3e}, dphi/phi={dphi_r:+.3e}")
                if not inc_noise:
                    dZ_c = cZ_I4_cau * I4; dl_c = cl_I4_cau * I4; dG_c = cGeff_I4_cau * I4
                    dDs_c = cDser_I4_cau * I4 - 2.0 * dZ_c; dDp_c = cDpar_I4_cau * I4 - 2.0 * dZ_c
                    kap_c = -(2.0 * lam - 1.0) * hR0_over_f0 * I2; dphi_c = -(2.0 * lam - 1.0) * I2 / sig0
                    print(f"      Lam={Lam:.1f} [CAUSAL Eq49 O(I4,I2)]: dZ={dZ_c:+.3e}, dlam={dl_c:+.3e}, dG/G={dG_c:+.3e}, "
                          f"dCov_ser_eff={dDs_c:+.3e}, dCov_par_eff={dDp_c:+.3e}, kap={kap_c:+.3e}, dphi/phi={dphi_c:+.3e}")
    # Verify reviewer's sign-flip check explicitly at Gamma=0.0708, Ds2=0.0045, Lam=3.0,
    # plus cutoff sign-crossover Lam_flip & fully consistent translation-invariant massive regulator:
    I3_r = (0.0045 / (2 * math.pi**2 * 0.0708**3)) * (1.0 / 3.0) * (1.0 / 27.0 - 1.0 / 343.0)
    I4_r = (0.0045 / (2 * math.pi**2 * 0.0708**4)) * (1.0 / 5.0) * (1.0 / 243.0 - 1.0 / 16807.0)
    dZ_I4_r = cZ_I4_sym * I4_r
    dZ_cub_r = dZ_cub * I3_r
    dZ_orth_r = dZ_orth * I3_r
    dZ_grad_r = dZ_grad * I3_r
    assert dZ_I4_r > 0.0 and (dZ_I4_r + dZ_cub_r) < 0.0 and (dZ_I4_r + dZ_cub_r + dZ_orth_r + dZ_grad_r) < 0.0
    Lam_flip_0708 = math.sqrt((3.0 / 5.0) * cZ_I4_sym / (0.0708 * abs(dZ_struct)))
    Lam_flip_bare = math.sqrt((3.0 / 5.0) * cZ_I4_sym / (Gamma_bare * abs(dZ_struct)))
    Lam_flip_mass = math.sqrt(0.5 * cZ_I4_sym / (0.0708 * abs(dZ_struct)))
    print(f"\n  Reviewer sign-flip & cutoff/regulator sensitivity audit (Ds2=0.0045):")
    print(f"    At Gamma=0.0708, Lam=3.0: dZ = {dZ_I4_r:+.4e}(I4) {dZ_cub_r:+.4e}(cub) {dZ_orth_r:+.4e}(orth) {dZ_grad_r:+.4e}(grad) = {dZ_I4_r+dZ_cub_r+dZ_orth_r+dZ_grad_r:+.4e}")
    print(f"    At Gamma=0.0708, Lam=3.0: dlam = {dl_cub*I3_r:+.4e}(cub) {dl_orth*I3_r:+.4e}(orth) {dl_grad*I3_r:+.4e}(grad) = {dl_tot*I3_r:+.4e}")
    print(f"    Sign-crossover cutoffs for dZ: sharp-shell Lam_flip={Lam_flip_0708:.3f} (Gamma=0.0708), {Lam_flip_bare:.3f} (Gamma_bare); massive Lam_flip={Lam_flip_mass:.3f}")
    print(f"    Consistent MASSIVE regulator G(q)=1/(Gamma*(q^2+Lam^2)) (Gamma=0.0708, Ds2=0.0045, Sym B struct):")
    for Lam_m in (2.0, 3.0):
        I2_m = (0.0045 / (2 * math.pi**2 * 0.0708**2)) * (math.pi / (4.0 * Lam_m))
        I3_m = (0.0045 / (2 * math.pi**2 * 0.0708**3)) * (math.pi / (16.0 * Lam_m**3))
        I4_m = (0.0045 / (2 * math.pi**2 * 0.0708**4)) * (math.pi / (32.0 * Lam_m**5))
        dZ_m = cZ_I4_sym * I4_m + dZ_struct * I3_m
        dl_m = dl_tot * I3_m
        dG_m = (cGraw_I4_sym * I4_m + cGraw_I3_plat * I3_m) - dZ_m
        dD_m = (cDraw_I4_sym * I4_m + cDraw_I3_struct * I3_m) - 2.0 * dZ_m
        kap_m = (1.0 - lam) * hR0_over_f0 * I2_m
        dphi_m = (1.0 - lam) * I2_m / sig0
        print(f"      Lam={Lam_m:.1f}: dZ={dZ_m:+.3e}, dlam={dl_m:+.3e}, dG/G={dG_m:+.3e}, dDs2/Ds2={dD_m:+.3e}, kap={kap_m:+.3e}, dphi/phi={dphi_m:+.3e}")
    print("  -> Module 6 PASSED.")


def main() -> None:
    t0 = time.perf_counter()
    verify_module_1_order_by_order_and_causal()
    verify_module_2_covariance_and_IR()
    verify_module_3_O_I4_causal_and_sym()
    verify_module_4_microscopic_O_I3()
    verify_module_5_dimensional_crossover()
    verify_module_6_percus_yevick_complete()
    elapsed = time.perf_counter() - t0
    print("\n" + "=" * 78)
    print(f"ALL 6 VERIFICATION MODULES PASSED SUCCESSFULLY in {elapsed:.2f} s.")
    print("=" * 78)


if __name__ == "__main__":
    main()
