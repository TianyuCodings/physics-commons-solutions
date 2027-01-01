#!/usr/bin/env python3
"""
Verification & Reproducibility Suite for Physics Commons Problem PC-008584 (PC-8584)
Redshift evolution of the intrinsic black-hole -- host total stellar mass relation
between z ~ 0 and the first billion years (z ~ 4-7).

Second-round audited revision addressing issue #15176 review requests and primary-source
code/math checks:
  1. Exact Shuntov+25 (arXiv:2410.08290, Eq. 4) DPL SMF normalization (no spurious ln(10))
     and parent Matsuoka+18 SHELLQs QLF volume (5.7 <= z <= 6.5, 650 deg^2, 4.485 cGpc^3),
     verified against Shuntov+25 Table G.1 rho_*, Silverman+25 Fig. 3c QLF & Suite 2, and
     Roberts+26 Table 3 Sołtan mass densities.
  2. Matched-likelihood 3 <= z < 4 vs z >= 4 comparison (Suite 3B: M1-M4L, identical
     JWST-only conditional likelihood ingredients on both sides, explicit prior-box edge
     reporting, plus all four fixed-scatter slices).
  3. Full prior/ERDF/BHMF sensitivity audit (Suite 3A: F1-F17, F20 plus F1w, F2w, F7nl,
     F8nl, F12nl, F13s) on widened slope/scatter grids ([0.4, 2.6] x [0.10, 1.50]) avoiding
     boundary clipping, plus Suite 5 mock recovery & prior-truncation bias diagnosis.
  4. Ziparo+26 (arXiv:2603.04358) Eq. (8) audit (Suite 1c) checking both the 2D vertical
     Fisher bound and 3D orthogonal Hessian under stated priors (sigma_a0=2.0 -> sigma_b=0.17)
     versus effective sigma_a0=0.50 (reproducing Figs. 5, A.1, A.2).
  5. Exact conditional log-normal second moment for undetected FWHM < 1000 km/s in Suite 4
     Geris+25 stacks, plus lossless separable 2D quadrature contraction.

Requirements: Python 3 + stdlib + numpy + scipy ONLY. No network, no external file I/O.
All cited published datasets are embedded directly below with primary arXiv references.
"""

import math
import os
import time
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
import numpy as np
from scipy import integrate, optimize, special

# ==============================================================================
# 0. COSMOLOGY & PUBLISHED DATA TABLES (EMBEDDED FROM OPENED ARXIV SOURCES)
# ==============================================================================
H0, OM, OL, C_KMS = 70.0, 0.3, 0.7, 299792.458
DH_MPC = C_KMS / H0

def dc_mpc(z):
    val, _ = integrate.quad(lambda zp: DH_MPC / math.sqrt(OM * (1.0 + zp)**3 + OL), 0.0, z)
    return val

def comoving_volume_shell(z1, z2, area_deg2):
    fsky = area_deg2 / (4.0 * math.pi * (180.0 / math.pi)**2)
    return fsky * (4.0 * math.pi / 3.0) * (dc_mpc(z2)**3 - dc_mpc(z1)**3)

# Parent SHELLQs QLF survey volume (Matsuoka+18 ApJ 869, 150; Wu+22 arXiv:2210.02518 Sec. 2.1;
# Silverman+25 arXiv:2507.23066 Sec. 2.1 & Sec. 3): 650 deg^2, 5.7 <= z <= 6.5 -> 4.485 cGpc^3.
V_SHELLQS = comoving_volume_shell(5.70, 6.50, 650.0)

# Local z ~ 0 scaling relations harmonized to log10(M_BH/M_sun) = a10 + beta * log10(M_*/10^10) + N(0, sig_y^2)
# Greene, Strader & Ho (2020, arXiv:1911.09678, Supplemental Table tab:scaling) -- dynamical total M_*
# Reines & Volonteri (2015, arXiv:1508.06274, Eqs. 4-5) -- local BL AGN total M_*
# Kormendy & Ho (2013, arXiv:1304.7762, Eq. 10) -- classical bulges/ellipticals M_bulge (NOT total M_*)
LOCAL_BENCH = {
    'G20_all':  dict(a10=6.66, beta=1.61, sy=0.81),  # a(3e10)=7.43 => a10=7.43 - 1.61*log10(3) = 6.6618
    'G20_ETG':  dict(a10=7.26, beta=1.33, sy=0.65),
    'G20_LTG':  dict(a10=5.93, beta=1.61, sy=0.65),
    'RV15_AGN': dict(a10=6.40, beta=1.05, sy=0.55),  # int 0.24, total rms 0.55
    'KH13_blg': dict(a10=7.53, beta=1.16, sy=0.29),
}

# Shuntov+ (2025, arXiv:2410.08290, Table G.1 & Eqs. 2-4) COSMOS-Web SMF [Mpc^-3 dex^-1]
SMF_SCH = {
    '3.5-4.5': (10.99, -4.31, -1.63),
    '4.5-5.5': (11.47, -5.59, -1.93),
    '5.5-6.5': (10.93, -5.64, -2.00),
    '6.5-7.5': (10.64, -5.53, -2.00),
}
SMF_DPL = {
    '3.5-4.5': (11.00, -4.06, -1.68, -5.25),
    '4.5-5.5': (11.03, -4.77, -1.89, -2.91),
    '5.5-6.5': (10.53, -4.83, -2.00, -3.35),
    '6.5-7.5': (10.34, -4.85, -2.00, -3.68),
}

def phi_smf_sch(s, zbin):
    # Shuntov+25 Eq. (2): Phi d(log M_*) = ln(10) Phi^* exp(-u) u^(alpha+1) d(log M_*)
    lm, lp, a = SMF_SCH[zbin]
    u = 10.0**(s - lm)
    return math.log(10.0) * (10.0**lp) * np.exp(-u) * (u**(a + 1.0))

def phi_smf_dpl(s, zbin):
    # Shuntov+25 Eq. (4) (\label{eq:dpl}): Phi d(log M_*) = Phi^* / [u^(-(a1+1)) + u^(-(a2+1))] d(log M_*) (NO ln(10)!)
    lm, lp, a1, a2 = SMF_DPL[zbin]
    u = 10.0**(s - lm)
    return (10.0**lp) / (u**(-(a1 + 1.0)) + u**(-(a2 + 1.0)))

def phi_smf_z325(s):
    # Shuntov+25 Eq. (3) 3.0<z<3.5 Double Schechter: logM*=10.75, logPhi1=-4.02, a1=-1.59, logPhi2=-3.62, a2=-0.51
    u = 10.0**(s - 10.75)
    return math.log(10.0) * np.exp(-u) * ((10.0**(-4.02)) * u**(-0.59) + (10.0**(-3.62)) * u**(0.49))

# Juodzbalis+ (2025, arXiv:2504.03551, Tables 2 & 5): 31 JADES BL AGN with host M_*
# Tuple: (oid, ra, dec, z, logMBH, eMBH, logMstar_fid, eMstar, logMstar_CIG, logMstar_Fpho, cat, logLbol, lamEdd)
# Note: GN-11836 Table 2 prints 6.06 despite L_bol=44.11 & lam_Edd=0.110 (which imply 6.97; Maiolino+24=7.13, Jones+25=6.90).
JADES_DATA = [
    ('GS-30148179', 53.14208, -27.77985, 5.922, 7.12, 0.35, 8.95, 0.58, 8.78, None, 'robust', 44.25, 0.11),
    ('GS-10013704', 53.12654, -27.81809, 5.919, 7.44, 0.35, 8.90, 0.90, 8.28, 9.04, 'robust', 44.29, 0.055),
    ('GS-210600', 53.16611, -27.77985, 6.306, 7.41, 0.35, 8.40, 0.61, 8.26, 7.51, 'robust', 44.29, 0.057),
    ('GS-204851', 53.13859, -27.79025, 5.480, 7.68, 0.35, 10.74, 0.30, 8.94, None, 'robust', 44.97, 0.16),
    ('GS-179198', 53.08898, -27.86069, 3.830, 7.23, 1.42, 9.43, 0.30, 9.43, 8.41, 'robust', 43.92, 0.04),
    ('GS-172975', 53.08773, -27.87124, 4.741, 7.25, 0.35, 8.98, 0.30, 8.30, None, 'robust', 44.07, 0.05),
    ('GS-159438', 53.05447, -27.90246, 3.239, 6.47, 0.35, 9.14, 0.30, 9.14, None, 'robust', 44.11, 0.35),
    ('GN-77652', 189.29323, 62.19900, 5.229, 6.62, 0.35, 8.36, 1.64, 8.20, 7.79, 'robust', 44.11, 0.24),
    ('GN-73488', 189.19740, 62.17723, 4.133, 7.83, 0.35, 9.71, 0.33, 8.50, None, 'robust', 45.22, 0.20),
    ('GN-62309', 189.24898, 62.21835, 5.172, 6.29, 0.36, 7.78, 0.34, 8.52, 8.44, 'robust', 43.56, 0.15),
    ('GN-61888', 189.16802, 62.21701, 5.874, 7.04, 0.35, 8.53, 1.73, 8.25, None, 'robust', 44.38, 0.18),
    ('GN-53757', 189.26978, 62.19421, 4.447, 7.33, 0.35, 10.38, 0.30, 9.44, 8.81, 'robust', 44.29, 0.07),
    ('GS-49729', 53.17850, -27.78411, 3.189, 7.67, 0.35, 10.14, 0.30, 10.14, None, 'robust', 44.83, 0.115),
    ('GS-38562', 53.13586, -27.87165, 4.822, 7.51, 0.35, 9.76, 0.30, 9.57, 9.31, 'robust', 44.70, 0.12),
    ('GN-38509', 189.09144, 62.22811, 6.678, 8.57, 0.38, 9.19, 0.40, 9.43, 8.92, 'robust', 44.84, 0.015),
    ('GN-29648', 189.20920, 62.26427, 2.960, 6.81, 0.39, 10.31, 0.30, 10.31, None, 'robust', 43.90, 0.11),
    ('GN-20621', 189.12252, 62.29285, 4.682, 7.05, 0.35, 8.41, 1.58, 8.08, None, 'robust', 44.17, 0.11),
    ('GS-17341', 53.08727, -27.72962, 3.598, 6.76, 0.38, 8.84, 0.30, 8.84, None, 'robust', 44.01, 0.15),
    ('GS-13329', 53.13904, -27.78443, 3.936, 6.86, 0.37, 9.52, 0.30, 8.26, 8.60, 'robust', 44.11, 0.14),
    ('GN-11836', 189.22059, 62.26368, 4.409, 6.97, 0.35, 8.17, 0.30, 8.52, 8.35, 'robust', 44.11, 0.11),
    ('GS-9598', 53.16181, -27.77072, 3.324, 6.48, 0.45, 9.08, 0.38, 9.48, None, 'robust', 43.85, 0.18),
    ('GS-8083', 53.13284, -27.80186, 4.753, 7.10, 0.35, 8.27, 0.30, 8.30, 8.73, 'robust', 44.03, 0.07),
    ('GN-2916', 189.10774, 62.26952, 3.664, 7.05, 0.44, 8.98, 0.97, 9.57, None, 'robust', 43.91, 0.06),
    ('GN-1093', 189.17974, 62.22463, 5.594, 7.14, 0.35, 8.43, 0.63, 8.77, None, 'robust', 44.32, 0.12),
    ('GN-954', 189.15197, 62.25964, 6.759, 7.70, 0.35, 10.93, 0.30, 9.68, 8.46, 'robust', 45.17, 0.23),
    ('GS-200679', 53.11392, -27.80620, 4.547, 6.19, 0.60, 8.53, 0.30, 8.53, 8.07, 'tent_ha', 43.63, 0.23),
    ('GN-23924', 189.03205, 62.25089, 1.676, 7.22, 0.35, 11.01, 0.30, 11.01, None, 'tent_ha', 43.61, 0.02),
    ('GS-20057765', 53.04080, -27.85901, 8.913, 7.33, 0.70, 7.40, 0.97, 8.08, None, 'tent_hb', 44.16, 0.051),
    ('GS-20030333', 53.05373, -27.87789, 7.891, 7.42, 0.65, 8.61, 0.30, 8.61, 8.24, 'tent_hb', 44.44, 0.08),
    ('GS-164055', 53.08168, -27.88857, 7.397, 7.63, 0.66, 7.99, 0.30, 7.99, None, 'tent_hb', 44.21, 0.03),
    ('GN-4685', 189.09629, 62.23914, 7.415, 7.36, 0.45, 9.91, 0.30, 9.92, None, 'tent_hb', 44.13, 0.045),
]
JADES_LRD_IDS = {'GN-954', 'GN-1093', 'GN-61888', 'GS-204851'}

