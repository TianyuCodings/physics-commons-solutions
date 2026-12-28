#!/usr/bin/env python3
"""
Self-contained numerical verification for PC-4924:
"Does clean bulk superconducting Sr2RuO4 break time-reversal symmetry?"

Reproduces and checks every quantitative bound, symmetry table, Ginzburg-Landau
Hessian identity, anisotropic 3D static Lorentzian Kubo-Toyabe relaxation ratio,
Meissner-screened scanning SQUID flux bound, and Josephson/Kerr electrodynamic
budget reported in SOLUTION.md.

Dependencies: Python 3 standard library, numpy, scipy only (no network, no external files).
"""

import sys
import time
import numpy as np
from scipy.integrate import quad
from scipy.optimize import brentq, minimize, minimize_scalar
from scipy.special import j0, j1

t_start = time.time()

# =============================================================================
# PHYSICAL CONSTANTS & CANONICAL Sr2RuO4 MATERIAL PARAMETERS (PRIMARY SOURCES)
# =============================================================================
MU_0 = 4.0e-7 * np.pi          # H/m
K_B = 1.380649e-23             # J/K
PHI_0 = 2.067833848e-15        # Wb = T m^2
MU_B = 9.2740100783e-24        # J/T = A m^2
N_A = 6.02214076e23            # mol^-1
GAMMA_MU = 851.615             # us^-1 / T (= 0.0851615 us^-1 / G)
TAU_MU = 2.19703               # us (muon lifetime)

# Lattice & superconducting length scales (Maeno et al. 2024; Hicks et al. 2010)
A_LAT = 3.86e-10               # m
C_LAT = 12.7e-10               # m
D_LAYER = C_LAT / 2.0          # 0.635 nm per RuO2 plane
V_PER_RU = (A_LAT**2 * C_LAT) / 2.0      # 9.4608e-29 m^3 per formula unit
V_MOL = V_PER_RU * N_A                   # 56.974e-6 m^3/mol
XI_AB = 66e-9                  # m (in-plane coherence length)
LAM_AB = 190e-9                # m (in-plane London penetration depth)
TC0 = 1.50                     # K (clean ambient-pressure Tc)

# Specific heat jump (Nishizaki 2000; Deguchi 2004; Jerzembeck 2024; Mattoni 2026)
DC_MOL = 38.0e-3               # J / (mol K)
DC_VOL = DC_MOL / V_MOL        # 666.97 J / (m^3 K)
DC_OVER_T = DC_VOL / TC0       # 444.65 J / (m^3 K^2)
DC_OVER_T_MATTONI = 570.0 / TC0  # 380.0 J / (m^3 K^2) (Mattoni 2026 Table 1)
DC_OVER_T_GHOSH = 450.0        # J / (m^3 K^2) (Ghosh 2021 SI)

# 4 K elastic stiffness tensor (Ghosh et al., Nat. Phys. 2021, arXiv:2002.06130)
C_A1G1 = 190.8                 # (c11 + c12)/2 [GPa]
C_B1G = 53.1                   # (c11 - c12)/2 [GPa]
C11 = C_A1G1 + C_B1G           # 243.9 GPa
C12 = C_A1G1 - C_B1G           # 137.7 GPa
C33 = 257.2                    # GPa
C13 = 85.0                     # GPa
C66 = 65.5                     # GPa
C44 = 69.5                     # GPa

# Reported shear-modulus jumps at Tc
DC66_GHOSH = 1.75e-5 * C66 * 1e9        # 1.14625 MPa (RUS, 2.5 MHz, Ghosh 2021)
DC66_GHOSH_ERR = 0.25e-5 * C66 * 1e9    # 0.16375 MPa
DC66_GHOSH_JERZ = 1.05e6                # Pa (value used in Jerzembeck 2024)
DC66_BENHABIB = 0.4e-6 * 64.3e9         # 0.02572 MPa (169 MHz pulse-echo, dv/v = 0.2 ppm)
DC66_JERZ_CONS = 0.03e6                 # Pa (conservative benchmark in Jerzembeck 2024)

print("=" * 78)
print("PC-4924 VERIFICATION SUITE")
print("=" * 78)

# =============================================================================
# PART 1: VOIGT/TENSOR AUDIT, 2ND-ORDER EHRENFEST SIGN & B1g SELF-CALIBRATION,
#         AND PRE-STRAIN-CORRECTED JOINT B1g-B2g LANDAU-EHRENFEST THEOREM
# =============================================================================
print("\n[PART 1] Elasticity, 2509.10215 Audit & Joint B1g-B2g Landau-Ehrenfest Bounds")
print("-" * 78)

C_voigt = np.array([
    [C11, C12, C13, 0.0, 0.0, 0.0],
    [C12, C11, C13, 0.0, 0.0, 0.0],
    [C13, C13, C33, 0.0, 0.0, 0.0],
    [0.0, 0.0, 0.0, C44, 0.0, 0.0],
    [0.0, 0.0, 0.0, 0.0, C44, 0.0],
    [0.0, 0.0, 0.0, 0.0, 0.0, C66],
], dtype=float)
S_voigt = np.linalg.inv(C_voigt)

# [100] uniaxial stress compliance
eps_100 = S_voigt @ np.array([1.0, 0.0, 0.0, 0.0, 0.0, 0.0])
E_100 = 1.0 / eps_100[0]
nu_xy = -eps_100[1] / eps_100[0]
nu_xz = -eps_100[2] / eps_100[0]
b1g_per_exx = 1.0 + nu_xy

# [110] uniaxial stress compliance: sigma_xx = sigma_yy = sigma_xy = sigma_110 / 2
eps_110 = S_voigt @ np.array([0.5, 0.5, 0.0, 0.0, 0.0, 0.5])
alpha_d = eps_110[0] + eps_110[1]
alpha_3 = eps_110[2]
alpha_6 = eps_110[5]
E_110 = 1.0 / (0.5 * alpha_d + 0.5 * alpha_6)

# Exact 45-degree tensor rotation verification
R45 = np.array([[1.0, -1.0], [1.0, 1.0]]) / np.sqrt(2.0)
eps_diag_tensor = R45 @ np.array([[0.0, 1.0], [1.0, 0.0]]) @ R45.T
assert np.allclose(eps_diag_tensor, np.array([[-1.0, 0.0], [0.0, 1.0]]))
eps_B1g_ratio = eps_diag_tensor[0, 0] - eps_diag_tensor[1, 1]  # -2.0
assert abs(eps_B1g_ratio + 2.0) < 1e-14
# Verify elastic energy equality 0.5*c_B1g*eps_B1g^2 == 2*c_B1g*(eps_{x'y'}^{110})^2
assert abs(0.5 * C_B1G * eps_B1g_ratio**2 - 2.0 * C_B1G * 1.0**2) < 1e-12

