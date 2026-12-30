#!/usr/bin/env python3
"""
Standalone verification script for PC-002915 (PC-2915):
Feedback of collective neutrino flavor conversion on merger ejecta electron fraction.

Dependencies: Python 3 standard library, numpy, scipy ONLY. No network, no external files.
Reproduces and asserts every theorem, algebraic identity, QKE/PDE benchmark, published-data
audit, and mechanism-resolved envelope bound presented in SOLUTION.md.
"""

import time
import numpy as np
from scipy.integrate import solve_ivp

# ==============================================================================
# EMBEDDED PUBLISHED DATA (anchored strictly to opened arXiv sources)
# ==============================================================================

# 1. Qiu et al. (2025b, arXiv:2510.15028), Table I (SR & LR ejecta diagnostics, r ~ 295 km)
#    Columns: (M_tot [1e-2 Msun], frac_Ye_lt_025 [%], frac_Ye_lt_015 [%], v_inf [c])
QIU25B_TABLE1 = {
    "DD2-NM-SR":      (0.2096, 22.40, 10.44, 0.1657),
    "DD2-11-SR":      (0.1676, 71.19, 39.50, 0.1608),
    "DD2-13-SR":      (0.1312, 43.22, 23.40, 0.1631),
    "DD2-FFI-SR":     (0.1077, 43.23, 30.71, 0.1888),
    "SFHo-NM-SR":     (0.5889, 46.72, 17.52, 0.2102),
    "SFHo-11-SR":     (0.4244, 67.95, 32.14, 0.2239),
    "SFHo-13-SR":     (0.5252, 74.89, 38.70, 0.2517),
    "SFHo-FFI-SR":    (0.6885, 65.76, 25.93, 0.1829),
    "DD2-NM-LR":      (0.1730, 20.88, 10.22, 0.1530),
    "DD2-11-LR":      (0.1480, 59.45, 28.29, 0.1704),
    "DD2-13-LR":      (0.0894, 43.38, 22.99, 0.1673),
    "DD2-13-slow-LR": (0.1351, 52.32, 31.36, 0.1714),
}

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

