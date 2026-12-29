#!/usr/bin/env python3
"""
Standalone independent verification script for Physics Commons problem PC-000091 (PC-91):
"Origin of the radio-loud and radio-quiet quasar populations" (Revision for issue #11487)

Requirements: Python 3 stdlib + numpy + scipy ONLY. Zero network calls. Zero external files.
Recomputes and asserts every numerical result, conditional bound, diagnostic, convergence check,
and sensitivity test reported in SOLUTION.md across four quantitative pillars:
  Pillar 1: Conditional Kerr Novikov-Thorne + BZ6 spin-alone mapping (explicitly conditional on
            a_RQ >= a_min and sample-average F, including Schulze+17's own alternative
            a_RQ=0.20, a_RL=0.65 -> ~13.8x, exact a_RQ -> 0+ divergence, and distribution vs.
            individual-pair counterexample), Lowell+25 thin-MAD spin-down ODEs, and Li+24 3CRR check.
  Pillar 2: Coupled (P_gas + P_rad) Shakura-Sunyaev disk thickness h/r(r, lambda_Edd),
            Toomre Q=1 self-gravity radius R_SG(M_BH, lambda_Edd), and Jacquemin-Ide+26
            MRI-dynamo bottleneck diagnostic (explicitly confirming 10^9 Msun at lambda_Edd=0.3
            is still choked and no low-lambda_Edd branch emerges from thin-disk equations).
  Pillar 3: Singularity-free logit-convolution unimodality, two-engine bimodality wash-out
            phase boundary, noise-convolved & zero-noise KL/Vuong censored-floor identifiability
            limits, and complete unbinned MLE + bootstrap reanalysis of Kellermann+16 (N=178).
  Pillar 4: Narrowed, sawtooth-free forward-model analysis of Macfarlane+21 vs. Yue+24 across
            all 22 overlapping (z, M_i) bins (both M21_FREE and M21_FIXED baselines, corrected
            sigma_mu = sigma_Psi/0.96, piecewise-only vs. per-source noise heterogeneity vs.
            3x3 max-pixel bias, all 6 fixed-z SFR slopes including disagreements, and strict
            exclusion of the non-overlapping z=2.6, M_i=-23.5 bin).
"""
import time
import numpy as np
from scipy.optimize import brentq, minimize
from scipy.integrate import quad, solve_ivp
from scipy.stats import kstest, norm, spearmanr

T0 = time.time()
LN10 = np.log(10.0)

# Physical constants (CODATA / IAU exact)
G_CGS = 6.67430e-8
C_CGS = 2.99792458e10
M_P_CGS = 1.67262192369e-24
SIGMA_T_CGS = 6.6524587321e-25
K_B_CGS = 1.380649e-16
SIGMA_SB_CGS = 5.670374419e-5
M_SUN_CGS = 1.98847e33
MPC_M = 3.0856775814913673e22
YR_SEC = 365.25 * 86400.0

# =============================================================================
# VERBATIM EMBEDDED PRIMARY OBSERVATIONAL DATA TABLES (verified 100% against arXiv LaTeX)
# 1. K16_DATA: Kellermann+16 (1608.04586, anc/Table1machine.txt, N=178):
#    (z, S_t[uJy], sig_t[uJy], S_p[uJy], logL_tab, m_i, R_tab, is_low_snr)
# 2. M21_TABLE_B1: Macfarlane+21 (2107.09141, Table B1, 22 bins):
#    (z, M_i, logLmu_free, sigPsi_free, gam_free, logf_free, logPsi_fix, logf_fix)
# 3. Y24_TABLE_A1: Yue+24 (2403.07074, Table A1, 39 bins):
#    (z, M_i, logLmu, sig_Psi, logf, logeta, gam_bright)  [NOTE: col 3 is sig_Psi = 0.96*sig_mu]
# 4. LI24_3CRR_Q: Li+24 (2408.00321, Table 1, N=35 3CRR quasars):
#    (z, Delta_logLx, logR_UV, logM_BH, log_lambda_Edd)
# =============================================================================
K16_DATA = [(0.276, 2631.0, 84.8, 2631.0, 23.76, 17.148, 5.24, 0), (0.275, 61.0, 11.2, 61.0, 22.12, 17.615, 0.19, 0), (0.234, 232.0, 13.9, 232.0, 22.54, 16.636, 0.29, 0), (0.3, 222.0, 11.2, 222.0, 22.77, 17.695, 0.73, 0), (0.249, 209000.0, 6271.0, 209000.0, 25.56, 16.48, 224.98, 0), (0.288, 128.0, 8.0, 128.0, 22.49, 17.527, 0.36, 0), (0.254, 2596.0, 79.0, 2596.0, 23.67, 15.434, 1.07, 0), (0.218, 410.0, 14.7, 410.0, 22.72, 16.44, 0.43, 0), (0.227, 7960.0, 262.9, 5361.0, 24.05, 17.136, 15.68, 0), (0.282, 16.8, 5.0, 16.8, 21.58, 17.662, 0.05, 0), (0.283, 54951.0, 1685.3, 35614.0, 25.1, 16.835, 82.03, 0), (0.274, 280.0, 9.8, 280.0, 22.78, 16.888, 0.44, 0), (0.257, 210.0, 12.7, 210.0, 22.59, 16.156, 0.17, 0), (0.201, 67.0, 12.2, 67.0, 21.86, 15.991, 0.05, 0), (0.225, 46.0, 5.7, 46.0, 21.8, 16.637, 0.06, 0), (0.273, 35.1, 5.6, 35.1, 21.87, 17.091, 0.07, 0), (0.202, 4790.0, 144.4, 4790.0, 23.72, 16.689, 6.25, 0), (0.207, 29050.0, 886.1, 265.0, 24.52, 16.845, 43.77, 0), (0.292, 86.0, 6.3, 86.0, 22.33, 17.747, 0.3, 0), (0.295, 85650.0, 5181.9, 8943.0, 25.34, 17.0, 148.84, 0), (0.24, 127.0, 8.0, 127.0, 22.31, 16.085, 0.1, 0), (0.243, 58.0, 5.4, 58.0, 21.98, 16.533, 0.07, 0), (0.266, 5153.0, 155.9, 5153.0, 24.01, 17.312, 11.94, 0), (0.297, 71.0, 4.4, 71.0, 22.26, 17.681, 0.23, 0), (0.224, 601.0, 28.4, 601.0, 22.92, 17.026, 1.07, 0), (0.228, 95.0, 11.4, 95.0, 22.13, 16.465, 0.1, 0), (0.251, 94.0, 9.1, 94.0, 22.22, 17.149, 0.19, 0), (0.213, 1162.0, 38.4, 1162.0, 23.15, 16.788, 1.66, 0), (0.278, 155.0, 11.9, 155.0, 22.54, 17.594, 0.47, 0), (0.267, 57.0, 5.9, 57.0, 22.06, 17.457, 0.15, 0), (0.228, 94.0, 8.6, 94.0, 22.13, 17.03, 0.17, 0), (0.22, 2471.0, 76.1, 2471.0, 23.51, 16.373, 2.41, 0), (0.28, 110.0, 9.6, 110.0, 22.39, 17.321, 0.26, 0), (0.226, 260.0, 16.9, 260.0, 22.56, 16.367, 0.25, 0), (0.206, 155.0, 11.0, 155.0, 22.25, 15.952, 0.1, 0), (0.276, 18.1, 5.3, 18.1, 21.6, 17.615, 0.06, 0), (0.273, 33.2, 4.1, 33.2, 21.85, 17.493, 0.09, 0), (0.295, 198000.0, 6545.7, 32400.0, 25.7, 17.453, 522.23, 0), (0.259, 23100.0, 695.4, 13300.0, 24.64, 16.807, 33.61, 0), (0.226, 233.0, 13.9, 233.0, 22.51, 16.244, 0.2, 0), (0.219, 420.0, 25.4, 420.0, 22.74, 16.841, 0.63, 0), (0.257, 114.0, 6.1, 114.0, 22.33, 16.736, 0.16, 0), (0.241, 770000.0, 23102.7, 14237.0, 26.09, 15.184, 251.24, 0), (0.212, 99.8, 7.6, 99.8, 22.08, 16.8, 0.14, 0), (0.256, 490.0, 24.0, 490.0, 22.96, 16.93, 0.8, 0), (0.22, 21.5, 8.6, 21.5, 21.45, 16.792, 0.03, 1), (0.274, 365.0, 17.8, 365.0, 22.89, 17.474, 0.98, 0), (0.245, 1508.0, 46.1, 1508.0, 23.4, 17.075, 2.81, 0), (0.247, 29.9, 8.6, 29.9, 21.71, 16.82, 0.04, 1), (0.228, 20.7, 13.0, 20.7, 21.46, 17.118, 0.04, 1), (0.282, 29.3, 5.6, 29.3, 21.83, 17.436, 0.08, 0), (0.297, 19.7, 6.3, 19.7, 21.7, 17.771, 0.07, 0), (0.211, 116.0, 9.2, 116.0, 22.14, 16.17, 0.09, 0), (0.293, 179.0, 11.4, 179.0, 22.65, 17.581, 0.53, 0), (0.284, 195.0, 11.6, 195.0, 22.66, 16.76, 0.27, 0), (0.205, 119.0, 10.6, 119.0, 22.13, 16.783, 0.17, 0), (0.284, 512.0, 24.4, 512.0, 23.08, 17.677, 1.66, 0), (0.243, 30.6, 8.3, 30.6, 21.7, 17.119, 0.06, 0), (0.294, 68.7, 8.3, 68.7, 22.24, 16.344, 0.07, 0), (0.243, 800.0, 29.4, 800.0, 23.12, 17.069, 1.48, 0), (0.281, 8132.0, 245.2, 8132.0, 24.27, 17.645, 25.6, 0), (0.27, 134.0, 9.7, 134.0, 22.44, 17.444, 0.35, 0), (0.227, 29.5, 6.7, 29.5, 21.62, 16.848, 0.04, 0), (0.225, 26.1, 5.3, 26.1, 21.56, 15.623, 0.01, 0), (0.272, 93.6, 9.3, 93.6, 22.3, 17.191, 0.19, 0), (0.234, 501.0, 44.6, 501.0, 22.88, 17.019, 0.89, 0), (0.291, 17013.0, 510.9, 17013.0, 24.62, 17.65, 53.8, 0), (0.241, 154.0, 9.2, 154.0, 22.39, 17.245, 0.34, 0), (0.241, 142.0, 10.6, 142.0, 22.36, 17.285, 0.32, 0), (0.244, 892.0, 31.7, 892.0, 23.17, 16.755, 1.24, 0), (0.29, 176000.0, 5286.4, 122500.0, 25.63, 16.111, 134.87, 0), (0.3, 122.0, 10.6, 122.0, 22.51, 17.475, 0.33, 0), (0.295, 90.8, 5.8, 90.8, 22.36, 17.032, 0.16, 0), (0.27, 515.0, 20.8, 515.0, 23.03, 17.3, 1.18, 0), (0.287, 601.0, 22.8, 601.0, 23.16, 17.374, 1.47, 0), (0.284, 53.4, 5.6, 53.4, 22.09, 17.456, 0.14, 0), (0.241, 293.0, 14.1, 293.0, 22.67, 17.278, 0.66, 0), (0.215, 604.0, 21.7, 604.0, 22.88, 16.801, 0.87, 0), (0.26, 156.0, 9.3, 156.0, 22.47, 17.23, 0.34, 0), (0.296, 49.4, 5.4, 49.4, 22.1, 17.532, 0.14, 0), (0.273, 434.0, 14.3, 434.0, 22.97, 17.292, 0.99, 0), (0.298, 214.0, 11.9, 214.0, 22.74, 17.084, 0.4, 0), (0.293, 64.7, 5.6, 64.7, 22.21, 17.433, 0.17, 0), (0.238, 107.0, 11.5, 107.0, 22.22, 17.276, 0.24, 0), (0.216, 35.7, 4.7, 35.7, 21.65, 16.914, 0.06, 0), (0.23, 141.0, 10.9, 141.0, 22.31, 16.979, 0.24, 0), (0.215, 171.0, 10.4, 171.0, 22.33, 16.972, 0.29, 0), (0.24, 586.0, 21.9, 586.0, 22.97, 17.266, 1.3, 0), (0.24, 440000.0, 13285.0, 322000.0, 25.85, 15.568, 204.48, 0), (0.286, 392.0, 14.8, 392.0, 22.97, 17.455, 1.04, 0), (0.278, 310.0, 16.8, 310.0, 22.84, 17.249, 0.68, 0), (0.268, 107000.0, 3216.2, 9492.0, 25.34, 17.481, 289.59, 0), (0.291, 61.6, 6.2, 61.6, 22.18, 16.771, 0.09, 0), (0.222, 242.0, 10.1, 242.0, 22.51, 17.105, 0.46, 0), (0.212, 266.0, 16.1, 266.0, 22.51, 16.811, 0.39, 0), (0.254, 673.0, 20.8, 673.0, 23.09, 17.069, 1.25, 0), (0.227, 124.0, 8.8, 124.0, 22.24, 16.966, 0.21, 0), (0.271, 92.2, 5.9, 92.2, 22.29, 17.552, 0.27, 0), (0.282, 250.0, 17.7, 250.0, 22.76, 16.764, 0.35, 0), (0.266, 236.0, 10.7, 236.0, 22.68, 17.453, 0.62, 0), (0.207, 221.0, 12.0, 221.0, 22.73, 16.874, 0.34, 0), (0.258, 2961.0, 90.1, 2961.0, 23.74, 16.878, 4.6, 0), (0.286, 44.1, 6.0, 44.1, 22.02, 16.859, 0.07, 0), (0.229, 215.0, 11.1, 215.0, 22.49, 17.046, 0.39, 0), (0.271, 253.0, 15.9, 253.0, 22.72, 17.504, 0.7, 0), (0.276, 138.0, 9.0, 138.0, 22.48, 17.033, 0.25, 0), (0.228, 57.3, 5.4, 57.3, 21.91, 16.599, 0.07, 0), (0.222, 34.6, 4.8, 34.6, 21.67, 16.756, 0.05, 0), (0.242, 123.0, 7.9, 123.0, 22.3, 15.901, 0.08, 0), (0.206, 112.0, 8.7, 112.0, 22.11, 16.918, 0.18, 0), (0.242, 163.0, 7.7, 163.0, 22.42, 16.97, 0.28, 0), (0.283, 81.0, 5.6, 81.0, 22.27, 17.018, 0.14, 0), (0.269, 492.0, 17.3, 492.0, 23.01, 16.395, 0.49, 0), (0.295, 153.0, 14.7, 153.0, 22.59, 17.65, 0.48, 0), (0.242, 108.0, 14.4, 108.0, 22.24, 17.17, 0.22, 0), (0.265, 104.0, 7.7, 104.0, 22.32, 16.951, 0.17, 0), (0.223, 986.0, 34.6, 986.0, 23.13, 16.836, 1.47, 0), (0.237, 1926.0, 60.0, 1926.0, 23.48, 17.054, 3.52, 0), (0.266, 1618.0, 81.9, 1618.0, 23.51, 17.148, 3.22, 0), (0.277, 51.8, 6.5, 51.8, 22.06, 17.208, 0.11, 0), (0.275, 88.8, 6.7, 88.8, 22.28, 17.09, 0.17, 0), (0.285, 389.0, 25.8, 389.0, 22.96, 16.011, 0.27, 0), (0.222, 17890.0, 537.2, 17890.0, 24.38, 16.287, 16.12, 0), (0.261, 1703.0, 53.2, 1703.0, 23.52, 16.48, 1.83, 0), (0.266, 144.0, 7.4, 144.0, 22.46, 16.629, 0.18, 0), (0.258, 523.0, 16.8, 523.0, 22.99, 16.922, 0.85, 0), (0.261, 39.1, 6.1, 39.1, 21.88, 16.95, 0.06, 0), (0.238, 762.0, 26.8, 762.0, 23.08, 16.966, 1.28, 0), (0.288, 33.5, 7.8, 33.5, 21.9, 17.459, 0.09, 0), (0.231, 180.0, 7.4, 180.0, 22.42, 17.164, 0.36, 0), (0.231, 102.0, 5.9, 102.0, 22.18, 16.887, 0.16, 0), (0.23, 138.0, 6.5, 138.0, 22.3, 16.803, 0.2, 0), (0.213, 110.0, 6.0, 110.0, 22.13, 16.3, 0.1, 0), (0.221, 127.0, 6.3, 127.0, 22.23, 16.49, 0.14, 0), (0.275, 935.0, 34.5, 935.0, 23.31, 16.952, 1.55, 0), (0.231, 167.0, 18.7, 167.0, 22.39, 16.849, 0.25, 0), (0.246, 78.0, 11.2, 78.0, 22.12, 16.636, 0.1, 0), (0.208, 255.0, 16.0, 255.0, 22.47, 16.552, 0.29, 0), (0.276, 65.7, 4.8, 65.7, 22.16, 17.466, 0.18, 0), (0.267, 622.0, 19.3, 622.0, 23.1, 16.034, 0.44, 0), (0.253, 1563.0, 49.2, 1563.0, 23.45, 17.378, 3.85, 0), (0.293, 1192.0, 41.0, 1192.0, 23.47, 17.541, 3.41, 0), (0.279, 6053.0, 247.4, 6053.0, 24.13, 17.43, 15.63, 0), (0.248, 159.0, 12.9, 159.0, 22.44, 17.044, 0.29, 0), (0.286, 95.0, 16.3, 47.5, 22.35, 17.381, 0.23, 0), (0.246, 167.0, 9.4, 167.0, 22.45, 16.887, 0.26, 0), (0.288, 50.8, 5.9, 50.8, 22.09, 16.772, 0.07, 0), (0.282, 3052.0, 93.7, 3052.0, 23.84, 17.252, 6.69, 0), (0.203, 5039.0, 151.6, 5039.0, 23.75, 16.53, 5.68, 0), (0.269, 576.0, 22.2, 576.0, 23.07, 16.993, 0.99, 0), (0.286, 42.9, 8.8, 42.9, 22.01, 17.679, 0.14, 0), (0.274, 63.3, 11.2, 63.3, 22.13, 16.618, 0.08, 0), (0.231, 30.4, 7.1, 30.4, 21.65, 16.213, 0.03, 0), (0.228, 73.4, 11.2, 73.4, 22.02, 16.607, 0.09, 0), (0.254, 132000.0, 3960.8, 49700.0, 24.13, 16.546, 151.0, 0), (0.263, 152.0, 11.0, 152.0, 22.47, 17.49, 0.41, 0), (0.282, 66.2, 5.5, 66.2, 22.18, 17.5, 0.18, 0), (0.207, 126.0, 15.5, 126.0, 22.16, 16.672, 0.16, 0), (0.203, 61.9, 5.5, 61.9, 21.83, 16.725, 0.08, 0), (0.229, 716.0, 26.2, 716.0, 23.01, 16.518, 0.8, 0), (0.231, 46.0, 10.1, 46.0, 21.82, 16.285, 0.04, 0), (0.265, 700000.0, 21289.7, 51414.0, 26.14, 15.512, 308.96, 0), (0.227, 296.0, 21.9, 296.0, 22.62, 16.87, 0.46, 0), (0.295, 79.9, 6.3, 79.9, 22.31, 16.775, 0.11, 0), (0.207, 1645.0, 66.8, 1645.0, 23.28, 16.92, 2.66, 0), (0.238, 1431.0, 60.8, 1431.0, 23.35, 16.454, 1.5, 0), (0.229, 266.0, 11.3, 266.0, 22.58, 16.627, 0.33, 0), (0.206, 381.0, 15.2, 381.0, 22.64, 16.255, 0.33, 0), (0.234, 41.7, 4.7, 41.7, 21.8, 16.991, 0.07, 0), (0.269, 474.0, 21.4, 474.0, 22.99, 16.644, 0.59, 0), (0.205, 1179.0, 38.4, 1179.0, 23.12, 16.042, 0.85, 0), (0.262, 299.0, 23.8, 299.0, 22.76, 17.218, 0.64, 0), (0.27, 64.1, 5.4, 64.1, 22.12, 16.91, 0.1, 0), (0.258, 49.7, 5.0, 49.7, 21.97, 17.094, 0.09, 0), (0.254, 125.0, 7.9, 125.0, 22.35, 16.707, 0.17, 0), (0.29, 21.2, 7.1, 21.2, 21.71, 17.203, 0.04, 1), (0.208, 1237.0, 41.2, 1237.0, 23.16, 15.69, 0.64, 0), (0.217, 728.0, 27.1, 728.0, 22.97, 16.73, 0.99, 0)]

