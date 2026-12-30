#!/usr/bin/env python3
"""
Verification & Reproducibility Suite for Physics Commons Problem PC-008584 (PC-8584)
Redshift evolution of the intrinsic black-hole -- host total stellar mass relation
between z ~ 0 and the first billion years (z ~ 4-7).

Requirements: Python 3 + stdlib + numpy + scipy ONLY. No network, no external file I/O.
All cited published datasets are embedded directly below with source references.
"""

import math
import os
import time
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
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

# Silverman+ (2025/2026, arXiv:2507.23066) SHELLQs blind survey volume: 650 deg^2, 6.18 <= z <= 6.40
V_SHELLQS = comoving_volume_shell(6.18, 6.40, 650.0)

# Local z ~ 0 scaling relations harmonized to log10(M_BH/M_sun) = a10 + beta * log10(M_*/10^10) + N(0, sig_y^2)
# Greene, Strader & Ho (2020, arXiv:1911.09678, Table 1) -- dynamical total M_*
# Reines & Volonteri (2015, arXiv:1508.06274, Eqs. 4-5) -- local BL AGN total M_*
# Kormendy & Ho (2013, arXiv:1304.7762, Eq. 10) -- classical bulges/ellipticals M_bulge (NOT total M_*)
LOCAL_BENCH = {
    'G20_all':  dict(a10=6.66, beta=1.61, sy=0.81),  # a(3e10)=7.43 => a10=7.43 - 1.61*log10(3) = 6.6618
    'G20_ETG':  dict(a10=7.26, beta=1.33, sy=0.65),
    'G20_LTG':  dict(a10=5.93, beta=1.61, sy=0.65),
    'RV15_AGN': dict(a10=6.40, beta=1.05, sy=0.55),  # int 0.24, total rms 0.55
    'KH13_blg': dict(a10=7.53, beta=1.16, sy=0.29),
}

# Shuntov+ (2025, arXiv:2410.08290, Table B.1) COSMOS-Web SMF [Mpc^-3 dex^-1]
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
    lm, lp, a = SMF_SCH[zbin]
    u = 10.0**(s - lm)
    return math.log(10.0) * (10.0**lp) * np.exp(-u) * (u**(a + 1.0))

def phi_smf_dpl(s, zbin):
    lm, lp, a1, a2 = SMF_DPL[zbin]
    u = 10.0**(s - lm)
    return math.log(10.0) * (10.0**lp) / (u**(-(a1 + 1.0)) + u**(-(a2 + 1.0)))

def phi_smf_z325(s):
    # Shuntov+25 3.0<z<3.5 Double Schechter: logM*=10.75, logPhi1=-4.02, a1=-1.59, logPhi2=-3.62, a2=-0.51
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

# Li+ (2025a, arXiv:2502.05048, Tables 1 & 2): 20 massive 3<z<4 BL AGN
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
# 4 sources in Jones+25 3<z<4 that are spatially identical (<0.03") to Li+25a massive hosts:
JONES_LI25A_OVERLAP_IDS = {'RUBIES-EGS 58237', 'RUBIES-EGS 15825', 'RUBIES-UDS 61627', 'RUBIES-UDS 5496'}

# Ding+ (2025, arXiv:2505.03876, Table 4) & Silverman+ (2025/2026, arXiv:2507.23066, Fig. 2a/2b):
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
SHELLQS_BIN_COUNTS = np.array([0.7, 2.7, 3.4, 3.9, 1.1]) * 1.4  # Total = 16.52 (Silverman+25 Sec. 3.3)

# Taylor+ (2025, arXiv:2409.06772, Table 2): active BL AGN BHMF at 3.5 < z < 6 [10^-6 Mpc^-3 dex^-1]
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

# Convert embedded tuples to dictionaries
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
CR_Z34_ALL = [r for r in JONES_ALL if not r['oid'].startswith('JADES') and 3.0 <= r['z'] < 4.0 and r['oid'] not in JONES_LI25A_OVERLAP_IDS]
CR_Z34_NONLRD = [r for r in CR_Z34_ALL if r['lrd'] == 0]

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
    w_bar = 0.5 * (M - delta_se) - 0.25 * L + 10.8  # Vestergaard & Osmer (2009) MgII scaling (Silverman+25)
    p_w = 0.5 * special.erfc((math.log10(fwhm_min) - w_bar) / (math.sqrt(2.0) * sig_w))
    return np.trapezoid(p_lam * p_w, l_pts, axis=1)

def omega_jwst_ha(m_grid, s_grid, l_min=43.8, l_max=47.0, fwhm_min=1000.0,
                  mu_lam=-1.0, sig_lam=0.4, sig_w=0.14, include_host_disp=True, z=5.2, delta_se=0.0):
    l_pts = np.linspace(l_min, l_max, 49)
    M, L = m_grid[:, None], l_pts[None, :]
    lam_true = L - M - 38.1004
    mu_lam_eff = mu_lam - delta_se
    p_lam = np.exp(-0.5 * ((lam_true - mu_lam_eff) / sig_lam)**2) / (math.sqrt(2.0 * math.pi) * sig_lam)
    # Reines+ (2013) / Greene & Ho (2005) H_alpha virial scaling inverted for mean log10(FWHM/km s^-1)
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

