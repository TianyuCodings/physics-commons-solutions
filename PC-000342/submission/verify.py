#!/usr/bin/env python3
"""
Self-contained verification script for PC-000342 (PC-342):
"Does quantum superposition survive at increasing mechanical macroscopicity?"

Dependencies: Python 3 stdlib, numpy, scipy only (no network, no external data files).
Verifies Theorems 1-4 (including Phase-2 Theorems 2B and 4D) and all quantitative
benchmark comparisons in SOLUTION.md.
"""

import os

for _env_var in (
    "OPENBLAS_NUM_THREADS",
    "OMP_NUM_THREADS",
    "MKL_NUM_THREADS",
    "NUMEXPR_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
    "BLIS_NUM_THREADS",
):
    os.environ.setdefault(_env_var, "1")

import math
import time
from fractions import Fraction
from math import exp, factorial, lgamma, log, log10, pi, sin, sqrt

import numpy as np
from scipy.integrate import quad
from scipy.linalg import expm
from scipy.optimize import minimize_scalar
from scipy.sparse import csc_matrix
from scipy.sparse.linalg import expm_multiply
from scipy.special import eval_legendre, i0e, j1, sici, spherical_jn

# ==============================================================================
# Exact CODATA physical constants & GRW/CSL benchmark dictionary
# ==============================================================================
HBAR = 1.054571817e-34       # J s
H_PLANCK = 2.0 * pi * HBAR   # J s
KB = 1.380649e-23            # J / K
C0 = 299792458.0             # m / s
ME = 9.1093837015e-31        # kg
AMU = 1.66053906660e-27      # kg
RC_GRW = 100e-9              # m (standard GRW/CSL localization length)
LAM_GRW = 1e-16              # s^-1 (GRW 1986)
LAM_CSL = 2.2e-17            # s^-1 (Ghirardi-Pearle-Rimini 1990)
TAU_GRW = (AMU / ME) ** 2 / LAM_GRW
TAU_CSL = (AMU / ME) ** 2 / LAM_CSL
MU_GRW = log10(TAU_GRW)
MU_CSL = log10(TAU_CSL)


# ==============================================================================
# Exact Wigner 3j and 6j helpers (pure stdlib math.lgamma)
# ==============================================================================
def wigner3j(j1, j2, j3, m1, m2, m3):
    if m1 + m2 + m3 != 0:
        return 0.0
    if abs(m1) > j1 or abs(m2) > j2 or abs(m3) > j3:
        return 0.0
    if j3 < abs(j1 - j2) or j3 > j1 + j2:
        return 0.0
    j1, j2, j3, m1, m2, m3 = int(j1), int(j2), int(j3), int(m1), int(m2), int(m3)
    log_tri = (
        lgamma(j1 + j2 - j3 + 1)
        + lgamma(j1 - j2 + j3 + 1)
        + lgamma(-j1 + j2 + j3 + 1)
        - lgamma(j1 + j2 + j3 + 2)
    )
    log_pre = 0.5 * (
        log_tri
        + lgamma(j1 + m1 + 1)
        + lgamma(j1 - m1 + 1)
        + lgamma(j2 + m2 + 1)
        + lgamma(j2 - m2 + 1)
        + lgamma(j3 + m3 + 1)
        + lgamma(j3 - m3 + 1)
    )
    tmin = max(0, j2 - j3 - m1, j1 - j3 + m2)
    tmax = min(j1 + j2 - j3, j1 - m1, j2 + m2)
    s = 0.0
    for t in range(tmin, tmax + 1):
        ld = (
            lgamma(t + 1)
            + lgamma(j3 - j2 + t + m1 + 1)
            + lgamma(j3 - j1 + t - m2 + 1)
            + lgamma(j1 + j2 - j3 - t + 1)
            + lgamma(j1 - t - m1 + 1)
            + lgamma(j2 - t + m2 + 1)
        )
        s += ((-1) ** t) * exp(log_pre - ld)
    return ((-1) ** (j1 - j2 - m3)) * s


def wigner6j(j1, j2, j3, j4, j5, j6):
    tris = [(j1, j2, j3), (j1, j5, j6), (j4, j2, j6), (j4, j5, j3)]
    log_del = 0.0
    for a, b, c in tris:
        if c < abs(a - b) or c > a + b or (a + b + c) % 1 != 0:
            return 0.0
        log_del += 0.5 * (
            lgamma(a + b - c + 1)
            + lgamma(a - b + c + 1)
            + lgamma(-a + b + c + 1)
            - lgamma(a + b + c + 2)
        )
    tmin = max(j1 + j2 + j3, j1 + j5 + j6, j4 + j2 + j6, j4 + j5 + j3)
    tmax = min(j1 + j2 + j4 + j5, j2 + j3 + j5 + j6, j3 + j1 + j6 + j4)
    s = 0.0
    for t in range(int(tmin), int(tmax) + 1):
        ld = (
            lgamma(t - j1 - j2 - j3 + 1)
            + lgamma(t - j1 - j5 - j6 + 1)
            + lgamma(t - j4 - j2 - j6 + 1)
            + lgamma(t - j4 - j5 - j3 + 1)
            + lgamma(j1 + j2 + j4 + j5 - t + 1)
            + lgamma(j2 + j3 + j5 + j6 - t + 1)
            + lgamma(j3 + j1 + j6 + j4 - t + 1)
        )
        s += ((-1) ** t) * exp(log_del + lgamma(t + 2) - ld)
    return s


def M_tensor_analytic(K, L, s, j2, j2p, j1, j1p, k1):
    k2 = k1 + s
    return (
        ((-1) ** (j1 + j2 + K + L))
        * sqrt((2 * j2 + 1) * (2 * j2p + 1) * (2 * j1 + 1) * (2 * j1p + 1))
        * wigner3j(j2, L, j1, -k2, s, k1)
        * wigner3j(j2p, L, j1p, -k2, s, k1)
        * wigner6j(j2, j2p, K, j1p, j1, L)
    )


# ==============================================================================
# Exact orientational MMM decay functions theta_3D(x; cos_chi)
# ==============================================================================
def theta_rod(x, c=0.0, n_gl=40):
    t, w = np.polynomial.legendre.leggauss(n_gl)
    s = 0.5 * t
    w = 0.5 * w
    S1, S2 = np.meshgrid(s, s, indexing="ij")
    W = np.outer(w, w)
    a = 0.5 * x * x
    z_arg = 2.0 * a * S1 * S2 * (1.0 - c * c)
    t1 = np.exp(-a * (S1 - S2) ** 2)
    t2 = (
        np.exp(-a * (S1**2 + S2**2) + 2.0 * a * S1 * S2 * (c**2) + np.abs(z_arg))
        * i0e(z_arg)
    )
    return float(np.sum(W * (t1 - t2)))


def theta_ideal_dumbbell(x, c=0.0):
    a = 0.25 * x * x
    t1 = 0.5 * (1.0 + exp(-2.0 * a))
    t2 = 0.5 * (1.0 + exp(-2.0 * a * c * c)) * i0e(a * (1.0 - c * c))
    return t1 - t2


def theta_axisym_multipole(x, rho_q_fn, c=0.0, Lmax=30):
    mu_pts, mu_w = np.polynomial.legendre.leggauss(48)
    u_pts, u_w = np.polynomial.legendre.leggauss(42)
    u = 4.5 * (u_pts + 1.0)
    wu = 4.5 * u_w * sqrt(2.0 / pi) * (u**2) * np.exp(-0.5 * u**2)
    L_list = list(range(2, Lmax + 1, 2))
    PL_mu = np.array([eval_legendre(L, mu_pts) for L in L_list])
    PL_c2 = np.array([1.0 - eval_legendre(L, c) ** 2 for L in L_list])
    total = 0.0
    for ui, wui in zip(u, wu):
        rho_q = rho_q_fn(ui * x, mu_pts)
        proj = 0.5 * np.dot(PL_mu, mu_w * rho_q)
        cL2_over_2L1 = np.array([(2 * L + 1) * (p**2) for L, p in zip(L_list, proj)])
        total += wui * float(np.dot(cL2_over_2L1, PL_c2))
    return total


def rho_cyl_fn(R_over_l):
    def fn(ux, mu):
        sin_mu = np.sqrt(1.0 - mu**2)
        fz = np.sinc(0.5 * ux * mu / pi)
        arg_r = ux * R_over_l * sin_mu
        fr = np.where(arg_r < 1e-8, 1.0, 2.0 * j1(arg_r) / np.where(arg_r < 1e-8, 1.0, arg_r))
        return fz * fr
    return fn


def rho_spheroid_fn(R_over_l):
    # Prolate/oblate spheroid: semi-axis a=l/2 along z, b=R transverse
    # Form factor: 3 j1(Q)/Q where Q = ux * sqrt((mu/2)^2 + (R/l)^2 (1-mu^2))
    def fn(ux, mu):
        Q = ux * np.sqrt(0.25 * mu**2 + (R_over_l**2) * (1.0 - mu**2))
        return np.where(Q < 1e-8, 1.0, 3.0 * spherical_jn(1, Q) / np.where(Q < 1e-8, 1.0, Q))
    return fn


def rho_dumbbell_spheres_fn(R_over_l):
    # Two uniform spheres of radius R with centers at z = +-(l/2 - R), tip-to-tip length l
    half_sep = 0.5 - R_over_l
    def fn(ux, mu):
        yR = ux * R_over_l
        fsph = 1.0 if yR < 1e-8 else 3.0 * spherical_jn(1, yR) / yR
        return fsph * np.cos(ux * half_sep * mu)
    return fn


def rho_ring_fn():
    # Thin circular ring of diameter l in xy-plane (z=0): J_0(ux/2 * sqrt(1-mu^2))
    from scipy.special import j0
    def fn(ux, mu):
        return j0(0.5 * ux * np.sqrt(1.0 - mu**2))
    return fn


def rho_disk_fn():
    # Thin circular disk of diameter l in xy-plane (z=0): 2 J_1(ux/2 * sqrt(1-mu^2)) / (...)
    def fn(ux, mu):
        arg = 0.5 * ux * np.sqrt(1.0 - mu**2)
        return np.where(arg < 1e-8, 1.0, 2.0 * j1(arg) / np.where(arg < 1e-8, 1.0, arg))
    return fn


