#!/usr/bin/env python3
"""
Verification script for Physics Commons PC-006950 (PC-6950) — Revision 1:
Reaction-rate gain from co-partitioning into a native biomolecular condensate
(Human HeLa de novo purine biosynthesis in endogenous purinosomes).

Dependencies: Python 3 stdlib + numpy + scipy only. No network access.
Reproduces every numerical result, theorem bound, conditional p_PRPP sweep,
unconditional single-species vs. conditional co-condensation packing bound,
finite-difference BVP check, isotope inversion, and flux-attribution table
reported in SOLUTION.md, and validates all mathematical claims via assertions.
"""

import os
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["OMP_NUM_THREADS"] = "1"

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

CORE3_KEYS = ["PPAT", "GART", "PFAS"]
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

# 4. Small-molecule partitioning in purified condensates (simple buffer):
#    Ambadi Thody et al., Nat. Chem. 16, 1794-1802 (2024) (PMC11527791 + Source Data Fig. 1C / Supp. Tables 2 & 7):
#    - Main text (p. 1795): natural metabolites in SUMOSIM buffer span PC in [0.14, 35].
#    - PRPP is NOT in the 199-metabolite library; sugar-phosphate entries did not yield quantified PCs.
#    - Lysate/extract ~2x log10(PC) compression (Fig. 4) was measured ONLY on the FDA drug library
#      (N=549 drugs, 0 natural metabolites), so extract-compressed values are NOT measured metabolite values.
#    - Exact measured buffer PCs (10^Mean_LogPC) of purine/phosphorylated metabolites from Source Data Fig. 1C:
P_METAB_BUF_LO, P_METAB_BUF_HI = 0.14, 35.0
P_SUMOSIM_METAB_P90 = 2.014  # 90th percentile of N=66 quantified metabolites in SUMOSIM buffer
THODY2024_MEASURED_BUFFER_PCS = {
    "IMP_SUMOSIM": 1.212,
    "IMP_cGASDNA": 0.984,
    "GMP_SUMOSIM": 0.692,
    "GMP_SH3PRM": 0.158,
    "GMP_Dhh1": 1.264,
    "GMP_cGASDNA": 0.861,
    "AMP_SUMOSIM": 0.614,
    "AMP_SH3PRM": 0.550,
    "AMP_cGASDNA": 1.084,
    "AMP_Dhh1_ATPase": 26.303,  # ATP-binding DEAD-box helicase
    "sn_G3P_SUMOSIM": 1.349,
    "sn_G3P_cGASDNA": 1.339,
    "UDP_Glc_SUMOSIM": 1.298,
    "GlcNAc1P_Dhh1": 0.845,
}
# Hypothetical drug-like compression extrapolation (explicitly flagged as UNMEASURED for metabolites)
P_DRUG_EXTRAP_LO, P_DRUG_EXTRAP_HI = math.sqrt(0.14), math.sqrt(35.0)  # [0.374, 5.916]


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


def A_I_ratio(p_S, phi, sigma, n=1.0, kappa=1.0, mu=1.0):
    """Exact per-PPAT intradroplet-to-dilute velocity ratio A_I = v_I/v_II = kappa * M_I / M_II."""
    p_II = 1.0 / (1.0 - phi + phi * p_S)
    p_I = p_S * p_II
    M_I = ((mu * p_I) ** n) / (1.0 + (mu * sigma * p_I) ** n)
    M_II = (p_II ** n) / (1.0 + (sigma * p_II) ** n)
    return kappa * M_I / M_II


def find_p_crit(target_E, f_E, phi, sigma, n=1.0, kappa=1.0):
    """Solve for critical p_S* such that E_mass_action(f_E, p_S*, phi, sigma, n, kappa) == target_E."""
    max_E = E_mass_action(f_E, 1e6, phi, sigma, n, kappa)
    if max_E < target_E:
        return None
    return brentq(lambda p: E_mass_action(f_E, p, phi, sigma, n, kappa) - target_E, 1.0, 1e6)


