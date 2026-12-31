#!/usr/bin/env python3
"""Self-contained verification script for Physics Commons PC-005197 (PC-5197):
Cold-to-warm thresholds and reversibility in Weddell (Filchner-Ronne) and Ross ice-shelf cavities.

Dependencies: Python 3 standard library, numpy, scipy ONLY. No network access. No external files.
Reproduces every analytical identity, Saddier et al. (2026a) Zenodo 10.5281/zenodo.17780090 code
audit and 100-point log-grid discretization check, exact Theorem 3 buoyancy-decomposition identity,
UNESCO-80 shelf-break bound, UKESM1.2 offshore CDW-core comparison and parametric recovery
illustration, conditional reversibility phase diagram (fold/cusp curves and critical meltwater
retention boundary eps_ret,crit), one-at-a-time parameter sensitivity sweep, Two-Gate sensitivity
bounds, East-West Ross sector bound, and transient ODE trajectory reported in SOLUTION.md and
CHANGES.md.
"""
import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")

import time
import numpy as np
from scipy.optimize import brentq, root
from scipy.linalg import null_space
from scipy.integrate import solve_ivp

T_WALL_START = time.time()

# ==============================================================================
# 0. PUBLISHED CONSTANTS, OBSERVED PROFILES, & REDUCED-MODEL BASELINE PARAMETERS
# Published physical/observational inputs:
#   - Reese et al. (2018) TC Table 1-2 (PICO constants, C, gamma_T*)
#   - Burgard et al. (2022) TC (1980-2018 mean offshore & 100 km on-shelf profiles
#     extracted from Zenodo 10.5281/zenodo.17780090 SI/Figures; BedMachine Ac, Vc)
#   - Saddier et al. (2026a) GRL Table 1 (fixed PICO/polynya constants: kappa_diff,
#     kappa_conv, gamma_p), Supporting Information Table S1 (per-cavity forcing
#     inputs Ap_ann, xi, T_CDW, S_CDW, T_surf, S_surf from Nakata et al. 2021 &
#     Burgard et al. 2022), and SI Fig. S6 (C_DSW_ref = 4e6 m^6/s/kg).
# Calendar convention note:
#   - Nakata et al. (2021) / mk_input_dataset.ipynb store monthly freezing rates
#     in m/30d (SEC_30D = 30 d). Supporting Information Table S1 prints 360-day
#     annual sums (12 * 30 d = SEC_360D). Saddier Figure3.ipynb converts xi to m/s
#     via SEC_30D and integrates annual Sigma [Gt/yr] over a Julian year
#     (SEC_YR = 365.25 d; ratio SEC_YR / SEC_360D = 1.014583, +1.46%), while
#     computing basal melt M on a 360-day year. Here we apply SEC_YR = 365.25 d
#     consistently to ALL annual fluxes (Sigma, M, F_up) and report both calendars
#     in Module 1.
# Shelf-break (T_sb, S_sb) convention:
#   - Part A (Module 1, Saddier 2026a audit) uses Saddier SI Table S1 2003-2010
#     (T_CDW, S_CDW) = (0.02 C, 34.55 g/kg) FRIS and (1.78 C, 34.69 g/kg) Ross.
#   - Part B (Modules 4-6, Two-Gate model) uniformly uses the observed 1980-2018
#     Burgard et al. (2022) offshore sill-depth state off_TS(name, z_sill):
#     FRIS (z_sill=600.0 m): (+0.032 C, 34.566 g/kg);
#     Ross (z_sill=588.2 m): (+1.732 C, 34.696 g/kg).
# Chosen reduced-model structural parameters (varied systematically in Modules 4-5):
#   - Smooth mixing transition width Lambda [kg/m^3], meltwater retention eps_ret,
#     coupled ice-thinning melt scale phi_m, shelf-break coefficients C_DSW, C_in,
#     gamma_sb=0 (DSW replaced from polynya as in SI/fct_BoxModel.py L108-109),
#     and cross-slope eddy exchange q_eddy [m^3/s].
# ==============================================================================
SEC_30D = 30.0 * 24.0 * 3600.0
SEC_360D = 12.0 * SEC_30D
SEC_YR = 365.25 * 24.0 * 3600.0

LA = -0.0572            # degC / (g/kg), liquidus salinity slope
LB = 0.0788             # degC, liquidus intercept
LC = 7.59e-4            # degC / m, liquidus pressure coefficient
ALPHA = 7.5e-5          # 1 / degC, PICO linear thermal expansion
BETA = 7.7e-4           # 1 / (g/kg), PICO linear haline contraction
L_FUS = 3.34e5          # J / kg, latent heat of fusion
C_STAR = 3974.0         # J / (kg degC), seawater specific heat
LAMBD = L_FUS / C_STAR  # 84.046300956 degC
RHO_ICE = 910.0         # kg / m^3, ice density
RHO_STAR = 1033.0       # kg / m^3, reference seawater density
NU = RHO_ICE / RHO_STAR # 0.880929332...

C_PICO_DEF = 1.0e6      # m^6 / (s kg), Reese (2018) overturning parameter
GAMMA_T_DEF = 2.0e-5    # m / s, Reese (2018) turbulent heat exchange
GAMMA_P_DEF = 4.0e-4    # m / s, Saddier (2026a) polynya heat exchange (g=20)
KAPPA_DIFF = 1.0e-7     # m / s, Saddier (2026a) diffusive vertical exchange
KAPPA_CONV = 1.0e-3     # m / s, Saddier (2026a) convective vertical exchange
C_DSW_REF = 4.0e6       # m^6 / (s kg), Saddier (2026a) SI Fig. S6 DSW export

PROFILES = {
    'Filchner-Ronne': {
        "d_avg": 540.079941, "d_max": 1192.020147,
        'z_off': [0.4920, 1.5260, 2.6380, 3.8400, 5.1510, 6.5890, 8.1780, 9.9430, 11.9130, 14.1230, 16.6090, 19.4130, 22.5800, 26.1570, 30.1940, 34.7410, 39.8470, 45.5580, 51.9150, 58.9510, 66.6920, 75.1510, 84.3290, 94.2170, 104.7960, 116.0340, 127.8930, 140.3280, 153.2910, 166.7340, 180.6050, 194.8550, 209.4400, 224.3200, 239.4520, 254.8010, 270.3400, 286.0420, 301.8760, 317.8250, 333.8730, 350.0100, 366.2190, 382.4930, 398.8240, 415.1980, 431.6150, 448.0740, 464.5660, 481.0920, 497.6490, 514.2380, 530.8600, 547.5170, 564.2090, 580.9410, 597.7170, 614.5420, 631.4180, 648.3570, 665.3660, 682.4590, 699.6480, 716.9470, 734.3760, 751.9540, 769.7040, 787.6540, 805.8380, 824.2940, 843.0650, 862.2040, 881.7670, 901.8240, 922.4540, 943.7490, 965.8120, 988.7610, 1012.7369, 1037.8969, 1064.4169, 1092.5009, 1122.3699, 1154.2829, 1188.5209],
        'T_off': [-1.6321, -1.6319, -1.6327, -1.6340, -1.6360, -1.6390, -1.6429, -1.6477, -1.6534, -1.6602, -1.6686, -1.6784, -1.6893, -1.7009, -1.7130, -1.7251, -1.7370, -1.7479, -1.7579, -1.7669, -1.7741, -1.7788, -1.7803, -1.7772, -1.7682, -1.7497, -1.7194, -1.6782, -1.6291, -1.5717, -1.5076, -1.4378, -1.3623, -1.2812, -1.1960, -1.1081, -1.0186, -0.9292, -0.8412, -0.7561, -0.6746, -0.5975, -0.5256, -0.4588, -0.3971, -0.3403, -0.2883, -0.2408, -0.1976, -0.1586, -0.1234, -0.0915, -0.0624, -0.0361, -0.0122, 0.0095, 0.0292, 0.0471, 0.0635, 0.0784, 0.0919, 0.1044, 0.1158, 0.1263, 0.1361, 0.1452, 0.1537, 0.1619, 0.1698, 0.1774, 0.1849, 0.1923, 0.1997, 0.2070, 0.2145, 0.2219, 0.2296, 0.2372, 0.2450, 0.2526, 0.2600, 0.2672, 0.2740, 0.2799, 0.2847],
        'S_off': [33.8850, 33.8964, 33.9122, 33.9290, 33.9487, 33.9718, 33.9977, 34.0254, 34.0560, 34.0866, 34.1128, 34.1350, 34.1544, 34.1722, 34.1893, 34.2052, 34.2204, 34.2352, 34.2493, 34.2625, 34.2746, 34.2855, 34.2952, 34.3040, 34.3123, 34.3206, 34.3293, 34.3383, 34.3475, 34.3569, 34.3665, 34.3762, 34.3860, 34.3961, 34.4064, 34.4167, 34.4270, 34.4373, 34.4474, 34.4572, 34.4667, 34.4758, 34.4846, 34.4929, 34.5007, 34.5082, 34.5151, 34.5217, 34.5279, 34.5336, 34.5390, 34.5440, 34.5488, 34.5533, 34.5575, 34.5615, 34.5652, 34.5688, 34.5721, 34.5752, 34.5781, 34.5809, 34.5835, 34.5860, 34.5884, 34.5907, 34.5929, 34.5951, 34.5972, 34.5993, 34.6013, 34.6034, 34.6054, 34.6075, 34.6096, 34.6116, 34.6138, 34.6160, 34.6182, 34.6206, 34.6230, 34.6254, 34.6279, 34.6303, 34.6327],
        'z_100': [0.4920, 1.5260, 2.6380, 3.8400, 5.1510, 6.5890, 8.1780, 9.9430, 11.9130, 14.1230, 16.6090, 19.4130, 22.5800, 26.1570, 30.1940, 34.7410, 39.8470, 45.5580, 51.9150, 58.9510, 66.6920, 75.1510, 84.3290, 94.2170, 104.7960, 116.0340, 127.8930, 140.3280, 153.2910, 166.7340, 180.6050, 194.8550, 209.4400, 224.3200, 239.4520, 254.8010, 270.3400, 286.0420, 301.8760, 317.8250, 333.8730, 350.0100, 366.2190, 382.4930, 398.8240, 415.1980, 431.6150, 448.0740, 464.5660, 481.0920, 497.6490, 514.2380, 530.8600, 547.5170, 564.2090, 580.9410, 597.7170, 614.5420, 631.4180, 648.3570, 665.3660, 682.4590, 699.6480, 716.9470, 734.3760, 751.9540, 769.7040, 787.6540, 805.8380, 824.2940, 843.0650, 862.2040, 881.7670, 901.8240, 922.4540, 943.7490, 965.8120, 988.7610, 1012.7369, 1037.8969, 1064.4169, 1092.5009, 1122.3699, 1154.2829],
        'T_100': [-1.7016, -1.6992, -1.6960, -1.6933, -1.6920, -1.6923, -1.6940, -1.6969, -1.7011, -1.7060, -1.7130, -1.7220, -1.7328, -1.7449, -1.7581, -1.7715, -1.7847, -1.7975, -1.8098, -1.8213, -1.8319, -1.8416, -1.8502, -1.8577, -1.8640, -1.8692, -1.8735, -1.8769, -1.8797, -1.8822, -1.8843, -1.8859, -1.8875, -1.8883, -1.8886, -1.8868, -1.8839, -1.8824, -1.8835, -1.8882, -1.8941, -1.8998, -1.9066, -1.9128, -1.9204, -1.9277, -1.9340, -1.9399, -1.9463, -1.9559, -1.9685, -1.9758, -1.9809, -1.9874, -1.9955, -2.0098, -2.0256, -2.0424, -2.0605, -2.0715, -2.0769, -2.0800, -2.0826, -2.0847, -2.0864, -2.0876, -2.0886, -2.0893, -2.0898, -2.0903, -2.0908, -2.0913, -2.0918, -2.0923, -2.0930, -2.0937, -2.0944, -2.0952, -2.0961, -2.0968, -2.0973, -2.0977, -2.0979, -2.0983],
        'S_100': [33.9756, 33.9866, 34.0156, 34.0510, 34.0870, 34.1215, 34.1565, 34.1917, 34.2275, 34.2613, 34.2922, 34.3197, 34.3437, 34.3646, 34.3825, 34.3979, 34.4113, 34.4230, 34.4332, 34.4422, 34.4500, 34.4570, 34.4632, 34.4687, 34.4735, 34.4779, 34.4820, 34.4858, 34.4895, 34.4934, 34.4971, 34.5009, 34.5049, 34.5089, 34.5130, 34.5151, 34.5157, 34.5184, 34.5207, 34.5241, 34.5286, 34.5332, 34.5380, 34.5433, 34.5476, 34.5516, 34.5558, 34.5604, 34.5648, 34.5672, 34.5673, 34.5697, 34.5731, 34.5747, 34.5748, 34.5700, 34.5642, 34.5585, 34.5525, 34.5515, 34.5534, 34.5562, 34.5586, 34.5608, 34.5626, 34.5644, 34.5660, 34.5676, 34.5690, 34.5704, 34.5718, 34.5731, 34.5744, 34.5756, 34.5770, 34.5785, 34.5801, 34.5817, 34.5832, 34.5841, 34.5850, 34.5861, 34.5873, 34.5883],
    },
    'Ross': {
        "d_avg": 588.185823, "d_max": 868.274069,
        'z_off': [0.4920, 1.5260, 2.6380, 3.8400, 5.1510, 6.5890, 8.1780, 9.9430, 11.9130, 14.1230, 16.6090, 19.4130, 22.5800, 26.1570, 30.1940, 34.7410, 39.8470, 45.5580, 51.9150, 58.9510, 66.6920, 75.1510, 84.3290, 94.2170, 104.7960, 116.0340, 127.8930, 140.3280, 153.2910, 166.7340, 180.6049, 194.8550, 209.4399, 224.3199, 239.4519, 254.8010, 270.3399, 286.0419, 301.8759, 317.8249, 333.8729, 350.0099, 366.2189, 382.4929, 398.8239, 415.1979, 431.6149, 448.0739, 464.5659, 481.0919, 497.6489, 514.2379, 530.8599, 547.5169, 564.2089, 580.9409, 597.7169, 614.5419, 631.4179, 648.3569, 665.3659, 682.4589, 699.6479, 716.9469, 734.3759, 751.9539, 769.7039, 787.6539, 805.8379, 824.2939, 843.0649, 862.2039],
        'T_off': [-1.6747, -1.6744, -1.6749, -1.6759, -1.6778, -1.6808, -1.6849, -1.6899, -1.6956, -1.7024, -1.7099, -1.7178, -1.7256, -1.7324, -1.7373, -1.7390, -1.7355, -1.7225, -1.6938, -1.6457, -1.5635, -1.4359, -1.2670, -1.0693, -0.8568, -0.6408, -0.4243, -0.2131, -0.0058, 0.2021, 0.4063, 0.5949, 0.7686, 0.9269, 1.0723, 1.2018, 1.3155, 1.4122, 1.4965, 1.5634, 1.6138, 1.6545, 1.6863, 1.7129, 1.7379, 1.7593, 1.7702, 1.7742, 1.7746, 1.7731, 1.7691, 1.7644, 1.7591, 1.7530, 1.7452, 1.7359, 1.7262, 1.7163, 1.7062, 1.6957, 1.6847, 1.6735, 1.6619, 1.6504, 1.6393, 1.6276, 1.6160, 1.6043, 1.5923, 1.5802, 1.5687, 1.5560],
        'S_off': [33.7864, 33.7933, 33.8031, 33.8149, 33.8286, 33.8436, 33.8597, 33.8770, 33.8983, 33.9229, 33.9482, 33.9724, 33.9939, 34.0123, 34.0292, 34.0450, 34.0606, 34.0762, 34.0928, 34.1101, 34.1294, 34.1514, 34.1752, 34.1998, 34.2251, 34.2508, 34.2767, 34.3024, 34.3284, 34.3553, 34.3828, 34.4093, 34.4350, 34.4597, 34.4837, 34.5063, 34.5273, 34.5464, 34.5641, 34.5798, 34.5933, 34.6055, 34.6165, 34.6268, 34.6369, 34.6465, 34.6543, 34.6609, 34.6668, 34.6721, 34.6768, 34.6811, 34.6851, 34.6888, 34.6920, 34.6947, 34.6973, 34.6997, 34.7019, 34.7040, 34.7059, 34.7077, 34.7093, 34.7108, 34.7123, 34.7136, 34.7149, 34.7160, 34.7171, 34.7182, 34.7193, 34.7202],
        'z_100': [0.4920, 1.5260, 2.6380, 3.8400, 5.1510, 6.5890, 8.1780, 9.9430, 11.9130, 14.1230, 16.6090, 19.4130, 22.5800, 26.1570, 30.1940, 34.7410, 39.8470, 45.5580, 51.9150, 58.9510, 66.6920, 75.1510, 84.3290, 94.2170, 104.7960, 116.0340, 127.8930, 140.3280, 153.2910, 166.7340, 180.6049, 194.8550, 209.4399, 224.3199, 239.4519, 254.8010, 270.3399, 286.0419, 301.8759, 317.8249, 333.8729, 350.0099, 366.2189, 382.4929, 398.8239, 415.1979, 431.6149, 448.0739, 464.5659, 481.0919, 497.6489, 514.2379, 530.8599, 547.5169, 564.2089, 580.9409, 597.7169, 614.5419, 631.4179, 648.3569, 665.3659, 682.4589, 699.6479, 716.9469, 734.3759, 751.9539, 769.7039, 787.6539, 805.8379, 824.2939, 843.0649, 862.2039],
        'T_100': [-1.4968, -1.4960, -1.4970, -1.4994, -1.5034, -1.5090, -1.5162, -1.5248, -1.5347, -1.5458, -1.5579, -1.5709, -1.5847, -1.5993, -1.6144, -1.6302, -1.6467, -1.6635, -1.6808, -1.6982, -1.7150, -1.7307, -1.7447, -1.7566, -1.7662, -1.7732, -1.7779, -1.7804, -1.7807, -1.7784, -1.7734, -1.7651, -1.7534, -1.7367, -1.7145, -1.6873, -1.6529, -1.6132, -1.5636, -1.5048, -1.4363, -1.3600, -1.2764, -1.1910, -1.1115, -1.0550, -1.0516, -1.1035, -1.2201, -1.3363, -1.4364, -1.5119, -1.5890, -1.6611, -1.7080, -1.7383, -1.7723, -1.7921, -1.8113, -1.8201, -1.8274, -1.8336, -1.8403, -1.8457, -1.8509, -1.8554, -1.8578, -1.8594, -1.8607, -1.8615, -1.8623, -1.8635],
        'S_100': [33.8994, 33.9035, 33.9097, 33.9164, 33.9234, 33.9306, 33.9381, 33.9460, 33.9546, 33.9628, 33.9717, 33.9809, 33.9901, 33.9997, 34.0095, 34.0200, 34.0306, 34.0414, 34.0523, 34.0631, 34.0733, 34.0836, 34.0934, 34.1031, 34.1120, 34.1205, 34.1283, 34.1360, 34.1435, 34.1505, 34.1576, 34.1644, 34.1717, 34.1792, 34.1875, 34.1975, 34.2085, 34.2219, 34.2360, 34.2517, 34.2692, 34.2899, 34.3120, 34.3364, 34.3631, 34.3898, 34.4133, 34.4320, 34.4462, 34.4593, 34.4718, 34.4848, 34.4967, 34.5066, 34.5129, 34.5186, 34.5254, 34.5315, 34.5353, 34.5380, 34.5415, 34.5461, 34.5524, 34.5583, 34.5646, 34.5704, 34.5743, 34.5777, 34.5807, 34.5831, 34.5858, 34.5898],
    },
}

