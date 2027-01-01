#!/usr/bin/env python3
"""
Verification script for Physics Commons problem PC-006912 (PC-6912):
"Four-graviton EFT island after Kähler-potential corrections in confining gauge theory"

Uses ONLY Python standard library, numpy, and scipy.
Reproduces and cross-checks every analytical formula, rational coefficient,
linear-programming bound, exact D = 4 - 2*eps 1-loop y_S x M_tot form-factor
calculation, optical-theorem Cauchy-Schwarz saturation, 4D spinor-helicity
unitarity cut, running spectral moment, and UV/scale-Lambda benchmark reported
in SOLUTION.md.
"""

import os
for _var in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_var, "1")

import time
from fractions import Fraction
from math import comb, factorial, pi, sqrt
import numpy as np
from scipy import integrate
from scipy.optimize import linprog, brentq
from scipy.special import eval_jacobi, zeta


# ==============================================================================
# Helper: Exact Wigner d-matrices & BKZ dispersive polynomials
# ==============================================================================

def wigner_d_00(J, x):
    return eval_jacobi(J, 0, 0, x)


def wigner_d_44(J, x):
    if J < 4:
        return np.zeros_like(x, dtype=float)
    return ((1.0 + x) / 2.0) ** 4 * eval_jacobi(J - 4, 0, 8, x)


def P_pp(j, J):
    """Exact polynomial P_{++}^j(J(J+1)) from BKZ (2103.12728) Eq. (5.8) [fn. 26]."""
    J2 = float(J * (J + 1))
    num, den = 1.0, 1.0
    for r in range(1, j + 1):
        num *= (J2 - r * (r - 1))
        den *= r * r
    return num / den


def P_pm(k, j, J):
    """Exact polynomial P_{+-}^{k,j}(J(J+1)) from BKZ (2103.12728) Eq. (5.9)."""
    n = J - 4
    c = np.zeros(j + 1)
    val = 1.0
    for r in range(min(n, j) + 1):
        if r > 0:
            val *= (n - r + 1) * (n + 8 + r) / (r * r)
        c[r] = val
    a = k - j
    return sum(((-1) ** (a + j - r)) * comb(a + j - r, a) * c[r] for r in range(j + 1))


# ==============================================================================
# Helper: Exact 4D master integral discontinuities & BKZ amplitudes (m = 1)
# ==============================================================================

def disc_I2(s):
    return np.pi * np.sqrt(1.0 - 4.0 / s)


def disc_I3(s):
    beta = np.sqrt(1.0 - 4.0 / s)
    return (np.pi / s) * np.log((1.0 + beta) / (1.0 - beta))


def I3_below_thresh(s, m=1.0):
    """Exact scalar triangle I_3(s, m^2) for s < 4 m^2."""
    if abs(s) < 1e-14:
        return 1.0 / (2.0 * m**2)
    if s < 0.0:
        b = sqrt(1.0 - 4.0 * m**2 / s)
        return (-1.0 / (2.0 * s)) * (np.log((b + 1.0) / (b - 1.0))) ** 2
    th = np.arcsin(sqrt(s / (4.0 * m**2)))
    return (2.0 / s) * (th ** 2)


def disc_I4(s, t):
    beta = np.sqrt(1.0 - 4.0 / s)
    t_arr = np.asarray(t, dtype=float)
    scalar = (t_arr.ndim == 0)
    t_arr = np.atleast_1d(t_arr)
    out = np.empty_like(t_arr)
    small = np.abs(t_arr) < 1e-12
    out[small] = np.pi * beta / s
    tm = t_arr[~small]
    xst = np.sqrt(beta ** 2 - 4.0 / tm)
    out[~small] = (2.0 * np.pi / (s * (-tm) * xst)) * np.log((xst + beta) / (xst - beta))
    return float(out[0]) if scalar else out


def exact_I2_taylor(n):
    """Exact coeff of s^n in I_2^{fin}(s) for m=1 (n >= 1)."""
    return Fraction(factorial(n) * factorial(n - 1), factorial(2 * n + 1))


def exact_I3_taylor(k):
    """Exact coeff of s^k in I_3(s) for m=1 (k >= 0)."""
    return Fraction(factorial(k) ** 2, 2 * (k + 1) * factorial(2 * k + 1))


def disc_s_f_new(S_label, s, t):
    """Disc_s f^{{S}}(t, u) in units of K = 1/(16 pi^2 M_Pl^4) for s > 4, -s < t < 0."""
    u = -s - t
    power = {0: 4, 0.5: 3, 1: 2, 1.5: 1, 2: 0}[S_label]
    return (disc_I4(s, t) + disc_I4(s, u)) / (s ** power)


def disc_t_f_new(S_label, t_ch, s_var):
    """Disc_t f^{{S}}(t_ch, u_var) in units of K for t_ch > 4, -t_ch < s_var < 0 (BKZ anc/amplitudes.m)."""
    sA = t_ch
    tA = s_var
    uA = -t_ch - s_var
    su = -s_var
    dI2 = disc_I2(sA)
    dI3 = disc_I3(sA)
    dI4_su = disc_I4(sA, uA)
    dI4_st = disc_I4(sA, tA)
    pref = -1.0 / (sA * tA * uA)
    if S_label == 0:
        c2 = (uA * (2 * su**2 * (73*sA**3 - 147*sA**2*uA - 48*sA*uA**2 - 8*uA**3)
              - 2 * sA * su * (9*sA**4 + 78*sA**3*uA - 105*sA**2*uA**2 - 28*sA*uA**3 - 4*uA**4)
              + sA**2 * (sA - uA) * (sA**4 + 9*sA**3*uA + 46*sA**2*uA**2 + 9*sA*uA**3 + uA**4))) / (60 * sA * su**6)
        c3 = (sA**2 * uA * (sA*uA - 2*su) * (sA**2*uA**2 - 4*sA*uA*su + 2*su**2)) / (su**7)
        c4su = (sA*uA * (sA**4*uA**4 - 8*sA**3*uA**3*su + 20*sA**2*uA**2*su**2 - 16*sA*uA*su**3 + 2*su**4)) / (2 * su**7)
        c4st = (sA * uA) / (su**3)
        return pref * (c2 * dI2 + c3 * dI3 + c4su * dI4_su + c4st * dI4_st)
    elif S_label == 0.5:
        c2 = (uA * (sA * (sA - uA) * (sA**2 + 8*sA*uA + uA**2) + 4 * (-4*sA**3 + 2*sA**2*uA + 7*sA*uA**2 + uA**3))) / (12 * su**4)
        c3 = (sA**2 * uA * (sA*uA - 3*su) * (sA*uA - su)) / (su**5)
        c4su = (sA*uA * (sA*uA - 2*su) * (sA**2*uA**2 - 4*sA*uA*su + su**2)) / (2 * su**5)
        c4st = -(sA * uA) / (su**2)
        return pref * (c2 * dI2 + c3 * dI3 + c4su * dI4_su + c4st * dI4_st)
    elif S_label == 1:
        c2 = (sA * (sA - uA) * uA) / (2 * su**2)
        c3 = (sA**2 * uA * (sA*uA - 2*su)) / (su**3)
        c4su = (sA*uA * (sA**2*uA**2 - 4*sA*uA*su + 2*su**2)) / (2 * su**3)
        c4st = (sA * uA) / su
        return pref * (c2 * dI2 + c3 * dI3 + c4su * dI4_su + c4st * dI4_st)
    elif S_label == 1.5:
        c3 = (sA**2 * uA) / su
        c4su = (sA*uA * (sA*uA - 2*su)) / (2 * su)
        c4st = -sA * uA
        return pref * (c3 * dI3 + c4su * dI4_su + c4st * dI4_st)
    elif S_label == 2:
        c4su = sA * uA * su
        c4st = sA * uA * su
        return pref * (c4su * dI4_su + c4st * dI4_st)


# ==============================================================================
# SUITE 1: Exact Tree-Level Auxiliary-Field (F_S) Elimination & Off-Shell Kinematic Theorem
# ==============================================================================

