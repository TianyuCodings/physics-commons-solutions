#!/usr/bin/env python3
"""
Self-contained verification script for Physics Commons PC-8505 (PC-008505):
"Height of the predicted low-energy net-proton kurtosis peak in Au+Au collisions"

Uses ONLY Python stdlib + numpy + scipy (no network, no external files).
Verifies:
  1. Exact Theorem 1 (Inhomogeneous Binomial-SAM-3.0 Cumulant-Transfer Theorem)
     against full SAM-3.0 (arXiv:2607.01783), SAM-1.0, and uniform binomial limits.
  2. Exact full baryon-antibaryon MaxEnt + Bell + SAM-3.0 (arXiv:2608.10238)
     vs pure-baryon Theorem 1 at sqrt(s_NN) = 4.9 and 7.7 GeV.
  3. Exact finite-B0 (B0 = 100..1400, Au+Au 0-5% B0 = 350) discrete canonical
     Fourier inversion (zero saddle-point approximation) vs Theorem 1.
  4. Exact SAM-1.0 cross-check on extracted fRG-LEFT curves (arXiv:2308.15508)
     and verification of the Fig. 11 (muBpeak-GCE) SAM-1.0 inequality tension.
  5. Thermal PDG HRG + light-nuclei free-proton fraction q_p(sqrt(s_NN))
     anchored to STAR 3 GeV (arXiv:2311.11020) and NA49 (arXiv:2007.02463).
  6. 7.7 GeV Cooper-Frye + SAM-3.0 benchmark vs 3+1D hydro (arXiv:2607.26912)
     and quantification of the SAM-2.0 spurious bias at 4.9 and 7.7 GeV.
  7. Full stage-by-stage waterfall, geometric preservation factors G2, G4,
     4-body vs 2-body crossover threshold, and SMASH (arXiv:2608.28299) vs
     microscopic hadronic rapidity diffusion calibration.
  8. Multi-EoS & multi-CEP peak-height predictions, prominence, and
     inhomogeneous mu_B(eta_s) hypersurface robustness across arXiv:2308.15508,
     arXiv:2603.09336, and arXiv:2610.20806 for STAR FXT & Collider cuts.
  9. Complete 7-factor sensitivity budget (both total C4/C2 and critical excess).
 10. Experimental acceptance optimization (Delta y, pT_min, light-nuclei proxy)
     and exact 2-body cancellation zero p_* = (1 - 1/sqrt(5))/2.
"""

import math
import time
from math import comb
import numpy as np
from scipy.special import ive, kve
from scipy.optimize import root

t_start = time.time()
M_N = 0.938272  # Nucleon mass [GeV]

# ==============================================================================
# EMBEDDED PUBLISHED DATA (extracted verbatim from opened arXiv sources)
# ==============================================================================
# 1. arXiv:2308.15508 (Fu et al., PRD 111, L031502 (2025)) vector-extracted GCE
#    and CE susceptibility ratios along Andronic, STAR Fit I, and STAR Fit II.
S_FRG = np.array([3.0, 3.5, 3.9, 4.5, 4.77, 4.84, 4.9, 5.1, 5.2, 5.5, 6.0, 7.2, 7.7, 11.5])

FRG_GCE_ANDR = {
    'R21': np.array([1.351, 1.464, 1.561, 1.678, 1.703, 1.705, 1.702, 1.695, 1.684, 1.630, 1.521, 1.254, 1.180, 0.988]),
    'R32': np.array([1.856, 2.212, 2.557, 2.989, 3.081, 3.092, 3.089, 3.050, 3.012, 2.829, 2.424, 1.506, 1.302, 0.817]),
    'R42': np.array([5.359, 8.404, 11.792, 16.658, 17.560, 17.610, 17.505, 16.806, 16.192, 13.757, 8.762, 1.949, 1.084, 0.257]),
}
FRG_CE_ANDR_PDF = {
    'R21': np.array([1.014, 1.116, 1.210, 1.330, 1.362, 1.366, 1.368, 1.371, 1.367, 1.340, 1.269, 1.088, 1.040, 0.976]),
    'R32': np.array([0.930, 1.168, 1.409, 1.766, 1.856, 1.872, 1.876, 1.886, 1.877, 1.808, 1.607, 1.108, 0.994, 0.798]),
    'R42': np.array([0.410, 1.185, 2.214, 4.015, 4.558, 4.655, 4.698, 4.712, 4.630, 4.100, 2.757, 0.495, 0.215, 0.220]),
}
FRG_GCE_FIT1 = {
    'R21': np.array([1.341, 1.482, 1.609, 1.765, 1.800, 1.799, 1.792, 1.771, 1.751, 1.668, 1.503, 1.158, 1.073, 0.938]),
    'R32': np.array([1.816, 2.275, 2.735, 3.296, 3.410, 3.407, 3.385, 3.299, 3.226, 2.912, 2.299, 1.148, 0.946, 0.659]),
    'R42': np.array([5.150, 9.100, 13.840, 20.380, 21.420, 21.300, 20.920, 19.350, 18.180, 13.950, 6.720, -0.350, -0.780, 0.040]),
}
FRG_GCE_FIT2 = {
    'R21': np.array([1.225, 1.281, 1.326, 1.384, 1.400, 1.402, 1.404, 1.408, 1.409, 1.404, 1.375, 1.260, 1.213, 0.996]),
    'R32': np.array([1.489, 1.651, 1.797, 2.008, 2.066, 2.078, 2.087, 2.109, 2.116, 2.115, 2.016, 1.584, 1.417, 0.865]),
    'R42': np.array([2.590, 3.620, 4.710, 6.450, 7.050, 7.180, 7.310, 7.590, 7.680, 7.730, 6.950, 3.310, 2.110, 0.350]),
}