# ==============================================================================
# SECTION 1: Macroscopicity-CSL/GRW Dictionary & Pedalino (2026) Scale Audit
# ==============================================================================
def verify_section_1():
    print("=" * 78)
    print("SECTION 1: MACROSCOPICITY-GRW/CSL DICTIONARY & PEDALINO (2026) SCALE AUDIT")
    print("=" * 78)
    print(f"  (1 amu / m_e)^2 = {(AMU / ME)**2:.6e}  (log10 = {log10((AMU/ME)**2):.5f})")
    print(f"  Standard GRW (lam=1e-16 s^-1, rC=100 nm):    tau_e = {TAU_GRW:.4e} s, mu_GRW = {MU_GRW:.4f}")
    print(f"  Standard CSL (lam=2.2e-17 s^-1, rC=100 nm):  tau_e = {TAU_CSL:.4e} s, mu_CSL = {MU_CSL:.4f}")
    assert abs(MU_GRW - 22.5215) < 1e-3
    assert abs(MU_CSL - 23.1791) < 1e-3

    # Exact Pedalino et al. (2026, Nature 649, 866) Eq. (10) reduction exponent gamma_TL(sigma_q)
    def gamma_TL(m_kg, R_cl, L, v_z, d, hbar_over_sq):
        L_T = m_kg * v_z * d**2 / H_PLANCK
        aR = R_cl / hbar_over_sq
        bX = (d * L / L_T) / hbar_over_sq
        def integrand(z):
            yR = aR * z
            j1v = yR / 3.0 if yR < 1e-6 else spherical_jn(1, yR)
            yX = bX * z
            fv = (yX**2) / 18.0 if yX < 1e-5 else 1.0 - sici(yX)[0] / yX
            return exp(-0.5 * z * z) * (j1v**2) * fv
        val, _ = quad(integrand, 0.0, 14.0, limit=200, epsabs=1e-13, epsrel=1e-11)
        return 2.0 * sqrt(2.0 / pi) * (3.0 * m_kg / (aR * ME)) ** 2 * (L / v_z) * val

    m_Na = 172e3 * AMU
    rho_Na = 968.0
    R_Na = (3.0 * m_Na / (4.0 * pi * rho_Na)) ** (1.0 / 3.0)
    L_M, v_M, d_M = 0.983, 160.0, 133e-9
    g_10 = gamma_TL(m_Na, R_Na, L_M, v_M, d_M, 10e-9)
    g_GRW = gamma_TL(m_Na, R_Na, L_M, v_M, d_M, sqrt(2.0) * RC_GRW)
    res_pk = minimize_scalar(
        lambda lhq: -gamma_TL(m_Na, R_Na, L_M, v_M, d_M, 10.0**lhq),
        bounds=(-8.7, -7.0),
        method="bounded",
    )
    hq_pk = 10.0**res_pk.x
    g_pk = -res_pk.fun
    shift_eq10 = log10(g_GRW / g_10)
    print(f"\n  Pedalino (2026) Eq. (10) (m=172 kDa, R={R_Na*1e9:.2f} nm, L=0.983 m, v=160 m/s, d=133 nm):")
    print(f"    Peak sensitivity at hbar/sigma_q = {hq_pk*1e9:.2f} nm (rC = {hq_pk*1e9/sqrt(2):.2f} nm)")
    print(f"    Eq.(10) shift mu(rC=100 nm) - mu(hbar/sigma_q=10 nm) = {shift_eq10:+.4f} dex")
    print(f"    (Implies mu(rC=100 nm) ~ {15.4524 + shift_eq10:.3f} vs external uncalibrated Zenodo Bayesian ref 14.4800, diff={abs(15.4524+shift_eq10-14.4800):.3f} dex)")
    assert abs(shift_eq10 - (-0.9564)) < 1e-3

    # Proposed vertical interferometer (100x mass, 100x flight time, fixed L/L_T)
    m_v = 100.0 * m_Na
    R_v = (3.0 * m_v / (4.0 * pi * rho_Na)) ** (1.0 / 3.0)
    L_v, v_v = 10.0 * L_M, v_M / 10.0
    res_v = minimize_scalar(
        lambda lhq: -gamma_TL(m_v, R_v, L_v, v_v, d_M, 10.0**lhq),
        bounds=(-8.2, -6.5),
        method="bounded",
    )
    hq_v = 10.0**res_v.x
    g_v_pk = -res_v.fun
    g_v_GRW = gamma_TL(m_v, R_v, L_v, v_v, d_M, sqrt(2.0) * RC_GRW)
    dmu_pk = log10(g_v_pk / g_pk)
    dmu_grw = log10(g_v_GRW / g_GRW)
    print(f"  Proposed vertical MUSCLE (100x m=17.2 MDa, R={R_v*1e9:.2f} nm, 100x T_flight, fixed L/L_T):")
    print(f"    Peak at hbar/sigma_q = {hq_v*1e9:.1f} nm (rC = {hq_v*1e9/sqrt(2):.1f} nm)")
    print(f"    Delta mu_peak = {dmu_pk:+.3f} dex (vs naive +6.000; finite-sphere loss = {dmu_pk-6.0:+.3f} dex) -> mu_peak ~ {15.45 + dmu_pk:.2f}")
    print(f"    Delta mu(100nm) = {dmu_grw:+.3f} dex -> mu(100nm) ~ {14.48 + dmu_grw:.2f} (still {MU_GRW - (14.48 + dmu_grw):.2f} dex below GRW)")
    assert abs(dmu_pk - 5.790) < 0.02


# ==============================================================================
# SECTION 2: Theorem 1 - Exact SO(3) Tensor Reduction, Rational Product Proof,
#            Non-Perturbative Floquet Check, & Classical-Baseline Decoupling
# ==============================================================================
def verify_section_2():
    print("\n" + "=" * 78)
    print("SECTION 2: THEOREM 1 - EXACT SO(3) REDUCTION & PLANAR-BOUND RESOLUTION")
    print("=" * 78)

    # 2a. Direct operator-trace verification of M^{(K,L;s)} across K=1,2; L=1,2; s in {-1,0,+1}
    Jmax = 4
    states = [(j, m, k) for j in range(Jmax + 1) for m in range(-j, j + 1) for k in range(-j, j + 1)]
    idx = {st: i for i, st in enumerate(states)}
    N = len(states)

    def build_DL(L, q, s):
        M = np.zeros((N, N), dtype=complex)
        for (j2, m2, k2), i2 in idx.items():
            for (j1, m1, k1), i1 in idx.items():
                if m1 + q != m2 or k1 + s != k2:
                    continue
                val = (
                    ((-1) ** (m2 - k2))
                    * sqrt((2 * j2 + 1) * (2 * j1 + 1))
                    * wigner3j(j2, j1, L, -m2, m1, q)
                    * wigner3j(j2, j1, L, -k2, k1, s)
                )
                M[i2, i1] = val
        return M

    def build_T(K, j, jp, k):
        T = np.zeros((N, N), dtype=complex)
        for m in range(-min(j, jp), min(j, jp) + 1):
            T[idx[(j, m, k)], idx[(jp, m, k)]] = (
                ((-1) ** (j - m)) * sqrt(2 * K + 1) * wigner3j(j, jp, K, m, -m, 0)
            )
        return T

    max_err_tensor = 0.0
    n_checks = 0
    for L, s_vals in [(1, [-1, 0, 1]), (2, [0])]:
        for s in s_vals:
            Ds = [build_DL(L, q, s) for q in range(-L, L + 1)]
            for K in [1, 2]:
                for j1 in range(1, Jmax):
                    for dj in range(0, min(K + 1, Jmax - j1)):
                        j1p = j1 + dj
                        for k1 in range(-j1, j1 + 1):
                            T1 = build_T(K, j1, j1p, k1)
                            if np.linalg.norm(T1) < 1e-12:
                                continue
                            out = sum(D @ T1 @ D.conj().T for D in Ds)
                            k2 = k1 + s
                            for j2 in range(max(0, j1 - L), min(Jmax, j1 + L + 1)):
                                for j2p in range(max(0, j1p - L), min(Jmax, j1p + L + 1)):
                                    if abs(k2) > min(j2, j2p):
                                        continue
                                    T2 = build_T(K, j2, j2p, k2)
                                    if np.linalg.norm(T2) < 1e-12:
                                        continue
                                    num = np.trace(T2.conj().T @ out).real
                                    ana = M_tensor_analytic(K, L, s, j2, j2p, j1, j1p, k1)
                                    err = abs(num - ana)
                                    max_err_tensor = max(max_err_tensor, err)
                                    n_checks += 1
    print(f"  [2a] Exact SO(3) Wigner-3j/6j tensor formula ({n_checks} matrix elements, K=1..2, L=1..2, s=-1..+1):")
    print(f"       max |M_num - M_analytic| = {max_err_tensor:.3e}  (PASS)")
    assert max_err_tensor < 1e-13

    # 2b. Exact Fraction proof of M^{(2,2p;0)}_{(j,j+2),(j,j+2)} = [P_{2p}(0)]^2 prod_{r=1}^p (u^2-(r+1/2)^2)/(u^2-(r-1)^2)
    def exact_M_lhs(j, p):
        L = 2 * p
        if j < p:
            return Fraction(0)
        t = 2 * j + 4 + L
        f2 = Fraction(
            factorial(2 * j - L) * (factorial(L) ** 2) * factorial(j + p),
            factorial(2 * j + L + 1) * (factorial(p) ** 2) * factorial(j - p),
        )
        f3 = Fraction(
            factorial(2 * j + 4 - L) * (factorial(L) ** 2) * factorial(j + 2 + p),
            factorial(2 * j + L + 5) * (factorial(p) ** 2) * factorial(j + 2 - p),
        )
        f14 = Fraction(factorial(2 * j) * 24, factorial(2 * j + 5))
        racah = Fraction(factorial(t + 1), (factorial(L) ** 2) * 24 * factorial(2 * j - L))
        return (2 * j + 1) * (2 * j + 5) * f2 * f3 * f14 * racah

    def exact_M_rhs(j, p):
        if j < p:
            return Fraction(0)
        P2p0 = Fraction(factorial(2 * p), (4**p) * (factorial(p) ** 2))
        prod = P2p0 * P2p0
        u = Fraction(2 * j + 3, 2)
        for r in range(1, p + 1):
            a = Fraction(2 * r + 1, 2)
            b = Fraction(r - 1, 1)
            prod *= (u * u - a * a) / (u * u - b * b)
        return prod

    exact_cases = 0
    for p in range(1, 8):
        P2p0_sq = Fraction(factorial(2 * p), (4**p) * (factorial(p) ** 2)) ** 2
        for j in range(0, 20):
            lhs = exact_M_lhs(j, p)
            rhs = exact_M_rhs(j, p)
            assert lhs == rhs
            assert Fraction(0) <= lhs < P2p0_sq
            exact_cases += 1
    print(f"  [2b] Exact Fraction rational product identity ({exact_cases} cases, p=1..7, j=0..19):")
    print(f"       0 mismatches; strict inequality 0 <= M < [P_{{2p}}(0)]^2 verified for all cases (PASS)")

    # Verify O(j^-2) asymptotic coefficient 3 L(L+1)/(8 u^2)
    j_asym = 500
    u_asym = j_asym + 1.5
    max_asym_err = 0.0
    for p in range(1, 6):
        L = 2 * p
        P2p0_sq = (factorial(2 * p) / ((4**p) * (factorial(p) ** 2))) ** 2
        M_exact = float(exact_M_rhs(j_asym, p))
        c_num = (1.0 - M_exact / P2p0_sq) * (u_asym**2)
        c_ana = 3.0 * L * (L + 1) / 8.0
        max_asym_err = max(max_asym_err, abs(c_num - c_ana) / c_ana)
    print(f"       Asymptotic coefficient 3*L*(L+1)/8 at j={j_asym} (L=2..10): max rel err = {max_asym_err:.3e}  (PASS)")
    assert max_asym_err < 1e-3

    # 2c. Non-perturbative Floquet check of 3D linear rotor vs 2D planar (L=2, j0=30, finite eps*T_rev up to 12.6)
    j0, dJ, L_ch = 30, 16, 2
    basis3 = [
        (j, j + dj)
        for j in range(max(0, j0 - dJ), j0 + dJ + 1)
        for dj in (-2, 0, 2)
        if max(0, j0 - dJ) <= j + dj <= j0 + dJ and not (j == 0 and j + dj == 0)
    ]
    bidx3 = {b: i for i, b in enumerate(basis3)}
    N3 = len(basis3)
    L0_3 = np.zeros((N3, N3), dtype=complex)
    D_3 = np.zeros((N3, N3), dtype=complex)
    dvec3 = np.zeros(N3, dtype=complex)
    v0_3 = np.zeros(N3, dtype=complex)
    for i1, (j1, j1p) in enumerate(basis3):
        L0_3[i1, i1] = -1j * 0.5 * (j1 * (j1 + 1) - j1p * (j1p + 1))
        D_3[i1, i1] -= 1.0
        dvec3[i1] = ((-1) ** j1p) * sqrt((2 * j1 + 1) * (2 * j1p + 1) / 5.0) * wigner3j(j1, j1p, 2, 0, 0, 0)
        if j1p == j1 + 2:
            v0_3[i1] = exp(-0.5 * ((j1 - j0) / 3.0) ** 2) * dvec3[i1].conj()
        for j2 in range(max(0, j1 - L_ch), j1 + L_ch + 1):
            for j2p in range(max(0, j1p - L_ch), j1p + L_ch + 1):
                if (j2, j2p) in bidx3:
                    D_3[bidx3[(j2, j2p)], i1] += M_tensor_analytic(2, L_ch, 0, j2, j2p, j1, j1p, 0)
    obs0 = np.dot(dvec3, v0_3).real
    T_rev = 2.0 * pi
    print(f"  [2c] Non-perturbative 3D revival decay (L=2, j0={j0}, theta_2D=0.75000000):")
    for eps in [0.005, 0.2, 1.0, 2.0]:
        vT = expm((L0_3 + eps * D_3) * T_rev) @ v0_3
        theta_eff = -log(np.dot(dvec3, vT).real / obs0) / (eps * T_rev)
        assert theta_eff > 0.75
        print(f"       eps*T_rev={eps*T_rev:6.3f}: theta_3D={theta_eff:.8f}  (excess over 2D = {theta_eff - 0.75:+.3e} > 0)")

    # 2d. Classical baseline (dj=0) decoupling: exact 6/(2j+1)^2 for L=1 and 3 L(L+1)/(2j+1)^2 + O(j^-6)
    def d200_diag(j):
        return ((-1) ** j) * (2 * j + 1) / sqrt(5.0) * wigner3j(j, j, 2, 0, 0, 0)

    err_L1 = 0.0
    for j in [5, 10, 50, 100]:
        s = sum(
            (d200_diag(jp) / d200_diag(j)) * M_tensor_analytic(2, 1, 0, jp, jp, j, j, 0)
            for jp in (j - 1, j + 1)
        )
        err_L1 = max(err_L1, abs((1.0 - s) - 6.0 / ((2 * j + 1) ** 2)))
    s_L2 = sum(
        (d200_diag(jp) / d200_diag(200)) * M_tensor_analytic(2, 2, 0, jp, jp, 200, 200, 0)
        for jp in range(198, 203)
    )
    rel_L2 = abs((1.0 - s_L2) - 18.0 / (401.0**2)) / (18.0 / (401.0**2))
    print(f"  [2d] Classical baseline (dj=0) decay rate:")
    print(f"       L=1 exact 6/(2j+1)^2 (j=5..100): max abs err = {err_L1:.2e}  (PASS)")
    print(f"       L=2 vs 3L(L+1)/(2j+1)^2 at j=200: rel diff   = {rel_L2:.2e}  (PASS)")
    assert err_L1 < 1e-12 and rel_L2 < 1e-7


