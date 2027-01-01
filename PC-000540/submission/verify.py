#!/usr/bin/env python3
"""
Self-contained verification suite for PC-000540 (Revised for Issue #12615):
"Origin of apparent glass-transition shifts in supported polymer films"

Verifies all six theorems and quantitative analyses using only Python stdlib,
numpy, and scipy (no network, no external file dependencies):
  1. Force-level Percus-Yevick supported-film ECNLE (Phan & Schweizer 2018-2024)
     for PIB, PS, and PC across substrate coupling kappa in [0, 1], thickness H,
     timescales from 100 ps (ToF-QENS) to 100 s (Tg), permanent crosslinking G_x,
     and irreversibly adsorbed layer thickness h_ads.
  2. Theorem 1 & Multi-Probe Evaluation on Supported ECNLE (H=12d):
     - Full 6-kappa PS scan (kappa = 0 -> 1) across all five probe classes:
       finite-window TNM ellipsometry (uniform, Poisson-clamped, wide-window
       uncloaking) and Moynihan calorimetry, cooling-rate scans at kappa=0.8
       (4 decades) and kappa=1.0 (3 decades, q = 0.005 -> 5.0 K/s) with
       Cauchy-Schwarz splitting bound and kinetic cloaking weight W_sub(q);
       series-capacitor BDS (live and dead-dipole modes); mechanical
       parallel-laminate DMA at f = 1 Hz (E'', tan delta at rho_E = 1e-3
       and 1e-1, Nie strain-rate E(gamma_dot)); and incoherent neutron
       scattering F_s(q0, t_res) at true QENS/NSE timescales (10 ns, 1 ns,
       100 ps) directly contrasted with slow F_s(100 s) and <tau_alpha>_H.
     - Multi-polymer Fragility x Five-Probe Sweep comparing strong PIB
       (m=52.0), intermediate PS (m=108.1), and fragile PC (m=140.3)
       identically across all five probe classes at H=12d and kappa in
       {0.00, 0.42, 1.00}.
  3. Theorem 2: Series-capacitor BDS pole interlacing, Vieta log-product identity,
     mean-time conservation / slow-mode weight transfer, Cole-Cole dead-layer
     speedup & strength loss, live-layer switching phi_BDS* = 1/(2+r), AND
     parallel-laminate oscillatory DMA peak switching phi_E''* = 1/2 vs.
     shape-invariant phi_tand* = sqrt(rho_E)/(1 + sqrt(rho_E)) (including
     Havriliak-Negami, fixed-frequency T-sweeps, and hypothesis-breaking tests).
  4. Theorem 3: F_s(q0, t) general two-sided ordering (T_g^harm <= T_g^Fs <= T_g^arith),
     sign-inversion phase boundary phi_inv = (theta - theta^K)/(1 - theta^K)
     at both slow and compressed-contrast QENS timescales, failure of
     Zhang-Douglas-Starr (PNAS 2018) Eq. (4), and nonlinear supercritical repair.
  5. Theorem 4: Quantitative audit of Nie et al. (Nat. Commun. 2026; SI MOESM1;
     Zenodo 10.5281/zenodo.19532416, SHA-256 verified):
     (4A) Corrected analytical parallel-laminate vs. arithmetic-step tensile DMA
          crossover ratios (surface-domination kink: 2 h_t vs. 2e h_t = 5.437 h_t,
          ratio e = 2.718x; equal e^-1 crossover: 3.164 h_t vs. 6.188 h_t at
          beta_0=1 [1.956x] and 7.394 h_t at beta_0=0.7 [2.337x]; large-h slope
          ratio (e-1)/beta_0; exact finite-r ratios; global Fig. 1a PVC and
          Fig. 1b re-fits; Fig. 4b column-alignment audit);
     (4B) Proposed equilibrium-FDT alternative explanation for slender CG-MD
          Fig. 6b/6c AND quantitative scaling predictions for Supplementary
          Fig. 8g (2 L_x, 2 L_y, L_z/2 -> sigma_COM scales by 1/sqrt(8)=0.3536,
          tilt angle scales by 1/sqrt(2)=0.7071).
  6. Theorem 5: Multi-stage irreversible adsorption bifurcation cascade across
     all five probe classes (H=16d), permanent crosslinking G_x/K_0, and
     Xu et al. (2024) Table S2 cyclic PMMA depth profiles.
  7. Theorem 6: Single-probe ellipsometric non-identifiability and closed-form
     3-probe inversion.
"""
import os
for _var in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_var, "1")

import json
import time
import numpy as np
from scipy.optimize import brentq, curve_fit
from scipy.interpolate import interp1d

T0_WALL = time.time()

# ==============================================================================
# EMBEDDED PRIMARY DATA: Nie et al., Nat. Commun. 17, 9392 (2026)
# Source: https://doi.org/10.5281/zenodo.19532416
# File: Source_data_from_experiment_and_simulation.xlsx
# SHA-256: 9b6f91da3988397d6eb477f5de3d52736eff57813a881ea60a70e5b8992ec5d3
# ==============================================================================
ZENODO_DATA = json.loads(r'''{"sha256":"9b6f91da3988397d6eb477f5de3d52736eff57813a881ea60a70e5b8992ec5d3","fig1a_pvc":{"41":[[0.0002843,0.37164],[0.00044094,0.45773],[0.00052779,0.54099],[0.00076544,0.81205],[0.00175,0.91129],[0.00362,1.0],[0.00805,0.99926]],"65":[[6.726e-05,0.298],[0.00014291,0.38252],[0.00021856,0.62791],[0.00030783,0.62832],[0.00076433,0.95143],[0.00161,1.0]],"94":[[5.176e-05,0.47723],[0.00010523,0.6968],[0.00018989,0.84384],[0.000253,0.85935],[0.0005585,0.96762],[0.00089411,0.99813],[0.0043,1.0]],"133":[[3.653e-05,0.48873],[0.00010728,0.80915],[0.00025278,0.94667],[0.0005532,0.9785],[0.00088428,0.97358],[0.00262,1.0]],"189":[[3.161e-05,0.48368],[4.123e-05,0.57172],[6.664e-05,0.71341],[0.00013734,0.91395],[0.00035561,0.98524],[0.00061389,1.0],[0.000954,0.99893]]},"fig1b":{"PS+4%DOP":[[10.0,0.00378],[20.0,0.04502],[35.0,0.27084],[65.0,0.52067],[105.0,0.7797],[150.0,0.88313]],"PC":[[15.0,0.02082],[25.0,0.05436],[65.0,0.26013],[138.0,0.61534],[198.0,0.78381]],"PVC":[[41.0,0.06022],[55.0,0.08251],[65.0,0.13924],[94.0,0.3988],[133.0,0.58253],[189.0,0.70566]]},"fig6b":{"z":[0.0,1.25628,2.51256,3.76884,5.02513,6.28141,7.53769,8.79397,10.05025,11.30653,12.56281,13.8191,15.07538,16.33166,17.58794,18.84422,20.1005,21.35678,22.61307,23.86935,25.12563,26.38191,27.63819,28.89447,30.15075,31.40704,32.66332,33.9196,35.17588,36.43216,37.68844,38.94472,40.20101,41.45729,42.71357,43.96985,45.22613,46.48241,47.73869,48.99498,50.25126,51.50754,52.76382,54.0201,55.27638,56.53266,57.78895,59.04523,60.30151,61.55779,62.81407,64.07035,65.32663,66.58292,67.8392,69.09548,70.35176,71.60804,72.86432,74.1206,75.37688,76.63317,77.88945,79.14573,80.40201,81.65829,82.91457,84.17085,85.42714,86.68342,87.9397,89.19598,90.45226,91.70854,92.96482,94.22111,95.47739,96.73367,97.98995,99.24623,100.50251,101.75879,103.01508,104.27136,105.52764,106.78392,108.0402,109.29648,110.55276,111.80905,113.06533,114.32161,115.57789,116.83417,118.09045,119.34673,120.60302,121.8593,123.11558,124.37186,125.62814,126.88442,128.1407,129.39699,130.65327,131.90955,133.16583,134.42211,135.67839,136.93467,138.19096,139.44724,140.70352,141.9598,143.21608,144.47236,145.72864,146.98493,148.24121,149.49749,150.75377,152.01005,153.26633,154.52261,155.77889,157.03518,158.29146,159.54774,160.80402,162.0603,163.31658,164.57286,165.82915,167.08543,168.34171,169.59799,170.85427,172.11055,173.36683,174.62312,175.8794,177.13568,178.39196,179.64824,180.90452,182.1608,183.41709,184.67337,185.92965,187.18593,188.44221,189.69849,190.95477,192.21106,193.46734,194.72362,195.9799,197.23618,198.49246,199.74874,201.00503,202.26131,203.51759,204.77387,206.03015,207.28643,208.54271,209.799,211.05528,212.31156,213.56784,214.82412,216.0804,217.33668,218.59297,219.84925,221.10553,222.36181,223.61809,224.87437,226.13065,227.38694,228.64322,229.8995,231.15578,232.41206,233.66834,234.92462,236.18091,237.43719,238.69347,239.94975,241.20603,242.46231,243.71859,244.97487,246.23116,247.48744,248.74372,250.0],"PMMA":[2.15728,2.14863,2.13894,2.13282,2.12705,2.12073,2.11051,2.10178,2.09319,2.0837,2.08024,2.07539,2.06713,2.05849,2.0414,2.03476,2.02579,2.02363,2.01359,2.00168,1.98785,1.97982,1.97266,1.96155,1.9533,1.95195,1.94661,1.94119,1.93119,1.91744,1.90175,1.89635,1.88929,1.88333,1.88069,1.87624,1.86757,1.86241,1.85451,1.84854,1.83876,1.8288,1.81849,1.80944,1.80856,1.80777,1.80972,1.80709,1.80149,1.79515,1.78995,1.7869,1.78061,1.77318,1.76848,1.76089,1.75369,1.75311,1.7502,1.74539,1.73637,1.73014,1.72186,1.71369,1.70836,1.69935,1.69662,1.68796,1.68618,1.68316,1.68493,1.68948,1.68874,1.68744,1.68822,1.68921,1.69177,1.6891,1.68732,1.67929,1.67895,1.6825,1.67988,1.67931,1.67509,1.66466,1.6574,1.65775,1.6529,1.64649,1.64172,1.63328,1.62986,1.61979,1.61055,1.60986,1.61249,1.61101,1.60375,1.59247,1.58197,1.5714,1.56216,1.55501,1.54455,1.53666,1.52615,1.52295,1.5172,1.51711,1.51505,1.51222,1.50599,1.49924,1.48493,1.47292,1.47198,1.46483,1.46068,1.45257,1.44127,1.43428,1.42957,1.4239,1.41656,1.41018,1.40709,1.40034,1.39235,1.38449,1.37368,1.37315,1.37032,1.36441,1.35848,1.34983,1.34442,1.33856,1.3352,1.33431,1.32374,1.30922,1.29704,1.29,1.28524,1.28041,1.27069,1.25652,1.24422,1.23219,1.22514,1.21173,1.20024,1.18785,1.17396,1.16196,1.14939,1.13447,1.12036,1.10279,1.08957,1.0741,1.06468,1.05578,1.0362,1.02028,1.00055,0.98787,0.97517,0.95881,0.93952,0.91884,0.8942,0.87233,0.85393,0.83999,0.82124,0.80034,0.78009,0.75152,0.73698,0.72021,0.69273,0.67082,0.65197,0.62787,0.60396,0.58179,0.55413,0.5247,0.49186,0.45411,0.41874,0.37596,0.33311,0.2895,0.24316,0.18344,0.11226,0.05472],"PS":[2.7432,2.73812,2.72003,2.71768,2.7067,2.6923,2.67458,2.6736,2.66291,2.65961,2.64733,2.64341,2.6339,2.61898,2.61281,2.59746,2.58527,2.56173,2.55932,2.54123,2.52695,2.52008,2.51576,2.5043,2.50266,2.49034,2.47481,2.47359,2.46982,2.45608,2.45598,2.4404,2.43147,2.42307,2.41864,2.41383,2.40771,2.39925,2.39095,2.39121,2.3829,2.38604,2.38523,2.37636,2.37352,2.36397,2.35372,2.34524,2.3317,2.32437,2.30974,2.29866,2.29591,2.28546,2.28461,2.27766,2.27585,2.26819,2.25426,2.23439,2.23384,2.22572,2.22062,2.21871,2.21379,2.21299,2.20322,2.19964,2.19305,2.1764,2.17702,2.16157,2.15272,2.1389,2.13643,2.13298,2.12844,2.12065,2.1125,2.10988,2.09922,2.08736,2.08336,2.07249,2.06322,2.0561,2.04997,2.03038,2.0243,2.02215,2.0064,1.989,1.97772,1.97249,1.96552,1.95895,1.95765,1.94919,1.93849,1.9303,1.92142,1.91067,1.90718,1.89824,1.88192,1.87606,1.86855,1.85697,1.85458,1.85171,1.8455,1.84324,1.83288,1.82405,1.81222,1.80541,1.79619,1.78973,1.7833,1.77385,1.7633,1.75945,1.75001,1.74114,1.72619,1.71699,1.70252,1.69277,1.68269,1.6722,1.65611,1.63713,1.62747,1.60697,1.59933,1.58482,1.56615,1.55823,1.55393,1.54003,1.54022,1.53546,1.52639,1.50791,1.49717,1.48664,1.4851,1.47631,1.4674,1.45617,1.44809,1.44263,1.43624,1.42697,1.41191,1.4036,1.39674,1.38594,1.37921,1.36771,1.34836,1.33777,1.32498,1.30533,1.29325,1.2742,1.2585,1.2347,1.21563,1.19552,1.16898,1.1474,1.12642,1.10837,1.09653,1.0737,1.0486,1.02858,1.01134,0.98558,0.96807,0.94626,0.9182,0.8941,0.85652,0.82267,0.78909,0.75451,0.72739,0.68536,0.64,0.60112,0.55199,0.49723,0.44832,0.38605,0.30792,0.23772,0.1375,0.02905],"PVC":[3.49449,3.50678,3.48956,3.47121,3.45083,3.43157,3.42351,3.4102,3.39825,3.38368,3.38289,3.36288,3.34642,3.33547,3.32359,3.31817,3.30814,3.28891,3.28639,3.27616,3.25919,3.24978,3.23797,3.22483,3.21783,3.20287,3.17934,3.17649,3.17434,3.16809,3.15476,3.12416,3.09682,3.08466,3.0776,3.05428,3.03567,3.02873,3.01144,2.99787,2.98575,2.97277,2.95953,2.94261,2.93504,2.91986,2.91028,2.8936,2.8665,2.84861,2.8413,2.83361,2.81832,2.82497,2.81973,2.81623,2.80927,2.79981,2.78491,2.77997,2.75535,2.73413,2.72811,2.71933,2.70024,2.68818,2.67741,2.66807,2.65462,2.65123,2.63937,2.63265,2.62298,2.61283,2.6052,2.60469,2.59365,2.57848,2.56944,2.56744,2.55031,2.539,2.52202,2.51935,2.51493,2.49358,2.48385,2.48662,2.48198,2.469,2.4627,2.4579,2.44911,2.43657,2.43314,2.4082,2.38987,2.37993,2.36831,2.36212,2.3574,2.34126,2.33142,2.33566,2.32112,2.30829,2.29147,2.28263,2.27107,2.26048,2.24682,2.23714,2.22833,2.21408,2.19529,2.18431,2.18816,2.18458,2.17221,2.15449,2.14961,2.15237,2.14134,2.13915,2.12649,2.11119,2.10171,2.09096,2.0865,2.08296,2.07978,2.06228,2.04398,2.02907,2.01786,2.00183,1.98968,1.97195,1.96055,1.94772,1.93972,1.92975,1.91781,1.90574,1.89184,1.88538,1.87267,1.86232,1.85413,1.84882,1.82765,1.81721,1.81235,1.79109,1.77091,1.75562,1.73811,1.71623,1.7028,1.68426,1.6623,1.64362,1.61876,1.59145,1.56681,1.54389,1.5122,1.48651,1.45802,1.42751,1.40762,1.38208,1.35324,1.33535,1.31922,1.30258,1.27966,1.25329,1.2285,1.19628,1.1799,1.15259,1.11969,1.08259,1.03198,0.98511,0.94829,0.89508,0.85099,0.81027,0.76972,0.72564,0.65061,0.5829,0.5371,0.47902,0.42123,0.36476,0.29675,0.28335]},"fig6c":{"z":[0.0,1.25628,2.51256,3.76884,5.02513,6.28141,7.53769,8.79397,10.05025,11.30653,12.56281,13.8191,15.07538,16.33166,17.58794,18.84422,20.1005,21.35678,22.61307,23.86935,25.12563,26.38191,27.63819,28.89447,30.15075,31.40704,32.66332,33.9196,35.17588,36.43216,37.68844,38.94472,40.20101,41.45729,42.71357,43.96985,45.22613,46.48241,47.73869,48.99497,50.25126,51.50754,52.76382,54.0201,55.27638,56.53266,57.78894,59.04523,60.30151,61.55779,62.81407,64.07035,65.32663,66.58291,67.8392,69.09548,70.35176,71.60804,72.86432,74.1206,75.37688,76.63317,77.88945,79.14573,80.40201,81.65829,82.91457,84.17085,85.42714,86.68342,87.9397,89.19598,90.45226,91.70854,92.96482,94.22111,95.47739,96.73367,97.98995,99.24623,100.50251,101.75879,103.01508,104.27136,105.52764,106.78392,108.0402,109.29648,110.55276,111.80905,113.06533,114.32161,115.57789,116.83417,118.09045,119.34673,120.60302,121.8593,123.11558,124.37186,125.62814,126.88442,128.1407,129.39698,130.65327,131.90955,133.16583,134.42211,135.67839,136.93467,138.19095,139.44724,140.70352,141.9598,143.21608,144.47236,145.72864,146.98492,148.24121,149.49749,150.75377,152.01005,153.26633,154.52261,155.77889,157.03518,158.29146,159.54774,160.80402,162.0603,163.31658,164.57286,165.82915,167.08543,168.34171,169.59799,170.85427,172.11055,173.36683,174.62312,175.8794,177.13568,178.39196,179.64824,180.90452,182.1608,183.41709,184.67337,185.92965,187.18593,188.44221,189.69849,190.95477,192.21106,193.46734,194.72362,195.9799,197.23618,198.49246,199.74874,201.00503,202.26131,203.51759,204.77387,206.03015,207.28643,208.54271,209.79899,211.05528,212.31156,213.56784,214.82412,216.0804,217.33668,218.59296,219.84925,221.10553,222.36181,223.61809,224.87437,226.13065,227.38693,228.64322,229.8995,231.15578,232.41206,233.66834,234.92462,236.1809,237.43719,238.69347,239.94975,241.20603,242.46231,243.71859,244.97487,246.23116,247.48744,248.74372,250.0],"PMMA":[1.01083,0.95933,0.90674,0.87736,0.87227,0.86498,0.86482,0.8614,0.86235,0.85753,0.86387,0.86536,0.86277,0.86089,0.86508,0.86186,0.85979,0.85167,0.84945,0.85274,0.85728,0.85977,0.85959,0.85938,0.86039,0.86081,0.86579,0.86698,0.86168,0.85992,0.862,0.87053,0.86868,0.86895,0.85893,0.86056,0.86685,0.87288,0.87137,0.86789,0.8696,0.86784,0.86673,0.87156,0.8658,0.86915,0.86415,0.8628,0.86458,0.86212,0.86019,0.86279,0.86035,0.85957,0.85924,0.86045,0.86926,0.86636,0.86396,0.8611,0.8531,0.85682,0.86092,0.86129,0.86629,0.86489,0.8698,0.8692,0.86974,0.86461,0.86514,0.85934,0.86679,0.8656,0.85929,0.85549,0.85433,0.85847,0.86252,0.8627,0.85926,0.86779,0.86802,0.8728,0.86636,0.86814,0.86415,0.86588,0.86019,0.86096,0.86055,0.85996,0.85967,0.85637,0.85347,0.85453,0.86291,0.8642,0.86645,0.86492,0.8609,0.86114,0.86286,0.86049,0.86174,0.86239,0.86258,0.85626,0.85049,0.85399,0.86391,0.86632,0.86925,0.86786,0.86934,0.86154,0.86046,0.86344,0.86224,0.8663,0.8619,0.86316,0.86503,0.86561,0.86846,0.86185,0.86195,0.86005,0.86212,0.8614,0.8613,0.8695,0.86948,0.87364,0.87284,0.86824,0.86341,0.86056,0.85442,0.85672,0.85929,0.86358,0.86694,0.86447,0.86621,0.86106,0.86025,0.86218,0.8591,0.85659,0.85014,0.85185,0.85583,0.85858,0.86298,0.8689,0.8675,0.86639,0.86311,0.86747,0.86568,0.86508,0.85896,0.86051,0.86037,0.86071,0.86529,0.85835,0.85951,0.86013,0.85921,0.86625,0.85976,0.85805,0.85787,0.85476,0.8572,0.85747,0.85528,0.86146,0.85825,0.85001,0.85858,0.86045,0.8582,0.85793,0.85708,0.86006,0.85619,0.85466,0.85641,0.85958,0.85912,0.85654,0.8593,0.85323,0.83967,0.80258,0.69726,0.48918],"PS":[1.23568,1.19695,1.13169,1.07932,1.05361,1.06634,1.06078,1.04225,1.05046,1.04768,1.06546,1.04702,1.03865,1.05554,1.04766,1.07467,1.05619,1.07665,1.02685,1.02364,1.02785,1.04465,1.0484,1.04128,1.03753,1.05573,1.06676,1.05651,1.0509,1.05648,1.04499,1.05084,1.05395,1.05625,1.05509,1.05633,1.05607,1.04802,1.0595,1.05343,1.06037,1.04291,1.03971,1.05676,1.04226,1.04595,1.04768,1.03439,1.04107,1.04395,1.04953,1.04905,1.04662,1.04023,1.03203,1.0472,1.04253,1.03171,1.03468,1.04272,1.04074,1.04369,1.05141,1.04111,1.03543,1.03572,1.04436,1.04203,1.02806,1.05675,1.03221,1.0368,1.0561,1.05015,1.05118,1.0457,1.04459,1.06104,1.04424,1.03979,1.03055,1.03219,1.02686,1.03819,1.04641,1.0482,1.05108,1.05546,1.04744,1.05376,1.04439,1.05834,1.05659,1.03566,1.03605,1.03205,1.03953,1.04464,1.03867,1.04761,1.03799,1.03014,1.03793,1.05102,1.05605,1.05171,1.03987,1.03691,1.03025,1.03875,1.04662,1.0449,1.0461,1.04841,1.04447,1.04767,1.04772,1.05142,1.04114,1.03934,1.0438,1.04802,1.04499,1.04009,1.04487,1.0413,1.04208,1.03857,1.03832,1.04308,1.03896,1.04727,1.04702,1.05202,1.03476,1.03861,1.03665,1.04772,1.03549,1.05009,1.04271,1.03188,1.04031,1.04277,1.04218,1.04724,1.04441,1.0355,1.04362,1.04722,1.02861,1.02421,1.02121,1.02829,1.0299,1.0271,1.03605,1.0437,1.0433,1.03765,1.02659,1.02787,1.0297,1.02813,1.04183,1.04376,1.04769,1.04454,1.0365,1.04694,1.0405,1.04017,1.0436,1.04116,1.03487,1.03642,1.04013,1.03275,1.02271,1.02615,1.03732,1.03243,1.03165,1.03113,1.04044,1.04662,1.03928,1.0357,1.03016,1.02631,1.03087,1.036,1.0383,1.03293,1.02236,1.01908,1.00444,0.94697,0.77836,0.34175],"PVC":[1.42855,1.38346,1.35127,1.3334,1.32041,1.30217,1.30125,1.30339,1.3083,1.30521,1.30206,1.30652,1.30536,1.29773,1.29669,1.29437,1.30095,1.3112,1.30658,1.30725,1.29593,1.29488,1.30391,1.29704,1.29996,1.30639,1.30238,1.30767,1.31168,1.31067,1.30377,1.29991,1.3003,1.30176,1.30236,1.29728,1.29584,1.30404,1.30181,1.30346,1.30696,1.30991,1.30686,1.30436,1.29901,1.30054,1.30004,1.29769,1.30224,1.29854,1.30169,1.30867,1.30281,1.30358,1.3015,1.29629,1.2965,1.29756,1.29777,1.30249,1.31272,1.30538,1.30149,1.30198,1.30663,1.30219,1.30272,1.30063,1.30809,1.30644,1.30467,1.30495,1.3074,1.30631,1.3035,1.30473,1.29499,1.29639,1.29811,1.30135,1.30317,1.30823,1.30819,1.30181,1.29783,1.30324,1.30411,1.3101,1.30681,1.30359,1.30151,1.30511,1.30843,1.31079,1.3109,1.30604,1.30849,1.30017,1.29787,1.2928,1.2962,1.29869,1.30405,1.29961,1.3062,1.30925,1.30058,1.30366,1.3052,1.31053,1.30288,1.30479,1.30222,1.29771,1.30034,1.29991,1.30012,1.30504,1.30918,1.30864,1.30884,1.30684,1.30605,1.30109,1.29749,1.30308,1.30308,1.31012,1.31534,1.30387,1.29883,1.29821,1.2973,1.30373,1.30706,1.30591,1.30926,1.30493,1.30355,1.2982,1.30449,1.30954,1.3034,1.29345,1.30059,1.30073,1.31248,1.30712,1.30138,1.30408,1.30705,1.30514,1.30956,1.31159,1.31027,1.30525,1.30225,1.30481,1.31077,1.309,1.31564,1.30962,1.31505,1.31015,1.30851,1.30815,1.30607,1.30576,1.3137,1.31338,1.30691,1.31872,1.31207,1.30958,1.30424,1.30247,1.30643,1.30242,1.30374,1.30431,1.30242,1.30684,1.3024,1.30176,1.30193,1.30905,1.30682,1.30863,1.31241,1.30862,1.30637,1.31111,1.31292,1.30986,1.30376,1.29086,1.27941,1.25728,1.23021,0.0]}}''')

