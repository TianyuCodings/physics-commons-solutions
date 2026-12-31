#!/usr/bin/env python3
"""
Independent verification script for PC-003581 (PC-3581), Revision Round 2:
Bulk X-ray scattering detection of the subharmonic 1P charge-density-wave
signature across superconducting cuprates (La-214, Bi-2212, YBa2Cu3O6+x).

Revision Round 2 addresses Comment 4 on Issue #11915:
  - Removes the unphysical zero-A Wigner-Seitz bifurcation field as a physical
    d-SC limit for Bi-2212 (where H_c2 ~ 50-150 T near p ~ 0.17; Wang, Li &
    Ong, arXiv:cond-mat/0510470; Wang et al., cond-mat/0503190; Li et al.,
    arXiv:0906.1823; Grissonnanche et al., arXiv:1303.3856).
  - Proves algebraically and numerically why the zero-A Wigner-Seitz O(3) NLSM
    breaks down prematurely (omission of minimal coupling A = (1/2) B r theta_hat
    on charge-2e PDW + fixed-length constraint + zero-vorticity PDW ansatz).
  - States explicit dilute-halo (B_dil, R_WS = 2.5 r_0) and overlap (B_ov,
    R_WS = 2 r_0) validity scales for the Edkins Fig. 5A-D calibration.
  - Solves the exact gauge-invariant circular-cell Ginzburg-Landau equation for
    d-wave SC (vanishing strictly at physical H_c2 in [50, 150] T) and computes
    revised Bi-2212 optimal-field, field-dome, and 25 T predictions across
    three transparent high-field physical prescriptions (surviving-PDW and
    orbitally-suppressed-PDW Two-Scale Abrikosov GL + Avrami overlapping-halo
    models over H_c2 in [50, 150] T, plus the gauge-invariant Wigner-Seitz O(3)
    NLSM with exact A = (1/2) B r theta_hat).
  - Anchors the Blackburn Fig. 6 YBCO_6.67 (p ~ 0.12, 16 T) halo attenuation
    directly to Grissonnanche et al.'s (2014) measured H_c2 = 24 +/- 2 T
    (B/H_c2 = 0.667).

Standard library + numpy + scipy only; no network access; zero external files.
Run with: python3 -W error verify.py
"""

import os

for _var in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_var, "1")

import time
import numpy as np
from scipy.integrate import solve_bvp, quad
from scipy.optimize import curve_fit, minimize
from scipy.special import j0, j1, jnp_zeros

# =============================================================================
# Fundamental constants & published crystal / experimental parameters
# =============================================================================
PHI0_T_NM2 = 2067.8338484619295  # Magnetic flux quantum h/(2e) in T * nm^2
HC_EV_A = 12398.419843320026     # h*c in eV * Angstrom

# YBCO_6.67 unstrained crystal parameters (Vinograd et al. 2024, SOM Table III)
YBCO_A = 3.8182   # Angstrom
YBCO_B = 3.8764   # Angstrom
YBCO_C = 11.6706  # Angstrom
Z_BA   = 0.18701
Z_CU2  = 0.35615
Z_O2   = 0.37893  # planar Ox at (0.5, 0, z)
Z_O3   = 0.37807  # planar Oy at (0, 0.5, z)
Z_O4   = 0.15773  # apical O at (0, 0, z)
YBCO_D_OVER_C = 1.0 - 2.0 * Z_CU2  # 0.28770 intrabilayer Cu(2)-Cu(2) spacing / c

# Bi-2212 pseudotetragonal crystal parameters (Edkins 2019; Hashimoto 2014)
BI_A = 3.83       # Angstrom
BI_C = 30.89      # Angstrom
BI_D = 3.35       # Angstrom (intrabilayer Cu-Cu spacing)
BI_D_OVER_C = BI_D / BI_C

# La-214 (Sr-LBCO / Fe-LSCO) crystal parameters (Lee 2026; Hucker 2011; Wilkins 2011)
LA_A = 3.78       # Angstrom
LA_C = 13.28      # Angstrom

# =============================================================================
# Embedded Digitized Datasets (extracted directly from arXiv source figures)
# =============================================================================

# Blackburn et al. (arXiv:2310.18302) Fig. 3 (0KL_linecuts_191017.png, Q=(0,K,1), 16 T):
# Columns: [K (r.l.u.), Intensity (cts/s), stat_err (cts/s)]
BLACKBURN_FIG3_CDW_L1 = np.array([
    [1.6366, 6.897, 0.232], [1.6407, 6.531, 0.348], [1.6462, 6.368, 0.215],
    [1.6558, 6.204, 0.232], [1.6677, 6.761, 0.315], [1.6753, 7.131, 0.215],
    [1.6792, 7.599, 0.215], [1.6832, 15.278, 0.315], [1.6869, 20.409, 0.364],
    [1.6908, 8.505, 0.232], [1.6966, 7.390, 0.298], [1.7044, 6.831, 0.265],
    [1.7102, 7.279, 0.215], [1.7182, 6.980, 0.232], [1.7256, 7.204, 0.215],
    [1.7372, 7.596, 0.232],
])

# Blackburn et al. (arXiv:2310.18302) Fig. 4 (8panel_data_figure_cropped.png):
# PDW panel frame [1.7925, 1.8925] +/- 0.0005 r.l.u. (exact half-width W = 0.0500 r.l.u.).
# Columns: [K (r.l.u.), plotted 16 T counts/1000 mon (shifted +30 cts)]
BLACKBURN_FIG4_KPDW_L1 = np.array([
    [1.7955, 38.24], [1.8000, 38.27], [1.8045, 38.96], [1.8110, 38.90],
    [1.8165, 38.74], [1.8200, 39.03], [1.8240, 39.03], [1.8280, 38.93],
    [1.8320, 38.58], [1.8360, 38.93], [1.8395, 38.71], [1.8440, 38.96],
    [1.8475, 38.81], [1.8515, 38.77], [1.8550, 38.96], [1.8590, 39.21],
    [1.8630, 38.81], [1.8670, 38.55], [1.8705, 38.96], [1.8745, 39.21],
    [1.8785, 38.55], [1.8825, 38.84], [1.8860, 38.77], [1.8890, 39.25],
])

# Blackburn et al. Fig. 4 top-right panel (H, 0, 0.5) 16 T total 2D a-CDW peak:
BLACKBURN_FIG4_HCDW_L05 = np.array([
    [1.6400, 61.44], [1.6450, 61.32], [1.6495, 61.32], [1.6545, 61.07],
    [1.6600, 60.31], [1.6645, 59.31], [1.6700, 58.56], [1.6750, 58.47],
    [1.6795, 58.06], [1.6845, 58.81], [1.6940, 64.37], [1.7025, 56.55],
    [1.7105, 54.04], [1.7150, 52.16], [1.7200, 51.54], [1.7250, 50.87],
    [1.7295, 50.28],
])

# Blackburn et al. (arXiv:2310.18302) Fig. 6 (H0L_spike_check_diff_only.png):
# Q = (h, 0, 0.4), (16 T - 0 T) difference with explicit error bars (60 points).
BLACKBURN_FIG6_H04_DIFF = np.array([
    [1.6400,  0.100, 0.401], [1.6451,  0.440, 0.322], [1.6499, -0.033, 0.251],
    [1.6549,  0.276, 0.372], [1.6599,  0.297, 0.243], [1.6650, -0.163, 0.322],
    [1.6701,  0.084, 0.272], [1.6750,  0.861, 0.351], [1.6801,  0.532, 0.301],
    [1.6849,  2.757, 0.351], [1.6901,  4.353, 0.358], [1.6949,  6.481, 0.358],
    [1.7000,  5.190, 0.351], [1.7051,  3.065, 0.315], [1.7099,  1.081, 0.222],
    [1.7150,  0.845, 0.193], [1.7199,  0.124, 0.279], [1.7251, -0.395, 0.286],
    [1.7299,  0.121, 0.251], [1.7350,  0.764, 0.258], [1.7401, -0.194, 0.222],
    [1.7447,  0.251, 0.208], [1.7501, -0.053, 0.243], [1.7553,  0.330, 0.286],
    [1.7598, -0.077, 0.293], [1.7651, -0.192, 0.251], [1.7700,  0.107, 0.236],
    [1.7750, -0.449, 0.208], [1.7795,  0.081, 0.229], [1.7854,  0.277, 0.258],
    [1.7901, -0.265, 0.193], [1.7950,  0.119, 0.243], [1.8050,  0.182, 0.208],
    [1.8100, -0.340, 0.236], [1.8152, -0.210, 0.200], [1.8197, -0.320, 0.258],
    [1.8251, -0.245, 0.265], [1.8298,  0.207, 0.243], [1.8351, -0.087, 0.243],
    [1.8398,  0.264, 0.215], [1.8449,  0.498, 0.258], [1.8504,  0.193, 0.279],
    [1.8550, -0.444, 0.243], [1.8601,  0.117, 0.322], [1.8650,  0.179, 0.193],
    [1.8701, -0.614, 0.200], [1.8747, -0.008, 0.286], [1.8796,  0.007, 0.200],
    [1.8852,  0.182, 0.301], [1.8900,  1.003, 0.315], [1.8950,  0.156, 0.251],
    [1.9000, -0.241, 0.415], [1.9049,  0.114, 0.272], [1.9102,  0.288, 0.208],
    [1.9149,  0.192, 0.458], [1.9198, -0.056, 0.215], [1.9252, -0.259, 0.308],
    [1.9299,  0.068, 0.251], [1.9347,  0.075, 0.308], [1.9400,  0.217, 0.286],
])

# Edkins et al. (arXiv:1802.04673) Fig. 5A-D exact vector-extracted STM data
# (30 discrete markers per panel in q in [0.065, 0.355], minus plotted gray curve)
EDKINS_FIG5_DATA = {
    "A": np.array([  # +30 meV, (0,1)
        [0.0677,  92.2], [0.0773,   1.5], [0.0870,  61.1], [0.0967, -75.4],
        [0.1063, 215.7], [0.1160, 126.8], [0.1256, 320.7], [0.1353, 195.8],
        [0.1449,  66.3], [0.1546, 297.1], [0.1643,   5.2], [0.1739,  41.6],
        [0.1831,  63.3], [0.1932, 208.2], [0.2029, 201.7], [0.2125, 307.3],
        [0.2222, 207.0], [0.2319, 288.0], [0.2415, 406.2], [0.2512, 195.8],
        [0.2608, 253.5], [0.2705, 302.9], [0.2801, 169.7], [0.2898,  69.4],
        [0.2995,  23.8], [0.3091,  10.5], [0.3188,   9.8], [0.3284, -33.1],
        [0.3381, -41.1], [0.3477, -39.6],
    ]),
    "B": np.array([  # +30 meV, (1,0)
        [0.0677, -193.7], [0.0774, -53.9], [0.0871,  88.3], [0.0967, 257.7],
        [0.1064,  480.3], [0.1160, 269.4], [0.1257, 246.3], [0.1353, 277.8],
        [0.1450,  170.3], [0.1547, 230.2], [0.1643,  53.1], [0.1740,  55.5],
        [0.1837,   17.5], [0.1932, 109.1], [0.2029, 380.7], [0.2126, 463.6],
        [0.2223,  273.1], [0.2319, 423.6], [0.2417, 333.5], [0.2512, 346.0],
        [0.2609,  255.0], [0.2705, 167.6], [0.2802, 209.5], [0.2898,  61.3],
        [0.2995,    0.5], [0.3092, -16.7], [0.3188, -13.5], [0.3285, -24.2],
        [0.3385,  -22.5], [0.3478, -27.4],
    ]),
    "C": np.array([  # -30 meV, (0,1)
        [0.0676,  -2.9], [0.0773, -141.2], [0.0869, 162.9], [0.0966, -117.1],
        [0.1063, 341.9], [0.1159,  190.7], [0.1256, 304.3], [0.1352,  308.2],
        [0.1449, 143.1], [0.1546,  342.8], [0.1642, 130.4], [0.1739,  114.5],
        [0.1835, 211.4], [0.1932,  267.6], [0.2028, 185.8], [0.2125,  390.5],
        [0.2222, 299.7], [0.2318,  268.0], [0.2415, 399.5], [0.2511,  257.9],
        [0.2608, 272.8], [0.2705,  346.2], [0.2801, 220.7], [0.2898,  144.1],
        [0.2994, 128.9], [0.3091,   96.6], [0.3187,  34.5], [0.3284,   20.9],
        [0.3381,   8.5], [0.3477,   12.8],
    ]),
    "D": np.array([  # -30 meV, (1,0)
        [0.0674, -270.0], [0.0771, -55.6], [0.0867, 183.1], [0.0964, 269.0],
        [0.1061,  643.8], [0.1157, 356.4], [0.1258, 344.8], [0.1350, 341.6],
        [0.1447,  250.9], [0.1544, 229.8], [0.1640, 144.3], [0.1738,  99.6],
        [0.1833,  105.7], [0.1930, 123.6], [0.2028, 338.5], [0.2123, 380.5],
        [0.2220,  205.6], [0.2319, 405.0], [0.2413, 339.0], [0.2510, 447.7],
        [0.2606,  320.5], [0.2703, 241.9], [0.2799, 253.0], [0.2896, 178.0],
        [0.2991,  102.1], [0.3089,  36.3], [0.3186,   4.1], [0.3282,   6.0],
        [0.3379,    5.8], [0.3479,   9.3],
    ]),
}


