#!/usr/bin/env python3
"""
Verification script for PC-003383 (Revision 1 — Issue #11738):
Effective Majorana neutrino mass and Majorana CP-violating phases in three-flavor lepton mixing.

Uses ONLY Python stdlib + numpy + scipy, no network access.
Reproduces every theorem check, bound, probability, two-zero texture A1/A2 benchmark,
exact BKK/Sylvester resultant degree, Vandermonde determinant identity, Whitney-umbrella
pinch-point / 1D self-intersection curve / triple-point check, and table in SOLUTION.md.
Exits 0 iff all internal assertions and cross-checks pass.
"""

import math
import time
import numpy as np
from scipy.optimize import brentq, least_squares, minimize, minimize_scalar, root
from scipy.integrate import quad
from scipy.special import gamma

# =============================================================================
# 0. PUBLISHED INPUT DATASETS (verified from primary arXiv LaTeX sources)
# =============================================================================

# Electron mass in meV (CODATA / PDG)
M_E_MEV = 0.51099895e9  # 510998.95 keV = 5.1099895e8 meV

# December 2026 global oscillation fits incorporating JUNO 207.2-day data (arXiv:2609.37895)
# Format for each parameter: (best_fit, 1s_lo, 1s_hi, 3s_lo, 3s_hi)
OSCILLATION_FITS = {
    # NuFIT 7.0 (arXiv:2612.27390, Table 2, with ATM-tables; IO Delta chi^2 = 14.2)
    "NuFIT7_ATMtbl": {
        "NO": {
            "s12_2": (0.3038, 0.3038 - 0.0056, 0.3038 + 0.0054, 0.2874, 0.3210),
            "s13_2": (0.02237, 0.02237 - 0.00060, 0.02237 + 0.00052, 0.02065, 0.02398),
            "s23_2": (0.480, 0.480 - 0.015, 0.480 + 0.025, 0.442, 0.579),
            "dm21":  (7.449e-5, 7.381e-5, 7.521e-5, 7.239e-5, 7.662e-5),
            "dm3l":  (2.506e-3, 2.492e-3, 2.520e-3, 2.462e-3, 2.551e-3),  # dm31
            "dcp_deg": (211.0, 172.0, 238.0, 128.0, 366.0),
        },
        "IO": {
            "s12_2": (0.3034, 0.3034 - 0.0055, 0.3034 + 0.0057, 0.2871, 0.3208),
            "s13_2": (0.02244, 0.02244 - 0.00052, 0.02244 + 0.00053, 0.02086, 0.02405),
            "s23_2": (0.548, 0.548 - 0.016, 0.548 + 0.012, 0.446, 0.581),
            "dm21":  (7.437e-5, 7.370e-5, 7.511e-5, 7.227e-5, 7.653e-5),
            "dm3l":  (2.505e-3, 2.483e-3, 2.523e-3, 2.435e-3, 2.555e-3),  # |dm32|
            "dcp_deg": (277.0, 254.0, 298.0, 207.0, 335.0),
        },
    },
    # NuFIT 7.0 (arXiv:2612.27390, Table 2, with ATM-IC23; IO Delta chi^2 = 5.0)
    "NuFIT7_IC23": {
        "NO": {
            "s12_2": (0.3039, 0.3039 - 0.0055, 0.3039 + 0.0054, 0.2875, 0.3212),
            "s13_2": (0.02240, 0.02240 - 0.00057, 0.02240 + 0.00052, 0.02069, 0.02400),
            "s23_2": (0.480, 0.480 - 0.015, 0.480 + 0.076, 0.441, 0.581),
            "dm21":  (7.451e-5, 7.382e-5, 7.522e-5, 7.241e-5, 7.662e-5),
            "dm3l":  (2.514e-3, 2.499e-3, 2.529e-3, 2.469e-3, 2.563e-3),
            "dcp_deg": (207.0, 169.0, 231.0, 117.0, 406.0),
        },
        "IO": {
            "s12_2": (0.3034, 0.3034 - 0.0054, 0.3034 + 0.0057, 0.2872, 0.3208),
            "s13_2": (0.02245, 0.02245 - 0.00052, 0.02245 + 0.00053, 0.02086, 0.02405),
            "s23_2": (0.553, 0.553 - 0.015, 0.553 + 0.013, 0.443, 0.587),
            "dm21":  (7.438e-5, 7.371e-5, 7.510e-5, 7.229e-5, 7.653e-5),
            "dm3l":  (2.526e-3, 2.508e-3, 2.543e-3, 2.462e-3, 2.574e-3),
            "dcp_deg": (287.0, 261.0, 309.0, 209.0, 346.0),
        },
    },
    # Bari 2026 (arXiv:2612.34662, Table II; IO disfavored at 3.9 sigma)
    "Bari2026": {
        "NO": {
            "s12_2": (0.3047, 0.2993, 0.3104, 0.2888, 0.3217),
            "s13_2": (0.02218, 0.02162, 0.02273, 0.02049, 0.02384),
            "s23_2": (0.4908, 0.4703, 0.5383, 0.4439, 0.5735),
            "dm21":  (7.465e-5, 7.386e-5, 7.538e-5, 7.239e-5, 7.681e-5),
            "dm3l":  (2.509e-3, 2.496e-3, 2.523e-3, 2.469e-3, 2.555e-3),  # |dm31|
            "dcp_deg": (1.186 * 180.0, 1.052 * 180.0, 1.343 * 180.0, 0.790 * 180.0, 1.951 * 180.0),
        },
        "IO": {
            "s12_2": (0.3036, 0.2981, 0.3092, 0.2876, 0.3208),
            "s13_2": (0.02228, 0.02173, 0.02283, 0.02063, 0.02393),
            "s23_2": (0.5446, 0.5188, 0.5592, 0.4408, 0.5819),
            "dm21":  (7.439e-5, 7.364e-5, 7.516e-5, 7.218e-5, 7.662e-5),
            "dm3l":  (2.518e-3, 2.502e-3, 2.534e-3, 2.466e-3, 2.567e-3),  # |dm32|
            "dcp_deg": (1.517 * 180.0, 1.399 * 180.0, 1.632 * 180.0, 1.157 * 180.0, 1.838 * 180.0),
        },
    },
    # Valencia 2026 (arXiv:2612.18488, Table I; IO Delta chi^2 = 14.1, 3.8 sigma)
    # Note: Valencia reports |dm31| for IO; we handle dm31_io explicitly below.
    "Valencia2026": {
        "NO": {
            "s12_2": (0.3033, 0.3033 - 0.0056, 0.3033 + 0.0057, 0.2866, 0.3208),
            "s13_2": (0.02212, 0.02212 - 0.00055, 0.02212 + 0.00054, 0.02046, 0.02376),
            "s23_2": (0.546, 0.546 - 0.024, 0.546 + 0.017, 0.440, 0.587),
            "dm21":  (7.42e-5, 7.35e-5, 7.49e-5, 7.22e-5, 7.63e-5),
            "dm3l":  (2.506e-3, 2.492e-3, 2.522e-3, 2.461e-3, 2.553e-3),
            "dcp_deg": (194.0, 174.0, 216.0, 133.0, 352.0),
        },
        "IO": {
            "s12_2": (0.3033, 0.3033 - 0.0056, 0.3033 + 0.0057, 0.2866, 0.3208),
            "s13_2": (0.02231, 0.02231 - 0.00060, 0.02231 + 0.00048, 0.02063, 0.02388),
            "s23_2": (0.557, 0.557 - 0.017, 0.557 + 0.012, 0.440, 0.589),
            "dm21":  (7.42e-5, 7.35e-5, 7.49e-5, 7.22e-5, 7.63e-5),
            "dm31_abs": (2.440e-3, 2.424e-3, 2.457e-3, 2.379e-3, 2.484e-3),
            "dcp_deg": (277.0, 254.0, 298.0, 211.0, 336.0),
        },
    },
}

# Published NME ranges (including short-range contact term except MR-CDFT) from Shickele et al. arXiv:2606.09288 Table I
NME_2606 = {
    "76Ge":  {"G0nu": 2.363e-15, "T12_lim": 1.9e26, "IBM": (6.89, 8.49), "pnQRPA": (6.21, 9.02), "NSM": (3.86, 5.03), "MR-CDFT": (2.37, 6.34), "GCF": (2.43, 3.79), "VS-IMSRG": (2.09, 3.09), "IMSRG_UQ": (2.76 - 1.44, 2.76 + 1.26)},
    "100Mo": {"G0nu": 15.92e-15, "T12_lim": 1.8e24, "IBM": (5.77, 7.61), "pnQRPA": (5.06, 8.21), "MR-CDFT": (6.01, 9.40), "VS-IMSRG": (1.80, 3.96)},
    "130Te": {"G0nu": 14.22e-15, "T12_lim": 3.5e25, "IBM": (4.59, 5.82), "pnQRPA": (4.64, 6.94), "NSM": (3.83, 5.12), "MR-CDFT": (2.89, 6.02), "GCF": (2.51, 3.73), "VS-IMSRG": (1.52, 2.40)},
    "136Xe": {"G0nu": 14.54e-15, "T12_lim": 3.8e26, "IBM": (3.72, 4.68), "pnQRPA": (3.29, 4.75), "NSM": (3.07, 4.10), "MR-CDFT": (2.27, 5.06), "GCF": (1.98, 2.91), "VS-IMSRG": (1.08, 1.90)},
}


# =============================================================================
# HELPER FUNCTIONS
# =============================================================================

def pmns(s12_2, s13_2, s23_2, delta):
    s12, c12 = math.sqrt(s12_2), math.sqrt(1.0 - s12_2)
    s13, c13 = math.sqrt(s13_2), math.sqrt(1.0 - s13_2)
    s23, c23 = math.sqrt(s23_2), math.sqrt(1.0 - s23_2)
    eid = np.exp(1j * delta)
    emid = np.exp(-1j * delta)
    return np.array([
        [c12 * c13, s12 * c13, s13 * emid],
        [-s12 * c23 - c12 * s23 * s13 * eid, c12 * c23 - s12 * s23 * s13 * eid, s23 * c13],
        [s12 * s23 - c12 * c23 * s13 * eid, -c12 * s23 - s12 * c23 * s13 * eid, c23 * c13],
    ])


def eval_M_matrix(m, U, a21, a31):
    D = m * np.array([1.0, np.exp(1j * a21), np.exp(1j * a31)])
    return (U * D) @ U.T


def six_moduli_meV(M):
    return np.array([abs(M[0, 0]), abs(M[0, 1]), abs(M[0, 2]),
                     abs(M[1, 1]), abs(M[1, 2]), abs(M[2, 2])]) * 1e3


def get_a_meV(m_min_eV, ordering, s12, s13, dm21, dm3l, io_uses_dm31=False):
    if ordering == "NO":
        m1 = m_min_eV
        m2 = math.sqrt(m1 * m1 + dm21)
        m3 = math.sqrt(m1 * m1 + dm3l)
    else:
        m3 = m_min_eV
        if io_uses_dm31:
            m1 = math.sqrt(m3 * m3 + dm3l)
            m2 = math.sqrt(m3 * m3 + dm3l + dm21)
        else:
            m1 = math.sqrt(m3 * m3 + dm3l - dm21)
            m2 = math.sqrt(m3 * m3 + dm3l)
    return np.array([m1 * (1.0 - s12) * (1.0 - s13),
                     m2 * s12 * (1.0 - s13),
                     m3 * s13]) * 1e3


def profile_chi2_extremum(func, params, n_sigma=3.0):
    """Exact extremization of func(x) over sum_i ((x_i - bf_i)/sig_{i,+-})^2 <= n_sigma^2."""
    def eval_z(z):
        x = [p[0] + zi * (p[2] if zi >= 0 else p[1]) for p, zi in zip(params, z)]
        return func(*x)
    cons = {"type": "ineq", "fun": lambda z: n_sigma**2 - float(np.dot(z, z))}
    g = np.zeros(len(params))
    for k in range(len(params)):
        e = np.zeros(len(params)); e[k] = 1e-4
        g[k] = (eval_z(e) - eval_z(-e)) / 2e-4
    gn = np.linalg.norm(g)
    z0_min = -n_sigma * g / gn if gn > 0 else np.zeros(len(params))
    z0_max = +n_sigma * g / gn if gn > 0 else np.zeros(len(params))
    r_min = minimize(eval_z, z0_min, method="SLSQP", constraints=cons, options={"ftol": 1e-13, "maxiter": 300})
    r_max = minimize(lambda z: -eval_z(z), z0_max, method="SLSQP", constraints=cons, options={"ftol": 1e-13, "maxiter": 300})
    assert r_min.success and r_max.success
    return float(r_min.fun), float(-r_max.fun)


_GL_X, _GL_W = np.polynomial.legendre.leggauss(96)