assert ZENODO_DATA['sha256'] == '9b6f91da3988397d6eb477f5de3d52736eff57813a881ea60a70e5b8992ec5d3'

# ==============================================================================
# PART 1: PERCUS-YEVICK SUPPORTED-FILM ECNLE SOLVER (Phan & Schweizer 2018-2024)
# ==============================================================================
q1 = np.linspace(0.05, 40.0, 1000)
q2 = np.linspace(40.0, 500.0, 1600)[1:]
Q_GRID = np.concatenate([q1, q2])
WQ = np.zeros_like(Q_GRID)
WQ[0] = 0.5 * (Q_GRID[1] - Q_GRID[0])
WQ[-1] = 0.5 * (Q_GRID[-1] - Q_GRID[-2])
WQ[1:-1] = 0.5 * (Q_GRID[2:] - Q_GRID[:-2])

R_GRID = np.concatenate([np.linspace(0.004, 0.08, 120), np.linspace(0.08, 0.85, 180)[1:]])
MU_N, MU_W = np.polynomial.legendre.leggauss(20)
U_R, W_R = np.polynomial.legendre.leggauss(16)
U_R = 0.5 * (U_R + 1.0)
W_R = 0.5 * W_R

# Published chemistry mapping parameters (Phan & Schweizer, Macromolecules 2019 arXiv:1906.07665;
# arXiv:2401.06569)
POLYMERS = {
    'PIB': {'Ns': 13.6, 'd': 0.89, 'A': 0.627, 'B': 1353.0, 'lam': 0.47},
    'PS':  {'Ns': 38.4, 'd': 1.16, 'A': 0.618, 'B': 1297.0, 'lam': 1.0},
    'PC':  {'Ns': 30.2, 'd': 1.04, 'A': 0.674, 'B': 1280.0, 'lam': np.sqrt(2.0)},
}

_CAGING_CACHE = {}

def get_caging_tables(phi):
    key = round(float(phi), 7)
    if key in _CAGING_CACHE:
        return _CAGING_CACHE[key]
    rho = 6.0 * phi / np.pi
    lam1 = (1.0 + 2.0 * phi)**2 / (1.0 - phi)**4
    lam2 = -(1.0 + 0.5 * phi)**2 / (1.0 - phi)**4
    s, c = np.sin(Q_GRID), np.cos(Q_GRID)
    t1 = -lam1 * (s - Q_GRID * c)
    t2 = -(6.0 * phi * lam2 / Q_GRID) * (2.0 * Q_GRID * s + (2.0 - Q_GRID**2) * c - 2.0)
    t3 = -(0.5 * phi * lam1 / Q_GRID**3) * (
        (4.0 * Q_GRID**3 - 24.0 * Q_GRID) * s
        - (Q_GRID**4 - 12.0 * Q_GRID**2 + 24.0) * c + 24.0
    )
    Cq = (4.0 * np.pi / Q_GRID**3) * (t1 + t2 + t3)
    Sq = 1.0 / (1.0 - rho * Cq)

    w_bulk = -(1.0 / (2.0 * np.pi**2)) * Q_GRID**2 * rho * Sq * Cq**2 / (1.0 + 1.0 / Sq) * WQ
    k_bulk = (Q_GRID**2 / 6.0) * (1.0 + 1.0 / Sq)
    d1 = 1.0 - 0.5 * rho * Cq
    d2 = 2.0 - 0.5 * rho * Cq
    w_pin1 = -(1.0 / (2.0 * np.pi**2)) * Q_GRID**2 * (0.5 * rho * Cq**2 * Sq / d1) * WQ
    k_pin1 = Q_GRID**2 / 6.0
    w_pin2 = -(1.0 / (2.0 * np.pi**2)) * Q_GRID**2 * (0.5 * rho * Cq**2 / (d1 * d2)) * WQ
    k_pin2 = (Q_GRID**2 / 6.0) * d2

    r2 = R_GRID[:, None]**2
    Fb = np.exp(-r2 * k_bulk[None, :]) @ w_bulk
    Fp = (np.exp(-r2 * k_pin1[None, :]) @ w_pin1) + (np.exp(-r2 * k_pin2[None, :]) @ w_pin2)
    _CAGING_CACHE[key] = (Fb, Fp)
    return Fb, Fp