# Jones+ (2025, arXiv:2510.07376, Table 1): all 69 active rows printed in LaTeX source
# Tuple: (oid, ra, dec, z, logMBH, logMstar, eMstar, is_ul, lrd_flag)
JONES_DATA = [
    ('CEERS 746', 214.809142, 52.868484, 5.624, 7.19, 7.99, 0.37, False, 1),
    ('CEERS 2782', 214.823453, 52.830281, 5.241, 7.32, 9.53, 0.40, True, 0),
    ('CEERS 397', 214.836197, 52.882693, 6.000, 7.34, 9.21, 0.33, False, 0),
    ('CEERS 672', 214.889677, 52.832977, 5.666, 6.93, 8.33, 0.24, False, 1),
    ('CEERS 1236', 215.145298, 52.967279, 4.484, 7.39, 9.04, 0.24, False, 0),
    ('JADES-GN 954', 189.151970, 62.259640, 6.760, 7.60, 8.92, 0.76, False, 1),
    ('JADES-GN 1093', 189.179740, 62.224630, 5.595, 6.81, 7.82, 0.32, False, 1),
    ('JADES-GS 8083', 53.132840, -27.801860, 4.648, 7.01, 8.50, 0.24, False, 0),
    ('JADES-GN 11836', 189.220590, 62.263680, 4.409, 6.90, 8.54, 0.72, False, 0),
    ('JADES-GN 20621', 189.122520, 62.292850, 4.681, 6.97, 9.08, 0.40, True, 0),
    ('JADES-GN 61888', 189.168020, 62.217010, 5.875, 6.86, 8.24, 0.32, False, 1),
    ('JADES-GN 62309', 189.248980, 62.218350, 5.172, 6.34, 8.34, 0.31, False, 0),
    ('JADES-GN 77652', 189.293230, 62.199000, 5.229, 6.51, 8.04, 0.89, False, 0),
    ('RUBIES-EGS 37124', 214.990980, 52.916523, 5.684, 7.18, 8.42, 0.37, False, 1),
    ('RUBIES-EGS 42046', 214.795370, 52.788848, 5.280, 8.47, 8.96, 0.46, False, 1),
    ('RUBIES-EGS 42232', 214.886800, 52.855376, 4.955, 7.58, 8.71, 0.46, False, 1),
    ('RUBIES-EGS 49140', 214.892250, 52.877406, 6.687, 8.72, 9.01, 0.35, False, 1),
    ('RUBIES-EGS 55604', 214.983040, 52.956006, 6.986, 8.55, 9.05, 0.52, False, 1),
    ('RUBIES-EGS 60935', 214.923380, 52.925588, 5.288, 7.39, 8.49, 0.29, False, 1),
    ('RUBIES-EGS 61496', 214.972450, 52.962196, 5.079, 7.00, 8.68, 0.46, False, 1),
    ('RUBIES-EGS 926125', 215.137060, 52.988557, 5.286, 7.10, 8.32, 0.36, False, 1),
    ('RUBIES-EGS 927271', 215.078260, 52.948504, 6.786, 6.74, 8.70, 0.36, False, 1),
    ('RUBIES-UDS 40579', 34.244190, -5.245834, 3.103, 8.29, 8.09, 0.51, False, 1),
    ('RUBIES-UDS 50716', 34.313132, -5.226765, 6.170, 7.26, 8.16, 0.43, False, 1),
    ('RUBIES-UDS 59971', 34.260537, -5.209120, 5.365, 6.74, 8.61, 0.48, False, 1),
    ('RUBIES-UDS 63166', 34.312143, -5.202546, 6.518, 7.36, 9.92, 0.40, True, 0),
    ('RUBIES-EGS 920', 214.052344, 52.884268, 3.616, 6.21, 8.86, 0.19, False, 0),
    ('RUBIES-EGS 6411', 215.109185, 52.939770, 4.880, 6.41, 8.45, 0.26, False, 0),
    ('RUBIES-EGS 13872', 215.132933, 52.970705, 5.261, 6.72, 8.14, 0.49, False, 0),
    ('RUBIES-EGS 15825', 215.079264, 52.934252, 3.666, 8.08, 10.40, 0.40, True, 0),
    ('RUBIES-EGS 19174', 214.860840, 52.784773, 3.774, 6.23, 10.80, 0.73, False, 0),
    ('RUBIES-EGS 28812', 214.924149, 52.849050, 4.223, 7.37, 9.01, 0.43, False, 1),
    ('RUBIES-EGS 29489', 215.022071, 52.920786, 4.543, 7.56, 8.65, 0.39, False, 1),
    ('RUBIES-EGS 34978', 214.861690, 52.818438, 3.772, 7.04, 9.81, 0.19, False, 0),
    ('RUBIES-EGS 37032', 214.849388, 52.811824, 3.850, 7.28, 8.67, 0.33, False, 1),
    ('RUBIES-EGS 46985', 214.805654, 52.809497, 4.963, 6.98, 9.04, 0.70, False, 0),
    ('RUBIES-EGS 50052', 214.823454, 52.830277, 5.240, 7.52, 8.28, 0.36, False, 0),
    ('RUBIES-EGS 50522', 214.855980, 52.854661, 3.614, 6.53, 10.30, 0.12, False, 0),
    ('RUBIES-EGS 50812', 214.845487, 52.848281, 3.519, 7.17, 8.22, 0.38, False, 1),
    ('RUBIES-EGS 58237', 214.850571, 52.866030, 3.651, 7.65, 10.90, 0.40, True, 0),
    ('RUBIES-UDS 5496', 34.405872, -5.312951, 3.655, 7.08, 9.94, 0.31, False, 0),
    ('RUBIES-UDS 8895', 34.363041, -5.306108, 3.982, 7.16, 11.00, 0.08, False, 0),
    ('RUBIES-UDS 10036', 34.381671, -5.303742, 3.806, 6.82, 9.65, 0.40, True, 0),
    ('RUBIES-UDS 11721', 34.411039, -5.300780, 3.978, 6.76, 9.82, 0.31, False, 0),
    ('RUBIES-UDS 18302', 34.233628, -5.283850, 3.698, 6.71, 10.40, 0.76, False, 0),
    ('RUBIES-UDS 19484', 34.232426, -5.280654, 4.656, 6.53, 9.80, 0.40, True, 0),
    ('RUBIES-UDS 19521', 34.383672, -5.287732, 5.669, 7.03, 8.14, 0.92, False, 1),
    ('RUBIES-UDS 21944', 34.469218, -5.283563, 3.526, 7.03, 10.30, 0.23, False, 0),
    ('RUBIES-UDS 22304', 34.399170, -5.283007, 3.906, 6.122, 8.48, 0.20, False, 0),
    ('RUBIES-UDS 29813', 34.453355, -5.270717, 5.440, 7.52, 8.29, 0.35, False, 1),
    ('RUBIES-UDS 30969', 34.296356, -5.268672, 4.000, 6.71, 9.73, 0.23, False, 0),
    ('RUBIES-UDS 35974', 34.331644, -5.260593, 4.367, 6.67, 10.10, 0.16, False, 0),
    ('RUBIES-UDS 46885', 34.291666, -5.233788, 3.730, 6.35, 7.97, 0.25, False, 0),
    ('RUBIES-UDS 48507', 34.284578, -5.230702, 4.468, 6.32, 7.87, 0.52, False, 0),
    ('RUBIES-UDS 61627', 34.238394, -5.205775, 3.654, 6.79, 10.50, 0.41, False, 0),
    ('RUBIES-UDS 63139', 34.230848, -5.202607, 4.435, 6.58, 8.00, 0.62, False, 0),
    ('RUBIES-UDS 119957', 34.268908, -5.176722, 4.149, 7.22, 8.07, 0.45, False, 1),
    ('RUBIES-UDS 139709', 34.296002, -5.149895, 5.685, 7.86, 8.65, 0.41, False, 1),
    ('RUBIES-UDS 143683', 34.316389, -5.144678, 4.226, 6.76, 8.74, 0.85, False, 0),
    ('RUBIES-UDS 146995', 34.331043, -5.139963, 3.732, 7.12, 10.80, 0.40, True, 0),
    ('RUBIES-UDS 147411', 34.360718, -5.139081, 3.966, 6.93, 8.78, 0.40, True, 0),
    ('RUBIES-UDS 150323', 34.417822, -5.528773, 3.618, 7.12, 8.94, 0.54, False, 1),
    ('RUBIES-UDS 153207', 34.493112, -5.130999, 3.597, 7.42, 10.20, 0.25, False, 0),
    ('RUBIES-UDS 155916', 34.317031, -5.127611, 4.098, 6.80, 10.70, 0.58, False, 0),
    ('RUBIES-UDS 172350', 34.368951, -5.103941, 5.580, 7.63, 8.23, 0.47, False, 1),
    ('RUBIES-UDS 174752', 34.205808, -5.100500, 6.039, 7.18, 8.94, 0.64, False, 0),
    ('RUBIES-UDS 182791', 34.213813, -5.087050, 4.718, 7.93, 9.00, 0.58, False, 1),
    ('RUBIES-UDS 807469', 34.376139, -5.310366, 6.778, 7.19, 8.34, 0.53, False, 1),
    ('RUBIES-UDS 970351', 34.261900, -5.105205, 5.282, 7.16, 9.95, 0.40, True, 0),
]

# Li+ (2025a, arXiv:2502.05048, Tables 2 & 3): 20 massive 3<z<4 BL AGN
# Tuple: (oid, z, logMBH, eMBH, logMstar, eMstar)
LI25A_DATA = [
    ('COSMOS-40165', 3.251, 6.62, 0.38, 10.63, 0.30),
    ('COSMOS-12144', 3.157, 6.58, 0.38, 10.88, 0.30),
    ('COSMOS-563667', 3.019, 6.89, 0.38, 10.08, 0.34),
    ('COSMOS-559813', 3.594, 7.85, 0.38, 10.28, 0.32),
    ('EGS-14347', 3.649, 7.60, 0.38, 10.77, 0.30),
    ('EGS-46109', 3.665, 8.92, 0.38, 10.01, 0.55),
    ('GDN-1079512', 3.475, 7.66, 0.38, 10.60, 0.38),
    ('GDS-158273', 3.469, 7.62, 0.38, 10.43, 0.43),
    ('GDS-185410', 3.704, 7.51, 0.38, 10.88, 0.30),
    ('GDS-219426', 3.672, 7.61, 0.38, 10.91, 0.30),
    ('GDS-209777', 3.710, 8.69, 0.38, 10.12, 0.48),
    ('GDS-214075', 3.608, 7.21, 0.38, 10.68, 0.30),
    ('UDS-12080', 3.655, 6.83, 0.38, 10.66, 0.30),
    ('UDS-18731', 3.891, 7.25, 0.38, 10.81, 0.30),
    ('UDS-15422', 3.942, 7.42, 0.38, 10.34, 0.30),
    ('UDS-4878', 3.736, 7.14, 0.38, 10.83, 0.30),
    ('UDS-16062', 3.950, 7.58, 0.38, 10.48, 0.30),
    ('UDS-19620', 3.336, 6.86, 0.38, 10.17, 0.30),
    ('UDS-2969', 3.656, 6.97, 0.38, 9.95, 0.62),
    ('UDS-20393', 3.546, 7.92, 0.38, 10.47, 0.30),
]
# 4 sources in Jones+25 3<z<4 spatially identical (<0.03") to Li+25a massive hosts:
JONES_LI25A_OVERLAP_IDS = {'RUBIES-EGS 58237', 'RUBIES-EGS 15825', 'RUBIES-UDS 61627', 'RUBIES-UDS 5496'}

# Ding+ (2025, arXiv:2505.03876, Table 6) & Silverman+ (2025/2026, arXiv:2507.23066, Fig. 2):
# 9 uniform SHELLQs z > 6 quasars: [logM*, err_logM*, logMBH, err_logMBH]
SHELLQS_9 = np.array([
    [10.73, 0.385, 8.2304, 0.40],  # J2255+0251
    [10.96, 0.085, 9.0374, 0.40],  # J2236+0032
    [10.03, 0.490, 8.5658, 0.40],  # J0844-0132
    [ 9.49, 0.470, 8.7016, 0.40],  # J0844-0052
    [10.21, 0.445, 8.5441, 0.40],  # J0918+0139
    [10.54, 0.365, 8.4249, 0.40],  # J1425-0015
    [10.00, 0.340, 8.4362, 0.40],  # J1525+4303
    [10.38, 0.260, 8.4683, 0.40],  # J1146+0124
    [10.06, 0.300, 7.2648, 0.40],  # J0217-0208
])
SHELLQS_BIN_EDGES = np.array([7.5, 9.5, 10.0, 10.5, 11.0, 12.2])
SHELLQS_BIN_COUNTS = np.array([0.7, 2.7, 3.4, 3.9, 1.1]) * 1.4  # Total = 16.52 (Silverman+25 Sec. 3)

# Taylor+ (2025, arXiv:2409.06772, Table 3): active BL AGN BHMF at 3.5 < z < 6 [10^-6 Mpc^-3 dex^-1]
TAYLOR25_BHMF = np.array([
    [6.25, 258.0, 125.0, 113.0],  # incomplete lowest bin (excluded from fit)
    [6.75, 276.0,  83.7,  59.8],
    [7.25, 113.0,  32.5,  24.3],
    [7.75,  36.1,  14.8,  10.5],
    [8.25,   7.67,  7.51,  4.17],
])
T_LOGM = TAYLOR25_BHMF[1:, 0]
T_PHI  = TAYLOR25_BHMF[1:, 1] * 1e-6
T_SIG_LOG = 0.5 * (np.log10((TAYLOR25_BHMF[1:, 1] + TAYLOR25_BHMF[1:, 2]) / TAYLOR25_BHMF[1:, 1]) +
                   np.log10(TAYLOR25_BHMF[1:, 1] / (TAYLOR25_BHMF[1:, 1] - TAYLOR25_BHMF[1:, 3])))
T_SIG_TOT = np.sqrt(T_SIG_LOG**2 + 0.15**2)  # adding 0.15 dex cosmic variance / systematic floor

def build_samples():
    jades = [dict(oid=r[0], ra=r[1], dec=r[2], z=r[3], mbh=r[4], mbh_err=r[5], mstar=r[6], mstar_err=r[7],
                  m_cig=r[8], m_fpho=r[9], cat=r[10], lbol=r[11], ledd=r[12], is_ul=False,
                  lrd=(1 if r[0] in JADES_LRD_IDS else 0)) for r in JADES_DATA]
    jones = [dict(oid=r[0], ra=r[1], dec=r[2], z=r[3], mbh=r[4], mbh_err=0.40, mstar=r[5], mstar_err=r[6],
                  is_ul=r[7], lrd=r[8]) for r in JONES_DATA]
    li25a = [dict(oid=r[0], z=r[1], mbh=r[2], mbh_err=r[3], mstar=r[4], mstar_err=r[5],
                  is_ul=False, lrd=0) for r in LI25A_DATA]
    return jades, jones, li25a

JADES_ALL, JONES_ALL, LI25A_Z34 = build_samples()
JADES_Z4 = [r for r in JADES_ALL if r['cat'] == 'robust' and r['z'] >= 4.0]
JADES_Z5 = [r for r in JADES_Z4 if r['z'] >= 5.0]
JADES_Z34 = [r for r in JADES_ALL if r['cat'] == 'robust' and 3.0 <= r['z'] < 4.0]
CR_Z4_ALL = [r for r in JONES_ALL if not r['oid'].startswith('JADES') and r['oid'] != 'CEERS 2782' and r['z'] >= 4.0]
CR_Z4_NONLRD = [r for r in CR_Z4_ALL if r['lrd'] == 0]
CR_Z4_NOUL = [r for r in CR_Z4_ALL if not r['is_ul']]
CR_Z34_FULL = [r for r in JONES_ALL if not r['oid'].startswith('JADES') and 3.0 <= r['z'] < 4.0]
CR_Z34_FULL_NONLRD = [r for r in CR_Z34_FULL if r['lrd'] == 0]
CR_Z34_DEDUP = [r for r in CR_Z34_FULL if r['oid'] not in JONES_LI25A_OVERLAP_IDS]
CR_Z34_DEDUP_NONLRD = [r for r in CR_Z34_DEDUP if r['lrd'] == 0]

# ==============================================================================
# 1. SELECTION FUNCTIONS Omega(m, s)
# ==============================================================================
def omega_shellqs(m_grid, l_min=46.0, l_max=46.2, fwhm_min=2000.0,
                  mu_lam=-1.0, sig_lam=0.4, sig_w=0.14, delta_se=0.0):
    l_pts = np.linspace(l_min, l_max, 31)
    M, L = m_grid[:, None], l_pts[None, :]
    lam_true = L - M - 38.1004
    mu_lam_eff = mu_lam - delta_se
    p_lam = np.exp(-0.5 * ((lam_true - mu_lam_eff) / sig_lam)**2) / (math.sqrt(2.0 * math.pi) * sig_lam)
    # H_beta virial line-width scaling (Li+25b arXiv:2403.00074 Eq. 1; Silverman+25 Sec. 2.2 & 3)
    w_bar = 0.5 * (M - delta_se) - 0.25 * L + 10.8
    p_w = 0.5 * special.erfc((math.log10(fwhm_min) - w_bar) / (math.sqrt(2.0) * sig_w))
    return np.trapezoid(p_lam * p_w, l_pts, axis=1)

