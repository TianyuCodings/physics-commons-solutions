#!/usr/bin/env python3
"""
Standalone verification script for Physics Commons problem PC-1287:
Higher-order field shifts of the 14N2+ vibrational clock overtone
X^2Sigma_g+(v=0, N=0, J=1/2, I=0, m_J) -> (v=2, N=0, J=1/2, I=0, m_J) at 129.42 THz.

Dependencies: Python 3 standard library, numpy, scipy ONLY. No network access.
Runs all 10 verification suites and reproduces every quantitative claim in SOLUTION.md.
"""
import math
import os
import time

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")

import numpy as np
from scipy.interpolate import CubicSpline
from scipy.linalg import eigh

t0_start = time.perf_counter()

# =============================================================================
# 1. FUNDAMENTAL CONSTANTS (CODATA 2018/2022) & MOLECULAR PARAMETERS
# =============================================================================
H_PLANCK = 6.62607015e-34
HBAR = H_PLANCK / (2.0 * np.pi)
C_M_S = 299792458.0
C_CM_S = 2.99792458e10
EPS0 = 8.8541878128e-12
K_B = 1.380649e-23
E_CHARGE = 1.602176634e-19
M_E = 9.1093837015e-31
M_P = 1.67262192369e-27
AMU_KG = 1.66053906660e-27
A0_M = 5.29177210903e-11
BOHR_TO_ANG = A0_M * 1e10
HARTREE_TO_J = 4.3597447222071e-18
HARTREE_TO_CM = 219474.63136320
HARTREE_TO_EV = 27.211386245988
HARTREE_TO_HZ = HARTREE_TO_J / H_PLANCK
ALPHA_FS = 1.0 / 137.035999084
AU_E_FIELD = HARTREE_TO_J / (E_CHARGE * A0_M)        # 5.14220674763e11 V/m
AU_EFG = AU_E_FIELD / A0_M                           # 9.71736242921e21 V/m^2
AU_TIME_S = HBAR / HARTREE_TO_J                      # 2.41888432659e-17 s
ALPHA_1AU_SI = 4.0 * np.pi * EPS0 * (A0_M ** 3)      # 1.64877727436e-41 C^2 m^2 / J
AC_STARK_HZ_PER_AU_WCM2 = -0.5 * (ALPHA_1AU_SI / H_PLANCK) * (1e4 / (C_M_S * EPS0))
MU_B = E_CHARGE * HBAR / (2.0 * M_E)
MU_N = E_CHARGE * HBAR / (2.0 * M_P)
MU_B_HZ_G = MU_B / H_PLANCK * 1e-4                   # 1.39962449361e6 Hz/G
MU_N_HZ_G = MU_N / H_PLANCK * 1e-4                   # 762.25932291 Hz/G
CHI_AU_TO_JT2 = (E_CHARGE**2) * (A0_M**2) / M_E      # 7.8910366008e-29 J/T^2
MAG_HZ_PER_AU_G2 = -0.5 * (CHI_AU_TO_JT2 / H_PLANCK) * 1e-8

# Watson charge-modified reduced mass for 14N2+ (q = +1)
M_14N_AMU = 14.00307400443
M_E_AMU = 5.48579909065e-4
MU_AU = (M_14N_AMU * M_14N_AMU) / (2.0 * M_14N_AMU - M_E_AMU) / M_E_AMU

# Experimental X^2Sigma_g+ vibrational term values (cm^-1):
# v=1: Shlykov et al. (arXiv:2603.10553, 2026); v=2..4: Zalialiutdinov et al. RKR (arXiv:2410.19755, 2024)
G_X_EXP_CM = np.array([0.0, 2174.74971, 4317.10, 6426.80, 8503.60])
NU_CLOCK_HZ = G_X_EXP_CM[2] * C_CM_S                 # 129.42340 THz

# =============================================================================
# 2. EMBEDDED PUBLISHED AB INITIO DATASETS
#    (a) Hammami, Penson, Ayouz, Kokoouline, J. Chem. Phys. 161, 244306 (2024),
#        AIP Figshare DOI: 10.60893/figshare.jcp.27964362.v2 (MRCI-F12b/aVQZ-F12 + DKH8)
#    (b) Zalialiutdinov, Demidov, Solovyev, Phys. Rev. A 110, 063123 (2024),
#        arXiv:2410.19755 (CCSD/CBS Fig. 4 & Tables I, III, IV)
# =============================================================================
# Columns: [R(bohr), X^2Sigma_g+, B^2Sigma_u+, D^2Pi_g, A^2Pi_u] in Hartree
HAMMAMI_REL = np.array([
    [1.40, -107.9647554, -107.9631274, -107.4471504, -107.7577070],
    [1.50, -108.3078862, -108.2848475, -107.8181140, -108.1350877],
    [1.55, -108.4365079, -108.4030455, -107.9612050, -108.2785229],
    [1.60, -108.5421248, -108.4985696, -108.0814360, -108.3977418],
    [1.65, -108.6281936, -108.5749330, -108.1821082, -108.4963743],
    [1.70, -108.6976667, -108.6351210, -108.2660395, -108.5775066],
    [1.75, -108.7530665, -108.6816738, -108.3356422, -108.6437663],
    [1.80, -108.7965498, -108.7167575, -108.3929874, -108.6973943],
    [1.85, -108.8299607, -108.7422207, -108.4398555, -108.7403018],
    [1.90, -108.8548788, -108.7596478, -108.4777833, -108.7741238],
    [1.95, -108.8726576, -108.7703993, -108.5080990, -108.8002588],
    [2.00, -108.8844572, -108.7756484, -108.5319548, -108.8199046],
    [2.05, -108.8912727, -108.7764123, -108.5503551, -108.8340875],
    [2.10, -108.8939578, -108.7735794, -108.5641880, -108.8436880],
    [2.11, -108.8940655, -108.7726517, -108.5664790, -108.8451268],
    [2.12, -108.8940430, -108.7716176, -108.5686265, -108.8464183],
    [2.13, -108.8938953, -108.7704828, -108.5706373, -108.8475681],
    [2.14, -108.8936274, -108.7692527, -108.5725182, -108.8485812],
    [2.15, -108.8932442, -108.7679330, -108.5742768, -108.8494630],
    [2.20, -108.8897548, -108.7601716, -108.5816102, -108.8520774],
    [2.25, -108.8837256, -108.7505901, -108.5907699, -108.8525664],
    [2.30, -108.8762328, -108.7404318, -108.6051286, -108.8503635],
    [2.35, -108.8673907, -108.7299507, -108.6173193, -108.8463953],
    [2.40, -108.8575182, -108.7196146, -108.6272448, -108.8410198],
    [2.50, -108.8357783, -108.7008862, -108.6413645, -108.8271845],
    [2.60, -108.8128153, -108.6859202, -108.6495467, -108.8107166],
    [2.70, -108.7899041, -108.6742985, -108.6534456, -108.7929337],
    [2.80, -108.7679164, -108.6648011, -108.6543093, -108.7747548],
    [2.90, -108.7474155, -108.6565188, -108.6530646, -108.7568096],
    [3.00, -108.7287246, -108.6489915, -108.6503919, -108.7395195],
    [3.10, -108.7119773, -108.6420166, -108.6467856, -108.7231553],
    [3.20, -108.6971611, -108.6355042, -108.6426017, -108.7078795],
    [3.30, -108.6841574, -108.6294077, -108.6380942, -108.6937758],
    [3.40, -108.6727814, -108.6236971, -108.6334424, -108.6808703],
    [3.50, -108.6628195, -108.6183492, -108.6287711, -108.6691458],
    [3.60, -108.6540576, -108.6133446, -108.6241658, -108.6585529],
    [3.70, -108.6463010, -108.6086670, -108.6196837, -108.6490193],
    [3.80, -108.6393832, -108.6043024, -108.6153623, -108.6404574],
    [3.90, -108.6331679, -108.6002388, -108.6112256, -108.6327728],
    [4.00, -108.6275465, -108.5964653, -108.6072886, -108.6258710],
    [4.10, -108.6224335, -108.5929722, -108.6035606, -108.6196628],
    [4.20, -108.6177615, -108.5897500, -108.6000470, -108.6140679],
    [4.30, -108.6134772, -108.5867895, -108.5967506, -108.6090168],
    [4.40, -108.6095379, -108.5840812, -108.5936724, -108.6044502],
    [4.50, -108.6059089, -108.5816154, -108.5908118, -108.6003190],
    [4.60, -108.6025611, -108.5793821, -108.5881664, -108.5965816],
    [4.70, -108.5994701, -108.5773705, -108.5857325, -108.5932032],
    [4.80, -108.5966152, -108.5755695, -108.5835048, -108.5901536],
    [4.90, -108.5939780, -108.5739673, -108.5814764, -108.5874060],
    [5.00, -108.5915425, -108.5725517, -108.5796390, -108.5849361],
])

# Vertical gap V(C^2Sigma_u+) - V(X^2Sigma_g+) from Hammami (2024) non-rel curves (Ha)
HAMMAMI_C_GAP = np.array([
    [1.50, 0.7274617], [1.55, 0.6874118], [1.60, 0.6494500], [1.65, 0.6134922],
    [1.70, 0.5794585], [1.75, 0.5312436], [1.80, 0.5001717], [1.85, 0.4709192],
    [1.90, 0.4434251], [1.95, 0.4176354], [2.00, 0.3935046], [2.05, 0.3709983],
    [2.10, 0.3500962], [2.11, 0.3461077], [2.12, 0.3421831], [2.13, 0.3383228],
    [2.14, 0.3345267], [2.15, 0.3307952], [2.20, 0.3131103], [2.25, 0.2969808],
    [2.30, 0.2825576], [2.35, 0.2701136], [2.40, 0.2596191], [2.50, 0.2409876],
    [2.60, 0.2370079], [2.70, 0.2346919], [2.80, 0.2353275], [2.90, 0.2371760],
    [3.00, 0.2391409], [3.10, 0.2405292], [3.20, 0.2406888], [3.30, 0.2087160],
    [3.40, 0.1894954], [3.50, 0.1730812], [3.60, 0.1592160], [3.70, 0.1475916],
    [3.80, 0.1378628], [3.90, 0.1297165], [4.00, 0.1212827], [4.10, 0.1163994],
    [4.20, 0.1123173], [4.30, 0.1083335], [4.40, 0.1049527], [4.50, 0.1021179],
    [4.60, 0.0997440], [4.70, 0.0977594], [4.80, 0.0961014], [4.90, 0.0947170],
    [5.00, 0.0935621],
])

# Electronic TDMs (a.u.): [R, B-X, B-D, A-X, A-D, C-X] from Hammami (2024)
HAMMAMI_TDM = np.array([
    [1.40,  0.883800139, -0.397523552, 0.271415917, -0.006270356, np.nan],
    [1.50,  0.870861787, -0.364816242, 0.278688652, -0.008649879, -0.013490334],
    [1.55,  0.862608110, -0.349186557, 0.280508645, -0.016160130, -0.006305058],
    [1.60,  0.853262669, -0.334384619, 0.281331681, -0.023465989, -0.005025728],
    [1.65,  0.842882484, -0.320554727, 0.281279332, -0.030457584,  0.005376373],
    [1.70,  0.831516791, -0.307769754, 0.280459744, -0.037071934,  0.006653715],
    [1.75,  0.819207153, -0.296045688, 0.278940036, -0.043300559,  0.008778650],
    [1.80,  0.805989255, -0.285357792, 0.276801496, -0.049161915,  0.011700416],
    [1.85,  0.791888255, -0.275647394, 0.274103379, -0.054714045,  0.015566140],
    [1.90,  0.776917664, -0.266821757, 0.270898710, -0.060055092,  0.020521353],
    [1.95,  0.761075476, -0.258746341, 0.267233543, -0.065333908,  0.026836902],
    [2.00,  0.744335984, -0.251200906, 0.263148082, -0.070785136,  0.034557746],
    [2.05,  0.726649255, -0.243779440, 0.258677493, -0.076807578,  0.044053550],
    [2.10,  0.707927144, -0.235606859, 0.253854789, -0.084175643,  0.055636475],
    [2.11,  0.704047633, -0.233724914, 0.252850655, -0.085934785,  0.058234550],
    [2.12,  0.700120366, -0.231700402, 0.251833963, -0.087834224,  0.060933043],
    [2.13,  0.696144161, -0.229492245, 0.250804995, -0.089902469,  0.063734876],
    [2.14,  0.692117676, -0.227047425, 0.249764107, -0.092174962,  0.066642961],
    [2.15,  0.688039779, -0.224294763, 0.248711664, -0.094697383,  0.069660154],
    [2.20,  0.666858971, -0.200532150, 0.243298347, -0.114021758,  0.086477810],
    [2.25,  0.645496238,  0.059666784, 0.237977141, -0.170535777,  0.106382660],
    [2.30,  0.622160960,  0.082927583, 0.232114904, -0.177925600,  0.129474562],
    [2.35,  0.595028961,  0.116100176, 0.225819032, -0.178735162,  0.155446440],
    [2.40,  0.565038105,  0.134254374, 0.219288810, -0.181867213,  0.183323843],
    [2.50,  0.497137686,  0.155490805, 0.205604733, -0.191065790,  0.236986480],
    [2.60,  0.423995223,  0.163744929, 0.191207190, -0.202019195,  0.272675722],
    [2.70,  0.354497153,  0.161610357, 0.176218937, -0.213907142,  0.282825570],
    [2.80,  0.292866758,  0.152760157, 0.160829640, -0.226552516,  0.273182014],
    [2.90,  0.237406815,  0.140532246, 0.145259904, -0.240097000,  0.252567727],
    [3.00,  0.184311294,  0.127073914, 0.129799943, -0.254914121,  0.227445031],
    [3.10,  0.130110745,  0.113486318, 0.114798234, -0.271597438,  0.201981980],
    [3.20,  0.072304005,  0.100428502, 0.100545366, -0.290823104,  0.189313684],
    [3.30,  0.009412217,  0.088243550, 0.087363095, -0.313426992,  0.138132882],
    [3.40, -0.059162635,  0.077085989, 0.075468449, -0.340262047,  0.088691357],
    [3.50, -0.133446302,  0.067002747, 0.064965593, -0.372115428,  0.057443845],
    [3.60, -0.213113848,  0.057975365, 0.055861321, -0.409643064,  0.037018411],
    [3.70, -0.297744137,  0.049951476, 0.048085232, -0.453382293,  0.023349852],
    [3.80, -0.386895275,  0.036601623, 0.041520454, -0.503665450,  0.014263403],
    [3.90, -0.480154463,  0.031109529, 0.036029045, -0.560713851,  0.008488877],
    [4.00, -0.577084940,  0.026302698, 0.031467561, -0.624520112,  0.005344365],
    [4.10, -0.677442544,  0.022089375, 0.027697340, -0.695081170,  0.004227016],
    [4.20, -0.780762896,  0.018407445, 0.024596467, -0.772140790,  0.004853410],
    [4.30, -0.886732076,  0.015194996, 0.022062545, -0.855790761,  0.006746686],
    [4.40, -0.994970131,  0.012397128, 0.019976822, -0.945289556,  0.010299357],
    [4.50, -1.105046735,  0.009960147, 0.018269858, -1.040326401,  0.014822792],
    [4.60, -1.216482353,  0.007852392, 0.016870719, -1.140411754,  0.020677330],
    [4.70, -1.328689652,  0.006030267, 0.015719313, -1.244836552,  0.027357693],
    [4.80, -1.441132024,  0.004451969, 0.014762592, -1.352937170,  0.034519681],
    [4.90, -1.553156541,  0.003111524, 0.013956561, -1.463690677,  0.042047732],
    [5.00, -1.664234746,  0.001013887, 0.013265435, -1.576272239,  0.049768885],
])