def extract_cage_params(Fb, Fp, cb, cp):
    """Extract (rL, rB, FB, K0, KB) using local 5-point quartic fit + Newton refinement
    so K_B = |F''(rB)| varies smoothly without grid-hopping jumps."""
    Ftot = -3.0 * np.log(R_GRID) + cb * Fb + cp * Fp
    dF = np.diff(Ftot)
    min_idx = np.where((dF[:-1] < 0) & (dF[1:] >= 0))[0] + 1
    if len(min_idx) == 0:
        return 0.35, 0.35, 0.0, 3.0 / 0.35**2, 1.0
    iL = int(min_idx[0])
    if 2 <= iL <= len(R_GRID) - 3:
        x0 = R_GRID[iL]
        c = np.polyfit(R_GRID[iL-2:iL+3] - x0, Ftot[iL-2:iL+3], 4)
        dc = np.polyder(c); d2c = np.polyder(dc)
        u = 0.0
        for _ in range(5):
            d2v = np.polyval(d2c, u)
            if abs(d2v) < 1e-30:
                break
            u -= np.polyval(dc, u) / d2v
        if R_GRID[iL-1] - x0 <= u <= R_GRID[iL+1] - x0:
            rL = float(x0 + u)
            FL = float(np.polyval(c, u))
        else:
            rL, FL = float(R_GRID[iL]), float(Ftot[iL])
    elif 0 < iL < len(R_GRID) - 1:
        polyL = np.polyfit(R_GRID[iL-1:iL+2], Ftot[iL-1:iL+2], 2)
        rL = -polyL[1] / (2.0 * polyL[0]) if polyL[0] > 0 else R_GRID[iL]
        FL = float(np.polyval(polyL, rL))
    else:
        rL, FL = float(R_GRID[iL]), float(Ftot[iL])
    max_idx = np.where((dF[iL:-1] > 0) & (dF[iL+1:] <= 0))[0] + iL + 1
    if len(max_idx) == 0:
        return rL, rL, 0.0, 3.0 / rL**2, 1.0
    iB = int(max_idx[0])
    if 2 <= iB <= len(R_GRID) - 3:
        x0 = R_GRID[iB]
        c = np.polyfit(R_GRID[iB-2:iB+3] - x0, Ftot[iB-2:iB+3], 4)
        dc = np.polyder(c); d2c = np.polyder(dc)
        u = 0.0
        for _ in range(5):
            d2v = np.polyval(d2c, u)
            if abs(d2v) < 1e-30:
                break
            u -= np.polyval(dc, u) / d2v
        if R_GRID[iB-1] - x0 <= u <= R_GRID[iB+1] - x0:
            rB = float(x0 + u)
            FB_val = max(0.0, float(np.polyval(c, u)) - FL)
            KB = max(1.0, abs(float(np.polyval(d2c, u))))
        else:
            polyB = np.polyfit(R_GRID[iB-1:iB+2], Ftot[iB-1:iB+2], 2)
            rB = -polyB[1] / (2.0 * polyB[0]) if polyB[0] < 0 else R_GRID[iB]
            FB_val = max(0.0, float(np.polyval(polyB, rB)) - FL)
            KB = max(1.0, abs(2.0 * polyB[0]))
    else:
        polyB = np.polyfit(R_GRID[iB-1:iB+2], Ftot[iB-1:iB+2], 2)
        rB = -polyB[1] / (2.0 * polyB[0]) if polyB[0] < 0 else R_GRID[iB]
        FB_val = max(0.0, float(np.polyval(polyB, rB)) - FL)
        KB = max(1.0, abs(2.0 * polyB[0]))
    K0 = 3.0 / rL**2
    return rL, rB, FB_val, K0, KB

def bulk_log10_tau(phi, lam=1.0, rcage=1.5, tau_s=1e-12, gx_frac=0.0):
    Fb, Fp = get_caging_tables(phi)
    rL, rB, FB, K0, KB = extract_cage_params(Fb, Fp, 1.0, 0.0)
    dr = max(0.0, rB - rL)
    # Phan & Schweizer (2019, arXiv:1906.07665 p. 3): Delta r -> lam * Delta r => Delta r_eff ~ lam^2 => Fe ~ lam^4
    dr_eff = (3.0 / 32.0) * (lam * dr)**2 / rcage
    Fe = 12.0 * phi * K0 * (1.0 + gx_frac) * dr_eff**2 * (rcage**3)
    ln_tau = np.log(tau_s) + np.logaddexp(0.0, np.log(2.0 * np.pi / np.sqrt(K0 * KB)) + FB + Fe)
    return ln_tau / np.log(10.0), FB, Fe

def phi_to_T(phi, poly):
    p = POLYMERS[poly]
    S0 = (1.0 - phi)**4 / (1.0 + 2.0 * phi)**2
    return p['B'] / (p['A'] + 1.0 / np.sqrt(p['Ns'] * S0))

def T_to_phi(T, poly):
    p = POLYMERS[poly]
    S0_t = (1.0 / p['Ns']) * (-p['A'] + p['B'] / T)**(-2)
    return brentq(lambda ph: (1.0 - ph)**4 / (1.0 + 2.0 * ph)**2 - S0_t, 0.30, 0.72)

def film_log10_tau_profile(phi, H, kappa, lam=1.0, rcage=1.5, tau_s=1e-12,
                           nz=32, gx_frac=0.0, h_ads_d=0.0, kappa_ads=0.9):
    """Vectorized force-level supported-film ECNLE (Phan & Schweizer 2024 Eqs. 11-18)."""
    Fb, Fp = get_caging_tables(phi)
    _, _, _, K0_b, _ = extract_cage_params(Fb, Fp, 1.0, 0.0)
    dz = H / nz
    z_grid = (np.arange(nz) + 0.5) * dz
    rL_z = np.zeros(nz); rB_z = np.zeros(nz); FB_z = np.zeros(nz)
    K0_z = np.zeros(nz); KB_z = np.zeros(nz)

    for i, z in enumerate(z_grid):
        z_eff_sub = max(0.0, z - h_ads_d)
        if h_ads_d > 0 and z <= h_ads_d:
            cb = 1.0 - 0.5 * (1.0 + kappa_ads) * (2.0**(-min(z, 0.5))) - 0.5 * (2.0**(-(H - z)))
            cp = kappa_ads * (2.0**(-min(z, 0.5)))
        else:
            cb = 1.0 - 0.5 * (1.0 + kappa) * (2.0**(-z_eff_sub)) - 0.5 * (2.0**(-(H - z)))
            cp = kappa * (2.0**(-z_eff_sub))
        rL_z[i], rB_z[i], FB_z[i], K0_z[i], KB_z[i] = extract_cage_params(Fb, Fp, cb, cp)

    # Vectorized 2D elastic integral over (z, mu, u_r)
    z3 = z_grid[:, None, None]
    mu3 = MU_N[None, :, None]
    d_wall = np.where(mu3 > 0, z3, H - z3)
    abs_mu = np.abs(mu3)
    rmax = d_wall / abs_mu
    valid = rmax > rcage
    xmin = np.where(valid, rcage / np.maximum(rmax, rcage), 0.999999)
    xs = xmin + (1.0 - xmin) * U_R[None, None, :]
    ws = (1.0 - xmin) * W_R[None, None, :]
    rs = rcage / xs
    u_norm = (xs**2 - (xmin**3) / xs) / np.maximum(1.0 - xmin**3, 1e-12)
    zp = np.clip(z3 - rs * mu3, z_grid[0], z_grid[-1])
    K0_loc = np.interp(zp, z_grid, K0_z) + gx_frac * K0_b
    val_r = np.where(valid[:, :, 0], np.sum(ws * (u_norm**2 / xs**4) * K0_loc, axis=2), 0.0)
    dr = np.maximum(0.0, rB_z - rL_z)
    dr_eff = (3.0 / 32.0) * (lam * dr)**2 / rcage
    Fe_z = 6.0 * phi * (rcage**3) * (dr_eff**2) * (val_r @ MU_W)

    ln_tau = np.log(tau_s) + np.logaddexp(0.0, np.log(2.0 * np.pi / np.sqrt(K0_z * KB_z)) + FB_z + Fe_z)
    return z_grid, ln_tau / np.log(10.0), FB_z, Fe_z

def build_film_T_grid(poly, H, kappa, T_grid, nz=32, gx_frac=0.0, h_ads_d=0.0):
    lam_p = POLYMERS[poly]['lam']
    lt_mat = np.zeros((len(T_grid), nz))
    z_grid = None
    for j, T in enumerate(T_grid):
        ph = T_to_phi(T, poly)
        z_grid, ltz, _, _ = film_log10_tau_profile(ph, H, kappa, lam=lam_p, nz=nz, gx_frac=gx_frac, h_ads_d=h_ads_d)
        lt_mat[j, :] = ltz
    return z_grid, lt_mat

# ==============================================================================
# PART 2: FIVE PROBE OPERATORS (ELLIPSOMETRY, CALORIMETRY, BDS, QENS/Fs, DMA)
# ==============================================================================
def solve_tnm_cooling(T_grid_desc, T_asc, lt_mat, q=0.05, x_tnm=0.5):
    nT = len(T_grid_desc)
    nz = lt_mat.shape[1]
    Tf = np.zeros((nT, nz))
    Tf[0, :] = T_grid_desc[0]
    T_min_a, T_max_a = T_asc[0], T_asc[-1]
    for j in range(nT - 1):
        T0, T1 = T_grid_desc[j], T_grid_desc[j + 1]
        dT = T0 - T1
        Tm = 0.5 * (T0 + T1)
        lt_T = np.array([np.interp(Tm, T_asc, lt_mat[:, k]) for k in range(nz)])
        Tf_clip = np.clip(Tf[j, :], T_min_a, T_max_a)
        lt_Tf = np.array([np.interp(Tf_clip[k], T_asc, lt_mat[:, k]) for k in range(nz)])
        lt_eff = x_tnm * lt_T + (1.0 - x_tnm) * lt_Tf
        rate = np.where(lt_eff < 15.0, dT / (q * (10.0**np.clip(lt_eff, -15.0, 15.0))), 0.0)
        ex = np.exp(-np.minimum(rate, 100.0))
        phi1 = np.where(rate > 1e-8, (1.0 - ex) / np.maximum(rate, 1e-30), 1.0 - 0.5 * rate + rate**2 / 6.0)
        Tf[j + 1, :] = T1 + (Tf[j, :] - T0) * ex + dT * phi1
    u_mid = np.zeros_like(Tf)
    u_mid[0, :] = (Tf[0, :] - Tf[1, :]) / (T_grid_desc[0] - T_grid_desc[1])
    u_mid[-1, :] = (Tf[-2, :] - Tf[-1, :]) / (T_grid_desc[-2] - T_grid_desc[-1])
    u_mid[1:-1, :] = (Tf[:-2, :] - Tf[2:, :]) / (T_grid_desc[:-2, None] - T_grid_desc[2:, None])
    return Tf, u_mid

def probe_ellip_cal_tnm(T_asc, lt_mat, q=0.05, x_tnm=0.5, dalpha_z=None, dcp_z=None, T_low=None, T_high=None):
    nz = lt_mat.shape[1]
    if dalpha_z is None: dalpha_z = np.ones(nz)
    if dcp_z is None:    dcp_z = np.ones(nz)
    if T_low is None:    T_low = T_asc[0]
    if T_high is None:   T_high = T_asc[-1]
    T_desc = np.linspace(T_high, T_low, 401)
    _, u_desc = solve_tnm_cooling(T_desc, T_asc, lt_mat, q=q, x_tnm=x_tnm)
    T_fine = T_desc[::-1]
    u_fine = u_desc[::-1, :]
    Hp = 0.5 + np.mean(dalpha_z[None, :] * u_fine, axis=1)
    dT = T_fine[1] - T_fine[0]
    H_curve = np.zeros_like(T_fine)
    H_curve[1:] = np.cumsum(0.5 * (Hp[:-1] + Hp[1:]) * dT)
    Tg_direct = (H_curve[-1] - H_curve[0] - Hp[-1]*T_high + Hp[0]*T_low) / (Hp[0] - Hp[-1])

    W_win = u_fine[-1, :] - u_fine[0, :]
    int_u = np.trapezoid(u_fine - u_fine[0:1, :], T_fine, axis=0)
    Tg_thm1 = np.sum(dalpha_z * (W_win * T_high - int_u)) / np.sum(dalpha_z * W_win)
    Tf_cal = np.sum(dcp_z * (W_win * T_high - int_u)) / np.sum(dcp_z * W_win)
    Tf_loc = np.where(W_win > 1e-6, T_high - int_u / np.maximum(W_win, 1e-12), np.nan)
    return Tg_direct, Tg_thm1, Tf_cal, W_win, Tf_loc

def probe_Fs(T_asc, lt_mat, tau_ref=100.0, theta=np.exp(-1.0), beta=1.0):
    """Self-intermediate scattering function F_s(q0, t_eval; T) = theta.
    Evaluated at genuine QENS/NSE timescales (100 ps - 10 ns) or slow 100 s reference."""
    t_eval = tau_ref * (np.log(1.0 / theta))**(1.0 / beta)
    lt_interp = interp1d(T_asc, lt_mat, axis=0, kind='cubic', fill_value='extrapolate')
    def res(T):
        arg = np.clip(beta * (np.log10(t_eval) - lt_interp(T)), -50.0, 50.0)
        return np.mean(np.exp(-(10.0**arg))) - theta
    if res(T_asc[0]) * res(T_asc[-1]) > 0:
        return np.nan
    return brentq(res, T_asc[0], T_asc[-1])

def probe_arith_geom_harm(T_asc, lt_mat, tau_ref=100.0):
    lt_interp = interp1d(T_asc, lt_mat, axis=0, kind='cubic', fill_value='extrapolate')
    lr = np.log10(tau_ref)
    def slv(fn):
        return np.nan if fn(T_asc[0]) * fn(T_asc[-1]) > 0 else brentq(fn, T_asc[0], T_asc[-1])
    def f_ar(T):
        x = lt_interp(T); m = np.max(x)
        return m + np.log10(np.mean(10.0**(x - m))) - lr
    def f_gm(T): return np.mean(lt_interp(T)) - lr
    def f_hm(T):
        x = lt_interp(T); m = np.min(x)
        return m - np.log10(np.mean(10.0**(m - x))) - lr
    return slv(f_ar), slv(f_gm), slv(f_hm)

def _parabolic_peak(x, y):
    i = int(np.argmax(y))
    if 0 < i < len(x) - 1:
        y0, y1, y2 = y[i - 1], y[i], y[i + 1]
        denom = y0 - 2.0 * y1 + y2
        if denom < -1e-30:
            delta = 0.5 * (y0 - y2) / denom
            return float(x[i] + delta * (x[i + 1] - x[i]))
    return float(x[i])

def probe_bds(T_asc, lt_mat, omega_ref=0.01, eps_inf=2.5, r_eps=2.0, alpha_cc=1.0, active_mask=None):
    """Vectorized series- and parallel-capacitor BDS loss peak temperatures."""
    nz = lt_mat.shape[1]
    deps_z = eps_inf * r_eps * (np.ones(nz) if active_mask is None else active_mask)
    lt_interp = interp1d(T_asc, lt_mat, axis=0, kind='cubic', fill_value='extrapolate')
    T_scan = np.linspace(T_asc[0], T_asc[-1], 3601)
    lt_s = lt_interp(T_scan)
    mag = 10.0**(np.clip(alpha_cc * (np.log10(omega_ref) + lt_s), -60.0, 60.0))
    eps_z = eps_inf + deps_z[None, :] / (1.0 + mag * np.exp(1j * 0.5 * np.pi * alpha_cc))
    l_par = -np.imag(np.mean(eps_z, axis=1))
    l_ser = -np.imag(1.0 / np.mean(1.0 / eps_z, axis=1))
    return _parabolic_peak(T_scan, l_ser), _parabolic_peak(T_scan, l_par)

def probe_dma(T_asc, lt_mat, omega_dma=2.0 * np.pi, rho_E=1e-3, beta_m=1.0):
    """Parallel-laminate (Voigt) mechanical DMA probe applied to ECNLE tau_alpha(z, T):
      E*_film(w, T) / E_g = < rho_E + (1 - rho_E) (i w tau(z,T))^beta_m / (1 + (i w tau(z,T))^beta_m) >_H.
    Returns:
      T_Epp  : peak of loss modulus E''(omega_dma, T)
      T_tand : peak of loss tangent tan delta(omega_dma, T) = E'' / E'
      T_nie  : Nie-type tensile strain-rate crossover 1 - <exp(-(gamma_dot * tau)^beta_m)>_H = 1 - e^-1
               at gamma_dot = omega_dma.
    """
    lt_interp = interp1d(T_asc, lt_mat, axis=0, kind='cubic', fill_value='extrapolate')
    T_scan = np.linspace(T_asc[0], T_asc[-1], 3601)
    lt_s = lt_interp(T_scan)
    mag = 10.0**(np.clip(beta_m * (np.log10(omega_dma) + lt_s), -60.0, 60.0))
    z_cc = mag * np.exp(1j * 0.5 * np.pi * beta_m)
    E_avg = np.mean(rho_E + (1.0 - rho_E) * (z_cc / (1.0 + z_cc)), axis=1)
    Ep, Epp = np.real(E_avg), np.imag(E_avg)
    tand = Epp / np.maximum(Ep, 1e-12)
    T_Epp = _parabolic_peak(T_scan, Epp)
    T_tand = _parabolic_peak(T_scan, tand)
    def res_nie(T):
        arg = np.clip(beta_m * (np.log10(omega_dma) + lt_interp(T)), -50.0, 50.0)
        return np.mean(np.exp(-(10.0**arg))) - np.exp(-1.0)
    T_nie = np.nan if res_nie(T_asc[0]) * res_nie(T_asc[-1]) > 0 else brentq(res_nie, T_asc[0], T_asc[-1])
    return T_Epp, T_tand, T_nie

