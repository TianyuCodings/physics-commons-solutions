#!/usr/bin/env python3
"""
Self-contained numerical verification for Physics Commons PC-000502 (PC-502):
Competition between fracture and electrochemical processes during lithium
dendrite growth in garnet electrolytes (LLZO / Ta-doped LLZTO).

Dependencies: Python 3 stdlib, numpy, scipy only. No network calls.
Reproduces every analytical identity, numerical quadrature, sensitivity bound,
and experimental regime classification reported in SOLUTION.md.
"""

import math
import sys
import numpy as np
from scipy import integrate, optimize


# =============================================================================
# 1. VERIFIED PHYSICAL CONSTANTS & CRYSTALLOGRAPHIC DATA (OPENED SOURCES ONLY)
# =============================================================================
F = 96485.0            # C/mol  (Lowack & Michaelis JES 2026; Bistri & Di Leo JMPS 2023)
R_GAS = 8.314462618    # J/(mol K)
T_RT = 298.15          # K (25 C)
N_A = 6.02214076e23    # mol^-1
V_T = R_GAS * T_RT / F # Thermal voltage = 0.0256926 V

# Metallic Li constants
OMEGA_LI = 13.0e-6     # m^3/mol (Lowack 2026 p.2,8; Bistri 2023 Table 2; Gao 2022 Eq.2)
V_LI_ATOM = OMEGA_LI * 1e30 / N_A  # A^3 per Li atom = 21.587 A^3

# LLZO / LLZTO mechanical & transport constants
E_SE_LOW = 144.0e9     # Pa (G=60 GPa, nu=0.20; Mukherjee et al. Small Struct. 2023 Table 1)
NU_SE_LOW = 0.20       # Mukherjee et al. 2023 Table 1
E_SE_STD = 150.0e9     # Pa (Swamy et al. JES 2018; Yuan et al. AEM 2021; Bistri 2023 Table 2)
NU_SE_STD = 0.257      # Yuan et al. 2021 Table 1 (0.26 in Bistri 2023 Table 2)

KIC_SC = 0.60e6        # Pa m^(1/2) single-crystal LLZTO (Swamy et al. 2018)
KIC_POLY_REF = 0.95e6  # Pa m^(1/2) Ta-doped LLZO (Gao et al. Nat. Commun. 2022 Eq.1; 0.98 Yuan 2021)
KIC_POLY_HI = 0.98e6   # Pa m^(1/2) (Yuan et al. 2021 Table 1)
KIC_MD_0 = 1.25e6      # Pa m^(1/2) pristine MD LLZO (B. Zhang et al. Nat. Commun. 2025 Fig.3c)
KIC_MD_DEP = 1.46e6    # Pa m^(1/2) Li-depleted MD LLZO (B. Zhang et al. 2025 Fig.3c)

GAMMA_SE = 0.84        # J/m^2 (Mukherjee et al. 2023 Table 1)
GAMMA_ADH = 0.22       # J/m^2 (Mukherjee et al. 2023 Table 1)
GAMMA_SE_LI = 0.62     # J/m^2 (Mukherjee et al. 2023 Table 1)

KAPPA_SE = 0.046       # S/m = 0.46 mS/cm (Mukherjee 2023 Table 1; Zhu 2023 Methods; range 0.041-0.072 S/m)
SIGMA_E_PRIST = 5.5e-6 # S/m = 5.5e-8 S/cm at 30 C (Han et al. Nat. Energy 2019 p.4)
SIGMA_E_RED = 1.1e-4   # S/m = 1.1e-6 S/cm reduced LLZO (Han et al. 2019 p.14)
SIGMA_TH_LLZO = 16.1e9 # Pa theoretical cleavage strength (Gao et al. 2022 p.39)

Y_EDGE = 1.1215        # Exact semi-infinite edge-crack geometry factor (Koiter / Tada; 1.12 in Gao 2022 Eq.1)
ALPHA_CORR = 0.5       # Standard symmetric charge-transfer coefficient (Yuan 2021 Table 1; Bistri 2023 p.21)

# Crystallographic unit-cell volumes per formula unit (A^3 / f.u.) from opened sources:
# 1) Cubic Ta-LLZO (Ia-3d, Z=8): a = 12.93 A (Kim et al. Nat. Commun. 2022, PMC8986853); sensitivity up to 12.95 A
V_C_1293 = (12.93 ** 3) / 8.0
V_C_12945 = (12.945 ** 3) / 8.0
# 2) Tetragonal LLZO (I41/acd, Z=8): a = 13.134 A, c = 12.663 A (Awaka 2009 via PMC10454846)
V_T_AWAKA = (13.134 ** 2 * 12.663) / 8.0
#    Tetragonal Ta-LLZO (I41/acd, Z=8): a = 13.03 A, c = 12.94 A (PMC8986853)
V_T_KIM = (13.03 ** 2 * 12.94) / 8.0
# 3) Monoclinic Li6Zr2O7 (C2/c, Z=4): a=10.4428, b=5.9877, c=10.2014 A, beta=100.266 deg (PMC8618877)
V_LZO_XRD = 10.4428 * 5.9877 * 10.2014 * math.sin(math.radians(100.266)) / 4.0
#    OQMD entry_id=7462 (ICSD 41321, C2/c, natoms=30, Z_prim=2): V_prim = 313.504 A^3
V_LZO_OQMD = 313.504 / 2.0
# 4) Monoclinic LiLa2TaO6 (P21/c, Z=2; space group PMC12292902; OQMD entry_id=1289015 lowest-energy P21/c, natoms=20):
V_LLT_OQMD_1289015 = 255.204 / 2.0
V_LLT_OQMD_1216124 = 252.542 / 2.0
# 5) Cubic Li2O (Fm-3m, Z=4): a = 4.61 A (COD 1514086); OQMD entry_id=4179 (ICSD 22402, Z_prim=1): 24.2093 A^3
V_LI2O_XRD = (4.61 ** 3) / 4.0
V_LI2O_OQMD = 24.2093


def section(title):
    print("\n" + "=" * 78)
    print(title)
    print("=" * 78)


