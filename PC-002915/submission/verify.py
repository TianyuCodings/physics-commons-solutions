#!/usr/bin/env python3
"""
Standalone verification script for PC-002915 (PC-2915):
Feedback of collective neutrino flavor conversion on merger ejecta electron fraction.

Dependencies: Python 3 standard library, numpy, scipy ONLY. No network, no external files.
Reproduces and asserts every theorem, algebraic identity, QKE/PDE benchmark, published-data
audit (including all 17 LR & SR rows of arXiv:2510.15028 Table I), and mechanism-resolved
model estimate at chosen parameters presented in SOLUTION.md.
"""

import time
from math import gamma as _gamma
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import minimize_scalar
from scipy.special import zeta as _zeta

# ==============================================================================
# EMBEDDED PUBLISHED DATA (anchored strictly to opened arXiv sources)
# ==============================================================================

# 1. Qiu et al. (2025b, arXiv:2510.15028), Table I — COMPLETE 17-row dataset (ALL LR & SR rows)
#    Columns: (eos, res, M_tot [1e-2 Msun], frac_Ye_lt_025 [%], frac_Ye_lt_015 [%], v_inf [c], t_coll_ms)
QIU25B_TABLE1 = [
    ("DD2-NM",      "DD2",  "LR", 0.1730,  20.88, 10.22, 0.1530, None),
    ("DD2-11",      "DD2",  "LR", 0.1480,  59.45, 28.29, 0.1704, None),
    ("DD2-13",      "DD2",  "LR", 0.08940, 43.38, 22.99, 0.1673, None),
    ("DD2-FFI",     "DD2",  "LR", 0.08761, 25.84, 17.60, 0.1617, None),
    ("DD2-13-slow", "DD2",  "LR", 0.1351,  52.32, 31.36, 0.1714, None),
    ("DD2-NM",      "DD2",  "SR", 0.2096,  22.40, 10.44, 0.1657, None),
    ("DD2-11",      "DD2",  "SR", 0.1676,  71.19, 39.50, 0.1608, None),
    ("DD2-13",      "DD2",  "SR", 0.1312,  43.22, 23.40, 0.1631, None),
    ("DD2-FFI",     "DD2",  "SR", 0.1077,  43.23, 30.71, 0.1888, None),
    ("SFHo-NM",     "SFHo", "LR", 0.6900,  39.51, 10.19, 0.2267, 10.26),
    ("SFHo-11",     "SFHo", "LR", 0.5420,  77.85, 40.82, 0.2082, 8.215),
    ("SFHo-13",     "SFHo", "LR", 0.4517,  69.62, 39.27, 0.2189, 14.55),
    ("SFHo-FFI",    "SFHo", "LR", 0.5387,  38.71, 8.703, 0.2345, 17.27),
    ("SFHo-NM",     "SFHo", "SR", 0.5889,  46.72, 17.52, 0.2102, 8.078),
    ("SFHo-11",     "SFHo", "SR", 0.4244,  67.95, 32.14, 0.2239, 11.15),
    ("SFHo-13",     "SFHo", "SR", 0.5252,  74.89, 38.70, 0.2517, 5.513),
    ("SFHo-FFI",    "SFHo", "SR", 0.6885,  65.76, 25.93, 0.1829, 5.607),
]
QIU25B_TABLE1_MAP = {f"{name}-{res}": (M, f25, f15, v, tc) for name, _, res, M, f25, f15, v, tc in QIU25B_TABLE1}

# 2. Qiu et al. (2025b, arXiv:2510.15028), Fig. 9 (ye_theta_DD2.pdf, ye_theta_SFHo.pdf)
#    25 latitude bins theta in [0, 88.16] deg extracted directly from vector PDF paths
THETA_DEG = np.array([
    0.0001, 3.6736, 7.3470, 11.0205, 14.6940, 18.3674, 22.0409, 25.7144,
    29.3879, 33.0613, 36.7348, 40.4083, 44.0817, 47.7552, 51.4287, 55.1021,
    58.7756, 62.4491, 66.1225, 69.7960, 73.4695, 77.1430, 80.8164, 84.4899,
    88.1634,
])

YE_THETA_DD2 = {
    "NM": np.array([
        0.14046, 0.16838, 0.20700, 0.23696, 0.25859, 0.27648, 0.28855, 0.30007,
        0.31898, 0.32559, 0.33673, 0.34993, 0.37277, 0.39560, 0.42042, 0.43516,
        0.45187, 0.46185, 0.46899, 0.47229, 0.47158, 0.46861, 0.46563, 0.46394,
        0.46236,
    ]),
    "11": np.array([
        0.14089, 0.15914, 0.17155, 0.16172, 0.14426, 0.13891, 0.16020, 0.18193,
        0.20000, 0.22203, 0.24924, 0.29067, 0.34805, 0.37820, 0.39524, 0.41288,
        0.43055, 0.44267, 0.44954, 0.45453, 0.45809, 0.46142, 0.46446, 0.46496,
        0.46367,
    ]),
    "13": np.array([
        0.12583, 0.13118, 0.15093, 0.17643, 0.19137, 0.18824, 0.19232, 0.20110,
        0.21801, 0.24802, 0.28474, 0.30473, 0.33810, 0.38256, 0.40792, 0.42548,
        0.43942, 0.44955, 0.45501, 0.45964, 0.46001, 0.45874, 0.45811, 0.45691,
        0.45735,
    ]),
    "FFI": np.array([
        0.09395, 0.10345, 0.12570, 0.16197, 0.19933, 0.23913, 0.26809, 0.29239,
        0.30879, 0.32798, 0.34265, 0.35523, 0.37781, 0.40984, 0.42799, 0.44075,
        0.45067, 0.45638, 0.46049, 0.46252, 0.46276, 0.46173, 0.46044, 0.45878,
        0.45766,
    ]),
}

YE_THETA_SFHO = {
    "NM": np.array([
        0.18495, 0.17794, 0.20837, 0.23267, 0.24683, 0.25169, 0.23779, 0.20611,
        0.18463, 0.21110, 0.23373, 0.23929, 0.26095, 0.29853, 0.33487, 0.37052,
        0.40112, 0.42444, 0.44266, 0.45075, 0.45347, 0.45265, 0.44989, 0.44789,
        0.44423,
    ]),
    "11": np.array([
        0.12756, 0.14069, 0.14252, 0.14658, 0.17999, 0.20352, 0.19241, 0.17291,
        0.15913, 0.16408, 0.18750, 0.21179, 0.25067, 0.30214, 0.34352, 0.39270,
        0.41435, 0.42699, 0.43333, 0.44087, 0.44142, 0.44065, 0.44076, 0.44232,
        0.44476,
    ]),
    "13": np.array([
        0.12145, 0.11463, 0.11132, 0.12495, 0.15570, 0.18248, 0.18963, 0.18116,
        0.16365, 0.16762, 0.17665, 0.18974, 0.22172, 0.28336, 0.33731, 0.37870,
        0.40385, 0.41632, 0.42619, 0.43119, 0.43381, 0.43359, 0.43207, 0.43095,
        0.42983,
    ]),
    "FFI": np.array([
        0.11326, 0.13354, 0.15353, 0.19203, 0.21225, 0.22424, 0.21911, 0.20791,
        0.19890, 0.18044, 0.20501, 0.21365, 0.24240, 0.28278, 0.31237, 0.35096,
        0.36953, 0.38981, 0.40150, 0.40816, 0.41282, 0.41530, 0.41868, 0.42084,
        0.42113,
    ]),
}

# 3. Qiu et al. (2025a, arXiv:2503.11758), Fig. 7 (4hist.pdf rightmost panel, Supplemental Material)
#    North-South folded latitude mass fractions (matching THETA_DEG bins 0..88.16 deg;
#    equatorial bin 0 has weight 1x, off-equator bins 1..24 sum both hemispheres 2x)
_POLAR_HALF_NM = np.array([
    0.033757, 0.032235, 0.030733, 0.028515, 0.027365, 0.025972, 0.024236, 0.022426,
    0.019419, 0.017121, 0.014328, 0.012050, 0.019744, 0.009870, 0.013775, 0.018706,
    0.037120, 0.042639, 0.033009, 0.022875, 0.014470, 0.008590, 0.004810, 0.002395,
    0.000721,
])
_POLAR_HALF_11 = np.array([
    0.049092, 0.042178, 0.040506, 0.045229, 0.051656, 0.056466, 0.043524, 0.034418,
    0.026137, 0.018437, 0.014081, 0.010241, 0.015528, 0.008272, 0.009012, 0.009393,
    0.009407, 0.008854, 0.008108, 0.007058, 0.006010, 0.005006, 0.003392, 0.001908,
    0.000632,
])
_POLAR_HALF_13 = np.array([
    0.034011, 0.030619, 0.027957, 0.027368, 0.028030, 0.030242, 0.029127, 0.024975,
    0.019275, 0.013567, 0.009575, 0.009072, 0.021515, 0.017725, 0.022833, 0.026913,
    0.029522, 0.031538, 0.028041, 0.020998, 0.014615, 0.009727, 0.005877, 0.002978,
    0.000905,
])
_FOLD_W = np.ones(25)
_FOLD_W[1:] = 2.0
MASS_LAT_DD2 = {
    "NM": (_POLAR_HALF_NM * _FOLD_W) / np.sum(_POLAR_HALF_NM * _FOLD_W),
    "11": (_POLAR_HALF_11 * _FOLD_W) / np.sum(_POLAR_HALF_11 * _FOLD_W),
    "13": (_POLAR_HALF_13 * _FOLD_W) / np.sum(_POLAR_HALF_13 * _FOLD_W),
}

# 4. Qiu et al. (2025b, arXiv:2510.15028), Fig. 4 (2sub_0_geo_out_DD2.pdf): 51-bin DD2-NM Ye histogram
HIST_DD2_NM_YEL = np.linspace(0.0350, 0.5500, 51)
HIST_DD2_NM_YER = HIST_DD2_NM_YEL + 0.0103
HIST_DD2_NM_FRAC = np.array([
    0.005842, 0.019973, 0.013875, 0.011975, 0.009863, 0.009223, 0.008701, 0.007454,
    0.006263, 0.005687, 0.005571, 0.005527, 0.006265, 0.006387, 0.007170, 0.008205,
    0.011828, 0.014072, 0.016317, 0.019856, 0.023965, 0.029624, 0.027828, 0.028066,
    0.027919, 0.027496, 0.028632, 0.026944, 0.024760, 0.021050, 0.018119, 0.016016,
    0.015025, 0.013597, 0.013386, 0.013376, 0.015307, 0.024022, 0.037856, 0.046888,
    0.068445, 0.063292, 0.055315, 0.057675, 0.044014, 0.010985, 0.003257, 0.002004,
    0.002041, 0.002318, 0.010726,
])
HIST_DD2_NM_FRAC = HIST_DD2_NM_FRAC / np.sum(HIST_DD2_NM_FRAC)

