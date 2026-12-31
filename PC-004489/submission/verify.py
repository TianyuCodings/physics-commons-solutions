r"""
Self-contained verification script for Physics Commons problem PC-004489:
"Odd-in-coupling and strong-coupling interactions of degenerate Bose polarons at fixed bath density"

Dependencies: Python 3 standard library, numpy, scipy ONLY (no numba, no network).
Runtime target: < 60 seconds.

Modules verified (with explicit quantitative assertions):
  1. Exact 4th-order 3-body (1 up + 2 down) RSPT log coefficients (81 sequences), direct reduction
     of Wang & Tan (arXiv:2103.13869, Eqs. (33)-(36)), consistency with Physics Commons issue #14005
     and Wu (1959) equal-length limit, and 2 up + 1 down single-polaron specialization.
  2. Exact tree-level 3-point BEC density correlator chi_3 (GP hydrodynamics vs Bogoliubov BF+H3)
     and static compressibility Ward identity.
  3. Exact Z_5 (max_ph = 4) Fock-space multivariate RSPT proof of:
       - Null theorems at fixed n_up: F^(1) = 0, F^(3)|_{g_dd=0} = 0;
       - Exact 2-loop analytical master formula for O(g_dd a^3) and O(g_dd^0 a^5) (BF & H3 separately, diff < 1e-13);
       - Exact single-polaron excess non-condensate depletion Delta N_ex (normal + anomalous, diff < 1e-15);
       - Fixed-N_up global condensate-depletion operator delta_VF suppression by O(a_uu / xi).
  4. High-precision 3D continuum universal constants (rigorous weak-coupling results):
       - C_5 = C_5^(BF) + C_5^(H3) = -3.819178 (triangle + hyperspherical cross-check) & 3-channel anatomy;
       - C_{3,fin} = +13.6650 (sharp hyperspherical cutoff K <= Lambda) & UV log slope -(4 - 2*sqrt(3)/pi);
       - Single-polaron D_BF(1), D_H3(1), D_tot(1) and numerical UV slope check of B_H3(1) = +4/3;
       - Continuum identity Delta N_ex = (sqrt(2)/(3*pi)) a^2/(a_uu xi) = (1/2) (1 - Z)^(2);
       - Controlled weak-to-moderate-coupling crossover branch asymmetry theorem for a_dd/xi << 1.
  5. Exact few-body & zero-range vs finite-range checks:
       - Equal-mass 1 up + 2 down Efimov exponents s_0^(2) = 0.4136973, s_0^(3) = 1.0062378;
       - Universal Efimov cutoff calibration kappa_* / Lambda_3 = 0.00233048;
       - Zero-range non-analytic 1UU1 O(n_up a_dd^2 a |a|) coefficient = -27.60881.
  6. UNCONTROLLED phenomenological strong-coupling interpolation model & full regulator sensitivity audit:
       - Weak-coupling invariance across interpolating scales (c_b, c_2, c_z) and G_T / bare / qp extremes;
       - Baseline model tables across attractive (to unitarity 1/a = 0) & repulsive branches;
       - Explicit reproduction of Reviewer Request 2 sensitivity test at gamma = 0.10, a_dd/xi = 0.50, 1/a = 0
         (c_b = 1 -> +0.1263 vs c_b = 4 -> +0.0043) plus full factor-of-4 scale band [-0.1379, +0.4559]
         and bare/T-matrix/quasiparticle envelope [-0.4003, +1.2499] showing sign reversal;
       - Crossover loci a_c^-, a_c^+ with explicit regulator sensitivity bands and repulsive-branch / c_re checks;
       - Efimov three-body parameter kappa_* resonance scan within the in-medium Faddeev-STM model.
"""

import time
from itertools import combinations_with_replacement, product
import numpy as np
from scipy import integrate, optimize

T_START = time.time()


# ==============================================================================
# SHARED UTILITY: POLE-FREE RECURSIVE 2D ANALYTIC CONTOUR INTEGRATOR
# ==============================================================================
def int_z1_vec(L1, R1):
    """Exact pole-free evaluation of int (dW/2pi) prod_{a in L1} 1/(a+iW) * prod_{b in R1} 1/(b-iW)."""
    if not L1 or not R1:
        return 0.0
    if len(L1) == 1 and len(R1) == 1:
        return 1.0 / (L1[0] + R1[0])
    a, b = L1[0], R1[0]
    return (int_z1_vec(L1[1:], R1) + int_z1_vec(L1, R1[1:])) / (a + b)


def int_z1z2_vec(L1, R1, L2, R2):
    """Exact pole-free evaluation of 2D Euclidean frequency integral with linear coupling in (z1, z2)."""
    if not L2 or not R2:
        return 0.0
    (c, s), (d, t) = L2[0], R2[0]
    cd, st = c + d, s + t
    if len(L2) == 1 and len(R2) == 1:
        if st == 0:
            return int_z1_vec(L1, R1) / cd
        elif st == 1:
            return int_z1_vec(L1 + [cd], R1)
        else:
            return int_z1_vec(L1, R1 + [cd])
    if st == 0:
        return (int_z1z2_vec(L1, R1, L2[1:], R2) + int_z1z2_vec(L1, R1, L2, R2[1:])) / cd
    elif st == 1:
        return int_z1z2_vec(L1 + [cd], R1, L2[1:], R2) + int_z1z2_vec(L1 + [cd], R1, L2, R2[1:])
    else:
        return int_z1z2_vec(L1, R1 + [cd], L2[1:], R2) + int_z1z2_vec(L1, R1 + [cd], L2, R2[1:])


def eval_W12_exact(e1, e2, e3, E1, E2, E3, n_up=1.0, g_uu=0.5, want_a5=True, want_dd=True):
    """Exact analytic 2D frequency integral for the 2-loop odd-in-coupling master formula (BF & H3)."""
    A1, B1 = 0.5 * (e1 + E1) / E1, 0.5 * (e1 - E1) / E1
    A2, B2 = 0.5 * (e2 + E2) / E2, 0.5 * (e2 - E2) / E2
    A3, B3 = 0.5 * (e3 + E3) / E3, 0.5 * (e3 - E3) / E3

    def eval_with_poles(add_L1, add_R1, add_L2, add_R2, with_chi2):
        if with_chi2:
            L1_base, R1_base, p_chi = [e1, E1] + add_L1, [e1, E1] + add_R1, -2.0 * n_up * e1
        else:
            L1_base, R1_base, p_chi = [e1] + add_L1, [e1] + add_R1, 1.0
        vA = 4.0 * e1 * p_chi * int_z1z2_vec(L1_base, R1_base + [e1], [(e2, 0)] + add_L2, add_R2)
        vB = 2.0 * e1 * p_chi * int_z1z2_vec(L1_base, R1_base, add_L2, [(e2, 0), (e3, -1)] + add_R2)
        return vA + vB

    def pole_1(s):
        return ([], [E1]) if s == 1 else ([E1], [])

    def pole_2(s):
        return ([], [(E2, 0)]) if s == 1 else ([(E2, 0)], [])

    def pole_3(s):
        return ([(E3, +1)], []) if s == 1 else ([], [(E3, -1)])

    def sum_BF(with_chi2):
        tot = 0.0
        for s1 in (1, -1):
            p1c = A1 if s1 == 1 else B1
            m1c = B1 if s1 == 1 else A1
            L1p, R1p = pole_1(s1)
            for s2 in (1, -1):
                p2c = A2 if s2 == 1 else B2
                m2c = B2 if s2 == 1 else A2
                L2p, R2p = pole_2(s2)
                tot = tot + n_up * (p1c * m2c + m1c * p2c) * eval_with_poles(L1p, R1p, L2p, R2p, with_chi2)
        for s2 in (1, -1):
            p2c = A2 if s2 == 1 else B2
            m2c = B2 if s2 == 1 else A2
            L2p, R2p = pole_2(s2)
            for s3 in (1, -1):
                p3c = A3 if s3 == 1 else B3
                m3c = B3 if s3 == 1 else A3
                L3p, R3p = pole_3(s3)
                tot = tot + n_up * (p2c * m3c + m2c * p3c) * eval_with_poles([], [], L2p + L3p, R2p + R3p, with_chi2)
        for s3 in (1, -1):
            p3c = A3 if s3 == 1 else B3
            m3c = B3 if s3 == 1 else A3
            L3p, R3p = pole_3(s3)
            for s1 in (1, -1):
                p1c = A1 if s1 == 1 else B1
                m1c = B1 if s1 == 1 else A1
                L1p, R1p = pole_1(s1)
                tot = tot + n_up * (p3c * m1c + m3c * p1c) * eval_with_poles(L1p, R1p, L3p, R3p, with_chi2)
        return tot

    def sum_H3(with_chi2):
        tot = 0.0
        for s1 in (1, -1):
            p1c = A1 if s1 == 1 else B1
            m1c = B1 if s1 == 1 else A1
            L1p, R1p = pole_1(s1)
            for s2 in (1, -1):
                p2c = A2 if s2 == 1 else B2
                m2c = B2 if s2 == 1 else A2
                L2p, R2p = pole_2(s2)
                for s3 in (1, -1):
                    p3c = A3 if s3 == 1 else B3
                    m3c = B3 if s3 == 1 else A3
                    L3p, R3p = pole_3(s3)
                    c = -2.0 * g_uu * (n_up**2) * (
                        m1c * p2c * p3c + p1c * m2c * p3c + p1c * p2c * m3c
                        + p1c * m2c * m3c + m1c * p2c * m3c + m1c * m2c * p3c
                    )
                    tot = tot + c * eval_with_poles(L1p, R1p, L2p + L3p, R2p + R3p, with_chi2)
        return tot

    out = {}
    if want_a5:
        ct_a5 = (1.0 / (2.0 * e2)) * 4.0 * (n_up**2) * e1 * (E1**2 + 3.0 * E1 * e1 + e1**2) / (
            E1**3 * (e1 + E1)**3
        )
        out["a5_BF_bare"] = sum_BF(True)
        out["a5_BF_ren"] = out["a5_BF_bare"] + ct_a5
        out["a5_H3"] = sum_H3(True)
    if want_dd:
        ct_dd = -(1.0 / (2.0 * e2)) * 2.0 * n_up * (E1 + 2.0 * e1) / (E1 * (e1 + E1)**2)
        out["dd_BF_bare"] = sum_BF(False)
        out["dd_BF_ren"] = out["dd_BF_bare"] + ct_dd
        out["dd_H3"] = sum_H3(False)
    return out


