#!/usr/bin/env python3
"""
Standalone verification script for Physics Commons PC-000193 (Revision 1):
  "The origin of the EMC effect in nuclei"

Zero external file dependencies, zero network access, Python 3 stdlib + numpy + scipy only.
Reproduces every numerical result, table, primal-dual certificate, unconstrained y in [0, A]
solution, conditional Var(y) threshold curve, per-target p-value table, nuclear-structure
Var(y) justification, GMK identity, LF vs. instant-form budget comparison, AV18 vs. chiEFT
numerical check, and out-of-sample validation in SOLUTION.md and CHANGES.md.
"""
import json, time
import numpy as np
from scipy.optimize import minimize, minimize_scalar, linprog, brentq
from scipy.stats import chi2 as chi2_dist, norm as norm_dist

t_start = time.time()

# Physical constants (PDG / CODATA)
M_N = 0.93891897        # Isospin-averaged nucleon mass [GeV]
M_N_MeV = 938.91897     # [MeV]
HBARC = 0.1973269804    # [GeV * fm]

# ==============================================================================
# EMBEDDED OFFICIAL PUBLISHED DATASETS (Zero network / zero external files)
# 1. JLab E03-103 + SLAC E139 (Arrington et al., PRC 104, 065203 (2021),
#    EMC_Supplemental_Updated.xlsx, Nov 20, 2023): 14 datasets, 198 clean DIS
#    points (0.20 <= x <= 0.85, W^2 >= 3.0 GeV^2). Audited: 0 mismatches vs xlsx.
#    Columns: [x, xi, Q2, W2, R, TotalError, Sys_xcorr]
# 2. ANL ab initio QMC nucleon momentum distributions (Wiringa et al.,
#    AV18+UX/UIX & Norfolk NV2-Ia; https://www.phy.anl.gov/theory/research/momenta/).
# ==============================================================================
EMBEDDED_DATA = json.loads(r'''{"dis":{"SLAC-4":{"exp":"SLAC","A":4,"Z":2,"norm":0.022,"pts":[[0.22,0.216,2.0,7.971,1.006,0.021,0.0],[0.22,0.218,5.0,18.608,0.987,0.021,0.0],[0.3,0.289,2.0,5.547,1.018,0.02,0.0],[0.3,0.295,5.0,12.547,0.987,0.021,0.0],[0.4,0.375,2.0,3.88,0.979,0.02,0.0],[0.4,0.389,5.0,8.38,0.982,0.019,0.0],[0.4,0.395,10.0,15.88,0.958,0.021,0.0],[0.5,0.48,5.0,5.88,0.962,0.02,0.0],[0.5,0.48,5.0,5.88,0.947,0.018,0.0],[0.5,0.489,10.0,10.88,0.947,0.024,0.0],[0.6,0.566,5.0,4.214,0.942,0.016,0.0],[0.6,0.582,10.0,7.547,0.938,0.02,0.0],[0.6,0.588,15.0,10.88,0.933,0.023,0.0],[0.7,0.648,5.0,3.023,0.919,0.018,0.0],[0.7,0.672,10.0,5.166,0.948,0.026,0.0],[0.8,0.759,10.0,3.38,0.95,0.024,0.0]]},"SLAC-9":{"exp":"SLAC","A":9,"Z":4,"norm":0.012,"pts":[[0.22,0.216,2.0,7.971,1.006,0.014,0.0],[0.22,0.218,5.0,18.608,1.005,0.015,0.0],[0.3,0.289,2.0,5.547,1.014,0.014,0.0],[0.3,0.295,5.0,12.547,0.999,0.015,0.0],[0.4,0.375,2.0,3.88,0.965,0.014,0.0],[0.4,0.389,5.0,8.38,0.981,0.01,0.0],[0.4,0.395,10.0,15.88,0.968,0.013,0.0],[0.5,0.48,5.0,5.88,0.968,0.01,0.0],[0.5,0.489,10.0,10.88,0.952,0.018,0.0],[0.6,0.566,5.0,4.214,0.947,0.01,0.0],[0.6,0.582,10.0,7.547,0.929,0.013,0.0],[0.6,0.588,15.0,10.88,0.91,0.015,0.0],[0.7,0.648,5.0,3.023,0.915,0.01,0.0],[0.7,0.672,10.0,5.166,0.94,0.018,0.0],[0.8,0.759,10.0,3.38,0.968,0.018,0.0]]},"SLAC-12":{"exp":"SLAC","A":12,"Z":6,"norm":0.012,"pts":[[0.22,0.218,5.0,18.608,1.0,0.013,0.0],[0.3,0.295,5.0,12.547,1.01,0.015,0.0],[0.4,0.389,5.0,8.38,0.978,0.009,0.0],[0.5,0.48,5.0,5.88,0.946,0.01,0.0],[0.6,0.566,5.0,4.214,0.912,0.008,0.0],[0.6,0.582,10.0,7.547,0.902,0.013,0.0],[0.7,0.648,5.0,3.023,0.891,0.008,0.0]]},"SLAC-27":{"exp":"SLAC","A":27,"Z":13,"norm":0.007,"pts":[[0.22,0.216,2.0,7.971,1.011,0.014,0.0],[0.22,0.218,5.0,18.608,1.008,0.012,0.0],[0.3,0.289,2.0,5.547,1.007,0.014,0.0],[0.3,0.295,5.0,12.547,1.006,0.015,0.0],[0.4,0.375,2.0,3.88,0.973,0.014,0.0],[0.4,0.389,5.0,8.38,0.98,0.009,0.0],[0.4,0.395,10.0,15.88,0.97,0.013,0.0],[0.5,0.48,5.0,5.88,0.934,0.01,0.0],[0.5,0.489,10.0,10.88,0.945,0.018,0.0],[0.6,0.566,5.0,4.214,0.91,0.007,0.0],[0.6,0.582,10.0,7.547,0.896,0.013,0.0],[0.6,0.588,15.0,10.88,0.927,0.016,0.0],[0.7,0.648,5.0,3.023,0.891,0.008,0.0],[0.7,0.672,10.0,5.166,0.898,0.017,0.0],[0.8,0.759,10.0,3.38,0.984,0.018,0.0]]},"SLAC-40":{"exp":"SLAC","A":40,"Z":20,"norm":0.009,"pts":[[0.22,0.218,5.0,18.608,1.014,0.016,0.0],[0.3,0.295,5.0,12.547,1.025,0.015,0.0],[0.4,0.389,5.0,8.38,0.977,0.011,0.0],[0.5,0.48,5.0,5.88,0.94,0.01,0.0],[0.6,0.566,5.0,4.214,0.91,0.009,0.0],[0.6,0.582,10.0,7.547,0.899,0.013,0.0],[0.7,0.648,5.0,3.023,0.89,0.01,0.0]]},"SLAC-56":{"exp":"SLAC","A":56,"Z":26,"norm":0.01,"pts":[[0.22,0.216,2.0,7.971,1.018,0.014,0.0],[0.22,0.218,5.0,18.608,1.017,0.013,0.0],[0.3,0.289,2.0,5.547,1.005,0.013,0.0],[0.3,0.295,5.0,12.547,0.989,0.015,0.0],[0.3,0.295,5.0,12.547,1.013,0.014,0.0],[0.3,0.298,10.0,24.214,0.949,0.021,0.0],[0.4,0.375,2.0,3.88,0.953,0.013,0.0],[0.4,0.389,5.0,8.38,0.976,0.009,0.0],[0.4,0.395,10.0,15.88,0.943,0.012,0.0],[0.5,0.48,5.0,5.88,0.92,0.012,0.0],[0.5,0.48,5.0,5.88,0.929,0.009,0.0],[0.5,0.489,10.0,10.88,0.9,0.016,0.0],[0.6,0.566,5.0,4.214,0.891,0.007,0.0],[0.6,0.582,10.0,7.547,0.864,0.011,0.0],[0.6,0.588,15.0,10.88,0.879,0.013,0.0],[0.7,0.648,5.0,3.023,0.867,0.014,0.0],[0.7,0.648,5.0,3.023,0.859,0.008,0.0],[0.7,0.672,10.0,5.166,0.88,0.016,0.0],[0.8,0.759,10.0,3.38,0.968,0.017,0.0]]},"SLAC-108":{"exp":"SLAC","A":108,"Z":47,"norm":0.011,"pts":[[0.22,0.218,5.0,18.608,1.01,0.017,0.0],[0.3,0.295,5.0,12.547,1.023,0.016,0.0],[0.4,0.389,5.0,8.38,0.989,0.012,0.0],[0.5,0.48,5.0,5.88,0.927,0.011,0.0],[0.6,0.566,5.0,4.214,0.893,0.01,0.0],[0.6,0.582,10.0,7.547,0.876,0.014,0.0],[0.7,0.648,5.0,3.023,0.859,0.01,0.0]]},"SLAC-197":{"exp":"SLAC","A":197,"Z":79,"norm":0.014,"pts":[[0.22,0.216,2.0,7.971,1.005,0.017,0.0],[0.22,0.218,5.0,18.608,1.004,0.014,0.0],[0.3,0.289,2.0,5.547,0.99,0.016,0.0],[0.3,0.295,5.0,12.547,1.022,0.017,0.0],[0.4,0.375,2.0,3.88,0.966,0.016,0.0],[0.4,0.389,5.0,8.38,0.954,0.01,0.0],[0.4,0.395,10.0,15.88,0.955,0.015,0.0],[0.5,0.48,5.0,5.88,0.936,0.016,0.0],[0.5,0.48,5.0,5.88,0.935,0.011,0.0],[0.5,0.489,10.0,10.88,0.876,0.021,0.0],[0.6,0.566,5.0,4.214,0.874,0.009,0.0],[0.6,0.582,10.0,7.547,0.855,0.014,0.0],[0.6,0.588,15.0,10.88,0.882,0.019,0.0],[0.7,0.648,5.0,3.023,0.852,0.009,0.0],[0.7,0.672,10.0,5.166,0.862,0.021,0.0],[0.8,0.759,10.0,3.38,0.94,0.023,0.0]]},"XEM-3":{"exp":"XEM","A":3,"Z":2,"norm":0.0184,"pts":[[0.325,0.3151,2.868,6.837,0.9789,0.0115,0.0003],[0.35,0.3384,3.046,6.537,0.975,0.0113,0.0003],[0.375,0.3616,3.218,6.244,0.9765,0.0113,0.0003],[0.4,0.3846,3.386,5.959,0.9643,0.0107,0.0002],[0.425,0.4075,3.549,5.682,0.968,0.0114,0.0002],[0.45,0.4302,3.708,5.413,0.966,0.0112,0.0002],[0.475,0.4528,3.863,5.15,0.9636,0.0108,0.0001],[0.5,0.4752,4.014,4.894,0.9572,0.0114,0.0001],[0.525,0.4975,4.161,4.645,0.9534,0.0111,0.0001],[0.55,0.5196,4.304,4.402,0.9574,0.0118,0.0001],[0.575,0.5416,4.444,4.165,0.9592,0.0113,0.0],[0.6,0.5634,4.58,3.934,0.9577,0.0109,0.0],[0.625,0.585,4.714,3.708,0.9411,0.0117,0.0],[0.65,0.6065,4.843,3.488,0.9541,0.0114,0.0],[0.675,0.6279,4.97,3.273,0.9488,0.0116,0.0],[0.7,0.649,5.094,3.063,0.9398,0.0124,0.0]]},"XEM-4":{"exp":"XEM","A":4,"Z":2,"norm":0.015,"pts":[[0.325,0.3151,2.868,6.837,1.005,0.0105,0.0049],[0.35,0.3384,3.046,6.537,0.9951,0.0105,0.0044],[0.375,0.3616,3.218,6.244,0.9958,0.0107,0.004],[0.4,0.3846,3.386,5.959,0.9753,0.0102,0.0034],[0.425,0.4075,3.549,5.682,0.9706,0.011,0.003],[0.45,0.4302,3.708,5.413,0.9705,0.011,0.0026],[0.475,0.4528,3.863,5.15,0.9668,0.0106,0.0021],[0.5,0.4752,4.014,4.894,0.9683,0.0115,0.0017],[0.525,0.4975,4.161,4.645,0.9599,0.0112,0.0013],[0.55,0.5196,4.304,4.402,0.9535,0.0117,0.0008],[0.575,0.5416,4.444,4.165,0.954,0.0112,0.0004],[0.6,0.5634,4.58,3.934,0.949,0.0108,0.0],[0.625,0.585,4.714,3.708,0.9349,0.0116,0.0],[0.65,0.6065,4.843,3.488,0.9395,0.0112,0.0],[0.675,0.6279,4.97,3.273,0.9317,0.0113,0.0],[0.7,0.649,5.094,3.063,0.9236,0.0121,0.0]]},"XEM-9":{"exp":"XEM","A":9,"Z":4,"norm":0.017,"pts":[[0.325,0.3151,2.868,6.837,1.021,0.0126,0.0045],[0.35,0.3384,3.046,6.537,1.013,0.0125,0.0041],[0.375,0.3616,3.218,6.244,1.01,0.0125,0.0036],[0.4,0.3846,3.386,5.959,0.9946,0.012,0.0032],[0.425,0.4075,3.549,5.682,0.9879,0.0124,0.0028],[0.45,0.4302,3.708,5.413,0.9799,0.0122,0.0024],[0.475,0.4528,3.863,5.15,0.9717,0.0118,0.0019],[0.5,0.4752,4.014,4.894,0.9695,0.0123,0.0016],[0.525,0.4975,4.161,4.645,0.9551,0.0119,0.0011],[0.55,0.5196,4.304,4.402,0.9537,0.0123,0.0008],[0.575,0.5416,4.444,4.165,0.9479,0.0118,0.0004],[0.6,0.5634,4.58,3.934,0.9414,0.0115,0.0],[0.625,0.585,4.714,3.708,0.9475,0.0123,0.0],[0.65,0.6065,4.843,3.488,0.9352,0.0117,0.0],[0.675,0.6279,4.97,3.273,0.9297,0.0117,0.0],[0.7,0.649,5.094,3.063,0.9217,0.0123,0.0]]},"XEM-12":{"exp":"XEM","A":12,"Z":6,"norm":0.016,"pts":[[0.325,0.3151,2.868,6.837,1.007,0.0112,0.0062],[0.35,0.3384,3.046,6.537,1.004,0.0111,0.0056],[0.375,0.3616,3.218,6.244,0.9979,0.011,0.005],[0.4,0.3846,3.386,5.959,0.9816,0.0107,0.0044],[0.425,0.4075,3.549,5.682,0.9765,0.0113,0.0038],[0.45,0.4302,3.708,5.413,0.971,0.0112,0.0033],[0.475,0.4528,3.863,5.15,0.9584,0.011,0.0027],[0.5,0.4752,4.014,4.894,0.9528,0.0115,0.0021],[0.525,0.4975,4.161,4.645,0.9462,0.0113,0.0016],[0.55,0.5196,4.304,4.402,0.9381,0.0116,0.001],[0.575,0.5416,4.444,4.165,0.9373,0.0113,0.0005],[0.6,0.5634,4.58,3.934,0.9268,0.011,0.0],[0.625,0.585,4.714,3.708,0.9276,0.0119,0.0],[0.65,0.6065,4.843,3.488,0.9194,0.0114,0.0],[0.675,0.6279,4.97,3.273,0.9165,0.0115,0.0],[0.7,0.649,5.094,3.063,0.9106,0.0122,0.0]]},"XEM-64":{"exp":"XEM","A":64,"Z":29,"norm":0.0182,"pts":[[0.325,0.3151,2.868,6.837,1.028,0.0146,0.0087],[0.35,0.3384,3.046,6.537,1.014,0.0141,0.0078],[0.375,0.3616,3.218,6.244,1.015,0.014,0.0071],[0.4,0.3846,3.386,5.959,0.9878,0.0133,0.0061],[0.425,0.4075,3.549,5.682,0.9889,0.0137,0.0053],[0.45,0.4302,3.708,5.413,0.9709,0.0133,0.0045],[0.475,0.4528,3.863,5.15,0.9641,0.0129,0.0037],[0.5,0.4752,4.014,4.894,0.9572,0.0134,0.003],[0.525,0.4975,4.161,4.645,0.951,0.0132,0.0022],[0.55,0.5196,4.304,4.402,0.9441,0.0135,0.0015],[0.575,0.5416,4.444,4.165,0.9207,0.0127,0.0007],[0.6,0.5634,4.58,3.934,0.9229,0.0124,0.0],[0.625,0.585,4.714,3.708,0.9093,0.0129,0.0],[0.65,0.6065,4.843,3.488,0.902,0.0123,0.0],[0.675,0.6279,4.97,3.273,0.896,0.0122,0.0],[0.7,0.649,5.094,3.063,0.8798,0.0127,0.0]]},"XEM-197":{"exp":"XEM","A":197,"Z":79,"norm":0.0202,"pts":[[0.325,0.3151,2.868,6.837,1.025,0.0161,0.0158],[0.35,0.3384,3.046,6.537,1.005,0.0154,0.0141],[0.375,0.3616,3.218,6.244,0.9937,0.0152,0.0126],[0.4,0.3846,3.386,5.959,0.9818,0.0146,0.011],[0.425,0.4075,3.549,5.682,0.9765,0.0157,0.0096],[0.45,0.4302,3.708,5.413,0.9545,0.015,0.008],[0.475,0.4528,3.863,5.15,0.9486,0.0135,0.0067],[0.5,0.4752,4.014,4.894,0.9369,0.0139,0.0053],[0.525,0.4975,4.161,4.645,0.9233,0.0134,0.0039],[0.55,0.5196,4.304,4.402,0.9168,0.0143,0.0026],[0.575,0.5416,4.444,4.165,0.9053,0.0139,0.0013],[0.6,0.5634,4.58,3.934,0.8965,0.0135,0.0],[0.625,0.585,4.714,3.708,0.8872,0.0167,0.0],[0.65,0.6065,4.843,3.488,0.8648,0.0151,0.0],[0.675,0.6279,4.97,3.273,0.8694,0.0158,0.0],[0.7,0.649,5.094,3.063,0.8514,0.0185,0.0]]}},"anl":{"h2_av18":[[0.0,3214.0],[0.1,2257.2],[0.2,1007.6],[0.3,405.07],[0.4,169.84],[0.5,76.63],[0.6,37.072],[0.7,19.029],[0.8,10.263],[0.9,5.7737],[1.0,3.3716],[1.1,2.038],[1.2,1.2738],[1.3,0.82344],[1.4,0.55104],[1.5,0.38205],[1.6,0.27448],[1.7,0.20412],[1.8,0.15673],[1.9,0.12379],[2.0,0.10012],[2.1,0.082546],[2.2,0.069066],[2.3,0.058422],[2.4,0.049803],[2.5,0.042678],[2.6,0.036691],[2.7,0.031601],[2.8,0.027235],[2.9,0.023468],[3.0,0.020206],[3.1,0.017377],[3.2,0.014921],[3.3,0.012788],[3.4,0.010939],[3.5,0.009337],[3.6,0.0079516],[3.7,0.0067557],[3.8,0.0057255],[3.9,0.0048401],[4.0,0.0040808],[4.1,0.0034313],[4.2,0.0028771],[4.3,0.0024053],[4.4,0.0020048],[4.5,0.0016658],[4.6,0.0013795],[4.7,0.0011386],[4.8,0.00093631],[4.9,0.00076709],[5.0,0.00062596]],"h2_nv23":[[0.0,3223.4],[0.1,2264.3],[0.2,1011.5],[0.3,407.08],[0.4,170.95],[0.5,77.293],[0.6,37.485],[0.7,19.296],[0.8,10.44],[0.9,5.8922],[1.0,3.4514],[1.1,2.0916],[1.2,1.3094],[1.3,0.84654],[1.4,0.56529],[1.5,0.38999],[1.6,0.27787],[1.7,0.20419],[1.8,0.15435],[1.9,0.11959],[2.0,0.094576],[2.1,0.076],[2.2,0.061797],[2.3,0.050652],[2.4,0.041716],[2.5,0.034429],[2.6,0.028413],[2.7,0.023407],[2.8,0.019222],[2.9,0.015718],[3.0,0.012786],[3.1,0.010339],[3.2,0.0083049],[3.3,0.0066223],[3.4,0.0052389],[3.5,0.0041092],[3.6,0.0031937],[3.7,0.0024577],[3.8,0.0018714],[3.9,0.0014086],[4.0,0.0010471],[4.1,0.00076777],[4.2,0.00055455],[4.3,0.00039391],[4.4,0.00027461],[4.5,0.00018743],[4.6,0.00012487],[4.7,8.0905e-05],[4.8,5.0761e-05],[4.9,3.0694e-05],[5.0,1.782e-05]],"he3_av18":[[0.0,1961.59],[0.1,1763.05],[0.2,1317.72],[0.3,869.01],[0.4,533.16],[0.5,314.94],[0.6,182.723],[0.7,105.303],[0.8,60.745],[0.9,35.24],[1.0,20.6232],[1.1,12.2121],[1.2,7.3437],[1.3,4.5012],[1.4,2.8267],[1.5,1.8322],[1.6,1.2375],[1.7,0.8756],[1.8,0.6506],[1.9,0.50832],[2.0,0.41371],[2.1,0.34564],[2.2,0.29317],[2.3,0.25301],[2.4,0.22138],[2.5,0.19353],[2.6,0.16892],[2.7,0.1481],[2.8,0.13041],[2.9,0.11452],[3.0,0.10005],[3.1,0.0873],[3.2,0.07597],[3.3,0.06589],[3.4,0.056961],[3.5,0.049177],[3.6,0.042431],[3.7,0.036497],[3.8,0.031269],[3.9,0.026725],[4.0,0.022802],[4.1,0.019394],[4.2,0.01643],[4.3,0.013897],[4.4,0.011736],[4.5,0.009877],[4.6,0.0082788],[4.7,0.0069233],[4.8,0.0057743],[4.9,0.0047956],[5.0,0.003968]],"h3_av18":[[0.0,1864.49],[0.1,1683.25],[0.2,1272.5],[0.3,850.78],[0.4,528.22],[0.5,315.0],[0.6,184.194],[0.7,106.822],[0.8,61.932],[0.9,36.062],[1.0,21.1646],[1.1,12.5579],[1.2,7.5603],[1.3,4.6361],[1.4,2.9153],[1.5,1.894],[1.6,1.2813],[1.7,0.9043],[1.8,0.6686],[1.9,0.51961],[2.0,0.41913],[2.1,0.34946],[2.2,0.29707],[2.3,0.25556],[2.4,0.22202],[2.5,0.19363],[2.6,0.16958],[2.7,0.14854],[2.8,0.1305],[2.9,0.11432],[3.0,0.09979],[3.1,0.08713],[3.2,0.07594],[3.3,0.0661],[3.4,0.057402],[3.5,0.049662],[3.6,0.042881],[3.7,0.036976],[3.8,0.031836],[3.9,0.027303],[4.0,0.023302],[4.1,0.019822],[4.2,0.016857],[4.3,0.014336],[4.4,0.01213],[4.5,0.010202],[4.6,0.0085819],[4.7,0.0072151],[4.8,0.0060321],[4.9,0.0050207],[5.0,0.0041595]],"he4_av18":[[0.0,412.6],[0.1,396.8],[0.2,354.0],[0.3,294.8],[0.4,230.8],[0.5,171.86],[0.6,122.6],[0.7,84.5],[0.8,56.64],[0.9,37.12],[1.0,23.9],[1.1,15.166],[1.2,9.534],[1.3,5.968],[1.4,3.744],[1.5,2.378],[1.6,1.5512],[1.7,1.054],[1.8,0.756],[1.9,0.5762],[2.0,0.4652],[2.1,0.3932],[2.2,0.3428],[2.3,0.3044],[2.4,0.2722],[2.5,0.2436],[2.6,0.2178],[2.7,0.19392],[2.8,0.17196],[2.9,0.15182],[3.0,0.1335],[3.1,0.11694],[3.2,0.10204],[3.3,0.08874],[3.4,0.07692],[3.5,0.06648],[3.6,0.0573],[3.7,0.04928],[3.8,0.04228],[3.9,0.0362],[4.0,0.03092],[4.1,0.02636],[4.2,0.0224],[4.3,0.018994],[4.4,0.016064],[4.5,0.013556],[4.6,0.011414],[4.7,0.00959],[4.8,0.008038],[4.9,0.006722],[5.0,0.005606]],"be9_av18":[[0.0,965.0],[0.1,965.2],[0.2,954.8],[0.3,911.5],[0.4,825.0],[0.5,701.3],[0.6,559.5],[0.7,419.64],[0.8,297.67],[0.9,200.92],[1.0,129.92],[1.1,81.11],[1.2,49.32],[1.3,29.521],[1.4,17.644],[1.5,10.722],[1.6,6.762],[1.7,4.512],[1.8,3.2242],[1.9,2.4663],[2.0,1.9989],[2.1,1.6909],[2.2,1.4712],[2.3,1.3014],[2.4,1.1603],[2.5,1.0373],[2.6,0.9268],[2.7,0.8257],[2.8,0.7329],[2.9,0.6479],[3.0,0.5709],[3.1,0.5015],[3.2,0.4391],[3.3,0.38335],[3.4,0.33371],[3.5,0.28974],[3.6,0.2509],[3.7,0.21667],[3.8,0.18666],[3.9,0.16045],[4.0,0.13762],[4.1,0.11778],[4.2,0.10057],[4.3,0.08566],[4.4,0.07276],[4.5,0.06163],[4.6,0.05204],[4.7,0.04383],[4.8,0.036824],[4.9,0.030866],[5.0,0.02581]],"b10_av18":[[0.001,316.61],[0.1,329.07],[0.2,356.61],[0.3,377.93],[0.4,375.85],[0.5,345.75],[0.6,294.13],[0.7,232.64],[0.8,172.33],[0.9,120.49],[1.0,80.159],[1.1,51.156],[1.2,31.6],[1.3,19.094],[1.4,11.437],[1.5,6.9126],[1.6,4.3071],[1.7,2.8283],[1.8,1.9886],[1.9,1.5014],[2.0,1.2052],[2.1,1.0126],[2.2,0.87693],[2.3,0.77259],[2.4,0.68631],[2.5,0.61156],[2.6,0.54496],[2.7,0.48457],[2.8,0.42957],[2.9,0.37976],[3.0,0.33496],[3.1,0.2948],[3.2,0.25882],[3.3,0.22655],[3.4,0.19765],[3.5,0.17187],[3.6,0.14901],[3.7,0.12889],[3.8,0.11125],[3.9,0.095818],[4.0,0.08235],[4.1,0.070611],[4.2,0.060389],[4.3,0.051497],[4.4,0.043783],[4.5,0.037118],[4.6,0.031387],[4.7,0.026477],[4.8,0.022288],[4.9,0.018719],[5.0,0.015675]],"b11_av18":[[0.001,830.53],[0.1,842.86],[0.2,866.78],[0.3,873.25],[0.4,837.8],[0.5,754.3],[0.6,634.7],[0.7,500.08],[0.8,370.71],[0.9,260.14],[1.0,174.032],[1.1,111.855],[1.2,69.693],[1.3,42.557],[1.4,25.822],[1.5,15.8422],[1.6,10.0292],[1.7,6.6843],[1.8,4.7556],[1.9,3.6193],[2.0,2.9181],[2.1,2.4536],[2.2,2.1182],[2.3,1.85493],[2.4,1.6342],[2.5,1.44146],[2.6,1.27014],[2.7,1.11731],[2.8,0.98113],[2.9,0.86001],[3.0,0.75261],[3.1,0.65769],[3.2,0.57403],[3.3,0.50032],[3.4,0.4353],[3.5,0.37783],[3.6,0.32695],[3.7,0.28197],[3.8,0.24231],[3.9,0.20749],[4.0,0.177075],[4.1,0.150604],[4.2,0.12763],[4.3,0.107748],[4.4,0.090613],[4.5,0.075944],[4.6,0.063486],[4.7,0.052986],[4.8,0.04418],[4.9,0.036808],[5.0,0.030643]],"c12_av18":[[0.001,418.26],[0.1,422.96],[0.2,432.18],[0.3,434.61],[0.4,419.7],[0.5,383.33],[0.6,329.04],[0.7,265.25],[0.8,201.34],[0.9,144.54],[1.0,98.669],[1.1,64.462],[1.2,40.612],[1.3,24.912],[1.4,15.069],[1.5,9.1412],[1.6,5.6816],[1.7,3.7042],[1.8,2.582],[1.9,1.9373],[2.0,1.5534],[2.1,1.3101],[2.2,1.1429],[2.3,1.0168],[2.4,0.91258],[2.5,0.82035],[2.6,0.7355],[2.7,0.65642],[2.8,0.58296],[2.9,0.51554],[3.0,0.45459],[3.1,0.40027],[3.2,0.35225],[3.3,0.30989],[3.4,0.27243],[3.5,0.23916],[3.6,0.20949],[3.7,0.18299],[3.8,0.15932],[3.9,0.13819],[4.0,0.11933],[4.1,0.10254],[4.2,0.087652],[4.3,0.074572],[4.4,0.063178],[4.5,0.053334],[4.6,0.044903],[4.7,0.037745],[4.8,0.031705],[4.9,0.02662],[5.0,0.022331]],"ca40_av18":[[0.0,1630.0],[0.1,1551.0],[0.2,1361.0],[0.3,1163.0],[0.4,1030.0],[0.5,962.5],[0.6,916.1],[0.7,841.4],[0.8,721.1],[0.9,569.3],[1.0,413.0],[1.1,275.5],[1.2,168.4],[1.3,97.42],[1.4,52.15],[1.5,27.0],[1.6,14.3],[1.7,8.451],[1.8,5.897],[1.9,4.724],[2.0,4.057],[2.1,3.564],[2.2,3.154],[2.3,2.817],[2.4,2.543],[2.5,2.312],[2.6,2.107],[2.7,1.908],[2.8,1.707],[2.9,1.514],[3.0,1.334],[3.1,1.17],[3.2,1.028],[3.3,0.909],[3.4,0.8051],[3.5,0.7148],[3.6,0.6371],[3.7,0.5662],[3.8,0.4972],[3.9,0.4282],[4.0,0.3598],[4.1,0.2992],[4.2,0.2525],[4.3,0.2168],[4.4,0.188],[4.5,0.1644],[4.6,0.1446],[4.7,0.1268],[4.8,0.1093],[4.9,0.08899],[5.0,0.06681]]}}''')

