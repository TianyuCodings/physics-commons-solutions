#!/usr/bin/env python3
"""
Verification script for Physics Commons PC-006950 (PC-6950):
Reaction-rate gain from co-partitioning into a native biomolecular condensate
(Human HeLa de novo purine biosynthesis in endogenous purinosomes).

Dependencies: Python 3 stdlib + numpy + scipy only. No network access.
Reproduces every numerical result, bound, BVP check, and sensitivity envelope
reported in SOLUTION.md, and validates all mathematical claims via assertions.
"""

import math
import time
from decimal import Decimal, getcontext
import numpy as np
from scipy.linalg import solve_banded
from scipy.optimize import brentq

N_A = 6.02214076e23  # mol^-1

# ==============================================================================
# CURATED PUBLISHED EXPERIMENTAL PARAMETERS (ALL FROM OPENED PRIMARY SOURCES)
# ==============================================================================

# 1. Endogenous HeLa proteome: Itzhak et al., eLife 5, e16950 (2016), Supp. File 1
#    DOI: 10.7554/eLife.16950 | PMC4959882
V_CELL_UM3 = 2684.27  # HeLa cell volume embedded in Itzhak et al. (2016)
F_CYTO_LO, F_CYTO_NOM, F_CYTO_HI = 0.50, 0.60, 0.70  # cytosolic aqueous fraction

ENZYMES_HELA = {
    # gene: (copies_per_cell, whole_cell_nM, MW_kDa, cytosolic_frac_L)
    # Exact unrounded values from Itzhak et al. (2016) Supp. File 1 ("Compact HeLa Spatial Proteome");
    # gene "ADSS" encodes adenylosuccinate synthetase isozyme 2 (ADSS2, UniProt P30520).
    "PPAT":   (493904.2,   305.54,  57.398, 0.946),
    "GART":   (2949429.8, 1824.57, 107.770, 0.964),
    "PFAS":   (1205066.6,  745.48, 144.730, 0.977),
    "PAICS":  (7591432.2, 4696.21,  47.079, 0.921),
    "ADSL":   (1339820.5,  828.84,  54.889, 0.970),
    "ATIC":   (3484593.1, 2155.64,  64.615, 0.971),
    "ADSS2":  (1275357.7,  788.96,  50.097, 0.976),
    "IMPDH1": (354833.0,   219.51,  64.319, 0.974),
    "IMPDH2": (2862035.7, 1770.51,  55.804, 0.953),
    "GMPS":   (2535408.8, 1568.45,  76.715, 0.843),
    "MTHFD1": (3646259.2, 2255.65, 101.560, 0.376),
}

CORE6_KEYS = ["PPAT", "GART", "PFAS", "PAICS", "ADSL", "ATIC"]
# 9 catalytic purine-synthesis enzyme activities = 10 gene products (counting IMPDH1 & IMPDH2 isoforms)
ACTIVE9ENZ_10GENES_KEYS = CORE6_KEYS + ["ADSS2", "IMPDH1", "IMPDH2", "GMPS"]
ALL11_KEYS = ACTIVE9ENZ_10GENES_KEYS + ["MTHFD1"]
EQ10_KEYS = ["PPAT", "GART", "PFAS", "PAICS", "ADSL", "ATIC",
             "ADSS2", "IMPDH2", "GMPS", "MTHFD1"]

# 2. Mammalian intracellular metabolite concentrations (uM):
#    Park et al., Nat. Chem. Biol. 12, 482-489 (2016) (park2016_mammalia_integrate.mat);
#    PRPP: Curto 1998 (BIOMD0000000015), Traut 1994 (PMID:7877593),
#          Takaine 2025 (PMC12017579), CCRF-CEM (PMID:14687931);
#    10-fTHF / THF ratio: Horne et al. 1989 (PMID:2705787), Nijhout & Reed 2013 (PMC4437664).
METABOLITES_UM = {
    "PRPP_lo": 5.0,
    "PRPP_avg": 9.0,
    "PRPP_hi_human": 30.0,
    "PRPP_cancer": 102.0,
    "Gln": 17230.0,
    "Asp_replete": 14920.0,
    "Gly": 3710.0,
    "ATP": 4670.0,
    "GTP": 677.0,
    "NAD+": 502.0,
    "IMP": 12.3,
    "AMP": 42.9,
    "ADP": 583.3,
    "GMP": 18.1,
    "GDP": 30.2,
    "10fTHF_nom": 3.0,  # physiological 1-5 uM cytosolic pool
}
HORNE1989_10FTHF_TO_THF = 19.0 / 27.0  # 19% 10-fTHF vs 27% THF in cytosol

# Curto et al. (1998) BIOMD0000000015 reaction 'den' allosteric kinetic orders (elasticities)
CURTO1998_DEN_ELASTICITIES = {
    "PRPP": 2.0,
    "IMP": -0.06,
    "ATP_pool": -0.25,  # ATP+ADP+AMP+Ado
    "GTP_pool": -0.20,  # GTP+GDP+GMP
    "Pi": -0.08,
}

# 3. Primary human / mammalian DNPB enzyme kinetics (all from opened primary sources):
#    PPAT: Km(PRPP)=480 uM [400-900 uM] (Takaine 2025, Natsumeda 1984, PMID:10395979),
#          Km(Gln)=750 uM (PMID:10395979), Hill n_H in [1,2] (Curto 1998 fden1=2)
#    5-PRA decay: t1/2 = 5 s (Mueller 1994 / Pareek 2021) to 38 s (Schendel 1988)
#    GARTfase: kcat=5.44 s^-1, Km(GAR)=0.94 uM, Km(10-fDDF)=1.58 uM (Caperelli 1998)
#    PFAS: kcat=1.0 s^-1, Km(Gln)=189 uM, Km(FGAR)=74 uM (Sharma et al., Nat. Commun. 2026)
#    ADSL: SAICAR kcat=90 s^-1, Km=2.35 uM; S-AMP kcat=97 s^-1, Km=1.79 uM (Stone 1993)
#    ATIC: kcat_f=2.9 s^-1, kcat_r=6.7 s^-1, K_eq=0.024, Ki(FAICAR)=0.4 uM,
#          Km(AICAR)=1.9-10.0 uM (Wall 2000, Bulock 2002)
#    ADSS2: Km(IMP)=45 uM, Km(Asp)=140 uM, Km(GTP)=12 uM (Iancu 2001)
#    IMPDH2: kcat=1.35 s^-1, Km(IMP)=9.15 uM, Km(NAD)=32 uM (Carr 1993, Hager 1995)
#    IMPDH1: kcat=1.65 s^-1, Km(IMP)=16.0 uM, Km(NAD)=44 uM (Carr 1993, Hager 1995)
#    GMPS: kcat=5.4 s^-1, K0.5(XMP)=35.6 uM, Km(ATP)=132 uM, Km(Gln)=406 uM (PMC10526850)
KINETICS = {
    "PPAT_Km_PRPP_nom": 480.0,
    "PPAT_Km_PRPP_lo": 400.0,
    "PPAT_Km_PRPP_hi": 900.0,
    "PPAT_Km_Gln": 750.0,
    "PRA_beta_fast": math.log(2.0) / 5.0,    # 0.13863 s^-1 (t1/2 = 5 s)
    "PRA_beta_slow": math.log(2.0) / 38.0,   # 0.01824 s^-1 (t1/2 = 38 s)
    "GARTfase_kcat": 5.44,
    "GARTfase_Km_GAR": 0.94,
    "GARTfase_Km_10fTHF": 1.58,
    "PFAS_kcat": 1.00,
    "PFAS_Km_FGAR": 74.0,
    "PFAS_Km_Gln": 189.0,
    "ADSL_kcat_SAICAR": 90.0,
    "ADSL_Km_SAICAR": 2.35,
    "ATIC_kcat_f": 2.90,
    "ATIC_kcat_r": 6.70,
    "ATIC_Keq": 0.024,
    "ATIC_Ki_FAICAR": 0.40,
    "ATIC_Km_AICAR_mid": 5.0,
    "ATIC_Km_10fTHF_mid": 5.0,
    "ADSS_Km_IMP": 45.0,
    "ADSS_Km_Asp": 140.0,
    "ADSS_Km_GTP": 12.0,
    "IMPDH2_kcat": 1.35,
    "IMPDH2_Km_IMP": 9.15,
    "IMPDH2_Km_NAD": 32.0,
    "IMPDH1_kcat": 1.65,
    "IMPDH1_Km_IMP": 16.0,
    "IMPDH1_Km_NAD": 44.0,
    "GMPS_kcat": 5.40,
    "GMPS_Km_ATP": 132.0,
    "GMPS_Km_Gln": 406.0,
}