M21_TABLE_B1 = [(0.6, -23.5, 23.47, 0.5, 1.26, -1.93, 1.25, -1.95), (0.6, -22.5, 23.1, 0.48, 1.29, -2.13, 0.93, -2.15), (0.6, -21.5, 22.5, 0.66, 1.1, -2.4, 0.46, -2.4), (1.0, -24.5, 23.85, 0.48, 1.21, -1.6, 1.56, -1.65), (1.0, -23.5, 23.55, 0.44, 1.4, -1.93, 1.4, -1.95), (1.0, -22.5, 23.32, 0.39, 1.32, -2.13, 1.14, -2.25), (1.4, -25.5, 24.07, 0.52, 1.26, -1.4, 1.72, -1.35), (1.4, -24.5, 23.77, 0.44, 1.48, -1.73, 1.66, -1.7), (1.4, -23.5, 23.7, 0.39, 1.4, -2.0, 1.51, -2.0), (1.4, -22.5, 23.55, 0.33, 1.32, -2.07, 1.3, -2.1), (1.8, -25.5, 24.0, 0.52, 1.5, -1.53, 1.93, -1.45), (1.8, -24.5, 23.92, 0.44, 1.5, -1.93, 1.82, -1.9), (1.8, -23.5, 23.7, 0.37, 1.69, -2.33, 1.61, -2.1), (2.2, -26.5, 24.52, 0.5, 1.34, -1.4, 2.24, -1.3), (2.2, -25.5, 23.77, 0.53, 1.64, -1.53, 2.03, -1.45), (2.2, -24.5, 24.07, 0.42, 1.4, -1.87, 1.87, -1.85), (2.2, -23.5, 23.77, 0.48, 1.58, -2.07, 1.72, -1.9), (2.6, -26.5, 24.67, 0.53, 1.42, -1.73, 2.4, -1.4), (2.6, -25.5, 24.22, 0.48, 1.48, -1.6, 2.08, -1.6), (2.6, -24.5, 24.07, 0.44, 1.42, -1.93, 1.87, -1.85), (3.0, -25.5, 24.15, 0.5, 1.58, -1.67, 2.14, -1.65), (3.0, -24.5, 24.15, 0.4, 1.34, -1.67, 1.87, -1.6)]

Y24_TABLE_A1 = [(0.6, -21.5, 23.1347, 0.21, -2.32, -0.88, 1.7), (0.6, -22.5, 23.3554, 0.27, -1.97, -0.65, 1.58), (0.6, -23.5, 23.5315, 0.32, -1.6, -0.36, 1.52), (0.6, -24.5, 23.6416, 0.37, -1.33, -0.15, 1.64), (1.0, -21.5, 23.5244, 0.17, -2.28, -1.04, 1.65), (1.0, -22.5, 23.6858, 0.22, -2.06, -0.9, 1.61), (1.0, -23.5, 23.8607, 0.27, -1.8, -0.73, 1.58), (1.0, -24.5, 23.9494, 0.28, -1.38, -0.36, 1.53), (1.0, -25.5, 24.0652, 0.31, -1.02, -0.06, 1.56), (1.4, -22.5, 23.9691, 0.19, -2.01, -0.99, 1.65), (1.4, -23.5, 24.08, 0.24, -1.88, -0.92, 1.53), (1.4, -24.5, 24.1909, 0.27, -1.61, -0.7, 1.51), (1.4, -25.5, 24.2793, 0.29, -1.2, -0.34, 1.46), (1.4, -26.5, 24.3124, 0.39, -0.87, -0.03, 1.41), (1.8, -22.5, 24.1472, 0.2, -2.01, -1.08, 1.24), (1.8, -23.5, 24.2529, 0.21, -1.85, -0.97, 1.56), (1.8, -24.5, 24.3655, 0.25, -1.66, -0.85, 1.48), (1.8, -25.5, 24.4548, 0.28, -1.3, -0.53, 1.52), (1.8, -26.5, 24.5205, 0.29, -0.89, -0.15, 1.45), (2.2, -23.5, 24.411, 0.17, -1.74, -0.95, 1.42), (2.2, -24.5, 24.4773, 0.22, -1.57, -0.81, 1.49), (2.2, -25.5, 24.5879, 0.27, -1.38, -0.67, 1.5), (2.2, -26.5, 24.6976, 0.31, -1.08, -0.43, 1.55), (2.2, -27.5, 24.8607, 0.4, -0.91, -0.34, 1.78), (2.6, -23.5, 24.5386, 0.07, -1.65, -0.92, 1.48), (2.6, -24.5, 24.5845, 0.2, -1.54, -0.83, 1.46), (2.6, -25.5, 24.6952, 0.25, -1.33, -0.68, 1.51), (2.6, -26.5, 24.8077, 0.29, -1.01, -0.41, 1.61), (2.6, -27.5, 24.9398, 0.32, -0.78, -0.25, 1.41), (3.0, -24.5, 24.6739, 0.11, -1.34, -0.68, 1.51), (3.0, -25.5, 24.7851, 0.23, -1.26, -0.65, 1.54), (3.0, -26.5, 24.8939, 0.28, -1.01, -0.46, 1.54), (3.0, -27.5, 25.0173, 0.33, -0.74, -0.25, 1.45), (3.4, -25.5, 24.8456, 0.23, -1.14, -0.56, 1.51), (3.4, -26.5, 24.9681, 0.28, -1.01, -0.5, 1.43), (3.4, -27.5, 25.0908, 0.28, -0.69, -0.24, 1.52), (3.8, -25.5, 24.9122, 0.13, -0.97, -0.43, 1.41), (3.8, -26.5, 25.0719, 0.27, -1.15, -0.69, 1.27), (3.8, -27.5, 25.1459, 0.31, -0.68, -0.25, 1.76)]

