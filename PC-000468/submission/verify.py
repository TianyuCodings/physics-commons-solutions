#!/usr/bin/env python3
"""
Standalone verification script for Physics Commons problem PC-000468:
"Zero-temperature metallic phase in dilute two-dimensional silicon electron layers"

Verifies all three pillars of SOLUTION.md using only Python stdlib, numpy, and scipy:
  Pillar 1: Exact closed-form dilogarithm first integrals for 1-loop Finkel'stein RG
            (SU(4), SU(2)) and exact first integrals for the 3-parameter split-valley
            SU(2) x SU(2) RG, plus quantitative collapse of the Stoner-instability length
            L* under published Si(001)-MOSFET valley splitting (T_v) and intervalley
            scattering (T_perp).
  Pillar 2: First-principles exact two-loop anomalous dimension zeta_z for general U(N)
            (N = 2 n_v) and split-valley U(2) x U(2) (broken TRS, alpha = 0):
            - Explicit matrix-algebra tensor contractions for U(2), U(3), U(4), U(5),
              and U(2) x U(2);
            - Exact finite-Matsubara Wick contraction tables proving d_{jab}^2 cancels
              identically in every diagram;
            - Exact evaluation of Burmistrov (2016) Appendix A integrals confirming
              Eq. (25) and proving the 2*gamma^2 -> 2*gamma typo in Eq. (34) /
              Burmistrov (2019) Eq. (42);
            - Exact 1/epsilon^2 renormalizability pole cancellation for all tested groups;
            - Exact decoupled-valley reduction U(2) x U(2) -> U(2) at rho_1 = 2*rho;
            - Exact N -> inf O(N^0) cancellation reproducing Punnoose & Finkel'stein (2005)
              Eq. (6) and closed-form O(1/N) correction;
            - Exact audit of Punnoose & Finkel'stein (2005) Eqs. (4)-(6): fixed points,
              critical exponents (z_dyn * nu), metallic-side asymptotics (showing t*z ~ ln xi
              for alpha = 1 vs t*z -> const for alpha = 0), and finite-N two-loop breakdown
              at N = 4 (|zeta_z^(2)/zeta_z^(1)| = 1.7639 at alpha = 0 QCP and 3.043 at
              rho_max = 0.40, gamma_2* = 0.4571).
  Pillar 3: Perturbative dichotomy theorem and quantitative Si(001)-MOSFET phase boundary
            rho_crit(L_so; T_v, T_perp) combining Punnoose & Finkel'stein (2006) exact
            one-loop non-renormalization of p_so (L_so = 36.46 um from Wilamowski &
            Jantsch 2002) with symplectic class AII + long-range Coulomb localization
            (Burmistrov 2019 Eq. (29)-(30): d rho/dy = +rho^2, d ln z/dy = -rho =>
            rho*z = const). Sweeps Models A/B/C, L_so in [5, 500] um, T_v in [0.4, 0.7] K,
            T_perp in [0.2, 0.36] K, m*/m_b in [1, 3], and T_max in [1.5, 10] K.
"""

import math
import time
from collections import defaultdict
import numpy as np
from scipy.integrate import quad, solve_ivp
from scipy.optimize import brentq
from scipy.special import spence

# Physical constants (CODATA SI)
HBAR = 1.054571817e-34   # J s
KB   = 1.380649e-23      # J / K
ME   = 9.1093837015e-31  # kg
EV   = 1.602176634e-19   # J
M_SI = 0.19 * ME         # Si(001) transverse band mass


# ---------------------------------------------------------------------------
# Special functions
# ---------------------------------------------------------------------------
def li2(x):
    """Dilogarithm Li_2(x) = -int_0^x ln(1-t)/t dt = spence(1 - x)."""
    return float(spence(1.0 - x))


def Phi(g):
    """Finkel'stein interaction function Phi(g) = (1 + 1/g) ln(1 + g) - 1."""
    if abs(g + 1.0) < 1e-14:
        return -1.0
    if abs(g) < 1e-9:
        return 0.5 * g - (g ** 2) / 6.0 + (g ** 3) / 12.0 - (g ** 4) / 20.0
    return (1.0 + 1.0 / g) * math.log(1.0 + g) - 1.0


def f_burm(g):
    """Burmistrov function f(g) = 1 - (1 + 1/g) ln(1 + g) = -Phi(g)."""
    return -Phi(g)


def J_dilog(g):
    """Exact antiderivative J(g) = int_0^g Phi(x)/(1+x)^2 dx."""
    if abs(g) < 1e-12:
        return 0.25 * g ** 2
    return -li2(-g) - 0.5 * (math.log(1.0 + g) ** 2) - g / (1.0 + g)


def c_tilde_exact(g):
    """Corrected two-loop function c_exact(g) + 2 Li_2(-g) from 1508.02006 Eq. (25)."""
    if abs(g + 1.0) < 1e-14:
        return 2.0 + math.pi ** 2 / 6.0
    if abs(g) < 1e-7:
        return -2.0 * g + (19.0 / 36.0) * g ** 2 - 0.25 * g ** 3 + (179.0 / 1200.0) * g ** 4
    return 2.0 + ((2.0 + 3.0 * g) / g) * li2(-g) + ((1.0 + g) / (2.0 * g)) * (math.log(1.0 + g) ** 2)


CS_EXACT = 2.0 + math.pi ** 2 / 6.0
J_INF = math.pi ** 2 / 6.0 - 1.0


