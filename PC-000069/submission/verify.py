#!/usr/bin/env python3
"""
Verification script for Physics Commons PC-000069 (PC-69, Revision 2):
"Galactic accelerators of cosmic rays near and above the knee"

Reproduces every analytical and numerical result in SOLUTION.md using only
Python 3 stdlib, numpy, and scipy, with all observational inputs anchored
verbatim to published measurements:
  - LHAASO proton DBPL fits: Table 1 of Cao et al. (2025, arXiv:2505.14447)
  - LHAASO helium DBPL fits & updated p/He flux tables: Tables S2, S3, S5 of
    Cao et al. (2026, arXiv:2511.05013)
  - LHAASO all-particle spectrum: Cao et al. (2024, arXiv:2403.10010); Evoli (2026, arXiv:2610.28751)
  - LHAASO diffuse gamma-ray spectra: Cao et al. (2023, arXiv:2305.05372; 2025, arXiv:2411.16021)
  - GWTS backstreaming bump spectrum: Fig. 5 of Mukhopadhyay et al. (2023, arXiv:2301.08902)
  - IceCube/IceTop 1.6 PeV dipole anisotropy: Table 3 of Aartsen et al. (2016, arXiv:1603.01227)
  - LHAASO Cygnus Bubble diffusion: Cao et al. (2024, arXiv:2310.10100)
  - AMS-02/DAMPE/B-C/Be-B/SN rate/YMSC/MQ parameters from verified published sources.
"""
import time
import numpy as np
from scipy import integrate, optimize, special

t_start = time.time()

# ==============================================================================
# PHYSICAL CONSTANTS (CODATA 2018 / IAU 2015)
# ==============================================================================
M_SUN_G   = 1.98847e33
KPC_CM    = 3.085677581e21
PC_CM     = 3.085677581e18
MYR_S     = 3.15576e13
YR_S      = 3.15576e7
C_CMS     = 2.99792458e10
GEV_ERG   = 1.602176634e-3
PEV_ERG   = 1.602176634e3
E_CHARGE  = 4.80320471257e-10   # statC (esu)
M_E_EV    = 0.51099895e6        # eV
HBAR_C_EVCM = 1.973269804e-5    # eV cm
R_E_CM    = 2.8179403262e-13    # cm
K_B_EVK   = 8.617333262e-5      # eV / K
T_CMB_K   = 2.7255              # K
KPC2_MYR_TO_CM2S = KPC_CM**2 / MYR_S

# ==============================================================================
# SECTION 0: EXACT PUBLISHED LHAASO PROTON & HELIUM FITS AND BINNED DATA
# ==============================================================================
print("=" * 86)
print("SECTION 0: PUBLISHED LHAASO PROTON (2505.14447 Tab 1) & HELIUM (2511.05013 Tab S2,S3,S5)")
print("=" * 86)

# Verbatim Table 1 of arXiv:2505.14447 (Eq. 2; F0 in m^-2 sr^-1 s^-1 PeV^-1 at 0.2 PeV)
PROTON_FIT = {
    "EPOS-LHC":     dict(F0=5.85e-5, Eref=0.20, Eh=0.34, g1=-2.71, g2=-2.51, w1=0.12, Ek=3.3, g3=-3.5, w2=0.27),
    "QGSJET-II-04": dict(F0=6.45e-5, Eref=0.20, Eh=0.37, g1=-2.79, g2=-2.54, w1=0.33, Ek=3.4, g3=-3.6, w2=0.31),
    "SIBYLL 2.3d":  dict(F0=5.52e-5, Eref=0.20, Eh=0.35, g1=-2.76, g2=-2.52, w1=0.14, Ek=3.3, g3=-3.6, w2=0.31),
}

# Verbatim Table S2 of arXiv:2511.05013 (Eq. S5; Phi0 in m^-2 sr^-1 s^-1 PeV^-1 at 0.10 PeV, w1=0.005, w2=0.1)
HELIUM_FIT = {
    "EPOS-LHC":     dict(F0=6.43e-4, Eref=0.10, Eh=1.05, g1=-2.93, g2=-2.68, w1=0.005, Ek=7.6, g3=-4.2, w2=0.10),
    "QGSJET-II-04": dict(F0=7.00e-4, Eref=0.10, Eh=1.05, g1=-2.92, g2=-2.70, w1=0.005, Ek=6.3, g3=-3.7, w2=0.10),
    "SIBYLL 2.3d":  dict(F0=6.38e-4, Eref=0.10, Eh=1.16, g1=-2.89, g2=-2.62, w1=0.005, Ek=6.4, g3=-3.8, w2=0.10),
}

# Verbatim 19-bin tables from arXiv:2511.05013 Supplement:
#   Table S5 (iteratively updated proton) & Table S3 (helium), units PeV^-1 m^-2 s^-1 sr^-1
E_BINS_PEV = 10.0**(np.arange(-0.75, 1.06, 0.1))  # log10(E/PeV) bin centers from -0.8..-0.7 to 1.0..1.1
TAB_P = {
    "EPOS-LHC":     np.array([0.739e-4, 3.982e-5, 2.146e-5, 1.171e-5, 6.581e-6, 3.729e-6, 2.108e-6, 1.185e-6,
                              6.782e-7, 3.739e-7, 2.062e-7, 11.297e-8, 6.094e-8, 3.097e-8, 1.463e-8, 6.827e-9,
                              2.973e-9, 1.368e-9, 6.241e-10]),
    "QGSJET-II-04": np.array([0.822e-4, 4.384e-5, 2.347e-5, 1.267e-5, 7.035e-6, 3.894e-6, 2.167e-6, 1.194e-6,
                              6.776e-7, 3.709e-7, 2.006e-7, 10.796e-8, 5.653e-8, 2.842e-8, 1.378e-8, 6.381e-9,
                              2.758e-9, 1.253e-9, 5.766e-10]),
    "SIBYLL 2.3d":  np.array([0.711e-4, 3.790e-5, 2.036e-5, 1.112e-5, 6.280e-6, 3.537e-6, 1.982e-6, 1.109e-6,
                              6.328e-7, 3.510e-7, 1.906e-7, 10.393e-8, 5.478e-8, 2.766e-8, 1.314e-8, 6.060e-9,
                              2.622e-9, 1.227e-9, 5.714e-10]),
}
TAB_HE = {
    "EPOS-LHC":     np.array([1.134e-4, 5.975e-5, 3.091e-5, 1.573e-5, 8.090e-6, 4.063e-6, 2.084e-6, 1.057e-6,
                              5.483e-7, 2.960e-7, 1.608e-7, 8.686e-8, 4.480e-8, 2.386e-8, 1.385e-8, 7.353e-9,
                              3.838e-9, 1.524e-9, 6.449e-10]),
    "QGSJET-II-04": np.array([1.186e-4, 6.358e-5, 3.314e-5, 1.736e-5, 8.967e-6, 4.551e-6, 2.288e-6, 1.185e-6,
                              6.084e-7, 3.311e-7, 1.799e-7, 9.468e-8, 5.010e-8, 2.661e-8, 1.475e-8, 7.781e-9,
                              3.580e-9, 1.693e-9, 6.809e-10]),
    "SIBYLL 2.3d":  np.array([1.122e-4, 5.983e-5, 3.143e-5, 1.638e-5, 8.558e-6, 4.302e-6, 2.221e-6, 1.148e-6,
                              5.890e-7, 3.185e-7, 1.747e-7, 9.542e-8, 5.151e-8, 2.787e-8, 1.575e-8, 8.529e-9,
                              3.886e-9, 1.800e-9, 7.097e-10]),
}

def eval_dbpl_GeV(E_GeV, par):
    """Exact LHAASO Eq. (2) / Eq. (S5) DBPL flux in GeV^-1 m^-2 s^-1 sr^-1."""
    E_PeV = np.asarray(E_GeV, dtype=float) / 1.0e6
    def brk(x, dgam, w):
        return np.exp(dgam * w * np.logaddexp(0.0, np.log(x) / w))
    val_PeV = (par["F0"] * (E_PeV / par["Eref"])**par["g1"]
               * brk(E_PeV / par["Eh"], par["g2"] - par["g1"], par["w1"])
               * brk(E_PeV / par["Ek"], par["g3"] - par["g2"], par["w2"]))
    return val_PeV * 1.0e-6

def phi_ams(R_GV, C, gamma, dgamma, R0, s):
    """AMS-02 smoothly broken rigidity flux [m^-2 s^-1 sr^-1 GV^-1] (Aguilar+ 2015)."""
    return C * (R_GV / 45.0)**gamma * (1.0 + (R_GV / R0)**(dgamma / s))**s

# Compare old DAMPE extrapolation at 0.15 PeV with published EPOS-LHC Table 1 fit
Jp_1TeV = phi_ams(1.0e3, 0.4544, -2.849, 0.133, 336.0, 0.024)
Jp_old_0p15 = Jp_1TeV * (13.6)**(-2.60) * (150.0 / 13.6)**(-2.85)
Jp_epos_0p15 = eval_dbpl_GeV(0.15e6, PROTON_FIT["EPOS-LHC"])
old_vs_new = Jp_old_0p15 / Jp_epos_0p15
print(f"0.15 PeV proton flux check: published EPOS-LHC = {Jp_epos_0p15:.4e} vs old DAMPE extrap = {Jp_old_0p15:.4e} GeV^-1 m^-2 s^-1 sr^-1 ({100*(old_vs_new - 1):.1f}%)")
assert 0.71 <= old_vs_new <= 0.74

print("\nExact published DBPL dual p-He crossings (consistent hadronic model pairs, no rescaling):")
for mod in ["EPOS-LHC", "QGSJET-II-04", "SIBYLL 2.3d"]:
    fp = lambda E: eval_dbpl_GeV(E * 1e6, PROTON_FIT[mod])
    fh = lambda E: eval_dbpl_GeV(E * 1e6, HELIUM_FIT[mod])
    Ec1 = optimize.brentq(lambda E: fh(E) - fp(E), 0.25, 1.5)
    Ec2 = optimize.brentq(lambda E: fh(E) - fp(E), 2.5, 9.0)
    Es = np.geomspace(Ec1, Ec2, 300)
    min_rat = np.min(fh(Es) / fp(Es))
    # Also check crossing of binned Tables S5 & S3 (log-linear interpolation)
    rat_bin = TAB_HE[mod] / TAB_P[mod]
    i1 = np.where(rat_bin < 1.0)[0][0]
    Ec1_b = 10.0**(np.interp(0.0, [np.log(rat_bin[i1-1]), np.log(rat_bin[i1])][::-1],
                             [np.log10(E_BINS_PEV[i1-1]), np.log10(E_BINS_PEV[i1])][::-1]))
    i2 = i1 + np.where(rat_bin[i1:] > 1.0)[0][0]
    Ec2_b = 10.0**(np.interp(0.0, [np.log(rat_bin[i2-1]), np.log(rat_bin[i2])],
                             [np.log10(E_BINS_PEV[i2-1]), np.log10(E_BINS_PEV[i2])]))
    print(f"  {mod:12s} | DBPL: E_c1={Ec1:.3f} PeV, E_c2={Ec2:.2f} PeV, min(He/p)={min_rat:.3f} | "
          f"Binned S5/S3: E_c1={Ec1_b:.3f} PeV, E_c2={Ec2_b:.2f} PeV, min(He/p)={np.min(rat_bin):.3f}")