# 5. Qiu et al. (2025b, arXiv:2510.15028), Figs. 2 & 3 extracted window averages
#    Format: (L_nue, L_anue, L_nux) [1e52 erg/s], (<E_nue>, <E_anue>, <E_nux>) [MeV]
#    Note: L_nux = L_{nu_mu} + L_{nu_tau} (two heavy neutrino flavors, excluding antineutrinos)
QIU25B_SPECTRA = {
    "DD2-NM [5,22]ms":          ((6.05, 10.50,  4.10), (11.45, 13.98, 29.00)),
    "DD2-NM [1,5]ms":           ((4.24, 12.16,  4.98), (15.34, 19.33, 33.61)),
    "DD2-NM peak t=4.20ms":     ((3.9444, 17.5245, 6.0241), (13.9317, 19.0330, 35.0020)),
    "DD2-11 [5,22]ms":          ((2.78,  5.22,  7.75), (15.19, 17.05, 16.80)),
    "DD2-13 [5,22]ms":          ((4.84,  8.16, 13.60), (16.66, 18.64, 19.31)),
    "SFHo-NM HMNS [1.5,7.5]ms": ((7.12, 16.47, 13.10), (14.04, 16.83, 34.10)),
    "SFHo-NM BH [12,22]ms":     ((4.70,  5.47,  1.61), (14.77, 15.93, 29.20)),
    "SFHo-NM BH [18,28]ms":     ((2.73,  2.98,  0.22), (14.87, 15.81, 23.53)),
}

# 6. Just et al. (2022, arXiv:2203.16559), Table I (2D 0.1 Msun torus models)
JUST22_TABLE1 = [
    ("m1 (NM)",   0.204, 0.058, 0.262, 1.77),
    ("m1mix1",    0.186, 0.051, 0.246, 3.45),
    ("m1mix1f",   0.189, 0.051, 0.252, 2.49),
    ("m1mix2",    0.179, 0.054, 0.240, 4.83),
    ("m1mix3",    0.186, 0.050, 0.255, 1.55),
    ("m1f4",      0.182, 0.052, 0.236, 4.60),
    ("m1f1",      0.186, 0.047, 0.243, 4.00),
    ("m1f0",      0.187, 0.049, 0.240, 3.86),
]

# Physical constants for charged-current cross-section scaling (Q = m_n - m_p)
Q_NP = 1.2933  # MeV (m_n - m_p)
def _fd_int(n):
    return (1.0 - 2.0**(-n)) * _gamma(n + 1) * _zeta(n + 1)
# Number-weighted <E^2>/<E>^2 for zero-degeneracy Fermi-Dirac dn/dE ~ E^2/(e^{E/T}+1):
BETA2_FD = _fd_int(4) * _fd_int(2) / (_fd_int(3)**2)


# ==============================================================================
# PART 1: THEOREMS 1 & 2 — SUBGRID CLOSURE ORDERING, POSITIVITY, & 1-WAY BIAS
# ==============================================================================

def verify_part1():
    print("=" * 78)
    print("PART 1: SUBGRID CLOSURE REALIZABILITY, ORDERING, AND UNIDIRECTIONAL BIAS")
    print("=" * 78)

    # 1A. Theorem 1: Random ensemble verification over 100,000 electron-dominated states
    rng = np.random.default_rng(20261229)
    Ntest = 100000
    ne = rng.uniform(0.1, 10.0, Ntest)
    nae = rng.uniform(0.1, 10.0, Ntest)
    nx = rng.uniform(0.0, 1.0, Ntest) * np.minimum(ne, nae) * 1.99
    nax = nx.copy()

    d_nu = ne - 0.5 * nx
    d_nb = nae - 0.5 * nax
    Ntot = ne + nae + nx + nax
    Ne = ne - nae
    Nx = nx - nax

    Delta_2f = 0.5 * np.minimum(d_nu, d_nb)
    Delta_3f = (2.0 / 3.0) * np.minimum(d_nu, d_nb)
    ne_MB = -Ntot / 6.0 + Ne / 2.0 + np.sqrt(4 * Ntot**2 + 12 * Ne**2 - 3 * Nx**2) / 6.0
    Delta_MB = ne - ne_MB
    Delta_MX = (d_nu + d_nb) / 3.0
    Delta_pos = np.minimum(ne, nae)
    Delta_Birk = np.minimum(d_nu, d_nb)

    mask = np.abs(ne - nae) > 1e-12
    assert np.all(Delta_2f[mask] < Delta_3f[mask])
    assert np.all(Delta_3f[mask] < Delta_MB[mask])
    assert np.all(Delta_MB[mask] < Delta_MX[mask])
    assert np.all(Delta_MB[mask] < Delta_pos[mask])
    assert np.allclose(Delta_2f / Delta_3f, 0.75, atol=1e-14)

    def F_poly(D):
        return 4.0 * (ne - D) * (nae - D) - (nx + D) * (nax + D)

    err_MB = np.max(np.abs(F_poly(Delta_MB)))
    err_3f = np.max(np.abs(F_poly(Delta_3f) - 4.0 * (np.minimum(d_nu, d_nb) / 3.0 + 0.5 * nx) * np.abs(d_nb - d_nu)))
    err_MX = np.max(np.abs(F_poly(Delta_MX) + (d_nb - d_nu)**2))
    assert err_MB < 1e-11 and err_3f < 1e-11 and err_MX < 1e-11

    neg_MX = (ne - Delta_MX < 0.0) | (nae - Delta_MX < 0.0)
    crit_MX = np.abs(Ne) > Ntot / 3.0
    assert np.array_equal(neg_MX, crit_MX)

    d_min = np.minimum(d_nu, d_nb)
    d_max = np.maximum(d_nu, d_nb)
    birk_MB = Delta_MB > Delta_Birk
    crit_birk_MB = d_max > d_min * (2.0 + d_min / (2.0 * np.maximum(nx, 1e-30)))
    assert np.array_equal(birk_MB, crit_birk_MB)

    print(f"[PASS] Theorem 1 verified on {Ntest} states:")
    print("       Delta_2f < Delta_3f < Delta_MB < Delta_MX strictly for all n_e != nbar_e")
    print(f"       max|F(Delta_MB)|={err_MB:.2e}, max|F(Delta_3f)-id|={err_3f:.2e}, max|F(Delta_MX)+(d_nb-d_nu)^2|={err_MX:.2e}")
    print(f"       MX positivity failure iff |N_e|>N/3 ({np.mean(neg_MX)*100:.1f}% of states); MB Birkhoff exit ({np.mean(birk_MB)*100:.1f}%)")

    # 1B. Published DD2-NM peak asymmetry instant t = 4.20 ms (2510.15028 Figs. 2-3)
    (Le_pk, Lae_pk, Lx_pk), (Ee_pk, Eae_pk, Ex_pk) = QIU25B_SPECTRA["DD2-NM peak t=4.20ms"]
    ne_pk, nae_pk, nx_pk = Le_pk / Ee_pk, Lae_pk / Eae_pk, Lx_pk / Ex_pk
    alpha_pk = nae_pk / ne_pk
    rx_pk = nx_pk / (ne_pk + nae_pk)
    thresh_pk = (2.0 + rx_pk) / (1.0 - rx_pk)
    N_pk = ne_pk + nae_pk + 2.0 * nx_pk
    ne_eq_MX_pk = N_pk / 6.0 + (ne_pk - nae_pk) / 2.0
    assert alpha_pk > thresh_pk and ne_eq_MX_pk < 0.0
    print(f"[PASS] Published DD2-NM t=4.20 ms (2510.15028 Figs. 2-3): alpha={alpha_pk:.3f} > thresh={thresh_pk:.3f}")
    print(f"       -> MX produces NEGATIVE n_e^eq = {ne_eq_MX_pk:.4f} ({ne_eq_MX_pk/ne_pk*100:.1f}% of n_e)!")

    # 1C. Theorem 2: Unidirectional Y_ab vs Bidirectional P_ab bias on DD2-NM [5,22] ms & [1,5] ms
    def rate_e(E): return BETA2_FD * E**2 + 2.0 * Q_NP * E + Q_NP**2
    def rate_ae(E): return BETA2_FD * E**2 - 2.0 * Q_NP * E + Q_NP**2

    for key in ["DD2-NM [5,22]ms", "DD2-NM [1,5]ms"]:
        (Le, Lae, Lx), (Ee, Eae, Ex) = QIU25B_SPECTRA[key]
        ne_v, nae_v, nx_v = Le / Ee, Lae / Eae, Lx / Ex
        dn, dnb = ne_v - 0.5 * nx_v, nae_v - 0.5 * nx_v
        N = ne_v + nae_v + 2.0 * nx_v
        Ne = ne_v - nae_v
        lam_e0 = ne_v * rate_e(Ee)
        lam_ae0 = nae_v * rate_ae(Eae)
        Lam0 = lam_e0 + lam_ae0
        Yeq0 = lam_e0 / Lam0

        deltas = {
            "2f-etau (muonic)": 0.5 * min(dn, dnb),
            "3f-mix1 (eq)":     (2.0 / 3.0) * min(dn, dnb),
            "MB (many-body)":   ne_v - (-N / 6.0 + Ne / 2.0 + np.sqrt(4 * N**2 + 12 * Ne**2) / 6.0),
            "MX (maximal)":     (dn + dnb) / 3.0,
        }
        print(f"\n  Theorem 2 Closure Bias on {key} (alpha={nae_v/ne_v:.3f}, r_x={nx_v/(ne_v+nae_v):.3f}, Ye_eq0={Yeq0:.4f}):")
        for nm, D in deltas.items():
            ne_eq, nae_eq = ne_v - D, nae_v - D
            p_nu, p_nb = 1.0 - D / dn, 1.0 - D / dnb
            lam_e_1w = ne_eq * rate_e(Ee)
            lam_ae_1w = nae_eq * rate_ae(Eae)
            Ee_2w = (p_nu * ne_v * Ee + 0.5 * (1.0 - p_nu) * nx_v * Ex) / ne_eq
            Eae_2w = (p_nb * nae_v * Eae + 0.5 * (1.0 - p_nb) * nx_v * Ex) / nae_eq
            lam_e_2wg = ne_eq * rate_e(Ee_2w)
            lam_ae_2wg = nae_eq * rate_ae(Eae_2w)
            lam_e_2ws = p_nu * ne_v * rate_e(Ee) + 0.5 * (1.0 - p_nu) * nx_v * rate_e(Ex)
            lam_ae_2ws = p_nb * nae_v * rate_ae(Eae) + 0.5 * (1.0 - p_nb) * nx_v * rate_ae(Ex)
            ratio_spec_formula = 1.0 + (D * nx_v) / (2.0 * dn * ne_eq) * (rate_e(Ex) / rate_e(Ee) - 1.0)
            assert abs(lam_e_2ws / lam_e_1w - ratio_spec_formula) < 1e-12
            if p_nu >= 0.0:
                assert lam_e_2ws >= lam_e_2wg - 1e-12
            print(f"    {nm:18s}: p_nu={p_nu:+.3f}, <Ee>2w={Ee_2w:5.2f} | "
                  f"kap_1w={(lam_e_1w+lam_ae_1w)/Lam0:.3f}, kap_2wg={(lam_e_2wg+lam_ae_2wg)/Lam0:.3f}, kap_2ws={(lam_e_2ws+lam_ae_2ws)/Lam0:.3f} | "
                  f"lam_e(2ws/1w)={lam_e_2ws/lam_e_1w:5.2f}x | "
                  f"Yeq: 1w={lam_e_1w/(lam_e_1w+lam_ae_1w):.4f}, 2wg={lam_e_2wg/(lam_e_2wg+lam_ae_2wg):.4f}, 2ws={lam_e_2ws/(lam_e_2ws+lam_ae_2ws):.4f}")

    # 1D. Theorem 2B: Exact f_ELN persistence under 1-way Y_ab
    fe_t, fae_t = 0.25, 0.55
    ne_t, nae_t, nx_t = 1.0, 1.10, 0.10
    N_t = ne_t + nae_t + 2 * nx_t
    Ne_t = ne_t - nae_t
    D_MB_t = ne_t - (-N_t / 6.0 + Ne_t / 2.0 + np.sqrt(4 * N_t**2 + 12 * Ne_t**2) / 6.0)
    f_eln_old = (fe_t * ne_t - fae_t * nae_t) / (ne_t - nae_t)
    f_eln_new = (fe_t * (ne_t - D_MB_t) - fae_t * (nae_t - D_MB_t)) / (ne_t - nae_t)
    lhs_pers = (ne_t - D_MB_t) / (nae_t - ne_t)
    rhs_pers = (1.0 - fae_t) / (fae_t - fe_t)
    assert f_eln_old > 1.0 and f_eln_new > 1.0 and (lhs_pers >= rhs_pers)
    print(f"\n[PASS] Theorem 2B (f_ELN persistence): alpha=1.10, f_e={fe_t}, f_ae={fae_t} -> f_ELN: {f_eln_old:.2f} -> {f_eln_new:.2f} (>=1 persists after full MB)")


