#!/usr/bin/env python3
"""
Standalone offline verification script for Physics Commons problem PC-000145:
  "Origin of neutrino mass and Dirac or Majorana nature"

Dependencies: Python 3 standard library + numpy + scipy ONLY.
External I/O: NONE (all published inputs embedded verbatim with exact citations).
Run from any working directory (e.g., `cd /tmp && python3 /workspace/submission/PC-000145/verify.py`).
"""

import time
import math
import numpy as np
from scipy.optimize import brentq, minimize, differential_evolution
from scipy.integrate import quad
from scipy.stats import norm

T0 = time.perf_counter()

# ==============================================================================
# EMBEDDED PUBLISHED DATA (verbatim from opened primary LaTeX sources)
# ==============================================================================

# 1. Global 3-flavor oscillation fits (bfp, 1sig_lo, 1sig_hi, 3sig_lo, 3sig_hi)
#    Units: angles in sin^2(theta_ij), delta_CP in degrees (unwrapped interval),
#    dm21 in eV^2, dm3l_abs in eV^2.
#    Convention note:
#      - NuFIT 6.0 (2410.05380 Table 1, IC24 w/ SK-atm) & NuFIT 7.0 (2612.27390 Table 1):
#          NO uses dm31 > 0; IO uses |dm32| > 0 (so |dm31| = |dm32| - dm21).
#      - Capozzi et al. (2612.34662 Table 2 `tab:globalfit`):
#          reports derived |dm31| and |dm32| directly; we use |dm31| (NO) and |dm32| (IO).
#      - Beccaria et al. (2612.18488 Table 1 `tab:summary`):
#          reports |dm31| for both NO and IO (so IO |dm32| = |dm31| + dm21).

OSC_FITS = {
    "NuFIT6.0_SK": {
        "ref": "arXiv:2410.05380 Table 1 (IC24 with SK-atm)",
        "dchi2_MO": 6.1,
        "io_def": "dm32",
        "NO": {
            "s12": (0.308,   0.297,   0.320,   0.275,   0.345),
            "s23": (0.470,   0.457,   0.487,   0.435,   0.585),
            "s13": (0.02215, 0.02157, 0.02271, 0.02030, 0.02388),
            "dcp": (212.0,   171.0,   238.0,   124.0,   364.0),
            "d21": (7.49e-5, 7.30e-5, 7.68e-5, 6.92e-5, 8.05e-5),
            "d3l": (2.513e-3,2.494e-3,2.534e-3,2.451e-3,2.578e-3),
        },
        "IO": {
            "s12": (0.308,   0.297,   0.320,   0.275,   0.345),
            "s23": (0.550,   0.535,   0.562,   0.440,   0.584),
            "s13": (0.02231, 0.02175, 0.02287, 0.02060, 0.02409),
            "dcp": (274.0,   249.0,   296.0,   201.0,   335.0),
            "d21": (7.49e-5, 7.30e-5, 7.68e-5, 6.92e-5, 8.05e-5),
            "d3l": (2.484e-3,2.464e-3,2.504e-3,2.421e-3,2.547e-3),
        },
    },
    "NuFIT7.0_ATMt": {
        "ref": "arXiv:2612.27390 Table 1 (with ATM-tables)",
        "dchi2_MO": 14.2,
        "io_def": "dm32",
        "NO": {
            "s12": (0.3038,  0.2982,  0.3092,  0.2874,  0.3210),
            "s23": (0.480,   0.465,   0.505,   0.442,   0.579),
            "s13": (0.02237, 0.02177, 0.02289, 0.02065, 0.02398),
            "dcp": (211.0,   172.0,   238.0,   128.0,   366.0),
            "d21": (7.449e-5,7.381e-5,7.521e-5,7.239e-5,7.662e-5),
            "d3l": (2.506e-3,2.492e-3,2.520e-3,2.462e-3,2.551e-3),
        },
        "IO": {
            "s12": (0.3034,  0.2979,  0.3091,  0.2871,  0.3208),
            "s23": (0.548,   0.532,   0.560,   0.446,   0.581),
            "s13": (0.02244, 0.02192, 0.02297, 0.02086, 0.02405),
            "dcp": (277.0,   254.0,   298.0,   207.0,   335.0),
            "d21": (7.437e-5,7.370e-5,7.511e-5,7.227e-5,7.653e-5),
            "d3l": (2.505e-3,2.487e-3,2.527e-3,2.435e-3,2.555e-3),
        },
    },
    "NuFIT7.0_IC23": {
        "ref": "arXiv:2612.27390 Table 1 (with ATM-IC23)",
        "dchi2_MO": 5.0,
        "io_def": "dm32",
        "NO": {
            "s12": (0.3039,  0.2984,  0.3093,  0.2875,  0.3212),
            "s23": (0.480,   0.465,   0.556,   0.441,   0.581),
            "s13": (0.02240, 0.02183, 0.02292, 0.02069, 0.02400),
            "dcp": (207.0,   169.0,   231.0,   117.0,   406.0),
            "d21": (7.451e-5,7.382e-5,7.522e-5,7.241e-5,7.662e-5),
            "d3l": (2.514e-3,2.499e-3,2.529e-3,2.469e-3,2.563e-3),
        },
        "IO": {
            "s12": (0.3034,  0.2980,  0.3091,  0.2872,  0.3208),
            "s23": (0.553,   0.538,   0.566,   0.443,   0.587),
            "s13": (0.02245, 0.02193, 0.02298, 0.02086, 0.02405),
            "dcp": (287.0,   261.0,   309.0,   209.0,   346.0),
            "d21": (7.438e-5,7.371e-5,7.510e-5,7.229e-5,7.653e-5),
            "d3l": (2.526e-3,2.509e-3,2.544e-3,2.462e-3,2.574e-3),
        },
    },
    "Capozzi2026": {
        "ref": "arXiv:2612.34662 Table 2 (tab:globalfit, N_sigma=3.9)",
        "dchi2_MO": 15.21,  # 3.9^2
        "io_def": "dm32",
        "NO": {
            "s12": (0.3047,  0.2993,  0.3104,  0.2888,  0.3217),
            "s23": (0.4908,  0.4703,  0.5383,  0.4439,  0.5735),
            "s13": (0.02218, 0.02162, 0.02273, 0.02049, 0.02384),
            "dcp": (1.186*180, 1.052*180, 1.343*180, 0.790*180, 1.951*180),
            "d21": (7.465e-5,7.386e-5,7.538e-5,7.239e-5,7.681e-5),
            "d3l": (2.509e-3,2.496e-3,2.523e-3,2.469e-3,2.555e-3),
            # 2sig ranges verbatim from tab:globalfit:
            "2s":  {"s12": (0.2940, 0.3160), "s23": (0.4557, 0.5594),
                    "s13": (0.02106, 0.02328), "dcp": (0.920*180, 1.647*180),
                    "d21": (7.312e-5, 7.609e-5), "d3l": (2.483e-3, 2.538e-3)},
        },
        "IO": {
            "s12": (0.3036,  0.2981,  0.3092,  0.2876,  0.3208),
            "s23": (0.5446,  0.5188,  0.5592,  0.4408,  0.5819),
            "s13": (0.02228, 0.02173, 0.02283, 0.02063, 0.02393),
            "dcp": (1.517*180, 1.399*180, 1.632*180, 1.157*180, 1.838*180),
            "d21": (7.439e-5,7.364e-5,7.516e-5,7.218e-5,7.662e-5),
            "d3l": (2.518e-3,2.502e-3,2.534e-3,2.466e-3,2.567e-3),
        },
    },
    "Beccaria2026": {
        "ref": "arXiv:2612.18488 Table 1 (tab:summary, dchi2=14.1)",
        "dchi2_MO": 14.1,
        "io_def": "dm31",
        "NO": {
            "s12": (0.3033,  0.2977,  0.3090,  0.2866,  0.3208),
            "s23": (0.546,   0.522,   0.563,   0.440,   0.587),
            "s13": (0.02212, 0.02157, 0.02266, 0.02046, 0.02376),
            "dcp": (194.0,   174.0,   216.0,   133.0,   352.0),
            "d21": (7.42e-5, 7.35e-5, 7.49e-5, 7.22e-5, 7.63e-5),
            "d3l": (2.506e-3,2.492e-3,2.522e-3,2.461e-3,2.553e-3),
            "2s":  {"s12": (0.2922, 0.3149), "s23": (0.454, 0.576),
                    "s13": (0.02101, 0.02320), "dcp": (155.0, 278.0),
                    "d21": (7.29e-5, 7.56e-5), "d3l": (2.476e-3, 2.537e-3)},
        },
        "IO": {
            "s12": (0.3033,  0.2977,  0.3090,  0.2866,  0.3208),
            "s23": (0.557,   0.540,   0.569,   0.440,   0.589),
            "s13": (0.02231, 0.02171, 0.02279, 0.02063, 0.02388),
            "dcp": (277.0,   254.0,   298.0,   211.0,   336.0),
            "d21": (7.42e-5, 7.35e-5, 7.49e-5, 7.22e-5, 7.63e-5),
            "d3l": (2.440e-3,2.424e-3,2.457e-3,2.379e-3,2.484e-3),
        },
    },
}

# 2. 0nu2beta phase-space factors (Kotila & Iachello 2012; KLZ uses 14.54e-15 yr^-1),
#    NME ranges from Shickele et al. 2606.09288 Table I + Horoi-Neacsu 2605.21657,
#    and current / next-generation 90% half-life limits/sensitivities.
M_E_MEV = 0.51099895e9  # electron mass in meV
G_A_UNQ = 1.27
G0NU = {
    "76Ge":  2.363e-15,  # yr^-1 (Kotila & Iachello 2012)
    "100Mo": 15.92e-15,  # yr^-1
    "130Te": 14.22e-15,  # yr^-1
    "136Xe": 14.54e-15,  # yr^-1 (2406.11438)
}
NME_2606_TAB1 = {
    "IBM":      {"76Ge": (6.89, 8.49), "100Mo": (5.77, 7.61), "130Te": (4.59, 5.82), "136Xe": (3.72, 4.68)},
    "pnQRPA":   {"76Ge": (6.21, 9.02), "100Mo": (5.06, 8.21), "130Te": (4.64, 6.94), "136Xe": (3.29, 4.75)},
    "NSM":      {"76Ge": (3.86, 5.03),                        "130Te": (3.83, 5.12), "136Xe": (3.07, 4.10)},
    "MR-CDFT":  {"76Ge": (2.37, 6.34), "100Mo": (6.01, 9.40), "130Te": (2.89, 6.02), "136Xe": (2.27, 5.06)},
    "GCF":      {"76Ge": (2.43, 3.79),                        "130Te": (2.51, 3.73), "136Xe": (1.98, 2.91)},
    "VS-IMSRG": {"76Ge": (2.09, 3.09), "100Mo": (1.80, 3.96), "130Te": (1.52, 2.40), "136Xe": (1.08, 1.90)},
}
# Shickele et al. 2606.09288 Table III next-gen VS-IMSRG 90% CI reaches (meV):
NEXTGEN_2606_TAB3_VSIMSRG = {
    "76Ge (LEGEND-1000)": (18.0, 26.0),
    "100Mo (CUPID+AMoRE-II)": (15.0, 33.0),
    "130Te (SNO+)": (75.0, 119.0),
    "136Xe (nEXO+NEXT+PandaX+DARWIN+XLZD)": (8.4, 15.0),
    "Global (no CUPID-1T)": (7.4, 13.1),
    "Global (with CUPID-1T)": (5.6, 10.8),
}
# Current published 90% half-life limits (yr):
T12_CURRENT_PUB = {
    "76Ge":  1.9e26,  # LEGEND-200 + GERDA + MJD (2505.10440)
    "100Mo": 1.8e24,  # CUPID-Mo (cited in 2606.09288)
    "130Te": 3.5e25,  # CUORE 2 tonne*yr Bayesian 90% CI (2404.04453; 3.8e25 in 2606.09288)
    "136Xe": 3.8e26,  # KamLAND-Zen 800+400 (2406.11438; 3.0e26 Bayesian in 2606.09288)
}
T12_2606_BAYES = {"76Ge": 1.9e26, "100Mo": 1.8e24, "130Te": 3.8e25, "136Xe": 3.0e26}