# ---------------------------------------------------------------------------
# PILLAR 1: Exact First Integrals & Collapse of Two-Valley Protection
# ---------------------------------------------------------------------------
def verify_pillar1():
    print("=" * 78)
    print("PILLAR 1: EXACT FIRST INTEGRALS & COLLAPSE OF TWO-VALLEY PROTECTION")
    print("=" * 78)

    # 1A. Verify J_dilog(g) = int_0^g Phi(x)/(1+x)^2 dx against Gauss-Kronrod quadrature
    max_J_err = 0.0
    for g in [0.1, 0.4570851933, 1.0, 2.0841041390, 10.0, 100.0]:
        q_val, _ = quad(lambda x: Phi(x) / ((1.0 + x) ** 2), 0.0, g, epsabs=1e-14, epsrel=1e-14)
        err = abs(J_dilog(g) - q_val)
        max_J_err = max(max_J_err, err)
    # Check asymptotic limit J(inf) = pi^2/6 - 1
    q_inf, _ = quad(lambda u: Phi(1.0 / u - 1.0) if u > 1e-13 else 0.0, 0.0, 1.0,
                    epsabs=1e-13, epsrel=1e-13, limit=200)
    # Wait: u = 1/(1+x), dx/(1+x)^2 = -du, so int_0^inf Phi(x)/(1+x)^2 dx = int_0^1 Phi(1/u - 1) du!
    # Check integrand near u->0: Phi(1/u - 1) ~ ln(1/u) - 1 (integrable!).
    q_inf_err = abs(q_inf - J_INF)
    assert max_J_err < 1e-13, f"J_dilog quadrature error too large: {max_J_err}"
    assert q_inf_err < 1e-10, f"J_inf error too large: {q_inf_err}"
    print(f"[PASS] Exact dilogarithm integral J(gamma) verified vs quadrature (max err = {max_J_err:.2e});")
    print(f"       J(inf) = pi^2/6 - 1 = {J_INF:.12f} (quadrature err = {q_inf_err:.2e}).")

    # 1B. Verify closed-form first integrals rho(g2) and z(g2) against direct ODE integration
    #     for both SU(4) (M=15, c0=3) and SU(2) (M=3, c0=2).
    for label, M, c0 in [("SU(4) WL (M=15, c0=3)", 15, 3.0), ("SU(2) WL (M=3, c0=2)", 3, 2.0)]:
        g0 = brentq(lambda g: c0 - M * Phi(g), 0.01, 5.0, xtol=1e-15)
        rho0 = 0.25

        def ode(y, st):
            r, g, lnz = st
            return [2.0 * r ** 2 * (c0 - M * Phi(g)), r * (1.0 + g) ** 2, r * (M * g - 1.0)]

        y_end = 1.0 if M == 15 else 0.8
        sol = solve_ivp(ode, [0.0, y_end], [rho0, g0, 0.0], rtol=1e-13, atol=1e-15)
        r_f, g_f, lnz_f = sol.y[:, -1]
        u0, uf = 1.0 / (1.0 + g0), 1.0 / (1.0 + g_f)
        r_pred = rho0 * math.exp(2.0 * c0 * (u0 - uf) - 2.0 * M * (J_dilog(g_f) - J_dilog(g0)))
        lnz_pred = M * math.log((1.0 + g_f) / (1.0 + g0)) + (M + 1.0) * (uf - u0)
        err_r = abs(r_f - r_pred) / r_pred
        err_z = abs(lnz_f - lnz_pred)
        assert err_r < 1e-11 and err_z < 1e-11, f"ODE mismatch in {label}: {err_r}, {err_z}"
        print(f"[PASS] {label}: closed-form rho(g2), z(g2) vs ODE rel err = ({err_r:.2e}, {err_z:.2e}).")

    # 1C. Verify exact first integrals of the 3-parameter split-valley SU(2) x SU(2) RG:
    #     z*(1 + gamma_v) = const  AND  H(g2, gv) = (gv - 7)/(1 + g2) - 6 ln(1 + g2) - 2 ln(1 + gv) = const.
    def H_split(g2, gv):
        return (gv - 7.0) / (1.0 + g2) - 6.0 * math.log(1.0 + g2) - 2.0 * math.log(1.0 + gv)

    def ode_split(y, st):
        r, g2, gv, lnz = st
        return [
            2.0 * r ** 2 * (3.0 - Phi(gv) - 6.0 * Phi(g2)),
            r * (1.0 + g2) * (1.0 + 2.0 * g2 - gv),
            r * (1.0 + gv) * (1.0 - gv - 6.0 * g2),
            r * (-1.0 + gv + 6.0 * g2),
        ]

    g2_0, gv_0 = 1.1994, 1.1994
    sol_s = solve_ivp(ode_split, [0.0, 1.5], [0.1837, g2_0, gv_0, 0.0], rtol=1e-13, atol=1e-15)
    H0 = H_split(g2_0, gv_0)
    max_H_err = max(abs(H_split(sol_s.y[1, i], sol_s.y[2, i]) - H0) for i in range(len(sol_s.t)))
    max_z_err = max(abs(math.exp(sol_s.y[3, i]) * (1.0 + sol_s.y[2, i]) - (1.0 + gv_0))
                    for i in range(len(sol_s.t)))
    assert max_H_err < 1e-11 and max_z_err < 1e-11, f"Split-valley invariant error: {max_H_err}, {max_z_err}"
    print(f"[PASS] Split-valley SU(2)xSU(2) exact invariants verified vs ODE:")
    print(f"       max |Delta H(g2,gv)| = {max_H_err:.2e}, max |Delta[z(1+gv)]| = {max_z_err:.2e}.")

    # 1D. Compute exact universal 1-loop Stoner runaway constants from T_max
    print("\nUniversal 1-loop turning points and Stoner-runaway constants:")
    univ = {}
    for key, M, c0 in [
        ("SU4_WL",   15, 3.0),
        ("SU4_noWL", 15, 1.0),
        ("SU2_WL",    3, 2.0),
        ("SU2_noWL",  3, 1.0),
    ]:
        gs = brentq(lambda g: c0 - M * Phi(g), 0.01, 5.0, xtol=1e-15)
        us = 1.0 / (1.0 + gs)
        Js = J_dilog(gs)
        ratio_inf = math.exp(2.0 * c0 * us - 2.0 * M * (J_INF - Js))

        def inv_R(u):
            if u <= 1e-14:
                return 1.0 / ratio_inf
            return math.exp(-(2.0 * c0 * (us - u) - 2.0 * M * (J_dilog(1.0 / u - 1.0) - Js)))

        I_star, _ = quad(inv_R, 0.0, us, epsabs=1e-13, epsrel=1e-13)
        univ[key] = (gs, ratio_inf, I_star, 2.0 * I_star)
        print(f"  {key:8s}: g2* = {gs:.10f}, rho_inf/rho_max = {ratio_inf:.8e}, "
              f"rho_max*(y*-y_max) = {I_star:.8e}, eta* = {2.0*I_star:.8e}")

    assert abs(univ["SU4_WL"][0] - 0.4570851933) < 1e-9
    assert abs(univ["SU2_WL"][0] - 2.0841041390) < 1e-9
    assert abs(univ["SU4_WL"][2] - 1.44651769e4) / 1.44651769e4 < 1e-7
    assert abs(univ["SU2_WL"][2] - 0.507364350) < 1e-8
    return univ


# ---------------------------------------------------------------------------
# PILLAR 2: Exact Two-Loop U(N) & U(2)xU(2) zeta_z and PF 2005 Audit
# ---------------------------------------------------------------------------
def su_n_basis(N):
    """Orthonormal Hermitian generators of U(N): tr(t_a t_b) = N delta_{ab}, t_0 = I_N."""
    mats = [np.eye(N, dtype=complex)]
    for i in range(N):
        for j in range(i + 1, N):
            m1 = np.zeros((N, N), dtype=complex)
            m1[i, j] = m1[j, i] = math.sqrt(N / 2.0)
            m2 = np.zeros((N, N), dtype=complex)
            m2[i, j] = -1j * math.sqrt(N / 2.0)
            m2[j, i] = 1j * math.sqrt(N / 2.0)
            mats.extend([m1, m2])
    for k in range(1, N):
        d = np.zeros(N, dtype=complex)
        d[:k] = 1.0
        d[k] = -k
        d *= math.sqrt(N / (k * (k + 1.0)))
        mats.append(np.diag(d))
    return mats


def u2xu2_basis():
    """Orthonormal Hermitian generators of split-valley U(2) x U(2) inside U(4): tr(t_a t_b) = 4 delta_{ab}."""
    I2 = np.eye(2, dtype=complex)
    tz = np.diag([1.0, -1.0]).astype(complex)
    sx = np.array([[0, 1], [1, 0]], dtype=complex)
    sy = np.array([[0, -1j], [1j, 0]], dtype=complex)
    sz = np.array([[1, 0], [0, -1]], dtype=complex)
    mats = [np.kron(I2, I2), np.kron(tz, I2)]
    for tv in [I2, tz]:
        for s in [sx, sy, sz]:
            mats.append(np.kron(tv, s))
    return mats