# ==============================================================================
# SECTION 3: Theorem 2 - Symmetric-Top Cone Theorem, Full 3D Thermal Revival
#            Decoherence (with s=+-1 transverse dipoles), & Magic-Angle Boost
# ==============================================================================
def verify_section_3():
    print("\n" + "=" * 78)
    print("SECTION 3: THEOREM 2 - CONE THEOREM, 3D THERMAL DECAY & MAGIC ANGLE")
    print("=" * 78)

    # 3a. Verify Cone Theorem for BOTH dj=1 and dj=2 at L=2,4,6 (j=300)
    j = 300
    max_cone_err = 0.0
    for L in [2, 4, 6]:
        for c in [0.0, 0.3, 1.0 / sqrt(3.0), 0.8]:
            k = int(round(j * c))
            ca = k / j
            ana = 1.0 - eval_legendre(L, ca) ** 2
            for dj in [1, 2]:
                val = 1.0 - M_tensor_analytic(2, L, 0, j, j + dj, j, j + dj, k)
                max_cone_err = max(max_cone_err, abs(val - ana))
    print(f"  [3a] Cone theorem 1 - M -> 1 - [P_L(cos chi)]^2 (j=300, L=2,4,6, dj=1,2): max err = {max_cone_err:.4f} (O(1/j) PASS)")
    assert max_cone_err < 0.015

    # 3b. Verify full non-secular 3D symmetric-top thermal evolution (s in {-1, 0, +1}) at j0=80
    def exact_symtop_thermal_rate(j0, k0, g_par, g_perp, dj_init=2, dJ=8, dK=8):
        basis = [
            (jj, jp, k)
            for jj in range(max(0, j0 - dJ), j0 + dJ + 1)
            for jp in range(max(0, jj - 2), jj + 3)
            if j0 - dJ <= jp <= j0 + dJ
            for k in range(max(-min(jj, jp), k0 - dK), min(min(jj, jp), k0 + dK) + 1)
        ]
        bidx = {b: i for i, b in enumerate(basis)}
        Nb = len(basis)
        rows, cols, vals = [], [], []
        for i1, (j1, j1p, k1) in enumerate(basis):
            omega = 0.5 * (j1 * (j1 + 1) - j1p * (j1p + 1))
            rows.append(i1); cols.append(i1); vals.append(-1j * omega - (g_par + 2.0 * g_perp))
            for s, g in [(0, g_par), (-1, g_perp), (1, g_perp)]:
                if g == 0.0:
                    continue
                k2 = k1 + s
                for j2 in range(max(0, j1 - 1), j1 + 2):
                    for j2p in range(max(0, j1p - 1), j1p + 2):
                        if (j2, j2p, k2) in bidx:
                            v = M_tensor_analytic(2, 1, s, j2, j2p, j1, j1p, k1)
                            if abs(v) > 1e-15:
                                rows.append(bidx[(j2, j2p, k2)]); cols.append(i1); vals.append(g * v)
        Lmat = csc_matrix((vals, (rows, cols)), shape=(Nb, Nb))
        v0 = np.zeros(Nb, dtype=complex)
        dvec = np.zeros(Nb, dtype=complex)
        for i, (jj, jp, k) in enumerate(basis):
            dvec[i] = ((-1) ** (jp - k)) * sqrt((2 * jj + 1) * (2 * jp + 1) / 5.0) * wigner3j(jj, jp, 2, -k, k, 0)
            if jp == jj + dj_init and k == k0:
                v0[i] = exp(-0.5 * ((jj - j0) / 2.2) ** 2) * dvec[i].conj()
        obs0 = np.dot(dvec, v0).real
        vT = expm_multiply(Lmat * (2.0 * pi), v0)
        return -log(np.dot(dvec, vT).real / obs0) / (2.0 * pi)

    print("  [3b] Full non-secular 3D symmetric-top thermal revival rate vs Gamma_par(1-c^2)+Gamma_perp(1+c^2) (j0=80):")
    for c_target, gp, gt, dj_i, tag in [
        (0.0, 0.05, 0.00, 2, "k=0, par only   "),
        (0.0, 0.00, 0.05, 2, "k=0, perp only  "),
        (0.0, 0.04, 0.015, 2, "k=0, rod-like   "),
        (1.0 / sqrt(3.0), 0.03, 0.03, 2, "magic, isotropic"),
        (1.0 / sqrt(3.0), 0.04, 0.015, 2, "magic, rod (dj2)"),
        (1.0 / sqrt(3.0), 0.04, 0.015, 1, "magic, rod (dj1)"),
    ]:
        k0 = int(round(80 * c_target))
        ca = k0 / 80.0
        r_num = exact_symtop_thermal_rate(80, k0, gp, gt, dj_init=dj_i)
        r_ana = gp * (1.0 - ca**2) + gt * (1.0 + ca**2)
        rel = abs(r_num - r_ana) / r_ana
        print(f"       {tag} (c={ca:.3f}): exact={r_num:.6f}, formula={r_ana:.6f}, rel_err={rel:.3%}")
        assert rel < 0.015

    # 3c. Triple Magic-Angle Enhancement & Quantum Revival Contrast check (j=200)
    j = 200
    k_mag = int(round(j / sqrt(3.0)))
    c_mag = k_mag / j
    d0_mag = (1.0 / 3.0) + (2.0 / 3.0) * (2 * j + 1) * (wigner3j(j, j, 2, -k_mag, k_mag, 0) ** 2)
    contrast_mag = 1.0 - d0_mag
    print(f"  [3c] Magic angle (cos chi = 1/sqrt(3), chi = 54.74 deg) triple enhancement:")
    print(f"       Quantum baseline at j=200: <cos^2 beta>_cl = {d0_mag:.5f} (exact 1/3), revival contrast = {contrast_mag:.5f} (exact 2/3, +33.3% vs k=0)")
    assert abs(d0_mag - 1.0 / 3.0) < 1e-3 and abs(contrast_mag - 2.0 / 3.0) < 1e-3

    # Exact thin-rod peak at k=0 vs magic angle
    res_r0 = minimize_scalar(lambda x: -theta_rod(x, 0.0), bounds=(5.0, 12.0), method="bounded")
    res_rm = minimize_scalar(lambda x: -theta_rod(x, 1.0 / sqrt(3.0)), bounds=(5.0, 12.0), method="bounded")
    print(f"       Thin-rod peak theta_m: k=0 -> {-res_r0.fun:.6f} (x={res_r0.x:.3f}); magic -> {-res_rm.fun:.6f} (x={res_rm.x:.3f}, {(-res_rm.fun)/(-res_r0.fun):.4f}x)")
    assert abs(-res_r0.fun - 0.119966) < 1e-4 and abs(-res_rm.fun - 0.143915) < 1e-4

    # Optimal angle u* = cos^2(chi*) for CSL(L=2)/thermal ratio across r = Gamma_perp/Gamma_par
    print("       Optimal nutation angle u*=cos^2(chi*) for L=2 CSL / thermal ratio:")
    for tag, r in [("Si needle (r=0.025)", 4.0 / (12.7**2)), ("SiO2 needle (r=0.416)", 4.0 / (3.1**2)), ("Isotropic (r=1)", 1.0), ("Disk (r->inf)", 1e6)]:
        u_opt = 1.0 / 3.0 if abs(r - 1.0) < 1e-9 else (3.0 * (1.0 + r) - 2.0 * sqrt(3.0 * r * (r + 2.0))) / (3.0 * (1.0 - r))
        R0 = 0.75 / (1.0 + r)
        Rm = 1.0 / (2.0 / 3.0 + 4.0 * r / 3.0)
        Ropt = 0.75 * (1.0 - u_opt) * (1.0 + 3.0 * u_opt) / ((1.0 - u_opt) + r * (1.0 + u_opt))
        print(f"         {tag:24s}: u*={u_opt:.4f} (chi*={math.degrees(math.acos(sqrt(u_opt))):5.2f} deg), gain(magic)={Rm/R0:.4f}x, gain(opt)={Ropt/R0:.4f}x")

    # 3d. Thermal-k equilibrium averages for symmetric tops
    print("  [3d] Thermal-k equilibrium averages (p(u) = (sqrt(aI)/2) u^{-1/2} (1+(aI-1)u)^{-3/2}):")
    for tag, Ic_I in [("Si nanorod (Ic/I=0.015)", 0.015), ("Isotropic (Ic/I=1.0)", 1.0), ("Thin disk (Ic/I=2.0)", 2.0)]:
        aI = 1.0 / Ic_I
        u_avg, _ = quad(lambda t: sqrt(aI) * (1.0 + (aI - 1.0) * t * t) ** (-1.5) * (t * t), 0.0, 1.0)
        f2_avg, _ = quad(lambda t: sqrt(aI) * (1.0 + (aI - 1.0) * t * t) ** (-1.5) * 0.75 * (1.0 - t * t) * (1.0 + 3.0 * t * t), 0.0, 1.0)
        print(f"       {tag:26s}: <cos^2 chi>={u_avg:.4f}, <1-P2^2>={f2_avg:.4f} ({f2_avg/0.75:.4f}x k=0)")

    # 3e. Theorem 2B: Exact closed-form finite-j rational formulas for general symmetric tops
    #     (k != 0, L=2 quadrupole, BOTH dj=1 and dj=2), finite-j magic-angle shift,
    #     enhancement/reduction regions, midpoint positivity, and k=j aligned spinning
    def tri_sq_frac(a, b, c):
        if c < abs(a - b) or c > a + b:
            return Fraction(0)
        return Fraction(
            factorial(a + b - c) * factorial(a - b + c) * factorial(-a + b + c),
            factorial(a + b + c + 1),
        )

    def M_L2_racah_frac(j, dj, k):
        # Independent exact Fraction evaluation of the full Wigner-3j and Wigner-6j Racah sums
        # (all irrational triangle & factorial square roots pair identically and cancel rationally)
        if j < 1 or abs(k) > j:
            return Fraction(0)
        j1, j2, j3 = j, j + dj, 2
        j4, j5, j6 = j + dj, j, 2

        def w3j_sum_part(J, kk):
            # Racah sum part of (J 2 J; -kk 0 kk)
            t0 = max(0, 2 - J + kk)
            t1 = min(2, J + kk)
            acc = Fraction(0)
            for t in range(t0, t1 + 1):
                den = (
                    factorial(t)
                    * factorial(J - 2 + t - kk)
                    * factorial(t)
                    * factorial(2 - t)
                    * factorial(J - t + kk)
                    * factorial(2 - t)
                )
                acc += Fraction((-1) ** t, den)
            sgn = -1 if (J - 2 - kk) % 2 else 1
            return sgn * acc

        # Product of squared prefactors:
        # 3j_1 has sqrt(tri(j,2,j) * (j-k)!(j+k)! * 2!2! * (j+k)!(j-k)!) = (j-k)!(j+k)!*2 * sqrt(tri(j,2,j))
        # 3j_2 has (j+dj-k)!(j+dj+k)!*2 * sqrt(tri(j+dj,2,j+dj))
        # 6j   has tri(j,j+dj,2) * sqrt(tri(j,2,j)) * sqrt(tri(j+dj,2,j+dj))
        # Total prefactor = 4 * (j-k)!(j+k)!(j+dj-k)!(j+dj+k)! * tri(j,j+dj,2) * tri(j,2,j) * tri(j+dj,2,j+dj)
        deltas_prod = tri_sq_frac(j1, j2, j3) * tri_sq_frac(j1, j5, j6) * tri_sq_frac(j4, j2, j6)
        fact_prod = (
            4
            * factorial(j - k)
            * factorial(j + k)
            * factorial(j + dj - k)
            * factorial(j + dj + k)
        )
        tmin = max(j1 + j2 + j3, j1 + j5 + j6, j4 + j2 + j6, j4 + j5 + j3)
        tmax = min(j1 + j2 + j4 + j5, j2 + j3 + j5 + j6, j3 + j1 + j6 + j4)
        s6 = Fraction(0)
        for t in range(tmin, tmax + 1):
            denom = (
                factorial(t - j1 - j2 - j3)
                * factorial(t - j1 - j5 - j6)
                * factorial(t - j4 - j2 - j6)
                * factorial(t - j4 - j5 - j3)
                * factorial(j1 + j2 + j4 + j5 - t)
                * factorial(j2 + j3 + j5 + j6 - t)
                * factorial(j3 + j1 + j6 + j4 - t)
            )
            s6 += Fraction(((-1) ** t) * factorial(t + 1), denom)
        return (
            (2 * j + 1)
            * (2 * j + 2 * dj + 1)
            * fact_prod
            * deltas_prod
            * w3j_sum_part(j, k)
            * w3j_sum_part(j + dj, k)
            * s6
        )

    def M_dj2_closed(j, k):
        u = Fraction(2 * j + 3, 2)
        return ((3 * k * k - u * u - Fraction(3, 4)) ** 2 - 4 * u * u) / (4 * u * u * (u * u - Fraction(1, 4)))

    def M_dj1_closed(j, k):
        v = Fraction(j + 1, 1)
        return (v * v - 7) * ((3 * k * k - v * v) ** 2 - v * v) / (v * v * (v * v - 1) * (4 * v * v - 1))

    n_pairs_2b = 0
    max_fp_err_2b = 0.0
    for j_t in range(1, 26):
        for k_t in range(-j_t, j_t + 1):
            m2_exact = M_L2_racah_frac(j_t, 2, k_t)
            m1_exact = M_L2_racah_frac(j_t, 1, k_t)
            m2_form = M_dj2_closed(j_t, k_t)
            m1_form = M_dj1_closed(j_t, k_t)
            assert m2_exact == m2_form
            assert m1_exact == m1_form
            # Also cross-check against direct floating-point Wigner 3j/6j routine
            max_fp_err_2b = max(
                max_fp_err_2b,
                abs(float(m2_form) - M_tensor_analytic(2, 2, 0, j_t, j_t + 2, j_t, j_t + 2, k_t)),
                abs(float(m1_form) - M_tensor_analytic(2, 2, 0, j_t, j_t + 1, j_t, j_t + 1, k_t)),
            )
            n_pairs_2b += 1
    assert max_fp_err_2b < 1e-12

    # Verify exact midpoint lower-bound theorem [P2(k/Jbar)]^2 - M > 0 in Fraction arithmetic
    for j_t in range(1, 51):
        u_t = Fraction(2 * j_t + 3, 2)
        v_t = Fraction(j_t + 1, 1)
        for k_t in range(0, j_t + 1):
            p2u = Fraction(3 * k_t * k_t, 2 * u_t * u_t) - Fraction(1, 2)
            assert p2u * p2u - M_dj2_closed(j_t, k_t) > 0
            if j_t >= 2:
                p2v = Fraction(3 * k_t * k_t, 2 * v_t * v_t) - Fraction(1, 2)
                assert p2v * p2v - M_dj1_closed(j_t, k_t) > 0

    # Verify every integer j in 1..100 admits an integer k with 1 - M_dj2 > 1 (M_dj2 < 0)
    # and verify exact algebraic global minimum M_min at 3 k_magic^2 = (j(j+1) + (j+dj)(j+dj+1))/2
    for j_t in range(1, 51):
        u_t = Fraction(2 * j_t + 3, 2)
        k2_mag2 = Fraction(j_t**2 + 3 * j_t + 3, 3)
        m2_min = ((3 * k2_mag2 - u_t * u_t - Fraction(3, 4)) ** 2 - 4 * u_t * u_t) / (
            4 * u_t * u_t * (u_t * u_t - Fraction(1, 4))
        )
        assert m2_min == Fraction(-1, (j_t + 1) * (j_t + 2))
        if j_t >= 2:
            v_t = Fraction(j_t + 1, 1)
            k2_mag1 = Fraction((j_t + 1) ** 2, 3)
            m1_min = (v_t * v_t - 7) * ((3 * k2_mag1 - v_t * v_t) ** 2 - v_t * v_t) / (
                v_t * v_t * (v_t * v_t - 1) * (4 * v_t * v_t - 1)
            )
            assert m1_min == Fraction(-((j_t + 1) ** 2 - 7), j_t * (j_t + 2) * (2 * j_t + 1) * (2 * j_t + 3))
    dj2_all_overshoot = all(any(M_dj2_closed(j_t, k_t) < 0 for k_t in range(0, j_t + 1)) for j_t in range(1, 101))
    assert dj2_all_overshoot
    dj1_overshoot_cnt = sum(1 for j_t in range(2, 101) if any(M_dj1_closed(j_t, k_t) < 0 for k_t in range(0, j_t + 1)))

    # Verify O(j^-1) and O(j^-2) expansion coefficients at fixed c = k/j (j = 2000)
    j_exp = 2000
    max_exp_err = 0.0
    for c_val in [0.0, 0.3, 1.0 / sqrt(3.0), 0.7, 1.0]:
        A_val = 3.0 * c_val * c_val - 1.0
        P2_val = 0.5 * A_val
        k_val = c_val * j_exp
        m2_v = (3 * k_val**2 - j_exp * (j_exp + 1)) * (3 * k_val**2 - (j_exp + 2) * (j_exp + 3)) / (
            (j_exp + 1) * (j_exp + 2) * ((2 * j_exp + 3) ** 2)
        )
        m1_v = ((j_exp + 1) ** 2 - 7) * (3 * k_val**2 - j_exp * (j_exp + 1)) * (3 * k_val**2 - (j_exp + 1) * (j_exp + 2)) / (
            j_exp * ((j_exp + 1) ** 2) * (j_exp + 2) * (2 * j_exp + 1) * (2 * j_exp + 3)
        )
        c1_dj2 = 9.0 * (c_val**2) * P2_val
        c2_dj2 = -(91.0 * A_val**2 + 120.0 * A_val + 20.0) / 16.0
        c1_dj1 = 6.0 * (c_val**2) * P2_val
        c2_dj1 = -(17.0 * A_val**2 + 56.0 * A_val + 12.0) / 16.0
        err2 = abs((P2_val**2 - m2_v) - (c1_dj2 / j_exp + c2_dj2 / (j_exp**2))) * (j_exp**3)
        err1 = abs((P2_val**2 - m1_v) - (c1_dj1 / j_exp + c2_dj1 / (j_exp**2))) * (j_exp**3)
        max_exp_err = max(max_exp_err, err2, err1)
    assert max_exp_err < 200.0

    # Verify k=j aligned spinning exact closed forms and positivity for all j=1..100
    for j_t in range(1, 101):
        d2_kj = 1 - M_dj2_closed(j_t, j_t)
        d2_form = Fraction(3 * (12 * j_t**3 + 20 * j_t**2 + 15 * j_t + 6), (j_t + 1) * (j_t + 2) * ((2 * j_t + 3) ** 2))
        d1_kj = 1 - M_dj1_closed(j_t, j_t)
        d1_form = Fraction(12 * j_t**3 + 42 * j_t**2 - 15 * j_t + 18, ((j_t + 1) ** 2) * (j_t + 2) * (2 * j_t + 3))
        assert d2_kj == d2_form and d2_kj > 0
        assert d1_kj == d1_form and d1_kj > 0

    # Sign-change crossover regions at j=100 in c = k/j
    j_reg = 100
    neg2 = [k_t for k_t in range(0, j_reg + 1) if (Fraction(3 * k_t**2, 2 * j_reg**2) - Fraction(1, 2)) ** 2 - M_dj2_closed(j_reg, k_t) < 0]
    neg1 = [k_t for k_t in range(0, j_reg + 1) if (Fraction(3 * k_t**2, 2 * j_reg**2) - Fraction(1, 2)) ** 2 - M_dj1_closed(j_reg, k_t) < 0]

    print(f"  [3e] Theorem 2B Exact Finite-j Symmetric-Top Quadrupole Formulas (L=2, BOTH dj=1 & dj=2):")
    print(f"       Exact Fraction verification ({n_pairs_2b} (j,k) pairs x 2 = {2*n_pairs_2b} cases, j=1..25): 0 mismatches; max float diff vs 3j/6j = {max_fp_err_2b:.2e} (PASS)")
    print(f"       Midpoint strict lower bound [P2(k/Jbar)]^2 - M > 0 verified in Fraction for all j=1..50 (dj=2) & j=2..50 (dj=1) (PASS)")
    print(f"       Finite-j overshoot 1 - M > 1 at shifted magic angle: holds for ALL 100/100 j in 1..100 (dj=2) and {dj1_overshoot_cnt}/99 j in 2..100 (dj=1)")
    print(f"       O(j^-1) & O(j^-2) expansion at fixed c=k/j (j={j_exp}, 5 angles): max j^3*|rem| = {max_exp_err:.2f} (O(1) PASS)")
    print(f"       Sign regions at j={j_reg} vs 1-[P2(k/j)]^2:")
    print(f"         dj=2: enhanced k in [0..{min(neg2)-1}], reduced k in [{min(neg2)}..{max(neg2)}] (c in [{min(neg2)/j_reg:.2f},{max(neg2)/j_reg:.2f}]), enhanced k in [{max(neg2)+1}..{j_reg}]")
    print(f"         dj=1: enhanced k in [0..{min(neg1)-1}], reduced k in [{min(neg1)}..{max(neg1)}] (c in [{min(neg1)/j_reg:.2f},{max(neg1)/j_reg:.2f}]), enhanced k in [{max(neg1)+1}..{j_reg}]")
    print(f"       Aligned spinning (k=j, where 1-P2(1)^2=0): strictly positive for all j=1..100 (PASS); at j=100: dj=2 -> {float(1-M_dj2_closed(100,100)):.6f} (~9/j), dj=1 -> {float(1-M_dj1_closed(100,100)):.6f} (~6/j)")


