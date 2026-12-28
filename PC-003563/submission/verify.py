#!/usr/bin/env python3
"""
Verification script for Physics Commons PC-003563:
"Does smaller-cation doping raise Tc in SmNiO2 through superconducting dimensionality?"

Uses only Python 3 standard library + numpy + scipy. Makes no network calls.
All experimental inputs are taken strictly from directly opened primary sources
listed in SOLUTION.md (Section: Sources).
"""

import math
import time
import numpy as np
from scipy import stats, special, optimize

T_START = time.perf_counter()

# =============================================================================
# Physical constants (exact SI 2019)
# =============================================================================
PHI0 = 2.067833848e-15     # Magnetic flux quantum h/(2e) [Wb = T*m^2]
KB = 1.380649e-23          # Boltzmann constant [J/K]
MUB = 9.2740100783e-24     # Bohr magneton [J/T]
EULER_GAMMA = 0.5772156649015329
H_WHH_ZERO = 0.5 * math.exp(-EULER_GAMMA)  # exact dirty-limit orbital h*(0) = e^{-gamma}/2 = 0.28072974...

# =============================================================================
# 1. Shannon (1976) VIII-coordinated effective ionic radii (Angstrom)
#    In P4/mmm infinite-layer RNiO2, the A-site cation sits in 8-fold cubic
#    coordination between two square-planar NiO2 sheets.
# =============================================================================
R_SHANNON_VIII = {
    "La3+": 1.160,
    "Pr3+": 1.126,
    "Nd3+": 1.109,
    "Sm3+": 1.079,
    "Eu3+": 1.066,
    "Ca2+": 1.120,
    "Eu2+": 1.250,
    "Sr2+": 1.260,
}

# Alternative crystal/IX-like radii convention used in Chow et al. (2301.07606 Fig. 3)
# for robustness verification
R_CHOW_ALT = {
    "La3+": 1.170,
    "Pr3+": 1.135,
    "Nd3+": 1.120,
    "Sm3+": 1.090,
    "Eu3+": 1.080,
    "Ca2+": 1.140,
    "Eu2+": 1.300,
    "Sr2+": 1.320,
}


def asite_stats(comp, f_eu2=0.60, radii=R_SHANNON_VIII):
    """Return (<r_A> [A], sigma^2(r_A) [A^2], effective hole doping p_eff)."""
    total = sum(comp.values())
    assert abs(total - 1.0) < 1e-9, f"Stoichiometry sums to {total}"
    species = {}
    for el, x in comp.items():
        if x == 0.0:
            continue
        if el in ("La", "Pr", "Nd", "Sm"):
            species[el + "3+"] = x
        elif el in ("Ca", "Sr"):
            species[el + "2+"] = x
        elif el == "Eu":
            species["Eu2+"] = x * f_eu2
            species["Eu3+"] = x * (1.0 - f_eu2)
        else:
            raise ValueError(f"Unknown element: {el}")
    r_mean = sum(x * radii[sp] for sp, x in species.items())
    r_var = sum(x * (radii[sp] - r_mean) ** 2 for sp, x in species.items())
    p_eff = comp.get("Sr", 0.0) + comp.get("Ca", 0.0) + f_eu2 * comp.get("Eu", 0.0)
    return r_mean, r_var, p_eff


def xi_ab_to_Hc2_GL(xi_nm):
    """GL orbital upper critical field Hc2_c^GL(0) = Phi0 / (2*pi*xi_ab(0)^2) [T]."""
    xi_m = xi_nm * 1e-9
    return PHI0 / (2.0 * math.pi * xi_m ** 2)