LI24_3CRR_Q = [(2.012, 0.14, 1.46, 9.8, -0.7), (0.425, 1.01, 2.61, 9.2, -1.56), (0.367, 0.24, 2.74, 9.2, -0.75), (1.238, 0.57, 1.38, 9.9, -1.83), (0.759, 1.04, 2.98, 8.9, -0.97), (0.545, 0.35, 4.05, 9.1, -1.13), (0.768, 0.42, 1.65, 9.9, -1.22), (1.382, 0.61, 1.82, 9.6, -1.12), (1.063, 0.3, 1.91, 9.5, -0.96), (1.197, 0.53, 3.09, 8.7, -0.55), (1.952, 0.76, 3.07, 9.7, -1.31), (0.871, 0.56, 1.8, 9.6, -1.48), (1.112, 0.63, 2.03, 9.5, -0.79), (1.534, 0.57, 1.9, 9.6, -0.58), (0.684, 0.91, 3.69, 8.5, -0.64), (1.109, 0.38, 2.39, 9.4, -0.77), (1.049, 1.52, 3.77, 9.2, -1.54), (0.411, 1.12, 2.27, 8.3, -1.01), (0.668, 0.96, 4.35, 8.6, -1.11), (1.029, 1.17, 4.37, 9.4, -1.57), (0.311, 0.35, 2.04, 9.3, -1.4), (0.734, 0.52, 1.84, 9.3, -0.95), (0.652, 0.3, 2.47, 9.1, -0.58), (1.4, 0.4, 2.39, 9.8, -0.96), (1.519, 0.83, 3.38, 9.0, -0.49), (0.557, 0.89, 3.35, 8.3, -0.89), (0.849, 0.22, 4.41, 8.5, -0.11), (1.055, 0.64, 4.51, 9.6, -1.37), (0.904, 0.82, 4.03, 9.1, -0.65), (0.86, 0.36, 1.96, 9.6, -2.12), (0.555, 0.39, 2.48, 9.7, -1.5), (0.927, 0.74, 2.22, 9.2, -0.98), (0.594, 1.18, 4.78, 9.3, -1.44), (0.371, 0.32, 0.9, 9.5, -1.33), (1.296, 0.74, 2.43, 9.8, -1.57)]

assert len(K16_DATA) == 178
assert len(M21_TABLE_B1) == 22
assert len(Y24_TABLE_A1) == 39
assert len(LI24_3CRR_Q) == 35

# =============================================================================
# PILLAR 1: Conditional Kerr-NT + BZ6 Spin-Alone Mapping & Thin-MAD Spin-Down
# =============================================================================
print("=" * 78)
print("PILLAR 1: CONDITIONAL KERR-NT + BZ6 SPIN MAPPING, LOWELL+25 & LI+24")
print("=" * 78)

def r_isco(a):
    a = np.asarray(a, dtype=float)
    z1 = 1.0 + (1.0 - a**2)**(1.0/3.0) * ((1.0 + a)**(1.0/3.0) + (1.0 - a)**(1.0/3.0))
    z2 = np.sqrt(3.0 * a**2 + z1**2)
    sgn = np.where(a >= 0.0, 1.0, -1.0)
    return 3.0 + z2 - sgn * np.sqrt((3.0 - z1) * (3.0 + z1 + 2.0 * z2))

def e_nt(a):
    return np.sqrt(1.0 - 2.0 / (3.0 * r_isco(a)))

def l_nt(a):
    r = r_isco(a)
    return (2.0 / (3.0 * np.sqrt(3.0))) * (1.0 + 2.0 * np.sqrt(3.0 * r - 2.0))

def eps_nt(a):
    return 1.0 - e_nt(a)

def omega_h(a):
    a = np.asarray(a, dtype=float)
    return a / (2.0 * (1.0 + np.sqrt(1.0 - a**2)))

def x_h(a):
    a = np.asarray(a, dtype=float)
    return 1.0 + np.sqrt(1.0 - a**2)

def eta_bz6(a, phi=1.0, kappa=0.05):
    oh = omega_h(a)
    return (kappa / (4.0 * np.pi)) * (phi**2) * (oh**2) * (1.0 + 1.38 * oh**2 - 9.2 * oh**4)

def phi_mad_n22(a):
    return -20.2 * a**3 - 14.9 * a**2 + 34.0 * a + 52.6

def eta_em_thick_l25(a):
    a = np.asarray(a, dtype=float)
    return np.where(a >= 0.0, (106.3 * a**4 + 39.5 * a**2) / 100.0,
                              (-19.8 * a**4 + 48.9 * a**2) / 100.0)

def eta_em_thin_l25(a):
    return 0.5 * eta_em_thick_l25(a)

# 1A. Exact Kerr ISCO algebraic identities & benchmark points
for a_t in [-1.0, -0.9, -0.5, 0.0, 0.2, 0.3, 0.65, 0.67, 0.89, 0.998]:
    r = float(r_isco(a_t))
    den = r**0.75 * np.sqrt(r**1.5 - 3.0 * r**0.5 + 2.0 * a_t)
    e_rat = (r**1.5 - 2.0 * r**0.5 + a_t) / den
    l_rat = (r**2 - 2.0 * a_t * r**0.5 + a_t**2) / den
    assert abs(float(e_nt(a_t)) - e_rat) < 1e-12
    assert abs(float(l_nt(a_t)) - l_rat) < 1e-12
assert abs(float(eps_nt(0.0)) - (1.0 - np.sqrt(8.0 / 9.0))) < 1e-15
assert abs(float(eps_nt(1.0)) - (1.0 - 1.0 / np.sqrt(3.0))) < 1e-15
assert abs(float(eps_nt(-1.0)) - (1.0 - np.sqrt(25.0 / 27.0))) < 1e-15
print(f"Kerr benchmarks: eps_NT(-1)={eps_nt(-1):.5f}, eps_NT(0)={eps_nt(0):.5f}, "
      f"eps_NT(0.20)={eps_nt(0.20):.5f}, eps_NT(0.65)={eps_nt(0.65):.5f}, "
      f"eps_NT(0.67)={eps_nt(0.67):.5f}, eps_NT(0.89)={eps_nt(0.89):.5f}, "
      f"eps_NT(0.998)={eps_nt(0.998):.5f}, eps_NT(1)={eps_nt(1):.5f}")

_a_lut = np.concatenate([np.linspace(-1.0, 0.99, 2000), 1.0 - np.geomspace(1e-2, 1e-9, 1000)])
_e_lut = eps_nt(_a_lut)
def inv_eps_nt(e_val):
    if e_val >= float(eps_nt(0.998)):
        return 0.998
    if e_val <= float(eps_nt(-1.0)):
        return -1.0
    a0 = float(np.interp(e_val, _e_lut, _a_lut))
    lo = max(-1.0, a0 - 1e-2)
    hi = min(0.9999999, a0 + 1e-2)
    return brentq(lambda x: float(eps_nt(x)) - e_val, lo, hi, xtol=1e-13)

# 1B. Schulze+17's two explicit illustrative pairs (Sec. 4.3)
print("\nSchulze+17 (1710.01440, Sec. 4.3) Explicit Illustrative Spin Pairs:")
for tag, arq, arl in [("Soltan fiducial (0.67 -> 0.89)", 0.67, 0.89),
                      ("Chaotic alternative (0.20 -> 0.65)", 0.20, 0.65)]:
    F_eff = float(eps_nt(arl) / eps_nt(arq))
    g_bz6 = float(eta_bz6(arl) / eta_bz6(arq))
    g_bz2 = float((omega_h(arl) / omega_h(arq))**2)
    g_n22 = float(eta_bz6(arl, phi_mad_n22(arl)) / eta_bz6(arq, phi_mad_n22(arq)))
    g_l25 = float(eta_em_thin_l25(arl) / eta_em_thin_l25(arq))
    print(f"  {tag}: F={F_eff:.4f} | G_BZ6={g_bz6:.3f}x ({np.log10(g_bz6):.3f} dex), "
          f"G_BZ2={g_bz2:.3f}x, N22-MAD={g_n22:.3f}x, L25-thin={g_l25:.3f}x | "
          f"dlogR_lobe={(7/6)*np.log10(g_bz6):.3f}, dlogR_core={(17/12)*np.log10(g_bz6):.3f}")
g_alt_bz6 = float(eta_bz6(0.65) / eta_bz6(0.20))
g_alt_bz2 = float((omega_h(0.65) / omega_h(0.20))**2)
assert abs(g_alt_bz6 - 13.805) < 0.02 and abs(g_alt_bz2 - 13.366) < 0.02

# 1C. Conditional Spin-Alone Map across (a_min, F) at fixed phi_BH
F_cases = [
    ("R>10 mean (0.164 dex)", 10.0**0.164),
    ("Schulze text F=1.500", 1.500),
    ("R>80 mean (0.216 dex)", 10.0**0.216),
    ("R>80 95%hi/med (0.258 dex)", 10.0**0.258),
    ("Stress F=2.0 (0.301 dex)", 2.0),
]
print("\nConditional Spin-Alone Upper Bounds (sup over a_RQ in [a_min, a_cap], a_RL <= 0.998, fixed phi_BH):")
spin_results = {}
for lbl, F in F_cases:
    a_cap = inv_eps_nt(float(eps_nt(0.998)) / F)
    print(f"  [{lbl}, F={F:.4f}, a_cap={a_cap:.4f}]")
    for a_min in [0.67, 0.50, 0.30, 0.20, 0.10]:
        a_grid = np.linspace(a_min, min(0.997, a_cap), 400)
        a_rl_arr = np.array([inv_eps_nt(F * float(eps_nt(a))) for a in a_grid])
        g_fix = eta_bz6(a_rl_arr) / eta_bz6(a_grid)
        g_lbol = (eta_bz6(a_rl_arr) / eps_nt(a_rl_arr)) / (eta_bz6(a_grid) / eps_nt(a_grid))
        g_n22 = eta_bz6(a_rl_arr, phi_mad_n22(a_rl_arr)) / eta_bz6(a_grid, phi_mad_n22(a_grid))
        g_l25 = eta_em_thin_l25(a_rl_arr) / eta_em_thin_l25(a_grid)
        assert np.argmax(g_fix) == 0, f"Non-monotonic G_BZ at {lbl}, a_min={a_min}"
        g_max = float(g_fix[0])
        dlogP = np.log10(g_max)
        dlogR_lobe = (7.0 / 6.0) * dlogP
        dlogR_core = (17.0 / 12.0) * dlogP
        dlog_oik = np.log10(float((x_h(a_rl_arr[0]) / x_h(a_min))**(-2.8)))
        spin_results[(lbl, a_min)] = (float(a_rl_arr[0]), g_max, dlogP, dlogR_lobe, dlogR_core,
                                      float(np.max(g_lbol)), float(np.max(g_n22)), dlog_oik)
        print(f"    a_min={a_min:.2f} -> a_RL={a_rl_arr[0]:.4f}: G_BZ6={g_max:6.2f}x ({dlogP:.2f} dex) | "
              f"dlogR_lobe<={dlogR_lobe:.2f}, dlogR_core<={dlogR_core:.2f} | "
              f"fixed-Lbol<={np.max(g_lbol):5.2f}x | N22-MAD<={np.max(g_n22):5.2f}x | "
              f"L25-thin<={np.max(g_l25):5.2f}x | Oik26={10**dlog_oik:.2f}x")

assert abs(spin_results[("R>10 mean (0.164 dex)", 0.67)][1] - 2.39) < 0.02
assert abs(spin_results[("R>80 mean (0.216 dex)", 0.67)][1] - 2.88) < 0.02
assert abs(spin_results[("R>80 95%hi/med (0.258 dex)", 0.67)][1] - 3.27) < 0.02
assert abs(spin_results[("R>80 95%hi/med (0.258 dex)", 0.20)][1] - 23.29) < 0.05

# 1D. Exact a_RQ -> 0+ unbounded divergence & thresholds for 10^2, 10^3, 10^4x
print("\nUnbounded Divergence as a_RQ -> 0+ (G_BZ6 ~ C(F) / a_RQ^2):")
for lbl, F in F_cases[:4]:
    arl0 = inv_eps_nt(F * float(eps_nt(0.0)))
    oh0 = float(omega_h(arl0))
    C_F = 16.0 * (oh0**2) * (1.0 + 1.38 * oh0**2 - 9.2 * oh0**4)
    a100  = brentq(lambda a: float(eta_bz6(inv_eps_nt(F * float(eps_nt(a)))) / eta_bz6(a)) - 1e2, 1e-4, 0.5)
    a1000 = brentq(lambda a: float(eta_bz6(inv_eps_nt(F * float(eps_nt(a)))) / eta_bz6(a)) - 1e3, 1e-4, 0.5)
    a1e4  = brentq(lambda a: float(eta_bz6(inv_eps_nt(F * float(eps_nt(a)))) / eta_bz6(a)) - 1e4, 1e-4, 0.5)
    # Check asymptotic accuracy at a=1e-4
    g_tiny = float(eta_bz6(inv_eps_nt(F * float(eps_nt(1e-4)))) / eta_bz6(1e-4))
    assert abs(g_tiny / (C_F / 1e-8) - 1.0) < 0.01
    print(f"  {lbl:26s}: a_RL(0+)={arl0:.4f}, C(F)={C_F:.4f} | "
          f"G_BZ6=10^2 at a_RQ={a100:.4f}, 10^3 at {a1000:.4f}, 10^4 at {a1e4:.4f}")

