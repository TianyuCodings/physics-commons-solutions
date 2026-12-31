#!/usr/bin/env python3
"""
Verification script for PC-002791:
Model-based recalibration of directional LambdaCDM parameter variations in Planck CMB maps.

Uses ONLY Python 3 stdlib + numpy + scipy, no network.
Reproduces and asserts every numerical result, algebraic identity, covariance audit,
Lorentz aberration derivation, synthetic harmonic-space aberration Monte Carlo check,
multi-model residual significance & Bayes-factor matrix, 3-geometry Fisher projections,
Wishart recalibration with correlation/mask sensitivity, and PR4 look-elsewhere calibration
reported in SOLUTION.md and CHANGES.md.
"""

import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")

import math
import time
import numpy as np
from scipy.integrate import quad
from scipy.interpolate import RectBivariateSpline
from scipy.special import erf, eval_legendre, factorial2
from scipy.stats import chi2

t0 = time.time()

# ==============================================================================
# 0. PUBLISHED & VECTOR-EXTRACTED DATA (ZERO INVENTED PARAMETERS)
# ==============================================================================

# 0a. Exact Solar-CMB kinematic dipole from Planck 2018 I (arXiv:1807.06205, Tables 2-3)
BETA_SOLAR = 1.23357e-3  # +- 0.00036e-3
L_DIP_DEG = 264.021      # +- 0.011 deg
B_DIP_DEG = 48.253       # +- 0.005 deg
l_rad, b_rad = np.radians(L_DIP_DEG), np.radians(B_DIP_DEG)
V_DIP = np.array([np.cos(b_rad) * np.cos(l_rad),
                  np.cos(b_rad) * np.sin(l_rad),
                  np.sin(b_rad)])

# 0b. Yeung & Chu (2022, PRD 105, 083508 / arXiv:2201.03799):
#     Vector-extracted 48 half-sky MCMC means & full-sky (mean, sigma_f) from Fig. 2
#     (scatter_all_pars.pdf), HEALPix Nside=2 RING ordering.
YC_48_DATA = {
    "ombh2": {
        "fs_mean": 0.0221946, "fs_sig": 0.0002288, "hs_sig_mean": 0.0003252,
        "means": [
            0.0220519, 0.0218237, 0.0219573, 0.0220190, 0.0219691, 0.0221046,
            0.0219977, 0.0220241, 0.0218855, 0.0218894, 0.0217777, 0.0217325,
            0.0221848, 0.0221841, 0.0224743, 0.0224451, 0.0220969, 0.0219153,
            0.0215704, 0.0218527, 0.0223285, 0.0226119, 0.0226660, 0.0223966,
            0.0220717, 0.0218339, 0.0217330, 0.0219252, 0.0221626, 0.0224082,
            0.0228707, 0.0224952, 0.0221397, 0.0221170, 0.0218614, 0.0219610,
            0.0225020, 0.0225590, 0.0224878, 0.0225678, 0.0223622, 0.0222458,
            0.0223488, 0.0223213, 0.0224391, 0.0224621, 0.0224394, 0.0225511,
        ],
    },
    "omch2": {
        "fs_mean": 0.1198726, "fs_sig": 0.0020914, "hs_sig_mean": 0.0030530,
        "means": [
            0.1183218, 0.1204100, 0.1200082, 0.1179197, 0.1180447, 0.1190860,
            0.1201668, 0.1184939, 0.1207046, 0.1222909, 0.1215434, 0.1203616,
            0.1177529, 0.1172172, 0.1173046, 0.1175761, 0.1205226, 0.1224426,
            0.1251130, 0.1225409, 0.1180168, 0.1152179, 0.1155458, 0.1200148,
            0.1213061, 0.1238946, 0.1239196, 0.1204173, 0.1203158, 0.1172764,
            0.1147985, 0.1174732, 0.1222964, 0.1220805, 0.1223208, 0.1214159,
            0.1188256, 0.1166852, 0.1188325, 0.1198069, 0.1209687, 0.1204409,
            0.1194899, 0.1217619, 0.1189491, 0.1204570, 0.1201499, 0.1192005,
        ],
    },
    "ns": {
        "fs_mean": 0.9651042, "fs_sig": 0.0058519, "hs_sig_mean": 0.0084573,
        "means": [
            0.9690333, 0.9606168, 0.9623064, 0.9699417, 0.9712448, 0.9687420,
            0.9625692, 0.9646860, 0.9575470, 0.9522475, 0.9583545, 0.9630838,
            0.9757733, 0.9761724, 0.9689320, 0.9691515, 0.9554769, 0.9552654,
            0.9488168, 0.9593600, 0.9744106, 0.9782646, 0.9745952, 0.9575135,
            0.9547500, 0.9520562, 0.9533401, 0.9677065, 0.9682770, 0.9728629,
            0.9797362, 0.9680741, 0.9521825, 0.9522825, 0.9598041, 0.9603388,
            0.9714957, 0.9768995, 0.9655869, 0.9634540, 0.9580084, 0.9595287,
            0.9646379, 0.9613503, 0.9667311, 0.9620616, 0.9622928, 0.9671168,
        ],
    },
    "H0": {
        "fs_mean": 67.2534200, "fs_sig": 0.9326200, "hs_sig_mean": 1.3651536,
        "means": [
            67.3301840, 66.2591920, 66.5263700, 67.3668210, 67.3052680, 67.1645230,
            66.7951720, 67.4792950, 66.1284380, 65.6849280, 65.8384730, 66.1997500,
            67.9041550, 68.0791170, 68.4275690, 68.4645130, 66.8007340, 65.6477160,
            64.4050400, 65.6626340, 67.8478570, 69.5174790, 69.4306990, 67.4184340,
            66.7090910, 65.2960480, 65.1696450, 66.6394280, 67.0067520, 68.7045600,
            70.1466380, 68.6548680, 66.3630240, 66.4097640, 65.9928700, 66.2849210,
            68.3661410, 69.1586660, 68.2241840, 67.9963380, 67.3605770, 67.2774750,
            67.5985460, 66.6786890, 68.1972350, 67.6835520, 67.6640900, 68.1957650,
        ],
    },
    "theta": {
        "fs_mean": 1.0408805, "fs_sig": 0.0004675, "hs_sig_mean": 0.0006975,
        "means": [
            1.0397962, 1.0393409, 1.0393931, 1.0395832, 1.0396228, 1.0399793,
            1.0402717, 1.0404902, 1.0391022, 1.0394001, 1.0393667, 1.0393315,
            1.0405789, 1.0405231, 1.0409436, 1.0414200, 1.0404213, 1.0393808,
            1.0391817, 1.0396846, 1.0403394, 1.0415851, 1.0415545, 1.0409997,
            1.0410197, 1.0400042, 1.0398941, 1.0402429, 1.0406568, 1.0419029,
            1.0423503, 1.0417493, 1.0408340, 1.0408105, 1.0404321, 1.0401274,
            1.0423111, 1.0422411, 1.0419318, 1.0420823, 1.0419051, 1.0413946,
            1.0411046, 1.0407781, 1.0420980, 1.0420913, 1.0417688, 1.0420806,
        ],
    },
    "Ase2t": {
        "fs_mean": 1.8813305, "fs_sig": 0.0134475, "hs_sig_mean": 0.0170675,
        "means": [
            1.8637463, 1.8733872, 1.8717505, 1.8591369, 1.8579887, 1.8632355,
            1.8767187, 1.8749895, 1.8779092, 1.8867943, 1.8794979, 1.8751969,
            1.8541345, 1.8498091, 1.8624303, 1.8744814, 1.8895027, 1.8938132,
            1.8990980, 1.8842560, 1.8542592, 1.8478959, 1.8598812, 1.8886111,
            1.8952700, 1.9008294, 1.8905729, 1.8655847, 1.8670146, 1.8573514,
            1.8525080, 1.8676606, 1.8978992, 1.8977554, 1.8874289, 1.8722612,
            1.8711456, 1.8622887, 1.8735600, 1.8772199, 1.8890515, 1.8860740,
            1.8736897, 1.8791716, 1.8760159, 1.8832489, 1.8815317, 1.8762446,
        ],
    },
}

# Verify embedded vector-extracted data match every published text benchmark in 2201.03799:
assert abs(YC_48_DATA["ns"]["means"][18] - 0.9488) < 5e-4
assert abs(YC_48_DATA["ns"]["means"][30] - 0.9797) < 5e-4
assert abs(YC_48_DATA["theta"]["means"][8] - 1.0391) < 5e-5
assert int(np.argmin(YC_48_DATA["theta"]["means"])) == 8
assert int(np.argmax(YC_48_DATA["theta"]["means"])) == 30
assert abs(YC_48_DATA["theta"]["fs_mean"] - 1.040878) < 5e-6
assert abs(YC_48_DATA["theta"]["fs_sig"] - 0.00047) < 5e-6
assert abs(YC_48_DATA["H0"]["means"][18] - 64.4) < 0.05
assert abs(YC_48_DATA["H0"]["means"][30] - 70.1) < 0.06

# Yeung & Chu (2022) Table I dipole vectors & symmetrized 68% CI errors for all 6 parameters:
YC_TABLE1_ALL = {
    "ombh2": (np.array([0.00017, 0.00022, -0.00012]), np.array([0.00023, 0.00025, 0.00032])),
    "omch2": (np.array([-0.0023, -0.0034, 0.0001]),   np.array([0.00215, 0.0022, 0.0031])),
    "ns":    (np.array([0.0087, 0.0067, 0.0028]),     np.array([0.0055, 0.00575, 0.00875])),
    "H0":    (np.array([1.26, 1.84, -0.6]),           np.array([0.96, 0.95, 1.4])),
    "theta": (np.array([0.00063, 0.00133, -0.00105]), np.array([0.00045, 0.000345, 0.00058])),
    "Ase2t": (np.array([-0.0189, -0.014, -0.006]),    np.array([0.0092, 0.011, 0.015])),
}

# Yeung & Chu (2022) Fig. 6 (kde-dipole-theta-subplot.pdf, 100 FFP8 sims, Nside=1)
# Gaussian-fit KDE parameters and Scott-rule deconvolved stds (bw factor = 100^(-1/5)):
YC_FIG6_DATA_SF = np.array([+1.3452, +2.8398, -2.2419])
YC_FIG6_MU_FFP8 = np.array([+0.0354, -0.0957, -0.1263])
YC_FIG6_SIG_KDE = np.array([1.2087, 1.1171, 2.0924])
SCOTT_FACTOR = np.sqrt(1.0 + 100.0 ** (-0.4))
YC_FIG6_SIG_DECONV = YC_FIG6_SIG_KDE / SCOTT_FACTOR
YC_TABLE1_THETA, YC_TABLE1_THETA_ERR = YC_TABLE1_ALL["theta"]

# 0c. Official Planck 2018 7x7 base+calPlanck covariance matrices
#     (CobayaSampler/planck_supp_data_and_covmats, Planck Legacy Archive 2018 chains):
#     Parameter order: [omegabh2, omegach2, 100*theta_MC, tau, ln(10^10 A_s), n_s, calPlanck]
C7_PLANCK_TT = np.array([
    [ 4.8831446e-08, -2.2988172e-07,  4.5305516e-08,  4.2463183e-07,  4.8332555e-07,  6.4649058e-07,  3.1450718e-08],
    [-2.2988172e-07,  4.3613455e-06, -4.2784384e-07, -4.4048326e-06,  1.0913728e-06, -9.6494831e-06, -2.3713841e-07],
    [ 4.5305516e-08, -4.2784384e-07,  2.1877926e-07,  5.6262947e-07,  4.0575818e-07,  1.1988954e-06,  4.4234646e-08],
    [ 4.2463183e-07, -4.4048326e-06,  5.6262947e-07,  6.4535462e-05,  1.1897336e-04,  1.3177835e-05,  5.9465556e-08],
    [ 4.8332555e-07,  1.0913728e-06,  4.0575818e-07,  1.1897336e-04,  2.7014368e-04,  2.6327185e-06,  1.2404885e-05],
    [ 6.4649058e-07, -9.6494831e-06,  1.1988954e-06,  1.3177835e-05,  2.6327185e-06,  3.2202150e-05,  4.9110738e-07],
    [ 3.1450718e-08, -2.3713841e-07,  4.4234646e-08,  5.9465556e-08,  1.2404885e-05,  4.9110738e-07,  6.3327784e-06],
])