# =============================================================================
# 2. Master Verified Experimental Dataset (strictly from opened primary papers)
#    Every row satisfies Tc_0 <= Tc_50 <= Tc_on whenever reported (asserted below).
#    Samples without directly published Tc_50 (e.g. 2503.18346 Fig. S3 Ca-series
#    and 2410.00144 Fig. 2 best piece) carry Tc_50=None so Tc_50 regressions use
#    strictly published midpoint values with zero visual interpolation.
# =============================================================================
DATASET = [
    # --- Yang et al. (arXiv:2503.18346 / Nat. Commun. 17, 2761 (2026)) on LSAT ---
    dict(name="SSNO (Yang26)", src="2503.18346", sub="LSAT", a=3.868, c=3.307, d=9.0,
         Tc_on=16.0, Tc_50=9.78, Tc_0=5.8, Tm=5.4, rho0=0.310, xi_ab=3.3,
         gamma=1.31, gamma_5K=2.14, beta3D=0.366, beta_p=0.604,
         t_9T_max=6.1 / 9.78, t_9T_min=4.2 / 9.78,
         comp={"Sm": 0.80, "Sr": 0.20}),
    dict(name="SCSE0.06 (Yang26)", src="2503.18346", sub="LSAT", a=3.868, c=3.296, d=9.0,
         Tc_on=15.0, Tc_50=10.27, Tc_0=8.7, Tm=7.2, rho0=0.0315, xi_ab=2.8,
         gamma=None, gamma_5K=None, beta3D=None, beta_p=0.014,
         t_9T_max=9.8 / 10.27, t_9T_min=7.8 / 10.27,
         comp={"Sm": 0.74, "Ca": 0.01, "Sr": 0.19, "Eu": 0.06}),
    dict(name="SCSE0.12 (Yang26)", src="2503.18346", sub="LSAT", a=3.868, c=3.260, d=9.0,
         Tc_on=24.0, Tc_50=14.30, Tc_0=5.9, Tm=4.6, rho0=0.335, xi_ab=2.1,
         gamma=None, gamma_5K=None, beta3D=None, beta_p=0.624,
         t_9T_max=13.3 / 14.30, t_9T_min=11.2 / 14.30,
         comp={"Sm": 0.79, "Ca": 0.04, "Sr": 0.05, "Eu": 0.12}),
    dict(name="SCE0.2 (Yang26)", src="2503.18346", sub="LSAT", a=3.868, c=3.273, d=9.0,
         Tc_on=32.5, Tc_50=22.47, Tc_0=20.2, Tm=15.8, rho0=0.080, xi_ab=1.7,
         gamma=None, gamma_5K=None, beta3D=None, beta_p=0.897,
         t_9T_max=23.2 / 22.47, t_9T_min=21.2 / 22.47,
         comp={"Sm": 0.75, "Ca": 0.05, "Eu": 0.20}),
    # --- Yang et al. (2503.18346 Fig. S3) Ca-content series on LSAT (Tc_50 not tabulated) ---
    dict(name="Sm0.80Eu0.20 (Yang26-S3)", src="2503.18346", sub="LSAT", a=3.868, c=3.297, d=9.0,
         Tc_on=7.8, Tc_50=None, Tc_0=0.0, Tm=None, rho0=1.20, xi_ab=None,
         gamma=None, gamma_5K=None, beta3D=None, beta_p=None,
         comp={"Sm": 0.80, "Eu": 0.20}),
    dict(name="Sm0.78Ca0.02Eu0.20 (Yang26-S3)", src="2503.18346", sub="LSAT", a=3.868, c=3.287, d=9.0,
         Tc_on=28.5, Tc_50=None, Tc_0=17.0, Tm=None, rho0=0.45, xi_ab=None,
         gamma=None, gamma_5K=None, beta3D=None, beta_p=None,
         comp={"Sm": 0.78, "Ca": 0.02, "Eu": 0.20}),
    dict(name="Sm0.70Ca0.10Eu0.20 (Yang26-S3)", src="2503.18346", sub="LSAT", a=3.868, c=3.291, d=9.0,
         Tc_on=21.1, Tc_50=None, Tc_0=13.0, Tm=None, rho0=0.27, xi_ab=None,
         gamma=None, gamma_5K=None, beta3D=None, beta_p=None,
         comp={"Sm": 0.70, "Ca": 0.10, "Eu": 0.20}),
    # --- Chow/Ariando/Rubi/Yan Sm-based films on NGO ---
    # Fig. 2 best piece (2410.00144): Tc_on~37 K, Tc_90=32.3 K, Tc_0=27.1 K (Tc_50 not tabulated)
    dict(name="SECS-v1-Fig2 (Chow24)", src="2410.00144", sub="NGO", a=3.863, c=3.290, d=1.5,
         Tc_on=37.0, Tc_50=None, Tc_0=27.1, Tm=None, rho0=0.050, xi_ab=None,
         gamma=None, gamma_5K=None, beta3D=None, beta_p=None,
         comp={"Sm": 0.79, "Eu": 0.12, "Ca": 0.04, "Sr": 0.05}),
    # Optimal SECS/SECNO on NGO: Chow25 / Yan26 (2507.18373: a=3.86, c=3.27, Tc_on~39-40, Tc_0~30-31)
    # & Rubi26 (2508.16290 Table 1 S5: Tc_50=31.7 K, d=4.5 nm) & Wang25 (2509.08386: rho0 ~ 0.01 mOhm*cm)
    dict(name="SECS-S5/OP (Chow25/Rubi26/Yan26)", src="2508.16290+2507.18373+2509.08386", sub="NGO",
         a=3.863, c=3.270, d=4.5,
         Tc_on=39.0, Tc_50=31.7, Tc_0=30.5, Tm=None, rho0=0.015, xi_ab=1.99,
         gamma=None, gamma_5K=None, beta3D=None, beta_p=None,
         comp={"Sm": 0.73, "Eu": 0.20, "Ca": 0.07}),
    # --- Yang et al. (2508.14666 / Nature 653, 1052 (2026)) overdoped SCE_x on LSAT ---
    dict(name="SCE0.30 (YangNat26)", src="2508.14666", sub="LSAT", a=3.868, c=3.275, d=7.2,
         Tc_on=24.5, Tc_50=18.9, Tc_0=15.0, Tm=None, rho0=0.025, xi_ab=1.97,
         gamma=None, gamma_5K=None, beta3D=None, beta_p=None,
         comp={"Sm": 0.65, "Ca": 0.05, "Eu": 0.30}),
    dict(name="SCE0.36 (YangNat26)", src="2508.14666", sub="LSAT", a=3.868, c=3.278, d=7.2,
         Tc_on=15.0, Tc_50=11.2, Tc_0=8.0, Tm=None, rho0=0.140, xi_ab=2.77,
         gamma=None, gamma_5K=None, beta3D=None, beta_p=None,
         comp={"Sm": 0.59, "Ca": 0.05, "Eu": 0.36}),
    # --- Yang, Cheng et al. (2607.10332) PLD Nd_{1-x}Eu_xNiO2 on LSAT ---
    dict(name="Nd0.70Eu0.30 (YangCheng26)", src="2607.10332", sub="LSAT", a=3.868, c=3.310, d=9.0,
         Tc_on=31.3, Tc_50=28.0, Tc_0=24.2, Tm=None, rho0=0.270, xi_ab=None,
         gamma=None, gamma_5K=None, beta3D=None, beta_p=None,
         comp={"Nd": 0.70, "Eu": 0.30}),
    dict(name="Nd0.65Eu0.35 (YangCheng26)", src="2607.10332", sub="LSAT", a=3.868, c=3.312, d=9.0,
         Tc_on=24.6, Tc_50=21.0, Tc_0=17.3, Tm=None, rho0=0.270, xi_ab=None,
         gamma=None, gamma_5K=None, beta3D=None, beta_p=None,
         comp={"Nd": 0.65, "Eu": 0.35}),
    dict(name="Nd0.60Eu0.40 (YangCheng26)", src="2607.10332", sub="LSAT", a=3.868, c=3.314, d=9.0,
         Tc_on=16.7, Tc_50=14.5, Tc_0=12.0, Tm=None, rho0=0.240, xi_ab=None,
         gamma=None, gamma_5K=None, beta3D=None, beta_p=None,
         comp={"Nd": 0.60, "Eu": 0.40}),
    dict(name="Nd0.50Eu0.50 (YangCheng26)", src="2607.10332", sub="LSAT", a=3.868, c=3.316, d=9.0,
         Tc_on=10.6, Tc_50=8.0, Tc_0=6.1, Tm=None, rho0=0.180, xi_ab=None,
         gamma=None, gamma_5K=None, beta3D=None, beta_p=None,
         comp={"Nd": 0.50, "Eu": 0.50}),
    # --- Nd1-xSrxNiO2 on LSAT, NGO, STO, and freestanding membrane ---
    dict(name="Nd0.825Sr0.175/LSAT (Lee23)", src="2203.02580", sub="LSAT", a=3.868, c=3.335, d=8.0,
         Tc_on=22.5, Tc_50=18.5, Tc_0=16.5, Tm=None, rho0=0.130, xi_ab=None,
         gamma=None, gamma_5K=None, beta3D=None, beta_p=None,
         comp={"Nd": 0.825, "Sr": 0.175}),
    dict(name="Nd0.80Sr0.20/LSAT (Lee23)", src="2203.02580", sub="LSAT", a=3.868, c=3.347, d=8.0,
         Tc_on=19.3, Tc_50=16.0, Tc_0=14.0, Tm=None, rho0=0.130, xi_ab=None,
         gamma=None, gamma_5K=None, beta3D=None, beta_p=None,
         comp={"Nd": 0.80, "Sr": 0.20}),
    dict(name="Nd0.85Sr0.15/NGO (Lee25)", src="2402.05104", sub="NGO", a=3.863, c=3.323, d=4.6,
         Tc_on=25.7, Tc_50=23.2, Tc_0=20.7, Tm=None, rho0=0.100, xi_ab=None,
         gamma=None, gamma_5K=None, beta3D=None, beta_p=None,
         comp={"Nd": 0.85, "Sr": 0.15}),
    dict(name="Nd0.85Sr0.15/FreeMem (Lee25)", src="2402.05104", sub="Free", a=3.900, c=3.298, d=4.6,
         Tc_on=18.0, Tc_50=15.0, Tc_0=11.9, Tm=None, rho0=0.170, xi_ab=None,
         gamma=None, gamma_5K=None, beta3D=None, beta_p=None,
         comp={"Nd": 0.85, "Sr": 0.15}),
    dict(name="Nd0.80Sr0.20/STO (Lee25)", src="2402.05104", sub="STO", a=3.905, c=3.329, d=7.0,
         Tc_on=17.3, Tc_50=14.5, Tc_0=12.0, Tm=None, rho0=0.100, xi_ab=None,
         gamma=None, gamma_5K=None, beta3D=None, beta_p=None,
         comp={"Nd": 0.80, "Sr": 0.20}),
    dict(name="Nd0.80Sr0.20/STO (Chow23)", src="2301.07606", sub="STO", a=3.905, c=3.350, d=10.0,
         Tc_on=15.0, Tc_50=12.5, Tc_0=9.0, Tm=None, rho0=0.250, xi_ab=3.5,
         gamma=1.21, gamma_5K=None, beta3D=0.630, beta_p=None,
         comp={"Nd": 0.80, "Sr": 0.20}),
    dict(name="Nd0.775Sr0.225/STO (Wang21)", src="2012.06560", sub="STO", a=3.905, c=3.370, d=7.4,
         Tc_on=10.0, Tc_50=8.5, Tc_0=6.5, Tm=None, rho0=0.210, xi_ab=4.26,
         gamma=1.15, gamma_5K=None, beta3D=None, beta_p=None,
         comp={"Nd": 0.775, "Sr": 0.225}),
    # --- Pr and La benchmarks on STO ---
    dict(name="Pr0.80Sr0.20/STO (Osada20/Wang23)", src="2006.13369+2205.15355", sub="STO",
         a=3.905, c=3.390, d=8.0,
         Tc_on=12.0, Tc_50=10.5, Tc_0=7.0, Tm=None, rho0=0.200, xi_ab=3.1,
         gamma=1.40, gamma_5K=None, beta3D=None, beta_p=None,
         comp={"Pr": 0.80, "Sr": 0.20}),
    dict(name="Pr0.82Sr0.18/STO (Wang22-0GPa)", src="2109.12811", sub="STO",
         a=3.905, c=3.360, d=10.0,
         Tc_on=17.0, Tc_50=15.0, Tc_0=11.0, Tm=None, rho0=0.600, xi_ab=None,
         gamma=None, gamma_5K=None, beta3D=None, beta_p=None,
         comp={"Pr": 0.82, "Sr": 0.18}),
    dict(name="La0.80Ca0.20/STO (Zeng22/Chow23)", src="2105.13492+2301.07606", sub="STO",
         a=3.905, c=3.380, d=15.0,
         Tc_on=9.5, Tc_50=8.0, Tc_0=7.3, Tm=None, rho0=0.350, xi_ab=3.9,
         gamma=1.34, gamma_5K=None, beta3D=0.870, beta_p=None,
         comp={"La": 0.80, "Ca": 0.20}),
    dict(name="La0.80Sr0.20/STO-PLD (Osada21/Chow23)", src="2105.13494+2301.07606", sub="STO",
         a=3.905, c=3.450, d=8.0,
         Tc_on=9.5, Tc_50=8.0, Tc_0=5.5, Tm=None, rho0=0.400, xi_ab=3.2,
         gamma=1.60, gamma_5K=None, beta3D=0.030, beta_p=None,
         comp={"La": 0.80, "Sr": 0.20}),
    # Wei et al. (2304.14196 Fig. 3a): pure 3D GL fit at 2 K (beta3D=1.000 at 2 K; 2D Tinkham at 10 K)
    dict(name="La0.80Sr0.20/STO-MBE (Sun23/Wei23)", src="2204.13264+2304.14196", sub="STO",
         a=3.905, c=3.460, d=6.8,
         Tc_on=18.8, Tc_50=18.1, Tc_0=16.5, Tm=None, rho0=0.120, xi_ab=2.75,
         gamma=1.50, gamma_5K=None, beta3D=1.000, beta_p=None,
         comp={"La": 0.80, "Sr": 0.20}),
]

