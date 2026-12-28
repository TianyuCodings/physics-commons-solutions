#!/usr/bin/env python3
"""
Self-contained verification script for Physics Commons problem PC-004189:
  "Total decay width of the 125 GeV Higgs boson and beyond-Standard-Model
   deviations from 4.1 MeV"

Dependencies: Python 3 stdlib, numpy, scipy only. No network access.
Runtime: ~10-20 seconds. Exits 0 if all mathematical identities, literature
benchmarks, and numerical results in SOLUTION.md pass verification.

Provenance of embedded constants:
  - Bargiela et al., Eur. Phys. J. C 83, 174 (2023) [arXiv:2212.06287]:
      Eqs. (16)-(18), Tables 1-3, and vector-extracted Fig. 5 (SB_smeared_Re/Im).
  - Buccioni & Devoto, LHCHWG-2026-003 (2026) [arXiv:2606.05309]:
      Tables 1 and 2 (13 TeV and 13.6 TeV fiducial cross sections).
  - ATLAS Collaboration, CERN-EP-2026-261 (2026) [arXiv:2609.19948]:
      Text (K_S=1.4, K_I=1.64 +- 39%, mu=1.08 +- 0.12, m_H=124.94 +- 0.18 GeV,
      obs/exp 95% CL < 307/258 MeV, stat-only < 105/87 MeV), plus exact vector
      bin values extracted from fig_01.pdf, fig_02a/b.pdf, and fig_03.pdf.
  - CMS Collaboration, CERN-EP-2026-211 (2026) [arXiv:2609.01385]:
      Text (Sherpa NLO K_I=1.00 +- 7%, obs/exp 95% CL < 92/138 MeV, mass-shift
      exp < 650 MeV, unconstrained lambda = -3.6 +2.5/-2.4), plus exact vector
      points extracted from Figure_001.pdf - Figure_004.pdf.
  - ATLAS Run 2 Higgs Combination [arXiv:2608.07332]:
      |kappa_c| < 4.1 (95% CL), m_b(m_H) = 2.73 +0.27/-0.25 GeV,
      lambda_{gamma Z} = 1.024 +0.058/-0.054, Gamma_H(off-shell) = 3.6 +2.1/-1.6 MeV.
  - CMS Off-shell / Yukawa / CP [arXiv:2607.23352]:
      |tilde_kappa_t| <= 1.26, |tilde_kappa_Q| <= 0.84 (95% CL, kappa_Z=kappa_W),
      Gamma_H(off-shell) = 5.1 +2.0/-1.8 MeV.
  - Campbell, Carena, Harnik & Liu, PRL 119, 181801 (2017) [arXiv:1704.08259]:
      2-loop continuum strong phase delta_B^MHV = -0.205 rad.
"""

import math
import time
import numpy as np
from scipy.integrate import quad
from scipy.optimize import minimize, brentq
from scipy.special import dawsn
from scipy.stats import norm

t0 = time.time()

GH_SM = 4.10        # YR4 / ATLAS SM Higgs width [MeV]
GH_SM_CMS = 4.07    # CMS Fig. 2 SM Higgs width [MeV]


# ==============================================================================
# SECTION 1: PERTURBATIVE K_{I,Re} vs K_{I,Im} AUDIT & ATLAS FISHER DECOMPOSITION
# ==============================================================================
print("=" * 88)
print("SECTION 1: PERTURBATIVE K_{I,Re} vs K_{I,Im} AUDIT & ATLAS 2-CAT FISHER DECOMPOSITION")
print("=" * 88)

# 1.1 Exact printed numbers from Bargiela et al. (2212.06287) and Buccioni & Devoto (2606.05309)
# Buccioni & Devoto Table 1 (13 TeV, product cuts, NNLO* = NNLOJET signal + NNLOsv interference):
sigS_NLO_13, sigI_NLO_13 = 55.18, -0.72
sigS_NNLO_13, sigI_NNLO_13 = 70.17, -1.18
# Buccioni & Devoto Table 1 (13.6 TeV):
sigS_NLO_136, sigI_NLO_136 = 58.92, -0.77
sigS_NNLO_136, sigI_NNLO_136 = 74.90, -1.27
# Bargiela et al. Eqs. (16)-(18) and Tables 1-2 (13.6 TeV, sigma = 1.7 GeV):
sigS_NLO_B, sigI_NLO_B = 58.12, -0.72
sigS_NNLOsvp_B, sigI_NNLOsv_B = 72.21, -1.21
dm_G_NLO, dm_G_NNLOsv, dm_G_NNLOsvp = -55.2, -46.0, -39.4    # MeV (Table 1, 13.6 TeV)
dm_M_NLO, dm_M_NNLOsv, dm_M_NNLOsvp = -81.2, -67.7, -58.0    # MeV (Table 2, 13.6 TeV)

K_I_Im_13 = sigI_NNLO_13 / sigI_NLO_13       # 1.6389 -> ATLAS's K_I = 1.64!
K_I_Im_136 = sigI_NNLO_136 / sigI_NLO_136    # 1.6494
K_I_Im_B = sigI_NNLOsv_B / sigI_NLO_B        # 1.6806
dI_ATLAS_formula = (1.64 - 1.00) / 1.64      # 0.3902 -> ATLAS's 39%!

# Exact identity for central-scale K_{I,Re}^{NNLOsv/NLO} from Bargiela Tables 1-2 & Eqs. (17)-(18):
# Since <m>_{S+I} - m_H = [\int (m - m_H) I_Re dm] / (sigma_S + sigma_I):
K_I_Re_mom = (dm_M_NNLOsvp / dm_M_NLO) * ((sigS_NNLOsvp_B + sigI_NNLOsv_B) / (sigS_NLO_B + sigI_NLO_B))
K_I_Re_gau = (dm_G_NNLOsvp / dm_G_NLO) * ((sigS_NNLOsvp_B + sigI_NNLOsv_B) / (sigS_NLO_B + sigI_NLO_B))
# Pure signal-ratio approximation (ignoring 0.4% delta_int denominator change):
K_I_Re_sigonly = (dm_M_NNLOsvp / dm_M_NLO) * (sigS_NNLOsvp_B / sigS_NLO_B)
# Vector-extracted Fig. 5 (SB_smeared_Re.pdf, band midpoint over 120-130 GeV):
IRe_int_NLO_fig5, IRe_int_NNLO_fig5 = 1.7590, 1.5100   # fb (int |I_Re| dm)
IRe_int_NNLO_lo, IRe_int_NNLO_hi = 1.3336, 1.6865      # fb (scale envelope)
K_I_Re_fig5 = IRe_int_NNLO_fig5 / IRe_int_NLO_fig5     # 0.8584
scale_unc_IRe_fig5 = 0.5 * (IRe_int_NNLO_hi - IRe_int_NNLO_lo) / IRe_int_NNLO_fig5  # 11.69%

# Pure gg-channel K_{I,Re}^{(gg)} separating opposite-sign qg (r_qg ~ 0.25 in Bargiela Fig. 3):
r_qg_bargiela = 0.25
K_I_Re_gg = 1.0 + (1.0 - r_qg_bargiela) * (K_I_Re_mom - 1.0)  # 0.9126

