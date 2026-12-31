#!/usr/bin/env python3
"""Self-contained offline verification script for Physics Commons PC-000501 (PC-501):
Mechanisms and Regime Dependence of Low Sliding Friction on Ice.

Dependencies: Python 3 standard library, numpy, scipy only. No network or external files.
Reproduces every quantitative result, all-speed MLIP/ClayFF stress comparison and plateau
audit, pure-Theorem-1 (phi_0=1) ablation, side-by-side comparison against Bore et al.
(PRL 2026) on both all-88 and held-out-55 experimental splits, First-Law conservation
audit, mesh-convergence test, and analytical identity in SOLUTION.md.
"""
import math
import time
import numpy as np
from scipy.integrate import quad
from scipy.optimize import brentq, curve_fit, minimize
from scipy.stats import spearmanr

# ============================================================================
# SECTION 0: EMBEDDED PUBLISHED DATASETS & PHYSICAL CONSTANTS
# ============================================================================
# Source 1: Bore, Persson, Sveinsson, Phys. Rev. Lett. 137, 216201 (2026), arXiv:2603.11539,
#           Zenodo bundle doi:10.5281/zenodo.23205825 (CC-BY-4.0).
# MLIP_MD: (orientation, T_K, v_m_s, P_MPa, h_A, sigma_MPa) from friction_thickness_summary.csv (n=95)
MLIP_MD = [
    ('bp', 270.0, 10.0, 0.1, 10.3895, 86.3239), ('bp', 286.0, 10.0, 10.0, 18.1945, 18.3675),
    ('sp', 287.0, 10.0, 10.0, 26.2621, 11.8954), ('fp', 220.0, 10.0, 10.0, 11.8269, 160.8623),
    ('sp', 286.0, 10.0, 10.0, 23.3239, 15.0613), ('fp', 285.0, 10.0, 10.0, 19.2286, 23.4123),
    ('bp', 285.0, 10.0, 1.0, 16.3122, 34.2547), ('fp', 260.0, 10.0, 10.0, 12.2329, 94.2692),
    ('sp', 240.0, 10.0, 10.0, 11.5442, 135.2802), ('bp', 280.0, 10.0, 10.0, 13.4394, 50.6851),
    ('bp', 275.0, 10.0, 0.3, 10.5947, 70.7645), ('bp', 270.0, 1.8, 10.0, 8.0232, 74.203),
    ('bp', 275.0, 0.3, 10.0, 7.4247, 34.6477), ('bp', 270.0, 31.6, 10.0, 17.7603, 75.736),
    ('bp', 280.0, 5.6, 10.0, 10.6755, 50.3299), ('bp', 250.0, 10.0, 1.0, 11.0575, 118.3991),
    ('bp', 275.0, 31.6, 10.0, 18.0364, 67.7295), ('fp', 282.5, 10.0, 10.0, 15.833, 44.239),
    ('bp', 275.0, 10.0, 3.1, 10.459, 76.6029), ('bp', 280.0, 1.0, 10.0, 8.3925, 37.5343),
    ('fp', 287.0, 10.0, 10.0, 22.989, 17.5119), ('bp', 285.0, 1.8, 10.0, 10.2116, 16.7209),
    ('bp', 285.0, 10.0, 100.0, 39.8039, -0.5282), ('bp', 275.0, 5.6, 10.0, 10.1362, 62.7852),
    ('bp', 260.0, 10.0, 1.0, 10.4566, 110.7861), ('fp', 250.0, 10.0, 10.0, 11.5456, 124.173),
    ('bp', 280.0, 17.8, 10.0, 16.9537, 47.2276), ('fp', 286.0, 10.0, 10.0, 18.5861, 22.7407),
    ('bp', 275.0, 10.0, 0.1, 10.719, 69.3584), ('bp', 289.0, 10.0, 10.0, 35.2888, 7.1642),
    ('sp', 280.0, 10.0, 10.0, 15.0616, 41.417), ('bp', 270.0, 10.0, 1.0, 10.3238, 83.8501),
    ('bp', 280.0, 10.0, 0.1, 12.159, 56.5515), ('bp', 260.0, 10.0, 10.0, 10.6434, 103.9693),
    ('bp', 280.0, 10.0, 100.0, 14.4733, 37.6821), ('bp', 250.0, 10.0, 10.0, 10.8015, 116.1193),
    ('sp', 289.0, 10.0, 10.0, 102.2637, 1.0734), ('bp', 285.0, 1.0, 10.0, 10.6723, 9.5142),
    ('bp', 275.0, 10.0, 31.6, 10.3997, 76.2871), ('bp', 285.0, 17.8, 10.0, 23.4376, 22.647),
    ('sp', 282.5, 10.0, 10.0, 14.9932, 40.8827), ('bp', 275.0, 10.0, 10.0, 10.3438, 76.165),
    ('sp', 285.0, 10.0, 10.0, 18.3669, 21.3907), ('bp', 280.0, 10.0, 1.0, 11.1202, 59.4652),
    ('bp', 240.0, 10.0, 10.0, 11.3475, 135.904), ('bp', 280.0, 31.6, 10.0, 21.4647, 48.1279),
    ('bp', 270.0, 5.6, 10.0, 9.9984, 72.6746), ('sp', 220.0, 10.0, 10.0, 12.558, 157.6969),
    ('bp', 285.0, 31.6, 10.0, 38.4429, 18.6818), ('fp', 200.0, 10.0, 10.0, 15.5637, 185.383),
    ('fp', 275.0, 10.0, 10.0, 13.3863, 54.594), ('bp', 280.0, 1.8, 10.0, 8.9039, 43.2458),
    ('fp', 280.0, 10.0, 10.0, 13.9292, 53.9062), ('fp', 240.0, 10.0, 10.0, 11.9222, 138.4951),
    ('bp', 270.0, 10.0, 10.0, 10.2727, 83.0818), ('bp', 260.0, 10.0, 0.1, 10.518, 98.907),
    ('bp', 275.0, 3.2, 10.0, 7.9613, 73.4767), ('bp', 270.0, 17.8, 10.0, 14.3705, 76.7837),
    ('bp', 270.0, 1.0, 10.0, 7.8127, 61.2781), ('bp', 270.0, 3.2, 10.0, 9.41, 68.5849),
    ('bp', 275.0, 0.1, 10.0, 7.2677, 20.7013), ('bp', 280.0, 0.3, 10.0, 7.7802, 25.4348),
    ('fp', 288.0, 10.0, 10.0, 63.8126, 4.2455), ('bp', 288.0, 10.0, 10.0, 30.3264, 4.6516),
    ('bp', 280.0, 3.2, 10.0, 10.1185, 39.8622), ('bp', 287.0, 10.0, 10.0, 25.4103, 14.1649),
    ('bp', 220.0, 10.0, 10.0, 13.6901, 159.6259), ('fp', 289.0, 10.0, 10.0, 113.1595, 4.5741),
    ('bp', 270.0, 0.1, 10.0, 7.3597, 31.9777), ('sp', 270.0, 10.0, 10.0, 12.346, 76.8654),
    ('sp', 250.0, 10.0, 10.0, 11.6063, 122.3529), ('bp', 250.0, 10.0, 0.1, 11.0844, 119.3323),
    ('bp', 260.0, 10.0, 100.0, 10.1313, 90.9255), ('fp', 270.0, 10.0, 10.0, 12.0566, 75.184),
    ('bp', 285.0, 0.3, 10.0, 8.78, 8.4957), ('bp', 285.0, 3.2, 10.0, 10.5175, 24.6375),
    ('bp', 285.0, 10.0, 0.1, 15.924, 26.7298), ('sp', 260.0, 10.0, 10.0, 11.9442, 102.8551),
    ('bp', 285.0, 0.1, 10.0, 10.2297, -0.4603), ('bp', 275.0, 1.0, 10.0, 7.5508, 54.1419),
    ('bp', 282.5, 10.0, 10.0, 14.0584, 37.3727), ('sp', 200.0, 10.0, 10.0, 17.4179, 186.6899),
    ('bp', 275.0, 10.0, 100.0, 10.4919, 59.9426), ('sp', 275.0, 10.0, 10.0, 13.4283, 63.587),
    ('bp', 200.0, 10.0, 10.0, 14.0178, 181.9221), ('bp', 270.0, 0.3, 10.0, 7.647, 44.317),
    ('sp', 288.0, 10.0, 10.0, 69.1522, 3.9201), ('bp', 275.0, 17.8, 10.0, 14.3287, 69.5708),
    ('bp', 250.0, 10.0, 100.0, 10.5027, 108.9471), ('bp', 280.0, 0.1, 10.0, 7.7106, 12.2977),
    ('bp', 285.0, 5.6, 10.0, 14.475, 21.0442), ('bp', 275.0, 10.0, 1.0, 10.6319, 75.2265),
    ('bp', 285.0, 10.0, 10.0, 17.2057, 22.2774), ('bp', 275.0, 1.8, 10.0, 7.983, 64.3591),
    ('bp', 270.0, 10.0, 100.0, 10.3854, 80.9398),
]

# CLAYFF_MD: (orientation, T_K, v_m_s, P_MPa, h_A, sigma_MPa) from clayff_md_friction_data.csv (n=45)
CLAYFF_MD = [
    ('bp', 181.0, 10.0, 10.0, 31.156, 177.0071), ('bp', 201.0, 10.0, 10.0, 23.008, 152.7288),
    ('bp', 221.0, 10.0, 10.0, 22.274, 125.4039), ('bp', 231.0, 10.0, 10.0, 20.294, 111.5717),
    ('bp', 241.0, 10.0, 10.0, 20.109, 93.816), ('bp', 251.0, 0.1, 10.0, 6.068, 36.2551),
    ('bp', 251.0, 0.3, 10.0, 6.532, 53.1951), ('bp', 251.0, 1.0, 10.0, 9.438, 58.0077),
    ('bp', 251.0, 1.8, 10.0, 9.904, 68.2479), ('bp', 251.0, 3.2, 10.0, 11.688, 75.7563),
    ('bp', 251.0, 5.6, 10.0, 13.004, 77.0686), ('bp', 251.0, 10.0, 10.0, 16.256, 78.223),
    ('bp', 251.0, 17.8, 10.0, 29.312, 68.3048), ('bp', 251.0, 31.6, 10.0, 36.521, 70.137),
    ('bp', 256.0, 0.1, 10.0, 6.294, 23.9474), ('bp', 256.0, 0.3, 10.0, 6.975, 46.1965),
    ('bp', 256.0, 1.0, 10.0, 9.361, 47.5757), ('bp', 256.0, 1.8, 10.0, 10.401, 55.9808),
    ('bp', 256.0, 3.2, 10.0, 12.969, 52.6458), ('bp', 256.0, 5.6, 10.0, 15.783, 54.0902),
    ('bp', 256.0, 10.0, 10.0, 20.427, 59.4329), ('bp', 256.0, 17.8, 10.0, 28.47, 60.5748),
    ('bp', 256.0, 31.6, 10.0, 43.106, 55.1841), ('bp', 261.0, 0.1, 10.0, 7.416, 15.8868),
    ('bp', 261.0, 0.3, 10.0, 9.127, 16.678), ('bp', 261.0, 1.0, 10.0, 10.441, 34.2739),
    ('bp', 261.0, 1.8, 10.0, 11.3, 43.7318), ('bp', 261.0, 3.2, 10.0, 13.025, 41.56),
    ('bp', 261.0, 5.6, 10.0, 16.153, 41.5869), ('bp', 261.0, 10.0, 10.0, 22.964, 42.777),
    ('bp', 261.0, 17.8, 10.0, 30.803, 43.7114), ('bp', 261.0, 31.6, 10.0, 51.357, 43.2376),
    ('bp', 263.0, 10.0, 10.0, 28.679, 34.8258), ('bp', 266.0, 0.1, 10.0, 10.099, 4.4693),
    ('bp', 266.0, 0.3, 10.0, 11.301, 6.8455), ('bp', 266.0, 1.0, 10.0, 13.106, 13.5924),
    ('bp', 266.0, 1.8, 10.0, 15.206, 15.8509), ('bp', 266.0, 3.2, 10.0, 16.405, 24.9146),
    ('bp', 266.0, 5.6, 10.0, 21.39, 25.7146), ('bp', 266.0, 10.0, 10.0, 27.003, 28.1003),
    ('bp', 266.0, 17.8, 10.0, 44.986, 27.629), ('bp', 266.0, 31.6, 10.0, 76.673, 27.2093),
    ('bp', 267.0, 10.0, 10.0, 39.682, 19.0066), ('bp', 268.0, 10.0, 10.0, 46.124, 16.5167),
    ('bp', 269.0, 10.0, 10.0, 48.593, 15.2883),
]