CAVITIES = {
    "Filchner-Ronne": dict(
        profile_name="Filchner-Ronne", nbox=5,
        Ac=416.61e9, Vc=134.8e12, Vd_ref=2.0e14,
        frac=np.array([0.28, 0.17, 0.16, 0.17, 0.22]),
        depth=np.array([870.0, 732.0, 564.0, 460.0, 352.0]),
        # Saddier et al. (2026a) SI Table S1 (2003-2010 mean at d_avg=540 m; Part A audit only):
        T_CDW=0.02, S_CDW=34.55,
        T_surf_off=-1.66, S_surf_off=33.85,
        T_surf_100=-1.834, S_surf_100=34.450,
        # Nakata et al. (2021) values from Saddier mk_input_dataset.ipynb Cell 15 (SI Table S1):
        # Ap_ann = Ap_win*(2/3) = 5.52e9 m^2, xi_ann_360 = xi_win_30d*12*(2/3) = 8.90 m/yr
        Ap_win=5.52e9 * 1.5,
        Ap_ann=5.52e9,
        xi_ann_ms=(8.90 / 12.0) / SEC_30D,
        xi_win_ms=(8.90 * 1.5 / 12.0) / SEC_30D,
        z_sill=600.0, z_sill_hi=640.0, d_avg=540.08,
    ),
    "Ross": dict(
        profile_name="Ross", nbox=5,
        Ac=469.28e9, Vc=127.8e12, Vd_ref=2.5e14,
        frac=np.array([0.21, 0.17, 0.19, 0.19, 0.24]),
        depth=np.array([474.0, 400.0, 360.0, 334.0, 293.0]),
        # Saddier et al. (2026a) SI Table S1 (2003-2010 mean at d_avg=588 m; Part A audit only):
        T_CDW=1.78, S_CDW=34.69,
        T_surf_off=-1.71, S_surf_off=33.75,
        T_surf_100=-1.719, S_surf_100=34.079,
        Ap_win=23.85e9 * 1.5,
        Ap_ann=23.85e9,
        xi_ann_ms=(10.94 / 12.0) / SEC_30D,
        xi_win_ms=(10.94 * 1.5 / 12.0) / SEC_30D,
        z_sill=588.19, z_sill_hi=600.0, d_avg=588.19,
    ),
}

# ==============================================================================
# CORE EQUATIONS OF STATE, PICO CAVITY SOLVER, & PSEUDO-ARCLENGTH CONTINUATION
# ==============================================================================
def eos_lin(T, S):
    return RHO_STAR * (1.0 - ALPHA * T + BETA * (S - 34.0))

def eos_unesco80(T, S, p_dbar=0.0):
    """Exact UNESCO-80 (Millero & Poisson 1981 / Fofonoff & Millard 1983) seawater density [kg/m^3]."""
    rw = (999.842594 + 6.793952e-2*T - 9.095290e-3*T**2
          + 1.001685e-4*T**3 - 1.120083e-6*T**4 + 6.536332e-9*T**5)
    A = 8.24493e-1 - 4.0899e-3*T + 7.6438e-5*T**2 - 8.2467e-7*T**3 + 5.3875e-9*T**4
    B = -5.72466e-3 + 1.0227e-4*T - 1.6546e-6*T**2
    C = 4.8314e-4
    r0 = rw + A*S + B*(S**1.5) + C*(S**2)
    if p_dbar == 0.0:
        return r0
    p = p_dbar / 10.0  # bars
    Kw = 19652.21 + 148.4206*T - 2.327105*T**2 + 1.360477e-2*T**3 - 5.155288e-5*T**4
    Aw = 3.239908 + 1.43713e-3*T + 1.16092e-4*T**2 - 5.77905e-7*T**3
    Bw = 8.50935e-5 - 6.12293e-6*T + 5.2787e-8*T**2
    K0 = (Kw + (54.6746 - 0.603459*T + 1.09987e-2*T**2 - 6.1670e-5*T**3)*S
          + (7.944e-2 + 1.6483e-2*T - 5.3009e-4*T**2)*(S**1.5))
    A_p = Aw + (2.2838e-3 - 1.0981e-5*T - 1.6078e-6*T**2)*S + 1.91075e-4*(S**1.5)
    B_p = Bw + (-9.9348e-7 + 2.0816e-8*T + 9.1697e-10*T**2)*S
    K = K0 + A_p*p + B_p*(p**2)
    return r0 / (1.0 - p / K)

def liquidus(S, h=0.0):
    return LA * S + LB - LC * h

def off_TS(name, z):
    p = PROFILES[name]
    return float(np.interp(z, p["z_off"], p["T_off"])), float(np.interp(z, p["z_off"], p["S_off"]))

def shelf100_TS(name, z):
    p = PROFILES[name]
    return float(np.interp(z, p["z_100"], p["T_100"])), float(np.interp(z, p["z_100"], p["S_100"]))

def pico_solve(Td, Sd, cav, C=C_PICO_DEF, gamma_T=GAMMA_T_DEF, buggy_nu=False):
    """N-box PICO steady-state cavity solver.
    buggy_nu=False: exact Paper Eqs. (6e-h) with exact salt conservation S_j = S_{j-1}/(1 + x_j/lambda).
    buggy_nu=True:  exact reproduction of Saddier fct_BoxModel.py L38-65 (Reese y_k = S_{k-1}*x_k/(nu*lambda)).
    """
    A = cav["Ac"] * cav["frac"]
    h = cav["depth"]
    n = cav["nbox"]
    T = np.zeros(n); S = np.zeros(n); m = np.zeros(n)
    dT0 = Td - liquidus(Sd, h[0])
    if dT0 <= 1e-11:
        return np.full(n, Td), np.full(n, Sd), np.zeros(n), 1e-6, 0.0
    if buggy_nu:
        g1 = A * gamma_T
        g2 = g1 / (NU * LAMBD)
        s = Sd / (NU * LAMBD)
        Tstar = LA * Sd + LB - LC * h[0] - Td
        denom0 = C * RHO_STAR * (BETA * s - ALPHA)
        coef0 = g1[0] / denom0
        disc = 0.25 * coef0**2 - coef0 * Tstar
        if disc < 0 or Tstar >= 0:
            return np.full(n, Td), np.full(n, Sd), np.zeros(n), 1e-6, 0.0
        x0 = -0.5 * coef0 + np.sqrt(disc)
        y0 = Sd * x0 / (NU * LAMBD)
        T[0] = Td - x0; S[0] = Sd - y0
        q = C * RHO_STAR * (BETA * s - ALPHA) * x0
        m[0] = -gamma_T / (NU * LAMBD) * (LA * S[0] + LB - LC * h[0] - T[0])
        for k in range(1, n):
            Tstar = LA * S[k-1] + LB - LC * h[k] - T[k-1]
            xk = -g1[k] * Tstar / (q + g1[k] - g2[k] * LA * S[k-1])
            yk = S[k-1] * xk / (NU * LAMBD)
            T[k] = T[k-1] - xk; S[k] = S[k-1] - yk
            m[k] = -gamma_T / (NU * LAMBD) * (LA * S[k] + LB - LC * h[k] - T[k])
        return T, S, m, q, RHO_ICE * np.sum(A * m)
    else:
        g0 = A[0] * gamma_T
        K = C * RHO_STAR
        s0 = Sd / LAMBD
        dt_lin0 = Td - (LB - LC * h[0])
        c3 = -K * ALPHA / LAMBD
        c2 = K * (BETA * s0 - ALPHA) + g0 / LAMBD
        c1 = g0 * (1.0 - dt_lin0 / LAMBD)
        c0 = -g0 * dT0
        disc0 = max(0.0, c1 * c1 - 4.0 * c2 * c0)
        x0 = (-2.0 * c0 / (c1 + np.sqrt(disc0))) if c1 > 0.0 else ((-c1 + np.sqrt(disc0)) / (2.0 * c2))
        for _ in range(10):
            fx = ((c3 * x0 + c2) * x0 + c1) * x0 + c0
            dfx = (3.0 * c3 * x0 + 2.0 * c2) * x0 + c1
            dx = fx / dfx
            x0 -= dx
            if abs(dx) < 1e-15 * max(1.0, abs(x0)):
                break
        if (x0 < 0.0) or (abs(((c3 * x0 + c2) * x0 + c1) * x0 + c0) > 1e-9 * max(1.0, abs(c0))):
            def f0(xv):
                T1 = Td - xv; S1 = Sd / (1.0 + xv / LAMBD)
                qv = K * (BETA * (Sd - S1) - ALPHA * xv)
                return qv * xv - g0 * (T1 - liquidus(S1, h[0]))
            hi = max(dT0 * 1.5, 0.5)
            while f0(hi) <= 0: hi *= 2.0
            x0 = brentq(f0, 0.0, hi, xtol=1e-14, rtol=1e-14)
        T[0] = Td - x0; S[0] = Sd / (1.0 + x0 / LAMBD)
        q = K * (BETA * (Sd - S[0]) - ALPHA * x0)
        m[0] = (RHO_STAR / RHO_ICE) * (gamma_T / LAMBD) * (T[0] - liquidus(S[0], h[0]))
        for k in range(1, n):
            gk = A[k] * gamma_T
            Tp_k, Sp_k = T[k-1], S[k-1]
            dt_lin = Tp_k - (LB - LC * h[k])
            Aq = (q + gk) / LAMBD
            Bq = q + gk - gk * dt_lin / LAMBD
            Cq = -gk * (Tp_k - liquidus(Sp_k, h[k]))
            disc = np.sqrt(Bq * Bq - 4.0 * Aq * Cq)
            xk = (-2.0 * Cq / (Bq + disc)) if Bq > 0.0 else ((-Bq + disc) / (2.0 * Aq))
            T[k] = Tp_k - xk; S[k] = Sp_k / (1.0 + xk / LAMBD)
            m[k] = (RHO_STAR / RHO_ICE) * (gamma_T / LAMBD) * (T[k] - liquidus(S[k], h[k]))
        return T, S, m, q, RHO_ICE * np.sum(A * m)

