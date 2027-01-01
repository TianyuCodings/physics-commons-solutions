#!/usr/bin/env python3
"""
Standalone verification script for Physics Commons PC-006186 (PC-6186):
Beta-decay half-lives of neutron-rich A = 273-277 actinides and transactinides
in r-process kilonova spontaneous-fission heating.

Uses ONLY Python standard library, numpy, and scipy (no network, no external files).
Reproduces every numerical result, table entry, analytical identity, forensic check,
low-Q extrapolation test, snapshot-time sensitivity sweep, and assertion in SOLUTION.md
and CHANGES.md.
"""

import math
import sys
import numpy as np
from scipy.special import loggamma
from scipy.integrate import quad, solve_ivp, trapezoid
from scipy.interpolate import interp1d
from scipy.linalg import expm
from scipy.optimize import brentq

# ============================================================================
# PHYSICAL CONSTANTS
# ============================================================================
ALPHA = 1.0 / 137.035999084
M_E_MEV = 0.51099895
HBAR_C = 197.3269804          # MeV fm
LAMBDA_C = HBAR_C / M_E_MEV   # 386.159268 fm
M_SUN = 1.98847e33            # g
N_A = 6.02214076e23           # mol^-1
MEV_TO_ERG = 1.602176634e-6   # erg / MeV
LN2 = math.log(2.0)

# ============================================================================
# EMBEDDED PRIMARY-SOURCE DATA (DIRECTLY VERIFIED FROM DOWNLOADED TABLES)
# ============================================================================

# 1. All 78 even-Z, odd-N transactinide (Z=96..108, 0.3 <= Q_beta <= 4.0 MeV)
#    beta-decay points from DD-PC1, DD-PCX (Ravlic, Saito & Nazarewicz 2025,
#    arXiv:2511.02999, GitHub beta_decay_RSN_2025) and SkO' (Ney et al. 2020,
#    Phys. Rev. C 102, 034326, arXiv:2005.12883 ancillary table).
#    Columns: (model, Z, N, Q_beta_MeV, T12_s).
#    NOTE: min Q_beta = 1.3196 MeV (PC1, Z=108, N=185); zero e-o points exist below 1.3196 MeV.
CAL_PTS_78 = [
    ['PC1', 96, 157, 2.1905, 321.844], ['PC1', 96, 159, 2.568, 133.495], ['PC1', 96, 161, 3.1332, 73.3858], ['PC1', 96, 163, 3.8975, 17.8251],
    ['PC1', 98, 163, 3.0264, 680.113], ['PC1', 98, 165, 3.3351, 383.22], ['PC1', 98, 167, 3.4582, 46.4121], ['PC1', 98, 169, 3.5957, 96.051], ['PC1', 98, 171, 3.5743, 34.472],
    ['PC1', 100, 169, 2.7438, 110.191], ['PC1', 100, 171, 2.5217, 383.561], ['PC1', 100, 173, 3.0867, 65.9833], ['PC1', 100, 175, 3.551, 31.1824], ['PC1', 100, 177, 3.9889, 15.7894],
    ['PC1', 102, 173, 1.853, 12520.9], ['PC1', 102, 175, 2.7917, 216.272], ['PC1', 102, 177, 2.9868, 95.5855], ['PC1', 102, 179, 3.6464, 36.085],
    ['PC1', 104, 179, 2.5626, 91.6244], ['PC1', 104, 181, 3.337, 29.3078], ['PC1', 104, 183, 3.4294, 14.9655],
    ['PC1', 106, 181, 2.2885, 465.352], ['PC1', 106, 183, 2.7402, 13.4148], ['PC1', 106, 185, 3.9564, 9.12603],
    ['PC1', 108, 185, 1.3196, 64.5569], ['PC1', 108, 187, 3.3432, 23.7963], ['PC1', 108, 189, 3.7553, 10.3778],
    ['PCX', 96, 157, 2.4996, 231.766], ['PCX', 96, 159, 2.966, 155.255], ['PCX', 96, 161, 3.6466, 67.5898],
    ['PCX', 98, 163, 3.7385, 58.9059], ['PCX', 98, 165, 3.6979, 94.0568], ['PCX', 98, 167, 3.8962, 47.2314],
    ['PCX', 100, 169, 3.0624, 139.056], ['PCX', 100, 171, 3.3849, 230.348], ['PCX', 100, 173, 3.5073, 55.5532], ['PCX', 100, 175, 3.9577, 28.6947],
    ['PCX', 102, 173, 2.4237, 326.958], ['PCX', 102, 175, 2.9075, 142.059], ['PCX', 102, 177, 3.552, 73.9357], ['PCX', 102, 179, 3.9887, 35.2006],
    ['PCX', 104, 179, 2.9938, 102.43], ['PCX', 104, 181, 3.5726, 59.1421], ['PCX', 104, 183, 3.9281, 57.0012],
    ['PCX', 106, 181, 2.5873, 2065.02], ['PCX', 106, 183, 2.9877, 1677.71],
    ['PCX', 108, 185, 3.6336, 280.329], ['PCX', 108, 187, 3.6486, 134.214],
    ['SkO', 96, 157, 2.11755, 661.059], ['SkO', 96, 159, 2.80871, 252.094], ['SkO', 96, 161, 2.98776, 178.737], ['SkO', 96, 163, 3.87333, 36.8468],
    ['SkO', 98, 163, 2.67559, 606.313], ['SkO', 98, 165, 3.21372, 216.96], ['SkO', 98, 167, 3.61234, 121.709], ['SkO', 98, 169, 3.70504, 45.0398], ['SkO', 98, 171, 3.77718, 19.0999],
    ['SkO', 100, 169, 3.39171, 281.436], ['SkO', 100, 171, 3.75905, 40.9238], ['SkO', 100, 173, 3.14212, 42.9298], ['SkO', 100, 175, 3.39807, 23.9061], ['SkO', 100, 179, 3.89894, 8.33373], ['SkO', 100, 181, 3.96909, 8.82711],
    ['SkO', 102, 173, 2.10374, 237.987], ['SkO', 102, 175, 2.37617, 139.973], ['SkO', 102, 177, 3.05569, 86.0668], ['SkO', 102, 179, 2.95673, 44.1339], ['SkO', 102, 181, 3.01137, 70.1065],
    ['SkO', 104, 179, 2.02899, 363.949], ['SkO', 104, 181, 2.72118, 252.044], ['SkO', 104, 183, 3.65598, 422.742],
    ['SkO', 106, 181, 1.77148, 7936.63], ['SkO', 106, 183, 2.57987, 709960.0], ['SkO', 106, 185, 3.33874, 104.67],
    ['SkO', 108, 185, 2.3075, 59.8996], ['SkO', 108, 187, 3.03224, 35.599], ['SkO', 108, 189, 3.43902, 46.6569], ['SkO', 108, 191, 3.89239, 14.8773],
]

# 1b. Out-of-domain low-Q validation datasets (all directly extracted from downloaded primary files):
#     IAEA LiveChart ground-state experimental beta- decays (Z >= 88, b_beta >= 5%, exact measured T1/2):
EXP_ACT_ALL_LOWQ = [
    (88, 137, 'Ra', 0.3557, 1.2874e6), (88, 142, 'Ra', 0.6779, 5580.0),
    (89, 137, 'Ac', 1.1116, 1.2739e5), (89, 140, 'Ac', 1.1044, 3762.0),
    (90, 141, 'Th', 0.3915, 92052.0),  (90, 143, 'Th', 1.2422, 1309.8), (90, 146, 'Th', 0.9212, 2250.0),
    (91, 139, 'Pa', 0.5585, 1.9274e7), (91, 142, 'Pa', 0.5703, 2.3306e6),
    (92, 145, 'U',  0.5185, 5.8337e5), (92, 147, 'U',  1.2617, 1407.0), (92, 148, 'U',  0.3993, 50760.0), (92, 150, 'U',  1.2030, 1008.0),
    (93, 143, 'Np', 0.4766, 4.0761e13),(93, 145, 'Np', 1.2914, 1.8135e5),(93, 146, 'Np', 0.7228, 2.0356e5),
    (94, 149, 'Pu', 0.5796, 17842.0),  (94, 151, 'Pu', 1.2778, 37800.0),(94, 152, 'Pu', 0.4010, 9.3658e5),
    (95, 147, 'Am', 0.6643, 69441.0),  (95, 150, 'Am', 0.8959, 7380.0),
    (96, 153, 'Cm', 0.9044, 3849.0),   (97, 154, 'Bk', 1.0930, 3336.0), (98, 157, 'Cf', 0.7200, 5100.0),
]
EXP_ACT_ALL_CALQ = [
    (88, 139, 'Ra', 1.3279, 2532.0),   (88, 141, 'Ra', 1.8720, 240.0),  (88, 143, 'Ra', 2.4536, 103.9),
    (88, 144, 'Ra', 1.3425, 252.0),    (88, 145, 'Ra', 3.0260, 30.0),   (88, 146, 'Ra', 2.0894, 30.0),
    (89, 139, 'Ac', 2.1238, 22140.0),  (89, 141, 'Ac', 2.9759, 122.0),  (89, 142, 'Ac', 1.9470, 450.0),
    (89, 143, 'Ac', 3.7077, 119.0),    (89, 144, 'Ac', 2.5764, 143.0),
    (90, 145, 'Th', 1.7289, 432.0),    (90, 147, 'Th', 2.4275, 288.0),  (90, 148, 'Th', 1.6310, 564.0),
    (91, 141, 'Pa', 1.3371, 114050.0), (91, 143, 'Pa', 2.1939, 24120.0),(91, 144, 'Pa', 1.3701, 1464.0),
    (91, 145, 'Pa', 2.8894, 546.0),    (91, 146, 'Pa', 2.1375, 522.0),  (91, 147, 'Pa', 3.5863, 136.8), (91, 148, 'Pa', 2.7650, 6480.0),
    (93, 147, 'Np', 2.1909, 3714.0),   (93, 148, 'Np', 1.3600, 834.0),  (93, 149, 'Np', 2.7000, 132.0),
    (93, 150, 'Np', 2.0510, 111.0),    (93, 151, 'Np', 3.4340, 137.4),
    (94, 153, 'Pu', 2.0570, 196130.0), (95, 149, 'Am', 1.4273, 36360.0),(95, 151, 'Am', 2.3770, 2340.0),
    (95, 152, 'Am', 1.6200, 1380.0),   (96, 155, 'Cm', 1.4200, 1008.0), (97, 153, 'Bk', 1.7817, 11563.0), (99, 157, 'Es', 1.7000, 1524.0),
]
# SkO' (Ney et al. 2020) Z >= 96, 0.2 <= Q < 1.32 MeV (all parities; zero e-o exist below 1.32 MeV):
SKO_Z96_LOWQ = [
    (96, 156, 0.24752, 2.90307e5), (96, 158, 0.72868, 4860.15), (96, 160, 1.14696, 595.751),
    (97, 158, 1.28355, 739.848),   (98, 162, 0.55610, 37797.9), (98, 164, 1.10659, 1476.51),
    (100, 168, 0.96097, 4122.12),  (100, 172, 1.23738, 448.29), (102, 172, 0.81608, 2275.71),
    (102, 174, 0.69308, 3262.68),  (102, 176, 1.15406, 406.648),(104, 178, 0.64182, 6518.55),
    (104, 180, 1.12063, 1036.75),  (104, 182, 1.20077, 1769.02),(106, 180, 0.20159, 1.91972e6),
    (106, 182, 0.27457, 2.83804e8),(106, 184, 1.06086, 10225.4),(108, 186, 0.63001, 1788.09),
    (108, 188, 1.15360, 88.0152),  (110, 190, 0.62444, 637.743),(110, 192, 1.11481, 949.852),
    (110, 194, 1.31879, 451.403),
]
# Moller 2019 (qrpa2019.csv + frdm2012.csv) even-Z odd-N Z=90..108, low-Q vs cal-Q:
MOL19_EO_LOWQ = [
    (90, 141, 0.33, 82020.1), (90, 143, 1.09, 8911.51), (92, 145, 0.53, 3.24806e5), (92, 147, 1.08, 622.257),
    (94, 149, 0.50, 7527.11), (94, 151, 1.12, 11208.2), (96, 153, 1.05, 3040.76),   (98, 155, 0.33, 3.72468e6),
    (98, 157, 0.81, 44850.7), (98, 159, 1.27, 6703.55), (100, 161, 0.62, 1.25624e5),(102, 165, 1.18, 2427.58),
    (104, 167, 0.43, 60534.2),(104, 169, 0.86, 27573.6),(104, 171, 0.99, 14804.6),  (106, 173, 0.35, 9.60902e5),
    (106, 175, 0.99, 13309.3),(108, 177, 0.64, 69316.7),(108, 179, 1.14, 5942.77),
]
MOL19_EO_CALQ = [
    (90, 145, 1.76, 470.316), (90, 147, 2.37, 50.3601), (90, 149, 2.99, 12.3888), (90, 151, 3.61, 23.7046),
    (92, 149, 1.76, 104.672), (92, 151, 2.40, 425.367), (92, 153, 3.37, 14.2269), (94, 153, 2.18, 99.1557),
    (94, 155, 2.80, 138.212), (94, 157, 3.23, 58.953),  (94, 159, 3.58, 26.6874), (96, 155, 1.65, 5244.23),
    (96, 157, 2.12, 663.587), (96, 159, 2.62, 188.209), (96, 161, 3.02, 55.1074), (96, 163, 3.75, 22.5131),
    (98, 161, 1.84, 1027.92), (98, 163, 2.57, 292.998), (98, 165, 3.35, 24.5923), (98, 167, 3.54, 9.10049),
    (100, 163, 1.49, 3610.81),(100, 165, 2.25, 151.731),(100, 167, 2.48, 56.1267),(100, 169, 3.09, 84.9849),
    (100, 171, 3.14, 80.7493),(100, 173, 3.61, 29.72),  (102, 167, 1.54, 384.22), (102, 169, 2.00, 827.904),
    (102, 171, 2.09, 741.949),(102, 173, 2.53, 218.583),(102, 175, 3.18, 72.1323),(102, 177, 3.66, 12.7215),
    (104, 173, 1.46, 2434.47),(104, 175, 2.13, 611.847),(104, 177, 2.84, 35.6825),(104, 179, 3.26, 42.4497),
    (104, 181, 3.62, 50.7668),(106, 177, 1.94, 832.882),(106, 179, 2.19, 360.393),(106, 181, 2.63, 221.124),
    (106, 183, 3.13, 97.9192),(108, 181, 1.58, 1773.29),(108, 183, 2.19, 455.711),(108, 185, 3.74, 30.0722),
    (108, 187, 3.94, 22.8448),
]

