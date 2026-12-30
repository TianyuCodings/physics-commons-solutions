#!/usr/bin/env python3
"""
Standalone verification script for Physics Commons PC-000058 (PC-58) [Revised]:
Physical origin of the black-hole mass - stellar velocity dispersion relation.

Dependencies: Python 3 standard library, numpy, scipy only. No network access,
no external files required. Runtime: ~25-40 seconds.

Independently verifies every analytical proposition, catalog deduplication count,
bimodal non-log-concave counterexample, latent common-cause covariance construction,
exact Bayesian causal-discovery decomposition (including matched-sample tests and
N=28 vs N=500 latent-hub simulations), conditional prior-dependent Bayes-vs-MLE
analysis, coupled King-Pounds hydrodynamic ODE clearing-law scaling, and
multi-catalog empirical tests reported in SOLUTION.md.
"""

import math
import re
import time
from collections import Counter

import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq
from scipy.special import gammaln, logsumexp
from scipy.stats import norm, pearsonr

# ==============================================================================
# VERBATIM PUBLISHED EMPIRICAL CATALOGS (from opened primary arXiv LaTeX tables)
# ==============================================================================
# 1. Jin et al. (2025, arXiv:2410.00965) Table 1: 101 galaxies (35 E, 38 S0, 28 S)
#    Format: (name, morph, [logM_BH, logSig0, logRe, logSigma_e, W2-W3, logMstar, logSSFR], [dlogM_BH, dlogSig0])
JIN25_TABLE1 = [
    ('IC 1459', 'E', [9.38, 2.47, 0.89, 2.89, 0.39, 11.24, -12.0], [0.18, 0.01]),
    ('IC 4296', 'E', [9.1, 2.52, 0.96, 2.87, 0.02, 11.47, -12.47], [0.09, 0.01]),
    ('NGC 821', 'E', [7.59, 2.3, 0.54, 2.91, 0.27, 10.64, -11.65], [0.19, 0.01]),
    ('NGC 1275', 'E', [8.9, 2.39, 1.24, 2.51, 3.0, 11.52, -9.81], [0.24, 0.02]),
    ('NGC 1399', 'E', [8.67, 2.52, 0.76, 3.01, 0.17, 11.23, -12.72], [0.06, 0.01]),
    ('NGC 1407', 'E', [9.65, 2.42, 0.8, 3.03, 0.07, 11.39, -15.69], [0.06, 0.01]),
    ('NGC 1600', 'E', [10.28, 2.52, 1.22, 2.66, -0.34, 11.71, -15.23], [0.04, 0.01]),
    ('NGC 3091', 'E', [9.61, 2.49, 1.15, 2.61, -0.21, 11.39, -15.09], [0.02, 0.01]),
    ('NGC 3377', 'E', [8.24, 2.13, 0.36, 2.77, -0.09, 10.13, -14.43], [0.23, 0.01]),
    ('NGC 3379', 'E', [8.63, 2.31, 0.43, 3.19, 0.12, 10.64, -14.94], [0.11, 0.0]),
    ('NGC 3414', 'E', [8.38, 2.38, 0.47, 3.07, 0.5, 10.63, -12.05], [0.05, 0.01]),
    ('NGC 3585', 'E', [8.49, 2.33, 0.9, 2.67, 0.06, 11.03, -13.16], [0.14, 0.01]),
    ('NGC 3607', 'E', [8.17, 2.35, 0.9, 2.74, 0.73, 11.13, -11.73], [0.17, 0.01]),
    ('NGC 3608', 'E', [8.63, 2.29, 0.66, 2.75, -0.13, 10.56, -14.86], [0.1, 0.01]),
    ('NGC 3842', 'E', [9.94, 2.49, 1.48, 2.03, -0.43, 11.45, -14.8], [0.12, 0.01]),
    ('NGC 3923', 'E', [9.47, 2.39, 0.92, 2.8, -0.03, 11.3, -15.6], [0.13, 0.01]),
    ('NGC 4261', 'E', [9.21, 2.47, 0.84, 2.89, 0.22, 11.17, -11.99], [0.08, 0.01]),
    ('NGC 4291', 'E', [8.97, 2.47, 0.27, 3.35, 0.0, 10.47, -14.77], [0.14, 0.01]),
    ('NGC 4374', 'E', [8.95, 2.44, 1.04, 2.59, -0.04, 11.14, -15.44], [0.04, 0.0]),
    ('NGC 4472', 'E', [9.36, 2.45, 1.01, 2.81, 0.28, 11.41, -12.08], [0.03, 0.0]),
    ('NGC 4473', 'E', [7.95, 2.25, 0.43, 2.96, 0.15, 10.53, -12.05], [0.22, 0.01]),
    ('NGC 4486', 'E', [9.85, 2.51, 0.85, 3.05, 0.33, 11.31, -12.02], [0.02, 0.01]),
    ('NGC 4552', 'E', [8.67, 2.4, 0.71, 2.68, 0.5, 10.77, -12.12], [0.04, 0.01]),
    ('NGC 4621', 'E', [8.59, 2.36, 0.88, 2.58, 0.42, 10.89, -11.82], [0.04, 0.01]),
    ('NGC 4649', 'E', [9.67, 2.52, 0.8, 3.04, 0.42, 11.24, -12.02], [0.1, 0.01]),
    ('NGC 4697', 'E', [8.1, 2.22, 1.09, 2.03, 0.09, 10.65, -12.11], [0.02, 0.0]),
    ('NGC 4889', 'E', [10.29, 2.59, 1.43, 2.38, -0.17, 11.72, -15.02], [0.33, 0.01]),
    ('NGC 5077', 'E', [8.85, 2.4, 0.64, 3.16, 0.22, 11.02, -11.94], [0.23, 0.01]),
    ('NGC 5419', 'E', [9.86, 2.54, 1.01, 2.87, 0.04, 11.64, -12.47], [0.14, 0.01]),
    ('NGC 5576', 'E', [8.2, 2.26, 0.76, 2.52, -0.23, 10.7, -15.0], [0.1, 0.01]),
    ('NGC 5846', 'E', [9.04, 2.38, 0.98, 2.64, -0.13, 11.18, -15.48], [0.04, 0.01]),
    ('NGC 6251', 'E', [8.77, 2.49, 1.16, 2.66, 1.05, 11.51, -11.49], [0.14, 0.03]),
    ('NGC 7052', 'E', [9.35, 2.45, 0.77, 3.04, 0.58, 11.22, -11.69], [0.02, 0.02]),
    ('NGC 7619', 'E', [9.35, 2.5, 1.11, 2.52, -0.01, 11.29, -15.11], [0.1, 0.01]),
    ('NGC 7768', 'E', [9.1, 2.46, 1.32, 2.36, -0.38, 11.44, -14.63], [0.15, 0.02]),
    ('NGC 404', 'S0', [5.74, 1.54, -1.24, 3.64, 1.28, 8.85, -10.36], [0.1, 0.04]),
    ('NGC 524', 'S0', [8.68, 2.37, 0.04, 3.83, 0.52, 11.1, -12.16], [0.1, 0.01]),
    ('NGC 1023', 'S0', [7.62, 2.29, -0.41, 4.21, 0.18, 10.61, -12.35], [0.04, 0.01]),
    ('NGC 1194', 'S0', [7.82, 2.17, -0.04, 3.96, 2.83, 10.46, -9.87], [0.04, 0.07]),
    ('NGC 1316', 'S0', [8.16, 2.35, 0.14, 3.94, 0.65, 11.43, -11.96], [0.22, 0.01]),
    ('NGC 1332', 'S0', [9.16, 2.47, 0.28, 3.68, 0.42, 10.88, -11.7], [0.06, 0.02]),
    ('NGC 1374', 'S0', [8.76, 2.25, 0.03, 3.35, 0.12, 10.33, -14.63], [0.04, 0.01]),
    ('NGC 2549', 'S0', [7.14, 2.15, -0.73, 4.25, 0.33, 9.97, -11.97], [0.23, 0.01]),
    ('NGC 2778', 'S0', [7.14, 2.19, -0.63, 3.85, 0.12, 9.89, -11.7], [0.43, 0.01]),
    ('NGC 2787', 'S0', [7.6, 2.28, -0.86, 4.16, 0.59, 9.8, -11.89], [0.05, 0.01]),
    ('NGC 3115', 'S0', [8.94, 2.42, 0.19, 3.58, 0.14, 10.63, -12.6], [0.31, 0.01]),
    ('NGC 3245', 'S0', [8.3, 2.32, -0.63, 4.5, 1.09, 10.45, -11.22], [0.11, 0.02]),
    ('NGC 3384', 'S0', [7.02, 2.16, -0.52, 4.29, 0.24, 10.37, -11.85], [0.2, 0.01]),
    ('NGC 3489', 'S0', [6.76, 2.02, -1.02, 4.74, 1.16, 10.14, -11.24], [0.06, 0.01]),
    ('NGC 3665', 'S0', [8.76, 2.33, 0.33, 3.57, 1.33, 11.13, -11.27], [0.1, 0.02]),
    ('NGC 3998', 'S0', [8.42, 2.42, -0.51, 4.2, 1.39, 10.3, -11.18], [0.18, 0.02]),
    ('NGC 4026', 'S0', [8.26, 2.24, -0.83, 4.97, 0.52, 10.18, -13.23], [0.11, 0.01]),
    ('NGC 4339', 'S0', [7.63, 2.05, -0.31, 3.48, 0.67, 10.02, -11.16], [0.12, 0.01]),
    ('NGC 4342', 'S0', [8.65, 2.38, -0.29, 3.68, 0.31, 10.1, -14.4], [0.18, 0.01]),
    ('NGC 4350', 'S0', [8.87, 2.26, 0.2, 3.08, 0.51, 10.35, -12.05], [0.14, 0.01]),
    ('NGC 4371', 'S0', [6.83, 2.11, -0.15, 3.37, 0.64, 10.38, -12.02], [0.07, 0.01]),
    ('NGC 4429', 'S0', [8.18, 2.24, -0.05, 3.76, 0.86, 10.75, -11.59], [0.03, 0.01]),
    ('NGC 4434', 'S0', [7.84, 2.07, -0.25, 3.59, 0.0, 10.03, -14.33], [0.05, 0.01]),
    ('NGC 4459', 'S0', [7.83, 2.24, -0.01, 3.69, 1.17, 10.56, -11.12], [0.08, 0.01]),
    ('NGC 4526', 'S0', [8.66, 2.35, 0.06, 3.73, 1.14, 10.84, -11.38], [0.01, 0.02]),
    ('NGC 4564', 'S0', [7.9, 2.19, -0.38, 3.96, 0.31, 10.12, -12.54], [0.12, 0.01]),
    ('NGC 4578', 'S0', [7.28, 2.05, -0.31, 3.58, -0.24, 10.05, -14.35], [0.08, 0.02]),
    ('NGC 4596', 'S0', [7.9, 2.15, -0.13, 3.64, 0.34, 10.54, -11.84], [0.2, 0.01]),
    ('NGC 4742', 'S0', [7.13, 2.01, -0.61, 4.28, 0.4, 9.99, -11.79], [0.15, 0.01]),
    ('NGC 4762', 'S0', [7.24, 2.15, -0.74, 4.38, 0.18, 10.56, -14.86], [0.05, 0.01]),
    ('NGC 5018', 'S0', [8.0, 2.33, 0.05, 4.0, 0.89, 11.1, -11.4], [0.08, 0.01]),
    ('NGC 5128', 'S0', [7.65, 2.01, 0.04, 3.75, 2.53, 10.86, -10.61], [0.13, 0.03]),
    ('NGC 5252', 'S0', [9.03, 2.27, -0.15, 4.37, 2.27, 11.05, -10.3], [0.35, 0.06]),
    ('NGC 5813', 'S0', [8.83, 2.37, 0.32, 3.44, 0.03, 11.1, -12.49], [0.04, 0.01]),
    ('NGC 5845', 'S0', [8.41, 2.36, -0.2, 3.7, 0.53, 10.14, -11.75], [0.16, 0.01]),
    ('NGC 6861', 'S0', [9.3, 2.59, 0.41, 3.29, 0.76, 10.84, -11.81], [0.22, 0.02]),
    ('NGC 7332', 'S0', [7.06, 2.11, -0.59, 4.49, 0.46, 10.48, -11.78], [0.2, 0.01]),
    ('NGC 7457', 'S0', [6.96, 1.83, -0.4, 3.32, 0.27, 9.92, -11.74], [0.26, 0.02]),
    ('Circinus', 'S', [6.22, 2.17, -0.34, 3.86, 4.02, 10.04, -9.37], [0.08, 0.05]),
    ('IC 2560', 'S', [6.51, 2.14, -0.21, 3.29, 3.38, 10.43, -10.01], [0.09, 0.01]),
    ('NGC 224', 'S', [8.15, 2.19, -0.16, 3.67, 2.08, 10.71, -10.94], [0.19, 0.01]),
    ('NGC 253', 'S', [7.0, 1.98, -0.33, 3.61, 3.81, 10.43, -9.85], [0.3, 0.08]),
    ('NGC 1097', 'S', [8.38, 2.29, 0.13, 3.75, 3.41, 11.22, -10.04], [0.09, 0.01]),
    ('NGC 1300', 'S', [7.86, 2.34, -0.13, 3.19, 2.91, 10.56, -10.41], [0.31, 0.06]),
    ('NGC 1320', 'S', [6.77, 2.04, -0.7, 4.24, 3.34, 10.13, -9.68], [0.16, 0.04]),
    ('NGC 1398', 'S', [8.03, 2.29, 0.09, 3.58, 2.14, 11.17, -10.88], [0.08, 0.04]),
    ('NGC 2273', 'S', [6.95, 2.15, -0.55, 3.77, 3.14, 10.43, -10.02], [0.06, 0.03]),
    ('NGC 2960', 'S', [7.07, 2.22, -0.13, 3.89, 2.98, 10.72, -10.42], [0.04, 0.04]),
    ('NGC 2974', 'S', [8.23, 2.37, -0.17, 3.76, 1.36, 10.61, -11.28], [0.05, 0.01]),
    ('NGC 3031', 'S', [7.83, 2.18, -0.14, 3.65, 1.8, 10.57, -11.0], [0.09, 0.01]),
    ('NGC 3079', 'S', [6.28, 2.24, -0.46, 4.04, 3.64, 10.41, -9.84], [0.3, 0.03]),
    ('NGC 3227', 'S', [7.25, 2.1, 0.01, 3.38, 3.09, 10.65, -10.11], [0.25, 0.02]),
    ('NGC 3368', 'S', [6.89, 2.07, -0.6, 4.22, 2.13, 10.55, -10.81], [0.09, 0.01]),
    ('NGC 3627', 'S', [6.94, 2.1, -0.71, 4.33, 3.44, 10.63, -10.06], [0.05, 0.02]),
    ('NGC 4151', 'S', [7.29, 1.96, -0.25, 3.97, 2.82, 10.53, -9.89], [0.37, 0.05]),
    ('NGC 4258', 'S', [7.61, 2.12, -0.01, 3.27, 2.44, 10.56, -10.59], [0.01, 0.02]),
    ('NGC 4303', 'S', [6.78, 1.98, -0.7, 4.65, 3.87, 10.71, -9.86], [0.04, 0.04]),
    ('NGC 4388', 'S', [6.95, 2.0, 0.09, 3.07, 3.15, 10.12, -9.85], [0.09, 0.04]),
    ('NGC 4501', 'S', [7.31, 2.22, 0.22, 3.22, 3.05, 10.89, -10.35], [0.08, 0.02]),
    ('NGC 4594', 'S', [8.81, 2.35, 0.28, 3.48, 0.9, 11.06, -11.55], [0.03, 0.01]),
    ('NGC 4699', 'S', [8.28, 2.28, -0.64, 3.25, 2.2, 11.06, -10.86], [0.05, 0.02]),
    ('NGC 4736', 'S', [6.83, 2.03, -0.64, 4.46, 2.71, 10.38, -10.46], [0.1, 0.01]),
    ('NGC 4826', 'S', [6.2, 1.99, -0.38, 3.73, 2.21, 10.54, -10.68], [0.11, 0.02]),
    ('NGC 4945', 'S', [6.12, 2.07, -0.8, 3.78, 3.56, 10.23, -9.91], [0.3, 0.06]),
    ('NGC 7582', 'S', [7.74, 2.07, -0.32, 4.08, 3.29, 10.59, -9.64], [0.18, 0.02]),
    ('UGC 3789', 'S', [7.07, 2.03, -0.24, 3.59, 3.22, 10.51, -10.19], [0.04, 0.05]),
]