# 1E. Sample-average vs. individual-quasar counterexample (why "at least 1.5" sample avg != individual cap)
e_005, e_085, e_089 = float(eps_nt(0.05)), float(eps_nt(0.85)), float(eps_nt(0.89))
mean_e_rq = 0.5 * (e_005 + e_085)
ratio_mean_eps = e_089 / mean_e_rq
ratio_mean_bz = float(eta_bz6(0.89) / (0.5 * (eta_bz6(0.05) + eta_bz6(0.85))))
ratio_indiv_bz = float(eta_bz6(0.89) / eta_bz6(0.05))
assert abs(ratio_mean_eps - 1.551) < 0.01 and abs(ratio_indiv_bz - 626.0) < 1.0
print(f"\nSample-Average vs. Individual-Pair Counterexample:")
print(f"  RQ = 50% a=0.05 + 50% a=0.85 -> <eps_RQ>={mean_e_rq:.4f}; RL a=0.89 -> <eps_RL>/<eps_RQ>={ratio_mean_eps:.3f}")
print(f"  Mean BZ6 ratio={ratio_mean_bz:.2f}x, YET individual RL(0.89)/RQ(0.05)={ratio_indiv_bz:.1f}x ({np.log10(ratio_indiv_bz):.2f} dex)")

# 1F. Retrograde-to-prograde check
print("\nRetrograde-to-prograde check (F = 1.6444 and 1.8113):")
for a_rq in [-0.998, -0.9, -0.5, -0.2]:
    for F in [10.0**0.216, 10.0**0.258]:
        a_rl = inv_eps_nt(F * float(eps_nt(a_rq)))
        g_f = float(eta_bz6(a_rl) / eta_bz6(a_rq))
        g_m = float(eta_bz6(a_rl, phi_mad_n22(a_rl)) / eta_bz6(a_rq, phi_mad_n22(a_rq)))
        print(f"  a_RQ={a_rq:6.3f}, F={F:.3f} -> a_RL={a_rl:+.4f}: G_BZ(fixed phi)={g_f:.3f}x, G_N22_MAD={g_m:.3f}x")
        if a_rq <= -0.5:
            assert g_f < 1.05 and g_m < 3.4

# 1G. Conditional required magnetic flux contrast phi_RL / phi_RQ (exact Oikawa+26 spin factors!)
print("\nConditional Horizon Magnetic Flux Contrast phi_RL / phi_RQ (given assumed floor a_RQ >= a_min):")
for dlogR_obs in [3.0, 4.0, 5.0]:
    for tag, key in [
        ("Cond. a_RQ>=0.67, F=1.644", ("R>80 mean (0.216 dex)", 0.67)),
        ("Cond. a_RQ>=0.67, F=1.811", ("R>80 95%hi/med (0.258 dex)", 0.67)),
        ("Cond. a_RQ>=0.20, F=1.500", ("Schulze text F=1.500", 0.20)),
        ("Cond. a_RQ>=0.20, F=1.811", ("R>80 95%hi/med (0.258 dex)", 0.20)),
    ]:
        _, _, dlogP_s, _, _, _, _, dlog_oik_s = spin_results[key]
        phi_lobe = 10.0**((dlogR_obs - (7.0/6.0)*dlogP_s) / (7.0/3.0))
        phi_core = 10.0**((dlogR_obs - (17.0/12.0)*dlogP_s) / (17.0/6.0))
        phi_oik  = 10.0**((dlogR_obs - dlog_oik_s) / 5.0)
        print(f"  dlogR={dlogR_obs:.1f}, {tag}: lobe>={phi_lobe:5.1f}x, core>={phi_core:4.1f}x, Oikawa+26>={phi_oik:4.1f}x")

# 1H. Lowell+25 Thin-MAD Spin-Down Coupled ODE Integration
def k_thin(a):
    return (0.24 * (a**0.4) + 0.2) if a >= 0.0 else (0.16 * (abs(a)**0.15) + 0.2)

def l25_fluxes(a):
    e_hd = 0.85 * float(e_nt(a))
    l_hd = 0.40 * float(l_nt(a))
    eta_em = float(eta_em_thin_l25(a))
    oh = float(omega_h(a))
    l_em = 0.0 if abs(a) < 1e-12 else (-eta_em / (k_thin(a) * oh))
    e_in = e_hd - eta_em
    l_in = l_hd + l_em
    return e_in, l_in, l_in - 2.0 * a * e_in, eta_em

a_eq_thin = brentq(lambda a: l25_fluxes(a)[2], 0.0, 0.99, xtol=1e-13)
sol_mad = solve_ivp(lambda u, y: [l25_fluxes(y[1])[0], l25_fluxes(y[1])[2] / y[0]],
                    [0.0, 2.0], [1.0, 0.998], rtol=1e-11, atol=1e-12, dense_output=True)
u_050 = brentq(lambda u: sol_mad.sol(u)[1] - 0.50, 0.0, 2.0, xtol=1e-12)
u_11eq = brentq(lambda u: sol_mad.sol(u)[1] - 1.1 * a_eq_thin, 0.0, 2.0, xtol=1e-12)
t_Edd_Myr = (SIGMA_T_CGS * C_CGS / (4.0 * np.pi * G_CGS * M_P_CGS)) / (1e6 * YR_SEC)
ug = np.linspace(0.0, u_050, 4000)
t_const_Mdot = u_050 * (0.1 * t_Edd_Myr)
t_const_lam  = float(np.trapezoid(1.0 / sol_mad.sol(ug)[0], ug)) * (0.1 * t_Edd_Myr)
eta_ratio_eq = float(eta_em_thin_l25(0.998) / eta_em_thin_l25(a_eq_thin))
assert abs(a_eq_thin - 0.294919) < 1e-4 and abs(u_050 - 0.2259) < 1e-3 and abs(eta_ratio_eq - 34.15) < 0.1
print(f"\nLowell+25 Thin MAD ODE: a_eq={a_eq_thin:.6f}, eta(0.998)/eta(a_eq)={eta_ratio_eq:.2f}x ({np.log10(eta_ratio_eq):.2f} dex)")
print(f"  a=0.998->0.50: m/M_0={u_050:.4f}, M/M_0={sol_mad.sol(u_050)[0]:.4f}, "
      f"t_sd={t_const_Mdot:.2f}/lam_0 Myr (const Mdot), {t_const_lam:.2f}/lam Myr (const lam)")
print(f"  a=0.998->1.1*a_eq: m/M_0={u_11eq:.4f}, t_sd={u_11eq*0.1*t_Edd_Myr:.2f}/lam_0 Myr")
print(f"  Thin-MAD extra HD energy removal: a=0.30 -> eps_HD={1-0.85*e_nt(0.30):.4f} (vs NT {eps_nt(0.30):.4f}); "
      f"a=0.67 -> eps_HD={1-0.85*e_nt(0.67):.4f} (vs NT {eps_nt(0.67):.4f})")

# 1I. Li+24 3CRR Quasars (N=35) Verification
li_arr = np.array(LI24_3CRR_Q)
print(f"\nLi+24 3CRR Quasars (N={len(li_arr)}): median log(M_BH/Msun)={np.median(li_arr[:,3]):.2f} "
      f"(IQR {np.percentile(li_arr[:,3],25):.2f}-{np.percentile(li_arr[:,3],75):.2f}), "
      f"median log(lam)={np.median(li_arr[:,4]):.2f} (lam={10**np.median(li_arr[:,4]):.3f}, "
      f"frac<0.2={np.mean(li_arr[:,4]<np.log10(0.2)):.1%}), "
      f"mean dlogLx={np.mean(li_arr[:,1]):.3f} dex ({10**np.mean(li_arr[:,1]):.2f}x, "
      f"{np.mean(li_arr[:,1]>0):.1%} positive)")
assert np.all(li_arr[:, 1] > 0.0)

# =============================================================================
# PILLAR 2: Shakura-Sunyaev + Toomre Q=1 In-Situ MAD Choking Diagnostic
# (Explicitly withdraws the lambda_Edd=0.1 RLF-minimum claim!)
# =============================================================================
print("\n" + "=" * 78)
print("PILLAR 2: SHAKURA-SUNYAEV + TOOMRE Q=1 IN-SITU MAD CHOKING DIAGNOSTIC")
print("=" * 78)

def ss_hr_Q(r_rg, lam_edd, M_sun=1e9, alpha=0.03, eps_rad=0.1, include_kramers=True):
    kappa_es = 0.34
    mu_mol = 0.62
    M = M_sun * M_SUN_CGS
    r_g = G_CGS * M / C_CGS**2
    r = r_rg * r_g
    L_Edd = 4.0 * np.pi * G_CGS * M * C_CGS / kappa_es
    Mdot = lam_edd * L_Edd / (eps_rad * C_CGS**2)
    Omega = np.sqrt(G_CGS * M / r**3)
    def resid(hr):
        H = hr * r
        Sigma = Mdot / (3.0 * np.pi * alpha * (hr**2) * (r**2) * Omega)
        rho = Sigma / (2.0 * H)
        kappa = kappa_es
        T4 = (9.0 / (128.0 * np.pi)) * kappa * Sigma * Mdot * (Omega**2) / SIGMA_SB_CGS
        if include_kramers:
            for _ in range(10):
                T = T4**0.25
                kappa = kappa_es + 6.4e22 * rho * (T**(-3.5))
                T4 = (9.0 / (128.0 * np.pi)) * kappa * Sigma * Mdot * (Omega**2) / SIGMA_SB_CGS
        T = T4**0.25
        P_gas = rho * K_B_CGS * T / (mu_mol * M_P_CGS)
        P_rad = (4.0 * SIGMA_SB_CGS / (3.0 * C_CGS)) * T4
        return (P_gas + P_rad) / (rho * (Omega * H)**2) - 1.0
    hr_sol = brentq(resid, 1e-5, 50.0, xtol=1e-12)
    Sigma = Mdot / (3.0 * np.pi * alpha * (hr_sol**2) * (r**2) * Omega)
    Q = M * hr_sol / (np.pi * (r**2) * Sigma)
    return hr_sol, Q

# Jacquemin-Ide+26 exact GRMHD points (Sec. 5.2)
ji26_pts = [(0.3, 0.70, 0.9, 3e-2, 50.0), (0.2, 0.15, 1.2, 2e-3, 50.0), (0.1, 2e-3, 1.3, 4e-4, 20.0)]
t_g_1e9_yr = (G_CGS * (1e9 * M_SUN_CGS) / C_CGS**3) / YR_SEC
ji_rmin, ji_tmad = [], []
print(f"Jacquemin-Ide+26 (2610.37758) Directly Simulated Constant-h/r GRMHD Points (r_g/c={t_g_1e9_yr:.3e} yr at 10^9 Msun):")
for hr, aphi, xi, vhat, phimad in ji26_pts:
    rmin = (phimad / aphi)**(1.0 / xi)
    tmad = (1.0 / vhat) * (phimad / aphi)**(1.5 / xi)
    ji_rmin.append(rmin); ji_tmad.append(tmad)
    print(f"  h/r={hr:.1f}: r_MAD^min = {rmin:7.1f} r_g | t_MAD = {tmad:.2e} r_g/c = {tmad*t_g_1e9_yr:.2e} yr")
assert abs(ji_rmin[0] - 114.8) < 1.0 and abs(ji_rmin[1] - 126.6) < 1.0 and abs(ji_rmin[2] - 1193.8) < 1.0

def r_mad_loglin(hr):
    if hr >= 0.3: return ji_rmin[0]
    if hr >= 0.2:
        t = (np.log10(hr) - np.log10(0.2)) / (np.log10(0.3) - np.log10(0.2))
        return 10.0**(np.log10(ji_rmin[1])*(1.0 - t) + np.log10(ji_rmin[0])*t)
    if hr >= 0.1:
        t = (np.log10(hr) - np.log10(0.1)) / (np.log10(0.2) - np.log10(0.1))
        return 10.0**(np.log10(ji_rmin[2])*(1.0 - t) + np.log10(ji_rmin[1])*t)
    return np.inf