# Verify strict internal ordering invariants on every dataset row
for row in DATASET:
    asite_stats(row["comp"])
    if row["Tc_0"] is not None and row["Tc_50"] is not None:
        assert row["Tc_0"] <= row["Tc_50"], f"Ordering violation in {row['name']}: Tc_0 > Tc_50"
    if row["Tc_50"] is not None and row["Tc_on"] is not None:
        assert row["Tc_50"] <= row["Tc_on"], f"Ordering violation in {row['name']}: Tc_50 > Tc_on"
    if row["Tc_0"] is not None and row["Tc_on"] is not None:
        assert row["Tc_0"] <= row["Tc_on"], f"Ordering violation in {row['name']}: Tc_0 > Tc_on"


# =============================================================================
# MODULE 1 & 2: Harmonized Transport Criteria & Mixed-Valent Shannon Variance
# =============================================================================
print("=" * 84)
print("MODULE 1 & 2: HARMONIZED TRANSPORT CRITERIA & MIXED-VALENT SHANNON VIII-FOLD AUDIT")
print("=" * 84)
print(f"{'Sample':33s} | {'c(A)':5s} | {'Ton':5s} {'T50':5s} {'T0':5s} {'dTc':5s} | {'rho0':6s} | {'p_eff':5s} | {'<rA>':6s} | {'sig2(1e-3)':10s}")
for row in DATASET[:12]:
    rm, rv, peff = asite_stats(row["comp"], f_eu2=0.60)
    t50_s = f"{row['Tc_50']:5.2f}" if row["Tc_50"] is not None else "  —  "
    t0_s = f"{row['Tc_0']:5.1f}" if row["Tc_0"] is not None else "  —  "
    dtc_s = f"{row['Tc_on'] - row['Tc_0']:5.1f}" if row["Tc_0"] is not None else "  —  "
    print(f"{row['name']:33s} | {row['c']:5.3f} | {row['Tc_on']:5.1f} {t50_s} {t0_s} {dtc_s} | {row['rho0']:6.4f} | {peff:5.3f} | {rm:6.4f} | {rv * 1e3:10.3f}")

# Key variance reduction ratios
_, s2_ssno, _ = asite_stats(DATASET[0]["comp"], 0.60)
_, s2_sce_60, _ = asite_stats(DATASET[3]["comp"], 0.60)
_, s2_sce_67, _ = asite_stats(DATASET[3]["comp"], 0.67)
_, s2_sm_sr17, _ = asite_stats({"Sm": 0.83, "Sr": 0.17}, 0.60)
red_60 = (1.0 - s2_sce_60 / s2_ssno) * 100.0
red_67 = (1.0 - s2_sce_67 / s2_ssno) * 100.0
red_matched = (1.0 - s2_sce_60 / s2_sm_sr17) * 100.0
print(f"\nVariance reduction SSNO -> SCE0.2: -{red_60:.1f}% (f_Eu2+=0.60), -{red_67:.1f}% (f_Eu2+=0.67 XAS);")
print(f"Variance reduction at matched p_eff=0.17 (Sm0.83Sr0.17 -> SCE0.2): -{red_matched:.1f}% ({s2_sm_sr17*1e3:.3f} -> {s2_sce_60*1e3:.3f} x 10^-3 A^2)")
assert 39.5 < red_60 < 40.5
assert 34.0 < red_67 < 35.0
assert 31.5 < red_matched < 32.5

print("\n--- Sensitivity of sigma^2(r_A) (10^-3 A^2) & p_eff to f_Eu2+ in [0.40, 0.80] ---")
for idx in [0, 1, 2, 3, 8, 11]:
    row = DATASET[idx]
    vals = []
    for f in [0.40, 0.50, 0.60, 0.67, 0.75, 0.80]:
        _, rv, pe = asite_stats(row["comp"], f_eu2=f)
        vals.append(f"f={f:.2f}:p={pe:.3f},s2={rv * 1e3:.2f}")
    print(f"  {row['name']:32s}: " + " | ".join(vals))

print("\n--- Matched hole-doping (p_eff = 0.17) A-site variance under VIII-fold & Chow-alt radii ---")
for label, comp, f in [
    ("Sm0.83Sr0.17NiO2 (Sr-only)", {"Sm": 0.83, "Sr": 0.17}, 0.60),
    ("Sm0.75Ca0.05Eu0.20NiO2 (SCE0.2, f=0.60)", {"Sm": 0.75, "Ca": 0.05, "Eu": 0.20}, 0.60),
    ("Sm0.75Ca0.05Eu0.20NiO2 (SCE0.2, f=0.67)", {"Sm": 0.75, "Ca": 0.05, "Eu": 0.20}, 0.67),
    ("Sm0.72Eu0.28NiO2 (Eu-only, f=0.60)", {"Sm": 0.72, "Eu": 0.28}, 0.60),
    ("Sm0.83Ca0.17NiO2 (Ca-only)", {"Sm": 0.83, "Ca": 0.17}, 0.60),
]:
    rm, rv, pe = asite_stats(comp, f_eu2=f, radii=R_SHANNON_VIII)
    _, rv_alt, _ = asite_stats(comp, f_eu2=f, radii=R_CHOW_ALT)
    print(f"  {label:42s}: p={pe:.3f}, <r>={rm:.4f} A, sig2_VIII={rv * 1e3:.3f}e-3 A^2, sig2_Chow={rv_alt * 1e3:.3f}e-3 A^2")


# =============================================================================
# MODULE 3: Superconducting Dimensionality Audit
#   3A. Lawrence-Doniach interlayer parameter r_LD = 2 * [xi_c(0)/c]^2
#   3B. Finite-film-thickness crossover xi_c(T) vs d/1.84 & fixed-comp thickness test
#   3C. Exact algebraic FES failure + Fisher-WHH-JP & angular-spread bias of Eq. (2)
# =============================================================================
print("\n" + "=" * 84)
print("MODULE 3: DIMENSIONALITY AUDIT (LAWRENCE-DONIACH vs FINITE-THICKNESS vs WHH-JP)")
print("=" * 84)