def omega_jwst_ha(m_grid, s_grid, l_min=43.8, l_max=47.0, fwhm_min=1000.0,
                  mu_lam=-1.0, sig_lam=0.4, sig_w=0.14, include_host_disp=True, z=5.2, delta_se=0.0):
    l_pts = np.linspace(l_min, l_max, 49)
    M, L = m_grid[:, None], l_pts[None, :]
    lam_true = L - M - 38.1004
    mu_lam_eff = mu_lam - delta_se
    p_lam = np.exp(-0.5 * ((lam_true - mu_lam_eff) / sig_lam)**2) / (math.sqrt(2.0 * math.pi) * sig_lam)
    # Reines+ (2013) H_alpha virial scaling inverted for mean log10(FWHM/km s^-1), L_bol = 130 L_Ha
    w_bar = 3.0 + ((M - delta_se) - 6.60 - 0.47 * (L - 44.1139)) / 2.06
    if not include_host_disp:
        p_w = 0.5 * special.erfc((math.log10(fwhm_min) - w_bar) / (math.sqrt(2.0) * sig_w))
        om_m = np.trapezoid(p_lam * p_w, l_pts, axis=1)
        return np.broadcast_to(om_m[:, None], (len(m_grid), len(s_grid))).copy()
    Re_kpc = 0.8 * (10.0**(s_grid - 10.0))**0.20 * ((1.0 + z) / 6.0)**(-0.6)
    M_dyn = 2.0 * (10.0**s_grid)
    sigma_dyn = np.sqrt(4.3009e-6 * M_dyn / (8.22 * Re_kpc))
    fwhm_eff = np.maximum(fwhm_min, 2.0 * 2.355 * sigma_dyn)
    w_cut = np.log10(fwhm_eff)[None, None, :]
    p_w = 0.5 * special.erfc((w_cut - w_bar[:, :, None]) / (math.sqrt(2.0) * sig_w))
    return np.trapezoid(p_lam[:, :, None] * p_w, l_pts, axis=1)

def fmt_q(q):
    return f"{q[2]:4.2f}+{q[3]-q[2]:.2f}/-{q[2]-q[1]:.2f} [{q[0]:4.2f},{q[4]:4.2f}]"

# ==============================================================================
# 2. SUITE 1: PUBLISHED-METHOD AUDITS & DEMOGRAPHIC FAILURE MATRIX
# ==============================================================================
def run_suite1_audits():
    print("=" * 94)
    print("SUITE 1: CATALOG INTEGRITY, SMF NORMALIZATION & PUBLISHED-METHOD AUDITS")
    print("=" * 94)

    # 1a. Verify GN-11836 typo, CEERS 2782 / RUBIES-EGS 50052 duplicate, and Shuntov+25 DPL vs Table G.1 rho_*
    gn11836 = [r for r in JADES_ALL if r['oid'] == 'GN-11836'][0]
    implied_mbh = gn11836['lbol'] - 38.1004 - math.log10(gn11836['ledd'])
    assert abs(implied_mbh - 6.97) < 0.01, f"GN-11836 implied mass mismatch: {implied_mbh}"
    c2 = [r for r in JONES_ALL if r['oid'] == 'CEERS 2782'][0]
    r5 = [r for r in JONES_ALL if r['oid'] == 'RUBIES-EGS 50052'][0]
    sep_arcsec = 3600.0 * math.hypot((c2['ra'] - r5['ra']) * math.cos(math.radians(c2['dec'])), c2['dec'] - r5['dec'])
    assert sep_arcsec < 0.05, f"Duplicate separation unexpected: {sep_arcsec}"
    s_rho = np.linspace(8.0, 12.5, 451)
    for zb, pub_rho in [('3.5-4.5', 7.03), ('4.5-5.5', 6.62), ('5.5-6.5', 6.13), ('6.5-7.5', 5.87)]:
        r_dpl = math.log10(np.trapezoid((10.0**s_rho) * phi_smf_dpl(s_rho, zb), s_rho))
        r_sch = math.log10(np.trapezoid((10.0**s_rho) * phi_smf_sch(s_rho, zb), s_rho))
        assert abs(r_dpl - pub_rho) <= 0.05 and abs(r_sch - pub_rho) <= 0.05
    print(f"[Audit 1a] GN-11836 implied log M_BH = {implied_mbh:.2f} (vs Table 2 typo 6.06); "
          f"CEERS 2782 vs RUBIES-EGS 50052 sep = {sep_arcsec:.3f}\" (dz={abs(c2['z']-r5['z']):.4f}).")
    print(f"           Shuntov+25 DPL & Schechter SMFs match Table G.1 log10(rho_*) to <=0.05 dex; V_SHELLQS(5.7-6.5, 650 deg^2) = {V_SHELLQS/1e9:.3f} cGpc^3.")

    # 1b. Pacucci+23 Eq. (5) / Jones+25: prove +ln phi(x_i, z=5) contributes identically zero gradient
    jn_z4 = [r for r in JONES_ALL if r['z'] >= 4.0 and not r['is_ul']]
    x_jn = np.array([r['mstar'] for r in jn_z4])
    y_jn = np.array([r['mbh'] for r in jn_z4])
    sx_jn = np.array([max(r['mstar_err'], 0.30) for r in jn_z4])
    sy_jn = np.full_like(y_jn, 0.50)

    def pacucci_lnlike(params, include_smf=True):
        b, m, nu = params
        if nu <= 1e-4 or nu > 2.0: return -np.inf
        th = math.atan(m); ct, st = math.cos(th), math.sin(th)
        dy = y_jn - m * x_jn - b
        dx = dy * st * ct
        t = (6.2 - m * (x_jn + dx) - b) / ct
        delta = dy * ct
        sig2 = sx_jn**2 * st**2 + sy_jn**2 * ct**2 + nu
        sig = np.sqrt(sig2)
        surv = np.maximum(0.5 * special.erfc(t / (math.sqrt(2.0) * sig)), 1e-300)
        ll = float(np.sum(-0.5 * delta**2 / sig2 - 0.5 * np.log(sig2) - np.log(surv)))
        if include_smf:
            u = 10.0**(x_jn - 10.97)
            ll += float(np.sum(np.log(np.maximum(u**(-0.70) * np.exp(-u), 1e-300))))
        return ll

    res_w = optimize.minimize(lambda p: -pacucci_lnlike(p, True), [-2.5, 1.1, 0.25], method='Nelder-Mead')
    res_o = optimize.minimize(lambda p: -pacucci_lnlike(p, False), [-2.5, 1.1, 0.25], method='Nelder-Mead')
    max_diff_p23 = float(np.max(np.abs(res_w.x - res_o.x)))
    assert max_diff_p23 < 1e-12, f"Pacucci Eq. (5) invariance failed: {max_diff_p23}"
    print(f"[Audit 1b] Pacucci+23 Eq. (5) / Jones+25 MLE diff WITH vs WITHOUT +ln phi(x_i) = {max_diff_p23:.2e} (identically zero).")

    j4_nl = [r['mbh'] - r['mstar'] for r in jn_z4 if r['lrd'] == 0]
    j4_lr = [r['mbh'] - r['mstar'] for r in jn_z4 if r['lrd'] == 1]
    j3_nl = [r['mbh'] - r['mstar'] for r in JONES_ALL if r['z'] < 4.0 and r['lrd'] == 0 and not r['is_ul']]
    print(f"           Jones+25 med log(M_BH/M_*): 3<z<4 non-LRD={np.median(j3_nl):+.2f} (N={len(j3_nl)}), "
          f"4<z<7 non-LRD={np.median(j4_nl):+.2f} (N={len(j4_nl)}), 4<z<7 LRD={np.median(j4_lr):+.2f} (N={len(j4_lr)}).")

    # 1c. Ziparo+26 (arXiv:2603.04358) Eq. (8) audit:
    #     (i) Both 2D vertical Fisher bound AND 3D orthogonal Hessian of untruncated Eq. (8) for N=40;
    #     (ii) Vectorized posterior on JADES (N=27 & N=31) & Appendix A mocks (N=50) comparing flat,
    #          stated text prior (sig_a0=2.0), and effective sig_a0=0.50 (reproducing Figs. 5, A.1, A.2);
    #     (iii) Low-z mixing shift (JADES z>=4 vs all-z).
    s_kn = np.array([8.0, 8.5, 9.0, 9.5, 10.0, 10.5, 11.0, 11.4])
    y_1x = np.array([6.18, 6.20, 6.23, 6.29, 6.38, 6.56, 6.84, 7.12])
    y_4x = np.array([6.77, 6.79, 6.83, 6.89, 6.98, 7.11, 7.33, 7.55])

    def run_ziparo_grid(x, y, use_prior=True, sig_a0=2.0, sig_b=0.3, sig_sp=0.7, sp_min=0.20):
        yc1 = np.interp(x, s_kn, y_1x); yc4 = np.interp(x, s_kn, y_4x)
        below = y < yc4
        a10_g = np.linspace(4.5, 9.5, 101); b_g = np.linspace(0.2, 2.2, 101); sp_g = np.linspace(sp_min, 1.50, 50)
        lp = np.full((len(a10_g), len(b_g), len(sp_g)), -np.inf)
        for ib, b in enumerate(b_g):
            th = math.atan(b); ct, st = math.cos(th), math.sin(th)
            a0_arr = a10_g - 10.0 * b
            in_b = (a0_arr >= -12.0) & (a0_arr <= 0.0)
            if not np.any(in_b): continue
            d_perp = (y[None, :] - (a0_arr[:, None] + b * x[None, :])) * ct
            d_cut1 = (yc1[None, :] - (a0_arr[:, None] + b * x[None, :])) * ct
            d_cut4 = (yc4[None, :] - (a0_arr[:, None] + b * x[None, :])) * ct
            for is_, sp in enumerate(sp_g):
                sig_p = math.sqrt(0.16 * st**2 + 0.16 * ct**2 + sp**2)
                surv1 = np.maximum(0.5 * special.erfc(d_cut1 / (math.sqrt(2.0) * (sig_p + 0.3))), 1e-300)
                surv4 = np.maximum(0.5 * special.erfc(d_cut4 / (math.sqrt(2.0) * (sig_p + 0.3))), 1e-300)
                ls = np.where(below[None, :], np.log(surv1), 0.5 * (np.log(surv1) + np.log(surv4)))
                ll = np.sum(-0.5 * math.log(2.0 * math.pi * sig_p**2) - 0.5 * (d_perp / sig_p)**2 - ls, axis=1)
                if use_prior:
                    ll = ll - 0.5 * ((a0_arr + 4.0) / sig_a0)**2 - 0.5 * ((b - 1.1) / sig_b)**2 - 0.5 * ((sp - 0.5) / sig_sp)**2
                lp[:, ib, is_] = np.where(in_b, ll, -np.inf)
        w = np.exp(lp - np.max(lp)); w /= w.sum()
        A10, B, SP = np.meshgrid(a10_g, b_g, sp_g, indexing='ij')
        A0 = A10 - 10.0 * B
        def st_fn(arr):
            f = arr.ravel(); wf = w.ravel(); idx = np.argsort(f)
            q = np.interp([0.16, 0.50, 0.84], np.cumsum(wf[idx]), f[idx])
            m = float(np.sum(wf * f)); s = math.sqrt(float(np.sum(wf * (f - m)**2)))
            return q, s
        return st_fn(A0), st_fn(A10), st_fn(B), st_fn(SP)

    # Untruncated N=40 Gaussian Fisher (2D vertical) & exact 3D orthogonal Eq. (8) Hessian lower bounds
    N_z, b_z, sp_z, xbar_z, sx_z = 40.0, 1.17, 0.63, 9.22, 0.87
    S2_z = 0.16 + sp_z**2
    sig_v2_z = (1.0 + b_z**2) * S2_z
    I_vert = (N_z / sig_v2_z) * np.array([[1.0, xbar_z], [xbar_z, xbar_z**2 + sx_z**2]])
    cov_v_st = np.linalg.inv(I_vert + np.diag([1.0 / 2.0**2, 1.0 / 0.3**2]))
    cov_v_05 = np.linalg.inv(I_vert + np.diag([1.0 / 0.5**2, 1.0 / 0.3**2]))
    H_orth = np.array([
        [N_z / sig_v2_z, N_z * xbar_z / sig_v2_z, 0.0],
        [N_z * xbar_z / sig_v2_z, N_z * (xbar_z**2 + sx_z**2) / sig_v2_z - N_z * (1.0 - 3.0 * b_z**2) / (1.0 + b_z**2)**2,
         2.0 * N_z * b_z * sp_z / sig_v2_z],
        [0.0, 2.0 * N_z * b_z * sp_z / sig_v2_z, 2.0 * N_z * sp_z**2 / S2_z**2],
    ])
    cov_o_st = np.linalg.inv(H_orth + np.diag([1.0 / 2.0**2, 1.0 / 0.3**2, 1.0 / 0.7**2]))
    cov_o_05 = np.linalg.inv(H_orth + np.diag([1.0 / 0.5**2, 1.0 / 0.3**2, 1.0 / 0.7**2]))
    sig_a0_vlb, sig_b_vlb = math.sqrt(cov_v_st[0, 0]), math.sqrt(cov_v_st[1, 1])
    sig_a0_olb, sig_b_olb = math.sqrt(cov_o_st[0, 0]), math.sqrt(cov_o_st[1, 1])
    sig_a0_o05, sig_b_o05 = math.sqrt(cov_o_05[0, 0]), math.sqrt(cov_o_05[1, 1])
    assert sig_b_olb > 0.13 and sig_a0_olb > 1.20 and sig_b_vlb > 0.13 and sig_a0_vlb > 1.20

    j27 = [r for r in JADES_ALL if r['cat'] in ('robust', 'tent_ha')]
    x27 = np.array([r['mstar'] for r in j27]); y27 = np.array([r['mbh'] for r in j27])
    x31 = np.array([r['mstar'] for r in JADES_ALL]); y31 = np.array([r['mbh'] for r in JADES_ALL])
    x17 = np.array([r['mstar'] for r in JADES_Z4]); y17 = np.array([r['mbh'] for r in JADES_Z4])

    z27_flat = run_ziparo_grid(x27, y27, use_prior=False)
    z27_stat = run_ziparo_grid(x27, y27, use_prior=True, sig_a0=2.0)
    z27_s050 = run_ziparo_grid(x27, y27, use_prior=True, sig_a0=0.50)
    z31_flat = run_ziparo_grid(x31, y31, use_prior=False)
    z31_stat = run_ziparo_grid(x31, y31, use_prior=True, sig_a0=2.0)
    z31_s050 = run_ziparo_grid(x31, y31, use_prior=True, sig_a0=0.50)
    z17_stat = run_ziparo_grid(x17, y17, use_prior=True, sig_a0=2.0)

    # Replicate Ziparo+26 Appendix A recovery tests (N=50 post-cut mocks from KH13 & RV15)
    rng_z = np.random.default_rng(42)
    mock_z_res = {}
    for mname, a0_t, b_t, sy_t in [("KH13", -4.05, 1.16, 0.30), ("RV15", -4.10, 1.05, 0.24)]:
        xs, ys = [], []
        while len(xs) < 50:
            xt = rng_z.uniform(8.0, 11.5, 5000)
            yt = a0_t + b_t * xt + rng_z.normal(0.0, sy_t, 5000)
            xo = xt + rng_z.normal(0.0, 0.4, 5000); yo = yt + rng_z.normal(0.0, 0.4, 5000)
            yc1 = np.interp(xo, s_kn, y_1x); yc4 = np.interp(xo, s_kn, y_4x)
            keep = (yo >= yc4) | ((yo >= yc1) & (rng_z.random(5000) < 0.5))
            for xv, yv in zip(xo[keep], yo[keep]):
                xs.append(xv); ys.append(yv)
                if len(xs) >= 50: break
        xm, ym = np.array(xs), np.array(ys)
        mock_z_res[mname] = (
            run_ziparo_grid(xm, ym, use_prior=True, sig_a0=2.0, sp_min=0.05),
            run_ziparo_grid(xm, ym, use_prior=True, sig_a0=0.50, sp_min=0.05),
        )

    assert z27_flat[2][1] > 0.30 and 0.15 <= z27_stat[2][1] <= 0.19
    assert z27_flat[2][0][1] - z27_stat[2][0][1] > 0.30
    assert z17_stat[1][0][1] - z27_stat[1][0][1] > 0.30
    assert 0.05 <= z31_s050[2][1] <= 0.07 and 0.47 <= z31_s050[0][1] <= 0.53
    print(f"[Audit 1c] Ziparo+26 Eq. (8) Audit (untruncated N=40 bounds with stated sig_a0=2.0: "
          f"3D orth Hessian sig_a0>={sig_a0_olb:.2f}, sig_b>={sig_b_olb:.3f}; 2D vert Fisher sig_a0>={sig_a0_vlb:.2f}, sig_b>={sig_b_vlb:.3f}; "
          f"with sig_a0=0.50: sig_a0>={sig_a0_o05:.2f}, sig_b>={sig_b_o05:.3f}):")
    print(f"           JADES N=27 FLAT:          a0={z27_flat[0][0][1]:6.2f}+/-{z27_flat[0][1]:.2f}, a10={z27_flat[1][0][1]:.2f}, beta={z27_flat[2][0][1]:.2f}+/-{z27_flat[2][1]:.2f}")
    print(f"           JADES N=27 STATED (2.0):  a0={z27_stat[0][0][1]:6.2f}+/-{z27_stat[0][1]:.2f}, a10={z27_stat[1][0][1]:.2f}, beta={z27_stat[2][0][1]:.2f}+/-{z27_stat[2][1]:.2f}")
    print(f"           JADES N=27 EFF (0.50):    a0={z27_s050[0][0][1]:6.2f}+/-{z27_s050[0][1]:.2f}, a10={z27_s050[1][0][1]:.2f}, beta={z27_s050[2][0][1]:.2f}+/-{z27_s050[2][1]:.3f}")
    print(f"           JADES N=31 FLAT:          a0={z31_flat[0][0][1]:6.2f}+/-{z31_flat[0][1]:.2f}, a10={z31_flat[1][0][1]:.2f}, beta={z31_flat[2][0][1]:.2f}+/-{z31_flat[2][1]:.2f}")
    print(f"           JADES N=31 STATED (2.0):  a0={z31_stat[0][0][1]:6.2f}+/-{z31_stat[0][1]:.2f}, a10={z31_stat[1][0][1]:.2f}, beta={z31_stat[2][0][1]:.2f}+/-{z31_stat[2][1]:.2f}")
    print(f"           JADES N=31 EFF (0.50):    a0={z31_s050[0][0][1]:6.2f}+/-{z31_s050[0][1]:.2f}, a10={z31_s050[1][0][1]:.2f}, beta={z31_s050[2][0][1]:.2f}+/-{z31_s050[2][1]:.3f}")
    print(f"           JADES z>=4 (N=17) STATED: a10={z17_stat[1][0][1]:.2f} (+{z17_stat[1][0][1]-z27_stat[1][0][1]:.2f} dex vs all-z N=27)")
    for mn in ("KH13", "RV15"):
        ms2, ms05 = mock_z_res[mn]
        print(f"           App. A {mn} mock (N=50): STATED(2.0) a0={ms2[0][0][1]:5.2f}+/-{ms2[0][1]:.2f}, b={ms2[2][0][1]:.2f}+/-{ms2[2][1]:.3f} "
              f"| EFF(0.50) a0={ms05[0][0][1]:5.2f}+/-{ms05[0][1]:.2f}, b={ms05[2][0][1]:.2f}+/-{ms05[2][1]:.3f}")

    # 1d. Demographic consistency audit of published relations vs SHELLQs z>6 counts & Taylor+25 BHMF
    S_g = np.linspace(6.5, 12.1, 113); M_g = np.linspace(2.0, 11.5, 141)
    ds, dm = S_g[1]-S_g[0], M_g[1]-M_g[0]
    om_sh = omega_shellqs(M_g)
    phi6_dpl = phi_smf_dpl(S_g, '5.5-6.5'); phi6_sch = phi_smf_sch(S_g, '5.5-6.5')
    phi45_dpl = 0.5*(phi_smf_dpl(S_g, '3.5-4.5') + phi_smf_dpl(S_g, '4.5-5.5'))
    phi50_sch = phi_smf_sch(S_g, '4.5-5.5')
    N_sh_obs = float(np.sum(SHELLQS_BIN_COUNTS))

    pub_models = [
        ("Local G20 All",      6.66, 1.61, 0.81),
        ("Local RV15 (0.55)",  6.40, 1.05, 0.55),
        ("Local RV15 (0.24)",  6.40, 1.05, 0.24),
        ("Silverman+25",       6.61, 1.61, 0.80),
        ("Li+25b",             6.95, 1.07, 0.91),
        ("Ziparo+26",          7.64, 1.17, 0.97),
        ("Pacucci+23",         8.17, 1.06, 0.70),  # sqrt(0.23*(1+1.06^2)) = 0.699
        ("Jones+25 (4<z<7)",   8.50, 1.10, 0.90),
    ]
    print("\n[Audit 1d] Demographic Consistency of Published Relations (SHELLQs N_obs=16.52 & Taylor+25 BHMF at log M_BH=6.75):")
    print(f"  {'Model':20s} | {'N_sh(DPL,2%)':>12s} {'pQSO(DPL)':>10s} | {'N_sh(Sch,2%)':>12s} {'pQSO(Sch)':>10s} | {'fBL(z4.5,DPL)':>13s} {'fBL(z5,Sch)':>11s}")
    audit_res = {}
    for name, a10, beta, sy in pub_models:
        p_ms = np.exp(-0.5*((M_g[:,None] - (a10 + beta*(S_g-10.0))[None,:])/sy)**2) / (math.sqrt(2*math.pi)*sy)
        O_s = (p_ms * om_sh[:, None]).sum(axis=0) * dm
        lam1_dpl = V_SHELLQS * float(np.sum(O_s * phi6_dpl) * ds)
        lam1_sch = V_SHELLQS * float(np.sum(O_s * phi6_sch) * ds)
        fbl_45_dpl = T_PHI[0] / float(np.interp(6.75, M_g, (p_ms @ phi45_dpl) * ds))
        fbl_50_sch = T_PHI[0] / float(np.interp(6.75, M_g, (p_ms @ phi50_sch) * ds))
        pq_dpl = N_sh_obs / lam1_dpl; pq_sch = N_sh_obs / lam1_sch
        audit_res[name] = (0.02*lam1_dpl, pq_dpl, 0.02*lam1_sch, pq_sch, fbl_45_dpl, fbl_50_sch)
        print(f"  {name:20s} | {0.02*lam1_dpl:12.1f} {100*pq_dpl:9.3f}% | {0.02*lam1_sch:12.1f} {100*pq_sch:9.3f}% | {100*fbl_45_dpl:12.1f}% {100*fbl_50_sch:10.1f}%")

    assert audit_res["Pacucci+23"][1] < 0.001 and audit_res["Jones+25 (4<z<7)"][1] < 0.0005
    assert audit_res["Ziparo+26"][0] / N_sh_obs > 15.0 and audit_res["Ziparo+26"][2] / N_sh_obs > 15.0
    assert audit_res["Silverman+25"][4] > 1.00 and audit_res["Silverman+25"][5] > 2.00
    assert audit_res["Local RV15 (0.55)"][1] > 0.30 and audit_res["Local RV15 (0.55)"][5] > 2.00
    return audit_res