def find_p_crit_AI(target_AI, phi, sigma, n=1.0, kappa=1.0):
    """Solve for critical p_S* such that exact A_I(p_S*) = kappa * M_I / M_II == target_AI."""
    if A_I_ratio(1e6, phi, sigma, n, kappa) < target_AI:
        return None
    return brentq(lambda p: A_I_ratio(p, phi, sigma, n, kappa) - target_AI, 1.0, 1e6)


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
    print("SECTION 1: ENDOGENOUS GEOMETRY, VOLUME FRACTION & STERIC MASS BUDGET (THEOREM 1)")
    print("=" * 78)
    V_cyto_lo = F_CYTO_LO * V_CELL_UM3
    V_cyto_nom = F_CYTO_NOM * V_CELL_UM3
    V_cyto_hi = F_CYTO_HI * V_CELL_UM3

    m_core6 = pathway_mass_pg(CORE6_KEYS)
    m_active9enz = pathway_mass_pg(ACTIVE9ENZ_10GENES_KEYS)
    m_all11 = pathway_mass_pg(ALL11_KEYS)

    ppat_copies = ENZYMES_HELA["PPAT"][0]
    mw_ppat = ENZYMES_HELA["PPAT"][2]
    mw_eq3 = sum(ENZYMES_HELA[k][2] for k in CORE3_KEYS)
    mw_eq6 = sum(ENZYMES_HELA[k][2] for k in CORE6_KEYS)
    mw_eq10 = sum(ENZYMES_HELA[k][2] for k in EQ10_KEYS)
    m_ppat_only = ppat_copies * mw_ppat * 1e3 / N_A * 1e12
    m_eq3 = ppat_copies * mw_eq3 * 1e3 / N_A * 1e12
    m_eq6 = ppat_copies * mw_eq6 * 1e3 / N_A * 1e12
    m_eq10 = ppat_copies * mw_eq10 * 1e3 / N_A * 1e12

    # Verify Itzhak (2016) whole-cell volume consistency across all 11 genes
    for gene, (copies, nM, _mw, _cyto) in ENZYMES_HELA.items():
        v_imp = copies / (N_A * nM * 1e-9) * 1e15
        assert abs(v_imp - V_CELL_UM3) < 0.05, f"V_cell mismatch for {gene}: {v_imp}"

    assert abs(m_ppat_only - 0.04707) < 0.0001
    assert abs(m_eq3 - 0.2542) < 0.0005
    assert abs(m_eq6 - 0.3908) < 0.0005
    assert abs(m_eq10 - 0.6239) < 0.0005
    assert abs(m_core6 - 1.954) < 0.001
    assert abs(m_active9enz - 2.686) < 0.001
    assert abs(m_all11 - 3.301) < 0.001

    print(f"V_cell = {V_CELL_UM3:.2f} um^3 | V_cyto = {V_cyto_nom:.2f} um^3 "
          f"[{V_cyto_lo:.2f}, {V_cyto_hi:.2f}]")
    print(f"Cellular protein masses: M_PPAT = {m_ppat_only:.5f} pg (MW={mw_ppat:.3f} kDa) | "
          f"eq3 = {m_eq3:.4f} pg | eq6 = {m_eq6:.4f} pg | eq10 = {m_eq10:.4f} pg")
    print(f"Full cellular pools: core6 = {m_core6:.3f} pg, 9enz/10genes = {m_active9enz:.3f} pg, "
          f"all11 = {m_all11:.3f} pg (copy-number spread: PAICS/PPAT = "
          f"{ENZYMES_HELA['PAICS'][0]/ppat_copies:.1f}x)")

    configs = [
        ("Endogenous lower (Np=10, d=150nm, f_cyto=0.7)", 10, 150.0, V_cyto_hi),
        ("Endogenous nom   (Np=20, d=250nm, f_cyto=0.6)", 20, 250.0, V_cyto_nom),
        ("Endogenous upper (Np=30, d=300nm, f_cyto=0.5)", 30, 300.0, V_cyto_lo),
        ("Overexpr nom     (Np=150, d=500nm, f_cyto=0.6)", 150, 500.0, V_cyto_nom),
        ("Overexpr upper   (Np=300, d=900nm, f_cyto=0.5)", 300, 900.0, V_cyto_lo),
    ]
    results = {}
    for label, Np, d_nm, Vc in configs:
        r_um = 0.5e-3 * d_nm
        V1 = (4.0 / 3.0) * math.pi * r_um**3
        V_cond = Np * V1
        phi = V_cond / Vc
        # Unconditional single-species PPAT steric bound: min(1, rho_max * V_cond / M_PPAT)
        fs_160 = min(1.0, 0.160 * V_cond / m_ppat_only)
        fs_200 = min(1.0, 0.200 * V_cond / m_ppat_only)
        fs_300 = min(1.0, 0.300 * V_cond / m_ppat_only)
        # Conditional fixed-stoichiometry / equal-fraction reference bounds
        f3_200, f3_300 = min(1.0, 0.200 * V_cond / m_eq3), min(1.0, 0.300 * V_cond / m_eq3)
        f6_200, f6_300 = min(1.0, 0.200 * V_cond / m_eq6), min(1.0, 0.300 * V_cond / m_eq6)
        f10_200, f10_300 = min(1.0, 0.200 * V_cond / m_eq10), min(1.0, 0.300 * V_cond / m_eq10)
        f11_200, f11_300 = min(1.0, 0.200 * V_cond / m_all11), min(1.0, 0.300 * V_cond / m_all11)
        results[label] = {
            "phi": phi, "V_cond": V_cond,
            "fs_160": fs_160, "fs_200": fs_200, "fs_300": fs_300,
            "f3_200": f3_200, "f3_300": f3_300,
            "f6_200": f6_200, "f6_300": f6_300,
            "f10_200": f10_200, "f10_300": f10_300,
            "f11_200": f11_200, "f11_300": f11_300,
        }
        print(f"  {label}: phi={phi:.2e} ({phi*100:.4f}%), V_cond={V_cond:.4f} um^3")
        print(f"    UNCONDITIONAL PPAT-only @160/200/300 mg/mL = ({fs_160:.4f}, {fs_200:.4f}, {fs_300:.4f})")
        print(f"    Conditional @200/300: eq3=({f3_200:.4f},{f3_300:.4f}) | eq6=({f6_200:.4f},{f6_300:.4f}) | "
              f"eq10=({f10_200:.4f},{f10_300:.4f}) | equal-frac all11=({f11_200:.4f},{f11_300:.4f})")

    # Verify key assertions (including that PPAT-only reaches 1.0 at nominal 300 mg/mL and upper 160-300 mg/mL!)
    r_lo = results["Endogenous lower (Np=10, d=150nm, f_cyto=0.7)"]
    r_nom = results["Endogenous nom   (Np=20, d=250nm, f_cyto=0.6)"]
    r_hi = results["Endogenous upper (Np=30, d=300nm, f_cyto=0.5)"]
    r_oe = results["Overexpr nom     (Np=150, d=500nm, f_cyto=0.6)"]

    assert 9.0e-6 < r_lo["phi"] < 1.0e-5
    assert 1.0e-4 < r_nom["phi"] < 1.05e-4
    assert 3.1e-4 < r_hi["phi"] < 3.2e-4
    assert abs(r_oe["phi"] / r_nom["phi"] - 60.0) < 0.1

    assert abs(r_lo["fs_200"] - 0.0751) < 0.0002
    assert abs(r_lo["fs_300"] - 0.1126) < 0.0002
    assert abs(r_nom["fs_200"] - 0.6952) < 0.0002
    assert r_nom["fs_300"] == 1.0
    assert r_hi["fs_160"] == 1.0 and r_hi["fs_200"] == 1.0 and r_hi["fs_300"] == 1.0

    # Threshold diameters where single-species PPAT reaches f_PPAT^single = 1
    d_sat_20_200 = 2.0 * ((3.0 * (m_ppat_only / 0.200) / (20.0 * 4.0 * math.pi)))**(1.0 / 3.0) * 1e3
    d_sat_20_300 = 2.0 * ((3.0 * (m_ppat_only / 0.300) / (20.0 * 4.0 * math.pi)))**(1.0 / 3.0) * 1e3
    d_sat_30_200 = 2.0 * ((3.0 * (m_ppat_only / 0.200) / (30.0 * 4.0 * math.pi)))**(1.0 / 3.0) * 1e3
    d_sat_30_300 = 2.0 * ((3.0 * (m_ppat_only / 0.300) / (30.0 * 4.0 * math.pi)))**(1.0 / 3.0) * 1e3
    assert abs(d_sat_20_200 - 282.2) < 0.2
    assert abs(d_sat_20_300 - 246.5) < 0.2
    assert abs(d_sat_30_200 - 246.5) < 0.2
    assert abs(d_sat_30_300 - 215.4) < 0.2
    print(f"  Single-species saturation (f_PPAT^single = 1): d = {d_sat_20_200:.1f} nm (Np=20, 200 mg/mL), "
          f"{d_sat_20_300:.1f} nm (Np=20, 300 mg/mL), {d_sat_30_200:.1f} nm (Np=30, 200 mg/mL), "
          f"{d_sat_30_300:.1f} nm (Np=30, 300 mg/mL).")

    # Interior molarity reference values
    c_eq10_200 = (200.0 / (mw_eq10 * 1e3)) * 1e6
    c_eq6_300 = (300.0 / (mw_eq6 * 1e3)) * 1e6
    c_eq3_300 = (300.0 / (mw_eq3 * 1e3)) * 1e6
    c_gart_pure_300 = (300.0 / (ENZYMES_HELA["GART"][2] * 1e3)) * 1e6
    c_ppat_pure_300 = (300.0 / (ENZYMES_HELA["PPAT"][2] * 1e3)) * 1e6
    assert abs(c_eq10_200 - 262.9) < 0.2
    assert abs(c_eq6_300 - 629.6) < 0.2
    assert abs(c_gart_pure_300 - 2783.7) < 0.5
    assert abs(c_ppat_pure_300 - 5226.7) < 0.5

    return {
        "phi_lo": r_lo["phi"],
        "phi_nom": r_nom["phi"],
        "phi_hi": r_hi["phi"],
        "V_cyto_nom": V_cyto_nom,
        "m_ppat": m_ppat_only,
        "m_eq3": m_eq3,
        "m_eq6": m_eq6,
        "m_eq10": m_eq10,
        "fs_lo_200": r_lo["fs_200"],
        "fs_lo_300": r_lo["fs_300"],
        "fs_nom_200": r_nom["fs_200"],
        "f3_hi_300": r_hi["f3_300"],
        "f6_hi_300": r_hi["f6_300"],
        "f10_nom_200": r_nom["f10_200"],
        "f10_nom_300": r_nom["f10_300"],
        "f10_hi_200": r_hi["f10_200"],
        "f10_hi_300": r_hi["f10_300"],
        "c_eq10_200": c_eq10_200,
        "c_eq6_300": c_eq6_300,
        "c_eq3_300": c_eq3_300,
        "c_gart_pure_300": c_gart_pure_300,
        "c_ppat_pure_300": c_ppat_pure_300,
    }