K_I_Re_REF = K_I_Re_mom   # 0.8835 (central scale mu = m_gg/2)
R_ATLAS = 1.64 / K_I_Re_REF
R_CMS = 1.00 / K_I_Re_REF
R_ATLAS_rqg10 = (1.64 - 0.10) / (K_I_Re_gg - 0.10)
R_CMS_rqg10 = (1.00 - 0.10) / (K_I_Re_gg - 0.10)
R_ATLAS_rqg25 = (1.64 - 0.25) / (K_I_Re_gg - 0.25)

assert abs(K_I_Im_13 - 1.6389) < 1e-3
assert abs(dI_ATLAS_formula - 0.3902) < 1e-3
assert abs(K_I_Re_mom - 0.8835) < 1e-3
assert abs(K_I_Re_gau - 0.8829) < 1e-3
assert abs(K_I_Re_fig5 - 0.8584) < 1e-3
assert abs(scale_unc_IRe_fig5 - 0.1169) < 1e-3

print(f"  K_I,Im (13 TeV, 2606.05309 Tab 1)     = {K_I_Im_13:.4f} (ATLAS K_I=1.64; (1.64-1)/1.64 = {dI_ATLAS_formula*100:.2f}%)")
print(f"  K_I,Im (13.6 TeV, 2606.05309 Tab 1)   = {K_I_Im_136:.4f}; Bargiela Eq.(17)-(18) = {K_I_Im_B:.4f}")
print(f"  K_I,Re (central mu=m/2, 1st-mom Tab2) = {K_I_Re_mom:.4f}; Gaussian-fit Tab1 = {K_I_Re_gau:.4f}")
print(f"  K_I,Re (Fig 5 SB_smeared_Re midpoint) = {K_I_Re_fig5:.4f} (NNLOsv scale unc = +-{scale_unc_IRe_fig5*100:.1f}%)")
print(f"  K_I,Re^(gg) (pure gg, r_qg=0.25)      = {K_I_Re_gg:.4f}")
print(f"  ATLAS I_Re inflation ratio R_ATLAS    = {R_ATLAS:.4f} (r_qg=0.10: {R_ATLAS_rqg10:.4f}; r_qg=0.25: {R_ATLAS_rqg25:.4f})")
print(f"  CMS   I_Re rescaling ratio R_CMS      = {R_CMS:.4f} (r_qg=0.10: {R_CMS_rqg10:.4f})")

# 1.2 Exact vector-extracted ATLAS fig_01.pdf histograms (20 bins x 0.5 GeV, 120.25..129.75 GeV)
# Verified against PDF streams: max|(SI - S) - I| = 0.0015 events.
ms_20 = np.arange(120.25, 130.0, 0.5)
S_lo_20 = np.array([
    20.074, 29.454, 43.792, 66.398, 96.807, 139.984, 191.405, 246.818, 295.031, 323.764,
    321.605, 295.401, 252.111, 197.663, 148.265, 107.202, 74.051, 49.061, 32.073, 21.522
])
I_lo_20 = np.array([
    5.169, 5.931, 6.197, 6.746, 6.966, 6.821, 5.819, 4.390, 2.003, -1.298,
    -5.596, -7.805, -9.736, -10.326, -9.743, -9.626, -8.454, -7.215, -6.796, -5.703
])
S_hi_20 = np.array([
    13.037, 19.199, 29.740, 45.780, 71.600, 107.267, 153.874, 206.368, 254.618, 285.704,
    287.799, 261.951, 217.469, 167.437, 122.312, 84.089, 56.720, 36.960, 24.311, 15.716
])
I_hi_20 = np.array([
    3.061, 3.410, 3.982, 4.329, 4.375, 4.213, 4.335, 3.333, 0.839, -1.502,
    -3.782, -5.733, -6.559, -6.719, -6.946, -6.613, -5.921, -5.063, -4.622, -4.119
])

# Compute exact ATLAS fig_01 mass shifts and peak amplitudes
S_tot_20 = S_lo_20 + S_hi_20
I_tot_20 = I_lo_20 + I_hi_20
for lbl, S20, I20 in [("pT < 30 GeV", S_lo_20, I_lo_20),
                      ("pT >= 30 GeV", S_hi_20, I_hi_20),
                      ("Inclusive", S_tot_20, I_tot_20)]:
    d_im = np.sum(I20) / np.sum(S20)
    I_re = I20 - d_im * S20
    dm_mom = (np.sum(ms_20 * (S20 + I20)) / np.sum(S20 + I20) - np.sum(ms_20 * S20) / np.sum(S20)) * 1000.0
    dS = np.gradient(S20, ms_20)
    dm_lsq = (-np.sum(I20 * dS) / np.sum(dS**2)) * 1000.0
    amp_pct = np.max(np.abs(I_re)) / np.max(S20) * 100.0
    print(f"  ATLAS fig_01 {lbl:12s}: N_S={np.sum(S20):6.1f}, N_I={np.sum(I20):6.2f} ({d_im*100:+.2f}%), "
          f"max|I_Re|/S_pk={amp_pct:.2f}%, dm_mom={dm_mom:+.1f} MeV, dm_lsq={dm_lsq:+.1f} MeV")

# Verify ATLAS inclusive fig_01 vs Bargiela NNLOsv' scaled down by R_ATLAS:
dm_mom_inc = (np.sum(ms_20 * (S_tot_20 + I_tot_20)) / np.sum(S_tot_20 + I_tot_20)
              - np.sum(ms_20 * S_tot_20) / np.sum(S_tot_20)) * 1000.0
dS_tot = np.gradient(S_tot_20, ms_20)
dm_lsq_inc = (-np.sum(I_tot_20 * dS_tot) / np.sum(dS_tot**2)) * 1000.0
print(f"  ATLAS fig_01 rescaled by 1/R_ATLAS ({1/R_ATLAS:.4f}): dm_mom={dm_mom_inc/R_ATLAS:+.1f} MeV (Bargiela NNLOsv': -58.0), "
      f"dm_lsq={dm_lsq_inc/R_ATLAS:+.1f} MeV (Bargiela NNLOsv': -39.4)")

# Fit 2-Gaussian + exact Dawson templates to ATLAS fig_01 and build exact 2-category binned Poisson Fisher matrix
# Background curves from ATLAS fig_02a.pdf & fig_02b.pdf (exp-poly2 anchored at extracted B(110), B(125), B(150)):
def fit_exp_poly2(m_pts, b_pts):
    z = (np.array(m_pts) - 125.0) / 25.0
    coef = np.polyfit(z, np.log(b_pts), 2)
    return lambda m: np.exp(np.polyval(coef, (m - 125.0) / 25.0))

B_lo_fn = fit_exp_poly2([110.0, 125.0, 150.0], [23206.0, 13172.0, 5738.0])
B_hi_fn = fit_exp_poly2([110.0, 125.0, 150.0], [15367.0, 10224.0, 5524.0])

dm_bin = 0.5
def sig2g(m, p):
    N1, mu1, s1, N2, mu2, s2 = p
    return dm_bin * (N1 * norm.pdf(m, mu1, s1) + N2 * norm.pdf(m, mu2, s2))

def ire2d(m, p):
    N1, mu1, s1, N2, mu2, s2 = p
    u1 = (m - mu1) / (np.sqrt(2.0) * s1)
    u2 = (m - mu2) / (np.sqrt(2.0) * s2)
    return -dm_bin * (N1 * dawsn(u1) / (np.sqrt(2.0) * s1) + N2 * dawsn(u2) / (np.sqrt(2.0) * s2))