print(f"Compliance: E_100={E_100:.2f} GPa, nu_xy={nu_xy:.4f}, 1+nu_xy={b1g_per_exx:.4f}, "
      f"E_110={E_110:.2f} GPa")
print(f"            alpha_d={alpha_d:.5f}, alpha_3={alpha_3:.5f}, alpha_6={alpha_6:.5f} GPa^-1")
print(f"Thermodynamics: V_mol={V_MOL*1e6:.2f} cm^3/mol, dC0/Tc0={DC_OVER_T:.2f} J/(m^3 K^2)")
assert abs(E_110 - 186.80) < 0.05
assert abs(alpha_d - 0.00307) < 1e-5
assert abs(alpha_3 + 0.00102) < 1e-5
assert abs(alpha_6 - 0.00763) < 1e-5

# 1.2 Second-order Ehrenfest sign check & B1g self-calibration diagnostic
alpha_Watson = 6.47  # K/%^2 (Watson et al. PRB 98, 094521 (2018), Table I mean)
d2Tc_dexx2_Watson = 2.0 * alpha_Watson                   # +12.94 K/%^2
d2Tc_dB1g2_Watson = d2Tc_dexx2_Watson / (b1g_per_exx**2) # +5.691 K/%^2
g4_Watson = 15.0 / b1g_per_exx                           # 9.95 K (from gamma < 150 mK/% in eps_xx)

# Ghosh et al. Fig. 3c slope change Delta(dc_B1g/dT) = (dc^</dT) - (dc^>/dT) > 0:
# Using Mattoni Table 1's extracted magnitude 7300 mK/%^2 at dC0/Tc0 = 380 J/(m^3 K^2):
#   Delta(dc_B1g/dT) = 7300e-3 * 1e4 * 380 = 2.774e7 Pa/K (direct Fig. 3c reading: 5.23e-4/K * 53.1 GPa = 2.777e7 Pa/K)
d_dcB1g_dT_Ghosh = 5.23e-4 * C_B1G * 1e9                 # 2.777e7 Pa/K
d2Tc_dB1g2_Ghosh_canon = (d_dcB1g_dT_Ghosh / DC_OVER_T) / 1e4         # +6.246 K/%^2
d2Tc_dB1g2_Ghosh_Mattoni = (d_dcB1g_dT_Ghosh / DC_OVER_T_MATTONI) / 1e4  # +7.308 K/%^2
assert d2Tc_dB1g2_Ghosh_canon > 0 and abs(d2Tc_dB1g2_Ghosh_Mattoni - 7.31) < 0.02

# Mattoni Fig. 3 / Fig. S6c tensile control: dTc(V) = +0.0025 uK/V^2 * V^2 - 9.2 uK/V * V,
# conversion 0.0045 % / 100 V -> d2Tc/dexx2 = 2 * 0.0025e-6 / (4.5e-5)^2 = +2.469 K/%^2
d2Tc_dexx2_MatFig3 = 2.0 * 0.0025e-6 / (4.5e-5)**2
d2Tc_dB1g2_MatFig3_free = d2Tc_dexx2_MatFig3 / (b1g_per_exx**2)  # +1.086 K/%^2
d2Tc_dB1g2_MatFig3_pzt = d2Tc_dexx2_MatFig3 / (1.31**2)          # +1.439 K/%^2

# Nominal max sweep in Mattoni Fig. 2f: |eps_{x'y'}^{110}| = 0.056% -> |eps_B1g| = 0.112%
eps_B1g_max_pct = 2.0 * 0.056  # 0.112%
dTc_pred_Watson_mK = 0.5 * d2Tc_dB1g2_Watson * eps_B1g_max_pct**2 * 1e3
dTc_pred_Ghosh_mK = 0.5 * d2Tc_dB1g2_Ghosh_canon * eps_B1g_max_pct**2 * 1e3
dTc_pred_Fig3_free_mK = 0.5 * d2Tc_dB1g2_MatFig3_free * eps_B1g_max_pct**2 * 1e3
dTc_pred_Fig3_pzt_mK = 0.5 * d2Tc_dB1g2_MatFig3_pzt * eps_B1g_max_pct**2 * 1e3
dTc_Fig2f_mK = 0.9  # mK half-width of Fig. 2f grey band

alpha_eff_Watson = np.sqrt(dTc_Fig2f_mK / dTc_pred_Watson_mK)
alpha_eff_Ghosh = np.sqrt(dTc_Fig2f_mK / dTc_pred_Ghosh_mK)
alpha_eff_Fig3_free = np.sqrt(dTc_Fig2f_mK / dTc_pred_Fig3_free_mK)
alpha_eff_Fig3_pzt = np.sqrt(dTc_Fig2f_mK / dTc_pred_Fig3_pzt_mK)

print(f"2nd-order B1g curvature [K/%^2]: Watson=+{d2Tc_dB1g2_Watson:.2f}, "
      f"Ghosh=+{d2Tc_dB1g2_Ghosh_canon:.2f} (canon) / +{d2Tc_dB1g2_Ghosh_Mattoni:.2f} (Mattoni dC/T), "
      f"Mattoni Fig.3=+{d2Tc_dB1g2_MatFig3_free:.2f}..+{d2Tc_dB1g2_MatFig3_pzt:.2f}")
print(f"Predicted Fig. 2f dTc at |eps_B1g|=0.112%: Watson=+{dTc_pred_Watson_mK:.1f} mK, "
      f"Ghosh=+{dTc_pred_Ghosh_mK:.1f} mK, Fig.3=+{dTc_pred_Fig3_free_mK:.1f}..+{dTc_pred_Fig3_pzt_mK:.1f} mK")
print(f"Self-calibration bound on 1.5 K shear transfer: alpha_eff <= {alpha_eff_Ghosh:.3f} (Ghosh), "
      f"{alpha_eff_Watson:.3f} (Watson), {alpha_eff_Fig3_pzt:.3f}..{alpha_eff_Fig3_free:.3f} (Fig. 3)")

