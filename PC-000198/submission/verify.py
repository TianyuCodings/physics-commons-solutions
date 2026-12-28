#!/usr/bin/env python3
"""
Verification & Reproduction Suite for Physics Commons PC-000198:
  "The resolution of a parton shower by a quark-gluon plasma"

Dependencies: Python 3 standard library + numpy + scipy ONLY (no numba, no network).
All experimental datasets are embedded verbatim below with full provenance:
  - ATLAS 2211.11470 (PRC 107, 054909, 2023; HEPData ins2512925, Tables 2, 15-18): 144 pts
  - ALICE 2107.12984 (PRL 128, 102001, 2022; HEPData ins1893479, Tables 8, 9, 11, 12): 14 tagged pts
  - CMS   2405.02737 (PLB 861, 139088, 2025; HEPData ins2783507, gamma+jet Rg & exact RooUnfold covs): 8 tagged pts
  - ATLAS 2504.04805 (PLB 871, 139929, 2025; HION-2020-06, vector-extracted from fig_02b.pdf, cross-checked vs fig_05.pdf to <7e-6): 70 pts
  - Hybrid Model 2509.08881 (PRD 2026) Fig. 2 bands & Fig. 3 PYTHIA8 quark fraction for direct benchmark audit.
"""
import json, math, sys, time
import numpy as np
from scipy.integrate import quad
from scipy.optimize import brentq, minimize
from scipy.special import erfc, expit, gamma as gamma_fn, gammaln

T0_WALL = time.time()
HBARC = 0.1973269804  # GeV * fm
CF, CA, TR, NF = 4.0 / 3.0, 3.0, 0.5, 5.0
K_CMW = CA * (67.0 / 18.0 - np.pi**2 / 6.0) - (10.0 / 9.0) * TR * NF
CAS_G_13 = (CA / CF) ** (1.0 / 3.0)
T_REF = 0.30  # GeV; 1/(pi * 0.30 GeV) = 0.20937 fm

EMBEDDED_DATA = json.loads(r"""{"atlas_2211_rgs":[0.0035888,0.0052511,0.0079497,0.0120352,0.0182204,0.0275842,0.0417602,0.0632217,0.0957126,0.1449015,0.2193695,0.3321075],"atlas_2211_T2_pp":[[1.50703,2.6962,4.14666,5.97297,7.01615,6.00857,3.63426,1.83188,0.872121,0.586711,0.428631,0.272432],[0.321759,0.669493,1.01337,1.26982,1.20268,0.784107,0.408808,0.185026,0.11031,0.07852,0.0532039,0.0344501],[0.0355424,0.0784904,0.100148,0.0874135,0.0522602,0.0258249,0.0115283,0.00693149,0.004909,0.00343369,0.00222171,0.00145538],[0.00180644,0.0030587,0.00248276,0.00132493,0.000624109,0.000308897,0.000173863,0.000114734,8.26253e-05,5.55053e-05,2.8131e-05,2.41622e-05]],"atlas_2211_RAA":{"0-10%":{"table":"Table 18","taa_rel":0.0026,"bins":[{"y":[0.748025,0.714383,0.708,0.689873,0.661597,0.585421,0.49976,0.426266,0.404969,0.41243,0.391966,0.319157],"stat":[0.00424611,0.00411907,0.00334414,0.00260641,0.00205985,0.00163654,0.0015267,0.00168601,0.00207943,0.00271216,0.00303293,0.00305605],"sys":[0.115143,0.0723846,0.0654642,0.0461837,0.0423692,0.0304884,0.0312095,0.0486445,0.0484988,0.0557083,0.0673268,0.087531]},{"y":[0.763535,0.761957,0.745123,0.725912,0.661085,0.585504,0.510968,0.467795,0.460808,0.467406,0.394943,0.311416],"stat":[0.00690645,0.00595137,0.00476523,0.00388673,0.0030999,0.00277486,0.0027982,0.00322744,0.00405111,0.00492017,0.00475391,0.00438248],"sys":[0.0519994,0.0776344,0.071002,0.0439328,0.0457604,0.0462235,0.0437368,0.0454379,0.0472069,0.0550793,0.0545884,0.0489154]},{"y":[0.843652,0.772081,0.745011,0.722051,0.635455,0.554228,0.522562,0.474995,0.497116,0.512487,0.415497,0.350019],"stat":[0.021378,0.0176617,0.0146776,0.0126957,0.0118852,0.0121452,0.0136309,0.0165418,0.0211327,0.0238623,0.0226559,0.0210814],"sys":[0.0773404,0.0937811,0.0790577,0.0562354,0.0677982,0.0669473,0.0648811,0.0553522,0.0552727,0.0448725,0.0370496,0.0318715]}]},"10-30%":{"table":"Table 17","taa_rel":0.0104,"bins":[{"y":[0.801178,0.813449,0.768591,0.789649,0.760847,0.704906,0.629107,0.556067,0.523046,0.520452,0.470323,0.40354],"stat":[0.00414131,0.00411907,0.00295285,0.00252225,0.00201107,0.00170452,0.00161832,0.00181738,0.00222119,0.00285782,0.00313788,0.00330321],"sys":[0.056483,0.0700122,0.0589851,0.0540872,0.0402281,0.0264752,0.0261839,0.0339788,0.0408505,0.0462046,0.0560458,0.0608181]},{"y":[0.827491,0.815742,0.79919,0.795004,0.76509,0.697971,0.620695,0.581333,0.567171,0.560655,0.496707,0.418158],"stat":[0.00664484,0.00549539,0.00443455,0.00371353,0.00316199,0.00283177,0.00288193,0.00335585,0.00414536,0.00492795,0.00504246,0.0048815],"sys":[0.034251,0.0634847,0.0618056,0.0325997,0.0306107,0.0327922,0.0341093,0.0348745,0.0362906,0.0359147,0.0429185,0.035109]},{"y":[0.910097,0.861601,0.855969,0.812885,0.772142,0.722308,0.668623,0.616702,0.608157,0.605764,0.573357,0.433371],"stat":[0.0203403,0.0163355,0.0139574,0.0121355,0.0119699,0.0129576,0.0142078,0.0171536,0.0206407,0.0233413,0.0248325,0.0213327],"sys":[0.0506381,0.079648,0.0689553,0.0366044,0.0480063,0.0565534,0.0529747,0.0506251,0.0711751,0.0740987,0.0384081,0.0335425]}]},"30-50%":{"table":"Table 16","taa_rel":0.0273,"bins":[{"y":[0.87227,0.891436,0.902505,0.891441,0.862378,0.839431,0.793214,0.72981,0.685197,0.6379,0.625112,0.566437],"stat":[0.00604318,0.00574165,0.00508522,0.00377632,0.00310735,0.00274206,0.00275637,0.00319964,0.00389209,0.00469196,0.00572839,0.0061557],"sys":[0.0276348,0.0491926,0.0456285,0.0356077,0.0281198,0.0225443,0.0175789,0.0209594,0.028771,0.0330378,0.0405452,0.0528255]},{"y":[0.884316,0.930942,0.906709,0.907301,0.868538,0.844498,0.790783,0.742383,0.690104,0.687197,0.638126,0.59781],"stat":[0.00959091,0.00862201,0.00684928,0.00586625,0.00497155,0.00472183,0.00496666,0.00564759,0.00666052,0.00823277,0.00868525,0.00918207],"sys":[0.0176953,0.0566443,0.0587825,0.026395,0.015399,0.0214562,0.0296411,0.0363165,0.0351269,0.0265582,0.0200647,0.0338803]},{"y":[0.981004,0.872411,0.859079,0.891217,0.851433,0.818622,0.796366,0.779294,0.731407,0.686775,0.622023,0.569309],"stat":[0.0315868,0.0231503,0.0206884,0.0189726,0.0185277,0.0196875,0.023184,0.0280215,0.0321261,0.0370227,0.0379693,0.0375199],"sys":[0.0489598,0.0379553,0.0332973,0.0340808,0.0694128,0.0376976,0.037625,0.0535898,0.0739045,0.0326887,0.0602023,0.0263713]}]},"50-80%":{"table":"Table 15","taa_rel":0.0567,"bins":[{"y":[0.954305,0.966873,0.947207,0.940253,0.941236,0.937111,0.925193,0.871667,0.818139,0.806636,0.765954,0.786071],"stat":[0.0142786,0.0115013,0.00926025,0.00731314,0.00633283,0.00554348,0.0059457,0.00703605,0.00860368,0.0109469,0.0123147,0.0150499],"sys":[0.0264337,0.0542088,0.026925,0.0243965,0.0261723,0.0157221,0.0133975,0.0161987,0.0176318,0.0230246,0.0421698,0.0614498]},{"y":[0.969899,0.955253,0.93482,0.955374,0.946878,0.948444,0.929694,0.891888,0.806095,0.819998,0.822473,0.785027],"stat":[0.0199214,0.0163421,0.0131833,0.0111111,0.00999115,0.00967953,0.0105421,0.0122619,0.0140688,0.0175298,0.0198356,0.0205136],"sys":[0.0199185,0.0515593,0.0304369,0.0157955,0.00902709,0.0127977,0.0156656,0.0207837,0.025424,0.0203515,0.0194744,0.0393114]},{"y":[1.00248,0.910699,0.919799,0.939243,0.970354,0.928843,0.870789,0.698361,0.715763,0.872145,0.764905,0.896458],"stat":[0.0579775,0.0454468,0.0406539,0.0369661,0.0378339,0.0416871,0.048561,0.0500002,0.0639052,0.0795387,0.0784437,0.0933173],"sys":[0.0317808,0.0399333,0.0234198,0.0300535,0.0228491,0.028008,0.0267537,0.0240363,0.0263313,0.0607713,0.0338815,0.0291664]}]}},"atlas_2504_dR":[0.00125,0.00625,0.01625,0.03125,0.051250000000000004,0.07625,0.10625,0.14125,0.18125000000000002,0.22625,0.27625,0.3625,0.53125,0.7250000000000001,0.905],"atlas_2504_RAA":{"0-10%":{"taa_rel":0.005,"y":[0.97983,0.78327,0.74795,0.66477,0.53432,0.48211,0.45212,0.44485,0.38855,0.34172,0.29284,0.27077,0.29075,0.31225,0.3406],"stat":[0.0958,0.02667,0.005,0.005,0.008,0.005,0.005,0.005,0.005,0.005,0.005,0.005,0.005,0.0184,0.0289],"sys":[0.18469,0.05075,0.04923,0.0491,0.041,0.03777,0.03595,0.03526,0.03042,0.0245,0.02121,0.02136,0.02955,0.04396,0.05614]},"10-20%":{"taa_rel":0.009,"y":[0.84497,0.82992,0.81285,0.70971,0.62727,0.56975,0.53305,0.49786,0.46821,0.41378,0.3847,0.35784,0.36943,0.37499,0.37214],"stat":[0.15581,0.03007,0.005,0.005,0.005,0.005,0.005,0.005,0.005,0.005,0.005,0.005,0.005,0.02256,0.02809],"sys":[0.27529,0.06611,0.03915,0.04012,0.04059,0.04145,0.04101,0.0371,0.03261,0.02753,0.02585,0.0235,0.02844,0.04207,0.06417]},"20-40%":{"taa_rel":0.018,"y":[1.03284,0.91,0.88163,0.81625,0.71395,0.63422,0.62591,0.59469,0.58714,0.5119,0.46248,0.45284,0.45753,0.5041,0.46337],"stat":[0.14346,0.03858,0.01974,0.01601,0.01521,0.01703,0.01761,0.01892,0.02001,0.02138,0.02186,0.01856,0.02407,0.03446,0.04099],"sys":[0.09994,0.04142,0.02932,0.03181,0.03846,0.04066,0.04236,0.03827,0.03518,0.02882,0.024,0.02262,0.02842,0.05078,0.07329]},"40-60%":{"taa_rel":0.039,"y":[0.9595,1.06579,0.98227,0.97554,0.91485,0.85344,0.8355,0.76408,0.71938,0.70863,0.69804,0.66246,0.62329,0.72794,0.66955],"stat":[0.19373,0.06011,0.03049,0.02652,0.005,0.02895,0.0338,0.03725,0.03528,0.04707,0.03913,0.03494,0.04502,0.06679,0.06272],"sys":[0.19365,0.0721,0.01113,0.01856,0.04115,0.05734,0.05898,0.04782,0.0412,0.03441,0.02787,0.02501,0.03353,0.07364,0.11895]},"60-80%":{"taa_rel":0.071,"y":[0.47093,0.77742,1.00308,1.08073,0.90665,0.85222,0.90587,0.75731,0.90564,0.8273,0.74292,0.84973,0.94416,0.84299,1.19717],"stat":[0.24872,0.10444,0.07089,0.0531,0.05476,0.06088,0.07822,0.07519,0.08652,0.09284,0.09024,0.08632,0.0933,0.11324,0.1622],"sys":[0.18891,0.18225,0.07833,0.05802,0.06217,0.06917,0.07643,0.06611,0.0753,0.06802,0.06195,0.07775,0.10705,0.12714,0.23338]}},"alice_2107":{"0-10%_R0.2":{"tables":["Table 8","Table 9"],"pp_untag":0.11399999999999999,"th_lo":[0.0,0.1,0.15,0.22,0.3,0.4,0.5,0.7],"th_hi":[0.1,0.15,0.22,0.3,0.4,0.5,0.7,1.0],"pp_y":[1.25,2.4,2.45,1.89,1.15,0.685,0.399,0.182],"y":[1.39,1.32,1.14,1.09,0.89,0.802,0.756,0.636],"stat":[0.2,0.16,0.11,0.1,0.06,0.095,0.077,0.087],"sys":[0.34,0.08,0.05,0.08,0.06,0.093,0.12,0.076]},"30-50%_R0.4":{"tables":["Table 11","Table 12"],"pp_untag":0.104,"th_lo":[0.0,0.05,0.1,0.15,0.25,0.5],"th_hi":[0.05,0.1,0.15,0.25,0.5,0.875],"pp_y":[1.46,3.58,3.51,1.93,0.623,0.271],"y":[1.39,1.39,1.04,0.966,0.844,0.758],"stat":[0.19,0.13,0.09,0.076,0.07,0.076],"sys":[0.20500000000000002,0.125,0.095,0.079,0.088,0.075]}},"cms_2405":{"0.4":{"y":[1.0101,0.8707,0.9658,1.0097],"stat":[0.0396,0.0438,0.0661,0.0642],"mc_stat":[0.0173,0.0215,0.0378,0.0426],"R_pbpb":[[1.0,-0.25812,-0.1614,-0.06555],[-0.25812,1.0,-0.04987,-0.24669],[-0.1614,-0.04987,1.0,-0.15389],[-0.06555,-0.24669,-0.15389,1.0]],"R_pp":[[1.0,-0.17773,-0.12536,-0.05972],[-0.17773,1.0,-0.04468,-0.13803],[-0.12536,-0.04468,1.0,-0.0978],[-0.05972,-0.13803,-0.0978,1.0]],"sys_vecs":[[0.0019,0.0003,0.0018,0.0023],[0.0176,0.0062,0.01475,0.03065],[0.0056,0.0057,0.0016,0.01665],[0.00305,0.00445,0.01525,0.01885],[0.0039,0.0051,0.01315,0.01035],[0.0059,0.0087,0.01315,0.0125],[0.00495,0.0068,0.00495,0.0195],[0.0518,0.0083,0.0333,0.0767]],"pp_untag":0.046185000000000004,"pp_y":[8.9472,7.3501,3.4974,1.9971]},"0.8":{"y":[1.2001,0.8941,0.6211,0.5395],"stat":[0.0471,0.0504,0.0564,0.0659],"mc_stat":[0.0183,0.0208,0.0249,0.0277],"R_pbpb":[[1.0,-0.04961,-0.15048,-0.11249],[-0.04961,1.0,0.18234,-0.06813],[-0.15048,0.18234,1.0,0.26529],[-0.11249,-0.06813,0.26529,1.0]],"R_pp":[[1.0,-0.09125,-0.11623,-0.06526],[-0.09125,1.0,0.03248,-0.10883],[-0.11623,0.03248,1.0,-0.01412],[-0.06526,-0.10883,-0.01412,1.0]],"sys_vecs":[[0.0096,0.0151,0.0178,0.0177],[0.0007,0.0006,0.0005,0.0006],[0.0391,0.02525,0.04275,0.0392],[0.0051,0.01165,0.0179,0.01435],[0.004,0.011,0.0065,0.0052],[0.00745,0.00885,0.01155,0.00835],[0.00785,0.00875,0.0137,0.0104],[0.00345,0.0062,0.0058,0.0086],[0.0326,0.0062,0.0098,0.0349]],"pp_untag":0.051215000000000004,"pp_y":[11.7698,6.6645,2.597,1.3263]}},"hybrid_2509_fig2":{"L_res=0":[[0.0017,0.7112,0.0535],[0.0073,0.733,0.0202],[0.0176,0.74,0.0118],[0.0327,0.6287,0.0086],[0.0525,0.5269,0.0079],[0.0773,0.405,0.008],[0.1072,0.359,0.0085],[0.1424,0.3199,0.009],[0.1824,0.3259,0.0106],[0.2274,0.3038,0.0115],[0.2852,0.285,0.0098],[0.3831,0.2939,0.0087],[0.5376,0.278,0.0087],[0.722,0.2841,0.0105],[0.9078,0.2778,0.012]],"L_res=1/piT":[[0.0017,0.709,0.0575],[0.0073,0.6875,0.0189],[0.0176,0.6946,0.0111],[0.0327,0.5954,0.0082],[0.0525,0.5332,0.008],[0.0773,0.4553,0.0082],[0.1072,0.4214,0.0099],[0.1424,0.3578,0.0101],[0.1824,0.3502,0.0111],[0.2274,0.321,0.0116],[0.2852,0.2987,0.01],[0.3831,0.2895,0.0087],[0.5376,0.2896,0.0094],[0.722,0.2865,0.0106],[0.9078,0.2988,0.0158]],"L_res=2/piT":[[0.0017,0.72,0.0566],[0.0073,0.6522,0.0177],[0.0176,0.6765,0.0109],[0.0327,0.5869,0.0081],[0.0525,0.519,0.0079],[0.0773,0.4548,0.0084],[0.1072,0.4266,0.0097],[0.1424,0.4141,0.0109],[0.1824,0.382,0.0117],[0.2274,0.36,0.0127],[0.2852,0.3406,0.0109],[0.3831,0.2917,0.0085],[0.5376,0.284,0.0091],[0.722,0.2732,0.0101],[0.9078,0.2931,0.0149]],"L_res=inf":[[0.0017,0.6734,0.0583],[0.0073,0.5985,0.0179],[0.0176,0.5853,0.0098],[0.0327,0.5339,0.0076],[0.0525,0.4966,0.0076],[0.0773,0.4613,0.0084],[0.1072,0.4845,0.0106],[0.1424,0.4635,0.0116],[0.1824,0.4504,0.0125],[0.2274,0.4596,0.0145],[0.2852,0.4344,0.0131],[0.3831,0.421,0.0109],[0.5376,0.402,0.0106],[0.722,0.4025,0.0129],[0.9078,0.3629,0.0143]]},"pythia8_2509_fq":[0.808,0.748,0.587,0.42,0.344,0.33,0.342,0.323,0.289,0.293,0.272,0.28,0.302,0.35]}""")