# ==============================================================================
# 2. SUITE 1: PUBLISHED-METHOD AUDITS & DEMOGRAPHIC FAILURE MATRIX
# ==============================================================================
def run_suite1_audits():
    print("=" * 90)
    print("SUITE 1: CATALOG INTEGRITY & PUBLISHED-METHOD AUDITS")
    print("=" * 90)

    # 1a. Verify GN-11836 typo and CEERS 2782 / RUBIES-EGS 50052 duplicate
    gn11836 = [r for r in JADES_ALL if r['oid'] == 'GN-11836'][0]
    implied_mbh = gn11836['lbol'] - 38.1004 - math.log10(gn11836['ledd'])
    assert abs(implied_mbh - 6.97) < 0.01, f"GN-11836 implied mass mismatch: {implied_mbh}"
    c2 = [r for r in JONES_ALL if r['oid'] == 'CEERS 2782'][0]
    r5 = [r for r in JONES_ALL if r['oid'] == 'RUBIES-EGS 50052'][0]
    sep_arcsec = 3600.0 * math.hypot((c2['ra'] - r5['ra']) * math.cos(math.radians(c2['dec'])), c2['dec'] - r5['dec'])
    assert sep_arcsec < 0.05, f"Duplicate separation unexpected: {sep_arcsec}"
    print(f"[Audit 1a] GN-11836 implied log M_BH = {implied_mbh:.2f} (vs Table 2 typo 6.06); "
          f"CEERS 2782 vs RUBIES-EGS 50052 sep = {sep_arcsec:.3f}\" (dz={abs(c2['z']-r5['z']):.4f}).")

    # 1b. Pacucci+23 / Jones+25 Eq. (4): prove +ln phi(x_i, z=5) contributes zero gradient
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
    assert max_diff_p23 < 1e-12, f"Pacucci Eq. (4) invariance failed: {max_diff_p23}"
    print(f"[Audit 1b] Pacucci+23/Jones+25 Eq. (4) MLE diff WITH vs WITHOUT +ln phi(x_i) = {max_diff_p23:.2e} (identically zero).")

    # LRD vs non-LRD observed stratification in Jones+25
    j4_nl = [r['mbh'] - r['mstar'] for r in jn_z4 if r['lrd'] == 0]
    j4_lr = [r['mbh'] - r['mstar'] for r in jn_z4 if r['lrd'] == 1]
    j3_nl = [r['mbh'] - r['mstar'] for r in JONES_ALL if r['z'] < 4.0 and r['lrd'] == 0 and not r['is_ul']]
    print(f"           Jones+25 med log(M_BH/M_*): 3<z<4 non-LRD={np.median(j3_nl):+.2f} (N={len(j3_nl)}), "
          f"4<z<7 non-LRD={np.median(j4_nl):+.2f} (N={len(j4_nl)}), 4<z<7 LRD={np.median(j4_lr):+.2f} (N={len(j4_lr)}).")

    # 1c. Ziparo+26 (2603.04358) Eq. (6) uncentered prior-contraction & low-z mixing audit on JADES
    s_kn = np.array([8.0, 8.5, 9.0, 9.5, 10.0, 10.5, 11.0, 11.4])
    y_1x = np.array([6.18, 6.20, 6.23, 6.29, 6.38, 6.56, 6.84, 7.12])
    y_4x = np.array([6.77, 6.79, 6.83, 6.89, 6.98, 7.11, 7.33, 7.55])

    def run_ziparo_grid(sub, use_prior=True):
        x = np.array([r['mstar'] for r in sub]); y = np.array([r['mbh'] for r in sub])
        yc1 = np.interp(x, s_kn, y_1x); yc4 = np.interp(x, s_kn, y_4x)
        below = y < yc4
        a10_g = np.linspace(5.5, 9.5, 65); b_g = np.linspace(0.0, 2.0, 65); sp_g = np.linspace(0.20, 1.50, 40)
        lp = np.full((len(a10_g), len(b_g), len(sp_g)), -np.inf)
        for ib, b in enumerate(b_g):
            th = math.atan(b); ct, st = math.cos(th), math.sin(th)
            for is_, sp in enumerate(sp_g):
                sig_p = math.sqrt(0.16 * st**2 + 0.16 * ct**2 + sp**2)
                for ia, a10 in enumerate(a10_g):
                    a0 = a10 - 10.0 * b
                    if a0 < -12.0 or a0 > 0.0: continue
                    pr = (-0.5*((a0+4.0)/2.0)**2 - 0.5*((b-1.1)/0.3)**2 - 0.5*((sp-0.5)/0.7)**2) if use_prior else 0.0
                    d_perp = (y - (a0 + b * x)) * ct
                    surv1 = np.maximum(0.5 * special.erfc(((yc1 - (a0 + b*x))*ct) / (math.sqrt(2.0)*(sig_p + 0.3))), 1e-300)
                    surv4 = np.maximum(0.5 * special.erfc(((yc4 - (a0 + b*x))*ct) / (math.sqrt(2.0)*(sig_p + 0.3))), 1e-300)
                    ls = np.where(below, np.log(surv1), 0.5*(np.log(surv1) + np.log(surv4)))
                    lp[ia, ib, is_] = pr + float(np.sum(-0.5*math.log(2*math.pi*sig_p**2) - 0.5*(d_perp/sig_p)**2 - ls))
        w = np.exp(lp - np.max(lp)); w /= w.sum()
        qa = np.interp([0.16, 0.50, 0.84], np.cumsum(w.sum(axis=(1, 2))), a10_g)
        qb = np.interp([0.16, 0.50, 0.84], np.cumsum(w.sum(axis=(0, 2))), b_g)
        qs = np.interp([0.16, 0.50, 0.84], np.cumsum(w.sum(axis=(0, 1))), sp_g)
        return qa, qb, qs

    j_all27 = [r for r in JADES_ALL if r['cat'] in ('robust', 'tent_ha')]
    z_all_p = run_ziparo_grid(j_all27, True)
    z_all_f = run_ziparo_grid(j_all27, False)
    z_z4_p  = run_ziparo_grid(JADES_Z4, True)
    assert z_all_f[1][1] - z_all_p[1][1] > 0.30, "Ziparo prior contraction check failed"
    assert z_z4_p[0][1] - z_all_p[0][1] > 0.30, "Ziparo low-z mixing shift check failed"
    print(f"[Audit 1c] Ziparo+26 Eq. (6) on JADES (N=27): WITH prior beta={z_all_p[1][1]:.2f}+/-{0.5*(z_all_p[1][2]-z_all_p[1][0]):.2f}, a10={z_all_p[0][1]:.2f} "
          f"| FLAT prior beta={z_all_f[1][1]:.2f}, a10={z_all_f[0][1]:.2f} "
          f"| JADES z>=4 (N=17) WITH prior a10={z_z4_p[0][1]:.2f} (+{z_z4_p[0][1]-z_all_p[0][1]:.2f} dex shift).")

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
        ("Pacucci+23",         8.17, 1.06, 0.69),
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

    # Assert key published-method conflict facts:
    assert audit_res["Pacucci+23"][1] < 0.002 and audit_res["Jones+25 (4<z<7)"][1] < 0.001
    assert audit_res["Ziparo+26"][0] / N_sh_obs > 10.0 and audit_res["Ziparo+26"][2] / N_sh_obs > 5.0
    assert audit_res["Silverman+25"][4] > 0.50 and audit_res["Silverman+25"][5] > 1.50
    assert audit_res["Local RV15 (0.55)"][1] > 0.50 and audit_res["Local RV15 (0.55)"][5] > 1.50
    return audit_res

# ==============================================================================
# 3. SUITE 2: VALIDATION AGAINST SILVERMAN+25 (2507.23066) ON 9 SHELLQS QUASARS
# ==============================================================================
def run_suite2_silverman_validation():
    print("\n" + "=" * 90)
    print("SUITE 2: FORWARD-MODEL VALIDATION AGAINST SILVERMAN+25 (arXiv:2507.23066)")
    print("=" * 90)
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
    assert abs(qa1[1] - 7.38) < 0.40 and abs(qs1[1] - 0.80) < 0.20 and qs2[1] < 0.40

