#!/usr/bin/env python3
"""
Self-contained verification script for Physics Commons PC-8505 (PC-008505):
"Height of the predicted low-energy net-proton kurtosis peak in Au+Au collisions"

Uses ONLY Python 3 stdlib + numpy + scipy (no network, no external file reads).
All embedded published data cite their specific opened arXiv source, figure/table,
and equation. All models are partitioned explicitly into:
  - Tier A: complete published or directly evaluated (R21, R32, R42) energy curves
            (zero assumed susceptibilities).
  - Tier B: published R42 (and/or R32) paired with an explicitly labeled
            parametric assumption and sensitivity bracket for unpublished R21.

Verifies:
  1.  Exact Theorem 1 (Inhomogeneous Binomial-SAM-3.0 Cumulant-Transfer Theorem)
      against full SAM-3.0 (arXiv:2607.01783), SAM-1.0, and uniform binomial limits.
  2.  Full baryon-antibaryon MaxEnt + Bell + SAM-3.0 (arXiv:2608.10238)
      vs pure-baryon Theorem 1 at sqrt(s_NN) = 4.9 and 7.7 GeV.
  3.  Discrete finite-B0 (B0 = 100, 350, 1400) canonical Fourier inversion
      (zero saddle-point approximation) vs Theorem 1.
  4.  Direct SAM-1.0 cross-check on vector-extracted arXiv:2308.15508 fRG-LEFT Set I
      curves (Fig. 10 chi-GCE.pdf vs Fig. 2 chi-CE.pdf, all 3 freeze-out curves) and
      Fig. 4/12 vs Fig. 11 SAM-1.0 inequality audit.
  5.  Thermal PDG HRG + light-nuclei free-proton fraction q_p(sqrt(s_NN))
      anchored to STAR 3 GeV (arXiv:2311.11020) and NA49 (arXiv:2007.02463).
  6.  7.7 GeV Cooper-Frye + SAM-3.0 benchmark vs 3+1D hydro (arXiv:2607.26912)
      and quantification of the SAM-2.0 spurious bias at 4.9 and 7.7 GeV.
  7.  Direct evaluation of the 4D Constant-Entropy Lattice EoS (arXiv:2610.20806 +
      2410.16206 + 2606.28282 + 2601.08823) validation (pure-muB & HIC CPs, Fig. 9
      Andronic & Vovchenko FO) and DSE nBT3 sinh-spline (arXiv:2504.05099 Fig. 8)
      validation vs arXiv:2603.09336 Fig. 4 & 2504.05099 Fig. 16.
  8.  Stage-by-stage waterfall at 4.9 GeV, energy-dependent SMASH rescattering
      audit (arXiv:2608.28299 GCE & CE, 3.0-7.7 GeV), and microscopic rapidity
      diffusion calibration (sigma_diff = 0.22).
  9.  Full Multi-EoS & Multi-CEP energy curves, peak heights, and topological
      prominences across all Tier A and Tier B models under FO (D=1), energy-
      dependent SMASH D_GCE(s) (with 10,000-draw MC uncertainties), and rapidity
      diffusion, plus inhomogeneous mu_B(eta_s) hypersurface robustness test.
  10. Audited sensitivity budget (total C4/C2 and critical excess) using verified
      Tier A ranges plus clearly labeled Tier B CEP scan.
  11. Experimental acceptance optimization (Delta y, pT_min, light-nuclei proxy)
      and exact 2-body cancellation zero p_* = (1 - 1/sqrt(5))/2.
"""

import math
import time
from math import comb
import numpy as np
from scipy.special import ive, kve
from scipy.optimize import brentq, root
from scipy.interpolate import CubicSpline

t_start = time.time()
M_N = 0.938272   # Nucleon mass [GeV]
HBARC = 197.3269804  # MeV fm

# ==============================================================================
# EMBEDDED PUBLISHED DATA (verbatim from opened arXiv LaTeX/PDF/PNG sources)
# ==============================================================================
# 1. arXiv:2308.15508 (Fu et al., PRD 111, L031502 (2025)):
#    Vector-extracted GCE (Fig. 10, chi-GCE.pdf) and CE (Fig. 2, chi-CE.pdf) curves
#    for Set I (CEP: T=98 MeV, mu_B=643 MeV) along Andronic, STAR Fit I, Fit II.
S_FRG = np.array([3.0, 3.5, 3.9, 4.5, 4.77, 4.84, 4.9, 5.1, 5.2, 5.5, 6.0, 7.2, 7.7, 11.5])

FRG_GCE_ANDR = {
    'R21': np.array([1.351, 1.462, 1.561, 1.674, 1.699, 1.707, 1.702, 1.695, 1.687, 1.634, 1.521, 1.254, 1.180, 0.988]),
    'R32': np.array([1.857, 2.221, 2.557, 2.995, 3.081, 3.091, 3.089, 3.050, 3.010, 2.844, 2.424, 1.506, 1.302, 0.817]),
    'R42': np.array([5.359, 8.402, 11.792, 16.664, 17.535, 17.605, 17.505, 16.806, 16.187, 13.759, 8.762, 1.949, 1.084, 0.257]),
}
FRG_GCE_FIT1 = {
    'R21': np.array([1.351, 1.478, 1.597, 1.758, 1.801, 1.813, 1.809, 1.803, 1.792, 1.722, 1.558, 1.211, 1.122, 0.927]),
    'R32': np.array([1.858, 2.265, 2.680, 3.279, 3.411, 3.422, 3.419, 3.356, 3.291, 3.030, 2.371, 1.234, 1.023, 0.644]),
    'R42': np.array([5.373, 8.833, 13.130, 20.107, 21.424, 21.420, 21.232, 19.934, 18.833, 14.708, 7.094, -0.227, -0.631, -0.188]),
}
FRG_GCE_FIT2 = {
    'R21': np.array([1.209, 1.261, 1.305, 1.361, 1.377, 1.380, 1.383, 1.393, 1.398, 1.400, 1.381, 1.259, 1.206, 0.994]),
    'R32': np.array([1.473, 1.622, 1.756, 1.954, 2.030, 2.049, 2.062, 2.098, 2.110, 2.125, 2.064, 1.663, 1.477, 0.834]),
    'R42': np.array([2.982, 3.901, 4.800, 6.280, 6.917, 7.072, 7.180, 7.492, 7.609, 7.735, 7.175, 3.832, 2.670, 0.320]),
}
FRG_CE_PDF = {
    'Andronic':    np.array([0.410, 1.200, 2.214, 4.010, 4.554, 4.661, 4.698, 4.712, 4.630, 4.106, 2.757, 0.495, 0.216, 0.221]),
    'STAR Fit I':  np.array([0.412, 1.278, 2.528, 4.870, 5.554, 5.632, 5.645, 5.482, 5.250, 4.149, 1.793, -0.670, -0.767, -0.198]),
    'STAR Fit II': np.array([0.087, 0.374, 0.684, 1.294, 1.616, 1.700, 1.772, 1.984, 2.082, 2.320, 2.433, 1.569, 1.157, 0.281]),
}

#    Vector-extracted CE curves for Set II (CEP: 108, 604 MeV) and Set III
#    (CEP: 94, 704 MeV) from arXiv:2308.15508 Fig. 12 (R32-sqrtS-CEP-CE.pdf,
#    R42-sqrtS-CEP-CE.pdf), Andronic FO. (Note: R21 is NOT published for Sets II/III.)
S_SET23 = np.array([3.9, 4.77, 4.9, 5.0, 5.2, 5.5, 6.0, 7.2, 7.7])
FRG_SET23_CE = {
    'Set II': {
        'R32': np.array([2.0794, 3.4798, 3.5654, 3.5932, 3.5320, 3.2285, 2.6139, 1.4738, 1.2398]),
        'R42': np.array([10.3664, 26.1881, 25.6448, 24.4355, 21.7670, 18.3898, 10.4678, 0.3626, -0.3124]),
    },
    'Set III': {
        'R32': np.array([0.9926, 1.2448, 1.2707, 1.2863, 1.3041, 1.3059, 1.2853, 1.0829, 1.0112]),
        'R42': np.array([1.3698, 2.4085, 2.5038, 2.5445, 2.5689, 2.4991, 2.2426, 1.2951, 1.0378]),
    },
}

# 2. arXiv:2608.28299 (Lin et al., 2026) sub-pixel cap-center digitized C4/C2
#    from GCE_C4_C2_as_energy_w_cut.png (Fig. 2) and CE_C4_C2_as_energy_w_cut.png (Fig. 6):
#    Format: s: (init, err_init, final, err_final)
SMASH_DATA = {
    'GCE': {
        3.0: (2.328, 0.110, 2.186, 0.107),
        3.9: (6.013, 0.129, 4.969, 0.120),
        4.9: (8.830, 0.182, 6.258, 0.171),
        7.2: (2.408, 0.138, 1.825, 0.141),
        7.7: (1.762, 0.090, 1.768, 0.138),
    },
    'CE': {
        3.0: (0.405, 0.080, 0.364, 0.080),
        3.9: (0.878, 0.109, 1.186, 0.110),
        4.9: (3.183, 0.109, 2.450, 0.112),
        7.2: (1.127, 0.080, 1.044, 0.100),
        7.7: (1.038, 0.070, 1.039, 0.100),
    },
}
S_SMASH = np.array([3.0, 3.9, 4.9, 7.2, 7.7])
D_GCE_ARR = np.array([(SMASH_DATA['GCE'][s][2] - 1.0) / (SMASH_DATA['GCE'][s][0] - 1.0) for s in S_SMASH])

# 3. arXiv:2504.05099 (Lu, Gao, Pawlowski, 2025) Fig. 8 (nBT3.pdf) vector-extracted
#    baryon number density n_B(T, mu_B)/T^3 for u = mu_B/T = 0.5..4.0 on T = 115..155 MeV
#    and Fig. 16 (R42-Frz.pdf, Andronic FO), plus arXiv:2603.09336 (Lu et al., 2026)
#    Fig. 3 (R42Freezeout_main.pdf, Lower and Upper FO).
DSE_T_GRID = np.arange(115.0, 157.5, 2.5)
DSE_U_GRID = np.array([0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 3.5, 4.0])
DSE_NBT3 = np.array([
    [0.00238, 0.00578, 0.01067, 0.01841, 0.03248, 0.05695, 0.10063, 0.18040],
    [0.00340, 0.00775, 0.01428, 0.02473, 0.04320, 0.07541, 0.13273, 0.23537],
    [0.00435, 0.01019, 0.01841, 0.03248, 0.05631, 0.09777, 0.17106, 0.30336],
    [0.00578, 0.01305, 0.02402, 0.04195, 0.07255, 0.12546, 0.21819, 0.38909],
    [0.00727, 0.01698, 0.03057, 0.05339, 0.09170, 0.15754, 0.27387, 0.49629],
    [0.00918, 0.02119, 0.03865, 0.06697, 0.11438, 0.19581, 0.34000, 0.61608],
    [0.01162, 0.02616, 0.04755, 0.08247, 0.14017, 0.23872, 0.41726, 0.71579],
    [0.01406, 0.03200, 0.05859, 0.10036, 0.16978, 0.28871, 0.50043, 0.78483],
    [0.01698, 0.03879, 0.07037, 0.12030, 0.20283, 0.34458, 0.57510, 0.83003],
    [0.02038, 0.04606, 0.08348, 0.14269, 0.23975, 0.40287, 0.63391, 0.86405],
    [0.02425, 0.05482, 0.09850, 0.16746, 0.28008, 0.45730, 0.67668, 0.89322],
    [0.02860, 0.06406, 0.11500, 0.19461, 0.32099, 0.50392, 0.70878, 0.91900],
    [0.03349, 0.07472, 0.13347, 0.22332, 0.36025, 0.54080, 0.73594, 0.94420],
    [0.03841, 0.08592, 0.15262, 0.25203, 0.39474, 0.57008, 0.75929, 0.96855],
    [0.04463, 0.09850, 0.17294, 0.28005, 0.42425, 0.59481, 0.78167, 0.99190],
    [0.05066, 0.11113, 0.19241, 0.30456, 0.44850, 0.61619, 0.80260, 1.01409],
    [0.05679, 0.12376, 0.21111, 0.32689, 0.47037, 0.63659, 0.82330, 1.03659],
])
DSE_R42_LOWER_S = np.array([4.8, 5.0, 5.2, 5.5, 5.58, 6.0, 6.5, 7.2, 7.7])
DSE_R42_LOWER_V = np.array([1.8585, 1.8798, 1.8981, 1.9169, 1.9202, 1.8396, 1.5668, 1.1588, 0.9351])
DSE_R42_UPPER_S = np.array([4.79, 5.2, 5.5, 6.0, 6.5, 7.2, 7.7])
DSE_R42_UPPER_V = np.array([4.2596, 3.6383, 2.7704, 1.5382, 0.8268, 0.3959, 0.2892])
DSE_R42_ANDR_S  = np.array([5.283, 5.5, 6.0, 7.2, 7.7])
DSE_R42_ANDR_V  = np.array([5.447, 4.961, 2.087, -0.577, -0.629])