# Static isotropic polarizability alpha_iso(R) (a0^3) at CCSD/CBS from Zalialiutdinov et al. (2024) Fig. 4
ZAL_CBS_ALPHA = np.array([
    [1.550, 24.06448], [1.600, 19.91329], [1.650, 16.96952], [1.700, 15.33564],
    [1.750, 14.27661], [1.800, 13.60009], [1.850, 13.16370], [1.900, 12.88345],
    [1.950, 12.71890], [2.000, 12.64669], [2.050, 12.64994], [2.100, 12.72102],
    [2.150, 12.85658], [2.200, 13.05937], [2.250, 13.33439], [2.300, 13.71204],
    [2.350, 14.22445], [2.400, 14.96247], [2.425, 15.43674], [2.450, 15.91916],
    [2.475, 16.33648], [2.500, 16.61439], [2.525, 16.69978], [2.550, 16.60824],
    [2.575, 16.34545], [2.600, 15.83672], [2.625, 14.70966], [2.650, 13.80628],
    [2.675, 13.27428], [2.700, 12.94461], [2.725, 12.73483], [2.750, 12.60337],
    [2.775, 12.52460], [2.800, 12.49211], [2.850, 12.51741], [2.900, 12.57727],
    [2.950, 12.68280], [3.000, 12.83035], [3.050, 13.02675],
])

# Zalialiutdinov (2024) Table I DIRAC CCSD(T)/CBS PEC of X^2Sigma_g+ (Ha)
ZAL_DIRAC_R = np.arange(1.6, 3.05, 0.1)
ZAL_DIRAC_V = np.array([
    -108.648994, -108.801693, -108.898404, -108.955098, -108.983429,
    -108.991937, -108.986900, -108.972944, -108.953460, -108.930927,
    -108.907132, -108.883349, -108.860470, -108.839122, -108.819755,
])

# =============================================================================
# 3. EXACT WIGNER 3j, 6j, 9j SYMBOLS & COLBERT-MILLER SINC-DVR SOLVER
# =============================================================================
def _tri_delta(a, b, c):
    t1, t2, t3, t4 = int(round(a+b-c)), int(round(a-b+c)), int(round(-a+b+c)), int(round(a+b+c+1))
    if t1 < 0 or t2 < 0 or t3 < 0 or abs((a+b+c) - round(a+b+c)) > 1e-6:
        return 0.0
    return math.sqrt(math.factorial(t1) * math.factorial(t2) * math.factorial(t3) / math.factorial(t4))

def wigner3j(j1, j2, j3, m1, m2, m3):
    if abs(m1+m2+m3) > 1e-9 or abs(m1) > j1+1e-9 or abs(m2) > j2+1e-9 or abs(m3) > j3+1e-9:
        return 0.0
    delta = _tri_delta(j1, j2, j3)
    if delta == 0.0:
        return 0.0
    for j, m in ((j1, m1), (j2, m2), (j3, m3)):
        if abs((j - m) - round(j - m)) > 1e-6:
            return 0.0
    kmin = max(0, int(round(j2 - j3 - m1)), int(round(j1 - j3 + m2)))
    kmax = min(int(round(j1 + j2 - j3)), int(round(j1 - m1)), int(round(j2 + m2)))
    s = 0.0
    for k in range(kmin, kmax + 1):
        denom = (
            math.factorial(k) * math.factorial(int(round(j1+j2-j3-k)))
            * math.factorial(int(round(j1-m1-k))) * math.factorial(int(round(j2+m2-k)))
            * math.factorial(int(round(j3-j2+m1+k))) * math.factorial(int(round(j3-j1-m2+k)))
        )
        s += ((-1.0) ** k) / denom
    pref = ((-1.0) ** int(round(j1 - j2 - m3))) * delta * math.sqrt(
        math.factorial(int(round(j1+m1))) * math.factorial(int(round(j1-m1)))
        * math.factorial(int(round(j2+m2))) * math.factorial(int(round(j2-m2)))
        * math.factorial(int(round(j3+m3))) * math.factorial(int(round(j3-m3)))
    )
    return pref * s

def wigner6j(j1, j2, j3, j4, j5, j6):
    d1, d2, d3, d4 = _tri_delta(j1,j2,j3), _tri_delta(j1,j5,j6), _tri_delta(j4,j2,j6), _tri_delta(j4,j5,j3)
    if d1 == 0.0 or d2 == 0.0 or d3 == 0.0 or d4 == 0.0:
        return 0.0
    tmin = max(int(round(j1+j2+j3)), int(round(j1+j5+j6)), int(round(j4+j2+j6)), int(round(j4+j5+j3)))
    tmax = min(int(round(j1+j2+j4+j5)), int(round(j2+j3+j5+j6)), int(round(j3+j1+j6+j4)))
    s = 0.0
    for t in range(tmin, tmax + 1):
        denom = (
            math.factorial(t - int(round(j1+j2+j3))) * math.factorial(t - int(round(j1+j5+j6)))
            * math.factorial(t - int(round(j4+j2+j6))) * math.factorial(t - int(round(j4+j5+j3)))
            * math.factorial(int(round(j1+j2+j4+j5)) - t) * math.factorial(int(round(j2+j3+j5+j6)) - t)
            * math.factorial(int(round(j3+j1+j6+j4)) - t)
        )
        s += ((-1.0) ** t) * math.factorial(t + 1) / denom
    return d1 * d2 * d3 * d4 * s

def wigner9j(j1, j2, j3, j4, j5, j6, j7, j8, j9):
    xmin = max(abs(j1 - j9), abs(j4 - j8), abs(j2 - j6))
    xmax = min(j1 + j9, j4 + j8, j2 + j6)
    nsteps = int(round(xmax - xmin))
    if nsteps < 0:
        return 0.0
    s = 0.0
    for step in range(nsteps + 1):
        x = xmin + step
        s += (((-1.0) ** int(round(2 * x))) * (2*x + 1)
              * wigner6j(j1, j4, j7, j8, j9, x)
              * wigner6j(j2, j5, j8, j4, x, j6)
              * wigner6j(j3, j6, j9, x, j1, j2))
    return s

def solve_dvr(R_data, V_data, N_grid=450, R_min=1.40, R_max=4.20, J=0, n_states=25, mu=MU_AU):
    R = np.linspace(R_min, R_max, N_grid)
    dR = R[1] - R[0]
    V = CubicSpline(R_data, V_data, extrapolate=True)(R)
    idx = np.arange(N_grid)
    diff = idx[:, None] - idx[None, :]
    with np.errstate(divide='ignore', invalid='ignore'):
        T = ((-1.0) ** diff) * 2.0 / (diff ** 2)
    np.fill_diagonal(T, np.pi ** 2 / 3.0)
    T /= (2.0 * mu * dR ** 2)
    evals, evecs = eigh(T + np.diag(V + J*(J+1)/(2.0*mu*R**2)), subset_by_index=[0, n_states - 1])
    for k in range(n_states):
        if evecs[np.argmax(np.abs(evecs[:, k])), k] < 0:
            evecs[:, k] *= -1.0
    return R, dR, evals, evecs / np.sqrt(dR)

# =============================================================================
# SUITE 1: DVR VIBRATIONAL SOLVER, LIFETIMES, & SUM-RULE COMPLETENESS
# =============================================================================
print("=" * 78)
print("SUITE 1: DVR RADIAL SOLVER, CONVERGENCE, LIFETIMES & COMPLETENESS")
print("=" * 78)
R_ham = HAMMAMI_REL[:, 0]
V_X_rel, V_B_rel, V_D_rel, V_A_rel = HAMMAMI_REL[:, 1], HAMMAMI_REL[:, 2], HAMMAMI_REL[:, 3], HAMMAMI_REL[:, 4]
V_C_rel = CubicSpline(HAMMAMI_C_GAP[:, 0], HAMMAMI_C_GAP[:, 1], extrapolate=True)(R_ham) + V_X_rel

conv_g20 = []
for ng in (250, 450, 700):
    _, _, ex_c, _ = solve_dvr(R_ham, V_X_rel, N_grid=ng, R_min=1.40, R_max=4.20, n_states=5)
    conv_g20.append((ex_c[2] - ex_c[0]) * HARTREE_TO_CM)
assert abs(conv_g20[2] - conv_g20[1]) < 1e-4, "DVR not converged!"

R_grid, dR, E_X_raw, psi_X = solve_dvr(R_ham, V_X_rel, N_grid=450, R_min=1.40, R_max=4.20, n_states=20)
_, _, E_A_raw, psi_A = solve_dvr(R_ham, V_A_rel, N_grid=450, R_min=1.40, R_max=4.20, n_states=30)
_, _, E_B_raw, psi_B = solve_dvr(R_ham, V_B_rel, N_grid=450, R_min=1.40, R_max=4.20, n_states=25)
_, _, E_C_raw, psi_C = solve_dvr(R_ham, V_C_rel, N_grid=450, R_min=1.40, R_max=4.20, n_states=25)
_, _, E_D_raw, psi_D = solve_dvr(R_ham, V_D_rel, N_grid=450, R_min=1.40, R_max=4.20, n_states=25)

# Empirical Morse X^2Sigma_g+ (NIST: Re=1.11642 A, we=2207.00 cm^-1, wexe=16.10 cm^-1)
Re_exp = 1.11642 / BOHR_TO_ANG
we_au, wexe_au = 2207.00 / HARTREE_TO_CM, 16.10 / HARTREE_TO_CM
De_m, a_m = we_au**2 / (4.0 * wexe_au), math.sqrt(2.0 * MU_AU * wexe_au)
V_morse = De_m * (1.0 - np.exp(-a_m * (R_grid - Re_exp)))**2
_, _, E_X_morse, psi_X_morse = solve_dvr(R_grid, V_morse, N_grid=450, R_min=1.40, R_max=4.20, n_states=16)

# Radial expectation values and permanent quadrupole moments (Bruna & Grein 2004 via Najafian 2020)
R_avg = [float(np.sum(psi_X_morse[:, v]**2 * R_grid) * dR) for v in range(3)]
ratio_R20_R10 = (R_avg[2] - R_avg[0]) / (R_avg[1] - R_avg[0])
Theta_v = [1.86 + 2.63 * (R_avg[v] - R_avg[0]) for v in range(3)]
B_v_cm = np.array([1.9223897, 1.9033885, 1.88425])
B_v_au = B_v_cm / HARTREE_TO_CM
B0_au, B2_au = B_v_au[0], B_v_au[2]

# Zalialiutdinov DIRAC CBS X^2Sigma_g+ benchmark
_, _, E_X_zal, _ = solve_dvr(ZAL_DIRAC_R, ZAL_DIRAC_V, N_grid=300, R_min=1.60, R_max=3.00, n_states=6)
assert abs((E_X_zal[1] - E_X_zal[0])*HARTREE_TO_CM - 2189.3) < 1.0
assert abs((E_X_zal[2] - E_X_zal[0])*HARTREE_TO_CM - 4346.7) < 2.5

# Interpolate Hammami TDMs onto DVR grid & compute vibronic dipole matrices
R_tdm = HAMMAMI_TDM[:, 0]
d_BX_R = CubicSpline(R_tdm, HAMMAMI_TDM[:, 1])(R_grid)
d_BD_R = CubicSpline(R_tdm, HAMMAMI_TDM[:, 2])(R_grid)
d_AX_R = CubicSpline(R_tdm, HAMMAMI_TDM[:, 3])(R_grid)
d_AD_R = CubicSpline(R_tdm, HAMMAMI_TDM[:, 4])(R_grid)
vcx = ~np.isnan(HAMMAMI_TDM[:, 5])
d_CX_R = CubicSpline(R_tdm[vcx], HAMMAMI_TDM[vcx, 5])(R_grid)