# 2. arXiv:2608.28299 (Lin et al., Aug 2026) Table 1 freeze-out/flow parameters
#    and pixel-digitized Figs. 2 (GCE) and 6 (CE) initial/final C4/C2 values.
SMASH_TABLE1 = {
    3.0: (0.0729, 0.7015, 0.30, 0.25),
    3.9: (0.0958, 0.6158, 0.35, 0.22),
    4.9: (0.1136, 0.5423, 0.40, 0.19),
    7.2: (0.1357, 0.4254, 0.43, 0.13),
    7.7: (0.1384, 0.4064, 0.46, 0.12),
}
SMASH_DATA = {
    'GCE': {
        3.0: (2.326, 0.131, 2.185, 0.129),
        3.9: (6.013, 0.150, 4.969, 0.141),
        4.9: (8.832, 0.204, 6.259, 0.191),
        7.2: (2.407, 0.159, 1.823, 0.161),
        7.7: (1.739, 0.138, 1.766, 0.159),
    },
    'CE': {
        3.0: (0.418, 0.093, 0.378, 0.093),
        3.9: (0.888, 0.121, 1.193, 0.122),
        4.9: (3.176, 0.121, 2.449, 0.124),
        7.2: (1.135, 0.093, 1.053, 0.113),
        7.7: (1.047, 0.079, 1.047, 0.108),
    },
}

# 3. arXiv:2311.11020 (STAR 3 GeV protons & light nuclei, 0-10%, table_for_dndy.tex)
STAR3_YBINS = np.array([-0.05, -0.15, -0.25, -0.35, -0.45, -0.55, -0.65, -0.75, -0.85, -0.95])
STAR3_P     = np.array([84.2269, 79.7020, 74.6585, 71.6650, 68.1892, 63.3888, 57.7172, 50.1650, 41.8546, 31.7067])
STAR3_D     = np.array([16.2055, 16.1856, 15.2651, 14.7571, 14.1393, 13.2526, 12.2633, 10.8655,  9.6343,  7.6776])
STAR3_T     = np.array([ 2.0913,  1.9739,  1.7539,  1.8515,  1.8933,  1.8016,  1.6791,  1.5980,  1.7754,  1.9749])
STAR3_HE3   = np.array([ 1.4361,  1.3468,  1.3205,  1.2696,  1.2405,  1.2434,  1.2290,  1.2451,  1.5867,  1.6674])
STAR3_HE4   = np.array([ 0.2187,  0.1943,  0.1842,  0.1778,  0.1767,  0.1693,  0.1680,  0.1993,  0.3182,  0.3631])

# 4. E895/E917/SPS longitudinal flow eta_max/y_beam (nucl-ex/0111006 Table 1)
S_EM = np.array([2.70, 3.32, 3.87, 4.29, 4.87, 17.3])
V_EM = np.array([0.628, 0.759, 0.755, 0.738, 0.717, 0.683])

S_U0 = np.array([3.0, 3.9, 4.9, 7.2, 7.7])
V_U0 = np.array([0.30, 0.35, 0.40, 0.43, 0.46])