# 4. arXiv:2311.11020 (STAR 3 GeV protons & light nuclei, 0-10%, table_for_dndy.tex)
STAR3_YBINS = np.array([-0.05, -0.15, -0.25, -0.35, -0.45, -0.55, -0.65, -0.75, -0.85, -0.95])
STAR3_P     = np.array([84.2269, 79.7020, 74.6585, 71.6650, 68.1892, 63.3888, 57.7172, 50.1650, 41.8546, 31.7067])
STAR3_D     = np.array([16.2055, 16.1856, 15.2651, 14.7571, 14.1393, 13.2526, 12.2633, 10.8655,  9.6343,  7.6776])
STAR3_T     = np.array([ 2.0913,  1.9739,  1.7539,  1.8515,  1.8933,  1.8016,  1.6791,  1.5980,  1.7754,  1.9749])
STAR3_HE3   = np.array([ 1.4361,  1.3468,  1.3205,  1.2696,  1.2405,  1.2434,  1.2290,  1.2451,  1.5867,  1.6674])
STAR3_HE4   = np.array([ 0.2187,  0.1943,  0.1842,  0.1778,  0.1767,  0.1693,  0.1680,  0.1993,  0.3182,  0.3631])

# 5. E895/E917/SPS longitudinal flow eta_max/y_beam (nucl-ex/0111006 Table 1)
#    and blast-wave transverse flow u0 (arXiv:2608.28299 Table 1).
S_EM = np.array([2.70, 3.32, 3.87, 4.29, 4.87, 17.3])
V_EM = np.array([0.628, 0.759, 0.755, 0.738, 0.717, 0.683])
S_U0 = np.array([3.0, 3.9, 4.9, 7.2, 7.7])
V_U0 = np.array([0.30, 0.35, 0.40, 0.43, 0.46])

# 6. arXiv:2610.20806 Fig. 9 (chi_ratios_freezeout.pdf) vector-extracted Andronic
#    benchmark at peak s = 5.78 GeV and 6.00 GeV (used only to validate the direct
#    4D-EoS solver in Check 7).
EOS2610_FIG9_578 = {'chi2B': 0.276, 'R31': 4.704, 'R42': 19.959}

# ==============================================================================
# FREEZE-OUT CURVES & CORE SAM-3.0 / COOPER-FRYE FORMULAS
# ==============================================================================
def andronic_fo(s):
    """Andronic et al. (Nature 561, 321 (2018), arXiv:1710.09425) freeze-out [GeV]."""
    muB = 1.3075 / (1.0 + 0.288 * s)
    T   = 0.1584 / (1.0 + math.exp(2.60 - math.log(s) / 0.45))
    return T, muB

def vovchenko_fo(s):
    """Vovchenko et al. (arXiv:1512.08025 Eqs. (3)-(4)) freeze-out [GeV]."""
    muB = 1.477 / (1.0 + 0.343 * s)
    T   = 0.157 - 0.087 * muB**2 - 0.092 * muB**4
    return T, muB

def dse_fo(s, bound="lower"):
    """Lu et al. (arXiv:2603.09336 Table 1) Lower/Upper freeze-out curves [GeV]."""
    if bound == "lower":
        a, b, k4 = 0.9139, 0.1977, 1.47e-3
    elif bound == "upper":
        a, b, k4 = 1.0270, 0.2143, 0.73e-3
    else:
        raise ValueError(bound)
    muB = a / (1.0 + b * s)
    T0 = 0.157
    T = T0 * (1.0 - 0.0153 * (muB / T0)**2 - k4 * (muB / T0)**4)
    return T, muB

def sam3_direct(w, p, kB1, kB2, kB3, kB4):
    """Full SAM-3.0 mapping (arXiv:2607.01783 Sec. II.D) from cell-level binomial joint cumulants."""
    c1 = p
    c2 = p * (1.0 - p)
    c3 = c2 * (1.0 - 2.0 * p)
    c4 = c2 * (1.0 - 6.0 * c2)
    k10 = np.sum(w * c1) * kB1
    k20 = np.sum(w * c1**2) * kB2 + np.sum(w * c2) * kB1
    k30 = np.sum(w * c1**3) * kB3 + 3.0 * np.sum(w * c1 * c2) * kB2 + np.sum(w * c3) * kB1
    k40 = (np.sum(w * c1**4) * kB4 + 6.0 * np.sum(w * c1**2 * c2) * kB3
           + np.sum(w * (4.0 * c1 * c3 + 3.0 * c2**2)) * kB2 + np.sum(w * c4) * kB1)
    k11 = np.sum(w * c1) * kB2
    k12 = np.sum(w * c1) * kB3
    k13 = np.sum(w * c1) * kB4
    k21 = np.sum(w * c1**2) * kB3 + np.sum(w * c2) * kB2
    k31 = np.sum(w * c1**3) * kB4 + 3.0 * np.sum(w * c1 * c2) * kB3 + np.sum(w * c3) * kB2
    k22 = np.sum(w * c1**2) * kB4 + np.sum(w * c2) * kB3
    K1 = k10
    K2 = k20 - k11**2 / kB2
    K3 = k30 - 3.0*k11*k21/kB2 + 3.0*k11**2*k12/kB2**2 - k11**3*kB3/kB2**3
    K4 = (k40
          + (1.0 / kB2**4) * (
              k11**2 * (-6.0*kB3*(kB2*k21 - 2.0*k11*k12) + kB4*k11**2)
              - kB2 * (4.0*kB2*k11*(kB2*k31 - 3.0*k12*k21)
                       + 6.0*k11**2*(2.0*k12**2 - kB2*k22)
                       + 3.0*kB2**2*k21**2 + 4.0*k11**3*k13))
          - 3.0 * kB3**2 * k11**4 / kB2**5)
    return K1, K2, K3, K4

def theorem1_cumulants(pbar, mu2, mu3, mu4, R21, R32, R42):
    """Exact Theorem 1: Inhomogeneous Binomial-SAM-3.0 Cumulant-Transfer Formula."""
    qbar = 1.0 - pbar
    R31 = R32 * R21
    R41 = R42 * R21
    rh2 = R21 - 1.0
    rh3 = R31 - 3.0 * R21 + 2.0
    rh4 = R41 - 6.0 * R31 + 11.0 * R21 - 6.0

    c1 = pbar
    c2 = pbar * qbar
    c3 = c2 * (1.0 - 2.0 * pbar)
    c4 = c2 * (1.0 - 6.0 * c2)

    K1 = c1
    K2 = c2 + mu2 * rh2
    K3 = c3 + 3.0 * (1.0 - 2.0 * pbar) * mu2 * rh2 + mu3 * rh3
    t_base = c4
    t_2b   = (7.0 - 36.0 * c2) * mu2 * rh2
    t_3b   = 6.0 * (1.0 - 2.0 * pbar) * mu3 * rh3
    t_4b   = mu4 * rh4
    t_brk  = -3.0 * (mu2**2) * (2.0 * rh2 + rh3)**2 / R21
    K4 = t_base + t_2b + t_3b + t_4b + t_brk

    base = 1.0 - 6.0 * c2
    return {
        'K1': K1, 'K2': K2, 'K3': K3, 'K4': K4,
        'C21': K2 / K1, 'C32': K3 / K2, 'C42': K4 / K2,
        'base': base, 'delta': K4 / K2 - base,
        'd_2b': 6.0 * (1.0 - 5.0 * c2) * mu2 * rh2 / K2,
        'd_3b': t_3b / K2, 'd_4b': t_4b / K2, 'd_brk': t_brk / K2,
        'rh2': rh2, 'rh3': rh3, 'rh4': rh4,
        'T4': (mu4 * R21) / K2,
    }

def profile_moments(w, f_acc, q_p):
    p = q_p * f_acc
    fbar = float(np.sum(w * f_acc))
    pbar = float(np.sum(w * p))
    dp = p - pbar
    df = f_acc - fbar
    return (pbar, fbar,
            float(np.sum(w * dp**2)), float(np.sum(w * dp**3)), float(np.sum(w * dp**4)),
            float(np.sum(w * df**2)), float(np.sum(w * df**4)))

# Memoized azimuthally-integrated Cooper-Frye boosted blast-wave acceptance
_CF_CACHE = {}
ETA_GRID = np.linspace(-3.5, 3.5, 701)
D_ETA = ETA_GRID[1] - ETA_GRID[0]
_GR, _WGR = np.polynomial.legendre.leggauss(12)
_RPTS = 0.5 * (_GR + 1.0)
_RWTS = 0.5 * _WGR * 2.0 * _RPTS
_GP, _WGP = np.polynomial.legendre.leggauss(48)
_GY, _WGY = np.polynomial.legendre.leggauss(36)

def cooper_frye_pacc(T, u0, y_min, y_max, pT_min=0.4, pT_max=2.0):
    key = (round(T, 6), round(u0, 4), round(y_min, 4), round(y_max, 4), round(pT_min, 4), round(pT_max, 4))
    if key in _CF_CACHE:
        return _CF_CACHE[key]
    beta_s = min(0.92, 1.5 * u0)
    betas = beta_s * _RPTS
    gammas = 1.0 / np.sqrt(1.0 - betas**2)
    bgs = betas * gammas

    pT_all = 0.5 * (_GP + 1.0) * 4.5
    wp_all = 0.5 * _WGP * 4.5
    mT_all = np.sqrt(pT_all**2 + M_N**2)
    pT_cut = pT_min + 0.5 * (_GP + 1.0) * (pT_max - pT_min)
    wp_cut = 0.5 * _WGP * (pT_max - pT_min)
    mT_cut = np.sqrt(pT_cut**2 + M_N**2)

    dy_all = _GY * 5.0
    wy_all = _WGY * 5.0
    ch_all = np.cosh(dy_all)
    y_cut = y_min + 0.5 * (_GY + 1.0) * (y_max - y_min)
    wy_cut = 0.5 * _WGY * (y_max - y_min)

    denom = 0.0
    p_pT_num = 0.0
    num_y2 = 0.0
    for beta, gamma, bg, wr in zip(betas, gammas, bgs, _RWTS):
        arg_I = pT_all[:, None] * bg / T
        arg_E = mT_all[:, None] * gamma * ch_all[None, :] / T
        val = (pT_all * mT_all)[:, None] * ch_all[None, :] * ive(0, arg_I) * np.exp(arg_I - arg_E)
        denom += wr * float(np.sum(wp_all[:, None] * wy_all[None, :] * val))
        num_y2 += wr * float(np.sum(wp_all[:, None] * (wy_all * dy_all**2)[None, :] * val))

        arg_Ic = pT_cut[:, None] * bg / T
        arg_Ec = mT_cut[:, None] * gamma * ch_all[None, :] / T
        valc = (pT_cut * mT_cut)[:, None] * ch_all[None, :] * ive(0, arg_Ic) * np.exp(arg_Ic - arg_Ec)
        p_pT_num += wr * float(np.sum(wp_cut[:, None] * wy_all[None, :] * valc))

    p_pT = p_pT_num / denom
    sig_y_th = math.sqrt(num_y2 / denom)

    u_tab = np.linspace(0.0, 5.5, 551)
    ch_u = np.cosh(u_tab)
    K_u = np.zeros_like(u_tab)
    for beta, gamma, bg, wr in zip(betas, gammas, bgs, _RWTS):
        arg_Ic = pT_cut[:, None] * bg / T
        arg_Ec = mT_cut[:, None] * gamma * ch_u[None, :] / T
        valc = (pT_cut * mT_cut)[:, None] * ch_u[None, :] * ive(0, arg_Ic) * np.exp(arg_Ic - arg_Ec)
        K_u += wr * np.sum(wp_cut[:, None] * valc, axis=0)
    K_u /= denom

    dist = np.abs(y_cut[None, :] - ETA_GRID[:, None])
    p_acc = np.interp(dist, u_tab, K_u, right=0.0) @ wy_cut
    _CF_CACHE[key] = (p_acc, p_pT, sig_y_th)
    return _CF_CACHE[key]

def baryon_weight(eta_max, shape="boxcar"):
    if shape == "boxcar":
        w = (np.abs(ETA_GRID) <= eta_max).astype(float)
    elif shape == "gaussian":
        sig = eta_max / math.sqrt(3.0)
        w = np.exp(-0.5 * (ETA_GRID / sig)**2)
    elif shape == "double_gauss":
        y0, s0 = 0.55 * eta_max, 0.45 * eta_max
        w = np.exp(-0.5*((ETA_GRID - y0)/s0)**2) + np.exp(-0.5*((ETA_GRID + y0)/s0)**2)
    else:
        raise ValueError(shape)
    return w / np.sum(w)

# Precompute Gaussian rapidity-diffusion kernel (sigma_diff = 0.22)
_KX_DIFF = np.arange(-1.5, 1.5 + D_ETA/2.0, D_ETA)
_KERN_DIFF_022 = np.exp(-0.5 * (_KX_DIFF / 0.22)**2)
_KERN_DIFF_022 /= np.sum(_KERN_DIFF_022)

# ==============================================================================
# CHECK 1: EXACT THEOREM 1 vs FULL SAM-3.0, SAM-1.0, & BINOMIAL LIMIT
# ==============================================================================
print("=" * 84)
print("CHECK 1: EXACT THEOREM 1 vs FULL SAM-3.0, SAM-1.0, & BINOMIAL LIMIT")
print("=" * 84)
rng = np.random.default_rng(2026)
max_err_t1 = 0.0
for _ in range(5):
    w_r = rng.dirichlet(np.ones(60))
    p_r = rng.uniform(0.0, 0.9, 60)
    R21_r = rng.uniform(0.6, 3.0)
    R32_r = rng.uniform(-1.0, 4.0)
    R42_r = rng.uniform(-5.0, 25.0)
    pb = float(np.sum(w_r * p_r))
    dp = p_r - pb
    m2, m3, m4 = float(np.sum(w_r*dp**2)), float(np.sum(w_r*dp**3)), float(np.sum(w_r*dp**4))
    t1 = theorem1_cumulants(pb, m2, m3, m4, R21_r, R32_r, R42_r)
    s3 = sam3_direct(w_r, p_r, 1.0, R21_r, R32_r*R21_r, R42_r*R21_r)
    max_err_t1 = max(max_err_t1, max(abs(t1['K1']-s3[0]), abs(t1['K2']-s3[1]), abs(t1['K3']-s3[2]), abs(t1['K4']-s3[3])))

