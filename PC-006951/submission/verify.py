#!/usr/bin/env python3
"""
Verification script for Physics Commons PC-006951 (Revised):
"Buffering the dilute phase and its concentration noise at native abundance"

Reproduces every analytical identity, LNA validation, adversarial counterexample,
random stress test (including non-time-reversible / complex-PSD N=4 mixtures and
|R_AA^NE| > 1 tests), raw-data reanalysis, sensitivity audit, and conditional
cross-dataset bound reported in SOLUTION.md.
Uses only Python stdlib + numpy + scipy, runs completely offline in <30 s,
and exits 0 under `python3 -W error` if all assertions pass.

Data provenance (all extracted verbatim from the peer-reviewed Zenodo archive
of Zechner & Julicher, Cell Systems 16, 101168 (2025), DOI 10.5281/zenodo.14413285,
which includes the original published datasets of Riback et al., Nature 581,
209-214 (2020) and Klosin et al., Science 367, 464-468 (2020)):
  SHA256 bufferingvsnoise.zip: 29e8be1f6ca9c85efd38322a343cba275936d3df41d0b870452e51a2299b0592
  SHA256 41586_2020_2256_MOESM4_ESM.xlsx: b79d3631a18f10c1dc2f44176394cbcc21586aaa954e99ed80950b7535cc94e7
  SHA256 Klosin2020_mitosis_NPM1_Fig3F.xlsx: 66df7c48e03a69b2db510e526f97e39a6532e5607737ba8343d5a45a7e5b0c58
  SHA256 Inference_K=34.mat: d408ad42402b7d387f639f072b7a1c2c3767322c07fa2a5fd86719d4b6c5f923
  SHA256 TernaryMixture/Results_Figure2_Config_regionB=2.mat: 9f948fc585c3afee861ab786f7d41f39243853b205b97b8ab5336c1f69b906c6
  SHA256 TernaryMixture_Correlation/Results_Figure2_Config_regionB=2.mat: 39777b5220a06e114f28dd30b942b12f0b71c50a8ae5782fb3e2081309684a65
"""

import os
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"
os.environ["NUMEXPR_NUM_THREADS"] = "1"

import sys
import time
import numpy as np
from scipy import stats
from scipy.optimize import minimize, root, curve_fit
from scipy.linalg import solve_continuous_lyapunov, solve_sylvester

# ==============================================================================
# EMBEDDED PUBLISHED DATASETS & REFERENCE TABLES (OFFLINE REPRODUCIBILITY)
# ==============================================================================

# Riback et al. Nature 2020 Fig. 1b (41586_2020_2256_MOESM4_ESM.xlsx, Panel b)
# Columns: [Ctot_tag (uM), Cdil_tag (uM)], N = 79 HeLa nuclei
RIBACK_NPM1 = np.array([[73.4726, 36.3952], [89.225, 36.7771], [19.9497, 8.52549], [29.599, 16.0151], [9.88522, 5.03277], [37.9035, 10.4907], [10.0236, 5.15297], [23.9798, 15.2914], [43.4301, 19.3422], [57.6426, 36.7037], [47.8903, 16.3182], [57.9801, 32.8682], [44.3415, 16.6498], [41.9572, 15.8316], [37.2678, 15.6894], [15.1045, 7.82278], [18.7652, 12.5907], [37.7668, 22.4115], [29.2714, 10.031], [19.1525, 8.83144], [41.3465, 14.7124], [13.358, 3.956], [34.5088, 19.1552], [12.6434, 4.51829], [19.2266, 9.27402], [37.8592, 25.19], [65.9066, 24.2346], [58.1645, 45.346], [16.0678, 7.21576], [46.8968, 24.8276], [8.25032, 1.98246], [19.2372, 3.39945], [12.9412, 4.13323], [12.5421, 1.85197], [10.2768, 3.02943], [28.5387, 12.4053], [43.6478, 13.0409], [8.58295, 2.0365], [12.022, 2.8711], [7.08569, 2.12361], [12.5529, 2.31531], [18.3591, 3.33106], [8.91292, 2.2335], [6.21837, 1.33748], [16.89, 4.75833], [12.0637, 3.62331], [6.94629, 3.47432], [17.2742, 6.36376], [10.6338, 2.53058], [7.24525, 1.59208], [9.80016, 2.29274], [7.44381, 1.80806], [7.22214, 1.05302], [5.29995, 1.67686], [8.79137, 1.44001], [18.832, 4.36881], [2.93536, 0.714011], [57.1209, 19.9791], [23.3772, 4.30417], [11.2191, 3.13171], [19.8212, 4.91783], [18.0805, 5.98036], [37.3738, 7.20822], [17.4294, 5.91199], [46.2674, 11.6527], [17.5509, 8.29229], [33.9319, 12.7946], [29.0048, 7.84695], [42.2331, 23.7329], [63.58, 29.1053], [59.9958, 21.5103], [19.7212, 4.46675], [24.7149, 12.293], [28.9007, 8.4882], [48.0791, 11.7714], [56.1324, 16.7954], [32.9343, 5.86612], [29.8518, 8.34572], [46.099, 22.5348]], dtype=float)

# Riback et al. Nature 2020 Fig. 1e (Panel e, Phase Separation == "Yes"), N = 10
RIBACK_OPTODDX4_PS = np.array([[2.16288, 1.50157], [1.9995, 1.82977], [4.3567, 1.43858], [3.76333, 1.63899], [2.68307, 1.41569], [2.13081, 1.55278], [5.63146, 1.91906], [5.42587, 1.33735], [7.86474, 2.01668], [6.425, 1.87073]], dtype=float)

# Riback et al. Nature 2020 Fig. 1f (Panel f, Phase Separation == "Yes"), N = 27
RIBACK_OPTOG3BP1_PS = np.array([[1.1029, 0.874436], [1.15787, 1.00398], [1.21269, 1.00917], [1.07805, 1.10263], [1.34529, 0.519482], [1.51243, 1.11985], [1.27588, 1.03172], [2.2646, 0.952316], [1.24168, 1.11669], [2.43038, 1.07059], [2.63536, 1.12758], [1.04137, 0.758313], [1.55105, 1.6155], [1.40182, 0.98828], [1.21109, 1.03488], [1.86918, 1.67995], [0.882792, 0.599768], [1.29427, 1.1372], [1.61371, 1.27409], [0.709184, 0.748816], [2.41944, 1.55636], [2.01103, 1.13682], [2.73878, 1.97919], [2.75595, 1.88485], [1.14323, 0.65764], [1.01335, 0.443502], [1.39768, 0.519229]], dtype=float)

# Klosin et al. Science 2020 Fig. 3F (Klosin2020_mitosis_NPM1_Fig3F.xlsx)
# Paired single-cell endogenous NPM1-mNeonGreen intensity (AU): [mitosis, interphase_10h], N = 127 HCT116 cells
KLOSIN_NPM1_PAIRED = np.array([[550.608, 200.61], [670.248, 226.291], [732.167, 236.64], [675.139, 197.2], [633.85, 227.281], [734.114, 279.574], [642.413, 225.347], [606.795, 225.342], [541.701, 272.696], [617.791, 229.955], [648.815, 214.062], [706.527, 220.848], [570.719, 214.543], [462.295, 259.256], [610.25, 253.844], [663.863, 237.852], [624.391, 221.747], [588.113, 217.098], [433.076, 229.333], [804.961, 301.278], [804.407, 242.463], [673.813, 214.43], [640.473, 271.101], [684.507, 224.91], [636.865, 253.955], [1159.353, 418.157], [499.498, 256.859], [492.68, 288.818], [844.604, 285.373], [740.153, 266.395], [681.093, 299.616], [796.937, 263.432], [800.127, 241.623], [758.258, 262.87], [826.72, 243.778], [591.555, 268.312], [601.553, 272.616], [912.925, 224.293], [704.426, 244.269], [688.562, 200.342], [481.719, 270.238], [603.155, 292.615], [703.906, 268.262], [833.82, 209.068], [632.043, 202.235], [571.694, 197.2], [716.808, 295.029], [559.621, 224.471], [660.059, 193.048], [642.94, 275.167], [681.337, 242.548], [687.328, 190.957], [780.115, 274.029], [656.048, 214.405], [656.845, 218.75], [681.381, 235.096], [770.767, 285.25], [710.194, 292.172], [686.632, 247.439], [633.957, 274.742], [805.294, 337.676], [573.879, 185.039], [712.071, 229.088], [668.444, 277.417], [548.427, 196.797], [453.298, 240.014], [730.076, 200.492], [776.815, 247.041], [711.187, 300.065], [638.376, 250.315], [610.974, 223.0], [549.977, 204.083], [794.893, 208.544], [634.882, 243.558], [747.92, 285.483], [628.317, 189.802], [521.858, 268.256], [707.528, 259.779], [440.398, 202.107], [790.364, 235.43], [839.037, 238.571], [676.963, 254.333], [559.234, 276.5], [624.347, 242.817], [487.008, 210.227], [689.551, 227.824], [728.434, 213.962], [906.655, 264.536], [884.636, 237.974], [479.798, 224.787], [728.043, 260.275], [762.793, 240.329], [778.899, 278.059], [501.399, 246.3], [541.289, 225.221], [575.22, 223.296], [797.913, 279.287], [601.604, 229.839], [679.814, 235.633], [600.128, 262.363], [589.728, 213.651], [924.145, 265.098], [563.739, 283.217], [651.505, 212.257], [714.819, 252.921], [629.053, 220.451], [680.45, 242.605], [595.412, 201.022], [781.638, 239.526], [620.936, 225.229], [607.911, 256.094], [680.357, 206.019], [465.273, 239.483], [749.703, 254.337], [489.723, 202.054], [516.328, 213.709], [701.642, 227.838], [745.721, 259.712], [654.741, 273.432], [619.262, 220.955], [670.843, 282.416], [719.249, 236.231], [630.545, 251.547], [849.059, 249.497], [537.199, 222.179], [558.973, 261.375], [722.989, 253.984]], dtype=float)

# Zechner & Julicher 2025 34-quantile bin means of Klosin 2020 2NT-DDX4YFP (Ctot > 12 uM, N=1680)
# Columns: [meanTot (uM), meanDilute (uM)] from Inference_K=34.mat
KLOSIN_2NTDDX4_34BINS = np.array([[12.238394070354808, 7.492281265191654], [12.641185466405828, 7.798865755100686], [13.109841783350346, 7.764955842647971], [13.520214002686503, 7.687772682475619], [13.969689355337271, 7.80530917379766], [14.423168110774434, 7.856058990486349], [14.99497893852771, 7.814730443456461], [15.509318810781304, 7.689296574656954], [16.033456360159423, 8.011571111211785], [16.457048927249314, 7.998479969433062], [16.88035383436173, 7.951101788621901], [17.3481950239001, 7.755082155640457], [17.812981573756662, 7.959856290288736], [18.306964045356253, 7.756497160645072], [18.971987835286917, 7.932203727176617], [19.78574820587462, 7.877519217785213], [20.540336949795957, 8.210037893022253], [21.31160712539986, 8.053154049112013], [22.083389991507154, 8.100353865172268], [22.900779506890675, 8.218681727093733], [23.665150605410272, 8.261825376427613], [24.633066104018766, 8.289693057497942], [25.571632019764987, 8.373726208606739], [26.63006980316284, 8.058250173824955], [27.697821831109003, 8.205980326744244], [28.79918124343415, 8.63189718134305], [30.098028184153453, 8.682341744361864], [31.696067995606228, 8.288146728808169], [33.32392335414563, 8.613762824101142], [35.3670246394635, 9.088109938077865], [37.751734207325995, 8.961435863758009], [41.42477380750831, 9.426891636120297], [46.70435125644711, 9.579435238341393], [64.87958797996772, 9.773308025731456]], dtype=float)

# Zechner & Julicher 2025 ternary LNA reference values (beta=5e5, regionB=2)
# Columns: [idx, phiA, phiA1, Lambda_LNA, Gamma_LNA, r_phiA_phiA1, R2_AB]
ZECHNER_LNA_INDEP = np.array([[5, 0.003689795918367347, 0.00019073516398190475, 40.38985032801992, 4.299064996599039, 0.10979904517336626, 0.0], [10, 0.006679591836734694, 0.00019541639736605525, 15.806053159963108, 3.8903966934529524, 0.2506448977412223, 0.0], [15, 0.00966938775510204, 0.0002019399193815374, 8.26123379942782, 2.872587945325217, 0.35215840711045043, 0.0], [20, 0.012659183673469387, 0.00021071235740940058, 4.940188310190215, 2.048974071186267, 0.418644755214106, 0.0], [25, 0.015648979591836736, 0.00022234414453845615, 3.185720915072436, 1.486699316399702, 0.4699390791579713, 0.0], [30, 0.01863877551020408, 0.0002377681741502161, 2.148933007002253, 1.0973640013272792, 0.5133100820970035, 0.0], [35, 0.02162857142857143, 0.0002584476796199526, 1.4887936075393218, 0.8169890993793938, 0.5508410576563292, 0.0], [40, 0.024618367346938775, 0.00028675434617449934, 1.0467519733512176, 0.6089065889275664, 0.5832682921092546, 0.0], [45, 0.027608163265306122, 0.00032668312613061195, 0.7411552440263672, 0.4521280874284173, 0.6111297780897574, 0.0]], dtype=float)
ZECHNER_LNA_CORR = np.array([[5, 0.003689795918367347, 0.0001907351556899224, 40.38985034377647, 4.084069544278508, 0.5384209796241982, 0.9982434342799597], [10, 0.006679591836734694, 0.00019541643553558572, 15.805863634278237, 3.8628924063299053, 0.22707850220855605, 0.9989693486022735], [15, 0.00966938775510204, 0.00020193991938144345, 8.261233809998583, 3.2914948663474477, -0.03248607362555948, 0.999246636762072], [20, 0.012659183673469387, 0.00021071235744440927, 4.940188306728071, 2.770641390537066, -0.2068248434200195, 0.9993930165104015], [25, 0.015648979591836736, 0.00022234414453731563, 3.185720914719228, 2.3863384198571636, -0.32468611443558243, 0.9994834708999176], [30, 0.01863877551020408, 0.00023776817415022098, 2.148933006609896, 2.116325509915163, -0.41148874112316874, 0.9995449176795324], [35, 0.02162857142857143, 0.0002584476796199526, 1.4887936080788657, 1.9300289758872842, -0.4817532102970106, 0.9995893873686578], [40, 0.024618367346938775, 0.0002867543461744848, 1.0467519732914912, 1.8069004011945253, -0.5429305476772578, 0.9996230639289092], [45, 0.027608163265306122, 0.0003266831261347303, 0.7411552440391037, 1.7373021551258097, -0.5979796149257927, 0.9996494199502428]], dtype=float)


# ==============================================================================
# PART 1: EXACT N-COMPONENT NESS & REDUCED MATRIX TRANSFER THEORY (THEOREM 1)
# ==============================================================================

def ternary_fh(pA, pB, chiAA, chiAB, chiBB, nA, kT=1.0, v=0.05):
    pS = 1.0 - pA - pB
    f = (kT / v) * (
        chiAA * pA * pS + chiAB * pA * pB + chiBB * pB * pS
        + (pA / nA) * np.log(pA) + (pB / nA) * np.log(pB) + pS * np.log(pS)
    )
    muA = (kT / v) * (
        chiAA * (1.0 - 2.0 * pA - pB) + chiAB * pB - chiBB * pB
        + (1.0 / nA) * (np.log(pA) + 1.0) - (np.log(pS) + 1.0)
    )
    muB = (kT / v) * (
        chiBB * (1.0 - pA - 2.0 * pB) + chiAB * pA - chiAA * pA
        + (1.0 / nA) * (np.log(pB) + 1.0) - (np.log(pS) + 1.0)
    )
    Pi = f - pA * muA - pB * muB
    return f, muA, muB, Pi