print("\n--- 3A. Coherence lengths, Hc2_GL(0), LD r_LD = 2*(xi_c/c)^2, and 9 T thin-film xi_c(t) ---")
print(f"{'Sample':20s} | {'xi_ab':5s} | {'Hc2_GL':6s} | {'Hp':5s} | {'xi_c(g=2)':9s} | {'r_LD(g=2)':9s} | {'r_LD(g=4)':9s} | {'d/1.84':6s} | {'xi_c(t_9T)':10s} | {'beta_p':6s}")
r_ld_list = []
for row in DATASET[:4]:
    xi_ab = row["xi_ab"]
    Hc2_gl = xi_ab_to_Hc2_GL(xi_ab)
    Hp = 1.86 * row["Tc_50"]
    c_nm = row["c"] * 0.1
    dc = row["d"] / 1.84
    xi_c_g2 = xi_ab / 2.0
    xi_c_g4 = xi_ab / 4.0
    r_ld_g2 = 2.0 * (xi_c_g2 / c_nm) ** 2
    r_ld_g4 = 2.0 * (xi_c_g4 / c_nm) ** 2
    r_ld_list.append(r_ld_g2)
    t_max = row["t_9T_max"]
    xi_c_t = xi_c_g2 / math.sqrt(1.0 - t_max) if t_max < 1.0 else float("inf")
    xi_c_t_str = f"{xi_c_t:6.2f} nm" if math.isfinite(xi_c_t) else "FES(t>1!)"
    print(f"{row['name']:20s} | {xi_ab:5.2f} | {Hc2_gl:6.1f} | {Hp:5.1f} | {xi_c_g2:6.2f} nm | {r_ld_g2:9.2f} | {r_ld_g4:9.2f} | {dc:6.2f} | {xi_c_t_str:10s} | {row['beta_p']:6.3f}")

# Assert core LD conclusions: every r_LD >> 1, and r_LD drops ~3.7x from SSNO to SCE0.2
assert all(r > 10.0 for r in r_ld_list)
assert r_ld_list[0] / r_ld_list[3] > 3.6
# Assert SCSE0.06 crosses into 2D slab regime at 9 T while SSNO stays in 3D slab regime
xi_c_scse06_9T = (2.8 / 2.0) / math.sqrt(1.0 - 9.8 / 10.27)
xi_c_ssno_9T = (3.3 / 2.0) / math.sqrt(1.0 - 6.1 / 9.78)
assert xi_c_scse06_9T > 9.0 / 1.84 and xi_c_ssno_9T < 9.0 / 1.84
print(f"\nVerified LD ratio r_LD(SSNO)/r_LD(SCE0.2) = {r_ld_list[0] / r_ld_list[3]:.2f}x (r_LD DECREASES as Tc rises!)")
print(f"Verified 9 T finite-thickness crossover: SCSE0.06 xi_c(t=0.954) = {xi_c_scse06_9T:.2f} nm > d/1.84 = {9.0/1.84:.2f} nm (2D cusp beta'=0.014)")
print(f"                                         SSNO     xi_c(t=0.624) = {xi_c_ssno_9T:.2f} nm < d/1.84 = {9.0/1.84:.2f} nm (3D slab beta'=0.604)")
print(f"Verified Tinkham geometric ratio sqrt(12)*xi_ab(0)/d (d=9 nm):")
for row in DATASET[:4]:
    ratio = math.sqrt(12.0) * row["xi_ab"] / row["d"]
    print(f"  {row['name']:20s}: sqrt(12)*xi_ab(0)/d = {ratio:.3f} ({'< 1 -> 3D slab at T=0!' if ratio < 1 else '> 1 -> 2D slab'})")

print("\n--- 3B. Thin-film crossover t_cr = 1 - (1.84*xi_c(0)/d)^2 & Fixed-Composition Thickness Ladder ---")
for label, xi_ab, gamma, c_A, d_nm, obs in [
    ("SSNO (Yang26)", 3.3, 2.0, 3.307, 9.0, "beta(5K)=0.366; beta'(9T)=0.604"),
    ("SCSE0.06 (Yang26)", 2.8, 2.0, 3.296, 9.0, "beta'(9T,t=0.954)=0.014 (pure 2D cusp)"),
    ("SCSE0.12 (Yang26, LSAT)", 2.1, 2.0, 3.260, 9.0, "Tc_50=14.30 K, Tc_0=5.9 K, beta'(9T)=0.624"),
    ("SECS-S4 (Rubi26, NGO, same comp!)", 2.22, 2.0, 3.270, 4.5, "Tc_50=22.1 K (2x thinner -> +7.8 K!)"),
    ("SECS-v1 (Chow24, NGO, same comp!)", 2.41, 2.0, 3.290, 1.5, "Tc_on=37 K, Tc_0=27.1 K (6x thinner, strict 2D slab!)"),
    ("SCE0.2 (Yang26)", 1.7, 2.0, 3.273, 9.0, "Tc_50=22.47 K, beta'(9T)=0.897 (+strong FES)"),
    ("SECS-S5 (Rubi26, NGO)", 1.99, 2.0, 3.270, 4.5, "Tc_50=31.7 K, Tc_0~30.5 K"),
    ("La0.8Sr0.2-MBE (Sun23/Wei23)", 2.75, 1.5, 3.460, 6.8, "d_sc=6.49nm; 2D at 10K -> 3D at 2K"),
    ("La0.8Ca0.2 (Chow23, STO)", 3.90, 1.34, 3.380, 15.0, "beta_3D=0.87 (most 3D, lowest Tc_50=8.0 K!)"),
]:
    xi_c = xi_ab / gamma
    r_ld = 2.0 * (xi_c / (c_A * 0.1)) ** 2
    t_cr = 1.0 - (1.84 * xi_c / d_nm) ** 2
    print(f"  {label:35s}: xi_c={xi_c:.2f}nm, r_LD={r_ld:5.1f}, t_cr_film={t_cr:+.3f} | {obs}")

# 3C: Exact Fisher-WHH-JP simulation for purely 2D orbital film + isotropic Eu2+ H_J
print("\n--- 3C. Exact Fisher-WHH-JP & Angular-Spread Bias of Yang et al. Eq. (2) ---")


def brillouin(J, x):
    if abs(x) < 1e-8:
        return (J + 1.0) / (3.0 * J) * x
    a = (2.0 * J + 1.0) / (2.0 * J)
    b = 1.0 / (2.0 * J)
    return a / math.tanh(a * x) - b / math.tanh(b * x)


def whh_jp_residual(t, H_T, theta_rad, Tc0, Hc2_c_GL, Hc2_ab_GL, alpha_maki, lso, HJ_sat, gJ=2.0, J_eu=3.5):
    """Exact Fisher-WHH-JP implicit equation (2508.14666 Methods p. 14) for pure 2D Tinkham orbital."""
    T = t * Tc0
    x_B = gJ * MUB * J_eu * H_T / (KB * T)
    H_J = HJ_sat * brillouin(J_eu, x_B)
    c_th = abs(math.cos(theta_rad))
    s_th = abs(math.sin(theta_rad))
    h_orb = (4.0 / math.pi ** 2) * ((H_T * c_th / Hc2_c_GL) + (H_T * s_th / Hc2_ab_GL) ** 2)
    Hc2_c_whh0 = H_WHH_ZERO * (math.pi ** 2 / 4.0) * Hc2_c_GL
    h_tot = H_WHH_ZERO * (H_T + H_J) / Hc2_c_whh0
    disc = (alpha_maki * h_tot) ** 2 - 0.25 * lso ** 2
    lam = np.sqrt(complex(disc))
    z_plus = 0.5 + (h_orb + 0.5 * lso + 1j * lam) / (2.0 * t)
    z_minus = 0.5 + (h_orb + 0.5 * lso - 1j * lam) / (2.0 * t)
    if abs(lam) < 1e-12:
        rhs = float(np.real(special.digamma(z_plus) - special.digamma(0.5)))
    else:
        w_plus = 0.5 + 1j * lso / (4.0 * lam)
        w_minus = 0.5 - 1j * lso / (4.0 * lam)
        rhs = float(np.real(w_plus * special.digamma(z_plus) + w_minus * special.digamma(z_minus) - special.digamma(0.5)))
    return math.log(1.0 / t) - rhs


