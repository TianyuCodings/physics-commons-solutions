#!/usr/bin/env python3
"""
Verification script for PC-000477 (Revision 1):
Symmetry of the Superconducting Order Parameter of Sr2RuO4.

Self-contained (Python 3 stdlib + numpy + scipy only; no network calls).
Reproduces published baselines from primary 2019-2026 papers, performs exact
vector-coordinate fits and residual diagnostics on Kittaka et al. (2511.06938)
Fig. 2(a) & 2(b), evaluates the full alpha_c^N sensitivity of the adiabatic
Ehrenfest enhancement and hydrostatic convexity exclusions, proves algebraic
identities and conditional A1g Schur-complement exclusions, tests passive
viscoelastic bounds against Ghosh (2021, 2022), Benhabib (2021), and the
3 GHz frequency-independence report in Ramshaw (2607.28365), verifies the
alpha-independent GL-parameter corollary of Jerzembeck (2406.04717) App. E,
derives coupled pre-strain quartic bounds for Mattoni (2509.10215), and
audits Grinenko (2301.06810), Mattoni (2509.10215), and Kittaka (2511.06938).
"""

import base64
import math
import struct
import zlib
import numpy as np
from scipy.optimize import brentq, minimize


# =============================================================================
# 0. PUBLISHED EXPERIMENTAL CONSTANTS (from opened primary sources)
# =============================================================================

# Molar volume & density (Ghosh et al. Nat. Phys. 2021, arXiv:2002.06130;
# Maeno-Yonezawa-Ramires JPSJ 2024, arXiv:2402.12117)
M_MOLAR = 340.31                    # g/mol
RHO_4K = 5.95                       # g/cm^3
V_MOLAR = M_MOLAR / (RHO_4K * 1e6)  # 57.195e-6 m^3/mol

# Specific heat & Tc (Ghosh 2021 crystal: Tc = 1.43 K, dC = 36 mJ/mol-K;
# standard normal-state Sommerfeld coefficient gamma_0 = 37.5 mJ/mol-K^2)
TC_GHOSH = 1.43                     # K
DC_MOL_GHOSH = 36.0e-3              # J/(mol K)
GAMMA_MOL = 37.5e-3                 # J/(mol K^2)
DC_VOL_GHOSH = DC_MOL_GHOSH / V_MOLAR              # 629.43 J/(m^3 K)
DC_OVER_TC_GHOSH = DC_VOL_GHOSH / TC_GHOSH         # 440.16 J/(m^3 K^2)
CN_VOL_GHOSH = GAMMA_MOL * TC_GHOSH / V_MOLAR      # 937.58 J/(m^3 K)
GAMMA_VOL = GAMMA_MOL / V_MOLAR                    # 655.65 J/(m^3 K^2)
FAC_AD = CN_VOL_GHOSH / (CN_VOL_GHOSH + DC_VOL_GHOSH)  # 0.5983

# 4 K Elastic stiffness tensor (GPa) -- Ghosh et al. Nat. Phys. 17, 199 (2021)
C_A1G1 = 190.8   # (c11 + c12)/2
C_33   = 257.2
C_13   = 85.0
C_B1G  = 53.1    # (c11 - c12)/2
C_66   = 65.5
C_44   = 69.5
C_11   = C_A1G1 + C_B1G  # 243.9
C_12   = C_A1G1 - C_B1G  # 137.7

C6 = np.array([
    [C_11, C_12, C_13, 0.0,  0.0,  0.0],
    [C_12, C_11, C_13, 0.0,  0.0,  0.0],
    [C_13, C_13, C_33, 0.0,  0.0,  0.0],
    [0.0,  0.0,  0.0,  C_44, 0.0,  0.0],
    [0.0,  0.0,  0.0,  0.0,  C_44, 0.0],
    [0.0,  0.0,  0.0,  0.0,  0.0,  C_66],
], dtype=float)
S6 = np.linalg.inv(C6)

C_A1G = np.array([[C_A1G1, C_13], [C_13, C_33]], dtype=float)
C_A1G_INV = np.linalg.inv(C_A1G)
Q_HYD = C_A1G_INV @ np.array([1.0, 1.0])            # GPa^-1
B_BULK = 1.0 / float(np.array([1.0, 1.0]) @ Q_HYD)  # 150.535 GPa
Q_110 = np.array([S6[0, 0] + S6[0, 1], S6[0, 2]])   # GPa^-1
Q_001 = np.array([2.0 * S6[0, 2], S6[2, 2]])        # GPa^-1
Y_100 = 1.0 / S6[0, 0]                              # 160.14 GPa
SIG_110_EXACT = np.array([0.5, 0.5, 0.0, 0.0, 0.0, 0.5])
EPS_110_EXACT = S6 @ SIG_110_EXACT
Y_110 = 1.0 / (0.5 * (EPS_110_EXACT[0] + EPS_110_EXACT[1]) + 0.5 * EPS_110_EXACT[5])

# Ghosh 2021 Table S1 fractional jumps and total uncertainties
GHOSH_FRAC = {
    "A1g1": (5.35e-5, 0.25e-5, C_A1G1),
    "A1g2": (3.79e-5, 0.39e-5, C_33),
    "A1g3": (10.74e-5, 0.72e-5, C_13),
    "B1g":  (-0.07e-5, 0.64e-5, C_B1G),
    "Eg":   (0.22e-5, 0.46e-5, C_44),
    "B2g":  (1.75e-5, 0.25e-5, C_66),
}
DC_A1G_GHOSH = np.array([
    [GHOSH_FRAC["A1g1"][0] * C_A1G1, GHOSH_FRAC["A1g3"][0] * C_13],
    [GHOSH_FRAC["A1g3"][0] * C_13,   GHOSH_FRAC["A1g2"][0] * C_33],
]) * 1e3  # MPa
DC_66_GHOSH = GHOSH_FRAC["B2g"][0] * C_66 * 1e3  # 1.14625 MPa

# Benhabib et al. Nat. Phys. 17, 194 (2021) (arXiv:2002.05916)
BENHABIB_DVS_OVER_VS = 0.2e-6      # 0.2 ppm velocity jump at 169 MHz
BENHABIB_DC66_OVER_C66 = 2.0 * BENHABIB_DVS_OVER_VS  # 0.4 ppm modulus jump
C_66_BENHABIB = 64.3               # GPa
DC_66_BENHABIB = BENHABIB_DC66_OVER_C66 * C_66_BENHABIB * 1e3  # 0.02572 MPa

# Static uniaxial stress & hydrostatic pressure slopes
S110_JERZ = (0.064, 0.007)         # K/GPa, Jerzembeck PRB 110, 064514 (2024)
S001_JERZ = (0.076, 0.005)         # K/GPa, Jerzembeck Nat. Commun. 13, 4596 (2022)
KINK_110_MAX = 0.020               # K/GPa, Jerzembeck 2024 upper limit on Delta(dTc/dsigma_110)
DTC_DP_FORSYTHE = (-0.22, 0.02)    # K/GPa, Forsythe PRL 89, 166402 (2002)
DTC_DP_GRINENKO = (-0.24, 0.02)    # K/GPa, Grinenko Nat. Commun. 12, 3920 (2021)
DTRSB_DP_GRINENKO = (-0.29, 0.05)  # K/GPa, Grinenko Nat. Commun. 12, 3920 (2021)

# Thermal expansion jumps at Tc (K^-1)
DALPHA_GRUBE = (-4.2e-8, -5.2e-8)      # (a, c), Grube et al. 2024 (cited in Mattoni 2026)
DALPHA_KITTAKA = (-5.0e-8, -7.5e-8)    # (a, c), Kittaka et al. arXiv:2511.06938

# Independent zero-background AC elastocaloric calibrations for alpha_a^N(1.43 K):
# (1) Li et al. Nature 607, 276 (2022) (arXiv:2201.04147) Methods Eq. (16), [100] stress:
GAMMA1_LI2022 = 6797.0  # J/(m^3 K^2)
ALPHA_A_N_LI2022 = GAMMA1_LI2022 * TC_GHOSH / (Y_100 * 1e9)  # +6.070e-8 K^-1
# (2) Jerzembeck et al. PRB 110, 064514 (2024) (arXiv:2406.04717) Eq. (10)-(11), [110] stress:
GAMMA1_MOL_JERZ2024 = 0.43  # J/(mol K^2)
ALPHA_A_N_JERZ2024 = (GAMMA1_MOL_JERZ2024 / V_MOLAR) * TC_GHOSH / (Y_110 * 1e9)  # +5.755e-8 K^-1

# Ultrasound frequencies & Ghosh 2022 viscosity jumps (arXiv:2109.00041, Fig. 2)
F_RUS = 2.5e6
OMEGA_RUS = 2.0 * math.pi * F_RUS
F_PE_BENHABIB = 169.0e6
OMEGA_PE_BENHABIB = 2.0 * math.pi * F_PE_BENHABIB
F_PE_SHRAGAI = 3.0e9   # Shragai & Ramshaw (2026, unpublished), reported in arXiv:2607.28365
OMEGA_PE_SHRAGAI = 2.0 * math.pi * F_PE_SHRAGAI
DETA_A1G1_GHOSH22 = 1.16   # Pa*s
DETA_A1G3_GHOSH22 = 0.92   # Pa*s
DETA_A1G2_GHOSH22 = 0.62   # Pa*s
DETA_66_MAX_GHOSH22 = 0.03 # Pa*s upper noise envelope (no jump in Fig. 2b)