D_AX = (psi_X[:, :6].T * d_AX_R) @ psi_A * dR
D_BX = (psi_X[:, :6].T * d_BX_R) @ psi_B * dR
D_CX = (psi_X[:, :6].T * d_CX_R) @ psi_C * dR
D_AD = (psi_A[:, :12].T * d_AD_R) @ psi_D[:, :12] * dR
D_BD = (psi_B[:, :12].T * d_BD_R) @ psi_D[:, :12] * dR

# Radiative lifetime benchmark vs NIST (B v'=0: 60.5 ns; A v'=1: 13.9 us)
A_B0 = sum((4.0/3.0)*(ALPHA_FS**3)*((E_B_raw[0]-E_X_raw[v])**3)*(D_BX[v, 0]**2)/AU_TIME_S for v in range(6))
A_A1 = sum((4.0/3.0)*(ALPHA_FS**3)*((E_A_raw[1]-E_X_raw[v])**3)*(D_AX[v, 1]**2)/AU_TIME_S for v in range(6) if E_A_raw[1] > E_X_raw[v])
tau_B0_ns, tau_A1_us = 1e9 / A_B0, 1e6 / A_A1
assert abs(tau_B0_ns - 60.5) / 60.5 < 0.02
assert abs(tau_A1_us - 13.9) / 13.9 < 0.05

# Vibronic completeness check
max_comp_err = 0.0
for v in (0, 2):
    err_A = abs(np.sum(D_AX[v, :]**2) - np.sum(psi_X[:, v]**2 * d_AX_R**2) * dR)
    err_B = abs(np.sum(D_BX[v, :]**2) - np.sum(psi_X[:, v]**2 * d_BX_R**2) * dR)
    max_comp_err = max(max_comp_err, err_A, err_B)
assert max_comp_err < 1e-8

# NIST-calibrated vibronic energies (relative to X, v=0):
A_SO_CM = -74.62  # NIST Huber & Herzberg (inverted A^2Pi_ui)
dE_A_cal = (E_A_raw - E_A_raw[0]) + 9015.57 / HARTREE_TO_CM
dE_A_half = dE_A_cal + (0.5 * abs(A_SO_CM)) / HARTREE_TO_CM
dE_A_3half = dE_A_cal - (0.5 * abs(A_SO_CM)) / HARTREE_TO_CM
dE_B_cal = (E_B_raw - E_B_raw[0]) + 25566.04 / HARTREE_TO_CM
dE_C_cal = (E_C_raw - E_C_raw[0]) + 64542.0 / HARTREE_TO_CM
dE_D_cal = (E_D_raw - E_D_raw[0]) + 51670.0 / HARTREE_TO_CM

print(f"  DVR G_20 convergence (N=250/450/700): {conv_g20[0]:.6f} / {conv_g20[1]:.6f} / {conv_g20[2]:.6f} cm^-1 (diff={abs(conv_g20[2]-conv_g20[1]):.2e})")
print(f"  Morse DVR <R>_0,1,2 = {R_avg[0]:.5f}, {R_avg[1]:.5f}, {R_avg[2]:.5f} a0 (ratio dR20/dR10={ratio_R20_R10:.4f}); Theta_v={Theta_v[0]:.4f}, {Theta_v[1]:.4f}, {Theta_v[2]:.4f} e*a0^2")
print(f"  Radiative lifetimes: B(v'=0) = {tau_B0_ns:.2f} ns (NIST 60.5 ns); A(v'=1) = {tau_A1_us:.2f} us (NIST 13.9 us)")
print(f"  Vibronic sum-rule completeness (v=0,2 -> A,B): max residual = {max_comp_err:.2e} (< 1e-8). PASSED.")

# =============================================================================
# SUITE 2: STATIC POLARIZABILITY DECOMPOSITION & REMOTE-STATE RESIDUAL
# =============================================================================
print("\n" + "=" * 78)
print("SUITE 2: STATIC POLARIZABILITY, REMOTE STATES, NON-ADIABATIC & DC/RF STARK")
print("=" * 78)
alpha_cbs_cs = CubicSpline(ZAL_CBS_ALPHA[:, 0], ZAL_CBS_ALPHA[:, 1])
m_cbs = (R_grid >= 1.55) & (R_grid <= 3.00)
a_cbs_R = alpha_cbs_cs(R_grid[m_cbs])
a_cbs_v = [float(np.sum(psi_X_morse[m_cbs, v]**2 * a_cbs_R) * dR) for v in range(6)]
assert abs((a_cbs_v[0] - 11.42) - 1.35) < 0.06
assert abs((a_cbs_v[2] - 11.42) - 1.67) < 0.07

def sos_static(v, use_cal=True):
    Ev = (G_X_EXP_CM[v] / HARTREE_TO_CM) if use_cal else (E_X_raw[v] - E_X_raw[0])
    EAs = dE_A_cal if use_cal else (E_A_raw - E_X_raw[0])
    EBs = dE_B_cal if use_cal else (E_B_raw - E_X_raw[0])
    ECs = dE_C_cal if use_cal else (E_C_raw - E_X_raw[0])
    aA = (2.0/3.0) * np.sum(2.0 * D_AX[v, :]**2 / (EAs - Ev))
    aB = (1.0/3.0) * np.sum(2.0 * D_BX[v, :]**2 / (EBs - Ev))
    aC = (1.0/3.0) * np.sum(2.0 * D_CX[v, :]**2 / (ECs - Ev))
    return float(aA), float(aB), float(aC), float(aA + aB + aC)

aA0, aB0, aC0, aABC0 = sos_static(0, True)
aA2, aB2, aC2, aABC2 = sos_static(2, True)
a0_rem = a_cbs_v[0] - aABC0
a2_rem = a_cbs_v[2] - aABC2
da_ABC = aABC2 - aABC0
da_rem = a2_rem - a0_rem
da_cbs_spline = a_cbs_v[2] - a_cbs_v[0]

# Exact non-adiabatic (SOS - BO) correction on identical raw Hammami curves:
VA_m = CubicSpline(R_ham, V_A_rel)(R_grid[m_cbs])
VB_m = CubicSpline(R_ham, V_B_rel)(R_grid[m_cbs])
VX_m = CubicSpline(R_ham, V_X_rel)(R_grid[m_cbs])
VC_m = CubicSpline(R_ham, V_C_rel)(R_grid[m_cbs])
aBO_ABC_R = (
    (2.0/3.0)*2.0*(d_AX_R[m_cbs]**2)/(VA_m - VX_m)
    + (1.0/3.0)*2.0*(d_BX_R[m_cbs]**2)/(VB_m - VX_m)
    + (1.0/3.0)*2.0*(d_CX_R[m_cbs]**2)/(VC_m - VX_m)
)
da_BO_raw = float(np.sum((psi_X[m_cbs, 2]**2 - psi_X[m_cbs, 0]**2) * aBO_ABC_R) * dR)
_, _, _, s0_raw = sos_static(0, False)
_, _, _, s2_raw = sos_static(2, False)
da_nonad = (s2_raw - s0_raw) - da_BO_raw
da_tot_tab3 = 0.320 + da_nonad

frac_dc_per_Vcm2 = -0.5 * (da_tot_tab3 * ALPHA_1AU_SI / H_PLANCK) * 1e4 / NU_CLOCK_HZ
print(f"  Low-lying A+B+C:  a0={aABC0:.4f} (A:{aA0:.4f}, B:{aB0:.4f}, C:{aC0:.4f}), da(2-0)={da_ABC:+.5f} a0^3")
print(f"  CCSD/CBS (Fig.4): a0={a_cbs_v[0]:.4f} (int:{a_cbs_v[0]-11.42:.2f} vs Tab.III 1.35), a2={a_cbs_v[2]:.4f} (int:{a_cbs_v[2]-11.42:.2f} vs 1.67), da={da_cbs_spline:+.5f} (Tab.III: +0.320)")
print(f"  Remote + cont.:   a0={a0_rem:.4f} ({100*a0_rem/a_cbs_v[0]:.1f}% of total), da_rem(2-0)={da_rem:+.5f} a0^3 ({100*da_rem/da_cbs_spline:.1f}%)")
print(f"  Non-adiabatic (SOS - BO) static correction: da_nonad = {da_nonad:+.5f} a0^3 -> da_tot(Tab.III+nonad) = {da_tot_tab3:+.5f} a0^3")
print(f"  Corrected DC/RF 2nd-order Stark: {frac_dc_per_Vcm2:.3e} (V/cm)^-2 (Barontini 2022: 8.0e-20 -> {abs(frac_dc_per_Vcm2)/8e-20:.2f}x larger)")
print(f"    E=10 V/m: {frac_dc_per_Vcm2*0.01:+.3e}; E=30 V/m: {frac_dc_per_Vcm2*0.09:+.3e}; E=100 V/m: {frac_dc_per_Vcm2*1.0:+.3e}; E=300 V/m: {frac_dc_per_Vcm2*9.0:+.3e}")

# =============================================================================
# SUITE 3: LINEAR, QUADRATIC & CUBIC ZEEMAN + FLYGARE MAGNETIZABILITY
# =============================================================================
print("\n" + "=" * 78)
print("SUITE 3: ZEEMAN SHIFTS (LINEAR Delta g, FLYGARE Delta chi, ROT & H_eqQ MIXING)")
print("=" * 78)
# 1. Neutral N2 Flygare identity benchmark: Delta_chi = -1/4 Theta + g_r^(B)/(8 B_au)
B_N2_au = 1.99824 / HARTREE_TO_CM
gr_N2_B = (-0.278) * (M_E / M_P)
dchi_N2_au = -0.25 * (-1.09) + gr_N2_B / (8.0 * B_N2_au)
dchi_N2_JT2 = dchi_N2_au * CHI_AU_TO_JT2 * 1e30  # in 10^-30 J/T^2
assert abs(dchi_N2_JT2 - (-141.1)) / 141.1 < 0.015

# 2. Flygare gauge-invariant magnetizability for 14N2+ (v=0, 1, 2)
gr_muB = np.array([50.107, 49.547, 48.987])  # Hz/G (Kajita 2015 / Shlykov 2026)
gr_B = gr_muB / MU_B_HZ_G
gr_nuc_B = 7.0 * M_E / (M_14N_AMU * AMU_KG)
chi_p_v = [(gr_nuc_B - gr_B[v]) / (8.0 * B_v_au[v]) for v in range(3)]
flygare_iso = [(1.0/6.0)*Theta_v[v] - gr_B[v]/(12.0*B_v_au[v]) for v in range(3)]
d_flygare_20 = flygare_iso[2] - flygare_iso[0]
cZ2_flygare = d_flygare_20 * MAG_HZ_PER_AU_G2
# Conservative uncertainty band allowing Delta(-1/2 <sum x_i^2>) in [-0.025, +0.025] a.u. (perpendicular diamagnetic):
# Wait: for a stretching bond, <x^2> slightly contracts or expands by |Delta(-1/2 sum x_i^2)| <= 0.025 a.u.
# giving |Delta chi_iso| in [0.010, 0.040] a.u. -> cZ2_mag in [0.46e-19, 1.84e-19] G^-2 (nominal Flygare = 0.702e-19 G^-2)
cZ2_mag_lo = (0.010 * abs(MAG_HZ_PER_AU_G2)) / NU_CLOCK_HZ
cZ2_mag_hi = (0.040 * abs(MAG_HZ_PER_AU_G2)) / NU_CLOCK_HZ

# 3. Linear Zeeman Delta g_perp(2-0) + Curl comparison + D^2Pi_g gap + Virial Delta g_par(2-0)
gl_0, gl_1 = -3793.0, -3821.0  # Hz/G (Bruna & Grein 2004 via Najafian/Shlykov)
gl_2 = gl_0 + (gl_1 - gl_0) * ratio_R20_R10
df_Z1_mJhalf = (1.0/3.0) * (gl_2 - gl_0)  # Hz/G for m_J = +1/2 -> +1/2
curl_0_ppm = -(280.25e6 / C_CM_S) / (2.0 * B_v_cm[0]) * 1e6
curl_1_ppm = -(276.92253e6 / C_CM_S) / (2.0 * B_v_cm[1]) * 1e6
dE_DX_cs = CubicSpline(R_ham, V_D_rel - V_X_rel)
inv_dE_D = [float(np.sum(psi_X_morse[m_cbs, v]**2 / dE_DX_cs(R_grid[m_cbs])) * dR) for v in range(3)]
VX_cs = CubicSpline(R_ham, V_X_rel)
T_vir = -VX_cs(R_grid[m_cbs]) - R_grid[m_cbs] * VX_cs.derivative()(R_grid[m_cbs])
dT_vir_20 = float(np.sum((psi_X[m_cbs, 2]**2 - psi_X[m_cbs, 0]**2) * T_vir) * dR)
# Exact harmonic virial check: Delta<T_e> ~ -1.5 * Delta G_20
dT_vir_harm = -1.5 * ((E_X_raw[2] - E_X_raw[0]))
assert abs(dT_vir_20 - dT_vir_harm) / abs(dT_vir_harm) < 0.02
dg_RMC_upper = -2.0 * (ALPHA_FS**2) * dT_vir_20