def kappa_smooth(drho, Lamb):
    z = np.clip(drho / Lamb, -35.0, 35.0)
    return 0.5 * (KAPPA_CONV - KAPPA_DIFF) * np.tanh(z) + 0.5 * (KAPPA_CONV + KAPPA_DIFF)

def exact_thm3_decomposition(Tp, Td, Sp, Sd, Sig_Gtyr, cav, kap,
                             eps_ret=1.0, melt_scale=1.0, T_sb=None, S_sb=None,
                             use_100km_amb=True, C_DSW=0.0, gamma_sb=0.0, C_in=0.0,
                             q_eddy=0.0, q_eddy_slope=0.0, F_up_Gtyr=0.0,
                             use_xi_win=True, C=C_PICO_DEF, gamma_T=GAMMA_T_DEF):
    """Verify exact Theorem 3 buoyancy-decomposition identity on any solved steady state."""
    if T_sb is None or S_sb is None:
        T_sb0, S_sb0 = off_TS(cav["profile_name"], cav["z_sill"])
        if T_sb is None: T_sb = T_sb0
        if S_sb is None: S_sb = S_sb0
    S_amb = cav["S_surf_100"] if use_100km_amb else cav["S_surf_off"]
    xi_s = cav["xi_win_ms"] if use_xi_win else cav["xi_ann_ms"]
    Sig_kgs = Sig_Gtyr * 1e12 / SEC_YR
    F_up_kgs = F_up_Gtyr * 1e12 / SEC_YR
    Ap = Sig_kgs / (RHO_ICE * xi_s)
    Tc, Sc, m, q, M_kgs = pico_solve(Td, Sd, cav, C=C, gamma_T=gamma_T)
    A = cav["Ac"] * cav["frac"]
    S_bar_c = float(np.sum(A * m * Sc) / np.sum(A * m)) if np.sum(A * m) > 0 else Sd
    rho_p = eos_lin(Tp, Sp); rho_d = eos_lin(Td, Sd); rho_sb = eos_lin(T_sb, S_sb)
    drho = rho_p - rho_d
    drho_sb = rho_d - rho_sb
    eps_r = 1e-6 if (C_DSW > 0 or C_in > 0 or q_eddy_slope > 0) else 0.0
    if eps_r > 0:
        q_DSW = C_DSW * 0.5 * (drho_sb + np.sqrt(drho_sb**2 + eps_r**2))
        q_in_extra = C_in * 0.5 * (-drho_sb + np.sqrt(drho_sb**2 + eps_r**2))
        q_ed = q_eddy + q_eddy_slope * np.sqrt(drho_sb**2 + eps_r**2)
    else:
        q_DSW = 0.0; q_in_extra = 0.0; q_ed = q_eddy
    q_off_in = q + q_in_extra + gamma_sb * q_DSW + q_ed
    q_p_down = (1.0 - gamma_sb) * q_DSW
    q_lat = (1.0 - eps_ret) * q + q_p_down
    drho_th = RHO_STAR * ALPHA * (Td - Tp)
    drho_th_3b = RHO_STAR * ALPHA * (q_off_in / (q_off_in + Ap * kap + q_p_down)) * (T_sb - Tp)
    denom = Ap * kap + q + q_p_down
    drho_hal = BETA * ((Sig_kgs - F_up_kgs) * Sp - eps_ret * melt_scale * S_bar_c * M_kgs - RHO_STAR * q_lat * (Sd - S_amb)) / denom
    err_total = abs(drho - (drho_th + drho_hal))
    err_th3b = abs(drho_th - drho_th_3b)
    brine_kconv = RHO_ICE * xi_s * BETA * Sp / KAPPA_CONV
    brine_kap = RHO_ICE * xi_s * BETA * Sp / kap
    return dict(drho=drho, drho_th=drho_th, drho_hal=drho_hal, err_total=err_total,
                err_th3b=err_th3b, brine_kconv=brine_kconv, brine_kap=brine_kap,
                kap_ratio=kap / KAPPA_CONV, Sp=Sp, Td_minus_Tp=Td - Tp)

def exact_step_threshold(cav, branch, C=C_PICO_DEF, gamma_T=GAMMA_T_DEF,
                         buggy_nu=False, use_xi_win=False,
                         eps_ret=1.0, use_100km_amb=False, T_sb=None, S_sb=None,
                         melt_scale=1.0, q_eddy=0.0, F_up_Gtyr=0.0):
    """Exact threshold at sigma = 0 for step-function vertical mixing (Lambda -> 0)."""
    kap = KAPPA_DIFF if branch == "warm" else KAPPA_CONV
    xi_s = cav["xi_win_ms"] if use_xi_win else cav["xi_ann_ms"]
    if T_sb is None: T_sb = cav["T_CDW"]
    if S_sb is None: S_sb = cav["S_CDW"]
    T_amb = cav["T_surf_100"] if use_100km_amb else cav["T_surf_off"]
    S_amb = cav["S_surf_100"] if use_100km_amb else cav["S_surf_off"]
    F_up_kgs = F_up_Gtyr * 1e12 / SEC_YR

    def res(Y):
        Tp, Td, Sp, Sd, Ap_e9 = Y
        Ap = Ap_e9 * 1e9
        Tc, Sc, m, q, M_kgs = pico_solve(Td, Sd, cav, C=C, gamma_T=gamma_T, buggy_nu=buggy_nu)
        Tc_out = Td - melt_scale * (Td - Tc[-1])
        Sc_out = Sd - melt_scale * (Sd - Sc[-1])
        q_off = q + q_eddy
        q_lat = (1.0 - eps_ret) * q
        Sigma_kgs = RHO_ICE * Ap * xi_s
        r0 = (eps_ret*q*(Tc_out - Tp) + q_lat*(T_amb - Tp) + Ap*kap*(Td - Tp)
              + Ap*GAMMA_P_DEF*(liquidus(Sp, 0.0) - Tp)) / 1e5
        r1 = (q_off*(T_sb - Td) + Ap*kap*(Tp - Td)) / 1e5
        r2 = (eps_ret*q*(Sc_out - Sp) + q_lat*(S_amb - Sp) + Ap*kap*(Sd - Sp)
              + ((Sigma_kgs - F_up_kgs) / RHO_STAR) * Sp) / 1e5
        r3 = (q_off*(S_sb - Sd) + Ap*kap*(Sp - Sd)) / 1e5
        r4 = 1e3 * (BETA*(Sp - Sd) - ALPHA*(Tp - Td))
        return [r0, r1, r2, r3, r4]

    guess = np.array([-1.88, T_sb, S_sb - 0.15, S_sb, 20.0]) if branch == "warm" else np.array([-1.75, -1.65, S_sb - 0.18, S_sb - 0.18, 2.0 + F_up_Gtyr / 15.0])
    sol = root(res, guess, method="hybr", tol=1e-12)
    if np.max(np.abs(sol.fun)) > 1e-10:
        sol = root(res, guess, method="lm", tol=1e-12)
    assert np.max(np.abs(sol.fun)) < 1e-10, f"Step solver failed: max|res|={np.max(np.abs(sol.fun)):.2e}"
    Tp, Td, Sp, Sd, Ap_e9 = sol.x
    Ap = Ap_e9 * 1e9
    Sig = RHO_ICE * Ap * xi_s * SEC_YR / 1e12
    Tc, Sc, m, q, M_kgs = pico_solve(Td, Sd, cav, C=C, gamma_T=gamma_T, buggy_nu=buggy_nu)
    A = cav["Ac"] * cav["frac"]
    if not buggy_nu:
        S_bar_c = np.sum(A * m * Sc) / np.sum(A * m) if np.sum(A * m) > 0 else Sd
        rhs_kgs = (F_up_kgs
                   + eps_ret * melt_scale * (S_bar_c / Sp) * M_kgs
                   + (RHO_STAR / Sp) * (1.0 - eps_ret) * q * (Sd - S_amb)
                   - (RHO_STAR / Sp) * (q + Ap * kap) * (ALPHA / BETA) * (Td - Tp))
        thm1_err = abs(Sig - rhs_kgs * SEC_YR / 1e12)
        thm2_err = abs(eos_lin(Td, Sd) - eos_lin(T_sb, S_sb))
    else:
        thm1_err, thm2_err = np.nan, np.nan
    return dict(Sigma=Sig, M=M_kgs*melt_scale*SEC_YR/1e12, q_Sv=q/1e6,
                Tp=Tp, Td=Td, Sp=Sp, Sd=Sd, Ap=Ap,
                thm1_err=thm1_err, thm2_err=thm2_err)