# Check all-particle light fraction at 1.6 PeV using LHAASO all-particle shape (2403.10010)
# anchored to Evoli (2026, 2610.28751): f_p(3.67 PeV)=0.35, f_He(3.67 PeV)=0.29 (EPOS-LHC)
def all_shape(E_PeV):
    return E_PeV**(-2.7413) * (1.0 + (E_PeV / 3.67)**4.2)**(-0.387 / 4.2)

Jp_367  = eval_dbpl_GeV(3.67e6, PROTON_FIT["EPOS-LHC"])
JHe_367 = eval_dbpl_GeV(3.67e6, HELIUM_FIT["EPOS-LHC"])
Jall_367 = (Jp_367 + JHe_367) / 0.64
Jall_16  = Jall_367 * all_shape(1.6) / all_shape(3.67)
fp_16  = eval_dbpl_GeV(1.6e6, PROTON_FIT["EPOS-LHC"]) / Jall_16
fHe_16 = eval_dbpl_GeV(1.6e6, HELIUM_FIT["EPOS-LHC"]) / Jall_16
print(f"\nEPOS-LHC light fractions at 1.6 PeV (anchored to 2403.10010 & 2610.28751): "
      f"f_p={fp_16:.3f}, f_He={fHe_16:.3f}, f_(p+He)={fp_16+fHe_16:.3f}")
assert 0.55 <= fp_16 + fHe_16 <= 0.65

# ==============================================================================
# SECTION 1 (CONSTRAINT 1): DUAL-CROSSOVER He/p COMPOSITION INVERSION
# ==============================================================================
print("\n" + "=" * 86)
print("SECTION 1 (CONSTRAINT 1): DUAL-CROSSOVER He/p COMPOSITION INVERSION (ALL 3 HIMs)")
print("=" * 86)

def analytic_inversion(E_hp, E_hHe, E_c1, g1p, g1He, g2, Rk, dgamma=1.2, s_brk=3.0, Rc1=np.inf):
    c1 = lambda R: np.exp(-R / Rc1) if np.isfinite(Rc1) else 1.0
    c2 = lambda R: (1.0 + (R / Rk)**s_brk)**(-dgamma / s_brk)
    Ap2 = c1(E_hp) / c2(E_hp)
    rat_He2_He1 = (E_hHe / E_hp)**(-(g1He - g2)) * (c1(E_hHe / 2.0) / c2(E_hHe / 2.0))
    x1 = E_c1 / E_hp
    Jp_c1 = x1**(-g1p) * c1(E_c1) + Ap2 * x1**(-g2) * c2(E_c1)
    JHe_c1_unit = x1**(-g1He) * c1(E_c1 / 2.0) + rat_He2_He1 * x1**(-g2) * c2(E_c1 / 2.0)
    r1 = Jp_c1 / JHe_c1_unit
    rE2 = r1 * rat_He2_He1 / Ap2
    eta_R2 = 2.0**(1.0 - g2) * rE2
    Eg = np.geomspace(E_c1 * 1.05, 15.0, 250)
    xg = Eg / E_hp
    jp = xg**(-g1p) * c1(Eg) + Ap2 * xg**(-g2) * c2(Eg)
    jh = r1 * xg**(-g1He) * c1(Eg / 2.0) + r1 * rat_He2_He1 * xg**(-g2) * c2(Eg / 2.0)
    ratio = jh / jp
    imin = np.argmin(ratio)
    above = np.where(ratio[imin:] > 1.0)[0]
    if ratio[imin] < 1.0 and len(above) > 0:
        idx = imin + above[0]
        Ec2 = Eg[idx - 1] + (Eg[idx] - Eg[idx - 1]) * (1.0 - ratio[idx - 1]) / (ratio[idx] - ratio[idx - 1])
    else:
        Ec2 = np.nan
    return r1, rE2, eta_R2, Ec2

# Monotonicity lemma check (since R_h,He = 0.525 PV > R_h,p = 0.34 PV)
_, _, eta_inf, _ = analytic_inversion(0.34, 1.05, 0.70, 2.85, 2.93, 2.35, 3.3, Rc1=np.inf)
_, _, eta_1PV, _ = analytic_inversion(0.34, 1.05, 0.70, 2.85, 2.93, 2.35, 3.3, Rc1=1.0)
_, _, eta_0p5, _ = analytic_inversion(0.34, 1.05, 0.70, 2.85, 2.93, 2.35, 3.3, Rc1=0.5)
assert eta_0p5 < eta_1PV < eta_inf
print(f"Monotonicity check (E_hp=0.34, E_hHe=1.05, E_c1=0.70, g2=2.35):")
print(f"  eta_R^(2)(Rc1=inf) = {eta_inf:.4f} > eta_R^(2)(1.0 PV) = {eta_1PV:.4f} > eta_R^(2)(0.5 PV) = {eta_0p5:.4f}")

# Analytical inflection-point scan spanning LHAASO uncertainty box (including E_c1 down to 0.60, g1He in [2.89, 2.99])
etas_box, rE2s_box = [], []
for E_hp in [0.28, 0.34, 0.40]:
    for E_hHe in [0.92, 1.05, 1.27]:
        for E_c1 in [0.60, 0.70, 0.85]:
            for g1p in [2.71, 2.80, 2.88]:
                for g1He in [2.89, 2.93, 2.99]:
                    for g2 in [2.15, 2.30, 2.45]:
                        for Rk in [2.8, 3.3, 3.8]:
                            _, rE2, eta, Ec2 = analytic_inversion(E_hp, E_hHe, E_c1, g1p, g1He, g2, Rk, dgamma=1.2, s_brk=3.0, Rc1=np.inf)
                            if 3.5 <= Ec2 <= 6.5:
                                etas_box.append(eta)
                                rE2s_box.append(rE2)
etas_box = np.array(etas_box); rE2s_box = np.array(rE2s_box)
print(f"Analytical inflection-point upper-bound scan ({len(etas_box)} valid Rc1=inf models, E_c2 in [3.5, 6.5] PeV):")
print(f"  r_E^(2):    median = {np.median(rE2s_box):.3f}, 5-95% = [{np.percentile(rE2s_box,5):.3f}, {np.percentile(rE2s_box,95):.3f}], max = {np.max(rE2s_box):.3f}")
print(f"  eta_He/p,R: median = {np.median(etas_box):.3f}, 5-95% = [{np.percentile(etas_box,5):.3f}, {np.percentile(etas_box,95):.3f}], max = {np.max(etas_box):.3f}")

# Full two-component nonlinear fits across Rc1 for ALL THREE consistent hadronic models (DBPL) + binned cross-check
def fit_two_component(mod, Rc1_P, source="DBPL"):
    g1p_fix = 2.85  # DAMPE post-13.6 TeV proton slope (1909.12860)
    g1h_fix = abs(HELIUM_FIT[mod]["g1"])
    if source == "DBPL":
        Ep = np.geomspace(0.15, 12.0, 60)
        Eh = Ep
        lJp = np.log(eval_dbpl_GeV(Ep * 1e6, PROTON_FIT[mod]))
        lJh = np.log(eval_dbpl_GeV(Eh * 1e6, HELIUM_FIT[mod]))
        Jp1_g = eval_dbpl_GeV(1e6, PROTON_FIT[mod])
        JHe1_g = eval_dbpl_GeV(1e6, HELIUM_FIT[mod])
    else:
        Ep = E_BINS_PEV; Eh = E_BINS_PEV
        lJp = np.log(TAB_P[mod] * 1e-6)
        lJh = np.log(TAB_HE[mod] * 1e-6)
        Jp1_g = TAB_P[mod][8] * 1e-6
        JHe1_g = TAB_HE[mod][8] * 1e-6

    def res_fn(p):
        lnAp1, lnAHe1, lnAp2, rE2, g2, Rk, dg = p
        c1p = np.exp(-Ep / Rc1_P) if np.isfinite(Rc1_P) else 1.0
        c1h = np.exp(-Eh / (2.0 * Rc1_P)) if np.isfinite(Rc1_P) else 1.0
        c2p = (1.0 + (Ep / Rk)**3.5)**(-dg / 3.5)
        c2h = (1.0 + (Eh / (2.0 * Rk))**3.5)**(-dg / 3.5)
        jp = np.exp(lnAp1) * Ep**(-g1p_fix) * c1p + np.exp(lnAp2) * Ep**(-g2) * c2p
        jh = np.exp(lnAHe1) * Eh**(-g1h_fix) * c1h + rE2 * np.exp(lnAp2) * Eh**(-g2) * c2h
        return np.concatenate([np.log(jp) - lJp, np.log(jh) - lJh])

    sol = optimize.least_squares(
        res_fn,
        [np.log(Jp1_g * 0.3), np.log(JHe1_g * 0.5), np.log(Jp1_g * 0.7), 0.50, 2.20, 2.6, 1.4],
        bounds=([-50, -50, -50, 0.05, 1.80, 1.5, 0.5], [50, 50, 50, 3.0, 2.65, 6.0, 3.5]),
    )
    lnAp1, lnAHe1, lnAp2, rE2, g2, Rk, dg = sol.x
    rms_dex = np.sqrt(np.mean(sol.fun**2)) / np.log(10.0)
    eta_R2 = 2.0**(1.0 - g2) * rE2
    s2 = g2 - (1.0 / 3.0)
    n_kin = eta_R2 / (2.0**(s2 - 1.0))
    n_C17 = eta_R2 / 4.0
    c1p_16 = np.exp(-1.6 / Rc1_P) if np.isfinite(Rc1_P) else 1.0
    c1h_16 = np.exp(-1.6 / (2.0 * Rc1_P)) if np.isfinite(Rc1_P) else 1.0
    c2p_16 = (1.0 + (1.6 / Rk)**3.5)**(-dg / 3.5)
    c2h_16 = (1.0 + (1.6 / (2.0 * Rk))**3.5)**(-dg / 3.5)
    jp1_16 = np.exp(lnAp1) * (1.6**(-g1p_fix)) * c1p_16
    jp2_16 = np.exp(lnAp2) * (1.6**(-g2)) * c2p_16
    jh1_16 = np.exp(lnAHe1) * (1.6**(-g1h_fix)) * c1h_16
    jh2_16 = rE2 * np.exp(lnAp2) * (1.6**(-g2)) * c2h_16
    f2p_16 = jp2_16 / (jp1_16 + jp2_16)
    f2h_16 = jh2_16 / (jh1_16 + jh2_16)
    return dict(p=sol.x, g1p=g1p_fix, g1h=g1h_fix, Rc1=Rc1_P, rms=rms_dex,
                rE2=rE2, eta_R2=eta_R2, g2=g2, Rk=Rk, dg=dg,
                n_kin=n_kin, n_C17=n_C17, f2p_16=f2p_16, f2h_16=f2h_16)