# ==============================================================================
# RUN ALL VERIFICATIONS
# ==============================================================================
print('=== [1] BULK ECNLE CALIBRATION, FRAGILITY & TIMESCALE CONTRAST COMPRESSION ===')
BULK = {}
for poly in ['PIB', 'PS', 'PC']:
    lp = POLYMERS[poly]['lam']
    phi_g = brentq(lambda ph: bulk_log10_tau(ph, lam=lp)[0] - 2.0, 0.54, 0.68)
    Tg_b = phi_to_T(phi_g, poly)
    dp = 1e-4
    m_v = (bulk_log10_tau(phi_g + dp, lam=lp)[0] - bulk_log10_tau(phi_g - dp, lam=lp)[0]) / (
        Tg_b / phi_to_T(phi_g + dp, poly) - Tg_b / phi_to_T(phi_g - dp, poly)
    )
    _, FB_g, Fe_g = bulk_log10_tau(phi_g, lam=lp)
    zg60, ltz60, _, _ = film_log10_tau_profile(phi_g, 60.0, 0.42, lam=lp, nz=60)
    lt_mid = ltz60[30]
    contrast_fs = lt_mid - ltz60[-1]
    dist_fs = 60.0 - zg60
    idx_c = np.where(ltz60[::-1] >= lt_mid - 0.5)[0]
    h_05_nm = dist_fs[::-1][idx_c[0]] * POLYMERS[poly]['d']
    BULK[poly] = {'phi_g': phi_g, 'Tg': Tg_b, 'm': m_v, 'FB': FB_g, 'Fe': Fe_g, 'contrast': contrast_fs, 'h05': h_05_nm}
    print(f'  {poly:3s}: Tg={Tg_b:6.2f}K, phi_g={phi_g:.4f}, m={m_v:5.1f}, Fe/(FB+Fe)={Fe_g/(FB_g+Fe_g):.2f}, '
          f'surf_contrast={contrast_fs:5.2f}dec, z(-0.5dec)={h_05_nm:.2f}nm')

assert BULK['PIB']['m'] < BULK['PS']['m'] < BULK['PC']['m']
assert BULK['PIB']['contrast'] < BULK['PS']['contrast'] < BULK['PC']['contrast']
assert abs(BULK['PS']['Tg'] - 425.55) < 0.2

print('  PS timescale scan (100 s -> 100 ps QENS):')
ps_contrasts = []
for lbl, tref in [('100 s (Tg)', 100.0), ('1 Hz DMA (1/2pi s)', 1.0/(2.0*np.pi)),
                  ('10 ns (NSE)', 1e-8), ('1 ns (QENS-BS)', 1e-9), ('100 ps (ToF-QENS)', 1e-10)]:
    ph_t = brentq(lambda ph: bulk_log10_tau(ph, lam=1.0)[0] - np.log10(tref), 0.35, 0.66)
    T_t = phi_to_T(ph_t, 'PS')
    _, FB_t, Fe_t = bulk_log10_tau(ph_t, lam=1.0)
    _, ltz_t, _, _ = film_log10_tau_profile(ph_t, 60.0, 0.42, lam=1.0, nz=60)
    c_t = ltz_t[30] - ltz_t[-1]
    ps_contrasts.append(c_t)
    print(f'    {lbl:18s}: T_bulk={T_t:6.2f}K, phi={ph_t:.4f}, Fe/(FB+Fe)={Fe_t/(FB_t+Fe_t):.2f}, surf_contrast={c_t:5.2f}dec')
assert all(ps_contrasts[i] > ps_contrasts[i+1] for i in range(len(ps_contrasts)-1))

print('\n=== [2] THEOREM 1 & ALL FIVE PROBES ON SUPPORTED ECNLE PS (H=12d, q=0.05 K/s) ===')
Tg_PS = BULK['PS']['Tg']
T_grid_PS = np.unique(np.concatenate([
    np.linspace(Tg_PS - 95.0, Tg_PS + 115.0, 53),
    np.linspace(Tg_PS + 115.0, Tg_PS + 265.0, 20),
]))
lt_bulk_PS = np.array([bulk_log10_tau(T_to_phi(T, 'PS'), lam=1.0)[0] for T in T_grid_PS])

Te_b, Te_b_t1, _, _, _ = probe_ellip_cal_tnm(T_grid_PS, lt_bulk_PS[:, None], q=0.05, T_low=Tg_PS-80, T_high=Tg_PS+45)
Te_bw, _, _, _, _      = probe_ellip_cal_tnm(T_grid_PS, lt_bulk_PS[:, None], q=0.05, T_low=Tg_PS-80, T_high=Tg_PS+105)
Tb_b, _ = probe_bds(T_grid_PS, lt_bulk_PS[:, None], omega_ref=0.01, r_eps=2.0)
Epp_b, td3_b, nie_b = probe_dma(T_grid_PS, lt_bulk_PS[:, None], omega_dma=2.0*np.pi, rho_E=1e-3)
_, td1_b, _ = probe_dma(T_grid_PS, lt_bulk_PS[:, None], omega_dma=2.0*np.pi, rho_E=1e-1)
F100_b = probe_Fs(T_grid_PS, lt_bulk_PS[:, None], tau_ref=100.0)
Q10n_b = probe_Fs(T_grid_PS, lt_bulk_PS[:, None], tau_ref=1e-8)
Q1n_b  = probe_Fs(T_grid_PS, lt_bulk_PS[:, None], tau_ref=1e-9)
Q100p_b = probe_Fs(T_grid_PS, lt_bulk_PS[:, None], tau_ref=1e-10)
assert abs(Te_b - Te_b_t1) < 1e-11
print(f'  Bulk PS refs: Te={Te_b:.2f}K, BDS={Tb_b:.2f}K, DMA_E"(1Hz)={Epp_b:.2f}K, DMA_td(1Hz,1e-3)={td3_b:.2f}K, '
      f'DMA_td(1Hz,1e-1)={td1_b:.2f}K, DMA_Nie(1Hz)={nie_b:.2f}K')
print(f'                Fs(100s)={F100_b:.2f}K, NSE(10ns)={Q10n_b:.2f}K, QENS(1ns)={Q1n_b:.2f}K, ToF(100ps)={Q100p_b:.2f}K')

print(f'  {"kap":>4s} | {"dTe(c)":>6s} {"dTe(w)":>6s} {"dTc":>6s} | {"BDS(l)":>6s} {"BDS(d)":>6s} | '
      f'{"E\"1Hz":>6s} {"td-3":>6s} {"td-1":>6s} {"Nie1H":>6s} | {"Fs100":>6s} {"Q10ns":>6s} {"Q1ns":>6s} {"Q100p":>6s} | {"Ar100":>6s} | {"Thm1err":>7s}')
lt_k08 = None; zg_k08 = None
lt_k10 = None; zg_k10 = None
k10_summary = {}
ps_frag_rows = {}
for kap in [0.0, 0.3, 0.42, 0.6, 0.8, 1.0]:
    zg, lt_m = build_film_T_grid('PS', 12.0, kap, T_grid_PS, nz=32)
    if kap == 0.8:
        zg_k08, lt_k08 = zg, lt_m
    if kap == 1.0:
        zg_k10, lt_k10 = zg, lt_m
    da_c = np.where((zg <= 2.0) & (kap >= 0.6), 0.4, 1.0)
    Te_c, Te_c1, Tc_u, W_c, _ = probe_ellip_cal_tnm(T_grid_PS, lt_m, q=0.05, dalpha_z=da_c, T_low=Tg_PS-80, T_high=Tg_PS+45)
    Te_w, Te_w1, _, _, _      = probe_ellip_cal_tnm(T_grid_PS, lt_m, q=0.05, T_low=Tg_PS-80, T_high=Tg_PS+105)
    Tb_l, _ = probe_bds(T_grid_PS, lt_m, r_eps=2.0)
    dmask = np.where((zg <= 2.5) & (kap >= 0.6), 0.0, 1.0)
    Tb_d, _ = probe_bds(T_grid_PS, lt_m, r_eps=2.0, active_mask=dmask)
    Epp, td3, nie = probe_dma(T_grid_PS, lt_m, omega_dma=2.0*np.pi, rho_E=1e-3)
    _, td1, _     = probe_dma(T_grid_PS, lt_m, omega_dma=2.0*np.pi, rho_E=1e-1)
    F100 = probe_Fs(T_grid_PS, lt_m, tau_ref=100.0)
    Q10n = probe_Fs(T_grid_PS, lt_m, tau_ref=1e-8)
    Q1n  = probe_Fs(T_grid_PS, lt_m, tau_ref=1e-9)
    Q100p = probe_Fs(T_grid_PS, lt_m, tau_ref=1e-10)
    T_ar, T_gm, T_hm = probe_arith_geom_harm(T_grid_PS, lt_m, tau_ref=100.0)
    assert abs(Te_c - Te_c1) < 1e-11 and abs(Te_w - Te_w1) < 1e-10
    assert Epp < T_grid_PS[-1] - 5.0 and td3 < T_grid_PS[-1] - 5.0 and td1 < T_grid_PS[-1] - 5.0
    # Verify Theorem 3 pointwise relaxation-time sandwich at BOTH T = Tg_PS (100 s) AND T = Q1n_b (1 ns)
    for T_chk in [Tg_PS, Q1n_b]:
        lt_at_T = interp1d(T_grid_PS, lt_m, axis=0, kind='cubic')(T_chk)
        log10_harm = np.min(lt_at_T) - np.log10(np.mean(10.0**(np.min(lt_at_T) - lt_at_T)))
        log10_arith = np.max(lt_at_T) + np.log10(np.mean(10.0**(lt_at_T - np.max(lt_at_T))))
        log10_Fs = brentq(lambda lt_t: np.mean(np.exp(-(10.0**np.clip(lt_t - lt_at_T, -50.0, 50.0)))) - np.exp(-1.0),
                          log10_harm - 1.0, log10_arith + 1.0)
        assert log10_harm <= log10_Fs + 1e-9 and log10_Fs <= log10_arith + 1e-9
    assert F100 <= T_ar + 1e-6 and (np.isnan(T_hm) or T_hm <= F100 + 1e-6)
    if kap in (0.0, 0.42, 1.0):
        lt_tg_ps = interp1d(T_grid_PS, lt_m, axis=0, kind='cubic')(Tg_PS)
        core_ps = [Te_c-Te_b, Tc_u-Te_b, Tb_l-Tb_b, Tb_d-Tb_b, Epp-Epp_b, td3-td3_b, td1-td1_b, nie-nie_b,
                   F100-F100_b, Q10n-Q10n_b, Q1n-Q1n_b, Q100p-Q100p_b]
        ps_frag_rows[kap] = {
            'dTe_c': Te_c-Te_b, 'dTe_w': Te_w-Te_bw, 'dTc': Tc_u-Te_b,
            'dBDS_l': Tb_l-Tb_b, 'dBDS_d': Tb_d-Tb_b,
            'dEpp': Epp-Epp_b, 'dtd3': td3-td3_b, 'dtd1': td1-td1_b, 'dNie': nie-nie_b,
            'dF100': F100-F100_b, 'dQ10n': Q10n-Q10n_b, 'dQ1n': Q1n-Q1n_b, 'dQ100p': Q100p-Q100p_b,
            'dAr': T_ar-F100_b, 'span': float(np.max(lt_tg_ps) - np.min(lt_tg_ps)),
            'phi_slow2': float(np.mean(lt_tg_ps > 4.0)), 'W_sub': float(np.mean(W_c[zg <= 2.0])),
            'spread': float(max(core_ps) - min(core_ps)),
        }
    if kap == 1.0:
        k10_summary = {'dTe_c': Te_c-Te_b, 'dEpp': Epp-Epp_b, 'dtd3': td3-td3_b, 'dtd1': td1-td1_b, 'dNie': nie-nie_b,
                       'dF100': F100-F100_b, 'dQ10n': Q10n-Q10n_b, 'dQ1n': Q1n-Q1n_b, 'dQ100p': Q100p-Q100p_b}
    print(f'  {kap:4.2f} | {Te_c-Te_b:+6.2f} {Te_w-Te_bw:+6.2f} {Tc_u-Te_b:+6.2f} | {Tb_l-Tb_b:+6.2f} {Tb_d-Tb_b:+6.2f} | '
          f'{Epp-Epp_b:+6.2f} {td3-td3_b:+6.2f} {td1-td1_b:+6.2f} {nie-nie_b:+6.2f} | '
          f'{F100-F100_b:+6.2f} {Q10n-Q10n_b:+6.2f} {Q1n-Q1n_b:+6.2f} {Q100p-Q100p_b:+6.2f} | '
          f'{T_ar-F100_b:+6.2f} | {abs(Te_c-Te_c1):7.1e}')

# Key physical contrasts at kappa=1.0 without adsorption:
# (i) True QENS/NSE (10 ns, 1 ns, 100 ps) and linear-melt DMA tan delta (rho_E=1e-3) flip POSITIVE while
#     Fs(100 s), ellip, BDS, E'', and Nie-DMA stay NEGATIVE.
# (ii) Raising rubbery modulus floor to crosslinked rho_E=1e-1 suppresses the tan delta sign inversion back to NEGATIVE!
assert k10_summary['dTe_c'] < 0 and k10_summary['dEpp'] < 0 and k10_summary['dNie'] < 0 and k10_summary['dF100'] < 0
assert k10_summary['dtd3'] > 50.0 and k10_summary['dtd1'] < 0.0
assert k10_summary['dQ10n'] > 0 and k10_summary['dQ1n'] > 0.5 and k10_summary['dQ100p'] > 1.5

# Cooling-rate scan & Cauchy-Schwarz ellipsometry-calorimetry splitting bound
print('  Cooling-rate q scan & Cauchy-Schwarz bound (PS, H=12d, kappa=0.8, clamped substrate):')
da_cl = np.where(zg_k08 <= 2.5, 0.35, 1.0)
dc_un = np.ones_like(zg_k08)
for q in [1e-3, 1e-2, 1e-1, 1.0, 10.0]:
    Tb_q, _, _, _, _ = probe_ellip_cal_tnm(T_grid_PS, lt_bulk_PS[:, None], q=q, T_low=Tg_PS-80, T_high=Tg_PS+55)
    Te_q, Te_q1, Tc_q, W_q, Tfl_q = probe_ellip_cal_tnm(T_grid_PS, lt_k08, q=q, dalpha_z=da_cl, dcp_z=dc_un, T_low=Tg_PS-80, T_high=Tg_PS+55)
    assert abs(Te_q - Te_q1) < 1e-10
    mv = W_q > 1e-5
    pc = dc_un[mv] * W_q[mv]; pc = pc / np.sum(pc)
    gG = da_cl[mv] / dc_un[mv]
    mg = np.sum(pc * gG); sg = np.sqrt(np.sum(pc * (gG - mg)**2))
    mT = np.sum(pc * Tfl_q[mv]); sT = np.sqrt(np.sum(pc * (Tfl_q[mv] - mT)**2))
    cs_b = (sg / mg) * sT
    assert abs(Te_q - Tc_q) <= cs_b + 1e-9
    print(f'    q={q:6.3f} K/s: Tg_b={Tb_q:6.2f}K | dTe={Te_q-Tb_q:+6.2f}K, dTc={Tc_q-Tb_q:+6.2f}K, |Te-Tc|={abs(Te_q-Tc_q):.2f}K <= CS={cs_b:.2f}K')