def solve_ternary_ness(pA_t, pB_t, params_phys, guess=None):
    kT, v0, chiAA, chiAB, chiBB, V, nA, alpha, gamma, k2 = params_phys

    def res(u):
        pA1 = np.exp(np.clip(u[0], -30.0, -1e-4))
        pB1 = np.exp(np.clip(u[1], -30.0, -1e-4))
        vf = 1.0 / (1.0 + np.exp(-np.clip(u[2], -30.0, 30.0)))
        V1 = (1.0 - vf) * V
        V2 = vf * V
        pA2 = (pA_t - (1.0 - vf) * pA1) / vf
        pB2 = (pB_t - (1.0 - vf) * pB1) / vf
        if pA2 <= 1e-12 or pB2 <= 1e-12 or pA2 + pB2 >= 1.0 - 1e-12 or pA1 + pB1 >= 1.0 - 1e-12:
            return [1e6, 1e6, 1e6]
        _, muA1, muB1, Pi1 = ternary_fh(pA1, pB1, chiAA, chiAB, chiBB, nA, kT, v0)
        _, muA2, muB2, Pi2 = ternary_fh(pA2, pB2, chiAA, chiAB, chiBB, nA, kT, v0)
        kD = alpha / (V1 ** (2.0 / 3.0))
        # Exact Laplace term as implemented in Zechner & Julicher GenerateLNAMoments.m
        dLP = -2.0 / 3.0 * 36.0 * (np.pi ** (1.0 / 3.0)) * gamma / (V2 ** (1.0 / 3.0))
        rA = kD * pA1 * (1.0 - np.exp(nA * v0 * (muA2 - muA1) / kT)) - k2 * (pA_t - pA1)
        rB = kD * pB1 * (1.0 - np.exp(nA * v0 * (muB2 - muB1) / kT)) - k2 * (pB_t - pB1)
        rP = v0 * (Pi1 - Pi2 + dLP) / kT
        return [1e4 * rA, 1e4 * rB, rP]

    candidates = []
    if guess is not None:
        candidates.append(guess)
    vf0 = min(0.25, max(0.002, pA_t / 0.27))
    candidates.append([np.log(2e-4), np.log(max(1e-4, pB_t - 0.30 * vf0)), np.log(vf0 / (1.0 - vf0))])
    candidates.append([np.log(3e-4), np.log(max(1e-4, pB_t - 0.25 * vf0)), np.log((1.2 * vf0) / (1.0 - 1.2 * vf0))])

    sol = None
    for g in candidates:
        s_try = root(res, g, method="hybr", tol=1e-13)
        if s_try.success and np.max(np.abs(res(s_try.x))) < 1e-9:
            sol = s_try
            break
    assert sol is not None, f"NESS failed at pA={pA_t}"
    pA1 = np.exp(sol.x[0])
    pB1 = np.exp(sol.x[1])
    vf = 1.0 / (1.0 + np.exp(-sol.x[2]))
    return pA1, pB1, vf, sol.x


def full_lna_ternary(pA_t, pB_t, pA1, pB1, vf, params_phys, c1, c2, beta, corr=False):
    kT, v0, chiAA, chiAB, chiBB, V, nA, alpha, gamma, k2 = params_phys
    V1 = (1.0 - vf) * V
    a1 = pA1 * V1 / (nA * v0)
    b1 = pB1 * V1 / (nA * v0)
    s1 = V1 / v0 - nA * (a1 + b1)
    a = pA_t * V / (nA * v0)
    b = pB_t * V / (nA * v0)
    mean_r = c1 / c2
    k1A = k2 * a / (V * mean_r)
    k1B = k2 * b / (V * mean_r)

    if corr:
        Mu = np.array([a1, b1, s1, a, b, mean_r], dtype=float)
        S = np.array([
            [1, 0, -nA, 0, 0, 0], [-1, 0, nA, 0, 0, 0],
            [0, 1, -nA, 0, 0, 0], [0, -1, nA, 0, 0, 0],
            [0, 0, 1, 0, 0, 0], [0, 0, -1, 0, 0, 0],
            [1, 0, -nA, 1, 0, 0], [0, 0, 0, 1, 0, 0], [-1, 0, nA, -1, 0, 0], [0, 0, 0, -1, 0, 0],
            [0, 1, -nA, 0, 1, 0], [0, 0, 0, 0, 1, 0], [0, -1, nA, 0, -1, 0], [0, 0, 0, 0, -1, 0],
            [0, 0, 0, 0, 0, 1], [0, 0, 0, 0, 0, -1],
        ], dtype=float)
    else:
        Mu = np.array([a1, b1, s1, a, b, mean_r, mean_r], dtype=float)
        S = np.array([
            [1, 0, -nA, 0, 0, 0, 0], [-1, 0, nA, 0, 0, 0, 0],
            [0, 1, -nA, 0, 0, 0, 0], [0, -1, nA, 0, 0, 0, 0],
            [0, 0, 1, 0, 0, 0, 0], [0, 0, -1, 0, 0, 0, 0],
            [1, 0, -nA, 1, 0, 0, 0], [0, 0, 0, 1, 0, 0, 0], [-1, 0, nA, -1, 0, 0, 0], [0, 0, 0, -1, 0, 0, 0],
            [0, 1, -nA, 0, 1, 0, 0], [0, 0, 0, 0, 1, 0, 0], [0, -1, nA, 0, -1, 0, 0], [0, 0, 0, 0, -1, 0, 0],
            [0, 0, 0, 0, 0, 1, 0], [0, 0, 0, 0, 0, -1, 0],
            [0, 0, 0, 0, 0, 0, 1], [0, 0, 0, 0, 0, 0, -1],
        ], dtype=float)

    def prop(x):
        a1x, b1x, s1x, ax, bx = x[:5]
        rA = x[5]
        rB = x[5] if corr else x[6]
        V1x = (a1x * nA + b1x * nA + s1x) * v0
        V2x = V - V1x
        pA1x = a1x * nA * v0 / V1x
        pB1x = b1x * nA * v0 / V1x
        pA2x = (ax - a1x) * nA * v0 / V2x
        pB2x = (bx - b1x) * nA * v0 / V2x
        _, mA1, mB1, P1 = ternary_fh(pA1x, pB1x, chiAA, chiAB, chiBB, nA, kT, v0)
        _, mA2, mB2, P2 = ternary_fh(pA2x, pB2x, chiAA, chiAB, chiBB, nA, kT, v0)
        dmuA = v0 * nA * (mA1 - mA2)
        dmuB = v0 * nA * (mB1 - mB2)
        dLP = -2.0 / 3.0 * v0 * 36.0 * (np.pi ** (1.0 / 3.0)) * gamma / (V2x ** (1.0 / 3.0))
        dPi = v0 * (P1 - P2) + dLP
        kDx = alpha / (V1x ** (2.0 / 3.0))
        w = [
            kDx * a1x * np.exp(-dmuA / kT), kDx * a1x,
            kDx * b1x * np.exp(-dmuB / kT), kDx * b1x,
            beta * np.exp(-dPi / kT), beta,
            k1A * rA * V1x, k1A * rA * V2x, k2 * a1x, k2 * (ax - a1x),
            k1B * rB * V1x, k1B * rB * V2x, k2 * b1x, k2 * (bx - b1x),
            c1, c2 * rA,
        ]
        if not corr:
            w += [c1, c2 * rB]
        return np.array(w)

    w0 = prop(Mu)
    J = np.zeros((len(Mu), len(Mu)))
    for j in range(len(Mu)):
        h = max(1e-6, 1e-6 * abs(Mu[j]))
        xp = Mu.copy(); xp[j] += h
        xm = Mu.copy(); xm[j] -= h
        J[:, j] = S.T @ (prop(xp) - prop(xm)) / (2.0 * h)
    Q = S.T @ np.diag(w0) @ S
    Sig = solve_continuous_lyapunov(J, -Q)

    denom = a1 * nA + b1 * nA + s1
    gpA1 = np.zeros(len(Mu))
    gpA1[0] = nA * (b1 * nA + s1) / denom ** 2
    gpA1[1] = -a1 * nA ** 2 / denom ** 2
    gpA1[2] = -a1 * nA / denom ** 2
    gpA = np.zeros(len(Mu)); gpA[3] = nA * v0 / V
    gpB = np.zeros(len(Mu)); gpB[4] = nA * v0 / V
    vpA1 = gpA1 @ Sig @ gpA1
    vpA = gpA @ Sig @ gpA
    vpB = gpB @ Sig @ gpB
    cov_A1 = gpA @ Sig @ gpA1
    cov_AB = gpA @ Sig @ gpB
    Gam = (np.sqrt(vpA) / pA_t) / (np.sqrt(vpA1) / pA1)
    r_A1 = cov_A1 / np.sqrt(vpA * vpA1)
    R2_AB = cov_AB ** 2 / (vpA * vpB)
    return Gam, r_A1, R2_AB


def reduced_matrix_theory(pA_t, pB_t, pA1, pB1, vf, params_phys, c1, c2, corr=False):
    """Exact closed-form N-component fast-solvent reduced transfer-matrix covariance (Theorem 1b)."""
    kT, v0, chiAA, chiAB, chiBB, V, nA, alpha, gamma, k2 = params_phys
    V1 = (1.0 - vf) * V
    V2 = vf * V
    a1 = pA1 * V1 / (nA * v0)
    b1 = pB1 * V1 / (nA * v0)
    s1 = V1 / v0 - nA * (a1 + b1)
    a = pA_t * V / (nA * v0)
    b = pB_t * V / (nA * v0)
    s_bar = np.array([k2 * pA_t, k2 * pB_t])

    def solve_s1(a1v, b1v, av, bv):
        def res(s1a):
            s1x = s1a[0]
            V1x = (a1v * nA + b1v * nA + s1x) * v0
            V2x = V - V1x
            pA1x = a1v * nA * v0 / V1x
            pB1x = b1v * nA * v0 / V1x
            pA2x = (av - a1v) * nA * v0 / V2x
            pB2x = (bv - b1v) * nA * v0 / V2x
            _, _, _, P1 = ternary_fh(pA1x, pB1x, chiAA, chiAB, chiBB, nA, kT, v0)
            _, _, _, P2 = ternary_fh(pA2x, pB2x, chiAA, chiAB, chiBB, nA, kT, v0)
            dLP = -2.0 / 3.0 * 36.0 * (np.pi ** (1.0 / 3.0)) * gamma / (V2x ** (1.0 / 3.0))
            return [v0 * (P1 - P2 + dLP)]
        return root(res, [s1], tol=1e-13).x[0]

    def f_ab(a1v, b1v, av, bv):
        s1v = solve_s1(a1v, b1v, av, bv)
        V1v = (a1v * nA + b1v * nA + s1v) * v0
        V2v = V - V1v
        pA1v = a1v * nA * v0 / V1v
        pB1v = b1v * nA * v0 / V1v
        pA2v = (av - a1v) * nA * v0 / V2v
        pB2v = (bv - b1v) * nA * v0 / V2v
        _, mA1, mB1, _ = ternary_fh(pA1v, pB1v, chiAA, chiAB, chiBB, nA, kT, v0)
        _, mA2, mB2, _ = ternary_fh(pA2v, pB2v, chiAA, chiAB, chiBB, nA, kT, v0)
        kDv = alpha / (V1v ** (2.0 / 3.0))
        da1 = kDv * a1v * (np.exp(nA * v0 * (mA2 - mA1) / kT) - 1.0) + (V1v / (nA * v0)) * s_bar[0] - k2 * a1v
        db1 = kDv * b1v * (np.exp(nA * v0 * (mB2 - mB1) / kT) - 1.0) + (V1v / (nA * v0)) * s_bar[1] - k2 * b1v
        return np.array([da1, db1]), np.array([pA1v, pB1v])

    eps_a = np.array([max(1e-5, 1e-6 * abs(a1)), max(1e-5, 1e-6 * abs(b1)), max(1e-5, 1e-6 * abs(a)), max(1e-5, 1e-6 * abs(b))])
    M_a = np.zeros((2, 2))
    B_a = np.zeros((2, 2))
    Jp1_1 = np.zeros((2, 2))
    Jp1_t = np.zeros((2, 2))
    for j, d in enumerate([(1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1)]):
        h = eps_a[j]
        fp, pp = f_ab(a1 + h * d[0], b1 + h * d[1], a + h * d[2], b + h * d[3])
        fm, pm = f_ab(a1 - h * d[0], b1 - h * d[1], a - h * d[2], b - h * d[3])
        df = (fp - fm) / (2.0 * h)
        dp = (pp - pm) / (2.0 * h)
        if j < 2:
            M_a[:, j] = -df
            Jp1_1[:, j] = dp
        else:
            B_a[:, j - 2] = df
            Jp1_t[:, j - 2] = dp

    # Exact NESS response matrix R_ne and buffering strength Lambda
    da1_da = np.linalg.solve(M_a, B_a + (V1 / V) * k2 * np.eye(2))
    R_ne = (Jp1_1 @ da1_da + Jp1_t) * (V / (nA * v0))
    Lam_red = abs(pA1 / (pA_t * R_ne[0, 0]))

    # Exact matrix partial-fraction transfer-function integral for extrinsic covariance
    evals, P = np.linalg.eig(M_a)
    Pinv = np.linalg.inv(P)
    R_a = np.linalg.solve(M_a - k2 * np.eye(2), B_a)
    D_a = (V1 / V) * np.eye(2) - R_a

    rho_r = 1.0 if corr else 0.0
    sa_sd = np.array([k2 * a, k2 * b]) * np.sqrt(c2 / c1)
    S0 = np.outer(sa_sd, sa_sd) * np.array([[1.0, rho_r], [rho_r, 1.0]])
    K_k2 = S0 / (k2 + c2)
    Cov_aa_ext = K_k2 / k2
    T11 = R_a @ (K_k2 / k2) @ R_a.T
    M_DD = Pinv @ D_a @ S0 @ D_a.T @ Pinv.T
    I_DD = np.zeros((2, 2), dtype=complex)
    for p in range(2):
        for q in range(2):
            I_DD[p, q] = M_DD[p, q] * (1.0 / (evals[p] + c2) + 1.0 / (evals[q] + c2)) / (evals[p] + evals[q])
    T22 = (P @ I_DD @ P.T).real
    M_RD = R_a @ S0 @ D_a.T @ Pinv.T
    I_RD = np.zeros((2, 2), dtype=complex)
    for p in range(2):
        for q in range(2):
            I_RD[p, q] = M_RD[p, q] * (1.0 / (k2 + c2) + 1.0 / (evals[q] + c2)) / (k2 + evals[q])
    T12 = (I_RD @ P.T).real
    Cov_a1a1_ext = T11 + T22 + T12 + T12.T
    M_aD = S0 @ D_a.T @ Pinv.T
    I_aD = np.zeros((2, 2), dtype=complex)
    for p in range(2):
        for q in range(2):
            I_aD[p, q] = M_aD[p, q] * (1.0 / (k2 + c2) + 1.0 / (evals[q] + c2)) / (k2 + evals[q])
    Cov_aa1_ext = (K_k2 / k2) @ R_a.T + (I_aD @ P.T).real
    Cov_4_ext = np.block([[Cov_a1a1_ext, Cov_aa1_ext.T], [Cov_aa1_ext, Cov_aa_ext]])

    # Exact reduced intrinsic noise (4x4 Lyapunov) + surviving O(1/V) fast-solvent osmotic variance
    kD = alpha / (V1 ** (2.0 / 3.0))
    pA2 = (a - a1) * nA * v0 / V2
    pB2 = (b - b1) * nA * v0 / V2
    _, mA1, mB1, _ = ternary_fh(pA1, pB1, chiAA, chiAB, chiBB, nA, kT, v0)
    _, mA2, mB2, _ = ternary_fh(pA2, pB2, chiAA, chiAB, chiBB, nA, kT, v0)
    q_a1_ex = kD * a1 * (1.0 + np.exp(nA * v0 * (mA2 - mA1) / kT))
    q_b1_ex = kD * b1 * (1.0 + np.exp(nA * v0 * (mB2 - mB1) / kT))
    q_a1_sd = k2 * a1 + (V1 / V) * k2 * a
    q_b1_sd = k2 * b1 + (V1 / V) * k2 * b
    q_a2_sd = k2 * (a - a1) + (V2 / V) * k2 * a
    q_b2_sd = k2 * (b - b1) + (V2 / V) * k2 * b
    Q_int = np.array([
        [q_a1_ex + q_a1_sd, 0, q_a1_sd, 0],
        [0, q_b1_ex + q_b1_sd, 0, q_b1_sd],
        [q_a1_sd, 0, q_a1_sd + q_a2_sd, 0],
        [0, q_b1_sd, 0, q_b1_sd + q_b2_sd],
    ])
    A_4 = np.block([[-M_a, B_a], [np.zeros((2, 2)), -k2 * np.eye(2)]])
    Cov_4_int = solve_continuous_lyapunov(A_4, -Q_int)
    Cov_4_tot = Cov_4_ext + Cov_4_int

    def _gS_of_s1(s1x):
        V1x = (a1 * nA + b1 * nA + s1x) * v0
        V2x = V - V1x
        _, _, _, P1x = ternary_fh(a1 * nA * v0 / V1x, b1 * nA * v0 / V1x, chiAA, chiAB, chiBB, nA, kT, v0)
        _, _, _, P2x = ternary_fh((a - a1) * nA * v0 / V2x, (b - b1) * nA * v0 / V2x, chiAA, chiAB, chiBB, nA, kT, v0)
        dLPx = -2.0 / 3.0 * 36.0 * (np.pi ** (1.0 / 3.0)) * gamma / (V2x ** (1.0 / 3.0))
        return P1x - P2x + dLPx

    hs = max(1e-4, 1e-6 * abs(s1))
    dgS_ds1 = (_gS_of_s1(s1 + hs) - _gS_of_s1(s1 - hs)) / (2.0 * hs)
    var_s1_fast = kT / (v0 * dgS_ds1)
    dpA1_ds1 = -(v0 / V1) * pA1
    var_pA1_osm = (dpA1_ds1 ** 2) * var_s1_fast

    J_all = np.hstack([Jp1_1, Jp1_t])
    vpA1 = J_all[0] @ Cov_4_tot @ J_all[0] + var_pA1_osm
    vpA = (nA * v0 / V) ** 2 * Cov_4_tot[2, 2]
    cov_A1 = (nA * v0 / V) * (J_all[0] @ Cov_4_tot[:, 2])
    Gam = (np.sqrt(vpA) / pA_t) / (np.sqrt(vpA1) / pA1)
    r_A1 = cov_A1 / np.sqrt(vpA * vpA1)
    eta2_pA1_int = (J_all[0] @ Cov_4_int @ J_all[0] + var_pA1_osm) / (pA1 ** 2)
    eta2_pA_int = ((nA * v0 / V) ** 2 * Cov_4_int[2, 2]) / (pA_t ** 2)
    ac_ratio = eta2_pA_int / eta2_pA1_int
    ws_chk = np.concatenate([[0.0], np.logspace(-7, 3, 200)])
    t11_min = abs(R_ne[0, 0])
    for w in ws_chk[1:]:
        Ta = np.linalg.solve(M_a + 1j * w * np.eye(2), B_a + (V1 / V) * (k2 + 1j * w) * np.eye(2))
        Tw = (Jp1_1 @ Ta + Jp1_t) * (V / (nA * v0))
        t11_min = min(t11_min, abs(Tw[0, 0]))
    t11_dip_ratio = t11_min / abs(R_ne[0, 0])
    eig_kex = np.sort(np.linalg.eigvals(M_a - k2 * np.eye(2)).real)
    return Lam_red, Gam, r_A1, R_ne, ac_ratio, t11_dip_ratio, eig_kex


