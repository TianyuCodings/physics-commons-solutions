#!/usr/bin/env python3
"""
Standalone verification script for Physics Commons PC-8941 (PC-008941, revised):
Static critical scaling with massless up and down quarks and a physical strange quark.

Uses only Python 3 standard library, numpy, and scipy; performs no network access.
Reproduces every quantitative number reported in SOLUTION.md and CHANGES.md:
  Sec. 1: 6-loop MZM (hep-ph/0307036, arXiv:1309.5446) & 5-loop 3D MSbar (arXiv:1309.5446)
          conformal-Borel and Pade-Borel audit of the putative U(2)xU(2)/U(2) fixed point,
          including verification of the Eq. (A1) sign typo in arXiv:1309.5446.
  Sec. 2: Universal critical exponents across 7 candidate classes, U_A(1)-breaking RG
          crossover exponents (Conformal Bootstrap arXiv:1407.6195 vs RG cond-mat/0408130),
          exact parametric crossover law, and explicitly labeled illustrative kappa_A
          sensitivity benchmarks.
  Sec. 3: Widom-Griffiths magnetic EOS (arXiv:2304.01710) and multi-dataset lattice audit:
          - Full side-by-side comparison of Pure Leading, Form A (analytic H^3), Form B
            (multiplicative Wegner CTS), Form B' (differentiated CTS proxy), Combined A+B,
            and external Tc-prior (arXiv:2609.36010) fits on arXiv:2602.23118 Table I for
            published WG classes (Z(2), O(2), O(4)), plus form-dependent 1/delta profile
            likelihood shifts under both O(2) and O(4) WG shapes.
          - Explicit shape-sensitivity audit showing why fixed-shape U(2)xU(2) fits on
            arXiv:2602.23118 Table I are withdrawn (chi2/5 spans ~1.7 to >32 across
            admissible Goldstone WG shapes; O(4) WG shape gives chi2/5 = 6.12-6.19).
          - Shape-independent comparisons on arXiv:2602.23118 slope ratios,
            arXiv:2403.09390 Table III, and arXiv:2105.09842 Table 3.
  Sec. 4: Staggered O(4)->O(2) taste-breaking RG crossover law (arXiv:2112.03783, 1108.0491),
          normalization-independent scaling ratios, and explicitly labeled illustrative
          HISQ N_tau benchmarks (calibrated to arXiv:1903.04801) across Xi_max/c_taste.
  Sec. 5: FSS amplification on M = M_l - H*chi_l (arXiv:2610.10350, 2403.09390),
          three-mass intersection leverage + H^3/CTS bias, and fixed-shape vs
          shape-agnostic multi-temperature Fisher Cramer-Rao bounds.
"""

import os
os.environ.setdefault("OMP_NUM_THREADS", "2")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "2")
os.environ.setdefault("MKL_NUM_THREADS", "2")

import math
import time
import numpy as np
from scipy.optimize import minimize, minimize_scalar, root
from scipy.special import zeta
from scipy.stats import chi2

# =============================================================================
# EMBEDDED PUBLISHED PERTURBATIVE SERIES COEFFICIENTS (VERIFIED AGAINST .TEX)
# =============================================================================

MZM_BETA_U = {
    (1, 0): -1.0,
    (2, 0): 1.0,
    (1, 1): 1.0,
    (0, 2): 0.375,
    (3, 0): -0.29976851851851855,
    (2, 1): -0.46296296296296297,
    (1, 2): -0.32060185185185186,
    (0, 3): -0.125,
    (4, 0): 0.17712299083398436,
    (3, 1): 0.42536889873046874,
    (2, 2): 0.5007063588203124,
    (1, 3): 0.32552028734375,
    (0, 4): 0.07826081637207032,
    (5, 0): -0.13527189464370115,
    (4, 1): -0.41921110450195315,
    (3, 2): -0.6421470636865234,
    (2, 3): -0.5812050964267579,
    (1, 4): -0.27523385131103517,
    (0, 5): -0.05051932325683593,
    (6, 0): 0.12205298295512697,
    (5, 1): 0.4751536238198241,
    (4, 2): 0.9274211331158447,
    (3, 3): 1.1061046511718748,
    (2, 4): 0.7843800495469483,
    (1, 5): 0.2992868017431641,
    (0, 6): 0.047429969941711426,
    (7, 0): -0.12675118077354736,
    (6, 1): -0.5877745938675537,
    (5, 2): -1.3717189652496338,
    (4, 3): -2.0028996615280152,
    (3, 4): -1.8636612406182864,
    (2, 5): -1.0651522117326657,
    (1, 6): -0.34064617694343563,
    (0, 7): -0.04660368665939331,
}

MZM_BETA_V = {
    (0, 1): -1.0,
    (1, 1): 0.75,
    (0, 2): 0.5,
    (2, 1): -0.32060185185185186,
    (1, 2): -0.46296296296296297,
    (0, 3): -0.14351851851851852,
    (3, 1): 0.17678083930664062,
    (2, 2): 0.3812449720703125,
    (1, 3): 0.28291955908203126,
    (0, 4): 0.07354374571875,
    (4, 1): -0.15234559379101564,
    (3, 2): -0.44870869113769535,
    (2, 3): -0.523173676430664,
    (1, 4): -0.28566840200195315,
    (0, 5): -0.05985807968603516,
    (5, 1): 0.13837586916802977,
    (4, 2): 0.5107220744140625,
    (3, 3): 0.8036501394702149,
    (2, 4): 0.6682225203271484,
    (1, 5): 0.2861920430770874,
    (0, 6): 0.04897506429577637,
    (6, 1): -0.15254002430764466,
    (5, 2): -0.6817999362096557,
    (4, 3): -1.3532569628312685,
    (3, 4): -1.5104212147741698,
    (2, 5): -0.9802162550349427,
    (1, 6): -0.3437516260780334,
    (0, 7): -0.05016359504044342,
}

MZM_ETA_PHI_PUBLISHED = {
    (2, 0): 0.011574074,
    (1, 1): 0.018518518,
    (0, 2): 0.011574074,
    (3, 0): 0.000964218,
    (2, 1): 0.002314125,
    (1, 2): 0.002241809,
    (0, 3): 0.000771375,
    (4, 0): 0.001280763,
    (3, 1): 0.004098443,
    (2, 2): 0.00595656,
    (1, 3): 0.004174,
    (0, 4): 0.0010525,
    (5, 0): -0.000212863,
    (4, 1): -0.00085145,
    (3, 2): -0.00169549,
    (2, 3): -0.00183407,
    (1, 4): 0.000956991,
    (0, 5): -0.000180727,
    (6, 0): 0.000487251,
    (5, 1): 0.0023388,
    (4, 2): 0.0054047,
    (3, 3): 0.0071929,
    (2, 4): 0.00550762,
    (1, 5): 0.00223754,
    (0, 6): 0.000372148,
}

MZM_ETA_T = {
    (1, 0): -0.625,
    (0, 1): -0.5,
    (2, 0): 0.078125,
    (1, 1): 0.125,
    (0, 2): 0.078125,
    (3, 0): -0.053818796,
    (2, 1): -0.12916511,
    (1, 2): -0.12444547,
    (0, 3): -0.043055,
    (4, 0): 0.0282218,
    (3, 1): 0.0903098,
    (2, 2): 0.13414445,
    (1, 3): 0.0964956,
    (0, 4): 0.0241934,
    (5, 0): -0.0265992,
    (4, 1): -0.10639677,
    (3, 2): -0.19715907,
    (2, 3): -0.1970603,
    (1, 4): -0.0993356,
    (0, 5): -0.0193974,
    (6, 0): 0.0230998,
    (5, 1): 0.11087907,
    (4, 2): 0.2561752,
    (3, 3): 0.3409476,
    (2, 4): 0.260895,
    (1, 5): 0.1057591,
    (0, 6): 0.017517,
}

MS_BETA_U = {
    (1, 0): -1.0,
    (2, 0): 4.0,
    (1, 1): 4.0,
    (0, 2): 1.5,
    (3, 0): -7.125,
    (2, 1): -11.0,
    (1, 2): -7.625,
    (0, 3): -3.0,
    (4, 0): 38.28641149923028,
    (3, 1): 89.78686567583026,
    (2, 2): 102.77434585319996,
    (1, 3): 66.63702425687269,
    (0, 4): 16.563903918957564,
    (5, 0): -315.253816623881,
    (4, 1): -969.2497506228859,
    (3, 2): -1458.380772473522,
    (2, 3): -1312.322024366357,
    (1, 4): -639.0325172403475,
    (0, 5): -124.81441913198509,
    (6, 0): 3174.2523288205425,
    (5, 1): 12144.716425662828,
    (4, 2): 22921.903200430537,
    (3, 3): 26645.854218844102,
    (2, 4): 18885.271861611396,
    (1, 5): 7369.255457267753,
    (0, 6): 1206.8703172493617,
}

MS_BETA_V = {
    (0, 1): -1.0,
    (1, 1): 3.0,
    (0, 2): 2.0,
    (2, 1): -7.625,
    (1, 2): -11.0,
    (0, 3): -3.375,
    (3, 1): 40.912063902133305,
    (2, 2): 88.61779851374538,
    (1, 3): 64.78686567583026,
    (0, 4): 16.253006064218173,
    (4, 1): -364.7068948407978,
    (3, 2): -1070.6698838559373,
    (2, 3): -1219.9166275493708,
    (1, 4): -640.1450723538674,
    (0, 5): -130.00433023600408,
    (5, 1): 3864.6184408447198,
    (4, 2): 14301.353411473025,
    (3, 3): 22111.14860415614,
    (2, 4): 17788.949843414568,
    (1, 5): 7369.821078361846,
    (0, 6): 1241.4231083584355,
}