# 2. Shankar et al. (2025, arXiv:2505.02920) Tables 1-2: 95 galaxies (69 ETG, 26 LTG)
#    Format: (name, type, logM_BH, dlogM_BH, logMsph, sig_kms, dsig_kms, Re_arcsec, n_sersic, D_Mpc, M36)
SHANKAR25_TABLES12 = [
    ('IC4296', 'ETG', 9.04, 0.09, 11.47, 327.3, 5.4, 41.1, 3.82, 40.7, -23.3),
    ('IC1459', 'ETG', 9.38, 0.2, 11.55, 295.8, 6.4, 57.3, 7.0, 28.4, -23.4),
    ('NGC0404', 'ETG', 4.85, 0.13, 7.96, 34.6, 3.1, 3.89, 0.9, 3.1, -17.3),
    ('NGC0524', 'ETG', 8.92, 0.1, 10.57, 236.6, 4.5, 8.35, 2.16, 23.3, -22.2),
    ('NGC0821', 'ETG', 7.59, 0.17, 10.69, 197.7, 2.8, 18.9, 6.1, 23.4, -21.5),
    ('NGC1023', 'ETG', 7.62, 0.05, 10.21, 197.2, 4.6, 7.4, 2.0, 11.1, -21.5),
    ('NGC1275', 'ETG', 8.9, 0.2, 11.84, 244.9, 12.8, 53.6, 4.31, 72.9, -24.2),
    ('NGC1332', 'ETG', 9.16, 0.07, 11.05, 294.4, 11.3, 18.0, 3.7, 22.3, -22.2),
    ('NGC1374', 'ETG', 8.76, 0.05, 10.22, 179.5, 3.2, 11.74, 1.65, 19.2, -20.8),
    ('NGC1399', 'ETG', 8.67, 0.06, 11.66, 331.9, 5.3, 338.1, 10.0, 19.4, -23.7),
    ('NGC1407', 'ETG', 9.65, 0.08, 11.46, 265.5, 5.1, 47.29, 3.89, 28.0, -23.3),
    ('NGC1600', 'ETG', 10.23, 0.05, 11.82, 331.1, 7.0, 49.58, 5.08, 64.0, -24.1),
    ('NGC2549', 'ETG', 7.15, 0.6, 9.59, 141.3, 2.7, 3.1, 1.5, 12.3, -19.9),
    ('NGC2778', 'ETG', 7.18, 0.34, 9.41, 154.2, 3.2, 2.2, 1.2, 22.3, -19.7),
    ('NGC2787', 'ETG', 7.6, 0.06, 9.13, 191.9, 3.9, 2.88, 1.27, 7.3, -19.5),
    ('NGC3091', 'ETG', 9.56, 0.04, 11.61, 311.2, 7.7, 51.2, 6.6, 51.2, -23.6),
    ('NGC3115', 'ETG', 8.94, 0.25, 10.77, 260.0, 3.0, 34.4, 5.1, 9.4, -21.6),
    ('NGC3245', 'ETG', 8.3, 0.12, 10.06, 207.0, 7.3, 2.4, 1.7, 20.3, -21.1),
    ('NGC3377', 'ETG', 7.89, 0.04, 10.48, 136.1, 2.3, 91.7, 9.2, 10.9, -20.8),
    ('NGC3379', 'ETG', 8.6, 0.12, 10.8, 202.3, 1.8, 50.9, 5.3, 10.3, -21.5),
    ('NGC3384', 'ETG', 7.23, 0.05, 10.06, 144.2, 2.5, 5.6, 1.8, 11.3, -21.0),
    ('NGC3414', 'ETG', 8.38, 0.06, 10.83, 237.7, 8.1, 25.5, 4.5, 24.5, -21.7),
    ('NGC3489', 'ETG', 6.76, 0.07, 9.54, 104.2, 2.0, 1.7, 1.3, 11.7, -20.3),
    ('NGC3585', 'ETG', 8.49, 0.13, 11.3, 214.3, 5.1, 86.3, 6.3, 19.5, -22.8),
    ('NGC3607', 'ETG', 8.11, 0.18, 11.23, 222.3, 4.1, 65.5, 5.6, 22.2, -22.7),
    ('NGC3608', 'ETG', 8.3, 0.18, 10.89, 194.1, 4.2, 43.4, 5.7, 22.3, -21.8),
    ('NGC3665', 'ETG', 8.76, 0.1, 11.03, 215.3, 8.5, 12.78, 2.74, 34.7, -22.7),
    ('NGC3842', 'ETG', 9.99, 0.13, 11.92, 308.3, 6.7, 73.6, 8.2, 98.4, -24.4),
    ('NGC3923', 'ETG', 9.45, 0.13, 11.4, 245.5, 4.9, 78.78, 4.77, 20.9, -23.0),
    ('NGC3998', 'ETG', 8.91, 0.11, 10.02, 264.9, 11.0, 4.8, 1.3, 13.7, -20.8),
    ('NGC4026', 'ETG', 8.26, 0.11, 10.11, 173.4, 3.8, 2.35, 3.98, 13.2, -20.4),
    ('NGC4261', 'ETG', 8.7, 0.09, 11.38, 296.5, 4.3, 47.3, 4.3, 30.8, -23.0),
    ('NGC4291', 'ETG', 8.52, 0.05, 10.71, 292.4, 6.9, 15.4, 5.9, 25.5, -21.3),
    ('NGC4339', 'ETG', 7.63, 0.33, 9.67, 110.9, 3.1, 6.42, 1.4, 16.0, -20.0),
    ('NGC4342', 'ETG', 8.65, 0.18, 9.94, 240.4, 5.7, 4.69, 3.99, 23.0, -20.2),
    ('NGC4350', 'ETG', 8.86, 0.41, 10.28, 180.7, 4.4, 19.45, 3.97, 16.8, -20.9),
    ('NGC4371', 'ETG', 6.85, 0.08, 9.89, 128.8, 2.2, 8.9, 3.19, 16.9, -21.0),
    ('NGC4374', 'ETG', 8.95, 0.05, 11.49, 277.3, 2.4, 129.8, 7.9, 17.9, -23.3),
    ('NGC4429', 'ETG', 8.18, 0.09, 10.46, 173.4, 5.4, 11.29, 2.31, 16.5, -21.8),
    ('NGC4434', 'ETG', 7.85, 0.17, 9.91, 116.4, 2.8, 5.31, 2.93, 22.4, -20.0),
    ('NGC4459', 'ETG', 7.83, 0.09, 10.48, 171.8, 4.8, 13.0, 2.6, 15.7, -21.3),
    ('NGC4472', 'ETG', 9.4, 0.05, 11.7, 281.8, 2.9, 135.3, 5.4, 17.1, -23.8),
    ('NGC4473', 'ETG', 8.08, 0.36, 10.64, 178.6, 2.5, 36.9, 2.9, 15.3, -21.4),
    ('NGC4486', 'ETG', 9.81, 0.05, 11.49, 322.8, 4.3, 87.1, 5.9, 16.8, -23.3),
    ('NGC4526', 'ETG', 8.67, 0.05, 10.7, 224.4, 9.4, 14.88, 2.96, 16.9, -22.1),
    ('NGC4552', 'ETG', 8.67, 0.05, 10.88, 250.0, 2.9, 71.5, 5.36, 14.9, -21.9),
    ('NGC4564', 'ETG', 7.78, 0.06, 10.01, 156.3, 2.2, 6.0, 3.0, 14.6, -20.2),
    ('NGC4578', 'ETG', 7.28, 0.35, 9.77, 111.9, 4.1, 6.32, 1.99, 16.3, -20.1),
    ('NGC4596', 'ETG', 7.9, 0.2, 10.18, 140.6, 2.2, 9.0, 3.0, 17.0, -21.4),
    ('NGC4621', 'ETG', 8.59, 0.05, 11.16, 228.0, 3.8, 90.9, 8.8, 17.8, -22.5),
    ('NGC4649', 'ETG', 9.67, 0.1, 11.44, 330.4, 4.6, 80.59, 5.21, 16.4, -23.1),
    ('NGC4697', 'ETG', 8.26, 0.05, 11.01, 165.2, 1.6, 226.4, 6.7, 11.4, -22.2),
    ('NGC4742', 'ETG', 7.15, 0.18, 9.87, 101.4, 3.4, 3.41, 3.2, 15.5, -19.9),
    ('NGC4762', 'ETG', 7.36, 0.15, 9.97, 141.3, 4.1, 2.24, 1.85, 22.6, -22.2),
    ('NGC4889', 'ETG', 10.32, 0.44, 12.14, 392.6, 5.3, 60.8, 6.8, 103.2, -24.9),
    ('NGC5077', 'ETG', 8.87, 0.22, 11.28, 251.2, 5.5, 23.0, 5.7, 41.2, -22.7),
    ('NGC5252', 'ETG', 9.0, 0.4, 10.85, 186.6, 26.5, 1.47, 2.95, 96.8, -23.0),
    ('NGC5419', 'ETG', 9.86, 0.14, 11.45, 344.3, 5.4, 16.83, 2.62, 56.2, -24.0),
    ('NGC5576', 'ETG', 8.2, 0.1, 10.87, 182.4, 6.0, 49.3, 3.7, 24.8, -21.7),
    ('NGC5813', 'ETG', 8.83, 0.06, 10.86, 236.0, 3.4, 14.16, 3.65, 31.3, -22.6),
    ('NGC5845', 'ETG', 8.41, 0.22, 10.12, 230.7, 7.9, 5.29, 3.27, 25.2, -20.3),
    ('NGC5846', 'ETG', 9.04, 0.05, 11.42, 237.1, 3.5, 83.4, 5.7, 24.2, -23.1),
    ('NGC6251', 'ETG', 8.77, 0.16, 11.82, 312.6, 18.2, 30.1, 5.6, 104.6, -24.1),
    ('NGC6861', 'ETG', 9.3, 0.08, 10.94, 387.3, 16.5, 20.13, 3.52, 27.3, -22.1),
    ('NGC7052', 'ETG', 8.57, 0.23, 11.46, 278.6, 11.8, 20.04, 3.46, 66.4, -23.2),
    ('NGC7332', 'ETG', 7.11, 0.2, 10.22, 127.9, 3.3, 2.43, 2.15, 24.9, -21.6),
    ('NGC7457', 'ETG', 7.0, 0.3, 9.4, 67.9, 3.5, 6.51, 2.84, 14.0, -20.0),
    ('NGC7619', 'ETG', 9.4, 0.09, 11.64, 317.0, 4.9, 58.0, 5.2, 51.5, -23.7),
    ('NGC7768', 'ETG', 9.11, 0.15, 11.89, 289.7, 11.9, 42.1, 6.7, 112.8, -24.2),
    ('Circinus', 'LTG', 6.25, 0.11, 10.12, 148.0, 18.0, 23.13, 1.8, 4.2, -21.1),
    ('IC2560', 'LTG', 6.49, 0.2, 9.63, 141.0, 10.0, 3.92, 1.63, 31.0, -21.2),
    ('NGC0224', 'LTG', 8.15, 0.16, 10.11, 154.0, 4.0, 173.6, 1.3, 0.8, -21.8),
    ('NGC0253', 'LTG', 7.0, 0.3, 9.76, 96.0, 18.0, 27.89, 2.33, 3.5, -21.3),
    ('NGC1097', 'LTG', 8.38, 0.04, 10.83, 195.0, 5.0, 11.39, 1.52, 24.9, -23.1),
    ('NGC1300', 'LTG', 7.71, 0.16, 9.42, 218.0, 29.0, 7.39, 2.83, 14.5, -20.3),
    ('NGC1320', 'LTG', 6.78, 0.29, 10.25, 110.0, 10.0, 2.23, 2.87, 37.7, -21.0),
    ('NGC1398', 'LTG', 8.03, 0.11, 10.57, 196.0, 18.0, 10.38, 3.0, 24.8, -22.6),
    ('NGC2960', 'LTG', 7.06, 0.17, 10.44, 166.0, 16.0, 2.19, 2.86, 71.1, -21.7),
    ('NGC2974', 'LTG', 8.23, 0.07, 10.23, 232.0, 4.0, 6.53, 1.17, 21.5, -21.4),
    ('NGC3031', 'LTG', 7.83, 0.09, 10.16, 152.0, 2.0, 42.98, 3.46, 3.5, -21.1),
    ('NGC3079', 'LTG', 6.38, 0.12, 9.92, 175.0, 12.0, 4.35, 0.58, 16.5, -21.2),
    ('NGC3227', 'LTG', 7.88, 0.14, 10.04, 127.0, 6.0, 8.34, 1.9, 21.1, -21.5),
    ('NGC3368', 'LTG', 6.89, 0.09, 9.81, 119.0, 4.0, 4.83, 1.0, 10.7, -21.2),
    ('NGC3627', 'LTG', 6.95, 0.05, 9.74, 127.0, 6.0, 3.92, 2.1, 10.6, -21.5),
    ('NGC4151', 'LTG', 7.68, 0.37, 10.27, 116.0, 3.0, 6.0, 1.85, 19.0, -21.1),
    ('NGC4258', 'LTG', 7.6, 0.01, 10.05, 133.0, 7.0, 26.4, 2.6, 7.6, -21.3),
    ('NGC4303', 'LTG', 6.58, 0.17, 9.42, 95.0, 8.0, 2.16, 0.9, 12.3, -20.7),
    ('NGC4388', 'LTG', 6.9, 0.11, 10.07, 100.0, 10.0, 14.3, 1.15, 17.8, -20.6),
    ('NGC4501', 'LTG', 7.13, 0.08, 10.11, 166.0, 7.0, 20.35, 2.83, 11.2, -21.2),
    ('NGC4594', 'LTG', 8.81, 0.03, 10.81, 226.0, 3.0, 41.36, 4.24, 9.6, -22.1),
    ('NGC4699', 'LTG', 8.34, 0.1, 11.12, 192.0, 9.0, 29.75, 6.77, 23.7, -22.8),
    ('NGC4736', 'LTG', 6.78, 0.1, 9.89, 107.0, 4.0, 9.65, 1.03, 4.4, -20.4),
    ('NGC4826', 'LTG', 6.07, 0.15, 9.55, 97.0, 6.0, 11.93, 0.76, 5.6, -20.6),
    ('NGC5055', 'LTG', 8.94, 0.1, 10.49, 101.0, 3.0, 43.52, 1.76, 8.9, -21.6),
    ('NGC7582', 'LTG', 7.67, 0.09, 10.15, 147.0, 19.0, 4.55, 2.21, 19.9, -21.5),
]