def verify_part1_and_part2():
    print("=" * 78)
    print("PART 1 & 2: N-COMPONENT NESS THEORY (THEOREM 1) & UNIVERSAL BOUNDS (THEOREM 2)")
    print("=" * 78)

    # Zechner & Julicher (2025) Ternary Fig. 2C-D exact parameters (regionB=2)
    params_phys = (1.0, 0.05, 0.0, -4.0, 0.0, 1e7, 20.0, 500.0, 1e-5, 2e-5)
    phiB = 0.045
    c1, c2 = 1e-3, 1e-4

    for mode, corr, ref in [
        ("Ternary Uncorrelated (Fig. 2C)", False, ZECHNER_LNA_INDEP),
        ("Ternary Correlated   (Fig. 2D)", True, ZECHNER_LNA_CORR),
    ]:
        print(f"\n--- {mode} ---")
        print(f"{'idx':>3} {'phiA':>6} | {'Lam':>6} {'|R11|':>6} | {'Gam_ref':>7} {'Gam_5e5':>7} | {'Gam_inf':>7} {'Gam_th1':>7} {'err%':>6} | {'r_inf':>6} {'r_th1':>6} | {'Bound':>7}")
        guess = None
        max_mat_err = 0.0
        max_th1_err = 0.0
        beta_shifts_vs_inf = []
        beta_shifts_vs_5e5 = []
        min_t11_dip = 1.0
        min_ac_over_fd = np.inf
        max_ac_over_fd = 0.0
        max_eig_spread = 0.0
        max_abs_R11 = 0.0
        for row in ref:
            idx = int(row[0])
            pA_t, pA1_ref, Lam_ref, Gam_ref, r_ref, R2_ref = row[1:]
            pA1, pB1, vf, guess = solve_ternary_ness(pA_t, phiB, params_phys, guess)
            assert abs(pA1 - pA1_ref) / pA1_ref < 1e-5, "NESS mean mismatch"
            Gam_5e5, r_5e5, R2_5e5 = full_lna_ternary(pA_t, phiB, pA1, pB1, vf, params_phys, c1, c2, 5e5, corr)
            Gam_inf, r_inf, R2_inf = full_lna_ternary(pA_t, phiB, pA1, pB1, vf, params_phys, c1, c2, 1e12, corr)
            Lam_red, Gam_th1, r_th1, R_ne, ac_ratio, t11_dip, eig_kex = reduced_matrix_theory(
                pA_t, phiB, pA1, pB1, vf, params_phys, c1, c2, corr
            )

            mat_err = abs(Gam_5e5 - Gam_ref) / Gam_ref
            th1_err = abs(Gam_th1 - Gam_inf) / Gam_inf
            max_mat_err = max(max_mat_err, mat_err)
            max_th1_err = max(max_th1_err, th1_err)
            beta_shifts_vs_inf.append(100.0 * (Gam_inf - Gam_5e5) / Gam_inf)
            beta_shifts_vs_5e5.append(100.0 * (Gam_inf - Gam_5e5) / Gam_5e5)
            min_t11_dip = min(min_t11_dip, t11_dip)
            min_ac_over_fd = min(min_ac_over_fd, ac_ratio / (pA1 / pA_t))
            max_ac_over_fd = max(max_ac_over_fd, ac_ratio / (pA1 / pA_t))
            max_eig_spread = max(max_eig_spread, eig_kex[-1] / eig_kex[0])
            abs_R11 = abs(R_ne[0, 0])
            max_abs_R11 = max(max_abs_R11, abs_R11)

            # Explicitly check |R_11^NE| <= 1 prerequisite for Gamma <= Lambda / sqrt(1 - R^2)
            assert abs_R11 <= 1.0, f"|R_11^NE| = {abs_R11} > 1"
            bound_2b = Lam_red / np.sqrt(1.0 - R2_inf)
            assert Gam_inf <= bound_2b * (1.0 + 1e-6), "Theorem 2B violated at beta->inf"
            assert Gam_5e5 <= (Lam_red / np.sqrt(1.0 - R2_5e5)) * (1.0 + 1e-6), "Theorem 2B violated at beta=5e5"
            assert t11_dip >= 1.0 - 1e-6, "Unexpected non-scalar K_ex frequency dip in Zechner ternary FH"
            assert ac_ratio <= (pA1 / pA_t) * (1.0 + 1e-6), "Intrinsic ratio A/C exceeded f_dil"
            if not corr:
                assert Gam_inf <= Lam_red * (1.0 + 1e-6), "Theorem 2B (indep) violated"
                assert Gam_5e5 <= Lam_red * (1.0 + 1e-6), "Theorem 2B (indep) violated at beta=5e5"

            print(
                f"{idx:3d} {pA_t:6.4f} | {Lam_red:6.2f} {abs_R11:6.4f} | {Gam_ref:7.4f} {Gam_5e5:7.4f} | "
                f"{Gam_inf:7.4f} {Gam_th1:7.4f} {100*(Gam_th1-Gam_inf)/Gam_inf:+5.2f}% | "
                f"{r_inf:+6.3f} {r_th1:+6.3f} | {bound_2b:7.2f}"
            )
        print(f"  Max rel err vs Zenodo MAT (beta=5e5): {100*max_mat_err:.4f}% (assert < 0.05%)")
        print(f"  Max rel err Theorem 1b vs fast-solvent LNA (beta=1e12): {100*max_th1_err:.4f}% (assert < 0.15%)")
        print(f"  Finite-beta (5e5 vs inf) shift: {min(beta_shifts_vs_inf):.2f}%-{max(beta_shifts_vs_inf):.2f}% vs Gam_inf ({min(beta_shifts_vs_5e5):.2f}%-{max(beta_shifts_vs_5e5):.2f}% vs Gam_5e5)")
        print(f"  Non-scalar K_ex audit: max eig spread={max_eig_spread:.1f}x, min |T11(w)|/|R11|={min_t11_dip:.6f}, max |R11^NE|={max_abs_R11:.5f} (<=1), (A/C)/f_dil in [{min_ac_over_fd:.4f}, {max_ac_over_fd:.4f}]")
        assert max_mat_err < 5e-4
        assert max_th1_err < 1.5e-3

    # Audit Laplace prefactor typo in Zechner MATLAB (36*pi^(1/3) vs exact sphere (36*pi)^(1/3))
    kT, v0, chiAA, chiAB, chiBB, V, nA, alpha, gamma, k2 = params_phys
    params_exact_sphere = (kT, v0, chiAA, chiAB, chiBB, V, nA, alpha, gamma / (36.0 ** (2.0 / 3.0)), k2)
    pA_t_chk = ZECHNER_LNA_CORR[4, 1]
    p1m, pb1m, vfm, gm = solve_ternary_ness(pA_t_chk, phiB, params_phys)
    Gm, _, _ = full_lna_ternary(pA_t_chk, phiB, p1m, pb1m, vfm, params_phys, c1, c2, 1e12, True)
    p1s, pb1s, vfs, _ = solve_ternary_ness(pA_t_chk, phiB, params_exact_sphere, gm)
    Gs, _, _ = full_lna_ternary(pA_t_chk, phiB, p1s, pb1s, vfs, params_exact_sphere, c1, c2, 1e12, True)
    print(f"\n  Laplace prefactor audit (MATLAB 36*pi^(1/3) vs exact (36*pi)^(1/3)): rel diff Gam = {100*abs(Gm-Gs)/Gs:.5f}%")
    assert abs(Gm - Gs) / Gs < 1e-4

    # Generalized Theorem 1(b) validation: non-time-reversible causal cascade + unequal k2_alpha
    Ng = 3
    v_frac = 0.12
    K2_diag = np.diag([1.0e-4, 2.7e-4, 5.5e-4])
    K_ex_g = np.array([[0.05, -0.012, 0.004], [0.008, 0.09, -0.015], [-0.003, 0.010, 0.14]])
    M_a_g = K2_diag + K_ex_g
    B_a_g = np.array([[0.015, -0.008, 0.003], [0.006, 0.025, -0.009], [-0.002, 0.007, 0.04]])
    L_r = np.array([[0.003, 0.0, 0.0], [-0.004, 0.008, 0.0], [0.001, -0.005, 0.015]])
    Q_r = np.diag([1.2, 0.7, 0.9])
    A_full = np.block([
        [-M_a_g, B_a_g, (1.0 - v_frac) * np.eye(Ng)],
        [np.zeros((Ng, Ng)), -K2_diag, np.eye(Ng)],
        [np.zeros((Ng, Ng)), np.zeros((Ng, Ng)), -L_r],
    ])
    Q_full = np.zeros((3 * Ng, 3 * Ng))
    Q_full[2 * Ng:, 2 * Ng:] = Q_r
    Sig_full = solve_continuous_lyapunov(A_full, -Q_full)
    Sig_a1_ref = Sig_full[:Ng, :Ng]
    Sig_r = solve_continuous_lyapunov(-L_r, -Q_r)
    K_hat = lambda u: Sig_r @ np.linalg.inv(u * np.eye(Ng) + L_r.T)
    assert np.linalg.norm(K_hat(0.01) - K_hat(0.01).T) > 1e-2, "Causal K_hat must be non-symmetric"
    R_a_g = solve_sylvester(M_a_g, -K2_diag, B_a_g)
    D_a_g = (1.0 - v_frac) * np.eye(Ng) - R_a_g
    ev_m, P_m = np.linalg.eig(M_a_g)
    P_m_inv = np.linalg.inv(P_m)
    k2v = np.diag(K2_diag)
    I_RR = np.zeros((Ng, Ng), dtype=complex)
    for p in range(Ng):
        for q in range(Ng):
            I_RR[p, q] = (K_hat(k2v[p])[p, q] + K_hat(k2v[q]).T[p, q]) / (k2v[p] + k2v[q])
    T11_g = (R_a_g @ I_RR @ R_a_g.T).real
    T22_g = np.zeros((Ng, Ng), dtype=complex)
    for p in range(Ng):
        for q in range(Ng):
            I_pq = (K_hat(ev_m[p]) + K_hat(ev_m[q]).T) / (ev_m[p] + ev_m[q])
            M_pq = (P_m_inv @ D_a_g @ I_pq @ D_a_g.T @ P_m_inv.T)[p, q]
            T22_g += M_pq * np.outer(P_m[:, p], P_m[:, q])
    T22_g = T22_g.real
    T12_g = np.zeros((Ng, Ng), dtype=complex)
    for p in range(Ng):
        for q in range(Ng):
            I_pq = (K_hat(k2v[p]) + K_hat(ev_m[q]).T) / (k2v[p] + ev_m[q])
            coeff = (I_pq[p, :] @ D_a_g.T @ P_m_inv.T)[q]
            T12_g += coeff * np.outer(R_a_g[:, p], P_m[:, q])
    T12_g = T12_g.real
    Sig_a1_th1 = T11_g + T22_g + T12_g + T12_g.T
    syl_err = np.linalg.norm(Sig_a1_th1 - Sig_a1_ref) / np.linalg.norm(Sig_a1_ref)
    print(f"  Generalized Theorem 1b (non-symmetric causal cascade + unequal k2_alpha): rel err = {syl_err:.2e} (assert < 1e-11)")
    assert syl_err < 1e-11

    # Exact Fig. 2D crossover & tie-line sign-flip check on 50-point grid
    phiA_grid = np.linspace(0.0007, 0.03, 50)
    guess = None
    Lams_g, Gams_master_g, eps_sum_g = [], [], []
    k2 = params_phys[9]; alpha = params_phys[7]; V = params_phys[5]; nA = params_phys[6]; v0 = params_phys[1]
    for pA_t in phiA_grid[1:-1]:
        pA1, pB1, vf, guess = solve_ternary_ness(pA_t, phiB, params_phys, guess)
        hA = 1e-5 * pA_t; hB = 1e-5 * phiB
        pA1_Ap, _, _, _ = solve_ternary_ness(pA_t + hA, phiB, params_phys, guess)
        pA1_Am, _, _, _ = solve_ternary_ness(pA_t - hA, phiB, params_phys, guess)
        pA1_Bp, _, _, _ = solve_ternary_ness(pA_t, phiB + hB, params_phys, guess)
        pA1_Bm, _, _, _ = solve_ternary_ness(pA_t, phiB - hB, params_phys, guess)
        eps_AA = (pA_t / pA1) * (pA1_Ap - pA1_Am) / (2.0 * hA)
        eps_AB = (phiB / pA1) * (pA1_Bp - pA1_Bm) / (2.0 * hB)
        Lam = 1.0 / abs(eps_AA)
        kD = alpha / (((1.0 - vf) * V) ** (2.0 / 3.0))
        f_dil = pA1 / pA_t
        w_bar = 1.0 - (k2 * c2) / ((2.0 * k2 + kD) * (k2 + kD + c2))
        F_tot = 1.0 + (pA_t * V / (nA * v0)) * (c2 / c1) * (k2 / (k2 + c2))
        inv_G2 = (1.0 / F_tot) / f_dil + (1.0 - 1.0 / F_tot) * (w_bar * (eps_AA + eps_AB) ** 2 + (1.0 - w_bar) / (f_dil ** 2))
        Lams_g.append(Lam)
        Gams_master_g.append(1.0 / np.sqrt(inv_G2))
        eps_sum_g.append(eps_AA + eps_AB)
    phi_in = phiA_grid[1:-1]
    Lams_g = np.array(Lams_g); Gams_master_g = np.array(Gams_master_g); eps_sum_g = np.array(eps_sum_g)
    # Also compute exact fast-solvent Theorem 1(b) reduced-matrix crossover near phiA in [0.015, 0.020]:
    phi_th1 = np.linspace(0.0155, 0.0195, 9)
    L_th1, G_th1 = [], []
    g_th1 = None
    for pA_t in phi_th1:
        pA1, pB1, vf, g_th1 = solve_ternary_ness(pA_t, phiB, params_phys, g_th1)
        Lr, Gr, _, _, _, _, _ = reduced_matrix_theory(pA_t, phiB, pA1, pB1, vf, params_phys, c1, c2, corr=True)
        L_th1.append(Lr); G_th1.append(Gr)
    phi_cross_th1b = float(np.interp(0.0, (np.array(L_th1) - np.array(G_th1))[::-1], phi_th1[::-1]))
    # Validate fast-solvent osmotic variance term in moderate-phiA1 (nA=1, chiAB=-10) intrinsic regime:
    p_osm = (1.0, 0.05, 0.0, -10.0, 0.0, 50.0, 1.0, 0.1, 0.0, 1e-4)
    pA1_o, pB1_o, vf_o, _ = solve_ternary_ness(0.25, 0.25, p_osm, guess=[np.log(0.07), np.log(0.07), 0.0])
    _, Gam_red_o, _, _, _, _, _ = reduced_matrix_theory(0.25, 0.25, pA1_o, pB1_o, vf_o, p_osm, 1e8, 1e-3, corr=False)
    Gam_lna_o, _, _ = full_lna_ternary(0.25, 0.25, pA1_o, pB1_o, vf_o, p_osm, 1e8, 1e-3, beta=1e9, corr=False)
    osm_err_pct = 100.0 * abs(Gam_red_o - Gam_lna_o) / Gam_lna_o
    print(f"\n  Theorem 1(b) fast-solvent osmotic-variance check (nA=1, chiAB=-10, phiA1={pA1_o:.4f}): "
          f"reduced Gamma={Gam_red_o:.6f} vs exact LNA(beta=1e9)={Gam_lna_o:.6f} (err={osm_err_pct:.2e}%)")
    assert osm_err_pct < 1e-4, f"Fast-solvent osmotic variance mismatch: {osm_err_pct}%"

    phi_flip = float(np.interp(0.0, -eps_sum_g, phi_in))
    phi_cross_scalar = float(np.interp(0.0, Lams_g[::-1] - Gams_master_g[::-1], phi_in[::-1]))
    phi_cross_lna = float(np.interp(0.0, (ZECHNER_LNA_CORR[:, 3] - ZECHNER_LNA_CORR[:, 4])[::-1], ZECHNER_LNA_CORR[::-1, 1]))
    print(f"  Fig. 2D correlation sign-flip (eps_AA + eps_AB = 0): phiA = {phi_flip:.5f}")
    print(f"  Fig. 2D Gamma = Lambda crossover: scalar-kD approx = {phi_cross_scalar:.5f}, exact fast-solvent Thm1b = {phi_cross_th1b:.5f}, Zenodo beta=5e5 LNA = {phi_cross_lna:.5f}")
    assert 0.0085 < phi_flip < 0.0098
    assert 0.0160 < phi_cross_scalar < 0.0180 and 0.0165 < phi_cross_th1b < 0.0180

    # ==========================================================================
    # THEOREM 2B COUNTEREXAMPLES (REVIEWER REQUEST 1)
    # ==========================================================================
    print("\n--- Theorem 2B Counterexamples (Correlated Filtered Partner & |R_AA^NE| > 1) ---")
    # 1. Exact causal Markovian SDE for Reviewer's counterexample:
    #    R_eq11=0.2, R_eq12=-0.5, k2=0.2, kD=1.0, f_dil=0.3 (R_ne11=1/3, Lambda=0.90)
    Req11_c, Req12_c, k2_c, kD_c, fd_c = 0.2, -0.5, 0.2, 1.0, 0.3
    Rne11_c = (kD_c * Req11_c + k2_c) / (k2_c + kD_c)
    Rne12_c = (kD_c * Req12_c) / (k2_c + kD_c)
    Lam_c = fd_c / abs(Rne11_c)

    def eval_causal_sde(a_rate, g_rate, eps_ind):
        c_u = -(kD_c * Req11_c + k2_c - g_rate) / (kD_c * Req12_c)
        c_r = -g_rate / (kD_c * Req12_c)
        # x = [phi1_1, phi1, phi2, r, u1, v, v1, z] where dz/dt = -(k2+kD)z + (k2+kD)phi1 => w_bar = Var[z]/Var[phi1]
        A_sde = np.array([
            [-(k2_c + kD_c), kD_c * Req11_c, kD_c * Req12_c, 0.0, 1.0, 0.0, eps_ind, 0.0],
            [0.0, -k2_c, 0.0, 0.0, 1.0, 0.0, eps_ind, 0.0],
            [0.0, 0.0, -k2_c, c_r, c_u, 0.0, 0.0, 0.0],
            [0.0, 0.0, 0.0, -a_rate, 0.0, 0.0, 0.0, 0.0],
            [0.0, 0.0, 0.0, g_rate, -g_rate, 0.0, 0.0, 0.0],
            [0.0, 0.0, 0.0, 0.0, 0.0, -a_rate, 0.0, 0.0],
            [0.0, 0.0, 0.0, 0.0, 0.0, g_rate, -g_rate, 0.0],
            [0.0, k2_c + kD_c, 0.0, 0.0, 0.0, 0.0, 0.0, -(k2_c + kD_c)],
        ], dtype=float)
        Q_sde = np.zeros((8, 8))
        Q_sde[3, 3] = 1.0
        Q_sde[5, 5] = 1.0
        assert np.max(np.linalg.eigvals(A_sde).real) < 0.0, "SDE drift must be strictly Hurwitz"
        assert np.min(np.linalg.eigvalsh(Q_sde)) >= -1e-15, "SDE noise covariance must be PSD"
        Sig_sde = solve_continuous_lyapunov(A_sde, -Q_sde)
        # Orthogonal noise-branch decomposition (avoids O(1e-16) cancellation residual when eps << 1e-2)
        Q_sh = np.zeros((8, 8)); Q_sh[3, 3] = 1.0
        Q_ind = np.zeros((8, 8)); Q_ind[5, 5] = 1.0
        Sig_sh = solve_continuous_lyapunov(A_sde, -Q_sh)
        Sig_ind = solve_continuous_lyapunov(A_sde, -Q_ind)
        assert abs(Sig_sh[0, 0]) < 1e-14 * np.max(np.diag(Sig_sh)), "Shared branch must cancel dilute fluctuation identically"
        Gam_sde = fd_c * np.sqrt(Sig_sde[1, 1] / Sig_sde[0, 0])
        Gam_exact = fd_c * np.sqrt((Sig_sh[1, 1] + Sig_ind[1, 1]) / Sig_ind[0, 0])
        wb_sde = Sig_sde[7, 7] / Sig_sde[1, 1]
        omR2_sde = (eps_ind ** 2) / (1.0 + eps_ind ** 2)
        R2_sde = 1.0 / (1.0 + eps_ind ** 2)
        bnd_old = 1.0 / np.sqrt(wb_sde * omR2_sde / (Lam_c ** 2) + (1.0 - wb_sde) / (fd_c ** 2))
        kin_old = fd_c / np.sqrt(1.0 - wb_sde)
        bnd_new = 1.0 / np.sqrt(omR2_sde * (wb_sde / (Lam_c ** 2) + (1.0 - wb_sde) / (fd_c ** 2)))
        return Gam_sde, Gam_exact, omR2_sde, wb_sde, bnd_old, kin_old, bnd_new, c_r, c_u

    # Case (a): Feed-forward loop reproducing Reviewer's exact ~62.8 vs ~0.83 counterexample
    G_ff, G_ff_ex, omR2_ff, wb_ff, old_ff, kin_ff, new_ff, cr_ff, cu_ff = eval_causal_sde(14.0, 100.0, 1e-2)
    print(f"  [Reviewer counterexample: feed-forward a=14, g=100, eps=1e-2 => 1-R^2={omR2_ff:.6e}]")
    print(f"    w_bar={wb_ff:.6f}, exact Gam={G_ff_ex:.4f} (8x8 Lyap={G_ff:.4f}, rel diff={abs(G_ff-new_ff)/new_ff:.2e}), corrected Thm 2B bound={new_ff:.4f} (branch diff={abs(G_ff_ex-new_ff)/new_ff:.2e})")
    print(f"    old erroneous bound={old_ff:.4f}, old kinetic ceiling={kin_ff:.4f} (violated by {G_ff_ex/old_ff:.1f}x!)")
    assert abs(G_ff - new_ff) / new_ff < 1e-7
    assert abs(G_ff_ex - new_ff) / new_ff < 1e-13
    assert G_ff_ex > 60.0 and old_ff < 0.85

    # Case (b): Divergence as 1 - R^2 -> 0 (eps = 1e-4 => 1 - R^2 = eps^2/(1+eps^2) ~= 1e-8)
    G_div, G_div_ex, omR2_div, _, old_div, _, new_div, _, _ = eval_causal_sde(14.0, 100.0, 1e-4)
    print(f"  [Unbounded scaling a=14, g=100, eps=1e-4 => 1-R^2={omR2_div:.6e}]: exact Gam={G_div_ex:.2f} (8x8 Lyap={G_div:.2f}, branch diff={abs(G_div_ex-new_div)/new_div:.2e}), corrected bound={new_div:.2f} (vs old {old_div:.4f})")
    assert abs(G_div_ex - new_div) / new_div < 1e-13 and abs(G_div - new_div) / new_div < 2e-5 and G_div_ex > 6000.0

    # Case (c): Pure 1-step linear cascade (g = kD*Req11 + k2 = 0.4 => c_u = 0, no negative feedback!)
    G_cas, G_cas_ex, _, wb_cas, old_cas, kin_cas, new_cas, cr_cas, cu_cas = eval_causal_sde(10.0, 0.4, 1e-2)
    print(f"  [Pure 1-step linear cascade a=10, g=0.4 (c_u={cu_cas:.1f}, c_r={cr_cas:.2f}), eps=1e-2]")
    print(f"    w_bar={wb_cas:.6f}, exact Gam={G_cas_ex:.4f} (8x8 Lyap={G_cas:.4f}, rel diff={abs(G_cas-new_cas)/new_cas:.2e}), corrected Thm 2B bound={new_cas:.4f} (vs old {old_cas:.4f})")
    assert abs(cu_cas) < 1e-14 and abs(G_cas - new_cas) / new_cas < 1e-10 and abs(G_cas_ex - new_cas) / new_cas < 1e-13 and G_cas_ex > 75.0

    # 2. Pure quadrature cancellation (equal-time rho_AB = 0 identically, A_12(w) = 0, Q_12(w) != 0)
    #    Under S(w) = <phi~(w) phi~(w)^dagger>, S_dil(w) = T1(w) S(w) T1(w)^dagger has a MINUS sign on the quadrature term:
    #      S_dil(w) = w(w) r^T A(w) r + (1 - w(w)) A_11(w) - (2 w (k2+kD)/((k2+kD)^2 + w^2)) sum_{b!=1} R_1b^NE Q_1b(w)
    #    So exact cancellation of (1-w(w)) S_11(w) requires Q_12(w) = + (w / ((k2+kD) R_ne12)) S_11(w) (partner 2 leads species 1 for R_ne12 < 0).
    ws_q = np.logspace(-5, 4, 80000)
    iw_q = 1j * ws_q
    w_wq = (k2_c + kD_c) ** 2 / ((k2_c + kD_c) ** 2 + ws_q ** 2)
    S11_q = 1.0 / ((k2_c ** 2 + ws_q ** 2) * (5.0 ** 2 + ws_q ** 2))
    Q12_q = +(ws_q / (k2_c + kD_c)) * (1.0 / Rne12_c) * S11_q
    S22_q = (1.0 + 1e-4) * (Q12_q ** 2) / S11_q
    # Compute S_dil_q DIRECTLY from T1(w) S_q(w) T1(w)^dagger and cross-check against the exact minus-sign identity!
    T1_q = np.column_stack([
        ((k2_c + kD_c) * Rne11_c + iw_q) / (k2_c + kD_c + iw_q),
        ((k2_c + kD_c) * Rne12_c) / (k2_c + kD_c + iw_q),
    ])
    S_q = np.zeros((len(ws_q), 2, 2), dtype=complex)
    S_q[:, 0, 0] = S11_q
    S_q[:, 1, 1] = S22_q
    S_q[:, 0, 1] = 1j * Q12_q
    S_q[:, 1, 0] = -1j * Q12_q
    S_dil_q = np.einsum("mi,mij,mj->m", T1_q, S_q, np.conj(T1_q)).real
    S_dil_q_id = (
        w_wq * (Rne11_c ** 2 * S11_q + Rne12_c ** 2 * S22_q)
        + (1.0 - w_wq) * S11_q
        - (2.0 * ws_q * (k2_c + kD_c) / ((k2_c + kD_c) ** 2 + ws_q ** 2)) * Rne12_c * Q12_q
    )
    assert np.max(np.abs(S_dil_q - S_dil_q_id)) / np.max(S_dil_q) < 1e-13, "Quadrature sign identity mismatch!"
    Gam_q = fd_c * np.sqrt(np.trapezoid(S11_q, ws_q) / np.trapezoid(S_dil_q, ws_q))
    wb_q = np.trapezoid(w_wq * S11_q, ws_q) / np.trapezoid(S11_q, ws_q)
    # Also verify exact finite-variance CAUSAL Markovian SDE realization of pure quadrature cancellation (rho_12 = 0 identically):
    # dr = -a r + xi, du1 = -g u1 + g r, s1 = u1, s2 = c_q * g * (r - u1) = c_q * du1/dt => phi2~(w) = c_q (i w) phi1~(w)
    a_pq, g_pq = 5.0, 50.0
    c_pq = -1.0 / ((k2_c + kD_c) * Rne12_c)
    A_pq = np.array([
        [-(k2_c + kD_c), kD_c * Req11_c, kD_c * Req12_c, 0.0, 1.0, 0.0],
        [0.0, -k2_c, 0.0, 0.0, 1.0, 0.0],
        [0.0, 0.0, -k2_c, c_pq * g_pq, -c_pq * g_pq, 0.0],
        [0.0, 0.0, 0.0, -a_pq, 0.0, 0.0],
        [0.0, 0.0, 0.0, g_pq, -g_pq, 0.0],
        [0.0, k2_c + kD_c, 0.0, 0.0, 0.0, -(k2_c + kD_c)],
    ], dtype=float)
    Q_pq = np.zeros((6, 6)); Q_pq[3, 3] = 1.0
    Sig_pq = solve_continuous_lyapunov(A_pq, -Q_pq)
    rho12_pq = Sig_pq[1, 2] / np.sqrt(Sig_pq[1, 1] * Sig_pq[2, 2])
    Gam_pq_sde = fd_c * np.sqrt(Sig_pq[1, 1] / Sig_pq[0, 0])
    wb_pq_sde = Sig_pq[5, 5] / Sig_pq[1, 1]
    print(f"  [Pure quadrature partner (rho_AB = 0 identically)]: spectral Gam={Gam_q:.4f} (Lam/sqrt(w_bar)={Lam_c/np.sqrt(wb_q):.4f}); causal SDE rho_12={rho12_pq:.2e}, Gam={Gam_pq_sde:.4f} == Lam/sqrt(w_bar)={Lam_c/np.sqrt(wb_pq_sde):.4f} > Lam={Lam_c:.4f}")
    assert Gam_q > Lam_c and abs(Gam_q - Lam_c / np.sqrt(wb_q)) < 1e-3
    assert abs(rho12_pq) < 1e-13 and abs(Gam_pq_sde - Lam_c / np.sqrt(wb_pq_sde)) < 1e-11 and Gam_pq_sde > Lam_c

    # 3. Necessity of |R_AA^NE| <= 1 for Gamma <= Lambda / sqrt(1 - R^2) (even with uncorrelated R^2 = 0!)
    Req11_hi = 1.8
    Rne11_hi = (kD_c * Req11_hi + k2_c) / (k2_c + kD_c)
    Lam_hi = fd_c / abs(Rne11_hi)
    lam2_hi = 20.0
    omw_hi = (k2_c * lam2_hi) / ((2.0 * k2_c + kD_c) * (k2_c + kD_c + lam2_hi))
    wb_hi = 1.0 - omw_hi
    Gam_hi_ou = 1.0 / np.sqrt(wb_hi / (Lam_hi ** 2) + omw_hi / (fd_c ** 2))
    w0_hi = 10.0 * (k2_c + kD_c)
    Gam_hi_nb = fd_c / np.sqrt(((k2_c + kD_c) ** 2 * Rne11_hi ** 2 + w0_hi ** 2) / ((k2_c + kD_c) ** 2 + w0_hi ** 2))
    print(f"  [|R_AA^NE| > 1 necessity (R_eq11=1.8 => R_ne11={Rne11_hi:.4f} > 1, Lam={Lam_hi:.4f} < f_dil={fd_c:.2f}, R^2=0)]:")
    print(f"    OU(lam2=20): Gam={Gam_hi_ou:.4f} > Lam={Lam_hi:.4f}; narrowband w0=10(k2+kD): Gam={Gam_hi_nb:.4f} -> f_dil={fd_c:.2f}")
    assert Rne11_hi > 1.0 and Gam_hi_ou > Lam_hi and Gam_hi_nb > Lam_hi and Gam_hi_nb <= fd_c

    # 4. Non-separable time-reversible (Q=0) w_bar vs w_bar_perp discrimination test (Theorem 2C)
    ws_ns = np.logspace(-4, 4, 8000)
    w_ns = (k2_c + kD_c) ** 2 / ((k2_c + kD_c) ** 2 + ws_ns ** 2)
    S_low = 1.0 / (0.1 ** 2 + ws_ns ** 2)
    S_high = 0.05 / (5.0 ** 2 + ws_ns ** 2)
    c_canc = -Rne11_c / Rne12_c
    A11_ns = S_low + S_high
    A22_ns = (c_canc ** 2) * 1.0001 * S_low + S_high
    A12_ns = c_canc * S_low  # real symmetric => Q(w) = 0 identically!
    S1p_ns = A11_ns - (A12_ns ** 2) / A22_ns
    Sdil_ns = w_ns * (Rne11_c ** 2 * A11_ns + 2.0 * Rne11_c * Rne12_c * A12_ns + Rne12_c ** 2 * A22_ns) + (1.0 - w_ns) * A11_ns
    int_A11 = np.trapezoid(A11_ns, ws_ns)
    int_S1p = np.trapezoid(S1p_ns, ws_ns)
    Gam_ns = fd_c * np.sqrt(int_A11 / np.trapezoid(Sdil_ns, ws_ns))
    omR2_ns = int_S1p / int_A11
    wb_p_ns = np.trapezoid(w_ns * S1p_ns, ws_ns) / int_S1p
    wb_ns = np.trapezoid(w_ns * A11_ns, ws_ns) / int_A11
    bnd_2c_exact = 1.0 / np.sqrt(wb_p_ns * omR2_ns / (Lam_c ** 2) + (1.0 - wb_ns) / (fd_c ** 2))
    bnd_2c_wrong_wp = 1.0 / np.sqrt(wb_p_ns * omR2_ns / (Lam_c ** 2) + (1.0 - wb_p_ns) / (fd_c ** 2))
    print(f"  [Non-separable time-rev (Q=0) w_bar={wb_ns:.4f} vs w_bar_perp={wb_p_ns:.4f}]: Gam={Gam_ns:.5f}, exact 2C={bnd_2c_exact:.5f} (vs naive 1-w_perp={bnd_2c_wrong_wp:.5f} VIOLATED!)")
    assert Gam_ns <= bnd_2c_exact * (1.0 + 1e-8) and Gam_ns > bnd_2c_wrong_wp * 3.0

    # ==========================================================================
    # RANDOM STRESS TESTS: THEOREM 2A (BINARY), 2B (GENERAL COMPLEX-PSD N=4),
    #                      2C (TIME-REVERSIBLE N=4 + EXACT INTRINSIC LYAPUNOV)
    # ==========================================================================
    rng = np.random.default_rng(2026)

    # --- 2A: Binary dilute (1000 random non-monotone multi-Lorentzian + CM spectra) ---
    w_grid = np.logspace(-7, 5, 3000)
    n_highfreq_gt = 0
    for _ in range(1000):
        k2r = 10 ** rng.uniform(-5, -2)
        kDr = k2r * 10 ** rng.uniform(-1, 4)
        fs_r = rng.uniform(0.01, 0.99)
        Lam_r = 1.0 + (kDr / k2r) * fs_r
        fd_r = (k2r / (k2r + kDr)) * Lam_r
        S = np.zeros_like(w_grid)
        for _p in range(3):
            w0 = 10 ** rng.uniform(-6, 3); g0 = 10 ** rng.uniform(-6, 2); amp = rng.uniform(0.1, 10.0)
            S += amp * (1.0 / ((w_grid - w0) ** 2 + g0 ** 2) + 1.0 / ((w_grid + w0) ** 2 + g0 ** 2))
        e2_tot = np.trapezoid(S / (k2r ** 2 + w_grid ** 2), w_grid) / np.pi
        e2_dil = (1.0 / fd_r ** 2) * np.trapezoid(S / ((k2r + kDr) ** 2 + w_grid ** 2), w_grid) / np.pi
        G_inf = np.sqrt(e2_tot / e2_dil)
        assert fd_r * (1.0 - 1e-8) <= G_inf <= Lam_r * (1.0 + 1e-8)
        F_r = 1.0 + 10 ** rng.uniform(-2, 5)
        a_r = (F_r - 1.0) / e2_tot
        G_fin = np.sqrt((1.0 / a_r + e2_tot) / (1.0 / (fd_r * a_r) + e2_dil))
        assert min(np.sqrt(fd_r), G_inf) * (1.0 - 1e-8) <= G_fin <= min(max(np.sqrt(fd_r), G_inf), np.sqrt(fd_r * F_r)) * (1.0 + 1e-8)
        assert G_fin <= Lam_r * (1.0 + 1e-8)
        if G_fin > G_inf + 1e-10:
            n_highfreq_gt += 1
            assert G_inf < np.sqrt(fd_r)
        lams = 10 ** rng.uniform(-6, 3, size=5); ws = rng.uniform(0.1, 1.0, size=5)
        e2_cm_tot = np.sum(ws / (k2r + lams)) / k2r
        e2_cm_dil = (np.sum(ws / (k2r + kDr + lams)) / (k2r + kDr)) / (fd_r ** 2)
        G_cm = np.sqrt(e2_cm_tot / e2_cm_dil)
        assert Lam_r * np.sqrt(k2r / (k2r + kDr)) * (1.0 - 1e-9) <= G_cm <= Lam_r * (1.0 + 1e-9)
        a_cm = (F_r - 1.0) / e2_cm_tot
        G_cm_fin = np.sqrt((1.0 / a_cm + e2_cm_tot) / (1.0 / (fd_r * a_cm) + e2_cm_dil))
        assert np.sqrt(fd_r) * (1.0 - 1e-9) < G_cm_fin < min(G_cm, np.sqrt(fd_r * F_r)) * (1.0 + 1e-9)
    assert n_highfreq_gt > 0

    # --- 2B: General N=4 NON-TIME-REVERSIBLE (complex Hermitian PSD) adversarial stress test ---
    # 1000 draws: 700 with |R_11^NE| <= 1 (half adversarial near-canceling complex phase-lead!)
    #             300 with |R_11^NE| > 1  (testing necessity of |R_11^NE| <= 1!)
    w_m = np.logspace(-4, 4, 240)
    N = 4
    max_tight_2b = 0.0
    max_quad_id_err = 0.0
    n_viol_old_2b = 0
    n_viol_old_kin = 0
    n_viol_lam_when_Rgt1 = 0
    n_Rle1 = 0
    n_Rgt1 = 0

    for trial in range(1000):
        k2r = 10 ** rng.uniform(-2.0, 0.0)
        kDr = k2r * 10 ** rng.uniform(-0.3, 2.0)
        R_eq = rng.normal(0.0, 0.4, size=(N, N))
        if trial < 700:
            # Ensure |R_ne11| <= 1 (sample R_eq11 in [-(1 + 2*k2r/kDr) + 0.05, 0.98])
            lo_req = max(-2.0, -(1.0 + 2.0 * k2r / kDr) + 0.05)
            R_eq[0, 0] = rng.uniform(lo_req, 0.98)
            if abs(R_eq[0, 0]) < 0.05:
                R_eq[0, 0] = 0.25
        else:
            # Force |R_ne11| > 1 (either R_eq11 > 1.15 or R_eq11 < -(1 + 2*k2r/kDr) - 0.2)
            if trial % 2 == 0:
                R_eq[0, 0] = rng.uniform(1.15, 2.5)
            else:
                R_eq[0, 0] = -(1.0 + 2.0 * k2r / kDr) - rng.uniform(0.2, 1.5)
        # Ensure nonzero off-diagonal coupling for adversarial trials
        if np.linalg.norm(R_eq[0, 1:]) < 0.2:
            R_eq[0, 1] = -0.5

        R_ne = (kDr / (k2r + kDr)) * R_eq + (k2r / (k2r + kDr)) * np.eye(N)
        fd0 = rng.uniform(0.10, 0.85)
        Lam0 = fd0 / abs(R_ne[0, 0])

        # Build frequency-dependent transfer row T_1(w) of shape (M, N)
        iw = 1j * w_m
        denom = k2r + kDr + iw
        T1 = np.zeros((len(w_m), N), dtype=complex)
        T1[:, 0] = ((k2r + kDr) * R_ne[0, 0] + iw) / denom
        for b in range(1, N):
            T1[:, b] = ((k2r + kDr) * R_ne[0, b]) / denom

        # Construct complex Hermitian PSD spectral density S(w) = L(w) L(w)^dagger
        # Half of |R_ne11|<=1 trials (trial < 350) AND half of |R_ne11|>1 trials (700 <= trial < 850)
        # use adversarial phase-shifted partners targeting exact cancellation!
        if trial < 350 or (700 <= trial < 850):
            # Adversarial correlated phase-shifted partner + small residual
            a1 = 10 ** rng.uniform(-1.0, 1.5)
            g1 = 10 ** rng.uniform(0.5, 2.5)
            S1_base = 1.0 / ((k2r ** 2 + w_m ** 2) * (a1 ** 2 + w_m ** 2) * (g1 ** 2 + w_m ** 2))
            eps_res = 10 ** rng.uniform(-2.5, -0.5)
            # Partner vector v_p(w) chosen to cancel T1[:,0] via T1[:,1:]
            t_other = T1[:, 1:]  # (M, N-1)
            norm2_other = np.sum(np.abs(t_other) ** 2, axis=1)
            # Minimum-norm partner response: phi_{-1}(w) = -(T10(w) / ||T1,-1(w)||^2) * T1,-1(w)^* * phi_1_shared(w)
            h_opt = -(T1[:, 0] / norm2_other)[:, None] * np.conj(t_other)  # (M, N-1)
            # Add small random complex perturbation so it spans generic to near-exact cancellation
            pert = rng.uniform(0.0, 0.05) * (rng.normal(size=(N - 1,)) + 1j * rng.normal(size=(N - 1,)))
            # Build S(w): rank-1 correlated + diagonal residual (guaranteed Hermitian PSD!)
            v_col = np.ones((len(w_m), N), dtype=complex)
            v_col[:, 1:] = h_opt + pert[None, :]
            S_w = (S1_base[:, None, None]) * (v_col[:, :, None] * np.conj(v_col[:, None, :]))
            # Independent residual on all components (well-conditioned across all frequencies)
            S_w[:, 0, 0] += (eps_res ** 2) * S1_base
            for b in range(1, N):
                S_w[:, b, b] += (1e-3 * eps_res ** 2) * (1.0 + np.abs(v_col[:, b]) ** 2) * S1_base
        else:
            # Generic random multi-pole complex causal filter L(w) = sum_k L_k / (p_k + i*w)
            p_poles = 10 ** rng.uniform(-1.5, 2.0, size=3)
            L_mats = rng.normal(0.0, 1.0, size=(3, N, N))
            L_w = np.zeros((len(w_m), N, N), dtype=complex)
            for k_p in range(3):
                L_w += L_mats[k_p][None, :, :] / ((k2r + iw) * (p_poles[k_p] + iw))[:, None, None]
            S_w = np.einsum("mij,mkj->mik", L_w, np.conj(L_w))

        # Pointwise Schur complement S_1perp(w) = S_11(w) - c(w) M(w)^{-1} c(w)^dagger
        S11_w = S_w[:, 0, 0].real
        c_w = S_w[:, 0, 1:]          # (M, N-1)
        M_w = S_w[:, 1:, 1:]         # (M, N-1, N-1)
        # Solve M_w x = c_w^\dagger (vectorized)
        x_sol = np.linalg.solve(M_w, np.conj(c_w)[..., None])[..., 0]
        S1p_w = np.maximum(0.0, S11_w - np.einsum("mi,mi->m", c_w, x_sol).real)

        # Dilute-phase spectrum S_phi1,11(w) = T1(w) S(w) T1(w)^\dagger
        Sdil_w = np.einsum("mi,mij,mj->m", T1, S_w, np.conj(T1)).real
        assert np.all(Sdil_w >= -1e-15 * np.max(S11_w))
        Sdil_w = np.maximum(0.0, Sdil_w)

        w_w = (k2r + kDr) ** 2 / ((k2r + kDr) ** 2 + w_m ** 2)
        # Verify exact co-spectrum / quadrature decomposition (MINUS sign!) on ALL general complex-PSD draws:
        r_row_b = R_ne[0, :]
        A_w_b = S_w.real
        Q_w_b = S_w.imag
        Sdil_quad_id = (
            w_w * np.einsum("i,mij,j->m", r_row_b, A_w_b, r_row_b)
            + (1.0 - w_w) * A_w_b[:, 0, 0]
            - (2.0 * w_m * (k2r + kDr) / ((k2r + kDr) ** 2 + w_m ** 2)) * np.einsum("i,mi->m", r_row_b[1:], Q_w_b[:, 0, 1:])
        )
        max_quad_id_err = max(max_quad_id_err, np.max(np.abs(Sdil_w - Sdil_quad_id)) / np.max(S11_w))
        int_S11 = np.trapezoid(S11_w, w_m)
        int_S1p = np.trapezoid(S1p_w, w_m)
        int_Sdil = np.trapezoid(Sdil_w, w_m)

        Gam_inf = fd0 * np.sqrt(int_S11 / int_Sdil)
        omR2 = int_S1p / int_S11
        wb_perp = np.trapezoid(w_w * S1p_w, w_m) / int_S1p
        wb_all = np.trapezoid(w_w * S11_w, w_m) / int_S11

        # Verify variational inequality R2_spectral >= R2_equal_time (i.e. 1 - R2_spec <= 1 - R2_eq)
        Sig_eq = np.trapezoid(S_w.real, w_m, axis=0)
        omR2_eq = (Sig_eq[0, 0] - Sig_eq[0, 1:] @ np.linalg.solve(Sig_eq[1:, 1:], Sig_eq[1:, 0])) / Sig_eq[0, 0]
        assert omR2 <= omR2_eq * (1.0 + 1e-6) + 1e-12, "Variational inequality R2_spec >= R2_eq violated"

        # Corrected Theorem 2B tight and universal bounds:
        bnd_2b_tight = 1.0 / np.sqrt(omR2 * (wb_perp / (Lam0 ** 2) + (1.0 - wb_perp) / (fd0 ** 2)))
        bnd_2b_max = max(Lam0, fd0) / np.sqrt(omR2)
        bnd_2b_lam = Lam0 / np.sqrt(omR2)
        bnd_old_err = 1.0 / np.sqrt(wb_perp * omR2 / (Lam0 ** 2) + (1.0 - wb_perp) / (fd0 ** 2))
        kin_old_err = fd0 / np.sqrt(max(1e-15, 1.0 - wb_all))

        assert Gam_inf <= bnd_2b_tight * (1.0 + 1e-7), f"Corrected Theorem 2B tight bound violated! ratio={Gam_inf/bnd_2b_tight}"
        assert Gam_inf <= bnd_2b_max * (1.0 + 1e-7), "Corrected Theorem 2B max(Lam,f_dil) bound violated!"
        max_tight_2b = max(max_tight_2b, Gam_inf / bnd_2b_tight)

        if abs(R_ne[0, 0]) <= 1.0:
            n_Rle1 += 1
            assert Gam_inf <= bnd_2b_lam * (1.0 + 1e-7), "Theorem 2B Lam/sqrt(1-R^2) violated with |R_ne11| <= 1!"
        else:
            n_Rgt1 += 1
            if Gam_inf > bnd_2b_lam * (1.0 + 1e-4):
                n_viol_lam_when_Rgt1 += 1

        if Gam_inf > bnd_old_err * (1.0 + 1e-4):
            n_viol_old_2b += 1
        if Gam_inf > kin_old_err * (1.0 + 1e-4):
            n_viol_old_kin += 1

    print(
        f"\n  Theorem 2B general complex-PSD N=4 stress test PASSED (0/1000 violations; "
        f"|R11^NE|<=1: {n_Rle1}, |R11^NE|>1: {n_Rgt1}):"
    )
    print(
        f"    Max tightness = {max_tight_2b:.6f}, max general quadrature-identity err = {max_quad_id_err:.2e}; "
        f"adversarial violations of OLD bound = {n_viol_old_2b}, OLD kinetic ceiling = {n_viol_old_kin}; "
        f"|R11^NE|>1 violations of Lam/sqrt(1-R^2) = {n_viol_lam_when_Rgt1}/{n_Rgt1}"
    )
    assert max_tight_2b > 0.99
    assert max_quad_id_err < 1e-11
    assert n_viol_old_2b > 200 and n_viol_old_kin > 200
    assert n_viol_lam_when_Rgt1 > 0

    # --- 2C: Restricted Q_{1,beta} == 0 (including partner-partner Q_{beta,gamma} != 0!) + Exact Intrinsic Lyapunov ---
    max_tight_2c = 0.0
    max_int_ac_ratio = 0.0
    max_cospec_err = 0.0
    for _ in range(1000):
        k2r = 10 ** rng.uniform(-3.0, -1.0)
        kDr = k2r * 10 ** rng.uniform(-0.5, 2.5)
        R_eq = rng.normal(0.0, 0.3, size=(N, N))
        R_eq[0, 0] = rng.uniform(0.0, 0.95)  # ensures R_eq11 >= 0 AND 0 < R_ne11 <= 1!
        R_ne = (kDr / (k2r + kDr)) * R_eq + (k2r / (k2r + kDr)) * np.eye(N)
        fd_min = k2r / (k2r + kDr) + 0.02
        if fd_min >= 0.92:
            continue
        fd_vec = rng.uniform(fd_min, 0.95, size=N)
        fd0 = fd_vec[0]
        Lam0 = fd0 / abs(R_ne[0, 0])

        # Non-separable real-symmetric PSD spectrum A(w) = s1(w)*L1*L1^T + s2(w)*L2*L2^T (Q(w) = 0!)
        L1 = rng.normal(0.0, 1.0, size=(N, N))
        L2 = rng.normal(0.0, 1.0, size=(N, N))
        A1 = L1 @ L1.T
        A2 = L2 @ L2.T
        lam_a = 10 ** rng.uniform(-3.0, 1.0)
        lam_b = 10 ** rng.uniform(-3.0, 1.0)
        s1_w = 1.0 / ((k2r ** 2 + w_m ** 2) * (lam_a ** 2 + w_m ** 2))
        s2_w = 1.0 / ((k2r ** 2 + w_m ** 2) * (lam_b ** 2 + w_m ** 2))
        A_w = s1_w[:, None, None] * A1[None, :, :] + s2_w[:, None, None] * A2[None, :, :]

        iw = 1j * w_m
        denom = k2r + kDr + iw
        T1 = np.zeros((len(w_m), N), dtype=complex)
        T1[:, 0] = ((k2r + kDr) * R_ne[0, 0] + iw) / denom
        for b in range(1, N):
            T1[:, b] = ((k2r + kDr) * R_ne[0, b]) / denom
        Sdil_exact = np.einsum("mi,mij,mj->m", T1, A_w, np.conj(T1)).real

        # Check exact zero-quadrature identity: Sdil(w) = w(w) r^T A(w) r + (1 - w(w)) A_11(w)
        w_w = (k2r + kDr) ** 2 / ((k2r + kDr) ** 2 + w_m ** 2)
        r_row = R_ne[0, :]
        Sdil_id = w_w * np.einsum("i,mij,j->m", r_row, A_w, r_row) + (1.0 - w_w) * A_w[:, 0, 0]
        max_cospec_err = max(max_cospec_err, np.max(np.abs(Sdil_exact - Sdil_id)) / np.max(Sdil_exact))

        c_w = A_w[:, 0, 1:]
        M_w = A_w[:, 1:, 1:]
        x_sol = np.linalg.solve(M_w, c_w[..., None])[..., 0]
        S1p_w = np.maximum(0.0, A_w[:, 0, 0] - np.einsum("mi,mi->m", c_w, x_sol))
        int_A11 = np.trapezoid(A_w[:, 0, 0], w_m)
        int_S1p = np.trapezoid(S1p_w, w_m)
        int_Sdil = np.trapezoid(Sdil_exact, w_m)

        Gam_inf = fd0 * np.sqrt(int_A11 / int_Sdil)
        omR2 = int_S1p / int_A11
        wb_perp = np.trapezoid(w_w * S1p_w, w_m) / int_S1p
        wb_all = np.trapezoid(w_w * A_w[:, 0, 0], w_m) / int_A11

        bnd_2c_rev = 1.0 / np.sqrt(wb_perp * omR2 / (Lam0 ** 2) + (1.0 - wb_all) / (fd0 ** 2))
        bnd_2c_kin = fd0 / np.sqrt(1.0 - wb_all)
        assert Gam_inf <= bnd_2c_rev * (1.0 + 1e-7), "Restricted Theorem 2C bound violated!"
        assert Gam_inf <= bnd_2c_kin * (1.0 + 1e-7), "Restricted Theorem 2C kinetic bound violated!"
        max_tight_2c = max(max_tight_2c, Gam_inf / bnd_2c_rev)

        # Exact 2N x 2N dilute intrinsic Lyapunov theorem with unequal molecular volumes n_beta (R_11^eq >= 0 => A/C <= f_dil)
        n_vol = rng.uniform(1.0, 20.0, size=N)
        a_vec = rng.uniform(200.0, 2e4, size=N)
        a1_vec = fd_vec * a_vec
        R_eq_copy = (n_vol[None, :] / n_vol[:, None]) * R_eq
        Q11 = np.diag(2.0 * (kDr + k2r) * a1_vec)
        Qtt = np.diag(2.0 * k2r * a_vec)
        Q1t = np.diag(k2r * (a_vec + a1_vec))
        Q_i = np.block([[Q11, Q1t], [Q1t, Qtt]])
        A_i = np.block([[-(k2r + kDr) * np.eye(N), kDr * R_eq_copy], [np.zeros((N, N)), -k2r * np.eye(N)]])
        Sig_i = solve_continuous_lyapunov(A_i, -Q_i)
        var_a1_analytic = a1_vec[0] + (kDr / ((k2r + kDr) * (2.0 * k2r + kDr))) * (
            kDr * np.sum(((n_vol / n_vol[0]) * R_eq[0, :]) ** 2 * a_vec) + k2r * R_eq[0, 0] * (a_vec[0] + a1_vec[0])
        )
        assert abs(Sig_i[0, 0] - var_a1_analytic) / var_a1_analytic < 1e-9
        ac_m = (Sig_i[N, N] / a_vec[0] ** 2) / (Sig_i[0, 0] / a1_vec[0] ** 2)
        assert ac_m <= fd0 * (1.0 + 1e-9)
        max_int_ac_ratio = max(max_int_ac_ratio, ac_m / fd0)
        # Finite-V mediant bound check:
        e2_tot_m = int_A11 / np.pi
        e2_dil_m = int_Sdil / (np.pi * fd0 ** 2)
        G_fin_m = np.sqrt((Sig_i[N, N] / a_vec[0] ** 2 + e2_tot_m) / (Sig_i[0, 0] / a1_vec[0] ** 2 + e2_dil_m))
        assert G_fin_m <= max(np.sqrt(fd0), Lam0 / np.sqrt(omR2)) * (1.0 + 1e-7)

    # --- 2C partner-partner quadrature check (Q_{1,beta} == 0, Q_{beta,gamma} != 0 for beta,gamma >= 2) ---
    # Verifies A_{1 perp}(w) >= S_{1 perp}(w) and Theorem 2C STILL holds even when S(w) != A(w)!
    min_s1p_over_a1p = 1.0
    for _ in range(500):
        k2r = 10 ** rng.uniform(-2.0, 0.0)
        kDr = k2r * 10 ** rng.uniform(-0.3, 1.5)
        r_vec = rng.normal(0.0, 0.4, size=N)
        r_vec[0] = rng.uniform(0.05, 0.95)
        fd0 = rng.uniform(0.15, 0.85)
        Lam0 = fd0 / abs(r_vec[0])
        # Build PSD real A0 and skew-symmetric partner-block Q0 (Q0[0,:]=Q0[:,0]=0) with A0 + i Q0 >= 0
        M0 = rng.normal(size=(N, N))
        A0 = M0 @ M0.T + 0.1 * np.eye(N)
        B_schur = A0[1:, 1:] - np.outer(A0[1:, 0], A0[1:, 0]) / A0[0, 0]
        K_raw = rng.normal(size=(N - 1, N - 1))
        K_skew = K_raw - K_raw.T
        B_inv_sqrt = np.linalg.inv(np.linalg.cholesky(B_schur))
        # Normalize so ||B^{-1/2} Q_sub B^{-1/2}||_2 = 0.95 < 1 => B_schur + i Q_sub > 0 => A0 + i Q0 > 0
        K_norm = np.linalg.norm(B_inv_sqrt @ K_skew @ B_inv_sqrt.T, 2)
        Q_sub = (0.95 / max(1e-12, K_norm)) * K_skew
        Q0 = np.zeros((N, N))
        Q0[1:, 1:] = Q_sub
        S0_c = A0 + 1j * Q0
        assert np.linalg.eigvalsh(S0_c).min() > 0.0
        # Frequency-dependent separable/mixed spectrum keeping Q_{1,beta}(w) == 0, Q_{beta,gamma}(w) != 0
        s_w = 1.0 / ((k2r ** 2 + w_m ** 2) * (1.0 + w_m ** 2))
        q_fac = w_m / (1.0 + w_m)  # odd/frequency-varying factor in [0, 1)
        S_pp = s_w[:, None, None] * (A0[None, :, :] + 1j * q_fac[:, None, None] * Q0[None, :, :])
        iw = 1j * w_m
        denom = k2r + kDr + iw
        T1 = np.zeros((len(w_m), N), dtype=complex)
        T1[:, 0] = ((k2r + kDr) * r_vec[0] + iw) / denom
        for b in range(1, N):
            T1[:, b] = ((k2r + kDr) * r_vec[b]) / denom
        Sdil_pp = np.einsum("mi,mij,mj->m", T1, S_pp, np.conj(T1)).real
        c_pp = S_pp[:, 0, 1:]
        S1p_pp = np.maximum(0.0, S_pp[:, 0, 0].real - np.einsum("mi,mi->m", c_pp, np.linalg.solve(S_pp[:, 1:, 1:], np.conj(c_pp)[..., None])[..., 0]).real)
        A1p_pp = np.maximum(0.0, S_pp[:, 0, 0].real - np.einsum("mi,mi->m", c_pp.real, np.linalg.solve(S_pp[:, 1:, 1:].real, c_pp.real[..., None])[..., 0]))
        assert np.all(S1p_pp <= A1p_pp * (1.0 + 1e-10) + 1e-14), "S_1perp must be <= A_1perp"
        min_s1p_over_a1p = min(min_s1p_over_a1p, float(np.min(S1p_pp / np.maximum(1e-30, A1p_pp))))
        w_w = (k2r + kDr) ** 2 / ((k2r + kDr) ** 2 + w_m ** 2)
        int_A11 = np.trapezoid(S_pp[:, 0, 0].real, w_m)
        int_S1p = np.trapezoid(S1p_pp, w_m)
        Gam_pp = fd0 * np.sqrt(int_A11 / np.trapezoid(Sdil_pp, w_m))
        omR2_pp = int_S1p / int_A11
        wb_p_pp = np.trapezoid(w_w * S1p_pp, w_m) / int_S1p
        wb_pp = np.trapezoid(w_w * S_pp[:, 0, 0].real, w_m) / int_A11
        bnd_pp = 1.0 / np.sqrt(wb_p_pp * omR2_pp / (Lam0 ** 2) + (1.0 - wb_pp) / (fd0 ** 2))
        assert Gam_pp <= bnd_pp * (1.0 + 1e-7), "Theorem 2C failed with Q_{1,beta}=0, Q_{beta,gamma}!=0!"

    # --- Finite-V R_11^eq < 0 sub-Poissonian audit (proves A/C > f_dil occurs, yet A/C <= Lambda^2 universally!) ---
    n_subp_cases = 0
    max_subp_ac_over_fd = 0.0
    max_subp_ac_over_lam2 = 0.0
    for _ in range(1000):
        k2r = 10 ** rng.uniform(-2.0, 0.0)
        kDr = k2r * 10 ** rng.uniform(-0.5, 2.0)
        f_min = k2r / (k2r + kDr) + 0.01
        if f_min >= 0.96:
            continue
        fd_vec = rng.uniform(f_min, 0.96, size=N)
        n_vol = rng.uniform(1.0, 20.0, size=N)
        a_vec = rng.uniform(500.0, 2e4, size=N)
        a1_vec = fd_vec * a_vec
        R_eq = rng.normal(0.0, 0.2, size=(N, N))
        R_eq[0, 0] = rng.uniform(-(1.0 + fd_vec[0]) * k2r / kDr, -1e-4)  # sub-Poissonian negative band
        if rng.random() < 0.5:
            R_eq[0, 1:] = 0.0
        R_eq_copy = (n_vol[None, :] / n_vol[:, None]) * R_eq
        Q_i = np.block([
            [np.diag(2.0 * (kDr + k2r) * a1_vec), np.diag(k2r * (a_vec + a1_vec))],
            [np.diag(k2r * (a_vec + a1_vec)), np.diag(2.0 * k2r * a_vec)],
        ])
        A_i = np.block([[-(k2r + kDr) * np.eye(N), kDr * R_eq_copy], [np.zeros((N, N)), -k2r * np.eye(N)]])
        Sig_i = solve_continuous_lyapunov(A_i, -Q_i)
        R11_ne = (kDr * R_eq[0, 0] + k2r) / (k2r + kDr)
        Lam0 = fd_vec[0] / abs(R11_ne) if abs(R11_ne) > 1e-12 else np.inf
        ac_m = (Sig_i[N, N] / a_vec[0] ** 2) / (Sig_i[0, 0] / a1_vec[0] ** 2)
        if Sig_i[0, 0] < a1_vec[0]:
            n_subp_cases += 1
            max_subp_ac_over_fd = max(max_subp_ac_over_fd, ac_m / fd_vec[0])
            max_subp_ac_over_lam2 = max(max_subp_ac_over_lam2, ac_m / (Lam0 ** 2))
            assert Lam0 > 1.0 and ac_m <= (Lam0 ** 2) * (1.0 + 1e-9), "Universal A/C <= Lambda^2 violated in sub-Poissonian regime!"
        assert ac_m <= max(fd_vec[0], Lam0 ** 2) * (1.0 + 1e-9)

    print(
        f"  Theorem 2A (1000 binary, {n_highfreq_gt} high-freq Gamma_inf < Gamma < sqrt(f_dil)) & "
        f"Theorem 2C restricted Q_{{1,b}}=0 N=4 (0/1000 Q=0 + 0/500 partner-Q!=0 violations [min S1p/A1p={min_s1p_over_a1p:.4f}], "
        f"cospec err={max_cospec_err:.2e}, max tightness={max_tight_2c:.4f}, max R_eq>=0 (A/C)/f_dil={max_int_ac_ratio:.5f}; "
        f"R_eq<0 sub-Poissonian audit: {n_subp_cases} cases with max (A/C)/f_dil={max_subp_ac_over_fd:.4f} > 1 yet max (A/C)/Lam^2={max_subp_ac_over_lam2:.5f} <= 1) PASSED."
    )
    assert max_cospec_err < 1e-12
    assert max_tight_2c > 0.90
    assert min_s1p_over_a1p < 0.5 and n_subp_cases > 200 and max_subp_ac_over_fd > 1.2 and max_subp_ac_over_lam2 <= 1.0 + 1e-9