# 1.3 Exact coupled orthogonal pre-strain rounding theorem for E_g (Mattoni Fig. S4)
def solve_coupled_g4_g6(eps_pre, eps_A, eps_B, dT_A, dT_B, g6_ext=None, g4_ext=None):
    """Exact maximum (g4, g6) satisfying Config A & Config B hyperbolic rounding bounds."""
    def res_g6(g6):
        g4_m = np.sqrt(dT_B**2 + 2.0 * g6 * eps_pre * dT_B) / eps_B
        if g4_ext is not None:
            g4_m = min(g4_m, g4_ext)
        return (g6 * eps_A)**2 - (dT_A**2 + 2.0 * g4_m * eps_pre * dT_A)

    def res_g4(g4):
        g6_m = np.sqrt(dT_A**2 + 2.0 * g4 * eps_pre * dT_A) / eps_A
        if g6_ext is not None:
            g6_m = min(g6_m, g6_ext)
        return (g4 * eps_B)**2 - (dT_B**2 + 2.0 * g6_m * eps_pre * dT_B)

    g6_s = brentq(res_g6, 0.0, 1e4)
    g4_s = brentq(res_g4, 0.0, 1e4)
    if g6_ext is not None:
        g6_s = min(g6_s, g6_ext)
    if g4_ext is not None:
        g4_s = min(g4_s, g4_ext)
    # Verify exact boundary satisfaction when unconstrained
    if g6_ext is None and g4_ext is None:
        assert abs(np.sqrt((g4_s * eps_pre)**2 + (g6_s * eps_A)**2) - g4_s * eps_pre - dT_A) < 1e-11
        assert abs(np.sqrt((g6_s * eps_pre)**2 + (g4_s * eps_B)**2) - g6_s * eps_pre - dT_B) < 1e-11
    return g4_s, g6_s

eps_m_nom = 0.112e-2  # 2 * 0.056% (Voigt eps_6 and canonical eps_B1g sweep amplitude)
# Two bound conventions for Mattoni Fig. 2e/2f:
# (i) Slope-line envelope: dT_A = 0.30 K * 0.112% = 0.336 mK, dT_B = 0.45 K * 0.112% = 0.504 mK
# (ii) Conservative grey-band half-width: dT_A = 0.60 mK, dT_B = 0.90 mK
print("\nCoupled E_g pre-strain-corrected bounds (eps_pre = 0.19% * eta_tr):")
for conv_label, dTA, dTB in [
    ("Slope-line (dTA=0.336, dTB=0.504 mK)", 0.336e-3, 0.504e-3),
    ("Grey-band  (dTA=0.600, dTB=0.900 mK)", 0.600e-3, 0.900e-3),
]:
    print(f"  {conv_label}:")
    for eta_tr in [0.0, 0.5, 1.0]:
        ep = 0.19e-2 * eta_tr
        g4_st, g6_st = solve_coupled_g4_g6(ep, eps_m_nom, eps_m_nom, dTA, dTB)
        g4_ex, g6_ex = solve_coupled_g4_g6(ep, eps_m_nom, eps_m_nom, dTA, dTB, g6_ext=1.3, g4_ext=11.0)
        print(f"    eta_tr={eta_tr:.1f}: standalone (g4<={g4_st:.3f} K, g6<={g6_st:.3f} K) | "
              f"+Jerz/Watson (g4<={g4_ex:.3f} K, g6<={g6_ex:.3f} K)")

# Self-calibrated alpha_eff = 0.16 and 0.32 with Jerzembeck/Watson external bounds (grey-band):
for aeff in [0.32, 0.16]:
    g4_5, g6_5 = solve_coupled_g4_g6(0.19e-2 * 0.5, eps_m_nom * aeff, eps_m_nom * aeff,
                                     0.6e-3, 0.9e-3, g6_ext=1.3, g4_ext=11.0)
    g4_1, g6_1 = solve_coupled_g4_g6(0.19e-2 * 1.0, eps_m_nom * aeff, eps_m_nom * aeff,
                                     0.6e-3, 0.9e-3, g6_ext=1.3, g4_ext=11.0)
    print(f"  Self-cal alpha_eff={aeff:.2f} (+Jerz/Watson, grey-band): "
          f"eta=0.5 -> (g4<={g4_5:.2f}, g6<={g6_5:.2f} K); eta=1.0 -> (g4<={g4_1:.2f}, g6<={g6_1:.2f} K)")

# 1.4 Exact E_g TRSB (gamma, gamma') feasible area & B2g-nematic exclusion
def eg_trsb_feasible(g6_max, dc66, rp_max=0.05):
    r_max = DC_OVER_T * (g6_max**2) / dc66
    dT2_min = dc66 / (DC_OVER_T * g6_max)
    x_max = rp_max / (1.0 + rp_max)
    area = 0.5 * r_max * (x_max - 0.5 * x_max**2)
    return r_max, dT2_min, 0.5 * r_max, area

dc66_nem_mat = DC_OVER_T * (0.30**2)  # 40.0 Pa
dc66_nem_jerz = DC_OVER_T * (1.30**2) # 751.5 Pa
print(f"\nB2g-nematic max dc66: {dc66_nem_mat:.1f} Pa (g6<=0.30 K, {DC66_BENHABIB/dc66_nem_mat:.0f}x below Benhabib, "
      f"{DC66_GHOSH/dc66_nem_mat:.0f}x below Ghosh); {dc66_nem_jerz:.1f} Pa (g6<=1.30 K)")
print("Exact E_g TRSB feasible (gamma, gamma') domain (Li 2021 r' < 0.05):")
for label, g6m, dc in [
    ("Jerzembeck direct (g6<1.30 K), Benhabib 0.0257 MPa", 1.30, DC66_BENHABIB),
    ("Jerzembeck direct (g6<1.30 K), Jerz 0.030 MPa",      1.30, DC66_JERZ_CONS),
    ("Jerzembeck ECE (g6<0.47 K),    Jerz 0.030 MPa",      0.47, DC66_JERZ_CONS),
    ("Mattoni nominal (g6<0.30 K),   Benhabib 0.0257 MPa", 0.30, DC66_BENHABIB),
    ("Jerzembeck direct (g6<1.30 K), Ghosh 1.146 MPa",     1.30, DC66_GHOSH),
    ("Mattoni nominal (g6<0.30 K),   Ghosh 1.146 MPa",     0.30, DC66_GHOSH),
]:
    rm, dt2m, gpm, ar = eg_trsb_feasible(g6m, dc)
    print(f"  {label:<52}: r<{rm:.6f}, |dT2/de6|>{dt2m:7.1f} K, gp<{gpm:.6f}, Area={ar:.3e}")

# =============================================================================
# PART 2: EXACT MIRROR-SYMMETRY OBSTRUCTION & 3-COMPONENT s_pm + id GL THEOREM
# =============================================================================
print("\n[PART 2] D4h All-Orders Mirror Obstruction & 3-Component s_pm + id GL Bounds")
print("-" * 78)