# Zero-sliding equilibrium premelting thicknesses (T_K, h_A) from zero_sliding_summary.csv
ZS_MLIP = [
    (200.0, 5.774), (220.0, 5.379), (240.0, 5.53), (250.0, 5.386), (260.0, 6.244),
    (270.0, 7.3586), (275.0, 7.1192), (280.0, 7.7724), (285.0, 8.5884), (286.0, 8.006),
    (287.0, 10.587), (288.0, 10.347), (289.0, 9.765), (290.0, 8.077),
]

ZS_CLAYFF = [
    (181.0, 5.6576), (201.0, 5.4645), (221.0, 5.4959), (231.0, 5.7084), (241.0, 5.5821),
    (251.0, 5.9973), (256.0, 6.2902), (261.0, 6.9462), (263.0, 6.904), (266.0, 10.0642),
    (267.0, 10.6158), (268.0, 11.1419), (269.0, 11.0906),
]

# DC-R2SCAN bulk diffusion (T_K, D_A2_per_ps) from validation/diffusion.csv
MLIP_BULK_DIFF = [
    (260.0, 0.009867461625608413), (270.0, 0.03183637630244704), (280.0, 0.07209198091762269), (290.0, 0.1287443437919887),
    (300.0, 0.1848003880707137), (310.0, 0.25791812507979767), (320.0, 0.3271703137396002), (330.0, 0.4196818611346566),
    (340.0, 0.49485160765441527), (350.0, 0.5907310267352656), (360.0, 0.6935993579991183), (370.0, 0.7936622809969717),
    (380.0, 0.8862137168458798), (390.0, 0.9678982963686684), (400.0, 1.1207858497498173),
]

# DC-R2SCAN bulk ice & liquid densities (T_K, rho_g_cm3) from validation/ice_density.csv & liquid_density.csv
MLIP_ICE_DENS = [
    (50.0, 0.955241), (100.0, 0.947538), (150.0, 0.939553), (180.0, 0.934352),
    (200.0, 0.930687), (220.0, 0.926757), (240.0, 0.92294), (250.0, 0.920876),
    (260.0, 0.918843), (270.0, 0.916698), (280.0, 0.914362), (290.0, 0.911891),
    (300.0, 0.909644), (310.0, 0.907143), (320.0, 0.904564),
]

MLIP_LIQ_DENS = [
    (250.0, 0.906626), (260.0, 0.914382), (270.0, 0.926844), (280.0, 0.937764),
    (290.0, 0.944729), (300.0, 0.947954), (310.0, 0.948835), (320.0, 0.948208),
    (330.0, 0.945659), (340.0, 0.941545), (350.0, 0.936881), (360.0, 0.931),
    (370.0, 0.924536), (380.0, 0.917502), (390.0, 0.909888), (400.0, 0.902264),
]

# Macroscale experimental friction (dataset, T_C, v_m_s, mu) from experimental_friction.csv (n=88)
EXP_FRICTION = [
    ('Penner', -5.0, 0.14481707317073167, 0.025915884434869578), ('Penner', -5.0, 0.18292682926829262, 0.020898668923597746),
    ('Penner', -5.0, 0.25914634146341453, 0.017867392475186573), ('Penner', -5.0, 0.2515243902439024, 0.016921308763560815),
    ('Penner', -5.0, 0.35060975609756095, 0.016065822882203578), ('Penner', -5.0, 0.3887195121951217, 0.01379308686619989),
    ('Penner', -5.0, 0.434451219512195, 0.010857601754250979), ('Penner', -5.0, 0.5716463414634145, 0.010852408248057242),
    ('Nyberg', -3.5, 0.14481707317073167, 0.02298213049165191), ('Nyberg', -3.5, 0.2972560975609755, 0.019190870970223893),
    ('Nyberg', -3.5, 0.4496951219512193, 0.013885415865199657), ('Nyberg', -3.5, 0.6021341463414631, 0.012838635839039773),
    ('Nyberg', -3.5, 1.1509146341463412, 0.012817861814264826), ('Nyberg', -3.5, 2.202743902439024, 0.010696026006001377),
    ('Canale_SiO2_ice', -5.0, 0.0026011560693641606, 0.10542168674698796), ('Canale_SiO2_ice', -5.0, 0.00745664739884393, 0.13433734939759037),
    ('Canale_SiO2_ice', -5.0, 0.01213872832369942, 0.09457831325301204), ('Canale_SiO2_ice', -5.0, 0.01630057803468208, 0.08975903614457831),
    ('Canale_SiO2_ice', -5.0, 0.024450867052023116, 0.06927710843373494), ('Canale_SiO2_ice', -5.0, 0.03242774566473988, 0.06566265060240963),
    ('Canale_SiO2_ice', -5.0, 0.044739884393063575, 0.05000000000000002), ('Canale_SiO2_ice', -5.0, 0.05687861271676301, 0.05301204819277108),
    ('Akkok', -30.0, 0.1190113611723025, 0.1349999999999999), ('Akkok', -30.0, 0.3348182794268043, 0.1121875),
    ('Akkok', -30.0, 0.6295034166580227, 0.0999999999999999), ('Akkok', -30.0, 0.7240434532688439, 0.0940625),
    ('Akkok', -30.0, 1.1419563165698765, 0.0824999999999999), ('Akkok', -30.0, 1.6197446900409536, 0.0653124999999999),
    ('Akkok', -30.0, 2.4233422731269365, 0.0534375), ('Akkok', -30.0, 3.099566015950648, 0.05375),
    ('Akkok', -20.0, 0.1714715651324184, 0.1015624999999999), ('Akkok', -20.0, 0.2798431999743385, 0.0815625),
    ('Akkok', -20.0, 0.4192790673658877, 0.081875), ('Akkok', -20.0, 0.5452472846443905, 0.07375),
    ('Akkok', -20.0, 0.6053373280750562, 0.0659375), ('Akkok', -20.0, 0.844853038765512, 0.0609374999999999),
    ('Akkok', -20.0, 0.8902397816486991, 0.0574999999999999), ('Akkok', -20.0, 0.9051304926094758, 0.0490624999999999),
    ('Akkok', -20.0, 1.2407560078551945, 0.0406249999999999), ('Akkok', -20.0, 1.5323326432083153, 0.041875),
    ('Akkok', -20.0, 1.5585910868304356, 0.036875), ('Akkok', -20.0, 2.0281163925781702, 0.0340625),
    ('Akkok', -20.0, 2.332788244181164, 0.0284375), ('Akkok', -20.0, 2.8291367751977723, 0.0246874999999999),
    ('Akkok', -20.0, 3.37155919303833, 0.0215625), ('Akkok', -20.0, 4.019303149184992, 0.0212499999999999),
    ('Akkok', -20.0, 5.046125125881275, 0.0128124999999999), ('Akkok', -10.0, 0.0400798611804978, 0.1471874999999999),
    ('Akkok', -10.0, 0.1068682260728422, 0.1165624999999999), ('Akkok', -10.0, 0.1386402436595949, 0.0878125),
    ('Akkok', -10.0, 0.3212229866757205, 0.0584374999999999), ('Akkok', -10.0, 0.7075311207800579, 0.0471875),
    ('Akkok', -10.0, 0.9689276481823638, 0.0303125), ('Akkok', -10.0, 1.4496910085855417, 0.0187499999999999),
    ('Akkok', -10.0, 1.986950385797498, 0.0090625), ('Akkok', -10.0, 2.823237769849431, 0.006875),
    ('Miyashita', -10.0, 3.010379449762782e-06, 0.1264550673186246), ('Miyashita', -10.0, 1.0021494301638159e-05, 0.11969535062152942),
    ('Miyashita', -10.0, 2.9741473924454665e-05, 0.10723627735729142), ('Miyashita', -10.0, 9.97010457544987e-05, 0.19086608949312892),
    ('Miyashita', -10.0, 0.00030275902808609, 0.18221101862941977), ('Miyashita', -10.0, 0.000992700604998985, 0.15642306026897088),
    ('Miyashita', -10.0, 0.00301496410308023, 0.12778700625200998), ('Miyashita', -10.0, 0.010038512289864713, 0.09819188023691308),
    ('Miyashita', -30.0, 2.9541512579756156e-06, 0.5879218967215564), ('Miyashita', -30.0, 9.973767553264053e-06, 0.7429117299253254),
    ('Miyashita', -30.0, 2.9828740751026385e-05, 0.7247431712807632), ('Miyashita', -30.0, 0.00010177362087027952, 0.5048510684631806),
    ('Miyashita', -30.0, 0.00030196789821427405, 0.5237906830111949), ('Miyashita', -30.0, 0.0009979599114157678, 0.46660340378766985),
    ('Miyashita', -30.0, 0.0030085984123671508, 0.40371486884453034), ('Miyashita', -30.0, 0.0100293710348218, 0.2171263037681719),
    ('Miyashita', -39.0, 2.973982656518825e-06, 0.714467490307992), ('Miyashita', -39.0, 1.0041453887736265e-05, 0.8599425696292603),
    ('Miyashita', -39.0, 3.0051533882241358e-05, 0.7532867998774415), ('Miyashita', -39.0, 0.00010017521749893464, 0.5714556117423333),
    ('Miyashita', -39.0, 0.0002995457556794269, 0.5751709870275227), ('Miyashita', -39.0, 0.0009977126465131145, 0.49895356698817217),
    ('Miyashita', -39.0, 0.0030080941228627406, 0.425598802774282), ('Miyashita', -39.0, 0.009875740963134086, 0.2323511760818208),
    ('Miyashita', -20.0, 2.9391181882551393e-06, 0.2539546684966056), ('Miyashita', -20.0, 1.008391741796342e-05, 0.3090383198324695),
    ('Miyashita', -20.0, 2.969166001334704e-05, 0.32607561665480767), ('Miyashita', -20.0, 0.00010036961346510997, 0.3183631584678146),
    ('Miyashita', -20.0, 0.0002978108134427686, 0.33349687146282864), ('Miyashita', -20.0, 0.0009991388978079106, 0.31246439089115846),
    ('Miyashita', -20.0, 0.0030348940585296314, 0.26765325527394657), ('Miyashita', -20.0, 0.009955814396895976, 0.1781164459007428),
]

# Source 2: Baran, Llombart, Rzysko, MacDowell, PNAS 119(49), e2209545119 (2022), arXiv:2206.01313,
#           SI Tables I-IV (20 sheared TIP4P/Ice + FCC(111) MD states):
#           (f, theta_deg, T_K, p_atm, U_m_s, eta0_mPas, D_1e10, zw_A, s1_A, s2_A, us_over_U, tau_atm)
BARAN_MD = [
    (1, 120.0, 262.0,   1.0, 5.0,   8.40, 2.400, -1.89, 0.96,  7.60, 0.10,   70.4),
    (2, 107.0, 262.0,   1.0, 5.0,   8.40, 2.400, -1.16, 1.30,  8.20, 0.50,  301.0),
    (3,  91.0, 262.0,   1.0, 5.0,   8.40, 2.400, -0.65, 2.00, 10.00, 0.85,  485.0),
    (4,  50.0, 262.0,   1.0, 5.0,   8.40, 2.400, -0.16, 2.60, 12.50, 1.00,  460.0),
    (1, 120.0, 262.0, 600.0, 5.0,   5.40, 3.500, -1.35, 1.10, 10.10, 0.25,  118.0),
    (2, 107.0, 262.0, 600.0, 5.0,   5.40, 3.500, -0.41, 2.00, 12.50, 0.90,  302.0),
    (3,  91.0, 262.0, 600.0, 5.0,   5.40, 3.500,  0.06, 3.00, 15.30, 0.95,  305.0),
    (4,  50.0, 262.0, 600.0, 5.0,   5.40, 3.500,  0.31, 4.50, 15.40, 1.00,  360.0),
    (1, 120.0, 262.0, 600.0, 0.5,   5.40, 3.500, -1.35, 1.10, 10.10, 0.25,   22.2),
    (2, 107.0, 262.0, 600.0, 0.5,   5.40, 3.500, -0.41, 2.00, 12.50, 0.90,   39.7),
    (3,  91.0, 262.0, 600.0, 0.5,   5.40, 3.500,  0.06, 3.00, 15.30, 0.95,   43.7),
    (4,  50.0, 262.0, 600.0, 0.5,   5.40, 3.500,  0.31, 4.50, 15.40, 1.00,   43.0),
    (1, 120.0, 230.0,   1.0, 5.0, 981.00, 0.045, -2.33, None,  None, None,   36.0),
    (4,  50.0, 230.0,   1.0, 5.0, 981.00, 0.045, -1.20, 1.95,  9.36, 1.00, 1181.0),
    (1, 120.0, 240.0,   1.0, 5.0, 113.00, 0.260, -2.52, None,  None, None,   38.5),
    (4,  50.0, 240.0,   1.0, 5.0, 113.00, 0.260, -0.92, 2.14,  9.33, 1.00,  994.0),
    (1, 120.0, 250.0,   1.0, 5.0,  24.00, 0.950, -2.35, None,  None, None,   54.4),
    (4,  50.0, 250.0,   1.0, 5.0,  24.00, 0.950, -0.55, 2.31, 10.01, 1.00,  778.0),
    (1, 120.0, 266.0,   1.0, 5.0,   6.47, 3.240, -1.86, 1.90,  8.90, 0.11,   58.6),
    (4,  50.0, 266.0,   1.0, 5.0,   6.47, 3.240, -0.12, 2.65, 13.00, 1.00,  356.0),
]