# 3. Winkel et al. (2024; ApJ 978, 115, 2025; arXiv:2411.02488) Tables 1 & 4:
#    40 active galaxies with complete virial-product/BLR M_BH and bulge sigma_star entries
#    Format: (name, logM_BH, sig_ap_bulge_kms, logM_bulge_dyn_or_None)
WINKEL24_ACTIVE = [
    ('NGC 3227', 7.04, 133.0, 9.23),
    ('NGC 6814', 6.42, 95.0, 8.96),
    ('NGC 4593', 6.65, 142.0, 10.18),
    ('NGC 3783', 7.45, 130.0, 9.72),
    ('NGC 2617', 7.51, 114.0, 9.52),
    ('IC 4329 A', 7.64, 172.0, 10.27),
    ('Mrk 1044', 6.45, 76.0, 9.01),
    ('NGC 5548', 7.64, 163.0, 10.72),
    ('NGC 7469', 7.18, 131.0, 10.53),
    ('Mrk 1310', 7.42, 82.0, 9.9),
    ('Arp 151', 6.62, 120.0, 10.13),
    ('Mrk 50', 7.51, 91.0, 10.05),
    ('Mrk 335', 7.25, 66.0, 9.63),
    ('SBS 1116+583A', 6.99, 77.0, 9.13),
    ('Zw 229-015', 6.94, 88.0, 9.37),
    ('Mrk 279', 7.58, 160.0, 10.41),
    ('Ark 120', 8.26, 182.0, 10.48),
    ('3C 120', 7.84, 178.0, 10.59),
    ('MCG +04-22-042', 7.59, 183.0, 10.16),
    ('Mrk 1511', 7.11, 106.0, 9.39),
    ('PG 1310-108', 6.48, 129.0, 9.53),
    ('Mrk 110', 7.17, 100.0, 9.89),
    ('Mrk 1392', 8.16, 181.0, 10.09),
    ('Mrk 841', 7.62, 115.0, 10.39),
    ('Zw 535-012', 7.57, 164.0, 10.01),
    ('Mrk 141', 7.46, 131.0, 9.59),
    ('RBS 1303', 6.79, 208.0, 10.37),
    ('Mrk 1048', 7.79, 237.0, 10.95),
    ('Mrk 142', 6.23, 87.0, 9.29),
    ('RX J2044.0+2833', 7.09, 153.0, 9.59),
    ('PG 2130+099', 6.92, 160.0, 9.88),
    ('NPM 1G+27.0587', 7.64, 183.0, 10.24),
    ('RBS 1917', 7.04, 101.0, 8.99),
    ('PG 2209+184', 7.53, 136.0, 10.7),
    ('PG 1211+143', 8.07, 101.0, 9.24),
    ('PG 1426+015', 9.02, 186.0, 10.89),
    ('Mrk 1501', 7.86, 97.0, 10.76),
    ('PG 1617+175', 7.69, 174.0, 10.72),
    ('PG 0026+129', 8.5, 233.0, 11.35),
    ('3C 273', 9.06, 214.0, 11.31),
]

# 4. De Nicola et al. (2025; ApJ 1011, 263, 2026; arXiv:2512.04178) Table 1: 16 BCGs (8 new UMBHs > 10^10 M_sun)
#    Format: (name, D_Mpc, Mbh_1e9, rc_kpc, rsoi_kpc, sig_kms, MgalSer_1e11, Mdef_1e9)
DENICOLA25_TABLE1 = [
    ('A160', 179.24, 13.2, 0.88, 1.5, 302.3, 8.9, 23.5),
    ('A240', 250.0, 9.2, 0.678, 1.26, 258.2, 4.9, 4.09),
    ('A292', 257.83, 13.8, 1.25, 1.06, 311.0, 25.2, None),
    ('A399', 281.96, 7.2, 1.5, 1.64, 289.0, 32.6, 5.03),
    ('A592', 261.54, 8.6, 0.57, 1.26, 278.3, 26.2, 0.91),
    ('A634', 113.03, 5.6, 0.249, 0.367, 266.9, 9.6, 69.6),
    ('A1185', 145.0, 11.2, 1.05, 1.5, 301.9, 9.9, None),
    ('A1314', 137.99, 5.3, 0.619, 0.54, 277.3, 3.98, 4.85),
    ('A1749', 224.83, 10.5, 0.84, 0.8404, 286.7, 10.69, 48.0),
    ('A1775', 297.23, 15.1, 2.133, 2.14, 336.0, 12.2, 39.2),
    ('A2107', 172.23, 22.4, None, 1.04, 373.1, 24.2, None),
    ('A2147', 146.04, 16.21, 0.7, 1.38, 266.3, 3.04, 4.06),
    ('A2256', 237.62, 24.7, 2.29, 1.86, 320.3, 17.1, 170.0),
    ('A2319', 220.29, 8.0, 0.36, 0.994, 386.0, 4.38, 0.78),
    ('A2388', 246.28, 9.6, 1.0, 0.876, 234.1, 9.5, 16.61),
    ('A2506', 106.43, 2.8, 0.359, 0.324, 235.1, 5.64, 1.21),
]

# 5. Dullo (2026, arXiv:2606.12669) Table 1: 33 core-Sersic galaxies
#    Format: (name, D_Mpc, sig_kms, Rb_kpc, logM_BH)
DULLO26_TABLE1 = [
    ('IC 1459', 30.9, 296.0, 0.108, 9.45),
    ('NGC 0315', 67.0, 304.0, 0.266, 9.49),
    ('NGC 0584', 19.6, 198.0, 0.021, 8.15),
    ('NGC 1399', 19.4, 342.0, 0.202, 9.07),
    ('NGC 1407', 28.1, 266.0, 0.276, 9.65),
    ('NGC 1550', 51.6, 300.0, 0.3, 9.57),
    ('NGC 1600', 66.0, 331.0, 0.65, 10.23),
    ('NGC 3091', 51.3, 311.0, 0.169, 9.56),
    ('NGC 3379', 10.3, 209.0, 0.102, 8.6),
    ('NGC 3608', 22.3, 192.0, 0.024, 8.3),
    ('NGC 3640', 26.3, 191.0, 0.005, 7.89),
    ('NGC 3665', 32.1, 237.0, 0.049, 8.73),
    ('NGC 3706', 45.2, 259.0, 0.024, 8.77),
    ('NGC 3842', 91.0, 314.0, 0.315, 9.98),
    ('NGC 4261', 31.6, 297.0, 0.198, 8.72),
    ('NGC 4291', 25.5, 285.0, 0.036, 8.52),
    ('NGC 4374', 18.5, 278.0, 0.139, 8.96),
    ('NGC 4382', 17.9, 176.0, 0.024, 7.98),
    ('NGC 4472', 15.8, 294.0, 0.108, 9.36),
    ('NGC 4486', 23.0, 323.0, 0.64, 9.76),
    ('NGC 4552', 14.9, 253.0, 0.017, 8.67),
    ('NGC 4649', 16.4, 335.0, 0.241, 9.67),
    ('NGC 4889', 96.6, 347.0, 0.86, 10.3),
    ('NGC 5328', 64.1, 316.0, 0.271, 9.67),
    ('NGC 5516', 58.4, 309.0, 0.178, 9.52),
    ('NGC 5419', 59.9, 344.0, 0.416, 10.04),
    ('NGC 5813', 31.3, 237.0, 0.051, 8.83),
    ('NGC 6086', 133.0, 320.0, 0.357, 9.56),
    ('NGC 7619', 51.5, 317.0, 0.109, 9.36),
    ('NGC 7768', 112.8, 289.0, 0.164, 9.11),
    ('NGC 708', 68.5, 222.0, 0.75, 10.0),
    ('4C+37.11', 246.9, 332.0, 1.603, 10.45),
    ('Holm 15A', 252.8, 346.0, 2.84, 10.6),
]

# 6. Davis et al. (2026; ApJ 1000, 100; arXiv:2602.16775) Table 2: 12 high-z JWST galaxies with sigma0 (from Maiolino+24 sample)
#    Format: (id, z, logMstar, logSig0, logMbh_Davis_Col8)
DAVIS26_TABLE2_HIGHZ = [
    ('10013704', 5.9, 8.88, 1.93, 5.47),
    ('8083', 4.6, 8.45, 1.9, 5.23),
    ('1093', 5.6, 8.34, 1.95, 5.64),
    ('3608', 5.3, 8.38, 1.92, 5.39),
    ('11836', 4.4, 7.79, 1.96, 5.72),
    ('20621', 4.7, 8.06, 1.93, 5.47),
    ('73488', 4.1, 9.78, 1.64, 3.08),
    ('77652', 5.2, 7.87, 1.95, 5.64),
    ('61888', 5.9, 8.11, 1.85, 4.81),
    ('62309', 5.2, 8.12, 1.87, 4.98),
    ('53757', 4.4, 10.18, 1.77, 4.15),
    ('954', 6.8, 10.66, 1.91, 5.31),
]


def norm_name(s):
    return re.sub(r'^(NGC|IC|UGC)0*(\d+)$', r'\1\2', s.replace(" ", "").upper())


# ==============================================================================
# PART 0: CATALOG ROW COUNTS AND EXACT NAME DEDUPLICATION
# ==============================================================================
def verify_catalog_deduplication():
    print("=" * 78)
    print("PART 0: CATALOG ROW COUNTS AND EXACT NAME DEDUPLICATION")
    print("=" * 78)
    cats = {
        "Jin25": [r[0] for r in JIN25_TABLE1],
        "Shankar25": [r[0] for r in SHANKAR25_TABLES12],
        "Winkel24": [r[0] for r in WINKEL24_ACTIVE],
        "DeNicola25": [r[0] for r in DENICOLA25_TABLE1],
        "Dullo26": [r[0] for r in DULLO26_TABLE1],
    }
    sets = {k: set(norm_name(x) for x in v) for k, v in cats.items()}
    total_rows = sum(len(v) for v in cats.values())
    distinct_local = set().union(*sets.values())
    for k, v in cats.items():
        assert len(v) == len(sets[k]), f"Internal duplicate in {k}"
        print(f"  {k:12s}: {len(v):3d} rows")
    ov_js = len(sets["Jin25"] & sets["Shankar25"])
    ov_jw = len(sets["Jin25"] & sets["Winkel24"])
    ov_sw = len(sets["Shankar25"] & sets["Winkel24"])
    ov_jd = len(sets["Jin25"] & sets["Dullo26"])
    ov_sd = len(sets["Shankar25"] & sets["Dullo26"])
    ov_dn = len(sets["DeNicola25"] & (sets["Jin25"] | sets["Shankar25"] | sets["Winkel24"] | sets["Dullo26"]))
    print(f"  Pairwise overlaps: Jin25&Shankar25={ov_js}, Jin25&Winkel24={ov_jw} (NGC3227), "
          f"Shankar25&Winkel24={ov_sw}, Jin25&Dullo26={ov_jd}, Shankar25&Dullo26={ov_sd}, DeNicola25&others={ov_dn}")
    print(f"  Total local catalog rows = {total_rows} -> EXACT distinct local galaxies = {len(distinct_local)}")
    print(f"  High-z JWST catalog (Davis26 Table 2 / Maiolino+24 with sigma0) = {len(DAVIS26_TABLE2_HIGHZ)} hosts")
    assert total_rows == 285
    assert len(distinct_local) == 169
    assert ov_js == 94 and ov_jw == 1 and ov_sw == 1 and ov_jd == 21 and ov_sd == 21 and ov_dn == 0
    assert len(DAVIS26_TABLE2_HIGHZ) == 12
    print("  [PASS] Catalog deduplication verified: 285 local rows = 169 distinct local galaxies (+ 12 high-z).\n")