# ==============================================================================
# 3. SUITE 2: VALIDATION AGAINST SILVERMAN+25 (arXiv:2507.23066) ON 9 SHELLQS
# ==============================================================================
def run_suite2_silverman_validation():
    print("\n" + "=" * 94)
    print("SUITE 2: FORWARD-MODEL VALIDATION AGAINST SILVERMAN+25 (arXiv:2507.23066)")
    print("=" * 94)
    S_g = np.linspace(7.5, 12.1, 93); M_g = np.linspace(4.0, 11.5, 121)
    ds, dm = S_g[1]-S_g[0], M_g[1]-M_g[0]
    phi6 = phi_smf_dpl(S_g, '5.5-6.5')
    om_sh = omega_shellqs(M_g)
    so, ss, mo, sm = SHELLQS_9[:, 0], SHELLQS_9[:, 1], SHELLQS_9[:, 2], SHELLQS_9[:, 3]
    K_s = np.exp(-0.5*((so[:,None]-S_g[None,:])/ss[:,None])**2)/(math.sqrt(2*math.pi)*ss[:,None]) * phi6[None,:] * ds
    K_m = np.exp(-0.5*((mo[:,None]-M_g[None,:])/sm[:,None])**2)/(math.sqrt(2*math.pi)*sm[:,None]) * om_sh[None,:] * dm
    bin_W = np.array([0.5*(special.erf((SHELLQS_BIN_EDGES[b+1]-S_g)/(math.sqrt(2)*0.35)) -
                           special.erf((SHELLQS_BIN_EDGES[b]-S_g)/(math.sqrt(2)*0.35))) * phi6 * ds for b in range(5)])

    def fit_shellqs_fixed_beta(beta, a30_min, a30_max):
        a30_g = np.linspace(a30_min, a30_max, 51)
        sy_g = np.linspace(0.05, 1.40, 46)
        pq_g = np.linspace(0.001, 0.05, 45); dpq = pq_g[1]-pq_g[0]
        lp = np.full((len(a30_g), len(sy_g)), -np.inf)
        pq_m = np.zeros_like(lp)
        s_rel = S_g - math.log10(3e10)
        for ia, a30 in enumerate(a30_g):
            mean_m = a30 + beta * s_rel
            for isy, sy in enumerate(sy_g):
                p_ms = np.exp(-0.5*((M_g[:,None] - mean_m[None,:])/sy)**2)/(math.sqrt(2*math.pi)*sy)
                O_s = (p_ms * om_sh[:,None]).sum(axis=0) * dm
                Z = float(np.sum(O_s * phi6) * ds)
                if Z <= 1e-30: continue
                p_i = np.sum((K_m @ p_ms) * K_s, axis=1)
                if np.any(p_i <= 1e-300): continue
                ll_sh = float(np.sum(np.log(p_i)) - 9.0*math.log(Z))
                lam1_b = V_SHELLQS * (bin_W @ O_s)
                lam_b = pq_g[:,None] * lam1_b[None,:]
                ll_pq = np.sum(SHELLQS_BIN_COUNTS[None,:]*np.log(np.maximum(lam_b,1e-300)) - lam_b, axis=1)
                lse = float(special.logsumexp(ll_pq))
                w_pq = np.exp(ll_pq - lse); w_pq /= w_pq.sum()
                pq_m[ia, isy] = float(w_pq @ pq_g)
                lp[ia, isy] = ll_sh + lse + math.log(dpq)
        w = np.exp(lp - np.max(lp)); w /= w.sum()
        qa = np.interp([0.16, 0.50, 0.84], np.cumsum(w.sum(axis=1)), a30_g)
        qs = np.interp([0.16, 0.50, 0.84], np.cumsum(w.sum(axis=0)), sy_g)
        return qa, qs, float(np.sum(w * pq_m))

    qa1, qs1, pq1 = fit_shellqs_fixed_beta(1.61, 5.5, 9.0)
    qa2, qs2, pq2 = fit_shellqs_fixed_beta(1.17, 8.08, 9.0)
    print(f"  Silverman+25 beta=1.61 free:     a(3e10)={qa1[1]:.2f}+{qa1[2]-qa1[1]:.2f}/-{qa1[1]-qa1[0]:.2f}, "
          f"sig_y={qs1[1]:.2f}+{qs1[2]-qs1[1]:.2f}/-{qs1[1]-qs1[0]:.2f}, <pQSO>={pq1:.3f} (pub: 7.38+0.79/-0.58, 0.80+0.23/-0.28, 0.023)")
    print(f"  Silverman+25 KH13-forced b=1.17: a(3e10)={qa2[1]:.2f}, "
          f"sig_y={qs2[1]:.2f}+{qs2[2]-qs2[1]:.2f}/-{qs2[1]-qs2[0]:.2f}, <pQSO>={pq2:.3f} (pub: >=8.08, 0.22+0.12/-0.11, 0.006)")
    assert abs(qa1[1] - 7.38) < 0.15 and abs(qs1[1] - 0.80) < 0.10 and abs(pq1 - 0.023) < 0.003
    assert qs2[1] < 0.35 and abs(pq2 - 0.006) < 0.003

# ==============================================================================
# 4. SUITE 3: MSA-INVARIANT CONDITIONAL MULTI-SURVEY JOINT INFERENCE & MATCHED z
# ==============================================================================
def _prepare_survey_kernels(objs, phis, S_GRID, M_GRID, DS, DM, delta_se=0.0):
    n = len(objs); Ns, Nm = len(S_GRID), len(M_GRID)
    Ks = np.zeros((n, Ns)); Km = np.zeros((n, Nm))
    for i, r in enumerate(objs):
        so = r['mstar']; ss = max(r.get('mstar_err', 0.4), 0.35)
        mo = r['mbh'] + delta_se; sm = max(r.get('mbh_err', 0.4), 0.40)
        if r.get('is_ul', False):
            Ks[i] = 0.5 * special.erfc((S_GRID - so) / (math.sqrt(2.0) * ss)) * phis * DS
        else:
            Ks[i] = np.exp(-0.5 * ((so - S_GRID) / ss)**2) / (math.sqrt(2.0 * math.pi) * ss) * phis * DS
        Km[i] = np.exp(-0.5 * ((mo - M_GRID) / sm)**2) / (math.sqrt(2.0 * math.pi) * sm) * DM
    return np.ascontiguousarray(Ks.T), np.ascontiguousarray(Km.T)  # (Ns, n), (Nm, n)

def _summarize_posterior(logpost, a10_g, b_g, sy_g, pq_mean_grid, fbl_mean_grid):
    w = np.exp(logpost - np.max(logpost)); w /= w.sum()
    A10, B, SY = np.meshgrid(a10_g, b_g, sy_g, indexing='ij')
    A9 = A10 - B
    A30 = A10 + B * (math.log10(3e10) - 10.0)
    def arr_q(arr):
        f = arr.ravel(); wf = w.ravel()
        idx = np.argsort(f); f = f[idx]; wf = np.cumsum(wf[idx])
        return np.interp([0.05, 0.16, 0.50, 0.84, 0.95], wf, f)
    wa = w.sum(axis=(1, 2)); wb = w.sum(axis=(0, 2)); ws = w.sum(axis=(0, 1))
    return dict(
        a10=arr_q(A10), a9=arr_q(A9), a30=arr_q(A30), beta=arr_q(B), sy=arr_q(SY),
        w_a10=wa, a10_g=a10_g,
        edge_a10=(float(wa[0]), float(wa[-1])),
        edge_b=(float(wb[0]), float(wb[-1])),
        edge_sy=(float(ws[0]), float(ws[-1])),
        pq_mean=float(np.sum(w * pq_mean_grid)), fbl_mean=float(np.sum(w * fbl_mean_grid)),
        p_beta_lt_g20=float(np.sum(w[B < 1.61])),
        p_a9_gt_g20=float(np.sum(w[A9 > 5.05])),
        p_a10_gt_g20=float(np.sum(w[A10 > 6.66])),
        p_a10_gt_rv15=float(np.sum(w[A10 > 6.40])),
        p_a10_lt_p23=float(np.sum(w[A10 < 8.17])),
    )