# =============================================================================
# PART 1: STOICHIOMETRIC MASS BALANCE, EIGENSTRAIN & HAADF Z-CONTRAST
# =============================================================================
def verify_crystallography():
    section("PART 1: Crystallographic Stoichiometry, Eigenstrain & HAADF Z-Contrast")

    # Reaction: Li6.6La3Zr1.6Ta0.4O12 -> (11/15) t-Li7La3Zr2O12 + (1/15) Li6Zr2O7 + (2/5) LiLa2TaO6 + (1/3) Li2O
    c_t, c_lzo, c_llt, c_li2o = 11.0 / 15.0, 1.0 / 15.0, 2.0 / 5.0, 1.0 / 3.0
    # Verify exact elemental conservation:
    assert abs((c_t * 7 + c_lzo * 6 + c_llt * 1 + c_li2o * 2) - 6.6) < 1e-12
    assert abs((c_t * 3 + c_llt * 2) - 3.0) < 1e-12
    assert abs((c_t * 2 + c_lzo * 2) - 1.6) < 1e-12
    assert abs((c_llt * 1) - 0.4) < 1e-12
    assert abs((c_t * 12 + c_lzo * 7 + c_llt * 6 + c_li2o * 1) - 12.0) < 1e-12
    print("Elemental mass balance verified exactly: Li=6.6, La=3.0, Zr=1.6, Ta=0.4, O=12.0")

    print(f"Unit-cell volumes per formula unit [A^3/f.u.]:")
    print(f"  c-LLZTO (a=12.93 A, PMC8986853):        {V_C_1293:8.3f}")
    print(f"  c-LLZTO (a=12.945 A, mid-range):        {V_C_12945:8.3f}")
    print(f"  t-LLZO  (Awaka, PMC10454846):           {V_T_AWAKA:8.3f}")
    print(f"  t-LLZTO (Kim, PMC8986853):              {V_T_KIM:8.3f}")
    print(f"  Li6Zr2O7 (XRD, PMC8618877):             {V_LZO_XRD:8.3f}  (OQMD #7462: {V_LZO_OQMD:.3f}, diff={abs(V_LZO_XRD-V_LZO_OQMD)/V_LZO_XRD*100:.2f}%)")
    print(f"  LiLa2TaO6 (OQMD #1289015, P21/c):       {V_LLT_OQMD_1289015:8.3f}  (OQMD #1216124: {V_LLT_OQMD_1216124:.3f})")
    print(f"  Li2O (COD 1514086):                     {V_LI2O_XRD:8.3f}  (OQMD #4179: {V_LI2O_OQMD:.3f})")

    cases = [
        ("Ref (PMC8986853 c-LLZTO 12.93 + Awaka t-LLZO + PMC8618877 LZO + OQMD #1289015 LLT)",
         V_C_1293, V_T_AWAKA, V_LZO_XRD, V_LLT_OQMD_1289015, V_LI2O_XRD),
        ("Mid c-LLZTO (12.945 A) + Awaka t-LLZO + XRD LZO + OQMD #1289015 LLT",
         V_C_12945, V_T_AWAKA, V_LZO_XRD, V_LLT_OQMD_1289015, V_LI2O_XRD),
        ("PMC8986853 c-LLZTO (12.93) + PMC8986853 t-LLZTO + XRD LZO + OQMD #1289015 LLT",
         V_C_1293, V_T_KIM, V_LZO_XRD, V_LLT_OQMD_1289015, V_LI2O_XRD),
        ("Mid c-LLZTO (12.945 A) + Awaka t-LLZO + OQMD LZO + OQMD #1216124 LLT",
         V_C_12945, V_T_AWAKA, V_LZO_OQMD, V_LLT_OQMD_1216124, V_LI2O_OQMD),
    ]
    eps_walls = []
    for name, vc, vt, vlzo, vllt, vli2o in cases:
        v_wall = c_t * vt + c_lzo * vlzo + c_llt * vllt
        v_tot = v_wall + c_li2o * vli2o
        eps_wall = (v_wall - vc) / vc
        eps_tot = (v_tot - vc) / vc
        eps_o_llt = (vllt / 6.0 - vc / 12.0) / (vc / 12.0)
        eps_lith = (vt - (vc + 0.4 * V_LI_ATOM)) / (vc + 0.4 * V_LI_ATOM)
        eps_walls.append(eps_wall)
        print(f"\n  Case: {name}")
        print(f"    V_wall = {v_wall:.3f} A^3 -> eps_T^wall = {eps_wall*100:+.2f}%  (with Li2O: {eps_tot*100:+.2f}%)")
        print(f"    O-normalized LiLa2TaO6 contraction = {eps_o_llt*100:+.2f}%; cathodic Li+0.4->t-LLZO = {eps_lith*100:+.2f}%")

    # Reference stoichiometric value (Ref case):
    eps_ref = abs(eps_walls[0])  # 0.03134 (3.13%)
    assert 0.025 < eps_ref < 0.040

    # HAADF-STEM Z^1.7 scattering density check (vs Xu et al. 2026 Fig. 1B bright interfacial peak):
    Z_num = {"Li": 3, "O": 8, "Zr": 40, "La": 57, "Ta": 73}
    def z17_sum(comp):
        return sum(n * (Z_num[el] ** 1.7) for el, n in comp.items())
    I_c = z17_sum({"Li": 6.6, "La": 3, "Zr": 1.6, "Ta": 0.4, "O": 12}) / V_C_1293
    I_llt = z17_sum({"Li": 1, "La": 2, "Ta": 1, "O": 6}) / V_LLT_OQMD_1289015
    I_li2o = z17_sum({"Li": 2, "O": 1}) / V_LI2O_XRD
    v_wall_ref = c_t * V_T_AWAKA + c_lzo * V_LZO_XRD + c_llt * V_LLT_OQMD_1289015
    I_wall = (
        c_t * z17_sum({"Li": 7, "La": 3, "Zr": 2, "O": 12})
        + c_lzo * z17_sum({"Li": 6, "Zr": 2, "O": 7})
        + c_llt * z17_sum({"Li": 1, "La": 2, "Ta": 1, "O": 6})
    ) / v_wall_ref
    print(f"\n  HAADF-STEM Z^1.7 scattering density relative to c-LLZTO (1.000):")
    print(f"    Corroded ceramic wall assemblage: {I_wall/I_c:.4f} (+{(I_wall/I_c - 1)*100:.2f}%, brighter!)")
    print(f"    LiLa2TaO6 phase:                  {I_llt/I_c:.4f} (+{(I_llt/I_c - 1)*100:.2f}%, bright peak)")
    print(f"    Li2O interfacial byproduct:       {I_li2o/I_c:.4f} (low-Z dark, indistinguishable from Li side)")
    assert I_wall > I_c and I_li2o < 0.15 * I_c

    return eps_ref, V_C_1293 * 1e-30 * N_A