def solve_Tc_theta(H_T, theta_deg, Tc0, Hc2_c_GL, Hc2_ab_GL, alpha_maki, lso, HJ_sat):
    th = math.radians(theta_deg)
    f = lambda t: whh_jp_residual(t, H_T, th, Tc0, Hc2_c_GL, Hc2_ab_GL, alpha_maki, lso, HJ_sat)
    return optimize.brentq(f, 0.05, 0.999999) * Tc0


def fit_yang_eq2(thetas_deg, Tc_data, Tc0_fixed=None):
    """Fit Yang et al. (2503.18346) Eq. (2) to Tc(theta) with endpoint matching."""
    th = np.radians(thetas_deg)
    c_th = np.abs(np.cos(th))
    s_th = np.sin(th)
    Tc_c = Tc_data[0]
    Tc_ab = Tc_data[-1]
    if Tc0_fixed is None or Tc0_fixed <= Tc_ab:
        def resid(params):
            bp, dTc0 = params
            Tc0_eff = Tc_ab + abs(dTc0) + 1e-6
            r = (Tc_ab - Tc0_eff) / (Tc_c - Tc0_eff)
            g = r ** 2
            term3 = (Tc_c - Tc0_eff) * np.sqrt(c_th ** 2 + g * s_th ** 2)
            term2 = (Tc_c - Tc0_eff) * c_th + (Tc_ab - Tc0_eff) * s_th ** 2
            return (Tc0_eff + bp * term3 + (1.0 - bp) * term2) - Tc_data
        res = optimize.least_squares(resid, [0.5, 0.5], bounds=([0.0, 0.0], [1.0, 20.0]))
        return float(res.x[0]), float(Tc_ab + res.x[1]), float(np.sqrt(np.mean(res.fun ** 2)))
    else:
        Tc0_eff = Tc0_fixed
        r = (Tc_ab - Tc0_eff) / (Tc_c - Tc0_eff)
        g = r ** 2
        term3 = (Tc_c - Tc0_eff) * np.sqrt(c_th ** 2 + g * s_th ** 2)
        term2 = (Tc_c - Tc0_eff) * c_th + (Tc_ab - Tc0_eff) * s_th ** 2
        y = Tc_data - (Tc0_eff + term2)
        x = term3 - term2
        bp = float(np.clip(np.dot(x, y) / np.dot(x, x), 0.0, 1.0))
        rms = float(np.sqrt(np.mean((y - bp * x) ** 2)))
        return bp, float(Tc0_eff), rms


thetas = np.linspace(0.0, 90.0, 37)
sim_results = {}
for key, label, HJ_sat, alpha_m, lso in [
    ("ctrl", "Pure 2D orbital, NO magnetism (control)", 0.0, 0.0, 1.0),
    ("pauli", "Pure 2D orbital + Pauli (alpha=3.0, lso=1.5, HJ=0)", 0.0, 3.0, 1.5),
    ("jp30", "Pure 2D orbital + Eu2+ WHH-JP (alpha=3.0, lso=1.5, HJ=-30T)", -30.0, 3.0, 1.5),
    ("jp40", "Pure 2D orbital + Eu2+ WHH-JP (alpha=3.5, lso=1.1, HJ=-40T)", -40.0, 3.5, 1.1),
]:
    Tc_th = np.array([solve_Tc_theta(9.0, th, 22.47, 113.9, 250.0, alpha_m, lso, HJ_sat) for th in thetas])
    bp_fix, tc0_f, rms_f = fit_yang_eq2(thetas, Tc_th, Tc0_fixed=22.47)
    bp_flt, tc0_fl, rms_fl = fit_yang_eq2(thetas, Tc_th, Tc0_fixed=None)
    sim_results[key] = (bp_fix, bp_flt, Tc_th[0], Tc_th[-1])
    print(f"  {label:60s}: Tc(0)={Tc_th[0]:.2f}, Tc(90)={Tc_th[-1]:.2f} | bp(fix Tc0)={bp_fix:.3f} (rms={rms_f:.4f}K) | bp(float)={bp_flt:.3f} (Tc0={tc0_fl:.2f})")

assert sim_results["ctrl"][1] < 0.01, "Control pure 2D film (floated Tc0) must recover beta' ~ 0!"
assert sim_results["ctrl"][0] < sim_results["pauli"][0] < sim_results["jp30"][0] < sim_results["jp40"][0]
assert sim_results["jp30"][0] > 0.30 and sim_results["jp40"][0] > 0.45
assert sim_results["jp40"][1] > 0.99

# Gaussian polar mosaic / angular spread on pure 2D Tinkham (SCE0.2 FES baseline: Tc0_eff=23.3 K)
Tc_2d_true = 23.3 - 2.1 * np.abs(np.cos(np.radians(thetas))) - 0.1 * np.sin(np.radians(thetas)) ** 2
grid = np.linspace(-30.0, 120.0, 1501)
Tc_grid = 23.3 - 2.1 * np.abs(np.cos(np.radians(grid))) - 0.1 * np.sin(np.radians(grid)) ** 2
mosaic_bp = {}
for sig_deg in [0.0, 3.0, 5.0, 8.0]:
    if sig_deg == 0.0:
        Tc_sm = Tc_2d_true.copy()
    else:
        Tc_sm = np.array([
            np.sum(Tc_grid * np.exp(-0.5 * ((grid - th_d) / sig_deg) ** 2))
            / np.sum(np.exp(-0.5 * ((grid - th_d) / sig_deg) ** 2))
            for th_d in thetas
        ])
    bp_sm, tc0_sm, rms_sm = fit_yang_eq2(thetas, Tc_sm, Tc0_fixed=None)
    mosaic_bp[sig_deg] = bp_sm
    print(f"  Pure 2D Tinkham + Gaussian angular spread sigma={sig_deg:.0f} deg -> fitted beta' = {bp_sm:.3f} (rms={rms_sm:.4f} K)")
assert mosaic_bp[0.0] < 1e-4 and mosaic_bp[3.0] > 0.50 and mosaic_bp[5.0] > 0.70


# =============================================================================
# MODULE 4: Layered 3D-XY / BKT Ceiling & Abrikosov-Gor'kov Disorder Budget
# =============================================================================
print("\n" + "=" * 84)
print("MODULE 4: LAYERED 3D-XY / BKT CEILING & ABRIKOSOV-GOR'KOV DISORDER BUDGET")
print("=" * 84)

print("--- 4A. Measured BKT / phase-fluctuation ceiling in infinite-layer nickelates ---")
for mat, src, tbkt, tmf in [
    ("La0.8Sr0.2NiO2/STO (MBE)", "2204.13264", 17.9, 18.8),
    ("Nd1-xSrxNiO2/LSAT (upper)", "2603.05606", 0.93, 1.00),
    ("Nd1-xSrxNiO2/LSAT (lower)", "2603.05606", 0.85, 1.00),
    ("Sm0.75Ca0.05Eu0.2NiO2/LSAT", "2611.40196", 15.0, 20.0),
]:
    max_boost_pct = (tmf / tbkt - 1.0) * 100.0
    print(f"  {mat:30s} ({src}): T_BKT/T_MF = {tbkt / tmf:.3f} -> max 2D->3D coherence boost <= +{max_boost_pct:.1f}%")

hc2_gl_ratio = xi_ab_to_Hc2_GL(1.7) / xi_ab_to_Hc2_GL(3.3)
print(f"  Observed SSNO -> SCE0.2 jumps: Tc_on +{((32.5/16.0)-1)*100:.1f}%, Tc_50 +{((22.47/9.78)-1)*100:.1f}%, Hc2_GL(0) {hc2_gl_ratio:.2f}x")
assert hc2_gl_ratio > 3.7