def make_comp_fns(fit):
    lnAp1, lnAHe1, lnAp2, rE2, g2, Rk, dg = fit["p"]
    g1p, g1h, Rc1_P = fit["g1p"], fit["g1h"], fit["Rc1"]
    def Jp1(Eg):
        Eg = np.asarray(Eg, dtype=float); EP = Eg / 1.0e6
        c1 = np.exp(-EP / Rc1_P) if np.isfinite(Rc1_P) else 1.0
        low = (1.0 + (13.6e3 / Eg)**3)**((g1p - 2.60) / 3.0)
        return np.exp(lnAp1) * (EP**(-g1p)) * low * c1
    def JHe1(Eg):
        Eg = np.asarray(Eg, dtype=float); EP = Eg / 1.0e6
        c1 = np.exp(-EP / (2.0 * Rc1_P)) if np.isfinite(Rc1_P) else 1.0
        low = (1.0 + (34.4e3 / Eg)**3)**((g1h - 2.55) / 3.0)
        return np.exp(lnAHe1) * (EP**(-g1h)) * low * c1
    def Jp2(Eg):
        EP = np.asarray(Eg, dtype=float) / 1.0e6
        return np.exp(lnAp2) * (EP**(-g2)) * (1.0 + (EP / Rk)**3.5)**(-dg / 3.5)
    def JHe2(Eg):
        EP = np.asarray(Eg, dtype=float) / 1.0e6
        return rE2 * np.exp(lnAp2) * (EP**(-g2)) * (1.0 + (EP / (2.0 * Rk))**3.5)**(-dg / 3.5)
    return Jp1, JHe1, Jp2, JHe2

print("\nTwo-component fits to exact published EPOS-LHC DBPLs (Table 1 + Table S2) across Rc1:")
print(f"  {'Rc1(PV)':>7} | {'g2':>5} {'Rk(PV)':>6} {'dg':>5} {'rE2':>6} {'eta_R2':>7} | {'(nHe/np)_kin':>12} {'(nHe/np)_C17':>12} | {'rms_dex':>7} {'f2_all(1.6)':>11}")
fits_epos = {}
for Rc1_P in [0.3, 0.5, 1.0, 2.0, np.inf]:
    fit = fit_two_component("EPOS-LHC", Rc1_P, "DBPL")
    fits_epos[Rc1_P] = fit
    f2_all_est = fit["f2p_16"] * fp_16 + fit["f2h_16"] * fHe_16
    rc_s = "inf" if not np.isfinite(Rc1_P) else f"{Rc1_P:.1f}"
    print(f"  {rc_s:>7} | {fit['g2']:5.2f} {fit['Rk']:6.2f} {fit['dg']:5.2f} {fit['rE2']:6.3f} {fit['eta_R2']:7.3f} | "
          f"{fit['n_kin']:12.3f} {fit['n_C17']:12.3f} | {fit['rms']:7.4f} {f2_all_est:11.3f}")
    assert fit["rms"] < 0.025 and fit["eta_R2"] <= 0.25

print("\nConsistent hadronic-model systematic bracket at Rc1 = 1.0 PV (DBPL & Binned Tables S5+S3):")
print(f"  {'Model / Source':<22} | {'g2':>5} {'Rk(PV)':>6} {'rE2':>6} {'eta_R2':>7} | {'(nHe/np)_kin':>12} {'(nHe/np)_C17':>12} | {'rms_dex':>7}")
fits_all_him = {}
for src in ["DBPL", "BINNED"]:
    for mod in ["EPOS-LHC", "QGSJET-II-04", "SIBYLL 2.3d"]:
        fit = fit_two_component(mod, 1.0, src)
        fits_all_him[(mod, src)] = fit
        lbl = f"{mod} ({src})"
        print(f"  {lbl:<22} | {fit['g2']:5.2f} {fit['Rk']:6.2f} {fit['rE2']:6.3f} {fit['eta_R2']:7.3f} | "
              f"{fit['n_kin']:12.3f} {fit['n_C17']:12.3f} | {fit['rms']:7.4f}")
        assert fit["rms"] < 0.025
max_dbpl_bin_diff = max(abs(fits_all_him[(m, "BINNED")]["eta_R2"] - fits_all_him[(m, "DBPL")]["eta_R2"]) / fits_all_him[(m, "DBPL")]["eta_R2"] for m in ["EPOS-LHC", "QGSJET-II-04", "SIBYLL 2.3d"])
print(f"  Max DBPL vs Binned S5/S3 relative difference in eta_R2 (Rc1=1.0 PV): {100*max_dbpl_bin_diff:.2f}%")
assert max_dbpl_bin_diff < 0.045

# Conditional unmixed pure-He Wolf-Rayet (Cygnus X-3 WR inner-wind) fractional bounds
rE2_epos_max = max(v["rE2"] for v in fits_epos.values())
rE2_sib_max  = fit_two_component("SIBYLL 2.3d", 0.3, "DBPL")["rE2"]
rE2_box_95   = np.percentile(rE2s_box, 95)
rE2_sol_kin  = (2.0**(2.30 - 1.0)) * (2.0**(1.97 - 1.0)) * 0.095   # g2=2.30, s2=1.97, y_sol=0.095
f_WR_sol_epos = max(0.0, (rE2_epos_max - rE2_sol_kin) / (1.0 + rE2_epos_max))
f_WR_abs_epos = rE2_epos_max / (1.0 + rE2_epos_max)
f_WR_sol_sib  = max(0.0, (rE2_sib_max  - rE2_sol_kin) / (1.0 + rE2_sib_max))
f_WR_sol_box  = max(0.0, (rE2_box_95   - rE2_sol_kin) / (1.0 + rE2_box_95))
print(f"\nConditional unmixed H-depleted Wolf-Rayet (Cygnus X-3 inner-wind) light-knee bounds:")
print(f"  Solar-ISM minimal-kinematic baseline r_E,sol (g2=2.30, y_sol=0.095): {rE2_sol_kin:.3f}")
print(f"  EPOS-LHC two-comp fits (rE2<={rE2_epos_max:.3f}): <= {100*f_WR_sol_epos:.1f}% of p+He (zero-He-ISM cap: {100*f_WR_abs_epos:.1f}%)")
print(f"  SIBYLL 2.3d upper HIM bracket (rE2<={rE2_sib_max:.3f}): <= {100*f_WR_sol_sib:.1f}% of p+He")
print(f"  Analytic 95% box (rE2<={rE2_box_95:.3f}): <= {100*f_WR_sol_box:.1f}% of p+He; proton knee fraction = 0.0%")
assert f_WR_sol_epos < 0.15 and f_WR_sol_sib < 0.25

# ==============================================================================
# SECTION 2 (CONSTRAINT 2): B/C CALORIMETRY & MATCHED-BAND SOURCE BUDGETS
# ==============================================================================
print("\n" + "=" * 86)
print("SECTION 2 (CONSTRAINT 2): HALO-HEIGHT-INDEPENDENT B/C CALORIMETRY & MATCHED BANDS")
print("=" * 86)

Jp1_bm, JHe1_bm, Jp2_bm, JHe2_bm = make_comp_fns(fits_epos[1.0])

def X_esc_gcm2(R_GV, X10=9.0, d1=0.50, dh=1.0/3.0, Rb=300.0):
    R = np.asarray(R_GV, dtype=float)
    X_Rb = X10 * (Rb / 10.0)**(-d1)
    return np.where(R <= Rb, X10 * (R / 10.0)**(-d1), X_Rb * (R / Rb)**(-dh))

def L_CR_ergs(J_fn, Z, E1_GeV, E2_GeV, M_gas_Msun=6.0e9, X10=9.0, d1=0.50, dh=1.0/3.0):
    M_g = M_gas_Msun * M_SUN_G
    val, _ = integrate.quad(
        lambda lE: 4.0 * np.pi * M_g * (np.exp(lE) * GEV_ERG) * (np.exp(lE) * J_fn(np.exp(lE)) * 1.0e-4)
                   / X_esc_gcm2(np.exp(lE) / Z, X10, d1, dh),
        np.log(E1_GeV), np.log(E2_GeV), epsrel=1e-6,
    )
    return val

R_d_kpc = 15.0; M_gas_bm = 6.0e9; H_bm_kpc = 5.0
Sigma_gas = (M_gas_bm * M_SUN_G) / (np.pi * (R_d_kpc * KPC_CM)**2)
D10_bm = Sigma_gas * C_CMS * (H_bm_kpc * KPC_CM) / (2.0 * 9.0)
assert abs(Sigma_gas * C_CMS * (H_bm_kpc * KPC_CM) / (2.0 * D10_bm) - 9.0) < 1e-12
print(f"B/C + Be/B calibration (H={H_bm_kpc} kpc, M_gas=6e9 M_sun, R_d=15 kpc, X10=9.0 g/cm^2):")
print(f"  Sigma_gas = {Sigma_gas:.3e} g/cm^2, D_ISM(10 GV) = {D10_bm:.3e} cm^2/s ({D10_bm/KPC2_MYR_TO_CM2S:.3f} kpc^2/Myr)")

Lp_tot_10GeV = L_CR_ergs(
    lambda E: phi_ams(E, 0.4544, -2.849, 0.133, 336.0, 0.024) if E < 13.6e3 else Jp1_bm(E) + Jp2_bm(E),
    1, 10.0, 3.0e7, dh=1.0/3.0
)
print(f"  Sanity check total Galactic proton power (>10 GeV, dh=1/3): {Lp_tot_10GeV:.2e} erg/s")
assert 1.5e40 <= Lp_tot_10GeV <= 5.0e40

print("\nEPOS-LHC Component-2 Galactic CR Luminosity L^(2) [erg/s] (Rc1=1.0 PV, xi_gal=1, M_gas=6e9 M_sun):")
L_cal = {}
for dh in [0.30, 1.0/3.0, 0.40, 0.50]:
    Lp2_full  = L_CR_ergs(Jp2_bm, 1, 1e5, 3e7, dh=dh)
    LHe2_full = L_CR_ergs(JHe2_bm, 2, 1e5, 5e7, dh=dh)
    Lp2_m03   = L_CR_ergs(Jp2_bm, 1, 3e5, 3.3e6, dh=dh)
    LHe2_m03  = L_CR_ergs(JHe2_bm, 2, 3e5, 3.3e6, dh=dh)
    Lp2_m01   = L_CR_ergs(Jp2_bm, 1, 1e5, 3.3e6, dh=dh)
    LHe2_m01  = L_CR_ergs(JHe2_bm, 2, 1e5, 3.3e6, dh=dh)
    LHe2_r03  = L_CR_ergs(JHe2_bm, 2, 6e5, 6.6e6, dh=dh)
    L_cal[dh] = dict(
        full=Lp2_full + LHe2_full, p_full=Lp2_full, he_full=LHe2_full,
        m03=Lp2_m03 + LHe2_m03, m01=Lp2_m01 + LHe2_m01, r03=Lp2_m03 + LHe2_r03
    )
    print(f"  dh={dh:.3f}: L(0.1-30 PeV)={L_cal[dh]['full']:.2e} (p:{Lp2_full:.2e}, He:{LHe2_full:.2e}) | "
          f"L(0.3-3.3 PeV)={L_cal[dh]['m03']:.2e} | L(0.1-3.3 PeV)={L_cal[dh]['m01']:.2e} | L(0.3-3.3 PV)={L_cal[dh]['r03']:.2e}")
assert 8.5e38 <= L_cal[1.0/3.0]["full"] <= 9.2e38  # verifies ~8.9e38 erg/s for EPOS-LHC!