def continue_branch(cav, Lamb, eps_ret=0.40, use_100km_amb=True,
                    T_sb=None, S_sb=None, C_DSW=0.0, gamma_sb=0.0, C_in=0.0,
                    q_eddy=0.0, q_eddy_slope=0.0, melt_scale=1.0,
                    use_xi_win=True, C=C_PICO_DEF, gamma_T=GAMMA_T_DEF, Sig_max=900.0):
    """Exact pseudo-arclength continuation of the 4-equation equilibrium manifold from Sig=0.
    Defaults T_sb, S_sb uniformly to observed 1980-2018 sill-depth off_TS(name, z_sill).
    """
    if T_sb is None or S_sb is None:
        T_sb0, S_sb0 = off_TS(cav["profile_name"], cav["z_sill"])
        if T_sb is None: T_sb = T_sb0
        if S_sb is None: S_sb = S_sb0
    T_amb = cav["T_surf_100"] if use_100km_amb else cav["T_surf_off"]
    S_amb = cav["S_surf_100"] if use_100km_amb else cav["S_surf_off"]
    xi_s = cav["xi_win_ms"] if use_xi_win else cav["xi_ann_ms"]
    rho_sb = eos_lin(T_sb, S_sb)

    def F(X):
        Tp, Td, Sp_off, Sd_off, Sig100 = X
        Sp = 34.0 + Sp_off; Sd = 34.0 + Sd_off; Sig = Sig100 * 100.0
        Ap = (Sig * 1e12 / SEC_YR) / (RHO_ICE * xi_s)
        Tc, Sc, m, q, M_kgs = pico_solve(Td, Sd, cav, C=C, gamma_T=gamma_T)
        Tc_out = Td - melt_scale * (Td - Tc[-1])
        Sc_out = Sd - melt_scale * (Sd - Sc[-1])
        rho_p = eos_lin(Tp, Sp); rho_d = eos_lin(Td, Sd)
        drho = rho_p - rho_d
        kap = kappa_smooth(drho, Lamb)
        drho_sb = rho_d - rho_sb
        eps_r = 1e-6
        q_DSW = C_DSW * 0.5 * (drho_sb + np.sqrt(drho_sb**2 + eps_r**2))
        q_in_extra = C_in * 0.5 * (-drho_sb + np.sqrt(drho_sb**2 + eps_r**2))
        q_ed = q_eddy + q_eddy_slope * np.sqrt(drho_sb**2 + eps_r**2)
        q_off_in = q + q_in_extra + gamma_sb * q_DSW + q_ed
        q_p_down = (1.0 - gamma_sb) * q_DSW
        q_lat_surf = (1.0 - eps_ret) * q + q_p_down
        Sigma_kgs = Sig * 1e12 / SEC_YR
        r0 = (eps_ret*q*(Tc_out - Tp) + q_lat_surf*(T_amb - Tp)
              + Ap*kap*(Td - Tp) + Ap*GAMMA_P_DEF*(liquidus(Sp, 0.0) - Tp)) / 1e5
        r1 = (q_off_in*(T_sb - Td) + (Ap*kap + q_p_down)*(Tp - Td)) / 1e5
        r2 = (eps_ret*q*(Sc_out - Sp) + q_lat_surf*(S_amb - Sp)
              + Ap*kap*(Sd - Sp) + (Sigma_kgs / RHO_STAR) * Sp) / 1e5
        r3 = (q_off_in*(S_sb - Sd) + (Ap*kap + q_p_down)*(Sp - Sd)) / 1e5
        return np.array([r0, r1, r2, r3])

    def fd_jac(X, eps=1e-7):
        f0 = F(X); J = np.zeros((4, 5))
        for j in range(5):
            Xp = X.copy(); h = eps * max(1.0, abs(X[j])); Xp[j] += h
            J[:, j] = (F(Xp) - f0) / h
        return f0, J

    Tc0, Sc0, _, _, _ = pico_solve(T_sb, S_sb, cav, C=C, gamma_T=gamma_T)
    Tp0 = eps_ret * (T_sb - melt_scale*(T_sb - Tc0[-1])) + (1.0 - eps_ret) * T_amb
    Sp0 = eps_ret * (S_sb - melt_scale*(S_sb - Sc0[-1])) + (1.0 - eps_ret) * S_amb
    X = np.array([Tp0, T_sb, Sp0 - 34.0, S_sb - 34.0, 0.0])
    sol0 = root(lambda y: F(np.array([y[0], y[1], y[2], y[3], 0.0])), X[:4], method="lm", tol=1e-13)
    assert np.max(np.abs(F(np.array([sol0.x[0], sol0.x[1], sol0.x[2], sol0.x[3], 0.0])))) < 1e-9
    X[:4] = sol0.x
    _, J = fd_jac(X)
    t = null_space(J)[:, 0]
    if t[4] < 0: t = -t
    pts = [X.copy()]
    ds = 0.03
    for _ in range(1100):
        drho_cur = eos_lin(X[0], 34.0+X[2]) - eos_lin(X[1], 34.0+X[3])
        ddrho_ds = RHO_STAR * (BETA*(t[2] - t[3]) - ALPHA*(t[0] - t[1]))
        ds_cap = min(0.05, 0.30 * Lamb / max(abs(ddrho_ds), 1e-3)) if abs(drho_cur) < 6.0*Lamb else 0.12
        ds = min(ds, ds_cap)
        ok = False
        for _ in range(9):
            X_pred = X + ds * t; Xc = X_pred.copy()
            for it in range(10):
                f, Jc = fd_jac(Xc)
                res_aug = np.concatenate([f, [np.dot(Xc - X_pred, t)]])
                if np.max(np.abs(res_aug)) < 1e-10:
                    ok = True; break
                try:
                    dX = np.linalg.solve(np.vstack([Jc, t[None, :]]), -res_aug)
                except np.linalg.LinAlgError:
                    break
                Xc = Xc + dX
                if np.linalg.norm(dX) > 1.5: break
            if ok and Xc[4] >= -1e-4 and -4.0 < Xc[0] < 6.0 and -4.0 < Xc[1] < 6.0: break
            ok = False; ds *= 0.5
            if ds < 1e-6: break
        if not ok: break
        _, Jnew = fd_jac(Xc)
        t_new = null_space(Jnew)[:, 0]
        if np.dot(t_new, t) < 0: t_new = -t_new
        X = Xc; t = t_new; pts.append(X.copy())
        if it <= 3: ds = min(ds * 1.3, ds_cap)
        if X[4]*100.0 > max(200.0, Sig_max) and t[4] > 0 and X[1] < -1.2: break
    arr = np.array(pts)
    Sigs = arr[:, 4] * 100.0
    Tds = arr[:, 1]; Sds = 34.0 + arr[:, 3]
    Tps = arr[:, 0]; Sps = 34.0 + arr[:, 2]
    drhos = eos_lin(Tps, Sps) - eos_lin(Tds, Sds)
    assert np.max(drhos) > 0.0, f"Continuation did not reach cold branch (drho_max={np.max(drhos):.4f})"
    # Verify Theorems 2 & 3 at an interior cold-branch point (drho > 0)
    i_cold = int(np.argmax(drhos))
    Tp_c, Td_c, Sp_c, Sd_c, Sig_c = Tps[i_cold], Tds[i_cold], Sps[i_cold], Sds[i_cold], Sigs[i_cold]
    Ap_c = (Sig_c * 1e12 / SEC_YR) / (RHO_ICE * xi_s)
    _, _, _, q_c, _ = pico_solve(Td_c, Sd_c, cav, C=C, gamma_T=gamma_T)
    rho_d_c = eos_lin(Td_c, Sd_c); drho_sb_c = rho_d_c - rho_sb
    q_DSW_c = C_DSW * 0.5 * (drho_sb_c + np.sqrt(drho_sb_c**2 + 1e-12))
    q_in_c = C_in * 0.5 * (-drho_sb_c + np.sqrt(drho_sb_c**2 + 1e-12))
    q_ed_c = q_eddy + q_eddy_slope * np.sqrt(drho_sb_c**2 + 1e-12)
    q_off_c = q_c + q_in_c + gamma_sb * q_DSW_c + q_ed_c
    q_pdown_c = (1.0 - gamma_sb) * q_DSW_c
    kap_c = kappa_smooth(drhos[i_cold], Lamb)
    thm2_offdiag_err = abs(drho_sb_c - ((Ap_c * kap_c + q_pdown_c) / q_off_c) * drhos[i_cold])
    t3c = exact_thm3_decomposition(Tp_c, Td_c, Sp_c, Sd_c, Sig_c, cav, kap_c,
                                   eps_ret=eps_ret, melt_scale=melt_scale, T_sb=T_sb, S_sb=S_sb,
                                   use_100km_amb=use_100km_amb, C_DSW=C_DSW, gamma_sb=gamma_sb,
                                   C_in=C_in, q_eddy=q_eddy, q_eddy_slope=q_eddy_slope,
                                   use_xi_win=use_xi_win, C=C, gamma_T=gamma_T)
    thm3_cont_err = max(t3c["err_total"], t3c["err_th3b"])

    neg = np.where(np.diff(Sigs) < -1e-6)[0]
    if len(neg) == 0:
        i_mid = int(np.argmin(np.abs(drhos)))
        return dict(bistable=False, Sigma_cw=np.nan, Sigma_wc=np.nan, dSigma=0.0,
                    Sig_mid=float(Sigs[i_mid]), Sd_mid=float(Sds[i_mid]),
                    drho_max=float(np.max(drhos)), thm2_err=thm2_offdiag_err,
                    thm3_err=thm3_cont_err)
    i_wc = int(neg[0]); i_cw = int(neg[-1] + 1)
    def quad_ext(idx):
        if 0 < idx < len(Sigs) - 1:
            y0, y1, y2 = Sigs[idx-1], Sigs[idx], Sigs[idx+1]
            denom = y0 - 2*y1 + y2
            if abs(denom) > 1e-14 and abs(0.5*(y0 - y2)/denom) < 1.0:
                return float(y1 - 0.125 * (y0 - y2)**2 / denom)
        return float(Sigs[idx])
    Sig_wc = quad_ext(i_wc); Sig_cw = quad_ext(i_cw)
    _, _, _, _, M_wc_kgs = pico_solve(Tds[i_wc], Sds[i_wc], cav, C=C, gamma_T=gamma_T)
    _, _, _, _, M_cw_kgs = pico_solve(Tds[i_cw], Sds[i_cw], cav, C=C, gamma_T=gamma_T)
    return dict(bistable=True, Sigma_cw=Sig_cw, Sigma_wc=Sig_wc, dSigma=Sig_wc - Sig_cw,
                M_cw=float(M_cw_kgs * melt_scale * SEC_YR / 1e12),
                M_wc=float(M_wc_kgs * melt_scale * SEC_YR / 1e12),
                drho_max=float(np.max(drhos)), thm2_err=thm2_offdiag_err,
                thm3_err=thm3_cont_err)

# ==============================================================================
# MODULE 1: EXACT SADDIER (2026a) CODE AUDIT, GRID DISCRETIZATION, & EQ. (6a-h)
# ==============================================================================
print("=" * 84)
print("MODULE 1: EXACT AUDIT OF SADDIER ET AL. (2026a, GRL / ZENODO 17780090)")
print("=" * 84)
y_grid_100 = np.logspace(-1, 3, 100)       # Figure3.ipynb Cell 8 L51 & L73 (Npoint=100, NOT 120)
T_grid_100 = np.linspace(-2.1, 2.1, 100)   # Figure3.ipynb Cell 8 L54
print(f"  Calendar conversion factor: SEC_YR (365.25d) / SEC_360D (12x30d) = {SEC_YR/SEC_360D:.6f} (+{(SEC_YR/SEC_360D-1)*100:.2f}%)")
print(f"  Figure3.ipynb grid spacing: Npoint=100 logspace(-1,3,100) -> step factor 10^(4/99) = {y_grid_100[1]/y_grid_100[0]:.4f} (+{(y_grid_100[1]/y_grid_100[0]-1)*100:.2f}%/pt)")

expected_fig3 = {"Filchner-Ronne": (29.15, 432.88), "Ross": (35.11, 1000.00)}
for name, cav in CAVITIES.items():
    Sig0_bug = RHO_ICE * cav["Ap_ann"] * cav["xi_ann_ms"] * SEC_YR / 1e12
    Sig0_true = RHO_ICE * cav["Ap_win"] * cav["xi_ann_ms"] * SEC_YR / 1e12
    Sig0_bug_360 = RHO_ICE * cav["Ap_ann"] * cav["xi_ann_ms"] * SEC_360D / 1e12
    Sig0_true_360 = RHO_ICE * cav["Ap_win"] * cav["xi_ann_ms"] * SEC_360D / 1e12
    assert abs(Sig0_bug / Sig0_true - 2.0 / 3.0) < 1e-12
    cw_bug = exact_step_threshold(cav, "cold", buggy_nu=True, use_xi_win=False)
    wc_bug = exact_step_threshold(cav, "warm", buggy_nu=True, use_xi_win=False)
    # Exact Figure3.ipynb Cell 15 discretization check at nearest T_grid_100 & y_grid_100 interior points:
    T_near = float(T_grid_100[np.argmin(np.abs(T_grid_100 - cav["T_CDW"]))])
    cw_bug_Tg = exact_step_threshold(cav, "cold", buggy_nu=True, use_xi_win=False, T_sb=T_near)["Sigma"]
    wc_bug_Tg = exact_step_threshold(cav, "warm", buggy_nu=True, use_xi_win=False, T_sb=T_near)["Sigma"]
    cw_grid = float(y_grid_100[np.searchsorted(y_grid_100, cw_bug_Tg, side="right")])
    wc_grid = float(y_grid_100[min(len(y_grid_100) - 1, np.searchsorted(y_grid_100, wc_bug_Tg, side="left") - 1)])
    assert abs(round(cw_grid, 2) - expected_fig3[name][0]) < 1e-9, f"{name} grid c->w mismatch: {cw_grid}"
    assert abs(round(wc_grid, 2) - expected_fig3[name][1]) < 1e-9, f"{name} grid w->c mismatch: {wc_grid}"

    cw_ex_a = exact_step_threshold(cav, "cold", buggy_nu=False, use_xi_win=False)
    wc_ex_a = exact_step_threshold(cav, "warm", buggy_nu=False, use_xi_win=False)
    cw_ex_w = exact_step_threshold(cav, "cold", buggy_nu=False, use_xi_win=True)
    wc_ex_w = exact_step_threshold(cav, "warm", buggy_nu=False, use_xi_win=True)
    assert cw_ex_a["thm1_err"] < 1e-9 and wc_ex_a["thm1_err"] < 1e-9
    assert cw_ex_a["thm2_err"] < 1e-11 and wc_ex_a["thm2_err"] < 1e-11
    red_pct = 100.0 * (wc_ex_a["Sigma"] - wc_bug["Sigma"]) / wc_bug["Sigma"]
    assert red_pct < -30.0
    cws, wcs = [], []
    for C_val in [0.5e6, 1.0e6, 2.0e6]:
        for gT_val in [1.0e-5, 2.0e-5, 4.0e-5]:
            cws.append(exact_step_threshold(cav, "cold", C=C_val, gamma_T=gT_val, use_xi_win=True)["Sigma"])
            wcs.append(exact_step_threshold(cav, "warm", C=C_val, gamma_T=gT_val, use_xi_win=True)["Sigma"])
    dcw_pct = 100.0 * (cw_grid - cw_bug["Sigma"]) / cw_bug["Sigma"]
    dwc_pct = 100.0 * (wc_grid - wc_bug["Sigma"]) / wc_bug["Sigma"]
    print(f"  [{name}] (SI Table S1: T_CDW={cav['T_CDW']:.2f}C, S_CDW={cav['S_CDW']:.2f}, nearest grid T={T_near:.4f}C)")
    print(f"    Observed Sigma_0 (365.25d): Saddier (4/9 bug) = {Sig0_bug:6.2f} | True (2/3) = {Sig0_true:6.2f} Gt/yr (-33.3%)")
    print(f"    Observed Sigma_0 (360d):    Saddier (4/9 bug) = {Sig0_bug_360:6.2f} | True (2/3) = {Sig0_true_360:6.2f} Gt/yr (-33.3%)")
    print(f"    Saddier fct_BoxModel (exact root): c->w = {cw_bug['Sigma']:6.2f}, w->c = {wc_bug['Sigma']:7.2f}, dSig = {wc_bug['Sigma']-cw_bug['Sigma']:7.2f} | Margin = {Sig0_bug/cw_bug['Sigma']:5.2f}x")
    print(f"    Figure3.ipynb 100-pt log-grid:     c->w = {cw_grid:6.2f} ({dcw_pct:+.1f}%), w->c = {wc_grid:7.2f} ({dwc_pct:+.1f}%), dSig = {wc_grid-cw_grid:7.2f} [EXACT Cell 15 MATCH]")
    print(f"    Exact Eqs.6a-h (xi_ann):           c->w = {cw_ex_a['Sigma']:6.2f}, w->c = {wc_ex_a['Sigma']:7.2f}, dSig = {wc_ex_a['Sigma']-cw_ex_a['Sigma']:7.2f} ({red_pct:+.1f}%) | Margin = {Sig0_true/cw_ex_a['Sigma']:5.2f}x")
    print(f"    Exact Eqs.6a-h (xi_win):           c->w = {cw_ex_w['Sigma']:6.2f}, w->c = {wc_ex_w['Sigma']:7.2f}, dSig = {wc_ex_w['Sigma']-cw_ex_w['Sigma']:7.2f} | Margin = {Sig0_true/cw_ex_w['Sigma']:5.2f}x")
    print(f"    Reese (2018) PICO param bounds:    c->w in [{min(cws):5.2f}, {max(cws):5.2f}], w->c in [{min(wcs):6.2f}, {max(wcs):7.2f}] Gt/yr")