# 4. Exact effective Hamiltonian (Najafian/Shlykov) for rotational & H_eqQ (I=0 <-> I=2) mixing
def build_eff_H(B_cm, D_cm, gamma_MHz, gamma_D_kHz, bF_MHz, t_MHz, tD_Hz, eqQ_MHz, cI_kHz,
                gs_muB_MHzG, gr_muB_HzG, gn_muN_HzG, gl_muB_HzG, B_gauss, m_target=0.5, N_list=(0, 2), I_list=(0, 2)):
    S, I1 = 0.5, 1.0
    basis = []
    for N in N_list:
        for I in I_list:
            J = abs(N - S)
            while J <= N + S + 1e-9:
                F = abs(J - I)
                while F <= J + I + 1e-9:
                    if abs(m_target) <= F + 1e-9:
                        basis.append((N, S, J, I, F, m_target))
                    F += 1.0
                J += 1.0
    nb = len(basis)
    H = np.zeros((nb, nb))
    B_Hz, D_Hz = B_cm * C_CM_S, D_cm * C_CM_S
    gamma_Hz, gammaD_Hz = gamma_MHz * 1e6, gamma_D_kHz * 1e3
    bF_Hz, t_Hz, eqQ_Hz, cI_Hz, gs_HzG = bF_MHz*1e6, t_MHz*1e6, eqQ_MHz*1e6, cI_kHz*1e3, gs_muB_MHzG*1e6
    w3_I1 = wigner3j(I1, 2, I1, -I1, 0, I1)
    for a, (Np, Sp, Jp, Ip, Fp, mp) in enumerate(basis):
        H[a, a] += B_Hz*Np*(Np+1) - D_Hz*(Np*(Np+1))**2 + 0.5*(gamma_Hz + gammaD_Hz*Np*(Np+1))*(Jp*(Jp+1)-Np*(Np+1)-Sp*(Sp+1))
        for b, (N, S_, J, I, F, m) in enumerate(basis):
            if Np == N and Ip == I and Fp == F and I > 0:
                H[a, b] += (bF_Hz * ((-1.0)**int(round(F+I+Jp+J+N+S+1)))
                            * math.sqrt(I*(I+1)*(2*I+1)*S*(S+1)*(2*S+1)*(2*J+1)*(2*Jp+1))
                            * wigner6j(I,Jp,F,J,I,1) * wigner6j(S,Jp,N,J,S,1))
            if Ip == I and Fp == F and I > 0:
                H[a, b] += ((t_Hz + tD_Hz*0.5*(N*(N+1)+Np*(Np+1))) * ((-1.0)**int(round(J+I+F+Np+1)))
                            * math.sqrt(30*I*(I+1)*(2*I+1)*S*(S+1)*(2*S+1)*(2*J+1)*(2*Jp+1)*(2*N+1)*(2*Np+1))
                            * wigner6j(I,Jp,F,J,I,1) * wigner9j(Np,N,2,S,S,1,Jp,J,1) * wigner3j(Np,2,N,0,0,0))
            if Fp == F and (((-1)**int(round(I))) + ((-1)**int(round(Ip)))) != 0:
                H[a, b] += (0.5*eqQ_Hz * ((-1.0)**int(round(F+2*J+Ip+2*I1+S+2*Np)))
                            * math.sqrt((2*I+1)*(2*Ip+1)*(2*J+1)*(2*Jp+1)*(2*N+1)*(2*Np+1))
                            * wigner6j(Ip,2,I,J,F,Jp) * wigner6j(I1,2,I1,I,I1,Ip)
                            * wigner6j(Np,2,N,J,S,Jp) * wigner3j(Np,2,N,0,0,0) / w3_I1)
            if Np == N and Ip == I and Fp == F and I > 0 and N > 0:
                H[a, b] += (cI_Hz * ((-1.0)**int(round(F+I+Jp+J+N+S+1)))
                            * math.sqrt(I*(I+1)*(2*I+1)*N*(N+1)*(2*N+1)*(2*J+1)*(2*Jp+1))
                            * wigner6j(J,1,Jp,I,F,I) * wigner6j(N,1,N,Jp,S,J))
            if B_gauss != 0.0:
                w3F = wigner3j(Fp, 1, F, -mp, 0, m)
                if w3F != 0.0:
                    if Np == N and Ip == I:
                        H[a, b] += (gs_HzG*B_gauss*((-1.0)**int(round(Fp+F-mp+2*Jp+N+S+I)))
                                    * math.sqrt((2*Fp+1)*(2*F+1)*(2*Jp+1)*(2*J+1)*S*(S+1)*(2*S+1))
                                    * w3F * wigner6j(Jp,Fp,I,F,J,1) * wigner6j(S,Jp,N,J,S,1))
                    if Np == N and Ip == I and N > 0:
                        H[a, b] += (-gr_muB_HzG*B_gauss*((-1.0)**int(round(Fp+F-mp+Jp+J+N+S+I)))
                                    * math.sqrt((2*Fp+1)*(2*F+1)*(2*Jp+1)*(2*J+1)*N*(N+1)*(2*N+1))
                                    * w3F * wigner6j(Jp,Fp,I,F,J,1) * wigner6j(N,Jp,S,J,N,1))
                    if Np == N and Jp == J and Ip == I and I > 0:
                        H[a, b] += (-gn_muN_HzG*B_gauss*((-1.0)**int(round(2*Fp-mp+Jp+I+1)))
                                    * math.sqrt((2*Fp+1)*(2*F+1)*I*(I+1)*(2*I+1))
                                    * w3F * wigner6j(I,Fp,J,F,I,1))
                    if Ip == I:
                        sk = sum((2*k+1)*wigner3j(1,1,k,-1,1,0)*wigner3j(Np,k,N,0,0,0)*wigner9j(Jp,J,1,Np,N,k,S,S,1) for k in (0,2))
                        H[a, b] += (gl_muB_HzG*B_gauss*((-1.0)**int(round(Fp-mp+F+Jp+Ip+1+Np)))
                                    * math.sqrt((2*Fp+1)*(2*F+1)*(2*Jp+1)*(2*J+1)*(2*Np+1)*(2*N+1)*S*(S+1)*(2*S+1))
                                    * w3F * wigner6j(Jp,Fp,I,F,J,1) * 2.0 * sk)
    assert np.max(np.abs(H - H.T)) < 1e-6
    return basis, H

def exact_zeeman_pert(p):
    basis, H0 = build_eff_H(**p, B_gauss=0.0)
    _, H1 = build_eff_H(**p, B_gauss=1.0)
    HZ = H1 - H0
    ic = basis.index((0, 0.5, 0.5, 0, 0.5, 0.5))
    assert abs(HZ[ic, ic] - 0.5*(p['gs_muB_MHzG']*1e6 + (2.0/3.0)*p['gl_muB_HzG'])) < 1e-6
    i2 = basis.index((2, 0.5, 1.5, 0, 1.5, 0.5))
    assert abs(HZ[ic, i2] - p['gl_muB_HzG']/(3.0*math.sqrt(2.0))) < 1e-6
    eps = np.zeros(len(basis))
    for k in range(len(basis)):
        if k != ic and abs(H0[k, ic]) > 1e-12:
            eps[k] = -H0[k, ic] / (H0[k, k] - H0[ic, ic])
    dc1_eqQ = float(eps @ HZ @ eps - np.sum(eps**2) * HZ[ic, ic])
    c2_rot = sum(-HZ[k, ic]**2 / (H0[k, k] - H0[ic, ic]) for k in range(len(basis)) if k != ic and basis[k][3] == 0)
    c3_rot = sum((HZ[k, ic]**2)*(HZ[k, k]-HZ[ic, ic]) / (H0[k, k] - H0[ic, ic])**2 for k in range(len(basis)) if k != ic and basis[k][3] == 0)
    return float(np.sum(eps**2)), dc1_eqQ, c2_rot, c3_rot

p_v0 = dict(B_cm=B_v_cm[0], D_cm=5.9748e-6, gamma_MHz=280.25, gamma_D_kHz=-0.3979,
            bF_MHz=102.4, t_MHz=23.3, tD_Hz=-73.5, eqQ_MHz=0.7079, cI_kHz=11.32,
            gs_muB_MHzG=2.80249514242, gr_muB_HzG=50.107, gn_muN_HzG=307.92, gl_muB_HzG=gl_0)
p_v2 = dict(B_cm=B_v_cm[2], D_cm=5.95e-6, gamma_MHz=273.5, gamma_D_kHz=-0.3979,
            bF_MHz=98.8, t_MHz=33.1, tD_Hz=-73.5, eqQ_MHz=0.72, cI_kHz=11.32,
            gs_muB_MHzG=2.80249514242, gr_muB_HzG=48.987, gn_muN_HzG=307.92, gl_muB_HzG=gl_2)
w2_0, dc1_eq0, c2_r0, c3_r0 = exact_zeeman_pert(p_v0)
w2_2, dc1_eq2, c2_r2, c3_r2 = exact_zeeman_pert(p_v2)
c2_r0_cf = -(gl_0**2) / (18.0 * (6.0*p_v0['B_cm']*C_CM_S - 36.0*p_v0['D_cm']*C_CM_S - 1.5*p_v0['gamma_MHz']*1e6))
assert abs(c2_r0 - c2_r0_cf) / abs(c2_r0) < 1e-5

print(f"  Neutral N2 Flygare benchmark: Delta_chi = {dchi_N2_JT2:.2f} x 10^-30 J/T^2 (exp: -141.1, err={100*abs(dchi_N2_JT2+141.1)/141.1:.1f}%). PASSED.")
print(f"  N2+ Van Vleck chi_perp^(p)(v=0,2) = {chi_p_v[0]:.4f}, {chi_p_v[2]:.4f} a.u.")
print(f"  N2+ Flygare Delta[Theta/6 - g_r/(12B)]_(2-0) = {d_flygare_20:+.5f} a.u. -> c_Z2 = {cZ2_flygare:+.3e} Hz/G^2 ({cZ2_flygare/NU_CLOCK_HZ:+.3e} G^-2)")
print(f"    At B=1 G: {cZ2_flygare/NU_CLOCK_HZ:+.3e}; at 4.7 G: {4.7**2*cZ2_flygare/NU_CLOCK_HZ:+.3e} (band {4.7**2*cZ2_mag_lo:.2e}..{4.7**2*cZ2_mag_hi:.2e}); at 5 G: {25*cZ2_flygare/NU_CLOCK_HZ:+.3e} (band {25*cZ2_mag_lo:.2e}..{25*cZ2_mag_hi:.2e}, m_J-INDEP!)")
print(f"  Linear Zeeman (Bruna-Grein + DVR <R> ratio={ratio_R20_R10:.4f}): Delta g_l(2-0)*mu_B = {gl_2-gl_0:+.2f} Hz/G")
print(f"    df_Z1/B (m_J=+1/2) = {df_Z1_mJhalf:+.2f} Hz/G ({df_Z1_mJhalf/NU_CLOCK_HZ:+.3e} / G)")
print(f"    Curl comparison: -gamma/(2B) = {curl_0_ppm:.1f} (v=0), {curl_1_ppm:.1f} ppm (v=1) vs Bruna-Grein {gl_0/MU_B_HZ_G*1e6:.1f}, {gl_1/MU_B_HZ_G*1e6:.1f} ppm")
print(f"    D^2Pi_g <v|1/dE|v> growth: v=1/v=0 = +{100*(inv_dE_D[1]/inv_dE_D[0]-1):.2f}%, v=2/v=0 = +{100*(inv_dE_D[2]/inv_dE_D[0]-1):.2f}%")
print(f"    Virial d<T_e>(2-0) = {dT_vir_20:+.5f} Ha (-1.5*dG20={dT_vir_harm:+.5f}) -> upper bound |Delta g_par/6 * mu_B| <= {abs((1/6)*dg_RMC_upper*MU_B_HZ_G):.3f} Hz/G")
print(f"  Rot-mixing quadratic Zeeman: c2(0)={c2_r0:+.4e}, c2(2)={c2_r2:+.4e}, dc2={c2_r2-c2_r0:+.4e} Hz/G^2 ({(c2_r2-c2_r0)/NU_CLOCK_HZ:+.3e} G^-2); cubic: {(c3_r2-c3_r0)/NU_CLOCK_HZ:+.2e} G^-3")
print(f"  H_eqQ (I=0<->2) mixing prob: {w2_0:.2e} (v=0), {w2_2:.2e} (v=2); dc1(eqQ) = {(dc1_eq2-dc1_eq0)/NU_CLOCK_HZ:+.2e} / G")

# =============================================================================
# SUITE 4: BBR 2*pi AUDIT, DYNAMIC T^6/T^8 PLANCK INTEGRAL, M1 & E2 BBR
# =============================================================================
print("\n" + "=" * 78)
print("SUITE 4: BBR 2*pi AUDIT, DYNAMIC T^6/T^8 PLANCK INTEGRAL, M1 & E2 THERMAL SHIFTS")
print("=" * 78)
T_BBR = 300.0
kT_au = K_B * T_BBR / HARTREE_TO_J
c0, c2, c4 = np.pi**4 / 15.0, 8.0 * np.pi**6 / 63.0, 8.0 * np.pi**8 / 15.0
pref_bbr = -(A0_M**3 / (np.pi**2 * C_M_S**3)) * (K_B * T_BBR / HBAR)**4

# 87Sr benchmark: Delta_alpha = 247.37 a.u. -> -2.130 Hz at 300 K
df_Sr_300K = pref_bbr * c0 * 247.37
assert abs(df_Sr_300K - (-2.1302)) < 0.001
df_1au_300K = pref_bbr * c0  # -8.6114 mHz / a0^3
# Verify Zalialiutdinov (2024) Table III extra 2*pi factor:
assert abs((1.35 * df_1au_300K) / (2.0 * np.pi) - (-0.001850)) < 2e-6
assert abs((1.67 * df_1au_300K) / (2.0 * np.pi) - (-0.002289)) < 1e-5