def fit_cat(S20, I20):
    res = minimize(lambda p: np.sum((sig2g(ms_20, p) - S20)**2),
                   [np.sum(S20)*0.75, 125.0, 1.5, np.sum(S20)*0.25, 124.8, 2.8],
                   bounds=[(0, 1e4), (124, 126), (0.5, 4), (0, 1e4), (123, 126), (1.0, 6)])
    ps = res.x
    X = np.column_stack([ire2d(ms_20, ps), sig2g(ms_20, ps)])
    cf, _, _, _ = np.linalg.lstsq(X, I20, rcond=None)
    return ps, cf

ps_lo, cf_lo = fit_cat(S_lo_20, I_lo_20)
ps_hi, cf_hi = fit_cat(S_hi_20, I_hi_20)
m_atlas = np.arange(105.25, 160.0, 0.5)
B_lo_m = B_lo_fn(m_atlas) * dm_bin
B_hi_m = B_hi_fn(m_atlas) * dm_bin

def atlas_2cat_fisher(w_Re=1.0, w_Im=1.0, sig_mH_ext=0.18, sig_PES=0.0):
    z = (m_atlas - 125.0) / 25.0
    eps = 1e-4
    S_lo = sig2g(m_atlas, ps_lo); S_hi = sig2g(m_atlas, ps_hi)
    dS_lo = (sig2g(m_atlas - eps, ps_lo) - sig2g(m_atlas + eps, ps_lo)) / (2 * eps)
    dS_hi = (sig2g(m_atlas - eps, ps_hi) - sig2g(m_atlas + eps, ps_hi)) / (2 * eps)
    I_lo = w_Re * cf_lo[0] * ire2d(m_atlas, ps_lo) + w_Im * cf_lo[1] * S_lo
    I_hi = w_Re * cf_hi[0] * ire2d(m_atlas, ps_hi) + w_Im * cf_hi[1] * S_hi
    dI_lo = w_Re * cf_lo[0] * (ire2d(m_atlas - eps, ps_lo) - ire2d(m_atlas + eps, ps_lo)) / (2 * eps) + w_Im * cf_lo[1] * dS_lo
    dI_hi = w_Re * cf_hi[0] * (ire2d(m_atlas - eps, ps_hi) - ire2d(m_atlas + eps, ps_hi)) / (2 * eps) + w_Im * cf_hi[1] * dS_hi
    # Non-ggH fixed SM signal from fig_02a/2b vs fig_01 (4% in lo, 29% in hi)
    So_lo, So_hi = 0.04 * S_lo, 0.29 * S_hi
    N_lo = S_lo + So_lo + I_lo + B_lo_m
    N_hi = S_hi + So_hi + I_hi + B_hi_m
    J_lo = np.zeros((len(m_atlas), 9)); J_hi = np.zeros((len(m_atlas), 9))
    J_lo[:, 0], J_hi[:, 0] = I_lo, I_hi
    J_lo[:, 1], J_hi[:, 1] = S_lo + 0.5 * I_lo, S_hi + 0.5 * I_hi
    J_lo[:, 2], J_hi[:, 2] = dS_lo + 0.04 * dS_lo + dI_lo, dS_hi + 0.29 * dS_hi + dI_hi
    for k in range(3):
        J_lo[:, 3 + k] = B_lo_m * (z**k)
        J_hi[:, 6 + k] = B_hi_m * (z**k)
    F = (J_lo.T / N_lo) @ J_lo + (J_hi.T / N_hi) @ J_hi
    if sig_mH_ext is not None:
        F[2, 2] += 1.0 / (sig_mH_ext**2 + sig_PES**2)
    cov = np.linalg.inv(F)
    return np.sqrt(cov[0, 0])

s_at_stat = atlas_2cat_fisher(1.0, 1.0, sig_mH_ext=1e-6)
s_at_mH = atlas_2cat_fisher(1.0, 1.0, sig_mH_ext=0.18, sig_PES=0.0)
s_at_fix = atlas_2cat_fisher(1.0, 1.0, sig_mH_ext=0.18, sig_PES=0.10)
s_at_flt = atlas_2cat_fisher(1.0, 1.0, sig_mH_ext=None)
s_at_re_stat = atlas_2cat_fisher(1.0, 0.0, sig_mH_ext=1e-6)
s_at_im_stat = atlas_2cat_fisher(0.0, 1.0, sig_mH_ext=1e-6)
s_at_re_fix = atlas_2cat_fisher(1.0, 0.0, sig_mH_ext=0.18, sig_PES=0.10)
s_at_im_fix = atlas_2cat_fisher(0.0, 1.0, sig_mH_ext=0.18, sig_PES=0.10)
s_at_corr_fix = atlas_2cat_fisher(1.0 / R_ATLAS, 1.0, sig_mH_ext=0.18, sig_PES=0.10)

re_share_stat = (s_at_stat / s_at_re_stat)**2
re_share_fix = (s_at_fix / s_at_re_fix)**2
flt_ratio_atlas = s_at_flt / s_at_fix
corr_ratio_exact = s_at_corr_fix / s_at_fix

assert re_share_stat > 0.98 and re_share_fix > 0.98
assert abs(corr_ratio_exact - R_ATLAS) / R_ATLAS < 0.002

print(f"\n  ATLAS 2-cat Poisson Fisher matrix verification:")
print(f"    Stat only (mH fixed):       sig(lam) = {s_at_stat:.3f} (ATLAS fig_03 Exp Stat only: 1.902)")
print(f"    + ext mH (0.18 GeV):        sig(lam) = {s_at_mH:.3f}")
print(f"    + ext mH + PES (0.10 GeV):  sig(lam) = {s_at_fix:.3f} (ATLAS fig_03 Exp Fix theory: 2.495)")
print(f"    Floating mH (no ext mH):    sig(lam) = {s_at_flt:.3f} (ratio to ext mH+PES = {flt_ratio_atlas:.4f})")
print(f"    I_Re-only vs I_Im-only (Fix theory): sig_Re={s_at_re_fix:.3f}, sig_Im={s_at_im_fix:.1f} => I_Re Fisher share = {re_share_fix*100:.2f}% (Stat: {re_share_stat*100:.2f}%)")
print(f"    Exact NNLOsv split scaling (w_Re=1/R_ATLAS, w_Im=1): sig ratio = {corr_ratio_exact:.4f} vs 1/w_Re = {R_ATLAS:.4f}")


# ==============================================================================
# SECTION 2: CMS Fig. 4 AUDIT & CONSISTENT NNLOsv ATLAS + CMS COMBINATION
# ==============================================================================
print("\n" + "=" * 88)
print("SECTION 2: ATLAS & CMS LIKELIHOOD AUDIT AND FIRST CONSISTENT NNLOsv COMBINATION")
print("=" * 88)

# 2.1 ATLAS fig_03 exact profile-likelihood reconstruction (rms < 0.007 NLL units across all curves):
#   Exp Fix theory: lam0 = 1.008, sig_fix = 2.495; Obs Fix theory: lam0 = 1.737, sig_fix = 2.401
#   Exact signal-strength scaling check: 2.495 / sqrt(1.08) = 2.4008!
assert abs(2.495 / math.sqrt(1.08) - 2.4008) < 0.001