DIS_DATA = EMBEDDED_DATA['dis']
ANL_DATA = EMBEDDED_DATA['anl']

# Exact AME2020 binding energies per nucleon B_A / A [MeV]
BE_MeV = {
    2: 1.1123, 3: 2.5727, 4: 7.0739, 9: 6.4628, 10: 6.4751, 11: 6.9277,
    12: 7.6801, 27: 8.3315, 40: 8.5513, 56: 8.7904, 64: 8.7391,
    108: 8.5467, 197: 7.9157,
}

# Exact GMK Tables 1, 2, 3 from Benhar & Lovato (2026) [arXiv:2602.23032]
# Format: A: (E_A/A [MeV], <T>/A [MeV], <V_3N>/A [MeV], <E_A> [MeV])
GMK_AV18 = {
    2:  (-1.113,  9.905,  0.000,  2.225),
    3:  (-2.573, 16.967, -0.367, 13.997),
    4:  (-7.105, 28.000, -1.550, 34.427),
    9:  (-6.433, 31.333, -1.978, 42.261),
    10: (-6.470, 33.900, -2.550, 45.623),
    11: (-6.691, 33.545, -2.282, 45.855),
    12: (-7.775, 36.417, -2.933, 51.589),
    40: (-8.520, 30.970, -0.230, 47.446),
}
# Table 2 (chiEFT NV2+3-Ia). Note: Table 2 of 2602.23032 printed 9.905 MeV for 2H;
# ANL's official norfolk/h2_ia.momentum gives <T>/A = (9.2089 + 6.7117)/2 = 7.960 MeV.
GMK_CHI_NV_TRUE_D = {
    2:  (-1.113,  7.960,  0.000,  2.225),
    3:  (-2.571, 12.950, -0.305, 11.921),
    4:  (-7.050, 21.029, -1.280, 29.399),
    9:  (-6.562, 24.742, -2.066, 36.841),
    10: (-6.539, 26.178, -2.581, 38.928),
    11: (-7.123, 25.491, -2.373, 39.561),
    12: (-7.848, 27.536, -2.664, 43.392),
}
GMK_CHI_R1 = {
    2:  (-1.113,  9.905,  0.000,  2.225),
    3:  (-2.573, 15.747, -0.340, 13.359),
    4:  (-7.074, 24.545, -1.960, 32.471),
    12: (-7.680, 25.667, -2.872, 41.565),
}

# Published NMC 1995 (Arneodo et al., PLB 364, 107 (1995), hep-ph/9509406, Table 3) F_2^d(x, Q^2)
NMC_F2D = {
    'central': dict(a1=-0.04858, a2=2.863, a3=0.8367, a4=-2.532, a5=9.145, a6=-12.504, a7=5.473,
                    b1=-0.008, b2=-2.227, b3=0.0551, b4=0.0570,
                    c1=-1.509, c2=8.553, c3=-31.20, c4=39.98),
    'upper':   dict(a1=-0.04715, a2=2.814, a3=0.7286, a4=-2.151, a5=8.662, a6=-12.258, a7=5.452,
                    b1=-0.048, b2=-2.114, b3=0.0672, b4=0.0677,
                    c1=-1.517, c2=9.515, c3=-34.94, c4=44.42),
    'lower':   dict(a1=-0.02732, a2=2.676, a3=0.3966, a4=-0.608, a5=4.946, a6=-7.994, a7=3.686,
                    b1=0.141,  b2=-2.464, b3=0.0299, b4=0.0396,
                    c1=-2.128, c2=14.378, c3=-47.76, c4=53.63),
}