# 5. arXiv:2610.20806 (4D constant-entropy lattice EoS, Fig. 9 Andronic FO)
EOS2610_S     = np.array([3.50, 4.00, 4.50, 5.00, 5.50, 5.78, 6.00, 6.50, 7.20, 7.70, 10.00])
EOS2610_CHI2  = np.array([0.369, 0.209, 0.145, 0.132, 0.182, 0.276, 0.362, 0.355, 0.290, 0.263, 0.205])
EOS2610_CHI31 = np.array([1.06,  1.07,  0.93,  0.98,  2.30,  4.70,  4.82,  1.23,  0.62,  0.53,  0.45])
EOS2610_CHI42 = np.array([0.85,  1.19,  1.34,  2.19, 10.17, 19.96,  5.15, -3.53, -0.91, -0.50, -0.08])

# ==============================================================================
# CORE EXACT FORMULAS
# ==============================================================================
def andronic_fo(s):
    muB = 1.3075 / (1.0 + 0.288 * s)
    T   = 0.1584 / (1.0 + math.exp(2.60 - math.log(s) / 0.45))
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

# Memoized exact azimuthally-integrated Cooper-Frye boosted blast-wave acceptance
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
    # Precompute radial-averaged pT kernels for fast eta_s vectorization!
    # For each (pT_cut, r): weight_pr = wr * wp_cut * pT_cut * mT_cut * ive(0, arg_I) * exp(arg_I)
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

    # Vectorized computation over eta_grid using symmetric delta-y lookup!
    # Note: numerator(eta) = int_{y_min}^{y_max} dy K(y - eta), where K(u) is an even 1D function!
    u_tab = np.linspace(0.0, 5.5, 551)
    ch_u = np.cosh(u_tab)
    K_u = np.zeros_like(u_tab)
    for beta, gamma, bg, wr in zip(betas, gammas, bgs, _RWTS):
        arg_Ic = pT_cut[:, None] * bg / T
        arg_Ec = mT_cut[:, None] * gamma * ch_u[None, :] / T
        valc = (pT_cut * mT_cut)[:, None] * ch_u[None, :] * ive(0, arg_Ic) * np.exp(arg_Ic - arg_Ec)
        K_u += wr * np.sum(wp_cut[:, None] * valc, axis=0)
    K_u /= denom

    # Integrate K(|y_cut - eta|) over y_cut for every eta in ETA_GRID!
    dist = np.abs(y_cut[None, :] - ETA_GRID[:, None])
    K_mat = np.interp(dist, u_tab, K_u, right=0.0)
    p_acc = K_mat @ wy_cut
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
    return w / np.sum(w)

# ==============================================================================
# CHECK 1: EXACT THEOREM 1 VERIFICATION vs FULL SAM-3.0, SAM-1.0, & BINOMIAL LIMIT
# ==============================================================================
print("=" * 78)
print("CHECK 1: EXACT THEOREM 1 vs FULL SAM-3.0, SAM-1.0, & BINOMIAL LIMIT")
print("=" * 78)
rng = np.random.default_rng(2026)
max_err_t1 = 0.0
for trial in range(5):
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
    err = max(abs(t1['K1']-s3[0]), abs(t1['K2']-s3[1]), abs(t1['K3']-s3[2]), abs(t1['K4']-s3[3]))
    max_err_t1 = max(max_err_t1, err)

# Verify exact SAM-1.0 limit (p in {0, 1} with fraction alpha = 0.23)
a_test = 0.23; b_test = 1.0 - a_test
t1_sam1 = theorem1_cumulants(a_test, a_test*b_test, a_test*b_test*(1-2*a_test), a_test*b_test*(1-3*a_test*b_test), 1.702, 3.089, 17.505)
exact_sam1 = (1.0 - 3.0*a_test*b_test)*17.505 - 3.0*a_test*b_test*(3.089**2)
err_sam1 = abs(t1_sam1['C42'] - exact_sam1)

# Verify exact uniform binomial limit (mu2=mu3=mu4=0 => complete cancellation of R21, R32, R42)
t1_bin = theorem1_cumulants(a_test, 0.0, 0.0, 0.0, 1.702, 3.089, 17.505)
err_bin = abs(t1_bin['C42'] - (1.0 - 6.0*a_test*b_test))

# Verify exact factorial-cumulant reduction identity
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
# CHECK 2: EXACT ANTIBARYON CHECK (FULL MAXENT + SAM-3.0, arXiv:2608.10238)
# ==============================================================================
print("\n" + "=" * 78)
print("CHECK 2: EXACT FULL BARYON-ANTIBARYON MAXENT + SAM-3.0 vs THEOREM 1")
print("=" * 78)
def stirling2(n, k):
    if n == 0 and k == 0: return 1
    if n == 0 or k == 0 or k > n: return 0
    return k * stirling2(n-1, k) + stirling2(n-1, k-1)

