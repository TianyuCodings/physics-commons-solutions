#!/usr/bin/env python3
"""
Verification script for PC-4256 (Revision 1):
Doping endpoint of static charge-stripe order in La_{2-x}Sr_xCuO_4.

Uses only Python 3 standard library + numpy + scipy (no network access).
Reproduces every quantitative result, statistical test, resolution-convolved
deconvolution, background-sensitivity audit, (Gamma, alpha_el) matrix-element
degeneracy curve, lineshape-resolution diagnostic, cross-experiment
harmonization, and analytical bias formula reported in SOLUTION.md and
CHANGES.md.

All primary experimental coordinates embedded below were extracted directly
from the published arXiv vector PDFs (axis-tick calibration error <= 2.6e-4
relative across all 12 calibrated axes; verified in Section 0).
"""

import json
import os
import re
import time
import zlib
import numpy as np
from scipy.optimize import brentq, curve_fit, minimize
from scipy.special import erf
from scipy.stats import chi2 as chi2_dist, norm

t0 = time.time()
kB_meV = 0.08617333262      # meV / K
HBAR_meV_ps = 0.6582119569  # meV * ps

# ============================================================================
# EMBEDDED VECTOR-EXTRACTED EXPERIMENTAL DATASETS (from arXiv LaTeX sources)
# ============================================================================
BUNDLE = json.loads(r"""{"ok_x0.19_QE":[[0.11,0.95693,0.0239],[0.13,0.84604,0.02237],[0.15,0.90259,0.024],[0.17,0.98629,0.02378],[0.18,1.05654,0.02204],[0.19,1.08918,0.03094],[0.2,1.09159,0.02885],[0.21,1.01354,0.04233],[0.22,1.12377,0.04063],[0.23,1.1266,0.03621],[0.24,1.04799,0.04511],[0.25,1.09296,0.04345],[0.26,1.08794,0.04916],[0.27,0.95623,0.04919],[0.28,0.97692,0.04836],[0.29,0.99451,0.05123],[0.295,0.97298,0.07259]],"ok_x0.19_LA":[[0.11,0.05085,0.00716],[0.13,0.07971,0.00634],[0.15,0.09447,0.00671],[0.17,0.1024,0.00663],[0.18,0.10416,0.00615],[0.19,0.07354,0.00965],[0.2,0.11902,0.00794],[0.21,0.15048,0.01099],[0.22,0.12856,0.01095],[0.23,0.14032,0.00969],[0.24,0.16607,0.01144],[0.25,0.14774,0.01139],[0.26,0.15257,0.01281],[0.27,0.16065,0.01219],[0.28,0.16042,0.01198],[0.29,0.15061,0.01291],[0.295,0.17817,0.01744]],"ok_x0.19_B1g":[[0.11,0.29305,0.01823],[0.13,0.27022,0.01431],[0.15,0.28644,0.01429],[0.17,0.33128,0.01401],[0.18,0.38407,0.01314],[0.19,0.39375,0.01749],[0.2,0.38663,0.0159],[0.21,0.36907,0.01899],[0.22,0.45846,0.02229],[0.23,0.40092,0.01804],[0.24,0.41446,0.01873],[0.25,0.43022,0.02107],[0.26,0.41522,0.02262],[0.27,0.41671,0.01969],[0.28,0.44921,0.02006],[0.29,0.45417,0.02321],[0.295,0.44215,0.02597]],"ok_x0.215_QE":[[0.11,0.79093,0.01297],[0.13,0.69573,0.0218],[0.15,0.74446,0.01552],[0.17,0.80266,0.02247],[0.19,0.71247,0.0191],[0.21,0.71549,0.02093],[0.23,0.68599,0.02284],[0.25,0.73489,0.02917],[0.27,0.68801,0.03985],[0.29,0.66239,0.04872]],"ok_x0.215_LA":[[0.11,0.30123,0.014],[0.13,0.45763,0.02136],[0.15,0.32617,0.01631],[0.17,0.3276,0.02394],[0.19,0.38435,0.01929],[0.21,0.40273,0.02096],[0.23,0.39975,0.02265],[0.25,0.45659,0.02842],[0.27,0.52853,0.03626],[0.29,0.57068,0.04254]],"ok_x0.215_B1g":[[0.11,0.18646,0.0087],[0.13,0.18564,0.01171],[0.15,0.21138,0.01008],[0.17,0.21907,0.01475],[0.19,0.23594,0.01119],[0.21,0.23583,0.01183],[0.23,0.22389,0.01247],[0.25,0.27334,0.01516],[0.27,0.28673,0.01676],[0.29,0.27856,0.01734]],"cu_x0.19_qe":[[0.1,1.71183],[0.1,1.72114],[0.11,1.4904],[0.12,1.18808],[0.13,1.04453],[0.14,1.04595],[0.15,0.89356],[0.16,0.89449],[0.17,0.8555],[0.18,0.82904],[0.19,0.75401],[0.2,0.75254],[0.21,0.76683],[0.22,0.72593],[0.23,0.6533],[0.24,0.66198],[0.25,0.70238],[0.26,0.73021],[0.27,0.64701],[0.28,0.62452],[0.29,0.63028],[0.3,0.64885],[0.31,0.56707],[0.32,0.58766],[0.33,0.54576],[0.34,0.55334],[0.35,0.59402],[0.36,0.63785],[0.37,0.63863],[0.38,0.81078]],"cu_x0.19_inel":[[0.1,0.57139],[0.1,0.58281],[0.11,0.63495],[0.12,0.53481],[0.13,0.54005],[0.14,0.5471],[0.15,0.53795],[0.16,0.54637],[0.17,0.56755],[0.18,0.5825],[0.19,0.57792],[0.2,0.63322],[0.21,0.63479],[0.22,0.70123],[0.23,0.72],[0.24,0.73094],[0.25,0.76483],[0.26,0.81683],[0.27,0.8327],[0.28,0.83009],[0.29,0.88702],[0.3,0.8764],[0.31,0.92061],[0.32,0.89961],[0.33,0.89351],[0.34,0.89896],[0.35,0.934],[0.36,0.94092],[0.37,0.90767],[0.38,0.94526]],"cu_x0.215_qe":[[0.1,0.88945],[0.11,0.82915],[0.12,0.81575],[0.13,0.73704],[0.14,0.72151],[0.15,0.69544],[0.16,0.63781],[0.17,0.59684],[0.18,0.64041],[0.19,0.60711],[0.2,0.58442],[0.21,0.6303],[0.22,0.54883],[0.23,0.56378],[0.24,0.57418],[0.25,0.56571],[0.26,0.58529],[0.27,0.60306],[0.28,0.56571],[0.29,0.60048],[0.3,0.57242],[0.31,0.55818],[0.32,0.54841],[0.33,0.55038],[0.34,0.52539],[0.35,0.55087],[0.36,0.58127],[0.37,0.56562],[0.38,0.6672]],"cu_x0.215_inel":[[0.1,0.53346],[0.11,0.54534],[0.12,0.54895],[0.13,0.55556],[0.14,0.5455],[0.15,0.55186],[0.16,0.50451],[0.17,0.53865],[0.18,0.53496],[0.19,0.51928],[0.2,0.53873],[0.21,0.54411],[0.22,0.57755],[0.23,0.5618],[0.24,0.60093],[0.25,0.62369],[0.26,0.67545],[0.27,0.70361],[0.28,0.72973],[0.29,0.78979],[0.3,0.80204],[0.31,0.81774],[0.32,0.82984],[0.33,0.82481],[0.34,0.83194],[0.35,0.86715],[0.36,0.91052],[0.37,0.91897],[0.38,1.02018]],"lin_Tc":{"LSCO12":[[-0.37,22.671,0.3167],[-0.36,22.6597,0.3156],[-0.35,22.5058,0.3006],[-0.34,22.5524,0.3052],[-0.33,22.5593,0.3059],[-0.32,22.5457,0.3045],[-0.31,22.6471,0.3143],[-0.3,22.7021,0.3196],[-0.29,22.9726,0.344],[-0.28,23.142,0.3585],[-0.27,23.5589,0.3919],[-0.26,24.3538,0.4486],[-0.25,25.8931,0.5419],[-0.24,28.8544,0.6865],[-0.23,34.2335,0.8911],[-0.22,32.665,0.8366],[-0.21,27.1113,0.6055],[-0.2,24.6223,0.4662],[-0.19,23.6423,0.3982],[-0.18,23.2616,0.3684],[-0.17,23.0332,0.3493],[-0.16,22.8055,0.3291],[-0.15,22.7912,0.3278],[-0.14,22.9071,0.3383],[-0.13,22.8614,0.3342],[-0.12,23.0286,0.3489],[-0.11,23.1526,0.3594],[-0.1,23.25,0.3674],[-0.09,23.4178,0.3809],[-0.08,23.476,0.3854],[-0.07,23.8038,0.4101],[-0.06,24.0432,0.4273]],"LSCO17":[[-0.37,15.3409,0.2836],[-0.36,15.2723,0.2763],[-0.35,15.1855,0.2667],[-0.34,15.2338,0.2721],[-0.33,15.3071,0.2801],[-0.32,15.266,0.2756],[-0.31,15.4619,0.2962],[-0.3,15.4396,0.2939],[-0.29,15.6047,0.3103],[-0.28,15.8473,0.3329],[-0.27,16.1063,0.3555],[-0.26,16.9925,0.4238],[-0.25,17.9433,0.4864],[-0.24,19.3614,0.5671],[-0.23,19.8154,0.5907],[-0.22,18.8014,0.5367],[-0.21,17.6088,0.4653],[-0.2,16.7818,0.4086],[-0.19,16.2987,0.3714],[-0.18,15.9852,0.3451],[-0.17,15.7883,0.3276],[-0.16,15.8846,0.3362],[-0.15,15.8269,0.3311],[-0.14,15.8417,0.3324],[-0.13,15.951,0.3421],[-0.12,16.1655,0.3605],[-0.11,16.3302,0.3739],[-0.1,16.4788,0.3856],[-0.09,16.6111,0.3958],[-0.08,16.8496,0.4135],[-0.07,17.2452,0.4413],[-0.06,17.7779,0.4761],[-0.05,17.9707,0.4881]],"LSCO21":[[-0.365,8.8977,0.3374],[-0.355,8.7132,0.3206],[-0.345,8.7667,0.3256],[-0.335,8.6487,0.3145],[-0.325,8.6708,0.3166],[-0.315,8.8185,0.3303],[-0.305,8.8301,0.3314],[-0.295,8.8976,0.3374],[-0.285,9.1299,0.3575],[-0.275,9.4686,0.3849],[-0.265,10.0789,0.4298],[-0.255,11.1235,0.4974],[-0.245,13.2811,0.6139],[-0.235,15.8116,0.7271],[-0.225,14.0518,0.6505],[-0.215,11.4954,0.5193],[-0.205,10.1846,0.4371],[-0.195,9.589,0.3941],[-0.185,9.2612,0.3683],[-0.175,9.0406,0.3499],[-0.165,9.0036,0.3467],[-0.155,8.9093,0.3384],[-0.145,8.8207,0.3305],[-0.135,9.0065,0.347],[-0.125,9.0397,0.3499],[-0.115,9.27,0.369],[-0.105,9.2729,0.3693],[-0.095,9.3655,0.3767],[-0.085,9.5261,0.3893],[-0.075,9.6291,0.3972],[-0.065,9.7683,0.4075],[-0.055,9.9481,0.4206]],"LSCO25":[[-0.37,1.6713,0.3167],[-0.36,1.5731,0.3072],[-0.35,1.5384,0.3038],[-0.34,1.5191,0.3019],[-0.33,1.3912,0.2889],[-0.32,1.4976,0.2998],[-0.31,1.5128,0.3013],[-0.3,1.4319,0.2931],[-0.29,1.4379,0.2937],[-0.28,1.5159,0.3016],[-0.27,1.255,0.2744],[-0.26,1.5208,0.3021],[-0.25,1.5275,0.3027],[-0.24,1.4447,0.2944],[-0.23,1.4827,0.2983],[-0.22,1.5906,0.3089],[-0.21,1.6634,0.3159],[-0.2,1.7334,0.3225],[-0.19,1.6538,0.315],[-0.18,1.5998,0.3098],[-0.17,1.569,0.3068],[-0.16,1.5437,0.3043],[-0.15,1.7926,0.3279],[-0.14,1.99,0.3456],[-0.13,1.7898,0.3277],[-0.12,2.1499,0.3592],[-0.11,2.0361,0.3495],[-0.1,2.3043,0.3718],[-0.09,2.4845,0.3861],[-0.08,2.467,0.3847],[-0.07,2.6742,0.4005],[-0.06,2.8201,0.4113],[-0.05,3.1583,0.4353]]},"lin_100K":[[-0.33,1.9679,0.3436],[-0.33,23.0238,0.3484],[-0.32,2.0049,0.3469],[-0.32,23.1007,0.355],[-0.31,1.8659,0.3346],[-0.31,15.617,0.3115],[-0.31,23.1063,0.3555],[-0.30882,8.8166,0.3301],[-0.3,1.9367,0.3409],[-0.3,15.7721,0.3261],[-0.3,23.2193,0.3649],[-0.29823,8.9393,0.3411],[-0.29,2.0985,0.3548],[-0.29,16.0789,0.3532],[-0.29,23.519,0.3887],[-0.28765,9.2108,0.3642],[-0.28,2.0618,0.3517],[-0.28,16.3578,0.3761],[-0.28,23.6623,0.3996],[-0.27706,9.3646,0.3767],[-0.27,2.1156,0.3563],[-0.27,16.4824,0.3859],[-0.27,23.9027,0.4173],[-0.26647,9.7176,0.4038],[-0.26,2.0009,0.3465],[-0.26,16.8359,0.4125],[-0.26,24.3472,0.4481],[-0.25588,10.192,0.4376],[-0.25,2.0775,0.3531],[-0.25,17.3634,0.4492],[-0.25,24.5729,0.463],[-0.24529,10.4628,0.4558],[-0.24,1.9838,0.345],[-0.24,17.6201,0.466],[-0.24,24.9401,0.4862],[-0.23471,10.7883,0.4768],[-0.23,1.956,0.3426],[-0.23,17.5999,0.4647],[-0.23,24.8961,0.4835],[-0.22412,10.8426,0.4801],[-0.22,1.8421,0.3325],[-0.22,17.5408,0.4609],[-0.22,24.8785,0.4824],[-0.21353,10.6303,0.4667],[-0.21,1.7528,0.3243],[-0.21,17.1998,0.4381],[-0.21,24.6786,0.4698],[-0.20294,10.3727,0.4498],[-0.2,1.7026,0.3196],[-0.2,16.8683,0.4148],[-0.2,24.2643,0.4426],[-0.19235,9.9556,0.4211],[-0.19,1.8745,0.3353],[-0.19,16.5279,0.3894],[-0.19,24.0465,0.4275],[-0.18176,9.7862,0.4088],[-0.18,1.8615,0.3342],[-0.18,16.4558,0.3838],[-0.18,24.0434,0.4273],[-0.17118,9.6427,0.3982],[-0.17,1.859,0.334],[-0.17,16.1268,0.3572],[-0.17,23.5717,0.3928],[-0.16059,9.3247,0.3734],[-0.16,1.8397,0.3322],[-0.16,16.0938,0.3544],[-0.16,23.4446,0.383],[-0.15,1.8734,0.3353],[-0.15,9.3284,0.3738],[-0.15,16.1608,0.3601],[-0.15,23.3245,0.3734],[-0.14,16.1082,0.3557]],"miao_s2":{"LSCO12":[[-0.1,32.5782],[-0.09001,32.4688],[-0.08002,33.2395],[-0.07002,32.9309],[-0.06003,33.3277],[-0.05004,33.2836],[-0.04005,34.8037],[-0.03005,35.3556],[-0.02006,37.4947],[-0.01007,45.6066],[6e-05,46.4425],[0.01006,52.4612],[0.02005,49.6626],[0.03004,40.6901],[0.04003,36.9657],[0.05003,33.9219],[0.06002,34.056],[0.07001,32.3807],[0.08,32.8427],[0.09,33.2836],[0.09999,31.0581]],"LSCO17":[[-0.1,35.9076],[-0.09001,34.6062],[-0.08002,35.3556],[-0.07002,35.3115],[-0.06003,35.8847],[-0.05004,35.6642],[-0.04005,36.3255],[-0.03005,38.4188],[-0.02006,42.5629],[-0.01007,48.5375],[6e-05,50.3451],[0.01006,49.1106],[0.02005,43.3141],[0.03004,37.6481],[0.04003,35.2675],[0.05003,35.114],[0.06002,34.6732],[0.07001,32.7986],[0.08,33.6151],[0.09,32.423],[0.09999,33.2395]],"LSCO21":[[-0.1,32.9309],[-0.09339,33.7914],[-0.08662,33.3717],[-0.08002,34.1865],[-0.07341,33.3929],[-0.06664,33.0631],[-0.06003,33.3277],[-0.05327,32.7104],[-0.04665,33.5922],[-0.04005,35.9958],[-0.03329,35.0682],[-0.02667,35.2445],[-0.02006,38.8826],[-0.0133,42.0797],[-0.00668,44.9436],[6e-05,48.273],[0.00668,47.4353],[0.0133,44.7901],[0.02005,39.0148],[0.02667,37.008],[0.03329,36.1492],[0.04003,35.1793],[0.04665,34.5621],[0.05327,33.9449],[0.06002,35.4879],[0.06664,33.4811],[0.0734,32.6223],[0.08,33.7244],[0.08662,32.3577],[0.09338,33.019],[0.09999,33.0861]]},"miao_f2":{"Fig2a_K":[[0.05001,30.2298,0.7675],[0.06006,28.6614,0.7456],[0.07012,30.0105,0.7675],[0.07992,29.4298,0.7566],[0.08995,31.4798,0.7895],[0.10002,30.4386,0.7675],[0.11005,30.6904,0.7781],[0.12013,28.6289,0.7456],[0.1299,31.9509,0.7895],[0.13996,31.4579,0.7895],[0.15001,31.414,0.7895],[0.16006,32.8395,0.8009],[0.17012,30.4711,0.7675],[0.17989,31.9184,0.7895],[0.18997,31.5456,0.7895],[0.2,31.8632,0.7895],[0.21007,33.0807,0.8],[0.22011,37.0175,0.8553],[0.2299,39.4404,0.8772],[0.23996,37.1816,0.8553],[0.25001,32.4447,0.8009],[0.26006,30.0544,0.7675],[0.27012,29.1553,0.757],[0.27992,29.9228,0.7675],[0.28995,29.2754,0.7566],[0.30002,29.6377,0.757],[0.31005,29.857,0.7675],[0.32013,31.2053,0.7785],[0.3299,28.8807,0.7566],[0.33996,30.5588,0.7781],[0.35001,30.986,0.7785]],"Fig2b_H":[[0.05001,26.3666,0.7207],[0.06006,25.6955,0.7111],[0.07012,25.8757,0.7103],[0.07992,26.4659,0.7207],[0.08995,25.2751,0.7007],[0.10002,25.585,0.7107],[0.11005,25.3952,0.7007],[0.12013,25.1446,0.7007],[0.1299,25.2951,0.7007],[0.13996,25.1446,0.7308],[0.15001,24.7946,0.7007],[0.16006,24.5039,0.6907],[0.17012,25.5153,0.7103],[0.17989,25.0749,0.7312],[0.18997,24.7249,0.6907],[0.2,25.4953,0.7007],[0.21007,25.3952,0.7007],[0.22011,28.1477,0.7408],[0.2299,30.2106,0.7708],[0.23996,27.7873,0.7408],[0.25001,23.5637,0.6807],[0.26006,22.8926,0.6711],[0.27012,23.5028,0.6807],[0.27992,22.0718,0.6607],[0.28995,23.4532,0.6807],[0.30002,21.8315,0.6511],[0.31005,23.0928,0.6711],[0.32013,22.0421,0.6607],[0.3299,22.312,0.6607],[0.33996,22.1919,0.6607],[0.35001,20.2595,0.6307]]}}""")