# 2. 14 explicit odd-A nuclear mass models (BMEX massexplorer/bmex-db, WS4 imqmd.com,
#    HFB26 & FRDM95 NSEoS): (Qb_273Rf, Qa_273Rf, Qb_275Rf, Qa_275Rf, Qb_271Rf) [MeV]
MASS_MODELS_14 = {
    "SKMS":   (-0.0187, 7.8927, +0.1908, 7.2917, -0.4250),
    "HFB24":  (+0.3400, 6.8951, +0.9400, 6.7151, +0.1600),
    "D1M":    (+0.4814, 7.3724, +0.5281, 6.5944, +0.3103),
    "HFB26":  (+0.5400, 6.9351, +0.7900, 6.7551, +0.3500),
    "UNEDF2": (+0.7219, 6.7153, +0.6137, 6.0944, +0.8113),
    "SV":     (+0.7985, 7.1907, +1.0617, 6.6470, +0.3880),
    "FRDM12": (+0.8523, 6.6357, +0.9923, 5.9557, +0.4323),
    "WS4":    (+0.8571, 6.9363, +1.2946, 6.3559, +0.2855),
    "UNEDF0": (+0.8967, 6.9591, +1.3761, 6.5013, +0.4498),
    "SKP":    (+1.1672, 7.1356, +1.4045, 6.5931, +0.7952),
    "UNEDF1": (+1.1821, 7.0652, +1.0547, 6.3162, +0.7760),
    "BCPM":   (+1.2574, 7.2655, +0.9464, 6.3840, +0.9430),
    "FRDM95": (+0.7600, 6.6651, +1.7200, 6.3751, +0.8000),
    "SLY4":   (+1.8148, 6.9951, +1.7946, 6.0633, +1.4662),
}

# 3. 4 covariant even-even EDFs (BMEX): 0.5*Q_2beta(274Rf -> 274Sg) [MeV] for 273Rf
COV_EE_Q2B_HALF_273RF = {
    "DD-PC1":    0.871,
    "DD-MEdelta": 1.062,
    "DD-ME2":    1.313,
    "NL3*":      1.523,
}

# 4. Published FRDM/D3C* beta-decay half-lives [s] (Moller 2019 ADNDT 125,1;
#    Moller 2003 PRC 67,055802; Marketin 2016 PRC 93,025805 supplemental material)
PUB_BETA_T12 = {
    "Moller2019": {"271Rf": 6.0534e4, "273Rf": 2.7574e4, "275Rf": 1.4805e4, "277Rf": 2.4345e3,
                   "278Rf": 1.9378e4, "273Db": 8.0401e6, "275Db": 5.5974e4, "277Db": 6.0969e3},
    "Moller2003": {"271Rf": 2.1590e3, "273Rf": 4.4877e4, "275Rf": 1.4933e3, "277Rf": 1.1184e3,
                   "278Rf": 1.0886e4, "273Db": 4.3036e4, "275Db": 2.4929e4, "277Db": 6.5141e3},
    "Marketin16": {"273Rf": 26.38,    "275Rf": 1.309,    "277Rf": 1e100,
                   "273Db": 525.4,    "275Db": 1e100,    "277Db": 1e100},
}

# 5. FRLDM (Moller et al. 2015 PRC 91, 024310, fission-barriers-2015.csv exact)
#    fission barriers B_f [MeV] and FRDM2012 symmetric fission Q-values Q_SF [MeV]
FRLDM_BF = {
    (102,266): 5.015, (102,268): 4.187,
    (103,269): 4.814, (104,269): 5.602,
    (103,270): 4.359, (104,270): 5.104,
    (103,271): 3.956, (104,271): 4.716, (105,271): 5.618,
    (102,273): 3.933, (103,273): 3.695, (104,273): 4.059, (105,273): 4.686, (106,273): 5.484,
    (102,274): 3.947, (103,274): 3.939, (104,274): 3.815, (105,274): 4.453, (106,274): 4.958,
    (102,275): 4.221, (103,275): 3.943, (104,275): 4.059, (105,275): 4.002, (106,275): 4.703,
    (102,276): 4.111, (103,276): 4.211, (104,276): 4.104, (105,276): 4.159, (106,276): 4.387,
    (102,277): 4.223, (103,277): 4.131, (104,277): 4.430, (105,277): 4.206, (106,277): 4.431,
    (104,278): 4.373, (105,278): 4.478,
    (104,279): 4.448, (105,279): 4.477, (106,279): 4.632,
    (106,281): 5.064,
}
WS4_BF = {(104,273): 2.630, (104,275): 2.120, (105,273): 3.500, (105,275): 2.550}

Q_SF_SYM = {
    (103,269): 271.20, (104,269): 277.51,
    (103,270): 269.84, (104,270): 274.86,
    (103,271): 268.61, (104,271): 275.39, (105,271): 280.10,
    (102,273): 256.54, (103,273): 263.81, (104,273): 272.64, (105,273): 278.99, (106,273): 283.31,
    (102,274): 254.90, (103,274): 263.10, (104,274): 269.33, (105,274): 276.60, (106,274): 282.00,
    (102,275): 253.24, (103,275): 262.38, (104,275): 269.30, (105,275): 274.15, (106,275): 280.67,
    (102,277): 250.26, (103,277): 257.21, (104,277): 265.87, (105,277): 272.49, (106,277): 277.15,
    (104,278): 262.55, (105,278): 270.86,
    (104,279): 262.50, (105,279): 267.52, (106,279): 273.80,
    (106,281): 271.07,
}

# 6. Ross et al. (2026, arXiv:2611.36702) Table 2 KZ12 SF half-lives [s]
ROSS_2026_T2 = {
    (102,266): 140.0 * 86400.0,
    (102,268): 23.7 * 3600.0,
    (104,269): 3.07 * 365.25 * 86400.0,
    (104,270): 32.7 * 3600.0,
    (104,271): 113.0 * 3600.0,
    (104,273): 168.0 * 60.0,
    (105,273): 492.0 * 60.0,
    (105,275): 561.0,
}

# 7. Exact vector curves extracted from Holmbeck et al. (2023, arXiv:2304.02125) Fig. 2
#    (t_days, eps_HFB_Zlt104 [erg/g/s], eps_HFB_Zall [erg/g/s])
HOLMBECK_FIG2 = np.array([
    (0.0200, 5.8496e+12, 9.8870e+12),
    (0.0300, 3.3030e+12, 6.4972e+12),
    (0.0500, 1.4431e+12, 3.4792e+12),
    (0.0750, 7.4439e+11, 2.1270e+12),
    (0.1000, 4.8350e+11, 1.5772e+12),
    (0.1500, 2.8170e+11, 1.0987e+12),
    (0.2000, 2.0080e+11, 8.5059e+11),
    (0.2500, 1.5777e+11, 6.7778e+11),
    (0.3125, 1.2541e+11, 5.2350e+11),
    (0.4000, 9.7503e+10, 3.7801e+11),
    (0.5000, 7.7023e+10, 2.7098e+11),
    (0.7000, 5.2590e+10, 1.5365e+11),
    (1.0000, 3.3694e+10, 8.2269e+10),
    (1.3780, 2.1897e+10, 4.8856e+10),
    (1.8000, 1.5063e+10, 3.4066e+10),
    (2.5000, 9.5360e+09, 2.3467e+10),
    (3.5000, 6.0476e+09, 1.6186e+10),
    (4.5000, 4.3919e+09, 1.2228e+10),
    (6.0000, 3.1250e+09, 8.4663e+09),
    (7.0000, 2.6476e+09, 6.8596e+09),
    (10.0000, 1.8939e+09, 4.0384e+09),
    (15.0000, 1.3935e+09, 2.1801e+09),
    (20.0000, 1.1796e+09, 1.5071e+09),
])

# 8. Exact Appendix Tables 1-4 entries from Holmbeck et al. (2023, arXiv:2304.02125)
#    (data_7hours.tex, data_1day.tex, data_1week.tex, data_1month.tex)
HOLMBECK_HFB_TAB = {
    "268Rf": {"7h": (9.36e-7, 6.69e36), "1d": (3.02e-7, 2.13e36), "1w": (6.28e-10, 4.08e33)},
    "269Rf": {"7h": (9.89e-3, 1.41e39), "1d": (1.02e-2, 1.44e39), "1w": (9.65e-3, 1.32e39), "1m": (7.79e-3, 9.65e38)},
    "269Db": {"7h": (5.91e-7, 4.74e38), "1d": (6.11e-7, 4.83e38), "1w": (5.79e-7, 4.23e38), "1m": (4.67e-7, 2.57e38)},
    "270Rf": {"7h": (2.01e-3, 2.31e41), "1d": (1.17e-3, 1.33e41), "1w": (5.70e-5, 6.33e39), "1m": (9.14e-10, 9.17e34)},
    "271Rf": {"7h": (9.51e-3, 3.17e41), "1d": (7.63e-3, 2.53e41), "1w": (2.20e-3, 7.10e40), "1m": (1.87e-5, 5.46e38)},
    "273Rf": {"7h": (1.98e-3, 2.60e42), "1d": (5.57e-6, 7.30e39), "1w": (1.02e-10, 1.30e35), "1m": (7.28e-11, 8.39e34)},
    "273Db": {"7h": (2.65e-4, 1.22e41), "1d": (3.50e-5, 1.60e40), "1w": (1.38e-10, 6.15e34), "1m": (1.19e-11, 4.81e33)},
    "273Sg": {"7h": (4.27e-7, 1.83e40), "1d": (5.70e-8, 2.43e39)},
    "275Rf": {"7h": (5.36e-3, 1.41e42), "1d": (1.73e-4, 4.51e40), "1w": (7.35e-11, 1.87e34)},
    "275Db": {"7h": (9.90e-5, 2.34e42), "1d": (3.19e-6, 7.50e40), "1w": (1.34e-12, 3.07e34)},
    "275Sg": {"7h": (1.83e-4, 6.58e41), "1d": (6.06e-6, 2.17e40)},
    "279Sg": {"7h": (1.16e-4, 4.54e40), "1d": (1.52e-5, 5.91e39), "1w": (3.79e-10, 1.44e35)},
    "281Sg": {"7h": (1.70e-6, 5.00e36), "1d": (1.68e-6, 4.90e36), "1w": (1.54e-6, 4.38e36), "1m": (1.10e-6, 2.83e36)},
}
HOLMBECK_FRDM_TAB = {
    "267Rf": {"7h": (6.56e-7, 8.93e38), "1d": (7.82e-7, 1.06e39), "1w": (9.97e-8, 1.31e38), "1m": (3.68e-11, 4.38e34)},
    "268Rf": {"7h": (2.79e-10, 1.18e32), "1d": (2.66e-10, 1.12e32), "1w": (1.73e-10, 6.71e31), "1m": (3.30e-11, 9.56e30)},
    "269Rf": {"7h": (6.08e-6, 6.18e36), "1d": (5.44e-6, 5.47e36), "1w": (2.05e-6, 1.90e36), "1m": (4.95e-8, 3.44e34)},
    "270Rf": {"7h": (3.34e-6, 3.83e38), "1d": (1.94e-6, 2.21e38), "1w": (1.74e-8, 1.93e36)},
    "271Rf": {"7h": (6.61e-10, 2.20e34)},
    "271Db": {"7h": (3.64e-6, 5.89e37), "1d": (6.72e-7, 1.08e37), "1w": (1.05e-12, 1.54e31)},
    "273Rf": {"7h": (1.19e-6, 1.56e39), "1d": (1.02e-8, 1.34e37)},
    "273Db": {"7h": (9.51e-7, 4.37e38), "1d": (1.42e-7, 6.50e37)},
    "273Sg": {"7h": (6.32e-9, 2.71e38), "1d": (9.50e-10, 4.06e37)},
    "275Rf": {"7h": (5.45e-12, 1.43e33)},
    "275Db": {"7h": (4.64e-12, 1.09e35)},
    "278Rf": {"7h": (1.37e-9, 7.49e34), "1d": (2.67e-11, 1.46e33)},
}
# Total summed Qdot_max^HFB across ALL superheavy rows in each Appendix table [erg/s]:
HOLMBECK_HFB_QTOT = {"7h": 7.8455e42, "1d": 5.6137e41, "1w": 7.9078e40, "1m": 1.7711e39}

# ============================================================================
# PILLAR 1: EXACT RADIAL DIRAC FINITE-SIZE FERMI FUNCTION & PHASE SPACE
# ============================================================================

def fermi_F0_pt(Zd, A, W):
    R = 1.2 * (A ** (1.0 / 3.0)) / LAMBDA_C
    g = math.sqrt(1.0 - (ALPHA * Zd) ** 2)
    p = math.sqrt(max(W * W - 1.0, 1e-30))
    y = ALPHA * Zd * W / p
    lg = 2.0 * float(np.real(loggamma(g + 1j * y))) - 2.0 * math.lgamma(2.0 * g + 1.0)
    return 4.0 * (2.0 * p * R) ** (2.0 * (g - 1.0)) * math.exp(math.pi * y + lg)

def exact_dirac_F_R(Zd, A, W):
    """Solve radial Dirac equation for uniformly charged sphere of radius R = 1.2 A^(1/3) fm."""
    R = 1.2 * (A ** (1.0 / 3.0)) / LAMBDA_C
    p = math.sqrt(W * W - 1.0)
    y = ALPHA * Zd * W / p
    res = 0.0
    for kappa in (-1, +1):
        r0 = 1e-4 * R
        V0 = -1.5 * ALPHA * Zd / R
        if kappa == -1:
            u0, v0 = r0, r0 * (-(W - V0 - 1.0) * r0 / 3.0)
        else:
            v0, u0 = r0, r0 * ((W - V0 + 1.0) * r0 / 3.0)
        def rhs(r, s):
            u, v = s
            V = -ALPHA * Zd / (2.0 * R) * (3.0 - (r / R) ** 2) if r < R else -ALPHA * Zd / r
            return [-kappa / r * u + (W - V + 1.0) * v, -(W - V - 1.0) * u + kappa / r * v]
        s1 = solve_ivp(rhs, [r0, R], [u0, v0], method="DOP853", rtol=1e-9, atol=1e-12)
        uR, vR = s1.y[:, -1]
        r_max = max(60.0 / p, 60.0 * y / p, 15.0)
        s2 = solve_ivp(rhs, [R, r_max], [uR, vR], method="DOP853", rtol=1e-8, atol=1e-11,
                       t_eval=np.linspace(r_max - 4.0 * math.pi / p, r_max, 250))
        A2 = float(np.mean(s2.y[0] ** 2 / (W + 1.0) + s2.y[1] ** 2 / (W - 1.0)))
        scale = 1.0 / math.sqrt(2.0 * W * p * p * A2)
        res += ((uR / R) * scale) ** 2 if kappa == -1 else ((vR / R) * scale) ** 2
    return res