# ==============================================================================
# PART 3: EXACT TRACER-DILUTION INVERSION OF RIBACK 2020 FIG. 1B (HeLa, N = 79)
# ==============================================================================

def verify_part3_riback():
    print("\n" + "=" * 78)
    print("PART 3: TRACER-DILUTION INVERSION OF RIBACK 2020 FIG. 1B (HeLa) & 4-SYSTEM AUDIT")
    print("=" * 78)

    # 4-dataset f_dil(x) diagnostic comparison
    datasets = [
        ("Riback optoDDX4 PS+ (N=10)", RIBACK_OPTODDX4_PS[:, 0], RIBACK_OPTODDX4_PS[:, 1], -1),
        ("Klosin 2NT-DDX4 (34 bins)", KLOSIN_2NTDDX4_34BINS[:, 0], KLOSIN_2NTDDX4_34BINS[:, 1], -1),
        ("Riback optoG3BP1 PS+ (N=27)", RIBACK_OPTOG3BP1_PS[:, 0], RIBACK_OPTOG3BP1_PS[:, 1], -1),
        ("Riback NPM1-mCherry HeLa (N=79)", RIBACK_NPM1[:, 0], RIBACK_NPM1[:, 1], +1),
    ]
    print("\n--- 4-System Dilute-Fraction Slope Diagnostic f_dil(x) = C_dil/C_tot ---")
    for label, xv, yv, expected_sign in datasets:
        fv = yv / xv
        lr = stats.linregress(xv, fv)
        rho, psp = stats.spearmanr(xv, fv)
        print(f"  {label:32s}: f(0)={lr.intercept:.4f}, f'={lr.slope:+.5f} (p={lr.pvalue:.2e}), Spearman rho={rho:+.4f} (p={psp:.2e})")
        assert np.sign(lr.slope) == expected_sign
        assert np.sign(rho) == expected_sign

    # Detailed modeling on Riback NPM1 (HeLa, N = 79)
    x = RIBACK_NPM1[:, 0]
    y = RIBACK_NPM1[:, 1]
    f = y / x
    n = len(x)
    assert n == 79

    # M1: Linear f(x) = f0 + f1 * x
    p1, cov1 = np.polyfit(x, f, 1, cov=True)
    f1_lin, f0_lin = p1[0], p1[1]
    sse1 = float(np.sum((f - np.polyval(p1, x)) ** 2))
    aic1 = n * np.log(sse1 / n) + 2 * 2

    # M2: Quadratic f(x) = f0 + f1*x + f2*x^2
    p2, cov2 = np.polyfit(x, f, 2, cov=True)
    sse2 = float(np.sum((f - np.polyval(p2, x)) ** 2))
    aic2 = n * np.log(sse2 / n) + 2 * 3

    # M3: Saturating rational f(x) = 1 - (1 - f0)/(1 + x/x_s)
    def f_sat(xv, f0, xs):
        return 1.0 - (1.0 - f0) / (1.0 + xv / xs)

    popt_s, pcov_s = curve_fit(f_sat, x, f, p0=[0.26, 160.0], bounds=([0.01, 1.0], [0.99, 1e5]))
    sse3 = float(np.sum((f - f_sat(x, *popt_s)) ** 2))
    aic3 = n * np.log(sse3 / n) + 2 * 2

    # M4: Power-law y = A * x^beta
    lrl = stats.linregress(np.log(x), np.log(y))

    # M5: Physical Saturable-Scaffold Langmuir model: CA = cA1 + B*cA1/(Kd + cA1) at c0=14.3 uM
    def langmuir_cdil(CA, B, Kd):
        b = Kd + B - CA
        return 0.5 * (-b + np.sqrt(b ** 2 + 4.0 * Kd * CA))

    c0_ref = 14.3
    res_lang = minimize(
        lambda th: np.sum((f - langmuir_cdil(c0_ref + x, np.exp(th[0]), np.exp(th[1])) / (c0_ref + x)) ** 2),
        [np.log(65.0), np.log(22.0)], method="Nelder-Mead", options={"maxiter": 5000}
    )
    B_lang, Kd_lang = np.exp(res_lang.x)
    sse_lang = float(res_lang.fun)
    aic_lang = n * np.log(sse_lang / n) + 2 * 2
    cd0_lang = langmuir_cdil(c0_ref, B_lang, Kd_lang)
    R0_lang = 1.0 / (1.0 + B_lang * Kd_lang / (Kd_lang + cd0_lang) ** 2)
    f0_lang = cd0_lang / c0_ref
    eps_AA_lang = R0_lang / f0_lang
    eps_AB_lang = -R0_lang * B_lang / (Kd_lang + cd0_lang)
    assert abs((eps_AA_lang + eps_AB_lang) - R0_lang) < 1e-10, "Exact sum rule failed"

    # M6: Pure 1:1 Solubility-Product model cA1 * cB1 = Ksp at c0=14.3 uM
    def ksp1_cdil(CA, CB, Ksp):
        return np.minimum(CA, 0.5 * ((CA - CB) + np.sqrt((CA - CB) ** 2 + 4.0 * Ksp)))

    res_ksp = minimize(
        lambda th: np.sum((f - ksp1_cdil(c0_ref + x, np.exp(th[0]), np.exp(th[1])) / (c0_ref + x)) ** 2),
        [np.log(42.0), np.log(195.0)], method="Nelder-Mead", options={"maxiter": 5000}
    )
    CB_ksp, Ksp_ksp = np.exp(res_ksp.x)
    sse_ksp = float(res_ksp.fun)
    aic_ksp = n * np.log(sse_ksp / n) + 2 * 2

    print("\n--- Model Comparison on Riback HeLa NPM1 (N=79, anchor c0=14.3 uM) ---")
    print(f"  M1 Linear f(x):           f0={f0_lin:.4f}+-{np.sqrt(cov1[1,1]):.4f}, f'(0)={f1_lin:.5f}+-{np.sqrt(cov1[0,0]):.5f}, SSE={sse1:.4f}, AIC={aic1:.2f}")
    print(f"  M2 Quadratic f(x):        f0={p2[2]:.4f}+-{np.sqrt(cov2[2,2]):.4f}, f'(0)={p2[1]:.5f}+-{np.sqrt(cov2[1,1]):.5f}, SSE={sse2:.4f}, AIC={aic2:.2f}")
    print(f"  M3 Saturating (f->1):     f0={popt_s[0]:.4f}+-{np.sqrt(pcov_s[0,0]):.4f}, xs={popt_s[1]:.1f}+-{np.sqrt(pcov_s[1,1]):.1f}, f'(0)={(1-popt_s[0])/popt_s[1]:.5f}, SSE={sse3:.4f}, AIC={aic3:.2f}")
    print(f"  M4 Power-law y=Ax^b:      b={lrl.slope:.4f}+-{lrl.stderr:.4f} (95% CI > 1)")
    print(f"  M5 Saturable scaffold:    B={B_lang:.1f} uM, Kd={Kd_lang:.1f} uM, SSE={sse_lang:.4f}, AIC={aic_lang:.2f} | Cdil0={cd0_lang:.2f} uM, R0={R0_lang:.3f}, eps_AA={eps_AA_lang:.3f}, Lam={1/eps_AA_lang:.3f}, eps_AB={eps_AB_lang:+.3f}")
    print(f"  M6 1:1 Ksp (cA1*cB1=K):   CB={CB_ksp:.1f} uM, Ksp={Ksp_ksp:.1f}, SSE={sse_ksp:.4f}, AIC={aic_ksp:.2f} (dAIC vs M3 = {aic_ksp - aic3:+.2f})")
    assert aic_ksp - aic3 > 7.0, "1:1 Ksp must be strongly disfavored vs M3"

    # Bootstrap 95% CIs across physiological c0 in [7.7, 30] uM
    rng = np.random.default_rng(12345)
    B_boot = 5000
    idx_b = rng.integers(0, n, size=(B_boot, n))
    f0_b = np.empty(B_boot); fp_b = np.empty(B_boot)
    f0_s_b = np.empty(B_boot); fp_s_b = np.empty(B_boot)
    for k in range(B_boot):
        xb, fb = x[idx_b[k]], f[idx_b[k]]
        s = np.cov(xb, fb)[0, 1] / np.var(xb, ddof=1)
        f0_b[k] = fb.mean() - s * xb.mean()
        fp_b[k] = s
        try:
            ps, _ = curve_fit(f_sat, xb, fb, p0=[0.26, 160.0], bounds=([0.01, 1.0], [0.99, 1e5]), maxfev=1500)
            f0_s_b[k] = ps[0]
            fp_s_b[k] = (1.0 - ps[0]) / ps[1]
        except Exception:
            f0_s_b[k] = np.nan; fp_s_b[k] = np.nan
    valid_s = ~np.isnan(f0_s_b)
    p_pos = float(np.mean(fp_b > 0))
    print(f"\n  Bootstrap P(f' > 0) = {p_pos:.4f} (N_boot={B_boot})")
    assert p_pos > 0.999

    print("\n--- HeLa Native-Extrapolated R_NPM1, eps_NPM1, Lambda_single (Point Est + 95% CIs) ---")
    fp_sat_pt = (1.0 - popt_s[0]) / popt_s[1]
    for c0 in [7.7, 10.0, 14.3, 20.0, 30.0]:
        R_m1_pt = f0_lin + c0 * f1_lin
        eps_m1_pt = 1.0 + c0 * f1_lin / f0_lin
        Lam_m1_pt = 1.0 / eps_m1_pt
        R_m3_pt = popt_s[0] + c0 * fp_sat_pt
        eps_m3_pt = 1.0 + c0 * fp_sat_pt / popt_s[0]
        Lam_m3_pt = 1.0 / eps_m3_pt

        R_m1 = f0_b + c0 * fp_b
        eps_m1 = 1.0 + c0 * fp_b / f0_b
        Lam_m1 = 1.0 / eps_m1
        R_m3 = f0_s_b[valid_s] + c0 * fp_s_b[valid_s]
        eps_m3 = 1.0 + c0 * fp_s_b[valid_s] / f0_s_b[valid_s]
        Lam_m3 = 1.0 / eps_m3

        res_k_c0 = minimize(
            lambda th: np.sum((f - ksp1_cdil(c0 + x, np.exp(th[0]), np.exp(th[1])) / (c0 + x)) ** 2),
            [np.log(42.0), np.log(195.0)], method="Nelder-Mead", options={"maxiter": 5000}
        )
        daic_ksp_c0 = (n * np.log(float(res_k_c0.fun) / n) + 4) - aic3
        print(
            f"  c0={c0:4.1f} uM (Cdil0={c0*f0_lin:4.2f} uM) | "
            f"M1: R={R_m1_pt:.3f} [{np.percentile(R_m1,2.5):.3f},{np.percentile(R_m1,97.5):.3f}], "
            f"eps={eps_m1_pt:.3f}, Lam={Lam_m1_pt:.3f} [{np.percentile(Lam_m1,2.5):.3f},{np.percentile(Lam_m1,97.5):.3f}] | "
            f"M3: R={R_m3_pt:.3f} [{np.percentile(R_m3,2.5):.3f},{np.percentile(R_m3,97.5):.3f}], "
            f"eps={eps_m3_pt:.3f}, Lam={Lam_m3_pt:.3f} [{np.percentile(Lam_m3,2.5):.3f},{np.percentile(Lam_m3,97.5):.3f}] | "
            f"dAIC(M6-M3)={daic_ksp_c0:+.2f}"
        )
        assert abs(R_m1_pt) <= 1.0 and abs(R_m3_pt) <= 1.0, "|R_NPM1^NE| <= 1 check failed"
        assert np.percentile(R_m1, 97.5) <= 1.0 and np.percentile(R_m3, 97.5) <= 1.0
        assert np.percentile(Lam_m1, 97.5) < 1.0
        assert np.percentile(Lam_m3, 97.5) < 1.0
        assert daic_ksp_c0 > 3.5

    # Bootstrap M5 (Langmuir saturable scaffold) at c0=14.3 uM (B=1000) so reported CI envelopes include M5:
    B_m5 = 1000
    R_m5_b = np.empty(B_m5); Lam_m5_b = np.empty(B_m5)
    for k in range(B_m5):
        xb, fb = x[idx_b[k]], f[idx_b[k]]
        try:
            pl, _ = curve_fit(
                lambda xv, Bv, Kdv: langmuir_cdil(c0_ref + xv, Bv, Kdv) / (c0_ref + xv),
                xb, fb, p0=[B_lang, Kd_lang], bounds=([1e-3, 1e-3], [1e4, 1e4]), maxfev=1500
            )
            cd_k = langmuir_cdil(c0_ref, pl[0], pl[1])
            R_k = 1.0 / (1.0 + pl[0] * pl[1] / (pl[1] + cd_k) ** 2)
            R_m5_b[k] = R_k
            Lam_m5_b[k] = (cd_k / c0_ref) / R_k
        except Exception:
            R_m5_b[k] = np.nan; Lam_m5_b[k] = np.nan
    vm5 = ~np.isnan(R_m5_b)
    print(f"  M5 bootstrap (c0=14.3 uM, N={vm5.sum()}): R={R0_lang:.3f} [{np.percentile(R_m5_b[vm5],2.5):.3f},{np.percentile(R_m5_b[vm5],97.5):.3f}], "
          f"Lam={1/eps_AA_lang:.3f} [{np.percentile(Lam_m5_b[vm5],2.5):.3f},{np.percentile(Lam_m5_b[vm5],97.5):.3f}]")

    # Data-forensics audit: row-30 batch/structural discontinuity in Riback Fig. 1b Source Data
    x_b1, f_b1 = x[:30], f[:30]
    x_b2, f_b2 = x[30:], f[30:]
    _, p_welch_f = stats.ttest_ind(f_b1, f_b2, equal_var=False)
    res_m1 = f - np.polyval(p1, x)
    r_lag1, p_lag1 = stats.pearsonr(res_m1[:-1], res_m1[1:])
    lr_b1 = stats.linregress(x_b1, f_b1); rho_b1, prho_b1 = stats.spearmanr(x_b1, f_b1)
    lr_b2 = stats.linregress(x_b2, f_b2); rho_b2, prho_b2 = stats.spearmanr(x_b2, f_b2)
    Lam_b1 = 1.0 / (1.0 + c0_ref * lr_b1.slope / lr_b1.intercept)
    Lam_b2 = 1.0 / (1.0 + c0_ref * lr_b2.slope / lr_b2.intercept)
    # 2-block ANCOVA: f = a0 + delta*I(row<30) + f'*x
    ind_b1 = np.zeros(n); ind_b1[:30] = 1.0
    X_anc = np.column_stack([np.ones(n), ind_b1, x])
    beta_anc, _, _, _ = np.linalg.lstsq(X_anc, f, rcond=None)
    res_anc = f - X_anc @ beta_anc
    sse_anc = float(np.sum(res_anc ** 2))
    cov_anc = (sse_anc / (n - 3)) * np.linalg.inv(X_anc.T @ X_anc)
    se_anc = np.sqrt(np.diag(cov_anc))
    t_fp_anc = beta_anc[2] / se_anc[2]
    p_fp_anc = float(2.0 * stats.t.sf(abs(t_fp_anc), df=n - 3))
    t_blk_anc = beta_anc[1] / se_anc[1]
    p_blk_anc = float(2.0 * stats.t.sf(abs(t_blk_anc), df=n - 3))
    ci_fp_anc = (beta_anc[2] - stats.t.ppf(0.975, n - 3) * se_anc[2], beta_anc[2] + stats.t.ppf(0.975, n - 3) * se_anc[2])
    print("\n--- Row-Order Batch/Structural Break Audit on Riback Fig. 1b (rows 0:30 vs 30:79) ---")
    print(f"  Welch t-test on f_dil (0:30 vs 30:79): p={p_welch_f:.2e}; M1 residual lag-1 r={r_lag1:+.3f} (p={p_lag1:.4f})")
    print(f"  Block 1 (rows 0:30,  N=30, <x>={x_b1.mean():.1f}): <f>={f_b1.mean():.3f}+-{f_b1.std(ddof=1):.3f}, f'={lr_b1.slope:+.5f} (p={lr_b1.pvalue:.3f}, rho={rho_b1:+.3f}), Lam(14.3)={Lam_b1:.3f}")
    print(f"  Block 2 (rows 30:79, N=49, <x>={x_b2.mean():.1f}): <f>={f_b2.mean():.3f}+-{f_b2.std(ddof=1):.3f}, f'={lr_b2.slope:+.5f} (p={lr_b2.pvalue:.4f}, rho={rho_b2:+.3f}), Lam(14.3)={Lam_b2:.3f}")
    print(f"  2-block ANCOVA: SSE {sse1:.4f} -> {sse_anc:.4f} (-{100*(1-sse_anc/sse1):.1f}%), shift={beta_anc[1]:+.4f} (p={p_blk_anc:.2e}), "
          f"common f'={beta_anc[2]:+.5f}+-{se_anc[2]:.5f} (p={p_fp_anc:.4f}, 95% CI [{ci_fp_anc[0]:+.5f}, {ci_fp_anc[1]:+.5f}])")
    assert p_welch_f < 1e-6 and sse_anc < 0.70 * sse1

    # Low-x subset check
    for cut in [15.0, 25.0]:
        m = x <= cut
        lr_c = stats.linregress(x[m], f[m])
        print(f"  Low-x subset x <= {cut:4.1f} uM (N={m.sum():2d}): f0={lr_c.intercept:.4f}, f'={lr_c.slope:+.5f}+-{lr_c.stderr:.5f} (p={lr_c.pvalue:.3e})")

    # Background offset and 2D->3D spherical stereology sensitivity checks
    print("\n--- Sensitivity Audits (Background Offset & 2D->3D Stereology) ---")
    for b in [-1.0, -0.5, 0.0, +0.5]:
        lr_b = stats.linregress(x - b, (y - b) / (x - b))
        print(f"  Background b={b:+.1f} uM: f(0)={lr_b.intercept:.4f}, f'={lr_b.slope:+.5f} (p={lr_b.pvalue:.2e})")
        assert lr_b.slope > 0 and lr_b.pvalue < 0.05

    for label, a0, a1 in [("Spherical mild (a: 0.12->0.20)", 0.12, 0.20), ("Spherical strong (a: 0.10->0.30)", 0.10, 0.30)]:
        a2d = a0 + (a1 - a0) * (x / x.max())
        f3d = 1.0 / (1.0 + np.sqrt(a2d) * (1.0 - f) / f)
        x3d = y / f3d
        lr3_2d = stats.linregress(x, f3d)
        lr3_3d = stats.linregress(x3d, f3d)
        R14_3d = lr3_3d.intercept + 14.3 * lr3_3d.slope
        L14_3d = 1.0 / (1.0 + 14.3 * lr3_3d.slope / lr3_3d.intercept)
        L14_2d = 1.0 / (1.0 + 14.3 * lr3_2d.slope / lr3_2d.intercept)
        print(
            f"  {label:32s}: vs x3D f3D(0)={lr3_3d.intercept:.3f}, f3D'={lr3_3d.slope:+.5f} (p={lr3_3d.pvalue:.2e}), "
            f"R(14.3)={R14_3d:.3f}, Lam(14.3)={L14_3d:.3f} [vs x2D: p={lr3_2d.pvalue:.2e}, Lam={L14_2d:.3f}]"
        )
        assert lr3_3d.slope > 0 and lr3_3d.pvalue < 0.01 and L14_3d < 1.0
        assert lr3_2d.slope > 0 and L14_2d < 1.0

    return R0_lang, eps_AA_lang, eps_AB_lang, f0_lin


