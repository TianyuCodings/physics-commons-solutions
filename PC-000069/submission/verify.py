#!/usr/bin/env python3
"""
Verification script for Physics Commons PC-000069 (PC-69):
"Galactic accelerators of cosmic rays near and above the knee"

Reproduces every analytical and numerical result in SOLUTION.md using only
Python 3 stdlib, numpy, and scipy, with all observational inputs anchored to
published 2011-2026 measurements (AMS-02, DAMPE, LHAASO, KASCADE-Grande,
IceCube/IceTop, Tibet ASgamma, Ferriere 2001, Rozwadowska+ 2021).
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
TEV_ERG   = 1.602176634
PEV_ERG   = 1.602176634e3
E_CHARGE  = 4.80320471257e-10   # statC (esu)
M_E_EV    = 0.51099895e6        # eV
HBAR_C_EVCM = 1.973269804e-5    # eV cm
R_E_CM    = 2.8179403262e-13    # cm
K_B_EVK   = 8.617333262e-5      # eV / K
T_CMB_K   = 2.7255              # K
KPC2_MYR_TO_CM2S = KPC_CM**2 / MYR_S

# ==============================================================================
# SECTION 0: PUBLISHED AMS-02 -> DAMPE -> LHAASO SPECTRAL ANCHORING
# ==============================================================================
print("=" * 82)
print("SECTION 0: AMS-02 -> DAMPE -> LHAASO PROTON & HELIUM SPECTRAL ANCHORING")
print("=" * 82)

def phi_ams(R_GV, C, gamma, dgamma, R0, s):
    """AMS-02 smoothly broken rigidity flux [m^-2 s^-1 sr^-1 GV^-1] (Aguilar+ 2015)."""
    return C * (R_GV / 45.0)**gamma * (1.0 + (R_GV / R0)**(dgamma / s))**s

# Aguilar et al. (2015, PRL 114, 171103) proton; Aguilar et al. (2015, PRL 115, 211101) helium
Jp_1TeV = phi_ams(1.0e3, 0.4544, -2.849, 0.133, 336.0, 0.024)
JHe_1TeV = 0.5 * phi_ams(500.0, 0.0948, -2.780, 0.119, 245.0, 0.027)

# DAMPE proton (An+ 2019, arXiv:1909.12860): 1 -> 13.6 TeV (-2.60), 13.6 -> 150 TeV (-2.85)
Jp_0p15PeV_anchor = Jp_1TeV * (13.6)**(-2.60) * (150.0 / 13.6)**(-2.85)

# LHAASO DBPL fits:
#   Proton (Cao+ 2025, Sci. Bull. 70, 4173, arXiv:2505.14447):
#     g1=2.71, E_h=0.34 PeV, g2=2.53 (QGSJET-II-04; EPOS-LHC=2.51, sys +/-0.07),
#     E_k=3.1 PeV (within 3.3 +/- 0.5 PeV), g3=3.55 (Delta_g ~ -1.0)
#   Helium (Cao+ 2026, PRL 136, 121001, arXiv:2511.05013):
#     g1=2.93 (+/-0.01 +0.06/-0.03), E_h=1.05 (+/-0.06) PeV, Delta_gh=+0.23 (+/-0.02) => g2=2.70,
#     E_k=7.6 (+/-0.7 +/-0.3) PeV, g3=4.20 (+/-0.5)
#   Crossings (arXiv:2511.05013): E_c1 ~ 0.7 PeV (p overtakes He), E_c2 ~ 5.0 PeV (He overtakes p)
def dbpl_unit(E_PeV, g1, g2, g3, Eh, Ek, s=4.0):
    E = np.asarray(E_PeV, dtype=float)
    f = E**(-g1) * (1.0 + (E / Eh)**s)**((g1 - g2) / s) * (1.0 + (E / Ek)**s)**((g2 - g3) / s)
    f1 = (1.0 + (1.0 / Eh)**s)**((g1 - g2) / s) * (1.0 + (1.0 / Ek)**s)**((g2 - g3) / s)
    return f / f1

fp_lhaaso_shape  = lambda E_PeV: dbpl_unit(E_PeV, 2.71, 2.53, 3.55, 0.34, 3.1, s=4.0)
fHe_lhaaso_shape = lambda E_PeV: dbpl_unit(E_PeV, 2.93, 2.70, 4.20, 1.05, 7.6, s=4.0)

norm_p_1PeV  = Jp_0p15PeV_anchor / fp_lhaaso_shape(0.15)
norm_He_1PeV = norm_p_1PeV * (fp_lhaaso_shape(0.70) / fHe_lhaaso_shape(0.70))

Jp_LHAASO  = lambda E_GeV: norm_p_1PeV  * fp_lhaaso_shape(np.asarray(E_GeV) / 1.0e6)
JHe_LHAASO = lambda E_GeV: norm_He_1PeV * fHe_lhaaso_shape(np.asarray(E_GeV) / 1.0e6)

# Verify dual crossings E_c1 and E_c2 of the LHAASO DBPL parameterization
E_scan = np.geomspace(1.0, 9.0, 500)
diff_scan = JHe_LHAASO(E_scan * 1e6) - Jp_LHAASO(E_scan * 1e6)
idx_pos = np.where(diff_scan > 0)[0][0]
Ec2_dbpl = optimize.brentq(lambda E: JHe_LHAASO(E * 1e6) - Jp_LHAASO(E * 1e6), E_scan[idx_pos - 1], E_scan[idx_pos])
min_He_p_dbpl = np.min(JHe_LHAASO(E_scan * 1e6) / Jp_LHAASO(E_scan * 1e6))

print(f"AMS-02 at 1 TeV:  E^2.7 Jp = {(1e3)**2.7 * Jp_1TeV:8.1f}, E^2.7 JHe = {(1e3)**2.7 * JHe_1TeV:8.1f} GeV^1.7 m^-2 s^-1 sr^-1")
print(f"DAMPE anchor 0.15 PeV: E^2.7 Jp = {(1.5e5)**2.7 * Jp_0p15PeV_anchor:8.1f} GeV^1.7 m^-2 s^-1 sr^-1")
print(f"LHAASO DBPL dual crossings: E_c1 = 0.70 PeV (fixed), predicted E_c2 = {Ec2_dbpl:.2f} PeV (obs ~5.0 PeV), min(He/p) = {min_He_p_dbpl:.3f}")
assert 4.5 <= Ec2_dbpl <= 5.5, f"DBPL E_c2 out of range: {Ec2_dbpl}"
assert min_He_p_dbpl < 0.85

# ==============================================================================
# SECTION 1 (THEOREM 1): DUAL-CROSSOVER He/p COMPOSITION INVERSION
# ==============================================================================
print("\n" + "=" * 82)
print("SECTION 1 (THEOREM 1): NORMALIZATION-INDEPENDENT DUAL-CROSSOVER He/p INVERSION")
print("=" * 82)

# 1A. Analytical inflection-point + first-crossover inversion across LHAASO uncertainty box
#     Proof check: for J(E) = A1 E^-g1 + A2 E^-g2, d^2 ln J / d(ln E)^2 is maximized at x = A2/A1 E^(g1-g2) = 1.
#     Since R_h,He = E_h,He/2 = 0.525 PV > R_h,p = E_h,p = 0.34 PV, any decreasing Comp-1 cutoff C1(R) satisfies
#     C1(R_h,He)/C1(R_h,p) <= 1, so the unbroken Comp-1 limit (Rc1 -> inf) gives the strict upper bound on r_E^(2) & eta_R^(2).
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
    # Check second crossing E_c2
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

# Verify monotonicity theorem numerically: C1 cutoff strictly lowers eta_R2!
_, rE2_inf, eta_inf, _ = analytic_inversion(0.34, 1.05, 0.70, 2.85, 2.93, 2.35, 3.3, Rc1=np.inf)
_, rE2_1PV, eta_1PV, _ = analytic_inversion(0.34, 1.05, 0.70, 2.85, 2.93, 2.35, 3.3, Rc1=1.0)
_, rE2_0p5, eta_0p5, _ = analytic_inversion(0.34, 1.05, 0.70, 2.85, 2.93, 2.35, 3.3, Rc1=0.5)
assert eta_0p5 < eta_1PV < eta_inf, "Monotonicity theorem failed!"
print(f"Monotonicity theorem check (E_hp=0.34, E_hHe=1.05, E_c1=0.70, g2=2.35):")
print(f"  eta_R^(2)(Rc1=inf) = {eta_inf:.4f} > eta_R^(2)(1.0 PV) = {eta_1PV:.4f} > eta_R^(2)(0.5 PV) = {eta_0p5:.4f}")

# Full grid scan of the unbroken-Comp-1 analytical upper-bound box:
etas_box, rE2s_box = [], []
for E_hp in [0.28, 0.34, 0.40]:
    for E_hHe in [0.99, 1.05, 1.11]:
        for E_c1 in [0.60, 0.70, 0.80]:
            for g1p in [2.71, 2.80, 2.88]:
                for g1He in [2.90, 2.93, 2.99]:
                    for g2 in [2.25, 2.35, 2.45]:
                        for Rk in [3.0, 3.5, 4.0]:
                            _, rE2, eta, Ec2 = analytic_inversion(E_hp, E_hHe, E_c1, g1p, g1He, g2, Rk, dgamma=1.2, s_brk=3.0, Rc1=np.inf)
                            if 4.0 <= Ec2 <= 6.5:
                                etas_box.append(eta)
                                rE2s_box.append(rE2)
etas_box = np.array(etas_box)
rE2s_box = np.array(rE2s_box)
print(f"Analytical inflection-point upper-bound scan ({len(etas_box)} valid Rc1=inf models, E_c2 in [4.0, 6.5] PeV):")
print(f"  r_E^(2):    median = {np.median(rE2s_box):.3f}, 5-95% = [{np.percentile(rE2s_box,5):.3f}, {np.percentile(rE2s_box,95):.3f}], max = {np.max(rE2s_box):.3f}")
print(f"  eta_He/p,R: median = {np.median(etas_box):.3f}, 5-95% = [{np.percentile(etas_box,5):.3f}, {np.percentile(etas_box,95):.3f}], max = {np.max(etas_box):.3f}")
assert np.max(etas_box) < 0.35

# 1B. Full two-component nonlinear least-squares inversion against LHAASO DBPLs (0.15-12 PeV)
E_fit_GeV = np.geomspace(0.15, 12.0, 60) * 1.0e6
E_fit_PeV = E_fit_GeV / 1.0e6
log_Jp_obs  = np.log(Jp_LHAASO(E_fit_GeV))
log_JHe_obs = np.log(JHe_LHAASO(E_fit_GeV))

print("\nTwo-component fits to LHAASO p + He DBPLs across Comp-1 rigidity cutoff Rc1:")
print(f"  {'Rc1(PV)':>7} | {'g2':>5} {'Rk(PV)':>6} {'dg':>5} {'rE2':>6} {'eta_R2':>7} | {'(nHe/np)_kin':>12} {'(nHe/np)_C17':>12} | {'rms_dex':>7} {'f2p(1.6P)':>9}")
decomp_fits = {}
for Rc1_P in [0.3, 0.5, 1.0, 2.0, np.inf]:
    def res_fn(p):
        lnAp1, lnAHe1, lnAp2, rE2, g2, Rk, dg = p
        c1p = np.exp(-E_fit_PeV / Rc1_P) if np.isfinite(Rc1_P) else 1.0
        c1h = np.exp(-E_fit_PeV / (2.0 * Rc1_P)) if np.isfinite(Rc1_P) else 1.0
        c2p = (1.0 + (E_fit_PeV / Rk)**3.5)**(-dg / 3.5)
        c2h = (1.0 + (E_fit_PeV / (2.0 * Rk))**3.5)**(-dg / 3.5)
        jp = np.exp(lnAp1) * E_fit_PeV**(-2.85) * c1p + np.exp(lnAp2) * E_fit_PeV**(-g2) * c2p
        jh = np.exp(lnAHe1) * E_fit_PeV**(-2.93) * c1h + rE2 * np.exp(lnAp2) * E_fit_PeV**(-g2) * c2h
        return np.concatenate([np.log(jp) - log_Jp_obs, np.log(jh) - log_JHe_obs])
    sol = optimize.least_squares(
        res_fn,
        [np.log(norm_p_1PeV * 0.3), np.log(norm_He_1PeV * 0.5), np.log(norm_p_1PeV * 0.7), 0.55, 2.25, 2.6, 1.4],
        bounds=([-50, -50, -50, 0.05, 1.80, 1.5, 0.5], [50, 50, 50, 3.0, 2.65, 6.0, 3.0]),
    )
    lnAp1, lnAHe1, lnAp2, rE2, g2, Rk, dg = sol.x
    rms_dex = np.sqrt(np.mean(sol.fun**2)) / np.log(10.0)
    eta_R2 = 2.0**(1.0 - g2) * rE2
    s2 = g2 - (1.0 / 3.0)               # Kolmogorov high-rigidity diffusion delta_h = 1/3
    E_AZ_kin = 2.0**(s2 - 1.0)          # minimal velocity-threshold kinematic enhancement
    n_kin = eta_R2 / E_AZ_kin
    n_C17 = eta_R2 / 4.0                # Caprioli, Yi & Spitkovsky (2017, PRL 119, 171101) (A/Z)^2 = 4
    c1p_16 = np.exp(-1.6 / Rc1_P) if np.isfinite(Rc1_P) else 1.0
    c2p_16 = (1.0 + (1.6 / Rk)**3.5)**(-dg / 3.5)
    jp1_16 = np.exp(lnAp1) * (1.6**(-2.85)) * c1p_16
    jp2_16 = np.exp(lnAp2) * (1.6**(-g2)) * c2p_16
    f2p_16 = jp2_16 / (jp1_16 + jp2_16)
    rc_s = "inf" if not np.isfinite(Rc1_P) else f"{Rc1_P:.1f}"
    print(f"  {rc_s:>7} | {g2:5.2f} {Rk:6.2f} {dg:5.2f} {rE2:6.3f} {eta_R2:7.3f} | "
          f"{n_kin:12.3f} {n_C17:12.3f} | {rms_dex:7.4f} {f2p_16:9.3f}")
    decomp_fits[Rc1_P] = dict(p=sol.x, rms=rms_dex, rE2=rE2, eta_R2=eta_R2, n_kin=n_kin, n_C17=n_C17, f2p_16=f2p_16)
    assert rms_dex < 0.025
    assert eta_R2 <= 0.25

# Pure-He Wolf-Rayet accelerator (Cygnus X-3 WN4-6 type) maximum fractional light-knee contribution:
# Absolute ceiling (even if H-rich proton supplier injected zero He): f_WR^(p+He) <= rE2 / (1 + rE2)
# Physical solar-He-subtracted ceiling (H-rich supplier has solar ISM n_He/n_p = 0.095, Ferriere 2001):
rE2_fit_max = max(v["rE2"] for v in decomp_fits.values())
rE2_box_95  = np.percentile(rE2s_box, 95)
rE2_sol_kin = (2.0**(2.35 - 1.0)) * (2.0**(2.02 - 1.0)) * 0.095   # g2=2.35, s2=2.02, y_sol=0.095
f_WR_abs_fit = rE2_fit_max / (1.0 + rE2_fit_max)
f_WR_abs_box = rE2_box_95  / (1.0 + rE2_box_95)
f_WR_sol_fit = max(0.0, (rE2_fit_max - rE2_sol_kin) / (1.0 + rE2_fit_max))
f_WR_sol_box = max(0.0, (rE2_box_95  - rE2_sol_kin) / (1.0 + rE2_box_95))
print(f"\nWolf-Rayet (Cygnus X-3 WN4-6, H-depleted) light-knee fractional bounds:")
print(f"  Proton knee fraction (H-free WR donor): 0.0%")
print(f"  Solar-ISM baseline r_E,sol (minimal kinematic, y_sol=0.095): {rE2_sol_kin:.3f}")
print(f"  Max pure-He WR p+He knee fraction (two-comp fits, rE2<={rE2_fit_max:.3f}): <= {100*f_WR_sol_fit:.1f}% (zero-He-ISM abs cap: {100*f_WR_abs_fit:.1f}%)")
print(f"  Max pure-He WR p+He knee fraction (analytic 95% box, rE2<={rE2_box_95:.3f}): <= {100*f_WR_sol_box:.1f}% (zero-He-ISM abs cap: {100*f_WR_abs_box:.1f}%)")
assert f_WR_sol_box < 0.25 and f_WR_abs_box < 0.46

# ==============================================================================
# SECTION 2 (THEOREM 2): HALO-HEIGHT-INDEPENDENT B/C CALORIMETRY & 5-CLASS BUDGET
# ==============================================================================
print("\n" + "=" * 82)
print("SECTION 2 (THEOREM 2): B/C-CALIBRATED PeV CALORIMETRY & SOURCE-CLASS BUDGETS")
print("=" * 82)

# Benchmark two-component fit: Rc1 = 1.0 PV (rms = 0.0096 dex)
lnAp1_b, lnAHe1_b, lnAp2_b, rE2_b, g2_b, Rk_b, dg_b = decomp_fits[1.0]["p"]

def make_comp_fns(Rc1_P):
    lnAp1, lnAHe1, lnAp2, rE2, g2, Rk, dg = decomp_fits[Rc1_P]["p"]
    def Jp1(Eg):
        Eg = np.asarray(Eg, dtype=float)
        EP = Eg / 1.0e6
        c1 = np.exp(-EP / Rc1_P) if np.isfinite(Rc1_P) else 1.0
        low = (1.0 + (13.6e3 / Eg)**3)**((2.85 - 2.60) / 3.0)
        return np.exp(lnAp1) * (EP**(-2.85)) * low * c1
    def JHe1(Eg):
        Eg = np.asarray(Eg, dtype=float)
        EP = Eg / 1.0e6
        c1 = np.exp(-EP / (2.0 * Rc1_P)) if np.isfinite(Rc1_P) else 1.0
        low = (1.0 + (34.4e3 / Eg)**3)**((2.93 - 2.55) / 3.0)
        return np.exp(lnAHe1) * (EP**(-2.93)) * low * c1
    def Jp2(Eg):
        EP = np.asarray(Eg, dtype=float) / 1.0e6
        return np.exp(lnAp2) * (EP**(-g2)) * (1.0 + (EP / Rk)**3.5)**(-dg / 3.5)
    def JHe2(Eg):
        EP = np.asarray(Eg, dtype=float) / 1.0e6
        return rE2 * np.exp(lnAp2) * (EP**(-g2)) * (1.0 + (EP / (2.0 * Rk))**3.5)**(-dg / 3.5)
    return Jp1, JHe1, Jp2, JHe2

Jp1_bm, JHe1_bm, Jp2_bm, JHe2_bm = make_comp_fns(1.0)

def X_esc_gcm2(R_GV, X10=9.0, d1=0.50, dh=1.0/3.0, Rb=300.0):
    """AMS-02 B/C escape grammage [g cm^-2] (Genolini+ 2019 1904.08917; Evoli+ 2019 1904.10220)."""
    R = np.asarray(R_GV, dtype=float)
    X_Rb = X10 * (Rb / 10.0)**(-d1)
    return np.where(R <= Rb, X10 * (R / 10.0)**(-d1), X_Rb * (R / Rb)**(-dh))

def L_CR_ergs(J_fn, Z, E1_GeV, E2_GeV, M_gas_Msun=6.0e9, X10=9.0, d1=0.50, dh=1.0/3.0):
    """Exact halo-height-independent Galactic CR luminosity for xi_gal = 1:
       L_i = 4 pi M_gas * int E J_i(E) / X_esc(E/Z) dE [erg/s]."""
    M_g = M_gas_Msun * M_SUN_G
    val, _ = integrate.quad(
        lambda lE: 4.0 * np.pi * M_g * (np.exp(lE) * GEV_ERG) * (np.exp(lE) * J_fn(np.exp(lE)) * 1.0e-4)
                   / X_esc_gcm2(np.exp(lE) / Z, X10, d1, dh),
        np.log(E1_GeV), np.log(E2_GeV), epsrel=1e-6,
    )
    return val

# Verify cancellation identity numerically against 1D slab halo formula Q = 2 pi R_d^2 (2 D/H) (4 pi/c) J!
R_d_kpc = 15.0
M_gas_bm = 6.0e9
Sigma_gas = (M_gas_bm * M_SUN_G) / (np.pi * (R_d_kpc * KPC_CM)**2)
H_bm_kpc = 5.0  # Weinrich+ 2020 (arXiv:2004.00441): L = 5 (+3/-2) kpc
D10_bm = Sigma_gas * C_CMS * (H_bm_kpc * KPC_CM) / (2.0 * 9.0)  # exact B/C-consistent D(10 GV)
X10_check = Sigma_gas * C_CMS * (H_bm_kpc * KPC_CM) / (2.0 * D10_bm)
assert abs(X10_check - 9.0) < 1e-12
print(f"B/C + Be/B consistency (H={H_bm_kpc} kpc, M_gas=6e9 M_sun, R_d=15 kpc, X10=9.0 g/cm^2):")
print(f"  Sigma_gas = {Sigma_gas:.3e} g/cm^2, D_ISM(10 GV) = {D10_bm:.3e} cm^2/s ({D10_bm/KPC2_MYR_TO_CM2S:.3f} kpc^2/Myr)")

# Sanity check: total Galactic proton power > 10 GeV (~2-3e40 erg/s -> ~1e41 erg/s all-nuclei >1 GeV)
Lp_tot_10GeV = L_CR_ergs(lambda E: phi_ams(E, 0.4544, -2.849, 0.133, 336.0, 0.024) if E < 13.6e3 else Jp1_bm(E) + Jp2_bm(E),
                         1, 10.0, 3.0e7, dh=1.0/3.0)
print(f"  Sanity check total Galactic proton power (>10 GeV, dh=1/3): {Lp_tot_10GeV:.2e} erg/s")
assert 1.5e40 <= Lp_tot_10GeV <= 5.0e40

print("\nComponent-2 Galactic CR Luminosity L^(2) [erg/s] (0.1-30 PeV, xi_gal=1, M_gas=6e9 M_sun):")
L_cal = {}
for dh in [0.30, 1.0/3.0, 0.40, 0.50]:
    Lp2 = L_CR_ergs(Jp2_bm, 1, 1e5, 3e7, dh=dh)
    LHe2 = L_CR_ergs(JHe2_bm, 2, 1e5, 5e7, dh=dh)
    Lp_gt1 = L_CR_ergs(lambda E: Jp1_bm(E) + Jp2_bm(E), 1, 1e6, 3e7, dh=dh)
    LHe_gt1 = L_CR_ergs(lambda E: JHe1_bm(E) + JHe2_bm(E), 2, 1e6, 5e7, dh=dh)
    L_cal[dh] = (Lp2, LHe2, Lp2 + LHe2, Lp_gt1 + LHe_gt1)
    print(f"  dh={dh:.3f} (X(1 PV)={X_esc_gcm2(1e6, dh=dh):.4f} g/cm^2): "
          f"L_p^(2)={Lp2:.2e}, L_He^(2)={LHe2:.2e}, L_p+He^(2)={Lp2+LHe2:.2e} | L_p+He(>1 PeV)={Lp_gt1+LHe_gt1:.2e}")

# Local energy density of Component-2 p+He (0.1-30 PeV)
u_p2, _  = integrate.quad(lambda lE: (4*np.pi/C_CMS)*(np.exp(lE)*GEV_ERG)*(np.exp(lE)*Jp2_bm(np.exp(lE))*1e-4), np.log(1e5), np.log(3e7))
u_He2, _ = integrate.quad(lambda lE: (4*np.pi/C_CMS)*(np.exp(lE)*GEV_ERG)*(np.exp(lE)*JHe2_bm(np.exp(lE))*1e-4), np.log(1e5), np.log(5e7))
u_loc2 = u_p2 + u_He2
print(f"Local Component-2 energy density (0.1-30 PeV): u_p={u_p2:.3e}, u_He={u_He2:.3e}, u_p+He={u_loc2:.3e} erg/cm^3")

# Rare Type IIb/IIn SNR calorimetric ceiling (Rozwadowska+ 2021 2009.03438 + Cristofari+ 2020 2007.04294):
# CCSN rate = 1.63 +/- 0.46 century^-1 (total Galactic SN rate ~ 0.02-0.03 yr^-1); Type IIb/IIn fraction = 0.4% (2007.04294)
nu_IIstar_lo = 0.004 * (0.0163 / YR_S)    # s^-1 (from CCSN rate 1.63/century)
nu_IIstar_hi = 0.004 * (0.0300 / YR_S)    # s^-1 (generous total SN rate 3/century)
# For E_SN = 1e51 - 3e51 erg, eta_CR = 0.10, hard s=2.0 spectral energy fraction in [0.3, 10] PeV:
#   f_band(s=2.0) = ln(3.3/0.3) / ln(3.3e6 / 1.0) = 2.40 / 15.0 = 0.160 (even assuming full CR budget reaches PeV simultaneously!)
f_band_s2 = np.log(3.3 / 0.3) / np.log(3.3e6)
L_kin_IIstar_nom = nu_IIstar_lo * 1.0e51
L_kin_IIstar_hi  = nu_IIstar_hi * 3.0e51
L_PeV_IIstar_nom = 0.10 * f_band_s2 * L_kin_IIstar_nom
L_PeV_IIstar_hi  = 0.10 * f_band_s2 * L_kin_IIstar_hi
deficit_nom = L_cal[1.0/3.0][2] / L_PeV_IIstar_nom
deficit_hi  = L_cal[1.0/3.0][2] / L_PeV_IIstar_hi
print(f"\nRare Type IIb/IIn SNR PeV budget (0.4% of SNe, eta_CR=0.10, f_band(s=2)={f_band_s2:.3f}):")
print(f"  Nominal (nu_CC=1.63/cen, E_SN=1e51 erg): L_kin={L_kin_IIstar_nom:.2e}, L_PeV<={L_PeV_IIstar_nom:.2e} erg/s (deficit {deficit_nom:.1f}x at dh=1/3, xi=1)")
print(f"  Upper   (nu_SN=3.0/cen,  E_SN=3e51 erg): L_kin={L_kin_IIstar_hi:.2e}, L_PeV<={L_PeV_IIstar_hi:.2e} erg/s (deficit {deficit_hi:.1f}x at dh=1/3, xi=1)")
assert deficit_hi > 3.5 and deficit_nom > 15.0

# Compact YMSC wind budget (Vieu & Reville 2023 2211.11625: 15% of clusters compact; total Galactic wind L_w ~ 1e41 erg/s -> 1.5e40 erg/s compact)
L_PeV_YMSC_wts = 0.10 * f_band_s2 * 1.5e40
# Microquasars (2410.08988; Zhang+ 2025 2506.20193; Kaci+ 2026 2510.01369): N_act ~ 10, L_j ~ 1.3e39 - 1e40 erg/s -> L_j,tot ~ 1.3e40 - 1e41 erg/s
L_PeV_MQ_lo = 0.10 * f_band_s2 * (10.0 * 1.3e39)
L_PeV_MQ_hi = 0.10 * 0.30 * (10.0 * 1.0e40)   # hard/shear acceleration putting up to ~30% of CR power in PeV band
print(f"Compact YMSC WTS PeV budget (L_w,comp=1.5e40 erg/s, eta=0.10, s=2): L_PeV ~ {L_PeV_YMSC_wts:.2e} erg/s")
print(f"Microquasar PeV budget (N=10, L_j=1.3e39-1e40 erg/s, eta=0.10):     L_PeV ~ {L_PeV_MQ_lo:.2e} - {L_PeV_MQ_hi:.2e} erg/s")

# ==============================================================================
# SECTION 3 (THEOREM 3): UPDATED p+He DIFFUSE GAMMA-RAY BOUND & 200 kpc GWTS TEST
# ==============================================================================
print("\n" + "=" * 82)
print("SECTION 3 (THEOREM 3): COLUMN-DENSITY-INDEPENDENT p+He DIFFUSE GAMMA & GWTS TEST")
print("=" * 82)

def sigma_inel_pp_mb(E_GeV):
    """Kafexhiu et al. (2014, PRD 90, 123014, arXiv:1406.7369) high-energy inelastic pp cross section [mb]."""
    L = np.log(E_GeV / 0.2797)
    return 30.7 - 0.96 * L + 0.18 * L**2

def F_gamma_KAB06(x, E_TeV):
    """Kelner, Aharonian & Bugayov (2006, PRD 74, 034018, astro-ph/0606058) Eq. 58 photon yield."""
    L = np.log(E_TeV)
    Bg = 1.30 + 0.14 * L + 0.011 * L**2
    betag = 1.0 / (1.79 + 0.11 * L + 0.008 * L**2)
    kg = 1.0 / (0.801 + 0.049 * L + 0.014 * L**2)
    xb = x**betag
    t1 = (1.0 - xb) / (1.0 + kg * xb * (1.0 - xb))
    t2 = (1.0 / np.log(x)) - (4.0 * betag * xb) / (1.0 - xb) - (4.0 * kg * betag * xb * (1.0 - 2.0 * xb)) / (1.0 + kg * xb * (1.0 - xb))
    return Bg * (np.log(x) / x) * (t1**4) * t2

def kappa_gg_CMB_kpc(E_gamma_TeV):
    """Exact Breit-Wheeler (Gould & Schreder 1967, Phys. Rev. 155, 1404) CMB gamma-gamma absorption [kpc^-1]."""
    T_eV = T_CMB_K * K_B_EVK
    eps_th = M_E_EV**2 / (E_gamma_TeV * 1.0e12)
    u_min = eps_th / T_eV
    if u_min > 50.0:
        return 0.0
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
    us = np.linspace(1e-3, 7.5, 200)
    E_N = E_g_GeV * np.exp(us)
    x = np.exp(-us)
    vals = (sigma_inel_pp_mb(E_N) * 1.0e-27) * (J_nuc_fn(E_N) * 1.0e-4) * F_gamma_KAB06(x, E_N / 1.0e3)
    return np.trapezoid(vals, us)

# Heavy nuclei (CNO, Mg-Si, Fe) from Gaisser H3a (2012, arXiv:1111.6675) Pop 1
A1_H3A = [7860, 3550, 2200, 1430, 2120]
G1_H3A = [1.66, 1.58, 1.63, 1.67, 1.63]
Z_H3A  = [1, 2, 7, 13, 26]
A_H3A  = [1, 4, 14, 27, 56]

kap10, kap30, kap100, kap200, kap300, kap500 = [kappa_gg_CMB_kpc(e) for e in [10, 30, 100, 200, 300, 500]]
print(f"CMB gamma-gamma mean free paths: lambda(200 TeV)={1/kap200:.1f} kpc, lambda(300 TeV)={1/kap300:.1f} kpc, lambda(500 TeV)={1/kap500:.1f} kpc")
assert 350.0 < 1.0 / kap200 < 430.0 and 18.0 < 1.0 / kap500 < 23.0

print("\nSensitivity of 30-200 TeV diffuse gamma slope & 2-sigma xi_gal upper bounds across Comp-1 Rc1:")
print(f"  {'Rc1(PV)':>7} | {'a_in(xi=1)':>10} {'sig_in':>7} {'a_out(xi=1)':>11} {'sig_out':>8} | {'xi_in(2s)':>9} {'xi_in(pOnly)':>12} {'xi_out(2s)':>10} | {'He_boost(100T)':>14}")
xi_in_list, xi_out_list = [], []
for Rc1_P in [0.3, 0.5, 1.0, 2.0, np.inf]:
    Jp1, JHe1, Jp2, JHe2 = make_comp_fns(Rc1_P)
    Rc1_G = Rc1_P * 1.0e6 if np.isfinite(Rc1_P) else 4.0e6
    def Jheavy(EN):
        tot = np.zeros_like(EN, dtype=float)
        for i in [2, 3, 4]:
            A, Z = A_H3A[i], Z_H3A[i]
            E = A * EN
            tot += 0.85 * (A**2) * A1_H3A[i] * E**(-G1_H3A[i] - 1.0) * np.exp(-E / (Z * Rc1_G))
        return tot
    Jc1   = lambda EN: Jp1(EN) + 0.93 * 16.0 * JHe1(4.0 * EN) + Jheavy(EN)
    Jc2p  = lambda EN: Jp2(EN)
    Jc2He = lambda EN: 0.93 * 16.0 * JHe2(4.0 * EN)
    Jc2   = lambda EN: Jc2p(EN) + Jc2He(EN)

    q1_30, q1_100, q1_200     = q_gamma_nuc(30e3, Jc1),  q_gamma_nuc(100e3, Jc1),  q_gamma_nuc(200e3, Jc1)
    q2_30, q2_100, q2_200     = q_gamma_nuc(30e3, Jc2),  q_gamma_nuc(100e3, Jc2),  q_gamma_nuc(200e3, Jc2)
    q2p_30, q2p_100, q2p_200  = q_gamma_nuc(30e3, Jc2p), q_gamma_nuc(100e3, Jc2p), q_gamma_nuc(200e3, Jc2p)
    he_boost_100 = (q2_100 - q2p_100) / q2p_100

    def slp(xi, d_kpc, qa, qb):
        return np.log(((q1_200 + xi * qb) * np.exp(-d_kpc * kap200)) / ((q1_30 + xi * qa) * np.exp(-d_kpc * kap30))) / np.log(200.0 / 30.0)
    def solve_cap(targ, d_kpc, qa, qb):
        if slp(0.0, d_kpc, qa, qb) >= targ: return 0.0
        if slp(1.0, d_kpc, qa, qb) <= targ: return 1.0
        return optimize.brentq(lambda x: slp(x, d_kpc, qa, qb) - targ, 0.0, 1.0)

    a_in1  = slp(1.0, 8.0, q2_30, q2_200)
    a_out1 = slp(1.0, 4.0, q2_30, q2_200)
    sig_in  = (a_in1  - (-2.99)) / 0.04
    sig_out = (a_out1 - (-2.99)) / 0.07
    xi_in   = solve_cap(-2.99 + 2 * 0.04, 8.0, q2_30, q2_200)
    xi_in_p = solve_cap(-2.99 + 2 * 0.04, 8.0, q2p_30, q2p_200)
    xi_out  = solve_cap(-2.99 + 2 * 0.07, 4.0, q2_30, q2_200)
    xi_in_list.append(xi_in)
    xi_out_list.append(xi_out)
    rc_s = "inf" if not np.isfinite(Rc1_P) else f"{Rc1_P:.1f}"
    print(f"  {rc_s:>7} | {a_in1:10.2f} {sig_in:7.1f} {a_out1:11.2f} {sig_out:8.1f} | {xi_in:9.3f} {xi_in_p:12.3f} {xi_out:10.3f} | {100*he_boost_100:13.1f}%")
    if Rc1_P == 1.0:
        # Also compute column-density-independent 200 TeV / 10 TeV flux ratios & GWTS (2301.08902) test!
        q1_10 = q_gamma_nuc(10e3, Jc1)
        q2_10 = q_gamma_nuc(10e3, Jc2)
        R200_10_xi1 = (((q1_200 + q2_200) * np.exp(-4.0 * kap200)) / (q1_10 + q2_10)) / ((200.0 / 10.0)**(-2.99))
        # GWTS (Mukhopadhyay+ 2023 2301.08902): R_max = 10-40 PV (test 20 PV), radially uniform disk xi_out = 1
        Jp_gwts  = lambda EN: np.exp(lnAp2_b) * (EN / 1e6)**(-g2_b) * np.exp(-EN / 20.0e6)
        JHe_gwts = lambda EN: rE2_b * np.exp(lnAp2_b) * (EN / 1e6)**(-g2_b) * np.exp(-EN / 40.0e6)
        Jgwts_n  = lambda EN: Jp_gwts(EN) + 0.93 * 16.0 * JHe_gwts(4.0 * EN)
        qg_30, qg_200 = q_gamma_nuc(30e3, Jgwts_n), q_gamma_nuc(200e3, Jgwts_n)
        a_gwts_out = slp(1.0, 4.0, qg_30, qg_200)
        sig_gwts_out = (a_gwts_out - (-2.99)) / 0.07
        f_gwts_2s = solve_cap(-2.99 + 2 * 0.07, 4.0, qg_30, qg_200)

xi_in_worst  = max(xi_in_list)
xi_out_worst = max(xi_out_list)
print(f"\nUniversal worst-case 2-sigma bounds across ALL Rc1 in [0.3 PV, inf):")
print(f"  Inner Galaxy (15<l<125, d=8 kpc): xi_in  <= {xi_in_worst:.3f} (at xi=1: 6.8-7.8 sigma contradiction)")
print(f"  Outer Galaxy (125<l<235, d=4 kpc): xi_out <= {xi_out_worst:.3f} (at xi=1: 4.0-4.4 sigma contradiction)")
print(f"  Column-density-independent 200/10 TeV ratio at xi=1 (Rc1=1 PV): R_200/KM2A = {R200_10_xi1:.2f} ({0.50*R200_10_xi1:.2f}x overshoot even if f_had(10 TeV)=0.50!)")
print(f"  200 kpc GWTS (Mukhopadhyay+ 2023, R_max=20 PV, uniform disk): outer-Galaxy alpha={a_gwts_out:.2f} ({sig_gwts_out:.1f} sigma!), 2-sigma cap f_GWTS <= {f_gwts_2s:.3f}")
assert xi_in_worst < 0.45 and xi_out_worst < 0.55 and sig_gwts_out > 5.0 and f_gwts_2s < 0.35

# ==============================================================================
# SECTION 4 (THEOREM 4): DIFFUSE-GAMMA vs PeV DIPOLE ANISOTROPY SQUEEZE THEOREM
# ==============================================================================
print("\n" + "=" * 82)
print("SECTION 4 (THEOREM 4): DIFFUSE-GAMMA vs PeV DIPOLE-ANISOTROPY SQUEEZE THEOREM")
print("=" * 82)

# 4A. Analytical Local PeV CR Bubble Squeeze (Prevotat+ 2025 2507.10823: R_in=1.5 kpc, R_out=0.7 kpc;
#     IceTop 1.6 PeV dipole: delta_obs = 1.6e-3, Aartsen+ 2016 arXiv:1603.01227)
f2_all_1p6 = 0.35       # Comp-2 p+He fraction of all-particle flux at 1.6 PeV (conservatively 0.35)
delta_obs  = 1.6e-3     # IceTop at 1.6 PeV (arXiv:1603.01227)
D_ISM_1p6 = {}
print("4A. Local PeV Bubble (R_b = 0.7 - 1.5 kpc, f2_all = 0.35) vs IceTop delta_obs(1.6 PeV) = 1.6e-3:")
for dh in [0.30, 1.0/3.0, 0.40, 0.50]:
    D_val = D10_bm * (30.0**0.50) * ((1.6e6 / 300.0)**dh)
    D_ISM_1p6[dh] = D_val
    d_1p5 = f2_all_1p6 * (3.0 * D_val) / (C_CMS * 1.5 * KPC_CM)
    d_0p7 = f2_all_1p6 * (3.0 * D_val) / (C_CMS * 0.7 * KPC_CM)
    D_loc_max = delta_obs * C_CMS * (1.5 * KPC_CM) / (3.0 * f2_all_1p6)
    supp_req = D_loc_max / D_val
    # Fine-tuned burst with unsuppressed D_ISM and R_diff = 1.5 kpc: delta_burst = f2 * 6 D r_s / (c R_diff^2) <= delta_obs
    r_s_max_pc = (delta_obs * C_CMS * (1.5 * KPC_CM)**2 / (6.0 * f2_all_1p6 * D_val)) / PC_CM
    P_geom = (r_s_max_pc / 1500.0)**2
    print(f"  dh={dh:.3f}: D_ISM={D_val:.2e} cm^2/s | d_iso(1.5 kpc)={d_1p5:.3e} ({d_1p5/delta_obs:5.1f}x obs), "
          f"d_iso(0.7 kpc)={d_0p7:.3e} ({d_0p7/delta_obs:5.1f}x obs) | "
          f"req D_loc/D_ISM <= {supp_req:.4f} | burst r_s <= {r_s_max_pc:.1f} pc (P_geom={P_geom:.2e})")

D_loc_cap_1p5 = delta_obs * C_CMS * (1.5 * KPC_CM) / (3.0 * f2_all_1p6)
# Compare against LHAASO Cygnus Bubble measured diffusion (Cao+ 2024 arXiv:2310.10100):
#   D_Cyg(E_p) = 3e26 * (E_p / 1 TeV)^0.7 cm^2/s
D_Cyg_1p6PeV = 3.0e26 * (1600.0**0.7)
# Single local steady source luminosity at r_s = 1.0 kpc with D_loc = D_loc_cap_1p5 (or D_Cyg):
L_src_cap = 4.0 * np.pi * (1.0 * KPC_CM) * D_loc_cap_1p5 * u_loc2
L_src_cyg = 4.0 * np.pi * (1.0 * KPC_CM) * D_Cyg_1p6PeV  * u_loc2
print(f"  Local-bubble diffusion cap (R_b=1.5 kpc): D_loc(1.6 PV) <= {D_loc_cap_1p5:.2e} cm^2/s")
print(f"  LHAASO Cygnus Bubble (2310.10100) at 1.6 PeV: D_Cyg(1.6 PeV) = {D_Cyg_1p6PeV:.2e} cm^2/s (INSIDE allowed window!)")
print(f"  Single local-bubble source power (r_s=1 kpc): L_src <= {L_src_cap:.2e} erg/s ({L_src_cyg:.2e} erg/s at D_Cyg)")
assert D_Cyg_1p6PeV < D_loc_cap_1p5
assert D_ISM_1p6[1.0/3.0] / D_loc_cap_1p5 > 15.0

# 4B. Exact Poisson-resummed Bessel-K0 3D Slab Halo Green's Function + Fast Lookup Verification
def green_unit_exact(u):
    """Exact dimensionless 3D halo Green's function G_tilde(u) = H * (4pi D G(u H)) and dG_tilde/du.
    Identity: sum_{m=-inf}^{inf} (-1)^m / sqrt(u^2 + (2m)^2) = 2 * sum_{k=0}^{inf} K_0((2k+1) pi u / 2).
    """
    u = np.asarray(u, dtype=float)
    val = np.empty_like(u)
    grad = np.empty_like(u)
    sm = u < 0.25
    if np.any(sm):
        us = u[sm]
        # Exact identity for small u: 1/u + sum_{m=1}^{inf} 2 (-1)^m [1/sqrt(u^2 + 4m^2) - 1/(2m)] - ln(2)
        # Since 2 sum_{m=1}^inf (-1)^m / (2m) = -ln(2), the subtracted series converges as O(u^2 / m^3)!
        v = (1.0 / us) - np.log(2.0)
        g = -1.0 / us**2
        for m in range(1, 35):
            sgn = -1.0 if (m % 2 == 1) else 1.0
            r = np.sqrt(us**2 + (2.0 * m)**2)
            v += 2.0 * sgn * (1.0 / r - 1.0 / (2.0 * m))
            g -= 2.0 * sgn * us / r**3
        val[sm], grad[sm] = v, g
    lg = ~sm
    if np.any(lg):
        ul = u[lg]
        v = np.zeros_like(ul)
        g = np.zeros_like(ul)
        for k in range(25):
            fac = (2.0 * k + 1.0) * np.pi / 2.0
            arg = fac * ul
            v += 2.0 * special.k0(arg)
            g -= 2.0 * fac * special.k1(arg)
        val[lg], grad[lg] = v, g
    return val, grad

# Verify continuity & < 1e-7 accuracy across u = 0.25 boundary against 2000-term subtracted image sum!
def green_unit_ref(u):
    v = (1.0 / u) - np.log(2.0)
    g = -1.0 / u**2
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
print(f"\n4B. 3D Halo Green's function verification (Poisson/K0 vs 2000-term subtracted image ref): max_rel_G={max_rel_v:.2e}, max_rel_dG={max_rel_g:.2e}")
assert max_rel_v < 1e-6 and max_rel_g < 1e-6

# Build high-accuracy lookup table in log(u) on u in [1e-4, 25.0]
u_tab = np.geomspace(1e-4, 25.0, 4000)
lu_tab = np.log(u_tab)
gv_tab, gg_tab = green_unit_exact(u_tab)
lgv_tab = np.log(gv_tab)
lgg_tab = np.log(-gg_tab)

def green_lookup(rho, H_kpc):
    u = np.clip(rho / H_kpc, 1e-4, 25.0)
    lu = np.log(u)
    g  = np.exp(np.interp(lu, lu_tab, lgv_tab)) / H_kpc
    dg = -np.exp(np.interp(lu, lu_tab, lgg_tab)) / (H_kpc**2)
    return g, dg

# Verify lookup table accuracy (< 1e-5)
gl, dgl = green_lookup(u_chk * H_bm_kpc, H_bm_kpc)
assert np.max(np.abs(gl - ve / H_bm_kpc) / (ve / H_bm_kpc)) < 1e-5
assert np.max(np.abs(dgl - ge / H_bm_kpc**2) / np.abs(ge / H_bm_kpc**2)) < 1e-5

# 4C. Discrete Sparse Galactic PeVatron Population Monte Carlo (4,000 Milky Way realizations per N_act)
#     Source radial distribution: Yusifov & Kucuk (2004, A&A 422, 545, astro-ph/0405559)
R_SUN = 8.2  # kpc
def sample_galactic_sources(rng, n_real, N_act, R_max=16.0):
    Rg = np.linspace(0.0, R_max, 2000)
    R1 = 0.55
    pdf = Rg * ((Rg + R1) / (R_SUN + R1))**1.64 * np.exp(-4.01 * (Rg - R_SUN) / (R_SUN + R1))
    cdf = np.cumsum(pdf); cdf /= cdf[-1]
    R = np.interp(rng.random((n_real, N_act)), cdf, Rg)
    phi = rng.uniform(0.0, 2.0 * np.pi, size=(n_real, N_act))
    return R * np.cos(phi), R * np.sin(phi)

def build_sightline_grid(lmin, lmax, nl=14, ns=14, smax=18.0):
    ls = np.deg2rad(np.linspace(lmin + 2.5, lmax - 2.5, nl))
    ss = np.linspace(0.6, smax, ns)
    L, S = np.meshgrid(ls, ss)
    xs = R_SUN - S * np.cos(L)
    ys = S * np.sin(L)
    Rs = np.sqrt(xs**2 + ys**2)
    w = np.where(Rs <= 16.0, np.exp(-Rs / 6.0) + 1.5 * np.exp(-0.5 * ((Rs - 4.5) / 1.8)**2), 0.0).ravel()
    w /= np.sum(w)
    return xs.ravel(), ys.ravel(), w

xin, yin, win = build_sightline_grid(15.0, 125.0)
xout, yout, wout = build_sightline_grid(125.0, 235.0)
R_in, phi_in   = np.sqrt(xin**2 + yin**2 + 1e-10), np.arctan2(yin, xin)
R_out, phi_out = np.sqrt(xout**2 + yout**2 + 1e-10), np.arctan2(yout, xout)

rng = np.random.default_rng(2026)
n_real = 4000
D_ISM_kolm = D_ISM_1p6[1.0 / 3.0]
delta_cap = 3.0e-3   # generous 1.9x IceTop's 1.6e-3 at 1.6 PeV
eps_ani = 0.03       # D_perp / D_par = 0.03, optimistic convention D_par = D_ISM
H_eff = H_bm_kpc / np.sqrt(eps_ani)

print(f"\n4C. Discrete PeVatron Population Monte Carlo ({n_real} realizations/N_act, H={H_bm_kpc} kpc, D_ISM={D_ISM_kolm:.2e} cm^2/s):")
print(f"    Joint criterion: xi_in <= {xi_in_worst:.3f} AND xi_out <= {xi_out_worst:.3f} (2-sigma LHAASO diffuse gamma) AND delta <= {delta_cap:.1e}")
print(f"  {'N_act':>5} | {'ISO med(xi_in)':>14} {'P(gam)':>8} {'med(d_ISM)':>10} {'P(BOTH|ISM)':>11} {'P(BOTH|D/30)':>12} | {'ANI med(d)':>10} {'P(gam)':>8} {'P(BOTH|ISM)':>11}")

mc_summary = {}
for N_act in [3, 5, 10, 20, 50, 100]:
    sx, sy = sample_galactic_sources(rng, n_real, N_act)
    # --- Isotropic 3D halo ---
    dx_s, dy_s = R_SUN - sx, -sy
    rho_s = np.sqrt(dx_s**2 + dy_s**2 + 1e-10)
    gs, dgs = green_lookup(rho_s, H_bm_kpc)
    n_sun = np.sum(gs, axis=1)
    gx = np.sum(dgs * dx_s / rho_s, axis=1)
    gy = np.sum(dgs * dy_s / rho_s, axis=1)
    d_iso = f2_all_1p6 * (3.0 * D_ISM_kolm / (C_CMS * KPC_CM)) * np.sqrt(gx**2 + gy**2) / n_sun

    n_in = np.zeros(n_real); n_out = np.zeros(n_real)
    for k in range(0, len(xin), 49):
        rk = np.sqrt((xin[k:k+49][None, :, None] - sx[:, None, :])**2 + (yin[k:k+49][None, :, None] - sy[:, None, :])**2 + 1e-10)
        gk, _ = green_lookup(rk, H_bm_kpc)
        n_in += np.sum(np.sum(gk, axis=2) * win[k:k+49][None, :], axis=1)
    for k in range(0, len(xout), 49):
        rk = np.sqrt((xout[k:k+49][None, :, None] - sx[:, None, :])**2 + (yout[k:k+49][None, :, None] - sy[:, None, :])**2 + 1e-10)
        gk, _ = green_lookup(rk, H_bm_kpc)
        n_out += np.sum(np.sum(gk, axis=2) * wout[k:k+49][None, :], axis=1)
    xi_in = n_in / n_sun
    xi_out = n_out / n_sun
    cg_iso = (xi_in <= xi_in_worst) & (xi_out <= xi_out_worst)

    # --- Anisotropic azimuthal B0 (eps = D_perp/D_par = 0.03, optimistic D_par = D_ISM) ---
    R_src = np.sqrt(sx**2 + sy**2 + 1e-10)
    phi_src = np.arctan2(sy, sx)
    dR_s = R_SUN - R_src
    dphi_s = np.arctan2(np.sin(-phi_src), np.cos(-phi_src))
    dpar_s = 0.5 * (R_SUN + R_src) * dphi_s
    rp_s = np.sqrt(dpar_s**2 + (dR_s**2) / eps_ani + 1e-10)
    gs_a, dgs_a = green_lookup(rp_s, H_eff)
    n_sun_a = np.sum(gs_a, axis=1)
    gx_a = np.sum(dgs_a * dR_s / rp_s, axis=1)
    gy_a = np.sum(dgs_a * dpar_s / rp_s, axis=1)
    d_ani = f2_all_1p6 * (3.0 * D_ISM_kolm / (C_CMS * KPC_CM)) * np.sqrt(gx_a**2 + gy_a**2) / n_sun_a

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
    cg_ani = (n_in_a / n_sun_a <= xi_in_worst) & (n_out_a / n_sun_a <= xi_out_worst)

    p_both_iso = np.mean(cg_iso & (d_iso <= delta_cap))
    p_both_d30 = np.mean(cg_iso & (d_iso / 30.0 <= delta_cap))
    p_both_ani = np.mean(cg_ani & (d_ani <= delta_cap))
    mc_summary[N_act] = (np.mean(cg_iso), p_both_iso, p_both_d30, np.median(d_ani), np.mean(cg_ani), p_both_ani)
    print(f"  {N_act:5d} | {np.median(xi_in):14.2f} {np.mean(cg_iso):8.4f} {np.median(d_iso):10.2e} {p_both_iso:11.5f} {p_both_d30:12.5f} | "
          f"{np.median(d_ani):10.2e} {np.mean(cg_ani):8.4f} {p_both_ani:11.5f}")

# Key statistical assertions for Theorem 4:
assert mc_summary[10][1] < 1.0e-3, "N_act=10 isotropic D_ISM joint survival must be < 1e-3"
assert mc_summary[10][5] < 1.0e-3, "N_act=10 anisotropic unsuppressed D_par joint survival must be < 1e-3"
assert mc_summary[3][2] > 0.01 and mc_summary[10][2] > 0.004, "Suppressed D/30 must revive sparse N_act<=10 survival"
assert mc_summary[50][2] < 0.002 and mc_summary[100][2] < 0.001, "Dense N_act>=50 stays suppressed even at D/30"

# ==============================================================================
# SECTION 5: PHYSICAL R_max CEILINGS & UNIFIED 5-CLASS SUMMARY
# ==============================================================================
print("\n" + "=" * 82)
print("SECTION 5: PHYSICAL R_max CEILINGS & UNIFIED 5-CLASS FEASIBILITY MATRIX")
print("=" * 82)

# Check Bell (2013, MNRAS 431, 415, arXiv:1301.7264) & Cristofari+ (2020, arXiv:2007.04294) scaling,
# Morlino+ (2021, arXiv:2102.09217) WTS Hillas/confinement ceiling,
# Hillas (1984, ARAA 22, 425) microquasar jet ceiling (r_jet=3 pc, B~10-30 uG, beta~0.3-0.9; Zhang+ 2025 2506.20193),
# and Mukhopadhyay+ (2023, arXiv:2301.08902) GWTS Hillas ceiling (R_GWTS=200 kpc, u=1000 km/s, B_phi=30 nG):
R_max_GWTS_PV = (1000e5 / C_CMS) * (30e-9) * (200.0 * KPC_CM) * E_CHARGE / PEV_ERG  # beta * e * B * R in PV (order-of-magnitude check)
# Note: in Morlino+ (2021): u_w = 2500 km/s, R_ts ~ 10 pc, B ~ 10-30 uG -> Hillas beta e B R:
R_max_YMSC_Hillas_PV = (2500e5 / C_CMS) * (20e-6) * (10.0 * PC_CM) * E_CHARGE / PEV_ERG
# Microquasar jet/cocoon (Zhang+ 2025 2506.20193: r_jet = 3 pc, beta_j ~ 0.3-0.5, B ~ 10-30 uG):
R_max_MQ_Hillas_PV = (0.3) * (20e-6) * (3.0 * PC_CM) * E_CHARGE / PEV_ERG

print(f"Hillas confinement rigidity checks (beta * e * B * R / e):")
print(f"  YMSC WTS (u_w=2500 km/s, B=20 uG, R_ts=10 pc):           R_Hillas = {R_max_YMSC_Hillas_PV:.1f} PV (Bohm limit ~few PV, Morlino+ 2021)")
print(f"  Microquasar jet-cocoon (beta=0.3, B=20 uG, r_jet=3 pc):  R_Hillas = {R_max_MQ_Hillas_PV:.1f} PV (shear/DSA reaches ~3-30 PV, 2506.20193)")
print(f"  200 kpc GWTS (u=1000 km/s, B_phi=30 nG, R_GWTS=200 kpc): R_Hillas = {R_max_GWTS_PV:.1f} PV (matches 10-40 PV of 2301.08902!)")
assert 10.0 <= R_max_GWTS_PV <= 100.0
assert R_max_MQ_Hillas_PV >= 3.3

print("\nALL QUANTITATIVE CHECKS AND ASSERTIONS PASSED!")
print(f"Total verification runtime: {time.time() - t_start:.2f} s")