def F2d_NMC(x, Q2, band='central'):
    p = NMC_F2D[band]
    x = np.asarray(x, dtype=float)
    out = np.zeros_like(x)
    m = (x > 1e-4) & (x < 1.0)
    xm = x[m]; omx = 1.0 - xm
    A = (xm**p['a1'])*(omx**p['a2'])*(p['a3']+p['a4']*omx+p['a5']*omx**2+p['a6']*omx**3+p['a7']*omx**4)
    B = p['b1'] + p['b2']*xm + p['b3']/(xm + p['b4'])
    C = p['c1']*xm + p['c2']*xm**2 + p['c3']*xm**3 + p['c4']*xm**4
    q2 = np.maximum(np.asarray(Q2, dtype=float), 0.5)
    if q2.ndim > 0: q2 = q2[m]
    val = A * (np.log(q2/0.25**2) / np.log(20.0/0.25**2))**B * (1.0 + C/q2)
    out[m] = np.maximum(val, 0.0)
    return out

# Miller & Smith, PRC 65, 015211 (2002) [nucl-th/0107026] Eq. (2.20) benchmark F_2^N(x)
def F2N_MS(x, Q2=5.0):
    x = np.asarray(x, dtype=float)
    out = np.zeros_like(x)
    m = (x > 0.0) & (x < 1.0)
    xm = x[m]
    out[m] = 0.58*np.sqrt(xm)*(1.0-xm)**2.8 + 0.33*np.sqrt(xm)*(1.0-xm)**3.8 + 0.49*(1.0-xm)**8
    return out

def unpack_anl(tag):
    arr = np.array(ANL_DATA[tag], dtype=float)
    k, nk = arr[:, 0], arr[:, 1]
    p = k * HBARC
    wk = nk * (k**2) * 4.0*np.pi / ((2.0*np.pi)**3) * np.gradient(k)
    wk /= np.sum(wk)
    T_MeV = float(np.sum(wk * p**2 / (2.0 * M_N))) * 1000.0
    return p, wk, T_MeV

def build_deut_lf(tag):
    p, wk, _ = unpack_anl(tag)
    E = np.sqrt(M_N**2 + p**2)
    ct = np.linspace(-1.0, 1.0, 401); dct = ct[1] - ct[0]
    M_D_ratio = 2.0 * (1.0 - BE_MeV[2] / M_N_MeV)
    y_mat = M_D_ratio * (E[:, None] + p[:, None]*ct[None, :]) / (2.0 * E[:, None])
    w_mat = np.broadcast_to(wk[:, None] * (0.5 * dct), y_mat.shape)
    fy, edges = np.histogram(y_mat.ravel(), bins=1000, range=(0.05, 1.95), weights=w_mat.ravel(), density=True)
    return 0.5*(edges[:-1] + edges[1:]), fy

ycD_av, fyD_av = build_deut_lf('h2_av18')
ycD_nv, fyD_nv = build_deut_lf('h2_nv23')

def build_deconvolved_NMC(ycD, fyD, band='central', xmin=1e-4):
    """C^1-smooth strictly monotonic deuteron deconvolution of NMC95 F_2^d(x, Q^2)."""
    xg = np.unique(np.concatenate([np.geomspace(xmin, 0.02, 120), np.linspace(0.02, 0.995, 600), np.array([1.0])]))
    blend = 0.5 * (1.0 + np.cos(np.pi * np.clip((xg - 0.80) / 0.14, 0.0, 1.0)))
    cache = {}
    def get_at_Q2(Q2_val):
        qk = round(float(Q2_val), 3)
        if qk not in cache:
            ft = F2d_NMC(xg, qk, band=band)
            ft[-1] = 0.0
            fc = ft.copy()
            for _ in range(5):
                cv = np.zeros_like(xg)
                for i, x in enumerate(xg):
                    if x >= 0.94: cv[i] = ft[i]; continue
                    m = ycD > x
                    cv[i] = np.trapezoid(fyD[m] * np.interp(x / ycD[m], xg, fc, right=0.0), ycD[m])
                rat = np.where((cv > 1e-12) & (xg < 0.94), ft / np.maximum(cv, 1e-12), 1.0)
                fc = fc * (1.0 + blend * (rat - 1.0))
            fc[-1] = 0.0
            cache[qk] = fc
        return cache[qk]
    def eval_fn(x_arr, Q2_val):
        return np.interp(np.asarray(x_arr, dtype=float), xg, get_at_Q2(Q2_val), left=0.0, right=0.0)
    return eval_fn

def build_deconvolved_NMC_legacy(ycD, fyD, band='central', xmin=0.005):
    """Legacy deconvolution (xmin=0.005, x<=0.88 cutoff) retained solely to cross-check ~136.68."""
    xg = np.linspace(xmin, 0.995, 400)
    cache = {}
    def get_at_Q2(Q2_val):
        qk = round(float(Q2_val), 3)
        if qk not in cache:
            ft = F2d_NMC(xg, qk, band=band)
            fc = ft.copy()
            for _ in range(5):
                cv = np.zeros_like(xg)
                for i, x in enumerate(xg):
                    if x >= 0.95: cv[i] = ft[i]; continue
                    m = ycD > x
                    cv[i] = np.trapezoid(fyD[m] * np.interp(x / ycD[m], xg, fc, right=0.0), ycD[m])
                rat = np.where((cv > 1e-12) & (xg <= 0.88), ft / np.maximum(cv, 1e-12), 1.0)
                fc = fc * (1.0 + np.clip((0.92 - xg) / 0.10, 0.0, 1.0) * (rat - 1.0))
            cache[qk] = fc
        return cache[qk]
    def eval_fn(x_arr, Q2_val):
        return np.interp(np.asarray(x_arr, dtype=float), xg, get_at_Q2(Q2_val), left=0.0, right=0.0)
    return eval_fn

F2N_NMC_av     = build_deconvolved_NMC(ycD_av, fyD_av, 'central', xmin=1e-4)
F2N_NMC_legacy = build_deconvolved_NMC_legacy(ycD_av, fyD_av, 'central', xmin=0.005)
F2N_NMC_hi     = build_deconvolved_NMC(ycD_av, fyD_av, 'upper',   xmin=1e-4)
F2N_NMC_lo     = build_deconvolved_NMC(ycD_av, fyD_av, 'lower',   xmin=1e-4)
F2N_NMC_nv     = build_deconvolved_NMC(ycD_nv, fyD_nv, 'central', xmin=1e-4)

def eval_F2D(x_arr, Q2_arr, F2_func, ycD, fyD):
    out = np.zeros_like(x_arr)
    for i, (x, q2) in enumerate(zip(x_arr, Q2_arr)):
        m = ycD > x
        out[i] = np.trapezoid(fyD[m] * F2_func(x / ycD[m], q2), ycD[m])
    return out

def chi2_zscore(c2, dof):
    if c2 <= dof:
        return -float(norm_dist.isf(chi2_dist.cdf(c2, dof)))
    return float(norm_dist.isf(np.exp(chi2_dist.logsf(c2, dof))))

# ==============================================================================
# PART 1: CONDITIONAL PRIMAL-DUAL CONVEX VARIATIONAL BOUNDS ON P([0, A])
# ==============================================================================
_GRID_CACHE = {}

def solve_joint_pd(xs, Q2s, Rs, errs, xcorrs, F2D, F2_func, ybar, norm_unc=None,
                   use_xcorr=True, ymax=5.0, var_max=0.04, max_iter=80, certify_cont=True):
    """
    Certified primal-dual continuum lower bound and explicit achieving discrete
    probability measure f_A(y) >= 0 on [0, ymax] obeying:
      int f_A(y) dy = 1,  int y f_A(y) dy = ybar,
      and (if var_max is not None) int (y - ybar)^2 f_A(y) dy <= var_max,
    with joint optimization over experimental normalization alpha (Gaussian penalty
    ((alpha-1)/norm_unc)^2) and exact Schur-complement elimination of E03-103
    x-correlated radiative systematic beta (penalty beta^2).
    When certify_cont=True, verifies the dual minorant phi(y) >= 0 on an independent
    continuum grid over [0, ymax] (including y=0 and active support S) with 2-level
    adaptive continuum valley refinement (effective spacing <= 5e-5), adaptively adds
    any continuum violator, and applies the exact conservative shift lam0 -> lam0 + min(0, min phi).
    """
    has_xc = use_xcorr and (np.max(np.abs(xcorrs)) > 1e-8)
    v_xc = (xcorrs / errs) if has_xc else np.zeros_like(errs)
    denom_xc = 1.0 + float(np.dot(v_xc, v_xc))
    def apply_M(u):
        return (u - (float(np.dot(v_xc, u)) / denom_xc) * v_xc) if has_xc else u

    def eval_K(y_pts):
        K = np.zeros((len(xs), len(y_pts)))
        for i, (x, q2) in enumerate(zip(xs, Q2s)):
            m = y_pts > x
            K[i, m] = F2_func(x / y_pts[m], q2) / F2D[i]
        return K

    ckey = (id(F2_func), len(xs), float(xs[0]), float(xs[-1]), float(Q2s[0]), float(F2D[0]), float(ymax))
    if ckey not in _GRID_CACHE:
        y_hi = np.geomspace(2.0, max(ymax, 2.01), 180) if ymax > 2.0 else np.array([])
        yd0 = np.unique(np.concatenate([
            np.array([0.0]),
            np.linspace(0.05, min(2.0, ymax), 500),
            y_hi,
            np.array([ymax]),
            np.clip(xs + 1e-5, 0.0, ymax),
            np.clip(xs + 1e-4, 0.0, ymax),
            np.clip(xs + 2e-3, 0.0, ymax),
        ]))
        Kd0 = eval_K(yd0)
        yc0 = np.unique(np.concatenate([
            np.array([0.0]),
            np.linspace(0.0, min(2.0, ymax), 1400),
            np.geomspace(2.0, max(ymax, 2.01), 500) if ymax > 2.0 else np.array([]),
            np.clip(xs + 1e-6, 0.0, ymax),
            np.array([ymax]),
        ]))
        _GRID_CACHE[ckey] = [yd0, Kd0, yc0, None]
    y_dense, K_dense, y_cert_base, K_cert_cached = _GRID_CACHE[ckey]
    y_dense = y_dense.copy(); K_dense = K_dense.copy()
    dy_dense = y_dense - ybar
    y_cert = y_cert_base if certify_cont else None
    K_cert = K_cert_cached if certify_cont else None

    S = sorted(list(set([max(0.08, ybar-0.25), max(0.15, ybar-0.08), ybar,
                         min(ymax, ybar+0.08), min(ymax, ybar+0.25), ymax])))
    prev_map = {ybar: 1.0}
    prev_alpha = 1.0
    best_lb = -1e18; best_cert_lb = -1e18; best_chi2 = 1e18; best_alpha = 1.0
    best_y = None; best_w = None
    cert_rounds = 0

    for _ in range(max_iter):
        y_pts = np.array(S); m_S = len(y_pts)
        K_S = eval_K(y_pts)
        A_mat = K_S / errs[:, None]; b_vec = Rs / errs

        if var_max is not None:
            vm_sc = var_max
            sc = 1.0 + ((y_pts - ybar)**2) / vm_sc
        else:
            sc = 1.0 + np.abs(y_pts - ybar)
        A_sc = A_mat / sc[None, :]
        w0 = np.array([prev_map.get(s, 0.0) for s in S])
        if np.sum(w0) < 0.1:
            w0 = np.full(m_S, 1.0 / m_S)
        u0 = w0 * sc

        def obj_core_u(uv, a):
            r_u = A_sc @ uv - b_vec
            val = float(np.dot(r_u, apply_M(r_u)))
            if norm_unc is not None: val += ((a - 1.0)/norm_unc)**2
            return val

        cur_ftol = 1e-13
        c1_u = 1.0 / sc; c2_u = (y_pts - ybar) / sc
        if norm_unc is None:
            def obj(uv): return obj_core_u(uv, 1.0)
            def grad(uv): return 2.0 * (A_sc.T @ apply_M(A_sc @ uv - b_vec))
            cons = [
                {'type': 'eq', 'fun': lambda uv: float(np.dot(uv, c1_u) - 1.0), 'jac': lambda uv: c1_u},
                {'type': 'eq', 'fun': lambda uv: float(np.dot(uv, c2_u)), 'jac': lambda uv: c2_u},
            ]
            if var_max is not None:
                cv_u = -(((y_pts - ybar)**2 - var_max) / vm_sc) / sc
                cons.append({'type': 'ineq', 'fun': lambda uv: float(np.dot(uv, cv_u)), 'jac': lambda uv: cv_u})
            res = minimize(obj, u0, jac=grad, method='SLSQP', bounds=[(0.0, 10.0)]*m_S,
                           constraints=cons, options={'ftol': cur_ftol, 'maxiter': 500})
            wt = np.maximum(res.x, 0.0) / sc; alpha = 1.0
        else:
            def obj(z): return obj_core_u(z[:-1], float(z[-1]))
            def grad(z):
                uv, a = z[:-1], float(z[-1])
                Mu = apply_M(A_sc @ uv - b_vec)
                g = np.empty(m_S + 1)
                g[:-1] = 2.0 * (A_sc.T @ Mu)
                g[-1] = 2.0 * (a - 1.0) / (norm_unc**2)
                return g
            j1 = np.append(c1_u, -1.0); j2 = np.append(c2_u, 0.0)
            cons = [
                {'type': 'eq', 'fun': lambda z: float(np.dot(z, j1)), 'jac': lambda z: j1},
                {'type': 'eq', 'fun': lambda z: float(np.dot(z, j2)), 'jac': lambda z: j2},
            ]
            if var_max is not None:
                cv_u = -(((y_pts - ybar)**2 - var_max) / vm_sc) / sc
                jv = np.append(cv_u, 0.0)
                cons.append({'type': 'ineq', 'fun': lambda z: float(np.dot(z, jv)), 'jac': lambda z: jv})
            res = minimize(obj, np.append(u0, prev_alpha), jac=grad, method='SLSQP',
                           bounds=[(0.0, 10.0)]*m_S + [(0.5, 1.5)], constraints=cons,
                           options={'ftol': cur_ftol, 'maxiter': 500})
            wt = np.maximum(res.x[:-1], 0.0) / sc; alpha = float(res.x[-1])

        feas_err = abs(np.sum(wt) - alpha) + abs(np.dot(wt, y_pts - ybar))
        if var_max is not None:
            feas_err += max(0.0, float(np.dot(wt, (y_pts - ybar)**2 - var_max)))
        if feas_err < 1e-6:
            prev_map = {float(y): float(w) for y, w in zip(y_pts, wt) if w > 1e-12}
            prev_alpha = alpha

        u = A_mat @ wt - b_vec; Mu = apply_M(u)
        data_chi2 = float(np.dot(u, Mu))
        chi2 = data_chi2 + (0.0 if norm_unc is None else ((alpha - 1.0)/norm_unc)**2)
        if feas_err < 1e-6:
            # Project onto strict machine-precision primal feasibility (Var <= var_max, sum=1, mean=ybar)
            # before recording best_chi2 so steep d(chi2)/d(Var) (~1.5e4 at V_max=0.02) never undercuts exact lb
            w_p = wt / alpha
            mean_e = abs(float(np.dot(w_p, y_pts - ybar)))
            sum_e = abs(float(np.sum(w_p)) - 1.0)
            var_p = float(np.dot(w_p, (y_pts - ybar)**2))
            if sum_e < 1e-8 and mean_e < 1e-8:
                if var_max is not None and var_p > var_max:
                    yb_idx = int(np.argmin(np.abs(y_pts - ybar)))
                    if abs(y_pts[yb_idx] - ybar) < 1e-12:
                        eps_v = (var_p - var_max) / var_p
                        w_f = (1.0 - eps_v) * w_p
                        w_f[yb_idx] += eps_v
                        wt_f = alpha * w_f
                        u_f = A_mat @ wt_f - b_vec
                        chi2_f = float(np.dot(u_f, apply_M(u_f))) + (0.0 if norm_unc is None else ((alpha - 1.0)/norm_unc)**2)
                    else:
                        w_f = None; chi2_f = 1e18
                else:
                    w_f = w_p; chi2_f = chi2
                if w_f is not None and chi2_f < best_chi2:
                    best_chi2 = chi2_f; best_alpha = alpha
                    best_y = y_pts.copy(); best_w = w_f.copy()

        g_dense = 2.0 * ((Mu / errs) @ K_dense)
        g_S = 2.0 * ((Mu / errs) @ K_S)
        ub0 = None if norm_unc is None else 2.0 / (norm_unc**2)
        sc_y = max(1.0, float(ymax))
        if var_max is None:
            lp = linprog([-1.0, 0.0], A_ub=np.column_stack([np.ones_like(y_dense), dy_dense / sc_y]),
                         b_ub=g_dense, bounds=[(None, ub0), (None, None)], method='highs')
            lam0, lam1 = lp.x[0], lp.x[1] / sc_y; phi = g_dense - (lam0 + lam1*dy_dense)
        else:
            lp = linprog([-1.0, 0.0, 0.0],
                         A_ub=np.column_stack([np.ones_like(y_dense), dy_dense / sc_y, -(dy_dense**2 - var_max) / (sc_y**2)]),
                         b_ub=g_dense, bounds=[(None, ub0), (None, None), (0.0, None)], method='highs')
            lam0, lam1, lam2 = lp.x[0], lp.x[1] / sc_y, lp.x[2] / (sc_y**2)
            phi = g_dense - (lam0 + lam1*dy_dense - lam2*(dy_dense**2 - var_max))

        a_term = lam0 if norm_unc is None else (lam0 - 0.25*(norm_unc**2)*(lam0**2))
        lb = data_chi2 - float(np.dot(g_S, wt)) + a_term
        best_lb = max(best_lb, lb)

        added = False
        gap_tol = 1e-5 if certify_cont else 1e-4
        if best_chi2 - best_lb >= gap_tol:
            dy_S = y_pts - ybar
            if var_max is None:
                lpS = linprog([-1.0, 0.0], A_ub=np.column_stack([np.ones_like(y_pts), dy_S / sc_y]),
                              b_ub=g_S, bounds=[(None, None), (None, None)], method='highs')
                if lpS.success and lpS.x is not None:
                    rc = g_dense - (lpS.x[0] + (lpS.x[1]/sc_y)*dy_dense)
                else:
                    rc = phi
            else:
                lpS = linprog([-1.0, 0.0, 0.0],
                              A_ub=np.column_stack([np.ones_like(y_pts), dy_S / sc_y, -(dy_S**2 - var_max) / (sc_y**2)]),
                              b_ub=g_S, bounds=[(None, None), (None, None), (0.0, None)], method='highs')
                if lpS.success and lpS.x is not None:
                    rc = g_dense - (lpS.x[0] + (lpS.x[1]/sc_y)*dy_dense - (lpS.x[2]/(sc_y**2))*(dy_dense**2 - var_max))
                else:
                    rc = phi
            idx_min = int(np.argmin(rc)); yv = float(y_dense[idx_min])
            if rc[idx_min] < -1e-8 and all(abs(yv - s) > 1e-5 for s in S):
                S.append(yv); added = True
            for idx in np.where(phi <= 1e-6)[0]:
                yv2 = float(y_dense[idx])
                if all(abs(yv2 - s) > 1e-4 for s in S):
                    S.append(yv2); added = True; break

        if not added:
            if not certify_cont:
                break
            if K_cert is None:
                K_cert = eval_K(y_cert)
                _GRID_CACHE[ckey][3] = K_cert
            dy_c = y_cert - ybar
            g_c = 2.0 * ((Mu / errs) @ K_cert)
            # Combine fixed continuum grid y_cert with active primal support S (and best_y) so weak duality holds strictly
            extra_y = y_pts if best_y is None else np.unique(np.concatenate([y_pts, best_y]))
            K_ex = eval_K(extra_y)
            g_ex = 2.0 * ((Mu / errs) @ K_ex)
            y_all = np.concatenate([y_cert, extra_y])
            dy_all = y_all - ybar
            g_all = np.concatenate([g_c, g_ex])
            if var_max is None:
                lp_c = linprog([-1.0, 0.0], A_ub=np.column_stack([np.ones_like(y_all), dy_all / sc_y]),
                               b_ub=g_all, bounds=[(None, ub0), (None, None)], method='highs')
                lam0_c, lam1_c = (lp_c.x[0], lp_c.x[1] / sc_y) if (lp_c.success and lp_c.x is not None) else (lam0, lam1)
                lam2_c = 0.0
                phi_c = g_c - (lam0_c + lam1_c*dy_c)
                phi_S = g_ex - (lam0_c + lam1_c*(extra_y - ybar))
            else:
                lp_c = linprog([-1.0, 0.0, 0.0],
                               A_ub=np.column_stack([np.ones_like(y_all), dy_all / sc_y, -(dy_all**2 - var_max) / (sc_y**2)]),
                               b_ub=g_all, bounds=[(None, ub0), (None, None), (0.0, None)], method='highs')
                lam0_c, lam1_c, lam2_c = (lp_c.x[0], lp_c.x[1] / sc_y, lp_c.x[2] / (sc_y**2)) if (lp_c.success and lp_c.x is not None) else (lam0, lam1, lam2)
                phi_c = g_c - (lam0_c + lam1_c*dy_c - lam2_c*(dy_c**2 - var_max))
                phi_S = g_ex - (lam0_c + lam1_c*(extra_y - ybar) - lam2_c*((extra_y - ybar)**2 - var_max))

            # Exact 2-level vectorized adaptive continuum minimum of phi(y) over [0, ymax]:
            # Level 1 refines EVERY interval of y_cert where min(phi_c) < 0.5 (plus support neighborhoods);
            # Level 2 zooms 20x inside every sub-interval where phi < 0.02 (effective spacing <= 5e-5 everywhere phi is small).
            w_dual = 2.0 * (Mu / errs)
            def eval_phi_vec(y_arr):
                if len(y_arr) == 0:
                    return np.array([])
                g_v = w_dual @ eval_K(y_arr)
                d_v = y_arr - ybar
                if var_max is None:
                    return g_v - (lam0_c + lam1_c * d_v)
                return g_v - (lam0_c + lam1_c * d_v - lam2_c * (d_v * d_v - var_max))

            # Level 1 intervals: any grid interval near zero (phi_c < 0.5) plus tight neighborhoods of active support
            near_mask = np.minimum(phi_c[:-1], phi_c[1:]) < 0.5
            idx_near = np.where(near_mask)[0]
            sub_chunks = [np.clip(xs + 1e-9, 0.0, ymax)]
            if len(idx_near) > 0:
                t1 = np.linspace(0.0, 1.0, 13)[1:-1]
                y_l = y_cert[idx_near][:, None]
                y_r = y_cert[idx_near + 1][:, None]
                sub_chunks.append((y_l + (y_r - y_l) * t1[None, :]).ravel())
            for s_pt in extra_y:
                lo_s = max(0.0, float(s_pt) - 0.005); hi_s = min(ymax, float(s_pt) + 0.005)
                if hi_s > lo_s:
                    sub_chunks.append(np.linspace(lo_s, hi_s, 21))
            y_sub1 = np.unique(np.concatenate(sub_chunks))
            phi_sub1 = eval_phi_vec(y_sub1)

            # Level 2 zoom around every local-minimum valley (phi < 0.02) and negative point on combined (y_cert, y_sub1)
            y_comb1 = np.concatenate([y_cert, y_sub1, extra_y])
            p_comb1 = np.concatenate([phi_c, phi_sub1, phi_S])
            ord1 = np.argsort(y_comb1)
            y_comb1 = y_comb1[ord1]; p_comb1 = p_comb1[ord1]
            loc_min1 = np.zeros(len(p_comb1), dtype=bool)
            if len(p_comb1) >= 3:
                loc_min1[1:-1] = (p_comb1[1:-1] <= p_comb1[:-2]) & (p_comb1[1:-1] <= p_comb1[2:])
            loc_min1[0] = True; loc_min1[-1] = True
            cand_v = np.where((p_comb1 < 0.0) | (loc_min1 & (p_comb1 < 0.02)))[0]
            if len(cand_v) > 80:
                cand_v = cand_v[np.argsort(p_comb1[cand_v])[:80]]
            near2 = np.unique(np.concatenate([np.maximum(0, cand_v - 1), np.minimum(len(p_comb1) - 2, cand_v)])) if len(cand_v) > 0 else np.array([], dtype=int)
            if len(near2) > 0:
                t2 = np.linspace(0.0, 1.0, 21)[1:-1]
                y_l2 = y_comb1[near2][:, None]
                y_r2 = y_comb1[near2 + 1][:, None]
                y_sub2 = (y_l2 + (y_r2 - y_l2) * t2[None, :]).ravel()
                phi_sub2 = eval_phi_vec(y_sub2)
                y_fin = np.concatenate([y_comb1, y_sub2])
                p_fin = np.concatenate([p_comb1, phi_sub2])
            else:
                y_fin, p_fin = y_comb1, p_comb1

            idx_min_f = int(np.argmin(p_fin))
            min_phi = float(p_fin[idx_min_f])
            y_min_cont = float(y_fin[idx_min_f])

            lam0_c_safe = lam0_c + min(0.0, min_phi)
            a_term_c = lam0_c_safe if norm_unc is None else (lam0_c_safe - 0.25*(norm_unc**2)*(lam0_c_safe**2))
            best_cert_lb = max(best_cert_lb, data_chi2 - float(np.dot(g_S, wt)) + a_term_c)
            cert_rounds += 1
            if best_chi2 - best_cert_lb < 1e-4 or cert_rounds >= 20:
                break
            # Add continuous minimizer(s) (and separated low-phi points) not yet in S
            added_c = []
            low_idx = np.where(p_fin < 1e-3)[0]
            if len(low_idx) > 0:
                low_idx = low_idx[np.argsort(p_fin[low_idx])]
                for ii in low_idx:
                    yv_c = float(y_fin[ii])
                    if all(abs(yv_c - s) > 1e-7 for s in S) and all(abs(yv_c - a_y) > 5e-4 for a_y in added_c):
                        added_c.append(yv_c)
                        if len(added_c) >= 3: break
            if not added_c:
                break
            if len(S) > 8 and best_y is not None:
                S = [float(y) for y, w in zip(best_y, best_w) if w > 1e-10]
            if all(abs(ybar - s) > 1e-12 for s in S):
                S.append(float(ybar))
            new_dense = []
            for yv_c in added_c:
                S.append(yv_c)
                if float(np.min(np.abs(y_dense - yv_c))) > 1e-12:
                    new_dense.append(yv_c)
            if new_dense:
                nd_arr = np.array(new_dense, dtype=float)
                y_dense = np.concatenate([y_dense, nd_arr])
                K_dense = np.hstack([K_dense, eval_K(nd_arr)])
                dy_dense = y_dense - ybar
            prev_map = {}  # interior restart so SLSQP utilizes newly added column(s)
            best_lb = best_cert_lb
        S = sorted(S)

    out_lb = best_cert_lb if (certify_cont and best_cert_lb > -1e17) else best_lb
    if certify_cont:
        assert best_chi2 - out_lb >= -1e-7, f"Weak duality violated: primal={best_chi2:.8f} < lb={out_lb:.8f}"
    var_opt = float(np.dot(best_w, (best_y - ybar)**2)) if best_w is not None else np.nan
    return best_chi2, out_lb, best_chi2 - out_lb, best_alpha, best_y, best_w, var_opt