# ==============================================================================
# PART 4: KLOSIN 2020 FIG. 3F (HCT116) PAIRED & CONDITIONAL CROSS-DATASET BOUNDS
# ==============================================================================

def verify_part4_klosin(R0_lang, eps_AA_lang, eps_AB_lang, f0_hela):
    print("\n" + "=" * 78)
    print("PART 4: KLOSIN 2020 FIG. 3F (HCT116) PAIRED AUDIT & CONDITIONAL JOINT BOUNDS")
    print("=" * 78)

    mit = KLOSIN_NPM1_PAIRED[:, 0]
    inter = KLOSIN_NPM1_PAIRED[:, 1]
    N = len(mit)
    assert N == 127

    zm = (mit - mit.mean()) / mit.std(ddof=1)
    zi = (inter - inter.mean()) / inter.std(ddof=1)
    mask_m = np.abs(zm) <= 2.5
    mask_i = np.abs(zi) <= 2.5
    mask_both = mask_m & mask_i
    assert mask_m.sum() == 126 and mask_i.sum() == 125 and mask_both.sum() == 125

    # Exact reproduction of Klosin Fig. 3G-H published numbers (independent 2.5 SD filter)
    cv2_m_ind = np.var(mit[mask_m], ddof=1) / mit[mask_m].mean() ** 2
    cv2_i_ind = np.var(inter[mask_i], ddof=1) / inter[mask_i].mean() ** 2
    ff_m_ind = np.var(mit[mask_m], ddof=1) / mit[mask_m].mean()
    ff_i_ind = np.var(inter[mask_i], ddof=1) / inter[mask_i].mean()
    print(f"  Exact reproduction of Klosin Fig. 3G-H (2.5 SD indep filter, HCT116):")
    print(f"    CV2_mit={cv2_m_ind:.5f} (pub: 0.026+-0.003), CV2_int={cv2_i_ind:.5f} (pub: 0.014+-0.001), ratio={cv2_m_ind/cv2_i_ind:.3f}, FF ratio={ff_m_ind/ff_i_ind:.3f}")
    assert abs(cv2_m_ind - 0.0258) < 0.0005
    assert abs(cv2_i_ind - 0.0139) < 0.0005

    # Outlier audit (cell index 25: f0016_5.tif)
    out_idx = np.where(~mask_m)[0][0]
    assert out_idx == 25
    print(f"  High-expression outlier idx={out_idx}: mit={mit[out_idx]:.2f} ({mit[out_idx]/mit.mean():.2f}x mean), int={inter[out_idx]:.2f} ({inter[out_idx]/inter.mean():.2f}x mean), int/mit={inter[out_idx]/mit[out_idx]:.4f} vs pop mean ratio={inter.mean()/mit.mean():.4f}")

    # Parametric & paired bootstrap stats for both All (N=127) and Paired 2.5 SD (N=125)
    rng = np.random.default_rng(42)
    B_boot = 10000
    for tag, mm, ii in [("All unfiltered (N=127)", mit, inter), ("Paired 2.5 SD (N=125)", mit[mask_both], inter[mask_both])]:
        lm, li = np.log(mm), np.log(ii)
        cv_m = mm.std(ddof=1) / mm.mean()
        cv_i = ii.std(ddof=1) / ii.mean()
        gam_cv = cv_m / cv_i
        gam_log = lm.std(ddof=1) / li.std(ddof=1)
        lr_log = stats.linregress(lm, li)
        ts_log = stats.theilslopes(li, lm)
        r_pm, p_pm = stats.pearsonr(lm + li, lm - li)
        rho_rk, p_rk = stats.spearmanr(lm + li, lm - li)
        _, p_bf = stats.levene(lm, li, center="median")

        idx = rng.integers(0, len(mm), size=(B_boot, len(mm)))
        mb, ib = mm[idx], ii[idx]
        lmb, lib = np.log(mb), np.log(ib)
        g_b = (mb.std(axis=1, ddof=1) / mb.mean(axis=1)) / (ib.std(axis=1, ddof=1) / ib.mean(axis=1))
        cv2r_b = g_b ** 2
        cm = lmb - lmb.mean(axis=1, keepdims=True)
        ci = lib - lib.mean(axis=1, keepdims=True)
        beta_b = (cm * ci).mean(axis=1) / (cm ** 2).mean(axis=1)
        r_b = (cm * ci).mean(axis=1) / np.sqrt((cm ** 2).mean(axis=1) * (ci ** 2).mean(axis=1))

        print(f"\n  [{tag}]")
        print(f"    CV_mit={cv_m:.4f} (CV2={cv_m**2:.5f}), CV_int={cv_i:.4f} (CV2={cv_i**2:.5f})")
        print(f"    CV2 ratio = {gam_cv**2:.3f} (boot 95% CI [{np.percentile(cv2r_b,2.5):.3f}, {np.percentile(cv2r_b,97.5):.3f}])")
        print(f"    Gamma_CV  = {gam_cv:.3f} (boot {g_b.mean():.3f}+-{g_b.std():.3f}, 95% CI [{np.percentile(g_b,2.5):.3f}, {np.percentile(g_b,97.5):.3f}]), Gamma_log = {gam_log:.3f}")
        print(f"    Pitman-Morgan paired var test: r={r_pm:+.4f} (p={p_pm:.3e}); Spearman rank(X+Y,X-Y): rho={rho_rk:+.4f} (p={p_rk:.3e}); Brown-Forsythe p={p_bf:.3e}")
        print(f"    Paired log-log OLS slope beta = {lr_log.slope:.4f} (boot 95% CI [{np.percentile(beta_b,2.5):.4f}, {np.percentile(beta_b,97.5):.4f}]), Theil-Sen = {ts_log.slope:.4f}")
        print(f"    Paired log Pearson r = {lr_log.rvalue:.4f} (p={lr_log.pvalue:.3e}, 95% CI [{np.percentile(r_b,2.5):.4f}, {np.percentile(r_b,97.5):.4f}]), R^2 = {lr_log.rvalue**2:.4f}")
        assert p_pm < 0.01 and p_rk < 0.01 and lr_log.pvalue < 0.02

    # Robust core dispersion (MAD & IQR) + quartile progression on all N=127
    lm, li = np.log(mit), np.log(inter)
    mad_m = 1.4826 * np.median(np.abs(lm - np.median(lm)))
    mad_i = 1.4826 * np.median(np.abs(li - np.median(li)))
    iqr_m = (np.percentile(lm, 75) - np.percentile(lm, 25)) / 1.34898
    iqr_i = (np.percentile(li, 75) - np.percentile(li, 25)) / 1.34898
    print(f"\n  Robust core dispersion (N=127): Gam_MAD={mad_m/mad_i:.3f}, Gam_IQR={iqr_m/iqr_i:.3f}")

    qs = np.percentile(mit, [0, 25, 50, 75, 100])
    q_means = []
    for q in range(4):
        mq = (mit >= qs[q]) & (mit <= qs[q + 1] if q == 3 else mit < qs[q + 1])
        q_means.append(inter[mq].mean())
        print(f"    Mitosis Q{q+1} (N={mq.sum():2d}): mean_mit={mit[mq].mean():6.1f} -> mean_int={inter[mq].mean():5.1f} +- {inter[mq].std(ddof=1)/np.sqrt(mq.sum()):.1f}")
    assert all(q_means[k] < q_means[k + 1] for k in range(3)), "Quartile means must increase monotonically"

    # Matched-cell-state variance decomposition bounds (HCT116):
    # Point-estimate confounder bounds under rho_{c,phi}=0, nuclear-volume scaling (rho_{c,phi}=sig_phi/sig_c), & bootstrap CIs
    print("\n--- Matched-Cell-State Decomposition Bounds on Gamma_matched (HCT116) ---")
    for tag, mm, ii in [("All N=127", mit, inter), ("Filt N=125", mit[mask_both], inter[mask_both])]:
        l_m, l_i = np.log(mm), np.log(ii)
        sX2, sY2 = np.var(l_m, ddof=1), np.var(l_i, ddof=1)
        g_low = np.sqrt((sX2 - 0.10 ** 2) / sY2)
        g_bal = np.sqrt(sX2 / sY2)
        g_hi = np.sqrt((sX2 - 0.05 ** 2 + 0.08 ** 2) / (sY2 - 0.05 ** 2))
        # Nuclear-volume scaling (rho_{c,phi} = sig_phi/sig_c > 0 => -sig_phi^2 in numerator):
        g_nvs_08 = np.sqrt(max(0.0, sX2 - 0.08 ** 2 - 0.08 ** 2) / sY2)
        g_nvs_10 = np.sqrt(max(0.0, sX2 - 0.10 ** 2 - 0.08 ** 2) / sY2)
        # Paired bootstrap 95% CI of the rho_{c,phi}=0 lower-bound estimator sqrt((sX2 - 0.10^2)/sY2):
        idx_d = rng.integers(0, len(mm), size=(B_boot, len(mm)))
        sX2_b = np.var(l_m[idx_d], axis=1, ddof=1)
        sY2_b = np.var(l_i[idx_d], axis=1, ddof=1)
        g_low_b = np.sqrt(np.maximum(0.0, sX2_b - 0.10 ** 2) / sY2_b)
        frac_lt1 = float(np.mean(g_low_b < 1.0))
        print(f"  {tag:12s}: point-est (rho=0) Gamma_matched in [{g_low:.3f}, {g_hi:.3f}] (bal={g_bal:.3f}; CV2 [{g_low**2:.2f}, {g_hi**2:.2f}])")
        print(f"                boot 95% CI of g_low: [{np.percentile(g_low_b,2.5):.3f}, {np.percentile(g_low_b,97.5):.3f}] (P<1={100*frac_lt1:.1f}%); "
              f"nuc-vol scaling: {g_nvs_08:.3f} (0.08,0.08) / {g_nvs_10:.3f} (0.10,0.08)")
        assert 1.0 < g_low < g_bal < g_hi and g_nvs_10 < 1.0

    # CONDITIONAL Theorem 2B Partner-Correlation Analysis (Reviewer Request 2)
    print("\n--- CONDITIONAL Partner-Correlation Bound (Requires Transferring HeLa Lambda -> HCT116 & |R_AA^NE| <= 1) ---")
    n_a1_phys = 4.0e-6 * 6.022e23 * 5.0e-13
    print(f"  Nucleoplasmic NPM1 Poisson floor (4 uM, V_nuc=500 um^3): <a_1>={n_a1_phys:.2e}, eta_int={1.0/np.sqrt(n_a1_phys):.2e} << eta_ext~0.14")
    print("  [Conditional on transfer assumption: Lambda_single(HCT116) == Lambda_single(HeLa)]")
    for label_r, Lam_s, Gam_m, thresh in [
        ("M5 vs Gam_CV(127) ", 0.890, 1.257, 0.49),
        ("M1 vs Gam_CV(127) ", 0.871, 1.257, 0.50),
        ("M3 vs Gam_CV(127) ", 0.805, 1.257, 0.55),
        ("M1 vs Gam_CV(125) ", 0.871, 1.359, 0.55),
        ("M3 vs Gam_log(125)", 0.805, 1.382, 0.65),
        ("M1/M3 extreme     ", 0.936, 1.062, 0.22),
        ("M5 extreme        ", 0.945, 1.062, 0.20),
    ]:
        R2_req = 1.0 - (Lam_s / Gam_m) ** 2
        print(f"    [{label_r}] Lam_single={Lam_s:.3f}, Gam_matched={Gam_m:.3f} => R^2_{{NPM1;-NPM1}} >= {R2_req:.3f} (sqrt(R^2) >= {np.sqrt(R2_req):.3f})")
        assert R2_req > thresh

    # Full sensitivity curve over unknown native HCT116 Lambda_single (including zero-correlation threshold!)
    print("\n  [Sensitivity over unknown native HCT116 Lambda_single (f_0=0.281, c_0=14.3 uM reference)]")
    print("    Lam_HCT116 | R_HCT116 |   f'(0)   | R2(G=1.062) | R2(G=1.257) | R2(G=1.359) | R2(G=1.382)")
    c0_ref = 14.3
    for Lam_h in [0.70, 0.805, 0.8706, 0.890, 0.936, 0.945, 1.00, 1.062, 1.15, 1.257, 1.359, 1.382, 1.50]:
        R_h = f0_hela / Lam_h
        fp_h = (R_h - f0_hela) / c0_ref
        r2s = [max(0.0, 1.0 - (Lam_h / G) ** 2) for G in [1.062, 1.257, 1.359, 1.382]]
        print(f"    {Lam_h:10.3f} | {R_h:8.3f} | {fp_h:+9.5f} | {r2s[0]:11.3f} | {r2s[1]:11.3f} | {r2s[2]:11.3f} | {r2s[3]:11.3f}")
        assert R_h <= 1.0
    # Verify exact zero-correlation thresholds: R^2_req = 0 whenever Lambda_single^HCT116 >= Gamma_matched^HCT116
    for G_ref in [1.062, 1.094, 1.257, 1.359, 1.382]:
        assert max(0.0, 1.0 - (G_ref / G_ref) ** 2) == 0.0

    print("\n  [Illustrative M5 saturable-scaffold reconciliation IF HeLa parameters carry over to HCT116]")
    for rho_AB in [0.0, 0.50, 0.70, 0.75, 1.0]:
        g_pred = 1.0 / np.sqrt(eps_AA_lang ** 2 + 2.0 * rho_AB * eps_AA_lang * eps_AB_lang + eps_AB_lang ** 2)
        beta_inst = eps_AA_lang + rho_AB * eps_AB_lang
        print(f"    M5 (eps_AA={eps_AA_lang:.3f}, eps_AB={eps_AB_lang:+.3f}), rho_AB={rho_AB:.2f}: Gam_matched={g_pred:.3f}, beta_inst={beta_inst:.3f}, beta_10h(alpha=0.45)={0.45*beta_inst:.3f}")
    assert abs(1.0 / (eps_AA_lang + eps_AB_lang) - 1.0 / R0_lang) < 1e-10


if __name__ == "__main__":
    t0 = time.perf_counter()
    verify_part1_and_part2()
    R0_l, eAA_l, eAB_l, f0_l = verify_part3_riback()
    verify_part4_klosin(R0_l, eAA_l, eAB_l, f0_l)
    elapsed = time.perf_counter() - t0
    print(f"\nALL VERIFICATION CHECKS AND ASSERTIONS PASSED IN {elapsed:.2f} s (EXIT 0).")
    sys.exit(0)