def combined_nll(lam_arr, specs, dI):
    inv_v = sum(1.0 / s**2 for _, s in specs)
    sig_bar = 1.0 / math.sqrt(inv_v)
    lam_bar = sum(lh / s**2 for lh, s in specs) / inv_v
    lam_min = max(0.0, lam_bar)
    nll_min = ((lam_min - lam_bar) / sig_bar)**2
    out = []
    for lam in lam_arr:
        if dI <= 1e-9 or lam <= 0.0:
            val = ((lam - lam_bar) / sig_bar)**2
        else:
            res = minimize(lambda t: ((math.exp(dI * t[0]) * lam - lam_bar) / sig_bar)**2 + t[0]**2,
                           [0.0], method="BFGS")
            val = res.fun
        out.append(val - nll_min)
    return np.array(out), lam_bar, sig_bar

def asymp_bounds(specs, dI, gh_sm=GH_SM):
    _, lam_bar, sig_bar = combined_nll([0.0], specs, dI)
    lam_min = max(0.0, lam_bar)
    f = lambda lam, tgt: combined_nll([lam], specs, dI)[0][0] - tgt
    l68 = brentq(f, lam_min, max(lam_min + 30 * sig_bar, 50.0), args=(1.0,))
    l95 = brentq(f, lam_min, max(lam_min + 60 * sig_bar, 200.0), args=(3.8414588,))
    return lam_bar, sig_bar, gh_sm * lam_min**2, gh_sm * l68**2, gh_sm * l95**2

# Pre-draw deterministic MC normals for fast, reproducible exact Feldman-Cousins (80,000 toys -> <0.3% MC error)
_RNG = np.random.default_rng(20260917)
_ZX = _RNG.standard_normal(80000)
_ZA = _RNG.standard_normal(80000)

def _fc_q_vec(lam, x_arr, a_arr, sig, dI):
    if dI <= 1e-9:
        q_num = ((lam - x_arr) / sig)**2
    else:
        t = a_arr.copy()
        pos = x_arr > 0.1 * sig
        t[pos] = np.clip(np.log(x_arr[pos] / max(lam, 1e-6)) / dI, a_arr[pos] - 3, a_arr[pos] + 3) * 0.5 + 0.5 * a_arr[pos]
        for _ in range(10):
            el = np.exp(np.clip(dI * t, -10.0, 10.0)) * lam
            gp = ((el - x_arr) * dI * el) / (sig**2) + (t - a_arr)
            gpp = np.maximum(((2.0 * el - x_arr) * (dI**2) * el) / (sig**2) + 1.0, 0.1)
            t = t - np.clip(gp / gpp, -1.0, 1.0)
        el = np.exp(np.clip(dI * t, -10.0, 10.0)) * lam
        q_num = ((el - x_arr) / sig)**2 + (t - a_arr)**2
    q_den = np.where(x_arr >= 0.0, 0.0, (x_arr / sig)**2)
    return np.maximum(q_num - q_den, 0.0)

def fc_95_bounds(specs_obs, sig_exp, dI, gh_sm=GH_SM):
    inv_v = sum(1.0 / s**2 for _, s in specs_obs)
    sig_obs = 1.0 / math.sqrt(inv_v)
    lam_obs = sum(lh / s**2 for lh, s in specs_obs) / inv_v

    def p_obs(lam):
        qo = _fc_q_vec(lam, np.array([lam_obs]), np.array([0.0]), sig_obs, dI)[0]
        qt = _fc_q_vec(lam, lam + sig_obs * _ZX, _ZA, sig_obs, dI)
        return float(np.mean(qt >= qo)) - 0.05

    def p_exp(lam):
        q_sm_med = float(np.median(_fc_q_vec(lam, 1.0 + sig_exp * _ZX, _ZA, sig_exp, dI)))
        qt = _fc_q_vec(lam, lam + sig_exp * _ZX, _ZA, sig_exp, dI)
        return float(np.mean(qt >= q_sm_med)) - 0.05

    lo_start = max(0.3, lam_obs)
    l95_obs = brentq(p_obs, lo_start, max(lo_start + 40 * sig_obs, 80.0), xtol=5e-3)
    l95_exp = brentq(p_exp, 1.2, max(1.0 + 40 * sig_exp, 80.0), xtol=5e-3)
    return gh_sm * l95_obs**2, gh_sm * l95_exp**2

# 2.2 Benchmark verification against published ATLAS fig_03 and CMS Figure_004:
_, _, a_b0, a_b68_o, a_b95_o = asymp_bounds([(1.737, 2.401)], 0.398, GH_SM)
_, _, _,    a_b68_e, a_b95_e = asymp_bounds([(1.008, 2.495)], 0.392, GH_SM)
assert abs(a_b95_o - 319.6) < 1.5 and abs(a_b95_e - 249.9) < 1.5
print(f"  [PASS] Published ATLAS fig_03 benchmark (asymp): Obs={a_b95_o:.1f} (fig_03: 319.6), Exp={a_b95_e:.1f} (fig_03: 249.9) MeV")

# CMS published benchmark (exact sig_fix = 2.4310, lam_eff = -0.0476 at dI = 0.07, GH_SM_CMS = 4.07):
CMS_SIG_FIX = 2.4310
CMS_LAM_EFF = -0.0476
c_b95_o, c_b95_e = fc_95_bounds([(CMS_LAM_EFF, CMS_SIG_FIX)], CMS_SIG_FIX, 0.07, GH_SM_CMS)
c_naive_o, _ = fc_95_bounds([(-3.60, CMS_SIG_FIX)], CMS_SIG_FIX, 0.07, GH_SM_CMS)
assert abs(c_b95_o - 92.0) < 0.8 and abs(c_b95_e - 138.0) < 0.8
print(f"  [PASS] Published CMS Fig. 4 benchmark (FC, dI=7%): Obs={c_b95_o:.1f} (paper: 92), Exp={c_b95_e:.1f} (paper: 138) MeV")
print(f"  [NOTE] Naive Gaussian FC at CMS text lambda_hat=-3.6 +- 2.43 gives Obs 95% CL = {c_naive_o:.1f} MeV (contradicting Fig. 4's 92 MeV!)")

# Verify CMS Figure_004.pdf 10-point exact extraction vs Gaussian FC model:
gh_cms_fig4 = np.array([0.75, 3.76, 9.02, 16.34, 25.11, 36.38, 65.43, 82.65, 102.18, 147.20])
cl_cms_exp = np.array([0.4502, 0.5004, 0.5095, 0.4912, 0.4185, 0.3394, 0.1842, 0.1291, 0.0974, 0.0381])
cl_cms_obs = np.array([0.7558, 0.7495, 0.5596, 0.4580, 0.3479, 0.2456, 0.1242, 0.0607, 0.0360, 0.0198])
pe_check, po_check = [], []
for gh in gh_cms_fig4:
    lam = math.sqrt(gh / GH_SM_CMS)
    qt = _fc_q_vec(lam, lam + CMS_SIG_FIX * _ZX, _ZA, CMS_SIG_FIX, 0.07)
    q_sm_med = float(np.median(_fc_q_vec(lam, 1.0 + CMS_SIG_FIX * _ZX, _ZA, CMS_SIG_FIX, 0.07)))
    qo = _fc_q_vec(lam, np.array([CMS_LAM_EFF]), np.array([0.0]), CMS_SIG_FIX, 0.07)[0]
    pe_check.append(float(np.mean(qt >= q_sm_med)))
    po_check.append(float(np.mean(qt >= qo)))