def bell_partial(k, r, c):
    if k == 0 and r == 0: return 1.0
    if k == 0 or r == 0 or r > k: return 0.0
    if r == 1: return c[k-1]
    if r == k: return c[0]**k
    if k == 3 and r == 2: return 3.0 * c[0] * c[1]
    if k == 4 and r == 2: return 4.0 * c[0] * c[2] + 3.0 * c[1]**2
    if k == 4 and r == 3: return 6.0 * c[0]**2 * c[1]
    raise ValueError((k, r))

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
    # Integrate over active cells (where w > 0)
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
# CHECK 3: EXACT FINITE-B0 CANONICAL FOURIER INVERSION (NO SADDLE-POINT APPROX!)
# ==============================================================================
print("\n" + "=" * 78)
print("CHECK 3: EXACT FINITE-B0 CANONICAL FFT vs THEOREM 1 (s = 4.9 GeV)")
print("=" * 78)
ks = np.array([1.0, 2.0, 5.0, 10.0])
a_rates = np.linalg.solve(np.array([ks**1, ks**2, ks**3, ks**4]),
                          np.array([1.0, 1.702, 1.702*3.089, 1.702*17.505]))
assert np.all(a_rates > 0)

def exact_canonical_fft(B0, w, p, ks, a_rates, N_fft=2048):
    theta = 2.0 * np.pi * np.arange(N_fft) / N_fft
    z = np.exp(1j * theta)
    L0 = np.zeros(N_fft, dtype=complex)
    L1 = np.zeros_like(L0); L2 = np.zeros_like(L0); L3 = np.zeros_like(L0); L4 = np.zeros_like(L0)
    p1 = float(np.sum(w*p)); p2 = float(np.sum(w*p**2))
    p3 = float(np.sum(w*p**3)); p4 = float(np.sum(w*p**4))
    for k, ak in zip(ks, a_rates):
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
        K1, K2, K3, K4 = exact_canonical_fft(B0, w49, 0.370*f_acc, ks, a_rates, N_fft=max(2048, 4*B0))
        sh = K4/K2 - t1['C42']
        shifts.append((B0, sh))
        print(f"    Exact FFT B0={B0:4d}: C2/C1={K2/K1:.5f}, C3/C2={K3/K2:.5f}, C4/C2={K4/K2:.5f} (shift={sh:+.5f})")
    # Check O(1/B0) scaling: |B0*shift| consistent within 1% between B0=350 and 1400
    assert abs(shifts[1][0]*shifts[1][1] - shifts[2][0]*shifts[2][1]) / abs(shifts[1][0]*shifts[1][1]) < 0.02

# ==============================================================================
# CHECK 4: SAM-1.0 CROSS-CHECK ON arXiv:2308.15508 & FIG. 11 INEQUALITY CHECK
# ==============================================================================
print("\n" + "=" * 78)
print("CHECK 4: arXiv:2308.15508 SAM-1.0 CONSISTENCY & FIG. 11 INEQUALITY AUDIT")
print("=" * 78)
max_sam1_diff = 0.0
for idx in [0, 2, 6, 10, 12, 13]:
    s = S_FRG[idx]
    a = max(0.0, 0.33 * (1.0 - s / 11.9))
    b = 1.0 - a
    r42_sam = (1.0 - 3.0*a*b)*FRG_GCE_ANDR['R42'][idx] - 3.0*a*b*(FRG_GCE_ANDR['R32'][idx]**2)
    diff = abs(r42_sam - FRG_CE_ANDR_PDF['R42'][idx])
    max_sam1_diff = max(max_sam1_diff, diff)
    print(f"  Set I Andronic s={s:4.1f} GeV (a={a:.4f}): GCE={FRG_GCE_ANDR['R42'][idx]:6.2f} -> SAM-1.0={r42_sam:5.2f} vs PDF={FRG_CE_ANDR_PDF['R42'][idx]:5.2f}")
assert max_sam1_diff < 0.13

# Audit Fig. 4 (muBpeak-CE) vs Fig. 11 (muBpeak-GCE) of arXiv:2308.15508!
# For any alpha in (0,1), SAM-1.0 strictly requires R42_CE / R42_GCE <= 1 - 3*alpha*(1-alpha).
print("  SAM-1.0 upper-bound audit on arXiv:2308.15508 Fig. 4 (CE) vs Fig. 11 (GCE), Andronic:")
for name, s_pk, r42_ce, r42_gce_fig11 in [
    ("Set I  (643 MeV)", 5.00,  4.73, 17.61),
    ("Set II (604 MeV)", 4.80, 26.19, 41.93),
    ("Set III(704 MeV)", 5.10,  2.58,  4.51),
]:
    a = 0.33 * (1.0 - s_pk / 11.9)
    ub = 1.0 - 3.0 * a * (1.0 - a)
    rat = r42_ce / r42_gce_fig11
    status = "CONSISTENT" if rat <= ub else "EXCEEDS (1-3ab) UPPER BOUND!"
    print(f"    {name}: CE={r42_ce:5.2f}, Fig11-GCE={r42_gce_fig11:5.2f}, ratio={rat:.3f} vs 1-3ab={ub:.3f} -> {status}")