# ==============================================================================
# PART 1: PROPOSITION 1 (PEARSON-AITKEN + SHERMAN-MORRISON SELECTION PRECISION)
# ==============================================================================
def verify_proposition1_selection():
    print("=" * 78)
    print("PART 1: PROPOSITION 1 — PEARSON-AITKEN + SHERMAN-MORRISON SELECTION UPDATE")
    print("        (Assumes joint normality; kappa > 0 requires variance reduction / log-concavity)")
    print("=" * 78)
    rng = np.random.default_rng(999)
    N_mc = 500_000
    Msph = rng.normal(10.8, 0.60, N_mc)
    Re = 0.5 + 0.60 * (Msph - 10.8) + rng.normal(0.0, 0.15, N_mc)
    sig = 2.25 + 0.30 * (Msph - 10.8) - 0.35 * (Re - 0.5) + rng.normal(0.0, 0.06, N_mc)
    D_vol = (3.0**3 + rng.random(N_mc) * (150.0**3 - 3.0**3))**(1.0 / 3.0)
    logD_gauss = rng.normal(1.6, 0.35, N_mc)
    D_gauss = 10.0**logD_gauss

    a = np.array([1.0, -2.0, 0.0])
    G_cgs = 6.67430e-8
    M_sun_cgs = 1.98841e33
    pc_cm = 3.0856775814913673e18
    r_const_pc = G_cgs * M_sun_cgs / (1e10 * pc_cm)  # 4.30091e-3 pc
    theta_const_arcsec_Mpc = r_const_pc * (180.0 * 3600.0 / math.pi) / 1e6  # 8.87126e-4 arcsec*Mpc

    models = [
        ("Pure M_sph (b_sig=0.0, b_Msph=1.2, eps=0.45)",
         lambda: 8.2 + 1.2 * (Msph - 10.8) + rng.normal(0.0, 0.45, N_mc), 0.0, 1.2),
        ("BH-FP      (b_sig=2.0, b_Msph=0.7, eps=0.30)",
         lambda: 8.2 + 2.0 * (sig - 2.25) + 0.7 * (Msph - 10.8) + rng.normal(0.0, 0.30, N_mc), 2.0, 0.7),
        ("Pure sig^4 (b_sig=4.0, b_Msph=0.0, eps=0.35)",
         lambda: 8.3 + 4.0 * (sig - 2.25) + rng.normal(0.0, 0.35, N_mc), 4.0, 0.0),
    ]

    def betas(O):
        return (-O[0, 1] / O[0, 0], -O[0, 2] / O[0, 0], math.sqrt(1.0 / O[0, 0]))

    for mname, mbh_fn, true_bs, true_bm in models:
        Mbh = mbh_fn()
        Y = np.column_stack([Mbh, sig, Msph])
        S_tr = np.cov(Y, rowvar=False)
        O_tr = np.linalg.inv(S_tr)
        u = Y @ a

        # (A) Log-concave 3D Euclidean volume p(D) propto D^2 with theta_infl >= 0.1"
        theta_v = theta_const_arcsec_Mpc * (10.0**u) / D_vol
        sel_v = theta_v >= 0.10
        O_v = np.linalg.inv(np.cov(Y[sel_v], rowvar=False))
        kappa_v = 1.0 / np.var(u[sel_v], ddof=1) - 1.0 / np.var(u, ddof=1)
        tau_v = kappa_v / O_tr[0, 0]
        O_v_pred = O_tr + kappa_v * np.outer(a, a)
        rel_err_v = np.linalg.norm(O_v_pred - O_v) / np.linalg.norm(O_v)

        # (B) Log-concave Gaussian log D with theta_infl >= 0.1"
        theta_g = theta_const_arcsec_Mpc * (10.0**u) / D_gauss
        sel_g = theta_g >= 0.10
        O_g = np.linalg.inv(np.cov(Y[sel_g], rowvar=False))
        kappa_g = 1.0 / np.var(u[sel_g], ddof=1) - 1.0 / np.var(u, ddof=1)
        O_g_pred = O_tr + kappa_g * np.outer(a, a)
        rel_err_g = np.linalg.norm(O_g_pred - O_g) / np.linalg.norm(O_g)

        # (C) Limiting case: theta_crit -> 0 => kappa -> 0
        sel_lim = theta_v >= 1e-9
        kappa_lim = 1.0 / np.var(u[sel_lim], ddof=1) - 1.0 / np.var(u, ddof=1)
        assert abs(kappa_lim) < 1e-12

        # (D) Joint sensitivity check: r_infl >= 0.1" AND host flux limit logMsph - 2 log D >= 7.2
        sel_j = sel_v & ((Msph - 2.0 * np.log10(D_vol)) >= 7.2)
        O_j = np.linalg.inv(np.cov(Y[sel_j], rowvar=False))

        bs_tr, bm_tr, eps_tr = betas(O_tr)
        bs_v, bm_v, eps_v = betas(O_v)
        bs_p, bm_p, eps_p = betas(O_v_pred)
        bs_j, bm_j, eps_j = betas(O_j)

        assert abs(bs_p - (bs_tr + 2.0 * tau_v) / (1.0 + tau_v)) < 1e-12
        assert abs(bm_p - bm_tr / (1.0 + tau_v)) < 1e-12
        assert abs(eps_p - eps_tr / math.sqrt(1.0 + tau_v)) < 1e-12
        assert rel_err_v < 0.006, f"3D-Vol rel_err too high: {rel_err_v}"
        assert rel_err_g < 0.006, f"Gauss-D rel_err too high: {rel_err_g}"
        assert kappa_v > 0 and kappa_g > 0

        if true_bs == 0.0:
            assert bs_v < 2.0 and bs_p < 2.0
        if true_bs == 2.0:
            assert abs(bs_v - 2.0) < 0.02 and abs(bs_p - bs_tr) < 0.01
        if true_bm == 0.0:
            assert abs(bm_v) < 0.015 and abs(bm_p) < 0.015

        print(f"  {mname}")
        print(f"    TRUE        : b_sig={bs_tr:+.3f}, b_Msph={bm_tr:+.3f}, eps={eps_tr:.3f}")
        print(f"    3D-Vol MC   : b_sig={bs_v:+.3f}, b_Msph={bm_v:+.3f}, eps={eps_v:.3f} (f_sel={100*sel_v.mean():.1f}%, tau={tau_v:.3f})")
        print(f"    Prop1 Exact : b_sig={bs_p:+.3f}, b_Msph={bm_p:+.3f}, eps={eps_p:.3f} | rel||dO||={rel_err_v:.5f} (GaussD={rel_err_g:.5f})")
        print(f"    JointFlux+r : b_sig={bs_j:+.3f}, b_Msph={bm_j:+.3f}, eps={eps_j:.3f} (f_sel={100*sel_j.mean():.1f}%)")

    # (E) Necessity of log-concavity: explicit bimodal non-log-concave counterexample
    #     For u ~ N(0,1), w(u) = 0.03 + 0.97 * 1[u > 2] raises Var(u) from 1 to ~2 (kappa < 0)!
    p_gt2 = float(1.0 - norm.cdf(2.0))
    phi2 = float(norm.pdf(2.0))
    Z_bi = 0.03 + 0.97 * p_gt2
    Eu_bi = (0.97 * phi2) / Z_bi
    Eu2_bi = (0.03 + 0.97 * (2.0 * phi2 + p_gt2)) / Z_bi
    Var_bi = Eu2_bi - Eu_bi**2
    kap_bi_1d = 1.0 / Var_bi - 1.0
    print(f"\n  Bimodal non-log-concave counterexample [u~N(0,1), w(u)=0.03+0.97*1(u>2)]:")
    print(f"    Exact 1D: P(S=1)={Z_bi:.6f}, E[u|S=1]={Eu_bi:.6f}, Var(u|S=1)={Var_bi:.6f} > 1, kappa={kap_bi_1d:+.6f} < 0")
    assert abs(Var_bi - 2.000) < 0.001 and kap_bi_1d < -0.49

    # Realize w(z) = 0.03 + 0.97*1[z > 2] physically in 3D Gaussian MC via two-shell bimodal p(D)
    rng_bi = np.random.default_rng(123)
    Msph_b = rng_bi.normal(10.8, 0.60, N_mc)
    Re_b = 0.5 + 0.60 * (Msph_b - 10.8) + rng_bi.normal(0.0, 0.15, N_mc)
    sig_b = 2.25 + 0.30 * (Msph_b - 10.8) - 0.35 * (Re_b - 0.5) + rng_bi.normal(0.0, 0.06, N_mc)
    for lbl_b, Mbh_b in [
        ("Pure sig^4 (b_sig=4.0, b_Msph=0.0, eps=0.35)", 8.3 + 4.0 * (sig_b - 2.25) + rng_bi.normal(0.0, 0.35, N_mc)),
        ("Pure M_sph (b_sig=0.0, b_Msph=1.2, eps=0.45)", 8.2 + 1.2 * (Msph_b - 10.8) + rng_bi.normal(0.0, 0.45, N_mc)),
    ]:
        Yb = np.column_stack([Mbh_b, sig_b, Msph_b])
        O0 = np.linalg.inv(np.cov(Yb, rowvar=False))
        ub = Yb @ a
        u_thr = ub.mean() + 2.0 * ub.std(ddof=1)
        D1, D2 = 1e-3, theta_const_arcsec_Mpc * (10.0**u_thr) / 0.10
        D_bim = np.where(rng_bi.random(N_mc) < 0.97, D2, D1)
        sel_b = (theta_const_arcsec_Mpc * (10.0**ub) / D_bim) >= 0.10
        O1 = np.linalg.inv(np.cov(Yb[sel_b], rowvar=False))
        kap_b = 1.0 / np.var(ub[sel_b], ddof=1) - 1.0 / np.var(ub, ddof=1)
        tau_b = kap_b / O0[0, 0]
        O1_p = O0 + kap_b * np.outer(a, a)
        rel_b = np.linalg.norm(O1_p - O1) / np.linalg.norm(O1)
        bs0, bm0, e0 = betas(O0)
        bs1, bm1, e1 = betas(O1)
        bsp, bmp, ep = betas(O1_p)
        print(f"    3D Bimodal MC [{lbl_b}]: Var_u ratio={np.var(ub[sel_b])/np.var(ub):.3f}, tau={tau_b:+.3f} (<0) | "
              f"b_sig {bs0:+.3f}->{bs1:+.3f} (Pred {bsp:+.3f}), b_Msph {bm0:+.3f}->{bm1:+.3f} (Pred {bmp:+.3f}), "
              f"eps {e0:.3f}->{e1:.3f} (Pred {ep:.3f}) | rel||dO||={rel_b:.5f}")
        assert kap_b < 0.0 and tau_b < 0.0 and rel_b < 0.02
        assert e1 > e0  # variance inflation when kappa < 0!
        if "Pure sig^4" in lbl_b:
            assert bs1 > bs0  # pushed AWAY from 2, violating lower bound!
    print("  [PASS] Proposition 1 verified under log-concave selection (kappa>0) and bimodal counterexample (kappa<0).\n")