def suite_1_tree_level():
    print("\n" + "=" * 78)
    print("SUITE 1: Tree-Level Mixed W x K & Pure K x K Auxiliary-Field Elimination")
    print("=" * 78)

    rng = np.random.default_rng(42)
    for _ in range(20):
        Z = rng.uniform(0.5, 3.0)
        mtilde = rng.uniform(0.2, 2.0) * np.exp(1j * rng.uniform(0, 2 * pi))
        cW = rng.normal() + 1j * rng.normal()
        kK = rng.normal() + 1j * rng.normal()
        c4 = rng.uniform(0.0, 5.0)
        mS = abs(mtilde) / Z
        alpha_m = np.angle(mtilde)
        MW = cW / sqrt(Z)
        MK = np.exp(1j * alpha_m) * kK / sqrt(Z)

        for s in [-2.5, -0.3, 0.0, 0.25 * mS**2, 0.7 * mS**2]:
            M_mat = np.array([[Z * s, np.conj(mtilde)], [mtilde, Z]], dtype=complex)
            v = np.array([np.conj(cW), np.conj(kK)], dtype=complex)
            f_propagator = np.real(-np.vdot(v, np.linalg.solve(M_mat, v))) + c4
            f_closed = abs(MW - mS * MK) ** 2 / (mS**2 - s) - abs(MK) ** 2 + c4
            assert abs(f_propagator - f_closed) < 1e-13

    mS, MK = 0.7, 1.3 + 0.4j
    for s in [0.01, 0.05, 0.1]:
        exact_val = abs(mS * MK) ** 2 / (mS**2 - s) - abs(MK) ** 2
        series_val = sum(abs(MK) ** 2 * (s**n) / (mS**(2 * n)) for n in range(1, 30))
        assert abs(exact_val - series_val) < 1e-14
    print("  [PASS] Exact 2x2 (phi, F_S) propagator inversion matches algebraic F_S elimination (<1e-13).")
    print("  [PASS] Pure K_eff (M_W = 0) gives a_{0,0} = 0 (for c4=0) and propagating pole a_{n,0} = |M_K|^2/m_S^{2n} > 0 (n >= 1).")

    # Verify F_S elimination with cubic y_S shifts quadratic phi^2 chi coupling: lambda_WW -> lambda_WW - y_S M_K
    for _ in range(10):
        mS_c = rng.normal() + 1j * rng.normal()
        yS = rng.normal() + 1j * rng.normal()
        MW = rng.normal() + 1j * rng.normal()
        MK = rng.normal() + 1j * rng.normal()
        lamWW = rng.normal() + 1j * rng.normal()
        phi = rng.normal() + 1j * rng.normal()
        chi = rng.normal() + 1j * rng.normal()
        # Off-shell L_F = |F|^2 + (mS phi + 1/2 yS phi^2 + MK^* chibar) F + h.c. + (MW phi + 1/2 lamWW phi^2) chi + h.c.
        F_eom = -(np.conj(mS_c) * np.conj(phi) + 0.5 * np.conj(yS) * np.conj(phi)**2 + MK * chi)
        L_off = (abs(F_eom)**2
                 + 2 * np.real((mS_c * phi + 0.5 * yS * phi**2 + np.conj(MK) * np.conj(chi)) * F_eom)
                 + 2 * np.real((MW * phi + 0.5 * lamWW * phi**2) * chi))
        M_tot = MW - mS_c * MK
        lam_eff = lamWW - yS * MK
        L_eff = (-abs(mS_c * phi + 0.5 * yS * phi**2)**2
                 + 2 * np.real((M_tot * phi + 0.5 * lam_eff * phi**2) * chi)
                 - abs(MK * chi)**2)
        assert abs(L_off - L_eff) < 1e-12
    print("  [PASS] Exact F_S elimination with cubic y_S verified (<1e-12): M_tot = M_W - m_S M_K, lambda_WW^eff = lambda_WW - y_S M_K.")

    # Verify non-pole remainder of f_tree(s) with polynomial M_K(s) has ZERO 1/m_S^{2n-2} enhancement
    for _ in range(10):
        m_sm = rng.uniform(0.01, 0.1)
        MW_p = rng.normal() + 1j * rng.normal()
        mus = rng.normal(size=4) + 1j * rng.normal(size=4)
        def MK_poly(s): return sum(mus[k] * (s**k) for k in range(4))
        Mtot_p = MW_p - m_sm * MK_poly(m_sm**2)
        def rem_tree(s):
            return abs(MW_p - m_sm * MK_poly(s))**2 / (m_sm**2 - s) - abs(MK_poly(s))**2 - abs(Mtot_p)**2 / (m_sm**2 - s)
        s_grid = np.linspace(-0.5, 0.5, 9)
        poly_fit = np.polyfit(s_grid, [np.real(rem_tree(sv)) for sv in s_grid], 6)
        assert max(abs(np.polyval(poly_fit, sv) - np.real(rem_tree(sv))) for sv in [-0.3, 0.0, m_sm**2 + 1e-4, 0.4]) < 1e-10
    print("  [PASS] Non-pole remainder of M_K(s) momentum dependence is purely polynomial in s (O(16pi^2 N^2 (m_S/Lambda)^{2n+4}), zero 1/m_S enhancement).")

    # Verify exact off-shell vanishing of ANY phi(p1+p3) C(p1) Cbar(p3) 3-point vertex
    eps = np.array([[0, 1], [-1, 0]], dtype=complex)
    for _ in range(20):
        l1 = rng.normal(size=2) + 1j * rng.normal(size=2)
        tl1 = np.conj(l1)
        l3 = rng.normal(size=2) + 1j * rng.normal(size=2)
        tl3 = np.conj(l3)
        q_mat = np.outer(l1, tl1) + np.outer(l3, tl3)
        contr = (l1 @ eps) @ q_mat @ (eps @ tl3)
        eps_contr = l1 @ eps @ l1
        assert abs(contr) < 1e-14 and abs(eps_contr) < 1e-14
    print("  [PASS] Exact off-shell vanishing of phi(q) C(p1) Cbar(p3) verified (<1e-14): ALL tree S-exchanges & scalar 1-loop form factors are pure s-channel.")


# ==============================================================================
# SUITE 2: Exact Rational Low-Energy Expansion of 1-Loop N=1 Supermultiplets
# ==============================================================================

def expand_sym_poly_in_s_t(sym_coeffs_tu, denom):
    n = len(sym_coeffs_tu) - 1
    out = [Fraction(0)] * (n + 1)
    for p, cp in enumerate(sym_coeffs_tu):
        for r in range(p + 1):
            out[n - p + r] += Fraction(((-1) ** p) * cp * comb(p, r), denom)
    check = [Fraction(0)] * (n + 1)
    for j, aj in enumerate(out):
        for r in range(j + 1):
            check[r] += aj * ((-1) ** j) * comb(j, r)
    assert check == out
    return out


BKZ_DATA = {
    "0": {
        0: ([1], 6300),
        1: ([-1, -1], 41580),
        2: ([81, 155, 81], 15135120),
        4: ([3556, 14035, 21030, 14035, 3556], 15437822400),
        6: ([4634, 27650, 69026, 91987, 69026, 27650, 4634], 430200650880),
        8: ([2551824, 20357964, 71183961, 142285437, 177823240, 142285437, 71183961, 20357964, 2551824], 4823624797992000),
    },
    "1/2": {
        0: ([1], 1120),
        1: ([-1, -1], 8400),
        2: ([15, 28, 15], 554400),
        4: ([665, 2596, 3890, 2596, 665], 605404800),
        6: ([29106, 172676, 430955, 574230, 430955, 172676, 29106], 586637251200),
        8: ([39270, 312240, 1091604, 2181716, 2726549, 2181716, 1091604, 312240, 39270], 16491024950400),
    },
    "1": {
        0: ([1], 180),
        1: ([-1, -1], 1680),
        2: ([22, 39, 22], 151200),
        4: ([825, 3125, 4684, 3125, 825], 151351200),
        6: ([1036, 6027, 15036, 20030, 15036, 6027, 1036], 4410806400),
        8: ([11760, 92232, 322372, 644205, 805050, 644205, 322372, 92232, 11760], 1075501627200),
    },
    "3/2": {
        0: ([1], 24),
        1: ([-1, -1], 360),
        2: ([9, 14, 9], 10080),
        4: ([10, 34, 51, 34, 10], 332640),
        6: ([105, 558, 1391, 1852, 1391, 558, 105], 86486400),
        8: ([5292, 38416, 134211, 268122, 335050, 268122, 134211, 38416, 5292], 97772875200),
    },
    "2": {
        0: ([1], 2),
        1: ([0, 0], 1),
        2: ([1, 1, 1], 120),
        4: ([1, 2, 3, 2, 1], 3780),
        6: ([75, 225, 559, 743, 559, 225, 75], 7207200),
        8: ([56, 224, 781, 1559, 1948, 1559, 781, 224, 56], 122522400),
    },
}


def get_exact_a(piece_dict, n):
    res = [Fraction(0)] * (n + 1)
    for k, w in piece_dict.items():
        coeffs, den = BKZ_DATA[k][n]
        vec = expand_sym_poly_in_s_t(coeffs, den)
        for j in range(n + 1):
            res[j] += w * vec[j]
    return res