DS_ORDER = ['XEM-3', 'XEM-4', 'XEM-9', 'XEM-12', 'XEM-64', 'XEM-197',
            'SLAC-4', 'SLAC-9', 'SLAC-12', 'SLAC-27', 'SLAC-40', 'SLAC-56', 'SLAC-108', 'SLAC-197']

print("=" * 102)
print("SECTION 1: CONDITIONAL PRIMAL-DUAL VARIATIONAL BOUNDS ON P([0, A])")
print("           (14 official JLab E03-103 + SLAC E139 datasets, N=198 pts, W^2>=3 GeV^2)")
print("=" * 102)

# Verify deconvolution accuracy AND strict monotonicity of C^1-smooth F2N_NMC_av
xt_chk = np.array([0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8])
rec_chk = np.array([np.trapezoid(fyD_av[ycD_av>x]*F2N_NMC_av(x/ycD_av[ycD_av>x], 5.0), ycD_av[ycD_av>x]) for x in xt_chk])
max_dec_err = float(np.max(np.abs(rec_chk / F2d_NMC(xt_chk, 5.0) - 1.0)))
for q2_m in [2.0, 5.0, 10.0, 15.0]:
    xm_test = np.linspace(0.15, 0.98, 831)
    assert np.all(np.diff(F2N_NMC_av(xm_test, q2_m)) <= 0.0), f"Non-monotonic F2N at Q^2={q2_m}"
print(f"Deconvolution check (C^1-smooth AV18 D, NMC95 Table 3, Q^2=5 GeV^2, x in [0.2, 0.8]): "
      f"max rel err = {max_dec_err:.2e}, strictly monotonic on [0.15, 0.98] for Q^2=2..15 GeV^2")
assert max_dec_err < 3e-3

# Pre-cache F2D arrays for NMC95 central AV18 D
F2D_NMC_av_cache = {}
for name in DS_ORDER:
    d = DIS_DATA[name]; pts = np.array(d['pts'], dtype=float)
    F2D_NMC_av_cache[name] = eval_F2D(pts[:, 0], pts[:, 2], F2N_NMC_av, ycD_av, fyD_av)

# 1A: Unconstrained y in [0, A] (proving conservation laws alone do NOT exclude convolution!)
print("\n--- Table 1A-1: Unconstrained Variance (Var_max = inf) on Full Physical Domain y in [0, A] ---")
unc_full = {}
tot_unc_c = tot_unc_lb = mg_unc_full = 0.0
for name in DS_ORDER:
    d = DIS_DATA[name]; pts = np.array(d['pts'], dtype=float)
    xs, Q2s, Rs, errs, xcs = pts[:, 0], pts[:, 2], pts[:, 4], pts[:, 5], pts[:, 6]
    ybar = 1.0 - BE_MeV[d['A']] / M_N_MeV
    c, lb, g, a, yp, wp, vopt = solve_joint_pd(xs, Q2s, Rs, errs, xcs, F2D_NMC_av_cache[name], F2N_NMC_av, ybar,
                                               norm_unc=d['norm'], use_xcorr=True, ymax=float(d['A']), var_max=None)
    act = [(float(y), float(w)) for y, w in zip(yp, wp) if w > 1e-5]
    unc_full[name] = (c, lb, g, a, vopt, act[-1])
    tot_unc_c += c; tot_unc_lb += lb; mg_unc_full = max(mg_unc_full, g)
    print(f"  {name:<9} (A={d['A']:3d}, N={len(xs):2d}): chi2={c:6.2f}, lb={lb:6.2f}, p={chi2_dist.sf(c,len(xs)):.3f}, "
          f"alpha={a:.3f}, Var(y)={vopt:7.4f}, hi-y spike=({act[-1][0]:6.2f}, w={act[-1][1]:.4f})")
p_unc_full = float(chi2_dist.sf(tot_unc_c, 198))
print(f"  TOTAL (Var_max=inf, y in [0, A], C^1-smooth xmin=1e-4): chi2 = {tot_unc_c:.2f}, lb_cert = {tot_unc_lb:.2f} / 198 "
      f"(p = {p_unc_full:.4f}, 3k-continuum gap <= {mg_unc_full:.1e})")
assert 137.0 < tot_unc_c < 140.0 and mg_unc_full < 5e-4 and p_unc_full > 0.99

# Cross-check against legacy deconvolution (xmin=0.005, x<=0.88 cutoff) reproducing ~136.68
tot_unc_leg = 0.0
for name in DS_ORDER:
    d = DIS_DATA[name]; pts = np.array(d['pts'], dtype=float)
    xs, Q2s, Rs, errs, xcs = pts[:, 0], pts[:, 2], pts[:, 4], pts[:, 5], pts[:, 6]
    F2D_l = eval_F2D(xs, Q2s, F2N_NMC_legacy, ycD_av, fyD_av)
    ybar = 1.0 - BE_MeV[d['A']] / M_N_MeV
    c_l, _, _, _, _, _, _ = solve_joint_pd(xs, Q2s, Rs, errs, xcs, F2D_l, F2N_NMC_legacy, ybar,
                                           norm_unc=d['norm'], use_xcorr=True, ymax=float(d['A']), var_max=None, certify_cont=False)
    tot_unc_leg += c_l
p_leg = float(chi2_dist.sf(tot_unc_leg, 198)); z_leg = chi2_zscore(tot_unc_leg, 198)
print(f"  Legacy deconvolution cross-check (xmin=0.005, x<=0.88 cutoff, y in [0, A], Var_max=inf): chi2 = {tot_unc_leg:.2f} / 198 (p = {p_leg:.4f}, Z = {z_leg:+.1f}s)")
assert 136.0 < tot_unc_leg < 137.5

# Artificial support truncation comparison (y <= 2 vs y <= 3 vs full y in [0, A])
print("\n--- Table 1A-2: Effect of Artificial Support Truncation (Var_max = inf, NMC95 central, AV18 D) ---")
trunc_res = {}
for ym_cap in [2.0, 3.0]:
    tot_t = mg_t = 0.0
    for name in DS_ORDER:
        d = DIS_DATA[name]; pts = np.array(d['pts'], dtype=float)
        xs, Q2s, Rs, errs, xcs = pts[:, 0], pts[:, 2], pts[:, 4], pts[:, 5], pts[:, 6]
        ybar = 1.0 - BE_MeV[d['A']] / M_N_MeV
        _, lb, g, _, _, _, _ = solve_joint_pd(xs, Q2s, Rs, errs, xcs, F2D_NMC_av_cache[name], F2N_NMC_av, ybar,
                                              norm_unc=d['norm'], use_xcorr=True, ymax=min(float(d['A']), ym_cap), var_max=None)
        tot_t += lb; mg_t = max(mg_t, g)
    trunc_res[ym_cap] = tot_t
    p_t = float(chi2_dist.sf(tot_t, 198)); z_t = chi2_zscore(tot_t, 198)
    print(f"  Artificial support y in [0, {ym_cap:.0f}], Var_max=inf: chi2_min >= {tot_t:6.1f} / 198 (p={p_t:.2e}, Z={z_t:+.1f}sig, gap<={mg_t:.1e})")
    assert mg_t < 1e-3