# ==============================================================================
# MODULE 1: WANG & TAN (2021) EQS. (33)-(36), ISSUE #14005, & 4TH-ORDER RSPT
# ==============================================================================
def run_module_1():
    print("=" * 78)
    print("MODULE 1: Wang & Tan (2021) Eqs. (33)-(36), Issue #14005, & 3-Body RSPT")
    print("=" * 78)

    # 1A. Direct evaluation of Wang & Tan (arXiv:2103.13869v2, Eqs. (10)-(13), (33)-(36), (40)-(44))
    # at equal masses m1=m2=m3=1 and scattering lengths (a1, a2, a3) = (a, a, b).
    def wang_tan_log_coeff(a1, a2, a3):
        m = [1.0, 1.0, 1.0]
        a = [a1, a2, a3]
        mu = [0.5, 0.5, 0.5]
        nu = [2.0 / 3.0, 2.0 / 3.0, 2.0 / 3.0]
        eps = [np.sqrt(mu[i] / nu[i]) for i in range(3)]
        eta = [[m[i] / (m[i] + m[j]) for j in range(3)] for i in range(3)]
        beta = [np.arctan(np.sqrt(m[(i + 1) % 3] * m[(i + 2) % 3] / (m[i] * sum(m)))) for i in range(3)]
        b = [a[i] * (a[(i + 1) % 3] + a[(i + 2) % 3]) for i in range(3)]
        w = [
            -eps[i] * b[i]
            + beta[(i + 2) % 3] * b[(i + 1) % 3] / eta[i][(i + 2) % 3]
            + beta[(i + 1) % 3] * b[(i + 2) % 3] / eta[i][(i + 1) % 3]
            for i in range(3)
        ]
        m_s = (
            18.0 * (m[0] * m[1] * m[2]) ** 1.5 * np.sqrt(sum(m))
            / (np.pi**2 * (m[0] * m[1] + m[1] * m[2] + m[2] * m[0]) ** 2)
        )
        J_i = [
            a[i] * (w[(i + 1) % 3] * a[(i + 1) % 3] / mu[(i + 1) % 3] + w[(i + 2) % 3] * a[(i + 2) % 3] / mu[(i + 2) % 3])
            for i in range(3)
        ]
        J_s = sum(J_i)
        # Eq. (33): -sqrt(3)*D/(8 pi^3 B^4) + (m_s * J_s / B^4) * ln B
        # Absorbing ln(xi/a*) into D gives -(8 pi^3 / sqrt(3)) * m_s * J_s * ln(xi/a*) = -16 pi J_s ln(xi/a*).
        # Divide by 4*pi to express in units of -(4*pi/m) * n_up * ln(xi/a*):
        return (8.0 * np.pi**3 / np.sqrt(3.0)) * m_s * J_s / (4.0 * np.pi)

    wt_0 = wang_tan_log_coeff(1.0, 1.0, 0.0)
    wt_p = wang_tan_log_coeff(1.0, 1.0, 1.0)
    wt_m = wang_tan_log_coeff(1.0, 1.0, -1.0)
    c4_wt = wt_0
    c3_wt = 0.5 * (wt_p - wt_m)
    c2_wt = 0.5 * (wt_p + wt_m) - wt_0

    # 1B. Independent 4th-order 3-body RSPT sequence enumeration (cross-check of Wang & Tan)
    x_gl, w_gl = np.polynomial.legendre.leggauss(120)
    alp = 0.25 * np.pi * (x_gl + 1.0)
    walp = 0.25 * np.pi * w_gl
    c, s = np.cos(alp), np.sin(alp)
    u = c * s
    u2 = u * u
    fA_vals = np.where(
        u < 0.05,
        2.0 * (1.0 + u2 / 3.0 + u2**2 / 5.0 + u2**3 / 7.0 + u2**4 / 9.0 + u2**5 / 11.0),
        2.0 * np.arctanh(np.where(u < 0.05, 0.0, u)) / np.where(u < 0.05, 1.0, u),
    )
    fB_vals = np.where(
        c < 0.05,
        -2.0 + 2.0 * (s**4) * (1.0 / 3.0 + u2 / 5.0 + u2**2 / 7.0 + u2**3 / 9.0 + u2**4 / 11.0 + u2**5 / 13.0),
        (s**2 * fA_vals - 2.0) / np.where(c < 0.05, 1.0, c**2),
    )
    coeff_A = (8.0 / np.pi) * float(np.sum(walp * fA_vals))   # exact 8*pi/3
    coeff_B = (8.0 / np.pi) * float(np.sum(walp * fB_vals))   # exact -4*sqrt(3)
    assert abs(coeff_A - 8.0 * np.pi / 3.0) < 1e-13
    assert abs(coeff_B - (-4.0 * np.sqrt(3.0))) < 1e-13

    NA = {k: 0 for k in range(5)}
    NB = {k: 0 for k in range(5)}
    n_ct = 0
    n_disc = 0
    for seq in product((1, 2, 3), repeat=4):
        p0, p1, p2, p3 = seq
        n_a = sum(1 for x in seq if x in (2, 3))
        if p0 != p1 and p1 != p2 and p2 != p3:
            NA[n_a] += 1
        elif p0 != p1 and p1 == p2 and p2 != p3:
            NB[n_a] += 1
        elif (p0 == p1 and p1 != p2 and p2 != p3) or (p0 != p1 and p1 != p2 and p2 == p3):
            n_ct += 1
        else:
            n_disc += 1
    assert sum(NA.values()) == 24 and sum(NB.values()) == 12 and n_ct == 24 and n_disc == 21
    assert 24 + 12 + 24 + 21 == 81

    c4_num = NA[4] * coeff_A + NB[4] * coeff_B
    c3_num = NA[3] * coeff_A + NB[3] * coeff_B
    c2_num = NA[2] * coeff_A + NB[2] * coeff_B
    c4_ex = 16.0 * np.pi / 3.0 - 8.0 * np.sqrt(3.0)
    c3_ex = 32.0 * np.pi - 16.0 * np.sqrt(3.0)
    c2_ex = 80.0 * np.pi / 3.0 - 24.0 * np.sqrt(3.0)
    wu_ex = 64.0 * np.pi - 48.0 * np.sqrt(3.0)

    # Check exact agreement with issue #14005 normalization -64*pi*(2*pi - sqrt(3)) = -4*pi*(32*pi - 16*sqrt(3))
    issue14005_coeff = 64.0 * np.pi * (2.0 * np.pi - np.sqrt(3.0))
    assert abs(4.0 * np.pi * c3_wt - issue14005_coeff) < 1e-12
    assert abs(c4_wt - c4_ex) < 1e-13 and abs(c3_wt - c3_ex) < 1e-13 and abs(c2_wt - c2_ex) < 1e-13
    assert abs(c4_num - c4_ex) < 1e-11 and abs(c3_num - c3_ex) < 1e-11 and abs(c2_num - c2_ex) < 1e-11
    assert abs((c4_wt + c3_wt + c2_wt) - wu_ex) < 1e-12

    # 1C. Single-polaron (2 up + 1 down) specialization via (1/2) D_{112} n_up^2:
    # Divide each coefficient by 2 * (8*pi) = 16*pi to get coefficient of (4*pi*n_up/m) * (a^3/xi^2) * ln(a*/xi)
    B_a4 = c4_wt / (16.0 * np.pi)
    B_a3auu = c3_wt / (16.0 * np.pi)       # exact 2 - sqrt(3)/pi = B_BF(1) + B_H3(1)
    B_a2auu2 = c2_wt / (16.0 * np.pi)
    B_wu_mu = B_a4 + B_a3auu + B_a2auu2    # exact 4 - 3*sqrt(3)/pi (Wu 1959 chemical potential)
    assert abs(B_a3auu - (2.0 - np.sqrt(3.0) / np.pi)) < 1e-13
    assert abs(B_wu_mu - (4.0 - 3.0 * np.sqrt(3.0) / np.pi)) < 1e-13

    print(f"  Exact hyperangular integrals: c_A = {coeff_A:.12f} (8pi/3), c_B = {coeff_B:.12f} (-4sqrt3)")
    print(f"  81 sequences = 24 Type-A + 12 Type-B + 24 UV-CT + 21 disconnected:")
    print(f"    a^4:(NA={NA[4]},NB={NB[4]}), a_dd*a^3:(NA={NA[3]},NB={NB[3]}), a_dd^2*a^2:(NA={NA[2]},NB={NB[2]})")
    print(f"  Wang & Tan Eqs.(33)-(36) vs RSPT [in -(4pi/m) n_up ln(xi/a*)]:")
    print(f"    a^4        : WT={c4_wt:+.10f}, RSPT={c4_num:+.10f} (16pi/3 - 8sqrt3) [2409.03406 Eq.(9)]")
    print(f"    a_dd a^3   : WT={c3_wt:+.10f}, RSPT={c3_num:+.10f} (32pi - 16sqrt3)  [Wang & Tan; issue #14005]")
    print(f"    a_dd^2 a^2 : WT={c2_wt:+.10f}, RSPT={c2_num:+.10f} (80pi/3 - 24sqrt3)")
    print(f"    SU(2) sum  : {c4_wt + c3_wt + c2_wt:+.10f} (64pi - 48sqrt3, Wu 1959)")
    print(f"  Issue #14005 odd coeff check: 4*pi*(32pi-16sqrt3) = {4*np.pi*c3_wt:.10f} == 64*pi*(2pi-sqrt3) = {issue14005_coeff:.10f}")
    print(f"  2 up + 1 down single-polaron log: a_uu*a^3 -> B_tot(1) = {B_a3auu:.10f} (2 - sqrt(3)/pi);")
    print(f"    full a=a_uu sum = {B_wu_mu:.10f} == 4 - 3*sqrt(3)/pi (Wu 1959 chemical potential)")
    print("  [PASS] Module 1 verified to < 1e-11!\n")


# ==============================================================================
# MODULE 2: GP HYDRODYNAMICS VS BOGOLIUBOV chi_3 & COMPRESSIBILITY WARD IDENTITY
# ==============================================================================
def run_module_2():
    print("=" * 78)
    print("MODULE 2: Tree-Level 3-Point BEC Correlator chi_3 (GP vs BF+H3) & Ward Identity")
    print("=" * 78)
    n_up = 1.73
    g_uu = 0.61

    def gp_and_diag_chi3(k1, k2, w1, w2):
        k3 = -(k1 + k2)
        w3 = -(w1 + w2)
        e1, e2, e3 = 0.5 * np.dot(k1, k1), 0.5 * np.dot(k2, k2), 0.5 * np.dot(k3, k3)
        E1 = np.sqrt(e1 * (e1 + 2.0 * g_uu * n_up))
        E2 = np.sqrt(e2 * (e2 + 2.0 * g_uu * n_up))
        E3 = np.sqrt(e3 * (e3 + 2.0 * g_uu * n_up))

        p1, m1 = -(e1 + 1j * w1) / (w1**2 + E1**2), -(e1 - 1j * w1) / (w1**2 + E1**2)
        p2, m2 = -(e2 + 1j * w2) / (w2**2 + E2**2), -(e2 - 1j * w2) / (w2**2 + E2**2)
        p3, m3 = -(e3 + 1j * w3) / (w3**2 + E3**2), -(e3 - 1j * w3) / (w3**2 + E3**2)
        chi3_BF = n_up * (p1 * m2 + m1 * p2 + p2 * m3 + m2 * p3 + p3 * m1 + m3 * p1)
        chi3_H3 = 2.0 * g_uu * (n_up**2) * (
            m1 * p2 * p3 + p1 * m2 * p3 + p1 * p2 * m3
            + p1 * m2 * m3 + m1 * p2 * m3 + m1 * m2 * p3
        )
        chi3_diag = chi3_BF + chi3_H3

        def solve_gp1(e, w, E):
            a = -np.sqrt(n_up) * (e - 1j * w) / (w**2 + E**2)
            b = -np.sqrt(n_up) * (e + 1j * w) / (w**2 + E**2)
            return a, b

        a1, b1 = solve_gp1(e1, w1, E1)
        a2, b2 = solve_gp1(e2, w2, E2)
        Sa = -(a1 + a2) - 2.0 * g_uu * np.sqrt(n_up) * (a1 * a2 + a1 * b2 + b1 * a2)
        Sb = -(b1 + b2) - 2.0 * g_uu * np.sqrt(n_up) * (b1 * b2 + a1 * b2 + b1 * a2)
        gn = g_uu * n_up
        a12 = ((+1j * w3 + e3 + gn) * Sa - gn * Sb) / (w3**2 + E3**2)
        b12 = ((-1j * w3 + e3 + gn) * Sb - gn * Sa) / (w3**2 + E3**2)
        chi3_GP = np.sqrt(n_up) * (a12 + b12) + (a1 * b2 + b1 * a2)
        return chi3_BF, chi3_H3, chi3_diag, chi3_GP

    k1 = np.array([0.7, -0.4, 0.9])
    k2 = np.array([-0.3, 1.1, 0.2])
    cBF, cH3, cDiag, cGP = gp_and_diag_chi3(k1, k2, 0.85, -1.23)
    diff_gp = abs(cDiag - cGP)
    print(f"  Generic 4-momenta: chi3_BF+H3 = {cDiag.real:+.14f}{cDiag.imag:+.14f}j")
    print(f"                     chi3_TDGP  = {cGP.real:+.14f}{cGP.imag:+.14f}j, |diff| = {diff_gp:.2e}")
    assert diff_gp < 1e-14

    k_small = 1e-4
    cBF_0, cH3_0, cTot_0, _ = gp_and_diag_chi3(
        np.array([k_small, 0.0, 0.0]), np.array([0.0, k_small, 0.0]), 0.0, 0.0
    )
    print("  Static Ward identity (k=1e-4, w=0):")
    print(f"    chi3_BF alone = {cBF_0.real:+.10f}  (exact +3/(2 g_uu^2 n_up) = {+1.5/(g_uu**2*n_up):+.10f}, VIOLATES Ward identity!)")
    print(f"    chi3_H3 alone = {cH3_0.real:+.10f}  (exact -3/(2 g_uu^2 n_up) = {-1.5/(g_uu**2*n_up):+.10f})")
    print(f"    chi3_BF + H3  = {cTot_0.real:+.4e}  (vanishes as O(k^2) -> 0 EXACTLY!)")
    assert abs(cBF_0.real - 1.5 / (g_uu**2 * n_up)) < 1e-5
    assert abs(cTot_0) < 1e-7
    print("  [PASS] Module 2 verified to < 1e-14!\n")