a_test = 0.23; b_test = 1.0 - a_test
t1_sam1 = theorem1_cumulants(a_test, a_test*b_test, a_test*b_test*(1-2*a_test), a_test*b_test*(1-3*a_test*b_test), 1.702, 3.089, 17.505)
err_sam1 = abs(t1_sam1['C42'] - ((1.0 - 3.0*a_test*b_test)*17.505 - 3.0*a_test*b_test*(3.089**2)))
t1_bin = theorem1_cumulants(a_test, 0.0, 0.0, 0.0, 1.702, 3.089, 17.505)
err_bin = abs(t1_bin['C42'] - (1.0 - 6.0*a_test*b_test))
fc2 = t1['K2'] - t1['K1']
fc3 = t1['K3'] - 3*t1['K2'] + 2*t1['K1']
fc4 = t1['K4'] - 6*t1['K3'] + 11*t1['K2'] - 6*t1['K1']
err_fc = max(
    abs(fc2 - (-pb**2 + m2*t1['rh2'])),
    abs(fc3 - (2*pb**3 - 6*pb*m2*t1['rh2'] + m3*t1['rh3'])),
    abs(fc4 - (-6*pb**4 + 36*pb**2*m2*t1['rh2'] - 12*pb*m3*t1['rh3'] + m4*t1['rh4'] - 3*m2**2*(2*t1['rh2']+t1['rh3'])**2/R21_r))
)
print(f"  Max |Theorem 1 - full SAM-3.0| over 5 random 60-cell profiles: {max_err_t1:.3e}")
print(f"  Exact SAM-1.0 limit residual:                                  {err_sam1:.3e}")
print(f"  Exact uniform binomial cancellation residual:                  {err_bin:.3e}")
print(f"  Exact factorial-cumulant collapse residual:                    {err_fc:.3e}")
assert max_err_t1 < 1e-12 and err_sam1 < 1e-13 and err_bin < 1e-14 and err_fc < 1e-12

# ==============================================================================
# CHECK 2: FULL BARYON-ANTIBARYON MAXENT + SAM-3.0 (arXiv:2608.10238)
# ==============================================================================
print("\n" + "=" * 84)
print("CHECK 2: FULL BARYON-ANTIBARYON MAXENT + SAM-3.0 vs THEOREM 1")
print("=" * 84)
def stirling2(n, k):
    if n == 0 and k == 0: return 1
    if n == 0 or k == 0 or k > n: return 0
    return k * stirling2(n-1, k) + stirling2(n-1, k-1)

def full_maxent_sam3(w, f_acc, qp, qm, r_bar, R21, R32, R42):
    c1p = 1.0 / (1.0 - r_bar); c1m = r_bar / (1.0 - r_bar)
    cb2 = c1p + c1m; wp = c1p / cb2; wm = c1m / cb2; df = wp - wm
    d2 = R21 - cb2; d3 = R32*R21 - 1.0; d4 = R42*R21 - cb2
    dh = {2: d2, 3: d3 - 3*df*d2, 4: d4 - 6*df*d3 - (4 - 15*df**2)*d2}
    ch_hat = np.zeros((5, 5)); ch_hat[1,0] = c1p; ch_hat[0,1] = c1m
    for a in range(5):
        for b in range(5):
            if 2 <= a + b <= 4:
                ch_hat[a,b] = ((-1)**b) * (wp**a) * (wm**b) * dh[a+b]
    ch_ord = np.zeros((5, 5))
    for i in range(5):
        for j in range(5):
            if i + j <= 4:
                ch_ord[i,j] = sum(stirling2(i,a)*stirling2(j,b)*ch_hat[a,b] for a in range(i+1) for b in range(j+1))
    mask = w > 0
    w_act = w[mask]; ap_act = qp * f_acc[mask]; am_act = qm * f_acc[mask]
    cp = np.array([ap_act, ap_act*(1-ap_act), ap_act*(1-ap_act)*(1-2*ap_act), ap_act*(1-ap_act)*(1-6*ap_act*(1-ap_act))])
    cm = np.array([am_act, am_act*(1-am_act), am_act*(1-am_act)*(1-2*am_act), am_act*(1-am_act)*(1-6*am_act*(1-am_act))])
    kap = np.zeros((5, 5))
    for n in range(5):
        for m in range(5 - n):
            if n == 0 and m == 0: continue
            tot = np.zeros_like(w_act)
            for a in range(m+1):
                for k in range(n+1):
                    pref = comb(m,a) * comb(n,k) * ((-1)**(m-a+n-k))
                    for rr in range(k+1):
                        Bpr = np.ones_like(w_act) if (k==0 and rr==0) else (np.zeros_like(w_act) if (k==0 or rr==0 or rr>k) else (cp[k-1] if rr==1 else (cp[0]**k if rr==k else (3*cp[0]*cp[1] if (k==3 and rr==2) else (4*cp[0]*cp[2]+3*cp[1]**2 if (k==4 and rr==2) else 6*cp[0]**2*cp[1])))))
                        for ss in range(n-k+1):
                            Bms = np.ones_like(w_act) if (n-k==0 and ss==0) else (np.zeros_like(w_act) if (n-k==0 or ss==0 or ss>n-k) else (cm[n-k-1] if ss==1 else (cm[0]**(n-k) if ss==n-k else (3*cm[0]*cm[1] if (n-k==3 and ss==2) else (4*cm[0]*cm[2]+3*cm[1]**2 if (n-k==4 and ss==2) else 6*cm[0]**2*cm[1])))))
                            tot += pref * ch_ord[a+rr, m-a+ss] * Bpr * Bms
            kap[n,m] = float(np.sum(w_act * tot))
    kB2, kB3, kB4 = kap[0,2], kap[0,3], kap[0,4]
    k20, k40 = kap[2,0], kap[4,0]
    k11, k12, k13, k21, k31, k22 = kap[1,1], kap[1,2], kap[1,3], kap[2,1], kap[3,1], kap[2,2]
    K2 = k20 - k11**2 / kB2
    K4 = (k40
          + (1.0/kB2**4)*(k11**2*(-6*kB3*(kB2*k21 - 2*k11*k12) + kB4*k11**2)
          - kB2*(4*kB2*k11*(kB2*k31 - 3*k12*k21) + 6*k11**2*(2*k12**2 - kB2*k22)
          + 3*kB2**2*k21**2 + 4*k11**3*k13))
          - 3*kB3**2*k11**4/kB2**5)
    return K4 / K2

for s_c, r_bar in [(4.9, 1.33e-4), (7.7, 4.61e-3)]:
    T_c, _ = andronic_fo(s_c)
    u0_c = float(np.interp(s_c, S_U0, V_U0))
    em_c = float(np.interp(s_c, S_EM, V_EM)) * math.acosh(s_c / (2.0 * M_N))
    r21_c = float(np.interp(s_c, S_FRG, FRG_GCE_ANDR['R21']))
    r32_c = float(np.interp(s_c, S_FRG, FRG_GCE_ANDR['R32']))
    r42_c = float(np.interp(s_c, S_FRG, FRG_GCE_ANDR['R42']))
    w_c = baryon_weight(em_c, "boxcar")
    f_c, _, _ = cooper_frye_pacc(T_c, u0_c, -0.5, 0.5, 0.4, 2.0)
    pb, _, m2, m3, m4, _, _ = profile_moments(w_c, f_c, 0.375)
    c_t1   = theorem1_cumulants(pb, m2, m3, m4, r21_c, r32_c, r42_c)['C42']
    c_zero = full_maxent_sam3(w_c, f_c, 0.375, 0.375, 0.0, r21_c, r32_c, r42_c)
    c_full = full_maxent_sam3(w_c, f_c, 0.375, 0.375, r_bar, r21_c, r32_c, r42_c)
    print(f"  s={s_c:3.1f} GeV (Nbar/N={r_bar:.2e}): Theorem1={c_t1:.6f} | MaxEnt(r=0)={c_zero:.6f} | MaxEnt(r)={c_full:.6f} | shift={c_full-c_t1:+.6f}")
    assert abs(c_t1 - c_zero) < 1e-12
    assert abs(c_full - c_t1) < (2e-4 if s_c == 4.9 else 3e-3)

# ==============================================================================
# CHECK 3: DISCRETE FINITE-B0 CANONICAL FOURIER INVERSION (ZERO SADDLE-POINT APPROX)
# ==============================================================================
print("\n" + "=" * 84)
print("CHECK 3: DISCRETE FINITE-B0 CANONICAL FFT vs THEOREM 1 (s = 4.9 GeV)")
print("=" * 84)
ks_fft = np.array([1.0, 2.0, 5.0, 10.0])
a_rates = np.linalg.solve(np.array([ks_fft**1, ks_fft**2, ks_fft**3, ks_fft**4]),
                          np.array([1.0, 1.702, 1.702*3.089, 1.702*17.505]))
assert np.all(a_rates > 0)

def exact_canonical_fft(B0, w, p, ks, rates, N_fft=2048):
    theta = 2.0 * np.pi * np.arange(N_fft) / N_fft
    z = np.exp(1j * theta)
    L0 = np.zeros(N_fft, dtype=complex)
    L1 = np.zeros_like(L0); L2 = np.zeros_like(L0); L3 = np.zeros_like(L0); L4 = np.zeros_like(L0)
    p1 = float(np.sum(w*p)); p2 = float(np.sum(w*p**2))
    p3 = float(np.sum(w*p**3)); p4 = float(np.sum(w*p**4))
    for k, ak in zip(ks, rates):
        zk = z**int(k)
        L0 += B0 * ak * (zk - 1.0)
        L1 += B0 * ak * zk * (k*p1)
        L2 += B0 * ak * zk * (k*p1 + k*(k-1)*p2)
        L3 += B0 * ak * zk * (k*p1 + 3*k*(k-1)*p2 + k*(k-1)*(k-2)*p3)
        L4 += B0 * ak * zk * (k*p1 + 7*k*(k-1)*p2 + 6*k*(k-1)*(k-2)*p3 + k*(k-1)*(k-2)*(k-3)*p4)
    Z0 = np.exp(L0)
    phase = np.exp(-1j * B0 * theta)
    c0  = np.mean(Z0 * phase).real
    mu1 = np.mean((Z0 * L1) * phase).real / c0
    mu2 = np.mean((Z0 * (L2 + L1**2)) * phase).real / c0
    mu3 = np.mean((Z0 * (L3 + 3*L2*L1 + L1**3)) * phase).real / c0
    mu4 = np.mean((Z0 * (L4 + 4*L3*L1 + 3*L2**2 + 6*L2*L1**2 + L1**4)) * phase).real / c0
    K1 = mu1; K2 = mu2 - mu1**2; K3 = mu3 - 3*mu2*mu1 + 2*mu1**3
    K4 = mu4 - 4*mu3*mu1 - 3*mu2**2 + 12*mu2*mu1**2 - 6*mu1**4
    return K1, K2, K3, K4

T49, muB49 = andronic_fo(4.9)
em49 = float(np.interp(4.9, S_EM, V_EM)) * math.acosh(4.9 / (2.0 * M_N))
w49 = baryon_weight(em49, "boxcar")
for cl, (ylo, yhi) in [("STAR FXT (-0.5<y<0)", (-0.5, 0.0)), ("STAR Collider (|y|<0.5)", (-0.5, 0.5))]:
    f_acc, _, _ = cooper_frye_pacc(T49, 0.40, ylo, yhi, 0.4, 2.0)
    pb, _, m2, m3, m4, _, _ = profile_moments(w49, f_acc, 0.370)
    t1 = theorem1_cumulants(pb, m2, m3, m4, 1.702, 3.089, 17.505)
    print(f"  {cl} | Theorem 1 (B0->inf): C4/C2 = {t1['C42']:.5f}")
    shifts = []
    for B0 in [100, 350, 1400]:
        K1, K2, K3, K4 = exact_canonical_fft(B0, w49, 0.370*f_acc, ks_fft, a_rates, N_fft=max(2048, 4*B0))
        sh = K4/K2 - t1['C42']
        shifts.append((B0, sh))
        print(f"    Discrete FFT B0={B0:4d}: C2/C1={K2/K1:.5f}, C3/C2={K3/K2:.5f}, C4/C2={K4/K2:.5f} (shift={sh:+.5f})")
    assert abs(shifts[1][0]*shifts[1][1] - shifts[2][0]*shifts[2][1]) / abs(shifts[1][0]*shifts[1][1]) < 0.02

# ==============================================================================
# CHECK 4: arXiv:2308.15508 SAM-1.0 CONSISTENCY & FIG. 11 INEQUALITY AUDIT
# ==============================================================================
print("\n" + "=" * 84)
print("CHECK 4: arXiv:2308.15508 SAM-1.0 CONSISTENCY (ALL 3 FO CURVES) & FIG. 11 AUDIT")
print("=" * 84)
for fo_nm, fo_gce in [("Andronic", FRG_GCE_ANDR), ("STAR Fit I", FRG_GCE_FIT1), ("STAR Fit II", FRG_GCE_FIT2)]:
    diffs = []
    for idx in range(len(S_FRG)):
        s = S_FRG[idx]
        a = max(0.0, 0.33 * (1.0 - s / 11.9)); b = 1.0 - a
        r42_sam = (1.0 - 3.0*a*b)*fo_gce['R42'][idx] - 3.0*a*b*(fo_gce['R32'][idx]**2)
        diffs.append(abs(r42_sam - FRG_CE_PDF[fo_nm][idx]))
    max_d = max(diffs)
    # Empirical c21 = (R21-1)/(R32-1) at peak (s=4.84 for Andr/FitI, 5.5 for FitII)
    ipk = int(np.argmax(fo_gce['R42']))
    c21_pk = (fo_gce['R21'][ipk] - 1.0) / (fo_gce['R32'][ipk] - 1.0)
    print(f"  Set I {fo_nm:11s}: max |SAM-1.0(chi-GCE) - chi-CE.pdf| = {max_d:.3f} | peak c21=(R21-1)/(R32-1) = {c21_pk:.3f}")
    assert max_d < 0.14