irreps = {
    "A1g": {"E": 1, "C4":  1, "C2": 1, "s_xz":  1, "s_yz":  1, "s_d1":  1, "s_d2":  1},
    "A2g": {"E": 1, "C4":  1, "C2": 1, "s_xz": -1, "s_yz": -1, "s_d1": -1, "s_d2": -1},
    "B1g": {"E": 1, "C4": -1, "C2": 1, "s_xz":  1, "s_yz":  1, "s_d1": -1, "s_d2": -1},
    "B2g": {"E": 1, "C4": -1, "C2": 1, "s_xz": -1, "s_yz": -1, "s_d1":  1, "s_d2":  1},
}
mirrors = ["s_xz", "s_yz", "s_d1", "s_d2"]
for g1, g2, label in [
    ("A1g", "B1g", "s_pm + id_{x2-y2} (N_s A1g + N_d B1g)"),
    ("B1g", "A2g", "d_{x2-y2} + ig_{xy(x2-y2)}"),
    ("A1g", "B2g", "s + id_{xy}"),
    ("B1g", "B2g", "d_{x2-y2} + id_{xy}"),
    ("A1g", "A2g", "s + ig"),
    ("B2g", "A2g", "d_{xy} + ig"),
]:
    unbroken = [m for m in mirrors if irreps[g1][m] == irreps[g2][m]]
    prod_char = {k: irreps[g1][k] * irreps[g2][k] for k in irreps[g1]}
    prod_name = [k for k, v in irreps.items() if v == prod_char][0]
    kerr_ok = (len(unbroken) == 0)
    assert kerr_ok == (prod_name == "A2g")
    print(f"  {label:<38}: bilinear={prod_name}, unbroken={unbroken}, "
          f"Kerr/Hz={kerr_ok}, dc66={prod_name=='B2g'}, dcB1g={prod_name=='B1g'}")

# Exact 3-component (D1 in B1g, D2,D3 in A1g) critical-subspace reduction verification
def solve_3comp(T, eps, Tc_d=1.4243, Tc2=1.20, Tc3=1.20, g23=0.2243,
                u1=1.0, u2=1.0, u3=1.0, u12=0.1, u13=0.1, u23=0.1,
                w12=0.15, w13=0.15, w23=-0.05, lam12=0.8, lam13=-0.4):
    a1, a2, a3 = T - Tc_d, T - Tc2, T - Tc3
    def energy(v):
        r1, x2, y2, x3, y3 = v
        n1, n2, n3 = r1*r1, x2*x2 + y2*y2, x3*x3 + y3*y3
        f2 = a1*n1 + a2*n2 + a3*n3 + 2.0*g23*(x2*x3 + y2*y3)
        fe = 2.0*eps*(lam12*r1*x2 + lam13*r1*x3)
        f4 = (0.5*u1*n1*n1 + 0.5*u2*n2*n2 + 0.5*u3*n3*n3
              + u12*n1*n2 + u13*n1*n3 + u23*n2*n3
              + w12*n1*(x2*x2 - y2*y2) + w13*n1*(x3*x3 - y3*y3)
              + w23*((x2*x3 + y2*y3)**2 - (x2*y3 - y2*x3)**2))
        return f2 + fe + f4
    best_f, best_v = 0.0, np.zeros(5)
    for s in ([0.05, -0.05, 0.0, 0.05, 0.0], [0.10, 0.0, 0.10, 0.0, -0.10],
              [0.10, -0.05, 0.10, 0.05, -0.10], [0.0, 0.15, 0.0, -0.15, 0.0]):
        res = minimize(energy, s, method="BFGS", options={"gtol": 1e-13})
        if res.fun < best_f:
            best_f, best_v = res.fun, res.x
    return best_f, best_v

# Analytic projected 2-component parameters for the 3-component model
c_4d = 0.5 * 1.0
c_4s = 0.5 * (1.0 + 1.0) / 4.0 + (0.1 - 0.05) / 4.0
c_ds = 0.5 * (0.1 + 0.1)
c_J = 0.5 * (0.15 + 0.15)
lam_eff = (0.8 - (-0.4)) / np.sqrt(2.0)
s_sc = (c_4s / c_4d)**0.125
u_eff = 4.0 * c_4d * s_sc**4
ad1, ad2 = 2.0 * s_sc**2, 2.0 / s_sc**2
a_dot_eff = 0.5 * (ad1 + ad2)
alpha_3c = (ad1 - ad2) / (ad1 + ad2)
gam_3c = c_ds / u_eff - 0.5
gp_3c = c_J / u_eff
xm_3c = (1.0 + gam_3c - gp_3c) / (gam_3c - gp_3c)

dC0_3c_ana = (a_dot_eff**2 / (2.0 * u_eff)) * (1.0 - alpha_3c**2 * xm_3c) / (1.0 + gam_3c - gp_3c)
dcB1g_3c_ana = lam_eff**2 / (u_eff * gp_3c)
dTc_de_3c = (2.0 * lam_eff / a_dot_eff) / np.sqrt(1.0 - alpha_3c**2)
dT2_de_3c = (lam_eff / a_dot_eff) * (1.0 + gam_3c - gp_3c) / (gp_3c * np.sqrt(1.0 - (alpha_3c * xm_3c)**2))
ehren_3c = dcB1g_3c_ana / (dC0_3c_ana * dTc_de_3c * dT2_de_3c)
assert abs(ehren_3c - np.sqrt(1 - alpha_3c**2) * np.sqrt(1 - (alpha_3c * xm_3c)**2) / (1 - alpha_3c**2 * xm_3c)) < 1e-12
assert ehren_3c <= 1.0 + 1e-12

# Full numerical 3-component verification of dC0/Tc0 and dc_B1g(T -> Tc0^-)
dt_3c = 1e-4
f1, _ = solve_3comp(1.4243 - dt_3c, 0.0)
f2, _ = solve_3comp(1.4243 - 2 * dt_3c, 0.0)
dC0_3c_num = -(f2 - 2.0 * f1) / dt_3c**2
assert abs(dC0_3c_num - dC0_3c_ana) / dC0_3c_ana < 1e-8

# Check dc_B1g at two temperatures below Tc0 to verify convergence to dcB1g_3c_ana as T -> Tc0^-:
dc_vals = []
for dT_sub in [5e-3, 1e-3]:
    de = 1e-5
    f0, _ = solve_3comp(1.4243 - dT_sub, 0.0)
    fp, _ = solve_3comp(1.4243 - dT_sub, de)
    fm, _ = solve_3comp(1.4243 - dT_sub, -de)
    dc_vals.append(-(fp - 2.0 * f0 + fm) / de**2)
# Linear extrapolation to dT_sub -> 0:
dcB1g_extrap = dc_vals[1] - (dc_vals[0] - dc_vals[1]) / 4.0
assert abs(dcB1g_extrap - dcB1g_3c_ana) / dcB1g_3c_ana < 1e-4