# =============================================================================
# BLOCK 1: Intrabilayer Quadrature vs Independent-CDW & c-Axis Transfer Matrix
# =============================================================================
def verify_block1():
    print("=" * 78)
    print("BLOCK 1: Intrabilayer Quadrature (Composite CDW) vs Independent CDW & Stacking")
    print("=" * 78)

    def F2P_sq(L, dc):
        return 4.0 * np.sin(np.pi * L * dc) ** 2

    def F1P_quad_sq(L, dc, s):
        return 2.0 * (1.0 - s * np.sin(2.0 * np.pi * L * dc))

    def F1P_inphase_sq(L, dc):
        return 4.0 * np.cos(np.pi * L * dc) ** 2

    for dc in (YBCO_D_OVER_C, BI_D_OVER_C):
        for L in (0.0, 0.5, 1.0, -1.0, 2.0, 2.31, 4.5):
            z_p, z_m = 0.5 + 0.5 * dc, 0.5 - 0.5 * dc
            f2_dir = abs(np.exp(2j * np.pi * L * z_p) - np.exp(2j * np.pi * L * z_m)) ** 2
            f1_in = abs(np.exp(2j * np.pi * L * z_p) + np.exp(2j * np.pi * L * z_m)) ** 2
            assert abs(f2_dir - F2P_sq(L, dc)) < 1e-13
            assert abs(f1_in - F1P_inphase_sq(L, dc)) < 1e-13
            for s in (+1, -1):
                f1_dir = abs(1j * s * np.exp(2j * np.pi * L * z_p) + np.exp(2j * np.pi * L * z_m)) ** 2
                assert abs(f1_dir - F1P_quad_sq(L, dc, s)) < 1e-13
            assert abs(0.5 * (F1P_quad_sq(L, dc, +1) + F1P_quad_sq(L, dc, -1)) - 2.0) < 1e-13

    for s in (+1, -1):
        rho_p, rho_m = 1j * s, 1.0
        rho_e = (rho_p + rho_m) / np.sqrt(2.0)
        rho_o = (rho_p - rho_m) / np.sqrt(2.0)
        assert abs(abs(rho_e) ** 2 - 1.0) < 1e-14
        assert abs(abs(rho_o) ** 2 - 1.0) < 1e-14

    ybco_f2_1 = F2P_sq(1.0, YBCO_D_OVER_C)
    ybco_f2_05 = F2P_sq(0.5, YBCO_D_OVER_C)
    ybco_f1_p1 = F1P_quad_sq(1.0, YBCO_D_OVER_C, +1)
    ybco_f1_m1 = F1P_quad_sq(1.0, YBCO_D_OVER_C, -1)
    ybco_f1_in_1 = F1P_inphase_sq(1.0, YBCO_D_OVER_C)
    ybco_f1_in_0 = F1P_inphase_sq(0.0, YBCO_D_OVER_C)

    print(f"YBCO d/c = {YBCO_D_OVER_C:.5f} (d = {YBCO_D_OVER_C * YBCO_C:.3f} A):")
    print(f"  [Composite-CDW quadrature] |F_bi^2P(0)|^2 = 0, |F_bi^1P(0)|^2 = 2 (50/50 B1+B3)")
    print(f"    |F_bi^2P(1)|^2 = {ybco_f2_1:.4f}, |F_bi^2P(0.5)|^2 = {ybco_f2_05:.4f}")
    print(f"    Chiral s=+1 at L=+1: {ybco_f1_p1:.4f} ({ybco_f2_1/ybco_f1_p1:.1f}x below 2P), Friedel ratio = {ybco_f1_p1/ybco_f1_m1:.4f}")
    print(f"    Domain-avg ratio F1P/F2P: L=1 -> {2.0/ybco_f2_1:.4f}; L=0.5 -> {2.0/ybco_f2_05:.4f}")
    print(f"  [Independent-CDW alternatives]")
    print(f"    In-phase 1P (100% B3): |F(0)|^2 = {ybco_f1_in_0:.4f}, |F(1)|^2 = {ybco_f1_in_1:.4f}, node at L = {1.0/(2*YBCO_D_OVER_C):.2f}")
    print(f"    Antiphase 1P (100% B1): |F(0)|^2 = 0.0000 (forbidden), |F(1)|^2 = {ybco_f2_1:.4f} (2x B1 vs quadrature)")

    bi_node_L = 1.0 / (2.0 * BI_D_OVER_C)
    bi_quad_max_L = 1.0 / (4.0 * BI_D_OVER_C)
    print(f"Bi-2212 d/c = {BI_D_OVER_C:.5f} (d = {BI_D:.2f} A, c = {BI_C:.2f} A):")
    print(f"  In-phase 1P node L_node = {bi_node_L:.2f} (at L=4.5: |F_in|^2 = {F1P_inphase_sq(4.5, BI_D_OVER_C):.4f}, |F_anti|^2 = {F2P_sq(4.5, BI_D_OVER_C):.4f})")
    print(f"  Quadrature 1P chiral max L_max = {bi_quad_max_L:.2f}; |F_bi^2P(2.0)|^2 = {F2P_sq(2.0, BI_D_OVER_C):.4f}")

    def S_c(L, lam):
        return (1.0 - abs(lam) ** 2) / (1.0 + abs(lam) ** 2 - 2.0 * np.real(lam * np.exp(2j * np.pi * L)))

    for p0, eta0, chi in [(0.0, 0.0, 0.0), (0.0, 0.0, 0.7), (0.95, 0.0, 0.0), (0.95, -0.7, 0.0), (0.90, 0.5, 0.3)]:
        lam2 = 2.0 * p0 - 1.0
        lam1 = p0 * eta0 + 1j * (1.0 - p0) * chi
        if abs(lam2) < 1.0:
            i2, _ = quad(lambda L: S_c(L, lam2), 0.0, 1.0, epsabs=1e-12, epsrel=1e-12)
            assert abs(i2 - 1.0) < 1e-11
        i1, _ = quad(lambda L: S_c(L, lam1), 0.0, 1.0, epsabs=1e-12, epsrel=1e-12)
        assert abs(i1 - 1.0) < 1e-11

    assert all(abs(S_c(L, 0.0) - 1.0) < 1e-14 for L in np.linspace(0, 1, 21))
    L_fine = np.linspace(0, 1, 4001)
    assert abs(L_fine[np.argmax(S_c(L_fine, 0.7j))] - 0.75) < 1e-3
    assert abs(L_fine[np.argmax(S_c(L_fine, -0.7j))] - 0.25) < 1e-3
    S1_L1_shift = S_c(1.0, -0.7)
    assert abs(S1_L1_shift - 0.3 / 1.7) < 1e-14

    R_L_vino_655 = np.sqrt(2.0 * np.pi) * 84.0 / YBCO_C
    R_L_vino_667 = np.sqrt(2.0 * np.pi) * 88.0 / YBCO_C
    R_L_blkb_667 = np.sqrt(2.0 * np.pi) * 47.0 / YBCO_C
    R_L_2D_ybco  = np.sqrt(2.0 * np.pi) * 8.0  / YBCO_C

    vol_ratio_655 = (275.0 * 274.0 * 84.0) / (40.0 * 75.0 * 8.0)
    obs_ratio_655 = (10000.0 / 116.0) / (1.1 / 3.1)
    assert abs(vol_ratio_655 / obs_ratio_655 - 1.0) < 0.09

    print("Exact 3D-peak to flat-2D-L-rod dilution R_L = sqrt(2 pi) * xi_L / c:")
    print(f"  Vinograd YBCO_6.55 (xi_L=84 A): R_L = {R_L_vino_655:.3f}x  [L=1/2 shift eta0=-0.7 at L=-1: {R_L_vino_655/S1_L1_shift:.2f}x]")
    print(f"  Vinograd YBCO_6.67 (xi_L=88 A): R_L = {R_L_vino_667:.3f}x")
    print(f"  Blackburn/Chang YBCO_6.67 (xi_L=47 A): R_L = {R_L_blkb_667:.3f}x")
    print(f"  YBCO 2D CDW (xi_L=8 A): R_L = {R_L_2D_ybco:.3f}x")
    print(f"  Vinograd Table II 3D/2D volume check: {vol_ratio_655:.1f} vs observed {obs_ratio_655:.1f} (agree within 8.5%)")
    return {
        "R_L_vino_655": R_L_vino_655,
        "R_L_blkb_667": R_L_blkb_667,
        "R_L_2D_ybco": R_L_2D_ybco,
        "S1_L1_shift": S1_L1_shift,
    }