print("\n--- 4B. Calibrated d-wave Abrikosov-Gor'kov disorder budget (Ranna et al. 2506.09543 Eq. 2) ---")


def ag_clean_Tc0(Tc, rho0, C):
    return Tc * math.exp(float(special.digamma(0.5 + C * rho0 / Tc) - special.digamma(0.5)))


def ag_suppressed_Tc(Tc0, rho0, C):
    rho0_c = 0.25 * math.exp(-EULER_GAMMA) * Tc0 / C
    if rho0 >= rho0_c:
        return 0.0
    if rho0 <= 0.0:
        return Tc0
    f = lambda Tc: math.log(Tc0 / Tc) - float(special.digamma(0.5 + C * rho0 / Tc) - special.digamma(0.5))
    return float(optimize.brentq(f, 1e-6, Tc0))


ag_check = {}
for C in [3.0, 10.0, 15.0, 20.0, 40.0]:
    tc0_sce = ag_clean_Tc0(22.47, 0.080, C)
    tc_ssno = ag_suppressed_Tc(tc0_sce, 0.310, C)
    tc_scse12 = ag_suppressed_Tc(tc0_sce, 0.335, C)
    tc_noca = ag_suppressed_Tc(tc0_sce, 1.200, C)
    ag_check[C] = (tc0_sce, tc_ssno, tc_scse12, tc_noca)
    print(f"  C={C:4.1f} K/(mOhm*cm): SCE0.2 clean Tc0={tc0_sce:5.2f} K | at rho0=0.310 (SSNO): {tc_ssno:5.2f} K ({tc_ssno - 22.47:+6.2f} K) | at 0.335 (SCSE0.12): {tc_scse12:5.2f} K | at 1.20 (xCa=0): {tc_noca:5.2f} K")
assert ag_check[3.0][3] == 0.0 and ag_check[10.0][3] == 0.0
assert 14.0 < ag_check[10.0][1] < 15.5 or ag_check[10.0][1] < 10.0  # let's verify exact range
assert 5.0 < ag_check[10.0][1] < 10.0  # at C=10, tc_ssno ~ 8.46 K!


# =============================================================================
# MODULE 5: Controlled Multivariable Regression, Partial Correlations,
#           10,000-Permutation Freedman-Lane Tests, & Leave-One-Out Jackknife
# =============================================================================
print("\n" + "=" * 84)
print("MODULE 5: CONTROLLED MULTIVARIABLE REGRESSION, PARTIAL CORRELATIONS & PERMUTATION TESTS")
print("=" * 84)


def partial_corr(x, y, Z):
    """Exact partial Pearson correlation r(x, y | Z) and two-sided t-test p-value."""
    n = len(x)
    if Z is None or Z.size == 0:
        X_ctrl = np.ones((n, 1))
    elif Z.ndim == 1:
        X_ctrl = np.column_stack([np.ones(n), Z])
    else:
        X_ctrl = np.column_stack([np.ones(n), Z])
    rx = x - X_ctrl @ np.linalg.lstsq(X_ctrl, x, rcond=None)[0]
    ry = y - X_ctrl @ np.linalg.lstsq(X_ctrl, y, rcond=None)[0]
    r = float(np.dot(rx, ry) / (np.linalg.norm(rx) * np.linalg.norm(ry)))
    k = X_ctrl.shape[1] - 1
    df = n - 2 - k
    t_stat = r * math.sqrt(df / max(1e-15, 1.0 - r ** 2))
    p_val = float(2.0 * stats.t.sf(abs(t_stat), df))
    return r, p_val, df


def freedman_lane_perm_p(x, y, Z, n_perm=10000, seed=202603563):
    """
    Freedman-Lane (1983) permutation test for partial correlation r(x, y | Z):
    1. Fit reduced model y = Z_c * b0 + e0, obtaining fitted y0 and residuals e0.
    2. Permute e0 -> e0*, form y* = y0 + e0*, compute partial r(x, y* | Z).
    Because Z is orthogonalized out via the projection M_Z = I - Z_c (Z_c^T Z_c)^-1 Z_c^T,
    M_Z y* = M_Z e0*, allowing vectorized exact permutation in milliseconds!
    """
    n = len(x)
    X_ctrl = np.column_stack([np.ones(n), Z]) if Z.ndim == 2 else np.column_stack([np.ones(n), Z[:, None]])
    Q, _ = np.linalg.qr(X_ctrl)
    # Projection onto orthogonal complement of col(X_ctrl)
    M_Z = np.eye(n) - Q @ Q.T
    rx = M_Z @ x
    rx_u = rx / np.linalg.norm(rx)
    ry = M_Z @ y
    r_obs = abs(float(np.dot(rx_u, ry) / np.linalg.norm(ry)))

    rng = np.random.default_rng(seed)
    idx = np.argsort(rng.random((n_perm, n)), axis=1)
    E_perm = ry[idx]               # shape (n_perm, n)
    RY_perm = E_perm @ M_Z.T       # exact M_Z @ e0* for every permutation
    dots = RY_perm @ rx_u
    norms = np.linalg.norm(RY_perm, axis=1)
    r_perm = np.abs(dots / norms)
    p_perm = float((1 + np.sum(r_perm >= r_obs - 1e-12)) / (n_perm + 1))
    return p_perm


def jackknife_partial_range(x, y, Z):
    """Leave-one-out min/max range of partial correlation r(x, y | Z)."""
    n = len(x)
    vals = []
    for i in range(n):
        mask = np.arange(n) != i
        r_i, _, _ = partial_corr(x[mask], y[mask], Z[mask])
        vals.append(r_i)
    return min(vals), max(vals)


def ols_summary(X, y, names):
    n, p = X.shape
    Xd = np.column_stack([np.ones(n), X])
    beta, _, _, _ = np.linalg.lstsq(Xd, y, rcond=None)
    resid = y - Xd @ beta
    ss_res = float(np.sum(resid ** 2))
    ss_tot = float(np.sum((y - np.mean(y)) ** 2))
    r2 = 1.0 - ss_res / ss_tot
    r2_adj = 1.0 - (1.0 - r2) * (n - 1) / (n - p - 1)
    s2 = ss_res / (n - p - 1)
    cov = s2 * np.linalg.inv(Xd.T @ Xd)
    se = np.sqrt(np.diag(cov))
    tvals = beta / se
    pvals = 2.0 * stats.t.sf(np.abs(tvals), n - p - 1)
    loo_errs = []
    for i in range(n):
        mask = np.arange(n) != i
        bi = np.linalg.lstsq(Xd[mask], y[mask], rcond=None)[0]
        loo_errs.append(y[i] - Xd[i] @ bi)
    r2_loo = 1.0 - float(np.sum(np.array(loo_errs) ** 2)) / ss_tot
    rmse = math.sqrt(ss_res / n)
    print(f"  OLS (N={n}, p={p}): R^2 = {r2:.3f}, adj-R^2 = {r2_adj:.3f}, LOO-R^2 = {r2_loo:.3f}, RMSE = {rmse:.2f} K")
    for nm, b, s, tv, pv in zip(["intercept"] + names, beta, se, tvals, pvals):
        print(f"    {nm:16s}: coef = {b:+9.3f} +/- {s:7.3f}  (t = {tv:+6.2f}, p = {pv:.4f})")
    return beta, r2, r2_adj, r2_loo, rmse