# C. C. Tam et al., PRB 113, 174506 (2026) [arXiv:2508.08885]:
# Fig. 7 (cdf_energies2.pdf) O-K 4a-CDF peak heights at E = [0, 14.5, 39.0] meV
TAM_FIG7 = {
    0.110: {"Tc": 24.2, "T_plotted": 31.0,
            "I": np.array([1.4220, 0.6267, 0.3665]),
            "err": np.array([0.4979, 0.1916, 0.0354]),
            "tam_curve": np.array([0.2707, 0.6253, 0.3668]),
            "tam_G_plotted": 12.488},
    0.125: {"Tc": 31.0, "T_plotted": 34.0,
            "I": np.array([1.5564, 0.6530, 0.3203]),
            "err": np.array([0.4566, 0.1166, 0.0512]),
            "tam_curve": np.array([0.4560, 0.6528, 0.3203]),
            "tam_G_plotted": 9.200},
    0.160: {"Tc": 38.4, "T_plotted": 39.0,
            "I": np.array([1.2626, 0.5280, 0.3023]),
            "err": np.array([0.7673, 0.1100, 0.0465]),
            "tam_curve": np.array([0.2897, 0.5277, 0.3023]),
            "tam_G_plotted": 12.257},
}

# Tam et al. (2026) Fig. 6 (cdw_phase6.pdf) unscaled fitted amplitudes & xi_Tam = 1/sigma_q
# Note: in Fig. 6, Cu-L3 [-18,18] was plotted x2, Cu-L3 [18,54] was plotted x4.
TAM_FIG6_CU_BROAD = [
    # (x, Tc, I_qe, e_qe, xi_qe_Tam, exi_qe, I_in, e_in, xi_in_Tam, exi_in)
    (0.110, 24.2, 1.197/2, 0.170/2, 18.707, 1.669, 2.658/4, 0.381/4, 26.310, 2.056),
    (0.125, 31.0, 1.766/2, 0.100/2, 14.851, 0.581, 2.732/4, 0.447/4, 29.123, 2.666),
    (0.160, 38.4, 1.744/2, 0.141/2, 15.040, 0.000, 1.606/4, 0.455/4, 33.647, 4.623),
]
TAM_FIG6_OK_NARROW = {0.110: (4.463, 0.667, 52.277, 3.557),
                      0.125: (5.445, 0.613, 50.818, 2.840),
                      0.160: (1.923, 1.041, 36.868, 7.580)}