# =============================================================================
# BLOCK 2: Vortex-Halo Models, Range of Validity & Physical H_c2 Field Dome
# =============================================================================
def verify_block2():
    print("\n" + "=" * 78)
    print("BLOCK 2: Meron ODE, Edkins Fig. 5 Calibration, Validity Range & H_c2=50-150 T Dome")
    print("=" * 78)

    def ode_nlsm(t, y):
        return np.vstack([y[1], 0.5 * (1.0 - np.exp(2.0 * t)) * np.sin(2.0 * y[0])])

    def bc_inf(ya, yb):
        return np.array([ya[1] - ya[0], yb[0] - np.pi / 2.0])

    def bc_ws(ya, yb):
        return np.array([ya[1] - ya[0], yb[1]])

    # 2A. Isolated meron ODE (Wang et al. 2018 Eq. 17) & Dai profiles
    t_grid = np.linspace(-8.0, 2.5, 1000)
    sol_inf = solve_bvp(
        ode_nlsm, bc_inf, t_grid,
        np.vstack([(np.pi / 2.0) * np.tanh(np.exp(t_grid)),
                   (np.pi / 2.0) * np.exp(t_grid) / np.cosh(np.exp(t_grid)) ** 2]),
        tol=1e-10, max_nodes=20000,
    )
    assert sol_inf.success
    t_f = np.linspace(-8.0, 2.5, 3000)
    r_f = np.exp(t_f)
    alpha_f = sol_inf.sol(t_f)[0]
    dalpha_f = sol_inf.sol(t_f)[1]
    res_max = float(np.max(np.abs(
        np.gradient(dalpha_f, t_f)[5:-5] - 0.5 * (1.0 - np.exp(2.0 * t_f[5:-5])) * np.sin(2.0 * alpha_f[5:-5])
    )))
    assert res_max < 1e-5
    c0_slope = float(alpha_f[0] / r_f[0])

    F1P_meron = 0.5 * np.sin(2.0 * alpha_f)
    F2P_meron = np.cos(alpha_f) ** 2

    # Exact Derrick virial identity: int d^2r cos^2(alpha) = pi * r_0^2
    A_2P_virial = float(2.0 * np.pi * np.trapezoid(F2P_meron * r_f ** 2, t_f))
    assert abs(A_2P_virial / np.pi - 1.0) < 1e-4
    # Isolated meron boundary amplitudes at r/r_0 = 2.0 and 2.5
    p_at_20 = float(np.cos(sol_inf.sol(np.log(2.0))[0]))
    p_at_25 = float(np.cos(sol_inf.sol(np.log(2.5))[0]))
    print(f"Isolated meron ODE solved: max residual = {res_max:.2e}, core slope c0 = {c0_slope:.6f}")
    print(f"  Derrick virial identity verified: int d^2r F_2P = {A_2P_virial/np.pi:.6f} * pi * r_0^2 (exact = 1)")
    print(f"  Isolated single-halo boundary amplitude sqrt(2)|Delta_P|: at 2.5 r_0 = {p_at_25:.4f}, at 2.0 r_0 = {p_at_20:.4f}")

    q_arr = np.linspace(0.0, 6.0, 601)

    def hankel_analysis(F1P, F2P, name):
        G2P = np.array([2.0 * np.pi * np.trapezoid(F2P * j0(q * r_f) * r_f ** 2, t_f) for q in q_arr])
        G1P_s = np.array([2.0 * np.pi * np.trapezoid(F1P * j0(q * r_f) * r_f ** 2, t_f) for q in q_arr])
        G1P_d = np.array([2.0 * np.pi * np.trapezoid(F1P * j1(q * r_f) * r_f ** 2, t_f) for q in q_arr])
        assert abs(G1P_d[0]) < 1e-15

        ir_2p = 2.0 * np.pi * np.trapezoid(F2P ** 2 * r_f ** 2, t_f)
        iq_2p = np.trapezoid(G2P ** 2 * q_arr, q_arr) / (2.0 * np.pi)
        ir_1s = 2.0 * np.pi * np.trapezoid(F1P ** 2 * r_f ** 2, t_f)
        iq_1s = np.trapezoid(G1P_s ** 2 * q_arr, q_arr) / (2.0 * np.pi)
        ir_1d = np.pi * np.trapezoid(F1P ** 2 * r_f ** 2, t_f)
        iq_1d = np.trapezoid(0.5 * G1P_d ** 2 * q_arr, q_arr) / (2.0 * np.pi)
        assert abs(iq_2p / ir_2p - 1.0) < 5e-3
        assert abs(iq_1s / ir_1s - 1.0) < 5e-3
        assert abs(iq_1d / ir_1d - 1.0) < 5e-3

        def find_hwhm(arr):
            half = 0.5 * arr[0]
            idx = int(np.where(arr <= half)[0][0])
            x0, x1 = q_arr[idx - 1], q_arr[idx]
            y0, y1 = arr[idx - 1], arr[idx]
            return x0 + (half - y0) * (x1 - x0) / (y1 - y0)

        h1 = find_hwhm(np.abs(G1P_s))
        h2 = find_hwhm(np.abs(G2P))
        q_star = float(q_arr[np.argmax(G1P_d ** 2)])
        sup_locked = float(np.max(G1P_d ** 2) / (G1P_s[0] ** 2))
        sup_rand = 0.5 * sup_locked
        print(f"  [{name}] Amp HWHM 1P_s={h1:.3f}/r0, 2P={h2:.3f}/r0 (ratio {h2/h1:.3f}); q*={q_star:.3f}/r0; dip supp locked={1/sup_locked:.2f}x, rand={1/sup_rand:.2f}x")
        return {"h1": h1, "h2": h2, "q_star": q_star, "sup_locked": sup_locked, "sup_rand": sup_rand, "G1P_d": G1P_d, "G1P_s": G1P_s, "G2P": G2P}

    m_meron = hankel_analysis(F1P_meron, F2P_meron, "Wang O(3) Meron")
    dp = np.exp(1.0 - np.sqrt(r_f ** 2 + 1.0))
    hankel_analysis(np.tanh(r_f / 0.5) * dp, dp ** 2, "Dai (xi_0/xi_P=0.5)")
    hankel_analysis(np.tanh(r_f / 0.3) * dp, dp ** 2, "Dai (xi_0/xi_P=0.3)")

    # 2B. Dipolar 2D-Gaussian merge threshold
    k_iso = np.linspace(0.0, 15.0, 601)
    G1d_iso = np.array([2.0 * np.pi * np.trapezoid(F1P_meron * j1(k * r_f) * r_f ** 2, t_f) for k in k_iso])
    G2_iso = np.array([2.0 * np.pi * np.trapezoid(F2P_meron * j0(k * r_f) * r_f ** 2, t_f) for k in k_iso])
    w_merge, hwhm_merge = None, None
    for w in np.linspace(0.30, 1.00, 36):
        u = np.linspace(-3.5 * w, 3.5 * w, 35)
        wx = np.exp(-0.5 * (u / w) ** 2); wx /= np.sum(wx)
        DX, DY = np.meshgrid(u, u); W2 = np.outer(wx, wx)
        p_test = [np.sqrt(np.sum(W2 * 0.5 * np.interp(np.sqrt((ki - DX) ** 2 + DY ** 2), k_iso, G1d_iso) ** 2)) for ki in (0.0, 0.05, 0.15)]
        if p_test[0] >= p_test[1] and p_test[0] >= p_test[2]:
            kx_f = np.linspace(0.0, 5.0, 201)
            pf = np.array([np.sqrt(np.sum(W2 * 0.5 * np.interp(np.sqrt((ki - DX) ** 2 + DY ** 2), k_iso, G1d_iso) ** 2)) for ki in kx_f])
            w_merge = float(w)
            hwhm_merge = float(kx_f[np.where(pf <= 0.5 * pf[0])[0][0]])
            break
    assert w_merge is not None
    print(f"Dipolar ring 2D-Gaussian merge threshold: w_crit = sigma_res*r_0 = {w_merge:.2f} ({w_merge/m_meron['q_star']:.2f} q*), merged HWHM = {hwhm_merge:.3f}/r_0 ({hwhm_merge/m_meron['h1']:.2f}x wider than m=0)")

    # 2C. Direct fits to the 120 vector-extracted STM markers of Edkins Fig. 5A-D (B = 8.25 T)
    j1p_1 = float(jnp_zeros(1, 1)[0])
    assert abs(j1p_1 - 1.8411837813406593) < 1e-12
    # Exact algebraic minimal-coupling enhancement factor in O(3) NLSM:
    #   (1/r - r/R^2)^2 sin^2(a) + (r/R^2)^2 cos^2(a) = (1/r^2 - 2/R^2) sin^2(a) + r^2/R^4
    #   => r_eff^{-2}(B) = r_0^{-2} + 2/R_WS^2
    #   => bifurcation shifts from (R/r_0)^2 = j1p^2 to (R/r_0)^2 = j1p^2 - 2 (factor 2.4389x)
    gauge_shift_factor = (j1p_1 ** 2) / (j1p_1 ** 2 - 2.0)
    assert abs(gauge_shift_factor - 2.438890) < 1e-5
    rlu_to_invA = 2.0 * np.pi / BI_A
    R_WS_825_A = 10.0 * np.sqrt(PHI0_T_NM2 / (np.pi * 8.25))  # 89.321 A

    def m_2g(q, A1, q1, s1, A2, q2, s2):
        return A1 * np.exp(-0.5 * ((q - q1) / s1) ** 2) + A2 * np.exp(-0.5 * ((q - q2) / s2) ** 2)

    rss_2g_tot = 0.0
    amps_2g, wrat_2g, int2d_2g, r0_2q_only = [], [], [], []
    for p in ("A", "B", "C", "D"):
        qm, ym = EDKINS_FIG5_DATA[p][:, 0], EDKINS_FIG5_DATA[p][:, 1]
        pg, _ = curve_fit(m_2g, qm, ym, p0=[300, 0.122, 0.020, 350, 0.235, 0.038],
                          bounds=([0, 0.09, 0.005, 0, 0.20, 0.01], [1000, 0.15, 0.06, 1000, 0.27, 0.08]))
        rss_2g_tot += float(np.sum((ym - m_2g(qm, *pg)) ** 2))
        a_rat = pg[0] / pg[3]
        w_rat = pg[5] / pg[2]
        amps_2g.append(a_rat); wrat_2g.append(w_rat); int2d_2g.append((a_rat ** 2) / (w_rat ** 2))
        m2 = qm >= 0.175
        p2o, _ = curve_fit(lambda q, c2, q2, r0: c2 * np.interp(np.abs(q - q2) * rlu_to_invA * r0, k_iso, np.abs(G2_iso)),
                           qm[m2], ym[m2], p0=[350 / G2_iso[0], 0.235, 22.0], bounds=([0, 0.20, 5.0], [500, 0.27, 60.0]))
        r0_2q_only.append(p2o[2])

    amps_2g = np.array(amps_2g); wrat_2g = np.array(wrat_2g); int2d_2g = np.array(int2d_2g); r0_2q_only = np.array(r0_2q_only)
    rms_2g = np.sqrt(rss_2g_tot / 120.0)
    r0_2q_mean, r0_2q_sem = float(np.mean(r0_2q_only)), float(np.std(r0_2q_only, ddof=1) / 2.0)
    print(f"\nEdkins Fig. 5A-D vector-extracted benchmark (120 pts across 4 panels, B=8.25 T, R_WS={R_WS_825_A:.2f} A):")
    print(f"  Unconstrained 2-Gauss (24 params): RMS={rms_2g:.2f} (RSS={rss_2g_tot/1e5:.3f}e5)")
    print(f"    mean |A1P/A2P|={amps_2g.mean():.3f}+/-{amps_2g.std(ddof=1)/2:.3f}, mean pwr={(amps_2g**2).mean():.3f}, mean s2/s1={wrat_2g.mean():.2f}+/-{wrat_2g.std(ddof=1)/2:.2f}, 2D-int={int2d_2g.mean():.4f}+/-{int2d_2g.std(ddof=1)/2:.4f}")
    print(f"  Independent 2Q_P-only non-dipolar anchor (isolated meron): r_0 = {r0_2q_mean:.2f} +/- {r0_2q_sem:.2f} A")

    # Exact gauge-invariant Wigner-Seitz O(3) NLSM Hankel transforms at B = 8.25 T
    # with minimal coupling A = (1/2) B r theta_hat => r_eff^{-2} = r_0^{-2} + 2 / R_WS^2
    k_ws = np.linspace(0.0, 15.0, 401)
    gi_cache = {}

    def get_gi_ws_825(r0_A):
        key = round(float(r0_A), 3)
        if key in gi_cache:
            return gi_cache[key]
        r_eff = r0_A / np.sqrt(1.0 + 2.0 * (r0_A / R_WS_825_A) ** 2)
        R_dim = R_WS_825_A / r_eff
        b_eff = (j1p_1 / R_dim) ** 2
        t_g = np.linspace(-7.0, np.log(R_dim), 250)
        sc = np.sqrt(max(0.05, 1.0 - b_eff))
        y0 = np.vstack([(np.pi / 2.0) * sc * np.tanh(np.exp(t_g)),
                        (np.pi / 2.0) * sc * np.exp(t_g) / np.cosh(np.exp(t_g)) ** 2])
        sol = solve_bvp(ode_nlsm, bc_ws, t_g, y0, tol=1e-8, max_nodes=6000)
        assert sol.success
        t_e = np.linspace(-7.0, np.log(R_dim), 1000)
        r_e = np.exp(t_e)  # units of r_eff
        a_e = sol.sol(t_e)[0]
        f1 = 0.5 * np.sin(2.0 * a_e)
        f2 = np.cos(a_e) ** 2
        scale = r_eff / r0_A
        G2 = np.array([2.0 * np.pi * np.trapezoid(f2 * j0(k * scale * r_e) * (scale * r_e) ** 2, t_e) for k in k_ws])
        G1s = np.array([2.0 * np.pi * np.trapezoid(f1 * j0(k * scale * r_e) * (scale * r_e) ** 2, t_e) for k in k_ws])
        G1d = np.array([2.0 * np.pi * np.trapezoid(f1 * j1(k * scale * r_e) * (scale * r_e) ** 2, t_e) for k in k_ws])
        gi_cache[key] = (r_eff, b_eff, float(np.sin(a_e[-1])), G2, G1s, G1d)
        return gi_cache[key]

    qs_all = [EDKINS_FIG5_DATA[p][:, 0] for p in ("A", "B", "C", "D")]
    ys_all = [EDKINS_FIG5_DATA[p][:, 1] for p in ("A", "B", "C", "D")]
    q1_init = [0.129, 0.117, 0.129, 0.115]
    q2_init = [0.237, 0.231, 0.234, 0.238]

    def eval_edkins_gi(r0_A, mode, W_rlu=0.0, conv="gauss2d"):
        r_eff, b_eff, dR, G2, G1s, G1d = get_gi_ws_825(r0_A)

        def prof(dq, tab, is_dip=False):
            kx = np.abs(dq) * rlu_to_invA * r0_A
            if W_rlu <= 1e-6:
                return np.interp(kx, k_ws, np.abs(tab)) / (np.sqrt(2.0) if is_dip else 1.0)
            if conv == "strip":
                ky = np.linspace(-W_rlu * rlu_to_invA * r0_A, W_rlu * rlu_to_invA * r0_A, 37)
                g = np.interp(np.sqrt(kx[:, None] ** 2 + ky[None, :] ** 2), k_ws, tab)
                return np.sqrt(np.mean((0.5 if is_dip else 1.0) * g ** 2, axis=1))
            s = W_rlu * rlu_to_invA * r0_A
            u = np.linspace(-3.0 * s, 3.0 * s, 17)
            wx = np.exp(-0.5 * (u / s) ** 2); wx /= np.sum(wx)
            DX, DY = np.meshgrid(u, u); W2 = np.outer(wx, wx)
            return np.array([np.sqrt(np.sum(W2 * (0.5 if is_dip else 1.0) * np.interp(np.sqrt((ki - DX) ** 2 + DY ** 2), k_ws, tab) ** 2)) for ki in kx])

        rss_tot, C_list = 0.0, []
        for idx in range(4):
            q, y = qs_all[idx], ys_all[idx]

            def obj_p(qp):
                q1, q2 = qp
                if not (0.09 <= q1 <= 0.155 and 0.20 <= q2 <= 0.27):
                    return 1e15
                p1 = prof(q - q1, G1s if mode == "s" else G1d, is_dip=(mode == "d"))
                p2 = prof(q - q2, G2, is_dip=False)
                X = np.column_stack([p1, p2])
                c, *_ = np.linalg.lstsq(X, y, rcond=None)
                c = np.maximum(c, 0.0)
                return float(np.sum((y - X @ c) ** 2))

            res = minimize(obj_p, [q1_init[idx], q2_init[idx]], method="Nelder-Mead", options={"xatol": 2e-4, "fatol": 5e-2})
            q1, q2 = res.x
            p1 = prof(q - q1, G1s if mode == "s" else G1d, is_dip=(mode == "d"))
            p2 = prof(q - q2, G2, is_dip=False)
            X = np.column_stack([p1, p2])
            c, *_ = np.linalg.lstsq(X, y, rcond=None)
            c = np.maximum(c, 0.0)
            rss_tot += float(np.sum((y - X @ c) ** 2))
            C_list.append(float((c[0] / c[1]) ** 2))
        return r_eff, b_eff, dR, np.sqrt(rss_tot / 120.0), rss_tot, float(np.mean(C_list)), float(np.std(C_list, ddof=1) / 2.0)

    print("\nSelf-consistent Gauge-Invariant Wigner-Seitz fits to Edkins Fig. 5A-D (B = 8.25 T):")
    print(f"  Minimal-coupling NLSM bifurcation shift (A=0 -> A=0.5 B r theta_hat): {gauge_shift_factor:.4f}x")
    fit_results = {}
    for key, lbl, mode, W, conv, r0_scan in [
        ("m0",      "Model B : Non-dipolar m=0 (W=0)",       "s", 0.0,    "gauss2d", np.linspace(20.0, 24.5, 10)),
        ("dip_0",   "Model A1: Dipolar m=1 (W=0 exact 1D)",  "d", 0.0,    "gauss2d", np.linspace(28.5, 34.5, 13)),
        ("dip_fov", "Model A2: Dipolar m=1 (W=0.0059 FOV)",  "d", 0.0059, "gauss2d", np.linspace(29.0, 35.0, 13)),
        ("dip_str", "Model A3: Dipolar m=1 (W=0.015 strip)", "d", 0.015,  "strip",   np.linspace(28.0, 34.0, 13)),
    ]:
        scanned = [(r0, eval_edkins_gi(r0, mode, W, conv)) for r0 in r0_scan]
        r0_b, best_out = min(scanned, key=lambda t: t[1][4])
        r_eff, b_eff, dR, rms, rss, Cg, sCg = best_out
        sig2 = rss / (120.0 - 17.0)
        in1 = [x for x, o in scanned if o[4] <= rss + sig2]
        dr0 = max(0.5, 0.5 * (max(in1) - min(in1)))
        # Explicit validity and saturation scales (NOT physical H_c2!):
        B_dil = PHI0_T_NM2 / (np.pi * (2.5 * r0_b / 10.0) ** 2)   # R_WS = 2.5 r_0
        B_ov  = PHI0_T_NM2 / (np.pi * (2.0 * r0_b / 10.0) ** 2)   # R_WS = 2.0 r_0
        B_sat = PHI0_T_NM2 / (np.pi * (r0_b / 10.0) ** 2)         # Phi_0 / (pi r_0^2)
        B_nlsm_gi = PHI0_T_NM2 / (np.pi * (r0_b / 10.0) ** 2 * (j1p_1 ** 2 - 2.0))
        fit_results[key] = {
            "r0": r0_b, "dr0": dr0, "r_eff825": r_eff, "b_eff825": b_eff, "dR825": dR,
            "B_dil": B_dil, "B_ov": B_ov, "B_sat": B_sat, "B_nlsm_gi": B_nlsm_gi,
            "Cg": Cg, "sCg": sCg, "rms": rms, "rss": rss,
        }
        print(f"  {lbl:42s}: r_0={r0_b:5.2f}+/-{dr0:.1f} A (r_eff={r_eff:.2f} A) | B_dil={B_dil:4.1f} T, B_ov={B_ov:4.1f} T, B_sat={B_sat:5.1f} T | B_nlsm(A!=0)={B_nlsm_gi:4.1f} T | Cg={Cg:.3f}+/-{sCg:.3f} | RMS={rms:.2f}")

    daic_0 = 120.0 * np.log(fit_results["dip_0"]["rss"] / fit_results["m0"]["rss"])
    daic_fov = 120.0 * np.log(fit_results["dip_fov"]["rss"] / fit_results["m0"]["rss"])
    daic_str = 120.0 * np.log(fit_results["dip_str"]["rss"] / fit_results["m0"]["rss"])
    print(f"  Model comparison vs m=0 (equal 17 params, n=120): Delta_AIC = +{daic_0:.1f} (W=0), +{daic_fov:.1f} (FOV), +{daic_str:.1f} (strip)")
    assert daic_0 > 30.0 and daic_fov > 15.0

    # 2D. Exact Gauge-Invariant Circular-Cell Ginzburg-Landau d-wave condensate <|Delta_d|^2>(B/H_c2)
    #     ODE in rho = r/xi_0, R = sqrt(2/b): u'' + u'/rho - (1/rho - rho/R^2)^2 u + u - u^3 = 0
    #     Exact Abrikosov bifurcation at B = H_c2 = Phi_0 / (2 pi xi_0^2) (verified analytically & numerically).
    b_gl_grid = np.concatenate([np.linspace(0.02, 0.90, 45), np.linspace(0.91, 0.99, 9)])
    gl_rows = []
    prev_gl = None
    for b in b_gl_grid:
        R_gl = np.sqrt(2.0 / b)

        def ode_gl(t, y):
            r2 = np.exp(2.0 * t)
            cent = (1.0 - r2 / (R_gl ** 2)) ** 2
            return np.vstack([y[1], cent * y[0] - r2 * (y[0] - y[0] ** 3)])

        tg = np.linspace(-7.0, np.log(R_gl), 250)
        r = np.exp(tg)
        if prev_gl is None:
            u0 = np.sqrt(1.0 - b) * np.tanh(r)
            y0 = np.vstack([u0, np.gradient(u0, tg)])
        elif b > 0.70:
            u0 = np.sqrt(2.0 * (1.0 - b)) * (r / R_gl) * np.exp(0.5 * (1.0 - (r / R_gl) ** 2))
            y0 = np.vstack([u0, np.gradient(u0, tg)])
        else:
            y0 = prev_gl.sol(np.minimum(tg, prev_gl.x[-1]))
        sol_gl = solve_bvp(ode_gl, bc_ws, tg, y0, tol=1e-9, max_nodes=8000)
        assert sol_gl.success
        prev_gl = sol_gl
        te = np.linspace(-7.0, np.log(R_gl), 1000)
        re = np.exp(te)
        ue = sol_gl.sol(te)[0]
        avg_u2 = float(2.0 * np.pi * np.trapezoid(ue ** 2 * re ** 2, te) / (np.pi * R_gl ** 2))
        gl_rows.append((b, avg_u2))
    gl_tbl = np.array(gl_rows)
    # Near H_c2, g_GL(b)/(1-b) approaches Abrikosov 1/beta_A (~0.864 on circular cell)
    assert abs(gl_tbl[-1, 1] / (1.0 - gl_tbl[-1, 0]) - 0.864) < 0.005

    def g_gl(b_val):
        if np.ndim(b_val) == 0:
            if b_val >= 1.0:
                return 0.0
            if b_val <= 0.0:
                return 1.0
            return float(np.interp(b_val, np.r_[0.0, gl_tbl[:, 0], 1.0], np.r_[1.0, gl_tbl[:, 1], 0.0]))
        return np.interp(np.asarray(b_val), np.r_[0.0, gl_tbl[:, 0], 1.0], np.r_[1.0, gl_tbl[:, 1], 0.0], left=1.0, right=0.0)

    print("\nExact Gauge-Invariant Circular-Cell GL d-SC condensate <|Delta_d|^2> = g_GL(B/H_c2):")
    for Hc2_T in (50.0, 100.0, 150.0):
        xi0_A = 10.0 * np.sqrt(PHI0_T_NM2 / (2.0 * np.pi * Hc2_T))
        print(f"  H_c2 = {Hc2_T:5.1f} T (xi_0 = {xi0_A:5.2f} A): at 25 T -> B/H_c2 = {25.0/Hc2_T:.3f}, g_GL = {g_gl(25.0/Hc2_T):.4f} (d-SC robust!)")

    # 2E. Dimensionless Wigner-Seitz O(3) NLSM table (for Gauge-Invariant Branch III with exact A != 0)
    b_grid = np.linspace(0.04, 0.99, 96)
    q_dome = np.linspace(0.0, 5.0, 201)
    prev_ws, ws_rows = None, []
    for b_eff in b_grid:
        R_ws = j1p_1 / np.sqrt(b_eff)
        t_g = np.linspace(-7.0, np.log(R_ws), 250)
        if prev_ws is None:
            y0 = np.vstack([(np.pi / 2.0) * np.tanh(np.exp(t_g)),
                            (np.pi / 2.0) * np.exp(t_g) / np.cosh(np.exp(t_g)) ** 2])
        else:
            y0 = prev_ws.sol(np.minimum(t_g, prev_ws.x[-1]))
        sol = solve_bvp(ode_nlsm, bc_ws, t_g, y0, tol=1e-9, max_nodes=6000)
        assert sol.success
        prev_ws = sol
        t_e = np.linspace(-7.0, np.log(R_ws), 1200)
        r_e = np.exp(t_e)
        a_e = sol.sol(t_e)[0]
        f1 = 0.5 * np.sin(2.0 * a_e)
        f2 = np.cos(a_e) ** 2
        area = np.pi * R_ws ** 2
        avg_1d = (np.pi * np.trapezoid(f1 ** 2 * r_e ** 2, t_e)) / area
        G1d = np.array([2.0 * np.pi * np.trapezoid(f1 * j1(q * r_e) * r_e ** 2, t_e) for q in q_dome])
        G1s0 = 2.0 * np.pi * np.trapezoid(f1 * r_e ** 2, t_e)
        G2p0 = 2.0 * np.pi * np.trapezoid(f2 * r_e ** 2, t_e)
        ws_rows.append((
            b_eff, R_ws, avg_1d,
            0.5 * np.max(G1d ** 2) / area,       # 3: I1d_inc / r_eff^2
            (G1s0 ** 2) / area,                  # 4: I1s_inc / r_eff^2
            (G2p0 ** 2) / area,                  # 5: I2p_inc / r_eff^2
            q_dome[np.argmax(G1d ** 2)],         # 6: q*_ring * r_eff
            float(np.sin(a_e[-1])),              # 7: Delta_d(R_WS)
        ))
    ws = np.array(ws_rows)

    # 2F. Revised Bi-2212 Bulk RSXS Predictions across H_c2 in [50, 150] T (ALL THREE physical branches!)
    print("\nRevised Bi-2212 Bulk RSXS Predictions (physical H_c2 in [50, 150] T; NO 25 T extinction):")
    B_scan = np.linspace(1.0, 150.0, 1491)
    rh825_map = {}

    for key, lbl, is_dip in [
        ("dip_0",   "Model A1: Dipolar m=1 (W=0)",       True),
        ("dip_fov", "Model A2: Dipolar m=1 (W=0.0059)",  True),
        ("dip_str", "Model A3: Dipolar m=1 (W=0.015)",   True),
        ("m0",      "Model B : Non-dipolar m=0 (W=0)",   False),
    ]:
        fr = fit_results[key]
        r0_A, Cg, B_sat, B_nlsm_gi = fr["r0"], fr["Cg"], fr["B_sat"], fr["B_nlsm_gi"]
        col_i = 3 if is_dip else 4

        # Reference 8.25 T halo ratio & GI-NLSM quantities
        R825 = R_WS_825_A
        reff825 = r0_A / np.sqrt(1.0 + 2.0 * (r0_A / R825) ** 2)
        beff825 = (j1p_1 * reff825 / R825) ** 2
        I1_825_gi = (reff825 ** 2) * float(np.interp(beff825, ws[:, 0], ws[:, col_i]))
        I2_825_gi = (reff825 ** 2) * float(np.interp(beff825, ws[:, 0], ws[:, 5]))
        rh825 = Cg * (I1_825_gi / I2_825_gi)
        rh825_map[key] = rh825

        # Branch III (Gauge-Invariant Wigner-Seitz O(3) NLSM, exact A != 0) optimum
        B_gi_arr = np.linspace(4.0, 0.98 * B_nlsm_gi, 400)
        R_gi_arr = 10.0 * np.sqrt(PHI0_T_NM2 / (np.pi * B_gi_arr))
        reff_arr = r0_A / np.sqrt(1.0 + 2.0 * (r0_A / R_gi_arr) ** 2)
        beff_arr = (j1p_1 * reff_arr / R_gi_arr) ** 2
        I1_gi_arr = (reff_arr ** 2) * np.interp(beff_arr, ws[:, 0], ws[:, col_i])
        W1_gi_arr = np.interp(beff_arr, ws[:, 0], ws[:, 2])
        Bopt_gi_pk = float(B_gi_arr[np.argmax(I1_gi_arr)])
        Bopt_gi_W = float(B_gi_arr[np.argmax(W1_gi_arr)])
        boost_gi_opt = float(np.max(I1_gi_arr) / I1_825_gi)

        print(f"\n  [{lbl}] r_0={r0_A:.2f} A | B_dil={fr['B_dil']:.1f} T, B_ov={fr['B_ov']:.1f} T, B_sat={B_sat:.1f} T | C_gam={Cg:.3f}, r_h(8.25T)={rh825:.3f}:")
        print(f"    [Branch III: GI-NLSM (A!=0), B_break^(A!=0)={B_nlsm_gi:.1f} T] B_opt(peak)={Bopt_gi_pk:.1f} T ({boost_gi_opt:.2f}x), B_opt(2D-int)={Bopt_gi_W:.1f} T:")
        for B_T in (8.25, 15.0, 25.0, 35.0):
            R_B = 10.0 * np.sqrt(PHI0_T_NM2 / (np.pi * B_T))
            reff_B = r0_A / np.sqrt(1.0 + 2.0 * (r0_A / R_B) ** 2)
            beff_B = (j1p_1 * reff_B / R_B) ** 2
            I1_B = (reff_B ** 2) * float(np.interp(beff_B, ws[:, 0], ws[:, col_i]))
            I2_B = (reff_B ** 2) * float(np.interp(beff_B, ws[:, 0], ws[:, 5]))
            rh_B = Cg * (I1_B / I2_B)
            dR_B = float(np.interp(beff_B, ws[:, 0], ws[:, 7]))
            qstar_rlu = float(np.interp(beff_B, ws[:, 0], ws[:, 6])) / reff_B * BI_A / (2.0 * np.pi)
            eta_lo, eta_hi = (0.15, 0.40) if B_T < 10 else ((0.30, 0.60) if B_T < 20 else (0.45, 0.75))
            qinfo = f", q*={qstar_rlu:.4f} rlu" if is_dip else ""
            boost_B = I1_B / I1_825_gi
            if abs(B_T - 25.0) < 1e-6:
                assert dR_B > 0.80 and boost_B > 1.3 and rh_B * eta_lo > 0.05
            print(f"      B={B_T:5.2f} T (b_eff={beff_B:.3f}, d(R)={dR_B:.3f}): boost={boost_B:.2f}x | r_h={rh_B:.3f} | bulk({eta_lo:.2f}-{eta_hi:.2f})={rh_B*eta_lo:.3f}-{rh_B*eta_hi:.3f}{qinfo}")

        # Branches I & II (Two-Scale Abrikosov GL + Avrami saturation over H_c2 = 50, 100, 150 T)
        for Hc2_T in (50.0, 100.0, 150.0):
            fP_s = 1.0 - np.exp(-B_scan / B_sat)
            gd_s = g_gl(B_scan / Hc2_T)
            I_b1 = fP_s * gd_s
            I_b2 = fP_s * (gd_s ** 2)
            Bopt_1 = float(B_scan[np.argmax(I_b1)])
            Bopt_2 = float(B_scan[np.argmax(I_b2)])
            f8 = 1.0 - np.exp(-8.25 / B_sat)
            g8 = g_gl(8.25 / Hc2_T)
            b1_opt = float(np.max(I_b1) / (f8 * g8))
            b2_opt = float(np.max(I_b2) / (f8 * g8 ** 2))

            f15, g15 = 1.0 - np.exp(-15.0 / B_sat), g_gl(15.0 / Hc2_T)
            f25, g25 = 1.0 - np.exp(-25.0 / B_sat), g_gl(25.0 / Hc2_T)
            f35, g35 = 1.0 - np.exp(-35.0 / B_sat), g_gl(35.0 / Hc2_T)
            b1_15, b2_15 = (f15 * g15) / (f8 * g8), (f15 * g15 ** 2) / (f8 * g8 ** 2)
            b1_25, b2_25 = (f25 * g25) / (f8 * g8), (f25 * g25 ** 2) / (f8 * g8 ** 2)
            b1_35, b2_35 = (f35 * g35) / (f8 * g8), (f35 * g35 ** 2) / (f8 * g8 ** 2)
            rh1_15 = rh825 * (g15 / g8)
            rh1_25 = rh825 * (g25 / g8)
            assert b1_25 > 1.50 and b2_25 > 0.85 and rh1_25 * 0.45 > 0.10
            print(f"    [Two-Scale GL+Avrami, H_c2={Hc2_T:5.1f} T] Br.I(surv.PDW) B_opt={Bopt_1:4.1f} T ({b1_opt:.2f}x) | Br.II(orb.PDW) B_opt={Bopt_2:4.1f} T ({b2_opt:.2f}x)")
            print(f"      15 T: boost I/II={b1_15:.2f}x/{b2_15:.2f}x, r_h(I)={rh1_15:.3f} (bulk {rh1_15*0.30:.3f}-{rh1_15*0.60:.3f}) | 25 T: boost I/II={b1_25:.2f}x/{b2_25:.2f}x, r_h(I)={rh1_25:.3f} (bulk {rh1_25*0.45:.3f}-{rh1_25*0.75:.3f}) | 35 T: boost I/II={b1_35:.2f}x/{b2_35:.2f}x")

    # Vortex lattice G_v checks
    def vortex_Gv(B_T, lat_A):
        a_v_nm = np.sqrt(2.0 * PHI0_T_NM2 / (np.sqrt(3.0) * B_T))
        return a_v_nm, (4.0 * np.pi / (np.sqrt(3.0) * a_v_nm * 10.0)) * lat_A / (2.0 * np.pi)

    av_bi8, Gv_bi8 = vortex_Gv(8.25, BI_A)
    av_bi25, Gv_bi25 = vortex_Gv(25.0, BI_A)
    av_yb16, Gv_yb16 = vortex_Gv(16.0, YBCO_B)
    print(f"\n  Vortex lattices: Bi-2212 (8.25 T) a_v={av_bi8:.2f} nm, G_v={Gv_bi8:.4f} r.l.u. | Bi-2212 (25 T) a_v={av_bi25:.2f} nm, G_v={Gv_bi25:.4f} r.l.u. | YBCO (16 T) a_v={av_yb16:.2f} nm, G_v={Gv_yb16:.4f} r.l.u.")

    # YBCO_6.67 (p~0.12) at Blackburn's 16 T: direct Grissonnanche et al. (2014) H_c2 = 24 +/- 2 T => B/H_c2 = 0.667
    g_yb16 = g_gl(16.0 / 24.0)
    g_bi825_ref = g_gl(8.25 / 100.0)
    g_bi825_lo = g_gl(8.25 / 50.0)
    g_bi825_hi = g_gl(8.25 / 150.0)
    r_dip_yb16 = rh825_map["dip_fov"] * (g_yb16 / g_bi825_ref)
    r_m0_yb16 = rh825_map["m0"] * (g_yb16 / g_bi825_ref)
    print(f"  YBCO_6.67 (p~0.12, Grissonnanche H_c2=24 T -> B/H_c2=0.667, g_GL={g_yb16:.4f}) halo ratios scaled from Edkins 8.25 T (H_c2^Bi=100 T [50-150 T]):")
    print(f"    Model A2 dipolar: {r_dip_yb16:.3f} [{rh825_map['dip_fov']*g_yb16/g_bi825_hi:.3f}-{rh825_map['dip_fov']*g_yb16/g_bi825_lo:.3f}] (unattenuated Edkins 8.25 T: {rh825_map['dip_fov']:.3f})")
    print(f"    Model B non-dip : {r_m0_yb16:.3f} [{rh825_map['m0']*g_yb16/g_bi825_hi:.3f}-{rh825_map['m0']*g_yb16/g_bi825_lo:.3f}] (unattenuated Edkins 8.25 T: {rh825_map['m0']:.3f})")

    return {
        "F1P_meron": F1P_meron, "r_f": r_f, "t_f": t_f,
        "sup_rand_meron": m_meron["sup_rand"],
        "Gv_yb": Gv_yb16,
        "fit_results": fit_results,
        "edkins_2g_pwr": float(np.mean(amps_2g ** 2)),
        "edkins_2g_int2d": float(np.mean(int2d_2g)),
        "edkins_2g_wrat": float(np.mean(wrat_2g)),
        "r_dip_yb16": r_dip_yb16,
        "r_dip_825": rh825_map["dip_fov"],
        "r_m0_yb16": r_m0_yb16,
        "r_m0_825": rh825_map["m0"],
    }