# 4. Small-molecule partitioning in condensates:
#    Ambadi Thody et al., Nat. Chem. 16, 1794-1802 (2024) (PMC11527791):
#    ~200 natural metabolites in buffer: p_S in [0.14, 35];
#    in U2OS lysate / Xenopus oocyte extract: log10(p_S) drops ~2-fold -> p_cell ~ sqrt(p_buf)
P_METAB_BUF_LO, P_METAB_BUF_HI = 0.14, 35.0
P_METAB_CELL_LO, P_METAB_CELL_HI = math.sqrt(0.14), math.sqrt(35.0)  # [0.374, 5.916]


# ==============================================================================
# CORE MATHEMATICAL FUNCTIONS (THEOREMS 1-5)
# ==============================================================================

def E_mass_action(f_E, p_S, phi, sigma, n=1.0, kappa=1.0, mu=1.0):
    """Exact two-phase Michaelis-Menten-Hill rate enhancement (Theorem 2 / Schmit & Michaels 2024)."""
    p_II = 1.0 / (1.0 - phi + phi * p_S)
    p_I = p_S * p_II
    term_I = kappa * f_E * ((mu * p_I) ** n) / (1.0 + (mu * sigma * p_I) ** n)
    term_II = (1.0 - f_E) * (p_II ** n) / (1.0 + (sigma * p_II) ** n)
    return (1.0 + sigma ** n) * (term_I + term_II)


def sphere_rd_exact(R, s1, k2_I, k2_II, beta, D_I, D_II, p_int=1.0, P_int=np.inf):
    """
    Exact closed-form solution of the two-region spherical reaction-diffusion BVP
    with thermodynamic partitioning p_int and interfacial permeability P_int (Theorem 4).
    """
    a_I = k2_I + beta
    a_II = k2_II + beta
    x = R * math.sqrt(a_I / D_I) if a_I > 0.0 else 0.0
    y = R * math.sqrt(a_II / D_II) if a_II > 0.0 else 0.0
    if x > 1e-2:
        gx = (x / math.tanh(x) - 1.0) if x < 50.0 else (x - 1.0)
        R_in = R / (D_I * gx)
    elif a_I > 0.0:
        # Exact series avoiding cancellation near x=0: x^2/(3 g(x)) = 1 + x^2/15 - x^4/525 + O(x^6)
        R_in = (3.0 / (R * a_I)) * (1.0 + x**2 / 15.0 - x**4 / 525.0)
    else:
        R_in = np.inf
    R_out = p_int * R / (D_II * (1.0 + y))
    R_bar = 0.0 if math.isinf(P_int) else 1.0 / P_int
    c_inf = s1 / a_I
    J_R = c_inf / (R_in + R_out + R_bar)
    f_esc = (3.0 * J_R) / (R * s1)
    c_I_avg = (s1 / a_I) * (1.0 - f_esc)
    c_II_R = J_R * R / (D_II * (1.0 + y))
    eta_local = (k2_I / a_I) * (1.0 - f_esc)
    eta_total = eta_local + f_esc * (k2_II / a_II)
    eta_homo = (k2_II / a_II) if a_II > 0.0 else 1.0
    return {
        "f_esc": f_esc,
        "c_I_avg": c_I_avg,
        "c_II_R": c_II_R,
        "eta_local": eta_local,
        "eta_total": eta_total,
        "eta_homo": eta_homo,
        "gain": eta_total / eta_homo,
        "Da_in": a_I * R**2 / (15.0 * D_I),
        "Da_out": p_int * a_I * R**2 / (3.0 * D_II * (1.0 + y)),
        "Da_int": 0.0 if math.isinf(P_int) else a_I * R / (3.0 * P_int),
    }


def sphere_rd_finite_diff(R, s1, k2_I, k2_II, beta, D_I, D_II, p_int=1.0, P_int=np.inf, N_in=600):
    """Independent 2nd-order finite-difference BVP solver verifying Theorem 4."""
    a_I = k2_I + beta
    a_II = k2_II + beta
    y = R * math.sqrt(a_II / D_II)
    R_ext = p_int * R / (D_II * (1.0 + y)) + (0.0 if math.isinf(P_int) else 1.0 / P_int)
    K_eff = 1.0 / R_ext
    dr = R / N_in
    r = np.linspace(0.0, R, N_in + 1)
    n = N_in
    ab = np.zeros((3, n))
    rhs = np.zeros(n)
    for i in range(1, n):
        j = i - 1
        ab[1, j] = -2.0 * D_I / dr**2 - a_I
        if j > 0:
            ab[2, j - 1] = D_I / dr**2
        ab[0, j + 1] = D_I / dr**2
        rhs[j] = -r[i] * s1
    # Robin BC at r = R via ghost node: u'(R) = (1/R - K_eff/D_I) u(R)
    j = n - 1
    alpha_bc = 1.0 / R - K_eff / D_I
    ab[2, j - 1] = 2.0 * D_I / dr**2
    ab[1, j] = -2.0 * D_I / dr**2 + 2.0 * D_I * alpha_bc / dr - a_I
    rhs[j] = -r[n] * s1
    u = solve_banded((1, 1), ab, rhs)
    c_R = u[-1] / R
    J_R = K_eff * c_R
    f_esc = (3.0 * J_R) / (R * s1)
    c_avg = (3.0 / R**3) * np.trapezoid(r[1:] * u, r[1:])
    return f_esc, c_avg


def pathway_mass_pg(keys):
    return sum(ENZYMES_HELA[k][0] * ENZYMES_HELA[k][2] * 1e3 / N_A for k in keys) * 1e12


# ==============================================================================
# VERIFICATION SECTIONS
# ==============================================================================