# ==============================================================================
# SECTION 4: Theorem 3 - Universal Shape Bounds (<1/2 & Quadrupole), Shape Table,
#            and Scale-Resolved GRW Benchmark Audit
# ==============================================================================
def verify_section_4():
    print("\n" + "=" * 78)
    print("SECTION 4: THEOREM 3 - UNIVERSAL SHAPE BOUNDS & GRW BENCHMARK AUDIT")
    print("=" * 78)

    # 4a. Verify real-space I_0 formula vs multipole sum for thin rod
    err_rs = abs(theta_rod(4.0, 0.0) - theta_axisym_multipole(4.0, rho_cyl_fn(0.0), 0.0))
    print(f"  [4a] Thin-rod real-space I_0 formula vs multipole sum at x=4: diff = {err_rs:.2e}  (PASS)")
    assert err_rs < 1e-12

    # 4b. Verify universal upper bounds theta_3D < 1/2 and theta_3D <= (I + Ic/2)^2 / (8 M^2 rC^4)
    #     and exact long-wavelength limit (I - Ic)^2 / (12 M^2 rC^4) * (1 - P2^2)
    x_small = 0.05
    th_rod_s = theta_rod(x_small, 0.0)
    th_rod_q = (x_small**4) / 576.0
    th_db_s = theta_ideal_dumbbell(x_small, 0.0)
    th_db_q = (x_small**4) / 64.0
    print(f"  [4b] Small-x quadrupole limit at x={x_small}:")
    print(f"       Thin rod:       exact={th_rod_s:.8e}, x^4/576={th_rod_q:.8e}, rel_diff={abs(th_rod_s-th_rod_q)/th_rod_q:.3e}")
    print(f"       Ideal dumbbell: exact={th_db_s:.8e},  x^4/64 ={th_db_q:.8e}, rel_diff={abs(th_db_s-th_db_q)/th_db_q:.3e}")
    assert abs(th_rod_s - th_rod_q) / th_rod_q < 1e-3 and abs(th_db_s - th_db_q) / th_db_q < 1e-3

    # Verify sharp bound < 1/2 and unconditional quadrupole bound across 10 3D shapes (k=0)
    shapes = [
        ("Thin rod (R/l=0)",              1.0 / 12.0,                0.0,               lambda x: theta_rod(x, 0.0)),
        ("TMV cylinder (R/l=1/30)",       1.0 / 12.0 + (1/30)**2/4,  (1/30)**2/2,       lambda x: theta_axisym_multipole(x, rho_cyl_fn(1.0 / 30.0), 0.0)),
        ("Si nanorod (R/l=0.05)",         1.0 / 12.0 + 0.05**2/4,    0.05**2/2,         lambda x: theta_axisym_multipole(x, rho_cyl_fn(0.05), 0.0)),
        ("Thick cylinder (R/l=0.25)",     1.0 / 12.0 + 0.25**2/4,    0.25**2/2,         lambda x: theta_axisym_multipole(x, rho_cyl_fn(0.25), 0.0)),
        ("Isotropic cyl (R/l=1/sqrt(3))", 1.0 / 6.0,                 1.0 / 6.0,         lambda x: theta_axisym_multipole(x, rho_cyl_fn(1.0 / sqrt(3.0)), 0.0)),
        ("Prolate spheroid (R/l=0.05)",   (0.25 + 0.05**2) / 5.0,    2 * 0.05**2 / 5.0, lambda x: theta_axisym_multipole(x, rho_spheroid_fn(0.05), 0.0)),
        ("Thin disk (h/D=0)",             1.0 / 16.0,                1.0 / 8.0,         lambda x: theta_axisym_multipole(x, rho_disk_fn(), 0.0)),
        ("Thin ring (h/D=0)",             1.0 / 8.0,                 1.0 / 4.0,         lambda x: theta_axisym_multipole(x, rho_ring_fn(), 0.0)),
        ("Touching dimer (R/l=0.25)",     7.0 / 80.0,                1.0 / 40.0,        lambda x: theta_axisym_multipole(x, rho_dumbbell_spheres_fn(0.25), 0.0)),
        ("Nanodumbbell (R/l=0.10)",       0.164,                     0.004,             lambda x: theta_axisym_multipole(x, rho_dumbbell_spheres_fn(0.10), 0.0)),
        ("Nanodumbbell (R/l=0.05)",       0.2035,                    0.001,             lambda x: theta_axisym_multipole(x, rho_dumbbell_spheres_fn(0.05), 0.0)),
        ("Ideal dumbbell (R/l->0)",       0.25,                      0.0,               lambda x: theta_ideal_dumbbell(x, 0.0)),
    ]
    print("\n  [4c] 3D Axisymmetric Shape Optimization Table (k=0, FOM = [I/(Ml^2)] * theta_m):")
    fom_rod = None
    for name, kI, kIc, fn in shapes:
        if "Ideal" in name:
            th_pk, x_pk = 0.5, float("inf")
        else:
            xs = np.linspace(0.5, 16.0, 50)
            ths = [fn(x) for x in xs]
            im = int(np.argmax(ths))
            res = minimize_scalar(lambda x: -fn(x), bounds=(max(0.2, xs[im] - 1.2), xs[im] + 1.2), method="bounded")
            th_pk, x_pk = -res.fun, res.x
            # Check universal bounds at x=0.5, 2.0, x_pk
            for xtest in [0.5, 2.0, x_pk]:
                tv = fn(xtest)
                assert tv < 0.5
                # rC = l / (sqrt(2) x) => (I + Ic/2)^2 / (8 M^2 rC^4) = (kI + kIc/2)^2 * x^4 / 2
                qbound = 0.5 * ((kI + 0.5 * kIc) ** 2) * (xtest**4)
                assert tv <= qbound + 1e-12
        fom = kI * th_pk
        if fom_rod is None:
            fom_rod = fom
        dmu = log10(fom / fom_rod)
        x_str = "  inf" if math.isinf(x_pk) else f"{x_pk:5.2f}"
        print(f"       {name:30s} | I/Ml^2={kI:.4f} | th_m={th_pk:.5f} (x={x_str}) | FOM/rod={fom/fom_rod:5.2f}x | dmu={dmu:+5.2f}")

    # 4d. Scale-resolved GRW Benchmark Audit (headline mu_peak vs mu(rC = 100 nm))
    print("\n  [4d] Scale-Resolved Benchmark Table (Headline mu_peak vs GRW-scale mu(rC=100 nm)):")
    benchmarks = [
        ("Stickler 2018 CNT (n=1, k=0)",       1.9e5 * AMU, 50e-9,  0.75e-9 / 50e-9, "cyl", 1,  0.8, 0.0),
        ("Stickler 2018 CNT (n=10, k=0)",      1.9e5 * AMU, 50e-9,  0.75e-9 / 50e-9, "cyl", 10, 0.8, 0.0),
        ("Stickler 2018 Si rod (n=1, k=0)",    1.4e6 * AMU, 50e-9,  2.5e-9 / 50e-9,  "cyl", 1,  0.8, 0.0),
        ("Stickler 2018 Si rod (n=10, k=0)",   1.4e6 * AMU, 50e-9,  2.5e-9 / 50e-9,  "cyl", 10, 0.8, 0.0),
        ("Stickler 2018 Si rod (n=10, magic)", 1.4e6 * AMU, 50e-9,  2.5e-9 / 50e-9,  "cyl", 10, 0.8, 1.0 / sqrt(3.0)),
        ("2509.13398 SiO2 dimer (n=1, k=0)",   1.0e7 * AMU, 40e-9,  0.25,            "db",  1,  0.8, 0.0),
        ("Stickler 2018 TMV (n=1, k=0)",       4.0e7 * AMU, 300e-9, 10e-9 / 300e-9,  "cyl", 1,  0.8, 0.0),
        ("Stickler 2018 TMV (n=1, magic)",     4.0e7 * AMU, 300e-9, 10e-9 / 300e-9,  "cyl", 1,  0.8, 1.0 / sqrt(3.0)),
        ("Nanodumbbell 300nm (R/l=0.05, k=0)", 4.0e7 * AMU, 300e-9, 0.05,            "db",  1,  0.8, 0.0),
        ("Nanodumbbell 300nm (R/l=0.05, mag)", 4.0e7 * AMU, 300e-9, 0.05,            "db",  1,  0.8, 1.0 / sqrt(3.0)),
    ]
    for name, M, l, Rol, kind, n_rev, f_vis, c_val in benchmarks:
        R = Rol * l
        if kind == "cyl":
            I = M * (l**2 / 12.0 + R**2 / 4.0)
            fn = lambda x: theta_axisym_multipole(x, rho_cyl_fn(Rol), c_val)
        else:
            I = M * (0.4 * R**2 + (0.5 * l - R) ** 2)
            fn = lambda x: theta_axisym_multipole(x, rho_dumbbell_spheres_fn(Rol), c_val)
        T_rev = 2.0 * pi * I / HBAR
        xs = np.linspace(0.5, 15.0, 45)
        ths = [fn(x) for x in xs]
        im = int(np.argmax(ths))
        res = minimize_scalar(lambda x: -fn(x), bounds=(max(0.2, xs[im] - 1.2), xs[im] + 1.2), method="bounded")
        x_pk, th_pk = res.x, -res.fun
        rC_pk = l / (sqrt(2.0) * x_pk)
        th_grw = fn(l / (sqrt(2.0) * RC_GRW))
        pref = (n_rev * T_rev / abs(log(f_vis))) * (M / ME) ** 2
        mu_pk, mu_grw = log10(pref * th_pk), log10(pref * th_grw)
        print(f"       {name:35s} | T_rev={T_rev:6.3f} s | rC_pk={rC_pk*1e9:4.1f} nm | mu_pk={mu_pk:5.2f} | mu(100nm)={mu_grw:5.2f} ({mu_grw-mu_pk:+5.2f})")