# Physical constants (standard water/ice & published sources)
R_GAS = 8.314462618         # J/(mol K)
M_H2O = 0.01801528          # kg/mol
TM0 = 273.15                # K (real water melting point at 0.1 MPa)
TM_MLIP = 289.0             # K (DC-R2SCAN MLIP, Bore 2026)
TM_TIP4P_0 = 272.2          # K (TIP4P/Ice at 0.1 MPa, Abascal et al. JCP 2005; Baran 2022 SI)
DHM_REAL = 6008.0           # J/mol (real water enthalpy of fusion)
DHM_TIP4P = 5400.0          # J/mol (1.29 kcal/mol, Abascal et al. JCP 2005)
DCP_H2O = 38.0              # J/(mol K) (liquid-ice molar heat capacity difference)
RHO_W = 1000.0              # kg/m^3
RHO_I = 917.0               # kg/m^3
L_F = 3.335e5               # J/kg (6008 / 0.01801528)
ETA_M = 1.791e-3            # Pa s (water viscosity at 273.15 K)
KAPPA_ICE = 2.2             # W/(m K) (Bore 2026 Table 1)
CP_ICE = 2100.0             # J/(kg K)
D_ICE = KAPPA_ICE / (RHO_I * CP_ICE)
KAPPA_G = 3.2               # W/(m K) (granite/glass, Bore 2026 Table 1)
RHO_G = 2700.0              # kg/m^3
CP_G = 800.0                # J/(kg K)
D_G = KAPPA_G / (RHO_G * CP_G)
P_CC = 13.46e6              # Pa/K (Clausius-Clapeyron slope, Liefferink 2021 Eq. A3: 13.5 MPa/K)
TAU0_OVER_T = 9.13e4        # Pa/K (Eyring stress scale, Baran & MacDowell JCP 2024, FIXED)
F_CONF_BARAN = 2.10         # Confinement enhancement factor (Baran & MacDowell JCP 2024)
ATM_TO_PA = 101325.0


def r2_linear(y, yp):
    y, yp = np.asarray(y, dtype=float), np.asarray(yp, dtype=float)
    return float(1.0 - np.sum((y - yp) ** 2) / np.sum((y - np.mean(y)) ** 2))


def r2_log10(y, yp):
    ly, lyp = np.log10(np.asarray(y, dtype=float)), np.log10(np.asarray(yp, dtype=float))
    return float(1.0 - np.sum((ly - lyp) ** 2) / np.sum((ly - np.mean(ly)) ** 2))


def fit_vft(T_arr, eta_arr):
    def loss(p):
        A, B, T0 = p
        if T0 >= np.min(T_arr) - 5.0 or T0 < 50.0 or B <= 0.0:
            return 1e9
        return float(np.sum((A + B / (T_arr - T0) - np.log(eta_arr)) ** 2))
    res = minimize(loss, [-10.0, 400.0, 190.0], method="Nelder-Mead", options={"maxiter": 25000})
    return res.x


def eval_vft(T, params, Tc):
    A, B, T0 = params
    if T >= Tc:
        return math.exp(A + B / (T - T0))
    eta_c = math.exp(A + B / (Tc - T0))
    slope = B * (Tc / (Tc - T0)) ** 2
    return eta_c * math.exp(slope * (1.0 / T - 1.0 / Tc))


def eta0_real(T):
    """Supercooled bulk water viscosity (Dehaoui et al. PNAS 2015 power-law fit)."""
    Te = max(T, 238.0)
    eta = 1.38e-4 * (Te / 225.66 - 1.0) ** (-1.64)
    if T < 238.0:
        eta *= math.exp(4500.0 * (1.0 / T - 1.0 / 238.0))
    return eta


def delta_mu_over_kT(T, Tm_P, dHm=DHM_REAL, dCp=DCP_H2O):
    if T >= Tm_P:
        return 0.0
    x = (Tm_P - T) / T
    return (dHm / (R_GAS * Tm_P)) * x - (dCp / R_GAS) * (x - math.log(Tm_P / T))


def f_wf(T, Tm_P, dHm=DHM_REAL, dCp=DCP_H2O):
    if T >= Tm_P:
        return 0.0
    return (T / Tm_P) * (1.0 - math.exp(-delta_mu_over_kT(T, Tm_P, dHm, dCp)))


def interp_heq(T, zs_list):
    Ts = [x[0] for x in zs_list]
    hs = [x[1] for x in zs_list]
    return float(np.interp(T, Ts, hs))