# 3. Qiu et al. (2025a, arXiv:2503.11758), Fig. 5 (4hist.pdf rightmost panel)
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
#    Note: L_nux = L_{nu_mu} + L_{nu_tau} (two heavy neutrino flavors, no antineutrinos)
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
Q_NP = 1.2933       # MeV (m_n - m_p)
# Exact number-weighted <E^2>/<E>^2 for zero-degeneracy Fermi-Dirac dn/dE ~ E^2/(e^{E/T}+1):
# F_4(0)*F_2(0)/F_3(0)^2 = 1.30291095...
from scipy.special import zeta as _zeta
from math import gamma as _gamma
def _fd_int(n):
    return (1.0 - 2.0**(-n)) * _gamma(n + 1) * _zeta(n + 1)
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

    # Exact polynomial identities for F(Delta) = 4(ne - D)(nae - D) - (nx + D)(nax + D)
    def F_poly(D):
        return 4.0 * (ne - D) * (nae - D) - (nx + D) * (nax + D)

    err_MB = np.max(np.abs(F_poly(Delta_MB)))
    err_3f = np.max(np.abs(F_poly(Delta_3f) - 4.0 * (np.minimum(d_nu, d_nb) / 3.0 + 0.5 * nx) * np.abs(d_nb - d_nu)))
    err_MX = np.max(np.abs(F_poly(Delta_MX) + (d_nb - d_nu)**2))
    assert err_MB < 1e-11 and err_3f < 1e-11 and err_MX < 1e-11

    # Exact MX positivity violation criterion: |Ne| > N/3 <=> alpha > (2+rx)/(1-rx) or < (1-rx)/(2+rx)
    neg_MX = (ne - Delta_MX < 0.0) | (nae - Delta_MX < 0.0)
    crit_MX = np.abs(Ne) > Ntot / 3.0
    assert np.array_equal(neg_MX, crit_MX)

    # Exact MB Birkhoff violation criterion: d_max > d_min * (2 + d_min/(2*nx))
    d_min = np.minimum(d_nu, d_nb)
    d_max = np.maximum(d_nu, d_nb)
    birk_MB = Delta_MB > Delta_Birk
    crit_birk_MB = d_max > d_min * (2.0 + d_min / (2.0 * np.maximum(nx, 1e-30)))
    assert np.array_equal(birk_MB, crit_birk_MB)

    print(f"[PASS] Theorem 1 verified on {Ntest} states:")
    print(f"       Delta_2f < Delta_3f < Delta_MB < Delta_MX strictly for all n_e != nbar_e")
    print(f"       max|F(Delta_MB)|={err_MB:.2e}, max|F(Delta_3f)-exact|={err_3f:.2e}, max|F(Delta_MX)+(d_nb-d_nu)^2|={err_MX:.2e}")
    print(f"       MX positivity failure iff |N_e|>N/3 ({np.mean(neg_MX)*100:.1f}% of states); MB Birkhoff exit ({np.mean(birk_MB)*100:.1f}%)")

    # 1B. Direct check on published DD2-NM peak asymmetry instant t = 4.20 ms (2510.15028 Figs. 2-3)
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
            "3f-mix1 (exact eq)": (2.0 / 3.0) * min(dn, dnb),
            "MB (Qiu+25)": ne_v - (-N / 6.0 + Ne / 2.0 + np.sqrt(4 * N**2 + 12 * Ne**2) / 6.0),
            "MX (Qiu+25)": (dn + dnb) / 3.0,
        }
        print(f"\n  Theorem 2 Closure Bias on {key} (alpha={nae_v/ne_v:.3f}, r_x={nx_v/(ne_v+nae_v):.3f}, Ye_eq0={Yeq0:.4f}):")
        for nm, D in deltas.items():
            ne_eq, nae_eq = ne_v - D, nae_v - D
            p_nu, p_nb = 1.0 - D / dn, 1.0 - D / dnb
            # 1-way Y_ab (zero energy back-transfer: <E> invariant)
            lam_e_1w = ne_eq * rate_e(Ee)
            lam_ae_1w = nae_eq * rate_ae(Eae)
            # 2-way grey P_ab (energy density mixed, same n_eq)
            Ee_2w = (p_nu * ne_v * Ee + 0.5 * (1.0 - p_nu) * nx_v * Ex) / ne_eq
            Eae_2w = (p_nb * nae_v * Eae + 0.5 * (1.0 - p_nb) * nx_v * Ex) / nae_eq
            lam_e_2wg = ne_eq * rate_e(Ee_2w)
            lam_ae_2wg = nae_eq * rate_ae(Eae_2w)
            # 2-way spectral P_ab (second moment mixed linearly)
            lam_e_2ws = p_nu * ne_v * rate_e(Ee) + 0.5 * (1.0 - p_nu) * nx_v * rate_e(Ex)
            lam_ae_2ws = p_nb * nae_v * rate_ae(Eae) + 0.5 * (1.0 - p_nb) * nx_v * rate_ae(Ex)
            # Check closed-form Theorem 2 identity for spectral ratio & Jensen inequality (when p_nu in [0,1])
            ratio_spec_formula = 1.0 + (D * nx_v) / (2.0 * dn * ne_eq) * (rate_e(Ex) / rate_e(Ee) - 1.0)
            assert abs(lam_e_2ws / lam_e_1w - ratio_spec_formula) < 1e-12
            if p_nu >= 0.0:
                assert lam_e_2ws >= lam_e_2wg - 1e-12  # strict Jensen inequality!
            print(f"    {nm:18s}: p_nu={p_nu:+.3f}, <Ee>2w={Ee_2w:5.2f} | "
                  f"kap_1w={(lam_e_1w+lam_ae_1w)/Lam0:.3f}, kap_2wg={(lam_e_2wg+lam_ae_2wg)/Lam0:.3f}, kap_2ws={(lam_e_2ws+lam_ae_2ws)/Lam0:.3f} | "
                  f"lam_e(2ws/1w)={lam_e_2ws/lam_e_1w:5.2f}x | "
                  f"Yeq: 1w={lam_e_1w/(lam_e_1w+lam_ae_1w):.4f}, 2wg={lam_e_2wg/(lam_e_2wg+lam_ae_2wg):.4f}, 2ws={lam_e_2ws/(lam_e_2ws+lam_ae_2ws):.4f}")

    # 1D. Theorem 2B: Exact f_ELN persistence under 1-way Y_ab
    #     For nbar_e > n_e, f_ae > f_e: f_ELN^1w = f_ae + ((n_e - D)/(nbar_e - n_e))*(f_ae - f_e) >= 1
    #     iff (n_e - D)/(nbar_e - n_e) >= (1 - f_ae)/(f_ae - f_e)
    fe_t, fae_t = 0.25, 0.55
    ne_t, nae_t, nx_t = 1.0, 1.10, 0.10  # alpha = 1.10 near crossing!
    N_t = ne_t + nae_t + 2 * nx_t
    Ne_t = ne_t - nae_t
    D_MB_t = ne_t - (-N_t / 6.0 + Ne_t / 2.0 + np.sqrt(4 * N_t**2 + 12 * Ne_t**2) / 6.0)
    f_eln_old = (fe_t * ne_t - fae_t * nae_t) / (ne_t - nae_t)
    f_eln_new = (fe_t * (ne_t - D_MB_t) - fae_t * (nae_t - D_MB_t)) / (ne_t - nae_t)
    lhs_pers = (ne_t - D_MB_t) / (nae_t - ne_t)
    rhs_pers = (1.0 - fae_t) / (fae_t - fe_t)
    assert f_eln_old > 1.0 and f_eln_new > 1.0 and (lhs_pers >= rhs_pers)
    print(f"\n[PASS] Theorem 2B (f_ELN persistence): alpha=1.10, f_e={fe_t}, f_ae={fae_t} -> f_ELN: {f_eln_old:.2f} -> {f_eln_new:.2f} (>=1 persists after full MB!)")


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
    """Integrate N_f-flavor isotropic QKE with exact 8th-order ODE quadrature accumulators."""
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

    # Stage 1: [0, t_avg_start] tracking QKE state + cumulative ELN collision integral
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

    # Stage 2: [t_avg_start, t_end] with exact 8th-order ODE quadrature of <f>, <fb>, <f^2>, <coh>, ELN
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
    # Exact finite-time boundary term: [Tr(R^2(T2)) - Tr(R^2(T1))] / (2*(T2 - T1))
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

    # 2B. Test 1: Chaotic 2-flavor benchmark of Liu, Johns & Nagakura (2611.11351 SM Sec. S3, kappa_e=0.055025)
    q2, p2 = 0.8341403488, 0.4690688184
    qb2, pb2 = 0.9503153116, 0.8028357092
    G2 = np.array([0.055025, 0.007619307568])
    Gb2 = np.array([0.013453126276, 0.0039162267436])
    fcl2 = np.array([(q2 + p2) / 2.0, (q2 - p2) / 2.0])
    fclb2 = np.array([(qb2 + pb2) / 2.0, (qb2 - pb2) / 2.0])
    f_c, fb_c, var_c, coh_c, int_c, deln_c, bdy_c = run_iso_qke(G2, Gb2, fcl2, fclb2, t_end=15000.0, t_avg_start=5000.0)
    df_lo2, df_hi2, q_lo2, q_hi2, ceil2 = purity_ellipsoid_bounds(G2, fcl2)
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
    print(f"       Purity exact-window err={abs(lhs2+bdy_c-rhs2)/abs(rhs2):.2e}, asymp err={abs(lhs2-rhs2)/abs(rhs2):.2e}; Zero-steady-Yedot diff={abs(int_c-deln_c):.2e}")

    # 2C. Test 2: Full 3-flavor npe-mu CFI (2610.36486 opacity hierarchy G_e:G_mu:G_tau = 22.5:7.5:1)
    G3 = np.array([0.045, 0.015, 0.0020])
    Gb3 = np.array([0.014, 0.008, 0.0018])
    fcl3 = np.array([0.55, 0.48, 0.20])
    fclb3 = np.array([0.75, 0.58, 0.22])
    f_full, fb_full, var3, coh3, int3, deln3, bdy3 = run_iso_qke(G3, Gb3, fcl3, fclb3, t_end=15000.0, t_avg_start=6000.0, include_dc=True)
    f_nodc, _, _, _, _, _, _ = run_iso_qke(G3, Gb3, fcl3, fclb3, t_end=4000.0, t_avg_start=2500.0, include_dc=False)
    df_lo3, df_hi3, q_lo3, q_hi3, ceil3 = purity_ellipsoid_bounds(G3, fcl3)
    df3 = f_full - fcl3
    df3_nodc = f_nodc - fcl3
    lhs3 = np.sum(G3 * df3**2) + np.sum(G3 * var3) + coh3
    rhs3 = -np.sum(G3 * fcl3 * df3)
    for k in range(3):
        assert df_lo3[k] - 1e-6 <= df3[k] <= df_hi3[k] + 1e-6
    assert coh3 + np.sum(G3 * var3) <= ceil3 + 1e-9
    assert abs(lhs3 + bdy3 - rhs3) / abs(rhs3) < 1e-7
    assert abs(lhs3 - rhs3) / abs(rhs3) < 5e-3
    assert abs(int3 - deln3) < 1e-8
    overest = abs(df3_nodc[0] / df3[0])
    assert overest > 10.0
    print(f"[PASS] Test 2 (3-flavor npe-mu QKE-fullC vs QKE-noDC, 2610.36486 hierarchy):")
    print(f"       QKE-fullC <df> = [{df3[0]:+.6f}, {df3[1]:+.6f}, {df3[2]:+.6f}] (tau hits {df3[2]/df_hi3[2]*100:.1f}% of ceiling {df_hi3[2]:+.6f})")
    print(f"       QKE-noDC  <df_e> = {df3_nodc[0]:+.6f} -> overestimates |df_e| by {overest:.2f}x!")
    print(f"       Purity exact-window err={abs(lhs3+bdy3-rhs3)/abs(rhs3):.2e}, asymp err={abs(lhs3-rhs3)/abs(rhs3):.2e}; Zero-steady-Yedot diff={abs(int3-deln3):.2e}")

    # 2D. Test 3: 3-flavor QKE WITH H_vac != 0 (vacuum + self-interaction + collisions)
    f_v, _, var_v, coh_v, int_v, deln_v, bdy_v = run_iso_qke(G3, Gb3, fcl3, fclb3, t_end=15000.0, t_avg_start=6000.0, include_dc=True, include_vac=True)
    df_v = f_v - fcl3
    lhs_v = np.sum(G3 * df_v**2) + np.sum(G3 * var_v) + coh_v
    rhs_v = -np.sum(G3 * fcl3 * df_v)
    for k in range(3):
        assert df_lo3[k] - 1e-6 <= df_v[k] <= df_hi3[k] + 1e-6
    assert abs(lhs_v + bdy_v - rhs_v) / abs(rhs_v) < 1e-7
    assert abs(lhs_v - rhs_v) / abs(rhs_v) < 5e-3
    assert abs(int_v - deln_v) > 1e-3  # H_vac breaks ELN conservation!
    print(f"[PASS] Test 3 (3-flavor QKE with H_vac != 0): Purity bounds STILL hold (exact err={abs(lhs_v+bdy_v-rhs_v)/abs(rhs_v):.2e}, asymp={abs(lhs_v-rhs_v)/abs(rhs_v):.2e}), while H_vac breaks ELN (int={int_v:.5f} != Delta={deln_v:.5f})")

    # 2E. Test 4: 3-flavor sign-reversal in demuonized outer disk (f_mu^cl > f_e^cl > f_tau^cl, 2610.36486 Sec. IV.B)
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
    print(f"       Exact bound df_e in [{df_lo_d[0]:+.6f}, {df_hi_d[0]:+.6f}]; realized df_e = {df_dm[0]:+.6f} ({df_dm[0]/df_lo_d[0]*100:.1f}% of negative bound!; exact purity err={abs(lhs_d+bdy_d-rhs_d)/abs(rhs_d):.2e})")