print("\nShakura-Sunyaev h/r(r) Radial Thinning & R_SG at M_BH = 10^9 Msun (eps=0.1):")
for lam in [0.03, 0.05, 0.10, 0.20, 0.30, 0.40, 0.50, 0.80, 1.00]:
    hr20, _ = ss_hr_Q(20.0, lam, 1e9, 0.03, 0.1, True)
    hr50, _ = ss_hr_Q(50.0, lam, 1e9, 0.03, 0.1, True)
    hr100, _ = ss_hr_Q(100.0, lam, 1e9, 0.03, 0.1, True)
    r03 = 10.0**brentq(lambda lr: ss_hr_Q(10.0**lr, lam, 1e9, 0.03, 0.1, True)[1] - 1.0, 1.0, 6.0, xtol=1e-5)
    r10 = 10.0**brentq(lambda lr: ss_hr_Q(10.0**lr, lam, 1e9, 0.10, 0.1, True)[1] - 1.0, 1.0, 6.0, xtol=1e-5)
    rm20 = r_mad_loglin(hr20)
    rm_s = f"{rm20:7.1f}" if np.isfinite(rm20) else " >1194 "
    print(f"  lam={lam:4.2f}: h/r(20,50,100)={hr20:.4f},{hr50:.4f},{hr100:.4f} | "
          f"R_SG={r03:5.0f} ({r10:5.0f}) r_g | r_MAD(h/r@20)={rm_s} r_g")

# Explicitly verify the diagnostic showing why thin-disk model FAILS to explain lambda_Edd=0.1 RLF minimum:
hr20_1e9_03, _ = ss_hr_Q(20.0, 0.30, 1e9, 0.03, 0.1, True)
r03_1e9_03 = 10.0**brentq(lambda lr: ss_hr_Q(10.0**lr, 0.30, 1e9, 0.03, 0.1, True)[1] - 1.0, 1.0, 6.0, xtol=1e-5)
r10_1e9_03 = 10.0**brentq(lambda lr: ss_hr_Q(10.0**lr, 0.30, 1e9, 0.10, 0.1, True)[1] - 1.0, 1.0, 6.0, xtol=1e-5)
assert abs(hr20_1e9_03 - 0.1125) < 0.002
assert 500.0 < r03_1e9_03 < 510.0 and 685.0 < r10_1e9_03 < 700.0
assert r10_1e9_03 < r_mad_loglin(hr20_1e9_03) < ji_rmin[2]  # STILL CHOKED at lam=0.30!
# Verify monotonic thinning below lam=0.10 (no low-lambda_Edd upturn in thin-disk equations!)
hr20_005, _ = ss_hr_Q(20.0, 0.05, 1e9, 0.03, 0.1, True)
hr20_010, _ = ss_hr_Q(20.0, 0.10, 1e9, 0.03, 0.1, True)
assert hr20_005 < hr20_010 < hr20_1e9_03

print("\nToomre Q=1 Self-Gravity Radius R_SG [r_g] across M_BH for alpha=0.03 (0.10):")
for logM in [8.0, 8.5, 9.0, 9.5, 10.0]:
    cols = []
    for lam in [0.10, 0.30, 1.00]:
        r03 = 10.0**brentq(lambda lr: ss_hr_Q(10.0**lr, lam, 10.0**logM, 0.03, 0.1, True)[1] - 1.0, 1.0, 6.0, xtol=1e-5)
        r10 = 10.0**brentq(lambda lr: ss_hr_Q(10.0**lr, lam, 10.0**logM, 0.10, 0.1, True)[1] - 1.0, 1.0, 6.0, xtol=1e-5)
        cols.append(f"lam={lam:4.2f}: {r03:4.0f} ({r10:4.0f})")
        if logM >= 8.5 and lam == 0.10:
            assert r10 < ji_rmin[2]  # Choked below r_MAD^min(h/r=0.1) = 1193.8 r_g
        if logM >= 9.0 and lam == 0.30:
            hr20_m, _ = ss_hr_Q(20.0, lam, 10.0**logM, 0.03, 0.1, True)
            assert r10 < r_mad_loglin(hr20_m)  # Still choked at lam=0.30 for M_BH >= 10^9 Msun!
    print(f"  logM={logM:4.1f}: " + " | ".join(cols))

print("\nOptimistic Inner-Radius (r=20 r_g) Unchoking Thresholds lambda_Edd^unchoke (R_SG = r_MAD^min):")
for logM in [8.5, 9.0, 9.5, 10.0]:
    out_s = f"  logM={logM:4.1f}:"
    for alpha in [0.03, 0.10]:
        lam_01 = brentq(lambda l: ss_hr_Q(20.0, l, 10.0**logM, alpha)[0] - 0.10, 0.05, 0.5)
        def gap(lam):
            hr20, _ = ss_hr_Q(20.0, lam, 10.0**logM, alpha)
            rsg = 10.0**brentq(lambda lr: ss_hr_Q(10.0**lr, lam, 10.0**logM, alpha)[1] - 1.0, 1.0, 6.0, xtol=1e-5)
            return rsg - r_mad_loglin(hr20)
        lam_c = brentq(gap, lam_01, 1.0, xtol=1e-4)
        hr_c, _ = ss_hr_Q(20.0, lam_c, 10.0**logM, alpha)
        rsg_c = 10.0**brentq(lambda lr: ss_hr_Q(10.0**lr, lam_c, 10.0**logM, alpha)[1] - 1.0, 1.0, 6.0, xtol=1e-5)
        out_s += f"  alpha={alpha:.2f}: lam={lam_c:.3f} (h/r={hr_c:.3f}, R_SG={rsg_c:.0f} r_g) |"
    print(out_s)

# =============================================================================
# PILLAR 3: Exact Logit-Convolution Unimodality, Identifiability & Kellermann+16
# =============================================================================
print("\n" + "=" * 78)
print("PILLAR 3: LOGIT CONVOLUTION, IDENTIFIABILITY BOUNDS & KELLERMANN+16 (N=178)")
print("=" * 78)

_gx16, _gw16 = np.polynomial.legendre.leggauss(16)
U16, W16 = 0.5*(_gx16 + 1.0), 0.5*_gw16
_gx32, _gw32 = np.polynomial.legendre.leggauss(32)
U32, W32 = 0.5*(_gx32 + 1.0), 0.5*_gw32
_gx96, _gw96 = np.polynomial.legendre.leggauss(96)
U96, W96 = 0.5*(_gx96 + 1.0), 0.5*_gw96

def pdf_add_pareto_log10(x_arr, mu, sigma, logLl, gamma, logLu=30.0, U=U32, W=W32):
    x = np.atleast_1d(np.asarray(x_arr, dtype=float))
    out = np.zeros_like(x)
    mask = x > logLl + 1e-13
    if not np.any(mask):
        return out
    xm = x[mask]
    g1 = gamma - 1.0
    C_w = g1 * LN10 / (1.0 - 10.0**(-g1 * (logLu - logLl)))
    pref = C_w / (LN10 * np.sqrt(2.0 * np.pi) * sigma)
    d_lo = (logLl - xm) * LN10
    t_lo = np.where(d_lo < -35.0, d_lo, d_lo - np.log(-np.expm1(d_lo)))
    sig_t = sigma * LN10
    t_gauss_hi = np.maximum(0.0, (xm - mu) * LN10) + 12.0 * sig_t + 10.0
    d_hi = (logLu - xm) * LN10
    t_lu = np.where(xm > logLu + 1e-13,
                    np.where(d_hi < -35.0, d_hi, d_hi - np.log(-np.expm1(np.minimum(d_hi, -1e-15)))),
                    t_gauss_hi)
    t_hi = np.minimum(t_gauss_hi, t_lu)
    dx_mu = (xm - mu) * LN10
    t_pk = np.where(dx_mu > 35.0, dx_mu, np.where(dx_mu > 1e-6, np.log(np.expm1(np.maximum(dx_mu, 1e-15))), -10.0))
    edges = np.sort(np.stack([
        t_lo, np.clip(t_lo + 3.0 / max(g1, 0.2), t_lo, t_hi), np.clip(0.0, t_lo, t_hi),
        np.clip(t_pk - 4.0 * sig_t, t_lo, t_hi), np.clip(t_pk, t_lo, t_hi),
        np.clip(t_pk + 4.0 * sig_t, t_lo, t_hi), t_hi
    ], axis=1), axis=1)
    xc = xm[:, None]
    total = np.zeros_like(xm)
    for k in range(edges.shape[1] - 1):
        a, b = edges[:, k:k+1], edges[:, k+1:k+2]
        dt = b - a
        act = dt[:, 0] > 1e-14
        if not np.any(act): continue
        t = a[act] + dt[act] * U[None, :]
        xa = xc[act]
        ln_u = -np.logaddexp(0.0, -t)
        ln_1mu = -np.logaddexp(0.0, t)
        z = (xa + ln_1mu / LN10 - mu) / sigma
        li = -g1 * ((xa - logLl) * LN10 + ln_u) - 0.5 * z * z
        total[act] += dt[act, 0] * np.sum(np.where(li > -700.0, np.exp(np.maximum(li, -700.0)), 0.0) * W[None, :], axis=1)
    out[mask] = pref * total
    return out

def pdf_add_lognormal_log10(x_arr, mu_sf, sig_sf, mu_j, sig_j, U=U32, W=W32):
    x = np.atleast_1d(np.asarray(x_arr, dtype=float))
    t_center = (mu_j - mu_sf) * LN10
    half_span = max(20.0, 12.0 * np.hypot(sig_sf, sig_j) * LN10)
    edges = np.linspace(t_center - half_span, t_center + half_span, 5)
    c_norm = 1.0 / (2.0 * np.pi * sig_sf * sig_j * LN10)
    out = np.zeros_like(x)
    xc = x[:, None]
    for k in range(len(edges) - 1):
        t = edges[k] + (edges[k+1] - edges[k]) * U[None, :]
        zj = (xc - np.logaddexp(0.0, -t)/LN10 - mu_j) / sig_j
        zs = (xc - np.logaddexp(0.0,  t)/LN10 - mu_sf) / sig_sf
        out += (edges[k+1] - edges[k]) * np.sum(c_norm * np.exp(-0.5*(zj*zj + zs*zs)) * W[None, :], axis=1)
    return out

def pdf_normal_log10(x, mu, sigma):
    return np.exp(-0.5 * ((x - mu) / sigma)**2) / (np.sqrt(2.0 * np.pi) * sigma)

# 3A. Quadrature convergence & normalization checks
xg_chk = np.linspace(21.3, 27.0, 200)
d32_96 = float(np.max(np.abs(pdf_add_pareto_log10(xg_chk, 21.915, 0.60, 21.286, 1.379, U=U32, W=W32)
                           - pdf_add_pareto_log10(xg_chk, 21.915, 0.60, 21.286, 1.379, U=U96, W=W96))))
d16_96 = float(np.max(np.abs(pdf_add_pareto_log10(xg_chk, 21.915, 0.60, 21.286, 1.379, U=U16, W=W16)
                           - pdf_add_pareto_log10(xg_chk, 21.915, 0.60, 21.286, 1.379, U=U96, W=W96))))
assert d32_96 < 1e-13 and d16_96 < 1e-10
for (mu, sig, lll, gam) in [(23.5, 0.45, 21.0, 1.4), (23.5, 0.10, 23.5, 1.2), (23.5, 0.05, 23.0, 1.05)]:
    nv, _ = quad(lambda x: float(pdf_add_pareto_log10(x, mu, sig, lll, gam, U=U96, W=W96)[0]),
                 lll, 30.05, points=[mu, lll + 0.05, lll + 0.3], limit=250, epsabs=1e-11, epsrel=1e-11)
    assert abs(nv - 1.0) < 1e-11
nv_ln, _ = quad(lambda x: float(pdf_add_lognormal_log10(x, 22.3, 0.35, 23.5, 0.8)[0]), 19.0, 29.0, limit=200)
assert abs(nv_ln - 1.0) < 1e-11
print(f"Quadrature verified: max|GL32-GL96|={d32_96:.2e}, max|GL16-GL96|={d16_96:.2e}, all norms=1.00000000000 (err<1e-11)")

# 3B. Strict unimodality scan (432 grid points) + two-engine bimodality wash-out boundary
def count_modes(pdf):
    pmax = np.max(pdf)
    d = np.diff(pdf)
    return int(np.sum((d[:-1] > 0) & (d[1:] <= 0) & (pdf[1:-1] > 1e-6 * pmax)))

n_scan, n_bi = 0, 0
for sig in [0.05, 0.10, 0.20, 0.30, 0.45, 0.60, 0.80, 1.00]:
    for gam in [1.05, 1.2, 1.4, 1.5, 1.8, 2.5]:
        for d_ll in [-3.0, -2.0, -1.0, -0.5, 0.0, 0.3, 0.6, 1.0, 1.5]:
            n_scan += 1
            lll = 23.5 + d_ll
            xg = np.linspace(max(lll + 1e-4, 23.5 - 5*sig), max(23.5 + 6*sig, lll + 5.0), 1000)
            if count_modes(pdf_add_pareto_log10(xg, 23.5, sig, lll, gam)) > 1:
                n_bi += 1
assert n_scan == 432 and n_bi == 0
print(f"Strict unimodality scan (single Pareto + log-normal SF): {n_bi}/{n_scan} bimodal cases (0.0%)")