# ============================================================================
# SECTION 1: PART I — NANOSCALE HIGH-SPEED PLATEAU, ALL-SPEED AUDIT & SLIP
# ============================================================================
def run_part1():
    print("=" * 78)
    print("PART I: NANOSCALE HIGH-SPEED VISCOSITY-CANCELLATION PLATEAU & ALL-SPEED AUDIT")
    print("=" * 78)

    # 1.1 Independent bulk water viscosity curves (zero friction data used)
    T_tip4p = np.array([230.0, 240.0, 250.0, 262.0, 266.0])
    eta_tip4p_md = np.array([981.0, 113.0, 24.0, 8.40, 6.47]) * 1e-3  # Baran 2022 Table II
    vft_tip4p = fit_vft(T_tip4p, eta_tip4p_md)
    eta0_tip4p = lambda T: eval_vft(T, vft_tip4p, 225.0)

    diff_T = np.array([x[0] for x in MLIP_BULK_DIFF])
    diff_D = np.array([x[1] * 1e-8 for x in MLIP_BULK_DIFF])  # A^2/ps -> m^2/s
    D_300 = diff_D[np.argmin(np.abs(diff_T - 300.0))]
    eta_se_mlip = 0.7868e-3 * (diff_T / 300.0) * (D_300 / diff_D)  # Bore SM 300 K eta=0.7868 mPa s
    msk = (diff_T >= 260.0) & (diff_T <= 340.0)
    vft_mlip = fit_vft(diff_T[msk], eta_se_mlip[msk])
    eta0_mlip = lambda T: eval_vft(T, vft_mlip, 250.0)

    print(f"[1.1] Independent bulk VFT fits: TIP4P/Ice (A={vft_tip4p[0]:.3f}, B={vft_tip4p[1]:.2f}, T0={vft_tip4p[2]:.2f} K); "
          f"DC-R2SCAN (A={vft_mlip[0]:.3f}, B={vft_mlip[1]:.2f}, T0={vft_mlip[2]:.2f} K)")
    print(f"  Bulk viscosity ratio eta0_TIP4P(Tm+dT)/eta0_MLIP(Tm+dT): "
          f"dT=-39K: {eta0_tip4p(231.0)/eta0_mlip(250.0):.2f}x, "
          f"dT=-19K: {eta0_tip4p(251.0)/eta0_mlip(270.0):.2f}x, "
          f"dT=-9K: {eta0_tip4p(261.0)/eta0_mlip(280.0):.2f}x, "
          f"dT=-4K: {eta0_tip4p(266.0)/eta0_mlip(285.0):.2f}x")

    # 1.2 Single-parameter stress saturation fit S_WF on MLIP v=10 m/s, P=10 MPa (all 3 faces n=39)
    mlip_v10_3f = [x for x in MLIP_MD if abs(x[2] - 10.0) < 0.2 and abs(x[3] - 10.0) < 0.5 and x[1] < TM_MLIP]
    mlip_v10_bp = [x for x in mlip_v10_3f if x[0] == "bp"]
    clay_v10_bp = [x for x in CLAYFF_MD if abs(x[2] - 10.0) < 0.2 and x[1] < 270.0]

    y39 = np.array([x[5] for x in mlip_v10_3f])
    f39 = np.array([f_wf(x[1], TM_MLIP, DHM_REAL) for x in mlip_v10_3f])
    S_WF_MLIP = float(np.dot(f39, y39) / np.dot(f39, f39))
    r2_m39 = r2_linear(y39, S_WF_MLIP * f39)
    rmse_m39 = float(np.sqrt(np.mean((y39 - S_WF_MLIP * f39) ** 2)))

    y13m = np.array([x[5] for x in mlip_v10_bp])
    f13m = np.array([f_wf(x[1], TM_MLIP, DHM_REAL) for x in mlip_v10_bp])
    S_WF_BP = float(np.dot(f13m, y13m) / np.dot(f13m, f13m))
    r2_mbp = r2_linear(y13m, S_WF_BP * f13m)
    rmse_mbp = float(np.sqrt(np.mean((y13m - S_WF_BP * f13m) ** 2)))

    TM_TIP4P_10 = TM_TIP4P_0 - 10e6 / P_CC
    y13c = np.array([x[5] for x in clay_v10_bp])
    f13c_exact = np.array([f_wf(x[1], TM_TIP4P_10, DHM_TIP4P) for x in clay_v10_bp])
    S_WF_CLAY = float(np.dot(f13c_exact, y13c) / np.dot(f13c_exact, f13c_exact))
    r2_c_own = r2_linear(y13c, S_WF_CLAY * f13c_exact)
    rmse_c_own = float(np.sqrt(np.mean((y13c - S_WF_CLAY * f13c_exact) ** 2)))
    r2_c_zs = r2_linear(y13c, S_WF_MLIP * f13c_exact)
    rmse_c_zs = float(np.sqrt(np.mean((y13c - S_WF_MLIP * f13c_exact) ** 2)))

    print(f"\n[1.2] Single-parameter high-speed plateau sigma_sat(T) = S_WF*(T/Tm)*[1 - exp(-dmu/kT)] at v=10 m/s:")
    print(f"  MLIP all 3 faces v=10 (n=39): S_WF = {S_WF_MLIP:.2f} MPa | R^2 = {r2_m39:.4f}, RMSE = {rmse_m39:.2f} MPa")
    print(f"  MLIP BP v=10 (n=13):          S_WF = {S_WF_BP:.2f} MPa | R^2 = {r2_mbp:.4f}, RMSE = {rmse_mbp:.2f} MPa")
    print(f"  ClayFF BP v=10 (n=13, Tm(10MPa)={TM_TIP4P_10:.2f} K, dHm=5.40 kJ/mol):")
    print(f"    Own 1-param fit:            S_WF = {S_WF_CLAY:.2f} MPa | R^2 = {r2_c_own:.4f}, RMSE = {rmse_c_own:.2f} MPa")
    print(f"    ZERO-SHOT (S_WF={S_WF_MLIP:.2f} from MLIP): R^2 = {r2_c_zs:.4f}, RMSE = {rmse_c_zs:.2f} MPa")
    sig_m1_md = [x[5] for x in mlip_v10_bp if abs(x[1] - 288.0) < 0.1][0]
    sig_m1_wf = S_WF_MLIP * f_wf(288.0, TM_MLIP, DHM_REAL)
    sig_m1_bore = 391.4 * (1.0 - 288.0 / 289.0) ** 0.6104
    print(f"  Near-Tm check (MLIP BP T=288K, dT=-1K): MD={sig_m1_md:.2f} MPa | WF={sig_m1_wf:.2f} MPa | Bore power-law={sig_m1_bore:.2f} MPa")
    assert r2_m39 > 0.975 and r2_c_own > 0.985

    # 1.2b COMPLETE ALL-SPEED STRESS COMPARISON & PLATEAU-RANGE AUDIT (MLIP & ClayFF, P=10 MPa)
    print("\n[1.2b] ALL-SPEED stress audit (P=10 MPa, v=0.1..31.6 m/s) — pure Theorem 1 plateau vs MD:")
    Ts_m = [270.0, 275.0, 280.0, 285.0]
    mlip_bp10_4T = [x for x in MLIP_MD if x[0] == "bp" and abs(x[3] - 10.0) < 0.5 and x[1] in Ts_m]
    mlip_prod71 = [x for x in MLIP_MD if abs(x[3] - 10.0) < 0.5 and x[1] < TM_MLIP]
    vs_all = sorted(set(x[2] for x in mlip_bp10_4T))
    sat_m = {T: S_WF_MLIP * f_wf(T, TM_MLIP, DHM_REAL) for T in Ts_m}
    print(f"  MLIP BP (10 MPa) sigma_sat(T): 270K={sat_m[270]:.1f}, 275K={sat_m[275]:.1f}, 280K={sat_m[280]:.1f}, 285K={sat_m[285]:.1f} MPa")
    print("   v(m/s) |  270K(MD/sat)  |  275K(MD/sat)  |  280K(MD/sat)  |  285K(MD/sat)  | R2(4T) | RMSE  | mean dh(A)")
    for vc in vs_all:
        ym, yp, dhs = [], [], []
        cells = []
        for T in Ts_m:
            pt = [x for x in mlip_bp10_4T if x[1] == T and x[2] == vc][0]
            ym.append(pt[5]); yp.append(sat_m[T])
            dhs.append(pt[4] - interp_heq(T, ZS_MLIP))
            cells.append(f"{pt[5]:6.1f}/{sat_m[T]:5.1f}")
        rmse_v = float(np.sqrt(np.mean((np.array(ym) - np.array(yp)) ** 2)))
        print(f"  {vc:6.1f}  | " + " | ".join(cells) + f" | {r2_linear(ym, yp):+6.3f} | {rmse_v:5.2f} | {np.mean(dhs):+6.2f}")

    Ts_c = [251.0, 256.0, 261.0, 266.0]
    clay_4T = [x for x in CLAYFF_MD if x[1] in Ts_c]
    clay_prod45 = [x for x in CLAYFF_MD if x[1] < 270.0]
    sat_c_zs = {T: S_WF_MLIP * f_wf(T, TM_TIP4P_10, DHM_TIP4P) for T in Ts_c}
    sat_c_own = {T: S_WF_CLAY * f_wf(T, TM_TIP4P_10, DHM_TIP4P) for T in Ts_c}
    print(f"\n  ClayFF BP (10 MPa) zero-shot sigma_sat(T): 251K={sat_c_zs[251]:.1f}, 256K={sat_c_zs[256]:.1f}, 261K={sat_c_zs[261]:.1f}, 266K={sat_c_zs[266]:.1f} MPa")
    print(f"  ClayFF BP (10 MPa) own-fit  sigma_sat(T): 251K={sat_c_own[251]:.1f}, 256K={sat_c_own[256]:.1f}, 261K={sat_c_own[261]:.1f}, 266K={sat_c_own[266]:.1f} MPa")
    print("   v(m/s) |  251K(MD/zs)   |  256K(MD/zs)   |  261K(MD/zs)   |  266K(MD/zs)   | R2(zs) | R2(own)| mean dh(A)")
    for vc in vs_all:
        ym, ypz, ypo, dhs = [], [], [], []
        cells = []
        for T in Ts_c:
            pt = [x for x in clay_4T if x[1] == T and x[2] == vc][0]
            ym.append(pt[5]); ypz.append(sat_c_zs[T]); ypo.append(sat_c_own[T])
            dhs.append(pt[4] - interp_heq(T, ZS_CLAYFF))
            cells.append(f"{pt[5]:6.1f}/{sat_c_zs[T]:5.1f}")
        print(f"  {vc:6.1f}  | " + " | ".join(cells) + f" | {r2_linear(ym, ypz):+6.3f} | {r2_linear(ym, ypo):+6.3f} | {np.mean(dhs):+6.2f}")

    # Speed-range R^2 summary for MLIP and ClayFF (+ diagnostic with added empirical low-v factor)
    print("\n  Speed-range R^2 summary (pure Theorem 1 sigma_sat vs added empirical factor [1-(1-phi0)exp(-v/vk)]):")
    phi0_ref, vk_ref = 0.1437, 0.53
    mlip_ranges = [
        ("MLIP v <= 1.0 m/s (sub-plateau, BP 4T)", [x for x in mlip_prod71 if x[2] <= 1.05]),
        ("MLIP v >= 1.8 m/s (plateau, BP 4T)", [x for x in mlip_bp10_4T if x[2] >= 1.7]),
        ("MLIP v >= 3.2 m/s (strict plateau, BP 4T)", [x for x in mlip_bp10_4T if x[2] >= 3.1]),
        ("MLIP v >= 1.8 m/s (all 3 faces, T<289)", [x for x in mlip_prod71 if x[2] >= 1.7]),
        ("MLIP v >= 3.2 m/s (all 3 faces, T<289)", [x for x in mlip_prod71 if x[2] >= 3.1]),
        ("MLIP ALL speeds (BP 4T, 0.1..31.6)", mlip_bp10_4T),
        ("MLIP ALL speeds (all 3 faces, T<289)", mlip_prod71),
    ]
    r2_mlip_low = None
    for lbl, sub in mlip_ranges:
        ym = np.array([x[5] for x in sub])
        yp = np.array([S_WF_MLIP * f_wf(x[1], TM_MLIP, DHM_REAL) for x in sub])
        yp_emp = np.array([S_WF_MLIP * f_wf(x[1], TM_MLIP, DHM_REAL) * (1.0 - (1.0 - phi0_ref) * math.exp(-x[2] / vk_ref)) for x in sub])
        r2_p = r2_linear(ym, yp)
        rmse_p = float(np.sqrt(np.mean((ym - yp) ** 2)))
        r2_e = r2_linear(ym, yp_emp)
        rmse_e = float(np.sqrt(np.mean((ym - yp_emp) ** 2)))
        if "v <= 1.0" in lbl:
            r2_mlip_low = r2_p
        print(f"    {lbl:42s} (n={len(sub):2d}): pure Thm1 R^2={r2_p:+.4f} (RMSE={rmse_p:5.2f}) | +emp_v R^2={r2_e:+.4f} ({rmse_e:5.2f})")

    clay_ranges = [
        ("ClayFF v <= 1.0 m/s (sub-plateau, 4T)", [x for x in clay_prod45 if x[2] <= 1.05]),
        ("ClayFF v >= 1.8 m/s (plateau, 4T)", [x for x in clay_4T if x[2] >= 1.7]),
        ("ClayFF v >= 3.2 m/s (strict plateau, 4T)", [x for x in clay_4T if x[2] >= 3.1]),
        ("ClayFF v >= 1.8 m/s (all T<270)", [x for x in clay_prod45 if x[2] >= 1.7]),
        ("ClayFF v >= 3.2 m/s (all T<270)", [x for x in clay_prod45 if x[2] >= 3.1]),
        ("ClayFF ALL speeds (4T, 0.1..31.6)", clay_4T),
        ("ClayFF ALL speeds (all T<270)", clay_prod45),
    ]
    r2_clay_low_zs = None
    for lbl, sub in clay_ranges:
        ym = np.array([x[5] for x in sub])
        ypz = np.array([S_WF_MLIP * f_wf(x[1], TM_TIP4P_10, DHM_TIP4P) for x in sub])
        ypo = np.array([S_WF_CLAY * f_wf(x[1], TM_TIP4P_10, DHM_TIP4P) for x in sub])
        ypz_e = np.array([S_WF_MLIP * f_wf(x[1], TM_TIP4P_10, DHM_TIP4P) * (1.0 - (1.0 - phi0_ref) * math.exp(-x[2] / vk_ref)) for x in sub])
        r2_z = r2_linear(ym, ypz)
        r2_o = r2_linear(ym, ypo)
        r2_ze = r2_linear(ym, ypz_e)
        if "v <= 1.0" in lbl:
            r2_clay_low_zs = r2_z
        print(f"    {lbl:42s} (n={len(sub):2d}): zs R^2={r2_z:+.4f} (own={r2_o:+.4f}) | zs+emp_v R^2={r2_ze:+.4f}")

    # Confined equilibrium-film apparent viscosity at v=0.1 m/s, dT=-19 K
    pt_m01 = [x for x in mlip_bp10_4T if x[1] == 270.0 and x[2] == 0.1][0]
    pt_c01 = [x for x in clay_4T if x[1] == 251.0 and x[2] == 0.1][0]
    eta_app_m01 = pt_m01[5] * 1e6 * (pt_m01[4] * 1e-10) / 0.1 * 1e3  # mPa s
    eta_app_c01 = pt_c01[5] * 1e6 * (pt_c01[4] * 1e-10) / 0.1 * 1e3  # mPa s
    print(f"  Sub-plateau nanoconfinement check (v=0.1 m/s, dT=-19K, dh~0): "
          f"eta_app(MLIP)={eta_app_m01:.1f} mPa s ({eta_app_m01/(eta0_mlip(270.0)*1e3):.1f}x bulk) vs "
          f"eta_app(ClayFF)={eta_app_c01:.1f} mPa s ({eta_app_c01/(eta0_tip4p(251.0)*1e3):.1f}x bulk)")
    assert abs(r2_mlip_low - (-0.1781)) < 0.005 and abs(r2_clay_low_zs - (-0.5599)) < 0.005

    # 1.3 Clausius-Clapeyron pressure collapse (MLIP BP v=10, P=0.1..100 MPa)
    rho_i_290 = dict(MLIP_ICE_DENS)[290.0] * 1000.0
    rho_l_290 = dict(MLIP_LIQ_DENS)[290.0] * 1000.0
    dv_mlip = 1.0 / rho_l_290 - 1.0 / rho_i_290
    cc_mlip_theory = TM_MLIP * dv_mlip / L_F * 1e6  # K / MPa
    mlip_P = [x for x in MLIP_MD if x[0] == "bp" and abs(x[2] - 10.0) < 0.2 and x[1] <= 288.0]
    yP = np.array([x[5] for x in mlip_P])
    yp_nocc = np.array([S_WF_MLIP * f_wf(x[1], TM_MLIP, DHM_REAL) for x in mlip_P])
    yp_cc = np.array([S_WF_MLIP * f_wf(x[1], TM_MLIP + cc_mlip_theory * (x[3] - 10.0), DHM_REAL) for x in mlip_P])
    sig_285_100_md = [x[5] for x in mlip_P if abs(x[1] - 285.0) < 0.1 and abs(x[3] - 100.0) < 1.0][0]
    sig_285_100_cc = S_WF_MLIP * f_wf(285.0, TM_MLIP + cc_mlip_theory * 90.0, DHM_REAL)
    print(f"\n[1.3] DC-R2SCAN Clausius-Clapeyron check (rho_i={rho_i_290:.1f}, rho_l={rho_l_290:.1f} kg/m^3 -> dTm/dP={cc_mlip_theory*100:.2f} K/100MPa):")
    print(f"  Pressure sweep (n={len(mlip_P)}, P=0.1..100 MPa): no-CC R^2={r2_linear(yP, yp_nocc):.4f}, CC R^2={r2_linear(yP, yp_cc):.4f}")
    print(f"  T=285K, P=100MPa pressure-melting state: MD={sig_285_100_md:.2f} MPa (h=39.80 A), CC-shifted pred={sig_285_100_cc:.2f} MPa (vs no-CC {S_WF_MLIP*f_wf(285.0, TM_MLIP):.2f} MPa)")

    # 1.4 ZERO-THICKNESS-FIT prediction of h(v, T) for BOTH MLIP and ClayFF (all speeds & split by speed range)
    def pred_h_A(T, v, Tm_P, S_use, eta_fn, zs_list, dHm):
        sig_Pa = S_use * f_wf(T, Tm_P, dHm) * 1e6
        tau0 = TAU0_OVER_T * T
        gd = (tau0 / eta_fn(T)) * math.sinh(sig_Pa / tau0)
        return interp_heq(T, zs_list) + (v / gd) * 1e10

    mlip_h41 = [x for x in MLIP_MD if x[0] == "bp" and abs(x[3] - 10.0) < 0.5 and 250.0 <= x[1] <= 287.0]
    mlip_h42 = [x for x in MLIP_MD if x[0] == "bp" and abs(x[3] - 10.0) < 0.5 and 250.0 <= x[1] <= 288.0]
    clay_h42 = [x for x in CLAYFF_MD if 231.0 <= x[1] <= 269.0]

    print("\n[1.4] ZERO-THICKNESS-FIT prediction of film thickness h(v, T) = h_eq(T) + v / gd*(T):")
    for label, subset, Tm_u, S_u, efn, zsl, dHm in [
        ("MLIP BP (-39..-2 K, ALL v, n=41, S_MLIP)", mlip_h41, TM_MLIP, S_WF_MLIP, eta0_mlip, ZS_MLIP, DHM_REAL),
        ("MLIP BP (-39..-1 K, ALL v, n=42, S_MLIP)", mlip_h42, TM_MLIP, S_WF_MLIP, eta0_mlip, ZS_MLIP, DHM_REAL),
        ("MLIP BP (v <= 1.0 m/s, n=12, h ~ h_eq)", [x for x in mlip_h41 if x[2] <= 1.05], TM_MLIP, S_WF_MLIP, eta0_mlip, ZS_MLIP, DHM_REAL),
        ("MLIP BP (v >= 3.2 m/s, plateau, n=25)", [x for x in mlip_h41 if x[2] >= 3.1], TM_MLIP, S_WF_MLIP, eta0_mlip, ZS_MLIP, DHM_REAL),
        ("ClayFF BP (231..269 K, ALL v, n=42, ZERO-SHOT)", clay_h42, TM_TIP4P_10, S_WF_MLIP, eta0_tip4p, ZS_CLAYFF, DHM_TIP4P),
        ("ClayFF BP (v <= 1.0 m/s, n=12, ZERO-SHOT)", [x for x in clay_h42 if x[2] <= 1.05], TM_TIP4P_10, S_WF_MLIP, eta0_tip4p, ZS_CLAYFF, DHM_TIP4P),
        ("ClayFF BP (v >= 3.2 m/s, n=26, ZERO-SHOT)", [x for x in clay_h42 if x[2] >= 3.1], TM_TIP4P_10, S_WF_MLIP, eta0_tip4p, ZS_CLAYFF, DHM_TIP4P),
        ("ClayFF BP (231..269 K, ALL v, n=42, own S_CLAY)", clay_h42, TM_TIP4P_10, S_WF_CLAY, eta0_tip4p, ZS_CLAYFF, DHM_TIP4P),
    ]:
        yh = np.array([x[4] for x in subset])
        yp = np.array([pred_h_A(x[1], x[2], Tm_u, S_u, efn, zsl, dHm) for x in subset])
        med = float(100.0 * np.median(np.abs(yp - yh) / yh))
        rmse = float(np.sqrt(np.mean((yp - yh) ** 2)))
        print(f"  {label:48s}: R^2={r2_linear(yh, yp):.4f}, R^2_log={r2_log10(yh, yp):.4f}, RMSE={rmse:4.2f} A, med_rel={med:4.1f}%")

    yh_m41 = np.array([x[4] for x in mlip_h41])
    yp_m41 = np.array([pred_h_A(x[1], x[2], TM_MLIP, S_WF_MLIP, eta0_mlip, ZS_MLIP, DHM_REAL) for x in mlip_h41])
    yh_c42 = np.array([x[4] for x in clay_h42])
    yp_c42_zs = np.array([pred_h_A(x[1], x[2], TM_TIP4P_10, S_WF_MLIP, eta0_tip4p, ZS_CLAYFF, DHM_TIP4P) for x in clay_h42])
    assert r2_linear(yh_m41, yp_m41) > 0.92 and r2_linear(yh_c42, yp_c42_zs) > 0.92

    # 1.5 Matched ClayFF/MLIP thickness ratio & Spearman correlation
    mlip_map = {(round(x[1] - TM_MLIP, 1), round(x[2], 2)): x for x in MLIP_MD if x[0] == "bp" and abs(x[3] - 10.0) < 0.5}
    vs_p, r_md, r_th = [], [], []
    per_v_md, per_v_th = {}, {}
    for x in CLAYFF_MD:
        dT = round(x[1] - 270.0, 1)
        v = round(x[2], 2)
        if (dT, v) in mlip_map and dT >= -39.0:
            xm = mlip_map[(dT, v)]
            hm_p = pred_h_A(xm[1], xm[2], TM_MLIP, S_WF_MLIP, eta0_mlip, ZS_MLIP, DHM_REAL)
            hc_p = pred_h_A(x[1], x[2], TM_TIP4P_10, S_WF_MLIP, eta0_tip4p, ZS_CLAYFF, DHM_TIP4P)
            vs_p.append(v); r_md.append(x[4] / xm[4]); r_th.append(hc_p / hm_p)
            per_v_md.setdefault(v, []).append(x[4] / xm[4])
            per_v_th.setdefault(v, []).append(hc_p / hm_p)
    rho_md, p_md = spearmanr(vs_p, r_md)
    rho_th, p_th = spearmanr(vs_p, r_th)
    print(f"\n[1.5] Matched ClayFF/MLIP thickness ratio (n={len(vs_p)}, ZERO thickness fit):")
    print(f"  MD:     median={np.median(r_md):.2f}, Spearman rho={rho_md:.4f} (p={p_md:.2e})")
    print(f"  Theory: median={np.median(r_th):.2f}, Spearman rho={rho_th:.4f} (p={p_th:.2e})")
    print("  Per-v median ratio (MD vs Theory): " + ", ".join(f"{v}:{np.median(per_v_md[v]):.2f}/{np.median(per_v_th[v]):.2f}" for v in sorted(per_v_md)))
    assert rho_th > 0.90

    # 1.6 Non-monotonic U-shaped h(T) minimum at v=10 m/s
    Ts_grid_m = np.linspace(250.0, 288.0, 381)
    hs_grid_m = [pred_h_A(t, 10.0, TM_MLIP, S_WF_MLIP, eta0_mlip, ZS_MLIP, DHM_REAL) for t in Ts_grid_m]
    dT_min_m = Ts_grid_m[int(np.argmin(hs_grid_m))] - TM_MLIP
    Ts_grid_c = np.linspace(231.0, 269.0, 381)
    hs_grid_c = [pred_h_A(t, 10.0, TM_TIP4P_10, S_WF_MLIP, eta0_tip4p, ZS_CLAYFF, DHM_TIP4P) for t in Ts_grid_c]
    dT_min_c = Ts_grid_c[int(np.argmin(hs_grid_c))] - TM_TIP4P_10
    print(f"\n[1.6] Predicted non-monotonic U-shaped h(T) minimum at v=10 m/s:")
    print(f"  MLIP minimum at dT = {dT_min_m:+.1f} K (MD minimum at dT = -19.0 K, h = 10.27 A)")
    print(f"  ClayFF minimum at dT = {dT_min_c:+.1f} K (MD minimum at dT = -20.5 K rel. 271.5 K, h = 16.26 A)")

    # 1.7 Zero-shot transfer onto Baran (2022) f=4 (1 atm U=5 m/s plateau AND 600 atm U=0.5 m/s sub-plateau!)
    print("\n[1.7] Zero-shot transfer of S_WF=494.17 MPa -> Baran (2022) FCC(111) f=4 (1 atm plateau & 600 atm sub-plateau):")
    baran_f4 = [r for r in BARAN_MD if r[0] == 4 and r[3] == 1.0]
    errs_f4 = []
    for r in baran_f4:
        T_k, tau_md = r[2], r[11] * ATM_TO_PA * 1e-6
        tau_pr = S_WF_MLIP * f_wf(T_k, TM_TIP4P_0, DHM_TIP4P)
        rel = 100.0 * (tau_pr - tau_md) / tau_md
        if T_k <= 262.0:
            errs_f4.append(abs(rel))
        print(f"  1 atm U=5 m/s, T={T_k:5.1f} K (eta0={r[5]:6.2f} mPa s): Baran MD={tau_md:6.1f} MPa | Plateau pred={tau_pr:5.1f} MPa ({rel:+.1f}%)")
    assert max(errs_f4) < 15.0

    # Independent sub-plateau check on Baran f=4, P=600 atm, T=262 K, U=0.5 vs 5.0 m/s
    Tm_600 = TM_TIP4P_0 - (600.0 * ATM_TO_PA) / P_CC
    sig_sat_600 = S_WF_MLIP * f_wf(262.0, Tm_600, DHM_TIP4P)
    t0_262 = TAU0_OVER_T * 262.0
    dC_600 = (15.40 - 4.50) * 1e-10
    eta_conf_600 = F_CONF_BARAN * 5.40e-3
    gd_star_600 = (t0_262 / eta_conf_600) * math.sinh(sig_sat_600 * 1e6 / t0_262)
    v_plat_600 = dC_600 * gd_star_600
    tau_eq_05 = t0_262 * math.asinh(eta_conf_600 * 0.5 / (t0_262 * dC_600)) * 1e-6
    tau_eq_50 = t0_262 * math.asinh(eta_conf_600 * 5.0 / (t0_262 * dC_600)) * 1e-6
    tau_md_05 = 43.0 * ATM_TO_PA * 1e-6
    tau_md_50 = 360.0 * ATM_TO_PA * 1e-6
    # Relaxation times at near-Tm(p) states (262 K 600 atm and 266 K 1 atm, bulk eta0, alpha=0.25 A)
    def _relax_ns_nm(Tk, patm, eta0_mPas, U=5.0, alpha_A=0.25):
        Tmp = TM_TIP4P_0 - (patm * ATM_TO_PA) / P_CC
        sp = S_WF_MLIP * f_wf(Tk, Tmp, DHM_TIP4P) * 1e6
        t0 = TAU0_OVER_T * Tk
        et = eta0_mPas * 1e-3
        gd = (t0 / et) * math.sinh(sp / t0)
        xx = et * gd / t0
        dln = xx / (math.sqrt(1.0 + xx ** 2) * math.asinh(xx))
        lam = (alpha_A * 1e-10 * gd ** 2 / (2.0 * U)) * dln
        return 1e9 / lam, U * 1e9 / lam
    trel_600, Lrel_600 = _relax_ns_nm(262.0, 600.0, 5.40)
    trel_266, Lrel_266 = _relax_ns_nm(266.0, 1.0, 6.47)
    print(f"  600 atm T=262K (dC_eq=10.90 A, f_conf*eta0=11.34 mPa s): sigma_sat={sig_sat_600:.2f} MPa, v_plat={v_plat_600:.2f} m/s")
    print(f"    U=0.5 m/s (< v_plat, sub-plateau): Eyring tau_eq={tau_eq_05:.2f} MPa vs Baran MD={tau_md_05:.2f} MPa (<< sigma_sat={sig_sat_600:.2f} MPa)")
    print(f"    U=5.0 m/s (> v_plat):              Baran MD={tau_md_50:.2f} MPa (10 ns transient near Eyring tau_eq={tau_eq_50:.2f} MPa; tau_rel={trel_600:.1f} ns, L_rel={Lrel_600:.1f} nm)")
    print(f"    1 atm T=266K U=5.0 m/s relaxation: tau_rel={trel_266:.1f} ns, L_rel={Lrel_266:.1f} nm (> Baran 10 ns / 50 nm window)")

    # 1.8 Atila Fig. S8 steady-state brackets & Lyapunov stability
    gd_a = (TAU0_OVER_T * 263.0 / eta0_tip4p(263.0)) * math.sinh(S_WF_MLIP * f_wf(263.0, TM_TIP4P_0, DHM_TIP4P) * 1e6 / (TAU0_OVER_T * 263.0))
    x_a = eta0_tip4p(263.0) * gd_a / (TAU0_OVER_T * 263.0)
    dln_tau = x_a / (math.sqrt(1.0 + x_a ** 2) * math.asinh(x_a))
    lam_stab = -(0.25e-10 * gd_a ** 2 / (2.0 * 5.0)) * dln_tau
    print(f"\n[1.8] Atila et al. (PRL 2025) Fig. S8 zero-parameter check (T=263K, v=5/20 m/s; T=268K, v=5 m/s):")
    for Tm_a in (TM_TIP4P_0, 270.0):
        w_263_5 = pred_h_A(263.0, 5.0, Tm_a, S_WF_MLIP, eta0_tip4p, ZS_CLAYFF, DHM_TIP4P) * 0.1
        w_263_20 = pred_h_A(263.0, 20.0, Tm_a, S_WF_MLIP, eta0_tip4p, ZS_CLAYFF, DHM_TIP4P) * 0.1
        w_268_5 = pred_h_A(268.0, 5.0, Tm_a, S_WF_MLIP, eta0_tip4p, ZS_CLAYFF, DHM_TIP4P) * 0.1
        s_263 = S_WF_MLIP * f_wf(263.0, Tm_a, DHM_TIP4P)
        print(f"  Tm={Tm_a:.1f}K: w(263K,5m/s)={w_263_5:.2f} nm [MD 1.5-2.6], w(263K,20m/s)={w_263_20:.2f} nm [MD 3.5-5], w(268K,5m/s)={w_268_5:.2f} nm [MD ~4.0]; sig_sat(263K)={s_263:.1f} MPa [ice-ice 10-25]")
    print(f"  Lyapunov eigenvalue at 263K, 5 m/s (alpha=0.25 A): lam={lam_stab:.2e} s^-1 -> tau_rel={-1e9/lam_stab:.2f} ns, L_rel={-5e9/lam_stab:.1f} nm")
    assert lam_stab < 0.0

    # 1.9 Hydrophobic wall friction Steele corrugation scaling & slip suppression (Baran f=1)
    f1_u5 = [r for r in BARAN_MD if r[0] == 1 and r[4] == 5.0]
    zw_f1 = np.array([r[7] for r in f1_u5])
    lam_f1 = np.array([(r[11] * ATM_TO_PA) / (5.0 * (1.0 - (r[10] if r[10] is not None else 0.0))) for r in f1_u5])
    kappa_z, ln_lam0 = np.polyfit(zw_f1, np.log(lam_f1), 1)
    r2_steele = r2_linear(np.log(lam_f1), ln_lam0 + kappa_z * zw_f1)
    b_230_f1 = (981.0e-3) / (36.0 * ATM_TO_PA / 5.0) * 1e9  # nm
    tau_230_f1 = 36.0 * ATM_TO_PA * 1e-6
    sig_sat_230 = S_WF_MLIP * f_wf(230.0, TM_TIP4P_0, DHM_TIP4P)
    print(f"\n[1.9] Hydrophobic Steele corrugation scaling on Baran f=1 (theta=120 deg, U=5 m/s, n=6):")
    print(f"  ln(lam_w) = a + kappa_z * z_w: kappa_z = {kappa_z:.3f} A^-1 (l_z = {1.0/kappa_z:.2f} A), R^2_log = {r2_steele:.4f}")
    print(f"  Slip suppression at 230 K (f=1): b = {b_230_f1:.0f} nm >> h_eq ~ 0.5 nm -> tau = {tau_230_f1:.2f} MPa << sigma_sat = {sig_sat_230:.1f} MPa (boundary-pinned sub-plateau)")
    assert r2_steele > 0.90
    return S_WF_MLIP