# ==============================================================================
# SECTION 5: Theorem 4 - Exact Environmental Decoherence Ceilings
#            (4A: Orientational Thermal, 4B: CoM Thermal, 4C: Residual Gas)
# ==============================================================================
def verify_section_5():
    print("\n" + "=" * 78)
    print("SECTION 5: THEOREM 4 - EXACT THERMAL & RESIDUAL-GAS DECOHERENCE CEILINGS")
    print("=" * 78)

    # 5a. Dimensionless thermal-ceiling constants S_th (Theorem 4A)
    S_uni = 1.0 / (2.0 * sqrt(2.0 * pi))
    res_db0 = minimize_scalar(lambda x: -theta_ideal_dumbbell(x, 0.0) / x, bounds=(0.5, 10.0), method="bounded")
    res_dbm = minimize_scalar(lambda x: -theta_ideal_dumbbell(x, 1.0 / sqrt(3.0)) / x, bounds=(0.5, 10.0), method="bounded")
    res_r0 = minimize_scalar(lambda x: -theta_rod(x, 0.0) / x, bounds=(0.5, 10.0), method="bounded")
    res_rm = minimize_scalar(lambda x: -theta_rod(x, 1.0 / sqrt(3.0)) / x, bounds=(0.5, 10.0), method="bounded")
    S_db0 = (-res_db0.fun) / sqrt(4.0 * pi * 0.25)
    S_dbm = (-res_dbm.fun) / sqrt(4.0 * pi * 0.25)
    S_rod0 = (-res_r0.fun) / sqrt(4.0 * pi / 12.0)
    S_rodm = (-res_rm.fun) / sqrt(4.0 * pi / 12.0)
    assert S_rod0 < S_rodm < S_db0 < S_dbm < S_uni

    print("  [5a] Theorem 4A Orientational Thermal-Ceiling Constants S_th:")
    print(f"       Universal analytic bound (all 3D inv-sym shapes): S_uni  = {S_uni:.6f}")
    print(f"       Ideal dumbbell (magic angle, x_opt={res_dbm.x:.3f}):        S_dbm  = {S_dbm:.6f} ({S_dbm/S_uni:.4f} * S_uni)")
    print(f"       Ideal dumbbell (k=0,         x_opt={res_db0.x:.3f}):        S_db0  = {S_db0:.6f} ({S_db0/S_uni:.4f} * S_uni)")
    print(f"       Thin rod       (magic angle, x_opt={res_rm.x:.3f}):        S_rodm = {S_rodm:.6f} ({S_rodm/S_uni:.4f} * S_uni)")
    print(f"       Thin rod       (k=0,         x_opt={res_r0.x:.3f}):        S_rod0 = {S_rod0:.6f} ({S_rod0/S_uni:.4f} * S_uni)")

    # Exact published anchor from Schaefer-Stickler-Hornberger (2024, arXiv:2407.01215) Fig. 1(b) caption:
    # SiO2 sphere, M = 10^9 amu, D = 113 nm, T = 1000 K => Gamma_Ph = 889 MHz
    M_ref = 1e9 * AMU
    R_ref = 56.5e-9
    rho_sio2 = M_ref / ((4.0 / 3.0) * pi * R_ref**3)
    gamma_amu_1000 = 889e6 / 1e9  # 0.889 Hz/amu
    gamma_M_1000 = gamma_amu_1000 / AMU
    hrot_R2_kB_1000 = (5.0 * HBAR**2 / (6.0 * KB)) * gamma_M_1000 * 1e18
    print(f"\n       2407.01215 Fig 1b exact anchor (SiO2, 1000 K): rho={rho_sio2:.1f} kg/m^3, gamma_Ph/M={gamma_amu_1000:.4f} Hz/amu, h_rot*R^2/kB={hrot_R2_kB_1000:.4f} K nm^2/s")

    eta_iso = 2.0 / 3.0
    print("       Required max gamma_Ph/M [Hz/amu] to reach GRW mu(100nm)=22.52 (C_cal=B_env=n=1, eta_th=2/3):")
    for label, S in [("Universal bound", S_uni), ("Ideal dumbbell (magic)", S_dbm), ("Ideal dumbbell (k=0)", S_db0), ("Thin rod (k=0)", S_rod0)]:
        rhs = (TAU_GRW * (ME**2) * RC_GRW / S) ** 2
        g_req_amu = ((HBAR / ((eta_iso**3) * rhs)) ** (1.0 / 3.0)) * AMU
        print(f"         {label:24s}: gamma_Ph/M <= {g_req_amu:.3e} Hz/amu  ({gamma_amu_1000/g_req_amu:.2e}x below SiO2 @ 1000 K)")

    # 5b. Theorem 4B: Exact CoM Sphere Thermal-Emission Ceiling & Full 2D (R, Delta X) Verification
    def I2_closed(a):
        return (3.0 / (4.0 * a**4)) * (1.0 - 1.0 / (a * a) + exp(-2.0 * a * a) * (1.0 + 1.0 / (a * a)))

    # Cross-check closed-form I2_closed against numerical integral at a=1.0 and a=2.0
    for a_chk in [1.0, 2.0]:
        num_i2, _ = quad(
            lambda z: (1.0 / 6.0) * sqrt(2.0 / pi) * (z**4) * exp(-0.5 * z * z)
            * ((1.0 if a_chk * z < 1e-7 else 3.0 * spherical_jn(1, a_chk * z) / (a_chk * z)) ** 2),
            0.0, 12.0, limit=200, epsabs=1e-12, epsrel=1e-10,
        )
        assert abs(num_i2 - I2_closed(a_chk)) < 1e-10

    res_com = minimize_scalar(lambda a: -(a**3) * I2_closed(a), bounds=(0.5, 5.0), method="bounded")
    aR_opt, peak_a3I2 = res_com.x, -res_com.fun
    K_CoM = (4.0 * pi * sqrt(2.0) / 3.0) * peak_a3I2
    print(f"\n  [5b] Theorem 4B CoM Sphere Thermal-Emission Ceiling:")
    print(f"       Closed-form I2(aR) verified to <1e-10; max[aR^3 I2] = {peak_a3I2:.6f} at aR_opt = {aR_opt:.4f} (R_opt = {sqrt(2)*aR_opt:.4f} rC)")
    print(f"       K_CoM = {K_CoM:.6f};  tau_CoM(rC) <= C_cal * K_CoM * hbar^2 * rho * rC / (me^2 * h_cm(T_int))")

    # Verify full 2D (R, Delta X) ratio against bound with exact Green-tensor sinc kernel (lambda_th = 10 um, rC = 100 nm)
    k_ph = 2.0 * pi / 10e-6
    z, wz = np.polynomial.legendre.leggauss(64)
    z = 5.0 * (z + 1.0)
    wz = 5.0 * wz * sqrt(2.0 / pi) * (z**2) * np.exp(-0.5 * z * z)
    max_2d_ratio = 0.0
    for aR in [0.2, 1.0, aR_opt, 3.0, 8.0]:
        R = sqrt(2.0) * RC_GRW * aR
        yR = aR * z
        fR2 = (3.0 * spherical_jn(1, yR) / yR) ** 2
        for d_rC in [1e-3, 0.1, 1.0, 10.0, 100.0, 500.0]:
            DX = d_rC * RC_GRW
            yX = (DX / (sqrt(2.0) * RC_GRW)) * z
            kX = np.where(yX < 1e-6, (yX**2) / 6.0, 1.0 - np.sin(yX) / np.where(yX < 1e-6, 1.0, yX))
            I_sph = float(np.sum(wz * fR2 * kX))
            kd = k_ph * DX
            f_th = (kd**2) / 6.0 if kd < 1e-5 else 1.0 - sin(kd) / kd
            ratio = (((4.0 * pi / 3.0) * R**3 * I_sph) / (f_th / (k_ph**2))) / (6.0 * K_CoM * RC_GRW)
            max_2d_ratio = max(max_2d_ratio, ratio)
    print(f"       Full 2D (R, Delta X) exact Green-tensor ratio check (lam=10 um, rC=100 nm): max ratio = {max_2d_ratio:.7f} <= 1 (PASS)")
    assert max_2d_ratio <= 1.0 + 1e-5

    # Published SiO2 temperature table from 2407.01215 Fig. 1(b) (exact 1000 K) & Fig. 2(a) (50-1000 K)
    # Columns: (T [K], h_rot*R^2/kB [K nm^2/s], h_cm/kB [K/s], note)
    sio2_fig2a = [
        (50,   3.856e-7, 1.837e-15, "Fig 2a"),
        (77,   6.554e-6, 8.995e-14, "Fig 2a"),
        (100,  4.024e-5, 6.831e-13, "Fig 2a"),
        (150,  4.125e-4, 1.017e-11, "Fig 2a"),
        (200,  1.695e-3, 6.496e-11, "Fig 2a"),
        (300,  1.026e-2, 6.660e-10, "Fig 2a"),
        (500,  6.522e-2, 5.489e-09, "Fig 2a"),
        (1000, hrot_R2_kB_1000, 3.382e-08, "Fig 1b exact (rot) + Fig 2a (cm)"),
    ]
    print("\n       SiO2 Thermal Ceilings at rC=100 nm (C_cal=B_env=n=1, eta_th=2/3) from 2407.01215:")
    print("       T[K]  | gamma/M [Hz/amu] | lam_eff[um] | rot_uni | rot_db(mag) | CoM_max | CoM-rot [dex]")
    for T, hrotR2, hcm, _ in sio2_fig2a:
        gamma_M = hrotR2 * 1e-18 * (6.0 * KB) / (5.0 * HBAR**2)
        lam_eff = 2.0 * pi / sqrt(5.0 * (hcm / (hrotR2 * 1e-18)))
        mu_rot_uni = log10(S_uni / (ME**2 * RC_GRW) * sqrt(HBAR / ((eta_iso**3) * (gamma_M**3))))
        mu_rot_dbm = log10(S_dbm / (ME**2 * RC_GRW) * sqrt(HBAR / ((eta_iso**3) * (gamma_M**3))))
        mu_com = log10(K_CoM * (HBAR**2 * rho_sio2 * RC_GRW) / (ME**2 * (hcm * KB)))
        print(f"       {T:4d}  | {gamma_M*AMU:16.3e} | {lam_eff*1e6:11.1f} | {mu_rot_uni:7.2f} | {mu_rot_dbm:11.2f} | {mu_com:7.2f} | {mu_com - mu_rot_uni:+13.2f}")
        assert mu_com - mu_rot_uni > 7.5

    # 5c. Theorem 4C: Residual-Gas Collision Ceilings (Stickler 2018 Eq. 6)
    print("\n  [5c] Theorem 4C Residual-Gas Collision Ceilings (rC=100 nm, C_cal=B_env=n=1):")
    # Verify Stickler 2018 Sec. 3.1 CNT gas rate benchmark: N2 300 K, p=5e-9 mbar, d_eff=2d=3 nm, l=50 nm => 1/Gamma ~ 145 ms
    alpha_N2 = pi / sqrt(2.0 * pi * (28.0 * AMU) * KB * 300.0)
    G_cnt = alpha_N2 * (5e-9 * 100.0) * 3e-9 * 50e-9 * (1.0 + 3e-9 / 100e-9)
    print(f"       Stickler 2018 CNT gas check (N2, 300 K, 5e-9 mbar, d_eff=2d): 1/Gamma = {1000.0/G_cnt:.1f} ms (published: ~145 ms)")
    assert abs(1000.0 / G_cnt - 143.3) < 1.0

    # Slender cylinder ceiling: max_x [theta_rod(x; c) / x^3]
    res_gc0 = minimize_scalar(lambda x: -theta_rod(x, 0.0) / (x**3), bounds=(0.5, 8.0), method="bounded")
    res_gcm = minimize_scalar(lambda x: -theta_rod(x, 1.0 / sqrt(3.0)) / (x**3), bounds=(0.5, 8.0), method="bounded")
    # Slender nanodumbbell ceiling: max_x [theta_ideal_dumbbell(x; c) / x^(8/5)]
    res_gd0 = minimize_scalar(lambda x: -theta_ideal_dumbbell(x, 0.0) / (x**1.6), bounds=(0.5, 10.0), method="bounded")
    res_gdm = minimize_scalar(lambda x: -theta_ideal_dumbbell(x, 1.0 / sqrt(3.0)) / (x**1.6), bounds=(0.5, 10.0), method="bounded")

    rho_Si = 2329.0
    print(f"       Cylinder max[theta/x^3]:  k=0 -> {-res_gc0.fun:.6f} (l_opt={sqrt(2)*res_gc0.x*100:.1f} nm); magic -> {-res_gcm.fun:.6f} (l_opt={sqrt(2)*res_gcm.x*100:.1f} nm)")
    print(f"       Dumbbell max[theta/x^1.6]: k=0 -> {-res_gd0.fun:.6f} (l_opt={sqrt(2)*res_gd0.x*100:.1f} nm); magic -> {-res_gdm.fun:.6f} (l_opt={sqrt(2)*res_gdm.x*100:.1f} nm)")

    for gas_name, mg_amu, Tg in [("N2 300 K", 28.0, 300.0), ("He 4 K  ", 4.0, 4.0)]:
        alpha_g = pi / sqrt(2.0 * pi * (mg_amu * AMU) * KB * Tg)
        for c_eff in [1.0, 2.0]:
            pref_cyl = (3.0 / (4.0 * sqrt(2.0))) * HBAR * rho_Si * (-res_gc0.fun) / ((ME**2) * (RC_GRW**3))
            p_cyl_mbar = (sqrt(pref_cyl / TAU_GRW) / (alpha_g * c_eff)) / 100.0
            n_cyl_cm3 = (p_cyl_mbar * 100.0) / (KB * Tg) * 1e-6
            mu_cyl_1e12 = log10(pref_cyl / ((alpha_g * c_eff * 1e-10) ** 2))
            print(f"       Si cylinder (k=0, {gas_name}, c_eff={c_eff:.0f}): p_max(GRW)={p_cyl_mbar:.2e} mbar (n_g={n_cyl_cm3:.2e} cm^-3) | mu_max(1e-12 mbar)={mu_cyl_1e12:.2f}")

    K_db_gas = (8.0 / 9.0) * (pi**2) * ((3.0 / (32.0 * pi**2)) ** 0.8) / (2.0**0.8)
    pref_db = K_db_gas * (HBAR**0.8) * (rho_Si**1.2) * (-res_gd0.fun) / ((ME**2) * (RC_GRW**1.6))
    p_db_mbar = ((pref_db / TAU_GRW) ** (5.0 / 9.0) / alpha_N2) / 100.0
    n_db_cm3 = (p_db_mbar * 100.0) / (KB * 300.0) * 1e-6
    mu_db_1e12 = log10(pref_db / ((alpha_N2 * 1e-10) ** 1.8))
    print(f"       Si dumbbell (k=0, N2 300 K, c_eff=1): p_max(GRW)={p_db_mbar:.2e} mbar (n_g={n_db_cm3:.2e} cm^-3) | mu_max(1e-12 mbar)={mu_db_1e12:.2f}")

    # 5d. Theorem 4D(i): Small-Particle Validity Domain & Large-Particle Surface-Emission Limit (2407.01215 Sec. II.C & App. D)
    print("\n  [5d] Theorem 4D(i) Small-Particle Validity Domain & Large-Particle Surface-Emission CoM Limit (2407.01215):")
    R_opt_com = sqrt(2.0) * aR_opt * RC_GRW
    l_opt_dbm = sqrt(2.0) * res_dbm.x * RC_GRW
    l_opt_rod0 = sqrt(2.0) * res_r0.x * RC_GRW
    zeta5 = sum(1.0 / (k_z**5) for k_z in range(1, 300))
    print(f"       GRW-scale optima: R_opt(CoM)={R_opt_com*1e9:.1f} nm, l_opt(db,mag)={l_opt_dbm*1e9:.1f} nm, l_opt(rod,k=0)={l_opt_rod0*1e9:.1f} nm")
    print("       T[K]  | lam_eff[um] | k*R_opt(CoM) | k*(l_opt/2)[db] | k*(l_opt/2)[rod] | mu_CoM^surf(BB eps=1)")
    for T, hrotR2, hcm, _ in [sio2_fig2a[0], sio2_fig2a[3], sio2_fig2a[5], sio2_fig2a[7]]:
        lam_eff = 2.0 * pi / sqrt(5.0 * (hcm / (hrotR2 * 1e-18)))
        k_eff = 2.0 * pi / lam_eff
        tau_surf_bb = (2.0 * pi**3 / (3.0 * zeta5)) * (rho_sio2**2 * C0**4 * RC_GRW**2 / (ME**2)) * ((HBAR / (KB * T)) ** 5)
        mu_surf = log10(tau_surf_bb)
        assert k_eff * R_opt_com < 0.25 and k_eff * (0.5 * l_opt_rod0) < 0.25
        print(f"       {T:4d}  | {lam_eff*1e6:11.1f} | {k_eff*R_opt_com:12.4f} | {k_eff*0.5*l_opt_dbm:15.4f} | {k_eff*0.5*l_opt_rod0:16.4f} | {mu_surf:21.2f}")

    # 5e. Theorem 4D(ii): Fractional-Revival (m-fold) Thermal & Gas Ceilings + Contrast Penalties (2110.01301)
    print("\n  [5e] Theorem 4D(ii) m-Fold Fractional-Revival Ceilings (t = T_rev/m; 2110.01301):")
    gamma_M_50 = sio2_fig2a[0][1] * 1e-18 * (6.0 * KB) / (5.0 * HBAR**2)
    mu_50_uni_m1 = log10(S_uni / (ME**2 * RC_GRW) * sqrt(HBAR / ((eta_iso**3) * (gamma_M_50**3))))
    mu_50_dbm_m1 = log10(S_dbm / (ME**2 * RC_GRW) * sqrt(HBAR / ((eta_iso**3) * (gamma_M_50**3))))
    dmu_abs_eq = -1.5 * log10(2.0)  # Exact Kirchhoff T_int = T_env shift
    pref_cyl0_Si = (3.0 / (4.0 * sqrt(2.0))) * HBAR * rho_Si * (-res_gc0.fun) / ((ME**2) * (RC_GRW**3))
    pref_cylm_Si = (3.0 / (4.0 * sqrt(2.0))) * HBAR * rho_Si * (-res_gcm.fun) / ((ME**2) * (RC_GRW**3))
    pref_dbm_Si = K_db_gas * (HBAR**0.8) * (rho_Si**1.2) * (-res_gdm.fun) / ((ME**2) * (RC_GRW**1.6))

    print("       Thermal SiO2 (50 K) & Gas Si (N2 300 K, c_eff=1) GRW Ceilings for m in {1, 2, 4, 8}:")
    print("       m | dmu_th | SiO2 50K(Tenv=0) | SiO2 50K(Teq) | Si cyl(k=0) p_max | Si cyl(mag) p_max | Si db(k=0) p_max | Si db(mag) p_max")
    for m_f in [1, 2, 4, 8]:
        dmu_m = 0.5 * log10(m_f)
        mu_50_0 = mu_50_uni_m1 + dmu_m
        mu_50_eq = mu_50_0 + dmu_abs_eq
        p_c0 = (sqrt(m_f * pref_cyl0_Si / TAU_GRW) / alpha_N2) / 100.0
        p_cm = (sqrt(m_f * pref_cylm_Si / TAU_GRW) / alpha_N2) / 100.0
        p_d0 = (((m_f**0.8) * pref_db / TAU_GRW) ** (5.0 / 9.0) / alpha_N2) / 100.0
        p_dm = (((m_f**0.8) * pref_dbm_Si / TAU_GRW) ** (5.0 / 9.0) / alpha_N2) / 100.0
        print(f"       {m_f} | +{dmu_m:.3f} | {mu_50_0:16.2f} | {mu_50_eq:13.2f} | {p_c0:12.2e} mbar | {p_cm:12.2e} mbar | {p_d0:11.2e} mbar | {p_dm:11.2e} mbar")
    assert abs((mu_50_uni_m1 + 0.5 * log10(8.0)) - 18.97) < 0.01
    assert abs((MU_GRW - (mu_50_uni_m1 + 0.5 * log10(8.0))) - 3.55) < 0.01
    assert abs(0.5 * log10(8.0) + dmu_abs_eq) < 1e-15

    alpha_He4 = pi / sqrt(2.0 * pi * (4.0 * AMU) * KB * 4.0)
    p_c0_he1 = (sqrt(pref_cyl0_Si / TAU_GRW) / alpha_He4) / 100.0
    p_c0_he8 = (sqrt(8.0 * pref_cyl0_Si / TAU_GRW) / alpha_He4) / 100.0
    p_d0_he1 = ((pref_db / TAU_GRW) ** (5.0 / 9.0) / alpha_He4) / 100.0
    p_d0_he8 = (((8.0**0.8) * pref_db / TAU_GRW) ** (5.0 / 9.0) / alpha_He4) / 100.0
    print(f"       Cryogenic He 4 K (k=0, c_eff=1): Si cyl p_max = {p_c0_he1:.2e} (m=1) -> {p_c0_he8:.2e} mbar (m=8); Si db p_max = {p_d0_he1:.2e} (m=1) -> {p_d0_he8:.2e} mbar (m=8)")

    # Exact fractional-revival multipole contrasts at t = T_rev/m (2110.01301 Eqs. 5-6)
    frac_lats = {1: [0.0], 2: [0.5 * pi], 4: [0.25 * pi, 0.75 * pi], 8: [pi / 8, 3 * pi / 8, 5 * pi / 8, 7 * pi / 8]}
    print("       Fractional-revival direct observable contrast vs k=0 classical baseline [P_L(0)]^2:")
    for m_f, betas in frac_lats.items():
        dP2 = float(np.mean([eval_legendre(2, math.cos(b)) for b in betas])) - (eval_legendre(2, 0.0) ** 2)
        dP4 = float(np.mean([eval_legendre(4, math.cos(b)) for b in betas])) - (eval_legendre(4, 0.0) ** 2)
        dP8 = float(np.mean([eval_legendre(8, math.cos(b)) for b in betas])) - (eval_legendre(8, 0.0) ** 2)
        if m_f in (4, 8):
            assert abs(dP2) < 1e-14
        if m_f == 8:
            assert abs(dP4) < 1e-14
        dP2 = 0.0 if abs(dP2) < 1e-14 else dP2
        dP4 = 0.0 if abs(dP4) < 1e-14 else dP4
        dP8 = 0.0 if abs(dP8) < 1e-14 else dP8
        print(f"         m={m_f} (t=T_rev/{m_f}): Delta<P_2>={dP2:+.4f}, Delta<P_4>={dP4:+.4f}, Delta<P_8>={dP8:+.4f}")

    # 5f. Theorem 4D(iii): Ambient Blackbody Absorption (Kirchhoff) & Elastic Rayleigh Scattering Bounds
    print("\n  [5f] Theorem 4D(iii) Ambient Blackbody Absorption & Elastic Rayleigh Scattering (T_env):")
    print(f"       Kirchhoff equilibrium (T_int = T_env): Gamma_em+abs >= 2*Gamma_em -> Delta mu_rot = {dmu_abs_eq:+.4f} dex (exact -3/2 log10 2)")
    print(f"       (Exact cancellation with m=8 fractional gain +0.4515 dex; CoM shifts by {-log10(2):+.4f} dex -> CoM advantage widens by {+0.5*log10(2):+.4f} dex to +7.93..+9.62 dex)")

    # Direct 4D angular quadrature check of orientational Rayleigh scattering prefactor 1/(18 pi^3) * sin^2(theta)
    theta_chk = 0.7
    m1_v = np.array([0.0, 0.0, 1.0])
    m2_v = np.array([sin(theta_chk), 0.0, math.cos(theta_chk)])
    Q_mat = np.outer(m1_v, m1_v) - np.outer(m2_v, m2_v)
    mu_q, wmu_q = np.polynomial.legendre.leggauss(12)
    phi_q = np.linspace(0.0, 2.0 * pi, 16, endpoint=False)
    wphi_q = 2.0 * pi / 16.0
    P_in = np.zeros((3, 3))
    for mi, wm in zip(mu_q, wmu_q):
        st = sqrt(max(0.0, 1.0 - mi * mi))
        for p_ang in phi_q:
            n_v = np.array([st * math.cos(p_ang), st * sin(p_ang), mi])
            e1_v = np.array([-sin(p_ang), math.cos(p_ang), 0.0])
            e2_v = np.cross(n_v, e1_v)
            P_in += (wm * wphi_q) * (np.outer(e1_v, e1_v) + np.outer(e2_v, e2_v))
    pref_ray_num = (1.0 / (8.0 * pi**3)) * 0.5 * (1.0 / (16.0 * pi**2)) * float(np.trace(P_in @ Q_mat @ P_in @ Q_mat.T))
    pref_ray_ana = (1.0 / (18.0 * pi**3)) * (sin(theta_chk) ** 2)
    err_ray_ang = abs(pref_ray_num - pref_ray_ana)
    assert err_ray_ang < 1e-15

    # Exact bosonic Bose-Einstein integral int_0^inf x^6 n(1+n) dx = 16 pi^6 / 21 vs 720 zeta(7)
    bose_num, _ = quad(lambda x: (x**6) * exp(x) / ((exp(x) - 1.0) ** 2), 0.0, 50.0, epsrel=1e-12)
    bose_ana = 16.0 * (pi**6) / 21.0
    zeta7 = sum(1.0 / (k_z**7) for k_z in range(1, 200))
    assert abs(bose_num - bose_ana) < 1e-9
    print(f"       Elastic Rayleigh angular prefactor 1/(18 pi^3) sin^2(theta): quadrature diff = {err_ray_ang:.2e} (PASS)")
    print(f"       Thermal Bose integral int x^6 n(1+n) dx = 16 pi^6/21 = {bose_ana:.4f} (vs 720 zeta(7) = {720*zeta7:.4f}, +{(bose_ana/(720*zeta7)-1)*100:.2f}%)")

    # Evaluate elastic Rayleigh scattering rates & mass-independent ceilings at T_env = 4, 50, 300 K
    M_bench_300 = 4.0e7 * AMU
    th_rod_k0_pk = 0.119966
    print("       Mass-independent elastic Rayleigh ceiling mu_rot^scat & 300nm-40MDa rate Gamma_rev(k=0) at T_env=4,50,300 K:")
    for mat_lbl, eps_r, rho_m in [
        ("Si needle (eps=11.7)  ", 11.7, rho_Si),
        ("SiO2 needle (eps=3.8) ", 3.8, rho_sio2),
        ("SiO2 needle (eps=2.1) ", 2.1, rho_sio2),
    ]:
        chi_a = ((eps_r - 1.0) ** 2) / (eps_r + 1.0)
        V_b = M_bench_300 / rho_m
        parts = []
        for T_e in [4.0, 50.0, 300.0]:
            G_aniso = (8.0 * pi**3 / 189.0) * ((V_b * chi_a) ** 2 / (C0**6)) * ((KB * T_e / HBAR) ** 7)
            G_rev0 = 0.5 * G_aniso
            pref_sc = (567.0 / (16.0 * pi**3)) * (rho_m**2 * C0**6 / (ME**2 * chi_a**2)) * ((HBAR / (KB * T_e)) ** 7)
            mu_rod_sc = log10(pref_sc * (th_rod_k0_pk / 0.75))
            mu_uni_sc = log10(pref_sc * (2.0 / 3.0))
            parts.append(f"{int(T_e)}K: G={G_rev0:.2e}Hz, mu_rod<={mu_rod_sc:.2f} (uni<={mu_uni_sc:.2f})")
        print(f"         {mat_lbl}: " + " | ".join(parts))

    # Max ambient temperature T_env for lossless Si needle to clear GRW mu=22.52
    chi_Si = ((11.7 - 1.0) ** 2) / (11.7 + 1.0)
    pref1_Si = (567.0 / (16.0 * pi**3)) * (rho_Si**2 * C0**6 / (ME**2 * chi_Si**2)) * ((HBAR / KB) ** 7)
    Tmax_Si_rod = (pref1_Si * (th_rod_k0_pk / 0.75) / TAU_GRW) ** (1.0 / 7.0)
    Tmax_Si_uni = (pref1_Si * (2.0 / 3.0) / TAU_GRW) ** (1.0 / 7.0)
    assert abs(Tmax_Si_rod - 125.4) < 0.2 and abs(Tmax_Si_uni - 153.8) < 0.2
    # Two-sphere Si nanodumbbell (R/l=0.05) dipole-dipole anisotropy
    beta_Si = (11.7 - 1.0) / (11.7 + 2.0)
    Rd_005 = 0.05 / 0.90
    x_dd = beta_Si * (Rd_005**3)
    chi_Si_db005 = 9.0 * (beta_Si**2) * (Rd_005**3) / ((1.0 - 2.0 * x_dd) * (1.0 + x_dd))
    mu_Si_db005_300 = log10((567.0 / (16.0 * pi**3)) * (rho_Si**2 * C0**6 / (ME**2 * chi_Si_db005**2)) * ((HBAR / (KB * 300.0)) ** 7) * (2.0 / 3.0))
    print(f"       Lossless Si needle GRW ambient-T limit: T_env <= {Tmax_Si_rod:.1f} K (rod peak), <= {Tmax_Si_uni:.1f} K (universal)")
    print(f"       Si nanodumbbell (R/l=0.05): chi_aniso={chi_Si_db005:.3e} -> mu_scat_uni(300 K) <= {mu_Si_db005_300:.2f} (at ~10^4x weaker optical alignment V0)")


def main():
    t0 = time.time()
    verify_section_1()
    verify_section_2()
    verify_section_3()
    verify_section_4()
    verify_section_5()
    dt = time.time() - t0
    print("\n" + "=" * 78)
    print(f"ALL VERIFICATION CHECKS PASSED (exit 0) in {dt:.2f} s")
    print("=" * 78)


if __name__ == "__main__":
    main()