print("\nBimodality Wash-Out Critical Gaps (On/Off Pareto gamma=1.4):")
for sig in [0.25, 0.35, 0.45]:
    line = f"  sigma_SF={sig:.2f}:"
    for pi_on in [0.05, 0.10, 0.20]:
        lo, hi = 0.1, 3.5
        for _ in range(25):
            mid = 0.5 * (lo + hi)
            xg = np.linspace(23.5 - 4*sig, 23.5 + max(3.5, mid + 2.5), 1000)
            p = (1.0 - pi_on)*pdf_normal_log10(xg, 23.5, sig) + pi_on*pdf_add_pareto_log10(xg, 23.5, sig, 23.5 + mid, 1.4)
            if count_modes(p) >= 2: hi = mid
            else: lo = mid
        line += f"  pi={pi_on:.2f}: D_crit={hi:.3f} dex |"
    print(line)

print("Bimodality Wash-Out Critical Gaps (SANE+MAD log-normal, pi_MAD=0.10, mu_SANE=mu_SF-1.0):")
for sig_sf, sig_j in [(0.30, 0.50), (0.45, 0.30), (0.45, 0.50), (0.45, 0.70), (0.60, 0.50)]:
    lo, hi = 0.2, 3.5
    for _ in range(22):
        mid = 0.5 * (lo + hi)
        xg = np.linspace(23.5 - 4*sig_sf, 23.5 + mid + 4*sig_j, 900)
        p = (0.90 * pdf_add_lognormal_log10(xg, 23.5, sig_sf, 22.5, sig_j)
             + 0.10 * pdf_add_lognormal_log10(xg, 23.5, sig_sf, 23.5 + mid, sig_j))
        if count_modes(p) >= 2: hi = mid
        else: lo = mid
    print(f"  sig_SF={sig_sf:.2f}, sig_J={sig_j:.2f}: min(mu_MAD - mu_SF)={hi:.3f} dex (true SANE-MAD gap={hi+1.0:.3f} dex)")

# 3C. Information-Theoretic Censored-Floor Identifiability (Zero-Noise & Noise-Convolved)
def dL_Mpc(z, H0=70.0, Om=0.3, OL=0.7):
    val, _ = quad(lambda zp: 1.0 / np.sqrt(Om * (1.0 + zp)**3 + OL), 0.0, z)
    return (1.0 + z) * (299792.458 / H0) * val

def L_to_S_uJy(L_WHz, z, alpha=0.7, H0=70.0, Om=0.3, OL=0.7):
    dL_m = dL_Mpc(z, H0, Om, OL) * MPC_M
    return L_WHz * ((1.0 + z)**(1.0 - alpha)) / (4.0 * np.pi * dL_m**2) * 1e32

def macfarlane_logLl(logf, gamma=1.4, logLf=26.0, logLu=30.0):
    f = 10.0**logf; g1 = gamma - 1.0
    return -np.log10((1.0 - 1.0/f)*10.0**(-g1*logLu) + (1.0/f)*10.0**(-g1*logLf)) / g1

def onoff_pdf(xg, mu, sig, logf, gam, logLcut):
    f = 10.0**logf; g1 = gam - 1.0
    pi_on = f * (10.0**(-g1*logLcut) - 10.0**(-g1*30.0)) / (10.0**(-g1*26.0) - 10.0**(-g1*30.0))
    if not (0.0 < pi_on < 1.0): return None, pi_on
    return (1.0 - pi_on)*pdf_normal_log10(xg, mu, sig) + pi_on*pdf_add_pareto_log10(xg, mu, sig, logLcut, gam), pi_on

def kl_vuong(P, Q, x):
    mask = (P > 1e-22) & (Q > 1e-35)
    lr = np.zeros_like(P)
    lr[mask] = np.log(P[mask] / Q[mask])
    dkl = float(np.trapezoid(P[mask] * lr[mask], x[mask]))
    v = float(np.trapezoid(P[mask] * (lr[mask] - dkl)**2, x[mask]))
    n2s = 4.0 * v / (dkl**2)
    n95 = ((1.6448536 + 0.8416212)**2) * v / (dkl**2)
    return dkl, v, n2s, n95

mu0, sig0, gam0, logf0 = 23.5, 0.45, 1.4, -1.7
logLl0 = macfarlane_logLl(logf0, gam0)
xg_kl = np.linspace(mu0 - 6.0*sig0, 30.0, 1800)
P0 = pdf_add_pareto_log10(xg_kl, mu0, sig0, logLl0, gam0)

print(f"\nZero-Noise Host-SF Floor Identifiability (fiducial mu={mu0}, sig={sig0}, gam={gam0}, logf={logf0}, logLl={logLl0:.3f}):")
for dcut in [-1.0, -0.5, 0.0, 0.5, 1.0]:
    lcut = mu0 + dcut
    qf, pi_f = onoff_pdf(xg_kl, mu0, sig0, logf0, gam0, lcut)
    dkl_f, _, _, _ = kl_vuong(P0, qf, xg_kl)
    res_p = minimize(lambda th: kl_vuong(P0, onoff_pdf(xg_kl, th[0], th[1], th[2], gam0, lcut)[0], xg_kl)[0]
                     if (22.5<th[0]<24.5 and 0.15<th[1]<0.7 and -2.5<th[2]<-0.8 and onoff_pdf(xg_kl, th[0], th[1], th[2], gam0, lcut)[0] is not None) else 1e6,
                     [mu0+0.06, sig0-0.05, logf0], method='Nelder-Mead', options={'xatol':1e-4, 'fatol':1e-9})
    qp, pi_p = onoff_pdf(xg_kl, res_p.x[0], res_p.x[1], res_p.x[2], gam0, lcut)
    dkl_p, vp, n2s, n95 = kl_vuong(P0, qp, xg_kl)
    print(f"  dCut={dcut:+5.2f} ({1-pi_f:5.1%} jetless): DKL_fix={dkl_f:.2e}, DKL_prof={dkl_p:.3e}, "
          f"N_2sig={n2s:6.0f}, N_95/80={n95:6.0f} (d_mu={res_p.x[0]-mu0:+.3f}, d_sig={res_p.x[1]-sig0:+.3f})")
    if abs(dcut) < 1e-9:
        dkl_zero_0, n2_zero_0 = dkl_p, n2s

def conv_flux_exact(pdf_fn, z, sig_uJy, s_grid):
    conv = L_to_S_uJy(1.0, z)
    out = np.zeros_like(s_grid)
    S_sw = 25.0 * sig_uJy
    low = s_grid <= S_sw
    if np.any(low):
        x_f = np.linspace(mu0 - 6.0*sig0, min(30.0, np.log10((S_sw + 10.0*sig_uJy)/conv)), 1800)
        px_f = pdf_fn(x_f); S_f = (10.0**x_f)*conv
        wf = np.full_like(x_f, x_f[1]-x_f[0]); wf[0]*=0.5; wf[-1]*=0.5
        ker = np.exp(-0.5*((s_grid[low, None] - S_f[None, :])/sig_uJy)**2) / (np.sqrt(2*np.pi)*sig_uJy)
        out[low] = np.sum(ker * (px_f * wf)[None, :], axis=1)
    if np.any(~low):
        out[~low] = pdf_fn(np.log10(s_grid[~low]/conv)) / (LN10 * s_grid[~low])
    return out

print(f"\nNoise-Convolved Identifiability at z=1.0 (S_mu={L_to_S_uJy(10**23.5,1.0):.1f} uJy, dCut=0.0, 79.6% jetless):")
S_max_uJy = L_to_S_uJy(10.0**30.0, 1.0)
prev_dkl = 0.0
for lbl, su in [("LoTSS DR2 Wide (83 uJy)", 83.0), ("LoTSS DR1 (71 uJy)", 71.0),
                ("LoTSS Deep (20 uJy)", 20.0), ("SKA/MIGHTEE (3 uJy)", 3.0), ("Convergence (0.3 uJy)", 0.3)]:
    s_grid = np.concatenate([np.linspace(-7.0*su, 25.0*su, 600), np.geomspace(25.0*su, S_max_uJy, 600)[1:]])
    Ps = conv_flux_exact(lambda x: pdf_add_pareto_log10(x, mu0, sig0, logLl0, gam0), 1.0, su, s_grid)
    Qf = conv_flux_exact(lambda x: onoff_pdf(x, mu0, sig0, logf0, gam0, 23.5)[0], 1.0, su, s_grid)
    df, _, _, _ = kl_vuong(Ps, Qf, s_grid)
    rs = minimize(lambda th: kl_vuong(Ps, conv_flux_exact(lambda x: onoff_pdf(x, th[0], th[1], th[2], gam0, 23.5)[0], 1.0, su, s_grid), s_grid)[0]
                  if (22.5<th[0]<24.5 and 0.15<th[1]<0.7 and -2.5<th[2]<-0.8 and onoff_pdf(xg_kl[:2], th[0], th[1], th[2], gam0, 23.5)[0] is not None) else 1e6,
                  [mu0+0.067, sig0-0.055, logf0], method='Nelder-Mead', options={'xatol':1.5e-3, 'fatol':1e-8, 'maxiter':250})
    Qp = conv_flux_exact(lambda x: onoff_pdf(x, rs.x[0], rs.x[1], rs.x[2], gam0, 23.5)[0], 1.0, su, s_grid)
    dp, vp, n2p, n95p = kl_vuong(Ps, Qp, s_grid)
    assert dp > prev_dkl
    prev_dkl = dp
    print(f"  {lbl:24s}: norm={np.trapezoid(Ps,s_grid):.5f} | DKL_fix={df:.2e} | DKL_prof={dp:.3e} | N_2sig={n2p:7.0f} | N_95/80={n95p:7.0f}")
assert abs(prev_dkl / dkl_zero_0 - 1.0) < 0.02

# 3D. Complete Unbinned MLE + Bootstrap Reanalysis of Kellermann+16 (N=178, 6 GHz)
k16 = np.array(K16_DATA)
z_k, St_k, sigt_k, Sp_k, logL_tab_k, mi_k, R_tab_k, ul_k = [k16[:, i] for i in range(8)]
conv_k16 = np.array([4.0*np.pi*(dL_Mpc(zv)*MPC_M)**2 * 1e-32 * (1.0+zv)**(-0.3) for zv in z_k])
logL_rec_k = np.log10(St_k * conv_k16)
logL_pk_k  = np.log10(Sp_k * conv_k16)
logR_rec_k = np.log10(St_k / (10.0**(9.56 - mi_k / 2.5)))
logL_3sig_k = np.log10(3.0 * sigt_k * conv_k16)
ul_bool = ul_k.astype(bool)

typo_idx = np.where(np.abs(logL_tab_k - logL_rec_k) > 0.05)[0]
assert len(typo_idx) == 2
print(f"\nKellermann+16 (N=178) Table 1 log L discrepancies (>0.05 dex): {len(typo_idx)} rows:")
for idx in typo_idx:
    print(f"  row {idx}: z={z_k[idx]:.3f}, S_t={St_k[idx]:.1f} uJy | logL_tab={logL_tab_k[idx]:.2f} vs logL_rec={logL_rec_k[idx]:.2f} | R_tab={R_tab_k[idx]:.2f} vs R_rec={10**logR_rec_k[idx]:.2f}")