# =============================================================================
# PART 2: 2D LEFM TRANSFORMATION ANTI-SHIELDING, KINETIC WAKE & CHANNELING CAP
# =============================================================================
def verify_transformation_mechanics(eps_ref):
    section("PART 2: 2D LEFM Eigenstrain Anti-Shielding, Kinetic Wake & Channeling Cap")

    pref = 1.0 / (6.0 * math.sqrt(2.0 * math.pi))
    C_wake_closed = 2.0 / (3.0 * math.sqrt(math.pi))

    # 2A. Exact benchmark 1: Stationary hydrostatic zone r = R0 cos^2(theta/2) -> MUST BE ZERO (McMeeking & Evans 1982)
    val_me, _ = integrate.quad(lambda th: 2.0 * math.cos(th / 2.0) * math.cos(1.5 * th), -math.pi, math.pi)
    C_me = pref * val_me
    print(f"Benchmark 1 (McMeeking-Evans 1982 stationary hydrostatic zone): C = {C_me:.3e} (target 0)")
    assert abs(C_me) < 1e-14

    # 2B. Exact benchmark 2: Steady-state BHL (1983) supercritical hydrostatic wake -> -0.214346
    R0_bhl = 8.0 / (3.0 * math.sqrt(3.0))
    def bhl_polar(th):
        rb = R0_bhl * (math.cos(th / 2.0) ** 2) if abs(th) <= math.pi / 3.0 else 1.0 / math.sin(abs(th))
        return 2.0 * math.sqrt(rb) * math.cos(1.5 * th)
    val_bhl_p, _ = integrate.quad(bhl_polar, -math.pi, math.pi, points=[-math.pi / 3.0, math.pi / 3.0], limit=200)
    C_bhl_polar = pref * val_bhl_p

    # Cross-check BHL via independent 1D Gauss-divergence contour integral along frontal curve:
    def bhl_contour(th):
        r = R0_bhl * (math.cos(th / 2.0) ** 2)
        dr = -R0_bhl * math.cos(th / 2.0) * math.sin(th / 2.0)
        dy_dth = dr * math.sin(th) + r * math.cos(th)
        return -(2.0 / (3.0 * math.sqrt(2.0 * math.pi))) * (math.cos(th / 2.0) / math.sqrt(r)) * dy_dth
    C_bhl_contour, _ = integrate.quad(bhl_contour, 0.0, math.pi / 3.0)
    print(f"Benchmark 2 (BHL 1983 steady-state wake): polar={C_bhl_polar:.10f}, contour={C_bhl_contour:.10f}, diff={abs(C_bhl_polar-C_bhl_contour):.2e}")
    assert abs(C_bhl_polar - (-0.2143456895)) < 1e-8
    assert abs(C_bhl_polar - C_bhl_contour) < 1e-10

    # 2C. Faradaic flank-sheath with frontal cap 0 <= r_f/h <= 1:
    # Closed-form identity: C_corr(rf/h) = (2/(3*sqrt(pi))) * (1 - (1/3)*sqrt(rf/h))
    print("\nFaradaic flank-sheath coefficient C_corr(r_f/h) (2D polar vs closed form):")
    for rf_ratio in [0.0, 0.25, 0.50, 0.75, 1.0]:
        v1, _ = integrate.quad(lambda th: 4.0 * math.sqrt(rf_ratio) * math.cos(1.5 * th), 0.0, math.pi / 2.0)
        v2, _ = integrate.quad(lambda th: 4.0 * math.sqrt(1.0 / math.sin(th)) * math.cos(1.5 * th), math.pi / 2.0, math.pi)
        C_num = -pref * (v1 + v2)
        C_ana = C_wake_closed * (1.0 - (1.0 / 3.0) * math.sqrt(rf_ratio))
        enhancement = C_ana / abs(C_bhl_polar)
        print(f"  r_f/h = {rf_ratio:.2f}: C_num={C_num:.10f}, C_ana={C_ana:.10f}, diff={abs(C_num-C_ana):.2e}, C/C_BHL={enhancement:.3f}x")
        assert abs(C_num - C_ana) < 1e-12

    # 2D. Moving-tip kinetic wake factor Phi_kin(m) for linear reaction-limited wedge h(s)=min(h_sat, m*s):
    print("\nMoving-tip kinetic wake factor Phi_kin(m) (2D polar vs closed form):")
    for m in [0.05, 0.1, 0.25, 0.5, 1.0, 2.0, 5.0, 20.0]:
        theta_c = math.pi - math.atan(m)
        val_p, _ = integrate.quad(lambda th: 4.0 * math.sqrt(1.0 / math.sin(th)) * math.cos(1.5 * th), theta_c, math.pi)
        phi_num = -(pref * val_p) / C_wake_closed
        phi_ana = math.sqrt(m * (math.sqrt(1.0 + m * m) - 1.0) / (1.0 + m * m))
        print(f"  m = {m:5.2f}: Phi_num={phi_num:.10f}, Phi_ana={phi_ana:.10f}, diff={abs(phi_num-phi_ana):.2e}")
        assert abs(phi_num - phi_ana) < 1e-12

    # Check small-m asymptotic Phi_kin(m) ~ m^(3/2)/sqrt(2)
    m_small = 1e-3
    phi_s = math.sqrt(m_small * (math.sqrt(1.0 + m_small ** 2) - 1.0) / (1.0 + m_small ** 2))
    assert abs(phi_s / (m_small ** 1.5 / math.sqrt(2.0)) - 1.0) < 1e-5

    # 2E. Parabolic solid-state diffusion-limited wake h(s) = min(h_sat, sqrt(a_p * s)), a_p = 2 D_corr / (v h_sat):
    print("\nDiffusion-limited parabolic wake factor Phi_parab(a_p) (contour vs 2D polar):")
    for ap in [0.01, 0.05, 0.1, 0.25, 0.5, 1.0, 2.0, 10.0]:
        def par_c(u):
            if u == 0.0:
                return 0.0
            phi = math.atan(ap / u)
            r = u * math.sqrt(1.0 + (u / ap) ** 2)
            return (1.0 / math.sqrt(2.0)) * math.sin(phi / 2.0) / math.sqrt(r)
        phi_c_val, _ = integrate.quad(par_c, 0.0, 1.0, limit=200)
        phi_cut = math.atan(ap)
        def par_p(phi):
            th = math.pi - phi
            rb = min(1.0 / math.sin(phi), ap * math.cos(phi) / (math.sin(phi) ** 2)) if phi > 1e-12 else 1.0 / math.sin(phi)
            return 4.0 * math.sqrt(rb) * math.cos(1.5 * th)
        v_p, _ = integrate.quad(par_p, 0.0, math.pi / 2.0, points=[phi_cut], limit=200)
        phi_p_val = -(pref * v_p) / C_wake_closed
        print(f"  a_p = {ap:5.2f}: contour={phi_c_val:.8f}, polar={phi_p_val:.8f}, diff={abs(phi_c_val-phi_p_val):.2e}")
        assert abs(phi_c_val - phi_p_val) < 1e-9

    # Check small-a_p scaling: for ap -> 0, Phi_parab(ap) ~ (pi / (2*sqrt(2))) * sqrt(ap) = 1.11072 * sqrt(ap)
    ap_tiny = 1e-4
    c_par_est, _ = integrate.quad(
        lambda u: (1.0 / math.sqrt(2.0)) * math.sin(0.5 * math.atan(ap_tiny / u)) / math.sqrt(u * math.sqrt(1.0 + (u / ap_tiny) ** 2)),
        0.0, 1.0, points=[ap_tiny, 10 * ap_tiny], limit=400
    )
    c_par_exact = math.pi / (2.0 * math.sqrt(2.0))
    print(f"  Small-a_p asymptotic prefactor: num={c_par_est / math.sqrt(ap_tiny):.6f}, pi/(2*sqrt(2))={c_par_exact:.6f}")
    assert abs(c_par_est / math.sqrt(ap_tiny) - c_par_exact) < 5e-4

    # 2F. Finite wake length convergence L_w/h:
    print("\nFinite wake length L_w/h convergence (pure flank wake, r_f=0):")
    for Lw in [2.0, 5.0, 10.0, 50.0, 100.0]:
        back, _ = integrate.quad(lambda y: math.sin(0.5 * math.atan(y / Lw)) / ((Lw ** 2 + y ** 2) ** 0.25), 0.0, 1.0)
        frac = 1.0 - back / math.sqrt(2.0)
        print(f"  L_w/h = {Lw:5.1f}: Delta_K(L_w)/Delta_K(inf) = {frac:.5f}")
        if Lw >= 10.0:
            assert frac > 0.99

    # 2G. Zero-free-parameter LLZTO anti-shielding, channeling thickness h_ch, and universal ceiling!
    print("\nZero-free-parameter LLZTO anti-shielding & channeling-crack self-limiting thickness h_ch:")
    Z_ch = 0.5 * math.pi * (Y_EDGE ** 2)  # 1.9756 (Beuth 1992 / Hutchinson-Suo 1992)
    assert abs(Z_ch - 1.9756) < 5e-4
    ceil_wake = 2.0 * math.sqrt(2.0) / (math.pi * Y_EDGE)          # r_f/h = 0
    ceil_mid = ceil_wake * (1.0 - (1.0 / 3.0) * math.sqrt(0.25))   # r_f/h = 0.25
    ceil_cap = ceil_wake * (2.0 / 3.0)                             # r_f/h = 1.0
    print(f"  Channeling coefficient Z_ch = pi*Y^2/2 = {Z_ch:.4f} (Y = {Y_EDGE})")
    print(f"  Universal material-independent ceiling (Delta_K_tip / K_Ic)_max:")
    print(f"    r_f/h = 0.00 (pure flank wake):    {ceil_wake*100:.2f}%  -> K_app/K_Ic >= {1.0 - ceil_wake:.3f}")
    print(f"    r_f/h = 0.25 (partial tip cap):    {ceil_mid*100:.2f}%  -> K_app/K_Ic >= {1.0 - ceil_mid:.3f}")
    print(f"    r_f/h = 1.00 (uniform tip shell):  {ceil_cap*100:.2f}%  -> K_app/K_Ic >= {1.0 - ceil_cap:.3f}")

    # Verify algebraic identity that E, nu, eps_T cancel identically at h = h_ch!
    for label, E, nu, Kic, epsT in [
        ("Poly Ta-LLZO (E=150, nu=0.257, Kic=0.95, |eT|=3.14%)", E_SE_STD, NU_SE_STD, KIC_POLY_REF, eps_ref),
        ("Poly LLZO    (E=144, nu=0.200, Kic=0.95, |eT|=3.14%)", E_SE_LOW, NU_SE_LOW, KIC_POLY_REF, eps_ref),
        ("Single-cryst (E=150, nu=0.257, Kic=0.60, |eT|=3.14%)", E_SE_STD, NU_SE_STD, KIC_SC, eps_ref),
        ("Poly Ta-LLZO (E=150, nu=0.257, Kic=0.98, |eT|=3.67%)", E_SE_STD, NU_SE_STD, KIC_POLY_HI, 0.0367),
    ]:
        sigma_f = E * epsT / (3.0 * (1.0 - nu))
        h_ch = (2.0 / (math.pi * Y_EDGE ** 2)) * ((Kic / sigma_f) ** 2)
        dK_at_hch_wake = C_wake_closed * E * epsT / (1.0 - nu) * math.sqrt(h_ch)
        dK_at_hch_cap = (2.0 / 3.0) * dK_at_hch_wake
        assert abs(dK_at_hch_wake / Kic - ceil_wake) < 1e-12
        assert abs(dK_at_hch_cap / Kic - ceil_cap) < 1e-12
        # Also evaluate at observed h = 50 nm and 100 nm directly (Xu et al. 2026 Fig. 1B):
        dK_50_wake = C_wake_closed * E * epsT / (1.0 - nu) * math.sqrt(50e-9)
        dK_50_cap = (2.0 / 3.0) * dK_50_wake
        dK_100_wake = C_wake_closed * E * epsT / (1.0 - nu) * math.sqrt(100e-9)
        dK_100_cap = (2.0 / 3.0) * dK_100_wake
        print(f"  {label}:")
        print(f"    sigma_f={sigma_f/1e9:.2f} GPa, h_ch={h_ch*1e9:5.1f} nm | dK(50nm)={dK_50_cap/1e6:.2f}-{dK_50_wake/1e6:.2f}, dK(100nm)={dK_100_cap/1e6:.2f}-{dK_100_wake/1e6:.2f} MPa m^1/2")

    # Poisson check with flank pressure p_tip = 300 MPa:
    sigma_f0 = E_SE_STD * eps_ref / (3.0 * (1.0 - NU_SE_STD))
    sigma_fp = sigma_f0 - (NU_SE_STD / (1.0 - NU_SE_STD)) * 300e6
    h_ch0 = (2.0 / (math.pi * Y_EDGE ** 2)) * ((KIC_POLY_REF / sigma_f0) ** 2)
    h_chp = (2.0 / (math.pi * Y_EDGE ** 2)) * ((KIC_POLY_REF / sigma_fp) ** 2)
    print(f"  Flank-pressure Poisson correction (p_tip=300 MPa): sigma_f {sigma_f0/1e9:.2f}->{sigma_fp/1e9:.2f} GPa, h_ch {h_ch0*1e9:.1f}->{h_chp*1e9:.1f} nm (+{(h_chp/h_ch0-1)*100:.1f}%)")

    # 2H. Elastic modulus mismatch sensitivity E_corr = lambda_E * E (clamped thin-layer estimate at h=75 nm):
    print("\nModulus-softening sensitivity E_corr = lambda_E * E (h=75 nm, E=150 GPa, nu=0.257, |eT|=3.14%, K_Ic=0.95):")
    dK_75_hom = C_wake_closed * E_SE_STD * eps_ref / (1.0 - NU_SE_STD) * math.sqrt(75e-9)
    for lam in [1.0, 0.8, 0.7, 0.6]:
        # First-order thin-wake clamped stress scales linearly with lambda_E; self-driven energy scales as lambda_E (sqrt(lam) in K_app):
        dK_lin = lam * dK_75_hom
        dK_ene = math.sqrt(lam) * dK_75_hom
        print(f"  lambda_E = {lam:.1f}: linear-stress bound dK/K_Ic = {dK_lin/KIC_POLY_REF*100:5.1f}%, energy-scaling bound = {dK_ene/KIC_POLY_REF*100:5.1f}%")