# Also print across all 3 HIMs (DBPL & Binned) at dh = 1/3
print("\nHadronic-model bracket for Component-2 luminosity at dh=1/3 (Rc1=1.0 PV, xi_gal=1):")
for src in ["DBPL", "BINNED"]:
    for mod in ["EPOS-LHC", "QGSJET-II-04", "SIBYLL 2.3d"]:
        _, _, jp2, jh2 = make_comp_fns(fits_all_him[(mod, src)])
        Lf = L_CR_ergs(jp2, 1, 1e5, 3e7) + L_CR_ergs(jh2, 2, 1e5, 5e7)
        Lm = L_CR_ergs(jp2, 1, 3e5, 3.3e6) + L_CR_ergs(jh2, 2, 3e5, 3.3e6)
        print(f"  {mod:12s} ({src:6s}): L(0.1-30 PeV) = {Lf:.2e} erg/s | L(0.3-3.3 PeV) = {Lm:.2e} erg/s")

# Local energy density of Component-2 p+He (0.1-30 PeV, EPOS-LHC)
u_p2, _  = integrate.quad(lambda lE: (4*np.pi/C_CMS)*(np.exp(lE)*GEV_ERG)*(np.exp(lE)*Jp2_bm(np.exp(lE))*1e-4), np.log(1e5), np.log(3e7))
u_He2, _ = integrate.quad(lambda lE: (4*np.pi/C_CMS)*(np.exp(lE)*GEV_ERG)*(np.exp(lE)*JHe2_bm(np.exp(lE))*1e-4), np.log(1e5), np.log(5e7))
u_loc2 = u_p2 + u_He2
print(f"Local Component-2 energy density (EPOS-LHC, 0.1-30 PeV): u_p={u_p2:.3e}, u_He={u_He2:.3e}, u_p+He={u_loc2:.3e} erg/cm^3")

# ==============================================================================
# SECTION 3 (CONSTRAINT 3): p+He DIFFUSE GAMMA-RAY BOUNDS & ACTUAL GWTS TEST
# ==============================================================================
print("\n" + "=" * 86)
print("SECTION 3 (CONSTRAINT 3): COLUMN-DENSITY-INDEPENDENT DIFFUSE GAMMA & ACTUAL GWTS TEST")
print("=" * 86)

def sigma_inel_pp_mb(E_GeV):
    """Kafexhiu et al. (2014, arXiv:1406.7369) high-energy inelastic pp cross section [mb]."""
    L = np.log(E_GeV / 0.2797)
    return 30.7 - 0.96 * L + 0.18 * L**2

def F_gamma_KAB06(x, E_TeV):
    """Kelner, Aharonian & Bugayov (2006, astro-ph/0606058) Eq. 58 photon yield."""
    L = np.log(E_TeV)
    Bg = 1.30 + 0.14 * L + 0.011 * L**2
    betag = 1.0 / (1.79 + 0.11 * L + 0.008 * L**2)
    kg = 1.0 / (0.801 + 0.049 * L + 0.014 * L**2)
    xb = x**betag
    t1 = (1.0 - xb) / (1.0 + kg * xb * (1.0 - xb))
    t2 = (1.0 / np.log(x)) - (4.0 * betag * xb) / (1.0 - xb) - (4.0 * kg * betag * xb * (1.0 - 2.0 * xb)) / (1.0 + kg * xb * (1.0 - xb))
    return Bg * (np.log(x) / x) * (t1**4) * t2

def kappa_gg_CMB_kpc(E_gamma_TeV):
    """Exact Breit-Wheeler (Gould & Schreder 1967) CMB gamma-gamma absorption [kpc^-1]."""
    T_eV = T_CMB_K * K_B_EVK
    eps_th = M_E_EV**2 / (E_gamma_TeV * 1.0e12)
    u_min = eps_th / T_eV
    if u_min > 50.0: return 0.0
    us = np.geomspace(u_min * (1.0 + 1e-6), max(u_min * 5.0, 35.0), 100)
    vals = []
    for u in us:
        dn_du = (T_eV**3 * u**2 / (np.pi**2 * HBAR_C_EVCM**3)) / np.expm1(u)
        s0 = u / u_min
        xs = np.linspace(1.0 / s0 + 1e-9, 1.0, 40)
        b = np.sqrt(1.0 - 1.0 / (s0 * xs))
        sig = 0.5 * np.pi * R_E_CM**2 * (1.0 - b**2) * ((3.0 - b**4) * np.log((1.0 + b)/(1.0 - b)) - 2.0 * b * (2.0 - b**2))
        vals.append(dn_du * np.trapezoid(2.0 * xs * sig, xs))
    return np.trapezoid(vals, us) * KPC_CM

def q_gamma_nuc(E_g_GeV, J_nuc_fn):
    us = np.linspace(1e-3, 7.5, 220)
    E_N = E_g_GeV * np.exp(us)
    x = np.exp(-us)
    vals = (sigma_inel_pp_mb(E_N) * 1.0e-27) * (J_nuc_fn(E_N) * 1.0e-4) * F_gamma_KAB06(x, E_N / 1.0e3)
    return np.trapezoid(vals, us)

A1_H3A = [7860, 3550, 2200, 1430, 2120]
G1_H3A = [1.66, 1.58, 1.63, 1.67, 1.63]
Z_H3A  = [1, 2, 7, 13, 26]
A_H3A  = [1, 4, 14, 27, 56]

kap10, kap30, kap40, kap100, kap200, kap300, kap500, kap631 = [
    kappa_gg_CMB_kpc(e) for e in [10, 30, 39.8, 100, 200, 300, 500, 631.0]
]
print(f"CMB gamma-gamma mean free paths: lambda(200 TeV)={1/kap200:.1f} kpc, lambda(300 TeV)={1/kap300:.1f} kpc, "
      f"lambda(500 TeV)={1/kap500:.1f} kpc, lambda(631 TeV)={1/kap631:.1f} kpc")
assert 350.0 < 1.0 / kap200 < 430.0 and 18.0 < 1.0 / kap500 < 23.0

# LHAASO-KM2A Table I (arXiv:2305.05372):
#   Inner: alpha = -2.99 +/- 0.04_stat +/- 0.07_sys (sigma_tot = 0.0806)
#   Outer: alpha = -2.99 +/- 0.07_stat +/- 0.12_sys (sigma_tot = 0.1389)
SIG_IN_STAT, SIG_OUT_STAT = 0.04, 0.07
SIG_IN_TOT  = np.hypot(0.04, 0.07)
SIG_OUT_TOT = np.hypot(0.07, 0.12)

def eval_diffuse_bounds(fit):
    Jp1, JHe1, Jp2, JHe2 = make_comp_fns(fit)
    Rc1_G = fit["Rc1"] * 1.0e6 if np.isfinite(fit["Rc1"]) else 4.0e6
    def Jheavy(EN):
        tot = np.zeros_like(EN, dtype=float)
        for i in [2, 3, 4]:
            A, Z = A_H3A[i], Z_H3A[i]; E = A * EN
            tot += 0.85 * (A**2) * A1_H3A[i] * E**(-G1_H3A[i] - 1.0) * np.exp(-E / (Z * Rc1_G))
        return tot
    Jc1   = lambda EN: Jp1(EN) + 0.93 * 16.0 * JHe1(4.0 * EN) + Jheavy(EN)
    Jc2p  = lambda EN: Jp2(EN)
    Jc2   = lambda EN: Jp2(EN) + 0.93 * 16.0 * JHe2(4.0 * EN)
    q1_30, q1_100, q1_200   = q_gamma_nuc(30e3, Jc1),  q_gamma_nuc(100e3, Jc1),  q_gamma_nuc(200e3, Jc1)
    q2_30, q2_100, q2_200   = q_gamma_nuc(30e3, Jc2),  q_gamma_nuc(100e3, Jc2),  q_gamma_nuc(200e3, Jc2)
    q2p_30, q2p_100, q2p_200 = q_gamma_nuc(30e3, Jc2p), q_gamma_nuc(100e3, Jc2p), q_gamma_nuc(200e3, Jc2p)
    he_boost = (q2_100 - q2p_100) / q2p_100

    def slp(xi, d_kpc, qa, qb):
        return np.log(((q1_200 + xi * qb) * np.exp(-d_kpc * kap200)) / ((q1_30 + xi * qa) * np.exp(-d_kpc * kap30))) / np.log(200.0 / 30.0)
    def solve_cap(targ, d_kpc, qa, qb):
        if slp(0.0, d_kpc, qa, qb) >= targ: return 0.0
        if slp(1.0, d_kpc, qa, qb) <= targ: return 1.0
        return optimize.brentq(lambda x: slp(x, d_kpc, qa, qb) - targ, 0.0, 1.0)

    a_in1  = slp(1.0, 8.0, q2_30, q2_200)
    a_out1 = slp(1.0, 4.0, q2_30, q2_200)
    return dict(
        a_in1=a_in1, a_out1=a_out1,
        sig_in_st=(a_in1 + 2.99) / SIG_IN_STAT, sig_in_tot=(a_in1 + 2.99) / SIG_IN_TOT,
        sig_out_st=(a_out1 + 2.99) / SIG_OUT_STAT, sig_out_tot=(a_out1 + 2.99) / SIG_OUT_TOT,
        xi_in_st=solve_cap(-2.99 + 2*SIG_IN_STAT, 8.0, q2_30, q2_200),
        xi_in_p=solve_cap(-2.99 + 2*SIG_IN_STAT, 8.0, q2p_30, q2p_200),
        xi_out_st=solve_cap(-2.99 + 2*SIG_OUT_STAT, 4.0, q2_30, q2_200),
        xi_in_tot=solve_cap(-2.99 + 2*SIG_IN_TOT, 8.0, q2_30, q2_200),
        xi_out_tot=solve_cap(-2.99 + 2*SIG_OUT_TOT, 4.0, q2_30, q2_200),
        he_boost=he_boost, Jc1=Jc1, Jc2=Jc2,
        q1_30=q1_30, q1_200=q1_200, q2_30=q2_30, q2_200=q2_200,
    )

print("\nEPOS-LHC (published Table 1 + Table S2) diffuse gamma-ray bounds across Comp-1 Rc1:")
print(f"  {'Rc1':>4} | {'a_in(1)':>7} {'s_in(s/t)':>9} {'a_out(1)':>8} {'s_out(s/t)':>10} | {'xi_in(st)':>9} {'xi_in(pOnly)':>12} {'xi_out(st)':>10} | {'xi_in(tot)':>10} {'xi_out(tot)':>11} | {'He_100T':>7}")
diff_epos = {}
for Rc1_P in [0.3, 0.5, 1.0, 2.0, np.inf]:
    d = eval_diffuse_bounds(fits_epos[Rc1_P])
    diff_epos[Rc1_P] = d
    rc_s = "inf" if not np.isfinite(Rc1_P) else f"{Rc1_P:.1f}"
    print(f"  {rc_s:>4} | {d['a_in1']:7.2f} {d['sig_in_st']:4.1f}/{d['sig_in_tot']:3.1f}  {d['a_out1']:8.2f} {d['sig_out_st']:4.1f}/{d['sig_out_tot']:3.1f}  | "
          f"{d['xi_in_st']:9.3f} {d['xi_in_p']:12.3f} {d['xi_out_st']:10.3f} | "
          f"{d['xi_in_tot']:10.3f} {d['xi_out_tot']:11.3f} | {100*d['he_boost']:6.1f}%")

xi_in_epos_st   = max(v["xi_in_st"]  for v in diff_epos.values())
xi_out_epos_st  = max(v["xi_out_st"] for v in diff_epos.values())
xi_in_epos_tot  = max(v["xi_in_tot"] for v in diff_epos.values())
xi_out_epos_tot = max(v["xi_out_tot"] for v in diff_epos.values())
assert 0.37 <= xi_in_epos_st <= 0.40  # verifies ~0.38 for EPOS-LHC!

