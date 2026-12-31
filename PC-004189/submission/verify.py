#!/usr/bin/env python3
"""
Self-contained verification script for Physics Commons problem PC-004189
(Revision Round 2, addressing GitHub issue #11769 Round-2 reviewer requests):
  "Total decay width of the 125 GeV Higgs boson and beyond-Standard-Model
   deviations from 4.1 MeV"

Dependencies: Python 3 stdlib, numpy, scipy only. No network access.
Runtime: ~15-30 seconds. Exits 0 if all mathematical identities, literature
benchmarks, and reconciled numerical ranges in SOLUTION.md and CHANGES.md pass.

Provenance of embedded primary data (all directly downloaded and inspected):
  - Bargiela et al., Eur. Phys. J. C 83, 174 (2023) [arXiv:2212.06287]:
      Eqs. (5)-(6), Eqs. (20)-(22), Tables 1-3, Fig. 3 (SB_sv_validation_gg.pdf vs
      SB_sv_validation_nlo.pdf, unsmeared fb/MeV), and Fig. 5 (SB_smeared_Re.pdf).
  - Buccioni & Devoto, LHCHWG-2026-003 (2026) [arXiv:2606.05309]:
      Table 1 (13 TeV and 13.6 TeV fiducial cross sections).
  - ATLAS Collaboration, CERN-EP-2026-261 (2026) [arXiv:2609.19948]:
      Text (K_S=1.4, K_I=1.64 +- 39%, mu=1.08 +- 0.12, m_H=124.94 +- 0.18 GeV,
      obs/exp 95% CL < 307/258 MeV, stat-only < 105/87 MeV), plus vector-extracted
      histograms/curves from fig_01.pdf, fig_02a/b.pdf, and fig_03.pdf.
  - CMS Collaboration, CERN-EP-2026-211 (2026) [arXiv:2609.01385]:
      Text (Sherpa NLO K_I=1.00 +- 7%, obs/exp 95% CL < 92/138 MeV, mass-shift
      exp < 650 MeV, unconstrained lambda = -3.6 +2.5/-2.4), plus vector-extracted
      points/curves from Figure_001.pdf, Figure_002.pdf, Figure_003.pdf, and
      Figure_004.pdf (points, vertical MC error bars, and +-1/2 sigma bands).
  - CMS Collaboration, JHEP 07 (2021) 027 [arXiv:2103.06956] (CMS-HIG-19-015):
      Tables 2, 3 & 5 (all 30 ggH and 14 VBF/VH-had Run 2 categories: expected
      signal yields, ggH fractions, sigma_eff, S/(S+B)) and Fig. 16 (mu stat).
  - Dixon & Li, PRL 111, 111802 (2013) [arXiv:1305.3854]:
      Vector-extracted Fig. 4 (dMvspTh.eps) fixed-order NLO+1L qg p_T dependence.
  - Cieri, Coradeschi, de Florian & Fidanza, PRD 96, 054003 (2017) [arXiv:1706.07331]:
      Vector-extracted Figs. 5 & 7 (arXiv files Fig4.pdf, Fig5.pdf) NLO+NLL q_T-resummed mass-shift dependence.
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
from scipy.stats import norm, chi2 as chi2_dist

t0 = time.time()

GH_SM = 4.10  # YR4 / ATLAS / CMS text SM Higgs width [MeV]


# ==============================================================================
# SECTION 1: PERTURBATIVE K_{I,Re} vs K_{I,Im} AUDIT, CMS/BARGIELA AMPLITUDE
#            RECONCILIATION, AND ATLAS 2-CATEGORY FISHER DECOMPOSITION
# ==============================================================================
print("=" * 94)
print("SECTION 1: PERTURBATIVE K_{I,Re} vs K_{I,Im} AUDIT & CMS/ATLAS/BARGIELA AMPLITUDE AUDIT")
print("=" * 94)

# 1.1 Exact printed numbers from Bargiela et al. (2212.06287) and Buccioni & Devoto (2606.05309)
sigS_NLO_13, sigI_NLO_13 = 55.18, -0.72       # 2606.05309 Table 1 (13 TeV)
sigS_NNLO_13, sigI_NNLO_13 = 70.17, -1.18
sigS_NLO_136, sigI_NLO_136 = 58.92, -0.77     # 2606.05309 Table 1 (13.6 TeV)
sigS_NNLO_136, sigI_NNLO_136 = 74.90, -1.27
sigS_NLO_B, sigI_NLO_B = 58.12, -0.72         # 2212.06287 Eqs. (20)-(22) (13.6 TeV)
sigS_NNLOsvp_B, sigI_NNLOsv_B = 72.21, -1.21
dm_G_NLO, dm_G_NNLOsv, dm_G_NNLOsvp = -55.2, -46.0, -39.4   # Table 1 (MeV, sigma=1.7 GeV)
dm_M_NLO, dm_M_NNLOsv, dm_M_NNLOsvp = -81.2, -67.7, -58.0   # Table 2 (MeV)

K_I_Im_13 = sigI_NNLO_13 / sigI_NLO_13         # 1.6389
K_I_Im_136 = sigI_NNLO_136 / sigI_NLO_136      # 1.6494
K_I_Im_B = sigI_NNLOsv_B / sigI_NLO_B          # 1.6806
dI_ATLAS_formula = (1.64 - 1.00) / 1.64        # 0.3902

# Central-scale (mu = m_gg/2) NNLOsv/NLO ratio for I_Re:
K_I_Re_mom = (dm_M_NNLOsvp / dm_M_NLO) * ((sigS_NNLOsvp_B + sigI_NNLOsv_B) / (sigS_NLO_B + sigI_NLO_B))
K_I_Re_gau = (dm_G_NNLOsvp / dm_G_NLO) * ((sigS_NNLOsvp_B + sigI_NNLOsv_B) / (sigS_NLO_B + sigI_NLO_B))

# Fig. 5 (SB_smeared_Re.pdf, band midpoint over 120-130 GeV):
IRe_int_NLO_fig5, IRe_int_NNLO_fig5 = 1.7590, 1.5100
IRe_int_NNLO_lo, IRe_int_NNLO_hi = 1.3336, 1.6865
K_I_Re_fig5 = IRe_int_NNLO_fig5 / IRe_int_NLO_fig5
scale_unc_IRe_fig5 = 0.5 * (IRe_int_NNLO_hi - IRe_int_NNLO_lo) / IRe_int_NNLO_fig5

# Direct vector extraction of Bargiela Fig. 3 (SB_sv_validation_gg.pdf vs SB_sv_validation_nlo.pdf,
# unsmeared parton-level d(sigma)/dm_gg on m_gg - m_H in [-20, +20] MeV, units fb/MeV):
#   NLOsv (red) band-edge avg p2p: pure gg = 0.3706 fb/MeV (avg of 0.3670, 0.3742),
#   full gg+LO qg = 0.2855 fb/MeV (avg of 0.2728, 0.2982) -> ratio = 1.2981, r_qg = 23.0%.
#   Exact NLO (blue) midpoint p2p: pure gg = 0.3722 vs full = 0.2808 fb/MeV -> ratio = 1.3255, r_qg = 24.6%
#   (pure antisymmetric I_Re component gives 1.33-1.37).
p2p_gg_fig3  = 0.5 * (0.3670 + 0.3742)
p2p_nlo_fig3 = 0.5 * (0.2728 + 0.2982)
ratio_gg_over_nlo_B = p2p_gg_fig3 / p2p_nlo_fig3   # 1.2981 (NLOsv); exact NLO blue = 1.3255
ratio_gg_over_nlo_exact = 0.3722 / 0.2808          # 1.3255 (exact NLO blue midpoint)
r_qg_bargiela = 1.0 - 1.0 / ratio_gg_over_nlo_B    # 0.2296 (~23.0%)
r_qg_bargiela_exact = 1.0 - 1.0 / ratio_gg_over_nlo_exact  # 0.2456 (~24.6%)
K_I_Re_gg = 1.0 + (1.0 - r_qg_bargiela) * (K_I_Re_mom - 1.0)  # 0.9103

K_I_Re_REF = K_I_Re_mom   # 0.8835
R_ATLAS = 1.64 / K_I_Re_REF
R_CMS_A = 1.00 / K_I_Re_REF  # Scheme A (CMS/Sherpa-matched NNLOsv)
R_ATLAS_rqg10 = (1.64 - 0.10) / (K_I_Re_gg - 0.10)
R_CMS_rqg10   = (1.00 - 0.10) / (K_I_Re_gg - 0.10)
R_ATLAS_rqg23 = (1.64 - r_qg_bargiela) / (K_I_Re_gg - r_qg_bargiela)

# Dimensionless real-interference couplings r_c = C_{I,Re}/sigma_S:
r_c_B_nnlo     = 0.0394 / ((2.0 / np.sqrt(np.pi)) * 1.7)            # 0.02054 (Scheme B: Bargiela NNLOsv'/NNLOsv')
r_c_B_nlo_nlo  = 0.0552 / ((2.0 / np.sqrt(np.pi)) * 1.7)            # 0.02878 (Bargiela NLO/NLO)
r_c_B_nlo_nnlo = r_c_B_nlo_nlo * (sigS_NLO_B / sigS_NNLOsvp_B)      # 0.02316 (Bargiela full NLO / NNLOsv' S)
r_c_B_gg_nlo_nnlo = r_c_B_nlo_nnlo * ratio_gg_over_nlo_B            # 0.03007 (Bargiela PURE-gg NLO / NNLOsv' S!)
r_c_B_gg_nnlo  = r_c_B_gg_nlo_nnlo * K_I_Re_gg                      # 0.02737 (Bargiela PURE-gg NNLOsv / NNLOsv' S)

# Direct vector extraction of CMS Figure_001.pdf (50 bins x 1 GeV on [100, 150] GeV):
#   Int S_ggH = 70.369 fb (vs Buccioni & Devoto 13 TeV NNLO 70.17 fb, +0.3%),
#   Int I     = -0.7230 fb (vs Buccioni & Devoto 13 TeV NLO -0.72 fb, +0.4%; I/S = -1.027%).
#   Hilbert fit I = -r_eff * H[S] + d_im * S gives:
#     [118, 128]: r_eff = 0.02801; [120, 130]: 0.02839; [114, 135]: 0.02997; [100, 150]: 0.03038.
#   Central benchmark r_eff = 0.02877 (verified also in Fig. 2 all-mode 0.0226/0.808=0.0280 & Fig. 3 0.0245/0.808=0.0303).
r_eff_CMS_lo  = 0.02801
r_eff_CMS_mid = 0.02877
r_eff_CMS_hi  = 0.03038

# Reconciled NNLOsv amplitudes for CMS:
#   Scheme A (CMS/Sherpa-matched NNLOsv, retaining Dixon-Li 1-loop qg cancellation):
#     r_c^A = K_{I,Re} * r_eff^CMS = 0.8835 * 0.02877 = 0.02542 (range 0.02475..0.02684)
#   Scheme B (Bargiela-inclusive NNLOsv', enforcing Bargiela's full -23.0% LO qg subtraction):
#     r_c^B = 0.02054, requiring R_CMS^B = r_eff^CMS / r_c^B = 1.4007 (range 1.3637..1.4791)
r_c_A_lo  = r_eff_CMS_lo  * K_I_Re_REF   # 0.02475
r_c_A_mid = r_eff_CMS_mid * K_I_Re_REF   # 0.02542
r_c_A_hi  = r_eff_CMS_hi  * K_I_Re_REF   # 0.02684
R_CMS_B_lo  = r_eff_CMS_lo  / r_c_B_nnlo # 1.3637
R_CMS_B_mid = r_eff_CMS_mid / r_c_B_nnlo # 1.4007
R_CMS_B_hi  = r_eff_CMS_hi  / r_c_B_nnlo # 1.4791

assert abs(K_I_Im_13 - 1.6389) < 1e-3
assert abs(dI_ATLAS_formula - 0.3902) < 1e-3
assert abs(K_I_Re_mom - 0.8835) < 1e-3
assert abs(K_I_Re_gau - 0.8829) < 1e-3
assert abs(K_I_Re_fig5 - 0.8584) < 1e-3
assert abs(scale_unc_IRe_fig5 - 0.1169) < 1e-3
assert abs(ratio_gg_over_nlo_B - 1.2981) < 1e-3
assert abs(r_c_A_mid - 0.02542) < 1e-4
assert abs(R_CMS_B_mid - 1.4007) < 1e-3

print(f"  K_I,Im (13 TeV, 2606.05309 Tab 1)     = {K_I_Im_13:.4f} (ATLAS K_I=1.64; (1.64-1)/1.64 = {dI_ATLAS_formula*100:.2f}%)")
print(f"  K_I,Im (13.6 TeV, 2606.05309 Tab 1)   = {K_I_Im_136:.4f}; Bargiela Eqs.(20)-(22) = {K_I_Im_B:.4f}")
print(f"  K_I,Re (central mu=m/2, 1st-mom Tab2) = {K_I_Re_mom:.4f}; Gaussian-fit Tab1 = {K_I_Re_gau:.4f}")
print(f"  K_I,Re (Fig 5 SB_smeared_Re midpoint) = {K_I_Re_fig5:.4f} (NNLOsv scale unc = +-{scale_unc_IRe_fig5*100:.1f}%)")
print(f"  Bargiela Fig. 3 (unsmeared fb/MeV) gg/(gg+LO qg): NLOsv={ratio_gg_over_nlo_B:.4f} (r_qg={r_qg_bargiela*100:.1f}%, K_I,Re^(gg)={K_I_Re_gg:.4f}); exact NLO={ratio_gg_over_nlo_exact:.4f} (r_qg={r_qg_bargiela_exact*100:.1f}%)")
print(f"  Bargiela r_c: NNLOsv'={r_c_B_nnlo:.5f}, NLO/NNLO={r_c_B_nlo_nnlo:.5f}, pure-gg NLO/NNLO={r_c_B_gg_nlo_nnlo:.5f}, pure-gg NNLOsv={r_c_B_gg_nnlo:.5f}")
print(f"  CMS Fig. 1 NLO r_eff = {r_eff_CMS_mid:.5f} (range {r_eff_CMS_lo:.5f}..{r_eff_CMS_hi:.5f}, Int S=70.37 fb, Int I=-0.723 fb)")
print(f"  Reconciled Amplitude Scheme A (CMS-matched NNLOsv): r_c^A = {r_c_A_mid:.5f} (range {r_c_A_lo:.5f}..{r_c_A_hi:.5f}), R_CMS^A = {R_CMS_A:.4f}")
print(f"  Reconciled Amplitude Scheme B (Bargiela NNLOsv'):   r_c^B = {r_c_B_nnlo:.5f}, R_CMS^B = {R_CMS_B_mid:.4f} (range {R_CMS_B_lo:.4f}..{R_CMS_B_hi:.4f})")
print(f"  ATLAS I_Re inflation ratio R_ATLAS = {R_ATLAS:.4f} (r_qg=0.10: {R_ATLAS_rqg10:.4f}; r_qg=0.23: {R_ATLAS_rqg23:.4f})")

# 1.2 Exact vector-extracted ATLAS fig_01.pdf histograms (20 bins x 0.5 GeV, 120.25..129.75 GeV)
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

dm_mom_inc = (np.sum(ms_20 * (S_tot_20 + I_tot_20)) / np.sum(S_tot_20 + I_tot_20)
              - np.sum(ms_20 * S_tot_20) / np.sum(S_tot_20)) * 1000.0
dS_tot = np.gradient(S_tot_20, ms_20)
dm_lsq_inc = (-np.sum(I_tot_20 * dS_tot) / np.sum(dS_tot**2)) * 1000.0
print(f"  ATLAS fig_01 rescaled by 1/R_ATLAS ({1/R_ATLAS:.4f}): dm_mom={dm_mom_inc/R_ATLAS:+.1f} MeV (Bargiela NNLOsv': -58.0), "
      f"dm_lsq={dm_lsq_inc/R_ATLAS:+.1f} MeV (Bargiela NNLOsv': -39.4)")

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

def H_sig2g(m, p):
    N1, mu1, s1, N2, mu2, s2 = p
    u1 = (m - mu1) / (np.sqrt(2.0) * s1)
    u2 = (m - mu2) / (np.sqrt(2.0) * s2)
    return dm_bin * (N1 * (np.sqrt(2.0) / (np.pi * s1)) * dawsn(u1) + N2 * (np.sqrt(2.0) / (np.pi * s2)) * dawsn(u2))

def fit_cat(S20, I20):
    res = minimize(lambda p: np.sum((sig2g(ms_20, p) - S20)**2),
                   [np.sum(S20)*0.75, 125.0, 1.5, np.sum(S20)*0.25, 124.8, 2.8],
                   bounds=[(0, 2e4), (124, 126), (0.5, 4), (0, 2e4), (123, 126), (1.0, 6)])
    ps = res.x
    X = np.column_stack([-H_sig2g(ms_20, ps), sig2g(ms_20, ps)])
    cf, _, _, _ = np.linalg.lstsq(X, I20, rcond=None)
    return ps, cf

ps_lo, cf_lo = fit_cat(S_lo_20, I_lo_20)
ps_hi, cf_hi = fit_cat(S_hi_20, I_hi_20)
ps_inc, cf_inc = fit_cat(S_tot_20, I_tot_20)
r_at_pub, r_at_nnlo = cf_inc[0], cf_inc[0] / R_ATLAS
ratio_at_pt = cf_lo[0] / cf_hi[0]  # 1.3088 exact ATLAS Sherpa+CSS low/high pT ratio!
assert abs(r_at_pub - 0.03981) < 5e-4 and abs(r_at_nnlo - 0.02145) < 5e-4
assert abs(ratio_at_pt - 1.3088) < 5e-3

m_atlas = np.arange(105.25, 160.0, 0.5)
B_lo_m = B_lo_fn(m_atlas) * dm_bin
B_hi_m = B_hi_fn(m_atlas) * dm_bin

Z_at_lo = float(np.sqrt(np.sum(S_lo_20**2 / (B_lo_fn(ms_20) * dm_bin))))
Z_at_hi = float(np.sqrt(np.sum(S_hi_20**2 / (B_hi_fn(ms_20) * dm_bin))))
Z_at_tot = math.hypot(Z_at_lo, Z_at_hi)
assert abs(Z_at_tot - 13.99) < 0.15

def atlas_2cat_fisher(w_Re=1.0, w_Im=1.0, sig_mH_ext=0.18, sig_PES=0.0):
    z = (m_atlas - 125.0) / 25.0
    eps = 1e-4
    S_lo = sig2g(m_atlas, ps_lo); S_hi = sig2g(m_atlas, ps_hi)
    dS_lo = (sig2g(m_atlas - eps, ps_lo) - sig2g(m_atlas + eps, ps_lo)) / (2 * eps)
    dS_hi = (sig2g(m_atlas - eps, ps_hi) - sig2g(m_atlas + eps, ps_hi)) / (2 * eps)
    I_lo = -w_Re * cf_lo[0] * H_sig2g(m_atlas, ps_lo) + w_Im * cf_lo[1] * S_lo
    I_hi = -w_Re * cf_hi[0] * H_sig2g(m_atlas, ps_hi) + w_Im * cf_hi[1] * S_hi
    dI_lo = -w_Re * cf_lo[0] * (H_sig2g(m_atlas - eps, ps_lo) - H_sig2g(m_atlas + eps, ps_lo)) / (2 * eps) + w_Im * cf_lo[1] * dS_lo
    dI_hi = -w_Re * cf_hi[0] * (H_sig2g(m_atlas - eps, ps_hi) - H_sig2g(m_atlas + eps, ps_hi)) / (2 * eps) + w_Im * cf_hi[1] * dS_hi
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
    return float(np.sqrt(cov[0, 0]))

s_at_stat = atlas_2cat_fisher(1.0, 1.0, sig_mH_ext=1e-6)
s_at_mH   = atlas_2cat_fisher(1.0, 1.0, sig_mH_ext=0.18, sig_PES=0.0)
s_at_fix  = atlas_2cat_fisher(1.0, 1.0, sig_mH_ext=0.18, sig_PES=0.10)
s_at_flt  = atlas_2cat_fisher(1.0, 1.0, sig_mH_ext=None)
s_at_re_stat  = atlas_2cat_fisher(1.0, 0.0, sig_mH_ext=1e-6)
s_at_re_fix   = atlas_2cat_fisher(1.0, 0.0, sig_mH_ext=0.18, sig_PES=0.10)
s_at_im_fix   = atlas_2cat_fisher(0.0, 1.0, sig_mH_ext=0.18, sig_PES=0.10)
s_at_corr_fix = atlas_2cat_fisher(1.0 / R_ATLAS, 1.0, sig_mH_ext=0.18, sig_PES=0.10)

re_share_stat = (s_at_stat / s_at_re_stat)**2
re_share_fix  = (s_at_fix / s_at_re_fix)**2
flt_ratio_atlas = s_at_flt / s_at_fix
corr_ratio_exact = s_at_corr_fix / s_at_fix
assert re_share_stat > 0.98 and re_share_fix > 0.98
assert abs(corr_ratio_exact - R_ATLAS) / R_ATLAS < 0.002

print(f"\n  ATLAS 2-cat Hilbert & Poisson Fisher verification (Z_S = {Z_at_tot:.2f}, lo={Z_at_lo:.2f}, hi={Z_at_hi:.2f}):")
print(f"    ATLAS Hilbert r_c: pub={r_at_pub:.5f} (pT<30: {cf_lo[0]:.5f}, pT>=30: {cf_hi[0]:.5f}, ratio={ratio_at_pt:.4f}) => NNLOsv={r_at_nnlo:.5f} (Bargiela: {r_c_B_nnlo:.5f})")
print(f"    Stat only (mH fixed):       sig(lam) = {s_at_stat:.3f} (fig_03: 1.891; NNLOsv: {s_at_stat*R_ATLAS:.3f} vs 3.510)")
print(f"    + ext mH + PES (0.10 GeV):  sig(lam) = {s_at_fix:.3f} (fig_03: 2.494; NNLOsv: {s_at_fix*R_ATLAS:.3f} vs 4.629)")
print(f"    Floating mH (no ext mH):    sig(lam) = {s_at_flt:.3f} (ratio to ext mH+PES = {flt_ratio_atlas:.4f})")
print(f"    I_Re-only vs I_Im-only:     sig_Re={s_at_re_fix:.3f}, sig_Im={s_at_im_fix:.1f} => I_Re Fisher share = {re_share_fix*100:.2f}% (Stat: {re_share_stat*100:.2f}%)")
print(f"    Exact NNLOsv split scaling (w_Re=1/R_ATLAS, w_Im=1): sig ratio = {corr_ratio_exact:.4f} vs R_ATLAS = {R_ATLAS:.4f}")


# ==============================================================================
# SECTION 2: ATLAS fig_03 & CMS Fig. 4 FULL AUDIT + RECONCILED RUN 2 COMBINATION
#            (COVERING BOTH SCHEME A r_c=0.02542 AND SCHEME B r_c=0.02054)
# ==============================================================================
print("\n" + "=" * 94)
print("SECTION 2: ATLAS fig_03 & CMS Fig. 4 AUDIT + RECONCILED NNLOsv COMBINATION (REQ #2)")
print("=" * 94)

ATLAS_SIG_STAT_EXP = 1.891
ATLAS_SIG_FIX_EXP  = 2.494
ATLAS_SIG_EXP_SYST = math.sqrt(ATLAS_SIG_FIX_EXP**2 - ATLAS_SIG_STAT_EXP**2)  # 1.626
ATLAS_LAM_OBS      = 1.737
ATLAS_SIG_FIX_OBS  = 2.400
assert abs(ATLAS_SIG_FIX_EXP / math.sqrt(1.08) - ATLAS_SIG_FIX_OBS) < 0.002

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

_RNG = np.random.default_rng(20260917)
_ZX  = _RNG.standard_normal(80000)
_ZA  = _RNG.standard_normal(80000)
_ZX2 = _RNG.standard_normal(80000)
_ZA2 = _RNG.standard_normal(80000)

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
        q_sm_med = float(np.median(_fc_q_vec(lam, 1.0 + sig_exp * _ZX2, _ZA2, sig_exp, dI)))
        qt = _fc_q_vec(lam, lam + sig_exp * _ZX, _ZA, sig_exp, dI)
        return float(np.mean(qt >= q_sm_med)) - 0.05

    lo_start = max(0.3, lam_obs)
    l95_obs = brentq(p_obs, lo_start, max(lo_start + 40 * sig_obs, 80.0), xtol=5e-3)
    l95_exp = brentq(p_exp, 1.2, max(1.0 + 40 * sig_exp, 80.0), xtol=5e-3)
    return gh_sm * l95_obs**2, gh_sm * l95_exp**2

# 2.1 Published ATLAS fig_03 benchmark:
_, _, _, _, a_b95_o = asymp_bounds([(ATLAS_LAM_OBS, ATLAS_SIG_FIX_OBS)], 0.398, GH_SM)
_, _, _, _, a_b95_e = asymp_bounds([(1.008, ATLAS_SIG_FIX_EXP)], 0.392, GH_SM)
assert abs(a_b95_o - 319.4) < 1.5 and abs(a_b95_e - 249.8) < 1.5
print(f"  [PASS] Published ATLAS fig_03 benchmark (asymp): Obs={a_b95_o:.1f} (fig_03: 319.4), Exp={a_b95_e:.1f} (fig_03: 249.8) MeV")
print(f"  [PASS] ATLAS published NNLOsv stat/syst split: sig_stat={ATLAS_SIG_STAT_EXP*R_ATLAS:.3f}, sig_exp_syst={ATLAS_SIG_EXP_SYST*R_ATLAS:.3f}, sig_fix={ATLAS_SIG_FIX_EXP*R_ATLAS:.3f}")

# 2.2 Vector-extracted CMS Figure_004.pdf (10 points, expected & observed MC error bars, +-1/2 sigma bands):
gh_cms_exp = np.array([0.94, 4.01, 9.14, 16.28, 25.23, 36.82, 65.49, 82.90, 102.43, 147.58])
cl_cms_exp = np.array([0.4502, 0.5004, 0.5095, 0.4912, 0.4185, 0.3394, 0.1842, 0.1291, 0.0974, 0.0381])
ee_cms_exp = np.array([0.0222, 0.0219, 0.0222, 0.0219, 0.0201, 0.0180, 0.0127, 0.0106, 0.0092, 0.0056])
m1_cms_exp = np.array([0.1306, 0.1637, 0.2018, 0.1623, 0.0988, 0.0621, 0.0275, 0.0254, 0.0148, 0.0042])
p1_cms_exp = np.array([0.8419, 0.8483, 0.8419, 0.8617, 0.7953, 0.7721, 0.6725, 0.5554, 0.4686, 0.2428])
m2_cms_exp = np.array([0.0113, 0.0268, 0.0388, 0.0191, 0.0085, 0.0056, 0.0056, 0.0056, 0.0056, 0.0007])

gh_cms_obs = np.array([0.75, 3.76, 9.02, 16.34, 25.11, 36.38, 65.43, 82.65, 102.18, 147.20])
cl_cms_obs = np.array([0.7558, 0.7495, 0.5596, 0.4580, 0.3479, 0.2456, 0.1242, 0.0607, 0.0360, 0.0198])
eo_cms_obs = np.array([0.0526, 0.0498, 0.0427, 0.0392, 0.0342, 0.0275, 0.0191, 0.0134, 0.0095, 0.0071])

CMS_SIG_EXP = 2.429
CMS_SIG_EXP_CHI2MIN = 2.340

def eval_cms_expected_bands(sig):
    pe, m1, p1, m2 = [], [], [], []
    for l in np.sqrt(gh_cms_exp / GH_SM):
        qt = _fc_q_vec(l, l + sig * _ZX, _ZA, sig, 0.07)
        qsm = _fc_q_vec(l, 1.0 + sig * _ZX2, _ZA2, sig, 0.07)
        pe.append(float(np.mean(qt >= float(np.median(qsm)))))
        m1.append(float(np.mean(qt >= float(np.quantile(qsm, 0.84134)))))
        p1.append(float(np.mean(qt >= float(np.quantile(qsm, 0.15866)))))
        m2.append(float(np.mean(qt >= float(np.quantile(qsm, 0.97725)))))
    pe, m1, p1, m2 = map(np.array, (pe, m1, p1, m2))
    chi2_m = float(np.sum(((pe - cl_cms_exp) / ee_cms_exp)**2))
    return chi2_m, float(np.sqrt(np.mean((pe - cl_cms_exp)**2))), float(np.sqrt(np.mean((m1 - m1_cms_exp)**2))), float(np.sqrt(np.mean((p1 - p1_cms_exp)**2))), float(np.sqrt(np.mean((m2 - m2_cms_exp)**2)))

chi2_e1, rms_e1, rms_m1, rms_p1, rms_m2 = eval_cms_expected_bands(CMS_SIG_EXP)
chi2_e2, rms_e2, _, _, _ = eval_cms_expected_bands(CMS_SIG_EXP_CHI2MIN)
_, c_pub_exp = fc_95_bounds([(0.0, CMS_SIG_EXP)], CMS_SIG_EXP, 0.07, GH_SM)
assert abs(c_pub_exp - 138.0) < 1.0 and chi2_e1 < 16.0 and chi2_e2 < 10.0

print(f"\n  [PASS] CMS Fig. 4 ALL 5 expected bands (Bounded FC lam>=0, dI=7%, GH_SM=4.10 MeV):")
print(f"    sig_fix={CMS_SIG_EXP:.3f} (138 MeV match -> {c_pub_exp:.1f} MeV): chi2_med={chi2_e1:.2f}/9 (p={chi2_dist.sf(chi2_e1,9):.2f}), RMS(med/m1/p1/m2)={rms_e1:.4f}/{rms_m1:.4f}/{rms_p1:.4f}/{rms_m2:.4f}")
print(f"    sig_fix={CMS_SIG_EXP_CHI2MIN:.3f} (10-pt chi2 min): chi2_med={chi2_e2:.2f}/9 (p={chi2_dist.sf(chi2_e2,9):.2f}), RMS_med={rms_e2:.4f}")

# 2.3 CMS Figure_004 observed inversion & tension with text lambda = -3.6:
lams_obs = np.sqrt(gh_cms_obs / GH_SM)
qt_obs_cache = [_fc_q_vec(l, l + CMS_SIG_EXP * _ZX, _ZA, CMS_SIG_EXP, 0.07) for l in lams_obs]
q_obs_inv = np.array([float(np.quantile(qt_obs_cache[i], 1.0 - cl_cms_obs[i])) for i in range(10)])

def loss_q_poly(p):
    a, b = p
    pred = np.array([float(np.mean(qt_obs_cache[i] >= max(0.0, a * lams_obs[i]**2 + b * lams_obs[i]))) for i in range(10)])
    return float(np.sum(((pred - cl_cms_obs) / eo_cms_obs)**2))

res_q = minimize(loss_q_poly, [0.16, 0.0], method="Nelder-Mead")
a_fit, b_fit = res_q.x
sig_obs_2p = 1.0 / math.sqrt(a_fit)
lam_obs_2p = -b_fit / (2.0 * a_fit)
chi2_q_2p = res_q.fun

def eval_cms_obs_chi2(lam_c, sig_c):
    pred = np.array([float(np.mean(qt_obs_cache[i] >= _fc_q_vec(lams_obs[i], np.array([lam_c]), np.array([0.0]), sig_c, 0.07)[0])) for i in range(10)])
    return float(np.sum(((pred - cl_cms_obs) / eo_cms_obs)**2)), float(np.sqrt(np.mean((pred - cl_cms_obs)**2)))

chi2_o_zero, rms_o_zero = eval_cms_obs_chi2(0.0, CMS_SIG_EXP)
chi2_o_m36, rms_o_m36   = eval_cms_obs_chi2(-3.60, CMS_SIG_EXP)
c_pub_o_zero, _ = fc_95_bounds([(0.0, CMS_SIG_EXP)], CMS_SIG_EXP, 0.07, GH_SM)
c_pub_o_m36, _  = fc_95_bounds([(-3.60, CMS_SIG_EXP)], CMS_SIG_EXP, 0.07, GH_SM)
assert chi2_q_2p < 12.0 and chi2_o_zero < 15.0 and chi2_o_m36 > 500.0
assert abs(c_pub_o_zero - 92.0) < 4.0 and abs(c_pub_o_m36 - 16.5) < 1.0

c_branch = 1.60
f_bimodal = lambda l: min(((l + 3.6) / 2.45)**2, c_branch + (l / sig_obs_2p)**2)
l_switch = brentq(lambda l: ((l + 3.6) / 2.45)**2 - (c_branch + (l / sig_obs_2p)**2), -3.6, 0.0)
assert l_switch < 0.0 and abs((f_bimodal(4.5) - f_bimodal(0.0)) - (4.5 / sig_obs_2p)**2) < 1e-12

print(f"\n  CMS Fig. 4 OBSERVED inversion & tension with text lambda = -3.6 +2.5/-2.4:")
print(f"    Direct fit q_obs = {a_fit:.4f}*lam^2 + ({b_fit:+.4f})*lam (sig_obs={sig_obs_2p:.3f}, lam_hat={lam_obs_2p:+.3f}): chi2={chi2_q_2p:.2f}/8 (p={chi2_dist.sf(chi2_q_2p,8):.2f})")
print(f"    Fixed-sigma Fig. 4 boundary (lam=0, sig=2.429): chi2={chi2_o_zero:.2f}/10 (p={chi2_dist.sf(chi2_o_zero,10):.2f}), RMS={rms_o_zero:.4f}, NLO 95% CL={c_pub_o_zero:.1f} MeV")
print(f"    Unconstrained Gaussian (lam=-3.6, sig=2.429):   chi2={chi2_o_m36:.1f}/10, RMS={rms_o_m36:.4f}, NLO 95% CL={c_pub_o_m36:.1f} MeV (5.6x below 92 MeV)")
print(f"    [MATH CHECK] Bimodal discrete-profiling envelope (c={c_branch:.2f}): switch at lam={l_switch:.2f}<0 => CMS & comb OBS limits remain UNRESOLVED.")

# 2.4 Reconciled Correlated NNLOsv Combination across BOTH Amplitude Schemes (A & B):
atlas_exp_nnlo = (1.000, ATLAS_SIG_FIX_EXP * R_ATLAS)
atlas_obs_nnlo = (ATLAS_LAM_OBS * R_ATLAS, ATLAS_SIG_FIX_OBS * R_ATLAS)

SIG_CMS_TOT_A = CMS_SIG_EXP * R_CMS_A     # 2.749 (Scheme A: r_c^A = 0.02542)
SIG_CMS_TOT_B = CMS_SIG_EXP * R_CMS_B_mid # 3.402 (Scheme B: r_c^B = 0.02054)

cms_exp_A = (1.000, SIG_CMS_TOT_A)
cms_obs_f4_A = (0.000, SIG_CMS_TOT_A)
cms_obs_f4_2p_A = (0.000, sig_obs_2p * R_CMS_A)
cms_obs_tx_A = (-3.60 * R_CMS_A, SIG_CMS_TOT_A)

cms_exp_B = (1.000, SIG_CMS_TOT_B)
cms_obs_f4_B = (0.000, SIG_CMS_TOT_B)
cms_obs_f4_2p_B = (0.000, sig_obs_2p * R_CMS_B_mid)
cms_obs_tx_B = (-3.60 * R_CMS_B_mid, SIG_CMS_TOT_B)

sig_comb_exp_A = 1.0 / math.sqrt(1.0 / atlas_exp_nnlo[1]**2 + 1.0 / cms_exp_A[1]**2)
sig_comb_exp_B = 1.0 / math.sqrt(1.0 / atlas_exp_nnlo[1]**2 + 1.0 / cms_exp_B[1]**2)
wA_A = (sig_comb_exp_A / atlas_exp_nnlo[1])**2
wA_B = (sig_comb_exp_B / atlas_exp_nnlo[1])**2

print(f"\n  Reconciled NNLOsv fixed-theory sufficient statistics (GH_SM = {GH_SM} MeV):")
print(f"    ATLAS (ext mH, r_c=0.02145):   sig_exp = {atlas_exp_nnlo[1]:.3f}, obs = {atlas_obs_nnlo[0]:+.3f} +- {atlas_obs_nnlo[1]:.3f}")
print(f"    Scheme A (CMS r_c=0.02542):    sig_CMS = {SIG_CMS_TOT_A:.3f}, sig_comb_exp = {sig_comb_exp_A:.3f} (weights: ATLAS {wA_A*100:.1f}%, CMS {(1-wA_A)*100:.1f}%)")
print(f"    Scheme B (Bargiela r_c=0.02054): sig_CMS = {SIG_CMS_TOT_B:.3f}, sig_comb_exp = {sig_comb_exp_B:.3f} (weights: ATLAS {wA_B*100:.1f}%, CMS {(1-wA_B)*100:.1f}%)")

print(f"\n  {'Dataset / Scheme':38s} | {'dI':>4s} | {'FC 95% Obs (Exp) [MeV]':>24s} | {'Asymp 95% Obs (Exp)':>21s}")
print("  " + "-" * 96)
res_tbl = {}
for dI in [0.00, 0.12, 0.20, 0.30]:
    for lbl, so, se in [
        ("ATLAS NNLOsv (resolved)",               [atlas_obs_nnlo],                   [atlas_exp_nnlo]),
        ("CMS   Sch A (r=0.0254, Fig4-obs)",      [cms_obs_f4_A],                     [cms_exp_A]),
        ("CMS   Sch A (r=0.0254, Text -3.6)",     [cms_obs_tx_A],                     [cms_exp_A]),
        ("CMS   Sch B (r=0.0205, Fig4-obs)",      [cms_obs_f4_B],                     [cms_exp_B]),
        ("CMS   Sch B (r=0.0205, Text -3.6)",     [cms_obs_tx_B],                     [cms_exp_B]),
        ("ATLAS+CMS Sch A (Exp / Fig4-obs)",      [atlas_obs_nnlo, cms_obs_f4_A],     [atlas_exp_nnlo, cms_exp_A]),
        ("ATLAS+CMS Sch A (Text -3.6)",           [atlas_obs_nnlo, cms_obs_tx_A],     [atlas_exp_nnlo, cms_exp_A]),
        ("ATLAS+CMS Sch B (Exp / Fig4-obs)",      [atlas_obs_nnlo, cms_obs_f4_B],     [atlas_exp_nnlo, cms_exp_B]),
        ("ATLAS+CMS Sch B (Text -3.6)",           [atlas_obs_nnlo, cms_obs_tx_B],     [atlas_exp_nnlo, cms_exp_B]),
    ]:
        _, _, _, _, g95o = asymp_bounds(so, dI)
        _, _, _, _, g95e = asymp_bounds(se, dI)
        s_e = 1.0 / math.sqrt(sum(1.0 / s**2 for _, s in se))
        fco, fce = fc_95_bounds(so, s_e, dI)
        res_tbl[(lbl, dI)] = (fco, fce, g95o, g95e)
        print(f"  {lbl:38s} | {dI*100:3.0f}% | {fco:7.1f} ({fce:7.1f})        | {g95o:7.1f} ({g95e:7.1f})")

fco_c2p_A, _    = fc_95_bounds([cms_obs_f4_2p_A], SIG_CMS_TOT_A, 0.20)
fco_comb2p_A, _ = fc_95_bounds([atlas_obs_nnlo, cms_obs_f4_2p_A], sig_comb_exp_A, 0.20)
fco_c2p_B, _    = fc_95_bounds([cms_obs_f4_2p_B], SIG_CMS_TOT_B, 0.20)
fco_comb2p_B, _ = fc_95_bounds([atlas_obs_nnlo, cms_obs_f4_2p_B], sig_comb_exp_B, 0.20)
print(f"  [Check Fig.4 free sig_obs={sig_obs_2p:.3f} at dI=20%]:")
print(f"    Scheme A: CMS obs FC={fco_c2p_A:.1f} MeV, Comb obs FC={fco_comb2p_A:.1f} MeV")
print(f"    Scheme B: CMS obs FC={fco_c2p_B:.1f} MeV, Comb obs FC={fco_comb2p_B:.1f} MeV")

assert abs(res_tbl[("ATLAS+CMS Sch A (Exp / Fig4-obs)", 0.20)][1] - 148.6) < 0.8
assert abs(res_tbl[("ATLAS+CMS Sch B (Exp / Fig4-obs)", 0.20)][1] - 189.6) < 0.8

# Additional cross-checks on expected ATLAS+CMS combination (dI=20%):
print("\n  Additional expected ATLAS+CMS sensitivity cross-checks (dI=20%):")
for tag, rA, rC in [
    ("Sch A: CMS K_I,Re=0.8835 (r_CMS=0.0254, r_AT=0.0215)", R_ATLAS,                  R_CMS_A),
    ("Sch A+: Both aligned to r_c=0.02542",                  r_at_pub / r_c_A_mid,     R_CMS_A),
    ("Sch A: Pure-gg K_I,Re=0.9103 + r_qg=0.10",             R_ATLAS_rqg10,            R_CMS_rqg10),
    ("Sch A: Fig 5 midpoint K_I,Re=0.8584",                  1.64 / K_I_Re_fig5,       1.00 / K_I_Re_fig5),
    ("Sch A: CMS 10-pt chi2-min sig=2.340",                  R_ATLAS,                  (CMS_SIG_EXP_CHI2MIN / CMS_SIG_EXP) / K_I_Re_REF),
    ("Sch B: CMS r_eff=0.0280 -> 0.02054 (R_CMS=1.364)",     R_ATLAS,                  R_CMS_B_lo),
    ("Sch B: CMS r_eff=0.0288 -> 0.02054 (R_CMS=1.401)",     R_ATLAS,                  R_CMS_B_mid),
    ("Sch B+: Both aligned to r_c=0.02054",                  r_at_pub / r_c_B_nnlo,    R_CMS_B_mid),
    ("Sch B: CMS r_eff=0.0304 -> 0.02054 (R_CMS=1.479)",     R_ATLAS,                  R_CMS_B_hi),
]:
    ae = (1.0, ATLAS_SIG_FIX_EXP * rA); ce = (1.0, CMS_SIG_EXP * rC)
    se = 1.0 / math.sqrt(1.0 / ae[1]**2 + 1.0 / ce[1]**2)
    _, fce = fc_95_bounds([ae, ce], se, 0.20)
    _, _, _, _, g95e = asymp_bounds([ae, ce], 0.20)
    print(f"    {tag:54s}: s_comb={se:.3f} => FC={fce:5.1f} MeV, Asymp={g95e:5.1f} MeV")


# ==============================================================================
# SECTION 3: HILBERT-ISOMETRY THEOREMS & EXACT 44-CATEGORY CMS HIG-19-015
#            POISSON FISHER MATRIX ON [100, 180] GeV (ADDRESSING REQ #1 & #2)
# ==============================================================================
print("\n" + "=" * 94)
print("SECTION 3: HILBERT-DAWSON THEOREMS & EXACT 44-CATEGORY FISHER MATRIX (REQ #1 & REQ #2)")
print("=" * 94)

# 3.1 Verify exact Cauchy P.V. Hilbert transform & Dawson projection identities:
for x_val in [-3.5, -1.2, 0.6, 2.4, 5.0]:
    pv, _ = quad(lambda y: norm.pdf(y, 0.0, 1.7), -25.0, 25.0, weight="cauchy", wvar=x_val, limit=200)
    assert abs((-pv / np.pi) - (np.sqrt(2.0) / (np.pi * 1.7)) * dawsn(x_val / (np.sqrt(2.0) * 1.7))) < 1e-12

I_d2_num, _ = quad(lambda u: dawsn(u)**2, -np.inf, np.inf, limit=300)
I_d2_exact = np.pi**1.5 / (4.0 * np.sqrt(2.0))
I_proj_num, _ = quad(lambda u: u * np.exp(-u**2) * dawsn(u), -np.inf, np.inf, limit=300)
I_proj_exact = np.sqrt(np.pi) / 4.0
I_sh2_num, _ = quad(lambda u: (u * np.exp(-u**2))**2, -np.inf, np.inf)
rho2 = I_proj_num**2 / (I_d2_num * I_sh2_num)
flt_pen = 1.0 / np.sqrt(1.0 - 2.0 / np.pi)
wing_frac_exact = 1.0 - 2.0 / np.pi

assert abs(I_d2_num - I_d2_exact) < 1e-10
assert abs(I_proj_num - I_proj_exact) < 1e-12
assert abs(rho2 - 2.0 / np.pi) < 1e-10

u_pk = brentq(lambda u: 1.0 - 2.0 * u * dawsn(u), 0.5, 1.5)
D_pk = float(dawsn(u_pk))
pk_fig5_pred = 72.21 * r_c_B_nnlo * (np.sqrt(2.0) / (np.pi * 1.7)) * D_pk
assert abs(pk_fig5_pred / 0.2097 - 1.0) < 0.02

print(f"  [PASS] Gaussian-Hilbert-Dawson identity (< 1e-12); rho^2 = {rho2:.10f} = 2/pi; flt penalty = {flt_pen:.6f}")
print(f"  [PASS] Bargiela NNLOsv' r_c = {r_c_B_nnlo:.5f}; Fig. 5 peak pred = {pk_fig5_pred:.4f} fb/GeV (extracted: 0.2097, +{(pk_fig5_pred/0.2097-1)*100:.2f}%)")

# 3.2 Exact finite-window & background-polynomial Schur-complement wing efficiencies (NO ad-hoc eta_wing!):
def window_eta_wing(m_lo, m_hi, deg_bkg, sig=1.5, bkg_slope=0.025, mH=125.0):
    m = np.linspace(m_lo, m_hi, 6001)
    dm = m[1] - m[0]
    u = (m - mH) / (np.sqrt(2.0) * sig)
    du = dm / (np.sqrt(2.0) * sig)
    B = np.exp(-bkg_slope * (m - mH))
    w = du / B
    z = (m - 0.5 * (m_lo + m_hi)) / (0.5 * (m_hi - m_lo))
    X_flt = np.column_stack([dawsn(u), np.exp(-u**2), u * np.exp(-u**2)] + [B * (z**k) for k in range(deg_bkg + 1)])
    F_flt = (X_flt.T * w) @ X_flt
    eta_flt = float(1.0 / np.linalg.inv(F_flt)[0, 0]) / I_d2_exact
    X_fix = np.column_stack([dawsn(u), np.exp(-u**2)] + [B * (z**k) for k in range(deg_bkg + 1)])
    F_fix = (X_fix.T * w) @ X_fix
    eta_fix = float(1.0 / np.linalg.inv(F_fix)[0, 0]) / I_d2_exact
    return eta_fix, eta_flt, eta_flt / wing_frac_exact

print("\n  Derived single-category window & bkg-polynomial efficiencies [eta_flt (eta_wing = eta_flt/(1-2/pi))]:")
for lbl, mlo, mhi, sig in [
    ("Sym +-5 GeV  [120, 130], sig=1.5", 120.0, 130.0, 1.5),
    ("Sym +-15 GeV [110, 140], sig=1.5", 110.0, 140.0, 1.5),
    ("Sym +-25 GeV [100, 150], sig=1.5", 100.0, 150.0, 1.5),
    ("Sym +-35 GeV [ 90, 160], sig=1.5",  90.0, 160.0, 1.5),
    ("ATLAS actual [105, 160], sig=1.7", 105.0, 160.0, 1.7),
    ("CMS actual   [100, 180], sig=1.5", 100.0, 180.0, 1.5),
    ("CMS actual   [100, 180], sig=1.9", 100.0, 180.0, 1.9),
    ("CMS actual   [100, 180], sig=2.1", 100.0, 180.0, 2.1),
]:
    _, fl2, w2 = window_eta_wing(mlo, mhi, 2, sig)
    _, fl3, w3 = window_eta_wing(mlo, mhi, 3, sig)
    print(f"    {lbl:34s} | d=2: eta_flt={fl2:.4f} (eta_wing={w2:.4f}) | d=3: eta_flt={fl3:.4f} (eta_wing={w3:.4f})")

_, _, eta_wing_sym35_d2 = window_eta_wing(90.0, 160.0, 2, 1.5)
assert abs(eta_wing_sym35_d2 - 0.6800) < 1e-3

# 3.3 Published CMS HIG-19-015 Tables 3 & 5 (arXiv:2103.06956) Run 2 categories (137 -> 138 fb^-1):
# Explicit modeling assumptions: Gaussian resolution kernel with sigma_eff, exponential background
# B_0*exp(-0.025*(m-125)) marginalized per category with degree-d polynomial on CMS's [100, 180] GeV window,
# and four explicitly sourced p_T/jet relative interference profiles normalized to inclusive yield-weighted mean r_c.
hig19015_ggH = [
    # (pT/jet group 0..5, N_tot, f_ggH, sigma_eff [GeV], S/(S+B) in +-1 sigma_eff)
    (0,  296.2, 0.979, 1.89, 0.06), (0,  340.0, 0.980, 2.31, 0.03), (0,  279.6, 0.981, 2.53, 0.02),
    (1,  612.4, 0.956, 1.64, 0.09), (1, 1114.6, 0.954, 2.19, 0.05), (1, 1162.6, 0.953, 2.56, 0.02),
    (2,  132.0, 0.888, 1.53, 0.11), (2,  340.0, 0.886, 1.95, 0.05), (2,  260.6, 0.883, 2.37, 0.02),
    (3,  184.1, 0.817, 1.65, 0.15), (3,  310.2, 0.836, 1.91, 0.08), (3,  291.4, 0.837, 2.13, 0.03),
    (4,   37.3, 0.757, 1.55, 0.30), (4,   31.2, 0.750, 1.73, 0.16), (4,   80.9, 0.765, 1.97, 0.07),
    (5,   17.7, 0.767, 1.56, 0.06), (5,   57.6, 0.744, 1.88, 0.03), (5,   43.9, 0.727, 2.46, 0.01),
    (5,   21.2, 0.806, 1.42, 0.17), (5,   70.1, 0.779, 1.82, 0.07), (5,  135.4, 0.748, 2.08, 0.03),
    (5,   29.0, 0.778, 1.48, 0.23), (5,   52.5, 0.761, 1.76, 0.11), (5,   45.5, 0.738, 1.92, 0.05),
    (5,   30.7, 0.775, 1.41, 0.39), (5,   39.6, 0.738, 1.90, 0.11), (5,   15.5, 0.763, 1.53, 0.34),
    (5,    2.6, 0.679, 1.42, 0.09), (5,    3.1, 0.618, 1.55, 0.20), (5,    0.9, 0.723, 1.21, 0.36),
]
hig19015_vbf = [
    (14.1, 1.85, 0.14), (32.5, 1.83, 0.10), (17.2, 1.89, 0.20), (13.5, 1.74, 0.19),
    (27.0, 1.78, 0.49), (12.9, 1.99, 0.27), (10.4, 1.92, 0.12), (20.2, 1.74, 0.08),
    (18.1, 1.88, 0.29), (17.5, 1.98, 0.13), (11.2, 1.62, 0.56), ( 6.8, 1.67, 0.39),
    (16.3, 1.72, 0.25), (47.1, 1.66, 0.13),
]

l_138 = 138.0 / 137.0
N_ggH_grp = np.zeros(6)
Z2_ggH_grp = np.zeros(6)
F_mm_ggH_grp = np.zeros(6)
Z2_tot_ggH_cats = 0.0
for grp, N0, fgg, sig, p in hig19015_ggH:
    N = N0 * l_138
    B0 = (0.682689 * N) * (1.0 - p) / (2.0 * sig * p)
    z2_t, _ = quad(lambda x: (N * norm.pdf(x, 0, sig))**2 / (N * norm.pdf(x, 0, sig) + B0), -10*sig, 10*sig)
    f_mm, _ = quad(lambda x: (N * (x / sig**2) * norm.pdf(x, 0, sig))**2 / (N * norm.pdf(x, 0, sig) + B0), -10*sig, 10*sig)
    Z2_tot_ggH_cats += z2_t
    N_ggH_grp[grp] += N * fgg
    Z2_ggH_grp[grp] += z2_t * (fgg**2)
    F_mm_ggH_grp[grp] += f_mm

Z2_vbf_cats, F_mm_vbf = 0.0, 0.0
for N0, sig, p in hig19015_vbf:
    N = N0 * l_138
    B0 = (0.682689 * N) * (1.0 - p) / (2.0 * sig * p)
    z2_t, _ = quad(lambda x: (N * norm.pdf(x, 0, sig))**2 / (N * norm.pdf(x, 0, sig) + B0), -10*sig, 10*sig)
    f_mm, _ = quad(lambda x: (N * (x / sig**2) * norm.pdf(x, 0, sig))**2 / (N * norm.pdf(x, 0, sig) + B0), -10*sig, 10*sig)
    Z2_vbf_cats += z2_t
    F_mm_vbf += f_mm

Z_S_ggH_R2 = float(np.sqrt(np.sum(Z2_ggH_grp)))            # 15.00
Z_S_all_R2 = float(np.sqrt(Z2_tot_ggH_cats + Z2_vbf_cats)) # 18.28
sig_mH_stat_R2 = float(1.0 / np.sqrt(np.sum(F_mm_ggH_grp) + F_mm_vbf))  # 0.1366 GeV
assert abs(Z_S_ggH_R2 - 15.00) < 0.05 and abs(Z_S_all_R2 - 18.28) < 0.05

# Exact Theorem 1 fixed-mH Hilbert-isometry floors for BOTH amplitude schemes:
SIG_CR_FIX_A = 1.0 / (r_c_A_mid * Z_S_ggH_R2)  # 2.623 (Scheme A: r_c = 0.02542; < CMS total 2.749!)
SIG_CR_FIX_B = 1.0 / (r_c_B_nnlo * Z_S_ggH_R2) # 3.246 (Scheme B: r_c = 0.02054; < CMS total 3.402!)
assert SIG_CMS_TOT_A > SIG_CR_FIX_A and SIG_CMS_TOT_B > SIG_CR_FIX_B

# Exact 44-category Poisson Fisher matrix integrated directly on CMS's [100, 180] GeV fit window:
def exact_44cat_fisher(r_rel, r_bar, norm_mode="mean_N", m_lo=100.0, m_hi=180.0, deg_bkg=2,
                       bkg_slope=0.025, fix_mH=False, no_bkg_poly=False, include_vbf=True,
                       cats_slice=None, peak_shift_only=False):
    rr = np.array(r_rel, dtype=float)
    if norm_mode == "mean_N":
        r_g = r_bar * rr / float(np.sum((N_ggH_grp / np.sum(N_ggH_grp)) * rr))
    elif norm_mode == "rms_Z2":
        r_g = r_bar * rr / math.sqrt(float(np.sum((Z2_ggH_grp / np.sum(Z2_ggH_grp)) * rr**2)))
    else:
        raise ValueError(norm_mode)
    m = np.linspace(m_lo, m_hi, 1601)
    dm = m[1] - m[0]
    z = (m - 0.5 * (m_lo + m_hi)) / (0.5 * (m_hi - m_lo))
    n_glob = 2 if fix_mH else 3
    F_glob = np.zeros((n_glob, n_glob))
    gg_list = hig19015_ggH if cats_slice is None else hig19015_ggH[:cats_slice]
    for grp, N0, fgg, sig, p in gg_list:
        N = N0 * l_138
        B0 = (0.682689 * N) * (1.0 - p) / (2.0 * sig * p)
        B = B0 * np.exp(-bkg_slope * (m - 125.0))
        u = (m - 125.0) / (np.sqrt(2.0) * sig)
        S_tot = N * norm.pdf(m, 125.0, sig)
        S_ggH = fgg * S_tot
        dS_dm = S_tot * ((m - 125.0) / sig**2)
        if peak_shift_only:
            I_Re = (-(2.0 / math.sqrt(math.pi)) * r_g[grp] * sig) * (fgg * dS_dm)
        else:
            I_Re = -(fgg * N) * r_g[grp] * (np.sqrt(2.0) / (np.pi * sig)) * dawsn(u)
        w = dm / (S_tot + B)
        Jg = np.column_stack([I_Re, S_ggH]) if fix_mH else np.column_stack([I_Re, S_ggH, dS_dm])
        if no_bkg_poly:
            F_glob += (Jg.T * w) @ Jg
        else:
            Jb = np.column_stack([B * (z**k) for k in range(deg_bkg + 1)])
            Fgg = (Jg.T * w) @ Jg
            Fgb = (Jg.T * w) @ Jb
            Fbb = (Jb.T * w) @ Jb
            F_glob += Fgg - Fgb @ np.linalg.solve(Fbb, Fgb.T)
    if (not fix_mH) and include_vbf:
        for N0, sig, p in hig19015_vbf:
            N = N0 * l_138
            B0 = (0.682689 * N) * (1.0 - p) / (2.0 * sig * p)
            B = B0 * np.exp(-bkg_slope * (m - 125.0))
            S_tot = N * norm.pdf(m, 125.0, sig)
            dS_dm = S_tot * ((m - 125.0) / sig**2)
            w = dm / (S_tot + B)
            Jg = np.column_stack([np.zeros_like(m), np.zeros_like(m), dS_dm])
            if no_bkg_poly:
                F_glob += (Jg.T * w) @ Jg
            else:
                Jb = np.column_stack([S_tot] + [B * (z**k) for k in range(deg_bkg + 1)])
                Fgg = (Jg.T * w) @ Jg
                Fgb = (Jg.T * w) @ Jb
                Fbb = (Jb.T * w) @ Jb
                F_glob += Fgg - Fgb @ np.linalg.solve(Fbb, Fgb.T)
    cov = np.linalg.inv(F_glob)
    return float(np.sqrt(cov[0, 0]))

# Four explicitly sourced p_T / jet relative interference profiles across the 6 HIG-19-015 STXS groups
# [0J low <10, 0J high 10-200, 1J low <60, 1J med 60-120, 1J high 120-200, >=2J & BSM]:
#   P1: Uniform (flat-pT conservative upper bound on floating-mH error)
#   P2: Cieri et al. NLO+NLL resummed (1706.07331 Figs. 5 & 7 [files Fig4.pdf, Fig5.pdf]: qT<10=-63.4, qT>10=-74.6, qT>20=-69.7 vs incl -72.4 MeV -> 0.88, 1.03, 0.96; high-pT/2J tapering per Sec. 3 & CMS line 273)
#   P3: ATLAS fig_01 Sherpa+CSS 2-bin ratio (2609.19948: r(pT<30)/r(pT>=30) = 1.309; >=2J suppressed per CMS line 273)
#   P4: Dixon & Li fixed-order NLO+1L qg (1305.3854 Fig. 4 dMvspTh.eps steep falloff: optimistic lower bound)
sourced_profiles = [
    ("P1: Uniform (flat r_c)",                      [1.000, 1.000, 1.000, 1.000, 1.000, 1.000]),
    ("P2: Cieri NLO+NLL (1706.07331 Figs 5 & 7)",   [0.880, 1.030, 0.960, 0.700, 0.400, 0.000]),
    ("P3: ATLAS fig_01 Sherpa+CSS (1.309:1:0)",     [1.309, 1.309, 1.000, 1.000, 1.000, 0.000]),
    ("P4: Dixon-Li FO NLO+1L qg (1305.3854 Fig 4)", [1.000, 0.750, 0.250, -0.050, -0.050, 0.000]),
]

print(f"\n  44-cat CMS HIG-19-015 (Tables 3 & 5) Poisson Fisher on [100, 180] GeV (Z_S^ggH={Z_S_ggH_R2:.2f}, Z_S^all={Z_S_all_R2:.2f}, sig_mH={sig_mH_stat_R2*1000:.1f} MeV):")
print(f"    [Reconciliation check] Scheme A (r_c=0.02542): fixed-mH Hilbert floor = {SIG_CR_FIX_A:.3f} < CMS total {SIG_CMS_TOT_A:.3f}")
print(f"    [Reconciliation check] Scheme B (r_c=0.02054): fixed-mH Hilbert floor = {SIG_CR_FIX_B:.3f} < CMS total {SIG_CMS_TOT_B:.3f}")
print(f"\n  {'Sourced r_rel Profile (yield-mean norm)':44s} | {'A: no-bkg':>9s} | {'A: d=2':>7s} | {'A: d=3':>7s} | {'B: no-bkg':>9s} | {'B: d=2':>7s} | {'B: d=3':>7s} | {'0J+1J (all44)':>13s}")
print("  " + "-" * 119)
fisher_res = {}
for name, prof in sourced_profiles:
    a_nb = exact_44cat_fisher(prof, r_c_A_mid, "mean_N", no_bkg_poly=True)
    a_d2 = exact_44cat_fisher(prof, r_c_A_mid, "mean_N", deg_bkg=2)
    a_d3 = exact_44cat_fisher(prof, r_c_A_mid, "mean_N", deg_bkg=3)
    b_nb = exact_44cat_fisher(prof, r_c_B_nnlo, "mean_N", no_bkg_poly=True)
    b_d2 = exact_44cat_fisher(prof, r_c_B_nnlo, "mean_N", deg_bkg=2)
    b_d3 = exact_44cat_fisher(prof, r_c_B_nnlo, "mean_N", deg_bkg=3)
    # 0J+1J lineshape-vs-peak-shift-only Gamma_95 gain (matching CMS's 650/138 = 4.71x) & all-44 gain:
    s_01_full = exact_44cat_fisher(prof, r_c_B_nnlo, "mean_N", deg_bkg=2, include_vbf=False, cats_slice=15, peak_shift_only=False)
    s_01_sh   = exact_44cat_fisher(prof, r_c_B_nnlo, "mean_N", deg_bkg=2, include_vbf=False, cats_slice=15, peak_shift_only=True)
    s_all_sh  = exact_44cat_fisher(prof, r_c_B_nnlo, "mean_N", deg_bkg=2, include_vbf=True, cats_slice=None, peak_shift_only=True)
    g01 = (s_01_sh / s_01_full)**2
    gall = (s_all_sh / b_d2)**2
    fisher_res[name] = (a_nb, a_d2, a_d3, b_nb, b_d2, b_d3, g01, gall)
    print(f"  {name:44s} | {a_nb:9.3f} | {a_d2:7.3f} | {a_d3:7.3f} | {b_nb:9.3f} | {b_d2:7.3f} | {b_d3:7.3f} | {g01:5.2f}x ({gall:4.2f}x)")

# Cross-check: ATLAS fig_01 without >=2J zeroing & Z_S^2-RMS normalization
s_at_no2j_A = exact_44cat_fisher([1.309, 1.309, 1.0, 1.0, 1.0, 1.0], r_c_A_mid, "mean_N", deg_bkg=2)
s_at_no2j_B = exact_44cat_fisher([1.309, 1.309, 1.0, 1.0, 1.0, 1.0], r_c_B_nnlo, "mean_N", deg_bkg=2)
s_at_rms_A  = exact_44cat_fisher([1.309, 1.309, 1.0, 1.0, 1.0, 0.0], r_c_A_mid, "rms_Z2", deg_bkg=2)
s_at_rms_B  = exact_44cat_fisher([1.309, 1.309, 1.0, 1.0, 1.0, 0.0], r_c_B_nnlo, "rms_Z2", deg_bkg=2)
print(f"  [Cross-check ATLAS-pT without 2J-zero, d=2]: Sch A = {s_at_no2j_A:.3f}, Sch B = {s_at_no2j_B:.3f}")
print(f"  [Cross-check ATLAS-pT Z_S^2-RMS norm,  d=2]: Sch A = {s_at_rms_A:.3f}, Sch B = {s_at_rms_B:.3f}")

# Central resummed/parton-showered anchors (ATLAS fig_01 Sherpa+CSS d=2; agrees with Cieri NLO+NLL to <1%!):
SIG_FL_A_CTR = fisher_res["P3: ATLAS fig_01 Sherpa+CSS (1.309:1:0)"][1]   # 3.812 (Cieri: 3.776)
SIG_FL_B_CTR = fisher_res["P3: ATLAS fig_01 Sherpa+CSS (1.309:1:0)"][4]   # 4.718 (Cieri: 4.673)
SIG_FL_A_MIN = fisher_res["P4: Dixon-Li FO NLO+1L qg (1305.3854 Fig 4)"][1] # 3.038 (d=2 lower edge)
SIG_FL_A_MAX = fisher_res["P1: Uniform (flat r_c)"][1]                    # 4.384 (d=2 upper edge)
SIG_FL_B_MIN = fisher_res["P4: Dixon-Li FO NLO+1L qg (1305.3854 Fig 4)"][4] # 3.760 (d=2 lower edge)
SIG_FL_B_MAX = fisher_res["P1: Uniform (flat r_c)"][4]                    # 5.426 (d=2 upper edge)

SIG_ATLAS_ST_R2  = ATLAS_SIG_STAT_EXP * R_ATLAS   # 3.510 (140.1 fb^-1, r_c=0.02145)
SIG_ATLAS_EXP_R2 = ATLAS_SIG_EXP_SYST * R_ATLAS   # 3.018 (exact published ATLAS exp syst!)

assert abs(SIG_FL_A_CTR - 3.812) < 0.01 and abs(SIG_FL_B_CTR - 4.718) < 0.01
assert 3.5 < fisher_res["P2: Cieri NLO+NLL (1706.07331 Figs 5 & 7)"][6] < 5.5
assert 3.5 < fisher_res["P3: ATLAS fig_01 Sherpa+CSS (1.309:1:0)"][6] < 5.5


# ==============================================================================
# SECTION 4: RECONCILED PROJECTIONS (RUN 2+3 -> HL-LHC -> FCC-hh) & LUMINOSITY
#            THRESHOLDS ACROSS BOTH AMPLITUDE SCHEMES & SOURCED p_T/WINDOW RANGE
# ==============================================================================
print("\n" + "=" * 94)
print("SECTION 4: RECONCILED PROJECTIONS & LUMINOSITY THRESHOLDS (SCHEMES A & B + SOURCED RANGE)")
print("=" * 94)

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

lfac_run23     = 2.0 * (450.0 / 138.0) * 1.05
lfac_hllhc_1   = (3000.0 / 138.0) * 1.125
lfac_hllhc_2   = 2.0 * (3000.0 / 138.0) * 1.125
lfac_hllhc_2_A = 2.0 * (3000.0 / 140.1) * 1.125
lfac_fcchh     = (30000.0 / 138.0) * 16.5

# Table 2 rows spanning BOTH Scheme A (r_c=0.02542) and Scheme B (r_c=0.02054),
# plus full sourced p_T/window envelopes (Dixon-Li d=2 .. Uniform d=2) & fixed-mH / CMS-tot ceilings:
proj_specs = [
    ("Run 2 ATLAS+CMS actual [Sch A | Sch B] (dI=20%)",          None,           (sig_comb_exp_A, sig_comb_exp_B), 0.00, 0.20),
    ("Run 2+3 Comb (900 fb^-1) [Stat, ctr Sch A | Sch B]",       lfac_run23,     (SIG_FL_A_CTR,   SIG_FL_B_CTR),   0.00, 0.00),
    ("Run 2+3 Comb (900 fb^-1) [Opt 12%+0.50, ctr Sch A|B]",     lfac_run23,     (SIG_FL_A_CTR,   SIG_FL_B_CTR),   0.50, 0.12),
    ("HL-LHC 1-exp (3 ab^-1)   [Stat, ctr Sch A | Sch B]",       lfac_hllhc_1,   (SIG_FL_A_CTR,   SIG_FL_B_CTR),   0.00, 0.00),
    ("HL-LHC Comb  (6 ab^-1)   [Stat, ctr ATLAS-pT Sch A|B]",    lfac_hllhc_2,   (SIG_FL_A_CTR,   SIG_FL_B_CTR),   0.00, 0.00),
    ("HL-LHC Comb  (6 ab^-1)   [Stat, full d=2 Sch A..B env]",   lfac_hllhc_2,   (SIG_FL_A_MIN,   SIG_FL_B_MAX),   0.00, 0.00),
    ("HL-LHC Comb  (6 ab^-1)   [Stat, fix-mH Hilbert Sch A|B]",  lfac_hllhc_2,   (SIG_CR_FIX_A,   SIG_CR_FIX_B),   0.00, 0.00),
    ("HL-LHC Comb  (6 ab^-1)   [Stat, CMS-tot ceil Sch A|B]",    lfac_hllhc_2,   (SIG_CMS_TOT_A,  SIG_CMS_TOT_B),  0.00, 0.00),
    ("HL-LHC Comb  (6 ab^-1)   [Stat, ATLAS pub fix-mH]",        lfac_hllhc_2_A, (SIG_ATLAS_ST_R2,SIG_ATLAS_ST_R2),0.00, 0.00),
    ("HL-LHC Comb  (6 ab^-1)   [Opt 7%+0.25, ctr Sch A|B]",      lfac_hllhc_2,   (SIG_FL_A_CTR,   SIG_FL_B_CTR),   0.25, 0.07),
    ("HL-LHC Comb  (6 ab^-1)   [Opt 7%+0.25, full d=2 env]",     lfac_hllhc_2,   (SIG_FL_A_MIN,   SIG_FL_B_MAX),   0.25, 0.07),
    ("HL-LHC Comb  (6 ab^-1)   [Real 15%+0.50, ctr Sch A|B]",    lfac_hllhc_2,   (SIG_FL_A_CTR,   SIG_FL_B_CTR),   0.50, 0.15),
    ("HL-LHC Comb  (6 ab^-1)   [Real 15%+0.50, full d=2 env]",   lfac_hllhc_2,   (SIG_FL_A_MIN,   SIG_FL_B_MAX),   0.50, 0.15),
    ("HL-LHC Comb  (6 ab^-1)   [ATLAS Run2 exp-syst floor]",     lfac_hllhc_2_A, (SIG_ATLAS_ST_R2,SIG_ATLAS_ST_R2),SIG_ATLAS_EXP_R2/math.sqrt(2.0), 0.20),
    ("FCC-hh (30 ab^-1, 100 TeV) [Stat, ctr Sch A | Sch B]",     lfac_fcchh,     (SIG_FL_A_CTR,   SIG_FL_B_CTR),   0.00, 0.00),
    ("FCC-hh (30 ab^-1, 100 TeV) [Opt 5%+0.10, ctr Sch A|B]",    lfac_fcchh,     (SIG_FL_A_CTR,   SIG_FL_B_CTR),   0.10, 0.05),
    ("FCC-hh (30 ab^-1, 100 TeV) [Real 10%+0.20, ctr Sch A|B]",  lfac_fcchh,     (SIG_FL_A_CTR,   SIG_FL_B_CTR),   0.20, 0.10),
]

print(f"  {'Scenario':54s} | {'sig_add (A..B)':>14s} | {'68% CL [MeV] (A | B)':>29s} | {'95% CL [MeV] (A | B)':>27s} | {'Z0 (A..B)':>13s}")
print("  " + "-" * 149)
for name, lf, (sA0, sB0), s_exp, dI in proj_specs:
    if lf is None:
        sa, sb = sA0, sB0
    else:
        sa = math.hypot(sA0 / math.sqrt(lf), s_exp)
        sb = math.hypot(sB0 / math.sqrt(lf), s_exp)
    i68a, i95a, za = proj_intervals(sa, dI)
    i68b, i95b, zb = proj_intervals(sb, dI)
    if abs(sa - sb) < 1e-9:
        print(f"  {name:54s} | {sa:14.3f} | [{i68a[0]:4.2f},{i68a[1]:5.2f}]                 | [{i95a[0]:4.2f},{i95a[1]:5.1f}]               | {za:6.2f}s")
    else:
        print(f"  {name:54s} | {sa:6.3f}..{sb:6.3f} | [{i68a[0]:4.2f},{i68a[1]:5.2f}] | [{i68b[0]:4.2f},{i68b[1]:5.2f}] | [{i95a[0]:4.2f},{i95a[1]:5.1f}] | [{i95b[0]:4.2f},{i95b[1]:5.1f}] | {za:5.2f}..{zb:4.2f}s")

# Assert that even at the absolute most optimistic corner (Scheme A fixed-mH Hilbert floor, zero syst),
# HL-LHC 6 ab^-1 cannot reach 3-sigma rejection of Gamma_H = 0:
_, _, z_hl_best = proj_intervals(SIG_CR_FIX_A / math.sqrt(lfac_hllhc_2), 0.0)
assert z_hl_best < 3.0

print("\n  Derived 14 TeV Stat-Only Combined Luminosity Thresholds [ab^-1] (vs HL-LHC 6 ab^-1):")
print(f"    {'Target':36s} | {'Flt ctr (A..B)':>16s} | {'Full d=2 (A..B)':>17s} | {'Fix-mH (A..B)':>15s} | {'CMS-tot (A..B)':>16s} | {'ATLAS pub':>9s}")
for goal, s_req in [("Exclude Gamma_H = 0 at 2-sigma", 0.50),
                    ("Exclude Gamma_H = 0 at 3-sigma", 1.0 / 3.0),
                    ("+-50% precision on 4.1 MeV (1-sig)", 0.25),
                    ("+-20% precision on 4.1 MeV (1-sig)", 0.10)]:
    L_cA = (SIG_FL_A_CTR  / s_req)**2 * 0.138  / 1.125
    L_cB = (SIG_FL_B_CTR  / s_req)**2 * 0.138  / 1.125
    L_mA = (SIG_FL_A_MIN  / s_req)**2 * 0.138  / 1.125
    L_xB = (SIG_FL_B_MAX  / s_req)**2 * 0.138  / 1.125
    L_fA = (SIG_CR_FIX_A  / s_req)**2 * 0.138  / 1.125
    L_fB = (SIG_CR_FIX_B  / s_req)**2 * 0.138  / 1.125
    L_tA = (SIG_CMS_TOT_A / s_req)**2 * 0.138  / 1.125
    L_tB = (SIG_CMS_TOT_B / s_req)**2 * 0.138  / 1.125
    L_at = (SIG_ATLAS_ST_R2 / s_req)**2 * 0.1401 / 1.125
    print(f"    {goal:36s} | {L_cA:6.1f} .. {L_cB:5.1f} | {L_mA:6.1f} .. {L_xB:6.1f} | {L_fA:5.1f} .. {L_fB:5.1f} | {L_tA:6.1f} .. {L_tB:5.1f} | {L_at:9.1f}")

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
print("\n" + "=" * 94)
print("SECTION 5: EXACT 4-PHASE HELICITY AMPLITUDE & DEGENERACY THEOREM")
print("=" * 94)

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

def A_box_mhv(z):
    L = np.log((1.0 + z) / (1.0 - z))
    return -1.0 + z * L - 0.25 * (1.0 + z**2) * (L**2 + np.pi**2)

assert abs(A_box_mhv(0.0) - (-3.4674011)) < 1e-5
assert abs(A_box_mhv(1.0 / math.sqrt(2.0)) - (-4.61988)) < 1e-4

for tag, zmax in [("ATLAS pT>0.35 mH (zmax=0.714)", 0.714),
                  ("CMS pT>mH/3 (zmax=0.745)",      0.745),
                  ("Bargiela prod cut (zmax=0.828)", 0.828),
                  ("Loose pT>25 GeV (zmax=0.916)",   0.916)]:
    Wm, _ = quad(A_box_mhv, -zmax, zmax)
    Wr = 2.0 * zmax
    eps = Wr / Wm
    print(f"  {tag:32s}: W_MHV={Wm:7.3f}, W_rat={Wr:5.3f}, eps_rat={eps:+.4f}, pure CP-odd Phi_Re={(1-eps)/(1+eps):+.4f}")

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

pr_cpodd, _ = phi_re_im(math.pi / 2.0, math.pi / 2.0)
pr_blind, _ = phi_re_im(math.pi / 4.0, xa_zero)
pr_kt, _ = phi_re_im(xi_g_kt, 0.0)
assert abs(pr_cpodd - 1.6804) < 1e-3
assert abs(pr_blind) < 1e-10
assert abs(1.0 / pr_kt**2 - 4.68) < 0.05

elapsed = time.time() - t0
print("\n" + "=" * 94)
print(f"ALL VERIFICATION CHECKS PASSED SUCCESSFULLY in {elapsed:.2f}s.")
print("=" * 94)