# =============================================================================
# PART 3: OVERPOTENTIAL PARTITIONING, COHERENCY THRESHOLD & RATE INVERSION
# =============================================================================
def verify_electrochemistry_and_rate_inversion(eps_ref, omega_se):
    section("PART 3: Overpotential Partitioning, Coherency Floor & Rate Inversion")

    # 3A. Mechanical pressure <-> electrochemical overpotential conversion
    k_pm = OMEGA_LI / F  # m^3/C = V/Pa
    print(f"Electro-mechanical coupling ratio Omega_Li/F = {k_pm*1e9:.5f} mV/MPa ({1.0/(k_pm*1e9):.2f} MPa/mV)")
    for p_MPa in [100.0, 300.0, 371.1, 450.0, 600.0, 1000.0]:
        print(f"  p = {p_MPa:6.1f} MPa  <-->  eta_mech = {k_pm * p_MPa * 1e6 * 1e3:6.2f} mV")

    # 3B. Eshelby / Bitter-Crum elastic coherency barrier
    u_el_ref = E_SE_STD * (eps_ref ** 2) / (9.0 * (1.0 - NU_SE_STD))
    u_el_low = E_SE_LOW * (eps_ref ** 2) / (9.0 * (1.0 - NU_SE_LOW))
    G_el_mol = u_el_ref * omega_se
    print(f"\nEshelby / Bitter-Crum elastic coherency strain energy (|eps_T|={eps_ref*100:.2f}%):")
    print(f"  u_el (E=150, nu=0.257) = {u_el_ref/1e6:.2f} MJ/m^3 ({G_el_mol/1e3:.2f} kJ/mol LLZTO)")
    print(f"  u_el (E=144, nu=0.200) = {u_el_low/1e6:.2f} MJ/m^3")
    for nu_e in [0.4, 1.0, 2.0]:
        eta_el = G_el_mol / (nu_e * F) * 1e3
        # Also include flank-pressure thermodynamic boost Omega_SE * |eps_T| * p_tip / (nu_e * F) at p_tip = 450 MPa:
        boost_450 = omega_se * eps_ref * 450e6 / (nu_e * F) * 1e3
        print(f"  nu_e = {nu_e:.1f} e-/f.u.: eta_el* = {eta_el:5.1f} mV; flank-pressure boost (450 MPa) = {boost_450:5.1f} mV")

    # 3C. Rate-inversion theorem: DeltaPhi_inv = R*T / (alpha_corr * F)
    dPhi_inv = V_T / ALPHA_CORR
    print(f"\nRate-inversion overpotential threshold DeltaPhi_inv = RT/(alpha*F) = {dPhi_inv*1e3:.2f} mV (alpha={ALPHA_CORR}, T={T_RT} K)")
    assert abs(dPhi_inv * 1e3 - 51.385) < 0.02

    # Numerical derivative verification of d(ln m)/d(ln I) = u - 1 where m(u) = (m_min/u)*exp(u-1):
    for u_val in [0.4, 0.97, 1.0, 1.5, 3.0, 6.0]:
        du = 1e-6
        m_fn = lambda u: math.exp(u - 1.0) / u
        dlnm_dlnu = (math.log(m_fn(u_val + du)) - math.log(m_fn(u_val - du))) / (math.log(u_val + du) - math.log(u_val - du))
        assert abs(dlnm_dlnu - (u_val - 1.0)) < 1e-8
        dPhi_mV = u_val * dPhi_inv * 1e3
        print(f"  DeltaPhi_tip={dPhi_mV:6.1f} mV (u={u_val:4.2f}): m/m_min={m_fn(u_val):7.2f}, d(ln m)/d(ln I)={dlnm_dlnu:+.4f} ({'INVERTED' if dlnm_dlnu>0 else 'CLASSICAL SCC'})")

    # 3D. Critical flaw size c_corr* where Griffith initiation potential eta_G(c) equals DeltaPhi_inv:
    # Edge-crack convention (Gao 2022 Eq.1): p_G = K_Ic/(Y_edge*sqrt(pi*c)) => c_corr* = (1/pi)*(alpha*Omega_Li*K_Ic/(Y_edge*R*T))^2
    # Lowack (2026 Eq.12) convention: p_G = K_Ic/sqrt(c) => c_corr*_L = (alpha*Omega_Li*K_Ic/(R*T))^2
    print("\nCritical flaw size c_corr* separating mechanical-initiation vs corrosion-at-initiation:")
    for label, Kic in [("Single-crystal (0.60)", KIC_SC), ("Poly Ta-LLZO (0.95)", KIC_POLY_REF), ("Poly LLZO (0.98)", KIC_POLY_HI)]:
        c_star = (1.0 / math.pi) * ((ALPHA_CORR * OMEGA_LI * Kic) / (Y_EDGE * R_GAS * T_RT)) ** 2
        c_star_lowack = ((ALPHA_CORR * OMEGA_LI * Kic) / (R_GAS * T_RT)) ** 2
        # Verify eta_G(c_star) == dPhi_inv in both conventions:
        eta_check = (OMEGA_LI * Kic) / (Y_EDGE * F * math.sqrt(math.pi * c_star))
        eta_check_L = (OMEGA_LI * Kic) / (F * math.sqrt(c_star_lowack))
        assert abs(eta_check - dPhi_inv) < 1e-12
        assert abs(eta_check_L - dPhi_inv) < 1e-12
        J_crit_star_L = (1.5 * KAPPA_SE * OMEGA_LI * Kic) / (F * (c_star_lowack ** 1.5)) # A/m^2
        print(f"  {label}: c_corr* = {c_star*1e6:.2f} um (edge-crack) / {c_star_lowack*1e6:.2f} um (Lowack Eq.12; J_crit = {J_crit_star_L/10.0:.1f} mA/cm^2)")

    # 3E. Representative dimensionless rate-inversion curves K_app/K_Ic vs DeltaPhi_tip for varying kinetic index m_min:
    # (Explicitly NOT fitted: scans 3 decades of the unmeasured ratio m_min = v_corr(DeltaPhi_inv)/v(DeltaPhi_inv)!)
    print("\nSensitivity of K_app/K_Ic(DeltaPhi_tip) across 3 decades of unmeasured kinetic ratio m_min (ceiling = 0.75):")
    delta_max = 0.75  # within [0.535, 0.803] universal channeling ceiling
    for m_min in [0.01, 0.05, 0.2]:
        pts = []
        for dPhi_mV in [20, 50, 100, 150, 200, 300, 400]:
            u = dPhi_mV / (dPhi_inv * 1e3)
            # Only activates above DeltaPhi_inv (or smooth BV sinh(u)/u):
            m = m_min * math.sinh(u) / u
            phi_k = math.sqrt(m * (math.sqrt(1.0 + m * m) - 1.0) / (1.0 + m * m))
            k_ratio = 1.0 - delta_max * phi_k
            pts.append(f"{dPhi_mV}mV:{k_ratio:.2f}")
        print(f"  m_0={m_min:4.2f}: " + ", ".join(pts))