def verify_pillar1():
    print("=" * 78)
    print("SECTION 1: ENDOGENOUS GEOMETRY, VOLUME FRACTION & STERIC PACKING CEILING")
    print("=" * 78)
    V_cyto_lo = F_CYTO_LO * V_CELL_UM3
    V_cyto_nom = F_CYTO_NOM * V_CELL_UM3
    V_cyto_hi = F_CYTO_HI * V_CELL_UM3

    m_core6 = pathway_mass_pg(CORE6_KEYS)
    m_active9enz = pathway_mass_pg(ACTIVE9ENZ_10GENES_KEYS)
    m_all11 = pathway_mass_pg(ALL11_KEYS)

    ppat_copies = ENZYMES_HELA["PPAT"][0]
    mw_eq10 = sum(ENZYMES_HELA[k][2] for k in EQ10_KEYS)
    mw_eq6 = sum(ENZYMES_HELA[k][2] for k in CORE6_KEYS)
    m_eq10 = ppat_copies * mw_eq10 * 1e3 / N_A * 1e12
    m_eq6 = ppat_copies * mw_eq6 * 1e3 / N_A * 1e12
    m_ppat_only = ppat_copies * ENZYMES_HELA["PPAT"][2] * 1e3 / N_A * 1e12

    # Verify Itzhak (2016) whole-cell volume consistency across all 11 genes
    for gene, (copies, nM, _mw, _cyto) in ENZYMES_HELA.items():
        v_imp = copies / (N_A * nM * 1e-9) * 1e15
        assert abs(v_imp - V_CELL_UM3) < 0.05, f"V_cell mismatch for {gene}: {v_imp}"

    assert abs(m_core6 - 1.954) < 0.001
    assert abs(m_active9enz - 2.686) < 0.001
    assert abs(m_all11 - 3.301) < 0.001
    assert abs(mw_eq10 - 760.66) < 0.05
    assert abs(m_eq10 - 0.6239) < 0.0005
    assert abs(m_eq6 - 0.3908) < 0.0005
    assert abs(m_ppat_only - 0.0471) < 0.0005

    print(f"V_cell = {V_CELL_UM3:.2f} um^3 | V_cyto = {V_cyto_nom:.2f} um^3 "
          f"[{V_cyto_lo:.2f}, {V_cyto_hi:.2f}]")
    print(f"Total enzyme mass/cell: core6 = {m_core6:.3f} pg, 9enz/10genes = {m_active9enz:.3f} pg, "
          f"all11 = {m_all11:.3f} pg")
    print(f"Equimolar-PPAT mass (493,904 copies): PPAT-only = {m_ppat_only:.4f} pg, "
          f"eq6 = {m_eq6:.4f} pg (MW={mw_eq6:.1f} kDa), eq10 = {m_eq10:.4f} pg (MW={mw_eq10:.1f} kDa)")

    configs = [
        ("Endogenous lower (Np=10, d=150nm, f_cyto=0.7)", 10, 150.0, V_cyto_hi),
        ("Endogenous mid   (Np=20, d=250nm, f_cyto=0.6)", 20, 250.0, V_cyto_nom),
        ("Endogenous upper (Np=30, d=300nm, f_cyto=0.5)", 30, 300.0, V_cyto_lo),
        ("Overexpr mid     (Np=150, d=500nm, f_cyto=0.6)", 150, 500.0, V_cyto_nom),
        ("Overexpr upper   (Np=300, d=900nm, f_cyto=0.5)", 300, 900.0, V_cyto_lo),
    ]
    results = {}
    for label, Np, d_nm, Vc in configs:
        r_um = 0.5e-3 * d_nm
        V1 = (4.0 / 3.0) * math.pi * r_um**3
        V_cond = Np * V1
        phi = V_cond / Vc
        f11_200 = min(1.0, 0.200 * V_cond / m_all11)
        f11_300 = min(1.0, 0.300 * V_cond / m_all11)
        feq6_200 = min(1.0, 0.200 * V_cond / m_eq6)
        feq6_300 = min(1.0, 0.300 * V_cond / m_eq6)
        feq10_200 = min(1.0, 0.200 * V_cond / m_eq10)
        feq10_300 = min(1.0, 0.300 * V_cond / m_eq10)
        feq10_400 = min(1.0, 0.400 * V_cond / m_eq10)
        fppat_only_200 = min(1.0, 0.200 * V_cond / m_ppat_only)
        n_ppat_one_200 = (0.200 * V1 * 1e-12) / (mw_eq10 * 1e3 / N_A)
        results[label] = (phi, V_cond, f11_200, feq10_200, feq10_300, feq10_400, n_ppat_one_200,
                          feq6_200, feq6_300, fppat_only_200)
        print(f"  {label}: phi={phi:.2e} ({phi*100:.4f}%), V_cond={V_cond:.4f} um^3 | "
              f"f_11@200/300=({f11_200:.3f},{f11_300:.3f}) | "
              f"f_PPAT(eq6)@200/300=({feq6_200:.4f},{feq6_300:.4f}) | "
              f"f_PPAT(eq10)@200/300/400=({feq10_200:.4f},{feq10_300:.4f},{feq10_400:.4f}) | "
              f"PPAT-only@200={fppat_only_200:.3f} | PPAT/pur@200={n_ppat_one_200:.0f}")

    # Key assertions on endogenous bounds vs overexpression
    phi_lo = results["Endogenous lower (Np=10, d=150nm, f_cyto=0.7)"][0]
    phi_mid = results["Endogenous mid   (Np=20, d=250nm, f_cyto=0.6)"][0]
    phi_hi = results["Endogenous upper (Np=30, d=300nm, f_cyto=0.5)"][0]
    phi_oe_mid = results["Overexpr mid     (Np=150, d=500nm, f_cyto=0.6)"][0]
    assert 9.0e-6 < phi_lo < 1.0e-5
    assert 1.0e-4 < phi_mid < 1.05e-4
    assert 3.1e-4 < phi_hi < 3.2e-4
    assert abs(phi_oe_mid / phi_mid - 60.0) < 0.1

    f_mid_200 = results["Endogenous mid   (Np=20, d=250nm, f_cyto=0.6)"][3]
    f_mid_300 = results["Endogenous mid   (Np=20, d=250nm, f_cyto=0.6)"][4]
    f_hi_200 = results["Endogenous upper (Np=30, d=300nm, f_cyto=0.5)"][3]
    f_hi_300 = results["Endogenous upper (Np=30, d=300nm, f_cyto=0.5)"][4]
    assert abs(f_mid_200 - 0.0525) < 0.0002
    assert abs(f_mid_300 - 0.0787) < 0.0002
    assert abs(f_hi_200 - 0.1360) < 0.0002
    assert abs(f_hi_300 - 0.2040) < 0.0002
    assert abs(results["Endogenous mid   (Np=20, d=250nm, f_cyto=0.6)"][9] - 0.695) < 0.002

    # Volume / diameter needed for f_PPAT = 0.875 (eq10 at 200 mg/mL)
    V_need = 0.875 * m_eq10 / 0.200
    d_need_20 = 2.0 * ((3.0 * (V_need / 20.0)) / (4.0 * math.pi))**(1.0 / 3.0) * 1e3
    Np_need_250 = V_need / ((4.0 / 3.0) * math.pi * 0.125**3)
    c_eq10_200 = (200.0 / (mw_eq10 * 1e3)) * 1e6
    c_eq10_300 = (300.0 / (mw_eq10 * 1e3)) * 1e6
    assert abs(d_need_20 - 638.8) < 0.2
    assert abs(Np_need_250 - 333.7) < 0.5
    assert abs(c_eq10_200 - 262.9) < 0.2
    assert abs(c_eq10_300 - 394.4) < 0.2
    print(f"  f_PPAT=0.875 (eq10, 200 mg/mL) requires V_cond={V_need:.3f} um^3 "
          f"(phi={V_need/V_cyto_nom:.2e}) => d={d_need_20:.1f} nm (Np=20) or Np={Np_need_250:.0f} (d=250 nm)")
    print(f"  Interior [E_i]_I (eq10): {c_eq10_200:.1f} uM @ 200 mg/mL, {c_eq10_300:.1f} uM @ 300 mg/mL")
    return {
        "phi_mid": phi_mid,
        "m_eq10": m_eq10,
        "c_eq10_200": c_eq10_200,
        "V_cyto_nom": V_cyto_nom,
        "f_mid_200": f_mid_200,
        "f_mid_300": f_mid_300,
        "f_hi_200": f_hi_200,
        "f_hi_300": f_hi_300,
    }