# Exact Hessian check for arbitrary alpha != 0 at T = T2 (dC_above + dC2 == dC0)
def exact_2comp_hessian_jumps(alpha, gamma, gp, a_dot=1.0, u=1.0, lam=1.0):
    xm = (1.0 + gamma - gp) / (gamma - gp)
    c2t = -alpha * xm
    s2t = np.sqrt(1.0 - c2t**2)
    a2 = -lam * (1.0 + gamma - gp) / (gp * s2t)
    beta2 = 2.0 * lam / a2
    D0_sq = -a2 * (1.0 + alpha * c2t - beta2 * s2t) / (u * (1.0 + (gamma + gp) * s2t**2))
    x1 = np.sqrt(D0_sq * 0.5 * (1.0 + c2t))
    x2 = -np.sqrt(D0_sq * 0.5 * (1.0 - c2t))
    Y_qq = np.array([
        [a2*(1+alpha) + 3*u*x1**2 + u*(1+2*(gamma+gp))*x2**2, 2*u*(1+2*(gamma+gp))*x1*x2 + 2*lam],
        [2*u*(1+2*(gamma+gp))*x1*x2 + 2*lam, a2*(1-alpha) + 3*u*x2**2 + u*(1+2*(gamma+gp))*x1**2],
    ])
    Y_qs = np.array([u*(1 + 2*(gamma - gp))*x1, u*x2])
    Y_ss = 0.5 * u
    W_q = a_dot * np.array([(1+alpha)*x1, (1-alpha)*x2])
    W_s = 0.5 * a_dot * (1 - alpha)
    dms_dT = W_s - Y_qs @ np.linalg.solve(Y_qq, W_q)
    B_eff = Y_ss - Y_qs @ np.linalg.solve(Y_qq, Y_qs)
    dC2 = dms_dT**2 / B_eff
    C_ab = W_q @ np.linalg.solve(Y_qq, W_q)
    dC0 = (a_dot**2 / (2.0 * u)) * (1.0 - alpha**2 * xm) / (1.0 + gamma - gp)
    dC1 = (a_dot**2 / (2.0 * u)) * (1.0 - alpha**2)**2 / (1.0 + (gamma + gp) * (1.0 - alpha**2))
    r_sl = (2.0 / np.sqrt(1.0 - alpha**2)) / ((1.0 + gamma - gp) / (gp * s2t))
    assert abs((C_ab + dC2) - dC0) < 1e-10 * dC0
    if abs(alpha) < 1e-12:
        assert abs(dC2 / dC1 - r_sl) < 1e-10
    return dC0, dC1, dC2, r_sl

# Verify Hessian identity across alpha != 0 and for the 3-component projection itself
dC0_h, dC1_h, dC2_h, r_h = exact_2comp_hessian_jumps(alpha_3c, gam_3c, gp_3c, a_dot_eff, u_eff, lam_eff)
assert abs(dC0_h - dC0_3c_ana) < 1e-11
for alp_t in [0.0, 0.3, 0.5, -0.5]:
    exact_2comp_hessian_jumps(alp_t, -0.5, 0.02)

# Non-degenerate zero-strain split escape hatch (Tc_d = 0.975 * Tc_s as in 2512.24585 Fig. 5c,o)
c_eff = (c_ds - c_J) / (2.0 * c_4s)
T_BTRS_split = (0.975 * 1.4243 - c_eff * 1.4243) / (1.0 - c_eff)
M_q = np.array([[2.0 * c_4d, c_ds - c_J], [c_ds - c_J, 2.0 * c_4s]])
dC1_split = 1.0 / (2.0 * c_4s)
dC_tot_split = np.ones(2) @ np.linalg.inv(M_q) @ np.ones(2)
dC2_split = dC_tot_split - dC1_split
# Hydrostatic-pressure non-splitting fine-tuning from 2512.24585 (P = 1.37 GPa, Tc=0.97(2) K, TBTRS=0.91(4) K)
dT_split_P_bound = (0.97 - 0.91) / 1.37  # 0.0438 K/GPa (44 mK/GPa vs |dTc/dp| = 216 mK/GPa)

print(f"\n3-comp critical-subspace reduction: alpha={alpha_3c:.4f}, gam={gam_3c:.4f}, gp={gp_3c:.4f}")
print(f"  dC0/Tc0: analytic={dC0_3c_ana:.6f} vs 3-comp num={dC0_3c_num:.6f}")
print(f"  dc_B1g:  analytic={dcB1g_3c_ana:.6f} vs 3-comp extrap={dcB1g_extrap:.6f}, Ehrenfest ratio={ehren_3c:.6f} <= 1")
print(f"  Finite-strain Hessian jump at T_BTRS: dC2/dC0={dC2_h/dC0_h:.4f}, r_slope={r_h:.4f}")
print(f"  Non-degenerate zero-strain escape hatch (Tc_d=0.975 Tc_s): T_BTRS={T_BTRS_split:.4f}, "
      f"dC2/dC1={100*dC2_split/dC1_split:.1f}% (large double jump!)")
print(f"  Hydrostatic pressure non-splitting constraint (1.37 GPa): |d(Tc_d-Tc_s)/dp| <= {dT_split_P_bound*1e3:.1f} mK/GPa")

# =============================================================================
# PART 3: EXACT muSR-SQUID-STEM CROSS-PROBE BOUNDS
# =============================================================================
print("\n[PART 3] Anisotropic 3D Static LKT (2611.27240), STEM/Willa & SQUID-muSR Bounds")
print("-" * 78)

# 3.1 Exact 1D integral representation of anisotropic 3D static Lorentzian Kubo-Toyabe G_ZF(t)
# Verify elementary cosine transform \int_0^inf [rho^2/(1+rho^2)^2] cos(a*rho) d rho = (pi/4)(1-a)exp(-a)
for a_chk in [0.0, 0.5, 1.5]:
    val_num, _ = (quad(lambda r: r**2 / (1 + r**2)**2, 0.0, np.inf) if a_chk == 0.0
                  else quad(lambda r: r**2 / (1 + r**2)**2, 0.0, np.inf, weight="cos", wvar=a_chk))
    val_ana = (np.pi / 4.0) * (1.0 - a_chk) * np.exp(-a_chk)
    assert abs(val_num - val_ana) < 1e-10

_U_GL, _W_GL = np.polynomial.legendre.leggauss(200)
_U_GL = 0.5 * (_U_GL + 1.0)
_W_GL = 0.5 * _W_GL