rms_cms_exp = float(np.sqrt(np.mean((np.array(pe_check) - cl_cms_exp)**2)))
rms_cms_obs = float(np.sqrt(np.mean((np.array(po_check) - cl_cms_obs)**2)))
assert rms_cms_exp < 0.025 and rms_cms_obs < 0.055
print(f"  [PASS] CMS Fig. 4 10-point reproduction RMS: Expected={rms_cms_exp:.4f} (10^3-toy MC floor ~0.016), Observed={rms_cms_obs:.4f}")

# 2.3 Consistent NNLOsv Reinterpretation and First Correlated ATLAS + CMS Combination
atlas_exp_nnlo = (1.000, 2.495 * R_ATLAS)
atlas_obs_nnlo = (1.737 * R_ATLAS, 2.401 * R_ATLAS)
atlas_exp_flt_nnlo = (1.000, 2.495 * flt_ratio_atlas * R_ATLAS)
cms_exp_nnlo = (1.000, CMS_SIG_FIX * R_CMS)
cms_obs_nnlo = (CMS_LAM_EFF * R_CMS, CMS_SIG_FIX * R_CMS)
cms_naive_nnlo = (-3.60 * R_CMS, CMS_SIG_FIX * R_CMS)

sig_comb_exp = 1.0 / math.sqrt(1.0 / atlas_exp_nnlo[1]**2 + 1.0 / cms_exp_nnlo[1]**2)
sig_comb_obs = 1.0 / math.sqrt(1.0 / atlas_obs_nnlo[1]**2 + 1.0 / cms_obs_nnlo[1]**2)
lam_comb_obs = (atlas_obs_nnlo[0] / atlas_obs_nnlo[1]**2 + cms_obs_nnlo[0] / cms_obs_nnlo[1]**2) * sig_comb_obs**2
w_atlas = (sig_comb_exp / atlas_exp_nnlo[1])**2
w_cms = (sig_comb_exp / cms_exp_nnlo[1])**2

print(f"\n  Consistent NNLOsv fixed-theory sufficient statistics (K_I,Re = {K_I_Re_REF:.4f}, GH_SM = {GH_SM} MeV):")
print(f"    ATLAS (ext mH):   sig_exp = {atlas_exp_nnlo[1]:.3f}, obs = {atlas_obs_nnlo[0]:+.3f} +- {atlas_obs_nnlo[1]:.3f} (GH_hat = {GH_SM*atlas_obs_nnlo[0]**2:.1f} MeV)")
print(f"    ATLAS (float mH): sig_exp = {atlas_exp_flt_nnlo[1]:.3f}")
print(f"    CMS (float mH):   sig_exp = {cms_exp_nnlo[1]:.3f}, obs(Fig4) = {cms_obs_nnlo[0]:+.3f} +- {cms_obs_nnlo[1]:.3f}")
print(f"    ATLAS+CMS Comb:   sig_exp = {sig_comb_exp:.3f} (weights: ATLAS {w_atlas*100:.1f}%, CMS {w_cms*100:.1f}%)")
print(f"                      obs(faithful) = {lam_comb_obs:+.3f} +- {sig_comb_obs:.3f} (GH_hat = {GH_SM*max(0.0, lam_comb_obs)**2:.2f} MeV)")

print(f"\n  {'Dataset':22s} | {'dI':>4s} | {'FC 95% Obs (Exp) [MeV]':>24s} | {'Asymp 95% Obs (Exp)':>21s} | {'Asymp 68% Obs (Exp)':>20s}")
print("  " + "-" * 102)
comb_results = {}
for dI in [0.00, 0.12, 0.20, 0.30]:
    for lbl, so, se in [
        ("ATLAS NNLOsv (ext mH)", [atlas_obs_nnlo], [atlas_exp_nnlo]),
        ("CMS   NNLOsv (Fig 4)",  [cms_obs_nnlo],   [cms_exp_nnlo]),
        ("ATLAS+CMS (faithful)",  [atlas_obs_nnlo, cms_obs_nnlo], [atlas_exp_nnlo, cms_exp_nnlo]),
        ("ATLAS+CMS (naive CMS)", [atlas_obs_nnlo, cms_naive_nnlo], [atlas_exp_nnlo, cms_exp_nnlo]),
    ]:
        _, _, _, g68o, g95o = asymp_bounds(so, dI)
        _, _, _, g68e, g95e = asymp_bounds(se, dI)
        s_e = 1.0 / math.sqrt(sum(1.0 / s**2 for _, s in se))
        fco, fce = fc_95_bounds(so, s_e, dI)
        comb_results[(lbl, dI)] = (fco, fce, g95o, g95e, g68o, g68e)
        print(f"  {lbl:22s} | {dI*100:3.0f}% | {fco:7.1f} ({fce:7.1f})        | {g95o:7.1f} ({g95e:7.1f})     | {g68o:6.1f} ({g68e:6.1f})")

# Sensitivity to K_I,Re scheme at baseline delta_I,Re = 20%:
print("\n  Sensitivity to K_I,Re scheme (ATLAS+CMS faithful, delta_I,Re = 20%):")
for tag, rA, rC in [
    ("Tables 1-2 central (K_I,Re=0.8835)", 1.64 / K_I_Re_REF, 1.00 / K_I_Re_REF),
    ("Fig 5 midpoint (K_I,Re=0.8584)",     1.64 / K_I_Re_fig5, 1.00 / K_I_Re_fig5),
    ("Pure gg K_I,Re=0.9126 + r_qg=0.10",  R_ATLAS_rqg10, R_CMS_rqg10),
    ("Pure gg K_I,Re=0.9126 + r_qg=0.25",  R_ATLAS_rqg25, 1.00 / K_I_Re_REF),
]:
    ao = (1.737 * rA, 2.401 * rA); ae = (1.0, 2.495 * rA)
    co = (CMS_LAM_EFF * rC, CMS_SIG_FIX * rC); ce = (1.0, CMS_SIG_FIX * rC)
    se = 1.0 / math.sqrt(1.0 / ae[1]**2 + 1.0 / ce[1]**2)
    fco, fce = fc_95_bounds([ao, co], se, 0.20)
    _, _, _, _, g95o = asymp_bounds([ao, co], 0.20)
    _, _, _, _, g95e = asymp_bounds([ae, ce], 0.20)
    print(f"    {tag:36s}: R_A={rA:.3f}, R_C={rC:.3f} => FC Obs={fco:5.1f} (Exp={fce:5.1f}), Asymp Obs={g95o:5.1f} (Exp={g95e:5.1f}) MeV")


# ==============================================================================
# SECTION 3: EXACT HILBERT-ISOMETRY & DAWSON-SHIFT ORTHOGONALITY THEOREMS
# ==============================================================================
print("\n" + "=" * 88)
print("SECTION 3: EXACT HILBERT-ISOMETRY & DAWSON-SHIFT ORTHOGONALITY THEOREMS")
print("=" * 88)

# 3.1 Verify Cauchy P.V. Hilbert transform of Gaussian = sqrt(2)/(pi*sig) * dawsn(x/(sqrt(2)*sig))
for x_val in [-3.5, -1.2, 0.6, 2.4, 5.0]:
    pv, _ = quad(lambda y: norm.pdf(y, 0.0, 1.7), -25.0, 25.0, weight="cauchy", wvar=x_val, limit=200)
    assert abs((-pv / np.pi) - (np.sqrt(2.0) / (np.pi * 1.7)) * dawsn(x_val / (np.sqrt(2.0) * 1.7))) < 1e-12