TAM_FIG6_CU_NARROW = {0.110: (2.339/2, 0.272/2, 45.768, 2.232),
                      0.125: (3.856/2, 0.255/2, 48.296, 1.680),
                      0.160: (1.312/2, 0.339/2, 42.307, 6.170)}
TAM_FIG6_CU_QE_19 = (0.715/2, 0.074/2, 12.959, 1.017)  # x=0.190 broad QE (parabolic BG)
TAM_FIG6_OK_QE_19 = (0.197, 0.044, 0.216, 0.007)       # x=0.190 broad QE (I, eI, delta, edelta)

# Huang et al. (2026) [arXiv:2602.11011] Fig. S8 exact fitted (m, Gamma) in meV
HUANG_2026 = [
    (0.120, 24.0, 14.67, 0.057,  8.32, 0.048),
    (0.120, 28.0, 14.40, 0.090,  9.31, 0.074),
    (0.145, 24.0, 12.11, 0.187, 11.99, 0.121),
    (0.145, 38.0, 12.04, 0.093, 13.00, 0.059),
    (0.166, 24.0,  8.42, 0.521, 25.33, 0.132),
    (0.166, 31.0,  9.03, 1.060, 29.45, 0.269),
    (0.166, 50.0, 10.41, 1.120, 29.01, 0.333),
    (0.182, 24.0,  6.16, 1.190, 25.96, 0.225),
]

# von Arx et al. (2023) [arXiv:2206.06695] Fig. 4 exact extracted values
VON_ARX_FIG4 = [
    (0.120, "med(129meV)",       0.2302, 0.0020, 60.44, 1.49),
    (0.125, "med(129meV)_LESCO", 0.2331, 0.0013, 62.47, 8.27),
    (0.138, "med(129meV)",       0.2381, 0.0010, 42.60, 4.36),
    (0.145, "med(129meV)",       0.2398, 0.0055, 18.01, 6.10),
    (0.145, "hi(33meV)",         0.2402, 0.0020, 18.01, 2.50),
    (0.160, "hi(33meV)",         0.2352, 0.0086, 11.36, 2.14),
]

# ============================================================================
# SPECTRAL & STATISTICAL HELPER FUNCTIONS
# ============================================================================
def bose_w(w, T):
    """Return [n(w, T) + 1] * w, continuous at w = 0 where limit is kB * T."""
    w = np.asarray(w, dtype=float)
    x = w / (kB_meV * T)
    out = np.empty_like(w)
    small = np.abs(x) < 1e-6
    out[small] = kB_meV * T * (1.0 + 0.5 * x[small] + x[small]**2 / 12.0)
    xs = x[~small]
    out[~small] = np.where(
        xs > 500.0, w[~small],
        np.where(xs < -500.0, 0.0, w[~small] / (1.0 - np.exp(-np.clip(xs, -500.0, 500.0))))
    )
    return out

def S_relax(w, Gamma, T):
    """Overdamped relaxational dynamic structure factor S(w) = [n(w)+1] * Gamma*w / (w^2 + Gamma^2)."""
    return bose_w(w, T) * Gamma / (np.asarray(w, dtype=float)**2 + Gamma**2)

def S_huang(w, m, Gamma, T):
    """Huang et al. (2026) Eq. (1): chi = [m^2 - (w + i*Gamma)^2]^(-1), S = [n(w)+1] Im chi."""
    w = np.asarray(w, dtype=float)
    return bose_w(w, T) * (2.0 * Gamma) / ((m**2 + Gamma**2 - w**2)**2 + (2.0 * Gamma * w)**2)

def pV_kernel(w, fwhm, eta_L):
    """Unit-area pseudo-Voigt resolution kernel."""
    w = np.asarray(w, dtype=float)
    hwhm = 0.5 * fwhm
    sig = fwhm / (2.0 * np.sqrt(2.0 * np.log(2.0)))
    G = np.exp(-0.5 * (w / sig)**2) / (np.sqrt(2.0 * np.pi) * sig)
    L = (hwhm / np.pi) / (w**2 + hwhm**2)
    return (1.0 - eta_L) * G + eta_L * L

def pV_unit_height(w, fwhm, eta_L):
    """Unit-height pseudo-Voigt basis function (Tam Eq. 1)."""
    w = np.asarray(w, dtype=float)
    hwhm = 0.5 * fwhm
    sig = fwhm / (2.0 * np.sqrt(2.0 * np.log(2.0)))
    return (1.0 - eta_L) * np.exp(-0.5 * (w / sig)**2) + eta_L / (1.0 + (w / hwhm)**2)

def convolve_S(Sfn, w_eval, fwhm, eta_L, w_max=500.0, dw=0.25):
    wg = np.arange(-w_max, w_max + 0.5 * dw, dw)
    sv = Sfn(wg)
    return np.array([np.trapezoid(sv * pV_kernel(we - wg, fwhm, eta_L), wg) for we in w_eval])

def project_5peak_tam(Sfn, fwhm_res, eta_res, fwhm_qe=27.0, eta_qe=0.504, fwhm_ph=26.5):
    """Exact least-squares projection onto Tam et al. Eq.(1) 5-peak O-K model."""
    w_fit = np.arange(-100.0, 200.5, 0.5)
    y_conv = convolve_S(Sfn, w_fit, fwhm_res, eta_res, w_max=500.0, dw=0.25)
    sig_ph = fwhm_ph / (2.0 * np.sqrt(2.0 * np.log(2.0)))
    X = np.column_stack([
        pV_unit_height(w_fit, fwhm_qe, eta_qe),
        np.exp(-0.5 * ((w_fit - 14.5) / sig_ph)**2),
        np.exp(-0.5 * ((w_fit - 39.0) / sig_ph)**2),
        np.exp(-0.5 * ((w_fit - 56.0) / sig_ph)**2),
        np.exp(-0.5 * ((w_fit - 78.0) / sig_ph)**2),
        np.ones_like(w_fit),
        w_fit / 100.0,
    ])
    beta, _, _, _ = np.linalg.lstsq(X, y_conv, rcond=None)
    return beta[:5]

def bayesian_ul95(mu, sigma):
    """95% credible upper bound for non-negative amplitude A >= 0 under flat prior."""
    p0 = norm.cdf(-mu / sigma)
    return float(mu + sigma * norm.ppf(p0 + 0.95 * (1.0 - p0)))

def sample_truncated_pos(mu, sigma, rng, n=200000):
    """Exact inverse-CDF sampling from N(mu, sigma^2) truncated to A >= 0."""
    p0 = norm.cdf(-mu / sigma)
    u = rng.uniform(p0, 1.0 - 1e-12, size=n)
    return mu + sigma * norm.ppf(u)

def fit_linear_peak(H, I, err, cols):
    """Exact WLS/OLS linear peak fit returning (beta, stderr, chi2_red_or_rms, birge_stderr)."""
    X = np.column_stack(cols)
    dof = len(H) - X.shape[1]
    if err is None:
        beta, _, _, _ = np.linalg.lstsq(X, I, rcond=None)
        resid = I - X @ beta
        s2 = np.sum(resid**2) / dof
        cov = s2 * np.linalg.inv(X.T @ X)
        se = np.sqrt(np.diag(cov))
        return beta, se, float(np.sqrt(s2)), se
    W = np.diag(1.0 / err**2)
    cov = np.linalg.inv(X.T @ W @ X)
    beta = cov @ (X.T @ W @ I)
    chi2r = float(np.sum(((I - X @ beta) / err)**2) / dof)
    se = np.sqrt(np.diag(cov))
    se_birge = se * np.sqrt(max(1.0, chi2r))
    return beta, se, chi2r, se_birge

# ============================================================================
# SECTION 0: AXIS-TICK CALIBRATION PRECISION VERIFICATION
# ============================================================================
print("=" * 78)
print("SECTION 0: VECTOR PDF AXIS-TICK CALIBRATION PRECISION")
print("=" * 78)
TICK_CHECKS = [
    ("Tam Fig.7 y-axis (I)",         [-112.467, -67.013, -21.559], [0.0, 1.0, 2.0]),
    ("Tam Fig.7 x-axis (E)",         [21.742, 69.805, 117.867],    [0.0, 40.0, 80.0]),
    ("Tam Fig.6 row0 y (I)",         [-78.379, -59.574, -40.766, -21.961], [0.0, 2.0, 4.0, 6.0]),
    ("Tam Fig.6 row1 y (xi)",        [-148.152, -130.602, -113.047, -95.496], [0.0, 20.0, 40.0, 60.0]),
    ("Tam Fig.6 row2 y (delta)",     [-212.863, -187.547, -162.230], [0.20, 0.25, 0.30]),
    ("vonArx Fig.4 x (doping)",      [56.473, 88.727, 120.984, 153.238, 185.496], [0.12, 0.13, 0.14, 0.15, 0.16]),
    ("vonArx Fig.4b y (xi)",         [-82.078, -100.078, -118.078], [75.0, 50.0, 25.0]),
    ("Lin Fig.2i x (H)",             [311.9558, 319.0638, 326.1718, 333.2798, 340.3878, 347.4959, 354.6039],
                                     [-0.35, -0.30, -0.25, -0.20, -0.15, -0.10, -0.05]),
    ("Lin Fig.2i y (I)",             [66.0610, 95.7440, 125.4270, 155.1100], [0.0, 10.0, 20.0, 30.0]),
    ("Miao Fig.S2 x (K)",            [59.75, 144.75, 229.88],      [-0.1, 0.0, 0.1]),
    ("Miao Fig.S2 y (I)",            [16.00, 72.75, 129.38, 186.12], [60.0, 50.0, 40.0, 30.0]),
    ("Miao Fig.2c y (I)",            [55.0, 132.88, 210.88, 288.75], [40.0, 30.0, 20.0, 10.0]),
]
max_rel_cal = 0.0
for name, tks, vals in TICK_CHECKS:
    tks_a, vals_a = np.array(tks), np.array(vals)
    c = np.polyfit(vals_a, tks_a, 1)
    max_pt = float(np.max(np.abs(tks_a - np.polyval(c, vals_a))))
    rel = (max_pt / abs(c[0])) / abs(vals_a[-1] - vals_a[0])
    max_rel_cal = max(max_rel_cal, rel)
    print(f"  {name:28s}: max_pt_err={max_pt:.4f} pt, rel_err={rel:.2e}")