# ==============================================================================
# MODULE 3: EXACT Z_5 (max_ph = 4) FOCK-SPACE PROOF + NULL THEOREMS + PSF CHECK
# ==============================================================================
def run_module_3():
    print("=" * 78)
    print("MODULE 3: Exact Z_5 (max_ph = 4) Fock-Space Proof (Master Formula, Nulls, PSF)")
    print("=" * 78)
    NM = 5
    V = 5.0
    N_up = 7.3
    n_up = N_up / V
    g_uu = 0.61
    eps_k = np.array([0.0, 0.53, 1.37, 1.37, 0.53])
    E_k = np.zeros(NM)
    u_k = np.zeros(NM)
    v_k = np.zeros(NM)
    W_k = np.zeros(NM)
    for i in range(1, NM):
        e, gn = eps_k[i], g_uu * n_up
        E = np.sqrt(e * (e + 2.0 * gn))
        E_k[i] = E
        u_k[i] = np.sqrt((e + gn + E) / (2.0 * E))
        v_k[i] = np.sqrt((e + gn - E) / (2.0 * E))
        W_k[i] = u_k[i] - v_k[i]

    def add_k(i, j): return (i + j) % 5
    def neg_k(i): return (-i) % 5
    def sub_k(i, j): return (i - j) % 5

    def apply_b_ann(tup, k):
        cnt = tup.count(k)
        if cnt == 0:
            return []
        lst = list(tup)
        lst.remove(k)
        return [(np.sqrt(cnt), tuple(lst))]

    def apply_b_cre(tup, k):
        cnt = tup.count(k)
        lst = list(tup)
        lst.append(k)
        lst.sort()
        return [(np.sqrt(cnt + 1), tuple(lst))]

    def apply_seq(tup, ops):
        states = [(1.0, tup)]
        for kind, k in reversed(ops):
            nxt = []
            for amp, st in states:
                for a2, st2 in (apply_b_cre(st, k) if kind == "c" else apply_b_ann(st, k)):
                    nxt.append((amp * a2, st2))
            states = nxt
            if not states:
                break
        return states

    def build_ops(N_imp, max_ph=4):
        basis = []
        for n_ph in range(max_ph + 1):
            for ph in combinations_with_replacement(range(1, NM), n_ph):
                target_P_imp = (-sum(ph)) % 5
                if N_imp == 1:
                    basis.append(((target_P_imp,), ph))
                else:
                    for p1 in range(NM):
                        p2 = (target_P_imp - p1) % 5
                        if p1 <= p2:
                            basis.append(((p1, p2), ph))
        idx_map = {st: i for i, st in enumerate(basis)}
        dim = len(basis)
        H0 = np.array([sum(eps_k[p] for p in imp) + sum(E_k[k] for k in ph) for imp, ph in basis])
        VF = np.zeros((dim, dim))
        VBF = np.zeros((dim, dim))
        H3 = np.zeros((dim, dim))
        Hdd = np.zeros((dim, dim))
        Nex = np.zeros((dim, dim))
        A_op = np.zeros((dim, dim))

        def add_m(M, col, amp, imp2, ph2):
            if len(ph2) > max_ph:
                return
            row = idx_map.get((imp2, ph2))
            if row is not None:
                M[row, col] += amp

        pref_F = np.sqrt(N_up) / V
        pref_BF = 1.0 / V
        pref_H3 = g_uu * np.sqrt(N_up) / V
        pref_dd = 0.5 / V
        for col, (imp, ph) in enumerate(basis):
            for k in range(1, NM):
                cnt = ph.count(k)
                if cnt > 0:
                    Nex[col, col] += (u_k[k]**2 + v_k[k]**2) * cnt
                for aph, ph2 in apply_seq(ph, [("c", k), ("c", neg_k(k))]):
                    add_m(Nex, col, -u_k[k] * v_k[k] * aph, imp, ph2)
                for aph, ph2 in apply_seq(ph, [("a", neg_k(k)), ("a", k)]):
                    add_m(Nex, col, -u_k[k] * v_k[k] * aph, imp, ph2)
            for p in set(imp):
                for q in range(1, NM):
                    for aimp, imp2 in apply_seq(imp, [("c", add_k(p, q)), ("a", p)]):
                        for aph, ph2 in apply_b_ann(ph, q):
                            add_m(VF, col, pref_F * W_k[q] * aimp * aph, imp2, ph2)
                        for aph, ph2 in apply_b_cre(ph, neg_k(q)):
                            add_m(VF, col, pref_F * W_k[q] * aimp * aph, imp2, ph2)
                        for cuv, ops in [(u_k[q], [("a", q)]), (-v_k[q], [("c", neg_k(q))])]:
                            for aph, ph2 in apply_seq(ph, ops):
                                add_m(A_op, col, (1.0 / V) * cuv * aimp * aph, imp2, ph2)
                        for k in range(1, NM):
                            kmq = sub_k(k, q)
                            if kmq == 0:
                                continue
                            for cuv, ops in [
                                (u_k[kmq] * u_k[k], [("c", kmq), ("a", k)]),
                                (-u_k[kmq] * v_k[k], [("c", kmq), ("c", neg_k(k))]),
                                (-v_k[kmq] * u_k[k], [("a", neg_k(kmq)), ("a", k)]),
                                (v_k[kmq] * v_k[k], [("a", neg_k(kmq)), ("c", neg_k(k))]),
                            ]:
                                for aph, ph2 in apply_seq(ph, ops):
                                    add_m(VBF, col, pref_BF * cuv * aimp * aph, imp2, ph2)
            for k1 in range(1, NM):
                for k2 in range(1, NM):
                    k3 = add_k(k1, k2)
                    if k3 == 0:
                        continue
                    b3d = [(u_k[k3], ("c", k3)), (-v_k[k3], ("a", neg_k(k3)))]
                    b1 = [(u_k[k1], ("a", k1)), (-v_k[k1], ("c", neg_k(k1)))]
                    b2 = [(u_k[k2], ("a", k2)), (-v_k[k2], ("c", neg_k(k2)))]
                    for c3, o3 in b3d:
                        for c1, o1 in b1:
                            for c2, o2 in b2:
                                for aph, ph2 in apply_seq(ph, [o3, o1, o2]):
                                    add_m(H3, col, pref_H3 * c3 * c1 * c2 * aph, imp, ph2)
                    b1d = [(u_k[k1], ("c", k1)), (-v_k[k1], ("a", neg_k(k1)))]
                    b2d = [(u_k[k2], ("c", k2)), (-v_k[k2], ("a", neg_k(k2)))]
                    b3 = [(u_k[k3], ("a", k3)), (-v_k[k3], ("c", neg_k(k3)))]
                    for c1, o1 in b1d:
                        for c2, o2 in b2d:
                            for c3, o3 in b3:
                                for aph, ph2 in apply_seq(ph, [o1, o2, o3]):
                                    add_m(H3, col, pref_H3 * c1 * c2 * c3 * aph, imp, ph2)
            if N_imp == 2:
                for p1 in set(imp):
                    for p2 in set(imp):
                        for q in range(NM):
                            for aimp, imp2 in apply_seq(
                                imp, [("c", add_k(p1, q)), ("c", sub_k(p2, q)), ("a", p2), ("a", p1)]
                            ):
                                add_m(Hdd, col, pref_dd * aimp, imp2, ph)
        dVF = -(0.5 / np.sqrt(N_up)) * (Nex @ A_op + A_op.T @ Nex)
        return H0, VF, dVF, VBF, H3, Hdd, Nex

    def run_rspt(H0, ops, max_orders):
        dim = len(H0)
        names = list(ops.keys())
        K = len(names)
        R = np.zeros(dim)
        R[1:] = -1.0 / H0[1:]
        psi = {(0,) * K: np.eye(1, dim)[0]}
        E = {(0,) * K: 0.0}
        indices = [idx for idx in product(*[range(m + 1) for m in max_orders]) if idx != (0,) * K]
        indices.sort(key=sum)
        for n in indices:
            n_g = n[0] + n[1] + n[2]
            if n_g > 5 or n[1] > 1 or (n[2] + n[3]) > 1 or n[4] > 1:
                continue
            if n[4] == 1 and n_g > 3:
                continue
            rhs = np.zeros(dim)
            for a, name in enumerate(names):
                if n[a] > 0:
                    prev = list(n)
                    prev[a] -= 1
                    prev = tuple(prev)
                    if prev in psi:
                        rhs += ops[name] @ psi[prev]
            E[n] = rhs[0]
            for m in product(*[range(n[a] + 1) for a in range(K)]):
                if m == (0,) * K or m == n:
                    continue
                rem = tuple(n[a] - m[a] for a in range(K))
                if m in E and rem in psi:
                    rhs -= E[m] * psi[rem]
            psi[n] = R * rhs
            psi[n][0] = 0.0
        return E, psi

    H0_1, VF_1, dVF_1, VBF_1, H3_1, Hdd_1, Nex_1 = build_ops(1, max_ph=4)
    H0_2, VF_2, dVF_2, VBF_2, H3_2, Hdd_2, Nex_2 = build_ops(2, max_ph=4)
    E1, psi1 = run_rspt(H0_1, {"F": VF_1, "dF": dVF_1, "BF": VBF_1, "H3": H3_1, "dd": Hdd_1}, (5, 1, 1, 1, 1))
    E2, _ = run_rspt(H0_2, {"F": VF_2, "dF": dVF_2, "BF": VBF_2, "H3": H3_2, "dd": Hdd_2}, (5, 1, 1, 1, 1))

    Fdd_BF_ana = Fdd_H3_ana = Fa5_BF_ana = Fa5_H3_ana = 0.0
    for k1 in range(1, NM):
        for k2 in range(1, NM):
            k3 = neg_k(add_k(k1, k2))
            if k3 == 0:
                continue
            out = eval_W12_exact(
                eps_k[k1], eps_k[k2], eps_k[k3], E_k[k1], E_k[k2], E_k[k3], n_up=n_up, g_uu=g_uu
            )
            Fdd_BF_ana += -2.0 * out["dd_BF_bare"] / (V**2)
            Fdd_H3_ana += -2.0 * out["dd_H3"] / (V**2)
            Fa5_BF_ana += -2.0 * out["a5_BF_bare"] / (V**2)
            Fa5_H3_ana += -2.0 * out["a5_H3"] / (V**2)

    Fdd_BF_ex = V * (E2[(2, 0, 1, 0, 1)] - 2.0 * E1[(2, 0, 1, 0, 1)])
    Fdd_H3_ex = V * (E2[(3, 0, 0, 1, 1)] - 2.0 * E1[(3, 0, 0, 1, 1)])
    Fa5_BF_ex = V * (E2[(4, 0, 1, 0, 0)] - 2.0 * E1[(4, 0, 1, 0, 0)])
    Fa5_H3_ex = V * (E2[(5, 0, 0, 1, 0)] - 2.0 * E1[(5, 0, 0, 1, 0)])

    print(f"  Master formula proof on Z_5 (dim1={len(H0_1)}, dim2={len(H0_2)}, max_ph=4):")
    for lbl, ex, an in [
        ("F_dd [BF]", Fdd_BF_ex, Fdd_BF_ana),
        ("F_dd [H3]", Fdd_H3_ex, Fdd_H3_ana),
        ("F_a5 [BF]", Fa5_BF_ex, Fa5_BF_ana),
        ("F_a5 [H3]", Fa5_H3_ex, Fa5_H3_ana),
    ]:
        print(f"    {lbl}: exact = {ex:+.14f}, ana = {an:+.14f}, |diff| = {abs(ex - an):.2e}")
        assert abs(ex - an) < 1e-13

    null_checks = [
        ("O(g^1)", (1, 0, 0, 0, 0)),
        ("O(g^3, F^3)", (3, 0, 0, 0, 0)),
        ("O(g^3, F^2 BF)", (2, 0, 1, 0, 0)),
        ("O(g^3, F^3 H3)", (3, 0, 0, 1, 0)),
        ("O(g^2, 1 dVF)", (1, 1, 0, 0, 0)),
        ("O(g^3, 1 dVF)", (2, 1, 0, 0, 0)),
        ("O(g^3, dVF+BF)", (1, 1, 1, 0, 0)),
        ("O(g^3, dVF+H3)", (2, 1, 0, 1, 0)),
    ]
    max_null = max(abs(V * (E2.get(k, 0.0) - 2.0 * E1.get(k, 0.0))) for _, k in null_checks)
    print(f"  Exact null theorems (8 channels including dVF at O(g^2, g^3)): max |F| = {max_null:.2e}")
    assert max_null < 1e-14

    p0 = psi1[(0, 0, 0, 0, 0)]
    p1 = psi1[(1, 0, 0, 0, 0)]
    p2 = psi1[(2, 0, 0, 0, 0)]
    dNex_norm_ex = float(p1 @ (Nex_1 @ p1))
    dNex_anom_ex = float(2.0 * (p0 @ (Nex_1 @ p2)))
    dNex_norm_an = (N_up / V**2) * sum((u_k[k]**2 + v_k[k]**2) * W_k[k]**2 / (eps_k[k] + E_k[k])**2 for k in range(1, NM))
    dNex_anom_an = -2.0 * (N_up / V**2) * sum(u_k[k] * v_k[k] * W_k[k]**2 / (E_k[k] * (eps_k[k] + E_k[k])) for k in range(1, NM))
    print(f"  Z_5 Delta N_ex: norm diff = {abs(dNex_norm_ex - dNex_norm_an):.2e}, anom diff = {abs(dNex_anom_ex - dNex_anom_an):.2e}")
    assert abs(dNex_norm_ex - dNex_norm_an) < 1e-15
    assert abs(dNex_anom_ex - dNex_anom_an) < 1e-15
    print("  [PASS] Module 3 verified to < 1e-13!\n")


# ==============================================================================
# MODULE 4: 3D CONTINUUM UNIVERSAL CONSTANTS & CONTROLLED ASYMMETRY THEOREM
# ==============================================================================
def make_alpha_k3_grids(Na=28, N3=22):
    x, w = np.polynomial.legendre.leggauss(Na)
    u = 0.5 * (x + 1.0)
    wu = 0.5 * w
    t = u**3
    wt = 3.0 * (u**2) * wu
    a1 = 0.125 * np.pi * t
    w1 = 0.125 * np.pi * wt
    a2 = 0.25 * np.pi - 0.125 * np.pi * t[::-1]
    w2 = 0.125 * np.pi * wt[::-1]
    a3 = 0.25 * np.pi + 0.125 * np.pi * t
    w3 = 0.125 * np.pi * wt
    a4 = 0.5 * np.pi - 0.125 * np.pi * t[::-1]
    w4 = 0.125 * np.pi * wt[::-1]
    alp = np.concatenate([a1, a2, a3, a4])
    walp = np.concatenate([w1, w2, w3, w4])
    x3, w3g = np.polynomial.legendre.leggauss(N3)
    u3 = 0.5 * (x3 + 1.0)
    wu3 = 0.5 * w3g
    s3 = u3**3
    ws3 = 3.0 * (u3**2) * wu3
    return alp, walp, s3, ws3