# ==============================================================================
# MODULE 2: EXACT VERIFICATION OF THEOREMS 1, 2 (COROLLARY 2.1), & 3
# ==============================================================================
print("\n" + "=" * 84)
print("MODULE 2: EXACT VERIFICATION OF THEOREMS 1, 2 (COROLLARY 2.1), & 3")
print("=" * 84)
max_thm1, max_thm2 = 0.0, 0.0
for name, cav in CAVITIES.items():
    Tsb0, Ssb0 = off_TS(name, cav["z_sill"])
    for branch in ["cold", "warm"]:
        for eps in [1.0, 0.60, 0.40]:
            for phi in [1.0, 0.5]:
                for F_up in [0.0, 15.0]:
                    r = exact_step_threshold(cav, branch, use_xi_win=True, eps_ret=eps,
                                             use_100km_amb=True, T_sb=Tsb0, S_sb=Ssb0,
                                             melt_scale=phi, q_eddy=0.2e6, F_up_Gtyr=F_up)
                    max_thm1 = max(max_thm1, r["thm1_err"])
                    max_thm2 = max(max_thm2, r["thm2_err"])
assert max_thm1 < 1e-9, f"Theorem 1 failed: {max_thm1}"
assert max_thm2 < 1e-11, f"Theorem 2 at sigma=0 failed: {max_thm2}"
print(f"  Theorem 1 max residual across 48 open-polynya/upstream/thinning states: {max_thm1:.2e} Gt/yr [PASS]")
print(f"  Theorem 2 & Corollary 2.1 max |rho_d - rho_sb| at sigma=0:              {max_thm2:.2e} kg/m^3 [PASS]")

# Exact Theorem 3 buoyancy-decomposition verification on solved steady states at Sigma_0:
print("  [Theorem 3: Exact Steady-State Buoyancy Decomposition drho = drho_th + drho_hal at Sigma_0]")
max_thm3, max_thm3_3b = 0.0, 0.0
for name, cav in CAVITIES.items():
    Tsb0, Ssb0 = off_TS(name, cav["z_sill"])
    Sig0 = RHO_ICE * cav["Ap_win"] * cav["xi_ann_ms"] * SEC_YR / 1e12
    print(f"    [{name}, Sigma_0 = {Sig0:.2f} Gt/yr, sill T_sb={Tsb0:+.3f}C, S_sb={Ssb0:.3f}]")
    # Also compute warm diffusive state at Sigma_0 for scale comparison |drho_warm| vs drho_conv
    def res_warm(Y):
        Tp, Td, Sp, Sd = Y
        xi_s = cav["xi_win_ms"]; Ap = (Sig0 * 1e12 / SEC_YR) / (RHO_ICE * xi_s)
        Tc, Sc, _, q, _ = pico_solve(Td, Sd, cav)
        r0 = (q*(Tc[-1]-Tp) + Ap*KAPPA_DIFF*(Td-Tp) + Ap*GAMMA_P_DEF*(liquidus(Sp,0)-Tp))/1e5
        r1 = (q*(Tsb0-Td) + Ap*KAPPA_DIFF*(Tp-Td))/1e5
        r2 = (q*(Sc[-1]-Sp) + Ap*KAPPA_DIFF*(Sd-Sp) + (Sig0*1e12/SEC_YR/RHO_STAR)*Sp)/1e5
        r3 = (q*(Ssb0-Sd) + Ap*KAPPA_DIFF*(Sp-Sd))/1e5
        return [r0, r1, r2, r3]
    sw = root(res_warm, [-1.85, Tsb0, 33.6, Ssb0], method="hybr", tol=1e-13)
    drho_warm_closed = eos_lin(sw.x[0], sw.x[2]) - eos_lin(sw.x[1], sw.x[3])

    thm3_cases = [
        ("Step closed   (L=0,    eps=1.0, xi_win)", 0.0,  1.0,  0.0, 0.0, True),
        ("Step closed   (L=0,    eps=1.0, xi_ann)", 0.0,  1.0,  0.0, 0.0, False),
        ("Smooth closed (L=0.05, eps=1.0, xi_win)", 0.05, 1.0,  0.0, 0.0, True),
        ("Smooth ref    (L=0.05, eps=0.4, DSW+ed)", 0.05, 0.40, 4e6, 0.2e6, True),
    ]
    for lbl, Lamb, eps, C_DSW_v, qed_v, use_w in thm3_cases:
        xi_s = cav["xi_win_ms"] if use_w else cav["xi_ann_ms"]
        Ap = (Sig0 * 1e12 / SEC_YR) / (RHO_ICE * xi_s)
        T_amb, S_amb = cav["T_surf_100"], cav["S_surf_100"]
        rho_sb = eos_lin(Tsb0, Ssb0)
        def res_c(Y):
            Tp, Td, Sp, Sd = Y
            Tc, Sc, _, q, _ = pico_solve(Td, Sd, cav)
            dr = eos_lin(Tp, Sp) - eos_lin(Td, Sd)
            kap = KAPPA_CONV if Lamb == 0.0 else kappa_smooth(dr, Lamb)
            dr_sb = eos_lin(Td, Sd) - rho_sb
            q_DSW = C_DSW_v * 0.5 * (dr_sb + np.sqrt(dr_sb**2 + 1e-12)) if C_DSW_v > 0 else 0.0
            q_off = q + qed_v
            q_lat = (1.0 - eps) * q + q_DSW
            r0 = (eps*q*(Tc[-1]-Tp) + q_lat*(T_amb-Tp) + Ap*kap*(Td-Tp) + Ap*GAMMA_P_DEF*(liquidus(Sp,0)-Tp))/1e5
            r1 = (q_off*(Tsb0-Td) + (Ap*kap+q_DSW)*(Tp-Td))/1e5
            r2 = (eps*q*(Sc[-1]-Sp) + q_lat*(S_amb-Sp) + Ap*kap*(Sd-Sp) + (Sig0*1e12/SEC_YR/RHO_STAR)*Sp)/1e5
            r3 = (q_off*(Ssb0-Sd) + (Ap*kap+q_DSW)*(Sp-Sd))/1e5
            return [r0, r1, r2, r3]
        sc = root(res_c, [-1.9, -1.8, 34.7, 34.7], method="hybr", tol=1e-13)
        if np.max(np.abs(sc.fun)) > 1e-11:
            sc = root(res_c, [-1.9, -1.8, 35.0, 35.0], method="lm", tol=1e-13)
        assert np.max(np.abs(sc.fun)) < 1e-9, f"Thm 3 solver failed on {name} {lbl}: {np.max(np.abs(sc.fun)):.2e}"
        Tp, Td, Sp, Sd = sc.x
        kap = KAPPA_CONV if Lamb == 0.0 else kappa_smooth(eos_lin(Tp, Sp) - eos_lin(Td, Sd), Lamb)
        t3 = exact_thm3_decomposition(Tp, Td, Sp, Sd, Sig0, cav, kap,
                                      eps_ret=eps, T_sb=Tsb0, S_sb=Ssb0, use_100km_amb=True,
                                      C_DSW=C_DSW_v, q_eddy=qed_v, use_xi_win=use_w)
        max_thm3 = max(max_thm3, t3["err_total"])
        max_thm3_3b = max(max_thm3_3b, t3["err_th3b"])
        # Verify haline component stays strictly below brine_kap (since M>=0, Sd>=S_amb)
        assert t3["drho_hal"] < t3["brine_kap"]
        print(f"      {lbl}: drho={t3['drho']:.5f} = th({t3['drho_th']:+.5f}) + hal({t3['drho_hal']:+.5f}) | Sp={t3['Sp']:.2f}, kap/kc={t3['kap_ratio']:.3f}, brine/kc={t3['brine_kconv']:.5f} | err={t3['err_total']:.1e}")
    Tc0_w, Sc0_w, _, _, _ = pico_solve(Tsb0, Ssb0, cav)
    drho_warm_0 = eos_lin(Tc0_w[-1], Sc0_w[-1]) - eos_lin(Tsb0, Ssb0)
    print(f"      Warm diffusive scale (closed, L=0): drho_warm(Sig=0) = {drho_warm_0:+.4f}, drho_warm(Sig_0) = {drho_warm_closed:+.4f} kg/m^3")
assert max_thm3 < 1e-12 and max_thm3_3b < 1e-12
print(f"  Theorem 3 max exact decomposition residual: {max_thm3:.2e} kg/m^3 (thermal Eq.3b check: {max_thm3_3b:.2e}) [PASS]")

# ==============================================================================
# MODULE 3: UNESCO-80 SHELF-BREAK S_crit, UKESM1.2 COMPARISON & PARAMETRIC
#           RECOVERY ILLUSTRATION, AND SECTOR MARGIN ORDERING
# ==============================================================================
print("\n" + "=" * 84)
print("MODULE 3: UNESCO-80 SHELF-BREAK S_crit, UKESM1.2 CHECK & SECTOR MARGIN ORDERING")
print("=" * 84)
S_crit_bounds = {}
for name, cav in CAVITIES.items():
    p_sill = cav["z_sill"]
    d_max = PROFILES[name]["d_max"]
    print(f"  [{name}, z_sill = {p_sill:.1f} m]")
    sc_list = []
    for dz in [0.0, 200.0, 400.0]:
        zq = min(p_sill + dz, d_max)
        Tsb, Ssb = off_TS(name, zq)
        S_lin = Ssb - (ALPHA / BETA) * (Tsb - (-1.9))
        S_u0 = brentq(lambda s: eos_unesco80(-1.9, s, 0.0) - eos_unesco80(Tsb, Ssb, 0.0), 32.0, 36.0)
        S_up = brentq(lambda s: eos_unesco80(-1.9, s, p_sill) - eos_unesco80(Tsb, Ssb, p_sill), 32.0, 36.0)
        T100, S100 = shelf100_TS(name, p_sill)
        drho_100 = eos_unesco80(T100, S100, p_sill) - eos_unesco80(Tsb, Ssb, p_sill)
        sc_list.append(S_up)
        if dz == 0.0:
            dSc_dT = (brentq(lambda s: eos_unesco80(-1.9, s, p_sill) - eos_unesco80(Tsb+0.01, Ssb, p_sill), 32, 36) - S_up) / 0.01
            dSc_dS = (brentq(lambda s: eos_unesco80(-1.9, s, p_sill) - eos_unesco80(Tsb, Ssb+0.01, p_sill), 32, 36) - S_up) / 0.01
            dcab = eos_unesco80(0.5*(Tsb - 1.9), 0.5*(Ssb + S_up), p_sill) - eos_unesco80(Tsb, Ssb, p_sill)
            assert S_up > S_lin and S_up < S_u0
            print(f"    dz=  0m (z={zq:6.1f}m): T_sb={Tsb:+6.3f}C, S_sb={Ssb:.3f} | S_crit: lin={S_lin:.3f}, u0={S_u0:.3f}, u_sill={S_up:.3f} (tb={S_up-S_u0:+.3f}, nl={S_up-S_lin:+.3f})")
            print(f"      Sensitivities: dS_crit/dT_sb={dSc_dT:+.4f} g/kg/K, dS_crit/dS_sb={dSc_dS:+.4f}, 50/50 cabbeling=+{dcab:.4f} kg/m^3 | 100km S={S100:.3f} (margin={S100-S_up:+.3f}, drho={drho_100:+.3f})")
        else:
            print(f"    dz={dz:3.0f}m (z={zq:6.1f}m): T_sb={Tsb:+6.3f}C, S_sb={Ssb:.3f} | S_crit: lin={S_lin:.3f}, u0={S_u0:.3f}, u_sill={S_up:.3f} | 100km margin={S100-S_up:+.3f}")
    p100 = PROFILES[name]
    z100 = np.array(p100["z_100"]); T100_arr = np.array(p100["T_100"])
    _, S100_sill = shelf100_TS(name, p_sill)
    dS100_strat = S100_sill - cav["S_surf_100"]
    m400 = (z100 >= 400.0) & (z100 <= 460.0)
    idx_m = int(np.argmax(T100_arr[m400]))
    print(f"    100km on-shelf stratification S_100(z_sill)-S_surf_100={dS100_strat:.3f} g/kg | max T_100(400-460m)={T100_arr[m400][idx_m]:+.3f}C at z={z100[m400][idx_m]:.1f}m")
    S_crit_bounds[name] = (min(sc_list), max(sc_list))

# Direct test using published UKESM1.2 offshore CDW-core curves (Naughten et al. 2026 Supp. Fig. 2)
# and separate regional Ua-MITgcm reference (Reese et al. 2026 Fig. 6 pt 7):
print("  [Direct Check Using Published UKESM1.2 Offshore CDW-Core Data (Naughten 2026 Supp. Fig. 2)]")
ukesm_checks = [
    ("Ross UKESM1.2 LABT core (160W,75S; z=420m, +2.25C, 34.67)",  +2.25, 34.67, 420.0, 34.31),
    ("Ross UKESM1.2 LABT core at sill p=588.2m (+2.25C, 34.67)",  +2.25, 34.67, 588.2, 34.31),
    ("FRIS UKESM1.2 FT core (30W,73S; z=720m, +2.00C, 34.74)",    +2.00, 34.74, 720.0, 33.87),
    ("FRIS UKESM1.2 FT core at sill p=600m (+2.00C, 34.74)",      +2.00, 34.74, 600.0, 33.87),
    ("FRIS UKESM1.2 FT core at sill p=600m (+2.00C, 34.75)",      +2.00, 34.75, 600.0, 33.87),
]
for lbl, T_u, S_u, p_s, S_uk in ukesm_checks:
    sc = brentq(lambda s: eos_unesco80(-1.9, s, p_s) - eos_unesco80(T_u, S_u, p_s), 32.0, 36.0)
    sig0 = eos_unesco80(T_u, S_u, 0.0) - 1000.0
    print(f"    {lbl:58s}: S_crit={sc:.3f} vs UKESM {S_uk:.2f} (diff={sc-S_uk:+.3f}, EOS80_sig0={sig0:.3f})")
sc_ross_420 = brentq(lambda s: eos_unesco80(-1.9, s, 420.0) - eos_unesco80(2.25, 34.67, 420.0), 32.0, 36.0)
sc_fris_600 = brentq(lambda s: eos_unesco80(-1.9, s, 600.0) - eos_unesco80(2.00, 34.74, 600.0), 32.0, 36.0)
assert abs(sc_ross_420 - 34.31) < 0.025
assert (sc_fris_600 - 33.87) > 0.50  # 720m deep FT core does NOT match FRIS area-averaged 33.87 psu