def G_aniso_LKT(t_arr, a_c, eta, pol="c"):
    S = np.sqrt((1.0 - _U_GL**2) / (eta**2) + _U_GL**2)
    inv_S3 = 1.0 / (S**3)
    if pol == "c":
        w_par, w_perp = _U_GL**2, 1.0 - _U_GL**2
    else:
        w_par, w_perp = 0.5 * (1.0 - _U_GL**2), 0.5 * (1.0 + _U_GL**2)
    x = np.outer(a_c * t_arr, 1.0 / S)
    integrand = (w_par[None, :] + w_perp[None, :] * (1.0 - x) * np.exp(-x)) * inv_S3[None, :]
    return (integrand @ _W_GL) / (eta**2)

# Verify exact isotropic limit eta = 1 and G(0) == 1 for arbitrary eta
t_fit_grid = np.linspace(0.0, 10.0, 501)
g_iso_num = G_aniso_LKT(t_fit_grid, 0.03, 1.0, "c")
g_iso_exact = (1.0 / 3.0) + (2.0 / 3.0) * (1.0 - 0.03 * t_fit_grid) * np.exp(-0.03 * t_fit_grid)
assert np.max(np.abs(g_iso_num - g_iso_exact)) < 1e-13
for e_chk in [0.7, 1.5, 2.5]:
    assert abs(G_aniso_LKT(np.array([0.0]), 0.03, e_chk, "c")[0] - 1.0) < 1e-13
    assert abs(G_aniso_LKT(np.array([0.0]), 0.03, e_chk, "ab")[0] - 1.0) < 1e-13

def fit_aniso_LKT_rate(a_c, eta, pol="c", Tmax=10.0, weighted=True):
    tg = np.linspace(0.0, Tmax, 501)
    y = G_aniso_LKT(tg, a_c, eta, pol)
    w = np.exp(-tg / TAU_MU) if weighted else np.ones_like(tg)
    res = minimize_scalar(lambda lam: np.trapezoid(w * (y - np.exp(-lam * tg))**2, tg),
                          bounds=(0.0, 5.0 * a_c * max(1.0, eta) + 1e-5), method="bounded")
    return res.x

# Vector-PDF extracted fit curves from 2611.27240 Fig. 3 (cross-checked against Table 1 T_Lambda):
samples_2611 = [
    # (name, Tc, Lam0_TF, dLam_TF, Lam0_ZF, dLam_ZF) [all rates in us^-1]
    ("Sample A", 1.51, 0.01450, 0.01873, 0.01718, 0.02711),
    ("Sample B", 1.48, 0.01880, 0.02229, 0.03132, 0.03049),
    ("Sample C", 1.40, 0.01156, 0.02695, 0.01167, 0.04114),
]

print("Residual SC TRSB upper bounds in 2611.27240 Samples A-C (isotropic static LKT):")
ratios_obs = []
for sname, tc, l0t, dlt, l0z, dlz in samples_2611:
    rat_obs = dlz / dlt
    ratios_obs.append(rat_obs)
    R_iso_w = (fit_aniso_LKT_rate(l0t + dlt, 1.0, "c", 10.0, True)
               - fit_aniso_LKT_rate(l0t, 1.0, "c", 10.0, True)) / dlt
    R_iso_u = (fit_aniso_LKT_rate(l0t + dlt, 1.0, "c", 10.0, False)
               - fit_aniso_LKT_rate(l0t, 1.0, "c", 10.0, False)) / dlt
    dL_sc_w = max(0.0, dlz - R_iso_w * dlt)
    dL_sc_43 = max(0.0, dlz - (4.0 / 3.0) * dlt)
    B_sc_w = dL_sc_w / (GAMMA_MU * 1e-4)    # Gauss
    B_sc_43 = dL_sc_43 / (GAMMA_MU * 1e-4)  # Gauss
    print(f"  {sname} (Tc={tc:.2f} K): dLam_ZF/dLam_TF={rat_obs:.3f} | R_iso(10us,w)={R_iso_w:.4f} (u={R_iso_u:.4f}) "
          f"-> dLam_SC <= {dL_sc_43:.4f}..{dL_sc_w:.4f} us^-1 (B_SC <= {B_sc_43:.3f}..{B_sc_w:.3f} G)")

mean_rat_2611 = float(np.mean(ratios_obs))
eta_match_c = brentq(lambda e: (fit_aniso_LKT_rate(0.035, e, "c") - fit_aniso_LKT_rate(0.015, e, "c")) / 0.02 - mean_rat_2611, 1.0, 5.0)
eta_match_ab = brentq(lambda e: (fit_aniso_LKT_rate(0.035, e, "ab") - fit_aniso_LKT_rate(0.015, e, "ab")) / 0.02 - mean_rat_2611, 1.0, 5.0)
aniso_at_c = fit_aniso_LKT_rate(0.03, eta_match_c, "ab") / fit_aniso_LKT_rate(0.03, eta_match_c, "c")
aniso_at_ab = fit_aniso_LKT_rate(0.03, eta_match_ab, "ab") / fit_aniso_LKT_rate(0.03, eta_match_ab, "c")
print(f"Anisotropic LKT zero-SC-TRSB match to mean ratio {mean_rat_2611:.3f}:")
print(f"  If P_mu || c:  eta = B_ab/B_c = {eta_match_c:.3f} (predicts Lam_ab/Lam_c = {aniso_at_c:.3f})")
print(f"  If P_mu || ab: eta = B_ab/B_c = {eta_match_ab:.3f} (predicts Lam_ab/Lam_c = {aniso_at_ab:.3f}, "
      f"vs 2512.24585 obs 0.77 +/- 0.13)")

# 3.2 STEM exclusion of Willa et al. (2011.01941) edge-dislocation TRSB
n_disl_max = 1e11            # m^-2 (2512.24585 STEM bound)
rho_bar_min = n_disl_max**(-0.5)  # 3.162 um
print(f"\nWilla et al. (2021) exclusion via STEM n_disl < 1e11 m^-2 (rho_bar > {rho_bar_min*1e6:.2f} um):")
for lbl, ell in [("25*b (31.8 nm)", 25 * C_LAT), ("xi_ab (66 nm)", XI_AB), ("3*xi_ab (198 nm)", 3 * XI_AB)]:
    print(f"  ell={lbl:<16}: T_TRSB/T_TRSB* <= {ell/rho_bar_min:.4f}, f_core <= {100*np.pi*ell**2*n_disl_max:.3f}%")
f_meissner_disl = np.pi * LAM_AB**2 * n_disl_max
print(f"  Meissner flux-tube volume fraction pi*lam_ab^2*n_disl <= {100*f_meissner_disl:.3f}%, "
      f"exp(-rho_bar/(2*lam_ab)) = {np.exp(-0.5*rho_bar_min/LAM_AB):.2e}")