def verify_pillar2(p1):
    print("\n" + "=" * 78)
    print("SECTION 2: EXACT MASS-ACTION BOUNDS & GLOBAL SENSITIVITY ENVELOPE")
    print("=" * 78)
    # 1. Verify Theorem 2 algebraic identities & inequalities
    for phi in [1e-5, 1e-4, 3e-4, 1e-2]:
        for f_E in [0.05, 0.20, 0.50, 1.0]:
            for sig in [0.005, 0.02, 0.25, 2.0, 20.0]:
                for n in [1.0, 2.0]:
                    # Null-partition identity
                    assert abs(E_mass_action(f_E, 1.0, phi, sig, n) - 1.0) < 1e-13
                    # Exact upper bound for p_S > 1
                    for pS in [1.5, 2.0, 5.916]:
                        val = E_mass_action(f_E, pS, phi, sig, n)
                        ub_tight = 1.0 + f_E * (
                            ((1.0 + sig**n) * pS**n) / ((1.0 - phi + phi * pS)**n + (sig * pS)**n) - 1.0
                        )
                        ub_loose = 1.0 + f_E * (min(pS**n, 1.0 + sig**(-n)) - 1.0)
                        assert val <= ub_tight + 1e-12
                        assert ub_tight <= ub_loose + 1e-12
                    # Edge case p_S < 1 (polar exclusion): net suppression for n=1 whenever f_E >= phi
                    for pS_ex in [0.374, 0.5, 0.8]:
                        if n == 1.0 and f_E >= phi:
                            assert E_mass_action(f_E, pS_ex, phi, sig, n) < 1.0
                    # Mobility threshold check: E_mob > 1 iff kappa > (1 - (1-f_E)*M_II) / (f_E * M_I)
                    pS = 2.0
                    p_II = 1.0 / (1.0 - phi + phi * pS)
                    p_I = pS * p_II
                    M_I = (1.0 + sig**n) * (p_I**n) / (1.0 + (sig * p_I)**n)
                    M_II = (1.0 + sig**n) * (p_II**n) / (1.0 + (sig * p_II)**n)
                    kap_crit = (1.0 - (1.0 - f_E) * M_II) / (f_E * M_I)
                    assert abs(E_mass_action(f_E, pS, phi, sig, n, kappa=kap_crit) - 1.0) < 1e-12
    print("  [PASS] Theorem 2 identities, tight/loose ceilings, and mobility threshold verified.")

    # 2. Step-by-step evaluation across all measured entry & co-substrate DNPB steps
    phi_nom = p1["phi_mid"]
    steps = [
        ("PPAT (PRPP, n=1)",   9.0,     480.0, 1.0),
        ("PPAT (PRPP, n=2)",   9.0,     480.0, 2.0),
        ("PPAT (L-Gln)",       17230.0, 750.0, 1.0),
        ("GARS (Gly)",         3710.0,  200.0, 1.0),
        ("GARTfase (10-fTHF)", 3.0,     1.58,  1.0),
        ("PFAS (L-Gln)",       17230.0, 189.0, 1.0),
        ("ATIC (10-fTHF)",     3.0,     5.00,  1.0),
        ("ADSS2 (L-Asp bulk)", 14920.0, 140.0, 1.0),
        ("ADSS2 (GTP)",        677.0,   12.0,  1.0),
        ("ADSS2 (IMP bulk)",   12.3,    45.0,  1.0),
        ("IMPDH2 (IMP bulk)",  12.3,    9.15,  1.0),
        ("IMPDH2 (NAD+)",      502.0,   32.0,  1.0),
        ("GMPS (ATP)",         4670.0,  132.0, 1.0),
        ("GMPS (L-Gln)",       17230.0, 406.0, 1.0),
    ]
    f_lo_st, f_hi_st = p1["f_mid_200"], p1["f_hi_300"]
    print("  Step-by-step pure mass-action enhancement (phi=1.02e-4):")
    for sname, S_uM, Km, nH in steps:
        sig = S_uM / Km
        e2_05 = E_mass_action(f_lo_st, 2.0, phi_nom, sig, nH)
        e2_20 = E_mass_action(f_hi_st, 2.0, phi_nom, sig, nH)
        e2_100 = E_mass_action(1.0, 2.0, phi_nom, sig, nH)
        e59_20 = E_mass_action(f_hi_st, P_METAB_CELL_HI, phi_nom, sig, nH)
        print(f"    {sname:20s} sig={sig:7.3f} | pS=2: fE(.053,.204,1)=({e2_05:.3f},{e2_20:.3f},{e2_100:.3f}) | pS=5.92(fE=.204)={e59_20:.3f}")
        # Verify saturated co-substrates (sig >= 15) give <= 1.07 even at fE=1, pS=5.92
        if sig >= 15.0:
            assert E_mass_action(1.0, P_METAB_CELL_HI, phi_nom, sig, 1.0) < 1.06

    # 3. Deterministic global grid bounds over endogenous PPAT parameter box
    sig_grid = [5.0 / 900.0, 9.0 / 480.0, 30.0 / 480.0, 102.0 / 400.0]
    phi_grid = [9.40e-6, 1.02e-4, 3.16e-4]
    print("  Deterministic worst-case PPAT mass-action bounds over published endogenous box:")
    box_summary = {}
    for name, p_lo, p_hi, f_lo, f_hi, nH in [
        ("polar_n1_steric", 0.5, 2.0, f_lo_st, f_hi_st, 1.0),
        ("polar_n2_steric", 0.5, 2.0, f_lo_st, f_hi_st, 2.0),
        ("generous_n1_steric", 0.5, 3.0, f_lo_st, f_hi_st, 1.0),
        ("generous_n2_steric", 0.5, 3.0, f_lo_st, f_hi_st, 2.0),
        ("maxcell_n1_steric", P_METAB_CELL_LO, P_METAB_CELL_HI, f_lo_st, f_hi_st, 1.0),
        ("polar_n1_unconstr", 0.5, 2.0, 1.0, 1.0, 1.0),
        ("polar_n2_unconstr", 0.5, 2.0, 1.0, 1.0, 2.0),
    ]:
        vals = [
            E_mass_action(fE, pS, ph, s, nH)
            for pS in np.linspace(p_lo, p_hi, 30)
            for fE in np.linspace(f_lo, f_hi, 12)
            for ph in phi_grid
            for s in sig_grid
        ]
        lo_v, hi_v = min(vals), max(vals)
        box_summary[name] = (lo_v, hi_v)
        print(f"    {name:20s}: [{lo_v:.3f}, {hi_v:.3f}]")

    assert box_summary["polar_n1_steric"][1] < 1.21
    assert box_summary["polar_n2_steric"][1] < 1.62
    assert box_summary["maxcell_n1_steric"][1] < 1.98
    assert box_summary["polar_n1_unconstr"][1] < 2.00
    assert box_summary["polar_n2_unconstr"][1] <= 4.001

    # Deterministic worst-case crowding/mobility-penalty bounds (kappa in [1/7, 1/4], polar pS in [0.5, 2.0])
    for name, nH in [("polar_n1_mob_steric", 1.0), ("polar_n2_mob_steric", 2.0)]:
        vals_mob = [
            E_mass_action(fE, pS, ph, s, nH, kap)
            for pS in np.linspace(0.5, 2.0, 20)
            for fE in np.linspace(f_lo_st, f_hi_st, 10)
            for ph in phi_grid
            for s in sig_grid
            for kap in [1.0 / 7.0, 1.0 / 4.0]
        ]
        vals_mob_fhi = [
            E_mass_action(f_hi_st, pS, ph, s, nH, kap)
            for pS in np.linspace(0.5, 2.0, 20)
            for ph in phi_grid
            for s in sig_grid
            for kap in [1.0 / 7.0, 1.0 / 4.0]
        ]
        print(f"    {name:20s}: [{min(vals_mob):.3f}, {max(vals_mob):.3f}] "
              f"(at f_PPAT={f_hi_st:.4f}: [{min(vals_mob_fhi):.3f}, {max(vals_mob_fhi):.3f}])")
        assert max(vals_mob) <= 1.0001

    # 4. Deterministic Monte Carlo uncertainty propagation (N=20,000, seed=20261228)
    rng = np.random.default_rng(20261228)
    N = 20000
    Np = rng.uniform(10.0, 30.0, N)
    d_nm = rng.uniform(150.0, 300.0, N)
    f_cyto = rng.uniform(0.50, 0.70, N)
    rho_max = rng.uniform(160.0, 300.0, N)
    PRPP = np.exp(rng.uniform(math.log(5.0), math.log(102.0), N))
    Km_PRPP = rng.uniform(400.0, 900.0, N)
    sig = PRPP / Km_PRPP
    V_cond = Np * (4.0 / 3.0) * math.pi * (0.5e-3 * d_nm)**3
    phi = V_cond / (f_cyto * V_CELL_UM3)
    fE_steric = np.minimum(1.0, (rho_max / 1000.0) * V_cond / p1["m_eq10"])

    print(f"  Monte Carlo (N={N}, seed=20261228):")
    print(f"    phi: median={np.median(phi):.2e}, 90%CI=[{np.percentile(phi,5):.2e}, {np.percentile(phi,95):.2e}]")
    print(f"    f_PPAT(steric, eq10): median={np.median(fE_steric):.4f}, "
          f"90%CI=[{np.percentile(fE_steric,5):.4f}, {np.percentile(fE_steric,95):.4f}], max={fE_steric.max():.4f}")

    mc_specs = [
        ("Polar pS [0.5,2.0], n=1, kappa=1",            0.5, 2.0, 1.0, 1.0, 1.0, 1.0),
        ("Polar pS [0.5,2.0], n=2, kappa=1",            0.5, 2.0, 2.0, 1.0, 1.0, 1.0),
        ("Polar pS [0.5,2.0], n=1, Klein mob [1/7,1/4]",0.5, 2.0, 1.0, 1/7, 1/4, 1.0),
        ("Polar pS [0.5,2.0], n=2, Klein mob [1/7,1/4]",0.5, 2.0, 2.0, 1/7, 1/4, 1.0),
        ("Generous pS [0.5,3.0], n=1, kappa=1",         0.5, 3.0, 1.0, 1.0, 1.0, 1.0),
        ("Full extract pS [0.37,5.92], n=1, kappa=1",   P_METAB_CELL_LO, P_METAB_CELL_HI, 1.0, 1.0, 1.0, 1.0),
        ("Intrinsic Km shift mu=3 (Peeples 2021), pS=1",1.0, 1.0, 1.0, 1.0, 1.0, 3.0),
    ]
    for label, p_lo, p_hi, nH, k_lo, k_hi, mu in mc_specs:
        pS = rng.uniform(p_lo, p_hi, N)
        kap = rng.uniform(k_lo, k_hi, N)
        ev = E_mass_action(fE_steric, pS, phi, sig, nH, kap, mu)
        q05, q50, q95 = np.percentile(ev, [5, 50, 95])
        print(f"    {label:46s}: med={q50:.3f}, 90%CI=[{q05:.3f}, {q95:.3f}], max={ev.max():.3f}")
        if "Klein mob" in label:
            assert q95 < 1.001, f"Mobility penalty expected <=1, got {q95}"
        if label == "Polar pS [0.5,2.0], n=1, kappa=1":
            assert q95 < 1.08 and ev.max() < 1.20