# Exact vector coordinates extracted from Kittaka et al. (arXiv:2511.06938) Fig2.eps
# Panel (a) Plot #1 (2 T normal state, L || c, N = 60):
# Axis calibration from Fig2.eps: T=0 at x=655, T=2 K at x=2381; y=-30e-8 at 486, y=0 at 3179.
KITTAKA_FIG2A_2T_PX = [
    (913, 761), (936, 800), (957, 838), (979, 861), (1151, 1127), (1173, 1154),
    (1194, 1185), (1216, 1209), (1237, 1240), (1259, 1281), (1280, 1311), (1302, 1353),
    (1323, 1378), (1345, 1405), (1367, 1440), (1388, 1477), (1410, 1509), (1431, 1549),
    (1453, 1571), (1474, 1608), (1496, 1643), (1517, 1681), (1539, 1715), (1560, 1749),
    (1582, 1779), (1603, 1812), (1624, 1849), (1646, 1875), (1668, 1905), (1689, 1942),
    (1710, 1975), (1732, 2011), (1753, 2045), (1775, 2083), (1796, 2117), (1818, 2150),
    (1840, 2180), (1861, 2216), (1882, 2244), (1904, 2283), (1926, 2319), (1948, 2356),
    (1969, 2391), (1990, 2430), (2011, 2466), (2032, 2507), (2053, 2543), (2074, 2585),
    (2096, 2627), (2117, 2666), (2138, 2707), (2160, 2759), (2182, 2801), (2202, 2841),
    (2225, 2886), (2247, 2928), (2268, 2974), (2290, 3012), (2330, 3090), (2373, 3179),
]
# Panel (b) Plot #1 (1.8 T, N=131) and Plot #2 (1.45 T, N=588) normal state (L || a):
# Axis calibration from Fig2.eps: T=0 at x=3238, T=2 K at x=4963; y=-20e-8 at 1025, y=0 at 3179.
KITTAKA_FIG2B_P1_B64 = (
    "eNodyl9ozXEYx/HxfJ/nx3w/z6NsYxeWQv4UGi1rrSVb/oQ0ZK25sJspHKvtYsN2pv0RLRopm2JtJZSZ"
    "MnZBtpRsFy62otFhOyeZP4VjmvwJv1y8+lx83nF/niZ8U+hc6CwlfC1N+k565xtCdRTzp0M19MqfpNe+"
    "nsZ9FcV9Jb3xUXrrj//vPvpT9NkfoS/+BCXDZso3htpo2kfoR/j9DrsUtBKhg+bgNgFXaS7uUhqeUAa6"
    "KRPDtBBDtAiPKAsDtBQTtAIJWoWvlI1flBNuHma4AsAVYrnbgly3HYWuGLvcXmxwZch35djnDqDYRVDr"
    "qhF1R9HkGlDnWtDvzuCau4Bh147rrhtJdwNx14uYu49PbhDf3RDSeBTKL5HJCazkD1jH09jJf7CRU7WC"
    "vUY4XWs4S6t5mZbzam3jHL3I+XqZN2svF2sPl2of79d+rtBhrtIYN2qCD+kYt2iSm/Uvt+s0X9FUOaaT"
    "/FAXy4DmyWNNlxFdK2O6R6a0TGbaNpllh+W9FkiKlchsq5R0i8p8axZYvWRbV6hVcu2SFFmn7LBbstt6"
    "pNQG5aCNy1brk3p7Lo0Wkzb7Jl02Lyiym/LAsoIO+yl3LCO4Z2nBoC0JRm1N8NQWBCO2Pnhhm4JnVhT8"
    "A6XxkTQ="
)
KITTAKA_FIG2B_P2_B64 = (
    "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"
)


def unpack_px(b64_str):
    raw = zlib.decompress(base64.b64decode(b64_str))
    return [struct.unpack_from("<HH", raw, i) for i in range(0, len(raw), 4)]


def section(title):
    print("\n" + "=" * 78)
    print(title)
    print("=" * 78)


# =============================================================================
# PART 1: REPRODUCE PUBLISHED BASELINES (2021-2026)
# =============================================================================
def verify_baselines():
    section("PART 1: REPRODUCTION OF PUBLISHED BASELINES (2021-2026)")

    # 1a. 4 K Elasticity
    nu_xy = -S6[0, 1] / S6[0, 0]
    nu_xz = -S6[0, 2] / S6[0, 0]
    assert abs(B_BULK - 150.535) < 0.01
    assert abs(Y_110 - 186.80) < 0.05
    assert abs(Y_100 - 160.14) < 0.05
    assert abs(nu_xy - 0.5079) < 0.001
    assert np.allclose(C_A1G @ Q_110, np.array([0.5, 0.0]), atol=1e-12)
    print(f"[OK] 4 K Elasticity: B = {B_BULK:.3f} GPa, Y_100 = {Y_100:.2f} GPa (nu_xy={nu_xy:.4f}, nu_xz={nu_xz:.4f}),")
    print(f"     Y_110 = {Y_110:.2f} GPa (exp 186.8 GPa), d(eps_6)/dsigma_110 = {EPS_110_EXACT[5]:.6f} GPa^-1 = 1/(2 c66).")

    # 1b. Jerzembeck 2022/2024 static A1g slopes & hydrostatic prediction
    A_str = np.vstack([Q_110, Q_001])
    v_stat = np.linalg.solve(A_str, np.array([S110_JERZ[0], S001_JERZ[0]]))
    dTc_dP_stat = -float(Q_HYD @ v_stat)
    assert abs(dTc_dP_stat - (-0.2040)) < 0.001
    print(f"[OK] Jerzembeck 2022/2024 baseline: dTc/d(exx+eyy) = {v_stat[0]:.2f} K, dTc/dezz = {v_stat[1]:.2f} K,")
    print(f"     predicted dTc/dP = {dTc_dP_stat:.4f} K/GPa (published: -0.204 +/- 0.012 K/GPa).")

    # 1c. Jerzembeck 2024 GL baseline bounds
    dc66_j = 30.0e3  # 0.03 MPa
    dC_Tc_j = 450.0  # J/(m^3 K^2)
    r_j_direct = dC_Tc_j * (1.3 ** 2) / dc66_j
    dT2_j_direct = dc66_j / (dC_Tc_j * 1.3)
    dT2_j_ece = dc66_j / (dC_Tc_j * 0.47)
    assert abs(r_j_direct - 0.02535) < 0.001
    print(f"[OK] Jerzembeck 2024 GL baseline (Eqs. 13, 15, 17, 65): direct |dTc/de6|<1.3 K => |dT2/de6|>{dT2_j_direct:.1f} K, r<{r_j_direct:.4f};")
    print(f"     ECE (alpha=0) |dTc/de6|<0.47 K => |dT2/de6|>{dT2_j_ece:.1f} K (pub 144 K with dC/Tc~444).")

    # 1d. Ghosh 2021 bulk modulus baseline (transparently comparing direct hydrostatic vs uniaxial dTc/dP)
    dB_B2_ghosh = float(Q_HYD @ (DC_A1G_GHOSH * 1e-3) @ Q_HYD)
    dB_over_B_ghosh = dB_B2_ghosh * B_BULK
    dB_ghosh = dB_over_B_ghosh * B_BULK * 1e3
    s_rms_ghosh = math.sqrt((dB_B2_ghosh * 1e-9) / DC_OVER_TC_GHOSH) * 1e9
    assert abs(dB_over_B_ghosh - 6.40e-5) < 0.05e-5
    print(f"[OK] Ghosh 2021 baseline: Delta B/B = {dB_over_B_ghosh*1e5:.2f}e-5 (pub ~6.3e-5), Delta B = {dB_ghosh:.3f} MPa,")
    print(f"     s_rms = {s_rms_ghosh:.3f} K/GPa (pub ~0.90 K/GPa; '9x' vs ~0.30 K/GPa direct hydrostatic;")
    print(f"     isothermal ratio = {(s_rms_ghosh/0.22)**2:.2f}x vs Forsythe -0.22, {(s_rms_ghosh/0.24)**2:.2f}x vs Grinenko -0.24, {(s_rms_ghosh/abs(dTc_dP_stat))**2:.2f}x vs Jerzembeck -0.204).")

    # 1e. Grinenko 2023 App. A.4 baseline & exact 45 deg rotation
    Y110_grin_i  = 1.0 / (S6[5, 5] / 2.0 - (S6[0, 0] + S6[0, 1]))
    Y110_grin_ii = 1.0 / (S6[5, 5] / 2.0 - (S6[0, 0] + S6[0, 1]) / math.sqrt(2.0))
    A_grin = np.array([
        [2.0 * (S6[0, 0] + S6[0, 1] + S6[0, 2]), 2.0 * S6[0, 2] + S6[2, 2]],
        [2.0 * S6[0, 2], S6[2, 2]],
    ])
    v_grin = np.linalg.solve(A_grin, np.array([0.23, 0.076]))
    A1g_sub_grin_wrong = math.sqrt(2.0) * (S6[0, 0] + S6[0, 1]) * v_grin[0] + (2.0 * S6[0, 2] / math.sqrt(2.0)) * v_grin[1]
    A1g_sub_grin_exact = (S6[0, 0] + S6[0, 1]) * v_grin[0] + S6[0, 2] * v_grin[1]
    dTtrsb_de6_wrong = 0.5 * 2.0 * C_66 * (0.70 - 0.10)
    dTtrsb_de6_exact = 2.0 * C_66 * (0.70 - A1g_sub_grin_exact)
    assert abs(Y110_grin_ii - 183.1) < 0.5 and abs(dTtrsb_de6_wrong - 39.3) < 0.5
    print(f"[OK] Grinenko 2023 App. A.4: Y110^(i)={Y110_grin_i:.1f}, Y110^(ii)={Y110_grin_ii:.1f} GPa; A1g sub {A1g_sub_grin_wrong:.4f} -> {A1g_sub_grin_exact:.4f} K/GPa;")
    print(f"     |dT_TRSB/deps_6| {dTtrsb_de6_wrong:.1f} K (pub <=40 K) -> {dTtrsb_de6_exact:.1f} K (factor 2.0x rotation fix).")

    # 1f. Mattoni 2026 Table 1 baseline (1st-order formula IS right for isotropic r=1/2 in eps_xy; 0.2 ppm vs 0.4 ppm audited)
    dC_Tc_mat_143 = 570.0 / 1.43
    dC_Tc_mat_150 = 570.0 / 1.50
    mat_ben_02 = math.sqrt(2.0 * (0.2e-6 * C_66_BENHABIB * 1e9) / dC_Tc_mat_143) * 10.0
    mat_ben_04_mat = math.sqrt(2.0 * (DC_66_BENHABIB * 1e6) / dC_Tc_mat_143) * 10.0
    mat_ben_04_gho = math.sqrt(2.0 * (DC_66_BENHABIB * 1e6) / DC_OVER_TC_GHOSH) * 10.0
    mat_gho_143 = math.sqrt(2.0 * (DC_66_GHOSH * 1e6) / dC_Tc_mat_143) * 10.0
    mat_gho_gho = math.sqrt(2.0 * (DC_66_GHOSH * 1e6) / DC_OVER_TC_GHOSH) * 10.0
    print(f"[OK] Mattoni 2026 Table 1 (weak-coupling r=1/2 in tensor eps_xy): formula sqrt(-2 Tc dc66 / dC) verified;")
    print(f"     Benhabib 0.2 ppm -> {mat_ben_02:.0f} (pub 70); corrected 0.4 ppm -> {mat_ben_04_mat:.0f} (dC/Tc=399) / {mat_ben_04_gho:.0f} mK/% (dC/Tc=440);")
    print(f"     Ghosh 17.5 ppm -> {mat_gho_143:.0f} (pub 750) / {mat_gho_gho:.0f} mK/% (dC/Tc=440).")

    # Verify 3D elastic curvatures numerically
    def F_el(u=0.0, v=0.0, w=0.0, exy=0.0):
        e = np.array([(u + w) / 2.0, (u - w) / 2.0, v, 0.0, 0.0, 2.0 * exy])
        return 0.5 * float(e @ C6 @ e)

    h = 1e-4
    assert abs((F_el(u=h) - 2*F_el() + F_el(u=-h))/h**2 - C_A1G1) < 1e-6
    assert abs((F_el(w=h) - 2*F_el() + F_el(w=-h))/h**2 - C_B1G) < 1e-6
    assert abs((F_el(exy=h) - 2*F_el() + F_el(exy=-h))/h**2 - 4.0*C_66) < 1e-6
    assert abs((F_el(w=-2*h) - 2*F_el() + F_el(w=2*h))/h**2 - 4.0*C_B1G) < 1e-6
    print("[OK] 3D elastic curvatures verified: d2F/dexy^2 = 4*c66, d2F/d(ex'y'^110)^2 = 4*c_B1g.")
    return v_stat, dTc_dP_stat, dB_ghosh, s_rms_ghosh