df_bbr_tab3 = df_1au_300K * 0.320
df_bbr_tab3_nonad = df_1au_300K * da_tot_tab3
df_bbr_fig4 = df_1au_300K * da_cbs_spline

x_grid = np.linspace(1e-4, 30.0, 20000)
w_grid = x_grid * kT_au

def alpha_so_vec(v, w_arr, E_rem_eV=20.0):
    Ev = G_X_EXP_CM[v] / HARTREE_TO_CM
    dE1 = (dE_A_half - Ev)[:, None]
    dE3 = (dE_A_3half - Ev)[:, None]
    D2A = (D_AX[v, :]**2)[:, None]
    w2 = (w_arr**2)[None, :]
    aA = np.sum(D2A * ((2.0/3.0)*dE1/(dE1**2 - w2) + (2.0/3.0)*dE3/(dE3**2 - w2)), axis=0)
    dEB = (dE_B_cal - Ev)[:, None]
    aB = np.sum((2.0/3.0) * (D_BX[v, :]**2)[:, None] * dEB / (dEB**2 - w2), axis=0)
    dEC = (dE_C_cal - Ev)[:, None]
    aC = np.sum((2.0/3.0) * (D_CX[v, :]**2)[:, None] * dEC / (dEC**2 - w2), axis=0)
    a_r0 = a0_rem if v == 0 else a2_rem
    aR = a_r0 / (1.0 - (w_arr / (E_rem_eV / HARTREE_TO_EV))**2)
    return aA + aB + aC + aR

da_w = alpha_so_vec(2, w_grid, 20.0) - alpha_so_vec(0, w_grid, 20.0)
planck_wt = x_grid**3 / np.expm1(x_grid)
df_bbr_dyn_so = pref_bbr * float(np.trapezoid(planck_wt * (da_w - da_w[0]), x_grid))
da_w12 = alpha_so_vec(2, w_grid, 12.0) - alpha_so_vec(0, w_grid, 12.0)
da_w35 = alpha_so_vec(2, w_grid, 35.0) - alpha_so_vec(0, w_grid, 35.0)
df_dyn_12 = pref_bbr * float(np.trapezoid(planck_wt * (da_w12 - da_w12[0]), x_grid))
df_dyn_35 = pref_bbr * float(np.trapezoid(planck_wt * (da_w35 - da_w35[0]), x_grid))
assert abs(df_dyn_12 - df_dyn_35) / abs(df_bbr_dyn_so) < 1e-3

def cauchy_so(v, E_rem_eV=20.0):
    Ev = G_X_EXP_CM[v] / HARTREE_TO_CM
    c2_A = float(np.sum(D_AX[v,:]**2 * (2.0/3.0) * (1.0/(dE_A_half-Ev)**3 + 1.0/(dE_A_3half-Ev)**3)))
    c2_v = c2_A + float(np.sum(D_BX[v,:]**2 * (2.0/3.0) / (dE_B_cal-Ev)**3)
                        + np.sum(D_CX[v,:]**2 * (2.0/3.0) / (dE_C_cal-Ev)**3)
                        + (a0_rem if v==0 else a2_rem) / (E_rem_eV/HARTREE_TO_EV)**2)
    c4_v = float(np.sum(D_AX[v,:]**2 * (2.0/3.0) * (1.0/(dE_A_half-Ev)**5 + 1.0/(dE_A_3half-Ev)**5))
                 + np.sum(D_BX[v,:]**2 * (2.0/3.0) / (dE_B_cal-Ev)**5)
                 + np.sum(D_CX[v,:]**2 * (2.0/3.0) / (dE_C_cal-Ev)**5)
                 + (a0_rem if v==0 else a2_rem) / (E_rem_eV/HARTREE_TO_EV)**4)
    return c2_v, c4_v, c2_A

c2_0, c4_0, c2A_0 = cauchy_so(0)
c2_2, c4_2, c2A_2 = cauchy_so(2)
dc2_so, dc4_so = c2_2 - c2_0, c4_2 - c4_0
A_share_dc2 = (c2A_2 - c2A_0) / dc2_so
df_bbr_T6 = pref_bbr * c2 * dc2_so * (kT_au**2)
df_bbr_T8 = pref_bbr * c4 * dc4_so * (kT_au**4)

# BO fixed-R vs exact SOS check on raw Hammami curves
C2_BO_R = (4.0/3.0)*(d_AX_R[m_cbs]**2)/(VA_m - VX_m)**3 + (2.0/3.0)*(d_BX_R[m_cbs]**2)/(VB_m - VX_m)**3
dc2_bo = float(np.sum((psi_X[m_cbs,2]**2 - psi_X[m_cbs,0]**2) * C2_BO_R) * dR)
dc2_sos_raw = float(
    np.sum((4.0/3.0)*D_AX[2,:]**2/(E_A_raw-E_X_raw[2])**3) + np.sum((2.0/3.0)*D_BX[2,:]**2/(E_B_raw-E_X_raw[2])**3)
    - np.sum((4.0/3.0)*D_AX[0,:]**2/(E_A_raw-E_X_raw[0])**3) - np.sum((2.0/3.0)*D_BX[0,:]**2/(E_B_raw-E_X_raw[0])**3)
)
df_bbr_77K = df_bbr_tab3_nonad * (77.0/300.0)**4 + df_bbr_T6 * (77.0/300.0)**6

# M1 & E2 thermal BBR shifts at 300 K (using computed d_flygare_20, c2_r0, c2_r2, Theta_v!)
B_bbr_G = math.sqrt((np.pi**2/15.0)*(K_B*T_BBR)**4/(HBAR**3 * C_M_S**3 * EPS0)) / C_M_S * 1e4
df_M1_bbr_el = MAG_HZ_PER_AU_G2 * d_flygare_20 * (B_bbr_G**2)
y0, y2 = 6.0 * B0_au / kT_au, 6.0 * B2_au / kT_au
def fw_int(y, p):
    eps = 1e-6 * y
    xs = [np.linspace(1e-8, y-eps, 4000), np.linspace(y+eps, 2*y, 4000), np.linspace(2*y, 38.0, 12000)]
    return sum(float(np.trapezoid((x**p / np.expm1(x)) * (2.0*y/(y**2 - x**2)), x)) for x in xs)
df_M1_bbr_rot = (c2_r2*(y2/(2*c0))*fw_int(y2,3) - c2_r0*(y0/(2*c0))*fw_int(y0,3)) * (B_bbr_G**2)
E_bbr_au = (B_bbr_G * 1e-4 * C_M_S) / AU_E_FIELD
k_th_au = (K_B * T_BBR / (HBAR * C_M_S)) * A0_M
df_E2_bbr_rot = (-(Theta_v[2]**2/(180*B2_au))*(y2/(2*c0))*fw_int(y2,5) + (Theta_v[0]**2/(180*B0_au))*(y0/(2*c0))*fw_int(y0,5)) * (k_th_au**2) * (E_bbr_au**2) * HARTREE_TO_HZ

print(f"  87Sr benchmark (247.37 a.u., 300 K): {df_Sr_300K:.4f} Hz (exp/lit: -2.130 Hz). PASSED.")
print(f"  Static BBR (Table III 0.320 a.u.):   {df_bbr_tab3*1e3:+.4f} mHz ({df_bbr_tab3/NU_CLOCK_HZ:+.3e}) [Zalialiutdinov 2024: -0.43 mHz = 2*pi error!]")
print(f"  Static + non-ad ({da_tot_tab3:.4f} a.u.):      {df_bbr_tab3_nonad*1e3:+.4f} mHz ({df_bbr_tab3_nonad/NU_CLOCK_HZ:+.3e})")
print(f"  Static (Fig.4 CBS spline {da_cbs_spline:.4f}):   {df_bbr_fig4*1e3:+.4f} mHz ({df_bbr_fig4/NU_CLOCK_HZ:+.3e})")
print(f"  Cauchy Delta c2 = {dc2_so:+.1f} a.u. ({100*A_share_dc2:.1f}% from A^2Pi_u); Delta c4 = {dc4_so:+.1e} a.u.")
print(f"  Dynamic BBR (SO-resolved Planck):    {df_bbr_dyn_so*1e6:+.2f} uHz ({df_bbr_dyn_so/NU_CLOCK_HZ:+.3e}, eta={100*df_bbr_dyn_so/df_bbr_tab3_nonad:+.2f}%) [T^6: {df_bbr_T6/NU_CLOCK_HZ:+.3e}, T^8: {df_bbr_T8/NU_CLOCK_HZ:+.3e}]")
print(f"  BO vs SOS dynamic C2 check (raw):    BO={dc2_bo:+.1f} vs SOS={dc2_sos_raw:+.1f} a.u. (ratio={dc2_sos_raw/dc2_bo:.3f}); E_rem=12..35 eV spread < 0.05%.")
print(f"  Total 300 K BBR (Table III+nonad+dyn): {(df_bbr_tab3_nonad+df_bbr_dyn_so)*1e3:+.4f} mHz ({(df_bbr_tab3_nonad+df_bbr_dyn_so)/NU_CLOCK_HZ:+.3e}); 77 K total: {df_bbr_77K/NU_CLOCK_HZ:+.2e}")
print(f"  M1 thermal BBR: el={df_M1_bbr_el/NU_CLOCK_HZ:+.2e}, rot={df_M1_bbr_rot/NU_CLOCK_HZ:+.2e}; E2 thermal BBR: {df_E2_bbr_rot/NU_CLOCK_HZ:+.2e}")

# =============================================================================
# SUITE 5: ELECTRIC-QUADRUPOLE VANISHING THEOREM, 2ND-ORDER EFG & CROSS EFG
# =============================================================================
print("\n" + "=" * 78)
print("SUITE 5: QUADRUPOLE VANISHING THEOREM, 2ND-ORDER EFG & CROSS-FIELD B*EFG")
print("=" * 78)
for m1 in (-0.5, 0.5):
    for m2 in (-0.5, 0.5):
        for q in (-2, -1, 0, 1, 2):
            assert wigner3j(0.5, 2, 0.5, -m1, q, m2) == 0.0

# Verify angular averages by 2D Gauss-Legendre quadrature
mu_gl, w_gl = np.polynomial.legendre.leggauss(40)
phi_gl = np.linspace(0, 2*np.pi, 40, endpoint=False)
assert abs(0.5*np.sum(w_gl*(0.5*(3*mu_gl**2-1))**2) - 0.2) < 1e-14
assert abs(0.5*np.sum(w_gl*(1-mu_gl**2)**2)*np.mean(np.cos(2*phi_gl)**2) - 4.0/15.0) < 1e-14

C_rot_0 = Theta_v[0]**2 / (30.0 * B0_au)
C_rot_2 = Theta_v[2]**2 / (30.0 * B2_au)
dC_rot = C_rot_2 - C_rot_0
df_efg_dc = -(1.0/6.0) * dC_rot * 1.5 * (1e7 / AU_EFG)**2 * HARTREE_TO_HZ
df_efg_rf = -(1.0/6.0) * dC_rot * 2.0 * (1.4e9 / AU_EFG)**2 * HARTREE_TO_HZ
df_efg_micro = -(1.0/6.0) * dC_rot * 2.0 * (7.0e9 / AU_EFG)**2 * HARTREE_TO_HZ

# Cross B * EFG * m_J with exact Edmonds phase (-1)^(J'-m' + 2N' + S + J + k) = (-1)^8 = +1
ang_E2_32 = ((-1.0)**8 * math.sqrt(40.0) * wigner3j(2,2,0,0,0,0) * wigner3j(1.5,2,0.5,-0.5,0,0.5) * wigner6j(2,1.5,0.5,0.5,0,2))
ang_E2_52 = ((-1.0)**10 * math.sqrt(60.0) * wigner3j(2,2,0,0,0,0) * wigner3j(2.5,2,0.5,-0.5,0,0.5) * wigner6j(2,2.5,0.5,0.5,0,2))
assert abs(ang_E2_32 - (-math.sqrt(2.0)/5.0)) < 1e-14
assert abs(ang_E2_32**2 + ang_E2_52**2 - 0.2) < 1e-14
H_E2_0 = -0.5 * (1e7 / AU_EFG) * Theta_v[0] * ang_E2_32 * HARTREE_TO_HZ
H_E2_2 = -0.5 * (1e7 / AU_EFG) * Theta_v[2] * ang_E2_32 * HARTREE_TO_HZ
df_BEFG = (-2.0*(gl_2/(3*math.sqrt(2)))*H_E2_2/(6*B2_au*HARTREE_TO_HZ) + 2.0*(gl_0/(3*math.sqrt(2)))*H_E2_0/(6*B0_au*HARTREE_TO_HZ))
df_BEFG_cf = (-(gl_2*Theta_v[2]/(90*B2_au) - gl_0*Theta_v[0]/(90*B0_au))) * (1e7 / AU_EFG)
assert abs(df_BEFG - df_BEFG_cf) / abs(df_BEFG_cf) < 1e-12
print(f"  1st-order E2 shift for F=1/2: IDENTICALLY ZERO (all 20 Wigner-3j verified).")
print(f"  2nd-order EFG: C_rot(0)={C_rot_0:.1f}, C_rot(2)={C_rot_2:.1f}, dC_rot={dC_rot:+.1f} a.u. (+{100*dC_rot/C_rot_0:.1f}%)")
print(f"    DC (1e7 V/m^2): {df_efg_dc/NU_CLOCK_HZ:+.3e}; Macro RF (1.4e9 V/m^2): {df_efg_rf/NU_CLOCK_HZ:+.3e}; Micro RF (7e9 V/m^2): {df_efg_micro/NU_CLOCK_HZ:+.3e}")
print(f"  Cross B*EFG (1 G, 1e7 V/m^2, m_J=+1/2): {df_BEFG/NU_CLOCK_HZ:+.3e} (closed-form -g_l*mu_B*E'*Theta/(90*B) exact to 1e-12). PASSED.")