MS_ETA_PHI = {
    (2, 0): 0.3125,
    (1, 1): 0.5,
    (0, 2): 0.3125,
    (3, 0): -0.3125,
    (2, 1): -0.75,
    (1, 2): -0.7265625,
    (0, 3): -0.25,
    (4, 0): 1.0986328125,
    (3, 1): 3.515625,
    (2, 2): 5.537109375,
    (1, 3): 4.21875,
    (0, 4): 1.0546875,
    (5, 0): -8.334963480906577,
    (4, 1): -33.33985392362631,
    (3, 2): -62.55087389774434,
    (2, 3): -63.428881996334425,
    (1, 4): -32.42609203705137,
    (0, 5): -6.467428100235488,
}

MS_ETA_T = {
    (1, 0): -2.5,
    (0, 1): -2.0,
    (2, 0): 1.875,
    (1, 1): 3.0,
    (0, 2): 1.875,
    (3, 0): -9.3359375,
    (2, 1): -22.40625,
    (1, 2): -21.6796875,
    (0, 3): -7.46875,
    (4, 0): 54.22507011747667,
    (3, 1): 173.52022437592535,
    (2, 2): 245.7514567588393,
    (1, 3): 167.14777626354353,
    (0, 4): 42.071750226647374,
    (5, 0): -420.7910773328233,
    (4, 1): -1683.1643093312932,
    (3, 2): -3080.8345506675996,
    (2, 3): -3032.0806043368534,
    (1, 4): -1526.1653221987722,
    (0, 5): -306.6680965970013,
}

MZM_ETA_PHI_CORRECTED = dict(MZM_ETA_PHI_PUBLISHED)
MZM_ETA_PHI_CORRECTED[(1, 4)] = -0.000956991  # Fix sign typo in 1309.5446 Eq. (A1)

A2_MZM = 3.0 * math.pi * 0.00881962  # hep-ph/0307036 Eqs. (3.13)-(3.14): 24*pi/(4+2^2) * a
A_MS_C = 0.75                        # hep-th/0412026 Eq. (3.23): c = 3/4

# 128-node Gauss-Legendre nodes/weights on [0, 1] for smooth finite-interval Borel integrals
_GL_NODE, _GL_WT = np.polynomial.legendre.leggauss(128)
_GL_X = 0.5 * (_GL_NODE + 1.0)
_GL_W = 0.5 * _GL_WT


# =============================================================================
# RESUMMATION UTILITIES (CONFORMAL-BOREL & PADE-BOREL)
# =============================================================================

def series_by_order(poly_dict, u, v, max_order):
    s = np.zeros(max_order + 1, dtype=float)
    for (i, j), c in poly_dict.items():
        if i + j <= max_order:
            s[i + j] += c * (u**i) * (v**j)
    return s


def conformal_borel(r_coeffs, A, b, alpha):
    """Le Guillou-Zinn-Justin / Pelissetto-Vicari conformal-Borel resummation at g=1."""
    if not math.isfinite(A) or A <= 1e-6 or A > 1e4:
        return np.nan
    p = len(r_coeffs) - 1

    def binom_series(gamma, deg):
        c = np.zeros(deg + 1, dtype=float)
        c[0] = 1.0
        for n in range(1, deg + 1):
            c[n] = c[n - 1] * (gamma - n + 1.0) / n * (-1.0)
        return c

    B_k = np.zeros(p + 1, dtype=float)
    for m in range(p + 1):
        if r_coeffs[m] == 0.0:
            continue
        pref = r_coeffs[m] / math.gamma(b + m + 1.0) * ((4.0 / A)**m)
        B_k[m:] += pref * binom_series(alpha - 2.0 * m, p - m)

    s = max(2.0, float(b) + 1.0)
    t = s * _GL_X / (1.0 - _GL_X)
    dt_dx = s / ((1.0 - _GL_X) ** 2)
    sq = np.sqrt(1.0 + A * t)
    w = (sq - 1.0) / (sq + 1.0)
    val = np.full_like(w, B_k[p])
    for k in range(p - 1, -1, -1):
        val = val * w + B_k[k]
    log_wt = b * np.log(t) - t - alpha * np.log(1.0 - w) + np.log(dt_dx)
    mask = log_wt > -700.0
    res = np.zeros_like(t)
    res[mask] = np.exp(log_wt[mask]) * val[mask]
    return float(np.dot(_GL_W, res))


def pade_coeffs(c, L, M):
    if L + M >= len(c):
        return None, None
    if M == 0:
        return np.array(c[:L + 1], dtype=float), np.array([1.0])
    A_mat = np.zeros((M, M), dtype=float)
    rhs = np.zeros(M, dtype=float)
    for k in range(1, M + 1):
        rhs[k - 1] = -c[L + k]
        for j in range(1, M + 1):
            idx = L + k - j
            A_mat[k - 1, j - 1] = c[idx] if idx >= 0 else 0.0
    try:
        q_tail = np.linalg.solve(A_mat, rhs)
    except np.linalg.LinAlgError:
        return None, None
    Q = np.concatenate([[1.0], q_tail])
    if not np.all(np.isfinite(Q)) or np.max(np.abs(Q)) > 1e12:
        return None, None
    P = np.zeros(L + 1, dtype=float)
    for n in range(L + 1):
        s = 0.0
        for j in range(min(n, M) + 1):
            s += Q[j] * c[n - j]
        P[n] = s
    return P, Q


def pade_borel(r_coeffs, L, M, b=0.0):
    if L + M >= len(r_coeffs) or not np.all(np.isfinite(r_coeffs)) or np.max(np.abs(r_coeffs)) > 1e12:
        return np.nan, []
    b_c = np.array([r_coeffs[m] / math.gamma(m + b + 1.0) for m in range(L + M + 1)], dtype=float)
    P, Q = pade_coeffs(b_c, L, M)
    if P is None:
        return np.nan, []
    if M > 0 and abs(Q[-1]) > 1e-15:
        rts = np.roots(Q[::-1])
        pos_poles = sorted([float(r.real) for r in rts if abs(r.imag) < 1e-7 and r.real > 0.0])
    else:
        pos_poles = []
    if pos_poles:
        return np.nan, pos_poles

    s = max(2.0, float(b) + 1.0)
    t = s * _GL_X / (1.0 - _GL_X)
    dt_dx = s / ((1.0 - _GL_X) ** 2)
    log_wt = b * np.log(t) - t + np.log(dt_dx)
    mask = log_wt > -700.0
    tm = t[mask]
    qval = np.polyval(Q[::-1], tm)
    if np.any(np.abs(qval) < 1e-14):
        return np.nan, pos_poles
    pval = np.polyval(P[::-1], tm)
    res = np.zeros_like(t)
    res[mask] = np.exp(log_wt[mask]) * (pval / qval)
    val = float(np.dot(_GL_W, res))
    return (val if math.isfinite(val) else np.nan), pos_poles


# =============================================================================
# WIDOM-GRIFFITHS MAGNETIC EQUATION OF STATE (2304.01710 Eqs. 28-32)
# =============================================================================

def wg_curve(beta, delta, h3, h5, theta0, is_z2=False, npts=12000):
    th = np.linspace(1e-4, theta0 - 1e-4, npts)
    poly = th + h3 * th**3 + h5 * th**5
    poly1 = 1.0 + h3 + h5
    if is_z2:
        h = poly
        h1 = poly1
    else:
        h = poly * (1.0 - (th / theta0)**2)**2
        h1 = poly1 * (1.0 - 1.0 / theta0**2)**2
    if np.any(h <= 0.0) or h1 <= 0.0:
        return None
    hrat = h / h1
    fG = th * hrat**(-1.0 / delta)
    z = ((1.0 - th**2) / (theta0**2 - 1.0)) * (theta0**(1.0 / beta)) * hrat**(-1.0 / (beta * delta))
    dz = np.gradient(z, th)
    if np.any(dz >= 0.0):
        return None
    fGp = np.gradient(fG, th) / dz
    fchi = fG / delta - (z / (beta * delta)) * fGp
    fM = fG - fchi
    fMp = np.gradient(fM, th) / dz
    idx = np.argsort(z)
    return z[idx], fG[idx], fGp[idx], fchi[idx], fM[idx], fMp[idx]


# =============================================================================
# SECTION 1: PERTURBATIVE RG AUDIT OF U(2)xU(2)/U(2)
# =============================================================================