assert max_rel_cal < 3.0e-4, f"Calibration error too large: {max_rel_cal}"
print(f"PASS: All 12 calibrated vector axes have relative linearity error <= {max_rel_cal:.2e}.")

pdf_fig7 = "/workspace/work/PC-004256/papers/src_2508.08885/cdf_energies2.pdf"
if os.path.exists(pdf_fig7):
    with open(pdf_fig7, "rb") as _f:
        raw = _f.read()
    all_st = "\n".join(zlib.decompress(s).decode("latin1", errors="ignore")
                       for s in re.findall(b"stream\r?\n(.*?)\r?\nendstream", raw, re.S) if s.startswith(b"x"))
    assert "112.467" in all_st and "21.559" in all_st
    print("PASS: Local arXiv PDF cross-check verified (cdf_energies2.pdf ticks match verbatim).")

# ============================================================================
# SECTION 1: AUDIT & RESOLUTION-CONVOLVED DECONVOLUTION OF TAM ET AL. (2026)
# ============================================================================
print("\n" + "=" * 78)
print("SECTION 1: AUDIT & KERNEL-SENSITIVITY ANALYSIS OF TAM ET AL. (2026) FIG. 7")
print("=" * 78)

E_ok = np.array([0.0, 14.5, 39.0])
chi2_tam_total = 0.0
z_list = []
for x, d in TAM_FIG7.items():
    m_unc = S_relax(E_ok, d["tam_G_plotted"], d["T_plotted"])
    A_unc = d["tam_curve"][2] / m_unc[2]
    pred_unc = A_unc * m_unc
    max_curve_diff = float(np.max(np.abs(pred_unc - d["tam_curve"])))
    c2_i = float(np.sum(((d["I"] - d["tam_curve"]) / d["err"])**2))
    z_i = float((d["I"][0] - d["tam_curve"][0]) / d["err"][0])
    chi2_tam_total += c2_i
    z_list.append(z_i)
    print(f"  x={x:.3f} (Tc={d['Tc']:.1f}K, T_plot={d['T_plotted']:.1f}K): G_plot={d['tam_G_plotted']:.3f} meV, "
          f"max|unconv-plot|={max_curve_diff:.5f}, QE obs/pred={d['I'][0]/d['tam_curve'][0]:.2f}x (+{z_i:.2f}sig), chi2={c2_i:.3f}")
    assert max_curve_diff < 0.002

p_tam = float(1.0 - chi2_dist.cdf(chi2_tam_total, df=3))
z_comb = float(np.sum(z_list) / np.sqrt(3.0))
G_tam_mean = float(np.mean([d["tam_G_plotted"] for d in TAM_FIG7.values()]))
m01_tam = float(np.mean([d["tam_curve"][0] / d["tam_curve"][1] for d in TAM_FIG7.values()]))
fstat_tam = float(np.mean([(d["I"][0] - d["tam_curve"][0]) / d["I"][0] for d in TAM_FIG7.values()]))
rM_tam = float(np.mean([d["I"][0] / d["tam_curve"][0] for d in TAM_FIG7.values()]))
print(f"  --> Tam plotted curves: mean Gamma={G_tam_mean:.3f} meV (paper reports 11.3 meV); "
      f"m0/m1={m01_tam:.2f}, f_stat={fstat_tam*100:.1f}%, rM={rM_tam:.2f}x; "
      f"combined chi2={chi2_tam_total:.2f} (dof=3, p={p_tam:.4f}, combined QE excess +{z_comb:.2f} sigma)")
assert abs(G_tam_mean - 11.315) < 0.01
assert chi2_tam_total > 12.5 and p_tam < 0.006

print("\n  Resolution-kernel & Eq.(1) 5-peak projection sensitivity (true T = T_c):")
configs = [
    ("Direct conv, Gauss 27.0 meV (eta=0)",   27.0, 0.000, "direct"),
    ("Direct conv, Gauss 25.5 meV (eta=0)",   25.5, 0.000, "direct"),
    ("Direct conv, pV 27.0 meV (eta=0.504)",  27.0, 0.504, "direct"),
    ("Direct conv, Lorentz 27.0 meV (eta=1)", 27.0, 1.000, "direct"),
    ("5-peak proj, Gauss 27.0 meV (eta=0)",   27.0, 0.000, "5peak"),
    ("5-peak proj, pV 27.0 meV (eta=0.504)",  27.0, 0.504, "5peak"),
    ("5-peak proj, Lorentz 27.0 meV (eta=1)", 27.0, 1.000, "5peak"),
]
sens_out = {}
for label, fwhm, eta, mode in configs:
    g2_list, fstat_list, rM_list, m01_list = [], [], [], []
    chi2_3_sum = 0.0
    for x, d in TAM_FIG7.items():
        T = d["Tc"]; I_obs, err = d["I"], d["err"]
        def m3(G):
            Sfn = lambda w: S_relax(w, G, T)
            if mode == "direct":
                return convolve_S(Sfn, E_ok, fwhm, eta)
            b5 = project_5peak_tam(Sfn, fwhm, eta, fwhm_qe=fwhm, eta_qe=0.504, fwhm_ph=26.5)
            return np.array([b5[0], b5[1], b5[2]])
        targ = I_obs[1] / I_obs[2]
        def rdiff(g):
            mv_g = m3(g)
            return 1e9 if mv_g[2] <= 0 else mv_g[1] / mv_g[2] - targ
        try:
            g2 = brentq(rdiff, 0.5, 80.0, xtol=1e-4)
        except ValueError:
            gs_b = np.linspace(0.5, 80.0, 160)
            g2 = float(gs_b[int(np.argmin([abs(rdiff(g)) for g in gs_b]))])
        mv = m3(g2)
        pred = (I_obs[2] / mv[2]) * mv
        g2_list.append(g2)
        m01_list.append(mv[0] / mv[1])
        fstat_list.append((I_obs[0] - pred[0]) / I_obs[0])
        rM_list.append(I_obs[0] / pred[0])
        def c2_fn(g_arr):
            g = g_arr[0]
            if g <= 0.05 or g > 200.0: return 1e12
            m = m3(g)
            w = 1.0 / err**2
            A = max(0.0, np.sum(w * m * I_obs) / np.sum(w * m**2))
            return float(np.sum(((I_obs - A * m) / err)**2))
        gs = np.geomspace(0.1, 60.0, 60)
        g0 = gs[int(np.argmin([c2_fn([g]) for g in gs]))]
        res = minimize(c2_fn, [g0], method="Nelder-Mead", options={"xatol": 1e-3, "fatol": 1e-5})
        chi2_3_sum += res.fun
    pval = float(1.0 - chi2_dist.cdf(chi2_3_sum, df=3))
    sens_out[label] = (np.mean(g2_list), chi2_3_sum, pval, np.mean(fstat_list), np.mean(rM_list))
    print(f"  {label:39s} | G2={np.mean(g2_list):5.2f} ({g2_list[0]:.1f},{g2_list[1]:.1f},{g2_list[2]:.1f}) | "
          f"m0/m1={np.mean(m01_list):4.2f} | chi2_3={chi2_3_sum:5.2f} (p={pval:.4f}) | "
          f"f_stat={np.mean(fstat_list)*100:4.1f}% | rM={np.mean(rM_list):.2f}x")

assert 7.2 < sens_out["Direct conv, Gauss 27.0 meV (eta=0)"][0] < 7.4
assert sens_out["Direct conv, Gauss 27.0 meV (eta=0)"][1] > 8.1
assert sens_out["5-peak proj, Gauss 27.0 meV (eta=0)"][1] > 11.5

sig_27 = 27.0 / (2.0 * np.sqrt(2.0 * np.log(2.0)))
R0_R14_gauss = float(np.exp(14.5**2 / (2.0 * sig_27**2)))
R0_R14_pV = float(pV_kernel([0.0], 27.0, 0.504)[0] / pV_kernel([14.5], 27.0, 0.504)[0])
area_pV_over_G = (1.0 - 0.504) + 0.504 * (np.pi / 2.0) / np.sqrt(np.pi / (4.0 * np.log(2.0)))
print(f"\n  Static-limit resolution ratio R(0)/R(14.5): Gauss(27meV)={R0_R14_gauss:.4f}, pV(0.504,27meV)={R0_R14_pV:.4f}")
print(f"  Observed O-K peak-height ratios I_QE/I_LA: x=0.11:{1.4220/0.6267:.3f}, x=0.125:{1.5564/0.6530:.3f}, x=0.16:{1.2626/0.5280:.3f}")
print(f"  Observed O-K peak-height ratios I_QE/I_B1g: x=0.11:{1.4220/0.3665:.2f}, x=0.125:{1.5564/0.3203:.2f}, x=0.16:{1.2626/0.3023:.2f}")
print(f"  Unit-height integrated area ratio pV(eta=0.504)/Gauss = {area_pV_over_G:.4f}x "
      f"(x=0.11,0.19 FWHM-adjusted: {area_pV_over_G * 27.0/25.5:.4f}x)")
assert abs(R0_R14_gauss - 2.2247) < 0.001
assert abs(area_pV_over_G - 1.2397) < 0.001