# =============================================================================
# BLOCK 3: Blackburn et al. (arXiv:2310.18302) Digitization, Bounds & Fit Bias
# =============================================================================
def verify_block3(b2):
    print("\n" + "=" * 78)
    print("BLOCK 3: Blackburn et al. (arXiv:2310.18302) Digitized Inputs, Bounds & Fit Bias")
    print("=" * 78)

    k3, y3, e3 = BLACKBURN_FIG3_CDW_L1[:, 0], BLACKBURN_FIG3_CDW_L1[:, 1], BLACKBURN_FIG3_CDW_L1[:, 2]

    def g_lin(x, c0, c1, A, x0, s):
        return c0 + c1 * (x - 1.685) + A * np.exp(-0.5 * ((x - x0) / s) ** 2)

    p3, cov3 = curve_fit(g_lin, k3, y3, p0=[7.0, 10.0, 14.0, 1.685, 0.002], sigma=e3, absolute_sigma=True)
    ep3 = np.sqrt(np.diag(cov3))
    A2P_3D, sA2P_3D = float(p3[2]), float(ep3[2])
    sig_meas_3D, ssig_meas_3D = abs(float(p3[4])), float(ep3[4])
    sig_fit_3D = 1.2 * sig_meas_3D
    sig_chang_3D = 1.2 / (2.0 * np.pi * 80.0)
    print(f"Fig. 3 Q=(0,K,1) 16 T 3D CDW fit (n={len(k3)} pts, explicit error bars):")
    print(f"  A_2P^3D = {A2P_3D:.2f} +/- {sA2P_3D:.2f} cts/s, K0 = {p3[3]:.5f} +/- {ep3[3]:.5f} r.l.u.")
    print(f"  sigma_meas^3D = {sig_meas_3D:.5f} +/- {ssig_meas_3D:.5f} r.l.u. -> +20% limit = {sig_fit_3D:.5f} +/- {1.2*ssig_meas_3D:.5f} r.l.u. (Chang Table 1 +20% = {sig_chang_3D:.5f}; G_v(16T)/sigma_meas^3D = {b2['Gv_yb']/sig_meas_3D:.1f}x)")

    k4, y4 = BLACKBURN_FIG4_KPDW_L1[:, 0], BLACKBURN_FIG4_KPDW_L1[:, 1]
    p_bg4 = np.polyfit(k4 - 1.8425, y4, 1)
    s_emp4 = float(np.sqrt(np.sum((y4 - np.polyval(p_bg4, k4 - 1.8425)) ** 2) / (len(k4) - 2)))
    s_dig4 = 0.5 * (60.0 / 318.0)
    print(f"\nFig. 4 K-PDW (L=1) 16 T upper bounds (n={len(k4)} pts, window [1.7925, 1.8925] -> W=0.0500+/-0.0005 r.l.u.):")
    print(f"  Empirical lin-bg scatter = {s_emp4:.3f} cts (cf. Fig. 3 stat err = 0.232 cts/s); +/-0.5 px dig err = {s_dig4:.3f} cts")
    blkb_3d_bounds = {}
    for key_lbl, lbl, sig in [
        ("fig3",  f"Fig3+20%({sig_fit_3D:.5f})", sig_fit_3D),
        ("chang", f"Chang+20%({sig_chang_3D:.5f})", sig_chang_3D),
        ("2d",    f"Fig6_2D+20%(0.00968)", 0.00968),
    ]:
        G = np.exp(-0.5 * ((k4 - 1.8425) / sig) ** 2)
        X = np.column_stack([np.ones_like(k4), k4 - 1.8425, G])
        XtX_inv = np.linalg.inv(X.T @ X)
        beta = XtX_inv @ (X.T @ y4)
        res = y4 - X @ beta
        s2_stat = float(np.sum(res ** 2) / (len(k4) - 3))
        sA_stat = float(np.sqrt(s2_stat * XtX_inv[2, 2]))
        sA_dig = float(np.sqrt(s_dig4 ** 2 * XtX_inv[2, 2]))
        sA_tot = float(np.hypot(sA_stat, sA_dig))
        A1 = float(beta[2])
        r = A1 / A2P_3D
        sr_stat = sA_stat / A2P_3D
        sr_tot = float(np.hypot(sA_tot / A2P_3D, r * sA2P_3D / A2P_3D))
        ub95_stat = max(0.0, r) + 1.96 * sr_stat
        ub95_tot = max(0.0, r) + 1.96 * sr_tot
        dub_norm = ub95_tot * (sA2P_3D / A2P_3D)
        blkb_3d_bounds[key_lbl] = (r, sr_tot, ub95_tot, dub_norm)
        print(f"  {lbl:22s}: A1P={A1:+.3f}+/-{sA_stat:.3f}(stat)+/-{sA_dig:.3f}(dig) -> A1P/A2P={r:+.4f}+/-{sr_tot:.4f} | 95% UB={ub95_tot:.4f} (stat-only {ub95_stat:.4f}, norm err +/-{dub_norm:.4f})")

    h6, y6, e6 = BLACKBURN_FIG6_H04_DIFF[:, 0], BLACKBURN_FIG6_H04_DIFF[:, 1], BLACKBURN_FIG6_H04_DIFF[:, 2]
    m_cdw6 = h6 <= 1.760
    p6, cov6 = curve_fit(lambda x, A, x0, s: A * np.exp(-0.5 * ((x - x0) / s) ** 2),
                         h6[m_cdw6], y6[m_cdw6], p0=[6.2, 1.695, 0.008], sigma=e6[m_cdw6], absolute_sigma=True)
    ep6 = np.sqrt(np.diag(cov6))
    dA2P_2Da, sdA2P_2Da = float(p6[0]), float(ep6[0])
    h0_2Da = float(p6[1])
    sig_meas_2Da, ssig_meas_2Da = abs(float(p6[2])), float(ep6[2])
    sig_fit_2Da = 1.2 * sig_meas_2Da
    xi_a_fig6 = YBCO_A / (2.0 * np.pi * sig_meas_2Da)
    chi2_red_6 = float(np.sum(((y6[m_cdw6] - p6[0] * np.exp(-0.5 * ((h6[m_cdw6] - h0_2Da) / sig_meas_2Da) ** 2)) / e6[m_cdw6]) ** 2) / (m_cdw6.sum() - 3))
    h_pdw = 2.0 - 0.5 * (2.0 - h0_2Da)

    h4t, y4t = BLACKBURN_FIG4_HCDW_L05[:, 0], BLACKBURN_FIG4_HCDW_L05[:, 1]
    p4h, cov4h = curve_fit(lambda x, c0, c1, A, x0, s: c0 + c1 * (x - 1.695) + A * np.exp(-0.5 * ((x - x0) / s) ** 2),
                           h4t, y4t, p0=[55.0, -130.0, 9.5, 1.695, 0.008])
    A2P_tot_2Da, sA2P_tot_2Da = float(p4h[2]), float(np.sqrt(cov4h[2, 2]))
    eta_2P_16T = dA2P_2Da / A2P_tot_2Da
    seta_2P_16T = eta_2P_16T * np.hypot(sdA2P_2Da / dA2P_2Da, sA2P_tot_2Da / A2P_tot_2Da)

    print(f"\nFig. 6 Q=(h,0,0.4) (16 T - 0 T) 2D a-CDW fit (n={len(h6)} pts, explicit error bars):")
    print(f"  Delta_A_2P^2D,a = {dA2P_2Da:.2f} +/- {sdA2P_2Da:.2f} cts/1000mon, h0 = {h0_2Da:.5f}, h_PDW = {h_pdw:.5f}")
    print(f"  sigma_meas^2D,a = {sig_meas_2Da:.5f} +/- {ssig_meas_2Da:.5f} r.l.u. (xi_a = {xi_a_fig6:.1f} +/- {xi_a_fig6*ssig_meas_2Da/sig_meas_2Da:.1f} A, red_chi2={chi2_red_6:.2f})")
    print(f"  +20% width limit sigma_fit^2D,a = {sig_fit_2Da:.5f} +/- {1.2*ssig_meas_2Da:.5f} r.l.u.")
    print(f"  Fig. 4 top-right 16 T total peak = {A2P_tot_2Da:.2f} +/- {sA2P_tot_2Da:.2f} cts => eta_2P(16 T) = {eta_2P_16T:.2f} +/- {seta_2P_16T:.2f}")

    m_pdw6 = (h6 >= 1.7925) & (h6 <= 1.882)
    hv, yv, ev = h6[m_pdw6], y6[m_pdw6], e6[m_pdw6]
    s_dig6 = 0.5 * (2.0 / 139.7)
    blkb_2da_bounds = {}
    for key_lbl, lbl, sig in [
        ("meas", f"sig_meas({sig_meas_2Da:.5f})", sig_meas_2Da),
        ("p20",  f"sig+20%({sig_fit_2Da:.5f})", sig_fit_2Da),
    ]:
        G = np.exp(-0.5 * ((hv - h_pdw) / sig) ** 2)
        w = 1.0 / (ev ** 2 + s_dig6 ** 2)
        A0 = float(np.sum(w * G * yv) / np.sum(w * G ** 2))
        sA0 = float(1.0 / np.sqrt(np.sum(w * G ** 2)))
        r0 = A0 / dA2P_2Da
        sr0 = float(np.hypot(sA0 / dA2P_2Da, r0 * sdA2P_2Da / dA2P_2Da))
        ub0 = max(0.0, r0) + 1.96 * sr0
        dub0 = float(ub0 * sdA2P_2Da / dA2P_2Da)
        X = np.column_stack([np.ones_like(hv), hv - h_pdw, G])
        cov = np.linalg.inv(X.T @ np.diag(w) @ X)
        beta = cov @ (X.T @ np.diag(w) @ yv)
        A1, sA1 = float(beta[2]), float(np.sqrt(cov[2, 2]))
        r1 = A1 / dA2P_2Da
        sr1 = float(np.hypot(sA1 / dA2P_2Da, r1 * sdA2P_2Da / dA2P_2Da))
        ub1 = max(0.0, r1) + 1.96 * sr1
        dub1 = float(ub1 * sdA2P_2Da / dA2P_2Da)
        blkb_2da_bounds[key_lbl] = (ub0, dub0, ub1, dub1)
        print(f"  {lbl:18s}: zero-bg A1P/dA2P={r0:+.4f}+/-{sr0:.4f} (95% UB={ub0:.4f}+/-{dub0:.4f}) | lin-bg {r1:+.4f}+/-{sr1:.4f} (95% UB={ub1:.4f}+/-{dub1:.4f})")

    W = 0.050
    dq_rlu = np.linspace(-W, W, 101)
    dq_invA = dq_rlu * (2.0 * np.pi / YBCO_B)
    F1P_meron, r_f, t_f = b2["F1P_meron"], b2["r_f"], b2["t_f"]
    print(f"\nSingle-Gaussian Fit Bias on Dipolar Meron Ring (verified Fig. 4 window +/-{W:.3f} r.l.u., true ring max = +1.000):")
    for r0_A in (21.0, 25.0, 28.0, 31.0, 32.0):
        G1 = np.array([2.0 * np.pi * np.trapezoid(F1P_meron * j1(abs(q) * r0_A * r_f) * r_f ** 2, t_f) for q in dq_invA])
        I_ring = G1 ** 2 / np.max(G1 ** 2)
        q_pk = float(abs(dq_rlu[np.argmax(I_ring)]))
        outs = []
        for lbl, sig in [
            (f"3D_Chang({sig_chang_3D:.5f})", sig_chang_3D),
            (f"3D_Fig3({sig_fit_3D:.5f})", sig_fit_3D),
            (f"2D_Fig6({sig_fit_2Da:.5f})", sig_fit_2Da),
        ]:
            X = np.column_stack([np.ones_like(dq_rlu), dq_rlu, np.exp(-0.5 * (dq_rlu / sig) ** 2)])
            beta, *_ = np.linalg.lstsq(X, I_ring, rcond=None)
            outs.append(f"{lbl}: A={beta[2]:+.3f}")
            if sig < 0.004:
                assert beta[2] < -0.50
        print(f"  r_0={r0_A:4.1f} A (q*={q_pk:.4f} r.l.u.): " + " | ".join(outs))

    return {
        "ub_3d_fig3": blkb_3d_bounds["fig3"][2],
        "ub_3d_chang": blkb_3d_bounds["chang"][2],
        "ub_2da_zero": blkb_2da_bounds["p20"][0],
        "ub_2da_lin": blkb_2da_bounds["p20"][2],
        "eta_2P_16T": eta_2P_16T,
    }