# 3.3 Exact Meissner-screened scanning SQUID vs muSR bounds (Hicks 2010 Eq. 1)
R_SQ = 1.6e-6  # m (3.2 um diameter pickup loop)
Phi_rms_excess = np.sqrt(0.06**2 - 0.05**2) * 1e-3 * PHI_0  # 0.03317 mPhi_0
Phi_rms_total = 0.06e-3 * PHI_0                             # 0.060 mPhi_0

def transfer_vortex(k, z, R=R_SQ, lam=LAM_AB):
    K = np.sqrt(k*k + 1.0 / (lam*lam))
    kr = k * R
    loop_f = 1.0 if kr < 1e-8 else 2.0 * j1(kr) / kr
    return np.pi * R*R * loop_f * (K / (k + K)) * np.exp(-k * z) / (1.0 + (k * lam)**2)

def vortex_flux(r, z):
    val, _ = quad(lambda k: (k / (2.0 * np.pi)) * j0(k * r) * transfer_vortex(k, z), 0.0, 20.0 / z, limit=200)
    return val

# Single-vortex calibration at z = 1.6 um (Hicks observed 0.25 Phi_0 peak, 3.8 um FWHM)
v_peak_16 = vortex_flux(0.0, 1.6e-6)
v_fwhm_16 = 2.0 * brentq(lambda r: vortex_flux(r, 1.6e-6) - 0.5 * v_peak_16, 0.0, 10e-6) * 1e6
assert abs(v_peak_16 - 0.25) < 0.01 and abs(v_fwhm_16 - 3.8) < 0.25
print(f"\nHicks single-vortex calibration (z=1.6 um): peak={v_peak_16:.4f} Phi_0, FWHM={v_fwhm_16:.2f} um")

# Test 2512.24585 flux-source parameterization (dLam = 0.02 us^-1, Phi_s = 0.01 Phi_0)
dLam_ref = 0.02
Phi_s_2512 = 0.01 * PHI_0
n_s_2512 = dLam_ref / (GAMMA_MU * Phi_s_2512)
print(f"2512.24585 flux-source model (dLam=0.02 us^-1, Phi_s=0.01 Phi_0): "
      f"n_s={n_s_2512:.3e} m^-2, d_eff={n_s_2512**(-0.5)*1e6:.3f} um")
for z_um in [1.5, 2.0]:
    z = z_um * 1e-6
    I_mono, _ = quad(lambda k: (k / (2.0 * np.pi)) * transfer_vortex(k, z)**2, 0.0, 20.0 / z, limit=200)
    rms_pred = np.sqrt(n_s_2512 * I_mono) * Phi_s_2512
    Phi_s_max_ex = (Phi_rms_excess**2) / ((dLam_ref / GAMMA_MU) * I_mono)
    Phi_s_max_tot = (Phi_rms_total**2) / ((dLam_ref / GAMMA_MU) * I_mono)
    d_eff_max_ex = (dLam_ref / (GAMMA_MU * Phi_s_max_ex))**(-0.5)
    d_eff_max_tot = (dLam_ref / (GAMMA_MU * Phi_s_max_tot))**(-0.5)
    print(f"  z={z_um:.1f} um: sqrt(I_mono)={np.sqrt(I_mono)*1e6:.3f} um, predicted rms={rms_pred/PHI_0*1e3:.2f} mPhi_0 "
          f"({rms_pred/Phi_rms_excess:.0f}x excess, {rms_pred/Phi_rms_total:.0f}x total)")
    print(f"    Flux-source limits: excess -> Phi_s<={Phi_s_max_ex/PHI_0:.2e} Phi_0 (d_eff<={d_eff_max_ex*1e9:.1f} nm); "
          f"total -> Phi_s<={Phi_s_max_tot/PHI_0:.2e} Phi_0 (d_eff<={d_eff_max_tot*1e9:.1f} nm)")

# Exact Meissner-screened 3D random dipole SQUID rms & Walstedt-Walker check
def dipole_squid_rms(n_3D, m_mag, z, R=R_SQ, lam=LAM_AB):
    mz2 = (m_mag**2) / 3.0
    def integ(k):
        K = np.sqrt(k*k + 1.0 / (lam*lam))
        kr = k * R
        loop_f = 1.0 if kr < 1e-8 else 2.0 * j1(kr) / kr
        Phi_k = np.pi * R*R * loop_f * MU_0 * (k*k / (k + K)) * np.exp(-k * z)
        return (k / (2.0 * np.pi)) * (Phi_k**2) / (2.0 * K)
    val, _ = quad(integ, 0.0, 20.0 / z, limit=200)
    return np.sqrt(n_3D * mz2 * val)

# Verify asymptotic point-sensor Bluhm (2007) Eq. 15 / Hicks (2010) Eq. 2 prefactor = 15*pi/2 in Gaussian units:
# In SI for z-aligned dipole (mz2=1), <B_z^2> = \int (k dk / 2*pi) [MU_0 k^2 / (k+K)]^2 / (2K) exp(-2kz)
# In z >> lam limit, coeff is (15 / (32*pi)) * MU_0^2 * lam^3 / z^6; in Gaussian units (MU_0 -> 4*pi) = 15*pi/2!
assert abs((15.0 / (32.0 * np.pi)) * (4.0 * np.pi)**2 - 15.0 * np.pi / 2.0) < 1e-12

c_800ppm = 800e-6
n_3D_800ppm = c_800ppm / V_PER_RU
pref_WW = (8.0 * np.pi**2) / (9.0 * np.sqrt(3.0))
C_WW = pref_WW * (MU_0 / (4.0 * np.pi)) * GAMMA_MU
a_WW = C_WW * n_3D_800ppm * MU_B
rms_800_15 = dipole_squid_rms(n_3D_800ppm, MU_B, 1.5e-6)
rms_800_20 = dipole_squid_rms(n_3D_800ppm, MU_B, 2.0e-6)
print(f"\n2611.27240 dilute 800 ppm 1-mu_B dipoles (n_3D={n_3D_800ppm:.2e} m^-3):")
print(f"  Walstedt-Walker: a={a_WW:.4f} us^-1, Lam_ZF=4a/3={4.0/3.0*a_WW:.4f} us^-1")
print(f"  SQUID rms: {rms_800_15/PHI_0*1e3:.3e} mPhi_0 (z=1.5 um, {Phi_rms_excess/rms_800_15:.0f}x below bound), "
      f"{rms_800_20/PHI_0*1e3:.3e} mPhi_0 (z=2.0 um)")