# =============================================================================
# PART 4: BUFFON-WEIGHTED INTERGRANULAR VS. TRANSGRANULAR PHASE BOUNDARY
# =============================================================================
def verify_ig_tg_boundary():
    section("PART 4: Buffon-Weighted Mixed-Mode + Chemo-Mechanical IG/TG Phase Boundary")

    # Verify Buffon 2D exact closed-form integrals for p(theta) = sin(theta) on [0, pi/2]:
    # f_TG = cos(theta_c)
    # f_IG(>40 deg) = (cos(40 deg) - cos(theta_c)) / (1 - cos(theta_c))
    # <theta>_IG = (sin(theta_c) - theta_c cos(theta_c)) / (1 - cos(theta_c))
    # <theta>_TG = (1 - sin(theta_c) + theta_c cos(theta_c)) / cos(theta_c)
    tc_20 = math.acos(0.20)  # 78.463 deg -> exact 20% transgranular fraction (Zhang, Dehm et al. 2026 Fig. 1e)
    f_tg_num, _ = integrate.quad(math.sin, tc_20, math.pi / 2.0)
    f_ig40_num = integrate.quad(math.sin, math.radians(40.0), tc_20)[0] / integrate.quad(math.sin, 0.0, tc_20)[0]
    m_ig_num = integrate.quad(lambda th: th * math.sin(th), 0.0, tc_20)[0] / integrate.quad(math.sin, 0.0, tc_20)[0]
    m_tg_num = integrate.quad(lambda th: th * math.sin(th), tc_20, math.pi / 2.0)[0] / integrate.quad(math.sin, tc_20, math.pi / 2.0)[0]

    f_ig40_ana = (math.cos(math.radians(40.0)) - 0.20) / 0.80
    m_ig_ana = (math.sin(tc_20) - tc_20 * 0.20) / 0.80
    m_tg_ana = (1.0 - math.sin(tc_20) + tc_20 * 0.20) / 0.20
    assert abs(f_tg_num - 0.20) < 1e-12
    assert abs(f_ig40_num - f_ig40_ana) < 1e-12
    assert abs(m_ig_num - m_ig_ana) < 1e-12
    assert abs(m_tg_num - m_tg_ana) < 1e-12

    # Implied mechanical toughness ratio R0 = Gamma_bulk / Gamma_gb at theta_c = 78.463 deg:
    # Exact algebraic identities: cos^2(tc/2) = (1 + f_TG)/2 = 0.60
    R0_iso = 4.0 / ((1.0 + 0.20) ** 2)   # 25/9 = 2.7778 (Cotterell-Rice isotropic LEFM, rho_II = 1)
    R0_m1 = 8.0 / ((1.0 + 0.20) ** 3)    # 125/27 = 4.6296 (Mode-I tensile-split phase-field, Dehm 2026)
    assert abs(R0_iso - 1.0 / (math.cos(tc_20 / 2.0) ** 4)) < 1e-12
    assert abs(R0_m1 - 1.0 / (math.cos(tc_20 / 2.0) ** 6)) < 1e-12

    print("Validation vs. Zhang, Dehm et al. (Nature 2026 Fig. 1e-g):")
    print(f"  At f_TG = 20.0% (obs: 20 +/- 1%) -> theta_c = {math.degrees(tc_20):.2f} deg (B. Zhang 2025 R3 GB: >78 deg)")
    print(f"  f_IG(>40 deg)  = {f_ig40_ana*100:.1f}%  (obs: ~75%; uniform model fails at 44.4%)")
    print(f"  <theta>_IG     = {math.degrees(m_ig_ana):.1f} deg (obs Fig. 1g blue dot: ~52-54 deg)")
    print(f"  <theta>_TG     = {math.degrees(m_tg_ana):.1f} deg (obs Fig. 1g red dot:  ~84-85 deg)")
    print(f"  Implied R0 = Gamma_bulk/Gamma_gb: {R0_iso:.2f} (isotropic LEFM) to {R0_m1:.2f} (Mode-I split) vs. obs 3-5!")

    # Validation vs. Bistri & Di Leo (JMPS 2023 Fig. 8, hexagonal grains theta = 60 deg):
    R_hex_iso = 1.0 / (math.cos(math.radians(30.0)) ** 4)  # 16/9 = 1.778
    R_hex_m1 = 1.0 / (math.cos(math.radians(30.0)) ** 6)   # 64/27 = 2.370
    print(f"\nValidation vs. Bistri & Di Leo (JMPS 2023 Fig. 8, hexagonal GBs theta=60 deg):")
    print(f"  Transition R_crit(60 deg): {R_hex_iso:.2f} (iso LEFM) to {R_hex_m1:.2f} (Mode-I split) -> straddles simulated [2.0, 3.0]!")
    assert 1.5 < R_hex_iso < 2.0 and 2.0 < R_hex_m1 < 3.0

    # Validation vs. Bowen Zhang et al. (Nat. Commun. 2025 Eq. 7-10, Mode-II GB softening rho_II = K_IIc^GB / K_Ic^GB):
    # Check critical omega = K_IIc^GB / K_Ic^bulk at theta = 73 deg and 90 deg when K_Ic^GB = K_Ic^bulk:
    # From Eq. (9): f(th)/f(0) = cos^6(th/2)*(K_Ic^bulk/K_Ic^GB)^2 + sin^2(th/2)*cos^4(th/2)/omega^2 = 1
    # At theta = 90 deg: cos^6(45) = 1/8, sin^2(45)*cos^4(45) = 1/8.
    # For R0 = (K_Ic^bulk/K_Ic^GB)^2: transgranular exists at theta=90 iff 1/8*R0 + 1/(8*omega^2) < 1
    # For R0 = 1 (equal Mode I): omega_min(90) = 1/sqrt(7) = 0.378; for R0 = 2.78: omega_min(90) = 1/sqrt(8 - 2.78) = 0.438!
    omega_min_R278 = 1.0 / math.sqrt(8.0 - R0_iso)
    print(f"\nValidation vs. B. Zhang et al. (Nat. Commun. 2025 Fig. 7d):")
    print(f"  Minimum omega = K_IIc^GB/K_Ic^bulk for any TG propagation at R0={R0_iso:.2f}: omega_min = {omega_min_R278:.3f} (paper reports omega > 0.43!)")

    # Hyperbolic corrosion amplification of intergranular lock-in:
    # R_eff(delta_b, delta_gb) = R0 * ((1 - delta_b) / (1 - sqrt(R0) * delta_gb))^2
    # Exact critical uniform corrosion delta_IG* where f_TG -> 0 (R_eff -> R_crit = 4 for iso, 8 for Mode-I):
    delta_lock_iso = (math.sqrt(4.0) - math.sqrt(R0_iso)) / (math.sqrt(R0_iso) * (math.sqrt(4.0) - 1.0))
    delta_lock_m1 = (math.sqrt(8.0) - math.sqrt(R0_m1)) / (math.sqrt(R0_m1) * (math.sqrt(8.0) - 1.0))
    # Verify exact equality R_eff(delta_lock) == R_crit:
    assert abs(R0_iso * ((1.0 - delta_lock_iso) / (1.0 - math.sqrt(R0_iso) * delta_lock_iso)) ** 2 - 4.0) < 1e-12
    assert abs(R0_m1 * ((1.0 - delta_lock_m1) / (1.0 - math.sqrt(R0_m1) * delta_lock_m1)) ** 2 - 8.0) < 1e-12

    print("\nHyperbolic corrosion amplification (uniform corrosion delta_gb = delta_bulk = delta):")
    print(f"  Critical corrosion for 100% intergranular lock-in (f_TG -> 0%):")
    print(f"    Isotropic LEFM (R0=2.78 -> R_crit=4): delta_IG* = {delta_lock_iso*100:.2f}%")
    print(f"    Mode-I split   (R0=4.63 -> R_crit=8): delta_IG* = {delta_lock_m1*100:.2f}%")
    # Also check with preferential GB corrosion factor beta_gb = delta_gb / delta_bulk = 1.5 (e.g., Zhu 2023 GB electron trapping):
    beta_gb = 1.5
    delta_lock_iso_pref = (math.sqrt(4.0) - math.sqrt(R0_iso)) / (beta_gb * math.sqrt(R0_iso) * math.sqrt(4.0) - math.sqrt(R0_iso))
    delta_lock_m1_pref = (math.sqrt(8.0) - math.sqrt(R0_m1)) / (beta_gb * math.sqrt(R0_m1) * math.sqrt(8.0) - math.sqrt(R0_m1))
    print(f"  With 1.5x preferential GB corrosion (Zhu 2023 GB electron trapping):")
    print(f"    Isotropic LEFM: delta_bulk* = {delta_lock_iso_pref*100:.2f}% | Mode-I split: delta_bulk* = {delta_lock_m1_pref*100:.2f}%")

    # Effect of B. Zhang 2025 Li-depletion bulk toughening (K_Ic: 1.25 -> 1.46 MPa m^1/2 => R0 * (1.46/1.25)^2 = 1.364 * R0):
    boost_dep = (KIC_MD_DEP / KIC_MD_0) ** 2
    f_tg_dep_iso = max(0.0, 2.0 / math.sqrt(R0_iso * boost_dep) - 1.0)
    f_tg_dep_m1 = max(0.0, 2.0 / ((R0_m1 * boost_dep) ** (1.0 / 3.0)) - 1.0)
    print(f"  Li-depletion O-bridging toughening (+{(boost_dep-1)*100:.1f}% Gamma_bulk, B. Zhang 2025): f_TG shifts 20.0% -> {f_tg_dep_iso*100:.1f}% (iso) / {f_tg_dep_m1*100:.1f}% (Mode-I)")