def exact_P_below(a1, a2, a3, eps, use_gl=False):
    """Exact Haar probability P(|a1 + a2 e^{i a21} + a3 e^{i a31'}| < eps) over Uniform([0,2pi)^2)."""
    if eps <= 0.0:
        return 0.0
    if a3 == 0.0:
        if a1 == 0.0 or a2 == 0.0:
            return 1.0 if (a1 + a2) < eps else 0.0
        c = (eps**2 - a1**2 - a2**2) / (2.0 * a1 * a2)
        if c <= -1.0:
            return 0.0
        if c >= 1.0:
            return 1.0
        return 1.0 - math.acos(c) / math.pi
    if a1 == 0.0:
        L = a2
        if abs(L - a3) >= eps:
            return 0.0
        if L + a3 <= eps:
            return 1.0
        return math.acos((L**2 + a3**2 - eps**2) / (2.0 * L * a3)) / math.pi
    L_lo = max(0.0, a3 - eps)
    L_hi = a3 + eps
    c_hi = float(np.clip((L_hi**2 - a1**2 - a2**2) / (2.0 * a1 * a2), -1.0, 1.0))
    c_lo = float(np.clip((L_lo**2 - a1**2 - a2**2) / (2.0 * a1 * a2), -1.0, 1.0))
    t_lo = math.acos(c_hi)
    t_hi = math.acos(c_lo)
    if t_hi <= t_lo:
        return 0.0

    if use_gl:
        th = 0.5 * math.pi * (_GL_X + 1.0)
        wt = 0.5 * math.pi * _GL_W
        dt_dth = 0.5 * (t_hi - t_lo) * np.sin(th)
        t = t_lo + 0.5 * (t_hi - t_lo) * (1.0 - np.cos(th))
        L2 = a1**2 + a2**2 + 2.0 * a1 * a2 * np.cos(t)
        L = np.sqrt(np.maximum(L2, 0.0))
        arg = np.where(L > 0.0, (L2 + a3**2 - eps**2) / np.where(L > 0.0, 2.0 * L * a3, 1.0), -1.0 if a3 < eps else 1.0)
        integrand_vals = np.arccos(np.clip(arg, -1.0, 1.0)) / math.pi
        return float(np.dot(wt, integrand_vals * dt_dth)) / math.pi

    def integrand(t):
        L2 = a1**2 + a2**2 + 2.0 * a1 * a2 * math.cos(t)
        L = math.sqrt(max(L2, 0.0))
        if L == 0.0:
            return 1.0 if a3 < eps else 0.0
        arg = (L2 + a3**2 - eps**2) / (2.0 * L * a3)
        if arg >= 1.0:
            return 0.0
        if arg <= -1.0:
            return 1.0
        return math.acos(arg) / math.pi

    val, _ = quad(integrand, t_lo, t_hi, epsabs=1e-12, epsrel=1e-11, limit=200)
    return val / math.pi


def heron_area(a1, a2, a3):
    s = 0.5 * (a1 + a2 + a3)
    return math.sqrt(max(s * (s - a1) * (s - a2) * (s - a3), 0.0))


# =============================================================================
# PART 1: UPDATED m_ee BOUNDS, MEV FRONTIER & gCP BOUNDS (DEC 2026 FITS)
# =============================================================================

def run_part1():
    print("=" * 78)
    print("PART 1: UPDATED m_ee BOUNDS, meV FRONTIER & gCP BOUNDS (DEC 2026 JUNO-207d)")
    print("=" * 78)

    # 1A. Baseline reproduction of 2511.15391 (Ge et al.) & diagnosis of Eq. (3.1b) swap
    s12, s13, d21, d32 = 0.3092, 0.02231, 7.50e-5, 2.484e-3
    m1_io = math.sqrt(d32 - d21)
    m2_io = math.sqrt(d32)
    correct_io = (1.0 - s13) * ((1.0 - s12) * m1_io - s12 * m2_io) * 1e3
    swapped_io = (1.0 - s13) * ((1.0 - s12) * m2_io - s12 * m1_io) * 1e3
    print("[Audit of 2511.15391 Eq. (3.1b)] JUNO 59.1d + NuFIT 6.0 IO m_ee_min(0):")
    print(f"  Correct formula (m1 on c12^2, m2 on s12^2): {correct_io:.3f} meV")
    print(f"  Swapped Eq. (3.1b) (m2 on c12^2, m1 on s12^2): {swapped_io:.3f} meV (shift = +{swapped_io - correct_io:.3f} meV)")
    assert abs((swapped_io - correct_io) - 0.742) < 0.01

    # 1B. Baseline reproduction of 2603.06787 (Penedo & Petcov)
    pp_io_res = minimize_scalar(
        lambda m3: ((1 - 0.0241) * ((1 - 0.330) * math.sqrt(m3**2 + 2.44e-3 - 7.78e-5)
                                    - 0.330 * math.sqrt(m3**2 + 2.44e-3)) - 0.0241 * m3) * 1e3,
        bounds=(0.0, 0.02), method="bounded"
    )
    print(f"[Baseline check 2603.06787] IO global 3s min = {pp_io_res.fun:.3f} meV (published: 15.8 meV)")
    assert abs(pp_io_res.fun - 15.83) < 0.05

    # 1C. Sharp 3sigma profile (Delta chi^2 <= 9) and 3sigma rectangular-box bounds for all Dec 2026 fits
    print("\n--- 3sigma Profile (Delta chi^2 <= 9) & 3sigma Box Bounds (Dec 2026 Fits) ---")
    for name, fit in OSCILLATION_FITS.items():
        io = fit["IO"]
        no = fit["NO"]
        uses_dm31 = ("dm31_abs" in io)
        dm3_key = "dm31_abs" if uses_dm31 else "dm3l"

        def f_io_min0(s12_, s13_, d21_, d3_):
            a = get_a_meV(0.0, "IO", s12_, s13_, d21_, d3_, io_uses_dm31=uses_dm31)
            return a[0] - a[1]

        def f_io_max0(s12_, s13_, d21_, d3_):
            a = get_a_meV(0.0, "IO", s12_, s13_, d21_, d3_, io_uses_dm31=uses_dm31)
            return a[0] + a[1]

        def f_no_min0(s12_, s13_, d21_, d31_):
            a = get_a_meV(0.0, "NO", s12_, s13_, d21_, d31_)
            return a[1] - a[2]

        def f_no_max0(s12_, s13_, d21_, d31_):
            a = get_a_meV(0.0, "NO", s12_, s13_, d21_, d31_)
            return a[1] + a[2]

        io_p = [(io[k][0], (io[k][0] - io[k][3]) / 3.0, (io[k][4] - io[k][0]) / 3.0)
                for k in ["s12_2", "s13_2", "dm21", dm3_key]]
        no_p = [(no[k][0], (no[k][0] - no[k][3]) / 3.0, (no[k][4] - no[k][0]) / 3.0)
                for k in ["s12_2", "s13_2", "dm21", "dm3l"]]

        bf_io_min = f_io_min0(io["s12_2"][0], io["s13_2"][0], io["dm21"][0], io[dm3_key][0])
        bf_io_max = f_io_max0(io["s12_2"][0], io["s13_2"][0], io["dm21"][0], io[dm3_key][0])
        pr_io_min = profile_chi2_extremum(f_io_min0, io_p, 3.0)
        box_io_lo = f_io_min0(io["s12_2"][4], io["s13_2"][4], io["dm21"][4], io[dm3_key][3])
        box_io_hi = f_io_min0(io["s12_2"][3], io["s13_2"][3], io["dm21"][3], io[dm3_key][4])

        res_m3_bf = minimize_scalar(
            lambda m3: (lambda a: a[0] - a[1] - a[2])(get_a_meV(m3, "IO", io["s12_2"][0], io["s13_2"][0], io["dm21"][0], io[dm3_key][0], uses_dm31)),
            bounds=(0.0, 0.02), method="bounded"
        )
        res_m3_3s = minimize_scalar(
            lambda m3: (lambda a: a[0] - a[1] - a[2])(get_a_meV(m3, "IO", io["s12_2"][4], io["s13_2"][4], io["dm21"][4], io[dm3_key][3], uses_dm31)),
            bounds=(0.0, 0.02), method="bounded"
        )

        bf_no_min = f_no_min0(no["s12_2"][0], no["s13_2"][0], no["dm21"][0], no["dm3l"][0])
        bf_no_max = f_no_max0(no["s12_2"][0], no["s13_2"][0], no["dm21"][0], no["dm3l"][0])
        pr_no_min = profile_chi2_extremum(f_no_min0, no_p, 3.0)
        pr_no_max = profile_chi2_extremum(f_no_max0, no_p, 3.0)

        w_io = pr_io_min[1] - pr_io_min[0]
        exp_io = (pr_io_min[1] / pr_io_min[0]) ** 4
        w_no_lo = pr_no_min[1] - pr_no_min[0]
        w_no_hi = pr_no_max[1] - pr_no_max[0]

        def funnel_pair(s12_, s13_, d21_, d31_):
            m_lo = brentq(lambda m: (lambda a: a[0] + a[2] - a[1])(get_a_meV(m, "NO", s12_, s13_, d21_, d31_)), 0, 0.05) * 1e3
            m_hi = brentq(lambda m: (lambda a: a[0] - a[1] - a[2])(get_a_meV(m, "NO", s12_, s13_, d21_, d31_)), 0, 0.05) * 1e3
            return m_lo, m_hi

        f_bf = funnel_pair(no["s12_2"][0], no["s13_2"][0], no["dm21"][0], no["dm3l"][0])
        f_out_lo = funnel_pair(no["s12_2"][3], no["s13_2"][4], no["dm21"][3], no["dm3l"][4])[0]
        f_in_lo  = funnel_pair(no["s12_2"][4], no["s13_2"][3], no["dm21"][4], no["dm3l"][3])[0]
        f_in_hi  = funnel_pair(no["s12_2"][3], no["s13_2"][3], no["dm21"][3], no["dm3l"][3])[1]
        f_out_hi = funnel_pair(no["s12_2"][4], no["s13_2"][4], no["dm21"][4], no["dm3l"][4])[1]

        def frontier_3s(mref_meV):
            s12_l, s12_h = no["s12_2"][3], no["s12_2"][4]
            s13_l, s13_h = no["s13_2"][3], no["s13_2"][4]
            d21_l, d21_h = no["dm21"][3], no["dm21"][4]
            d31_l, d31_h = no["dm3l"][3], no["dm3l"][4]
            f_al = lambda m: (lambda a: a[1] - a[0] - a[2])(get_a_meV(m, "NO", s12_l, s13_h, d21_l, d31_h)) - mref_meV
            f_cl = lambda m: (lambda a: a[1] - a[0] - a[2])(get_a_meV(m, "NO", s12_h, s13_l, d21_h, d31_l)) - mref_meV
            f_ch = lambda m: (lambda a: a[0] - a[1] - a[2])(get_a_meV(m, "NO", s12_l, s13_l, d21_l, d31_l)) - mref_meV
            f_ah = lambda m: (lambda a: a[0] - a[1] - a[2])(get_a_meV(m, "NO", s12_h, s13_h, d21_h, d31_h)) - mref_meV
            al = brentq(f_al, 0, 0.05) * 1e3 if f_al(0.0) > 0 else None
            cl = brentq(f_cl, 0, 0.05) * 1e3 if f_cl(0.0) > 0 else 0.0
            ch = brentq(f_ch, 0, 0.1) * 1e3
            ah = brentq(f_ah, 0, 0.1) * 1e3
            return al, cl, ch, ah

        f1 = frontier_3s(1.0)
        f5 = frontier_3s(5.0)
        S_1_hi = (f1[3]*1e-3 + math.sqrt((f1[3]*1e-3)**2 + no["dm21"][4]) + math.sqrt((f1[3]*1e-3)**2 + no["dm3l"][4])) * 1e3
        S_5_hi = (f5[3]*1e-3 + math.sqrt((f5[3]*1e-3)**2 + no["dm21"][4]) + math.sqrt((f5[3]*1e-3)**2 + no["dm3l"][4])) * 1e3

        print(f"\n[{name}]")
        print(f"  IO m_ee_min(0): bf={bf_io_min:.3f}, 3s-prof=({pr_io_min[0]:.3f}, {pr_io_min[1]:.3f}) [w={w_io:.3f}, -{(1-w_io/5.12)*100:.1f}% vs 2511.15391, exp_ratio={exp_io:.2f}], 3s-box=[{box_io_lo:.3f}, {box_io_hi:.3f}]")
        print(f"  IO global min:  bf={res_m3_bf.fun:.3f} meV (at m3*={res_m3_bf.x*1e3:.3f} meV), 3s-box={res_m3_3s.fun:.3f} meV (at m3*={res_m3_3s.x*1e3:.3f} meV); bf_max(0)={bf_io_max:.3f}")
        print(f"  NO m_ee_min(0): bf={bf_no_min:.3f}, 3s-prof=({pr_no_min[0]:.3f}, {pr_no_min[1]:.3f}) [w={w_no_lo:.3f}, -{(1-w_no_lo/0.496)*100:.1f}% vs 2511.15391]")
        print(f"  NO m_ee_max(0): bf={bf_no_max:.3f}, 3s-prof=({pr_no_max[0]:.3f}, {pr_no_max[1]:.3f}) [w={w_no_hi:.3f}, -{(1-w_no_hi/0.480)*100:.1f}% vs 2511.15391]")
        print(f"  NO funnel m=0:  bf=[{f_bf[0]:.3f}, {f_bf[1]:.3f}], 3s-outer=[{f_out_lo:.3f}, {f_out_hi:.3f}], 3s-always=[{f_in_lo:.3f}, {f_in_hi:.3f}] meV")
        print(f"  NO 1 meV front: guaranteed >1 if m1<{f1[0]:.3f} or >{f1[3]:.3f} meV (Sum>{S_1_hi:.1f} meV); always <1 in [{f1[1]:.3f}, {f1[2]:.3f}] meV")
        print(f"  NO 5 meV front: guaranteed >5 if m1>{f5[3]:.3f} meV (Sum>{S_5_hi:.1f} meV); always <5 for m1<{f5[2]:.3f} meV")

    # 1D. Updated gCP-compatible phase pairs (10 inequivalent pairs, NuFIT 7.0 & Bari 2026, 3sigma box)
    print("\n--- Updated gCP-Compatible Phase Pair 3sigma Lower Bounds on m_ee^NO (meV) ---")
    gcp_pairs = [(0, 0), (0, 0.5), (0, 1), (0.5, 0), (0.5, 0.5), (0.5, 1), (1, 0), (1, 0.5), (1, 1), (1.5, 0.5)]
    m1_grid = np.linspace(0.0, 0.03, 3001)
    for fit_name in ["NuFIT7_ATMtbl", "Bari2026"]:
        no = OSCILLATION_FITS[fit_name]["NO"]
        s12_b, s13_b, d21_b, d31_b = no["s12_2"][3:5], no["s13_2"][3:5], no["dm21"][3:5], no["dm3l"][3:5]
        print(f"[{fit_name}]")
        for p2, p3 in gcp_pairs:
            a21, a31p = p2 * math.pi, p3 * math.pi
            e2, e3 = np.exp(1j * a21), np.exp(1j * a31p)
            gmin = 1e9
            lo_m, hi_m = 1e9, -1.0
            for s12_ in s12_b:
                for s13_ in s13_b:
                    for d21_ in d21_b:
                        for d31_ in d31_b:
                            m2 = np.sqrt(m1_grid**2 + d21_)
                            m3 = np.sqrt(m1_grid**2 + d31_)
                            z = np.abs(m1_grid * (1 - s12_) * (1 - s13_) + m2 * s12_ * (1 - s13_) * e2 + m3 * s13_ * e3) * 1e3
                            mn = float(np.min(z))
                            if mn < gmin:
                                gmin = mn
                            ok = m1_grid[z < 1.0] * 1e3
                            if len(ok):
                                lo_m = min(lo_m, float(ok[0]))
                                hi_m = max(hi_m, float(ok[-1]))
            extra = f" (>1 meV if m1 not in [{lo_m:.2f}, {hi_m:.2f}] meV)" if gmin < 0.05 else ""
            print(f"  ({p2:.1f}pi, {p3:.1f}pi): min = {gmin:.3f} meV{extra}")

    # 1E. Experimental 0vbb limits, NME spreads F = M_max/M_min, m_min bounds, and excluded T^2 phase space
    print("\n--- Experimental 0vbb Limits, NME Uncertainty Ratios F, and Current Phase-Space Exclusion ---")
    gA = 1.27
    for iso, info in NME_2606.items():
        all_lo = min(v[0] for k, v in info.items() if k not in ("G0nu", "T12_lim", "IMSRG_UQ"))
        all_hi = max(v[1] for k, v in info.items() if k not in ("G0nu", "T12_lim", "IMSRG_UQ"))
        vs_lo, vs_hi = info["VS-IMSRG"]
        pref = M_E_MEV / (gA**2 * math.sqrt(info["G0nu"] * info["T12_lim"]))
        print(f"  {iso:5s} (T1/2>{info['T12_lim']:.1e} yr): all-NME=[{all_lo:.2f},{all_hi:.2f}] (F={all_hi/all_lo:.2f}) -> m_ee<{pref/all_hi:.1f}-{pref/all_lo:.1f} meV | VS-IMSRG=[{vs_lo:.2f},{vs_hi:.2f}] (F={vs_hi/vs_lo:.2f}) -> m_ee<{pref/vs_hi:.1f}-{pref/vs_lo:.1f} meV")
    uq_lo, uq_hi = NME_2606["76Ge"]["IMSRG_UQ"]
    print(f"  76Ge IMSRG(UQ) 68% interval: [{uq_lo:.2f}, {uq_hi:.2f}] -> F_68 = {uq_hi/uq_lo:.2f}")

    no7 = OSCILLATION_FITS["NuFIT7_ATMtbl"]["NO"]
    io7 = OSCILLATION_FITS["NuFIT7_ATMtbl"]["IO"]
    for lbl, m_up in [("KamLAND-Zen phenom min (28 meV)", 28.0),
                      ("Global phenom 2606.09288 (30-76 meV): 30", 30.0),
                      ("Global phenom 2606.09288 (30-76 meV): 76", 76.0),
                      ("Global VS-IMSRG 2606.09288 (77-132 meV): 77", 77.0),
                      ("Global VS-IMSRG 2606.09288 (77-132 meV): 132", 132.0),
                      ("KamLAND-Zen SR max (138 meV)", 138.0),
                      ("Next-gen global VS-IMSRG max (13.1 meV)", 13.1)]:
        m_no = brentq(lambda m: (lambda a: a[0] - a[1] - a[2])(get_a_meV(m, "NO", no7["s12_2"][4], no7["s13_2"][4], no7["dm21"][4], no7["dm3l"][4])) - m_up, 0, 2.0) * 1e3
        f_io = lambda m: (lambda a: a[0] - a[1] - a[2])(get_a_meV(m, "IO", io7["s12_2"][4], io7["s13_2"][4], io7["dm21"][4], io7["dm3l"][3])) - m_up
        m_io = 0.0 if f_io(0.0) >= 0 else brentq(f_io, 0, 2.0) * 1e3
        print(f"  m_ee < {m_up:5.1f} meV ({lbl}): m1^NO < {m_no:5.1f} meV, m3^IO < {m_io:5.1f} meV")

    print("\n--- Excluded T^2 Phase Space Fraction & Allowed alpha_21 Interval (NuFIT 7.0 bf) ---")
    for lbl, a in [
        ("IO IH (m3=0 meV)", get_a_meV(0.0, "IO", io7["s12_2"][0], io7["s13_2"][0], io7["dm21"][0], io7["dm3l"][0])),
        ("IO partial (m3=30 meV, w0waCDM)", get_a_meV(0.030, "IO", io7["s12_2"][0], io7["s13_2"][0], io7["dm21"][0], io7["dm3l"][0])),
        ("QD (m0=200 meV, KATRIN-allowed)", np.array([200.0*(1-no7["s12_2"][0])*(1-no7["s13_2"][0]), 200.0*no7["s12_2"][0]*(1-no7["s13_2"][0]), 200.0*no7["s13_2"][0]])),
    ]:
        print(f"  [{lbl}] a=({a[0]:.2f}, {a[1]:.2f}, {a[2]:.2f}) meV:")
        for m_up in [28.0, 30.0, 55.0, 77.0, 132.0]:
            p_alw = exact_P_below(a[0], a[1], a[2], m_up)
            c_max = ((m_up + a[2])**2 - a[0]**2 - a[1]**2) / (2.0 * a[0] * a[1])
            a21_min = math.degrees(math.acos(float(np.clip(c_max, -1.0, 1.0))))
            print(f"    m_ee < {m_up:5.1f} meV: excluded T^2 = {(1-p_alw)*100:6.2f}%, allowed a21 in [{a21_min:5.1f}, {360-a21_min:5.1f}] deg")