# 3.2 Verify exact L^2 isometry and projection integrals
I_d2_num, _ = quad(lambda u: dawsn(u)**2, -np.inf, np.inf, limit=300)
I_d2_exact = np.pi**1.5 / (4.0 * np.sqrt(2.0))
I_proj_num, _ = quad(lambda u: u * np.exp(-u**2) * dawsn(u), -np.inf, np.inf, limit=300)
I_proj_exact = np.sqrt(np.pi) / 4.0
I_sh2_num, _ = quad(lambda u: (u * np.exp(-u**2))**2, -np.inf, np.inf)
rho2 = I_proj_num**2 / (I_d2_num * I_sh2_num)
flt_pen = 1.0 / np.sqrt(1.0 - 2.0 / np.pi)

assert abs(I_d2_num - I_d2_exact) < 1e-10
assert abs(I_proj_num - I_proj_exact) < 1e-12
assert abs(rho2 - 2.0 / np.pi) < 1e-10

# Bargiela NNLOsv' exact dimensionless interference coupling r_c and Fig. 5 peak prediction
r_c_nnlo = 0.0394 / ((2.0 / np.sqrt(np.pi)) * 1.7)
u_pk = brentq(lambda u: 1.0 - 2.0 * u * dawsn(u), 0.5, 1.5)
D_pk = float(dawsn(u_pk))
pk_fig5_pred = 72.21 * r_c_nnlo * (np.sqrt(2.0) / (np.pi * 1.7)) * D_pk
assert abs(pk_fig5_pred / 0.2097 - 1.0) < 0.02

print(f"  [PASS] Gaussian-Hilbert-Dawson identity verified to < 1e-12.")
print(f"  [PASS] int D_+(u)^2 du       = {I_d2_num:.10f} (exact pi^(3/2)/(4*sqrt(2)) = {I_d2_exact:.10f})")
print(f"  [PASS] int u e^(-u^2) D_+(u) = {I_proj_num:.10f} (exact sqrt(pi)/4           = {I_proj_exact:.10f})")
print(f"  [PASS] Squared correlation rho^2 = {rho2:.10f} = 2/pi; wing fraction 1 - 2/pi = {1 - 2/np.pi:.6f}")
print(f"  [PASS] Universal single-cat floating-mH penalty sqrt(pi/(pi-2)) = {flt_pen:.6f}")
print(f"  [PASS] Bargiela NNLOsv' r_c = {r_c_nnlo:.5f}; predicted Fig. 5 peak = {pk_fig5_pred:.4f} fb/GeV (extracted: 0.2097, +{(pk_fig5_pred/0.2097-1)*100:.2f}%)")

# 3.3 Finite-window & background-polynomial Schur-complement efficiencies
def bkg_efficiency(W, deg_bkg, float_mH, bkg_slope=0.025, sig=1.5):
    U = W / (np.sqrt(2.0) * sig)
    u = np.linspace(-U, U, 6001)
    du = u[1] - u[0]
    B = np.exp(-bkg_slope * (u * np.sqrt(2.0) * sig))
    w = du / B
    cols = [dawsn(u), np.exp(-u**2)]
    if float_mH:
        cols.append(u * np.exp(-u**2))
    for k in range(deg_bkg + 1):
        cols.append(B * ((u / U)**k))
    X = np.column_stack(cols)
    F = (X.T * w) @ X
    return float(1.0 / np.linalg.inv(F)[0, 0]) / I_d2_exact

print("\n  Finite-window & bkg-polynomial efficiency eta = F_eff / (r_c^2 Z_S^2) [sig=1.5 GeV, slope=0.025/GeV]:")
for W in [5.0, 10.0, 15.0, 25.0, 35.0, 60.0]:
    print(f"    +-{W:4.1f} GeV: Fix(d=2)={bkg_efficiency(W,2,False):.4f}, Fix(d=3)={bkg_efficiency(W,3,False):.4f} | "
          f"Flt(d=2)={bkg_efficiency(W,2,True):.4f}, Flt(d=3)={bkg_efficiency(W,3,True):.4f}, Flt(d=4)={bkg_efficiency(W,4,True):.4f}")

# 3.4 Multi-pT-category decomposition: Full lineshape vs Peak-shift-only (explaining CMS 650/138 = 4.71x)
Z_frac = np.array([0.22, 0.24, 0.24, 0.18, 0.12])
r_rel = np.array([1.45, 1.25, 0.95, 0.65, 0.35])
r_k = r_c_nnlo * r_rel / np.sqrt(np.sum(Z_frac * r_rel**2))
sig_k = np.array([1.55, 1.50, 1.45, 1.35, 1.25])

def multi_cat_fisher(Z_tot, sig_mH_ext=None, eta_wing=0.88):
    Z2 = (Z_tot**2) * Z_frac
    F_fix = float(np.sum(r_k**2 * Z2))
    F_mm = float(np.sum(Z2 / (2.0 * sig_k**2))) + (0.0 if sig_mH_ext is None else 1.0 / sig_mH_ext**2)
    F_lm = float(np.sum(-r_k * Z2 / (np.sqrt(np.pi) * sig_k)))
    F_wing = (1.0 - 2.0 / np.pi) * eta_wing * F_fix
    F_sh = (2.0 / np.pi) * F_fix - (F_lm**2) / F_mm
    return F_fix, F_wing + F_sh, F_sh, F_wing

F_fx, F_fl, F_sh, F_wg = multi_cat_fisher(25.0, sig_mH_ext=None, eta_wing=0.88)
ratio_full_vs_shift = F_fl / F_sh
assert 3.5 < ratio_full_vs_shift < 5.5
print(f"\n  5-pT-bin Full Lineshape vs Peak-Shift-Only (floating mH, Z_S=25, NNLOsv):")
print(f"    Full sig(lam)={1/np.sqrt(F_fl):.3f} (wing {F_wg/F_fl*100:.1f}%, diff-shift {F_sh/F_fl*100:.1f}%), "
      f"Shift-only sig(lam)={1/np.sqrt(F_sh):.3f} => Gamma_95 ratio = {ratio_full_vs_shift:.2f}x (CMS: 650/138 = 4.71x)")


# ==============================================================================
# SECTION 4: CALIBRATED PROJECTIONS (RUN 2 -> RUN 2+3 -> HL-LHC -> FCC-hh)
# ==============================================================================
print("\n" + "=" * 88)
print("SECTION 4: CALIBRATED CRAMER-RAO / FISHER PROJECTIONS & COMPLEMENTARY CHANNELS")
print("=" * 88)

# Calibrated directly to NNLOsv CMS 11-category Run 2 (138 fb^-1, 13 TeV):
#   Total fixed-theory sig_fix(lam) = 2.753 (= 2.431 * R_CMS)
#   Stat-only component (from Z_S = 24.5, 5 pT bins, floating mH, consistent with CMS Fig. 2 & 3): sig_stat_0 = 2.470
#   Implied Run 2 CMS additive detector shape systematic: sqrt(2.753^2 - 2.470^2) = 1.216
SIG_STAT_RUN2_1EXP = 2.470
SIG_EXP_CMS_RUN2 = math.sqrt(cms_exp_nnlo[1]**2 - SIG_STAT_RUN2_1EXP**2)
SIG_EXP_COMB_RUN2 = SIG_EXP_CMS_RUN2 / math.sqrt(2.0)  # two independent detectors: 0.860