def run_section_1():
    print("=" * 78)
    print("SECTION 1: 6-LOOP MZM & 5-LOOP 3D MSbar AUDIT OF PUTATIVE U(2)xU(2) FP")
    print("=" * 78)

    N = 8
    b3_exact = (33 * N**2 + 922 * N + 2960 + 96 * (5 * N + 22) * float(zeta(3))) / 216.0 * (27.0 / 64.0)
    assert abs(MS_BETA_U[(4, 0)] - b3_exact) < 1e-12
    assert abs(MS_ETA_PHI[(2, 0)] - (N + 2) / 32.0) < 1e-14
    assert abs(MS_ETA_PHI[(3, 0)] + (N + 2) * (N + 8) / 512.0) < 1e-14
    assert abs(MS_ETA_T[(1, 0)] + (N + 2) / 4.0) < 1e-14
    assert abs(MS_ETA_T[(2, 0)] - 3.0 * (N + 2) / 16.0) < 1e-14
    for k in [(2, 0), (1, 1), (0, 2)]:
        assert abs(MS_BETA_U[k] / MZM_BETA_U[k] - 4.0) < 1e-14
    for k in [(1, 1), (0, 2)]:
        assert abs(MS_BETA_V[k] / MZM_BETA_V[k] - 4.0) < 1e-14

    sol_o8_mzm = root(
        lambda x: conformal_borel(series_by_order(MZM_BETA_U, x[0], 0.0, 7)[1:], A2_MZM * x[0], 5, 2),
        [1.30],
    )
    u_o8_mzm = float(sol_o8_mzm.x[0])
    assert abs(u_o8_mzm - 1.3075) < 0.01
    o8_pb = []
    for (L, M) in [(5, 1), (4, 2), (3, 3)]:
        s_pb = root(lambda x: pade_borel(series_by_order(MZM_BETA_U, x[0], 0.0, 7)[1:], L, M, 2)[0], [1.30])
        _, poles = pade_borel(series_by_order(MZM_BETA_U, float(s_pb.x[0]), 0.0, 7)[1:], L, M, 2)
        assert len(poles) == 0
        o8_pb.append(float(s_pb.x[0]))
    print("[Sanity O(8), v=0] Analytical MSbar checks PASS (diff < 1e-12).")
    print(f"[Sanity O(8), v=0] MZM CB u*={u_o8_mzm:.5f}; Pade-Borel [5/1,4/2,3/3] u*={[round(x,5) for x in o8_pb]} (all pole-free).")

    def eval_mzm_pv(u, v, loops=6):
        A = A2_MZM * max(u + v, u + 0.5 * v)
        if not math.isfinite(A) or A <= 1e-6 or A > 1e4:
            return 1e6, 1e6
        su = series_by_order(MZM_BETA_U, u, v, loops + 1)[1:]
        sv = series_by_order(MZM_BETA_V, u, v, loops + 1)[1:]
        return conformal_borel(su, A, 5, 2), conformal_borel(sv, A, 5, 1)

    sol_pv_mzm = root(lambda x: eval_mzm_pv(x[0], x[1], 6), [-3.45, 5.30], tol=1e-9)
    us_pv, vs_pv = float(sol_pv_mzm.x[0]), float(sol_pv_mzm.x[1])
    assert vs_pv > 4.0 and us_pv < -2.0
    A_pv = A2_MZM * max(us_pv + vs_pv, us_pv + 0.5 * vs_pv)
    se_pub = series_by_order(MZM_ETA_PHI_PUBLISHED, us_pv, vs_pv, 6)
    se_cor = series_by_order(MZM_ETA_PHI_CORRECTED, us_pv, vs_pv, 6)
    st_pv = series_by_order(MZM_ETA_T, us_pv, vs_pv, 6)
    eta_pub = conformal_borel(se_pub[2:], A_pv, 5, 0)
    eta_cor = conformal_borel(se_cor[2:], A_pv, 5, 0)
    max_t6 = max(abs(MZM_ETA_T[(i, 6 - i)] * (us_pv**i) * (vs_pv**(6 - i))) for i in range(7))
    print(f"\n[1309.5446 Eq. (A1) Sign Typo Check at PV MZM FP ({us_pv:.4f}, {vs_pv:.4f})]:")
    print(f"  Order-5 eta_phi term: published (+0.000956991 uv^4) = {se_pub[5]:+.5f} -> eta = {eta_pub:+.4f} (unphysical!)")
    print(f"  Order-5 eta_phi term: corrected (-0.000956991 uv^4) = {se_cor[5]:+.5f} -> eta = {eta_cor:+.4f} (matches 1309.5446: 0.12(1))")
    print(f"  Order-6 eta_t cancellation: max single term = {max_t6:.2f} vs net sum = {st_pv[6]:+.4f} (ratio {max_t6/abs(st_pv[6]):.0f}x!)")
    assert eta_pub < -2.0 and 0.10 < eta_cor < 0.13

    grid_b = [2, 3, 4, 5, 6, 8, 10, 12, 15]
    grid_a = [-1, 0, 1, 2, 3]

    def cb_grid_audit(label, bu, bv, ephi, et, A_c, u0, v0, loops):
        def ev_b(u, v, b, a):
            A = A_c * max(u + v, u + 0.5 * v)
            if not math.isfinite(A) or A <= 1e-6 or A > 1e4:
                return np.nan, np.nan
            su = series_by_order(bu, u, v, loops + 1)[1:]
            sv = series_by_order(bv, u, v, loops + 1)[1:]
            return conformal_borel(su, A, b, a), conformal_borel(sv, A, b, a)

        rows = []
        for b in grid_b:
            for a in grid_a:
                sol = root(lambda x: ev_b(x[0], x[1], b, a), [u0, v0], tol=1e-9)
                if not sol.success:
                    continue
                us, vs = float(sol.x[0]), float(sol.x[1])
                if not (vs > 0.2 and us + vs > 0.05 and abs(us) < 20 and abs(vs) < 20):
                    continue
                res = ev_b(us, vs, b, a)
                if math.hypot(*res) > 1e-6:
                    continue
                eps = 1e-4
                fpu = ev_b(us + eps, vs, b, a)
                fmu = ev_b(us - eps, vs, b, a)
                fpv = ev_b(us, vs + eps, b, a)
                fmv = ev_b(us, vs - eps, b, a)
                J = np.array([
                    [(fpu[0] - fmu[0]) / (2 * eps), (fpv[0] - fmv[0]) / (2 * eps)],
                    [(fpu[1] - fmu[1]) / (2 * eps), (fpv[1] - fmv[1]) / (2 * eps)],
                ])
                eig = np.linalg.eigvals(J)
                disc = (J[0, 0] + J[1, 1])**2 - 4.0 * (J[0, 0] * J[1, 1] - J[0, 1] * J[1, 0])
                is_cpx = disc < -1e-8
                is_stab = (eig[0].real > 0) and (eig[1].real > 0)
                comb = us + 0.5 * vs
                A = A_c * max(us + vs, comb)
                se = series_by_order(ephi, us, vs, loops)
                st = series_by_order(et, us, vs, loops)
                eta = conformal_borel(se[2:], A, b, 0)
                s_invnu = np.zeros(loops + 1)
                s_invnu[0] = 2.0
                s_invnu += st - se
                nu = 1.0 / conformal_borel(s_invnu, A, b, 0)
                delta = (5.0 - eta) / (1.0 + eta)
                if comb < 0.0:
                    t_plus = 1.0 / (A_c * abs(comb))
                    r_sing = (us + vs) / abs(comb)
                    Y_plus = (math.sqrt(1.0 + r_sing) - 1.0) / (math.sqrt(1.0 + r_sing) + 1.0)
                else:
                    t_plus, Y_plus = np.inf, np.nan
                rows.append((us, vs, comb, eig, is_cpx, is_stab, nu, eta, delta, t_plus, Y_plus))

        n = len(rows)
        nc = sum(r[4] for r in rows)
        ns = sum(r[5] for r in rows)
        nb = sum(r[2] < 0 for r in rows)
        us_a = [r[0] for r in rows]
        vs_a = [r[1] for r in rows]
        c_a = [r[2] for r in rows]
        nu_a = [r[6] for r in rows]
        eta_a = [r[7] for r in rows]
        d_a = [r[8] for r in rows]
        tp_a = [r[9] for r in rows if r[2] < 0]
        Yp_a = [r[10] for r in rows if r[2] < 0]
        wi_a = [abs(r[3][0].imag) for r in rows if r[4]]
        print(f"\n  {label} ({loops}-loop): {n}/45 converged | stable(Re>0)={ns}/{n} | "
              f"COMPLEX_EIG={nc}/{n} ({100*nc/n:.1f}%) | OUTSIDE_BOREL(2u+v<0)={nb}/{n} ({100*nb/n:.1f}%)")
        print(f"    u*={np.median(us_a):.3f} [{min(us_a):.3f}, {max(us_a):.3f}], "
              f"v*={np.median(vs_a):.3f} [{min(vs_a):.3f}, {max(vs_a):.3f}], "
              f"u*+v*/2={np.median(c_a):+.3f} [{min(c_a):+.3f}, {max(c_a):+.3f}]")
        if tp_a:
            print(f"    Pos-axis instanton t_+={np.median(tp_a):.2f} [{min(tp_a):.2f}, {max(tp_a):.2f}], "
                  f"Y(t_+)={np.median(Yp_a):.4f} [{min(Yp_a):.4f}, {max(Yp_a):.4f}]")
        if wi_a:
            print(f"    |Im(w)| where complex: median={np.median(wi_a):.3f} [{min(wi_a):.3f}, {max(wi_a):.3f}]")
        print(f"    nu={np.median(nu_a):.3f} (IQR [{np.percentile(nu_a,25):.3f}, {np.percentile(nu_a,75):.3f}]), "
              f"eta={np.median(eta_a):.4f} (IQR [{np.percentile(eta_a,25):.4f}, {np.percentile(eta_a,75):.4f}]), "
              f"delta={np.median(d_a):.3f} (IQR [{np.percentile(d_a,25):.3f}, {np.percentile(d_a,75):.3f}])")
        return n, nc, nb

    n6, nc6, nb6 = cb_grid_audit("MZM", MZM_BETA_U, MZM_BETA_V, MZM_ETA_PHI_CORRECTED, MZM_ETA_T, A2_MZM, -3.4, 5.3, 6)
    n5, nc5, nb5 = cb_grid_audit("MZM", MZM_BETA_U, MZM_BETA_V, MZM_ETA_PHI_CORRECTED, MZM_ETA_T, A2_MZM, -3.4, 5.3, 5)
    nm5, ncm5, nbm5 = cb_grid_audit("3D MSbar", MS_BETA_U, MS_BETA_V, MS_ETA_PHI, MS_ETA_T, A_MS_C, -0.55, 1.22, 5)
    nm4, ncm4, nbm4 = cb_grid_audit("3D MSbar", MS_BETA_U, MS_BETA_V, MS_ETA_PHI, MS_ETA_T, A_MS_C, -0.55, 1.22, 4)
    assert nb6 == n6 == 45 and nb5 == n5 == 45
    assert nc6 == 25 and nc5 == 44

    print("\n[Independent Pade-Borel Fixed-Point & Positive-Pole Audit]:")
    for label, bu, bv, u0, v0, loops, pades in [
        ("MZM 6-loop", MZM_BETA_U, MZM_BETA_V, -3.4481, 5.2955, 6, [(5, 1), (4, 2), (3, 3), (4, 1), (3, 2)]),
        ("3D MSbar 5-loop", MS_BETA_U, MS_BETA_V, -0.5496, 1.1937, 5, [(4, 1), (3, 2), (2, 3), (3, 1), (2, 2)]),
    ]:
        n_pole_at_fp = 0
        n_stable_fp = 0
        details = []
        for (L, M) in pades:
            for b in [0, 2, 5]:
                su0 = series_by_order(bu, u0, v0, loops + 1)[1:]
                sv0 = series_by_order(bv, u0, v0, loops + 1)[1:]
                _, pu0 = pade_borel(su0, L, M, b)
                _, pv0 = pade_borel(sv0, L, M, b)
                if pu0 or pv0:
                    n_pole_at_fp += 1

                def fn(x):
                    su = series_by_order(bu, x[0], x[1], loops + 1)[1:]
                    sv = series_by_order(bv, x[0], x[1], loops + 1)[1:]
                    vu, _ = pade_borel(su, L, M, b)
                    vv, _ = pade_borel(sv, L, M, b)
                    return [1e6, 1e6] if (np.isnan(vu) or np.isnan(vv)) else [vu, vv]

                sol = root(fn, [u0, v0], tol=1e-8)
                us, vs = float(sol.x[0]), float(sol.x[1])
                res = fn([us, vs])
                if math.hypot(*res) < 1e-4 and vs > 0.2 and abs(us) < 20.0:
                    eps = 1e-4
                    fpu = fn([us + eps, vs]); fmu = fn([us - eps, vs])
                    fpv = fn([us, vs + eps]); fmv = fn([us, vs - eps])
                    J = np.array([
                        [(fpu[0] - fmu[0]) / (2 * eps), (fpv[0] - fmv[0]) / (2 * eps)],
                        [(fpu[1] - fmu[1]) / (2 * eps), (fpv[1] - fmv[1]) / (2 * eps)],
                    ])
                    eig = np.linalg.eigvals(J)
                    stab = (eig[0].real > 0) and (eig[1].real > 0)
                    cpx = abs(eig[0].imag) > 1e-5
                    if stab:
                        n_stable_fp += 1
                    details.append(f"[{L}/{M}] b={b}: ({us:.3f},{vs:.3f}) u+v/2={us+0.5*vs:+.3f} "
                                   f"eigs={np.round(eig,3)} {'STAB' if stab else 'UNSTAB'}/{'CPX' if cpx else 'real'}")
        print(f"  {label}: {n_pole_at_fp}/15 blocked by pos-real poles at CB FP; {n_stable_fp}/15 pole-free stable v>0 FPs.")
        for d in details:
            print(f"    {d}")
        if "MZM" in label:
            assert n_pole_at_fp == 12 and n_stable_fp == 0

    us_p, vs_p = -0.466, 1.154
    se = series_by_order(MS_ETA_PHI, us_p, vs_p, 5)
    st = series_by_order(MS_ETA_T, us_p, vs_p, 5)
    s_invnu = np.zeros(6); s_invnu[0] = 2.0; s_invnu += st - se
    eta_21, _ = pade_borel(se[2:], 2, 1, 2)
    eta_12, _ = pade_borel(se[2:], 1, 2, 2)
    nu_32 = 1.0 / pade_borel(s_invnu, 3, 2, 2)[0]
    print(f"  3D MSbar [3/2] PB (b=2) exponents at ({us_p},{vs_p}): eta[2/1]={eta_21:.4f}, eta[1/2]={eta_12:.4f}, nu[3/2]={nu_32:.4f}")