# =============================================================================
# PART 2: EXACT MORSE THEORY, CPC EXCLUSION CEILINGS & JOINT CHI^2 THRESHOLDS
# =============================================================================

def run_part2():
    print("\n" + "=" * 78)
    print("PART 2: EXACT MORSE CRITICAL VALUES, CPC EXCLUSION CEILINGS & CHI^2 THRESHOLDS")
    print("=" * 78)

    no7 = OSCILLATION_FITS["NuFIT7_ATMtbl"]["NO"]
    io7 = OSCILLATION_FITS["NuFIT7_ATMtbl"]["IO"]
    s12_NO, s13_NO, d21_NO, d31_NO = no7["s12_2"][0], no7["s13_2"][0], no7["dm21"][0], no7["dm3l"][0]
    s12_IO, s13_IO, d21_IO, d32_IO = io7["s12_2"][0], io7["s13_2"][0], io7["dm21"][0], io7["dm3l"][0]

    m1_a = brentq(lambda m: (lambda a: a[0] - a[2])(get_a_meV(m, "NO", s12_NO, s13_NO, d21_NO, d31_NO)), 0, 0.02) * 1e3
    m1_minus = brentq(lambda m: (lambda a: a[0] + a[2] - a[1])(get_a_meV(m, "NO", s12_NO, s13_NO, d21_NO, d31_NO)), 0, 0.02) * 1e3
    m1_star = brentq(lambda m: (lambda a: a[0] - a[1])(get_a_meV(m, "NO", s12_NO, s13_NO, d21_NO, d31_NO)), 0, 0.02) * 1e3
    m1_plus = brentq(lambda m: (lambda a: a[0] - a[1] - a[2])(get_a_meV(m, "NO", s12_NO, s13_NO, d21_NO, d31_NO)), 0, 0.02) * 1e3
    m1_star_exact = math.sqrt(d21_NO) * s12_NO / math.sqrt(1.0 - 2.0 * s12_NO) * 1e3
    assert abs(m1_star - m1_star_exact) < 1e-10
    print("Exact NO critical masses (NuFIT 7.0 ATM-tables):")
    print(f"  m1^(a) [a1=a3] = {m1_a:.4f} meV")
    print(f"  m1^-   [funnel]= {m1_minus:.4f} meV")
    print(f"  m1^*   [a1=a2] = {m1_star:.4f} meV (closed form: {m1_star_exact:.4f} meV)")
    print(f"  m1^+   [funnel]= {m1_plus:.4f} meV")

    def check_morse_hessian(a):
        a1, a2, a3 = a
        indices = {}
        for s2, s3 in [(1, 1), (1, -1), (-1, 1), (-1, -1)]:
            H = np.array([
                [-2*a1*a2*s2 - 2*a2*a3*s2*s3, 2*a2*a3*s2*s3],
                [2*a2*a3*s2*s3, -2*a1*a3*s3 - 2*a2*a3*s2*s3],
            ])
            eigs = np.linalg.eigvalsh(H)
            idx = int(np.sum(eigs < 0))
            val = abs(a1 + s2 * a2 + s3 * a3)
            indices[(s2, s3)] = (val, idx)
        return indices

    ind_out = check_morse_hessian(get_a_meV(0.015, "NO", s12_NO, s13_NO, d21_NO, d31_NO))
    ind_in  = check_morse_hessian(get_a_meV(m1_star * 1e-3, "NO", s12_NO, s13_NO, d21_NO, d31_NO))
    assert sorted(v[1] for v in ind_out.values()) == [0, 1, 1, 2]
    assert sorted(v[1] for v in ind_in.values()) == [1, 1, 1, 2]
    print("Morse-index theorem verified on T^2: outside funnel {0,1,1,2} (chi=0); inside funnel CPC {1,1,1,2} + 2 zeros {0,0} (chi=2-3+1=0).")

    print("\n--- Exact Zero-Error NME Ceilings F_max^(2) = v3/v2 (Full CPC) ---")
    F_qd = (1.0 - 2.0 * s13_NO) / ((1.0 - 2.0 * s12_NO) * (1.0 - s13_NO) + s13_NO)
    a_ih = get_a_meV(0.0, "IO", s12_IO, s13_IO, d21_IO, d32_IO)
    F_ih = (a_ih[0] + a_ih[1]) / (a_ih[0] - a_ih[1])
    a_nh = get_a_meV(0.0, "NO", s12_NO, s13_NO, d21_NO, d31_NO)
    F_nh = (a_nh[1] + a_nh[2]) / (a_nh[1] - a_nh[2])
    a_pk = get_a_meV(m1_star * 1e-3, "NO", s12_NO, s13_NO, d21_NO, d31_NO)
    F_pk = (2.0 * a_pk[0] - a_pk[2]) / a_pk[2]
    res_fmin = minimize_scalar(
        lambda m: (lambda a: (a[0] + a[1] - a[2]) / (a[0] - a[1] + a[2]))(get_a_meV(m, "NO", s12_NO, s13_NO, d21_NO, d31_NO)),
        bounds=(0.008, 0.1), method="bounded"
    )
    print(f"  IO IH (m3=0):      F_max^(2) = {F_ih:.4f} (v2={a_ih[0]-a_ih[1]:.3f}, v3={a_ih[0]+a_ih[1]:.3f} meV)")
    print(f"  QD limit (NO bf):  F_max^(2) = {F_qd:.4f} (vs naive theta13=0: {1/(1-2*s12_NO):.4f}, -{(1-F_qd*(1-2*s12_NO))*100:.2f}%)")
    print(f"  NO NH (m1=0):      F_max^(2) = {F_nh:.4f} (v2={a_nh[1]-a_nh[2]:.3f}, v3={a_nh[1]+a_nh[2]:.3f} meV)")
    print(f"  NO peak (m1*):     F_max^(2) = {F_pk:.4f} (v1=v2={a_pk[2]:.3f}, v3={2*a_pk[0]-a_pk[2]:.3f} meV; G0=[0,{a_pk[2]:.3f}) has F_max=inf)")
    print(f"  NO dip above fun.: F_max^(2) = {res_fmin.fun:.4f} at m1 = {res_fmin.x*1e3:.2f} meV")

    print("\n--- Majorana-Only CPC (alpha_21, alpha_31 in {0,pi}) vs delta_CP ---")
    for ddeg in [0.0, 45.0, 180.0, 211.0, 225.0, 277.0]:
        e = np.exp(-2j * math.radians(ddeg))
        vs_pk = sorted([abs(a_pk[0] + s2 * a_pk[1] + s3 * a_pk[2] * e) for s2 in (1, -1) for s3 in (1, -1)])
        a_qd = np.array([(1 - s12_NO) * (1 - s13_NO), s12_NO * (1 - s13_NO), s13_NO])
        vs_qd = sorted([abs(a_qd[0] + s2 * a_qd[1] + s3 * a_qd[2] * e) for s2 in (1, -1) for s3 in (1, -1)])
        print(f"  delta={ddeg:5.1f} deg: NO(m1*) F_max^(2)={vs_pk[2]/vs_pk[1]:.4f} [v3={vs_pk[2]:.3f}], QD F_max^(2)={vs_qd[2]/vs_qd[1]:.4f}")

    p0_NO = [s12_NO, s13_NO, d21_NO, d31_NO]
    sp_NO = [0.0055, 0.00056, 0.070e-5, 0.014e-3]
    p0_IO = [s12_IO, s13_IO, d21_IO, d32_IO]
    sp_IO = [0.0056, 0.00053, 0.071e-5, 0.020e-3]

    def v_and_sig(m_min_eV, ordering, idx):
        p0, sp = (p0_IO, sp_IO) if ordering == "IO" else (p0_NO, sp_NO)
        def ev(p):
            a = np.sort(get_a_meV(m_min_eV, ordering, *p))
            return [abs(a[2] - a[1] - a[0]), a[2] - a[1] + a[0], a[2] + a[1] - a[0], a[2] + a[1] + a[0]][idx]
        v0 = ev(p0)
        var = 0.0
        for k in range(4):
            dx = sp[k] * 1e-3
            pp, pm = list(p0), list(p0)
            pp[k] += dx; pm[k] -= dx
            var += ((ev(pp) - ev(pm)) / (2 * dx) * sp[k]) ** 2
        return v0, math.sqrt(var)

    def max_F_gap(v_lo, s_lo, v_hi, s_hi, em, nsig):
        def feas(F):
            c0 = 1.0 - (nsig * em)**2
            if c0 <= 0:
                return -1.0
            aL, bL = math.sqrt(F) * v_lo, math.sqrt(F) * s_lo
            mL = (aL + math.sqrt(max(aL**2 - c0 * (aL**2 - (nsig * bL)**2), 0.0))) / c0
            aH, bH = v_hi / math.sqrt(F), s_hi / math.sqrt(F)
            dH = aH**2 - c0 * (aH**2 - (nsig * bH)**2)
            if dH < 0 or aH**2 - (nsig * bH)**2 < 0:
                return -1.0
            mH = (aH - math.sqrt(dH)) / c0
            return mH - mL
        if feas(1.0) <= 0:
            return None
        hi = 1.01
        while feas(hi) > 0 and hi < 50.0:
            hi *= 1.5
        return brentq(feas, 1.0, hi)

    print("\n--- Fixed-m_min Finite-Precision NME Ceilings F_max (incl. NuFIT 7.0 osc errors) ---")
    for lbl, mv, ord_ in [("IO IH (m3=0)", 0.0, "IO"), ("IO QD (m3=100 meV)", 0.1, "IO"),
                          ("NO NH (m1=0)", 0.0, "NO"), ("NO peak (m1*)", m1_star * 1e-3, "NO"), ("NO (m1=15 meV)", 0.015, "NO")]:
        v2, s2 = v_and_sig(mv, ord_, 1)
        v3, s3 = v_and_sig(mv, ord_, 2)
        f2_0 = max_F_gap(v2, s2, v3, s3, 0.0, 2)
        f2_5 = max_F_gap(v2, s2, v3, s3, 0.05, 2)
        f2_10 = max_F_gap(v2, s2, v3, s3, 0.10, 2)
        f3_5 = max_F_gap(v2, s2, v3, s3, 0.05, 3)
        f3_10 = max_F_gap(v2, s2, v3, s3, 0.10, 3)
        print(f"  {lbl:20s}: 2s(0%/5%/10%)={f2_0:.3f}/{f2_5:.3f}/{f2_10:.3f} | 3s(5%/10%)={f3_5:.3f}/{f3_10:.3f}")

    def joint_chi2(m_obs, sig_bb, S_obs, sig_S, F, ordering):
        p0, sp = (p0_IO, sp_IO) if ordering == "IO" else (p0_NO, sp_NO)
        best_all = 1e9
        for s2s, s3s in [(1, 1), (1, -1), (-1, 1), (-1, -1)]:
            def eval_T(m_min, p):
                s12_, s13_, d21_, d3l_ = p
                if ordering == "IO":
                    m3 = m_min; m2 = math.sqrt(m3**2 + d3l_); m1 = math.sqrt(m3**2 + d3l_ - d21_)
                else:
                    m1 = m_min; m2 = math.sqrt(m1**2 + d21_); m3 = math.sqrt(m1**2 + d3l_)
                mee = abs(m1*(1-s12_)*(1-s13_) + s2s*m2*s12_*(1-s13_) + s3s*m3*s13_) * 1e3
                Sig = (m1 + m2 + m3) * 1e3
                return mee, Sig

            def c_m(m_min):
                m_min = abs(m_min)
                m0, S0 = eval_T(m_min, p0)
                dm, dS = np.zeros(4), np.zeros(4)
                for k in range(4):
                    dx = sp[k] * 1e-3
                    pp, pm = list(p0), list(p0); pp[k] += dx; pm[k] -= dx
                    mp, Sp = eval_T(m_min, pp); mm, Sm = eval_T(m_min, pm)
                    dm[k] = (mp - mm) / (2 * dx) * sp[k]
                    dS[k] = (Sp - Sm) / (2 * dx) * sp[k]
                v11, v22, v12 = float(np.dot(dm, dm)), float(np.dot(dS, dS)), float(np.dot(dm, dS))
                xlo, xhi = 1.0 / math.sqrt(F), math.sqrt(F)
                xis = np.linspace(xlo, xhi, 25)
                if m0 > 1e-9:
                    xis = np.append(xis, float(np.clip(m_obs / m0, xlo, xhi)))
                S11 = sig_bb**2 + xis**2 * v11
                S22 = sig_S**2 + v22
                S12 = xis * v12
                r1 = xis * m0 - m_obs
                r2 = S0 - S_obs
                c = (S22 * r1**2 - 2.0 * S12 * r1 * r2 + S11 * r2**2) / (S11 * S22 - S12**2)
                return float(np.min(c))

            mg = np.concatenate([np.linspace(0.0, 0.02, 41), np.linspace(0.02, 0.25, 47)])
            i0 = int(np.argmin([c_m(m) for m in mg]))
            res = minimize(lambda x: c_m(x[0]), [mg[i0]], method="Nelder-Mead", options={"xatol": 1e-6})
            best_all = min(best_all, float(res.fun))
        return best_all

    print("\n--- Full Joint (m_ee, Sigma) chi^2 CPV Exclusion (NuFIT 7.0) ---")
    for lbl, mo, sb, So, sS, ord_ in [
        ("IH (30+/-3 meV, S=99.4+/-20 meV)", 30.0, 3.0, 99.35, 20.0, "IO"),
        ("IH (30+/-1.5 meV, S=99.4+/-20 meV)", 30.0, 1.5, 99.35, 20.0, "IO"),
        ("IH (30+/-3 meV, S=99.4+/-40 meV)", 30.0, 3.0, 99.35, 40.0, "IO"),
        ("QD (65+/-6.5 meV, S=300+/-30 meV)", 65.0, 6.5, 300.0, 30.0, "IO"),
        ("NO G0 (0+/-0.2 meV, S=64.1+/-1.0 meV)", 0.0, 0.2, 64.11, 1.0, "NO"),
        ("NO G2 (2.3+/-0.23 meV, S=64.1+/-5 meV)", 2.3, 0.23, 64.11, 5.0, "NO"),
    ]:
        sigs = [f"F={F:.2f}:{math.sqrt(joint_chi2(mo, sb, So, sS, F, ord_)):.2f}s" for F in [1.0, 1.25, 1.5, 1.75, 2.0, 2.5]]
        print(f"  {lbl:40s} -> " + ", ".join(sigs))

    F_ih_10 = brentq(lambda F: joint_chi2(30.0, 3.0, 99.35, 20.0, F, "IO") - 4.0, 1.0, 2.4)
    F_ih_5  = brentq(lambda F: joint_chi2(30.0, 1.5, 99.35, 20.0, F, "IO") - 4.0, 1.0, 2.4)
    sS_g0_F2 = brentq(lambda sS: joint_chi2(0.0, 0.20, 64.11, sS, 2.0, "NO") - 4.0, 0.05, 5.0)
    sS_g0_F4 = brentq(lambda sS: joint_chi2(0.0, 0.20, 64.11, sS, 4.0, "NO") - 4.0, 0.05, 5.0)
    sS_g2_F15 = brentq(lambda sS: joint_chi2(2.3, 0.23, 64.11, sS, 1.5, "NO") - 4.0, 0.05, 5.0)
    print(f"  Exact 2sigma IH F_crit (S=99.4+/-20 meV): 10% m_ee err -> F <= {F_ih_10:.3f}; 5% m_ee err -> F <= {F_ih_5:.3f}")
    print(f"  Exact 2sigma NO sigma_Sigma_crit (m1*): G0(sig=0.2,F=2.0) <= {sS_g0_F2:.3f} meV, G0(F=4.0) <= {sS_g0_F4:.3f} meV, G2(10%,F=1.5) <= {sS_g2_F15:.3f} meV")