def alpha_s_thermal(T):
    """1-loop QCD thermal running coupling alpha_s(2*pi*T) with Nf=3, Lambda=0.25 GeV."""
    mu = np.maximum(2.0 * np.pi * T, 0.80)
    return 1.0 / (2.0 * (27.0 / (12.0 * np.pi)) * np.log(mu / 0.25))


ALS_REF = float(alpha_s_thermal(T_REF))


# ==============================================================================
# 1. Exact Finite-omega_c BDMPS-Z Universal Laplace Function F_BDMPS(xi)
# ==============================================================================
def _bdmps_spec_weight(x):
    a = 1.0 / np.sqrt(2.0 * x)
    if a > 20.0:
        return a - np.log(2.0)
    elif a < 1e-3:
        return (a**4) / 3.0
    return 0.5 * np.log(0.5 * (np.cosh(2.0 * a) + np.cos(2.0 * a)))


C0_BDMPS = -1.4413537715  # exact finite-x remainder in large-xi expansion of F_BDMPS(xi)

def _compute_F_bdmps_scalar(xi):
    if xi <= 0.0:
        return 0.0
    u_lo = min(-25.0, -np.log(max(xi, 1.0)) - 18.0)
    val, _ = quad(
        lambda u: _bdmps_spec_weight(np.exp(u)) * (-np.expm1(-xi * np.exp(u))),
        u_lo, 20.0, epsabs=1e-10, epsrel=1e-8, limit=250,
    )
    return val


XI_TAB = np.concatenate([[0.0], np.geomspace(1e-5, 1e4, 240)])
F_TAB = np.array([_compute_F_bdmps_scalar(x) for x in XI_TAB])


def F_bdmps(xi):
    xi_arr = np.asarray(xi, dtype=float)
    xi_safe = np.maximum(xi_arr, 1e-30)
    out = np.interp(xi_arr, XI_TAB, F_TAB)
    out = np.where(
        xi_arr > 1e4,
        np.sqrt(2.0 * np.pi * xi_safe) - np.log(2.0) * (np.log(xi_safe) + 0.5772156649) + C0_BDMPS,
        out,
    )
    out = np.where(xi_arr < 1e-5, (np.pi / 4.0) * xi_arr, out)
    return out