def two_loop_integrals(g):
    """
    Return (1/eps^2 coeff, 1/eps coeff) of Burmistrov (2016, arXiv:1508.02006) Appendix A
    integrals J0, J0_020, J0_110, J0_101, J0_011, J1_021 (divided by A_eps * h^(2*eps)).
    """
    ln = math.log(1.0 + g)
    J0 = (4.0, 0.0)
    J0_020 = (0.0, 2.0 / (1.0 + g))
    J0_020_0 = (0.0, 2.0)
    J0_110 = (4.0 * ln / g, 0.0)
    J0_101 = (2.0 * ln / g, -0.5 * (ln ** 2) / g)
    J0_011 = (2.0 * ln / g, (2.0 / g) * (li2(-g) + 0.25 * (ln ** 2)))
    J0_011_0 = (2.0, -2.0)
    J1_021 = (
        (4.0 * g - 2.0 * (2.0 + g) * ln) / (g ** 3),
        2.0 / (1.0 + g) - 2.0 * (2.0 + g) * ln / (g ** 3)
        - 2.0 * (2.0 + g) / (g ** 3) * (li2(-g) + 0.25 * (ln ** 2)),
    )
    return J0, J0_020, J0_020_0, J0_110, J0_101, J0_011, J0_011_0, J1_021


def verify_finite_matsubara_wick(M_cut=8):
    """
    Exact finite-Matsubara Wick contractions of S_int^(4) and Topology II of (S_int^(3))^2,
    proving that |T_{jab}|^2 and T_{jab}^2 combine strictly into (|T|^2 - T^2) = 2*(Im T)^2
    and A_{jk} = sum_b T_{jkb}^2, with zero d_{jab}^2 survival in every 2-P_int diagram.
    """
    def build_X(shift):
        terms = []
        for s in range(-M_cut, M_cut):
            s2 = s + shift
            if not (-M_cut <= s2 < M_cut):
                continue
            if s >= 0 and s2 >= 0:
                for k in range(-M_cut, 0):
                    terms.append((+1, "wwbar", (s, k), (k, s2)))
            elif s < 0 and s2 < 0:
                for l in range(0, M_cut):
                    terms.append((-1, "wbarw", (l, s2), (s, l)))
        return terms

    # Check S_int^(4) for n = 1, 2
    for n in [1, 2]:
        Xn, Xmn = build_X(n), build_X(-n)
        counts = defaultdict(int)
        for s1, o1, (p1, q1), (q1p, p1p) in Xn:
            f1, f2 = p1 - q1, p1p - q1p
            for s2, o2, (p2, q2), (q2p, p2p) in Xmn:
                if (p2p - q2p) != f1 or (p2 - q2) != f2:
                    continue
                sgn = s1 * s2
                mt = "abs2" if o1 == o2 else "T2"
                ok1, ok2 = (p1 == p2p), (p2 == p1p)
                if ok1:
                    counts[("0I", mt, f1, f2)] += sgn
                if ok2:
                    counts[("I0", mt, f1, f2)] += sgn
                counts[("II", mt, f1, f2)] += sgn
        for m in range(1, 4):
            f1, f2 = m, m + n
            # 0I: 2*m*(|T|^2 - T^2)
            assert counts[("0I", "abs2", f1, f2)] == 2 * m
            assert counts[("0I", "T2", f1, f2)] == -2 * m
            # I0: 2*m*(|T|^2 - T^2) + 2*min(m,n)*T^2
            assert counts[("I0", "abs2", f1, f2)] == 2 * m
            assert counts[("I0", "T2", f1, f2)] == -2 * (m - min(m, n))
            # II: 2*m^2*(|T|^2 - T^2)
            assert counts[("II", "abs2", f1, f2)] == 2 * m * m
            assert counts[("II", "T2", f1, f2)] == -2 * m * m

    # Check Topology II of (S_int^(3))^2 for (m, n) in {(1,1), (1,2), (2,2), (2,3)}
    for m, n in [(1, 1), (1, 2), (2, 2), (2, 3)]:
        X1, X2 = build_X(-m), build_X(+n)
        c = defaultdict(int)
        for s1, o1, (p1, q1), (q1p, p1p) in X1:
            if (p1p - q1p) != n:
                continue
            fB = p1 - q1
            for s2, o2, (p2, q2), (q2p, p2p) in X2:
                if (p2 - q2) != m or (p2p - q2p) != fB:
                    continue
                sgn = s1 * s2
                mt = "T2" if o1 == o2 else "abs2"
                if p1 == p2p:
                    c[("P0", mt, fB)] += sgn
                c[("Pint", mt, fB)] += sgn
        assert c[("P0", "T2", m + n)] == 2 * min(m, n) and c[("P0", "abs2", m + n)] == 0
        assert c[("Pint", "T2", m + n)] == 2 * m * n and c[("Pint", "abs2", m + n)] == -2 * m * n


