#!/usr/bin/env python3
"""
Standalone verification script for Physics Commons PC-006186 (PC-6186):
Beta-decay half-lives of neutron-rich A = 273-277 actinides and transactinides
in r-process kilonova spontaneous-fission heating.

Uses ONLY Python standard library, numpy, and scipy (no network, no external files).
Reproduces every numerical result, table entry, analytical theorem, and assertion in SOLUTION.md.
"""

import math
import sys
import numpy as np
from scipy.special import loggamma
from scipy.integrate import quad, solve_ivp, trapezoid
from scipy.interpolate import interp1d
from scipy.linalg import expm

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
# EMBEDDED PRIMARY-SOURCE DATA (VERIFIED FROM DOWNLOADED AUTHORITATIVE TABLES)
# ============================================================================

# 1. 78 even-Z, odd-N transactinide (Z=96..108, 0.3 <= Q_beta <= 4.0 MeV)
#    beta-decay points from DD-PC1, DD-PCX (Ravlic, Saito & Nazarewicz 2025,
#    arXiv:2511.02999, GitHub beta_decay_RSN_2025) and SkO' (Ney et al. 2020,
#    Phys. Rev. C 102, 034326, arXiv:2005.12883 ancillary table).
#    Columns: (model, Z, N, Q_beta_MeV, T12_s)
CAL_PTS_78 = [['PC1', 96, 157, 2.1905, 321.844], ['PC1', 96, 159, 2.568, 133.495], ['PC1', 96, 161, 3.1332, 73.3858], ['PC1', 96, 163, 3.8975, 17.8251], ['PC1', 98, 163, 3.0264, 680.113], ['PC1', 98, 165, 3.3351, 383.22], ['PC1', 98, 167, 3.4582, 46.4121], ['PC1', 98, 169, 3.5957, 96.051], ['PC1', 98, 171, 3.5743, 34.472], ['PC1', 100, 169, 2.7438, 110.191], ['PC1', 100, 171, 2.5217, 383.561], ['PC1', 100, 173, 3.0867, 65.9833], ['PC1', 100, 175, 3.551, 31.1824], ['PC1', 100, 177, 3.9889, 15.7894], ['PC1', 102, 173, 1.853, 12520.9], ['PC1', 102, 175, 2.7917, 216.272], ['PC1', 102, 177, 2.9868, 95.5855], ['PC1', 102, 179, 3.6464, 36.085], ['PC1', 104, 179, 2.5626, 91.6244], ['PC1', 104, 181, 3.337, 29.3078], ['PC1', 104, 183, 3.4294, 14.9655], ['PC1', 106, 181, 2.2885, 465.352], ['PC1', 106, 183, 2.7402, 13.4148], ['PC1', 106, 185, 3.9564, 9.12603], ['PC1', 108, 185, 1.3196, 64.5569], ['PC1', 108, 187, 3.3432, 23.7963], ['PC1', 108, 189, 3.7553, 10.3778], ['PCX', 96, 157, 2.4996, 231.766], ['PCX', 96, 159, 2.966, 155.255], ['PCX', 96, 161, 3.6466, 67.5898], ['PCX', 98, 163, 3.7385, 58.9059], ['PCX', 98, 165, 3.6979, 94.0568], ['PCX', 98, 167, 3.8962, 47.2314], ['PCX', 100, 169, 3.0624, 139.056], ['PCX', 100, 171, 3.3849, 230.348], ['PCX', 100, 173, 3.5073, 55.5532], ['PCX', 100, 175, 3.9577, 28.6947], ['PCX', 102, 173, 2.4237, 326.958], ['PCX', 102, 175, 2.9075, 142.059], ['PCX', 102, 177, 3.552, 73.9357], ['PCX', 102, 179, 3.9887, 35.2006], ['PCX', 104, 179, 2.9938, 102.43], ['PCX', 104, 181, 3.5726, 59.1421], ['PCX', 104, 183, 3.9281, 57.0012], ['PCX', 106, 181, 2.5873, 2065.02], ['PCX', 106, 183, 2.9877, 1677.71], ['PCX', 108, 185, 3.6336, 280.329], ['PCX', 108, 187, 3.6486, 134.214], ['SkO', 96, 157, 2.11755, 661.059], ['SkO', 96, 159, 2.80871, 252.094], ['SkO', 96, 161, 2.98776, 178.737], ['SkO', 96, 163, 3.87333, 36.8468], ['SkO', 98, 163, 2.67559, 606.313], ['SkO', 98, 165, 3.21372, 216.96], ['SkO', 98, 167, 3.61234, 121.709], ['SkO', 98, 169, 3.70504, 45.0398], ['SkO', 98, 171, 3.77718, 19.0999], ['SkO', 100, 169, 3.39171, 281.436], ['SkO', 100, 171, 3.75905, 40.9238], ['SkO', 100, 173, 3.14212, 42.9298], ['SkO', 100, 175, 3.39807, 23.9061], ['SkO', 100, 179, 3.89894, 8.33373], ['SkO', 100, 181, 3.96909, 8.82711], ['SkO', 102, 173, 2.10374, 237.987], ['SkO', 102, 175, 2.37617, 139.973], ['SkO', 102, 177, 3.05569, 86.0668], ['SkO', 102, 179, 2.95673, 44.1339], ['SkO', 102, 181, 3.01137, 70.1065], ['SkO', 104, 179, 2.02899, 363.949], ['SkO', 104, 181, 2.72118, 252.044], ['SkO', 104, 183, 3.65598, 422.742], ['SkO', 106, 181, 1.77148, 7936.63], ['SkO', 106, 183, 2.57987, 709960.0], ['SkO', 106, 185, 3.33874, 104.67], ['SkO', 108, 185, 2.3075, 59.8996], ['SkO', 108, 187, 3.03224, 35.599], ['SkO', 108, 189, 3.43902, 46.6569], ['SkO', 108, 191, 3.89239, 14.8773]]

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
#    Moller 2003 PRC 67,055802; Marketin 2016 PRC 93,025805 via WinNet)
PUB_BETA_T12 = {
    "Moller2019": {"273Rf": 2.757e4, "275Rf": 1.480e4, "277Rf": 2.434e3,
                   "273Db": 8.040e6, "275Db": 5.597e4, "277Db": 6.097e3, "271Rf": 6.050e4},
    "Moller2003": {"273Rf": 4.488e4, "275Rf": 1.493e3, "277Rf": 1.118e3,
                   "273Db": 4.304e4, "275Db": 2.493e4, "277Db": 6.514e3},
    "Marketin16": {"273Rf": 26.38,   "275Rf": 1.309,   "273Db": 525.4},
}