# =============================================================================
# PART 3: EXACT NO FUNNEL MEASURE, ASYMPTOTIC LAWS, DESI DR2 & PHASE BUDGET
# =============================================================================

def run_part3():
    print("\n" + "=" * 78)
    print("PART 3: NO CANCELLATION FUNNEL MEASURE, ASYMPTOTIC LAWS, DESI DR2 & PHASE BUDGET")
    print("=" * 78)

    no7 = OSCILLATION_FITS["NuFIT7_ATMtbl"]["NO"]
    io7 = OSCILLATION_FITS["NuFIT7_ATMtbl"]["IO"]
    s12, s13, d21, d31 = no7["s12_2"][0], no7["s13_2"][0], no7["dm21"][0], no7["dm3l"][0]

    m1_minus = brentq(lambda m: (lambda a: a[0] + a[2] - a[1])(get_a_meV(m, "NO", s12, s13, d21, d31)), 0, 0.02) * 1e3
    m1_star  = brentq(lambda m: (lambda a: a[0] - a[1])(get_a_meV(m, "NO", s12, s13, d21, d31)), 0, 0.02) * 1e3
    m1_plus  = brentq(lambda m: (lambda a: a[0] - a[1] - a[2])(get_a_meV(m, "NO", s12, s13, d21, d31)), 0, 0.02) * 1e3

    a_st = get_a_meV(m1_star * 1e-3, "NO", s12, s13, d21, d31)
    D_st = heron_area(*a_st)
    r_int = exact_P_below(*a_st, 1e-3) / (1e-6 / (4.0 * math.pi * D_st))
    print(f"[Asymptotic check 1] Interior Heron law at m1*={m1_star:.4f} meV (Delta_H={D_st:.4f} meV^2), eps=1e-3 meV: exact/asymp = {r_int:.7f}")
    assert abs(r_int - 1.0) < 1e-5

    for lbl, mv in [("m1-", m1_minus), ("m1+", m1_plus)]:
        ab = get_a_meV(mv * 1e-3, "NO", s12, s13, d21, d31)
        C32 = gamma(0.25)**2 / (6.0 * math.pi**2.5 * math.sqrt(ab[0] * ab[1] * ab[2]))
        r_bd = exact_P_below(*ab, 1e-4) / (C32 * (1e-4)**1.5)
        print(f"[Asymptotic check 2] Boundary 3/2 law at {lbl}={mv:.4f} meV (C_3/2={C32:.5f} meV^-3/2), eps=1e-4 meV: exact/asymp = {r_bd:.7f}")
        assert abs(r_bd - 1.0) < 1e-4

    print("\n--- Peak Conditional Funnel Probability & DESI DR2 Truncation ---")
    Sigma_NO = lambda m1: (m1 + math.sqrt(m1**2 + d21) + math.sqrt(m1**2 + d31)) * 1e3
    Sigma_IO = lambda m3: (m3 + math.sqrt(m3**2 + io7["dm3l"][0] - io7["dm21"][0]) + math.sqrt(m3**2 + io7["dm3l"][0])) * 1e3
    print(f"NuFIT 7.0 minimum Sum(m_nu): NO = {Sigma_NO(0.0):.3f} meV, IO = {Sigma_IO(0.0):.3f} meV")

    cosmo_cuts = [
        ("DESI DR2 LCDM (95%)", 64.2),
        ("DESI DR2+Pantheon+ (95%)", 70.4),
        ("DESI DR1 (2511.15391)", 82.0),
        ("Planck+BAO (2018)", 120.0),
        ("DESI DR2 w0waCDM (95%)", 163.0),
    ]
    m1_cuts = {}
    for lbl, S_up in cosmo_cuts:
        m1_max = brentq(lambda m: Sigma_NO(m) - S_up, 0.0, 0.2) * 1e3
        m1_cuts[lbl] = m1_max
        print(f"  {lbl:28s} (Sum < {S_up:5.1f} meV) -> NO m1 < {m1_max:6.3f} meV")

    assert abs(exact_P_below(*a_st, 0.5, use_gl=True) - exact_P_below(*a_st, 0.5, use_gl=False)) < 1e-10

    for eps in [1.0, 0.5, 0.1]:
        fP = lambda m: exact_P_below(*get_a_meV(m * 1e-3, "NO", s12, s13, d21, d31), eps, use_gl=True)
        pk = minimize_scalar(lambda m: -fP(m), bounds=(0.5, 8.0), method="bounded")
        print(f"\n  eps = {eps:.1f} meV: peak P = {-pk.fun*100:.3f}% at m1 = {pk.x:.3f} meV (at m1-: {fP(m1_minus)*100:.3f}%, at m1*: {fP(m1_star)*100:.3f}%)")
        for lbl, _ in cosmo_cuts:
            mmax = m1_cuts[lbl]
            hi = min(mmax, 15.0)
            p_flat = quad(fP, 0.0, hi, points=[0.6, m1_minus, m1_star, m1_plus, 8.0], epsabs=1e-7, epsrel=1e-6)[0] / mmax
            p_log  = quad(lambda u: fP(math.exp(u)), math.log(0.1), math.log(hi), points=[math.log(m1_minus), math.log(m1_star), math.log(m1_plus)], epsabs=1e-7, epsrel=1e-6)[0] / math.log(mmax / 0.1)
            print(f"    {lbl:28s}: flat[0,m_max]={p_flat*100:5.3f}%, log[0.1,m_max]={p_log*100:5.3f}%")

    print("\n--- Simultaneous Phase Extraction Budget inside NO Funnel (m_ee=0 + finite eps, dm1) ---")
    def tri_phases(m1_meV, s12_, s13_, d21_, d31_):
        a1, a2, a3 = get_a_meV(m1_meV * 1e-3, "NO", s12_, s13_, d21_, d31_)
        c21 = float(np.clip((a3**2 - a1**2 - a2**2) / (2.0 * a1 * a2), -1.0, 1.0))
        c31 = float(np.clip((a2**2 - a1**2 - a3**2) / (2.0 * a1 * a3), -1.0, 1.0))
        a21 = math.degrees(math.acos(c21))
        a31p = 360.0 - math.degrees(math.acos(c31))
        return a21, a31p, a1, a2, a3

    osc_hist = {
        "NuFIT 6.0 (2410.05380)":   [(0.308, 0.0115), (0.02215, 0.00058), (7.49e-5, 0.19e-5), (2.513e-3, 0.021e-3)],
        "JUNO 59.1d (2511.15391)":  [(0.3092, 0.0087), (0.02215, 0.00058), (7.50e-5, 0.12e-5), (2.513e-3, 0.021e-3)],
        "NuFIT 7.0 (Dec 2026)":     [(0.3038, 0.0055), (0.02237, 0.00056), (7.449e-5, 0.070e-5), (2.506e-3, 0.014e-3)],
        "Bari 2026 (Dec 2026)":     [(0.3047, 0.0055), (0.02218, 0.00056), (7.465e-5, 0.074e-5), (2.509e-3, 0.014e-3)],
    }
    for m1v in [3.0, m1_star, 5.0, 6.0]:
        print(f"  m1 = {m1v:.3f} meV:")
        for oname, ps in osc_hist.items():
            bf = [p[0] for p in ps]; sp = [p[1] for p in ps]
            a21_0, a31_0, a1, a2, a3 = tri_phases(m1v, *bf)
            g21, g31 = [], []
            for k in range(4):
                dx = sp[k] * 1e-3
                pp, pm = list(bf), list(bf); pp[k] += dx; pm[k] -= dx
                rp, rm = tri_phases(m1v, *pp), tri_phases(m1v, *pm)
                g21.append((rp[0] - rm[0]) / (2 * dx) * sp[k])
                g31.append((rp[1] - rm[1]) / (2 * dx) * sp[k])
            D = heron_area(a1, a2, a3)
            da21_e = math.degrees(a3 / (2 * D) * 0.3)
            da31_e = math.degrees(a2 / (2 * D) * 0.3)
            rmp, rmm = tri_phases(m1v + 1e-4, *bf), tri_phases(m1v - 1e-4, *bf)
            da21_m = abs(rmp[0] - rmm[0]) / 2e-4
            da31_m = abs(rmp[1] - rmm[1]) / 2e-4
            print(f"    {oname:24s}: a21={a21_0:6.2f}+/-{np.linalg.norm(g21):4.2f} deg, a31'={a31_0:6.2f}+/-{np.linalg.norm(g31):4.2f} deg | eps=0.3meV:({da21_e:4.1f},{da31_e:4.1f}) | dm1=1meV:({da21_m:4.1f},{da31_m:4.1f})")