# ==============================================================================
# PART 3: THEOREM 5 — TWO-LAYER REACTION-DIFFUSION FINITE-TAU_A SHUNT THEOREM
# ==============================================================================

def solve_two_layer_rd(Gamma_a, kappa_s, tau_a, tau_adv2=3.0e4, gamma_mix=2.0 / 3.0, n_heavy=2.0, c_b=0.5):
    """Exact closed-form solution of semi-infinite 2-species diffusion-absorption-BGK PDE + Layer 2 BGK."""
    D_e = 1.0 / (3.0 * (Gamma_a + kappa_s))
    D_x = 1.0 / (3.0 * kappa_s)
    if np.isinf(tau_a):
        lam = np.sqrt(Gamma_a / D_e)
        u0 = c_b / (c_b + D_e * lam)
        Fe = c_b * (1.0 - u0)
        return Fe, 0.0, Fe, 1.0 - u0

    k = gamma_mix / tau_a
    M = np.array([
        [(Gamma_a + k) / D_e,         -(k / n_heavy) / D_e],
        [-k / D_x,                     (k / n_heavy) / D_x],
    ])
    tr = M[0, 0] + M[1, 1]
    det = M[0, 0] * M[1, 1] - M[0, 1] * M[1, 0]
    disc = np.sqrt(tr**2 - 4.0 * det)
    mu1, mu2 = 0.5 * (tr + disc), 0.5 * (tr - disc)
    lam1, lam2 = np.sqrt(mu1), np.sqrt(mu2)
    e1 = np.array([M[1, 1] - mu1, k / D_x])
    e2 = np.array([M[1, 1] - mu2, k / D_x])
    E = np.column_stack([e1, e2])
    A_bc = np.diag([D_e, D_x]) @ E @ np.diag([lam1, lam2]) + c_b * E
    a = np.linalg.solve(A_bc, c_b * np.array([1.0, n_heavy]))
    uv0 = E @ a
    ne0, nx0 = 1.0 - uv0[0], n_heavy - uv0[1]
    Fe, Fx = c_b * ne0, c_b * nx0
    Ftot = Fe + Fx
    decay2 = np.exp(-tau_adv2 / tau_a)
    Fe_out2 = decay2 * Fe + (1.0 - decay2) * (Ftot / (1.0 + n_heavy))
    return Fe, Fx, Fe_out2, ne0