def verify_pillar2(p1):
    print("\n" + "=" * 78)
    print("SECTION 2: EXACT MASS-ACTION BOUNDS — UNCAPPED & CONDITIONAL ON p_PRPP")
    print("=" * 78)
    # 1. Verify Theorem 2 algebraic identities & inequalities
    for phi in [1e-5, 1e-4, 3e-4, 1e-2]:
        for f_E in [0.05, 0.20, 0.60, 1.0]:
            for sig in [0.005, 0.02, 0.25, 2.0, 20.0]:
                for n in [1.0, 2.0]:
                    assert abs(E_mass_action(f_E, 1.0, phi, sig, n) - 1.0) < 1e-13
                    for pS in [1.5, 2.0, 5.0, 35.0]:
                        val = E_mass_action(f_E, pS, phi, sig, n)
                        ub_tight = 1.0 + f_E * (
                            ((1.0 + sig**n) * pS**n) / ((1.0 - phi + phi * pS)**n + (sig * pS)**n) - 1.0
                        )
                        ub_loose = 1.0 + f_E * (min(pS**n, 1.0 + sig**(-n)) - 1.0)
                        assert val <= ub_tight + 1e-12
                        assert ub_tight <= ub_loose + 1e-12
                    for pS_ex in [0.14, 0.5, 0.8]:
                        if n == 1.0 and f_E >= phi:
                            assert E_mass_action(f_E, pS_ex, phi, sig, n) < 1.0
                    pS = 2.0
                    p_II = 1.0 / (1.0 - phi + phi * pS)
                    p_I = pS * p_II
                    M_I = (1.0 + sig**n) * (p_I**n) / (1.0 + (sig * p_I)**n)
                    M_II = (1.0 + sig**n) * (p_II**n) / (1.0 + (sig * p_II)**n)
                    kap_crit = (1.0 - (1.0 - f_E) * M_II) / (f_E * M_I)
                    assert abs(E_mass_action(f_E, pS, phi, sig, n, kappa=kap_crit) - 1.0) < 1e-12
    print("  [PASS] Theorem 2 identities, tight/loose ceilings, and mobility threshold verified.")

    # 2. Saturated co-substrates check (even at f_E = 1 and full uncorrected buffer ceiling p_S = 35!)
    phi_nom = p1["phi_nom"]
    saturated_steps = [
        ("PPAT (L-Gln)",       17230.0, 750.0),
        ("GARS (Gly)",         3710.0,  200.0),
        ("PFAS (L-Gln)",       17230.0, 189.0),
        ("ADSS2 (L-Asp bulk)", 14920.0, 140.0),
        ("ADSS2 (GTP)",        677.0,   12.0),
        ("IMPDH2 (NAD+)",      502.0,   32.0),
        ("GMPS (ATP)",         4670.0,  132.0),
        ("GMPS (L-Gln)",       17230.0, 406.0),
    ]
    print("  Abundant bulk co-substrates (f_E=1, phi=1.02e-4):")
    for sname, S_uM, Km in saturated_steps:
        sig = S_uM / Km
        e_p2 = E_mass_action(1.0, 2.0, phi_nom, sig, 1.0)
        e_p35 = E_mass_action(1.0, 35.0, phi_nom, sig, 1.0)
        e_inf = 1.0 + 1.0 / sig
        assert e_p35 < 1.065 and e_inf < 1.065
        print(f"    {sname:20s}: sigma={sig:6.2f} | pS=2 -> {e_p2:.4f}x | pS=35 -> {e_p35:.4f}x | ceil(pS->inf)={e_inf:.4f}x")

    # 3. Conditional passive mass-action table over justified p_PRPP range (0.14 to 35, uncorrected buffer)
    sig_lo, sig_nom, sig_hi = 5.0 / 900.0, 9.0 / 480.0, 102.0 / 400.0
    sig_grid = [sig_lo, sig_nom, 30.0 / 480.0, sig_hi]
    phi_grid = [p1["phi_lo"], p1["phi_nom"], p1["phi_hi"]]

    print("  Conditional passive PPAT mass-action gain E_MA(f_PPAT, p_PRPP) across buffer range [0.14, 35]:")
    p_table = [0.14, 0.5, 1.0, 1.2, 1.5, 2.0, 3.0, 5.0, 10.0, 35.0]
    for nH in [1.0, 2.0]:
        print(f"    --- Hill n_H = {int(nH)} ---")
        for pS in p_table:
            e_f1_nom = E_mass_action(1.0, pS, phi_nom, sig_nom, nH)
            e_f1_box = [E_mass_action(1.0, pS, ph, s, nH) for ph in phi_grid for s in sig_grid]
            e_f06_nom = E_mass_action(0.60, pS, phi_nom, sig_nom, nH)
            e_eq10_nom = E_mass_action(p1["f10_hi_300"], pS, phi_nom, sig_nom, nH)
            mob_k4 = E_mass_action(1.0, pS, phi_nom, sig_nom, nH, kappa=0.25)
            mob_k7 = E_mass_action(1.0, pS, phi_nom, sig_nom, nH, kappa=1.0 / 7.0)
            print(f"      p={pS:5.2f}: f=1 nom={e_f1_nom:7.3f} [{min(e_f1_box):6.3f},{max(e_f1_box):7.3f}] | "
                  f"f=0.60 nom={e_f06_nom:6.3f} | eq10(f=0.204)={e_eq10_nom:6.3f} | "
                  f"mob(f=1,k=1/4..1/7)=[{mob_k7:6.3f},{mob_k4:6.3f}]")

    # 4. Deterministic worst-case interval envelopes WITHOUT equimolar cap (f_PPAT up to 1.0) vs eq10
    intervals = [
        ("non_ATPase_phospho_buf [0.14, 1.5]", 0.14, 1.5),
        ("SUMOSIM_p90_buf [0.14, 2.0]",        0.14, 2.0),
        ("polar_subrange [0.5, 2.0]",          0.50, 2.0),
        ("moderate [0.5, 5.0]",                0.50, 5.0),
        ("drug_extrap [0.374, 5.92] (UNMEAS)", P_DRUG_EXTRAP_LO, P_DRUG_EXTRAP_HI),
        ("full_buffer_metab [0.14, 35.0]",     P_METAB_BUF_LO, P_METAB_BUF_HI),
    ]
    print("  Deterministic envelopes across p_PRPP intervals (Uncapped f_PPAT<=1 vs Mob vs Conditional eq10):")
    env = {}
    for name, plo, phi_p in intervals:
        for nH in [1.0, 2.0]:
            vals_u = [E_mass_action(fE, pS, ph, s, nH)
                      for pS in [plo, 1.0, phi_p]
                      for fE in [0.0, p1["fs_lo_200"], p1["fs_nom_200"], 1.0]
                      for ph in phi_grid for s in sig_grid]
            vals_m = [E_mass_action(fE, pS, ph, s, nH, kap)
                      for pS in [plo, 1.0, phi_p]
                      for fE in [p1["fs_lo_200"], p1["fs_nom_200"], 1.0]
                      for ph in phi_grid for s in sig_grid
                      for kap in [1.0 / 7.0, 0.25]]
            vals_eq10 = [E_mass_action(fE, pS, ph, s, nH)
                         for pS in [plo, 1.0, phi_p]
                         for fE in [p1["f10_nom_200"], p1["f10_hi_300"]]
                         for ph in phi_grid for s in sig_grid]
            env[(name, int(nH))] = (min(vals_u), max(vals_u), min(vals_m), max(vals_m), min(vals_eq10), max(vals_eq10))
            print(f"    {name:35s} n={int(nH)}: uncap=[{min(vals_u):6.3f},{max(vals_u):8.3f}] | "
                  f"mob=[{min(vals_m):5.3f},{max(vals_m):7.3f}] | eq10=[{min(vals_eq10):5.3f},{max(vals_eq10):7.3f}]")

    # Key assertions on uncapped ranges (including reviewer's exact check 0.50-1.99 & 0.25-4.00!)
    assert abs(env[("polar_subrange [0.5, 2.0]", 1)][0] - 0.501) < 0.002
    assert abs(env[("polar_subrange [0.5, 2.0]", 1)][1] - 1.989) < 0.002
    assert abs(env[("polar_subrange [0.5, 2.0]", 2)][0] - 0.250) < 0.002
    assert abs(env[("polar_subrange [0.5, 2.0]", 2)][1] - 4.000) < 0.002
    assert abs(env[("non_ATPase_phospho_buf [0.14, 1.5]", 1)][1] - 1.496) < 0.002
    assert abs(env[("non_ATPase_phospho_buf [0.14, 1.5]", 2)][1] - 2.250) < 0.002
    # Mobility penalty keeps E_MA,mob <= 1.000 across ALL p_PRPP <= 2.0 even uncapped!
    assert env[("SUMOSIM_p90_buf [0.14, 2.0]", 1)][3] < 1.0001
    assert env[("SUMOSIM_p90_buf [0.14, 2.0]", 2)][3] < 1.0001
    # Full uncorrected buffer ceiling [0.14, 35] uncapped
    assert abs(env[("full_buffer_metab [0.14, 35.0]", 1)][1] - 29.457) < 0.05
    assert abs(env[("full_buffer_metab [0.14, 35.0]", 2)][1] - 1179.7) < 1.0

    # 5. Exact critical p_PRPP* thresholds to reach intact-cell targets purely by passive partitioning
    print("  Critical p_PRPP* thresholds (phi=1.02e-4, sig_nom=9/480=0.01875):")
    # (a) Per-PPAT A_I = kappa*M_I/M_II in [3.77, 5.17] (Sha 2026 + R=7) AND v_I/v_homo = kappa*M_I
    p_ai_lo_n1 = find_p_crit_AI(3.77, phi_nom, sig_nom, 1.0, 1.0)
    p_ai_hi_n1 = find_p_crit_AI(5.17, phi_nom, sig_nom, 1.0, 1.0)
    p_ai_lo_n2 = find_p_crit_AI(3.77, phi_nom, sig_nom, 2.0, 1.0)
    p_ai_hi_n2 = find_p_crit_AI(5.17, phi_nom, sig_nom, 2.0, 1.0)
    # With mobility penalty kappa=1/4..1/7 (exact A_I = kappa*M_I/M_II vs v_I/v_homo = kappa*M_I)
    p_ai_lo_n1_k4 = find_p_crit_AI(3.77, phi_nom, sig_nom, 1.0, 0.25)
    p_ai_hi_n1_k7 = find_p_crit_AI(5.17, phi_nom, sig_nom, 1.0, 1.0 / 7.0)
    p_vi_hi_n1_k7 = find_p_crit(5.17, 1.0, phi_nom, sig_nom, 1.0, 1.0 / 7.0)
    p_ai_lo_n2_k4 = find_p_crit_AI(3.77, phi_nom, sig_nom, 2.0, 0.25)
    p_ai_hi_n2_k7 = find_p_crit_AI(5.17, phi_nom, sig_nom, 2.0, 1.0 / 7.0)
    # (b) Total cellular gain E_tot = 7.0 at f_PPAT = 1
    p_e7_n1 = find_p_crit(7.0, 1.0, phi_nom, sig_nom, 1.0, 1.0)
    p_e7_n2 = find_p_crit(7.0, 1.0, phi_nom, sig_nom, 2.0, 1.0)
    # (c) Net acceleration threshold E_MA,mob > 1 under kappa=1/4 and 1/7 (f_PPAT=1)
    p_mob1_n1_k4 = find_p_crit(1.0, 1.0, phi_nom, sig_nom, 1.0, 0.25)
    p_mob1_n1_k7 = find_p_crit(1.0, 1.0, phi_nom, sig_nom, 1.0, 1.0 / 7.0)
    p_mob1_n2_k4 = find_p_crit(1.0, 1.0, phi_nom, sig_nom, 2.0, 0.25)
    p_mob1_n2_k7 = find_p_crit(1.0, 1.0, phi_nom, sig_nom, 2.0, 1.0 / 7.0)
    # High-PRPP cancer saturation check: at sig_hi=0.255, n=1, v_I/v_homo = kappa*M_I <= kappa*(1+1/0.255) = 4.92*kappa,
    # so E_tot <= 4.92 (kappa=1) and <= 1.23 (kappa=1/4), making v_I/v_homo = 5.17 (and E_tot = 2.8 at kappa=1/4) IMPOSSIBLE!
    assert find_p_crit(5.17, 1.0, phi_nom, sig_hi, 1.0, 1.0) is None
    assert find_p_crit(2.80, 1.0, phi_nom, sig_hi, 1.0, 0.25) is None
    assert abs(p_ai_lo_n1 - 3.98) < 0.02 and abs(p_ai_hi_n1 - 5.61) < 0.02
    assert abs(p_ai_lo_n2 - 1.94) < 0.02 and abs(p_ai_hi_n2 - 2.28) < 0.02
    assert abs(p_ai_lo_n1_k4 - 20.47) < 0.05 and abs(p_ai_hi_n1_k7 - 104.28) < 0.10
    assert abs(p_vi_hi_n1_k7 - 107.53) < 0.10
    assert abs(p_e7_n1 - 7.89) < 0.02 and abs(p_e7_n2 - 2.65) < 0.02
    assert abs(p_mob1_n1_k4 - 4.24) < 0.02 and abs(p_mob1_n1_k7 - 7.89) < 0.02
    assert abs(p_mob1_n2_k4 - 2.00) < 0.02 and abs(p_mob1_n2_k7 - 2.65) < 0.02
    print(f"    For A_I=3.77-5.17 (kappa=1):   n=1 -> p_PRPP*={p_ai_lo_n1:.2f}-{p_ai_hi_n1:.2f} (v_I/v_homo=5.17 impossible at sig=0.255); "
          f"n=2 -> p_PRPP*={p_ai_lo_n2:.2f}-{p_ai_hi_n2:.2f}")
    print(f"    For A_I=3.77-5.17 (mob 1/4-1/7): n=1 -> p_PRPP*={p_ai_lo_n1_k4:.1f}-{p_ai_hi_n1_k7:.1f} (v_I/v_homo: {p_vi_hi_n1_k7:.1f}); "
          f"n=2 -> p_PRPP*={p_ai_lo_n2_k4:.2f}-{p_ai_hi_n2_k7:.2f}")
    print(f"    For E_tot=7.0 (f=1, kappa=1):  n=1 -> p_PRPP*={p_e7_n1:.2f}; n=2 -> p_PRPP*={p_e7_n2:.2f}")
    print(f"    Break-even E_mob=1 (k=1/4,1/7): n=1 -> p_PRPP*={p_mob1_n1_k4:.2f}, {p_mob1_n1_k7:.2f}; "
          f"n=2 -> p_PRPP*={p_mob1_n2_k4:.2f}, {p_mob1_n2_k7:.2f}")

    # 6. Deterministic Monte Carlo uncertainty propagation (N=20,000, seed=20261228)
    #    Using UNCONDITIONAL single-species steric bound f_PPAT^single = min(1, rho_max*V_cond/M_PPAT)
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
    f_single = np.minimum(1.0, (rho_max / 1000.0) * V_cond / p1["m_ppat"])
    f_unif = rng.uniform(0.0, 1.0, N) * f_single
    f_eq10 = np.minimum(1.0, (rho_max / 1000.0) * V_cond / p1["m_eq10"])
    kap_mc = rng.uniform(1.0 / 7.0, 1.0 / 4.0, N)

    print(f"  Monte Carlo (N={N}, seed=20261228) with UNCONDITIONAL single-species bound:")
    print(f"    phi: median={np.median(phi):.2e}, 90%CI=[{np.percentile(phi,5):.2e}, {np.percentile(phi,95):.2e}]")
    print(f"    f_PPAT^single: median={np.median(f_single):.3f}, 90%CI=[{np.percentile(f_single,5):.3f}, {np.percentile(f_single,95):.3f}], "
          f"P(f_single==1)={np.mean(f_single>=0.9999)*100:.1f}%")
    print(f"    (Conditional eq10 ref: median={np.median(f_eq10):.4f}, 90%CI=[{np.percentile(f_eq10,5):.4f}, {np.percentile(f_eq10,95):.4f}])")

    for p_val in [0.14, 0.5, 1.5, 2.0, 5.0, 10.0, 35.0]:
        for nH in [1.0, 2.0]:
            ev_s = E_mass_action(f_single, p_val, phi, sig, nH)
            ev_u = E_mass_action(f_unif, p_val, phi, sig, nH)
            ev_m = E_mass_action(f_single, p_val, phi, sig, nH, kap_mc)
            print(f"    p_PRPP={p_val:5.2f}, n={int(nH)}: f=f_single med={np.median(ev_s):6.2f} [{np.percentile(ev_s,5):5.2f},{np.percentile(ev_s,95):6.2f}] | "
                  f"f~U[0,f_s] med={np.median(ev_u):5.2f} [{np.percentile(ev_u,5):5.2f},{np.percentile(ev_u,95):6.2f}] | "
                  f"mob(f_s) med={np.median(ev_m):5.2f} [{np.percentile(ev_m,5):5.2f},{np.percentile(ev_m,95):6.2f}]")
            if p_val <= 2.0:
                assert np.percentile(ev_m, 95) < 1.001

    # Peeples & Rosen (2021) intrinsic Km shift mu=3 at p_S=1 (uncapped single-species vs conditional eq10)
    ev_mu3_s = E_mass_action(f_single, 1.0, phi, sig, 1.0, 1.0, 3.0)
    ev_mu3_eq10 = E_mass_action(f_eq10, 1.0, phi, sig, 1.0, 1.0, 3.0)
    e_mu3_f1 = E_mass_action(1.0, 1.0, phi_nom, sig_nom, 1.0, 1.0, 3.0)
    assert abs(e_mu3_f1 - 2.89) < 0.02
    print(f"    Peeples-Rosen mu=3 (p_S=1, n=1): f=1 nom={e_mu3_f1:.2f}x | "
          f"f_single med={np.median(ev_mu3_s):.2f}x 90%CI=[{np.percentile(ev_mu3_s,5):.2f},{np.percentile(ev_mu3_s,95):.2f}] | "
          f"eq10 med={np.median(ev_mu3_eq10):.2f}x 90%CI=[{np.percentile(ev_mu3_eq10,5):.2f},{np.percentile(ev_mu3_eq10,95):.2f}]")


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
    getcontext().prec = 40
    for x_str in ["1e-5", "1e-4", "1e-3", "1e-2", "0.05", "0.1", "0.5", "1", "5", "20", "100"]:
        xd = Decimal(x_str)
        ex, emx = xd.exp(), (-xd).exp()
        gd = xd * (ex + emx) / (ex - emx) - Decimal(1)
        assert (xd * xd) / (Decimal(3) * gd) < Decimal(1) + (xd * xd) / Decimal(15)
    for x_chk in np.logspace(-1.2, 2.0, 200):
        gx_chk = (x_chk / math.tanh(x_chk) - 1.0) if x_chk < 50.0 else (x_chk - 1.0)
        assert x_chk**2 / (3.0 * gx_chk) < 1.0 + x_chk**2 / 15.0

    # 2. 5-PRA hydrolysis rescue — stoichiometry-robust check (eq10@200 through 100% pure GART@300!)
    E_I = p1["c_eq10_200"]  # 262.9 uM reference
    E_GART_cyto = ENZYMES_HELA["GART"][1] * 1e-3 / F_CYTO_NOM  # 3.041 uM
    R_endo = 0.125  # um (d = 250 nm)
    beta_fast = KINETICS["PRA_beta_fast"]
    beta_slow = KINETICS["PRA_beta_slow"]
    print(f"  5-PRA rescue (E_GART_cyto={E_GART_cyto:.2f} uM, R={R_endo*1e3:.0f} nm), global k_GARS-invariant ceilings:")
    for lbl, E_gart_I in [
        ("eq10 @ 200 mg/mL (ref)", E_I),
        ("eq6  @ 300 mg/mL", p1["c_eq6_300"]),
        ("eq3  @ 300 mg/mL", p1["c_eq3_300"]),
        ("100% pure GART @ 300 mg/mL", p1["c_gart_pure_300"]),
    ]:
        k_inv_free = (1.0 / (15.0 * 200.0) + 1.0 / (3.0 * 200.0)) * beta_fast * (R_endo**2) * (E_gart_I / E_GART_cyto - 1.0)
        k_inv_crowd = (1.0 / (15.0 * 30.0) + 1.0 / (3.0 * 200.0)) * beta_fast * (R_endo**2) * (E_gart_I / E_GART_cyto - 1.0)
        print(f"    {lbl:28s} (E_GART_I={E_gart_I:6.1f} uM): gain-1 < {k_inv_free:.5f} (D=200), {k_inv_crowd:.5f} (D=30)")
        assert k_inv_crowd < 0.008  # strictly < 1.008x even for 100% pure GART at 300 mg/mL!

    k_inv_free_ref = (1.0 / (15.0 * 200.0) + 1.0 / (3.0 * 200.0)) * beta_fast * (R_endo**2) * (E_I / E_GART_cyto - 1.0)
    k_inv_crowd_ref = (1.0 / (15.0 * 30.0) + 1.0 / (3.0 * 200.0)) * beta_fast * (R_endo**2) * (E_I / E_GART_cyto - 1.0)
    for k_gars in [0.001, 0.01, 0.05, 0.20, 1.0, 5.0, 50.0, 500.0, 5000.0]:
        r_free = sphere_rd_exact(R_endo, 100.0, k_gars * E_I, k_gars * E_GART_cyto, beta_fast, 200.0, 200.0)
        r_crowd = sphere_rd_exact(R_endo, 100.0, k_gars * E_I, k_gars * E_GART_cyto, beta_fast, 30.0, 200.0)
        assert r_free["gain"] - 1.0 < k_inv_free_ref
        assert r_crowd["gain"] - 1.0 < k_inv_crowd_ref
        if k_gars in (0.01, 0.05, 0.20, 1.0, 5.0):
            eta_homo_slow = (k_gars * E_GART_cyto) / (k_gars * E_GART_cyto + beta_slow)
            print(f"    k_GARS={k_gars:4.2f} uM-1s-1: eta_homo(5s/38s)=({r_free['eta_homo']:.3f},{eta_homo_slow:.3f}) | "
                  f"direct_100%_max(5s/38s)=({1.0/r_free['eta_homo']:.2f}x,{1.0/eta_homo_slow:.2f}x)")

    # Klein 2025 / Castellana 2014 audit
    E_klein = (1.0 / ((0.022**3) * 1e-15 * N_A)) * 1e6  # 155.9 uM
    r_cast = sphere_rd_exact(0.30, 100.0, 1.0 * E_klein, 1.0 * 0.5, 10.0, 100.0, 100.0)
    r_klein_real5pra = sphere_rd_exact(0.30, 100.0, 0.2 * E_klein, 0.2 * E_GART_cyto, beta_fast, 100.0, 100.0)
    assert abs(E_klein - 155.9) < 0.2
    assert r_cast["gain"]**6 > 50.0
    assert r_klein_real5pra["gain"] < 1.01
    print(f"  Klein 2025 / Castellana audit: artificial beta=10 s^-1 -> {r_cast['gain']:.3f}x/step ({r_cast['gain']**6:.1f}x/6 steps), "
          f"measured beta=0.139 s^-1 -> {r_klein_real5pra['gain']:.4f}x.")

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
    print("  Multi-step bare-diffusion 5-step survival P_chain (R=125 nm):")
    for E_lbl, E_use in [("eq10@200 (262.9 uM)", E_I), ("eq6@300 (629.6 uM)", p1["c_eq6_300"])]:
        for D_test in [200.0, 30.0]:
            p_chain = 1.0
            for _sname, kcat_km, E_II in measured_steps[:5]:
                res = sphere_rd_exact(R_endo, 100.0, kcat_km * E_use, kcat_km * E_II, 1e-9, D_test, 200.0)
                p_chain *= res["eta_local"]
            print(f"    {E_lbl:20s}, D_I={D_test:5.1f} um^2/s: P_chain(5 steps) = {p_chain:.2e}")
            assert p_chain < 1e-8

    print("  Critical restricted-exchange thresholds for 80% local retention (f_esc=0.20, R=125 nm, E_I=262.9 uM):")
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
    V_vox = 0.35
    V1_250 = (4.0 / 3.0) * math.pi * (0.125**3)
    V1_300 = (4.0 / 3.0) * math.pi * (0.150**3)
    lb_300_250 = 1.0 + (V_vox / V1_250) * (300.0 - 1.0)
    lb_1000_250 = 1.0 + (V_vox / V1_250) * (1000.0 - 1.0)
    lb_300_300_cons = 1.0 + (0.30 / V1_300) * (300.0 - 1.0)
    assert lb_300_300_cons > 6300.0 and lb_300_250 > 12700.0 and lb_1000_250 > 42700.0

    tau_free = (2.0 / 5.0) * (R_endo**2) / 200.0  # 31.25 us
    V1_L = V1_250 * 1e-15
    c_1e6_mM_250 = (1e6 / (V1_L * N_A)) * 1e3
    c_1e6_mM_500 = (1e6 / ((4.0 / 3.0) * math.pi * 0.250**3 * 1e-15 * N_A)) * 1e3
    # Reference eq10@200 AND stoichiometry-independent 100% pure PPAT@300 ceiling!
    s_vmax_ref = 10.0 * E_I
    s_phys_ref = 5.0 * (9.0 / (480.0 + 9.0)) * E_I
    n_free_vmax_ref = (s_vmax_ref * tau_free) * 1e-6 * V1_L * N_A
    n_free_phys_ref = (s_phys_ref * tau_free) * 1e-6 * V1_L * N_A
    tau_req_ref = (c_1e6_mM_250 * 1e3) / s_vmax_ref
    P_req_ref = R_endo / (3.0 * tau_req_ref)

    s_vmax_pure = 10.0 * p1["c_ppat_pure_300"]
    n_free_vmax_pure = (s_vmax_pure * tau_free) * 1e-6 * V1_L * N_A
    tau_req_pure = (c_1e6_mM_250 * 1e3) / s_vmax_pure
    P_req_pure = R_endo / (3.0 * tau_req_pure)
    assert abs(tau_free * 1e6 - 31.25) < 0.01
    assert n_free_vmax_ref < 0.5 and n_free_vmax_pure < 8.5
    assert abs(c_1e6_mM_250 - 203.0) < 0.5
    print(f"  GCIB-SIMS AICAR bounds: model-free c_I/c_II >= {lb_300_300_cons:.0f} (conservative) "
          f"to {lb_300_250:.0f}-{lb_1000_250:.0f} (d=250nm, E=300-1000)")
    print(f"    Bare diffusion (tau_free={tau_free*1e6:.2f} us): eq10@200 Vmax -> {n_free_vmax_ref:.3f} molec "
          f"(phys {n_free_phys_ref:.5f}, tau_req>={tau_req_ref:.1f} s, P_int<={P_req_ref:.2e} um/s); "
          f"100% pure PPAT@300 ceiling -> {n_free_vmax_pure:.2f} molec (tau_req>={tau_req_pure:.2f} s, P_int<={P_req_pure:.2e} um/s)")

    # 5. ATIC uphill Step 9 equilibrium & exact Theorem 4 local FAICAR retention
    eq_ratio_bulk = KINETICS["ATIC_Keq"] * HORNE1989_10FTHF_TO_THF
    E_ATIC_cyto = ENZYMES_HELA["ATIC"][1] * 1e-3 / F_CYTO_NOM
    Km_FA = KINETICS["ATIC_Ki_FAICAR"]
    assert abs(eq_ratio_bulk - 0.0169) < 0.0002
    print(f"  ATIC uphill Step 9: bulk [FAICAR]/[AICAR]_eq = {eq_ratio_bulk:.4f} (98.3% AICAR):")
    for E_lbl, E_use in [("eq10@200 (262.9 uM)", E_I), ("eq6@300 (629.6 uM)", p1["c_eq6_300"])]:
        k9r_I = (KINETICS["ATIC_kcat_r"] / Km_FA) * E_use
        k9r_II = (KINETICS["ATIC_kcat_r"] / Km_FA) * E_ATIC_cyto
        for k10_cat in [10.0, 15.0, 30.0]:
            k10_I = (k10_cat / Km_FA) * E_use
            k10_II = (k10_cat / Km_FA) * E_ATIC_cyto
            res_fa = sphere_rd_exact(R_endo, 100.0, k9r_I + k10_I, k9r_II + k10_II, 0.0, 200.0, 200.0)
            chi_ret = k10_I / (k9r_I + k10_I)
            chi_free = chi_ret * (1.0 - res_fa["f_esc"])
            boost_local = chi_ret / chi_free
            if E_use == E_I and k10_cat == 15.0:
                assert abs(res_fa["f_esc"] - 0.7129) < 0.002 and abs(boost_local - 3.48) < 0.05
            if k10_cat == 15.0 or E_use == E_I:
                print(f"    {E_lbl:20s}, kcat10={k10_cat:4.1f} s^-1: f_esc={res_fa['f_esc']:.3f}, "
                      f"chi_local: {chi_free:.3f} -> {chi_ret:.3f} ({boost_local:.2f}x)")