# 3. Short-range ab initio VS-IMSRG NMEs from Todd et al. 2604.22727 Table I
#    Tuple: (M_F_sd [incl. -(g_V/g_A)^2], M_GT_PP, M_T_PP, M_GT_AP, M_T_AP, M_0N_printed)
SD_NME_2604 = {
    "76Ge":  {"DGO": (0.93,  1.08, 0.90,   -2.80, -2.20,   3.9),
              "LNL": (1.10,  1.20, 1.20,   -2.90, -2.90,   3.8)},
    "82Se":  {"DGO": (0.682, 0.78, 0.6875, -1.99, -1.7111, 2.73),
              "LNL": (1.00,  1.00, 1.10,   -2.50, -2.60,   3.1)},
    "130Te": {"DGO": (0.89,  1.06, 0.97,   -2.70, -2.40,   3.6),
              "LNL": (1.30,  1.40, 1.70,   -3.40, -4.10,   3.6)},
    "136Xe": {"DGO": (0.68,  0.81, 0.77,   -2.05, -1.92,   2.66),
              "LNL": (0.90,  1.00, 1.30,   -2.40, -3.10,   2.4)},
}

# 4. Benchmarks A-G of Barenboim, Bustamante, Liu (2610.28744 Table IV)
#    (name, M_GeV, flavor_idx, U2, rho_deg, sigma_deg, dm_meV, max_dU2, th12_tree, P_me, P_mt, floor_sum)
BENCHMARKS_2610 = [
    ("A", 3.0, 0, 5.0e-8,   0.00,  16.24, 3.95, 0.21, 18.4, 5.9e-3, 2.1e-3, 2.2e-2),
    ("B", 3.0, 1, 4.0e-8,   5.38, 182.34, 3.16, 0.27, 49.8, 3.7e-2, 8.8e-3, 4.5e-2),
    ("C", 4.0, 1, 1.0e-8,   5.14, 181.26, 1.72, 0.13, 41.5, 9.0e-3, 1.9e-3, 1.1e-2),
    ("D", 1.0, 2, 1.5e-6,  87.16,  92.77, 5.76, 0.24, 14.9, 1.3e-2, 4.0e-3, 5.0e-2),
    ("E", 3.0, 2, 6.0e-8,  90.61,  91.23, 4.73, 0.22, 17.3, 1.2e-2, 2.9e-3, 4.3e-2),
    ("F", 1.0, 2, 7.0e-7, 179.56, 173.58, 2.69, 0.20, 45.5, 2.0e-2, 2.4e-4, 2.1e-2),
    ("G", 3.0, 2, 3.0e-8, 179.74, 174.05, 2.37, 0.17, 44.1, 1.6e-2, 1.6e-4, 1.6e-2),
]


# ==============================================================================
# HELPER FUNCTIONS: PMNS MATRIX & MASS SPECTRA
# ==============================================================================

def pmns_matrix(s12sq, s23sq, s13sq, dcp_rad):
    """Standard PDG unitary PMNS matrix (without Majorana phases)."""
    s12, c12 = math.sqrt(s12sq), math.sqrt(1.0 - s12sq)
    s23, c23 = math.sqrt(s23sq), math.sqrt(1.0 - s23sq)
    s13, c13 = math.sqrt(s13sq), math.sqrt(1.0 - s13sq)
    ed = complex(math.cos(dcp_rad), math.sin(dcp_rad))
    emd = ed.conjugate()
    return np.array([
        [c12 * c13,                      s12 * c13,                      s13 * emd],
        [-s12 * c23 - c12 * s23 * s13 * ed, c12 * c23 - s12 * s23 * s13 * ed, s23 * c13],
        [ s12 * s23 - c12 * c23 * s13 * ed,-c12 * s23 - s12 * c23 * s13 * ed, c23 * c13],
    ], dtype=np.complex128)


def io_splittings(fit_name, d21, d3l):
    """Return (|dm31|, |dm32|) for IO respecting each fit's exact definition."""
    if OSC_FITS[fit_name]["io_def"] == "dm32":
        return d3l - d21, d3l
    else:
        return d3l, d3l + d21


# ==============================================================================
# PILLAR 1: POST-JUNO-207d 0nu2beta BOUNDS, 2-RHN FLOOR, FUNNEL, 2606.09288 UPDATE
# ==============================================================================