def run_module_4():
    print("=" * 78)
    print("MODULE 4: 3D Continuum Universal Constants & Controlled Asymmetry Theorem")
    print("=" * 78)

    # 4A. Hyperspherical C_5 = C_5^(BF) + C_5^(H3) + triangle cross-check + 3-channel anatomy
    NK, Na, N3 = 64, 24, 20
    xK, wK = np.polynomial.legendre.leggauss(NK)
    thK = 0.25 * np.pi * (xK + 1.0)
    K_arr = np.tan(thK)
    wK_arr = 0.25 * np.pi / (np.cos(thK)**2) * wK
    alp, walp, s3, ws3 = make_alpha_k3_grids(Na, N3)

    c5_bf = 0.0
    c5_h3 = 0.0
    for j in range(NK):
        K, wKv = K_arr[j], wK_arr[j]
        k1 = K * np.cos(alp)[:, None]
        k2 = K * np.sin(alp)[:, None]
        k3_lo = np.abs(k1 - k2)
        k3_hi = k1 + k2
        k3 = k3_lo + (k3_hi - k3_lo) * s3[None, :]
        wk3 = (k3_hi - k3_lo) * ws3[None, :]
        e1, e2, e3 = 0.5 * k1**2, 0.5 * k2**2, 0.5 * k3**2
        E1 = np.sqrt(e1 * (e1 + 1.0))
        E2 = np.sqrt(e2 * (e2 + 1.0))
        E3 = np.sqrt(e3 * (e3 + 1.0))
        out = eval_W12_exact(e1, e2, e3, E1, E2, E3, want_a5=True, want_dd=False)
        meas = wKv * (K**3) * (walp * np.cos(alp) * np.sin(alp))[:, None] * (wk3 * k3)
        c5_bf += np.sum(meas * out["a5_BF_ren"])
        c5_h3 += np.sum(meas * out["a5_H3"])
    c5_bf = -c5_bf / (np.pi**2)
    c5_h3 = -c5_h3 / (np.pi**2)
    c5_tot = c5_bf + c5_h3

    Nk_t, N2_t, N3_t = 32, 22, 18
    xk, wk = np.polynomial.legendre.leggauss(Nk_t)
    th = 0.25 * np.pi * (xk + 1.0)
    kg = np.tan(th)
    wkg = 0.25 * np.pi / (np.cos(th)**2) * wk
    x2t, w2t = np.polynomial.legendre.leggauss(N2_t)
    u2t = 0.5 * (x2t + 1.0)
    wu2t = 0.5 * w2t
    x3t, w3t = np.polynomial.legendre.leggauss(N3_t)
    u3t = 0.5 * (x3t + 1.0)
    s3t = u3t**3
    ws3t = 3.0 * (u3t**2) * 0.5 * w3t
    c5_tri_bf = 0.0
    c5_tri_h3 = 0.0
    for i in range(Nk_t):
        kv1 = kg[i]
        k2_lo = kv1 * (1.0 - u2t**3)
        wk2_lo = kv1 * 3.0 * (u2t**2) * wu2t
        th_hi = 0.5 * np.pi * (u2t**2)
        k2_hi = kv1 + np.tan(th_hi)
        wk2_hi = (0.5 * np.pi / (np.cos(th_hi)**2)) * (2.0 * u2t * wu2t)
        k2_arr = np.concatenate([k2_lo, k2_hi])
        wk2_arr = np.concatenate([wk2_lo, wk2_hi])
        k1 = np.full((len(k2_arr), N3_t), kv1)
        k2 = k2_arr[:, None] * np.ones((1, N3_t))
        k3_lo = np.abs(k1 - k2)
        k3_hi = k1 + k2
        k3 = k3_lo + (k3_hi - k3_lo) * s3t[None, :]
        wk3 = (k3_hi - k3_lo) * ws3t[None, :]
        e1, e2, e3 = 0.5 * k1**2, 0.5 * k2**2, 0.5 * k3**2
        E1 = np.sqrt(e1 * (e1 + 1.0))
        E2 = np.sqrt(e2 * (e2 + 1.0))
        E3 = np.sqrt(e3 * (e3 + 1.0))
        out = eval_W12_exact(e1, e2, e3, E1, E2, E3, want_a5=True, want_dd=False)
        meas = wkg[i] * kv1 * (wk2_arr * k2_arr)[:, None] * (wk3 * k3)
        c5_tri_bf += np.sum(meas * out["a5_BF_ren"])
        c5_tri_h3 += np.sum(meas * out["a5_H3"])
    c5_tri_bf = -c5_tri_bf / (np.pi**2)
    c5_tri_h3 = -c5_tri_h3 / (np.pi**2)
    c5_tri = c5_tri_bf + c5_tri_h3

    print(f"  C_5 (hyperspherical): BF = {c5_bf:+.8f}, H3 = {c5_h3:+.8f}, TOT = {c5_tot:+.8f} (8*pi*C_5 = {8*np.pi*c5_tot:+.6f})")
    print(f"  C_5 (triangle xchk ): BF = {c5_tri_bf:+.8f}, H3 = {c5_tri_h3:+.8f}, TOT = {c5_tri:+.8f}, |diff| = {abs(c5_tot - c5_tri):.2e}")
    assert abs(c5_bf - (-2.01456118)) < 1e-5
    assert abs(c5_h3 - (-1.80461658)) < 1e-5
    assert abs(c5_tot - c5_tri) < 5e-5

    def eval_W12_split_a5(e1, e2, e3, E1, E2, E3):
        A1, B1 = 0.5 * (e1 + E1) / E1, 0.5 * (e1 - E1) / E1
        A2, B2 = 0.5 * (e2 + E2) / E2, 0.5 * (e2 - E2) / E2
        A3, B3 = 0.5 * (e3 + E3) / E3, 0.5 * (e3 - E3) / E3
        def p1(s): return ([], [E1]) if s == 1 else ([E1], [])
        def p2(s): return ([], [(E2, 0)]) if s == 1 else ([(E2, 0)], [])
        def p3(s): return ([(E3, +1)], []) if s == 1 else ([], [(E3, -1)])
        def ev3(aL1, aR1, aL2, aR2):
            pc = -2.0 * e1
            vIa = 2.0 * pc * int_z1z2_vec([E1] + aL1, [e1, e1, E1] + aR1, [(e2, 0)] + aL2, aR2)
            vIb = 2.0 * pc * int_z1z2_vec([e1, E1] + aL1, [e1, E1] + aR1, [(e2, 0)] + aL2, aR2)
            vII = 2.0 * e1 * pc * int_z1z2_vec([e1, E1] + aL1, [e1, E1] + aR1, aL2, [(e2, 0), (e3, -1)] + aR2)
            return vIa, vIb, vII
        bf = [0.0, 0.0, 0.0]
        for s1 in (1, -1):
            p1c, m1c = (A1, B1) if s1 == 1 else (B1, A1)
            L1p, R1p = p1(s1)
            for s2 in (1, -1):
                p2c, m2c = (A2, B2) if s2 == 1 else (B2, A2)
                L2p, R2p = p2(s2)
                c = p1c * m2c + m1c * p2c
                vals = ev3(L1p, R1p, L2p, R2p)
                for idx in range(3): bf[idx] = bf[idx] + c * vals[idx]
        for s2 in (1, -1):
            p2c, m2c = (A2, B2) if s2 == 1 else (B2, A2)
            L2p, R2p = p2(s2)
            for s3s in (1, -1):
                p3c, m3c = (A3, B3) if s3s == 1 else (B3, A3)
                L3p, R3p = p3(s3s)
                c = p2c * m3c + m2c * p3c
                vals = ev3([], [], L2p + L3p, R2p + R3p)
                for idx in range(3): bf[idx] = bf[idx] + c * vals[idx]
        for s3s in (1, -1):
            p3c, m3c = (A3, B3) if s3s == 1 else (B3, A3)
            L3p, R3p = p3(s3s)
            for s1 in (1, -1):
                p1c, m1c = (A1, B1) if s1 == 1 else (B1, A1)
                L1p, R1p = p1(s1)
                c = p3c * m1c + m3c * p1c
                vals = ev3(L1p, R1p, L3p, R3p)
                for idx in range(3): bf[idx] = bf[idx] + c * vals[idx]
        h3 = [0.0, 0.0, 0.0]
        for s1 in (1, -1):
            p1c, m1c = (A1, B1) if s1 == 1 else (B1, A1)
            L1p, R1p = p1(s1)
            for s2 in (1, -1):
                p2c, m2c = (A2, B2) if s2 == 1 else (B2, A2)
                L2p, R2p = p2(s2)
                for s3s in (1, -1):
                    p3c, m3c = (A3, B3) if s3s == 1 else (B3, A3)
                    L3p, R3p = p3(s3s)
                    c = -(m1c*p2c*p3c + p1c*m2c*p3c + p1c*p2c*m3c + p1c*m2c*m3c + m1c*p2c*m3c + m1c*m2c*p3c)
                    vals = ev3(L1p, R1p, L2p + L3p, R2p + R3p)
                    for idx in range(3): h3[idx] = h3[idx] + c * vals[idx]
        ct_Ia = (1.0 / (2.0 * e2)) * 8.0 * (e1**2) * int_z1_vec([E1, E1], [e1, e1, E1, E1])
        ct_Ib = (1.0 / (2.0 * e2)) * 8.0 * (e1**2) * int_z1_vec([e1, E1, E1], [e1, E1, E1])
        bf[0] = bf[0] + ct_Ia
        bf[1] = bf[1] + ct_Ib
        return bf, h3

    alp_s, walp_s, s3_s, ws3_s = make_alpha_k3_grids(16, 14)
    xKs, wKs = np.polynomial.legendre.leggauss(44)
    thKs = 0.25 * np.pi * (xKs + 1.0)
    Ks_arr = np.tan(thKs); wKs_arr = 0.25 * np.pi / (np.cos(thKs)**2) * wKs
    s_bf = np.zeros(3); s_h3 = np.zeros(3)
    for K, wKv in zip(Ks_arr, wKs_arr):
        k1 = K * np.cos(alp_s)[:, None]; k2 = K * np.sin(alp_s)[:, None]
        k3_lo = np.abs(k1 - k2); k3_hi = k1 + k2
        k3 = k3_lo + (k3_hi - k3_lo) * s3_s[None, :]; wk3 = (k3_hi - k3_lo) * ws3_s[None, :]
        e1, e2, e3 = 0.5 * k1**2, 0.5 * k2**2, 0.5 * k3**2
        E1, E2, E3 = np.sqrt(e1*(e1+1.0)), np.sqrt(e2*(e2+1.0)), np.sqrt(e3*(e3+1.0))
        bf3, h33 = eval_W12_split_a5(e1, e2, e3, E1, E2, E3)
        meas = wKv * (K**3) * (walp_s * np.cos(alp_s) * np.sin(alp_s))[:, None] * (wk3 * k3)
        for idx in range(3):
            s_bf[idx] += np.sum(meas * bf3[idx])
            s_h3[idx] += np.sum(meas * h33[idx])
    s_bf = -s_bf / (np.pi**2); s_h3 = -s_h3 / (np.pi**2); s_all = s_bf + s_h3
    print(f"  C_5 anatomy: Diag I-a={s_all[0]:+.6f}, Diag I-b={s_all[1]:+.6f}, Diag II(sunset)={s_all[2]:+.6f}, sum={np.sum(s_all):+.6f}")
    assert abs(np.sum(s_all) - c5_tot) < 5e-4

    # 4B. C_{3,fin} & UV log slope -(4 - 2*sqrt(3)/pi) under sharp hyperspherical cutoff K <= Lambda
    slope_dd_exact = -(4.0 - 2.0 * np.sqrt(3.0) / np.pi)
    alp_c, walp_c, s3_c, ws3_c = make_alpha_k3_grids(24, 18)

    def eval_C3_at_Lam(Lam):
        x1, w1 = np.polynomial.legendre.leggauss(40)
        K1 = 5.0 * (x1 + 1.0)
        wK1 = 5.0 * w1
        x2, w2 = np.polynomial.legendre.leggauss(44)
        la, lb = np.log(10.0), np.log(Lam)
        t2 = 0.5 * (lb - la) * x2 + 0.5 * (lb + la)
        K2 = np.exp(t2)
        wK2 = K2 * 0.5 * (lb - la) * w2
        K_all = np.concatenate([K1, K2])
        wK_all = np.concatenate([wK1, wK2])
        s_bf_l = s_h3_l = 0.0
        for K, wKv in zip(K_all, wK_all):
            k1 = K * np.cos(alp_c)[:, None]
            k2 = K * np.sin(alp_c)[:, None]
            k3_lo = np.abs(k1 - k2)
            k3_hi = k1 + k2
            k3 = k3_lo + (k3_hi - k3_lo) * s3_c[None, :]
            wk3 = (k3_hi - k3_lo) * ws3_c[None, :]
            e1, e2, e3 = 0.5 * k1**2, 0.5 * k2**2, 0.5 * k3**2
            E1 = np.sqrt(e1 * (e1 + 1.0))
            E2 = np.sqrt(e2 * (e2 + 1.0))
            E3 = np.sqrt(e3 * (e3 + 1.0))
            out = eval_W12_exact(e1, e2, e3, E1, E2, E3, want_a5=False, want_dd=True)
            meas = wKv * (K**3) * (walp_c * np.cos(alp_c) * np.sin(alp_c))[:, None] * (wk3 * k3)
            s_bf_l += np.sum(meas * out["dd_BF_ren"])
            s_h3_l += np.sum(meas * out["dd_H3"])
        return -2.0 * s_bf_l / (np.pi**2), -2.0 * s_h3_l / (np.pi**2)

    bf_1, h3_1 = eval_C3_at_Lam(1e4)
    bf_2, h3_2 = eval_C3_at_Lam(1e5)
    uv_slope_num = (bf_2 - bf_1) / np.log(10.0)
    c3_fin_bf = bf_2 - slope_dd_exact * np.log(1e5)
    c3_fin_tot = c3_fin_bf + h3_2
    print(f"  C_3 UV log slope    : {uv_slope_num:+.8f} (exact -(4 - 2*sqrt(3)/pi) = {slope_dd_exact:+.8f})")
    print(f"  C_{{3,fin}} (K<=1e5) : BF = {c3_fin_bf:+.6f}, H3 = {h3_2:+.6f}, TOT = {c3_fin_tot:+.6f}")
    assert abs(uv_slope_num - slope_dd_exact) < 2e-3
    assert abs(c3_fin_tot - 13.665) < 0.005

    # 4C. Exact 3D continuum Delta N_ex identity = (1/2) (1 - Z)^(2)
    val_norm, _ = integrate.quad(
        lambda k: (k**2) * (0.5 * k**2 + 0.5) * (0.5 * k**2) / (
            (0.5 * k**2 * (0.5 * k**2 + 1.0)) * (0.5 * k**2 + np.sqrt(0.5 * k**2 * (0.5 * k**2 + 1.0)))**2
        ),
        0.0, np.inf, epsabs=1e-13, epsrel=1e-13
    )
    val_anom, _ = integrate.quad(
        lambda k: -0.5 * (k**2) * (0.5 * k**2) / (
            (0.5 * k**2 * (0.5 * k**2 + 1.0))**1.5 * (0.5 * k**2 + np.sqrt(0.5 * k**2 * (0.5 * k**2 + 1.0)))
        ),
        0.0, np.inf, epsabs=1e-13, epsrel=1e-13
    )
    c_norm = val_norm / np.pi
    c_anom = val_anom / np.pi
    c_tot = c_norm + c_anom
    assert abs(c_norm - np.sqrt(2.0) * (0.5 - 2.0 / (3.0 * np.pi))) < 1e-12
    assert abs(c_anom - np.sqrt(2.0) * (1.0 / np.pi - 0.5)) < 1e-12
    assert abs(c_tot - np.sqrt(2.0) / (3.0 * np.pi)) < 1e-12
    print(f"  Delta N_ex / (a^2/(a_uu xi)): norm={c_norm:+.10f}, anom={c_anom:+.10f}, TOT={c_tot:+.10f} == sqrt(2)/(3pi)")

    # 4D. Single-polaron D_BF(1), D_H3(1), and direct UV log slope check of B_H3(1) = +4/3
    x, w = np.polynomial.legendre.leggauss(90)
    th = 0.25 * np.pi * (x + 1.0)
    kg = np.tan(th)
    wkg = 0.25 * np.pi / (np.cos(th)**2) * w
    Ekv = np.sqrt(kg**2 * (kg**2 + 1.0))
    Ep = (kg**2 + Ekv) / Ekv
    Em = (kg**2 - Ekv) / Ekv
    K, Q = kg[:, None], kg[None, :]
    A = Ekv[:, None] + Ekv[None, :] + K**2 + Q**2
    B = 2.0 * K * Q
    I1 = np.log((A + B) / (A - B)) / B
    I2 = 2.0 / (A**2 - B**2)
    I_om = np.sum(wkg[:, None] * wkg[None, :] * (
        (kg**2 * Em / (Ekv + kg**2)**2)[:, None] * ((Q**2 * Ep[None, :]) * I1 - 2.0)
        + (kg**2 * Em / (Ekv + kg**2))[:, None] * (Q**2 * Ep[None, :] * I2)
        + (kg**2 * Ep / (Ekv + kg**2)**2)[:, None] * (Q**2 * Em[None, :] * I1)
        + (kg**2 * Ep / (Ekv + kg**2))[:, None] * (Q**2 * Em[None, :] * I2)
    ))
    D_BF = 64.0 / (9.0 * np.pi**2) - (4.0 / (np.pi**2)) * I_om

    alp_d, walp_d, s3_d, ws3_d = make_alpha_k3_grids(20, 16)
    xKd, wKd = np.polynomial.legendre.leggauss(56)
    thKd = 0.25 * np.pi * (xKd + 1.0)
    Kd_arr = np.tan(thKd)
    wKd_arr = 0.25 * np.pi / (np.cos(thKd)**2) * wKd
    dS3_H3 = 0.0
    for Kv, wKv in zip(Kd_arr, wKd_arr):
        k1 = Kv * np.cos(alp_d)[:, None]
        k2 = Kv * np.sin(alp_d)[:, None]
        k3_lo = np.abs(k1 - k2)
        k3_hi = k1 + k2
        k3 = k3_lo + (k3_hi - k3_lo) * s3_d[None, :]
        wk3 = (k3_hi - k3_lo) * ws3_d[None, :]
        e1, e2, e3 = 0.5 * k1**2, 0.5 * k2**2, 0.5 * k3**2
        E1 = np.sqrt(e1 * (e1 + 1.0))
        E2 = np.sqrt(e2 * (e2 + 1.0))
        E3 = np.sqrt(e3 * (e3 + 1.0))
        A1, B1 = 0.5 * (e1 + E1) / E1, 0.5 * (e1 - E1) / E1
        A2, B2 = 0.5 * (e2 + E2) / E2, 0.5 * (e2 - E2) / E2
        A3, B3 = 0.5 * (e3 + E3) / E3, 0.5 * (e3 - E3) / E3
        tot = np.zeros_like(e3)
        for s1 in (1, -1):
            p1c, m1c = (A1, B1) if s1 == 1 else (B1, A1)
            L1p, R1p = ([], [E1]) if s1 == 1 else ([E1], [])
            for s2 in (1, -1):
                p2c, m2c = (A2, B2) if s2 == 1 else (B2, A2)
                L2p, R2p = ([], [(E2, 0)]) if s2 == 1 else ([(E2, 0)], [])
                for s3s in (1, -1):
                    p3c, m3c = (A3, B3) if s3s == 1 else (B3, A3)
                    L3p, R3p = ([(E3, +1)], []) if s3s == 1 else ([], [(E3, -1)])
                    c = -1.0 * (
                        m1c * p2c * p3c + p1c * m2c * p3c + p1c * p2c * m3c
                        + p1c * m2c * m3c + m1c * p2c * m3c + m1c * m2c * p3c
                    )
                    v1 = int_z1z2_vec([e1, e1] + L1p, R1p, [(e3, +1)] + L2p + L3p, R2p + R3p)
                    v2 = int_z1z2_vec([e1] + L1p, R1p, [(e3, +1), (e3, +1)] + L2p + L3p, R2p + R3p)
                    tot += c * (v1 + v2)
        meas = wKv * (Kv**3) * (walp_d * np.cos(alp_d) * np.sin(alp_d))[:, None] * (wk3 * k3)
        dS3_H3 += np.sum(meas * tot)
    D_H3 = -dS3_H3 / (np.pi**2)
    D_tot = D_BF + D_H3

    # Direct numerical UV shell check of single-polaron Sigma_3^(H3)(0, 0) log slope B_H3(1) = +4/3
    xsh, wsh = np.polynomial.legendre.leggauss(20)
    la_s, lb_s = np.log(1e4), np.log(1e5)
    Ksh = np.exp(0.5 * (lb_s - la_s) * xsh + 0.5 * (lb_s + la_s))
    wKsh = Ksh * 0.5 * (lb_s - la_s) * wsh
    S3_H3_sh = 0.0
    for Kv, wKv in zip(Ksh, wKsh):
        k1 = Kv * np.cos(alp_d)[:, None]
        k2 = Kv * np.sin(alp_d)[:, None]
        k3_lo = np.abs(k1 - k2)
        k3_hi = k1 + k2
        k3 = k3_lo + (k3_hi - k3_lo) * s3_d[None, :]
        wk3 = (k3_hi - k3_lo) * ws3_d[None, :]
        e1, e2, e3 = 0.5 * k1**2, 0.5 * k2**2, 0.5 * k3**2
        E1, E2, E3 = np.sqrt(e1 * (e1 + 1.0)), np.sqrt(e2 * (e2 + 1.0)), np.sqrt(e3 * (e3 + 1.0))
        A1, B1 = 0.5 * (e1 + E1) / E1, 0.5 * (e1 - E1) / E1
        A2, B2 = 0.5 * (e2 + E2) / E2, 0.5 * (e2 - E2) / E2
        A3, B3 = 0.5 * (e3 + E3) / E3, 0.5 * (e3 - E3) / E3
        tot = np.zeros_like(e3)
        for s1 in (1, -1):
            p1c, m1c = (A1, B1) if s1 == 1 else (B1, A1)
            L1p, R1p = ([], [E1]) if s1 == 1 else ([E1], [])
            for s2 in (1, -1):
                p2c, m2c = (A2, B2) if s2 == 1 else (B2, A2)
                L2p, R2p = ([], [(E2, 0)]) if s2 == 1 else ([(E2, 0)], [])
                for s3s in (1, -1):
                    p3c, m3c = (A3, B3) if s3s == 1 else (B3, A3)
                    L3p, R3p = ([(E3, +1)], []) if s3s == 1 else ([], [(E3, -1)])
                    c = -1.0 * (
                        m1c * p2c * p3c + p1c * m2c * p3c + p1c * p2c * m3c
                        + p1c * m2c * m3c + m1c * p2c * m3c + m1c * m2c * p3c
                    )
                    v0 = int_z1z2_vec([e1] + L1p, R1p, [(e3, +1)] + L2p + L3p, R2p + R3p)
                    tot += c * v0
        meas = wKv * (Kv**3) * (walp_d * np.cos(alp_d) * np.sin(alp_d))[:, None] * (wk3 * k3)
        S3_H3_sh += np.sum(meas * tot)
    # In units of (4*pi*n_up/m)*(a^3/xi^2)*ln(a*/xi), slope = -(S3_H3_sh / ln(10)) * (2 / pi^2)
    B_H3_num = -(S3_H3_sh / np.log(10.0)) * (2.0 / (np.pi**2))

    print(f"  Single-polaron O(a^3) residue: D_BF(1) = {D_BF:.6f}, D_H3(1) = {D_H3:.6f}, D_tot(1) = {D_tot:.6f}")
    print(f"  Single-polaron O(a^3) log    : B_H3(1) num = {B_H3_num:+.6f} (exact +4/3 = {4.0/3.0:+.6f}), B_tot(1) = 2 - sqrt(3)/pi = {2.0 - np.sqrt(3.0)/np.pi:.6f}")
    assert abs(D_BF - 0.640343) < 1e-4
    assert abs(D_H3 - 0.366243) < 2e-4
    assert abs(D_tot - 1.006586) < 3e-4
    assert abs(B_H3_num - 4.0 / 3.0) < 2e-3

    # 4E. Exact controlled weak-to-moderate-coupling crossover branch asymmetry theorem
    # For gamma << 1 and a_dd/xi << 1, the crossover a_c^Bog ~ (3*pi/(4*sqrt(2)))^(1/4) gamma^(1/2) (a_dd/xi)^(1/4) xi
    # lies strictly inside the controlled perturbative domain (a_c/xi << 1 and a_c^2/(a_uu*xi) << 1).
    # There |F_odd^(5)/F_odd^(3)| ~ sqrt(xi/a_dd)/ln(xi/a*) >> 1, giving universal positive branch asymmetry:
    #   (|a_c^-| - a_c^+) / a_c^Bog = (3*pi*|C_5| / (8*sqrt(2))) * (a_c^Bog / xi) + O(sqrt(a_dd/xi) * (a_c^Bog/xi)).
    asym_pref = 3.0 * np.pi * abs(c5_tot) / (8.0 * np.sqrt(2.0))
    c2b = 16.0 * np.sqrt(2.0) / (3.0 * np.pi)
    c4b = 4.0 * np.sqrt(2.0) / (3.0 * np.pi)
    print(f"  Controlled perturbative crossover asymmetry prefactor: 3*pi*|C_5|/(8*sqrt(2)) = {asym_pref:.6f}")
    for gamma_t, add_t in [(0.01, 1e-4), (0.01, 1e-3), (0.05, 1e-3)]:
        disc = (c2b * add_t * gamma_t)**2 + 4.0 * c4b * add_t * (gamma_t**2)
        ab = np.sqrt((c2b * add_t * gamma_t + np.sqrt(disc)) / (2.0 * c4b))
        dF_bog = 2.0 * c2b * add_t * ab / gamma_t - 4.0 * c4b * ab**3 / gamma_t**2
        F5_ab = c5_tot * ab**5 / gamma_t**2
        a_star = max(ab, gamma_t, add_t)
        F3_ab = add_t * (ab**3 / gamma_t) * (slope_dd_exact * np.log(1.0 / a_star) + c3_fin_tot)
        asym_lin5 = 2.0 * (-F5_ab / abs(dF_bog)) / ab
        asym_as = asym_pref * ab
        print(f"    gamma={gamma_t:.2f}, a_dd/xi={add_t:.4f}: a_Bog/xi={ab:.5f}, eta={ab**2/gamma_t:.4f}, |F5/F3|={abs(F5_ab/F3_ab):6.1f}, "
              f"2*da5/a_Bog={asym_lin5:+.4f} vs asymp={asym_as:+.4f}")
        assert abs(F5_ab / F3_ab) > 30.0
        assert abs(asym_lin5 - asym_as) / asym_as < 0.06
    print("  [PASS] Module 4 verified!\n")