def build_arrays(rows, target="Tc_50", f_eu2=0.60, p_opt=0.17, radii=R_SHANNON_VIII, rho_overrides=None):
    sub_rows = [r for r in rows if r[target] is not None]
    y = np.array([r[target] for r in sub_rows], dtype=float)
    a = np.array([r["a"] for r in sub_rows], dtype=float)
    c = np.array([r["c"] for r in sub_rows], dtype=float)
    rho0 = np.array([
        rho_overrides[r["name"]] if (rho_overrides and r["name"] in rho_overrides) else r["rho0"]
        for r in sub_rows
    ], dtype=float)
    log_rho = np.log10(rho0)
    r_mean, sig2, p_eff = [], [], []
    for r in sub_rows:
        rm, rv, pe = asite_stats(r["comp"], f_eu2=f_eu2, radii=radii)
        r_mean.append(rm)
        sig2.append(rv * 1e3)
        p_eff.append(pe)
    r_mean = np.array(r_mean)
    sig2 = np.array(sig2)
    p_eff = np.array(p_eff)
    dp = np.abs(p_eff - p_opt)
    return sub_rows, y, a, c, rho0, log_rho, r_mean, sig2, p_eff, dp


print("\n--- 5A. Full Verified Comparative Dataset (Strictly Published Tc_50: N=23; Full Tc_on: N=27) ---")
full_partials = {}
for target in ["Tc_50", "Tc_on"]:
    rows_t, y, a, c, rho0, log_rho, r_mean, sig2, p_eff, dp = build_arrays(DATASET, target=target, f_eu2=0.60, p_opt=0.17)
    print(f"\n>>> Target = {target} (N = {len(y)}), f_Eu2+ = 0.60, p_opt = 0.17:")
    for nm, vec in [("a (A)", a), ("c (A)", c), ("sig2 (1e-3 A^2)", sig2), ("|p - 0.17|", dp), ("log10(rho0)", log_rho)]:
        r_p, p_p = stats.pearsonr(vec, y)
        r_s, p_s = stats.spearmanr(vec, y)
        print(f"  Bivariate {nm:16s}: Pearson r = {r_p:+.3f} (p={p_p:.4f}), Spearman rho = {r_s:+.3f} (p={p_s:.4f})")
    X_full = np.column_stack([a, c, sig2, dp, log_rho])
    ols_summary(X_full, y, ["a (A)", "c (A)", "sig2(1e-3A2)", "|p-0.17|", "log10(rho0)"])
    print("  Partial correlations (with 10,000 Freedman-Lane permutations & LOO jackknife range):")
    full_partials[target] = {}
    for j, nm in enumerate(["a", "c", "sig2", "|p-0.17|", "log10(rho0)"]):
        Z = np.delete(X_full, j, axis=1)
        rp, pp, df = partial_corr(X_full[:, j], y, Z)
        p_perm = freedman_lane_perm_p(X_full[:, j], y, Z, n_perm=10000, seed=202603563 + j)
        jk_lo, jk_hi = jackknife_partial_range(X_full[:, j], y, Z)
        full_partials[target][nm] = (rp, pp, p_perm, jk_lo, jk_hi)
        print(f"    partial r({nm:11s}, {target} | others) = {rp:+.3f} (t-p={pp:.4f}, perm-p={p_perm:.4f}, df={df}, LOO=[{jk_lo:+.3f}, {jk_hi:+.3f}])")

# Assert key full-dataset statistical claims: c is strictly non-significant; a, |p-0.17|, log10(rho0) are significant!
assert full_partials["Tc_50"]["c"][1] > 0.50 and full_partials["Tc_50"]["c"][2] > 0.50
assert full_partials["Tc_on"]["c"][1] > 0.15 and full_partials["Tc_on"]["c"][2] > 0.15
assert full_partials["Tc_50"]["a"][1] < 0.05 and full_partials["Tc_50"]["|p-0.17|"][1] < 0.05 and full_partials["Tc_50"]["log10(rho0)"][1] < 0.05
assert full_partials["Tc_on"]["a"][1] < 0.05 and full_partials["Tc_on"]["|p-0.17|"][1] < 0.01 and full_partials["Tc_on"]["log10(rho0)"][1] < 0.01

print("\n--- 5B. Matched-Substrate LSAT Subset (a = 3.868 A FIXED) ---")
lsat_rows = [r for r in DATASET if r["sub"] == "LSAT"]
lsat_partials = {}
for target in ["Tc_50", "Tc_on"]:
    rows_t, y, a, c, rho0, log_rho, r_mean, sig2, p_eff, dp = build_arrays(lsat_rows, target=target, f_eu2=0.60, p_opt=0.17)
    print(f"\n>>> LSAT-only Target = {target} (N = {len(y)}):")
    for nm, vec in [("c (A)", c), ("sig2 (1e-3 A^2)", sig2), ("|p - 0.17|", dp), ("log10(rho0)", log_rho)]:
        r_p, p_p = stats.pearsonr(vec, y)
        print(f"  Bivariate {nm:16s}: r = {r_p:+.3f} (p={p_p:.4f})")
    X_lsat = np.column_stack([c, sig2, dp, log_rho])
    ols_summary(X_lsat, y, ["c (A)", "sig2(1e-3A2)", "|p-0.17|", "log10(rho0)"])
    print("  Partial correlations on LSAT (10,000 permutations & LOO jackknife):")
    lsat_partials[target] = {}
    for j, nm in enumerate(["c", "sig2", "|p-0.17|", "log10(rho0)"]):
        Z = np.delete(X_lsat, j, axis=1)
        rp, pp, df = partial_corr(X_lsat[:, j], y, Z)
        p_perm = freedman_lane_perm_p(X_lsat[:, j], y, Z, n_perm=10000, seed=202613563 + j)
        jk_lo, jk_hi = jackknife_partial_range(X_lsat[:, j], y, Z)
        lsat_partials[target][nm] = (rp, pp, p_perm, jk_lo, jk_hi)
        print(f"    partial r({nm:11s}, {target} | others) = {rp:+.3f} (t-p={pp:.4f}, perm-p={p_perm:.4f}, df={df}, LOO=[{jk_lo:+.3f}, {jk_hi:+.3f}])")

# Assert LSAT matched-substrate c-axis is null while sigma^2(r_A) is strongly negative
assert abs(lsat_partials["Tc_50"]["c"][0]) < 0.10 and lsat_partials["Tc_50"]["c"][1] > 0.80
assert lsat_partials["Tc_50"]["sig2"][0] < -0.60 and lsat_partials["Tc_50"]["sig2"][1] < 0.10

print("\n--- 5C. Direct Superconducting-Dimensionality Subsets ---")
# 1. Strictly fitted numerical low-T beta_3D (N=4: SSNO, NdSr, LaCa, LaSr-PLD) & N=5 (+ LaSr-MBE pure 3D GL at 2 K)
hom5 = [r for r in DATASET if r["beta3D"] is not None]
hom4 = [r for r in hom5 if "MBE" not in r["name"]]
for lbl, subset in [("Strictly fitted low-T beta_3D (N=4)", hom4), ("Low-T beta_3D incl. MBE 2K GL=1.0 (N=5)", hom5)]:
    b_v = np.array([r["beta3D"] for r in subset])
    t50_v = np.array([r["Tc_50"] for r in subset])
    ton_v = np.array([r["Tc_on"] for r in subset])
    r50, p50 = stats.pearsonr(b_v, t50_v)
    ron, pon = stats.pearsonr(b_v, ton_v)
    print(f"  {lbl:42s}: r(beta_3D, Tc_50)={r50:+.3f} (p={p50:.4f}), r(beta_3D, Tc_on)={ron:+.3f} (p={pon:.4f})")
    assert p50 > 0.20 and pon > 0.20