def verify_part3():
    print("\n" + "=" * 78)
    print("PART 3: TWO-LAYER REACTION-DIFFUSION FINITE-TAU_A SHUNT THEOREM")
    print("=" * 78)

    # 3A. Verify exact diffusion-limit shunt amplification law: F_tot(0)/F_NM -> sqrt(1 + n_heavy*(1 + kappa_a/kappa_s))
    for n_heavy, label in [(2.0, "3-flavor (npe)"), (1.0, "2-flavor e-tau (muonic)")]:
        gmix = n_heavy / (1.0 + n_heavy)
        for ratio_as in [0.5, 1.0, 3.0]:
            # Deep diffusion limit: c_b >> D*lam (take large opacity scale, fixed ratio_as)
            ks = 1.0
            Ga = ratio_as * ks
            Fe_nm, _, _, _ = solve_two_layer_rd(Ga, ks, np.inf, n_heavy=n_heavy, gamma_mix=gmix, c_b=1e4)
            Fe0, Fx0, _, _ = solve_two_layer_rd(Ga, ks, 1e-8, n_heavy=n_heavy, gamma_mix=gmix, c_b=1e4)
            exact_amp = np.sqrt(1.0 + n_heavy * (1.0 + ratio_as))
            num_amp = (Fe0 + Fx0) / Fe_nm
            assert abs(num_amp - exact_amp) / exact_amp < 1e-4
        print(f"[PASS] Exact diffusion-limit amplification ({label}): F_tot(0)/F_NM = sqrt({1+n_heavy:.0f} + {n_heavy:.0f}*kappa_a/kappa_s) verified to <1e-4")

    # Compare 3-flavor minimum ratio sqrt(3)=1.732 against published DD2-13 / DD2-11 luminosities (2510.15028 Fig. 2)
    (Le11, Lae11, Lx11), _ = QIU25B_SPECTRA["DD2-11 [5,22]ms"]
    (Le13, Lae13, Lx13), _ = QIU25B_SPECTRA["DD2-13 [5,22]ms"]
    print(f"       Published DD2-13 / DD2-11 luminosity ratios: L_nue={Le13/Le11:.3f}, L_anue={Lae13/Lae11:.3f}, L_nux={Lx13/Lx11:.3f} (vs diffusion floor sqrt(3)={np.sqrt(3):.3f})")

    # 3B. Verify non-monotonic F_e2(tau_a) and simultaneous inner-disk n_e(0) increase on 2510.15028 Fig. 12 parameters
    tau_abs = 150.0   # ns (2510.15028 Fig. 12 around rho ~ 10^{13} g/cm^3)
    Ga = 1.0 / tau_abs
    ks = 1.0 / 150.0
    tau_adv2 = 3.0e4  # 30 us (~10 km / c)
    Fe_nm, _, _, ne0_nm = solve_two_layer_rd(Ga, ks, np.inf, tau_adv2)
    Fe_13, Fx_13, Fe2_13, ne0_13 = solve_two_layer_rd(Ga, ks, 0.5, tau_adv2)
    Fe_sl, Fx_sl, Fe2_sl, ne0_sl = solve_two_layer_rd(Ga, ks, 50.0, tau_adv2)

    tg = np.logspace(-2, 6, 4000)
    vals = np.array([solve_two_layer_rd(Ga, ks, ta, tau_adv2)[2] / Fe_nm for ta in tg])
    i_min = np.argmin(vals)
    tau_star, Fe2_min = tg[i_min], vals[i_min]

    assert Fe2_sl < Fe2_13               # slowing 0.5->50 ns LOWERS outer-disk nu_e flux (more neutron-rich!)
    assert ne0_sl > ne0_13               # simultaneously RAISES inner-disk n_e(0) (higher inner-disk Ye, Fig. 11!)
    assert Fe2_min < Fe2_sl / Fe_nm < Fe2_13 / Fe_nm < 1.0
    assert tau_abs < tau_star < tau_adv2 # unique strict minimum inside (tau_abs, tau_adv2)

    print(f"[PASS] Non-monotonicity & DD2-13-slow paradox (tau_abs=150 ns, tau_adv2=30 us):")
    print(f"       DD2-13 (0.5 ns):  F_tot/F_NM={(Fe_13+Fx_13)/Fe_nm:.4f}, F_e2/F_NM={Fe2_13/Fe_nm:.4f}, n_e(0)/n_th={ne0_13:.4f}")
    print(f"       DD2-13-slow(50ns):F_tot/F_NM={(Fe_sl+Fx_sl)/Fe_nm:.4f}, F_e2/F_NM={Fe2_sl/Fe_nm:.4f}, n_e(0)/n_th={ne0_sl:.4f}")
    print(f"       Optimal minimum:  F_e2/F_NM={Fe2_min:.4f} (vs DD2-11={1/3:.4f}) at tau_a* = {tau_star:.1f} ns")