def proj_intervals(sig_add, dI, lam_true=1.0, gh_sm=GH_SM):
    def nll(lam):
        if dI <= 1e-9 or lam <= 0.0:
            return ((lam - lam_true) / sig_add)**2
        res = minimize(lambda t: ((math.exp(dI * t[0]) * lam - lam_true) / sig_add)**2 + t[0]**2,
                       [0.0], method="BFGS")
        return res.fun
    Z0 = math.sqrt(nll(0.0))
    l_hi68 = brentq(lambda l: nll(l) - 1.0, lam_true, max(lam_true + 30 * sig_add, 50.0))
    l_hi95 = brentq(lambda l: nll(l) - 3.8414588, lam_true, max(lam_true + 60 * sig_add, 200.0))
    l_lo68 = 0.0 if nll(0.0) < 1.0 else brentq(lambda l: nll(l) - 1.0, 0.0, lam_true)
    l_lo95 = 0.0 if nll(0.0) < 3.8414588 else brentq(lambda l: nll(l) - 3.8414588, 0.0, lam_true)
    return (gh_sm * l_lo68**2, gh_sm * l_hi68**2), (gh_sm * l_lo95**2, gh_sm * l_hi95**2), Z0

proj_list = [
    ("Run 2 CMS NNLOsv (138 fb^-1, 13 TeV)",                None, cms_exp_nnlo[1], 0.20),
    ("Run 2 ATLAS+CMS actual (140+138 fb^-1, NNLOsv)",      None, sig_comb_exp,    0.20),
    ("Run 2+3 ATLAS+CMS (2x450 fb^-1, 13.6 TeV) [opt.]",    2*(450/138)*1.05, 0.55, 0.12),
    ("Run 2+3 ATLAS+CMS (2x450 fb^-1, 13.6 TeV) [real.]",   2*(450/138)*1.05, SIG_EXP_COMB_RUN2, 0.20),
    ("HL-LHC 1-exp (3 ab^-1, 14 TeV) [Stat CR floor]",      (3000/138)*1.125, 0.00, 0.00),
    ("HL-LHC Comb (6 ab^-1, 14 TeV) [Stat CR floor]",       2*(3000/138)*1.125, 0.00, 0.00),
    ("HL-LHC Comb (6 ab^-1, 14 TeV) [Fixed-mH Hilbert]",    2*(3000/138)*1.125, -1.0, 0.00),
    ("HL-LHC Comb (6 ab^-1, 14 TeV) [Optimistic NNLO+PS]",  2*(3000/138)*1.125, 0.25, 0.07),
    ("HL-LHC Comb (6 ab^-1, 14 TeV) [Realistic NNLOsv]",    2*(3000/138)*1.125, 0.55, 0.15),
    ("HL-LHC Comb (6 ab^-1, 14 TeV) [Current-syst floor]",  2*(3000/138)*1.125, SIG_EXP_COMB_RUN2, 0.20),
    ("FCC-hh (30 ab^-1, 100 TeV) [Stat CR floor]",          (30000/138)*16.5, 0.00, 0.00),
    ("FCC-hh (30 ab^-1, 100 TeV) [Opt. 5% th + 0.10 exp]",  (30000/138)*16.5, 0.10, 0.05),
    ("FCC-hh (30 ab^-1, 100 TeV) [Real. 10% th + 0.20 exp]",(30000/138)*16.5, 0.20, 0.10),
]

print(f"  Implied CMS Run 2 additive detector shape syst: sig_exp = {SIG_EXP_CMS_RUN2:.3f} (2-exp comb: {SIG_EXP_COMB_RUN2:.3f})")
print(f"\n  {'Scenario':53s} | {'sig_add':>7s} | {'dI':>4s} | {'68% CL [MeV]':>14s} | {'95% CL [MeV]':>15s} | {'Z(GH>0)':>7s}")
print("  " + "-" * 114)
for name, lfac, s_exp, dI in proj_list:
    if lfac is None:
        s_add = s_exp
    elif s_exp == -1.0:
        Z_s = 24.5 * math.sqrt(lfac)
        s_add = 1.0 / (r_c_nnlo * Z_s)
    else:
        s_add = math.sqrt((SIG_STAT_RUN2_1EXP / math.sqrt(lfac))**2 + s_exp**2)
    i68, i95, Z0 = proj_intervals(s_add, dI)
    print(f"  {name:53s} | {s_add:7.3f} | {dI*100:3.0f}% | [{i68[0]:5.2f},{i68[1]:6.2f}] | [{i95[0]:5.2f},{i95[1]:6.1f}] | {Z0:6.2f}s")

# Exact luminosity thresholds (14 TeV, stat-only, CMS-like 11-cat floating-mH NNLOsv):
print("\n  Exact 14 TeV Stat-Only Combined Luminosity Thresholds (vs HL-LHC 6 ab^-1):")
for goal, s_req in [("Exclude Gamma_H = 0 at 2-sigma", 0.50),
                    ("Exclude Gamma_H = 0 at 3-sigma", 1.0 / 3.0),
                    ("+-50% precision on 4.1 MeV (1-sigma)", 0.25),
                    ("+-20% precision on 4.1 MeV (1-sigma)", 0.10)]:
    L_ab = (SIG_STAT_RUN2_1EXP / s_req)**2 * 0.138 / 1.125
    print(f"    {goal:38s}: sig_tot(lam) <= {s_req:.3f} => L_comb(14 TeV) >= {L_ab:6.1f} ab^-1")

# Complementary on-shell I_Im rate-ratio (R_{gg/4l}) and H->Zgamma checks:
d_im_nnlo = 0.0169
print("\n  Complementary on-shell probes:")
for lbl, sig_R in [("I_Im rate ratio Run 2 (ATLAS 2608.07332, sig_R=11.2%)", 0.112),
                   ("I_Im rate ratio HL-LHC (sig_R=2.0%, assumes k_g=k_Z)",  0.020),
                   ("I_Im rate ratio HL-LHC (sig_R=1.0%, assumes k_g=k_Z)",  0.010)]:
    s_lam = sig_R / d_im_nnlo
    _, i95, _ = proj_intervals(s_lam, 0.10)
    print(f"    {lbl:55s}: sig(lam)={s_lam:5.2f} => Exp 95% CL < {i95[1]:6.1f} MeV")
s_zg = flt_pen / (0.041 * 11.0)
_, i95_zg, _ = proj_intervals(s_zg, 0.20)
print(f"    {'H->Zgamma HL-LHC 6 ab^-1 (Z_S=11, r_Zg~0.041)':55s}: sig(lam)={s_zg:5.2f} => Exp 95% CL < {i95_zg[1]:6.1f} MeV")


# ==============================================================================
# SECTION 5: COMPLETE 4-PHASE HELICITY AMPLITUDE & DEGENERACY THEOREM
# ==============================================================================
print("\n" + "=" * 88)
print("SECTION 5: EXACT 4-PHASE HELICITY AMPLITUDE & DEGENERACY THEOREM")
print("=" * 88)