def run_pillar_1():
    print("=" * 82)
    print("PILLAR 1: POST-JUNO-207d (DEC 2026) m_bb BOUNDS, HALF-LIVES & POSTERIORS")
    print("=" * 82)

    def io_min_mbb(s12, s13, d21, d31_abs):
        """Exact global minimum of m_bb^{IO}(m3) over all m3 >= 0 (in meV)."""
        c12, c13 = 1.0 - s12, 1.0 - s13
        def f(m3):
            m1 = math.sqrt(m3*m3 + d31_abs)
            m2 = math.sqrt(m3*m3 + d31_abs + d21)
            return (c12*c13*m1 - s12*c13*m2 - s13*m3) * 1e3
        # Exact stationary point where df/dm3 = 0:
        # c12*c13*m3/m1 - s12*c13*m3/m2 - s13 = 0
        def df(m3):
            m1 = math.sqrt(m3*m3 + d31_abs)
            m2 = math.sqrt(m3*m3 + d31_abs + d21)
            return c12*c13*m3/m1 - s12*c13*m3/m2 - s13
        m3_star = brentq(df, 0.0, 0.1, xtol=1e-13)
        return f(0.0), f(m3_star), m3_star * 1e3

    def no_funnel_edges(s12, s13, d21, d31):
        """Exact m1^- and m1^+ (in meV) bounding the NO m_bb = 0 cancellation funnel."""
        c12, c13 = 1.0 - s12, 1.0 - s13
        # Lower edge: c12 c13 m1 + s13 m3 = s12 c13 m2
        f_lo = lambda m1: c12*c13*m1 + s13*math.sqrt(m1*m1 + d31) - s12*c13*math.sqrt(m1*m1 + d21)
        # Upper edge: c12 c13 m1 = s12 c13 m2 + s13 m3
        f_hi = lambda m1: c12*c13*m1 - s12*c13*math.sqrt(m1*m1 + d21) - s13*math.sqrt(m1*m1 + d31)
        m1_lo = brentq(f_lo, 0.0, 0.05, xtol=1e-13)
        m1_hi = brentq(f_hi, 0.0, 0.05, xtol=1e-13)
        S_lo = (m1_lo + math.sqrt(m1_lo**2 + d21) + math.sqrt(m1_lo**2 + d31)) * 1e3
        S_hi = (m1_hi + math.sqrt(m1_hi**2 + d21) + math.sqrt(m1_hi**2 + d31)) * 1e3
        return m1_lo*1e3, m1_hi*1e3, S_lo, S_hi

    print("\n1A. Exact IO floor (m3=0 vs true min over m3>=0), 2-RHN NO band, & NO funnel:")
    io_floors_3s = {}
    for fname in ["NuFIT6.0_SK", "NuFIT7.0_ATMt", "NuFIT7.0_IC23", "Capozzi2026", "Beccaria2026"]:
        F = OSC_FITS[fname]
        # IO bfp
        d31_bf, _ = io_splittings(fname, F["IO"]["d21"][0], F["IO"]["d3l"][0])
        m_io_bf0, m_io_bf, m3s_bf = io_min_mbb(F["IO"]["s12"][0], F["IO"]["s13"][0], F["IO"]["d21"][0], d31_bf)
        # IO 3sig worst corner: largest s12, largest s13, largest d21, smallest d3l
        d31_3s, _ = io_splittings(fname, F["IO"]["d21"][4], F["IO"]["d3l"][3])
        m_io_3s0, m_io_3s, m3s_3s = io_min_mbb(F["IO"]["s12"][4], F["IO"]["s13"][4], F["IO"]["d21"][4], d31_3s)
        io_floors_3s[fname] = m_io_3s

        # 2-RHN NO (m1 = 0): m_bb in [s12 c13 sqrt(d21) - s13 sqrt(d31), s12 c13 sqrt(d21) + s13 sqrt(d31)]
        NO = F["NO"]
        rhn_bf_lo = (NO["s12"][0]*(1-NO["s13"][0])*math.sqrt(NO["d21"][0]) - NO["s13"][0]*math.sqrt(NO["d3l"][0])) * 1e3
        rhn_bf_hi = (NO["s12"][0]*(1-NO["s13"][0])*math.sqrt(NO["d21"][0]) + NO["s13"][0]*math.sqrt(NO["d3l"][0])) * 1e3
        rhn_3s_lo = (NO["s12"][3]*(1-NO["s13"][4])*math.sqrt(NO["d21"][3]) - NO["s13"][4]*math.sqrt(NO["d3l"][4])) * 1e3
        rhn_3s_hi = (NO["s12"][4]*(1-NO["s13"][3])*math.sqrt(NO["d21"][4]) + NO["s13"][4]*math.sqrt(NO["d3l"][4])) * 1e3

        # NO cancellation funnel (bfp & 3sig outer envelope)
        f_bf = no_funnel_edges(NO["s12"][0], NO["s13"][0], NO["d21"][0], NO["d3l"][0])
        # Smallest m1^-: min s12, max s13, min d21, max d31
        m1_lo_3s, _, S_lo_3s, _ = no_funnel_edges(NO["s12"][3], NO["s13"][4], NO["d21"][3], NO["d3l"][4])
        # Largest m1^+: max s12, max s13, max d21, max d31
        _, m1_hi_3s, _, S_hi_3s = no_funnel_edges(NO["s12"][4], NO["s13"][4], NO["d21"][4], NO["d3l"][4])

        print(f"  {fname:14s}: IO_bfp={m_io_bf:6.3f} (m3=0:{m_io_bf0:6.3f}, m3*={m3s_bf:4.2f}) | "
              f"IO_3s={m_io_3s:6.3f} (m3=0:{m_io_3s0:6.3f}, m3*={m3s_3s:4.2f}) meV")
        print(f"                  2RHN_bfp=[{rhn_bf_lo:5.3f}, {rhn_bf_hi:5.3f}] | 2RHN_3s=[{rhn_3s_lo:5.3f}, {rhn_3s_hi:5.3f}] meV")
        print(f"                  NO_funnel_bfp: m1=[{f_bf[0]:5.3f},{f_bf[1]:5.3f}] (Sum=[{f_bf[2]:5.2f},{f_bf[3]:5.2f}]) | "
              f"3s: m1=[{m1_lo_3s:5.3f},{m1_hi_3s:5.3f}] (Sum=[{S_lo_3s:5.2f},{S_hi_3s:5.2f}]) meV")

    # DESI DR2 LCDM (Sum < 64.2 meV) slice of NuFIT 7.0 ATM-tbl bfp funnel:
    NO7 = OSC_FITS["NuFIT7.0_ATMt"]["NO"]
    m1_at_642 = brentq(lambda m1: (m1 + math.sqrt(m1**2 + NO7["d21"][0]) + math.sqrt(m1**2 + NO7["d3l"][0]))*1e3 - 64.2, 0.0, 0.05) * 1e3
    f7_bf = no_funnel_edges(NO7["s12"][0], NO7["s13"][0], NO7["d21"][0], NO7["d3l"][0])
    frac_funnel_cut = (f7_bf[1] - m1_at_642) / (f7_bf[1] - f7_bf[0]) * 100.0
    print(f"\n  DESI DR2 LCDM (<64.2 meV) gives m1 < {m1_at_642:.3f} meV (NuFIT 7.0 ATM-tbl bfp),")
    print(f"  excluding the upper {frac_funnel_cut:.1f}% of the bfp NO cancellation funnel width!")

    # Half-life reduction factor (NuFIT 7.0 ATM-tbl vs NuFIT 6.0):
    m_IO_NF6 = io_floors_3s["NuFIT6.0_SK"]
    m_IO_NF7 = io_floors_3s["NuFIT7.0_ATMt"]
    hl_factor = (m_IO_NF7 / m_IO_NF6) ** 2
    hl_drop_pct = (1.0 - (m_IO_NF6 / m_IO_NF7) ** 2) * 100.0
    print(f"\n  3sig IO floor jump: NuFIT 6.0 ({m_IO_NF6:.3f} meV) -> NuFIT 7.0 ATM-tbl ({m_IO_NF7:.3f} meV)")
    print(f"  Required T_1/2^{{0nu}} reduction factor: {hl_factor:.4f} (-{hl_drop_pct:.2f}%)")
    assert 16.69 < m_IO_NF7 < 16.72
    assert 14.30 < m_IO_NF6 < 14.34
    assert hl_factor > 1.36 and hl_drop_pct > 26.5

    # 1B. Cross-check 2606.09288 Table II & exact T_{1/2}^{IO,full} / T_{1/2}^{2RHN} thresholds
    print("\n1B. Cross-check 2606.09288 Table II & exact T_{1/2} thresholds (VS-IMSRG vs Phenom vs HN26):")
    for iso in ["76Ge", "100Mo", "130Te", "136Xe"]:
        Mlo, Mhi = NME_2606_TAB1["VS-IMSRG"][iso]
        m_lo_b = M_E_MEV / (G_A_UNQ**2 * math.sqrt(G0NU[iso] * T12_2606_BAYES[iso]) * Mhi)
        m_hi_b = M_E_MEV / (G_A_UNQ**2 * math.sqrt(G0NU[iso] * T12_2606_BAYES[iso]) * Mlo)
        m_lo_p = M_E_MEV / (G_A_UNQ**2 * math.sqrt(G0NU[iso] * T12_CURRENT_PUB[iso]) * Mhi)
        m_hi_p = M_E_MEV / (G_A_UNQ**2 * math.sqrt(G0NU[iso] * T12_CURRENT_PUB[iso]) * Mlo)
        print(f"  Current {iso:5s} VS-IMSRG: 2606-Bayes [{m_lo_b:5.1f},{m_hi_b:6.1f}] | pub-T12 [{m_lo_p:5.1f},{m_hi_p:6.1f}] meV")

    # Horoi & Neacsu 2605.21657 BMA for 76Ge (M = 2.46 +/- 0.25, 90% CI [1.89, 3.07]):
    m_hn_c  = M_E_MEV / (G_A_UNQ**2 * math.sqrt(G0NU["76Ge"] * 1.9e26) * 2.46)
    m_hn_lo = M_E_MEV / (G_A_UNQ**2 * math.sqrt(G0NU["76Ge"] * 1.9e26) * 3.07)
    m_hn_hi = M_E_MEV / (G_A_UNQ**2 * math.sqrt(G0NU["76Ge"] * 1.9e26) * 1.89)
    print(f"  Current 76Ge Horoi-Neacsu (2605.21657) BMA: central < {m_hn_c:.1f} meV (90% NME CI: [{m_hn_lo:.1f}, {m_hn_hi:.1f}] meV)")

    m_2rhn_3s = (NO7["s12"][3]*(1-NO7["s13"][4])*math.sqrt(NO7["d21"][3]) - NO7["s13"][4]*math.sqrt(NO7["d3l"][4])) * 1e3
    print(f"\n  Required T_1/2^{{0nu}} to clear NuFIT 7.0 3sig IO ({m_IO_NF7:.3f} meV) & 2-RHN NO ({m_2rhn_3s:.3f} meV):")
    for iso in ["76Ge", "100Mo", "130Te", "136Xe"]:
        Mlo, Mhi = NME_2606_TAB1["VS-IMSRG"][iso]
        T_nf6_c = 1.0 / (G_A_UNQ**4 * G0NU[iso] * (Mlo * m_IO_NF6 / M_E_MEV)**2)
        T_nf7_c = 1.0 / (G_A_UNQ**4 * G0NU[iso] * (Mlo * m_IO_NF7 / M_E_MEV)**2)
        T_nf7_o = 1.0 / (G_A_UNQ**4 * G0NU[iso] * (Mhi * m_IO_NF7 / M_E_MEV)**2)
        T_nf7_q = 1.0 / (1.0**4     * G0NU[iso] * (Mlo * m_IO_NF7 / M_E_MEV)**2)
        T_2rhn  = 1.0 / (G_A_UNQ**4 * G0NU[iso] * (Mlo * m_2rhn_3s / M_E_MEV)**2)
        all_ph = [v[iso] for k, v in NME_2606_TAB1.items() if k != "VS-IMSRG" and iso in v]
        Mp_lo, Mp_hi = min(x[0] for x in all_ph), max(x[1] for x in all_ph)
        T_ph_c = 1.0 / (G_A_UNQ**4 * G0NU[iso] * (Mp_lo * m_IO_NF7 / M_E_MEV)**2)
        T_ph_o = 1.0 / (G_A_UNQ**4 * G0NU[iso] * (Mp_hi * m_IO_NF7 / M_E_MEV)**2)
        print(f"  {iso:5s} VS-IMSRG: IO(NF6,Mlo)={T_nf6_c/1e27:5.2f}e27 -> IO(NF7,Mlo)={T_nf7_c/1e27:5.2f}e27 "
              f"[opt {T_nf7_o/1e27:5.2f}e27 | gA=1: {T_nf7_q/1e27:5.2f}e27] | Phenom [{T_ph_o/1e27:.2f},{T_ph_c/1e27:.2f}]e27 | 2RHN(Mlo)={T_2rhn/1e30:.2f}e30 yr")

    # Direct comparison against 2606.09288 Table III and benchmark single experiments:
    print("\n  Update to Shickele et al. (2606.09288 Table III, VS-IMSRG):")
    for label, (lo, hi) in NEXTGEN_2606_TAB3_VSIMSRG.items():
        clears_nf6 = hi < m_IO_NF6
        clears_nf7 = hi < m_IO_NF7
        print(f"    {label:38s}: [{lo:4.1f}, {hi:5.1f}] meV | clears NF6({m_IO_NF6:.2f})? {str(clears_nf6):5s} | clears NF7({m_IO_NF7:.2f})? {str(clears_nf7):5s}")
    assert NEXTGEN_2606_TAB3_VSIMSRG["136Xe (nEXO+NEXT+PandaX+DARWIN+XLZD)"][1] > m_IO_NF6
    assert NEXTGEN_2606_TAB3_VSIMSRG["136Xe (nEXO+NEXT+PandaX+DARWIN+XLZD)"][1] < m_IO_NF7

    print("  Single-experiment VS-IMSRG reaches (gA = 1.27):")
    for name, iso, T12 in [("nEXO (1.35e28 yr)", "136Xe", 1.35e28),
                           ("LEGEND-1000 (1.3e28 yr)", "76Ge", 1.3e28),
                           ("CUPID (1.4e27 yr)", "100Mo", 1.4e27),
                           ("CUPID-1T (9.1e27 yr)", "100Mo", 9.1e27)]:
        Mlo, Mhi = NME_2606_TAB1["VS-IMSRG"][iso]
        mlo = M_E_MEV / (G_A_UNQ**2 * math.sqrt(G0NU[iso] * T12) * Mhi)
        mhi = M_E_MEV / (G_A_UNQ**2 * math.sqrt(G0NU[iso] * T12) * Mlo)
        print(f"    {name:24s}: [{mlo:5.2f}, {mhi:5.2f}] meV | clears NF6? {str(mhi < m_IO_NF6):5s} | clears NF7? {str(mhi < m_IO_NF7):5s}")
        if "CUPID-1T" in name:
            assert mhi > m_IO_NF6 and mhi < m_IO_NF7

    # 1C. Exact HS-prior NuFIT 7.0 ATM-tables + DESI DR2 MC m_bb posteriors
    print("\n1C. HS-prior NuFIT 7.0 ATM-tables + DESI DR2 m_bb posteriors (500,000 draws):")
    rng = np.random.default_rng(20261228)
    Nmc = 500000

    def invert_Sum_NO(S_arr, d21, d31):
        m0 = np.maximum(0.0, (S_arr - np.sqrt(d21) - np.sqrt(d31)) / 3.0)
        for _ in range(12):
            m2 = np.sqrt(m0**2 + d21)
            m3 = np.sqrt(m0**2 + d31)
            m0 = np.maximum(0.0, m0 - (m0 + m2 + m3 - S_arr) / (1.0 + m0/m2 + m0/m3))
        return m0

    def invert_Sum_IO(S_arr, d21, d32_abs):
        d31_abs = d32_abs - d21
        m0 = np.maximum(0.0, (S_arr - np.sqrt(d31_abs) - np.sqrt(d32_abs)) / 3.0)
        for _ in range(12):
            m1 = np.sqrt(m0**2 + d31_abs)
            m2 = np.sqrt(m0**2 + d32_abs)
            m0 = np.maximum(0.0, m0 - (m0 + m1 + m2 - S_arr) / (1.0 + m0/m1 + m0/m2))
        return m0

    for label, mu, sig, ord_ in [
        ("NO + DESI DR2 LCDM",      -0.036, 0.043, "NO"),
        ("NO + DESI DR2 w0wa+SNe",  +0.032, 0.051, "NO"),
        ("NO + Lambda_s CDM",       +0.055, 0.050, "NO"),
        ("IO + DESI DR2 LCDM",      -0.036, 0.043, "IO"),
        ("IO + DESI DR2 w0wa+SNe",  +0.032, 0.051, "IO"),
    ]:
        if ord_ == "NO":
            s12sq = np.clip(rng.normal(0.3038, 0.0055, Nmc), 0.25, 0.36)
            s13sq = np.clip(rng.normal(0.02237, 0.00056, Nmc), 0.018, 0.026)
            d21   = np.clip(rng.normal(7.449e-5, 0.070e-5, Nmc), 6.5e-5, 8.5e-5)
            d3l   = np.clip(rng.normal(2.506e-3, 0.014e-3, Nmc), 2.3e-3, 2.7e-3)
            Smin  = np.sqrt(d21) + np.sqrt(d3l)
        else:
            s12sq = np.clip(rng.normal(0.3034, 0.0056, Nmc), 0.25, 0.36)
            s13sq = np.clip(rng.normal(0.02244, 0.000525, Nmc), 0.018, 0.026)
            d21   = np.clip(rng.normal(7.437e-5, 0.0705e-5, Nmc), 6.5e-5, 8.5e-5)
            d3l   = np.clip(rng.normal(2.505e-3, 0.020e-3, Nmc), 2.3e-3, 2.7e-3)
            Smin  = np.sqrt(d3l - d21) + np.sqrt(d3l)
        u = rng.uniform(0.0, 1.0, Nmc)
        S = mu + sig * norm.isf(u * norm.sf((Smin - mu) / sig))
        if ord_ == "NO":
            m1 = invert_Sum_NO(S, d21, d3l)
            m2, m3 = np.sqrt(m1**2 + d21), np.sqrt(m1**2 + d3l)
            m0_meV = m1 * 1e3
        else:
            m3 = invert_Sum_IO(S, d21, d3l)
            m1, m2 = np.sqrt(m3**2 + d3l - d21), np.sqrt(m3**2 + d3l)
            m0_meV = m3 * 1e3
        a21 = rng.uniform(0.0, 2*np.pi, Nmc)
        a31 = rng.uniform(0.0, 2*np.pi, Nmc)
        mbb = np.abs((1-s12sq)*(1-s13sq)*m1 + s12sq*(1-s13sq)*m2*np.exp(1j*a21) + s13sq*m3*np.exp(1j*a31)) * 1e3
        q = np.percentile(mbb, [2.5, 16.0, 50.0, 84.0, 97.5])
        m0q = np.percentile(m0_meV, [50.0, 95.0])
        print(f"  {label:24s}: med={q[2]:5.2f} meV, 68%=[{q[1]:5.2f},{q[3]:5.2f}], 95%=[{q[0]:5.2f},{q[4]:5.2f}] | "
              f"m0 med={m0q[0]:4.2f} (95%<{m0q[1]:5.2f}) | P(<1)={np.mean(mbb<1)*100:4.1f}%, P(>10)={np.mean(mbb>10)*100:4.1f}%")
    return m_IO_NF7