print("  [Distinct Regional Model Note: Ua-MITgcm / UKESM1-0-LL abrupt-4xCO2 (Reese 2026 Fig. 6 pt 7)]")
for lbl, T_u, S_u, p_s in [
    ("FRIS Ua-MITgcm (-600m, +2.00C, 34.50 psu)", +2.00, 34.50, 600.0),
    ("FRIS Ua-MITgcm (-600m, +2.00C, 34.55 psu)", +2.00, 34.55, 600.0),
]:
    sc = brentq(lambda s: eos_unesco80(-1.9, s, p_s) - eos_unesco80(T_u, S_u, p_s), 32.0, 36.0)
    print(f"    {lbl:58s}: S_crit={sc:.3f} psu")

print("  [Parametric Illustration Only: Offshore (dT_sb, dS_sb) Needed for UKESM Recovery Shift]")
print("    (Note: Naughten et al. 2026 do not report numerical ramp-down recovery offshore T, S)")
for name, p_s, T0, S0, dS_target in [
    ("Ross (-0.14 psu: 34.31 -> 34.17)", 588.2, 2.25, 34.67, -0.14),
    ("FRIS (-0.09 psu: 33.87 -> 33.78)", 600.0, 2.00, 34.74, -0.09),
]:
    sc0 = brentq(lambda s: eos_unesco80(-1.9, s, p_s) - eos_unesco80(T0, S0, p_s), 32.0, 36.0)
    dSc_dT = (brentq(lambda s: eos_unesco80(-1.9, s, p_s) - eos_unesco80(T0+0.01, S0, p_s), 32.0, 36.0) - sc0) / 0.01
    dSc_dS = (brentq(lambda s: eos_unesco80(-1.9, s, p_s) - eos_unesco80(T0, S0+0.01, p_s), 32.0, 36.0) - sc0) / 0.01
    dT_pure = brentq(lambda dT: brentq(lambda s: eos_unesco80(-1.9, s, p_s) - eos_unesco80(T0+dT, S0, p_s), 32.0, 36.0) - (sc0 + dS_target), 0.0, 5.0)
    dS_pure = brentq(lambda dS: brentq(lambda s: eos_unesco80(-1.9, s, p_s) - eos_unesco80(T0, S0+dS, p_s), 32.0, 36.0) - (sc0 + dS_target), -1.0, 0.0)
    dT_half = 0.5 * dS_target / dSc_dT
    dS_half = 0.5 * dS_target / dSc_dS
    print(f"    {name:34s}: dSc/dT={dSc_dT:+.4f}, dSc/dS={dSc_dS:+.4f} | pure dT=+{dT_pure:.2f}C | pure dS={dS_pure:+.3f} | 50/50: +{dT_half:.2f}C & {dS_half:+.3f} psu")

# East-West Ross vs FRIS Gate-1 freshness margin ordering & illustrative GMST conversion
print("  [Observed Gate-1 Sector Freshness Margin & Effective Global-Warming Bounds (Literature-Bracketed S_obs)]")
slope_mid, slope_lo, slope_hi, T_now = 0.098, 0.070, 0.140, 1.3
sector_mids = []
for lbl, S_lo, S_hi, (Sc_lo, Sc_hi) in [
    ("Eastern Ross (LABT)",     34.40, 34.52, S_crit_bounds["Ross"]),
    ("Filchner-Ronne (FRIS)",   34.56, 34.75, S_crit_bounds["Filchner-Ronne"]),
    ("Western Ross (TNB/HSSW)", 34.70, 34.90, S_crit_bounds["Ross"]),
]:
    dS_min = max(0.0, S_lo - Sc_hi)
    dS_max = S_hi - Sc_lo
    dS_mid = 0.5*(S_lo + S_hi) - 0.5*(Sc_lo + Sc_hi)
    sector_mids.append(dS_mid)
    T_mid = T_now + dS_mid / slope_mid
    T_lo  = T_now + dS_min / slope_hi
    T_hi  = T_now + dS_max / slope_lo
    print(f"    {lbl:25s}: S_obs=[{S_lo:.2f},{S_hi:.2f}], S_crit=[{Sc_lo:.3f},{Sc_hi:.3f}] -> dS=[{dS_min:.3f},{dS_max:.3f}] (mid {dS_mid:.3f}) -> GMST ~ {T_mid:.1f} C [{T_lo:.1f}, {T_hi:.1f} C]")
assert sector_mids[0] < sector_mids[1] < sector_mids[2], "Sector ordering violation!"

# ==============================================================================
# MODULE 4: CONDITIONAL REVERSIBILITY PHASE DIAGRAM — FOLDS, CUSP Lambda_c,
#           CRITICAL RETENTION BOUNDARY eps_ret,crit, & NON-EQUIVALENCE WITH f_S
#           (Unified with observed 1980-2018 sill-depth off_TS(name, z_sill))
# ==============================================================================
print("\n" + "=" * 84)
print("MODULE 4: CONDITIONAL REVERSIBILITY — FOLDS, CUSP Lambda_c & CRITICAL eps_ret,crit")
print("=" * 84)
cusp_table = {}
max_thm2_cont, max_thm3_cont = 0.0, 0.0
drho_max_list = {"Filchner-Ronne": [], "Ross": []}
_m4_cache = {}
def cont_m4(name, cav, Lamb, eps, phi, use_100=True, Sig_max=400.0):
    key = (name, round(Lamb, 6), round(eps, 6), round(phi, 4), use_100)
    if key not in _m4_cache:
        Tsb0, Ssb0 = off_TS(name, cav["z_sill"])
        _m4_cache[key] = continue_branch(cav, Lamb, eps_ret=eps, use_100km_amb=use_100,
                                         T_sb=Tsb0, S_sb=Ssb0, melt_scale=phi, Sig_max=Sig_max)
    return _m4_cache[key]

m4_eps1_L05 = {}
for name, cav in CAVITIES.items():
    Tsb0, Ssb0 = off_TS(name, cav["z_sill"])
    Sigma_obs = RHO_ICE * cav["Ap_win"] * cav["xi_ann_ms"] * SEC_YR / 1e12
    print(f"  [{name}] True Obs Sigma_0 = {Sigma_obs:.2f} Gt/yr (unified sill T_sb={Tsb0:+.3f}C, S_sb={Ssb0:.3f}; S_100; C_DSW=C_in=q_eddy=0)")
    for (eps, phi) in [(1.0, 1.0), (1.0, 0.5), (0.60, 1.0), (0.40, 1.0), (0.40, 0.5), (0.25, 1.0), (0.25, 0.5)]:
        r03 = cont_m4(name, cav, 0.03, eps, phi, True, 400.0)
        r08 = cont_m4(name, cav, 0.08, eps, phi, True, 400.0)
        max_thm2_cont = max(max_thm2_cont, r03["thm2_err"], r08["thm2_err"])
        max_thm3_cont = max(max_thm3_cont, r03["thm3_err"], r08["thm3_err"])
        drho_max_list[name].extend([r03["drho_max"], r08["drho_max"]])
        if r03["bistable"]:
            lo, hi = 0.03, 0.60
            while continue_branch(cav, hi, eps_ret=eps, use_100km_amb=True, T_sb=Tsb0, S_sb=Ssb0, melt_scale=phi, Sig_max=150.0)["bistable"] and hi < 1.5:
                hi *= 1.5
        else:
            lo, hi = 0.005, 0.03
            if not continue_branch(cav, lo, eps_ret=eps, use_100km_amb=True, T_sb=Tsb0, S_sb=Ssb0, melt_scale=phi, Sig_max=150.0)["bistable"]:
                lo = hi = 0.0
        if hi > lo:
            for _ in range(10):
                mid = 0.5 * (lo + hi)
                if continue_branch(cav, mid, eps_ret=eps, use_100km_amb=True, T_sb=Tsb0, S_sb=Ssb0, melt_scale=phi, Sig_max=150.0)["bistable"]:
                    lo = mid
                else:
                    hi = mid
        Lam_c = 0.5 * (lo + hi)
        cusp_table[(name, eps, phi)] = Lam_c
        s03 = f"c->w={r03['Sigma_cw']:5.1f}, w->c={r03['Sigma_wc']:6.1f} (Rev={'YES' if r03['Sigma_wc']<Sigma_obs else 'NO '})" if r03["bistable"] else f"MONO (mid={r03['Sig_mid']:5.1f})"
        s08 = f"c->w={r08['Sigma_cw']:5.1f}, w->c={r08['Sigma_wc']:6.1f} (Rev={'YES' if r08['Sigma_wc']<Sigma_obs else 'NO '})" if r08["bistable"] else f"MONO (mid={r08['Sig_mid']:5.1f})"
        print(f"    eps={eps:.2f}, phi={phi:.1f}: Lamb_c={Lam_c:.4f} kg/m^3 | Lamb=0.03: {s03:35s} | Lamb=0.08: {s08}")
        if eps == 1.0 and phi == 1.0:
            assert r03["bistable"] and r03["Sigma_wc"] > Sigma_obs
            assert r08["bistable"] and r08["Sigma_wc"] > Sigma_obs
        if eps == 1.0 and phi == 0.5:
            if r03["bistable"]: assert r03["Sigma_wc"] < Sigma_obs
            if r08["bistable"]: assert r08["Sigma_wc"] < Sigma_obs

assert max_thm2_cont < 1e-10, f"Off-diagonal Theorem 2 check failed: {max_thm2_cont}"
assert max_thm3_cont < 1e-10, f"Off-diagonal Theorem 3 check failed: {max_thm3_cont}"
assert cusp_table[("Ross", 1.0, 1.0)] > cusp_table[("Filchner-Ronne", 1.0, 1.0)]
assert cusp_table[("Filchner-Ronne", 0.4, 0.5)] < 0.05
print(f"  Theorem 2 off-diagonal (sigma != 0) max residual: {max_thm2_cont:.2e} kg/m^3 [PASS]")
print(f"  Theorem 3 smooth-continuation max residual:       {max_thm3_cont:.2e} kg/m^3 [PASS]")
print(f"  Smooth convective-branch drho_max range: FRIS [{min(drho_max_list['Filchner-Ronne']):.4f}, {max(drho_max_list['Filchner-Ronne']):.4f}], Ross [{min(drho_max_list['Ross']):.4f}, {max(drho_max_list['Ross']):.4f}] kg/m^3")

# Exact critical retention boundary eps_ret,crit(Lambda, phi_m) where Sigma_wc = Sigma_0
print("  [Critical Retention Boundary eps_ret,crit (Rev iff eps_ret < eps_ret,crit at present-day Sigma_0)]")
wc_closed_step_sill = {}
for name, cav in CAVITIES.items():
    Tsb0, Ssb0 = off_TS(name, cav["z_sill"])
    Sigma_obs = RHO_ICE * cav["Ap_win"] * cav["xi_ann_ms"] * SEC_YR / 1e12
    print(f"    [{name}, Sigma_0 = {Sigma_obs:.2f} Gt/yr]")
    for phi in [1.0, 0.5]:
        def f_step(e):
            return exact_step_threshold(cav, "warm", use_xi_win=True, eps_ret=e, use_100km_amb=True,
                                        T_sb=Tsb0, S_sb=Ssb0, melt_scale=phi)["Sigma"] - Sigma_obs
        v1 = f_step(1.0)
        if phi == 1.0:
            wc_closed_step_sill[name] = v1 + Sigma_obs
        if v1 <= 0:
            step_str = f">1.000 (always Rev; w->c@1={v1+Sigma_obs:5.1f})"
        else:
            ec0 = brentq(f_step, 0.10, 1.0, xtol=1e-4)
            step_str = f"{ec0:.3f} (w->c@1={v1+Sigma_obs:5.1f})"
        parts = [f"Lamb=0: {step_str}"]
        for Lamb in [0.03, 0.05, 0.08]:
            r1 = cont_m4(name, cav, Lamb, 1.0, phi, True, max(400.0, Sigma_obs*1.8))
            if phi == 1.0 and Lamb == 0.05:
                m4_eps1_L05[name] = (r1["Sigma_cw"], r1["Sigma_wc"])
            wc1 = r1["Sigma_wc"] if r1["bistable"] else r1["Sig_mid"]
            if (not r1["bistable"]) or wc1 <= Sigma_obs:
                parts.append(f"Lamb={Lamb:.2f}: >1.000 (w->c@1={wc1:5.1f})")
            else:
                lo, hi = 0.25, 1.0
                for _ in range(10):
                    mid = 0.5 * (lo + hi)
                    rm = continue_branch(cav, Lamb, eps_ret=mid, use_100km_amb=True,
                                         T_sb=Tsb0, S_sb=Ssb0, melt_scale=phi, Sig_max=max(180.0, Sigma_obs*1.15))
                    wcm = rm["Sigma_wc"] if rm["bistable"] else rm["Sig_mid"]
                    if wcm > Sigma_obs: hi = mid
                    else: lo = mid
                ec = 0.5 * (lo + hi)
                parts.append(f"Lamb={Lamb:.2f}: {ec:.3f} (w->c@1={wc1:5.1f})")
        print(f"      on-shelf S_100, phi={phi:.1f} | " + " | ".join(parts))
    parts_off = []
    for Lamb in [0.03, 0.05, 0.08]:
        r_lo = continue_branch(cav, Lamb, eps_ret=0.05, use_100km_amb=False, T_sb=Tsb0, S_sb=Ssb0,
                               melt_scale=1.0, Sig_max=max(180.0, Sigma_obs*1.15))
        wc_lo = r_lo["Sigma_wc"] if r_lo["bistable"] else r_lo["Sig_mid"]
        if wc_lo >= Sigma_obs:
            parts_off.append(f"Lamb={Lamb:.2f}: <0.05 (always Irrev; w->c@0.05={wc_lo:5.1f})")
        else:
            lo, hi = 0.05, 1.0
            for _ in range(10):
                mid = 0.5 * (lo + hi)
                rm = continue_branch(cav, Lamb, eps_ret=mid, use_100km_amb=False, T_sb=Tsb0, S_sb=Ssb0,
                                     melt_scale=1.0, Sig_max=max(180.0, Sigma_obs*1.15))
                wcm = rm["Sigma_wc"] if rm["bistable"] else rm["Sig_mid"]
                if wcm > Sigma_obs: hi = mid
                else: lo = mid
            parts_off.append(f"Lamb={Lamb:.2f}: {0.5*(lo+hi):.3f}")
    print(f"      offshore S_off, phi=1.0 | " + " | ".join(parts_off))