def verify_pillar2():
    print("\n" + "=" * 78)
    print("PILLAR 2: EXACT TWO-LOOP U(N) & U(2)xU(2) zeta_z AND PF (2005) AUDIT")
    print("=" * 78)

    # 2A. Finite-Matsubara Wick contraction proof of d_{jab}^2 cancellation
    verify_finite_matsubara_wick(M_cut=8)
    print("[PASS] Exact finite-Matsubara Wick contractions of S_int^(4) and (S_int^(3))^2 verified:")
    print("       0I = 2m(|T|^2-T^2), I0 = 2m(|T|^2-T^2)+2min(m,n)T^2, II = 2m^2(|T|^2-T^2);")
    print("       Topo II: P0 = 2min(m,n)T^2, Pint = -2mn(|T|^2-T^2). Zero d_{jab}^2 survives.")

    # 2B. Explicit matrix trace tensors for U(2), U(3), U(4), U(5), and U(2)xU(2)
    for N in [2, 3, 4, 5]:
        mats = su_n_basis(N)
        K = N * N
        T = np.zeros((K, K, K), dtype=complex)
        for j in range(K):
            for a in range(K):
                ja = mats[j] @ mats[a]
                for b in range(K):
                    T[j, a, b] = np.trace(ja @ mats[b]) / N
        E_s = float(np.sum(T[0, :, :] ** 2).real)
        E_t = float(np.sum(T[1, :, :] ** 2).real)
        C_sum = float(np.sum(2.0 * (T[1:, 1:, 1:].imag ** 2)))
        A_tt = float(np.sum(T[1:, 1:, :] ** 2).real)
        abs2_s = float(np.sum(np.abs(T[0, :, :]) ** 2))
        abs2_t = float(np.sum(np.abs(T[1, :, :]) ** 2))
        M = N * N - 1
        assert abs(E_s - N * N) < 1e-11 and abs(E_t) < 1e-11
        assert abs(C_sum - N * N * M) < 1e-10
        assert abs(A_tt - (-M)) < 1e-10
        assert abs(abs2_s - K) < 1e-11 and abs(abs2_t - K) < 1e-11
        print(f"[PASS] U({N}): E_s={E_s:.1f} (N^2), E_t={E_t:.1f}, A_tt={A_tt:.1f} (-M), "
              f"sum 2(Im T)^2={C_sum:.1f} (N^2 M), sum |T|^2={abs2_t:.1f} (K).")

    # U(2) x U(2)
    mats22 = u2xu2_basis()
    K22 = 8
    T22 = np.zeros((K22, K22, K22), dtype=complex)
    for j in range(K22):
        for a in range(K22):
            ja = mats22[j] @ mats22[a]
            for b in range(K22):
                T22[j, a, b] = np.trace(ja @ mats22[b]) / 4.0
    E22_s = float(np.sum(T22[0, :, :] ** 2).real)
    E22_v = float(np.sum(T22[1, :, :] ** 2).real)
    E22_t = float(np.sum(T22[2, :, :] ** 2).real)
    A22_tt = float(np.sum(T22[2:, 2:, :] ** 2).real)
    C22_sum = float(np.sum(2.0 * (T22[2:, 2:, 2:].imag ** 2)))
    assert abs(E22_s - 8.0) < 1e-11 and abs(E22_v - 8.0) < 1e-11 and abs(E22_t) < 1e-11
    assert abs(A22_tt - (-12.0)) < 1e-11 and abs(C22_sum - 48.0) < 1e-11
    print(f"[PASS] U(2)xU(2): E_s={E22_s:.1f}, E_v={E22_v:.1f}, E_t={E22_t:.1f}, "
          f"A_tt={A22_tt:.1f}, sum 2(Im T)^2={C22_sum:.1f}.")

    # 2C. Direct evaluation of Burmistrov Appendix A integrals -> b2 (1/eps^2 pole cancellation)
    #     and exact two-loop anomalous dimension zeta_z for U(2), U(3), U(4), U(5), and U(2)xU(2).
    def eval_b2_b3(S1, terms_j, coeff_comm, E_sum, gt):
        c2, c1 = 0.0, 0.0
        for mult, g in terms_j:
            J0, J0_020, J0_020_0, J0_110, J0_101, J0_011, _, J1_021 = two_loop_integrals(g)
            br2 = J0_020[0] + J0_110[0] - J0_101[0] - 2.0 * J0_011[0] + g * J1_021[0] - J0_020_0[0]
            br1 = J0_020[1] + J0_110[1] - J0_101[1] - 2.0 * J0_011[1] + g * J1_021[1] - J0_020_0[1]
            c2 += (S1 / 4.0) * mult * g * br2
            c1 += (S1 / 4.0) * mult * g * br1
        J0, _, _, J0_110_t, J0_101_t, J0_011_t, J0_011_0, _ = two_loop_integrals(gt)
        c2 -= (coeff_comm / 4.0) * (gt ** 2) * (J0_110_t[0] - J0_101_t[0] - J0_011_t[0] - J0_011_0[0])
        c1 -= (coeff_comm / 4.0) * (gt ** 2) * (J0_110_t[1] - J0_101_t[1] - J0_011_t[1] - J0_011_0[1])
        c2 -= (E_sum / 8.0) * J0[0]
        c1 -= (E_sum / 8.0) * J0[1]
        return c2, c1

    gs, gv, gt = -0.63, 0.41, 1.47
    for N in [2, 3, 4, 5]:
        M = N * N - 1
        S1 = gs + M * gt
        b2, b3 = eval_b2_b3(S1, [(1, gs), (M, gt)], N * N * M, N * N * gs, gt)
        b1 = -S1
        a1 = 2.0 * (f_burm(gs) + M * f_burm(gt))
        cs1, ct1 = (1.0 + gs) * S1, (1.0 + gt) * (gs - gt)
        b2_rg = 0.5 * (b1 ** 2 - a1 * b1 - cs1 - M * ct1)
        sum_fln = (f_burm(gs) + 0.5 * math.log(1.0 + gs)) + M * (f_burm(gt) + 0.5 * math.log(1.0 + gt))
        dz2_int = -2.0 * (b3 + b1 * sum_fln)
        dz2_closed = S1 * (c_tilde_exact(gs) + M * c_tilde_exact(gt)) + N * N * M * gt * (gt - li2(-gt))
        assert abs(b2 - b2_rg) < 1e-12 and abs(dz2_int - dz2_closed) < 1e-12
    # U(2)xU(2)
    S1 = gs + gv + 6.0 * gt
    b2, b3 = eval_b2_b3(S1, [(1, gs), (1, gv), (6, gt)], 48.0, 8.0 * (gs + gv), gt)
    b1 = -S1
    a1 = 2.0 * (f_burm(gs) + f_burm(gv) + 6.0 * f_burm(gt))
    cs1, cv1, ct1 = (1.0 + gs) * S1, (1.0 + gv) * S1, (1.0 + gt) * (gs + gv - 2.0 * gt)
    b2_rg = 0.5 * (b1 ** 2 - a1 * b1 - cs1 - cv1 - 6.0 * ct1)
    sum_fln = ((f_burm(gs) + 0.5 * math.log(1.0 + gs))
               + (f_burm(gv) + 0.5 * math.log(1.0 + gv))
               + 6.0 * (f_burm(gt) + 0.5 * math.log(1.0 + gt)))
    dz2_int = -2.0 * (b3 + b1 * sum_fln)
    dz2_closed = S1 * (c_tilde_exact(gs) + c_tilde_exact(gv) + 6.0 * c_tilde_exact(gt)) + 48.0 * gt * (gt - li2(-gt))
    assert abs(b2 - b2_rg) < 1e-12 and abs(dz2_int - dz2_closed) < 1e-12
    print("[PASS] 1/eps^2 pole cancellation & closed-form two-loop zeta_z verified (<1e-12)")
    print("       for U(2), U(3), U(4), U(5), and split-valley U(2)xU(2).")

    # 2D. Verify typographical error in Burmistrov (2016) Eq. (34) / (2019) Eq. (42):
    #     c_printed(g) has (1+g)/(2g^2) ln^2(1+g) -> +1/2 at g->0, whereas exact c_tilde(g) -> 0.
    g_small = 1e-5
    c_printed_tilde = (2.0 + ((2.0 + 3.0 * g_small) / g_small) * li2(-g_small)
                       + ((1.0 + g_small) / (2.0 * g_small ** 2)) * (math.log(1.0 + g_small) ** 2))
    c_exact_small = c_tilde_exact(g_small)
    assert abs(c_printed_tilde - 0.5) < 1e-4 and abs(c_exact_small - (-2.0 * g_small)) < 1e-9
    print(f"[PASS] Confirmed typo in 1508.02006 Eq. (34) / 1901.10412 Eq. (42): at g={g_small:g},")
    print(f"       printed form gives {c_printed_tilde:.6f} (-> +1/2), exact Eq. (25) gives {c_exact_small:.3e} (-> -2g).")

    # 2E. Verify exact decoupled-valley limit of U(2)xU(2) at gs = gv = -1 -> U(2) at rho_1 = 2*rho
    rho_test, gt_test = 0.13, 2.3
    dz_u22_1 = rho_test * (-2.0 + 6.0 * gt_test)
    dz_u22_2 = (rho_test ** 2) * ((-2.0 + 6.0 * gt_test) * (2.0 * CS_EXACT + 6.0 * c_tilde_exact(gt_test))
                                  + 48.0 * gt_test * (gt_test - li2(-gt_test)))
    rho1 = 2.0 * rho_test
    dz_u2_1 = rho1 * (-1.0 + 3.0 * gt_test)
    dz_u2_2 = (rho1 ** 2) * ((-1.0 + 3.0 * gt_test) * (CS_EXACT + 3.0 * c_tilde_exact(gt_test))
                             + 12.0 * gt_test * (gt_test - li2(-gt_test)))
    assert abs(dz_u22_1 - dz_u2_1) < 1e-14 and abs(dz_u22_2 - dz_u2_2) < 1e-13
    print("[PASS] Decoupled-valley check: U(2)xU(2) at gamma_v = -1 equals U(2) at rho_1 = 2*rho identically.")

    # 2F. Verify exact N -> inf O(N^0) cancellation & closed-form O(1/N) formula:
    #     (d ln z / dy)_2 = (4 t^2 / N) * [ (4 + pi^2/6)*theta_2 + (5/18)*theta_2^3 ] + O(1/N^2)
    t_test, th_test = 0.4389992199, 0.5543549682
    coeff_1_over_N = 4.0 * (t_test ** 2) * ((4.0 + math.pi ** 2 / 6.0) * th_test + (5.0 / 18.0) * (th_test ** 3))
    N_big = 10000
    tB_big, g_big, M_big = 2.0 * t_test / N_big, th_test / N_big, N_big ** 2 - 1
    dz2_big = (tB_big ** 2) * ((-1.0 + M_big * g_big) * (CS_EXACT + M_big * c_tilde_exact(g_big))
                               + (N_big ** 2) * M_big * g_big * (g_big - li2(-g_big)))
    err_1N = abs(N_big * dz2_big - coeff_1_over_N)
    assert err_1N < 1e-3
    print(f"[PASS] Exact large-N expansion verified at N={N_big}: O(N^0) = 0 identically;")
    print(f"       N*(d ln z/dy)_2 = {N_big*dz2_big:.8f} vs closed-form {coeff_1_over_N:.8f} (diff={err_1N:.2e}).")

    # 2G. Exact audit of Punnoose & Finkel'stein (2005, cond-mat/0511305) Eqs. (4)-(6)
    c_t = (5.0 - math.pi ** 2 / 3.0) / 2.0
    c_th = (1.0 - math.pi ** 2 / 12.0) / 2.0
    print(f"\nPunnoose & Finkel'stein (2005) exact constants: c_t = {c_t:.10f}, c_theta = {c_th:.10f}")

    def pf_rhs(v, alpha):
        t, Th = v
        dt = t * (t * (alpha - Th) + (t ** 2) * (1.0 - alpha - alpha * Th + c_t * Th ** 2))
        dTh = t * (1.0 + alpha + alpha * Th) - 4.0 * (t ** 2) * ((1.0 + alpha) * Th + 0.5 * alpha * Th ** 2 + c_th * Th ** 3)
        return np.array([dt, dTh])

    pf_qcp = {}
    for alpha in [1.0, 0.0]:
        def eq_Th(Th):
            t = (Th - alpha) / (1.0 - alpha - alpha * Th + c_t * Th ** 2)
            return (1.0 + alpha + alpha * Th) - 4.0 * t * ((1.0 + alpha) * Th + 0.5 * alpha * Th ** 2 + c_th * Th ** 3)

        lo, hi = (0.5, 1.1) if alpha == 1.0 else (0.2, 1.0)
        Th_c = brentq(eq_Th, lo, hi, xtol=1e-15)
        t_c = (Th_c - alpha) / (1.0 - alpha - alpha * Th_c + c_t * Th_c ** 2)
        zeta = t_c * Th_c
        # Exact analytical Jacobian
        J = np.zeros((2, 2))
        eps = 1e-8
        for j in range(2):
            dv = np.zeros(2)
            dv[j] = eps
            J[:, j] = (pf_rhs([t_c, Th_c] + dv, alpha) - pf_rhs([t_c, Th_c] - dv, alpha)) / (2.0 * eps)
        lam_m, lam_p = np.sort(np.linalg.eigvals(J).real)
        z_nu_T = 1.0 / lam_p
        z_dyn_T = 2.0 / (1.0 - zeta)
        nu_T = (1.0 - zeta) / (2.0 * lam_p)
        z_nu_L = (1.0 + zeta) / lam_p
        pf_qcp[alpha] = (t_c, Th_c, zeta, lam_p, lam_m, z_nu_T, z_dyn_T, nu_T, z_nu_L)
        print(f"  alpha={int(alpha)}: t_c={t_c:.10f}, Theta_c={Th_c:.10f}, zeta={zeta:.10f}")
        print(f"           lam_+={lam_p:.8f}, lam_-={lam_m:.8f}, "
              f"z*nu(xi_T)={z_nu_T:.6f} (z_dyn={z_dyn_T:.6f}, nu={nu_T:.6f}), z*nu(2y)={z_nu_L:.6f}")

    assert abs(pf_qcp[1.0][0] - 0.3054702108) < 1e-8
    assert abs(pf_qcp[1.0][5] - 5.236911) < 1e-4
    assert abs(pf_qcp[0.0][0] - 0.4389992199) < 1e-8
    assert abs(pf_qcp[0.0][5] - 2.947571) < 1e-4

    # Check finite-N two-loop ratio at alpha = 0 PF QCP
    t_c0, Th_c0 = pf_qcp[0.0][0], pf_qcp[0.0][1]
    print("\nFinite-N two-loop breakdown at the alpha=0 PF (2005) QCP (t_c=0.43900, Theta_c=0.55435):")
    ratios_qcp = {}
    for N in [2, 4, 6, 10, 20, 100]:
        rho, gt, M = 2.0 * t_c0 / N, Th_c0 / N, N * N - 1
        dz1 = rho * (-1.0 + M * gt)
        dz2 = (rho ** 2) * ((-1.0 + M * gt) * (CS_EXACT + M * c_tilde_exact(gt))
                            + (N ** 2) * M * gt * (gt - li2(-gt)))
        rat = abs(dz2 / dz1)
        ratios_qcp[N] = rat
        print(f"  N={N:3d} (n_v={N//2:2d}): rho={rho:.5f}, gt={gt:.5f}, dz1={dz1:+.6f}, dz2={dz2:+.6f}, |dz2/dz1|={rat:.4f}")
    assert abs(ratios_qcp[4] - 1.7639) < 1e-3
    assert abs(ratios_qcp[2] - 3.7387) < 1e-3
    assert abs(ratios_qcp[6] - 1.0027) < 1e-3

    # Check SU(4) two-loop breakdown directly at T_max (gamma_2* = 0.4570851933 and 0.1393933141)
    g2_wl = brentq(lambda g: 3.0 - 15.0 * Phi(g), 0.1, 1.0, xtol=1e-15)
    g2_nowl = brentq(lambda g: 1.0 - 15.0 * Phi(g), 0.05, 0.5, xtol=1e-15)
    for lbl, g in [("SU(4) at T_max (WL, g2*=0.4571)", g2_wl), ("SU(4) at T_max (no WL, g2*=0.1394)", g2_nowl)]:
        S1 = -1.0 + 15.0 * g
        c2 = S1 * (CS_EXACT + 15.0 * c_tilde_exact(g)) + 240.0 * g * (g - li2(-g))
        rho_br_Tmax = S1 / c2
        print(f"  {lbl}: c2/S1 = {c2/S1:.4f}, |dz2/dz1|=1 at rho_max = {rho_br_Tmax:.5f}; "
              f"at rho_max=0.40 ratio = {0.40*c2/S1:.4f}")

    # 2H. Verify metallic-side asymptotics of PF (2005): t*z ~ C*Theta ~ C*ln(xi) for alpha=1
    #     vs t*z -> const for alpha=0 (refining PF 2005's statement z ~ 1/t for alpha=1).
    for alpha, t0, Th0 in [(1.0, 0.2, 1.2), (0.0, 0.3, 0.8)]:
        def ode_pf(xi, st):
            lnt, Th, lnz = st
            t = math.exp(lnt)
            return [
                t * (alpha - Th) + (t ** 2) * (1.0 - alpha - alpha * Th + c_t * Th ** 2),
                t * (1.0 + alpha + alpha * Th) - 4.0 * (t ** 2) * ((1.0 + alpha) * Th + 0.5 * alpha * Th ** 2 + c_th * Th ** 3),
                t * Th,
            ]
        sol = solve_ivp(ode_pf, [0.0, 1e6], [math.log(t0), Th0, 0.0], method="Radau",
                        rtol=1e-11, atol=1e-13, t_eval=[1e2, 1e4, 1e6])
        tz_vals = [math.exp(sol.y[0, i] + sol.y[2, i]) for i in range(3)]
        Th_vals = [sol.y[1, i] for i in range(3)]
        if alpha == 1.0:
            # Verify t*z grows logarithmically with xi while (t*z)/(Theta+2) stabilizes
            assert tz_vals[2] > 2.0 * tz_vals[0]
            ratios = [tz_vals[i] / (Th_vals[i] + 2.0) for i in range(3)]
            assert abs(ratios[2] - ratios[1]) / ratios[2] < 0.03
            print(f"[PASS] PF 2005 metallic asymptotics (alpha=1): t*z grows as {tz_vals[0]:.3f} -> {tz_vals[1]:.3f} -> {tz_vals[2]:.3f},")
            print(f"       while t*z/(Theta+2) converges ({ratios[0]:.4f} -> {ratios[1]:.4f} -> {ratios[2]:.4f}); D_qp ~ 1/ln(xi) -> 0.")
        else:
            assert abs(tz_vals[2] - tz_vals[1]) / tz_vals[2] < 1e-3
            print(f"[PASS] PF 2005 metallic asymptotics (alpha=0): t*z saturates to const {tz_vals[2]:.5f} (D_qp -> const > 0).")