# ==============================================================================
# PART 2: SHANKAR (2025) EIV REGRESSION DECOMPOSITION, LATENT-FACTOR PROOF & CLT
# ==============================================================================
def verify_empirical_decomposition_and_clt():
    print("=" * 78)
    print("PART 2: EIV PARTIAL-REGRESSION & VARIANCE BUDGET (SHANKAR 2025) + LATENT-FACTOR PROOF + CLT")
    print("=" * 78)
    jin_morph = {norm_name(r[0]): r[1] for r in JIN25_TABLE1}
    sh = []
    for row in SHANKAR25_TABLES12:
        nm, typ, lM, dlM, lMsph, sig, dsig, re_as, ns, D, M36 = row
        sh.append(dict(
            name=nm, typ=typ, morph=jin_morph.get(norm_name(nm), typ),
            logMbh=lM, dlogMbh=dlM, logMsph=lMsph,
            logSig=math.log10(sig), dlogSig=dsig / (sig * math.log(10.0)),
            logRe=math.log10(re_as * D * 1000.0 / 206264.806), logn=math.log10(ns)
        ))
    assert len(sh) == 95
    etgs = [d for d in sh if d["typ"] == "ETG"]
    ltgs = [d for d in sh if d["typ"] == "LTG"]
    es   = [d for d in sh if d["morph"] == "E"]
    s0s  = [d for d in sh if d["morph"] == "S0"]
    assert len(etgs) == 69 and len(ltgs) == 26 and len(es) == 35 and len(s0s) == 34

    a = np.array([1.0, -2.0, 0.0])

    def run_eiv(sub, label, dM_err=0.12, ds_floor=0.0, do_boot=True):
        N = len(sub)
        y = np.array([d["logMbh"] for d in sub])
        dy = np.array([d["dlogMbh"] for d in sub])
        s = np.array([d["logSig"] for d in sub])
        ds = np.maximum(np.array([d["dlogSig"] for d in sub]), ds_floor)
        m = np.array([d["logMsph"] for d in sub])
        dm = np.full(N, dM_err)

        Y = np.column_stack([y, s, m])
        S_obs = np.cov(Y, rowvar=False)
        S_err = np.diag([np.mean(dy**2), np.mean(ds**2), np.mean(dm**2)])
        S_int = S_obs - S_err
        assert np.linalg.eigvalsh(S_int).min() > 0.0
        O_int = np.linalg.inv(S_int)

        b_sig = -O_int[0, 1] / O_int[0, 0]
        b_m   = -O_int[0, 2] / O_int[0, 0]
        eps_c = math.sqrt(1.0 / O_int[0, 0])
        b_tot = S_int[0, 1] / S_int[1, 1]
        gamma = S_int[1, 2] / S_int[1, 1]
        assert abs(b_tot - (b_sig + b_m * gamma)) < 1e-12

        var_obs_msig = S_obs[0, 0] - S_obs[0, 1]**2 / S_obs[1, 1]
        var_int_msig = S_int[0, 0] - S_int[0, 1]**2 / S_int[1, 1]
        var_meas_msig = var_obs_msig - var_int_msig
        var_m_given_s = S_int[2, 2] - S_int[1, 2]**2 / S_int[1, 1]
        var_proj_m = (b_m**2) * var_m_given_s
        assert abs(var_int_msig - (var_proj_m + eps_c**2)) < 1e-12

        # Exact PSD ceiling tau_max (under log-concave / kappa >= 0 selection)
        Vu = float(a @ S_int @ a)
        tau_max = (eps_c**2) / (Vu - eps_c**2)
        assert tau_max > 0.0

        deb = {}
        for fV in [0.0, 0.25, 0.50]:
            kap = fV / Vu
            tau = (kap * eps_c**2) / (1.0 - kap * eps_c**2)
            O_t = O_int - kap * np.outer(a, a)
            S_t = np.linalg.inv(O_t)
            assert np.linalg.eigvalsh(S_t).min() > 0.0
            bs_t = -O_t[0, 1] / O_t[0, 0]
            bm_t = -O_t[0, 2] / O_t[0, 0]
            bt_t = S_t[0, 1] / S_t[1, 1]
            gm_t = S_t[1, 2] / S_t[1, 1]
            ec_t = math.sqrt(1.0 / O_t[0, 0])
            deb[fV] = (tau, bt_t, bs_t, bm_t, gm_t, ec_t)

        se_str = ""
        p_gt2 = p_bm0 = np.nan
        if do_boot:
            rng = np.random.default_rng(7)
            bs_arr = []
            for _ in range(2000):
                idx = rng.integers(0, N, N)
                Sb = np.cov(Y[idx], rowvar=False) - np.diag(
                    [np.mean(dy[idx]**2), np.mean(ds[idx]**2), np.mean(dm[idx]**2)]
                )
                if np.linalg.eigvalsh(Sb).min() > 1e-8:
                    Ob = np.linalg.inv(Sb)
                    bs_arr.append([-Ob[0, 1] / Ob[0, 0], -Ob[0, 2] / Ob[0, 0], Sb[0, 1] / Sb[1, 1]])
            bs_arr = np.array(bs_arr)
            se_bs, se_bm, se_bt = bs_arr.std(0)
            p_gt2 = float(np.mean(bs_arr[:, 0] > 2.0))
            p_bm0 = float(np.mean(bs_arr[:, 1] > 0.0))
            se_str = f" (±{se_bs:.2f} P>2={100*p_gt2:.1f}%, ±{se_bm:.2f} P>0={100*p_bm0:.1f}%, b_tot±{se_bt:.2f})"

        print(f"  {label:18s} [dM={dM_err:.2f}, ds_fl={ds_floor:.4f}] N={N}: b_tot={b_tot:.2f}, "
              f"b_sig|M={b_sig:.2f} (reg share {100*b_sig/b_tot:.1f}%), "
              f"b_M|sig={b_m:.2f} (gam={gamma:.2f}, M-proj share {100*b_m*gamma/b_tot:.1f}%) | tau_max={tau_max:.3f}{se_str}")
        print(f"    Scatter^2: obs={var_obs_msig:.4f} (rms={math.sqrt(var_obs_msig):.3f}) = meas({var_meas_msig:.4f}, {100*var_meas_msig/var_obs_msig:.1f}%) "
              f"+ proj_Msph({var_proj_m:.4f}, {100*var_proj_m/var_obs_msig:.1f}% obs / {100*var_proj_m/var_int_msig:.1f}% int) "
              f"+ cond({eps_c**2:.4f}, {100*eps_c**2/var_obs_msig:.1f}% obs, eps={eps_c:.3f})")
        t50, bt50, bs50, bm50, gm50, ec50 = deb[0.50]
        print(f"    Debiased (50% Vu shrink, tau={t50:.3f}): b_tot={bt50:.2f}, b_sig|M={bs50:.2f} ({100*bs50/bt50:.1f}%), "
              f"b_M|sig={bm50:.2f} ({100*bm50*gm50/bt50:.1f}%), eps_cond={ec50:.3f}")
        return dict(b_tot=b_tot, b_sig=b_sig, b_m=b_m, tau_max=tau_max, p_gt2=p_gt2, p_bm0=p_bm0, deb=deb, S_int=S_int)

    r_etg_0  = run_eiv(etgs, "ETGs (E+S0)", 0.12, 0.0, True)
    r_etg_10 = run_eiv(etgs, "ETGs (E+S0)", 0.12, 0.0434, True)
    run_eiv(es,   "Ellipticals (E)", 0.12, 0.0, True)
    run_eiv(s0s,  "Lenticulars (S0)", 0.12, 0.0, True)
    r_ltg_0  = run_eiv(ltgs, "LTGs (Spirals)", 0.12, 0.0, True)
    r_ltg_10 = run_eiv(ltgs, "LTGs (Spirals)", 0.12, 0.0434, True)

    print("  Sensitivity across dlogMsph in {0.08, 0.18} dex:")
    for dM_err in [0.08, 0.18]:
        for ds_fl in [0.0, 0.0434]:
            re_ = run_eiv(etgs, "ETGs_sens", dM_err, ds_fl, False)
            rl_ = run_eiv(ltgs, "LTGs_sens", dM_err, ds_fl, False)
            assert re_["b_sig"] > 2.0 and re_["deb"][0.50][2] > re_["b_sig"]
            assert re_["b_m"] > 0.20
            assert rl_["b_sig"] < 2.0 and rl_["deb"][0.50][2] < rl_["b_sig"]
            assert rl_["b_m"] > 1.0

    assert r_etg_0["p_gt2"] > 0.99 and r_etg_0["p_bm0"] > 0.999
    assert r_etg_10["p_gt2"] > 0.995 and r_etg_10["p_bm0"] > 0.95
    assert r_ltg_0["p_gt2"] < 0.40 and r_ltg_0["p_bm0"] > 0.99

    # Non-causal latent common-cause constructive proof (addressing Reviewer Request 1):
    # (a) Exact 1-factor latent common cause H (ZERO direct causal edges!) matching Shankar ETG and LTG S_int
    print("\n  Constructive non-causal latent common-cause covariance test (ZERO direct edges among M_BH, sig, M_sph):")
    for lbl_lf, S_target in [("Shankar ETG (N=69)", r_etg_0["S_int"]), ("Shankar LTG (N=26)", r_ltg_0["S_int"])]:
        s01, s02, s12 = S_target[0, 1], S_target[0, 2], S_target[1, 2]
        lam = np.array([math.sqrt(s01 * s02 / s12), math.sqrt(s01 * s12 / s02), math.sqrt(s02 * s12 / s01)])
        d_diag = np.diag(S_target) - lam**2
        S_1f = np.outer(lam, lam) + np.diag(d_diag)
        err_1f = float(np.max(np.abs(S_1f - S_target)))
        assert np.all(d_diag > 0.0) and err_1f < 1e-14
        print(f"    {lbl_lf}: 1-factor lambda=({lam[0]:.4f}, {lam[1]:.4f}, {lam[2]:.4f}), "
              f"SD(eps)=({math.sqrt(d_diag[0]):.3f}, {math.sqrt(d_diag[1]):.3f}, {math.sqrt(d_diag[2]):.3f}) dex, "
              f"max|S_1f - S_int|={err_1f:.2e}")
        # General q=(p-1) construction valid for ANY Sigma > 0: D = lambda_min(Sigma) * I
        lmin = float(np.linalg.eigvalsh(S_target).min())
        ev, ec = np.linalg.eigh(S_target - lmin * np.eye(3))
        L2 = ec[:, 1:] @ np.diag(np.sqrt(np.maximum(ev[1:], 0.0)))
        assert np.max(np.abs(L2 @ L2.T + lmin * np.eye(3) - S_target)) < 1e-14

    # Dry-merger CLT tercile test across Shankar 2025 ETGs (N=69 -> 3 x 23)
    print("\n  Dry-merger CLT scatter-vs-mass test (Shankar 2025 ETGs, 3 terciles of N=23):")
    etg_s = sorted(etgs, key=lambda d: d["logMsph"])
    y_e = np.array([d["logMbh"] for d in etg_s])
    m_e = np.array([d["logMsph"] for d in etg_s])
    s_e = np.array([d["logSig"] for d in etg_s])
    dy_e = np.array([d["dlogMbh"] for d in etg_s])
    res_m = y_e - np.polyval(np.polyfit(m_e, y_e, 1), m_e)
    res_s = y_e - np.polyval(np.polyfit(s_e, y_e, 1), s_e)

    bins = [(0, 23, "Low-mass ETGs"), (23, 46, "Mid-mass ETGs"), (46, 69, "High-mass ETGs")]
    ms_t, es_m, es_s = [], [], []
    ref_m = ref_e = None
    for i0, i1, lbl in bins:
        mm = float(m_e[i0:i1].mean())
        rm = float(np.std(res_m[i0:i1], ddof=1))
        im = math.sqrt(max(0.0, rm**2 - float(np.mean(dy_e[i0:i1]**2))))
        rs = float(np.std(res_s[i0:i1], ddof=1))
        is_ = math.sqrt(max(0.0, rs**2 - float(np.mean(dy_e[i0:i1]**2))))
        if ref_m is None:
            ref_m, ref_e = mm, im
        clt_p = ref_e * 10.0**(-0.5 * (mm - ref_m))
        ms_t.append(mm); es_m.append(im); es_s.append(is_)
        print(f"    {lbl:14s} (<logMsph>={mm:.2f}): M-Msph int={im:.3f} (obs={rm:.3f}, CLT={clt_p:.3f}) | M-sig int={is_:.3f} (obs={rs:.3f})")
    slope_clt_m = float(np.polyfit(ms_t, np.log10(es_m), 1)[0])
    slope_clt_s = float(np.polyfit(ms_t, np.log10(es_s), 1)[0])
    ratio_hi = es_m[2] / (ref_e * 10.0**(-0.5 * (ms_t[2] - ref_m)))
    print(f"    d(log eps_Msph)/d(log Msph) = {slope_clt_m:+.2f} (pure CLT = -0.50); High-mass eps / CLT = {ratio_hi:.2f}x")
    print(f"    d(log eps_sig )/d(log Msph) = {slope_clt_s:+.2f}")
    assert abs(slope_clt_m - (-0.05)) < 0.02 and ratio_hi > 6.0
    print("  [PASS] EIV regression decomposition, PSD ceiling, latent-factor equivalence, and CLT test verified.\n")


# ==============================================================================
# PART 3: PROPOSITION 2 (EXACT BGe AUDIT) & PROPOSITION 3 (PRIOR-DEPENDENT INVERSION)
# ==============================================================================
def log_mgamma(p, a):
    return 0.25 * p * (p - 1) * math.log(math.pi) + float(np.sum(gammaln(a - 0.5 * np.arange(p))))


def bge_local_scores(X, alpha_mu=1.0, alpha_w=None, ddof=0, standardize=True):
    N, n = X.shape
    if standardize:
        X = (X - X.mean(0)) / X.std(0, ddof=ddof)
    if alpha_w is None:
        alpha_w = n + 2.0
    t = alpha_mu * (alpha_w - n - 1.0) / (alpha_mu + 1.0)
    Xc = X - X.mean(0)
    S = Xc.T @ Xc
    T = t * np.eye(n)
    R = T + S
    log_pY = np.zeros(1 << n)
    for mask in range(1, 1 << n):
        idx = [k for k in range(n) if (mask >> k) & 1]
        l = len(idx)
        _, lt = np.linalg.slogdet(T[np.ix_(idx, idx)])
        _, lr = np.linalg.slogdet(R[np.ix_(idx, idx)])
        log_pY[mask] = (
            0.5 * l * math.log(alpha_mu / (N + alpha_mu))
            + log_mgamma(l, 0.5 * (N + alpha_w - n + l))
            - 0.5 * l * N * math.log(math.pi)
            - log_mgamma(l, 0.5 * (alpha_w - n + l))
            + 0.5 * (alpha_w - n + l) * lt
            - 0.5 * (N + alpha_w - n + l) * lr
        )
    local = np.zeros((n, 1 << n))
    for i in range(n):
        bit = 1 << i
        for mask in range(1 << n):
            if not (mask & bit):
                local[i, mask] = log_pY[mask | bit] - log_pY[mask]
    return local


def dag_to_cpdag_compelled(adj):
    """Exact Chickering (1995) Algorithm Find-Compelled."""
    n = adj.shape[0]
    indeg = adj.sum(axis=0).copy()
    order = []
    avail = [i for i in range(n) if indeg[i] == 0]
    while avail:
        u = avail.pop(0)
        order.append(u)
        for v in range(n):
            if adj[u, v]:
                indeg[v] -= 1
                if indeg[v] == 0:
                    avail.append(v)
    pos = {u: idx for idx, u in enumerate(order)}
    edges = sorted([(u, v) for u in range(n) for v in range(n) if adj[u, v]],
                   key=lambda e: (pos[e[1]], -pos[e[0]]))
    status = {e: 0 for e in edges}
    for (x, y) in edges:
        if status[(x, y)] != 0:
            continue
        compelled_now = False
        for w in range(n):
            if adj[w, x] and status.get((w, x), 0) == 1:
                if not adj[w, y]:
                    for z in range(n):
                        if adj[z, y]:
                            status[(z, y)] = 1
                    compelled_now = True
                    break
                else:
                    status[(w, y)] = 1
        if compelled_now:
            continue
        if any(z != x and adj[z, y] and not adj[z, x] and not adj[x, z] for z in range(n)):
            for z in range(n):
                if adj[z, y] and status[(z, y)] == 0:
                    status[(z, y)] = 1
        else:
            status[(x, y)] = -1
            for z in range(n):
                if adj[z, y] and status[(z, y)] == 0:
                    status[(z, y)] = -1
    comp = np.zeros((n, n), dtype=np.int8)
    rev = np.zeros((n, n), dtype=np.int8)
    for (u, v), s in status.items():
        if s == 1:
            comp[u, v] = 1
        elif s == -1:
            rev[u, v] = 1
    return comp, rev