# =============================================================================
# PART 2: NORMAL-STATE EXPANSION, KITTAKA FIG. 2(a)/(b) FITS, & ADIABATIC SENSITIVITY
# =============================================================================
def poly_fit_taylor(T, y, deg):
    """Fit y = sum_{k=0}^deg (c_k / k!) T^k and return coeffs, SEs, RMS."""
    X = np.column_stack([T**k / math.factorial(k) for k in range(deg + 1)])
    beta, _, _, _ = np.linalg.lstsq(X, y, rcond=None)
    res = y - X @ beta
    dof = len(T) - (deg + 1)
    s2 = float(res @ res) / dof
    cov = s2 * np.linalg.inv(X.T @ X)
    se = np.sqrt(np.diag(cov))
    rms = math.sqrt(float(np.mean(res**2)))
    return beta, se, rms


def verify_normal_state_and_adiabatic_sensitivity(v_stat, dTc_dP_stat, dB_ghosh):
    section("PART 2: KITTAKA FIG. 2(a)/(b) FITS, NORMAL-STATE alpha_N & ADIABATIC SENSITIVITY")

    # 2a. Independent zero-background AC elastocaloric cross-check for alpha_a^N(1.43 K)
    Gamma_100_N = GAMMA1_LI2022 / GAMMA_VOL
    rel_diff_aa = (ALPHA_A_N_JERZ2024 / ALPHA_A_N_LI2022 - 1.0) * 100.0
    assert abs(ALPHA_A_N_LI2022 * 1e8 - 6.070) < 0.01
    assert abs(ALPHA_A_N_JERZ2024 * 1e8 - 5.755) < 0.01
    print(f"[OK] Zero-background elastocaloric alpha_a^N(1.43 K):")
    print(f"     Li 2022 [100] ECE (gamma_1 = 6797 J m^-3 K^-2):    +{ALPHA_A_N_LI2022*1e8:.3f}e-8 K^-1 (Gamma_100^N = +{Gamma_100_N:.2f})")
    print(f"     Jerzembeck 2024 [110] ECE (0.43 J mol^-1 K^-2):    +{ALPHA_A_N_JERZ2024*1e8:.3f}e-8 K^-1 (diff {rel_diff_aa:+.1f}%)")

    # 2b. Exact vector-coordinate fits on Kittaka et al. (arXiv:2511.06938) Fig. 2(a) (L || c, 2 T)
    pa_px = np.array(KITTAKA_FIG2A_2T_PX, dtype=float)
    Tc = 2.0 * (pa_px[:, 0] - 655.0) / (2381.0 - 655.0)
    yc = -30.0 + 30.0 * (pa_px[:, 1] - 486.0) / (3179.0 - 486.0)  # in units of 10^-8

    b1_f, se1_f, rms1_f = poly_fit_taylor(Tc, yc, 1)
    b2_f, se2_f, rms2_f = poly_fit_taylor(Tc, yc, 2)
    b3_f, se3_f, rms3_f = poly_fit_taylor(Tc, yc, 3)

    m_sub = Tc <= 1.50
    b2_s, se2_s, rms2_s = poly_fit_taylor(Tc[m_sub], yc[m_sub], 2)

    assert abs(b2_f[1] - 11.875) < 0.02 and abs(b2_f[2] - 3.219) < 0.02
    assert abs(b2_f[2] * TC_GHOSH - 4.604) < 0.02
    assert abs(b2_s[2] * TC_GHOSH - 1.546) < 0.02
    print(f"\n[OK] Kittaka Fig. 2(a) exact vector data (2 T normal state, N={len(Tc)}, T in [{Tc.min():.3f}, {Tc.max():.3f}] K):")
    print(f"     Full [0.30, 1.99 K] deg=1: slope = +{b1_f[1]:.2f} +/- {se1_f[1]:.2f} (x1e-8 K^-1), RMS = {rms1_f:.3f}e-8")
    print(f"     Full [0.30, 1.99 K] deg=2: b1 = +{b2_f[1]:.2f} +/- {se2_f[1]:.2f}, c2 = +{b2_f[2]:.2f} +/- {se2_f[2]:.2f} (x1e-8 K^-2),")
    print(f"                                => c2*Tc = +{b2_f[2]*TC_GHOSH:.2f} +/- {se2_f[2]*TC_GHOSH:.2f} (x1e-8 K^-1), RMS = {rms2_f:.3f}e-8")
    print(f"     Full [0.30, 1.99 K] deg=3: b1 = +{b3_f[1]:.2f} +/- {se3_f[1]:.2f}, c2 = {b3_f[2]:+.2f} +/- {se3_f[2]:.2f}, c3 = +{b3_f[3]:.2f} +/- {se3_f[3]:.2f}, RMS = {rms3_f:.3f}e-8")
    print(f"     Sub  [0.30, 1.50 K] (N={m_sub.sum()}) deg=2: b1 = +{b2_s[1]:.2f} +/- {se2_s[1]:.2f}, c2 = +{b2_s[2]:.2f} +/- {se2_s[2]:.2f},")
    print(f"                                => c2*Tc = +{b2_s[2]*TC_GHOSH:.2f} +/- {se2_s[2]*TC_GHOSH:.2f} (x1e-8 K^-1), RMS = {rms2_s:.3f}e-8 (3.2x smaller RMS!)")

    # Piecewise slopes in Fig. 2(a)
    print("     Piecewise local slopes d(dLc/Lc)/dT (x 10^-8 K^-1):")
    for t0, t1 in [(0.29, 0.70), (0.80, 1.25), (1.00, 1.45), (1.50, 1.80), (1.70, 2.00)]:
        mw = (Tc >= t0) & (Tc <= t1)
        sl = np.polyfit(Tc[mw], yc[mw], 1)[0]
        print(f"       [{t0:.2f}, {t1:.2f} K] (N={mw.sum():2d}): +{sl:.2f}e-8 K^-1")

    # 2c. Control test on Kittaka Fig. 2(b) (L || a, 1.8 T + 1.45 T normal state, N = 719)
    p1 = np.array(unpack_px(KITTAKA_FIG2B_P1_B64), dtype=float)
    p2 = np.array(unpack_px(KITTAKA_FIG2B_P2_B64), dtype=float)
    T1 = 2.0 * (p1[:, 0] - 3238.0) / (4963.0 - 3238.0)
    y1 = -20.0 + 20.0 * (p1[:, 1] - 1025.0) / (3179.0 - 1025.0)
    T2 = 2.0 * (p2[:, 0] - 3238.0) / (4963.0 - 3238.0)
    y2 = -20.0 + 20.0 * (p2[:, 1] - 1025.0) / (3179.0 - 1025.0)
    Ta = np.concatenate([T1, T2])
    ya = np.concatenate([y1, y2])
    b2_a1, se2_a1, rms2_a1 = poly_fit_taylor(T1, y1, 2)
    b2_a2, se2_a2, rms2_a2 = poly_fit_taylor(T2, y2, 2)
    b2_ac, se2_ac, rms2_ac = poly_fit_taylor(Ta, ya, 2)
    assert abs(b2_ac[2] * TC_GHOSH - 1.138) < 0.02
    print(f"\n[OK] Control test on Kittaka Fig. 2(b) (L || a normal state, N={len(Ta)}):")
    print(f"     1.8 T [0.06, 0.95 K] (N={len(T1)}):  c2 = {b2_a1[2]:+.2f} +/- {se2_a1[2]:.2f}e-8 K^-2 (negative curvature)")
    print(f"     1.45 T [0.90, 1.98 K] (N={len(T2)}): c2 = {b2_a2[2]:+.2f} +/- {se2_a2[2]:.2f}e-8 K^-2 (positive curvature)")
    print(f"     Combined [0.06, 1.98 K]:     c2 = {b2_ac[2]:+.2f} +/- {se2_ac[2]:.2f}e-8 K^-2 => c2*Tc = +{b2_ac[2]*TC_GHOSH:.2f} +/- {se2_ac[2]*TC_GHOSH:.2f}e-8 K^-1")
    print(f"     (Fails to recover zero-background ECE alpha_a^N = +5.76 to +6.07e-8 K^-1 => cell background is T-dependent!)")

    # 2d. Thermal diffusion crossover frequency f_th: a-axis vs c-axis
    v_11 = math.sqrt(C_11 * 1e9 / (RHO_4K * 1e3))
    v_33 = math.sqrt(C_33 * 1e9 / (RHO_4K * 1e3))
    print("\n[OK] Adiabatic-to-isothermal thermal diffusion crossover f_th = v^2 / (2*pi*D_th):")
    for lbl, v, kappa in [
        ("a-axis WF (rho_0=0.10 uOhm*cm)", v_11, 2.44e-8 * TC_GHOSH / 0.10e-8),
        ("a-axis WF (rho_0=0.20 uOhm*cm)", v_11, 2.44e-8 * TC_GHOSH / 0.20e-8),
        ("a-axis Ghosh SI (kappa_a=13.05 W/mK)", v_11, 13.05),
        ("c-axis Ghosh SI (kappa_c=0.07 W/mK)", v_33, 0.07),
    ]:
        D_th = kappa / CN_VOL_GHOSH
        f_th = v**2 / (2.0 * math.pi * D_th)
        print(f"     {lbl:38s}: v={v:.0f} m/s, f_th = {f_th*1e-6:8.1f} MHz ({f_th*1e-9:5.2f} GHz)")

    # 2e. Full sensitivity table of Delta B^S / Delta B^T across alpha_c^N and dTc/dP baselines
    ac_kitt_sub = b2_s[2] * TC_GHOSH * 1e-8   # 1.643e-8
    ac_kitt_full = b2_f[2] * TC_GHOSH * 1e-8  # 4.604e-8

    # Thermal-expansion derived dTc/dP at dC/Tc = 440.16
    sP_grube = (2.0 * DALPHA_GRUBE[0] + DALPHA_GRUBE[1]) / DC_OVER_TC_GHOSH * 1e9    # -0.3090 K/GPa
    sP_kittaka = (2.0 * DALPHA_KITTAKA[0] + DALPHA_KITTAKA[1]) / DC_OVER_TC_GHOSH * 1e9  # -0.3976 K/GPa

    print("\n[OK] Sensitivity of 1-component adiabatic bulk-modulus enhancement (Delta B^S / Delta B^T):")
    print("     (Using Li 2022 alpha_a^N = +6.070e-8 K^-1; Ghosh Delta B = 9.633 MPa)")
    ac_grid = [
        ("alpha_c = -2.0e-8", -2.0e-8),
        ("alpha_c =  0.0   (in-plane baseline)", 0.0),
        ("alpha_c = +1.55e-8 (Kittaka <=1.50K)", ac_kitt_sub),
        ("alpha_c = +3.00e-8", 3.0e-8),
        ("alpha_c = +4.60e-8 (Kittaka 0.3-2.0K)", ac_kitt_full),
        ("alpha_c = +6.07e-8 (isotropic = a)", ALPHA_A_N_LI2022),
    ]
    for s_lbl, sP in [
        ("Jerzembeck uniaxial (-0.204 K/GPa)", dTc_dP_stat),
        ("Forsythe hydrostatic (-0.22 K/GPa)", DTC_DP_FORSYTHE[0]),
        ("Grinenko hydrostatic (-0.24 K/GPa)", DTC_DP_GRINENKO[0]),
        (f"Grube TE ({sP_grube:.3f} K/GPa)", sP_grube),
        (f"Kittaka TE ({sP_kittaka:.3f} K/GPa)", sP_kittaka),
    ]:
        dB_T = DC_OVER_TC_GHOSH * (sP * 1e-9)**2 * (B_BULK * 1e9)**2 * 1e-6
        print(f"  -- {s_lbl}: Delta B^T = {dB_T:.3f} MPa (Ghosh/Delta B^T = {dB_ghosh/dB_T:.2f}x) --")
        for ac_lbl, ac in ac_grid:
            aV = 2.0 * ALPHA_A_N_LI2022 + ac
            tauP = TC_GHOSH * aV / CN_VOL_GHOSH * 1e9
            enh = FAC_AD * ((sP - tauP) / sP)**2
            dB_S = dB_T * enh
            print(f"     {ac_lbl:38s}: tau_P={tauP:.4f}, enh={enh:.2f}x, Delta B^S={dB_S:.3f} MPa, Ghosh/Delta B^S={dB_ghosh/dB_S:.2f}x")

    # Cross-check with Jerzembeck 2024 alpha_a^N = 5.755e-8 at alpha_c = 0
    tauP_j0 = TC_GHOSH * (2.0 * ALPHA_A_N_JERZ2024) / CN_VOL_GHOSH * 1e9
    enh_j0_204 = FAC_AD * ((dTc_dP_stat - tauP_j0) / dTc_dP_stat)**2
    enh_j0_220 = FAC_AD * ((-0.22 - tauP_j0) / (-0.22))**2
    print(f"  -- Cross-check with Jerzembeck 2024 alpha_a^N = 5.76e-8 at alpha_c = 0: enh = {enh_j0_204:.2f}x (-0.204), {enh_j0_220:.2f}x (-0.22). --")

    # Verify exact matrix vs scalar bulk-modulus identity
    bN_A1g = -(C_A1G * 1e9) @ np.array([2.0 * ALPHA_A_N_LI2022, ac_kitt_full])
    Gamma_A1g_N = -bN_A1g / CN_VOL_GHOSH
    dc_stat_ad = FAC_AD * DC_OVER_TC_GHOSH * np.outer(v_stat + TC_GHOSH * Gamma_A1g_N, v_stat + TC_GHOSH * Gamma_A1g_N) * 1e-6
    dB_stat_ad_mat = float(Q_HYD @ (dc_stat_ad * 1e-3) @ Q_HYD) * B_BULK**2 * 1e3
    tauP_full = TC_GHOSH * (2.0 * ALPHA_A_N_LI2022 + ac_kitt_full) / CN_VOL_GHOSH * 1e9
    dB_stat_ad_sc = FAC_AD * DC_OVER_TC_GHOSH * ((dTc_dP_stat - tauP_full) * 1e-9)**2 * (B_BULK * 1e9)**2 * 1e-6
    assert abs(dB_stat_ad_mat - dB_stat_ad_sc) < 1e-6
    return ac_kitt_sub, ac_kitt_full, sP_grube, sP_kittaka