# ==============================================================================
# 4. SUITE 3: MSA-INVARIANT CONDITIONAL MULTI-SURVEY JOINT INFERENCE (F1-F20)
# ==============================================================================
def run_joint(
    dataset_mode='all_z4',
    jwst_cond_m_given_s=True,
    use_shellqs=True,
    shellqs_mode='cond_plus_5bin',
    use_taylor_bhmf=True,
    smf_type='dpl',
    mu_lam=-1.0,
    sig_lam=0.4,
    include_host_disp=True,
    delta_se=0.0,
    f_bl_bounds=(0.01, 0.50),
    p_qso_bounds=(0.002, 0.05),
    scale_prior='log_uniform',
    ns_grid=81,
    nm_grid=96,
):
    S_GRID = np.linspace(6.5, 12.1, ns_grid)
    M_GRID = np.linspace(2.0, 11.5, nm_grid)
    DS, DM = S_GRID[1]-S_GRID[0], M_GRID[1]-M_GRID[0]
    Ns, Nm = len(S_GRID), len(M_GRID)

    phi_z5 = phi_smf_dpl(S_GRID, '4.5-5.5') if smf_type == 'dpl' else phi_smf_sch(S_GRID, '4.5-5.5')
    phi_z6 = phi_smf_dpl(S_GRID, '5.5-6.5') if smf_type == 'dpl' else phi_smf_sch(S_GRID, '5.5-6.5')
    phi_z45 = 0.5 * ((phi_smf_dpl(S_GRID, '3.5-4.5') + phi_smf_dpl(S_GRID, '4.5-5.5')) if smf_type == 'dpl'
                     else (phi_smf_sch(S_GRID, '3.5-4.5') + phi_smf_sch(S_GRID, '4.5-5.5')))
    phi_z35 = 0.5 * (phi_smf_z325(S_GRID) + phi_smf_sch(S_GRID, '3.5-4.5'))

    om_sh  = omega_shellqs(M_GRID, l_min=46.0, l_max=46.2, fwhm_min=2000.0, mu_lam=mu_lam, sig_lam=sig_lam, sig_w=0.14, delta_se=delta_se)
    om_jad = omega_jwst_ha(M_GRID, S_GRID, l_min=43.8, l_max=47.0, fwhm_min=1000.0, mu_lam=mu_lam, sig_lam=sig_lam, sig_w=0.14, include_host_disp=include_host_disp, z=5.2, delta_se=delta_se)
    om_cr  = omega_jwst_ha(M_GRID, S_GRID, l_min=44.0, l_max=47.0, fwhm_min=1000.0, mu_lam=mu_lam, sig_lam=sig_lam, sig_w=0.14, include_host_disp=include_host_disp, z=5.2, delta_se=delta_se)

    jwst_groups = []
    if dataset_mode == 'all_z4':
        jwst_groups = [(JADES_Z4, phi_z5, om_jad), (CR_Z4_ALL, phi_z5, om_cr)]
    elif dataset_mode == 'all_z4_noul':
        jwst_groups = [(JADES_Z4, phi_z5, om_jad), (CR_Z4_NOUL, phi_z5, om_cr)]
    elif dataset_mode == 'nonlrd_z4':
        j_nl = [r for r in JADES_Z4 if r['lrd'] == 0]
        jwst_groups = [(j_nl, phi_z5, om_jad), (CR_Z4_NONLRD, phi_z5, om_cr)]
    elif dataset_mode == 'strict_z5':
        jwst_groups = [(JADES_Z5, phi_z6, om_jad), ([r for r in CR_Z4_ALL if r['z'] >= 5.0], phi_z6, om_cr)]
    elif dataset_mode == 'strict_z5_nonlrd':
        j_nl5 = [r for r in JADES_Z5 if r['lrd'] == 0]
        jwst_groups = [(j_nl5, phi_z6, om_jad), ([r for r in CR_Z4_NONLRD if r['z'] >= 5.0], phi_z6, om_cr)]
    elif dataset_mode == 'jades_cigale':
        jc = [dict(r, mstar=r['m_cig']) for r in JADES_Z4 if r['m_cig'] is not None]
        jwst_groups = [(jc, phi_z5, om_jad), (CR_Z4_ALL, phi_z5, om_cr)]
    elif dataset_mode == 'z34_nonlrd':
        om_z34 = omega_jwst_ha(M_GRID, S_GRID, l_min=43.8, l_max=47.0, fwhm_min=1000.0, mu_lam=mu_lam, sig_lam=sig_lam, sig_w=0.14, include_host_disp=include_host_disp, z=3.5, delta_se=delta_se)
        jwst_groups = [(JADES_Z34, phi_z35, om_z34), (CR_Z34_NONLRD, phi_z35, om_z34), (LI25A_Z34, phi_z35, om_z34)]
        use_shellqs = False; use_taylor_bhmf = False
    elif dataset_mode == 'z34_all':
        om_z34 = omega_jwst_ha(M_GRID, S_GRID, l_min=43.8, l_max=47.0, fwhm_min=1000.0, mu_lam=mu_lam, sig_lam=sig_lam, sig_w=0.14, include_host_disp=include_host_disp, z=3.5, delta_se=delta_se)
        jwst_groups = [(JADES_Z34, phi_z35, om_z34), (CR_Z34_ALL, phi_z35, om_z34), (LI25A_Z34, phi_z35, om_z34)]
        use_shellqs = False; use_taylor_bhmf = False

    cols = []; jwst_slices = []; col_idx = 0
    for objs, phis, om_ms in jwst_groups:
        n = len(objs)
        K_s = np.zeros((n, Ns)); K_m = np.zeros((n, Nm))
        for i, r in enumerate(objs):
            so = r['mstar']; ss = max(r.get('mstar_err', 0.4), 0.35)
            mo = r['mbh'] + delta_se; sm = max(r.get('mbh_err', 0.4), 0.40)
            if r.get('is_ul', False):
                K_s[i] = 0.5 * special.erfc((S_GRID - so) / (math.sqrt(2.0) * ss)) * phis * DS
            else:
                K_s[i] = np.exp(-0.5 * ((so - S_GRID) / ss)**2) / (math.sqrt(2.0 * math.pi) * ss) * phis * DS
            K_m[i] = np.exp(-0.5 * ((mo - M_GRID) / sm)**2) / (math.sqrt(2.0 * math.pi) * sm) * DM
        W_num = (om_ms[:, :, None] * K_m.T[:, None, :] * K_s.T[None, :, :]).reshape(Nm * Ns, n)
        cols.append(W_num); num_sl = slice(col_idx, col_idx + n); col_idx += n
        if jwst_cond_m_given_s:
            W_den = (DM * om_ms[:, :, None] * K_s.T[None, :, :]).reshape(Nm * Ns, n)
            cols.append(W_den); den_sl = slice(col_idx, col_idx + n); col_idx += n
            jwst_slices.append(('cond', num_sl, den_sl, n))
        else:
            mask_s = (S_GRID >= 7.8).astype(float)
            w_z = (DM * DS * om_ms * (phis * mask_s)[None, :]).reshape(Nm * Ns, 1)
            cols.append(w_z); den_sl = col_idx; col_idx += 1
            jwst_slices.append(('biv', num_sl, den_sl, n))

    sh_slices = None
    if use_shellqs:
        so, ss, mo, sm = SHELLQS_9[:, 0], SHELLQS_9[:, 1], SHELLQS_9[:, 2] + delta_se, SHELLQS_9[:, 3]
        K_s = np.exp(-0.5 * ((so[:, None] - S_GRID[None, :]) / ss[:, None])**2) / (math.sqrt(2*math.pi) * ss[:, None]) * phi_z6[None, :] * DS
        K_m = np.exp(-0.5 * ((mo[:, None] - M_GRID[None, :]) / sm[:, None])**2) / (math.sqrt(2*math.pi) * sm[:, None]) * om_sh[None, :] * DM
        W_sh_num = (K_m.T[:, None, :] * K_s.T[None, :, :]).reshape(Nm * Ns, 9)
        W_sh_den = (DM * om_sh[:, None, None] * K_s.T[None, :, :]).reshape(Nm * Ns, 9)
        w_z_sh = (DM * DS * om_sh[:, None] * phi_z6[None, :]).reshape(Nm * Ns, 1)
        bin_W = np.array([0.5 * (special.erf((SHELLQS_BIN_EDGES[b+1] - S_GRID) / (math.sqrt(2)*0.35)) -
                                 special.erf((SHELLQS_BIN_EDGES[b] - S_GRID) / (math.sqrt(2)*0.35))) * phi_z6 * DS for b in range(5)])
        W_bins = (V_SHELLQS * DM * om_sh[:, None, None] * bin_W.T[None, :, :]).reshape(Nm * Ns, 5)
        cols.extend([W_sh_num, W_sh_den, w_z_sh, W_bins])
        sh_slices = (slice(col_idx, col_idx + 9), slice(col_idx + 9, col_idx + 18), col_idx + 18, slice(col_idx + 19, col_idx + 24))
        col_idx += 24

    t_slice = None
    if use_taylor_bhmf:
        t_logm_shifted = T_LOGM + delta_se
        t_idx = np.clip(np.searchsorted(M_GRID, t_logm_shifted) - 1, 0, Nm - 2)
        t_frac = (t_logm_shifted - M_GRID[t_idx]) / (M_GRID[t_idx + 1] - M_GRID[t_idx])
        W_t = np.zeros((Nm, Ns, len(T_LOGM)))
        for k in range(len(T_LOGM)):
            W_t[t_idx[k], :, k]     = (1.0 - t_frac[k]) * phi_z45 * DS
            W_t[t_idx[k] + 1, :, k] = t_frac[k] * phi_z45 * DS
        cols.append(W_t.reshape(Nm * Ns, len(T_LOGM)))
        t_slice = slice(col_idx, col_idx + len(T_LOGM))

    W_ALL = np.ascontiguousarray(np.hstack(cols))
    a10_g = np.linspace(4.6, 8.6, 41)
    b_g   = np.linspace(0.4, 2.0, 33)
    sy_g  = np.linspace(0.20, 1.50, 27)
    Na, Nb, Nsy = len(a10_g), len(b_g), len(sy_g)

    if scale_prior in ('log_uniform', 'clustering'):
        pq_g  = np.logspace(math.log10(p_qso_bounds[0]), math.log10(p_qso_bounds[1]), 45)
        fbl_g = np.logspace(math.log10(f_bl_bounds[0]),  math.log10(f_bl_bounds[1]),  50)
        log_prior_pq = -0.5 * ((np.log10(pq_g) - math.log10(0.019)) / 0.30)**2 if scale_prior == 'clustering' else np.zeros_like(pq_g)
    else:
        pq_g  = np.linspace(p_qso_bounds[0], p_qso_bounds[1], 45)
        fbl_g = np.linspace(f_bl_bounds[0],  f_bl_bounds[1],  50)
        log_prior_pq = np.zeros_like(pq_g)
    log_fbl_g = np.log10(fbl_g)

    s_rel = S_GRID - 10.0; inv_sqrt2pi = 1.0 / math.sqrt(2.0 * math.pi)
    logpost = np.full((Na, Nb, Nsy), -np.inf)
    pq_mean_grid = np.zeros((Na, Nb, Nsy))
    fbl_mean_grid = np.zeros((Na, Nb, Nsy))
    N_sh_tot = float(np.sum(SHELLQS_BIN_COUNTS))

    for ib, beta in enumerate(b_g):
        diff = M_GRID[None, :, None] - (a10_g[:, None] + (beta * s_rel)[None, :])[:, None, :]
        diff2 = (-0.5 * diff * diff).reshape(Na, Nm * Ns)
        for isy, sy in enumerate(sy_g):
            p_ms = np.exp(diff2 / (sy * sy)) * (inv_sqrt2pi / sy)
            R = p_ms @ W_ALL
            ll = np.zeros(Na)
            for kind, num_sl, den_sl, n in jwst_slices:
                p_obj = R[:, num_sl]
                if kind == 'cond':
                    p_so = R[:, den_sl]
                    valid = np.all(p_obj > 1e-300, axis=1) & np.all(p_so > 1e-300, axis=1)
                    ll = np.where(valid, ll + np.sum(np.log(np.maximum(p_obj, 1e-300) / np.maximum(p_so, 1e-300)), axis=1), -np.inf)
                else:
                    Z = R[:, den_sl]
                    valid = (Z > 1e-30) & np.all(p_obj > 1e-300, axis=1)
                    ll = np.where(valid, ll + np.sum(np.log(np.maximum(p_obj, 1e-300)), axis=1) - n * np.log(np.maximum(Z, 1e-300)), -np.inf)

            if use_shellqs:
                sl_num, sl_den, idx_z, sl_b = sh_slices
                p_sh = R[:, sl_num]; Z_sh = R[:, idx_z]; lam1_b = R[:, sl_b]
                if shellqs_mode == 'cond_plus_5bin':
                    p_so_sh = R[:, sl_den]
                    valid = np.all(p_sh > 1e-300, axis=1) & np.all(p_so_sh > 1e-300, axis=1)
                    ll_sh_shape = np.where(valid, np.sum(np.log(np.maximum(p_sh, 1e-300) / np.maximum(p_so_sh, 1e-300)), axis=1), -np.inf)
                    lam_b = pq_g[None, :, None] * lam1_b[:, None, :]
                    ll_pq = np.sum(SHELLQS_BIN_COUNTS[None, None, :] * np.log(np.maximum(lam_b, 1e-300)) - lam_b, axis=2) + log_prior_pq[None, :]
                else:
                    valid = (Z_sh > 1e-30) & np.all(p_sh > 1e-300, axis=1)
                    ll_sh_shape = np.where(valid, np.sum(np.log(np.maximum(p_sh, 1e-300)), axis=1) - 9.0 * np.log(np.maximum(Z_sh, 1e-300)), -np.inf)
                    lam_tot = pq_g[None, :] * (V_SHELLQS * Z_sh)[:, None]
                    ll_pq = N_sh_tot * np.log(np.maximum(lam_tot, 1e-300)) - lam_tot + log_prior_pq[None, :]
                lse_pq = special.logsumexp(ll_pq, axis=1)
                w_pq = np.exp(ll_pq - lse_pq[:, None]); w_pq /= np.maximum(w_pq.sum(axis=1, keepdims=True), 1e-300)
                pq_mean_grid[:, ib, isy] = w_pq @ pq_g
                ll = ll + ll_sh_shape + lse_pq - math.log(len(pq_g))

            if use_taylor_bhmf:
                b_bins = R[:, t_slice]
                valid_b = np.all(b_bins > 1e-30, axis=1)
                log_pred = log_fbl_g[None, :, None] + np.log10(np.maximum(b_bins, 1e-30))[:, None, :]
                chi2_fbl = np.sum(((np.log10(T_PHI)[None, None, :] - log_pred) / T_SIG_TOT[None, None, :])**2, axis=2)
                lse_fbl = special.logsumexp(-0.5 * chi2_fbl, axis=1)
                w_fbl = np.exp(-0.5 * chi2_fbl - lse_fbl[:, None]); w_fbl /= np.maximum(w_fbl.sum(axis=1, keepdims=True), 1e-300)
                fbl_mean_grid[:, ib, isy] = w_fbl @ fbl_g
                ll = np.where(valid_b, ll + lse_fbl - math.log(len(fbl_g)), -np.inf)

            logpost[:, ib, isy] = ll

    w = np.exp(logpost - np.max(logpost)); w /= w.sum()
    A10, B, SY = np.meshgrid(a10_g, b_g, sy_g, indexing='ij')
    A9 = A10 - B
    A30 = A10 + B * (math.log10(3e10) - 10.0)
    def arr_q(arr):
        f = arr.ravel(); wf = w.ravel()
        idx = np.argsort(f); f = f[idx]; wf = np.cumsum(wf[idx])
        return np.interp([0.05, 0.16, 0.50, 0.84, 0.95], wf, f)
    return dict(
        a10=arr_q(A10), a9=arr_q(A9), a30=arr_q(A30), beta=arr_q(B), sy=arr_q(SY),
        w_a10=w.sum(axis=(1, 2)), a10_g=a10_g,
        pq_mean=float(np.sum(w * pq_mean_grid)), fbl_mean=float(np.sum(w * fbl_mean_grid)),
        p_beta_lt_g20=float(np.sum(w[B < 1.61])),
        p_a9_gt_g20=float(np.sum(w[A9 > 5.05])),
        p_a10_gt_g20=float(np.sum(w[A10 > 6.66])),
        p_a10_gt_rv15=float(np.sum(w[A10 > 6.40])),
        p_a10_lt_p23=float(np.sum(w[A10 < 8.17])),
    )