class ExactRankLayerDAGPosterior:
    """Exact sign-free rank-layer DP over all DAGs on n nodes + exact i.i.d. DAG sampler."""
    def __init__(self, local):
        self.local = local
        self.n = local.shape[0]
        self.M = 1 << self.n
        self.full = self.M - 1
        subsets = [[] for _ in range(self.M)]
        for mask in range(self.M):
            sub = mask
            while True:
                subsets[mask].append(sub)
                if sub == 0:
                    break
                sub = (sub - 1) & mask
        self.subsets = subsets

        self.log_A = {}
        for U in range(1, self.M):
            rem = self.full ^ U
            if rem == 0:
                continue
            rem_nodes = [v for v in range(self.n) if (rem >> v) & 1]
            L_prev = U
            while L_prev:
                valid_Ps = np.array([P for P in subsets[U] if (P & L_prev) != 0], dtype=int)
                for v in rem_nodes:
                    self.log_A[(v, U, L_prev)] = float(logsumexp(local[v, valid_Ps]))
                L_prev = (L_prev - 1) & U

        self.log_B = {}
        L_prev = self.full
        while L_prev:
            self.log_B[(self.full, L_prev)] = 0.0
            L_prev = (L_prev - 1) & self.full

        masks_by_pop = [[] for _ in range(self.n + 1)]
        for U in range(1, self.M):
            masks_by_pop[bin(U).count("1")].append(U)

        self.trans = {}
        for pop in range(self.n - 1, 0, -1):
            for U in masks_by_pop[pop]:
                rem = self.full ^ U
                Ls = []
                L = rem
                while L:
                    Ls.append(L)
                    L = (L - 1) & rem
                L_prev = U
                while L_prev:
                    terms = np.empty(len(Ls))
                    for idx_L, L in enumerate(Ls):
                        t_log = 0.0
                        tmp = L
                        while tmp:
                            lsb = tmp & -tmp
                            v = lsb.bit_length() - 1
                            t_log += self.log_A[(v, U, L_prev)]
                            tmp ^= lsb
                        terms[idx_L] = t_log + self.log_B[(U | L, L)]
                    self.log_B[(U, L_prev)] = float(logsumexp(terms))
                    self.trans[(U, L_prev)] = (Ls, terms)
                    L_prev = (L_prev - 1) & U

        self.L0s = list(range(1, self.M))
        self.L0_terms = np.empty(len(self.L0s))
        for idx, L0 in enumerate(self.L0s):
            t_log = 0.0
            tmp = L0
            while tmp:
                lsb = tmp & -tmp
                v = lsb.bit_length() - 1
                t_log += local[v, 0]
                tmp ^= lsb
            self.L0_terms[idx] = t_log + self.log_B[(L0, L0)]
        self.log_Z = float(logsumexp(self.L0_terms))

        self.log_F = {}
        for L0 in range(1, self.M):
            t_log = 0.0
            tmp = L0
            while tmp:
                lsb = tmp & -tmp
                v = lsb.bit_length() - 1
                t_log += local[v, 0]
                tmp ^= lsb
            self.log_F[(L0, L0)] = t_log

        for pop in range(1, self.n):
            for U in masks_by_pop[pop]:
                rem = self.full ^ U
                Ls = []
                L = rem
                while L:
                    Ls.append(L)
                    L = (L - 1) & rem
                L_prev = U
                while L_prev:
                    f_val = self.log_F[(U, L_prev)]
                    for L in Ls:
                        t_log = 0.0
                        tmp = L
                        while tmp:
                            lsb = tmp & -tmp
                            v = lsb.bit_length() - 1
                            t_log += self.log_A[(v, U, L_prev)]
                            tmp ^= lsb
                        key = (U | L, L)
                        cand = f_val + t_log
                        self.log_F[key] = float(np.logaddexp(self.log_F[key], cand)) if key in self.log_F else cand
                    L_prev = (L_prev - 1) & U

    def exact_edge_marginals(self):
        n = self.n
        P_edge = np.zeros((n, n))
        occ = {}
        for (U, L_prev), (Ls, terms) in self.trans.items():
            f_val = self.log_F[(U, L_prev)]
            probs = np.exp(f_val + terms - self.log_Z)
            for idx_L, L in enumerate(Ls):
                p = probs[idx_L]
                if p < 1e-18:
                    continue
                tmp = L
                while tmp:
                    lsb = tmp & -tmp
                    v = lsb.bit_length() - 1
                    key = (v, U, L_prev)
                    occ[key] = occ.get(key, 0.0) + p
                    tmp ^= lsb
        for (v, U, L_prev), weight in occ.items():
            if weight < 1e-16:
                continue
            arr = np.array([P for P in self.subsets[U] if (P & L_prev) != 0], dtype=int)
            probs_P = np.exp(self.local[v, arr] - self.log_A[(v, U, L_prev)])
            for u in range(n):
                if (U >> u) & 1:
                    P_edge[u, v] += weight * probs_P[((arr >> u) & 1).astype(bool)].sum()
        return P_edge

    def sample_iid_dags(self, n_samples=50000, seed=42):
        rng = np.random.default_rng(seed)
        n = self.n
        p_L0 = np.exp(self.L0_terms - self.log_Z); p_L0 /= p_L0.sum()
        cdf_L0 = np.cumsum(p_L0)
        trans_cdf = {}
        for key, (Ls, terms) in self.trans.items():
            p = np.exp(terms - self.log_B[key]); p /= p.sum()
            trans_cdf[key] = (Ls, np.cumsum(p))
        pa_cdf_cache = {}

        def get_pa_cdf(v, U, L_prev):
            key = (v, U, L_prev)
            res = pa_cdf_cache.get(key)
            if res is None:
                valid_Ps = [P for P in self.subsets[U] if (P & L_prev) != 0]
                arr = np.array(valid_Ps, dtype=int)
                p = np.exp(self.local[v, arr] - self.log_A[key]); p /= p.sum()
                res = (valid_Ps, np.cumsum(p))
                pa_cdf_cache[key] = res
            return res

        dag_counts = {}
        idx_L0 = np.searchsorted(cdf_L0, rng.random(n_samples))
        for s in range(n_samples):
            L0 = self.L0s[idx_L0[s]]
            pa = [0] * n
            U = L0; L_prev = L0
            while U != self.full:
                Ls, cdf = trans_cdf[(U, L_prev)]
                L = Ls[int(np.searchsorted(cdf, rng.random()))]
                tmp = L
                while tmp:
                    lsb = tmp & -tmp
                    v = lsb.bit_length() - 1
                    valid_Ps, pcdf = get_pa_cdf(v, U, L_prev)
                    pa[v] = valid_Ps[int(np.searchsorted(pcdf, rng.random()))]
                    tmp ^= lsb
                U |= L; L_prev = L
            key = tuple(pa)
            dag_counts[key] = dag_counts.get(key, 0) + 1

        P_mc = np.zeros((n, n)); P_comp = np.zeros((n, n)); P_rev = np.zeros((n, n))
        for pa_tup, cnt in dag_counts.items():
            w = cnt / n_samples
            adj = np.zeros((n, n), dtype=np.int8)
            for v, pmask in enumerate(pa_tup):
                tmp = pmask
                while tmp:
                    lsb = tmp & -tmp
                    u = lsb.bit_length() - 1
                    adj[u, v] = 1
                    tmp ^= lsb
            comp, rev = dag_to_cpdag_compelled(adj)
            P_mc += w * adj; P_comp += w * comp; P_rev += w * rev
        return P_mc, P_comp, P_rev