# =============================================================================
# SECTION 2: U_A(1) CROSSOVER EXPONENTS & ILLUSTRATIVE SENSITIVITY BENCHMARKS
# =============================================================================

def run_section_2():
    print("\n" + "=" * 78)
    print("SECTION 2: CANDIDATE EXPONENT TABLE & U_A(1) RG CROSSOVER SCALING")
    print("=" * 78)

    uclasses = [
        ("3D O(4) [2112.03783]",         0.38764, 0.00011, 4.7901, 0.0004),
        ("3D O(2) [2304.01710]",         0.34864, 0.00007, 4.7798, 0.0005),
        ("3D Z(2) [2304.01710]",         0.3258,  0.0014,  4.805,  0.015),
        ("3D U(2)xU(2) [Boot 1407.6195]",0.381,   0.016,   4.396,  0.058),
        ("3D U(2)xU(2) [MZM 1309.5446]", 0.400,   0.040,   4.300,  0.100),
        ("3D SU(2)_0 [2603.09977]",      0.509,   0.300,   4.556,  0.220),
        ("4D Mean-Field",                0.500,   0.000,   3.000,  0.000),
    ]
    print(f"  {'Universality class':32s} | {'1/delta':>13s} | {'1/Delta':>13s} | {'nu_c':>8s}")
    for nm, b, db, d, dd in uclasses:
        invd, dinvd = 1.0 / d, dd / d**2
        D = b * d
        dD = D * math.hypot(db / b, dd / d) if (db > 0 or dd > 0) else 0.0
        invD, dinvD = 1.0 / D, dD / D**2
        nuc = (1.0 + invd) / 3.0
        print(f"  {nm:32s} | {invd:.4f}({dinvd:.4f}) | {invD:.4f}({dinvD:.4f}) | {nuc:.5f}")

    # Nakayama & Ohtsuki (1407.6195 Table IV) O(4)xO(2) bootstrap spectrum:
    D_phi, dD_phi = 0.556, 0.006
    D_SS, dD_SS = 1.54, 0.06
    D_ST, dD_ST = 0.83, 0.03
    yt_b, dyt_b = 3.0 - D_SS, dD_SS
    yh_b, dyh_b = 3.0 - D_phi, dD_phi
    yA_b, dyA_b = 3.0 - D_ST, dD_ST
    nu_b, dnu_b = 1.0 / yt_b, dyt_b / yt_b**2
    eta_b, deta_b = 2 * D_phi - 1.0, 2 * dD_phi
    delta_b = (5.0 - eta_b) / (1.0 + eta_b)
    Delta_b = nu_b * yh_b
    phiA_b = yA_b / yt_b
    dphiA_b = phiA_b * math.hypot(dyA_b / yA_b, dyt_b / yt_b)
    psiA_b = yA_b / yh_b
    dpsiA_b = psiA_b * math.hypot(dyA_b / yA_b, dyh_b / yh_b)
    inv_psiA_b = 1.0 / psiA_b
    dinv_psiA_b = dpsiA_b / psiA_b**2

    print("\n[2a. Exact RG Crossover Exponents for O^{(4)}_{11} = det(Phi)+det(Phi^dag) in ST irrep]:")
    print(f"  Bootstrap [1407.6195]: y_UA1={yA_b:.3f}({dyA_b:.3f}), phi_UA1={phiA_b:.3f}({dphiA_b:.3f}), "
          f"psi_UA1={psiA_b:.4f}({dpsiA_b:.4f}), 1/psi_UA1={inv_psiA_b:.3f}({dinv_psiA_b:.3f})")
    print(f"  Susceptibility splitting at U(2)xU(2) FP: Delta_pidelta(Tc0,H) ~ g_A * H^({1/delta_b - 1 - psiA_b:.3f})")
    for sch, y4, dy4, nu_r, dnu_r, eta_r, deta_r in [
        ("6-loop MZM [0408130+1309.5446]", 2.05, 0.15, 0.71, 0.07, 0.12, 0.01),
        ("5-loop MSbar [0408130+1309.5446]", 2.00, 0.30, 0.76, 0.10, 0.11, 0.06),
    ]:
        yh_r = (5.0 - eta_r) / 2.0
        phi_r = nu_r * y4
        dphi_r = phi_r * math.hypot(dnu_r / nu_r, dy4 / y4)
        psi_r = y4 / yh_r
        dpsi_r = psi_r * math.hypot(dy4 / y4, 0.5 * deta_r / yh_r)
        print(f"  {sch}: y4={y4:.2f}({dy4:.2f}), phi_UA1={phi_r:.2f}({dphi_r:.2f}), psi_UA1={psi_r:.3f}({dpsi_r:.3f})")

    assert abs(psiA_b - 0.8879) < 1e-3
    assert abs(phiA_b - 1.486) < 2e-3

    # Exact parametric law: H_cross = (z0 * t_ref)^Delta * (R_A(T_ref) / kappa_A)^(1/psi_UA1)
    # where kappa_A = A_R * u_{A,cr} is an unknown O(1) non-universal/crossover constant.
    Tc0, z0_qcd = 132.0, 1.50
    t_ref_153 = (153.0 - Tc0) / Tc0
    print("\n[2b. ILLUSTRATIVE Crossover Benchmarks (depend on unfixed O(1) constant kappa_A = A_R * u_{A,cr})]:")
    print("  Exact parametric scaling: t_cross = t_ref*(R_A/kappa_A)^(1/phi_UA1), "
          "H_cross = (z0*t_ref)^Delta*(R_A/kappa_A)^(1/psi_UA1)")
    print(f"  Illustrative baseline (kappa_A = 1) at T_ref = 153 MeV (t_ref = {t_ref_153:.4f}, z0 = {z0_qcd}):")
    print(f"    {'R_A/kappa_A':>11s} | {'t_cross':>8s} | {'dT_cr[MeV]':>10s} | {'1/H_cross':>10s} | {'m_pi^cr[MeV]':>12s}")
    for rk in [0.50, 0.10, 0.05, 0.01, 0.001]:
        t_cr = t_ref_153 * (rk**(1.0 / phiA_b))
        H_cr = (z0_qcd * t_cr)**Delta_b
        mpi_cr = 135.0 * math.sqrt(H_cr * 27.0)
        print(f"    {rk:11.3f} | {t_cr:8.5f} | {t_cr*Tc0:10.2f} | {1.0/H_cr:10.1f} | {mpi_cr:12.1f}")

    print(f"\n  Sensitivity of illustrative R_A(153 MeV) threshold to unknown kappa_A in [0.2, 5.0]:")
    print(f"    {'kappa_A':>8s} | {'R_A for 1/H_cr>=160':>20s} | {'R_A for 1/H_cr>=240':>20s}")
    for kA in [0.2, 0.5, 1.0, 2.0, 5.0]:
        r160 = kA * ((1.0 / 160.0) / ((z0_qcd * t_ref_153)**Delta_b))**psiA_b
        r240 = kA * ((1.0 / 240.0) / ((z0_qcd * t_ref_153)**Delta_b))**psiA_b
        print(f"    {kA:8.1f} | {r160:20.4f} | {r240:20.4f}")
    # Verify exact scaling with kappa_A
    r160_1 = ((1.0 / 160.0) / ((z0_qcd * t_ref_153)**Delta_b))**psiA_b
    r240_1 = ((1.0 / 240.0) / ((z0_qcd * t_ref_153)**Delta_b))**psiA_b
    assert abs(r160_1 - 0.0929) < 0.001 and abs(r240_1 - 0.0648) < 0.001