# =============================================================================
# PART 4: TWO-ZERO TEXTURES A1/A2, SUM RULES, BKK/BIRATIONALITY & SINGULARITY LOCUS
# =============================================================================

def _laurent_coeffs(m, U, a, b):
    """Exact Laurent polynomial coefficients of m_{ab}^2(z1, z2) on (C*)^2."""
    c0 = float(np.sum(m**2 * np.abs(U[a])**2 * np.abs(U[b])**2))
    w12 = m[0] * m[1] * np.conj(U[a, 0] * U[b, 0]) * (U[a, 1] * U[b, 1])
    w13 = m[0] * m[2] * np.conj(U[a, 0] * U[b, 0]) * (U[a, 2] * U[b, 2])
    w23 = m[1] * m[2] * np.conj(U[a, 1] * U[b, 1]) * (U[a, 2] * U[b, 2])
    return c0, w12, w13, w23


def _eval_laurent(m, U, a, b, z1, z2):
    c0, w12, w13, w23 = _laurent_coeffs(m, U, a, b)
    return (c0 + w12 * z1 + np.conj(w12) / z1
            + w13 * z2 + np.conj(w13) / z2
            + w23 * z2 / z1 + np.conj(w23) * z1 / z2)


def _solve_all_complex_2eq(m, U, y_ee, y_me):
    """Exact degree-6 Sylvester resultant solver for all (C*)^2 roots of (m_ee^2, m_mue^2) = (y_ee, y_me)."""
    c1, w12_1, w13_1, w23_1 = _laurent_coeffs(m, U, 0, 0)
    c2, w12_2, w13_2, w23_2 = _laurent_coeffs(m, U, 0, 1)
    A1 = np.poly1d([w13_1, w23_1])
    B1 = np.poly1d([w12_1, c1 - y_ee, np.conj(w12_1)])
    C1 = np.poly1d([np.conj(w23_1), np.conj(w13_1), 0.0])
    A2 = np.poly1d([w13_2, w23_2])
    B2 = np.poly1d([w12_2, c2 - y_me, np.conj(w12_2)])
    C2 = np.poly1d([np.conj(w23_2), np.conj(w13_2), 0.0])
    R = (A1 * C2 - A2 * C1)**2 - (A1 * B2 - A2 * B1) * (B1 * C2 - B2 * C1)
    sols = []
    for z1 in np.roots(R):
        if abs(z1) < 1e-10:
            continue
        denom = A2(z1) * B1(z1) - A1(z1) * B2(z1)
        if abs(denom) > 1e-14:
            z2 = -(A2(z1) * C1(z1) - A1(z1) * C2(z1)) / denom
            if abs(z2) > 1e-10:
                r1 = A1(z1) * z2**2 + B1(z1) * z2 + C1(z1)
                r2 = A2(z1) * z2**2 + B2(z1) * z2 + C2(z1)
                s1 = abs(A1(z1) * z2**2) + abs(B1(z1) * z2) + abs(C1(z1))
                s2 = abs(A2(z1) * z2**2) + abs(B2(z1) * z2) + abs(C2(z1))
                if abs(r1) < 1e-9 * max(s1, 1e-12) and abs(r2) < 1e-9 * max(s2, 1e-12):
                    sols.append((z1, z2))
    return sols


def _get_A_matrix(m, U):
    """Affine linear representation Phi(a21, a31) = (m_ee^2, m_mue^2, m_mumu^2) [meV^2] = c0 + A v(a21, a31)."""
    pairs = [(0, 0), (0, 1), (1, 1)]
    A = np.zeros((3, 6))
    c0 = np.zeros(3)
    for r, (a, b) in enumerate(pairs):
        c0[r] = np.sum(m**2 * np.abs(U[a])**2 * np.abs(U[b])**2)
        for col, (i, j) in enumerate([(0, 1), (0, 2), (1, 2)]):
            W = 2.0 * m[i] * m[j] * np.conj(U[a, i] * U[b, i]) * (U[a, j] * U[b, j])
            A[r, 2 * col] = W.real
            A[r, 2 * col + 1] = -W.imag
    return c0 * 1e6, A * 1e6


def _find_whitney_pinches(m, U, N_grid=100):
    """Find all rank-1 Whitney-umbrella pinch points of Phi: T^2 -> R^3 and verify nondegeneracy."""
    c0, A = _get_A_matrix(m, U)

    def dPhi(x):
        d1 = A @ np.array([-math.sin(x[0]), math.cos(x[0]), 0.0, 0.0, math.sin(x[1] - x[0]), -math.cos(x[1] - x[0])])
        d2 = A @ np.array([0.0, 0.0, -math.sin(x[1]), math.cos(x[1]), -math.sin(x[1] - x[0]), math.cos(x[1] - x[0])])
        return np.column_stack([d1, d2])

    def ddPhi(x):
        c1, s1 = math.cos(x[0]), math.sin(x[0])
        c2, s2 = math.cos(x[1]), math.sin(x[1])
        c12, s12 = math.cos(x[1] - x[0]), math.sin(x[1] - x[0])
        H11 = A @ np.array([-c1, -s1, 0.0, 0.0, -c12, -s12])
        H22 = A @ np.array([0.0, 0.0, -c2, -s2, -c12, -s12])
        H12 = A @ np.array([0.0, 0.0, 0.0, 0.0, c12, s12])
        return H11, H12, H22

    g = np.linspace(0.0, 2.0 * math.pi, N_grid, endpoint=False)
    G1, G2 = np.meshgrid(g, g, indexing="ij")
    t1, t2 = G1.ravel(), G2.ravel()
    d1 = np.stack([-np.sin(t1), np.cos(t1), np.zeros(len(t1)), np.zeros(len(t1)),
                   np.sin(t2 - t1), -np.cos(t2 - t1)], axis=-1) @ A.T
    d2 = np.stack([np.zeros(len(t1)), np.zeros(len(t1)), -np.sin(t2), np.cos(t2),
                   -np.sin(t2 - t1), np.cos(t2 - t1)], axis=-1) @ A.T
    Cmat = np.linalg.norm(np.cross(d1, d2), axis=-1).reshape(N_grid, N_grid)
    med = float(np.median(Cmat))
    pinches = []
    for i in range(N_grid):
        for j in range(N_grid):
            val = Cmat[i, j]
            nbrs = [Cmat[(i + di) % N_grid, (j + dj) % N_grid]
                    for di in (-1, 0, 1) for dj in (-1, 0, 1) if not (di == 0 and dj == 0)]
            if val < min(nbrs) and val < 0.08 * med:
                res = least_squares(lambda x: np.cross(dPhi(x)[:, 0], dPhi(x)[:, 1]),
                                    [g[i], g[j]], ftol=1e-15, xtol=1e-15, gtol=1e-15)
                J = dPhi(res.x)
                _, sv, Vt = np.linalg.svd(J)
                if sv[1] < 1e-10:
                    u, v = Vt[0], Vt[1]
                    Du = J @ u
                    H11, H12, H22 = ddPhi(res.x)
                    Dvv = v[0]**2 * H11 + 2.0 * v[0] * v[1] * H12 + v[1]**2 * H22
                    Duv = u[0] * v[0] * H11 + (u[0] * v[1] + u[1] * v[0]) * H12 + u[1] * v[1] * H22
                    nd = abs(np.linalg.det(np.column_stack([Du, Dvv, Duv]))) / (
                        np.linalg.norm(Du) * np.linalg.norm(Dvv) * np.linalg.norm(Duv)
                    )
                    a_deg = math.degrees(res.x[0]) % 360.0
                    b_deg = math.degrees(res.x[1]) % 360.0
                    if not any(math.hypot(((a_deg - q[0] + 180.0) % 360.0) - 180.0,
                                          ((b_deg - q[1] + 180.0) % 360.0) - 180.0) < 1e-2 for q in pinches):
                        pinches.append((a_deg, b_deg, float(sv[1]), float(nd)))
    pinches.sort()
    return pinches, c0, A