# ---------------------------------------------------------------------------
# PILLAR 3: Multi-Scale Si(001) Flow, L_so Dichotomy & Phase Boundary
# ---------------------------------------------------------------------------
def two_loop_ratio(stage, rho, g2, gv=None):
    if stage == 1:
        S1 = -1.0 + 15.0 * g2
        dz1 = rho * S1
        dz2 = (rho ** 2) * (S1 * (CS_EXACT + 15.0 * c_tilde_exact(g2)) + 240.0 * g2 * (g2 - li2(-g2)))
    elif stage == 2:
        S1 = -1.0 + gv + 6.0 * g2
        dz1 = rho * S1
        dz2 = (rho ** 2) * (S1 * (CS_EXACT + c_tilde_exact(gv) + 6.0 * c_tilde_exact(g2))
                            + 48.0 * g2 * (g2 - li2(-g2)))
    elif stage == 3:
        S1 = -1.0 + 3.0 * g2
        dz1 = rho * S1
        dz2 = (rho ** 2) * (S1 * (CS_EXACT + 3.0 * c_tilde_exact(g2)) + 12.0 * g2 * (g2 - li2(-g2)))
    else:
        raise ValueError(stage)
    return abs(dz2 / dz1) if abs(dz1) > 1e-12 else float("inf")