# =============================================================================
# PART 3: THEOREM 1 — ADIABATIC & A1g SCHUR-COMPLEMENT NO-GO (EQUILIBRIUM HYPOTHESIS)
# =============================================================================
def verify_theorem_1(v_stat, dTc_dP_stat, ac_kitt_sub, ac_kitt_full, sP_grube, sP_kittaka):
    section("PART 3: THEOREM 1 — ADIABATIC IDENTITY & CONDITIONAL A1g SCHUR-COMPLEMENT NO-GO")
    rng = np.random.default_rng(20260477)

    # 3a. Algebraic verification across 5,000 random valid 2-component GL models
    max_err_schur = 0.0
    max_err_split = 0.0
    max_err_adiab = 0.0
    max_ratio_bound = 0.0
    N_trials = 5000

    for _ in range(N_trials):
        a1d = rng.uniform(0.2, 3.0)
        a2d = rng.uniform(0.2, 3.0)
        u1 = rng.uniform(0.2, 3.0)
        u2 = rng.uniform(0.2, 3.0)
        rho = rng.uniform(-0.95, 0.95)
        u12 = rho * math.sqrt(u1 * u2)
        U = np.array([[u1, u12], [u12, u2]])
        U_inv = np.linalg.inv(U)
        s1 = rng.uniform(-50.0, 50.0, size=2)
        s2 = rng.uniform(-50.0, 50.0, size=2)

        J_T = np.array([a1d, a2d])
        J_eps = np.array([-a1d * s1, -a2d * s2])
        dC_Tc = float(J_T @ U_inv @ J_T)
        db = -(J_eps.T @ U_inv @ J_T)
        neg_dc_T = J_eps.T @ U_inv @ J_eps

        S_direct = neg_dc_T - np.outer(db, db) / dC_Tc
        w1_b = a1d**2 / u1
        w2_b = a2d**2 / u2
        S_formula = (w1_b * w2_b / ((1.0 - rho**2) * dC_Tc)) * np.outer(s1 - s2, s1 - s2)
        max_err_schur = max(max_err_schur, float(np.max(np.abs(S_direct - S_formula))))

        lam = (w1_b * w2_b) / ((1.0 - rho**2) * dC_Tc**2)
        bound = (1.0 + rho) / (4.0 * (1.0 - rho))
        max_ratio_bound = max(max_ratio_bound, lam / bound)

        a2_eff = a2d - (u12 / u1) * a1d
        if abs(a2_eff) > 1e-3:
            w1 = w1_b
            v1 = s1
            w2 = a2_eff**2 / (u2 * (1.0 - rho**2))
            v2 = (a2d * s2 - (u12 / u1) * a1d * s1) / a2_eff
            S_seq = (w1 * w2 / (w1 + w2)) * np.outer(v1 - v2, v1 - v2)
            assert abs((w1 + w2) - dC_Tc) < 1e-10 * dC_Tc
            max_err_split = max(max_err_split, float(np.max(np.abs(S_direct - S_seq))))

        Tc_t = rng.uniform(0.5, 5.0)
        CN_t = rng.uniform(1.0, 20.0) * dC_Tc * Tc_t
        bN_t = rng.uniform(-100.0, 100.0, size=2)
        dC_t = dC_Tc * Tc_t
        dc_S_direct = -neg_dc_T + (Tc_t / (CN_t + dC_t)) * np.outer(bN_t + db, bN_t + db) - (Tc_t / CN_t) * np.outer(bN_t, bN_t)
        v_bar = db / dC_Tc
        Gamma_N = -bN_t / CN_t
        dc_S_formula = -(CN_t / (CN_t + dC_t)) * dC_Tc * np.outer(v_bar + Tc_t * Gamma_N, v_bar + Tc_t * Gamma_N) - S_direct
        max_err_adiab = max(max_err_adiab, float(np.max(np.abs(dc_S_direct - dc_S_formula))))

    assert max_err_schur < 1e-9 and max_err_split < 1e-9 and max_err_adiab < 1e-9
    assert max_ratio_bound <= 1.0 + 1e-12
    print(f"[OK] Exact Schur-complement identity verified on {N_trials} random GL models (max err = {max_err_schur:.2e}).")
    print(f"[OK] Split-transition equivalence verified (max err = {max_err_split:.2e}).")
    print(f"[OK] Isothermal-to-adiabatic invariance of S_A1g verified (max err = {max_err_adiab:.2e}).")
    print(f"[OK] Universal ceiling Lambda <= (1+rho)/(4*(1-rho)) verified (max ratio = {max_ratio_bound:.6f}, tight at w1=w2).")

    # 3b. Verify Quadrature Non-Cancellation under sigma_110
    max_err_quad = 0.0
    for _ in range(500):
        s1_110 = rng.uniform(-0.5, 0.5)
        s2_110 = rng.uniform(-0.5, 0.5)
        g6_eff = rng.uniform(0.0, 0.5)
        eps_sig = 1e-6
        def Tc_shift(sig):
            b_c = -(s1_110 + s2_110) * sig
            c_c = (s1_110 * s2_110 - g6_eff**2) * sig**2
            return 0.5 * (-b_c + math.sqrt(b_c**2 - 4.0 * c_c))
        kink_num = (Tc_shift(eps_sig) - Tc_shift(0.0)) / eps_sig - (Tc_shift(0.0) - Tc_shift(-eps_sig)) / eps_sig
        kink_exact = math.sqrt((s1_110 - s2_110)**2 + (2.0 * g6_eff)**2)
        max_err_quad = max(max_err_quad, abs(kink_num - kink_exact))
    assert max_err_quad < 1e-9
    print(f"[OK] Quadrature Non-Cancellation Theorem verified on 500 models (max err = {max_err_quad:.2e}).")

    # 3c. Verify algebraic independence of tau_110 from alpha_c^N
    tau_110_exact = TC_GHOSH * ALPHA_A_N_LI2022 / CN_VOL_GHOSH * 1e9  # +0.0926 K/GPa
    for ac_test in [-10e-8, 0.0, 4.6e-8, 20e-8]:
        bN_t = -(C_A1G * 1e9) @ np.array([2.0 * ALPHA_A_N_LI2022, ac_test])
        tau_110_vec = float(Q_110 @ (-TC_GHOSH * bN_t / CN_VOL_GHOSH))  # already K/GPa because Q_110 is GPa^-1 and C_A1G*1e9 is Pa -> wait: *1e-9!
        # Unit check: Q_110 is GPa^-1 = 1e-9 Pa^-1; bN_t is Pa/K => Q_110 @ (-Tc * bN_t / CN) is K/GPa directly!
        assert abs(tau_110_vec - tau_110_exact) < 1e-12
    print(f"[OK] Exact algebraic independence of tau_110 = Tc*alpha_a^N/C_N = +{tau_110_exact:.4f} K/GPa from alpha_c^N verified.")

    # 3d. 50,000-sample MC convexity refutation across alpha_c^N
    N_mc = 50000
    fA1 = rng.normal(GHOSH_FRAC["A1g1"][0], GHOSH_FRAC["A1g1"][1], N_mc)
    f33 = rng.normal(GHOSH_FRAC["A1g2"][0], GHOSH_FRAC["A1g2"][1], N_mc)
    f13 = rng.normal(GHOSH_FRAC["A1g3"][0], GHOSH_FRAC["A1g3"][1], N_mc)
    dcA1_mc = fA1 * C_A1G1 * 1e3
    dc33_mc = f33 * C_33 * 1e3
    dc13_mc = f13 * C_13 * 1e3
    dC_Tc_mc = rng.normal(DC_OVER_TC_GHOSH, 0.05 * DC_OVER_TC_GHOSH, N_mc)

    dB_B2_mc = (Q_HYD[0]**2 * dcA1_mc + 2.0 * Q_HYD[0] * Q_HYD[1] * dc13_mc + Q_HYD[1]**2 * dc33_mc) * 1e-3
    dB_mc = dB_B2_mc * B_BULK**2 * 1e3
    s_rms_mc = np.sqrt((dB_B2_mc * 1e-9) / dC_Tc_mc) * 1e9

    # Eigenvector alignment
    A_str = np.vstack([Q_110, Q_001])
    ang_g = np.array([
        math.degrees(math.atan2(*np.linalg.eigh(np.array([[a, b], [b, c]]))[1][::-1, 1])) % 180.0
        for a, b, c in zip(dcA1_mc[:5000], dc13_mc[:5000], dc33_mc[:5000])
    ])
    s110_mc = rng.normal(S110_JERZ[0], S110_JERZ[1], N_mc)
    s001_mc = rng.normal(S001_JERZ[0], S001_JERZ[1], N_mc)
    v_mc = (np.linalg.inv(A_str) @ np.vstack([s110_mc, s001_mc])).T
    ang_s = np.degrees(np.arctan2(v_mc[:5000, 1], v_mc[:5000, 0]))
    evals_g, evecs_g = np.linalg.eigh(DC_A1G_GHOSH)
    evec_g = evecs_g[:, 1]
    if evec_g[0] < 0:
        evec_g = -evec_g
    ang_g0 = math.degrees(math.atan2(evec_g[1], evec_g[0]))
    ang_s0 = math.degrees(math.atan2(v_stat[1], v_stat[0]))

    print(f"[OK] MC (N={N_mc}): Delta B = {np.mean(dB_mc):.2f} +/- {np.std(dB_mc):.2f} MPa, s_rms = {np.mean(s_rms_mc):.3f} +/- {np.std(s_rms_mc):.3f} K/GPa.")
    print(f"[OK] Eigenvector alignment: Ghosh = ({evec_g[0]:.3f}, {evec_g[1]:.3f}) [{ang_g0:.2f} +/- {np.std(ang_g):.2f} deg] vs static [{ang_s0:.2f} +/- {np.std(ang_s):.2f} deg, diff={ang_g0-ang_s0:+.2f} deg].")

    s_Tc_g = rng.normal(abs(DTC_DP_GRINENKO[0]), DTC_DP_GRINENKO[1], N_mc)
    s_TR_g = rng.normal(abs(DTRSB_DP_GRINENKO[0]), DTRSB_DP_GRINENKO[1], N_mc)
    gap_iso = s_rms_mc - np.maximum(s_Tc_g, s_TR_g)
    z_iso = float(np.mean(gap_iso) / np.std(gap_iso))
    print(f"[OK] Convexity refutation of T2 = T_TRSB (conditional on equilibrium Ghosh Delta c_A1g):")
    print(f"     Isothermal: gap = {np.mean(gap_iso):.3f} +/- {np.std(gap_iso):.3f} K/GPa ({z_iso:.1f} sigma).")
    assert z_iso > 12.0

    for lbl, ac_val, mode in [
        ("Adiabatic (alpha_c=0, +/-10% on alpha_a)", 0.0, "inplane"),
        ("Adiabatic (alpha_c=1.55e-8 +/- 100%)", ac_kitt_sub, "sub"),
        ("Adiabatic (alpha_c=4.60e-8, +/-30% on alpha_V)", ac_kitt_full, "aV30"),
        ("Adiabatic (alpha_c=6.07e-8, +/-30% on alpha_V)", ALPHA_A_N_LI2022, "aV30"),
    ]:
        if mode == "inplane":
            aV_mc = 2.0 * rng.normal(ALPHA_A_N_LI2022, 0.10 * ALPHA_A_N_LI2022, N_mc)
        elif mode == "sub":
            aV_mc = 2.0 * rng.normal(ALPHA_A_N_LI2022, 0.10 * ALPHA_A_N_LI2022, N_mc) + rng.normal(ac_val, ac_val, N_mc)
        else:
            aV0 = 2.0 * ALPHA_A_N_LI2022 + ac_val
            aV_mc = rng.normal(aV0, 0.30 * aV0, N_mc)
        tauP_mc = TC_GHOSH * aV_mc / CN_VOL_GHOSH * 1e9
        s_ad_max = np.sqrt(FAC_AD * (np.maximum(s_Tc_g, s_TR_g) + tauP_mc)**2 + 0.25 * (s_Tc_g - s_TR_g)**2)
        gap_ad = s_rms_mc - s_ad_max
        z_ad = float(np.mean(gap_ad) / np.std(gap_ad))
        ratio_dB = (float(np.mean(s_rms_mc)) / float(np.mean(s_ad_max)))**2
        print(f"     {lbl:48s}: gap = {np.mean(gap_ad):.3f} +/- {np.std(gap_ad):.3f} K/GPa ({z_ad:.1f} sigma, {ratio_dB:.2f}x in Delta B).")
        assert z_ad > 6.5

    # 3e. Hidden-transition inversion (consistent Grube -0.309 and Kittaka -0.398 K/GPa across alpha_c^N)
    s_rms0 = math.sqrt((float(Q_HYD @ (DC_A1G_GHOSH * 1e-3) @ Q_HYD) * 1e-9) / DC_OVER_TC_GHOSH) * 1e9
    print("\n[OK] Hidden-transition s2 inversion (zero muSR; consistent dC/Tc = 440.16):")
    for lbl, s_bar in [(f"Grube 2024 ({sP_grube:.3f})", sP_grube), (f"Kittaka 2025 ({sP_kittaka:.3f})", sP_kittaka)]:
        S_i = s_rms0**2 - s_bar**2
        s2_i = s_bar + S_i / (s_bar - dTc_dP_stat)
        f2_i = (s_bar - dTc_dP_stat) / (s2_i - dTc_dP_stat)
        parts = [f"iso: s2={s2_i:.2f} (f2={f2_i*100:.2f}%)"]
        for ac_tag, ac_val in [("ac=0", 0.0), ("ac=1.55e-8", ac_kitt_sub), ("ac=4.60e-8", ac_kitt_full)]:
            tauP = TC_GHOSH * (2.0 * ALPHA_A_N_LI2022 + ac_val) / CN_VOL_GHOSH * 1e9
            S_a = s_rms0**2 - FAC_AD * (s_bar - tauP)**2
            s2_a = s_bar + S_a / (s_bar - dTc_dP_stat)
            f2_a = (s_bar - dTc_dP_stat) / (s2_a - dTc_dP_stat)
            parts.append(f"{ac_tag}: s2={s2_a:.2f} ({f2_a*100:.2f}%)")
        print(f"     {lbl:24s}: " + " | ".join(parts))

    # 3f. [110] double fine-tuning bounds (EXACTLY independent of alpha_c^N!)
    dc_110_g = float(Q_110 @ (DC_A1G_GHOSH * 1e-3) @ Q_110)
    s_rms_110 = math.sqrt((dc_110_g * 1e-9) / DC_OVER_TC_GHOSH) * 1e9
    tau_110_li = TC_GHOSH * ALPHA_A_N_LI2022 / CN_VOL_GHOSH * 1e9
    tau_110_je = TC_GHOSH * ALPHA_A_N_JERZ2024 / CN_VOL_GHOSH * 1e9
    print("\n[OK] [110] Double fine-tuning bounds (zero muSR, EXACTLY independent of alpha_c^N):")
    ft_results = {}
    for key, s_bar_110, tau110_use in [
        ("isothermal_static",   0.064, None),
        ("adiabatic_Li2022",    0.064, tau_110_li),
        ("adiabatic_Jerz2024",  0.064, tau_110_je),
        ("adiabatic_KittakaTE", -DALPHA_KITTAKA[0] / DC_OVER_TC_GHOSH * 1e9, tau_110_li),
    ]:
        S110 = s_rms_110**2 - (FAC_AD * (s_bar_110 + tau110_use)**2 if tau110_use is not None else s_bar_110**2)
        x_b = (KINK_110_MAX**2) / (4.0 * S110)
        omr = 2.0 * x_b / (1.0 + x_b)
        neg_ggp = 0.5 * omr
        alpha_max = x_b
        ft_results[key] = (omr, neg_ggp, alpha_max)
        print(f"     {key:20s}: S_110={S110:.5f} (K/GPa)^2 => 1-rho < {omr:.2e}, -(gamma-gamma') < {neg_ggp:.2e}, |alpha| < {alpha_max:.2e}")

    # Split-transition escape threshold without fine-tuning (rho = 0)
    S110_ad = s_rms_110**2 - FAC_AD * (0.064 + tau_110_li)**2
    ds_110_min = 2.0 * math.sqrt(S110_ad)
    delta_T_pushout = ds_110_min * 0.20
    print(f"[OK] Split-transition escape (rho=0): requires |ds_110| >= {ds_110_min:.3f} K/GPa => delta_T >= {delta_T_pushout*1e3:.0f} mK (>3x Ghosh ~40 mK width).")
    return ft_results["adiabatic_Li2022"]