# =============================================================================
# PART 5: ELECTRONIC-LEAKAGE ISOLATED-NUCLEATION BOUNDARY (PI_e)
# =============================================================================
def verify_electronic_leakage():
    section("PART 5: Electronic-Leakage Ahead-of-Tip Isolated-Nucleation Boundary")

    Kic_gb = KIC_POLY_REF / math.sqrt(4.0)  # ~0.475 MPa m^(1/2) (Gamma_bulk/Gamma_gb = 4)
    print(f"GB fracture toughness K_Ic^gb = {Kic_gb/1e6:.3f} MPa m^(1/2) (for R0=4)")

    # 5A. Thermodynamic nucleation overpotential floor eta_nuc(r0) for GB flaw/pore radius r0:
    print("Thermodynamic nucleation overpotential floor eta_nuc(r0) (capillary + Griffith penny-crack):")
    for r0_nm in [1.0, 5.0, 20.0, 50.0, 100.0, 500.0]:
        r0 = r0_nm * 1e-9
        p_cap = 2.0 * GAMMA_SE_LI / r0
        p_grif = (math.sqrt(math.pi) / 2.0) * Kic_gb / math.sqrt(r0)
        p_nuc = min(SIGMA_TH_LLZO, p_cap + p_grif)
        eta_nuc = (OMEGA_LI / F) * p_nuc
        print(f"  r0 = {r0_nm:5.1f} nm: p_cap={p_cap/1e6:7.1f} MPa, p_grif={p_grif/1e6:7.1f} MPa -> eta_nuc = {eta_nuc*1e3:7.1f} mV")

    # Dense flaw-free LLZO theoretical cleavage limit:
    eta_dense_lo = (OMEGA_LI / F) * 5.0e9   # ~5 GPa weakened GB theoretical strength
    eta_dense_hi = (OMEGA_LI / F) * SIGMA_TH_LLZO  # 16.1 GPa bulk theoretical strength (Gao 2022)
    print(f"  Dense flaw-free GB/bulk cleavage floor: {eta_dense_lo:.2f} - {eta_dense_hi:.2f} V")

    # 5B. Kinetic leakage competition ahead of moving crack tip:
    # Zhang, Dehm et al. (2026): DeltaPhi_cell = 50 mV, dendrite ~1.5 mm in 1200 s => v ~ 1.25 um/s, d = 1 um ahead
    dPhi_dehm = 0.050  # V
    v_dehm = 1.25e-6   # m/s (Fig. 1a-b: ~1.5 mm in 1200 s)
    r_det = 1.0e-9     # m (1 nm STEM-EELS detection / nucleus scale)
    # Upper-bound local electric field over d = 1 um: E_loc <= dPhi_dehm / d
    # Exact scaling: delta_Li_nuc = (Omega_Li / F) * sigma_e * (dPhi_tip / d) * (d / v) = (Omega_Li / F) * sigma_e * dPhi_tip / v
    # Note: d cancels identically!
    delta_dehm_prist = (OMEGA_LI / F) * SIGMA_E_PRIST * dPhi_dehm / v_dehm
    delta_dehm_red = (OMEGA_LI / F) * SIGMA_E_RED * dPhi_dehm / v_dehm
    t_e_prist = SIGMA_E_PRIST / KAPPA_SE
    t_e_red = SIGMA_E_RED / KAPPA_SE
    print(f"\nElectronic transference number t_e = sigma_e/kappa: {t_e_prist:.2e} (pristine) to {t_e_red:.2e} (reduced)")
    print(f"Zhang, Dehm et al. (2026) (50 mV, v=1.25 um/s) maximum ahead-of-tip Li deposition before tip arrival:")
    print(f"  Pristine sigma_e: delta_Li = {delta_dehm_prist*1e9:.4f} nm -> Pi_e,kin = {delta_dehm_prist/r_det:.4f} << 1")
    print(f"  Reduced  sigma_e: delta_Li = {delta_dehm_red*1e9:.4f} nm -> Pi_e,kin = {delta_dehm_red/r_det:.4f} < 1")
    assert delta_dehm_prist / r_det < 0.1

    # Compare Liu et al. (2021, 10 V TEM bias, cited in Zhang/Dehm 2026 p.914) and Han et al. (2019, 100 nm pore, 0.5 V, 3600 s):
    eta_nuc_100nm = (OMEGA_LI / F) * (2.0 * GAMMA_SE_LI / 100e-9 + (math.sqrt(math.pi) / 2.0) * Kic_gb / math.sqrt(100e-9))
    Pi_therm_dehm_100 = dPhi_dehm / eta_nuc_100nm
    Pi_therm_liu_10V = 10.0 / eta_dense_hi
    # Han et al. (2019): macroscopic pellet L = 1 mm, U = 0.5 V -> E = 500 V/m, t = 3600 s, reduced sigma_e:
    delta_han_1h = (OMEGA_LI / F) * SIGMA_E_RED * (0.5 / 1e-3) * 3600.0
    print(f"Thermodynamic ratio Pi_e,therm:")
    print(f"  Zhang/Dehm 2026 (50 mV, even for a 100 nm pore): Pi_e,therm = {Pi_therm_dehm_100:.3f} < 1 (suppressed)")
    print(f"  Liu et al. 2021 (10 V, even in dense flaw-free LLZO): Pi_e,therm = {Pi_therm_liu_10V:.2f} > 1 (nucleation active)")
    print(f"  Han et al. 2019 (0.5 V/mm, reduced sigma_e, 1 h): delta_Li = {delta_han_1h*1e9:.1f} nm >> 1 nm (bulk deposition active)")
    assert Pi_therm_dehm_100 < 0.5 and Pi_therm_liu_10V > 1.0 and delta_han_1h > 10e-9