# 5-peak Eq.(1) basis correlation matrix (quantifying QE-LA overlap anti-correlation)
w_5p = np.arange(-100.0, 200.5, 0.5)
s_p5 = 26.5 / (2.0 * np.sqrt(2.0 * np.log(2.0)))
X5 = np.column_stack([
    pV_unit_height(w_5p, 27.0, 0.504),
    np.exp(-0.5 * ((w_5p - 14.5) / s_p5)**2),
    np.exp(-0.5 * ((w_5p - 39.0) / s_p5)**2),
    np.exp(-0.5 * ((w_5p - 56.0) / s_p5)**2),
    np.exp(-0.5 * ((w_5p - 78.0) / s_p5)**2),
    np.ones_like(w_5p), w_5p / 100.0,
])
C5 = np.linalg.inv(X5.T @ X5)
D5 = np.sqrt(np.diag(C5))
Corr5 = C5 / np.outer(D5, D5)
print(f"  Tam 5-peak Eq.(1) correlation: rho(QE, LA) = {Corr5[0,1]:+.3f}, rho(QE, B1g) = {Corr5[0,2]:+.3f}")
assert abs(Corr5[0, 1] - (-0.641)) < 0.005

# ============================================================================
# SECTION 2: CU-L3 & O-K AUDIT AT x=0.190 & 0.215, BACKGROUND SENSITIVITY,
#            STATIC CEILING CHECK, AND (Gamma, alpha_el) DEGENERACY CURVE
# ============================================================================
print("\n" + "=" * 78)
print("SECTION 2: CU-L3 & O-K x=0.190/0.215 AUDIT & (Gamma, alpha_el) DEGENERACY")
print("=" * 78)

w1_cu = np.linspace(-18.0, 18.0, 145)
w2_cu = np.linspace(18.0, 54.0, 145)

def R_Cu_pred(Sfn, fwhm, eta):
    d1 = float(np.trapezoid(convolve_S(Sfn, w1_cu, fwhm, eta), w1_cu))
    d2 = float(np.trapezoid(convolve_S(Sfn, w2_cu, fwhm, eta), w2_cu))
    s1 = float(np.trapezoid(pV_kernel(w1_cu, fwhm, eta), w1_cu))
    s2 = float(np.trapezoid(pV_kernel(w2_cu, fwhm, eta), w2_cu))
    return d1 / d2, s1 / s2, (d1, d2, s1, s2)

def solve_gamma_upper_bound(R_eff, T, fwhm, eta):
    """Solve R_Cu(Gamma, T) = R_eff cleanly. Returns None if R_eff >= R_stat (no physical solution!)."""
    s1 = float(np.trapezoid(pV_kernel(w1_cu, fwhm, eta), w1_cu))
    s2 = float(np.trapezoid(pV_kernel(w2_cu, fwhm, eta), w2_cu))
    r_stat = s1 / s2
    if R_eff >= r_stat:
        return None, r_stat
    r_min = R_Cu_pred(lambda w: S_relax(w, 200.0, T), fwhm, eta)[0]
    if R_eff <= r_min:
        return np.inf, r_stat
    # Check small-Gamma bracket safely down to 1e-4 meV without ever returning a floor!
    r_lo = R_Cu_pred(lambda w: S_relax(w, 1e-3, T), fwhm, eta)[0]
    if R_eff >= r_lo:
        return None, r_stat
    g_sol = float(brentq(lambda g: R_Cu_pred(lambda w: S_relax(w, g, T), fwhm, eta)[0] - R_eff,
                         1e-3, 200.0, xtol=1e-3))
    return g_sol, r_stat

print("  2a. Static ceiling R_stat & model R_Cu(Gamma, T=33.5K) across resolution kernels:")
r11_pV37 = None
r26_pV37 = None
rstat_pV37 = None
rstat_pV329 = None
for fwhm, eta, kname in [(37.0, 0.0, "Gauss 37meV"), (37.0, 0.50, "pV(0.50) 37meV"),
                         (32.88, 0.578, "pV(0.578) 32.9meV [x=0.19]"),
                         (32.88, 0.0, "Gauss 32.9meV"),
                         (44.05, 0.389, "pV(0.389) 44.1meV [x=0.11]"),
                         (37.0, 1.0, "Lorentz 37meV")]:
    r11, rstat, _ = R_Cu_pred(lambda w: S_relax(w, 11.3, 33.5), fwhm, eta)
    r26, _, _     = R_Cu_pred(lambda w: S_relax(w, 26.0, 33.5), fwhm, eta)
    r2, _, _      = R_Cu_pred(lambda w: S_relax(w,  2.0, 33.5), fwhm, eta)
    print(f"    {kname:28s}: R_stat={rstat:5.2f} | G=2:{r2:.3f} | G=11.3:{r11:.3f} | G=26:{r26:.3f}")
    assert 0.77 <= r11 <= 0.81
    if kname == "pV(0.50) 37meV":
        r11_pV37, r26_pV37, rstat_pV37 = r11, r26, rstat
    if kname == "pV(0.578) 32.9meV [x=0.19]":
        rstat_pV329 = rstat
assert abs(rstat_pV37 - 4.507) < 0.01
assert abs(rstat_pV329 - 5.221) < 0.01

print("\n  2b. Observed Tam Cu-L3 broad 4a ratios (x = 0.110, 0.125, 0.160):")
for x, Tc, I1, e1, xi1, exi1, I2, e2, xi2, exi2 in TAM_FIG6_CU_BROAD:
    Rh = I1 / I2
    eRh = Rh * np.sqrt((e1/I1)**2 + (e2/I2)**2)
    A1, A2 = I1 / xi1, I2 / xi2
    Ra = A1 / A2
    eRa = Ra * np.sqrt((e1/I1)**2 + (exi1/xi1)**2 + (e2/I2)**2 + (exi2/xi2)**2)
    r_d, _, _ = R_Cu_pred(lambda w, T=Tc: S_relax(w, 11.3, T), 37.0, 0.50)
    print(f"    x={x:.3f} (Tc={Tc:.1f}K): R_height={Rh:.2f}+/-{eRh:.2f} (alpha_11={Rh/r_d:.2f}x) | "
          f"R_area={Ra:.2f}+/-{eRa:.2f} (alpha_11={Ra/r_d:.2f}x) [R_dyn(11.3)={r_d:.2f}]")

print("\n  2c. Background-sensitivity audit of Tam Cu-L3 x=0.190 ([-18,18] & [18,54] meV):")
arr_cu19_qe = np.array(BUNDLE["cu_x0.19_qe"])
H1, I1 = arr_cu19_qe[:, 0], arr_cu19_qe[:, 1]
G44 = np.exp(-0.5 * ((H1 - 0.240) / 0.044)**2)
bq, seq, rmsq, _ = fit_linear_peak(H1, I1, None, [G44, np.ones_like(H1), H1-0.24, (H1-0.24)**2])
bc, sec, rmsc, _ = fit_linear_peak(H1, I1, None, [G44, np.ones_like(H1), H1-0.24, (H1-0.24)**2, (H1-0.24)**3])
sse_q = float(rmsq**2 * (len(H1) - 4))
sse_c = float(rmsc**2 * (len(H1) - 5))

# Physical exponential specular + high-H tail background (with and without broad 4a Gaussian)
def mod_exp_only(H, c0, c1, a_s, L_s, a_h, L_h):
    return c0 + c1*(H - 0.24) + a_s*np.exp(-(H - 0.10)/L_s) + a_h*np.exp((H - 0.38)/L_h)
def mod_exp_peak(H, A, c0, c1, a_s, L_s, a_h, L_h):
    return A*np.exp(-0.5*((H - 0.240)/0.044)**2) + mod_exp_only(H, c0, c1, a_s, L_s, a_h, L_h)

pe0, _ = curve_fit(mod_exp_only, H1, I1, p0=[0.6, -1.0, 1.0, 0.03, 0.2, 0.02],
                   bounds=([0, -10, 0, 0.005, 0, 0.003], [5, 10, 10, 0.2, 5, 0.2]), maxfev=50000)
sse_e0 = float(np.sum((I1 - mod_exp_only(H1, *pe0))**2))
rms_e0 = float(np.sqrt(sse_e0 / (len(H1) - 6)))
pe1, ce1 = curve_fit(mod_exp_peak, H1, I1, p0=[0.05] + list(pe0),
                     bounds=([-2, 0, -10, 0, 0.005, 0, 0.003], [2, 5, 10, 10, 0.2, 5, 0.2]), maxfev=50000)
sse_e1 = float(np.sum((I1 - mod_exp_peak(H1, *pe1))**2))
rms_e1 = float(np.sqrt(sse_e1 / (len(H1) - 7)))
se_e1_A = float(np.sqrt(ce1[0, 0]))
sse_ratio_qe = sse_q / sse_e0

# Restricted specular-free window H in [0.15, 0.35]
m_mid = (H1 >= 0.15) & (H1 <= 0.35)
Hm, Im = H1[m_mid], I1[m_mid]
G44m = np.exp(-0.5 * ((Hm - 0.240) / 0.044)**2)
bm_l, sem_l, rmsm_l, _ = fit_linear_peak(Hm, Im, None, [G44m, np.ones_like(Hm), Hm - 0.24])
bm_q, sem_q, rmsm_q, _ = fit_linear_peak(Hm, Im, None, [G44m, np.ones_like(Hm), Hm - 0.24, (Hm - 0.24)**2])

print(f"    [-18,18] x=0.190 Quad BG + G(0.044) : A={bq[0]:+.4f}+/-{seq[0]:.4f}, SSE={sse_q:.4f}, rms={rmsq:.4f} (Tam Fig.6: 0.3575+/-0.0370)")
print(f"    [-18,18] x=0.190 Cubic BG + G(0.044): A={bc[0]:+.4f}+/-{sec[0]:.4f}, SSE={sse_c:.4f}, rms={rmsc:.4f}")
print(f"    [-18,18] x=0.190 Exp-tails ONLY     : A= 0 (fixed),        SSE={sse_e0:.4f}, rms={rms_e0:.4f} ({sse_ratio_qe:.1f}x lower SSE than Quad+peak!)")
print(f"    [-18,18] x=0.190 Exp-tails + G(0.044): A={pe1[0]:+.4f}+/-{se_e1_A:.4f}, SSE={sse_e1:.4f}, rms={rms_e1:.4f}")
print(f"    [-18,18] x=0.190 H in [0.15,0.35]   : LinBG A={bm_l[0]:+.4f}+/-{sem_l[0]:.4f} (rms={rmsm_l:.4f}) | QuadBG A={bm_q[0]:+.4f}+/-{sem_q[0]:.4f} (rms={rmsm_q:.4f})")
assert sse_ratio_qe > 5.5 and abs(pe1[0]) < 0.01