assert trunc_res[2.0] > 795.0 and 195.0 < trunc_res[3.0] < 215.0

# 1A-3: Full conditional chi2_min(V_max) curve on y in [0, A] + exact critical thresholds
print("\n--- Table 1A-3: Conditional No-Go Curve chi2_min(V_max) on Full Domain y in [0, A] (NMC95 central, AV18 D) ---")
per_ds_vm = {}
per_ds_vm_gap = {}
curve_vm = [0.015, 0.02, 0.025, 0.03, 0.04, 0.05, 0.06, 0.07, 0.08, 0.09, 0.10, 0.15, 0.20]
for vm in curve_vm:
    tot_lb = tot_c = mg = 0.0
    per_ds_vm[vm] = {}
    per_ds_vm_gap[vm] = {}
    for name in DS_ORDER:
        d = DIS_DATA[name]; pts = np.array(d['pts'], dtype=float)
        xs, Q2s, Rs, errs, xcs = pts[:, 0], pts[:, 2], pts[:, 4], pts[:, 5], pts[:, 6]
        ybar = 1.0 - BE_MeV[d['A']] / M_N_MeV
        c, lb, g, a, _, _, _ = solve_joint_pd(xs, Q2s, Rs, errs, xcs, F2D_NMC_av_cache[name], F2N_NMC_av, ybar,
                                              norm_unc=d['norm'], use_xcorr=True, ymax=float(d['A']), var_max=vm)
        per_ds_vm[vm][name] = (lb, float(chi2_dist.sf(lb, len(xs))), len(xs), a)
        per_ds_vm_gap[vm][name] = g
        tot_lb += lb; tot_c += c; mg = max(mg, g)
    pval = float(chi2_dist.sf(tot_lb, 198)); zval = chi2_zscore(tot_lb, 198)
    T_eq = 1.5 * M_N_MeV * vm
    print(f"  V_max = {vm:5.3f} (equiv <T>/A={T_eq:5.1f} MeV): chi2_lb = {tot_lb:6.2f} / 198 (p = {pval:.2e}, Z = {zval:+5.2f}sig, 3k-gap <= {mg:.1e})")
    assert mg < 1e-3

_tot_vm_cache = {vm: sum(per_ds_vm[vm][n][0] for n in DS_ORDER) for vm in curve_vm}

def global_chi2_lb_nmc(vm):
    for k, v in _tot_vm_cache.items():
        if abs(vm - k) < 1e-12:
            return v
    tot = 0.0
    for name in DS_ORDER:
        d = DIS_DATA[name]; pts = np.array(d['pts'], dtype=float)
        xs, Q2s, Rs, errs, xcs = pts[:, 0], pts[:, 2], pts[:, 4], pts[:, 5], pts[:, 6]
        ybar = 1.0 - BE_MeV[d['A']] / M_N_MeV
        _, lb, _, _, _, _, _ = solve_joint_pd(xs, Q2s, Rs, errs, xcs, F2D_NMC_av_cache[name], F2N_NMC_av, ybar,
                                              norm_unc=d['norm'], use_xcorr=True, ymax=float(d['A']), var_max=vm, certify_cont=False)
        tot += lb
    _tot_vm_cache[vm] = tot
    return tot

def bisect_V(target_chi2, lo, hi):
    f_lo = global_chi2_lb_nmc(lo) - target_chi2
    f_hi = global_chi2_lb_nmc(hi) - target_chi2
    assert f_lo > 0.0 > f_hi, f"Bracket failed for {target_chi2}"
    return float(brentq(lambda v: global_chi2_lb_nmc(v) - target_chi2, lo, hi, xtol=3e-5, maxiter=15))

c95_198 = float(chi2_dist.ppf(0.95, 198))
c3s_198 = float(chi2_dist.isf(norm_dist.sf(3.0), 198))
c5s_198 = float(chi2_dist.isf(norm_dist.sf(5.0), 198))
v_5s = bisect_V(c5s_198, 0.070, 0.072)
v_3s = bisect_V(c3s_198, 0.080, 0.082)
v_95 = bisect_V(c95_198, 0.088, 0.090)
print(f"  Critical Var(y) thresholds (y in [0, A], N=198):")
print(f"    5 sigma (chi2={c5s_198:.2f}): V_crit = {v_5s:.4f} (equiv <T>/A = {1.5*M_N_MeV*v_5s:.1f} MeV)")
print(f"    3 sigma (chi2={c3s_198:.2f}): V_crit = {v_3s:.4f} (equiv <T>/A = {1.5*M_N_MeV*v_3s:.1f} MeV)")
print(f"    95% CL  (chi2={c95_198:.2f}): V_crit = {v_95:.4f} (equiv <T>/A = {1.5*M_N_MeV*v_95:.1f} MeV)")
assert 0.069 < v_5s < 0.073 and 0.079 < v_3s < 0.083 and 0.087 < v_95 < 0.091

# 1A-4: Systematic variations across F2N and deuteron baselines on full y in [0, A]
print("\n--- Table 1A-4: Systematic Variations of Conditional Bound on y in [0, A] (Delta<y>_nonN = 0) ---")
models = [
    ('NMC95 central (AV18 D)', F2N_NMC_av, ycD_av, fyD_av, False),
    ('NMC95 upper   (AV18 D)', F2N_NMC_hi, ycD_av, fyD_av, False),
    ('NMC95 lower   (AV18 D)', F2N_NMC_lo, ycD_av, fyD_av, False),
    ('NMC95 central (NV23 D)', F2N_NMC_nv, ycD_nv, fyD_nv, False),
    ('MS2002 (Bjorken x)',     F2N_MS,     ycD_av, fyD_av, False),
    ('MS2002 (Nachtmann xi)',  F2N_MS,     ycD_av, fyD_av, True),
]
table1A = {}
for label, f2f, ycd, fyd, use_xi in models:
    if label == 'NMC95 central (AV18 D)':
        res_vm = {vm: sum(per_ds_vm[vm][n][0] for n in DS_ORDER) for vm in [0.02, 0.03, 0.04, 0.06]}
        max_gap = max(max(per_ds_vm_gap[vm].values()) for vm in [0.02, 0.03, 0.04, 0.06])
    else:
        res_vm = {}; max_gap = 0.0
        for vm in [0.02, 0.03, 0.04, 0.06]:
            tot = 0.0
            for name in DS_ORDER:
                d = DIS_DATA[name]; pts = np.array(d['pts'], dtype=float)
                xs = pts[:, 1] if use_xi else pts[:, 0]
                Q2s, Rs, errs, xcs = pts[:, 2], pts[:, 4], pts[:, 5], pts[:, 6]
                F2D = eval_F2D(xs, Q2s, f2f, ycd, fyd)
                ybar = 1.0 - BE_MeV[d['A']] / M_N_MeV
                _, lb, g, _, _, _, _ = solve_joint_pd(xs, Q2s, Rs, errs, xcs, F2D, f2f, ybar,
                                                      norm_unc=d['norm'], use_xcorr=True, ymax=float(d['A']), var_max=vm)
                tot += lb; max_gap = max(max_gap, g)
            res_vm[vm] = tot
    table1A[label] = (res_vm, max_gap)
    z04 = chi2_zscore(res_vm[0.04], 198)
    print(f"  {label:<24}: v<=.02: {res_vm[0.02]:6.1f} | v<=.03: {res_vm[0.03]:6.1f} | v<=.04: {res_vm[0.04]:6.1f} ({z04:4.1f}sig) | v<=.06: {res_vm[0.06]:6.1f} (gap<={max_gap:.1e})")
    assert max_gap < 1e-3

assert table1A['NMC95 central (AV18 D)'][0][0.04] > 550.0
assert table1A['NMC95 central (AV18 D)'][0][0.03] > 670.0
assert table1A['NMC95 central (AV18 D)'][0][0.02] > 810.0
assert table1A['NMC95 central (AV18 D)'][0][0.06] > 375.0
assert table1A['MS2002 (Nachtmann xi)'][0][0.04] > 740.0

# 1B: Target-specific nuclear-structure cap V_max(A) = (2/3)<T>_A/(A m_N)
# Published <T>/A [MeV]: GFMC AV18+IL7 (BL Table 1) for A<=12, Ciofi degli Atti & Simula (nucl-th/9507024 Table 2) for A=40,56,208
T_A_pub = {3: 16.967, 4: 28.000, 9: 31.333, 12: 36.417, 27: 33.8, 40: 33.8, 56: 32.7, 64: 34.0, 108: 36.0, 197: 38.2}
print("\n--- Table 1B: Per-Target chi2 & p-Values (y in [0, A], Delta<y>_nonN = 0, NMC95 central, AV18 D) ---")
print(f"{'Dataset':<9} {'N':>2} | {'V(A)':>6} {'chi2(V_A) (p)':>16} | {'v<=.03 (p)':>17} | {'v<=.04 (p)':>17} | {'v<=.06 (p)':>17} | {'v=inf (Var)':>14}")
tot_spec = mg_spec = 0.0
per_ds_spec = {}
for name in DS_ORDER:
    d = DIS_DATA[name]; pts = np.array(d['pts'], dtype=float)
    xs, Q2s, Rs, errs, xcs = pts[:, 0], pts[:, 2], pts[:, 4], pts[:, 5], pts[:, 6]
    ybar = 1.0 - BE_MeV[d['A']] / M_N_MeV
    vmA = (2.0 / 3.0) * T_A_pub[d['A']] / M_N_MeV
    _, lbA, gA, _, _, _, _ = solve_joint_pd(xs, Q2s, Rs, errs, xcs, F2D_NMC_av_cache[name], F2N_NMC_av, ybar,
                                            norm_unc=d['norm'], use_xcorr=True, ymax=float(d['A']), var_max=vmA)
    assert -1e-7 <= gA < 1e-3
    tot_spec += lbA; mg_spec = max(mg_spec, gA)
    per_ds_spec[name] = lbA
    pA = float(chi2_dist.sf(lbA, len(xs)))
    c3, p3, _, _ = per_ds_vm[0.03][name]
    c4, p4, _, _ = per_ds_vm[0.04][name]
    c6, p6, _, _ = per_ds_vm[0.06][name]
    cu, _, _, _, vu, _ = unc_full[name]
    def fmt_p(p): return f"{p:.3f}" if p >= 0.001 else f"{p:.1e}"
    print(f"{name:<9} {len(xs):>2} | {vmA:6.4f} {lbA:6.2f} ({fmt_p(pA):>7}) | {c3:6.2f} ({fmt_p(p3):>8}) | "
          f"{c4:6.2f} ({fmt_p(p4):>8}) | {c6:6.2f} ({fmt_p(p6):>8}) | {cu:5.2f} ({vu:6.4f})")
print(f"  TOTAL target-specific V_max(A): chi2_lb = {tot_spec:.2f} / 198 (p = {chi2_dist.sf(tot_spec, 198):.2e}, Z = {chi2_zscore(tot_spec, 198):.1f} sigma, cont-gap <= {mg_spec:.1e})")
assert tot_spec > 750.0

# Explicit verification of Request 2: 6 individually compatible light sets (p > 0.1 at Var <= 0.03, dof=N) vs 8 driving targets
compat_light = ['XEM-3', 'XEM-4', 'XEM-9', 'XEM-12', 'SLAC-4', 'SLAC-9']
for n in compat_light:
    assert per_ds_vm[0.03][n][1] > 0.10, f"Expected p > 0.1 for {n}"
driving_8 = ['XEM-64', 'XEM-197', 'SLAC-12', 'SLAC-27', 'SLAC-40', 'SLAC-56', 'SLAC-108', 'SLAC-197']
for n in driving_8:
    assert per_ds_vm[0.03][n][1] < 0.005, f"Expected p < 0.005 for driving target {n}"

print("  dof-convention sensitivity for 6 compatible light targets at V_max <= 0.03 (dof=N vs unconstrained-nuisance N-n_nuis):")
for n in compat_light:
    lb3, pN, Np, _ = per_ds_vm[0.03][n]
    n_nuis = 2 if n.startswith('XEM') else 1
    p_unc_n = float(chi2_dist.sf(lb3, Np - n_nuis))
    print(f"    {n:<8}: chi2={lb3:5.2f}, p(dof=N={Np:2d})={pN:.3f}, p(dof=N-{n_nuis}={Np-n_nuis:2d})={p_unc_n:.3f}")

for slbl, snames in [("Subtotal: 6 light sets", compat_light), ("Subtotal: 8 driving sets", driving_8)]:
    Nt = sum(per_ds_vm[0.03][n][2] for n in snames)
    sA = sum(per_ds_spec[n] for n in snames)
    s3 = sum(per_ds_vm[0.03][n][0] for n in snames)
    s4 = sum(per_ds_vm[0.04][n][0] for n in snames)
    s6 = sum(per_ds_vm[0.06][n][0] for n in snames)
    su = sum(unc_full[n][0] for n in snames)
    print(f"  {slbl:<26} (N={Nt:3d}) | V_A: {sA:6.2f} (p={chi2_dist.sf(sA,Nt):.2e}, {chi2_zscore(sA,Nt):+.1f}s) "
          f"| v<=.03: {s3:6.2f} (p={chi2_dist.sf(s3,Nt):.2e}, {chi2_zscore(s3,Nt):+.1f}s) "
          f"| v<=.04: {s4:6.2f} (p={chi2_dist.sf(s4,Nt):.2e}, {chi2_zscore(s4,Nt):+.1f}s) "
          f"| v<=.06: {s6:6.2f} (p={chi2_dist.sf(s6,Nt):.2e}, {chi2_zscore(s6,Nt):+.1f}s) "
          f"| v=inf: {su:6.2f} (p={chi2_dist.sf(su,Nt):.3f})")

print("\n--- Subset Summaries (Driving Targets vs. Individually Compatible Light Targets, y in [0, A], dy = 0) ---")
subsets = [
    ("Compatible light (6 sets: XEM 3,4,9,12 + SLAC 4,9)", compat_light),
    ("All A <= 12 (7 sets incl. SLAC-12)", compat_light + ['SLAC-12']),
    ("All JLab E03-103 (6 sets)", ['XEM-3', 'XEM-4', 'XEM-9', 'XEM-12', 'XEM-64', 'XEM-197']),
    ("Heavy JLab E03-103 (2 sets: Cu, Au)", ['XEM-64', 'XEM-197']),
    ("SLAC A >= 12 (6 sets: C, Al, Ca, Fe, Ag, Au)", ['SLAC-12', 'SLAC-27', 'SLAC-40', 'SLAC-56', 'SLAC-108', 'SLAC-197']),
    ("Heavy SLAC (3 sets: Fe, Ag, Au)", ['SLAC-56', 'SLAC-108', 'SLAC-197']),
    ("All 8 driving targets (SLAC A>=12 + XEM Cu, Au)", driving_8),
    ("ALL 14 DATASETS", DS_ORDER),
]
for glbl, names in subsets:
    Nt = sum(per_ds_vm[0.03][n][2] for n in names)
    c3 = sum(per_ds_vm[0.03][n][0] for n in names); p3 = float(chi2_dist.sf(c3, Nt)); z3 = chi2_zscore(c3, Nt)
    c4 = sum(per_ds_vm[0.04][n][0] for n in names); p4 = float(chi2_dist.sf(c4, Nt)); z4 = chi2_zscore(c4, Nt)
    print(f"  {glbl:<52} (N={Nt:3d}) | v<=.03: {c3:6.2f} (p={p3:.2e}, {z3:+5.1f}s) | v<=.04: {c4:6.2f} (p={p4:.2e}, {z4:+5.1f}s)")

# 1C: Non-nucleonic momentum fraction scan (Delta<y>_nonN = 0%, 1.0%, 1.5%, 2.0%, min, dy_95%)
print("\n--- Table 1C: Per-Nucleus Non-Nucleonic Momentum Scan (NMC95 central, AV18 D, y in [0, A]) ---")
print(f"{'Dataset':<9} {'N':>2} | {'v<=.03: dy=0':>12} {'1.0%':>6} {'1.5%':>6} {'2.0%':>6} {'dy_95%':>8} | {'v<=.04: dy=0':>12} {'1.0%':>6} {'1.5%':>6} {'2.0%':>6} {'min(dy,a)':>19} {'dy_95%':>8}")
dys = np.linspace(0.0, 0.035, 8)  # 0.0, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 3.5% (all 14 minima lie < 3.1%)
tot_dy = {vm: {k: 0.0 for k in [0, 2, 3, 4, 'min']} for vm in [0.03, 0.04]}
heavy_dy = {vm: {k: 0.0 for k in [0, 2, 3, 4]} for vm in [0.03, 0.04]}
dy95_rec = {0.03: {}, 0.04: {}}