def fmt_q(q):
    return f"{q[2]:4.2f}+{q[3]-q[2]:.2f}/-{q[2]-q[1]:.2f} [{q[0]:4.2f},{q[4]:4.2f}]"

def run_suite3_joint():
    print("\n" + "=" * 90)
    print("SUITE 3: MSA-INVARIANT CONDITIONAL MULTI-SURVEY JOINT INFERENCE (F1-F20)")
    print("=" * 90)
    print(f"Deduplicated samples: z>=4 -> {len(JADES_Z4)} JADES + {len(CR_Z4_ALL)} CR ({len(CR_Z4_NONLRD)} non-LRD) + 9 SHELLQs = {len(JADES_Z4)+len(CR_Z4_ALL)+9} AGN")
    print(f"                      3<=z<4 -> {len(JADES_Z34)} JADES + {len(CR_Z34_ALL)} CR ({len(CR_Z34_NONLRD)} non-LRD) + {len(LI25A_Z34)} Li25a = {len(JADES_Z34)+len(CR_Z34_ALL)+len(LI25A_Z34)} AGN")

    cfgs = [
        ("F1",  "Fiducial All z>=4 (DPL, Jeffreys, cond+5bin)",      dict(dataset_mode='all_z4', smf_type='dpl')),
        ("F2",  "Fiducial Non-LRD z>=4 (DPL, Jeffreys, cond+5bin)",  dict(dataset_mode='nonlrd_z4', smf_type='dpl')),
        ("F3",  "All z>=4 Schechter SMF",                            dict(dataset_mode='all_z4', smf_type='schechter')),
        ("F4",  "Non-LRD z>=4 Schechter SMF",                        dict(dataset_mode='nonlrd_z4', smf_type='schechter')),
        ("F5",  "All z>=4 Unbinned-PPP SHELLQs",                     dict(dataset_mode='all_z4', shellqs_mode='biv_plus_tot')),
        ("F6",  "All z>=4 Eilers+24 Clustering Prior (pQ~1.9%)",     dict(dataset_mode='all_z4', scale_prior='clustering')),
        ("F7",  "All z>=4 Linear Scale Prior (sensitivity)",         dict(dataset_mode='all_z4', scale_prior='linear_uniform')),
        ("F8",  "All z>=4 No BHMF (JWST+SHELLQs only)",              dict(dataset_mode='all_z4', use_taylor_bhmf=False)),
        ("F9",  "Strict 1-Gyr z>=5 All (DPL)",                       dict(dataset_mode='strict_z5', smf_type='dpl')),
        ("F10", "Strict 1-Gyr z>=5 Non-LRD (DPL)",                   dict(dataset_mode='strict_z5_nonlrd', smf_type='dpl')),
        ("F11", "ERDF Mid mu_lam=-0.7 All (DPL)",                    dict(dataset_mode='all_z4', mu_lam=-0.7)),
        ("F12", "ERDF High mu_lam=-0.5 All (DPL)",                   dict(dataset_mode='all_z4', mu_lam=-0.5)),
        ("F13", "ERDF Mid mu_lam=-0.7 Non-LRD (DPL)",                dict(dataset_mode='nonlrd_z4', mu_lam=-0.7)),
        ("F14", "JADES CIGALE M* All (DPL)",                         dict(dataset_mode='jades_cigale')),
        ("F15", "No-UL Check All (excl 3 ULs, DPL)",                 dict(dataset_mode='all_z4_noul')),
        ("F16", "Virial Shift delta_SE=-0.5 All (invariance)",       dict(dataset_mode='all_z4', delta_se=-0.5)),
        ("F17", "Virial Shift delta_SE=-0.8 All (invariance)",       dict(dataset_mode='all_z4', delta_se=-0.8)),
        ("F18", "3<=z<4 Benchmark Non-LRD (dedup JADES+CR+Li25a)",   dict(dataset_mode='z34_nonlrd')),
        ("F19", "3<=z<4 Benchmark All (dedup JADES+CR+Li25a)",       dict(dataset_mode='z34_all')),
        ("F20", "High-Res Quadrature Check on F1 (161x191)",         dict(dataset_mode='all_z4', ns_grid=161, nm_grid=191)),
    ]
    res = {}
    for key, title, kw in cfgs:
        r = run_joint(**kw)
        res[key] = r
        print(f"  {key:3s} {title:46s} | a10={fmt_q(r['a10'])} | a9={fmt_q(r['a9'])} | b={fmt_q(r['beta'])} | sy={fmt_q(r['sy'])} | <pQ>={r['pq_mean']:.4f} <fBL>={r['fbl_mean']:.3f} P(b<1.61)={r['p_beta_lt_g20']:.3f}")

    # Verify Quadrature Convergence (F1 vs F20)
    for k in ('a10', 'a9', 'a30', 'beta', 'sy'):
        assert np.max(np.abs(res['F1'][k] - res['F20'][k])) < 0.02, f"Quadrature convergence failed on {k}"
    # Verify Virial Shift-Invariance Theorem (F1 vs F16 & F17)
    for key, dse in [('F16', -0.5), ('F17', -0.8)]:
        assert abs((res[key]['a10'][2] - res['F1']['a10'][2]) - dse) < 1e-3
        assert abs(res[key]['beta'][2] - res['F1']['beta'][2]) < 1e-3
        assert abs(res[key]['sy'][2] - res['F1']['sy'][2]) < 1e-3
        assert abs(res[key]['pq_mean'] - res['F1']['pq_mean']) < 1e-4
        assert abs(res[key]['fbl_mean'] - res['F1']['fbl_mean']) < 1e-4
    print("  [PASS] High-resolution quadrature convergence (<0.02 dex) & Virial Shift-Invariance Theorem (<1e-3 dex) verified.")

    # Compute exact posterior probability P(a10(z>=4) > a10(3<=z<4)) via marginal convolution
    def p_gt(r_hi, r_lo):
        A_hi, A_lo = np.meshgrid(r_hi['a10_g'], r_lo['a10_g'], indexing='ij')
        W = r_hi['w_a10'][:, None] * r_lo['w_a10'][None, :]
        dA = A_hi - A_lo
        f = dA.ravel(); wf = W.ravel(); idx = np.argsort(f)
        q = np.interp([0.16, 0.50, 0.84], np.cumsum(wf[idx]), f[idx])
        return float(np.sum(W[dA > 0])), q

    p_ev_all, q_ev_all = p_gt(res['F1'], res['F19'])
    p_ev_nl,  q_ev_nl  = p_gt(res['F2'], res['F18'])
    print(f"  [z~4 Jump] All:     Delta_a10(z>=4 - 3<=z<4) = {q_ev_all[1]:+.2f}+{q_ev_all[2]-q_ev_all[1]:.2f}/-{q_ev_all[1]-q_ev_all[0]:.2f} dex, P(>0)={p_ev_all:.3f}")
    print(f"             Non-LRD: Delta_a10(z>=4 - 3<=z<4) = {q_ev_nl[1]:+.2f}+{q_ev_nl[2]-q_ev_nl[1]:.2f}/-{q_ev_nl[1]-q_ev_nl[0]:.2f} dex, P(>0)={p_ev_nl:.3f}")
    assert p_ev_all > 0.90 and p_ev_nl > 0.95
    return res