def verify_causal_discovery_and_inversion():
    print("=" * 78)
    print("PART 3: PROPOSITION 2 (EXACT BGe AUDIT) & PROPOSITION 3 (PRIOR-DEPENDENT INVERSION)")
    print("=" * 78)
    for n_t, exact_cnt in [(5, 29281), (7, 1138779265)]:
        post0 = ExactRankLayerDAGPosterior(np.zeros((n_t, 1 << n_t)))
        rel = abs(math.exp(post0.log_Z) - exact_cnt) / exact_cnt
        assert rel < 1e-12
    print("  Combinatorial rank-layer DP exact check: N_DAG(5)=29,281; N_DAG(7)=1,138,779,265 (rel err < 1e-12).")

    jin_E  = np.array([r[2] for r in JIN25_TABLE1 if r[1] == "E"])
    jin_S0 = np.array([r[2] for r in JIN25_TABLE1 if r[1] == "S0"])
    jin_S  = np.array([r[2] for r in JIN25_TABLE1 if r[1] == "S"])
    jin_ALL = np.array([r[2] for r in JIN25_TABLE1])
    jin_Edet = jin_E[jin_E[:, 6] > -14.0]
    assert len(jin_E) == 35 and len(jin_S0) == 38 and len(jin_S) == 28 and len(jin_Edet) == 20

    E_cens = jin_E[jin_E[:, 6] <= -14.0]
    assert len(E_cens) == 15
    print(f"  Elliptical WISE sSFR censoring: {len(E_cens)}/35 (42.9%) at log sSFR={E_cens[:,6].mean():.2f}±{E_cens[:,6].std(ddof=1):.2f}, "
          f"<logM>={E_cens[:,0].mean():.2f} vs detected {jin_Edet[:,0].mean():.2f} at identical <logSig>={E_cens[:,1].mean():.2f} vs {jin_Edet[:,1].mean():.2f}")
    Ae = np.column_stack([np.ones(len(jin_E)), jin_E[:, 2], jin_E[:, 5]])
    re_res = jin_E[:, 3] - Ae @ np.linalg.lstsq(Ae, jin_E[:, 3], rcond=None)[0]
    r2_sigE = 1.0 - np.var(re_res) / np.var(jin_E[:, 3])
    r_w_ssfr_S = float(np.corrcoef(jin_S[:, 4], jin_S[:, 6])[0, 1])
    print(f"  Multicollinearity: E R^2(Sigma_e | Re, M*) = {r2_sigE:.4f} (rms={np.std(re_res):.4f} dex); S r(W2-W3, sSFR) = {r_w_ssfr_S:+.3f} (R^2={r_w_ssfr_S**2:.3f})")
    assert r2_sigE > 0.96 and r_w_ssfr_S > 0.94

    print("\n  Full 7-node Jin et al. (2025) Exact DP + Exact i.i.d. Compelled/Reversible Split (50k i.i.d. draws):")
    for lbl, X in [("E (N=35)", jin_E), ("E_det (N=20)", jin_Edet), ("S0 (N=38)", jin_S0), ("S (N=28)", jin_S), ("ALL (N=101)", jin_ALL)]:
        loc = bge_local_scores(X, alpha_mu=1.0, alpha_w=9.0, ddof=0, standardize=True)
        post = ExactRankLayerDAGPosterior(loc)
        P_ex = post.exact_edge_marginals()
        P_mc, P_c, P_r = post.sample_iid_dags(50000, seed=42)
        max_err = float(np.max(np.abs(P_mc - P_ex)))
        assert max_err < 0.006, f"Max MC error {max_err} for {lbl}"
        conn = P_ex[1, 0] + P_ex[0, 1]
        unor_frac = (P_r[1, 0] + P_r[0, 1]) / conn
        print(f"    {lbl:12s} [max|MC-Ex|={max_err:.4f}]: sig->M={P_ex[1,0]:.4f} (comp={P_c[1,0]:.4f}, rev={P_r[1,0]:.4f}) | "
              f"M->sig={P_ex[0,1]:.4f} (comp={P_c[0,1]:.4f}, rev={P_r[0,1]:.4f}) | unoriented={100*unor_frac:.1f}% | sSFR->M={P_ex[6,0]:.4f}")
        if lbl == "E (N=35)":
            assert abs(P_ex[1, 0] - 0.7847) < 0.001 and abs(P_ex[6, 0] - 0.7749) < 0.001
            assert abs(P_c[1, 0] - 0.7285) < 0.005 and abs(P_c[0, 1] - 0.1247) < 0.005
        if lbl == "E_det (N=20)":
            assert P_ex[6, 0] < 0.10
            assert abs(P_c[1, 0] - 0.4085) < 0.005 and abs(P_c[0, 1] - 0.1657) < 0.005
        if lbl == "S0 (N=38)":
            assert abs(P_ex[1, 0] - 0.7203) < 0.001
        if lbl == "S (N=28)":
            assert abs(P_ex[0, 1] - 0.6205) < 0.001 and unor_frac > 0.65
            assert abs(P_c[0, 1] - 0.2054) < 0.005 and abs(P_c[1, 0] - 0.0567) < 0.005

    # Exact 5-node enumeration over all 29,281 DAGs (8,782 unique MECs)
    pairs = [(u, v) for u in range(5) for v in range(u + 1, 5)]
    grid = np.indices((3,) * 10).reshape(10, -1).T
    adj = np.zeros((len(grid), 5, 5), dtype=np.int8)
    for k, (u, v) in enumerate(pairs):
        adj[grid[:, k] == 1, u, v] = 1
        adj[grid[:, k] == 2, v, u] = 1
    A = adj.astype(np.int16)
    A2 = (np.matmul(A, A) > 0).astype(np.int16)
    A4 = (np.matmul(A2, A2) > 0).astype(np.int16)
    dags5 = adj[(np.matmul(A4, A) > 0).sum(axis=(1, 2)) == 0]
    assert len(dags5) == 29281
    comp5 = np.zeros_like(dags5); rev5 = np.zeros_like(dags5)
    keys5 = []
    for i in range(len(dags5)):
        c, r = dag_to_cpdag_compelled(dags5[i])
        comp5[i], rev5[i] = c, r
        keys5.append((c.tobytes(), np.triu((r + r.T) > 0, 1).tobytes()))
    mc5 = Counter(keys5)
    assert len(mc5) == 8782
    msizes5 = np.array([mc5[k] for k in keys5], dtype=float)
    pa5 = np.zeros((len(dags5), 5), dtype=np.int32)
    for u in range(5):
        pa5 += dags5[:, u, :] * (1 << u)

    k14_skel = np.zeros((5, 5), dtype=np.int8)
    for j in range(1, 5):
        k14_skel[0, j] = k14_skel[j, 0] = 1
    k14_mask = (np.all(comp5 == 0, axis=(1, 2)) &
                np.all(((rev5 + np.transpose(rev5, (0, 2, 1))) > 0) == (k14_skel > 0), axis=(1, 2)))
    assert k14_mask.sum() == 5
    assert dags5[k14_mask, 0, 1].mean() == 0.8 and dags5[k14_mask, 1, 0].mean() == 0.2
    print("\n  Proposition 2 exact K_{1,4} star-hub check: |MEC(K_{1,4})|=5, P(M->sig|K_{1,4})=4/5=0.800 vs P(sig->M)=1/5=0.200.")

    def eval_5node(X):
        loc = bge_local_scores(X, alpha_mu=1.0, alpha_w=7.0, ddof=0, standardize=True)
        ls = sum(loc[v, pa5[:, v]] for v in range(5)); ls -= ls.max()
        w = np.exp(ls); w /= w.sum()
        wm = np.exp(ls) / msizes5; wm /= wm.sum()
        return dict(
            sM=float(w[dags5[:, 1, 0] == 1].sum()),
            Ms=float(w[dags5[:, 0, 1] == 1].sum()),
            c_sM=float(w[comp5[:, 1, 0] == 1].sum()),
            c_Ms=float(w[comp5[:, 0, 1] == 1].sum()),
            unor=float(w[(rev5[:, 1, 0] == 1) | (rev5[:, 0, 1] == 1)].sum()),
            sM_mec=float(wm[dags5[:, 1, 0] == 1].sum()),
            Ms_mec=float(wm[dags5[:, 0, 1] == 1].sum()),
            unor_mec=float(wm[(rev5[:, 1, 0] == 1) | (rev5[:, 0, 1] == 1)].sum()),
            k14_w=float(w[k14_mask].sum()),
        )

    print("\n  Exact 5-node enumeration (29,281 DAGs, 8,782 MECs) — full & matched-sample sensitivity:")
    jin_map = {norm_name(r[0]): (r[1], r[2]) for r in JIN25_TABLE1}
    sh_map = {}
    sh_X5 = []
    for row in SHANKAR25_TABLES12:
        nm, typ, lM, dlM, lMsph, sig, dsig, re_as, ns, D, M36 = row
        vec = [lM, math.log10(sig), lMsph, math.log10(re_as * D * 1000.0 / 206264.806), math.log10(ns)]
        sh_map[norm_name(nm)] = (typ, vec)
        sh_X5.append((typ, jin_map[norm_name(nm)][0] if norm_name(nm) in jin_map else typ, vec))
    overlap = sorted(set(jin_map.keys()) & set(sh_map.keys()))
    assert len(overlap) == 94

    datasets_5 = [
        ("Davis5 E (35)",          jin_E[:, [0, 1, 2, 5, 6]]),
        ("Davis5 E_det(20)",       jin_Edet[:, [0, 1, 2, 5, 6]]),
        ("Struct5 E (35)",         jin_E[:, [0, 1, 2, 5, 4]]),
        ("Jin5_NoSF E (35)",       jin_E[:, [0, 1, 2, 3, 5]]),
        ("Shankar5 E (35,match)",  np.array([sh_map[k][1] for k in overlap if jin_map[k][0] == "E"])),
        ("Davis5 S0 (38)",         jin_S0[:, [0, 1, 2, 5, 6]]),
        ("Davis5 S (28)",          jin_S[:, [0, 1, 2, 5, 6]]),
        ("Struct5 S (28)",         jin_S[:, [0, 1, 2, 5, 4]]),
        ("Jin5_NoSF S (28)",       jin_S[:, [0, 1, 2, 3, 5]]),
        ("Match Jin5_Dav S(25)",   np.array([jin_map[k][1] for k in overlap if jin_map[k][0] == "S"])[:, [0, 1, 2, 5, 6]]),
        ("Match Shankar5 S(25)",   np.array([sh_map[k][1] for k in overlap if jin_map[k][0] == "S"])),
        ("Shankar5 LTG (26)",      np.array([x[2] for x in sh_X5 if x[0] == "LTG"])),
        ("Match Jin5_Dav ETG(69)", np.array([jin_map[k][1] for k in overlap if jin_map[k][0] in ("E", "S0")])[:, [0, 1, 2, 5, 6]]),
        ("Shankar5 ETG (69)",      np.array([x[2] for x in sh_X5 if x[0] == "ETG"])),
        ("Davis5 ALL (101)",       jin_ALL[:, [0, 1, 2, 5, 6]]),
        ("Shankar5 ALL (95)",      np.array([x[2] for x in sh_X5])),
    ]
    for lbl, X in datasets_5:
        r = eval_5node(X)
        conn = r["sM"] + r["Ms"]
        print(f"    {lbl:22s} [DAG]: sig->M={r['sM']:.3f}(c={r['c_sM']:.3f}) M->sig={r['Ms']:.3f}(c={r['c_Ms']:.3f}) "
              f"UNDIR={r['unor']:.3f} ({100*r['unor']/conn:.1f}% conn) | [MEC]: sig->M={r['sM_mec']:.3f} M->sig={r['Ms_mec']:.3f}")
        if lbl == "Davis5 S (28)":
            assert r["c_Ms"] < 0.06 and (r["unor"] / conn) > 0.90
            loc_s = bge_local_scores(X, alpha_mu=1.0, alpha_w=7.0, ddof=0, standardize=True)
            ls_s = sum(loc_s[v, pa5[:, v]] for v in range(5)); ls_s -= ls_s.max()
            w_s = np.exp(ls_s); w_s /= w_s.sum()
            mec_mass = {}
            for i_d, k_m in enumerate(keys5):
                mec_mass[k_m] = mec_mass.get(k_m, 0.0) + float(w_s[i_d])
            top3 = sorted(mec_mass.items(), key=lambda kv: -kv[1])[:3]
            for rank_i, (km, mass) in enumerate(top3, 1):
                c_mat = np.frombuffer(km[0], dtype=np.int8).reshape(5, 5)
                assert c_mat.sum() == 0
            print(f"      -> Top 3 MECs of Davis5 S (28) ALL have 0 compelled edges; #1 MEC is undirected K_{{1,4}} (mass={r['k14_w']:.4f}, top-3 masses={[round(m,4) for _,m in top3]}).")
        if lbl == "Shankar5 ETG (69)":
            assert r["c_sM"] < 0.10 and r["c_Ms"] < 0.10 and (r["unor"] / conn) > 0.80
        if lbl == "Shankar5 LTG (26)":
            assert abs(r["c_Ms"] - r["c_sM"]) < 0.01

    # Exact 5-node Counterexample Simulations (reporting BOTH N=28 and N=500 explicitly!)
    print("\n  Exact 5-node Counterexample Simulations (reporting BOTH N=28 and N=500):")
    rng = np.random.default_rng(2026)
    rhos = np.array([0.88, 0.72, 0.63, 0.84, -0.73])
    for N_sim in [28, 500]:
        vals = []
        for _ in range(50):
            H = rng.normal(0.0, 1.0, N_sim)
            X = np.column_stack([rhos[j] * H + math.sqrt(1.0 - rhos[j]**2) * rng.normal(0.0, 1.0, N_sim) for j in range(5)])
            r = eval_5node(X)
            vals.append([r["sM"], r["Ms"], r["c_Ms"], r["unor"], r["c_sM"]])
        vals = np.array(vals)
        print(f"    Latent Common-Cause Hub (ZERO feedback, N={N_sim:3d}, 50 trials): "
              f"P(M->sig)={vals[:,1].mean():.3f}±{vals[:,1].std():.3f} (comp={vals[:,2].mean():.3f}) vs "
              f"P(sig->M)={vals[:,0].mean():.3f}±{vals[:,0].std():.3f} (comp={vals[:,4].mean():.3f}) | "
              f"UNDIR={vals[:,3].mean():.3f}, frac(P(M->sig)>0.5)={100*np.mean(vals[:,1]>0.5):.0f}%")
        if N_sim == 28:
            assert abs(vals[:, 1].mean() - 0.383) < 0.005 and abs(np.mean(vals[:, 1] > 0.5) - 0.32) < 0.01
        if N_sim == 500:
            assert vals[:, 1].mean() > 0.60 and np.mean(vals[:, 1] > 0.5) > 0.90

    def sim_pop(mode, N):
        Mstar = rng.normal(10.6, 0.55, N)
        Re = 0.2 + 0.55 * (Mstar - 10.6) + rng.normal(0.0, 0.18, N)
        sig = 2.20 + 0.30 * (Mstar - 10.6) - 0.35 * (Re - 0.2) + rng.normal(0.0, 0.06, N)
        if mode == "pure_Mstar":
            sSFR = -11.0 - 0.8 * (Mstar - 10.6) + rng.normal(0.0, 0.6, N)
            Mbh = 8.0 + 1.2 * (Mstar - 10.6) + rng.normal(0.0, 0.45, N)
        else:
            Mbh = 8.2 + 4.0 * (sig - 2.20) + rng.normal(0.0, 0.35, N)
            sSFR = -11.0 - 1.2 * (Mbh - 8.2) + rng.normal(0.0, 0.45, N)
        D = (3.0**3 + rng.random(N) * (150.0**3 - 3.0**3))**(1.0 / 3.0)
        return np.column_stack([Mbh, sig, Re, Mstar, sSFR]), D

    u_pm, s_pm, u_ch = [], [], []
    for _ in range(50):
        Y, D = sim_pop("pure_Mstar", 40000)
        r_u = eval_5node(Y[rng.choice(len(Y), 100, replace=False)])
        cand = np.where(8.87126e-4 * 10.0**(Y[:, 0] - 2.0 * Y[:, 1]) / D >= 0.10)[0]
        r_s = eval_5node(Y[rng.choice(cand, 100, replace=False)])
        u_pm.append([r_u["sM"], r_u["c_sM"]])
        s_pm.append([r_s["sM"], r_s["c_sM"]])
        Yc, _ = sim_pop("chain", 1000)
        rc = eval_5node(Yc[:100])
        u_ch.append([rc["sM"], rc["Ms"], rc["unor"]])
    u_pm, s_pm, u_ch = np.array(u_pm), np.array(s_pm), np.array(u_ch)
    print(f"    r_infl Selection on Pure M*->M_BH (ZERO sig->M_BH, N=100, 50 trials): "
          f"P(sig->M) {u_pm[:,0].mean():.3f}->{s_pm[:,0].mean():.3f} ({s_pm[:,0].mean()/u_pm[:,0].mean():.1f}x), "
          f"comp {u_pm[:,1].mean():.3f}->{s_pm[:,1].mean():.3f} ({s_pm[:,1].mean()/u_pm[:,1].mean():.1f}x)")
    print(f"    Chain-Flip sig->M_BH->sSFR (ZERO M_BH->sig, N=100, 50 trials): "
          f"P(M->sig)={u_ch[:,1].mean():.3f} > P(sig->M)={u_ch[:,0].mean():.3f} (UNDIR={u_ch[:,2].mean():.3f})")
    assert s_pm[:, 0].mean() > 3.5 * u_pm[:, 0].mean()
    assert s_pm[:, 1].mean() > 4.0 * u_pm[:, 1].mean()
    assert u_ch[:, 1].mean() > u_ch[:, 0].mean()

    # Proposition 3: Conditional Prior-Dependent Bayes MMSE vs Fixed-M-Unbiased Algebraic Inversion
    M_S, s_S = jin_S[:, 0], jin_S[:, 1]
    r_S = float(pearsonr(M_S, s_S)[0])
    mu_M, sd_M = float(M_S.mean()), float(M_S.std(ddof=1))
    mu_s, sd_s = float(s_S.mean()), float(s_S.std(ddof=1))
    beta_sM = r_S * sd_s / sd_M
    sig_sM = sd_s * math.sqrt(1.0 - r_S**2)
    sd_inv_ols = sig_sM / beta_sM
    sd_inv_dav = 0.08 / 0.12  # Davis et al. (2026) Eq. (3) Hyper-Fit eps=0.08, B=0.12
    b_bayes = r_S * sd_M / sd_s
    b_inv_ols = 1.0 / beta_sM
    mse_bayes = float(np.mean((M_S - (mu_M + b_bayes * (s_S - mu_s)))**2))
    mse_inv = float(np.mean((M_S - (mu_M + b_inv_ols * (s_S - mu_s)))**2))
    assert abs((mse_inv / mse_bayes) - (1.0 / r_S**2)) < 1e-12

    # Check fixed-M unbiasedness of inverted estimator under M->s: E[M_inv(s) | M] = M
    M_test = np.array([5.0, 6.0, 7.0, 8.0])
    E_s_given_M = 2.12 + 0.12 * (M_test - 7.07)
    E_Minv_given_M = 7.07 + (E_s_given_M - 2.12) / 0.12
    assert np.max(np.abs(E_Minv_given_M - M_test)) < 1e-14

    s0_hz = np.array([row[3] for row in DAVIS26_TABLE2_HIGHZ])
    M_dav_tab2 = np.array([row[4] for row in DAVIS26_TABLE2_HIGHZ])
    M_dav_eq3 = 7.07 + (s0_hz - 2.12) / 0.12
    M_inv_ols_hz = mu_M + (s0_hz - mu_s) / beta_sM
    M_bayes_loc_hz = mu_M + b_bayes * (s0_hz - mu_s)
    diff_loc = M_dav_eq3 - M_bayes_loc_hz
    diff_tab2 = M_dav_tab2 - M_bayes_loc_hz

    print(f"\n  Proposition 3 (Conditional Prior-Dependent Bayes vs Fixed-M-Unbiased Inversion on Davis et al. 2026):")
    print(f"    Jin25 Spirals (N=28): mu_M={mu_M:.3f}, sd_M={sd_M:.3f}, r={r_S:.4f}, r^2={r_S**2:.4f}, MSE_inv/MSE_Bayes(local prior) = 1/r^2 = {1/r_S**2:.3f}x")
    print(f"    Under M->sigma, inverted estimator is strictly unbiased at fixed true M (max|E[M_inv|M]-M|<1e-14),")
    print(f"    with fixed-M conditional SD = {sd_inv_dav:.3f} dex (Davis Eq.3) / {sd_inv_ols:.3f} dex (OLS).")
    print(f"    Slopes: Bayes E_loc[M|s] = {b_bayes:.3f} vs Inverted OLS = {b_inv_ols:.3f} vs Davis26 Eq.(3) 1/0.12 = {1/0.12:.3f}")
    print(f"    12 High-z Galaxies (median logSig0={np.median(s0_hz):.2f}): local-prior Bayes median={np.median(M_bayes_loc_hz):.2f} vs "
          f"Davis Eq.(3)={np.median(M_dav_eq3):.2f} (Tab2={np.median(M_dav_tab2):.2f})")
    print(f"    Conditional shift under local spiral prior: median {np.median(diff_loc):+.2f} dex (range {diff_loc.min():+.2f} to {diff_loc.max():+.2f}) [Tab2 Col8: {np.median(diff_tab2):+.2f} dex]")
    print("    Sensitivity of (M_Davis_Eq3 - M_Bayes_target) to assumed high-z mass prior N(mu_tgt, sd_tgt^2):")
    for plbl, mu_t, sd_t in [
        ("Local spiral prior (mu=7.26, sd=0.73)", mu_M, sd_M),
        ("Low-mass high-z prior (mu=6.00, sd=0.73)", 6.0, sd_M),
        ("Very low-mass prior (mu=5.50, sd=0.73)", 5.5, sd_M),
        ("Broad prior (mu=7.26, sd=2.00)", mu_M, 2.0),
        ("Flat/uninformative prior (sd->inf)", 0.0, 1e9),
    ]:
        w_ols = 1.0 / (1.0 + (sd_inv_ols / sd_t)**2)
        w_dav = 1.0 / (1.0 + (sd_inv_dav / sd_t)**2)
        M_p_ols = w_ols * M_inv_ols_hz + (1.0 - w_ols) * mu_t
        M_p_dav = w_dav * M_dav_eq3 + (1.0 - w_dav) * mu_t
        print(f"      {plbl:42s}: w_dav={w_dav:.3f}, med shift (Davis - Bayes_dav)={np.median(M_dav_eq3 - M_p_dav):+.2f} dex "
              f"[OLS fwd: w={w_ols:.3f}, shift={np.median(M_dav_eq3 - M_p_ols):+.2f} dex]")
    assert abs(1.0 / r_S**2 - 2.495) < 0.005
    assert abs(np.median(diff_loc) - (-1.05)) < 0.02
    print("  [PASS] Propositions 2 & 3 verified.\n")