# ==============================================================================
# MODULE 5: FEW-BODY EFIMOV PARAMETERS & ZERO-RANGE VS FINITE-RANGE CHECK
# ==============================================================================
def run_module_5():
    print("=" * 78)
    print("MODULE 5: 1 up + 2 down Efimov Exponents, kappa_*/Lambda_3, & Zero-Range 1UU1")
    print("=" * 78)
    s0_2 = optimize.brentq(
        lambda s: (4.0 / np.sqrt(3.0)) * np.sinh(np.pi * s / 6.0) / (s * np.cosh(np.pi * s / 2.0)) - 1.0, 0.01, 2.0
    )
    s0_3 = optimize.brentq(
        lambda s: (8.0 / np.sqrt(3.0)) * np.sinh(np.pi * s / 6.0) / (s * np.cosh(np.pi * s / 2.0)) - 1.0, 0.01, 2.0
    )
    print(f"  2 resonant pairs (non-resonant dd): s_0^(2) = {s0_2:.8f}, exp(pi/s_0) = {np.exp(np.pi / s0_2):.2f}")
    print(f"  3 resonant pairs (zero-range dd)  : s_0^(3) = {s0_3:.8f}, exp(pi/s_0) = {np.exp(np.pi / s0_3):.2f}")
    assert abs(s0_2 - 0.41369733) < 1e-6
    assert abs(s0_3 - 1.00623783) < 1e-6

    def max_eig_vac(kap, L3=100.0, N=90):
        x, w = np.polynomial.legendre.leggauss(N)
        la, lb = np.log(1e-4 * kap), np.log(L3)
        p = np.exp(0.5 * (lb - la) * x + 0.5 * (lb + la))
        wp = p * 0.5 * (lb - la) * w
        meas = p**2 * wp / (2.0 * np.pi**2)
        P, Q = p[:, None], p[None, :]
        A = kap**2 + P**2 + Q**2
        r = (P * Q) / A
        Kpq = np.where(r < 1e-4, -(1.0 / A) * (1.0 + r**2 / 3.0 + r**4 / 5.0), -np.arctanh(r) / (P * Q))
        td = -4.0 * np.pi / np.sqrt(kap**2 + 0.75 * p**2)
        return float(np.max(np.linalg.eigvals(td[:, None] * Kpq * meas[None, :]).real))

    kap_star = optimize.brentq(lambda kv: max_eig_vac(kv, 100.0) - 1.0, 0.05, 1.0, xtol=1e-9)
    ratio_kL = kap_star / 100.0
    print(f"  Universal unitary Efimov calibration (a_dd=0): kappa_* / Lambda_3 = {ratio_kL:.8f} (Lambda_3 / kappa_* = {1.0/ratio_kL:.4f})")
    assert abs(ratio_kL - 0.00233048) < 1e-6

    p_pole = 2.0 / np.sqrt(3.0)
    delta = 0.3 * p_pole
    N_seg = 80
    def gl_log(a, b, n):
        xg, wg = np.polynomial.legendre.leggauss(n)
        la, lb = np.log(a), np.log(b)
        pg = np.exp(0.5 * (lb - la) * xg + 0.5 * (lb + la))
        return pg, pg * 0.5 * (lb - la) * wg
    def gl_lin(a, b, n):
        xg, wg = np.polynomial.legendre.leggauss(n)
        return 0.5 * (b - a) * xg + 0.5 * (a + b), 0.5 * (b - a) * wg
    p1, w1 = gl_log(1e-5, p_pole - delta, N_seg)
    p2, w2 = gl_lin(p_pole - delta, p_pole + delta, N_seg)
    p3, w3 = gl_log(p_pole + delta, 1e5, N_seg)
    xg = np.concatenate([p1, p2, p3])
    wx = np.concatenate([w1, w2, w3])
    X, Y = xg[:, None], xg[None, :]
    r = (X * Y) / (X**2 + Y**2)
    Kxy = np.where(r < 1e-4, -(1.0 / (X**2 + Y**2)) * (1.0 + r**2 / 3.0 + r**4 / 5.0), -np.arctanh(r) / (X * Y))
    sx = 0.5 * np.sqrt(3.0) * xg
    I_odd_1UU1 = (1.0 / (4.0 * np.pi**4)) * 2.0 * np.sum((wx * sx / (1.0 - sx**2))[:, None] * Kxy * (wx / (1.0 - sx**2))[None, :])
    c_1UU1 = 128.0 * np.pi**3 * I_odd_1UU1
    print(f"  Zero-range 1UU1 odd O(n_up a_dd^2 a |a|) coeff = {c_1UU1:+.8f}")
    assert abs(c_1UU1 - (-27.60881)) < 1e-3
    print("  [PASS] Module 5 verified!\n")
    return ratio_kL