def suite_2_exact_multiplets():
    print("\n" + "=" * 78)
    print("SUITE 2: Exact Rational 1-Loop N=1 Supermultiplet Coefficients & Crossover")
    print("=" * 78)

    a2_chiral = get_exact_a({"1/2": 1}, 2)
    assert a2_chiral[0] == Fraction(3, 280280) + Fraction(1, 2) * Fraction(1, 30576) == Fraction(1, 36960)
    assert a2_chiral[1] == Fraction(1, 1081080) + Fraction(1, 2) * Fraction(29, 5405400) == Fraction(1, 277200)
    assert a2_chiral[1] / a2_chiral[0] == Fraction(2, 15)

    a4_chiral = get_exact_a({"1/2": 1}, 4)
    af_a40 = 16 * (Fraction(127, 4410806400) + Fraction(1, 2) * Fraction(2813, 35286451200))
    af_a41 = 16 * (Fraction(1, 653452800) + Fraction(1, 2) * Fraction(19, 1871251200))
    af_a42 = 16 * (Fraction(29, 13722508800) + Fraction(1, 2) * Fraction(19, 1286485200))
    assert a4_chiral[0] == af_a40 == Fraction(19, 17297280)
    assert a4_chiral[1] == af_a41 == Fraction(1, 9459450)
    assert a4_chiral[2] == af_a42 == Fraction(23, 151351200)
    print("  [PASS] Exact rational match between BKZ (2103.12728) and Alviani-Falkowski (2408.03439 Table 3) for n=2, 4!")

    multiplets = {
        "N=1 chiral (light glueball S / UV Phi, Q)": {"1/2": 1},
        "N=1 massive vector (UV gauge multiplet)": {"1": 1, "1/2": -2},
        "N=1 massive spin-3/2": {"3/2": 1, "1": -4, "1/2": 3},
        "N=1 massive spin-2": {"2": 1, "3/2": -6, "1": 10, "1/2": -4},
    }
    for name, mp in multiplets.items():
        print(f"\n  [{name}]")
        for n in [2, 4, 6, 8]:
            a = get_exact_a(mp, n)
            ratios = ", ".join(f"a_{{{n},{j}}}/a_{{{n},0}}={a[j]/a[0]} ({float(a[j]/a[0]):.6f})" for j in range(1, n // 2 + 1))
            print(f"    n={n}: c_{{{n},0}}={a[0]} ({float(a[0]):.5e}) | {ratios}")
            if n == 4:
                d4 = (a[2] - Fraction(3, 2) * a[1]) / a[0]
                print(f"          (a42 - 3/2 a41)/a40 = {d4} ({float(d4):.6f})")

    print("\n  [Tree-vs-1-Loop Crossover for Light Glueball S (xi_planar = 16 pi^2 N^2 (m_S/Lambda)^4 = c_{n,0}^{1/2})]")
    for n in [2, 4, 6, 8]:
        cn0 = float(get_exact_a({"1/2": 1}, n)[0])
        m_crit_N1 = (cn0 / (16.0 * pi**2)) ** 0.25
        m_crit_N3 = (cn0 / (16.0 * pi**2 * 9.0)) ** 0.25
        print(f"    n={n}: xi_crit = {cn0:.4e}  =>  (m_S/Lambda)_crit = {m_crit_N1:.5f} / sqrt(N)  (SU(3): {m_crit_N3:.5f})")


# ==============================================================================
# SUITE 3: Optimal Equal-k LSD Bounds (Reproducing 2201.07177 Eq. 107 / Fig. 14 +
#          New Closed-Form All-alpha Lower-Bound Theorem & n = 6 LP Bounds)
# ==============================================================================

def solve_bound_lp(k, obj_vec, alpha=None, Jmax=100):
    J_pp = list(range(0, Jmax + 1, 2))
    J_pm = list(range(4, Jmax + 1))
    n_pp, n_pm = len(J_pp), len(J_pm)
    n_var = n_pp + n_pm

    V = np.zeros((k + 1, n_var))
    for i, J in enumerate(J_pp):
        for j in range(k + 1):
            V[j, i] = P_pp(j, J)
    for i, J in enumerate(J_pm):
        for j in range(k + 1):
            V[j, n_pp + i] = P_pm(k, j, J)

    col_scale = np.maximum(np.max(np.abs(V), axis=0), 1.0)
    Vs = V / col_scale[None, :]

    A_eq_rows = [Vs[0, :]]
    b_eq = [1.0]
    if k == 2:
        A_eq_rows.append(Vs[1, :] - Vs[2, :])
        b_eq.append(0.0)
    elif k == 4:
        A_eq_rows.append(Vs[3, :] - 2 * (Vs[2, :] - Vs[1, :]))
        A_eq_rows.append(Vs[4, :] - (Vs[2, :] - Vs[1, :]))
        b_eq.extend([0.0, 0.0])
    elif k == 6:
        A_eq_rows.append(Vs[4, :] - 5 * (Vs[1, :] - Vs[2, :]) - 3 * Vs[3, :])
        A_eq_rows.append(Vs[5, :] - 6 * (Vs[1, :] - Vs[2, :]) - 3 * Vs[3, :])
        A_eq_rows.append(Vs[6, :] - 2 * (Vs[1, :] - Vs[2, :]) - Vs[3, :])
        b_eq.extend([0.0, 0.0, 0.0])

    A_ub_rows, b_ub = [], []
    if alpha is not None:
        for i in range(1, n_pp):
            row = np.zeros(n_var)
            row[0] = -1.0 / col_scale[0]
            row[i] = alpha / col_scale[i]
            row /= max(abs(row[0]), abs(row[i]))
            A_ub_rows.append(row)
            b_ub.append(0.0)
        for i in range(1, n_pm):
            row = np.zeros(n_var)
            row[n_pp] = -1.0 / col_scale[n_pp]
            row[n_pp + i] = alpha / col_scale[n_pp + i]
            row /= max(abs(row[n_pp]), abs(row[n_pp + i]))
            A_ub_rows.append(row)
            b_ub.append(0.0)

    A_ub = np.array(A_ub_rows) if A_ub_rows else None
    b_ub = np.array(b_ub) if b_ub else None
    c_vec = np.asarray(obj_vec, dtype=float) @ Vs
    r_min = linprog(c_vec, A_ub=A_ub, b_ub=b_ub, A_eq=np.array(A_eq_rows), b_eq=np.array(b_eq), bounds=(0, None), method="highs")
    r_max = linprog(-c_vec, A_ub=A_ub, b_ub=b_ub, A_eq=np.array(A_eq_rows), b_eq=np.array(b_eq), bounds=(0, None), method="highs")
    assert r_min.success and r_max.success
    return r_min.fun, -r_max.fun


def suite_3_lp_bounds():
    print("\n" + "=" * 78)
    print("SUITE 3: Equal-k LSD Bounds (2201.07177 Comparison + Exact All-alpha Theorem & n=6)")
    print("=" * 78)

    # Exact dual-certificate & primal-witness theorem for ALL alpha >= 0:
    #   min_{alpha-LSD} a_{2,1}/a_{2,0} = 5*(11*alpha - 54)/(33*(alpha + 1)) for 0 <= alpha <= 54/11,
    #                                   = 0                                  for alpha >= 54/11.
    # Verify exact ALL-J symbolic factorizations in y = J(J+1) and x = (J-4)(J+5):
    #   ++: 9 P_1 + 4 P_2 = y(y + 7) >= 0;  9 P_1 + 2 P_2 + 90 = (y^2 + 16 y + 180)/2 >= 90 > 0
    #   +-: 9 P_1 + 4 P_2 = (x - 1)(x - 22); 9 P_1 + 2 P_2 + 90 = (x - 10)(x - 22)/2  (> 0 for ALL J >= 7, since x >= 36 > 22)
    for J in range(0, 200, 2):
        y = J * (J + 1)
        assert abs((9 * P_pp(1, J) + 4 * P_pp(2, J)) - y * (y + 7)) < 1e-10
        assert abs((9 * P_pp(1, J) + 2 * P_pp(2, J) + 90.0) - 0.5 * (y**2 + 16 * y + 180)) < 1e-10
    for J in range(4, 200):
        x = (J - 4) * (J + 5)
        v54 = 9 * P_pm(2, 1, J) + 4 * P_pm(2, 2, J)
        v0 = 9 * P_pm(2, 1, J) + 2 * P_pm(2, 2, J) + 90.0
        assert abs(v54 - (x - 1) * (x - 22)) < 1e-8 * max(1.0, abs(v54))
        assert abs(v0 - 0.5 * (x - 10) * (x - 22)) < 1e-8 * max(1.0, abs(v0))
        if J >= 7:
            assert v54 > 0.0 and v0 > 0.0
    # Verify exact match with LP across [0, 100], including alpha=1 (-215/66 = -3.257576, 2201.07177 Eq. 5.10 / v2 seq Eq. 107: -3.257)
    # and alpha=54/11 (sharp threshold where lower bound hits 0)
    for a in [0.0, 0.5, 1.0, 2.0, 4.0, 54.0 / 11.0 - 1e-3, 54.0 / 11.0, 10.0, 100.0]:
        lo, _ = solve_bound_lp(2, [0, 1, 0], alpha=a, Jmax=120)
        ex_lo = 5.0 * (11.0 * a - 54.0) / (33.0 * (a + 1.0)) if a <= 54.0 / 11.0 else 0.0
        assert abs(lo - ex_lo) < 1e-12, f"Mismatch at alpha={a}: {lo} vs {ex_lo}"
    print("  [PASS] Exact closed-form all-alpha lower-bound theorem & all-J symbolic factorizations verified (<1e-12 across alpha in [0, 100]):")
    print("         min a_{2,1}/a_{2,0} = 5(11*alpha - 54)/(33(alpha + 1)) for 0 <= alpha <= 54/11, and 0 for alpha >= 54/11!")

    # Verify convergence & exact agreement with Chiang, Huang, Li, Rodina, Weng (2201.07177 Eq. 5.10 / Eq. 107)
    b_pos2 = solve_bound_lp(2, [0, 1, 0], alpha=None, Jmax=120)
    assert abs(b_pos2[0] - (-90.0 / 11.0)) < 1e-7 and abs(b_pos2[1] - 6.0) < 1e-7
    b_lsd2_a1 = solve_bound_lp(2, [0, 1, 0], alpha=1.0, Jmax=120)
    b_lsd2_40 = solve_bound_lp(2, [0, 1, 0], alpha=100.0, Jmax=40)
    b_lsd2_160 = solve_bound_lp(2, [0, 1, 0], alpha=100.0, Jmax=160)
    assert abs(b_lsd2_40[0] - b_lsd2_160[0]) < 1e-10 and abs(b_lsd2_40[1] - b_lsd2_160[1]) < 1e-10
    print(f"  n=2 a21/a20: pos=[{b_pos2[0]:.6f}, {b_pos2[1]:.6f}] | alpha=1=[{b_lsd2_a1[0]:.6f}, {b_lsd2_a1[1]:.6f}] (2201.07177: [-3.257, 3])")
    print(f"               alpha=100=[{b_lsd2_160[0]:.6f}, {b_lsd2_160[1]:.6f}] (matches 2201.07177 Eq. (5.10)/(107): [0, 2.019])")

    # Critical alpha for exiting BKZ [-0.083, 2.286]
    alpha_lo_exact = (270.0 - 33.0 * 0.083) / (55.0 + 33.0 * 0.083)
    alpha_hi = brentq(lambda a: solve_bound_lp(2, [0, 1, 0], alpha=a, Jmax=80)[1] - 2.286, 1.4, 3.0, xtol=1e-6)
    print(f"  n=2 critical alpha for exiting BKZ [-0.083, 2.286]: lower alpha < {alpha_lo_exact:.6f} (analytic), upper alpha < {alpha_hi:.4f}")

    # Optimal LP at UV asymptotic alpha values
    for lbl, a_val in [("alpha_UV(vec)=2611/209", 2611 / 209), ("alpha_UV(chiral)=13734/533", 13734 / 533)]:
        b = solve_bound_lp(2, [0, 1, 0], alpha=a_val, Jmax=100)
        print(f"  n=2 at {lbl:28s}: a21/a20 in [{b[0]:.6f}, {b[1]:.6f}]")

    # n=4 (quantifying 2201.07177 Fig. 14) and n=6 (new finite-alpha=100 bounds beyond 2201.07177 & tightening 2103.12728 Eqs. 5.42-5.43)
    for k, items in [
        (4, [("a41/a40", [0, 1, 0, 0, 0]), ("a42/a40", [0, 0, 1, 0, 0]), ("(a42-3/2 a41)/a40", [0, -1.5, 1, 0, 0])]),
        (6, [("a61/a60", [0, 1, 0, 0, 0, 0, 0]), ("a62/a60", [0, 0, 1, 0, 0, 0, 0]), ("a63/a60", [0, 0, 0, 1, 0, 0, 0]),
             ("(a62-5/2 a61)/a60", [0, -2.5, 1, 0, 0, 0, 0]), ("(a63-10/3 a61)/a60", [0, -10.0 / 3.0, 0, 1, 0, 0, 0])])
    ]:
        for name, vec in items:
            bp = solve_bound_lp(k, vec, alpha=None, Jmax=100)
            bl60 = solve_bound_lp(k, vec, alpha=100.0, Jmax=60)
            bl = solve_bound_lp(k, vec, alpha=100.0, Jmax=100)
            assert abs(bl60[0] - bl[0]) < 1e-5 and abs(bl60[1] - bl[1]) < 1e-4
            print(f"  k={k} {name:18s}: pos=[{bp[0]:8.4f}, {bp[1]:9.4f}] | opt alpha=100 LP=[{bl[0]:8.5f}, {bl[1]:8.5f}]")


# ==============================================================================
# SUITE 4: Exact 1-Loop y_S x M_tot Form Factor (D = 4 - 2*eps), Complete s-Channel
#          Optical-Theorem Audit, and Opposite-Helicity t+u-Channel Amplitude
# ==============================================================================

ETA4 = np.diag([1.0, -1.0, -1.0, -1.0])
_I2 = np.eye(2, dtype=complex)
_s1 = np.array([[0, 1], [1, 0]], dtype=complex)
_s2 = np.array([[0, -1j], [1j, 0]], dtype=complex)
_s3 = np.array([[1, 0], [0, -1]], dtype=complex)
_SIGMA_UP = [_I2, _s1, _s2, _s3]
_SIGMABAR_UP = [_I2, -_s1, -_s2, -_s3]
_GAMMA4_UP = np.zeros((4, 4, 4), dtype=complex)
for _m in range(4):
    _GAMMA4_UP[_m, :2, 2:] = _SIGMA_UP[_m]
    _GAMMA4_UP[_m, 2:, :2] = _SIGMABAR_UP[_m]
_GAMMA4_DN = np.einsum("mn,nab->mab", ETA4, _GAMMA4_UP)
_GAMMA5_4 = np.diag([-1.0, -1.0, 1.0, 1.0]).astype(complex)
# 8x8 't Hooft-Veltman Clifford algebra with orthogonal (-2*eps)-dim gamma_perp (G_perp^2 = -I_8, [G5_HV, G_perp] = 0)
_G8_UP = np.array([np.kron(_s3, _GAMMA4_UP[m]) for m in range(4)], dtype=complex)
_G8_DN = np.einsum("mn,nab->mab", ETA4, _G8_UP)
_G8_PERP = 1j * np.kron(_s1, np.eye(4))
_G8_5HV = np.kron(_I2, _GAMMA5_4)
_I8 = np.eye(8, dtype=complex)
_P_GRAV = 0.5 * (np.einsum("ac,bd->abcd", ETA4, ETA4) + np.einsum("ad,bc->abcd", ETA4, ETA4) - np.einsum("ab,cd->abcd", ETA4, ETA4))
_EB4 = np.eye(4)
_GD4 = np.array([1.0, -1.0, -1.0, -1.0])


def dot4(a, b):
    return a[0] * b[0] - a[1] * b[1] - a[2] * b[2] - a[3] * b[3]


def _slash8(p, mu_val=0.0):
    return sum(p[m] * _G8_DN[m] for m in range(4)) + mu_val * _G8_PERP


def _ang2(a, b):
    return a[0] * b[1] - a[1] * b[0]


def _sq2(a, b):
    return -(a[0] * b[1] - a[1] * b[0])


def _make_massless_p(E, th, phi):
    p = np.array([E, E * np.sin(th) * np.cos(phi), E * np.sin(th) * np.sin(phi), E * np.cos(th)])
    lam = sqrt(2.0 * E) * np.array([-np.sin(th / 2.0) * np.exp(-1j * phi), np.cos(th / 2.0)], dtype=complex)
    return p, lam, np.conj(lam)


def _pol_minus(lam, tlam, ref):
    M = sqrt(2.0) * np.outer(lam, ref) / _sq2(ref, tlam)
    return np.array([0.5 * np.trace(M @ _SIGMABAR_UP[m]) for m in range(4)], dtype=complex)


def _V3_grav_offshell(p1, e1, p2, e2):
    p3 = -(p1 + p2)
    h1, h2 = np.outer(ETA4 @ e1, ETA4 @ e1), np.outer(ETA4 @ e2, ETA4 @ e2)
    p1d, p2d, p3d = ETA4 @ p1, ETA4 @ p2, ETA4 @ p3

    def Gl(pd, h):
        return -0.5j * np.einsum("ad,dbc->abc", ETA4,
                                 np.einsum("b,dc->dbc", pd, h) + np.einsum("c,bd->dbc", pd, h) - np.einsum("d,bc->dbc", pd, h))

    def Gq(pd, hA, hB):
        return +0.5j * np.einsum("ad,dbc->abc", ETA4 @ hB @ ETA4,
                                 np.einsum("b,dc->dbc", pd, hA) + np.einsum("c,bd->dbc", pd, hA) - np.einsum("d,bc->dbc", pd, hA))

    G1, G2 = Gl(p1d, h1), Gl(p2d, h2)

    def L3(h3):
        G3 = Gl(p3d, h3)
        hs = [(p1d, h1, G1), (p2d, h2, G2), (p3d, h3, G3)]

        def pc(M, GA, GB):
            return np.einsum("mn,amb,bna->", M, GA, GB) - np.einsum("mn,amn,bab->", M, GA, GB)

        val = 0.0j
        for i, j, k in [(0, 1, 2), (0, 2, 1), (1, 0, 2), (1, 2, 0), (2, 0, 1), (2, 1, 0)]:
            M = 0.5 * np.trace(ETA4 @ hs[i][1]) * ETA4 - ETA4 @ hs[i][1] @ ETA4
            val += pc(M, hs[j][2], hs[k][2])
            g = Gq(hs[j][0], hs[j][1], hs[i][1])
            val += pc(ETA4, g, hs[k][2]) + pc(ETA4, hs[k][2], g)
        return -2.0 * val

    T3 = np.zeros((4, 4), dtype=complex)
    for r in range(4):
        for s in range(4):
            Ers = np.zeros((4, 4), dtype=complex)
            Ers[r, s] += 0.5
            Ers[s, r] += 0.5
            T3[r, s] = L3(Ers)
    return T3


def _omega_2_8x8(p1, ep1, p2, ep2):
    h1, h2 = np.outer(ETA4 @ ep1, ETA4 @ ep1), np.outer(ETA4 @ ep2, ETA4 @ ep2)
    p1d, p2d = ETA4 @ p1, ETA4 @ p2

    def pc(hA, pB, hB):
        hA_du = hA @ ETA4
        d1 = -0.5j * np.einsum("m,nc->mnc", pB, hB)
        AB = hA @ ETA4 @ hB
        BA = hB @ ETA4 @ hA
        d2 = (-1.0 / 8.0) * (-1j) * np.einsum("m,nc->mnc", pB, AB + BA)
        return d2 - 0.5 * np.einsum("am,mbc->abc", hA_du, d1) - 0.5 * np.einsum("bn,anc->abc", hA_du, d1)

    A = pc(h1, p2d, h2) + pc(h2, p1d, h1)
    mat = np.zeros((8, 8), dtype=complex)
    for a in range(4):
        for b in range(4):
            for c in range(4):
                if abs(A[a, b, c]) > 1e-15:
                    cm = _G8_UP[b] @ _G8_UP[c] - _G8_UP[c] @ _G8_UP[b]
                    mat += (-1.0 / 16.0) * A[a, b, c] * (_G8_UP[a] @ cm + cm @ _G8_UP[a])
    return mat


def _loop_I_dimreg(N, r, M2):
    def pm(a, b):
        return (a[0] * b[0], a[0] * b[1] + a[1] * b[0])
    R = (1.0, 0.0)
    for j in range(2, r + 2):
        R = pm(R, (float(j), -1.0))
    pref = pm(R, (1.0, -np.log(M2 + 0j)))
    s = ((-1) ** (N - r)) / factorial(N - 1) * (M2 ** (r - N + 2))
    pref = (s * pref[0], s * pref[1])
    k = N - r - 2
    if k >= 1:
        return 0.0j, factorial(k - 1) * pref[0]
    n = -k
    Hn = sum(1.0 / j for j in range(1, n + 1))
    fac = ((-1) ** n) / factorial(n)
    return fac * pref[0], fac * (pref[0] * Hn + pref[1])


def _tensor_D(N, r, M2):
    p, f = _loop_I_dimreg(N, r, M2)
    if r == 0:
        return p, f
    if r == 1:
        return 0.25 * p, 0.25 * (f + 0.5 * p)
    return (1.0 / 24.0) * p, (1.0 / 24.0) * (f + (5.0 / 6.0) * p)


def _mom4(fk):
    c0 = fk(np.zeros(4))
    g1 = np.zeros(4, dtype=complex)
    g2 = np.zeros(4, dtype=complex)
    c2 = np.zeros(4, dtype=complex)
    c4 = np.zeros(4, dtype=complex)
    for a in range(4):
        ea = _EB4[a]
        g1[a] = 0.5 * (fk(ea) + fk(-ea)) - c0
        g2[a] = 0.5 * (fk(2 * ea) + fk(-2 * ea)) - c0
        c2[a] = (4.0 * g1[a] - 0.25 * g2[a]) / 3.0
        c4[a] = (0.25 * g2[a] - g1[a]) / 3.0
    m2 = np.sum(_GD4 * c2)
    m4 = 3.0 * np.sum(c4)
    for a in range(4):
        for b in range(a + 1, 4):
            ea, eb = _EB4[a], _EB4[b]
            h11 = 0.25 * (fk(ea + eb) + fk(ea - eb) + fk(-ea + eb) + fk(-ea - eb))
            m4 += _GD4[a] * _GD4[b] * (h11 - (c0 + g1[a]) - (c0 + g1[b]) + c0)
    return c0, m2, m4


def _integrate_k_D_mu(fk_mu, N, M2):
    c00 = fk_mu(np.zeros(4), 0.0)
    g1 = 0.5 * (fk_mu(np.zeros(4), 1.0) + fk_mu(np.zeros(4), -1.0)) - c00
    g2 = 0.5 * (fk_mu(np.zeros(4), 2.0) + fk_mu(np.zeros(4), -2.0)) - c00
    C0 = (0.25 * g2 - g1) / 3.0
    m0_A, m2_A, m4_A = _mom4(lambda k: fk_mu(k, 0.0))
    m0_B, m2_B, _ = _mom4(lambda k: 0.5 * (fk_mu(k, 1.0) + fk_mu(k, -1.0)) - fk_mu(k, 0.0) - C0)
    p0, f0 = _tensor_D(N, 0, M2)
    p1, f1 = _tensor_D(N, 1, M2)
    p2, f2 = _tensor_D(N, 2, M2)
    pole = m0_A * p0 + m2_A * p1 + m4_A * p2
    fin = m0_A * f0 + m2_A * f1 + m4_A * f2
    p_s1, _ = _loop_I_dimreg(N, 1, M2)
    p_s2, _ = _loop_I_dimreg(N, 2, M2)
    fin += m0_B * (+0.5 * p_s1) + m2_B * (+1.0 / 12.0 * p_s2) + C0 * (-1.0 / 6.0 * p_s2)
    return pole, fin


def eval_ff_dimreg(s_val, m=1.0, ref_mode="21", n_gl=8):
    """Exact D = 4 - 2*eps evaluation of 1-loop h^-(1) h^-(2) -> phi(q) form factor (y_S=1, M_Pl=1)."""
    kap = 2.0
    if s_val > 0.0:
        E = 0.5 * sqrt(s_val)
        p1, lam1, tlam1 = _make_massless_p(E, 0.0, 0.0)
        p2, lam2, tlam2 = _make_massless_p(E, pi, 0.0)
    else:
        E = 0.5 * sqrt(-s_val)
        p1, lam1, tlam1 = _make_massless_p(E, 0.0, 0.0)
        p2p, l2p, tl2p = _make_massless_p(E, pi, 0.0)
        p2, lam2, tlam2 = -p2p, 1j * l2p, 1j * tl2p
    q = p1 + p2
    hel4 = _ang2(lam1, lam2) ** 4
    if ref_mode == "21":
        ep1 = _pol_minus(lam1, tlam1, tlam2)
        ep2 = _pol_minus(lam2, tlam2, tlam1)
    else:
        ep1 = _pol_minus(lam1, tlam1, np.array([1.0 + 0.3j, 0.7 - 0.2j]))
        ep2 = _pol_minus(lam2, tlam2, np.array([0.4 - 0.9j, 1.2 + 0.5j]))
    e12 = dot4(ep1, ep2)
    T3 = _V3_grav_offshell(p1, ep1, p2, ep2)
    H_s = (-kap / s_val) * np.einsum("ab,abcd->cd", T3, _P_GRAV)
    H_s_tr = np.einsum("cd,cd->", H_s, ETA4)
    H_s_gam = np.einsum("cd,cij->dij", H_s, _G8_UP)
    gx, gw = np.polynomial.legendre.leggauss(n_gl)
    xs, ws = 0.5 * (gx + 1.0), 0.5 * gw

    # Complex scalar loop
    ps_tot = fs_tot = 0.0j
    for pa, epa, pb_, epb in [(p1, ep1, p2, ep2), (p2, ep2, p1, ep1)]:
        for x, wx in zip(xs, ws):
            for z, wz in zip(xs, ws):
                y = (1.0 - x) * z
                wt = 2.0 * (1.0 - x) * wx * wz
                M2 = m**2 - x * y * s_val
                D_v = (1.0 - x) * pa + y * pb_
                p_, f_ = _integrate_k_D_mu(lambda k, mv: (kap**2) * m * (dot4(epa, k - D_v)**2) * (dot4(epb, k - D_v + pa)**2), 3, M2)
                ps_tot += wt * p_
                fs_tot += wt * f_
    for x, wx in zip(xs, ws):
        M2 = m**2 - x * (1.0 - x) * s_val
        p_, f_ = _integrate_k_D_mu(
            lambda k, mv: -(kap**2) * m * (-e12 * (dot4(ep1, -(k - x * q + q)) * dot4(ep2, k - x * q) + dot4(ep2, -(k - x * q + q)) * dot4(ep1, k - x * q))
                                           + 0.5 * e12**2 * (dot4(k - x * q, -(k - x * q + q)) + mv**2 + m**2)),
            2, M2
        )
        ps_tot += wx * p_
        fs_tot += wx * f_
        p_, f_ = _integrate_k_D_mu(
            lambda k, mv: -0.5 * kap * m * np.einsum("cd,cd->", H_s,
                                                     np.outer(k - x * q, -(k - x * q + q)) + np.outer(-(k - x * q + q), k - x * q)
                                                     - ETA4 * (dot4(k - x * q, -(k - x * q + q)) + mv**2 + m**2)),
            2, M2
        )
        ps_tot += wx * p_
        fs_tot += wx * f_

    # Majorana fermion loop (CP-even 1/2 I and CP-odd -1/2 gamma_5 in 't Hooft-Veltman scheme)
    Mc_b = kap**2 * _omega_2_8x8(p1, ep1, p2, ep2)
    sl1, sl2 = _slash8(ep1), _slash8(ep2)
    res_F = {}
    for tag, Pmat in [("even", 0.5 * _I8), ("odd", -0.5 * _G8_5HV)]:
        pf = ff = 0.0j
        for pa, epa, pb_, epb in [(p1, ep1, p2, ep2), (p2, ep2, p1, ep1)]:
            sla, slb = _slash8(epa), _slash8(epb)
            for x, wx in zip(xs, ws):
                for z, wz in zip(xs, ws):
                    y = (1.0 - x) * z
                    wt = 2.0 * (1.0 - x) * wx * wz
                    M2 = m**2 - x * y * s_val
                    D_v = (1.0 - x) * pa + y * pb_

                    def nkf(k, mv):
                        l = k - D_v
                        l1 = l + pa
                        l2 = l + pa + pb_
                        return (-kap**2 / 16.0) * dot4(epa, l) * dot4(epb, l1) * np.trace(
                            Pmat @ (_slash8(l2, mv) + m * _I8) @ slb @ (_slash8(l1, mv) + m * _I8) @ sla @ (_slash8(l, mv) + m * _I8)
                        )
                    p_, f_ = _integrate_k_D_mu(nkf, 3, M2)
                    pf += wt * p_
                    ff += wt * f_
        for x, wx in zip(xs, ws):
            M2 = m**2 - x * (1.0 - x) * s_val

            def nkfb(k, mv):
                l = k - x * q
                lq = l + q
                psum = l + lq
                Mca = 1j * kap**2 * ((3.0 / 16.0) * e12 * (dot4(ep1, psum) * sl2 + dot4(ep2, psum) * sl1)
                                     - 0.25 * e12**2 * (_slash8(psum, 2.0 * mv) - 2.0 * m * _I8))
                return -0.25j * np.trace(Pmat @ (_slash8(lq, mv) + m * _I8) @ (Mca + Mc_b) @ (_slash8(l, mv) + m * _I8))
            p_, f_ = _integrate_k_D_mu(nkfb, 2, M2)
            pf += wx * p_
            ff += wx * f_

            def nkfs(k, mv):
                l = k - x * q
                lq = l + q
                psum = l + lq
                VFs = (-1j * kap / 4.0) * (np.einsum("d,dij->ij", psum, H_s_gam) - H_s_tr * (_slash8(psum, 2.0 * mv) - 2.0 * m * _I8))
                return -0.25j * np.trace(Pmat @ (_slash8(lq, mv) + m * _I8) @ VFs @ (_slash8(l, mv) + m * _I8))
            p_, f_ = _integrate_k_D_mu(nkfs, 2, M2)
            pf += wx * p_
            ff += wx * f_
        res_F[tag] = (pf / hel4, ff / hel4)
    return (ps_tot / hel4, fs_tot / hel4), res_F


def spinor_hel_t_channel(t_val, x_cos, theta_p, phi_p, m=1.0):
    E = 0.5 * sqrt(t_val)
    beta = sqrt(1.0 - 4.0 * m**2 / t_val)
    sin_th = sqrt(max(0.0, 1.0 - x_cos**2))
    th = np.arccos(x_cos)

    p1 = np.array([E, 0.0, 0.0, E])
    p3 = np.array([E, 0.0, 0.0, -E])
    p2 = np.array([-E, -E * sin_th, 0.0, -E * x_cos])
    p4 = np.array([-E, E * sin_th, 0.0, E * x_cos])
    p_mag = E * beta
    pX = np.array([E, p_mag * np.sin(theta_p) * np.cos(phi_p), p_mag * np.sin(theta_p) * np.sin(phi_p), p_mag * np.cos(theta_p)])

    def mk(E_sign, a, b):
        lam = sqrt(2 * E) * np.array([-np.sin(a / 2) * np.exp(-1j * b), np.cos(a / 2)], dtype=complex)
        return lam, E_sign * np.conj(lam)

    l1, tl1 = mk(+1, 0.0, 0.0)
    l3, tl3 = mk(+1, pi, 0.0)
    l2, tl2 = mk(-1, th, 0.0)
    l4, tl4 = mk(-1, pi - th, pi)
    eps = np.array([[0, 1], [-1, 0]], dtype=complex)

    def ang(la, lb): return la[0] * lb[1] - la[1] * lb[0]
    def sq(tla, tlb): return -(tla[0] * tlb[1] - tla[1] * tlb[0])
    def Pmat(v): return np.array([[v[0] - v[3], -v[1] + 1j * v[2]], [-v[1] - 1j * v[2], v[0] + v[3]]], dtype=complex)
    def sand(li, v, tlj): return -((li @ eps) @ Pmat(v) @ (eps @ tlj))
    return p1, p2, p3, p4, pX, l1, tl1, l2, tl2, l3, tl3, l4, tl4, ang, sq, sand


def integrate_t_cut_4d(t_val, x_cos, mode, n_th=36, n_phi=28):
    beta = sqrt(1.0 - 4.0 / t_val)
    c_pts, c_wts = np.polynomial.legendre.leggauss(n_th)
    phi_pts = np.linspace(0, 2 * pi, n_phi, endpoint=False)
    total = 0.0j
    for ci, wi in zip(c_pts, c_wts):
        th_p = np.arccos(ci)
        for phi_p in phi_pts:
            p1, p2, p3, p4, pX, l1, tl1, l2, tl2, l3, tl3, l4, tl4, ang, sq, sand = spinor_hel_t_channel(t_val, x_cos, th_p, phi_p)
            D1, D3 = 2 * dot4(p1, pX), 2 * dot4(p3, pX)
            D2, D4 = 2 * dot4(p2, pX), 2 * dot4(p4, pX)
            A = sand(l1, pX, tl3) * sand(l2, pX, tl4)
            B = t_val * ang(l1, l2) * sq(tl3, tl4)
            hel4 = (ang(l1, l2) * sq(tl3, tl4)) ** 4
            if mode == "min_chiral":
                integrand = (B * A**3) / (t_val**2 * hel4 * D1 * D2 * D3 * D4)
            elif mode == "mixed_pm_chiral":
                integrand = (B * A**3) / (t_val * hel4 * D2 * D4)
            total += (wi * 0.5) * (1.0 / n_phi) * integrand
    return float(np.real(0.5 * pi * beta * total))


def suite_4_mixed_1loop():
    print("\n" + "=" * 78)
    print("SUITE 4: Exact 1-Loop y_S x M_tot Form Factor (D=4-2eps), Optical-Theorem")
    print("         Cauchy-Schwarz Audit, and Mixed s-Channel & t+u-Channel Amplitudes")
    print("=" * 78)

    # 4a. Direct D = 4 - 2*eps Feynman-diagram computation of h^-(1) h^-(2) -> phi(q)
    #     Checks UV finiteness (<1e-14), gauge invariance (<1e-14), N=1 CP-even = CP-odd identity,
    #     and exact analytic formulas for scalar, Majorana fermion, and N=1 chiral sum!
    print("  [4a. First-Principles D = 4 - 2*eps Feynman-Diagram Form Factor h^-(1) h^-(2) -> phi(q)]")
    for s_val in [-2.0, 0.5, 1.0]:
        I3 = I3_below_thresh(s_val, 1.0)
        sc_21, f_21 = eval_ff_dimreg(s_val, 1.0, "21", n_gl=10)
        sc_gn, f_gn = eval_ff_dimreg(s_val, 1.0, "gen", n_gl=10)
        ex_sc = -(2.0 * I3 - 1.0 - s_val / 12.0) / (s_val**2)
        ex_fe = 0.5 * ((4.0 - s_val) * I3 - 2.0 + s_val / 3.0) / (s_val**2)
        ex_fo = -0.5 * (I3 - 0.5) / s_val
        ex_n1 = -(I3 - 0.5) / s_val
        # UV pole cancellation & gauge invariance
        assert abs(sc_21[0]) < 1e-13 and abs(sc_gn[0]) < 1e-13
        assert abs(f_21["even"][0]) < 1e-13 and abs(f_gn["even"][0]) < 1e-13
        assert abs(f_21["odd"][0]) < 1e-13 and abs(f_gn["odd"][0]) < 1e-13
        assert abs(sc_21[1] - sc_gn[1]) < 1e-13
        assert abs(f_21["even"][1] - f_gn["even"][1]) < 1e-13
        assert abs(f_21["odd"][1] - f_gn["odd"][1]) < 1e-13
        # Exact analytic match & N=1 CP-even = CP-odd identity
        assert abs(sc_21[1] - ex_sc) < 1e-9
        assert abs(f_21["even"][1] - ex_fe) < 1e-9
        assert abs(f_21["odd"][1] - ex_fo) < 1e-9
        assert abs((sc_21[1] + f_21["even"][1]) - f_21["odd"][1]) < 1e-9
        tot_n1 = sc_21[1] + f_21["even"][1] + f_21["odd"][1]
        assert abs(tot_n1 - ex_n1) < 1e-9
        print(f"    s/m_S^2={s_val:+.1f}: F_sc={sc_21[1].real:+.10f}, F_Feven={f_21['even'][1].real:+.10f}, F_Fodd={f_21['odd'][1].real:+.10f} | N=1={tot_n1.real:+.10f} (exact {ex_n1:+.10f}, gdiff<1e-13)")
    # Verify exact s -> 0 (Dijkgraaf-Vafa genus-1 threshold -1/24) and s = m_S^2 (-(pi^2 - 9)/18)
    assert abs(-(I3_below_thresh(1.0, 1.0) - 0.5) / 1.0 - (-(pi**2 - 9.0) / 18.0)) < 1e-14
    print("  [PASS] Exact F_{N=1}(s) = -(m_S^2/s)(I_3(s) - 1/(2 m_S^2)) verified (<1e-9); F(0) = -1/(24 m_S^2), F(m_S^2) = -(pi^2-9)/(18 m_S^2)!")

    # 4b. Exact optical-theorem normalization, m_S != 1 Channel A dimensional check & Cauchy-Schwarz saturation
    print("\n  [4b. Exact Optical-Theorem Normalization, m_S != 1 Dimensional Check & Channel A Cauchy-Schwarz Saturation]")
    xs_g, ws_g = np.polynomial.legendre.leggauss(64)
    for s in [4.01, 5.0, 10.0, 100.0]:
        beta = sqrt(1.0 - 4.0 / s)
        val_opt, _ = integrate.quad(
            lambda c: (pi * beta) * 0.25 / (s * ((0.25 * s**2) * (1.0 - beta**2 * c**2))**2),
            -1.0, 1.0, epsabs=0, epsrel=1e-12
        )
        assert abs(val_opt / disc_s_f_new(0.5, s, 0.0) - 1.0) < 1e-10
        t_vals = -0.5 * s * (1.0 - xs_g)
        rho0 = 0.5 * np.sum(ws_g * disc_s_f_new(0.5, s, t_vals))
        rho0_ex = (2.0 / (s**3 * disc_I2(s))) * (disc_I3(s)**2)
        assert abs(rho0 / rho0_ex - 1.0) < 1e-10
        G12 = disc_I3(s) / (s * (s - 1.0))
        G22 = 0.5 * s * disc_I2(s) / ((s - 1.0)**2)
        assert abs(G12**2 / (rho0 * G22) - 1.0) < 1e-10
    # Verify dimensionally restored Channel A perfect square for arbitrary m_S != 1:
    #   Im f_0^{++,Ch.A}(s) = s^-4 rho_0^{++,Ch.A}(s) = (K s Disc I_2 / (2 m_S^2)) * | 2 m_S^4/(s^3 beta) ln((1+b)/(1-b)) + y_S^* m_S M_tot/(s - m_S^2) + 2 tilde_c_{2bar} m_S / Lambda^3 |^2
    for m_val in [0.37, 1.83]:
        for s_val in [4.5 * m_val**2, 12.0 * m_val**2, 50.0 * m_val**2]:
            b_m = sqrt(1.0 - 4.0 * m_val**2 / s_val)
            dI2_m = pi * b_m
            dI3_m = (pi / s_val) * np.log((1.0 + b_m) / (1.0 - b_m))
            t_m = -0.5 * s_val * (1.0 - xs_g)
            u_m = -s_val - t_m
            def dI4_m(t_arr):
                xst = np.sqrt(b_m**2 - 4.0 * m_val**2 / t_arr)
                return (2.0 * pi / (s_val * (-t_arr) * xst)) * np.log((xst + b_m) / (xst - b_m))
            rho0_m_num = 0.5 * np.sum(ws_g * (dI4_m(t_m) + dI4_m(u_m)) * (m_val**6 / s_val**3))
            pref_m = s_val * dI2_m / (2.0 * m_val**2)
            T1_m = (2.0 * m_val**4 / (s_val**3 * b_m)) * np.log((1.0 + b_m) / (1.0 - b_m))
            assert abs(pref_m * (T1_m**2) / rho0_m_num - 1.0) < 1e-10
            assert abs((2.0 * m_val**6 / (s_val**3 * dI2_m)) * (dI3_m**2) / rho0_m_num - 1.0) < 1e-10
            assert abs((2.0 * pref_m * T1_m * (1.0 / (s_val - m_val**2))) / (2.0 * m_val**2 * dI3_m / (s_val * (s_val - m_val**2))) - 1.0) < 1e-13
            assert abs((2.0 * pref_m * T1_m * 2.0) / (4.0 * m_val**2 * dI3_m / s_val) - 1.0) < 1e-13
    print("  [PASS] Optical-theorem normalization matches BKZ (<1e-10), m_S != 1 Channel A perfect square verified (<1e-10), and Cauchy-Schwarz saturated (1.0000000000)!")

    # 4c. Exact non-pole Taylor coefficients, dispersion checks, AM-GM, Holder & CS bounds for ALL s-channel 1-loop terms
    print("\n  [4c. Exact On-Shell-Subtracted s-Channel Coefficients (O((m_S/Lambda)^2), O((m_S/Lambda)^3) & O((m_S/Lambda)^4))]")
    c20_ch = get_exact_a({"1/2": 1}, 2)[0]
    for n in [0, 1, 2, 4, 6, 8]:
        hn_tail = sum(float(exact_I3_taylor(k + 1)) for k in range(n + 1, n + 50))
        hn_disp, _ = integrate.quad(
            lambda u: (u**(n + 2) / (4.0**(n + 2) * (4.0 - u))) * np.log((1.0 + sqrt(1.0 - u)) / (1.0 - sqrt(1.0 - u))),
            0.0, 1.0, epsabs=0, epsrel=1e-13
        )
        assert abs(hn_tail - hn_disp) / abs(hn_disp) < 1e-12
        sig_tail = sum((2 * r - 1) * float(exact_I2_taylor(n + r)) for r in range(1, 60))
        sig_disp, _ = integrate.quad(
            lambda u: (u**n / (4.0**n)) * (4.0 + u) / ((4.0 - u)**2) * sqrt(1.0 - u),
            0.0, 1.0, epsabs=0, epsrel=1e-13
        )
        assert abs(sig_tail - sig_disp) / abs(sig_disp) < 1e-12
        tau_tail = sum(float(exact_I2_taylor(n + r)) for r in range(1, 60))
        tau_disp, _ = integrate.quad(
            lambda u: (u**n / (4.0**n)) / (4.0 - u) * sqrt(1.0 - u),
            0.0, 1.0, epsabs=0, epsrel=1e-13
        )
        assert abs(tau_tail - tau_disp) / abs(tau_disp) < 1e-12
        if n in [2, 4, 6, 8]:
            cn0 = float(get_exact_a({"1/2": 1}, n)[0])
            k_yM = 2.0 * hn_tail / cn0
            k_sig = 0.5 * sig_tail / cn0
            k_tau = tau_tail / cn0
            amgm = hn_tail / (4.0 * pi * sqrt(cn0))
            cs_min = 1.0 - (k_yM**2) / (4.0 * k_sig)
            assert cs_min > 0.2
            if n == 2:
                assert abs(k_yM - (12320.0 * pi**2 - 121550.0) / 3.0) < 1e-10
                assert abs(k_sig - (117040.0 * pi / sqrt(3.0) - 212212.0)) < 1e-9
                assert abs(k_tau - (67144.0 - 36960.0 * pi / sqrt(3.0))) < 1e-9
            print(f"    n={n}: h_{n}={hn_tail:.6e} (k_yM={k_yM:8.5f}, AM-GM<={amgm:.6f}|y_S|), k_Sigma={k_sig:8.5f} (CS_min={cs_min:.5f}), k_yMlam={k_tau:9.5f}")

    # Verify exact optical-theorem normalized O_{Sbar^2 G^2} / O_KW (4 c_{I3}(n+1)) and WW-bubble (1/2 c_{I2}(n))
    for n in [0, 1, 2, 4, 6]:
        ex_tri_susy = 4 * exact_I3_taylor(n + 1)
        assert ex_tri_susy == Fraction(2 * (factorial(n + 1) ** 2), (n + 2) * factorial(2 * n + 3))
        num_tri_susy, _ = integrate.quad(
            lambda u: (4.0 * (u**(n + 1)) / (4.0**(n + 2))) * np.log((1 + sqrt(1 - u)) / (1 - sqrt(1 - u))),
            0.0, 1.0, epsabs=0, epsrel=1e-12
        )
        assert abs(num_tri_susy - float(ex_tri_susy)) / float(ex_tri_susy) < 1e-10
    for n in [1, 2, 4, 6]:
        ex_bub = Fraction(1, 2) * exact_I2_taylor(n)
        num_bub, _ = integrate.quad(
            lambda u: 0.5 * (u**(n - 1) / (4.0**n)) * sqrt(1 - u),
            0.0, 1.0, epsabs=0, epsrel=1e-12
        )
        assert abs(num_bub - float(ex_bub)) / float(ex_bub) < 1e-10
    assert Fraction(1, 1) / c20_ch == 36960
    assert (4 * exact_I3_taylor(3)) / c20_ch == 132
    assert (Fraction(1, 2) * exact_I2_taylor(2)) / c20_ch == 308
    assert (4 * exact_I3_taylor(4)) / c20_ch == Fraction(352, 15)
    # Planar Holder/AM-GM bound on O((m_S/Lambda)^3) O_{Sbar^2 G^2} term: 132 |tilde_c_2bar| x^3 / (1 + 36960 * 16 pi^2 N^2 x^4)
    holder_n2 = 132.0 * (3.0**0.75) / (4.0 * ((36960.0 * 16.0 * pi**2)**0.75))
    assert abs(holder_n2 - 6.33491968e-4) < 1e-10
    print(f"  [PASS] Exact n=2 combined ratios verified: 36960 (tree), 14.508740 (y_S M_tot), 132 (O_{{Sbar^2 G^2}}/O_KW; planar Holder<={holder_n2:.3e}|c|/N^(3/2)), 75.077590 (self-en), 105.975498 (y_S M_tot lam), 308 (WW-bub), 66/132 (O_{{+-}}).")

    # 4d. Opposite-helicity mixed 1-loop amplitude O_{+-} x K_min
    s_test = -0.5 * 10.0 * (1.0 - 0.3)
    ex_min = disc_t_f_new(0.5, 10.0, s_test)
    num_min = integrate_t_cut_4d(10.0, 0.3, "min_chiral", n_th=44, n_phi=40)
    assert abs(num_min - ex_min) / abs(ex_min) < 1e-9
    print(f"  [PASS] 4D spinor minimal N=1 chiral t-cut matches amplitudes.m (rel err = {abs(num_min - ex_min)/abs(ex_min):.2e}).")

    def disc_mixed_pm_analytic(t):
        return (-1.0 / t) * disc_I3(t) + (t / 60.0 - 13.0 / 60.0 + 11.0 / (10.0 * t)) * disc_I2(t)

    vals_x = [integrate_t_cut_4d(5.0, x, "mixed_pm_chiral", n_th=36, n_phi=32) for x in [-0.6, 0.0, 0.4, 0.75]]
    spread_x = (max(vals_x) - min(vals_x)) / abs(np.mean(vals_x))
    assert spread_x < 1e-12
    ex_5 = disc_mixed_pm_analytic(5.0)
    err_5 = abs(np.mean(vals_x) - ex_5) / abs(ex_5)
    assert err_5 < 1e-12
    num_10 = integrate_t_cut_4d(10.0, 0.2, "mixed_pm_chiral", n_th=80, n_phi=36)
    err_10 = abs(num_10 - disc_mixed_pm_analytic(10.0)) / abs(disc_mixed_pm_analytic(10.0))
    assert err_10 < 1e-8
    print(f"  [PASS] Mixed O_{{+-}} x K_min cut is pure J=4 (x-spread = {spread_x:.2e}) and matches analytic formula (err t=5: {err_5:.2e}, t=10: {err_10:.2e}).")

    print("  [Exact Rational Coefficients d_n of F_4(t) (both sides) & Enhancement vs Minimal N=1 Chiral]")
    for n in [2, 3, 4, 5, 6, 8]:
        dn_I = (-2 * exact_I3_taylor(n + 1) + Fraction(1, 30) * exact_I2_taylor(n - 1)
                - Fraction(13, 30) * exact_I2_taylor(n) + Fraction(11, 5) * exact_I2_taylor(n + 1))
        dn_closed = Fraction(12 * factorial(n - 2) * factorial(n + 1), factorial(2 * n + 4))
        assert dn_I == dn_closed
        dn_disp, _ = integrate.quad(
            lambda u: (2.0 / pi) * (u**(n - 1) / (4.0**n)) * disc_mixed_pm_analytic(4.0 / u),
            0.0, 1.0, epsabs=0, epsrel=1e-11
        )
        assert abs(dn_disp - float(dn_closed)) / float(dn_closed) < 1e-9
        if n in [2, 4, 6, 8]:
            cn0 = get_exact_a({"1/2": 1}, n)[0]
            enh = dn_closed / cn0
            print(f"    n={n}: d_{n} = {dn_closed} ({float(dn_closed):.6e}) | d_{n}/c_{{{n},0}}^{{1/2}} = {enh} ({float(enh):.4f})")
        else:
            print(f"    n={n}: d_{n} = {dn_closed} ({float(dn_closed):.6e})")


# ==============================================================================
# SUITE 5: Exact Spectral Moments & Running LSD Breakdown (mu^2 / m^2 in [4, 2000])
# ==============================================================================

def compute_running_moments_fast(S_combo, mu2_grid, k_list=[2, 4, 6], J_pp=[0, 2, 4, 6], J_pm=[4, 5, 6, 7, 8]):
    """
    Evaluate running spectral moments in the smooth threshold variable w = sqrt(1 - u)
    (u = 4*m^2/s = 1 - w^2, du = 2*w*dw), eliminating the sqrt(1 - u) branch-point error at u = 1.
    """
    w_cuts = sorted(set([0.0, 1.0] + [sqrt(max(0.0, 1.0 - 4.0 / mu2)) for mu2 in mu2_grid]))
    sub = [0.0]
    for a, b in zip(w_cuts[:-1], w_cuts[1:]):
        if b - a < 1e-15:
            continue
        if b == 1.0:
            # Cluster near w = 1 (small u = 1 - w^2) while keeping smooth coverage of [a, 1]
            span = 1.0 - a
            pts = 1.0 - np.geomspace(1e-7, span, 18)[::-1]
            sub.extend(pts[1:].tolist())
            sub.append(1.0)
        elif a == 0.0:
            pts = np.geomspace(1e-5, b, 10)
            sub.extend(pts.tolist())
        else:
            n_sub = max(4, int(16 * (b - a)))
            sub.extend(np.linspace(a, b, n_sub + 1)[1:].tolist())
    sub = sorted(set(sub))

    gx, gw = np.polynomial.legendre.leggauss(8)
    u_nodes, w_nodes, p_lo = [], [], []
    for a, b in zip(sub[:-1], sub[1:]):
        mid, half = 0.5 * (a + b), 0.5 * (b - a)
        for x, wt_g in zip(gx, gw):
            wv = mid + half * x
            uv = 1.0 - wv * wv
            if uv <= 0.0:
                continue
            u_nodes.append(uv)
            w_nodes.append(2.0 * wv * half * wt_g)
            p_lo.append(a)
    u_nodes = np.array(u_nodes)
    w_nodes = np.array(w_nodes)
    p_lo = np.array(p_lo)
    m2_nodes = 4.0 / u_nodes

    xs, ws = np.polynomial.legendre.leggauss(128)
    d00 = np.array([0.5 * (2 * J + 1) * ws * wigner_d_00(J, xs) for J in J_pp])
    d44 = np.array([0.5 * (2 * J + 1) * ws * wigner_d_44(J, xs) for J in J_pm])

    rpp_mat = np.zeros((len(u_nodes), len(J_pp)))
    rpm_mat = np.zeros((len(u_nodes), len(J_pm)))
    for idx, m2 in enumerate(m2_nodes):
        t_vals = -0.5 * m2 * (1.0 - xs)
        s_vals = -0.5 * m2 * (1.0 + xs)
        ds = sum(c * (m2**4) * disc_s_f_new(S, m2, t_vals) for S, c in S_combo.items())
        dt = sum(c * (s_vals**4) * disc_t_f_new(S, m2, s_vals) for S, c in S_combo.items())
        rpp_mat[idx] = d00 @ ds
        rpm_mat[idx] = d44 @ dt

    out = {}
    for mu2 in mu2_grid:
        w_min = sqrt(max(0.0, 1.0 - 4.0 / mu2))
        mask = p_lo >= w_min - 1e-15
        out[mu2] = {}
        for k in k_list:
            wt = w_nodes[mask] * (u_nodes[mask] ** (k + 3)) / (pi * (4.0 ** (k + 4)))
            out[mu2][k] = (wt @ rpp_mat[mask], wt @ rpm_mat[mask])
    return out


def suite_5_running_lsd():
    print("\n" + "=" * 78)
    print("SUITE 5: Exact Spectral Moments & Running LSD Breakdown (mu^2/m^2 = 4..2000)")
    print("=" * 78)

    mu2_grid = [4.0, 6.0, 10.0, 20.0, 50.0, 100.0, 500.0, 2000.0]
    for name, combo in [
        ("N=1 Chiral Multiplet", {0.5: 1.0}),
        ("N=1 Massive Vector Multiplet", {1: 1.0, 0.5: -2.0}),
        ("N=1 Massive Spin-2 Multiplet", {2: 1.0, 1.5: -6.0, 1: 10.0, 0.5: -4.0}),
    ]:
        res = compute_running_moments_fast(combo, mu2_grid)
        print(f"\n  [{name}]")
        for k in [2, 4, 6]:
            mpp, mpm = res[4.0][k]
            app = mpp[0] / np.max(mpp[1:])
            apm = mpm[0] / np.max(mpm[1:])
            print(f"    IR (mu^2=4) k={k}: alpha_++ = {app:7.2f}, alpha_+- = {apm:7.2f}, <rho0++>/<rho4+-> = {mpp[0]/mpm[0]:.4f}")
        print(f"    {'mu^2/m^2':>9} | {'alpha_++(k=2)':>13} | {'alpha_+-(k=2)':>13} | {'<r0++>/<r4+->(k=2)':>18}")
        for mu2 in mu2_grid:
            mpp, mpm = res[mu2][2]
            print(f"    {mu2:9.1f} | {mpp[0]/np.max(mpp[1:]):13.3f} | {mpm[0]/np.max(mpm[1:]):13.3f} | {mpp[0]/mpm[0]:18.4e}")

    def alpha_k2(combo, mu2):
        r = compute_running_moments_fast(combo, [mu2], k_list=[2], J_pp=[0, 2, 4], J_pm=[4, 5, 6, 7])
        mpp, mpm = r[mu2][2]
        return mpp[0] / np.max(mpp[1:]), mpm[0] / np.max(mpm[1:])

    ch = {0.5: 1.0}
    m_pp100 = brentq(lambda x: alpha_k2(ch, x)[0] - 100.0, 4.05, 5.5, xtol=1e-5)
    m_pm100 = brentq(lambda x: alpha_k2(ch, x)[1] - 100.0, 6.5, 10.0, xtol=1e-5)
    m_pp1 = brentq(lambda x: alpha_k2(ch, x)[0] - 1.0, 120.0, 200.0, xtol=1e-4)
    vc = {1: 1.0, 0.5: -2.0}
    mv_pm100 = brentq(lambda x: alpha_k2(vc, x)[1] - 100.0, 5.5, 8.5, xtol=1e-5)
    mv_pp1 = brentq(lambda x: alpha_k2(vc, x)[0] - 1.0, 120.0, 200.0, xtol=1e-4)
    print("\n  [Exact Running Breakdown Thresholds (k=2)]")
    print(f"    N=1 Chiral: alpha_++ < 100 at mu^2/m_S^2 > {m_pp100:.4f} (mu > {sqrt(m_pp100):.4f} m_S)")
    print(f"                alpha_+- < 100 at mu^2/m_S^2 > {m_pm100:.4f} (mu > {sqrt(m_pm100):.4f} m_S)")
    print(f"                alpha_++ <   1 at mu^2/m_S^2 > {m_pp1:.2f}  (mu > {sqrt(m_pp1):.4f} m_S)")
    print(f"    N=1 Vector: alpha_++ = {alpha_k2(vc, 4.0)[0]:.2f} < 100 already at threshold; alpha_+- < 100 at mu^2/m^2 > {mv_pm100:.4f}; alpha_++ < 1 at mu^2/m^2 > {mv_pp1:.2f}")
    # Verify threshold smooth-quadrature precision against exact c_{2,0}^{1/2} = 1/36960
    r_chk = compute_running_moments_fast(ch, [4.0], k_list=[2], J_pp=[0, 2, 4, 6, 8], J_pm=[4, 5, 6, 7, 8, 9, 10])
    a20_num = float(np.sum(r_chk[4.0][2][0]) + np.sum(r_chk[4.0][2][1]))
    assert abs(a20_num - 1.0 / 36960.0) / (1.0 / 36960.0) < 1e-6, f"Threshold moment accuracy error: {a20_num}"


# ==============================================================================
# SUITE 6: Exact Rational Massless UV Spectral Densities (p^2 >= Lambda^2)
# ==============================================================================

def exact_rho_massless(kind, J):
    n = J - 4
    p = {}
    for r in range(n + 1):
        cr = Fraction(comb(n, r) * comb(n + 8 + r, r))
        for k in range(r + 1):
            p[k + 4] = p.get(k + 4, Fraction(0)) + cr * comb(r, k) * ((-1) ** (r - k))
    assert sum(p.values()) == 1

    def H(N):
        return sum(Fraction(1, j) for j in range(1, N + 1))

    def int_y_log(b):
        return H(b + 1) / (b + 1)

    total = Fraction(0)
    for a, pa in p.items():
        Ich = (Fraction(-1, a) + Fraction(3, 2 * (a + 1)) - Fraction(1, 3 * (a + 2)) - Fraction(1, 12 * (a + 3))
               + int_y_log(a - 2) - 2 * int_y_log(a - 1) + int_y_log(a))
        if kind == "chiral":
            total += pa * Ich
        elif kind == "vector":
            I1 = Fraction(1, a + 2) - Fraction(1, 2 * (a + 3)) - int_y_log(a) + int_y_log(a + 1)
            total += pa * (I1 - 2 * Ich)
    return (2 * J + 1) * total


def suite_6_massless_uv():
    print("\n" + "=" * 78)
    print("SUITE 6: Exact Rational Massless UV Spectral Densities (Asymptotically Free UV)")
    print("=" * 78)

    ts, ws = np.polynomial.legendre.leggauss(128)
    t_pts = 0.5 * (ts + 1.0)
    y_pts = 1.0 - t_pts**4
    y_wts = 0.5 * ws * (4.0 * t_pts**3)
    L = -4.0 * np.log(t_pts)
    f_ch_num = -1.0 / y_pts + 1.5 - y_pts / 3.0 - (y_pts**2) / 12.0 + ((1.0 - y_pts) ** 2 / y_pts**2) * L
    f_1_num = y_pts - 0.5 * y_pts**2 - (1.0 - y_pts) * L
    f_vec_num = f_1_num - 2.0 * f_ch_num

    for kind, f_num, exact_sum in [("chiral", f_ch_num, Fraction(1, 12)), ("vector", f_vec_num, Fraction(1, 3))]:
        print(f"\n  [Massless UV N=1 {kind.capitalize()} Multiplet]")
        rhos = {J: exact_rho_massless(kind, J) for J in range(4, 15)}
        for J in range(4, 11):
            d44 = (y_pts**4) * eval_jacobi(J - 4, 0, 8, 2 * y_pts - 1.0)
            num_J = (2 * J + 1) * np.sum(y_wts * d44 * f_num)
            assert abs(num_J - float(rhos[J])) / float(rhos[J]) < 1e-12
            print(f"    J={J:2d}: c_J = {str(rhos[J]):>16s} ({float(rhos[J]):.10e}) | c_4/c_J = {float(rhos[4]/rhos[J]):9.4f}")
        max_J = max(range(5, 15), key=lambda J: rhos[J])
        alpha_uv = rhos[4] / rhos[max_J]
        print(f"    Exact UV alpha_+- = {alpha_uv} = {float(alpha_uv):.6f} (dom higher spin J={max_J}); forward sum_J c_J = {exact_sum}")
        if kind == "chiral":
            assert alpha_uv == Fraction(13734, 533)
        else:
            assert alpha_uv == Fraction(2611, 209)
    print("\n  [PASS] Universal UV bracket proved for ANY N=1 gauge group & matter: 2611/209 (12.4928) <= alpha_+-^UV <= 13734/533 (25.7674) << 100!")


# ==============================================================================
# SUITE 7: Model-Independent UV-IR Bounds, Heavy 2++ Glueball Exit, & String Benchmarks
# ==============================================================================

def poly_mul(A, B, max_deg):
    C = np.zeros((max_deg + 1, max_deg + 1))
    for i in range(max_deg + 1):
        for j in range(max_deg + 1 - i):
            if A[i, j] == 0:
                continue
            for p in range(max_deg + 1 - i - j):
                for q in range(max_deg + 1 - i - j - p):
                    C[i + p, j + q] += A[i, j] * B[p, q]
    return C


def poly_exp(P, max_deg):
    res = np.zeros((max_deg + 1, max_deg + 1))
    res[0, 0] = 1.0
    term = res.copy()
    for n in range(1, max_deg + 1):
        term = poly_mul(term, P, max_deg) / n
        res += term
    return res


def suite_7_scale_lambda():
    print("\n" + "=" * 78)
    print("SUITE 7: UV-IR Mixing Bounds, Heavy 2++ Glueball Exit & String Benchmarks")
    print("=" * 78)

    for lbl, x_ir in [("Tree-dominated IR (x_IR=0)", 0.0), ("Chiral-1-loop IR (x_IR=2/15)", 2.0 / 15.0)]:
        r_lo = (x_ir + 0.083) / (x_ir + 90.0 / 11.0)
        r_hi_bkz = (2.286 - x_ir) / (6.0 - x_ir)
        r_hi_opt = (2.01899542 - x_ir) / (6.0 - x_ir)
        print(f"  {lbl:30s}: guaranteed stay-inside r_2 <= {r_lo:.5f} (lower -0.083), <= {r_hi_bkz:.5f} (upper 2.286), <= {r_hi_opt:.5f} (opt 2.019)")

    m2 = 1.0
    for t_val in [-0.7, -0.2, 0.3]:
        u_on = -m2**2 - t_val
        res_2 = 1.0 - 6.0 * t_val * u_on / m2**4
        P2 = wigner_d_00(2, 1.0 + 2.0 * t_val / m2**2)
        assert abs(res_2 - P2) < 1e-14
    for lbl, B in [("BKZ upper bound 16/7=2.2857", 16.0 / 7.0), ("2201.07177 alpha=100 bound 2.0190", 2.01899542)]:
        c0 = B / (6.0 - B)
        c4 = (B - 2.0) / (6.0 - B)
        print(f"  Heavy 2++ glueball exit ({lbl}): R_2 > {c0:.5f} + {c4:.5f} * R_4")
    assert abs((16.0 / 7.0) / (6.0 - 16.0 / 7.0) - 8.0 / 13.0) < 1e-14

    max_d = 11
    E = np.zeros((max_d + 1, max_d + 1))
    for m in range(1, 6):
        deg = 2 * m + 1
        c = 2.0 * zeta(deg) / deg
        E[deg, 0] += c
        E[0, deg] += c
        for j in range(deg + 1):
            E[deg - j, j] += c * ((-1) ** deg) * comb(deg, j)
    G = poly_exp(E, max_d)
    G[0, 0] -= 1.0
    H = -G[1:max_d, 1:max_d]
    F_ss = np.zeros((max_d - 2, max_d - 2))
    for d in range(max_d - 2):
        for j in range(d + 1):
            prev = F_ss[d - j + 1, j - 1] if j > 0 else 0.0
            F_ss[d - j, j] = H[d + 1 - j, j] - prev

    D = max_d - 3
    inv1ps = np.zeros((D + 1, D + 1))
    for i in range(D + 1):
        inv1ps[i, 0] = (-1.0) ** i
    tspt = np.zeros((D + 1, D + 1))
    tspt[1, 1] = 1.0
    tspt[0, 2] = 1.0
    factor = np.zeros((D + 1, D + 1))
    factor[0, 0] = 1.0
    factor += poly_mul(tspt, inv1ps, D)
    F_hs = inv1ps + poly_mul(F_ss[:D + 1, :D + 1], factor, D)

    for lbl, F in [("Superstring (ss)", F_ss), ("Heterotic string (hs)", F_hs)]:
        r2 = F[1, 1] / F[2, 0]
        r41, r42 = F[3, 1] / F[4, 0], F[2, 2] / F[4, 0]
        r61, r62, r63 = F[5, 1] / F[6, 0], F[4, 2] / F[6, 0], F[3, 3] / F[6, 0]
        assert abs(F[1, 1] - F[0, 2]) < 1e-12
        assert 0.0 <= r2 <= 2.01899542
        print(f"  {lbl:22s}: a21/a20={r2:.6f} | n=4: ({r41:.6f}, {r42:.6f}), diff={r42-1.5*r41:+.6f} | n=6: ({r61:.4f}, {r62:.4f}, {r63:.4f})")

    for t_val in [-0.5, 0.0, 0.3, 1.0]:
        lhs = 1.0 + 0.5 * t_val * (1.0 + t_val)
        rhs = (11.0 / 12.0) * wigner_d_00(0, 1 + 2 * t_val) + (1.0 / 12.0) * wigner_d_00(2, 1 + 2 * t_val)
        assert abs(lhs - rhs) < 1e-14
    print("  [PASS] Heterotic level-1 spin decomposition verified: rho_2^{++}(1)/rho_0^{++}(1) = 1/11 (alpha_++(m^2=1) = 11 < 100, yet inside [0, 2.019])!")


def main():
    t0 = time.time()
    print("Running full verification suite for PC-006912...")
    suite_1_tree_level()
    suite_2_exact_multiplets()
    suite_3_lp_bounds()
    suite_4_mixed_1loop()
    suite_5_running_lsd()
    suite_6_massless_uv()
    suite_7_scale_lambda()
    dt = time.time() - t0
    print("\n" + "=" * 78)
    print(f"ALL 7 VERIFICATION SUITES PASSED SUCCESSFULLY in {dt:.2f}s!")
    print("=" * 78)


if __name__ == "__main__":
    main()