# ==============================================================================
# PART 4: THEOREM 6 — KINETIC-LAG LAW, SIGN-FLIP THRESHOLD, MASS DECOMPOSITION,
#         AND DATA-ANCHORED MECHANISM-RESOLVED ENVELOPE BOUNDS
# ==============================================================================

def rho_x_crit_exact(alpha, Ee, Eae, Ex):
    """Exact amplitude-independent critical heavy-lepton fraction rho_x^crit = (n_x/2)/n_e for dYe^eq = 0."""
    Re = BETA2_FD * Ee**2 + 2.0 * Q_NP * Ee + Q_NP**2
    Rae = BETA2_FD * Eae**2 - 2.0 * Q_NP * Eae + Q_NP**2
    Rxp = BETA2_FD * Ex**2 + 2.0 * Q_NP * Ex + Q_NP**2
    Rxm = BETA2_FD * Ex**2 - 2.0 * Q_NP * Ex + Q_NP**2
    xip, xim = Rxp / Re, Rxm / Rae
    A = xim / alpha - xip
    B = alpha * xip - xim / alpha
    C = 1.0 - alpha
    disc = B**2 - 4.0 * A * C
    roots = [(-B + np.sqrt(disc)) / (2.0 * A), (-B - np.sqrt(disc)) / (2.0 * A)]
    valid = [r for r in roots if 0.0 < r < min(1.0, alpha)]
    assert len(valid) == 1, f"Expected unique root in (0, min(1, alpha)), got {valid}"
    return valid[0], xip, xim