bn19, sen19, _, _ = fit_linear_peak(H1, I1, None, [np.exp(-0.5*((H1-0.238)/0.012)**2), G44,
                                                   np.ones_like(H1), H1-0.24, (H1-0.24)**2])
ul_cu19_n = bayesian_ul95(bn19[0], sen19[0])
print(f"    [-18,18] x=0.190 narrow(0.012)      : {bn19[0]:+.4f}+/-{sen19[0]:.4f} => UL95={ul_cu19_n:.4f} ({ul_cu19_n/TAM_FIG6_CU_NARROW[0.125][0]*100:.2f}% of 1/8)")

# Denominator [18, 54] meV audit (full range and H>=0.12 excluding H=0.10-0.11 anomaly)
rng = np.random.default_rng(42)
arr_cu19_in = np.array(BUNDLE["cu_x0.19_inel"])
H2, I2 = arr_cu19_in[:, 0], arr_cu19_in[:, 1]
I1_19, e1_19 = TAM_FIG6_CU_QE_19[0], TAM_FIG6_CU_QE_19[1]
q19_samp = sample_truncated_pos(I1_19, e1_19, rng)

cu19_R_summary = {}
print("\n    [18,54] x=0.190 denominator fits & explicit static-ceiling check (Tam parabolic numerator 0.3575+/-0.0370):")
for rtag, mask2 in [("full [0.10,0.38]", np.ones(len(H2), dtype=bool)), ("H>=0.12", H2 >= 0.12)]:
    Hm2, Im2 = H2[mask2], I2[mask2]
    for deg, bg_lbl in [(1, "Linear BG"), (2, "Quad BG  ")]:
        for sp in [0.025, 0.044]:
            cols = [np.exp(-0.5*((Hm2-0.240)/sp)**2), np.exp(-0.5*((Hm2-0.295)/0.035)**2)] + [(Hm2-0.24)**d for d in range(deg+1)]
            b2, se2, rms2, _ = fit_linear_peak(Hm2, Im2, None, cols)
            ul2 = bayesian_ul95(b2[0], se2[0])
            R_lb = (I1_19 - 1.645 * e1_19) / ul2
            d_samp = sample_truncated_pos(float(b2[0]), float(se2[0]), rng)
            R_lb_joint = float(np.quantile(q19_samp / d_samp, 0.05))
            g37, rs37 = solve_gamma_upper_bound(R_lb, 33.5, 37.0, 0.50)
            g329, rs329 = solve_gamma_upper_bound(R_lb, 33.5, 32.88, 0.578)
            g_str = (f"NO SOLUTION (R_lb={R_lb:.2f} > R_stat={rs37:.2f})" if g37 is None
                     else f"Gamma<{g37:.2f} meV (pV37, alpha=1) / <{g329:.2f} meV (pV32.9)")
            print(f"      {rtag:16s} {bg_lbl} sig={sp:.3f}: 4a={b2[0]:+.4f}+/-{se2[0]:.4f} (rms={rms2:.4f}), UL95={ul2:.4f} | "
                  f"R_lb={R_lb:5.2f} (joint={R_lb_joint:5.2f}) => {g_str}")
            cu19_R_summary[(rtag, deg, sp)] = (R_lb, R_lb_joint, g37, g329)

# Strictly assert linear-BG R_lb exceeds static ceiling (diagnosing the withdrawn 0.05 meV floor bug!)
assert cu19_R_summary[("full [0.10,0.38]", 1, 0.025)][2] is None
assert cu19_R_summary[("full [0.10,0.38]", 1, 0.044)][2] is None
assert cu19_R_summary[("full [0.10,0.38]", 1, 0.025)][0] > rstat_pV37
assert cu19_R_summary[("full [0.10,0.38]", 1, 0.044)][0] > rstat_pV37

print("\n  2d. Exact (Gamma, alpha_el) matrix-element degeneracy table at Cu-L3 x=0.190 (pV 37 meV, T=33.5K):")
R_q_lo, R_q_hi = cu19_R_summary[("full [0.10,0.38]", 2, 0.044)][0], cu19_R_summary[("full [0.10,0.38]", 2, 0.025)][0]
R_j_lo, R_j_hi = cu19_R_summary[("full [0.10,0.38]", 2, 0.044)][1], cu19_R_summary[("full [0.10,0.38]", 2, 0.025)][1]
alpha_11_lo, alpha_11_hi = R_q_lo / r11_pV37, R_q_hi / r11_pV37
alpha_26_lo, alpha_26_hi = R_q_lo / r26_pV37, R_q_hi / r26_pV37
print(f"    Conservative quad-BG R_lb in [{R_q_lo:.2f}, {R_q_hi:.2f}] (joint 95% LB: [{R_j_lo:.2f}, {R_j_hi:.2f}]):")
print(f"      alpha_el allowing Gamma=11.3 meV: {alpha_11_lo:.2f} - {alpha_11_hi:.2f} (joint: {R_j_lo/r11_pV37:.2f} - {R_j_hi/r11_pV37:.2f})")
print(f"      alpha_el allowing Gamma=26.0 meV: {alpha_26_lo:.2f} - {alpha_26_hi:.2f} (joint: {R_j_lo/r26_pV37:.2f} - {R_j_hi/r26_pV37:.2f})")
for alpha in [1.0, 1.5, 2.0, 2.5, 3.0, 3.4, 4.0]:
    g_lo, _ = solve_gamma_upper_bound(R_q_hi / alpha, 33.5, 37.0, 0.50)
    g_hi, _ = solve_gamma_upper_bound(R_q_lo / alpha, 33.5, 37.0, 0.50)
    print(f"      alpha_el = {alpha:3.1f}: Gamma_max = {g_lo:5.2f} - {g_hi:5.2f} meV (tau_min = {HBAR_meV_ps/g_hi:.3f} - {HBAR_meV_ps/g_lo:.3f} ps)")
assert 2.45 < alpha_11_lo < 2.55 and 3.35 < alpha_11_hi < 3.45

print("\n  2e. O-K x=0.190 audit (QE, LA, B1g; joint 95% LBs) & x=0.190/0.215 narrow-CDW null bounds:")
for h0 in [0.216, 0.235]:
    res_h = {}
    for ch in ["QE", "LA", "B1g"]:
        arr = np.array(BUNDLE[f"ok_x0.19_{ch}"])
        H, I, err = arr[:, 0], arr[:, 1], arr[:, 2]
        b, se, c2r, seB = fit_linear_peak(H, I, err, [np.exp(-0.5*((H-h0)/0.040)**2), np.ones_like(H), H-0.20])
        ulB = bayesian_ul95(b[0], seB[0])
        res_h[ch] = (float(b[0]), float(se[0]), float(seB[0]), ulB, c2r)
        print(f"    O-K x=0.190 H0={h0:.3f} {ch:3s}: broad={b[0]:+.4f}+/-{se[0]:.4f} (Birge +/-{seB[0]:.4f}, UL95_B={ulB:.4f}, chi2r={c2r:.2f})")
    qs = sample_truncated_pos(res_h["QE"][0], res_h["QE"][2], rng)
    las = sample_truncated_pos(res_h["LA"][0], res_h["LA"][2], rng)
    bgs = sample_truncated_pos(res_h["B1g"][0], res_h["B1g"][2], rng)
    r_la_pt = res_h["QE"][0] / res_h["LA"][3]
    r_la_joint = float(np.quantile(qs / las, 0.05))
    r_bg_val = res_h["QE"][0] / res_h["B1g"][0]
    r_bg_err = r_bg_val * np.sqrt((res_h["QE"][2]/res_h["QE"][0])**2 + (res_h["B1g"][2]/res_h["B1g"][0])**2)
    r_bg_joint = float(np.quantile(qs / bgs, 0.05))
    print(f"      --> O-K H0={h0:.3f}: I_QE/I_LA joint 95% LB > {r_la_joint:.2f} (pt/UL95 = {r_la_pt:.2f}); "
          f"I_QE/I_B1g = {r_bg_val:.2f}+/-{r_bg_err:.2f} (joint 95% LB > {r_bg_joint:.2f}; vs 3.88-4.86 at x<=0.16)")
    if h0 == 0.216:
        assert abs(r_bg_val - 4.14) < 0.05

for xtag, xval in [("0.19", 0.190), ("0.215", 0.215)]:
    arr = np.array(BUNDLE[f"ok_x{xtag}_QE"])
    H, I, err = arr[:, 0], arr[:, 1], arr[:, 2]
    cols_n = [np.exp(-0.5*((H-0.235)/0.013)**2), np.ones_like(H), H-0.20]
    if xtag == "0.19":
        cols_n.insert(1, np.exp(-0.5*((H-0.235)/0.040)**2))
    bn, sen, c2n, senB = fit_linear_peak(H, I, err, cols_n)
    ul_raw = bayesian_ul95(bn[0], sen[0])
    ul_bir = bayesian_ul95(bn[0], senB[0])
    frac_raw = ul_raw / TAM_FIG6_OK_NARROW[0.125][0]
    frac_bir = ul_bir / TAM_FIG6_OK_NARROW[0.125][0]
    print(f"    O-K x={xval:.3f} narrow(sig=0.013): {bn[0]:+.4f}+/-{sen[0]:.4f} (Birge +/-{senB[0]:.4f}) "
          f"=> UL95={ul_raw:.4f} ({frac_raw*100:.2f}% of 1/8) | Birge UL95={ul_bir:.4f} ({frac_bir*100:.2f}% of 1/8)")
    if xtag == "0.215":
        bb, seb, c2b, sebB = fit_linear_peak(H, I, err, [np.exp(-0.5*((H-0.235)/0.040)**2), np.ones_like(H), H-0.20])
        ul_b_raw, ul_b_bir = bayesian_ul95(bb[0], seb[0]), bayesian_ul95(bb[0], sebB[0])
        print(f"    O-K x=0.215 broad(sig=0.040):  {bb[0]:+.4f}+/-{seb[0]:.4f} (Birge +/-{sebB[0]:.4f}) "
              f"=> UL95={ul_b_raw:.4f} ({ul_b_raw/5.445*100:.2f}% of 1/8 narrow, {ul_b_raw/1.5564*100:.1f}% of 1/8 broad) | Birge UL95={ul_b_bir:.4f}")

