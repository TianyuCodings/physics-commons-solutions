#!/usr/bin/env python3
"""
Verification script for Physics Commons PC-003563 (Revised):
"Does smaller-cation doping raise Tc in SmNiO2 through superconducting dimensionality?"

Uses only Python 3 standard library + numpy + scipy. Makes no network calls and
reads no external files. Every row in FILMS is strictly sourced from a single
primary paper and single film (zero cross-paper splicing). Unmeasured quantities
are recorded as None.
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
H_WHH_ZERO = 0.5 * math.exp(-EULER_GAMMA)  # 0.28072974...

# =============================================================================
# 1. Shannon (1976) VIII-coordinated effective ionic radii (Angstrom)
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
# 2. Strictly Single-Source, Single-Film Audited Dataset (39 entries)
#    - Zero cross-paper splicing: every field is measured/reported on THAT film
#      in THAT single paper, or set to None.
#    - In 2410.00144, c=3.29 A & STEM thickness were measured on
#      Sm0.74Eu0.06Ca0.01Sr0.19NiO2, NOT on the Fig. 3 film
#      Sm0.79Eu0.12Ca0.04Sr0.05NiO2; thus SECS-Fig3 has c=None, d=None, and
#      rho0=0.155 mOhm*cm read directly from Fig. 3.
#    - In 2507.18373 (Yan25), c=3.27 A is cited from Chow et al. (2025) for RIXS
#      r.l.u. indexing rather than measured by XRD on that film, so c=None
#      (c_cited=3.270 is kept separately for explicit sensitivity testing).
#    - Sun23 (2204.13264) and Wei23 (2304.14196) are kept as separate single-
#      paper rows so transport/XRD (Sun23) and pulsed-field Hc2(theta) (Wei23)
#      are never spliced.
# =============================================================================
FILMS = [
    # --- Yang et al. 2503.18346 (LSAT, a=3.868, d=9.0 nm) ---
    dict(name="SSNO (Yang26)", fam="Sm-LSAT", src="2503.18346", sub="LSAT", a=3.868, c=3.307, d=9.0,
         Tc_on=16.0, Tc_50=9.78, Tc_0=5.8, Tm=5.4, rho0=0.310, xi_ab=3.3,
         gamma_obs=1.31, gamma_5K=2.14, beta3D=0.366, beta_p=0.604,
         t_9T_max=6.1 / 9.78, comp={"Sm": 0.80, "Sr": 0.20}),
    dict(name="SCSE0.06 (Yang26)", fam="Sm-LSAT", src="2503.18346", sub="LSAT", a=3.868, c=3.296, d=9.0,
         Tc_on=15.0, Tc_50=10.27, Tc_0=8.7, Tm=7.2, rho0=0.0315, xi_ab=2.8,
         gamma_obs=None, gamma_5K=None, beta3D=None, beta_p=0.014,
         t_9T_max=9.8 / 10.27, comp={"Sm": 0.74, "Ca": 0.01, "Sr": 0.19, "Eu": 0.06}),
    dict(name="SCSE0.12 (Yang26)", fam="Sm-LSAT", src="2503.18346", sub="LSAT", a=3.868, c=3.260, d=9.0,
         Tc_on=24.0, Tc_50=14.30, Tc_0=5.9, Tm=4.6, rho0=0.335, xi_ab=2.1,
         gamma_obs=None, gamma_5K=None, beta3D=None, beta_p=0.624,
         t_9T_max=13.3 / 14.30, comp={"Sm": 0.79, "Ca": 0.04, "Sr": 0.05, "Eu": 0.12}),
    dict(name="SCE0.2 (Yang26)", fam="Sm-LSAT", src="2503.18346", sub="LSAT", a=3.868, c=3.273, d=9.0,
         Tc_on=32.5, Tc_50=22.47, Tc_0=20.2, Tm=15.8, rho0=0.080, xi_ab=1.7,
         gamma_obs=None, gamma_5K=None, beta3D=None, beta_p=0.897,
         t_9T_max=23.2 / 22.47, comp={"Sm": 0.75, "Ca": 0.05, "Eu": 0.20}),
    dict(name="Sm0.80Eu0.20 (Yang26-S3)", fam="Sm-LSAT", src="2503.18346", sub="LSAT", a=3.868, c=3.297, d=9.0,
         Tc_on=7.8, Tc_50=None, Tc_0=0.0, Tm=None, rho0=1.20, xi_ab=None,
         gamma_obs=None, gamma_5K=None, beta3D=None, beta_p=None,
         comp={"Sm": 0.80, "Eu": 0.20}),
    dict(name="Sm0.78Ca0.02Eu0.20 (Yang26-S3)", fam="Sm-LSAT", src="2503.18346", sub="LSAT", a=3.868, c=3.287, d=9.0,
         Tc_on=28.5, Tc_50=None, Tc_0=17.0, Tm=None, rho0=0.45, xi_ab=None,
         gamma_obs=None, gamma_5K=None, beta3D=None, beta_p=None,
         comp={"Sm": 0.78, "Ca": 0.02, "Eu": 0.20}),
    dict(name="Sm0.70Ca0.10Eu0.20 (Yang26-S3)", fam="Sm-LSAT", src="2503.18346", sub="LSAT", a=3.868, c=3.291, d=9.0,
         Tc_on=21.1, Tc_50=None, Tc_0=13.0, Tm=None, rho0=0.27, xi_ab=None,
         gamma_obs=None, gamma_5K=None, beta3D=None, beta_p=None,
         comp={"Sm": 0.70, "Ca": 0.10, "Eu": 0.20}),

    # --- Chow et al. 2410.00144 (NGO, Fig. 3 film: c & STEM d NOT measured on this stoichiometry) ---
    dict(name="SECS-Fig3 (Chow24)", fam="Sm-NGO", src="2410.00144", sub="NGO", a=3.863, c=None, d=None,
         Tc_on=37.0, Tc_50=29.8, Tc_0=27.1, Tm=None, rho0=0.155, xi_ab=None,
         gamma_obs=None, gamma_5K=None, beta3D=None, beta_p=None,
         comp={"Sm": 0.79, "Eu": 0.12, "Ca": 0.04, "Sr": 0.05}),

    # --- Yan et al. 2507.18373 (NGO, OP SECS RIXS film, Fig. 1a: Tc_on~35 K, c cited from Chow25) ---
    dict(name="SECS-OP (Yan25)", fam="Sm-NGO", src="2507.18373", sub="NGO", a=3.863, c=None, c_cited=3.270, d=6.0,
         Tc_on=35.0, Tc_50=31.5, Tc_0=30.0, Tm=None, rho0=0.190, xi_ab=None,
         gamma_obs=None, gamma_5K=None, beta3D=None, beta_p=None,
         comp={"Sm": 0.73, "Eu": 0.20, "Ca": 0.07}),

    # --- Rubi et al. 2508.16290 (NGO, Table 1/2 & ED Figs: XRD c~3.27 on S3 only) ---
    dict(name="SECNO-S1 (Rubi26)", fam="Sm-NGO", src="2508.16290", sub="NGO", a=3.863, c=None, d=6.5,
         Tc_on=15.0, Tc_50=9.6, Tc_0=4.5, Tm=None, rho0=0.073, xi_ab=None,
         gamma_obs=1.67, gamma_5K=None, beta3D=None, beta_p=None,
         comp={"Sm": 0.58, "Eu": 0.35, "Ca": 0.07}),
    dict(name="SECNO-S2 (Rubi26)", fam="Sm-NGO", src="2508.16290", sub="NGO", a=3.863, c=None, d=4.5,
         Tc_on=14.0, Tc_50=11.7, Tc_0=9.5, Tm=None, rho0=0.034, xi_ab=None,
         gamma_obs=1.54, gamma_5K=None, beta3D=None, beta_p=None,
         comp={"Sm": 0.53, "Eu": 0.40, "Ca": 0.07}),
    dict(name="SECNO-S3 (Rubi26)", fam="Sm-NGO", src="2508.16290", sub="NGO", a=3.863, c=3.270, d=6.5,
         Tc_on=22.0, Tc_50=16.8, Tc_0=9.5, Tm=None, rho0=0.220, xi_ab=None,
         gamma_obs=None, gamma_5K=None, beta3D=None, beta_p=None,
         comp={"Sm": 0.53, "Eu": 0.40, "Ca": 0.07}),
    dict(name="SECNO-S4 (Rubi26)", fam="Sm-NGO", src="2508.16290", sub="NGO", a=3.863, c=None, d=4.5,
         Tc_on=28.0, Tc_50=22.1, Tc_0=16.5, Tm=None, rho0=0.240, xi_ab=None,
         gamma_obs=None, gamma_5K=None, beta3D=None, beta_p=None,
         comp={"Sm": 0.79, "Eu": 0.12, "Ca": 0.04, "Sr": 0.05}),
    dict(name="SECNO-S5 (Rubi26)", fam="Sm-NGO", src="2508.16290", sub="NGO", a=3.863, c=None, d=4.5,
         Tc_on=35.0, Tc_50=31.7, Tc_0=30.0, Tm=None, rho0=0.041, xi_ab=None,
         gamma_obs=None, gamma_5K=None, beta3D=None, beta_p=None,
         comp={"Sm": 0.73, "Eu": 0.20, "Ca": 0.07}),

    # --- Yang et al. 2508.14666 (LSAT, Extended Data Table 1 & ED Fig. 2: c not numerically reported) ---
    dict(name="SCE0.30 (YangNat26)", fam="Sm-LSAT", src="2508.14666", sub="LSAT", a=3.868, c=None, d=7.2,
         Tc_on=None, Tc_50=18.9, Tc_0=None, Tm=None, rho0=0.055, xi_ab=None,
         gamma_obs=None, gamma_5K=None, beta3D=None, beta_p=None,
         comp={"Sm": 0.65, "Ca": 0.05, "Eu": 0.30}),
    dict(name="SCE0.33 (YangNat26)", fam="Sm-LSAT", src="2508.14666", sub="LSAT", a=3.868, c=None, d=7.2,
         Tc_on=None, Tc_50=13.6, Tc_0=None, Tm=None, rho0=0.032, xi_ab=None,
         gamma_obs=None, gamma_5K=None, beta3D=None, beta_p=None,
         comp={"Sm": 0.62, "Ca": 0.05, "Eu": 0.33}),
    dict(name="SCE0.36 (YangNat26)", fam="Sm-LSAT", src="2508.14666", sub="LSAT", a=3.868, c=None, d=7.2,
         Tc_on=None, Tc_50=11.2, Tc_0=None, Tm=None, rho0=0.140, xi_ab=None,
         gamma_obs=None, gamma_5K=None, beta3D=None, beta_p=None,
         comp={"Sm": 0.59, "Ca": 0.05, "Eu": 0.36}),
    dict(name="SCE0.38 (YangNat26)", fam="Sm-LSAT", src="2508.14666", sub="LSAT", a=3.868, c=None, d=7.2,
         Tc_on=None, Tc_50=9.0, Tc_0=None, Tm=None, rho0=0.080, xi_ab=None,
         gamma_obs=None, gamma_5K=None, beta3D=None, beta_p=None,
         comp={"Sm": 0.57, "Ca": 0.05, "Eu": 0.38}),
    dict(name="SCE0.40 (YangNat26)", fam="Sm-LSAT", src="2508.14666", sub="LSAT", a=3.868, c=None, d=7.2,
         Tc_on=None, Tc_50=2.4, Tc_0=None, Tm=None, rho0=0.100, xi_ab=None,
         gamma_obs=None, gamma_5K=None, beta3D=None, beta_p=None,
         comp={"Sm": 0.55, "Ca": 0.05, "Eu": 0.40}),

    # --- Yang, Zhao, Cheng et al. 2607.10332 (LSAT, PLD Nd1-xEuxNiO2) ---
    dict(name="Nd0.70Eu0.30 (YangCheng26)", fam="Nd-Eu", src="2607.10332", sub="LSAT", a=3.868, c=3.310, d=9.0,
         Tc_on=31.3, Tc_50=28.0, Tc_0=24.2, Tm=None, rho0=0.270, xi_ab=None,
         gamma_obs=None, gamma_5K=None, beta3D=None, beta_p=None,
         comp={"Nd": 0.70, "Eu": 0.30}),
    dict(name="Nd0.65Eu0.35 (YangCheng26)", fam="Nd-Eu", src="2607.10332", sub="LSAT", a=3.868, c=3.312, d=9.0,
         Tc_on=24.6, Tc_50=21.0, Tc_0=17.3, Tm=None, rho0=0.270, xi_ab=None,
         gamma_obs=None, gamma_5K=None, beta3D=None, beta_p=None,
         comp={"Nd": 0.65, "Eu": 0.35}),
    dict(name="Nd0.60Eu0.40 (YangCheng26)", fam="Nd-Eu", src="2607.10332", sub="LSAT", a=3.868, c=3.314, d=9.0,
         Tc_on=16.7, Tc_50=14.5, Tc_0=12.0, Tm=None, rho0=0.240, xi_ab=None,
         gamma_obs=None, gamma_5K=None, beta3D=None, beta_p=None,
         comp={"Nd": 0.60, "Eu": 0.40}),
    dict(name="Nd0.50Eu0.50 (YangCheng26)", fam="Nd-Eu", src="2607.10332", sub="LSAT", a=3.868, c=3.316, d=9.0,
         Tc_on=10.6, Tc_50=8.0, Tc_0=6.1, Tm=None, rho0=0.180, xi_ab=None,
         gamma_obs=None, gamma_5K=None, beta3D=None, beta_p=None,
         comp={"Nd": 0.50, "Eu": 0.50}),

    # --- Lee et al. 2203.02580 (LSAT, Nd1-xSrxNiO2) ---
    dict(name="Nd0.85Sr0.15/LSAT (Lee23)", fam="Nd-Sr", src="2203.02580", sub="LSAT", a=3.868, c=3.327, d=8.0,
         Tc_on=22.5, Tc_50=19.0, Tc_0=16.5, Tm=None, rho0=0.120, xi_ab=None,
         gamma_obs=None, gamma_5K=None, beta3D=None, beta_p=None,
         comp={"Nd": 0.85, "Sr": 0.15}),
    dict(name="Nd0.825Sr0.175/LSAT (Lee23)", fam="Nd-Sr", src="2203.02580", sub="LSAT", a=3.868, c=3.331, d=8.0,
         Tc_on=22.5, Tc_50=18.5, Tc_0=16.5, Tm=None, rho0=0.130, xi_ab=None,
         gamma_obs=None, gamma_5K=None, beta3D=None, beta_p=None,
         comp={"Nd": 0.825, "Sr": 0.175}),
    dict(name="Nd0.80Sr0.20/LSAT (Lee23)", fam="Nd-Sr", src="2203.02580", sub="LSAT", a=3.868, c=3.335, d=8.0,
         Tc_on=19.3, Tc_50=16.0, Tc_0=14.0, Tm=None, rho0=0.130, xi_ab=None,
         gamma_obs=None, gamma_5K=None, beta3D=None, beta_p=None,
         comp={"Nd": 0.80, "Sr": 0.20}),

    # --- Lee et al. 2402.05104 (NGO, FreeMem, STO) ---
    dict(name="Nd0.85Sr0.15/NGO (Lee25)", fam="Nd-Sr", src="2402.05104", sub="NGO", a=3.863, c=3.323, d=4.6,
         Tc_on=25.7, Tc_50=23.2, Tc_0=20.7, Tm=None, rho0=0.100, xi_ab=None,
         gamma_obs=None, gamma_5K=None, beta3D=None, beta_p=None,
         comp={"Nd": 0.85, "Sr": 0.15}),
    dict(name="Nd0.85Sr0.15/FreeMem (Lee25)", fam="Nd-Sr", src="2402.05104", sub="Free", a=3.900, c=3.298, d=4.6,
         Tc_on=18.0, Tc_50=15.0, Tc_0=11.9, Tm=None, rho0=0.170, xi_ab=None,
         gamma_obs=None, gamma_5K=None, beta3D=None, beta_p=None,
         comp={"Nd": 0.85, "Sr": 0.15}),
    dict(name="Nd0.80Sr0.20/STO (Lee25)", fam="Nd-Sr", src="2402.05104", sub="STO", a=3.905, c=3.329, d=7.0,
         Tc_on=17.3, Tc_50=14.5, Tc_0=12.0, Tm=None, rho0=0.100, xi_ab=None,
         gamma_obs=None, gamma_5K=None, beta3D=None, beta_p=None,
         comp={"Nd": 0.80, "Sr": 0.20}),

    # --- Single-paper STO benchmarks (strictly unspliced) ---
    dict(name="Nd0.775Sr0.225/STO (Wang21)", fam="Nd-Sr", src="2012.06560", sub="STO", a=3.905, c=None, d=7.4,
         Tc_on=10.0, Tc_50=8.5, Tc_0=6.5, Tm=None, rho0=0.200, xi_ab=4.3,
         gamma_obs=1.15, gamma_5K=None, beta3D=None, beta_p=None,
         comp={"Nd": 0.775, "Sr": 0.225}),
    dict(name="Pr0.80Sr0.20/STO (Osada20)", fam="Pr-Sr", src="2006.13369", sub="STO", a=3.905, c=3.390, d=8.0,
         Tc_on=12.0, Tc_50=9.5, Tc_0=7.0, Tm=None, rho0=0.200, xi_ab=None,
         gamma_obs=None, gamma_5K=None, beta3D=None, beta_p=None,
         comp={"Pr": 0.80, "Sr": 0.20}),
    dict(name="Pr0.82Sr0.18/STO (Wang22)", fam="Pr-Sr", src="2109.12811", sub="STO", a=3.905, c=3.360, d=10.0,
         Tc_on=17.0, Tc_50=15.0, Tc_0=11.0, Tm=None, rho0=0.720, xi_ab=None,
         gamma_obs=None, gamma_5K=None, beta3D=None, beta_p=None,
         comp={"Pr": 0.82, "Sr": 0.18}),
    dict(name="La0.77Ca0.23/STO (Zeng22)", fam="La-Ca", src="2105.13492", sub="STO", a=3.905, c=3.380, d=17.0,
         Tc_on=9.5, Tc_50=5.5, Tc_0=3.5, Tm=None, rho0=0.650, xi_ab=4.59,
         gamma_obs=None, gamma_5K=None, beta3D=None, beta_p=None,
         comp={"La": 0.77, "Ca": 0.23}),
    dict(name="La0.80Sr0.20/STO-PLD (Osada21)", fam="La-Sr", src="2105.13494", sub="STO", a=3.905, c=3.450, d=7.0,
         Tc_on=9.0, Tc_50=7.0, Tc_0=5.0, Tm=None, rho0=0.620, xi_ab=None,
         gamma_obs=None, gamma_5K=None, beta3D=None, beta_p=None,
         comp={"La": 0.80, "Sr": 0.20}),
    dict(name="La0.80Sr0.20/STO-MBE (Sun23)", fam="La-Sr", src="2204.13264", sub="STO", a=3.905, c=3.460, d=6.9,
         Tc_on=18.8, Tc_50=18.1, Tc_0=16.5, Tm=None, rho0=0.250, xi_ab=2.75,
         gamma_obs=None, gamma_5K=None, beta3D=None, beta_p=None,
         comp={"La": 0.80, "Sr": 0.20}),
    dict(name="La0.80Sr0.20/STO-MBE (Wei23)", fam="La-Sr", src="2304.14196", sub="STO", a=3.905, c=None, d=6.8,
         Tc_on=18.8, Tc_50=18.1, Tc_0=None, Tm=None, rho0=None, xi_ab=None,
         gamma_obs=1.50, gamma_5K=None, beta3D=1.000, beta_p=None,
         comp={"La": 0.80, "Sr": 0.20}),

    # --- Chow23 (2301.07606) dimensionality-only films (rho0=None, strictly unspliced) ---
    dict(name="Nd0.80Sr0.20/STO (Chow23)", fam="Nd-Sr", src="2301.07606", sub="STO", a=3.905, c=3.350, d=10.0,
         Tc_on=15.0, Tc_50=12.5, Tc_0=None, Tm=None, rho0=None, xi_ab=None,
         gamma_obs=1.21, gamma_5K=None, beta3D=0.630, beta_p=None,
         comp={"Nd": 0.80, "Sr": 0.20}),
    dict(name="La0.80Ca0.20/STO (Chow23)", fam="La-Ca", src="2301.07606", sub="STO", a=3.905, c=3.380, d=15.0,
         Tc_on=None, Tc_50=8.0, Tc_0=None, Tm=None, rho0=None, xi_ab=None,
         gamma_obs=1.34, gamma_5K=None, beta3D=0.870, beta_p=None,
         comp={"La": 0.80, "Ca": 0.20}),
    dict(name="La0.80Sr0.20/STO (Chow23)", fam="La-Sr", src="2301.07606", sub="STO", a=3.905, c=3.460, d=8.0,
         Tc_on=None, Tc_50=8.0, Tc_0=None, Tm=None, rho0=None, xi_ab=None,
         gamma_obs=1.60, gamma_5K=None, beta3D=0.030, beta_p=None,
         comp={"La": 0.80, "Sr": 0.20}),
]

# Verify strict single-source & physical ordering invariants on every row
for row in FILMS:
    assert "+" not in row["src"], f"Spliced source detected in {row['name']}: {row['src']}"
    asite_stats(row["comp"])
    if row["Tc_0"] is not None and row["Tc_50"] is not None:
        assert row["Tc_0"] <= row["Tc_50"], f"Tc_0 > Tc_50 in {row['name']}"
    if row["Tc_50"] is not None and row["Tc_on"] is not None:
        assert row["Tc_50"] <= row["Tc_on"], f"Tc_50 > Tc_on in {row['name']}"
    if row["Tc_0"] is not None and row["Tc_on"] is not None:
        assert row["Tc_0"] <= row["Tc_on"], f"Tc_0 > Tc_on in {row['name']}"


# =============================================================================
# MODULE 1: Harmonized Transport Audit & Mixed-Valent Shannon VIII-Fold Variance
# =============================================================================
print("=" * 88)
print("MODULE 1: SINGLE-SOURCE TRANSPORT AUDIT & MIXED-VALENT SHANNON VIII-FOLD VARIANCE")
print("=" * 88)
print(f"{'Sample':32s} | {'Src':10s} | {'Sub':4s} | {'c(A)':5s} | {'d(nm)':5s} | {'Ton':5s} {'T50':5s} {'T0':5s} | {'rho0':6s} | {'p_eff':5s} | {'sig2':6s}")
for row in FILMS[:15]:
    rm, rv, peff = asite_stats(row["comp"], f_eu2=0.60)
    cs = f"{row['c']:5.3f}" if row["c"] is not None else "  —  "
    ds = f"{row['d']:5.1f}" if row["d"] is not None else "  —  "
    ton = f"{row['Tc_on']:5.1f}" if row["Tc_on"] is not None else "  —  "
    t50 = f"{row['Tc_50']:5.2f}" if row["Tc_50"] is not None else "  —  "
    t0 = f"{row['Tc_0']:5.1f}" if row["Tc_0"] is not None else "  —  "
    r0 = f"{row['rho0']:6.4f}" if row["rho0"] is not None else "  —   "
    print(f"{row['name']:32s} | {row['src']:10s} | {row['sub']:4s} | {cs} | {ds} | {ton} {t50} {t0} | {r0} | {peff:5.3f} | {rv*1e3:6.3f}")

_, s2_ssno, _ = asite_stats(FILMS[0]["comp"], 0.60)
_, s2_sce_60, _ = asite_stats(FILMS[3]["comp"], 0.60)
_, s2_sce_67, _ = asite_stats(FILMS[3]["comp"], 0.67)
_, s2_sm_sr17, _ = asite_stats({"Sm": 0.83, "Sr": 0.17}, 0.60)
_, s2_sm_ca17, _ = asite_stats({"Sm": 0.83, "Ca": 0.17}, 0.60)
red_60 = (1.0 - s2_sce_60 / s2_ssno) * 100.0
red_67 = (1.0 - s2_sce_67 / s2_ssno) * 100.0
red_matched = (1.0 - s2_sce_60 / s2_sm_sr17) * 100.0
red_ca17 = (1.0 - s2_sm_ca17 / s2_sm_sr17) * 100.0
print(f"\nVariance reduction SSNO -> SCE0.2: -{red_60:.1f}% (f=0.60), -{red_67:.1f}% (f=0.67 XAS)")
print(f"Matched p_eff=0.17: Sm0.83Sr0.17 ({s2_sm_sr17*1e3:.3f}) -> SCE0.2 ({s2_sce_60*1e3:.3f}, -{red_matched:.1f}%) -> Sm0.83Ca0.17 ({s2_sm_ca17*1e3:.3f}, -{red_ca17:.1f}%) x10^-3 A^2")
assert 39.5 < red_60 < 40.5 and 34.0 < red_67 < 35.0 and 31.5 < red_matched < 32.5


# =============================================================================
# MODULE 2: Non-Circular Dimensionality Audit
#   2A. Lawrence-Doniach Anisotropy Inversion (no fixed-gamma assumption!)
#       & Non-Circular Thin-Film Crossover Bounds
#   2B. Exact Fisher-WHH-JP & Angular-Spread Bias of Yang et al. Eq. (2)
# =============================================================================
print("\n" + "=" * 88)
print("MODULE 2: NON-CIRCULAR DIMENSIONALITY AUDIT (ANISOTROPY INVERSION & WHH-JP BIAS)")
print("=" * 88)

print("\n--- 2A. Lawrence-Doniach & Thin-Film Anisotropy Inversion for Yang et al. (2503.18346) ---")
print(f"{'Sample':18s} | {'xi_ab':5s} | {'Hc2_GL':6s} | {'c(nm)':6s} | {'gamma_LD(r=1)':13s} | {'t_9T':5s} | {'gamma_film(9T)':14s} | {'beta_p':6s}")
g_ld_vals = []
for row in FILMS[:4]:
    xi_ab = row["xi_ab"]
    Hc2_gl = xi_ab_to_Hc2_GL(xi_ab)
    c_nm = row["c"] * 0.1
    # r_LD = 2 * [xi_ab / (gamma_orb * c)]^2 = 1  ==>  gamma_LD = sqrt(2) * xi_ab / c
    gamma_ld = math.sqrt(2.0) * xi_ab / c_nm
    g_ld_vals.append(gamma_ld)
    t_9t = row["t_9T_max"]
    # Thin-film crossover xi_c(t) = xi_ab / (gamma * sqrt(1 - t)) = d / 1.84
    # ==> 2D slab regime occurs if gamma < gamma_film = 1.84 * xi_ab / (d * sqrt(1 - t))
    if t_9t < 1.0:
        gamma_film = 1.84 * xi_ab / (row["d"] * math.sqrt(1.0 - t_9t))
        gf_str = f"{gamma_film:10.2f}    "
    else:
        gf_str = "FES (t > 1)   "
    print(f"{row['name']:18s} | {xi_ab:5.2f} | {Hc2_gl:6.1f} | {c_nm:6.4f} | {gamma_ld:13.2f} | {t_9t:5.3f} | {gf_str} | {row['beta_p']:6.3f}")

# Exact anisotropy drop factor needed for SCE0.2 to have r_LD(SCE0.2) >= r_LD(SSNO)
req_gamma_drop = (FILMS[0]["xi_ab"] / FILMS[0]["c"]) / (FILMS[3]["xi_ab"] / FILMS[3]["c"])
r_ld_ssno_5K = 2.0 * ((FILMS[0]["xi_ab"] / FILMS[0]["gamma_5K"]) / (FILMS[0]["c"] * 0.1)) ** 2
r_ld_ssno_1p8K = 2.0 * ((FILMS[0]["xi_ab"] / FILMS[0]["gamma_obs"]) / (FILMS[0]["c"] * 0.1)) ** 2
print(f"\nMeasured SSNO anisotropy: gamma(1.8K)={FILMS[0]['gamma_obs']:.2f} (r_LD={r_ld_ssno_1p8K:.1f}), gamma(5K)={FILMS[0]['gamma_5K']:.2f} (r_LD={r_ld_ssno_5K:.1f}); both << gamma_LD={g_ld_vals[0]:.2f}.")
print(f"For r_LD(SCE0.2) >= r_LD(SSNO), orbital anisotropy must drop by >= {req_gamma_drop:.2f}x (e.g., gamma_orb(SCE0.2) <= {FILMS[0]['gamma_5K']/req_gamma_drop:.2f} from 2.14, or <= {FILMS[0]['gamma_obs']/req_gamma_drop:.2f} from 1.31).")
print(f"Without direct orbital gamma_orb measurements on SCSE0.06/SCSE0.12/SCE0.2, LD r_LD changes cannot be determined.")
# Non-circular 9 T thin-film crossover check
g_film_ssno = 1.84 * 3.3 / (9.0 * math.sqrt(1.0 - 6.1 / 9.78))
g_film_scse06 = 1.84 * 2.8 / (9.0 * math.sqrt(1.0 - 9.8 / 10.27))
print(f"Non-circular thin-film 9 T condition: SSNO is 3D slab for any gamma_orb > {g_film_ssno:.2f} (obs 1.31-2.14); SCSE0.06 is 2D slab for any gamma_orb < {g_film_scse06:.2f}.")
assert 14.0 < g_ld_vals[0] < 14.2 and 7.3 < g_ld_vals[3] < 7.4
assert 1.90 < req_gamma_drop < 1.95
assert g_film_ssno < 1.15 and g_film_scse06 > 2.60

# Single-paper thickness control note (Rubi26 S2 vs S3)
print("\nSingle-paper thickness pair in Rubi26 (2508.16290, Sm0.53Eu0.40Ca0.07NiO2/NGO):")
print("  S2 (d=4.5 nm, rho0=0.034 mOhm*cm): Tc_50 = 11.7 K vs S3 (d=6.5 nm, rho0=0.220 mOhm*cm): Tc_50 = 16.8 K.")
print("  (Thicker film has HIGHER Tc despite higher rho0; underscores why cross-lab thickness ladders are invalid.)")

# 2B: Exact Fisher-WHH-JP simulation on strictly 2D Tinkham orbital film
print("\n--- 2B. Exact Fisher-WHH-JP & Angular-Spread Bias of Yang et al. Eq. (2) ---")


def brillouin(J, x):
    if abs(x) < 1e-8:
        return (J + 1.0) / (3.0 * J) * x
    a = (2.0 * J + 1.0) / (2.0 * J)
    b = 1.0 / (2.0 * J)
    return a / math.tanh(a * x) - b / math.tanh(b * x)


def whh_jp_residual(t, H_T, theta_rad, Tc0, Hc2_c_GL, Hc2_ab_GL, alpha_maki, lso, HJ_sat, gJ=2.0, J_eu=3.5):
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
    th = np.radians(thetas_deg)
    c_th = np.abs(np.cos(th))
    s_th = np.sin(th)
    Tc_c, Tc_ab = Tc_data[0], Tc_data[-1]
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
    bp_fix, _, rms_f = fit_yang_eq2(thetas, Tc_th, Tc0_fixed=22.47)
    bp_flt, tc0_fl, _ = fit_yang_eq2(thetas, Tc_th, Tc0_fixed=None)
    sim_results[key] = (bp_fix, bp_flt)
    print(f"  {label:60s}: bp(fix Tc0)={bp_fix:.3f} (rms={rms_f:.4f}K) | bp(float)={bp_flt:.3f} (Tc0={tc0_fl:.2f})")

assert sim_results["ctrl"][1] < 0.01
assert sim_results["jp30"][0] > 0.30 and sim_results["jp40"][0] > 0.45 and sim_results["jp40"][1] > 0.99

Tc_2d_true = 23.3 - 2.1 * np.abs(np.cos(np.radians(thetas))) - 0.1 * np.sin(np.radians(thetas)) ** 2
grid = np.linspace(-30.0, 120.0, 1501)
Tc_grid = 23.3 - 2.1 * np.abs(np.cos(np.radians(grid))) - 0.1 * np.sin(np.radians(grid)) ** 2
for sig_deg in [0.0, 3.0, 5.0, 8.0]:
    if sig_deg == 0.0:
        Tc_sm = Tc_2d_true.copy()
    else:
        Tc_sm = np.array([
            np.sum(Tc_grid * np.exp(-0.5 * ((grid - th_d) / sig_deg) ** 2))
            / np.sum(np.exp(-0.5 * ((grid - th_d) / sig_deg) ** 2))
            for th_d in thetas
        ])
    bp_sm, _, rms_sm = fit_yang_eq2(thetas, Tc_sm, Tc0_fixed=None)
    print(f"  Pure 2D Tinkham + Gaussian angular spread sigma={sig_deg:.0f} deg -> fitted beta' = {bp_sm:.3f} (rms={rms_sm:.4f} K)")


# =============================================================================
# MODULE 3: BKT Phase-Fluctuation Bounds & Calibrated AG Disorder Budget
# =============================================================================
print("\n" + "=" * 88)
print("MODULE 3: BKT PHASE-COHERENCE BOUNDS & CALIBRATED ABRIKOSOV-GOR'KOV DISORDER BUDGET")
print("=" * 88)
for mat, src, tbkt, tmf in [
    ("La0.8Sr0.2NiO2/STO (MBE)", "2204.13264", 17.9, 18.8),
    ("Nd1-xSrxNiO2/LSAT (upper)", "2603.05606", 0.93, 1.00),
    ("Nd1-xSrxNiO2/LSAT (lower)", "2603.05606", 0.85, 1.00),
    ("Sm0.75Ca0.05Eu0.2NiO2/LSAT", "2611.40196", 15.0, 20.0),
    ("Sm0.75Ca0.05Eu0.2NiO2/LSAT (low)", "2611.40196", 11.5, 20.0),
]:
    print(f"  {mat:34s} ({src}): T_BKT/T_MF = {tbkt/tmf:.3f} -> pure phase-fluctuation ceiling <= +{(tmf/tbkt - 1)*100:.1f}%")

hc2_gl_ratio = xi_ab_to_Hc2_GL(1.7) / xi_ab_to_Hc2_GL(3.3)
print(f"  Observed SSNO -> SCE0.2: Tc_on +{((32.5/16.0)-1)*100:.1f}%, Tc_50 +{((22.47/9.78)-1)*100:.1f}%, Hc2_GL(0) {hc2_gl_ratio:.2f}x")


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


print("\nCalibrated d-wave Abrikosov-Gor'kov budget (Ranna et al. 2506.09543 Eq. 2):")
for C in [3.0, 10.0, 15.0, 40.0]:
    tc0_sce = ag_clean_Tc0(22.47, 0.080, C)
    tc_ssno = ag_suppressed_Tc(tc0_sce, 0.310, C)
    tc_scse12 = ag_suppressed_Tc(tc0_sce, 0.335, C)
    tc_noca = ag_suppressed_Tc(tc0_sce, 1.200, C)
    print(f"  C={C:4.1f}: clean Tc0={tc0_sce:5.2f} K | at rho0=0.310 (SSNO): {tc_ssno:5.2f} K ({tc_ssno-22.47:+6.2f} K) | at 0.335 (SCSE0.12): {tc_scse12:5.2f} K | at 1.20 (xCa=0): {tc_noca:5.2f} K")


# =============================================================================
# MODULE 4: Statistical Utilities (Partial r, 95% CI, Perm-p, LOO, Power/MDE)
# =============================================================================
def partial_corr(x, y, Z):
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
    if df > 1:
        z = np.arctanh(np.clip(r, -0.999999, 0.999999))
        se_z = 1.0 / math.sqrt(df - 1)
        ci = (float(math.tanh(z - 1.96 * se_z)), float(math.tanh(z + 1.96 * se_z)))
    else:
        ci = (-1.0, 1.0)
    return r, p_val, df, ci


def freedman_lane_perm_p(x, y, Z, n_perm=10000, seed=202603563):
    n = len(x)
    X_ctrl = np.column_stack([np.ones(n), Z]) if Z.ndim == 2 else np.column_stack([np.ones(n), Z[:, None]])
    Q, _ = np.linalg.qr(X_ctrl)
    M_Z = np.eye(n) - Q @ Q.T
    rx = M_Z @ x
    rx_u = rx / np.linalg.norm(rx)
    ry = M_Z @ y
    r_obs = abs(float(np.dot(rx_u, ry) / np.linalg.norm(ry)))
    rng = np.random.default_rng(seed)
    idx = np.argsort(rng.random((n_perm, n)), axis=1)
    RY_perm = ry[idx] @ M_Z.T
    r_perm = np.abs((RY_perm @ rx_u) / np.linalg.norm(RY_perm, axis=1))
    return float((1 + np.sum(r_perm >= r_obs - 1e-12)) / (n_perm + 1))


def r_crit(df, alpha=0.05):
    tc = float(stats.t.ppf(1.0 - alpha / 2.0, df))
    return tc / math.sqrt(tc ** 2 + df)


def mde_rho(df, alpha=0.05, power=0.80, n_sim=25000, seed=42):
    """Minimum detectable population |rho| achieving 80% power at two-sided alpha=0.05."""
    rc = r_crit(df, alpha)
    n_eff = df + 2
    rng = np.random.default_rng(seed)
    z1_base = rng.standard_normal((n_sim, n_eff))
    z2_base = rng.standard_normal((n_sim, n_eff))
    z1 = z1_base - z1_base.mean(axis=1, keepdims=True)
    n1 = np.sqrt(np.sum(z1 ** 2, axis=1))
    for rho in np.linspace(0.05, 0.995, 190):
        z2 = rho * z1_base + math.sqrt(1.0 - rho ** 2) * z2_base
        z2 = z2 - z2.mean(axis=1, keepdims=True)
        rs = np.sum(z1 * z2, axis=1) / (n1 * np.sqrt(np.sum(z2 ** 2, axis=1)))
        if float(np.mean(np.abs(rs) >= rc)) >= power:
            return rc, float(rho)
    return rc, 1.0


def run_regression(label, rows, target="Tc_50", use_c=True, use_a=True,
                   f_eu2=0.60, p_opt=0.17, radii=R_SHANNON_VIII, use_c_cited=False, perm=True):
    sub = []
    for r in rows:
        c_val = r["c"] if r["c"] is not None else (r.get("c_cited") if use_c_cited else None)
        if r[target] is None or r["rho0"] is None:
            continue
        if use_c and c_val is None:
            continue
        sub.append((r, c_val))
    n = len(sub)
    y = np.array([r[target] for r, _ in sub], dtype=float)
    a = np.array([r["a"] for r, _ in sub], dtype=float)
    c = np.array([cv if cv is not None else np.nan for _, cv in sub], dtype=float)
    lr = np.log10([r["rho0"] for r, _ in sub])
    s2 = np.array([asite_stats(r["comp"], f_eu2, radii)[1] * 1e3 for r, _ in sub])
    dp = np.array([abs(asite_stats(r["comp"], f_eu2, radii)[2] - p_opt) for r, _ in sub])

    cols, names = [], []
    if use_a:
        cols.append(a); names.append("a")
    if use_c:
        cols.append(c); names.append("c")
    cols.extend([s2, dp, lr])
    names.extend(["sig2", "|p-0.17|", "log10(rho0)"])
    X = np.column_stack(cols)
    Xd = np.column_stack([np.ones(n), X])
    beta = np.linalg.lstsq(Xd, y, rcond=None)[0]
    resid = y - Xd @ beta
    ss_res = float(np.sum(resid ** 2))
    ss_tot = float(np.sum((y - y.mean()) ** 2))
    r2 = 1.0 - ss_res / ss_tot
    p = X.shape[1]
    r2_adj = 1.0 - (1.0 - r2) * (n - 1) / (n - p - 1)
    rmse = math.sqrt(ss_res / n)
    loo_err = []
    for i in range(n):
        m = np.arange(n) != i
        bi = np.linalg.lstsq(Xd[m], y[m], rcond=None)[0]
        loo_err.append(y[i] - Xd[i] @ bi)
    r2_loo = 1.0 - float(np.sum(np.array(loo_err) ** 2)) / ss_tot
    print(f"\n>>> {label} (target={target}, N={n}, df={n-p-1}, R^2={r2:.3f}, adj-R^2={r2_adj:.3f}, LOO-R^2={r2_loo:.3f}, RMSE={rmse:.2f} K)")
    out = {}
    for j, nm in enumerate(names):
        Z = np.delete(X, j, axis=1)
        r_p, p_p, df, ci = partial_corr(X[:, j], y, Z)
        p_perm = freedman_lane_perm_p(X[:, j], y, Z, n_perm=10000, seed=202603563 + j) if perm else float("nan")
        loo = []
        for i in range(n):
            m = np.arange(n) != i
            ri, pi, _, _ = partial_corr(X[m, j], y[m], Z[m])
            loo.append((ri, pi, sub[i][0]["name"]))
        worst = max(loo, key=lambda t: t[1])
        r_lo, r_hi = min(t[0] for t in loo), max(t[0] for t in loo)
        out[nm] = dict(r=r_p, p=p_p, p_perm=p_perm, df=df, ci=ci, r_lo=r_lo, r_hi=r_hi, worst_p=worst[1], worst_nm=worst[2], beta=beta[j+1])
        pstr = f", perm-p={p_perm:.4f}" if perm else ""
        print(f"  {nm:12s}: r={r_p:+.3f} (p={p_p:.4f}{pstr}, 95%CI=[{ci[0]:+.2f},{ci[1]:+.2f}]) | LOO r=[{r_lo:+.3f},{r_hi:+.3f}], max LOO p={worst[1]:.4f} (-{worst[2]})")
    return out, beta, names, sub, X, y


# =============================================================================
# MODULE 4A: Reproduce Previous Spliced-Table Fragility (Reviewer Request 3)
# =============================================================================
print("\n" + "=" * 88)
print("MODULE 4A: FRAGILITY AUDIT OF PREVIOUS SPLICED N=23 TABLE (REVIEWER REQUEST 3)")
print("=" * 88)
PREV_N23 = [
    ("SSNO", "Sm", 3.868, 3.307, 9.78, 0.310, {"Sm": 0.80, "Sr": 0.20}),
    ("SCSE0.06", "Sm", 3.868, 3.296, 10.27, 0.0315, {"Sm": 0.74, "Ca": 0.01, "Sr": 0.19, "Eu": 0.06}),
    ("SCSE0.12", "Sm", 3.868, 3.260, 14.30, 0.335, {"Sm": 0.79, "Ca": 0.04, "Sr": 0.05, "Eu": 0.12}),
    ("SCE0.2", "Sm", 3.868, 3.273, 22.47, 0.080, {"Sm": 0.75, "Ca": 0.05, "Eu": 0.20}),
    ("SECS-S5/OP", "Sm-chimera", 3.863, 3.270, 31.70, 0.015, {"Sm": 0.73, "Eu": 0.20, "Ca": 0.07}),
    ("SCE0.30", "Sm", 3.868, 3.275, 18.90, 0.025, {"Sm": 0.65, "Ca": 0.05, "Eu": 0.30}),
    ("SCE0.36", "Sm", 3.868, 3.278, 11.20, 0.140, {"Sm": 0.59, "Ca": 0.05, "Eu": 0.36}),
    ("Nd0.70Eu0.30", "Nd-Eu", 3.868, 3.310, 28.00, 0.270, {"Nd": 0.70, "Eu": 0.30}),
    ("Nd0.65Eu0.35", "Nd-Eu", 3.868, 3.312, 21.00, 0.270, {"Nd": 0.65, "Eu": 0.35}),
    ("Nd0.60Eu0.40", "Nd-Eu", 3.868, 3.314, 14.50, 0.240, {"Nd": 0.60, "Eu": 0.40}),
    ("Nd0.50Eu0.50", "Nd-Eu", 3.868, 3.316, 8.00, 0.180, {"Nd": 0.50, "Eu": 0.50}),
    ("Nd0.825Sr0.175/LSAT", "Nd-Sr", 3.868, 3.335, 18.50, 0.130, {"Nd": 0.825, "Sr": 0.175}),
    ("Nd0.80Sr0.20/LSAT", "Nd-Sr", 3.868, 3.347, 16.00, 0.130, {"Nd": 0.80, "Sr": 0.20}),
    ("Nd0.85Sr0.15/NGO", "Nd-Sr", 3.863, 3.323, 23.20, 0.100, {"Nd": 0.85, "Sr": 0.15}),
    ("Nd0.85Sr0.15/FreeMem", "Nd-Sr", 3.900, 3.298, 15.00, 0.170, {"Nd": 0.85, "Sr": 0.15}),
    ("Nd0.80Sr0.20/STO-Lee", "Nd-Sr", 3.905, 3.329, 14.50, 0.100, {"Nd": 0.80, "Sr": 0.20}),
    ("Nd0.80Sr0.20/STO-Chow", "Nd-Sr", 3.905, 3.350, 12.50, 0.250, {"Nd": 0.80, "Sr": 0.20}),
    ("Nd0.775Sr0.225/STO", "Nd-Sr", 3.905, 3.370, 8.50, 0.210, {"Nd": 0.775, "Sr": 0.225}),
    ("Pr0.80Sr0.20/STO", "Pr-Sr", 3.905, 3.390, 10.50, 0.200, {"Pr": 0.80, "Sr": 0.20}),
    ("Pr0.82Sr0.18/STO", "Pr-Sr", 3.905, 3.360, 15.00, 0.600, {"Pr": 0.82, "Sr": 0.18}),
    ("La0.80Ca0.20/STO", "La-Ca", 3.905, 3.380, 8.00, 0.350, {"La": 0.80, "Ca": 0.20}),
    ("La0.80Sr0.20/STO-PLD", "La-Sr", 3.905, 3.450, 8.00, 0.400, {"La": 0.80, "Sr": 0.20}),
    ("La0.80Sr0.20/STO-MBE", "La-Sr", 3.905, 3.460, 18.10, 0.120, {"La": 0.80, "Sr": 0.20}),
]


def eval_prev(label, rows):
    y = np.array([r[4] for r in rows])
    X = np.column_stack([
        [r[2] for r in rows],
        [r[3] for r in rows],
        [asite_stats(r[6], 0.60)[1] * 1e3 for r in rows],
        [abs(asite_stats(r[6], 0.60)[2] - 0.17) for r in rows],
        np.log10([r[5] for r in rows]),
    ])
    res = {}
    for j, nm in enumerate(["a", "c", "sig2", "|p-0.17|", "log10(rho0)"]):
        r_p, p_p, df, _ = partial_corr(X[:, j], y, np.delete(X, j, axis=1))
        res[nm] = (r_p, p_p)
    print(f"  {label:28s} (N={len(rows)}): p(a)={res['a'][1]:.4f}, p(c)={res['c'][1]:.4f}, p(|p-0.17|)={res['|p-0.17|'][1]:.4f}, p(log_rho)={res['log10(rho0)'][1]:.4f}")
    return res


p_full = eval_prev("Prev full N=23", PREV_N23)
p_no_ndeu = eval_prev("Prev excl. 4 Nd-Eu", [r for r in PREV_N23 if r[1] != "Nd-Eu"])
p_no_s5 = eval_prev("Prev excl. SECS-S5/OP", [r for r in PREV_N23 if r[0] != "SECS-S5/OP"])
assert abs(p_full["a"][1] - 0.0357) < 0.002 and abs(p_no_ndeu["a"][1] - 0.3016) < 0.002
assert abs(p_full["log10(rho0)"][1] - 0.0381) < 0.002 and abs(p_no_s5["log10(rho0)"][1] - 0.2499) < 0.002


# =============================================================================
# MODULE 4B–4D: Rebuilt Single-Source Regressions & Leave-Family-Out Audits
# =============================================================================
print("\n" + "=" * 88)
print("MODULE 4B: STRICTLY SINGLE-SOURCE MEASURED-c COMPLETE-CASE REGRESSIONS")
print("=" * 88)
m_c50, b_c50, nm_c50, sub_c50, X_c50, y_c50 = run_regression(
    "Model A1: Strictly measured-c single-source (Tc_50)", FILMS, "Tc_50", use_c=True)
m_c50_nondeu, _, _, _, _, _ = run_regression(
    "Model A1-noNdEu: Measured-c excl. 4 Nd-Eu (Tc_50)", [r for r in FILMS if r["fam"] != "Nd-Eu"], "Tc_50", use_c=True, perm=False)
m_c50_yan, _, _, _, _, _ = run_regression(
    "Model A1+Yan25: Sensitivity incl. Yan25 cited c=3.27 (Tc_50)", FILMS, "Tc_50", use_c=True, use_c_cited=True, perm=False)
m_con, _, _, _, _, _ = run_regression(
    "Model A2: Strictly measured-c single-source (Tc_on)", FILMS, "Tc_on", use_c=True)
m_con_nondeu, _, _, _, _, _ = run_regression(
    "Model A2-noNdEu: Measured-c excl. 4 Nd-Eu (Tc_on)", [r for r in FILMS if r["fam"] != "Nd-Eu"], "Tc_on", use_c=True, perm=False)

assert m_c50["c"]["p"] > 0.50 and m_c50["log10(rho0)"]["p"] > 0.50
assert m_c50["a"]["p"] > 0.05 and m_c50_nondeu["a"]["p"] > 0.15

print("\n" + "=" * 88)
print("MODULE 4C: EXPANDED SINGLE-SOURCE c-FREE MODEL (NO FABRICATED c)")
print("=" * 88)
m_cf, b_cf, nm_cf, sub_cf, X_cf, y_cf = run_regression(
    "Model B1: All single-source films, c-free (Tc_50)", FILMS, "Tc_50", use_c=False)
m_cf_nondeu, _, _, _, _, _ = run_regression(
    "Model B1-noNdEu: c-free excl. 4 Nd-Eu (Tc_50)", [r for r in FILMS if r["fam"] != "Nd-Eu"], "Tc_50", use_c=False, perm=False)
m_cf_norubi, _, _, _, _, _ = run_regression(
    "Model B1-noRubi26: c-free excl. Rubi26 S1-S5 (Tc_50)", [r for r in FILMS if r["src"] != "2508.16290"], "Tc_50", use_c=False, perm=False)
m_cf_noynat, _, _, _, _, _ = run_regression(
    "Model B1-noYangNat26: c-free excl. YangNat26 (Tc_50)", [r for r in FILMS if r["src"] != "2508.14666"], "Tc_50", use_c=False, perm=False)

# In the larger N=32 c-free single-source model, in-plane a is robustly negative across all family exclusions
assert m_cf["a"]["p"] < 0.001 and m_cf_nondeu["a"]["p"] < 0.005
assert m_cf["log10(rho0)"]["p"] > 0.20

print("\n" + "=" * 88)
print("MODULE 4D: MATCHED-SUBSTRATE LSAT SUBSET (a = 3.868 A FIXED)")
print("=" * 88)
lsat = [r for r in FILMS if r["sub"] == "LSAT"]
m_lsat_c, _, _, _, _, _ = run_regression("LSAT measured-c (Tc_50)", lsat, "Tc_50", use_c=True, use_a=False)
m_lsat_cf, _, _, _, _, _ = run_regression("LSAT c-free incl. YangNat26 (Tc_50)", lsat, "Tc_50", use_c=False, use_a=False)
for lbl, use_c_flag in [("LSAT measured-c (N=11)", True), ("LSAT c-free (N=16)", False)]:
    sub_l = [r for r in lsat if r["Tc_50"] is not None and r["rho0"] is not None and (not use_c_flag or r["c"] is not None)]
    yl = np.array([r["Tc_50"] for r in sub_l])
    s2l = np.array([asite_stats(r["comp"], 0.60)[1] * 1e3 for r in sub_l])
    dpl = np.array([abs(asite_stats(r["comp"], 0.60)[2] - 0.17) for r in sub_l])
    rs2, ps2 = stats.pearsonr(s2l, yl)
    rdp, pdp = stats.pearsonr(dpl, yl)
    print(f"  Bivariate {lbl}: r(sig2)={rs2:+.3f} (p={ps2:.4f}), r(|p-0.17|)={rdp:+.3f} (p={pdp:.4f})")

# Sensitivity sweep on Model A1 (N=20 measured-c) and Model B1 (N=32 c-free)
print("\n--- Parameter Sensitivity Sweep (f_Eu2+, p_opt, Chow radii) ---")
for lbl, fv, po, rad in [
    ("Baseline (f=0.60, p_opt=0.17, Shannon VIII)", 0.60, 0.17, R_SHANNON_VIII),
    ("XAS f_Eu2+=0.67 (2508.16290)", 0.67, 0.17, R_SHANNON_VIII),
    ("f_Eu2+=0.50", 0.50, 0.17, R_SHANNON_VIII),
    ("p_opt=0.18", 0.60, 0.18, R_SHANNON_VIII),
    ("Chow alt radii (2301.07606)", 0.60, 0.17, R_CHOW_ALT),
]:
    sub_a = [r for r in FILMS if r["Tc_50"] is not None and r["rho0"] is not None and r["c"] is not None]
    ya = np.array([r["Tc_50"] for r in sub_a])
    Xa = np.column_stack([[r["a"] for r in sub_a], [r["c"] for r in sub_a],
                          [asite_stats(r["comp"], fv, rad)[1]*1e3 for r in sub_a],
                          [abs(asite_stats(r["comp"], fv, rad)[2] - po) for r in sub_a],
                          np.log10([r["rho0"] for r in sub_a])])
    rc_a, pc_a, _, _ = partial_corr(Xa[:, 1], ya, np.delete(Xa, 1, axis=1))
    sub_b = [r for r in FILMS if r["Tc_50"] is not None and r["rho0"] is not None]
    yb = np.array([r["Tc_50"] for r in sub_b])
    Xb = np.column_stack([[r["a"] for r in sub_b],
                          [asite_stats(r["comp"], fv, rad)[1]*1e3 for r in sub_b],
                          [abs(asite_stats(r["comp"], fv, rad)[2] - po) for r in sub_b],
                          np.log10([r["rho0"] for r in sub_b])])
    ra_b, pa_b, _, _ = partial_corr(Xb[:, 0], yb, np.delete(Xb, 0, axis=1))
    print(f"  {lbl:44s}: N=20 partial r(c)={rc_a:+.3f} (p={pc_a:.3f}) | N=32 partial r(a)={ra_b:+.3f} (p={pa_b:.4f})")


# =============================================================================
# MODULE 4E: Direct Dimensionality Benchmarks & Exact Statistical Power / MDE
# =============================================================================
print("\n" + "=" * 88)
print("MODULE 4E: DIRECT DIMENSIONALITY BENCHMARKS & STATISTICAL POWER / MDE ANALYSIS")
print("=" * 88)

# 1. Strictly fitted numerical low-T beta_3D (N=4: SSNO, Chow23 NdSr/LaCa/LaSr) & N=5 (+ Wei23 2K GL=1.0)
b3_5 = [r for r in FILMS if r["beta3D"] is not None]
b3_4 = [r for r in b3_5 if r["src"] != "2304.14196"]
for lbl, subset in [("Strictly fitted low-T beta_3D (N=4)", b3_4), ("Low-T beta_3D + Wei23 2K GL=1.0 (N=5)", b3_5)]:
    bv = np.array([r["beta3D"] for r in subset])
    tv = np.array([r["Tc_50"] for r in subset])
    r0, p0, df, ci = partial_corr(bv, tv, None)
    rc, rho80 = mde_rho(df)
    print(f"  {lbl:42s}: r={r0:+.3f} (p={p0:.4f}, 95%CI=[{ci[0]:+.2f},{ci[1]:+.2f}]) | r_crit={rc:.3f}, MDE(80%)>={rho80:.3f}")

# 2. Low-T anisotropy gamma_obs (N=8 strictly single-source films!)
gam_rows = [r for r in FILMS if r["gamma_obs"] is not None]
gv = np.array([r["gamma_obs"] for r in gam_rows])
tg = np.array([r["Tc_50"] for r in gam_rows])
rg, pg, dfg, cig = partial_corr(gv, tg, None)
rcg, rho80g = mde_rho(dfg)
print(f"  Low-T anisotropy gamma_obs (N={len(gam_rows)})          : r={rg:+.3f} (p={pg:.4f}, 95%CI=[{cig[0]:+.2f},{cig[1]:+.2f}]) | r_crit={rcg:.3f}, MDE(80%)>={rho80g:.3f}")

# 3. Yang et al. 4-sample series (N=4)
y4 = FILMS[:4]
bp4 = np.array([r["beta_p"] for r in y4])
t4 = np.array([r["Tc_50"] for r in y4])
s2_4 = np.array([asite_stats(r["comp"], 0.60)[1] * 1e3 for r in y4])
r4_biv, p4_biv, df4_b, ci4_b = partial_corr(bp4, t4, None)
r4_ps, p4_ps, df4_p, ci4_p = partial_corr(bp4, t4, s2_4)
rc4b, rho80_4b = mde_rho(df4_b)
rc4p, rho80_4p = mde_rho(df4_p)
print(f"  Yang26 4-film bivariate beta' (N=4, df=2) : r={r4_biv:+.3f} (p={p4_biv:.4f}, 95%CI=[{ci4_b[0]:+.2f},{ci4_b[1]:+.2f}]) | r_crit={rc4b:.3f}, MDE(80%)>={rho80_4b:.3f}")
print(f"  Yang26 4-film partial|sig2 (N=4, df=1)    : r={r4_ps:+.3f} (p={p4_ps:.4f}, 95%CI=[{ci4_p[0]:+.2f},{ci4_p[1]:+.2f}]) | r_crit={rc4p:.3f}, MDE(80%)>={rho80_4p:.3f}")

# 4. Combined strictly fitted beta_3D/beta' (N=7, df=5 bivariate; df=3 partial|c,sig2) & N=8 with Wei23
dim7 = [r for r in FILMS if (r["beta3D"] is not None or r["beta_p"] is not None) and r["src"] != "2304.14196"]
b7 = np.array([r["beta3D"] if r["beta3D"] is not None else r["beta_p"] for r in dim7])
t7 = np.array([r["Tc_50"] for r in dim7])
c7 = np.array([r["c"] for r in dim7])
s2_7 = np.array([asite_stats(r["comp"], 0.60)[1] * 1e3 for r in dim7])
r7b, p7b, df7b, ci7b = partial_corr(b7, t7, None)
r7p, p7p, df7p, ci7p = partial_corr(b7, t7, np.column_stack([c7, s2_7]))
rc7b, rho80_7b = mde_rho(df7b)
rc7p, rho80_7p = mde_rho(df7p)
print(f"  Combined fitted beta_3D/beta' (N=7, df=5) : r={r7b:+.3f} (p={p7b:.4f}, 95%CI=[{ci7b[0]:+.2f},{ci7b[1]:+.2f}]) | r_crit={rc7b:.3f}, MDE(80%)>={rho80_7b:.3f}")
print(f"  Combined beta|c,sig2 (N=7, df=3)          : r={r7p:+.3f} (p={p7p:.4f}, 95%CI=[{ci7p[0]:+.2f},{ci7p[1]:+.2f}]) | r_crit={rc7p:.3f}, MDE(80%)>={rho80_7p:.3f}")

# 5. Structural model power benchmarks (df=14 for N=20 measured-c; df=27 for N=32 c-free)
for lbl, df in [("Measured-c full model (N=20, df=14)", 14), ("c-free full model (N=32, df=27)", 27)]:
    rc, rho80 = mde_rho(df)
    print(f"  {lbl:42s}: r_crit(a=0.05)={rc:.3f}, MDE(80% power) |rho|>={rho80:.3f}")

assert rho80_4b > 0.95 and rho80_7p > 0.90

# =============================================================================
# MODULE 4F: Counterfactual Decomposition on Audited Single-Source Models
# =============================================================================
print("\n" + "=" * 88)
print("MODULE 4F: COUNTERFACTUAL DECOMPOSITION (c-FREE N=32 & MEASURED-c N=20)")
print("=" * 88)
for mdl_lbl, sub_m, X_m, y_m, b_m, nms_m, targets in [
    ("c-free N=32", sub_cf, X_cf, y_cf, b_cf, nm_cf,
     ["SCE0.2 (Yang26)", "SECNO-S5 (Rubi26)", "SECS-OP (Yan25)", "Nd0.70Eu0.30 (YangCheng26)"]),
    ("Measured-c N=20", sub_c50, X_c50, y_c50, b_c50, nm_c50,
     ["SCE0.2 (Yang26)", "Nd0.70Eu0.30 (YangCheng26)"]),
]:
    print(f"\n  [{mdl_lbl} relative to SSNO (Tc_50 = 9.78 K)]:")
    idx0 = [i for i, (r, _) in enumerate(sub_m) if r["name"] == "SSNO (Yang26)"][0]
    for tname in targets:
        idxt = [i for i, (r, _) in enumerate(sub_m) if r["name"] == tname][0]
        dx = X_m[idxt] - X_m[idx0]
        contribs = b_m[1:] * dx
        obs = y_m[idxt] - y_m[idx0]
        pred = float(np.sum(contribs))
        parts = ", ".join(f"{nm}:{ct:+.2f}" for nm, ct in zip(nms_m, contribs))
        print(f"    -> {tname:27s}: obs={obs:+6.2f} K, pred={pred:+6.2f} K, resid={obs-pred:+6.2f} K ({parts})")

elapsed = time.perf_counter() - T_START
print("\n" + "=" * 88)
print(f"ALL VERIFICATION ASSERTIONS PASSED IN {elapsed:.2f} s.")
print("=" * 88)