print("  SAM-1.0 upper-bound audit on arXiv:2308.15508 Fig. 4/12 (CE) vs Fig. 11 (GCE), Andronic:")
for name, s_pk, r42_ce, r42_gce_fig11 in [
    ("Set I  (643 MeV)", 5.00,  4.74, 17.61),
    ("Set II (604 MeV)", 4.77, 26.19, 41.93),
    ("Set III(704 MeV)", 5.08,  2.57,  4.51),
]:
    a = 0.33 * (1.0 - s_pk / 11.9)
    ub = 1.0 - 3.0 * a * (1.0 - a)
    rat = r42_ce / r42_gce_fig11
    status = "CONSISTENT" if rat <= ub else "EXCEEDS (1-3ab) UPPER BOUND!"
    print(f"    {name}: CE={r42_ce:5.2f}, Fig11-GCE={r42_gce_fig11:5.2f}, ratio={rat:.3f} vs 1-3ab={ub:.3f} -> {status}")
assert (4.74/17.61) < (1 - 3*(0.33*(1-5.00/11.9))*(1-0.33*(1-5.00/11.9)))
assert (26.19/41.93) > (1 - 3*(0.33*(1-4.77/11.9))*(1-0.33*(1-4.77/11.9)))
assert (2.57/4.51) > (1 - 3*(0.33*(1-5.08/11.9))*(1-0.33*(1-5.08/11.9)))

# ==============================================================================
# CHECK 5: PDG HRG + LIGHT-NUCLEI PROTON FRACTION q_p(sqrt(s_NN)) & STAR 3 GeV
# ==============================================================================
print("\n" + "=" * 84)
print("CHECK 5: HRG + LIGHT-NUCLEI q_p(sqrt(s_NN)) & STAR 3 GeV (arXiv:2311.11020)")
print("=" * 84)
p_tot_star3 = STAR3_P + STAR3_D + STAR3_T + 2.0*STAR3_HE3 + 2.0*STAR3_HE4
f_bound_star3 = 1.0 - float(np.sum(STAR3_P[:5]) / np.sum(p_tot_star3[:5]))
qp_star3_emp = (79.0 / 197.0) * (1.0 - f_bound_star3)
mask3 = STAR3_YBINS >= -0.80
sig_y_star3 = math.sqrt(-0.5 / np.polyfit(STAR3_YBINS[mask3]**2, np.log(STAR3_P[mask3]), 1)[0])
print(f"  STAR 3.0 GeV (-0.5<y<0): bound protons in A<=4 = {100*f_bound_star3:.2f}%, empirical q_p = {qp_star3_emp:.3f}, sigma_y = {sig_y_star3:.3f}")
assert abs(f_bound_star3 - 0.2111) < 0.002 and abs(qp_star3_emp - 0.316) < 0.002

BARYONS = [
    ("p", 0.9383, 2, 1, 1, 0, 1.0, 0.0), ("n", 0.9396, 2, 1, 0, 0, 0.0, 0.0),
    ("Delta++", 1.2320, 4, 1, 2, 0, 1.0, 0.0), ("Delta+", 1.2320, 4, 1, 1, 0, 2/3, 0.0),
    ("Delta0", 1.2320, 4, 1, 0, 0, 1/3, 0.0), ("Delta-", 1.2320, 4, 1, -1, 0, 0.0, 0.0),
    ("N*1440+", 1.440, 2, 1, 1, 0, 0.55, 0.0), ("N*14400", 1.440, 2, 1, 0, 0, 0.45, 0.0),
    ("N*1520+", 1.515, 4, 1, 1, 0, 0.55, 0.0), ("N*15200", 1.515, 4, 1, 0, 0, 0.45, 0.0),
    ("N*1535+", 1.530, 2, 1, 1, 0, 0.65, 0.0), ("N*15350", 1.530, 2, 1, 0, 0, 0.35, 0.0),
    ("N*1650+", 1.655, 2, 1, 1, 0, 0.55, 0.0), ("N*16500", 1.655, 2, 1, 0, 0, 0.45, 0.0),
    ("N*1675+", 1.675, 6, 1, 1, 0, 0.50, 0.0), ("N*16750", 1.675, 6, 1, 0, 0, 0.50, 0.0),
    ("N*1680+", 1.685, 6, 1, 1, 0, 0.55, 0.0), ("N*16800", 1.685, 6, 1, 0, 0, 0.45, 0.0),
    ("N*1720+", 1.720, 4, 1, 1, 0, 0.55, 0.0), ("N*17200", 1.720, 4, 1, 0, 0, 0.45, 0.0),
    ("Lambda", 1.1157, 2, 1, 0, -1, 0.0, 0.639), ("Sigma+", 1.1894, 2, 1, 1, -1, 0.0, 0.516),
    ("Sigma0", 1.1926, 2, 1, 0, -1, 0.0, 0.639), ("Sigma-", 1.1974, 2, 1, -1, -1, 0.0, 0.0),
    ("Sigma*+", 1.3828, 4, 1, 1, -1, 0.0, 0.624), ("Sigma*0", 1.3837, 4, 1, 0, -1, 0.0, 0.600),
    ("Sigma*-", 1.3872, 4, 1, -1, -1, 0.0, 0.556), ("Lam1405", 1.4051, 2, 1, 0, -1, 0.0, 0.385),
    ("Lam1520", 1.5195, 4, 1, 0, -1, 0.225, 0.25), ("Lam1600", 1.600, 2, 1, 0, -1, 0.15, 0.35),
    ("Xi0", 1.3149, 2, 1, 0, -2, 0.0, 0.639), ("Xi-", 1.3217, 2, 1, -1, -2, 0.0, 0.639),
    ("Xi*0", 1.5318, 4, 1, 0, -2, 0.0, 0.639), ("Xi*-", 1.5350, 4, 1, -1, -2, 0.0, 0.639),
    ("Omega-", 1.6725, 4, 1, -1, -3, 0.0, 0.433),
]
for nm, m, gs in [("D*1600", 1.600, 4), ("D*1620", 1.610, 2), ("D*1700", 1.710, 4), ("D*1905", 1.880, 6), ("D*1950", 1.930, 8)]:
    for q, br in [(2, 0.85), (1, 0.60), (0, 0.40), (-1, 0.15)]:
        BARYONS.append((f"{nm}_{q}", m, gs, 1, q, 0, br, 0.0))
MESONS = [
    ("pi+", 0.1396, 1, 0, 1, 0), ("pi0", 0.1350, 1, 0, 0, 0), ("pi-", 0.1396, 1, 0, -1, 0),
    ("K+", 0.4937, 1, 0, 1, 1), ("K0", 0.4976, 1, 0, 0, 1), ("K-", 0.4937, 1, 0, -1, -1), ("K0b", 0.4976, 1, 0, 0, -1),
    ("eta", 0.5479, 1, 0, 0, 0), ("rho+", 0.7753, 3, 0, 1, 0), ("rho0", 0.7753, 3, 0, 0, 0), ("rho-", 0.7753, 3, 0, -1, 0),
    ("omega", 0.7827, 3, 0, 0, 0), ("K*+", 0.8917, 3, 0, 1, 1), ("K*0", 0.8955, 3, 0, 0, 1),
    ("K*-", 0.8917, 3, 0, -1, -1), ("K*0b", 0.8955, 3, 0, 0, -1), ("phi", 1.0195, 3, 0, 0, 0),
]
NUCLEI = [("d", 1.8756, 3, 2, 1, 0), ("t", 2.8089, 2, 3, 1, 0), ("3He", 2.8084, 2, 3, 2, 0), ("4He", 3.7274, 1, 4, 2, 0)]

def boltz_n(m, g, T, mu):
    return (g / (2.0 * np.pi**2)) * m**2 * T * kve(2, m / T) * np.exp((mu - m) / T)

def solve_hrg(T, muB, include_nuclei=True, Y_Q=79.0/197.0):
    def res(v):
        muQ, muS = v
        nB = nQ = nS = 0.0
        for _, m, g, B, Q, S, _, _ in BARYONS:
            d = boltz_n(m, g, T, B*muB + Q*muQ + S*muS) - boltz_n(m, g, T, -(B*muB + Q*muQ + S*muS))
            nB += B*d; nQ += Q*d; nS += S*d
        for _, m, g, B, Q, S in MESONS:
            n_ = boltz_n(m, g, T, Q*muQ + S*muS)
            nQ += Q*n_; nS += S*n_
        if include_nuclei:
            for _, m, g, B, Q, S in NUCLEI:
                d = boltz_n(m, g, T, B*muB + Q*muQ) - boltz_n(m, g, T, -(B*muB + Q*muQ))
                nB += B*d; nQ += Q*d
        return [nS / max(nB, 1e-12), nQ / max(nB, 1e-12) - Y_Q]
    muQ, muS = root(res, [-0.015, 0.2*muB], tol=1e-11).x
    nBp = nBm = np_s = np_w = n_nucB = n_nucP = 0.0
    for _, m, g, B, Q, S, bs, bw in BARYONS:
        np_ = boltz_n(m, g, T, B*muB + Q*muQ + S*muS)
        nm_ = boltz_n(m, g, T, -(B*muB + Q*muQ + S*muS))
        nBp += B*np_; nBm += B*nm_; np_s += bs*np_; np_w += (bs+bw)*np_
    if include_nuclei:
        for _, m, g, B, Q, S in NUCLEI:
            np_ = boltz_n(m, g, T, B*muB + Q*muQ)
            n_nucB += B*np_; n_nucP += Q*np_
    nBtot = nBp + n_nucB
    return np_s/nBtot, np_w/nBtot, n_nucP/(np_s+n_nucP), nBm/max(nBtot, 1e-30)

for s in [3.0, 4.9, 7.7, 8.8, 17.3]:
    T, muB = andronic_fo(s)
    qp_s, qp_w, fb, rbar = solve_hrg(T, muB, True)
    qp_no, _, _, _ = solve_hrg(T, muB, False)
    print(f"  s={s:4.1f} GeV (T={T*1e3:5.1f}, muB={muB*1e3:5.1f}): q_p(no-nuc)={qp_no:.3f} | q_p(+nuc,exclW)={qp_s:.3f} (+W:{qp_w:.3f}) | bound_p={100*fb:4.1f}% | Nbar/N={rbar:.2e}")
qp_88, _, _, _ = solve_hrg(*andronic_fo(8.8), True)
assert abs(qp_88 - 130.0/353.0) < 0.01

S_QP = np.array([3.0, 3.9, 4.9, 5.5, 6.0, 7.2, 7.7])
QP_COAL = np.array([0.316, 0.358, 0.370, 0.374, 0.376, 0.376, 0.375])

# ==============================================================================
# CHECK 6: 7.7 GeV HYDRO BENCHMARK (arXiv:2607.26912) & SAM-2.0 SPURIOUS BIAS
# ==============================================================================
print("\n" + "=" * 84)
print("CHECK 6: 7.7 GeV HYDRO BENCHMARK & SAM-2.0 vs FULL SAM-3.0 BIAS")
print("=" * 84)
def sam2_c42(w, f_acc, q_p, R21, R32, R42):
    kB1, kB2, kB3, kB4 = 1.0, R21, R32*R21, R42*R21
    def b_cum(pr):
        c1 = pr; c2 = pr*(1-pr); c3 = c2*(1-2*pr); c4 = c2*(1-6*c2)
        return (float(np.sum(w*c1))*kB1,
                float(np.sum(w*c1**2))*kB2 + float(np.sum(w*c2))*kB1,
                float(np.sum(w*c1**3))*kB3 + 3*float(np.sum(w*c1*c2))*kB2 + float(np.sum(w*c3))*kB1,
                float(np.sum(w*c1**4))*kB4 + 6*float(np.sum(w*c1**2*c2))*kB3 + float(np.sum(w*(4*c1*c3+3*c2**2)))*kB2 + float(np.sum(w*c4))*kB1)
    B1i, B2i, B3i, B4i = b_cum(f_acc)
    B1o, B2o, B3o, B4o = b_cum(1.0 - f_acc)
    A, B, C = B2i + B2o, B3i + B3o, B4i + B4o
    g1 = q_p; g2 = q_p*(1-q_p); g3 = g2*(1-2*q_p); g4 = g2*(1-6*g2)
    C02 = g1**2*B2i + g2*B1i
    C04 = g1**4*B4i + 6*g1**2*g2*B3i + (4*g1*g3 + 3*g2**2)*B2i + g4*B1i
    C11 = g1*B2i; C21 = g1*B3i; C31 = g1*B4i
    C12 = g1**2*B3i + g2*B2i; C22 = g1**2*B4i + g2*B3i
    C13 = g1**3*B4i + 3*g1*g2*B3i + g3*B2i
    K2 = C02 - C11**2 / A
    K4 = (C04 - (4*C11*C13 + 3*C12**2)/A + 6*C11*(C11*C22 + 2*C12*C21)/A**2
          - 2*C11**2*(2*C11*C31 + 3*B*C12 + 6*C21**2)/A**3
          + C11**3*(C*C11 + 12*B*C21)/A**4 - 3*B**2*C11**4/A**5)
    return K4 / K2