# ==============================================================================
# PILLAR 2: COMPLETE CLOSURE OF ALL 15 DIRAC & 15 MAJORANA TWO-ZERO TEXTURES
#           + ALL 6 MAJORANA ONE-ZERO TEXTURES (DEC 2026 FITS + DESI DR2)
# ==============================================================================

# All 15 two-zero texture patterns (symmetric matrix entries (i,j) with 0=e, 1=mu, 2=tau):
TWO_ZERO_15 = {
    "A1": ((0,0), (0,1)),
    "A2": ((0,0), (0,2)),
    "B1": ((0,2), (1,1)),
    "B2": ((0,1), (2,2)),
    "B3": ((0,1), (1,1)),
    "B4": ((0,2), (2,2)),
    "C":  ((1,1), (2,2)),
    "D1": ((1,1), (1,2)),
    "D2": ((2,2), (1,2)),
    "E1": ((0,0), (1,1)),
    "E2": ((0,0), (2,2)),
    "E3": ((0,0), (1,2)),
    "F1": ((0,1), (0,2)),
    "F2": ((0,1), (1,2)),
    "F3": ((0,2), (1,2)),
}
ONE_ZERO_6 = {
    "G1": (0,0), "G2": (0,1), "G3": (0,2),
    "G4": (1,1), "G5": (1,2), "G6": (2,2),
}


def two_zero_ratios(U, pair, majorana=True):
    """Solve 2x2 linear system for (m1_tilde/m3, m2_tilde/m3)."""
    (a, b), (g, d) = pair
    if majorana:
        A1 = U[a,0]*U[b,0]; A2 = U[a,1]*U[b,1]; A3 = U[a,2]*U[b,2]
        B1 = U[g,0]*U[d,0]; B2 = U[g,1]*U[d,1]; B3 = U[g,2]*U[d,2]
    else:
        A1 = U[a,0]*U[b,0].conjugate(); A2 = U[a,1]*U[b,1].conjugate(); A3 = U[a,2]*U[b,2].conjugate()
        B1 = U[g,0]*U[d,0].conjugate(); B2 = U[g,1]*U[d,1].conjugate(); B3 = U[g,2]*U[d,2].conjugate()
    det = A1*B2 - A2*B1
    if abs(det) < 1e-14:
        return None, None
    z1 = (A2*B3 - A3*B2) / det
    z2 = (A3*B1 - A1*B3) / det
    return z1, z2


def solve_majorana_two_zero_opt(fit_name, tex_name, ordering, level="3s", seed=145):
    """Exact global minimization of Sum m_nu and m_bb for a Majorana two-zero texture."""
    pair = TWO_ZERO_15[tex_name]
    F = OSC_FITS[fit_name][ordering]
    if level == "3s":
        idx_lo, idx_hi = 3, 4
        b_s12, b_s23, b_s13, b_dcp = F["s12"][idx_lo:idx_hi+1], F["s23"][idx_lo:idx_hi+1], F["s13"][idx_lo:idx_hi+1], F["dcp"][idx_lo:idx_hi+1]
        d21_lo, d21_hi = F["d21"][idx_lo], F["d21"][idx_hi]
        d3l_lo, d3l_hi = F["d3l"][idx_lo], F["d3l"][idx_hi]
    elif level == "1s":
        b_s12, b_s23, b_s13, b_dcp = F["s12"][1:3], F["s23"][1:3], F["s13"][1:3], F["dcp"][1:3]
        d21_lo, d21_hi = F["d21"][1], F["d21"][2]
        d3l_lo, d3l_hi = F["d3l"][1], F["d3l"][2]
    elif level == "2s":
        F2 = F["2s"]
        b_s12, b_s23, b_s13, b_dcp = F2["s12"], F2["s23"], F2["s13"], F2["dcp"]
        d21_lo, d21_hi = F2["d21"]
        d3l_lo, d3l_hi = F2["d3l"]
    else:
        raise ValueError(level)

    # Allowed R_nu interval
    if ordering == "NO":
        R_lo = d21_lo / d3l_hi
        R_hi = d21_hi / d3l_lo
    else:
        if OSC_FITS[fit_name]["io_def"] == "dm32":
            R_lo = d21_lo / d3l_hi
            R_hi = d21_hi / d3l_lo
        else:
            # IO defined by |dm31|: R_31 = d21/|dm31| = (r2^2 - r1^2)/(r1^2 - 1)
            R_lo = d21_lo / d3l_hi
            R_hi = d21_hi / d3l_lo

    def eval_point(x):
        s12, s23, s13, dcp_deg = x
        U = pmns_matrix(s12, s23, s13, math.radians(dcp_deg))
        z1, z2 = two_zero_ratios(U, pair, majorana=True)
        if z1 is None:
            return False, 1e6, 1e9, 1e9, 0.0
        r1, r2 = abs(z1), abs(z2)
        if ordering == "NO":
            if not (r1 < r2 < 1.0 - 1e-12):
                viol = max(0.0, r1 - r2) + max(0.0, r2 - 1.0) + 1e-3
                return False, viol, 1e9, 1e9, 0.0
            R = (r2*r2 - r1*r1) / (1.0 - r1*r1)
            if R < R_lo:
                return False, (R_lo - R) / R_lo, 1e9, 1e9, R
            if R > R_hi:
                return False, (R - R_hi) / R_hi, 1e9, 1e9, R
            # Minimize Sum m_nu = (r1+r2+1)*sqrt(d31/(1-r1^2)) subject to d21 = R*d31 in [d21_lo, d21_hi]
            d31_min = max(d3l_lo, d21_lo / R)
            m3 = math.sqrt(d31_min / (1.0 - r1*r1))
        else:
            if not (1.0 + 1e-12 < r1 < r2):
                viol = max(0.0, 1.0 - r1) + max(0.0, r1 - r2) + 1e-3
                return False, viol, 1e9, 1e9, 0.0
            if OSC_FITS[fit_name]["io_def"] == "dm32":
                R = (r2*r2 - r1*r1) / (r2*r2 - 1.0)
                if R < R_lo:
                    return False, (R_lo - R) / R_lo, 1e9, 1e9, R
                if R > R_hi:
                    return False, (R - R_hi) / R_hi, 1e9, 1e9, R
                d32_min = max(d3l_lo, d21_lo / R)
                m3 = math.sqrt(d32_min / (r2*r2 - 1.0))
            else:
                R = (r2*r2 - r1*r1) / (r1*r1 - 1.0)
                if R < R_lo:
                    return False, (R_lo - R) / R_lo, 1e9, 1e9, R
                if R > R_hi:
                    return False, (R - R_hi) / R_hi, 1e9, 1e9, R
                d31_min = max(d3l_lo, d21_lo / R)
                m3 = math.sqrt(d31_min / (r1*r1 - 1.0))
        S_meV = (r1 + r2 + 1.0) * m3 * 1e3
        mbb_meV = abs(U[0,0]**2 * z1 + U[0,1]**2 * z2 + U[0,2]**2) * m3 * 1e3
        return True, 0.0, S_meV, mbb_meV, R

    bounds = [b_s12, b_s23, b_s13, b_dcp]

    def obj_sum(x):
        ok, viol, S, _, _ = eval_point(x)
        return S if ok else 1e5 + 1e4 * viol

    def obj_mbb(x):
        ok, viol, _, mbb, _ = eval_point(x)
        return mbb if ok else 1e5 + 1e4 * viol

    # Fast deterministic global search (differential_evolution) + targeted sub-boxes for narrow strips
    cand_boxes = [bounds]
    if tex_name in ("B1", "B2", "B3", "B4"):
        for d0 in (90.0, 270.0):
            if b_dcp[0] <= d0 <= b_dcp[1]:
                cand_boxes.append([b_s12, b_s23, b_s13, (max(b_dcp[0], d0 - 15.0), min(b_dcp[1], d0 + 15.0))])
    elif tex_name == "C" and ordering == "IO":
        cand_boxes.append([b_s12, (max(b_s23[0], 0.53), b_s23[1]), b_s13, (max(b_dcp[0], 235.0), min(b_dcp[1], 270.0))])
        cand_boxes.append([b_s12, (b_s23[0], min(b_s23[1], 0.48)), b_s13, (max(b_dcp[0], 270.0), min(b_dcp[1], 305.0))])
    elif tex_name == "C" and ordering == "NO" and b_s23[0] <= 0.50 <= b_s23[1]:
        cand_boxes.append([b_s12, (0.4995, 0.5005), b_s13, b_dcp])

    best_x = None
    best_val = 1e12
    for b_idx, box in enumerate(cand_boxes):
        res = differential_evolution(obj_sum, box, seed=seed + 19*b_idx, maxiter=140, popsize=20, tol=1e-7, polish=False)
        if res.fun < best_val:
            best_val, best_x = res.fun, res.x
        # Early exit for broad-volume textures if already clearly feasible
        if b_idx == 0 and best_val < 1e4 and tex_name not in ("C",):
            break

    ok, viol, S_min, mbb_at_S, _ = eval_point(best_x)
    if not ok:
        return {"viable": False, "viol": viol}

    # Local Nelder-Mead polish on Sum m_nu
    def obj_sum_bounded(x):
        if any(x[i] < bounds[i][0] or x[i] > bounds[i][1] for i in range(4)):
            return 1e8
        return obj_sum(x)
    res_p = minimize(obj_sum_bounded, best_x, method="Nelder-Mead", options={"xatol": 1e-8, "fatol": 1e-8, "maxiter": 1500})
    ok2, _, S_p, mbb_p, _ = eval_point(res_p.x)
    if ok2 and S_p < S_min:
        S_min, mbb_at_S, best_x = S_p, mbb_p, res_p.x

    # Also minimize m_bb directly if texture does not have M_ee = 0
    if (0, 0) in pair:
        mbb_min = 0.0
    else:
        res_m = differential_evolution(obj_mbb, bounds, seed=seed+13, maxiter=100, popsize=15, tol=1e-7, polish=False)
        okm, _, _, mbb_min, _ = eval_point(res_m.x)
        if not okm or mbb_at_S < mbb_min:
            mbb_min = mbb_at_S

    return {"viable": True, "S_min": S_min, "mbb_min": mbb_min, "x": best_x}