def run_si_multiscale(rho_max, model="A", T_max=2.3, T_v=0.5, T_perp=0.2,
                      self_consistent_T=True, m_ratio=1.0, L_so_um=36.459):
    """
    Integrate 3-stage Si(001)-MOSFET RG from T_max (y=0) through T_v (Stage 1 -> Stage 2)
    and T_perp (Stage 2 -> Stage 3) to Stoner runaway y* and spin-orbit scale L_so.
    model='A': full WL (c0 = 3, 3, 2);
    model='B': hybrid WL per Punnoose et al. 2010 (c0 = 3, 1, 1);
    model='C': no WL / alpha=0 (c0 = 1, 1, 1).
    """
    if model == "A":
        c0_1, c0_2, c0_3 = 3.0, 3.0, 2.0
    elif model == "B":
        c0_1, c0_2, c0_3 = 3.0, 1.0, 1.0
    elif model == "C":
        c0_1, c0_2, c0_3 = 1.0, 1.0, 1.0
    else:
        raise ValueError(model)

    g2_max = brentq(lambda g: c0_1 - 15.0 * Phi(g), 0.01, 2.0, xtol=1e-14)
    m_eff = m_ratio * M_SI
    D_max = HBAR / (4.0 * math.pi * m_eff * rho_max)
    L_max = math.sqrt(HBAR * D_max / (KB * T_max))
    y_so = math.log((L_so_um * 1e-6) / L_max)

    def temp_of(y, rho, lnz):
        if self_consistent_T:
            return T_max * (rho_max / rho) * math.exp(-lnz - 2.0 * y)
        return T_max * math.exp(-2.0 * y)

    # Stage 1: SU(4)
    def ode1(y, st):
        r, g, _ = st
        return [2.0 * r ** 2 * (c0_1 - 15.0 * Phi(g)), r * (1.0 + g) ** 2, r * (15.0 * g - 1.0)]

    def ev_Tv(y, st):
        return temp_of(y, st[0], st[2]) - T_v
    ev_Tv.terminal = True
    ev_Tv.direction = -1
    sol1 = solve_ivp(ode1, [0.0, 1e4], [rho_max, g2_max, 0.0], events=[ev_Tv],
                     rtol=1e-12, atol=1e-14, max_step=0.05)
    y_v = float(sol1.t[-1])
    rho_v, g2_v, lnz_v = [float(x) for x in sol1.y[:, -1]]

    # Stage 2: Split-valley SU(2) x SU(2)
    def ode2(y, st):
        r, g2, gv, _ = st
        return [
            2.0 * r ** 2 * (c0_2 - Phi(gv) - 6.0 * Phi(g2)),
            r * (1.0 + g2) * (1.0 + 2.0 * g2 - gv),
            r * (1.0 + gv) * (1.0 - gv - 6.0 * g2),
            r * (-1.0 + gv + 6.0 * g2),
        ]

    def ev_Tp(y, st):
        return temp_of(y, st[0], st[3]) - T_perp
    ev_Tp.terminal = True
    ev_Tp.direction = -1
    sol2 = solve_ivp(ode2, [y_v, y_v + 1e4], [rho_v, g2_v, g2_v, lnz_v], events=[ev_Tp],
                     rtol=1e-12, atol=1e-14, max_step=0.05)
    y_p = float(sol2.t[-1])
    rho_p, g2_p, gv_p, lnz_p = [float(x) for x in sol2.y[:, -1]]

    # Stage 3: Valley-mixed SU(2) (K=1) using exact closed-form dilogarithm first integrals
    J_p = J_dilog(g2_p)
    u_p = 1.0 / (1.0 + g2_p)

    def rho3(g2):
        return rho_p * math.exp(2.0 * c0_3 * (u_p - 1.0 / (1.0 + g2)) - 6.0 * (J_dilog(g2) - J_p))

    def lnz3(g2):
        return lnz_p + 3.0 * math.log((1.0 + g2) / (1.0 + g2_p)) + 4.0 * (1.0 / (1.0 + g2) - u_p)

    rho_inf = rho_p * math.exp(2.0 * c0_3 * u_p - 6.0 * (J_INF - J_p))

    def inv_rho3_u(u):
        if u <= 1e-14:
            return 1.0 / rho_inf
        return 1.0 / rho3(1.0 / u - 1.0)

    dy3, _ = quad(inv_rho3_u, 0.0, u_p, epsabs=1e-13, epsrel=1e-13)
    y_star = y_p + dy3
    L_star_um = L_max * math.exp(y_star) * 1e6

    # Stage 3 Stoner loop breakdown 4 * rho * g2 = 1
    if 4.0 * rho_p * g2_p >= 1.0:
        y_4rg = y_p
    else:
        g_hi = max(2.0 * g2_p, 2.0)
        while 4.0 * rho3(g_hi) * g_hi < 1.0:
            g_hi *= 2.0
        g_4rg = brentq(lambda g: 4.0 * rho3(g) * g - 1.0, g2_p, g_hi, xtol=1e-13)
        dy_4rg, _ = quad(inv_rho3_u, 1.0 / (1.0 + g_4rg), u_p, epsabs=1e-13, epsrel=1e-13)
        y_4rg = y_p + dy_4rg
    L_4rg_um = L_max * math.exp(y_4rg) * 1e6

    # Evaluate exact state at L_so if L_p < L_so < L*
    state_so = None
    if y_p < y_so < y_star:
        target = y_so - y_p
        u_so = brentq(lambda u: quad(inv_rho3_u, u, u_p, epsabs=1e-12, epsrel=1e-12)[0] - target,
                      0.0, u_p, xtol=1e-13)
        if u_so <= 1e-12:
            state_so = None
        else:
            g2_so = 1.0 / u_so - 1.0
            rho_so = rho3(g2_so)
            lnz_so = lnz3(g2_so)
            T_so = temp_of(y_so, rho_so, lnz_so)
            r_max_1 = max(two_loop_ratio(1, sol1.y[0, i], sol1.y[1, i]) for i in range(len(sol1.t)))
            r_max_2 = max(two_loop_ratio(2, sol2.y[0, i], sol2.y[1, i], sol2.y[2, i]) for i in range(len(sol2.t)))
            g_grid = np.geomspace(max(g2_p, 1e-6), g2_so, 150)
            r_max_3 = max(two_loop_ratio(3, rho3(g), g) for g in g_grid)
            # Stage 4: symplectic class AII + long-range Coulomb (1901.10412 Eq. (29)-(30)):
            # d rho/dy = +rho^2, d ln z/dy = -rho => rho*z = const => T(L)/T_so = (L_so/L)^2.
            dy_loc = 1.0 / rho_so - 1.0
            L_loc_m = (L_so_um * 1e-6) * math.exp(dy_loc)
            T_loc_K = T_so * math.exp(-2.0 * dy_loc)
            state_so = {
                "g2_so": g2_so, "rho_so": rho_so, "z_so": math.exp(lnz_so), "T_so_K": T_so,
                "max_2L_ratio": max(r_max_1, r_max_2, r_max_3), "stoner_4rg": 4.0 * rho_so * g2_so,
                "dy_loc": dy_loc, "L_loc_m": L_loc_m, "T_loc_K": T_loc_K,
            }

    return {
        "L_max_nm": L_max * 1e9, "y_v": y_v, "y_p": y_p, "rho_p": rho_p, "g2_p": g2_p,
        "z_p": math.exp(lnz_p), "y_star": y_star, "L_star_um": L_star_um, "rho_inf": rho_inf,
        "L_4rg_um": L_4rg_um, "state_so": state_so,
    }