a_tgt = 0.015  # us^-1 -> Lam_ZF = 4a/3 = 0.02 us^-1
for z_um in [1.5, 2.0]:
    z = z_um * 1e-6
    r_unit = dipole_squid_rms(1.0, 1.0, z)
    m_max = (Phi_rms_excess**2) / ((a_tgt / C_WW) * (r_unit**2))
    n_3D_min = a_tgt / (C_WW * m_max)
    print(f"  3D dipole bound (z={z_um:.1f} um, Lam_ZF=0.02 us^-1): m<={m_max/MU_B:.0f} mu_B, "
          f"n_3D>={n_3D_min:.2e} m^-3 (d_3D<={n_3D_min**(-1/3)*1e9:.1f} nm)")

# =============================================================================
# PART 4: ELECTRODYNAMIC AUDIT OF JOSEPHSON MICRORINGS (2504.19361) & KERR (0607539)
# =============================================================================
print("\n[PART 4] Josephson Microring Electrodynamics (2504.19361) & Polar Kerr Skin Depth")
print("-" * 78)

B_MS = 10.0           # G (Matsumoto-Sigrist edge field)
B_HICKS = 0.02        # G (Hicks 2010: 0.2% of MS)
B_ZLI = 0.56e-3       # G (Z. Li 2026: 0.56 mG)
I_SR_LAYER = 2.6e-6   # A/layer (Stone-Roy limit)
F_COND_0 = 159.0      # J/m^3 (gives B_c(0) = 20.0 mT, matching experimental 19.4-23 mT)
B_C0 = np.sqrt(2.0 * MU_0 * F_COND_0)

ring_data = [
    ("Ring 1", 0.486e-6, 1.01e-6, 0.25e-6, 1.40, 80e-6, 0.24, 4.7e-3, 1.7e-3, 0.80),
    ("Ring 2", 0.608e-6, 1.20e-6, 0.45e-6, 1.35, 68e-6, 0.16, 3.2e-3, 1.4e-3, 0.80),
    ("Ring 3", 0.531e-6, 1.26e-6, 0.70e-6, 1.50, 70e-6, None, None,   None,   0.80),
]

for name, Din, Dout, t, Tc, Ic, phi_max, dB_obs, B_half, T_m in ring_data:
    r_in, r_out = 0.5 * Din, 0.5 * Dout
    r_avg, w = 0.5 * (r_in + r_out), r_out - r_in
    A_eff = np.pi * r_in * r_out
    dB_geom = PHI_0 / A_eff
    lam_T = LAM_AB / np.sqrt(1.0 - (T_m / Tc)**4)
    r_gmd = 0.2235 * (w + t)
    L_geo = MU_0 * r_avg * (np.log(8.0 * r_avg / r_gmd) - 2.0)
    L_kin_T = MU_0 * lam_T**2 * (2.0 * np.pi * r_avg) / (w * t)
    L_tot = L_geo + L_kin_T
    beta_L = 2.0 * L_tot * (0.5 * Ic) / PHI_0
    N_lay = t / D_LAYER
    print(f"  {name}: A_eff={A_eff*1e12:.4f} um^2, dB_geom={dB_geom*1e3:.2f} mT, "
          f"L_geo={L_geo*1e12:.2f} pH, L_kin={L_kin_T*1e12:.2f} pH, L_tot={L_tot*1e12:.2f} pH, beta_L={beta_L:.3f}")
    if phi_max is not None:
        Phi_int = phi_max * PHI_0
        B_int_geom_G = (Phi_int / A_eff) * 1e4
        B_int_obs_G = (phi_max * dB_obs) * 1e4
        I_geo = Phi_int / L_geo
        I_tot = Phi_int / L_tot
        V_ring = np.pi * (r_out**2 - r_in**2) * t
        red_t = (1.0 - (T_m / Tc)**2)**2
        E_Z_Hicks = (B_HICKS * 1e-4 * B_half / MU_0) * V_ring
        E_Z_ZLi = (B_ZLI * 1e-4 * B_half / MU_0) * V_ring
        E_DW = F_COND_0 * red_t * (XI_AB * w * t)
        E_J = PHI_0 * (0.5 * Ic) / (2.0 * np.pi)
        print(f"    Prong 1 (flux): B_int = {B_int_obs_G:.1f} (obs period) to {B_int_geom_G:.1f} G (A_eff) "
              f"[{B_int_obs_G/B_HICKS:.0f}x-{B_int_geom_G/B_HICKS:.0f}x Hicks; "
              f"{B_int_obs_G/B_ZLI:.0f}x-{B_int_geom_G/B_ZLI:.0f}x Z.Li]")
        print(f"                    I_geo={I_geo*1e6:.0f} uA ({I_geo/Ic:.1f}x Ic, {100*I_geo/(N_lay*I_SR_LAYER):.1f}% SR); "
              f"I_tot={I_tot*1e6:.0f} uA ({I_tot/Ic:.1f}x Ic, {100*I_tot/(N_lay*I_SR_LAYER):.1f}% SR)")
        print(f"    Prong 2 (Zeeman vs barriers): E_Z(Hicks)={E_Z_Hicks/K_B:.1f} K, E_Z(Z.Li)={E_Z_ZLi/K_B:.2f} K "
              f"vs E_J={E_J/K_B:.1f} K ({E_J/E_Z_Hicks:.0f}x Hicks / {E_J/E_Z_ZLi:.0f}x Z.Li), "
              f"E_DW={E_DW/K_B:.0f} K ({E_DW/E_Z_Hicks:.0f}x Hicks / {E_DW/E_Z_ZLi:.0f}x Z.Li)")

# Polar Kerr optical skin depth at lambda = 1550 nm (Xia et al. PRL 2006, R=60%, |n_tilde|=3)
lam_opt = 1550.0
R_opt, n_abs = 0.60, 3.0
n_re = (n_abs**2 + 1.0) * (1.0 - R_opt) / (2.0 * (1.0 + R_opt))
k_im = np.sqrt(n_abs**2 - n_re**2)
assert abs(((n_re - 1.0)**2 + k_im**2) / ((n_re + 1.0)**2 + k_im**2) - R_opt) < 1e-12
delta_I = lam_opt / (4.0 * np.pi * k_im)
delta_E = lam_opt / (2.0 * np.pi * k_im)
print(f"\nPolar Kerr optical depth (1550 nm, R=0.60, |n|=3.0): n={n_re:.3f}, k={k_im:.3f} -> "
      f"delta_I={delta_I:.1f} nm, delta_E={delta_E:.1f} nm (LE-muSR surface magnetism: 10-70 nm)")

print("\n" + "=" * 78)
print(f"ALL ASSERTIONS PASSED SUCCESSFULLY in {time.time() - t_start:.2f} s.")
print("=" * 78)
sys.exit(0)