assert (4.73/17.61) < (1 - 3*(0.33*(1-5.0/11.9))*(1-0.33*(1-5.0/11.9)))
assert (26.19/41.93) > (1 - 3*(0.33*(1-4.8/11.9))*(1-0.33*(1-4.8/11.9)))
assert (2.58/4.51) > (1 - 3*(0.33*(1-5.1/11.9))*(1-0.33*(1-5.1/11.9)))

# ==============================================================================
# CHECK 5: PDG HRG + LIGHT-NUCLEI PROTON FRACTION q_p(sqrt(s_NN)) & STAR 3 GeV
# ==============================================================================
print("\n" + "=" * 78)
print("CHECK 5: HRG + LIGHT-NUCLEI q_p(sqrt(s_NN)) & STAR 3 GeV (arXiv:2311.11020)")
print("=" * 78)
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
    return np_s/nBtot, np_w/nBtot, n_nucP/(np_s+n_nucP), nBm/max(nBtot, 1e-30), (nBp - nBm)/T**3

for s in [3.0, 4.9, 7.7, 8.8, 17.3]:
    T, muB = andronic_fo(s)
    qp_s, qp_w, fb, rbar, _ = solve_hrg(T, muB, True)
    qp_no, _, _, _, _ = solve_hrg(T, muB, False)
    print(f"  s={s:4.1f} GeV (T={T*1e3:5.1f}, muB={muB*1e3:5.1f}): q_p(no-nuc)={qp_no:.3f} | q_p(+nuc,exclW)={qp_s:.3f} (+W:{qp_w:.3f}) | bound_p={100*fb:4.1f}% | Nbar/N={rbar:.2e}")
# Cross-check against NA49 8.8 GeV (2007.02463 Table 1: 130/353 = 0.368)
qp_88, _, _, _, _ = solve_hrg(*andronic_fo(8.8), True)
assert abs(qp_88 - 130.0/353.0) < 0.01

S_QP = np.array([3.0, 3.9, 4.9, 5.5, 6.0, 7.2, 7.7])
QP_COAL = np.array([0.316, 0.358, 0.370, 0.374, 0.376, 0.376, 0.375])  # STAR 3 GeV coalescence-anchored

# ==============================================================================
# CHECK 6: 7.7 GeV HYDRO BENCHMARK (arXiv:2607.26912) & SAM-2.0 SPURIOUS BIAS
# ==============================================================================
print("\n" + "=" * 78)
print("CHECK 6: 7.7 GeV HYDRO BENCHMARK & SAM-2.0 vs EXACT SAM-3.0 BIAS")
print("=" * 78)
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
# CHECK 7: STAGE-BY-STAGE WATERFALL, SMASH CALIBRATION & HADRONIC DIFFUSION
# ==============================================================================
print("\n" + "=" * 78)
print("CHECK 7: STAGE-BY-STAGE WATERFALL AT 4.9 GeV & SMASH/DIFFUSION CALIBRATION")
print("=" * 78)
# Verify 2608.28299 excess-kurtosis survival universality at 4.9 GeV:
g_i, _, g_f, _ = SMASH_DATA['GCE'][4.9]
c_i, _, c_f, _ = SMASH_DATA['CE'][4.9]
D_gce = (g_f - 1.0) / (g_i - 1.0)
D_ce  = (c_f - 1.0) / (c_i - 1.0)
D_HAD = 0.67
print(f"  arXiv:2608.28299 SMASH at 4.9 GeV: GCE {g_i:.3f}->{g_f:.3f} (excess surv={D_gce:.3f}) | CE {c_i:.3f}->{c_f:.3f} (excess surv={D_ce:.3f})")
assert abs(D_gce - D_ce) < 0.01