# =============================================================================
# BLOCK 4: Correlation-Length Inversion (Bi-2212 STM vs La-214 RSXS)
# =============================================================================
def verify_block4(b2):
    print("\n" + "=" * 78)
    print("BLOCK 4: Correlation-Length Inversion (Bi-2212 STM vs La-214 RSXS)")
    print("=" * 78)

    fwhm_2p_sr, fwhm_1p_sr = 0.022, 0.055
    xi_2p_sr = LA_A / (np.pi * fwhm_2p_sr)
    xi_1p_sr = LA_A / (np.pi * fwhm_1p_sr)
    w_ratio_sr = fwhm_1p_sr / fwhm_2p_sr
    xi_1p_fe = LA_A / (np.pi * 0.055)

    xi_rel_min = 1.0 / (1.0 / xi_1p_sr - 0.25 / xi_2p_sr)
    xi_rel_max = 1.0 / (1.0 / xi_1p_sr - 1.00 / xi_2p_sr)

    r_peak_fig2d = 38.0 / 1100.0
    r_peak_fig3c = 32.0 / 650.0
    sbr_fig2b = 38e-6 / 15.6e-3
    sbr_fig3a = 32e-6 / 4.2e-3
    r_int1d_fig2d = r_peak_fig2d * w_ratio_sr
    r_int2d_fig2d = r_peak_fig2d * (w_ratio_sr ** 2)
    r_int2d_fig3c = r_peak_fig3c * ((0.060 / 0.025) ** 2)

    xi_ratio_bi = b2["edkins_2g_wrat"]
    xi_ratio_la = xi_1p_sr / xi_2p_sr
    geom_inv = (xi_ratio_bi / xi_ratio_la) ** 2
    obs_contrast = b2["edkins_2g_pwr"] / (0.5 * (r_peak_fig2d + r_peak_fig3c))

    rms_bi = np.sqrt(b2["edkins_2g_int2d"])
    rms_la_lo = np.sqrt(r_int2d_fig2d)
    rms_la_hi = np.sqrt(r_int2d_fig3c)

    print(f"Sr-LBCO (Lee 2026): FWHM_2P={fwhm_2p_sr:.3f} (xi_2P={xi_2p_sr:.1f} A), FWHM_1P={fwhm_1p_sr:.3f} (xi_1P={xi_1p_sr:.1f} A), Fe-LSCO xi_1P~{xi_1p_fe:.1f} A")
    print(f"  Extracted xi_rel/hw (13-17 K, alpha_phi in [0.25, 1]): {xi_rel_min:.1f} - {xi_rel_max:.1f} A ({xi_rel_min/LA_A:.1f} - {xi_rel_max/LA_A:.1f} a_0)")
    print(f"  Sr-LBCO peak ratios: Fig. 2d={r_peak_fig2d:.4f} (SBR={sbr_fig2b*100:.2f}%), Fig. 3c={r_peak_fig3c:.4f} (SBR={sbr_fig3a*100:.2f}%)")
    print(f"  2D-integrated weight ratio: Sr-LBCO = {r_int2d_fig2d:.3f}-{r_int2d_fig3c:.3f} (1D: {r_int1d_fig2d:.3f}) | Bi-2212 (exact vector Fig.5) = {b2['edkins_2g_int2d']:.3f}")
    print(f"  Peak-height inversion check: (xi_Bi/xi_La)^2 = {geom_inv:.2f}x vs observed contrast = {obs_contrast:.2f}x")
    print(f"  Unified intrinsic RMS charge ratio |rho_1P|/|rho_2P|: Bi-2212 = {rms_bi:.3f}, Sr-LBCO = {rms_la_lo:.3f}-{rms_la_hi:.3f}")
    assert 0.45 <= rms_bi <= 0.58 and 0.45 <= rms_la_lo <= 0.58