for name in DS_ORDER:
    d = DIS_DATA[name]; pts = np.array(d['pts'], dtype=float)
    xs, Q2s, Rs, errs, xcs = pts[:, 0], pts[:, 2], pts[:, 4], pts[:, 5], pts[:, 6]
    ybar0 = 1.0 - BE_MeV[d['A']] / M_N_MeV
    c95 = float(chi2_dist.ppf(0.95, len(xs)))

    def scan_vm(vm):
        # Certified evaluation at tabulated grid points (0.0, 1.0, 1.5, 2.0%) plus fast cached bracket/Brent min & dy_95%
        eval_cache = {0.0: (per_ds_vm[vm][name][0], per_ds_vm[vm][name][3], per_ds_vm[vm][name][0])}
        def eval_dy(dy_val, cert=False):
            key = round(float(dy_val), 8)
            if not cert and key in eval_cache:
                return eval_cache[key]
            c_d, lb_d, g_d, a_d, _, _, _ = solve_joint_pd(
                xs, Q2s, Rs, errs, xcs, F2D_NMC_av_cache[name], F2N_NMC_av, ybar0 - dy_val,
                norm_unc=d['norm'], use_xcorr=True, ymax=float(d['A']), var_max=vm, certify_cont=cert)
            if cert:
                assert -1e-7 <= g_d < 1e-3
            eval_cache[key] = (lb_d, a_d, c_d)
            return lb_d, a_d, c_d
        lbs = [eval_cache[0.0][0]]; als = [eval_cache[0.0][1]]
        need_min = (vm == 0.04) or (lbs[0] > c95)
        for dy in dys[1:]:
            cert_flag = any(abs(dy - t) < 1e-9 for t in (0.010, 0.015, 0.020))
            if not need_min and not cert_flag:
                lbs.append(1e9); als.append(1.0); continue
            # Skip upper tail grid points once chi2(dy) is clearly rising above 2.0%
            if dy > 0.0201 and lbs[-1] > lbs[-2] + 0.5:
                lbs.append(1e9); als.append(1.0); continue
            lbd, ad, _ = eval_dy(float(dy), cert=cert_flag)
            lbs.append(lbd); als.append(ad)
        imin = int(np.argmin(lbs))
        # Exact continuous 1D minimization reusing already-evaluated 3-point bracket (parabolic + golden fallback)
        if need_min:
            xtol_m = 2e-5 if (name == 'SLAC-56' and vm == 0.03) else 8e-5
            if 0 < imin < len(dys) - 1 and lbs[imin - 1] < 1e8 and lbs[imin + 1] < 1e8:
                a_p, b_p, c_p = float(dys[imin - 1]), float(dys[imin]), float(dys[imin + 1])
                fa_p, fb_p, fc_p = lbs[imin - 1], lbs[imin], lbs[imin + 1]
                phi_g = 0.3819660112501051
                for _ in range(18):
                    if (c_p - a_p) <= 2.0 * xtol_m:
                        break
                    # Safeguarded parabolic step through (a_p, b_p, c_p)
                    r1 = (b_p - a_p) * (fb_p - fc_p)
                    r2 = (b_p - c_p) * (fb_p - fa_p)
                    denom = 2.0 * (r1 - r2)
                    if abs(denom) > 1e-14:
                        u_p = b_p - ((b_p - a_p) * r1 - (b_p - c_p) * r2) / denom
                    else:
                        u_p = -1.0
                    tol_u = 0.5 * xtol_m
                    if not (a_p + tol_u < u_p < c_p - tol_u) or abs(u_p - b_p) < tol_u:
                        u_p = b_p + phi_g * (c_p - b_p) if (c_p - b_p) > (b_p - a_p) else b_p - phi_g * (b_p - a_p)
                    fu_p = eval_dy(u_p, cert=False)[0]
                    if fu_p < fb_p:
                        if u_p < b_p: c_p, fc_p = b_p, fb_p
                        else:         a_p, fa_p = b_p, fb_p
                        b_p, fb_p = u_p, fu_p
                    else:
                        if u_p < b_p: a_p, fa_p = u_p, fu_p
                        else:         c_p, fc_p = u_p, fu_p
                dy_min_exact = b_p
            else:
                lo_m = float(dys[max(0, imin - 1)])
                hi_m = float(dys[min(len(dys) - 1, imin + 1)])
                r_min = minimize_scalar(lambda dy_v: eval_dy(float(dy_v), cert=False)[0],
                                        bounds=(lo_m, hi_m), method='bounded', options={'xatol': xtol_m})
                dy_min_exact = float(r_min.x)
            lb_min_exact, al_min_exact, c_min_exact = eval_dy(dy_min_exact, cert=True)
        else:
            dy_min_exact = float(dys[imin])
            lb_min_exact, al_min_exact, c_min_exact = lbs[imin], als[imin], lbs[imin]
        # Exact continuous Brent root-finding for dy_95% (reusing all cached evaluations)
        if lbs[0] <= c95:
            dy95 = 0.0
        elif lb_min_exact > c95:
            dy95 = np.nan
        else:
            lo_b, hi_b = 0.0, dy_min_exact
            for dy_k, (lb_k, _, _) in eval_cache.items():
                if dy_k < dy_min_exact:
                    if lb_k > c95 and dy_k > lo_b: lo_b = dy_k
                    elif lb_k <= c95 and dy_k < hi_b: hi_b = dy_k
            dy95 = float(brentq(lambda dy_v: eval_dy(float(dy_v), cert=False)[0] - c95,
                                lo_b, hi_b, xtol=2e-5, maxiter=15))
            # Certify the lower endpoint right below dy95 so the lower bound is continuum-certified
            lb_check, _, _ = eval_dy(max(0.0, dy95 - 5e-5), cert=True)
            assert lb_check >= c95 - 0.05
        return lbs, als, (lb_min_exact, c_min_exact, dy_min_exact, al_min_exact), dy95

    lbs3, als3, min3, dy95_3 = scan_vm(0.03)
    lbs4, als4, min4, dy95_4 = scan_vm(0.04)
    assert min3[2] < 0.0345 and min4[2] < 0.0345, f"Minimum hit upper scan edge for {name}"
    dy95_rec[0.03][name] = dy95_3; dy95_rec[0.04][name] = dy95_4
    for k in [0, 2, 3, 4]:
        tot_dy[0.03][k] += lbs3[k]; tot_dy[0.04][k] += lbs4[k]
        if name in ('SLAC-56', 'SLAC-108', 'SLAC-197'):
            heavy_dy[0.03][k] += lbs3[k]; heavy_dy[0.04][k] += lbs4[k]
    tot_dy[0.03]['min'] += min3[0]; tot_dy[0.04]['min'] += min4[0]

    s3 = "0.00%" if dy95_3 == 0.0 else (f">={dy95_3*100:.2f}%" if np.isfinite(dy95_3) else "NEVER")
    s4 = "0.00%" if dy95_4 == 0.0 else (f">={dy95_4*100:.2f}%" if np.isfinite(dy95_4) else "NEVER")
    if name == 'SLAC-56':
        slac56_v03_min = (min3[0], min3[1], min3[2]*100.0, min3[3], c95)
    print(f"{name:<9} {len(xs):>2} | {lbs3[0]:12.2f} {lbs3[2]:6.2f} {lbs3[3]:6.2f} {lbs3[4]:6.2f} {s3:>8} | "
          f"{lbs4[0]:12.2f} {lbs4[2]:6.2f} {lbs4[3]:6.2f} {lbs4[4]:6.2f} {min4[0]:5.2f}@{min4[2]*100:4.2f}%({min4[3]:.3f}) {s4:>8}")

print(f"{'TOTAL':<9} {198:>2} | {tot_dy[0.03][0]:12.2f} {tot_dy[0.03][2]:6.2f} {tot_dy[0.03][3]:6.2f} {tot_dy[0.03][4]:6.2f}          | "
      f"{tot_dy[0.04][0]:12.2f} {tot_dy[0.04][2]:6.2f} {tot_dy[0.04][3]:6.2f} {tot_dy[0.04][4]:6.2f} {tot_dy[0.04]['min']:5.2f} (14 free dy)")
print(f"  Note: SLAC-56 at V_max=0.03 reaches continuous min chi2 = {slac56_v03_min[1]:.4f} (lb={slac56_v03_min[0]:.4f}) at dy={slac56_v03_min[2]:.3f}% (alpha={slac56_v03_min[3]:.4f}), barely grazing 95% CL ({slac56_v03_min[4]:.4f} for N=19 -> dy_95% >= {dy95_rec[0.03]['SLAC-56']*100:.2f}%)")
print("\nHeavy SLAC (Fe+Ag+Au, N=42) across non-nucleonic momentum fraction Delta<y>_nonN:")
for vm in [0.03, 0.04]:
    for idx_k, pct in [(0, '0.0%'), (2, '1.0%'), (3, '1.5%'), (4, '2.0%')]:
        c_h = heavy_dy[vm][idx_k]; p_h = float(chi2_dist.sf(c_h, 42)); z_h = chi2_zscore(c_h, 42)
        print(f"  V_max={vm:.2f}, dy={pct}: chi2_min = {c_h:6.2f}/42 (p = {p_h:.2e}, Z = {z_h:+.1f} sigma)")
assert heavy_dy[0.03][2] > 180.0 and heavy_dy[0.04][2] > 140.0
assert heavy_dy[0.03][3] > 115.0 and heavy_dy[0.04][3] > 90.0
assert dy95_rec[0.03]['SLAC-56'] > 0.025 and dy95_rec[0.04]['SLAC-56'] > 0.020

# ==============================================================================
# PART 2: NUCLEAR-STRUCTURE Var(y), GMK AUDIT OF BENHAR & LOVATO (2602.23032),
#         AND LIGHT-FRONT vs. INSTANT-FORM KINEMATICS
# ==============================================================================
print("\n" + "=" * 102)
print("SECTION 2: EXACT GMK IDENTITIES, NUCLEAR-STRUCTURE Var(y), & BENHAR-LOVATO (2602.23032) AUDIT")
print("=" * 102)

for tname, tbl in [('AV18+IL7 (Table 1)', GMK_AV18),
                   ('chiEFT NV2+3-Ia (Table 2 + ANL NV2 2H <T>/A=7.960 MeV)', GMK_CHI_NV_TRUE_D),
                   ('chiEFT R0=1.0fm (Table 3)', GMK_CHI_R1)]:
    print(f"\n--- {tname} ---")
    print(f"{'A':>3} | {'<E_A>':>7} {'GMKchk':>7} | {'-<eps>':>7} | {'1-<y>_IF':>9} | {'<y>_pi_IF':>9} | {'-<v>_A':>8} | {'d<E>':>7} {'d(-v)':>8}")
    dEs, dvs = [], []
    E2 = tbl[2][3]; v2 = 2.0*(tbl[2][3] + 2.0*tbl[2][1]) / M_N_MeV
    for A in sorted(tbl.keys()):
        EA_A, T_A, V3_A, E_rem = tbl[A]
        E_chk = ((A - 2.0)/(A - 1.0))*T_A - V3_A - 2.0*EA_A
        assert abs(E_chk - E_rem) < 0.005, f"GMK mismatch A={A}: {E_chk} vs {E_rem}"
        neg_eps = E_chk + T_A / (A - 1.0)
        one_m_y_IF = (neg_eps - (2.0/3.0)*T_A) / M_N_MeV
        y_pi_IF = (1.0 + EA_A/M_N_MeV) - (1.0 - one_m_y_IF)
        assert abs(y_pi_IF - ((1.0/3.0)*T_A - V3_A - EA_A)/M_N_MeV) < 1e-12
        neg_v = 2.0*(neg_eps + T_A) / M_N_MeV
        dE = E_chk - E2; dv = neg_v - v2
        if 3 <= A <= 12: dEs.append(dE); dvs.append(dv)
        print(f"{A:3d} | {E_rem:7.3f} {E_chk:7.3f} | {neg_eps:7.3f} | {one_m_y_IF*100:8.3f}% | {y_pi_IF*100:8.3f}% | {neg_v:8.5f} | {dE:7.3f} {dv:8.5f}")
    r_col = float(np.corrcoef(dEs, dvs)[0, 1])
    print(f"  => Pearson collinearity r(Delta<E_A>, Delta(-<v>_A)) [A=3..12] = {r_col:.6f} (R^2 = {r_col**2:.6f})")
    if 'R0=1.0' not in tname:
        assert r_col > 0.995

# Direct empirical effective y_tilde shift on E03-103 12C data
print("\n--- Direct empirical horizontal shift delta_y_tilde_eff(x) on E03-103 12C vs BL Delta<E_12C> = 49.36 MeV ---")
dyt_vals = []
for row in DIS_DATA['XEM-12']['pts']:
    x, xi, q2, _, R, _, _ = row
    if 0.35 <= x <= 0.70:
        dlnF2 = (np.log(F2d_NMC(x+1e-4, q2)) - np.log(F2d_NMC(x-1e-4, q2))) / 2e-4
        gam = np.sqrt(1.0 + 4.0*(x**2)*(M_N**2)/q2)
        dxi_dx = (xi / x) / gam
        dyt = M_N_MeV * dxi_dx * (np.log(R) / dlnF2)
        dyt_vals.append((x, R, dyt))
for x, R, dyt in dyt_vals[::3] + [dyt_vals[-1]]:
    print(f"  x={x:.3f}, R_12C={R:.4f} -> delta_y_tilde_eff = {dyt:6.2f} MeV (ratio to 49.36 MeV = {dyt/49.364:+.3f})")
assert dyt_vals[0][2] < 0.0 and 10.0 < dyt_vals[-1][2] < 13.0

# Build KP instant-form and LF momentum-conserving distributions from ANL QMC n_A(k)
ANL_MAP = {2:'h2_av18', 3:'he3_av18', 4:'he4_av18', 9:'be9_av18', 10:'b10_av18', 11:'b11_av18', 12:'c12_av18', 40:'ca40_av18'}
anl_unpacked = {A: unpack_anl(tag) for A, tag in ANL_MAP.items()}
p_h3, wk_h3, T_h3 = unpack_anl('h3_av18')

def build_fy_KP_IF(A, gmk_tbl=GMK_AV18):
    p, wk, _ = anl_unpacked[A]
    _, _, _, E_rem = gmk_tbl[A]
    ct = np.linspace(-1.0, 1.0, 301); dct = ct[1] - ct[0]
    if A == 2:
        eps_p = -E_rem/1000.0 - p**2 / (2.0 * M_N)
    else:
        w_src = 0.5 * (1.0 + np.tanh((p - 0.26) / 0.04))
        E_src = w_src * (p**2 / (2.0 * M_N))
        c_MF = E_rem/1000.0 - float(np.sum(wk * E_src))
        eps_p = -(c_MF + E_src) - p**2 / (2.0 * (A - 1.0) * M_N)
    y_mat = 1.0 + (eps_p[:, None] + p[:, None]*ct[None, :]) / M_N
    w_mat = wk[:, None] * (0.5 * dct) * (1.0 + (p[:, None]*ct[None, :]) / M_N)
    m = (y_mat > 0.05) & (y_mat < 2.5)
    fy, edges = np.histogram(y_mat[m], bins=1000, range=(0.05, 2.5), weights=w_mat[m], density=False)
    yc = 0.5*(edges[:-1] + edges[1:]); dy = edges[1] - edges[0]
    return yc, fy / (dy * np.sum(fy))

def build_fy_LF(A, p_wk_override=None, BE_override=None):
    p, wk = p_wk_override if p_wk_override is not None else (anl_unpacked[A][0], anl_unpacked[A][1])
    be = BE_override if BE_override is not None else BE_MeV[A]
    ct = np.linspace(-1.0, 1.0, 301); dct = ct[1] - ct[0]
    E_k = np.sqrt(M_N**2 + p**2)
    M_A_ratio = A * (1.0 - be / M_N_MeV)
    if A == 2:
        y_mat = M_A_ratio * (E_k[:, None] + p[:, None]*ct[None, :]) / (2.0 * E_k[:, None])
        w_mat = np.broadcast_to(wk[:, None] * (0.5 * dct), y_mat.shape)
    else:
        w_src = 0.5 * (1.0 + np.tanh((p - 0.25) / 0.05))
        M_spec = (1.0 - w_src)*((A - 1.0)*M_N + 0.020) + w_src*((A - 2.0)*M_N + np.sqrt(M_N**2 + p**2))
        E_spec = np.sqrt(M_spec**2 + p**2)
        xi_mat = (E_k[:, None] + p[:, None]*ct[None, :]) / (E_k[:, None] + E_spec[:, None])
        w_mat = np.broadcast_to(wk[:, None] * (0.5 * dct), xi_mat.shape)
        y_mat = (M_A_ratio / A) * (xi_mat / float(np.sum(w_mat * xi_mat)))
    m = (y_mat > 0.05) & (y_mat < 2.5)
    fy, edges = np.histogram(y_mat[m], bins=1000, range=(0.05, 2.5), weights=w_mat[m], density=False)
    yc = 0.5*(edges[:-1] + edges[1:]); dy = edges[1] - edges[0]
    return yc, fy / (dy * np.sum(fy))

def conv_F2(xs, yc, fy, F2_func, Q2=5.0):
    return np.array([np.trapezoid(fy[yc>x] * F2_func(x / yc[yc>x], Q2), yc[yc>x]) for x in xs])

def emc_slope(xs, Rs):
    m = (xs >= 0.30) & (xs <= 0.70)
    return -float(np.polyfit(xs[m], Rs[m], 1)[0])