def build_L0_interp():
    f_free = exact_dirac_F_R(0, 275, 2.5)
    assert abs(f_free - 1.0) < 2e-3, f"Free Dirac limit failed: {f_free}"
    Ws = np.array([1.05, 1.2, 1.5, 2.0, 3.0, 5.0, 8.0, 11.0])
    L0s = np.array([exact_dirac_F_R(105, 275, w) / fermi_F0_pt(105, 275, w) for w in Ws])
    return Ws, L0s, interp1d(Ws, L0s, kind="cubic", fill_value="extrapolate")

def make_phase_space_funcs(L0_interp):
    g105 = math.sqrt(1.0 - (ALPHA * 105) ** 2)
    def make_fp(pwr_W, unique=False):
        cache = {}
        def f_fn(Zd, A, Q_MeV):
            if Q_MeV <= 0.0:
                return 0.0
            key = (Zd, A, round(float(Q_MeV), 10))
            if key in cache:
                return cache[key]
            W0 = 1.0 + Q_MeV / M_E_MEV
            g = math.sqrt(1.0 - (ALPHA * Zd) ** 2)
            def integ(W):
                p = math.sqrt(max(W * W - 1.0, 1e-30))
                l0 = float(L0_interp(W)) * ((1.0 + g) / (1.0 + g105))
                base = p * (W ** pwr_W) * ((W0 - W) ** 2) * fermi_F0_pt(Zd, A, W) * l0
                return base * (p * p + (W0 - W) ** 2) if unique else base
            val, _ = quad(integ, 1.0, W0, epsrel=1e-8, limit=150)
            cache[key] = val
            return val
        return f_fn
    f1_exact = make_fp(1)
    f2_exact = make_fp(2)
    f3_exact = make_fp(0)
    f4_exact = make_fp(3)
    fu_exact = make_fp(1, unique=True)
    xs, ws = np.polynomial.legendre.leggauss(12)
    def I1_const_S(Zd, A, Q_MeV):
        if Q_MeV <= 0.0:
            return 0.0
        Es = 0.5 * Q_MeV * (xs + 1.0)
        return 0.5 * Q_MeV * sum(w * f1_exact(Zd, A, Q_MeV - E) for E, w in zip(Es, ws))
    return f1_exact, I1_const_S, f2_exact, f3_exact, f4_exact, fu_exact

# ============================================================================
# PILLAR 2: ALPHA & SPONTANEOUS-FISSION RATE FORMULAS
# ============================================================================

def t_sf_KZ12(Z, A, dBf=0.0, bf_override=None):
    Bf = (bf_override if bf_override is not None else FRLDM_BF[(Z, A)]) + dBf
    N = A - Z
    x = Z * Z / A
    h = 0.0 if (Z % 2 == 0 and N % 2 == 0) else (0.80822 if (Z % 2 == 1 and N % 2 == 1) else 1.53897)
    return 10.0 ** (1146.44 - 75.3153 * x + 1.63792 * x * x - 0.0119827 * (x ** 3)
                    + Bf * (7.23613 - 0.0947022 * x) + h)

def t_alpha_VSS89(Z, N, Qa):
    if Qa <= 0.0: return float("inf")
    h = 0.0 if (Z%2==0 and N%2==0) else (0.772 if (Z%2==1 and N%2==0) else (1.066 if (Z%2==0 and N%2==1) else 1.114))
    return 10.0 ** ((1.66175 * Z - 8.5166) / math.sqrt(Qa) + (-0.20228 * Z - 33.9069) + h)

def t_alpha_DR05(Z, N, Qa):
    if Qa <= 0.0: return float("inf")
    h = 0.0 if (Z%2==0 and N%2==0) else (0.8937 if (Z%2==1 and N%2==0) else (0.5720 if (Z%2==0 and N%2==1) else 0.9380))
    return 10.0 ** ((1.64062 * Z - 8.54399) / math.sqrt(Qa) + (-0.19430 * Z - 33.9054) + h)

def t_alpha_Royer00(Z, N, Qa):
    if Qa <= 0.0: return float("inf")
    A = Z + N
    if Z%2==0 and N%2==0: a, b, c = -25.31, -1.1629, 1.5864
    elif Z%2==0 and N%2==1: a, b, c = -26.65, -1.0859, 1.5848
    elif Z%2==1 and N%2==0: a, b, c = -25.68, -1.1423, 1.5920
    else: a, b, c = -29.48, -1.1130, 1.6971
    return 10.0 ** (a + b * (A ** (1.0 / 6.0)) * math.sqrt(Z) + c * Z / math.sqrt(Qa))

def t_alpha_UDL(Z, N, Qa):
    if Qa <= 0.0: return float("inf")
    A = Z + N; Zd, Ad = Z - 2, A - 4
    A_red = 4.0 * Ad / (4.0 + Ad)
    chi_p = 2.0 * Zd * math.sqrt(A_red / Qa)
    rho_p = math.sqrt(A_red * 2.0 * Zd * (4.0 ** (1.0 / 3.0) + Ad ** (1.0 / 3.0)))
    return 10.0 ** (0.4314 * chi_p - 0.4087 * rho_p - 25.7725)

# ============================================================================
# PILLAR 3: EXACT COUPLED BATEMAN NETWORK & SENSITIVITY ANALYSIS
# ============================================================================

SPECIES = [
    (103,269), (104,269),
    (103,270), (104,270),
    (103,271), (104,271), (105,271),
    (102,273), (103,273), (104,273), (105,273), (106,273),
    (102,274), (103,274), (104,274), (105,274), (106,274),
    (102,275), (103,275), (104,275), (105,275), (106,275),
    (102,277), (103,277), (104,277), (105,277), (106,277),
    (104,278), (105,278),
    (104,279), (105,279), (106,279),
    (106,281),
]
IDX = {s: i for i, s in enumerate(SPECIES)}
NS = len(SPECIES)

def bg_lt104(t_days):
    return 10.0 ** np.interp(np.log10(t_days), np.log10(HOLMBECK_FIG2[:, 0]), np.log10(HOLMBECK_FIG2[:, 1]))

def f2_all(t_days):
    return 10.0 ** np.interp(np.log10(t_days), np.log10(HOLMBECK_FIG2[:, 0]), np.log10(HOLMBECK_FIG2[:, 2]))

def f_th_SF(t_sec, t_th_days=197.0):
    return 1.0 / (1.0 + (t_sec / 86400.0) / t_th_days)

def baseline_rates(tb_273rf_h=75.0):
    lam_sf = {s: LN2 / t_sf_KZ12(s[0], s[1]) for s in SPECIES}
    lam_sf[(106, 273)] = LN2 / 322.0
    lam_b = {s: 0.0 for s in SPECIES}
    lam_b[(103,269)] = LN2 / 600.0
    lam_b[(103,270)] = LN2 / 300.0
    lam_b[(103,271)] = LN2 / 400.0
    lam_b[(102,273)] = LN2 / 741.9
    lam_b[(103,273)] = LN2 / 238.4
    lam_b[(102,274)] = LN2 / 1381.0
    lam_b[(103,274)] = LN2 / 178.1
    lam_b[(102,275)] = LN2 / 218.6
    lam_b[(103,275)] = LN2 / 157.7
    lam_b[(102,277)] = LN2 / 72.1
    lam_b[(103,277)] = LN2 / 64.2
    lam_b[(104,271)] = 0.0
    lam_b[(104,273)] = LN2 / (tb_273rf_h * 3600.0) if (math.isfinite(tb_273rf_h) and tb_273rf_h < 1e20) else 0.0
    lam_b[(105,273)] = LN2 / (55.62 * 3600.0)
    lam_b[(104,275)] = LN2 / (7.1 * 3600.0)
    lam_b[(105,275)] = LN2 / 2558.0
    lam_b[(104,277)] = LN2 / (1.25 * 3600.0)
    lam_b[(105,277)] = LN2 / (2.45 * 3600.0)
    lam_b[(104,278)] = LN2 / (5.0 * 3600.0)
    lam_b[(105,278)] = LN2 / (1.0 * 3600.0)
    lam_b[(104,279)] = LN2 / (0.5 * 3600.0)
    lam_b[(105,279)] = LN2 / (0.5 * 3600.0)
    lam_a = {s: 0.0 for s in SPECIES}
    lam_a[(104,269)] = LN2 / (1790.0 * 3600.0)
    lam_a[(104,270)] = LN2 / (330.0 * 3600.0)
    lam_a[(104,271)] = LN2 / (279.8 * 3600.0)
    lam_a[(106,281)] = LN2 / (1.2e7 * 3600.0)
    return lam_b, lam_sf, lam_a

def build_M(lam_b, lam_sf, lam_a):
    M = np.zeros((NS, NS))
    for i, (Z, A) in enumerate(SPECIES):
        M[i, i] = -(lam_b[(Z, A)] + lam_sf[(Z, A)] + lam_a[(Z, A)])
        if (Z + 1, A) in IDX:
            M[IDX[(Z + 1, A)], i] += lam_b[(Z, A)]
        if (Z - 2, A - 4) in IDX:
            M[IDX[(Z - 2, A - 4)], i] += lam_a[(Z, A)]
    return M

def calibrate_X0(lam_b, lam_sf, lam_a, start_mode="Rf"):
    M = build_M(lam_b, lam_sf, lam_a)
    E = expm(M * (7.5 * 3600.0))
    if start_mode == "Rf":
        anchors = [
            ((104,269), 9.89e-3, (104,269)),
            ((104,270), 2.01e-3, (104,270)),
            ((104,271), 9.51e-3, (104,271)),
            ((104,273), 1.98e-3, (104,273)),
            ((104,275), 5.36e-3, (104,275)),
            ((105,277), 2.88e-5, (104,277)),
            ((105,278), 2.65e-6, (104,278)),
            ((106,279), 1.16e-4, (104,279)),
            ((106,281), 1.70e-6, (106,281)),
        ]
    else:
        anchors = [
            ((104,269), 9.89e-3, (103,269)),
            ((104,270), 2.01e-3, (103,270)),
            ((104,271), 9.51e-3, (103,271)),
            ((104,273), 1.98e-3, (102,273)),
            ((104,275), 5.36e-3, (102,275)),
            ((105,277), 2.88e-5, (102,277)),
            ((105,278), 2.65e-6, (104,278)),
            ((106,279), 1.16e-4, (104,279)),
            ((106,281), 1.70e-6, (106,281)),
        ]
    X0 = np.zeros(NS)
    for obs_s, X_obs, src_s in anchors:
        X0[IDX[src_s]] = X_obs / E[IDX[obs_s], IDX[src_s]]
    return X0

def eval_heating_grid(t_days_grid, X0, lam_b, lam_sf, lam_a, use_expm=False):
    M = build_M(lam_b, lam_sf, lam_a)
    w = np.array([(N_A / A) * lam_sf[(Z, A)] * Q_SF_SYM[(Z, A)] * MEV_TO_ERG if Z >= 104 else 0.0
                  for (Z, A) in SPECIES])
    t_sec = t_days_grid * 86400.0
    if use_expm:
        X_mat = np.column_stack([expm(M * ts) @ X0 for ts in t_sec])
    else:
        sol = solve_ivp(lambda t, y: M @ y, (0.0, float(t_sec[-1])), X0,
                        method="Radau", jac=M, t_eval=t_sec, rtol=1e-10, atol=1e-16)
        assert sol.success, f"ODE solver failed: {sol.message}"
        X_mat = sol.y
    fth = 1.0 / (1.0 + t_days_grid / 197.0)
    contrib = (w[:, None] * X_mat) * fth[None, :]
    eps = contrib.sum(axis=0)
    by_A = {A: np.zeros(len(t_days_grid)) for A in [269,270,271,273,274,275,277,278,279,281]}
    for i, (Z, A) in enumerate(SPECIES):
        if Z >= 104 and A in by_A:
            by_A[A] += contrib[i]
    return eps, by_A

def summarize_feature(t_days, eps_sh):
    bg = bg_lt104(t_days)
    boost = (bg + eps_sh) / bg
    is_lmax = np.zeros(len(t_days), dtype=bool)
    is_lmax[1:-1] = (boost[1:-1] > boost[:-2]) & (boost[1:-1] >= boost[2:])
    m1 = is_lmax & (t_days >= 1.0 / 24.0) & (t_days <= 2.2)
    m2 = is_lmax & (t_days > 2.2) & (t_days <= 12.0)
    if np.any(m1):
        idx1 = np.where(m1)[0]
        i1 = idx1[int(np.argmax(boost[idx1]))]
        tp1_h, b1 = float(t_days[i1] * 24.0), float(boost[i1])
    else:
        tp1_h, b1 = None, None
    if np.any(m2):
        idx2 = np.where(m2)[0]
        i2 = idx2[int(np.argmax(boost[idx2]))]
        tp2_d, b2 = float(t_days[i2]), float(boost[i2])
    else:
        tp2_d, b2 = None, None
    t_sec = t_days * 86400.0
    def integ(a_d, b_d):
        m = (t_days >= a_d) & (t_days <= b_d)
        return float(trapezoid(eps_sh[m], t_sec[m]))
    return dict(
        tp1_h=tp1_h, b1=b1, tp2_d=tp2_d, b2=b2,
        b_75h=float(np.interp(7.5 / 24.0, t_days, boost)),
        b_456d=float(np.interp(4.56, t_days, boost)),
        E_3h_1d=integ(3.0 / 24.0, 1.0),
        E_1d_5d=integ(1.0, 5.0),
        E_3h_5d=integ(3.0 / 24.0, 5.0),
        pts=[float(np.interp(x, t_days, eps_sh)) for x in [7.5 / 24.0, 1.0, 2.5, 4.0]],
    )