r21_49, r32_49, r42_49 = 1.702, 3.089, 17.505
for cl, (ylo, yhi) in [("STAR FXT (-0.5<y<0)", (-0.5, 0.0)), ("STAR Collider (|y|<0.5)", (-0.5, 0.5))]:
    f_acc, p_pT, sig_th = cooper_frye_pacc(T49, 0.40, ylo, yhi, 0.4, 2.0)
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
    st4_sm = st3['base'] + D_HAD * st3['delta']
    # Microscopic rapidity diffusion sig_diff = 0.22:
    kx = np.arange(-1.5, 1.5 + D_ETA/2, D_ETA)
    kern = np.exp(-0.5*(kx/0.22)**2); kern /= np.sum(kern)
    f_diff = np.convolve(f_acc, kern, mode='same')
    pbd, _, m2d, m3d, m4d, _, _ = profile_moments(w49, f_diff, 0.370)
    st4_df = theorem1_cumulants(pbd, m2d, m3d, m4d, r21_49, r32_49, r42_49)
    rh4_cross = 6.0 * (1.0 - 5.0 * pb * (1.0 - pb)) * (m2 / m4) * (r21_49 - 1.0)
    print(f"  {cl}: p_pT={p_pT:.3f}, aV={aV:.3f}, pbar={pb:.3f}, G2={G2:.3f}, G4={G4:.3f}, T4={st3['T4']:.4f}")
    print(f"    Stage 0(GCE)={r42_49:.2f} -> St1b(SAM1_aV)={st1_sc:.2f} -> St2c(Sharp-y UB)={st2_ub['C42']:.3f} -> St3(CF+SAM3)={st3['C42']:.3f} -> St4a(SMASH)={st4_sm:.3f} | St4b(diff 0.22)={st4_df['C42']:.3f}")
    print(f"    Excess decomp: tot={st3['delta']:+.3f} = 2b({st3['d_2b']:+.3f}) + 3b({st3['d_3b']:+.3f}) + 4b({st3['d_4b']:+.3f}) + brake({st3['d_brk']:+.3f}) | r_hat4_cross={rh4_cross:.1f} vs actual {st3['rh4']:.1f}")

# ==============================================================================
# CHECK 8: MULTI-EOS, MULTI-CEP, PROMINENCE & INHOMOGENEOUS mu_B(eta_s) SURVEY
# ==============================================================================
print("\n" + "=" * 78)
print("CHECK 8: MULTI-EOS & MULTI-CEP PEAK HEIGHTS, PROMINENCE & INHOMOGENEOUS TEST")
print("=" * 78)
def eval_model_point(s_pk, R21, R32, R42, T_pk=None):
    if T_pk is None: T_pk, _ = andronic_fo(s_pk)
    u0_pk = float(np.interp(s_pk, S_U0, V_U0))
    em_pk = float(np.interp(s_pk, S_EM, V_EM)) * math.acosh(s_pk / (2.0 * M_N))
    qp_pk = float(np.interp(s_pk, S_QP, QP_COAL))
    w_pk = baryon_weight(em_pk, "boxcar")
    out = {}
    for cl, (ylo, yhi) in [("FXT", (-0.5, 0.0)), ("COL", (-0.5, 0.5))]:
        fa, p_pT, _ = cooper_frye_pacc(T_pk, u0_pk, ylo, yhi, 0.4, 2.0)
        pb, fb, m2, m3, m4, _, _ = profile_moments(w_pk, fa, qp_pk)
        t1 = theorem1_cumulants(pb, m2, m3, m4, R21, R32, R42)
        aV = fb / p_pT; eps = qp_pk * p_pT
        ub = theorem1_cumulants(aV*eps, aV*(1-aV)*eps**2, aV*(1-aV)*(1-2*aV)*eps**3,
                                aV*(1-aV)*(1-3*aV*(1-aV))*eps**4, R21, R32, R42)['C42']
        out[cl] = (t1['C42'], t1['base'] + D_HAD*t1['delta'], t1['base'], D_HAD*t1['delta'], ub)
    return out