def solve_dirac_two_zero_opt(fit_name, tex_name, ordering, seed=245):
    """Exact global minimization of Sum m_nu for an indefinite Hermitian Dirac two-zero texture."""
    pair = TWO_ZERO_15[tex_name]
    F = OSC_FITS[fit_name][ordering]
    b_s12, b_s23, b_s13, b_dcp = F["s12"][3:5], F["s23"][3:5], F["s13"][3:5], F["dcp"][3:5]
    d21_lo, d21_hi = F["d21"][3], F["d21"][4]
    d3l_lo, d3l_hi = F["d3l"][3], F["d3l"][4]
    R_lo, R_hi = d21_lo / d3l_hi, d21_hi / d3l_lo

    # Analytical reduction for A1/A2: reality of z1, z2 forces sin(dcp) = 0 -> dcp in {0, 180, 360}
    fixed_dcps = None
    if tex_name in ("A1", "A2"):
        cands = []
        for d0 in (0.0, 180.0, 360.0):
            if b_dcp[0] - 1e-9 <= d0 <= b_dcp[1] + 1e-9:
                cands.append(d0)
        if not cands:
            return {"viable": False, "reason": "sin(delta)=0 excluded at >3sigma"}
        fixed_dcps = cands

    def eval_dirac(s12, s23, s13, dcp_deg):
        U = pmns_matrix(s12, s23, s13, math.radians(dcp_deg))
        z1, z2 = two_zero_ratios(U, pair, majorana=False)
        if z1 is None:
            return False, 1e6, 1e9, False
        im_viol = abs(z1.imag) + abs(z2.imag)
        if im_viol > 1e-6:
            return False, im_viol, 1e9, False
        r1, r2 = abs(z1.real), abs(z2.real)
        psd = (z1.real >= -1e-9) and (z2.real >= -1e-9)
        if ordering == "NO":
            if not (r1 < r2 < 1.0 - 1e-12):
                return False, max(0.0, r1 - r2) + max(0.0, r2 - 1.0) + 1e-3, 1e9, psd
            R = (r2*r2 - r1*r1) / (1.0 - r1*r1)
            if R < R_lo or R > R_hi:
                return False, max((R_lo - R)/R_lo, (R - R_hi)/R_hi), 1e9, psd
            d31_min = max(d3l_lo, d21_lo / R)
            m3 = math.sqrt(d31_min / (1.0 - r1*r1))
        else:
            if not (1.0 + 1e-12 < r1 < r2):
                return False, max(0.0, 1.0 - r1) + max(0.0, r1 - r2) + 1e-3, 1e9, psd
            if OSC_FITS[fit_name]["io_def"] == "dm32":
                R = (r2*r2 - r1*r1) / (r2*r2 - 1.0)
                if R < R_lo or R > R_hi:
                    return False, max((R_lo - R)/R_lo, (R - R_hi)/R_hi), 1e9, psd
                d32_min = max(d3l_lo, d21_lo / R)
                m3 = math.sqrt(d32_min / (r2*r2 - 1.0))
            else:
                R = (r2*r2 - r1*r1) / (r1*r1 - 1.0)
                if R < R_lo or R > R_hi:
                    return False, max((R_lo - R)/R_lo, (R - R_hi)/R_hi), 1e9, psd
                d31_min = max(d3l_lo, d21_lo / R)
                m3 = math.sqrt(d31_min / (r1*r1 - 1.0))
        S_meV = (r1 + r2 + 1.0) * m3 * 1e3
        return True, 0.0, S_meV, psd

    best_S = 1e9
    best_x = None
    best_psd = False
    if fixed_dcps is not None:
        bounds3 = [b_s12, b_s23, b_s13]
        for d0 in fixed_dcps:
            def obj3(x):
                ok, viol, S, _ = eval_dirac(x[0], x[1], x[2], d0)
                return S if ok else 1e5 + 1e4 * viol
            res = differential_evolution(obj3, bounds3, seed=seed, maxiter=120, popsize=16, tol=1e-7, polish=False)
            ok, _, S, psd = eval_dirac(res.x[0], res.x[1], res.x[2], d0)
            if ok and S < best_S:
                # Polish
                def obj3b(x):
                    if any(x[i] < bounds3[i][0] or x[i] > bounds3[i][1] for i in range(3)):
                        return 1e8
                    return obj3(x)
                rp = minimize(obj3b, res.x, method="Nelder-Mead", options={"xatol": 1e-8, "fatol": 1e-8, "maxiter": 1000})
                okp, _, Sp, psdp = eval_dirac(rp.x[0], rp.x[1], rp.x[2], d0)
                if okp and Sp < best_S:
                    best_S, best_x, best_psd = Sp, (rp.x[0], rp.x[1], rp.x[2], d0), psdp
                else:
                    best_S, best_x, best_psd = S, (res.x[0], res.x[1], res.x[2], d0), psd
    else:
        bounds4 = [b_s12, b_s23, b_s13, b_dcp]
        def obj4(x):
            ok, viol, S, _ = eval_dirac(x[0], x[1], x[2], x[3])
            return S if ok else 1e5 + 1e4 * viol
        cand_boxes = [bounds4]
        if tex_name == "C" and ordering == "NO" and b_s23[0] <= 0.50 <= b_s23[1]:
            # Analytic theorem: Dirac C (NO) lies in an O(1e-4) ribbon around s23 = 0.50
            # where r1 = r2 = (1 - s13^2)/(1 + s13^2).
            cand_boxes.append([b_s12, (0.4995, 0.5005), b_s13, b_dcp])
        elif tex_name == "C" and ordering == "IO":
            # Thin curved ribbon around cos(delta) ~ [-0.5, +0.5]
            cand_boxes.append([b_s12, b_s23, b_s13, (max(b_dcp[0], 235.0), min(b_dcp[1], 295.0))])
            cand_boxes.append([b_s12, (max(b_s23[0], 0.53), b_s23[1]), b_s13, (max(b_dcp[0], 235.0), min(b_dcp[1], 265.0))])
            cand_boxes.append([b_s12, (b_s23[0], min(b_s23[1], 0.48)), b_s13, (max(b_dcp[0], 270.0), min(b_dcp[1], 300.0))])
        for b_idx, box in enumerate(cand_boxes):
            res = differential_evolution(obj4, box, seed=seed + 31*b_idx, maxiter=150, popsize=22, tol=1e-7, polish=False)
            ok, _, S, psd = eval_dirac(*res.x)
            if ok and S < best_S:
                def obj4b(x):
                    if any(x[i] < bounds4[i][0] or x[i] > bounds4[i][1] for i in range(4)):
                        return 1e8
                    return obj4(x)
                rp = minimize(obj4b, res.x, method="Nelder-Mead", options={"xatol": 1e-9, "fatol": 1e-8, "maxiter": 1500})
                okp, _, Sp, psdp = eval_dirac(*rp.x)
                if okp and Sp < best_S:
                    best_S, best_x, best_psd = Sp, tuple(rp.x), psdp
                else:
                    best_S, best_x, best_psd = S, tuple(res.x), psd

    if best_x is None:
        return {"viable": False}
    return {"viable": True, "S_min": best_S, "x": best_x, "psd": best_psd}


def solve_majorana_one_zero_opt(fit_name, tex_name, ordering, seed=345):
    """Exact global min Sum m_nu for Majorana one-zero texture M_{ab} = 0 via triangle inequality."""
    a, b = ONE_ZERO_6[tex_name]
    F = OSC_FITS[fit_name][ordering]
    bounds = [F["s12"][3:5], F["s23"][3:5], F["s13"][3:5], F["dcp"][3:5],
              F["d21"][3:5], F["d3l"][3:5], (0.0, 0.30)]

    def eval_1z(x):
        s12, s23, s13, dcp_deg, d21, d3l, m0 = x
        U = pmns_matrix(s12, s23, s13, math.radians(dcp_deg))
        if ordering == "NO":
            m1, m2, m3 = m0, math.sqrt(m0*m0 + d21), math.sqrt(m0*m0 + d3l)
        else:
            d31_abs, d32_abs = io_splittings(fit_name, d21, d3l)
            m3, m1, m2 = m0, math.sqrt(m0*m0 + d31_abs), math.sqrt(m0*m0 + d32_abs)
        a1 = abs(U[a,0]*U[b,0]) * m1
        a2 = abs(U[a,1]*U[b,1]) * m2
        a3 = abs(U[a,2]*U[b,2]) * m3
        # Exact complex cancellation condition for free Majorana phases: 2*max(a_i) <= a1+a2+a3
        viol = 2.0 * max(a1, a2, a3) - (a1 + a2 + a3)
        S_meV = (m1 + m2 + m3) * 1e3
        return viol <= 1e-12, max(0.0, viol), S_meV, m0 * 1e3

    def obj(x):
        ok, viol, S, _ = eval_1z(x)
        return S if ok else 1e5 + 1e7 * viol

    res = differential_evolution(obj, bounds, seed=seed, maxiter=140, popsize=16, tol=1e-7, polish=False)
    ok, viol, S_min, m0_min = eval_1z(res.x)
    if not ok:
        return {"viable": False, "viol": viol}
    def obj_b(x):
        if any(x[i] < bounds[i][0] or x[i] > bounds[i][1] for i in range(7)):
            return 1e8
        return obj(x)
    rp = minimize(obj_b, res.x, method="Nelder-Mead", options={"xatol": 1e-8, "fatol": 1e-8, "maxiter": 1500})
    ok2, _, Sp, m0p = eval_1z(rp.x)
    if ok2 and Sp < S_min:
        S_min, m0_min = Sp, m0p
    return {"viable": True, "S_min": S_min, "m0_min": m0_min}