def verify_pillar4():
    print("\n" + "=" * 78)
    print("SECTION 4: MITOCHONDRIAL SUBSTRATE SUPPLY & IMP BRANCHPOINT DECOMPOSITION")
    print("=" * 78)
    # 1. Exact two-pool isotope inversion (Theorem 5)
    alpha_asp_lo = (0.43 - 0.30) / (1.0 - 0.30)
    alpha_asp_hi = (0.43 - 0.28) / (1.0 - 0.28)
    alpha_asp_vs_saicar = (0.43 - 0.23) / (1.0 - 0.23)
    alpha_asp_emito60 = (0.43 - 0.29) / (0.60 - 0.29)
    assert 0.185 < alpha_asp_lo < 0.187 and 0.208 < alpha_asp_hi < 0.209
    assert 0.259 < alpha_asp_vs_saicar < 0.261 and 0.450 < alpha_asp_emito60 < 0.453
    print(f"  Two-pool isotope bounds (Theorem 5):")
    print(f"    Asp (43% vs 28-30% bulk, 23% SAICAR): alpha_m >= {alpha_asp_lo*100:.1f}-{alpha_asp_hi*100:.1f}% "
          f"(>= {alpha_asp_vs_saicar*100:.1f}% vs SAICAR; = {alpha_asp_emito60*100:.1f}% if E_mito=60%)")
    print(f"    Formate (+15-20%): alpha_m >= 15.0-20.0% absolute (21.4-40.0% for E_diff=30-50%)")
    print(f"    Gly (+10%):        alpha_m >= 10.0% absolute (14.3-20.0% for E_diff=30-50%)")

    # 2. 40 nm open-cytosol plume audit
    I_tr, D_small, d_um = 1e5, 400.0, 0.040
    dc_open_uM = (I_tr / (2.0 * math.pi * D_small * d_um)) / (N_A * 1e-21)
    assert abs(dc_open_uM - 1.652) < 0.01
    print(f"  40 nm open-cytosol plume (I_tr=10^5/s, D=400 um^2/s): Delta_c_open = {dc_open_uM:.2f} uM")
    for name, c_bulk in [("10-fTHF (3 uM)", 3.0), ("Asp depleted (200 uM)", 200.0),
                         ("Gly replete (3.71 mM)", 3710.0), ("Asp replete (14.92 mM)", 14920.0)]:
        req = 0.25 * c_bulk
        conf = req / dc_open_uM
        print(f"    {name:24s}: required Delta_c = {req:7.2f} uM => lateral confinement >= {conf:6.1f}x")
        if "10-fTHF" in name:
            assert conf < 1.0
        if "replete" in name:
            assert conf > 500.0

    # 3. IMP -> AMP vs GMP branchpoint accounting
    E_ADSS2 = ENZYMES_HELA["ADSS2"][1] * 1e-3 / F_CYTO_NOM
    E_IMPDH1 = ENZYMES_HELA["IMPDH1"][1] * 1e-3 / F_CYTO_NOM
    E_IMPDH2 = ENZYMES_HELA["IMPDH2"][1] * 1e-3 / F_CYTO_NOM
    IMP_bulk, NAD, GTP = METABOLITES_UM["IMP"], METABOLITES_UM["NAD+"], METABOLITES_UM["GTP"]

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
    assert abs(shift_imp_200 - 2.22) < 0.02 and abs(shift_imp_ceil - 2.59) < 0.02
    assert abs(ratio_homo_k1 - 8.69) < 0.1
    assert abs(shift_asp_100 - 2.40) < 0.01 and abs(shift_asp_20 - 8.00) < 0.01
    print(f"  IMP branchpoint: homo GMP/AMP={ratio_homo_k1:.2f}x (kcat_ADSS=1 s^-1) | "
          f"IMP shift={shift_imp_200:.2f}x (200 uM), ceil={shift_imp_ceil:.2f}x | "
          f"Asp rescue=1.01x (replete), {shift_asp_100:.2f}x (100 uM), {shift_asp_20:.2f}x (20 uM)")