# =============================================================================
# SECTION 3: WIDOM-GRIFFITHS EOS & MULTI-DATASET LATTICE AUDIT
# =============================================================================

def run_section_3():
    print("\n" + "=" * 78)
    print("SECTION 3: WIDOM-GRIFFITHS EOS & MULTI-DATASET LATTICE DISCRIMINATION")
    print("=" * 78)

    # 3a. Published Widom-Griffiths benchmarks (arXiv:2304.01710 Tables 1, 5, 6)
    wg_bench = [
        ("Z(2) [2304.01710]",      0.3258,  4.805,  -0.6274,  0.05360, 1.3797, True,  0.830),
        ("O(2) [2304.01710]",      0.34864, 4.7798,  0.162,  -0.0226,  1.610,  False, 0.789),
        ("O(4) [HV21+WG]",         0.38764, 4.7901,  0.306,  -0.00338, 1.359,  False, 0.755),
        ("O(4) [EK11+WG]",         0.380,   4.824,   0.306,  -0.00338, 1.359,  False, 0.755),
    ]
    print("[3a. Widom-Griffiths Universal Peak Locations & Scale-Free Ratios (Published Classes)]:")
    for nm, b, d, h3, h5, th0, is_z2, _ in wg_bench:
        z, fG, fGp, fchi, fM, fMp = wg_curve(b, d, h3, h5, th0, is_z2, npts=20000)
        msk = (z > -1.5) & (z < 5.0)
        zm = z[msk]
        zp = float(zm[np.argmax(fchi[msk])])
        zt = float(zm[np.argmax(-fGp[msk])])
        ztM = float(zm[np.argmax(-fMp[msk])])
        print(f"  {nm:20s}: zt={zt:.4f}, zp={zp:.4f}, ztM={ztM:.4f} | "
              f"zp/zt={zp/zt:.4f}, zp/ztM={zp/ztM:.4f}, zt/ztM={zt/ztM:.4f}")
        if "O(2)" in nm:
            assert abs(zp - 1.6675) < 0.005 and abs(zt - 0.7991) < 0.005 and abs(ztM - 0.629) < 0.005
        if "EK11" in nm:
            assert abs(zp / zt - 1.840) < 0.005

    # 3b. Dataset 1: arXiv:2602.23118 Table I (infinite-volume M_0(T,H) on Nt=8 HISQ, 9 pts)
    H3 = np.array([1.0 / 27.0, 1.0 / 40.0, 1.0 / 80.0])
    T3 = np.array([142.8, 145.1, 147.4])
    M145 = np.array([15.46, 13.66, 11.40]); e145 = np.array([0.07, 0.05, 0.04])
    s1 = np.array([1.21, 1.42, 1.68]);      es1 = np.array([0.06, 0.06, 0.03])
    s2 = np.array([-1.32, -1.50, -1.96]);   es2 = np.array([0.07, 0.08, 0.03])

    def fit_table1(beta, delta, h3, h5, th0, is_z2, omega, mode, Tc_prior=None, npts=12000):
        cur = wg_curve(beta, delta, h3, h5, th0, is_z2, npts=npts)
        if cur is None:
            return None
        z_s, fG_s, _, _, fM_s, _ = cur
        om_nuc = omega * (1.0 + 1.0 / delta) / 3.0

        def loss(p):
            Tc, z0, A = p[:3]
            Mp = np.zeros((3, 3))
            for i, T in enumerate(T3):
                for j, H in enumerate(H3):
                    z = z0 * ((T - Tc) / Tc) * (H**(-1.0 / (beta * delta)))
                    fM = np.interp(z, z_s, fM_s)
                    val = A * (H**(1.0 / delta)) * fM
                    if mode == "pure":
                        pass
                    elif mode == "H3":
                        val += p[3] * (H * 27.0)**3
                    elif mode == "CTS_mult":
                        val *= (1.0 + p[3] * (H**om_nuc))
                    elif mode == "CTS_diff":
                        fG = np.interp(z, z_s, fG_s)
                        val += A * (H**(1.0 / delta)) * p[3] * (H**om_nuc) * (fM - om_nuc * fG)
                    elif mode == "H3_plus_CTS":
                        val = val * (1.0 + p[4] * (H**om_nuc)) + p[3] * (H * 27.0)**3
                    Mp[i, j] = val
            c2 = float(np.sum(((M145 - Mp[1]) / e145)**2
                              + ((s1 - (Mp[0] - Mp[1])) / es1)**2
                              + ((s2 - (Mp[2] - Mp[1])) / es2)**2))
            if Tc_prior is not None:
                c2 += ((Tc - Tc_prior[0]) / Tc_prior[1])**2
            return c2

        starts = {
            "pure": [[143.2, 1.35, 41.0]],
            "H3": [[144.5, 1.55, 37.5, 0.9]],
            "CTS_mult": [[145.5, 1.70, 27.0, 1.2], [144.5, 1.60, 31.0, 0.6]],
            "CTS_diff": [[145.5, 1.60, 27.0, 1.8], [144.5, 1.55, 31.0, 1.0]],
            "H3_plus_CTS": [[145.5, 1.75, 28.0, 0.5, 0.9], [144.5, 1.60, 35.0, 0.8, 0.2]],
        }[mode]
        best = None
        for x0 in starts:
            r = minimize(loss, x0, method="Nelder-Mead", options={"maxiter": 15000, "xatol": 1e-8, "fatol": 1e-8})
            r = minimize(loss, r.x, method="BFGS")
            if best is None or r.fun < best.fun:
                best = r
        dof = (9 + (1 if Tc_prior is not None else 0)) - len(starts[0])
        return best, dof, om_nuc

    print("\n[3b. Dataset 1: arXiv:2602.23118 Table I — Side-by-Side Correction Forms (Published WG Classes Only)]:")
    chi2_rec = {}
    for mode, title in [
        ("pure",        "Model 0: Pure leading WG (dof=6)"),
        ("H3",          "Form A: Leading WG + analytic r27*(27H)^3 (dof=5)"),
        ("CTS_mult",    "Form B: Leading WG * (1 + c_om*H^{omega*nu_c}) (dof=5)"),
        ("CTS_diff",    "Form B': Differentiated CTS proxy (dof=5)"),
        ("H3_plus_CTS", "Form A+B: Combined H^3 + multiplicative CTS (dof=4)"),
    ]:
        print(f"  -- {title} --")
        chi2_rec[mode] = {}
        for nm, b, d, h3, h5, th0, iz, om in wg_bench:
            res, dof, om_nuc = fit_table1(b, d, h3, h5, th0, iz, om, mode)
            p = res.x
            chi2_rec[mode][nm] = (res.fun, p)
            extra = ""
            if mode == "H3":
                extra = f"r27={p[3]:+.3f} ({100*p[3]/15.46:+.2f}%@1/27, {100*p[3]*(27/80)**3/11.40:+.2f}%@1/80)"
            elif mode in ("CTS_mult", "CTS_diff"):
                extra = f"c_om={p[3]:+.3f} ({100*p[3]*(1/27)**om_nuc:+.1f}%@1/27, {100*p[3]*(1/80)**om_nuc:+.1f}%@1/80)"
            elif mode == "H3_plus_CTS":
                extra = f"r27={p[3]:+.3f}, c_om={p[4]:+.3f} ({100*p[4]*(1/27)**om_nuc:+.1f}%@1/27)"
            print(f"    {nm:18s}: chi2/{dof}={res.fun:6.2f} (p={chi2.sf(res.fun, dof):.4f}), "
                  f"Tc={p[0]:.2f}, z0={p[1]:.3f}, A={p[2]:.2f} | {extra}")

    # Assert exact Form A vs Form B class-ranking reversal (Reviewer Point 1)
    assert abs(chi2_rec["H3"]["Z(2) [2304.01710]"][0] - 21.84) < 0.05
    assert abs(chi2_rec["H3"]["O(4) [EK11+WG]"][0] - 7.41) < 0.05
    assert abs(chi2_rec["CTS_mult"]["Z(2) [2304.01710]"][0] - 6.13) < 0.05
    assert abs(chi2_rec["CTS_mult"]["O(2) [2304.01710]"][0] - 9.20) < 0.05
    assert 13.7 < chi2_rec["CTS_mult"]["O(4) [EK11+WG]"][0] < 13.8
    assert 15.6 < chi2_rec["CTS_mult"]["O(4) [HV21+WG]"][0] < 15.7

    # External consistency diagnostic with arXiv:2609.36010 Tc^{Nt=8} = 144.4(4) MeV prior
    print("  -- External Tc Prior Diagnostic: Tc^{Nt=8} = 144.4(4) MeV from arXiv:2609.36010 (dof=6) --")
    for mode, lbl in [("H3", "Form A + Tc prior"), ("CTS_mult", "Form B + Tc prior")]:
        print(f"    [{lbl}]")
        for nm, b, d, h3, h5, th0, iz, om in wg_bench:
            res, dof, om_nuc = fit_table1(b, d, h3, h5, th0, iz, om, mode, Tc_prior=(144.4, 0.4))
            p = res.x
            c2_pr = ((p[0] - 144.4) / 0.4)**2
            print(f"      {nm:18s}: chi2/{dof}={res.fun:6.2f} (data={res.fun-c2_pr:5.2f}, prior={c2_pr:4.2f}, "
                  f"p={chi2.sf(res.fun, dof):.4f}), Tc={p[0]:.2f}, A={p[2]:.2f}")

    # 3c. Form-dependent & shape-dependent free 1/delta profile likelihood
    print("\n[3c. Free 1/delta Profile Likelihood — Form & Shape Dependence on 2602.23118 Table I]:")
    for shape_lbl, beta_s, h3_s, h5_s, th0_s, om_s in [
        ("O(2) WG shape", 0.34864, 0.162, -0.0226, 1.610, 0.789),
        ("O(4) WG shape", 0.38764, 0.306, -0.00338, 1.359, 0.755),
    ]:
        print(f"  [{shape_lbl}]")
        res_invd = {}
        for mode, prior, tag in [
            ("pure", None, "Pure leading"),
            ("H3", None, "Form A (H^3)"),
            ("CTS_mult", None, "Form B (CTS, unconstrained)"),
            ("CTS_mult", (144.4, 0.4), "Form B (CTS + Tc=144.4(4))"),
        ]:
            def prof(inv_d):
                r, _, _ = fit_table1(beta_s, 1.0 / inv_d, h3_s, h5_s, th0_s, False, om_s, mode, Tc_prior=prior, npts=4000)
                return r.fun, r.x

            opt = minimize_scalar(lambda x: prof(x)[0], bounds=(0.14, 0.36), method="bounded")
            c2m, qb = prof(opt.x)
            lo = hi = float("nan")
            for dx in np.linspace(0.001, 0.08, 80):
                if opt.x - dx > 0.10 and prof(opt.x - dx)[0] - c2m >= 1.0:
                    lo = opt.x - dx
                    break
            for dx in np.linspace(0.001, 0.08, 80):
                if opt.x + dx < 0.42 and prof(opt.x + dx)[0] - c2m >= 1.0:
                    hi = opt.x + dx
                    break
            res_invd[tag] = opt.x
            print(f"    {tag:28s}: 1/delta={opt.x:.4f} (1sig [{lo:.4f}, {hi:.4f}]), "
                  f"chi2_min={c2m:5.2f}, Tc={qb[0]:.2f}, A={qb[2]:.2f}")
        shift_A = res_invd["Form A (H^3)"] - res_invd["Pure leading"]
        shift_B = res_invd["Form B (CTS, unconstrained)"] - res_invd["Pure leading"]
        print(f"    => Shift vs Pure leading: Form A = {shift_A:+.4f} vs Form B (unconstrained) = {shift_B:+.4f} (opposite signs!)")
        if "O(2)" in shape_lbl:
            assert abs(shift_A + 0.0275) < 0.001 and shift_B > 0.05
        else:
            assert abs(shift_A + 0.0355) < 0.001 and shift_B > 0.02

    # 3d. Reviewer Point 2: U(2)xU(2) scaling-function shape-sensitivity audit (comparison withdrawn)
    print("\n[3d. U(2)xU(2) Scaling-Function Shape Sensitivity on 2602.23118 Table I (Fixed-Shape Fit Withdrawn)]:")
    for u_lbl, beta_u, delta_u in [("U(2)xU(2) [Boot]", 0.381, 4.396), ("U(2)xU(2) [MZM]", 0.400, 4.300)]:
        print(f"  [{u_lbl}: beta={beta_u}, delta={delta_u}]")
        for sh_lbl, h3, h5, th0 in [
            ("O(4) WG shape (0.306, -0.00338, 1.359)", 0.306, -0.00338, 1.359),
            ("O(2) WG shape (0.162, -0.0226, 1.610)",  0.162, -0.0226,  1.610),
            ("Linear Goldstone (0, 0, th0=1.25)",      0.0,   0.0,      1.25),
            ("Linear Goldstone (0, 0, th0=2.00)",      0.0,   0.0,      2.00),
        ]:
            cur = wg_curve(beta_u, delta_u, h3, h5, th0, False, npts=12000)
            z_s, _, _, _, fM_s, _ = cur
            m = (z_s >= -0.25) & (z_s <= 0.25)
            coeffs = np.polyfit(z_s[m], fM_s[m] / (1.0 - 1.0 / delta_u), 4)[::-1]
            curv_inv = coeffs[2] / (coeffs[1]**2)
            rA, _, _ = fit_table1(beta_u, delta_u, h3, h5, th0, False, 1.0, "H3", npts=8000)
            print(f"    {sh_lbl:40s}: Form A chi2/5={rA.fun:6.2f} (Tc={rA.x[0]:.2f}), a2/a1^2={curv_inv:+.4f}")
            if "Boot" in u_lbl and "O(4)" in sh_lbl:
                assert abs(rA.fun - 6.12) < 0.05
            if "MZM" in u_lbl and "O(4)" in sh_lbl:
                assert abs(rA.fun - 6.19) < 0.05

        # Representative grid scan over admissible Goldstone WG parametrizations
        scan_vals = []
        for h3 in [-0.15, 0.0, 0.15, 0.30, 0.50, 0.70]:
            for h5 in [-0.03, 0.0, 0.03]:
                for th0 in [1.20, 1.35, 1.50, 1.75, 2.00]:
                    out = fit_table1(beta_u, delta_u, h3, h5, th0, False, 1.0, "H3", npts=3000)
                    if out is not None:
                        scan_vals.append((out[0].fun, h3, h5, th0))
        scan_vals.sort()
        print(f"    Admissible Goldstone WG grid ({len(scan_vals)} shapes) Form A chi2/5 range: "
              f"[{scan_vals[0][0]:.2f}, {scan_vals[-1][0]:.2f}] "
              f"(min at {scan_vals[0][1:]}, max at {scan_vals[-1][1:]})")
        assert scan_vals[0][0] < 4.0 and scan_vals[-1][0] > 30.0

    # 3e. Shape-independent comparisons (validly including U(2)xU(2))
    sl_27, esl_27 = s1[0] - s2[0], math.hypot(es1[0], es2[0])
    sl_40, esl_40 = s1[1] - s2[1], math.hypot(es1[1], es2[1])
    sl_80, esl_80 = s1[2] - s2[2], math.hypot(es1[2], es2[2])
    r_80_27 = sl_80 / sl_27
    er_80_27 = r_80_27 * math.hypot(esl_80 / sl_80, esl_27 / sl_27)
    r_80_40 = sl_80 / sl_40
    er_80_40 = r_80_40 * math.hypot(esl_80 / sl_80, esl_40 / sl_40)
    print(f"\n[3e. Shape-Independent Lattice Comparisons (Include U(2)xU(2) Without f_G(z) Assumptions)]:")
    print(f"  Direct slope ratio (s1-s2) on 2602.23118 Table I: (1/80)/(1/27)={r_80_27:.3f}({er_80_27:.3f}), "
          f"(1/80)/(1/40)={r_80_40:.3f}({er_80_40:.3f})")
    print(f"    [leading-order targets (1/80)/(1/40): O(4)=1.257, U(2)xU(2)[MZM]=1.273, "
          f"U(2)xU(2)[Boot]=1.292, O(2)=1.311, Z(2)=1.348]")

    # Dataset 2: arXiv:2403.09390 Table III (joint 3-curve T_pc(H) fits)
    H5 = np.array([1/20, 1/27, 1/40, 1/80, 1/160])
    Tp = np.array([164.63, 160.99, 157.89, 153.91, 150.93]); eTp = np.array([0.05, 0.12, 0.27, 0.30, 0.34])
    Tt = np.array([162.84, 159.76, 155.66, 151.29, 147.92]); eTt = np.array([0.28, 0.12, 0.09, 0.14, 0.14])
    Tm = np.array([156.40, 153.44, 150.70, 148.04, 145.85]); eTm = np.array([0.68, 0.11, 0.06, 0.12, 0.17])
    fit_classes = [
        ("Z(2)",             0.3258 * 4.805),
        ("O(2)",             0.34864 * 4.7798),
        ("O(4) [HV21]",      0.38764 * 4.7901),
        ("U(2)xU(2) [Boot]", 0.381 * 4.396),
        ("U(2)xU(2) [MZM]",  0.400 * 4.300),
        ("SU(2)_0 [2603]",   0.509 * 4.556),
        ("Mean-Field",       1.500),
    ]
    print("\n  Dataset 2: arXiv:2403.09390 Table III (Joint 3-curve T_pc(H) fits, depends only on Delta):")
    for sub, sl in [("H <= 1/27 (12 pts)", slice(1, 5)), ("H <= 1/40 (9 pts)", slice(2, 5))]:
        Hs = H5[sl]
        n = len(Hs)
        ys = np.concatenate([Tp[sl], Tt[sl], Tm[sl]])
        es = np.concatenate([eTp[sl], eTt[sl], eTm[sl]])
        W = np.diag(1.0 / es**2)
        print(f"    -- {sub} --")
        for nm, Delta in fit_classes:
            hp = Hs**(1.0 / Delta)
            X = np.zeros((3 * n, 4))
            X[:, 0] = 1.0
            X[0:n, 1] = hp; X[n:2*n, 2] = hp; X[2*n:3*n, 3] = hp
            th = np.linalg.solve(X.T @ W @ X, X.T @ W @ ys)
            c2_no = float(np.sum(((ys - X @ th) / es)**2))
            Xr = np.zeros((3 * n, 7))
            Xr[:, :4] = X
            Xr[0:n, 4] = Hs; Xr[n:2*n, 5] = Hs; Xr[2*n:3*n, 6] = Hs
            thr = np.linalg.solve(Xr.T @ W @ Xr, Xr.T @ W @ ys)
            c2_rg = float(np.sum(((ys - Xr @ thr) / es)**2))
            print(f"      {nm:18s}: no-reg chi2/{3*n-4}={c2_no:6.2f} (Tc={th[0]:.2f}) | "
                  f"+O(H) reg chi2/{3*n-7}={c2_rg:5.2f} (Tc={thr[0]:.2f}, Ap/At={thr[1]/thr[2]:.3f})")

    # Dataset 3: arXiv:2105.09842 Table 3 (Nf=2+1+1 twisted-mass Wilson)
    mpi = np.array([139.3, 225.0, 383.0, 376.0])
    TD = np.array([157.8, 172.0, 187.0, 197.0])
    eTD = np.hypot([0.7, 3.0, 5.0, 2.0], [1.0, 1.0, 1.0, 0.0])
    TD3 = np.array([146.2, 163.3, 178.0, 181.0])
    eTD3 = np.hypot([2.1, 1.8, 4.0, 1.0], [0.1, 0.8, 0.0, 4.0])
    Tch = np.array([152.7, 171.0, 192.0, 197.0])
    eTch = np.hypot([1.3, 6.0, 3.0, 2.0], [2.3, 1.0, 1.0, 3.0])
    yw = np.concatenate([TD, TD3, Tch])
    ew = np.concatenate([eTD, eTD3, eTch])
    Ww = np.diag(1.0 / ew**2)
    print("\n  Dataset 3: arXiv:2105.09842 Table 3 (Nf=2+1+1 Twisted-Mass Wilson, 12 pts, dof=8, depends only on Delta):")
    for nm, Delta in fit_classes:
        x = (mpi / 139.3)**(2.0 / Delta)
        X = np.zeros((12, 4))
        X[:, 0] = 1.0
        X[0:4, 1] = x; X[4:8, 2] = x; X[8:12, 3] = x
        th = np.linalg.solve(X.T @ Ww @ X, X.T @ Ww @ yw)
        c2 = float(np.sum(((yw - X @ th) / ew)**2))
        print(f"    {nm:18s}: chi2/8={c2:5.2f} (p={chi2.sf(c2, 8):.3f}), T0={th[0]:.1f} MeV")