T77, _ = andronic_fo(7.7)
em77 = float(np.interp(7.7, S_EM, V_EM)) * math.acosh(7.7 / (2.0 * M_N))
f77_col, _, _ = cooper_frye_pacc(T77, 0.46, -0.5, 0.5, 0.4, 2.0)
for sh in ["boxcar", "gaussian"]:
    w77 = baryon_weight(em77, sh)
    pb, _, m2, m3, m4, _, _ = profile_moments(w77, f77_col, 0.50)
    hrg_c42 = theorem1_cumulants(pb, m2, m3, m4, 1.0, 1.0, 1.0)['C42']
    print(f"  7.7 GeV HRG benchmark (q=0.50, {sh:8s}): C4/C2={hrg_c42:.3f} [cf. 2607.26912 3+1D hydro: 0.257]")
for s_b, ylo, yhi, qp_b, lbl in [(4.9, -0.5, 0.0, 0.370, "4.9 GeV FXT"), (4.9, -0.5, 0.5, 0.50, "4.9 GeV Col(q=0.5)"), (7.7, -0.5, 0.5, 0.50, "7.7 GeV Col(q=0.5)")]:
    Tb, _ = andronic_fo(s_b); u0b = float(np.interp(s_b, S_U0, V_U0))
    emb = float(np.interp(s_b, S_EM, V_EM)) * math.acosh(s_b / (2.0 * M_N))
    r21b = float(np.interp(s_b, S_FRG, FRG_GCE_ANDR['R21']))
    r32b = float(np.interp(s_b, S_FRG, FRG_GCE_ANDR['R32']))
    r42b = float(np.interp(s_b, S_FRG, FRG_GCE_ANDR['R42']))
    wb = baryon_weight(emb, "boxcar")
    fb_arr, _, _ = cooper_frye_pacc(Tb, u0b, ylo, yhi, 0.4, 2.0)
    pb, _, m2, m3, m4, _, _ = profile_moments(wb, fb_arr, qp_b)
    c_s3 = theorem1_cumulants(pb, m2, m3, m4, r21b, r32b, r42b)['C42']
    c_s2 = sam2_c42(wb, fb_arr, qp_b, r21b, r32b, r42b)
    print(f"  SAM-2.0 bias at {lbl:19s}: SAM-3.0={c_s3:.3f}, SAM-2.0={c_s2:.3f}, spurious bias={c_s2-c_s3:+.3f}")
    if s_b == 4.9:
        assert (c_s2 - c_s3) > 0.25

# ==============================================================================
# CHECK 7: DIRECT 4D-EoS EVALUATION (arXiv:2610.20806) & DSE nBT3 SPLINE VALIDATION
# ==============================================================================
print("\n" + "=" * 84)
print("CHECK 7: DIRECT 4D-EoS EVALUATION (2610.20806) & DSE nBT3 SPLINE VALIDATION")
print("=" * 84)
# Published mu=0 parameterizations:
#   s/T^3: arXiv:2410.16206 Supp. Table I; chi2^B: 2410.16206 Supp. Table II (m_B = 938/200 = 4.69)
#   chi2^Q, chi2^S, chi11^QS: arXiv:2606.28282 Appendix A Tables III-V; isospin relations: 2610.20806 Eqs. (18)-(19)
#   QvdW-HRG anchor at T_low=80 MeV: arXiv:2601.08823 (a = 329 MeV fm^3, b = 3.42 fm^3)
S_A, S_B, S_T0, S_D = 5.65608, 6.43026, 163.681, 43.3516
PARAMS_4D = {
    'B':  (3.60763, 0.750215, 21.1553, 0.330518, 0.758584, 938.0/200.0),
    'Q':  (0.71650, 0.75700,   6.0154, 0.62958,  6.688e-3, 0.70),
    'S':  (0.83226, 0.82958,   8.0733, 0.85960,  0.61863,  2.475),
    'QS': (0.33503, 0.86772,   7.6043, 0.28085,  0.41437,  2.475),
}
HADRONS_4D = [
    (139.57, 1, 0, 1, 0), (134.98, 1, 0, 0, 0), (139.57, 1, 0, -1, 0),
    (493.68, 1, 0, 1, 1), (497.61, 1, 0, 0, 1), (493.68, 1, 0, -1, -1), (497.61, 1, 0, 0, -1),
    (547.86, 1, 0, 0, 0), (775.26, 3, 0, 1, 0), (775.26, 3, 0, 0, 0), (775.26, 3, 0, -1, 0),
    (782.66, 3, 0, 0, 0), (891.67, 3, 0, 1, 1), (895.55, 3, 0, 0, 1), (891.67, 3, 0, -1, -1), (895.55, 3, 0, 0, -1),
    (938.27, 2, 1, 1, 0), (939.57, 2, 1, 0, 0),
    (1232.0, 4, 1, 2, 0), (1232.0, 4, 1, 1, 0), (1232.0, 4, 1, 0, 0), (1232.0, 4, 1, -1, 0),
    (1115.68, 2, 1, 0, -1), (1189.37, 2, 1, 1, -1), (1192.64, 2, 1, 0, -1), (1197.45, 2, 1, -1, -1),
    (1382.8, 4, 1, 1, -1), (1383.7, 4, 1, 0, -1), (1387.2, 4, 1, -1, -1),
    (1314.86, 2, 1, 0, -2), (1321.71, 2, 1, -1, -2),
]
_T0_SCAN = np.linspace(75.0, 230.0, 311)

def _ds_dT_4d(T):
    u = (T - S_T0) / S_D
    th = np.tanh(u)
    return 3.0*T**2*(S_A*th + S_B) + T**3*(S_A/S_D)*(1.0 - th**2)

def _chi2_A_dT(T, A):
    d0, d1, d2, d3, d5, mA = PARAMS_4D[A]
    x = T / 200.0; r = x / d1
    rd2 = r**d2
    t1 = d0*(2.0*mA/(np.pi*x))**1.5*np.exp(-mA/x)/(1.0 + rd2)
    dt1 = t1*(-1.5/x + mA/x**2 - (d2*rd2/x)/(1.0 + rd2))
    rmd2 = r**(-d2)
    t2 = d3*np.exp(-(d5/x)**4)/(1.0 + rmd2)
    dt2 = t2*(4.0*(d5**4)/x**5 + (d2*rmd2/x)/(1.0 + rmd2))
    return t1 + t2, (dt1 + dt2)/200.0

def _chis_dT_4d(T):
    cB, dB = _chi2_A_dT(T, 'B'); cQ, dQ = _chi2_A_dT(T, 'Q')
    cS, dS = _chi2_A_dT(T, 'S'); cQS, dQS = _chi2_A_dT(T, 'QS')
    cBS, dBS = 2.0*cQS - cS, 2.0*dQS - dS
    cBQ, dBQ = 0.5*(cB + cBS), 0.5*(dB + dBS)
    return (cB, cQ, cS, cBQ, cBS, cQS), (dB, dQ, dS, dBQ, dBS, dQS)

# Precompute mu=0 table on _T0_SCAN for ultra-fast vectorized root bracketing
_SCAN_CHIS, _SCAN_DCHIS = _chis_dT_4d(_T0_SCAN)
_SCAN_DSDT = _ds_dT_4d(_T0_SCAN)

def _Ts_4d(T0, muB, muQ, muS):
    (cB, cQ, cS, cBQ, cBS, cQS), (dB, dQ, dS, dBQ, dBS, dQS) = _chis_dT_4d(T0)
    Q  = muB**2*cB + muQ**2*cQ + muS**2*cS + 2*muB*muQ*cBQ + 2*muB*muS*cBS + 2*muQ*muS*cQS
    dQ = muB**2*dB + muQ**2*dQ + muS**2*dS + 2*muB*muQ*dBQ + 2*muB*muS*dBS + 2*muQ*muS*dQS
    return T0 - 0.5*(2.0*T0*Q + T0**2*dQ)/_ds_dT_4d(T0)

def _inv_T0(T, muB, muQ, muS):
    cB, cQ, cS, cBQ, cBS, cQS = _SCAN_CHIS
    dB, dQ, dS, dBQ, dBS, dQS = _SCAN_DCHIS
    Q  = muB**2*cB + muQ**2*cQ + muS**2*cS + 2*muB*muQ*cBQ + 2*muB*muS*cBS + 2*muQ*muS*cQS
    dQ = muB**2*dB + muQ**2*dQ + muS**2*dS + 2*muB*muQ*dBQ + 2*muB*muS*dBS + 2*muQ*muS*dQS
    vals = _T0_SCAN - 0.5*(2.0*_T0_SCAN*Q + _T0_SCAN**2*dQ)/_SCAN_DSDT - T
    i0 = int(np.where(np.diff(np.sign(vals)))[0][0])
    return brentq(lambda t0: _Ts_4d(t0, muB, muQ, muS) - T, _T0_SCAN[i0], _T0_SCAN[i0+1], xtol=1e-13)

def _boltz_n_MeV3(m, g, T, mu):
    return (g/(2.0*np.pi**2))*m**2*T*kve(2, m/T)*np.exp((mu - m)/T)

def _hrg_Tlow(T, muB, muQ, muS):
    a_vdw = 329.0 / HBARC**3; b_vdw = 3.42 / HBARC**3
    nQm = nSm = 0.0
    for m, g, B, Q, S in HADRONS_4D:
        if B == 0:
            n_ = _boltz_n_MeV3(m, g, T, Q*muQ + S*muS); nQm += Q*n_; nSm += S*n_
    def sumB(ms):
        nb = nq = ns = 0.0
        for m, g, B, Q, S in HADRONS_4D:
            if B == 1:
                n_ = _boltz_n_MeV3(m, g, T, B*muB + Q*muQ + S*muS + ms); nb += n_; nq += Q*n_; ns += S*n_
        return nb, nq, ns
    ms = brentq(lambda x: x - (-b_vdw*T*sumB(x)[0] + 2*a_vdw*sumB(x)[0]/(1.0 + b_vdw*sumB(x)[0])), -600.0, 600.0, xtol=1e-13)
    nb, nq, ns = sumB(ms); f = 1.0 / (1.0 + b_vdw*nb)
    return nb*f, nQm + nq*f, nSm + ns*f

def _dens_4d(T, muB, muQ, muS):
    T0 = _inv_T0(T, muB, muQ, muS); T0l = _inv_T0(80.0, muB, muQ, muS)
    def dQ(t0):
        (cB, cQ, cS, cBQ, cBS, cQS), _ = _chis_dT_4d(t0)
        return (t0**2*(muB*cB + muQ*cBQ + muS*cBS),
                t0**2*(muB*cBQ + muQ*cQ + muS*cQS),
                t0**2*(muB*cBS + muQ*cQS + muS*cS))
    bh, qh, sh = dQ(T0); bl, ql, sl = dQ(T0l); b0, q0, s0 = _hrg_Tlow(80.0, muB, muQ, muS)
    return b0 + bh - bl, q0 + qh - ql, s0 + sh - sl

def eval_4deos_s(s, fo_fn, guess=None):
    T_GeV, muB_GeV = fo_fn(s)
    T, muB = T_GeV*1000.0, muB_GeV*1000.0
    if guess is None: guess = [-0.02*muB, 0.2*muB]
    sol = root(lambda v: [_dens_4d(T, muB, v[0], v[1])[2] / _dens_4d(T, muB, v[0], v[1])[0],
                          _dens_4d(T, muB, v[0], v[1])[1] / _dens_4d(T, muB, v[0], v[1])[0] - 0.4], guess, tol=1e-12)
    assert sol.success
    muQ, muS = sol.x
    h = 0.25
    nb = lambda mb: _dens_4d(T, mb, muQ, muS)[0]
    f0 = nb(muB); fm1, fp1 = nb(muB - h), nb(muB + h)
    fm2, fp2 = nb(muB - 2*h), nb(muB + 2*h); fm3, fp3 = nb(muB - 3*h), nb(muB + 3*h)
    c1 = f0/T**3
    c2 = (-fp2 + 8*fp1 - 8*fm1 + fm2)/(12.0*h)/T**2
    c3 = (-fp2 + 16*fp1 - 30*f0 + 16*fm1 - fm2)/(12.0*h**2)/T
    c4 = (-fp3 + 8*fp2 - 13*fp1 + 13*fm1 - 8*fm2 + fm3)/(8.0*h**3)
    return T_GeV, c1, c2, c2/c1, c3/c2, c4/c2, [muQ, muS]

# Validate 4D-EoS pure-muB CP (dTs/dT0 = 0 and d^2Ts/dT0^2 = 0 -> Table 1: T0=140.9, Tc=114.3, muBc=602.1)
def _cp_pure_muB():
    def f_cp(v):
        T0, mb = v
        h = 1e-3
        d1 = (_Ts_4d(T0 + h, mb, 0.0, 0.0) - _Ts_4d(T0 - h, mb, 0.0, 0.0)) / (2*h)
        d2 = (_Ts_4d(T0 + h, mb, 0.0, 0.0) - 2*_Ts_4d(T0, mb, 0.0, 0.0) + _Ts_4d(T0 - h, mb, 0.0, 0.0)) / (h**2)
        return [d1, d2]
    sol = root(f_cp, [141.0, 602.0], tol=1e-11)
    T0c, mbc = sol.x
    return T0c, _Ts_4d(T0c, mbc, 0.0, 0.0), mbc

T0_cp, Tc_cp, muB_cp = _cp_pure_muB()
print(f"  4D-EoS pure-muB CP: (T0, Tc, muBc) = ({T0_cp:.2f}, {Tc_cp:.2f}, {muB_cp:.2f}) MeV [Table 1: (140.9, 114.3, 602.1)]")
assert abs(T0_cp - 140.9) < 0.2 and abs(Tc_cp - 114.3) < 0.2 and abs(muB_cp - 602.1) < 0.3