def run_joint_batch(cfg_list, a10_bounds=(4.6, 8.6), a10_n=41,
                    b_bounds=(0.4, 2.6), b_n=45, sy_bounds=(0.10, 1.50), sy_n=29,
                    fix_beta=None, fix_sy=None, ns_grid=81, nm_grid=96):
    """Evaluate a list of (key, kw) joint configs sharing the same latent & parameter grids
    via lossless 2D separable quadrature contraction (identical to full 2D quadrature to <1e-14)."""
    S_GRID = np.linspace(6.5, 12.1, ns_grid)
    M_GRID = np.linspace(2.0, 11.5, nm_grid)
    DS, DM = S_GRID[1]-S_GRID[0], M_GRID[1]-M_GRID[0]
    Ns, Nm = len(S_GRID), len(M_GRID)

    a10_g = np.linspace(a10_bounds[0], a10_bounds[1], a10_n)
    b_g   = np.array([fix_beta]) if fix_beta is not None else np.linspace(b_bounds[0], b_bounds[1], b_n)
    sy_g  = np.array([fix_sy]) if fix_sy is not None else np.linspace(sy_bounds[0], sy_bounds[1], sy_n)
    Na, Nb, Nsy = len(a10_g), len(b_g), len(sy_g)

    # Deduplicate survey-kernel groups across all configs in this batch
    jwst_blocks = {}  # (base_ds, smf, mu_l, sig_l, dse, host_disp) -> dict of kernels + masks
    sh_blocks   = {}  # (smf, mu_l, sig_l, dse) -> dict of SHELLQs + Taylor kernels
    cfg_specs   = []

    for key, kw in cfg_list:
        dm_mode   = kw.get('dataset_mode', 'all_z4')
        smf_type  = kw.get('smf_type', 'dpl')
        mu_lam    = kw.get('mu_lam', -1.0)
        sig_lam   = kw.get('sig_lam', 0.4)
        host_disp = kw.get('include_host_disp', True)
        delta_se  = kw.get('delta_se', 0.0)
        use_sh    = kw.get('use_shellqs', True)
        sh_mode   = kw.get('shellqs_mode', 'cond_plus_5bin')
        use_tb    = kw.get('use_taylor_bhmf', True)
        fbl_b     = kw.get('f_bl_bounds', (0.01, 0.50))
        pq_b      = kw.get('p_qso_bounds', (0.002, 0.05))
        sc_prior  = kw.get('scale_prior', 'log_uniform')

        # Map subset modes onto parent dataset blocks so non-LRD / no-UL share matmuls losslessly
        sub = 'all'
        if dm_mode == 'nonlrd_z4':      base_ds, sub = 'all_z4', 'nl'
        elif dm_mode == 'all_z4_noul':  base_ds, sub = 'all_z4', 'noul'
        elif dm_mode == 'strict_z5_nonlrd': base_ds, sub = 'strict_z5', 'nl'
        elif dm_mode == 'z34_jcr_nonlrd':   base_ds, sub = 'z34_jcr_all', 'nl'
        elif dm_mode == 'z34_nonlrd_li':    base_ds, sub = 'z34_all_li', 'nl'
        else: base_ds = dm_mode

        jkey = (base_ds, smf_type, mu_lam, sig_lam, delta_se, host_disp)
        if jkey not in jwst_blocks:
            phi_z5 = phi_smf_dpl(S_GRID, '4.5-5.5') if smf_type == 'dpl' else phi_smf_sch(S_GRID, '4.5-5.5')
            phi_z6 = phi_smf_dpl(S_GRID, '5.5-6.5') if smf_type == 'dpl' else phi_smf_sch(S_GRID, '5.5-6.5')
            phi_z35 = 0.5 * (phi_smf_z325(S_GRID) + (phi_smf_dpl(S_GRID, '3.5-4.5') if smf_type == 'dpl' else phi_smf_sch(S_GRID, '3.5-4.5')))
            z_eff = 3.5 if base_ds.startswith('z34') else 5.2
            om_jad = omega_jwst_ha(M_GRID, S_GRID, l_min=43.8, l_max=47.0, fwhm_min=1000.0,
                                   mu_lam=mu_lam, sig_lam=sig_lam, sig_w=0.14, include_host_disp=host_disp, z=z_eff, delta_se=delta_se)
            om_cr  = omega_jwst_ha(M_GRID, S_GRID, l_min=44.0, l_max=47.0, fwhm_min=1000.0,
                                   mu_lam=mu_lam, sig_lam=sig_lam, sig_w=0.14, include_host_disp=host_disp, z=z_eff, delta_se=delta_se)
            if base_ds == 'all_z4':
                groups = [(JADES_Z4, phi_z5, om_jad), (CR_Z4_ALL, phi_z5, om_cr)]
            elif base_ds == 'strict_z5':
                groups = [(JADES_Z5, phi_z6, om_jad), ([r for r in CR_Z4_ALL if r['z'] >= 5.0], phi_z6, om_cr)]
            elif base_ds == 'jades_cigale':
                jc = [dict(r, mstar=r['m_cig']) for r in JADES_Z4 if r['m_cig'] is not None]
                groups = [(jc, phi_z5, om_jad), (CR_Z4_ALL, phi_z5, om_cr)]
            elif base_ds == 'z34_jcr_all':
                groups = [(JADES_Z34, phi_z35, om_jad), (CR_Z34_FULL, phi_z35, om_cr)]
            elif base_ds == 'z34_all_li':
                groups = [(JADES_Z34 + LI25A_Z34, phi_z35, om_jad), (CR_Z34_DEDUP, phi_z35, om_cr)]
            else:
                raise ValueError(f"Unknown dataset_mode: {dm_mode}")
            g_pre = []
            for objs, phis, om_ms in groups:
                Ks, Km = _prepare_survey_kernels(objs, phis, S_GRID, M_GRID, DS, DM, delta_se)
                m_nl   = np.array([r['lrd'] == 0 for r in objs], dtype=bool)
                m_noul = np.array([not r.get('is_ul', False) for r in objs], dtype=bool)
                g_pre.append((om_ms, Ks, Km, m_nl, m_noul))
            jwst_blocks[jkey] = g_pre

        skey = None
        if use_sh or use_tb:
            skey = (smf_type, mu_lam, sig_lam, delta_se)
            if skey not in sh_blocks:
                phi_z6  = phi_smf_dpl(S_GRID, '5.5-6.5') if smf_type == 'dpl' else phi_smf_sch(S_GRID, '5.5-6.5')
                phi_z45 = 0.5 * ((phi_smf_dpl(S_GRID, '3.5-4.5') + phi_smf_dpl(S_GRID, '4.5-5.5')) if smf_type == 'dpl'
                                 else (phi_smf_sch(S_GRID, '3.5-4.5') + phi_smf_sch(S_GRID, '4.5-5.5')))
                om_sh = omega_shellqs(M_GRID, l_min=46.0, l_max=46.2, fwhm_min=2000.0,
                                      mu_lam=mu_lam, sig_lam=sig_lam, sig_w=0.14, delta_se=delta_se)
                so, ss, mo, sm = SHELLQS_9[:, 0], SHELLQS_9[:, 1], SHELLQS_9[:, 2] + delta_se, SHELLQS_9[:, 3]
                Ks_sh = (np.exp(-0.5 * ((so[:, None] - S_GRID[None, :]) / ss[:, None])**2) / (math.sqrt(2*math.pi) * ss[:, None]) * phi_z6[None, :] * DS).T
                Km_sh = (np.exp(-0.5 * ((mo[:, None] - M_GRID[None, :]) / sm[:, None])**2) / (math.sqrt(2*math.pi) * sm[:, None]) * DM).T
                bin_W = np.array([0.5 * (special.erf((SHELLQS_BIN_EDGES[b+1] - S_GRID) / (math.sqrt(2)*0.35)) -
                                         special.erf((SHELLQS_BIN_EDGES[b] - S_GRID) / (math.sqrt(2)*0.35))) * phi_z6 * DS for b in range(5)])
                # Stack [Ks_sh (9), phi_z6*DS (1), bin_W.T (5), phi_z45*DS (1)] -> (Ns, 16)
                S_sh_mat = np.ascontiguousarray(np.hstack([Ks_sh, (phi_z6 * DS)[:, None], bin_W.T, (phi_z45 * DS)[:, None]]))
                tl = T_LOGM + delta_se
                ti = np.clip(np.searchsorted(M_GRID, tl) - 1, 0, Nm - 2)
                tf = (tl - M_GRID[ti]) / (M_GRID[ti + 1] - M_GRID[ti])
                sh_blocks[skey] = (om_sh, np.ascontiguousarray(Km_sh), S_sh_mat, ti, tf)

        if sc_prior in ('log_uniform', 'clustering'):
            pq_g  = np.logspace(math.log10(pq_b[0]), math.log10(pq_b[1]), 45)
            fbl_g = np.logspace(math.log10(fbl_b[0]), math.log10(fbl_b[1]), 50)
            log_prior_pq = -0.5 * ((np.log10(pq_g) - math.log10(0.019)) / 0.30)**2 if sc_prior == 'clustering' else np.zeros_like(pq_g)
        else:
            pq_g  = np.linspace(pq_b[0], pq_b[1], 45)
            fbl_g = np.linspace(fbl_b[0], fbl_b[1], 50)
            log_prior_pq = np.zeros_like(pq_g)

        cfg_specs.append(dict(
            key=key, jkey=jkey, skey=skey, sub=sub, use_sh=use_sh, sh_mode=sh_mode, use_tb=use_tb,
            pq_g=pq_g, fbl_g=fbl_g, log_fbl_g=np.log10(fbl_g), log_prior_pq=log_prior_pq,
            logpost=np.full((Na, Nb, Nsy), -np.inf),
            pq_mean_grid=np.zeros((Na, Nb, Nsy)),
            fbl_mean_grid=np.zeros((Na, Nb, Nsy)),
        ))

    s_rel = S_GRID - 10.0; inv_sqrt2pi = 1.0 / math.sqrt(2.0 * math.pi)
    N_sh_tot = float(np.sum(SHELLQS_BIN_COUNTS))
    jkeys = list(jwst_blocks.keys()); skeys = list(sh_blocks.keys())

    for ib, beta in enumerate(b_g):
        diff = M_GRID[None, :, None] - (a10_g[:, None] + (beta * s_rel)[None, :])[:, None, :]
        diff2 = -0.5 * diff * diff
        for isy, sy in enumerate(sy_g):
            p_ms = np.exp(diff2 / (sy * sy)) * (inv_sqrt2pi / sy)  # (Na, Nm, Ns)
            p_ms_2d = p_ms.reshape(Na * Nm, Ns)

            # Evaluate each unique JWST block once per (beta, sy) via separable contraction
            j_eval = {}
            for jk in jkeys:
                per_g = []
                for om_ms, Ks, Km, m_nl, m_noul in jwst_blocks[jk]:
                    T = ((p_ms * om_ms[None, :, :]).reshape(Na * Nm, Ns) @ Ks).reshape(Na, Nm, -1)
                    p_obj = np.einsum('ami,mi->ai', T, Km)
                    p_so  = DM * T.sum(axis=1)
                    per_g.append((p_obj, p_so, m_nl, m_noul))
                j_eval[jk] = per_g

            # Evaluate each unique SHELLQs+Taylor block once per (beta, sy)
            s_eval = {}
            for sk in skeys:
                om_sh, Km_sh, S_sh_mat, ti, tf = sh_blocks[sk]
                Te = (p_ms_2d @ S_sh_mat).reshape(Na, Nm, 16)
                Tsh = Te[:, :, :9] * om_sh[None, :, None]
                p_sh    = np.einsum('ami,mi->ai', Tsh, Km_sh)
                p_so_sh = DM * Tsh.sum(axis=1)
                Z_sh    = DM * (Te[:, :, 9] @ om_sh)
                lam1_b  = V_SHELLQS * DM * np.einsum('amb,m->ab', Te[:, :, 10:15], om_sh)
                bhmf_m  = Te[:, :, 15]
                b_bins  = (1.0 - tf[None, :]) * bhmf_m[:, ti] + tf[None, :] * bhmf_m[:, ti + 1]
                s_eval[sk] = (p_sh, p_so_sh, Z_sh, lam1_b, b_bins)

            # Assemble log-posteriors for each config
            for sp in cfg_specs:
                ll = np.zeros(Na)
                for p_obj, p_so, m_nl, m_noul in j_eval[sp['jkey']]:
                    if sp['sub'] == 'nl':
                        po, ps_ = p_obj[:, m_nl], p_so[:, m_nl]
                    elif sp['sub'] == 'noul':
                        po, ps_ = p_obj[:, m_noul], p_so[:, m_noul]
                    else:
                        po, ps_ = p_obj, p_so
                    valid = np.all(po > 1e-300, axis=1) & np.all(ps_ > 1e-300, axis=1)
                    ll = np.where(valid, ll + np.sum(np.log(np.maximum(po, 1e-300) / np.maximum(ps_, 1e-300)), axis=1), -np.inf)

                if sp['use_sh']:
                    p_sh, p_so_sh, Z_sh, lam1_b, _ = s_eval[sp['skey']]
                    pq_g = sp['pq_g']; log_prior_pq = sp['log_prior_pq']
                    if sp['sh_mode'] == 'cond_plus_5bin':
                        valid = np.all(p_sh > 1e-300, axis=1) & np.all(p_so_sh > 1e-300, axis=1)
                        ll_sh = np.where(valid, np.sum(np.log(np.maximum(p_sh, 1e-300) / np.maximum(p_so_sh, 1e-300)), axis=1), -np.inf)
                        lam_b = pq_g[None, :, None] * lam1_b[:, None, :]
                        ll_pq = np.sum(SHELLQS_BIN_COUNTS[None, None, :] * np.log(np.maximum(lam_b, 1e-300)) - lam_b, axis=2) + log_prior_pq[None, :]
                    else:
                        valid = (Z_sh > 1e-30) & np.all(p_sh > 1e-300, axis=1)
                        ll_sh = np.where(valid, np.sum(np.log(np.maximum(p_sh, 1e-300)), axis=1) - 9.0 * np.log(np.maximum(Z_sh, 1e-300)), -np.inf)
                        lam_tot = pq_g[None, :] * (V_SHELLQS * Z_sh)[:, None]
                        ll_pq = N_sh_tot * np.log(np.maximum(lam_tot, 1e-300)) - lam_tot + log_prior_pq[None, :]
                    lse_pq = special.logsumexp(ll_pq, axis=1)
                    w_pq = np.exp(ll_pq - lse_pq[:, None]); w_pq /= np.maximum(w_pq.sum(axis=1, keepdims=True), 1e-300)
                    sp['pq_mean_grid'][:, ib, isy] = w_pq @ pq_g
                    ll = ll + ll_sh + lse_pq - math.log(len(pq_g))

                if sp['use_tb']:
                    _, _, _, _, b_bins = s_eval[sp['skey']]
                    fbl_g = sp['fbl_g']; log_fbl_g = sp['log_fbl_g']
                    valid_b = np.all(b_bins > 1e-30, axis=1)
                    log_pred = log_fbl_g[None, :, None] + np.log10(np.maximum(b_bins, 1e-30))[:, None, :]
                    chi2_fbl = np.sum(((np.log10(T_PHI)[None, None, :] - log_pred) / T_SIG_TOT[None, None, :])**2, axis=2)
                    lse_fbl = special.logsumexp(-0.5 * chi2_fbl, axis=1)
                    w_fbl = np.exp(-0.5 * chi2_fbl - lse_fbl[:, None]); w_fbl /= np.maximum(w_fbl.sum(axis=1, keepdims=True), 1e-300)
                    sp['fbl_mean_grid'][:, ib, isy] = w_fbl @ fbl_g
                    ll = np.where(valid_b, ll + lse_fbl - math.log(len(fbl_g)), -np.inf)

                sp['logpost'][:, ib, isy] = ll

    return {sp['key']: _summarize_posterior(sp['logpost'], a10_g, b_g, sy_g, sp['pq_mean_grid'], sp['fbl_mean_grid'])
            for sp in cfg_specs}