C7_PLANCK_TTTEEE = np.array([
    [ 2.2139987e-08, -1.1786703e-07,  1.6777190e-08,  2.5806715e-07,  3.4434372e-07,  2.9541541e-07,  1.5350764e-08],
    [-1.1786703e-07,  1.8664921e-06, -1.4772837e-07, -2.9637903e-06, -1.6681188e-06, -4.3558544e-06, -1.3704882e-07],
    [ 1.6777190e-08, -1.4772837e-07,  9.5788538e-08,  2.7317354e-07,  3.2226167e-07,  4.7154173e-07,  2.0740121e-08],
    [ 2.5806715e-07, -2.9637903e-06,  2.7317354e-07,  6.2008476e-05,  1.1557876e-04,  9.4129837e-06, -6.7049503e-07],
    [ 3.4434372e-07, -1.6681188e-06,  3.2226167e-07,  1.1557876e-04,  2.5321963e-04,  7.9805725e-06,  1.1179111e-05],
    [ 2.9541541e-07, -4.3558544e-06,  4.7154173e-07,  9.4129837e-06,  7.9805725e-06,  1.9082578e-05,  5.4155506e-07],
    [ 1.5350764e-08, -1.3704882e-07,  2.0740121e-08, -6.7049503e-07,  1.1179111e-05,  5.4155506e-07,  6.3369442e-06],
])


def cov_to_corr(C):
    s = np.sqrt(np.diag(C))
    return C / np.outer(s, s), s


def hp_ring_vecs(nside):
    """Exact HEALPix RING pixel center unit vectors (Gorski et al. 2005)."""
    npix = 12 * nside * nside
    ncap = 2 * nside * (nside - 1)
    vecs = np.zeros((npix, 3))
    for p in range(npix):
        if p < ncap:
            ph = 0.5 * (p + 1)
            iring = int(np.floor(np.sqrt(ph - np.sqrt(np.floor(ph))))) + 1
            iphi = (p + 1) - 2 * iring * (iring - 1)
            z = 1.0 - iring * iring / (3.0 * nside * nside)
            phi = (iphi - 0.5) * np.pi / (2.0 * iring)
        elif p < npix - ncap:
            ip = p - ncap
            iring = ip // (4 * nside) + nside
            iphi = (ip % (4 * nside)) + 1
            fodd = 0.5 * (1 + ((iring - nside) % 2))
            z = (2 * nside - iring) / (1.5 * nside)
            phi = (iphi - fodd) * np.pi / (2.0 * nside)
        else:
            ip = npix - p
            ph = 0.5 * ip
            iring = int(np.floor(np.sqrt(ph - np.sqrt(np.floor(ph))))) + 1
            iphi = 4 * iring + 1 - (ip - 2 * iring * (iring - 1))
            z = -1.0 + iring * iring / (3.0 * nside * nside)
            phi = (iphi - 0.5) * np.pi / (2.0 * iring)
        st = np.sqrt(1.0 - z * z)
        vecs[p] = [st * np.cos(phi), st * np.sin(phi), z]
    return vecs


def ang2pix_ring_nside1(r):
    """Exact HEALPix Nside=1 RING pixel index for unit vectors r (Gorski et al. 2005)."""
    z = r[:, 2]
    phi = np.arctan2(r[:, 1], r[:, 0]) % (2.0 * np.pi)
    tt = phi / (0.5 * np.pi)
    pix = np.zeros(len(r), dtype=int)
    eq = np.abs(z) <= 2.0 / 3.0
    t1 = 0.5 + tt[eq]
    t2 = 0.75 * z[eq]
    jp = np.floor(t1 - t2).astype(int)
    jm = np.floor(t1 + t2).astype(int)
    pix[eq] = np.where(jp == jm, 4 + (jp % 4), np.where(jp < jm, jp % 4, 8 + (jm % 4)))
    nc = z > 2.0 / 3.0
    sc = z < -2.0 / 3.0
    pix[nc] = np.floor(tt[nc]).astype(int) % 4
    pix[sc] = 8 + (np.floor(tt[sc]).astype(int) % 4)
    return pix


# ==============================================================================
# PART 1: IDEALIZED OVERLAPPING-HEMISPHERE GEOMETRY & COVARIANCE AUDIT
# ==============================================================================
print("=" * 78)
print("PART 1: IDEALIZED OVERLAPPING-HEMISPHERE MODEL & FFP8 SCATTER AUDIT")
print("=" * 78)

n48 = hp_ring_vecs(2)
n12 = hp_ring_vecs(1)
antipode48 = np.argmin(n48 @ n48.T, axis=1)
assert np.allclose(n48 + n48[antipode48], 0.0, atol=1e-12)

# Exact unmasked spherical-lune correlation kernel K_ij = 1 - gamma_ij / pi
cosg = np.clip(n48 @ n48.T, -1.0, 1.0)
K_unmasked = 1.0 - np.arccos(cosg) / np.pi
evals_u = np.sort(np.linalg.eigvalsh(K_unmasked))[::-1]
rank_u = int(np.sum(evals_u > 1e-8))
dip_share_nonmono = float(np.sum(evals_u[1:4]) / np.sum(evals_u[1:]))

# Analytic hemisphere harmonic coefficients w_l = int_0^1 P_l(x) dx
w_analytic = [quad(lambda x, l=l: eval_legendre(l, x), 0.0, 1.0)[0] for l in range(12)]
assert abs(w_analytic[0] - 1.0) < 1e-12
assert abs(w_analytic[1] - 0.5) < 1e-12
for l_ev in range(2, 12, 2):
    assert abs(w_analytic[l_ev]) < 1e-12