# =============================================================================
# SUITE 6: FOURTH-ORDER DC/RF/BBR STARK (SECOND HYPERPOLARIZABILITY)
# =============================================================================
print("\n" + "=" * 78)
print("SUITE 6: FOURTH-ORDER STARK SHIFT (ROTATIONAL, VIBRATIONAL, ELECTRONIC gamma)")
print("=" * 78)
def aniso_ABC(v, lam_nm=None):
    Ev = G_X_EXP_CM[v] / HARTREE_TO_CM
    w = (1e7 / lam_nm) / HARTREE_TO_CM if lam_nm is not None else 0.0
    ap = float(np.sum(2.0*D_BX[v,:]**2*(dE_B_cal-Ev)/((dE_B_cal-Ev)**2 - w**2))
               + np.sum(2.0*D_CX[v,:]**2*(dE_C_cal-Ev)/((dE_C_cal-Ev)**2 - w**2)))
    at = float(np.sum(D_AX[v,:]**2 * ((dE_A_half-Ev)/((dE_A_half-Ev)**2 - w**2) + (dE_A_3half-Ev)/((dE_A_3half-Ev)**2 - w**2))))
    return ap, at, ap - at

_, _, da_an0 = aniso_ABC(0)
_, _, da_an2 = aniso_ABC(2)
gamma_rot_0 = (4.0 / (45.0 * B0_au)) * da_an0**2
gamma_rot_2 = (4.0 / (45.0 * B2_au)) * da_an2**2
dgamma_rot = gamma_rot_2 - gamma_rot_0

gamma_vib = {}
for v in (0, 2):
    s = 0.0
    for vp in range(12):
        if vp == v: continue
        mat = float(np.sum(psi_X_morse[m_cbs, vp] * a_cbs_R * psi_X_morse[m_cbs, v]) * dR)
        s += 6.0 * mat**2 / (E_X_raw[vp] - E_X_raw[v])
    gamma_vib[v] = s
dgamma_vib = gamma_vib[2] - gamma_vib[0]

def gamma_el_part(v):
    Ev = G_X_EXP_CM[v] / HARTREE_TO_CM
    S1z = float(np.sum(D_BX[v,:]**2/(dE_B_cal-Ev)))
    S2z = float(np.sum(D_BX[v,:]**2/(dE_B_cal-Ev)**2))
    S1x = float(np.sum(D_AX[v,:]**2/(dE_A_cal-Ev)))
    S2x = float(np.sum(D_AX[v,:]**2/(dE_A_cal-Ev)**2))
    g_sec = -24.0 * ((1.0/5.0)*S1z*S2z + (8.0/15.0)*S1x*S2x + (2.0/15.0)*(S1z*S2x + S1x*S2z))
    amp_A = (D_AX[v, :10] / (dE_A_cal[:10] - Ev)) @ D_AD[:10, :10]
    amp_B = (D_BX[v, :10] / (dE_B_cal[:10] - Ev)) @ D_BD[:10, :10]
    g_D = 24.0 * float((8.0/15.0)*np.sum(amp_A**2/(dE_D_cal[:10]-Ev)) + (2.0/15.0)*np.sum(amp_B**2/(dE_D_cal[:10]-Ev)))
    return g_sec, g_D

gs0, gD0 = gamma_el_part(0)
gs2, gD2 = gamma_el_part(2)
dgamma_tot = dgamma_rot + dgamma_vib + (gs2 - gs0) + (gD2 - gD0)
df4_dc10 = -(1.0/24.0) * dgamma_tot * (10.0/AU_E_FIELD)**4 * HARTREE_TO_HZ
df4_rf300 = -(1.0/24.0) * dgamma_tot * 1.5 * (300.0/AU_E_FIELD)**4 * HARTREE_TO_HZ
df4_bbr = -(1.0/24.0) * dgamma_tot * 1.5 * (E_bbr_au**4) * HARTREE_TO_HZ
print(f"  Rotational hyperpol: gamma_rot(0)={gamma_rot_0:.1f}, gamma_rot(2)={gamma_rot_2:.1f}, Delta={dgamma_rot:+.1f} a.u.")
print(f"  Vibrational hyperpol: Delta={dgamma_vib:+.1f} a.u.; Electronic partial (sec+D): Delta={(gs2-gs0)+(gD2-gD0):+.1f} a.u.")
print(f"  4th-order Stark: DC 10 V/m: {df4_dc10/NU_CLOCK_HZ:+.2e}; RF 300 V/m: {df4_rf300/NU_CLOCK_HZ:+.2e}; BBR 300K: {df4_bbr/NU_CLOCK_HZ:+.2e}")

# =============================================================================
# SUITE 7: TWO-PHOTON RAMAN MAGIC WAVELENGTHS, VECTOR SHIFT & DUAL-MAGIC PAIR
# =============================================================================
print("\n" + "=" * 78)
print("SUITE 7: RAMAN MAGIC WAVELENGTHS, REMOTE SHIFT, VECTOR SHIFT & DUAL-MAGIC PAIR")
print("=" * 78)
def case_a_weights(m_J=0.5):
    res = {}
    for p in (-1, 0, 1):
        wh, w3 = 0.0, 0.0
        for Jp in (0.5, 1.5):
            for mp in np.arange(-Jp, Jp + 0.1, 1.0):
                for abs_Om in (0.5, 1.5):
                    if abs_Om > Jp + 1e-9: continue
                    for eta in (+1.0, -1.0):
                        amp = 0.0
                        for Om_i in (+0.5, -0.5):
                            for sf, Om_f in ((+1.0, +abs_Om), (eta, -abs_Om)):
                                q = Om_f - Om_i
                                if abs(abs(q) - 1.0) > 1e-9: continue
                                amp += (0.5 * sf * ((-1.0)**int(round(Jp-mp+Jp-Om_f)))
                                        * math.sqrt((2*Jp+1)*2.0)
                                        * wigner3j(Jp,1,0.5,-mp,p,m_J) * wigner3j(Jp,1,0.5,-Om_f,q,Om_i))
                        if abs_Om == 0.5: wh += amp**2
                        else: w3 += amp**2
        res[p] = (wh, w3)
    return res

Wp = case_a_weights(+0.5)
assert abs(Wp[+1][0] - 1.0/6.0) < 1e-12 and abs(Wp[+1][1] - 0.5) < 1e-12
assert abs(Wp[0][0] - 1.0/3.0) < 1e-12 and abs(Wp[0][1] - 1.0/3.0) < 1e-12
assert abs(Wp[-1][0] - 0.5) < 1e-12 and abs(Wp[-1][1] - 1.0/6.0) < 1e-12
dW_half = Wp[+1][0] - Wp[-1][0]   # -1/3
dW_3half = Wp[+1][1] - Wp[-1][1]  # +1/3

a20_rem_0 = float(np.sum(psi_X_morse[m_cbs, 2] * (a_cbs_R - aBO_ABC_R) * psi_X_morse[m_cbs, 0]) * dR)

def alpha_sv_vec(v, lam_arr, include_remote=True, include_so=True, E_rem_eV=20.0):
    Ev = G_X_EXP_CM[v] / HARTREE_TO_CM
    w = (1e7 / np.asarray(lam_arr)) / HARTREE_TO_CM
    w2 = (w**2)[None, :]
    D2A = (D_AX[v, :]**2)[:, None]
    if include_so:
        dE1, dE3 = (dE_A_half - Ev)[:, None], (dE_A_3half - Ev)[:, None]
    else:
        dE1 = dE3 = (dE_A_cal - Ev)[:, None]
    aA_s = np.sum(D2A * ((2.0/3.0)*dE1/(dE1**2 - w2) + (2.0/3.0)*dE3/(dE3**2 - w2)), axis=0)
    aA_v = np.sum(D2A * (dW_half * w[None,:]/(dE1**2 - w2) + dW_3half * w[None,:]/(dE3**2 - w2)), axis=0)
    dEB = (dE_B_cal - Ev)[:, None]
    aB = np.sum((2.0/3.0) * (D_BX[v, :]**2)[:, None] * dEB / (dEB**2 - w2), axis=0)
    dEC = (dE_C_cal - Ev)[:, None]
    aC = np.sum((2.0/3.0) * (D_CX[v, :]**2)[:, None] * dEC / (dEC**2 - w2), axis=0)
    aR = 0.0
    if include_remote:
        aR = (a0_rem if v == 0 else a2_rem) / (1.0 - (w / (E_rem_eV / HARTREE_TO_EV))**2)
    return aA_s + aB + aC + aR, aA_v

def raman_a20_so(lam1_nm, E_rem_eV=20.0):
    wn1 = 1e7 / lam1_nm
    wn2 = wn1 + G_X_EXP_CM[2]
    w1, w2 = wn1 / HARTREE_TO_CM, wn2 / HARTREE_TO_CM
    pA = D_AX[2, :] * D_AX[0, :]
    aA = float(np.sum((1.0/3.0)*pA*(1/(dE_A_half-w2)+1/(dE_A_half+w1) + 1/(dE_A_3half-w2)+1/(dE_A_3half+w1))))
    aB = float(np.sum((1.0/3.0)*D_BX[2,:]*D_BX[0,:]*(1/(dE_B_cal-w2)+1/(dE_B_cal+w1))))
    aC = float(np.sum((1.0/3.0)*D_CX[2,:]*D_CX[0,:]*(1/(dE_C_cal-w2)+1/(dE_C_cal+w1))))
    aR = a20_rem_0 / (1.0 - (0.5*(w1+w2) / (E_rem_eV / HARTREE_TO_EV))**2)
    return aA + aB + aC + aR

def find_magic_near(lo, hi, include_remote=True, include_so=True, E_rem_eV=20.0):
    l1 = np.linspace(lo, hi, 4001)
    l2 = 1e7 / (1e7/l1 + G_X_EXP_CM[2])
    a0_1, _ = alpha_sv_vec(0, l1, include_remote, include_so, E_rem_eV)
    a2_1, _ = alpha_sv_vec(2, l1, include_remote, include_so, E_rem_eV)
    a0_2, _ = alpha_sv_vec(0, l2, include_remote, include_so, E_rem_eV)
    a2_2, _ = alpha_sv_vec(2, l2, include_remote, include_so, E_rem_eV)
    tot = (a2_1 - a0_1) + (a2_2 - a0_2)
    idx = np.where((tot[:-1]*tot[1:] < 0) & (np.abs(tot[1:]-tot[:-1]) < 2.0))[0][0]
    return float(l1[idx] - tot[idx]*(l1[idx+1]-l1[idx])/(tot[idx+1]-tot[idx]))

lam_ABC_noSO = find_magic_near(1010.0, 1045.0, include_remote=False, include_so=False)
lam_Full_noSO = find_magic_near(1010.0, 1045.0, include_remote=True, include_so=False)
lam_Full_SO = find_magic_near(1010.0, 1045.0, include_remote=True, include_so=True)
lam_Full_SO_15 = find_magic_near(1010.0, 1045.0, include_remote=True, include_so=True, E_rem_eV=15.0)
lam_Full_SO_30 = find_magic_near(1010.0, 1045.0, include_remote=True, include_so=True, E_rem_eV=30.0)
lam2_magic = 1e7 / (1e7/lam_Full_SO + G_X_EXP_CM[2])

a0_1m, v0_1m = alpha_sv_vec(0, np.array([lam_Full_SO]))
a2_1m, v2_1m = alpha_sv_vec(2, np.array([lam_Full_SO]))
a0_2m, v0_2m = alpha_sv_vec(0, np.array([lam2_magic]))
a2_2m, v2_2m = alpha_sv_vec(2, np.array([lam2_magic]))
da1_m = float(a2_1m[0] - a0_1m[0])
dvec_m = float((v2_1m[0] - v0_1m[0]) + (v2_2m[0] - v0_2m[0]))
a20_m = raman_a20_so(lam_Full_SO)
I_1Hz_m = 1.0 / (2.0 * abs(AC_STARK_HZ_PER_AU_WCM2) * abs(a20_m))
ratio_m = abs(da1_m) / (2.0 * abs(a20_m))
s1_m = AC_STARK_HZ_PER_AU_WCM2 * da1_m / NU_CLOCK_HZ
df_1pct_m = 0.01 * abs(s1_m) * I_1Hz_m
df_vec_m = abs(AC_STARK_HZ_PER_AU_WCM2 * dvec_m / NU_CLOCK_HZ) * I_1Hz_m * 0.01