# Nuclear-structure Var(y) compilation table + exact orthogonal LF & IF variance decompositions
print("\n--- Table 2A: Nuclear-Structure Variance Var(y) Across Published Models (A = 2 to Nuclear Matter) ---")
print(f"{'A':>3} | {'<T>/A(GMK)':>10} {'<T>/A(ANL)':>10} | {'(2/3)<T>/mN':>11} | {'Var_LF':>8} {'(pz+E)':>15} {'<y>_LF':>8} | {'Var_IF':>8} {'(an_ex)':>8} {'<y>_IF':>8}")
for A in [2, 3, 4, 9, 10, 11, 12, 40]:
    T_gmk = GMK_AV18[A][1]; p_a, wk_a, T_anl = anl_unpacked[A]
    v_nr = (2.0/3.0) * T_gmk / M_N_MeV
    ycL, fyL = build_fy_LF(A); muL = np.trapezoid(ycL*fyL, ycL); vL = np.trapezoid((ycL - muL)**2 * fyL, ycL)
    ycI, fyI = build_fy_KP_IF(A); muI = np.trapezoid(ycI*fyI, ycI); vI = np.trapezoid((ycI - muI)**2 * fyI, ycI)
    # Exact unbinned orthogonal LF decomposition Var_LF = Var_pz + Var_E:
    ct = np.linspace(-1.0, 1.0, 301); dct = ct[1] - ct[0]
    E_k = np.sqrt(M_N**2 + p_a**2); M_A_r = A * (1.0 - BE_MeV[A] / M_N_MeV)
    if A == 2:
        var_pz = float(np.sum(wk_a * (p_a**2 / (3.0 * E_k**2)))) * (M_A_r / 2.0)**2
        var_E = 0.0
    else:
        w_s = 0.5 * (1.0 + np.tanh((p_a - 0.25) / 0.05))
        M_s = (1.0 - w_s)*((A - 1.0)*M_N + 0.020) + w_s*((A - 2.0)*M_N + E_k)
        E_s = np.sqrt(M_s**2 + p_a**2)
        pE = E_k / (E_k + E_s)
        mxi = float(np.sum(wk_a * pE))
        sf = (M_A_r / A) / mxi
        var_pz = float(np.sum(wk_a * (p_a**2 / (3.0 * (E_k + E_s)**2)))) * sf**2
        var_E  = float(np.sum(wk_a * (pE - mxi)**2)) * sf**2
    # Exact analytical IF variance Var_IF = <pz^2>/mN^2 + Var(eps)/mN^2 - (<pz^2>/mN^2)^2 + 2*Cov(eps, pz^2)/mN^3:
    E_rem = GMK_AV18[A][3]
    if A == 2:
        eps_p = -E_rem/1000.0 - p_a**2 / (2.0 * M_N)
    else:
        w_sI = 0.5 * (1.0 + np.tanh((p_a - 0.26) / 0.04))
        E_sI = w_sI * (p_a**2 / (2.0 * M_N))
        eps_p = -(E_rem/1000.0 - float(np.sum(wk_a * E_sI)) + E_sI) - p_a**2 / (2.0 * (A - 1.0) * M_N)
    ez = eps_p / M_N; pz2 = (p_a**2 / 3.0) / (M_N**2)
    vpz2 = float(np.sum(wk_a * pz2)); veps = float(np.sum(wk_a * (ez - np.sum(wk_a*ez))**2))
    cov_ep = float(np.sum(wk_a * (ez - np.sum(wk_a*ez)) * pz2))
    vI_an = vpz2 + veps - vpz2**2 + 2.0 * cov_ep
    print(f"{A:3d} | {T_gmk:10.3f} {T_anl:10.3f} | {v_nr:11.5f} | {vL:8.5f} ({var_pz:.4f}+{var_E:.4f}) {muL:8.5f} | {vI:8.5f} ({vI_an:.4f}) {muI:8.5f}")
    if A == 12:
        print(f"      [12C IF cancel check: +Var(eps)/mN^2 = +{veps:.4f}, 2*Cov(eps,pz^2)/mN^3 = {2.0*cov_ep:+.4f}, net = {veps+2.0*cov_ep:+.4f}]")
    assert vL < 0.025 and vI < 0.025 and v_nr < 0.027

# Check quadratic -<eps^2>/mN^2 correction to Koltun-Virtuality collinearity (A=3..12)
print("  Koltun-Virtuality quadratic term -<eps^2>/mN^2 check (A=3..12):")
for tlbl, tbl, dtag in [('AV18+IL7', GMK_AV18, 'h2_av18'), ('chiEFT NV2+3-Ia', GMK_CHI_NV_TRUE_D, 'h2_nv23')]:
    p2, wk2, _ = unpack_anl(dtag); E2 = tbl[2][3]
    v2_l = 2.0*(E2 + 2.0*tbl[2][1]) / M_N_MeV
    e2_sq = float(np.sum(wk2 * ((-E2/1000.0 - p2**2/(2.0*M_N))/M_N)**2))
    dEs_q, dv_l, dv_f, e2_list, pct_list = [], [], [], [], []
    for A in [3, 4, 9, 10, 11, 12]:
        _, T_A, _, E_rem = tbl[A]; p_a, wk_a, _ = anl_unpacked[A]
        vl = 2.0*(E_rem + (A/(A-1.0))*T_A) / M_N_MeV
        w_sI = 0.5 * (1.0 + np.tanh((p_a - 0.26) / 0.04))
        E_sI = w_sI * (p_a**2 / (2.0 * M_N))
        eps_p = -(E_rem/1000.0 - float(np.sum(wk_a * E_sI)) + E_sI) - p_a**2 / (2.0 * (A - 1.0) * M_N)
        esq = float(np.sum(wk_a * (eps_p / M_N)**2))
        e2_list.append(esq); pct_list.append(100.0 * esq / vl)
        dEs_q.append(E_rem - E2); dv_l.append(vl - v2_l); dv_f.append((vl - esq) - (v2_l - e2_sq))
    rl = float(np.corrcoef(dEs_q, dv_l)[0, 1]); rf = float(np.corrcoef(dEs_q, dv_f)[0, 1])
    print(f"    {tlbl:<16}: <eps^2>/mN^2 = {min(e2_list):.4f}-{max(e2_list):.4f} ({min(pct_list):.1f}%-{max(pct_list):.1f}% of -<v>_A; 2H={e2_sq:.4f}) "
          f"| r_lead={rl:.4f} -> r_full={rf:.4f}")
    assert rf > rl > 0.995

# Published heavy-nucleus and nuclear-matter leading variances (2/3)<T>/(A m_N):
pub_heavy_T = [
    ('12C  (chiEFT NV2+3-Ia, BL26 Table 2)',    27.536),
    ('16O  (CVMC AV18+UIX, Lonardoni 2017)',    29.70),
    ('40Ca (CVMC AV18+UIX, Lonardoni 2017)',    30.97),
    ('12C  (2NC spectral fn, Ciofi-Simula 96)', 32.4),
    ('40Ca (2NC spectral fn, Ciofi-Simula 96)', 33.8),
    ('56Fe (2NC spectral fn, Ciofi-Simula 96)', 32.7),
    ('208Pb(2NC spectral fn, Ciofi-Simula 96)', 38.2),
    ('SNM  (rho0=0.16, AV18+UIX, AP97 Table 2)',42.26),
]
print("  Published heavy-nucleus / SNM leading variances (2/3)<T>/(A m_N):")
for lbl, Tval in pub_heavy_T:
    vnr = (2.0/3.0) * Tval / M_N_MeV
    print(f"    {lbl:<42}: <T>/A = {Tval:6.2f} MeV -> {vnr:.5f}")
    assert vnr <= 0.0301

# World-average experimental EMC slopes computed directly from published tables:
# Arrington et al. PRC 104, 065203 (2021) [2110.08399] Table VI & Karki et al. PRC 108, 035201 (2023) [2207.03850] Table I
def inv_var_avg(pairs):
    w = np.array([1.0/(e**2) for _, e in pairs])
    v = np.array([x for x, _ in pairs])
    return float(np.sum(w*v)/np.sum(w)), float(1.0/np.sqrt(np.sum(w)))

EXP_SLOPES_FULL = {
    3:  (0.085, 0.027),                                                  # E03-103 Table VI
    4:  inv_var_avg([(0.186, 0.030), (0.186, 0.043)]),                   # E03-103 + SLAC E139
    9:  inv_var_avg([(0.250, 0.032), (0.208, 0.028), (0.168, 0.022)]),   # E03-103 + SLAC E139 + E12-10-008
    10: (0.196, 0.024),                                                  # E12-10-008 Table I
    11: (0.216, 0.024),                                                  # E12-10-008 Table I
    12: inv_var_avg([(0.264, 0.033), (0.305, 0.032), (0.221, 0.022)]),   # E03-103 + SLAC E139 + E12-10-008 (= 0.2517 +/- 0.0159, Sharda 2612.23329)
    40: (0.329, 0.037),                                                  # SLAC E139 Table VI
}
assert abs(EXP_SLOPES_FULL[12][0] - 0.2517) < 1e-4 and abs(EXP_SLOPES_FULL[12][1] - 0.0159) < 1e-4

print("\n--- Table 2B: Static Binding Shifts vs KP Instant-Form vs LF Momentum-Conserving (NMC95 deconvolved, Q^2=5 GeV^2) ---")
xgrid = np.linspace(0.30, 0.75, 46)
xigrid = 2.0 * xgrid / (1.0 + np.sqrt(1.0 + 4.0 * (xgrid**2) * (M_N**2) / 5.0))
ycD_IF, fyD_IF = build_fy_KP_IF(2)
ycD_LF, fyD_LF = build_fy_LF(2)
F2D_IF_5 = conv_F2(xgrid, ycD_IF, fyD_IF, F2N_NMC_av, 5.0)
F2D_LF_5 = conv_F2(xgrid, ycD_LF, fyD_LF, F2N_NMC_av, 5.0)

print(f"{'A':>3} | {'Exp |dR/dx|':>11} | {'Mult dE':>8} (xExp) | {'Add y~':>7} (xExp) | {'KP-IF onsh':>10} (%Exp) {'R(.35)':>7} {'R(.70)':>7} | {'LF onsh':>8} (%Exp) {'R(.35)':>7} {'R(.70)':>7} {'Var_LF':>7}")
kp_pcts_4_40 = []; lf_pcts_4_40 = []; add_mults_4_12 = []
for A in [3, 4, 9, 10, 11, 12, 40]:
    dE = GMK_AV18[A][3] - GMK_AV18[2][3]
    S_stat = emc_slope(xgrid, F2N_NMC_av(xgrid/(1.0 - dE/M_N_MeV), 5.0) / F2N_NMC_av(xgrid, 5.0))
    xi_s = xigrid + dE / M_N_MeV
    x_s = xi_s / (1.0 - (xi_s**2) * (M_N**2) / 5.0)
    R_add = F2N_NMC_av(x_s, 5.0) / F2N_NMC_av(xgrid, 5.0); S_add = emc_slope(xgrid, R_add)
    ycI, fyI = build_fy_KP_IF(A)
    R_IF = conv_F2(xgrid, ycI, fyI, F2N_NMC_av, 5.0) / F2D_IF_5; S_IF = emc_slope(xgrid, R_IF)
    ycL, fyL = build_fy_LF(A)
    R_LF = conv_F2(xgrid, ycL, fyL, F2N_NMC_av, 5.0) / F2D_LF_5; S_LF = emc_slope(xgrid, R_LF)
    muL = np.trapezoid(ycL*fyL, ycL); vL = np.trapezoid((ycL - muL)**2 * fyL, ycL)
    se, serr = EXP_SLOPES_FULL[A]
    if A >= 4:
        kp_pcts_4_40.append(100.0 * S_IF / se)
        lf_pcts_4_40.append(100.0 * S_LF / se)
    if 4 <= A <= 12:
        add_mults_4_12.append(S_add / se)
    i35, i70 = int(np.argmin(np.abs(xgrid-0.35))), int(np.argmin(np.abs(xgrid-0.70)))
    print(f"{A:3d} | {se:.3f}({serr*1000:02.0f})   | {S_stat:8.4f} ({S_stat/se:4.2f}x) | {S_add:7.4f} ({S_add/se:4.2f}x) | {S_IF:10.4f} ({100*S_IF/se:4.1f}%) {R_IF[i35]:7.4f} {R_IF[i70]:7.4f} | {S_LF:8.4f} ({100*S_LF/se:4.1f}%) {R_LF[i35]:7.4f} {R_LF[i70]:7.4f} {vL:7.4f}")
    if A == 4:
        assert 0.022 < S_LF < 0.035 and abs(R_LF[i35] - 0.979) < 0.006 and abs(R_LF[i70] - 0.970) < 0.006
    if A == 12:
        print(f"      [12C literal additive y~-shift diagnostic: R_add(x=0.35, Q^2=5) = {R_add[i35]:.4f}, R_add(x=0.70) = {R_add[i70]:.4f}]")
        assert S_stat > 1.7 * se and S_add > 2.1 * se and S_IF < 0.55 * se and S_LF < 0.15 * se

print(f"  Summary (Q^2=5 GeV^2, A=4..40): KP-IF on-shell = {min(kp_pcts_4_40):.1f}% to {max(kp_pcts_4_40):.1f}% of Exp | "
      f"LF on-shell = {min(lf_pcts_4_40):.1f}% to {max(lf_pcts_4_40):.1f}% of Exp | "
      f"Literal additive y~ shift (A=4..12) = {min(add_mults_4_12):.2f}x to {max(add_mults_4_12):.2f}x Exp")
assert 26.0 < min(kp_pcts_4_40) < 27.5 and 53.0 < max(kp_pcts_4_40) < 54.5

# ==============================================================================
# PART 3: UNIFIED OFF-SHELL EXTRACTION, AV18 vs. chiEFT NUMERICAL CHECK,
#         LF vs. KP-IF REPRESENTATION DEPENDENCE, & OUT-OF-SAMPLE VALIDATIONS
# ==============================================================================
print("\n" + "=" * 102)
print("SECTION 3: OFF-SHELL EXTRACTION, AV18 vs. chiEFT NUMERICAL CHECK, & LF vs. INSTANT-FORM BUDGETS")
print("=" * 102)

xv_int = np.linspace(1e-4, 0.9999, 2000)
qv_int = (xv_int**(-0.5)) * ((1.0 - xv_int)**3.0)
qv_int /= np.trapezoid(qv_int, xv_int)

def solve_x1_valSR(x0):
    num = np.trapezoid(qv_int * xv_int * (xv_int - x0) * (1.0 + x0 - xv_int), xv_int)
    den = np.trapezoid(qv_int * (xv_int - x0) * (1.0 + x0 - xv_int), xv_int)
    return float(num / den)

def poly_coeffs(C, x0):
    x1 = solve_x1_valSR(x0)
    a = -(x0 + x1); b = x0 * x1; s = 1.0 + x0
    return C * np.array([b*s, a*s - b, s - a, -1.0])

def eval_df(x, C, x0):
    x1 = solve_x1_valSR(x0)
    return C * (x - x0) * (x - x1) * (1.0 + x0 - x)

def get_fy_LF_any(A):
    if A in anl_unpacked: return build_fy_LF(A)
    return build_fy_LF(A, p_wk_override=(anl_unpacked[40][0], anl_unpacked[40][1]), BE_override=BE_MeV[A])

ds_objs = []
for name in DS_ORDER:
    d = DIS_DATA[name]; pts = np.array(d['pts'], dtype=float)
    xs, Q2s, Rs, errs, xcs = pts[:, 0], pts[:, 2], pts[:, 4], pts[:, 5], pts[:, 6]
    ycL, fyL = get_fy_LF_any(d['A'])
    M_A = np.zeros((4, len(xs))); M_D = np.zeros((4, len(xs)))
    R_on_q5 = np.zeros(len(xs))
    for i, (x, q2) in enumerate(zip(xs, Q2s)):
        mA = ycL > x; xA = x/ycL[mA]; fA = fyL[mA]*F2N_NMC_av(xA, q2)
        mD = ycD_LF > x; xD = x/ycD_LF[mD]; fD = fyD_LF[mD]*F2N_NMC_av(xD, q2)
        for k in range(4):
            M_A[k, i] = np.trapezoid(fA*(xA**k), ycL[mA])
            M_D[k, i] = np.trapezoid(fD*(xD**k), ycD_LF[mD])
        R_on_q5[i] = (np.trapezoid(fyL[mA]*F2N_NMC_av(xA, 5.0), ycL[mA]) /
                      np.trapezoid(fyD_LF[mD]*F2N_NMC_av(xD, 5.0), ycD_LF[mD]))
    obj = dict(name=name, A=d['A'], xs=xs, Q2s=Q2s, Rs=Rs, errs=errs, xcs=xcs, nu=d['norm'],
               M_A=M_A, M_D=M_D, R_on=M_A[0]/M_D[0], R_on_q5=R_on_q5)
    if d['A'] <= 12 or d['A'] == 40:
        ycI, fyI = build_fy_KP_IF(d['A'])
        M_AI = np.zeros((4, len(xs))); M_DI = np.zeros((4, len(xs)))
        for i, (x, q2) in enumerate(zip(xs, Q2s)):
            mA = ycI > x; xA = x/ycI[mA]; fA = fyI[mA]*F2N_NMC_av(xA, q2)
            mD = ycD_IF > x; xD = x/ycD_IF[mD]; fD = fyD_IF[mD]*F2N_NMC_av(xD, q2)
            for k in range(4):
                M_AI[k, i] = np.trapezoid(fA*(xA**k), ycI[mA])
                M_DI[k, i] = np.trapezoid(fD*(xD**k), ycD_IF[mD])
        obj['M_AI'] = M_AI; obj['M_DI'] = M_DI; obj['R_on_IF'] = M_AI[0]/M_DI[0]
    ds_objs.append(obj)