arr_cu21_qe = np.array(BUNDLE["cu_x0.215_qe"])
H21, I21 = arr_cu21_qe[:, 0], arr_cu21_qe[:, 1]
bn21, sen21, _, _ = fit_linear_peak(H21, I21, None, [np.exp(-0.5*((H21-0.238)/0.012)**2), np.ones_like(H21), H21-0.24, (H21-0.24)**2])
bb21, seb21, _, _ = fit_linear_peak(H21, I21, None, [np.exp(-0.5*((H21-0.240)/0.040)**2), np.ones_like(H21), H21-0.24, (H21-0.24)**2])
ul_cu21_n = bayesian_ul95(bn21[0], sen21[0])
ul_cu21_b = bayesian_ul95(bb21[0], seb21[0])
tam_cu21_frac = ul_cu21_n / TAM_FIG6_CU_NARROW[0.125][0]
print(f"    Cu-L3 [-18,18] x=0.215 narrow(0.012): {bn21[0]:+.4f}+/-{sen21[0]:.4f} => UL95={ul_cu21_n:.4f} ({tam_cu21_frac*100:.2f}% of 1/8)")
print(f"    Cu-L3 [-18,18] x=0.215 broad(0.040)@0.24: {bb21[0]:+.4f}+/-{seb21[0]:.4f} => UL95={ul_cu21_b:.4f}")
assert tam_cu21_frac < 0.032

print("\n  2f. Direct lineshape-resolution diagnostic (breaking (Gamma, alpha_el) degeneracy at T=33.5K, pV eta=0.50):")
w_fine = np.linspace(-80.0, 120.0, 1001)
for dE in [37.0, 27.0, 16.0, 10.0, 5.0]:
    out_str = []
    for G in [2.0, 6.0, 11.3]:
        y = convolve_S(lambda w, G=G: S_relax(w, G, 33.5), w_fine, dE, 0.50, w_max=400.0, dw=0.25)
        imax = int(np.argmax(y))
        epk = float(w_fine[imax])
        half = 0.5 * y[imax]
        wL = float(w_fine[np.where(y[:imax] <= half)[0][-1]])
        wR = float(w_fine[imax + np.where(y[imax:] <= half)[0][0]])
        fwhm_app = wR - wL
        out_str.append(f"G={G:4.1f}: E_pk={epk:+5.1f}, FWHM={fwhm_app:4.1f} ({fwhm_app/dE:.2f}x)")
        if dE == 10.0 and G == 11.3:
            assert fwhm_app / dE > 4.5
        if dE == 5.0 and G == 2.0:
            assert fwhm_app / dE > 1.7
    print(f"    DeltaE={dE:4.1f} meV | " + " | ".join(out_str))

# ============================================================================
# SECTION 3: HUANG ET AL. (2026) DYNAMIC MODES CONVOLVED INTO TAM'S WINDOWS
# ============================================================================
print("\n" + "=" * 78)
print("SECTION 3: HUANG ET AL. (2026) [arXiv:2602.11011] -> TAM WINDOW PREDICTIONS")
print("=" * 78)
for x, T, m, em, G, eG in HUANG_2026:
    Sfn = lambda w, m=m, G=G, T=T: S_huang(w, m, G, T)
    ok_v = convolve_S(Sfn, E_ok, 27.0, 0.504)
    r_cu_g, _, _ = R_Cu_pred(Sfn, 37.0, 0.0)
    r_cu_p, _, _ = R_Cu_pred(Sfn, 37.0, 0.50)
    print(f"  x={x:.3f} T={T:4.1f}K (m={m:5.2f}, G={G:5.2f}): O-K S(0)/S(14.5)={ok_v[0]/ok_v[1]:.3f} | "
          f"Cu R_Cu(G37)={r_cu_g:.3f}, R_Cu(pV37)={r_cu_p:.3f}")
S_h18_33 = lambda w: S_huang(w, 6.16, 25.96, 33.5)
ok_h18 = convolve_S(S_h18_33, E_ok, 27.0, 0.504)
rcu_h18, _, _ = R_Cu_pred(S_h18_33, 37.0, 0.50)
print(f"  --> Huang x=0.182 mode at T=33.5K: O-K S(0)/S(14.5)={ok_h18[0]/ok_h18[1]:.3f} (ratio to B1g={ok_h18[0]/ok_h18[2]:.3f}); "
      f"Cu R_Cu(pV37)={rcu_h18:.3f} (needs alpha_el={R_q_lo/rcu_h18:.2f}-{R_q_hi/rcu_h18:.2f} for quad-BG R_lb={R_q_lo:.2f}-{R_q_hi:.2f})")
assert ok_h18[0] / ok_h18[1] < 0.65 and rcu_h18 < 0.85

# ============================================================================
# SECTION 4: FALSIFYING RESOLUTION HYPOTHESIS FOR MIAO (2021) / LIN (2020) LSCO21
# ============================================================================
print("\n" + "=" * 78)
print("SECTION 4: AUDIT OF MIAO (2021) & LIN (2020) LSCO21 vs TAM (2026) x=0.215")
print("=" * 78)

a_lin = 3.76
def gauss_bg2(H, A, H0, hw, c0, c1, c2):
    return A * np.exp(-0.5 * ((H - H0) / (hw / np.sqrt(2.0 * np.log(2.0))))**2) + c0 + c1*(H+0.23) + c2*(H+0.23)**2
def lor_bg2(H, A, H0, hw, c0, c1, c2):
    return A / (1.0 + ((H - H0) / hw)**2) + c0 + c1*(H+0.23) + c2*(H+0.23)**2

print("  4a. Lin et al. (2020) Cu-L3 [-20, +20] meV (Diamond I21, DeltaE=55 meV):")
for name in ["LSCO12", "LSCO17", "LSCO21"]:
    arr = np.array(BUNDLE["lin_Tc"][name])
    H, I, eI = arr[:, 0], arr[:, 1], arr[:, 2]
    pg, cg = curve_fit(gauss_bg2, H, I, p0=[I.max()-I.min(), -0.231, 0.015, I.min(), 0, 20], sigma=eI, absolute_sigma=True, maxfev=15000)
    pl, cl = curve_fit(lor_bg2,   H, I, p0=[I.max()-I.min(), -0.231, 0.015, I.min(), 0, 20], sigma=eI, absolute_sigma=True, maxfev=15000)
    print(f"    {name} (T=Tc) | Gauss: A={pg[0]:5.2f}+/-{np.sqrt(cg[0,0]):.2f}, xi_HWHM={a_lin/(2*np.pi*abs(pg[2])):4.1f} A | "
          f"Lorentz: A={pl[0]:5.2f}+/-{np.sqrt(cl[0,0]):.2f}, xi_HWHM={a_lin/(2*np.pi*abs(pl[2])):4.1f} A")

garr = np.array(BUNDLE["lin_100K"])
bands = {"LSCO25": (0, 5), "LSCO21": (5, 13.5), "LSCO17": (13.5, 20.5), "LSCO12": (20.5, 35)}
lin_diff = {}
for name in ["LSCO12", "LSCO17", "LSCO21"]:
    lo, hi = bands[name]
    gsub = garr[(garr[:, 1] >= lo) & (garr[:, 1] <= hi)]
    carr = np.array(BUNDLE["lin_Tc"][name])
    dpts = []
    for h, ic, ec in carr:
        j = int(np.argmin(np.abs(gsub[:, 0] - h)))
        if abs(gsub[j, 0] - h) < 0.003:
            dpts.append((h, ic - gsub[j, 1], np.sqrt(ec**2 + gsub[j, 2]**2)))
    da = np.array(dpts)
    H, dI, edI = da[:, 0], da[:, 1], da[:, 2]
    fn_g = lambda H, A, H0, hw, c0, c1: A * np.exp(-0.5*((H-H0)/(hw/np.sqrt(2*np.log(2))))**2) + c0 + c1*(H+0.23)
    pg, cg = curve_fit(fn_g, H, dI, p0=[dI.max(), -0.231, 0.015, 0, 0], sigma=edI, absolute_sigma=True, maxfev=15000)
    eg = np.sqrt(np.diag(cg))
    xi = a_lin / (2*np.pi*abs(pg[2]))
    exi = xi * eg[2] / abs(pg[2])
    lin_diff[name] = (pg[0], eg[0], abs(pg[2]), xi, exi, pg[0]*pg[2]**2*1e4)
    print(f"    {name} (Tc-100K, N={len(H)}): dA={pg[0]:5.2f}+/-{eg[0]:.2f}, HWHM={abs(pg[2]):.4f}+/-{eg[2]:.4f}, "
          f"xi_HWHM={xi:4.1f}+/-{exi:3.1f} A, dA*HWHM^2={pg[0]*pg[2]**2*1e4:.2f}e-4")

lin_ratio_21_12 = lin_diff["LSCO21"][0] / lin_diff["LSCO12"][0]
lin_ratio_err = lin_ratio_21_12 * np.sqrt((lin_diff["LSCO21"][1]/lin_diff["LSCO21"][0])**2 + (lin_diff["LSCO12"][1]/lin_diff["LSCO12"][0])**2)
discrep_cu = lin_ratio_21_12 / tam_cu21_frac
print(f"  --> Lin LSCO21/LSCO12 (Tc-100K narrow peak) = {lin_ratio_21_12*100:.1f}% +/- {lin_ratio_err*100:.1f}% "
      f"vs Tam x=0.215/0.125 Cu-L3 UL95 < {tam_cu21_frac*100:.2f}% (discrepancy > {discrep_cu:.1f}x on SAME Diamond I21 beamline!)")
assert discrep_cu > 15.0

w_lin = np.linspace(-20.0, 20.0, 161)
w_tot = np.linspace(-100.0, 200.0, 601)
print("\n  4b. Exact energy-window capture ratio Lin(55meV,+-20) / Tam(37meV,+-18):")
for lbl, Sfn in [("Static delta(w)", None),
                 ("Relax Gamma=11.3 meV (30K)", lambda w: S_relax(w, 11.3, 30.0)),
                 ("Relax Gamma=26.0 meV (30K)", lambda w: S_relax(w, 26.0, 30.0)),
                 ("Huang x=0.182 (m=6.16,G=26)", lambda w: S_huang(w, 6.16, 25.96, 30.0))]:
    if Sfn is None:
        fl = float(np.trapezoid(pV_kernel(w_lin, 55.0, 0.5), w_lin))
        ft = float(np.trapezoid(pV_kernel(w1_cu, 37.0, 0.5), w1_cu))
    else:
        nS = float(np.trapezoid(Sfn(w_tot), w_tot))
        fl = float(np.trapezoid(convolve_S(Sfn, w_lin, 55.0, 0.5), w_lin)) / nS
        ft = float(np.trapezoid(convolve_S(Sfn, w1_cu, 37.0, 0.5), w1_cu)) / nS
    print(f"    {lbl:30s}: Lin={fl:.4f}, Tam={ft:.4f}, Lin/Tam = {fl/ft:.3f}x")
    assert 0.75 < fl / ft < 1.20