# ==============================================================================
# 5. SUITE 4: OUT-OF-SAMPLE SOLTAN (ROBERTS+26) & STACKING (GERIS+25) CHECKS
# ==============================================================================
def run_suite4_crosschecks(res):
    print("\n" + "=" * 90)
    print("SUITE 4: OUT-OF-SAMPLE CROSS-CHECKS (ROBERTS+26 SOLTAN & GERIS+25 STACKING)")
    print("=" * 90)
    S_g = np.linspace(6.5, 12.1, 113); M_g = np.linspace(2.0, 11.5, 141)
    ds, dm = S_g[1]-S_g[0], M_g[1]-M_g[0]
    phi55_dpl = 0.5*(phi_smf_dpl(S_g, '4.5-5.5') + phi_smf_dpl(S_g, '5.5-6.5'))
    phi55_sch = 0.5*(phi_smf_sch(S_g, '4.5-5.5') + phi_smf_sch(S_g, '5.5-6.5'))
    phi4_dpl  = phi_smf_dpl(S_g, '3.5-4.5')
    phi4_sch  = phi_smf_sch(S_g, '3.5-4.5')
    l_pts = np.linspace(38.0, 46.5, 171); dl = l_pts[1]-l_pts[0]
    M2, L2 = M_g[:, None], l_pts[None, :]; L_lin = 10.0**L2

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
        p_nd = 1.0 - 0.5*special.erfc((math.log10(1000.0) - w_bar)/(math.sqrt(2.0)*0.14)) * (L2 >= 43.8)
        fwhm_sq = 10.0**(2.0*w_bar + 0.5*(2.0*math.log(10.0)*0.14)**2)

        st = []
        for s0 in [8.90, 8.01]:
            ps = np.exp(-0.5*((S_g - s0)/0.55)**2); ps /= np.sum(ps)*ds
            pm = (p_ms @ ps) * ds
            W = pm[:,None] * p_lam * p_nd
            nnd = np.sum(W) * dm * dl
            mL = np.sum(W * L_lin) * dm * dl / max(nnd, 1e-300)
            fw = math.sqrt(np.sum(W * L_lin * fwhm_sq) * dm * dl / max(np.sum(W * L_lin) * dm * dl, 1e-300))
            logM_f = 6.60 + 0.47*(math.log10(max(f_act*mL, 1e-30)) - 44.1139) + 2.06*math.log10(max(fw, 10.0)/1000.0)
            logM_1 = 6.60 + 0.47*(math.log10(max(mL, 1e-30)) - 44.1139) + 2.06*math.log10(max(fw, 10.0)/1000.0)
            st.append((logM_f, logM_1, fw))
        print(f"  {name:26s} | log_rho55={log_rho55:4.2f} | log_Phi626={log_phi626:5.2f} | "
              f"Stack8.9: M={st[0][0]:4.2f}..{st[0][1]:4.2f} (W={st[0][2]:4.0f}) | Stack8.0: M={st[1][0]:4.2f}..{st[1][1]:4.2f}")
        return log_rho55, log_phi626, st

    print("  Observed benchmarks: Roberts+26 Mod-Shen log_rho55 = 4.4+/-0.3 | Geris+25 log_Phi626 = -2.24+/-0.40")
    print("                       Geris+25 5<z<7 stacks: s=8.90 -> M=6.35+/-0.37 (W~1480), s=8.01 -> M=6.30+/-0.37")
    o_f1  = eval_oos("F1: Fiducial All (DPL)",    res['F1']['a10'][2], res['F1']['beta'][2], res['F1']['sy'][2], 'dpl', res['F1']['fbl_mean'])
    o_f2  = eval_oos("F2: Non-LRD (DPL)",         res['F2']['a10'][2], res['F2']['beta'][2], res['F2']['sy'][2], 'dpl', res['F2']['fbl_mean'])
    o_f3  = eval_oos("F3: All (Schechter)",       res['F3']['a10'][2], res['F3']['beta'][2], res['F3']['sy'][2], 'sch', res['F3']['fbl_mean'])
    o_f4  = eval_oos("F4: Non-LRD (Schechter)",   res['F4']['a10'][2], res['F4']['beta'][2], res['F4']['sy'][2], 'sch', res['F4']['fbl_mean'])
    o_f16 = eval_oos("F16: All delta_SE=-0.5",    res['F16']['a10'][2], res['F16']['beta'][2], res['F16']['sy'][2], 'dpl', res['F16']['fbl_mean'], -0.5)
    o_g20 = eval_oos("Local G20 All (DPL)",       6.66, 1.61, 0.81, 'dpl', 0.25)
    o_rv  = eval_oos("Local RV15 sig=0.55 (DPL)", 6.40, 1.05, 0.55, 'dpl', 0.50)
    o_z26 = eval_oos("Ziparo+26 (DPL)",           7.64, 1.17, 0.97, 'dpl', 0.03)
    o_p23 = eval_oos("Pacucci+23 (DPL)",          8.17, 1.06, 0.69, 'dpl', 0.02)

    assert abs(o_f1[0] - 4.4) < 0.3 and abs(o_f1[1] - (-2.24)) < 0.40
    assert abs(o_f1[2][0][0] - 6.35) < 0.37 and abs(o_f1[2][1][1] - 6.30) < 0.37
    assert o_z26[0] > 5.0 and o_p23[0] > 5.2  # Ziparo+26 & Pacucci+23 exceed Soltan Mod-Shen by >0.8 dex
    assert o_g20[1] < -2.75                   # Local G20 starves Geris+25 log M_BH=6.26 BHMF