# =============================================================================
# SECTION 4: STAGGERED O(4)->O(2) TASTE-BREAKING RG CROSSOVER LAW
# =============================================================================

def run_section_4():
    print("\n" + "=" * 78)
    print("SECTION 4: STAGGERED O(4)->O(2) TASTE-BREAKING RG CROSSOVER LAW")
    print("=" * 78)

    nu_O4, dnu_O4 = 0.74817, 0.00020   # Hasenbusch 2022 [2112.03783]
    eta_O4, deta_O4 = 0.03624, 0.00008
    Y2_O4, dY2_O4 = 1.8145, 0.0005     # Hasenbusch & Vicari 2011 [1108.0491]
    yh_O4 = (5.0 - eta_O4) / 2.0
    phi_taste = nu_O4 * Y2_O4
    dphi_taste = phi_taste * math.hypot(dnu_O4 / nu_O4, dY2_O4 / Y2_O4)
    psi_taste = Y2_O4 / yh_O4
    dpsi_taste = psi_taste * math.hypot(dY2_O4 / Y2_O4, (0.5 * deta_O4) / yh_O4)

    m_pi_phys = 135.0
    H_phys = 1.0 / 27.0
    Nt_pub = np.array([6.0, 8.0, 12.0])
    Mrms_pub = np.array([400.0, 300.0, 200.0])  # HotQCD [1903.04801]
    dM2_pub = Mrms_pub**2 - m_pi_phys**2
    slope, intercept = np.polyfit(np.log(Nt_pub), np.log(dM2_pub), 1)
    p_emp, C_emp = -slope, math.exp(intercept)

    grow_160 = (160.0 / 27.0)**psi_taste
    grow_240 = (240.0 / 27.0)**psi_taste
    nt_scale_a2_160 = (160.0 / 27.0)**(psi_taste / 2.0)
    nt_scale_a2_240 = (240.0 / 27.0)**(psi_taste / 2.0)
    nt_scale_emp_160 = (160.0 / 27.0)**(psi_taste / p_emp)
    nt_scale_emp_240 = (240.0 / 27.0)**(psi_taste / p_emp)

    print("[4a. Exact Derived RG Exponents & Normalization-Independent Ratios]:")
    print(f"  phi_taste = nu * Y2     = {phi_taste:.5f}({dphi_taste:.5f})")
    print(f"  psi_taste = Y2 / y_h    = {psi_taste:.5f}({dpsi_taste:.5f})")
    print(f"  HISQ Delta M^2 = M_RMS^2 - M_pi^2 [1903.04801]: "
          f"Nt=6: {dM2_pub[0]:.0f}, Nt=8: {dM2_pub[1]:.0f}, Nt=12: {dM2_pub[2]:.0f} MeV^2 (emp ~ Nt^-{p_emp:.2f})")
    print(f"  Fixed-Nt growth of u_taste (exact, normalization-independent): "
          f"H=1/27 -> 1/160: {grow_160:.2f}x | H=1/27 -> 1/240: {grow_240:.2f}x")
    print(f"  Constant-u_taste lattice refinement law N_tau ~ H^(-psi_taste/p):")
    print(f"    Asymptotic O(a^2) (p=2):       N_tau ~ H^(-{psi_taste/2:.5f}) "
          f"({nt_scale_a2_160:.2f}x at 1/160, {nt_scale_a2_240:.2f}x at 1/240 vs 1/27)")
    print(f"    Empirical HISQ (p={p_emp:.2f}):       N_tau ~ H^(-{psi_taste/p_emp:.4f}) "
          f"({nt_scale_emp_160:.2f}x at 1/160, {nt_scale_emp_240:.2f}x at 1/240 vs 1/27)")
    assert abs(phi_taste - 1.35755) < 1e-4
    assert abs(psi_taste - 0.73110) < 1e-4
    assert abs(grow_240 - 4.94) < 0.05

    print("\n[4b. ILLUSTRATIVE Benchmarks (Conventional Bare-Splitting Anchor M_ref = M_pi,phys, u_taste = c_taste * Xi_taste)]:")
    print(f"  Xi_taste(Nt, H) = [Delta M^2(Nt)/M_pi,phys^2]*(H_phys/H)^psi_taste  [asymp O(a^2) (emp Nt^-{p_emp:.2f})]:")
    print(f"  {'Nt':>4s} | {'H=1/27':>11s} | {'H=1/80':>11s} | {'H=1/160':>11s} | {'H=1/240':>11s} | {'H=1/320':>11s}")
    for nt in [8, 12, 16, 20, 24, 32, 48]:
        dm2_a2 = dM2_pub[2] * (12.0 / nt)**2 if nt >= 12 else dM2_pub[1]
        dm2_em = C_emp * (nt**(-p_emp))
        row = []
        for h in [1/27, 1/80, 1/160, 1/240, 1/320]:
            va = (dm2_a2 / m_pi_phys**2) * (H_phys / h)**psi_taste
            ve = (dm2_em / m_pi_phys**2) * (H_phys / h)**psi_taste
            row.append(f"{va:5.2f}({ve:4.2f})")
        print(f"  {nt:4d} | " + " | ".join(row))

    print("\n  Sensitivity of illustrative N_tau benchmark to assumed tolerance Xi_max / c_taste:")
    print(f"    {'Xi_max/c_taste':>14s} | {'H=1/160 (emp..a^2)':>20s} | {'H=1/240 (emp..a^2)':>20s}")
    for xcut in [0.1, 0.3, 0.5, 1.0]:
        vals = []
        for invH in [160.0, 240.0]:
            xi12_a2 = (dM2_pub[2] / m_pi_phys**2) * (invH / 27.0)**psi_taste
            xi12_em = (C_emp * (12.0**(-p_emp)) / m_pi_phys**2) * (invH / 27.0)**psi_taste
            nt_a2 = 12.0 * math.sqrt(xi12_a2 / xcut)
            nt_em = 12.0 * (xi12_em / xcut)**(1.0 / p_emp)
            vals.append(f"{nt_em:5.1f} .. {nt_a2:5.1f}")
        print(f"    {xcut:14.1f} | {vals[0]:>20s} | {vals[1]:>20s}")