# ==============================================================================
# SECTION 1: ANALYTICAL IDENTITIES & CLOSED-FORM SCALING VERIFICATION
# ==============================================================================
def verify_analytical_identities():
    print("=" * 88)
    print("SECTION 1: EXACT ANALYTICAL IDENTITIES & CLOSED-FORM SCALING VERIFICATION")
    print("=" * 88)

    # 1A. F_BDMPS(xi) small-xi and large-xi exact asymptotics
    f_small = _compute_F_bdmps_scalar(1e-4)
    asymp_small = (np.pi / 4.0) * 1e-4
    rel_small = abs(f_small - asymp_small) / asymp_small
    f_large = _compute_F_bdmps_scalar(1e4)
    asymp_large = np.sqrt(2.0 * np.pi * 1e4) - np.log(2.0) * (np.log(1e4) + 0.5772156649) + C0_BDMPS
    rel_large = abs(f_large - asymp_large) / asymp_large
    print(f"  [1A] F_BDMPS(1e-4) = {f_small:.8e} vs (pi/4)*xi = {asymp_small:.8e} (rel err = {rel_small:.2e})")
    print(f"  [1A] F_BDMPS(1e4)  = {f_large:.6f} vs sqrt(2pi*xi)-ln2(ln xi+gE)+C0 = {asymp_large:.6f} (rel err = {rel_large:.2e})")
    assert rel_small < 1e-3 and rel_large < 2e-4

    # 1B. Expanding-Medium Two-Prong Laplace IBP Identity (Eq. 1)
    # Verify: Q_sing(nu) = Q_ex(nu; tau0, L) - int_{tau0}^L dt (1-Delta(t)) * [-dQ_ex(nu; t, L)/dt]
    #                    == Delta(tau0)*Q_ex(tau0) + (1-Delta(L)) + int_{tau0}^L dt (dDelta/dt)*Q_ex(t, L)
    tau0_t, L_t, T0_t, cq_t, th_t, nu_t = 0.6, 5.0, 0.45, 20.0, 0.14, 0.03
    pref_g = 2.0 * 0.30 * CA / np.pi

    def wc_bj(t):
        # exact Bjorken int_t^L (s - t) * cq * T0^3 * (tau0/s) ds / HBARC^2
        return (cq_t * (T0_t**3) * tau0_t / HBARC**2) * ((L_t - t) - t * np.log(L_t / t))

    def dwc_dt(t):
        return -(cq_t * (T0_t**3) * tau0_t / HBARC**2) * np.log(L_t / t)

    # Verify on exact analytic expanding-medium Bjorken BDMPS-Z kernel Q_ex(t) = exp(-pref_g * sqrt(2*pi*nu*wc(t)))
    def Q_ex_fn(t):
        wc = wc_bj(t)
        return float(np.exp(-pref_g * np.sqrt(2.0 * np.pi * nu_t * max(wc, 0.0))))

    def dQ_ex_dt(t):
        wc = wc_bj(t)
        if wc <= 0.0:
            return 0.0
        sq = np.sqrt(2.0 * np.pi * nu_t * wc)
        return float(np.exp(-pref_g * sq) * (-pref_g * np.pi * nu_t / sq) * dwc_dt(t))

    def Delta_fn(t):
        # Smooth Debye with nonzero Delta(tau0) to verify boundary term as well
        L_r = 1.30 * HBARC / (np.pi * T0_t * (tau0_t / t) ** (1.0 / 3.0))
        return 1.0 - np.exp(-((th_t * t) / L_r) ** 2)

    def dDelta_dt(t):
        L_r = 1.30 * HBARC / (np.pi * T0_t * (tau0_t / t) ** (1.0 / 3.0))
        u = ((th_t * t) / L_r) ** 2
        return np.exp(-u) * (4.0 / 3.0) * (u / t)

    lhs_ibp = Q_ex_fn(tau0_t) + quad(lambda t: (1.0 - Delta_fn(t)) * dQ_ex_dt(t), tau0_t, L_t, epsabs=1e-12, epsrel=1e-11, limit=200)[0]
    rhs_ibp = Delta_fn(tau0_t) * Q_ex_fn(tau0_t) + (1.0 - Delta_fn(L_t)) + quad(lambda t: dDelta_dt(t) * Q_ex_fn(t), tau0_t, L_t, epsabs=1e-12, epsrel=1e-11, limit=200)[0]
    err_ibp = abs(lhs_ibp - rhs_ibp)
    print(f"  [1B] Expanding-medium Laplace IBP identity: LHS = {lhs_ibp:.12f}, RHS = {rhs_ibp:.12f} (|diff| = {err_ibp:.2e})")
    assert err_ibp < 1e-11

    # 1C. Exact Mellin-Laplace Power-Law Convolution Identity (Eq. 2) vs direct Levy eps-integral
    ws_test, pT_test, n_test = 3.5, 220.0, 6.5
    # Exact Levy distribution P_1(eps) = sqrt(2*ws/eps^3) * exp(-2*pi*ws/eps) has Laplace Q(nu) = exp(-2*sqrt(2*pi*ws*nu))
    direct_eps, _ = quad(
        lambda e: np.sqrt(2.0 * ws_test / e**3) * np.exp(-2.0 * np.pi * ws_test / e) * (1.0 + e / pT_test) ** (-n_test),
        1e-4, 5e4, epsabs=1e-10, epsrel=1e-9, limit=200,
    )
    mellin_exact, _ = quad(
        lambda u: np.exp(n_test * np.log(u) - u - gammaln(n_test)) * np.exp(-2.0 * np.sqrt(2.0 * np.pi * ws_test * u / pT_test)) / u,
        1e-8, 80.0, epsabs=1e-10, epsrel=1e-9, limit=200,
    )
    # Also check our 14-point log-u quadrature!
    u_log = np.linspace(np.log(0.4), np.log(26.0), 14)
    u_pts = np.exp(u_log); du_log = u_log[1] - u_log[0]
    w14 = np.exp(n_test * u_log - u_pts - gammaln(n_test)) * du_log
    w14 /= np.sum(w14)
    quad14 = float(w14 @ np.exp(-2.0 * np.sqrt(2.0 * np.pi * ws_test * u_pts / pT_test)))
    err_mellin = abs(direct_eps - mellin_exact)
    err_q14 = abs(direct_eps - quad14)
    print(f"  [1C] Mellin-Laplace identity: direct={direct_eps:.10f}, Mellin={mellin_exact:.10f} (|diff|={err_mellin:.2e}), 14-pt={quad14:.7f} (|diff|={err_q14:.2e})")
    assert err_mellin < 1e-8 and err_q14 < 1e-4

    # 1D. Exact Cardano Depressed-Cubic Bjorken Resolution Time (gamma=1) & General-gamma Critical Angle theta_res
    R_t, pT_t, z_t, th_c = 1.30, 220.0, 0.33, 0.14
    tf_t = 2.0 * HBARC / (z_t * (1.0 - z_t) * pT_t * th_c**2)
    p_cub = R_t * HBARC / (np.pi * T0_t * (tau0_t ** (1.0 / 3.0)) * th_c)
    q_cub = tf_t
    # Depressed cubic u^3 - p u - q = 0 for u = t_res^{1/3}
    disc = (0.5 * q_cub) ** 2 - (p_cub / 3.0) ** 3
    if disc >= 0:
        u_card = np.cbrt(0.5 * q_cub + np.sqrt(disc)) + np.cbrt(0.5 * q_cub - np.sqrt(disc))
    else:
        u_card = 2.0 * np.sqrt(p_cub / 3.0) * np.cos(np.arccos((1.5 * q_cub / p_cub) * np.sqrt(3.0 / p_cub)) / 3.0)
    tres_card = u_card**3
    tres_num = brentq(lambda t: th_c * (t - tf_t) - R_t * HBARC / (np.pi * T0_t * (tau0_t / t) ** (1.0 / 3.0)), tf_t + 1e-9, 50.0)
    err_card = abs(tres_card - tres_num)
    # General-gamma exact critical angle at t_res = L (test gamma=0.76)
    gam_t = 0.76
    TL_t = T0_t * (tau0_t / L_t) ** (1.0 / 3.0)
    Lr_L = (R_t * HBARC / (np.pi * T_REF)) * (T_REF / TL_t) ** gam_t
    th_closed = 0.5 * (Lr_L / L_t) + np.sqrt((0.5 * Lr_L / L_t) ** 2 + 2.0 * HBARC / (z_t * (1.0 - z_t) * pT_t * L_t))
    th_num = brentq(lambda th: th * (L_t - 2.0 * HBARC / (z_t * (1.0 - z_t) * pT_t * th**2)) - Lr_L, 1e-4, 2.0)
    err_th = abs(th_closed - th_num)
    print(f"  [1D] Cardano Bjorken t_res: closed={tres_card:.12f} fm, Brent={tres_num:.12f} fm (|diff|={err_card:.2e})")
    print(f"  [1D] Exact critical angle theta_res (gamma=0.76): closed={th_closed:.12f}, Brent={th_num:.12f} (|diff|={err_th:.2e})")
    assert err_card < 1e-11 and err_th < 1e-12

    # 1E. Exact Bjorken BDMPS-Z Decoherence Integral Phi(t, theta) closed form vs quadrature
    t1_b = max(tau0_t, tf_t)
    q0_nat = cq_t * (T0_t**3)  # GeV^3
    phi_closed = 0.25 * (q0_nat * tau0_t / HBARC**3) * (th_c**2) * (
        0.5 * (L_t**2 - t1_b**2) - 2.0 * tf_t * (L_t - t1_b) + (tf_t**2) * np.log(L_t / t1_b)
    )
    phi_num, _ = quad(lambda s: 0.25 * (q0_nat * (tau0_t / s) / HBARC**3) * (th_c * (s - tf_t)) ** 2, t1_b, L_t, epsrel=1e-11)
    err_phi = abs(phi_closed - phi_num)
    print(f"  [1E] Bjorken BDMPS-Z Phi(L, theta): closed={phi_closed:.12f}, quad={phi_num:.12f} (|diff|={err_phi:.2e})")
    assert err_phi < 1e-11

    # 1F. Stehfest N=6 Laplace CDF inversion accuracy on exact Levy CDF erfc(sqrt(2*pi*ws/E_max))
    V6 = np.array([
        sum(
            ((-1) ** (i + 3))
            * (k**3 * math.factorial(2 * k))
            / (math.factorial(3 - k) * math.factorial(k) * math.factorial(k - 1) * math.factorial(i - k) * math.factorial(2 * k - i))
            for k in range((i + 1) // 2, min(i, 3) + 1)
        )
        for i in range(1, 7)
    ])
    ks = np.arange(1, 7)
    max_cdf_err = 0.0
    for E_max in [15.0, 25.0, 40.0, 70.0]:
        exact_cdf = float(erfc(np.sqrt(2.0 * np.pi * ws_test / E_max)))
        nu_s = ks * np.log(2.0) / E_max
        steh_cdf = float(np.sum((V6 / ks) * np.exp(-2.0 * np.sqrt(2.0 * np.pi * ws_test * nu_s))))
        max_cdf_err = max(max_cdf_err, abs(exact_cdf - steh_cdf))
    print(f"  [1F] Stehfest N=6 CDF vs exact Levy erfc(sqrt(2pi*ws/E)) across [15..70] GeV: max |err| = {max_cdf_err:.4f}")
    assert max_cdf_err < 0.015
    return V6 / ks, ks


V6_OVER_K, KS6 = verify_analytical_identities()


# ==============================================================================
# 2. Vectorized Woods-Saxon Optical Glauber + Bjorken 2D Trajectories
# ==============================================================================
A_PB, R_A, A_SKIN, SIGMA_NN = 208.0, 6.62, 0.546, 6.76
_zn, _zw = np.polynomial.legendre.leggauss(64)
_r_pts = 10.0 * (_zn + 1.0); _r_w = 10.0 * _zw
RHO_0 = A_PB / np.sum(4.0 * np.pi * (_r_pts**2) / (1.0 + np.exp((_r_pts - R_A) / A_SKIN)) * _r_w)
S_GRID = np.linspace(0, 16, 321)
_rr = np.sqrt(S_GRID[:, None] ** 2 + _r_pts[None, :] ** 2)
TA_GRID = np.sum(2.0 * RHO_0 / (1.0 + np.exp((_rr - R_A) / A_SKIN)) * _r_w[None, :], axis=1)
TA_ZERO = TA_GRID[0]
def T_A_interp(s): return np.interp(s, S_GRID, TA_GRID, right=0.0)

B_GRID = np.linspace(0, 18, 181)
_x1 = np.linspace(-10, 10, 65); _dx = _x1[1] - _x1[0]
_XX, _YY = np.meshgrid(_x1, _x1, indexing='ij')
TAA_GRID = np.array([
    np.sum(T_A_interp(np.sqrt((_XX + 0.5 * b) ** 2 + _YY**2)) * T_A_interp(np.sqrt((_XX - 0.5 * b) ** 2 + _YY**2))) * _dx**2
    for b in B_GRID
])
PINEL_GRID = 1.0 - np.exp(-SIGMA_NN * TAA_GRID)
SIG_CUM = np.zeros_like(B_GRID)
SIG_CUM[1:] = np.cumsum(0.5 * (2 * np.pi * B_GRID[:-1] * PINEL_GRID[:-1] + 2 * np.pi * B_GRID[1:] * PINEL_GRID[1:]) * np.diff(B_GRID))
CENT_GRID = 100.0 * SIG_CUM / SIG_CUM[-1]
CENTS = {
    '0-10%': (0, 10), '0-30%': (0, 30), '10-20%': (10, 20), '10-30%': (10, 30),
    '20-40%': (20, 40), '30-50%': (30, 50), '40-60%': (40, 60), '50-80%': (50, 80), '60-80%': (60, 80),
}


def build_all_trajs(T_max=0.485, tau0=0.6, Tc=0.155, running_qhat=True, s_mode='trento', n_b=2, n_xy=5, n_phi=6):
    t_grid = np.linspace(tau0, tau0 + 12.0, 81)
    dt = t_grid[1] - t_grid[0]
    out = {'t_grid': t_grid, 'dt': dt, 'tau0': tau0, 'T_max': T_max, 'Tc': Tc}
    np0 = 2.0 * TA_ZERO * (1.0 - np.exp(-SIGMA_NN * TA_ZERO))
    for k, (c1, c2) in CENTS.items():
        b1, b2 = np.interp(c1, CENT_GRID, B_GRID), np.interp(c2, CENT_GRID, B_GRID)
        bn, bw = np.polynomial.legendre.leggauss(n_b)
        b_pts = 0.5 * (b2 - b1) * bn + 0.5 * (b2 + b1)
        b_wts = 0.5 * (b2 - b1) * bw * 2 * np.pi * b_pts * np.interp(b_pts, B_GRID, PINEL_GRID)
        xs = np.linspace(0.4, 7.6, n_xy); ys = np.linspace(0.4, 7.6, n_xy)
        phis = np.linspace(0, 2 * np.pi, n_phi, endpoint=False)
        trajs_T, trajs_w = [], []
        for b, wb in zip(b_pts, b_wts):
            X0, Y0 = np.meshgrid(xs, ys, indexing='ij')
            wxy = T_A_interp(np.sqrt((X0 + 0.5 * b) ** 2 + Y0**2)) * T_A_interp(np.sqrt((X0 - 0.5 * b) ** 2 + Y0**2))
            mask = wxy > 5e-4 * np.max(wxy)
            x0s, y0s, ws = X0[mask], Y0[mask], wxy[mask]
            xt = x0s[:, None, None] + np.cos(phis)[None, :, None] * t_grid[None, None, :]
            yt = y0s[:, None, None] + np.sin(phis)[None, :, None] * t_grid[None, None, :]
            t1 = T_A_interp(np.sqrt((xt + 0.5 * b) ** 2 + yt**2))
            t2 = T_A_interp(np.sqrt((xt - 0.5 * b) ** 2 + yt**2))
            s_rel = np.sqrt(t1 * t2) / TA_ZERO if s_mode == 'trento' else (t1 * (1 - np.exp(-SIGMA_NN * t2)) + t2 * (1 - np.exp(-SIGMA_NN * t1))) / np0
            Tp = T_max * np.cbrt(np.maximum(s_rel * (tau0 / t_grid[None, None, :]), 0.0))
            Tp = np.where(Tp >= Tc, Tp, 0.0)
            trajs_T.append(Tp.reshape(-1, len(t_grid)))
            trajs_w.append(np.repeat(ws * wb, n_phi))
        T_all = np.vstack(trajs_T); w_all = np.concatenate(trajs_w); w_all /= np.sum(w_all)
        T3_eff = (T_all**3) * np.where(T_all > 0, (alpha_s_thermal(T_all) / ALS_REF) ** 2, 0.0) if running_qhat else T_all**3
        T43 = T_all ** (4.0 / 3.0)
        S0 = np.zeros_like(T3_eff); S1 = np.zeros_like(T3_eff)
        S0[:, :-1] = np.cumsum((0.5 * (T3_eff[:, :-1] + T3_eff[:, 1:]) * dt)[:, ::-1], axis=1)[:, ::-1]
        S1[:, :-1] = np.cumsum((0.5 * (T3_eff[:, :-1] * t_grid[:-1] + T3_eff[:, 1:] * t_grid[1:]) * dt)[:, ::-1], axis=1)[:, ::-1]
        wc_unit = np.maximum(S1 - t_grid[None, :] * S0, 0.0) / (HBARC**2)
        L_exit = np.where(np.any(T_all > 0, axis=1), t_grid[len(t_grid) - 1 - np.argmax(T_all[:, ::-1] > 0, axis=1)], tau0)
        T_avg = np.sum(T_all, axis=1) / np.maximum(np.sum(T_all > 0, axis=1), 1)
        out[k] = {
            'T': T_all, 'T3': T3_eff, 'T43': T43, 'w': w_all, 'wc_unit': wc_unit,
            'L_mean': float(w_all @ (L_exit - tau0)), 'T_mean': float(w_all @ T_avg),
        }
    return out


# ==============================================================================
# 3. Vacuum Baseline (MLL+CMW+NP) & Embedded Dataset Loader
# ==============================================================================
def alpha_s_qcd(mu, mu_freeze=0.5):
    m = np.maximum(mu, mu_freeze)
    aZ, MZ, mb, mc = 0.1180, 91.1876, 4.18, 1.27
    b5, b4, b3 = 23 / (12 * np.pi), 25 / (12 * np.pi), 27 / (12 * np.pi)
    ab = aZ / (1 + 2 * b5 * aZ * np.log(mb / MZ))
    ac = ab / (1 + 2 * b4 * ab * np.log(mc / mb))
    return np.minimum(
        np.where(m >= mb, aZ / (1 + 2 * b5 * aZ * np.log(m / MZ)),
                 np.where(m >= mc, ab / (1 + 2 * b4 * ab * np.log(m / mb)), ac / (1 + 2 * b3 * ac * np.log(m / mc)))),
        1.0,
    )


def compute_vac_baseline(rgs_eval, pT, R, zcut, fq_inc, n_exp_rg=None, n_inc_fallback=6.2, dn_gq=1.05,
                         mu_freeze=1.20, Omega_F=0.76, k_shape=3.5, scale_als=0.80):
    def _eval(pT_loc):
        zg_nodes, zg_wts = np.polynomial.legendre.leggauss(6)
        z_pts = 0.5 * (0.5 - zcut) * zg_nodes + 0.5 * (0.5 + zcut); z_w = 0.5 * (0.5 - zcut) * zg_wts
        Pq_z = CF * ((1 + (1 - z_pts) ** 2) / z_pts + (1 + z_pts**2) / (1 - z_pts))
        Pg_gg = CA * ((1 - z_pts) / z_pts + z_pts / (1 - z_pts) + z_pts * (1 - z_pts)) * 2.0
        Pg_qq = NF * TR * (z_pts**2 + (1 - z_pts) ** 2) * 2.0
        Pg_z = Pg_gg + Pg_qq
        th_grid = np.unique(np.concatenate([np.geomspace(1e-4, R, 250), np.linspace(1e-4, R, 250)]))
        du_arr = np.diff(np.log(th_grid))
        out = {}; gk = gamma_fn(k_shape)
        for flav, Pz, cfac in [('q', Pq_z, 1.0), ('g', Pg_z, CA / CF)]:
            kt = np.outer(th_grid, z_pts) * pT_loc
            als = alpha_s_qcd(kt, mu_freeze); als_cmw = scale_als * als * (1.0 + als / (2 * np.pi) * K_CMW)
            step = 1.0 / (1.0 + (mu_freeze / np.maximum(kt, 1e-6)) ** 4)
            dSig_du = np.sum((als_cmw / np.pi) * Pz[None, :] * z_w[None, :] * step, axis=1)
            Sig = np.zeros_like(th_grid)
            Sig[:-1] = np.cumsum((0.5 * (dSig_du[:-1] + dSig_du[1:]) * du_arr)[::-1])[::-1]
            pdf_pert = (dSig_du / th_grid) * np.exp(-Sig); f_untag = np.exp(-Sig[0])
            d0 = cfac * Omega_F / (zcut * pT_loc)
            vals = []
            for rg in rgs_eval:
                dt_near = np.linspace(0.0, min(rg, 10.0 * d0), 100); th_near = rg - dt_near[::-1]
                p_near = np.interp(th_near, th_grid, pdf_pert, left=0.0, right=0.0); dt_ev = rg - th_near
                fnp = ((k_shape / d0) ** k_shape / gk) * (dt_ev ** (k_shape - 1.0)) * np.exp(-k_shape * dt_ev / d0)
                vals.append(np.trapezoid(p_near * fnp, th_near) + f_untag * ((k_shape / d0) ** k_shape / gk) * (rg ** (k_shape - 1.0)) * np.exp(-k_shape * rg / d0))
            out[flav] = np.array(vals)
        return out, float(np.sum(Pg_qq * z_w) / np.sum(Pg_z * z_w))

    r0, f_gqq = _eval(pT); rp, _ = _eval(pT * 1.05); rm, _ = _eval(pT * 0.95)
    dnq = -(np.log(rp['q'] + 1e-30) - np.log(rm['q'] + 1e-30)) / np.log(1.05 / 0.95)
    dng = -(np.log(rp['g'] + 1e-30) - np.log(rm['g'] + 1e-30)) / np.log(1.05 / 0.95)
    pmix = fq_inc * r0['q'] + (1.0 - fq_inc) * r0['g']
    fq_rg = (fq_inc * r0['q']) / pmix
    if n_exp_rg is not None:
        diff = dn_gq + (dng - dnq)
        nq_eff = n_exp_rg - (1.0 - fq_rg) * diff
        ng_eff = n_exp_rg + fq_rg * diff
    else:
        nq_i = n_inc_fallback - (1.0 - fq_inc) * dn_gq
        ng_i = n_inc_fallback + fq_inc * dn_gq
        nq_eff = nq_i + dnq; ng_eff = ng_i + dng
    return fq_rg, np.clip(nq_eff, 2.5, 10.5), np.clip(ng_eff, 2.5, 10.5), f_gqq, pmix


U_LOG = np.linspace(np.log(0.4), np.log(26.0), 14); U_PTS = np.exp(U_LOG); DU_LOG = U_LOG[1] - U_LOG[0]


def laguerre_weights_mat(n_arr):
    lw = n_arr[:, None] * U_LOG[None, :] - U_PTS[None, :] - gammaln(n_arr)[:, None]
    w = np.exp(lw) * DU_LOG
    return w / np.sum(w, axis=1, keepdims=True)


def build_cov_inv(stat, sys, y, taa_rel, lumi_rel, rho_sys=0.5):
    C = np.diag(stat**2 + (1.0 - rho_sys) * sys**2) + rho_sys * np.outer(sys, sys) + np.outer(y * taa_rel, y * taa_rel) + np.outer(y * lumi_rel, y * lumi_rel)
    return np.linalg.inv(C)


def load_embedded_datasets(use_pythia8_2504=False, stat_floor_2504=None):
    def _pt_eff(lo, hi, n): return ((lo ** (1 - n) - hi ** (1 - n)) / ((n - 1) * (hi - lo))) ** (-1.0 / n)
    pe = np.array([_pt_eff(lo, hi, n) for (lo, hi), n in zip([(158, 200), (200, 315), (315, 501), (501, 1000)], [5.85, 6.28, 6.94, 7.6])])
    mids = np.sqrt(pe[:-1] * pe[1:])
    rgs_2211 = np.array(EMBEDDED_DATA['atlas_2211_rgs'])
    t2_pp = np.array(EMBEDDED_DATA['atlas_2211_T2_pp'])  # (4, 12)
    N_RH = {174.3: [], 232.6: [], 363.6: []}
    for j in range(len(rgs_2211)):
        raw = -np.diff(np.log(t2_pp[:, j])) / np.diff(np.log(pe))
        for p_rep, p_eval in [(174.3, 200.0), (232.6, 260.0), (363.6, 400.0)]:
            N_RH[p_rep].append(float(np.interp(np.log(p_eval), np.log(mids), raw)))
    for p in N_RH:
        N_RH[p] = np.array(N_RH[p])

    a2211 = []
    for cname in ['0-10%', '10-30%', '30-50%', '50-80%']:
        cd = EMBEDDED_DATA['atlas_2211_RAA'][cname]
        taa_rel = cd['taa_rel']
        for b_idx, (pT_rep, fq_inc, n_inc) in enumerate([(174.3, 0.40, 5.85), (232.6, 0.46, 6.28), (363.6, 0.54, 6.94)]):
            y = np.array(cd['bins'][b_idx]['y'])
            stat = np.array(cd['bins'][b_idx]['stat'])
            sys_e = np.array(cd['bins'][b_idx]['sys'])
            fq_rg, nq_eff, ng_eff, f_gqq, pmix = compute_vac_baseline(rgs_2211, pT_rep, 0.4, 0.2, fq_inc, n_exp_rg=N_RH[pT_rep])
            a2211.append({
                'kind': 'raa', 'name': f'2211_{cname}_{int(pT_rep)}', 'cent': cname, 'pT': pT_rep, 'rgs': rgs_2211,
                'y': y, 'fq_inc': fq_inc, 'n_inc': n_inc, 'pmix': pmix,
                'Cinv_0': build_cov_inv(stat, sys_e, y, taa_rel, 0.016, 0.0),
                'Cinv_5': build_cov_inv(stat, sys_e, y, taa_rel, 0.016, 0.5),
                'Cinv_75': build_cov_inv(stat, sys_e, y, taa_rel, 0.016, 0.75),
                'fq': fq_rg, 'nq': nq_eff, 'ng': ng_eff, 'z_eff': 0.33, 'f_gqq': f_gqq,
                'Wq': laguerre_weights_mat(nq_eff), 'Wg': laguerre_weights_mat(ng_eff),
            })

    rgs_2504 = np.array(EMBEDDED_DATA['atlas_2504_dR'])[1:]
    fq_2504, nq_2504, ng_2504, f_gqq_2504, _ = compute_vac_baseline(rgs_2504, 221.0, 1.0, 0.15, 0.45, n_inc_fallback=6.18)
    if use_pythia8_2504:
        fq_2504 = np.array(EMBEDDED_DATA['pythia8_2509_fq'])
    Wq_2504 = laguerre_weights_mat(nq_2504); Wg_2504 = laguerre_weights_mat(ng_2504)
    a2504 = []
    for cname in ['0-10%', '10-20%', '20-40%', '40-60%', '60-80%']:
        cd = EMBEDDED_DATA['atlas_2504_RAA'][cname]
        y = np.array(cd['y'])[1:]
        stat = np.array(cd['stat'])[1:]
        if stat_floor_2504 is not None:
            stat = np.maximum(stat, stat_floor_2504)
        sys_e = np.array(cd['sys'])[1:]
        a2504.append({
            'kind': 'raa', 'name': f'2504_{cname}', 'cent': cname, 'pT': 221.0, 'rgs': rgs_2504,
            'y': y, 'fq_inc': 0.45, 'n_inc': 6.18,
            'Cinv_0': build_cov_inv(stat, sys_e, y, cd['taa_rel'], 0.010, 0.0),
            'Cinv_5': build_cov_inv(stat, sys_e, y, cd['taa_rel'], 0.010, 0.5),
            'Cinv_75': build_cov_inv(stat, sys_e, y, cd['taa_rel'], 0.010, 0.75),
            'fq': fq_2504, 'nq': nq_2504, 'ng': ng_2504, 'z_eff': 0.28, 'f_gqq': f_gqq_2504,
            'Wq': Wq_2504, 'Wg': Wg_2504,
        })

    al = []
    for key, cname, R in [('0-10%_R0.2', '0-10%', 0.2), ('30-50%_R0.4', '30-50%', 0.4)]:
        ad = EMBEDDED_DATA['alice_2107'][key]
        th_lo = np.array(ad['th_lo']); th_hi = np.array(ad['th_hi'])
        rgs = 0.5 * (th_lo + th_hi) * R; widths = th_hi - th_lo
        y = np.array(ad['y']); stat = np.array(ad['stat']); sys_e = np.array(ad['sys'])
        fq_rg, nq_eff, ng_eff, f_gqq, _ = compute_vac_baseline(rgs, 95.0, R, 0.2, 0.35, n_inc_fallback=5.45)
        al.append({
            'kind': 'alice', 'name': f'ALICE_{key}', 'cent': cname, 'pT': 95.0, 'rgs': rgs,
            'widths': widths, 'pp_yield': np.array(ad['pp_y']), 'pp_untag': ad['pp_untag'],
            'y': y, 'fq_inc': 0.35, 'n_inc': 5.45,
            'Cinv_0': build_cov_inv(stat, sys_e, y, 0.0, 0.0, 0.0),
            'Cinv_5': build_cov_inv(stat, sys_e, y, 0.0, 0.0, 0.5),
            'Cinv_75': build_cov_inv(stat, sys_e, y, 0.0, 0.0, 0.75),
            'fq': fq_rg, 'nq': nq_eff, 'ng': ng_eff, 'z_eff': 0.33, 'f_gqq': f_gqq,
            'Wq': laguerre_weights_mat(nq_eff), 'Wg': laguerre_weights_mat(ng_eff),
        })

    cms = []
    for tag, x_min, fq_inc in [('0.4', 0.4, 0.55), ('0.8', 0.8, 0.75)]:
        cd = EMBEDDED_DATA['cms_2405'][tag]
        y = np.array(cd['y']); stat = np.array(cd['stat']); mc_stat = np.array(cd['mc_stat'])
        R_stat = 0.75 * np.array(cd['R_pbpb']) + 0.25 * np.array(cd['R_pp'])
        C_stat = R_stat * np.outer(stat, stat) + np.diag(mc_stat**2)
        C_sc = np.zeros((4, 4)); C_sd = np.zeros((4, 4))
        for vec in cd['sys_vecs']:
            v = np.array(vec); C_sc += np.outer(v, v); C_sd += np.diag(v**2)
        rgs = np.array([0.02, 0.06, 0.10, 0.16]); widths = np.array([0.04, 0.04, 0.04, 0.08])
        fq_rg, _, _, f_gqq, _ = compute_vac_baseline(rgs, 110.0, 0.2, 0.2, fq_inc, n_inc_fallback=5.5)
        w_t = np.array(cd['pp_y']) * widths
        xj_grid = np.linspace(x_min + 0.02, 1.25, 10)
        p_xj = np.exp(-0.5 * ((xj_grid - 0.92) / 0.15) ** 2); p_xj /= np.sum(p_xj)
        nu_cms = (KS6[None, :] * np.log(2.0) / (122.0 * (xj_grid - x_min))[:, None]).ravel()
        cms.append({
            'kind': 'cms', 'name': f'CMS_xJ>{tag}', 'cent': '0-30%', 'pT': 110.0, 'rgs': rgs,
            'y': y, 'fq_inc': fq_inc, 'n_inc': 5.5,
            'Cinv_0': np.linalg.inv(C_stat + C_sd),
            'Cinv_5': np.linalg.inv(C_stat + 0.5 * C_sc + 0.5 * C_sd),
            'Cinv_75': np.linalg.inv(C_stat + 0.75 * C_sc + 0.25 * C_sd),
            'fq': fq_rg, 'z_eff': 0.33, 'f_gqq': f_gqq, 'w_u': cd['pp_untag'], 'w_t': w_t,
            'xj_grid': xj_grid, 'p_xj': p_xj, 'nu_cms': nu_cms,
        })
    return a2211, a2504, al, cms


# ==============================================================================
# 4. Prediction Engines: Kernel A (BDMPS-Z) & Kernel B (Holographic CR)
# ==============================================================================
def predict_bdmps(ds, trajs, mode, params, alpha_med=0.30, prompt_rp=False, override_fq=None, override_W=None):
    tr = trajs[ds['cent']]
    t_grid, dt, tau0 = trajs['t_grid'], trajs['dt'], trajs['tau0']
    T_all, T3, w_tr, wc_u = tr['T'], tr['T3'], tr['w'], tr['wc_unit']
    rgs = ds['rgs']; pT = ds['pT']; z_eff = ds['z_eff']; f_gqq = ds['f_gqq']
    fq_use = ds['fq'] if override_fq is None else override_fq
    Wq_use = ds['Wq'] if (override_W is None and 'Wq' in ds) else (override_W[0] if override_W is not None else None)
    Wg_use = ds['Wg'] if (override_W is None and 'Wg' in ds) else (override_W[1] if override_W is not None else None)
    Ntr, Nt = T_all.shape; c_q = params[0]
    nu_pts = ds['nu_cms'] if ds['kind'] == 'cms' else (U_PTS / pT)
    pref_q = 2.0 * alpha_med * CF / np.pi; pref_g = 2.0 * alpha_med * CA / np.pi
    F0 = F_bdmps((c_q * wc_u[:, 0])[:, None] * nu_pts[None, :])
    Q1_q = np.exp(-pref_q * F0); Q1_g = np.exp(-pref_g * F0)

    def _finish(Q2_q_avg, Q2_g_avg):
        if ds['kind'] == 'cms':
            nx = len(ds['xj_grid'])
            cq = np.clip(np.sum(Q2_q_avg.reshape(len(rgs), nx, 6) * V6_OVER_K[None, None, :], axis=2), 0.0, 1.0) @ ds['p_xj']
            cg = np.clip(np.sum(Q2_g_avg.reshape(len(rgs), nx, 6) * V6_OVER_K[None, None, :], axis=2), 0.0, 1.0) @ ds['p_xj']
            surv = fq_use * cq + (1.0 - fq_use) * cg
            cu_q = np.clip(np.sum((w_tr @ Q1_q).reshape(nx, 6) * V6_OVER_K[None, :], axis=1), 0.0, 1.0) @ ds['p_xj']
            cu_g = np.clip(np.sum((w_tr @ Q1_g).reshape(nx, 6) * V6_OVER_K[None, :], axis=1), 0.0, 1.0) @ ds['p_xj']
            cu = 0.85 * cu_q + 0.15 * cu_g
            return surv / ((np.sum(ds['w_t'] * surv) + ds['w_u'] * cu) / (np.sum(ds['w_t']) + ds['w_u']))
        raa = fq_use * np.sum(Wq_use * Q2_q_avg, axis=1) + (1.0 - fq_use) * np.sum(Wg_use * Q2_g_avg, axis=1)
        if ds['kind'] == 'alice':
            wu_q = laguerre_weights_mat(np.array([4.8]))[0]; wu_g = laguerre_weights_mat(np.array([5.8]))[0]
            raa_u = 0.70 * (wu_q @ (w_tr @ Q1_q)) + 0.30 * (wu_g @ (w_tr @ Q1_g))
            w_tag = ds['pp_yield'] * ds['widths']
            return raa / ((np.sum(w_tag * raa) + ds['pp_untag'] * raa_u) / (np.sum(w_tag) + ds['pp_untag']))
        return raa

    if mode == 'coh':
        return _finish(
            np.broadcast_to((w_tr @ Q1_q)[None, :], (len(rgs), len(nu_pts))),
            np.broadcast_to((w_tr @ Q1_g)[None, :], (len(rgs), len(nu_pts))),
        )

    t_f = 2.0 * HBARC / (z_eff * (1.0 - z_eff) * pT * rgs**2)
    t_sep0 = np.zeros_like(t_f) if prompt_rp else t_f
    t_act = np.zeros_like(t_f) if prompt_rp else t_f

    if mode == 'inc':
        t_res = np.maximum(tau0, t_act)
        idx_f = np.clip((t_res - tau0) / dt, 0.0, Nt - 1.0001)
        k0 = idx_f.astype(int); frac = idx_f - k0
        wc_ex = c_q * ((1.0 - frac)[None, :] * wc_u[:, k0] + frac[None, :] * wc_u[:, k0 + 1])
        Q_sing = np.exp(-pref_g * F_bdmps(wc_ex[:, :, None] * nu_pts[None, None, :]))
    elif mode == 'step_debye':
        R_res, gamma = params[1], params[2]
        r_perp = rgs[:, None] * np.maximum(t_grid[None, :] - t_sep0[:, None], 0.0)
        L_res = np.where(T_all > 0, (R_res * HBARC / (np.pi * T_REF)) * (T_REF / np.maximum(T_all, 1e-6)) ** gamma, 1e9)
        diff = r_perp[:, None, :] - L_res[None, :, :]
        resolved = (diff >= 0.0) & (T_all[None, :, :] > 0) & (t_grid[None, None, :] >= t_act[:, None, None])
        has_res = np.any(resolved, axis=2); k1 = np.argmax(resolved, axis=2); k0 = np.maximum(k1 - 1, 0)
        rg_i = np.arange(len(rgs))[:, None]; tr_i = np.arange(Ntr)[None, :]
        d0 = diff[rg_i, tr_i, k0]; d1 = diff[rg_i, tr_i, k1]
        can_interp = (k1 > 0) & (d0 < 0) & (T_all[tr_i, k0] > 0)
        alpha = np.where(can_interp, np.clip(-d0 / np.maximum(d1 - d0, 1e-9), 0.0, 1.0), 1.0)
        wc_ex = np.where(has_res, c_q * ((1.0 - alpha) * wc_u[tr_i, k0] + alpha * wc_u[tr_i, k1]), 0.0).T
        Q_sing = np.exp(-pref_g * F_bdmps(wc_ex[:, :, None] * nu_pts[None, None, :]))
    elif mode == 'smooth_debye':
        R_res, gamma = params[1], params[2]
        T_s = t_grid[::2]; T_all_s = T_all[:, ::2]; wc_s = c_q * wc_u[:, ::2]
        Q_ex_s = np.exp(-pref_g * F_bdmps(wc_s[:, :, None] * nu_pts[None, None, :]))
        Q_mid = 0.5 * (Q_ex_s[:, :-1, :] + Q_ex_s[:, 1:, :])
        r_perp = rgs[:, None] * np.maximum(T_s[None, :] - t_sep0[:, None], 0.0)
        L_res = np.where(T_all_s > 0, (R_res * HBARC / (np.pi * T_REF)) * (T_REF / np.maximum(T_all_s, 1e-6)) ** gamma, 1e9)
        ratio2 = np.where((T_all_s[None, :, :] > 0) & (T_s[None, None, :] >= t_act[:, None, None]), (r_perp[:, None, :] / L_res[None, :, :]) ** 2, 0.0)
        S2 = np.exp(-np.maximum.accumulate(ratio2, axis=2))
        dDelta = S2[:, :, :-1] - S2[:, :, 1:]
        Q_sing = (1.0 - S2[:, :, 0]).T[:, :, None] * Q_ex_s[:, 0:1, :] + S2[:, :, -1].T[:, :, None] + np.matmul(np.transpose(dDelta, (1, 0, 2)), Q_mid)
    elif mode == 'bdmps':
        xi_dec = params[1]
        T_s = t_grid[::2]; DT_s = T_s[1] - T_s[0]; T3_s = T3[:, ::2]; wc_s = c_q * wc_u[:, ::2]
        Q_ex_s = np.exp(-pref_g * F_bdmps(wc_s[:, :, None] * nu_pts[None, None, :]))
        Q_mid = 0.5 * (Q_ex_s[:, :-1, :] + Q_ex_s[:, 1:, :])
        rp2 = (rgs[:, None] * np.maximum(T_s[None, :] - t_sep0[:, None], 0.0)) ** 2
        ig = rp2[:, None, :] * T3_s[None, :, :]
        Phi = np.zeros_like(ig)
        Phi[:, :, 1:] = np.cumsum(0.5 * (ig[:, :, :-1] + ig[:, :, 1:]) * DT_s, axis=2) * (xi_dec * c_q / (4.0 * HBARC**3))
        S2 = np.exp(-Phi); dDelta = S2[:, :, :-1] - S2[:, :, 1:]
        Q_sing = S2[:, :, -1].T[:, :, None] + np.matmul(np.transpose(dDelta, (1, 0, 2)), Q_mid)
    elif mode == 'qmed':
        Q_med = params[1]; Q12 = np.sqrt(z_eff * (1.0 - z_eff)) * pT * rgs
        p_dec = np.exp(-((Q_med / np.maximum(Q12, 1e-6)) ** 2))
        t_res = np.maximum(tau0, t_act)
        idx_f = np.clip((t_res - tau0) / dt, 0.0, Nt - 1.0001)
        k0 = idx_f.astype(int); frac = idx_f - k0
        wc_ex = c_q * ((1.0 - frac)[None, :] * wc_u[:, k0] + frac[None, :] * wc_u[:, k0 + 1])
        Q_sing = (1.0 - p_dec[None, :, None]) + p_dec[None, :, None] * np.exp(-pref_g * F_bdmps(wc_ex[:, :, None] * nu_pts[None, None, :]))

    Q_s_ujr = np.transpose(Q_sing, (2, 0, 1))
    Q2_q_avg = np.matmul((w_tr[:, None] * Q1_q).T[:, None, :], Q_s_ujr)[:, 0, :].T
    Q2_gg_avg = np.matmul((w_tr[:, None] * Q1_g).T[:, None, :], Q_s_ujr)[:, 0, :].T
    Q2_g_avg = (1.0 - f_gqq) * Q2_gg_avg + f_gqq * (w_tr @ Q1_g)[None, :]
    return _finish(Q2_q_avg, Q2_g_avg)


def predict_holo(ds, trajs, mode, params, prompt_rp=True):
    tr = trajs[ds['cent']]
    t_grid, dt, tau0 = trajs['t_grid'], trajs['dt'], trajs['tau0']
    T_all, T43, w_tr = tr['T'], tr['T43'], tr['w']
    rgs = ds['rgs']; pT = ds['pT']; z_eff = ds['z_eff']; f_gqq = ds['f_gqq']
    Ntr, Nt = T_all.shape; Nrg = len(rgs)
    kap_q = params[0]; kap_g = kap_q * CAS_G_13
    x0 = t_grid - tau0

    def step_rate(E_in, kap, x_arr):
        fac = 2.0 * kap / (HBARC * (E_in ** (1.0 / 3.0)))
        u = fac * x_arr[..., None, :] * T43
        u_c = np.minimum(u, 0.995)
        return np.where(u >= 1.0, E_in, (4.0 / np.pi) * E_in * (fac * T43) * (u_c**2) / np.sqrt(1.0 - u_c**2) * dt)

    E0 = pT * 1.15
    dEq_step = step_rate(E0, kap_q, x0); dEg_step = step_rate(E0, kap_g, x0)

    def _eval_obs(dE_q_mat, dE_gg_mat, dE_qq_mat):
        if ds['kind'] == 'cms':
            E_thr = 122.0 * (ds['xj_grid'] - (0.8 if '0.8' in ds['name'] else 0.4))
            def _surv(dE_rt): return (expit((E_thr[None, None, :] - dE_rt[:, :, None]) / 4.0) @ ds['p_xj']) @ w_tr
            surv = ds['fq'] * _surv(dE_q_mat) + (1.0 - ds['fq']) * ((1.0 - f_gqq) * _surv(dE_gg_mat) + f_gqq * _surv(dE_qq_mat))
            dEq0 = np.minimum(np.sum(dEq_step, axis=1), E0); dEg0 = np.minimum(np.sum(dEg_step, axis=1), E0)
            cu = 0.85 * ((expit((E_thr[None, :] - dEq0[:, None]) / 4.0) @ ds['p_xj']) @ w_tr) + 0.15 * ((expit((E_thr[None, :] - dEg0[:, None]) / 4.0) @ ds['p_xj']) @ w_tr)
            return surv / ((np.sum(ds['w_t'] * surv) + ds['w_u'] * cu) / (np.sum(ds['w_t']) + ds['w_u']))
        sq = ((1.0 + dE_q_mat / pT) ** (-ds['nq'][:, None])) @ w_tr
        sgg = ((1.0 + dE_gg_mat / pT) ** (-ds['ng'][:, None])) @ w_tr
        sqq = ((1.0 + dE_qq_mat / pT) ** (-ds['ng'][:, None])) @ w_tr
        raa = ds['fq'] * sq + (1.0 - ds['fq']) * ((1.0 - f_gqq) * sgg + f_gqq * sqq)
        if ds['kind'] == 'alice':
            dEq0 = np.minimum(np.sum(dEq_step, axis=1), E0); dEg0 = np.minimum(np.sum(dEg_step, axis=1), E0)
            raa_u = 0.70 * (((1.0 + dEq0 / pT) ** (-4.8)) @ w_tr) + 0.30 * (((1.0 + dEg0 / pT) ** (-5.8)) @ w_tr)
            w_tag = ds['pp_yield'] * ds['widths']
            return raa / ((np.sum(w_tag * raa) + ds['pp_untag'] * raa_u) / (np.sum(w_tag) + ds['pp_untag']))
        return raa

    if mode == 'coh':
        dEq0 = np.broadcast_to(np.minimum(np.sum(dEq_step, axis=1), E0)[None, :], (Nrg, Ntr))
        dEg0 = np.broadcast_to(np.minimum(np.sum(dEg_step, axis=1), E0)[None, :], (Nrg, Ntr))
        return _eval_obs(dEq0, dEg0, dEg0)

    t_f = 2.0 * HBARC / (z_eff * (1.0 - z_eff) * pT * rgs**2)
    t_sep0 = np.zeros_like(t_f) if prompt_rp else t_f
    t_act = np.zeros_like(t_f) if prompt_rp else t_f
    if mode == 'inc':
        w_res = ((t_grid[None, None, :] >= np.maximum(tau0, t_act)[:, None, None]) & (T_all[None, :, :] > 0)).astype(float)
    else:
        R_res, gamma = params[1], params[2]
        r_perp = rgs[:, None] * np.maximum(t_grid[None, :] - t_sep0[:, None], 0.0)
        L_res = np.where(T_all > 0, (R_res * HBARC / (np.pi * T_REF)) * (T_REF / np.maximum(T_all, 1e-6)) ** gamma, 1e9)
        active = (T_all[None, :, :] > 0) & (t_grid[None, None, :] >= t_act[:, None, None])
        w_res = 1.0 - np.exp(-np.maximum.accumulate(np.where(active, (r_perp[:, None, :] / L_res[None, :, :]) ** 2, 0.0), axis=2))

    x_d = np.maximum(t_grid[None, :] - np.maximum(tau0, t_act)[:, None], 0.0)
    E1, E2 = (1.0 - z_eff) * E0, z_eff * E0
    dEq1 = step_rate(E1, kap_q, x_d); dEg2 = step_rate(E2, kap_g, x_d)
    dEg1 = step_rate(E1, kap_g, x_d); dEq2 = step_rate(E2, kap_q, x_d)
    dEq_2p = np.minimum(np.sum((1.0 - w_res) * dEq_step[None, :, :], axis=2) + np.minimum(np.sum(w_res * dEq1, axis=2), E1) + np.minimum(np.sum(w_res * dEg2, axis=2), E2), E0)
    dEgg_2p = np.minimum(np.sum((1.0 - w_res) * dEg_step[None, :, :], axis=2) + np.minimum(np.sum(w_res * dEg1, axis=2), E1) + np.minimum(np.sum(w_res * dEg2, axis=2), E2), E0)
    dEqq_2p = np.minimum(np.sum((1.0 - w_res) * dEg_step[None, :, :], axis=2) + np.minimum(np.sum(w_res * dEq1, axis=2), E1) + np.minimum(np.sum(w_res * dEq2, axis=2), E2), E0)
    return _eval_obs(dEq_2p, dEgg_2p, dEqq_2p)


def chi2_eval(ds_list, trajs, mode, params, cov_key='Cinv_5', alpha_med=0.30, prompt_rp=False):
    tot = 0.0
    for ds in ds_list:
        r = predict_bdmps(ds, trajs, mode, params, alpha_med=alpha_med, prompt_rp=prompt_rp) - ds['y']
        tot += float(r @ ds[cov_key] @ r)
    return tot


# ==============================================================================
# 5. Exact Factorized 3D Bayesian Grid Evaluator (exact to machine precision!)
# ==============================================================================
def fast_grid_smooth_debye(ds_list, trajs, c_grid, r_grid, g_grid, cov_key='Cinv_5', alpha_med=0.30, prompt_rp=True):
    Nc, Nr, Ng = len(c_grid), len(r_grid), len(g_grid)
    C3 = np.zeros((Nc, Nr, Ng))
    T_s = trajs['t_grid'][::2]
    pref_q = 2.0 * alpha_med * CF / np.pi; pref_g = 2.0 * alpha_med * CA / np.pi

    for ds in ds_list:
        tr = trajs[ds['cent']]
        T_all_s = tr['T'][:, ::2]; w_tr = tr['w']; wc_u = tr['wc_unit']; wc_u_s = wc_u[:, ::2]
        rgs = ds['rgs']; pT = ds['pT']; z_eff = ds['z_eff']; f_gqq = ds['f_gqq']
        Nrg = len(rgs); nu_pts = ds['nu_cms'] if ds['kind'] == 'cms' else (U_PTS / pT)
        Cinv = ds[cov_key]; y_obs = ds['y']
        t_f = 2.0 * HBARC / (z_eff * (1.0 - z_eff) * pT * rgs**2)
        t_sep0 = np.zeros_like(t_f) if prompt_rp else t_f
        t_act = np.zeros_like(t_f) if prompt_rp else t_f
        r_perp = rgs[:, None] * np.maximum(T_s[None, :] - t_sep0[:, None], 0.0)
        active = (T_all_s[None, :, :] > 0) & (T_s[None, None, :] >= t_act[:, None, None])

        if ds['kind'] != 'cms':
            M0 = np.zeros((Nc, Nrg, len(w_tr)))
            Mend = np.zeros((Nc, Nrg, len(w_tr)))
            Mmid = np.zeros((Nc, Nrg, len(w_tr), len(T_s) - 1))
            base_gqq = np.zeros((Nc, Nrg))
            raa_u_c = np.zeros(Nc)
            W_q_eff = ds['fq'][:, None] * ds['Wq']
            W_g_eff = ((1.0 - ds['fq']) * (1.0 - f_gqq))[:, None] * ds['Wg']
            for ic, c_q in enumerate(c_grid):
                F0 = F_bdmps((c_q * wc_u[:, 0])[:, None] * nu_pts[None, :])
                Q1_q = np.exp(-pref_q * F0); Q1_g = np.exp(-pref_g * F0)
                Q_ex_s = np.exp(-pref_g * F_bdmps((c_q * wc_u_s)[:, :, None] * nu_pts[None, None, :]))
                Q_mid = 0.5 * (Q_ex_s[:, :-1, :] + Q_ex_s[:, 1:, :])
                A_rju = (W_q_eff[:, None, :] * Q1_q[None, :, :] + W_g_eff[:, None, :] * Q1_g[None, :, :]) * w_tr[None, :, None]
                Mend[ic] = np.sum(A_rju, axis=2)
                M0[ic] = np.sum(A_rju * Q_ex_s[None, :, 0, :], axis=2)
                Mmid[ic] = np.transpose(np.matmul(np.transpose(A_rju, (1, 0, 2)), np.transpose(Q_mid, (0, 2, 1))), (1, 0, 2))
                base_gqq[ic] = ((1.0 - ds['fq']) * f_gqq) * (ds['Wg'] @ (w_tr @ Q1_g))
                if ds['kind'] == 'alice':
                    wu_q = laguerre_weights_mat(np.array([4.8]))[0]; wu_g = laguerre_weights_mat(np.array([5.8]))[0]
                    raa_u_c[ic] = 0.70 * (wu_q @ (w_tr @ Q1_q)) + 0.30 * (wu_g @ (w_tr @ Q1_g))
            for ig, gam in enumerate(g_grid):
                L_unit = np.where(T_all_s > 0, (HBARC / (np.pi * T_REF)) * (T_REF / np.maximum(T_all_s, 1e-6)) ** gam, 1e9)
                rmax_unit = np.maximum.accumulate(np.where(active, (r_perp[:, None, :] / L_unit[None, :, :]) ** 2, 0.0), axis=2)
                for ir, Rv in enumerate(r_grid):
                    S2 = np.exp(-rmax_unit / (Rv**2))
                    dDelta = S2[:, :, :-1] - S2[:, :, 1:]
                    pred = base_gqq + np.einsum('crj,rj->cr', M0, 1.0 - S2[:, :, 0]) + np.einsum('crj,rj->cr', Mend, S2[:, :, -1]) + np.einsum('crjk,rjk->cr', Mmid, dDelta)
                    if ds['kind'] == 'alice':
                        w_tag = ds['pp_yield'] * ds['widths']
                        norm = (pred @ w_tag + ds['pp_untag'] * raa_u_c) / (np.sum(w_tag) + ds['pp_untag'])
                        pred = pred / norm[:, None]
                    res = pred - y_obs[None, :]
                    C3[:, ir, ig] += np.einsum('cr,rs,cs->c', res, Cinv, res)
        else:
            nx = len(ds['xj_grid'])
            Q1q_l, Q1g_l, Qex0_l, Qmid_l, cu_l = [], [], [], [], []
            for ic, c_q in enumerate(c_grid):
                F0 = F_bdmps((c_q * wc_u[:, 0])[:, None] * nu_pts[None, :])
                Q1_q = np.exp(-pref_q * F0); Q1_g = np.exp(-pref_g * F0)
                Q_ex_s = np.exp(-pref_g * F_bdmps((c_q * wc_u_s)[:, :, None] * nu_pts[None, None, :]))
                Q1q_l.append((w_tr[:, None] * Q1_q).T[:, None, :])
                Q1g_l.append((w_tr[:, None] * Q1_g).T[:, None, :])
                Qex0_l.append(Q_ex_s[:, 0:1, :])
                Qmid_l.append(0.5 * (Q_ex_s[:, :-1, :] + Q_ex_s[:, 1:, :]))
                cu_q = np.clip(np.sum((w_tr @ Q1_q).reshape(nx, 6) * V6_OVER_K[None, :], axis=1), 0.0, 1.0) @ ds['p_xj']
                cu_g = np.clip(np.sum((w_tr @ Q1_g).reshape(nx, 6) * V6_OVER_K[None, :], axis=1), 0.0, 1.0) @ ds['p_xj']
                cu_l.append((0.85 * cu_q + 0.15 * cu_g, w_tr @ Q1_g))
            for ig, gam in enumerate(g_grid):
                L_unit = np.where(T_all_s > 0, (HBARC / (np.pi * T_REF)) * (T_REF / np.maximum(T_all_s, 1e-6)) ** gam, 1e9)
                rmax_unit = np.maximum.accumulate(np.where(active, (r_perp[:, None, :] / L_unit[None, :, :]) ** 2, 0.0), axis=2)
                for ir, Rv in enumerate(r_grid):
                    S2 = np.exp(-rmax_unit / (Rv**2))
                    dDelta_t = np.transpose(S2[:, :, :-1] - S2[:, :, 1:], (1, 0, 2))
                    S0_c = (1.0 - S2[:, :, 0]).T[:, :, None]; Se_c = S2[:, :, -1].T[:, :, None]
                    for ic in range(Nc):
                        Q_sing = S0_c * Qex0_l[ic] + Se_c + np.matmul(dDelta_t, Qmid_l[ic])
                        Q_s_ujr = np.transpose(Q_sing, (2, 0, 1))
                        Q2_q = np.matmul(Q1q_l[ic], Q_s_ujr)[:, 0, :].T
                        Q2_gg = np.matmul(Q1g_l[ic], Q_s_ujr)[:, 0, :].T
                        Q2_g = (1.0 - f_gqq) * Q2_gg + f_gqq * cu_l[ic][1][None, :]
                        cq = np.clip(np.sum(Q2_q.reshape(Nrg, nx, 6) * V6_OVER_K[None, None, :], axis=2), 0.0, 1.0) @ ds['p_xj']
                        cg = np.clip(np.sum(Q2_g.reshape(Nrg, nx, 6) * V6_OVER_K[None, None, :], axis=2), 0.0, 1.0) @ ds['p_xj']
                        surv = ds['fq'] * cq + (1.0 - ds['fq']) * cg
                        pred = surv / ((np.sum(ds['w_t'] * surv) + ds['w_u'] * cu_l[ic][0]) / (np.sum(ds['w_t']) + ds['w_u']))
                        r = pred - y_obs
                        C3[ic, ir, ig] += float(r @ Cinv @ r)
    return C3


def summarize_2d(C2, c_grid, r_grid):
    c2_min = float(np.min(C2))
    idx = np.unravel_index(np.argmin(C2), C2.shape)
    W = np.exp(-0.5 * (C2 - c2_min))
    Z_rel = float(np.trapezoid(np.trapezoid(W, r_grid, axis=1), c_grid, axis=0))
    lnZ = -0.5 * c2_min + float(np.log(Z_rel / ((c_grid[-1] - c_grid[0]) * (r_grid[-1] - r_grid[0]))))
    p_r = np.trapezoid(W, c_grid, axis=0); p_r /= np.trapezoid(p_r, r_grid)
    cdf_r = np.zeros_like(r_grid); cdf_r[1:] = np.cumsum(0.5 * (p_r[:-1] + p_r[1:]) * np.diff(r_grid)); cdf_r /= cdf_r[-1]
    qs = np.interp([0.5, 0.15865, 0.84135, 0.025, 0.975], cdf_r, r_grid)
    return c2_min, (float(c_grid[idx[0]]), float(r_grid[idx[1]])), tuple(map(float, qs)), lnZ


def summarize_3d(C3, c_grid, r_grid, g_grid):
    c3_min = float(np.min(C3))
    W3 = np.exp(-0.5 * (C3 - c3_min))
    Z_rel = float(np.trapezoid(np.trapezoid(np.trapezoid(W3, g_grid, axis=2), r_grid, axis=1), c_grid, axis=0))
    lnZ = -0.5 * c3_min + float(np.log(Z_rel / ((c_grid[-1] - c_grid[0]) * (r_grid[-1] - r_grid[0]) * (g_grid[-1] - g_grid[0]))))
    p_g = np.trapezoid(np.trapezoid(W3, r_grid, axis=1), c_grid, axis=0); p_g /= np.trapezoid(p_g, g_grid)
    cdf_g = np.zeros_like(g_grid); cdf_g[1:] = np.cumsum(0.5 * (p_g[:-1] + p_g[1:]) * np.diff(g_grid)); cdf_g /= cdf_g[-1]
    qg = np.interp([0.5, 0.15865, 0.84135, 0.025, 0.975], cdf_g, g_grid)
    p_r = np.trapezoid(np.trapezoid(W3, g_grid, axis=2), c_grid, axis=0); p_r /= np.trapezoid(p_r, r_grid)
    cdf_r = np.zeros_like(r_grid); cdf_r[1:] = np.cumsum(0.5 * (p_r[:-1] + p_r[1:]) * np.diff(r_grid)); cdf_r /= cdf_r[-1]
    qr = np.interp([0.5, 0.15865, 0.84135, 0.025, 0.975], cdf_r, r_grid)
    prof_g = np.min(C3, axis=(0, 1))
    dc = [float(prof_g[np.argmin(np.abs(g_grid - gv))] - c3_min) for gv in [0.0, 1.0, 2.0]]
    return c3_min, tuple(map(float, qg)), tuple(map(float, qr)), lnZ, dc


# ==============================================================================
# MAIN EXECUTION
# ==============================================================================
def main():
    TRAJS_NOM = build_all_trajs(T_max=0.485, tau0=0.6, Tc=0.155, running_qhat=True, s_mode='trento')
    a2211, a2504, al, cms = load_embedded_datasets()
    ALL_236 = a2211 + a2504 + al + cms
    HEP_166 = a2211 + al + cms
    assert sum(len(d['y']) for d in ALL_236) == 236
    assert sum(len(d['y']) for d in HEP_166) == 166

    # --------------------------------------------------------------------------
    # SECTION 2: GEOMETRY & VACUUM BASELINE AUDITS
    # --------------------------------------------------------------------------
    print("\n" + "=" * 88)
    print("SECTION 2: OPTICAL GLAUBER GEOMETRY & PURE-pp VACUUM BASELINE AUDITS")
    print("=" * 88)
    atlas_taa_ref = {'0-10%': 23.21, '10-30%': 11.57, '30-50%': 3.92, '50-80%': 0.73}
    for cn, ref in atlas_taa_ref.items():
        c1, c2 = CENTS[cn]
        b1, b2 = np.interp(c1, CENT_GRID, B_GRID), np.interp(c2, CENT_GRID, B_GRID)
        bs = np.linspace(b1, b2, 60); ws = 2 * np.pi * bs * np.interp(bs, B_GRID, PINEL_GRID)
        t_aa = 0.1 * np.trapezoid(ws * np.interp(bs, B_GRID, TAA_GRID), bs) / np.trapezoid(ws, bs)
        tr = TRAJS_NOM[cn]
        print(f"  Glauber {cn:6s}: <T_AA> = {t_aa:5.2f} mb^-1 (ATLAS Table 1: {ref:5.2f}) | <L> = {tr['L_mean']:.2f} fm | <T> = {tr['T_mean']*1e3:.0f} MeV")
        if cn in ('0-10%', '10-30%'):
            assert abs(t_aa - ref) / ref < 0.03

    # Verify MLL+CMW+NP vacuum baseline vs ATLAS Table 2 pp (200-315 GeV) & PYTHIA8 fq (2509.08881 Fig. 3)
    ds232 = [d for d in a2211 if d['name'] == '2211_0-10%_232'][0]
    pp_obs = np.array(EMBEDDED_DATA['atlas_2211_T2_pp'][1])
    pp_obs_n = pp_obs / np.trapezoid(pp_obs, ds232['rgs'])
    pp_mod_n = ds232['pmix'] / np.trapezoid(ds232['pmix'], ds232['rgs'])
    corr_pp = float(np.corrcoef(pp_obs_n, pp_mod_n)[0, 1])
    fq_p8 = np.array(EMBEDDED_DATA['pythia8_2509_fq'])
    fq_mll = a2504[0]['fq']
    max_fq_diff_pert = float(np.max(np.abs(fq_mll[4:12] - fq_p8[4:12])))
    print(f"  Pure-pp Table 2 (200-315 GeV) shape correlation (MLL+CMW+NP vs ATLAS): r = {corr_pp:.4f}")
    print(f"  PYTHIA8 fq (2509.08881 Fig. 3) vs MLL+CMW+NP over dR in [0.076, 0.53]: max |diff| = {max_fq_diff_pert:.3f}")
    assert corr_pp > 0.99 and max_fq_diff_pert < 0.07

    # --------------------------------------------------------------------------
    # SECTION 3: QUANTITATIVE AUDIT OF 2509.08881 FIG. 2 HYBRID MODEL CURVES
    # --------------------------------------------------------------------------
    print("\n" + "=" * 88)
    print("SECTION 3: EXACT CHI2 AUDIT OF 2509.08881 FIG. 2 HYBRID MODEL CURVES (ATLAS 2504 0-10%)")
    print("=" * 88)
    cd0 = EMBEDDED_DATA['atlas_2504_RAA']['0-10%']
    y0 = np.array(cd0['y']); st0 = np.array(cd0['stat']); sy0 = np.array(cd0['sys']); dr0 = np.array(EMBEDDED_DATA['atlas_2504_dR'])
    C0_inv = build_cov_inv(st0, sy0, y0, cd0['taa_rel'], 0.010, 0.0)
    C5_inv = build_cov_inv(st0, sy0, y0, cd0['taa_rel'], 0.010, 0.5)
    mask_tr = (dr0 >= 0.07) & (dr0 <= 0.30)  # 6 transition bins
    hb_chi2 = {}
    for lbl in ['L_res=0', 'L_res=1/piT', 'L_res=2/piT', 'L_res=inf']:
        pts = np.array(EMBEDDED_DATA['hybrid_2509_fig2'][lbl])
        pred_h = pts[:, 1]; half_w = pts[:, 2]
        # Total variance including model band half-width in quadrature vs experimental only
        r = pred_h - y0
        c_all_0 = float(r @ C0_inv @ r)
        c_all_5 = float(r @ C5_inv @ r)
        c_tr_0 = float(np.sum((r[mask_tr] ** 2) / (st0[mask_tr] ** 2 + sy0[mask_tr] ** 2 + (y0[mask_tr] * np.hypot(cd0['taa_rel'], 0.010)) ** 2)))
        c_all_band = float(np.sum((r**2) / (st0**2 + sy0**2 + half_w**2 + (y0 * np.hypot(cd0['taa_rel'], 0.010)) ** 2)))
        hb_chi2[lbl] = (c_all_0, c_all_5, c_tr_0)
        print(f"  Hybrid {lbl:12s} | chi2(15, rho=0)={c_all_0:6.2f} | chi2(15, rho=0.5)={c_all_5:6.2f} | chi2(6 trans)={c_tr_0:5.2f} | incl. band={c_all_band:5.2f}")
    assert hb_chi2['L_res=1/piT'][0] < hb_chi2['L_res=0'][0] < hb_chi2['L_res=inf'][0]
    assert hb_chi2['L_res=2/piT'][2] < hb_chi2['L_res=0'][2]

    # --------------------------------------------------------------------------
    # SECTION 4 & 5: EXACT 2D & 3D BAYESIAN POSTERIORS + MODEL SELECTION TABLE
    # --------------------------------------------------------------------------
    print("\n" + "=" * 88)
    print("SECTION 4 & 5: EXACT 2D/3D BAYESIAN POSTERIORS & MODEL COMPARISON (236 pts & 166 HEPData pts)")
    print("=" * 88)
    c_grid = np.linspace(15.0, 27.0, 11)
    r_grid = np.linspace(0.05, 3.05, 25)
    g_grid = np.linspace(-1.5, 2.5, 17)

    results_3d = {}
    for lbl, ds_sub, pr in [
        ("ALL_236_PROMPT",  ALL_236, True),
        ("ALL_236_DELAYED", ALL_236, False),
        ("HEP_166_PROMPT",  HEP_166, True),
        ("HEP_166_DELAYED", HEP_166, False),
        ("A2504_70_PROMPT", a2504,   True),
        ("A2211_144_PROMPT", a2211,  True),
    ]:
        C3 = fast_grid_smooth_debye(ds_sub, TRAJS_NOM, c_grid, r_grid, g_grid, 'Cinv_5', 0.30, pr)
        ig0 = int(np.argmin(np.abs(g_grid - 0.0))); ig1 = int(np.argmin(np.abs(g_grid - 1.0)))
        c2_0, bp0, qr0, Z0 = summarize_2d(C3[:, :, ig0], c_grid, r_grid)
        c2_1, bp1, qr1, Z1 = summarize_2d(C3[:, :, ig1], c_grid, r_grid)
        c3_m, qg3, qr3, Z3, dc = summarize_3d(C3, c_grid, r_grid, g_grid)
        results_3d[lbl] = {'g1': (c2_1, bp1, qr1, Z1), 'g0': (c2_0, bp0, qr0, Z0), '3d': (c3_m, qg3, qr3, Z3, dc)}
        npts = sum(len(d['y']) for d in ds_sub)
        print(f"  [{lbl}]")
        print(f"    gamma=1 (1/piT) | c2={c2_1:5.1f}/{npts-2} ({c2_1/(npts-2):.2f}) | R_res={qr1[0]:.3f} 68%=[{qr1[1]:.3f},{qr1[2]:.3f}] 95%=[{qr1[3]:.3f},{qr1[4]:.3f}] | L(0.30)={qr1[0]*HBARC/(np.pi*T_REF):.3f} fm | lnZ={Z1:.2f}")
        print(f"    gamma=0 (const) | c2={c2_0:5.1f}/{npts-2} ({c2_0/(npts-2):.2f}) | R_res={qr0[0]:.3f} 68%=[{qr0[1]:.3f},{qr0[2]:.3f}] 95%=[{qr0[3]:.3f},{qr0[4]:.3f}] | L={qr0[0]*HBARC/(np.pi*T_REF):.3f} fm | lnZ={Z0:.2f} (dlnZ_1vs0={Z1-Z0:+.2f})")
        print(f"    free gamma (3D) | c2={c3_m:5.1f}/{npts-3} | gamma={qg3[0]:+.2f} 68%=[{qg3[1]:+.2f},{qg3[2]:+.2f}] 95%=[{qg3[3]:+.2f},{qg3[4]:+.2f}] | dc2(0,1,2)=({dc[0]:+.1f},{dc[1]:+.1f},{dc[2]:+.1f}) | lnZ={Z3:.2f}")

    # Reference 1D/2D models for complete Bayes-factor & AIC/BIC table
    def bayes_1d(ds_list, mode, cg, pr, extra=()):
        c2 = np.array([chi2_eval(ds_list, TRAJS_NOM, mode, [c] + list(extra), 'Cinv_5', 0.30, pr) for c in cg])
        cm = float(np.min(c2)); lw = -0.5 * (c2 - cm)
        lnZ = -0.5 * cm + float(np.log(np.trapezoid(np.exp(lw), cg) / (cg[-1] - cg[0])))
        return cm, float(cg[np.argmin(c2)]), lnZ

    print("\n  --- Full Model Selection Table (ALL 236 pts & HEPData-ONLY 166 pts, rho_sys=0.5) ---")
    for lbl, ds_sub, key_p, key_d in [
        ("ALL 236 pts", ALL_236, "ALL_236_PROMPT", "ALL_236_DELAYED"),
        ("HEP 166 pts", HEP_166, "HEP_166_PROMPT", "HEP_166_DELAYED"),
    ]:
        npts = sum(len(d['y']) for d in ds_sub)
        c_coh, p_coh, Z_coh = bayes_1d(ds_sub, 'coh', np.linspace(20, 48, 25), True)
        c_inc_d, p_inc_d, Z_inc_d = bayes_1d(ds_sub, 'inc', np.linspace(12, 26, 25), False)
        c_inc_p, p_inc_p, Z_inc_p = bayes_1d(ds_sub, 'inc', np.linspace(10, 24, 25), True)
        c_bd_d, p_bd_d, Z_bd_d = bayes_1d(ds_sub, 'bdmps', np.linspace(16, 30, 20), False, (1.0,))
        c_bd_p, p_bd_p, Z_bd_p = bayes_1d(ds_sub, 'bdmps', np.linspace(16, 30, 20), True, (1.0,))
        # Fixed Q_med (2D grid: c in [15, 27], Q_med in [1, 25] GeV)
        q_grid = np.linspace(2.0, 22.0, 15)
        C2_q = np.array([[chi2_eval(ds_sub, TRAJS_NOM, 'qmed', [c, q], 'Cinv_5', 0.30, False) for q in q_grid] for c in np.linspace(16, 26, 9)])
        c_qm, bp_qm, _, Z_qm = summarize_2d(C2_q, np.linspace(16, 26, 9), q_grid)
        cms_qm = chi2_eval(cms, TRAJS_NOM, 'qmed', [bp_qm[0], bp_qm[1]], 'Cinv_5', 0.30, False)
        bp_sd1p = results_3d[key_p]['g1'][1]
        cms_sd1p = chi2_eval(cms, TRAJS_NOM, 'smooth_debye', [bp_sd1p[0], bp_sd1p[1], 1.0], 'Cinv_5', 0.30, True)
        cms_coh = chi2_eval(cms, TRAJS_NOM, 'coh', [p_coh], 'Cinv_5', 0.30, True)
        Z_ref = results_3d[key_p]['g1'][3]
        c_ref = results_3d[key_p]['g1'][0]
        print(f"  [{lbl}] (ref = SmoothDebye prompt g=1: c2={c_ref:.1f}, lnZ={Z_ref:.2f})")
        rows = [
            ("Coh (L_res = inf)",          1, c_coh,   Z_coh,   f"c_q={p_coh:.2f}, CMS={cms_coh:.1f}/8"),
            ("Inc (L_res = 0, prompt)",    1, c_inc_p, Z_inc_p, f"c_q={p_inc_p:.2f}"),
            ("Inc (L_res = 0, delayed)",   1, c_inc_d, Z_inc_d, f"c_q={p_inc_d:.2f}"),
            ("BDMPS-Z (xi=1, delayed)",    1, c_bd_d,  Z_bd_d,  f"c_q={p_bd_d:.2f}"),
            ("BDMPS-Z (xi=1, prompt)",     1, c_bd_p,  Z_bd_p,  f"c_q={p_bd_p:.2f}"),
            ("SmoothDebye (prompt, g=1)",  2, c_ref,   Z_ref,   f"R={results_3d[key_p]['g1'][2][0]:.3f}, CMS={cms_sd1p:.1f}/8"),
            ("SmoothDebye (prompt, g=0)",  2, results_3d[key_p]['g0'][0], results_3d[key_p]['g0'][3], f"R={results_3d[key_p]['g0'][2][0]:.3f}"),
            ("SmoothDebye (delayed, g=1)", 2, results_3d[key_d]['g1'][0], results_3d[key_d]['g1'][3], f"R={results_3d[key_d]['g1'][2][0]:.3f}"),
            ("SmoothDebye (delayed, g=0)", 2, results_3d[key_d]['g0'][0], results_3d[key_d]['g0'][3], f"R={results_3d[key_d]['g0'][2][0]:.3f}"),
            ("Fixed Q_med (smooth)",       2, c_qm,    Z_qm,    f"Q_med={bp_qm[1]:.1f}GeV, CMS={cms_qm:.1f}/8"),
        ]
        for nm, k_par, c2v, zv, note in rows:
            dAIC = (c2v + 2 * k_par) - (c_ref + 4)
            dBIC = (c2v + k_par * np.log(npts)) - (c_ref + 2 * np.log(npts))
            print(f"    {nm:28s} | k={k_par} | c2/dof={c2v:6.1f}/{npts-k_par:3d} ({c2v/(npts-k_par):.2f}) | dAIC={dAIC:+7.1f} | dBIC={dBIC:+7.1f} | dlnZ={zv-Z_ref:+7.1f} | {note}")
        if lbl == "ALL 236 pts":
            assert Z_ref - Z_coh > 400.0
            assert Z_ref - Z_inc_d > 60.0
            assert Z_ref - Z_inc_p > 700.0
            assert cms_qm > cms_sd1p + 8.0
        else:
            assert Z_ref - Z_coh > 200.0
            assert Z_ref - Z_inc_p > 400.0

    # Kernel B (Strong-Coupling Holographic Chesler-Rajagopal) benchmark on ALL 236 pts
    print("\n  --- Kernel B: Strong-Coupling Holographic Chesler-Rajagopal Cross-Check (ALL 236 pts, rho_sys=0.5) ---")
    TRAJS_CONF = build_all_trajs(running_qhat=False)
    def _chi2_h(mode, p, pr=True):
        tot = 0.0
        for ds in ALL_236:
            r = predict_holo(ds, TRAJS_CONF, mode, p, prompt_rp=pr) - ds['y']
            tot += float(r @ ds['Cinv_5'] @ r)
        return tot
    holo_res = {}
    for mname, mode, p0, bnds in [
        ("Holo Coh (L_res=inf)",   'coh',   [0.65],           [(0.2, 1.2)]),
        ("Holo Inc (L_res=0, del)",'inc',   [0.55],           [(0.2, 1.2)]),
        ("Holo Debye (g=1, prm)",  'debye', [0.55, 1.2, 1.0], [(0.2, 1.2), (0.1, 5.0), (1.0, 1.0)]),
        ("Holo Const-L (g=0, prm)",'debye', [0.55, 1.4, 0.0], [(0.2, 1.2), (0.1, 5.0), (0.0, 0.0)]),
    ]:
        pr_h = ('del' not in mname)
        fi = [i for i, (lo, hi) in enumerate(bnds) if hi > lo]
        res = minimize(lambda x: _chi2_h(mode, [x[fi.index(i)] if i in fi else p0[i] for i in range(len(p0))], pr_h),
                       [p0[i] for i in fi], method='Nelder-Mead', bounds=[bnds[i] for i in fi], options={'xatol': 2.5e-2, 'fatol': 0.5, 'maxiter': 32})
        pb = [float(res.x[fi.index(i)]) if i in fi else p0[i] for i in range(len(p0))]
        holo_res[mname] = (res.fun, pb)
        print(f"    {mname:26s} | p={np.round(pb, 3)!s:18s} | c2/dof={res.fun:6.1f}/{236-len(fi)} ({res.fun/(236-len(fi)):.2f})")
    assert holo_res["Holo Debye (g=1, prm)"][0] < holo_res["Holo Inc (L_res=0, del)"][0] - 200.0
    assert holo_res["Holo Debye (g=1, prm)"][0] < holo_res["Holo Coh (L_res=inf)"][0] - 800.0

    # --------------------------------------------------------------------------
    # SECTION 6: EXACT 4-STAGE SELECTION-BIAS DECOMPOSITION
    # --------------------------------------------------------------------------
    print("\n" + "=" * 88)
    print("SECTION 6: EXACT 4-STAGE SELECTION-BIAS DECOMPOSITION ACROSS ALL FOUR LHC EXPERIMENTS")
    print("=" * 88)
    bp_nom = results_3d['ALL_236_PROMPT']['g1'][1]
    p_nom = [bp_nom[0], bp_nom[1], 1.0]
    decomp_shares = {}
    for name, ds_obj in [
        ("ATLAS 2211 0-10% (233 GeV)", [d for d in a2211 if d['name'] == '2211_0-10%_232'][0]),
        ("ATLAS 2504 0-10% (221 GeV)", [d for d in a2504 if d['name'] == '2504_0-10%'][0]),
        ("ALICE 2107 0-10% (95 GeV)",  al[0]),
        ("CMS 2405 g+jet xJ>0.4",      cms[0]),
        ("CMS 2405 g+jet xJ>0.8",      cms[1]),
    ]:
        N = len(ds_obj['rgs']); fq_flat = np.full(N, ds_obj['fq_inc'])
        W_flat = (
            laguerre_weights_mat(np.full(N, ds_obj['n_inc'] - (1 - ds_obj['fq_inc']) * 1.05)),
            laguerre_weights_mat(np.full(N, ds_obj['n_inc'] + ds_obj['fq_inc'] * 1.05)),
        ) if ds_obj['kind'] != 'cms' else None
        s0 = predict_bdmps(ds_obj, TRAJS_NOM, 'coh', p_nom, prompt_rp=True, override_fq=fq_flat, override_W=W_flat)
        s1 = predict_bdmps(ds_obj, TRAJS_NOM, 'coh', p_nom, prompt_rp=True, override_fq=fq_flat, override_W=None)
        s2 = predict_bdmps(ds_obj, TRAJS_NOM, 'coh', p_nom, prompt_rp=True, override_fq=None, override_W=None)
        s3 = predict_bdmps(ds_obj, TRAJS_NOM, 'smooth_debye', p_nom, prompt_rp=True)
        i0, i1 = (0, -1) if ds_obj['kind'] in ('alice', 'cms') else (1, 10)
        d_obs = ds_obj['y'][i0] - ds_obj['y'][i1]; d_tot = s3[i0] - s3[i1]
        sh_sl = 100.0 * ((s1[i0] - s1[i1]) - (s0[i0] - s0[i1])) / d_tot
        sh_fl = 100.0 * ((s2[i0] - s2[i1]) - (s1[i0] - s1[i1])) / d_tot
        sh_dc = 100.0 * ((s3[i0] - s3[i1]) - (s2[i0] - s2[i1])) / d_tot
        decomp_shares[name] = (sh_sl, sh_fl, sh_dc)
        print(f"  {name:27s} | obs={d_obs:+.3f} mod={d_tot:+.3f} | slope={sh_sl:5.1f}%, q/g={sh_fl:5.1f}%, decoh={sh_dc:5.1f}% | coh=[{s2[i0]:.2f}->{s2[i1]:.2f}] full=[{s3[i0]:.2f}->{s3[i1]:.2f}]")
        assert abs((sh_sl + sh_fl + sh_dc) - 100.0) < 1e-6
    assert decomp_shares["CMS 2405 g+jet xJ>0.8"][2] > 55.0

    # --------------------------------------------------------------------------
    # SECTION 7: COMPLETE 20-VARIANT SYSTEMATIC & ROBUSTNESS MATRIX (gamma=1)
    # --------------------------------------------------------------------------
    print("\n" + "=" * 88)
    print("SECTION 7: 20-VARIANT SYSTEMATIC & LEAVE-ONE-EXPERIMENT-OUT MATRIX (gamma=1)")
    print("=" * 88)
    _, a2504_p8, _, _ = load_embedded_datasets(use_pythia8_2504=True)
    _, a2504_fl, _, _ = load_embedded_datasets(stat_floor_2504=0.012)
    g1_arr = np.array([1.0])
    sys_list = [
        ("Nominal (ALL 236, SmoothDebye PROMPT, run, rho=0.5)", TRAJS_NOM, ALL_236, 'Cinv_5', 0.30, True,  c_grid),
        ("Delayed r_perp = theta*max(t-t_f, 0)",                TRAJS_NOM, ALL_236, 'Cinv_5', 0.30, False, c_grid),
        ("HEPData-ONLY (166 pts, NO 2504.04805)",               TRAJS_NOM, HEP_166, 'Cinv_5', 0.30, True,  c_grid),
        ("ATLAS 2504.04805 ONLY (70 pts)",                      TRAJS_NOM, a2504,   'Cinv_5', 0.30, True,  c_grid),
        ("ATLAS 2211.11470 ONLY (144 pts)",                     TRAJS_NOM, a2211,   'Cinv_5', 0.30, True,  c_grid),
        ("Leave-out ATLAS 2211 (2504+ALICE+CMS, 92 pts)",       TRAJS_NOM, a2504 + al + cms, 'Cinv_5', 0.30, True, c_grid),
        ("Uncorrelated sys (rho_sys = 0.0)",                    TRAJS_NOM, ALL_236, 'Cinv_0', 0.30, True,  c_grid),
        ("High correlated sys (rho_sys = 0.75)",                TRAJS_NOM, ALL_236, 'Cinv_75',0.30, True,  c_grid),
        ("Conformal medium (qhat/T^3 = const)",                 TRAJS_CONF, ALL_236, 'Cinv_5', 0.30, True, np.linspace(21, 33, 11)),
        ("Wounded-nucleon entropy (n_part)",                    build_all_trajs(s_mode='npart'), ALL_236, 'Cinv_5', 0.30, True, c_grid),
        ("Lower T_max = 0.450 GeV",                             build_all_trajs(T_max=0.450),    ALL_236, 'Cinv_5', 0.30, True, np.linspace(18, 32, 11)),
        ("Higher T_max = 0.520 GeV",                            build_all_trajs(T_max=0.520),    ALL_236, 'Cinv_5', 0.30, True, np.linspace(12, 24, 11)),
        ("Lower T_c = 0.145 GeV",                               build_all_trajs(Tc=0.145),       ALL_236, 'Cinv_5', 0.30, True, c_grid),
        ("Higher T_c = 0.170 GeV",                              build_all_trajs(Tc=0.170),       ALL_236, 'Cinv_5', 0.30, True, c_grid),
        ("Earlier thermalization tau0 = 0.4 fm",                build_all_trajs(tau0=0.4),       ALL_236, 'Cinv_5', 0.30, True, np.linspace(17, 30, 11)),
        ("Later thermalization tau0 = 0.8 fm",                  build_all_trajs(tau0=0.8),       ALL_236, 'Cinv_5', 0.30, True, np.linspace(13, 25, 11)),
        ("Lower alpha_s^med = 0.24",                            TRAJS_NOM, ALL_236, 'Cinv_5', 0.24, True,  np.linspace(26, 44, 11)),
        ("Higher alpha_s^med = 0.36",                           TRAJS_NOM, ALL_236, 'Cinv_5', 0.36, True,  np.linspace(10, 20, 11)),
        ("PYTHIA8 fq (2509.08881 Fig. 3) on 2504",              TRAJS_NOM, a2211 + a2504_p8 + al + cms, 'Cinv_5', 0.30, True, c_grid),
        ("2504 stat-floor sensitivity (0.012)",                 TRAJS_NOM, a2211 + a2504_fl + al + cms, 'Cinv_5', 0.30, True, c_grid),
    ]
    R_meds = []
    for sname, tr_s, ds_s, ck, am, pr, cg in sys_list:
        C3s = fast_grid_smooth_debye(ds_s, tr_s, cg, r_grid, g1_arr, ck, am, pr)
        c2m, bp, qr, _ = summarize_2d(C3s[:, :, 0], cg, r_grid)
        dof = sum(len(d['y']) for d in ds_s) - 2
        R_meds.append(qr[0])
        print(f"  {sname:54s} | R={qr[0]:.3f}[{qr[1]:.3f},{qr[2]:.3f}] | L(0.30)={qr[0]*HBARC/(np.pi*T_REF):.3f} fm | c2={c2m:5.1f}/{dof} ({c2m/dof:.2f})")
    R_lo_env, R_hi_env = min(R_meds), max(R_meds)
    print(f"  --> 20-variant BDMPS-Z systematic envelope: R_res in [{R_lo_env:.3f}, {R_hi_env:.3f}] -> L_res(0.30 GeV) in [{R_lo_env*HBARC/(np.pi*T_REF):.3f}, {R_hi_env*HBARC/(np.pi*T_REF):.3f}] fm")
    assert 0.90 < R_lo_env < 1.15 and 1.50 < R_hi_env < 1.80

    # --------------------------------------------------------------------------
    # SECTION 8: DERIVED PHYSICAL SCALES L_res(T) [fm] & theta_res(pT, cent) [rad]
    # --------------------------------------------------------------------------
    print("\n" + "=" * 88)
    print("SECTION 8: DERIVED PHYSICAL BOUNDS L_res(T) [fm] & CRITICAL ANGLE theta_res(pT, cent) [rad]")
    print("=" * 88)
    R_nom = results_3d['ALL_236_PROMPT']['g1'][2][0]
    R_holo = holo_res['Holo Debye (g=1, prm)'][1][1]
    R_ck_lo, R_ck_hi = min(R_lo_env, R_holo), max(R_hi_env, R_holo)
    print(f"  Using nominal R_res = {R_nom:.3f} (20-variant BDMPS-Z sys envelope [{R_lo_env:.3f}, {R_hi_env:.3f}], incl. Holographic R={R_holo:.3f} -> [{R_ck_lo:.3f}, {R_ck_hi:.3f}]):")
    print("  T [GeV] | L_res(nom) [fm] | BDMPS-Z env [fm] | 1-loop QCD lambda_D [fm] | ratio L_res/lambda_D")
    for T in [0.18, 0.22, 0.26, 0.30, 0.35, 0.40, 0.485]:
        Lc = R_nom * HBARC / (np.pi * T)
        Llo = R_lo_env * HBARC / (np.pi * T); Lhi = R_hi_env * HBARC / (np.pi * T)
        gT = np.sqrt(4.0 * np.pi * alpha_s_thermal(T))
        lamD = HBARC / (gT * T * np.sqrt(1.5))
        print(f"   {T:.3f}  |     {Lc:.3f} fm    |  [{Llo:.3f}, {Lhi:.3f}] fm |         {lamD:.3f} fm         |        {Lc/lamD:.2f}")

    print("\n  Closed-form critical resolution angle theta_res(pT, cent) [rad] (z_eff=0.33, comparing formation floor theta_f):")
    for cn in ['0-10%', '10-30%', '30-50%', '50-80%']:
        tr = TRAJS_NOM[cn]; Lm = tr['L_mean']; Tm = tr['T_mean']
        Lr = R_nom * HBARC / (np.pi * Tm)
        cols = []
        for pT in [15.0, 30.0, 95.0, 174.0, 225.0, 364.0, 500.0]:
            tfc = 2.0 * HBARC / (0.33 * 0.67 * pT * Lm)
            th_r = 0.5 * (Lr / Lm) + np.sqrt((0.5 * Lr / Lm) ** 2 + tfc)
            cols.append(f"{pT:3.0f}G:{th_r:.3f}(tf:{np.sqrt(tfc):.3f})")
        print(f"  {cn:6s} (<L>={Lm:.2f}fm,<T>={Tm*1e3:.0f}MeV): " + " | ".join(cols))

    elapsed = time.time() - T0_WALL
    print("\n" + "=" * 88)
    print(f"ALL ASSERTIONS PASSED. Verification completed cleanly in {elapsed:.1f} s (exit 0).")
    print("=" * 88)


if __name__ == '__main__':
    main()