# Validate 4D-EoS at Andronic 5.78 GeV against arXiv:2610.20806 Fig. 9
_, c1_578, c2_578, r21_578, r32_578, r42_578, _ = eval_4deos_s(5.78, andronic_fo)
r31_578 = r21_578 * r32_578
print(f"  4D-EoS Andronic 5.78 GeV: chi2B={c2_578:.4f} (Fig9: {EOS2610_FIG9_578['chi2B']:.3f}), R21={r21_578:.3f}, R32={r32_578:.3f}, R31={r31_578:.3f} (Fig9: {EOS2610_FIG9_578['R31']:.3f}), R42={r42_578:.2f} (Fig9: {EOS2610_FIG9_578['R42']:.2f})")
assert abs(c2_578 - EOS2610_FIG9_578['chi2B']) < 0.005
assert abs(r31_578 - EOS2610_FIG9_578['R31']) / EOS2610_FIG9_578['R31'] < 0.02
assert abs(r42_578 - EOS2610_FIG9_578['R42']) / EOS2610_FIG9_578['R42'] < 0.02

# DSE odd sinh-factored cubic spline from arXiv:2504.05099 Fig. 8 (nBT3.pdf)
def dse_r21_r32_r42(T_MeV, muB_MeV):
    """Analytic thermodynamic differentiation of n_B(T,u)/T^3 = g(T,u) sinh(u) for u = mu_B/T <= 4.0."""
    u = muB_MeV / T_MeV
    assert u <= 4.05, f"u={u:.3f} exceeds published nBT3.pdf upper limit u=4.0"
    ns = np.array([float(np.interp(T_MeV, DSE_T_GRID, DSE_NBT3[:, j])) for j in range(len(DSE_U_GRID))])
    gs = ns / np.sinh(DSE_U_GRID)
    xs = np.concatenate([-DSE_U_GRID[::-1], DSE_U_GRID])
    ys = np.concatenate([gs[::-1], gs])
    cs = CubicSpline(xs, ys, bc_type='not-a-knot')
    g0, g1, g2, g3 = float(cs(u)), float(cs(u, 1)), float(cs(u, 2)), float(cs(u, 3))
    sh, ch = math.sinh(u), math.cosh(u)
    c1 = g0*sh
    c2 = g1*sh + g0*ch
    c3 = g2*sh + 2*g1*ch + g0*sh
    c4 = g3*sh + 3*g2*ch + 3*g1*sh + g0*ch
    return c2/c1, c3/c2, c4/c2

r21_d1, r32_d1, _ = dse_r21_r32_r42(135.0, 300.0)
r21_d2, r32_d2, _ = dse_r21_r32_r42(145.0, 350.0)
r21_lo, r32_lo, r42_lo_spl = dse_r21_r32_r42(125.1, 434.5)
print(f"  DSE nBT3 spline vs 2603.09336 Fig. 4: (135,300) R12={1/r21_d1:.4f} [pub 0.952] | (145,350) R12={1/r21_d2:.4f} [pub 1.083]")
print(f"  DSE Lower FO 5.58 GeV (u=3.47): derived R21={r21_lo:.3f}, R32={r32_lo:.3f}, R42_spl={r42_lo_spl:.3f} [pub R42Freezeout: 1.920]")
assert abs(1/r21_d1 - 0.952) < 0.012 and abs(1/r21_d2 - 1.083) < 0.010
assert abs(r42_lo_spl - 1.920) < 0.12

# ==============================================================================
# CHECK 8: STAGE-BY-STAGE WATERFALL AT 4.9 GeV & ENERGY-DEPENDENT SMASH AUDIT
# ==============================================================================
print("\n" + "=" * 84)
print("CHECK 8: WATERFALL AT 4.9 GeV & ENERGY-DEPENDENT SMASH AUDIT (arXiv:2608.28299)")
print("=" * 84)
print("  arXiv:2608.28299 SMASH energy-dependent rescattering factors (GCE & CE, 3.0-7.7 GeV):")
D_GCE_ERR = np.zeros_like(D_GCE_ARR)
for i, s in enumerate(S_SMASH):
    gi, gei, gf, gef = SMASH_DATA['GCE'][s]
    ci, cei, cf, cef = SMASH_DATA['CE'][s]
    Dg = (gf - 1.0) / (gi - 1.0)
    dDg = math.sqrt((gef/(gi - 1.0))**2 + ((gf - 1.0)*gei/(gi - 1.0)**2)**2)
    D_GCE_ERR[i] = dDg
    rat_ce = cf / ci
    ce_note = f"D_CE={(cf-1)/(ci-1):.3f}" if s == 4.9 else f"fin/init={rat_ce:.3f}"
    print(f"    s={s:3.1f} GeV | GCE: {gi:.3f}->{gf:.3f} (D_GCE={Dg:.3f}+/-{dDg:.3f}) | CE: {ci:.3f}->{cf:.3f} ({ce_note})")
D49_GCE = float(D_GCE_ARR[2])
D49_CE  = (SMASH_DATA['CE'][4.9][2] - 1.0) / (SMASH_DATA['CE'][4.9][0] - 1.0)
assert abs(D49_GCE - D49_CE) < 0.015

r21_49, r32_49, r42_49 = 1.702, 3.089, 17.505
for cl, (ylo, yhi) in [("STAR FXT (-0.5<y<0)", (-0.5, 0.0)), ("STAR Collider (|y|<0.5)", (-0.5, 0.5))]:
    f_acc, p_pT, _ = cooper_frye_pacc(T49, 0.40, ylo, yhi, 0.4, 2.0)
    pb, fb, m2, m3, m4, m2f, m4f = profile_moments(w49, f_acc, 0.370)
    aV = fb / p_pT
    G2 = m2f / (aV*(1-aV)*p_pT**2)
    G4 = m4f / (aV*(1-aV)*(1-3*aV*(1-aV))*p_pT**4)
    assert 0.0 <= G2 <= 1.0 and 0.0 <= G4 <= 1.0
    st1_sc = (1 - 3*aV*(1-aV))*r42_49 - 3*aV*(1-aV)*r32_49**2
    eps_ub = 0.370 * p_pT
    st2_ub = theorem1_cumulants(aV*eps_ub, aV*(1-aV)*eps_ub**2, aV*(1-aV)*(1-2*aV)*eps_ub**3,
                                aV*(1-aV)*(1-3*aV*(1-aV))*eps_ub**4, r21_49, r32_49, r42_49)
    st3 = theorem1_cumulants(pb, m2, m3, m4, r21_49, r32_49, r42_49)
    st4_sm = st3['base'] + D49_GCE * st3['delta']
    f_diff = np.convolve(f_acc, _KERN_DIFF_022, mode='same')
    pbd, _, m2d, m3d, m4d, _, _ = profile_moments(w49, f_diff, 0.370)
    st4_df = theorem1_cumulants(pbd, m2d, m3d, m4d, r21_49, r32_49, r42_49)
    rh4_cross = 6.0 * (1.0 - 5.0 * pb * (1.0 - pb)) * (m2 / m4) * (r21_49 - 1.0)
    print(f"  {cl}: p_pT={p_pT:.3f}, aV={aV:.3f}, pbar={pb:.3f}, G2={G2:.3f}, G4={G4:.3f}, T4={st3['T4']:.4f}")
    print(f"    Stage 0(GCE)={r42_49:.2f} -> St1b(SAM1)={st1_sc:.2f} -> St2c(Sharp UB)={st2_ub['C42']:.3f} -> St3(CF+SAM3)={st3['C42']:.3f} -> St4a(SMASH D={D49_GCE:.3f})={st4_sm:.3f} | St4b(diff)={st4_df['C42']:.3f}")
    print(f"    Excess decomp: tot={st3['delta']:+.3f} = 2b({st3['d_2b']:+.3f}) + 3b({st3['d_3b']:+.3f}) + 4b({st3['d_4b']:+.3f}) + brake({st3['d_brk']:+.3f}) | rh4_cross={rh4_cross:.1f} vs {st3['rh4']:.1f}")

# ==============================================================================
# CHECK 9: FULL MULTI-EOS & MULTI-CEP ENERGY CURVES, PROMINENCES & MC UNCERTAINTIES
# ==============================================================================
print("\n" + "=" * 84)
print("CHECK 9: MULTI-EOS & MULTI-CEP FULL ENERGY CURVES & ENERGY-DEPENDENT PROMINENCES")
print("=" * 84)
def eval_cut_point(s, r21, r32, r42, cut, T_override=None, diff=False):
    T_s = T_override if T_override is not None else andronic_fo(s)[0]
    u0_s = float(np.interp(s, S_U0, V_U0))
    em_s = float(np.interp(s, S_EM, V_EM)) * math.acosh(s / (2.0 * M_N))
    qp_s = float(np.interp(s, S_QP, QP_COAL))
    ylo, yhi = (-0.5, 0.0) if cut == "FXT" else (-0.5, 0.5)
    fa, p_pT, _ = cooper_frye_pacc(T_s, u0_s, ylo, yhi, 0.4, 2.0)
    if diff:
        fa = np.convolve(fa, _KERN_DIFF_022, mode='same')
    w_s = baryon_weight(em_s, "boxcar")
    pb, fb, m2, m3, m4, _, _ = profile_moments(w_s, fa, qp_s)
    t1 = theorem1_cumulants(pb, m2, m3, m4, r21, r32, r42)
    aV = fb / p_pT; eps = qp_s * p_pT
    ub = theorem1_cumulants(aV*eps, aV*(1-aV)*eps**2, aV*(1-aV)*(1-2*aV)*eps**3,
                            aV*(1-aV)*(1-3*aV*(1-aV))*eps**4, r21, r32, r42)['C42']
    t1['UB'] = ub
    return t1

# Monte Carlo draws of D_GCE(s) from arXiv:2608.28299 error bars (fixed seed for reproducibility)
rng_mc = np.random.default_rng(8505)
N_MC = 10000
D_MC_TABLE = np.zeros((N_MC, len(S_SMASH)))
for i, s in enumerate(S_SMASH):
    gi, gei, gf, gef = SMASH_DATA['GCE'][s]
    gi_d = rng_mc.normal(gi, gei, N_MC)
    gf_d = rng_mc.normal(gf, gef, N_MC)
    D_MC_TABLE[:, i] = (gf_d - 1.0) / (gi_d - 1.0)

def mc_prominence(s_list, base_dict, delta_dict, s_peak_cand, s_lo=3.9, s_hi=7.7):
    # Evaluate SMASH curve for each MC draw and compute P = max_{s in cand} v(s) - max(v(s_lo), v(s_hi))
    cand_vals = np.zeros((N_MC, len(s_peak_cand)))
    for j, s in enumerate(s_peak_cand):
        d_s = np.array([np.interp(s, S_SMASH, D_MC_TABLE[k]) for k in range(N_MC)]) if False else (
            # Vectorized linear interpolation of D_MC_TABLE at scalar s
            D_MC_TABLE[:, np.searchsorted(S_SMASH, s) - 1] * (S_SMASH[np.searchsorted(S_SMASH, s)] - s) / (S_SMASH[np.searchsorted(S_SMASH, s)] - S_SMASH[np.searchsorted(S_SMASH, s) - 1])
            + D_MC_TABLE[:, np.searchsorted(S_SMASH, s)] * (s - S_SMASH[np.searchsorted(S_SMASH, s) - 1]) / (S_SMASH[np.searchsorted(S_SMASH, s)] - S_SMASH[np.searchsorted(S_SMASH, s) - 1])
            if s not in S_SMASH else D_MC_TABLE[:, int(np.where(S_SMASH == s)[0][0])]
        )
        cand_vals[:, j] = base_dict[s] + d_s * delta_dict[s]
    def draw_at(s):
        if s in S_SMASH:
            d_s = D_MC_TABLE[:, int(np.where(S_SMASH == s)[0][0])]
        else:
            idx = int(np.searchsorted(S_SMASH, s))
            w1 = (s - S_SMASH[idx-1]) / (S_SMASH[idx] - S_SMASH[idx-1])
            d_s = (1.0 - w1)*D_MC_TABLE[:, idx-1] + w1*D_MC_TABLE[:, idx]
        return base_dict[s] + d_s * delta_dict[s]
    v_lo = draw_at(s_lo)
    v_hi = draw_at(s_hi)
    p_draws = np.max(cand_vals, axis=1) - np.maximum(v_lo, v_hi)
    return float(np.mean(p_draws)), float(np.std(p_draws)), float(np.mean(p_draws > 0.0))