# ==============================================================================
# PART 2: THEOREMS 3 & 4 — 3-FLAVOR COLLISIONAL PURITY-ELLIPSOID & ZERO-YEDOT
# ==============================================================================

def purity_ellipsoid_bounds(G, fcl):
    G = np.asarray(G, dtype=float)
    fcl = np.asarray(fcl, dtype=float)
    Gtot = np.sum(G)
    fbar = np.sum(G * fcl) / Gtot
    VG = np.sum(G * (fcl - fbar)**2)
    coh_ceil = 0.25 * VG
    df_lo, df_hi, q_lo, q_hi = [], [], [], []
    for k in range(len(G)):
        mid = -0.5 * (fcl[k] - fbar)
        rad = 0.5 * np.sqrt((Gtot - G[k]) / (G[k] * Gtot) * VG)
        df_lo.append(mid - rad)
        df_hi.append(mid + rad)
        q_lo.append(-G[k] * (mid + rad))
        q_hi.append(-G[k] * (mid - rad))
    return np.array(df_lo), np.array(df_hi), np.array(q_lo), np.array(q_hi), coh_ceil


def run_iso_qke(G, Gb, fcl, fclb, t_end=15000.0, t_avg_start=5000.0, include_dc=True, include_vac=False):
    """Integrate N_f-flavor isotropic QKE with 8th-order ODE quadrature accumulators."""
    nf = len(G)
    sz = nf * nf
    qke_dim = 2 * sz
    K = np.diag(G)
    Kb = np.diag(Gb)
    Req = np.diag(fcl.astype(complex))
    Rbeq = np.diag(fclb.astype(complex))
    rng = np.random.default_rng(123)
    R0 = Req.copy()
    Rb0 = Rbeq.copy()
    for i in range(nf):
        for j in range(i + 1, nf):
            c = 1e-6 * (rng.normal() + 1j * rng.normal())
            cb = 1e-6 * (rng.normal() + 1j * rng.normal())
            R0[i, j] = c; R0[j, i] = c.conjugate()
            Rb0[i, j] = cb; Rb0[j, i] = cb.conjugate()

    Hvac = np.zeros((nf, nf), dtype=complex)
    if include_vac:
        Hvac = 1e-3 * np.array([[0.0, 0.5, 0.2], [0.5, 1.0, 0.4], [0.2, 0.4, 2.0]], dtype=complex)[:nf, :nf]

    def pack(R, Rb):
        v = np.empty(qke_dim)
        idx = 0
        for M in (R, Rb):
            for i in range(nf):
                v[idx] = M[i, i].real
                idx += 1
            for i in range(nf):
                for j in range(i + 1, nf):
                    v[idx] = M[i, j].real
                    v[idx + 1] = M[i, j].imag
                    idx += 2
        return v

    def unpack(y):
        mats = []
        for off in (0, sz):
            M = np.zeros((nf, nf), dtype=complex)
            idx = off
            for i in range(nf):
                M[i, i] = y[idx]
                idx += 1
            for i in range(nf):
                for j in range(i + 1, nf):
                    M[i, j] = y[idx] + 1j * y[idx + 1]
                    M[j, i] = y[idx] - 1j * y[idx + 1]
                    idx += 2
            mats.append(M)
        return mats[0], mats[1]

    def qke_deriv(y_qke):
        R, Rb = unpack(y_qke)
        H = (R - Rb) + Hvac
        Hb = (R - Rb) - Hvac
        if include_dc:
            C = 0.5 * (K @ (Req - R) + (Req - R) @ K)
            Cb = 0.5 * (Kb @ (Rbeq - Rb) + (Rbeq - Rb) @ Kb)
        else:
            C = -0.5 * (K @ R + R @ K) + np.diag(G * np.diag(R).real)
            Cb = -0.5 * (Kb @ Rb + Rb @ Kb) + np.diag(Gb * np.diag(Rb).real)
        dR = -1j * (H @ R - R @ H) + C
        dRb = -1j * (Hb @ Rb - Rb @ Hb) + Cb
        return pack(dR, dRb), R, Rb

    def rhs1(t, y):
        dq, _, _ = qke_deriv(y[:qke_dim])
        ce = G[0] * (fcl[0] - y[0])
        ceb = Gb[0] * (fclb[0] - y[sz])
        return np.concatenate([dq, [ce - ceb]])

    y0_1 = np.concatenate([pack(R0, Rb0), [0.0]])
    sol1 = solve_ivp(rhs1, [0.0, t_avg_start], y0_1, method="DOP853", rtol=1e-10, atol=1e-13)
    y_mid_qke = sol1.y[:qke_dim, -1]
    int_eln_1 = sol1.y[qke_dim, -1]
    R_mid, _ = unpack(y_mid_qke)
    tr_r2_start = np.trace(R_mid @ R_mid).real

    def rhs2(t, y):
        yq = y[:qke_dim]
        dq, _, _ = qke_deriv(yq)
        f_d = yq[:nf]
        fb_d = yq[sz:sz + nf]
        coh_inst = 0.0
        idx = nf
        for i in range(nf):
            for j in range(i + 1, nf):
                coh_inst += (G[i] + G[j]) * (yq[idx]**2 + yq[idx + 1]**2)
                idx += 2
        ce = G[0] * (fcl[0] - f_d[0])
        ceb = Gb[0] * (fclb[0] - fb_d[0])
        return np.concatenate([dq, f_d, fb_d, f_d**2, [coh_inst, ce - ceb]])

    y0_2 = np.concatenate([y_mid_qke, np.zeros(3 * nf + 2)])
    sol2 = solve_ivp(rhs2, [t_avg_start, t_end], y0_2, method="DOP853", rtol=1e-10, atol=1e-13)
    y_end = sol2.y[:, -1]
    R_end, _ = unpack(y_end[:qke_dim])
    tr_r2_end = np.trace(R_end @ R_end).real

    dt_win = t_end - t_avg_start
    acc = y_end[qke_dim:]
    f_avg = acc[0:nf] / dt_win
    fb_avg = acc[nf:2 * nf] / dt_win
    f2_avg = acc[2 * nf:3 * nf] / dt_win
    var_f = np.maximum(f2_avg - f_avg**2, 0.0)
    coh_sum = acc[3 * nf] / dt_win
    int_eln = int_eln_1 + acc[3 * nf + 1]
    d_eln = (y_end[0] - y_end[sz]) - (R0[0, 0].real - Rb0[0, 0].real)
    bdy_term = (tr_r2_end - tr_r2_start) / (2.0 * dt_win)
    return f_avg, fb_avg, var_f, coh_sum, int_eln, d_eln, bdy_term