# ============================================================================
# SECTION 2: PART II — FIRST-LAW BOUND & 3D MOVING-SOURCE FREE-BOUNDARY PDE
# ============================================================================
GL12_X, GL12_W = np.polynomial.legendre.leggauss(12)
GL12_T, GL12_WT = 0.5 * (GL12_X + 1.0), 0.5 * GL12_W
GL8_X, GL8_W = np.polynomial.legendre.leggauss(8)
GL8_T, GL8_WT = 0.5 * (GL8_X + 1.0), 0.5 * GL8_W
GL4_X, GL4_W = np.polynomial.legendre.leggauss(4)
GL4_T, GL4_WT = 0.5 * (GL4_X + 1.0), 0.5 * GL4_W


def _eval_s_int_vec(dx, a, b, pe):
    adx = np.abs(dx)
    s_max = a + b
    s_kink = np.abs(a - b)
    z_max = np.arcsinh(s_max / np.maximum(adx, 1e-15))
    z_kink = np.where(s_kink > 0, np.arcsinh(s_kink / np.maximum(adx, 1e-15)), 0.0)
    z1 = z_kink[:, None] * GL12_T[None, :]
    r1 = adx[:, None] * np.cosh(z1)
    seg1 = z_kink * np.sum(GL12_WT[None, :] * np.minimum(2.0, 2.0 * b / a)[:, None]
                           * np.exp(-0.5 * pe * np.maximum(r1 - dx[:, None], 0.0)), axis=1)
    dz2 = z_max - z_kink
    z2 = z_kink[:, None] + dz2[:, None] * GL12_T[None, :]
    s2 = adx[:, None] * np.sinh(z2)
    r2 = adx[:, None] * np.cosh(z2)
    seg2 = dz2 * np.sum(GL12_WT[None, :] * ((s_max[:, None] - s2) / a[:, None])
                        * np.exp(-0.5 * pe * np.maximum(r2 - dx[:, None], 0.0)), axis=1)
    return np.where(adx < 1e-12, 0.0, (seg1 + seg2) / (2.0 * math.pi))