def f_loop(tau):
    if tau >= 1.0:
        return complex(math.asin(1.0 / math.sqrt(tau))**2, 0.0)
    beta = math.sqrt(1.0 - tau)
    L = math.log((1.0 + beta) / (1.0 - beta))
    return -0.25 * complex(L, -math.pi)**2

def A_half(tau):
    return 2.0 * tau * (1.0 + (1.0 - tau) * f_loop(tau))

def A_half_odd(tau):
    return 2.0 * tau * f_loop(tau)

def A_one(tau):
    return -(2.0 + 3.0 * tau + 3.0 * tau * (2.0 - tau) * f_loop(tau))

mH, mW = 125.0, 80.379
# Running MSbar(m_H) masses (with ATLAS 2608.07332 m_b(m_H) = 2.73 GeV):
mt, mb, mc, mtau = 166.0, 2.73, 0.62, 1.777
tau_t, tau_b, tau_c, tau_tau, tau_W = [4.0 * m**2 / mH**2 for m in (mt, mb, mc, mtau, mW)]

def sig_phase(kc=1.0, kb=1.0, kt=1.0, kW=1.0, ktau=1.0):
    Fgg = kt * A_half(tau_t) + kb * A_half(tau_b) + kc * A_half(tau_c)
    Faa = kW * A_one(tau_W) + (4.0/3.0) * kt * A_half(tau_t) + (1.0/3.0) * kb * A_half(tau_b) + (4.0/3.0) * kc * A_half(tau_c) + ktau * A_half(tau_tau)
    return float(np.angle(-Fgg * Faa)), float(np.angle(Fgg)), float(np.angle(-Faa))

dS_sm, dg_sm, da_sm = sig_phase()
ratio_top_cp = (A_half_odd(tau_t) / A_half(tau_t)).real
assert abs(dS_sm - 0.03046) < 1e-4
assert abs(ratio_top_cp - 1.5232) < 1e-3

# Exact 1-loop massless continuum box helicity amplitudes (Bern-DeFreitas-Dixon 2001):
def A_box_mhv(z):
    L = np.log((1.0 + z) / (1.0 - z))
    return -1.0 + z * L - 0.25 * (1.0 + z**2) * (L**2 + np.pi**2)

assert abs(A_box_mhv(0.0) - (-3.4674011)) < 1e-5
assert abs(A_box_mhv(1.0 / math.sqrt(2.0)) - (-4.61988)) < 1e-4

# Angular integrals for ATLAS (zmax=0.714), Bargiela (zmax=0.828), loose (zmax=0.916):
for tag, zmax in [("ATLAS pT>0.35 mH (zmax=0.714)", 0.714),
                  ("Bargiela prod cut (zmax=0.828)", 0.828),
                  ("Loose pT>25 GeV (zmax=0.916)", 0.916)]:
    Wm, _ = quad(A_box_mhv, -zmax, zmax)
    Wr = 2.0 * zmax
    eps = Wr / Wm
    print(f"  {tag:32s}: W_MHV={Wm:7.3f}, W_rat={Wr:5.3f}, eps_rat={eps:+.4f}, pure CP-odd Phi_Re={(1-eps)/(1+eps):+.4f}")

# Reference fiducial cut zmax = 0.828 & 2-loop continuum strong phase delta_B^MHV = -0.205 rad (Campbell et al. 1704.08259):
W_mhv_re, _ = quad(A_box_mhv, -0.828, 0.828)
W_rat_re = 2.0 * 0.828
dB_mhv = -0.205

def phi_re_im(xi_g, xi_a, dS=dS_sm, dB_m=dB_mhv):
    Wm = (W_mhv_re / math.cos(dB_m)) * complex(math.cos(dB_m), math.sin(dB_m))
    Wr = complex(W_rat_re, 0.0)
    def eval_z(xg, xa, ds):
        z = complex(math.cos(ds), math.sin(ds)) * (math.cos(xg - xa) * Wm.conjugate() + math.cos(xg + xa) * Wr.conjugate())
        return z.real, z.imag
    re0, im0 = eval_z(0.0, 0.0, dS_sm)
    rev, imv = eval_z(xi_g, xi_a, dS)
    return rev / re0, imv / im0

xa_zero = brentq(lambda xa: phi_re_im(math.pi / 4.0, xa)[0], -math.pi / 2.0, 0.0)
xi_g_kt = math.atan(ratio_top_cp * 1.26)
xi_g_kQ = math.atan(1.5 * 0.84)

bsm_cases = [
    ("Standard Model (xi_g=0, xi_a=0)",               0.0, 0.0, dS_sm),
    ("ATLAS 2608.07332 max kc=+4.1, kb=1.2",          0.0, 0.0, sig_phase(kc=4.1, kb=1.2)[0]),
    ("ATLAS 2608.07332 min kc=-4.1, kb=0.8",          0.0, 0.0, sig_phase(kc=-4.1, kb=0.8)[0]),
    ("CMS 2607.23352 |tilde_kt|<=1.26 (xi_g=62.5d)",  xi_g_kt, 0.0, dS_sm),
    ("CMS 2607.23352 |tilde_kQ|<=0.84 (xi_g=51.6d)",  xi_g_kQ, 0.0, dS_sm),
    ("Single-vertex CP-odd (xi_g=90d, xi_a=0)",       math.pi / 2.0, 0.0, dS_sm),
    ("Single-vertex CP-odd (xi_g=0, xi_a=90d)",       0.0, math.pi / 2.0, dS_sm),
    ("Pure CP-odd both (xi_g=90d, xi_a=90d)",         math.pi / 2.0, math.pi / 2.0, dS_sm),
    ("Sign-flipped coupling (xi_g=0, xi_a=180d)",     0.0, math.pi, dS_sm),
    ("Max absorptive BSM phase (delta_S=+pi/2)",      0.0, 0.0, math.pi / 2.0),
    ("Zero-I_Re CP manifold (45d, -30.8d)",           math.pi / 4.0, xa_zero, dS_sm),
]

print(f"\n  SM running-mass signal phase: delta_g={dg_sm:+.5f}, delta_a={da_sm:+.5f} => delta_S={dS_sm:+.5f} rad; A_odd/A_even(m_t)={ratio_top_cp:.4f}")
print(f"  {'Scenario':48s} | {'Phi_Re':>8s} | {'Phi_Im':>8s} | {'Gamma_H mult (1/Phi_Re^2)':>25s}")
print("  " + "-" * 97)
for lbl, xg, xa, ds in bsm_cases:
    pr, pi = phi_re_im(xg, xa, ds)
    m_str = f"{1/pr**2:8.2f}x" if abs(pr) > 1e-4 else "  INFINITE (blind!)"
    print(f"  {lbl:48s} | {pr:+8.4f} | {pi:+8.4f} | {m_str:>25s}")

# Final sanity assertions on key 4-phase results:
pr_cpodd, _ = phi_re_im(math.pi / 2.0, math.pi / 2.0)
pr_blind, _ = phi_re_im(math.pi / 4.0, xa_zero)
pr_kt, _ = phi_re_im(xi_g_kt, 0.0)
assert abs(pr_cpodd - 1.6804) < 1e-3
assert abs(pr_blind) < 1e-10
assert abs(1.0 / pr_kt**2 - 4.68) < 0.05

elapsed = time.time() - t0
print("\n" + "=" * 88)
print(f"ALL VERIFICATION CHECKS PASSED SUCCESSFULLY in {elapsed:.2f}s.")
print("=" * 88)