# ==============================================================================
# MODULE 6: UNCONTROLLED PHENOMENOLOGICAL STRONG-COUPLING MODEL & SENSITIVITY AUDIT
# ==============================================================================
def make_k0(Nk=56):
    x, w = np.polynomial.legendre.leggauss(Nk)
    u = 0.5 * (x + 1.0)
    wu = 0.5 * w
    s = u**1.5
    ws = 1.5 * (u**0.5) * wu
    th = 0.5 * np.pi * s
    return 2.0 * np.tan(th), 2.0 * 0.5 * np.pi / (np.cos(th)**2) * ws


_K0_56, _WK0_56 = make_k0(56)


def Pi_tot_fast(p_arr, z_arr, dE_shift=0.0):
    p_bc, z_bc = np.broadcast_arrays(np.asarray(p_arr), np.asarray(z_arr))
    sh = p_bc.shape
    p = p_bc.ravel()[:, None]
    z = z_bc.ravel()[:, None]
    sc = np.maximum(1.0, np.maximum(np.abs(p), np.sqrt(np.abs(z))))
    k = sc * _K0_56[None, :]
    wk = sc * _WK0_56[None, :]
    ek = 0.5 * k**2
    Ek = np.sqrt(ek * (ek + 1.0))
    Wk2 = ek / Ek
    meas = (k**2 * wk) / (2.0 * np.pi**2)
    A = Ek + ek + 0.5 * p**2 + dE_shift - z
    B = k * p
    r = B / A
    small = np.abs(r) < 1e-4
    r_safe = np.where(small, 0.0, r)
    ang = np.where(
        small,
        -(1.0 / A) * (1.0 + r**2 / 3.0 + r**4 / 5.0),
        -(1.0 / (2.0 * np.where(small, 1.0, B))) * np.log((1.0 + r_safe) / (1.0 - r_safe)),
    )
    res = np.sum((Wk2 * ang + 1.0 / (2.0 * ek)) * meas, axis=-1)
    return res.reshape(sh) if sh != () else float(res[0])