def profile_ds_chi2(d, R_pred):
    inv_e2 = 1.0 / (d['errs']**2)
    diff = R_pred - d['Rs']
    has_xc = np.max(np.abs(d['xcs'])) > 1e-8
    H11 = float(np.sum(R_pred**2 * inv_e2)) + 1.0/(d['nu']**2)
    b1  = -float(np.sum(R_pred * diff * inv_e2))
    if not has_xc:
        da = b1 / H11
        res = ((1.0+da)*R_pred - d['Rs']) / d['errs']
        return float(np.dot(res, res) + (da/d['nu'])**2), 1.0+da
    H12 = -float(np.sum(R_pred * d['xcs'] * inv_e2))
    H22 = float(np.sum(d['xcs']**2 * inv_e2)) + 1.0
    b2  = float(np.sum(d['xcs'] * diff * inv_e2))
    det = H11*H22 - H12*H12
    da = (H22*b1 - H12*b2)/det; bt = (-H12*b1 + H11*b2)/det
    res = ((1.0+da)*R_pred - d['Rs'] - bt*d['xcs']) / d['errs']
    return float(np.dot(res, res) + (da/d['nu'])**2 + bt**2), 1.0+da

def hessian_1sigma(func, x_opt, eps=1e-4):
    n = len(x_opt); H = np.zeros((n, n)); f0 = func(x_opt)
    for i in range(n):
        for j in range(i, n):
            ei = np.zeros(n); ei[i] = eps; ej = np.zeros(n); ej[j] = eps
            if i == j:
                H[i, i] = (func(x_opt + ei) - 2*f0 + func(x_opt - ei)) / (eps**2)
            else:
                H[i, j] = H[j, i] = (func(x_opt+ei+ej) - func(x_opt+ei-ej) - func(x_opt-ei+ej) + func(x_opt-ei-ej)) / (4*eps**2)
    cov = np.linalg.inv(0.5 * H)
    return np.sqrt(np.diag(cov))

# 3A: Pure ab initio A <= 12 (7 datasets, N=102) numerical check (AV18+IL7 vs chiEFT NV2+3-Ia) & LF vs KP-IF sign-flip check!
ds12 = [d for d in ds_objs if d['A'] <= 12]
c_on_12_LF = sum(profile_ds_chi2(d, d['R_on'])[0] for d in ds12)
c_on_12_IF = sum(profile_ds_chi2(d, d['R_on_IF'])[0] for d in ds12)
print(f"Pure on-shell baselines on ab initio A<=12 (N=102): LF chi2 = {c_on_12_LF:.2f} | KP-IF chi2 = {c_on_12_IF:.2f}")

def fit_A12(gmk_tbl, use_IF=False):
    vD = -2.0*(gmk_tbl[2][3] + 2.0*gmk_tbl[2][1]) / M_N_MeV
    v_map = {A: -2.0*(gmk_tbl[A][3] + (A/(A-1.0))*gmk_tbl[A][1]) / M_N_MeV for A in [3,4,9,10,11,12]}
    def obj(p):
        cc = poly_coeffs(p[0], p[1])
        tot = 0.0
        for d in ds12:
            MA, MD = (d['M_AI'], d['M_DI']) if use_IF else (d['M_A'], d['M_D'])
            num = MA[0] + v_map[d['A']]*(cc @ MA)
            den = MD[0] + vD*(cc @ MD)
            tot += profile_ds_chi2(d, num / den)[0]
        return tot
    res = minimize(obj, [5.0, 0.44], method='Nelder-Mead', options={'xatol':1e-7, 'fatol':1e-7})
    sig = hessian_1sigma(obj, res.x)
    dv12 = -(v_map[12] - vD)
    prods = np.array([dv12 * eval_df(xv, res.x[0], res.x[1]) for xv in [0.35, 0.50, 0.70]])
    return res.x, sig, res.fun, dv12, prods, vD, v_map

p_av_lf, s_av_lf, c_av_lf, dv12_av, prod_av, vD_av_12, vmap_av = fit_A12(GMK_AV18, use_IF=False)
p_nv_lf, s_nv_lf, c_nv_lf, dv12_nv, prod_nv, _,        _       = fit_A12(GMK_CHI_NV_TRUE_D, use_IF=False)
p_av_if, s_av_if, c_av_if, _,       prod_if, _,        _       = fit_A12(GMK_AV18, use_IF=True)

print("\n--- Table 3A: AV18+IL7 vs. chiEFT NV2+3-Ia Numerical Check & LF vs. KP-IF Sign-Flip Test (A<=12, N=102, 2 params) ---")
for lbl, p, s, c, dv, pr in [
    ('LF + AV18+IL7      ', p_av_lf, s_av_lf, c_av_lf, dv12_av, prod_av),
    ('LF + chiEFT NV2+3Ia', p_nv_lf, s_nv_lf, c_nv_lf, dv12_nv, prod_nv),
    ('KP-IF + AV18+IL7   ', p_av_if, s_av_if, c_av_if, dv12_av, prod_if),
]:
    x1 = solve_x1_valSR(p[1])
    print(f"  {lbl}: chi2={c:5.2f}/100 | C={p[0]:.3f}+/-{s[0]:.3f}, x0={p[1]:.4f}+/-{s[1]:.4f}, x1={x1:.4f} | dv_12C*df(0.35,0.50,0.70)={np.round(pr,4)}")

rg_rel_diff = float(np.max(np.abs(prod_nv - prod_av) / np.abs(prod_av)))
print(f"  => AV18 vs. chiEFT numerical check (with C refitted): max rel diff in Delta(-<v_12C>)*delta_f(x) = {rg_rel_diff*100:.2f}%")
print(f"     (Delta(-<v_12C>) shifts by {(dv12_nv/dv12_av - 1)*100:+.1f}%, refitted C shifts by {(p_nv_lf[0]/p_av_lf[0]-1)*100:+.1f}%)")
print(f"  => Representation dependence (LF vs. KP-IF, same AV18+IL7): product at x=0.50 CHANGES SIGN from {prod_av[1]:+.4f} (LF) to {prod_if[1]:+.4f} (KP-IF)!")
assert rg_rel_diff < 0.025 and abs(p_nv_lf[1] - p_av_lf[1]) < 0.002
assert prod_av[1] > 0.015 and prod_if[1] < -0.010  # Explicitly verify sign flip at x=0.50!

# Direct dataset-level LF vs KP-IF kinematic fraction comparison on A <= 12 (fitted) and 40Ca (vs exp)
print("\n  Dataset-level LF vs. KP-IF kinematic slope fractions on A <= 12 (from Table 3A fits):")
cc_lf12 = poly_coeffs(p_av_lf[0], p_av_lf[1]); cc_if12 = poly_coeffs(p_av_if[0], p_av_if[1])
lf12_pcts = []; if12_pcts = []
for d in ds12:
    m = (d['xs'] >= 0.30) & (d['xs'] <= 0.70)
    R_tot_lf = (d['M_A'][0] + vmap_av[d['A']]*(cc_lf12 @ d['M_A'])) / (d['M_D'][0] + vD_av_12*(cc_lf12 @ d['M_D']))
    R_tot_if = (d['M_AI'][0] + vmap_av[d['A']]*(cc_if12 @ d['M_AI'])) / (d['M_DI'][0] + vD_av_12*(cc_if12 @ d['M_DI']))
    s_on_lf = -float(np.polyfit(d['xs'][m], d['R_on'][m], 1)[0])
    s_t_lf  = -float(np.polyfit(d['xs'][m], R_tot_lf[m], 1)[0])
    s_on_if = -float(np.polyfit(d['xs'][m], d['R_on_IF'][m], 1)[0])
    s_t_if  = -float(np.polyfit(d['xs'][m], R_tot_if[m], 1)[0])
    if d['A'] >= 4:
        lf12_pcts.append(100.0 * s_on_lf / s_t_lf); if12_pcts.append(100.0 * s_on_if / s_t_if)
    print(f"    {d['name']:<8}: LF = {s_on_lf:.4f}/{s_t_lf:.4f} ({100*s_on_lf/s_t_lf:5.1f}% kin) | KP-IF = {s_on_if:.4f}/{s_t_if:.4f} ({100*s_on_if/s_t_if:5.1f}% kin)")
print(f"    Range for A=4..12 on same data (x,Q^2): LF = {min(lf12_pcts):.1f}%-{max(lf12_pcts):.1f}% vs. KP-IF = {min(if12_pcts):.1f}%-{max(if12_pcts):.1f}%")

# 3B: Full World Fit across all 14 datasets (N=198, A=3..197) — LF-specific budget
c_on_all = sum(profile_ds_chi2(d, d['R_on'])[0] for d in ds_objs)
vD_av = -2.0*(GMK_AV18[2][3] + 2.0*GMK_AV18[2][1]) / M_N_MeV
v_av_light = {A: -2.0*(GMK_AV18[A][3] + (A/(A-1.0))*GMK_AV18[A][1]) / M_N_MeV for A in [3,4,9,12]}
heavy_As = [27, 40, 56, 64, 108, 197]

def world_obj(params):
    cc = poly_coeffs(params[0], params[1])
    vh = {A: -params[2+idx] for idx, A in enumerate(heavy_As)}
    tot = 0.0
    for d in ds_objs:
        vA = v_av_light[d['A']] if d['A'] <= 12 else vh[d['A']]
        num = d['M_A'][0] + vA*(cc @ d['M_A'])
        den = d['M_D'][0] + vD_av*(cc @ d['M_D'])
        tot += profile_ds_chi2(d, num / den)[0]
    return tot

res_w = minimize(world_obj, [p_av_lf[0], p_av_lf[1], 0.21, 0.22, 0.25, 0.23, 0.27, 0.27], method='BFGS')
sig_w = hessian_1sigma(world_obj, res_w.x)
C_w, x0_w = float(res_w.x[0]), float(res_w.x[1]); x1_w = solve_x1_valSR(x0_w)
print(f"\n--- Table 3B: Full World Fit (14 datasets, N=198, A=3..197, Chosen Light-Front Baseline) ---")
print(f"  Pure LF on-shell (0 params): chi2 = {c_on_all:.2f} / 198 (chi2/N = {c_on_all/198:.3f})")
print(f"  Universal delta_f (8 params): chi2 = {res_w.fun:.2f} / 190 dof (chi2/dof = {res_w.fun/190:.3f}), Delta_chi2 = {c_on_all - res_w.fun:.2f}")
print(f"  Global universal shape: C = {C_w:.3f} +/- {sig_w[0]:.3f}, x0 = {x0_w:.4f} +/- {sig_w[1]:.4f}, x1(val SR) = {x1_w:.4f}")
assert c_on_all - res_w.fun > 1500.0 and res_w.fun < 140.0

cc_w = poly_coeffs(C_w, x0_w)
v_all = dict(v_av_light)
for idx, A in enumerate(heavy_As): v_all[A] = -float(res_w.x[2+idx])

print(f"\n  {'Dataset':<9} {'N':>2} | {'chi2_on':>7} -> {'chi2_off':>8} (a_off) | {'S_LF_on':>7} {'S_LF_Q5':>7} {'S_tot':>7} {'%kin':>6} {'%mod':>6} | {'-<v>_A':>7}")
lf_kin_A4_197 = []; lf_kin_xem = []; lf_kin_slac = []
for d in ds_objs:
    c_on, _ = profile_ds_chi2(d, d['R_on'])
    R_tot = (d['M_A'][0] + v_all[d['A']]*(cc_w @ d['M_A'])) / (d['M_D'][0] + vD_av*(cc_w @ d['M_D']))
    c_off, a_off = profile_ds_chi2(d, R_tot)
    m = (d['xs'] >= 0.30) & (d['xs'] <= 0.70)
    s_on = -float(np.polyfit(d['xs'][m], d['R_on'][m], 1)[0])
    s_q5 = -float(np.polyfit(d['xs'][m], d['R_on_q5'][m], 1)[0])
    s_tot = -float(np.polyfit(d['xs'][m], R_tot[m], 1)[0])
    pct_kin = 100.0 * s_on / s_tot
    if d['A'] >= 4:
        lf_kin_A4_197.append(pct_kin)
        if d['name'].startswith('XEM'): lf_kin_xem.append(pct_kin)
        else: lf_kin_slac.append(pct_kin)
    print(f"  {d['name']:<9} {len(d['xs']):>2} | {c_on:7.2f} -> {c_off:8.2f} ({a_off:.3f}) | {s_on:7.4f} {s_q5:7.4f} {s_tot:7.4f} {pct_kin:5.1f}% {100-pct_kin:5.1f}% | {-v_all[d['A']]:7.4f}")

print(f"  LF kinematic fraction range (A=4..197, 13 datasets): {min(lf_kin_A4_197):.1f}% to {max(lf_kin_A4_197):.1f}% "
      f"(JLab E03-103: {min(lf_kin_xem):.1f}%-{max(lf_kin_xem):.1f}%; SLAC E139: {min(lf_kin_slac):.1f}%-{max(lf_kin_slac):.1f}%)")
assert abs(min(lf_kin_A4_197) - 0.3) < 0.15 and abs(max(lf_kin_A4_197) - 14.6) < 0.15

# 3C: Out-of-sample predictions for JLab E12-10-008 (Karki et al. PRC 2023) & MARATHON (Abrams et al. 2024)
print("\n--- Out-of-Sample Validations (E12-10-008 12C/A ratios & MARATHON A=3 slopes) ---")
xk = np.linspace(0.30, 0.70, 41)
def pred_slope_A(A, vA, fy_override=None):
    ycL, fyL = fy_override if fy_override is not None else build_fy_LF(A)
    Rp = np.zeros_like(xk)
    for i, x in enumerate(xk):
        mA = ycL > x; xA = x/ycL[mA]; mD = ycD_LF > x; xD = x/ycD_LF[mD]
        num = np.trapezoid(fyL[mA]*F2N_NMC_av(xA, 5.0)*(1.0 + vA*eval_df(xA, C_w, x0_w)), ycL[mA])
        den = np.trapezoid(fyD_LF[mD]*F2N_NMC_av(xD, 5.0)*(1.0 + vD_av*eval_df(xD, C_w, x0_w)), ycD_LF[mD])
        Rp[i] = num / den
    return -float(np.polyfit(xk, Rp, 1)[0])

S_pred_light = {}
for A in [3, 4, 9, 10, 11, 12]:
    vA = -2.0*(GMK_AV18[A][3] + (A/(A-1.0))*GMK_AV18[A][1]) / M_N_MeV
    S_pred_light[A] = pred_slope_A(A, vA)

T_3H_gfmc = 16.967 * (T_h3 / anl_unpacked[3][2])
E_3H_gmk = 0.5*T_3H_gfmc + 0.367 + 2.0*2.8273
v_3H = -2.0*(E_3H_gmk + 1.5*T_3H_gfmc) / M_N_MeV
yc_3H, fy_3H = build_fy_LF(3, p_wk_override=(p_h3, wk_h3), BE_override=2.8273)
S_pred_3H = pred_slope_A(3, v_3H, fy_override=(yc_3H, fy_3H))

KARKI_DIFF = {9: (0.060, 0.019), 10: (0.030, 0.021), 11: (0.010, 0.021)}
print("  JLab E12-10-008 direct 12C/A relative slopes |dR_{12C/A}/dx| (Karki et al. PRC 2023 [2207.03850] Table I):")
for A, (obs, err) in KARKI_DIFF.items():
    pred_d = S_pred_light[12] - S_pred_light[A]
    z = (pred_d - obs) / err
    print(f"    12C/{A:2d}: pred = {pred_d:.4f} vs obs = {obs:.3f} +/- {err:.3f} (z = {z:+.2f} sigma)")
    assert abs(z) < 1.5

print("  MARATHON A=3 EMC slopes (Abrams et al. 2024 [2410.12099]):")
z_he3 = (S_pred_light[3] - 0.085) / 0.037
z_h3  = (S_pred_3H - 0.10) / 0.04
print(f"    3He/D: pred = {S_pred_light[3]:.4f} vs MARATHON = 0.085 +/- 0.037 (z = {z_he3:+.2f} sigma)")
print(f"    3H/D : pred = {S_pred_3H:.4f} vs MARATHON = 0.10 +/- 0.04 (z = {z_h3:+.2f} sigma)")
assert abs(z_he3) < 1.0 and abs(z_h3) < 1.0

print("\n" + "=" * 102)
print(f"ALL ASSERTIONS PASSED CLEANLY! Total runtime: {time.time() - t_start:.2f} s")
print("=" * 102)