# 200/10 TeV column-density-independent ratio at xi=1 (EPOS-LHC, Rc1=1.0 PV)
d_bm = diff_epos[1.0]
q1_10 = q_gamma_nuc(10e3, d_bm["Jc1"]); q2_10 = q_gamma_nuc(10e3, d_bm["Jc2"])
R200_10_xi1 = (((d_bm["q1_200"] + d_bm["q2_200"]) * np.exp(-4.0 * kap200)) / (q1_10 + q2_10)) / ((200.0 / 10.0)**(-2.99))
print(f"\nEPOS-LHC worst-case 2-sigma bounds across Rc1 in [0.3 PV, inf):")
print(f"  Stat-only (2305.05372 stat err):   xi_in <= {xi_in_epos_st:.3f}, xi_out <= {xi_out_epos_st:.3f}")
print(f"  Stat+Sys  (quadrature Table I):    xi_in <= {xi_in_epos_tot:.3f}, xi_out <= {xi_out_epos_tot:.3f}")
print(f"  Column-density-independent 200/10 TeV ratio at xi=1 (Rc1=1 PV): {R200_10_xi1:.2f}x KM2A ({0.50*R200_10_xi1:.2f}x if f_had(10 TeV)=0.50)")

print("\nHadronic-model & binned-data bracket for diffuse gamma-ray bounds (Rc1 = 1.0 PV):")
for src in ["DBPL", "BINNED"]:
    for mod in ["EPOS-LHC", "QGSJET-II-04", "SIBYLL 2.3d"]:
        dm = eval_diffuse_bounds(fits_all_him[(mod, src)])
        print(f"  {mod:12s} ({src:6s}): a_in(1)={dm['a_in1']:.2f} ({dm['sig_in_st']:.1f}s st / {dm['sig_in_tot']:.1f}s tot) | "
              f"xi_in(st/tot)={dm['xi_in_st']:.3f}/{dm['xi_in_tot']:.3f} | xi_out(st/tot)={dm['xi_out_st']:.3f}/{dm['xi_out_tot']:.3f}")

# --- MATCHED-BAND SOURCE CALORIMETRY COMPARISON (USING DIFFUSE-GAMMA-CONSISTENT xi!) ---
print("\n--- MATCHED-BAND CALORIMETRY AT DIFFUSE-GAMMA-CONSISTENT xi ---")
f_band_03_33 = np.log(3.3 / 0.3) / np.log(3.3e6)  # 0.1600 (0.3-3.3 PeV for s=2.0)
f_band_01_33 = np.log(3.3 / 0.1) / np.log(3.3e6)  # 0.2330 (0.1-3.3 PeV for s=2.0)
L_dem_03_xi1   = L_cal[1.0/3.0]["m03"]            # 5.07e38 erg/s (EPOS-LHC, dh=1/3, xi=1)
L_dem_03_xiin  = xi_in_epos_st  * L_dem_03_xi1
L_dem_03_xiout = xi_out_epos_st * L_dem_03_xi1
L_dem_01_xiin  = xi_in_epos_st  * L_cal[1.0/3.0]["m01"]
L_dem_01_xiout = xi_out_epos_st * L_cal[1.0/3.0]["m01"]

# Type IIb/IIn (Type II*) SNR cases:
nu_II_nom  = 0.004 * (0.0163 / YR_S)    # 0.4% of Rozwadowska+ 2021 CCSN rate 1.63/cen
nu_II_hi   = 0.004 * (0.0300 / YR_S)    # 0.4% of 3.0/cen
nu_II_C20  = 1.0e-4 / YR_S              # Cristofari+ 2020 (2007.04294): ~1 per 10^4 yr
L_sup_nom_03 = 0.10 * f_band_03_33 * (nu_II_nom * 1.0e51)
L_sup_hi_03  = 0.10 * f_band_03_33 * (nu_II_hi  * 3.0e51)
L_sup_hi_01  = 0.10 * f_band_01_33 * (nu_II_hi  * 3.0e51)
L_sup_C20_03_e10 = 0.10 * f_band_03_33 * (nu_II_C20 * 1.0e52)   # E_SN=1e52 erg, eta=0.10
L_sup_C20_03_e22 = 0.22 * f_band_03_33 * (nu_II_C20 * 1.0e52)   # Cristofari+ xi_SN=0.22

# Compact YMSCs & Microquasars (matched 0.3-3.3 PeV band, s=2.0, eta=0.10)
L_sup_YMSC_03 = 0.10 * f_band_03_33 * 1.5e40
L_sup_MQ_lo_03 = 0.10 * f_band_03_33 * (10.0 * 1.3e39)
L_sup_MQ_hi_03 = 0.10 * f_band_03_33 * (10.0 * 1.0e40)

print(f"Matched-band demand (EPOS-LHC, dh=1/3, Rc1=1.0 PV):")
print(f"  0.3-3.3 PeV: xi=1 -> {L_dem_03_xi1:.2e} | xi_in={xi_in_epos_st:.3f} -> {L_dem_03_xiin:.2e} | xi_out={xi_out_epos_st:.3f} -> {L_dem_03_xiout:.2e} erg/s")
print(f"  0.1-3.3 PeV: xi=1 -> {L_cal[1.0/3.0]['m01']:.2e} | xi_in={xi_in_epos_st:.3f} -> {L_dem_01_xiin:.2e} | xi_out={xi_out_epos_st:.3f} -> {L_dem_01_xiout:.2e} erg/s")
print(f"Rare Type IIb/IIn (Type II*) SNR matched-band supply vs demand (0.3-3.3 PeV, f_band={f_band_03_33:.3f}):")
print(f"  Nominal (0.4%x1.63/cen, 1e51 erg):      sup={L_sup_nom_03:.2e} -> demand/sup = {L_dem_03_xiin/L_sup_nom_03:.2f}x (xi_in), {L_dem_03_xiout/L_sup_nom_03:.2f}x (xi_out), {L_dem_03_xi1/L_sup_nom_03:.1f}x (xi=1)")
print(f"  Upper   (0.4%x3.0/cen,  3e51 erg):      sup={L_sup_hi_03:.2e} -> demand/sup = {L_dem_03_xiin/L_sup_hi_03:.2f}x (xi_in), {L_dem_03_xiout/L_sup_hi_03:.2f}x (xi_out), {L_dem_03_xi1/L_sup_hi_03:.2f}x (xi=1)")
print(f"  Upper   (matched 0.1-3.3 PeV band):     sup={L_sup_hi_01:.2e} -> demand/sup = {L_dem_01_xiin/L_sup_hi_01:.2f}x (xi_in), {L_dem_01_xiout/L_sup_hi_01:.2f}x (xi_out)")
print(f"  Cristofari+20 II* (1e-4/yr, 1e52 erg):  sup={L_sup_C20_03_e10:.2e} (eta=0.10) to {L_sup_C20_03_e22:.2e} (xi_SN=0.22) -> MEETS/EXCEEDS demand!")
print(f"Compact YMSC WTS (1.5e40 erg/s, 0.3-3.3 PeV): sup={L_sup_YMSC_03:.2e} -> sup/demand = {L_sup_YMSC_03/L_dem_03_xiin:.2f}x (xi_in), {L_sup_YMSC_03/L_dem_03_xiout:.2f}x (xi_out) [demand/sup = {L_dem_03_xiin/L_sup_YMSC_03:.2f}x, {L_dem_03_xiout/L_sup_YMSC_03:.2f}x]")
print(f"Microquasars (N=10, 1.3e39-1e40, 0.3-3.3 PeV): sup={L_sup_MQ_lo_03:.2e} - {L_sup_MQ_hi_03:.2e} erg/s")
assert 1.00 <= L_dem_03_xiin / L_sup_hi_03 <= 1.15 and 1.25 <= L_dem_03_xiout / L_sup_hi_03 <= 1.45

# --- ACTUAL MUKHOPADHYAY ET AL. (2023, arXiv:2301.08902) GWTS BUMP SPECTRUM TEST ---
print("\n--- ACTUAL MUKHOPADHYAY ET AL. (2023, arXiv:2301.08902) GWTS BUMP TEST ---")
# Digitized directly from Fig. 5 (proton_fiducial.pdf & He_fiducial.pdf, Model 2) of arXiv:2301.08902:
# Wind modulation suppresses backstreaming CRs below ~4 PeV (p) / ~15 PeV (He), producing a post-knee bump peaking at ~20 PeV (p) / ~40 PeV (He).
E_gwts_pts = np.array([3.0e6, 3.7e6, 5.0e6, 7.0e6, 1.0e7, 1.5e7, 2.0e7, 2.5e7, 3.0e7, 4.0e7, 5.0e7, 6.0e7, 8.0e7])
E3J_gwts_p = np.array([1.0e1, 1.0e2, 1.5e3, 1.5e4, 7.0e4, 2.0e5, 2.8e5, 2.5e5, 1.6e5, 4.0e4, 6.0e3, 6.0e2, 5.0e0])

def Jp_gwts_actual(Eg):
    Eg = np.asarray(Eg, dtype=float)
    lE3J = np.interp(np.log10(Eg), np.log10(E_gwts_pts), np.log10(E3J_gwts_p), left=-30.0, right=-30.0)
    return (10.0**lE3J) / (Eg**3)

def JHe_gwts_actual(Eg):
    Eg = np.asarray(Eg, dtype=float)
    return (2.7 / 2.8) * (1.0 / 8.0) * Jp_gwts_actual(Eg / 2.0)

Jgwts_actual_nuc = lambda EN: Jp_gwts_actual(EN) + 0.93 * 16.0 * JHe_gwts_actual(4.0 * EN)

qg_30, qg_100, qg_200, qg_40, qg_631 = [q_gamma_nuc(e * 1e3, Jgwts_actual_nuc) for e in [30, 100, 200, 39.8, 631.0]]
qbg_30  = d_bm["q1_30"]  + xi_in_epos_st * d_bm["q2_30"]
qbg_100 = q_gamma_nuc(100e3, d_bm["Jc1"]) + xi_in_epos_st * q_gamma_nuc(100e3, d_bm["Jc2"])
qbg_200 = d_bm["q1_200"] + xi_in_epos_st * d_bm["q2_200"]
qbg_40  = q_gamma_nuc(39.8e3, d_bm["Jc1"]) + xi_in_epos_st * q_gamma_nuc(39.8e3, d_bm["Jc2"])
qbg_631 = q_gamma_nuc(631.0e3, d_bm["Jc1"]) + xi_in_epos_st * q_gamma_nuc(631.0e3, d_bm["Jc2"])

a_out_no_gwts = np.log((qbg_200 * np.exp(-4*kap200)) / (qbg_30 * np.exp(-4*kap30))) / np.log(200.0 / 30.0)
a_out_wi_gwts = np.log(((qbg_200 + qg_200) * np.exp(-4*kap200)) / ((qbg_30 + qg_30) * np.exp(-4*kap30))) / np.log(200.0 / 30.0)
# Outer Galaxy 631/39.8 TeV flux ratio vs LHAASO-KM2A Supp. Table S3 (arXiv:2305.05372):
#   phi(39.8 TeV) = 1.09e-14, phi(631.0 TeV) = 2.77e-18 -> ratio = 2.541e-4
r_obs_631 = 2.77e-18 / 1.09e-14
r_no_gwts = (qbg_631 * np.exp(-4*kap631)) / (qbg_40 * np.exp(-4*kap40))
r_wi_gwts = ((qbg_631 + qg_631) * np.exp(-4*kap631)) / ((qbg_40 + qg_40) * np.exp(-4*kap40))