def run_pillar_2():
    print("\n" + "=" * 82)
    print("PILLAR 2: COMPLETE CLOSURE OF ALL 15 DIRAC & 15 MAJORANA TWO-ZERO TEXTURES")
    print("=" * 82)

    # 2A. Audit of Priya et al. (2604.19122) Eq. (17) typo:
    # From Eqs. (15)-(16) of 2604.19122:
    #   m1^(a) = r1 * sqrt(d21 / (r2^2 - r1^2)),  m1^(b) = r1 * sqrt((d21 + |d32|) / (1 - r1^2))
    # Equating m1^(a) = m1^(b) gives d21/|d32| = (r2^2 - r1^2)/(1 - r2^2), NOT r1^2*(1 - r1^2)/(r2^2 - r1^2)!
    r1_t, r2_t = 0.10, 0.20
    R_true_32 = (r2_t**2 - r1_t**2) / (1.0 - r2_t**2)
    R_true_31 = (r2_t**2 - r1_t**2) / (1.0 - r1_t**2)
    R_typo    = (r1_t**2 / (r2_t**2 - r1_t**2)) * (1.0 - r1_t**2)
    print(f"\n2A. Algebraic audit of Priya et al. (2604.19122) Eq. (17) at (r1,r2)=({r1_t},{r2_t}):")
    print(f"    True d21/|d32| = (r2^2-r1^2)/(1-r2^2) = {R_true_32:.6f} (d21/|d31| = {R_true_31:.6f})")
    print(f"    Printed Eq.(17) r1^2(1-r1^2)/(r2^2-r1^2) = {R_typo:.6f} (off by factor {R_typo/R_true_32:.2f}x!)")
    assert abs(R_typo / R_true_32 - 10.56) < 0.05

    # 2B. Exhaustive check of ALL 15 Hermitian Dirac two-zero textures:
    print("\n2B. Exhaustive check of all 15 Hermitian Dirac two-zero textures (NuFIT 7.0 ATM-tbl 3sig):")
    # (i) Positive-semidefinite polar factor H_D = U diag(m1, m2, m3) U^dag (m_i >= 0):
    #     Diagonal entry (H_D)_{aa} = sum_i |U_{ai}|^2 m_i > 0 strictly because at least 2 masses > 0
    #     and all |U_{ai}|^2 > 0 at 3sig -> 12 textures with any diagonal zero are identically impossible!
    #     Remaining 3 off-diagonal pairs F1, F2, F3 tested directly:
    diag_zero_count = sum(1 for (p1, p2) in TWO_ZERO_15.values() if p1[0] == p1[1] or p2[0] == p2[1])
    assert diag_zero_count == 12
    for fname in ["NuFIT7.0_ATMt", "NuFIT7.0_IC23", "Capozzi2026", "Beccaria2026"]:
        res_A1 = solve_dirac_two_zero_opt(fname, "A1", "NO")
        res_A2 = solve_dirac_two_zero_opt(fname, "A2", "NO")
        res_C_NO = solve_dirac_two_zero_opt(fname, "C", "NO")
        res_C_IO = solve_dirac_two_zero_opt(fname, "C", "IO")
        s_A1 = f"{res_A1['S_min']:.2f} meV (d={res_A1['x'][3]:.0f}d)" if res_A1["viable"] else "OSC-EXCLUDED"
        s_A2 = f"{res_A2['S_min']:.2f} meV (d={res_A2['x'][3]:.0f}d)" if res_A2["viable"] else "OSC-EXCLUDED (>3sig)"
        print(f"  {fname:14s}: Dirac A1(NO)={s_A1:22s} | A2(NO)={s_A2:22s} | C(NO)={res_C_NO['S_min']:.2f} | C(IO)={res_C_IO['S_min']:.2f} meV")
        assert res_A1["viable"] and res_A1["S_min"] > 65.5
        if fname in ("Capozzi2026", "Beccaria2026"):
            assert not res_A2["viable"]  # sin(delta)=0 (delta=0) excluded at >3sigma!
        else:
            assert res_A2["viable"] and res_A2["S_min"] > 65.5
        assert res_C_NO["S_min"] > 450.0 and res_C_IO["S_min"] > 120.0

    # Verify the remaining 12 indefinite Hermitian Dirac textures (B1-B4, D1-D2, E1-E3, F1-F3) are ALL excluded by NuFIT 7.0 ATM-tbl 3sig:
    other_12 = [t for t in TWO_ZERO_15 if t not in ("A1", "A2", "C")]
    for tex in other_12:
        for ord_ in ("NO", "IO"):
            r = solve_dirac_two_zero_opt("NuFIT7.0_ATMt", tex, ord_)
            assert not r["viable"], f"Unexpected viable Dirac texture {tex} ({ord_})"
    # Also verify A1(IO) and A2(IO) are excluded:
    assert not solve_dirac_two_zero_opt("NuFIT7.0_ATMt", "A1", "IO")["viable"]
    assert not solve_dirac_two_zero_opt("NuFIT7.0_ATMt", "A2", "IO")["viable"]
    print("  Verified: 0/15 PSD Hermitian Dirac textures viable; 0/15 indefinite Hermitian Dirac textures survive Dec 2026 fits + DESI DR2 LCDM (<64.2 meV)!")

    # 2C. Exhaustive check of ALL 15 Majorana two-zero textures:
    print("\n2C. Exhaustive check of all 15 Majorana two-zero textures (NuFIT 7.0 ATM-tbl 3sig):")
    maj_other_8 = ["D1", "D2", "E1", "E2", "E3", "F1", "F2", "F3"]
    for tex in maj_other_8:
        for ord_ in ("NO", "IO"):
            r = solve_majorana_two_zero_opt("NuFIT7.0_ATMt", tex, ord_)
            assert not r["viable"], f"Unexpected viable Majorana texture {tex} ({ord_})"
    print("  Verified: all 8 non-viable Majorana classes (D1,D2,E1-E3,F1-F3) excluded by NuFIT 7.0 ATM-tbl 3sig oscillations alone.")

    print("\n  Exact global min Sum m_nu & m_bb for the 7 Majorana classes (NuFIT 7.0 ATM-tbl 3sig):")
    maj_7 = ["A1", "A2", "B1", "B2", "B3", "B4", "C"]
    nf7_B_mins = []
    for ord_ in ("NO", "IO"):
        for tex in maj_7:
            r = solve_majorana_two_zero_opt("NuFIT7.0_ATMt", tex, ord_, level="3s")
            if r["viable"]:
                print(f"    {tex:2s} ({ord_}): min Sum_m = {r['S_min']:7.2f} meV | min m_bb = {r['mbb_min']:6.2f} meV | dcp={r['x'][3]:6.2f} deg")
                if tex in ("B1", "B2", "B3", "B4", "C"):
                    nf7_B_mins.append(r["S_min"])
            else:
                print(f"    {tex:2s} ({ord_}): OSC-EXCLUDED")
    assert len(nf7_B_mins) == 10 and min(nf7_B_mins) > 163.0  # ALL 10 exceed even w0waCDM no-SNe (<163 meV)!

    # Cross-fit comparison across ALL 4 Dec 2026 fits for Majorana A1, A2, and worst B/C texture (B2 NO / C IO / B1 IO):
    print("\n  Cross-fit check across all 4 Dec 2026 global fits (3sig, plus 1sig/2sig for A1, A2):")
    for fname in ["NuFIT7.0_ATMt", "NuFIT7.0_IC23", "Capozzi2026", "Beccaria2026"]:
        rA1 = solve_majorana_two_zero_opt(fname, "A1", "NO", "3s")
        rA2 = solve_majorana_two_zero_opt(fname, "A2", "NO", "3s")
        rA1_1s = solve_majorana_two_zero_opt(fname, "A1", "NO", "1s")
        rA2_1s = solve_majorana_two_zero_opt(fname, "A2", "NO", "1s")
        # Find minimum over all 10 non-vanishing m_bb cases (B1-B4, C in NO & IO)
        bc_vals = {}
        for ord_ in ("NO", "IO"):
            for tex in ("B1", "B2", "B3", "B4", "C"):
                rbc = solve_majorana_two_zero_opt(fname, tex, ord_, "3s")
                if rbc["viable"]:
                    bc_vals[f"{tex}({ord_})"] = rbc["S_min"]
        min_key = min(bc_vals, key=bc_vals.get)
        sA1_1 = f"{rA1_1s['S_min']:.2f}" if rA1_1s["viable"] else "EXCL"
        sA2_1 = f"{rA2_1s['S_min']:.2f}" if rA2_1s["viable"] else "EXCL"
        print(f"    {fname:14s}: A1_3s={rA1['S_min']:5.2f} (1s:{sA1_1:>5s}) | A2_3s={rA2['S_min']:5.2f} (1s:{sA2_1:>5s}) | "
              f"min(B1-B4,C)={bc_vals[min_key]:6.2f} meV [{min_key}]")
        assert bc_vals[min_key] > 139.0  # ALL 4 fits exceed DESI DR2 w0waCDM + all SNe (<117/129/139 meV)!
        if fname in ("NuFIT7.0_ATMt", "NuFIT7.0_IC23", "Capozzi2026"):
            assert bc_vals[min_key] > 163.0  # Exceeds even w0waCDM no-SNe (<163 meV)!

    # Also check 2sig bounds for Capozzi & Beccaria on A1, A2:
    for fname in ("Capozzi2026", "Beccaria2026"):
        rA1_2 = solve_majorana_two_zero_opt(fname, "A1", "NO", "2s")
        rA2_2 = solve_majorana_two_zero_opt(fname, "A2", "NO", "2s")
        print(f"    {fname:14s} 2sig: A1={rA1_2['S_min']:.2f} meV | A2={rA2_2['S_min']:.2f} meV")

    # Explicit witness audit refuting Borah et al. (2512.13587 Table 2) false exclusions of A2(NO) and B1(NO):
    rA2_nf6 = solve_majorana_two_zero_opt("NuFIT6.0_SK", "A2", "NO", "3s")
    rB1_nf6 = solve_majorana_two_zero_opt("NuFIT6.0_SK", "B1", "NO", "3s")
    rA2_nf7 = solve_majorana_two_zero_opt("NuFIT7.0_ATMt", "A2", "NO", "3s")
    rB1_nf7 = solve_majorana_two_zero_opt("NuFIT7.0_ATMt", "B1", "NO", "3s")
    print("\n  Audit refuting Borah et al. (2512.13587 Table 2) false exclusions of Majorana A2(NO) & B1(NO):")
    print(f"    A2(NO) witness: NuFIT 6.0 viable (Sum={rA2_nf6['S_min']:.2f} meV); NuFIT 7.0 ATM-tbl viable (Sum={rA2_nf7['S_min']:.2f} meV, x={np.round(rA2_nf7['x'],4)})")
    print(f"    B1(NO) witness: NuFIT 6.0 viable (Sum={rB1_nf6['S_min']:.2f} meV); NuFIT 7.0 ATM-tbl viable (Sum={rB1_nf7['S_min']:.2f} meV, dcp={rB1_nf7['x'][3]:.2f} deg)")
    assert rA2_nf6["viable"] and rB1_nf6["viable"] and rA2_nf7["viable"] and rB1_nf7["viable"]

    # 2D. Exact global min Sum m_nu for all 6 Majorana one-zero textures (G1-G6, NO & IO, NuFIT 7.0 ATM-tbl 3sig):
    print("\n2D. Exact global min Sum m_nu for all 6 Majorana one-zero textures (NuFIT 7.0 ATM-tbl 3sig):")
    for ord_ in ("NO", "IO"):
        for tex in ["G1", "G2", "G3", "G4", "G5", "G6"]:
            r = solve_majorana_one_zero_opt("NuFIT7.0_ATMt", tex, ord_)
            if r["viable"]:
                print(f"    {tex} ({ord_}): min Sum_m = {r['S_min']:7.2f} meV (m0 = {r['m0_min']:6.2f} meV)")
            else:
                print(f"    {tex} ({ord_}): OSC-EXCLUDED (viol = {r['viol']:.4e})")


# ==============================================================================
# PILLAR 3: AUDIT OF 2606.17132 / 2610.28744 + 2-HNL RADIATIVE STABILITY
#           VS AUG 2026 AB INITIO SHORT-RANGE 0nu2beta (2604.22727)
# ==============================================================================

def takagi_factorization(M):
    """Exact Autonne-Takagi factorization U^T M U = diag(m1, m2, m3) with 0 <= m1 <= m2 <= m3."""
    # For complex symmetric M = M^T, M^H M is Hermitian with eigenvalues m_i^2 >= 0.
    evals, W = np.linalg.eigh(M.conj().T @ M)
    idx = np.argsort(evals)
    W = W[:, idx]
    m_sorted = np.sqrt(np.maximum(0.0, evals[idx]))
    # W^T M W is diagonal (for distinct singular values) with entries m_i * exp(i phi_i)
    D = W.T @ M @ W
    phases = np.angle(np.diag(D))
    U_t = W @ np.diag(np.exp(-0.5j * phases))
    err = np.max(np.abs(U_t.T @ M @ U_t - np.diag(m_sorted)))
    assert err < 1e-13 * max(1.0, np.max(m_sorted)), f"Takagi error {err}"
    return U_t, m_sorted