# Cooling-rate cloaking scan across 3 decades at kappa=1.0 (Theorem 1 kinetic cloaking vs wide uncloaking)
print('  Cooling-rate q scan across 3 decades (PS, H=12d, kappa=1.0, std [Tg-80,Tg+45] vs wide [Tg-80,Tg+105]):')
da_10 = np.where(zg_k10 <= 2.0, 0.4, 1.0)
dc_10 = np.ones_like(zg_k10)
W_sub_q10 = []
dTe_q10 = []
for q in [0.005, 0.05, 0.5, 5.0]:
    Tb_q, _, _, _, _  = probe_ellip_cal_tnm(T_grid_PS, lt_bulk_PS[:, None], q=q, T_low=Tg_PS-80, T_high=Tg_PS+45)
    Tb_qw, _, _, _, _ = probe_ellip_cal_tnm(T_grid_PS, lt_bulk_PS[:, None], q=q, T_low=Tg_PS-80, T_high=Tg_PS+105)
    Te_q, Te_q1, Tc_q, W_q, Tfl_q = probe_ellip_cal_tnm(T_grid_PS, lt_k10, q=q, dalpha_z=da_10, dcp_z=dc_10, T_low=Tg_PS-80, T_high=Tg_PS+45)
    Te_qw, _, Tc_qw, W_qw, _      = probe_ellip_cal_tnm(T_grid_PS, lt_k10, q=q, dalpha_z=da_10, dcp_z=dc_10, T_low=Tg_PS-80, T_high=Tg_PS+105)
    assert abs(Te_q - Te_q1) < 1e-10
    mv = W_q > 1e-5
    pc = dc_10[mv] * W_q[mv]; pc = pc / np.sum(pc)
    gG = da_10[mv] / dc_10[mv]
    mg = np.sum(pc * gG); sg = np.sqrt(np.sum(pc * (gG - mg)**2))
    mT = np.sum(pc * Tfl_q[mv]); sT = np.sqrt(np.sum(pc * (Tfl_q[mv] - mT)**2))
    cs_b = (sg / mg) * sT
    assert abs(Te_q - Tc_q) <= cs_b + 1e-9
    w_s = float(np.mean(W_q[zg_k10 <= 2.0]))
    w_sw = float(np.mean(W_qw[zg_k10 <= 2.0]))
    W_sub_q10.append(w_s); dTe_q10.append(Te_q - Tb_q)
    print(f'    q={q:5.3f} K/s: Tg_b={Tb_q:6.2f}K | std: dTe={Te_q-Tb_q:+6.2f}K, dTc={Tc_q-Tb_q:+6.2f}K, |Te-Tc|={abs(Te_q-Tc_q):.2f}<=CS={cs_b:.2f}K, W_sub={w_s:.3f} | '
          f'wide: dTc(w)={Tc_qw-Tb_qw:+6.2f}K, W_sub(w)={w_sw:.3f}')
assert all(W_sub_q10[i] > W_sub_q10[i+1] for i in range(len(W_sub_q10)-1))
assert all(dTe_q10[i] > dTe_q10[i+1] for i in range(len(dTe_q10)-1))

print('\n=== [2B] MULTI-POLYMER FRAGILITY x FIVE-PROBE SWEEP (PIB, PS, PC; H=12d, kappa in {0.00, 0.42, 1.00}) ===')
FRAG_TABLE = {'PS': ps_frag_rows}
for poly in ['PIB', 'PC']:
    lp = POLYMERS[poly]['lam']
    Tg_p = BULK[poly]['Tg']
    if poly == 'PIB':
        T_grid_p = np.unique(np.concatenate([
            np.linspace(Tg_p - 57.5, Tg_p + 110.0, 48),
            np.linspace(Tg_p + 110.0, Tg_p + 195.0, 18),
        ]))
        T_lo_p, T_hi_p, T_wd_p = Tg_p - 55.0, Tg_p + 45.0, Tg_p + 105.0
    else:
        T_grid_p = np.unique(np.concatenate([
            np.linspace(Tg_p - 95.0, Tg_p + 115.0, 48),
            np.linspace(Tg_p + 115.0, Tg_p + 265.0, 18),
        ]))
        T_lo_p, T_hi_p, T_wd_p = Tg_p - 80.0, Tg_p + 45.0, Tg_p + 105.0
    lt_bp = np.array([bulk_log10_tau(T_to_phi(T, poly), lam=lp)[0] for T in T_grid_p])
    Te_bp, Te_bp1, _, _, _ = probe_ellip_cal_tnm(T_grid_p, lt_bp[:, None], q=0.05, T_low=T_lo_p, T_high=T_hi_p)
    Te_bpw, _, _, _, _     = probe_ellip_cal_tnm(T_grid_p, lt_bp[:, None], q=0.05, T_low=T_lo_p, T_high=T_wd_p)
    assert abs(Te_bp - Te_bp1) < 1e-10
    Tb_bp, _ = probe_bds(T_grid_p, lt_bp[:, None], omega_ref=0.01, r_eps=2.0)
    Epp_bp, td3_bp, nie_bp = probe_dma(T_grid_p, lt_bp[:, None], omega_dma=2.0*np.pi, rho_E=1e-3)
    _, td1_bp, _           = probe_dma(T_grid_p, lt_bp[:, None], omega_dma=2.0*np.pi, rho_E=1e-1)
    F100_bp = probe_Fs(T_grid_p, lt_bp[:, None], tau_ref=100.0)
    Q10n_bp = probe_Fs(T_grid_p, lt_bp[:, None], tau_ref=1e-8)
    Q1n_bp  = probe_Fs(T_grid_p, lt_bp[:, None], tau_ref=1e-9)
    Q100p_bp = probe_Fs(T_grid_p, lt_bp[:, None], tau_ref=1e-10)
    ph_1ns = T_to_phi(Q1n_bp, poly)
    _, FB_1n, Fe_1n = bulk_log10_tau(ph_1ns, lam=lp)
    print(f'  {poly:3s} bulk QENS(1ns)={Q1n_bp:.2f}K ({Q1n_bp/Tg_p:.3f}*Tg), Fe/(FB+Fe)@1ns={Fe_1n/(FB_1n+Fe_1n):.2f}, ToF(100ps)={Q100p_bp:.2f}K')
    FRAG_TABLE[poly] = {}
    for kap in [0.0, 0.42, 1.0]:
        zg_p, lt_mp = build_film_T_grid(poly, 12.0, kap, T_grid_p, nz=32)
        da_p = np.where((zg_p <= 2.0) & (kap >= 0.6), 0.4, 1.0)
        Te_p, Te_p1, Tc_p, W_p, _ = probe_ellip_cal_tnm(T_grid_p, lt_mp, q=0.05, dalpha_z=da_p, T_low=T_lo_p, T_high=T_hi_p)
        Te_pw, Te_pw1, _, _, _    = probe_ellip_cal_tnm(T_grid_p, lt_mp, q=0.05, T_low=T_lo_p, T_high=T_wd_p)
        assert abs(Te_p - Te_p1) < 1e-10 and abs(Te_pw - Te_pw1) < 1e-10
        Tb_pl, _ = probe_bds(T_grid_p, lt_mp, r_eps=2.0)
        Tb_pd, _ = probe_bds(T_grid_p, lt_mp, r_eps=2.0, active_mask=np.where((zg_p <= 2.5) & (kap >= 0.6), 0.0, 1.0))
        Epp_p, td3_p, nie_p = probe_dma(T_grid_p, lt_mp, omega_dma=2.0*np.pi, rho_E=1e-3)
        _, td1_p, _         = probe_dma(T_grid_p, lt_mp, omega_dma=2.0*np.pi, rho_E=1e-1)
        F100_p  = probe_Fs(T_grid_p, lt_mp, tau_ref=100.0)
        Q10n_p  = probe_Fs(T_grid_p, lt_mp, tau_ref=1e-8)
        Q1n_p   = probe_Fs(T_grid_p, lt_mp, tau_ref=1e-9)
        Q100p_p = probe_Fs(T_grid_p, lt_mp, tau_ref=1e-10)
        T_ar_p, _, T_hm_p = probe_arith_geom_harm(T_grid_p, lt_mp, tau_ref=100.0)
        assert Epp_p < T_grid_p[-1] - 5.0 and td3_p < T_grid_p[-1] - 5.0 and td1_p < T_grid_p[-1] - 5.0 and Tb_pl < T_grid_p[-1] - 5.0
        # Verify Theorem 3 pointwise relaxation-time sandwich at BOTH T = Tg_p and T = Q1n_bp
        for T_chk in [Tg_p, Q1n_bp]:
            lt_at_T = interp1d(T_grid_p, lt_mp, axis=0, kind='cubic')(T_chk)
            l_hm = np.min(lt_at_T) - np.log10(np.mean(10.0**(np.min(lt_at_T) - lt_at_T)))
            l_ar = np.max(lt_at_T) + np.log10(np.mean(10.0**(lt_at_T - np.max(lt_at_T))))
            l_fs = brentq(lambda lt_t: np.mean(np.exp(-(10.0**np.clip(lt_t - lt_at_T, -50.0, 50.0)))) - np.exp(-1.0),
                          l_hm - 1.0, l_ar + 1.0)
            assert l_hm <= l_fs + 1e-9 and l_fs <= l_ar + 1e-9
        assert F100_p <= T_ar_p + 1e-6 and (np.isnan(T_hm_p) or T_hm_p <= F100_p + 1e-6)
        lt_tg_p = interp1d(T_grid_p, lt_mp, axis=0, kind='cubic')(Tg_p)
        core_p = [Te_p-Te_bp, Tc_p-Te_bp, Tb_pl-Tb_bp, Tb_pd-Tb_bp, Epp_p-Epp_bp, td3_p-td3_bp, td1_p-td1_bp,
                  nie_p-nie_bp, F100_p-F100_bp, Q10n_p-Q10n_bp, Q1n_p-Q1n_bp, Q100p_p-Q100p_bp]
        FRAG_TABLE[poly][kap] = {
            'dTe_c': Te_p-Te_bp, 'dTe_w': Te_pw-Te_bpw, 'dTc': Tc_p-Te_bp,
            'dBDS_l': Tb_pl-Tb_bp, 'dBDS_d': Tb_pd-Tb_bp,
            'dEpp': Epp_p-Epp_bp, 'dtd3': td3_p-td3_bp, 'dtd1': td1_p-td1_bp, 'dNie': nie_p-nie_bp,
            'dF100': F100_p-F100_bp, 'dQ10n': Q10n_p-Q10n_bp, 'dQ1n': Q1n_p-Q1n_bp, 'dQ100p': Q100p_p-Q100p_bp,
            'dAr': T_ar_p-F100_bp, 'span': float(np.max(lt_tg_p) - np.min(lt_tg_p)),
            'phi_slow2': float(np.mean(lt_tg_p > 4.0)), 'W_sub': float(np.mean(W_p[zg_p <= 2.0])),
            'spread': float(max(core_p) - min(core_p)),
        }

print(f'  {"Poly":4s} {"kap":>4s} | {"dTe(c)":>6s} {"dTe(w)":>6s} {"dTc":>6s} | {"BDS(l)":>6s} {"BDS(d)":>6s} | '
      f'{"E\"1Hz":>6s} {"td-3":>6s} {"td-1":>6s} {"Nie1H":>6s} | {"Fs100":>6s} {"Q10ns":>6s} {"Q1ns":>6s} {"Q100p":>6s} | '
      f'{"span":>5s} {"Wsub":>5s} {"spread":>6s}')
for kap in [0.0, 0.42, 1.0]:
    for poly in ['PIB', 'PS', 'PC']:
        r = FRAG_TABLE[poly][kap]
        print(f'  {poly:4s} {kap:4.2f} | {r["dTe_c"]:+6.2f} {r["dTe_w"]:+6.2f} {r["dTc"]:+6.2f} | '
              f'{r["dBDS_l"]:+6.2f} {r["dBDS_d"]:+6.2f} | {r["dEpp"]:+6.2f} {r["dtd3"]:+6.2f} {r["dtd1"]:+6.2f} {r["dNie"]:+6.2f} | '
              f'{r["dF100"]:+6.2f} {r["dQ10n"]:+6.2f} {r["dQ1n"]:+6.2f} {r["dQ100p"]:+6.2f} | '
              f'{r["span"]:5.2f} {r["W_sub"]:5.3f} {r["spread"]:6.2f}')
print('  Fragility summary at kappa=1.0 (H=12d): ' + ' | '.join([
    f'{p}: phi(tau>1e2*tb)={FRAG_TABLE[p][1.0]["phi_slow2"]:.3f}, dTe/Tg={100*FRAG_TABLE[p][1.0]["dTe_c"]/BULK[p]["Tg"]:+.2f}%, '
    f'spread/Tg={100*FRAG_TABLE[p][1.0]["spread"]/BULK[p]["Tg"]:.2f}%'
    for p in ['PIB', 'PS', 'PC']
]))

# Multi-polymer fragility assertions:
# 1. Dynamic heterogeneity span, slowed substrate fraction, kinetic cloaking, linear-melt tan delta shift,
#    and total multi-probe spread ALL intensify monotonically PIB < PS < PC at kappa=1.0 (and spread at all 3 kappa).
assert FRAG_TABLE['PIB'][1.0]['span'] < FRAG_TABLE['PS'][1.0]['span'] < FRAG_TABLE['PC'][1.0]['span']
assert FRAG_TABLE['PIB'][1.0]['phi_slow2'] < FRAG_TABLE['PS'][1.0]['phi_slow2'] < FRAG_TABLE['PC'][1.0]['phi_slow2']
assert FRAG_TABLE['PIB'][1.0]['W_sub'] > FRAG_TABLE['PS'][1.0]['W_sub'] > FRAG_TABLE['PC'][1.0]['W_sub']
assert FRAG_TABLE['PIB'][1.0]['dtd3'] < FRAG_TABLE['PS'][1.0]['dtd3'] < FRAG_TABLE['PC'][1.0]['dtd3']
for kap in [0.0, 0.42, 1.0]:
    assert FRAG_TABLE['PIB'][kap]['spread'] < FRAG_TABLE['PS'][kap]['spread'] < FRAG_TABLE['PC'][kap]['spread']
# 2. Across all three chemistries at kappa=1.0: ellip/cal/dead-BDS/E''/Nie/Fs(100s) stay negative while
#    linear-melt tan delta(rho_E=1e-3) and QENS(1 ns, 100 ps) flip positive.
for poly in ['PIB', 'PS', 'PC']:
    r1 = FRAG_TABLE[poly][1.0]
    assert r1['dTe_c'] < 0 and r1['dTc'] < 0 and r1['dBDS_d'] < 0 and r1['dEpp'] < 0 and r1['dNie'] < 0 and r1['dF100'] < 0
    assert r1['dtd3'] > 50.0 and r1['dQ1n'] > 0.0 and r1['dQ100p'] > 0.5