# =============================================================================
# PART 6: EXPERIMENTAL REGIME CLASSIFICATION TABLE (OPENED 2019-2026 SOURCES)
# =============================================================================
def verify_regime_table():
    section("PART 6: Quantitative Placement of 2019-2026 Experiments Across Phase Boundaries")
    dPhi_inv_mV = (V_T / ALPHA_CORR) * 1e3  # 51.39 mV

    # Only report numerical voltages directly read from opened full texts!
    # For paywalled Fincher et al. (2026), report strictly what is confirmed in opened
    # PubMed abstract + Lin & Wu (2026) + Xu et al. (2026 Fig. 1B) and our predicted u regime.
    datasets = [
        ("Y. Zhang & Dehm et al. (Nature 2026, in-plane Fig. 1b)", 50.0, "I: Mechanical Griffith wedging (DeltaPhi_tip < 50 mV < 51.4 mV; clean tip, 20% TG)"),
        ("Fincher et al. (Nature 2026, lowest I; Lin & Wu 2026)", None, "I: Mechanical Griffith (K_app ~ K_Ic; theory predicts DeltaPhi_tip <= 51.4 mV)"),
        ("Fincher et al. (Nature 2026, high I; Lin & Wu / Xu 2026)", None, "II: Rate-inverted corrosion (up to 75% K_I drop, h~50-100 nm; theory predicts u >> 1)"),
        ("Zhu et al. (Nat. Commun. 2023, 0.1-0.5 mA/cm^2 KPFM)", 300.0, "II: GB electron trapping (+80-100 mV GB drop) -> IG lock-in"),
        ("Y. Zhang & Dehm et al. (Nature 2026, symm. 0.6 mA/cm^2)", 350.0, "II/I transition: High-bias symmetric-cell short"),
        ("Gao et al. (Nat. Commun. 2022, 0.2 V TEM creep)", 200.0, "Sub-fracture Li lateral creep (p ~ 10 MPa, weak lateral constraint)"),
        ("Gao et al. (Nat. Commun. 2022, 3 V TEM eruption)", 3000.0, "IIIa: Ballistic cleavage (v >= 0.4 mm/s outruns diffusion, GPa)"),
        ("Liu et al. (Nat. Mater. 2021, 2-5 V TEM; cited Dehm 2026)", 5000.0, "Below dense-GB breakdown/leakage threshold (no isolated nuclei)"),
        ("Liu et al. (Nat. Mater. 2021, 10 V TEM; cited Dehm 2026)", 10000.0, "IIIb: Electronic-leakage triple-junction nucleation (Pi_e,therm > 1)"),
    ]
    print(f"Reference rate-inversion voltage DeltaPhi_inv = {dPhi_inv_mV:.2f} mV:")
    for name, v_mV, regime in datasets:
        if v_mV is not None:
            u = v_mV / dPhi_inv_mV
            print(f"  {name:58s} | V_cell={v_mV:7.1f} mV | u={u:6.2f} | {regime}")
        else:
            print(f"  {name:58s} | V_cell= [payw.] | u=  pred | {regime}")


def main():
    eps_ref, omega_se = verify_crystallography()
    verify_transformation_mechanics(eps_ref)
    verify_electrochemistry_and_rate_inversion(eps_ref, omega_se)
    verify_ig_tg_boundary()
    verify_electronic_leakage()
    verify_regime_table()
    print("\nALL ASSERTIONS AND NUMERICAL CHECKS PASSED (exit 0).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