def run_pillar_3():
    print("\n" + "=" * 82)
    print("PILLAR 3: AUDIT OF 2606.17132 / 2610.28744 + AB INITIO SHORT-RANGE 0nu2beta")
    print("=" * 82)

    # Exact inputs from 2610.28744 Appendix D (L907-909):
    v = 246.22
    MZ = 91.1876
    Mh = 125.25
    MW = 80.379  # PDG / 2606.17132 (~80.4 GeV)

    def f_loop(M, Mb):
        x = (M / Mb) ** 2
        if abs(x - 1.0) < 1e-8:
            return 1.0 - 0.5*(x - 1.0) + (x - 1.0)**2 / 3.0
        return math.log(x) / (x - 1.0)

    def delta_m_2610(M, U2):
        """Exact 1-loop HNL self-energy (2610.28744 Eq. 13) in eV."""
        return (M**3 * U2 / (16.0 * math.pi**2 * v**2)) * (3.0 * f_loop(M, MZ) + f_loop(M, Mh)) * 1e9

    def delta_m_2606_buggy(M, U2):
        """Buggy Eq. (6)-(7) of 2606.17132 (spurious W term, wrong Z/h coeffs & overall sign) in eV."""
        return -(M**3 * U2 / (16.0 * math.pi**2 * v**2)) * (3.0 * f_loop(M, MW) + f_loop(M, MZ) - f_loop(M, Mh)) * 1e9

    # NuFIT 6.1 best fit used in 2610.28744 Appendix D:
    U_pdg = pmns_matrix(0.3088, 0.470, 0.02248, math.radians(212.0))
    m1 = 0.01
    m2 = math.sqrt(m1*m1 + 7.537e-5)
    m3 = math.sqrt(m1*m1 + 2.511e-3)
    m_phys_diag = np.diag([m1, m2, m3])

    print("\n3A. Exact Takagi reproduction of all 42 entries in 2610.28744 Table IV + 2606.17132 Eq.(5)-(7) audit:")
    for (name, M, fl, U2, rho_d, sig_d, dm_ref, dU_ref, th12_ref, pme_ref, pmt_ref, flr_ref) in BENCHMARKS_2610:
        dm_eV = delta_m_2610(M, U2)
        dm_meV = dm_eV * 1e3
        dm_bug_meV = delta_m_2606_buggy(M, U2) * 1e3
        ratio_bug = abs(dm_bug_meV) / abs(dm_meV)

        # Physical Uhat = U_pdg * diag(e^{i rho}, e^{i sigma}, 1)
        P_maj = np.diag([np.exp(1j*math.radians(rho_d)), np.exp(1j*math.radians(sig_d)), 1.0])
        U_hat = U_pdg @ P_maj
        # Physical effective mass matrix: U_hat^T m_eff U_hat = diag(m_i) => m_eff = U_hat^* diag(m_i) U_hat^H
        m_eff = U_hat.conj() @ m_phys_diag @ U_hat.conj().T
        dm_mat = np.zeros((3, 3), dtype=np.complex128)
        dm_mat[fl, fl] = dm_eV
        m_tree = m_eff - dm_mat
        U_tree, _ = takagi_factorization(m_tree)

        max_dU2 = np.max(np.abs(np.abs(U_tree)**2 - np.abs(U_hat)**2))
        th12_tree = math.degrees(math.atan2(abs(U_tree[0, 1]), abs(U_tree[0, 0])))

        # Zero-baseline probabilities minimized separately over column signs s_i in {+1, -1}:
        # A_{ab}(s) = sum_i U_hat^*_{a i} * s_i * U_tree_{b i}
        best_pme, best_pmt = 1.0, 1.0
        for s1 in (1.0, -1.0):
            for s2 in (1.0, -1.0):
                for s3 in (1.0, -1.0):
                    svec = np.array([s1, s2, s3])
                    A_me = np.sum(U_hat[1, :].conj() * svec * U_tree[0, :])
                    A_mt = np.sum(U_hat[1, :].conj() * svec * U_tree[2, :])
                    best_pme = min(best_pme, abs(A_me)**2)
                    best_pmt = min(best_pmt, abs(A_mt)**2)

        # Phase-independent lower bound (2610.28744 Eq. 18):
        # P_{mu e}(0) + P_{mu tau}(0) = 1 - P_{mu mu}(0) >= 1 - (sum_i |U_hat_{mu i}| |U_tree_{mu i}|)^2
        floor_sum = 1.0 - (np.sum(np.abs(U_hat[1, :]) * np.abs(U_tree[1, :])))**2

        print(f"  {name}: |dm|={dm_meV:4.2f} (ref {dm_ref:4.2f}, bug/true={ratio_bug:.3f}) | "
              f"max|dU^2|={max_dU2:.2f} ({dU_ref:.2f}) | th12={th12_tree:4.1f} ({th12_ref:4.1f}) | "
              f"Pme={best_pme:.2e} ({pme_ref:.1e}) | Pmt={best_pmt:.2e} ({pmt_ref:.1e}) | flr={floor_sum:.2e} ({flr_ref:.1e})")

        assert abs(round(dm_meV, 2) - dm_ref) <= 0.011
        assert abs(round(max_dU2, 2) - dU_ref) <= 0.011
        assert abs(round(th12_tree, 1) - th12_ref) <= 0.15
        assert abs(best_pme - pme_ref) / pme_ref < 0.08
        assert abs(best_pmt - pmt_ref) / pmt_ref < 0.08
        assert abs(floor_sum - flr_ref) / flr_ref < 0.08

    # Asymptotic heavy-HNL ratio (2606.17132 Eq. 9 vs 2610.28744 Eq. 13 for M >> M_h):
    asymp_true = 3.0*MZ**2 + Mh**2
    asymp_bug  = 3.0*MW**2 + MZ**2 - Mh**2
    print(f"  Asymptotic M>>Mh loop coeff: true={asymp_true:.1f} GeV^2 vs 2606.17132 Eq.(9)={asymp_bug:.1f} GeV^2 (off by {asymp_true/asymp_bug:.2f}x + wrong sign!)")
    assert abs(asymp_true / asymp_bug - 3.38) < 0.03

    # 3B. Exact Dekens et al. (2402.07993 Eq. 25) 1-loop QCD running + Aug 2026 ab initio short-range 0nu2beta (2604.22727):
    mb, mt, mu0, as_mZ = 4.18, 172.76, 2.0, 0.1179
    b4, b5, b6 = 11.0 - 8.0/3.0, 11.0 - 10.0/3.0, 11.0 - 4.0
    Lam5 = MZ * math.exp(-2.0*math.pi / (b5 * as_mZ))
    as_mb = 2.0*math.pi / (b5 * math.log(mb / Lam5))
    Lam4 = mb * math.exp(-2.0*math.pi / (b4 * as_mb))
    as_mt = 2.0*math.pi / (b5 * math.log(mt / Lam5))
    Lam6 = mt * math.exp(-2.0*math.pi / (b6 * as_mt))

    def alpha_s(mu):
        if mu <= mb: return 2.0*math.pi / (b4 * math.log(mu / Lam4))
        elif mu <= mt: return 2.0*math.pi / (b5 * math.log(mu / Lam5))
        else: return 2.0*math.pi / (b6 * math.log(mu / Lam6))

    def eta_QCD(m4):
        a0 = alpha_s(mu0)
        if m4 <= mb:
            return (alpha_s(m4) / a0)**(6.0/25.0)
        elif m4 <= mt:
            return (alpha_s(mb) / a0)**(6.0/25.0) * (alpha_s(m4) / alpha_s(mb))**(6.0/23.0)
        else:
            return (alpha_s(mb) / a0)**(6.0/25.0) * (alpha_s(mt) / alpha_s(mb))**(6.0/23.0) * (alpha_s(m4) / alpha_s(mt))**(2.0/7.0)

    def dln_eta_dlnM(M):
        if M <= mb: return (6.0/25.0) * (-b4 * alpha_s(M) / (2.0*math.pi))
        elif M <= mt: return (6.0/23.0) * (-b5 * alpha_s(M) / (2.0*math.pi))
        else: return (2.0/7.0) * (-b6 * alpha_s(M) / (2.0*math.pi))

    Vud = 0.97373
    m_pi = 0.138039
    m_e_GeV = 0.00051099895
    g1_pipi_c = 0.265
    g1_NN_c = (1.0 + 3.0*G_A_UNQ**2) / 4.0

    def bracket_sr(iso, inter, g_pipi=g1_pipi_c, g_piN=0.0, g_NN=g1_NN_c):
        MF, M_GT_PP, M_T_PP, M_GT_AP, M_T_AP, _ = SD_NME_2604[iso][inter]
        return (5.0/6.0)*g_pipi*(M_GT_PP + M_T_PP) + 0.5*g_piN*(M_GT_AP + M_T_AP) + 2.0*g_NN*MF

    def Ue4_sq_limit(iso, inter, T12, M, g_pipi=g1_pipi_c, g_piN=0.0, g_NN=g1_NN_c):
        B = abs(bracket_sr(iso, inter, g_pipi, g_piN, g_NN))
        if B < 1e-15:
            return float("inf")
        return (m_e_GeV * M) / (2.0 * G_A_UNQ**2 * math.sqrt(G0NU[iso] * T12) * Vud**2 * eta_QCD(M) * m_pi**2 * B)

    print(f"\n3B. Aug 2026 ab initio short-range 0nu2beta (2604.22727) at Benchmark A (M=3 GeV, |U_eN|^2=5.0e-8):")
    print(f"    1-loop QCD Lambdas: Lam4={Lam4*1e3:.1f}, Lam5={Lam5*1e3:.1f}, Lam6={Lam6*1e3:.1f} MeV | eta(3 GeV)={eta_QCD(3.0):.5f}")
    for iso, ename, T12 in [("136Xe", "KamLAND-Zen (3.8e26)", 3.8e26),
                            ("76Ge",  "LEGEND-200 (1.9e26)",  1.9e26),
                            ("130Te", "CUORE (3.5e25)",       3.5e25)]:
        u_d = Ue4_sq_limit(iso, "DGO", T12, 3.0)
        u_l = Ue4_sq_limit(iso, "LNL", T12, 3.0)
        # Full band over g1_pipi in [0.17, 0.36] and g1_NN in [0.5, 1.5]*central (at g1_piN = 0):
        u_lo = Ue4_sq_limit(iso, "LNL", T12, 3.0, g_pipi=0.36, g_NN=1.5*g1_NN_c)
        u_hi = Ue4_sq_limit(iso, "DGO", T12, 3.0, g_pipi=0.17, g_NN=0.5*g1_NN_c)
        print(f"    {ename:21s}: central DGO={u_d:.3e}, LNL={u_l:.3e} ({5e-8/u_d:4.1f}x-{5e-8/u_l:4.1f}x excl) | LEC band [{u_lo:.2e}, {u_hi:.2e}]")
        assert u_d < 5e-8 and u_l < 5e-8 and u_hi < 5e-8

    # Exact g_1^{pi N} blind-spot zero-crossing & multi-isotope minimax elimination:
    print("\n3C. Single-isotope g_1^{pi N} blind spots & multi-isotope minimax elimination (M = 3 GeV):")
    for iso in ["76Ge", "82Se", "130Te", "136Xe"]:
        row_s = []
        for inter in ("DGO", "LNL"):
            MF, M_GT_PP, M_T_PP, M_GT_AP, M_T_AP, _ = SD_NME_2604[iso][inter]
            g_zero = -2.0 * ((5.0/6.0)*g1_pipi_c*(M_GT_PP + M_T_PP) + 2.0*g1_NN_c*MF) / (M_GT_AP + M_T_AP)
            row_s.append(f"{inter}: g_zero={g_zero:.4f}")
        print(f"    {iso:5s}: " + " | ".join(row_s))

    gs = np.linspace(-math.sqrt(10.0), math.sqrt(10.0), 40001)
    for inter in ("DGO", "LNL"):
        u_xe = np.array([Ue4_sq_limit("136Xe", inter, 3.8e26, 3.0, g_piN=g) for g in gs])
        u_ge = np.array([Ue4_sq_limit("76Ge",  inter, 1.9e26, 3.0, g_piN=g) for g in gs])
        u_te = np.array([Ue4_sq_limit("130Te", inter, 3.5e25, 3.0, g_piN=g) for g in gs])
        u_min = np.minimum(np.minimum(u_xe, u_ge), u_te)
        idx = int(np.argmax(u_min))
        print(f"    Multi-isotope minimax over g1_piN in [-sqrt(10),+sqrt(10)] ({inter}): "
              f"|U_e4|^2 <= {u_min[idx]:.3e} at g1_piN = {gs[idx]:.4f} (finite! single-isotope -> inf)")
        assert math.isfinite(u_min[idx]) and u_min[idx] < 3.0e-7

    # 3D. Exact 2-HNL pseudo-Dirac pair radiative stability vs short-range 0nu2beta crossover M_*:
    # Exact NuFIT 7.0 ATM-tbl atmospheric scale m_atm = sqrt(2.506e-3 eV^2) = 50.060 meV
    m_atm_GeV = math.sqrt(2.506e-3) * 1e-9

    def dR_dlnM_exact(M):
        def term(Mb):
            x = (M / Mb) ** 2
            if abs(x - 1.0) < 1e-6:
                return 1.0 + 0.5*(x - 1.0)
            fx = math.log(x) / (x - 1.0)
            dfdx = (1.0 - 1.0/x - math.log(x)) / (x - 1.0)**2
            return 2.0 * x * (fx + x * dfdx)
        return -(1.0 / (16.0 * math.pi**2 * v**2)) * (3.0 * MZ**2 * term(MZ) + Mh**2 * term(Mh))

    def pair_bound_1L(M):
        return m_atm_GeV / (M * abs(dR_dlnM_exact(M)))

    def pair_bound_0nubb(M, T12, inter):
        return Ue4_sq_limit("136Xe", inter, T12, M) / (2.0 - dln_eta_dlnM(M))

    print("\n3D. Symmetry-protected 2-HNL pseudo-Dirac pair upper bound on |U_{a1}|^2 * delta_M:")
    print(f"    {'M [GeV]':>8s} | {'1-loop rad.stab':>15s} | {'KLZ (DGO)':>12s} | {'KLZ (LNL)':>12s} | {'nEXO (DGO)':>12s} | {'2-dln(eta)':>10s}")
    for M in [2.0, 3.0, 5.0, 10.0, 12.0, 15.0, 30.0, 100.0, 300.0, 1000.0]:
        print(f"    {M:8.1f} | {pair_bound_1L(M):15.3e} | {pair_bound_0nubb(M, 3.8e26, 'DGO'):12.3e} | "
              f"{pair_bound_0nubb(M, 3.8e26, 'LNL'):12.3e} | {pair_bound_0nubb(M, 1.35e28, 'DGO'):12.3e} | {2.0 - dln_eta_dlnM(M):10.4f}")

    for label, T12, inter in [("KamLAND-Zen DGO", 3.8e26, "DGO"), ("KamLAND-Zen LNL", 3.8e26, "LNL"),
                              ("nEXO DGO",        1.35e28, "DGO"), ("nEXO LNL",        1.35e28, "LNL")]:
        M_star = brentq(lambda M: math.log(pair_bound_1L(M)) - math.log(pair_bound_0nubb(M, T12, inter)), 2.0, 500.0)
        b_star = pair_bound_1L(M_star)
        print(f"    Crossover M_* ({label:15s}) = {M_star:5.2f} GeV (|U_e1|^2 * delta_M <= {b_star:.3e})")
        if "KamLAND-Zen" in label:
            assert 11.5 < M_star < 13.5
        else:
            assert 19.5 < M_star < 22.5

    # EWPO non-unitarity (Gabrielli et al. 2603.12385: delta_e < 2e-3, delta_mu < 2e-4, delta_tau < 5e-3) at M=100 GeV:
    b100 = pair_bound_1L(100.0)
    print(f"    At M=100 GeV (rad.stab <= {b100:.3e}), saturating 2603.12385 EWPO limits forces:")
    print(f"      delta_M <= {b100/2e-3:.2e} (e), {b100/2e-4:.2e} (mu), {b100/5e-3:.2e} (tau)")