_KERNEL_CACHE = {}


def build_disk_kernel(N, Pe0):
    key = (N, round(math.log10(max(Pe0, 1e-12)), 3) if Pe0 > 0 else -999)
    if key in _KERNEL_CACHE:
        return _KERNEL_CACHE[key]
    edges = np.linspace(-1.0, 1.0, N + 1)
    u = 0.5 * (edges[:-1] + edges[1:])
    du = edges[1] - edges[0]
    c = np.sqrt(np.maximum(1.0 - u ** 2, 1e-12))
    K = np.zeros((N, N))
    dv = np.zeros(N)
    for sign in (-1.0, 1.0):
        for tk, wk in zip(GL8_T, GL8_WT):
            dm = 0.5 * du * tk * tk
            up = u + sign * dm
            dv += wk * du * tk * _eval_s_int_vec(np.full(N, -sign * dm), c, np.sqrt(np.maximum(1.0 - up ** 2, 1e-12)), Pe0)
    K[np.arange(N), np.arange(N)] = dv
    ii_n, jj_n, ii_f, jj_f = [], [], [], []
    for i in range(N):
        for j in range(N):
            if i == j:
                continue
            if abs(i - j) <= 2:
                ii_n.append(i); jj_n.append(j)
            elif not (Pe0 > 1.0 and (edges[j] - u[i]) * Pe0 > 35.0):
                ii_f.append(i); jj_f.append(j)
    if ii_n:
        ii_n, jj_n = np.array(ii_n), np.array(jj_n)
        vn = np.zeros(len(ii_n))
        for tk, wk in zip(GL8_T, GL8_WT):
            up = edges[jj_n] + du * tk
            vn += wk * du * _eval_s_int_vec(u[ii_n] - up, c[ii_n], np.sqrt(np.maximum(1.0 - up ** 2, 1e-12)), Pe0)
        K[ii_n, jj_n] = vn
    if ii_f:
        ii_f, jj_f = np.array(ii_f), np.array(jj_f)
        vf = np.zeros(len(ii_f))
        for tk, wk in zip(GL4_T, GL4_WT):
            up = edges[jj_f] + du * tk
            vf += wk * du * _eval_s_int_vec(u[ii_f] - up, c[ii_f], np.sqrt(np.maximum(1.0 - up ** 2, 1e-12)), Pe0)
        K[ii_f, jj_f] = vf
    _KERNEL_CACHE[key] = (u, c, du, K)
    return _KERNEL_CACHE[key]


def tau_hyd(h, v, T):
    t0 = TAU0_OVER_T * T
    return t0 * math.asinh(eta0_real(T) * v / (t0 * max(h, 0.31e-9)))


def solve_3d_patch_pde(T0_K, v, p_Pa=35e6, R_p=0.5e-3, geom="B",
                       S_WF=494.17e6, phi_0=0.1437, v_k=0.53,
                       use_cc=True, use_squeeze=True, use_bore_law=False,
                       N=32, k_s=KAPPA_G, D_s=D_G):
    Tm_P = TM0 - (p_Pa / P_CC if use_cc else 0.0)
    T0_eff = min(T0_K, Tm_P - 1e-6)
    Pe_ice = (R_p * v / D_ICE) if geom == "A" else 0.0
    Pe_s = (R_p * v / D_s) if geom == "B" else 0.0
    u, c, du, K_ice = build_disk_kernel(N, Pe_ice)
    _, _, _, K_s = build_disk_kernel(N, Pe_s)
    A_ice = (KAPPA_ICE / R_p) * np.linalg.inv(K_ice)
    A_s = (k_s / R_p) * np.linalg.inv(K_s)
    A_tot = A_ice + A_s
    w_area = (2.0 * c * du) / math.pi
    w_area /= np.sum(w_area)
    dx_m = du * R_p
    v_adv = 0.5 * v
    Ad = np.diag(A_tot)

    def sigma_sub(Tv):
        if Tv >= Tm_P:
            return 0.0
        if use_bore_law:
            base = max((Tm_P - Tv) / TM_MLIP, 0.0)
            return 391.40e6 * (base ** 0.6104) * (1.0 - (1.0 - 59.4 / 391.40) * math.exp(-v / 0.5333))
        # Note: [1 - (1 - phi_0) * exp(-v / v_k)] is an added empirical low-speed crossover factor
        # NOT derived from Theorem 1; setting phi_0 = 1.0 recovers pure Theorem 1 (no speed factor).
        return S_WF * f_wf(Tv, Tm_P, DHM_REAL) * (1.0 - (1.0 - phi_0) * math.exp(-v / v_k))

    def h_nano(Tv):
        dT = max(Tm_P - Tv, 0.05)
        he = 0.6e-9 + 0.15e-9 * max(math.log(20.0 / dT), 0.0)
        ss = S_WF * f_wf(Tv, Tm_P, DHM_REAL)
        if ss > 1e4:
            t0 = TAU0_OVER_T * Tv
            gd = (t0 / eta0_real(Tv)) * math.sinh(min(ss / t0, 40.0))
            dh = min(v / max(gd, 1.0), 20e-9)
        else:
            dh = 20e-9
        return he + dh

    T = np.full(N, T0_eff)
    h = np.full(N, h_nano(T0_eff))
    melted = np.zeros(N, dtype=bool)

    for it in range(250):
        To, ho, mo = T.copy(), h.copy(), melted.copy()
        for i in range(N):
            hp = h[i - 1] if i > 0 else h_nano(T[0])
            if melted[i]:
                T[i] = Tm_P
                continue
            off = np.dot(A_tot[i], T - T0_eff) - Ad[i] * (T[i] - T0_eff)

            def ri(Ti):
                hi = h_nano(Ti)
                if i > 0 and melted[i - 1]:
                    hi = max(hi, hp)
                sg = max(sigma_sub(Ti), tau_hyd(hi, v, Ti))
                dh_dx = (hi - hp) / dx_m if i > 0 else 0.0
                h_sq = (2.0 * p_Pa * hi ** 3) / (3.0 * eta0_real(Ti) * R_p ** 2) if use_squeeze else 0.0
                ql = RHO_W * L_F * (v_adv * dh_dx + h_sq)
                return Ad[i] * (Ti - T0_eff) + off + ql - sg * v

            if ri(Tm_P - 1e-8) <= 0.0:
                T[i] = Tm_P; melted[i] = True
            elif ri(T0_eff) >= 0.0:
                T[i] = T0_eff
            else:
                T[i] = brentq(ri, T0_eff, Tm_P - 1e-8, xtol=1e-11)

        qc = A_tot @ (T - T0_eff)
        sig_arr = np.empty(N)
        ql_arr = np.empty(N)
        for i in range(N):
            hp = h[i - 1] if i > 0 else h_nano(T[0])
            if not melted[i]:
                hi = h_nano(T[i])
                if i > 0 and melted[i - 1]:
                    hi = max(hi, hp)
                h[i] = hi
                sig_arr[i] = max(sigma_sub(T[i]), tau_hyd(hi, v, T[i]))
                dh_dx = (hi - hp) / dx_m if i > 0 else 0.0
                h_sq = (2.0 * p_Pa * hi ** 3) / (3.0 * eta0_real(T[i]) * R_p ** 2) if use_squeeze else 0.0
                ql_arr[i] = RHO_W * L_F * (v_adv * dh_dx + h_sq)
            else:
                eta_m_eff = eta0_real(Tm_P)

                def Fs(hi):
                    dh_dx = (hi - hp) / dx_m if i > 0 else hi / dx_m
                    h_sq = (2.0 * p_Pa * hi ** 3) / (3.0 * eta_m_eff * R_p ** 2) if use_squeeze else 0.0
                    return RHO_W * L_F * (v_adv * dh_dx + h_sq) + qc[i] - tau_hyd(hi, v, Tm_P) * v

                if Fs(0.5e-9) > 0.0:
                    melted[i] = False; T[i] = Tm_P - 1e-3; h[i] = h_nano(T[i])
                    sig_arr[i] = max(sigma_sub(T[i]), tau_hyd(h[i], v, T[i])); ql_arr[i] = 0.0
                else:
                    hhi = max(hp * 2.0, 1e-6)
                    while Fs(hhi) < 0.0:
                        hhi *= 2.0
                    hi = brentq(Fs, 0.5e-9, hhi, xtol=1e-15, rtol=1e-13)
                    h[i] = hi
                    sig_arr[i] = tau_hyd(hi, v, Tm_P)
                    dh_dx = (hi - hp) / dx_m if i > 0 else hi / dx_m
                    h_sq = (2.0 * p_Pa * hi ** 3) / (3.0 * eta_m_eff * R_p ** 2) if use_squeeze else 0.0
                    ql_arr[i] = RHO_W * L_F * (v_adv * dh_dx + h_sq)

        if it > 3 and np.array_equal(melted, mo) and np.max(np.abs(T - To)) < 1e-10 and np.max(np.abs(h - ho) / np.maximum(h, 1e-12)) < 1e-10:
            break

    qc = A_tot @ (T - T0_eff)
    qs = A_s @ (T - T0_eff)
    P_mech = float(np.dot(w_area, sig_arr * v))
    P_cond = float(np.dot(w_area, qc))
    P_lat = float(np.dot(w_area, ql_arr))
    rel_err = abs(P_mech - (P_cond + P_lat)) / max(P_mech, 1e-12)
    pt_err = float(np.max(np.abs(sig_arr * v - (qc + ql_arr))) / max(np.max(sig_arr * v), 1e-12))
    sig_avg = float(np.dot(w_area, sig_arr))
    return dict(mu=sig_avg / p_Pa, f_melt=float(np.dot(w_area, melted.astype(float))),
                T_avg=float(np.dot(w_area, T)), T_max=float(np.max(T)),
                h_exit=float(h[-1]), P_lat_frac=P_lat / max(P_mech, 1e-12),
                s_eff=float(np.dot(w_area, qs)) / max(P_cond, 1e-12),
                rel_err=rel_err, pt_err=pt_err)