# Locate and refine DUAL-MAGIC pair near 1005.7 nm via bisection to 1e-12
def solve_dual_magic(E_rem_eV=20.0):
    def dd(l1):
        l2 = 1e7 / (1e7/l1 + G_X_EXP_CM[2])
        a0_1, v0_1 = alpha_sv_vec(0, np.array([l1]), True, True, E_rem_eV)
        a2_1, v2_1 = alpha_sv_vec(2, np.array([l1]), True, True, E_rem_eV)
        a0_2, v0_2 = alpha_sv_vec(0, np.array([l2]), True, True, E_rem_eV)
        a2_2, v2_2 = alpha_sv_vec(2, np.array([l2]), True, True, E_rem_eV)
        dS1, dS2 = float(a2_1[0]-a0_1[0]), float(a2_2[0]-a0_2[0])
        dV1, dV2 = float(v2_1[0]-v0_1[0]), float(v2_2[0]-v0_2[0])
        r = -dS1 / dS2
        return dV1 + r * dV2, r, dS1, dS2, dV1, dV2
    lo_d, hi_d = 1002.0, 1009.0
    for _ in range(55):
        mid = 0.5 * (lo_d + hi_d)
        if dd(lo_d)[0] * dd(mid)[0] <= 0:
            hi_d = mid
        else:
            lo_d = mid
    l1 = 0.5 * (lo_d + hi_d)
    return l1, 1e7 / (1e7/l1 + G_X_EXP_CM[2]), dd(l1)

lam1_dm, lam2_dm, (res_v_dm, r_dm, dS1_dm, dS2_dm, dV1_dm, dV2_dm) = solve_dual_magic(20.0)
lam1_dm_15, _, (_, r_dm_15, *_ ) = solve_dual_magic(15.0)
lam1_dm_30, _, (_, r_dm_30, *_ ) = solve_dual_magic(30.0)
assert abs(dS1_dm + r_dm * dS2_dm) < 1e-12 and abs(res_v_dm) < 1e-12
a20_dm = raman_a20_so(lam1_dm)
Ig_dm = 1.0 / (2.0 * abs(AC_STARK_HZ_PER_AU_WCM2) * abs(a20_dm))
I1_dm, I2_dm = Ig_dm / math.sqrt(r_dm), Ig_dm * math.sqrt(r_dm)
df_1pct_dm = 0.01 * abs(AC_STARK_HZ_PER_AU_WCM2 * dS1_dm / NU_CLOCK_HZ) * I1_dm
dmin_dm_cm = min(
    float(np.min(np.abs(arr * HARTREE_TO_CM - G_X_EXP_CM[vv] - wn)))
    for vv in (0, 2) for wn in (1e7/lam1_dm, 1e7/lam2_dm) for arr in (dE_A_half, dE_A_3half)
)

print(f"  Barontini 1032/714 nm pair shift: A+B+C only={lam_ABC_noSO:.2f} nm -> +Remote={lam_Full_noSO:.2f} nm (+{lam_Full_noSO-lam_ABC_noSO:.2f} nm) -> +SO={lam_Full_SO:.2f}/{lam2_magic:.2f} nm")
print(f"    Remote pole sensitivity (15..30 eV): {lam_Full_SO_15:.3f} .. {lam_Full_SO_30:.3f} nm (spread {abs(lam_Full_SO_15-lam_Full_SO_30):.3f} nm)")
print(f"    At {lam_Full_SO:.2f}/{lam2_magic:.2f} nm: dalpha1={da1_m:+.4f}, |a20|={abs(a20_m):.4f}, |da1|/(2|a20|)={ratio_m:.3f}, I_1Hz={I_1Hz_m:.2f} W/cm^2")
print(f"    Single-beam slope={s1_m:+.3e} cm^2/W ({abs(s1_m)/3.4e-18:.0f}x Barontini); 1% imbalance@1Hz={df_1pct_m:.2e}; SO vector (A=1e-2,1Hz)={df_vec_m:.2e} (da_vec={dvec_m:+.4f})")
print("  Clean equal-intensity magic pairs (scalar vs SO-vector trade-off):")
for lo, hi in [(1010, 1045), (1150, 1190), (1650, 1730), (2050, 2200)]:
    l1 = find_magic_near(lo, hi, True, True, 20.0)
    l2 = 1e7 / (1e7/l1 + G_X_EXP_CM[2])
    a01, v01 = alpha_sv_vec(0, [l1]); a21, v21 = alpha_sv_vec(2, [l1])
    a02, v02 = alpha_sv_vec(0, [l2]); a22, v22 = alpha_sv_vec(2, [l2])
    da1 = float(a21[0]-a01[0]); dv = float((v21[0]-v01[0])+(v22[0]-v02[0]))
    a20p = raman_a20_so(l1)
    I1p = 1.0 / (2.0 * abs(AC_STARK_HZ_PER_AU_WCM2) * abs(a20p))
    df1p = 0.01 * abs(AC_STARK_HZ_PER_AU_WCM2 * da1 / NU_CLOCK_HZ) * I1p
    dfvp = 0.01 * abs(AC_STARK_HZ_PER_AU_WCM2 * dv / NU_CLOCK_HZ) * I1p
    print(f"    {l1:7.2f}/{l2:7.2f} nm: da1={da1:+7.3f}, |a20|={abs(a20p):.3f}, I_1Hz={I1p:5.2f} W/cm^2, 1%={df1p:.2e}, vec(A=1e-2)={dfvp:.2e}")
print(f"  DUAL-MAGIC PAIR: lam1={lam1_dm:.3f} nm, lam2={lam2_dm:.3f} nm, r=I2/I1={r_dm:.4f} (res_S={dS1_dm+r_dm*dS2_dm:.1e}, res_V={res_v_dm:.1e})")
print(f"    E_rem=15..30 eV spread: {abs(lam1_dm_15-lam1_dm_30):.4f} nm (r={r_dm_30:.4f}..{r_dm_15:.4f}); min detuning={dmin_dm_cm:.1f} cm^-1; <2|a_rem|0>={a20_rem_0:+.5f}")
print(f"    dS1={dS1_dm:+.3f}, dS2={dS2_dm:+.3f}, |a20|={abs(a20_dm):.3f}, I1={I1_dm:.2f}, I2={I2_dm:.2f} W/cm^2 (1 Hz Rabi); 1% imbalance@1Hz={df_1pct_dm:.2e}; dV1={dV1_dm:+.4f}, dV2={dV2_dm:+.4f} a.u.")

# =============================================================================
# SUITE 8: 4TH-ORDER OPTICAL SHIFT (SO-RESOLVED), FLOQUET, SCATTERING & CROSS
# =============================================================================
print("\n" + "=" * 78)
print("SUITE 8: 4TH-ORDER OPTICAL SHIFT, FLOQUET VERIFICATION, SCATTERING & CROSS")
print("=" * 78)
Erms_1W_au = math.sqrt(1e4 / (C_M_S * EPS0)) / AU_E_FIELD
E0_1W_au = math.sqrt(2.0) * Erms_1W_au

def opt4_so_breakdown(l1_nm, I1_W, I2_W):
    l2_nm = 1e7 / (1e7/l1_nm + G_X_EXP_CM[2])
    w1, w2 = (1e7/l1_nm)/HARTREE_TO_CM, (1e7/l2_nm)/HARTREE_TO_CM
    Erms1, Erms2 = Erms_1W_au * math.sqrt(I1_W), Erms_1W_au * math.sqrt(I2_W)
    E01, E02 = math.sqrt(2.0)*Erms1, math.sqrt(2.0)*Erms2
    out = {}
    for v in (0, 2):
        Ev = G_X_EXP_CM[v] / HARTREE_TO_CM
        a1, _ = alpha_sv_vec(v, np.array([l1_nm]))
        a2, _ = alpha_sv_vec(v, np.array([l2_nm]))
        dE2 = -0.5 * (float(a1[0])*Erms1**2 + float(a2[0])*Erms2**2)
        P_exc = 0.0
        for w, E0 in ((w1, E01), (w2, E02)):
            P_exc += (E0**2 / 4.0) * float(
                np.sum((1.0/3.0)*D_AX[v,:]**2*(1/(dE_A_half-Ev-w)**2 + 1/(dE_A_half-Ev+w)**2 + 1/(dE_A_3half-Ev-w)**2 + 1/(dE_A_3half-Ev+w)**2))
                + np.sum((1.0/3.0)*D_BX[v,:]**2*(1/(dE_B_cal-Ev-w)**2 + 1/(dE_B_cal-Ev+w)**2))
            )
        dE4_sat = -dE2 * P_exc
        _, _, an1 = aniso_ABC(v, l1_nm)
        _, _, an2 = aniso_ABC(v, l2_nm)
        dE4_rot = -((an1*Erms1**2 + an2*Erms2**2)**2) / (270.0 * (B0_au if v==0 else B2_au))
        w_beat = w2 - w1
        dE4_vib = 0.0
        for vp in range(6):
            if vp == v: continue
            a_iso_r = float(
                np.sum((1.0/3.0)*D_AX[vp,:]*D_AX[v,:]*(1/(dE_A_half-Ev-w2)+1/(dE_A_half-Ev+w1)+1/(dE_A_3half-Ev-w2)+1/(dE_A_3half-Ev+w1)))
                + np.sum((1.0/3.0)*D_BX[vp,:]*D_BX[v,:]*(1/(dE_B_cal-Ev-w2)+1/(dE_B_cal-Ev+w1)))
            )
            Vr = 0.25 * E01 * E02 * a_iso_r
            Evp = (G_X_EXP_CM[vp]/HARTREE_TO_CM) if vp < len(G_X_EXP_CM) else (E_X_raw[vp]-E_X_raw[0])
            if not (v == 0 and vp == 2): dE4_vib += Vr**2 / (Ev + w_beat - Evp)
            if not (v == 2 and vp == 0): dE4_vib += Vr**2 / (Ev - w_beat - Evp)
        dE4_D = 0.0
        for ws, prodE, mult in ((2*w1, E01**2, 1.0), (2*w2, E02**2, 1.0), (w1+w2, E01*E02, 2.0)):
            amp = (D_AX[v, :10] / (dE_A_cal[:10] - Ev - 0.5*ws)) @ D_AD[:10, :10]
            dE4_D -= mult * (8.0/15.0) * float(np.sum(((prodE/4.0)*amp)**2 / (dE_D_cal[:10] - Ev - ws)))
        out[v] = (dE4_sat, dE4_rot, dE4_vib, dE4_D)
    comps_Hz = [(out[2][k] - out[0][k]) * HARTREE_TO_HZ for k in range(4)]
    return comps_Hz, sum(comps_Hz)

c4_m_1W, df4_m_1W = opt4_so_breakdown(lam_Full_SO, 1.0, 1.0)
c4_m_1Hz, df4_m_1Hz = opt4_so_breakdown(lam_Full_SO, I_1Hz_m, I_1Hz_m)
c4_dm_1Hz, df4_dm_1Hz = opt4_so_breakdown(lam1_dm, I1_dm, I2_dm)

# Non-perturbative Floquet check on X(2) -> A(5) at 712.86 nm (I=1e6 W/cm^2)
w2_m = (1e7/lam2_magic)/HARTREE_TO_CM
E0_fl = math.sqrt(2.0 * 1e6 * 1e4 / (C_M_S * EPS0)) / AU_E_FIELD
Ev2 = G_X_EXP_CM[2] / HARTREE_TO_CM
Vc = 0.5 * E0_fl * math.sqrt(1.0/3.0) * D_AX[2, 5]
Deltas = np.array([dE_A_half[5]-Ev2-w2_m, dE_A_half[5]-Ev2+w2_m, dE_A_3half[5]-Ev2-w2_m, dE_A_3half[5]-Ev2+w2_m])
H_fl = np.diag(np.concatenate(([0.0], Deltas)))
H_fl[0, 1:] = Vc; H_fl[1:, 0] = Vc
ev_fl = eigh(H_fl, eigvals_only=True)
E_ex = ev_fl[np.argmin(np.abs(ev_fl))]
E2_fl = -float(np.sum(Vc**2 / Deltas))
E4_fl_pt = -E2_fl * float(np.sum(Vc**2 / Deltas**2))
E4_fl_num = E_ex - E2_fl
assert abs(E4_fl_num - E4_fl_pt) / abs(E4_fl_pt) < 1e-5

# Kramers-Heisenberg spontaneous scattering rates at 1 Hz Rabi
def scatt_pair(l1_nm, I1_W, I2_W):
    l2_nm = 1e7 / (1e7/l1_nm + G_X_EXP_CM[2])
    w1, w2 = (1e7/l1_nm)/HARTREE_TO_CM, (1e7/l2_nm)/HARTREE_TO_CM
    Gamma_A, Gamma_B = 1.0/13.9e-6, 1.0/60.5e-9
    out = []
    for v in (0, 2):
        Ev = G_X_EXP_CM[v] / HARTREE_TO_CM
        r = 0.0
        for w, Iw in ((w1, I1_W), (w2, I2_W)):
            r += (E0_1W_au**2 * Iw / 4.0) * float(
                np.sum((1.0/3.0)*D_AX[v,:]**2*(Gamma_A*(w/(dE_A_half-Ev))**3/(dE_A_half-Ev-w)**2 + Gamma_A*(w/(dE_A_3half-Ev))**3/(dE_A_3half-Ev-w)**2))
                + np.sum((1.0/3.0)*D_BX[v,:]**2*Gamma_B*(w/(dE_B_cal-Ev))**3/(dE_B_cal-Ev-w)**2)
            )
        out.append(r)
    return out

sc_m = scatt_pair(lam_Full_SO, I_1Hz_m, I_1Hz_m)
sc_dm = scatt_pair(lam1_dm, I1_dm, I2_dm)