def verify_part2():
    print("\n" + "=" * 78)
    print("PART 2: 3-FLAVOR COLLISIONAL PURITY-ELLIPSOID & ZERO-STEADY-YEDOT THEOREMS")
    print("=" * 78)

    # 2A. Algebraic matrix verification of Theorem 4 (both 2610.36486 and 2604.06404 conventions)
    rng = np.random.default_rng(77)
    Nang, Nerg = 12, 5
    v = rng.normal(size=(Nang, 3))
    v /= np.linalg.norm(v, axis=1, keepdims=True)
    w = np.ones((Nerg, Nang)) / (Nerg * Nang)
    rand_h = lambda: (lambda A: 0.5 * (A + np.swapaxes(A.conj(), -1, -2)))(
        rng.normal(size=(Nerg, Nang, 3, 3)) + 1j * rng.normal(size=(Nerg, Nang, 3, 3))
    )
    f, fb = rand_h(), rand_h()
    D0 = np.einsum("ea,eaij->ij", w, f - fb)
    D1 = np.einsum("ea,ak,eaij->kij", w, v, f - fb)
    c_diff = np.zeros((3, 3), dtype=complex)
    tr_fc = 0.0
    for e in range(Nerg):
        for a in range(Nang):
            H = D0 - np.einsum("k,kij->ij", v[a], D1)
            cf = H @ f[e, a] - f[e, a] @ H
            cfb = H @ fb[e, a] - fb[e, a] @ H
            c_diff += w[e, a] * (cf - cfb)
            tr_fc += w[e, a] * np.trace(f[e, a] @ cf)
    assert np.max(np.abs(c_diff)) < 1e-14 and abs(tr_fc) < 1e-14
    print(f"[PASS] Multi-angle 3x3 matrix identities: max|int[H,f-fb]|={np.max(np.abs(c_diff)):.2e}, |Tr(f[H,f])|={abs(tr_fc):.2e}")

    # 2A-bis. Exact charge & lepton-number conservation audit of ALL 21 SM weak reactions in 2610.36486 Table I
    #         Tuple: (label, reaction, d_e_net [n_e- - n_e+], d_nue_net [n_nue - n_anue], d_mu_net, d_numu_net, d_p)
    sm_reactions = [
        ("CC-e1",  "nu_e + n -> p + e^-",                 +1, -1,  0,  0, +1),
        ("CC-e2",  "anu_e + p -> n + e^+",                -1, +1,  0,  0, -1),
        ("CC-e3",  "nu_e + A'(N+1,Z-1) -> A(N,Z) + e^-",  +1, -1,  0,  0, +1),
        ("CC-e4",  "anu_e + e^- + p -> n",                -1, +1,  0,  0, -1),
        ("PP-ee",  "e^- + e^+ -> nu_a + anu_a",            0,  0,  0,  0,  0),
        ("PP-A*",  "A^* -> A + nu_a + anu_a",              0,  0,  0,  0,  0),
        ("PP-NN",  "N + N -> N + N + nu_a + anu_a",        0,  0,  0,  0,  0),
        ("PP-pl",  "gamma^*_{T/A/M/L} -> nu_a + anu_a",    0,  0,  0,  0,  0),
        ("ES-N",   "nu + N -> nu + N",                     0,  0,  0,  0,  0),
        ("ES-A",   "nu + A -> nu + A",                     0,  0,  0,  0,  0),
        ("ES-Al",  "nu + A_light -> nu + A_light",         0,  0,  0,  0,  0),
        ("IS-e",   "e^-/+ + nu -> e^-/+ + nu",             0,  0,  0,  0,  0),
        ("CC-mu1", "nu_mu + n -> p + mu^-",                0,  0, +1, -1, +1),
        ("CC-mu2", "anu_mu + p -> n + mu^+",               0,  0, -1, +1, -1),
        ("IS-mu",  "mu^-/+ + nu -> mu^-/+ + nu",           0,  0,  0,  0,  0),
        ("LFE-1",  "nu_mu + e^- -> nu_e + mu^-",          -1, +1, +1, -1,  0),
        ("LFE-2",  "anu_mu + e^+ -> anu_e + mu^+",        +1, -1, -1, +1,  0),
        ("LFC-1",  "anu_e + e^- -> anu_mu + mu^-",        -1, +1, +1, -1,  0),
        ("LFC-2",  "nu_e + e^+ -> nu_mu + mu^+",          +1, -1, -1, +1,  0),
        ("ILD-1",  "nu_mu + anu_e + e^- -> mu^-",         -1, +1, +1, -1,  0),
        ("ILD-2",  "anu_mu + nu_e + e^+ -> mu^+",         +1, -1, -1, +1,  0),
    ]
    assert len(sm_reactions) == 21
    for lbl, rxn, de, dnue, dmu, dnumu, dp in sm_reactions:
        assert de + dnue == 0, f"L_e violated in {lbl}"
        assert dmu + dnumu == 0, f"L_mu violated in {lbl}"
        assert dp == de + dmu, f"Charge neutrality violated in {lbl}"
        if lbl.startswith("PP"):
            assert de == 0 and dnue == 0  # pair processes strictly contribute ZERO to dYe/dt!
    print(f"[PASS] Theorem 4 SM reaction audit (all {len(sm_reactions)} reactions from 2610.36486 Table I):")
    print("       ALL 21 channels satisfy dL_e = d(n_e- - n_e+) + d(n_nue - n_anue) = 0, dL_mu = 0, and dQ = 0;")
    print("       All 4 PP channels (including e^- e^+ <-> nu anu) have d(n_e- - n_e+) = 0, d(n_nue - n_anue) = 0 identically.")

    # Verify QKE-noDC purity decay rate identity: d/dt Tr(rho^2) = -4 sum_{a<b} Gamma_{ab} |S_{ab}|^2 = -2 sum_{a<b} (G_a+G_b)|S_{ab}|^2
    G_chk = np.array([0.045, 0.015, 0.0020])
    K_chk = np.diag(G_chk)
    R_chk = f[0, 0]
    H_chk = D0
    C_nodc_chk = -0.5 * (K_chk @ R_chk + R_chk @ K_chk) + np.diag(G_chk * np.diag(R_chk).real)
    dTr_nodc = (2.0 * np.trace(R_chk @ (-1j * (H_chk @ R_chk - R_chk @ H_chk) + C_nodc_chk))).real
    dTr_exact = -4.0 * sum(0.5 * (G_chk[a] + G_chk[b]) * abs(R_chk[a, b])**2 for a in range(3) for b in range(a + 1, 3))
    assert abs(dTr_nodc - dTr_exact) < 1e-14

    # 2B. Test 1: Chaotic 2-flavor benchmark of Liu, Johns & Nagakura (2611.11351 SM Sec. S3, kappa_e=0.055025)
    q2, p2 = 0.8341403488, 0.4690688184
    qb2, pb2 = 0.9503153116, 0.8028357092
    G2 = np.array([0.055025, 0.007619307568])
    Gb2 = np.array([0.013453126276, 0.0039162267436])
    fcl2 = np.array([(q2 + p2) / 2.0, (q2 - p2) / 2.0])
    fclb2 = np.array([(qb2 + pb2) / 2.0, (qb2 - pb2) / 2.0])
    f_c, fb_c, var_c, coh_c, int_c, deln_c, bdy_c = run_iso_qke(G2, Gb2, fcl2, fclb2, t_end=15000.0, t_avg_start=5000.0)
    df_lo2, df_hi2, _, _, ceil2 = purity_ellipsoid_bounds(G2, fcl2)
    df2 = f_c - fcl2
    lhs2 = np.sum(G2 * df2**2) + np.sum(G2 * var_c) + coh_c
    rhs2 = -np.sum(G2 * fcl2 * df2)
    assert df_lo2[0] <= df2[0] <= df_hi2[0] + 1e-9
    assert coh_c + np.sum(G2 * var_c) <= ceil2 + 1e-9
    assert abs(lhs2 + bdy_c - rhs2) / abs(rhs2) < 1e-7
    assert abs(lhs2 - rhs2) / abs(rhs2) < 5e-3
    assert abs(int_c - deln_c) < 1e-8
    print(f"[PASS] Test 1 (2611.11351 chaotic benchmark, kappa_e=0.055025):")
    print(f"       <df_e>={df2[0]:+.6f} in [{df_lo2[0]:+.6f}, {df_hi2[0]:+.6f}]; Coh+Var={coh_c+np.sum(G2*var_c):.4e} <= ceil={ceil2:.4e} ({(coh_c+np.sum(G2*var_c))/ceil2*100:.1f}%)")
    print(f"       Purity finite-window err={abs(lhs2+bdy_c-rhs2)/abs(rhs2):.2e}, asymp err={abs(lhs2-rhs2)/abs(rhs2):.2e}; Thm 4 ELN diff={abs(int_c-deln_c):.2e}")

    # 2C. Test 2: Full 3-flavor npe-mu CFI (2610.36486 opacity hierarchy G_e:G_mu:G_tau = 22.5:7.5:1)
    G3 = np.array([0.045, 0.015, 0.0020])
    Gb3 = np.array([0.014, 0.008, 0.0018])
    fcl3 = np.array([0.55, 0.48, 0.20])
    fclb3 = np.array([0.75, 0.58, 0.22])
    f_full, fb_full, var3, coh3, int3, deln3, bdy3 = run_iso_qke(G3, Gb3, fcl3, fclb3, t_end=15000.0, t_avg_start=6000.0, include_dc=True)
    f_nodc, _, _, _, _, _, _ = run_iso_qke(G3, Gb3, fcl3, fclb3, t_end=4000.0, t_avg_start=2500.0, include_dc=False)
    df_lo3, df_hi3, _, _, ceil3 = purity_ellipsoid_bounds(G3, fcl3)
    df3 = f_full - fcl3
    df3_nodc = f_nodc - fcl3
    df_eq3 = np.mean(fcl3) - fcl3[0]  # exact 3-flavor equipartition shift = -0.140000
    lhs3 = np.sum(G3 * df3**2) + np.sum(G3 * var3) + coh3
    rhs3 = -np.sum(G3 * fcl3 * df3)
    for k in range(3):
        assert df_lo3[k] - 1e-6 <= df3[k] <= df_hi3[k] + 1e-6
    assert coh3 + np.sum(G3 * var3) <= ceil3 + 1e-9
    assert abs(lhs3 + bdy3 - rhs3) / abs(rhs3) < 1e-7
    assert abs(lhs3 - rhs3) / abs(rhs3) < 5e-3
    assert abs(int3 - deln3) < 1e-8
    overest_nodc = abs(df3_nodc[0] / df3[0])
    overest_eq = abs(df_eq3 / df3[0])
    # Verify QKE-noDC does NOT relax to exact equipartition here (overshoots -0.1400 to -0.1653!)
    assert abs(df3_nodc[0] - df_eq3) > 0.02
    assert overest_nodc > 10.0 and overest_eq > 9.0
    print(f"[PASS] Test 2 (3-flavor npe-mu QKE-fullC vs QKE-noDC & equipartition, 2610.36486 hierarchy):")
    print(f"       QKE-fullC <df> = [{df3[0]:+.6f}, {df3[1]:+.6f}, {df3[2]:+.6f}] (tau hits {df3[2]/df_hi3[2]*100:.1f}% of ceiling {df_hi3[2]:+.6f})")
    print(f"       Exact equipartition df_e^eq = {df_eq3:+.6f} ({overest_eq:.2f}x |df_e^fullC|); QKE-noDC df_e = {df3_nodc[0]:+.6f} ({overest_nodc:.2f}x; NOT exact equipartition!)")
    print(f"       Purity finite-window err={abs(lhs3+bdy3-rhs3)/abs(rhs3):.2e}, asymp err={abs(lhs3-rhs3)/abs(rhs3):.2e}; Thm 4 ELN diff={abs(int3-deln3):.2e}")

    # Verify Theorem 3 Corollary 1 (mu-tau symmetric 3-flavor exact equipartition suppression bound)
    Ge_sym, Gx_sym = 0.045, 0.0020
    df_lo_s, df_hi_s, _, _, _ = purity_ellipsoid_bounds([Ge_sym, Gx_sym, Gx_sym], [0.55, 0.20, 0.20])
    max_full_sym = abs(df_lo_s[0])
    exact_sym_formula = (2.0 * Gx_sym / (Ge_sym + 2.0 * Gx_sym)) * (0.55 - 0.20)
    assert abs(max_full_sym - exact_sym_formula) < 1e-14
    ratio_eq_bound = ((2.0 / 3.0) * (0.55 - 0.20)) / max_full_sym
    assert abs(ratio_eq_bound - (Ge_sym + 2.0 * Gx_sym) / (3.0 * Gx_sym)) < 1e-13
    print(f"[PASS] Theorem 3 Cor. 1 (mu-tau symmetric conditional equipartition bound): (G_e+2G_x)/(3G_x) = {ratio_eq_bound:.4f}x verified")

    # 2D. Test 3: 3-flavor QKE WITH H_vac != 0
    f_v, _, var_v, coh_v, int_v, deln_v, bdy_v = run_iso_qke(G3, Gb3, fcl3, fclb3, t_end=15000.0, t_avg_start=6000.0, include_dc=True, include_vac=True)
    df_v = f_v - fcl3
    lhs_v = np.sum(G3 * df_v**2) + np.sum(G3 * var_v) + coh_v
    rhs_v = -np.sum(G3 * fcl3 * df_v)
    for k in range(3):
        assert df_lo3[k] - 1e-6 <= df_v[k] <= df_hi3[k] + 1e-6
    assert abs(lhs_v + bdy_v - rhs_v) / abs(rhs_v) < 1e-7
    assert abs(lhs_v - rhs_v) / abs(rhs_v) < 5e-3
    assert abs(int_v - deln_v) > 1e-3
    print(f"[PASS] Test 3 (3-flavor QKE with H_vac != 0): Purity bounds STILL hold (exact err={abs(lhs_v+bdy_v-rhs_v)/abs(rhs_v):.2e}, asymp={abs(lhs_v-rhs_v)/abs(rhs_v):.2e}), while H_vac breaks ELN (int={int_v:.5f} != Delta={deln_v:.5f})")

    # 2E. Test 4: 3-flavor sign-reversal in demuonized outer disk (f_mu^cl > f_e^cl > f_tau^cl)
    G_dm = np.array([0.040, 0.015, 0.002])
    Gb_dm = np.array([0.012, 0.006, 0.0018])
    fcl_dm = np.array([0.45, 0.65, 0.15])
    fclb_dm = np.array([0.60, 0.30, 0.15])
    df_lo_d, df_hi_d, _, _, _ = purity_ellipsoid_bounds(G_dm, fcl_dm)
    f_dm, _, var_d, coh_d, _, _, bdy_d = run_iso_qke(G_dm, Gb_dm, fcl_dm, fclb_dm, t_end=15000.0, t_avg_start=6000.0, include_dc=True)
    df_dm = f_dm - fcl_dm
    fbar_dm = np.sum(G_dm * fcl_dm) / np.sum(G_dm)
    lhs_d = np.sum(G_dm * df_dm**2) + np.sum(G_dm * var_d) + coh_d
    rhs_d = -np.sum(G_dm * fcl_dm * df_dm)
    assert abs(lhs_d + bdy_d - rhs_d) / abs(rhs_d) < 1e-7
    assert fcl_dm[0] < fbar_dm and df_lo_d[0] < 0.0 < df_hi_d[0] and df_dm[0] < -0.005
    assert df_lo_d[0] <= df_dm[0] <= df_hi_d[0]
    print(f"[PASS] Test 4 (3-flavor sign-reversal, f_e^cl={fcl_dm[0]:.2f} < fbar_G={fbar_dm:.4f}):")
    print(f"       Bound df_e in [{df_lo_d[0]:+.6f}, {df_hi_d[0]:+.6f}]; realized df_e = {df_dm[0]:+.6f} ({df_dm[0]/df_lo_d[0]*100:.1f}% of negative bound; exact purity err={abs(lhs_d+bdy_d-rhs_d)/abs(rhs_d):.2e})")