def fit_and_eval_bore_lumped():
    """Reproduce Bore et al. (PRL 2026) exact lumped model directly from embedded MLIP data."""
    prod = [x for x in MLIP_MD if abs(x[3] - 10.0) < 0.5 and x[1] < TM_MLIP]
    v_md = np.array([x[2] for x in prod])
    T_md = np.array([x[1] for x in prod])
    s_md = np.array([x[5] for x in prod])
    sig_c = 59.4

    def fmod(x, sk, vk, beta):
        base_t = np.clip(1.0 - x[1] / TM_MLIP, 1e-12, None)
        return sk * np.power(base_t, beta) * (1.0 - (1.0 - sig_c / sk) * np.exp(-x[0] / vk))

    sk, vk, beta = curve_fit(fmod, np.vstack([v_md, T_md]), s_md, p0=(400.0, 5.0, 0.67), maxfev=20000)[0]

    def eval_mu(T0_C, v_i, sc_use=sig_c):
        T0 = T0_C + TM_MLIP
        R_p = 0.5e-3
        a_sub = KAPPA_ICE / R_p
        a_g = (KAPPA_G / R_p) * math.sqrt(1.0 + (math.pi / 8.0) * R_p * v_i / D_G)
        s_part = a_g / (a_g + a_sub)

        def sf(Tv):
            return sk * (max(1.0 - Tv / TM_MLIP, 1e-12) ** beta) * (1.0 - (1.0 - sc_use / sk) * math.exp(-v_i / vk))

        Tc = brentq(lambda Tv: Tv - T0 - (s_part * v_i / a_g) * 1e6 * sf(Tv), T0, TM_MLIP - 1e-8)
        return sf(Tc) / 35.0

    yp_full = [eval_mu(T_C, v_i, sig_c) for _, T_C, v_i, _ in EXP_FRICTION]
    yp_nov = [eval_mu(T_C, v_i, sk) for _, T_C, v_i, _ in EXP_FRICTION]
    return (float(sk), float(vk), float(beta), sig_c), yp_full, yp_nov


def run_part2(S_WF_MLIP):
    print("\n" + "=" * 78)
    print("PART II: FIRST-LAW AMORPHIZATION CEILING, 3D STEFAN PDE, ABLATION & BORE AUDIT")
    print("=" * 78)

    # 2.1 Exact First-Law Thermodynamic Ceiling vs Issue #9826 Comment #4
    alpha_am = 0.35e-10
    v_FL = RHO_W * L_F * alpha_am / (2.0 * ETA_M)
    print(f"[2.1] Exact First-Law critical speed for kinematic amorphization: v_FL = rho_w*L_f*alpha_am/(2*eta_m) = {v_FL:.3f} m/s")
    for T_C, v_9826, rev_pct in [(-10.0, 15.852, 19), (-4.0, 6.188, 50), (-2.0, 1.890, 160)]:
        print(f"  Issue #9826 minimum at {T_C:+.0f}C (v={v_9826:.3f} m/s): analytic v_FL/v = {100*v_FL/v_9826:.1f}% (Reviewer Comment #4: ~{rev_pct}%)")
    assert abs(v_FL - 3.259) < 0.02

    # 2.2 Exact 3D Moving-Disk Thermal Kernel Verification
    u40, c40, du40, K0 = build_disk_kernel(40, 0.0)
    _, _, _, K1000 = build_disk_kernel(40, 1000.0)
    w40 = (2.0 * c40 * du40) / math.pi
    w40 /= np.sum(w40)
    T_avg_0 = float(np.dot(w40, K0 @ np.ones(40)))
    exact_0 = 8.0 / (3.0 * math.pi)
    iv, _ = quad(lambda y: (1.0 - y ** 2) ** 0.75, 0.0, 1.0)
    C_hi = (16.0 * math.sqrt(2.0) / (3.0 * math.pi ** 1.5)) * iv
    T_avg_1000 = float(np.dot(w40, K1000 @ np.ones(40)))
    bore_hi = math.sqrt(8.0 / math.pi)
    print(f"\n[2.2] Exact 3D moving-disk kernel verification (N=40):")
    print(f"  Pe=0:    computed={T_avg_0:.6f} vs exact 8/(3pi)={exact_0:.6f} (err={100*abs(T_avg_0-exact_0)/exact_0:.3f}%)")
    print(f"  Pe=1000: computed={T_avg_1000:.6f} vs exact C_hi/sqrt(1000)={C_hi/math.sqrt(1000):.6f} (err={100*abs(T_avg_1000-C_hi/math.sqrt(1000))/(C_hi/math.sqrt(1000)):.3f}%)")
    print(f"  Peak-vs-mean factor in Bore's lumped formula: sqrt(8/pi)/C_hi = {bore_hi/C_hi:.4f} (exact disk mean is {100*C_hi/bore_hi:.2f}% of trailing-edge peak)")
    assert abs(T_avg_0 - exact_0) / exact_0 < 2e-3 and abs(T_avg_1000 - C_hi / math.sqrt(1000)) / (C_hi / math.sqrt(1000)) < 2e-3

    # 2.3 Mesh Convergence & Pointwise First-Law Energy Conservation Audit
    print("\n[2.3] Mesh convergence (N=24, 40, 64) & pointwise First-Law conservation audit:")
    for T_C, vc in [(-10.0, 0.5), (-10.0, 3.5), (-10.0, 25.0), (-4.0, 1.0), (-4.0, 5.0), (-4.0, 50.0)]:
        o24 = solve_3d_patch_pde(TM0 + T_C, vc, S_WF=S_WF_MLIP * 1e6, N=24)
        o40 = solve_3d_patch_pde(TM0 + T_C, vc, S_WF=S_WF_MLIP * 1e6, N=40)
        o64 = solve_3d_patch_pde(TM0 + T_C, vc, S_WF=S_WF_MLIP * 1e6, N=64)
        d4064 = 100.0 * abs(o40["mu"] - o64["mu"]) / o64["mu"]
        print(f"  T={T_C:+4.0f}C v={vc:4.1f}: mu(24/40/64)={o24['mu']:.5f}/{o40['mu']:.5f}/{o64['mu']:.5f} "
              f"(diff40-64={d4064:.2f}%) | f_melt={o40['f_melt']:.3f} | global_err={o40['rel_err']:.2e} | ptwise={o40['pt_err']:.2e}")
        assert o40["rel_err"] < 1e-8 and o40["pt_err"] < 1e-8 and d4064 < 0.6

    # 2.4 Partial-Patch Melting Sweep & True First-Law Friction Minima
    print("\n[2.4] Partial-patch melting sweep & First-Law friction minima (Geom B, p=35 MPa, with CC, R_p=0.5 mm, N=40):")
    for T_C in (-10.0, -4.0):
        vs_sw = [0.01, 0.1, 0.5, 1.0, 2.0, 3.5, 5.0, 7.0, 10.0, 20.0, 27.0, 30.0, 50.0, 100.0]
        print(f"  T0={T_C:+.0f}C (Tm(p)={-35e6/P_CC:.2f}C):")
        best_mu, best_v, v_trail = 1e9, 0.0, None
        for vc in vs_sw:
            o = solve_3d_patch_pde(TM0 + T_C, vc, S_WF=S_WF_MLIP * 1e6, use_cc=True, N=40)
            if v_trail is None and o["f_melt"] > 0.0:
                v_trail = vc
            if o["mu"] < best_mu:
                best_mu, best_v = o["mu"], vc
            if vc in (0.1, 1.0, 2.0, 3.5, 5.0, 10.0, 27.0, 100.0):
                print(f"    v={vc:5.1f} m/s: mu={o['mu']:.5f}, f_melt={o['f_melt']:.3f}, h_exit={o['h_exit']*1e9:6.1f} nm, P_lat/P={100*o['P_lat_frac']:5.2f}%, err={o['rel_err']:.1e}")
        res_m = minimize(lambda lv: solve_3d_patch_pde(TM0 + T_C, math.exp(lv[0]), S_WF=S_WF_MLIP * 1e6, use_cc=True, N=40)["mu"],
                         [math.log(best_v)], method="Nelder-Mead", options={"xatol": 1e-3, "fatol": 1e-6})
        v_min = math.exp(float(res_m.x[0]))
        o_min = solve_3d_patch_pde(TM0 + T_C, v_min, S_WF=S_WF_MLIP * 1e6, use_cc=True, N=40)
        print(f"    -> Smooth interior minimum: v_min={v_min:.2f} m/s, mu_min={o_min['mu']:.5f}, f_melt={o_min['f_melt']:.3f}, P_lat/P={100*o_min['P_lat_frac']:.1f}% (v_trail <= {v_trail} m/s)")
        assert o_min["f_melt"] > 0.95 and o_min["P_lat_frac"] > 0.30

    # 2.5 Anchor phi_0 on 28 low-v Miyashita pts, side-by-side Bore benchmark & pure-Theorem-1 (phi_0=1) ablation
    train28 = [x for x in EXP_FRICTION if x[0] == "Miyashita" and x[2] <= 0.004]
    assert len(train28) == 28
    y_tr = np.array([math.log10(x[3]) for x in train28])
    res_phi = minimize(
        lambda a: float(np.sum((np.array([math.log10(solve_3d_patch_pde(TM0 + x[1], x[2], p_Pa=35e6, R_p=0.5e-3,
                                                                        S_WF=S_WF_MLIP * 1e6, phi_0=a[0], use_cc=False, N=20)["mu"])
                                          for x in train28]) - y_tr) ** 2)),
        [0.144], bounds=[(0.05, 0.4)], method="L-BFGS-B",
    )
    phi0 = float(res_phi.x[0])

    bore_params, yp_bore, yp_bore_nov = fit_and_eval_bore_lumped()
    y_all = [x[3] for x in EXP_FRICTION]
    iv55 = [i for i, x in enumerate(EXP_FRICTION) if x[0] != "Miyashita" and x[2] >= 5e-3]
    it28 = [i for i, x in enumerate(EXP_FRICTION) if x[0] == "Miyashita" and x[2] < 5e-3]
    ic33 = [i for i in range(len(EXP_FRICTION)) if i not in iv55]
    im80 = [i for i, x in enumerate(EXP_FRICTION) if x[0] != "Canale_SiO2_ice"]
    iv48 = [i for i, x in enumerate(EXP_FRICTION) if x[0] not in ("Miyashita", "Canale_SiO2_ice")]
    assert len(iv55) == 55 and len(it28) == 28 and len(ic33) == 33 and len(im80) == 80 and len(iv48) == 48

    print(f"\n[2.5] Side-by-side 88-point benchmark vs Bore et al. (PRL 2026) & PURE Theorem 1 (phi_0=1) ablation:")
    print(f"  Added empirical low-v factor (NOT part of Theorem 1): phi_0={phi0:.4f} (28 Miyashita pts), v_k=0.53 m/s (Bore)")
    print(f"  Bore et al. exact lumped fit: sigma_k={bore_params[0]:.2f} MPa, v_k={bore_params[1]:.4f} m/s, beta={bore_params[2]:.4f}, sigma_c={bore_params[3]:.1f} MPa")
    print(f"  {'Model Configuration':58s} | all88  | val55  | tr28   | nv33   | mac80  | val48  | 1stLaw")

    def _scores(yp):
        return (
            r2_log10(y_all, yp),
            r2_log10([y_all[i] for i in iv55], [yp[i] for i in iv55]),
            r2_log10([y_all[i] for i in it28], [yp[i] for i in it28]),
            r2_log10([y_all[i] for i in ic33], [yp[i] for i in ic33]),
            r2_log10([y_all[i] for i in im80], [yp[i] for i in im80]),
            r2_log10([y_all[i] for i in iv48], [yp[i] for i in iv48]),
        )

    sc_b = _scores(yp_bore)
    sc_bn = _scores(yp_bore_nov)
    print(f"  {'Bore et al. (PRL 2026) lumped (w/ emp v-factor)':58s} | {sc_b[0]:+.4f} | {sc_b[1]:+.4f} | {sc_b[2]:+.4f} | {sc_b[3]:+.4f} | {sc_b[4]:+.4f} | {sc_b[5]:+.4f} | no-LH")
    print(f"  {'Bore et al. ABLATION (no v-factor: sigma_c=sigma_k)':58s} | {sc_bn[0]:+.4f} | {sc_bn[1]:+.4f} | {sc_bn[2]:+.4f} | {sc_bn[3]:+.4f} | {sc_bn[4]:+.4f} | {sc_bn[5]:+.4f} | no-LH")

    configs = [
        ("Preferred: WF+3D-PDE (p=min(35,Ph_Lief), CC, R=0.50mm)", True, False, "lief_cap", 0.50e-3, phi0),
        ("Preferred ABLATION: pure Thm 1 (phi0=1, NO v-factor)", True, False, "lief_cap", 0.50e-3, 1.0),
        ("Preferred UNCAPPED: WF+3D-PDE (p=Ph_Lief, CC, R=0.50mm)", True, False, "lief_uncap", 0.50e-3, phi0),
        ("Best-listed: WF+3D-PDE (p=35MPa, noCC, R=0.80mm, +phi0)", False, False, "35", 0.80e-3, phi0),
        ("Best-listed ABLATION: pure Thm 1 (phi0=1, NO v-factor)", False, False, "35", 0.80e-3, 1.0),
        ("Fixed-35: WF+3D-PDE (p=35MPa, noCC, R=0.50mm, +phi0)", False, False, "35", 0.50e-3, phi0),
        ("Fixed-35 ABLATION: pure Thm 1 (phi0=1, NO v-factor)", False, False, "35", 0.50e-3, 1.0),
        ("Bore sub-law + 3D-PDE (p=35MPa, noCC, R=0.50mm)", False, True, "35", 0.50e-3, phi0),
        ("Const-35 CC: WF+3D-PDE (p=35MPa, CC, R=0.50mm, +phi0)", True, False, "35", 0.50e-3, phi0),
    ]
    saved_preds = {"Bore_exact": yp_bore}
    metrics = {}
    for label, use_cc, use_bore, p_mode, R_p, phi_u in configs:
        yp = []
        max_e = 0.0
        for ds, T_C, v, mu_e in EXP_FRICTION:
            if p_mode == "35":
                p_u = 35e6
            elif p_mode == "lief_cap":
                p_u = min(35e6, (-1.01 * T_C + 19.2) * 1e6, 0.9 * P_CC * max(-T_C, 0.1))
            else:
                p_u = min((-1.01 * T_C + 19.2) * 1e6, 0.9 * P_CC * max(-T_C, 0.1))
            o = solve_3d_patch_pde(TM0 + T_C, v, p_Pa=p_u, R_p=R_p, geom="B",
                                   S_WF=S_WF_MLIP * 1e6, phi_0=phi_u, use_cc=use_cc, use_bore_law=use_bore, N=28)
            yp.append(o["mu"]); max_e = max(max_e, o["rel_err"])
        sc = _scores(yp)
        metrics[label] = sc
        if label.startswith("Preferred:") or label.startswith("Best-listed:"):
            saved_preds[label] = yp
        print(f"  {label:58s} | {sc[0]:+.4f} | {sc[1]:+.4f} | {sc[2]:+.4f} | {sc[3]:+.4f} | {sc[4]:+.4f} | {sc[5]:+.4f} | {max_e:.1e}")

    # Per-dataset breakdown of val55 gap vs Bore et al.
    print("\n  Per-dataset log10 SS_res breakdown (explaining held-out val55 gap vs Bore et al.):")
    y_arr = np.array(y_all)
    for mname in ("Bore_exact", "Preferred: WF+3D-PDE (p=min(35,Ph_Lief), CC, R=0.50mm)", "Best-listed: WF+3D-PDE (p=35MPa, noCC, R=0.80mm, +phi0)"):
        yp_arr = np.array(saved_preds[mname])
        parts = []
        for ds in ("Miyashita", "Akkok", "Penner", "Nyberg", "Canale_SiO2_ice"):
            idx = [i for i, x in enumerate(EXP_FRICTION) if x[0] == ds]
            dlog = np.log10(yp_arr[idx]) - np.log10(y_arr[idx])
            parts.append(f"{ds[:6]}={float(np.sum(dlog**2)):.3f}")
        print(f"    {mname[:54]:54s}: SS_res(" + ", ".join(parts) + ")")

    # Automated assertions matching reviewer checks
    sc_pref = metrics["Preferred: WF+3D-PDE (p=min(35,Ph_Lief), CC, R=0.50mm)"]
    sc_pref_abl = metrics["Preferred ABLATION: pure Thm 1 (phi0=1, NO v-factor)"]
    sc_best = metrics["Best-listed: WF+3D-PDE (p=35MPa, noCC, R=0.80mm, +phi0)"]
    assert abs(sc_b[0] - 0.9384) < 0.002 and abs(sc_b[1] - 0.8827) < 0.002
    assert abs(sc_pref[0] - 0.9383) < 0.002 and abs(sc_pref[1] - 0.8454) < 0.002
    assert abs(sc_best[1] - 0.8625) < 0.002
    assert abs(sc_pref_abl[0] - 0.2425) < 0.005 and sc_pref_abl[2] < -7.0
    assert sc_pref[1] < sc_b[1] and sc_best[1] < sc_b[1]

    # 2.6 Geometry A vs Geometry B Slider Thermal Conductivity Sweep (T0=-10 C, with CC, N=28)
    print("\n[2.6] Geometry A vs Geometry B Slider Conductivity Sweep (T0=-10 C, p=35 MPa, with CC, R_p=0.5 mm):")
    mats = [("PTFE", 0.25, 2200.0, 1000.0), ("Glass", 1.14, 2230.0, 800.0),
            ("Granite", 3.20, 2700.0, 800.0), ("Steel", 15.0, 7900.0, 500.0), ("Copper", 400.0, 8960.0, 385.0)]
    for geom in ("A", "B"):
        print(f"  Geometry {geom}:")
        for mname, ks, rhos, cps in mats:
            Ds = ks / (rhos * cps)
            o01 = solve_3d_patch_pde(TM0 - 10.0, 0.1, S_WF=S_WF_MLIP * 1e6, phi_0=phi0, geom=geom, k_s=ks, D_s=Ds, N=28)
            o1 = solve_3d_patch_pde(TM0 - 10.0, 1.0, S_WF=S_WF_MLIP * 1e6, phi_0=phi0, geom=geom, k_s=ks, D_s=Ds, N=28)
            o5 = solve_3d_patch_pde(TM0 - 10.0, 5.0, S_WF=S_WF_MLIP * 1e6, phi_0=phi0, geom=geom, k_s=ks, D_s=Ds, N=28)
            o20 = solve_3d_patch_pde(TM0 - 10.0, 20.0, S_WF=S_WF_MLIP * 1e6, phi_0=phi0, geom=geom, k_s=ks, D_s=Ds, N=28)
            print(f"    {mname:8s} (k={ks:6.2f}): mu(0.1/1/5/20) = {o01['mu']:.4f} / {o1['mu']:.4f} / {o5['mu']:.4f} / {o20['mu']:.4f} | s_eff(1m/s)={o1['s_eff']:.3f}")