# --- TIER A.1: fRG Set I (arXiv:2308.15508 Fig. 10, Andronic / Fit I / Fit II) ---
print("\n  [TIER A] fRG Set I (arXiv:2308.15508 Fig. 10; ZERO assumed susceptibilities):")
s_grid_frg = [3.9, 4.77, 4.9, 5.1, 5.2, 5.5, 6.0, 7.2, 7.7]
s_cand_frg = [4.77, 4.9, 5.1, 5.2, 5.5, 6.0]
TIER_A_PEAKS = {}
for fo_nm, fo_dict in [("Andronic", FRG_GCE_ANDR), ("STAR Fit I", FRG_GCE_FIT1), ("STAR Fit II", FRG_GCE_FIT2)]:
    for cut in ["FXT", "COL"]:
        fo_v, sm_v, df_v, b_v, d_v, ub_v = {}, {}, {}, {}, {}, {}
        for s in s_grid_frg:
            r21 = float(np.interp(s, S_FRG, fo_dict['R21']))
            r32 = float(np.interp(s, S_FRG, fo_dict['R32']))
            r42 = float(np.interp(s, S_FRG, fo_dict['R42']))
            t1 = eval_cut_point(s, r21, r32, r42, cut)
            t1d = eval_cut_point(s, r21, r32, r42, cut, diff=True)
            Ds = float(np.interp(s, S_SMASH, D_GCE_ARR))
            fo_v[s] = t1['C42']; b_v[s] = t1['base']; d_v[s] = t1['delta']; ub_v[s] = t1['UB']
            sm_v[s] = t1['base'] + Ds * t1['delta']
            df_v[s] = t1d['C42']
        pk_fo = max(s_cand_frg, key=lambda x: fo_v[x])
        pk_sm = max(s_cand_frg, key=lambda x: sm_v[x])
        pk_df = max(s_cand_frg, key=lambda x: df_v[x])
        p_fo = fo_v[pk_fo] - max(fo_v[3.9], fo_v[7.7])
        p_sm = sm_v[pk_sm] - max(sm_v[3.9], sm_v[7.7])
        p_sm72 = sm_v[pk_sm] - max(sm_v[3.9], sm_v[7.2])
        p_df = df_v[pk_df] - max(df_v[3.9], df_v[7.7])
        mc_m, mc_sd, mc_pr = mc_prominence(s_grid_frg, b_v, d_v, s_cand_frg, 3.9, 7.7)
        TIER_A_PEAKS[(f"fRG SetI {fo_nm}", cut)] = (pk_sm, fo_v[pk_fo], sm_v[pk_sm], sm_v[pk_sm] - b_v[pk_sm], p_sm)
        print(f"    SetI {fo_nm:11s} [{cut}] | FO: pk=({pk_fo:.2f},{fo_v[pk_fo]:.3f}, P={p_fo:+.3f}) | SMASH D_GCE(s): pk=({pk_sm:.2f},{sm_v[pk_sm]:.3f}, v3.9={sm_v[3.9]:.3f}, v7.2={sm_v[7.2]:.3f}, v7.7={sm_v[7.7]:.3f}, P77={p_sm:+.3f} [MC:{mc_m:+.3f}+/-{mc_sd:.3f}, Pr>0={100*mc_pr:4.1f}%], P72={p_sm72:+.3f}) | Diff: pk=({pk_df:.2f},{df_v[pk_df]:.3f}, P={p_df:+.3f})")

# Verify key Reviewer Point 2 sign flips under energy-dependent D_GCE(s):
assert TIER_A_PEAKS[("fRG SetI Andronic", "COL")][4] < 0.0
assert TIER_A_PEAKS[("fRG SetI STAR Fit II", "FXT")][4] < 0.0
assert TIER_A_PEAKS[("fRG SetI Andronic", "FXT")][4] > 0.0
assert TIER_A_PEAKS[("fRG SetI STAR Fit I", "FXT")][4] > 0.0

# --- TIER A.2: 4D Constant-Entropy Lattice EoS (arXiv:2610.20806, directly evaluated) ---
print("\n  [TIER A] 4D-EoS (directly from arXiv:2610.20806 equations; ZERO assumed susceptibilities):")
s_4d_andr = [3.9, 4.5, 4.9, 5.2, 5.5, 5.78, 6.0, 6.1, 6.2, 6.5, 7.2, 7.7]
s_4d_vov  = [3.9, 4.5, 4.7, 4.75, 4.8, 4.9, 5.0, 5.2, 5.5, 6.0, 7.2, 7.7]
EOS4D_CACHE = {}
for fo_nm, fo_fn, s_arr in [("Andronic FO", andronic_fo, s_4d_andr), ("Vovchenko FO", vovchenko_fo, s_4d_vov)]:
    g = None; tab = {}
    for s in s_arr:
        T_s, _, _, r21, r32, r42, g = eval_4deos_s(s, fo_fn, g)
        tab[s] = (T_s, r21, r32, r42)
    EOS4D_CACHE[fo_nm] = tab
    s_cand = [x for x in s_arr if 4.5 <= x <= 6.5]
    for cut in ["FXT", "COL"]:
        fo_v, sm_v, df_v, b_v, d_v = {}, {}, {}, {}, {}
        for s in s_arr:
            T_s, r21, r32, r42 = tab[s]
            t1 = eval_cut_point(s, r21, r32, r42, cut, T_override=T_s)
            t1d = eval_cut_point(s, r21, r32, r42, cut, T_override=T_s, diff=True)
            Ds = float(np.interp(s, S_SMASH, D_GCE_ARR))
            fo_v[s] = t1['C42']; b_v[s] = t1['base']; d_v[s] = t1['delta']
            sm_v[s] = t1['base'] + Ds * t1['delta']; df_v[s] = t1d['C42']
        pk_fo = max(s_cand, key=lambda x: fo_v[x])
        pk_sm = max(s_cand, key=lambda x: sm_v[x])
        pk_df = max(s_cand, key=lambda x: df_v[x])
        p_fo = fo_v[pk_fo] - max(fo_v[3.9], fo_v[7.7])
        p_sm = sm_v[pk_sm] - max(sm_v[3.9], sm_v[7.7])
        p_sm72 = sm_v[pk_sm] - max(sm_v[3.9], sm_v[7.2])
        p_df = df_v[pk_df] - max(df_v[3.9], df_v[7.7])
        mc_m, mc_sd, mc_pr = mc_prominence(s_arr, b_v, d_v, s_cand, 3.9, 7.7)
        _, r21p, r32p, r42p = tab[pk_sm]
        TIER_A_PEAKS[(f"4D-EoS {fo_nm}", cut)] = (pk_sm, fo_v[pk_fo], sm_v[pk_sm], sm_v[pk_sm] - b_v[pk_sm], p_sm)
        print(f"    4D-EoS {fo_nm:12s} [{cut}] | pk={pk_sm:.2f} GeV (R21={r21p:.3f},R32={r32p:.3f},R42={r42p:.2f}) | FO={fo_v[pk_fo]:.3f} (P={p_fo:+.3f}) | SMASH={sm_v[pk_sm]:.3f} (v3.9={sm_v[3.9]:.3f}, v7.7={sm_v[7.7]:.3f}, P77={p_sm:+.3f} [MC:{mc_m:+.3f}+/-{mc_sd:.3f}, Pr>0={100*mc_pr:4.1f}%], P72={p_sm72:+.3f}) | Diff={df_v[pk_df]:.3f} (P={p_df:+.3f})")
        if fo_nm == "Andronic FO":
            # Also report direct value at the GCE R42 peak s = 5.78 GeV
            print(f"      -> at GCE R42 peak 5.78 GeV (R21={tab[5.78][1]:.3f},R32={tab[5.78][2]:.3f},R42={tab[5.78][3]:.2f}): FO={fo_v[5.78]:.3f}, SMASH={sm_v[5.78]:.3f}")

# --- TIER A.3: DSE-QCD strictly within published nBT3 u <= 4.0 ---
print("\n  [TIER A] DSE-QCD (2504.05099 nBT3 + 2603.09336/2504.05099 R42, strictly u <= 4.0):")
# Lower FO (4.8 - 7.7 GeV, ALL u <= 4.0)
for cut in ["FXT", "COL"]:
    fo_v, sm_v, df_v, b_v = {}, {}, {}, {}
    for s, r42 in zip(DSE_R42_LOWER_S, DSE_R42_LOWER_V):
        T_s, muB_s = dse_fo(s, "lower")
        r21, r32, _ = dse_r21_r32_r42(T_s*1e3, muB_s*1e3)
        t1 = eval_cut_point(s, r21, r32, r42, cut, T_override=T_s)
        t1d = eval_cut_point(s, r21, r32, r42, cut, T_override=T_s, diff=True)
        Ds = float(np.interp(s, S_SMASH, D_GCE_ARR))
        fo_v[s] = t1['C42']; sm_v[s] = t1['base'] + Ds * t1['delta']; df_v[s] = t1d['C42']; b_v[s] = t1['base']
    TIER_A_PEAKS[("DSE Lower FO", cut)] = (5.58, fo_v[5.58], sm_v[5.58], sm_v[5.58] - b_v[5.58], sm_v[5.58] - max(sm_v[4.8], sm_v[7.7]))
    # Verify absence of any local maximum over 4.8..6.5 GeV (both FO and SMASH stay strictly below 7.7 GeV; SMASH is strictly monotonic throughout)
    assert all(sm_v[DSE_R42_LOWER_S[i]] <= sm_v[DSE_R42_LOWER_S[i+1]] for i in range(len(DSE_R42_LOWER_S)-1))
    assert max(fo_v[x] for x in DSE_R42_LOWER_S[:-1]) < fo_v[7.7]
    print(f"    DSE Lower FO [{cut}] (4.8->5.58->7.7 GeV, no peak): FO {fo_v[4.8]:.3f}->{fo_v[5.58]:.3f}->{fo_v[7.7]:.3f} | SMASH {sm_v[4.8]:.3f}->{sm_v[5.58]:.3f}->{sm_v[7.7]:.3f} (strictly monotonic) | Diff {df_v[4.8]:.3f}->{df_v[5.58]:.3f}->{df_v[7.7]:.3f}")

# Upper FO (s >= 5.2 GeV Tier A; peak 4.79 GeV Tier B bracket below)
DSE_UP_77 = {}
for cut in ["FXT", "COL"]:
    pts_str = []
    for s, r42 in zip(DSE_R42_UPPER_S[1:], DSE_R42_UPPER_V[1:]):
        T_s, muB_s = dse_fo(s, "upper")
        r21, r32, _ = dse_r21_r32_r42(T_s*1e3, muB_s*1e3)
        t1 = eval_cut_point(s, r21, r32, r42, cut, T_override=T_s)
        Ds = float(np.interp(s, S_SMASH, D_GCE_ARR))
        sm_c = t1['base'] + Ds * t1['delta']
        if s in (5.2, 6.0, 7.7):
            pts_str.append(f"{s:.1f}:FO={t1['C42']:.3f}/SM={sm_c:.3f}")
        if s == 7.7: DSE_UP_77[cut] = (t1['C42'], sm_c)
    print(f"    DSE Upper FO [{cut}] (Tier A s>=5.2 GeV, u<=4.0): " + ", ".join(pts_str))

# Andronic FO (2504.05099 Fig. 16 R42-Frz.pdf, s >= 6.0 GeV Tier A; peak 5.28 GeV Tier B bracket below)
DSE_ANDR_77 = {}
for cut in ["FXT", "COL"]:
    pts_str = []
    for s, r42 in [(6.0, 2.087), (7.2, -0.577), (7.7, -0.629)]:
        T_s, muB_s = andronic_fo(s)
        r21, r32, _ = dse_r21_r32_r42(T_s*1e3, muB_s*1e3)
        t1 = eval_cut_point(s, r21, r32, r42, cut, T_override=T_s)
        Ds = float(np.interp(s, S_SMASH, D_GCE_ARR))
        sm_c = t1['base'] + Ds * t1['delta']
        pts_str.append(f"{s:.1f}:FO={t1['C42']:.3f}/SM={sm_c:.3f}")
        if s == 7.7: DSE_ANDR_77[cut] = (t1['C42'], sm_c)
    print(f"    DSE Andr  FO [{cut}] (Tier A s>=6.0 GeV, u<=4.0): " + ", ".join(pts_str))

# --- TIER B: EXPLICITLY LABELED PARAMETRIC R21 ASSUMPTIONS & SENSITIVITY BRACKETS ---
print("\n  [TIER B: EXPLICIT PARAMETRIC R21 ASSUMPTION + BRACKET] fRG Sets II/III & DSE u>4.0 Peaks:")
# 1. fRG Set II (604 MeV) & Set III (704 MeV, CEP-location proxy for 2603.13455 n_S=0)
#    SAM-1.0 inverted R32, R42 from arXiv:2308.15508 Fig. 12 + ASSUMED R21 = 1 + c21*(R32 - 1), c21 = 0.34 [0.25, 0.45]
SET23_SUMMARY = {}
for set_nm in ["Set II", "Set III"]:
    for cut in ["FXT", "COL"]:
        res_c = {}
        for c21 in [0.25, 0.34, 0.45]:
            fo_v, sm_v, b_v = {}, {}, {}
            for i, s in enumerate(S_SET23):
                a = max(0.0, 0.33 * (1.0 - s / 11.9)); b = 1.0 - a
                r32_ce = FRG_SET23_CE[set_nm]['R32'][i]
                r42_ce = FRG_SET23_CE[set_nm]['R42'][i]
                r32 = r32_ce / (1.0 - 2.0*a)
                r42 = (r42_ce + 3.0*a*b*r32**2) / (1.0 - 3.0*a*b)
                r21 = 1.0 + c21 * (r32 - 1.0)
                t1 = eval_cut_point(s, r21, r32, r42, cut)
                Ds = float(np.interp(s, S_SMASH, D_GCE_ARR))
                fo_v[s] = t1['C42']; sm_v[s] = t1['base'] + Ds * t1['delta']; b_v[s] = t1['base']
            cands = [4.77, 4.9, 5.0, 5.2, 5.5, 6.0]
            pk_fo = max(cands, key=lambda x: fo_v[x])
            pk_sm = max(cands, key=lambda x: sm_v[x])
            res_c[c21] = (pk_fo, fo_v[pk_fo], fo_v[pk_fo] - max(fo_v[3.9], fo_v[7.7]),
                          pk_sm, sm_v[pk_sm], sm_v[pk_sm] - max(sm_v[3.9], sm_v[7.7]),
                          sm_v[pk_sm] - b_v[pk_sm])
        SET23_SUMMARY[(set_nm, cut)] = res_c
        lo, mid, hi = res_c[0.25], res_c[0.34], res_c[0.45]
        print(f"    fRG {set_nm:7s} [{cut}] (ASSUMED c21=0.34 [0.25..0.45]): FO pk={mid[0]:.2f} GeV: {mid[1]:.3f} [{lo[1]:.3f}..{hi[1]:.3f}] (P={mid[2]:+.3f} [{lo[2]:+.3f}..{hi[2]:+.3f}]) | SMASH pk={mid[3]:.2f} GeV: {mid[4]:.3f} [{lo[4]:.3f}..{hi[4]:.3f}] (P={mid[5]:+.3f} [{lo[5]:+.3f}..{hi[5]:+.3f}])")