# ==============================================================================
# PILLAR 4: AUDIT OF 2606.18987 MASS-ORDERING BAYES FACTORS + DESI DR2 Delta N_eff
# ==============================================================================

def run_pillar_4():
    print("\n" + "=" * 82)
    print("PILLAR 4: AUDIT OF 2606.18987 BAYES FACTORS & DESI DR2 DIRAC Delta N_eff BOUNDS")
    print("=" * 82)

    # 4A. Exact analytical identity & numerical quadrature verification for Heavens-Sellentin prior
    mu_j, sig_j = -0.036, 0.043
    d21_j, d31_no_j, d32_io_j = 7.53e-5, 2.529e-3, 2.484e-3
    Smin_NO_j = math.sqrt(d21_j) + math.sqrt(d31_no_j)
    Smin_IO_j = math.sqrt(d32_io_j - d21_j) + math.sqrt(d32_io_j)

    def K_HS_analytic(mu, sig, s_no, s_io, smax=1.5):
        return (norm.cdf((smax - mu)/sig) - norm.cdf((s_no - mu)/sig)) / (norm.cdf((smax - mu)/sig) - norm.cdf((s_io - mu)/sig))

    def Z_HS_quad(mu, sig, d21, d3l, ordering, m_max=0.5):
        def f(m0):
            if ordering == "NO":
                m1, m2, m3 = m0, math.sqrt(m0*m0 + d21), math.sqrt(m0*m0 + d3l)
                if m3 > m_max: return 0.0
                S = m1 + m2 + m3
                J = 1.0 / (4.0 * m2 * m3)
                pi_hs = m1*m2 + m1*m3 + m2*m3
            else:
                m3 = m0
                m1, m2 = math.sqrt(m0*m0 + d3l - d21), math.sqrt(m0*m0 + d3l)
                if m2 > m_max: return 0.0
                S = m1 + m2 + m3
                J = 1.0 / (4.0 * m1 * m2)
                pi_hs = m3*m1 + m3*m2 + m1*m2
            return pi_hs * J * math.exp(-0.5 * ((S - mu) / sig) ** 2)
        return quad(f, 1e-13, m_max, epsabs=1e-14, epsrel=1e-12)[0]

    K_ana = K_HS_analytic(mu_j, sig_j, Smin_NO_j, Smin_IO_j)
    K_num = Z_HS_quad(mu_j, sig_j, d21_j, d31_no_j, "NO") / Z_HS_quad(mu_j, sig_j, d21_j, d32_io_j, "IO")
    rel_err = abs(K_ana - K_num) / K_ana
    print(f"\n4A. Exact Heavens-Sellentin constant-Sum_m_nu theorem verification (2606.18987 inputs):")
    print(f"    Analytic K_HS^cosmo = {K_ana:.6f} (ln = {math.log(K_ana):.4f}) | 1D quad = {K_num:.6f} | rel diff = {rel_err:.2e}")
    assert rel_err < 1e-10

    # Audit of 2606.18987 arithmetic & Table 1 inconsistency:
    e_61 = math.exp(6.1 / 2.0)
    e_94 = math.exp(9.4 / 2.0)
    print(f"    Audit of 2606.18987 L490-491: exp(9.4/2) = {e_94:.2f} (NOT 21! exp(6.1/2) = {e_61:.2f} is NuFIT 6.0)")
    print(f"    K_HS^cosmo * exp(6.1/2) = {K_ana*e_61:6.1f} (ln={math.log(K_ana*e_61):.2f}) vs K_HS^cosmo * exp(9.4/2) = {K_ana*e_94:6.1f} (ln={math.log(K_ana*e_94):.2f}) [Table 1 prints 509, ln=6.23]")
    assert abs(e_94 / e_61 - 5.207) < 0.01

    # 4B. Full 2026 Oscillation Fit x Cosmology K_HS & K_flat Matrix (NuFIT 7.0 ATM-tbl splittings)
    NO7, IO7 = OSC_FITS["NuFIT7.0_ATMt"]["NO"], OSC_FITS["NuFIT7.0_ATMt"]["IO"]
    d21_no7, d31_no7 = NO7["d21"][0], NO7["d3l"][0]
    d21_io7, d32_io7 = IO7["d21"][0], IO7["d3l"][0]
    Smin_NO7 = math.sqrt(d21_no7) + math.sqrt(d31_no7)
    Smin_IO7 = math.sqrt(d32_io7 - d21_io7) + math.sqrt(d32_io7)

    def sig_for_ul95(mu, ul95):
        return brentq(lambda s: mu + s*norm.ppf(1.0 - 0.05*(1.0 - norm.cdf(-mu/s))) - ul95, 0.01, 0.5)

    cosmos = [
        ("DESI DR2 LCDM",             -0.036, 0.043),
        ("DESI DR2 w0wa+SNe",         +0.032, 0.051),
        ("DESI DR2 w0wa no-SNe(mu0)",  0.000, sig_for_ul95(0.0, 0.163)),
        ("DESI DR2 w0wa no-SNe(0.05)", 0.050, sig_for_ul95(0.05, 0.163)),
        ("Lambda_s CDM (2605.21456)", +0.055, 0.050),
    ]
    oscs = [
        ("NF7_noAtm",  2.1),
        ("NF7_IC23",   5.0),
        ("NF6_SK",     6.1),
        ("NF6.1",      9.4),
        ("Beccaria",  14.1),
        ("NF7_ATMt",  14.2),
        ("Capozzi",   15.21),
    ]

    print(f"\n4B. 2026 Mass-Ordering Bayes Factor Matrix (NuFIT 7.0 floors: S_NO={Smin_NO7*1e3:.3f}, S_IO={Smin_IO7*1e3:.3f} meV):")
    hdr = f"    {'Cosmology':27s} | {'K_HS^c':>6s} | {'K_fl^c':>6s}" + "".join(f" | {on:>8s}" for on, _ in oscs)
    print(hdr)
    for cname, mu, sig in cosmos:
        khs = K_HS_analytic(mu, sig, Smin_NO7, Smin_IO7)
        fNO = quad(lambda m0: math.exp(-0.5*((m0 + math.sqrt(m0*m0+d21_no7) + math.sqrt(m0*m0+d31_no7) - mu)/sig)**2), 0.0, 0.5, epsabs=1e-14, epsrel=1e-11)[0]
        fIO = quad(lambda m0: math.exp(-0.5*((m0 + math.sqrt(m0*m0+d32_io7-d21_io7) + math.sqrt(m0*m0+d32_io7) - mu)/sig)**2), 0.0, 0.5, epsabs=1e-14, epsrel=1e-11)[0]
        kfl = fNO / fIO
        row = f"    {cname:27s} | {khs:6.2f} | {kfl:6.2f}" + "".join(f" | {khs*math.exp(dc/2):8.1f}" for _, dc in oscs)
        print(row)
        if "LCDM" not in cname:
            assert khs * math.exp(2.1 / 2.0) < 10.0  # weak-to-moderate under NF7 no-atm
            assert khs * math.exp(5.0 / 2.0) < 40.0  # ALL below 2606.18987's K_HS > 40 threshold under NF7 ATM-IC23!

    # 4C. Exact DESI DR2 Delta N_eff thermalization bounds on Dirac nu_R (2503.14744 Table I)
    print("\n4C. Exact DESI DR2 one-sided 95% Delta N_eff bounds on thermalized Dirac nu_R:")
    N_SM = 3.044
    dN_floor = 3.0 * (10.75 / 106.75) ** (4.0 / 3.0)
    print(f"    Irreducible 3-nu_R SM-above-EW floor (g_*s=106.75): Delta N_eff = {dN_floor:.4f}")
    assert abs(dN_floor - 0.1406) < 1e-4

    def dN_ul95(mean, sig):
        mu = mean - N_SM
        p0 = 1.0 - norm.cdf(-mu / sig)
        return mu + sig * norm.ppf(1.0 - 0.05 * p0)

    for label, mean, sig in [
        ("DESI DR2 LCDM + N_eff",            3.23, 0.18),
        ("DESI DR2 LCDM + Sum m_nu + N_eff", 3.16, 0.17),
        ("DESI DR2 w0waCDM + N_eff",         2.96, 0.18),
    ]:
        ul = dN_ul95(mean, sig)
        g3 = 10.75 * (3.0 / ul) ** 0.75
        g2 = 10.75 * (2.0 / ul) ** 0.75
        g1 = 10.75 * (1.0 / ul) ** 0.75
        print(f"    {label:34s}: N_eff={mean:.2f}+/-{sig:.2f} -> dN_95 < {ul:.4f} | g_*s(T_dec) > {g3:4.1f} (3 nu_R), {g2:4.1f} (2), {g1:4.1f} (1)")
        if "w0wa" in label:
            assert ul < 0.31 and g3 > 60.0  # excludes 3-nu_R thermalization below QCD transition (g_*s ~ 40-50)!


def main():
    run_pillar_1()
    run_pillar_2()
    run_pillar_3()
    run_pillar_4()
    dt = time.perf_counter() - T0
    print("\n" + "=" * 82)
    print(f"ALL ASSERTIONS PASSED CLEANLY. Total runtime: {dt:.2f} s")
    print("=" * 82)


if __name__ == "__main__":
    main()