def verify_pillar5(p1):
    print("\n" + "=" * 78)
    print("SECTION 5: FLUX CONSERVATION (NO EQUIMOLAR CAP), PASSIVE SHARE & ALLOSTERIC RELIEF")
    print("=" * 78)
    J_cell_50 = 50e-15 / 86400.0 * N_A
    Vmax_PPAT_k5 = ENZYMES_HELA["PPAT"][0] * 5.0
    v_PPAT_9uM = Vmax_PPAT_k5 * (9.0 / (480.0 + 9.0))
    v_PPAT_30uM = Vmax_PPAT_k5 * (30.0 / (480.0 + 30.0))
    print(f"  Cellular demand (50 fmol/24h): {J_cell_50:.2e} molec/s | "
          f"PPAT (kcat=5 s^-1): {v_PPAT_9uM:.2e}/s (9 uM PRPP) to {v_PPAT_30uM:.2e}/s (30 uM PRPP)")

    # 1. Required A_I and implied E_tot at R_ch/diff = 7 across UNCONDITIONAL single-species vs conditional regimes
    cases = [
        ("UNCOND lower endo (Np=10,d=150nm,200mg/mL)",  p1["fs_lo_200"]),
        ("UNCOND lower endo (Np=10,d=150nm,300mg/mL)",  p1["fs_lo_300"]),
        ("UNCOND nom endo   (Np=20,d=250nm,200mg/mL)",  p1["fs_nom_200"]),
        ("UNCOND nom/upper  (250nm@300 / 300nm@160-300)", 1.0000),
        ("Sha 2026 + R=7 low  (E_tot=3.4 => f=0.575)",  0.5750),
        ("Sha 2026 + R=7 high (E_tot=2.8 => f=0.650)",  0.6500),
        ("Pure sequestration  (R=7, A_I=1 => f=0.875)", 0.8750),
        ("Cond. core-3 eq upper (300nm, 300mg/mL)",     p1["f3_hi_300"]),
        ("Cond. core-6 eq upper (300nm, 300mg/mL)",     p1["f6_hi_300"]),
        ("Cond. eq-10 nom-lo (250nm, 200mg/mL)",        p1["f10_nom_200"]),
        ("Cond. eq-10 upper  (300nm, 300mg/mL)",        p1["f10_hi_300"]),
    ]
    print("  Exact flux conservation at R_ch/diff = 7 (A_I_req = 7*(1-f)/f, E_tot = 8*(1-f)):")
    for label, f_p in cases:
        A_req = 7.0 * (1.0 - f_p) / f_p
        E_tot = (1.0 - f_p) * 8.0
        assert abs(E_tot - ((1.0 - f_p) + f_p * A_req)) < 1e-12
        print(f"    {label:46s}: f_PPAT={f_p:.4f} => A_I_req={A_req:6.2f}x, E_tot={E_tot:.2f}x")

    # Verify exact single-species & reconciliation checks
    assert abs(7.0 * (1.0 - p1["fs_nom_200"]) / p1["fs_nom_200"] - 3.07) < 0.02
    assert abs(7.0 * (1.0 - p1["fs_lo_200"]) / p1["fs_lo_200"] - 86.24) < 0.1
    assert abs(7.0 * (1.0 - p1["fs_lo_300"]) / p1["fs_lo_300"] - 55.16) < 0.1
    f_sha_lo, f_sha_hi = 1.0 - 3.4 / 8.0, 1.0 - 2.8 / 8.0
    A_sha_lo, A_sha_hi = 7.0 * (1.0 - f_sha_hi) / f_sha_hi, 7.0 * (1.0 - f_sha_lo) / f_sha_lo
    assert abs(f_sha_lo - 0.575) < 1e-6 and abs(f_sha_hi - 0.650) < 1e-6
    assert abs(A_sha_lo - 3.77) < 0.01 and abs(A_sha_hi - 5.17) < 0.01
    # Note: Sha 2026 reconciliation f_PPAT in [0.575, 0.650] IS sterically feasible even at nominal 250 nm (0.695)!
    assert f_sha_hi < p1["fs_nom_200"]
    print(f"  Sha 2026 + Pareek 2020 reconciliation: f_PPAT={f_sha_lo:.3f}-{f_sha_hi:.3f} "
          f"(sterically feasible at nominal 250 nm: < {p1['fs_nom_200']:.3f}!), A_I={A_sha_lo:.2f}-{A_sha_hi:.2f}x.")

    # 2. Passive co-partitioning share of intact-cell flux (conditional on p_PRPP, uncapped & at f=0.575-0.650)
    phi_nom, sig_nom = p1["phi_nom"], 9.0 / 480.0
    print("  Conditional passive share of intact-cell flux (sig=9/480, kappa=1, exact A_I = M_I/M_II):")
    for pS in [0.14, 0.5, 1.0, 1.5, 2.0, 3.0, 5.0, 10.0, 35.0]:
        for nH in [1.0, 2.0]:
            e_f1 = E_mass_action(1.0, pS, phi_nom, sig_nom, nH)
            e_f65 = E_mass_action(0.650, pS, phi_nom, sig_nom, nH)
            R_f65 = (0.650 / 0.350) * A_I_ratio(pS, phi_nom, sig_nom, nH)
            sh_28 = max(0.0, (e_f65 - 1.0) / 1.8) * 100.0
            sh_70 = max(0.0, (e_f1 - 1.0) / 6.0) * 100.0
            print(f"    p={pS:5.2f}, n={int(nH)}: E(f=0.65)={e_f65:6.2f}x (R={R_f65:6.2f}, {sh_28:5.1f}% of 2.8x excess) | "
                  f"E(f=1)={e_f1:6.2f}x ({sh_70:6.1f}% of 7x excess)")

    # Verify exact match point at p_PRPP = 2.0, n_H = 2, kappa = 1:
    # A_I = M_I/M_II = 3.9958 => f_PPAT = 7/(7 + A_I) = 0.6366 gives R = 7.00 AND E_tot = 2.91x!
    A_I_p2_n2 = A_I_ratio(2.0, phi_nom, sig_nom, 2.0)
    f_match_p2_n2 = 7.0 / (7.0 + A_I_p2_n2)
    E_match_p2_n2 = E_mass_action(f_match_p2_n2, 2.0, phi_nom, sig_nom, 2.0)
    assert abs((f_match_p2_n2 / (1.0 - f_match_p2_n2)) * A_I_p2_n2 - 7.0) < 1e-12
    assert abs(f_match_p2_n2 - 0.637) < 0.002 and abs(E_match_p2_n2 - 2.91) < 0.02
    print(f"    Exact match example (p_PRPP=2.0, n_H=2, kappa=1): f_PPAT={f_match_p2_n2:.3f} gives R=7.00 and E_tot={E_match_p2_n2:.2f}x!")

    # 3. Allosteric PPAT nucleotide-feedback relief using MEASURED buffer nucleotide PCs (Ambadi Thody 2024)
    eps_nuc = (CURTO1998_DEN_ELASTICITIES["IMP"]
               + CURTO1998_DEN_ELASTICITIES["ATP_pool"]
               + CURTO1998_DEN_ELASTICITIES["GTP_pool"])  # -0.51
    assert abs(eps_nuc - (-0.51)) < 1e-12
    b_imp_sumo = THODY2024_MEASURED_BUFFER_PCS["IMP_SUMOSIM"] ** eps_nuc
    b_gmp_sumo = THODY2024_MEASURED_BUFFER_PCS["GMP_SUMOSIM"] ** eps_nuc
    b_amp_sumo = THODY2024_MEASURED_BUFFER_PCS["AMP_SUMOSIM"] ** eps_nuc
    b_p050 = 0.50 ** eps_nuc
    b_gmp_sh3 = THODY2024_MEASURED_BUFFER_PCS["GMP_SH3PRM"] ** eps_nuc
    b_buf_floor = P_METAB_BUF_LO ** eps_nuc
    amp_gmp = METABOLITES_UM["AMP"] + METABOLITES_UM["GMP"]  # 61.0 uM
    mono_di = amp_gmp + METABOLITES_UM["ADP"] + METABOLITES_UM["GDP"]  # 674.5 uM
    comp_mono_1mM = 1.0 + amp_gmp / 1000.0
    comp_mono_05mM = 1.0 + amp_gmp / 500.0
    comp_all_1mM = 1.0 + mono_di / 1000.0
    comp_all_05mM = 1.0 + mono_di / 500.0
    assert abs(b_gmp_sumo - 1.21) < 0.01 and abs(b_amp_sumo - 1.28) < 0.01
    assert abs(b_p050 - 1.424) < 0.005 and abs(b_gmp_sh3 - 2.56) < 0.02 and abs(b_buf_floor - 2.725) < 0.01
    assert abs(comp_mono_1mM - 1.061) < 0.002 and abs(comp_mono_05mM - 1.122) < 0.002
    print(f"  Allosteric PPAT nucleotide-feedback relief (Curto 1998 eps_nuc={eps_nuc:.2f}):")
    print(f"    Measured Thody 2024 buffer PCs: IMP(1.21)->{b_imp_sumo:.2f}x | GMP_SUMOSIM(0.69)->{b_gmp_sumo:.2f}x | "
          f"AMP_SUMOSIM(0.61)->{b_amp_sumo:.2f}x | p=0.50->{b_p050:.2f}x | GMP_SH3PRM(0.16)->{b_gmp_sh3:.2f}x | "
          f"buf floor(0.14)->{b_buf_floor:.2f}x")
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