# =============================================================================
# SECTION 5: FSS AMPLIFICATION, 3-MASS LEVERAGE, & MULTI-T FISHER BOUNDS
# =============================================================================

def run_section_5():
    print("\n" + "=" * 78)
    print("SECTION 5: FSS AMPLIFICATION ON M, 3-MASS LEVERAGE & FISHER PRECISION BOUNDS")
    print("=" * 78)

    # 5a. Exact FSS amplification on M = M_l - H*chi_l from 2610.10350 + 2403.09390
    delta_O2 = 4.7798
    nuc_O2 = (1.0 + 1.0 / delta_O2) / 3.0
    cL_O2 = 2.0 / nuc_O2
    aG2_O2 = -0.4509        # 2610.10350 Table 1
    zL0_qcd = 0.394         # 2403.09390 App. A
    amp_M = 1.0 + 2.0 / (1.0 - 1.0 / delta_O2)
    aM2_O2 = amp_M * aG2_O2
    coeff_zLb = aM2_O2 * (zL0_qcd**cL_O2)
    obs_ac_M0 = -0.23 / 11.40
    eobs_ac_M0 = abs(obs_ac_M0) * math.hypot(0.04 / 0.23, 0.04 / 11.40)
    zLb_01pct = (0.001 / abs(coeff_zLb))**(1.0 / cL_O2)
    L_pref = 1.0 / zLb_01pct
    print("[5a. FSS Amplification on M = M_l - H*chi_l]:")
    print(f"  Amplification factor 1 + 2/(1 - 1/delta) = {amp_M:.4f}x  (c_L = 2/nu_c = {cL_O2:.4f})")
    print(f"  Predicted dM/M = {aM2_O2:.4f} * z_L^{cL_O2:.3f} = {coeff_zLb:.4f} * z_Lb^{cL_O2:.3f}")
    print(f"  Benchmark vs 2602.23118 Table I (H=1/80): theory={coeff_zLb:.4f} vs lattice={obs_ac_M0:.4f}({eobs_ac_M0:.4f}) "
          f"(diff={abs(coeff_zLb-obs_ac_M0)/eobs_ac_M0:.2f} sigma)")
    print(f"  FSS shifts at 2403.09390 H=1/160 (z_Lb=1.10): {100*coeff_zLb*(1.10**cL_O2):+.2f}%; "
          f"at 2609.36010 H=1/160 (z_Lb=0.7734): {100*coeff_zLb*(0.7734**cL_O2):+.2f}%")
    print(f"  Requirement for |dM_FSS/M| <= 0.1%: z_Lb <= {zLb_01pct:.4f}  =>  L = N_sigma/N_tau >= {L_pref:.2f} * H^(-0.4029)")
    for invH in [27, 80, 160, 240, 320, 640]:
        Lreq = L_pref * (invH**0.40292)
        print(f"    H = 1/{invH:3d}: L_min(|dM/M|<=0.1%) = {Lreq:.2f}")
    assert abs(amp_M - 3.529) < 0.01

    # 5b. Three-mass parameter-free intersection leverage & H^3 vs CTS residual bias
    delta_O4 = 4.7901
    beta_O4 = 0.38764
    omega_O4 = 0.755
    invd_O4 = 1.0 / delta_O4
    invD_O4 = 1.0 / (beta_O4 * delta_O4)
    om_nuc_O4 = omega_O4 * (1.0 + invd_O4) / 3.0
    gap_boot = 1.0 / 4.396 - invd_O4
    eps27_H3 = 0.961 / 15.46    # Form A O(2)+H^3 Table I calibration (+6.22% at 1/27)
    eps27_CTS = 0.05            # Illustrative 5% Wegner CTS amplitude at 1/27 (within 2602.23118 <10% bound)
    p_reg = 3.0 - invd_O4

    print(f"\n[5b. Single-T Three-Mass Intersection B12=B23 Leverage & Subleading Bias (gap O4-Boot={gap_boot:.5f})]:")
    for triple in [(1/40, 1/80, 1/160), (1/80, 1/160, 1/240), (1/80, 1/160, 1/320), (1/160, 1/240, 1/360), (1/160, 1/320, 1/640)]:
        H1, H2, H3 = triple
        L12, L23 = math.log(H1 / H2), math.log(H2 / H3)
        s12 = (H2**(-invD_O4) - H1**(-invD_O4)) / L12
        s23 = (H3**(-invD_O4) - H2**(-invD_O4)) / L23
        den = s23 - s12
        c1 = s23 / (den * L12)
        c2 = -(s23 / L12 + s12 / L23) / den
        c3 = s12 / (den * L23)
        lev = math.sqrt(c1**2 + c2**2 + c3**2)
        e1, e2, e3 = [eps27_H3 * (27.0 * h)**p_reg for h in triple]
        bias_H3 = c1 * e1 + c2 * e2 + c3 * e3
        # Linearized ln(1 + eps_CTS * (27 H)^{om_nuc}) bias for 5% CTS at H=1/27
        ec1, ec2, ec3 = [math.log(1.0 + eps27_CTS * (27.0 * h)**om_nuc_O4) for h in triple]
        bias_CTS = c1 * ec1 + c2 * ec2 + c3 * ec3
        sr3 = 100.0 * (gap_boot / 3.0) / lev
        sr5 = 100.0 * (gap_boot / 5.0) / lev
        lbl = f"({int(round(1/H1))},{int(round(1/H2))},{int(round(1/H3))})"
        print(f"  1/H={lbl:13s}: lev={lev:6.2f} | H^3(6.2%@1/27) bias={bias_H3:+.5f} ({100*bias_H3/gap_boot:+5.1f}% gap) | "
              f"CTS(5%@1/27) bias={bias_CTS:+.5f} ({100*bias_CTS/gap_boot:+5.1f}% gap) | 3sig={sr3:.3f}%, 5sig={sr5:.3f}%")

    # 5c. Multi-temperature (N_T = 5: Tc +/- 4 MeV) Fisher Cramer-Rao lower bounds:
    #     both fixed O(4) WG shape and shape-agnostic (marginalizing dc2*z^2, dc3*z^3)
    Tc0, z0_0, A0 = 132.0, 1.50, 38.0
    z_s, fG_s, fGp_s, _, _, _ = wg_curve(beta_O4, delta_O4, 0.306, -0.00338, 1.359, False, npts=20000)
    T_grid5 = [-4.0, -2.0, 0.0, 2.0, 4.0]

    def fisher_se(H_list, free_invD=True, free_r3=True, n_shape=0):
        pts = [(Tc0 + dT, H) for dT in T_grid5 for H in H_list]
        p0 = [Tc0, z0_0, A0, invd_O4]
        if free_invD: p0.append(invD_O4)
        if free_r3:   p0.append(0.0)
        p0.extend([0.0] * n_shape)
        p0 = np.array(p0, dtype=float)

        def eval_M(p):
            Tc, z0, A, invd = p[:4]
            idx = 4
            invD = p[idx] if free_invD else invD_O4
            if free_invD: idx += 1
            r3 = p[idx] if free_r3 else 0.0
            if free_r3: idx += 1
            dc2 = p[idx] if n_shape >= 1 else 0.0
            dc3 = p[idx + 1] if n_shape >= 2 else 0.0
            out = np.zeros(len(pts))
            for k, (T, H) in enumerate(pts):
                z = z0 * ((T - Tc) / Tc) * (H**(-invD))
                fG = np.interp(z, z_s, fG_s)
                fGp = np.interp(z, z_s, fGp_s)
                fM = (1.0 - invd) * fG + (z * invD) * fGp + dc2 * (z**2) + dc3 * (z**3)
                out[k] = A * (H**invd) * fM + r3 * (H * 27.0)**3
            return out

        M0 = eval_M(p0)
        sig = 0.01 * np.abs(M0)
        J = np.zeros((len(pts), len(p0)))
        for j in range(len(p0)):
            step = 1e-5 * max(1.0, abs(p0[j]))
            pp = p0.copy(); pp[j] += step
            pm = p0.copy(); pm[j] -= step
            J[:, j] = (eval_M(pp) - eval_M(pm)) / (2.0 * step)
        cov = np.linalg.inv(J.T @ np.diag(1.0 / sig**2) @ J)
        return np.sqrt(np.diag(cov))

    print("\n[5c. Multi-Temperature (N_T=5, Tc+/-4 MeV) Fisher Cramer-Rao Precision Bounds]:")
    print("  Fixed O(4) WG shape (null-hypothesis precision on 1/delta vs U(2)xU(2)[Boot]):")
    for H_set, lbl in [
        ([1/80, 1/160, 1/240],       "(80, 160, 240)"),
        ([1/80, 1/160, 1/320],       "(80, 160, 320)"),
        ([1/160, 1/240, 1/360],      "(160, 240, 360)"),
        ([1/160, 1/320, 1/640],      "(160, 320, 640)"),
        ([1/40, 1/80, 1/160, 1/240], "(40, 80, 160, 240)"),
    ]:
        se_fd = fisher_se(H_set, True, False, 0)
        se_fdr = fisher_se(H_set, True, True, 0)
        s3_fd, s5_fd = (gap_boot / 3.0) / se_fd[3], (gap_boot / 5.0) / se_fd[3]
        s3_fdr, s5_fdr = (gap_boot / 3.0) / se_fdr[3], (gap_boot / 5.0) / se_fdr[3]
        gap_invD_o2 = 1.0 / (0.34864 * 4.7798) - invD_O4
        s3_o2 = (gap_invD_o2 / 3.0) / se_fd[4]
        print(f"    1/H={lbl:18s}: [free Delta] 3sig={s3_fd:.3f}%, 5sig={s5_fd:.3f}% (O4 vs O2 3sig={s3_o2:.3f}%) | "
              f"[free Delta+r3] 3sig={s3_fdr:.3f}%, 5sig={s5_fdr:.3f}%")

    print("  Shape-agnostic (marginalizing unknown dc2*z^2 + dc3*z^3 around z=0, free Delta+r3):")
    for H_set, lbl in [
        ([1/80, 1/160, 1/240],       "(80, 160, 240)"),
        ([1/80, 1/160, 1/320],       "(80, 160, 320)"),
        ([1/160, 1/320, 1/640],      "(160, 320, 640)"),
        ([1/40, 1/80, 1/160, 1/240], "(40, 80, 160, 240)"),
    ]:
        se_s1 = fisher_se(H_set, True, True, 1)
        se_s2 = fisher_se(H_set, True, True, 2)
        print(f"    1/H={lbl:18s}: [+dc2] 3sig={(gap_boot/3)/se_s1[3]:.3f}%, 5sig={(gap_boot/5)/se_s1[3]:.3f}% | "
              f"[+dc2,dc3] 3sig={(gap_boot/3)/se_s2[3]:.3f}%, 5sig={(gap_boot/5)/se_s2[3]:.3f}%")


def main():
    t0 = time.time()
    run_section_1()
    run_section_2()
    run_section_3()
    run_section_4()
    run_section_5()
    dt = time.time() - t0
    print("\n" + "=" * 78)
    print(f"ALL VERIFICATION CHECKS PASSED (elapsed {dt:.2f}s).")
    print("=" * 78)


if __name__ == "__main__":
    main()