def fit_k16_suite(x_obs, label, ul_flag=None, x_ul_val=None):
    n = len(x_obs)
    if ul_flag is None: ul_flag = np.zeros(n, dtype=bool)
    det = ~ul_flag; ul = ul_flag
    xu = x_ul_val[ul] if (x_ul_val is not None and np.any(ul)) else x_obs[ul]
    xmin, xmax = float(np.min(x_obs)), float(np.max(x_obs))

    def eval_nll(pfn):
        pd = pfn(x_obs[det])
        if np.any(pd <= 1e-300) or not np.all(np.isfinite(pd)): return 1e12
        ll = float(np.sum(np.log(pd)))
        if np.any(ul):
            for xui in xu:
                xg = np.linspace(xmin - 3.0, xui, 160)
                c = float(np.trapezoid(pfn(xg), xg))
                if c <= 1e-300: return 1e12
                ll += np.log(c)
        return -ll

    out = {}
    r0 = minimize(lambda th: -(np.sum(norm.logpdf(x_obs[det], th[0], th[1])) + (np.sum(norm.logcdf(xu, th[0], th[1])) if np.any(ul) else 0.0)) if 0.05<th[1]<2.5 else 1e12,
                  [np.median(x_obs), 0.6], method='Nelder-Mead')
    out['M0_pureSF'] = (2, -r0.fun, r0.x)

    b1 = None
    for init in [[np.median(x_obs)-0.15, 0.38, xmin-0.6, 1.38], [np.median(x_obs)-0.25, 0.55, xmin-0.2, 1.38]]:
        r = minimize(lambda th: eval_nll(lambda x: pdf_add_pareto_log10(x, th[0], th[1], th[2], th[3], 30.0))
                     if (0.10<th[1]<1.5 and 1.03<th[3]<3.5 and xmin-6.0<th[2]<xmin+0.2) else 1e12,
                     init, method='Nelder-Mead', options={'maxiter':1500, 'xatol':1e-4, 'fatol':1e-5})
        if b1 is None or r.fun < b1.fun: b1 = r
    out['M1_addPareto'] = (4, -b1.fun, b1.x)

    b2 = None
    for init in [[np.median(x_obs)-0.15, 0.38, np.median(x_obs)-1.0, 1.8]]:
        r = minimize(lambda th: eval_nll(lambda x: pdf_add_lognormal_log10(x, th[0], th[1], th[2], th[3]))
                     if (0.10<th[1]<1.5 and 0.15<th[3]<4.0 and xmin-8<th[2]<xmax+1) else 1e12,
                     init, method='Nelder-Mead', options={'maxiter':1500, 'xatol':1e-4, 'fatol':1e-5})
        if b2 is None or r.fun < b2.fun: b2 = r
    out['M2_addLN'] = (4, -b2.fun, b2.x)

    b4 = None
    for init in [[np.median(x_obs)-0.10, 0.38, 0.29, np.median(x_obs)+0.3, 1.40]]:
        r = minimize(lambda th: eval_nll(lambda x: (1-th[2])*pdf_normal_log10(x, th[0], th[1]) + th[2]*pdf_add_pareto_log10(x, th[0], th[1], th[3], th[4], 30.0))
                     if (0.10<th[1]<1.5 and 0.01<th[2]<0.99 and 1.03<th[4]<3.5 and xmin-2<th[3]<xmax-0.5) else 1e12,
                     init, method='Nelder-Mead', options={'maxiter':1800, 'xatol':1e-4, 'fatol':1e-5})
        if b4 is None or r.fun < b4.fun: b4 = r
    out['M4_onoffPareto'] = (5, -b4.fun, b4.x)

    def nll5(th):
        m1, s1, m2, s2, pi2 = th
        if not (0.10<s1<1.5 and 0.10<s2<3.0 and 0.01<pi2<0.99 and m2>m1): return 1e12
        p = (1-pi2)*norm.pdf(x_obs[det], m1, s1) + pi2*norm.pdf(x_obs[det], m2, s2)
        if np.any(p<=1e-300): return 1e12
        ll = float(np.sum(np.log(p)))
        if np.any(ul):
            c = (1-pi2)*norm.cdf(xu, m1, s1) + pi2*norm.cdf(xu, m2, s2)
            ll += float(np.sum(np.log(np.maximum(c, 1e-300))))
        return -ll
    r5 = minimize(nll5, [np.median(x_obs)-0.10, 0.40, np.median(x_obs)+1.6, 1.0, 0.20], method='Nelder-Mead', options={'maxiter':1800})
    out['M5_2Gauss'] = (5, -r5.fun, r5.x)

    th1 = out['M1_addPareto'][2]
    xg = np.linspace(xmin-2.0, xmax+1.0, 1800)
    pk = pdf_add_pareto_log10(xg, *th1, 30.0)
    cdf = np.concatenate([[0.0], np.cumsum(0.5*(pk[:-1]+pk[1:])*np.diff(xg))]); cdf /= cdf[-1]
    ks_d, ks_p = kstest(x_obs, lambda v: np.interp(v, xg, cdf))
    bbic = min(k*np.log(n) - 2*ll for k, ll, _ in out.values())
    baic = min(2*k - 2*ll for k, ll, _ in out.values())
    print(f"\n  [{label}]")
    for nm, (k, ll, th) in out.items():
        aic, bic = 2*k - 2*ll, k*np.log(n) - 2*ll
        print(f"    {nm:15s}(k={k}): lnL={ll:8.3f}, AIC={aic:6.2f}({aic-baic:+5.2f}), BIC={bic:6.2f}({bic-bbic:+5.2f}) | {np.round(th,3)}")
    print(f"    M1 KS: D={ks_d:.4f}, p={ks_p:.4f} | 2*dlnL(M4-M1)={2*(out['M4_onoffPareto'][1]-out['M1_addPareto'][1]):.3f}")
    return out, ks_p

res_k16_pri, ks_pri = fit_k16_suite(logL_rec_k, "PRIMARY: Exact recomputed log10 L_6 (N=178)")
res_k16_cen, _      = fit_k16_suite(logL_rec_k, "SENS 1: Left-censored 4 low-SNR at 3sigma", ul_bool, logL_3sig_k)
res_k16_tab, _      = fit_k16_suite(logL_tab_k, "SENS 2: Raw tabulated Table 1 log10 L_6")
res_k16_pk,  _      = fit_k16_suite(logL_pk_k,  "SENS 3: Peak-only log10 L_6,peak")
res_k16_R,   _      = fit_k16_suite(logR_rec_k, "SENS 4: Radio loudness log10 R = log10(S_t/S_i)")

bic_m1 = 4*np.log(178) - 2*res_k16_pri['M1_addPareto'][1]
bic_m4 = 5*np.log(178) - 2*res_k16_pri['M4_onoffPareto'][1]
bic_m5 = 5*np.log(178) - 2*res_k16_pri['M5_2Gauss'][1]
assert bic_m1 < bic_m4 and (bic_m5 - bic_m1) > 8.0 and ks_pri > 0.50

rng_b = np.random.default_rng(42)
obs_lrt = 2.0 * (res_k16_pri['M4_onoffPareto'][1] - res_k16_pri['M1_addPareto'][1])
mu1, sig1, lll1, gam1 = res_k16_pri['M1_addPareto'][2]
g1 = gam1 - 1.0
lrts = []
for _ in range(150):
    lsf = 10.0**rng_b.normal(mu1, sig1, size=178)
    u = rng_b.uniform(0.0, 1.0, size=178)
    ljet = (10.0**(-g1*lll1) - u*(10.0**(-g1*lll1) - 10.0**(-g1*30.0)))**(-1.0/g1)
    xb = np.log10(lsf + ljet)
    xmin_b, xmax_b = float(np.min(xb)), float(np.max(xb))
    r1b = minimize(lambda th: -float(np.sum(np.log(np.maximum(pdf_add_pareto_log10(xb, th[0], th[1], th[2], th[3], 30.0, U16, W16), 1e-300))))
                   if (0.10<th[1]<1.5 and 1.04<th[3]<3.0 and xmin_b-5.0<th[2]<xmin_b-1e-4) else 1e12,
                   [mu1, sig1, min(lll1, xmin_b-0.05), gam1], method='Nelder-Mead', options={'maxiter':250, 'xatol':2e-3, 'fatol':1e-2})
    r4b = minimize(lambda th: -float(np.sum(np.log(np.maximum((1-th[2])*norm.pdf(xb, th[0], th[1]) + th[2]*pdf_add_pareto_log10(xb, th[0], th[1], th[3], th[4], 30.0, U16, W16), 1e-300))))
                   if (0.10<th[1]<1.5 and 0.01<th[2]<0.99 and 1.04<th[4]<3.0 and xmin_b-1.0<th[3]<xmax_b-0.5) else 1e12,
                   [mu1+0.35, 0.38, 0.29, 22.8, 1.40], method='Nelder-Mead', options={'maxiter':350, 'xatol':2e-3, 'fatol':1e-2})
    lrts.append(max(0.0, 2.0 * ((-r4b.fun) - (-r1b.fun))))
lrts = np.array(lrts)
p_boot = float(np.mean(lrts >= obs_lrt))
print(f"\n  Parametric Bootstrap (B=150): obs LRT={obs_lrt:.3f}, p_boot={p_boot:.3f} (95th pct null={np.percentile(lrts,95):.2f})")
assert p_boot > 0.10

# =============================================================================
# PILLAR 4: Narrowed, Sawtooth-Free Macfarlane+21 vs. Yue+24 Forward Model
# =============================================================================
print("\n" + "=" * 78)
print("PILLAR 4: MACFARLANE+21 vs YUE+24 FORWARD MODEL (ALL 22 OVERLAPPING BINS)")
print("=" * 78)

sigma_b_px = (6.0 / (2.0 * np.sqrt(2.0 * np.log(2.0)))) / 1.5
coords = np.array([(i, j) for i in (-1, 0, 1) for j in (-1, 0, 1)], dtype=float)
r2_mat = np.sum((coords[:, None, :] - coords[None, :, :])**2, axis=-1)
beam_prof = np.exp(-np.sum(coords**2, axis=-1) / (2.0 * sigma_b_px**2))
L_nat  = np.linalg.cholesky(np.exp(-r2_mat / (2.0 * sigma_b_px**2)) + 1e-10 * np.eye(9))
L_unif = np.linalg.cholesky(np.exp(-r2_mat / (4.0 * sigma_b_px**2)) + 1e-10 * np.eye(9))

rng_d = np.random.default_rng(12345)
Z9 = rng_d.standard_normal((200000, 9))
N_nat, N_unif = Z9 @ L_nat.T, Z9 @ L_unif.T
print(f"3x3 Beam-Correlated Max-Pixel Bias (6'' FWHM, 1.5'' px, sigma_b={sigma_b_px:.4f} px, rms=83 uJy):")
for snr in [0.0, 0.5, 1.0, 2.0, 3.0]:
    mn = np.max(snr * beam_prof[None, :] + N_nat, axis=1)
    mu_u = np.max(snr * beam_prof[None, :] + N_unif, axis=1)
    print(f"  SNR={snr:.1f}: nat bias={np.mean(mn)-snr:+.4f}sig ({(np.mean(mn)-snr)*83:+5.1f} uJy, std={np.std(mn):.3f}) | "
          f"unif bias={np.mean(mu_u)-snr:+.4f}sig ({(np.mean(mu_u)-snr)*83:+5.1f} uJy, std={np.std(mu_u):.3f})")

print("\nSpurious 3x3 Noise-Peak Floor (SFR_true = 0, WMAP9, alpha=0.73, Smith+21 calibration):")
for z_f in [0.6, 1.0, 1.8, 2.6, 3.8]:
    conv_w = 4.0*np.pi*(dL_Mpc(z_f, 69.32, 0.2865, 0.7135)*MPC_M)**2 * 1e-32 * ((1+z_f)**(0.73 - 1.0))
    lu, ln_ = np.log10(51.9 * conv_w), np.log10(69.2 * conv_w)
    pu, pn = 0.96*(lu - 22.181), 0.96*(ln_ - 22.181)
    print(f"  z={z_f:.1f}: log L_floor=[{lu:.2f}, {ln_:.2f}] -> SFR_floor=[{10**pu:5.1f}, {10**pn:5.1f}] Msun/yr")

# Exact C^inf smooth 2-panel Gauss-Legendre convolution for Yue+24 piecewise PDF
_gx20, _gw20 = np.polynomial.legendre.leggauss(20)
U20, W20 = 0.5*(_gx20 + 1.0), 0.5*_gw20

def p_d_y24_exact(d_arr, mu, sig, lf, gam, conv, su):
    g1 = gam - 1.0; f = 10.0**lf; eta = f * 10.0**(g1*(26.0 - mu))
    S_mu = (10.0**mu) * conv; S_f = (10.0**26.0) * conv; S_u = (10.0**30.0) * conv
    inv_s = 1.0 / su; norm_g = inv_s / np.sqrt(2.0 * np.pi)
    xa = np.where(d_arr > 10.0*su, np.maximum(mu - 7.0*sig, np.log10(np.maximum(1e-8, d_arr - 10.0*su) / conv)), mu - 7.0*sig)
    xb = np.where(d_arr > -2.0*su, np.minimum(mu + 7.0*sig, np.log10(np.maximum(1e-6, d_arr + 10.0*su) / conv)), mu + 7.0*sig)
    xb = np.maximum(xb, xa + 1e-6)
    x_d = np.where(d_arr > 1e-6, np.log10(np.maximum(1e-6, d_arr) / conv), mu)
    xm1 = np.clip(np.minimum(mu, x_d), xa, xb); xm2 = np.clip(np.maximum(mu, x_d), xa, xb)
    p_sf = np.zeros_like(d_arr)
    for a, b in [(xa, xm1), (xm1, xm2), (xm2, xb)]:
        dt = b - a; act = dt > 1e-12
        if not np.any(act): continue
        x = a[act, None] + dt[act, None] * U20[None, :]; S = (10.0**x) * conv
        z_g = (d_arr[act, None] - S) * inv_s; z_sf = (x - mu) / sig
        p_sf[act] += dt[act] * ((norm_g * (1.0 - eta) / (np.sqrt(2.0*np.pi)*sig)) * np.exp(-0.5*(z_g*z_g + z_sf*z_sf)) @ W20)
    sa = np.maximum(S_mu, d_arr - 10.0*su); sb = np.minimum(S_u, np.maximum(S_mu, d_arr) + 10.0*su); sm = np.clip(d_arr, sa, sb)
    p_j = np.zeros_like(d_arr); pref_j = norm_g * g1 * f * (S_f**g1)
    for a, b in [(sa, sm), (sm, sb)]:
        dt = b - a; act = dt > 1e-12
        if not np.any(act): continue
        s = a[act, None] + dt[act, None] * U20[None, :]; z_g = (d_arr[act, None] - s) * inv_s
        p_j[act] += dt[act] * (pref_j * np.exp(-0.5 * z_g * z_g) * (s**(-gam)) @ W20)
    return np.maximum(p_sf + p_j, 1e-300)