def verify_pillar3(univ):
    print("\n" + "=" * 78)
    print("PILLAR 3: SPIN-ORBIT DICHOTOMY & Si(001)-MOSFET PHASE BOUNDARY")
    print("=" * 78)

    # 3A. Verify Wilamowski & Jantsch (2002, cond-mat/0110342) L_so conversion
    #     Eq. (1): H = g_0 mu_B H_ex sigma + alpha (k x sigma) z_hat with sigma = S = sigma_Pauli/2,
    #     alpha_WJ = 1.1e-12 eV cm => Punnoose-Finkel'stein p_so = m * alpha_WJ / hbar^2.
    alpha_WJ = 1.1e-12 * EV * 1e-2  # J m
    L_so_WJ = (HBAR ** 2) / (M_SI * alpha_WJ)
    L_so_WJ_um = L_so_WJ * 1e6
    # Cross-check H_BR at n_s = 4e11 cm^-2 against Wilamowski & Jantsch p. 3 (~100 G)
    mu_B = 9.2740100783e-24  # J / T
    k_F_check = math.sqrt(math.pi * 4.0e15)  # m^-1 (g_v = 2)
    H_BR_G = (alpha_WJ * k_F_check / (2.0 * mu_B)) * 1e4
    assert abs(L_so_WJ_um - 36.4594) < 1e-3
    assert 100.0 <= H_BR_G <= 110.0
    print(f"[PASS] Wilamowski & Jantsch (2002) check: H_BR(4e11 cm^-2) = {H_BR_G:.1f} G (paper: ~100 G);")
    print(f"       RG-invariant spin-orbit length L_so = hbar^2/(m*alpha_WJ) = {L_so_WJ_um:.4f} um")
    print(f"       (and {L_so_WJ_um/2.0:.4f} um if alpha_WJ is read in Pauli-matrix convention).")

    # 3B. Verify collapse of L* at benchmark rho_max = 0.40 (n_s = 9.14e10 cm^-2, 0910.5510 Fig. 2)
    dy_su4_wl = univ["SU4_WL"][2] / 0.40
    log10_su4 = dy_su4_wl / math.log(10.0)
    rA_04 = run_si_multiscale(0.40, model="A", L_so_um=L_so_WJ_um)
    rB_04 = run_si_multiscale(0.40, model="B", L_so_um=L_so_WJ_um)
    rA_04_naive = run_si_multiscale(0.40, model="A", self_consistent_T=False, L_so_um=L_so_WJ_um)
    print(f"\nBenchmark collapse at rho_max = 0.40 (T_max=2.3 K, T_v=0.5 K, T_perp=0.2 K):")
    print(f"  Pure SU(4) WL:  Delta y* = {dy_su4_wl:.1f}  (L*/L_max = 10^{log10_su4:.1f})")
    print(f"  Real Si Mod A:  y* = {rA_04['y_star']:.4f}, L* = {rA_04['L_star_um']:.4f} um (rho_inf = {rA_04['rho_inf']:.4f})")
    print(f"  Real Si Mod B:  y* = {rB_04['y_star']:.4f}, L* = {rB_04['L_star_um']:.4f} um (rho_inf = {rB_04['rho_inf']:.4f})")
    print(f"  Naive xi=2y A:  y* = {rA_04_naive['y_star']:.4f}, L* = {rA_04_naive['L_star_um']:.4f} um, "
          f"T* = {2.3*math.exp(-2*rA_04_naive['y_star'])*1e3:.3f} mK")
    assert rA_04["L_star_um"] < 0.25 and rB_04["L_star_um"] < 3.5

    # 3C. Verify Stage 4 symplectic class AII + long-range Coulomb exact 1-loop invariant rho*z = const
    #     From Burmistrov (2019, 1901.10412) Eq. (29)-(30): at gamma_11 = -1, F(-1, x) = 1/2
    #     => d sigma_xx/dy = -1/pi => d rho/dy = +rho^2, d ln z/dy = -rho => d(rho*z)/dy = 0.
    rho_so_t, z_so_t = 0.04, 2.0
    sol4 = solve_ivp(lambda y, st: [st[0] ** 2, -st[0] * st[1]], [0.0, 10.0],
                     [rho_so_t, z_so_t], rtol=1e-13, atol=1e-15)
    err_rz4 = max(abs(sol4.y[0, i] * sol4.y[1, i] - rho_so_t * z_so_t) for i in range(len(sol4.t)))
    rho_exact_4 = rho_so_t / (1.0 - rho_so_t * 10.0)
    assert err_rz4 < 1e-13 and abs(sol4.y[0, -1] - rho_exact_4) < 1e-12
    print(f"[PASS] Stage 4 (symplectic AII + Coulomb) exact 1-loop invariant rho*z = const verified (err={err_rz4:.2e}).")

    # 3D. Exact phase boundary rho_crit(L_so) across L_so and Models A, B, C
    print("\nPhase boundaries rho_crit(L_so) at T_max=2.3 K, T_v=0.5 K, T_perp=0.2 K, m*=0.19 m_e:")
    bounds = {}
    for model in ["A", "B", "C"]:
        print(f"  Model {model}:")
        for L_so in [5.0, 18.230, L_so_WJ_um, 100.0, 500.0]:
            rm_star = brentq(lambda rm: math.log(run_si_multiscale(rm, model=model, L_so_um=L_so)["L_star_um"] / L_so),
                             0.01, 0.8, xtol=1e-10)
            rm_4rg = brentq(lambda rm: math.log(run_si_multiscale(rm, model=model, L_so_um=L_so)["L_4rg_um"] / L_so),
                            0.01, 0.8, xtol=1e-10)
            if model in ("A", "B"):
                def f2L(rm):
                    res = run_si_multiscale(rm, model=model, L_so_um=L_so)
                    return 10.0 if res["state_so"] is None else (res["state_so"]["max_2L_ratio"] - 1.0)
                rm_2L = brentq(f2L, 0.01, min(rm_star - 1e-4, 0.13143), xtol=1e-8)
                s2L = f"{rm_2L:.5f} ({rm_2L*math.pi:.3f} h/e^2)"
            else:
                rm_2L = None
                s2L = "N/A (g2 passes 1/3)"
            bounds[(model, round(L_so, 2))] = (rm_star, rm_4rg, rm_2L)
            print(f"    L_so={L_so:7.3f} um: rho_crit*={rm_star:.5f} ({rm_star*math.pi:.3f} h/e^2), "
                  f"rho_crit^(4rg)={rm_4rg:.5f} ({rm_4rg*math.pi:.3f} h/e^2), rho_crit^(2L)={s2L}")

    # Verify monotonicity in L_so and Model ordering
    assert bounds[("A", 36.46)][2] < bounds[("A", 36.46)][1] < bounds[("A", 36.46)][0]
    assert bounds[("A", 36.46)][0] < bounds[("B", 36.46)][0] < bounds[("C", 36.46)][0]
    assert abs(bounds[("A", 36.46)][0] - 0.09444) < 1e-4
    assert abs(bounds[("A", 36.46)][2] - 0.04720) < 1e-4
    assert abs(bounds[("B", 36.46)][0] - 0.23779) < 1e-4
    assert abs(bounds[("B", 36.46)][2] - 0.10858) < 1e-4

    # 3E. Proven perturbative re-entrant localization predictions at L_so = 36.459 um
    print(f"\nProven perturbative re-entrant localization regime at L_so = {L_so_WJ_um:.3f} um:")
    for model, rm_list in [("A", [0.04, 0.03]), ("B", [0.10, 0.08, 0.06, 0.04])]:
        for rm in rm_list:
            res = run_si_multiscale(rm, model=model, L_so_um=L_so_WJ_um)
            s = res["state_so"]
            assert s is not None and s["max_2L_ratio"] < 1.0 and s["stoner_4rg"] < 1.0
            print(f"  Mod {model}, rho_max={rm:.2f}: rho(L_so)={s['rho_so']:.5f}, g2(L_so)={s['g2_so']:.4f}, "
                  f"z(L_so)={s['z_so']:.3f}, T_s^eff={s['T_so_K']*1e6:.3f} uK, "
                  f"max|dz2/dz1|={s['max_2L_ratio']:.3f} < 1, 4rg={s['stoner_4rg']:.3f} < 1, "
                  f"L_loc={s['L_loc_m']:.2e} m")

    # 3F. Parameter sensitivity sweep across published Si(001) ranges
    print(f"\nSensitivity sweep at L_so = {L_so_WJ_um:.3f} um:")
    for Tv, Tp, mr, Tmax, sc in [
        (0.5, 0.20, 1.0, 2.3, True),
        (0.4, 0.36, 1.0, 2.3, True),
        (0.7, 0.36, 1.0, 2.3, True),
        (0.5, 0.20, 2.0, 2.3, True),
        (0.5, 0.20, 3.0, 2.3, True),
        (0.5, 0.20, 1.0, 5.0, True),
        (0.5, 0.20, 1.0, 10.0, True),
        (0.5, 0.20, 1.0, 2.3, False),
    ]:
        rmA_s = brentq(lambda rm: math.log(run_si_multiscale(rm, "A", Tmax, Tv, Tp, sc, mr, L_so_WJ_um)["L_star_um"] / L_so_WJ_um), 0.01, 0.8, xtol=1e-9)
        rmA_4 = brentq(lambda rm: math.log(run_si_multiscale(rm, "A", Tmax, Tv, Tp, sc, mr, L_so_WJ_um)["L_4rg_um"] / L_so_WJ_um), 0.01, 0.8, xtol=1e-9)
        rmB_s = brentq(lambda rm: math.log(run_si_multiscale(rm, "B", Tmax, Tv, Tp, sc, mr, L_so_WJ_um)["L_star_um"] / L_so_WJ_um), 0.01, 0.8, xtol=1e-9)
        rmB_4 = brentq(lambda rm: math.log(run_si_multiscale(rm, "B", Tmax, Tv, Tp, sc, mr, L_so_WJ_um)["L_4rg_um"] / L_so_WJ_um), 0.01, 0.8, xtol=1e-9)
        print(f"  Tv={Tv:.1f}, Tp={Tp:.2f}, m*/mb={mr:.1f}, Tmax={Tmax:4.1f}, scT={str(sc):5s} | "
              f"ModA: rm*={rmA_s:.4f}, rm_4rg={rmA_4:.4f} | ModB: rm*={rmB_s:.4f}, rm_4rg={rmB_4:.4f}")


def main():
    t0 = time.perf_counter()
    univ = verify_pillar1()
    verify_pillar2()
    verify_pillar3(univ)
    dt = time.perf_counter() - t0
    print("\n" + "=" * 78)
    print(f"ALL VERIFICATION CHECKS PASSED SUCCESSFULLY in {dt:.2f} s.")
    print("=" * 78)


if __name__ == "__main__":
    main()