def run_module_6(ratio_kL):
    print("=" * 78)
    print("MODULE 6: UNCONTROLLED Strong-Coupling Interpolation Model & Sensitivity Audit")
    print("=" * 78)

    # Precompute 3D H3 momentum grid for heuristic vertex-suppression factor S_5(a)
    xK, wK = np.polynomial.legendre.leggauss(22)
    thK = 0.25 * np.pi * (xK + 1.0)
    K_arr = np.tan(thK)
    wK_arr = 0.25 * np.pi / (np.cos(thK)**2) * wK
    alp, walp, s3, ws3 = make_alpha_k3_grids(12, 8)
    k1_l, k2_l, k3_l, wt_l = [], [], [], []
    for K, wKv in zip(K_arr, wK_arr):
        k1 = K * np.cos(alp)[:, None] * np.ones((1, len(s3)))
        k2 = K * np.sin(alp)[:, None] * np.ones((1, len(s3)))
        k3_lo = np.abs(k1 - k2)
        k3_hi = k1 + k2
        k3 = k3_lo + (k3_hi - k3_lo) * s3[None, :]
        wk3 = (k3_hi - k3_lo) * ws3[None, :]
        e1, e2, e3 = 0.5 * k1**2, 0.5 * k2**2, 0.5 * k3**2
        E1 = np.sqrt(e1 * (e1 + 1.0))
        E2 = np.sqrt(e2 * (e2 + 1.0))
        E3 = np.sqrt(e3 * (e3 + 1.0))
        out = eval_W12_exact(e1, e2, e3, E1, E2, E3, want_a5=True, want_dd=False)
        meas = wKv * (K**3) * (walp * np.cos(alp) * np.sin(alp))[:, None] * (wk3 * k3)
        k1_l.append(k1.ravel())
        k2_l.append(k2.ravel())
        k3_l.append(k3.ravel())
        wt_l.append((-meas * out["a5_H3"] / (np.pi**2)).ravel())
    K1_H3 = np.concatenate(k1_l)
    K2_H3 = np.concatenate(k2_l)
    K3_H3 = np.concatenate(k3_l)
    WT_H3 = np.concatenate(wt_l)
    C5_H3_BARE = float(np.sum(WT_H3))
    assert abs(C5_H3_BARE - (-1.8046166)) < 1e-3

    def solve_single_polaron(inv_a, a_uu, c_re_rep=2.0):
        n_up = 1.0 / (8.0 * np.pi * a_uu)
        k, wk = make_k0(72)
        ek = 0.5 * k**2
        Ek = np.sqrt(ek * (ek + 1.0))
        Wk2 = ek / Ek
        meas = k**2 * wk / (2.0 * np.pi**2)
        Pi0_bare = float(np.sum(meas * (1.0 / (2.0 * ek) - Wk2 / (Ek + ek))))

        if inv_a <= 0.0:
            xO, _ = np.polynomial.legendre.leggauss(56)
            Om_pos = np.exp(0.5 * (np.log(1e6) - np.log(1e-5)) * xO + 0.5 * (np.log(1e6) + np.log(1e-5)))
            Om_grid = np.concatenate([[0.0], Om_pos])

            def eval_Sig(Om_val, Sig_arr):
                tail = n_up / (inv_a / (4.0 * np.pi) - np.sqrt(np.maximum(Om_val, 1.0)) / (4.0 * np.pi))
                return np.where(Om_val <= Om_grid[-1], np.interp(Om_val, Om_grid, Sig_arr), tail)

            E_guess = -min(abs(n_up / (inv_a / (4.0 * np.pi) - Pi0_bare)), (4.0 * np.pi * n_up)**(2.0 / 3.0))
            Sig = E_guess / (1.0 + np.sqrt(Om_grid / (abs(E_guess) + 1e-6)))
            for _ in range(100):
                E_pol = Sig[0]
                dSig_all = eval_Sig(Om_grid[:, None] + Ek[None, :] + 0.5 * ek[None, :], Sig) - E_pol
                Pi_all = np.sum(
                    meas[None, :] * (1.0 / (2.0 * ek[None, :]) - Wk2[None, :] / (Om_grid[:, None] + Ek[None, :] + ek[None, :] + dSig_all)),
                    axis=1,
                )
                Sig_new = n_up / (inv_a / (4.0 * np.pi) - Pi_all)
                err = np.max(np.abs(Sig_new - Sig)) / (abs(Sig_new[0]) + 1e-12)
                Sig = 0.5 * Sig + 0.5 * Sig_new
                if err < 1e-11:
                    break
            E_pol = float(Sig[0])
            dSig0 = eval_Sig(Ek + 0.5 * ek, Sig) - E_pol
            den0 = Ek + ek + dSig0
            Pi_0 = float(np.sum(meas * (1.0 / (2.0 * ek) - Wk2 / den0)))
            dPi_dOm = float(np.sum(meas * Wk2 / (den0**2)))
            Z = 1.0 / (1.0 + (E_pol**2 / n_up) * dPi_dOm)
            dPi_dp2 = float(np.sum(meas * Wk2 * (0.5 / (den0**2) - (k**2) / (3.0 * den0**3))))
            m_star = 1.0 / (Z * (1.0 + 2.0 * (E_pol**2 / n_up) * dPi_dp2))
            dE_sc = 0.0 if abs(Pi_0 - Pi0_bare) < 1e-12 else optimize.brentq(
                lambda dE: float(np.sum(meas * (1.0 / (2.0 * ek) - Wk2 / (Ek + ek + dE)))) - Pi_0,
                0.0, max(50.0, 10.0 * abs(E_pol)), xtol=1e-12,
            )

            def T_ud(p_arr, z_arr):
                return 1.0 / (inv_a / (4.0 * np.pi) - Pi_tot_fast(p_arr, z_arr, dE_shift=dE_sc))

            return {
                "E_pol": E_pol, "Z": Z, "m_star": m_star, "dE_sc": dE_sc,
                "T0": E_pol / n_up, "a_eff": E_pol / (4.0 * np.pi * n_up),
                "T_ud": T_ud, "n_up": n_up, "branch": "attractive",
            }
        else:
            a_pos = 1.0 / inv_a
            r_e = c_re_rep * a_pos
            E_pol = float(n_up / (inv_a / (4.0 * np.pi) - Pi0_bare))
            dPi_dOm = float(np.sum(meas * Wk2 / ((Ek + ek)**2)))
            Z = 1.0 / (1.0 + (E_pol**2 / n_up) * max(dPi_dOm - r_e / (8.0 * np.pi), 0.0))
            dPi_dp2 = float(np.sum(meas * Wk2 * (0.5 / ((Ek + ek)**2) - (k**2) / (3.0 * (Ek + ek)**3))))
            m_star = 1.0 / (Z * (1.0 + 2.0 * (E_pol**2 / n_up) * (dPi_dp2 - r_e / (32.0 * np.pi))))

            def T_ud(p_arr, z_arr):
                p_a = np.asarray(p_arr)
                z_a = np.asarray(z_arr)
                return 1.0 / (
                    inv_a / (4.0 * np.pi) - Pi_tot_fast(p_a, z_a, dE_shift=0.0)
                    + (r_e / (8.0 * np.pi)) * (0.25 * p_a**2 - z_a)
                )

            return {
                "E_pol": E_pol, "Z": Z, "m_star": m_star, "dE_sc": 0.0,
                "T0": E_pol / n_up, "a_eff": E_pol / (4.0 * np.pi * n_up),
                "T_ud": T_ud, "n_up": n_up, "branch": "repulsive",
            }

    def compute_S5(pol, z_mode=("scale", 1.0)):
        T0, Z = pol["T0"], pol["Z"]
        k_tab = np.concatenate([[0.0], np.exp(np.linspace(np.log(1e-4), np.log(5e3), 140))])
        r_tab = np.real(pol["T_ud"](k_tab, -0.5 * k_tab**2)) / T0
        r1 = np.interp(K1_H3, k_tab, r_tab)
        r2 = np.interp(K2_H3, k_tab, r_tab)
        r3 = np.interp(K3_H3, k_tab, r_tab)
        if z_mode[0] == "scale":
            cz = z_mode[1]
            z1 = 1.0 / (1.0 + (1.0 / Z - 1.0) / (1.0 + K1_H3**2 / cz))
            z2 = 1.0 / (1.0 + (1.0 / Z - 1.0) / (1.0 + K2_H3**2 / cz))
            z3 = 1.0 / (1.0 + (1.0 / Z - 1.0) / (1.0 + K3_H3**2 / cz))
        elif z_mode[0] == "bare":
            z1 = z2 = z3 = 1.0
        elif z_mode[0] == "constZ":
            z1 = z2 = z3 = Z
        else:
            raise ValueError(f"Unknown z_mode {z_mode}")
        return (Z**2) * (float(np.sum(WT_H3 * r1 * r2 * r3 * z1 * z2 * z3)) / C5_H3_BARE)

    def compute_ch123_LS(
        a_uu, pol, Nk=44, NW=32,
        cut_b_mode=("scale", 1.0), cut2_mode=("scale", 1.0), z_mode=("scale", 1.0),
        need_LS=True
    ):
        n_up, Z, m_star, T0, a_eff = pol["n_up"], pol["Z"], pol["m_star"], pol["T0"], pol["a_eff"]
        g0 = 4.0 * np.pi
        F_dir_a_per_add = g0 * (2.0 - Z**2)

        k_b, wk_b = make_k0(60)
        ek_b = 0.5 * k_b**2
        Ek_b = np.sqrt(ek_b * (ek_b + 1.0))
        meas_kb = k_b**2 * wk_b / (2.0 * np.pi**2)
        xW, wW = np.polynomial.legendre.leggauss(28)
        uW = 0.5 * (xW + 1.0)
        sW = uW**1.5
        wsW = 1.5 * (uW**0.5) * 0.5 * wW
        thW = 0.5 * np.pi * sW
        scWb = np.sqrt(ek_b * Ek_b)
        Wb = scWb[:, None] * np.tan(thW)[None, :]
        dWb = 2.0 * scWb[:, None] * (0.5 * np.pi / (np.cos(thW)**2) * wsW)[None, :] / (2.0 * np.pi)
        if cut_b_mode[0] == "scale":
            cb_s = cut_b_mode[1]
            cut_b = 1.0 / (1.0 + (ek_b[:, None] + Wb) / cb_s)
            Gd_b = 1.0 / (-1j * Wb * (1.0 + (1.0 / Z - 1.0) * cut_b) + ek_b[:, None] * (1.0 + (1.0 / (Z * m_star) - 1.0) * cut_b))
        elif cut_b_mode[0] == "bare":
            Gd_b = 1.0 / (-1j * Wb + ek_b[:, None])
        elif cut_b_mode[0] == "qp":
            Gd_b = 1.0 / (-1j * Wb / Z + ek_b[:, None] / (Z * m_star))
        elif cut_b_mode[0] == "Tmat":
            Kb = k_b[:, None] * np.ones((1, len(xW)))
            Tb_kW = pol["T_ud"](Kb, 1j * Wb)
            Gd_b = 1.0 / (-1j * Wb + ek_b[:, None] + n_up * Tb_kW - pol["E_pol"])
        else:
            raise ValueError(f"Unknown cut_b_mode {cut_b_mode}")
        I_freq_b = np.sum(dWb * (2.0 * ek_b[:, None] / (Wb**2 + Ek_b[:, None]**2)) * (np.abs(Gd_b)**2), axis=1)
        td_kb = np.real(pol["T_ud"](k_b, -ek_b))
        F_dir_b_per_add = float(2.0 * g0 * (Z**2) * n_up * np.sum(meas_kb * I_freq_b * T0 * td_kb))

        k2, wk2 = make_k0(Nk)
        ek2 = 0.5 * k2**2
        Ek2 = np.sqrt(ek2 * (ek2 + 1.0))
        meas_k2 = k2**2 * wk2 / (2.0 * np.pi**2)
        xW2, wW2 = np.polynomial.legendre.leggauss(NW)
        uW2 = 0.5 * (xW2 + 1.0)
        sW2 = uW2**1.5
        wsW2 = 1.5 * (uW2**0.5) * 0.5 * wW2
        thW2 = 0.5 * np.pi * sW2
        scW2 = np.sqrt(ek2 * Ek2)
        W2 = scW2[:, None] * np.tan(thW2)[None, :]
        dW2 = 2.0 * scW2[:, None] * (0.5 * np.pi / (np.cos(thW2)**2) * wsW2)[None, :] / (2.0 * np.pi)
        K2 = k2[:, None] * np.ones((1, NW))
        EK2 = Ek2[:, None] * np.ones((1, NW))
        eK2 = ek2[:, None] * np.ones((1, NW))
        chi2 = -2.0 * n_up * eK2 / (W2**2 + EK2**2)
        T_kW = pol["T_ud"](K2, 1j * W2)
        if pol["branch"] == "attractive":
            Gp2 = 1.0 / (-1j * W2 + eK2 + n_up * T_kW - pol["E_pol"])
        else:
            if cut2_mode[0] == "scale":
                c2_s = cut2_mode[1]
                cut2 = 1.0 / (1.0 + (eK2 + W2) / c2_s)
                Gp2 = 1.0 / (-1j * W2 * (1.0 + (1.0 / Z - 1.0) * cut2) + eK2 * (1.0 + (1.0 / (Z * m_star) - 1.0) * cut2))
            elif cut2_mode[0] == "bare":
                Gp2 = 1.0 / (-1j * W2 + eK2)
            elif cut2_mode[0] == "qp":
                Gp2 = 1.0 / (-1j * W2 / Z + eK2 / (Z * m_star))
            elif cut2_mode[0] == "Tmat":
                Gp2 = 1.0 / (-1j * W2 + eK2 + n_up * T_kW - pol["E_pol"])
            else:
                raise ValueError(f"Unknown cut2_mode {cut2_mode}")
        F_2ph = float(-0.5 * (Z**2) * np.sum(meas_k2[:, None] * dW2 * (chi2**2) * (T0**2) * (np.abs(T_kW)**2) * (2.0 * np.real(Gp2))**2))

        C5_res = -3.81917776 - (-3.05034465)
        S5 = compute_S5(pol, z_mode=z_mode)
        dF_nonlin = float(g0 * C5_res * (a_eff**5 / (a_uu**2)) * S5)

        lambda_LS0 = np.nan
        if need_LS:
            N_ls = 40
            k_ls, wk_ls = make_k0(N_ls)
            ek_ls = 0.5 * k_ls**2
            meas_ls = k_ls**2 * wk_ls / (2.0 * np.pi**2)
            q_tab = np.concatenate([[0.0], make_k0(60)[0]])
            T_qtab = np.real(pol["T_ud"](q_tab, -0.5 * q_tab**2))
            xg, wg = np.polynomial.legendre.leggauss(16)
            u_a = 0.5 * (xg + 1.0)
            t_a = -1.0 + 2.0 * u_a**2
            wt_a = 2.0 * u_a * 0.5 * wg
            P_ls, Q_ls = k_ls[:, None], k_ls[None, :]
            eP_ls, eQ_ls = ek_ls[:, None], ek_ls[None, :]
            Vs = np.zeros((N_ls, N_ls))
            for m in range(len(t_a)):
                qv = np.sqrt(np.maximum(P_ls**2 + Q_ls**2 - 2.0 * P_ls * Q_ls * t_a[m], 1e-30))
                eqv = 0.5 * qv**2
                Eqv = np.sqrt(eqv * (eqv + 1.0))
                Vs += wt_a[m] * (-2.0 * n_up * (eqv / Eqv) / (Eqv + (eP_ls + eQ_ls) / m_star)) * T0 * np.interp(qv, q_tab, T_qtab)
            K_LS = -(Z**2) * Vs * (m_star / (2.0 * ek_ls))[None, :] * meas_ls[None, :]
            eigs_ls = np.linalg.eigvals(K_LS)
            lambda_LS0 = float(np.max(eigs_ls[np.abs(eigs_ls.imag) < 1e-5].real))

        return {
            "F_dir_a_per_add": F_dir_a_per_add,
            "F_dir_b_per_add": F_dir_b_per_add,
            "F_dir_per_add": F_dir_a_per_add + F_dir_b_per_add,
            "F_2ph": F_2ph, "dF_nonlin": dF_nonlin, "S5": S5, "lambda_LS0": lambda_LS0,
        }

    def precompute_faddeev_grid(Lambda_3, N=100):
        x, w = np.polynomial.legendre.leggauss(N)
        la, lb = np.log(1e-4), np.log(Lambda_3)
        p = np.exp(0.5 * (lb - la) * x + 0.5 * (lb + la))
        wp = p * 0.5 * (lb - la) * w
        meas = p**2 * wp / (2.0 * np.pi**2)
        ep = 0.5 * p**2
        Ep = np.sqrt(ep * (ep + 1.0))
        Wp2 = ep / Ep
        s1 = np.sqrt(Ep + 0.25 * p**2)
        P, Q = p[:, None], p[None, :]
        A = Ep[:, None] + ep[:, None] + Q**2
        B = P * Q
        r = B / A
        K_1d = np.where(r < 1e-4, -(1.0 / A) * (1.0 + r**2 / 3.0 + r**4 / 5.0), -np.arctanh(r) / np.where(r < 1e-4, 1.0, B))
        K_d1 = K_1d.T
        xg, wg = np.polynomial.legendre.leggauss(18)
        u = 0.5 * (xg + 1.0)
        t = -1.0 + 2.0 * u**2
        wt = 2.0 * u * 0.5 * wg
        K_dd = np.zeros((N, N))
        for m in range(len(t)):
            k2 = np.maximum(P**2 + Q**2 + 2.0 * P * Q * t[m], 1e-30)
            ek = 0.5 * k2
            Ek = np.sqrt(ek * (ek + 1.0))
            K_dd += wt[m] * (-(ek / Ek) / (Ek + ep[:, None] + ep[None, :]))
        return {"p": p, "meas": meas, "ep": ep, "Ep": Ep, "Wp2": Wp2, "s1": s1, "K_1d": K_1d, "K_d1": K_d1, "K_dd": K_dd}

    def solve_ch4(a_dd, pol, fg, c_re_dd=2.0, need_eig=True):
        p, meas, ep, Ep, Wp2, s1 = fg["p"], fg["meas"], fg["ep"], fg["Ep"], fg["Wp2"], fg["s1"]
        K_1d, K_d1, K_dd = fg["K_1d"], fg["K_d1"], fg["K_dd"]
        N = len(p)
        g0 = 4.0 * np.pi
        n_up, Z = pol["n_up"], pol["Z"]
        if a_dd == 0.0:
            t1 = np.zeros(N)
            t1_0 = 0.0
        else:
            t1 = g0 / (1.0 / a_dd - s1 + 0.5 * (c_re_dd * a_dd) * s1**2)
            t1_0 = g0 * a_dd
        t1_tilde = Wp2 * t1
        td = np.real(pol["T_ud"](p, -ep))
        td_0 = float(pol["T0"])
        K_10 = -1.0 / (Ep + ep)
        K_d0_1 = -1.0 / (2.0 * ep)
        K_d0_d = -Wp2 / (Ep + ep)
        M = np.eye(2 * N)
        M[:N, N:] = -2.0 * t1_tilde[:, None] * (K_1d * meas[None, :])
        M[N:, :N] = -td[:, None] * (K_d1 * meas[None, :])
        M[N:, N:] += -td[:, None] * (K_dd * meas[None, :])
        eig_3bd = np.nan
        if need_eig:
            eigs = np.linalg.eigvals(np.eye(2 * N) - M)
            re = eigs[np.abs(eigs.imag) < 1e-4].real
            pos_eigs = re[re > 0]
            eig_3bd = float(np.max(pos_eigs)) if len(pos_eigs) > 0 else 0.0
        rhs = np.zeros(2 * N)
        rhs[:N] = 2.0 * t1_tilde * K_10 * td_0
        rhs[N:] = td * (K_d0_1 * t1_0 + K_d0_d * td_0)
        sol = np.linalg.solve(M, rhs)
        F1, Fd = sol[:N], sol[N:]
        T_conn = t1_0 * 2.0 * np.sum(meas * K_d0_1 * Fd) + 2.0 * td_0 * np.sum(meas * (K_10 * F1 + K_d0_d * Fd))
        sub = (
            2.0 * (t1_0**2) * td_0 * np.sum(meas * K_d0_1**2)
            + 2.0 * (td_0**3) * np.sum(meas * K_d0_d**2)
            + 4.0 * t1_0 * (td_0**2) * np.sum(meas * Wp2 * K_10**2)
            + 4.0 * t1_0 * td_0 * np.sum(meas * K_d0_1 * K_d0_d * td)
        )
        return {"dF_3bd": float(n_up * (Z**2) * (T_conn - sub)), "eig_3bd": eig_3bd}

    # 6A. Weak-coupling reduction invariance across ALL interpolating-factor variants
    a_uu = 0.05
    g0 = 4.0 * np.pi
    g_uu = g0 * a_uu
    a_wc = 0.004
    pol_wm = solve_single_polaron(-1.0 / a_wc, a_uu)
    pol_wp = solve_single_polaron(+1.0 / a_wc, a_uu)
    print(f"  6A. Weak-coupling invariance check (a = +/- {a_wc}, gamma = {a_uu}):")
    for lbl, cbm, c2m, zm in [
        ("baseline (c_b=1, c_2=1, c_z=1)", ("scale", 1.0), ("scale", 1.0), ("scale", 1.0)),
        ("reviewer (c_b=4, c_2=4, c_z=1)", ("scale", 4.0), ("scale", 4.0), ("scale", 1.0)),
        ("scale_lo (c_b=.25, c_2=.25, c_z=.25)", ("scale", 0.25), ("scale", 0.25), ("scale", 0.25)),
        ("scale_hi (c_b=4, c_2=4, c_z=4)", ("scale", 4.0), ("scale", 4.0), ("scale", 4.0)),
        ("T-matrix G_T + z_i=Z", ("Tmat", 0), ("Tmat", 0), ("constZ", 0)),
    ]:
        cb_wm = compute_ch123_LS(a_uu, pol_wm, Nk=48, NW=36, cut_b_mode=cbm, cut2_mode=c2m, z_mode=zm, need_LS=False)
        cb_wp = compute_ch123_LS(a_uu, pol_wp, Nk=48, NW=36, cut_b_mode=cbm, cut2_mode=c2m, z_mode=zm, need_LS=False)
        c_dir_wc = (0.5 * (cb_wp["F_dir_per_add"] + cb_wm["F_dir_per_add"]) - g0) / (g0 * a_wc**2 / a_uu)
        c_2ph_wc = 0.5 * (cb_wp["F_2ph"] + cb_wm["F_2ph"]) / (g0 * a_wc**4 / a_uu**2)
        c_a5_wc = 0.5 * ((cb_wp["F_2ph"] + cb_wp["dF_nonlin"]) - (cb_wm["F_2ph"] + cb_wm["dF_nonlin"])) / (g0 * a_wc**5 / a_uu**2)
        print(f"    {lbl:36s}: Ch1={c_dir_wc:+.5f}, Ch2={c_2ph_wc:+.5f}, Ch2+3={c_a5_wc:+.4f}")
        assert abs(c_dir_wc - 16.0 * np.sqrt(2.0) / (3.0 * np.pi)) < 6e-3
        assert abs(c_2ph_wc - (-4.0 * np.sqrt(2.0) / (3.0 * np.pi))) < 5e-3
        assert abs(c_a5_wc - (-3.819178)) < 0.08

    # 6B. Baseline uncontrolled model tables (gamma = 0.05, Lambda_3*xi = 50 -> kappa_* xi = 0.1165)
    Lambda_ref = 50.0
    kappa_ref = ratio_kL * Lambda_ref
    fg_ref = precompute_faddeev_grid(Lambda_ref, N=100)
    a_scan = [-0.10, -0.20, -0.35, -0.50, -1.00, -1e9, +0.10, +0.15, +0.20, +0.25]
    pol_c, cb_c, dN_c = {}, {}, {}
    eps_fd = 1e-3
    for av in a_scan:
        inv_a = 0.0 if abs(av) > 1e6 else 1.0 / av
        pol = solve_single_polaron(inv_a, a_uu)
        pol_c[av] = pol
        cb_c[av] = compute_ch123_LS(a_uu, pol)
        sf_p, sf_m = np.sqrt(1.0 + eps_fd), np.sqrt(1.0 - eps_fd)
        Ep_p = (1.0 + eps_fd) * solve_single_polaron(inv_a / sf_p, a_uu * sf_p)["E_pol"]
        Ep_m = (1.0 - eps_fd) * solve_single_polaron(inv_a / sf_m, a_uu * sf_m)["E_pol"]
        dN_c[av] = -2.0 * (Ep_p - Ep_m) / (2.0 * eps_fd)

    print(f"\n  6B. Baseline phenomenological model (c_b=c_2=c_z=1, a_uu/xi={a_uu}, kappa_* xi={kappa_ref:.4f}):")
    print(f"  {'a/xi':>7s} | {'E_pol':>8s} {'Z':>6s} {'m*':>6s} {'S5':>6s} {'lLS0':>6s} | {'Delta_N':>8s} | {'F_2ph':>8s} {'dF_nl':>7s}")
    for av in a_scan:
        p, cb, dN = pol_c[av], cb_c[av], dN_c[av]
        lbl = "   -inf" if av < -1e6 else f"{av:+7.2f}"
        print(f"  {lbl:>7s} | {p['E_pol']:+8.4f} {p['Z']:6.4f} {p['m_star']:6.4f} {cb['S5']:6.4f} {cb['lambda_LS0']:6.4f} | "
              f"{dN:+8.4f} | {cb['F_2ph']:+8.4f} {cb['dF_nonlin']:+7.4f}")
        assert p["Z"] > 0.50 and cb["lambda_LS0"] < 0.85

    for a_dd in [0.10, 0.30, 0.50]:
        g_dd = g0 * a_dd
        print(f"\n  Baseline model table at a_dd/xi = {a_dd:.2f} (UNCONTROLLED estimate):")
        print(f"  {'a/xi':>7s} | {'F_dir/gdd':>9s} {'F_2ph/gdd':>9s} {'dFnl/gdd':>8s} {'dF3b/gdd':>8s} | {'F_tot/gdd':>9s} {'F_mu/gdd':>9s}")
        for av in a_scan:
            pol, cb = pol_c[av], cb_c[av]
            F_dir = a_dd * cb["F_dir_per_add"]
            c4 = solve_ch4(a_dd, pol, fg_ref, need_eig=False)
            F_tot = F_dir + cb["F_2ph"] + cb["dF_nonlin"] + c4["dF_3bd"]
            F_mu = F_tot - g_uu * (dN_c[av]**2)
            lbl = "   -inf" if av < -1e6 else f"{av:+7.2f}"
            print(f"  {lbl:>7s} | {F_dir/g_dd:+9.4f} {cb['F_2ph']/g_dd:+9.4f} {cb['dF_nonlin']/g_dd:+8.4f} {c4['dF_3bd']/g_dd:+8.4f} | "
                  f"{F_tot/g_dd:+9.4f} {F_mu/g_dd:+9.4f}")

    # 6C. Explicit Reviewer Request 2 sensitivity audit at gamma = 0.10, a_dd/xi = 0.50, 1/a = 0
    print("\n  6C. Regulator sensitivity audit at gamma = 0.10, a_dd/xi = 0.50, 1/a = 0 (Reviewer Request 2):")
    pol_g10 = solve_single_polaron(0.0, 0.10)
    c4_g10 = solve_ch4(0.50, pol_g10, fg_ref, need_eig=False)["dF_3bd"]
    g_dd_05 = g0 * 0.50
    def eval_g10_05(cbm, c2m, zm):
        cb = compute_ch123_LS(0.10, pol_g10, Nk=40, NW=28, cut_b_mode=cbm, cut2_mode=c2m, z_mode=zm, need_LS=False)
        F_tot = 0.50 * cb["F_dir_per_add"] + cb["F_2ph"] + cb["dF_nonlin"] + c4_g10
        return F_tot / g_dd_05, (0.50 * cb["F_dir_per_add"]) / g_dd_05, cb["dF_nonlin"] / g_dd_05

    F_base, _, _ = eval_g10_05(("scale", 1.0), ("scale", 1.0), ("scale", 1.0))
    F_rev, _, _ = eval_g10_05(("scale", 4.0), ("scale", 4.0), ("scale", 1.0))
    print(f"    Baseline (c_b=1, c_z=1)    : F(1/a=0)/g_dd = {F_base:+.4f}")
    print(f"    Reviewer test (c_b=4, c_z=1): F(1/a=0)/g_dd = {F_rev:+.4f}  (reproduces +0.126 -> +0.004!)")
    assert abs(F_base - 0.1263) < 1e-3
    assert abs(F_rev - 0.0043) < 1e-3

    band_4x = []
    for cb_s in [0.25, 1.0, 4.0]:
        for cz_s in [0.25, 1.0, 4.0]:
            fv, fd, fn = eval_g10_05(("scale", cb_s), ("scale", cb_s), ("scale", cz_s))
            band_4x.append(fv)
    F_tm_z1, _, _ = eval_g10_05(("Tmat", 0), ("Tmat", 0), ("bare", 0))
    F_tm_zZ, _, _ = eval_g10_05(("Tmat", 0), ("Tmat", 0), ("constZ", 0))
    F_bare_z1, _, _ = eval_g10_05(("bare", 0), ("bare", 0), ("bare", 0))
    F_qp_zZ, _, _ = eval_g10_05(("qp", 0), ("qp", 0), ("constZ", 0))
    print(f"    Factor-of-4 scale band (c_b, c_z in [0.25, 4]) : [{min(band_4x):+.4f}, {max(band_4x):+.4f}]  (SIGN REVERSES!)")
    print(f"    Self-cons G_T (no cut_b), z_i in [Z, 1]        : [{F_tm_zZ:+.4f}, {F_tm_z1:+.4f}]  (SIGN REVERSES!)")
    print(f"    Extreme bare/qp envelope (G_b in [qp, bare])   : [{F_qp_zZ:+.4f}, {F_bare_z1:+.4f}]")
    assert min(band_4x) < 0.0 < max(band_4x)
    assert F_tm_zZ < 0.0 < F_tm_z1
    # Also report c_re_dd effective-range sensitivity of Ch4 at this point:
    dF3_re05 = solve_ch4(0.50, pol_g10, fg_ref, c_re_dd=0.5, need_eig=False)["dF_3bd"] / g_dd_05
    dF3_re40 = solve_ch4(0.50, pol_g10, fg_ref, c_re_dd=4.0, need_eig=False)["dF_3bd"] / g_dd_05
    print(f"    Ch4 effective-range sensitivity (c_re_dd in [0.5, 4.0]): dF_3bd/g_dd in [{dF3_re40:+.4f}, {dF3_re05:+.4f}]")

    # 6D. Crossover loci F(a_c) = 0 with regulator sensitivity bands at gamma = 0.05
    def eval_F_tot_var(inv_a, a_dd, cbm=("scale", 1.0), c2m=("scale", 1.0), zm=("scale", 1.0)):
        pol = solve_single_polaron(inv_a, a_uu)
        cb = compute_ch123_LS(a_uu, pol, Nk=40, NW=28, cut_b_mode=cbm, cut2_mode=c2m, z_mode=zm, need_LS=False)
        c4 = solve_ch4(a_dd, pol, fg_ref, need_eig=False)
        return a_dd * cb["F_dir_per_add"] + cb["F_2ph"] + cb["dF_nonlin"] + c4["dF_3bd"]

    print(f"\n  6D. Model crossover loci F(a_c) = 0 with factor-of-4 scale bands [c in (0.25, 4)] at gamma = {a_uu}:")
    print(f"  {'a_dd/xi':>7s} | {'a_c^- base [4x band]':>24s} | {'a_c^+ base [4x band]':>24s} | {'|a_c^-/a_c^+| [4x band]':>24s} | {'|a_c^Bog|':>9s}")
    c2b = 16.0 * np.sqrt(2.0) / (3.0 * np.pi)
    c4b = 4.0 * np.sqrt(2.0) / (3.0 * np.pi)
    for a_dd in [0.05, 0.10, 0.20, 0.30, 0.50]:
        disc = (c2b * a_dd * a_uu)**2 + 4.0 * c4b * a_dd * (a_uu**2)
        a_bog = np.sqrt((c2b * a_dd * a_uu + np.sqrt(disc)) / (2.0 * c4b))
        ac_m_base = 1.0 / optimize.brentq(lambda ia: eval_F_tot_var(ia, a_dd), -20.0, 0.0, xtol=1e-3)
        ac_p_base = 1.0 / optimize.brentq(lambda ia: eval_F_tot_var(ia, a_dd), 3.8, 20.0, xtol=1e-3)
        ac_m_lo = 1.0 / optimize.brentq(lambda ia: eval_F_tot_var(ia, a_dd, ("scale", 4.0), ("scale", 4.0), ("scale", 4.0)), -20.0, 0.0, xtol=1e-3)
        ac_p_lo = 1.0 / optimize.brentq(lambda ia: eval_F_tot_var(ia, a_dd, ("scale", 4.0), ("scale", 4.0), ("scale", 4.0)), 3.8, 20.0, xtol=1e-3)
        ac_m_hi = 1.0 / optimize.brentq(lambda ia: eval_F_tot_var(ia, a_dd, ("scale", 0.25), ("scale", 0.25), ("scale", 0.25)), -20.0, 0.0, xtol=1e-3)
        ac_p_hi = 1.0 / optimize.brentq(lambda ia: eval_F_tot_var(ia, a_dd, ("scale", 0.25), ("scale", 0.25), ("scale", 0.25)), 3.8, 20.0, xtol=1e-3)
        r_base = abs(ac_m_base / ac_p_base)
        r_min = min(abs(ac_m_lo / ac_p_lo), abs(ac_m_hi / ac_p_hi))
        r_max = max(abs(ac_m_lo / ac_p_lo), abs(ac_m_hi / ac_p_hi))
        print(f"  {a_dd:7.2f} | {ac_m_base:+7.4f} [{ac_m_hi:+7.4f},{ac_m_lo:+7.4f}] | "
              f"{ac_p_base:+7.4f} [{ac_p_hi:+7.4f},{ac_p_lo:+7.4f}] | "
              f"{r_base:6.2f} [{r_min:5.2f}, {r_max:5.2f}]       | {a_bog:9.4f}")
        assert abs(ac_m_lo) > a_bog > ac_p_lo

    # Repulsive-branch regulator & effective-range audit at a/xi = +0.20, gamma = 0.05, a_dd = 0.10
    pol_p20 = pol_c[+0.20]
    c4_p20 = solve_ch4(0.10, pol_p20, fg_ref, need_eig=False)["dF_3bd"]
    g_dd_01 = g0 * 0.10
    def eval_p20(cbm, c2m, zm):
        cb = compute_ch123_LS(0.05, pol_p20, Nk=40, NW=28, cut_b_mode=cbm, cut2_mode=c2m, z_mode=zm, need_LS=False)
        return (0.10 * cb["F_dir_per_add"] + cb["F_2ph"] + cb["dF_nonlin"] + c4_p20) / g_dd_01
    Fp20_base = eval_p20(("scale", 1.0), ("scale", 1.0), ("scale", 1.0))
    Fp20_rev = eval_p20(("scale", 4.0), ("scale", 4.0), ("scale", 1.0))
    Fp20_bare = eval_p20(("bare", 0), ("bare", 0), ("bare", 0))
    Fp20_qp = eval_p20(("qp", 0), ("qp", 0), ("constZ", 0))
    Fp20_tm = eval_p20(("Tmat", 0), ("Tmat", 0), ("scale", 1.0))
    print(f"  Repulsive-branch sensitivity (a/xi=+0.20, gamma=0.05, a_dd=0.10): base={Fp20_base:+.4f}, "
          f"rev(4,4,1)={Fp20_rev:+.4f}, Tmat={Fp20_tm:+.4f}, env=[{Fp20_bare:+.4f}, {Fp20_qp:+.4f}]")

    # 6E. Efimov 3-body parameter kappa_* resonance crossing at unitarity (1/a = 0)
    pol_u, cb_u = pol_c[-1e9], cb_c[-1e9]
    print("\n  6E. Efimov three-body parameter kappa_* resonance scan at unitarity (1/a = 0, a_uu/xi = 0.05):")
    for a_dd_e, L_list in [
        (0.0, [50.0, 500.0, 800.0, 900.0, 2000.0, 10000.0]),
        (0.10, [50.0, 500.0, 5000.0, 50000.0, 100000.0]),
    ]:
        base_u = a_dd_e * cb_u["F_dir_per_add"] + cb_u["F_2ph"] + cb_u["dF_nonlin"]
        print(f"    [a_dd/xi = {a_dd_e:.2f}, baseline F_dir+F_2ph+dF_nl = {base_u:+.4f}]")
        vals_res = []
        for L3 in L_list:
            fg_L = precompute_faddeev_grid(L3, N=100)
            c4_u = solve_ch4(a_dd_e, pol_u, fg_L, need_eig=True)
            vals_res.append((L3, ratio_kL * L3, c4_u["eig_3bd"], c4_u["dF_3bd"], base_u + c4_u["dF_3bd"]))
            print(f"      Lam3={L3:8.1f}, kappa_* xi={ratio_kL*L3:8.4f}, eig_3bd={c4_u['eig_3bd']:.5f}, dF_3bd={c4_u['dF_3bd']:+9.4f}, F_tot={base_u + c4_u['dF_3bd']:+9.4f}")
        if a_dd_e == 0.0:
            assert vals_res[2][2] < 1.0 < vals_res[3][2]
            assert vals_res[2][4] < -100.0 and vals_res[3][4] > 0.0
        else:
            assert vals_res[0][2] < 0.01 and vals_res[3][2] < 1.0 < vals_res[4][2]
    print("  [PASS] Module 6 verified!\n")


if __name__ == "__main__":
    run_module_1()
    run_module_2()
    run_module_3()
    run_module_4()
    ratio_kL = run_module_5()
    run_module_6(ratio_kL)
    print("=" * 78)
    print(f"ALL 6 VERIFICATION MODULES PASSED! Total runtime: {time.time() - T_START:.2f}s")
    print("=" * 78)