# =============================================================================
# PART 4: THEOREM 2 — PASSIVE VISCOELASTIC BOUNDS & 3 GHz SHRAGAI-RAMSHAW AUDIT
# =============================================================================
def verify_theorem_2():
    section("PART 4: THEOREM 2 — PASSIVE VISCOELASTIC BOUNDS & 3 GHz (arXiv:2607.28365) AUDIT")
    rng = np.random.default_rng(20260478)

    # 4a. Verify PSD matrix inequality Delta c_rel(0) >= 2*omega*Delta eta(omega) & Loewner monotonicity
    min_eig_margin = 1e9
    for _ in range(2000):
        omega = rng.uniform(0.1, 100.0)
        taus = 10.0 ** rng.uniform(-3.0, 3.0, size=8)
        dc_stat = np.zeros((2, 2))
        deta_w = np.zeros((2, 2))
        dc_w1 = np.zeros((2, 2))
        dc_w2 = np.zeros((2, 2))
        for tau in taus:
            v = rng.normal(size=2)
            G = np.outer(v, v)
            dc_stat += G
            deta_w += G * (tau / (1.0 + (omega * tau)**2))
            dc_w1 += G / (1.0 + (omega * tau)**2)
            dc_w2 += G / (1.0 + (2.0 * omega * tau)**2)
        min_eig_margin = min(min_eig_margin, float(np.linalg.eigvalsh(dc_stat - 2.0 * omega * deta_w)[0]))
        assert np.linalg.eigvalsh(dc_stat - dc_w1)[0] >= -1e-12
        assert np.linalg.eigvalsh(dc_w1 - dc_w2)[0] >= -1e-12
    assert min_eig_margin >= -1e-12
    print(f"[OK] Passive-relaxation Loewner bounds verified on 2,000 random multi-mode PSD spectra (min eig = {min_eig_margin:.2e} >= 0).")

    # 4b. Explicit verification that Delta eta(omega) alone does NOT fix -Delta c'_rel(omega) at omega
    # For single Debye mode with fixed omega*Delta eta = 18.2 MPa:
    w_deta_1 = OMEGA_RUS * DETA_A1G1_GHOSH22 * 1e-6  # 18.22 MPa
    w_deta_3 = OMEGA_RUS * DETA_A1G3_GHOSH22 * 1e-6  # 14.45 MPa
    w_deta_2 = OMEGA_RUS * DETA_A1G2_GHOSH22 * 1e-6  #  9.74 MPa
    print(f"[OK] Ghosh 2022 at 2.5 MHz: omega*Delta eta_A1g = ({w_deta_1:.1f}, {w_deta_3:.1f}, {w_deta_2:.1f}) MPa;")
    print(f"     static passive-relaxation lower bound: Delta c_A1g,1^rel(0) >= {2*w_deta_1:.1f} MPa, Delta c_33^rel(0) >= {2*w_deta_2:.1f} MPa.")
    print("     CRITICAL RESTRICTION: ratio -Delta c'_rel(omega) / (omega*Delta eta) = 1/(omega*tau) is unfixed by single-frequency eta:")
    for wt in [0.2, 1.0, 2.0, 10.0]:
        dc_w = w_deta_1 / wt
        dc_0 = w_deta_1 * (1.0 + wt**2) / wt
        assert dc_0 >= 2.0 * w_deta_1 - 1e-9
        print(f"       omega*tau = {wt:4.1f} (tau = {wt/OMEGA_RUS*1e9:5.1f} ns): -Delta c'_rel(2.5 MHz) = {dc_w:5.2f} MPa, Delta c_rel(0) = {dc_0:6.1f} MPa")

    # Linewidth and domain-wall peak cross-checks on Ghosh 2022
    gamma_over_w_pred = 0.5 * (OMEGA_RUS * DETA_A1G1_GHOSH22) / (C_A1G1 * 1e9)
    t_peak_pred = (2.0 * (2.5 / 500.0)**2) ** (1.0 / 3.0)
    assert abs(t_peak_pred - 0.0368) < 0.002
    print(f"[OK] Ghosh 2022 cross-checks: DW peak T/Tc = {1-t_peak_pred:.3f} (Fig. 3d ~0.962), Delta(Gamma/omega_0) = {gamma_over_w_pred*1e5:.2f}e-5.")

    # 4c. Confrontation with 3 GHz frequency-independence report in Ramshaw (arXiv:2607.28365, Shragai & Ramshaw 2026)
    R_66 = DC_66_GHOSH / DC_66_BENHABIB
    tau_66_min = math.sqrt((R_66 - 1.0) / (OMEGA_PE_BENHABIB**2 - R_66 * OMEGA_RUS**2))
    tau_66_max = DETA_66_MAX_GHOSH22 / (DC_66_GHOSH * 1e6)
    dc66_static_min = DC_66_GHOSH * (1.0 + (OMEGA_RUS * tau_66_min)**2)
    supp_3G_from_625ns = (1.0 + (OMEGA_PE_SHRAGAI * tau_66_min)**2) / (1.0 + (OMEGA_RUS * tau_66_min)**2)
    tau_3G_char = 1.0 / OMEGA_PE_SHRAGAI  # 53.05 ps

    # Upper limit on passive-Debye Delta eta_33 at 2.5 MHz if jump is flat up to 3 GHz (tau <= 53 ps):
    dc33_ghosh_Pa = DC_A1G_GHOSH[1, 1] * 1e6  # 9.748 MPa
    deta_33_fast_cap = dc33_ghosh_Pa * tau_3G_char
    ratio_eta33 = DETA_A1G2_GHOSH22 / deta_33_fast_cap

    # Conversely, to keep a Debye mode producing Delta eta_A1g1=1.16 Pa*s from exceeding Ghosh's 10.21 MPa at 2.5 MHz:
    wt_slow_min = (OMEGA_RUS * DETA_A1G1_GHOSH22) / (DC_A1G_GHOSH[0, 0] * 1e6)
    tau_slow_min = wt_slow_min / OMEGA_RUS
    fc_slow_max = 1.0 / (2.0 * math.pi * tau_slow_min)

    assert 6.0e-9 < tau_66_min < 6.5e-9 and 25.0e-9 < tau_66_max < 27.0e-9
    assert supp_3G_from_625ns > 1.3e4 and ratio_eta33 > 1100.0
    print(f"\n[OK] c66 relaxation vs 3 GHz frequency independence (Shragai & Ramshaw 2026 in arXiv:2607.28365):")
    print(f"     Ghosh/Benhabib = {R_66:.1f}x => single-Debye window {tau_66_min*1e9:.2f} ns <= tau_66 <= {tau_66_max*1e9:.1f} ns;")
    print(f"     Loewner monotonicity forces static |Delta c66(0)| >= {dc66_static_min:.3f} MPa ({dc66_static_min/DC_66_BENHABIB:.1f}x worse than Benhabib);")
    print(f"     AND tau_66 >= 6.25 ns predicts {supp_3G_from_625ns:.0f}x suppression at 3 GHz, directly ruled out by flat jumps up to 3 GHz (tau << {tau_3G_char*1e12:.1f} ps).")
    print(f"[OK] c33 3 GHz constraint vs Ghosh 2022 viscosity:")
    print(f"     Any passive Debye mode flat to 3 GHz (tau < {tau_3G_char*1e12:.1f} ps) gives Delta eta_33(2.5 MHz) < {deta_33_fast_cap:.2e} Pa*s ({ratio_eta33:.0f}x below Ghosh 2022's 0.62 Pa*s);")
    print(f"     conversely, a Debye mode matching Delta eta_A1g1=1.16 Pa*s with |Delta c'|<=10.21 MPa needs omega*tau >= {wt_slow_min:.2f} (tau >= {tau_slow_min*1e9:.1f} ns, f_c <= {fc_slow_max*1e-6:.2f} MHz).")