def p_diff_gt0(r_hi, r_lo):
    A_hi, A_lo = np.meshgrid(r_hi['a10_g'], r_lo['a10_g'], indexing='ij')
    W = r_hi['w_a10'][:, None] * r_lo['w_a10'][None, :]
    dA = A_hi - A_lo
    f = dA.ravel(); wf = W.ravel(); idx = np.argsort(f)
    q = np.interp([0.05, 0.16, 0.50, 0.84, 0.95], np.cumsum(wf[idx]), f[idx])
    return float(np.sum(W[dA > 0])), q

def run_suite3_joint():
    print("\n" + "=" * 94)
    print("SUITE 3A: MSA-INVARIANT CONDITIONAL MULTI-SURVEY JOINT INFERENCE (z >= 4)")
    print("=" * 94)
    print(f"Deduplicated samples: z>=4   -> {len(JADES_Z4)} JADES + {len(CR_Z4_ALL)} CR ({len(CR_Z4_NONLRD)} non-LRD) + 9 SHELLQs = {len(JADES_Z4)+len(CR_Z4_ALL)+9} AGN")
    print(f"                      3<=z<4 -> {len(JADES_Z34)} JADES + {len(CR_Z34_FULL)} CR ({len(CR_Z34_FULL_NONLRD)} non-LRD) "
          f"[or {len(CR_Z34_DEDUP)} dedup CR + {len(LI25A_Z34)} Li25a = {len(JADES_Z34)+len(CR_Z34_DEDUP)+len(LI25A_Z34)} AGN]")

    cfgs_std = [
        ("F1",    "Fiducial All z>=4 (DPL, Jeffreys [0.05,0.50])", dict(dataset_mode='all_z4', smf_type='dpl')),
        ("F1w",   "All z>=4 Wide Jeffreys [0.20,1.00]",            dict(dataset_mode='all_z4', smf_type='dpl', p_qso_bounds=(0.002,0.20), f_bl_bounds=(0.01,1.00))),
        ("F2",    "Fiducial Non-LRD z>=4 (DPL, Jeffreys)",         dict(dataset_mode='nonlrd_z4', smf_type='dpl')),
        ("F2w",   "Non-LRD z>=4 Wide Jeffreys [0.20,1.00]",        dict(dataset_mode='nonlrd_z4', smf_type='dpl', p_qso_bounds=(0.002,0.20), f_bl_bounds=(0.01,1.00))),
        ("F3",    "All z>=4 Schechter SMF",                        dict(dataset_mode='all_z4', smf_type='schechter')),
        ("F4",    "Non-LRD z>=4 Schechter SMF",                    dict(dataset_mode='nonlrd_z4', smf_type='schechter')),
        ("F5",    "All z>=4 Unbinned-PPP SHELLQs",                 dict(dataset_mode='all_z4', shellqs_mode='biv_plus_tot')),
        ("F6",    "All z>=4 Arita+23 Clustering Prior (pQ~1.9%)",  dict(dataset_mode='all_z4', scale_prior='clustering')),
        ("F7",    "All z>=4 Linear Scale Prior [0.05,0.50]",       dict(dataset_mode='all_z4', scale_prior='linear_uniform')),
        ("F7nl",  "Non-LRD z>=4 Linear Scale Prior [0.05,0.50]",   dict(dataset_mode='nonlrd_z4', scale_prior='linear_uniform')),
        ("F8",    "All z>=4 No BHMF (JWST+SHELLQs only)",          dict(dataset_mode='all_z4', use_taylor_bhmf=False)),
        ("F8nl",  "Non-LRD z>=4 No BHMF (JWST+SHELLQs only)",      dict(dataset_mode='nonlrd_z4', use_taylor_bhmf=False)),
        ("F9",    "Strict 1-Gyr z>=5 All (DPL)",                   dict(dataset_mode='strict_z5', smf_type='dpl')),
        ("F10",   "Strict 1-Gyr z>=5 Non-LRD (DPL)",               dict(dataset_mode='strict_z5_nonlrd', smf_type='dpl')),
        ("F11",   "ERDF Mid mu_lam=-0.7 All (DPL)",                dict(dataset_mode='all_z4', mu_lam=-0.7)),
        ("F12",   "ERDF High mu_lam=-0.5 All (DPL)",               dict(dataset_mode='all_z4', mu_lam=-0.5)),
        ("F12nl", "ERDF High mu_lam=-0.5 Non-LRD (DPL)",           dict(dataset_mode='nonlrd_z4', mu_lam=-0.5)),
        ("F13",   "ERDF Mid mu_lam=-0.7 Non-LRD (DPL)",            dict(dataset_mode='nonlrd_z4', mu_lam=-0.7)),
        ("F13s",  "Broader ERDF sig_lam=0.6 All (DPL)",            dict(dataset_mode='all_z4', sig_lam=0.6)),
        ("F14",   "JADES CIGALE M* All (DPL)",                     dict(dataset_mode='jades_cigale')),
        ("F15",   "No-UL Check All (excl 3 ULs, DPL)",             dict(dataset_mode='all_z4_noul')),
        ("F16",   "Virial Shift delta_SE=-0.5 All (invariance)",   dict(dataset_mode='all_z4', delta_se=-0.5)),
        ("F17",   "Virial Shift delta_SE=-0.8 All (invariance)",   dict(dataset_mode='all_z4', delta_se=-0.8)),
    ]
    res = run_joint_batch([(k, kw) for k, _, kw in cfgs_std], a10_bounds=(4.6, 8.6), a10_n=41,
                          b_bounds=(0.4, 2.6), b_n=45, sy_bounds=(0.10, 1.50), sy_n=29, ns_grid=81, nm_grid=96)
    res_f20 = run_joint_batch([("F20", dict(dataset_mode='all_z4', smf_type='dpl'))], a10_bounds=(4.6, 8.6), a10_n=41,
                              b_bounds=(0.4, 2.6), b_n=45, sy_bounds=(0.10, 1.50), sy_n=29, ns_grid=161, nm_grid=191)
    res["F20"] = res_f20["F20"]

    all_titles = [(k, t) for k, t, _ in cfgs_std] + [("F20", "High-Res Quadrature Check on F1 (161x191)")]
    for key, title in all_titles:
        r = res[key]
        print(f"  {key:5s} {title:44s} | a10={fmt_q(r['a10'])} | a9={fmt_q(r['a9'])} | a30={fmt_q(r['a30'])}")
        print(f"        {'':44s} | b={fmt_q(r['beta'])} | sy={fmt_q(r['sy'])} | "
              f"<pQ>={r['pq_mean']:.4f} <fBL>={r['fbl_mean']:.3f} P(b<1.61)={r['p_beta_lt_g20']:.3f} "
              f"P(a10>G20)={r['p_a10_gt_g20']:.3f} P(a9>G20)={r['p_a9_gt_g20']:.3f} P(a10<P23)={r['p_a10_lt_p23']:.3f}")

    # Verify Quadrature Convergence (F1 vs F20) & Virial Shift-Invariance Theorem (F1 vs F16/F17)
    for k in ('a10', 'a9', 'a30', 'beta', 'sy'):
        assert np.max(np.abs(res['F1'][k] - res['F20'][k])) < 0.02, f"Quadrature convergence failed on {k}"
    for key, dse in [('F16', -0.5), ('F17', -0.8)]:
        assert np.max(np.abs((res[key]['a10'] - res['F1']['a10']) - dse)) < 1e-3
        assert np.max(np.abs(res[key]['beta'] - res['F1']['beta'])) < 1e-3
        assert np.max(np.abs(res[key]['sy'] - res['F1']['sy'])) < 1e-3
        assert abs(res[key]['pq_mean'] - res['F1']['pq_mean']) < 1e-4
        assert abs(res[key]['fbl_mean'] - res['F1']['fbl_mean']) < 1e-4
    print("  [PASS] High-resolution quadrature convergence (<0.02 dex) & Virial Shift-Invariance Theorem (<1e-3 dex) verified.")

    # Empirical Eddington-ratio check on F1 vs F11 vs F12 against observed JADES z>=4 (N=17) & SHELLQs (N=9)
    j_ledd = np.array([math.log10(r['ledd']) for r in JADES_Z4])
    sh_ledd = 46.1 - SHELLQS_9[:, 2] - 38.1004
    S_g = np.linspace(6.5, 12.1, 81); M_g = np.linspace(2.0, 11.5, 96); ds = S_g[1]-S_g[0]
    phi5 = phi_smf_dpl(S_g, '4.5-5.5'); phi6 = phi_smf_dpl(S_g, '5.5-6.5')
    l_pts = np.linspace(43.8, 47.0, 65); l_sh = np.linspace(46.0, 46.2, 21)
    print("\n  [ERDF Check] Observed JADES z>=4 (N=17): median log10(lam_Edd) = "
          f"{np.median(j_ledd):+.2f}, mean = {np.mean(j_ledd):+.2f}+/-{np.std(j_ledd)/math.sqrt(len(j_ledd)):.2f} "
          f"| SHELLQs (N=9): mean = {np.mean(sh_ledd):+.2f}+/-{np.std(sh_ledd)/3.0:.2f}")
    for key, mu_l in [('F1', -1.0), ('F11', -0.7), ('F12', -0.5)]:
        a10, beta, sy = res[key]['a10'][2], res[key]['beta'][2], res[key]['sy'][2]
        p_ms = np.exp(-0.5*((M_g[:,None]-(a10+beta*(S_g-10.0))[None,:])/sy)**2)/(math.sqrt(2*math.pi)*sy)
        pm_j = (p_ms @ (phi5 * np.exp(-0.5*((S_g - 9.0)/0.8)**2))) * ds
        M2, L2 = M_g[:,None], l_pts[None,:]; lam = L2 - M2 - 38.1004
        p_lam = np.exp(-0.5*((lam - mu_l)/0.4)**2)/(math.sqrt(2*math.pi)*0.4)
        w_bar = 3.0 + (M2 - 6.60 - 0.47*(L2 - 44.1139))/2.06
        Wj = pm_j[:,None] * p_lam * (0.5 * special.erfc((math.log10(1000.0) - w_bar)/(math.sqrt(2.0)*0.14)))
        mean_j = float(np.sum(Wj * lam) / np.sum(Wj))
        pm_s = (p_ms @ phi6) * ds
        M2s, L2s = M_g[:,None], l_sh[None,:]; lams = L2s - M2s - 38.1004
        Ws = pm_s[:,None] * (np.exp(-0.5*((lams - mu_l)/0.4)**2)/(math.sqrt(2*math.pi)*0.4)) * \
             (0.5 * special.erfc((math.log10(2000.0) - (0.5*M2s - 0.25*L2s + 10.8))/(math.sqrt(2.0)*0.14)))
        mean_s = float(np.sum(Ws * lams) / np.sum(Ws))
        print(f"               {key:3s} (mu_lam={mu_l:+.1f}): pred JADES mean = {mean_j:+.2f} (offset {mean_j-np.mean(j_ledd):+.2f} dex), pred SHELLQs mean = {mean_s:+.2f}")

    # Suite 3B: Matched-Likelihood 3 <= z < 4 vs z >= 4 Comparison (JWST-only on BOTH sides, prior box a10 in [3.0,9.0], b in [0.4,2.6], sy in [0.10,1.50])
    print("\n" + "=" * 94)
    print("SUITE 3B: MATCHED-LIKELIHOOD 3 <= z < 4 vs z >= 4 COMPARISON (JWST-ONLY ON BOTH SIDES)")
    print("=" * 94)
    m_cfgs = [
        ("M1",  "JWST-only z>=4 All (JADES+CR, N=55)",         dict(dataset_mode='all_z4',       use_shellqs=False, use_taylor_bhmf=False)),
        ("M2",  "JWST-only 3<=z<4 All (JADES+CR, N=29)",       dict(dataset_mode='z34_jcr_all',  use_shellqs=False, use_taylor_bhmf=False)),
        ("M2L", "JWST-only 3<=z<4 All (+Li25a dedup, N=45)",   dict(dataset_mode='z34_all_li',   use_shellqs=False, use_taylor_bhmf=False)),
        ("M3",  "JWST-only z>=4 Non-LRD (JADES+CR, N=29)",     dict(dataset_mode='nonlrd_z4',    use_shellqs=False, use_taylor_bhmf=False)),
        ("M4",  "JWST-only 3<=z<4 Non-LRD (JADES+CR, N=25)",   dict(dataset_mode='z34_jcr_nonlrd', use_shellqs=False, use_taylor_bhmf=False)),
        ("M4L", "JWST-only 3<=z<4 Non-LRD (+Li25a, N=41)",     dict(dataset_mode='z34_nonlrd_li',  use_shellqs=False, use_taylor_bhmf=False)),
    ]
    m_res = run_joint_batch([(k, kw) for k, _, kw in m_cfgs], a10_bounds=(3.0, 9.0), a10_n=61,
                            b_bounds=(0.4, 2.6), b_n=45, sy_bounds=(0.10, 1.50), sy_n=29, ns_grid=81, nm_grid=96)
    for key, title, _ in m_cfgs:
        r = m_res[key]; res[key] = r
        print(f"  {key:4s} {title:44s} | a10={fmt_q(r['a10'])} [edge_lo={r['edge_a10'][0]:.3f}] | b={fmt_q(r['beta'])} | sy={fmt_q(r['sy'])} [edge_hi={r['edge_sy'][1]:.3f}]")

    pairs = [
        ("Matched JADES+CR All (M1 - M2)",         'M1', 'M2'),
        ("JADES+CR vs +Li25a All (M1 - M2L)",      'M1', 'M2L'),
        ("Matched JADES+CR Non-LRD (M3 - M4)",     'M3', 'M4'),
        ("JADES+CR vs +Li25a Non-LRD (M3 - M4L)",  'M3', 'M4L'),
    ]
    for lbl, kh, kl in pairs:
        p, q = p_diff_gt0(res[kh], res[kl])
        res[f"d_{kh}_{kl}"] = (p, q)
        print(f"  >> {lbl:40s}: Delta_a10 = {q[2]:+.2f}+{q[3]-q[2]:.2f}/-{q[2]-q[1]:.2f} [{q[0]:+.2f},{q[4]:+.2f}], P(>0)={p:.3f}")
    assert res["d_M1_M2"][0] < 0.90 and res["d_M1_M2"][1][0] < 0.0
    assert res["d_M3_M4"][0] < 0.75 and res["d_M3_M4L"][0] < 0.65

    # Fixed-scatter diagnostic slice (beta=1.0, sy=0.65) for ALL FOUR pairs
    f_res = run_joint_batch([
        ('hi_a', dict(dataset_mode='all_z4',        use_shellqs=False, use_taylor_bhmf=False)),
        ('lo_a', dict(dataset_mode='z34_jcr_all',   use_shellqs=False, use_taylor_bhmf=False)),
        ('lo_al',dict(dataset_mode='z34_all_li',    use_shellqs=False, use_taylor_bhmf=False)),
        ('hi_n', dict(dataset_mode='nonlrd_z4',     use_shellqs=False, use_taylor_bhmf=False)),
        ('lo_n', dict(dataset_mode='z34_jcr_nonlrd',use_shellqs=False, use_taylor_bhmf=False)),
        ('lo_nl',dict(dataset_mode='z34_nonlrd_li', use_shellqs=False, use_taylor_bhmf=False)),
    ], a10_bounds=(3.0, 9.0), a10_n=61, fix_beta=1.0, fix_sy=0.65)
    print("  [Fixed beta=1.0, sy=0.65 diagnostic slice across all four pairs]:")
    for lbl, kh, kl in [
        ("All (J+CR)",       'hi_a', 'lo_a'),
        ("All (+Li25a)",     'hi_a', 'lo_al'),
        ("Non-LRD (J+CR)",   'hi_n', 'lo_n'),
        ("Non-LRD (+Li25a)", 'hi_n', 'lo_nl'),
    ]:
        pf, qf = p_diff_gt0(f_res[kh], f_res[kl])
        print(f"    {lbl:18s}: hi={f_res[kh]['a10'][2]:.2f}, lo={f_res[kl]['a10'][2]:.2f}, Delta={qf[2]:+.2f} [{qf[0]:+.2f},{qf[4]:+.2f}] (P={pf:.3f})")
    return res