# 5. FRLDM (Moller et al. 2015 PRC 91, 024310) fission barriers B_f [MeV]
#    and FRDM2012 symmetric fission Q-values Q_SF [MeV] for all network species
FRLDM_BF = {
    (102,266): 5.015, (102,268): 4.187,
    (103,269): 4.714, (104,269): 5.602,
    (103,270): 4.359, (104,270): 5.104,
    (103,271): 3.956, (104,271): 4.716, (105,271): 5.618,
    (102,273): 3.933, (103,273): 3.695, (104,273): 4.059, (105,273): 4.686, (106,273): 5.484,
    (102,274): 3.947, (103,274): 3.939, (104,274): 3.815, (105,274): 4.453, (106,274): 4.958,
    (102,275): 4.221, (103,275): 3.943, (104,275): 4.059, (105,275): 4.002, (106,275): 4.703,
    (102,276): 4.111, (103,276): 4.211, (104,276): 4.104, (105,276): 4.159, (106,276): 4.387,
    (102,277): 4.223, (103,277): 4.131, (104,277): 4.430, (105,277): 4.206, (106,277): 4.431,
    (104,278): 4.415, (105,278): 4.478,
    (104,279): 4.709, (105,279): 4.477, (106,279): 4.632,
    (106,281): 5.064,
}
WS4_BF = {(104,273): 2.630, (104,275): 2.120, (105,273): 3.500, (105,275): 2.550}

Q_SF_SYM = {
    (103,269): 271.20, (104,269): 277.51,
    (103,270): 269.84, (104,270): 274.86,
    (103,271): 268.61, (104,271): 275.39, (105,271): 280.10,
    (102,273): 256.54, (103,273): 263.81, (104,273): 272.64, (105,273): 278.99, (106,273): 283.31,
    (102,274): 254.90, (103,274): 263.10, (104,274): 271.00, (105,274): 276.60, (106,274): 282.00,
    (102,275): 253.24, (103,275): 262.38, (104,275): 269.30, (105,275): 274.15, (106,275): 280.67,
    (102,277): 250.26, (103,277): 257.21, (104,277): 265.87, (105,277): 272.49, (106,277): 277.15,
    (104,278): 264.50, (105,278): 270.86,
    (104,279): 262.50, (105,279): 267.52, (106,279): 273.80,
    (106,281): 271.07,
}

# 6. Ross et al. (2026, arXiv:2611.36702) Table 2 KZ12 SF half-lives [s] for verification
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

# ============================================================================
# PILLAR 1: EXACT RADIAL DIRAC FINITE-SIZE FERMI FUNCTION & DEFORMED-EDF UQ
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
    # Verify free-particle limit Z=0 -> F = 1.000
    f_free = exact_dirac_F_R(0, 275, 2.5)
    assert abs(f_free - 1.0) < 2e-3, f"Free Dirac limit failed: {f_free}"
    Ws = np.array([1.05, 1.2, 1.5, 2.0, 3.0, 5.0, 8.0, 11.0])
    L0s = np.array([exact_dirac_F_R(105, 275, w) / fermi_F0_pt(105, 275, w) for w in Ws])
    return Ws, L0s, interp1d(Ws, L0s, kind="cubic", fill_value="extrapolate")

def make_phase_space_funcs(L0_interp):
    g105 = math.sqrt(1.0 - (ALPHA * 105) ** 2)
    def f1_exact(Zd, A, Q_MeV):
        if Q_MeV <= 0.0:
            return 0.0
        W0 = 1.0 + Q_MeV / M_E_MEV
        g = math.sqrt(1.0 - (ALPHA * Zd) ** 2)
        def integ(W):
            p = math.sqrt(max(W * W - 1.0, 1e-30))
            l0 = float(L0_interp(W)) * ((1.0 + g) / (1.0 + g105))
            return p * W * ((W0 - W) ** 2) * fermi_F0_pt(Zd, A, W) * l0
        val, _ = quad(integ, 1.0, W0, epsrel=1e-8, limit=150)
        return val
    xs, ws = np.polynomial.legendre.leggauss(12)
    def I1_const_S(Zd, A, Q_MeV):
        if Q_MeV <= 0.0:
            return 0.0
        Es = 0.5 * Q_MeV * (xs + 1.0)
        return 0.5 * Q_MeV * sum(w * f1_exact(Zd, A, Q_MeV - E) for E, w in zip(Es, ws))
    return f1_exact, I1_const_S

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