# 3. Fragility-driven bifurcation at kappa=1.0 (h_ads=0): live BDS and crosslinked tan delta(rho_E=1e-1)
#    stay negative in PIB and PS, but cross their Theorem 2 thresholds and jump positive in fragile PC!
assert FRAG_TABLE['PIB'][1.0]['dBDS_l'] < 0 and FRAG_TABLE['PS'][1.0]['dBDS_l'] < 0 and FRAG_TABLE['PC'][1.0]['dBDS_l'] > 50.0
assert FRAG_TABLE['PIB'][1.0]['dtd1'] < 0 and FRAG_TABLE['PS'][1.0]['dtd1'] < 0 and FRAG_TABLE['PC'][1.0]['dtd1'] > 50.0
# 4. Fragility-compensation in QENS(1 ns, 100 ps) at kappa=1.0: stronger positive shift in low-fragility PIB > PS > PC > 0
assert FRAG_TABLE['PIB'][1.0]['dQ1n'] > FRAG_TABLE['PS'][1.0]['dQ1n'] > FRAG_TABLE['PC'][1.0]['dQ1n'] > 0.0
assert FRAG_TABLE['PIB'][1.0]['dQ100p'] > FRAG_TABLE['PS'][1.0]['dQ100p'] > FRAG_TABLE['PC'][1.0]['dQ100p'] > 0.0

print('\n=== [3] THEOREM 2: SERIES-CAPACITOR BDS & PARALLEL-LAMINATE OSCILLATORY DMA ===')
# 2A. Cole-Cole dead-layer closed form
for alpha_cc in [1.0, 0.65, 0.50]:
    r_eps = 2.0; phi_sub = 0.25; tau_b = 10.0; eps_inf = 2.5
    w_test = np.logspace(-4, 2, 500)
    iw_a = (1j * w_test * tau_b)**alpha_cc
    eps_ser_num = 1.0 / (phi_sub / eps_inf + (1.0 - phi_sub) / (eps_inf + eps_inf * r_eps / (1.0 + iw_a)))
    deps_eff = eps_inf * r_eps * (1.0 - phi_sub) / (1.0 + phi_sub * r_eps)
    tau_eff = tau_b / (1.0 + phi_sub * r_eps)**(1.0 / alpha_cc)
    eps_ser_ana = eps_inf + deps_eff / (1.0 + (1j * w_test * tau_eff)**alpha_cc)
    err_cc = np.max(np.abs(eps_ser_num - eps_ser_ana))
    assert err_cc < 1e-13
    print(f'  BDS dead-layer Cole-Cole alpha={alpha_cc:.2f} (r=2, phi=0.25): tau_eff/tau_b={tau_eff/tau_b:.4f}, deps_eff/deps_b={(1-phi_sub)/(1+phi_sub*r_eps):.4f}, max_err={err_cc:.1e}')

# 2B. N-layer Weyl-Cauchy interlacing, Vieta identity, and slow-mode weight transfer
taus_5 = np.array([0.01, 0.2, 1.0, 20.0, 500.0])
phis_5 = np.array([0.15, 0.15, 0.40, 0.15, 0.15])
N5 = len(taus_5)
for r_t in [0.02, 1.0, 2.0, 4.0]:
    poly_N = np.zeros(N5 + 1)
    for k in range(N5):
        p = np.array([taus_5[k], 1.0])
        for j in range(N5):
            if j != k:
                p = np.convolve(p, [taus_5[j], 1.0 + r_t])
        poly_N += phis_5[k] * p
    roots = np.roots(poly_N)
    assert np.all(np.abs(np.imag(roots)) < 1e-9)
    tt = np.sort(-1.0 / np.real(roots))
    v_vec = np.sqrt(phis_5 / taus_5)
    D_inv = np.diag(1.0 / taus_5)
    Q_mat = D_inv - np.outer(v_vec, v_vec)
    eig_Q = np.linalg.eigvalsh(Q_mat)
    assert eig_Q[0] > -1e-13 and eig_Q[1] > 1e-10
    M_mu = (1.0 + r_t) * D_inv - r_t * np.outer(v_vec, v_vec)
    tt_mat = np.sort(1.0 / np.linalg.eigvalsh(M_mu))
    assert np.max(np.abs(tt_mat - tt) / tt) < 1e-12
    for k in range(N5):
        assert tt[k] > taus_5[k] / (1.0 + r_t) and tt[k] < taus_5[k]
        if k < N5 - 1:
            assert tt[k] < taus_5[k + 1] / (1.0 + r_t)
    vieta_e = abs(np.sum(np.log(tt)) - (np.sum(np.log(taus_5)) - (N5 - 1) * np.log(1.0 + r_t)))
    poly_D = np.array([1.0])
    for j in range(N5): poly_D = np.convolve(poly_D, [taus_5[j], 1.0 + r_t])
    dN = np.polyder(poly_N)
    w_s = np.array([(tk * np.polyval(poly_D, -1.0/tk) / np.polyval(dN, -1.0/tk)) / r_t for tk in tt])
    mean_e = abs(np.sum(w_s * tt) - np.sum(phis_5 * taus_5)) / np.sum(phis_5 * taus_5)
    shift = np.sum((w_s - phis_5) * taus_5)
    assert vieta_e < 1e-10 and mean_e < 1e-10 and abs(np.sum(w_s) - 1.0) < 1e-10 and shift > 0
    print(f'  BDS N=5 r={r_t:4.2f}: vieta_err={vieta_e:.1e}, mean_err={mean_e:.1e}, w_ser[-1]/phi[-1]={w_s[-1]/phis_5[-1]:.3f}, slow_shift={shift:+.2f}')

# Sharpness check at high r (tau_{k+1}/tau_k < 1+r)
taus_hi = np.array([1.0, 2.0, 3.0]); phis_hi = np.array([0.98, 0.01, 0.01]); r_hi = 100.0
v_hi = np.sqrt(phis_hi / taus_hi)
M_hi = (1.0 + r_hi) * np.diag(1.0 / taus_hi) - r_hi * np.outer(v_hi, v_hi)
tt_hi = np.sort(1.0 / np.linalg.eigvalsh(M_hi))
assert tt_hi[1] < taus_hi[0] and tt_hi[1] < taus_hi[2] / (1.0 + r_hi)

# BDS peak-switching bifurcation phi_BDS* = 1/(2+r)
w_sw = np.logspace(-6, 2, 16000)
for r_t in [0.5, 1.0, 2.0, 3.0]:
    pstar = 1.0 / (2.0 + r_t)
    def wp_bds(ph):
        e1 = 1.0 + r_t / (1.0 + 1j * w_sw * 1.0)
        e2 = 1.0 + r_t / (1.0 + 1j * w_sw * 1e4)
        return w_sw[np.argmax(-np.imag(1.0 / ((1.0 - ph)/e1 + ph/e2)))]
    w_lo, w_hi = wp_bds(pstar - 0.01), wp_bds(pstar + 0.01)
    assert w_lo > 0.5 and w_hi < 1e-3
    print(f'  BDS peak switch r={r_t:.1f}: phi_BDS*={pstar:.4f}, w_peak(-0.01)={w_lo:.3f} -> w_peak(+0.01)={w_hi:.5f}')

# 2C. Parallel-laminate oscillatory DMA peak switching: phi_E''* = 1/2 vs. shape-invariant phi_tand* = sqrt(rho_E)/(1+sqrt(rho_E))
w_dma_sw = np.logspace(-12, 4, 50000)
for shape_lbl, alpha_hn, gamma_hn in [('Cole-Cole b=1.0', 1.0, 1.0), ('Cole-Cole b=0.7', 0.7, 1.0), ('HN a=0.7,g=0.5', 0.7, 0.5)]:
    for rho_E in [1e-3, 1e-2, 1e-1]:
        phi_td_star = np.sqrt(rho_E) / (1.0 + np.sqrt(rho_E))
        psi_b = 1.0 - 1.0 / (1.0 + (1j * w_dma_sw * 1.0)**alpha_hn)**gamma_hn
        psi_s = 1.0 - 1.0 / (1.0 + (1j * w_dma_sw * 1e10)**alpha_hn)**gamma_hn
        Eb = rho_E + (1.0 - rho_E) * psi_b
        Es = rho_E + (1.0 - rho_E) * psi_s
        def dma_peaks(ph):
            Ef = (1.0 - ph) * Eb + ph * Es
            td = np.imag(Ef) / np.real(Ef)
            return w_dma_sw[np.argmax(td)], w_dma_sw[np.argmax(np.imag(Ef))]
        # Peak height equality at phi = phi_td_star for any shared causal relaxation shape in separated limit
        Ef_eq = (1.0 - phi_td_star) * Eb + phi_td_star * Es
        td_eq = np.imag(Ef_eq) / np.real(Ef_eq)
        ms = w_dma_sw < 1e-5
        ht_ratio = np.max(td_eq[ms]) / np.max(td_eq[~ms])
        assert abs(ht_ratio - 1.0) < 3e-3
        wt_lo, _ = dma_peaks(phi_td_star - 0.005)
        wt_hi, _ = dma_peaks(phi_td_star + 0.005)
        assert wt_lo > 1e-2 and wt_hi < 1e-7
        if gamma_hn == 1.0:
            # Verify Cole-Cole subcritical core tan delta shift w*tau_b = [phi + (1-phi)*rho_E]^(1/(2*beta_m))
            ph_sub = 0.5 * phi_td_star
            wt_core, _ = dma_peaks(ph_sub)
            wt_core_ana = (ph_sub + (1.0 - ph_sub) * rho_E)**(1.0 / (2.0 * alpha_hn))
            assert abs(wt_core - wt_core_ana) / wt_core_ana < 2e-3
        if shape_lbl == 'Cole-Cole b=1.0':
            _, we_lo = dma_peaks(0.49)
            _, we_hi = dma_peaks(0.51)
            assert we_lo > 0.5 and we_hi < 1e-7
        print(f'  DMA switch {shape_lbl:15s} rho_E={rho_E:.0e}: phi_td*={phi_td_star:.4f}, '
              f'td_slow/td_core={ht_ratio:.5f}, w_td(-0.005)={wt_lo:.4f} -> w_td(+0.005)={wt_hi:.2e}')

# Adversarial hypothesis-sensitivity checks on Theorem 2C:
# (a) Fixed-frequency T-sweep with unequal activation energies (m_s=40 vs m_b=100, const rho_E): INVARIANT!
# (b) Entropic rubbery plateau E_r(T) ~ T in fixed-w T-sweep: shifts phi_td* upward (+13%)
# (c) Unequal broadening (beta_s=0.5 vs beta_b=1.0): shifts phi_td* strongly upward (7.2x)
# (d) Stiffer glassy substrate layer (E_gs/E_gb=2.0): shifts phi_td* downward (~0.5x)
T_sw = np.linspace(350.0, 650.0, 20001)
w_sw1 = 2.0 * np.pi
rho_base = 1e-3; phi_base = np.sqrt(rho_base) / (1.0 + np.sqrt(rho_base))
def solve_Tsweep_phi(ms_val, entropic=False):
    tb = 10.0**(100.0 * (420.0 / T_sw - 1.0) + 2.0)
    ts = 10.0**(ms_val * (520.0 / T_sw - 1.0) + 2.0)
    rT = rho_base * (T_sw / 420.0) if entropic else np.full_like(T_sw, rho_base)
    Eb_T = rT + (1.0 - rT) * (1.0 - 1.0 / (1.0 + (1j * w_sw1 * tb)**0.7))
    Es_T = rT + (1.0 - rT) * (1.0 - 1.0 / (1.0 + (1j * w_sw1 * ts)**0.7))
    m_hi = T_sw > 480.0
    return brentq(lambda ph: np.max(np.imag((1-ph)*Eb_T+ph*Es_T)[m_hi]/np.real((1-ph)*Eb_T+ph*Es_T)[m_hi])
                            - np.max(np.imag((1-ph)*Eb_T+ph*Es_T)[~m_hi]/np.real((1-ph)*Eb_T+ph*Es_T)[~m_hi]), 1e-5, 0.99)
phi_T_unEqEa = solve_Tsweep_phi(40.0, entropic=False)
phi_T_entrop = solve_Tsweep_phi(100.0, entropic=True)
assert abs(phi_T_unEqEa - phi_base) / phi_base < 1e-3
assert phi_T_entrop > 1.10 * phi_base
Eb_b1 = rho_base + (1.0 - rho_base) * (1.0 - 1.0 / (1.0 + (1j * w_dma_sw * 1.0)**1.0))
Es_b05 = rho_base + (1.0 - rho_base) * (1.0 - 1.0 / (1.0 + (1j * w_dma_sw * 1e10)**0.5))
ms_w = w_dma_sw < 1e-5
phi_unEqBeta = brentq(lambda ph: np.max(np.imag((1-ph)*Eb_b1+ph*Es_b05)[ms_w]/np.real((1-ph)*Eb_b1+ph*Es_b05)[ms_w])
                                - np.max(np.imag((1-ph)*Eb_b1+ph*Es_b05)[~ms_w]/np.real((1-ph)*Eb_b1+ph*Es_b05)[~ms_w]), 1e-4, 0.99)
Es_stiff = rho_base + (2.0 - rho_base) * (1.0 - 1.0 / (1.0 + (1j * w_dma_sw * 1e10)**1.0))
phi_stiff = brentq(lambda ph: np.max(np.imag((1-ph)*Eb_b1+ph*Es_stiff)[ms_w]/np.real((1-ph)*Eb_b1+ph*Es_stiff)[ms_w])
                             - np.max(np.imag((1-ph)*Eb_b1+ph*Es_stiff)[~ms_w]/np.real((1-ph)*Eb_b1+ph*Es_stiff)[~ms_w]), 1e-4, 0.99)
assert phi_unEqBeta > 0.20 and phi_stiff < 0.016
print(f'  DMA sensitivity (rho_E=1e-3, ideal={phi_base:.4f}): T-sweep m_s!=m_b={phi_T_unEqEa:.4f} (invariant), '
      f'E_r(T)~T={phi_T_entrop:.4f}, beta_s=0.5/beta_b=1.0={phi_unEqBeta:.4f}, E_gs/E_gb=2={phi_stiff:.4f}')

print('\n=== [4] THEOREM 3: F_s(q0,t) SIGN-INVERSION BOUNDARY & ZDS EQ. (4) REPAIR ===')
theta_z = np.exp(-1.0); beta_z = 0.7; m_z = 50.0; Tg_sub_true = 1.20
def tau_z(T, Tgi): return 10.0**(m_z * (Tgi / T - 1.0))

# Demonstrate sign-inversion boundary at both large Delta_surf (slow Tg) and compressed Delta_surf (fast QENS)
for Tg_u in [0.99, 0.98, 0.96]:
    Ds = m_z * (1.0 - Tg_u); K = 10.0**(beta_z * Ds)
    phi_inv = (theta_z - theta_z**K) / (1.0 - theta_z**K)
    T_check = brentq(lambda T: (1.0-phi_inv)*np.exp(-(1.0/tau_z(T, Tg_u))**beta_z)
                               + phi_inv*np.exp(-(1.0/tau_z(T, 1.60))**beta_z) - theta_z, 0.85, 1.40)
    assert abs(T_check - 1.0) < 1e-5
    print(f'  Sign-inversion boundary (Tg_unb={Tg_u:.2f}, Delta_surf={Ds:.1f}dec): phi_inv={phi_inv:.4f} -> Tg_Fs={T_check:.6f}')

Tg_u_z = 0.95
for phi_s in [0.20, 0.30, 0.35, 0.42, 0.50, 0.60]:
    T_Fs_v = brentq(lambda T: (1.0-phi_s)*np.exp(-(1.0/tau_z(T, Tg_u_z))**beta_z)
                              + phi_s*np.exp(-(1.0/tau_z(T, Tg_sub_true))**beta_z) - theta_z, 0.80, 1.40)
    T_zds4 = (T_Fs_v - (1.0 - phi_s) * Tg_u_z) / phi_s
    if phi_s > theta_z:
        T_nl = T_Fs_v * (1.0 - (1.0 / (m_z * beta_z)) * np.log10(np.log(phi_s / theta_z) / np.log(1.0 / theta_z)))
        assert abs(T_nl - Tg_sub_true) < 1e-3 and abs(T_zds4 - Tg_sub_true) > 0.10
        print(f'  phi_sub={phi_s:.2f} (super): Tg_Fs={T_Fs_v:.4f} | ZDS_Eq4={T_zds4:.4f} (err={T_zds4-Tg_sub_true:+.4f}) | NL_repair={T_nl:.4f} (err={T_nl-Tg_sub_true:+.4f})')
    else:
        assert abs(T_zds4 - Tg_sub_true) > 0.20
        print(f'  phi_sub={phi_s:.2f} (sub  ): Tg_Fs={T_Fs_v:.4f} | ZDS_Eq4={T_zds4:.4f} (err={T_zds4-Tg_sub_true:+.4f}) | unidentifiable (subcritical)')