# ==============================================================================
# PART 3: THEOREM 5 — TWO-LAYER REACTION-DIFFUSION FINITE-TAU_A SHUNT THEOREM
# ==============================================================================

def solve_two_layer_rd(Gamma_a, kappa_s, tau_a, tau_adv2=3.0e4, n_heavy=2.0, c_b=0.5, return_details=False):
    """Numerically stabilized closed-form solution of semi-infinite 2-species diffusion-absorption-BGK PDE + Layer 2 BGK."""
    gamma_mix = n_heavy / (1.0 + n_heavy)
    D1 = 1.0 / (3.0 * (Gamma_a + kappa_s))
    D2 = n_heavy / (3.0 * kappa_s)
    if np.isinf(tau_a):
        lam = np.sqrt(Gamma_a / D1)
        u0 = c_b / (c_b + D1 * lam)
        Fe = c_b * (1.0 - u0)
        if return_details:
            return Fe, 0.0, Fe, 1.0 - u0, u0 / lam, 0.0
        return Fe, 0.0, Fe, 1.0 - u0

    k = gamma_mix / tau_a
    a11, a12 = (Gamma_a + k) / D1, -k / D1
    a21, a22 = -k / D2, k / D2
    tr = a11 + a22
    det = Gamma_a * k / (D1 * D2)
    disc = np.sqrt((a11 - a22)**2 + 4.0 * a12 * a21)
    mu1 = 0.5 * (tr + disc)
    mu2 = det / mu1
    lam1, lam2 = np.sqrt(mu1), np.sqrt(mu2)
    e1 = np.array([1.0, (-k / D2) / (mu1 - a22)])
    e2 = np.array([1.0 - mu2 * D2 / k, 1.0])

    # Column-scaled BC linear system for O(1) conditioning across arbitrary tau_a
    A_bc = np.array([
        [(D1 + c_b / lam1) * e1[0],           (D1 * lam2 + c_b) * e2[0]],
        [(D2 + n_heavy * c_b / lam1) * e1[1], (D2 * lam2 + n_heavy * c_b) * e2[1]],
    ])
    sol = np.linalg.solve(A_bc, np.array([c_b, n_heavy * c_b]))
    a1 = sol[0] / lam1
    a2 = sol[1]

    u0 = a1 * e1[0] + a2 * e2[0]
    vt0 = a1 * e1[1] + a2 * e2[1]
    ne0 = 1.0 - u0
    Fe = c_b * ne0
    Fx = n_heavy * c_b * (1.0 - vt0)
    Ftot = Fe + Fx
    decay2 = np.exp(-tau_adv2 / tau_a)
    Fe_out2 = decay2 * Fe + (1.0 - decay2) * (Ftot / (1.0 + n_heavy))

    if return_details:
        # Exact analytical integrals: int_0^inf u(z) dz and int_0^inf (u(z) - vt(z))^2 dz
        int_u = a1 * e1[0] / lam1 + a2 * e2[0] / lam2
        d1 = a1 * (e1[0] - e1[1])
        d2 = a2 * (e2[0] - e2[1])
        int_diff_sq = d1**2 / (2.0 * lam1) + 2.0 * d1 * d2 / (lam1 + lam2) + d2**2 / (2.0 * lam2)
        return Fe, Fx, Fe_out2, ne0, int_u, int_diff_sq
    return Fe, Fx, Fe_out2, ne0


def marshak_amplification_exact(r, n_heavy=2.0, c_b=0.5):
    """Exact tau_a -> 0+ Marshak-BC ratio F_tot(0+)/F_NM for arbitrary r = kappa_a/kappa_s and c_b > 0."""
    deep = np.sqrt(1.0 + n_heavy * (1.0 + r))
    num = 1.0 + (1.0 / c_b) * np.sqrt(r / (3.0 * (1.0 + r)))
    den = 1.0 + (1.0 / ((1.0 + n_heavy) * c_b)) * np.sqrt(r * (1.0 + n_heavy * (1.0 + r)) / (3.0 * (1.0 + r)))
    return deep * (num / den)