# ==============================================================================
# 6. SUITE 5: SYNTHETIC MOCK RECOVERY UNDER STRONG UNKNOWN MSA TARGETING T(s_o)
# ==============================================================================
def run_suite5_mock_recovery():
    print("\n" + "=" * 90)
    print("SUITE 5: SYNTHETIC MOCK RECOVERY UNDER STRONG UNKNOWN MSA HOST TARGETING T(s_o)")
    print("=" * 90)
    S_g = np.linspace(6.5, 12.1, 81); M_g = np.linspace(2.0, 11.5, 96)
    ds, dm = S_g[1]-S_g[0], M_g[1]-M_g[0]
    Ns, Nm = len(S_g), len(M_g)
    phi5 = phi_smf_dpl(S_g, '4.5-5.5'); phi6 = phi_smf_dpl(S_g, '5.5-6.5')
    phi45 = 0.5*(phi_smf_dpl(S_g, '3.5-4.5') + phi_smf_dpl(S_g, '4.5-5.5'))
    om_sh  = omega_shellqs(M_g)
    om_jad = omega_jwst_ha(M_g, S_g, l_min=43.8, l_max=47.0, fwhm_min=1000.0, mu_lam=-1.0, sig_lam=0.4, sig_w=0.14, include_host_disp=True, z=5.2)
    om_cr  = omega_jwst_ha(M_g, S_g, l_min=44.0, l_max=47.0, fwhm_min=1000.0, mu_lam=-1.0, sig_lam=0.4, sig_w=0.14, include_host_disp=True, z=5.2)
    s_pdf = phi5 / np.sum(phi5)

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

    def fit_mock(jad, cr, sh_arr, sh_cnt, t_phi, cond=True):
        cols = []; js = []; ci = 0
        for objs, om in [(jad, om_jad), (cr, om_cr)]:
            n = len(objs); so = np.array([o[0] for o in objs]); mo = np.array([o[1] for o in objs])
            Ks = np.exp(-0.5*((so[:,None]-S_g[None,:])/0.35)**2)/(math.sqrt(2*math.pi)*0.35) * phi5[None,:] * ds
            Km = np.exp(-0.5*((mo[:,None]-M_g[None,:])/0.40)**2)/(math.sqrt(2*math.pi)*0.40) * dm
            cols.append((om[:,:,None]*Km.T[:,None,:]*Ks.T[None,:,:]).reshape(Nm*Ns, n))
            nsl = slice(ci, ci+n); ci += n
            if cond:
                cols.append((dm*om[:,:,None]*Ks.T[None,:,:]).reshape(Nm*Ns, n))
                js.append(('cond', nsl, slice(ci, ci+n), n)); ci += n
            else:
                cols.append((dm*ds*om*(phi5*(S_g>=7.8))[None,:]).reshape(Nm*Ns, 1))
                js.append(('biv', nsl, ci, n)); ci += 1
        so, mo = sh_arr[:,0], sh_arr[:,1]
        Ks = np.exp(-0.5*((so[:,None]-S_g[None,:])/0.35)**2)/(math.sqrt(2*math.pi)*0.35) * phi6[None,:] * ds
        Km = np.exp(-0.5*((mo[:,None]-M_g[None,:])/0.40)**2)/(math.sqrt(2*math.pi)*0.40) * om_sh[None,:] * dm
        cols.append((Km.T[:,None,:]*Ks.T[None,:,:]).reshape(Nm*Ns, 9))
        cols.append((dm*om_sh[:,None,None]*Ks.T[None,:,:]).reshape(Nm*Ns, 9))
        bW = np.array([0.5*(special.erf((SHELLQS_BIN_EDGES[b+1]-S_g)/(math.sqrt(2)*0.35)) -
                            special.erf((SHELLQS_BIN_EDGES[b]-S_g)/(math.sqrt(2)*0.35))) * phi6 * ds for b in range(5)])
        cols.append((V_SHELLQS*dm*om_sh[:,None,None]*bW.T[None,:,:]).reshape(Nm*Ns, 5))
        sh_sl = (slice(ci, ci+9), slice(ci+9, ci+18), slice(ci+18, ci+23)); ci += 23
        t_idx = np.clip(np.searchsorted(M_g, T_LOGM)-1, 0, Nm-2)
        t_fr = (T_LOGM - M_g[t_idx])/(M_g[t_idx+1]-M_g[t_idx])
        Wt = np.zeros((Nm, Ns, len(T_LOGM)))
        for k in range(len(T_LOGM)):
            Wt[t_idx[k], :, k] = (1.0-t_fr[k])*phi45*ds; Wt[t_idx[k]+1, :, k] = t_fr[k]*phi45*ds
        cols.append(Wt.reshape(Nm*Ns, len(T_LOGM))); t_sl = slice(ci, ci+len(T_LOGM))
        W_ALL = np.ascontiguousarray(np.hstack(cols))

        a10_g = np.linspace(5.2, 8.4, 33); b_g = np.linspace(0.4, 2.0, 33); sy_g = np.linspace(0.20, 1.30, 23)
        pq_g = np.logspace(math.log10(0.002), math.log10(0.05), 40)
        fbl_g = np.logspace(math.log10(0.01), math.log10(0.50), 50); lfbl = np.log10(fbl_g)
        lp = np.full((len(a10_g), len(b_g), len(sy_g)), -np.inf)
        s_rel = S_g - 10.0; inv2p = 1.0/math.sqrt(2*math.pi)
        for ib, beta in enumerate(b_g):
            d2 = (-0.5*(M_g[None,:,None] - (a10_g[:,None]+(beta*s_rel)[None,:])[:,None,:])**2).reshape(len(a10_g), Nm*Ns)
            for isy, sy in enumerate(sy_g):
                R = (np.exp(d2/(sy*sy))*(inv2p/sy)) @ W_ALL
                ll = np.zeros(len(a10_g))
                for kind, nsl, dsl, n in js:
                    if kind == 'cond':
                        ll += np.sum(np.log(np.maximum(R[:,nsl],1e-300)/np.maximum(R[:,dsl],1e-300)), axis=1)
                    else:
                        ll += np.sum(np.log(np.maximum(R[:,nsl],1e-300)), axis=1) - n*np.log(np.maximum(R[:,dsl],1e-300))
                s1, s2, sb = sh_sl
                ll += np.sum(np.log(np.maximum(R[:,s1],1e-300)/np.maximum(R[:,s2],1e-300)), axis=1)
                lb = pq_g[None,:,None] * R[:,sb][:,None,:]
                ll += special.logsumexp(np.sum(sh_cnt[None,None,:]*np.log(np.maximum(lb,1e-300))-lb, axis=2), axis=1) - math.log(len(pq_g))
                c2 = np.sum(((np.log10(t_phi)[None,None,:]-lfbl[None,:,None]-np.log10(np.maximum(R[:,t_sl],1e-30))[:,None,:])/T_SIG_TOT[None,None,:])**2, axis=2)
                ll += special.logsumexp(-0.5*c2, axis=1) - math.log(len(fbl_g))
                lp[:, ib, isy] = ll
        w = np.exp(lp - np.max(lp)); w /= w.sum()
        A10, B, SY = np.meshgrid(a10_g, b_g, sy_g, indexing='ij')
        def q3(arr):
            f = arr.ravel(); wf = w.ravel(); idx = np.argsort(f)
            return np.interp([0.16, 0.50, 0.84], np.cumsum(wf[idx]), f[idx])
        return q3(A10), q3(B), q3(SY)

    for label, a_t, b_t, sy_t, pq_t, fbl_t, n_j, n_c, n_sh, n_rep in [
        ("Truth 1 (G20-like, real-N)",     6.66, 1.61, 0.81, 0.030, 0.25,  17,  38,  9, 8),
        ("Truth 2 (Flatter/Mid, real-N)",  7.20, 1.05, 0.55, 0.030, 0.15,  17,  38,  9, 8),
        ("Truth 1 (G20-like, large-N)",    6.66, 1.61, 0.81, 0.030, 0.25, 100, 200, 45, 2),
    ]:
        rc, rb = [], []; cov = [0, 0, 0]
        p_ms_t = np.exp(-0.5*((M_g[:,None]-(a_t+b_t*(S_g-10.0))[None,:])/sy_t)**2)/(math.sqrt(2*math.pi)*sy_t)
        O_s_t = (p_ms_t * om_sh[:,None]).sum(axis=0)*dm
        scale_v = n_sh / 9.0
        lam_b_t = np.array([scale_v*pq_t*V_SHELLQS*np.sum(O_s_t*0.5*(special.erf((SHELLQS_BIN_EDGES[b+1]-S_g)/(math.sqrt(2)*0.35))-special.erf((SHELLQS_BIN_EDGES[b]-S_g)/(math.sqrt(2)*0.35)))*phi6)*ds for b in range(5)])
        P_sh = p_ms_t * om_sh[:,None] * phi6[None,:]; P_sh_f = P_sh.ravel()/P_sh.sum()
        bhmf_t = (p_ms_t @ phi45)*ds; lphi_t = np.log10(fbl_t*np.interp(T_LOGM, M_g, bhmf_t))
        for seed in range(n_rep):
            rng = np.random.default_rng(2000 + seed + int(100*a_t) + n_j)
            jad = sample_jwst(rng, n_j, a_t, b_t, sy_t, 43.8, 8.9, 0.65)
            cr  = sample_jwst(rng, n_c, a_t, b_t, sy_t, 44.0, 9.1, 0.70)
            sh_cnt = rng.poisson(lam_b_t).astype(float) / scale_v
            im, is_ = np.unravel_index(rng.choice(len(P_sh_f), size=9, p=P_sh_f), P_sh.shape)
            sh_arr = np.column_stack([S_g[is_]+rng.normal(0.0, 0.35, 9), M_g[im]+rng.normal(0.0, 0.40, 9)])
            t_phi = 10.0**(lphi_t + rng.normal(0.0, T_SIG_TOT / math.sqrt(scale_v)))
            ca, cb, cs = fit_mock(jad, cr, sh_arr, sh_cnt, t_phi, cond=True)
            ba, bb, bs = fit_mock(jad, cr, sh_arr, sh_cnt, t_phi, cond=False)
            rc.append([ca[1], cb[1], cs[1]]); rb.append([ba[1], bb[1], bs[1]])
            if ca[0] <= a_t <= ca[2]: cov[0] += 1
            if cb[0] <= b_t <= cb[2]: cov[1] += 1
            if cs[0] <= sy_t <= cs[2]: cov[2] += 1
        mc = np.mean(rc, axis=0); mb = np.mean(rb, axis=0)
        tot_cov = sum(cov) / (3.0 * n_rep)
        print(f"  {label:30s}: Cond-MSA bias=({mc[0]-a_t:+.2f}, {mc[1]-b_t:+.2f}, {mc[2]-sy_t:+.2f}) "
              f"68%cov=({cov[0]}/{n_rep},{cov[1]}/{n_rep},{cov[2]}/{n_rep}={100*tot_cov:.0f}%) | "
              f"Naive Biv bias=({mb[0]-a_t:+.2f}, {mb[1]-b_t:+.2f}, {mb[2]-sy_t:+.2f})")
        if n_j == 17:
            assert abs(mc[0] - a_t) < 0.40 and abs(mc[2] - sy_t) < 0.20 and tot_cov >= 0.55
            if a_t < 7.0:
                assert (mb[0] - a_t) > 0.60 and abs(mc[0] - a_t) < 0.5 * abs(mb[0] - a_t)
        else:
            # Asymptotic consistency: Cond-MSA bias < 0.15 dex while Naive Biv remains catastrophically biased > +0.8 dex!
            assert abs(mc[0] - a_t) < 0.25 and abs(mc[1] - b_t) < 0.15 and abs(mc[2] - sy_t) < 0.12
            assert (mb[0] - a_t) > 0.80 and abs(mb[2] - sy_t) > 0.30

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

    # Final systematic envelope summary across all delta_SE = 0 astrophysical variants (F1-F6, F8-F15)
    std_keys = ['F1', 'F2', 'F3', 'F4', 'F5', 'F6', 'F8', 'F9', 'F10', 'F11', 'F12', 'F13', 'F14', 'F15']
    med_a10 = [res[k]['a10'][2] for k in std_keys]
    med_a9  = [res[k]['a9'][2]  for k in std_keys]
    med_a30 = [res[k]['a30'][2] for k in std_keys]
    med_b   = [res[k]['beta'][2] for k in std_keys]
    med_sy  = [res[k]['sy'][2]  for k in std_keys]
    u90_a10 = (min(res[k]['a10'][0] for k in std_keys), max(res[k]['a10'][4] for k in std_keys))
    u90_b   = (min(res[k]['beta'][0] for k in std_keys), max(res[k]['beta'][4] for k in std_keys))
    u90_sy  = (min(res[k]['sy'][0] for k in std_keys), max(res[k]['sy'][4] for k in std_keys))

    print("\n" + "=" * 90)
    print("FINAL SUMMARY BOUNDS (PC-008584, STANDARD SE CALIBRATION delta_SE = 0)")
    print("=" * 90)
    f1, f2 = res['F1'], res['F2']
    print(f"  Fiducial All (F1):     a10={fmt_q(f1['a10'])} | a9={fmt_q(f1['a9'])} | a30={fmt_q(f1['a30'])}")
    print(f"                         beta={fmt_q(f1['beta'])} | sig_y={fmt_q(f1['sy'])} | P(beta<1.61)={f1['p_beta_lt_g20']:.3f} P(a10<P23)={f1['p_a10_lt_p23']:.3f}")
    print(f"  Fiducial Non-LRD (F2): a10={fmt_q(f2['a10'])} | a9={fmt_q(f2['a9'])} | a30={fmt_q(f2['a30'])}")
    print(f"                         beta={fmt_q(f2['beta'])} | sig_y={fmt_q(f2['sy'])} | P(beta<1.61)={f2['p_beta_lt_g20']:.3f} P(a10<P23)={f2['p_a10_lt_p23']:.3f}")
    print(f"  Systematic Envelope (14 delta_SE=0 variants):")
    print(f"    Medians: a10 in [{min(med_a10):.2f}, {max(med_a10):.2f}], a9 in [{min(med_a9):.2f}, {max(med_a9):.2f}], a30 in [{min(med_a30):.2f}, {max(med_a30):.2f}]")
    print(f"             beta in [{min(med_b):.2f}, {max(med_b):.2f}], sig_y in [{min(med_sy):.2f}, {max(med_sy):.2f}]")
    print(f"    Union of 90% CIs: a10 in [{u90_a10[0]:.2f}, {u90_a10[1]:.2f}], beta in [{u90_b[0]:.2f}, {u90_b[1]:.2f}], sig_y in [{u90_sy[0]:.2f}, {u90_sy[1]:.2f}]")
    print(f"  Virial-Systematic Scaling (Theorem): a(M_*; delta_SE) = a(M_*; 0) + delta_SE, with beta & sig_y invariant.")

    # Key assertions on final bounds
    assert 7.0 <= f1['a10'][2] <= 7.4 and 0.85 <= f1['beta'][2] <= 1.20 and 0.50 <= f1['sy'][2] <= 0.80
    assert 7.3 <= f2['a10'][2] <= 7.7 and 0.75 <= f2['beta'][2] <= 1.10 and 0.35 <= f2['sy'][2] <= 0.60
    assert f1['p_beta_lt_g20'] >= 0.94 and f2['p_beta_lt_g20'] >= 0.98
    assert f1['p_a10_lt_p23'] >= 0.98 and f2['p_a10_lt_p23'] >= 0.99
    assert max(res[k]['a10'][4] for k in ['F1', 'F2', 'F3', 'F4', 'F5', 'F6']) <= 8.05  # Rules out Jones+25 (8.50) & Pacucci+23 (8.17)
    print(f"\nALL VERIFICATION SUITES & ASSERTIONS PASSED in {time.time()-t0:.2f}s.")

if __name__ == '__main__':
    main()