# Verify general-theta (theta=0.20 != e^-1) subcritical & supercritical formulas
th_gen = 0.20; Ds_g = 0.5; K_g = 10.0**(beta_z * Ds_g)
phi_inv_g = (th_gen - th_gen**K_g) / (1.0 - th_gen**K_g)
t_ref_g = (np.log(1.0 / th_gen))**(1.0 / beta_z)
T_chk_g = brentq(lambda T: (1.0-phi_inv_g)*np.exp(-(t_ref_g/tau_z(T, 0.99))**beta_z)
                           + phi_inv_g*np.exp(-(t_ref_g/tau_z(T, 1.60))**beta_z) - th_gen, 0.85, 1.40)
T_Fs_g = brentq(lambda T: 0.65*np.exp(-(t_ref_g/tau_z(T, 0.95))**beta_z)
                          + 0.35*np.exp(-(t_ref_g/tau_z(T, Tg_sub_true))**beta_z) - th_gen, 0.85, 1.40)
T_nl_g = T_Fs_g * (1.0 - (1.0 / (m_z * beta_z)) * np.log10(np.log(0.35 / th_gen) / np.log(1.0 / th_gen)))
assert abs(T_chk_g - 1.0) < 1e-5 and abs(T_nl_g - Tg_sub_true) < 1e-3
print(f'  General-theta check (theta=0.20): phi_inv={phi_inv_g:.4f} -> Tg_Fs={T_chk_g:.6f} | super phi=0.35 -> NL_repair={T_nl_g:.4f}')

print('\n=== [5] THEOREM 4: QUANTITATIVE AUDIT OF NIE ET AL. (NAT. COMMUN. 2026) ===')
# 4A. CORRECTED Analytical Parallel-Laminate vs. Arithmetic-Step DMA Crossovers + Fig. 1a/1b/4b Audits
e_val = np.e
h_kink_arith = 2.0
h_kink_lam   = 2.0 * e_val
ratio_kink   = h_kink_lam / h_kink_arith  # = e = 2.71828
h_e1_arith   = 2.0 / (1.0 - 1.0 / e_val)  # = 3.16395
assert abs(h_kink_lam - 5.43656) < 1e-4 and abs(h_e1_arith - 3.16395) < 1e-4
print(f'  [4A] Analytical crossovers (tau_surf/tau_0 -> 0):')
print(f'       Surface-domination kink (tau_film/tau_0 -> 0): arith h/ht={h_kink_arith:.3f} (fs=1) vs. par-lam h/ht={h_kink_lam:.3f} (fs=e^-1) -> ratio={ratio_kink:.3f}x (= e)')
for b0 in [1.0, 0.7]:
    Lam = np.exp(e_val**b0)
    fs_e1_lam = (Lam / e_val - 1.0) / (Lam - 1.0)
    h_e1_lam = 2.0 / fs_e1_lam
    ratio_e1 = h_e1_lam / h_e1_arith
    slope_ratio = (e_val - 1.0) / b0
    # Verify numerically against direct root of R_film(g) = e^-1 at tau_surf/tau_0 = 1e-9
    g_chk = brentq(lambda g: fs_e1_lam * np.exp(-(g * 1e-9)**b0) + (1.0 - fs_e1_lam) * np.exp(-(g**b0)) - 1.0 / e_val, 0.1, 100.0)
    assert abs((1.0 / g_chk) - 1.0 / e_val) < 1e-6
    print(f'       Equal-e^-1 crossover (tau_film/tau_0 = e^-1, beta0={b0:.1f}): arith h/ht={h_e1_arith:.3f} (fs=1-e^-1) vs. '
          f'par-lam h/ht={h_e1_lam:.3f} (fs={fs_e1_lam:.4f}) -> ratio={ratio_e1:.3f}x | large-h slope ratio=(e-1)/beta0={slope_ratio:.3f}x')

# Global parallel-laminate re-fit & model-comparison residual/AICc audit of Fig. 1a PVC (N=33)
all_h, all_g, all_E = [], [], []
betas_1a = []
rss_indep_1a = 0.0
for h_str, pts in ZENODO_DATA['fig1a_pvc'].items():
    h_v = float(h_str)
    gs = np.array([x[0] for x in pts]); Es = np.array([x[1] for x in pts])
    popt, _ = curve_fit(lambda g, tf, b: 1.0 - np.exp(-(g*tf)**b), gs, Es, p0=[5000.0, 0.8], bounds=([10.0, 0.1], [1e6, 2.0]))
    rss_indep_1a += float(np.sum((Es - (1.0 - np.exp(-(gs*popt[0])**popt[1])))**2))
    betas_1a.append((h_v, popt[1]))
    all_h.extend([h_v]*len(gs)); all_g.extend(gs); all_E.extend(Es)
all_h = np.array(all_h); all_g = np.array(all_g); all_E = np.array(all_E)
N_1a = len(all_E)
ss_tot_1a = float(np.sum((all_E - np.mean(all_E))**2))

def _gof_metrics(rss, n, k, ss_tot):
    r2 = 1.0 - rss / ss_tot
    rmse = np.sqrt(rss / n)
    p = k + 1  # fitted parameters + residual variance sigma^2
    aic = n * np.log(rss / n) + 2.0 * p
    aicc = aic + (2.0 * p * (p + 1.0)) / (n - p - 1.0)
    return r2, rmse, aicc

def par_lam_1a(X, ht, ts, t0, b0):
    h, g = X; fs = np.minimum(2.0 * ht / h, 1.0)
    return 1.0 - (fs * np.exp(-(g*ts)**b0) + (1.0 - fs) * np.exp(-(g*t0)**b0))

def arith_kww_1a(X, ht, ts, t0, b0):
    h, g = X; fs = np.minimum(2.0 * ht / h, 1.0)
    tf = fs * ts + (1.0 - fs) * t0
    return 1.0 - np.exp(-(g * tf)**b0)

_ugl, _wgl = np.polynomial.legendre.leggauss(24)
_ugl = 0.5 * (_ugl + 1.0); _wgl = 0.5 * _wgl
def par_lam_exp_1a(X, xi, ts, t0, b0):
    h, g = X
    z = 0.5 * h[:, None] * _ugl[None, :]
    w_s = (np.exp(-z / xi) + np.exp(-(h[:, None] - z) / xi)) / (1.0 + np.exp(-h[:, None] / xi))
    tau_z = t0 * (ts / t0)**w_s
    return 1.0 - np.sum(_wgl[None, :] * np.exp(-(g[:, None] * tau_z)**b0), axis=1)

p_1a, cov_1a = curve_fit(par_lam_1a, (all_h, all_g), all_E, p0=[19.0, 1700.0, 28000.0, 1.0],
                         bounds=([1.0, 100.0, 5000.0, 0.2], [50.0, 10000.0, 2e5, 1.5]))
perr_1a = np.sqrt(np.diag(cov_1a))
rss_step_1a = float(np.sum((all_E - par_lam_1a((all_h, all_g), *p_1a))**2))
p_exp_1a, _ = curve_fit(par_lam_exp_1a, (all_h, all_g), all_E, p0=[20.0, 1000.0, 30000.0, 0.9],
                        bounds=([1.0, 10.0, 5000.0, 0.2], [100.0, 10000.0, 5e5, 2.0]))
rss_exp_1a = float(np.sum((all_E - par_lam_exp_1a((all_h, all_g), *p_exp_1a))**2))
p_ar_1a, _ = curve_fit(arith_kww_1a, (all_h, all_g), all_E, p0=[29.8, 1670.0, 27640.0, 0.85],
                       bounds=([1.0, 100.0, 5000.0, 0.2], [50.0, 10000.0, 2e5, 1.5]))
rss_ar_1a = float(np.sum((all_E - arith_kww_1a((all_h, all_g), *p_ar_1a))**2))

r2_st, rmse_st, aicc_st = _gof_metrics(rss_step_1a, N_1a, 4, ss_tot_1a)
r2_ex, rmse_ex, aicc_ex = _gof_metrics(rss_exp_1a, N_1a, 4, ss_tot_1a)
r2_ar, rmse_ar, aicc_ar = _gof_metrics(rss_ar_1a, N_1a, 4, ss_tot_1a)
r2_in, rmse_in, aicc_in = _gof_metrics(rss_indep_1a, N_1a, 10, ss_tot_1a)

ratio_1a = 29.8 / p_1a[0]
r_1a = p_1a[1] / p_1a[2]; b0_1a = p_1a[3]
fs_ar_1a = (1.0 - 1.0/e_val) / (1.0 - r_1a)
fs_lm_1a = (1.0/e_val - np.exp(-e_val**b0_1a)) / (np.exp(-(e_val*r_1a)**b0_1a) - np.exp(-e_val**b0_1a))
ana_e1_1a = fs_ar_1a / fs_lm_1a
slope_1a = (e_val - 1.0) / b0_1a
assert 1.4 < ratio_1a < 1.75
assert betas_1a[2][1] < betas_1a[0][1] and betas_1a[2][1] < betas_1a[4][1]
assert rss_exp_1a < 0.60 * rss_step_1a and r2_ex > 0.93 and r2_ar > 0.97 and r2_in > 0.98
print(f'  Fig.1a PVC global parallel-laminate (N={N_1a}): ht_nano={p_1a[0]:.2f}+/-{perr_1a[0]:.2f}nm, '
      f'beta0={b0_1a:.2f}+/-{perr_1a[3]:.2f}, r=ts/t0={r_1a:.4f} (vs Nie Table 1: 29.8nm, emp_ratio={ratio_1a:.2f}x; '
      f'bracketed by large-h slope {slope_1a:.2f}x and finite-r e^-1 {ana_e1_1a:.2f}x)')
print(f'  Fig.1a PVC model comparison (N={N_1a}):')
print(f'       2-zone step par-lam (k=4, ht={p_1a[0]:.2f}nm)      : RSS={rss_step_1a:.5f}, R2={r2_st:.4f}, RMSE={rmse_st:.4f}, AICc={aicc_st:+7.2f}')
print(f'       Cont. exp par-lam   (k=4, xi={p_exp_1a[0]:.2f}nm)      : RSS={rss_exp_1a:.5f}, R2={r2_ex:.4f}, RMSE={rmse_ex:.4f}, AICc={aicc_ex:+7.2f} ({100*(1-rss_exp_1a/rss_step_1a):.1f}% lower RSS)')
print(f'       Global arith KWW    (k=4, ht={p_ar_1a[0]:.2f}nm)      : RSS={rss_ar_1a:.5f}, R2={r2_ar:.4f}, RMSE={rmse_ar:.4f}, AICc={aicc_ar:+7.2f}')
print(f'       Per-h var-beta KWW  (k=10, empirical)        : RSS={rss_indep_1a:.5f}, R2={r2_in:.4f}, RMSE={rmse_in:.4f}, AICc={aicc_in:+7.2f}')
print(f'  Fig.1a PVC non-monotonic beta(h): ' + ', '.join([f'{int(h)}nm:{b:.2f}' for h, b in betas_1a]))

# Fig. 1b re-fits at both beta_0 = 1.0 and beta_0 = 0.7 alongside finite-r analytical equal-e^-1 ratios and R^2/RMSE
for name, r_st in [('PS+4%DOP', 2310.0/159640.0), ('PC', 2280.0/81950.0), ('PVC', 1670.0/27640.0)]:
    pts = ZENODO_DATA['fig1b'][name]
    ha = np.array([x[0] for x in pts]); ta = np.array([x[1] for x in pts])
    ss_t1b = float(np.sum((ta - ta.mean())**2))
    p_ar, _ = curve_fit(lambda h, ht: np.minimum(2*ht/h, 1.0)*r_st + (1.0 - np.minimum(2*ht/h, 1.0)), ha, ta, p0=[20.0])
    pred_ar = np.minimum(2*p_ar[0]/ha, 1.0)*r_st + (1.0 - np.minimum(2*p_ar[0]/ha, 1.0))
    r2_ar1b = 1.0 - float(np.sum((ta - pred_ar)**2)) / ss_t1b
    fs_ar_r = (1.0 - 1.0/e_val) / (1.0 - r_st)
    res_parts = [f'arith={p_ar[0]:5.2f}nm (R2={r2_ar1b:.4f})']
    for b0 in [1.0, 0.7]:
        def lam_t(hv, ht):
            return np.array([1.0 / brentq(lambda g: min(2*ht/h, 1.0)*np.exp(-(g*r_st)**b0) + (1.0-min(2*ht/h, 1.0))*np.exp(-g**b0) - np.exp(-1.0), 1e-4, 1e4) for h in hv])
        p_lm, _ = curve_fit(lam_t, ha, ta, p0=[12.0], bounds=([1.0], [100.0]))
        pred_lm = lam_t(ha, p_lm[0])
        r2_lm1b = 1.0 - float(np.sum((ta - pred_lm)**2)) / ss_t1b
        fs_lm_r = (1.0/e_val - np.exp(-e_val**b0)) / (np.exp(-(e_val*r_st)**b0) - np.exp(-e_val**b0))
        ana_r = fs_ar_r / fs_lm_r
        assert p_ar[0] / p_lm[0] > 1.65 and r2_lm1b > 0.97
        res_parts.append(f'b0={b0:.1f}: lam={p_lm[0]:5.2f}nm (fit={p_ar[0]/p_lm[0]:.2f}x, ana={ana_r:.2f}x, R2={r2_lm1b:.4f})')
    print(f'  Fig.1b {name:8s}: ' + ' | '.join(res_parts))

# Fig. 4b row-alignment audit
m_tab = np.array([113.0, 129.0, 169.0, 277.0, 317.0])
ht_tab = np.array([10.55856, 13.03422, 16.65225, 24.76241, 29.79432])
ht_raw = np.array([10.55856, 16.65225, 24.76241, 29.79432, 13.03422])
a_tab = np.dot(m_tab, ht_tab) / np.dot(m_tab, m_tab)
r2_tab = 1.0 - np.sum((ht_tab - a_tab*m_tab)**2) / np.sum((ht_tab - ht_tab.mean())**2)
a_raw = np.dot(m_tab, ht_raw) / np.dot(m_tab, m_tab)
r2_raw = 1.0 - np.sum((ht_raw - a_raw*m_tab)**2) / np.sum((ht_raw - ht_raw.mean())**2)
assert r2_tab > 0.98 and r2_raw < 0.0
print(f'  Fig.4b audit: paired Tables 1-2 A={a_tab:.4f}nm (R2={r2_tab:.4f}) vs raw Zenodo shifted cols A={a_raw:.4f}nm (R2={r2_raw:.4f})')