print("\n  4c. Miao et al. (2021) [arXiv:2001.10294] LSCO_S2 & Figure 2 vector audit:")
a_miao = 3.80
fac_lor2 = 1.0 / np.sqrt(np.sqrt(2.0) - 1.0)
print(f"    Exact Lorentzian-squared factor Gamma/HWHM = 1/sqrt(sqrt(2)-1) = {fac_lor2:.5f}")
def lor2_1(k, I0, k0, gam, c0, c1, c2, c3):
    return I0 / (1.0 + ((k - k0)/gam)**2)**2 + c0 + c1*k + c2*k**2 + c3*k**3
def lor2_2(k, I0, k0, dk, gam, c0, c1, c2):
    return I0/(1.0 + ((k-(k0-dk))/gam)**2)**2 + I0/(1.0 + ((k-(k0+dk))/gam)**2)**2 + c0 + c1*k + c2*k**2

miao_Iint = {}
for name in ["LSCO12", "LSCO17", "LSCO21"]:
    arr = np.array(BUNDLE["miao_s2"][name])
    K, I = arr[:, 0], arr[:, 1]
    p1, _ = curve_fit(lor2_1, K, I, p0=[I.max()-I.min(), 0, 0.025, I.min(), 0, 0, 0], maxfev=30000)
    g1 = abs(p1[2]); hw1 = g1 / fac_lor2
    xi1 = a_miao / (2*np.pi*hw1)
    miao_Iint[name] = p1[0] * hw1**2 * 1e4
    print(f"    LSCO_S2 {name} (1-pk Lor2): I0={p1[0]:5.2f}, Gamma={g1:.4f}, HWHM={hw1:.4f} => xi_HWHM={xi1:4.1f} A, xi_Gamma={a_miao/(2*np.pi*g1):4.1f} A, I0*HWHM^2={miao_Iint[name]:.2f}e-4")
    if name == "LSCO12":
        p2, _ = curve_fit(lor2_2, K, I, p0=[12.0, 0.008, 0.011, 0.015, 32.5, 0, 0], maxfev=30000)
        g2 = abs(p2[3]); hw2 = g2 / fac_lor2
        miao_Iint["LSCO12_2pk"] = 2 * p2[0] * hw2**2 * 1e4
        print(f"    LSCO_S2 LSCO12 (2-pk Lor2): I0_each={p2[0]:.2f}, dk={abs(p2[2]):.4f}, HWHM={hw2:.4f} => xi_HWHM={a_miao/(2*np.pi*hw2):4.1f} A, 2*I0*HWHM^2={miao_Iint['LSCO12_2pk']:.2f}e-4")

r12_21_1pk = miao_Iint["LSCO12"] / miao_Iint["LSCO21"]
r17_21 = miao_Iint["LSCO17"] / miao_Iint["LSCO21"]
r12_21_2pk = miao_Iint["LSCO12_2pk"] / miao_Iint["LSCO21"]
print(f"    --> LSCO_S2 I^int ratio (LSCO12:LSCO17:LSCO21): 1-pk={r12_21_1pk:.2f}:{r17_21:.2f}:1.00 | 2-pk LSCO12={r12_21_2pk:.2f}:{r17_21:.2f}:1.00 (NOT 8:7:1)")
assert r17_21 < 2.5

for name in ["Fig2a_K", "Fig2b_H"]:
    arr = np.array(BUNDLE["miao_f2"][name])
    Q, I, eI = arr[:, 0], arr[:, 1], arr[:, 2]
    fn2 = lambda q, I0, q0, g, c0, c1, c2: I0/(1+((q-q0)/g)**2)**2 + c0 + c1*(q-0.23) + c2*(q-0.23)**2
    p, _ = curve_fit(fn2, Q, I, p0=[I.max()-I.min(), 0.235, 0.015, I.min(), 0, 0], sigma=eI, absolute_sigma=True, maxfev=30000)
    g = abs(p[2]); hw = g / fac_lor2; xi = a_miao / (2*np.pi*hw)
    print(f"    Miao {name} (LSCO21, 16K, L=12.5): I0={p[0]:.2f}, Q0={p[1]:.4f}, HWHM={hw:.4f} => xi_HWHM={xi:.1f} A (vs Fig.3g ~78 A)")
    assert 40.0 < xi < 60.0

p_fr = 0.188 + (30.0 - 35.4) / (25.6 - 35.4) * (0.210 - 0.188)
p_tm = 0.190 + (30.0 - 33.5) / (26.0 - 33.5) * (0.215 - 0.190)
p_comb = np.array([0.155, 0.160, 0.168, 0.171, 0.188, 0.190, 0.210, 0.215, 0.215])
T_comb = np.array([38.1,  38.4,  37.7,  37.5,  35.4,  33.5,  25.6,  26.0,  26.0])
cq = np.polyfit(p_comb - 0.16, T_comb, 2)
p_q = 0.16 + max(r.real for r in np.roots([cq[0], cq[1], cq[2] - 30.0]) if abs(r.imag) < 1e-9 and r.real > 0)
print(f"\n  4d. LSCO21 (Tc=30 K) mapped onto Frachet+Tam Tc(p) dome: p_eff = {p_fr:.4f} (Frachet), {p_tm:.4f} (Tam), {p_q:.4f} (quad)")
print(f"      Frachet Fig.S2 LTO-HTT transition at p=0.200: T_st ~ 50-78 K (linear 522-2221*p = {522-2221*0.200:.1f} K), vs 6+/-10 K at p=0.210, <8 K at p=0.215")

# ============================================================================
# SECTION 5: VON ARX (2023) 129 meV BLEED & WEN (2019) k=+/-0.04 EXACT BIAS
# ============================================================================
print("\n" + "=" * 78)
print("SECTION 5: VON ARX (2023) 129 meV BLEED & WEN (2019) k=+/-0.04 BIAS")
print("=" * 78)

def gauss_win_frac(E0, fwhm, half_win):
    sig = fwhm / (2.0 * np.sqrt(2.0 * np.log(2.0)))
    return float(0.5 * (erf((half_win - E0)/(np.sqrt(2)*sig)) - erf((-half_win - E0)/(np.sqrt(2)*sig))))

print("  5a. Fraction of mode at energy E0 leaking into elastic integration window:")
for E0 in [0.0, 14.5, 30.0, 40.0, 56.0, 70.0, 80.0]:
    f129 = gauss_win_frac(E0, 129.0, 65.0)
    f33  = gauss_win_frac(E0,  33.0, 16.5)
    f37  = gauss_win_frac(E0,  37.0, 18.0)
    f55  = gauss_win_frac(E0,  55.0, 20.0)
    print(f"    E0={E0:4.1f} meV | vonArx 129[-65,65]={f129:.4f} | vonArx 33[-17,17]={f33:.4f} | Tam 37[-18,18]={f37:.4f} | Lin 55[-20,20]={f55:.4f}")
assert gauss_win_frac(70.0, 129.0, 65.0) > 0.45 and gauss_win_frac(70.0, 33.0, 16.5) < 0.001

print("\n  5b. Exact closed-form Wen et al. (2019) k_bg = +/- 0.04 r.l.u. subtraction bias (a=3.78 A):")
a_lsco, k_bg = 3.78, 0.04
for xi in [10.0, 12.0, 15.0, 18.0, 20.0, 25.0, 30.0, 40.0, 50.0]:
    hw = a_lsco / (2.0 * np.pi * xi)
    r = k_bg / hw
    f_G = float(1.0 - np.exp(-np.log(2.0) * r**2))
    f_L = float(r**2 / (1.0 + r**2))
    u = (-(2.0 + r**2) + np.sqrt((2.0 + r**2)**2 + 4.0 * (1.0 + r**2))) / 2.0
    xi_app_L = float(xi / np.sqrt(u))
    print(f"    xi_true={xi:4.1f} A | Gauss f_att={f_G:.3f} | 2D-Lorentz f_att={f_L:.3f}, xi_app={xi_app_L:5.2f} A (bias={xi_app_L/xi:.3f}x)")
    if xi == 15.0:
        assert abs(f_L - 0.499) < 0.005 and abs(xi_app_L - 20.03) < 0.1
    if xi == 12.0:
        assert abs(f_L - 0.389) < 0.005 and abs(f_G - 0.357) < 0.005
print(f"    Asymptotic 2D-Lorentzian inflation limit (xi_true -> 0): 1/sqrt(sqrt(2)-1) = {fac_lor2:.4f}x")

# ============================================================================
# SECTION 6: STANDARDIZED CORRELATION-LENGTH HARMONIZATION (xi_HWHM = 1/HWHM_q)
# ============================================================================
print("\n" + "=" * 78)
print("SECTION 6: HARMONIZED CORRELATION LENGTHS xi_HWHM = a / (2*pi*HWHM)")
print("=" * 78)
g_to_hwhm = 1.0 / np.sqrt(2.0 * np.log(2.0))
print(f"  Conversion factor Tam (1/sigma_q) -> standard xi_HWHM (1/HWHM_q) = 1/sqrt(2*ln2) = {g_to_hwhm:.6f}")
for x in [0.110, 0.125, 0.160]:
    xi_ok = TAM_FIG6_OK_NARROW[x][2] * g_to_hwhm
    xi_cu = TAM_FIG6_CU_NARROW[x][2] * g_to_hwhm
    print(f"  Tam narrow 4a-CDW (T=Tc) x={x:.3f}: O-K xi_HWHM={xi_ok:4.1f} A (Tam 1/sig={TAM_FIG6_OK_NARROW[x][2]:4.1f} A) | "
          f"Cu-L3 xi_HWHM={xi_cu:4.1f} A (Tam 1/sig={TAM_FIG6_CU_NARROW[x][2]:4.1f} A)")
print(f"  Tam broad  4a QE  (T=Tc) x=0.190: Cu-L3 xi_HWHM={TAM_FIG6_CU_QE_19[2]*g_to_hwhm:4.1f} A (Tam 1/sig={TAM_FIG6_CU_QE_19[2]:4.1f} A)")
print(f"  von Arx 2023 (T<=30K): x=0.120:60.4 A, x=0.138:42.6 A, x=0.145:18.0 A, x=0.160:11.4 A (below lambda_4a={4*3.78:.1f} A!)")

elapsed = time.time() - t0
print("\n" + "=" * 78)
print(f"ALL VERIFICATION ASSERTIONS PASSED IN {elapsed:.2f} s.")
print("=" * 78)