# Demonstrate quantitatively why eps_ret != Saddier (2026b) aggregate f_S ~ 0.4
print("  [Non-Equivalence of eps_ret with Saddier (2026b) f_S ~ 0.4: Ratio Sigma_wc(eps,Lamb) / Sigma_wc(1,0)]")
for name, cav in CAVITIES.items():
    wc0 = wc_closed_step_sill[name]
    ratios = []
    for eps in [1.0, 0.40]:
        for Lamb in [0.03, 0.05, 0.08]:
            r = cont_m4(name, cav, Lamb, eps, 1.0, True, max(400.0, wc0))
            wc = r["Sigma_wc"] if r["bistable"] else r["Sig_mid"]
            ratios.append(f"eps={eps:.2f},L={Lamb:.2f}:{wc/wc0:.3f}x")
    print(f"    {name:14s} (step w->c={wc0:6.2f}): " + " | ".join(ratios))

# ==============================================================================
# MODULE 5: PARAMETER SENSITIVITY SWEEP & COUPLED TWO-GATE NUMERICAL BOUNDS
# ==============================================================================
print("\n" + "=" * 84)
print("MODULE 5: CHOSEN-PARAMETER SENSITIVITY & COUPLED TWO-GATE NUMERICAL BOUNDS")
print("=" * 84)
for name, cav in CAVITIES.items():
    Sigma_obs = RHO_ICE * cav["Ap_win"] * cav["xi_ann_ms"] * SEC_YR / 1e12
    Tsb0, Ssb0 = off_TS(name, cav["z_sill"])
    print(f"  [{name}] True Obs Sigma_0 = {Sigma_obs:.2f} Gt/yr (unified sill T_sb={Tsb0:+.3f}C, S_sb={Ssb0:.3f})")

    # 5A. One-at-a-time sensitivity of all chosen structural parameters
    print("    [5A. One-at-a-Time Sensitivity around Reference (Lamb=0.05, eps=0.40, phi=1.0, C_DSW=4e6, C_in=2e6, q_eddy=0.2 Sv, gamma_sb=0)]")
    base = dict(Lamb=0.05, eps_ret=0.40, melt_scale=1.0, C_DSW=4e6, C_in=2e6, q_eddy=0.2e6, T_sb=Tsb0, S_sb=Ssb0)
    r_base = continue_branch(cav, base["Lamb"], eps_ret=base["eps_ret"], use_100km_amb=True,
                             T_sb=base["T_sb"], S_sb=base["S_sb"], C_DSW=base["C_DSW"], C_in=base["C_in"],
                             q_eddy=base["q_eddy"], melt_scale=base["melt_scale"], Sig_max=max(500.0, Sigma_obs*1.5))
    sens_cases = [
        ("Reference baseline", {}),
        ("C_DSW = 0 (Corollary 2.1 check)", dict(C_DSW=0.0)),
        ("C_DSW = 8e6 (2x ref)", dict(C_DSW=8e6)),
        ("C_in  = 0", dict(C_in=0.0)),
        ("C_in  = 4e6 (2x ref)", dict(C_in=4e6)),
        ("q_eddy = 0.0 Sv", dict(q_eddy=0.0)),
        ("q_eddy = 0.8 Sv", dict(q_eddy=0.8e6)),
        ("Lamb = 0.03 kg/m^3", dict(Lamb=0.03)),
        ("Lamb = 0.08 kg/m^3", dict(Lamb=0.08)),
        ("phi_m = 0.5 (coupled thinning)", dict(melt_scale=0.5)),
        ("eps_ret = 0.25", dict(eps_ret=0.25)),
        ("eps_ret = 0.60", dict(eps_ret=0.60)),
        ("eps_ret = 0.80", dict(eps_ret=0.80)),
        ("eps_ret = 1.00 (full retention)", dict(eps_ret=1.00)),
        ("eps=1.00, C_DSW=C_in=q_eddy=0", dict(eps_ret=1.00, C_DSW=0.0, C_in=0.0, q_eddy=0.0)),
    ]
    for lbl, kw in sens_cases:
        p = dict(base); p.update(kw)
        r = continue_branch(cav, p["Lamb"], eps_ret=p["eps_ret"], use_100km_amb=True,
                            T_sb=p["T_sb"], S_sb=p["S_sb"], C_DSW=p["C_DSW"], C_in=p["C_in"],
                            q_eddy=p["q_eddy"], melt_scale=p["melt_scale"], Sig_max=max(500.0, Sigma_obs*1.5))
        if lbl.startswith("C_DSW"):
            assert abs(r["Sigma_cw"] - r_base["Sigma_cw"]) < 2e-3 and abs(r["Sigma_wc"] - r_base["Sigma_wc"]) < 2e-3
        if lbl == "eps=1.00, C_DSW=C_in=q_eddy=0":
            # Verify exact reconciliation between Module 4 and Module 5A!
            assert abs(r["Sigma_cw"] - m4_eps1_L05[name][0]) < 1e-2
            assert abs(r["Sigma_wc"] - m4_eps1_L05[name][1]) < 1e-2
        if p["eps_ret"] == 1.00:
            assert r["bistable"] and r["Sigma_wc"] > Sigma_obs
        if r["bistable"]:
            print(f"      {lbl:34s}: c->w={r['Sigma_cw']:5.2f}, w->c={r['Sigma_wc']:6.2f} (Rev={'YES' if r['Sigma_wc']<Sigma_obs else 'NO '})")
        else:
            print(f"      {lbl:34s}: MONO (mid={r['Sig_mid']:5.2f})          (Rev=YES)")

    # 5B. ASF shoaling x eddy transport (at reference Lamb=0.05, eps_ret=0.40, C_DSW=4e6, C_in=2e6)
    print("    [5B. ASF Shoaling x Cross-Slope Eddy Exchange (reference Lamb=0.05, eps_ret=0.40)]")
    for dz in [0.0, 200.0, 400.0]:
        zq = min(cav["z_sill"] + dz, PROFILES[name]["d_max"])
        Tsb, Ssb = off_TS(name, zq)
        for q_ed, q_sl, tag in [(0.0, 0.0, "DSW+Trough only"), (0.3, 0.0, "+0.3 Sv eddy"), (0.8, 0.0, "+0.8 Sv eddy"), (0.1, 2e6, "+V-shaped Si23")]:
            r = continue_branch(cav, 0.05, eps_ret=0.40, T_sb=Tsb, S_sb=Ssb, C_DSW=4e6, C_in=2e6, q_eddy=q_ed*1e6, q_eddy_slope=q_sl, Sig_max=450.0)
            F_dom = Sigma_obs - r["Sigma_cw"]
            assert r["bistable"] and r["Sigma_wc"] < Sigma_obs
            print(f"      ASF dz={dz:3.0f}m {tag:16s}: c->w={r['Sigma_cw']:5.2f}, w->c={r['Sigma_wc']:6.2f}, dSig={r['dSigma']:6.2f}, F_up_crit={F_dom:+6.1f} Gt/yr")

    # 5C. Persistent offshore warming dT_off + exact dT_off,irrev threshold
    print("    [5C. Persistent Offshore Warming dT_off (reference Lamb=0.05, eps_ret=0.40)]")
    for dT_off in [0.0, 1.0, 1.5, 2.0]:
        r1 = continue_branch(cav, 0.05, eps_ret=0.40, T_sb=Tsb0+dT_off, S_sb=Ssb0, C_DSW=4e6, C_in=2e6, q_eddy=0.2e6, melt_scale=1.0, Sig_max=500.0)
        r2 = continue_branch(cav, 0.05, eps_ret=0.40, T_sb=Tsb0+dT_off, S_sb=Ssb0, C_DSW=4e6, C_in=2e6, q_eddy=0.2e6, melt_scale=0.5, Sig_max=500.0)
        if r2["bistable"]:
            assert r2["Sigma_wc"] < Sigma_obs
        s1 = f"c->w={r1['Sigma_cw']:5.1f}, w->c={r1['Sigma_wc']:6.1f} (Rev={'YES' if r1['Sigma_wc']<Sigma_obs else 'NO '})"
        s2 = f"c->w={r2['Sigma_cw']:5.1f}, w->c={r2['Sigma_wc']:6.1f} (Rev=YES)" if r2["bistable"] else f"MONO (mid={r2['Sig_mid']:5.1f}, Rev=YES)"
        print(f"      dT_off=+{dT_off:4.2f}C: static(phi=1) {s1:36s} | coupled(phi=0.5) {s2}")
    def f_dT(dT):
        r = continue_branch(cav, 0.05, eps_ret=0.40, T_sb=Tsb0+dT, S_sb=Ssb0, C_DSW=4e6, C_in=2e6, q_eddy=0.2e6, melt_scale=1.0, Sig_max=500.0)
        return (r["Sigma_wc"] if r["bistable"] else r["Sig_mid"]) - Sigma_obs
    dT_irrev = brentq(f_dT, 0.5, 2.0, xtol=5e-3)
    print(f"      Exact persistent dT_off,irrev (eps=0.40, Lamb=0.05, phi=1.0): +{dT_irrev:.2f} C")

    # 5D. Offshore fresh AASW ambient salinity sensitivity (unified sill T_sb0, S_sb0)
    r_off = continue_branch(cav, 0.05, eps_ret=0.40, use_100km_amb=False, T_sb=Tsb0, S_sb=Ssb0,
                            C_DSW=4e6, C_in=2e6, q_eddy=0.2e6, Sig_max=500.0)
    print(f"    [5D. Offshore fresh ambient S_off={cav['S_surf_off']:.2f}, Lamb=0.05, eps=0.40]: c->w={r_off['Sigma_cw']:5.1f}, w->c={r_off['Sigma_wc']:6.1f} (Rev@Obs={'YES' if r_off['Sigma_wc']<Sigma_obs else 'NO'})")

# Eastern Ross sector Gate-2 check (f_A = 0.40 of Ross Ac, local polynya share 5-10%)
cav_ERoss = dict(CAVITIES["Ross"])
cav_ERoss["Ac"] = 0.40 * CAVITIES["Ross"]["Ac"]
Tsb_R, Ssb_R = off_TS("Ross", CAVITIES["Ross"]["z_sill"])
r_er = continue_branch(cav_ERoss, 0.05, eps_ret=0.40, use_100km_amb=True,
                       T_sb=Tsb_R, S_sb=Ssb_R, C_DSW=2e6, C_in=1e6, q_eddy=0.2e6, Sig_max=300.0)
Sig0_Ross = RHO_ICE * CAVITIES["Ross"]["Ap_win"] * CAVITIES["Ross"]["xi_ann_ms"] * SEC_YR / 1e12
print(f"  [Eastern Ross / LABT Sector (f_A=0.40, Lamb=0.05, eps=0.40, C_DSW=2e6, C_in=1e6, q_eddy=0.2 Sv)]: c->w={r_er['Sigma_cw']:.1f}, w->c={r_er['Sigma_wc']:.1f} Gt/yr (exceeds local polynya share 5-10% = {0.05*Sig0_Ross:.1f}-{0.10*Sig0_Ross:.1f} Gt/yr)")
assert r_er["Sigma_cw"] > 0.10 * Sig0_Ross

# ==============================================================================
# MODULE 6: TRANSIENT COUPLED ODEs (STATIC vs DYNAMIC HYSTERESIS, OVERSHOOT, STAGE-1 DIP)
#           (Unified with observed 1980-2018 sill-depth off_TS(name, z_sill) & q_eddy=0.2 Sv)
# ==============================================================================
print("\n" + "=" * 84)
print("MODULE 6: TRANSIENT COUPLED ODEs (BEDMACHINE V_c + SHELF V_d; UNIFIED SILL T_sb, S_sb)")
print("=" * 84)
for name, cav in CAVITIES.items():
    Tsb0, Ssb0 = off_TS(name, cav["z_sill"])
    _, _, _, q_c, _ = pico_solve(-1.85, 34.65, cav)
    _, _, _, q_w, _ = pico_solve(Tsb0, Ssb0, cav)
    print(f"  [{name}] BedMachine Vc={cav['Vc']/1e12:.1f}e12 m^3: tau_c(cold)={cav['Vc']/q_c/SEC_YR:.1f} yr (q={q_c/1e6:.2f} Sv) | tau_c(warm)={cav['Vc']/q_w/SEC_YR:.1f} yr (q={q_w/1e6:.2f} Sv)")