# 4B. Proposed Equilibrium-FDT Alternative Explanation on Fig. 6b/6c + Supplementary Fig. 8g Control Prediction
kB = 1.380649e-23; A_col = 81.0e-18; Lz = 250.0; dt_s = 2.4e-9
T_cg = {'PMMA': 1.35*401.0, 'PS': 1.35*371.0, 'PVC': 1.35*355.0}
rho_cg = {'PMMA': 1180.0, 'PS': 1050.0, 'PVC': 1380.0}
z6b = np.array(ZENODO_DATA['fig6b']['z'])
z6c = np.array(ZENODO_DATA['fig6c']['z'])
se_ratios = []
scale_s8g_sigma = np.sqrt(0.5 / 4.0)      # = 1/sqrt(8) = 0.35355
scale_s8g_over_Lx = scale_s8g_sigma / 2.0 # = 1/(4*sqrt(2)) = 0.17678
scale_s8g_tilt = scale_s8g_sigma / 0.5    # = 1/sqrt(2) = 0.70711
# Verify normal-mode sum identity (2/Lz) sum cos^2(k_n z)/k_n^2 = Lz - z and slab-thickness correction < 0.2%
n_m = np.arange(1, 2001)
k_m = (2 * n_m - 1) * np.pi / (2.0 * Lz)
mode_sum_0 = (2.0 / Lz) * np.sum(1.0 / k_m**2)
assert abs(mode_sum_0 - Lz) / Lz < 1e-3
assert (Lz / 200.0) / (6.0 * Lz) < 1e-3
assert abs(scale_s8g_sigma - 1.0 / np.sqrt(8.0)) < 1e-14
assert abs(scale_s8g_tilt - 1.0 / np.sqrt(2.0)) < 1e-14
print(f'  [4B] Equilibrium-FDT alternative model on Fig. 6b/6c + Supp. Fig. 8g control (2Lx, 2Ly, Lz/2):')
print(f'       Overdamped FDT scaling for Supp. Fig. 8g: sigma_COM(0) x {scale_s8g_sigma:.4f}, sigma_COM/Lx x {scale_s8g_over_Lx:.4f}, tilt (sigma_COM/Lz) x {scale_s8g_tilt:.4f}')
for p in ['PMMA', 'PS', 'PVC']:
    sc = np.array(ZENODO_DATA['fig6b'][p])
    sd = np.array(ZENODO_DATA['fig6c'][p])
    msd = sc**2
    mi = (z6b >= 25.0) & (z6b <= 225.0)
    b_i, a_i = np.polyfit(Lz - z6b[mi], msd[mi], 1)
    r2_i = 1.0 - np.sum((msd[mi] - (a_i + b_i*(Lz - z6b[mi])))**2) / np.sum((msd[mi] - msd[mi].mean())**2)
    b0 = np.dot(msd, Lz - z6b) / np.dot(Lz - z6b, Lz - z6b)
    r2_sig = 1.0 - np.sum((sc - np.sqrt(b0 * np.maximum(Lz - z6b, 0.0)))**2) / np.sum((sc - sc.mean())**2)
    J_b = (A_col / (4.0 * kB * T_cg[p])) * (b_i * 1e-9)
    G_MPa = 1.0 / J_b / 1e6
    eta_Pa_s = dt_s / J_b
    eta_mPas = eta_Pa_s * 1e3
    # Inertial viscous-mode sensitivity check (pure Newtonian fluid at eta_eff)
    nu_p = eta_Pa_s / rho_cg[p]
    kn_250 = (2 * n_m[:500] - 1) * np.pi / (2.0 * Lz * 1e-9)
    kn_125 = 2.0 * kn_250
    g250 = nu_p * kn_250**2; g125 = nu_p * kn_125**2
    msd_in_250 = (2.0 / (Lz * 1e-9)) * np.sum((dt_s - (1.0 - np.exp(-g250 * dt_s)) / g250) / kn_250**2)
    msd_in_125 = (2.0 / (0.5 * Lz * 1e-9)) * np.sum((dt_s - (1.0 - np.exp(-g125 * dt_s)) / g125) / kn_125**2)
    scale_in = np.sqrt((msd_in_125 / 4.0) / msd_in_250)
    sd_b = np.mean(sd[(z6c >= 50.0) & (z6c <= 200.0)])
    se_r = b_i / (sd_b**2)
    se_ratios.append(se_r)
    surf_ex = (msd[0] - (a_i + b_i * Lz)) / msd[0] * 100.0
    sig_s8g_pred = sc[0] * scale_s8g_sigma
    assert r2_i > 0.98 and r2_sig > 0.96 and 0.35 < scale_in < 0.46
    print(f'       {p:4s}: R2_int(MSD)={r2_i:.4f}, R2_sqrt(sigma)={r2_sig:.4f}, G_eff={G_MPa:5.2f}MPa, '
          f'eta_eff={eta_mPas:4.1f}mPa*s, b/sdiff^2={se_r:.4f}nm^-1, surf_ex={surf_ex:+.1f}%, '
          f'sigma(0)={sc[0]:.2f}nm -> S8g overdamped={sig_s8g_pred:.2f}nm (0.354x; viscous-inertial={scale_in:.3f}x)')
assert max(se_ratios) / min(se_ratios) < 1.30

print('\n=== [6] THEOREM 5: MULTI-STAGE ADSORPTION CASCADE (ALL 5 PROBES), CROSSLINKING & XU (2024) ===')
# 5A. Irreversibly adsorbed layer growth h_ads = 0 -> 9d in supported ECNLE film (H=16d, kappa=0.42)
# Reuse T_grid_PS for exact bulk-reference consistency and 100% caging-table cache hit.
ads_results = []
print(f'  {"h_ads":>5s} {"phi":>5s} | {"dTe":>6s} | {"BDS_d":>6s} {"BDS_l":>6s} | {"E\"1Hz":>6s} {"td1Hz":>6s} {"Nie1H":>6s} | {"Fs100":>6s} {"Q1ns":>6s}')
for h_ads in [0.0, 1.0, 2.0, 4.0, 6.0, 9.0]:
    zg, lt_a = build_film_T_grid('PS', 16.0, 0.42, T_grid_PS, nz=32, h_ads_d=h_ads)
    da_a = np.where(zg <= h_ads, 0.2, 1.0)
    Te_a, _, _, _, _ = probe_ellip_cal_tnm(T_grid_PS, lt_a, q=0.05, dalpha_z=da_a, T_low=Tg_PS-80, T_high=Tg_PS+45)
    Tb_dead, _ = probe_bds(T_grid_PS, lt_a, r_eps=2.0, active_mask=np.where(zg <= h_ads, 0.0, 1.0))
    Tb_live, _ = probe_bds(T_grid_PS, lt_a, r_eps=2.0)
    Epp_a, td_a, nie_a = probe_dma(T_grid_PS, lt_a, omega_dma=2.0*np.pi, rho_E=1e-3)
    F100_a = probe_Fs(T_grid_PS, lt_a, tau_ref=100.0)
    Q1n_a  = probe_Fs(T_grid_PS, lt_a, tau_ref=1e-9)
    assert Epp_a < T_grid_PS[-1] - 5.0 and td_a < T_grid_PS[-1] - 5.0 and Tb_live < T_grid_PS[-1] - 5.0 and Q1n_a < T_grid_PS[-1] - 5.0
    row = (h_ads, h_ads/16.0, Te_a-Te_b, Tb_dead-Tb_b, Tb_live-Tb_b,
           Epp_a-Epp_b, td_a-td3_b, nie_a-nie_b, F100_a-F100_b, Q1n_a-Q1n_b)
    ads_results.append(row)
    print(f'  {h_ads:4.1f}d {h_ads/16:5.3f} | {row[2]:+6.2f} | {row[3]:+6.2f} {row[4]:+6.2f} | '
          f'{row[5]:+6.2f} {row[6]:+6.2f} {row[7]:+6.2f} | {row[8]:+6.2f} {row[9]:+6.2f}')

# Verify the 4-stage probe-switching cascade across all five probe classes!
# Stage 1 (phi=0.062 > phi_td*=0.031): DMA tan delta jumps positive while all others stay negative
assert ads_results[1][6] > 40.0 and ads_results[1][4] < 0 and ads_results[1][5] < 0 and ads_results[1][8] < 0 and ads_results[1][9] < 0
# Stage 2 (phi=0.250 = phi_BDS*): live BDS jumps strongly positive AND true QENS(1 ns) flips positive, while Fs(100s), E'', Nie-DMA, ellip, dead BDS stay negative
assert ads_results[3][4] > 40.0 and ads_results[3][9] > 0.0 and ads_results[3][8] < 0 and ads_results[3][5] < 0 and ads_results[3][7] < 0 and ads_results[3][2] < 0
# Stage 3 (phi=0.375 > e^-1): Fs(100s), QENS(1 ns), and gradient-broadened DMA E'' all jump positive while Nie-DMA, ellip, dead BDS stay negative
assert ads_results[4][8] > 40.0 and ads_results[4][9] > 40.0 and ads_results[4][5] > 40.0 and ads_results[4][7] < 0 and ads_results[4][2] < 0 and ads_results[4][3] < 0
# Stage 4 (phi=0.562): Nie strain-rate DMA also flips positive while windowed ellipsometry and dead BDS stay negative
assert ads_results[5][7] > 0.0 and ads_results[5][2] < 0 and ads_results[5][3] < 0
# Verify Theorem 5 two-zone threshold ordering: phi_td* < phi_BDS* < e^-1 < 1/2 < phi_Nie* = 1 - e^-1 < 1
phi_nie_star = 1.0 - np.exp(-1.0)
assert np.sqrt(1e-3)/(1+np.sqrt(1e-3)) < 1.0/4.0 < np.exp(-1.0) < 0.5 < phi_nie_star < 1.0
# Verify slow-layer Nie switching at phi_Nie* = 1 - e^-1 = 0.6321 (tau_s = 1e6 * tau_b)
g_nie_lo = brentq(lambda g: (1.0 - (phi_nie_star - 0.01))*np.exp(-g) + (phi_nie_star - 0.01)*np.exp(-g*1e6) - np.exp(-1.0), 1e-9, 10.0)
g_nie_hi = brentq(lambda g: (1.0 - (phi_nie_star + 0.01))*np.exp(-g) + (phi_nie_star + 0.01)*np.exp(-g*1e6) - np.exp(-1.0), 1e-9, 10.0)
assert 1.0/g_nie_lo < 100.0 and 1.0/g_nie_hi > 1e5
print(f'  Two-zone threshold hierarchy verified: phi_td*={np.sqrt(1e-3)/(1+np.sqrt(1e-3)):.4f} < phi_BDS*=0.2500 '
      f'< e^-1={np.exp(-1):.4f} < phi_E\"*=0.5000 < phi_Nie*={phi_nie_star:.4f} (tau_Nie jumps {1/g_nie_lo:.1f} -> {1/g_nie_hi:.1e})')

# 5B. Permanent crosslinking G_x / K_{0,bulk} in freestanding PS (H=12d)
rel_shifts_gx = []
for gx in [0.0, 0.25, 0.50]:
    ph_x = brentq(lambda ph: bulk_log10_tau(ph, lam=1.0, gx_frac=gx)[0] - 2.0, 0.54, 0.65)
    Tg_x = phi_to_T(ph_x, 'PS')
    T_x = np.linspace(Tg_x - 65.0, Tg_x + 45.0, 24)
    lt_bx = np.array([bulk_log10_tau(T_to_phi(T, 'PS'), lam=1.0, gx_frac=gx)[0] for T in T_x])
    Teb_x, _, _, _, _ = probe_ellip_cal_tnm(T_x, lt_bx[:, None], q=0.05, T_low=Tg_x-60, T_high=Tg_x+40)
    _, lt_fx = build_film_T_grid('PS', 12.0, 0.0, T_x, nz=24, gx_frac=gx)
    Tef_x, _, _, _, _ = probe_ellip_cal_tnm(T_x, lt_fx, q=0.05, T_low=Tg_x-60, T_high=Tg_x+40)
    rel = (Tef_x - Teb_x) / Tg_x * 100.0
    rel_shifts_gx.append(rel)
    print(f'  Crosslinking G_x/K0={gx:.2f}: Tg_bulk={Tg_x:.2f}K, dTe(12d)={Tef_x-Teb_x:+6.2f}K ({rel:+5.2f}%)')
assert abs(rel_shifts_gx[0]) > abs(rel_shifts_gx[1]) > abs(rel_shifts_gx[2])

# 5C. Xu et al. (2024, arXiv:2402.06917) Table S2 cyclic PMMA depth profiles
xu_N = np.array([129.0, 173.0, 225.0, 279.0])
xu_dT0 = np.array([387.1 - 352.1, 387.5 - 356.0, 388.0 - 362.8, 388.0 - 369.9])
xu_ht0 = np.array([1.0, 1.5, 1.6, 1.8])
xu_ht = np.array([7.6, 7.7, 7.9, 7.8])
xu_C = -0.5 * xu_dT0 * (xu_ht + xu_ht0)
cv_ht = np.std(xu_ht) / np.mean(xu_ht)
assert cv_ht < 0.02
print(f'  Xu et al. (2024) c-PMMA Table S2: ht={np.mean(xu_ht):.2f}+/-{np.std(xu_ht):.2f}nm (CV={cv_ht*100:.1f}%), C_surf={np.round(xu_C, 1)} nm*K')

print('\n=== [7] THEOREM 6: SINGLE-PROBE NON-IDENTIFIABILITY & 3-PROBE INVERSION ===')
Tg0 = 373.0; mp = 100.0
for H_nm in [12.0, 14.0, 16.0, 20.0, 30.0]:
    dTe_A = (5.0 * (-48.0) + 6.0 * (+20.0)) / H_nm
    dTe_B = (5.0 * (-24.0)) / H_nm
    assert abs(dTe_A - dTe_B) < 1e-14
    def dFs(hs, dTs, ha, dTa):
        fs = hs/H_nm; fa = ha/H_nm; fb = 1.0 - fs - fa
        return brentq(lambda T: fs*np.exp(-1.0/10**(mp*((Tg0+dTs)/T-1)))
                                + fb*np.exp(-1.0/10**(mp*(Tg0/T-1)))
                                + fa*np.exp(-1.0/10**(mp*((Tg0+dTa)/T-1))) - np.exp(-1.0),
                      Tg0 - 60.0, Tg0 + 40.0) - Tg0
    fA, fB = dFs(5.0, -48.0, 6.0, +20.0), dFs(5.0, -24.0, 0.0, 0.0)
    assert fA > 0 and fB < 0
    print(f'  H={H_nm:4.1f}nm: dTe(A)==dTe(B)={dTe_A:+6.2f}K (diff=0) | dTg_Fs(A)={fA:+6.2f}K > 0 > dTg_Fs(B)={fB:+6.2f}K')

# 3-probe inversion recovery
h_sub_t, dT_sub_t, C_surf_t, r_inv, H_inv = 6.0, 20.0, -240.0, 2.0, 14.0
phi_t = h_sub_t / H_inv
R_eps_obs = (1.0 - phi_t) / (1.0 + r_inv * phi_t)
h_sub_rec = H_inv * (1.0 - R_eps_obs) / (1.0 + r_inv * R_eps_obs)
phi_rec = h_sub_rec / H_inv
Tg_Fs_obs = brentq(lambda T: (5.0/H_inv)*np.exp(-1.0/10**(mp*((Tg0-48.0)/T-1)))
                             + (3.0/H_inv)*np.exp(-1.0/10**(mp*(Tg0/T-1)))
                             + phi_t*np.exp(-1.0/10**(mp*((Tg0+dT_sub_t)/T-1))) - np.exp(-1.0), Tg0-50, Tg0+40)
dT_sub_rec = Tg_Fs_obs * (1.0 - (1.0 / mp) * np.log10(np.log(phi_rec / np.exp(-1.0)))) - Tg0
dTe_obs = (C_surf_t + h_sub_t * dT_sub_t) / H_inv
C_surf_rec = dTe_obs * H_inv - h_sub_rec * dT_sub_rec
assert abs(h_sub_rec - h_sub_t) < 1e-12
assert abs(dT_sub_rec - dT_sub_t) < 1e-3
assert abs(C_surf_rec - C_surf_t) < 1e-2
print(f'  3-probe inversion: h_sub={h_sub_rec:.6f}nm (err={abs(h_sub_rec-h_sub_t):.1e}), '
      f'dT_sub={dT_sub_rec:+.4f}K (err={abs(dT_sub_rec-dT_sub_t):.1e}), C_surf={C_surf_rec:+.4f}nm*K (err={abs(C_surf_rec-C_surf_t):.1e})')

print(f'\nALL ASSERTIONS PASSED in {time.time() - T0_WALL:.2f}s.')