print(f"Actual GWTS bump fraction of background emissivity (xi_bg={xi_in_epos_st:.3f}):")
print(f"  30 TeV: {100*qg_30/qbg_30:.2f}% | 100 TeV: {100*qg_100/qbg_100:.2f}% | 200 TeV: {100*qg_200/qbg_200:.2f}% | 631 TeV: {100*qg_631/qbg_631:.2f}%")
print(f"  Outer 30-200 TeV slope: without GWTS = {a_out_no_gwts:.4f}, with actual GWTS bump = {a_out_wi_gwts:.4f} (Delta_alpha = {a_out_wi_gwts - a_out_no_gwts:+.4f})")
print(f"  Outer 631/39.8 TeV ratio (obs={r_obs_631:.2e}): without GWTS = {r_no_gwts:.2e} ({r_no_gwts/r_obs_631:.2f}x obs), with GWTS = {r_wi_gwts:.2e} ({r_wi_gwts/r_obs_631:.2f}x obs)")
assert abs(a_out_wi_gwts - a_out_no_gwts) < 0.02 and 0.7 <= r_wi_gwts / r_obs_631 <= 1.2

# ==============================================================================
# SECTION 4 (CONSTRAINT 4): DIFFUSE-GAMMA vs PeV DIPOLE & SELF-CONSISTENT TWO-ZONE TRANSPORT
# ==============================================================================
print("\n" + "=" * 86)
print("SECTION 4 (CONSTRAINT 4): DIFFUSE-GAMMA vs PeV DIPOLE & SELF-CONSISTENT TWO-ZONE MODEL")
print("=" * 86)

# 4A. Direct harmonic fit check of IceTop 1.62 PeV R.A. projection (Table 3 of arXiv:1603.01227)
ra_deg = np.array([350,330,310,290,270,250,230,210,190,170,150,130,110,90,70,50,30,10], dtype=float)
ri_it = np.array([18.29,15.79,8.99,6.56,10.44,6.02,11.14,8.23,-0.99,2.75,-1.61,-11.94,-21.35,-21.95,-20.22,-17.69,0.00,12.26]) * 1e-4
A1_icetop = np.hypot((2.0/len(ra_deg))*np.sum(ri_it*np.cos(np.deg2rad(ra_deg))),
                     (2.0/len(ra_deg))*np.sum(ri_it*np.sin(np.deg2rad(ra_deg))))
print(f"4A. IceTop 1.62 PeV Table 3 direct R.A. dipole amplitude: A1 = {A1_icetop:.3e} (benchmark delta_obs = 1.6e-3; 3D ceiling 3.0e-3)")
assert 1.45e-3 <= A1_icetop <= 1.65e-3

f2_all_cons = 0.35  # conservative benchmark (exact EPOS-LHC Rc1=1 PV value is ~0.47)
f2_all_bm   = fits_epos[1.0]["f2p_16"] * fp_16 + fits_epos[1.0]["f2h_16"] * fHe_16
delta_obs   = 1.6e-3
D_Cyg_1p6   = 3.0e26 * (1600.0**0.7)  # Cao+ 2024 (arXiv:2310.10100)
D_ISM_1p6   = {}

print(f"\nLocal PeV bubble steady & finite-cocoon bounds (f2_all = {f2_all_cons:.2f} conservative; EPOS-LHC Rc1=1 PV = {f2_all_bm:.2f}):")
for dh in [0.30, 1.0/3.0, 0.40, 0.50]:
    D_val = D10_bm * (30.0**0.50) * ((1.6e6 / 300.0)**dh)
    D_ISM_1p6[dh] = D_val
    d_inf_1p5 = f2_all_cons * (3.0 * D_val) / (C_CMS * 1.5 * KPC_CM)
    d_inf_0p7 = f2_all_cons * (3.0 * D_val) / (C_CMS * 0.7 * KPC_CM)
    D_inf_cap = delta_obs * C_CMS * (1.5 * KPC_CM) / (3.0 * f2_all_cons)
    # Exact finite two-zone source-centered cocoon bound (4x tighter boundary-cliff minimum at r = R_c / (2*(1-1/eta))):
    # Solve f2 * 12 * (1 - D_loc/D_val) * D_loc / (c * R_c) = delta_obs
    D_coc_cap = optimize.brentq(lambda D: f2_all_cons * 12.0 * (1.0 - D/D_val) * D / (C_CMS * 1.5 * KPC_CM) - delta_obs, 1e25, 0.4*D_val)
    r_s_burst_pc = (delta_obs * C_CMS * (1.5 * KPC_CM)**2 / (6.0 * f2_all_cons * D_val)) / PC_CM
    P_geom = (r_s_burst_pc / 1500.0)**2
    print(f"  dh={dh:.3f}: D_ISM={D_val:.2e} | d_inf(1.5kpc)={d_inf_1p5:.3e} ({d_inf_1p5/delta_obs:4.1f}x) | "
          f"inf-med D_loc/D_ISM<={D_inf_cap/D_val:.4f} | 2-zone cocoon D_loc/D_ISM<={D_coc_cap/D_val:.4f} | burst r_s<={r_s_burst_pc:.1f} pc (P={P_geom:.2e})")

D_ISM_kolm = D_ISM_1p6[1.0 / 3.0]
D_inf_cap_1p5 = delta_obs * C_CMS * (1.5 * KPC_CM) / (3.0 * f2_all_cons)
D_coc_cap_1p5_16 = optimize.brentq(lambda D: f2_all_cons * 12.0 * (1.0 - D/D_ISM_kolm) * D / (C_CMS * 1.5 * KPC_CM) - 1.6e-3, 1e25, 0.4*D_ISM_kolm)
D_coc_cap_1p5_30 = optimize.brentq(lambda D: f2_all_cons * 12.0 * (1.0 - D/D_ISM_kolm) * D / (C_CMS * 1.5 * KPC_CM) - 3.0e-3, 1e25, 0.4*D_ISM_kolm)
eta_Cyg = D_ISM_kolm / D_Cyg_1p6
d_min_cyg_1p5 = f2_all_cons * 12.0 * (1.0 - 1.0/eta_Cyg) * D_Cyg_1p6 / (C_CMS * 1.5 * KPC_CM)
d_min_cyg_1p0 = f2_all_cons * 12.0 * (1.0 - 1.0/eta_Cyg) * D_Cyg_1p6 / (C_CMS * 1.0 * KPC_CM)
d_min_d30_1p0 = f2_all_cons * 12.0 * (1.0 - 1.0/30.0) * (D_ISM_kolm / 30.0) / (C_CMS * 1.0 * KPC_CM)
L_src_cyg = 4.0 * np.pi * (1.0 * KPC_CM) * D_Cyg_1p6 * u_loc2
print(f"  Finite two-zone cocoon cap (R_c=1.5 kpc, dh=1/3, f2=0.35):")
print(f"    delta<=1.6e-3: D_loc <= {D_coc_cap_1p5_16:.2e} cm^2/s (eta_D >= {D_ISM_kolm/D_coc_cap_1p5_16:.1f})")
print(f"    delta<=3.0e-3: D_loc <= {D_coc_cap_1p5_30:.2e} cm^2/s (eta_D >= {D_ISM_kolm/D_coc_cap_1p5_30:.1f})")
print(f"  LHAASO Cygnus Bubble (2310.10100): D_Cyg(1.6 PeV) = {D_Cyg_1p6:.2e} cm^2/s (eta_D = {eta_Cyg:.1f})")
print(f"    Exact cocoon d_min at D_Cyg: {d_min_cyg_1p5:.2e} (R_c=1.5 kpc), {d_min_cyg_1p0:.2e} (R_c=1.0 kpc); vs D/30 at R_c=1.0 kpc: {d_min_d30_1p0:.2e}")
print(f"    Single local source power at r_s=1 kpc (D_Cyg, EPOS-LHC u_loc2): {L_src_cyg:.2e} erg/s")
assert D_Cyg_1p6 < D_coc_cap_1p5_16 and d_min_d30_1p0 > 3.0e-3

# 4B. Exact Verification of (1) 3D Slab-Halo Green's Function and (2) Two-Zone Dielectric-Sphere Green's Function
def green_unit_exact(u):
    u = np.asarray(u, dtype=float)
    val = np.empty_like(u); grad = np.empty_like(u)
    sm = u < 0.25
    if np.any(sm):
        us = u[sm]; v = (1.0 / us) - np.log(2.0); g = -1.0 / us**2
        for m in range(1, 35):
            sgn = -1.0 if (m % 2 == 1) else 1.0
            r = np.sqrt(us**2 + (2.0 * m)**2)
            v += 2.0 * sgn * (1.0 / r - 1.0 / (2.0 * m))
            g -= 2.0 * sgn * us / r**3
        val[sm], grad[sm] = v, g
    lg = ~sm
    if np.any(lg):
        ul = u[lg]; v = np.zeros_like(ul); g = np.zeros_like(ul)
        for k in range(25):
            fac = (2.0 * k + 1.0) * np.pi / 2.0; arg = fac * ul
            v += 2.0 * special.k0(arg); g -= 2.0 * fac * special.k1(arg)
        val[lg], grad[lg] = v, g
    return val, grad

def green_unit_ref(u):
    v = (1.0 / u) - np.log(2.0); g = -1.0 / u**2
    for m in range(1, 2000):
        sgn = -1.0 if (m % 2 == 1) else 1.0
        r = np.sqrt(u**2 + (2.0 * m)**2)
        v += 2.0 * sgn * (1.0 / r - 1.0 / (2.0 * m))
        g -= 2.0 * sgn * u / r**3
    return v, g

u_chk = np.array([0.02, 0.24, 0.26, 0.50, 1.0, 2.0, 3.5])
ve, ge = green_unit_exact(u_chk)
vr, gr = green_unit_ref(u_chk)
max_rel_v = np.max(np.abs(ve - vr) / vr)
max_rel_g = np.max(np.abs(ge - gr) / np.abs(gr))
assert max_rel_v < 1e-6 and max_rel_g < 1e-6

# Verify two-zone dielectric-sphere boundary conditions (n and D dn/dr continuity at r=R_b)
max_bc_err = 0.0
Rb_chk, D1_chk, D2_chk = 1.0, 1.0/30.0, 1.0
for rs in [0.4, 0.999, 1.001, 2.5]:
    nm = np_ = jm = jp = 0.0
    mu = np.cos(0.7)
    for l in range(45):
        Pl = special.eval_legendre(l, mu)
        if rs > Rb_chk:
            Al = (2*l + 1) / (l*D1_chk + (l+1)*D2_chk) / (rs**(l+1))
            Bl = (Al * Rb_chk**l - (1.0/D2_chk)*(Rb_chk**l / rs**(l+1))) * Rb_chk**(l+1)
            nm  += Al * Rb_chk**l * Pl
            np_ += ((1.0/D2_chk)*(Rb_chk**l / rs**(l+1)) + Bl / Rb_chk**(l+1)) * Pl
            jm  += D1_chk * l * Al * Rb_chk**(l-1) * Pl
            jp  += D2_chk * ((1.0/D2_chk)*(l * Rb_chk**(l-1) / rs**(l+1)) - (l+1) * Bl / Rb_chk**(l+2)) * Pl
        else:
            El = (2*l + 1) / (l*D1_chk + (l+1)*D2_chk) * (rs**l)
            Cl = (El / Rb_chk**(l+1) - (1.0/D1_chk)*(rs**l / Rb_chk**(l+1))) / Rb_chk**l
            nm  += ((1.0/D1_chk)*(rs**l / Rb_chk**(l+1)) + Cl * Rb_chk**l) * Pl
            np_ += (El / Rb_chk**(l+1)) * Pl
            jm  += D1_chk * (-(1.0/D1_chk)*((l+1)*rs**l / Rb_chk**(l+2)) + l * Cl * Rb_chk**(l-1)) * Pl
            jp  += D2_chk * (-(l+1) * El / Rb_chk**(l+2)) * Pl
    max_bc_err = max(max_bc_err, abs(nm - np_), abs(jm - jp))