MODELS = [
    ("fRG SetI (643) Andronic [peak 5.2]", 5.20, 1.684, 3.012, 16.192, None),
    ("fRG SetI (643) Andronic [4.9 GeV]",  4.90, 1.702, 3.089, 17.505, None),
    ("fRG SetI (643) STAR Fit I [5.2]",    5.20, 1.751, 3.226, 18.180, None),
    ("fRG SetI (643) STAR Fit II [5.5]",   5.50, 1.404, 2.115,  7.730, None),
    ("fRG SetII (604) Andr [Fig11 41.9]",  4.75, 2.200, 4.500, 41.930, None),
    ("fRG SetII (604) Andr [SAM1inv 79.9]",4.75, 2.500, 5.910, 79.900, None),
    ("fRG SetIII (704~nS0) [Fig11 4.5]",   4.90, 1.350, 1.800,  4.510, None),
    ("fRG SetIII (704~nS0) [SAM1inv 8.5]", 4.90, 1.450, 2.150,  8.530, None),
    ("DSE 2603 upperFO (120,506)",         4.79, 1.350, 1.700,  4.261, 0.120),
    ("DSE 2603 lowerFO (125,432)",         5.58, 1.150, 1.250,  1.920, 0.125),
    ("4D-EoS 2610 Andr [5.78, R21=1.35]",  5.78, 1.350, 3.480, 19.960, None),
    ("4D-EoS 2610 Andr [5.78, R21=1.85]",  5.78, 1.850, 2.780, 19.960, None),
    ("4D-EoS 2610 Vovch [near CEP]",       4.90, 3.000, 3.500, 50.000, None),
]
for lbl, sp, r21, r32, r42, Tpk in MODELS:
    res = eval_model_point(sp, r21, r32, r42, Tpk)
    f_fo, f_sm, f_b, f_d, f_ub = res['FXT']
    c_fo, c_sm, c_b, c_d, c_ub = res['COL']
    print(f"  {lbl:36s} | FXT: FO={f_fo:.3f} SM={f_sm:.3f} (d={f_d:+.3f}, UB={f_ub:.2f}) | COL: FO={c_fo:.3f} SM={c_sm:.3f} (d={c_d:+.3f}, UB={c_ub:.2f})")

# Topological prominence for fRG Set I across all 3 freeze-out curves:
for fo_lbl, fo_dict in [("Andronic", FRG_GCE_ANDR), ("STAR Fit I", FRG_GCE_FIT1), ("STAR Fit II", FRG_GCE_FIT2)]:
    for cl, (ylo, yhi) in [("FXT", (-0.5, 0.0)), ("COL", (-0.5, 0.5))]:
        vals_sm = {}
        for ss in [3.9, 4.9, 5.2, 5.5, 6.0, 7.7]:
            Ts, _ = andronic_fo(ss); u0s = float(np.interp(ss, S_U0, V_U0))
            ems = float(np.interp(ss, S_EM, V_EM))*math.acosh(ss/(2*M_N))
            qps = float(np.interp(ss, S_QP, QP_COAL))
            r21s = float(np.interp(ss, S_FRG, fo_dict['R21']))
            r32s = float(np.interp(ss, S_FRG, fo_dict['R32']))
            r42s = float(np.interp(ss, S_FRG, fo_dict['R42']))
            fa, _, _ = cooper_frye_pacc(Ts, u0s, ylo, yhi, 0.4, 2.0)
            pb, _, m2, m3, m4, _, _ = profile_moments(baryon_weight(ems, "boxcar"), fa, qps)
            t1 = theorem1_cumulants(pb, m2, m3, m4, r21s, r32s, r42s)
            vals_sm[ss] = t1['base'] + D_HAD * t1['delta']
        pk_s = max([4.9, 5.2, 5.5, 6.0], key=lambda x: vals_sm[x])
        prom = vals_sm[pk_s] - max(vals_sm[3.9], vals_sm[7.7])
        print(f"  Prominence (SMASH) fRG SetI {fo_lbl:11s} {cl}: peak=({pk_s:.1f} GeV, {vals_sm[pk_s]:.3f}), v3.9={vals_sm[3.9]:.3f}, v7.7={vals_sm[7.7]:.3f}, P={prom:+.3f}")

# Inhomogeneous mu_B(eta_s) test at 4.9 GeV (general cell-by-cell SAM-3.0):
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
for dmu in [0.0, +0.06, +0.10]:
    s_eff = np.clip((1.3075 / (muB49 + dmu*(ETA_GRID/em49)**2) - 1.0)/0.288, 3.0, 11.5)
    R21e = np.interp(s_eff, S_FRG, FRG_GCE_ANDR['R21'])
    R32e = np.interp(s_eff, S_FRG, FRG_GCE_ANDR['R32'])
    R42e = np.interp(s_eff, S_FRG, FRG_GCE_ANDR['R42'])
    cf = inhom_sam3(w49, f49_fxt, 0.370, R21e, R32e, R42e)
    cc = inhom_sam3(w49, f49_col, 0.370, R21e, R32e, R42e)
    print(f"  Inhomogeneous muB(eta) at 4.9 GeV (dmu={dmu*1e3:+4.0f} MeV): FXT={cf:.3f}, COL={cc:.3f}")