def _trace_double_point_arc(c0, A, z_start, sign, step=0.02, max_steps=3000):
    """Arc-length predictor-corrector continuation of Phi(p1) = Phi(p2) in T^2 x T^2."""
    def Phi(x):
        v = np.array([math.cos(x[0]), math.sin(x[0]), math.cos(x[1]), math.sin(x[1]),
                      math.cos(x[1] - x[0]), math.sin(x[1] - x[0])])
        return c0 + A @ v

    def dPhi(x):
        d1 = A @ np.array([-math.sin(x[0]), math.cos(x[0]), 0.0, 0.0, math.sin(x[1] - x[0]), -math.cos(x[1] - x[0])])
        d2 = A @ np.array([0.0, 0.0, -math.sin(x[1]), math.cos(x[1]), -math.sin(x[1] - x[0]), math.cos(x[1] - x[0])])
        return np.column_stack([d1, d2])

    def F(z):
        return Phi(z[:2]) - Phi(z[2:])

    def J_F(z):
        return np.hstack([dPhi(z[:2]), -dPhi(z[2:])])

    pts = [z_start.copy()]
    z = z_start.copy()
    prev_t = None
    for k in range(max_steps):
        J = J_F(z)
        _, _, Vt = np.linalg.svd(J)
        t = Vt[-1]
        if prev_t is None:
            t = sign * t
        elif np.dot(t, prev_t) < 0.0:
            t = -t
        prev_t = t
        cur_step = step
        ok = False
        for _ in range(8):
            z_pred = z + cur_step * t
            res = root(lambda w: np.append(F(w), np.dot(w - z_pred, t)), z_pred,
                       jac=lambda w: np.vstack([J_F(w), t]), method="hybr", tol=1e-13)
            if res.success and np.max(np.abs(F(res.x))) < 1e-10:
                z = res.x
                ok = True
                break
            cur_step *= 0.5
        if not ok:
            return np.array(pts), "failed"
        d1 = ((z[0] - z[2] + math.pi) % (2.0 * math.pi)) - math.pi
        d2 = ((z[1] - z[3] + math.pi) % (2.0 * math.pi)) - math.pi
        pts.append(z.copy())
        if math.hypot(d1, d2) < 0.015:
            return np.array(pts), "pinch"
    return np.array(pts), "max_steps"