# ==============================================================================
# 5. SUITE 4: OUT-OF-SAMPLE SOLTAN (ROBERTS+26) & STACKING (GERIS+25) CHECKS
# ==============================================================================
def run_suite4_crosschecks(res):
    print("\n" + "=" * 94)
    print("SUITE 4: OUT-OF-SAMPLE CROSS-CHECKS (ROBERTS+26 SOLTAN & GERIS+25 STACKING)")
    print("=" * 94)
    S_g = np.linspace(6.5, 12.1, 113); M_g = np.linspace(2.0, 11.5, 141)
    ds, dm = S_g[1]-S_g[0], M_g[1]-M_g[0]
    phi55_dpl = 0.5*(phi_smf_dpl(S_g, '4.5-5.5') + phi_smf_dpl(S_g, '5.5-6.5'))
    phi55_sch = 0.5*(phi_smf_sch(S_g, '4.5-5.5') + phi_smf_sch(S_g, '5.5-6.5'))
    phi4_dpl  = phi_smf_dpl(S_g, '3.5-4.5')
    phi4_sch  = phi_smf_sch(S_g, '3.5-4.5')
    l_pts = np.linspace(38.0, 46.5, 171); dl = l_pts[1]-l_pts[0]
    M2, L2 = M_g[:, None], l_pts[None, :]; L_lin = 10.0**L2
    sig_w = 0.14; s_ln = 2.0 * math.log(10.0) * sig_w; w0 = math.log10(1000.0)

    def eval_oos(name, a10, beta, sy, smf_type, f_act, dse=0.0):
        phi55 = phi55_dpl if smf_type == 'dpl' else phi55_sch
        phi4  = phi4_dpl  if smf_type == 'dpl' else phi4_sch
        p_ms = np.exp(-0.5*((M_g[:,None] - (a10 + beta*(S_g-10.0))[None,:])/sy)**2)/(math.sqrt(2*math.pi)*sy)
        bhmf55 = (p_ms @ phi55) * ds
        m610 = (M_g >= 6.0) & (M_g <= 10.0)
        log_rho55 = math.log10(np.trapezoid((10.0**M_g[m610]) * bhmf55[m610], M_g[m610]))
        bhmf4 = (p_ms @ phi4) * ds
        log_phi626 = math.log10(max(float(np.interp(6.26 + dse, M_g, bhmf4)), 1e-30))

        lam_true = L2 - M2 - 38.1004
        p_lam = np.exp(-0.5*((lam_true - (-1.0 - dse))/0.4)**2)/(math.sqrt(2*math.pi)*0.4)
        w_bar = 3.0 + ((M2 - dse) - 6.60 - 0.47*(L2 - 44.1139))/2.06
        p_nd = 1.0 - 0.5*special.erfc((w0 - w_bar)/(math.sqrt(2.0)*sig_w)) * (L2 >= 43.8)
        # Exact conditional second moment E[FWHM^2 * I(non-det) | M, L]: for L >= 43.8 non-detection requires w < w0
        p_nd_f2 = np.where(L2 >= 43.8, 0.5*special.erfc(-((w0 - w_bar)/sig_w - s_ln)/math.sqrt(2.0)), 1.0)
        fwhm_sq_nd = (10.0**(2.0*w_bar + 0.5*s_ln**2)) * p_nd_f2

        st = []
        for s0 in [8.90, 8.01]:
            ps = np.exp(-0.5*((S_g - s0)/0.55)**2); ps /= np.sum(ps)*ds
            pm = (p_ms @ ps) * ds
            Wb = pm[:,None] * p_lam
            W = Wb * p_nd
            nnd = np.sum(W) * dm * dl
            mL = np.sum(W * L_lin) * dm * dl / max(nnd, 1e-300)
            fw = math.sqrt(np.sum(Wb * L_lin * fwhm_sq_nd) * dm * dl / max(np.sum(W * L_lin) * dm * dl, 1e-300))
            logM_f = 6.60 + 0.47*(math.log10(max(f_act*mL, 1e-30)) - 44.1139) + 2.06*math.log10(max(fw, 10.0)/1000.0)
            logM_1 = 6.60 + 0.47*(math.log10(max(mL, 1e-30)) - 44.1139) + 2.06*math.log10(max(fw, 10.0)/1000.0)
            st.append((logM_f, logM_1, fw))
        print(f"  {name:26s} | log_rho55={log_rho55:4.2f} | log_Phi626={log_phi626:5.2f} | "
              f"Stack8.9: M={st[0][0]:4.2f}..{st[0][1]:4.2f} (W={st[0][2]:4.0f}) | Stack8.0: M={st[1][0]:4.2f}..{st[1][1]:4.2f} (W={st[1][2]:4.0f})")
        return log_rho55, log_phi626, st

    print("  Observed benchmarks: Roberts+26 Mod-Shen log_rho55 = 4.4+/-0.3 (Table 3: RV15=2.84, Li25b=4.21, P23=5.04)")
    print("                       Geris+25 log_Phi626 = -2.24+/-0.40 | 5<z<7 stacks: s=8.90 -> M=6.35+0.37/-0.36 (W=1000+162/-135), s=8.01 -> M=6.30+0.37/-0.36 (W=1012+164/-145)")
    o_f1  = eval_oos("F1: Fiducial All (DPL)",    res['F1']['a10'][2], res['F1']['beta'][2], res['F1']['sy'][2], 'dpl', res['F1']['fbl_mean'])
    o_f1w = eval_oos("F1w: Wide Prior All",       res['F1w']['a10'][2], res['F1w']['beta'][2], res['F1w']['sy'][2], 'dpl', res['F1w']['fbl_mean'])
    o_f7  = eval_oos("F7: Linear Prior All",      res['F7']['a10'][2], res['F7']['beta'][2], res['F7']['sy'][2], 'dpl', res['F7']['fbl_mean'])
    o_f2  = eval_oos("F2: Non-LRD (DPL)",         res['F2']['a10'][2], res['F2']['beta'][2], res['F2']['sy'][2], 'dpl', res['F2']['fbl_mean'])
    o_f3  = eval_oos("F3: All (Schechter)",       res['F3']['a10'][2], res['F3']['beta'][2], res['F3']['sy'][2], 'sch', res['F3']['fbl_mean'])
    o_f4  = eval_oos("F4: Non-LRD (Schechter)",   res['F4']['a10'][2], res['F4']['beta'][2], res['F4']['sy'][2], 'sch', res['F4']['fbl_mean'])
    o_f16 = eval_oos("F16: All delta_SE=-0.5",    res['F16']['a10'][2], res['F16']['beta'][2], res['F16']['sy'][2], 'dpl', res['F16']['fbl_mean'], -0.5)
    o_g20 = eval_oos("Local G20 All (DPL)",       6.66, 1.61, 0.81, 'dpl', 0.25)
    o_rv  = eval_oos("Local RV15 sig=0.55 (DPL)", 6.40, 1.05, 0.55, 'dpl', 0.50)
    o_li  = eval_oos("Li+25b (DPL)",              6.95, 1.07, 0.91, 'dpl', 0.15)
    o_z26 = eval_oos("Ziparo+26 (DPL)",           7.64, 1.17, 0.97, 'dpl', 0.03)
    o_p23 = eval_oos("Pacucci+23 (DPL)",          8.17, 1.06, 0.70, 'dpl', 0.02)

    assert abs(o_f1[0] - 4.4) < 0.3 and abs(o_f1[1] - (-2.24)) < 0.40
    assert abs(o_f1[2][0][0] - 6.35) < 0.37 and abs(o_f1[2][1][1] - 6.30) < 0.37
    assert abs(o_p23[0] - 5.04) < 0.10 and abs(o_li[0] - 4.21) < 0.10
    assert o_z26[0] > 4.80 and o_p23[0] > 5.00
    assert o_g20[1] < -3.00