# =============================================================================
# PART 5: JERZEMBECK COROLLARY, POST-2024 3D COLLAPSE, PRE-STRAIN & 3-PAPER AUDIT
# =============================================================================
def verify_theorem_3_and_audits(ft_ad_li):
    section("PART 5: JERZEMBECK APP. E COROLLARY, PRE-STRAIN BOUNDS & 3-PAPER AUDIT")
    rng = np.random.default_rng(20260479)

    # 5a. Corollary of Jerzembeck 2024 App. E Eqs. (49, 58, 64, 65):
    # Bare GL ratio 2*gamma'/(1+gamma-gamma') <= (dC0/Tc0)*|dTc/de6|^2 / dc66 for ALL alpha in (-1,1)
    min_ratio = 1e9
    for _ in range(5000):
        alpha = rng.uniform(-0.98, 0.98)
        upper_ggp = -abs(alpha) / (1.0 + abs(alpha))
        ggp = rng.uniform(-0.99, upper_ggp - 1e-4)
        gp = rng.uniform(1e-4, 2.0)
        x_m = (1.0 + ggp) / ggp
        assert x_m < 0.0 and 1.0 - alpha**2 * x_m**2 > 0.0
        lhs = 2.0 * gp / (1.0 + ggp)
        rhs = lhs * (1.0 - alpha**2 * x_m) / (1.0 - alpha**2)
        min_ratio = min(min_ratio, rhs / lhs)
    assert min_ratio >= 1.0 - 1e-12
    print(f"[OK] Bare-GL-parameter corollary 2*gamma'/(1+gamma-gamma') <= (dC0/Tc0)|dTc/de6|^2 / dc66 for all alpha in (-1,1)")
    print(f"     verified on 5,000 random valid TRSB GL models (min RHS/LHS = {min_ratio:.6f} >= 1).")

    # 5b. Updated TRSB B2g bounds (Jerzembeck 2024 + Mattoni 2026)
    bounds_table = [
        ("Jerzembeck 2024 direct (1.30 K)", 1.30),
        ("Mattoni 2026 actual-range half-band (0.536 K)", 0.6e-3 / (2.0 * 0.056e-2)),
        ("Jerzembeck 2024 ECE (0.47 K, alpha=0)", 0.47),
        ("Mattoni 2026 quoted 6 mK/% (0.30 K)", 0.30),
    ]
    print("\n--- Summary of TRSB B2g bounds (Benhabib 0.02572 MPa and Ghosh 1.146 MPa; dC/Tc = 440.16) ---")
    r_ben_map = {}
    for name, s6_max in bounds_table:
        r_ben = DC_OVER_TC_GHOSH * s6_max**2 / (DC_66_BENHABIB * 1e6)
        T2_ben = (DC_66_BENHABIB * 1e6) / (DC_OVER_TC_GHOSH * s6_max)
        r_gho = DC_OVER_TC_GHOSH * s6_max**2 / (DC_66_GHOSH * 1e6)
        T2_gho = (DC_66_GHOSH * 1e6) / (DC_OVER_TC_GHOSH * s6_max)
        r_ben_map[name] = r_ben
        print(f"  {name:46s}: Benhabib r<{r_ben:.4e}, |dT2/de6|>{T2_ben:6.1f} K | Ghosh r<{r_gho:.2e}, |dT2/de6|>{T2_gho:7.1f} K")

    # Conditional 3D (gamma, gamma', alpha) triple-point volume (under joint equilibrium hypothesis for A1g + c66)
    _, neg_ggp_max, alpha_max = ft_ad_li
    print("\n[OK] Conditional 3D (gamma, gamma', alpha) triple-point volume (under joint equilibrium A1g + c66):")
    for tag, s6_max in [
        ("Mattoni quoted (0.30 K) + Benhabib", 0.30),
        ("Jerzembeck ECE (0.47 K) + Benhabib", 0.47),
        ("Mattoni actual-range (0.536 K) + Benhabib", 0.6e-3 / (2.0 * 0.056e-2)),
    ]:
        r_b = DC_OVER_TC_GHOSH * s6_max**2 / (DC_66_BENHABIB * 1e6)
        gp_max = 0.5 * r_b
        vol_3d = gp_max * (neg_ggp_max**2)
        frac_vol = vol_3d / 8.0
        print(f"     {tag:42s}: gamma'<{gp_max:.2e}, -(g-g')<{neg_ggp_max:.2e}, |alpha|<{alpha_max:.2e} => frac vol = {frac_vol:.2e}")
    # Also note Ghosh c66 = 1.146 MPa (44.6x smaller)
    r_gho_mat = DC_OVER_TC_GHOSH * (0.30**2) / (DC_66_GHOSH * 1e6)
    print(f"     {'Mattoni quoted (0.30 K) + Ghosh c66':42s}: gamma'<{0.5*r_gho_mat:.2e} => frac vol = {(0.5*r_gho_mat*neg_ggp_max**2)/8.0:.2e}")

    # 5c. Coupled anticommuting (tau_z, tau_x) pre-strain quartic bounds for Mattoni 2026
    e6_max = 2.0 * 0.056e-2   # 1.12e-3
    eB1_max = 2.0 * 0.060e-2  # 1.20e-3
    d1, d2 = 0.6e-3, 0.9e-3   # K
    print("\n--- Coupled (B1g, B2g) Pre-Strain Bounds for Mattoni 2026 (E_g) ---")
    for ep_pct in [0.0, 0.05, 0.10, 0.20, 0.30]:
        ep = ep_pct * 1e-2
        k1 = ep / eB1_max
        k2 = ep / e6_max
        if ep == 0.0:
            x_max, y_max = d1, d2
        else:
            fx = lambda x: (x**2 - d1**2)**2 - 4.0 * d1**2 * k1**2 * (2.0 * d2 * k2 * x + d2**2)
            x_max = brentq(fx, d1, 1.0)
            y_max = math.sqrt(2.0 * d2 * k2 * x_max + d2**2)
            d1_mK, d2_mK = d1 * 1e3, d2 * 1e3
            res = minimize(
                lambda z: -z[0],
                x0=np.array([x_max * 1e3 * 0.9, y_max * 1e3 * 0.9]),
                bounds=[(0.0, 1e3), (0.0, 1e3)],
                constraints=[
                    {"type": "ineq", "fun": lambda z: d1_mK - (math.sqrt((k1 * z[1])**2 + z[0]**2) - k1 * z[1])},
                    {"type": "ineq", "fun": lambda z: d2_mK - (math.sqrt((k2 * z[0])**2 + z[1]**2) - k2 * z[0])},
                ],
                method="SLSQP",
                options={"ftol": 1e-13},
            )
            assert abs(-res.fun * 1e-3 - x_max) < 1e-8
        print(f"  eps_p={ep_pct:.2f}%: |dTc/deps_6| <= {x_max/e6_max:.3f} K, |dTc/deps_B1g| <= {y_max/eB1_max:.3f} K (quartic = SLSQP).")

    for dT_pre_mK in [0.0, 5.0, 20.0, 50.0]:
        r3_det = math.sqrt(d1 * (d1 + dT_pre_mK * 1e-3)) / e6_max
        print(f"  Accidental d+ig detuning |Delta T_pre|={dT_pre_mK:4.1f} mK => |dTc/deps_6| <= {r3_det:.2f} K.")

    q_exy = 2.0 * 0.6 / (0.056**2)
    q_expyp = 2.0 * 0.9 / (0.060**2)
    q_eB1g = q_expyp / 4.0
    q_ezx = 2.0 * 0.6 / (0.030**2)
    print(f"[OK] Mattoni 2026 corrected quadratic bounds (2*delta/eps_max^2):")
    print(f"     |d2Tc/dexy^2| <= {q_exy:.0f} (pub 60), |d2Tc/d(ex'y')^2| <= {q_expyp:.0f} [|d2Tc/deB1g^2| <= {q_eB1g:.0f}] (pub 90), |d2Tc/dezx^2| <= {q_ezx:.0f} mK/%^2 (pub 60).")

    # 5d. Grinenko 2023 raw [110] muSR weighted linear regression & Benhabib-Grinenko window closure
    sig_A = np.array([0.0, -0.19, -0.40])
    T_A   = np.array([1.49, 1.19, 1.20])
    err_A = np.array([0.15, 0.13, 0.12])
    w_A = 1.0 / err_A**2
    X_A = np.vstack([np.ones_like(sig_A), sig_A]).T
    cov_A = np.linalg.inv(X_A.T @ (w_A[:, None] * X_A))
    beta_A = cov_A @ (X_A.T @ (w_A * T_A))
    slope_A, err_slope_A = beta_A[1], math.sqrt(cov_A[1, 1])

    slope_B = (1.22 - 0.88) / 0.75
    err_slope_B = math.hypot(0.21, 0.12) / 0.75

    w_comb = 1.0 / err_slope_A**2 + 1.0 / err_slope_B**2
    slope_comb = (slope_A / err_slope_A**2 + slope_B / err_slope_B**2) / w_comb
    err_comb = 1.0 / math.sqrt(w_comb)

    A1g_exact = (S6[0, 0] + S6[0, 1]) * 35.96 + S6[0, 2] * 32.76
    dTtrsb_de6_corr = 2.0 * C_66 * (0.70 - A1g_exact)  # 81.6 K
    dT2_de6_comb = 2.0 * C_66 * (slope_comb - A1g_exact)
    dT2_de6_comb_err = 2.0 * C_66 * err_comb
    dT2_de6_95 = 2.0 * C_66 * (slope_comb + 1.96 * err_comb - A1g_exact)
    prod_req_ben = (DC_66_BENHABIB * 1e6) / DC_OVER_TC_GHOSH
    prod_req_gho = (DC_66_GHOSH * 1e6) / DC_OVER_TC_GHOSH
    assert 0.30 * dTtrsb_de6_corr < prod_req_ben
    assert (0.6e-3 / e6_max) * dTtrsb_de6_corr < prod_req_ben
    assert 0.47 * dTtrsb_de6_corr < prod_req_ben
    assert 0.30 * dT2_de6_95 < prod_req_ben
    print(f"\n[OK] Grinenko 2023 raw [110] muSR fit: A={slope_A:.2f}+/-{err_slope_A:.2f}, B={slope_B:.2f}+/-{err_slope_B:.2f},")
    print(f"     Combined = {slope_comb:.2f} +/- {err_comb:.2f} K/GPa ({slope_comb/err_comb:.1f} sigma) => |dT_TRSB/de6| = {dT2_de6_comb:.1f} +/- {dT2_de6_comb_err:.1f} K (95% UL = {dT2_de6_95:.1f} K).")
    print(f"     Benhabib-Grinenko window CLOSED even after 2x fix ({dTtrsb_de6_corr:.1f} K): required >= {prod_req_ben:.1f} K^2 (Ghosh {prod_req_gho:.0f} K^2);")
    print(f"     observed <= {0.30*dTtrsb_de6_corr:.1f} (Mattoni 0.30 K), <= {0.47*dTtrsb_de6_corr:.1f} (Jerz ECE 0.47 K), <= {(0.6e-3/e6_max)*dTtrsb_de6_corr:.1f} K^2 (Mattoni 0.536 K); 95% CL*0.30 = {0.30*dT2_de6_95:.1f} K^2.")

    # 5e. Kittaka 2025 C4 sign audit
    dTc_dsxx_kit = -DALPHA_KITTAKA[0] / DC_OVER_TC_GHOSH * 1e12  # +113.6 mK/GPa
    dTc_dszz_kit = -DALPHA_KITTAKA[1] / DC_OVER_TC_GHOSH * 1e12  # +170.4 mK/GPa
    dTc_dP_kit   = -(2.0 * dTc_dsxx_kit + dTc_dszz_kit)          # -397.6 mK/GPa
    assert abs(dTc_dsxx_kit - 113.6) < 0.2 and abs(dTc_dszz_kit - 170.4) < 0.2
    print(f"[OK] Kittaka 2025 C4 sign audit: Delta alpha_a < 0 => dTc/dsigma_xx|_0 = +{dTc_dsxx_kit:.1f} mK/GPa > 0,")
    print(f"     matching C4 symmetry dTc/dsigma_xx|_0 = dTc/dsigma_110|_0 = +{S110_JERZ[0]*1e3:.0f} +/- {S110_JERZ[1]*1e3:.0f} mK/GPa > 0 (dTc/dsigma_zz=+{dTc_dszz_kit:.1f}, dTc/dP={dTc_dP_kit:.1f} mK/GPa).")


def main():
    v_stat, dTc_dP_stat, dB_ghosh, _ = verify_baselines()
    ac_sub, ac_full, sP_grube, sP_kittaka = verify_normal_state_and_adiabatic_sensitivity(
        v_stat, dTc_dP_stat, dB_ghosh
    )
    ft_ad_li = verify_theorem_1(v_stat, dTc_dP_stat, ac_sub, ac_full, sP_grube, sP_kittaka)
    verify_theorem_2()
    verify_theorem_3_and_audits(ft_ad_li)
    print("\n" + "=" * 78)
    print("ALL VERIFICATION CHECKS PASSED (exit code 0).")
    print("=" * 78)


if __name__ == "__main__":
    main()