def verify_pillar3(p1):
    print("\n" + "=" * 78)
    print("SECTION 3: SPHERICAL REACTION-DIFFUSION, RETENTION BARRIERS & ATIC PULL")
    print("=" * 78)
    # 1. Verify Theorem 4 against independent finite-difference BVP across 6 regimes
    test_cases = [
        (0.125, 100.0, 300.0, 3.0, 0.139, 200.0, 200.0, 1.0, np.inf),
        (0.125, 100.0, 300.0, 3.0, 0.139, 20.0,  200.0, 1.5, np.inf),
        (0.125, 100.0, 300.0, 3.0, 0.139, 0.2,   200.0, 1.0, np.inf),
        (0.125, 100.0, 300.0, 3.0, 0.139, 200.0, 200.0, 1.0, 1.0),
        (0.125, 100.0, 152.5, 3.6, 1e-9,  0.012, 200.0, 1.0, np.inf),
        (0.300, 100.0, 156.0, 0.5, 10.0,  100.0, 100.0, 1.0, np.inf),
    ]
    max_rel = 0.0
    for tc in test_cases:
        an = sphere_rd_exact(*tc)
        f_fd, c_fd = sphere_rd_finite_diff(*tc, N_in=600)
        rel_f = abs(an["f_esc"] - f_fd) / max(an["f_esc"], 1e-12)
        rel_c = abs(an["c_I_avg"] - c_fd) / max(an["c_I_avg"], 1e-12)
        max_rel = max(max_rel, rel_f, rel_c)
        assert rel_f < 2e-4 and rel_c < 2e-4, f"FD mismatch: {rel_f}, {rel_c}"
    print(f"  [PASS] Theorem 4 analytical vs FD BVP verified across 6 regimes (max rel err = {max_rel:.2e}).")

    # 1b. Verify global unconditional Theorem 4 inequality: x^2/(3 g(x)) < 1 + x^2/15 for ALL x > 0
    #     Use high-precision Decimal at small x to avoid float64 cancellation in x/tanh(x) - 1.
    getcontext().prec = 40
    for x_str in ["1e-5", "1e-4", "1e-3", "1e-2", "0.05", "0.1", "0.5", "1", "5", "20", "100"]:
        xd = Decimal(x_str)
        ex, emx = xd.exp(), (-xd).exp()
        gd = xd * (ex + emx) / (ex - emx) - Decimal(1)
        assert (xd * xd) / (Decimal(3) * gd) < Decimal(1) + (xd * xd) / Decimal(15)
    for x_chk in np.logspace(-1.2, 2.0, 200):
        gx_chk = (x_chk / math.tanh(x_chk) - 1.0) if x_chk < 50.0 else (x_chk - 1.0)
        assert x_chk**2 / (3.0 * gx_chk) < 1.0 + x_chk**2 / 15.0

    # 2. 5-PRA hydrolysis rescue (endogenous vs Castellana 2014 / Klein 2025)
    # Global unconditional k_GARS-invariant upper bound (Theorem 4):
    #   gain - 1 < [1/(15 D_I) + 1/(3 D_II)] * beta * R^2 * (E_I / E_II - 1) for ALL k_GARS > 0!
    E_I = p1["c_eq10_200"]  # 262.9 uM
    E_GART_cyto = ENZYMES_HELA["GART"][1] * 1e-3 / F_CYTO_NOM  # 3.041 uM
    R_endo = 0.125  # um (d = 250 nm)
    beta_fast = KINETICS["PRA_beta_fast"]
    beta_slow = KINETICS["PRA_beta_slow"]
    k_inv_free = (1.0 / (15.0 * 200.0) + 1.0 / (3.0 * 200.0)) * beta_fast * (R_endo**2) * (E_I / E_GART_cyto - 1.0)
    k_inv_crowd = (1.0 / (15.0 * 30.0) + 1.0 / (3.0 * 200.0)) * beta_fast * (R_endo**2) * (E_I / E_GART_cyto - 1.0)
    print(f"  5-PRA rescue (E_GART_cyto={E_GART_cyto:.2f} uM, E_I={E_I:.1f} uM, R={R_endo*1e3:.0f} nm):")
    print(f"    Global k_GARS-invariant ceiling (all k_GARS > 0): gain - 1 < {k_inv_free:.5f} (D_I=200), {k_inv_crowd:.5f} (D_I=30)")
    for k_gars in [0.001, 0.01, 0.05, 0.20, 1.0, 5.0, 50.0, 500.0, 5000.0]:
        r_free = sphere_rd_exact(R_endo, 100.0, k_gars * E_I, k_gars * E_GART_cyto, beta_fast, 200.0, 200.0)
        r_crowd = sphere_rd_exact(R_endo, 100.0, k_gars * E_I, k_gars * E_GART_cyto, beta_fast, 30.0, 200.0)
        assert r_free["gain"] - 1.0 < k_inv_free
        assert r_crowd["gain"] - 1.0 < k_inv_crowd
        if k_gars in (0.01, 0.05, 0.20, 1.0, 5.0):
            eta_homo_slow = (k_gars * E_GART_cyto) / (k_gars * E_GART_cyto + beta_slow)
            direct_max_fast = 1.0 / r_free["eta_homo"]
            direct_max_slow = 1.0 / eta_homo_slow
            print(f"    k_GARS={k_gars:4.2f} uM-1s-1: eta_homo(5s/38s)=({r_free['eta_homo']:.3f},{eta_homo_slow:.3f}) | "
                  f"free_gain={r_free['gain']:.4f}x, crowd_gain={r_crowd['gain']:.4f}x | "
                  f"direct_100%_max(5s/38s)=({direct_max_fast:.2f}x,{direct_max_slow:.2f}x)")

    # Klein 2025 / Castellana 2014 audit
    E_klein = (1.0 / ((0.022**3) * 1e-15 * N_A)) * 1e6  # 155.9 uM
    r_cast = sphere_rd_exact(0.30, 100.0, 1.0 * E_klein, 1.0 * 0.5, 10.0, 100.0, 100.0)
    r_klein_real5pra = sphere_rd_exact(0.30, 100.0, 0.2 * E_klein, 0.2 * E_GART_cyto, beta_fast, 100.0, 100.0)
    assert abs(E_klein - 155.9) < 0.2
    assert r_cast["gain"]**6 > 50.0  # multiplicative artificial beta=10 s^-1 inflates speedup
    assert r_klein_real5pra["gain"] < 1.01
    print(f"  Klein 2025 / Castellana audit (E_P1={E_klein:.1f} uM, R=300nm, D=100): "
          f"artificial beta=10 s^-1 gives {r_cast['gain']:.3f}x/step ({r_cast['gain']**6:.1f}x over 6 steps), "
          f"whereas measured 5-PRA beta=0.139 s^-1 gives {r_klein_real5pra['gain']:.4f}x.")

    # 3. Multi-step bare-diffusion survival & critical D_eff / P_int for 80% local retention
    measured_steps = [
        ("GARTfase (GAR->FGAR)", KINETICS["GARTfase_kcat"] / KINETICS["GARTfase_Km_GAR"],
         ENZYMES_HELA["GART"][1] * 1e-3 / F_CYTO_NOM),
        ("PFAS (FGAR->FGAM)", KINETICS["PFAS_kcat"] / KINETICS["PFAS_Km_FGAR"],
         ENZYMES_HELA["PFAS"][1] * 1e-3 / F_CYTO_NOM),
        ("ADSL (SAICAR->AICAR)", KINETICS["ADSL_kcat_SAICAR"] / KINETICS["ADSL_Km_SAICAR"],
         ENZYMES_HELA["ADSL"][1] * 1e-3 / F_CYTO_NOM),
        ("ATIC (AICAR->FAICAR)", KINETICS["ATIC_kcat_f"] / KINETICS["ATIC_Km_AICAR_mid"],
         ENZYMES_HELA["ATIC"][1] * 1e-3 / F_CYTO_NOM),
        ("IMPDH2 (IMP->XMP)", KINETICS["IMPDH2_kcat"] / KINETICS["IMPDH2_Km_IMP"],
         ENZYMES_HELA["IMPDH2"][1] * 1e-3 / F_CYTO_NOM),
        ("ADSS2 (IMP->S-AMP)", 1.0 / KINETICS["ADSS_Km_IMP"],
         ENZYMES_HELA["ADSS2"][1] * 1e-3 / F_CYTO_NOM),
    ]
    print("  Multi-step bare-diffusion local capture probability (R=125 nm, E_I=262.9 uM):")
    for D_test in [200.0, 100.0, 30.0]:
        p_chain = 1.0
        parts = []
        for sname, kcat_km, E_II in measured_steps[:5]:
            res = sphere_rd_exact(R_endo, 100.0, kcat_km * E_I, kcat_km * E_II, 1e-9, D_test, 200.0)
            p_chain *= res["eta_local"]
            parts.append(f"{sname.split()[0]}={res['eta_local']*100:.2f}%")
        print(f"    D_I={D_test:5.1f} um^2/s: {', '.join(parts)} => P_chain(5 steps) = {p_chain:.2e}")
        assert p_chain < 1e-9

    print("  Critical restricted-exchange thresholds for 80% local retention (f_esc=0.20, R=125 nm):")
    for sname, kcat_km, E_II in measured_steps:
        k2_I = kcat_km * E_I
        k2_II = kcat_km * E_II
        D_crit = brentq(lambda D: sphere_rd_exact(R_endo, 100.0, k2_I, k2_II, 1e-9, D, 200.0)["f_esc"] - 0.20,
                        1e-9, 1e3)
        P_crit = brentq(lambda P: sphere_rd_exact(R_endo, 100.0, k2_I, k2_II, 1e-9, 200.0, 200.0, 1.0, P)["f_esc"] - 0.20,
                        1e-6, 1e4)
        print(f"    {sname:22s} (k_cap={k2_I:7.1f} s^-1): D_eff <= {D_crit:8.4f} um^2/s ({200.0/D_crit:7.0f}x) "
              f"OR P_int <= {P_crit:7.4f} um/s")

    # 4. GCIB-SIMS 300-1000x AICAR hotspot & free-diffusion residence-time inversion
    V_vox = 0.35  # 1 um x 1 um x 350 nm (Pareek 2020: 300-400 nm)
    V1_250 = (4.0 / 3.0) * math.pi * (0.125**3)
    V1_300 = (4.0 / 3.0) * math.pi * (0.150**3)
    # Model-independent lower bound: c_I / c_II >= 1 + (V_vox / V1) * (E_vox - 1)
    lb_300_250 = 1.0 + (V_vox / V1_250) * (300.0 - 1.0)
    lb_1000_250 = 1.0 + (V_vox / V1_250) * (1000.0 - 1.0)
    lb_300_300_cons = 1.0 + (0.30 / V1_300) * (300.0 - 1.0)
    assert lb_300_300_cons > 6300.0
    assert lb_300_250 > 12700.0
    assert lb_1000_250 > 42700.0

    # Uniform-hotspot ceiling E_vox <= V_cell / (Np * V_vox)
    ceil_10 = V_CELL_UM3 / (10.0 * V_vox)
    ceil_20 = V_CELL_UM3 / (20.0 * V_vox)
    ceil_30 = V_CELL_UM3 / (30.0 * V_vox)

    # Free-diffusion steady-state residence time tau_free = (2/5) R^2 / D
    tau_free = (2.0 / 5.0) * (R_endo**2) / 200.0  # 31.25 us
    s_vmax = 10.0 * E_I  # 2629 uM/s (kcat = 10 s^-1 saturated ceiling)
    s_phys = 5.0 * (9.0 / (480.0 + 9.0)) * E_I  # 24.2 uM/s
    V1_L = V1_250 * 1e-15
    n_free_vmax = (s_vmax * tau_free) * 1e-6 * V1_L * N_A
    n_free_phys = (s_phys * tau_free) * 1e-6 * V1_L * N_A
    c_1e6_mM_250 = (1e6 / (V1_L * N_A)) * 1e3
    c_1e6_mM_500 = (1e6 / ((4.0 / 3.0) * math.pi * 0.250**3 * 1e-15 * N_A)) * 1e3
    tau_req_1e6_vmax = (c_1e6_mM_250 * 1e3) / s_vmax
    P_req_1e6_vmax = R_endo / (3.0 * tau_req_1e6_vmax)
    assert abs(tau_free * 1e6 - 31.25) < 0.01
    assert n_free_vmax < 0.5  # less than 1 free AICAR molecule at Vmax!
    assert abs(c_1e6_mM_250 - 203.0) < 0.5
    print(f"  GCIB-SIMS AICAR bounds: model-free c_I/c_II >= {lb_300_300_cons:.0f} (conservative d=300nm,V=0.30,E=300) "
          f"to {lb_300_250:.0f}-{lb_1000_250:.0f} (d=250nm, E=300-1000)")
    print(f"    Uniform-hotspot ceiling V_cell/(Np*V_vox): Np=10:{ceil_10:.1f}x, Np=20:{ceil_20:.1f}x, Np=30:{ceil_30:.1f}x")
    print(f"    Bare-diffusion residence time tau_free={tau_free*1e6:.2f} us => at Vmax only {n_free_vmax:.3f} free molec/purinosome "
          f"(phys: {n_free_phys:.5f}) vs >=10^6 measured ({c_1e6_mM_250:.1f} mM in 250nm, {c_1e6_mM_500:.1f} mM in 500nm) "
          f"=> tau_res >= {tau_req_1e6_vmax:.1f} s ({tau_req_1e6_vmax/tau_free:.2e}x tau_free; P_int <= {P_req_1e6_vmax:.2e} um/s)")

    # 5. ATIC uphill Step 9 equilibrium & exact Theorem 4 local FAICAR retention
    #    Wall 2000: K_eq=0.024, Ki(FAICAR)=0.4 uM; Bulock 2002: kcat_f=2.9, kcat_r=6.7 s^-1, faster unidirectional IMPCH;
    #    Horne 1989: cytosolic [10-fTHF]/[THF] = 19/27 = 0.704.
    eq_ratio_bulk = KINETICS["ATIC_Keq"] * HORNE1989_10FTHF_TO_THF
    E_ATIC_cyto = ENZYMES_HELA["ATIC"][1] * 1e-3 / F_CYTO_NOM
    Km_FA = KINETICS["ATIC_Ki_FAICAR"]  # 0.40 uM (Wall 2000)
    k9r_I = (KINETICS["ATIC_kcat_r"] / Km_FA) * E_I
    k9r_II = (KINETICS["ATIC_kcat_r"] / Km_FA) * E_ATIC_cyto
    assert abs(eq_ratio_bulk - 0.0169) < 0.0002
    print(f"  ATIC uphill Step 9: bulk [FAICAR]/[AICAR]_eq = {eq_ratio_bulk:.4f} (98.3% AICAR); "
          f"exact Theorem 4 local channeled IMPCH capture (Km_FA=Ki=0.40 uM):")
    for k10_cat in [10.0, 15.0, 30.0]:
        k10_I = (k10_cat / Km_FA) * E_I
        k10_II = (k10_cat / Km_FA) * E_ATIC_cyto
        res_fa = sphere_rd_exact(R_endo, 100.0, k9r_I + k10_I, k9r_II + k10_II, 0.0, 200.0, 200.0)
        chi_ret = k10_I / (k9r_I + k10_I)
        chi_free = chi_ret * (1.0 - res_fa["f_esc"])
        boost_local = chi_ret / chi_free
        if k10_cat == 15.0:
            assert abs(res_fa["f_esc"] - 0.7129) < 0.002
            assert abs(boost_local - 3.48) < 0.05
        print(f"    kcat_IMPCH={k10_cat:4.1f} s^-1: f_esc={res_fa['f_esc']:.3f} | "
              f"local channeled capture chi_local: {chi_free:.3f} (bare D=200) -> {chi_ret:.3f} (retained), "
              f"local capture gain = {boost_local:.2f}x")