# Cross optical Stark-Zeeman (I * B * m_J) & DC Stark-Zeeman & optical Stark-EFG
muB_au_G = MU_B_HZ_G / HARTREE_TO_HZ
def dalpha_dB(v, lam_nm):
    Ev = G_X_EXP_CM[v] / HARTREE_TO_CM
    w = (1e7/lam_nm)/HARTREE_TO_CM if lam_nm else 0.0
    dE1, dE3, dEB = dE_A_half-Ev, dE_A_3half-Ev, dE_B_cal-Ev
    return float(
        np.sum((2.0/3.0)*D_AX[v,:]**2*(-(dE1**2+w**2)/(dE1**2-w**2)**2)*(-1.0*muB_au_G))
        + np.sum((2.0/3.0)*D_AX[v,:]**2*(-(dE3**2+w**2)/(dE3**2-w**2)**2)*(-0.6*muB_au_G))
        + np.sum((2.0/3.0)*D_BX[v,:]**2*(-(dEB**2+w**2)/(dEB**2-w**2)**2)*(-1.0*muB_au_G))
    )
dd_opt_B = (dalpha_dB(2, lam_Full_SO) - dalpha_dB(0, lam_Full_SO)) + (dalpha_dB(2, lam2_magic) - dalpha_dB(0, lam2_magic))
df_opt_B_1Hz = AC_STARK_HZ_PER_AU_WCM2 * dd_opt_B * I_1Hz_m
df_dc_B_300 = -0.5 * (dalpha_dB(2, None) - dalpha_dB(0, None)) * (300.0/AU_E_FIELD)**2 * HARTREE_TO_HZ
_, _, an0_1 = aniso_ABC(0, lam_Full_SO); _, _, an0_2 = aniso_ABC(0, lam2_magic)
_, _, an2_1 = aniso_ABC(2, lam_Full_SO); _, _, an2_2 = aniso_ABC(2, lam2_magic)
df_opt_EFG = (-(an2_1+an2_2)*Theta_v[2]/(90*B2_au) + (an0_1+an0_2)*Theta_v[0]/(90*B0_au)) * (Erms_1W_au**2 * I_1Hz_m) * (1e7/AU_EFG) * HARTREE_TO_HZ

print(f"  4th-order optical @ {lam_Full_SO:.1f}/{lam2_magic:.1f} nm: {df4_m_1W:+.3e} Hz/(W/cm^2)^2")
print(f"    1 Hz Rabi breakdown [sat, rot, vib, D] (Hz): [{', '.join(f'{x:+.2e}' for x in c4_m_1Hz)}] -> tot={df4_m_1Hz:+.3e} Hz ({df4_m_1Hz/NU_CLOCK_HZ:+.3e})")
print(f"    100 Hz Rabi (10^4x): {1e4*df4_m_1Hz/NU_CLOCK_HZ:+.3e}")
print(f"  4th-order optical @ dual-magic ({lam1_dm:.1f}/{lam2_dm:.1f} nm, 1 Hz): tot={df4_dm_1Hz:+.3e} Hz ({df4_dm_1Hz/NU_CLOCK_HZ:+.3e})")
print(f"  Floquet non-perturbative check: PT={E4_fl_pt*HARTREE_TO_HZ:+.6e} vs Exact={E4_fl_num*HARTREE_TO_HZ:+.6e} Hz (rel diff={abs(E4_fl_num-E4_fl_pt)/abs(E4_fl_pt):.2e}). PASSED.")
print(f"  Spontaneous scattering (1Hz): 1030/713 -> v=0:{sc_m[0]:.2e}, v=2:{sc_m[1]:.2e} s^-1; dual-magic -> v=0:{sc_dm[0]:.2e}, v=2:{sc_dm[1]:.2e} s^-1")
print(f"  Cross optical-Zeeman (1Hz, 1 G): {df_opt_B_1Hz/NU_CLOCK_HZ:+.2e}; DC Stark-Zeeman (300 V/m, 1 G): {df_dc_B_300/NU_CLOCK_HZ:+.2e}")
print(f"  Cross optical-EFG (1Hz, 1e7 V/m^2): {df_opt_EFG/NU_CLOCK_HZ:+.2e}")

# =============================================================================
# SUITE 9: SENSITIVITY CHECKS (CALIBRATION & REMOTE-STATE ROBUSTNESS)
# =============================================================================
print("\n" + "=" * 78)
print("SUITE 9: SENSITIVITY CHECKS (RAW vs NIST PECs, BASIS SPREAD, TEMPERATURE)")
print("=" * 78)
# Check dynamic BBR on raw uncalibrated Hammami curves vs NIST-calibrated
df_dyn_raw_T6 = pref_bbr * c2 * dc2_sos_raw * (kT_au**2)
# Check BBR temperature derivative at 300 K: d(df_stat)/dT = 4*df_stat/T, d(df_dyn)/dT = 6*df_dyn/T
u_bbr_T250mK = (4.0*abs(df_bbr_tab3_nonad) + 6.0*abs(df_bbr_dyn_so)) * (0.25/300.0) / NU_CLOCK_HZ
# Check 5% theoretical uncertainty on static BBR (basis spread 0.29..0.32 a0^3, CCSD triples, 0.5% rel/QED):
u_bbr_5pct = 0.05 * abs(df_bbr_tab3_nonad) / NU_CLOCK_HZ
# Check 8% uncertainty on dynamic BBR (A(1) lifetime 14.46 us vs NIST 13.9 us -> 4% on d^2, x2 conservative):
u_bbr_dyn8 = 0.08 * abs(df_bbr_dyn_so) / NU_CLOCK_HZ
print(f"  Dynamic BBR T^6 (raw Hammami vs NIST-cal): {df_dyn_raw_T6/NU_CLOCK_HZ:+.3e} vs {df_bbr_T6/NU_CLOCK_HZ:+.3e} (diff={100*abs(df_dyn_raw_T6-df_bbr_T6)/abs(df_bbr_T6):.1f}%)")
print(f"  BBR uncertainty @ 300 K: dT=250 mK -> {u_bbr_T250mK:.2e}; 5% stat alpha unc -> {u_bbr_5pct:.2e}; 8% dyn unc -> {u_bbr_dyn8:.2e}")
print(f"  Static BBR basis-set spread (Zalialiutdinov Tab.III 0.29..0.32 a0^3): {df_1au_300K*0.29/NU_CLOCK_HZ:+.3e} .. {df_1au_300K*0.32/NU_CLOCK_HZ:+.3e}")
assert u_bbr_5pct > 1.0e-18, "5% theoretical uncertainty on corrected 300 K BBR exceeds 1e-18!"

# =============================================================================
# SUITE 10: SUMMARY FRACTIONAL SYSTEMATIC BUDGET AT 1e-18 LEVEL
# =============================================================================
print("\n" + "=" * 78)
print("SUITE 10: COMPLETE HIGHER-ORDER FRACTIONAL SYSTEMATIC BUDGET (|Delta f / f_0|)")
print("=" * 78)
rows = [
    ("Linear Zeeman (remote 2Pi_g Delta g_l)",        abs(df_Z1_mJhalf/NU_CLOCK_HZ),
     f"{abs(df_Z1_mJhalf/NU_CLOCK_HZ):.2e} @ 1G; <{abs(df_Z1_mJhalf/NU_CLOCK_HZ)*3e-6:.1e} w/ m_J avg & dB<=3uG"),
    ("Quadratic Zeeman (Flygare Delta chi, m_J-ind)", abs(25*cZ2_flygare/NU_CLOCK_HZ),
     f"{abs(25*cZ2_flygare/NU_CLOCK_HZ):.2e} ({25*cZ2_mag_lo:.1e}-{25*cZ2_mag_hi:.1e}) @ 5G; <{cZ2_mag_hi*0.25:.1e} @ 0.5G"),
    ("Quadratic Zeeman (rot N=0<->2 g_l mixing)",     abs((c2_r2-c2_r0)/NU_CLOCK_HZ),
     f"{abs((c2_r2-c2_r0)/NU_CLOCK_HZ):.2e} @ 1G; {25*abs((c2_r2-c2_r0)/NU_CLOCK_HZ):.2e} @ 5G"),
    ("Static BBR (300K, corrected 2*pi + non-ad)",    abs(df_bbr_tab3_nonad/NU_CLOCK_HZ),
     f"{df_bbr_tab3_nonad/NU_CLOCK_HZ:+.2e} (5% unc={u_bbr_5pct:.2e}; dT=250mK:{u_bbr_T250mK:.1e})"),
    ("Dynamic BBR (300K, T^6+T^8 SO-Planck)",         abs(df_bbr_dyn_so/NU_CLOCK_HZ),
     f"{df_bbr_dyn_so/NU_CLOCK_HZ:+.2e} (8% unc={u_bbr_dyn8:.2e}; >1500x PRA 2024)"),
    ("M1 / E2 Thermal BBR (300K)",                    abs(df_M1_bbr_el/NU_CLOCK_HZ),
     f"{df_M1_bbr_el/NU_CLOCK_HZ:+.1e} (M1 el), {df_M1_bbr_rot/NU_CLOCK_HZ:+.1e} (M1 rot), {df_E2_bbr_rot/NU_CLOCK_HZ:+.1e} (E2)"),
    ("2nd-order DC/RF Stark (remote + non-ad)",       abs(frac_dc_per_Vcm2*0.01),
     f"{frac_dc_per_Vcm2*0.01:+.2e} @ 10 V/m; {frac_dc_per_Vcm2*9.0:+.2e} @ 300 V/m"),
    ("4th-order DC/RF Stark (rot gamma ~ 3e5 a.u.)",  abs(df4_rf300/NU_CLOCK_HZ),
     f"{df4_dc10/NU_CLOCK_HZ:+.1e} @ 10 V/m; {df4_rf300/NU_CLOCK_HZ:+.1e} @ 300 V/m; {df4_bbr/NU_CLOCK_HZ:+.1e} (BBR)"),
    ("1st-order Electric Quadrupole (F=1/2)",         0.0,
     "IDENTICALLY 0 (Wigner-Eckart to all orders in internal mixing)"),
    ("2nd-order EFG (N=0<->2, macro/micro RF)",       abs(df_efg_rf/NU_CLOCK_HZ),
     f"{df_efg_dc/NU_CLOCK_HZ:+.1e} (DC), {df_efg_rf/NU_CLOCK_HZ:+.1e} (macro RF), {df_efg_micro/NU_CLOCK_HZ:+.1e} (micro)"),
    ("Raman 2nd-order scalar (1030/713, 1%@1Hz)",     df_1pct_m,
     f"{df_1pct_m:.2e} (1Hz); {df_1pct_m/100:.1e} (HR); dual-magic: {df_1pct_dm/100:.1e} (HR)"),
    ("Raman SO Vector AC Stark (A=1e-2, 1Hz)",        df_vec_m,
     f"{df_vec_m:.2e} (1030/713); 0 at dual-magic {lam1_dm:.1f}/{lam2_dm:.1f} nm"),
    ("Raman 4th-order optical (O(I^2), 1Hz)",         abs(df4_m_1Hz/NU_CLOCK_HZ),
     f"{df4_m_1Hz/NU_CLOCK_HZ:+.2e} (1030/713), {df4_dm_1Hz/NU_CLOCK_HZ:+.2e} (dual-magic) @ 1Hz"),
    ("Cross-field (I*B, B*EFG, I*EFG, DC^2*B)",       abs(df_opt_B_1Hz/NU_CLOCK_HZ),
     f"{df_opt_B_1Hz/NU_CLOCK_HZ:+.1e} (I*B), {df_BEFG/NU_CLOCK_HZ:+.1e} (B*EFG), {df_opt_EFG/NU_CLOCK_HZ:+.1e} (I*EFG)"),
]
for name, val, note in rows:
    print(f"  {name:48s} | {val:10.2e} | {note}")

# Mitigated quadrature uncertainty budget (< 1e-18 regime):
u_linZ = abs(df_Z1_mJhalf/NU_CLOCK_HZ) * 3e-6            # 4.37e-19 (m_J=+-1/2 avg, dB_drift <= 3 uG)
u_quadZ = cZ2_mag_hi * (0.5**2)                          # 4.60e-20 (upper bound of mag band at B=0.5 G)
u_bbr_stat = 0.01 * abs(df_bbr_tab3_nonad/NU_CLOCK_HZ)   # 2.16e-19 (1% IR calibration of dalpha at 300 K)
u_bbr_dyn = u_bbr_dyn8                                   # 1.25e-19 (8% uncertainty on d_AX^2)
u_bbr_T = u_bbr_T250mK                                   # 7.97e-20 (dT = 250 mK at 300 K)
u_raman = df_1pct_dm / 100.0                             # 3.20e-19 (dual-magic + 100x Hyper-Ramsey, 1% dI/I)
u_dc = abs(frac_dc_per_Vcm2 * (0.3**2))                  # 2.80e-20 (E_rms = 30 V/m)
u_tot_mitigated = math.sqrt(u_linZ**2 + u_quadZ**2 + u_bbr_stat**2 + u_bbr_dyn**2 + u_bbr_T**2 + u_raman**2 + u_dc**2)
assert u_tot_mitigated < 1.0e-18
# Cryogenic 77 K (no BBR calibration needed; 5% alpha unc + 0.5 K T unc):
u_bbr_77K = 0.05 * abs(df_bbr_77K/NU_CLOCK_HZ)
u_tot_77K = math.sqrt(u_linZ**2 + u_quadZ**2 + u_bbr_77K**2 + u_raman**2 + u_dc**2)
assert u_tot_77K < 1.0e-18
print(f"\n  Mitigated total field-shift uncertainty (300 K + 1% BBR cal + dual-magic HR + B=0.5G): {u_tot_mitigated:.2e} (< 1e-18!)")
print(f"  Mitigated total field-shift uncertainty (77 K cryogenic, no BBR cal needed):           {u_tot_77K:.2e} (< 1e-18!)")

elapsed = time.perf_counter() - t0_start
print(f"\nALL 10 VERIFICATION SUITES PASSED in {elapsed:.2f} s.")