def verify_part3():
    print("\n" + "=" * 78)
    print("PART 3: TWO-LAYER REACTION-DIFFUSION FINITE-TAU_A SHUNT THEOREM")
    print("=" * 78)

    # 3A. Verify exact finite-c_b Marshak amplification AND deep-diffusion limit across r = kappa_a/kappa_s
    for n_heavy, label in [(2.0, "3-flavor (npe)"), (1.0, "2-flavor e-tau (muonic)")]:
        for r in [0.01, 0.1, 1.0, 3.0, 10.0]:
            ks = 1.0
            Ga = r * ks
            # Finite c_b = 0.5 exact Marshak check
            Fe_nm, _, _, _ = solve_two_layer_rd(Ga, ks, np.inf, n_heavy=n_heavy, c_b=0.5)
            Fe0, Fx0, _, _ = solve_two_layer_rd(Ga, ks, 1e-10, n_heavy=n_heavy, c_b=0.5)
            exact_m = marshak_amplification_exact(r, n_heavy=n_heavy, c_b=0.5)
            assert abs((Fe0 + Fx0) / Fe_nm - exact_m) / exact_m < 1e-4
            # Deep-diffusion limit (c_b -> inf, or equivalently scattering-dominated r -> 0+)
            Fe_nm_d, _, _, _ = solve_two_layer_rd(Ga, ks, np.inf, n_heavy=n_heavy, c_b=1e5)
            Fe0_d, Fx0_d, _, _ = solve_two_layer_rd(Ga, ks, 1e-10, n_heavy=n_heavy, c_b=1e5)
            deep_amp = np.sqrt(1.0 + n_heavy * (1.0 + r))
            assert abs((Fe0_d + Fx0_d) / Fe_nm_d - deep_amp) / deep_amp < 1e-4
        print(f"[PASS] Exact Marshak & deep-diffusion amplification ({label}) verified to <1e-4 across r in [0.01, 10]")

    # 3B. Verify exact variational monotonicity dF_tot/dtau_a = -(gmix/tau_a^2) * int (u-v~)^2 dz < 0
    #     and exact depth-integrated conservation law Gamma_a * int_0^inf u(z) dz == F_tot(tau_a)
    tau_abs = 150.0   # ns (2510.15028 Fig. 12 around rho ~ 10^{13} g/cm^3)
    Ga = 1.0 / tau_abs
    ks = 1.0 / 150.0  # r = kappa_a / kappa_s = 1.0
    tau_adv2 = 3.0e4  # 30 us (~10 km / c)
    gmix = 2.0 / 3.0
    for ta in [0.5, 10.0, 50.0, 500.0, 8081.0]:
        Fe, Fx, _, _, int_u, int_diff_sq = solve_two_layer_rd(Ga, ks, ta, tau_adv2, return_details=True)
        Ftot = Fe + Fx
        assert abs(Ga * int_u - Ftot) / Ftot < 1e-12
        eps = ta * 1e-6
        Fp = sum(solve_two_layer_rd(Ga, ks, ta + eps, tau_adv2)[:2])
        Fm = sum(solve_two_layer_rd(Ga, ks, ta - eps, tau_adv2)[:2])
        dF_num = (Fp - Fm) / (2.0 * eps)
        dF_exact = -(gmix / ta**2) * int_diff_sq
        assert dF_exact < 0.0 and abs(dF_num - dF_exact) / abs(dF_exact) < 1e-6
    print("[PASS] Exact variational identity dF_tot/dtau_a = -(gamma_mix/tau_a^2) int(u-v~)^2 dz < 0 (<1e-6)")
    print("       and depth-integrated conservation Gamma_a int_0^inf (n_th - n_e) dz = F_tot(tau_a) (<1e-12)")

    # 3C. Verify exact small-tau_a & large-tau_a asymptotic expansions (proving strict interior global minimum existence)
    D1 = 1.0 / (3.0 * (Ga + ks))
    D2 = 2.0 / (3.0 * ks)
    Deff = D1 + D2
    Fe_nm, _, _, ne0_nm = solve_two_layer_rd(Ga, ks, np.inf, tau_adv2)
    Ftot0 = 0.5 * 3.0 * np.sqrt(Deff * Ga) / (0.5 * 3.0 + np.sqrt(Deff * Ga))
    dJ = (D2 - 2.0 * D1) / (3.0 * Deff) * Ftot0
    C_small = dJ**2 * np.sqrt((1.0 / D1 + 1.0 / D2) / gmix)
    ta_s = 1e-6 * tau_abs
    Fe_s, Fx_s, Fe2_s, _ = solve_two_layer_rd(Ga, ks, ta_s, tau_adv2)
    assert abs((Ftot0 - (Fe_s + Fx_s)) / np.sqrt(ta_s) - C_small) / C_small < 1e-2
    assert Fe2_s < Ftot0 / 3.0

    lam_nm = np.sqrt(Ga / D1)
    u0_nm = 1.0 - ne0_nm
    C_large = gmix * u0_nm * (2.0 - u0_nm) / (2.0 * lam_nm) + gmix * tau_adv2 * Fe_nm
    ta_l = 1e6 * tau_abs
    _, _, Fe2_l, _ = solve_two_layer_rd(Ga, ks, ta_l, tau_adv2)
    assert abs((Fe_nm - Fe2_l) * ta_l - C_large) / C_large < 5e-3
    assert Fe2_l < Fe_nm
    print("[PASS] Strict interior global minimum existence proved analytically via small-tau_a (C*sqrt(tau_a) > 0)")
    print("       and large-tau_a (C_large/tau_a > 0) asymptotics (verified to <1% at 10^-6 and 10^6 tau_abs)")

    # 3D. Transparent comparison at r = kappa_a/kappa_s = 1 vs published 3D DD2-13 / DD2-11 ratios
    deep_r1 = np.sqrt(3.0 + 2.0 * 1.0)
    marshak_r1 = marshak_amplification_exact(1.0, n_heavy=2.0, c_b=0.5)
    Fe_13, Fx_13, Fe2_13, ne0_13 = solve_two_layer_rd(Ga, ks, 0.5, tau_adv2)
    Fe_sl, Fx_sl, Fe2_sl, ne0_sl = solve_two_layer_rd(Ga, ks, 50.0, tau_adv2)
    ratio_13_11_slab = (Fe2_13 / Fe_nm) * 3.0

    (Le11, Lae11, Lx11), _ = QIU25B_SPECTRA["DD2-11 [5,22]ms"]
    (Le13, Lae13, Lx13), _ = QIU25B_SPECTRA["DD2-13 [5,22]ms"]
    Ltot11 = Le11 + Lae11 + 2.0 * Lx11
    Ltot13 = Le13 + Lae13 + 2.0 * Lx13
    assert abs(deep_r1 - np.sqrt(5.0)) < 1e-12
    assert abs(marshak_r1 - 2.52509) < 1e-4
    assert abs(ratio_13_11_slab - 2.5195) < 1e-3
    print(f"       At kappa_s = Gamma_a (r=1, c_b=1/2): deep-diffusion sqrt(3+2r) = sqrt(5) = {deep_r1:.4f},")
    print(f"       exact Marshak F_tot(0+)/F_NM = {marshak_r1:.4f}, 1D slab DD2-13/DD2-11 = 3*(F_e2/F_NM) = {ratio_13_11_slab:.4f}")
    print(f"       vs published 3D DD2-13/DD2-11 ratios (2510.15028 Fig. 2): L_nue={Le13/Le11:.3f}, L_anue={Lae13/Lae11:.3f}, L_nux={Lx13/Lx11:.3f}, L_tot={Ltot13/Ltot11:.3f}")
    print(f"       (1D semi-infinite constant-opacity slab overpredicts 3D ratios; scattering floor r->0+ is sqrt(3)={np.sqrt(3):.4f})")

    # 3E. Numerical observation of unimodality (single interior extremum) at chosen parameters & across 70-point grid
    tg = np.logspace(-2, 6, 4000)
    vals = np.array([solve_two_layer_rd(Ga, ks, ta, tau_adv2)[2] / Fe_nm for ta in tg])
    ne0_curve = np.array([solve_two_layer_rd(Ga, ks, ta, tau_adv2)[3] for ta in tg])
    dv = np.diff(vals)
    sig = np.sign(np.where(np.abs(dv) < 1e-14, 0.0, dv))
    sig = sig[sig != 0]
    n_ext_bench = int(np.sum(sig[:-1] * sig[1:] < 0))
    i_min = int(np.argmin(vals))
    res_min = minimize_scalar(
        lambda logt: solve_two_layer_rd(Ga, ks, 10.0**logt, tau_adv2)[2] / Fe_nm,
        bounds=(np.log10(tg[max(i_min - 2, 0)]), np.log10(tg[min(i_min + 2, len(tg) - 1)])),
        method="bounded",
        options={"xatol": 1e-11},
    )
    tau_star, Fe2_min = 10.0**res_min.x, res_min.fun
    i_ne = int(np.argmin(ne0_curve))
    res_ne = minimize_scalar(
        lambda logt: solve_two_layer_rd(Ga, ks, 10.0**logt, tau_adv2)[3],
        bounds=(np.log10(tg[max(i_ne - 2, 0)]), np.log10(tg[min(i_ne + 2, len(tg) - 1)])),
        method="bounded",
        options={"xatol": 1e-11},
    )
    tau_ne_min, ne0_min = 10.0**res_ne.x, res_ne.fun
    ne0_0plus = Ftot0 / (0.5 * 3.0)
    assert n_ext_bench == 1
    assert Fe2_sl < Fe2_13 and ne0_sl > ne0_13
    assert Fe2_min < Fe2_sl / Fe_nm < Fe2_13 / Fe_nm < 1.0
    # Note subtle boundary-layer dip of single-point n_e(0)/n_th at tau_a << tau_abs (0.3783 -> min 0.3615 at 0.053 tau_abs)
    assert abs(ne0_0plus - 0.3783) < 1e-4 and abs(ne0_min - 0.3615) < 1e-4
    assert ne0_min < ne0_13 < ne0_sl < ne0_nm

    grid_all_unimodal = True
    for r_g in [0.01, 0.1, 1.0, 10.0, 100.0]:
        for adv_g in [1e-4, 1e-2, 0.1, 1.0, 10.0, 200.0, 1e4]:
            for nh_g in [1.0, 2.0]:
                tg_g = np.logspace(-6, 6, 1500)
                v_g = np.array([solve_two_layer_rd(1.0, 1.0 / r_g, t, adv_g, nh_g, 0.5)[2] for t in tg_g])
                dv_g = np.diff(v_g)
                s_g = np.sign(np.where(np.abs(dv_g) < 1e-14, 0.0, dv_g))
                s_g = s_g[s_g != 0]
                if int(np.sum(s_g[:-1] * s_g[1:] < 0)) != 1:
                    grid_all_unimodal = False
    assert grid_all_unimodal

    print(f"[PASS] Numerical unimodality & DD2-13-slow paradox (tau_abs=150 ns, kappa_s=Gamma_a, tau_adv2=30 us):")
    print(f"       DD2-13 (0.5 ns):   F_tot/F_NM={(Fe_13+Fx_13)/Fe_nm:.4f}, F_e2/F_NM={Fe2_13/Fe_nm:.4f}, n_e(0)/n_th={ne0_13:.4f}")
    print(f"       DD2-13-slow(50ns): F_tot/F_NM={(Fe_sl+Fx_sl)/Fe_nm:.4f}, F_e2/F_NM={Fe2_sl/Fe_nm:.4f}, n_e(0)/n_th={ne0_sl:.4f}")
    print(f"       Single numerical minimum: F_e2/F_NM={Fe2_min:.4f} at tau_a* = {tau_star:.1f} ns (single extremum confirmed across 70-point grid)")
    print(f"       Note: single-point n_e(0)/n_th has shallow boundary-layer dip ({ne0_0plus:.4f} -> min={ne0_min:.4f} at {tau_ne_min/tau_abs:.3f} tau_abs) before rising to {ne0_nm:.4f},")
    print("       while depth-integrated inner-disk deficit int(n_th - n_e)dz = F_tot/Gamma_a decreases strictly monotonically for all tau_a.")


# ==============================================================================
# PART 4: THEOREM 6 — KINETIC-LAG LAW, SIGN-FLIP THRESHOLD, FULL 17-ROW AUDIT 1,
#         AUDIT 2, AND MODEL ESTIMATES AT CHOSEN PARAMETERS
# ==============================================================================

def rho_x_crit_exact(alpha, Ee, Eae, Ex):
    """Amplitude-independent critical heavy-lepton fraction rho_x^crit = (n_x/2)/n_e for dYe^eq = 0."""
    Re = BETA2_FD * Ee**2 + 2.0 * Q_NP * Ee + Q_NP**2
    Rae = BETA2_FD * Eae**2 - 2.0 * Q_NP * Eae + Q_NP**2
    Rxp = BETA2_FD * Ex**2 + 2.0 * Q_NP * Ex + Q_NP**2
    Rxm = BETA2_FD * Ex**2 - 2.0 * Q_NP * Ex + Q_NP**2
    xip, xim = Rxp / Re, Rxm / Rae
    A = xim / alpha - xip
    B = alpha * xip - xim / alpha
    C = 1.0 - alpha
    # Verify exact polynomial endpoint values: P(0)=1-alpha, P(1)=(alpha-1)(xi_+-1), P(alpha)=(alpha-1)(xi_--1)
    P_fn = lambda r: A * r**2 + B * r + C
    assert abs(P_fn(0.0) - (1.0 - alpha)) < 1e-12
    assert abs(P_fn(1.0) - (alpha - 1.0) * (xip - 1.0)) < 1e-11
    assert abs(P_fn(alpha) - (alpha - 1.0) * (xim - 1.0)) < 1e-11
    if abs(A) < 1e-14:
        roots = [-C / B]
    else:
        disc = B**2 - 4.0 * A * C
        roots = [(-B + np.sqrt(disc)) / (2.0 * A), (-B - np.sqrt(disc)) / (2.0 * A)]
    valid = [r for r in roots if 0.0 < r < min(1.0, alpha)]
    assert len(valid) == 1, f"Expected unique root in (0, min(1, alpha)), got {valid}"
    return valid[0], xip, xim