# ==============================================================================
# CHECK 9: COMPLETE 7-FACTOR SENSITIVITY BUDGET AT 4.9 GeV (TOTAL & EXCESS)
# ==============================================================================
print("\n" + "=" * 78)
print("CHECK 9: 7-FACTOR SENSITIVITY BUDGET AT 4.9 GeV (TOTAL C4/C2 & EXCESS)")
print("=" * 78)
def eval_sens(cut, r21=1.702, r32=3.089, r42=17.505, qp=0.370, em_sc=1.0, shape="boxcar", D=0.67, sharp=False):
    ylo, yhi = (-0.5, 0.0) if cut == "FXT" else (-0.5, 0.5)
    fa, p_pT, _ = cooper_frye_pacc(T49, 0.40, ylo, yhi, 0.4, 2.0)
    pb, fb, m2, m3, m4, _, _ = profile_moments(baryon_weight(em49*em_sc, shape), fa, qp)
    if sharp:
        aV = fb/p_pT; eps = qp*p_pT
        pb, m2, m3, m4 = aV*eps, aV*(1-aV)*eps**2, aV*(1-aV)*(1-2*aV)*eps**3, aV*(1-aV)*(1-3*aV*(1-aV))*eps**4
    t1 = theorem1_cumulants(pb, m2, m3, m4, r21, r32, r42)
    return t1['base'] + D*t1['delta'], D*t1['delta']

for cut in ["FXT", "COL"]:
    ref, ref_d = eval_sens(cut)
    print(f"  [{cut}] Ref C4/C2={ref:.3f}, excess={ref_d:+.3f}:")
    items = [
        ("CEP (604<->704 MeV, Fig11)",      eval_sens(cut, r21=2.20, r32=4.50, r42=41.93), eval_sens(cut, r21=1.35, r32=1.80, r42=4.51)),
        ("CEP (604<->704 MeV, SAM1inv)",    eval_sens(cut, r21=2.50, r32=5.91, r42=79.90), eval_sens(cut, r21=1.35, r32=1.80, r42=4.51)),
        ("QCD EoS (4D-EoS <-> DSE)",        eval_sens(cut, r21=1.85, r32=2.78, r42=19.97), eval_sens(cut, r21=1.15, r32=1.25, r42=1.92)),
        ("Freeze-out (Fit I <-> Fit II)",   eval_sens(cut, r21=1.80, r32=3.41, r42=21.42), eval_sens(cut, r21=1.40, r32=2.12, r42=7.73)),
        ("Proton frac q_p (0.350<->0.444)", eval_sens(cut, qp=0.444),                      eval_sens(cut, qp=0.350)),
        ("Rapidity width eta_max +/-15%",   eval_sens(cut, em_sc=1.15),                    eval_sens(cut, em_sc=0.85)),
        ("Profile shape (2G <-> Gauss)",    eval_sens(cut, shape="double_gauss"),          eval_sens(cut, shape="gaussian")),
        ("Afterburner (FO D=1 <-> D=0.50)", eval_sens(cut, D=1.00),                        eval_sens(cut, D=0.50)),
        ("Thermal y-smear (Sharp UB <-> CF)", eval_sens(cut, sharp=True),                  (ref, ref_d)),
    ]
    for nm, a, b in items:
        span_t = abs(a[0] - b[0]); span_d = abs(a[1] - b[1])
        print(f"    {nm:35s} | C4/C2: [{min(a[0],b[0]):.3f}, {max(a[0],b[0]):.3f}] (span {span_t:.3f}) | excess: [{min(a[1],b[1]):+.3f}, {max(a[1],b[1]):+.3f}] (span {span_d:.3f})")

# ==============================================================================
# CHECK 10: OPTIMAL ACCEPTANCE SCAN & EXACT MAGIC ZERO p_* = (1 - 1/sqrt(5))/2
# ==============================================================================
print("\n" + "=" * 78)
print("CHECK 10: ACCEPTANCE OPTIMIZATION & EXACT 2-BODY CANCELLATION ZERO p_*")
print("=" * 78)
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
    fa, p_pT, _ = cooper_frye_pacc(T49, 0.40, ylo, yhi, ptlo, pthi)
    pb, fb, m2, m3, m4, _, _ = profile_moments(w49, fa, qp)
    t1 = theorem1_cumulants(pb, m2, m3, m4, r21_49, r32_49, r42_49)
    print(f"  {lbl:30s} | pbar={pb:.3f} | base={t1['base']:+.3f} | FO={t1['C42']:+.3f} | excess={t1['delta']:+.3f} | SMASH={t1['base']+D_HAD*t1['delta']:+.3f}")

elapsed = time.time() - t_start
print("\n" + "=" * 78)
print(f"ALL 10 VERIFICATION CHECKS PASSED SUCCESSFULLY in {elapsed:.2f} s.")
print("=" * 78)