# =============================================================================
# BLOCK 5: Forgan Structure Factors, Le Tacon Phonons & Composite vs Indep Bounds
# =============================================================================
def verify_block5(b1, b2, b3):
    print("\n" + "=" * 78)
    print("BLOCK 5: Forgan Structure Factors, Le Tacon Phonons & Composite vs Indep Bounds")
    print("=" * 78)

    CM_NEUTRAL = {
        "Y":  ([17.7760, 10.2946, 5.72629, 3.26588], [1.40290, 12.8006, 0.125599, 104.354], 1.91213),
        "Ba": ([20.3361, 19.2970, 10.8880, 2.69590], [3.21600, 0.275600, 20.2073, 167.202], 2.77310),
        "Cu": ([13.3380, 7.16760, 5.61580, 1.67350], [3.58280, 0.247000, 11.3966, 64.8126], 1.19100),
        "O":  ([3.04850, 2.28680, 1.54630, 0.86700], [13.2771, 5.70110, 0.323900, 32.9089], 0.25080),
    }
    CM_IONIC = {
        "Y":  ([17.9268, 9.15310, 1.76795, 5.33170], [1.53340, 11.1197, 0.220217, 25.0005], 1.81950),
        "Ba": ([20.1807, 19.1136, 10.9054, 0.77634], [3.21367, 0.283310, 20.0558, 51.7460], 3.02902),
        "Cu": ([11.8168, 7.11181, 5.78135, 1.14523], [3.37484, 0.244078, 7.98760, 19.8970], 1.14431),
        "O":  ([4.75800, 3.63700, 0.00000, 0.00000], [7.83100, 30.0500, 0.000000, 0.00000], 1.59400),
    }

    def f_at(tbl, el, Q):
        s = Q / (4.0 * np.pi)
        ai, bi, c0 = tbl[el]
        return c0 + sum(ak * np.exp(-bk * s ** 2) for ak, bk in zip(ai, bi))

    def F_forgan(H, K, L, mode="B1", is_3d=False, tbl=CM_NEUTRAL):
        Qx = 2.0 * np.pi * H / YBCO_A
        Qy = 2.0 * np.pi * K / YBCO_B
        Qz = 2.0 * np.pi * L / YBCO_C
        Q = np.sqrt(Qx ** 2 + Qy ** 2 + Qz ** 2)
        if mode == "B1":
            dw = np.exp(-0.5 * (4.8e-3 * (Qx ** 2 + Qy ** 2) + 3.2e-3 * Qz ** 2))
            atoms = [
                ("Y",  0.5, 0.5, 0.5,       1.50,  0.00, 1.0),
                ("Ba", 0.5, 0.5, Z_BA,      0.83,  0.65, 1.0), ("Ba", 0.5, 0.5, 1 - Z_BA,  0.83, -0.65, 1.0),
                ("Cu", 0.0, 0.0, Z_CU2,     1.48,  0.18, 1.0), ("Cu", 0.0, 0.0, 1 - Z_CU2, 1.48, -0.18, 1.0),
                ("O",  0.5, 0.0, Z_O2,     -1.66,  0.00, 1.0), ("O",  0.5, 0.0, 1 - Z_O2, -1.66,  0.00, 1.0),
                ("O",  0.0, 0.5, Z_O3,      2.64,  1.38, 1.0), ("O",  0.0, 0.5, 1 - Z_O3,  2.64, -1.38, 1.0),
                ("O",  0.0, 0.0, Z_O4,      0.00,  1.44, 1.0), ("O",  0.0, 0.0, 1 - Z_O4,  0.00, -1.44, 1.0),
            ]
            if not is_3d:
                atoms += [("Cu", 0.0, 0.0, 0.0, 0.0, 0.58, 1.0), ("O", 0.0, 0.5, 0.0, 0.0, 0.58, 0.67)]
            Fc = sum(f_at(tbl, el, Q) * occ * (Qz * uc * 1e-3) * np.exp(2j * np.pi * (H * x + K * y + L * z)) for el, x, y, z, uc, ub, occ in atoms)
            Fp = sum(f_at(tbl, el, Q) * occ * (1j * Qy * ub * 1e-3) * np.exp(2j * np.pi * (H * x + K * y + L * z)) for el, x, y, z, uc, ub, occ in atoms)
        elif mode == "A1":
            dw = np.exp(-0.5 * (6.2e-3 * (Qx ** 2 + Qy ** 2) + 4.8e-3 * Qz ** 2))
            atoms = [
                ("Y",  0.5, 0.5, 0.5,       0.94,  0.00, 1.0),
                ("Ba", 0.5, 0.5, Z_BA,     -0.20,  1.30, 1.0), ("Ba", 0.5, 0.5, 1 - Z_BA, -0.20, -1.30, 1.0),
                ("Cu", 0.0, 0.0, Z_CU2,     1.06,  0.42, 1.0), ("Cu", 0.0, 0.0, 1 - Z_CU2, 1.06, -0.42, 1.0),
                ("O",  0.5, 0.0, Z_O2,      3.83,  2.30, 1.0), ("O",  0.5, 0.0, 1 - Z_O2,  3.83, -2.30, 1.0),
                ("O",  0.0, 0.5, Z_O3,     -0.94,  0.67, 1.0), ("O",  0.0, 0.5, 1 - Z_O3, -0.94, -0.67, 1.0),
                ("O",  0.0, 0.0, Z_O4,      0.00,  0.00, 1.0), ("O",  0.0, 0.0, 1 - Z_O4,  0.00,  0.00, 1.0),
            ]
            if not is_3d:
                atoms += [("Cu", 0.0, 0.0, 0.0, 0.0, 0.71, 1.0), ("O", 0.0, 0.5, 0.0, 0.0, 0.71, 0.67)]
            Fc = sum(f_at(tbl, el, Q) * occ * (Qz * uc * 1e-3) * np.exp(2j * np.pi * (H * x + K * y + L * z)) for el, x, y, z, uc, ua, occ in atoms)
            Fp = sum(f_at(tbl, el, Q) * occ * (1j * Qx * ua * 1e-3) * np.exp(2j * np.pi * (H * x + K * y + L * z)) for el, x, y, z, uc, ua, occ in atoms)
        elif mode == "B3_bench":
            dw = np.exp(-0.5 * (4.8e-3 * (Qx ** 2 + Qy ** 2) + 3.2e-3 * Qz ** 2))
            atoms = [
                ("Ba", 0.5, 0.5, Z_BA,      0.83,  0.65, 1.0), ("Ba", 0.5, 0.5, 1 - Z_BA, -0.83,  0.65, 1.0),
                ("Cu", 0.0, 0.0, Z_CU2,     1.48,  0.18, 1.0), ("Cu", 0.0, 0.0, 1 - Z_CU2,-1.48,  0.18, 1.0),
                ("O",  0.5, 0.0, Z_O2,     -1.66,  0.00, 1.0), ("O",  0.5, 0.0, 1 - Z_O2,  1.66,  0.00, 1.0),
                ("O",  0.0, 0.5, Z_O3,      2.64,  1.38, 1.0), ("O",  0.0, 0.5, 1 - Z_O3, -2.64,  1.38, 1.0),
                ("O",  0.0, 0.0, Z_O4,      0.00,  1.44, 1.0), ("O",  0.0, 0.0, 1 - Z_O4,  0.00,  1.44, 1.0),
            ]
            Fc = sum(f_at(tbl, el, Q) * occ * (Qz * uc * 1e-3) * np.exp(2j * np.pi * (H * x + K * y + L * z)) for el, x, y, z, uc, ub, occ in atoms)
            Fp = sum(f_at(tbl, el, Q) * occ * (1j * Qy * ub * 1e-3) * np.exp(2j * np.pi * (H * x + K * y + L * z)) for el, x, y, z, uc, ub, occ in atoms)
        else:
            raise ValueError(mode)
        return dw * (Fc + Fp), dw * Fc, dw * Fp

    assert abs(F_forgan(0, 4.327, 0.0, "B1", True)[0]) < 1e-15
    assert abs(F_forgan(0, 1.685, 0.0, "B1", True)[0]) < 1e-15
    assert abs(F_forgan(1.695, 0, 0.0, "A1", True)[0]) < 1e-15

    Fv2, Fv2c, Fv2p = F_forgan(0, 4.3270, -1.0, "B1", True)
    Fv1, _, _ = F_forgan(0, 4.1635, -1.0, "B1", True)
    Fv2_i, _, _ = F_forgan(0, 4.3270, -1.0, "B1", True, CM_IONIC)
    Fv1_i, _, _ = F_forgan(0, 4.1635, -1.0, "B1", True, CM_IONIC)
    rat_vino = float(abs(Fv1) ** 2 / abs(Fv2) ** 2)
    rat_vino_i = float(abs(Fv1_i) ** 2 / abs(Fv2_i) ** 2)
    assert abs(rat_vino / rat_vino_i - 1.0) < 0.01

    Fb2_3d, Fb2c, Fb2p = F_forgan(0, 1.6850, 1.0, "B1", True)
    Fb1_3d, _, _ = F_forgan(0, 1.8425, 1.0, "B1", True)
    rat_blkb_3d = float(abs(Fb1_3d) ** 2 / abs(Fb2_3d) ** 2)

    Fa2_2d, Fa2c, Fa2p = F_forgan(1.6958, 0.0, 0.4, "A1", False)
    Fa1_2d, _, _ = F_forgan(1.8479, 0.0, 0.4, "A1", False)
    rat_blkb_2da = float(abs(Fa1_2d) ** 2 / abs(Fa2_2d) ** 2)

    Fhi_65, Fhi_65c, Fhi_65p = F_forgan(0, 0.1575, 6.5, "B1", False)
    Fhi_70, Fhi_70c, Fhi_70p = F_forgan(0, 0.1575, 7.0, "B1", True)
    FB3_0, _, _ = F_forgan(0, 4.1635, 0.0, "B3_bench", True)
    FB3_vm1, _, _ = F_forgan(0, 4.1635, -1.0, "B3_bench", True)
    FB3_b1, _, _ = F_forgan(0, 1.8425, 1.0, "B3_bench", True)

    b3_over_b1_vino = float(abs(FB3_vm1) ** 2 / abs(Fv1) ** 2)
    b3_over_b1_blkb = float(abs(FB3_b1) ** 2 / abs(Fb1_3d) ** 2)

    print(f"Kinematic structure-factor ratios (intensity DW; neutral vs ionic agree within {abs(rat_vino/rat_vino_i-1)*100:.2f}%):")
    print(f"  Vinograd (0,4.1635,-1)/(0,4.327,-1): |F1/F2|^2 = {rat_vino:.4f}, |Fb/Fc| = {abs(Fv2p)/abs(Fv2c):.2f} (99.7% basal u_b)")
    print(f"  Blackburn 3D (0,1.8425,1)/(0,1.685,1): |F1/F2|^2 = {rat_blkb_3d:.4f}, |Fb/Fc| = {abs(Fb2p)/abs(Fb2c):.2f}")
    print(f"  Blackburn 2D A1 (1.8479,0,0.4)/(1.6958,0,0.4): |F1/F2|^2 = {rat_blkb_2da:.4f}, |Fa/Fc| = {abs(Fa2p)/abs(Fa2c):.2f}")
    print(f"  High-L optimal zones vs Vinograd (0,4.1635,-1):")
    print(f"    (0,0.1575,6.5): {abs(Fhi_65)**2/abs(Fv1)**2:.2f}x stronger ({abs(Fhi_65c)**2/(abs(Fhi_65c)**2+abs(Fhi_65p)**2)*100:.2f}% u_c)")
    print(f"    (0,0.1575,7.0): {abs(Fhi_70)**2/abs(Fv1)**2:.2f}x stronger ({abs(Fhi_70c)**2/(abs(Fhi_70c)**2+abs(Fhi_70p)**2)*100:.2f}% u_c)")
    print(f"  B3 benchmark vs B1: at L=0 -> {abs(FB3_0)**2/abs(Fv1)**2:.2f}x (2P-free!) | at L=-1 Vinograd -> {b3_over_b1_vino:.3f}x | at L=+1 Blackburn -> {b3_over_b1_blkb:.3f}x")
    print(f"    (Ba sin^2(2pi z_Ba)={np.sin(2*np.pi*Z_BA)**2:.3f} in B1 vs cos^2(2pi z_Ba)={np.cos(2*np.pi*Z_BA)**2:.3f} in B3)")

    lam_TA_2P = 1.0 - (7.3 / 9.0) ** 2
    lam_op_2P = 1.0 - (11.4 / 16.0) ** 2
    g_grad_31 = np.sin(np.pi * 0.155) ** 2 / np.sin(np.pi * 0.310) ** 2
    g_grad_327 = np.sin(np.pi * 0.1635) ** 2 / np.sin(np.pi * 0.327) ** 2
    R_eph_disp = g_grad_31 * (16.0 / 11.7) ** 4
    R_eph_TA = g_grad_31 * (9.0 / 6.2) ** 4
    R_eph_flat = g_grad_327
    R_eph_kohn = 0.200
    reph_regimes = [("disp", R_eph_disp), ("flat", R_eph_flat), ("Kohn", R_eph_kohn)]
    print(f"\nLe Tacon (2014) e-ph contrast: lam_TA={lam_TA_2P:.3f}, lam_opt={lam_op_2P:.3f}; sin^2 ratio={g_grad_31:.4f}/{g_grad_327:.4f}; R_eph = {R_eph_disp:.3f} (TA {R_eph_TA:.3f}) / {R_eph_flat:.3f} / {R_eph_kohn:.3f}")

    R_geom_vino_q = 0.5 * rat_vino
    R_geom_blkb_3d_q = 0.5 * rat_blkb_3d
    R_geom_blkb_2da_q = 0.5 * rat_blkb_2da

    print("\n--- VINOGRAD (2024) Fig. 5b Bound Inversion (I_1P/I_2P^3D < 0.02 at (0, 4.1635, -1)) ---")
    print("  [A. COMPOSITE-CDW HYPOTHESIS (intrabilayer quadrature: 50% B1, R_geom = 0.568)]:")
    vino_scenarios = [
        ("A : 3D in-phase (275,274,84 A)",             1.0),
        ("B : Z2 c-decohered (275,274 A, flat L)",     b1["R_L_vino_655"]),
        ("B': L=1/2 shifted (eta0=-0.7, at L=-1)",     b1["R_L_vino_655"] / b1["S1_L1_shift"]),
        ("C1: 2D-CDW widths (40,75,8 A)",              (275.0 * 274.0 * 84.0) / (40.0 * 75.0 * 8.0)),
        ("C2: 2D-CDW in-plane (40,75 A) + flat L",     (275.0 * 274.0) / (40.0 * 75.0) * b1["R_L_vino_655"]),
        ("C3: La-214 widths (22,22 A) + flat L",       (275.0 * 274.0) / (22.0 * 22.0) * b1["R_L_vino_655"]),
    ]
    for name, dil in vino_scenarios:
        cols = []
        for rl, reph in reph_regimes:
            ub3 = np.sqrt(0.02 * dil / (R_geom_vino_q * reph))
            ub2 = ub3 * np.sqrt(1.1 / 3.1)
            cols.append(f"{rl}:<{ub3:.2f}(2D:<{ub2:.2f})")
        print(f"    {name:42s} [dil={dil:7.1f}x]: " + " | ".join(cols))

    print("  [B. INDEPENDENT-CDW HYPOTHESIS (quadrature broken; Scenario A 3D in-phase)]:")
    relax_b3_v = np.sqrt(0.5 / b3_over_b1_vino)
    print(f"    In-phase bilayer (100% B3, |F_B3/F_B1|^2={b3_over_b1_vino:.3f}, relax={relax_b3_v:.2f}x): " +
          " | ".join(f"{rl}:<{np.sqrt(0.02 / (b3_over_b1_vino * rat_vino * reph)):.2f}" for rl, reph in reph_regimes))
    print(f"    Antiphase bilayer (100% B1, tighten=sqrt(2)=1.414x):                  " +
          " | ".join(f"{rl}:<{np.sqrt(0.02 / (rat_vino * reph)):.2f}" for rl, reph in reph_regimes))
    print(f"    Antiphase B1 + in-phase c-stacking vs Composite Scen. B: tightens by sqrt(2*R_L) = {np.sqrt(2*b1['R_L_vino_655']):.2f}x")

    ub_3d = b3["ub_3d_fig3"]
    print(f"\n--- BLACKBURN (2023) 16 T 3D Bound Inversion (verified 95% CL UB < {ub_3d:.3f} at (0, 1.8425, 1)) ---")
    print("  [A. COMPOSITE-CDW HYPOTHESIS (intrabilayer quadrature: 50% B1, R_geom = 0.621)]:")
    blkb_scenarios = [
        ("A: 3D in-phase (310,143,47 A)",              1.0),
        ("B: Z2 c-decohered (310,143 A, flat L)",      b1["R_L_blkb_667"]),
        ("C: 2D-like (70,70 A, flat L)",               (310.0 * 143.0) / (70.0 * 70.0) * b1["R_L_blkb_667"]),
        ("D: Dipolar halo (45 A, flat L, 11.5x)",      (310.0 * 143.0) / (45.0 * 45.0) * b1["R_L_blkb_667"] / b2["sup_rand_meron"]),
    ]
    for name, dil in blkb_scenarios:
        cols = [f"{rl}:<{np.sqrt(ub_3d * dil / (R_geom_blkb_3d_q * reph)):.2f}" for rl, reph in reph_regimes]
        print(f"    {name:42s} [dil={dil:7.1f}x]: " + " | ".join(cols))

    relax_b3_b = np.sqrt(0.5 / b3_over_b1_blkb)
    print("  [B. INDEPENDENT-CDW HYPOTHESIS (quadrature broken; Scenario A 3D in-phase)]:")
    print(f"    In-phase bilayer (100% B3, |F_B3/F_B1|^2={b3_over_b1_blkb:.3f}, relax={relax_b3_b:.2f}x): " +
          " | ".join(f"{rl}:<{np.sqrt(ub_3d / (b3_over_b1_blkb * rat_blkb_3d * reph)):.2f}" for rl, reph in reph_regimes))
    print(f"    Antiphase bilayer (100% B1, tighten=sqrt(2)=1.414x):                  " +
          " | ".join(f"{rl}:<{np.sqrt(ub_3d / (rat_blkb_3d * reph)):.2f}" for rl, reph in reph_regimes))
    print(f"    Antiphase B1 + in-phase c-stacking vs Composite Scen. B: tightens by sqrt(2*R_L) = {np.sqrt(2*b1['R_L_blkb_667']):.2f}x")

    # Blackburn Fig. 6 2D a-axis channel (16 T - 0 T ALREADY subtracted -> eta_2P_eff = 1.0)
    # Anchored to Grissonnanche et al. (2014) H_c2(p=0.12 YBCO) = 24 T => B/H_c2 = 0.667
    print(f"\n--- BLACKBURN Fig. 6 (16T-0T, (h,0,0.4)) 2D a-Axis Channel (95% CL UB < {b3['ub_2da_zero']:.3f} zero-bg / < {b3['ub_2da_lin']:.3f} lin-bg) ---")
    for cdw_lbl, gfac in [
        ("Composite CDW (quad 1/2, flat L)",     R_geom_blkb_2da_q / b1["R_L_2D_ybco"]),
        ("Indep CDW (antiphase A1, flat L)",     rat_blkb_2da / b1["R_L_2D_ybco"]),
        ("Indep CDW (antiphase A1, same xi_L)",  rat_blkb_2da),
    ]:
        print(f"  [{cdw_lbl}] (geom/L factor = {gfac:.3f}):")
        for h_lbl, r_h in [
            ("Dipolar m=1 (YBCO B/Hc2=0.67, rand)",  b2["r_dip_yb16"]),
            ("Dipolar m=1 (dilute 8.25 T, rand)",    b2["r_dip_825"]),
            ("Non-dip m=0 (YBCO B/Hc2=0.67)",        b2["r_m0_yb16"]),
            ("Non-dip m=0 (dilute 8.25 T)",          b2["r_m0_825"]),
        ]:
            preds = [f"{rl}:{r_h * gfac * reph:.4f}" for rl, reph in reph_regimes]
            print(f"    {h_lbl:38s}: " + " | ".join(preds))