# Also check Fig. 11 GCE R42 alternative at peak for Set II (41.93 at 4.77) and Set III (4.51 at 5.08) with c21=0.34
for nm, s_p, r32_ce_p, r42_fig11 in [("Set II  (Fig11 R42=41.93)", 4.77, 3.4798, 41.93),
                                     ("Set III (Fig11 R42= 4.51)", 5.08, 1.2930,  4.51)]:
    a = 0.33 * (1.0 - s_p / 11.9)
    r32_g = r32_ce_p / (1.0 - 2.0*a)
    r21_g = 1.0 + 0.34 * (r32_g - 1.0)
    Ds = float(np.interp(s_p, S_SMASH, D_GCE_ARR))
    tf = eval_cut_point(s_p, r21_g, r32_g, r42_fig11, "FXT")
    tc = eval_cut_point(s_p, r21_g, r32_g, r42_fig11, "COL")
    print(f"    {nm} [c21=0.34, R21={r21_g:.2f}, R32={r32_g:.2f}]: FXT FO={tf['C42']:.3f}/SM={tf['base']+Ds*tf['delta']:.3f} | COL FO={tc['C42']:.3f}/SM={tc['base']+Ds*tc['delta']:.3f}")

# 2. DSE Upper FO peak (4.79 GeV, u=4.24 > 4.0) & Andronic FO peak (5.28 GeV, u=4.36 > 4.0)
for nm, s_p, T_p, r42_p, brk, ref77 in [
    ("DSE Upper FO peak (4.79, pub R42=4.26)", 4.79, 0.1195, 4.261, [(1.20, 1.35), (1.30, 1.60), (1.45, 1.90)], DSE_UP_77),
    ("DSE Andr  FO peak (5.28, pub R42=5.45)", 5.283, andronic_fo(5.283)[0], 5.447, [(1.20, 1.35), (1.35, 1.80), (1.50, 2.25)], DSE_ANDR_77),
]:
    Ds = float(np.interp(s_p, S_SMASH, D_GCE_ARR))
    for cut in ["FXT", "COL"]:
        fo_b, sm_b = [], []
        for r21_a, r32_a in brk:
            t1 = eval_cut_point(s_p, r21_a, r32_a, r42_p, cut, T_override=T_p)
            fo_b.append(t1['C42']); sm_b.append(t1['base'] + Ds * t1['delta'])
        print(f"    {nm} [{cut}] ASSUMED R21 in [{brk[0][0]:.2f},{brk[-1][0]:.2f}]: FO={fo_b[0]:.3f}..{fo_b[-1]:.3f}, SMASH={sm_b[0]:.3f}..{sm_b[-1]:.3f} (vs 7.7 GeV SMASH={ref77[cut][1]:.3f})")

# --- Inhomogeneous mu_B(eta_s) hypersurface robustness test at 4.9 GeV ---
def inhom_sam3(w, f_acc, qp, R21_a, R32_a, R42_a):
    p = qp * f_acc; c1 = p; c2 = p*(1-p); c3 = c2*(1-2*p); c4 = c2*(1-6*c2)
    kB2 = R21_a; kB3 = R32_a*R21_a; kB4 = R42_a*R21_a
    KB2 = float(np.sum(w*kB2)); KB3 = float(np.sum(w*kB3)); KB4 = float(np.sum(w*kB4))
    k20 = float(np.sum(w*(c1**2*kB2 + c2)))
    k40 = float(np.sum(w*(c1**4*kB4 + 6*c1**2*c2*kB3 + (4*c1*c3+3*c2**2)*kB2 + c4)))
    k11 = float(np.sum(w*c1*kB2)); k12 = float(np.sum(w*c1*kB3)); k13 = float(np.sum(w*c1*kB4))
    k21 = float(np.sum(w*(c1**2*kB3 + c2*kB2))); k22 = float(np.sum(w*(c1**2*kB4 + c2*kB3)))
    k31 = float(np.sum(w*(c1**3*kB4 + 3*c1*c2*kB3 + c3*kB2)))
    K2 = k20 - k11**2/KB2
    K4 = (k40 + (1/KB2**4)*(k11**2*(-6*KB3*(KB2*k21 - 2*k11*k12) + KB4*k11**2)
          - KB2*(4*KB2*k11*(KB2*k31 - 3*k12*k21) + 6*k11**2*(2*k12**2 - KB2*k22)
          + 3*KB2**2*k21**2 + 4*k11**3*k13)) - 3*KB3**2*k11**4/KB2**5)
    return K4 / K2

f49_fxt, _, _ = cooper_frye_pacc(T49, 0.40, -0.5, 0.0, 0.4, 2.0)
f49_col, _, _ = cooper_frye_pacc(T49, 0.40, -0.5, 0.5, 0.4, 2.0)
print("\n  Inhomogeneous mu_B(eta_s) hypersurface robustness at 4.9 GeV (fRG Set I Andronic, FO):")
for dmu in [0.0, +0.06, +0.10]:
    s_eff = np.clip((1.3075 / (muB49 + dmu*(ETA_GRID/em49)**2) - 1.0)/0.288, 3.0, 11.5)
    R21e = np.interp(s_eff, S_FRG, FRG_GCE_ANDR['R21'])
    R32e = np.interp(s_eff, S_FRG, FRG_GCE_ANDR['R32'])
    R42e = np.interp(s_eff, S_FRG, FRG_GCE_ANDR['R42'])
    print(f"    dmu={dmu*1e3:+4.0f} MeV: FXT={inhom_sam3(w49, f49_fxt, 0.370, R21e, R32e, R42e):.3f}, COL={inhom_sam3(w49, f49_col, 0.370, R21e, R32e, R42e):.3f}")

# ==============================================================================
# CHECK 10: AUDITED SENSITIVITY BUDGET (TIER A + LABELED TIER B CEP SCAN)
# ==============================================================================
print("\n" + "=" * 84)
print("CHECK 10: AUDITED SENSITIVITY BUDGET (TOTAL C4/C2 & CRITICAL EXCESS)")
print("=" * 84)
def eval_sens_49(cut, r21=1.702, r32=3.089, r42=17.505, qp=0.370, em_sc=1.0, shape="boxcar", D=D49_GCE, sharp=False):
    ylo, yhi = (-0.5, 0.0) if cut == "FXT" else (-0.5, 0.5)
    fa, p_pT, _ = cooper_frye_pacc(T49, 0.40, ylo, yhi, 0.4, 2.0)
    pb, fb, m2, m3, m4, _, _ = profile_moments(baryon_weight(em49*em_sc, shape), fa, qp)
    if sharp:
        aV = fb/p_pT; eps = qp*p_pT
        pb, m2, m3, m4 = aV*eps, aV*(1-aV)*eps**2, aV*(1-aV)*(1-2*aV)*eps**3, aV*(1-aV)*(1-3*aV*(1-aV))*eps**4
    t1 = theorem1_cumulants(pb, m2, m3, m4, r21, r32, r42)
    return t1['base'] + D*t1['delta'], D*t1['delta']

for cut in ["FXT", "COL"]:
    ref, ref_d = eval_sens_49(cut)
    # Tier A full EoS/FO envelope across all Tier A models at their own SMASH peaks
    ta_c42 = [TIER_A_PEAKS[(m, cut)][2] for m in ["fRG SetI Andronic", "fRG SetI STAR Fit I", "fRG SetI STAR Fit II", "4D-EoS Andronic FO", "4D-EoS Vovchenko FO", "DSE Lower FO"]]
    ta_exc = [TIER_A_PEAKS[(m, cut)][3] for m in ["fRG SetI Andronic", "fRG SetI STAR Fit I", "fRG SetI STAR Fit II", "4D-EoS Andronic FO", "4D-EoS Vovchenko FO", "DSE Lower FO"]]
    eos_lo = (min(ta_c42), min(ta_exc))
    eos_hi = (max(ta_c42), max(ta_exc))
    # Tier A Freeze-out span (fRG Set I Fit I peak vs Fit II peak)
    fo_hi  = (TIER_A_PEAKS[("fRG SetI STAR Fit I", cut)][2], TIER_A_PEAKS[("fRG SetI STAR Fit I", cut)][3])
    fo_lo  = (TIER_A_PEAKS[("fRG SetI STAR Fit II", cut)][2], TIER_A_PEAKS[("fRG SetI STAR Fit II", cut)][3])
    # Tier B CEP scan (Set II <-> Set III, c21=0.34, SMASH peak & critical excess at own peak)
    cep_hi = (SET23_SUMMARY[("Set II", cut)][0.34][4], SET23_SUMMARY[("Set II", cut)][0.34][6])
    cep_lo = (SET23_SUMMARY[("Set III", cut)][0.34][4], SET23_SUMMARY[("Set III", cut)][0.34][6])
    print(f"  [{cut}] Baseline (fRG Set I Andronic, 4.9 GeV, D_GCE(4.9)={D49_GCE:.3f}): C4/C2={ref:.3f}, excess={ref_d:+.3f}")
    items = [
        ("[Tier B] CEP 604<->704 (c21=0.34)", cep_hi, cep_lo),
        ("[Tier A] All Tier A EoS/FO envelope", eos_hi, eos_lo),
        ("[Tier A] Freeze-out (FitI<->FitII)", fo_hi,  fo_lo),
        ("[Tier A] Proton q_p (0.350<->0.444)", eval_sens_49(cut, qp=0.444), eval_sens_49(cut, qp=0.350)),
        ("[Tier A] Width eta_max +/-15%",       eval_sens_49(cut, em_sc=1.15), eval_sens_49(cut, em_sc=0.85)),
        ("[Tier A] Profile (2G <-> Gauss)",     eval_sens_49(cut, shape="double_gauss"), eval_sens_49(cut, shape="gaussian")),
        ("[Tier A] Afterburner (D=1 <-> 0.50)", eval_sens_49(cut, D=1.00), eval_sens_49(cut, D=0.50)),
        ("[Tier A] Thermal smear (Sharp<->CF)", eval_sens_49(cut, sharp=True), (ref, ref_d)),
    ]
    for nm, a, b in items:
        print(f"    {nm:36s} | C4/C2: [{min(a[0],b[0]):.3f}, {max(a[0],b[0]):.3f}] (span {abs(a[0]-b[0]):.3f}) | excess: [{min(a[1],b[1]):+.3f}, {max(a[1],b[1]):+.3f}] (span {abs(a[1]-b[1]):.3f})")

# ==============================================================================
# CHECK 11: ACCEPTANCE OPTIMIZATION & EXACT 2-BODY CANCELLATION ZERO p_*
# ==============================================================================
print("\n" + "=" * 84)
print("CHECK 11: ACCEPTANCE OPTIMIZATION & EXACT 2-BODY CANCELLATION ZERO p_*")
print("=" * 84)
p_star = 0.5 * (1.0 - 1.0 / math.sqrt(5.0))
assert abs(1.0 - 5.0 * p_star * (1.0 - p_star)) < 1e-15
print(f"  Exact 2-body cancellation zero: p_* = (1 - 1/sqrt(5))/2 = {p_star:.6f} (1 - 5 p_* q_* = {1 - 5*p_star*(1-p_star):.2e})")

for lbl, ylo, yhi, ptlo, pthi, qp in [
    ("FXT -0.3<y<0, pT>0.4",        -0.3, 0.0, 0.4, 2.0, 0.370),
    ("FXT -0.5<y<0, pT>0.4 [STAR]", -0.5, 0.0, 0.4, 2.0, 0.370),
    ("FXT -0.7<y<0, pT>0.4 [OPT]",  -0.7, 0.0, 0.4, 2.0, 0.370),
    ("FXT -0.5<y<0, pT>0.2",        -0.5, 0.0, 0.2, 2.0, 0.370),
    ("FXT -0.5<y<0, p+d+t+He",      -0.5, 0.0, 0.4, 2.0, 0.405),
    ("Col |y|<0.35, pT>0.4 [OPT]",  -0.35,0.35,0.4, 2.0, 0.370),
    ("Col |y|<0.5,  pT>0.4 [STAR]", -0.5, 0.5, 0.4, 2.0, 0.370),
    ("Col |y|<0.7,  pT>0.4",        -0.7, 0.7, 0.4, 2.0, 0.370),
    ("Col |y|<0.9,  pT>0.4",        -0.9, 0.9, 0.4, 2.0, 0.370),
]:
    fa, _, _ = cooper_frye_pacc(T49, 0.40, ylo, yhi, ptlo, pthi)
    pb, _, m2, m3, m4, _, _ = profile_moments(w49, fa, qp)
    t1 = theorem1_cumulants(pb, m2, m3, m4, r21_49, r32_49, r42_49)
    print(f"  {lbl:30s} | pbar={pb:.3f} | base={t1['base']:+.3f} | FO={t1['C42']:+.3f} | excess={t1['delta']:+.3f} | SMASH={t1['base']+D49_GCE*t1['delta']:+.3f}")

elapsed = time.time() - t_start
print("\n" + "=" * 84)
print(f"ALL 11 VERIFICATION CHECKS PASSED SUCCESSFULLY in {elapsed:.2f} s.")
print("=" * 84)