def main():
    print("==========================================================================")
    print("PC-006186 (PC-6186) STANDALONE VERIFICATION SUITE (REVISED)")
    print("==========================================================================")

    # --- CHECK 1: Radial Dirac Finite-Size Fermi Function ---
    Ws, L0s, L0_interp = build_L0_interp()
    f1_exact, I1_const_S, f2_exact, f3_exact, f4_exact, fu_exact = make_phase_space_funcs(L0_interp)
    print("\n[1] Exact Radial Dirac Finite-Size Factor L0(Zd=105, A=275, W):")
    print("    " + ", ".join(f"W={w:.2f}:{l:.4f}" for w, l in zip(Ws, L0s)))
    assert 0.64 < L0s[0] < 0.66 and 0.40 < L0s[-1] < 0.43

    elas_A = (math.log10(f1_exact(105, 275, 1.001)) - math.log10(f1_exact(105, 275, 0.999))) / 0.002
    elas_B = (math.log10(I1_const_S(105, 275, 1.001)) - math.log10(I1_const_S(105, 275, 0.999))) / 0.002
    print(f"    Phase-space slope at Q=1.0 MeV: d(log10 f1)/dQ = {elas_A:.3f} dex/MeV, d(log10 I1)/dQ = {elas_B:.3f} dex/MeV")
    assert 1.45 < elas_A < 1.55 and 1.85 < elas_B < 2.00

    # --- CHECK 2: 78-Nuclide Calibration & Low-Q Extrapolation Diagnostics (Request 3) ---
    qs_78 = np.array([x[3] for x in CAL_PTS_78])
    vals_A, vals_B = [], []
    by_mod = {"PC1": ([], []), "PCX": ([], []), "SkO": ([], [])}
    for mid, Z, N, Q, T in CAL_PTS_78:
        a = math.log10(T) + math.log10(f1_exact(Z + 1, Z + N, Q))
        b = math.log10(T) + math.log10(I1_const_S(Z + 1, Z + N, Q))
        vals_A.append(a); vals_B.append(b)
        by_mod[mid][0].append(a); by_mod[mid][1].append(b)
    vals_A, vals_B = np.array(vals_A), np.array(vals_B)
    mu_A, sd_A = float(vals_A.mean()), float(vals_A.std(ddof=1))
    mu_B, sd_B = float(vals_B.mean()), float(vals_B.std(ddof=1))
    print(f"\n[2] Pooled Deformed-EDF Calibration (n={len(CAL_PTS_78)} even-Z odd-N, Z=96..108):")
    print(f"    Calibration Q_beta domain: min = {qs_78.min():.4f} MeV (PC1 293Hs), 10th% = {np.percentile(qs_78,10):.3f} MeV, med = {np.median(qs_78):.3f} MeV, max = {qs_78.max():.4f} MeV")
    print(f"    Model A [log10(f1*T)]: mean = {mu_A:.4f} +- {sd_A:.4f} (med {np.median(vals_A):.4f})")
    print(f"    Model B [log10(I1*T)]: mean = {mu_B:.4f} +- {sd_B:.4f} (med {np.median(vals_B):.4f})")
    for mid in ("PC1", "PCX", "SkO"):
        a, b = np.array(by_mod[mid][0]), np.array(by_mod[mid][1])
        print(f"      {mid:<3} (n={len(a):2d}): A = {a.mean():.3f} +- {a.std(ddof=1):.3f} | B = {b.mean():.3f} +- {b.std(ddof=1):.3f}")
    assert abs(qs_78.min() - 1.3196) < 1e-4
    assert abs(mu_A - 6.3611) < 0.005 and abs(mu_B - 6.1825) < 0.005

    # Leave-Z=104-out holdout validation (in-domain Q = 2.03..3.93 MeV)
    tr_A = np.array([math.log10(T) + math.log10(f1_exact(Z + 1, Z + N, Q)) for _, Z, N, Q, T in CAL_PTS_78 if Z != 104])
    tr_B = np.array([math.log10(T) + math.log10(I1_const_S(Z + 1, Z + N, Q)) for _, Z, N, Q, T in CAL_PTS_78 if Z != 104])
    mu_A_lo, mu_B_lo = float(tr_A.mean()), float(tr_B.mean())
    res_A_lo = [mu_A_lo - math.log10(f1_exact(Z + 1, Z + N, Q)) - math.log10(T) for _, Z, N, Q, T in CAL_PTS_78 if Z == 104]
    res_B_lo = [mu_B_lo - math.log10(I1_const_S(Z + 1, Z + N, Q)) - math.log10(T) for _, Z, N, Q, T in CAL_PTS_78 if Z == 104]
    rms_A_lo = float(np.sqrt(np.mean(np.array(res_A_lo) ** 2)))
    rms_B_lo = float(np.sqrt(np.mean(np.array(res_B_lo) ** 2)))
    print(f"    Leave-Z=104-out holdout (n=9, Q=2.03..3.93 MeV): RMS_A = {rms_A_lo:.3f} dex, RMS_B = {rms_B_lo:.3f} dex")
    assert rms_A_lo < 0.50 and rms_B_lo < 0.50

    # --- LOW-Q EXTRAPOLATION TESTS (DIRECTLY ADDRESSING REVIEWER REQUEST 3) ---
    print("\n[2b] Low-Q Extrapolation Validation Below Q = 1.32 MeV:")
    # Test A: Leave-lowest-Q-out CV inside CAL_PTS_78
    for qcut in (2.3, 2.6):
        tr = qs_78 >= qcut
        te = qs_78 < qcut
        rA = vals_A[te] - vals_A[tr].mean()
        rB = vals_B[te] - vals_B[tr].mean()
        rmsA = float(np.sqrt(np.mean(rA ** 2)))
        rmsB = float(np.sqrt(np.mean(rB ** 2)))
        exA = math.sqrt(max(rmsA ** 2 - sd_A ** 2, 0.0))
        exB = math.sqrt(max(rmsB ** 2 - sd_B ** 2, 0.0))
        print(f"    Leave-Q<{qcut:.1f}-out (n_te={te.sum():2d}): A bias={rA.mean():+.3f} RMS={rmsA:.3f} (excess={exA:.2f}) | B bias={rB.mean():+.3f} RMS={rmsB:.3f} (excess={exB:.2f}) dex")
    # Also note Q<2.6 excluding single SkO' (Z=106,N=183) outlier T=7.1e5 s:
    te_no_out = (qs_78 < 2.6) & np.array([not (m == 'SkO' and Z == 106 and N == 183) for m, Z, N, _, _ in CAL_PTS_78])
    rA_no = vals_A[te_no_out] - vals_A[qs_78 >= 2.6].mean()
    rB_no = vals_B[te_no_out] - vals_B[qs_78 >= 2.6].mean()
    print(f"    Leave-Q<2.6-out excl. 289Sg outlier (n={te_no_out.sum()}): A RMS={np.sqrt(np.mean(rA_no**2)):.3f} | B RMS={np.sqrt(np.mean(rB_no**2)):.3f} dex")

    # Test B: Experimental IAEA actinides (Z >= 88, 0.3 <= Q < 1.32 MeV vs 1.32 <= Q <= 4.0 MeV)
    exp_eo_low = [x for x in EXP_ACT_ALL_LOWQ if x[0] % 2 == 0 and x[1] % 2 == 1]
    for lbl, sub in [
        ("Exp Z>=88 e-o, 0.3<=Q<1.32", exp_eo_low),
        ("Exp Z>=88 e-o excl 255Cf (meas Q)", [x for x in exp_eo_low if not (x[0]==98 and x[1]==157)]),
        ("Exp Z>=88 ALL, 0.3<=Q<1.32", EXP_ACT_ALL_LOWQ),
        ("Exp Z>=88 ALL excl 236Np, Q<1.32", [x for x in EXP_ACT_ALL_LOWQ if not (x[0]==93 and x[1]==143)]),
        ("Exp Z>=88 ALL, 1.32<=Q<=4.0", EXP_ACT_ALL_CALQ),
    ]:
        rA = np.array([math.log10(x[4]) + math.log10(f1_exact(x[0]+1, x[0]+x[1], x[3])) - mu_A for x in sub])
        rB = np.array([math.log10(x[4]) + math.log10(I1_const_S(x[0]+1, x[0]+x[1], x[3])) - mu_B for x in sub])
        print(f"    {lbl:<33s} (n={len(sub):2d}): A bias={rA.mean():+.3f} sd={rA.std(ddof=1):.3f} RMS={np.sqrt(np.mean(rA**2)):.3f} | B bias={rB.mean():+.3f} sd={rB.std(ddof=1):.3f} RMS={np.sqrt(np.mean(rB**2)):.3f} dex")
    # Verify Model B low-Q bias on experimental even-Z odd-N actinides (~ -0.73 dex) vs Model A (~ -0.13 dex)
    rA_eo_exp = np.array([math.log10(x[4]) + math.log10(f1_exact(x[0]+1, x[0]+x[1], x[3])) - mu_A for x in exp_eo_low])
    rB_eo_exp = np.array([math.log10(x[4]) + math.log10(I1_const_S(x[0]+1, x[0]+x[1], x[3])) - mu_B for x in exp_eo_low])
    assert abs(rA_eo_exp.mean()) < 0.25 and rB_eo_exp.mean() < -0.60

    # Test C: SkO' Z>=96 Q<1.32 (all parities) and Moller 2019 e-o Z=90..108 low-Q vs cal-Q
    rA_sko = np.array([math.log10(T) + math.log10(f1_exact(Z+1, Z+N, Q)) - mu_A for Z, N, Q, T in SKO_Z96_LOWQ])
    rB_sko = np.array([math.log10(T) + math.log10(I1_const_S(Z+1, Z+N, Q)) - mu_B for Z, N, Q, T in SKO_Z96_LOWQ])
    print(f"    SkO' Z>=96 ALL, 0.2<=Q<1.32      (n={len(SKO_Z96_LOWQ):2d}): A bias={rA_sko.mean():+.3f} sd={rA_sko.std(ddof=1):.3f} RMS={np.sqrt(np.mean(rA_sko**2)):.3f} | B bias={rB_sko.mean():+.3f} sd={rB_sko.std(ddof=1):.3f} RMS={np.sqrt(np.mean(rB_sko**2)):.3f} dex")
    for lbl, sub in [("Mol19 e-o Z=90..108, 0.3<=Q<1.32", MOL19_EO_LOWQ), ("Mol19 e-o Z=90..108, 1.32<=Q<=4.0", MOL19_EO_CALQ)]:
        rA = np.array([math.log10(T) + math.log10(f1_exact(Z+1, Z+N, Q)) - mu_A for Z, N, Q, T in sub])
        rB = np.array([math.log10(T) + math.log10(I1_const_S(Z+1, Z+N, Q)) - mu_B for Z, N, Q, T in sub])
        print(f"    {lbl:<33s} (n={len(sub):2d}): A bias={rA.mean():+.3f} sd={rA.std(ddof=1):.3f} RMS={np.sqrt(np.mean(rA**2)):.3f} | B bias={rB.mean():+.3f} sd={rB.std(ddof=1):.3f} RMS={np.sqrt(np.mean(rB**2)):.3f} dex")

    # Test D: Structural phase-space (f3, f1, f2, f4, f_u, I1) & finite daughter-state threshold Ex*
    print("\n    Structural phase-space & discrete threshold Ex* extrapolation degeneracy (all fit CAL_PTS_78 identically!):")
    struct_t273, struct_t275 = [], []
    for lbl, fn in [
        ("f3 (kb/W: p*(W0-W)^2)", f3_exact),
        ("f1 (Model A: p*W*(W0-W)^2)", f1_exact),
        ("f2 (ka*W: p*W^2*(W0-W)^2)", f2_exact),
        ("f4 (kc*W^2: p*W^3*(W0-W)^2)", f4_exact),
        ("I1 (Model B: uniform S)", I1_const_S),
        ("f_u (unique 2- FF)", fu_exact),
    ]:
        vs = np.array([math.log10(T) + math.log10(fn(Z+1, Z+N, Q)) for _, Z, N, Q, T in CAL_PTS_78])
        mu, sd = float(vs.mean()), float(vs.std(ddof=1))
        t273 = (10.0 ** mu) / fn(105, 273, 0.832) / 3600.0
        t275 = (10.0 ** mu) / fn(105, 275, 1.051) / 3600.0
        if "unique" not in lbl:
            struct_t273.append(t273); struct_t275.append(t275)
        print(f"      {lbl:<28s}: cal_sd={sd:.3f} dex -> T(273Rf, Q=0.832)={t273:6.2f} h | T(275Rf, Q=1.051)={t275:5.2f} h")
    spread_1m_273 = math.log10(max(struct_t273) / min(struct_t273))
    spread_1m_275 = math.log10(max(struct_t275) / min(struct_t275))
    print(f"      1- shape-factor span (f3..f4/I1): {spread_1m_273:.2f} dex (273Rf), {spread_1m_275:.2f} dex (275Rf) [half-span ~ {0.5*spread_1m_273:.2f}/{0.5*spread_1m_275:.2f} dex]")
    assert spread_1m_273 > 0.90 and spread_1m_275 > 0.80

    t273_0 = (10.0 ** mu_A) / f1_exact(105, 273, 0.832) / 3600.0
    t275_0 = (10.0 ** mu_A) / f1_exact(105, 275, 1.051) / 3600.0
    for Ex in (0.1, 0.2, 0.3, 0.4):
        vs = np.array([math.log10(T) + math.log10(f1_exact(Z+1, Z+N, Q - Ex)) for _, Z, N, Q, T in CAL_PTS_78])
        mu, sd = float(vs.mean()), float(vs.std(ddof=1))
        t273 = (10.0 ** mu) / f1_exact(105, 273, 0.832 - Ex) / 3600.0
        t275 = (10.0 ** mu) / f1_exact(105, 275, 1.051 - Ex) / 3600.0
        print(f"      Threshold Ex*={Ex:.1f} MeV (f1): cal_sd={sd:.3f} dex -> T(273Rf)={t273:6.2f} h ({math.log10(t273/t273_0):+.2f} dex) | T(275Rf)={t275:5.2f} h ({math.log10(t275/t275_0):+.2f} dex)")

    # Blind out-of-family comparison against Moller (2003, 2019) using Model B (smooth FF density)
    blind_checks = [
        ("273Rf FRDM12/Mol19", 273, MASS_MODELS_14["FRDM12"][0], PUB_BETA_T12["Moller2019"]["273Rf"]),
        ("275Rf FRDM12/Mol19", 275, MASS_MODELS_14["FRDM12"][2], PUB_BETA_T12["Moller2019"]["275Rf"]),
        ("273Rf FRDM95/Mol03", 273, MASS_MODELS_14["FRDM95"][0], PUB_BETA_T12["Moller2003"]["273Rf"]),
        ("275Rf FRDM95/Mol03", 275, MASS_MODELS_14["FRDM95"][2], PUB_BETA_T12["Moller2003"]["275Rf"]),
    ]
    print("\n    Comparison of pure EDF Model B (uniform S) vs Moller (2003, 2019) gross-theory FF:")
    for lbl, A, qb, t_pub in blind_checks:
        t_pred = (10.0 ** mu_B) / I1_const_S(105, A, qb)
        err_pct = 100.0 * (t_pred / t_pub - 1.0)
        print(f"      {lbl:<20}: pred = {t_pred/3600:6.2f} h vs pub = {t_pub/3600:6.2f} h ({err_pct:+.1f}%)")
        assert abs(err_pct) < 15.0

    # --- CHECK 3: 14-EDF Propagation with Widened Extrapolation Uncertainty + Branching ---
    SIGMA_EXTRAP = 0.50  # dex, anchored by 0.44-0.62 dex low-Q holdout & structural diagnostics
    model_order = ["SKMS","HFB24","D1M","HFB26","UNEDF2","SV","FRDM12","WS4","UNEDF0","SKP","UNEDF1","BCPM","FRDM95","SLY4"]
    edf_T_A = {"273Rf": {}, "275Rf": {}}
    edf_T_B = {"273Rf": {}, "275Rf": {}}

    print(f"\n[3] 14-EDF Model-Dependent Estimates (with Low-Q Extrapolation Uncertainty sig_extrap = {SIGMA_EXTRAP:.2f} dex):")
    for nuc, Z, A, iq, ia in [("273Rf", 104, 273, 0, 1), ("275Rf", 104, 275, 2, 3)]:
        N = A - Z
        tsf_kz = t_sf_KZ12(Z, A)
        tsf_ws4 = t_sf_KZ12(Z, A, bf_override=WS4_BF[(Z, A)])
        elas_sf = (math.log10(t_sf_KZ12(Z, A, +0.01)) - math.log10(t_sf_KZ12(Z, A, -0.01))) / 0.02
        qbs = np.array([MASS_MODELS_14[m][iq] for m in model_order])
        qas = np.array([MASS_MODELS_14[m][ia] for m in model_order])
        n_below_132 = int(np.sum(qbs < 1.3196))
        lA, lB, b_betas_A, b_betas_B, b_alphas_max, b_alphas_udl = [], [], [], [], [], []
        rows_tbl = []
        for m in model_order:
            qb, qa = MASS_MODELS_14[m][iq], MASS_MODELS_14[m][ia]
            f1 = f1_exact(Z + 1, A, qb)
            I1 = I1_const_S(Z + 1, A, qb)
            tbA = (10.0 ** mu_A) / f1 if f1 > 0 else float("inf")
            tbB = (10.0 ** mu_B) / I1 if I1 > 0 else float("inf")
            edf_T_A[nuc][m] = tbA
            edf_T_B[nuc][m] = tbB
            if math.isfinite(tbA):
                lA.append(math.log10(tbA)); lB.append(math.log10(tbB))
            ta_vss = t_alpha_VSS89(Z, N, qa)
            ta_min = min(ta_vss, t_alpha_DR05(Z, N, qa), t_alpha_Royer00(Z, N, qa))
            ta_udl = t_alpha_UDL(Z, N, qa)
            lbA = LN2 / tbA if math.isfinite(tbA) else 0.0
            lbB = LN2 / tbB if math.isfinite(tbB) else 0.0
            lsf = LN2 / tsf_kz
            la_vss = LN2 / ta_vss
            la_max = LN2 / ta_min
            la_udl = LN2 / ta_udl
            bbA = lbA / (lbA + lsf + la_vss)
            bbB = lbB / (lbB + lsf + la_vss)
            ba_max = la_max / (lbA + lsf + la_max)
            ba_udl = la_udl / (lbA + lsf + la_udl)
            b_betas_A.append(bbA); b_betas_B.append(bbB); b_alphas_max.append(ba_max); b_alphas_udl.append(ba_udl)
            rows_tbl.append((m, qb, qa, tbA, tbB, bbA, bbB, lsf / (lbB + lsf + la_vss), ba_max))
        lA, lB = np.array(lA), np.array(lB)
        sigA_in = math.sqrt(lA.std(ddof=1) ** 2 + sd_A ** 2 + 0.11 ** 2)
        sigB_in = math.sqrt(lB.std(ddof=1) ** 2 + sd_B ** 2 + 0.11 ** 2)
        sigA_tot = math.sqrt(sigA_in ** 2 + SIGMA_EXTRAP ** 2)
        sigB_tot = math.sqrt(sigB_in ** 2 + SIGMA_EXTRAP ** 2)
        print(f"\n  {nuc} (Z={Z}, N={N}): T_SF(FRLDM+KZ12) = {tsf_kz/3600:.2f} h ({tsf_kz:.3e} s), dlog10(T_SF)/dBf = {elas_sf:.3f} dex/MeV, T_SF(WS4+KZ12) = {tsf_ws4:.3e} s")
        print(f"    Q_beta  (14 models): mean={qbs.mean():.3f} +- {qbs.std(ddof=1):.3f} MeV, med={np.median(qbs):.3f} MeV, range=[{qbs.min():+.3f}, {qbs.max():+.3f}] MeV ({n_below_132}/14 < 1.32 MeV)")
        print(f"    Q_alpha (14 models): mean={qas.mean():.3f} +- {qas.std(ddof=1):.3f} MeV, range=[{qas.min():.3f}, {qas.max():.3f}] MeV")
        print(f"    Model A: log10(T_b/s) = {lA.mean():.2f} +- {sigA_in:.2f} (in-domain) / +- {sigA_tot:.2f} (widened, sig_Q={lA.std(ddof=1):.2f}, sig_NME={sd_A:.2f}, sig_extrap={SIGMA_EXTRAP:.2f})")
        print(f"             geom_mean={10**lA.mean()/3600:.2f} h, med={10**np.median(lA)/3600:.2f} h | in-dom 1sig=[{10**(lA.mean()-sigA_in)/3600:.2f}, {10**(lA.mean()+sigA_in)/3600:.1f}] h | widened 1sig=[{10**(lA.mean()-sigA_tot)/3600:.2f}, {10**(lA.mean()+sigA_tot)/3600:.1f}] h")
        print(f"    Model B: log10(T_b/s) = {lB.mean():.2f} +- {sigB_in:.2f} (in-domain) / +- {sigB_tot:.2f} (widened, sig_Q={lB.std(ddof=1):.2f}, sig_NME={sd_B:.2f}, sig_extrap={SIGMA_EXTRAP:.2f})")
        print(f"             geom_mean={10**lB.mean()/3600:.2f} h, med={10**np.median(lB)/3600:.2f} h | in-dom 1sig=[{10**(lB.mean()-sigB_in)/3600:.2f}, {10**(lB.mean()+sigB_in)/3600:.1f}] h | widened 1sig=[{10**(lB.mean()-sigB_tot)/3600:.2f}, {10**(lB.mean()+sigB_tot)/3600:.1f}] h")
        print(f"    FRLDM+KZ12 branching b_beta (A): med={100*np.median(b_betas_A):.1f}%, range=[{100*min(b_betas_A):.1f}%, {100*max(b_betas_A):.1f}%]")
        print(f"    FRLDM+KZ12 branching b_beta (B): med={100*np.median(b_betas_B):.1f}%, range=[{100*min(b_betas_B):.1f}%, {100*max(b_betas_B):.1f}%]")
        print(f"    Max alpha branching (strictest of VSS89/DR05/Royer00): med={100*np.median(b_alphas_max):.2e}%, max={100*max(b_alphas_max):.2f}%, max(13 non-SkM*)={100*max(b_alphas_max[1:]):.4f}%")
        print(f"    Even-even UDL alpha limit (zero odd-N hindrance):      med={100*np.median(b_alphas_udl):.2e}%, max={100*max(b_alphas_udl):.2f}%, max(13 non-SkM*)={100*max(b_alphas_udl[1:]):.4f}%")
        print(f"      {'Model':<7} {'Qb(MeV)':>8} {'Qa(MeV)':>7} {'Tb_A(h)':>9} {'Tb_B(h)':>9} {'b_b(A)':>7} {'b_b(B)':>7} {'b_SF(B)':>7} {'b_a_max':>9}")
        for m, qb, qa, tbA, tbB, bbA, bbB, bsfB, ba_max in rows_tbl:
            sA = f"{tbA/3600:9.2f}" if math.isfinite(tbA) else "      inf"
            sB = f"{tbB/3600:9.2f}" if math.isfinite(tbB) else "      inf"
            print(f"      {m:<7} {qb:+8.3f} {qa:7.3f} {sA} {sB} {100*bbA:6.1f}% {100*bbB:6.1f}% {100*bsfB:6.1f}% {100*ba_max:8.3e}%")
        if nuc == "273Rf":
            ba_vss_skms = (LN2 / t_alpha_VSS89(Z, N, MASS_MODELS_14["SKMS"][ia])) / (LN2 / tsf_kz + LN2 / t_alpha_VSS89(Z, N, MASS_MODELS_14["SKMS"][ia]))
            bb_m19_273 = (1.0 / PUB_BETA_T12["Moller2019"]["273Rf"]) / (1.0 / PUB_BETA_T12["Moller2019"]["273Rf"] + 1.0 / tsf_kz)
            print(f"    273Rf SkM* VSS89 b_alpha = {100*ba_vss_skms:.1f}%; 13 beta-active max b_alpha = {100*max(b_alphas_max[1:]):.2f}%")
            print(f"    273Rf FRLDM+KZ12 benchmarks: Moller2019 (7.66 h) b_beta={100*bb_m19_273:.1f}%, b_SF={100*(1-bb_m19_273):.1f}%")
            print("    4 Covariant even-even EDF proxies (0.5*Q_2beta for 273Rf): "
                  + ", ".join(f"{k}={v:.3f} MeV" for k, v in COV_EE_Q2B_HALF_273RF.items()))
        if nuc == "275Rf":
            ba_vss_skms = (LN2 / t_alpha_VSS89(Z, N, MASS_MODELS_14["SKMS"][ia])) / (LN2 / edf_T_A[nuc]["SKMS"] + LN2 / tsf_kz + LN2 / t_alpha_VSS89(Z, N, MASS_MODELS_14["SKMS"][ia]))
            bb_hfb_275 = (1.0 / (7.1 * 3600.0)) / (1.0 / (7.1 * 3600.0) + 1.0 / tsf_kz)
            bb_m19_275 = (1.0 / PUB_BETA_T12["Moller2019"]["275Rf"]) / (1.0 / PUB_BETA_T12["Moller2019"]["275Rf"] + 1.0 / tsf_kz)
            bb_frdm_275 = (1.0 / 1200.0) / (1.0 / 1200.0 + 1.0 / tsf_kz)
            print(f"    275Rf SkM* VSS89 b_alpha = {100*ba_vss_skms:.2f}%")
            print(f"    275Rf FRLDM+KZ12 benchmarks: HFB (7.1h) b_beta={100*bb_hfb_275:.1f}%, b_SF={100*(1-bb_hfb_275):.1f}% | Mol19 (4.11h) b_beta={100*bb_m19_275:.1f}%, b_SF={100*(1-bb_m19_275):.1f}% | FRDM (20m) b_beta={100*bb_frdm_275:.1f}%, b_SF={100*(1-bb_frdm_275):.1f}%")
            log_hfb = math.log10(7.1 * 3600.0)
            log_frdm = math.log10(20.0 * 60.0)
            assert lA.mean() - sigA_tot < log_frdm < log_hfb < lA.mean() + sigA_tot
            assert lB.mean() - sigB_tot < log_frdm < log_hfb < lB.mean() + sigB_tot
            assert max(b_alphas_max) < 0.04 and max(b_alphas_max[1:]) < 1e-3
            delta_logT = log_hfb - log_frdm
            sig_req = delta_logT / 2.0
            q_thresh_A = math.sqrt(max(sig_req ** 2 - 0.45 ** 2 - 0.11 ** 2, 0.0)) / elas_A
            q_thresh_B = math.sqrt(max(sig_req ** 2 - 0.45 ** 2 - 0.11 ** 2, 0.0)) / elas_B
            print(f"    Model-dependent 2-sigma distinguishability threshold (7.1h vs 20min = {delta_logT:.3f} dex -> sig_tot < {sig_req:.3f} dex):")
            print(f"      Assuming direct deformed pnQRPA eliminates sig_extrap and achieves sig_NME=0.45 dex: need sig(Q_b) < {q_thresh_A:.2f} MeV (A) / {q_thresh_B:.2f} MeV (B)")

    # --- CHECK 4: Forensic Audit of Holmbeck et al. (2023) FRDM Rates (Request 1) ---
    print("\n[4] Forensic Audit of Holmbeck et al. (2023) FRDM Appendix Rates (Request 1):")
    # Verify FRDM snapshot interval ratios first (7.5h, 24h, 7d, 30d -> dt12/dt23 = 0.11458, dt34/dt23 = 3.8333):
    for nuc in ("268Rf", "269Rf", "270Rf"):
        d = HOLMBECK_FRDM_TAB[nuc]
        L12 = math.log(d["7h"][0] / d["1d"][0])
        L23 = math.log(d["1d"][0] / d["1w"][0])
        s = f"    FRDM {nuc}: L12/L23 = {L12/L23:.4f} (exact 7.5h/24h/7d = {(16.5/24)/6:.4f})"
        if "1m" in d:
            L34 = math.log(d["1w"][0] / d["1m"][0])
            s += f", L34/L23 = {L34/L23:.4f} (exact 23/6 = {23/6:.4f})"
        print(s)
        assert abs(L12 / L23 - (16.5 / 24.0) / 6.0) < 0.006

    # Invert the 5 FRDM Rf/Db beta-decay half-lives from Holmbeck Tables 1 & 2 (with dt12 = 16.5 h):
    Tsf_273Rf_h = t_sf_KZ12(104, 273) / 3600.0
    Tsf_273Db_h = t_sf_KZ12(105, 273) / 3600.0
    Tsf_275Rf_s = t_sf_KZ12(104, 275)
    Tsf_275Db_s = t_sf_KZ12(105, 275)
    Tsf_278Rf_h = t_sf_KZ12(104, 278) / 3600.0
    Tsf_271Rf_h = t_sf_KZ12(104, 271) / 3600.0

    # (a) 275Rf from secular eq X(275Db)/X(275Rf) = 4.64e-12 / 5.45e-12 = 0.8514 at 7.5h
    r_275_frdm = HOLMBECK_FRDM_TAB["275Db"]["7h"][0] / HOLMBECK_FRDM_TAB["275Rf"]["7h"][0]
    lam_b_275_mol03db = (r_275_frdm / (1.0 + r_275_frdm)) * (LN2 / Tsf_275Db_s + LN2 / 24929.0 - LN2 / Tsf_275Rf_s)
    lam_b_275_sfonly  = (r_275_frdm / (1.0 + r_275_frdm)) * (LN2 / Tsf_275Db_s - LN2 / Tsf_275Rf_s)
    tb_275_frdm_min_lo = LN2 / lam_b_275_mol03db / 60.0
    tb_275_frdm_min_hi = LN2 / lam_b_275_sfonly / 60.0
    # (b) 278Rf from 7.5h -> 24h decay (Bf=4.373 MeV -> T_SF = 63.64 h)
    Ttot_278 = 16.5 * LN2 / math.log(HOLMBECK_FRDM_TAB["278Rf"]["7h"][0] / HOLMBECK_FRDM_TAB["278Rf"]["1d"][0])
    Tb_278_frdm = 1.0 / (1.0 / Ttot_278 - 1.0 / Tsf_278Rf_h)
    # (c) 273Db from 273Sg/273Db secular eq (T_SF(273Sg) = 322.0 s)
    r_sg_db_frdm = HOLMBECK_FRDM_TAB["273Sg"]["1d"][0] / HOLMBECK_FRDM_TAB["273Db"]["1d"][0]
    lam_b_273db_frdm = r_sg_db_frdm * (LN2 / (322.0 / 3600.0) - LN2 / Tsf_273Db_h) / (1.0 + r_sg_db_frdm)
    Tb_273db_frdm = LN2 / lam_b_273db_frdm
    # (d) 273Rf from 7.5h -> 24h decay (dt=16.5 h) AND from Db/Rf(7.5h) = 0.7992
    L1_273_frdm = math.log(HOLMBECK_FRDM_TAB["273Rf"]["7h"][0] / HOLMBECK_FRDM_TAB["273Rf"]["1d"][0]) / 16.5
    Tb_273rf_frdm_dt = LN2 / (L1_273_frdm - LN2 / Tsf_273Rf_h)
    L2_273_frdm = LN2 / Tsf_273Db_h + lam_b_273db_frdm
    lb_273rf_t1 = brentq(lambda lb: (lb / (LN2 / Tsf_273Rf_h + lb - L2_273_frdm)) * (math.exp((LN2 / Tsf_273Rf_h + lb - L2_273_frdm) * 7.5) - 1.0)
                         - (HOLMBECK_FRDM_TAB["273Db"]["7h"][0] / HOLMBECK_FRDM_TAB["273Rf"]["7h"][0]), 1e-5, 2.0)
    Tb_273rf_frdm_t1 = LN2 / lb_273rf_t1
    # (e) 271Rf from Db/Rf(7.5h) = 5507 with T_tot(271Db) = 6.769 h (from 271Db 7.5h -> 24h)
    Ttot_271db = 16.5 * LN2 / math.log(HOLMBECK_FRDM_TAB["271Db"]["7h"][0] / HOLMBECK_FRDM_TAB["271Db"]["1d"][0])
    L2_271 = LN2 / Ttot_271db
    r_271_obs = HOLMBECK_FRDM_TAB["271Db"]["7h"][0] / HOLMBECK_FRDM_TAB["271Rf"]["7h"][0]
    lb_271_obs = brentq(lambda lb: (lb / (LN2 / Tsf_271Rf_h + lb - L2_271)) * (math.exp((LN2 / Tsf_271Rf_h + lb - L2_271) * 7.5) - 1.0) - r_271_obs, 1e-4, 5.0)
    Tb_271rf_frdm = LN2 / lb_271_obs
    def pred_271(tb_h):
        lb = LN2 / tb_h; L1 = lb + LN2 / Tsf_271Rf_h
        return (lb / (L1 - L2_271)) * (math.exp((L1 - L2_271) * 7.5) - 1.0)
    r_271_mol03 = pred_271(PUB_BETA_T12["Moller2003"]["271Rf"] / 3600.0)
    r_271_mol19 = pred_271(PUB_BETA_T12["Moller2019"]["271Rf"] / 3600.0)

    print(f"    275Rf: Holmbeck-FRDM Table 1 = {tb_275_frdm_min_lo:.1f}-{tb_275_frdm_min_hi:.1f} min (prose 20 min) | Mol03 = 24.9 min | Mol19 = 246.7 min (4.11 h)")
    print(f"    278Rf: Holmbeck-FRDM T1->T2  = {Tb_278_frdm:.2f} h | Mol03 = {PUB_BETA_T12['Moller2003']['278Rf']/3600:.2f} h | Mol19 = {PUB_BETA_T12['Moller2019']['278Rf']/3600:.2f} h")
    print(f"    273Db: Holmbeck-FRDM Sg/Db   = {Tb_273db_frdm:.2f} h | Mol03 = {PUB_BETA_T12['Moller2003']['273Db']/3600:.2f} h | Mol19 = {PUB_BETA_T12['Moller2019']['273Db']/3600:.1f} h")
    print(f"    271Rf: Holmbeck-FRDM Db/Rf   = {Tb_271rf_frdm:.2f} h (obs ratio {r_271_obs:.0f} vs Mol03 pred {r_271_mol03:.0f}, Mol19 pred {r_271_mol19:.2f}) | Mol03 = 0.60 h | Mol19 = 16.82 h")
    print(f"    273Rf: Holmbeck-FRDM         = {Tb_273rf_frdm_t1:.2f} h (T1 Db/Rf) / {Tb_273rf_frdm_dt:.2f} h (T1->T2) | Mol03 = 12.47 h | Mol19 = 7.66 h")
    # Phase-space ratio FRDM95 / FRDM12 for 275Rf, 271Rf, 273Db:
    ps_275 = f1_exact(105, 275, 1.720) / f1_exact(105, 275, 0.990)
    ps_271 = f1_exact(105, 271, 0.800) / f1_exact(105, 271, 0.430)
    ps_273db = f1_exact(106, 273, 0.730) / f1_exact(106, 273, 0.210)
    print(f"    Phase-space ratio f1(FRDM95)/f1(FRDM12): 275Rf={ps_275:.2f}x, 271Rf={ps_271:.2f}x, 273Db={ps_273db:.1f}x")
    assert 19.5 < tb_275_frdm_min_lo < 21.0 and abs(Tb_278_frdm - 3.04) < 0.1 and abs(Tb_273db_frdm - 13.6) < 0.5 and r_271_mol19 < 1.0

    # --- CHECK 5: Forensic Audit of Holmbeck HFB Snapshot Time t2 & 273Rf Baseline Sensitivity (Request 2) ---
    print("\n[5] Forensic Audit of Holmbeck et al. (2023) HFB Snapshot Time t2 & 273Rf Sensitivity (Request 2):")
    # Six independent clocks proving HFB data_1day.tex is near t2 ~ 30.3-31.0 h (NOT 24.0 h):
    ln_273 = math.log(HOLMBECK_HFB_TAB["273Rf"]["7h"][0] / HOLMBECK_HFB_TAB["273Rf"]["1d"][0])
    ln_275 = math.log(HOLMBECK_HFB_TAB["275Rf"]["7h"][0] / HOLMBECK_HFB_TAB["275Rf"]["1d"][0])
    lsf_273 = LN2 / Tsf_273Rf_h
    lsf_275 = LN2 / (Tsf_275Rf_s / 3600.0)
    # 273Db total rate from verified T_SF(8.200 h) + exact transient-eq T_beta(55.62 h from 273Sg/273Db = 1.63e-3):
    r_sg_db_hfb = HOLMBECK_HFB_TAB["273Sg"]["1d"][0] / HOLMBECK_HFB_TAB["273Db"]["1d"][0]
    lam_b_273db_hfb = r_sg_db_hfb * (LN2 / (322.0 / 3600.0) - LN2 / Tsf_273Db_h) / (1.0 + r_sg_db_hfb)
    Tb_273db_hfb = LN2 / lam_b_273db_hfb
    L2_273_hfb = LN2 / Tsf_273Db_h + lam_b_273db_hfb
    Ttot_273db_hfb = LN2 / L2_273_hfb

    # Clock 1: 275Rf with Holmbeck's explicit T_beta = 7.1 h
    t2_clk1 = 7.5 + ln_275 / (LN2 / 7.1 + lsf_275)
    # Clock 2: 273Db pure-decay strict lower bound (zero feeding from 273Rf)
    ln_273db = math.log(HOLMBECK_HFB_TAB["273Db"]["7h"][0] / HOLMBECK_HFB_TAB["273Db"]["1d"][0])
    t2_clk2_min = 7.5 + ln_273db / L2_273_hfb
    db_unfed_24h = HOLMBECK_HFB_TAB["273Db"]["7h"][0] * math.exp(-L2_273_hfb * 16.5)
    db_unfed_pct = 100.0 * (db_unfed_24h / HOLMBECK_HFB_TAB["273Db"]["1d"][0] - 1.0)
    # Clock 3: 273Rf pure-SF strict upper bound & Table-1-only (t1=7.5h, zero t2 dependence) Db/Rf inversion
    t2_clk3_max = 7.5 + ln_273 / lsf_273
    r_db_rf_75_obs = HOLMBECK_HFB_TAB["273Db"]["7h"][0] / HOLMBECK_HFB_TAB["273Rf"]["7h"][0]
    lb_273_t1only = brentq(lambda lb: (lb / (lsf_273 + lb - L2_273_hfb)) * (math.exp((lsf_273 + lb - L2_273_hfb) * 7.5) - 1.0) - r_db_rf_75_obs, 1e-6, 1.0)
    Tb_273_t1only = LN2 / lb_273_t1only
    t2_clk3_t1 = 7.5 + ln_273 / (lsf_273 + lb_273_t1only)
    # Also check Table-1-only Db/Rf inversion when starting from precursor 273No (742s) -> 273Lr (238s) -> 273Rf -> 273Db:
    def _db_rf_from_no(tb_h):
        lb_tmp, lsf_tmp, la_tmp = baseline_rates(tb_273rf_h=tb_h)
        X0_tmp = np.zeros(NS); X0_tmp[IDX[(102,273)]] = 1.0
        X_tmp = expm(build_M(lb_tmp, lsf_tmp, la_tmp) * (7.5 * 3600.0)) @ X0_tmp
        return float(X_tmp[IDX[(105,273)]] / X_tmp[IDX[(104,273)]])
    Tb_273_t1_from_no = brentq(lambda th: _db_rf_from_no(th) - r_db_rf_75_obs, 5.0, 500.0)
    # Clock 4: Model-independent L12/L23 ratios for pure-decay HFB nuclides
    hfb_ratios_12_23 = []
    for nuc in ("268Rf", "270Rf", "271Rf", "279Sg"):
        d = HOLMBECK_HFB_TAB[nuc]
        hfb_ratios_12_23.append((nuc, math.log(d["7h"][0]/d["1d"][0]) / math.log(d["1d"][0]/d["1w"][0])))
    # Clock 5: Appendix sum(Qdot_max)/(0.01 M_sun) vs Holmbeck Fig. 2 superheavy excess
    ts_fig2 = np.logspace(-1, 1.5, 4000)
    exc_fig2 = f2_all(ts_fig2) - bg_lt104(ts_fig2)
    t_match_7h = float(ts_fig2[int(np.argmin(np.abs(exc_fig2 - HOLMBECK_HFB_QTOT["7h"] / (0.01 * M_SUN))))]) * 24.0
    t_match_1d = float(ts_fig2[int(np.argmin(np.abs(exc_fig2 - HOLMBECK_HFB_QTOT["1d"] / (0.01 * M_SUN))))]) * 24.0
    exc_24h = float(f2_all(1.0) - bg_lt104(1.0))
    ratio_fig2_24h = exc_24h / (HOLMBECK_HFB_QTOT["1d"] / (0.01 * M_SUN))
    # Clock 6: Model-independent thermalization ratio f_th(1d)/f_th(7h) = (Qdot/X)_1d / (Qdot/X)_7h
    # Calibrate Kasen & Barnes (2019) alpha timescale t_th,alpha from 7.5h -> 30d (high S/N):
    r_a_30d_hfb = (HOLMBECK_HFB_TAB["269Db"]["1m"][1]/HOLMBECK_HFB_TAB["269Db"]["1m"][0]) / (HOLMBECK_HFB_TAB["269Db"]["7h"][1]/HOLMBECK_HFB_TAB["269Db"]["7h"][0])
    t_th_a_hfb = (r_a_30d_hfb * 30.0 - 7.5 / 24.0) / (1.0 - r_a_30d_hfb)
    fth_a_hfb_list = [(HOLMBECK_HFB_TAB[k]["1d"][1]/HOLMBECK_HFB_TAB[k]["1d"][0]) / (HOLMBECK_HFB_TAB[k]["7h"][1]/HOLMBECK_HFB_TAB[k]["7h"][0]) for k in ("268Rf", "269Db")]
    fth_a_hfb = float(np.mean(fth_a_hfb_list))
    t2_clk6_a_vals = [((1.0 + (7.5/24.0)/t_th_a_hfb) / r - 1.0) * t_th_a_hfb * 24.0 for r in fth_a_hfb_list]
    t2_clk6_a_mean = ((1.0 + (7.5/24.0)/t_th_a_hfb) / fth_a_hfb - 1.0) * t_th_a_hfb * 24.0
    fth_a_frdm = float(np.mean([(HOLMBECK_FRDM_TAB[k]["1d"][1]/HOLMBECK_FRDM_TAB[k]["1d"][0]) / (HOLMBECK_FRDM_TAB[k]["7h"][1]/HOLMBECK_FRDM_TAB[k]["7h"][0]) for k in ("268Rf", "269Rf", "271Db")]))
    fth_f_hfb = float(np.mean([(HOLMBECK_HFB_TAB[k]["1d"][1]/HOLMBECK_HFB_TAB[k]["1d"][0]) / (HOLMBECK_HFB_TAB[k]["7h"][1]/HOLMBECK_HFB_TAB[k]["7h"][0])
                               for k in ("269Rf","270Rf","271Rf","273Rf","275Rf","273Db","275Db","275Sg","279Sg","281Sg")]))
    fth_f_frdm = float(np.mean([(HOLMBECK_FRDM_TAB[k]["1d"][1]/HOLMBECK_FRDM_TAB[k]["1d"][0]) / (HOLMBECK_FRDM_TAB[k]["7h"][1]/HOLMBECK_FRDM_TAB[k]["7h"][0])
                                for k in ("267Rf","270Rf","273Rf","273Db","273Sg")]))

    print(f"    Clock 1 (275Rf explicit T_b=7.1 h):               t2 = {t2_clk1:.2f} h (1.280 d)")
    print(f"    Clock 2 (273Db pure-decay floor, T_b={Tb_273db_hfb:.2f} h, T_tot={Ttot_273db_hfb:.3f} h): t2 >= {t2_clk2_min:.2f} h (at 24h unfed Db={db_unfed_24h:.2e} vs obs 3.50e-5, +{db_unfed_pct:.1f}%!)")
    print(f"    Clock 3 (273Rf pure-SF ceiling & T1 Db/Rf={r_db_rf_75_obs:.4f}): t2 <= {t2_clk3_max:.2f} h; T1-only T_b={Tb_273_t1only:.2f} h -> t2 = {t2_clk3_t1:.2f} h (273No-start: {Tb_273_t1_from_no:.2f} h)")
    print(f"    Clock 4 (HFB L12/L23 ratios vs FRDM 0.1146):      " + ", ".join(f"{k}={v:.4f}" for k, v in hfb_ratios_12_23) + " (1.55-1.67x FRDM -> t2 ~ 30.7-32.4 h)")
    print(f"    Clock 5 (Sum Qdot/0.01Msun vs Fig.2 excess):      Table 1 -> {t_match_7h:.2f} h; Table 2 -> {t_match_1d:.2f} h (Fig.2 at 24h is {ratio_fig2_24h:.2f}x above Table 2)")
    print(f"    Clock 6 (Thermalization drop 1-f_th(1d)/f_th(7h)): alpha HFB={1-fth_a_hfb:.4f} vs FRDM={1-fth_a_frdm:.4f} ({(1-fth_a_hfb)/(1-fth_a_frdm):.2f}x; t_th,a={t_th_a_hfb:.1f} d -> t2={t2_clk6_a_mean:.1f} h [{min(t2_clk6_a_vals):.1f}-{max(t2_clk6_a_vals):.1f} h]); fiss HFB={1-fth_f_hfb:.4f} vs FRDM={1-fth_f_frdm:.4f} ({(1-fth_f_hfb)/(1-fth_f_frdm):.2f}x)")
    assert 30.6 < t2_clk1 < 30.8 and t2_clk2_min > 28.0 and abs(Tb_273_t1only - 75.1) < 0.5 and abs(t2_clk3_t1 - 30.35) < 0.05

    # Exact t2 inversion table & full coupled Bateman sensitivity sweep across t2 = 24.0 .. 31.21 h!
    t_grid = np.logspace(math.log10(0.02), math.log10(20.0), 300)
    val_ts = [0.1, 0.2, 0.3125, 0.5, 1.0, 1.378, 2.5, 4.0, 7.0, 10.0, 15.0]
    t_w = (t_grid >= 3.0 / 24.0) & (t_grid <= 5.0)
    log_t = np.log(t_grid[t_w])
    Q1_273, Q2_273 = Q_SF_SYM[(104,273)], Q_SF_SYM[(105,273)]

    print("\n    Complete Snapshot-Time Inversion & Coupled Bateman 273Rf Sensitivity Sweep:")
    print(f"    {'t2[h]':>6s} {'Tb273[h]':>8s} {'b_b(%)':>7s} {'Tb275[h]':>8s} {'Db/Rf7.5':>8s} {'Db(t2)':>9s} | {'Pk1(h,x)':>12s} {'S_ch(24h)':>9s} {'S_tot(1d)':>9s} {'int|S|':>7s} {'F2max%':>7s} {'Mol19_1d':>8s} {'Mkt_1d':>7s}")
    sweep_map = {}
    for t2_val in [24.0, 28.0, 30.0, 30.35, 30.71, 31.0, 31.2068]:
        dt = t2_val - 7.5
        L1_273 = ln_273 / dt
        lb_273 = max(L1_273 - lsf_273, 0.0)
        tb_273 = LN2 / lb_273 if lb_273 > 1e-10 else float("inf")
        bb_273 = lb_273 / L1_273 if lb_273 > 0 else 0.0
        L1_275 = ln_275 / dt
        tb_275 = LN2 / (L1_275 - lsf_275)
        if lb_273 > 1e-10:
            db_rf_75 = (lb_273 / (L1_273 - L2_273_hfb)) * (math.exp((L1_273 - L2_273_hfb) * 7.5) - 1.0)
            db_t2 = HOLMBECK_HFB_TAB["273Db"]["7h"][0] * math.exp(-L2_273_hfb * dt) + HOLMBECK_HFB_TAB["273Rf"]["7h"][0] * (lb_273 / (L1_273 - L2_273_hfb)) * (math.exp(-L2_273_hfb * dt) - math.exp(-L1_273 * dt))
        else:
            db_rf_75 = 0.0
            db_t2 = HOLMBECK_HFB_TAB["273Db"]["7h"][0] * math.exp(-L2_273_hfb * dt)

        # Full network with this baseline Tb(273Rf) (holding 275Rf at Holmbeck's stated 7.1 h):
        lb_sw, lsf_sw, la_sw = baseline_rates(tb_273rf_h=tb_273)
        X0_sw = calibrate_X0(lb_sw, lsf_sw, la_sw, "Rf")
        X0_sw_no = calibrate_X0(lb_sw, lsf_sw, la_sw, "No")
        eps_sw, _ = eval_heating_grid(t_grid, X0_sw, lb_sw, lsf_sw, la_sw)
        s_sw = summarize_feature(t_grid, eps_sw)
        f2_maxdev = 100.0 * max(abs(float(np.interp(td, t_grid, eps_sw)) / float(f2_all(td) - bg_lt104(td)) - 1.0) for td in val_ts)
        if abs(t2_val - 24.0) < 1e-6:
            lb_both = dict(lb_sw); lb_both[(104,275)] = LN2 / (tb_275 * 3600.0)
            X0_both = calibrate_X0(lb_both, lsf_sw, la_sw, "Rf")
            eps_both, _ = eval_heating_grid(t_grid, X0_both, lb_both, lsf_sw, la_sw)
            f2_both_24h = 100.0 * max(abs(float(np.interp(td, t_grid, eps_both)) / float(f2_all(td) - bg_lt104(td)) - 1.0) for td in val_ts)

        # Exact 2-step chain sensitivity (using SF-only 273Db = 8.20 h for theorem match) & full network Jacobian:
        if math.isfinite(tb_273):
            lb1_s = LN2 / (tb_273 * 3600.0); lsf1_s = LN2 / (Tsf_273Rf_h * 3600.0); lsf2_s = LN2 / (Tsf_273Db_h * 3600.0)
            L1s = lb1_s + lsf1_s; L2s = lsf2_s; t24 = 24.0 * 3600.0
            P = lsf1_s*Q1_273*math.exp(-L1s*t24) + lsf2_s*Q2_273*(lb1_s/(L2s-L1s))*(math.exp(-L1s*t24) - math.exp(-L2s*t24))
            dP = -t24*lsf1_s*Q1_273*math.exp(-L1s*t24) + lsf2_s*Q2_273*((L2s-lsf1_s)/((L2s-L1s)**2)*(math.exp(-L1s*t24)-math.exp(-L2s*t24)) - (lb1_s*t24/(L2s-L1s))*math.exp(-L1s*t24))
            S_ch = lb1_s * dP / P
            d_fd = 1e-3
            lbp, lbm = dict(lb_sw), dict(lb_sw)
            lbp[(104,273)] *= math.exp(d_fd); lbm[(104,273)] *= math.exp(-d_fd)
            ep_p, _ = eval_heating_grid(t_grid, X0_sw_no, lbp, lsf_sw, la_sw)
            ep_m, _ = eval_heating_grid(t_grid, X0_sw_no, lbm, lsf_sw, la_sw)
            Sn = (np.log(ep_p) - np.log(ep_m)) / (2.0 * d_fd)
            S1d = float(np.interp(1.0, t_grid, Sn))
            intS = float(trapezoid(np.abs(Sn[t_w]), log_t))
        else:
            S_ch, S1d, intS = 0.0, 0.0, 0.0

        def r1d(tb_new_s):
            lb2 = dict(lb_sw); lb2[(104,273)] = LN2 / tb_new_s
            ep2, _ = eval_heating_grid(t_grid, X0_sw, lb2, lsf_sw, la_sw)
            return summarize_feature(t_grid, ep2)["pts"][1] / s_sw["pts"][1]
        rmol, rmkt = r1d(PUB_BETA_T12["Moller2019"]["273Rf"]), r1d(PUB_BETA_T12["Marketin16"]["273Rf"])
        tb_s = f"{tb_273:8.2f}" if math.isfinite(tb_273) else "     inf"
        pk1_s = f"{s_sw['tp1_h']:4.2f}h({s_sw['b1']:4.2f}x)"
        print(f"    {t2_val:6.2f} {tb_s} {100*bb_273:6.2f}% {tb_275:8.2f} {db_rf_75:8.4f} {db_t2:9.2e} | {pk1_s:>12s} {S_ch:+9.4f} {S1d:+9.4f} {intS:7.4f} {f2_maxdev:6.1f}% {rmol:7.3f}x {rmkt:6.3f}x")
        sweep_map[round(t2_val, 2)] = (tb_273, bb_273, tb_275, S_ch, S1d, intS, f2_maxdev, rmol, rmkt)
    print(f"    Note: Setting BOTH 273Rf (6.41 h) & 275Rf (4.39 h) to their t2=24.0 h inversions worsens Fig. 2 max dev to {f2_both_24h:.1f}%.")

    # Assertions matching reviewer's arithmetic and our forensic findings:
    assert abs(sweep_map[24.0][0] - 6.41) < 0.05 and abs(sweep_map[24.0][2] - 4.39) < 0.05
    assert sweep_map[24.0][6] > 45.0 and f2_both_24h > 65.0  # t2=24h fails Fig. 2 by ~50% (69% if both inverted)!
    assert abs(sweep_map[30.0][0] - 52.2) < 0.5 and abs(sweep_map[30.35][0] - 74.65) < 0.6 and abs(sweep_map[30.71][0] - 130.81) < 0.5 and sweep_map[31.0][0] > 300.0
    assert sweep_map[30.35][6] < 10.0 and sweep_map[30.71][6] < 11.5

    # --- CHECK 6: KZ12 SF Rates vs Ross et al. (2026) Table 2, Holmbeck Table 1, & Two-Step Theorem ---
    print("\n[6] Verification of KZ12+FRLDM2015 vs Ross et al. (2026) Table 2, Holmbeck Table 1 & Two-Step Theorem:")
    max_rel = max(abs(t_sf_KZ12(Z, A) / t_ross - 1.0) for (Z, A), t_ross in ROSS_2026_T2.items())
    print(f"    Max relative error across all 8 KZ nuclides in Ross 2026 Table 2: {100*max_rel:.2f}% (< 0.5%)")
    assert max_rel < 0.005
    h_sf_errs = []
    for nm, Z, A, tbl in [
        ("270Rf",104,270,HOLMBECK_HFB_TAB), ("271Rf",104,271,HOLMBECK_HFB_TAB),
        ("273Rf",104,273,HOLMBECK_HFB_TAB), ("275Rf",104,275,HOLMBECK_HFB_TAB),
        ("273Db",105,273,HOLMBECK_HFB_TAB), ("275Db",105,275,HOLMBECK_HFB_TAB),
        ("275Sg",106,275,HOLMBECK_HFB_TAB), ("279Sg",106,279,HOLMBECK_HFB_TAB),
        ("281Sg",106,281,HOLMBECK_HFB_TAB), ("278Rf",104,278,HOLMBECK_FRDM_TAB),
    ]:
        X_obs, Q_obs = tbl[nm]["7h"]
        Q_pred = (X_obs / A) * N_A * (LN2 / t_sf_KZ12(Z, A)) * Q_SF_SYM[(Z, A)] * MEV_TO_ERG * f_th_SF(7.5 * 3600.0) * (0.010 * M_SUN)
        h_sf_errs.append(abs(Q_obs / Q_pred - 1.0))
    print(f"    Max relative error on Holmbeck Table 1 Qdot_max/X across 10 shared SF nuclides (incl. 278Rf): {100*max(h_sf_errs):.2f}% (< 0.5%)")
    assert max(h_sf_errs) < 0.005

    for lbl, Tb1_h, Tsf1_h, Tsf2_h, Q1, Q2 in [
        ("A=275 (275Rf->275Db, Tb=7.1h)", 7.1, 13.78033, 560.9 / 3600.0, 269.30, 274.15),
        ("A=273 (273Rf->273Db, Tb=75h)", 75.0, 2.79772, 8.20006, 272.64, 278.99),
        ("A=273 (273Rf->273Db, Tb=130.81h)", 130.81, 2.79772, 8.20006, 272.64, 278.99),
    ]:
        lb1 = LN2 / (Tb1_h * 3600.0); lsf1 = LN2 / (Tsf1_h * 3600.0); lsf2 = LN2 / (Tsf2_h * 3600.0)
        def P_sf(lb, t):
            L1 = lb + lsf1; L2 = lsf2
            return lsf1 * Q1 * math.exp(-L1 * t) + lsf2 * Q2 * (lb / (L2 - L1)) * (math.exp(-L1 * t) - math.exp(-L2 * t))
        def S_exact(lb, t):
            L1 = lb + lsf1; L2 = lsf2
            P = P_sf(lb, t)
            dP = (-t * lsf1 * Q1 * math.exp(-L1 * t)
                  + lsf2 * Q2 * ((L2 - lsf1) / ((L2 - L1) ** 2) * (math.exp(-L1 * t) - math.exp(-L2 * t))
                                 - (lb * t / (L2 - L1)) * math.exp(-L1 * t)))
            return lb * dP / P
        t_24 = 24.0 * 3600.0
        s_ex = S_exact(lb1, t_24)
        eps = 1e-6
        s_fd = (math.log(P_sf(lb1 * math.exp(eps), t_24)) - math.log(P_sf(lb1 * math.exp(-eps), t_24))) / (2 * eps)
        assert abs(s_ex - s_fd) < 1e-8
        print(f"    {lbl:<32s}: S_beta(24h) = {s_ex:+.6f} (FD diff = {abs(s_ex - s_fd):.1e})")
        if "275" in lbl:
            t_star_h = (1.0 / (lb1 + lsf1)) / 3600.0
            print(f"      Fast-daughter turnover time t* = 1/(lam_b1 + lam_sf1) = {t_star_h:.2f} h")
            assert abs(t_star_h - 6.76) < 0.05

    # --- CHECK 7: Full Coupled 33-Nuclide Network, Rate Substitutions, & 14-EDF Ensemble ---
    lam_b0, lam_sf0, lam_a0 = baseline_rates(tb_273rf_h=75.0)
    X0_rf = calibrate_X0(lam_b0, lam_sf0, lam_a0, "Rf")
    X0_no = calibrate_X0(lam_b0, lam_sf0, lam_a0, "No")
    eps0, by_A0 = eval_heating_grid(t_grid, X0_rf, lam_b0, lam_sf0, lam_a0)
    t_chk = np.array([3.0 / 24.0, 7.5 / 24.0, 1.0, 4.0, 15.0])
    eps_expm, _ = eval_heating_grid(t_chk, X0_rf, lam_b0, lam_sf0, lam_a0, use_expm=True)
    eps_radau_exact, _ = eval_heating_grid(t_chk, X0_rf, lam_b0, lam_sf0, lam_a0, use_expm=False)
    ode_err = float(np.max(np.abs(eps_radau_exact / eps_expm - 1.0)))
    assert ode_err < 1e-8
    s0 = summarize_feature(t_grid, eps0)

    print("\n[7] Coupled 33-Nuclide Network Validation, Peak Attribution & Scenarios (Nominal 75 h 273Rf Baseline):")
    print(f"    Radau ODE vs exact expm(M*t) max rel diff: {ode_err:.2e}")
    ratios = [float(np.interp(td, t_grid, eps0)) / float(f2_all(td) - bg_lt104(td)) for td in val_ts]
    print(f"    Max deviation from Holmbeck Fig.2 (2.4h..15d): {100*max(abs(r-1) for r in ratios):.1f}% (< 10%)")
    assert all(0.88 < r < 1.08 for r in ratios)

    f275_75h = float(np.interp(7.5 / 24.0, t_grid, by_A0[275]) / np.interp(7.5 / 24.0, t_grid, eps0))
    f273_75h = float(np.interp(7.5 / 24.0, t_grid, by_A0[273]) / np.interp(7.5 / 24.0, t_grid, eps0))
    f277_75h = float(np.interp(7.5 / 24.0, t_grid, by_A0[277]) / np.interp(7.5 / 24.0, t_grid, eps0))
    f273_277_75h = f275_75h + f273_75h + f277_75h
    f273_277_1d = sum(float(np.interp(1.0, t_grid, by_A0[A])) for A in (273, 275, 277)) / float(np.interp(1.0, t_grid, eps0))
    tp2_d = s0["tp2_d"]
    f273_277_pk2 = sum(float(np.interp(tp2_d, t_grid, by_A0[A])) for A in (273, 275, 277)) / float(np.interp(tp2_d, t_grid, eps0))
    f271_pk2 = float(np.interp(tp2_d, t_grid, by_A0[271]) / np.interp(tp2_d, t_grid, eps0))
    f270_pk2 = float(np.interp(tp2_d, t_grid, by_A0[270]) / np.interp(tp2_d, t_grid, eps0))
    print(f"    Peak 1 ({s0['tp1_h']:.2f} h, {s0['b1']:.2f}x): A=273-277 at 7.5 h = {100*f273_277_75h:.1f}% (275:{100*f275_75h:.1f}%, 273:{100*f273_75h:.1f}%, 277:{100*f277_75h:.1f}%); at 1.0 d = {100*f273_277_1d:.1f}%")
    print(f"    Peak 2 ({s0['tp2_d']:.2f} d, {s0['b2']:.2f}x): A=273-277 = {100*f273_277_pk2:.3f}%, A=270-271 = {100*(f271_pk2+f270_pk2):.1f}% (271Rf:{100*f271_pk2:.1f}%, 270Rf:{100*f270_pk2:.1f}%)")
    assert f273_277_75h > 0.90 and f273_277_pk2 < 0.001 and (f271_pk2 + f270_pk2) > 0.98

    M0 = build_M(lam_b0, lam_sf0, lam_a0)
    X_75h = expm(M0 * (7.5 * 3600.0)) @ X0_rf
    r_db_rf_pred = X_75h[IDX[(105,275)]] / X_75h[IDX[(104,275)]]
    r_db_rf_obs = 9.90e-5 / 5.36e-3
    qdot_275db_005 = (9.90e-5 / 275.0) * N_A * lam_sf0[(105,275)] * Q_SF_SYM[(105,275)] * MEV_TO_ERG * f_th_SF(7.5 * 3600.0) * (0.005 * M_SUN)
    qdot_275rf_005 = (5.36e-3 / 275.0) * N_A * lam_sf0[(104,275)] * Q_SF_SYM[(104,275)] * MEV_TO_ERG * f_th_SF(7.5 * 3600.0) * (0.005 * M_SUN)
    qdot_273rf_005 = (1.98e-3 / 273.0) * N_A * lam_sf0[(104,273)] * Q_SF_SYM[(104,273)] * MEV_TO_ERG * f_th_SF(7.5 * 3600.0) * (0.005 * M_SUN)
    print(f"    Forensic Table-1: X(275Db)/X(275Rf) = {r_db_rf_pred:.5f} vs {r_db_rf_obs:.5f} ({100*(r_db_rf_pred/r_db_rf_obs-1):+.2f}%); Qdot/0.005Msun = {2.34e42/qdot_275db_005:.3f}x, {1.41e42/qdot_275rf_005:.3f}x, {2.60e42/qdot_273rf_005:.3f}x")
    assert abs(r_db_rf_pred / r_db_rf_obs - 1.0) < 0.01

    # Local Jacobian top channels
    delta = 1e-3
    print("\n    Local Sensitivity Jacobian (nominal 75 h 273Rf baseline):")
    for label, kind, nuc in [
        ("275Rf beta", "b", (104,275)), ("273Rf beta", "b", (104,273)),
        ("273No beta", "b", (102,273)), ("275Db beta", "b", (105,275)),
        ("271Rf SF", "sf", (104,271)),  ("273Rf SF", "sf", (104,273)), ("275Rf SF", "sf", (104,275)),
    ]:
        lb_p, lsf_p, la_p = dict(lam_b0), dict(lam_sf0), dict(lam_a0)
        lb_m, lsf_m, la_m = dict(lam_b0), dict(lam_sf0), dict(lam_a0)
        if kind == "b": lb_p[nuc] *= math.exp(delta); lb_m[nuc] *= math.exp(-delta)
        else: lsf_p[nuc] *= math.exp(delta); lsf_m[nuc] *= math.exp(-delta)
        ep, _ = eval_heating_grid(t_grid, X0_no, lb_p, lsf_p, la_p)
        em, _ = eval_heating_grid(t_grid, X0_no, lb_m, lsf_m, la_m)
        S = (np.log(ep) - np.log(em)) / (2 * delta)
        print(f"      {label:<12}: S(3h)={np.interp(0.125,t_grid,S):+.3f}, S(7.5h)={np.interp(0.3125,t_grid,S):+.3f}, S(1d)={np.interp(1.0,t_grid,S):+.3f}, max|S|={np.max(np.abs(S[t_w])):.3f}, int|S|dlnt={trapezoid(np.abs(S[t_w]),log_t):.3f}")

    # Rate-substitution scenarios (fixing Marketin 275Db -> beta-stable 1e40 per supplemental table!)
    def run_sc(ov_b=None, ov_sf=None, start_no=False):
        lb, lsf, la = dict(lam_b0), dict(lam_sf0), dict(lam_a0)
        if ov_b:
            for k, T in ov_b.items(): lb[k] = LN2 / T if (math.isfinite(T) and T < 1e30) else 0.0
        if ov_sf:
            for k, T in ov_sf.items(): lsf[k] = LN2 / T if (math.isfinite(T) and T < 1e30) else 0.0
        ep, _ = eval_heating_grid(t_grid, X0_no if start_no else X0_rf, lb, lsf, la)
        return summarize_feature(t_grid, ep)

    med_A_273 = float(np.median([v for v in edf_T_A["273Rf"].values() if math.isfinite(v)]))
    med_A_275 = float(np.median([v for v in edf_T_A["275Rf"].values() if math.isfinite(v)]))
    med_B_273 = float(np.median([v for v in edf_T_B["273Rf"].values() if math.isfinite(v)]))
    med_B_275 = float(np.median([v for v in edf_T_B["275Rf"].values() if math.isfinite(v)]))

    sc_list = [
        ("Baseline HFB (275=7.1h, 273=75h)", {}, {}, False),
        ("275Rf -> Holmbeck FRDM (20 min)", {(104,275): 1200.0}, {}, False),
        ("275Rf -> Moller 2019 (4.11 h)", {(104,275): 1.4805e4}, {}, False),
        ("275Rf -> SF-floor limit (inf)", {(104,275): 1e40}, {}, False),
        ("273Rf -> Moller 2019 (7.66 h)", {(104,273): 2.7574e4}, {}, False),
        ("273Rf -> EDF Med A (2.41 h)", {(104,273): med_A_273}, {}, False),
        ("273Rf -> Marketin D3C* (26.4 s)", {(104,273): 26.38}, {}, False),
        ("BOTH 273,275Rf -> Moller 2019", {(104,273): 2.7574e4, (104,275): 1.4805e4}, {}, False),
        ("BOTH 273,275Rf -> EDF Med A", {(104,273): med_A_273, (104,275): med_A_275}, {}, False),
        ("BOTH 273,275Rf -> EDF Med B", {(104,273): med_B_273, (104,275): med_B_275}, {}, False),
        ("ALL A=273-277 Rf+Db -> Marketin", {(104,273): 26.38, (105,273): 525.4, (104,275): 1.309, (105,275): 1e40, (104,277): 1e40, (105,277): 1e40}, {}, False),
        ("NEIGHBOR: 271Rf beta=16.8h (Mol19)", {(104,271): 6.0534e4}, {}, False),
        ("NEIGHBOR: 275No=3.48h(PC1)+275Rf=20m", {(102,275): 1.2521e4, (104,275): 1200.0}, {}, True),
        ("NEIGHBOR: 275Lr=1.24h(SkO')+275Rf=20m", {(103,275): 4448.4, (104,275): 1200.0}, {}, True),
        ("BARRIER SHIFT: dBf = -0.5 MeV", {}, {s: t_sf_KZ12(s[0], s[1], -0.5) for s in SPECIES}, False),
        ("BARRIER SHIFT: dBf = +0.5 MeV", {}, {s: t_sf_KZ12(s[0], s[1], +0.5) for s in SPECIES}, False),
    ]
    print("\n    Key Rate-Substitution Scenarios (fixed Holmbeck HFB freeze-out X0):")
    res_map = {}
    for nm, ob, osf, sno in sc_list:
        sf = run_sc(ob, osf, sno)
        res_map[nm] = sf
        p1_str = f"{sf['tp1_h']:5.2f}h({sf['b1']:4.2f}x)" if sf["tp1_h"] is not None else f"  none({sf['b_75h']:4.2f}x)"
        p2_str = f"{sf['tp2_d']:4.2f}d({sf['b2']:4.2f}x)" if sf["tp2_d"] is not None else f" none({sf['b_456d']:4.2f}x)"
        print(f"      {nm:<38} | Pk1:{p1_str} Pk2:{p2_str} | e(7.5h)={sf['pts'][0]/s0['pts'][0]:4.2f}x e(1d)={sf['pts'][1]/s0['pts'][1]:4.2f}x E(3h-1d)={sf['E_3h_1d']/s0['E_3h_1d']:4.2f}x E(3h-5d)={sf['E_3h_5d']/s0['E_3h_5d']:4.2f}x")

    assert abs(res_map["275Rf -> Holmbeck FRDM (20 min)"]["pts"][0] / s0["pts"][0] - 0.45) < 0.03
    assert res_map["275Rf -> SF-floor limit (inf)"]["pts"][1] / s0["pts"][1] > 1.90
    assert res_map["273Rf -> Marketin D3C* (26.4 s)"]["pts"][1] / s0["pts"][1] > 1.65
    assert res_map["NEIGHBOR: 275No=3.48h(PC1)+275Rf=20m"]["pts"][0] / s0["pts"][0] > 0.98
    assert res_map["NEIGHBOR: 271Rf beta=16.8h (Mol19)"]["b2"] is None and res_map["NEIGHBOR: 271Rf beta=16.8h (Mol19)"]["b_456d"] < 1.45

    print("\n    14-EDF Ensemble Propagation for (273Rf, 275Rf) Simultaneously:")
    for mlbl, tmap in [("Model A (single 1- state)", edf_T_A), ("Model B (uniform 1- strength)", edf_T_B)]:
        b1s, tp1s, e75s, e1ds, E3_1s, E3_5s = [], [], [], [], [], []
        for m in model_order:
            sf = run_sc({(104,273): tmap["273Rf"][m], (104,275): tmap["275Rf"][m]})
            b1s.append(sf["b1"] if sf["b1"] is not None else sf["b_75h"])
            if sf["tp1_h"] is not None: tp1s.append(sf["tp1_h"])
            e75s.append(sf["pts"][0] / s0["pts"][0])
            e1ds.append(sf["pts"][1] / s0["pts"][1])
            E3_1s.append(sf["E_3h_1d"] / s0["E_3h_1d"])
            E3_5s.append(sf["E_3h_5d"] / s0["E_3h_5d"])
        print(f"      {mlbl}: Pk1={np.median(tp1s):.2f}h ({np.median(b1s):.2f}x [{min(b1s):.2f}-{max(b1s):.2f}x]), "
              f"e(7.5h)={np.median(e75s):.2f}x [{min(e75s):.2f}-{max(e75s):.2f}], e(1d)={np.median(e1ds):.2f}x [{min(e1ds):.2f}-{max(e1ds):.2f}], "
              f"E(3h-1d)={np.median(E3_1s):.2f}x [{min(E3_1s):.2f}-{max(E3_1s):.2f}], E(3h-5d)={np.median(E3_5s):.2f}x [{min(E3_5s):.2f}-{max(E3_5s):.2f}]")

    tsf_274no = t_sf_KZ12(102, 274)
    tsf_274rf = t_sf_KZ12(104, 274)
    for mlbl, tb_h in [("DD-PC1", 34.679), ("DD-PCX", 5.265)]:
        lam_b_274 = LN2 / (tb_h * 3600.0)
        lam_tot_274 = lam_b_274 + LN2 / tsf_274no
        b_beta_274 = lam_b_274 / lam_tot_274
        eps_75h = (5e-3 / 274.0) * N_A * lam_b_274 * math.exp(-lam_tot_274 * 7.5 * 3600.0) * Q_SF_SYM[(104, 274)] * MEV_TO_ERG * f_th_SF(7.5 * 3600.0)
        eps_1d  = (5e-3 / 274.0) * N_A * lam_b_274 * math.exp(-lam_tot_274 * 86400.0) * Q_SF_SYM[(104, 274)] * MEV_TO_ERG * f_th_SF(86400.0)
        print(f"    Even-A 274No activation ({mlbl}, T_b={tb_h:.2f} h, b_beta={100*b_beta_274:.1f}%, T_SF(274Rf)={tsf_274rf:.1f} s): "
              f"eps(7.5h)={eps_75h:.2e}, eps(1d)={eps_1d:.2e} erg/g/s ({100*eps_1d/s0['pts'][1]:.1f}% of baseline 1d SH heating)")

    print("\nALL CHECKS PASSED SUCCESSFULLY (exit 0).")
    return 0

if __name__ == "__main__":
    sys.exit(main())