# ============================================================================
# SECTION 3: PART III — CANALE ET AL. (PRX 2019) VISCOELASTIC SLURRY PARADOX
# ============================================================================
def run_part3():
    print("\n" + "=" * 78)
    print("PART III: RESOLUTION OF THE CANALE ET AL. (PRX 2019) NANORHEOLOGY PARADOX")
    print("=" * 78)
    R = 1.5e-3; L = 4.5e-3; f_T = 560.0; t_dwell = 20.0
    k_ice = 2.2; k_boros = 1.14
    a_p35 = math.sqrt(L / (math.pi * 35e6))
    a_p12 = math.sqrt(L / (math.pi * 12e6))
    N_pass = 2.0 * f_T * t_dwell
    L_bore_implied = math.pi * (0.5e-3) ** 2 * 35e6
    print(f"[3.1] Contact-scale & load audit on Canale et al. (PRX 2019): R=1.5 mm, L=4.5 mN, N_pass={N_pass:.0f}")
    print(f"  True contact radius: a_p(35 MPa)={a_p35*1e6:.2f} um, a_p(12 MPa)={a_p12*1e6:.2f} um")
    print(f"  Bore et al. assumed R_p=500 um at 35 MPa -> implied load L_Bore={L_bore_implied:.2f} N ({L_bore_implied/L:.0f}x Canale's load!)")

    canale = [x for x in EXP_FRICTION if x[0] == "Canale_SiO2_ice"]
    Us = np.array([x[2] for x in canale])
    mus = np.array([x[3] for x in canale])
    dT_max_35 = np.max(mus * L * Us / (4.0 * (k_ice + k_boros) * a_p35))
    dT_max_12 = np.max(mus * L * Us / (4.0 * (k_ice + k_boros) * a_p12))
    dT_uf_ctr_35 = (4.0 / math.pi) * dT_max_35
    Pe_35 = (a_p35 * Us.min() / D_ICE, a_p35 * Us.max() / D_ICE)
    Pe_12 = (a_p12 * Us.min() / D_ICE, a_p12 * Us.max() / D_ICE)
    U_hi, mu_hi = Us[-1], mus[-1]
    q_hi = mu_hi * 35e6 * U_hi
    alpha_bore = (2.2 / 0.5e-3) + (3.2 / 0.5e-3) * math.sqrt(1.0 + math.pi / 8.0 * 0.5e-3 * U_hi / D_G)
    dT_bore = q_hi / alpha_bore
    p7 = np.polyfit(np.log(Us[1:]), np.log(mus[1:]), 1)[0]
    a_T_min, a_T_max = Us[0] / (2.0 * math.pi * f_T), Us[-1] / (2.0 * math.pi * f_T)
    print(f"  Peclet number Pe_ice = a_p*U/D_ice: [{Pe_35[0]:.3f}, {Pe_35[1]:.2f}] (35 MPa), [{Pe_12[0]:.3f}, {Pe_12[1]:.2f}] (12 MPa)")
    print(f"  Actual max frictional heating across all 8 Canale (-5 C) points: dT_iso <= {dT_max_35:.3f} K (35 MPa; uf ctr {dT_uf_ctr_35:.3f} K) / {dT_max_12:.3f} K (12 MPa)")
    print(f"  Bore's assumed heating at U={U_hi:.4f} m/s: dT_Bore = {dT_bore:.2f} K ({dT_bore/dT_max_35:.1f}x overestimate vs isothermal!)")
    print(f"  Reciprocating stroke-to-contact ratio: Lambda_rec = a_T/a_p(12MPa) in [{a_T_min/a_p12:.2f}, {a_T_max/a_p12:.2f}], N_pass = {N_pass:.0f}")
    a_p_lief = math.sqrt(2.0 / (math.pi * 24.25e6))
    print(f"  Liefferink (2021 Sec. IV) oscillating control: Lambda_rec = {100e-6/a_p_lief:.2f}, N_pass = {2*20*120}")
    print(f"  Exponent mismatch: measured mu ~ U^({p7:+.3f}) (7 pts, v>=7.5 mm/s) vs Newtonian sphere/patch drag F_lub ~ eta_R(U)*U ~ U^(+0.500)")

    r_w = math.sqrt(2.0 * R * 3.0e-6)
    h0 = 350e-9
    X_w = r_w ** 2 / (2.0 * R * h0)
    # Exact finite-meniscus Reynolds squeeze-film impedance with p(r_w)=0: Z''_N(r_w)/Z''_N(inf) = (X_w/(1+X_w))^2
    Z_ratio = (X_w / (1.0 + X_w)) ** 2
    Z_num, _ = quad(lambda r: 2.0 * math.pi * r * 3.0 * R * (1.0 / (h0 + r ** 2 / (2.0 * R)) ** 2 - 1.0 / (h0 + r_w ** 2 / (2.0 * R)) ** 2), 0.0, r_w)
    Z_ratio_num = Z_num / (6.0 * math.pi * R ** 2 / h0)
    assert abs(Z_ratio - Z_ratio_num) < 1e-10
    F_geom_ana = 2.0 * math.pi * R * math.log(1.0 + X_w)
    F_geom_num, _ = quad(lambda r: 2.0 * math.pi * r / (h0 + r ** 2 / (2.0 * R)), 0.0, r_w)
    assert abs(F_geom_ana - F_geom_num) / F_geom_num < 1e-10
    F_lub_26 = 26e-3 * U_hi * F_geom_ana * 1e3  # mN at -5 C bare eta_R=26 mPa s
    F_lub_80 = 80e-3 * U_hi * F_geom_ana * 1e3  # mN at max eta_R=80 mPa s
    F_T_hi = mu_hi * L * 1e3  # mN
    print(f"  Finite meniscus (r_w={r_w*1e6:.1f} um, h0=350 nm, X_w={X_w:.2f}): normal Reynolds Z''_N retains {100*Z_ratio:.1f}% (quad={100*Z_ratio_num:.1f}%) of infinite-sphere formula,")
    print(f"  while truncated lateral viscous drag 2*pi*eta_R*R*U*ln(1+X_w) = {F_lub_26:.3f} mN (eta_R=26 mPa s) to {F_lub_80:.3f} mN (80 mPa s) << F_T={F_T_hi:.3f} mN and scales as U^(+0.5)!")

    print("\n[3.2] Krieger-Dougherty / BGP suspension inversion of Canale Fig. 4C (U=2.8 cm/s, phi_m=0.64):")
    phi_m = 0.64
    for T_C, eb, es in [(-14.0, 5.0, 5.0), (-9.0, 15.0, 7.0), (-5.0, 26.0, 10.0), (-1.5, 45.0, 15.0), (-0.3, 65.0, 22.0)]:
        ew = eta0_real(TM0 + T_C) * 1e3
        pb = phi_m * (1.0 - math.sqrt(ew / eb))
        ps = phi_m * (1.0 - math.sqrt(ew / es))
        print(f"  T={T_C:+5.1f}C: eta_w={ew:.2f} mPa s | bare eta_R~{eb:4.1f} -> phi/phi_m={pb/phi_m:.2f} | silanized eta_R~{es:4.1f} -> phi/phi_m={ps/phi_m:.2f}")
    assert dT_max_35 < 0.2 and dT_bore / dT_max_35 > 25.0 and p7 < -0.4


def main():
    t0 = time.time()
    S_WF_MLIP = run_part1()
    run_part2(S_WF_MLIP)
    run_part3()
    print("\n" + "=" * 78)
    print(f"ALL VERIFICATION CHECKS AND ASSERTIONS PASSED in {time.time() - t0:.2f} s.")
    print("=" * 78)


if __name__ == "__main__":
    main()