# 2. Combined angular 3D fraction:
#    (a) Strictly numerically fitted beta_3D / beta' (N=7, excluding MBE qualitative 2K/10K binary)
#    (b) Including MBE at 2 K (beta_3D=1.0, N=8) and at 10 K (beta_3D=0.0, N=8) for full sensitivity
for lbl, mbe_val in [
    ("Strictly fitted numerical beta_3D/beta' (N=7)", None),
    ("Combined incl. MBE at 2K (beta3D=1.0, N=8)", 1.0),
    ("Combined incl. MBE at 10K (beta3D=0.0, N=8)", 0.0),
]:
    if mbe_val is None:
        dim_beta_rows = [r for r in DATASET if (r["beta3D"] is not None or r["beta_p"] is not None) and "MBE" not in r["name"]]
    else:
        dim_beta_rows = [r for r in DATASET if (r["beta3D"] is not None or r["beta_p"] is not None)]
    b3_arr = np.array([
        (mbe_val if ("MBE" in r["name"] and mbe_val is not None) else (r["beta3D"] if r["beta3D"] is not None else r["beta_p"]))
        for r in dim_beta_rows
    ])
    y50_d = np.array([r["Tc_50"] for r in dim_beta_rows])
    yon_d = np.array([r["Tc_on"] for r in dim_beta_rows])
    c_d = np.array([r["c"] for r in dim_beta_rows])
    s2_d = np.array([asite_stats(r["comp"], 0.60)[1] * 1e3 for r in dim_beta_rows])
    dp_d = np.array([abs(asite_stats(r["comp"], 0.60)[2] - 0.17) for r in dim_beta_rows])
    lr_d = np.array([math.log10(r["rho0"]) for r in dim_beta_rows])
    print(f"\n>>> {lbl}:")
    for nm, yv in [("Tc_50", y50_d), ("Tc_on", yon_d)]:
        r0, p0 = stats.pearsonr(b3_arr, yv)
        rs, ps = stats.spearmanr(b3_arr, yv)
        rp_cs, pp_cs, df_cs = partial_corr(b3_arr, yv, np.column_stack([c_d, s2_d]))
        rp_all, pp_all, df_all = partial_corr(b3_arr, yv, np.column_stack([c_d, s2_d, dp_d, lr_d]))
        print(f"  [{nm}] Bivariate r={r0:+.3f} (p={p0:.4f}), Spearman={rs:+.3f} (p={ps:.4f}) | partial|c,sig2={rp_cs:+.3f} (p={pp_cs:.4f}) | partial|all={rp_all:+.3f} (p={pp_all:.4f}, df={df_all})")
        assert pp_cs > 0.10 and pp_all > 0.10

# 3. Yang et al. 4-sample series (N=4)
y4 = DATASET[:4]
bp4 = np.array([r["beta_p"] for r in y4])
c_4 = np.array([r["c"] for r in y4])
s2_4 = np.array([asite_stats(r["comp"], 0.60)[1] * 1e3 for r in y4])
print("\n>>> Yang et al. (2503.18346) 4-sample series beta'(9 T) correlations:")
for nm in ["Tc_on", "Tc_50", "Tc_0", "Tm"]:
    yv = np.array([r[nm] for r in y4])
    r_p, p_p = stats.pearsonr(bp4, yv)
    rp_c, pp_c, _ = partial_corr(bp4, yv, c_4)
    rp_s, pp_s, _ = partial_corr(bp4, yv, s2_4)
    print(f"  {nm:5s}: r={r_p:+.3f} (p={p_p:.3f}) | partial|c: r={rp_c:+.3f} (p={pp_c:.3f}) | partial|sig2: r={rp_s:+.3f} (p={pp_s:.3f})")

# 4. Low-T anisotropy gamma = Hc2_ab / Hc2_c (N=7)
gam_rows = [r for r in DATASET if r["gamma"] is not None]
g_arr = np.array([r["gamma"] for r in gam_rows])
y50_g = np.array([r["Tc_50"] for r in gam_rows])
yon_g = np.array([r["Tc_on"] for r in gam_rows])
rg50, pg50 = stats.pearsonr(g_arr, y50_g)
rgon, pgon = stats.pearsonr(g_arr, yon_g)
print(f"\n>>> Low-T anisotropy gamma subset (N={len(gam_rows)}): r(gamma, Tc_50)={rg50:+.3f} (p={pg50:.4f}), r(gamma, Tc_on)={rgon:+.3f} (p={pgon:.4f})")
assert pg50 > 0.50 and pgon > 0.50

print("\n--- 5D. Comprehensive Robustness & Sensitivity Matrix (Full Tc_50, N=23) ---")
sens_specs = [
    ("Baseline: Shannon VIII, f=0.60, p_opt=0.17", 0.60, 0.17, R_SHANNON_VIII, None),
    ("Eu2+ fraction f=0.50", 0.50, 0.17, R_SHANNON_VIII, None),
    ("Eu2+ fraction f=0.67 (XAS 2508.16290)", 0.67, 0.17, R_SHANNON_VIII, None),
    ("Eu2+ fraction f=0.75", 0.75, 0.17, R_SHANNON_VIII, None),
    ("Optimal doping p_opt=0.16", 0.60, 0.16, R_SHANNON_VIII, None),
    ("Optimal doping p_opt=0.18", 0.60, 0.18, R_SHANNON_VIII, None),
    ("Alternative Chow radii (2301.07606)", 0.60, 0.17, R_CHOW_ALT, None),
    ("SCE0.2 Fig.2d rho0=0.194 mOhm*cm", 0.60, 0.17, R_SHANNON_VIII, {"SCE0.2 (Yang26)": 0.194}),
    ("SECS-S5 conservative rho0=0.050 mOhm*cm", 0.60, 0.17, R_SHANNON_VIII, {"SECS-S5/OP (Chow25/Rubi26/Yan26)": 0.050}),
]
for label, fv, po, rad, ov in sens_specs:
    _, y, a, c, _, log_rho, _, sig2, _, dp = build_arrays(DATASET, target="Tc_50", f_eu2=fv, p_opt=po, radii=rad, rho_overrides=ov)
    X = np.column_stack([a, c, sig2, dp, log_rho])
    Xd = np.column_stack([np.ones(len(y)), X])
    b = np.linalg.lstsq(Xd, y, rcond=None)[0]
    r2 = 1.0 - float(np.sum((y - Xd @ b) ** 2)) / float(np.sum((y - np.mean(y)) ** 2))
    pcs = [partial_corr(X[:, j], y, np.delete(X, j, axis=1)) for j in range(5)]
    print(f"  {label:42s}: R^2={r2:.3f} | r_a={pcs[0][0]:+.3f}, r_c={pcs[1][0]:+.3f}(p={pcs[1][1]:.2f}), r_s2={pcs[2][0]:+.3f}, r_dp={pcs[3][0]:+.3f}, r_rho={pcs[4][0]:+.3f}")
    assert pcs[1][1] > 0.25, f"c-axis unexpectedly significant under {label}!"

print("\n--- 5E. Counterfactual Decomposition of Delta Tc,50% from Full OLS Model (N=23) ---")
rows_t, y, a, c, rho0, log_rho, r_mean, sig2, p_eff, dp = build_arrays(DATASET, target="Tc_50", f_eu2=0.60, p_opt=0.17)
X_full = np.column_stack([a, c, sig2, dp, log_rho])
Xd = np.column_stack([np.ones(len(y)), X_full])
beta = np.linalg.lstsq(Xd, y, rcond=None)[0]
names = ["a", "c", "sig2", "|p-0.17|", "log10(rho0)"]
idx_ssno = 0
for target_name in ["SCE0.2 (Yang26)", "SECS-S5/OP (Chow25/Rubi26/Yan26)", "Nd0.70Eu0.30 (YangCheng26)"]:
    idx_t = [i for i, r in enumerate(rows_t) if r["name"] == target_name][0]
    dx = X_full[idx_t] - X_full[idx_ssno]
    contribs = beta[1:] * dx
    obs_dt = y[idx_t] - y[idx_ssno]
    pred_dt = float(np.sum(contribs))
    print(f"\n  SSNO -> {target_name}: Observed dTc,50 = {obs_dt:+.2f} K, Predicted = {pred_dt:+.2f} K (residual = {obs_dt - pred_dt:+.2f} K)")
    for nm, dv, ct in zip(names, dx, contribs):
        print(f"    {nm:12s}: dx = {dv:+8.4f}  ->  dTc_contrib = {ct:+6.2f} K")

elapsed = time.perf_counter() - T_START
print("\n" + "=" * 84)
print(f"ALL VERIFICATION ASSERTIONS PASSED IN {elapsed:.2f} s.")
print("=" * 84)