def run_ode(cav, Sigma_func, y0, t_span_yr, Lamb, eps_ret=0.40, melt_scale=1.0,
            C_DSW=4e6, C_in=2e6, q_eddy=0.2e6, T_sb=None, S_sb=None, Vd=None):
    if T_sb is None or S_sb is None:
        Tsb0, Ssb0 = off_TS(cav["profile_name"], cav["z_sill"])
        if T_sb is None: T_sb = Tsb0
        if S_sb is None: S_sb = Ssb0
    if Vd is None: Vd = cav["Vd_ref"]
    Vc = cav["Vc"]; Vp = cav["Ap_ann"] * 100.0
    T_amb = cav["T_surf_100"]; S_amb = cav["S_surf_100"]
    xi_s = cav["xi_win_ms"]; rho_sb = eos_lin(T_sb, S_sb)
    t_eval = np.linspace(t_span_yr[0], t_span_yr[1], int((t_span_yr[1]-t_span_yr[0])*2)+1)

    def rhs(t_yr, y):
        Tp, Td, Tc_out, Sp, Sd, Sc_out = y
        Sig = max(0.05, float(Sigma_func(t_yr)))
        Sigma_kgs = Sig * 1e12 / SEC_YR
        Ap = Sigma_kgs / (RHO_ICE * xi_s)
        Tc_eq, Sc_eq, _, q_eq, _ = pico_solve(Td, Sd, cav)
        drho_eq = eos_lin(Td, Sd) - eos_lin(Tc_eq[-1], Sc_eq[-1])
        drho_inst = eos_lin(Td, Sd) - eos_lin(Tc_out, Sc_out)
        scale_q = np.clip(drho_inst / max(drho_eq, 1e-4), 0.15, 2.5) if drho_eq > 1e-4 else 1.0
        q = max(0.02e6, q_eq * scale_q)
        Tc_targ = Td - melt_scale * (Td - Tc_eq[-1])
        Sc_targ = Sd - melt_scale * (Sd - Sc_eq[-1])
        rho_p = eos_lin(Tp, Sp); rho_d = eos_lin(Td, Sd)
        kap = kappa_smooth(rho_p - rho_d, Lamb)
        drho_sb = rho_d - rho_sb
        q_DSW = C_DSW * max(0.0, drho_sb)
        q_in_extra = C_in * max(0.0, -drho_sb)
        q_off_in = q + q_in_extra + q_eddy
        q_lat = (1.0 - eps_ret) * q + q_DSW
        dTp = (eps_ret*q*(Tc_out - Tp) + q_lat*(T_amb - Tp) + Ap*kap*(Td - Tp) + Ap*GAMMA_P_DEF*(liquidus(Sp, 0.0) - Tp)) / Vp * SEC_YR
        dSp = (eps_ret*q*(Sc_out - Sp) + q_lat*(S_amb - Sp) + Ap*kap*(Sd - Sp) + (Sigma_kgs / RHO_STAR)*Sp) / Vp * SEC_YR
        dTd = (q_off_in*(T_sb - Td) + (Ap*kap + q_DSW)*(Tp - Td)) / Vd * SEC_YR
        dSd = (q_off_in*(S_sb - Sd) + (Ap*kap + q_DSW)*(Sp - Sd)) / Vd * SEC_YR
        dTc = (q / Vc) * (Tc_targ - Tc_out) * SEC_YR
        dSc = (q / Vc) * (Sc_targ - Sc_out) * SEC_YR
        return [dTp, dTd, dTc, dSp, dSd, dSc]

    sol = solve_ivp(rhs, t_span_yr, y0, method="BDF", t_eval=t_eval, rtol=1e-7, atol=1e-9)
    assert sol.success
    M_arr = np.zeros_like(sol.t)
    for i in range(len(sol.t)):
        Td_i, Sd_i, Tc_i, Sc_i = sol.y[1, i], sol.y[4, i], sol.y[2, i], sol.y[5, i]
        Tc_eq, Sc_eq, _, q_eq, _ = pico_solve(Td_i, Sd_i, cav)
        drho_eq = eos_lin(Td_i, Sd_i) - eos_lin(Tc_eq[-1], Sc_eq[-1])
        drho_inst = eos_lin(Td_i, Sd_i) - eos_lin(Tc_i, Sc_i)
        scale_q = np.clip(drho_inst / max(drho_eq, 1e-4), 0.15, 2.5) if drho_eq > 1e-4 else 1.0
        q_i = max(0.02e6, q_eq * scale_q)
        M_arr[i] = RHO_STAR * q_i * max(0.0, Td_i - Tc_i) / LAMBD * SEC_YR / 1e12
    return sol.t, sol.y, M_arr

# Exp 6A: Abrupt return to present-day Sigma_0 (uniform q_eddy=0.2 Sv, recovery criterion Td < -1.4 C)
print("  [Exp 6A: Abrupt Return to Present-Day Sigma_0 (q_eddy=0.2 Sv, recovery criterion Td < -1.4C)]")
for name, cav in CAVITIES.items():
    Tsb0, Ssb0 = off_TS(name, cav["z_sill"])
    Sigma_obs = RHO_ICE * cav["Ap_win"] * cav["xi_ann_ms"] * SEC_YR / 1e12
    Tc_w, Sc_w, _, _, _ = pico_solve(Tsb0, Ssb0, cav)
    y_warm = [-1.85, Tsb0, Tc_w[-1], 33.9, Ssb0, Sc_w[-1]]
    for eps, Lamb, phi, expect_rev, tag in [
        (1.00, 0.05, 1.0, False, "Full-ret static  (eps=1.00, L=0.05, phi=1.0)"),
        (1.00, 0.05, 0.5, True,  "Full-ret thinned (eps=1.00, L=0.05, phi=0.5)"),
        (0.40, 0.05, 1.0, True,  "Low-ret bistable (eps=0.40, L=0.05, phi=1.0)"),
        (0.40, 0.10, 1.0, True,  "Low-ret mono-st  (eps=0.40, L=0.10, phi=1.0)"),
        (0.40, 0.10, 0.5, True,  "Low-ret thinned  (eps=0.40, L=0.10, phi=0.5)"),
    ]:
        t, y, M = run_ode(cav, lambda t_: Sigma_obs, y_warm, (0, 150), Lamb=Lamb, eps_ret=eps, melt_scale=phi, q_eddy=0.2e6)
        idx = np.where(y[1] < -1.4)[0]
        if expect_rev:
            assert len(idx) > 0 and t[idx[0]] < 120.0
            print(f"    {name:14s} | {tag:44s}: RECOVERS in {t[idx[0]]:4.1f} yr, Td_end={y[1,-1]:+.2f}C")
        else:
            assert len(idx) == 0 and y[1, -1] > -0.2
            print(f"    {name:14s} | {tag:44s}: IRREVERSIBLE (no recovery in 150 yr, Td_end={y[1,-1]:+.2f}C)")

# Exp 6B: Symmetric ramp-down + 50-yr plateau + ramp-up on FRIS (chosen eps_ret=0.40)
# Tests BOTH static monostable (Reese 2026 Rev-O) and thinned monostable (Reese 2026 Rev-IO)!
print("  [Exp 6B: 150-yr Ramp-Down + 50-yr Plateau + 150-yr Ramp-Up on FRIS (eps_ret=0.40, q_eddy=0.2 Sv)]")
cav_F = CAVITIES["Filchner-Ronne"]
Tsb_F, Ssb_F = off_TS("Filchner-Ronne", cav_F["z_sill"])
Sig0_F = RHO_ICE * cav_F["Ap_win"] * cav_F["xi_ann_ms"] * SEC_YR / 1e12
# Verify static FRIS at Lamb=0.10, eps=0.40, phi=1.0 is statically monostable
r_mono_chk = continue_branch(cav_F, 0.10, eps_ret=0.40, use_100km_amb=True, T_sb=Tsb_F, S_sb=Ssb_F,
                             C_DSW=4e6, C_in=2e6, q_eddy=0.2e6, melt_scale=1.0, Sig_max=200.0)
assert not r_mono_chk["bistable"], "Expected static FRIS at Lamb=0.10, eps=0.40 to be monostable!"

def ramp_plat(t):
    if t <= 150.0: return Sig0_F - (Sig0_F - 1.0) * (t / 150.0)
    elif t <= 200.0: return 1.0
    elif t <= 350.0: return 1.0 + (Sig0_F - 1.0) * ((t - 200.0) / 150.0)
    else: return Sig0_F

for Lamb, phi, dT_off, label in [
    (0.10, 1.0, 0.0, "MONOSTABLE STATIC  (Lamb=0.10, phi=1.0 -> Reese 2026 Rev-O)"),
    (0.10, 0.5, 0.0, "MONOSTABLE THINNED (Lamb=0.10, phi=0.5 -> Reese 2026 Rev-IO)"),
    (0.03, 1.0, 0.0, "STATIC BISTABLE    (Lamb=0.03, phi=1.0 -> Haid 2023)"),
    (0.05, 0.5, 1.0, "COUPLED + WARM WDW (Lamb=0.05, phi=0.5, +1C -> Naughten 2026)"),
]:
    _, y_eq, _ = run_ode(cav_F, lambda t_: Sig0_F, [-1.88, -1.85, -2.10, 34.70, 34.68, 34.55],
                         (0, 150), Lamb=Lamb, eps_ret=0.40, melt_scale=phi, T_sb=Tsb_F+dT_off, S_sb=Ssb_F)
    t, y, M = run_ode(cav_F, ramp_plat, y_eq[:, -1], (0, 450), Lamb=Lamb, eps_ret=0.40, melt_scale=phi, T_sb=Tsb_F+dT_off, S_sb=Ssb_F)
    t_tip = t[np.where((t < 210) & (y[1] > -0.8))[0][0]]
    t_rec = t[np.where((t > 200) & (y[1] < -1.4))[0][0]]
    Sig_tip, Sig_rec = ramp_plat(t_tip), ramp_plat(t_rec)
    assert t_rec - 200.0 > 80.0 and Sig_rec - Sig_tip > 35.0
    print(f"    {label:64s}: tip t={t_tip:5.1f}yr (Sig={Sig_tip:4.1f}), rec dt={t_rec-200:5.1f}yr (Sig={Sig_rec:4.1f}, loop={Sig_rec-Sig_tip:+5.1f} Gt/yr)")

# Exp 6C: Safe overshoot vs delayed tipping during constant plateau (FRIS, eps_ret=0.40, Lamb=0.05)
print("  [Exp 6C: Safe Overshoot vs Delayed Tipping during Constant Plateau (FRIS, eps=0.40, Lamb=0.05, Sig_plat=10)]")
_, y_eq2, _ = run_ode(cav_F, lambda t_: Sig0_F, [-1.88, -1.85, -2.10, 34.70, 34.68, 34.55],
                      (0, 150), Lamb=0.05, eps_ret=0.40, melt_scale=1.0, T_sb=Tsb_F, S_sb=Ssb_F)
tipped_flags = {}
for D_hold in [10.0, 40.0, 150.0]:
    def ov_fn(t, Dh=D_hold):
        if t <= 80.0: return Sig0_F - (Sig0_F - 10.0) * (t / 80.0)
        elif t <= 80.0 + Dh: return 10.0
        elif t <= 160.0 + Dh: return 10.0 + (Sig0_F - 10.0) * ((t - 80.0 - Dh) / 80.0)
        else: return Sig0_F
    t, y, M = run_ode(cav_F, ov_fn, y_eq2[:, -1], (0, 260 + D_hold), Lamb=0.05, eps_ret=0.40, melt_scale=1.0, T_sb=Tsb_F, S_sb=Ssb_F)
    tipped = bool(np.max(y[1]) > -0.8)
    tipped_flags[D_hold] = tipped
    extra = f"tips at t={t[np.where(y[1]>-0.8)[0][0]]:.1f} yr (+{t[np.where(y[1]>-0.8)[0][0]]-80:.1f} yr into plateau)" if tipped else "SAFE OVERSHOOT (no tipping)"
    print(f"    Hold D={D_hold:5.1f} yr: max Td={np.max(y[1]):+.2f}C, max M={np.max(M):5.1f} Gt/yr -> {extra}")
assert (not tipped_flags[10.0]) and tipped_flags[40.0] and tipped_flags[150.0]

# Exp 6D: Qualitative box-model illustration of Stage-1 Melt Decrease (Dynamic 5-Box PICO)
print("  [Exp 6D: Qualitative Dynamic 5-Box PICO Illustration of Stage-1 Melt Suppression]")
A_F = cav_F["Ac"] * cav_F["frac"]; h_F = cav_F["depth"]; Vk_F = cav_F["Vc"] * cav_F["frac"]
T0_F, S0_F, _, q0_F, M0_F_kgs = pico_solve(liquidus(34.75, 0.0), 34.75, cav_F)
M0_F = M0_F_kgs * SEC_YR / 1e12
print(f"    Steady Ronne HSSW (34.75 g/kg): q0={q0_F/1e6:.3f} Sv, M0={M0_F:.2f} Gt/yr (box-model low cold bias), tau_c={cav_F['Vc']/q0_F/SEC_YR:.1f} yr")
for rS, dur, lbl in [(0.0055, 140.0, "1pctCO2 rate (0.0055 psu/yr)"), (0.0110, 70.0, "abrupt-4xCO2 rate (0.0110 psu/yr)")]:
    def rhs5(t_yr, y):
        Tk, Sk = y[:5], y[5:]
        Sd = 34.75 - rS * t_yr; Td = liquidus(Sd, 0.0)
        q = max(1e3, C_PICO_DEF * (eos_lin(Td, Sd) - eos_lin(Tk[0], Sk[0])))
        dT = np.zeros(5); dS = np.zeros(5)
        for k in range(5):
            Tin = Td if k == 0 else Tk[k-1]; Sin = Sd if k == 0 else Sk[k-1]
            dTb = Tk[k] - liquidus(Sk[k], h_F[k])
            dT[k] = (q*(Tin - Tk[k]) - A_F[k]*GAMMA_T_DEF*dTb) / Vk_F[k] * SEC_YR
            dS[k] = (q*(Sin - Sk[k]) - A_F[k]*(GAMMA_T_DEF/LAMBD)*dTb*Sk[k]) / Vk_F[k] * SEC_YR
        return np.concatenate([dT, dS])
    sol5 = solve_ivp(rhs5, (0, dur), np.concatenate([T0_F, S0_F]), method="BDF", t_eval=np.linspace(0, dur, 200), rtol=1e-8, atol=1e-10)
    assert sol5.success
    Ms = np.array([RHO_ICE * np.sum(A_F * (RHO_STAR/RHO_ICE)*(GAMMA_T_DEF/LAMBD)*(sol5.y[:5,i] - liquidus(sol5.y[5:,i], h_F))) * SEC_YR / 1e12 for i in range(len(sol5.t))])
    qs = np.array([max(1e3, C_PICO_DEF*(eos_lin(liquidus(34.75-rS*sol5.t[i],0), 34.75-rS*sol5.t[i]) - eos_lin(sol5.y[0,i], sol5.y[5,i])))/1e6 for i in range(len(sol5.t))])
    dip = 100.0 * (np.min(Ms) - Ms[0]) / Ms[0]
    assert dip < -30.0
    note = " (hits artificial q_min=0.001 Sv floor)" if np.min(qs) <= 0.00101 else ""
    print(f"    {lbl:34s}: M: {Ms[0]:.2f} -> min {np.min(Ms):.2f} Gt/yr ({dip:+.1f}%) at t={sol5.t[np.argmin(Ms)]:.1f} yr | q: {qs[0]:.3f} -> {np.min(qs):.3f} Sv{note}")

print("\n" + "=" * 84)
print(f"ALL ASSERTIONS PASSED. Total runtime: {time.time() - T_WALL_START:.2f} s")
print("=" * 84)