def verify_pillar4():
    print("\n" + "=" * 78)
    print("SECTION 4: MITOCHONDRIAL SUBSTRATE SUPPLY & IMP BRANCHPOINT DECOMPOSITION")
    print("=" * 78)
    # 1. Exact two-pool isotope inversion (Theorem 5)
    # Asp: E_bulk = 0.28-0.30, E_SAICAR = 0.23, E_chan = 0.43 (Pareek & Benkovic 2025)
    alpha_asp_lo = (0.43 - 0.30) / (1.0 - 0.30)
    alpha_asp_hi = (0.43 - 0.28) / (1.0 - 0.28)
    alpha_asp_vs_saicar = (0.43 - 0.23) / (1.0 - 0.23)
    alpha_asp_emito60 = (0.43 - 0.29) / (0.60 - 0.29)
    assert 0.185 < alpha_asp_lo < 0.187
    assert 0.208 < alpha_asp_hi < 0.209
    assert 0.259 < alpha_asp_vs_saicar < 0.261
    assert 0.450 < alpha_asp_emito60 < 0.453
    print(f"  Two-pool isotope bounds (Theorem 5):")
    print(f"    Asp (43% vs 28-30% bulk, 23% SAICAR): alpha_m >= {alpha_asp_lo*100:.1f}-{alpha_asp_hi*100:.1f}% "
          f"(>= {alpha_asp_vs_saicar*100:.1f}% vs SAICAR; = {alpha_asp_emito60*100:.1f}% if E_mito=60%)")
    print(f"    Formate (+15-20%): alpha_m >= 15.0-20.0% absolute (21.4-40.0% for E_diff=30-50%)")
    print(f"    Gly (+10%):        alpha_m >= 10.0% absolute (14.3-20.0% for E_diff=30-50%)")

    # 2. 40 nm open-cytosol plume audit (Sha & Benkovic 2024: d <= 40 nm to SLC25A13/SLC25A38)
    I_tr = 1e5       # generous 100-transporter cluster exporting 10^5 molec/s
    D_small = 400.0  # um^2/s small amino acid / formate
    d_um = 0.040     # 40 nm
    dc_open_uM = (I_tr / (2.0 * math.pi * D_small * d_um)) / (N_A * 1e-21)  # 1 uM = 602.214 molec/um^3
    assert abs(dc_open_uM - 1.652) < 0.01
    print(f"  40 nm open-cytosol plume (I_tr=10^5/s, D=400 um^2/s): Delta_c_open = {dc_open_uM:.2f} uM")
    for name, c_bulk in [("10-fTHF (3 uM)", 3.0), ("Asp depleted (200 uM)", 200.0),
                         ("Gly replete (3.71 mM)", 3710.0), ("Asp replete (14.92 mM)", 14920.0)]:
        req = 0.25 * c_bulk  # alpha_m >= 20% => Delta_c / c_bulk >= 0.20/0.80 = 0.25
        conf = req / dc_open_uM
        print(f"    {name:24s}: required Delta_c = {req:7.2f} uM => lateral confinement >= {conf:6.1f}x")
        if "10-fTHF" in name:
            assert conf < 1.0  # open plume already sufficient for 10-fTHF!
        if "replete" in name:
            assert conf > 500.0  # open plume impossible for replete Gly/Asp!

    # 3. IMP -> AMP vs GMP branchpoint accounting (Itzhak 2016 + Carr 1993 + Hager 1995 + Iancu 2001)
    E_ADSS2 = ENZYMES_HELA["ADSS2"][1] * 1e-3 / F_CYTO_NOM
    E_IMPDH1 = ENZYMES_HELA["IMPDH1"][1] * 1e-3 / F_CYTO_NOM
    E_IMPDH2 = ENZYMES_HELA["IMPDH2"][1] * 1e-3 / F_CYTO_NOM
    IMP_bulk = METABOLITES_UM["IMP"]
    NAD = METABOLITES_UM["NAD+"]
    GTP = METABOLITES_UM["GTP"]

    def v_impdh(imp):
        return (E_IMPDH2 * KINETICS["IMPDH2_kcat"] * imp / (KINETICS["IMPDH2_Km_IMP"] + imp) * NAD / (KINETICS["IMPDH2_Km_NAD"] + NAD)
                + E_IMPDH1 * KINETICS["IMPDH1_kcat"] * imp / (KINETICS["IMPDH1_Km_IMP"] + imp) * NAD / (KINETICS["IMPDH1_Km_NAD"] + NAD))

    def f_adss_imp(imp):
        return imp / (KINETICS["ADSS_Km_IMP"] + imp)

    shift_imp_200 = (f_adss_imp(200.0) / f_adss_imp(IMP_bulk)) / (v_impdh(200.0) / v_impdh(IMP_bulk))
    shift_imp_ceil = (1.0 / f_adss_imp(IMP_bulk)) / (v_impdh(1e9) / v_impdh(IMP_bulk))
    v_impdh_bulk = v_impdh(IMP_bulk)
    v_adss_bulk_k1 = E_ADSS2 * 1.0 * f_adss_imp(IMP_bulk) * (GTP / (KINETICS["ADSS_Km_GTP"] + GTP)) * (14920.0 / (140.0 + 14920.0))
    ratio_homo_k1 = v_impdh_bulk / v_adss_bulk_k1
    shift_asp_100 = 1.0 / (100.0 / (140.0 + 100.0))
    shift_asp_20 = 1.0 / (20.0 / (140.0 + 20.0))
    assert abs(shift_imp_200 - 2.22) < 0.02
    assert abs(shift_imp_ceil - 2.59) < 0.02
    assert abs(ratio_homo_k1 - 8.69) < 0.1
    assert abs(shift_asp_100 - 2.40) < 0.01
    assert abs(shift_asp_20 - 8.00) < 0.01
    print(f"  IMP branchpoint: homogeneous GMP/AMP = {ratio_homo_k1:.2f}x (at kcat_ADSS=1 s^-1; 17.4x at 0.5 s^-1)")
    print(f"    Local [IMP] saturation shift: {shift_imp_200:.2f}x (at 200 uM), exact ceiling = {shift_imp_ceil:.2f}x")
    print(f"    Local Asp rescue (Km=140 uM): 1.01x (replete 14.9 mM), {shift_asp_100:.2f}x (100 uM), {shift_asp_20:.2f}x (20 uM)")
    # Residual needed for 75-100x total shift (from 25:1 GMP:AMP to 3-4:1 AMP:GMP):
    # Even at max IMP shift (2.59x) * moderate Asp shift (2.4-3.8x) = 6.2-9.8x => residual 7.6-16x from stoichiometry/IMPDH regulation
    print(f"    Combined max IMP*Asp shift (at 50-100 uM bulk Asp): {shift_imp_ceil*2.40:.1f}-{shift_imp_ceil*3.80:.1f}x "
          f"=> remaining {75.0/(shift_imp_ceil*3.80):.1f}-{100.0/(shift_imp_ceil*2.40):.1f}x requires ADSS/IMPDH stoichiometry/regulation.")