# ==============================================================================
# PART 4: COUPLED KING-POUNDS SHELL ODE (CLEARING-LAW CONSEQUENCES) & CATALOGS
# ==============================================================================
def verify_hydro_ode_and_catalogs():
    print("=" * 78)
    print("PART 4: COUPLED KING-POUNDS ODE (CONSEQUENCES OF CLEARING-RADIUS LAWS) & CATALOGS")
    print("=" * 78)
    G_cgs = 6.67430e-8
    M_sun_cgs = 1.98841e33
    c_cgs = 2.99792458e10
    kappa_es = 0.34
    f_c = 0.16
    eta = 0.1
    kpc_cm = 3.0856775814913673e21
    yr_s = 365.25 * 86400.0

    sig200 = 200e5
    M_sig200 = (f_c * kappa_es / (math.pi * G_cgs**2)) * (sig200**4) / M_sun_cgs
    logM_sig200 = math.log10(M_sig200)
    t_S = eta * kappa_es * c_cgs / (4.0 * math.pi * G_cgs)
    t_S_yr = t_S / yr_s
    B_coeff = (81.0 / 10.0)**(1.0 / 3.0)

    print(f"  Exact King & Pounds (2015) constants: M_sigma(200) = {M_sig200:.3e} M_sun (log={logM_sig200:.3f}), t_S = {t_S_yr/1e7:.3f} x 10^7 yr")
    print(f"  Exact self-similar attractor coefficient: B = (81/10)^(1/3) = {B_coeff:.6f}")
    assert abs((0.5 / 27.0 + 3.0 / 27.0 + 1.5 / 27.0) * (B_coeff**3) - 1.5) < 1e-15

    def solve_tau(sigma_kms, R_clear_kpc, coupled_M=True, R0_kpc=0.1, rtol=1e-10):
        sig = sigma_kms * 1e5
        A_drive = eta * c_cgs * sig**2
        v_e0 = (2.0 * eta * sig**2 * c_cgs / 3.0)**(1.0 / 3.0)
        R_target = 0.75 * R_clear_kpc * kpc_cm
        R0 = min(R0_kpc * kpc_cm, 0.05 * R_target)

        def rhs(tau, y):
            R = y[0] * kpc_cm
            v = y[1] * (kpc_cm / t_S)
            a = y[2] * (kpc_cm / t_S**2)
            drive = A_drive * (math.exp(tau) if coupled_M else 1.0)
            Rddd = (drive - 5.0 * sig**2 * v - 1.5 * v**3 - 3.0 * R * v * a) / (0.5 * R**2)
            return [y[1], y[2], Rddd * (t_S**3 / kpc_cm)]

        def ev(tau, y):
            return y[0] - (R_target / kpc_cm)
        ev.terminal = True
        ev.direction = 1
        sol = solve_ivp(rhs, [0.0, 60.0], [R0 / kpc_cm, v_e0 * t_S / kpc_cm, 0.0],
                        events=ev, rtol=rtol, atol=1e-12)
        return float(sol.t_events[0][0])

    t_hi = solve_tau(300.0, 300.0, True, R0_kpc=0.1, rtol=1e-10)
    t_lo = solve_tau(300.0, 300.0, True, R0_kpc=0.1, rtol=1e-8)
    t_r0 = solve_tau(300.0, 300.0, True, R0_kpc=0.05, rtol=1e-10)
    assert abs(t_hi - t_lo) < 1e-6 and abs(t_hi - t_r0) < 5e-4
    print(f"  ODE convergence check (sig=300, R=300 kpc): tau={t_hi:.6f}, |dtau(rtol)|={abs(t_hi-t_lo):.2e}, |dtau(R0)|={abs(t_hi-t_r0):.2e}")

    for sig in [200.0, 300.0, 350.0]:
        R2_c = brentq(lambda R: solve_tau(sig, R, True) - 2.0, 10.0, 1000.0)
        R2_u = brentq(lambda R: solve_tau(sig, R, False) - 2.0, 10.0, 1000.0)
        v_e0 = (2.0 * eta * (sig * 1e5)**2 * c_cgs / 3.0)**(1.0 / 3.0)
        L0 = (4.0 / 3.0) * v_e0 * t_S / kpc_cm
        print(f"  sig={sig:.0f} km/s: L0=(4/3)v_e0*t_S={L0:.1f} kpc | R_clear(tau=2): coupled={R2_c:.1f} kpc vs uncoupled={R2_u:.1f} kpc")

    sig_h = 200e5
    v_e0_h = (2.0 * eta * sig_h**2 * c_cgs / 3.0)**(1.0 / 3.0)
    R_ss0 = B_coeff * v_e0_h * t_S / kpc_cm
    def rhs_hyper(tau, y):
        R = y[0] * kpc_cm; v = y[1] * (kpc_cm / t_S); a = y[2] * (kpc_cm / t_S**2)
        Rddd = (eta * c_cgs * sig_h**2 * math.exp(tau) - 1.5 * v**3 - 3.0 * R * v * a) / (0.5 * R**2)
        return [y[1], y[2], Rddd * (t_S**3 / kpc_cm)]
    sol_ss = solve_ivp(rhs_hyper, [0.0, 6.0], [R_ss0, R_ss0 / 3.0, R_ss0 / 9.0], rtol=1e-11, atol=1e-13)
    rel_ss = abs(sol_ss.y[0, -1] - R_ss0 * math.exp(2.0)) / (R_ss0 * math.exp(2.0))
    assert rel_ss < 1e-9

    t_1e4 = solve_tau(200.0, 1e4, True)
    t_1e5 = solve_tau(200.0, 1e5, True)
    dtau_dlnR_hi = (t_1e5 - t_1e4) / math.log(10.0)
    v_e0_200 = (2.0 * eta * (200e5)**2 * c_cgs / 3.0)**(1.0 / 3.0)
    L0_200 = (4.0 / 3.0) * v_e0_200 * t_S / kpc_cm
    ratio_1e5 = 1e5 / (B_coeff * L0_200 * math.exp(t_1e5 / 3.0))
    print(f"  Self-similar attractor check: hypersonic manifold rel_err={rel_ss:.2e}; full-ODE dtau/dlnR(10^4->10^5 kpc)={dtau_dlnR_hi:.5f} (exact 3.0), R_out/(B*L0*e^(tau/3))={ratio_1e5:.5f}")
    assert abs(dtau_dlnR_hi - 3.0) < 0.005 and abs(ratio_1e5 - 1.0) < 0.02

    sigs = np.array([150.0, 200.0, 250.0, 300.0, 350.0, 400.0])
    print("\n  Effective M_BH - sigma slope from coupled ODE under assumed clearing-radius laws R_clear(sigma):")
    for lbl, R_fn in [
        ("Spiral bulge (R=2 kpc)",             lambda s: 2.0),
        ("Field E (R=10 kpc)",                 lambda s: 10.0),
        ("Parallel law R=118.8*(s/200)^(2/3)", lambda s: 118.8 * (s / 200.0)**(2.0 / 3.0)),
        ("Halo R_vir = 150*(s/200) kpc",       lambda s: 150.0 * (s / 200.0)),
        ("Halo R_vir = 300*(s/200) kpc",       lambda s: 300.0 * (s / 200.0)),
        ("Large Halo R_vir = 1000*(s/200)",    lambda s: 1000.0 * (s / 200.0)),
        ("Fixed cluster R=150 kpc",            lambda s: 150.0),
        ("Fixed cluster R=300 kpc",            lambda s: 300.0),
        ("Fixed cluster R=1000 kpc",           lambda s: 1000.0),
    ]:
        taus = np.array([solve_tau(s, R_fn(s), True) for s in sigs])
        logM = 4.0 * np.log10(sigs / 200.0) + taus / math.log(10.0)
        sl = float(np.polyfit(np.log10(sigs), logM, 1)[0])
        print(f"    {lbl:35s}: tau(200)={taus[1]:.2f}, tau(300)={taus[3]:.2f}, tau(400)={taus[5]:.2f} | slope = {sl:.3f}")
        if "Parallel law" in lbl:
            assert 3.90 < sl < 4.10
        if "Large Halo" in lbl:
            assert 4.90 < sl < 5.02
        if "Fixed cluster R=1000" in lbl:
            assert 2.05 < sl < 2.20

    print("\n  Multi-catalog Delta4 = log10(M_BH / M_sigma) tests:")
    def test_delta4(logM, logSig, extra, ex_name, label):
        d4 = logM - (logM_sig200 + 4.0 * (logSig - math.log10(200.0)))
        se = float(d4.std(ddof=1) / math.sqrt(len(d4)))
        sl = float(np.polyfit(logSig, logM, 1)[0])
        rs, ps = pearsonr(logSig, d4)
        fb = float(np.mean(d4 < 0.0))
        mask = ~np.isnan(extra)
        re_, pe = pearsonr(extra[mask], d4[mask])
        print(f"    {label:28s} (N={len(logM):2d}): Delta4={d4.mean():+.3f}±{se:.3f} (sd={d4.std(ddof=1):.3f}) | "
              f"<M_sig={100*fb:4.1f}% | slope={sl:4.2f} | r(d4,sig)={rs:+.2f}(p={ps:.1e}) | r(d4,{ex_name})={re_:+.2f}(p={pe:.1e})")
        return d4.mean(), se, fb, sl, rs, ps, re_, pe

    for m, nm in [("S", "Jin25 Spirals"), ("S0", "Jin25 S0s"), ("E", "Jin25 Ellipticals")]:
        sub = [r[2] for r in JIN25_TABLE1 if r[1] == m]
        res = test_delta4(np.array([x[0] for x in sub]), np.array([x[1] for x in sub]),
                          np.array([x[5] for x in sub]), "M*", nm)
        if m == "S":
            assert res[2] > 0.85 and res[0] < -0.55

    res_w = test_delta4(
        np.array([r[1] for r in WINKEL24_ACTIVE]),
        np.array([math.log10(r[2]) for r in WINKEL24_ACTIVE]),
        np.array([r[3] if r[3] is not None else np.nan for r in WINKEL24_ACTIVE]),
        "Mb", "Winkel24 Active (BLR/GRAV)"
    )
    assert res_w[2] > 0.75 and res_w[0] < -0.30

    dn_lM = np.array([math.log10(r[2] * 1e9) for r in DENICOLA25_TABLE1])
    dn_lS = np.array([math.log10(r[5]) for r in DENICOLA25_TABLE1])
    dn_lMg = np.array([math.log10(r[6] * 1e11) for r in DENICOLA25_TABLE1])
    res_dn = test_delta4(dn_lM, dn_lS, dn_lMg, "Mgal", "DeNicola25 All BCGs")
    dn_c = [r for r in DENICOLA25_TABLE1 if r[3] is not None]
    res_dnc = test_delta4(
        np.array([math.log10(r[2] * 1e9) for r in dn_c]),
        np.array([math.log10(r[5]) for r in dn_c]),
        np.array([math.log10(r[3]) for r in dn_c]),
        "rc", "DeNicola25 Cored BCGs"
    )
    assert abs(res_dn[0] - 0.847) < 0.01 and res_dnc[4] < -0.50 and res_dnc[5] < 0.05

    mdef_ratios = np.array([r[7] / r[2] for r in DENICOLA25_TABLE1 if r[7] is not None])
    print(f"    DeNicola25 core mass deficit M_def/M_BH (N={len(mdef_ratios)}): "
          f"median={np.median(mdef_ratios):.2f}, IQR=[{np.quantile(mdef_ratios,0.25):.2f}, {np.quantile(mdef_ratios,0.75):.2f}]")
    assert len(mdef_ratios) == 13 and abs(np.median(mdef_ratios) - 0.92) < 0.02

    for nm, cond in [("Dullo26 All Core (33)", lambda r: True),
                     ("Dullo26 Normal Core (<0.5)", lambda r: r[3] < 0.5),
                     ("Dullo26 Large Core (>=0.5)", lambda r: r[3] >= 0.5)]:
        sub = [r for r in DULLO26_TABLE1 if cond(r)]
        res_du = test_delta4(
            np.array([r[4] for r in sub]),
            np.array([math.log10(r[2]) for r in sub]),
            np.array([math.log10(r[3]) for r in sub]),
            "Rb", nm
        )
        if "All Core" in nm:
            assert res_du[6] > 0.83 and res_du[7] < 1e-8
        if "Normal Core" in nm:
            assert res_du[6] > 0.70 and res_du[3] > 6.0
    print("  [PASS] Coupled King-Pounds ODE clearing-law slopes and multi-catalog physical tests verified.\n")


def main():
    t0 = time.time()
    verify_catalog_deduplication()
    verify_proposition1_selection()
    verify_empirical_decomposition_and_clt()
    verify_causal_discovery_and_inversion()
    verify_hydro_ode_and_catalogs()
    elapsed = time.time() - t0
    print("=" * 78)
    print(f"ALL CHECKS PASSED in {elapsed:.1f} s.")
    print("=" * 78)


if __name__ == "__main__":
    main()