def verify_part4():
    print("\n" + "=" * 78)
    print("PART 4: SIGN-FLIP THRESHOLD, MASS DECOMPOSITION & MECHANISM-RESOLVED BOUNDS")
    print("=" * 78)

    # 4A. Theorem 6A: Exact unimodal kinetic-lag maximum g_kappa(x*) = (1-kappa)*kappa^(kappa/(1-kappa))
    for kap in [0.25, 1.0 / 3.0, 0.5, 0.75]:
        x_star = np.log(1.0 / kap) / (1.0 - kap)
        g_star = (1.0 - kap) * kap**(kap / (1.0 - kap))
        # Verify derivative g'(x*) = -kap*e^{-kap*x*} + e^{-x*} == 0 and g(x*) == g_star
        gp = -kap * np.exp(-kap * x_star) + np.exp(-x_star)
        gv = np.exp(-kap * x_star) - np.exp(-x_star)
        assert abs(gp) < 1e-14 and abs(gv - g_star) < 1e-14
    print(f"[PASS] Theorem 6A: Exact kinetic-lag peak x*(1/3)={(1.5*np.log(3)):.4f}, g(x*)={2/(3*np.sqrt(3)):.4f}")

    # 4B. Theorem 6B: Exact amplitude-independent sign-flip threshold rho_x^crit on DD2-NM & SFHo-NM!
    print("\n  Theorem 6B: Exact Sign-Flip Threshold rho_x^crit on Published 2510.15028 Spectra:")
    regime_checks = {}
    for key in ["DD2-NM [1,5]ms", "DD2-NM [5,22]ms", "SFHo-NM HMNS [1.5,7.5]ms", "SFHo-NM BH [12,22]ms", "SFHo-NM BH [18,28]ms"]:
        (Le, Lae, Lx), (Ee, Eae, Ex) = QIU25B_SPECTRA[key]
        ne, nae, nx = Le / Ee, Lae / Eae, Lx / Ex
        alpha = nae / ne
        rhox = 0.5 * nx / ne
        rhox_c, xip, xim = rho_x_crit_exact(alpha, Ee, Eae, Ex)
        is_prot = bool((rhox > rhox_c) if alpha > 1.0 else (rhox < rhox_c))
        regime_checks[key] = is_prot
        # Verify sign independence across 3 different amplitudes Delta!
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
    print("[PASS] SFHo crosses exact sign-flip threshold upon BH collapse (HMNS protonizing -> BH neutronizing)!")

    # 4C. Exact Blinder-Oaxaca / Shapley Decomposition & Absolute-Mass Audit of 2503.11758 + 2510.15028
    print("\n  Published-Data Audit 1: Exact Absolute vs Fractional Mass in 2510.15028 Table I (SR):")
    for eos in ["DD2", "SFHo"]:
        M0, f25_0, f15_0, _ = QIU25B_TABLE1[f"{eos}-NM-SR"]
        M25_0, Mhi_0 = M0 * f25_0 / 100.0, M0 * (100.0 - f25_0) / 100.0
        for mod in ["NM", "11", "13", "FFI"]:
            M, f25, f15, _ = QIU25B_TABLE1[f"{eos}-{mod}-SR"]
            M25, M15, Mhi = M * f25 / 100.0, M * f15 / 100.0, M * (100.0 - f25) / 100.0
            print(f"    {eos}-{mod:3s}: M_tot={M:.4f}, M(<0.25)={M25:.5f} ({(M25/M25_0-1)*100:+6.1f}%), "
                  f"M(>=0.25)={Mhi:.5f} ({(Mhi/Mhi_0-1)*100:+6.1f}%), M(<0.15)={M15:.5f}")
    # Assert key audit findings:
    assert abs((0.1077 * 0.4323) / (0.2096 * 0.2240) - 1.0) < 0.01  # DD2-FFI absolute M(<0.25) change is -0.8%!
    assert abs((0.4244 * 0.6795) / (0.5889 * 0.4672) - 1.048) < 0.005  # SFHo-11 absolute M(<0.25) change is +4.8%!

    print("\n  Published-Data Audit 2: Exact Polar-Wind Quenching & Blinder-Oaxaca Decomposition (2503.11758 Fig. 5 + 2510.15028 Fig. 9):")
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
            print(f"      Exact symmetric decomposition vs DD2-NM (d<Ye>={dYe_tot:+.4f}): "
                  f"comp={dYe_comp_sym:+.4f} ({dYe_comp_sym/dYe_tot*100:4.1f}%), mass-redistr={dYe_mass_sym:+.4f} ({dYe_mass_sym/dYe_tot*100:4.1f}%)")
    # Assert polar mass collapse in DD2-11 (>2.8x fractional, >3.5x absolute) and ~51% mass-redistribution share
    f_pol_nm = np.sum(MASS_LAT_DD2["NM"][THETA_DEG >= 50.0])
    f_pol_11 = np.sum(MASS_LAT_DD2["11"][THETA_DEG >= 50.0])
    assert f_pol_nm / f_pol_11 > 2.8
    dYe_11_mass_share = (0.5 * np.sum((MASS_LAT_DD2["11"] - w_nm) * (ye_nm + YE_THETA_DD2["11"]))) / (np.sum(MASS_LAT_DD2["11"] * YE_THETA_DD2["11"]) - g_nm)
    assert 0.50 <= dYe_11_mass_share <= 0.52
    print(f"[PASS] DD2-11 polar-wind mass fraction drops {f_pol_nm/f_pol_11:.2f}x ({f_pol_nm*100:.1f}% -> {f_pol_11*100:.1f}%), accounting for {dYe_11_mass_share*100:.1f}% of global d<Ye>!")

    # 4D. Data-Anchored Mechanism-Resolved Envelope Bounds on DD2-NM & BH-Disk Regimes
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
            # Exact Theorem 3 ceiling at Gamma_tau/Gamma_e = 0.05 -> 2*0.05/(1+0.10) = 0.0909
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
        ("CFI ceiling (G_tau/G_e=0.05)", "CFI_upper",     1.00, (0.20, 0.90)),
        ("FFC 3f shallow (eta=0.10)",    "FFC_3f_2w",     0.10, (0.20, 0.90)),
        ("FFC 2f muonic (e-tau, full)",  "FFC_2f_muonic", 1.00, (0.20, 0.90)),
        ("FFC 3f npe (full, 2-way)",     "FFC_3f_2w",     1.00, (0.20, 0.90)),
        ("MB 1-way (Qiu+25 local bias)", "MB_1w",         1.00, (0.20, 0.90)),
        ("MX 1-way (Qiu+25 local bias)", "MX_1w",         1.00, (0.20, 0.90)),
        ("MNR std (P=0.20, Pbar=0.90)",  "MNR_2w",        1.00, (0.20, 0.90)),
        ("MNR deep (P=0.05, Pbar=0.95)", "MNR_2w",        1.00, (0.05, 0.95)),
    ]

    # Check embedded DD2-NM histogram against 2510.15028 Table I (22.40%, 10.44%)
    mYe_base, f25_base, f15_base = pushforward_dd2(1.0, 0.0)
    assert abs(f25_base - QIU25B_TABLE1["DD2-NM-SR"][1]) < 0.8
    assert abs(f15_base - QIU25B_TABLE1["DD2-NM-SR"][2]) < 0.8

    # Report published angular dYe(theta) from 2510.15028 Fig. 9 for both DD2 and SFHo
    print("\n  Published Fig. 9 Angular Shifts dYe(theta) = Ye(mix) - Ye(NM) (2510.15028):")
    for eos, tbl in [("DD2", YE_THETA_DD2), ("SFHo", YE_THETA_SFHO)]:
        for mod in ["11", "13", "FFI"]:
            d = tbl[mod] - tbl["NM"]
            imin = int(np.argmin(d))
            print(f"    {eos}-{mod:3s}: eq(0deg)={d[0]:+.4f}, peak={d[imin]:+.4f} at {THETA_DEG[imin]:4.1f}deg, pole(77deg)={d[21]:+.4f}")

    print("\n  Mechanism-Resolved Envelope Bounds on HMNS DD2-NM (fixed mass distribution):")
    print(f"    {'DD2-NM (baseline hist)':30s}: kap=1.000, dYeq=+0.0000 | dYe(18deg)=+0.0000, dYe(77deg)=+0.0000 | <Ye>={mYe_base:.4f}, <0.25={f25_base:5.2f}%, <0.15={f15_base:5.2f}%")
    hmns_res = {}
    for label, mode, ec, pm in mechs:
        kap, dYq = eval_mech(ne0, nae0, nx0, Ee0, Eae0, Ex0, mode, ec, pm)
        mYe, f25, f15 = pushforward_dd2(kap, dYq)
        dYp = dYq * (1.0 - np.exp(-kap * x_dd2)) - (Ye_eq0 - Ye_0) * (np.exp(-kap * x_dd2) - np.exp(-x_dd2))
        hmns_res[mode + str(ec) + str(pm)] = (kap, dYq, dYp[5], dYp[21], mYe, f25, f15)
        print(f"    {label:30s}: kap={kap:.3f}, dYeq={dYq:+.4f} | dYe(18deg)={dYp[5]:+.4f}, dYe(77deg)={dYp[21]:+.4f} | <Ye>={mYe:.4f}, <0.25={f25:5.2f}%, <0.15={f15:5.2f}%")

    # Assert polar sign discriminator (HMNS): bidirectional FFC > 0 at poles, MNR < 0 at poles!
    assert hmns_res["FFC_3f_2w1.0(0.2, 0.9)"][3] > 0.01
    assert hmns_res["FFC_2f_muonic1.0(0.2, 0.9)"][3] > 0.01
    assert hmns_res["MNR_2w1.0(0.2, 0.9)"][3] < -0.03

    print("\n  Mechanism-Resolved Envelope Bounds on BH-Disk Regime (SFHo late BH / 2604.06404: r_x=0.02, alpha=1.4, <E>=(11,14,22) MeV):")
    bh_res = {}
    for label, mode, ec, pm in mechs:
        kap, dYq = eval_mech(1.0, 1.4, 0.048, 11.0, 14.0, 22.0, mode, ec, pm)
        xs = np.log(1.0 / kap) / (1.0 - kap)
        gs = (1.0 - kap) * kap**(kap / (1.0 - kap))
        dY_peak = dYq * (1.0 - np.exp(-kap * xs)) - 0.35 * gs
        bh_res[mode + str(ec) + str(pm)] = (kap, dYq, xs, dY_peak)
        print(f"    {label:30s}: kap={kap:.3f}, dYeq={dYq:+.4f} | x*={xs:.2f}, dYe(x*)={dY_peak:+.4f}, dYe(pole)={dYq:+.4f}")

    # Assert muonic 2-flavor reduction relative to 3-flavor npe FFC (~27-33%)
    mu_red_hmns = 1.0 - abs(hmns_res["FFC_2f_muonic1.0(0.2, 0.9)"][2] / hmns_res["FFC_3f_2w1.0(0.2, 0.9)"][2])
    mu_red_bh = 1.0 - abs(bh_res["FFC_2f_muonic1.0(0.2, 0.9)"][3] / bh_res["FFC_3f_2w1.0(0.2, 0.9)"][3])
    assert 0.25 <= mu_red_hmns <= 0.35 and 0.30 <= mu_red_bh <= 0.36
    print(f"[PASS] Muonic 2-flavor (e-tau) FFC reduces peak |dYe| by {mu_red_hmns*100:.1f}% (HMNS) and {mu_red_bh*100:.1f}% (BH-disk) vs 3-flavor npe FFC!")

    # 4E. Verify cooling-velocity feedback ratios in Just+2022 Table I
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