def verify_part4():
    print("\n" + "=" * 78)
    print("PART 4: SIGN-FLIP THRESHOLD, FULL AUDITS 1-2 & MODEL ESTIMATES")
    print("=" * 78)

    # 4A. Theorem 6A: Unimodal kinetic-lag maximum g_kappa(x*) = (1-kappa)*kappa^(kappa/(1-kappa))
    for kap in [0.25, 1.0 / 3.0, 0.5, 0.75]:
        x_star = np.log(1.0 / kap) / (1.0 - kap)
        g_star = (1.0 - kap) * kap**(kap / (1.0 - kap))
        gp = -kap * np.exp(-kap * x_star) + np.exp(-x_star)
        gv = np.exp(-kap * x_star) - np.exp(-x_star)
        assert abs(gp) < 1e-14 and abs(gv - g_star) < 1e-14
    print(f"[PASS] Theorem 6A: Kinetic-lag peak x*(1/3)={(1.5*np.log(3)):.4f}, g(x*)={2/(3*np.sqrt(3)):.4f}")

    # 4B. Theorem 6B: Amplitude-independent sign-flip threshold rho_x^crit on DD2-NM & SFHo-NM
    print("\n  Theorem 6B: Sign-Flip Threshold rho_x^crit on Published 2510.15028 Spectra:")
    regime_checks = {}
    for key in ["DD2-NM [1,5]ms", "DD2-NM [5,22]ms", "SFHo-NM HMNS [1.5,7.5]ms", "SFHo-NM BH [12,22]ms", "SFHo-NM BH [18,28]ms"]:
        (Le, Lae, Lx), (Ee, Eae, Ex) = QIU25B_SPECTRA[key]
        ne, nae, nx = Le / Ee, Lae / Eae, Lx / Ex
        alpha = nae / ne
        rhox = 0.5 * nx / ne
        rhox_c, xip, xim = rho_x_crit_exact(alpha, Ee, Eae, Ex)
        # Verify exact algebraic identity: bracket*(1-rhox)*(alpha-rhox) == +P(rhox)
        bracket = (rhox * xip - 1.0) / (1.0 - rhox) - (rhox * xim / alpha - 1.0) / (alpha - rhox)
        P_val = (xim / alpha - xip) * rhox**2 + (alpha * xip - xim / alpha) * rhox + (1.0 - alpha)
        assert abs(bracket * (1.0 - rhox) * (alpha - rhox) - P_val) < 1e-12
        is_prot = bool(P_val > 0.0)
        assert is_prot == bool((rhox > rhox_c) if alpha > 1.0 else (rhox < rhox_c))
        regime_checks[key] = is_prot
        Re = BETA2_FD * Ee**2 + 2.0 * Q_NP * Ee + Q_NP**2
        Rae = BETA2_FD * Eae**2 - 2.0 * Q_NP * Eae + Q_NP**2
        Rxp = BETA2_FD * Ex**2 + 2.0 * Q_NP * Ex + Q_NP**2
        Rxm = BETA2_FD * Ex**2 - 2.0 * Q_NP * Ex + Q_NP**2
        Y0 = (ne * Re) / (ne * Re + nae * Rae)
        dn, dnb = ne - 0.5 * nx, nae - 0.5 * nx
        for frac_D in [0.1, 0.5, 2.0 / 3.0]:
            D = frac_D * min(dn, dnb)
            pn, pnb = 1.0 - D / dn, 1.0 - D / dnb
            le = pn * ne * Re + 0.5 * (1.0 - pn) * nx * Rxp
            lae = pnb * nae * Rae + 0.5 * (1.0 - pnb) * nx * Rxm
            dYq = le / (le + lae) - Y0
            assert (dYq > 0.0) == is_prot
        print(f"    {key:26s}: alpha={alpha:.3f}, rho_x={rhox:.4f} vs crit={rhox_c:.4f} -> {'PROTONIZING eq (dYeq>0)' if is_prot else 'NEUTRONIZING eq (dYeq<0)'}")
    assert regime_checks["DD2-NM [5,22]ms"] is True
    assert regime_checks["SFHo-NM HMNS [1.5,7.5]ms"] is True
    assert regime_checks["SFHo-NM BH [12,22]ms"] is False
    assert regime_checks["SFHo-NM BH [18,28]ms"] is False
    print("[PASS] SFHo crosses sign-flip threshold upon BH collapse (HMNS protonizing -> BH neutronizing)")

    # 4C. Published-Data Audit 1: COMPLETE 17-row (LR & SR) Absolute vs Fractional Mass Audit of 2510.15028 Table I
    print("\n  Published-Data Audit 1: Complete 17-Row (ALL LR & SR) Absolute vs Fractional Mass (2510.15028 Table I):")
    bases = {}
    for name, eos, res, M, f25, f15, v, tc in QIU25B_TABLE1:
        if name.endswith("-NM"):
            bases[(eos, res)] = (M, M * f25 / 100.0, M * (100.0 - f25) / 100.0, M * f15 / 100.0)

    audit1_deltas = {}
    for name, eos, res, M, f25, f15, v, tc in QIU25B_TABLE1:
        M0, M25_0, Mhi_0, M15_0 = bases[(eos, res)]
        M25 = M * f25 / 100.0
        Mhi = M * (100.0 - f25) / 100.0
        M15 = M * f15 / 100.0
        tc_s = f"{tc:6.3f}" if tc is not None else "   ---"
        if name.endswith("-NM"):
            print(f"    {name:11s} ({res}): M_tot={M:.5f} (   --- ), M<0.25={M25:.5f} (   --- ), M>=0.25={Mhi:.5f} (   --- ), M<0.15={M15:.5f} (   --- ), t_coll={tc_s}")
        else:
            dMtot = (M / M0 - 1.0) * 100.0
            dM25 = (M25 / M25_0 - 1.0) * 100.0
            dMhi = (Mhi / Mhi_0 - 1.0) * 100.0
            dM15 = (M15 / M15_0 - 1.0) * 100.0
            audit1_deltas[f"{name}-{res}"] = (dMtot, dM25, dMhi, dM15)
            print(f"    {name:11s} ({res}): M_tot={M:.5f} ({dMtot:+6.1f}%), M<0.25={M25:.5f} ({dM25:+6.1f}%), M>=0.25={Mhi:.5f} ({dMhi:+6.1f}%), M<0.15={M15:.5f} ({dM15:+6.1f}%), t_coll={tc_s}")

    # Assert key LR and SR audit numbers & universal high-Ye depletion across all 13 mixing runs
    assert len(QIU25B_TABLE1) == 17 and len(audit1_deltas) == 13
    assert all(vals[2] < -20.0 for vals in audit1_deltas.values())  # ALL 13 mixing runs deplete M(>=0.25) by >20%
    assert abs(audit1_deltas["DD2-FFI-LR"][1] - (-37.3)) < 0.2      # -37.3% at LR!
    assert abs(audit1_deltas["DD2-FFI-SR"][1] - (-0.8)) < 0.2       # -0.8% at SR!
    assert abs(audit1_deltas["SFHo-11-LR"][1] - (+54.8)) < 0.2      # +54.8% at LR!
    assert abs(audit1_deltas["SFHo-11-SR"][1] - (+4.8)) < 0.2       # +4.8% at SR!
    assert abs(audit1_deltas["SFHo-FFI-LR"][1] - (-23.5)) < 0.2     # -23.5% at LR!
    assert abs(audit1_deltas["SFHo-FFI-SR"][1] - (+64.6)) < 0.2     # +64.6% at SR!
    assert abs(audit1_deltas["DD2-11-LR"][1] - (+143.6)) < 0.2
    assert abs(audit1_deltas["DD2-11-SR"][1] - (+154.1)) < 0.2
    assert abs(audit1_deltas["DD2-13-LR"][1] - (+7.4)) < 0.2
    assert abs(audit1_deltas["DD2-13-SR"][1] - (+20.8)) < 0.2
    assert abs(audit1_deltas["DD2-13-slow-LR"][1] - (+95.7)) < 0.2
    # Check DD2-13-slow LR vs DD2-13 LR absolute M(<0.25) ratio (+82.26% -> +82.3%)
    M25_13_lr = QIU25B_TABLE1_MAP["DD2-13-LR"][0] * QIU25B_TABLE1_MAP["DD2-13-LR"][1] / 100.0
    M25_sl_lr = QIU25B_TABLE1_MAP["DD2-13-slow-LR"][0] * QIU25B_TABLE1_MAP["DD2-13-slow-LR"][1] / 100.0
    assert abs((M25_sl_lr / M25_13_lr - 1.0) * 100.0 - 82.3) < 0.1
    print("[PASS] Audit 1 (all 17 LR+SR rows): ALL 13 mixing runs deplete M(>=0.25) by 20.9-71.2%;")
    print("       DD2-FFI shows NO M(<0.25) increase at either resolution (-37.3% LR, -0.8% SR);")
    print("       SFHo absolute dM(<0.25) swings widely between LR & SR (SFHo-11 +54.8% vs +4.8%, SFHo-FFI -23.5% vs +64.6%) tracking t_coll.")

    # 4D. Published-Data Audit 2: Polar-Wind Quenching & Symmetric Blinder-Oaxaca Decomposition
    print("\n  Published-Data Audit 2: Polar-Wind Quenching & Blinder-Oaxaca Decomposition (2503.11758 Fig. 7 + 2510.15028 Fig. 9):")
    w_nm = MASS_LAT_DD2["NM"]
    ye_nm = YE_THETA_DD2["NM"]
    g_nm = np.sum(w_nm * ye_nm)
    for mod in ["NM", "11", "13"]:
        w = MASS_LAT_DD2[mod]
        ye = YE_THETA_DD2[mod]
        f_eq = np.sum(w[THETA_DEG < 30.0])
        f_pol = np.sum(w[THETA_DEG >= 50.0])
        g_ye = np.sum(w * ye)
        print(f"    DD2-{mod:2s}: f(lat<30)={f_eq*100:5.1f}%, f(lat>=50)={f_pol*100:5.1f}%, int<Ye>(th)dM/M = {g_ye:.4f}")
        if mod != "NM":
            dYe_tot = g_ye - g_nm
            dYe_comp_sym = 0.5 * np.sum((w_nm + w) * (ye - ye_nm))
            dYe_mass_sym = 0.5 * np.sum((w - w_nm) * (ye_nm + ye))
            assert abs((dYe_comp_sym + dYe_mass_sym) - dYe_tot) < 1e-14
            print(f"      Symmetric decomposition vs DD2-NM (d<Ye>={dYe_tot:+.4f}): "
                  f"comp={dYe_comp_sym:+.4f} ({dYe_comp_sym/dYe_tot*100:4.1f}%), mass-redistr={dYe_mass_sym:+.4f} ({dYe_mass_sym/dYe_tot*100:4.1f}%)")
    f_pol_nm = np.sum(MASS_LAT_DD2["NM"][THETA_DEG >= 50.0])
    f_pol_11 = np.sum(MASS_LAT_DD2["11"][THETA_DEG >= 50.0])
    assert f_pol_nm / f_pol_11 > 2.8
    dYe_11_mass_share = (0.5 * np.sum((MASS_LAT_DD2["11"] - w_nm) * (ye_nm + YE_THETA_DD2["11"]))) / (np.sum(MASS_LAT_DD2["11"] * YE_THETA_DD2["11"]) - g_nm)
    assert 0.50 <= dYe_11_mass_share <= 0.52
    print(f"[PASS] DD2-11 polar-wind mass fraction drops {f_pol_nm/f_pol_11:.2f}x ({f_pol_nm*100:.1f}% -> {f_pol_11*100:.1f}%), accounting for {dYe_11_mass_share*100:.1f}% of global d<Ye>")

    # 4E. Mechanism-Resolved Model Estimates at Chosen Parameters (Fixed Mass Distribution)
    def eval_mech(ne, nae, nx, Ee, Eae, Ex, mode, eta_cross=1.0, p_mnr=(0.20, 0.90)):
        rate_e = lambda E: BETA2_FD * E**2 + 2.0 * Q_NP * E + Q_NP**2
        rate_ae = lambda E: BETA2_FD * E**2 - 2.0 * Q_NP * E + Q_NP**2
        le0, lae0 = ne * rate_e(Ee), nae * rate_ae(Eae)
        Lam0, Yeq0 = le0 + lae0, le0 / (le0 + lae0)
        dn, dnb = ne - 0.5 * nx, nae - 0.5 * nx
        N, Ne = ne + nae + 2.0 * nx, ne - nae
        if mode == "MB_1w":
            D = ne - (-N / 6.0 + Ne / 2.0 + np.sqrt(4 * N**2 + 12 * Ne**2) / 6.0)
            le, lae = (ne - D) * rate_e(Ee), (nae - D) * rate_ae(Eae)
        elif mode == "MX_1w":
            D = (dn + dnb) / 3.0
            le, lae = max(ne - D, 0.0) * rate_e(Ee), max(nae - D, 0.0) * rate_ae(Eae)
        elif mode == "FFC_3f_2w":
            D = eta_cross * (2.0 / 3.0) * min(dn, dnb)
            pn, pnb = 1.0 - D / dn, 1.0 - D / dnb
            le = pn * ne * rate_e(Ee) + 0.5 * (1.0 - pn) * nx * rate_e(Ex)
            lae = pnb * nae * rate_ae(Eae) + 0.5 * (1.0 - pnb) * nx * rate_ae(Ex)
        elif mode == "FFC_2f_muonic":
            D = eta_cross * 0.5 * min(dn, dnb)
            pn, pnb = 1.0 - D / dn, 1.0 - D / dnb
            le = pn * ne * rate_e(Ee) + 0.5 * (1.0 - pn) * nx * rate_e(Ex)
            lae = pnb * nae * rate_ae(Eae) + 0.5 * (1.0 - pnb) * nx * rate_ae(Ex)
        elif mode == "MNR_2w":
            pn, pnb = p_mnr
            le = pn * ne * rate_e(Ee) + 0.5 * (1.0 - pn) * nx * rate_e(Ex)
            lae = pnb * nae * rate_ae(Eae) + 0.5 * (1.0 - pnb) * nx * rate_ae(Ex)
        elif mode == "CFI_upper":
            # Theorem 3 mu-tau-symmetric ceiling at chosen Gamma_tau/Gamma_e = 0.05 -> 2*0.05/(1+0.10) = 0.0909
            D = (2.0 * 0.05 / 1.10) * min(dn, dnb)
            pn, pnb = 1.0 - D / dn, 1.0 - D / dnb
            le = pn * ne * rate_e(Ee) + 0.5 * (1.0 - pn) * nx * rate_e(Ex)
            lae = pnb * nae * rate_ae(Eae) + 0.5 * (1.0 - pnb) * nx * rate_ae(Ex)
        return (le + lae) / Lam0, le / (le + lae) - Yeq0

    def pushforward_dd2(kap, dYq, Ye_eq0=0.476, Ye_0=0.055):
        def m(y):
            ycl = np.clip(y, Ye_0 + 1e-4, Ye_eq0 - 1e-4)
            x = -np.log((Ye_eq0 - ycl) / (Ye_eq0 - Ye_0))
            dY = dYq * (1.0 - np.exp(-kap * x)) - (Ye_eq0 - Ye_0) * (np.exp(-kap * x) - np.exp(-x))
            dY = np.where(y >= Ye_eq0, dYq, np.where(y <= Ye_0, 0.0, dY))
            return np.clip(y + dY, 0.02, 0.60)
        yLn, yRn = m(HIST_DD2_NM_YEL), m(HIST_DD2_NM_YER)
        yCn = m(0.5 * (HIST_DD2_NM_YEL + HIST_DD2_NM_YER))
        fb = lambda cut: np.sum(np.clip((cut - np.minimum(yLn, yRn)) / np.maximum(np.abs(yRn - yLn), 1e-9), 0.0, 1.0) * HIST_DD2_NM_FRAC) * 100.0
        return np.sum(yCn * HIST_DD2_NM_FRAC), fb(0.25), fb(0.15)

    (Le0, Lae0, Lx0), (Ee0, Eae0, Ex0) = QIU25B_SPECTRA["DD2-NM [5,22]ms"]
    ne0, nae0, nx0 = Le0 / Ee0, Lae0 / Eae0, Lx0 / Ex0
    Ye_eq0, Ye_0 = 0.476, 0.055
    x_dd2 = -np.log(np.clip((Ye_eq0 - YE_THETA_DD2["NM"]) / (Ye_eq0 - Ye_0), 1e-4, 1.0))

    mechs = [
        ("CFI model (G_tau/G_e=0.05)",   "CFI_upper",     1.00, (0.20, 0.90)),
        ("FFC 3f shallow (eta=0.10)",    "FFC_3f_2w",     0.10, (0.20, 0.90)),
        ("FFC 2f muonic (e-tau, full)",  "FFC_2f_muonic", 1.00, (0.20, 0.90)),
        ("FFC 3f npe (full, 2-way)",     "FFC_3f_2w",     1.00, (0.20, 0.90)),
        ("MB 1-way (Qiu+25 local bias)", "MB_1w",         1.00, (0.20, 0.90)),
        ("MX 1-way (Qiu+25 local bias)", "MX_1w",         1.00, (0.20, 0.90)),
        ("MNR std (P=0.20, Pbar=0.90)",  "MNR_2w",        1.00, (0.20, 0.90)),
        ("MNR deep (P=0.05, Pbar=0.95)", "MNR_2w",        1.00, (0.05, 0.95)),
    ]

    mYe_base, f25_base, f15_base = pushforward_dd2(1.0, 0.0)
    assert abs(f25_base - QIU25B_TABLE1_MAP["DD2-NM-SR"][1]) < 0.8
    assert abs(f15_base - QIU25B_TABLE1_MAP["DD2-NM-SR"][2]) < 0.8

    print("\n  Published Fig. 9 Angular Shifts dYe(theta) = Ye(mix) - Ye(NM) (2510.15028):")
    for eos, tbl in [("DD2", YE_THETA_DD2), ("SFHo", YE_THETA_SFHO)]:
        for mod in ["11", "13", "FFI"]:
            d = tbl[mod] - tbl["NM"]
            imin = int(np.argmin(d))
            print(f"    {eos}-{mod:3s}: eq(0deg)={d[0]:+.4f}, peak={d[imin]:+.4f} at {THETA_DEG[imin]:4.1f}deg, pole(77deg)={d[21]:+.4f}")

    print("\n  Model Estimates at Chosen Parameters — HMNS DD2-NM (fixed mass distribution):")
    print(f"    {'DD2-NM (baseline hist)':30s}: kap=1.000, dYeq=+0.0000 | dYe(18deg)=+0.0000, dYe(77deg)=+0.0000 | <Ye>={mYe_base:.4f}, <0.25={f25_base:5.2f}%, <0.15={f15_base:5.2f}%")
    hmns_res = {}
    for label, mode, ec, pm in mechs:
        kap, dYq = eval_mech(ne0, nae0, nx0, Ee0, Eae0, Ex0, mode, ec, pm)
        mYe, f25, f15 = pushforward_dd2(kap, dYq)
        dYp = dYq * (1.0 - np.exp(-kap * x_dd2)) - (Ye_eq0 - Ye_0) * (np.exp(-kap * x_dd2) - np.exp(-x_dd2))
        hmns_res[mode + str(ec) + str(pm)] = (kap, dYq, dYp[5], dYp[21], mYe, f25, f15)
        print(f"    {label:30s}: kap={kap:.3f}, dYeq={dYq:+.4f} | dYe(18deg)={dYp[5]:+.4f}, dYe(77deg)={dYp[21]:+.4f} | <Ye>={mYe:.4f}, <0.25={f25:5.2f}%, <0.15={f15:5.2f}%")

    assert hmns_res["FFC_3f_2w1.0(0.2, 0.9)"][3] > 0.01
    assert hmns_res["FFC_2f_muonic1.0(0.2, 0.9)"][3] > 0.01
    assert hmns_res["MNR_2w1.0(0.2, 0.9)"][3] < -0.03

    print("\n  Model Estimates at Chosen Parameters — BH-Disk Regime (r_x=0.02, alpha=1.4, <E>=(11,14,22) MeV, Delta_0=0.35):")
    bh_res = {}
    for label, mode, ec, pm in mechs:
        kap, dYq = eval_mech(1.0, 1.4, 0.048, 11.0, 14.0, 22.0, mode, ec, pm)
        xs = np.log(1.0 / kap) / (1.0 - kap)
        gs = (1.0 - kap) * kap**(kap / (1.0 - kap))
        dY_peak = dYq * (1.0 - np.exp(-kap * xs)) - 0.35 * gs
        bh_res[mode + str(ec) + str(pm)] = (kap, dYq, xs, dY_peak)
        print(f"    {label:30s}: kap={kap:.3f}, dYeq={dYq:+.4f} | x*={xs:.2f}, dYe(x*)={dY_peak:+.4f}, dYe(pole)={dYq:+.4f}")

    mu_red_hmns = 1.0 - abs(hmns_res["FFC_2f_muonic1.0(0.2, 0.9)"][2] / hmns_res["FFC_3f_2w1.0(0.2, 0.9)"][2])
    mu_red_bh = 1.0 - abs(bh_res["FFC_2f_muonic1.0(0.2, 0.9)"][3] / bh_res["FFC_3f_2w1.0(0.2, 0.9)"][3])
    assert 0.25 <= mu_red_hmns <= 0.35 and 0.30 <= mu_red_bh <= 0.36
    print(f"[PASS] At chosen parameters, muonic 2-flavor (e-tau) FFC reduces peak |dYe| by {mu_red_hmns*100:.1f}% (HMNS) and {mu_red_bh*100:.1f}% (BH-disk) vs 3-flavor npe FFC")

    # 4F. Cooling-velocity feedback ratios in Just+2022 Table I
    v0 = JUST22_TABLE1[0][2]
    betas = [row[2] / v0 for row in JUST22_TABLE1[1:]]
    assert all(0.80 <= b <= 0.95 for b in betas)
    print(f"[PASS] Just+2022 Table I cooling-velocity feedback: beta_v = v_FC/v_NM in [{min(betas):.3f}, {max(betas):.3f}] (tau_exp boost {1/max(betas):.2f}-{1/min(betas):.2f}x)")


if __name__ == "__main__":
    t0 = time.perf_counter()
    verify_part1()
    verify_part2()
    verify_part3()
    verify_part4()
    dt = time.perf_counter() - t0
    print("\n" + "=" * 78)
    print(f"ALL VERIFICATION CHECKS PASSED SUCCESSFULLY in {dt:.2f} s.")
    print("=" * 78)