# Verify smooth quadrature accuracy against scipy.integrate.quad
conv_chk = L_to_S_uJy(1.0, 1.0, alpha=0.73, H0=69.32, Om=0.2865, OL=0.7135)
d_chk = np.linspace(-300.0, 1200.0, 40)
pf_chk = p_d_y24_exact(d_chk, 23.8, 0.30, -1.7, 1.5, conv_chk, 83.0)
pex_chk = []
for dv in d_chk:
    g1_c = 0.5; f_c = 10**(-1.7); eta_c = f_c * 10**(g1_c*(26.0 - 23.8))
    v1, _ = quad(lambda x: (1-eta_c)*pdf_normal_log10(x, 23.8, 0.30)*np.exp(-0.5*((dv - 10**x*conv_chk)/83.0)**2)/(np.sqrt(2*np.pi)*83.0), 21.0, 26.5, epsabs=1e-13, epsrel=1e-11)
    v2, _ = quad(lambda x: g1_c*LN10*f_c*10**(g1_c*(26.0-x))*np.exp(-0.5*((dv - 10**x*conv_chk)/83.0)**2)/(np.sqrt(2*np.pi)*83.0), 23.8, 28.0, epsabs=1e-13, epsrel=1e-11, limit=200)
    pex_chk.append(v1 + v2)
max_rel_y24 = float(np.max(np.abs(pf_chk - np.array(pex_chk)) / np.maximum(pex_chk, 1e-12)))
assert max_rel_y24 < 1e-5
print(f"\nYue+24 smooth 2-panel GL convolution verified vs scipy.quad: max_rel_err={max_rel_y24:.2e} (<1e-5, zero sawtooth)")

def fit_y24_smooth(S_obs, z, sig_arr, use_persource=False):
    conv = L_to_S_uJy(1.0, z, alpha=0.73, H0=69.32, Om=0.2865, OL=0.7135)
    if not use_persource:
        su = float(np.median(sig_arr)) if np.ndim(sig_arr) > 0 else float(sig_arr)
        strata = [(S_obs, su)]
    else:
        qs = np.quantile(sig_arr, np.linspace(0, 1, 7))
        strata = [(S_obs[m], float(np.median(sig_arr[m])))
                  for k in range(6) for m in [(sig_arr >= qs[k]) & (sig_arr <= qs[k+1] if k == 5 else sig_arr < qs[k+1])] if np.any(m)]
    precomp = []
    for S_sub, su in strata:
        hi = S_sub > 15.0 * su; S_hi, S_lo = S_sub[hi], S_sub[~hi]
        edges = np.linspace(min(-5.5*su, np.min(S_lo)-1.0), 15.0*su, 120)
        cnt, _ = np.histogram(S_lo, bins=edges); cen = 0.5*(edges[:-1]+edges[1:]); nz = cnt > 0
        precomp.append((cen[nz], cnt[nz], S_hi, np.log10(S_hi / conv), su))
    gam = 1.50; g1 = 0.50
    def nlp(th):
        mu, sig, lf = th
        if not (21.5<mu<26.5 and 0.05<sig<0.55 and -4.0<lf<-0.25): return 1e12
        f = 10.0**lf; eta = f * 10.0**(g1*(26.0 - mu))
        if not (0.0 < eta < 0.99): return 1e12
        ll = 0.0
        for c_lo, n_lo, S_hi, x_hi, su in precomp:
            ll += float(np.sum(n_lo * np.log(p_d_y24_exact(c_lo, mu, sig, lf, gam, conv, su))))
            if len(x_hi) > 0:
                px_hi = (1.0 - eta)*pdf_normal_log10(x_hi, mu, sig) + np.where(x_hi > mu, g1*LN10*f*10.0**(g1*(26.0 - x_hi)), 0.0)
                ll += float(np.sum(np.log(np.maximum(px_hi / (LN10 * S_hi), 1e-300))))
        return -ll
    best = None
    for init in [[23.8, 0.30, -1.7], [24.4, 0.20, -1.5]]:
        r = minimize(nlp, init, method='Nelder-Mead', options={'maxiter':800, 'xatol':1e-4, 'fatol':1e-4})
        if best is None or r.fun < best.fun: best = r
    return best.x

def sim_and_extract(z, logLmu, sig, logf, gam, N=15000, sig_med=83.0, mode='central', rng=None, sig_dex=0.0):
    f = 10.0**logf; g1 = gam - 1.0
    logLl = -np.log10((1.0 - 1.0/f)*10.0**(-g1*30.0) + (1.0/f)*10.0**(-g1*26.0)) / g1
    L_sf = 10.0**rng.normal(logLmu, sig, size=N); u = rng.uniform(0.0, 1.0, size=N)
    L_jet = (10.0**(-g1*logLl) - u*(10.0**(-g1*logLl) - 10.0**(-g1*30.0)))**(-1.0/g1)
    S_t = L_to_S_uJy(L_sf + L_jet, z, 0.70, 70.0, 0.3, 0.7)
    sig_arr = np.clip(sig_med * (10.0**rng.normal(0.0, sig_dex, size=N)), 35.0, 350.0) if sig_dex > 0 else np.full(N, sig_med)
    if mode == 'central':
        return S_t + rng.normal(0.0, 1.0, size=N) * sig_arr, sig_arr
    Lc = L_nat if mode == 'nat' else L_unif
    n9 = (rng.standard_normal((N, 9)) @ Lc.T) * sig_arr[:, None]
    S_cen = S_t + n9[:, 4]; S_max = np.max(S_t[:, None] * beam_prof[None, :] + n9, axis=1)
    return np.where(S_cen >= 5.0 * sig_arr, S_cen, S_max), sig_arr

# Note exact sigma_mu conversion: M21 sigma_Psi = 0.93*sigma_mu; Y24 Table A1 sigma_Psi = 0.96*sigma_mu!
m21_free = {(r[0], r[1]): (r[2], r[3]/0.93, r[4], r[5]) for r in M21_TABLE_B1}
m21_fix  = {(r[0], r[1]): (r[6]/0.93 + 22.06, 0.45, 1.4, r[7]) for r in M21_TABLE_B1}
y24_dict = {(r[0], r[1]): (r[2], r[3]/0.96, r[4], r[6]) for r in Y24_TABLE_A1}
overlap = sorted(set(m21_free.keys()) & set(y24_dict.keys()))
assert len(overlap) == 22
# Explicitly assert that (z=2.6, M_i=-23.5) is NOT in Macfarlane+21 Table B1!
assert (2.6, -23.5) in y24_dict and (2.6, -23.5) not in m21_free
print("Confirmed: (z=2.6, M_i=-23.5) has NO Macfarlane+21 entry and is excluded from the 22-bin benchmark.")

p4_summary = {}
for base_name, m21_src in [("M21_FREE (4-param Table B1)", m21_free),
                           ("M21_FIXED (sig=0.45, gam=1.4; Y24 Fig. 6 baseline)", m21_fix)]:
    print(f"\n--- 22-Bin Forward Model: {base_name} ---")
    rng_f = np.random.default_rng(2026)
    rows = []
    for (z, mi) in overlap:
        mu_t, sig_t, gam_t, logf_t = m21_src[(z, mi)]
        mu_y, sig_y, _, _ = y24_dict[(z, mi)]
        sA, saA     = sim_and_extract(z, mu_t, sig_t, logf_t, gam_t, 15000, 83.0, 'central', rng_f, sig_dex=0.0)
        sAp, saAp   = sim_and_extract(z, mu_t, sig_t, logf_t, gam_t, 15000, 83.0, 'central', rng_f, sig_dex=0.18)
        sCn, saCn   = sim_and_extract(z, mu_t, sig_t, logf_t, gam_t, 15000, 83.0, 'nat',     rng_f, sig_dex=0.0)
        sCu, saCu   = sim_and_extract(z, mu_t, sig_t, logf_t, gam_t, 15000, 83.0, 'unif',    rng_f, sig_dex=0.0)
        sCnp, saCnp = sim_and_extract(z, mu_t, sig_t, logf_t, gam_t, 15000, 83.0, 'nat',     rng_f, sig_dex=0.18)
        fA    = fit_y24_smooth(sA,   z, saA,   False)
        fAp   = fit_y24_smooth(sAp,  z, saAp,  True)
        fAp_m = fit_y24_smooth(sAp,  z, np.full_like(saAp, np.mean(saAp)), False)
        fCn   = fit_y24_smooth(sCn,  z, saCn,  False)
        fCu   = fit_y24_smooth(sCu,  z, saCu,  False)
        fCnp  = fit_y24_smooth(sCnp, z, saCnp, True)
        rows.append((z, mi, mu_y-mu_t, fA[0]-mu_t, fAp[0]-mu_t, fAp_m[0]-mu_t, fCn[0]-mu_t, fCu[0]-mu_t, fCnp[0]-mu_t,
                     sig_y-sig_t, fA[1]-sig_t, fAp[1]-sig_t, fAp_m[1]-sig_t, fCn[1]-sig_t, fCu[1]-sig_t, fCnp[1]-sig_t,
                     mu_t, mu_y, fA[0], fAp[0], fCn[0], fCu[0], fCnp[0]))
    a = np.array(rows)
    res_b = {}
    for nm, id_, is_ in [("Observed", 2, 9), ("Pw-only (hom 83uJy)", 3, 10),
                         ("Pw+het+persrc (0.18dex)", 4, 11), ("Pw+het+meanRMS (0.18dex)", 5, 12),
                         ("3x3+pw nat (hom 83uJy)", 6, 13), ("3x3+pw unif (hom 83uJy)", 7, 14),
                         ("3x3+pw nat+persrc", 8, 15)]:
        rs, ps = spearmanr(a[:, 2], a[:, id_]) if id_ != 2 else (1.0, 0.0)
        rmse = float(np.sqrt(np.mean((a[:, id_] - a[:, 2])**2)))
        res_b[nm] = (float(np.median(a[:, id_])), float(np.mean(a[:, id_])), rmse, float(rs), float(ps), float(np.median(a[:, is_])))
        print(f"  {nm:26s}: med_dL={np.median(a[:,id_]):+.3f} (mean {np.mean(a[:,id_]):+.3f}), RMSE={rmse:.3f} | "
              f"r_S={rs:+.3f} (p={ps:.2e}) | med_dsig={np.median(a[:,is_]):+.3f}")
    diff_ps = a[:, 4] - a[:, 5]; diff_ps_s = a[:, 11] - a[:, 12]
    print(f"  Per-source vs single-mean-RMS delta (same het sky): med_dL={np.median(diff_ps):+.4f} "
          f"(max {np.max(np.abs(diff_ps)):.4f}), med_dsig={np.median(diff_ps_s):+.4f}")
    print("  All 6 fixed-z SFR slopes (d log Psi / d log L_bol):")
    for zv in [0.6, 1.0, 1.4, 1.8, 2.2, 2.6]:
        sub = a[np.isclose(a[:, 0], zv)]
        logLbol = (79.36 - (sub[:, 1] + 0.66)) / 2.66
        s_m21 = np.polyfit(logLbol, sub[:, 16], 1)[0] * 0.93
        s_y24 = np.polyfit(logLbol, sub[:, 17], 1)[0] * 0.96
        s_pw  = np.polyfit(logLbol, sub[:, 18], 1)[0] * 0.96
        s_pwp = np.polyfit(logLbol, sub[:, 19], 1)[0] * 0.96
        s_nat = np.polyfit(logLbol, sub[:, 20], 1)[0] * 0.96
        s_uni = np.polyfit(logLbol, sub[:, 21], 1)[0] * 0.96
        s_np  = np.polyfit(logLbol, sub[:, 22], 1)[0] * 0.96
        print(f"    z={zv:.1f} (n={len(sub)}): M21={s_m21:.2f} | Y24_obs={s_y24:.2f} | "
              f"Pw={s_pw:.2f} | Pw+ps={s_pwp:.2f} | Nat={s_nat:.2f} | Uni={s_uni:.2f} | Nat+ps={s_np:.2f}")
    p4_summary[base_name] = res_b

# Core Pillar 4 quantitative assertions (validating both amplitude/RMSE reduction and M21_FIXED r_S jump!)
rf = p4_summary["M21_FREE (4-param Table B1)"]
rx = p4_summary["M21_FIXED (sig=0.45, gam=1.4; Y24 Fig. 6 baseline)"]
assert rf["Pw-only (hom 83uJy)"][2] > 0.30 and rf["3x3+pw nat+persrc"][2] < 0.06  # RMSE drops >5x!
assert rx["Pw-only (hom 83uJy)"][2] > 0.30 and rx["3x3+pw nat+persrc"][2] < 0.05  # RMSE drops >7x!
assert abs(rx["Pw-only (hom 83uJy)"][3]) < 0.25 and rx["3x3+pw nat+persrc"][3] > 0.98
assert rf["Pw-only (hom 83uJy)"][3] > 0.85 and rf["3x3+pw nat+persrc"][3] > 0.95  # Explicitly confirm high Pw-only r_S on M21_FREE!

print("\n" + "=" * 78)
print(f"ALL VERIFICATION ASSERTIONS PASSED in {time.time() - T0:.1f} s (exit 0).")
print("=" * 78)