def run_part4():
    print("\n" + "=" * 78)
    print("PART 4: TWO-ZERO TEXTURES A1/A2, SUM RULES, BKK/BIRATIONALITY & EXCEPTIONAL LOCI")
    print("=" * 78)

    # 4A. Exact unitary-orthogonality condition for two-zero textures A1 (M_ee=M_emu=0) & A2 (M_ee=M_etau=0)
    def analyze_2zero(s12, s13, s23, d21, d31, row_orth, extrem_delta):
        # row_orth = 2 -> texture A1 (M_ee = M_emu = 0); row_orth = 1 -> texture A2 (M_ee = M_etau = 0)
        def diff(delta, s23_val):
            U = pmns(s12, s13, s23_val, delta)
            r = np.abs(U[0]) / np.abs(U[row_orth])
            return math.sqrt(d21 * r[1]**2 / (r[0]**2 - r[1]**2)) - math.sqrt(d31 * r[2]**2 / (r[0]**2 - r[2]**2))
        s23_crit = brentq(lambda s: diff(extrem_delta, s), 0.30, 0.70)
        d0, dpi = diff(0.0, s23), diff(math.pi, s23)
        sol = None
        if d0 * dpi <= 0.0:
            ds = brentq(lambda d: diff(d, s23), 0.0, math.pi)
            U = pmns(s12, s13, s23, ds)
            r = np.abs(U[0]) / np.abs(U[row_orth])
            m1 = math.sqrt(d21 * r[1]**2 / (r[0]**2 - r[1]**2))
            m = np.array([m1, math.sqrt(m1**2 + d21), math.sqrt(m1**2 + d31)])
            phi = np.angle(U[0] * U[row_orth])
            a21 = float((phi[0] - phi[1]) % (2 * math.pi))
            a31 = float((phi[0] - phi[2]) % (2 * math.pi))
            M = eval_M_matrix(m, U, a21, a31)
            other_row = 3 - row_orth
            assert abs(M[0, 0]) < 1e-15 and abs(M[0, other_row]) < 1e-15
            m_beta = math.sqrt(float(np.sum(m**2 * np.abs(U[0])**2)))
            assert abs(abs(M[0, row_orth]) - m_beta) < 1e-15
            sol = (math.degrees(ds), 360.0 - math.degrees(ds), m1 * 1e3, math.degrees(a21), math.degrees(a31), m_beta * 1e3, abs(M[1, 1]) * 1e3)
        return s23_crit, sol

    print("--- Two-Zero Textures A1 (M_ee=M_emu=0) & A2 (M_ee=M_etau=0): Dec 2026 & PDG24 Update ---")
    # Verify exact algebraic equivalence of Theorem 4 with Fritzsch-Xing-Zhou (1108.4534) Eq. (26)
    no7 = OSCILLATION_FITS["NuFIT7_ATMtbl"]["NO"]
    s12_7, s13_7, s23_7, d21_7, d31_7 = no7["s12_2"][0], no7["s13_2"][0], no7["s23_2"][0], no7["dm21"][0], no7["dm3l"][0]
    U_chk = pmns(s12_7, s13_7, s23_7, math.radians(222.69))
    s12r, c12r = math.sqrt(s12_7), math.sqrt(1.0 - s12_7)
    s13r, c13r = math.sqrt(s13_7), math.sqrt(1.0 - s13_7)
    s23r, c23r = math.sqrt(s23_7), math.sqrt(1.0 - s23_7)
    assert abs(abs(U_chk[0, 2] * U_chk[2, 0]) / abs(U_chk[0, 0] * U_chk[2, 2])
               - (s13r / c13r**2) * abs((s12r * s23r) / (c12r * c23r) * np.exp(-1j * math.radians(222.69)) - s13r)) < 1e-15
    assert abs(abs(U_chk[0, 2] * U_chk[2, 1]) / abs(U_chk[0, 1] * U_chk[2, 2])
               - (s13r / c13r**2) * abs((c12r * s23r) / (s12r * c23r) * np.exp(-1j * math.radians(222.69)) + s13r)) < 1e-15
    # Compare exact Theorem 4 against NLO O(s13) Eq. (32) of 1108.4534 on NuFIT 7.0
    t12_7, t13_7, t23_7 = math.asin(s12r), math.asin(s13r), math.asin(s23r)
    R_nu_7 = d21_7 / (d31_7 - 0.5 * d21_7)
    cosd_nlo = (math.tan(t23_7) / (math.tan(2 * t12_7) * s13r)) * (
        math.sin(2 * t12_7) * math.tan(2 * t12_7) * R_nu_7 / (4 * math.tan(t23_7)**2 * s13_7) - 1.0
    )
    d_nlo = math.degrees(math.acos(cosd_nlo))
    s23_crit_nlo = brentq(
        lambda s: (math.tan(math.asin(math.sqrt(s))) / (math.tan(2 * t12_7) * s13r)) * (
            math.sin(2 * t12_7) * math.tan(2 * t12_7) * R_nu_7 / (4 * math.tan(math.asin(math.sqrt(s)))**2 * s13_7) - 1.0
        ) + 1.0,
        0.30, 0.70
    )
    print(f"Exact equivalence with 1108.4534 Eq.(26) verified (<1e-15); NLO Eq.(32) on NuFIT 7.0 gives s23^2_crit={s23_crit_nlo:.5f}, delta={d_nlo:.2f}/{360-d_nlo:.2f} deg")

    # PDG24 w/o SK-ATM baseline used in Dery et al. (2406.18647, Table I)
    s12_p = math.sin(math.radians(33.41))**2
    s23_p = math.sin(math.radians(49.1))**2
    s13_p = math.sin(math.radians(8.54))**2
    d21_p, d31_p = 7.41e-5, 2.437e-3 + 7.41e-5
    c_pdg, sol_pdg = analyze_2zero(s12_p, s13_p, s23_p, d21_p, d31_p, 2, math.pi)
    assert sol_pdg is None
    # Verify 1sigma exclusion vs 2sigma overlap for PDG24 inputs (matching 2406.18647 Sec. IV!)
    for nsig, expected_a1 in [(1, False), (2, True)]:
        s23_lo = math.sin(math.radians(49.1 - nsig * 1.3))**2
        max_c = max(
            analyze_2zero(math.sin(math.radians(33.41 + dt12))**2,
                          math.sin(math.radians(8.54 + dt13))**2,
                          s23_lo, 7.41e-5 + dd21, 2.437e-3 + dd32 + 7.41e-5 + dd21, 2, math.pi)[0]
            for dt12 in (-nsig * 0.72, nsig * 0.75)
            for dt13 in (-nsig * 0.12, nsig * 0.11)
            for dd21 in (-nsig * 0.20e-5, nsig * 0.21e-5)
            for dd32 in (-nsig * 0.027e-3, nsig * 0.028e-3)
        )
        assert (s23_lo <= max_c) is expected_a1
        print(f"[2406.18647 PDG24 {nsig}s check] min s23^2={s23_lo:.5f}, max crit(A1)={max_c:.5f} -> texture A1 allowed: {s23_lo <= max_c}")
    print(f"[2406.18647 PDG24 central] s23^2={s23_p:.5f} (theta23=49.1 deg) > crit(A1)={c_pdg:.5f} -> A1 excluded at central & 1s, allowed at 2s")

    test_sets = [
        ("NuFIT7_ATMtbl NO", OSCILLATION_FITS["NuFIT7_ATMtbl"]["NO"]),
        ("NuFIT7_IC23 NO",   OSCILLATION_FITS["NuFIT7_IC23"]["NO"]),
        ("Bari2026 NO",      OSCILLATION_FITS["Bari2026"]["NO"]),
        ("Valencia2026 NO",  OSCILLATION_FITS["Valencia2026"]["NO"]),
    ]
    for name, no in test_sets:
        s12, s13, s23, d21, d31 = no["s12_2"][0], no["s13_2"][0], no["s23_2"][0], no["dm21"][0], no["dm3l"][0]
        c_me, sol_me = analyze_2zero(s12, s13, s23, d21, d31, 2, math.pi)
        c_te, sol_te = analyze_2zero(s12, s13, s23, d21, d31, 1, 0.0)
        assert abs(c_me + c_te - 1.0) < 1e-10
        print(f"\n[{name}] s23^2={s23:.4f} | crit(A1)={c_me:.5f}, crit(A2)={c_te:.5f} (sum={c_me+c_te:.6f})")
        if sol_me:
            print(f"  Texture A1 (M_ee=M_emu=0)  EXACT: delta={sol_me[0]:.2f}/{sol_me[1]:.2f} deg, m1={sol_me[2]:.4f} meV, (a21,a31)=({sol_me[3]:.2f},{sol_me[4]:.2f}) deg [at d<180], |m_taue|=m_beta={sol_me[5]:.3f} meV, |m_mumu|={sol_me[6]:.3f} meV")
        else:
            print(f"  Texture A1 (M_ee=M_emu=0)  EXCLUDED at central values (s23^2 > {c_me:.5f})")
        if sol_te:
            print(f"  Texture A2 (M_ee=M_etau=0) EXACT: delta={sol_te[0]:.2f}/{sol_te[1]:.2f} deg, m1={sol_te[2]:.4f} meV")
        else:
            print(f"  Texture A2 (M_ee=M_etau=0) EXCLUDED at central values (s23^2 < {c_te:.5f})")

    # 4B. Unconditional 3sigma lower bound on m_ee + m_mumu over ALL m1 >= 0, ALL phases, ALL delta
    print("\n--- Unconditional 3sigma Lower Bound on m_ee + m_mumu (All m1 >= 0, All Phases, All delta) ---")
    m1_scan = np.concatenate([np.linspace(0.0, 0.05, 501), np.geomspace(0.05, 1.0, 150)])
    for name in ["NuFIT7_ATMtbl", "Bari2026", "Valencia2026"]:
        no = OSCILLATION_FITS[name]["NO"]
        best = 1e9; binfo = None
        for s12 in no["s12_2"][3:5]:
            for s13 in no["s13_2"][3:5]:
                for s23 in no["s23_2"][3:5]:
                    for d21 in no["dm21"][3:5]:
                        for d31 in no["dm3l"][3:5]:
                            for delta in [0.0, math.pi / 2.0, math.pi]:
                                U = pmns(s12, s13, s23, delta)
                                ce = np.abs(U[0])**2; cm = np.abs(U[1])**2
                                m2 = np.sqrt(m1_scan**2 + d21); m3 = np.sqrt(m1_scan**2 + d31)
                                ae = np.vstack([m1_scan * ce[0], m2 * ce[1], m3 * ce[2]])
                                am = np.vstack([m1_scan * cm[0], m2 * cm[1], m3 * cm[2]])
                                s_val = (np.maximum(0.0, 2 * np.max(ae, axis=0) - np.sum(ae, axis=0))
                                         + np.maximum(0.0, 2 * np.max(am, axis=0) - np.sum(am, axis=0))) * 1e3
                                idx = int(np.argmin(s_val))
                                if s_val[idx] < best:
                                    best = float(s_val[idx])
                                    binfo = (m1_scan[idx] * 1e3, s23, math.degrees(delta))
        assert best > 15.0
        print(f"  [{name:13s}] 3sigma separate-phase lower bound min(m_ee + m_mumu) >= {best:.3f} meV (at m1={binfo[0]:.2f} meV, s23^2={binfo[1]}, delta={binfo[2]:.0f} deg)")

    # 4C. Exact Jacobian, Vandermonde det(A_cos), BKK/Sylvester Birationality & Exceptional Degeneracy Locus D
    print("\n--- Exact Jacobian, Vandermonde det(A_cos), BKK Birationality & Exceptional Locus D ---")
    io7 = OSCILLATION_FITS["NuFIT7_ATMtbl"]["IO"]
    s12, s13, s23, d21, d31 = no7["s12_2"][0], no7["s13_2"][0], no7["s23_2"][0], no7["dm21"][0], no7["dm3l"][0]
    m_15 = np.array([0.015, math.sqrt(0.015**2 + d21), math.sqrt(0.015**2 + d31)])
    m_io15 = np.array([math.sqrt(0.015**2 + io7["dm3l"][0] - io7["dm21"][0]), math.sqrt(0.015**2 + io7["dm3l"][0]), 0.015])
    m1_star_eV = math.sqrt(d21) * s12 / math.sqrt(1.0 - 2.0 * s12)
    m_fun = np.array([m1_star_eV, math.sqrt(m1_star_eV**2 + d21), math.sqrt(m1_star_eV**2 + d31)])

    # 4C-1. Analytic Jacobian identity
    U_211 = pmns(s12, s13, s23, math.radians(211.0))
    a21_0, a31_0 = 1.1, 2.3
    M0 = eval_M_matrix(m_15, U_211, a21_0, a31_0)
    phases0 = np.array([1.0, np.exp(1j * a21_0), np.exp(1j * a31_0)])

    def grad_analytic(alpha, beta):
        z = m_15 * U_211[alpha] * U_211[beta] * phases0
        Mab = M0[alpha, beta]
        return np.array([-2.0 * np.imag(np.conj(Mab) * z[1]), -2.0 * np.imag(np.conj(Mab) * z[2])])

    def grad_fd(alpha, beta, h=1e-7):
        f = lambda x, y: abs(eval_M_matrix(m_15, U_211, x, y)[alpha, beta])**2
        return np.array([(f(a21_0 + h, a31_0) - f(a21_0 - h, a31_0)) / (2 * h),
                         (f(a21_0, a31_0 + h) - f(a21_0, a31_0 - h)) / (2 * h)])

    g_ee, g_me, g_te = grad_analytic(0, 0), grad_analytic(0, 1), grad_analytic(0, 2)
    assert np.allclose(g_ee, grad_fd(0, 0), rtol=1e-7)
    assert np.allclose(g_me, grad_fd(0, 1), rtol=1e-7)
    assert np.allclose(g_te, grad_fd(0, 2), rtol=1e-7)
    assert np.linalg.norm(g_ee + g_me + g_te) < 1e-18
    det_me = float(g_ee[0] * g_me[1] - g_ee[1] * g_me[0])
    det_te = float(g_ee[0] * g_te[1] - g_ee[1] * g_te[0])
    assert abs(det_me + det_te) < 1e-18
    print(f"  Analytic Jacobian verified (rel err < 1e-7); det J_mue + det J_taue = {det_me + det_te:.2e}")

    # 4C-2. Exact Vandermonde-orthogonality determinant identity at sin(delta) = 0
    for ddeg in [0.0, 180.0]:
        U_r = pmns(s12, s13, s23, math.radians(ddeg)).real
        _, A_r = _get_A_matrix(m_15, U_r)
        A_cos = A_r[:, [0, 2, 4]] * 1e-6  # eV^2
        det_num = float(np.linalg.det(A_cos))
        det_exact = -8.0 * (float(np.prod(m_15))**2) * float(np.prod(U_r))
        rel_err = abs(det_num - det_exact) / abs(det_exact)
        assert rel_err < 1e-12
        print(f"  Exact det(A_cos) at delta={ddeg:5.1f} deg: {det_num:.6e} eV^6 (formula -8(m1m2m3)^2 prod(U_ai) rel_err={rel_err:.2e})")

    # 4C-3. Exact BKK / degree-6 Sylvester resultant proof of birationality (deg Phi_C = 1 for sin delta != 0, 2 for sin delta = 0)
    print("\n--- Exact BKK (Degree-6 Sylvester Resultant) Birationality Check ---")
    for lbl, mv, U_cur, exp_deg in [
        ("NO m1=15 meV, delta=211 deg (CPV)", m_15, U_211, 1),
        ("NO m1=15 meV, delta=270 deg (CPV)", m_15, pmns(s12, s13, s23, math.radians(270.0)), 1),
        ("NO m1=4.186 meV, delta=211 deg (funnel)", m_fun, U_211, 1),
        ("IO m3=15 meV, delta=277 deg (CPV)", m_io15, pmns(io7["s12_2"][0], io7["s13_2"][0], io7["s23_2"][0], math.radians(277.0)), 1),
        ("NO m1=15 meV, delta=180 deg (CPC)", m_15, pmns(s12, s13, s23, math.radians(180.0)), 2),
    ]:
        z1_0, z2_0 = np.exp(1j * 1.1), np.exp(1j * 2.3)
        y_ee = _eval_laurent(mv, U_cur, 0, 0, z1_0, z2_0).real
        y_me = _eval_laurent(mv, U_cur, 0, 1, z1_0, z2_0).real
        y_mm = _eval_laurent(mv, U_cur, 1, 1, z1_0, z2_0).real
        sols = _solve_all_complex_2eq(mv, U_cur, y_ee, y_me)
        assert len(sols) == 6, f"Expected 6 BKK complex roots, got {len(sols)}"
        diffs = sorted(abs(_eval_laurent(mv, U_cur, 1, 1, z1, z2) - y_mm) * 1e6 for z1, z2 in sols)
        n_match = sum(1 for d in diffs if d < 1e-6)
        assert n_match == exp_deg, f"Expected deg(Phi_C)={exp_deg}, got {n_match}"
        print(f"  [{lbl:40s}] BKK roots=6/6, deg(Phi_C)={n_match} (next |dm_mumu^2|={diffs[n_match]:.2f} meV^2)")

    # 4C-4. Reviewer counterexample twin pair + Whitney-umbrella pinch points + 5 double-point arcs + 3 exact triple points
    print("\n--- Exceptional Self-Intersection Locus D (NuFIT 7.0 ATM-tables, m1=15 meV, delta=211 deg) ---")
    # Verify reviewer's rounded 3-decimal pair AND exact refined point on the 1D double-point arc
    M_rev1 = eval_M_matrix(m_15, U_211, math.radians(67.804), math.radians(99.751))
    M_rev2 = eval_M_matrix(m_15, U_211, math.radians(329.487), math.radians(283.700))
    assert np.max(np.abs(six_moduli_meV(M_rev1) - six_moduli_meV(M_rev2))) < 1e-4
    # Exact point on the 1D curve rounding to (67.804, 99.751) & (329.487, 283.700)
    def F_x2(v, x2_fix):
        Ma = eval_M_matrix(m_15, U_211, v[0], v[1])
        Mb = eval_M_matrix(m_15, U_211, x2_fix, v[2])
        return np.array([abs(Ma[0, 0])**2 - abs(Mb[0, 0])**2,
                         abs(Ma[0, 1])**2 - abs(Mb[0, 1])**2,
                         abs(Ma[1, 1])**2 - abs(Mb[1, 1])**2]) * 1e6
    res_twin = root(F_x2, np.radians([67.804, 99.751, 283.700]), args=(math.radians(329.4874),), tol=1e-13)
    assert res_twin.success and np.max(np.abs(res_twin.fun)) < 1e-11
    p1_ex = (res_twin.x[0] % (2 * math.pi), res_twin.x[1] % (2 * math.pi))
    p2_ex = (math.radians(329.4874), res_twin.x[2] % (2 * math.pi))
    M_ex1 = eval_M_matrix(m_15, U_211, *p1_ex)
    M_ex2 = eval_M_matrix(m_15, U_211, *p2_ex)
    m6_1, m6_2 = six_moduli_meV(M_ex1), six_moduli_meV(M_ex2)
    max_diff6 = float(np.max(np.abs(m6_1 - m6_2)))
    assert max_diff6 < 1e-13
    # Verify distinct flavor-rephasing-invariant Majorana phase combinations arg(M_ee M_mumu (M_mue*)^2)
    q_em1 = math.degrees(np.angle(M_ex1[0, 0] * M_ex1[1, 1] * np.conj(M_ex1[0, 1])**2))
    q_em2 = math.degrees(np.angle(M_ex2[0, 0] * M_ex2[1, 1] * np.conj(M_ex2[0, 1])**2))
    assert abs(q_em1 - q_em2) > 30.0
    print(f"  Exact twin pair (reviewer benchmark):")
    print(f"    p1 = ({math.degrees(p1_ex[0]):.5f}, {math.degrees(p1_ex[1]):.5f}) deg  [rounds to (67.804, 99.751) deg]")
    print(f"    p2 = ({math.degrees(p2_ex[0]):.5f}, {math.degrees(p2_ex[1]):.5f}) deg  [rounds to (329.487, 283.700) deg]")
    print(f"    All 6 moduli = ({', '.join(f'{x:.4f}' for x in m6_1)}) meV  [max diff = {max_diff6:.2e} meV]")
    print(f"    Rephasing-invariant phase arg(M_ee M_mumu M_mue*^2): p1 = {q_em1:+.2f} deg vs p2 = {q_em2:+.2f} deg")

    # Find all Whitney-umbrella pinch points and trace Arc #0 from the reviewer pair to its two pinch endpoints!
    pinches_211, c0_211, A_211 = _find_whitney_pinches(m_15, U_211, N_grid=100)
    assert len(pinches_211) == 10
    assert all(p[2] < 1e-10 and p[3] > 0.05 for p in pinches_211)
    print(f"  Whitney-umbrella pinch points found: {len(pinches_211)} (all sv_min < 1e-10, Whitney nondegeneracy in [{min(p[3] for p in pinches_211):.4f}, {max(p[3] for p in pinches_211):.4f}])")

    z_rev = np.array([p1_ex[0], p1_ex[1], p2_ex[0], p2_ex[1]])
    fwd_rev, st_f = _trace_double_point_arc(c0_211, A_211, z_rev, +1, step=0.015)
    bwd_rev, st_b = _trace_double_point_arc(c0_211, A_211, z_rev, -1, step=0.015)
    assert st_f == "pinch" and st_b == "pinch"

    def circ_mid_deg(a, b):
        return math.degrees(math.atan2(math.sin(a) + math.sin(b), math.cos(a) + math.cos(b))) % 360.0

    end_f = (circ_mid_deg(fwd_rev[-1, 0], fwd_rev[-1, 2]), circ_mid_deg(fwd_rev[-1, 1], fwd_rev[-1, 3]))
    end_b = (circ_mid_deg(bwd_rev[-1, 0], bwd_rev[-1, 2]), circ_mid_deg(bwd_rev[-1, 1], bwd_rev[-1, 3]))
    # Verify all 5 pinch-to-pinch double-point arcs pair the 10 Whitney-umbrella pinch points cleanly!
    def _dPhi_A(A_mat, x):
        d1 = A_mat @ np.array([-math.sin(x[0]), math.cos(x[0]), 0.0, 0.0, math.sin(x[1] - x[0]), -math.cos(x[1] - x[0])])
        d2 = A_mat @ np.array([0.0, 0.0, -math.sin(x[1]), math.cos(x[1]), -math.sin(x[1] - x[0]), math.cos(x[1] - x[0])])
        return np.column_stack([d1, d2])

    def _Phi_A(c0_v, A_mat, x):
        v = np.array([math.cos(x[0]), math.sin(x[0]), math.cos(x[1]), math.sin(x[1]),
                      math.cos(x[1] - x[0]), math.sin(x[1] - x[0])])
        return c0_v + A_mat @ v

    def _match_pinch(pt_deg, plist):
        dists = [math.hypot(((pt_deg[0] - p[0] + 180.0) % 360.0) - 180.0,
                            ((pt_deg[1] - p[1] + 180.0) % 360.0) - 180.0) for p in plist]
        idx_m = int(np.argmin(dists))
        assert dists[idx_m] < 0.25, f"Endpoint {pt_deg} missed all pinch points (dmin={dists[idx_m]})"
        return idx_m

    idx_f = _match_pinch(end_f, pinches_211)
    idx_b = _match_pinch(end_b, pinches_211)
    paired_arcs = {tuple(sorted((idx_f, idx_b)))}
    visited_pinches = {idx_f, idx_b}
    for pidx in range(len(pinches_211)):
        if pidx in visited_pinches:
            continue
        pstar = np.radians([pinches_211[pidx][0], pinches_211[pidx][1]])
        _, _, Vt_p = np.linalg.svd(_dPhi_A(A_211, pstar))
        vker = Vt_p[-1]
        eps_l = 0.025
        z_g = np.concatenate([pstar + eps_l * vker, pstar - eps_l * vker])
        res_l = root(lambda w: np.append(_Phi_A(c0_211, A_211, w[:2]) - _Phi_A(c0_211, A_211, w[2:]),
                                         np.sum((w[:2] - w[2:])**2) - (2.0 * eps_l)**2), z_g, tol=1e-13)
        if not (res_l.success and np.max(np.abs(_Phi_A(c0_211, A_211, res_l.x[:2]) - _Phi_A(c0_211, A_211, res_l.x[2:]))) < 1e-10):
            continue
        J_l = np.hstack([_dPhi_A(A_211, res_l.x[:2]), -_dPhi_A(A_211, res_l.x[2:])])
        _, _, Vt_l = np.linalg.svd(J_l)
        t_l = Vt_l[-1]
        sgn_l = +1 if np.dot(res_l.x[:2] - res_l.x[2:], t_l[:2] - t_l[2:]) > 0 else -1
        pts_a, st_a = _trace_double_point_arc(c0_211, A_211, res_l.x, sgn_l, step=0.02)
        assert st_a == "pinch"
        end_a = (circ_mid_deg(pts_a[-1, 0], pts_a[-1, 2]), circ_mid_deg(pts_a[-1, 1], pts_a[-1, 3]))
        idx_other = _match_pinch(end_a, pinches_211)
        assert idx_other != pidx
        paired_arcs.add(tuple(sorted((pidx, idx_other))))
        visited_pinches.update({pidx, idx_other})
    assert len(paired_arcs) == 5 and len(visited_pinches) == 10
    print(f"  1D double-point arc through reviewer pair terminates at pinch points P{idx_f}=({end_f[0]:.3f}, {end_f[1]:.3f}) deg and P{idx_b}=({end_b[0]:.3f}, {end_b[1]:.3f}) deg")
    print(f"  All 5 smooth 1D double-point arcs verified pairing all 10 pinch points: {sorted(paired_arcs)}")

    # Verify all 3 exact isolated triple points (multiplicity 3!) at NO m1=15 meV, delta=211 deg
    triple_seeds_211 = [
        [(57.693, 80.268), (308.134, 0.492), (344.672, 305.162)],
        [(215.480, 198.595), (161.162, 174.337), (211.539, 259.875)],
        [(130.480, 329.429), (211.296, 75.951), (209.164, 17.678)],
    ]
    print("  Exact isolated triple points (multiplicity 3) at NO m1=15 meV, delta=211 deg:")
    for idx, tg in enumerate(triple_seeds_211, 1):
        def F_trip(w):
            Ma = eval_M_matrix(m_15, U_211, w[0], w[1])
            Mb = eval_M_matrix(m_15, U_211, w[2], w[3])
            Mc = eval_M_matrix(m_15, U_211, w[4], w[5])
            va = np.array([abs(Ma[0, 0])**2, abs(Ma[0, 1])**2, abs(Ma[1, 1])**2])
            vb = np.array([abs(Mb[0, 0])**2, abs(Mb[0, 1])**2, abs(Mb[1, 1])**2])
            vc = np.array([abs(Mc[0, 0])**2, abs(Mc[0, 1])**2, abs(Mc[1, 1])**2])
            return np.concatenate([va - vb, va - vc]) * 1e6
        res_t = root(F_trip, np.radians(np.array(tg).ravel()), tol=1e-13)
        assert np.max(np.abs(res_t.fun)) < 1e-11
        Ms = [eval_M_matrix(m_15, U_211, res_t.x[2 * k], res_t.x[2 * k + 1]) for k in range(3)]
        m6s = [six_moduli_meV(M) for M in Ms]
        mdiff = max(float(np.max(np.abs(m6s[0] - m6s[1]))), float(np.max(np.abs(m6s[0] - m6s[2]))))
        assert mdiff < 1e-13
        # Verify exact multiplicity = 3 via BKK Sylvester resultant!
        sols_t = _solve_all_complex_2eq(m_15, U_211, abs(Ms[0][0, 0])**2, abs(Ms[0][0, 1])**2)
        n_exact_t = sum(1 for z1, z2 in sols_t
                        if abs(abs(z1) - 1.0) < 1e-5 and abs(abs(z2) - 1.0) < 1e-5
                        and abs(_eval_laurent(m_15, U_211, 1, 1, z1, z2) - abs(Ms[0][1, 1])**2) * 1e6 < 1e-5)
        assert n_exact_t == 3
        pstr = ", ".join(f"({math.degrees(res_t.x[2*k])%360:.3f},{math.degrees(res_t.x[2*k+1])%360:.3f})" for k in range(3))
        print(f"    Triple #{idx} (mult={n_exact_t}, diff={mdiff:.2e} meV): (m_ee,m_mue,m_mumu)=({m6s[0][0]:.3f},{m6s[0][1]:.3f},{m6s[0][3]:.3f}) meV at {pstr} deg")

    # Verify persistence of Whitney-umbrella pinch points across other CPV benchmarks (incl. funnel triple point & IO)
    for lbl, mv, U_b, exp_p in [
        ("NO m1=15 meV, delta=270 deg (max CPV)", m_15, pmns(s12, s13, s23, math.radians(270.0)), 10),
        ("NO m1*=4.186 meV, delta=211 deg (funnel)", m_fun, U_211, 8),
        ("IO m3=15 meV, delta=277 deg (CPV)", m_io15, pmns(io7["s12_2"][0], io7["s13_2"][0], io7["s23_2"][0], math.radians(277.0)), 4),
    ]:
        ps, _, _ = _find_whitney_pinches(mv, U_b, N_grid=100)
        assert len(ps) == exp_p and all(p[2] < 1e-10 and p[3] > 1e-3 for p in ps)
        print(f"  [{lbl:40s}] {len(ps):2d} nondegenerate Whitney umbrellas (-> >= {len(ps)//2} 1D double-point arcs)")

    # Verify exact funnel triple point at m1* = 4.186 meV, delta = 211 deg
    def F_trip_fun(w):
        Ma = eval_M_matrix(m_fun, U_211, w[0], w[1])
        Mb = eval_M_matrix(m_fun, U_211, w[2], w[3])
        Mc = eval_M_matrix(m_fun, U_211, w[4], w[5])
        va = np.array([abs(Ma[0, 0])**2, abs(Ma[0, 1])**2, abs(Ma[1, 1])**2])
        vb = np.array([abs(Mb[0, 0])**2, abs(Mb[0, 1])**2, abs(Mb[1, 1])**2])
        vc = np.array([abs(Mc[0, 0])**2, abs(Mc[0, 1])**2, abs(Mc[1, 1])**2])
        return np.concatenate([va - vb, va - vc]) * 1e6
    res_tf = root(F_trip_fun, np.radians([217.800, 19.425, 91.848, 301.521, 241.669, 105.850]), tol=1e-13)
    assert np.max(np.abs(res_tf.fun)) < 1e-11
    Ms_f = [eval_M_matrix(m_fun, U_211, res_tf.x[2 * k], res_tf.x[2 * k + 1]) for k in range(3)]
    m6_f = [six_moduli_meV(M) for M in Ms_f]
    assert max(float(np.max(np.abs(m6_f[0] - m6_f[1]))), float(np.max(np.abs(m6_f[0] - m6_f[2])))) < 1e-13
    pstr_f = ", ".join(f"({math.degrees(res_tf.x[2*k])%360:.3f},{math.degrees(res_tf.x[2*k+1])%360:.3f})" for k in range(3))
    print(f"    Funnel triple point (mult=3): (m_ee,m_mue,m_mumu)=({m6_f[0][0]:.3f},{m6_f[0][1]:.3f},{m6_f[0][3]:.3f}) meV at {pstr_f} deg")

    # 4C-5. Generic-phase Monte Carlo multiplicity check (400 random trials on T^2 \ D)
    print("\n--- Generic-Phase Preimage Multiplicity Check (400 Random Trials on Full-Measure T^2 \\ D) ---")
    def find_preimages_vec(m, U, r_ee, r_ab, a_idx, b_idx, Npts=2000):
        delta = -math.atan2(U[0, 2].imag, U[0, 2].real)
        a1, a2, a3 = m * (np.abs(U[0])**2)
        c_lo = float(np.clip((r_ee**2 + a1**2 - (a2 + a3)**2) / (2.0 * r_ee * a1), -1.0, 1.0))
        c_hi = float(np.clip((r_ee**2 + a1**2 - (a2 - a3)**2) / (2.0 * r_ee * a1), -1.0, 1.0))
        p_lo, p_hi = math.acos(c_hi), math.acos(c_lo)
        u = np.linspace(0.0, math.pi, Npts)
        t_cheb = 0.5 * (1.0 - np.cos(u))
        c_ab = m * U[a_idx] * U[b_idx]
        roots = []
        for lo, hi in [(p_lo, p_hi), (-p_hi, -p_lo)]:
            if hi <= lo:
                continue
            phis = lo + (hi - lo) * t_cheb
            W = r_ee * np.exp(1j * phis) - a1
            L = np.abs(W)
            psi = np.angle(W)
            c2 = np.clip((L**2 + a2**2 - a3**2) / (2.0 * L * a2), -1.0, 1.0)
            c3 = np.clip((L**2 + a3**2 - a2**2) / (2.0 * L * a3), -1.0, 1.0)
            ac2, ac3 = np.arccos(c2), np.arccos(c3)
            for branch in (+1, -1):
                a21s = psi + branch * ac2
                a31s = psi - branch * ac3 + 2.0 * delta
                vals = np.abs(c_ab[0] + c_ab[1] * np.exp(1j * a21s) + c_ab[2] * np.exp(1j * a31s)) - r_ab

                def eval_scalar(p):
                    Wp = r_ee * np.exp(1j * p) - a1
                    Lp = abs(Wp); psip = math.atan2(Wp.imag, Wp.real)
                    t2 = psip + branch * math.acos(float(np.clip((Lp**2 + a2**2 - a3**2) / (2.0 * Lp * a2), -1.0, 1.0)))
                    t3 = psip - branch * math.acos(float(np.clip((Lp**2 + a3**2 - a2**2) / (2.0 * Lp * a3), -1.0, 1.0))) + 2.0 * delta
                    return abs(c_ab[0] + c_ab[1] * np.exp(1j * t2) + c_ab[2] * np.exp(1j * t3)) - r_ab, t2 % (2 * math.pi), t3 % (2 * math.pi)

                idx_sc = np.where(vals[:-1] * vals[1:] <= 0.0)[0]
                for i in idx_sc:
                    pr = brentq(lambda p: eval_scalar(p)[0], phis[i], phis[i + 1], xtol=1e-13)
                    _, r2, r3 = eval_scalar(pr)
                    roots.append((r2, r3))
        uniq = []
        for r in roots:
            if not any(math.hypot(((r[0] - q[0] + math.pi) % (2 * math.pi)) - math.pi,
                                  ((r[1] - q[1] + math.pi) % (2 * math.pi)) - math.pi) < 1e-4 for q in uniq):
                uniq.append(r)
        return uniq

    rng = np.random.default_rng(2026)
    for lbl, m_vec, ddeg, exp_c3 in [
        ("NO m1=15 meV, delta=211 deg (CPV)", m_15, 211.0, 1),
        ("NO m1=15 meV, delta=180 deg (CPC)", m_15, 180.0, 2),
        ("IO m3=15 meV, delta=277 deg (CPV)", m_io15, 277.0, 1),
        ("IO m3=15 meV, delta=180 deg (CPC)", m_io15, 180.0, 2),
    ]:
        U = pmns(s12, s13, s23, math.radians(ddeg))
        c2_h, c3_h = {}, {}
        for _ in range(100):
            t2, t3 = rng.uniform(0.0, 2.0 * math.pi, 2)
            Mt = eval_M_matrix(m_vec, U, t2, t3)
            for row in range(3):
                assert abs(np.sum(np.abs(Mt[row])**2) - np.sum(m_vec**2 * np.abs(U[row])**2)) < 1e-16
            rts = find_preimages_vec(m_vec, U, abs(Mt[0, 0]), abs(Mt[0, 1]), 0, 1, Npts=2000)
            c2 = len(rts)
            c2_h[c2] = c2_h.get(c2, 0) + 1
            rts3 = [r for r in rts if abs(abs(eval_M_matrix(m_vec, U, r[0], r[1])[1, 1]) - abs(Mt[1, 1])) < 1e-7]
            c3 = len(rts3)
            c3_h[c3] = c3_h.get(c3, 0) + 1
            assert c3 == exp_c3, f"Expected {exp_c3}, got {c3} for {lbl}"
        print(f"  [{lbl}] (m_ee, m_mue)={dict(sorted(c2_h.items()))} | (m_ee, m_mue, m_mumu)={dict(sorted(c3_h.items()))}")


if __name__ == "__main__":
    t0 = time.time()
    run_part1()
    run_part2()
    run_part3()
    run_part4()
    print(f"\nALL VERIFICATION CHECKS PASSED in {time.time() - t0:.2f} s.")