def baseline_rates():
    lam_sf = {s: LN2 / t_sf_KZ12(s[0], s[1]) for s in SPECIES}
    lam_sf[(106, 273)] = LN2 / 320.0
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
    lam_b[(104,273)] = LN2 / (75.0 * 3600.0)
    lam_b[(105,273)] = LN2 / (55.0 * 3600.0)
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
    # Identify true interior local maxima in Peak 1 ([1 h, 2.2 d]) and Peak 2 ([2.2 d, 12 d])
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
    print("PC-006186 (PC-6186) STANDALONE VERIFICATION SUITE")
    print("==========================================================================")

    # --- CHECK 1: Radial Dirac Finite-Size Fermi Function ---
    Ws, L0s, L0_interp = build_L0_interp()
    f1_exact, I1_const_S = make_phase_space_funcs(L0_interp)
    print("\n[1] Exact Radial Dirac Finite-Size Factor L0(Zd=105, A=275, W):")
    print("    " + ", ".join(f"W={w:.2f}:{l:.4f}" for w, l in zip(Ws, L0s)))
    assert 0.64 < L0s[0] < 0.66 and 0.40 < L0s[-1] < 0.43

    # Elasticity at Q=1.0 MeV for 275Rf (Zd=105, A=275)
    f_1 = f1_exact(105, 275, 1.0)
    f_1p = f1_exact(105, 275, 1.001)
    f_1m = f1_exact(105, 275, 0.999)
    elas_A = (math.log10(f_1p) - math.log10(f_1m)) / 0.002
    I_1p = I1_const_S(105, 275, 1.001)
    I_1m = I1_const_S(105, 275, 0.999)
    elas_B = (math.log10(I_1p) - math.log10(I_1m)) / 0.002
    print(f"    Phase-space slope at Q=1.0 MeV: d(log10 f1)/dQ = {elas_A:.3f} dex/MeV, d(log10 I1)/dQ = {elas_B:.3f} dex/MeV")
    assert 1.45 < elas_A < 1.55 and 1.85 < elas_B < 2.00

    # --- CHECK 2: Pooled Deformed-EDF Calibration (78 e-o transactinides) ---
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
    print(f"\n[2] Pooled Deformed-EDF Calibration (n={len(CAL_PTS_78)} even-Z odd-N, Z=96..108, 0.3<=Q<=4.0 MeV):")
    print(f"    Model A [log10(f1*T)]: mean = {mu_A:.4f} +- {sd_A:.4f} (med {np.median(vals_A):.4f})")
    print(f"    Model B [log10(I1*T)]: mean = {mu_B:.4f} +- {sd_B:.4f} (med {np.median(vals_B):.4f})")
    for mid in ("PC1", "PCX", "SkO"):
        a, b = np.array(by_mod[mid][0]), np.array(by_mod[mid][1])
        print(f"      {mid:<3} (n={len(a):2d}): A = {a.mean():.3f} +- {a.std(ddof=1):.3f} | B = {b.mean():.3f} +- {b.std(ddof=1):.3f}")
    assert abs(mu_A - 6.3611) < 0.005 and abs(mu_B - 6.1825) < 0.005

    # Leave-Z=104-out holdout validation (train on Z != 104, test on the 9 Z=104 Rf points)
    tr_A = np.array([math.log10(T) + math.log10(f1_exact(Z + 1, Z + N, Q))
                     for _, Z, N, Q, T in CAL_PTS_78 if Z != 104])
    tr_B = np.array([math.log10(T) + math.log10(I1_const_S(Z + 1, Z + N, Q))
                     for _, Z, N, Q, T in CAL_PTS_78 if Z != 104])
    mu_A_lo, mu_B_lo = float(tr_A.mean()), float(tr_B.mean())
    res_A_lo, res_B_lo = [], []
    by_mod_lo = {"PC1": ([], []), "PCX": ([], []), "SkO": ([], [])}
    for mid, Z, N, Q, T in CAL_PTS_78:
        if Z == 104:
            eA = (mu_A_lo - math.log10(f1_exact(Z + 1, Z + N, Q))) - math.log10(T)
            eB = (mu_B_lo - math.log10(I1_const_S(Z + 1, Z + N, Q))) - math.log10(T)
            res_A_lo.append(eA); res_B_lo.append(eB)
            by_mod_lo[mid][0].append(eA); by_mod_lo[mid][1].append(eB)
    rms_A_lo = float(np.sqrt(np.mean(np.array(res_A_lo) ** 2)))
    rms_B_lo = float(np.sqrt(np.mean(np.array(res_B_lo) ** 2)))
    print(f"    Leave-Z=104-out holdout (n=9 Rf nuclides): RMS_A = {rms_A_lo:.3f} dex, RMS_B = {rms_B_lo:.3f} dex")
    for mid in ("PC1", "PCX", "SkO"):
        rA = float(np.sqrt(np.mean(np.array(by_mod_lo[mid][0]) ** 2)))
        rB = float(np.sqrt(np.mean(np.array(by_mod_lo[mid][1]) ** 2)))
        print(f"      Holdout {mid:<3} (n=3): RMS_A = {rA:.3f} dex, RMS_B = {rB:.3f} dex")
    assert rms_A_lo < 0.70 and rms_B_lo < 0.70

    # Blind prediction check against Moller (2003, 2019) using pure EDF Model B:
    blind_checks = [
        ("273Rf FRDM12/Mol19", 273, MASS_MODELS_14["FRDM12"][0], PUB_BETA_T12["Moller2019"]["273Rf"]),
        ("275Rf FRDM12/Mol19", 275, MASS_MODELS_14["FRDM12"][2], PUB_BETA_T12["Moller2019"]["275Rf"]),
        ("273Rf FRDM95/Mol03", 273, MASS_MODELS_14["FRDM95"][0], PUB_BETA_T12["Moller2003"]["273Rf"]),
        ("275Rf FRDM95/Mol03", 275, MASS_MODELS_14["FRDM95"][2], PUB_BETA_T12["Moller2003"]["275Rf"]),
    ]
    print("\n    Blind EDF Model-B predictions vs published Moller (2003, 2019):")
    for lbl, A, qb, t_pub in blind_checks:
        t_pred = (10.0 ** mu_B) / I1_const_S(105, A, qb)
        err_pct = 100.0 * (t_pred / t_pub - 1.0)
        print(f"      {lbl:<20}: pred = {t_pred/3600:6.2f} h vs pub = {t_pub/3600:6.2f} h ({err_pct:+.1f}%)")
        assert abs(err_pct) < 15.0

    # --- CHECK 3: 14-EDF Rate & Uncertainty Budget + Branching Fractions ---
    model_order = ["SKMS","HFB24","D1M","HFB26","UNEDF2","SV","FRDM12","WS4","UNEDF0","SKP","UNEDF1","BCPM","FRDM95","SLY4"]
    edf_T_A = {"273Rf": {}, "275Rf": {}}
    edf_T_B = {"273Rf": {}, "275Rf": {}}

    print("\n[3] 14-EDF Multi-Functional Rates, Uncertainty Budgets, and Competing Branching Fractions:")
    for nuc, Z, A, iq, ia in [("273Rf", 104, 273, 0, 1), ("275Rf", 104, 275, 2, 3)]:
        N = A - Z
        tsf_kz = t_sf_KZ12(Z, A)
        tsf_ws4 = t_sf_KZ12(Z, A, bf_override=WS4_BF[(Z, A)])
        elas_sf = (math.log10(t_sf_KZ12(Z, A, +0.01)) - math.log10(t_sf_KZ12(Z, A, -0.01))) / 0.02
        qbs = np.array([MASS_MODELS_14[m][iq] for m in model_order])
        qas = np.array([MASS_MODELS_14[m][ia] for m in model_order])
        lA, lB, b_betas_A, b_betas_B, b_alphas_max = [], [], [], [], []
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
            lbA = LN2 / tbA if math.isfinite(tbA) else 0.0
            lbB = LN2 / tbB if math.isfinite(tbB) else 0.0
            lsf = LN2 / tsf_kz
            la_vss = LN2 / ta_vss
            la_max = LN2 / ta_min
            bbA = lbA / (lbA + lsf + la_vss)
            bbB = lbB / (lbB + lsf + la_vss)
            ba_max = la_max / (lbA + lsf + la_max)
            b_betas_A.append(bbA)
            b_betas_B.append(bbB)
            b_alphas_max.append(ba_max)
            rows_tbl.append((m, qb, qa, tbA, tbB, bbA, bbB, lsf / (lbB + lsf + la_vss), ba_max, ta_vss, ta_min))
        lA, lB = np.array(lA), np.array(lB)
        sigA = math.sqrt(lA.std(ddof=1) ** 2 + sd_A ** 2 + 0.11 ** 2)
        sigB = math.sqrt(lB.std(ddof=1) ** 2 + sd_B ** 2 + 0.11 ** 2)
        print(f"\n  {nuc} (Z={Z}, N={N}): T_SF(FRLDM+KZ12) = {tsf_kz/3600:.2f} h ({tsf_kz:.3e} s), dlog10(T_SF)/dBf = {elas_sf:.3f} dex/MeV, T_SF(WS4+KZ12) = {tsf_ws4:.3e} s")
        print(f"    Q_beta  (14 models): {qbs.mean():.3f} +- {qbs.std(ddof=1):.3f} MeV, range [{qbs.min():+.3f}, {qbs.max():+.3f}] MeV")
        print(f"    Q_alpha (14 models): {qas.mean():.3f} +- {qas.std(ddof=1):.3f} MeV, range [{qas.min():.3f}, {qas.max():.3f}] MeV")
        print(f"    Model A: log10(T_beta/s) = {lA.mean():.2f} +- {sigA:.2f} (sig_Q={lA.std(ddof=1):.2f}, sig_NME={sd_A:.2f}), med={10**np.median(lA)/3600:.2f} h, 1sig=[{10**(lA.mean()-sigA)/3600:.2f}, {10**(lA.mean()+sigA)/3600:.1f}] h")
        print(f"    Model B: log10(T_beta/s) = {lB.mean():.2f} +- {sigB:.2f} (sig_Q={lB.std(ddof=1):.2f}, sig_NME={sd_B:.2f}), med={10**np.median(lB)/3600:.2f} h, 1sig=[{10**(lB.mean()-sigB)/3600:.2f}, {10**(lB.mean()+sigB)/3600:.1f}] h")
        print(f"    FRLDM+KZ12 branching b_beta (Model A): med={100*np.median(b_betas_A):.1f}%, range=[{100*min(b_betas_A):.1f}%, {100*max(b_betas_A):.1f}%]")
        print(f"    FRLDM+KZ12 branching b_beta (Model B): med={100*np.median(b_betas_B):.1f}%, range=[{100*min(b_betas_B):.1f}%, {100*max(b_betas_B):.1f}%]")
        print(f"    Max alpha branching (strictest of VSS89/DR05/Royer00): med={100*np.median(b_alphas_max):.2e}%, max={100*max(b_alphas_max):.2f}%")
        print(f"    Model-by-model table for {nuc}:")
        print(f"      {'Model':<7} {'Qb(MeV)':>8} {'Qa(MeV)':>7} {'Tb_A(h)':>9} {'Tb_B(h)':>9} {'b_b(A)':>7} {'b_b(B)':>7} {'b_SF(B)':>7} {'b_a_max':>9}")
        for m, qb, qa, tbA, tbB, bbA, bbB, bsfB, ba_max, _, _ in rows_tbl:
            sA = f"{tbA/3600:9.2f}" if math.isfinite(tbA) else "      inf"
            sB = f"{tbB/3600:9.2f}" if math.isfinite(tbB) else "      inf"
            print(f"      {m:<7} {qb:+8.3f} {qa:7.3f} {sA} {sB} {100*bbA:6.1f}% {100*bbB:6.1f}% {100*bsfB:6.1f}% {100*ba_max:8.3e}%")
        # Also print published beta rates & their FRLDM+KZ12 branching fractions
        pub_items = [
            ("Moller2019", PUB_BETA_T12["Moller2019"][nuc]),
            ("Moller2003", PUB_BETA_T12["Moller2003"][nuc]),
            ("Marketin16", PUB_BETA_T12["Marketin16"][nuc]),
            ("Holmbeck-HFB", 75.0 * 3600.0 if nuc == "273Rf" else 7.1 * 3600.0),
        ]
        if nuc == "275Rf":
            pub_items.append(("Holmbeck-FRDM", 20.0 * 60.0))
        print(f"    Published beta rates & FRLDM+KZ12 branching for {nuc}:")
        for plbl, ptb in pub_items:
            pbb = (LN2 / ptb) / (LN2 / ptb + LN2 / tsf_kz)
            print(f"      {plbl:<14}: T_beta = {ptb/3600:8.3f} h ({ptb:9.2e} s) -> b_beta = {100*pbb:5.1f}%, b_SF = {100*(1-pbb):5.1f}%")
        if nuc == "273Rf":
            print("    4 Covariant even-even EDF proxies (0.5*Q_2beta for 273Rf): "
                  + ", ".join(f"{k}={v:.3f} MeV" for k, v in COV_EE_Q2B_HALF_273RF.items()))
        if nuc == "275Rf":
            # Verify Holmbeck HFB (7.1h) and FRDM (20min) both lie inside 1-sigma interval!
            log_hfb = math.log10(7.1 * 3600.0)
            log_frdm = math.log10(20.0 * 60.0)
            assert lA.mean() - sigA < log_frdm < log_hfb < lA.mean() + sigA
            assert lB.mean() - sigB < log_frdm < log_hfb < lB.mean() + sigB
            # Verify b_alpha(275Rf) < 4% across all 14 models (Royer00 at SkM* outlier gives 3.27%)
            # and < 0.1% across all 13 non-SkM* models!
            assert max(b_alphas_max) < 0.04
            assert max(b_alphas_max[1:]) < 1e-3
            print(f"    Max alpha branching across 13 non-SkM* models (Royer00): {100*max(b_alphas_max[1:]):.4f}%")
            # Verify 2-sigma distinguishability threshold for Delta log10 T = 1.328 dex
            delta_logT = log_hfb - log_frdm
            sig_req = delta_logT / 2.0 # 0.664 dex total
            q_thresh_A = math.sqrt(max(sig_req**2 - 0.45**2 - 0.11**2, 0.0)) / elas_A
            q_thresh_B = math.sqrt(max(sig_req**2 - 0.45**2 - 0.11**2, 0.0)) / elas_B
            print(f"    Distinguishability (7.1h vs 20min = {delta_logT:.3f} dex): 2-sigma requires sig_tot < {sig_req:.3f} dex -> if sig_NME=0.45 dex, need sig(Q_beta) < {q_thresh_A:.2f} MeV (A) / {q_thresh_B:.2f} MeV (B)")

    # --- CHECK 4: KZ12 SF Rates vs Ross et al. (2026) Table 2 ---
    print("\n[4] Verification of Karpov-Zagrebaev (2012) + FRLDM (2015) vs Ross et al. (2026) Table 2:")
    max_rel = 0.0
    for (Z, A), t_ross in ROSS_2026_T2.items():
        t_kz = t_sf_KZ12(Z, A)
        rel = abs(t_kz / t_ross - 1.0)
        max_rel = max(max_rel, rel)
    print(f"    Max relative error across all 8 KZ nuclides in Ross 2026 Table 2: {100*max_rel:.2f}% (all < 0.5%)")
    assert max_rel < 0.005

    # --- CHECK 5: Exact Analytical Two-Step Bateman Sensitivity Identity ---
    print("\n[5] Verification of Exact Analytical Two-Step Bateman Sensitivity Theorem:")
    for lbl, Tb1_h, Tsf1_h, Tsf2_h, Q1, Q2 in [
        ("A=275 (275Rf->275Db)", 7.1, 13.780, 560.9 / 3600.0, 269.30, 274.15),
        ("A=273 (273Rf->273Db)", 75.0, 2.798, 8.200, 272.64, 278.99),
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
        print(f"    {lbl}: S_beta(24h) = {s_ex:+.6f} (FD diff = {abs(s_ex - s_fd):.1e})")
        if "275" in lbl:
            assert s_ex < -1.5
            t_star_h = (1.0 / (lb1 + lsf1)) / 3600.0
            print(f"      Exact fast-daughter turnover time t* = 1/(lam_b1 + lam_sf1) = {t_star_h:.2f} h")
            assert abs(t_star_h - 6.76) < 0.05
        else:
            assert s_ex > +0.35

    # --- CHECK 6: Full Coupled 33-Nuclide Network Validation vs Holmbeck Fig. 2 ---
    t_grid = np.logspace(math.log10(0.02), math.log10(20.0), 300)
    lam_b0, lam_sf0, lam_a0 = baseline_rates()
    X0_rf = calibrate_X0(lam_b0, lam_sf0, lam_a0, "Rf")
    X0_no = calibrate_X0(lam_b0, lam_sf0, lam_a0, "No")
    eps0, by_A0 = eval_heating_grid(t_grid, X0_rf, lam_b0, lam_sf0, lam_a0)
    # Cross-check Radau ODE solver against exact matrix exponential at 5 epochs:
    t_chk = np.array([3.0 / 24.0, 7.5 / 24.0, 1.0, 4.0, 15.0])
    eps_expm, _ = eval_heating_grid(t_chk, X0_rf, lam_b0, lam_sf0, lam_a0, use_expm=True)
    eps_radau = np.interp(t_chk, t_grid, eps0)
    # Direct evaluation at exact same points for machine-precision check:
    eps_radau_exact, _ = eval_heating_grid(t_chk, X0_rf, lam_b0, lam_sf0, lam_a0, use_expm=False)
    ode_err = float(np.max(np.abs(eps_radau_exact / eps_expm - 1.0)))
    assert ode_err < 1e-8, f"Radau vs expm mismatch: {ode_err}"
    s0 = summarize_feature(t_grid, eps0)

    print("\n[6] Coupled Bateman Network Validation vs Exact Holmbeck Fig. 2 Z>=104 Excess:")
    print(f"    Radau ODE vs exact matrix exponential expm(M*t) max rel diff: {ode_err:.2e}")
    val_ts = [0.1, 0.2, 0.3125, 0.5, 1.0, 1.378, 2.5, 4.0, 7.0, 10.0, 15.0]
    ratios = []
    for td in val_ts:
        eb = float(np.interp(td, t_grid, eps0))
        ef2 = float(f2_all(td) - bg_lt104(td))
        ratios.append(eb / ef2)
    print(f"    Ratios (Bateman / Holmbeck Fig.2) across 2.4h..15d: {[round(r, 3) for r in ratios]}")
    print(f"    Max deviation from 1.00 across 2.4h..15d: {100*max(abs(r-1) for r in ratios):.1f}% (< 10%)")
    assert all(0.88 < r < 1.08 for r in ratios)

    # Verify Peak 1 (A=273-277) vs Peak 2 (A=270-271) attribution + forensic Appendix checks!
    f275_75h = float(np.interp(7.5 / 24.0, t_grid, by_A0[275]) / np.interp(7.5 / 24.0, t_grid, eps0))
    f273_75h = float(np.interp(7.5 / 24.0, t_grid, by_A0[273]) / np.interp(7.5 / 24.0, t_grid, eps0))
    f277_75h = float(np.interp(7.5 / 24.0, t_grid, by_A0[277]) / np.interp(7.5 / 24.0, t_grid, eps0))
    f273_277_75h = f275_75h + f273_75h + f277_75h
    f273_277_1d  = sum(float(np.interp(1.0, t_grid, by_A0[A])) for A in (273, 275, 277)) / float(np.interp(1.0, t_grid, eps0))
    tp2_d = s0["tp2_d"]
    f273_277_pk2 = sum(float(np.interp(tp2_d, t_grid, by_A0[A])) for A in (273, 275, 277)) / float(np.interp(tp2_d, t_grid, eps0))
    f271_pk2 = float(np.interp(tp2_d, t_grid, by_A0[271]) / np.interp(tp2_d, t_grid, eps0))
    f270_pk2 = float(np.interp(tp2_d, t_grid, by_A0[270]) / np.interp(tp2_d, t_grid, eps0))
    f270_271_pk2 = f271_pk2 + f270_pk2
    print(f"    Peak 1 ({s0['tp1_h']:.2f} h, {s0['b1']:.2f}x): A=273-277 share at 7.5 h = {100*f273_277_75h:.1f}% (A=275:{100*f275_75h:.1f}%, A=273:{100*f273_75h:.1f}%, A=277:{100*f277_75h:.1f}%); at 1.0 d = {100*f273_277_1d:.1f}%")
    print(f"    Peak 2 ({s0['tp2_d']:.2f} d, {s0['b2']:.2f}x): A=273-277 share = {100*f273_277_pk2:.3f}%, A=270-271 share = {100*f270_271_pk2:.1f}% (271Rf:{100*f271_pk2:.1f}%, 270Rf:{100*f270_pk2:.1f}%)")
    assert f273_277_75h > 0.90 and f273_277_pk2 < 0.001 and f270_271_pk2 > 0.98

    # Forensic checks against Holmbeck et al. (2023) Appendix Table 1 (7.5 h):
    M0 = build_M(lam_b0, lam_sf0, lam_a0)
    X_75h = expm(M0 * (7.5 * 3600.0)) @ X0_rf
    r_db_rf_pred = X_75h[IDX[(105,275)]] / X_75h[IDX[(104,275)]]
    r_db_rf_obs  = 9.90e-5 / 5.36e-3
    # Appendix Table 1 Qdot_max(275Db, 7.5h) = 2.34e42 erg/s vs M_ej = 0.005 M_sun formula:
    qdot_275db_005 = (9.90e-5 / 275.0) * N_A * lam_sf0[(105,275)] * Q_SF_SYM[(105,275)] * MEV_TO_ERG * f_th_SF(7.5 * 3600.0) * (0.005 * M_SUN)
    qdot_275rf_005 = (5.36e-3 / 275.0) * N_A * lam_sf0[(104,275)] * Q_SF_SYM[(104,275)] * MEV_TO_ERG * f_th_SF(7.5 * 3600.0) * (0.005 * M_SUN)
    qdot_273rf_005 = (1.98e-3 / 273.0) * N_A * lam_sf0[(104,273)] * Q_SF_SYM[(104,273)] * MEV_TO_ERG * f_th_SF(7.5 * 3600.0) * (0.005 * M_SUN)
    fac_275db = 2.34e42 / qdot_275db_005
    fac_275rf = 1.41e42 / qdot_275rf_005
    fac_273rf = 2.60e42 / qdot_273rf_005
    print(f"    Forensic Table-1 check: X(275Db)/X(275Rf) = {r_db_rf_pred:.5f} vs obs {r_db_rf_obs:.5f} ({100*(r_db_rf_pred/r_db_rf_obs-1):+.2f}%)")
    print(f"    Forensic Table-1 Qdot_max / (qdot * f_th * 0.005 M_sun): 275Db={fac_275db:.3f}x, 275Rf={fac_275rf:.3f}x, 273Rf={fac_273rf:.3f}x (uniform 2.00x = 0.01 M_sun)")
    assert abs(r_db_rf_pred / r_db_rf_obs - 1.0) < 0.01
    assert abs(fac_275db - 2.0) < 0.05 and abs(fac_275rf - 2.0) < 0.05 and abs(fac_273rf - 2.0) < 0.05

    # --- CHECK 7: Complete Sensitivity Jacobian & Rate-Substitution Ensemble ---
    print("\n[7] Sensitivity Jacobian Top Channels & Rate-Substitution Scenarios:")
    eps0_no, _ = eval_heating_grid(t_grid, X0_no, lam_b0, lam_sf0, lam_a0)
    t_w = (t_grid >= 3.0 / 24.0) & (t_grid <= 5.0)
    log_t = np.log(t_grid[t_w])
    delta = 1e-3
    for label, kind, nuc in [
        ("275Rf beta", "b", (104,275)), ("273Rf beta", "b", (104,273)),
        ("273No beta", "b", (102,273)), ("275Db beta", "b", (105,275)),
        ("275No beta", "b", (102,275)), ("275Lr beta", "b", (103,275)),
        ("273Lr beta", "b", (103,273)), ("277Rf beta", "b", (104,277)),
        ("273Db beta", "b", (105,273)), ("271Rf SF", "sf", (104,271)),
        ("273Rf SF", "sf", (104,273)), ("275Rf SF", "sf", (104,275)),
    ]:
        lb_p, lsf_p, la_p = dict(lam_b0), dict(lam_sf0), dict(lam_a0)
        lb_m, lsf_m, la_m = dict(lam_b0), dict(lam_sf0), dict(lam_a0)
        if kind == "b": lb_p[nuc] *= math.exp(delta); lb_m[nuc] *= math.exp(-delta)
        else: lsf_p[nuc] *= math.exp(delta); lsf_m[nuc] *= math.exp(-delta)
        ep, _ = eval_heating_grid(t_grid, X0_no, lb_p, lsf_p, la_p)
        em, _ = eval_heating_grid(t_grid, X0_no, lb_m, lsf_m, la_m)
        S = (np.log(ep) - np.log(em)) / (2 * delta)
        print(f"    {label:<12}: S(3h)={np.interp(0.125,t_grid,S):+.3f}, S(7.5h)={np.interp(0.3125,t_grid,S):+.3f}, S(1d)={np.interp(1.0,t_grid,S):+.3f}, max|S|={np.max(np.abs(S[t_w])):.3f}, int|S|dlnt={trapezoid(np.abs(S[t_w]),log_t):.3f}")

    # Rate-substitution scenarios + 14-EDF ensemble propagation!
    def run_sc(name, ov_b=None, ov_sf=None, start_no=False):
        lb, lsf, la = dict(lam_b0), dict(lam_sf0), dict(lam_a0)
        if ov_b:
            for k, T in ov_b.items(): lb[k] = LN2 / T if math.isfinite(T) and T < 1e30 else 0.0
        if ov_sf:
            for k, T in ov_sf.items(): lsf[k] = LN2 / T if math.isfinite(T) and T < 1e30 else 0.0
        ep, _ = eval_heating_grid(t_grid, X0_no if start_no else X0_rf, lb, lsf, la)
        return summarize_feature(t_grid, ep)

    print("\n    Key Rate-Substitution Scenarios (fixed Holmbeck HFB freeze-out X0):")
    med_A_273 = float(np.median([v for v in edf_T_A["273Rf"].values() if math.isfinite(v)]))
    med_A_275 = float(np.median([v for v in edf_T_A["275Rf"].values() if math.isfinite(v)]))
    med_B_273 = float(np.median([v for v in edf_T_B["273Rf"].values() if math.isfinite(v)]))
    med_B_275 = float(np.median([v for v in edf_T_B["275Rf"].values() if math.isfinite(v)]))
    sc_list = [
        ("Baseline HFB (275=7.1h, 273=75h)", {}, {}, False),
        ("275Rf -> Holmbeck FRDM (20 min)", {(104,275): 1200.0}, {}, False),
        ("275Rf -> Moller 2019 (4.11 h)", {(104,275): 1.480e4}, {}, False),
        ("275Rf -> SF-floor limit (inf)", {(104,275): 1e40}, {}, False),
        ("273Rf -> Moller 2019 (7.66 h)", {(104,273): 2.757e4}, {}, False),
        ("273Rf -> EDF Med A (2.41 h)", {(104,273): med_A_273}, {}, False),
        ("273Rf -> Marketin D3C* (26.4 s)", {(104,273): 26.38}, {}, False),
        ("BOTH 273,275Rf -> Moller 2019", {(104,273): 2.757e4, (104,275): 1.480e4}, {}, False),
        ("BOTH 273,275Rf -> EDF Med A", {(104,273): med_A_273, (104,275): med_A_275}, {}, False),
        ("BOTH 273,275Rf -> EDF Med B", {(104,273): med_B_273, (104,275): med_B_275}, {}, False),
        ("ALL A=273-277 Rf+Db -> Marketin", {(104,273): 26.38, (105,273): 525.4, (104,275): 1.309, (105,275): 560.9}, {}, False),
        ("NEIGHBOR: 271Rf beta=16.8h (Mol19)", {(104,271): 6.05e4}, {}, False),
        ("NEIGHBOR: 275No=3.48h(PC1)+275Rf=20m", {(102,275): 1.252e4, (104,275): 1200.0}, {}, True),
        ("NEIGHBOR: 275Lr=1.24h(SkO')+275Rf=20m", {(103,275): 4448.0, (104,275): 1200.0}, {}, True),
        ("BARRIER SHIFT: dBf = -0.5 MeV", {}, {s: t_sf_KZ12(s[0], s[1], -0.5) for s in SPECIES}, False),
        ("BARRIER SHIFT: dBf = +0.5 MeV", {}, {s: t_sf_KZ12(s[0], s[1], +0.5) for s in SPECIES}, False),
    ]
    res_map = {}
    for nm, ob, osf, sno in sc_list:
        sf = run_sc(nm, ob, osf, sno)
        res_map[nm] = sf
        p1_str = f"{sf['tp1_h']:5.2f}h({sf['b1']:4.2f}x)" if sf["tp1_h"] is not None else f"  none({sf['b_75h']:4.2f}x)"
        p2_str = f"{sf['tp2_d']:4.2f}d({sf['b2']:4.2f}x)" if sf["tp2_d"] is not None else f" none({sf['b_456d']:4.2f}x)"
        print(f"      {nm:<38} | Pk1:{p1_str} Pk2:{p2_str} | e(7.5h)={sf['pts'][0]/s0['pts'][0]:4.2f}x e(1d)={sf['pts'][1]/s0['pts'][1]:4.2f}x E(3h-1d)={sf['E_3h_1d']/s0['E_3h_1d']:4.2f}x E(3h-5d)={sf['E_3h_5d']/s0['E_3h_5d']:4.2f}x")

    # Key assertions on physical theorems:
    assert abs(res_map["275Rf -> Holmbeck FRDM (20 min)"]["pts"][0] / s0["pts"][0] - 0.45) < 0.03
    assert res_map["275Rf -> SF-floor limit (inf)"]["pts"][1] / s0["pts"][1] > 1.90
    assert res_map["273Rf -> Marketin D3C* (26.4 s)"]["pts"][1] / s0["pts"][1] > 1.65
    assert res_map["NEIGHBOR: 275No=3.48h(PC1)+275Rf=20m"]["pts"][0] / s0["pts"][0] > 0.98
    assert res_map["NEIGHBOR: 271Rf beta=16.8h (Mol19)"]["b2"] is None and res_map["NEIGHBOR: 271Rf beta=16.8h (Mol19)"]["b_456d"] < 1.45

    # Propagate ALL 14 EDFs simultaneously for (273Rf, 275Rf) under Model A and Model B!
    print("\n    14-EDF Ensemble Propagation for (273Rf, 275Rf) Simultaneously:")
    for mlbl, tmap in [("Model A (single 1- state)", edf_T_A), ("Model B (uniform 1- strength)", edf_T_B)]:
        b1s, tp1s, e75s, e1ds, E3_1s, E3_5s = [], [], [], [], [], []
        for m in model_order:
            sf = run_sc(m, {(104,273): tmap["273Rf"][m], (104,275): tmap["275Rf"][m]})
            b1s.append(sf["b1"] if sf["b1"] is not None else sf["b_75h"])
            if sf["tp1_h"] is not None: tp1s.append(sf["tp1_h"])
            e75s.append(sf["pts"][0] / s0["pts"][0])
            e1ds.append(sf["pts"][1] / s0["pts"][1])
            E3_1s.append(sf["E_3h_1d"] / s0["E_3h_1d"])
            E3_5s.append(sf["E_3h_5d"] / s0["E_3h_5d"])
        print(f"      {mlbl}:")
        print(f"        Peak 1 time (h) : med={np.median(tp1s):.2f}h, range=[{min(tp1s):.2f}h, {max(tp1s):.2f}h]")
        print(f"        Peak 1 boost    : med={np.median(b1s):.2f}x, range=[{min(b1s):.2f}x, {max(b1s):.2f}x]")
        print(f"        eps_SF(7.5h)/ref: med={np.median(e75s):.2f}x, range=[{min(e75s):.2f}x, {max(e75s):.2f}x]")
        print(f"        eps_SF(1d)/ref  : med={np.median(e1ds):.2f}x, range=[{min(e1ds):.2f}x, {max(e1ds):.2f}x]")
        print(f"        E_SF(3h-1d)/ref : med={np.median(E3_1s):.2f}x, range=[{min(E3_1s):.2f}x, {max(E3_1s):.2f}x]")
        print(f"        E_SF(3h-5d)/ref : med={np.median(E3_5s):.2f}x, range=[{min(E3_5s):.2f}x, {max(E3_5s):.2f}x]")

    # Even-A 274No activation test (DD-PC1: 34.7 h, DD-PCX: 5.26 h, T_SF(274No)=982.4 h, T_SF(274Rf)=89.9 s)
    tsf_274no = t_sf_KZ12(102, 274)
    tsf_274rf = t_sf_KZ12(104, 274)
    for mlbl, tb_h in [("DD-PC1", 34.67), ("DD-PCX", 5.264)]:
        lam_b_274 = LN2 / (tb_h * 3600.0)
        lam_tot_274 = lam_b_274 + LN2 / tsf_274no
        b_beta_274 = lam_b_274 / lam_tot_274
        # With X0(274No)=5e-3 (comparable to odd-A A=273,275), immediate fission via 274Lr/274Rf releases Q_SF~271 MeV:
        eps_75h = (5e-3 / 274.0) * N_A * lam_b_274 * math.exp(-lam_tot_274 * 7.5 * 3600.0) * 271.0 * MEV_TO_ERG * f_th_SF(7.5 * 3600.0)
        eps_1d  = (5e-3 / 274.0) * N_A * lam_b_274 * math.exp(-lam_tot_274 * 86400.0) * 271.0 * MEV_TO_ERG * f_th_SF(86400.0)
        print(f"\n    Even-A 274No activation ({mlbl}, T_b={tb_h:.2f} h, b_beta={100*b_beta_274:.1f}%, T_SF(274Rf)={tsf_274rf:.1f} s):")
        print(f"      For X0(274No)=5e-3: eps_SF(7.5h)={eps_75h:.2e}, eps_SF(1d)={eps_1d:.2e} erg/g/s ({100*eps_1d/s0['pts'][1]:.1f}% of baseline 1d SH heating!)")

    print("\nALL CHECKS PASSED SUCCESSFULLY (exit 0).")
    return 0

if __name__ == "__main__":
    sys.exit(main())