# =============================================================================
# BLOCK 6: Soft-X-Ray Kinematic Accessibility (Cu L3 & O K Edges)
# =============================================================================
def verify_block6():
    print("\n" + "=" * 78)
    print("BLOCK 6: Soft-X-Ray (Cu-L3 931.5 eV & O-K 529.3 eV) Kinematic Windows")
    print("=" * 78)
    for edge, E_eV in [("Cu-L3", 931.5), ("O-K", 529.3)]:
        lam = HC_EV_A / E_eV
        Qmax = 4.0 * np.pi / lam
        print(f"  {edge} ({E_eV:.1f} eV, lambda = {lam:.3f} A, Q_max = {Qmax:.4f} A^-1):")
        for mat, lat_a, lat_c, q1_rlu, q2_rlu in [
            ("La-214 ", LA_A,   LA_C,   0.120,  0.235),
            ("YBCO   ", YBCO_B, YBCO_C, 0.1575, 0.315),
            ("Bi-2212", BI_A,   BI_C,   0.120,  0.240),
        ]:
            q1 = q1_rlu * 2.0 * np.pi / lat_a
            q2 = q2_rlu * 2.0 * np.pi / lat_a
            Lmax_1 = (lat_c / (2.0 * np.pi)) * np.sqrt(max(0.0, Qmax ** 2 - q1 ** 2))
            Lmax_2 = (lat_c / (2.0 * np.pi)) * np.sqrt(max(0.0, Qmax ** 2 - q2 ** 2))
            print(f"    {mat}: q_1P={q1:.3f} A^-1 -> L_max(1P)={Lmax_1:.2f} r.l.u. | q_2P={q2:.3f} A^-1 -> L_max(2P)={Lmax_2:.2f} r.l.u.")


if __name__ == "__main__":
    t0 = time.perf_counter()
    b1 = verify_block1()
    b2 = verify_block2()
    b3 = verify_block3(b2)
    verify_block4(b2)
    verify_block5(b1, b2, b3)
    verify_block6()
    dt = time.perf_counter() - t0
    print("\n" + "=" * 78)
    print(f"ALL ASSERTIONS PASSED WITH ZERO WARNINGS in {dt:.2f} s.")
    print("=" * 78)