# ==============================================================================
# 6. SUITE 5: SYNTHETIC MOCK RECOVERY & PRIOR-TRUNCATION BIAS DIAGNOSIS
# ==============================================================================
def run_suite5_mock_recovery():
    print("\n" + "=" * 94)
    print("SUITE 5: SYNTHETIC MOCK RECOVERY & PRIOR-TRUNCATION BIAS DIAGNOSIS UNDER UNKNOWN T(s_o)")
    print("=" * 94)
    S_g = np.linspace(6.5, 12.1, 81); M_g = np.linspace(2.0, 11.5, 96)
    ds, dm = S_g[1]-S_g[0], M_g[1]-M_g[0]
    Ns, Nm = len(S_g), len(M_g)
    phi5 = phi_smf_dpl(S_g, '4.5-5.5'); phi6 = phi_smf_dpl(S_g, '5.5-6.5')
    phi45 = 0.5*(phi_smf_dpl(S_g, '3.5-4.5') + phi_smf_dpl(S_g, '4.5-5.5'))
    om_sh  = omega_shellqs(M_g)
    om_jad = omega_jwst_ha(M_g, S_g, l_min=43.8, l_max=47.0, fwhm_min=1000.0, mu_lam=-1.0, sig_lam=0.4, sig_w=0.14, include_host_disp=True, z=5.2)
    om_cr  = omega_jwst_ha(M_g, S_g, l_min=44.0, l_max=47.0, fwhm_min=1000.0, mu_lam=-1.0, sig_lam=0.4, sig_w=0.14, include_host_disp=True, z=5.2)
    s_pdf = phi5 / np.sum(phi5)
    bW = np.array([0.5*(special.erf((SHELLQS_BIN_EDGES[b+1]-S_g)/(math.sqrt(2)*0.35)) -
                        special.erf((SHELLQS_BIN_EDGES[b]-S_g)/(math.sqrt(2)*0.35))) * phi6 * ds for b in range(5)])

    def sample_jwst(rng, n_t, a10, beta, sy, l_min, st_m, st_s):
        objs = []
        while len(objs) < n_t:
            s = rng.choice(S_g, size=40000, p=s_pdf) + rng.uniform(-0.5*ds, 0.5*ds, size=40000)
            m = a10 + beta*(s - 10.0) + rng.normal(0.0, sy, size=40000)
            L = m + rng.normal(-1.0, 0.4, size=40000) + 38.1004
            log_fw = 3.0 + (m - 6.60 - 0.47*(L - 44.1139))/2.06 + rng.normal(0.0, 0.14, size=40000)
            Re = 0.8 * (10.0**(s - 10.0))**0.20 * (6.2/6.0)**(-0.6)
            fw_cut = np.maximum(1000.0, 2.0*2.355*np.sqrt(4.3009e-6 * 2.0*(10.0**s)/(8.22*Re)))
            det = (L >= l_min) & (L <= 47.0) & (10.0**log_fw >= fw_cut)
            if not np.any(det): continue
            so = s[det] + rng.normal(0.0, 0.35, size=np.sum(det))
            mo = m[det] + rng.normal(0.0, 0.40, size=np.sum(det))
            keep = rng.random(size=len(so)) < np.exp(-0.5*((so - st_m)/st_s)**2)
            for sv, mv in zip(so[keep], mo[keep]):
                objs.append((float(sv), float(mv)))
                if len(objs) >= n_t: break
        return objs

    suites = [
        ("Truth 1 (G20-like, real-N)",          6.66, 1.61, 0.81, 0.030, 0.25,  17,  38,  9, 1.0, 8),
        ("Truth 2 (Flatter/Mid, real-N)",       7.20, 1.05, 0.55, 0.030, 0.15,  17,  38,  9, 1.0, 8),
        ("Truth 1 (G20-like, true 5x large-N)", 6.66, 1.61, 0.81, 0.030, 0.25, 100, 200, 45, 5.0, 4),
    ]
    Ks_jad_l, Km_jad_l, Ks_cr_l, Km_cr_l, Ks_sh_l, Km_sh_l = [], [], [], [], [], []
    reals = []; ij = ic = ish = 0
    for sid, (label, a_t, b_t, sy_t, pq_t, fbl_t, n_j, n_c, n_sh, scale_v, n_rep) in enumerate(suites):
        p_ms_t = np.exp(-0.5*((M_g[:,None]-(a_t+b_t*(S_g-10.0))[None,:])/sy_t)**2)/(math.sqrt(2*math.pi)*sy_t)
        O_s_t = (p_ms_t * om_sh[:,None]).sum(axis=0)*dm
        lam_b_t = scale_v * pq_t * V_SHELLQS * (bW @ O_s_t)
        P_sh = p_ms_t * om_sh[:,None] * phi6[None,:]; P_sh_f = P_sh.ravel()/P_sh.sum()
        bhmf_t = (p_ms_t @ phi45)*ds; lphi_t = np.log10(fbl_t*np.interp(T_LOGM, M_g, bhmf_t))
        for seed in range(n_rep):
            rng = np.random.default_rng(2000 + seed + int(100*a_t) + n_j)
            jad = sample_jwst(rng, n_j, a_t, b_t, sy_t, 43.8, 8.9, 0.65)
            cr  = sample_jwst(rng, n_c, a_t, b_t, sy_t, 44.0, 9.1, 0.70)
            sh_cnt = rng.poisson(lam_b_t).astype(float)
            im, is_ = np.unravel_index(rng.choice(len(P_sh_f), size=n_sh, p=P_sh_f), P_sh.shape)
            sh_arr = np.column_stack([S_g[is_]+rng.normal(0.0, 0.35, n_sh), M_g[im]+rng.normal(0.0, 0.40, n_sh)])
            t_phi = 10.0**(lphi_t + rng.normal(0.0, T_SIG_TOT / math.sqrt(scale_v)))
            for objs, ksl, kml in [(jad, Ks_jad_l, Km_jad_l), (cr, Ks_cr_l, Km_cr_l)]:
                so = np.array([o[0] for o in objs]); mo = np.array([o[1] for o in objs])
                ksl.append(np.exp(-0.5*((so[:,None]-S_g[None,:])/0.35)**2)/(math.sqrt(2*math.pi)*0.35) * phi5[None,:] * ds)
                kml.append(np.exp(-0.5*((mo[:,None]-M_g[None,:])/0.40)**2)/(math.sqrt(2*math.pi)*0.40) * dm)
            so, mo = sh_arr[:,0], sh_arr[:,1]
            Ks_sh_l.append(np.exp(-0.5*((so[:,None]-S_g[None,:])/0.35)**2)/(math.sqrt(2*math.pi)*0.35) * phi6[None,:] * ds)
            Km_sh_l.append(np.exp(-0.5*((mo[:,None]-M_g[None,:])/0.40)**2)/(math.sqrt(2*math.pi)*0.40) * dm)
            reals.append((sid, slice(ij, ij+n_j), slice(ic, ic+n_c), slice(ish, ish+n_sh), n_j, n_c, sh_cnt, t_phi, scale_v))
            ij += n_j; ic += n_c; ish += n_sh

    Ks_jad = np.ascontiguousarray(np.vstack(Ks_jad_l).T); Km_jad = np.ascontiguousarray(np.vstack(Km_jad_l).T)
    Ks_cr  = np.ascontiguousarray(np.vstack(Ks_cr_l).T);  Km_cr  = np.ascontiguousarray(np.vstack(Km_cr_l).T)
    Ks_sh  = np.ascontiguousarray(np.vstack(Ks_sh_l).T);  Km_sh  = np.ascontiguousarray(np.vstack(Km_sh_l).T)
    n_sh_tot = Ks_sh.shape[1]
    S_extra = np.ascontiguousarray(np.hstack([Ks_sh, bW.T, (phi45 * ds)[:, None]]))
    w_z_jad = dm * ds * om_jad * (phi5 * (S_g >= 7.8))[None, :]
    w_z_cr  = dm * ds * om_cr  * (phi5 * (S_g >= 7.8))[None, :]
    t_idx = np.clip(np.searchsorted(M_g, T_LOGM) - 1, 0, Nm - 2)
    t_fr  = (T_LOGM - M_g[t_idx]) / (M_g[t_idx + 1] - M_g[t_idx])

    a10_g = np.linspace(4.8, 8.4, 37); b_g = np.linspace(0.4, 2.4, 41); sy_g = np.linspace(0.15, 1.35, 25)
    Na, Nb, Nsy = len(a10_g), len(b_g), len(sy_g)
    priors = {
        'log_orig': (np.logspace(math.log10(0.002), math.log10(0.05), 40), np.logspace(math.log10(0.01), math.log10(0.50), 50)),
        'log_wide': (np.logspace(math.log10(0.002), math.log10(0.20), 45), np.logspace(math.log10(0.01), math.log10(1.00), 50)),
        'lin_orig': (np.linspace(0.002, 0.05, 40), np.linspace(0.01, 0.50, 50)),
    }
    lps = [{k: np.full((Na, Nb, Nsy), -np.inf) for k in ('log_orig', 'log_wide', 'lin_orig', 'biv_orig')} for _ in reals]
    s_rel = S_g - 10.0; inv2p = 1.0 / math.sqrt(2.0 * math.pi)

    # Single batched separable pass over (beta, sy) for all 20 synthetic realizations
    for ib, beta in enumerate(b_g):
        d2 = -0.5 * (M_g[None, :, None] - (a10_g[:, None] + (beta * s_rel)[None, :])[:, None, :])**2
        for isy, sy in enumerate(sy_g):
            p_ms = np.exp(d2 / (sy * sy)) * (inv2p / sy)
            Tj = ((p_ms * om_jad[None, :, :]).reshape(Na * Nm, Ns) @ Ks_jad).reshape(Na, Nm, -1)
            pj_num = np.einsum('ami,mi->ai', Tj, Km_jad); pj_den = dm * Tj.sum(axis=1)
            Zj = np.einsum('ams,ms->a', p_ms, w_z_jad)
            Tc = ((p_ms * om_cr[None, :, :]).reshape(Na * Nm, Ns) @ Ks_cr).reshape(Na, Nm, -1)
            pc_num = np.einsum('ami,mi->ai', Tc, Km_cr); pc_den = dm * Tc.sum(axis=1)
            Zc = np.einsum('ams,ms->a', p_ms, w_z_cr)
            Te = (p_ms.reshape(Na * Nm, Ns) @ S_extra).reshape(Na, Nm, -1)
            Tsh = Te[:, :, :n_sh_tot] * om_sh[None, :, None]
            psh_num = np.einsum('ami,mi->ai', Tsh, Km_sh); psh_den = dm * Tsh.sum(axis=1)
            r_sb_base = V_SHELLQS * dm * np.einsum('amb,m->ab', Te[:, :, n_sh_tot:n_sh_tot + 5], om_sh)
            bhmf_m = Te[:, :, -1]
            r_t = np.log10(np.maximum((1.0 - t_fr[None, :]) * bhmf_m[:, t_idx] + t_fr[None, :] * bhmf_m[:, t_idx + 1], 1e-30))

            lpj_r = np.log(np.maximum(pj_num, 1e-300) / np.maximum(pj_den, 1e-300))
            lpj_n = np.log(np.maximum(pj_num, 1e-300))
            lpc_r = np.log(np.maximum(pc_num, 1e-300) / np.maximum(pc_den, 1e-300))
            lpc_n = np.log(np.maximum(pc_num, 1e-300))
            lpsh  = np.log(np.maximum(psh_num, 1e-300) / np.maximum(psh_den, 1e-300))
            lZj   = np.log(np.maximum(Zj, 1e-300)); lZc = np.log(np.maximum(Zc, 1e-300))

            for ri, (_, slj, slc, slsh, nj, nc, sh_cnt, t_phi, scale_v) in enumerate(reals):
                ll_c = lpj_r[:, slj].sum(axis=1) + lpc_r[:, slc].sum(axis=1) + lpsh[:, slsh].sum(axis=1)
                ll_b = lpj_n[:, slj].sum(axis=1) - nj * lZj + lpc_n[:, slc].sum(axis=1) - nc * lZc + lpsh[:, slsh].sum(axis=1)
                r_sb = scale_v * r_sb_base
                t_sig = T_SIG_TOT / math.sqrt(scale_v)
                for pname, (pq_g, fbl_g) in priors.items():
                    lb = pq_g[None, :, None] * r_sb[:, None, :]
                    ll_pq = special.logsumexp(np.sum(sh_cnt[None, None, :] * np.log(np.maximum(lb, 1e-300)) - lb, axis=2), axis=1) - math.log(len(pq_g))
                    c2 = np.sum(((np.log10(t_phi)[None, None, :] - np.log10(fbl_g)[None, :, None] - r_t[:, None, :]) / t_sig[None, None, :])**2, axis=2)
                    ll_fbl = special.logsumexp(-0.5 * c2, axis=1) - math.log(len(fbl_g))
                    lps[ri][pname][:, ib, isy] = ll_c + ll_pq + ll_fbl
                    if pname == 'log_orig':
                        lps[ri]['biv_orig'][:, ib, isy] = ll_b + ll_pq + ll_fbl

    A10, B, SY = np.meshgrid(a10_g, b_g, sy_g, indexing='ij')
    for sid, (label, a_t, b_t, sy_t, pq_t, fbl_t, n_j, n_c, n_sh, scale_v, n_rep) in enumerate(suites):
        meds = {k: [] for k in ('log_orig', 'log_wide', 'lin_orig', 'biv_orig')}
        covs = {k: [0, 0, 0] for k in ('log_orig', 'log_wide', 'lin_orig', 'biv_orig')}
        for ri, rinfo in enumerate(reals):
            if rinfo[0] != sid: continue
            for k, lp in lps[ri].items():
                w = np.exp(lp - np.max(lp)); w /= w.sum()
                def q3(arr):
                    f = arr.ravel(); wf = w.ravel(); idx = np.argsort(f)
                    return np.interp([0.16, 0.50, 0.84], np.cumsum(wf[idx]), f[idx])
                ca, cb, cs = q3(A10), q3(B), q3(SY)
                meds[k].append([ca[1], cb[1], cs[1]])
                if ca[0] <= a_t <= ca[2]: covs[k][0] += 1
                if cb[0] <= b_t <= cb[2]: covs[k][1] += 1
                if cs[0] <= sy_t <= cs[2]: covs[k][2] += 1

        print(f"\n  {label} [truth: a10={a_t}, b={b_t}, sy={sy_t}, pQ={pq_t}, fBL={fbl_t}]:")
        means = {}
        for k, tag in [
            ('log_orig', 'Cond-MSA (log [0.05,0.50])'),
            ('log_wide', 'Cond-MSA (log [0.20,1.00])'),
            ('lin_orig', 'Cond-MSA (lin [0.05,0.50])'),
            ('biv_orig', 'Naive Biv (log [0.05,0.50])'),
        ]:
            m = np.mean(meds[k], axis=0); means[k] = m
            c = covs[k]; tc = sum(c) / (3.0 * n_rep)
            print(f"    {tag:28s}: bias=({m[0]-a_t:+.2f}, {m[1]-b_t:+.2f}, {m[2]-sy_t:+.2f}) "
                  f"68%cov=({c[0]}/{n_rep},{c[1]}/{n_rep},{c[2]}/{n_rep}={100*tc:.0f}%)")

        if n_j == 17 and a_t < 7.0:
            assert (means['log_orig'][0] - a_t) > 0.25
            assert abs(means['log_wide'][0] - a_t) < 0.15 and abs(means['lin_orig'][0] - a_t) < 0.15
            assert (means['biv_orig'][0] - a_t) > 0.80
        elif n_j == 17 and a_t > 7.0:
            assert abs(means['log_orig'][0] - a_t) < 0.20 and (means['biv_orig'][0] - a_t) > 0.45
        else:
            assert abs(means['log_wide'][0] - a_t) < 0.15 and abs(means['lin_orig'][0] - a_t) < 0.20
            assert (means['biv_orig'][0] - a_t) > 0.80

# ==============================================================================
# 7. MAIN: RUN ALL SUITES & SUMMARY ASSERTIONS
# ==============================================================================
def main():
    t0 = time.time()
    run_suite1_audits()
    run_suite2_silverman_validation()
    res = run_suite3_joint()
    run_suite4_crosschecks(res)
    run_suite5_mock_recovery()

    # Systematic envelope across all 21 delta_SE = 0 astrophysical & prior variants
    env_keys = ['F1', 'F1w', 'F2', 'F2w', 'F3', 'F4', 'F5', 'F6', 'F7', 'F7nl', 'F8', 'F8nl',
                'F9', 'F10', 'F11', 'F12', 'F12nl', 'F13', 'F13s', 'F14', 'F15']
    med_a10 = [res[k]['a10'][2] for k in env_keys]
    med_a9  = [res[k]['a9'][2]  for k in env_keys]
    med_a30 = [res[k]['a30'][2] for k in env_keys]
    med_b   = [res[k]['beta'][2] for k in env_keys]
    med_sy  = [res[k]['sy'][2]  for k in env_keys]
    u90_a10 = (min(res[k]['a10'][0] for k in env_keys), max(res[k]['a10'][4] for k in env_keys))
    u90_b   = (min(res[k]['beta'][0] for k in env_keys), max(res[k]['beta'][4] for k in env_keys))
    u90_sy  = (min(res[k]['sy'][0] for k in env_keys), max(res[k]['sy'][4] for k in env_keys))

    print("\n" + "=" * 94)
    print("FINAL SUMMARY BOUNDS (PC-008584, STANDARD SE CALIBRATION delta_SE = 0)")
    print("=" * 94)
    for tag, k in [("Fiducial All (F1)", 'F1'), ("Wide-Prior All (F1w)", 'F1w'),
                   ("Linear-Prior All (F7)", 'F7'), ("Fiducial Non-LRD (F2)", 'F2'), ("Wide-Prior Non-LRD (F2w)", 'F2w')]:
        r = res[k]
        print(f"  {tag:24s}: a10={fmt_q(r['a10'])} | a9={fmt_q(r['a9'])} | a30={fmt_q(r['a30'])}")
        print(f"  {'':24s}  beta={fmt_q(r['beta'])} | sig_y={fmt_q(r['sy'])} | "
              f"P(b<1.61)={r['p_beta_lt_g20']:.3f} P(a10>G20)={r['p_a10_gt_g20']:.3f} P(a9>G20)={r['p_a9_gt_g20']:.3f} P(a10<P23)={r['p_a10_lt_p23']:.3f}")
    print(f"  Systematic Envelope ({len(env_keys)} delta_SE=0 variants incl. prior/ERDF/BHMF sensitivity):")
    print(f"    Medians: a10 in [{min(med_a10):.2f}, {max(med_a10):.2f}], a9 in [{min(med_a9):.2f}, {max(med_a9):.2f}], a30 in [{min(med_a30):.2f}, {max(med_a30):.2f}]")
    print(f"             beta in [{min(med_b):.2f}, {max(med_b):.2f}], sig_y in [{min(med_sy):.2f}, {max(med_sy):.2f}]")
    print(f"    Union of 90% CIs: a10 in [{u90_a10[0]:.2f}, {u90_a10[1]:.2f}], beta in [{u90_b[0]:.2f}, {u90_b[1]:.2f}], sig_y in [{u90_sy[0]:.2f}, {u90_sy[1]:.2f}]")
    print(f"  Virial-Systematic Scaling (Theorem 2): a(M_*; delta_SE) = a(M_*; 0) + delta_SE, with beta & sig_y invariant.")

    # Key assertions on final robust & conditional bounds
    f1, f1w, f2 = res['F1'], res['F1w'], res['F2']
    assert 7.2 <= f1['a10'][2] <= 7.6 and 0.75 <= f1['beta'][2] <= 1.05 and 0.40 <= f1['sy'][2] <= 0.70
    assert 6.9 <= f1w['a10'][2] <= 7.3 and 0.60 <= f1w['p_a10_gt_g20'] <= 0.85
    assert 7.2 <= f2['a10'][2] <= 7.6 and 0.70 <= f2['beta'][2] <= 1.00 and 0.30 <= f2['sy'][2] <= 0.60
    # Upper-bound exclusion of Pacucci+23 (8.17) and Jones+25 (8.50) holds across ALL full z>=4 standard-ERDF variants:
    for k in ('F1', 'F1w', 'F2', 'F2w', 'F3', 'F4', 'F5', 'F6', 'F7', 'F7nl', 'F8', 'F8nl'):
        assert res[k]['a10'][4] <= 7.95, f"95% upper bound exceeded on {k}: {res[k]['a10'][4]}"
        assert res[k]['p_a10_lt_p23'] >= 0.99, f"P(a10<P23) failed on {k}: {res[k]['p_a10_lt_p23']}"
    print(f"\nALL VERIFICATION SUITES & ASSERTIONS PASSED in {time.time()-t0:.2f}s.")

if __name__ == '__main__':
    main()