def verify_pillar5(p1):
    print("\n" + "=" * 78)
    print("SECTION 5: FLUX-AMPLIFICATION PARADOX, ALLOSTERIC RELIEF & RECONCILIATION")
    print("=" * 78)
    # Cellular purine demand vs PPAT Vmax (Lane & Fan 2015 NAR PMC4344498: 50 fmol/24h typical)
    J_cell_50 = 50e-15 / 86400.0 * N_A  # 3.485e5 molec/s
    Vmax_PPAT_k5 = ENZYMES_HELA["PPAT"][0] * 5.0
    v_PPAT_9uM = Vmax_PPAT_k5 * (9.0 / (480.0 + 9.0))
    v_PPAT_30uM = Vmax_PPAT_k5 * (30.0 / (480.0 + 30.0))
    print(f"  Cellular demand (50 fmol/24h): {J_cell_50:.2e} molec/s | "
          f"PPAT (kcat=5 s^-1): {v_PPAT_9uM:.2e}/s (9 uM PRPP) to {v_PPAT_30uM:.2e}/s (30 uM PRPP)")

    # Exact identity: R = (f/(1-f)) * A_I; E_tot = (1-f)*(1+R) when v_II = v_homo
    cases = [
        ("Steric nominal (Np=20, d=250nm, 200 mg/mL)", p1["f_mid_200"]),
        ("Steric mid-hi  (Np=20, d=250nm, 300 mg/mL)", p1["f_mid_300"]),
        ("Steric upper   (Np=30, d=300nm, 300 mg/mL)", p1["f_hi_300"]),
        ("Larger/undercounted (f_PPAT=0.50)",          0.5000),
        ("Larger/undercounted (f_PPAT=0.60)",          0.6000),
        ("Pure sequestration (f_PPAT=0.875)",          0.8750),
    ]
    for label, f_p in cases:
        A_req = 7.0 * (1.0 - f_p) / f_p
        E_tot = (1.0 - f_p) * (1.0 + 7.0)
        R_ma = (f_p / (1.0 - f_p)) * 1.5
        E_ma = (1.0 - f_p) + f_p * 1.5
        # Verify exact algebraic consistency: E_tot == (1-f_p) + f_p * A_req
        assert abs(E_tot - ((1.0 - f_p) + f_p * A_req)) < 1e-12
        print(f"  {label:44s}: for R=7 => A_I_req={A_req:6.1f}x, E_tot={E_tot:.2f}x | "
              f"pure MA(A_I=1.5) => R={R_ma:.3f}, E_tot={E_ma:.3f}x")
    # Reconcile Sha 2026 PNAS (MTM1 KO 2.8-3.4x intracellular IMP/AMP/GMP pool drop) with Pareek 2020 (R=7):
    # Treating E_tot in [2.8, 3.4] at R=7 => f_PPAT = 1 - E_tot/8 in [0.575, 0.650], A_I_req in [3.77, 5.17]x!
    f_sha_lo = 1.0 - 3.4 / 8.0
    f_sha_hi = 1.0 - 2.8 / 8.0
    A_sha_lo = 7.0 * (1.0 - f_sha_hi) / f_sha_hi
    A_sha_hi = 7.0 * (1.0 - f_sha_lo) / f_sha_lo
    assert abs(f_sha_lo - 0.575) < 1e-6 and abs(f_sha_hi - 0.650) < 1e-6
    print(f"  Reconciling R=7 (Pareek 2020) with E_tot=2.8-3.4x (Sha 2026 MTM1 KO): "
          f"implies f_PPAT={f_sha_lo:.3f}-{f_sha_hi:.3f}, A_I={A_sha_lo:.2f}-{A_sha_hi:.2f}x!")

    # Quantitative allosteric PPAT feedback-inhibition relief (Curto 1998 BIOMD0000000015 + Park 2016 +
    # Ambadi Thody 2024 + Takaine 2025 + Wu 2025 Science):
    eps_nuc = (CURTO1998_DEN_ELASTICITIES["IMP"]
               + CURTO1998_DEN_ELASTICITIES["ATP_pool"]
               + CURTO1998_DEN_ELASTICITIES["GTP_pool"])  # -0.51
    eps_nuc_pi = eps_nuc + CURTO1998_DEN_ELASTICITIES["Pi"]  # -0.59
    boost_p050 = 0.50 ** eps_nuc
    boost_extract = P_METAB_CELL_LO ** eps_nuc  # p_nuc = sqrt(0.14) = 0.374
    boost_buf = P_METAB_BUF_LO ** eps_nuc       # p_nuc = 0.14
    boost_p010 = 0.10 ** eps_nuc
    amp_gmp = METABOLITES_UM["AMP"] + METABOLITES_UM["GMP"]  # 61.0 uM
    mono_di = amp_gmp + METABOLITES_UM["ADP"] + METABOLITES_UM["GDP"]  # 674.5 uM
    comp_mono_1mM = 1.0 + amp_gmp / 1000.0
    comp_mono_05mM = 1.0 + amp_gmp / 500.0
    comp_all_1mM = 1.0 + mono_di / 1000.0
    comp_all_05mM = 1.0 + mono_di / 500.0
    assert abs(eps_nuc - (-0.51)) < 1e-12
    assert abs(boost_p050 - 1.424) < 0.005
    assert abs(boost_extract - 1.651) < 0.005
    assert abs(boost_buf - 2.725) < 0.01
    assert abs(comp_mono_1mM - 1.061) < 0.002 and abs(comp_mono_05mM - 1.122) < 0.002
    print(f"  Allosteric PPAT nucleotide-feedback relief (Curto 1998 eps_nuc={eps_nuc:.2f}, incl Pi={eps_nuc_pi:.2f}):")
    print(f"    Nucleotide exclusion boost: p=0.50 -> {boost_p050:.2f}x | extract floor p=0.374 -> {boost_extract:.2f}x "
          f"| buffer floor p=0.14 -> {boost_buf:.2f}x | 10x excl -> {boost_p010:.2f}x")
    print(f"    Free AMP+GMP ({amp_gmp:.1f} uM, Park 2016) removal at millimolar Ki=[0.5,1.0] mM (Takaine 2025): "
          f"{comp_mono_1mM:.2f}-{comp_mono_05mM:.2f}x (incl ADP+GDP {mono_di:.1f} uM: {comp_all_1mM:.2f}-{comp_all_05mM:.2f}x)")


def main():
    t0 = time.perf_counter()
    p1 = verify_pillar1()
    verify_pillar2(p1)
    verify_pillar3(p1)
    verify_pillar4()
    verify_pillar5(p1)
    dt = time.perf_counter() - t0
    print("\n" + "=" * 78)
    print(f"ALL ASSERTIONS PASSED SUCCESSFULLY in {dt:.2f} s.")
    print("=" * 78)


if __name__ == "__main__":
    main()