assert max_bc_err < 1e-13
print(f"\n4B. Green's function verification: 3D halo max_rel_G={max_rel_v:.2e}, max_rel_dG={max_rel_g:.2e} | "
      f"Two-zone sphere BC max_err={max_bc_err:.2e}")

u_tab = np.geomspace(1e-4, 25.0, 4000); lu_tab = np.log(u_tab)
gv_tab, gg_tab = green_unit_exact(u_tab)
lgv_tab, lgg_tab = np.log(gv_tab), np.log(-gg_tab)

def green_lookup(rho, H_kpc):
    u = np.clip(rho / H_kpc, 1e-4, 25.0); lu = np.log(u)
    return np.exp(np.interp(lu, lu_tab, lgv_tab)) / H_kpc, -np.exp(np.interp(lu, lu_tab, lgg_tab)) / (H_kpc**2)

# 4C. Discrete PeVatron Population Monte Carlo (4,000 realizations/N_act): Homogeneous Isotropic & Global Anisotropic
R_SUN = 8.2
def sample_galactic_sources(rng, n_real, N_act, R_max=16.0):
    Rg = np.linspace(0.0, R_max, 2000); R1 = 0.55
    pdf = Rg * ((Rg + R1) / (R_SUN + R1))**1.64 * np.exp(-4.01 * (Rg - R_SUN) / (R_SUN + R1))
    cdf = np.cumsum(pdf); cdf /= cdf[-1]
    R = np.interp(rng.random((n_real, N_act)), cdf, Rg)
    phi = rng.uniform(0.0, 2.0 * np.pi, size=(n_real, N_act))
    return R * np.cos(phi), R * np.sin(phi)

def build_sightline_grid(lmin, lmax, nl=14, ns=14, smax=18.0):
    ls = np.deg2rad(np.linspace(lmin + 2.5, lmax - 2.5, nl))
    ss = np.linspace(0.6, smax, ns)
    L, S = np.meshgrid(ls, ss)
    xs = R_SUN - S * np.cos(L); ys = S * np.sin(L)
    Rs = np.sqrt(xs**2 + ys**2)
    w = np.where(Rs <= 16.0, np.exp(-Rs / 6.0) + 1.5 * np.exp(-0.5 * ((Rs - 4.5) / 1.8)**2), 0.0).ravel()
    w /= np.sum(w)
    return xs.ravel(), ys.ravel(), w

xin, yin, win = build_sightline_grid(15.0, 125.0)
xout, yout, wout = build_sightline_grid(125.0, 235.0)
R_in, phi_in   = np.sqrt(xin**2 + yin**2 + 1e-10), np.arctan2(yin, xin)
R_out, phi_out = np.sqrt(xout**2 + yout**2 + 1e-10), np.arctan2(yout, xout)
r_in_sun  = np.sqrt((xin - R_SUN)**2 + yin**2)
r_out_sun = np.sqrt((xout - R_SUN)**2 + yout**2)

rng = np.random.default_rng(2026)
n_real = 4000
delta_cap = 3.0e-3
eps_ani = 0.03
H_eff = H_bm_kpc / np.sqrt(eps_ani)
N_LIST = [3, 5, 10, 20, 50, 100]

# Pre-sample identical realizations for clean apples-to-apples comparison across transport models!
src_samples = {N: sample_galactic_sources(rng, n_real, N) for N in N_LIST}
base_iso_cache = {}

print(f"\n4C. Homogeneous Transport 3D Halo MC ({n_real} realizations/N_act, H={H_bm_kpc} kpc, D_ISM={D_ISM_kolm:.2e} cm^2/s):")
print(f"    Stat-only EPOS-LHC criterion: xi_in<={xi_in_epos_st:.3f}, xi_out<={xi_out_epos_st:.3f}, delta<={delta_cap:.1e}")
print(f"    Stat+Sys  EPOS-LHC criterion: xi_in<={xi_in_epos_tot:.3f}, xi_out<={xi_out_epos_tot:.3f}, delta<={delta_cap:.1e}")
print(f"  {'N_act':>5} | {'ISO med(xi_in)':>14} {'P(gam)':>7} {'med(d)':>9} {'P(BOTH|st)':>10} {'P(BOTH|tot)':>11} | {'ANI med(d)':>10} {'P(gam)':>7} {'P(BOTH|st)':>10} {'P(BOTH|tot)':>11}")

mc_hom = {}
for N_act in N_LIST:
    sx, sy = src_samples[N_act]
    # Isotropic D_ISM (also cache exact base sightline sums & cocoon excesses in one pass!)
    dx_s, dy_s = R_SUN - sx, -sy
    rho_s = np.sqrt(dx_s**2 + dy_s**2 + 1e-10)
    gs, dgs = green_lookup(rho_s, H_bm_kpc)
    n_sun = np.sum(gs, axis=1)
    gx = np.sum(dgs * dx_s / rho_s, axis=1)
    gy = np.sum(dgs * dy_s / rho_s, axis=1)
    d_iso = f2_all_cons * (3.0 * D_ISM_kolm / (C_CMS * KPC_CM)) * np.sqrt(gx**2 + gy**2) / n_sun

    n_in = np.zeros(n_real); n_out = np.zeros(n_real)
    # Also accumulate unit-cocoon geometric excess sum((1/r_eff - 1/Rc) * w) for Rc=0.5 & Rc=1.0 in the SAME distance pass!
    exc_in_0p5  = np.zeros(n_real); exc_out_0p5 = np.zeros(n_real)
    exc_in_1p0  = np.zeros(n_real); exc_out_1p0 = np.zeros(n_real)
    for k in range(0, len(xin), 49):
        rk = np.sqrt((xin[k:k+49][None, :, None] - sx[:, None, :])**2 + (yin[k:k+49][None, :, None] - sy[:, None, :])**2 + 1e-10)
        gk, _ = green_lookup(rk, H_bm_kpc)
        wk = win[k:k+49][None, :]
        n_in += np.sum(np.sum(gk, axis=2) * wk, axis=1)
        rk_eff = np.maximum(rk, 0.05)
        exc_in_0p5 += np.sum(np.sum(np.where(rk < 0.5, 1.0/rk_eff - 2.0, 0.0), axis=2) * wk, axis=1)
        exc_in_1p0 += np.sum(np.sum(np.where(rk < 1.0, 1.0/rk_eff - 1.0, 0.0), axis=2) * wk, axis=1)
    for k in range(0, len(xout), 49):
        rk = np.sqrt((xout[k:k+49][None, :, None] - sx[:, None, :])**2 + (yout[k:k+49][None, :, None] - sy[:, None, :])**2 + 1e-10)
        gk, _ = green_lookup(rk, H_bm_kpc)
        wk = wout[k:k+49][None, :]
        n_out += np.sum(np.sum(gk, axis=2) * wk, axis=1)
        rk_eff = np.maximum(rk, 0.05)
        exc_out_0p5 += np.sum(np.sum(np.where(rk < 0.5, 1.0/rk_eff - 2.0, 0.0), axis=2) * wk, axis=1)
        exc_out_1p0 += np.sum(np.sum(np.where(rk < 1.0, 1.0/rk_eff - 1.0, 0.0), axis=2) * wk, axis=1)

    base_iso_cache[N_act] = (dx_s, dy_s, rho_s, gs, dgs, n_in, n_out, exc_in_0p5, exc_out_0p5, exc_in_1p0, exc_out_1p0)
    xi_in = n_in / n_sun; xi_out = n_out / n_sun
    cg_st  = (xi_in <= xi_in_epos_st)  & (xi_out <= xi_out_epos_st)
    cg_tot = (xi_in <= xi_in_epos_tot) & (xi_out <= xi_out_epos_tot)

    # Global azimuthal anisotropic diffusion (eps=0.03, D_par=D_ISM)
    R_src = np.sqrt(sx**2 + sy**2 + 1e-10); phi_src = np.arctan2(sy, sx)
    dR_s = R_SUN - R_src
    dphi_s = np.arctan2(np.sin(-phi_src), np.cos(-phi_src))
    dpar_s = 0.5 * (R_SUN + R_src) * dphi_s
    rp_s = np.sqrt(dpar_s**2 + (dR_s**2) / eps_ani + 1e-10)
    gs_a, dgs_a = green_lookup(rp_s, H_eff)
    n_sun_a = np.sum(gs_a, axis=1)
    gx_a = np.sum(dgs_a * dR_s / rp_s, axis=1)
    gy_a = np.sum(dgs_a * dpar_s / rp_s, axis=1)
    d_ani = f2_all_cons * (3.0 * D_ISM_kolm / (C_CMS * KPC_CM)) * np.sqrt(gx_a**2 + gy_a**2) / n_sun_a

    n_in_a = np.zeros(n_real); n_out_a = np.zeros(n_real)
    for k in range(0, len(xin), 49):
        dRk = R_in[k:k+49][None, :, None] - R_src[:, None, :]
        dph = phi_in[k:k+49][None, :, None] - phi_src[:, None, :]
        dph = np.arctan2(np.sin(dph), np.cos(dph))
        dpark = 0.5 * (R_in[k:k+49][None, :, None] + R_src[:, None, :]) * dph
        rpk = np.sqrt(dpark**2 + (dRk**2) / eps_ani + 1e-10)
        gk, _ = green_lookup(rpk, H_eff)
        n_in_a += np.sum(np.sum(gk, axis=2) * win[k:k+49][None, :], axis=1)
    for k in range(0, len(xout), 49):
        dRk = R_out[k:k+49][None, :, None] - R_src[:, None, :]
        dph = phi_out[k:k+49][None, :, None] - phi_src[:, None, :]
        dph = np.arctan2(np.sin(dph), np.cos(dph))
        dpark = 0.5 * (R_out[k:k+49][None, :, None] + R_src[:, None, :]) * dph
        rpk = np.sqrt(dpark**2 + (dRk**2) / eps_ani + 1e-10)
        gk, _ = green_lookup(rpk, H_eff)
        n_out_a += np.sum(np.sum(gk, axis=2) * wout[k:k+49][None, :], axis=1)
    xi_in_a = n_in_a / n_sun_a; xi_out_a = n_out_a / n_sun_a
    cg_a_st  = (xi_in_a <= xi_in_epos_st)  & (xi_out_a <= xi_out_epos_st)
    cg_a_tot = (xi_in_a <= xi_in_epos_tot) & (xi_out_a <= xi_out_epos_tot)

    p_iso_st  = np.mean(cg_st  & (d_iso <= delta_cap))
    p_iso_tot = np.mean(cg_tot & (d_iso <= delta_cap))
    p_ani_st  = np.mean(cg_a_st  & (d_ani <= delta_cap))
    p_ani_tot = np.mean(cg_a_tot & (d_ani <= delta_cap))
    mc_hom[N_act] = (p_iso_st, p_iso_tot, p_ani_st, p_ani_tot)
    print(f"  {N_act:5d} | {np.median(xi_in):14.2f} {np.mean(cg_st):7.4f} {np.median(d_iso):9.2e} {p_iso_st:10.5f} {p_iso_tot:11.5f} | "
          f"{np.median(d_ani):10.2e} {np.mean(cg_a_st):7.4f} {p_ani_st:10.5f} {p_ani_tot:11.5f}")