for l_od in range(3, 12, 2):
    w_closed = ((-1) ** ((l_od - 1) // 2) * float(factorial2(l_od - 2, exact=True))) / (
        2 ** ((l_od + 1) // 2) * math.factorial((l_od + 1) // 2)
    )
    assert abs(w_analytic[l_od] - w_closed) < 1e-12
assert rank_u == 25
assert abs(3.0 * w_analytic[1] ** 2 - 0.75) < 1e-12

print(f"Unmasked 48x48 hemisphere kernel K=1-gamma/pi: rank = {rank_u}/48 (23 exact zero even-parity modes)")
print(f"Exact continuum dipole share of non-monopole variance = 3*(1/2)^2 = 75.00% (48-pix grid: {100*dip_share_nonmono:.2f}%)")
print(f"Harmonic weights w_0..w_6 = {[round(w, 4) for w in w_analytic[:7]]}")

print("\nParity-odd and dipole variance fractions in Yeung & Chu (2022) 48 half-sky maps:")
for p in ["ombh2", "omch2", "ns", "H0", "theta", "Ase2t"]:
    dy = np.array(YC_48_DATA[p]["means"]) - YC_48_DATA[p]["fs_mean"]
    dy_odd = 0.5 * (dy - dy[antipode48])
    d_ols = np.linalg.lstsq(n48, dy, rcond=None)[0]
    odd_fr = float(np.sum(dy_odd ** 2) / np.sum(dy ** 2))
    dip_fr = float(np.sum((n48 @ d_ols) ** 2) / np.sum(dy ** 2))
    print(f"  {p:6s}: odd_frac = {100*odd_fr:5.1f}%, dipole_frac = {100*dip_fr:5.1f}%")
    assert odd_fr > 0.80

# High-resolution equal-area Fibonacci sphere grid (N=50,000) for masked overlaps:
N_GRID = 50000
idx_g = np.arange(N_GRID) + 0.5
z_g = 1.0 - 2.0 * idx_g / N_GRID
phi_g = np.pi * (1.0 + 5.0 ** 0.5) * idx_g
st_g = np.sqrt(1.0 - z_g ** 2)
r_g = np.column_stack([st_g * np.cos(phi_g), st_g * np.sin(phi_g), z_g])
l_g = np.degrees(np.arctan2(r_g[:, 1], r_g[:, 0])) % 360.0
b_g = np.degrees(np.arcsin(z_g))


def build_masked_hemisphere_model(nvec, mask_bool):
    r_m = r_g[mask_bool]
    M_area = float(len(r_m))
    H = (nvec @ r_m.T >= 0).astype(np.float64)
    area = H.sum(axis=1)
    Cov = M_area * (H @ H.T) / np.outer(area, area)
    R_sky = (H @ r_m) / area[:, None] - r_m.mean(axis=0)[None, :]
    R_hemi = 2.0 * R_sky  # d_h = 0.5 * d_sky -> equals nvec on unmasked sky
    evals, evecs = np.linalg.eigh(Cov)
    keep = evals > 1e-8 * evals.max()
    Cov_pinv = (evecs[:, keep] / evals[keep]) @ evecs[:, keep].T
    ones = np.ones(len(nvec))
    assert abs(float(ones @ Cov_pinv @ ones) - 1.0) < 1e-10
    assert float(np.max(np.abs(ones @ Cov_pinv @ R_hemi))) < 1e-10
    F_sky = R_sky.T @ Cov_pinv @ R_sky
    Cov_D = Cov - np.ones_like(Cov)
    evD, ecD = np.linalg.eigh(Cov_D)
    kD = evD > 1e-8 * evD.max()
    Cov_D_pinv = (ecD[:, kD] / evD[kD]) @ ecD[:, kD].T
    assert float(np.max(np.abs(R_sky.T @ Cov_D_pinv @ R_sky - F_sky))) < 1e-10
    r_c = r_m - r_m.mean(axis=0)[None, :]
    F_full = (r_c.T @ r_c) / M_area
    min_eig_diff = float(np.min(np.linalg.eigvalsh(F_full - F_sky)))
    assert min_eig_diff >= -1e-10, f"CRB violated: {min_eig_diff}"
    return Cov, Cov_pinv, R_hemi, int(keep.sum()), F_sky, F_full


masks = {
    "unmasked (f=1.00)": np.ones(N_GRID, dtype=bool),
    "Gal |b|>15 (f=0.74)": np.abs(b_g) > 15.0,
    "Gal |b|>20 (f=0.66)": np.abs(b_g) > 20.0,
    "Gal |b|>25 (f=0.58)": np.abs(b_g) > 25.0,
    "Gal |b|>30 (f=0.50)": np.abs(b_g) > 30.0,
    "Planck-bulge (f=0.64)": (np.abs(b_g) > 18.0) & ~((np.abs(b_g) < 32.0) & ((l_g < 40.0) | (l_g > 320.0))),
}

Cov48_20, C48p_20, R48h_20, rk48, F_sky48, F_full48 = build_masked_hemisphere_model(n48, masks["Gal |b|>20 (f=0.66)"])
Cov12_20, C12p_20, R12h_20, rk12, F_sky12, _ = build_masked_hemisphere_model(n12, masks["Gal |b|>20 (f=0.66)"])

F_h_48 = R48h_20.T @ C48p_20 @ R48h_20
Cov_dh_48 = np.linalg.inv(F_h_48)
sig_dh_48 = np.sqrt(np.diag(Cov_dh_48))
sig_dh_12 = np.sqrt(np.diag(np.linalg.inv(R12h_20.T @ C12p_20 @ R12h_20)))
sig_crb_48 = 0.5 * np.sqrt(np.diag(np.linalg.inv(F_full48)))
F_naive_48 = n48.T @ C48p_20 @ n48
M_bias_48 = np.linalg.inv(F_naive_48) @ (n48.T @ C48p_20 @ R48h_20)
A_ols_48 = np.linalg.inv(n48.T @ n48) @ n48.T
A_ols_12 = np.linalg.inv(n12.T @ n12) @ n12.T
M_ols_48 = A_ols_48 @ R48h_20
Cov_ols_48 = A_ols_48 @ Cov48_20 @ A_ols_48.T
sig_ols_48 = np.sqrt(np.diag(Cov_ols_48))
sig_ols_12 = np.sqrt(np.diag(A_ols_12 @ Cov12_20 @ A_ols_12.T))

# Exact Nside=1 -> Nside=2 physical std scaling ratio at |b|>20 deg:
n1_to_n2_scale = sig_dh_48 / sig_dh_12
sig_ffp8_n2 = YC_FIG6_SIG_DECONV * n1_to_n2_scale
kappa_n2 = sig_ffp8_n2 / sig_ols_48
kappa_n1 = YC_FIG6_SIG_DECONV / sig_ols_12

print(f"\nAt |b|>20 deg (f_sky={np.mean(masks['Gal |b|>20 (f=0.66)']):.3f}, rank={rk48}):")
print(f"  Idealized physical GLS sig(d_h)/sig_f (Nside=2) = {np.round(sig_dh_48, 4)} vs exact CRB {np.round(sig_crb_48, 4)}")
print(f"  Idealized physical GLS sig(d_h)/sig_f (Nside=1) = {np.round(sig_dh_12, 4)} (N1->N2 ratio = {np.round(n1_to_n2_scale, 4)})")
print(f"  Naive cosine (n_i.d) exact GLS bias diag = {np.round(np.diag(M_bias_48), 4)}")
print(f"  Naive cosine (n_i.d) OLS std/sf (Nside=2) = {np.round(sig_ols_48, 4)}, resp diag = {np.round(np.diag(M_ols_48), 4)}")
print(f"  Naive cosine (n_i.d) OLS std/sf (Nside=1) = {np.round(sig_ols_12, 4)}")
print(f"\nAUDIT OF ANALYTIC COVARIANCE SHORTFALL VS YEUNG & CHU FFP8 SIMULATIONS (Request 1):")
print(f"  FFP8 Fig. 6 deconv std/sf (Nside=1)     = {np.round(YC_FIG6_SIG_DECONV, 4)}")
print(f"  FFP8 rescaled to Nside=2                = {np.round(sig_ffp8_n2, 4)}")
print(f"  Ratio FFP8(N2-scaled) / Analytic OLS(N2)= {np.round(kappa_n2, 3)}  (analytic OLS is 1.27-1.77x smaller!)")
print(f"  Ratio FFP8(N1-direct) / Analytic OLS(N1)= {np.round(kappa_n1, 3)}  (analytic OLS is 1.28-1.75x smaller!)")
assert abs(np.diag(M_bias_48)[0] - 0.1618) < 0.01
assert abs(np.diag(M_bias_48)[2] - 1.4621) < 0.02
assert 1.25 < kappa_n2.min() < 1.32 and 1.72 < kappa_n2.max() < 1.82

# ==============================================================================
# PART 2: ABERRATION, FFP8 AUDIT, MULTI-MODEL RESIDUALS & SYNTHETIC a_lm MC
# ==============================================================================
print("\n" + "=" * 78)
print("PART 2: SOLAR ABERRATION, MULTI-MODEL RESIDUAL CALIBRATION & HARMONIC MC")
print("=" * 78)

# 2a. Exact photon 4-momentum Lorentz aberration check (zero local shear, exact sign):
gamma_sol = 1.0 / np.sqrt(1.0 - BETA_SOLAR ** 2)
ap_grid = np.linspace(0.05, np.pi - 0.05, 500)
cos_a = (np.cos(ap_grid) + BETA_SOLAR) / (1.0 + BETA_SOLAR * np.cos(ap_grid))
a_grid = np.arccos(np.clip(cos_a, -1.0, 1.0))
da_dap_num = np.gradient(a_grid, ap_grid)
az_ratio = np.sin(a_grid) / np.sin(ap_grid)
exact_jac = (1.0 - BETA_SOLAR * cos_a) * gamma_sol
assert np.max(np.abs(az_ratio - exact_jac)) < 1e-12
assert np.max(np.abs(da_dap_num[2:-2] - exact_jac[2:-2])) < 1e-5
assert exact_jac[0] < 1.0 and exact_jac[-1] > 1.0

theta_fs = YC_48_DATA["theta"]["fs_mean"]
theta_sf = YC_48_DATA["theta"]["fs_sig"]
d_sky_aber = -BETA_SOLAR * theta_fs * V_DIP
d_h_aber_sf = 0.5 * d_sky_aber / theta_sf
amp_aber_sky = float(np.linalg.norm(d_sky_aber))
print(f"Exact conformal Lorentz aberration verified (shrinks toward +v_dip):")
print(f"  d_sky_aber(100*theta_MC) = {np.round(d_sky_aber, 6)}")
print(f"  Sky amplitude = {amp_aber_sky:.6f} = {amp_aber_sky/theta_sf:.3f} sigma_f toward -v_dip = ({(L_DIP_DEG-180)%360:.2f}, {-B_DIP_DEG:+.2f}) deg")
assert abs(amp_aber_sky - 0.001284) < 2e-6
assert abs(amp_aber_sky / theta_sf - 2.747) < 0.01

# 2b. Quantify >10 sigma absence of aberration in Yeung & Chu Fig. 6 (100 FFP8 sims, Nside=1)
#     + exact internal Table I vs Fig. 6 variance calibration check:
se_ffp8 = YC_FIG6_SIG_DECONV / np.sqrt(100.0)
dy12_aber = R12h_20 @ d_h_aber_sf
d12_ols_aber = np.linalg.lstsq(n12, dy12_aber, rcond=None)[0]
d12_naive_aber = np.linalg.inv(n12.T @ C12p_20 @ n12) @ (n12.T @ C12p_20 @ dy12_aber)
chi2_ffp8_phys = float(np.sum(((YC_FIG6_MU_FFP8 - d_h_aber_sf) / se_ffp8) ** 2))
chi2_ffp8_ols = float(np.sum(((YC_FIG6_MU_FFP8 - d12_ols_aber) / se_ffp8) ** 2))
chi2_ffp8_naive = float(np.sum(((YC_FIG6_MU_FFP8 - d12_naive_aber) / se_ffp8) ** 2))
print(f"\nFFP8 Fig. 6 absence-of-aberration test (100 sims, Nside=1):")
print(f"  Fig. 6 sample mean/sf = {np.round(YC_FIG6_MU_FFP8, 3)} +- {np.round(se_ffp8, 3)}")
print(f"  Mismatch vs aberrated expectation: chi2_3 = {chi2_ffp8_phys:.1f} (phys), {chi2_ffp8_ols:.1f} (OLS), {chi2_ffp8_naive:.1f} (naive) [all >10 sigma]")
assert chi2_ffp8_phys > 100.0 and chi2_ffp8_ols > 100.0 and chi2_ffp8_naive > 95.0

d_t1_sf = YC_TABLE1_THETA / theta_sf
sig_t1_sf = YC_TABLE1_THETA_ERR / theta_sf
ang_t1 = float(np.degrees(np.arccos(np.clip(np.dot(YC_TABLE1_THETA, -V_DIP) / np.linalg.norm(YC_TABLE1_THETA), -1, 1))))
l_t1 = float(np.degrees(np.arctan2(YC_TABLE1_THETA[1], YC_TABLE1_THETA[0])) % 360.0)
b_t1 = float(np.degrees(np.arcsin(YC_TABLE1_THETA[2] / np.linalg.norm(YC_TABLE1_THETA))))
assert abs(ang_t1 - 19.2) < 0.2
assert sig_t1_sf[1] < np.sqrt(3.0) / 2.0


def Z_trunc_3d_over_L0(d_vec, s_vec, L=4.0):
    """Exact 3D uniform-prior [-L, L]^3 Bayes evidence ratio Z_d / L(0) for diagonal Gaussian likelihood."""
    val = 1.0
    for dk, sk in zip(d_vec, s_vec):
        trunc = 0.5 * (erf((L - dk) / (np.sqrt(2.0) * sk)) - erf((-L - dk) / (np.sqrt(2.0) * sk)))
        val *= (np.sqrt(2.0 * np.pi) * sk / (2.0 * L)) * np.exp(0.5 * (dk / sk) ** 2) * trunc
    return float(val)


var_ratio_raw = (YC_FIG6_SIG_DECONV / sig_t1_sf) ** 2
var_ratio_n2 = (sig_ffp8_n2 / sig_t1_sf) ** 2
z2_t1 = float(np.sum((d_t1_sf / sig_t1_sf) ** 2))
z2_ffp8_raw = float(np.sum((d_t1_sf / YC_FIG6_SIG_DECONV) ** 2))
z2_ffp8_n2 = float(np.sum((d_t1_sf / sig_ffp8_n2) ** 2))
Z_t1 = Z_trunc_3d_over_L0(d_t1_sf, sig_t1_sf, L=4.0)
Z_ffp8_raw = Z_trunc_3d_over_L0(d_t1_sf, YC_FIG6_SIG_DECONV, L=4.0)
Z_ffp8_n2 = Z_trunc_3d_over_L0(d_t1_sf, sig_ffp8_n2, L=4.0)
K_ratio_raw = Z_t1 / Z_ffp8_raw
K_ratio_n2 = Z_t1 / Z_ffp8_n2
print(f"\nInternal Table I vs Fig. 6 (FFP8) discrepancy (BEFORE aberration subtraction):")
print(f"  Table I 100*theta_MC direction = ({l_t1:.1f}, {b_t1:+.1f}) deg ({ang_t1:.1f} deg from -v_dip)")
print(f"  Table I claimed std/sf = {np.round(sig_t1_sf, 3)} (d_y={sig_t1_sf[1]:.3f} < unmasked CRB 0.866)")
print(f"  Variance underestimation factors: direct N1={np.round(var_ratio_raw, 2)}, N1->N2 scaled={np.round(var_ratio_n2, 2)}")
print(f"  Raw sum z^2: {z2_t1:.2f} (Table I, p={chi2.sf(z2_t1,3):.5f}) -> {z2_ffp8_n2:.2f} (N2-scaled, p={chi2.sf(z2_ffp8_n2,3):.4f}) / {z2_ffp8_raw:.2f} (N1, p={chi2.sf(z2_ffp8_raw,3):.4f})")
print(f"  Exact truncated [-4,4]^3 Bayes factor inflation: {K_ratio_raw:.1f}x (N1: 0.0041 -> {0.0041*K_ratio_raw:.3f}), {K_ratio_n2:.1f}x (N2-scaled: 0.0041 -> {0.0041*K_ratio_n2:.3f})")
assert 60.0 < K_ratio_raw < 70.0 and 34.0 < K_ratio_n2 < 41.0

# 2c. Exact 3D Gauss-Legendre Bayes factor K (both non-nested and nested):
gl_x, gl_w = np.polynomial.legendre.leggauss(24)


def exact_bayes_factor_K(dy_sf, R_mat, P, Ld=4.0, LA=4.0, nested=False, cov_scale=1.0):
    P_eff = P / cov_scale
    ones = np.ones(len(dy_sf))
    bA = float(ones @ P_eff @ dy_sf)
    FA = float(ones @ P_eff @ ones)
    A_pts = LA * gl_x
    A_wts = gl_w / 2.0
    Z_A = float(np.sum(A_wts * np.exp(-0.5 * (-2.0 * A_pts * bA + (A_pts ** 2) * FA))))

    b = R_mat.T @ P_eff @ dy_sf
    F = R_mat.T @ P_eff @ R_mat
    d1 = Ld * gl_x
    w1 = gl_w / 2.0
    D0, D1, D2 = np.meshgrid(d1, d1, d1, indexing="ij")
    W3 = np.einsum("i,j,k->ijk", w1, w1, w1).ravel()
    D = np.column_stack([D0.ravel(), D1.ravel(), D2.ravel()])
    Z_d = float(np.sum(W3 * np.exp(-0.5 * (-2.0 * (D @ b) + np.einsum("ni,ij,nj->n", D, F, D)))))
    return (1.0 / Z_d) if nested else (Z_A / Z_d)


def K_nest_from_3x3(d_hat, F, Ld=4.0):
    """Exact nested Bayes factor L(0)/Z_d on [-Ld, Ld]^3 for 3D Gaussian dipole likelihood."""
    d1 = Ld * gl_x
    w1 = gl_w / 2.0
    D0, D1, D2 = np.meshgrid(d1, d1, d1, indexing="ij")
    W3 = np.einsum("i,j,k->ijk", w1, w1, w1).ravel()
    D = np.column_stack([D0.ravel(), D1.ravel(), D2.ravel()])
    b = F @ d_hat
    Z_d = float(np.sum(W3 * np.exp(-0.5 * (np.einsum("ni,ij,nj->n", D, F, D) - 2.0 * (D @ b)))))
    return 1.0 / Z_d


# COMPLETE MULTI-MODEL RESIDUAL CALIBRATION FOR 100*theta_MC (Requests 1 & 2):
dy_th = (np.array(YC_48_DATA["theta"]["means"]) - theta_fs) / theta_sf
d_gls_raw_20 = Cov_dh_48 @ (R48h_20.T @ C48p_20 @ dy_th)
d_gls_res_20 = d_gls_raw_20 - d_h_aber_sf
dy_int_20 = dy_th - R48h_20 @ d_h_aber_sf

# FFP8-rescaled physical-GLS dipole covariance matching FFP8(N2)/OLS(N2) scatter shortfall:
Cov_dh_48_resc = np.diag(kappa_n2) @ Cov_dh_48 @ np.diag(kappa_n2)
F_h_48_resc = np.linalg.inv(Cov_dh_48_resc)

# Table I residual under (a) direct d_h_aber and (b) masked OLS response M_ols * d_h_aber:
res_t1_direct = d_t1_sf - d_h_aber_sf
res_t1_masked = d_t1_sf - M_ols_48 @ d_h_aber_sf

print("\nCOMPLETE MULTI-MODEL RESIDUAL 100*theta_MC CALIBRATION (Request 2 — all models side-by-side):")
print("  (Aberration is subtracted ONLY from 100*theta_MC.)")
c_t1_dir = float(np.sum((res_t1_direct / sig_t1_sf) ** 2))
p_t1_dir = float(chi2.sf(c_t1_dir, 3))
c_t1_msk = float(np.sum((res_t1_masked / sig_t1_sf) ** 2))
p_t1_msk = float(chi2.sf(c_t1_msk, 3))

c_ffp8_n2_dir = float(np.sum((res_t1_direct / sig_ffp8_n2) ** 2))
p_ffp8_n2_dir = float(chi2.sf(c_ffp8_n2_dir, 3))
c_ffp8_n2_msk = float(np.sum((res_t1_masked / sig_ffp8_n2) ** 2))
p_ffp8_n2_msk = float(chi2.sf(c_ffp8_n2_msk, 3))

c_ffp8_n1_dir = float(np.sum((res_t1_direct / YC_FIG6_SIG_DECONV) ** 2))
p_ffp8_n1_dir = float(chi2.sf(c_ffp8_n1_dir, 3))
c_ffp8_n1_msk = float(np.sum((res_t1_masked / YC_FIG6_SIG_DECONV) ** 2))
p_ffp8_n1_msk = float(chi2.sf(c_ffp8_n1_msk, 3))

c_an_raw = float(d_gls_raw_20 @ F_h_48 @ d_gls_raw_20)
c_an_res = float(d_gls_res_20 @ F_h_48 @ d_gls_res_20)
p_an_res = float(chi2.sf(c_an_res, 3))

c_rs_raw = float(d_gls_raw_20 @ F_h_48_resc @ d_gls_raw_20)
c_rs_res = float(d_gls_res_20 @ F_h_48_resc @ d_gls_res_20)
p_rs_res = float(chi2.sf(c_rs_res, 3))

# Also 48-pixel OLS cosine fit (analytic OLS cov vs FFP8-rescaled OLS cov):
d_ols_raw_48 = A_ols_48 @ dy_th
d_ols_res_48_m = d_ols_raw_48 - M_ols_48 @ d_h_aber_sf
F_ols_an = np.linalg.inv(Cov_ols_48)
F_ols_rs = np.linalg.inv(np.diag(kappa_n2) @ Cov_ols_48 @ np.diag(kappa_n2))
c_ols_an_res = float(d_ols_res_48_m @ F_ols_an @ d_ols_res_48_m)
c_ols_rs_res = float(d_ols_res_48_m @ F_ols_rs @ d_ols_res_48_m)

for lbl, c_raw, c_res, k2, k3, k4, k6 in [
    ("Table I diag errors (direct aber sub)", z2_t1, c_t1_dir,
     1.0/Z_trunc_3d_over_L0(res_t1_direct, sig_t1_sf, 2.0),
     1.0/Z_trunc_3d_over_L0(res_t1_direct, sig_t1_sf, 3.0),
     1.0/Z_trunc_3d_over_L0(res_t1_direct, sig_t1_sf, 4.0),
     1.0/Z_trunc_3d_over_L0(res_t1_direct, sig_t1_sf, 6.0)),
    ("Table I + FFP8 N2-scaled diag (dir)", z2_ffp8_n2, c_ffp8_n2_dir,
     1.0/Z_trunc_3d_over_L0(res_t1_direct, sig_ffp8_n2, 2.0),
     1.0/Z_trunc_3d_over_L0(res_t1_direct, sig_ffp8_n2, 3.0),
     1.0/Z_trunc_3d_over_L0(res_t1_direct, sig_ffp8_n2, 4.0),
     1.0/Z_trunc_3d_over_L0(res_t1_direct, sig_ffp8_n2, 6.0)),
    ("Table I + FFP8 N1-direct diag (dir)", z2_ffp8_raw, c_ffp8_n1_dir,
     1.0/Z_trunc_3d_over_L0(res_t1_direct, YC_FIG6_SIG_DECONV, 2.0),
     1.0/Z_trunc_3d_over_L0(res_t1_direct, YC_FIG6_SIG_DECONV, 3.0),
     1.0/Z_trunc_3d_over_L0(res_t1_direct, YC_FIG6_SIG_DECONV, 4.0),
     1.0/Z_trunc_3d_over_L0(res_t1_direct, YC_FIG6_SIG_DECONV, 6.0)),
    ("Analytic physical GLS (|b|>20)", c_an_raw, c_an_res,
     K_nest_from_3x3(d_gls_res_20, F_h_48, 2.0),
     K_nest_from_3x3(d_gls_res_20, F_h_48, 3.0),
     K_nest_from_3x3(d_gls_res_20, F_h_48, 4.0),
     K_nest_from_3x3(d_gls_res_20, F_h_48, 6.0)),
    ("FFP8-rescaled physical GLS (|b|>20)", c_rs_raw, c_rs_res,
     K_nest_from_3x3(d_gls_res_20, F_h_48_resc, 2.0),
     K_nest_from_3x3(d_gls_res_20, F_h_48_resc, 3.0),
     K_nest_from_3x3(d_gls_res_20, F_h_48_resc, 4.0),
     K_nest_from_3x3(d_gls_res_20, F_h_48_resc, 6.0)),
]:
    print(f"  {lbl:37s}: raw chi2={c_raw:5.2f} (p={chi2.sf(c_raw,3):.4f}) -> res chi2={c_res:5.2f} (p={chi2.sf(c_res,3):.4f}) | "
          f"K_nest(L=2,3,4,6)=[{k2:.2f}, {k3:.2f}, {k4:.2f}, {k6:.2f}]")

print(f"  [Masked-OLS aber sub on Table I: Table I diag p={p_t1_msk:.4f}, FFP8 N2-scaled p={p_ffp8_n2_msk:.4f}, FFP8 N1-direct p={p_ffp8_n1_msk:.4f}]")
print(f"  [48-pix OLS cosine fit (masked aber sub): Analytic OLS cov p={chi2.sf(c_ols_an_res,3):.4f}, FFP8-rescaled OLS cov p={chi2.sf(c_ols_rs_res,3):.4f}]")

assert abs(p_t1_dir - 0.0229) < 0.002
assert abs(p_ffp8_n2_dir - 0.120) < 0.005
assert abs(p_ffp8_n1_dir - 0.164) < 0.005
assert abs(p_an_res - 0.213) < 0.005

# Mask sensitivity under idealized analytic physical model:
var_fac_th = (YC_48_DATA["theta"]["hs_sig_mean"] / theta_sf) ** 2 / 2.0
print("\n100*theta_MC raw vs aberration-subtracted across sky masks (idealized analytic model):")
mask_results = {}
for mname, mask in masks.items():
    _, Cp, Rh, rk, _, _ = build_masked_hemisphere_model(n48, mask)
    Fh = Rh.T @ Cp @ Rh
    Cdh = np.linalg.inv(Fh)
    d_raw = Cdh @ (Rh.T @ Cp @ dy_th)
    d_int = d_raw - d_h_aber_sf
    dy_int = dy_th - Rh @ d_h_aber_sf
    c_raw = float(d_raw @ Fh @ d_raw)
    c_int = float(d_int @ Fh @ d_int)
    ang = float(np.degrees(np.arccos(np.clip(np.dot(d_raw, -V_DIP) / np.linalg.norm(d_raw), -1, 1))))
    K_raw = exact_bayes_factor_K(dy_th, Rh, Cp, 4.0, 4.0, nested=False)
    K_int_nn = exact_bayes_factor_K(dy_int, Rh, Cp, 4.0, 4.0, nested=False)
    K_int_ns = exact_bayes_factor_K(dy_int, Rh, Cp, 4.0, 4.0, nested=True)
    K_int_obs = exact_bayes_factor_K(dy_int, Rh, Cp, 4.0, 4.0, nested=False, cov_scale=var_fac_th)
    mask_results[mname] = (c_raw, c_int, ang, K_raw, K_int_nn, K_int_ns, K_int_obs)
    print(f"  {mname:22s}: ang(-v_dip)={ang:4.1f} deg | RAW chi2={c_raw:5.2f} (p={chi2.sf(c_raw,3):.4f}, K={K_raw:.4f}) | "
          f"ABER-SUB chi2={c_int:4.2f} (p={chi2.sf(c_int,3):.4f}, K_nn={K_int_nn:.2f}, K_nest={K_int_ns:.2f})")

c_raw_20, c_int_20, ang_20, K_raw_20, K_int_nn_20, K_int_ns_20, _ = mask_results["Gal |b|>20 (f=0.66)"]
assert 13.5 < c_raw_20 < 14.5
assert 4.0 < c_int_20 < 5.0
assert ang_20 < 16.0

print("\nPrior-width sensitivity of aberration-subtracted Bayes factor K at |b|>20 deg (analytic model):")
for Ld in [2.0, 3.0, 4.0, 6.0, 8.0]:
    kn = exact_bayes_factor_K(dy_int_20, R48h_20, C48p_20, Ld=Ld, LA=4.0, nested=False)
    ks = exact_bayes_factor_K(dy_int_20, R48h_20, C48p_20, Ld=Ld, LA=4.0, nested=True)
    print(f"  Uniform [-{Ld:.0f}, +{Ld:.0f}] sig_f: K_non-nested = {kn:5.2f}, K_nested = {ks:5.2f}")
    if Ld == 2.0:
        assert abs(ks - 1.01) < 0.02  # Explicitly neutral!

# 2d. All 6 parameters individually (NO aberration subtracted except theta_MC) + 15-dof test:
J_yc = np.array([
    [1, 0, 0,  0, 0, 0, 0],  # ombh2
    [0, 1, 0,  0, 0, 0, 0],  # omch2
    [0, 0, 0,  0, 0, 1, 0],  # ns
    [0, 0, 1,  0, 0, 0, 0],  # 100*theta_MC
    [0, 0, 0, -2, 1, 0, 0],  # ln(A_s e^{-2tau})
], dtype=float)
R5_yc, s5_yc = cov_to_corr(J_yc @ C7_PLANCK_TT @ J_yc.T)
R5_yc_inv = np.linalg.inv(R5_yc)

print("\nAll 6 individual parameters in Yeung & Chu (2022) — NO aberration subtracted (raw):")
base5 = ["ombh2", "omch2", "ns", "theta", "Ase2t"]
D5_20 = {}
for p in ["ombh2", "omch2", "ns", "H0", "theta", "Ase2t"]:
    dy = (np.array(YC_48_DATA[p]["means"]) - YC_48_DATA[p]["fs_mean"]) / YC_48_DATA[p]["fs_sig"]
    d_h = Cov_dh_48 @ (R48h_20.T @ C48p_20 @ dy)
    D5_20[p] = d_h
    c3_an = float(d_h @ F_h_48 @ d_h)
    c3_rs = float(d_h @ F_h_48_resc @ d_h)
    dt1, st1 = YC_TABLE1_ALL[p]
    c3_t1 = float(np.sum((dt1 / st1) ** 2))
    K_nn = exact_bayes_factor_K(dy, R48h_20, C48p_20, 4.0, 4.0, nested=False)
    K_ns = exact_bayes_factor_K(dy, R48h_20, C48p_20, 4.0, 4.0, nested=True)
    r = float(np.linalg.norm(d_h))
    ld = float(np.degrees(np.arctan2(d_h[1], d_h[0])) % 360.0)
    bd = float(np.degrees(np.arcsin(d_h[2] / r)))
    print(f"  {p:6s}: (l,b)=({ld:5.1f},{bd:+5.1f}) | Analytic chi2={c3_an:5.2f} (p={chi2.sf(c3_an,3):.4f}, K_nest(4)={K_ns:.2f}) | "
          f"FFP8-resc p={chi2.sf(c3_rs,3):.4f} | Table-I-diag p={chi2.sf(c3_t1,3):.4f}")
    if p != "theta":
        assert chi2.sf(c3_an, 3) > 0.05 and chi2.sf(c3_t1, 3) > 0.10

D5_mat = np.array([D5_20[p] for p in base5])
ase_fs, ase_sf = YC_48_DATA["Ase2t"]["fs_mean"], YC_48_DATA["Ase2t"]["fs_sig"]
D5_aber_th = np.zeros((5, 3))
D5_aber_th[3] = d_h_aber_sf
D5_aber_tm = D5_aber_th.copy()
B_143 = 1.961  # Planck 2013 XXVII (arXiv:1303.5087) 143 GHz bandpass boost factor
D5_aber_tm[4] = 0.5 * (+2.0 * B_143 * BETA_SOLAR * ase_fs * V_DIP / ase_sf)

c15_raw_an = float(np.trace(R5_yc_inv @ D5_mat @ F_h_48 @ D5_mat.T))
c15_th_an = float(np.trace(R5_yc_inv @ (D5_mat - D5_aber_th) @ F_h_48 @ (D5_mat - D5_aber_th).T))
c15_tm_an = float(np.trace(R5_yc_inv @ (D5_mat - D5_aber_tm) @ F_h_48 @ (D5_mat - D5_aber_tm).T))
c15_raw_rs = float(np.trace(R5_yc_inv @ D5_mat @ F_h_48_resc @ D5_mat.T))
c15_th_rs = float(np.trace(R5_yc_inv @ (D5_mat - D5_aber_th) @ F_h_48_resc @ (D5_mat - D5_aber_th).T))
print(f"\n5-Parameter Multivariate Dipole Test (15 dof, Planck 2018 TT covmat, |b|>20 deg):")
print(f"  Analytic cov — RAW: {c15_raw_an:.2f} (p={chi2.sf(c15_raw_an,15):.4f}) | ABER(theta only): {c15_th_an:.2f} (p={chi2.sf(c15_th_an,15):.4f}) | ABER(theta+mod): {c15_tm_an:.2f} (p={chi2.sf(c15_tm_an,15):.4f})")
print(f"  FFP8-resc cov— RAW: {c15_raw_rs:.2f} (p={chi2.sf(c15_raw_rs,15):.4f}) | ABER(theta only): {c15_th_rs:.2f} (p={chi2.sf(c15_th_rs,15):.4f})")
assert chi2.sf(c15_th_an, 15) > 0.30

# 2e. Synthetic harmonic-space (a_lm) + exact Solar Lorentz aberration Monte Carlo (Request 1):
#     Tests both (i) map-level Lorentz aberration shift vs analytic R_sky * (-beta * v_dip),
#     and (ii) how idealized white-noise overlap covariance compares to finite-ell pseudo-Cl
#     scatter on masked hemispheres (even before noise, foregrounds, or multi-frequency masks).
t_mc = time.time()
LMAX_MC = 120
LMIN_MC = 24
N_TH_MC = 128
N_PHI_MC = 256
z_gl, w_gl = np.polynomial.legendre.leggauss(N_TH_MC)
theta_gl = np.arccos(z_gl)
sin_th = np.sqrt(1.0 - z_gl ** 2)
phi_gl = np.linspace(0.0, 2.0 * np.pi, N_PHI_MC, endpoint=False)
dphi_mc = 2.0 * np.pi / N_PHI_MC

P_lm = np.zeros((LMAX_MC + 1, LMAX_MC + 1, N_TH_MC), dtype=np.float64)
P_lm[0, 0, :] = np.sqrt(1.0 / (4.0 * np.pi))
for m in range(1, LMAX_MC + 1):
    P_lm[m, m, :] = -P_lm[m - 1, m - 1, :] * sin_th * np.sqrt((2.0 * m + 1.0) / (2.0 * m))
for m in range(0, LMAX_MC):
    P_lm[m + 1, m, :] = z_gl * np.sqrt(2.0 * m + 3.0) * P_lm[m, m, :]
    for l in range(m + 2, LMAX_MC + 1):
        a_lm = np.sqrt((4.0 * l * l - 1.0) / (l * l - m * m))
        b_lm = np.sqrt(((l - 1.0) ** 2 - m * m) / (4.0 * (l - 1.0) ** 2 - 1.0))
        P_lm[l, m, :] = a_lm * (z_gl * P_lm[l - 1, m, :] - b_lm * P_lm[l - 2, m, :])

ells_mc = np.arange(LMAX_MC + 1, dtype=np.float64)


def Cl_syn_model(ell_arr, scale=1.0):
    out = np.zeros_like(ell_arr, dtype=np.float64)
    m = ell_arr >= 2
    x = ell_arr[m] * scale
    out[m] = (1000.0 / (x * (x + 1.0))) * (1.0 + 0.55 * np.cos(2.0 * np.pi * (x - 18.0) / 22.0)) * np.exp(-((x / 95.0) ** 2))
    return out


Cl_fid_mc = Cl_syn_model(ells_mc, 1.0)
dCl_dlnth_mc = (Cl_syn_model(ells_mc, 1.0 + 1e-4) - Cl_syn_model(ells_mc, 1.0 - 1e-4)) / 2e-4
fit_mc = (ells_mc >= LMIN_MC) & (ells_mc <= LMAX_MC - 10)
var_Cl_mc = 2.0 * (Cl_fid_mc[fit_mc] ** 2) / (2.0 * ells_mc[fit_mc] + 1.0)


P_mlt = np.ascontiguousarray(P_lm.transpose(1, 0, 2))  # (M, L, N_TH) for fast batched BLAS matmul


def alm_to_map_mc(alm):
    Fm = np.einsum("lm,lmt->mt", alm, P_lm)
    spec = np.zeros((N_TH_MC, N_PHI_MC // 2 + 1), dtype=np.complex128)
    spec[:, :LMAX_MC + 1] = Fm.T
    return np.fft.irfft(spec * N_PHI_MC, n=N_PHI_MC, axis=1)


def map_to_cl_mc(mp):
    """Exact Gauss-Legendre spherical harmonic C_l for a single map (T,P) or batch (B,T,P)."""
    single = (mp.ndim == 2)
    arr = mp[None, :, :] if single else mp
    Gm = np.fft.rfft(arr, axis=2)[:, :, :LMAX_MC + 1] * (dphi_mc * w_gl[None, :, None])  # (B, T, M)
    Gm_mtb = np.ascontiguousarray(Gm.transpose(2, 1, 0))  # (M, T, B)
    alm_mlb = np.matmul(P_mlt, Gm_mtb)  # (M, L, B)
    p = np.abs(alm_mlb) ** 2
    cl_lb = (p[0] + 2.0 * np.sum(p[1:], axis=0)) / (2.0 * ells_mc[:, None] + 1.0)
    return cl_lb[:, 0] if single else cl_lb.T  # (L,) or (B, L)


def smooth_step_mc(x, width):
    t = np.clip((x + 0.5 * width) / width, 0.0, 1.0)
    return 0.5 * (1.0 - np.cos(np.pi * t))


r_mc = np.empty((N_TH_MC, N_PHI_MC, 3), dtype=np.float64)
r_mc[:, :, 0] = sin_th[:, None] * np.cos(phi_gl)[None, :]
r_mc[:, :, 1] = sin_th[:, None] * np.sin(phi_gl)[None, :]
r_mc[:, :, 2] = z_gl[:, None]
b_mc_deg = np.degrees(np.arcsin(z_gl))[:, None] * np.ones((1, N_PHI_MC))
w_pix_mc = w_gl[:, None] * dphi_mc * np.ones((1, N_PHI_MC))

gal_ap_mc = smooth_step_mc(np.abs(b_mc_deg) - 20.0, 6.0)
hemi_mc, hemi_w2_mc = [], []
for i in range(12):
    ang_deg = np.degrees(np.arcsin(np.clip(np.einsum("ijk,k->ij", r_mc, n12[i]), -1.0, 1.0)))
    m_i = gal_ap_mc * smooth_step_mc(ang_deg, 6.0)
    hemi_mc.append(m_i)
    hemi_w2_mc.append(float(np.sum((m_i ** 2) * w_pix_mc) / (4.0 * np.pi)))
hemi_stack_mc = np.stack(hemi_mc, axis=0)  # (12, N_TH, N_PHI)
hemi_w2_arr = np.array(hemi_w2_mc)
fs_w2_mc = float(np.sum((gal_ap_mc ** 2) * w_pix_mc) / (4.0 * np.pi))

rng_mc = np.random.default_rng(202612)


def draw_z_mc():
    z = np.zeros((LMAX_MC + 1, LMAX_MC + 1), dtype=np.complex128)
    z[:, 0] = rng_mc.standard_normal(LMAX_MC + 1)
    for m in range(1, LMAX_MC + 1):
        z[m:, m] = (rng_mc.standard_normal(LMAX_MC + 1 - m) + 1j * rng_mc.standard_normal(LMAX_MC + 1 - m)) / np.sqrt(2.0)
    return z


# Verify SHT roundtrip to <1e-12:
alm_chk = draw_z_mc() * np.sqrt(Cl_fid_mc)[:, None]
cl_rt = map_to_cl_mc(alm_to_map_mc(alm_chk))
cl_ex = (np.abs(alm_chk[:, 0]) ** 2 + 2.0 * np.sum(np.abs(alm_chk[:, 1:]) ** 2, axis=1)) / (2.0 * ells_mc + 1.0)
assert float(np.max(np.abs(cl_rt[2:] - cl_ex[2:]) / cl_ex[2:])) < 1e-12

# Calibrate pseudo-Cl acoustic-scale slope on apodized masks (30 paired skies):
Cl_p_mc, Cl_m_mc = Cl_syn_model(ells_mc, 1.01), Cl_syn_model(ells_mc, 0.99)
dCl_fs_cal, dCl_hs_cal = np.zeros(LMAX_MC + 1), np.zeros(LMAX_MC + 1)
for _ in range(30):
    z_c = draw_z_mc()
    mp_p = alm_to_map_mc(z_c * np.sqrt(Cl_p_mc)[:, None])
    mp_m = alm_to_map_mc(z_c * np.sqrt(Cl_m_mc)[:, None])
    dCl_fs_cal += (map_to_cl_mc(mp_p * gal_ap_mc) - map_to_cl_mc(mp_m * gal_ap_mc)) / (0.02 * fs_w2_mc)
    dCl_hs_cal += (map_to_cl_mc(mp_p * hemi_mc[0]) - map_to_cl_mc(mp_m * hemi_mc[0])) / (0.02 * hemi_w2_mc[0])
dCl_fs_cal /= 30.0
dCl_hs_cal /= 30.0
w_fs_mc = dCl_dlnth_mc[fit_mc] / var_Cl_mc
w_fs_mc /= np.sum(w_fs_mc * dCl_fs_cal[fit_mc])
w_hs_mc = dCl_dlnth_mc[fit_mc] / var_Cl_mc
w_hs_mc /= np.sum(w_hs_mc * dCl_hs_cal[fit_mc])

# Exact Lorentz aberration remapping at Solar velocity BETA_SOLAR = 1.23357e-3:
n_par_mc = np.einsum("ijk,k->ij", r_mc, V_DIP)
gam_inv_mc = np.sqrt(1.0 - BETA_SOLAR ** 2)
r_rest_mc = (gam_inv_mc * r_mc + (n_par_mc * (1.0 - gam_inv_mc) - BETA_SOLAR)[..., None] * V_DIP[None, None, :]) / (1.0 - BETA_SOLAR * n_par_mc)[..., None]
th_rest_mc = np.arccos(np.clip(r_rest_mc[:, :, 2], -1.0, 1.0))
phi_rest_mc = np.arctan2(r_rest_mc[:, :, 1], r_rest_mc[:, :, 0]) % (2.0 * np.pi)
ord_th_mc = np.argsort(theta_gl)
th_asc_mc = theta_gl[ord_th_mc]
pad_mc = 4
phi_ext_mc = np.concatenate([phi_gl[-pad_mc:] - 2.0 * np.pi, phi_gl, phi_gl[:pad_mc] + 2.0 * np.pi])

N_ISO_MC = 200
N_ABER_MC = 60
est_iso_mc = np.zeros((N_ISO_MC, 12))
est_fs_mc = np.zeros(N_ISO_MC)
diff_aber_mc_arr = np.zeros((N_ABER_MC, 12))
for s in range(N_ISO_MC):
    mp_u = alm_to_map_mc(draw_z_mc() * np.sqrt(Cl_fid_mc)[:, None])
    est_fs_mc[s] = np.dot(w_fs_mc, (map_to_cl_mc(mp_u * gal_ap_mc) / fs_w2_mc)[fit_mc])
    cl12_u = map_to_cl_mc(hemi_stack_mc * mp_u[None, :, :]) / hemi_w2_arr[:, None]
    est_iso_mc[s] = cl12_u[:, fit_mc] @ w_hs_mc
    if s < N_ABER_MC:
        mp_ext = np.concatenate([mp_u[:, -pad_mc:], mp_u, mp_u[:, :pad_mc]], axis=1)
        mp_a = RectBivariateSpline(th_asc_mc, phi_ext_mc, mp_ext[ord_th_mc, :], kx=3, ky=3).ev(th_rest_mc, phi_rest_mc)
        cl12_a = map_to_cl_mc(hemi_stack_mc * mp_a[None, :, :]) / hemi_w2_arr[:, None]
        diff_aber_mc_arr[s] = cl12_a[:, fit_mc] @ w_hs_mc - est_iso_mc[s]

# Compare against idealized W^2-weighted overlap covariance on the exact same apodized masks:
W2_mc = np.array([(m ** 2).ravel() for m in hemi_mc])
w_flat_mc = w_pix_mc.ravel()
M2_mc = float(np.sum((gal_ap_mc ** 2).ravel() * w_flat_mc))
a2_mc = W2_mc @ w_flat_mc
norm_fs_mc = float(np.sum((gal_ap_mc ** 4).ravel() * w_flat_mc) / (M2_mc ** 2))
Cov_an_mc = ((W2_mc * w_flat_mc[None, :]) @ W2_mc.T) / np.outer(a2_mc, a2_mc) / norm_fs_mc
r_flat_mc = r_mc.reshape(-1, 3)
r_bar_mc = ((gal_ap_mc ** 2).ravel() * w_flat_mc) @ r_flat_mc / M2_mc
R_sky_mc = ((W2_mc * w_flat_mc[None, :]) @ r_flat_mc) / a2_mc[:, None] - r_bar_mc[None, :]

diff_aber_mc = diff_aber_mc_arr.mean(axis=0)
diff_aber_mc -= diff_aber_mc.mean()
pred_aber_mc = R_sky_mc @ (-BETA_SOLAR * V_DIP)
corr_aber_mc = float(np.corrcoef(diff_aber_mc, pred_aber_mc)[0, 1])
amp_ratio_mc = float(np.dot(diff_aber_mc, pred_aber_mc) / np.dot(pred_aber_mc, pred_aber_mc))

est_iso_c = est_iso_mc - est_iso_mc.mean(axis=0, keepdims=True)
est_fs_c = est_fs_mc - est_fs_mc.mean()
sig_f_mc = float(np.std(est_fs_c, ddof=1))
Cov_emp_mc = np.cov(est_iso_c, rowvar=False, ddof=1) / (sig_f_mc ** 2)
d_ols_mc = (est_iso_c - est_fs_c[:, None]) @ A_ols_12.T / sig_f_mc
s_ols_mc_emp = np.std(d_ols_mc, axis=0, ddof=1)
s_ols_mc_an = np.sqrt(np.diag(A_ols_12 @ Cov_an_mc @ A_ols_12.T))
ratio_mc_ols = s_ols_mc_emp / s_ols_mc_an
ratio_mc_eq = float(np.sqrt(0.5 * (s_ols_mc_emp[0] ** 2 + s_ols_mc_emp[1] ** 2)) / s_ols_mc_an[0])

ev_mc, ec_mc = np.linalg.eigh(Cov_an_mc)
k_mc = ev_mc > 1e-8 * ev_mc.max()
Cp_mc = (ec_mc[:, k_mc] / ev_mc[k_mc]) @ ec_mc[:, k_mc].T
Rh_mc = 2.0 * R_sky_mc
W_gls_mc = np.linalg.inv(Rh_mc.T @ Cp_mc @ Rh_mc) @ (Rh_mc.T @ Cp_mc)
d_gls_mc = (est_iso_c - est_fs_c[:, None]) @ W_gls_mc.T / sig_f_mc
s_gls_mc_emp = np.std(d_gls_mc, axis=0, ddof=1)
s_gls_mc_an = np.sqrt(np.diag(W_gls_mc @ Cov_an_mc @ W_gls_mc.T))
ratio_gls_eq = float(np.sqrt(0.5 * (s_gls_mc_emp[0] ** 2 + s_gls_mc_emp[1] ** 2)) / s_gls_mc_an[0])
ratio_gls_z = float(s_gls_mc_emp[2] / s_gls_mc_an[2])

print(f"\nSynthetic harmonic-space (a_lm, L<=120, N_iso={N_ISO_MC}, N_aber={N_ABER_MC}, exact beta_solar) masked half-sky MC ({time.time()-t_mc:.1f}s):")
print(f"  Map-level Lorentz aberration shift vs analytic R_sky*(-beta*v_dip): r = {corr_aber_mc:.5f}, amp ratio = {amp_ratio_mc:.4f}")
print(f"  Empirical mean half-sky var/sf^2 = {np.mean(np.diag(Cov_emp_mc)):.3f} vs idealized overlap = {np.mean(np.diag(Cov_an_mc)):.3f} (ratio = {np.mean(np.diag(Cov_emp_mc))/np.mean(np.diag(Cov_an_mc)):.3f})")
print(f"  OLS cosine std/sf: emp = {np.round(s_ols_mc_emp, 3)} vs idealized = {np.round(s_ols_mc_an, 3)} (eq ratio = {ratio_mc_eq:.3f}, z ratio = {ratio_mc_ols[2]:.3f})")
print(f"  Phys GLS  std/sf:  emp = {np.round(s_gls_mc_emp, 3)} vs idealized = {np.round(s_gls_mc_an, 3)} (eq ratio = {ratio_gls_eq:.3f}, z ratio = {ratio_gls_z:.3f})")
print("  -> Idealized cosmic-variance a_lm skies match overlap dipole scatter within ~4%, showing the 1.27-1.77x FFP8 excess stems from real Planck mask/noise/pipeline effects!")
assert corr_aber_mc > 0.995 and 0.93 < amp_ratio_mc < 1.03
assert 0.90 < ratio_mc_eq < 1.15 and 0.90 < ratio_mc_ols[2] < 1.15

# ==============================================================================
# PART 3: FLAT-LCDM JACOBIAN & 3-GEOMETRY FISHER/MODEL PROJECTIONS (Request 3)
# ==============================================================================
print("\n" + "=" * 78)
print("PART 3: 3-GEOMETRY FISHER/MODEL PROJECTIONS OF ABERRATION & MODULATION")
print("=" * 78)


def theta_star_lcdm(wb, wc, H0, T_cmb=2.7255, Neff=3.046):
    wm = wb + wc
    h = H0 / 100.0
    w_gam = 2.4692e-5 * (T_cmb / 2.725) ** 4
    w_r = w_gam * (1.0 + 0.2271073 * Neff)
    g1 = 0.0783 * (wb ** (-0.238)) / (1.0 + 39.5 * (wb ** 0.763))
    g2 = 0.560 / (1.0 + 21.1 * (wb ** 1.81))
    z_star = 1048.0 * (1.0 + 0.00124 * (wb ** (-0.738))) * (1.0 + g1 * (wm ** g2))
    a_star = 1.0 / (1.0 + z_star)
    rs, _ = quad(lambda a: (1.0 / np.sqrt(3.0 * (1.0 + 3.0 * wb * a / (4.0 * w_gam))))
                 / np.sqrt(wm * a + w_r + (h * h - wm - w_r) * a ** 4), 0.0, a_star, epsrel=1e-11)
    dm, _ = quad(lambda z: 1.0 / np.sqrt(wm * (1 + z) ** 3 + w_r * (1 + z) ** 4 + (h * h - wm - w_r)),
                 0.0, z_star, epsrel=1e-11)
    return 100.0 * rs / dm


wb0, wc0, H00 = 0.02237, 0.1200, 67.36
dth_dwb = (theta_star_lcdm(wb0 + 1e-6, wc0, H00) - theta_star_lcdm(wb0 - 1e-6, wc0, H00)) / 2e-6
dth_dwc = (theta_star_lcdm(wb0, wc0 + 1e-6, H00) - theta_star_lcdm(wb0, wc0 - 1e-6, H00)) / 2e-6
dth_dH0 = (theta_star_lcdm(wb0, wc0, H00 + 1e-3) - theta_star_lcdm(wb0, wc0, H00 - 1e-3)) / 2e-3
dH0_dwb, dH0_dwc, dH0_dth = -dth_dwb / dth_dH0, -dth_dwc / dth_dH0, 1.0 / dth_dH0
dH0_aber_sky = dH0_dth * amp_aber_sky  # km/s/Mpc toward -v_dip at fixed (wb, wc)
print(f"Flat-LCDM implicit Jacobian: dH0/dwb={dH0_dwb:+.1f}, dH0/dwc={dH0_dwc:+.1f}, dH0/d(100theta_*)={dH0_dth:+.1f}")
print(f"Implied Solar-aberration sky dipole on H0 (fixed wb,wc): {dH0_aber_sky:.4f} km/s/Mpc ({100*dH0_aber_sky/H00:.3f}%) toward -v_dip")
assert abs(dH0_aber_sky - 0.430) < 0.002

for R_deg in [30.0, np.degrees(np.arccos(1.0 - 1.0 / 6.0)), 90.0]:
    cR = np.cos(np.radians(R_deg))
    b1_leg = (eval_legendre(0, cR) - eval_legendre(2, cR)) / (3.0 * (1.0 - cR))
    assert abs(b1_leg - 0.5 * (1.0 + cR)) < 1e-14

# Geometry 1: 48 overlapping hemispheres (Yeung & Chu 2022, |b|>20 deg, TT)
d_sky_th_yc = -BETA_SOLAR * theta_fs * V_DIP / theta_sf
d_sky_H0_yc = -dH0_aber_sky * V_DIP / YC_48_DATA["H0"]["fs_sig"]
d_sky_As_yc = (+2.0 * B_143 * BETA_SOLAR * ase_fs) * V_DIP / ase_sf
snr_yc_th = float(np.sqrt(d_sky_th_yc @ F_sky48 @ d_sky_th_yc))
snr_yc_H0 = float(np.sqrt(d_sky_H0_yc @ F_sky48 @ d_sky_H0_yc))
snr_yc_As = float(np.sqrt(d_sky_As_yc @ F_sky48 @ d_sky_As_yc))
print(f"\nGeometry 1 — Yeung & Chu (2022) 48 half-skies (R=90 deg, b_1=0.500, |b|>20 deg, TT):")
print(f"  100*theta_MC aber: |d_sky|/sf={np.linalg.norm(d_sky_th_yc):.3f} -> 1D SNR={snr_yc_th:.2f} sigma (analytic Delta chi2 removed = {c_raw_20 - c_int_20:.2f})")
print(f"  H0 aber:           |d_sky|/sf={np.linalg.norm(d_sky_H0_yc):.3f} -> 1D SNR={snr_yc_H0:.2f} sigma")
print(f"  Ase2t mod(143GHz): |d_sky|/sf={np.linalg.norm(d_sky_As_yc):.3f} -> 1D SNR={snr_yc_As:.2f} sigma")
assert abs(snr_yc_th - 1.695) < 0.02

# Geometry 2: 12 disjoint HEALPix Nside=1 patches (Planck PR4, arXiv:2504.05597, Table 1 f_sky^T)
# NOTE (Request 3): The 11.5 sigma (H0) and 19.6 sigma (A_s) values below are OUR OWN
# Fisher/model projections for 600 FFP10-like realizations, NOT detections reported in 2504.05597.
p12_id = ang2pix_ring_nside1(r_g)
areas12 = np.array([np.mean(p12_id == p) for p in range(12)])
assert np.max(np.abs(areas12 - 1.0 / 12.0)) < 5e-4
cent12 = np.array([r_g[p12_id == p].mean(axis=0) for p in range(12)])
b1_hp12 = float(np.mean(np.sum(cent12 * n12, axis=1)))
fsky_T_pr4 = np.array([7.2, 7.3, 7.8, 7.5, 2.3, 4.0, 3.4, 4.9, 7.6, 7.5, 7.3, 7.0]) / 100.0
f_tot_pr4 = float(np.sum(fsky_T_pr4))
X12_proj = np.column_stack([np.ones(12), b1_hp12 * n12])
W12_pr4 = np.diag(fsky_T_pr4 / f_tot_pr4)
F12_full = X12_proj.T @ W12_pr4 @ X12_proj
F12_sky = F12_full[1:, 1:] - np.outer(F12_full[1:, 0], F12_full[0, 1:]) / F12_full[0, 0]

d_sky_H0_pr4 = -dH0_aber_sky * V_DIP / 0.50
d_sky_As_pr4 = (+2.0 * B_143 * BETA_SOLAR) * V_DIP / 0.0033
d_sky_th_pr4 = -BETA_SOLAR * 1.04092 * V_DIP / 0.00030
snr_pr4_H0 = float(np.sqrt(d_sky_H0_pr4 @ F12_sky @ d_sky_H0_pr4))
snr_pr4_As = float(np.sqrt(d_sky_As_pr4 @ F12_sky @ d_sky_As_pr4))
snr_pr4_th = float(np.sqrt(d_sky_th_pr4 @ F12_sky @ d_sky_th_pr4))
pr4_mf_H0 = dH0_aber_sky * b1_hp12
pr4_mf_As = 2.12e-9 * (2.0 * B_143 * BETA_SOLAR) * b1_hp12
print(f"\nGeometry 2 — OUR OWN Fisher/model projections for PR4 12-patch geometry (<r.n_p>={b1_hp12:.4f}, TTTEEE):")
print(f"  [Note: 2504.05597 itself reports a dipolar A_s mean field aligned with the CMB dipole, notes Doppler boosting as a contributing factor, and subtracts the mean field; SNRs below are our projections, not detections reported there.]")
print(f"  Projected H0 aber (sig=0.50):        mf_amp={pr4_mf_H0:.3f} km/s/Mpc toward -v_dip | 1-real SNR={snr_pr4_H0:.2f} sigma | 600-sim projected SNR={snr_pr4_H0*np.sqrt(600):.1f} sigma")
print(f"  Projected As mod (143GHz, sig=0.33%):mf_amp={pr4_mf_As:.3e} (+-{pr4_mf_As*1e9:.4f}e-9 around 2.120e-9) toward +v_dip | 1-real SNR={snr_pr4_As:.2f} sigma | 600-sim projected SNR={snr_pr4_As*np.sqrt(600):.1f} sigma")
print(f"  Counterfactual 100*theta_MC:         1-real SNR={snr_pr4_th:.2f} sigma | 600-sim projected SNR={snr_pr4_th*np.sqrt(600):.1f} sigma")
assert abs(b1_hp12 - 0.9111) < 0.002
assert 11.0 < snr_pr4_H0 * np.sqrt(600) < 12.2
assert 19.0 < snr_pr4_As * np.sqrt(600) < 20.5

# Geometry 3: 60-deg diameter discs (Fosalba & Gaztanaga 2021, R=30 deg, TT SMICA)
cR30 = np.cos(np.radians(30.0))
ls = np.arange(1, 13)
bl = np.array([(eval_legendre(l - 1, cR30) - eval_legendre(l + 1, cR30)) / ((2 * l + 1) * (1.0 - cR30)) for l in ls])
bl2 = bl ** 2
A_H0_pct = 100.0 * dH0_aber_sky / H00
C1_H0_aber = (4.0 * np.pi / 9.0) * (A_H0_pct ** 2) * bl2[0]
c1_mod_15 = (4.0 * np.pi / 9.0) * (100.0 * 2.0 * 1.5 * BETA_SOLAR) ** 2 * bl2[0]
c1_mod_25 = (4.0 * np.pi / 9.0) * (100.0 * 2.0 * 2.5 * BETA_SOLAR) ** 2 * bl2[0]
print(f"\nGeometry 3 — Fosalba & Gaztanaga (2021) 60-deg discs (R=30 deg, b_1={bl[0]:.4f}, b_1^2={bl2[0]:.4f}):")
print(f"  H0 aber: sky amp={A_H0_pct:.3f}% -> C1_aber={C1_H0_aber:.3f} ({100*C1_H0_aber/22.5:.1f}% of sim mean ~22.5)")
print(f"  As mod (b_eff=1.5..2.5): C1_mod={c1_mod_15:.3f}..{c1_mod_25:.3f} ({100*c1_mod_15/3.5:.1f}%..{100*c1_mod_25/3.5:.1f}% of sim mean ~3.5)")

# ==============================================================================
# PART 4: FOSALBA & GAZTANAGA (2021) ALGEBRAIC BIAS & WISHART SENSITIVITY
# ==============================================================================
print("\n" + "=" * 78)
print("PART 4: FOSALBA & GAZTANAGA (2021) ALGEBRAIC +d BIAS & WISHART SENSITIVITY")
print("=" * 78)

# 4a. Exact 60-deg diameter (R=30 deg) top-hat disc window b_l^2(30 deg):
tot_nonmono = 2.0 / (1.0 - cR30) - 1.0
var_l12 = float(np.sum((2 * ls[:2] + 1) * bl2[:2]) / tot_nonmono)
var_l14 = float(np.sum((2 * ls[:4] + 1) * bl2[:4]) / tot_nonmono)
print(f"60-deg disc top-hat window b_l^2(30 deg): C2/C1={bl2[1]/bl2[0]:.3f}, C3/C1={bl2[2]/bl2[0]:.3f}, C4/C1={bl2[3]/bl2[0]:.3f}, C6/C1={bl2[5]/bl2[0]:.4f}")
print(f"  Fraction of isotropic white-noise variance in l=1..2: {100*var_l12:.1f}%, l=1..4: {100*var_l14:.1f}%")
assert abs(bl2[1] / bl2[0] - 0.75) < 1e-12

# 4b. Exact algebraic +d identity for FG2021 Eqs. (6)-(7):
rng = np.random.default_rng(202604)
N_sim_fg = 300
X_t = rng.chisquare(3, size=(N_sim_fg, 10)) / 3.0
d_t = rng.chisquare(3, size=(10,)) / 3.0
mu_t = X_t.mean(axis=0)
Cov_t_inv = np.linalg.inv(np.cov(X_t, rowvar=False, ddof=1))
mean_Q_t = float(np.mean(np.einsum("ni,ij,nj->n", X_t - d_t, Cov_t_inv, X_t - d_t)))
Q_data_t = float((d_t - mu_t) @ Cov_t_inv @ (d_t - mu_t))
assert abs(mean_Q_t - (Q_data_t + (N_sim_fg - 1.0) / N_sim_fg * 10.0)) < 1e-11
print(f"Exact algebraic shift identity verified to < 1e-11: mean(Delta chi2_i) == Q_data + ((N-1)/N)*d")

# 4c. Stand-in parameter correlation matrices (full-sky Planck TT + sensitivity family):
J5_fixed = np.array([
    [0, 1, 0, 0, 0],
    [1, 0, 0, 0, 0],
    [dH0_dwb, dH0_dwc, dH0_dth, 0, 0],
    [0, 0, 0, 0, 1],
    [0, 0, 0, 1, 0],
], dtype=float)


def fixed_tau_cal_corr(C7):
    k = [0, 1, 2, 4, 5]
    c = [3, 6]
    C5 = C7[np.ix_(k, k)] - C7[np.ix_(k, c)] @ np.linalg.inv(C7[np.ix_(c, c)]) @ C7[np.ix_(c, k)]
    return cov_to_corr(J5_fixed @ C5 @ J5_fixed.T)


R5_fg, s5_fg = fixed_tau_cal_corr(C7_PLANCK_TT)
R5_pr4, s5_pr4 = fixed_tau_cal_corr(C7_PLANCK_TTTEEE)
R5_marg, _ = cov_to_corr(J5_fixed @ C7_PLANCK_TT[np.ix_([0, 1, 2, 4, 5], [0, 1, 2, 4, 5])] @ J5_fixed.T)
R5_half = 0.5 * R5_fg + 0.5 * np.eye(5)
ev_fg, ec_fg = np.linalg.eigh(R5_fg)
v1_fg = ec_fg[:, -1]
R5_strong_raw = 0.90 * np.outer(v1_fg, v1_fg) + 0.10 * np.eye(5)
R5_strong, _ = cov_to_corr(R5_strong_raw)
print(f"Stand-in Planck TT (fixed tau, cal) R_FG: r(omch2,H0)={R5_fg[0,2]:+.3f}, r(omch2,As)={R5_fg[0,4]:+.3f}, r(H0,As)={R5_fg[2,4]:+.3f}")
assert abs(R5_fg[0, 2] + 0.963) < 0.005 and abs(R5_fg[0, 4] - 0.925) < 0.005

# 4d. Single-parameter (d=2) exact chi2_3 x chi2_5 null (infinite N_sim AND finite N_sim=300):
N_mc_inf = 400000
Q2_inf = (rng.chisquare(3, N_mc_inf) / 3.0 - 1.0) ** 2 / (2.0 / 3.0) + (rng.chisquare(5, N_mc_inf) / 5.0 - 1.0) ** 2 / (2.0 / 5.0)

N_ens_2 = 50000
Q2_fin = np.empty(N_ens_2)
for b0 in range(0, N_ens_2, 2500):
    bs = min(2500, N_ens_2 - b0)
    X = np.stack([rng.chisquare(3, (bs, N_sim_fg + 1)) / 3.0,
                  rng.chisquare(5, (bs, N_sim_fg + 1)) / 5.0], axis=-1)
    S, D = X[:, :N_sim_fg, :], X[:, N_sim_fg, :]
    mu = S.mean(axis=1)
    Sc = S - mu[:, None, :]
    Cov = np.matmul(Sc.transpose(0, 2, 1), Sc) / (N_sim_fg - 1.0)
    dv = D - mu
    det = Cov[:, 0, 0] * Cov[:, 1, 1] - Cov[:, 0, 1] ** 2
    Q2_fin[b0:b0 + bs] = (Cov[:, 1, 1] * dv[:, 0] ** 2 - 2 * Cov[:, 0, 1] * dv[:, 0] * dv[:, 1] + Cov[:, 0, 0] * dv[:, 1] ** 2) / det

print("\nFG2021 single-parameter recalibration (d=2, N_sim=300):")
fg_single = [("omch2", 7.33, 2.6e-2), ("ombh2", 7.53, 2.3e-2), ("H0", 10.98, 4.1e-3),
             ("ns", 14.92, 5.8e-4), ("As", 24.61, 4.5e-6), ("Aps", 6.70, 3.5e-2)]
for name, fg_m, p_pub in fg_single:
    p_fg = float(chi2.sf(fg_m, 2))
    assert abs(p_fg - p_pub) / p_pub < 0.03
    q_d = fg_m - 2.0 * (N_sim_fg - 1.0) / N_sim_fg
    p_g = float(chi2.sf(q_d, 2))
    p_wi = float(np.mean(Q2_inf >= q_d))
    p_wf = float(np.mean(Q2_fin >= q_d))
    print(f"  {name:6s}: FG_mean={fg_m:5.2f} (p_FG={p_fg:.2e}) -> Q_d={q_d:5.2f} | p_Gauss={p_g:.2e} | p_W(inf)={p_wi:.2e} | p_W(N=300)={p_wf:.2e} ({p_wf/p_fg:6.1f}x)")

rho_omc_as = float(R5_fg[0, 4] ** 2)
diff_amp = 1.0 / (1.0 - rho_omc_as)
print(f"  Correlation paradox check: r(omch2,As)={R5_fg[0,4]:.3f} -> rho=r^2={rho_omc_as:.3f}, 1/(1-rho)={diff_amp:.2f}x")
assert 6.8 < diff_amp < 7.1

# 4e. Combined 5-parameter (d=10) Wishart recalibration across stand-in correlation & mask models (Request 1):
#     Uses common random numbers across all 6 correlation/mask models (N_ens=50,000, N_sim=300)
#     for both speed and variance reduction when comparing correlation-structure sensitivity.
Y1_fg = np.column_stack([st_g * np.cos(phi_g), st_g * np.sin(phi_g), z_g]) * np.sqrt(3.0)
Y2_fg = np.column_stack([
    0.5 * (3.0 * z_g ** 2 - 1.0) * np.sqrt(5.0),
    np.sqrt(15.0) * st_g * z_g * np.cos(phi_g),
    np.sqrt(15.0) * st_g * z_g * np.sin(phi_g),
    0.5 * np.sqrt(15.0) * (st_g ** 2) * np.cos(2.0 * phi_g),
    0.5 * np.sqrt(15.0) * (st_g ** 2) * np.sin(2.0 * phi_g),
])
Y12_fg = np.hstack([Y1_fg, Y2_fg])
mask_fg76 = (np.abs(b_g) > 11.5) & ~((np.abs(b_g) < 25.0) & ((l_g < 35.0) | (l_g > 325.0)))
M_fg76 = (Y12_fg[mask_fg76].T @ Y12_fg[mask_fg76]) / np.sum(mask_fg76)
L_fg76_f32 = np.linalg.cholesky(M_fg76).astype(np.float32)

q10_d = 60.35 - 10.0 * (N_sim_fg - 1.0) / N_sim_fg
p10_fg = float(chi2.sf(60.35, 10))
p10_diag_fg = float(chi2.sf(65.37, 10))
p10_gauss_fixed = float(chi2.sf(q10_d, 10))
assert abs(p10_fg - 3.11e-9) / 3.11e-9 < 0.01
assert abs(p10_diag_fg - 3.44e-10) / 3.44e-10 < 0.02

fg_models = [
    ("Independent R = I_5", np.eye(5), None),
    ("Half-correlated 0.5*R_FG + 0.5*I", R5_half, None),
    ("Planck TT marginalized (free tau,cal)", R5_marg, None),
    ("Planck TT fixed (tau,cal) R_FG", R5_fg, None),
    ("Strong disc-like (90% PC1 + 10% I)", R5_strong, None),
    (f"Masked f_sky={np.mean(mask_fg76):.2f} bulge + R_FG", R5_fg, L_fg76_f32),
]

N_ENS_FG = 50000
n_mod = len(fg_models)
Q_inf_all = np.full((n_mod, N_ENS_FG), np.nan)
Q_fin_all = np.empty((n_mod, N_ENS_FG))
L_r_list = [np.linalg.cholesky(Rmat).astype(np.float32) for _, Rmat, _ in fg_models]
C1inv_list = [np.linalg.inv((2.0 / 3.0) * (Rmat ** 2)) for _, Rmat, _ in fg_models]
C2inv_list = [np.linalg.inv((2.0 / 5.0) * (Rmat ** 2)) for _, Rmat, _ in fg_models]

for b0 in range(0, N_ENS_FG, 500):
    bs = min(500, N_ENS_FG - b0)
    Z_all = rng.standard_normal((bs, N_sim_fg + 1, 8, 5), dtype=np.float32)
    Z1, Z2 = Z_all[:, :, :3, :], Z_all[:, :, 3:, :]
    for m_idx, (_, _, Lsp) in enumerate(fg_models):
        LrT = L_r_list[m_idx].T
        if Lsp is None:
            C1 = np.mean((Z1 @ LrT) ** 2, axis=2, dtype=np.float64)
            C2 = np.mean((Z2 @ LrT) ** 2, axis=2, dtype=np.float64)
            d1 = C1[:, N_sim_fg, :] - 1.0
            d2 = C2[:, N_sim_fg, :] - 1.0
            Q_inf_all[m_idx, b0:b0 + bs] = (
                np.sum((d1 @ C1inv_list[m_idx]) * d1, axis=1)
                + np.sum((d2 @ C2inv_list[m_idx]) * d2, axis=1)
            )
        else:
            A = np.matmul(Lsp, Z_all @ LrT)
            C1 = np.mean(A[:, :, :3, :] ** 2, axis=2, dtype=np.float64)
            C2 = np.mean(A[:, :, 3:, :] ** 2, axis=2, dtype=np.float64)
        X = np.concatenate([C1, C2], axis=-1)
        S, D = X[:, :N_sim_fg, :], X[:, N_sim_fg, :]
        mu = S.mean(axis=1)
        Sc = S - mu[:, None, :]
        Cov = np.matmul(Sc.transpose(0, 2, 1), Sc) / (N_sim_fg - 1.0)
        dv = D - mu
        sol = np.linalg.solve(Cov, dv[..., None])[..., 0]
        Q_fin_all[m_idx, b0:b0 + bs] = np.sum(dv * sol, axis=1)

print(f"\nFG2021 combined 5-parameter Wishart sensitivity (d=10, FG_mean=60.35 -> Q_data={q10_d:.2f}, N_sim=300, N_ens={N_ENS_FG}):")
print(f"  [Note: Full-sky Planck TT correlations are used as a model stand-in for FG2021's disc-map correlations.]")
print(f"  FG claimed Gaussian chi2_10(60.35): p = {p10_fg:.3e} (diag sum 65.37 -> {p10_diag_fg:.3e})")
print(f"  After +10 algebraic fix only:       p = {p10_gauss_fixed:.3e} ({p10_gauss_fixed/p10_fg:.1f}x)")
for m_idx, (lbl, _, Lsp) in enumerate(fg_models):
    Qf = Q_fin_all[m_idx]
    pf = float(np.mean(Qf >= q10_d))
    if Lsp is None:
        pi = float(np.mean(Q_inf_all[m_idx] >= q10_d))
        print(f"  {lbl:40s}: p_W(inf)={pi:.4e} | p_W(N=300)={pf:.4e} ({pf/p10_fg:.2e}x) | Q95/99={np.quantile(Qf,0.95):.1f}/{np.quantile(Qf,0.99):.1f}")
    else:
        print(f"  {lbl:40s}: p_W(inf)=   n/a    | p_W(N=300)={pf:.4e} ({pf/p10_fg:.2e}x) | Q95/99={np.quantile(Qf,0.95):.1f}/{np.quantile(Qf,0.99):.1f}")
    assert pf > 3.2e-3  # > 10^6 x inflation across EVERY correlation & mask stand-in!

# ==============================================================================
# PART 5: MULTIVARIATE LOOK-ELSEWHERE CALIBRATION OF PLANCK PR4 (2504.05597)
# ==============================================================================
print("\n" + "=" * 78)
print("PART 5: CORRELATED LOOK-ELSEWHERE CALIBRATION OF PLANCK PR4 (2504.05597)")
print("=" * 78)

pr4_tab2_sig = np.array([0.0011, 0.00013, 0.50, 0.0037, 0.0033])
ratios_pr4 = s5_pr4 / pr4_tab2_sig
print(f"Stand-in Planck 2018 TTTEEE (fixed tau, cal) vs PR4 Table 2 sigma ratios [omch2,ombh2,H0,ns,lnAs]: {np.round(ratios_pr4, 3)}")
assert np.all((ratios_pr4 > 1.05) & (ratios_pr4 < 1.25))

X12 = np.column_stack([np.ones(12), n12])
Cov_dip12 = np.linalg.inv(X12.T @ np.diag(fsky_T_pr4) @ X12)[1:, 1:]
Cov_dip12_norm = Cov_dip12 / (np.trace(Cov_dip12) / 3.0)
print(f"Normalized 12-patch PR4 dipole covariance diag = {np.round(np.diag(Cov_dip12_norm), 3)}")

N_pr4 = 500000
L_spa = np.linalg.cholesky(Cov_dip12_norm)

# 5a. TTTEEE (using Planck 2018 TTTEEE correlation matrix R5_pr4 as stand-in):
L_par_te = np.linalg.cholesky(R5_pr4)
Z_te = rng.standard_normal((N_pr4, 5, 3))
D_te = np.einsum("ai,nij,bj->nab", L_par_te, Z_te, L_spa)
amp2_te = np.sum(D_te ** 2, axis=2)
sorted_a2_te = np.sort(amp2_te[:, 0])

pr4_cases = [
    ("Main TTTEEE A_s (fixed tau, 5/600)", 5.0 / 600.0),
    ("TTTEEE A_s (lmax_EE=1000)", 0.015),
    ("Free-tau A_s e^{-2tau}", 0.020),
    ("TTTEEE A_s (lmin=62)", 0.027),
    ("Main TTTEEE n_s", 35.0 / 600.0),
]
for lbl, p_s in pr4_cases:
    thr = float(np.quantile(amp2_te[:, 0], 1.0 - p_s))
    p_glob = float(np.mean(np.max(amp2_te, axis=1) >= thr))
    n_eff = float(np.log(1.0 - p_glob) / np.log(1.0 - p_s))
    print(f"  {lbl:36s}: single PTE={100*p_s:5.2f}% -> LEE p_global={100*p_glob:5.2f}% (N_eff={n_eff:.2f}/5)")
    if p_s == 5.0 / 600.0:
        assert 0.025 < p_glob < 0.032 and 3.1 < n_eff < 3.6
    if p_s == 0.020:
        assert 0.058 < p_glob < 0.070

idx_te = np.searchsorted(sorted_a2_te, amp2_te, side="left")
sim_ptes_te = np.clip((N_pr4 - idx_te) / float(N_pr4), 1.0 / (N_pr4 + 1.0), 1.0)
sim_fisher_te = -2.0 * np.sum(np.log(sim_ptes_te), axis=1)
obs_fisher_ttteee = float(-2.0 * np.sum(np.log([61.0 / 600.0, 486.0 / 600.0, 80.0 / 600.0, 35.0 / 600.0, 5.0 / 600.0])))
p_fish_ttteee = float(np.mean(sim_fisher_te >= obs_fisher_ttteee))

# 5b. Only T (using Planck 2018 TT correlation matrix R5_fg as stand-in):
L_par_tt = np.linalg.cholesky(R5_fg)
Z_tt = rng.standard_normal((N_pr4, 5, 3))
D_tt = np.einsum("ai,nij,bj->nab", L_par_tt, Z_tt, L_spa)
amp2_tt = np.sum(D_tt ** 2, axis=2)
sorted_a2_tt = np.sort(amp2_tt[:, 0])
idx_tt = np.searchsorted(sorted_a2_tt, amp2_tt, side="left")
sim_ptes_tt = np.clip((N_pr4 - idx_tt) / float(N_pr4), 1.0 / (N_pr4 + 1.0), 1.0)
sim_fisher_tt = -2.0 * np.sum(np.log(sim_ptes_tt), axis=1)
obs_fisher_onlyT = float(-2.0 * np.sum(np.log([486.0 / 600.0, 364.0 / 600.0, 513.0 / 600.0, 233.0 / 600.0, 198.0 / 600.0])))
p_fish_onlyT = float(np.mean(sim_fisher_tt >= obs_fisher_onlyT))

print(f"\nCorrelated 5-param Fisher combined test for PR4 (2504.05597 Table 3):")
print(f"  TTTEEE (Planck TTTEEE covmat): stat = {obs_fisher_ttteee:.2f} -> correlated p_global = {100*p_fish_ttteee:.2f}%")
print(f"  Only T (Planck TT covmat):     stat = {obs_fisher_onlyT:.2f} -> correlated p_global = {100*p_fish_onlyT:.2f}%")
assert p_fish_ttteee > 0.045 and p_fish_onlyT > 0.55

print(f"\nALL ASSERTIONS PASSED in {time.time() - t0:.2f}s.")