assert all(mc_hom[N][0] == 0.0 for N in N_LIST)
assert all(mc_hom[N][2] < 1.0e-3 for N in [5, 10, 20, 50, 100])

# 4D. Self-Consistent Two-Zone Locally Suppressed Diffusion MC
#     Uses exact cached base halo sums + self-consistent interior density/current/sightline updates!
print(f"\n4D. Self-Consistent Two-Zone Locally Suppressed Diffusion MC ({n_real} realizations/N_act, EPOS-LHC stat 2-sigma):")

def run_twozone_IIa(Rb_kpc, eta_D):
    """Model IIa: Sun-centered local slow-diffusion cavity (radius Rb, D_loc = D_ISM / eta_D)."""
    fac_ext = 3.0 / (1.0 + 2.0 * eta_D)
    fac_img = 2.0 * (eta_D - 1.0) / (1.0 + 2.0 * eta_D)
    in_mask_in  = r_in_sun < Rb_kpc
    in_mask_out = r_out_sun < Rb_kpc
    out = {}
    for N_act in N_LIST:
        sx, sy = src_samples[N_act]
        dx_s, dy_s, rho_s, gs, dgs, n_in_b, n_out_b, _, _, _, _ = base_iso_cache[N_act]
        inside = rho_s < Rb_kpc
        g_sun = np.where(inside, eta_D * (1.0 / rho_s - 1.0 / Rb_kpc) + 1.0 / Rb_kpc + (gs - 1.0 / rho_s), gs)
        n_sun = np.sum(g_sun, axis=1)
        j_mag = np.where(inside,
                         (1.0 / rho_s**2) - (rho_s / Rb_kpc**3) * fac_img + (-dgs - 1.0 / rho_s**2) * fac_ext,
                         fac_ext * (-dgs))
        jx = np.sum(j_mag * dx_s / rho_s, axis=1)
        jy = np.sum(j_mag * dy_s / rho_s, axis=1)
        delta = f2_all_cons * (3.0 * D_ISM_kolm / (C_CMS * KPC_CM)) * np.sqrt(jx**2 + jy**2) / n_sun

        def add_local_excess(n_base, xp, yp, wp, mask_p):
            if not np.any(mask_p):
                return n_base
            xpk, ypk, wpk = xp[mask_p], yp[mask_p], wp[mask_p]
            rk = np.sqrt((xpk[None, :, None] - sx[:, None, :])**2 + (ypk[None, :, None] - sy[:, None, :])**2 + 1e-10)
            xr = (xpk - R_SUN)[None, :, None]; yr = ypk[None, :, None]
            srx = (sx - R_SUN)[:, None, :]; sry = sy[:, None, :]
            rs2 = np.maximum(srx**2 + sry**2, 1e-10)
            ix = (Rb_kpc**2 / rs2) * srx; iy = (Rb_kpc**2 / rs2) * sry
            r_img = np.sqrt((xr - ix)**2 + (yr - iy)**2 + 1e-10)
            excess = np.where(rho_s[:, None, :] < Rb_kpc,
                              (eta_D - 1.0) * np.maximum(0.0, (1.0 / rk) - (Rb_kpc / np.sqrt(rs2)) / r_img), 0.0)
            return n_base + np.sum(np.sum(excess, axis=2) * wpk[None, :], axis=1)

        xi_in  = add_local_excess(n_in_b,  xin,  yin,  win,  in_mask_in)  / n_sun
        xi_out = add_local_excess(n_out_b, xout, yout, wout, in_mask_out) / n_sun
        cg = (xi_in <= xi_in_epos_st) & (xi_out <= xi_out_epos_st)
        cd = delta <= delta_cap
        out[N_act] = (np.mean(cg), np.median(delta), np.mean(cd), np.mean(cg & cd), np.mean(np.any(inside, axis=1)))
    return out

def run_twozone_IIb(Rc_kpc, eta_D, mask_distant=False):
    """Model IIb: Universal source-centered slow-diffusion cocoons (radius Rc, D_loc = D_ISM / eta_D)."""
    fac_ext = 3.0 / (1.0 + 2.0 * eta_D)
    out = {}
    for N_act in N_LIST:
        dx_s, dy_s, rho_s, gs, dgs, n_in_b, n_out_b, ei05, eo05, ei10, eo10 = base_iso_cache[N_act]
        inside = rho_s < Rc_kpc
        sun_in = np.any(inside, axis=1)
        g_sun = np.where(inside, gs + (eta_D - 1.0) * (1.0 / rho_s - 1.0 / Rc_kpc), gs)
        n_sun = np.sum(g_sun, axis=1)
        j_mag = np.where(inside, -dgs, np.where(sun_in[:, None], fac_ext * (-dgs), -dgs))
        jx = np.sum(j_mag * dx_s / rho_s, axis=1)
        jy = np.sum(j_mag * dy_s / rho_s, axis=1)
        delta = f2_all_cons * (3.0 * D_ISM_kolm / (C_CMS * KPC_CM)) * np.sqrt(jx**2 + jy**2) / n_sun

        if mask_distant:
            n_in, n_out = n_in_b, n_out_b
        else:
            ei, eo = (ei05, eo05) if Rc_kpc == 0.5 else (ei10, eo10)
            n_in  = n_in_b  + (eta_D - 1.0) * ei
            n_out = n_out_b + (eta_D - 1.0) * eo
        xi_in  = n_in / n_sun
        xi_out = n_out / n_sun
        cg = (xi_in <= xi_in_epos_st) & (xi_out <= xi_out_epos_st)
        cd = delta <= delta_cap
        f_area = N_act * (Rc_kpc / R_d_kpc)**2
        out[N_act] = (np.mean(cg), np.median(xi_in), np.mean(cd), np.mean(cg & cd), np.mean(sun_in), f_area)
    return out

res_IIa_0p5 = run_twozone_IIa(0.5, 30.0)
res_IIa_1p5 = run_twozone_IIa(1.5, 30.0)
res_IIb_d30 = run_twozone_IIb(0.5, 30.0, mask_distant=False)
res_IIb_cyg_unm = run_twozone_IIb(1.0, eta_Cyg, mask_distant=False)
res_IIb_cyg_msk = run_twozone_IIb(1.0, eta_Cyg, mask_distant=True)

print("\n  Model IIa (Sun-centered local cavity, eta_D=30): small R_b=0.5 kpc vs large R_b=1.5 kpc:")
print(f"  {'N_act':>5} | {'Rb=0.5 P(gam)':>13} {'med(d)':>9} {'P(BOTH)':>9} | {'Rb=1.5 P(gam)':>13} {'med(d)':>9} {'P(BOTH)':>9} {'P(src<1.5)':>10}")
for N_act in N_LIST:
    a05, a15 = res_IIa_0p5[N_act], res_IIa_1p5[N_act]
    print(f"  {N_act:5d} | {a05[0]:13.4f} {a05[1]:9.2e} {a05[3]:9.5f} | {a15[0]:13.4f} {a15[1]:9.2e} {a15[3]:9.5f} {a15[4]:10.4f}")

print(f"\n  Model IIb (Universal source-centered cocoons): R_c=0.5 kpc (eta=30) vs R_c=1.0 kpc (D_Cyg, eta={eta_Cyg:.1f}):")
print(f"  {'N_act':>5} | {'Rc=0.5,D/30 P(BOTH)':>19} | {'Rc=1.0 f_area':>13} {'Unm med(xi_in)':>14} {'Unm P(BOTH)':>11} | {'Msk P(BOTH)':>11} {'P(in coc)':>9}")
for N_act in N_LIST:
    b30, bu, bm = res_IIb_d30[N_act], res_IIb_cyg_unm[N_act], res_IIb_cyg_msk[N_act]
    print(f"  {N_act:5d} | {b30[3]:19.5f} | {bu[5]:13.3f} {bu[1]:14.2f} {bu[3]:11.5f} | {bm[3]:11.5f} {bu[4]:9.4f}")

# Self-consistency assertions for two-zone transport:
# 1. Small local cavity (Rb=0.5 kpc) favors sparse N_act<=5 over dense N_act>=20
assert res_IIa_0p5[3][3] > 0.008 and res_IIa_0p5[20][3] < 0.002
# 2. Large Sun-centered bubble (Rb=1.5 kpc) REVERSES the trend: dense N_act=100 > sparse N_act=3!
assert res_IIa_1p5[100][3] > res_IIa_1p5[3][3]
# 3. Source-centered cocoons at Rc=0.5 kpc, eta_D=30 fail due to 4x boundary-cliff bound
assert all(res_IIb_d30[N][3] == 0.0 for N in N_LIST)
# 4. At D_loc = D_Cyg (eta=83.1) and Rc=1.0 kpc, dilute cocoons (N<=20, f_area<0.1) achieve P(BOTH) ~ 0.5-6%
assert res_IIb_cyg_unm[10][3] > 0.005 and res_IIb_cyg_msk[10][3] > 0.01

# ==============================================================================
# SECTION 5: PHYSICAL R_max CONFINEMENT CHECKS
# ==============================================================================
print("\n" + "=" * 86)
print("SECTION 5: PHYSICAL HILLAS CONFINEMENT RIGIDITY CHECKS")
print("=" * 86)

R_max_YMSC_Hillas_PV = (2500e5 / C_CMS) * (20e-6) * (10.0 * PC_CM) * E_CHARGE / PEV_ERG
R_max_MQ_Hillas_PV   = (0.3) * (20e-6) * (3.0 * PC_CM) * E_CHARGE / PEV_ERG
R_max_GWTS_Hillas_PV = (870e5 / C_CMS) * (70e-9) * (200.0 * KPC_CM) * E_CHARGE / PEV_ERG  # 2301.08902 Model 2: v_t=870 km/s, B_1~70 nG
print(f"  YMSC WTS (u_w=2500 km/s, B=20 uG, R_ts=10 pc):            R_Hillas = {R_max_YMSC_Hillas_PV:.1f} PV (Morlino+ 2021)")
print(f"  Microquasar jet-cocoon (beta=0.3, B=20 uG, r_jet=3 pc):   R_Hillas = {R_max_MQ_Hillas_PV:.1f} PV (Zhang+ 2025)")
print(f"  200 kpc GWTS (v_t=870 km/s, B_1=70 nG, z_s=200 kpc):      R_Hillas = {R_max_GWTS_Hillas_PV:.1f} PV (Mukhopadhyay+ 2023: 10-40 PV)")
assert 10.0 <= R_max_GWTS_Hillas_PV <= 100.0 and R_max_MQ_Hillas_PV >= 3.3

print("\nALL QUANTITATIVE CHECKS AND ASSERTIONS PASSED!")
print(f"Total verification runtime: {time.time() - t_start:.2f} s")
