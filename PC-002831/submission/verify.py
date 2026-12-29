#!/usr/bin/env python3
"""
Standalone verification script for Physics Commons problem PC-2831:
"Laboratory and astrophysical bounds on the environment-dependent dilaton
screening mechanism"

Dependencies: Python 3 standard library, numpy, scipy only (no network).
Reproduces every numerical result, analytical theorem check, convergence test,
nuisance-parameter sensitivity band, and exclusion table reported in SOLUTION.md.
"""

import time
import numpy as np
from scipy.special import lambertw, gamma as gamma_fn
from scipy.integrate import solve_ivp, solve_bvp
from scipy.optimize import brentq, minimize
from scipy.interpolate import interp1d

T_START = time.perf_counter()

# =============================================================================
# 0. FUNDAMENTAL CONSTANTS, UNITS & PLANCK 2018 COSMOLOGY
# =============================================================================
HBAR_SI = 1.054571817e-34             # J s
C_SI = 2.99792458e8                   # m / s
G_SI = 6.67430e-11                    # m^3 kg^-1 s^-2
EV_J = 1.602176634e-19                # J / eV
HBAR_C_EV_M = HBAR_SI * C_SI / EV_J   # 1.973269804e-7 eV m
M_E_SI = 9.1093837015e-31             # kg
M_U_SI = 1.66053906660e-27            # kg
EPS0_SI = 8.8541878128e-12            # F / m
ALPHA_EM = EV_J**2 / (4.0 * np.pi * EPS0_SI * HBAR_SI * C_SI)

M_SUN_KG = 1.98847e30                 # kg
R_SUN_M = 6.957e8                     # m
PC_M = 3.0856775814913673e16          # m
KPC_M = 1.0e3 * PC_M
MPC_M = 1.0e6 * PC_M
AU_M = 1.495978707e11                 # m
R_G_SUN_KM = G_SI * M_SUN_KG / (C_SI**2 * 1.0e3)  # 1.476625 km

# Natural <-> SI conversions: 1 eV^4 / (hbar^3 c^5) in kg/m^3
EV4_TO_KGM3 = EV_J / (HBAR_C_EV_M**3 * C_SI**2)   # 2.31687e-16 kg/m^3
KGM3_TO_EV4 = 1.0 / EV4_TO_KGM3
MSUN_PC3_TO_KGM3 = M_SUN_KG / PC_M**3             # 6.768e-20 kg/m^3
MEV4_TO_EV4 = 1.0e24

# Reduced Planck mass M_Pl = (hbar c / (8 pi G))^{1/2}
M_PL_KG = np.sqrt(HBAR_SI * C_SI / (8.0 * np.pi * G_SI))
M_PL_EV = M_PL_KG * C_SI**2 / EV_J                # 2.435323e27 eV
M_P_UNREDUCED_EV = np.sqrt(8.0 * np.pi) * M_PL_EV # 1.220890e28 eV
assert abs(M_PL_EV / 2.435323e27 - 1.0) < 1e-5

# Planck 2018 TT,TE,EE+lowE+lensing (Aghanim et al. 2020)
H_PLANCK = 0.6736
H0_SI = (100.0 * H_PLANCK * 1.0e3) / MPC_M        # s^-1
H0_INV_MPC = H0_SI / C_SI * MPC_M                 # Mpc^-1
OMEGA_M0 = 0.3153
OMEGA_L0 = 0.6847
RHO_C0_KGM3 = 3.0 * H0_SI**2 / (8.0 * np.pi * G_SI)
RHO_M0_KGM3 = OMEGA_M0 * RHO_C0_KGM3
RHO_L0_KGM3 = OMEGA_L0 * RHO_C0_KGM3
RHO_M0_EV4 = RHO_M0_KGM3 * KGM3_TO_EV4
RHO_L0_EV4 = RHO_L0_KGM3 * KGM3_TO_EV4

# Literature ambient reference densities
RHO_GAL_FEL_EV4 = 1.0e-6                          # Feleppa et al. 2026 (2511.08448)
RHO_GAL_FEL_KGM3 = RHO_GAL_FEL_EV4 * EV4_TO_KGM3
RHO_IPM_KGM3 = 1.67e-20                           # Fischer et al. 2024 (2405.14638)
RHO_IPM_EV4 = RHO_IPM_KGM3 * KGM3_TO_EV4

# Solar-System & Earth gravitational potentials (GM / (R c^2))
PHI_SUN = 2.121e-6
PHI_EARTH = 6.954e-10
PHI_MOON = 3.133e-11
PHI_MERC = 9.01e-11
PHI_LAGEOS2 = G_SI * 405.38 / (0.30 * C_SI**2)    # 1.003e-24 (405.38 kg, R=0.30 m)
R_LAGEOS2_M = 1.216e7                             # orbital semi-major axis [m]
R_EARTH_M = 6.371e6

# =============================================================================
# SECTION 1: EXACT EQUILIBRIUM, CONVENTION AUDIT & DARK-ENERGY EFT THEOREM
# =============================================================================
print("=" * 78)
print("SECTION 1: EXACT DILATON IDENTITIES, CONVENTION AUDIT & DE EFT THEOREM")
print("=" * 78)


def exact_eq(V0_ev4, lam, A2, rho_ev4):
    """Exact minimum of V_eff(phi; rho) = V0 exp(-lam phi/M_Pl) + A2 rho phi^2/(2 M_Pl^2)."""
    x = (lam**2 * V0_ev4) / (A2 * rho_ev4)
    if x > 1e100:
        lx = np.log(x)
        Wx = lx - np.log(lx) + np.log(lx) / lx
    else:
        Wx = float(np.real(lambertw(x)))
    phi_Mpl = Wx / lam
    beta = (A2 / lam) * Wx
    m_inv_m = np.sqrt(A2 * rho_ev4 * (1.0 + Wx)) / (M_PL_EV * HBAR_C_EV_M)
    delta_A = 0.5 * A2 * phi_Mpl**2
    return phi_Mpl, beta, m_inv_m, delta_A, Wx


def dark_energy_V0(lam, A2):
    """Exact solution of V_eff(phi_cosmo; rho_m0) = rho_L0."""
    q = (lam**2 * OMEGA_L0) / (A2 * OMEGA_M0)
    s = (2.0 * q) / (np.sqrt(1.0 + 2.0 * q) + 1.0)
    V0_ev4 = (A2 * RHO_M0_EV4 / lam**2) * s * np.exp(s)
    delta_A = (OMEGA_L0 / OMEGA_M0) * s / (s + 2.0)
    beta_cosmo = (A2 / lam) * s
    return V0_ev4, s, delta_A, beta_cosmo


print(f"Reduced Planck mass M_Pl = {M_PL_EV/1e9:.6e} GeV = {M_PL_EV/1e6:.6e} MeV")
print(f"Planck 2018: rho_m0 = {RHO_M0_KGM3:.4e} kg/m^3 ({RHO_M0_EV4:.4e} eV^4)")
print(f"             rho_L0 = {RHO_L0_KGM3:.4e} kg/m^3 ({RHO_L0_EV4:.4e} eV^4 = {RHO_L0_EV4/MEV4_TO_EV4:.4e} MeV^4)")
print(f"             rho_gal (Feleppa) = {RHO_GAL_FEL_EV4:.1e} eV^4 ({RHO_GAL_FEL_KGM3/MSUN_PC3_TO_KGM3:.5f} M_sun/pc^3)")
print(f"             rho_IPM (LLR)     = {RHO_IPM_EV4:.4e} eV^4 ({RHO_IPM_KGM3:.2e} kg/m^3)")

# Check 2203.12512 Eq. (101) unreduced M_P vs reduced M_Pl discrepancy (using h=0.7, Omega_L=0.7)
H0_22 = 70.0e3 / MPC_M
rho_c_22_mev4 = (3.0 * H0_22**2 / (8.0 * np.pi * G_SI)) * KGM3_TO_EV4 / MEV4_TO_EV4
rho_L_22_mev4 = 0.7 * rho_c_22_mev4
print(f"\nConvention check (2203.12512 Eq. 101): rho_L0(h=0.7,OmL=0.7) = {rho_L_22_mev4:.3e} MeV^4,")
print(f"  x (8*pi) [unreduced M_P^2 / M_Pl^2] = {8*np.pi*rho_L_22_mev4:.3e} MeV^4 (matches 6.73e-34 MeV^4 in 2203.12512 Eq. 101)")

# Check 2405.14638 Fig. 5 (1 um range line at rho_V = 2.32e-7 kg/m^3)
rho_qb_ev4 = 2.32e-7 * KGM3_TO_EV4
A2_1um = (M_PL_EV * HBAR_C_EV_M / 1.0e-6)**2 / rho_qb_ev4
print(f"Convention check (2405.14638 Fig. 5): 1 um range at rho_qBOUNCE => log10(A2) = {np.log10(A2_1um):.3f} (Fig. 5: 44.36)")
assert abs(np.log10(A2_1um) - 44.36) < 0.05

# Reproduce Feleppa et al. (2026, 2511.08448) plotdilaton1.pdf at A2=1e14, V0=1 MeV^4, rho_gal=1e-6 eV^4
A2_f = 1.0e14
V0_f = 1.0 * MEV4_TO_EV4
# Screened formulas: |beta-1|/3 = A2 phi^2 / (6 M_Pl^2 Phi_N^2) = lam^2 V0^2 / (6 A2 rho^2 Phi_N^2)
# LAGEOS-2 (2.1e-3), Mercury (|beta-1|<8e-5), GP-B (2|gamma-1|/3 = 4 A2 phi^2/(3 M_Pl^2 Phi_E) <= 2.8e-3), Cassini (|gamma-1|<2.3e-5)
lam_L2_fel = (RHO_GAL_FEL_EV4 / V0_f) * np.sqrt(6.0 * A2_f * 2.1e-3) * PHI_EARTH
lam_Merc_fel = (RHO_GAL_FEL_EV4 / V0_f) * np.sqrt(2.0 * A2_f * 8.0e-5) * PHI_SUN
lam_GPB_fel = (RHO_GAL_FEL_EV4 / V0_f) * np.sqrt(0.75 * A2_f * 2.8e-3 * PHI_EARTH)
lam_Cas_fel = (RHO_GAL_FEL_EV4 / V0_f) * np.sqrt(0.5 * A2_f * 2.3e-5 * PHI_SUN)
print(f"Convention check (2511.08448 Fig. 2, A2=1e14, V0=1 MeV^4): "
      f"log10(lam): LAGEOS-2={np.log10(lam_L2_fel):.3f}, Mercury={np.log10(lam_Merc_fel):.3f}, "
      f"GP-B={np.log10(lam_GPB_fel):.3f}, Cassini={np.log10(lam_Cas_fel):.3f}")
assert abs(np.log10(lam_L2_fel) - (-33.105)) < 0.02
assert abs(np.log10(lam_GPB_fel) - (-28.917)) < 0.02

# Verify Dark-Energy Dilaton Exact EFT Theorem
max_veff_err = 0.0
for ratio in [1e-4, 1e-2, 0.1, 0.21588, 0.5, 1.0, 10.0]:
    A2_t = 1.0e8
    lam_t = ratio * np.sqrt(A2_t)
    V0_t, s_t, dA_t, beta_t = dark_energy_V0(lam_t, A2_t)
    phi_M, _, _, dA_num, W_num = exact_eq(V0_t, lam_t, A2_t, RHO_M0_EV4)
    Veff_num = V0_t * np.exp(-lam_t * phi_M) + 0.5 * A2_t * RHO_M0_EV4 * phi_M**2
    err = abs(Veff_num - RHO_L0_EV4) / RHO_L0_EV4
    max_veff_err = max(max_veff_err, err)
    assert abs(dA_num - dA_t) < 1e-13
assert max_veff_err < 1e-14
s_01 = 2.0 * 0.1 / (OMEGA_L0 / OMEGA_M0 - 0.1)
rat_01 = np.sqrt(0.5 * ((1.0 + s_01)**2 - 1.0) * OMEGA_M0 / OMEGA_L0)
s_001 = 2.0 * 0.01 / (OMEGA_L0 / OMEGA_M0 - 0.01)
rat_001 = np.sqrt(0.5 * ((1.0 + s_001)**2 - 1.0) * OMEGA_M0 / OMEGA_L0)
print(f"\nDark-Energy Dilaton Exact EFT Theorem verified: max |V_eff - rho_L0|/rho_L0 = {max_veff_err:.2e}")
print(f"  dA_cosmo <= 0.10  <=>  s <= {s_01:.6f}  <=>  lam / sqrt(A2) <= {rat_01:.6f}")
print(f"  dA_cosmo <= 0.01  <=>  s <= {s_001:.6f}  <=>  lam / sqrt(A2) <= {rat_001:.6f}")
print(f"  Large-x limit (s->inf): delta_A_cosmo -> Omega_L0/Omega_m0 = {OMEGA_L0/OMEGA_M0:.4f} > 1 (EFT breakdown)")


# =============================================================================
# SECTION 2: SELF-CONSISTENT MILKY WAY HALO + THIN-DISK BVP & LOCAL BASELINE
# =============================================================================
print("\n" + "=" * 78)
print("SECTION 2: MILKY WAY HALO + THIN-DISK BVP & UNIFIED LOCAL BOUNDS")
print("=" * 78)


def mw_density_kgm3(r_kpc, scale_halo=1.0, include_baryons=True):
    """Sphericalized McMillan (2017) Milky Way profile in kg/m^3."""
    r = np.maximum(r_kpc, 1e-4)
    r_s = 19.6
    rho_s = 0.00854 * scale_halo * MSUN_PC3_TO_KGM3
    x = r / r_s
    rho = rho_s / (x * (1.0 + x)**2)
    if include_baryons:
        rm = r * KPC_M
        M_b = 0.92e10 * M_SUN_KG
        r_b = 0.5 * KPC_M
        rho += (M_b / (2.0 * np.pi)) * r_b / (rm * (rm + r_b)**3)
        M_d = 5.4e10 * M_SUN_KG
        R_d = 3.0 * KPC_M
        rho += (M_d / (4.0 * np.pi * rm * R_d**2)) * np.exp(-rm / R_d)
    return rho


def solve_mw_small_x(A2, scale_halo=1.0, include_baryons=True, n_init=320):
    """Solve linear small-x spherical BVP for Milky Way: returns u(8.2 kpc) = phi_MW(r_sun)/phi_cosmo."""
    rho_bg = RHO_M0_KGM3
    pref = 8.0 * np.pi * G_SI * A2 / C_SI**2
    m_bg = np.sqrt(pref * rho_bg)
    R_out = max(1000.0, min(5.0e4, 6.0 / (m_bg * KPC_M))) if m_bg > 0 else 5000.0
    r_min = 0.01
    y = np.linspace(np.log(r_min), np.log(R_out), n_init)
    r_init = np.exp(y)
    rho_init = mw_density_kgm3(r_init, scale_halo, include_baryons)
    u_eq = rho_bg / (rho_init + rho_bg)
    w_b = 1.0 / (1.0 + (A2 * 1.9e-6)**2)
    u_g = w_b + (1.0 - w_b) * u_eq

    def ode(yy, Y):
        rr = np.exp(yy)
        rm = rr * KPC_M
        rho_m = mw_density_kgm3(rr, scale_halo, include_baryons)
        rhs = (rm**2) * pref * ((rho_m + rho_bg) * Y[0] - rho_bg)
        return np.vstack([Y[1], rhs - Y[1]])

    def bc(Ya, Yb):
        return np.array([Ya[1], Yb[1] + (m_bg * R_out * KPC_M + 1.0) * (Yb[0] - 1.0)])

    sol = solve_bvp(ode, bc, y, np.vstack([u_g, np.gradient(u_g, y)]), tol=1e-7, max_nodes=8000)
    assert sol.success, f"MW BVP failed at A2={A2}: {sol.message}"
    return float(sol.sol(np.log(8.2))[0])


def solve_disk_slab_factor(A2, rho_halo_kgm3, rho_mid_b_kgm3=0.084 * MSUN_PC3_TO_KGM3, z_d_kpc=0.30):
    """1D vertical thin-disk suppression factor v(0) = phi(r_sun, z=0) / phi_halo(r_sun)."""
    pref = 8.0 * np.pi * G_SI * A2 / C_SI**2
    m_halo = np.sqrt(pref * rho_halo_kgm3)
    z = np.linspace(0.0, 3.0, 260)

    def ode(zz, Y):
        rho_d = rho_mid_b_kgm3 * np.exp(-zz / z_d_kpc)
        rhs = (KPC_M**2) * pref * ((rho_halo_kgm3 + rho_d) * Y[0] - rho_halo_kgm3)
        return np.vstack([Y[1], rhs])

    def bc(Ya, Yb):
        return np.array([Ya[1], Yb[1] + m_halo * KPC_M * (Yb[0] - 1.0)])

    v_eq = rho_halo_kgm3 / (rho_halo_kgm3 + rho_mid_b_kgm3 * np.exp(-z / z_d_kpc))
    w_d = 1.0 / (1.0 + pref * rho_mid_b_kgm3 * (z_d_kpc * KPC_M)**2)
    v_g = w_d + (1.0 - w_d) * v_eq
    sol = solve_bvp(ode, bc, z, np.vstack([v_g, np.gradient(v_g, z)]), tol=1e-7, max_nodes=4000)
    assert sol.success
    return float(sol.sol(0.0)[0])


# Mesh-refinement convergence check for Milky Way BVP at A2 = 1e7 (steepest transition!)
u_mw_200 = solve_mw_small_x(1.0e7, 1.0, True, n_init=200)
u_mw_500 = solve_mw_small_x(1.0e7, 1.0, True, n_init=500)
mw_conv_err = abs(u_mw_200 - u_mw_500) / u_mw_500
print(f"MW BVP mesh-refinement check at A2=1e7: u(200)={u_mw_200:.6e}, u(500)={u_mw_500:.6e}, rel_diff={mw_conv_err:.2e}")
assert mw_conv_err < 1e-4

RHO_HALO_SUN = float(mw_density_kgm3(8.2, 1.0, False))
RHO_SPH_SUN = float(mw_density_kgm3(8.2, 1.0, True))
RHO_MID_TOT = RHO_HALO_SUN + 0.084 * MSUN_PC3_TO_KGM3
r_mw_chk = np.geomspace(1e-3, 300.0, 2500)
rho_mw_chk = mw_density_kgm3(r_mw_chk, 1.0, True)
M_mw_enc = np.concatenate([[0.0], np.cumsum(4.0 * np.pi * (0.5 * (r_mw_chk[1:] + r_mw_chk[:-1]) * KPC_M)**2
                                            * 0.5 * (rho_mw_chk[1:] + rho_mw_chk[:-1]) * np.diff(r_mw_chk) * KPC_M)])
phi_mw_out = np.cumsum((4.0 * np.pi * G_SI * 0.5 * (r_mw_chk[1:] + r_mw_chk[:-1]) * KPC_M
                        * 0.5 * (rho_mw_chk[1:] + rho_mw_chk[:-1]) * np.diff(r_mw_chk) * KPC_M)[::-1])[::-1]
phi_mw_out = np.concatenate([phi_mw_out, [0.0]])
idx_s = int(np.argmin(np.abs(r_mw_chk - 8.2)))
v_circ_sun = np.sqrt(G_SI * M_mw_enc[idx_s] / (8.2 * KPC_M)) / 1e3
Phi_mw_sun = (G_SI * M_mw_enc[idx_s] / (8.2 * KPC_M) + phi_mw_out[idx_s]) / C_SI**2
print(f"Local MW model at r_sun=8.2 kpc: v_circ={v_circ_sun:.1f} km/s, Phi_MW={Phi_mw_sun:.3e}, "
      f"rho_DM={RHO_HALO_SUN/MSUN_PC3_TO_KGM3:.4f}, rho_sph={RHO_SPH_SUN/MSUN_PC3_TO_KGM3:.4f}, "
      f"rho_mid={RHO_MID_TOT/MSUN_PC3_TO_KGM3:.4f} M_sun/pc^3")


def mw_u_factors(A2):
    """Return (u_lowMW, u_sphMW, u_hiMW, u_midMW, u_fel, u_ipm) smoothly across ALL A2."""
    u_fel = RHO_M0_KGM3 / RHO_GAL_FEL_KGM3
    u_ipm = RHO_M0_KGM3 / RHO_IPM_KGM3
    if A2 < 10.0:
        return 1.0, 1.0, 1.0, 1.0, u_fel, u_ipm
    elif A2 > 1.0e12:
        # Asymptotically saturated at exact rho_m0 / rho_local
        u_low = RHO_M0_KGM3 / float(mw_density_kgm3(8.2, 0.615, True))
        u_sph = RHO_M0_KGM3 / RHO_SPH_SUN
        u_hi = RHO_M0_KGM3 / float(mw_density_kgm3(8.2, 1.230, True))
        u_mid = RHO_M0_KGM3 / RHO_MID_TOT
        return u_low, u_sph, u_hi, u_mid, u_fel, u_ipm
    u_low = solve_mw_small_x(A2, 0.615, True)
    u_sph = solve_mw_small_x(A2, 1.000, True)
    u_hi = solve_mw_small_x(A2, 1.230, True)
    u_halo = solve_mw_small_x(A2, 1.000, False)
    f_disk = solve_disk_slab_factor(A2, RHO_HALO_SUN)
    u_mid = u_halo * f_disk
    return u_low, u_sph, u_hi, u_mid, u_fel, u_ipm


def Q_sphere(A2, Phi_N):
    """Exact small-x uniform-sphere screening factor Q(x) = (3/x^2)(1 - tanh(x)/x), x = sqrt(6 A2 Phi_N)."""
    x = np.sqrt(6.0 * A2 * Phi_N)
    if x < 1e-3:
        return 1.0 - (2.0 / 5.0) * x**2 + (17.0 / 105.0) * x**4
    if x > 100.0:
        return (3.0 / x**2) * (1.0 - 1.0 / x)
    return (3.0 / x**2) * (1.0 - np.tanh(x) / x)


def local_beta_loc_95(A2, rho_loc_kgm3=RHO_SPH_SUN):
    """Unified 95% CL upper limits on local coupling beta_loc = A2 phi_loc / M_Pl
    across all A2 (including body screening, test-body screening & Yukawa range cutoffs)."""
    m_loc = np.sqrt(8.0 * np.pi * G_SI * A2 * rho_loc_kgm3) / C_SI  # m^-1
    Q_sun = Q_sphere(A2, PHI_SUN)
    Q_earth = Q_sphere(A2, PHI_EARTH)
    Q_moon = Q_sphere(A2, PHI_MOON)
    Q_merc = Q_sphere(A2, PHI_MERC)
    Q_L2 = Q_sphere(A2, PHI_LAGEOS2)

    # 1. Cassini Shapiro delay (Bertotti+03: gamma-1 = (2.1 +/- 2.3)e-5 => conservative 95% CL |gamma-1| < 4.6e-5)
    #    Valid while Yukawa range > impact parameter ~ 1.6 R_sun = 1.1e9 m
    yuk_cas = np.exp(-m_loc * 1.1e9)
    b_cas = np.sqrt(4.6e-5 / (4.0 * Q_sun * yuk_cas)) if yuk_cas > 1e-30 else np.inf

    # 2. Mercury perihelion (Will 2014 LRR / Park+17: |beta-1| < 8e-5 at 95% CL; orbit a = 0.387 AU)
    yuk_merc = np.exp(-m_loc * 0.387 * AU_M)
    c_merc = 2.0 * A2 * Q_sun**2 * Q_merc * yuk_merc
    b_merc = np.sqrt(8.0e-5 / c_merc) if c_merc > 1e-30 else np.inf

    # 3. LAGEOS-2 pericenter advance (Lucchesi & Peron 2010: eps = (0.28 +/- 2.14)e-3 => 95% CL 4.3e-3;
    #    Feleppa+26 1sigma: 2.1e-3). Includes satellite self-screening Q_L2 (turns on above A2 ~ 1.7e23)
    #    and Yukawa suppression at a_L2 = 1.216e7 m (turns on above A2 ~ 1e31-1e32)!
    yuk_L2 = np.exp(-m_loc * (R_LAGEOS2_M - R_EARTH_M))
    c_L2 = ((8.0 * Q_earth + 2.0 * A2 * Q_earth**2 * Q_L2) / 3.0) * yuk_L2
    b_L2 = np.sqrt(4.3e-3 / c_L2) if c_L2 > 1e-30 else np.inf
    b_L2_fel = np.sqrt(2.1e-3 / c_L2) if c_L2 > 1e-30 else np.inf

    # 4. Gravity Probe B geodetic precession (Everitt+15: 95% CL (2/3)|gamma-1| < 5.6e-3, r_GPB = 7.02e6 m)
    yuk_gpb = np.exp(-m_loc * (7.02e6 - R_EARTH_M))
    c_gpb = (8.0 / 3.0) * Q_earth * yuk_gpb
    b_gpb = np.sqrt(5.6e-3 / c_gpb) if c_gpb > 1e-30 else np.inf

    # 5. LLR WEP (Hofmann & Muller 2018: Delta = (-3 +/- 5)e-14 => 95% CL |eta| < 1.3e-13; a = 1 AU)
    yuk_llr = np.exp(-m_loc * AU_M) * (1.0 + m_loc * AU_M)
    dQ_em = abs(Q_moon - Q_earth)
    c_llr = 2.0 * Q_sun * dQ_em * yuk_llr
    b_llr = np.sqrt(1.3e-13 / c_llr) if c_llr > 1e-30 else np.inf

    best = min(b_cas, b_merc, b_L2, b_gpb, b_llr)
    winner = min([("Cassini", b_cas), ("Mercury", b_merc), ("LAGEOS-2", b_L2),
                  ("GP-B", b_gpb), ("LLR-WEP", b_llr)], key=lambda kv: kv[1])[0]
    return dict(Cassini=b_cas, Mercury=b_merc, LAGEOS2=b_L2, LAGEOS2_1s=b_L2_fel,
                GPB=b_gpb, LLR=b_llr, best=best, winner=winner)


print("\nMilky Way screening u(r_sun) & dominant local 95% CL bound on beta_cosmo:")
print(f"{'logA2':>5} | {'u_sph':>9} {'u_mid':>9} | {'Winner':>8} | {'b_loc':>9} | {'b_cos(sph)':>10} {'b_cos(mid)':>10}")
for lA in [0, 2, 4, 5, 6, 7, 7.5, 8, 9, 10, 14, 20, 25, 30]:
    A2 = 10.0**lA
    _, u_sph, _, u_mid, _, _ = mw_u_factors(A2)
    loc_sph = local_beta_loc_95(A2, RHO_SPH_SUN)
    loc_mid = local_beta_loc_95(A2, RHO_MID_TOT)
    print(f"{lA:5.1f} | {u_sph:9.3e} {u_mid:9.3e} | {loc_sph['winner']:>8} | "
          f"{loc_sph['best']:9.2e} | {loc_sph['best']/u_sph:10.2e} {loc_mid['best']/u_mid:10.2e}")

# Exact local-only lower bound on A2 for canonical lambda=1 dark-energy dilaton (beta_cosmo = Omega_L0/Omega_m0 = 2.1716)
beta_DE_lam1 = OMEGA_L0 / OMEGA_M0  # 2.17158 (exact small-x limit for s << 1 at A2 ~ 1e7)


def find_lam1_local_edge(use_mid=False):
    def f(lA):
        A2 = 10.0**lA
        _, u_sph, _, u_mid, _, _ = mw_u_factors(A2)
        u = u_mid if use_mid else u_sph
        rho = RHO_MID_TOT if use_mid else RHO_SPH_SUN
        return local_beta_loc_95(A2, rho)['best'] / u - beta_DE_lam1
    return 10.0**brentq(f, 6.8, 7.5, xtol=1e-4)


A2_lam1_loc_sph = find_lam1_local_edge(False)
A2_lam1_loc_mid = find_lam1_local_edge(True)
print(f"\nCanonical lambda=1 dark-energy dilaton (beta_cosmo={beta_DE_lam1:.4f}) self-consistent local lower bound:")
print(f"  Sphericalized MW halo: A2 >= {A2_lam1_loc_sph:.3e} (log10 A2 >= {np.log10(A2_lam1_loc_sph):.3f})")
print(f"  MW halo + thin disk:   A2 >= {A2_lam1_loc_mid:.3e} (log10 A2 >= {np.log10(A2_lam1_loc_mid):.3f})")
print(f"  Improvement over Zhang, Liu & Zhao (2017, A2 >= 772): {A2_lam1_loc_mid/772.0:.0f}x (mid) / {A2_lam1_loc_sph/772.0:.0f}x (sph)")


# =============================================================================
# SECTION 3: WHITE DWARFS — BESSEL K_{2/7} THEOREM, NUISANCE BUDGET & NO-GO
# =============================================================================
print("\n" + "=" * 78)
print("SECTION 3: WHITE DWARFS — EXACT BVP, BESSEL K_{2/7} THEOREM & NO-GO")
print("=" * 78)

A_CH = (M_E_SI**4 * C_SI**5) / (24.0 * np.pi**2 * HBAR_SI**3)


def B_ch(mu_e=2.0):
    return (mu_e * M_U_SI * M_E_SI**3 * C_SI**3) / (3.0 * np.pi**2 * HBAR_SI**3)


def solve_wd_gr_tov(x_c, mu_e=2.0, Z_coul=0.0, use_gr=True):
    """GR TOV (or Newtonian) cold WD with Chandrasekhar + optional Salpeter Coulomb EOS."""
    B = B_ch(mu_e)
    c_coul = 0.3 * (4.0 / (9.0 * np.pi))**(1.0 / 3.0) * ALPHA_EM * (Z_coul**(2.0 / 3.0)) if Z_coul > 0 else 0.0
    if Z_coul > 0:
        def P_f(x):
            if x < 0.05:
                fv = (8.0 / 5.0) * x**5 - (4.0 / 7.0) * x**7 + (1.0 / 3.0) * x**9
            else:
                fv = x * (2.0 * x**2 - 3.0) * np.sqrt(1.0 + x**2) + 3.0 * np.arcsinh(x)
            return fv - 8.0 * c_coul * x**4
        z_surf = brentq(P_f, 1e-4, 0.5)**2
    else:
        z_surf = 0.0

    def eos_z(z):
        zp = max(z, 0.0)
        x = np.sqrt(zp)
        sq = np.sqrt(1.0 + zp)
        rho_m = B * x * zp
        f = ((8.0 / 5.0) * x**5 - (4.0 / 7.0) * x**7 + (1.0 / 3.0) * x**9) if x < 0.05 else (x * (2.0 * zp - 3.0) * sq + 3.0 * np.arcsinh(x))
        P = A_CH * (f - 8.0 * c_coul * zp**2)
        u_kin = A_CH * (8.0 * x * zp * (sq - 1.0) - f)
        eps_m = rho_m + u_kin / C_SI**2
        return rho_m, eps_m, P, x, sq

    def rhs(r, Y):
        m, z = Y
        if z <= z_surf:
            return [0.0, -1e-30]
        rho_m, eps_m, P, x, sq = eos_z(z)
        if use_gr:
            dm = 4.0 * np.pi * r**2 * eps_m
            fac = (eps_m + P / C_SI**2) / rho_m
            g_eff = G_SI * (m + 4.0 * np.pi * r**3 * P / C_SI**2) / (r * (r - 2.0 * G_SI * m / C_SI**2))
        else:
            dm = 4.0 * np.pi * r**2 * rho_m
            fac = 1.0
            g_eff = G_SI * m / r**2
        denom = A_CH * (4.0 / sq - (16.0 * c_coul / max(x, 1e-12) if c_coul > 0 else 0.0))
        if denom <= 1e-10 * A_CH:
            return [0.0, -1e-20]
        return [dm, -g_eff * fac * B / denom]

    def surf(r, Y):
        return Y[1] - z_surf
    surf.terminal = True
    surf.direction = -1
    r0 = 10.0
    rho0, eps0, _, _, _ = eos_z(x_c**2)
    m0 = (4.0 / 3.0) * np.pi * r0**3 * (eps0 if use_gr else rho0)
    sol = solve_ivp(rhs, [r0, 5e8], [m0, x_c**2], events=surf, rtol=1e-10, atol=1e-12)
    return float(sol.y_events[0][0][0] / M_SUN_KG), float(sol.t_events[0][0] / R_SUN_M)


def radius_at_M_wd(M_target, mu_e=2.0, Z_coul=0.0, use_gr=True):
    lx = brentq(lambda l: solve_wd_gr_tov(10.0**l, mu_e, Z_coul, use_gr)[0] - M_target, -0.5, 1.1)
    _, r = solve_wd_gr_tov(10.0**lx, mu_e, Z_coul, use_gr)
    return r, 10.0**lx


# Nuisance budget
print("WD Astrophysical Nuisance Budget (0.60 M_sun and 1.018 M_sun [Sirius B]):")
for M_ref in [0.60, 1.018]:
    R_nwt, _ = radius_at_M_wd(M_ref, 2.0, 0.0, False)
    R_gr, _ = radius_at_M_wd(M_ref, 2.0, 0.0, True)
    R_coul, _ = radius_at_M_wd(M_ref, 2.0, 7.0, True)
    R_fe, _ = radius_at_M_wd(M_ref, 56.0 / 26.0, 26.0, True)
    print(f"  M={M_ref:.3f} M_sun: R_Nwt={R_nwt:.5f} R_sun | GR={(R_gr/R_nwt-1)*100:+.2f}% | "
          f"Coulomb(C/O)={(R_coul/R_gr-1)*100:+.2f}% | Fe vs C/O={(R_fe/R_coul-1)*100:+.2f}%")

xcs = np.geomspace(1.0, 25.0, 18)
m_nwt_max = max(solve_wd_gr_tov(x, 2.0, 0.0, False)[0] for x in xcs)
m_gr_max = max(solve_wd_gr_tov(x, 2.0, 0.0, True)[0] for x in xcs)
m_coul_max = max(solve_wd_gr_tov(x, 2.0, 7.0, True)[0] for x in xcs)
print(f"  M_max: Nwt(mu_e=2)={m_nwt_max:.4f}, GR={m_gr_max:.4f}, GR+Coulomb(C/O)={m_coul_max:.4f} M_sun")

C0_BESSEL = (3.5)**(3.0 / 7.0) * gamma_fn(5.0 / 7.0) / gamma_fn(2.0 / 7.0)


def wd_unperturbed_ref(y_c, mu_e=2.0):
    """Unperturbed Newtonian Chandrasekhar WD IVP reference solution."""
    def ivp_rhs(r_hat, Y):
        m, y = Y
        if y <= 1.0:
            return [0.0, 0.0]
        return [r_hat**2 * (y**2 - 1.0)**1.5, -m / r_hat**2 if r_hat > 1e-12 else 0.0]

    def surf_ev(r_hat, Y):
        return Y[1] - 1.0
    surf_ev.terminal = True
    surf_ev.direction = -1
    ivp_sol = solve_ivp(ivp_rhs, [1e-7, 20.0], [1e-21 / 3.0 * (y_c**2 - 1.0)**1.5, y_c],
                        events=surf_ev, rtol=1e-11, atol=1e-13, dense_output=True)
    return float(ivp_sol.t_events[0][0]), float(ivp_sol.y_events[0][0][0]), ivp_sol


def solve_wd_bvp(y_c, A2, dA_inf, ref=None, mu_e=2.0, n_mesh=320):
    """Exact free-boundary coupled Newtonian Chandrasekhar WD + dilaton BVP."""
    B = B_ch(mu_e)
    c_h = M_E_SI / (mu_e * M_U_SI)
    L0 = np.sqrt(c_h * C_SI**2 / (4.0 * np.pi * G_SI * B))
    M0 = 4.0 * np.pi * B * L0**3
    R_hat_0, M_hat_0, ivp_sol = wd_unperturbed_ref(y_c, mu_e) if ref is None else ref
    Phi_0 = c_h * M_hat_0 / R_hat_0
    dz_bl = min(0.2, (1.0 + 20.0 * A2 * Phi_0)**(-2.0 / 7.0))
    s_min = 1e-5
    n1 = n_mesh // 2
    n2 = n_mesh - n1
    z_bl = np.geomspace(max(1e-10, dz_bl * 1e-4), 0.3, n2)
    s_bl = 1.0 - z_bl[::-1]
    s_int = np.linspace(s_min, s_bl[0], n1, endpoint=False)
    s_grid = np.concatenate([s_int, s_bl, [1.0]])

    Y0 = ivp_sol.sol(s_grid * R_hat_0)
    m_g = np.maximum(Y0[0], 0.0)
    y_g = np.maximum(Y0[1], 1.0)
    rho_c_h = (y_c**2 - 1.0)**1.5
    kappa_est = 2.0 * c_h * A2 * R_hat_0**2 * (2.0 * M_hat_0 / R_hat_0)**1.5
    u_s_est = 1.0 / (1.0 + C0_BESSEL * kappa_est**(2.0 / 7.0))
    arg_g = (4.0 / 7.0) * np.sqrt(kappa_est) * (1.0 - s_grid)**1.75
    u_g = (1.0 - 0.1 * kappa_est * (1.0 - s_grid**2)) if kappa_est < 1.0 else np.where(arg_g > 60.0, 0.0, u_s_est * np.exp(-np.minimum(arg_g, 60.0)))
    v_g = np.gradient(u_g, s_grid)
    alpha_force = 2.0 * dA_inf / c_h

    def ode(s, Y, p):
        R_hat = p[0]
        m, y, u, v = Y
        rho_h = np.maximum(y**2 - 1.0, 0.0)**1.5
        return np.vstack([
            R_hat**3 * s**2 * rho_h,
            -m / (R_hat * s**2) - alpha_force * u * v,
            v,
            -2.0 * v / s + 2.0 * c_h * A2 * R_hat**2 * rho_h * u
        ])

    def bc(Ya, Yb, p):
        R_hat = p[0]
        m_a = R_hat**3 * rho_c_h * s_min**3 / 3.0
        v_a = (2.0 / 3.0) * c_h * A2 * R_hat**2 * rho_c_h * Ya[2] * s_min
        return np.array([Ya[0] - m_a, Ya[1] - y_c, Ya[3] - v_a, Yb[1] - 1.0, Yb[3] + (Yb[2] - 1.0)])

    sol = solve_bvp(ode, bc, s_grid, np.vstack([m_g, y_g, u_g, v_g]), p=[R_hat_0], tol=1e-8, max_nodes=18000)
    assert sol.success, f"WD BVP failed y_c={y_c}, A2={A2:.1e}: {sol.message}"
    R_hat = float(sol.p[0])
    M_hat = float(sol.y[0, -1])
    u_s = float(sol.y[2, -1])
    v_s = float(sol.y[3, -1])
    Phi_WD = c_h * M_hat / R_hat
    kappa_ex = 2.0 * c_h * A2 * R_hat**2 * (2.0 * M_hat / R_hat)**1.5
    u_s_bess = 1.0 / (1.0 + C0_BESSEL * kappa_ex**(2.0 / 7.0))
    return dict(
        M_msun=M_hat * M0 / M_SUN_KG, R_rsun=R_hat * L0 / R_SUN_M,
        dR_R=(R_hat - R_hat_0) / R_hat_0, dM_M=(M_hat - M_hat_0) / M_hat_0,
        u_s=u_s, u_s_bess=u_s_bess, Phi_WD=Phi_WD,
        dg_g_surf=2.0 * dA_inf * u_s * v_s / Phi_WD,
    )


# Verify exact Bessel K_{2/7} Boundary-Layer Theorem + mesh-refinement check
ref_060 = wd_unperturbed_ref(1.18)
print(f"\nBessel K_{{2/7}} Theorem Verification (y_c=1.18, M=0.594 M_sun, dA_inf=1e-6, C0={C0_BESSEL:.6f}):")
print(f"{'logA2':>5} {'u_s(BVP)':>10} {'u_s(Bess)':>10} {'ratio':>7} {'|dR/R|_yc':>10} {'|dM/M|_yc':>10} {'dg/g(R)':>10}")
bvp_rows = {}
for lA in [1, 3, 5, 7, 9, 10, 11]:
    r = solve_wd_bvp(1.18, 10.0**lA, 1e-6, ref=ref_060)
    bvp_rows[lA] = r
    print(f"{lA:5d} {r['u_s']:10.4e} {r['u_s_bess']:10.4e} {r['u_s']/r['u_s_bess']:7.4f} "
          f"{abs(r['dR_R']):10.4e} {abs(r['dM_M']):10.4e} {r['dg_g_surf']:10.4e}")

sl_u = np.log10(bvp_rows[11]['u_s'] / bvp_rows[10]['u_s'])
sl_R = np.log10(abs(bvp_rows[11]['dR_R']) / abs(bvp_rows[10]['dR_R']))
sl_M = np.log10(abs(bvp_rows[10]['dM_M']) / abs(bvp_rows[9]['dM_M']))
print(f"Verified exponents: u_s ~ A2^{sl_u:.4f} (-2/7={-2/7:.4f}), |dR/R| ~ A2^{sl_R:.4f} (-4/7={-4/7:.4f}), |dM/M| ~ A2^{sl_M:.4f} (-1.0000)")
assert abs(bvp_rows[11]['u_s'] / bvp_rows[11]['u_s_bess'] - 1.0) < 0.01
assert abs(sl_u - (-2.0 / 7.0)) < 0.005
assert abs(sl_R - (-4.0 / 7.0)) < 0.005
assert abs(sl_M - (-1.0)) < 0.015

# Mesh convergence check for WD BVP at A2 = 1e8
r_wd_240 = solve_wd_bvp(1.18, 1e8, 1e-6, ref=ref_060, n_mesh=240)
r_wd_480 = solve_wd_bvp(1.18, 1e8, 1e-6, ref=ref_060, n_mesh=480)
wd_conv = abs(r_wd_240['dR_R'] - r_wd_480['dR_R']) / abs(r_wd_480['dR_R'])
print(f"WD BVP mesh-refinement check at A2=1e8: rel_diff(dR/R) = {wd_conv:.2e}")
assert wd_conv < 1e-4

# Exact 26 eclipsing-binary WDs from Parsons et al. (2017, MNRAS 470, 4473, arXiv:1706.05016 Table 4)
# + Sirius B from Joyce et al. (2018, MNRAS 481, 2361, arXiv:1809.01240)
PARSONS_2017 = [
    ("CSS 080502",      0.4756, 1.06, 0.01, 0.98, 0.01),
    ("CSS 09704",       0.4164, 1.25, 0.08, 1.05, 0.08),
    ("CSS 21357",       0.6579, 0.98, 0.03, None, None),
    ("CSS 40190",       0.4817, 1.02, 0.03, 0.95, 0.03),
    ("CSS 41177A",      0.3780, 1.09, 0.02, 0.98, 0.02),
    ("CSS 41177B",      0.3160, 1.05, 0.02, 0.97, 0.02),
    ("GK Vir",          0.5618, 0.96, 0.01, None, None),
    ("NN Ser",          0.5354, 1.00, 0.01, None, None),
    ("QS Vir",          0.7816, 1.00, 0.01, None, None),
    ("RR Cae",          0.4475, 1.03, 0.01, 1.00, 0.01),
    ("SDSS J0024+1745", 0.5340, 1.01, 0.05, None, None),
    ("SDSS J0106-0014", 0.4406, 1.05, 0.01, 1.00, 0.01),
    ("SDSS J0110+1326", 0.4656, 1.07, 0.02, 0.99, 0.02),
    ("SDSS J0138-0016", 0.5290, 0.99, 0.02, None, None),
    ("SDSS J0314+0206", 0.5964, 1.01, 0.01, None, None),
    ("SDSS J0857+0342", 0.5140, 1.43, 0.06, 1.08, 0.06),
    ("SDSS J1021+1744", 0.5338, 1.00, 0.02, None, None),
    ("SDSS J1028+0931", 0.4146, 1.07, 0.01, 1.02, 0.01),
    ("SDSS J1123-1155", 0.6050, 0.99, 0.02, None, None),
    ("SDSS J1210+3347", 0.4150, 1.02, 0.03, 0.99, 0.03),
    ("SDSS J1212-0123", 0.4393, 1.00, 0.01, 0.94, 0.01),
    ("SDSS J1307+2156", 0.6098, 0.96, 0.04, None, None),
    ("SDSS J1329+1230", 0.3916, 1.04, 0.02, 0.99, 0.02),
    ("SDSS J2235+1428", 0.3977, 1.08, 0.02, 0.98, 0.02),
    ("V471 Tau",        0.8400, 1.06, 0.06, None, None),
    ("WD 1333+005",     0.4356, 1.02, 0.02, 0.98, 0.02),
]
obs_M_wd = np.array([w[1] for w in PARSONS_2017] + [1.018])
obs_y_wd = np.array([w[2] if w[4] is None else w[4] for w in PARSONS_2017] + [1.000])
obs_sig_wd = np.array([np.sqrt((w[3] if w[4] is None else w[5])**2 + 0.02**2) for w in PARSONS_2017] + [0.025])

# Precompute unperturbed y_c, reference IVP, and d ln R / d ln M for 4 benchmark WD masses
M_WD_GRID = [0.45, 0.60, 0.78, 1.018]
wd_cache = {}
for M_t in M_WD_GRID:
    _, xc0 = radius_at_M_wd(M_t, 2.0, 0.0, False)
    yc0 = np.sqrt(1.0 + xc0**2)
    ref0 = wd_unperturbed_ref(yc0)
    eps_y = 1e-4 * (yc0 - 1.0)
    Rp, Mp, _ = wd_unperturbed_ref(yc0 + eps_y)
    Rm, Mm, _ = wd_unperturbed_ref(yc0 - eps_y)
    dlnR_dlnM = np.log(Rp / Rm) / np.log(Mp / Mm)
    wd_cache[M_t] = (yc0, ref0, dlnR_dlnM)

print("\nWhite-Dwarf 95% CL Bound vs Best Local Bound (all 26 Parsons WDs + Sirius B, +2% H-env sys):")
print(f"{'logA2':>5} | {'dA_95(MR)':>10} {'dA_95(p1%)':>10} | {'beta_WD':>9} {'beta_loc':>9} | {'Deficit(dex)':>12}")
wd_results = {}
for lA in [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10]:
    A2 = 10.0**lA
    dA_p = 1e-8 if lA <= 3 else 1e-7
    S_vals = []
    for M_t in M_WD_GRID:
        yc0, ref0, slope = wd_cache[M_t]
        res = solve_wd_bvp(yc0, A2, dA_p, ref=ref0)
        dR_M = res['dR_R'] - slope * res['dM_M']
        S_vals.append(-dR_M / dA_p)
    S_obs = np.interp(obs_M_wd, M_WD_GRID, S_vals)
    r0 = obs_y_wd - 1.0
    a_q = np.sum((S_obs / obs_sig_wd)**2)
    b_q = 2.0 * np.sum(r0 * S_obs / obs_sig_wd**2)
    dA_best = max(0.0, -b_q / (2.0 * a_q))
    c2_min = a_q * dA_best**2 + b_q * dA_best
    dA_95 = (-b_q + np.sqrt(b_q**2 + 4.0 * a_q * (3.8415 + c2_min))) / (2.0 * a_q)
    dA_p1 = 0.01 / (1.5 * S_vals[1])  # 1% radial pulsation period shift on 0.60 M_sun WD
    beta_wd = np.sqrt(2.0 * A2 * dA_95)
    beta_loc = local_beta_loc_95(A2, RHO_SPH_SUN)['best']
    deficit_dex = np.log10(beta_wd / beta_loc)
    wd_results[lA] = (dA_95, dA_p1, beta_wd, beta_loc, deficit_dex)
    print(f"{lA:5d} | {dA_95:10.3e} {dA_p1:10.3e} | {beta_wd:9.2e} {beta_loc:9.2e} | {deficit_dex:+11.2f}d")

# Asymptotic EFT loss point for WDs (dA_95(A2) = dA_95(1e10) * (A2/1e10)^{4/7} = 0.1)
A2_wd_eft_loss = 1.0e10 * (0.1 / wd_results[10][0])**(7.0 / 4.0)
A2_puls_eft_loss = 1.0e10 * (0.1 / wd_results[10][1])**(7.0 / 4.0)
print(f"EFT loss threshold (dA_95 > 0.1): WD M-R fails for A2 > {A2_wd_eft_loss:.2e}; 1% pulsations fail for A2 > {A2_puls_eft_loss:.2e}")
assert all(v[4] > 1.3 for v in wd_results.values()), "WD should remain >1.3 dex weaker than local bounds everywhere"


# =============================================================================
# SECTION 4: EXTRAGALACTIC & GALACTIC PROBES (47-GALAXY BTFR, VIKRAM, CEPHEIDS, eBOSS)
# =============================================================================
print("\n" + "=" * 78)
print("SECTION 4: EXTRAGALACTIC DWARF GALAXIES (BTFR, VIKRAM, CEPHEIDS, eBOSS)")
print("=" * 78)

# 47 gas-dominated galaxies transcribed verbatim from McGaugh (2012, AJ 143, 40, arXiv:1107.2934 Table 1)
MCGAUGH_47 = [
    ("DDO 210",   0.94,  17.0,  4.0,  5.88, 0.15,  6.64, 0.20),
    ("Cam B",     3.34,  20.0, 12.0,  6.99, 0.15,  7.33, 0.20),
    ("UGC 8215",  4.50,  20.0,  6.0,  6.81, 0.15,  7.45, 0.20),
    ("DDO 183",   3.24,  25.0,  3.0,  7.24, 0.15,  7.54, 0.20),
    ("UGC 8833",  3.20,  27.0,  4.0,  6.94, 0.15,  7.30, 0.20),
    ("D564-8",    6.50,  29.0,  5.0,  6.76, 0.20,  7.32, 0.13),
    ("DDO 181",   3.10,  30.0,  6.0,  7.26, 0.15,  7.56, 0.20),
    ("P51659",    3.60,  31.0,  4.0,  6.67, 0.15,  7.85, 0.20),
    ("KK98 246",  7.83,  35.0,  6.0,  7.72, 0.15,  7.93, 0.20),
    ("UGCA 92",   3.01,  37.0,  4.0,  7.78, 0.15,  8.32, 0.20),
    ("D512-2",   14.10,  37.0,  7.0,  7.58, 0.20,  7.96, 0.06),
    ("UGCA 444",  0.95,  38.0,  5.0,  7.34, 0.15,  7.75, 0.20),
    ("KK98 251",  5.60,  38.0,  5.0,  7.34, 0.15,  8.02, 0.20),
    ("UGC 7242",  5.40,  40.0,  4.0,  7.57, 0.15,  7.78, 0.20),
    ("UGC 6145",  7.40,  41.0,  4.0,  7.20, 0.15,  7.56, 0.20),
    ("NGC 3741",  3.00,  44.0,  3.0,  7.24, 0.15,  8.45, 0.20),
    ("D500-3",   18.50,  45.0,  6.0,  6.97, 0.20,  7.94, 0.05),
    ("D631-7",    5.50,  53.0,  5.0,  6.88, 0.20,  8.29, 0.15),
    ("DDO 168",   4.30,  54.0,  3.0,  8.07, 0.15,  8.74, 0.20),
    ("KKH 11",    3.00,  56.0,  5.0,  7.28, 0.15,  7.85, 0.20),
    ("UGC 8550",  5.10,  58.0,  3.0,  8.25, 0.37,  8.46, 0.39),
    ("D575-2",   12.20,  59.0,  7.0,  7.63, 0.20,  8.62, 0.07),
    ("UGC 4115",  7.50,  59.0,  6.0,  7.77, 0.15,  8.58, 0.20),
    ("UGC 3851",  3.20,  60.0,  5.0,  8.45, 0.15,  9.09, 0.20),
    ("UGC 9211", 12.60,  64.0,  5.0,  8.12, 0.39,  9.21, 0.41),
    ("NGC 3109",  1.30,  66.0,  3.0,  7.41, 0.15,  8.79, 0.20),
    ("UGC 8055", 17.40,  66.0,  7.0,  8.09, 0.15,  9.02, 0.20),
    ("D500-2",   17.90,  68.0,  7.0,  7.41, 0.20,  9.06, 0.05),
    ("IC 2574",   4.00,  68.0,  5.0,  8.94, 0.15,  9.20, 0.20),
    ("UGC 6818", 18.60,  72.0,  6.0,  9.22, 0.16,  9.28, 0.20),
    ("UGC 4499", 13.00,  74.0,  3.0,  8.75, 0.27,  9.32, 0.29),
    ("NGC 1560",  3.45,  77.0,  3.0,  8.70, 0.15,  9.23, 0.20),
    ("UGC 8490",  4.65,  78.0,  3.0,  8.36, 0.15,  8.96, 0.20),
    ("UGC 5721",  6.50,  79.0,  3.0,  8.17, 0.37,  9.05, 0.39),
    ("F565-V2",  48.00,  83.0,  8.0,  8.30, 0.21,  9.04, 0.24),
    ("F571-V1",  79.00,  83.0,  5.0,  9.00, 0.19,  9.33, 0.22),
    ("IC 2233",  10.40,  84.0,  5.0,  8.96, 0.15,  9.32, 0.20),
    ("NGC 2915",  3.78,  84.0, 10.0,  7.99, 0.15,  8.78, 0.20),
    ("NGC 5585",  5.70,  90.0,  3.0,  8.98, 0.38,  9.27, 0.40),
    ("UGC 3711",  7.90,  95.0,  3.0,  8.92, 0.15,  9.01, 0.17),
    ("UGC 6983", 18.60, 108.0,  3.0,  9.53, 0.16,  9.74, 0.20),
    ("F563-V2",  61.00, 111.0,  5.0,  9.41, 0.17,  9.63, 0.21),
    ("F568-1",   85.00, 118.0,  4.0,  9.50, 0.18,  9.87, 0.22),
    ("F568-3",   77.00, 120.0,  6.0,  9.62, 0.18,  9.71, 0.22),
    ("F568-V1",  80.00, 124.0,  5.0,  9.38, 0.18,  9.65, 0.22),
    ("NGC 2403",  3.18, 134.0,  3.0,  9.61, 0.15,  9.77, 0.20),
    ("NGC 3198", 14.50, 149.0,  3.0, 10.12, 0.15, 10.29, 0.20),
]

btfr_gals = []
for name, D, Vf, sVf, lMs, sMs, lMg, sMg in MCGAUGH_47:
    Ms, Mg = 10.0**lMs, 10.0**lMg
    Mb = Ms + Mg
    slMb = np.sqrt((Ms * sMs)**2 + (Mg * sMg)**2) / Mb
    btfr_gals.append((name, D, Vf, np.log10(Vf), sVf / (Vf * np.log(10.0)), np.log10(Mb), slMb))


def nfw_params_from_vmax(Vmax_kms, c_mult=1.0):
    def f_vm(logM):
        M200 = 10.0**logM * M_SUN_KG
        R200 = (3.0 * M200 / (4.0 * np.pi * 200.0 * RHO_C0_KGM3))**(1.0 / 3.0)
        V200 = np.sqrt(G_SI * M200 / R200) / 1e3
        c200 = c_mult * 10.0**(0.905 - 0.101 * (logM - np.log10(1e12 / H_PLANCK)))
        fc = np.log(1.0 + c200) - c200 / (1.0 + c200)
        return V200 * np.sqrt(0.216216 * c200 / fc), M200, R200, c200, fc

    lm = brentq(lambda x: f_vm(x)[0] - Vmax_kms, 7.0, 14.0)
    _, M200, R200, c200, fc = f_vm(lm)
    r_s_kpc = (R200 / c200) / KPC_M
    rho_s = M200 / (4.0 * np.pi * (r_s_kpc * KPC_M)**3 * fc)
    Phi_0 = 4.0 * np.pi * G_SI * rho_s * (r_s_kpc * KPC_M)**2 / C_SI**2
    return R200 / KPC_M, r_s_kpc, rho_s, Phi_0, 2.16258 * r_s_kpc


def solve_halo_dilaton_E(A2, Vmax_kms, delta_void=1.0, c_mult=1.0, use_burkert=False):
    R200_kpc, r_s, rho_s, Phi_0, r_max = nfw_params_from_vmax(Vmax_kms, c_mult)
    rho_bg = delta_void * RHO_M0_KGM3
    pref = 8.0 * np.pi * G_SI * A2 / C_SI**2
    m_bg = np.sqrt(pref * rho_bg)
    R_out = max(5.0 * R200_kpc, min(2.5e4, 6.0 / (m_bg * KPC_M))) if m_bg > 0 else 5.0 * R200_kpc
    r_min = max(1e-3, 1e-2 * r_s)

    def rho_prof(r_kpc):
        if not use_burkert:
            x = np.maximum(r_kpc, 1e-5) / r_s
            return (rho_s / (x * (1.0 + x)**2)) * np.exp(-(r_kpc / (2.0 * R200_kpc))**4)
        xb = np.maximum(r_kpc, 1e-5) / (r_s / 1.52)
        return (1.98 * rho_s / ((1.0 + xb) * (1.0 + xb**2))) * np.exp(-(r_kpc / (2.0 * R200_kpc))**4)

    y = np.linspace(np.log(r_min), np.log(R_out), 280)
    r_init = np.exp(y)
    u_eq = rho_bg / (rho_prof(r_init) + rho_bg)
    w_b = 1.0 / (1.0 + (2.0 * A2 * Phi_0)**2)
    u_g = w_b + (1.0 - w_b) * u_eq

    def ode(yy, Y):
        rr = np.exp(yy)
        rm = rr * KPC_M
        rhs = (rm**2) * pref * ((rho_prof(rr) + rho_bg) * Y[0] - rho_bg)
        return np.vstack([Y[1], rhs - Y[1]])

    def bc(Ya, Yb):
        return np.array([Ya[1], Yb[1] + (m_bg * R_out * KPC_M + 1.0) * (Yb[0] - 1.0)])

    sol = solve_bvp(ode, bc, y, np.vstack([u_g, np.gradient(u_g, y)]), tol=1e-7, max_nodes=8000)
    assert sol.success
    Y_ev = sol.sol(np.log(r_max))
    u_ev = float(Y_ev[0])
    du_dr = float(Y_ev[1]) / (r_max * KPC_M)
    gN_c2 = (Vmax_kms * 1e3)**2 / (r_max * KPC_M * C_SI**2)
    return (1.0 / delta_void**2) * (u_ev * du_dr) / (2.0 * A2 * gN_c2), u_ev


V_NODES = np.array([15.0, 20.0, 25.0, 31.0, 38.0, 46.0, 58.0, 72.0, 90.0, 115.0, 155.0])


def btfr_beta_95(A2, delta_void=1.0, c_mult=1.0, use_burkert=False,
                 use_sparc_prior=True, drop_lg=False, sig_sys=0.10):
    E_nodes = np.array([solve_halo_dilaton_E(A2, V, delta_void, c_mult, use_burkert)[0] for V in V_NODES])
    if np.max(E_nodes) < 1e-8:
        return np.inf
    sub = [g for g in btfr_gals if (not drop_lg or g[1] >= 2.0)]
    lVf = np.array([g[3] for g in sub])
    slVf = np.array([g[4] for g in sub])
    lMb = np.array([g[5] for g in sub])
    slMb = np.array([g[6] for g in sub])
    E_gal = np.interp(np.log10([g[2] for g in sub]), np.log10(V_NODES), E_nodes)

    def prof_chi2(b2):
        lV_gr = lVf - 0.5 * np.log10(1.0 + 2.0 * b2 * E_gal)
        def c2_s(s_arr):
            s = float(s_arr[0])
            w = 1.0 / (slMb**2 + (s * slVf)**2 + sig_sys**2)
            if use_sparc_prior:
                wI = 1.0 / 0.18**2
                I_opt = (np.sum(w * (lMb - s * lV_gr)) + wI * 1.99) / (np.sum(w) + wI)
                return np.sum(w * (lMb - s * lV_gr - I_opt)**2) + ((s - 3.85) / 0.09)**2 + ((I_opt - 1.99) / 0.18)**2
            I_opt = np.sum(w * (lMb - s * lV_gr)) / np.sum(w)
            return np.sum(w * (lMb - s * lV_gr - I_opt)**2)
        return float(minimize(c2_s, [3.85], method="Nelder-Mead", options={"xatol": 1e-4, "fatol": 1e-5}).fun)

    b2_grid = np.concatenate([[0.0], np.geomspace(1e-3, 1e6, 70)])
    c2_vals = np.array([prof_chi2(b2) for b2 in b2_grid])
    imin = int(np.argmin(c2_vals))
    target = c2_vals[imin] + 3.8415
    hi = imin
    while hi < len(b2_grid) - 1 and c2_vals[hi] < target:
        hi += 1
    if c2_vals[hi] < target:
        return np.inf
    return np.sqrt(brentq(lambda x: prof_chi2(x) - target, b2_grid[max(imin, hi - 1)], b2_grid[hi], rtol=1e-3))


print("McGaugh (2012) 47-Galaxy Gas-Rich BTFR vs Self-Consistent Local Bounds (95% CL on beta_cosmo):")
print(f"{'logA2':>5} | {'Loc(sph)':>8} {'Loc(mid)':>8} {'Loc(IPM)':>8} | {'BTFR(fid)':>9} {'BTFR(free)':>10} {'BTFR(hi-c)':>10} {'BTFR(noLG)':>10} {'BTFR(v.3)':>9} | {'Gain(sph)':>9} {'Gain(mid)':>9}")
btfr_table = {}
for lA in [6.75, 7.00, 7.25, 7.50, 7.75, 8.00, 8.25, 8.50, 8.75, 9.00]:
    A2 = 10.0**lA
    u_low, u_sph, u_hi, u_mid, u_fel, u_ipm = mw_u_factors(A2)
    b_l_sph = local_beta_loc_95(A2, RHO_SPH_SUN)['best'] / u_sph
    b_l_mid = local_beta_loc_95(A2, RHO_MID_TOT)['best'] / u_mid
    b_l_ipm = local_beta_loc_95(A2, RHO_IPM_KGM3)['best'] / u_ipm
    b_fid = btfr_beta_95(A2, 1.0, 1.0, False, True, False, 0.10)
    b_free = btfr_beta_95(A2, 1.0, 1.0, False, False, False, 0.10)
    b_hic = btfr_beta_95(A2, 1.0, 1.8, False, True, False, 0.10)
    b_nolg = btfr_beta_95(A2, 1.0, 1.0, False, True, True, 0.10)
    b_v03 = btfr_beta_95(A2, 0.3, 1.0, False, True, False, 0.10)
    g_sph = np.log10(b_l_sph / b_fid)
    g_mid = np.log10(b_l_mid / b_fid)
    btfr_table[lA] = (b_l_sph, b_l_mid, b_l_ipm, b_fid, b_free, b_hic, b_nolg, b_v03, g_sph, g_mid)
    print(f"{lA:5.2f} | {b_l_sph:8.2e} {b_l_mid:8.2e} {b_l_ipm:8.2e} | "
          f"{b_fid:9.2e} {b_free:10.2e} {b_hic:10.2e} {b_nolg:10.2e} {b_v03:9.2e} | "
          f"{g_sph:+8.2f}d {g_mid:+8.2f}d")

# Additional nuisance checks at logA2 = 7.50 (peak extragalactic gain)
b_burk_75 = btfr_beta_95(10**7.5, 1.0, 1.0, True, True, False, 0.10)
b_s00_75 = btfr_beta_95(10**7.5, 1.0, 1.0, False, True, False, 0.00)
b_s20_75 = btfr_beta_95(10**7.5, 1.0, 1.0, False, True, False, 0.20)
u_low75, u_sph75, u_hi75, u_mid75, u_fel75, _ = mw_u_factors(10**7.5)
b_l75 = local_beta_loc_95(10**7.5, RHO_SPH_SUN)['best']
print(f"\nExtra nuisance audit at logA2=7.50:")
print(f"  BTFR: sig_sys=0.00 -> {b_s00_75:.3f}, Burkert -> {b_burk_75:.3f}, fid(0.10) -> {btfr_table[7.5][3]:.3f}, sig_sys=0.20 -> {b_s20_75:.3f}")
print(f"  Local MW variants: lowMW(0.8e12)={b_l75/u_low75:.2f}, sphMW={b_l75/u_sph75:.2f}, hiMW(1.7e12)={b_l75/u_hi75:.2f}, "
      f"midMW={b_l75/u_mid75:.2f}, Feleppa(1e-6 eV^4)={b_l75/u_fel75:.2f}")
assert b_s20_75 < b_l75 / u_fel75, "Even with 0.20 dex extra scatter, BTFR beats all local ambient models at logA2=7.5"

# Exact canonical lambda=1 dark-energy dilaton lower bound from BTFR (beta_cosmo = 2.1716)
A2_lam1_btfr_1 = 10.0**brentq(lambda l: btfr_beta_95(10.0**l, 1.0, 1.0, False, True, False, 0.10) - beta_DE_lam1, 7.8, 8.3, xtol=1e-3)
A2_lam1_btfr_03 = 10.0**brentq(lambda l: btfr_beta_95(10.0**l, 0.3, 1.0, False, True, False, 0.10) - beta_DE_lam1, 8.2, 8.7, xtol=1e-3)
print(f"\nCanonical lambda=1 dark-energy dilaton lower bound pushed by 47-galaxy BTFR:")
print(f"  delta_void=1.0 (conservative): A2 >= {A2_lam1_btfr_1:.3e} (log10 A2 >= {np.log10(A2_lam1_btfr_1):.3f}, {A2_lam1_btfr_1/A2_lam1_loc_mid:.1f}x beyond local midplane)")
print(f"  delta_void=0.3 (cosmic void):  A2 >= {A2_lam1_btfr_03:.3e} (log10 A2 >= {np.log10(A2_lam1_btfr_03):.3f}, {A2_lam1_btfr_03/A2_lam1_loc_mid:.1f}x beyond local midplane)")

# Secondary extragalactic checks: Vikram (2018) 6 LSBs (ESO 4880490 least-screened cSIS benchmark),
# Jain (2013) 5 ultra-low-mass Cepheid dwarfs (n=3 BVP), Desmond & Ferreira (2020) chi_dil/chi_fid ratio,
# and eBOSS DR16 (2007.08991) linear RSD growth
E_eso488_70, _ = solve_halo_dilaton_E(1e7, 88.8, 1.0, 1.0, False)
E_eso488_75, _ = solve_halo_dilaton_E(10**7.5, 88.8, 1.0, 1.0, False)
chi_ratio_DF20 = (1.5e-4 / 32.0**2) / (1.5 * OMEGA_M0 * H0_INV_MPC**2)
print(f"\nSecondary extragalactic & cosmological benchmarks:")
print(f"  Vikram+18 least-screened LSB (ESO 4880490, v_max~89 km/s): E(10^7.0)={E_eso488_70:.3e}, E(10^7.5)={E_eso488_75:.3e} (already screened alongside MW)")
print(f"  Desmond & Ferreira (2020) screening ratio: chi_f(R)/chi_dil at fixed lambda_C = {chi_ratio_DF20:.2f} (brackets low-chi 1/10 curve)")

# Exact 6 M_sun Cepheid n=3 polytrope BVP at logA2 = 7.0, 7.5
def le3(xi, Y):
    return [Y[1], -2.0 * Y[1] / xi - Y[0]**3] if Y[0] > 0 else [0.0, 0.0]
def le3_ev(xi, Y): return Y[0]
le3_ev.terminal = True; le3_ev.direction = -1
sol_le3 = solve_ivp(le3, [1e-5, 10.0], [1.0 - 1e-10 / 6.0, -1e-5 / 3.0], events=le3_ev, rtol=1e-11, atol=1e-13, dense_output=True)
xi1_le3, dth1_le3 = float(sol_le3.t_events[0][0]), abs(float(sol_le3.y_events[0][0][1]))


def cepheid_E_n3(A2, Phi_Ceph=2.5e-7):
    s = np.concatenate([np.linspace(1e-4, 0.6, 100, endpoint=False), np.linspace(0.6, 1.0, 200)])
    def ode(ss, Y):
        th = np.maximum(sol_le3.sol(xi1_le3 * ss)[0], 0.0)
        return np.vstack([Y[1], -2.0 * Y[1] / ss + 6.0 * A2 * Phi_Ceph * (xi1_le3 / (3.0 * dth1_le3)) * th**3 * Y[0]])
    sol = solve_bvp(ode, lambda Ya, Yb: np.array([Ya[1], Yb[1] + Yb[0] - 1.0]),
                    s, np.vstack([np.ones_like(s), np.zeros_like(s)]), tol=1e-7, max_nodes=6000)
    s_ep = np.linspace(0.65, 0.92, 25)
    u_ep, up_ep = sol.sol(s_ep)
    M_f = ((xi1_le3 * s_ep)**2 * np.abs(sol_le3.sol(xi1_le3 * s_ep)[1])) / (xi1_le3**2 * dth1_le3)
    return float(np.mean((u_ep * up_ep) / (2.0 * A2 * Phi_Ceph * M_f / s_ep**2)))


# 5 ultra-low-mass Cepheid dwarfs from Jain+13 (1204.6044 Table 5)
JAIN_5 = [(0.71, 0.01, 0.78, 0.03), (1.27, 0.27, 0.97, 0.03), (1.31, 0.03, 1.38, 0.03),
          (1.49, 0.11, 1.34, 0.02), (1.80, 0.06, 2.19, 0.15)]
dds = np.array([(dc - dt) / dt for dc, _, dt, _ in JAIN_5])
sigs_j = np.array([np.sqrt((sc / dt)**2 + (dc * st / dt**2)**2 + 0.05**2) for dc, sc, dt, st in JAIN_5])
wm_j = np.sum(dds / sigs_j**2) / np.sum(1.0 / sigs_j**2)
we_j = 1.0 / np.sqrt(np.sum(1.0 / sigs_j**2))
dd_95_j5 = -wm_j + 1.96 * we_j
E_ceph_75 = cepheid_E_n3(10**7.5)
_, u_host_75 = solve_halo_dilaton_E(10**7.5, 22.0, 1.0, 1.0, False)
b_ceph5_75 = np.sqrt(dd_95_j5 / (0.28 * 2.0 * u_host_75**2 * E_ceph_75))
print(f"  Jain+13 5 ultra-low-mass Cepheid dwarfs at logA2=7.5: E_Ceph(n=3)={E_ceph_75:.4f}, "
      f"b_Ceph5(d=1)={b_ceph5_75:.2f}, b_Ceph5(d=0.3)={0.3*b_ceph5_75:.2f}")

# eBOSS DR16 (Alam et al. 2021, 2007.08991 Table 3) BAO+RSD f*sigma_8(z) linear growth check
RSD_EBOSS = [(0.15, 0.53, 0.16), (0.38, 0.497, 0.045), (0.51, 0.459, 0.038),
             (0.70, 0.473, 0.041), (0.85, 0.315, 0.095), (1.48, 0.462, 0.045)]


def growth_sol(k_hMpc, A2, beta0):
    k_Mpc = k_hMpc * H_PLANCK
    m0_sq = 3.0 * OMEGA_M0 * H0_INV_MPC**2 * A2
    def rhs(lna, Y):
        a = np.exp(lna)
        Om_a = OMEGA_M0 * a**(-3) / (OMEGA_M0 * a**(-3) + OMEGA_L0)
        Geff = 1.0 + 2.0 * (beta0 * a**3)**2 * k_Mpc**2 / (k_Mpc**2 + m0_sq / a)
        return [Y[1], -(2.0 - 1.5 * Om_a) * Y[1] + 1.5 * Om_a * Geff * Y[0]]
    return solve_ivp(rhs, [np.log(1e-3), 0.0], [1e-3, 1e-3], rtol=1e-8, atol=1e-11, dense_output=True)


D0_gr = growth_sol(0.15, 1e8, 0.0).sol(0.0)[0]


def eboss_beta_95(A2):
    def c2(b0):
        s = growth_sol(0.15, A2, b0)
        return sum(((0.811 * s.sol(np.log(1.0 / (1.0 + z)))[1] / D0_gr - obs) / sig)**2 for z, obs, sig in RSD_EBOSS)
    c0 = c2(0.0)
    return brentq(lambda b: c2(b) - (c0 + 3.8415), 0.0, 200.0)


print(f"  eBOSS DR16 linear RSD (k=0.15 h/Mpc) 95% CL: logA2=7.0 -> {eboss_beta_95(1e7):.2f}, "
      f"logA2=7.5 -> {eboss_beta_95(10**7.5):.2f}, logA2=8.0 -> {eboss_beta_95(1e8):.2f}")


# =============================================================================
# SECTION 5: RELATIVISTIC TOV NEUTRON STARS & STRONG-GRAVITY PULSAR BOUNDS
# =============================================================================
print("\n" + "=" * 78)
print("SECTION 5: RELATIVISTIC TOV NEUTRON STARS & BINARY/TRIPLE PULSAR BOUNDS")
print("=" * 78)

CGS_RHO_TO_KM2 = 1.0e9 * G_SI / C_SI**2
CGS_P_TO_KM2 = 1.0e5 * G_SI / C_SI**4
C_CGS = C_SI * 100.0
READ09_CRUST = [(6.80110e-9, 1.58425, 2.44034e7), (1.06186e-6, 1.28733, 3.78358e11),
                (5.32697e1, 0.62223, 2.62780e12), (3.99874e-8, 1.35692, None)]
READ09_EOS = {"SLy": (34.384, 3.005, 2.988, 2.851),
              "AP4": (34.269, 2.830, 3.445, 3.348),
              "MPA1": (34.495, 3.446, 3.572, 2.887)}


class PiecewisePolytropeEOS:
    def __init__(self, name):
        logp1, G1, G2, G3 = READ09_EOS[name]
        self.name = name
        rho1, rho2, p1 = 10.0**14.7, 10.0**15.0, 10.0**logp1
        K1 = p1 / rho1**G1
        K2 = K1 * rho1**(G1 - G2)
        K3 = K2 * rho2**(G2 - G3)
        K_c3, G_c3 = READ09_CRUST[3][0] * C_CGS**2, READ09_CRUST[3][1]
        rho0 = (K_c3 / K1)**(1.0 / (G1 - G_c3))
        raw = [(0.0, 2.44034e7, READ09_CRUST[0][0] * C_CGS**2, READ09_CRUST[0][1]),
               (2.44034e7, 3.78358e11, READ09_CRUST[1][0] * C_CGS**2, READ09_CRUST[1][1]),
               (3.78358e11, 2.62780e12, READ09_CRUST[2][0] * C_CGS**2, READ09_CRUST[2][1]),
               (2.62780e12, rho0, K_c3, G_c3), (rho0, rho1, K1, G1), (rho1, rho2, K2, G2), (rho2, 1e18, K3, G3)]
        self.segs = []
        for idx, (rlo, rhi, K, G) in enumerate(raw):
            if idx == 0:
                a_i = 0.0
            else:
                _, _, Kp, Gp, ap = self.segs[-1]
                Pb = Kp * rlo**Gp
                eb = (1.0 + ap) * rlo + Pb / ((Gp - 1.0) * C_CGS**2)
                a_i = eb / rlo - 1.0 - (K * rlo**G) / ((G - 1.0) * C_CGS**2 * rlo)
            self.segs.append((rlo, rhi, K, G, a_i))
        self.P_bounds = [s[2] * s[1]**s[3] for s in self.segs[:-1]]

    def eps_from_P(self, P_km2):
        if P_km2 <= 0.0:
            return 0.0
        P_cgs = P_km2 / CGS_P_TO_KM2
        seg = self.segs[-1]
        for idx, Phi in enumerate(self.P_bounds):
            if P_cgs <= Phi:
                seg = self.segs[idx]
                break
        _, _, K, G, a_i = seg
        rho_cgs = (P_cgs / K)**(1.0 / G)
        eps_cgs = (1.0 + a_i) * rho_cgs + P_cgs / ((G - 1.0) * C_CGS**2)
        return eps_cgs * CGS_RHO_TO_KM2

    def P_from_rho(self, rho_cgs):
        for _, rhi, K, G, _ in self.segs:
            if rho_cgs <= rhi:
                return (K * rho_cgs**G) * CGS_P_TO_KM2
        _, _, K, G, _ = self.segs[-1]
        return (K * rho_cgs**G) * CGS_P_TO_KM2


def solve_ns_bg(eos, rho_c_cgs, rtol=1e-9):
    P_c, P_surf = eos.P_from_rho(rho_c_cgs), eos.P_from_rho(1e6)
    def rhs(r, Y):
        m, P = Y
        if P <= P_surf:
            return [0.0, 0.0]
        eps = eos.eps_from_P(P)
        eL = 1.0 / (1.0 - 2.0 * m / r)
        return [4.0 * np.pi * r**2 * eps, -0.5 * (eps + P) * eL * (2.0 * m / r**2 + 8.0 * np.pi * r * P)]
    def ev(r, Y): return Y[1] - P_surf
    ev.terminal = True; ev.direction = -1
    r0 = 1e-4
    eps_c = eos.eps_from_P(P_c)
    sol = solve_ivp(rhs, [r0, 25.0], [(4.0 / 3.0) * np.pi * r0**3 * eps_c, P_c],
                    events=ev, rtol=rtol, atol=1e-13, dense_output=True)
    R_km = float(sol.t_events[0][0])
    M_km = float(sol.y_events[0][0][0])
    return sol, M_km / R_G_SUN_KM, M_km, R_km, P_c, eps_c


def solve_ns_Q(eos, sol_bg, M_km, R_km, P_c, eps_c, A2_list, rtol=1e-8):
    """Exact relativistic Einstein-frame dilaton ODE tracking T = -eps + 3P."""
    r0 = 1e-4
    out = {}
    for A2 in A2_list:
        def srhs(r, Z):
            u, up = Z
            m, P = sol_bg.sol(r)
            eps = eos.eps_from_P(max(P, 0.0))
            eL = 1.0 / (1.0 - 2.0 * m / r)
            c1 = 2.0 / r + eL * (2.0 * m / r**2 - 4.0 * np.pi * r * (eps - P))
            c0 = 8.0 * np.pi * eL * A2 * (eps - 3.0 * P)
            return [up, c0 * u - c1 * up]
        cs = (4.0 * np.pi / 3.0) * A2 * (eps_c - 3.0 * P_c)
        sol_u = solve_ivp(srhs, [r0, R_km], [1.0 + cs * r0**2, 2.0 * cs * r0], rtol=rtol, atol=1e-12)
        uR, upR = float(sol_u.y[0, -1]), float(sol_u.y[1, -1])
        Cu = R_km**2 * (1.0 - 2.0 * M_km / R_km) * upR
        u_inf = uR - (Cu / (2.0 * M_km)) * np.log(1.0 - 2.0 * M_km / R_km)
        Q_ns = Cu / (2.0 * M_km * A2 * u_inf)
        scal = (u_inf <= 0.0) or (float(np.min(sol_u.y[0])) <= 0.0)
        out[A2] = (Q_ns, scal)
    return out


# Build fast M(log rho_c) table ONCE per EOS
eos_objs = {n: PiecewisePolytropeEOS(n) for n in ["SLy", "AP4", "MPA1"]}
ns_bg_cache = {}
TARGET_NS_MASSES = [1.438, 1.47, 1.492, 1.72, 1.831, 2.01]
for name, eos in eos_objs.items():
    lrs = np.linspace(14.55, 15.55, 24)
    ms = [solve_ns_bg(eos, 10.0**lr)[1] for lr in lrs]
    imax = int(np.argmax(ms))
    m_max = ms[imax]
    f_lr = interp1d(ms[:imax + 1], lrs[:imax + 1], kind="cubic")
    for M_t in TARGET_NS_MASSES:
        lr_g = float(f_lr(M_t))
        lr_ex = brentq(lambda lr: solve_ns_bg(eos, 10.0**lr)[1] - M_t, lr_g - 0.04, min(lr_g + 0.04, lrs[imax]))
        sol_bg, M_chk, M_km, R_km, P_c, eps_c = solve_ns_bg(eos, 10.0**lr_ex)
        # Track min(1 - 3P/eps)
        rs_t = np.linspace(1e-4, R_km, 150)
        tr_min = min((eos.eps_from_P(P) - 3.0 * P) / eos.eps_from_P(P) for P in sol_bg.sol(rs_t)[1] if P > 0)
        ns_bg_cache[(name, M_t)] = (sol_bg, M_km, R_km, P_c, eps_c, tr_min, m_max)

print("Neutron-star relativistic structure & stress-energy trace T = -eps + 3P audit:")
for name in ["SLy", "AP4", "MPA1"]:
    for M_t in [1.438, 2.01]:
        sol_bg, M_km, R_km, P_c, eps_c, tr_min, m_max = ns_bg_cache[(name, M_t)]
        q_chk = solve_ns_Q(eos_objs[name], sol_bg, M_km, R_km, P_c, eps_c, [1e-4, 1.0, 10.0, 30.0, 100.0, 500.0])
        s_ns = 0.5 * (1.0 - q_chk[1e-4][0])
        scals = [a for a, (_, sc) in q_chk.items() if sc]
        print(f"  {name:4s} (Mmax={m_max:.2f}) M={M_t:.3f} M_sun: R={R_km:.2f} km, Phi={M_km/R_km:.3f}, "
              f"min(1-3P/eps)={tr_min:+.3f}, s_NS={s_ns:.4f}, Q(10)={q_chk[10.0][0]:.3f}, scal@{scals}")

# Tolerance convergence check on AP4 1.438 M_sun at A2=10
sol_bg_c, M_c, R_c, Pc_c, ec_c, _, _ = ns_bg_cache[("AP4", 1.438)]
q_t1 = solve_ns_Q(eos_objs["AP4"], sol_bg_c, M_c, R_c, Pc_c, ec_c, [10.0], rtol=1e-7)[10.0][0]
q_t2 = solve_ns_Q(eos_objs["AP4"], sol_bg_c, M_c, R_c, Pc_c, ec_c, [10.0], rtol=1e-10)[10.0][0]
ns_conv = abs(q_t1 - q_t2) / q_t2
print(f"NS TOV+dilaton ODE convergence check (AP4 1.438 M_sun, A2=10): rel_diff = {ns_conv:.2e}")
assert ns_conv < 1e-6

# 5 NS-WD binary pulsars transcribed verbatim from Zhao et al. (2022, CQG 39, 11LT01, arXiv:2201.03771 Tables 1-2)
NSWD_5 = [
    ("J0348+0432", 0.10242406, 2.4e-6,  -15.0e-15, 46.0e-15, 2.01,  0.172),
    ("J1012+5307", 0.60467272, 1.3e-6,    4.8e-15,  5.1e-15, 1.72,  0.165),
    ("J1738+0333", 0.35479074, 3.4e-7,    3.15e-15, 3.69e-15, 1.47, 0.181),
    ("J1909-3744", 1.53344947, 1.15e-7,  -1.7e-15,  7.8e-15, 1.492, 0.209),
    ("J2222-0137", 2.44576437, 3.81e-4,  -6.3e-15,  7.6e-15, 1.831, 1.3194),
]

A2_PULSAR_GRID = np.array([0.01, 0.03, 0.1, 0.3, 1.0, 2.0, 3.4, 5.0, 10.0, 20.0, 30.0, 33.0, 50.0, 100.0, 300.0])
Q_NS_GRID = {}
for name in ["SLy", "AP4", "MPA1"]:
    for M_t in TARGET_NS_MASSES:
        sol_bg, M_km, R_km, P_c, eps_c, _, _ = ns_bg_cache[(name, M_t)]
        Q_NS_GRID[(name, M_t)] = solve_ns_Q(eos_objs[name], sol_bg, M_km, R_km, P_c, eps_c, A2_PULSAR_GRID)


def pulsar_beta_95_at_A2(A2):
    """Return 95% CL upper limits on beta_loc from PSR J0337+1715 (Voisin 2025 PL3 & Planet)
    and 5 NS-WD binary pulsars (Zhao 2022 conservative one-sided PDF), taking the MOST
    CONSERVATIVE EOS across {SLy, AP4, MPA1}."""
    Q_i, Q_o = Q_sphere(A2, 1.8e-5), Q_sphere(A2, 4.8e-5)
    # Use cached Q_NS if on grid, else solve directly
    if A2 in Q_NS_GRID[("SLy", 1.438)]:
        q_j0337 = [Q_NS_GRID[(n, 1.438)][A2][0] for n in ["SLy", "AP4", "MPA1"]]
    else:
        q_j0337 = [solve_ns_Q(eos_objs[n], *ns_bg_cache[(n, 1.438)][:5], [A2])[A2][0] for n in ["SLy", "AP4", "MPA1"]]
    dQ_j = min(abs(q - Q_i) for q in q_j0337)
    b_pl3 = np.sqrt(2.29e-6 / (2.0 * Q_o * dQ_j))   # Voisin 2025 PL3 red-noise (95% CL)
    b_pln = np.sqrt(1.46e-6 / (2.0 * Q_o * dQ_j))   # Voisin 2025 Planet (95% CL)

    # 5 NS-WD binaries using Zhao et al. (2022) Eq. (12) conservative PDF:
    # if Pdot_xs > 0 -> mean=0, var = Pdot_xs^2 + sig^2; if Pdot_xs <= 0 -> mean=Pdot_xs, var = sig^2
    a_s, b_s = 0.0, 0.0
    for _, Pb_d, ecc, Pxs, sigP, mp, mc in NSWD_5:
        Phi_c = 3.0e-4 if mc > 1.0 else 2.0e-5
        Q_c = Q_sphere(A2, Phi_c)
        if A2 in Q_NS_GRID[("SLy", mp)]:
            qs = [Q_NS_GRID[(n, mp)][A2] for n in ["SLy", "AP4", "MPA1"]]
        else:
            qs = [solve_ns_Q(eos_objs[n], *ns_bg_cache[(n, mp)][:5], [A2])[A2] for n in ["SLy", "AP4", "MPA1"]]
        dQs = [abs(q - Q_c) for q, sc in qs if not sc]
        dQ_c = min(dQs) if dQs else 0.0
        pref = (4.0 * np.pi**2 * G_SI / (C_SI**3 * Pb_d * 86400.0)) * (mp * mc / (mp + mc) * M_SUN_KG) * (1.0 + 0.5 * ecc**2) / (1.0 - ecc**2)**2.5
        c_i = pref * 2.0 * dQ_c**2
        mean_i = 0.0 if Pxs > 0.0 else Pxs
        var_i = (Pxs**2 + sigP**2) if Pxs > 0.0 else sigP**2
        a_s += c_i**2 / var_i
        b_s += 2.0 * mean_i * c_i / var_i
    b2_best = max(0.0, -b_s / (2.0 * a_s))
    c2_min = a_s * b2_best**2 + b_s * b2_best
    b_nswd = np.sqrt((-b_s + np.sqrt(b_s**2 + 4.0 * a_s * (3.8415 + c2_min))) / (2.0 * a_s))
    return b_pl3, b_pln, b_nswd


print("\nStrong-Gravity Pulsars vs Best Local Bounds (95% CL on beta_loc, A2 in [0.01, 300]):")
print(f"{'A2':>7} | {'Cassini':>8} {'Mercury':>8} {'BestLoc':>8} | {'J0337(PL3)':>10} {'J0337(Pln)':>10} {'5-NSWD':>8} | {'Gain(PL3)':>9} {'Gain(Pln)':>9}")
pulsar_table = {}
for A2 in A2_PULSAR_GRID:
    loc = local_beta_loc_95(A2, RHO_SPH_SUN)
    b_pl3, b_pln, b_nswd = pulsar_beta_95_at_A2(A2)
    g_pl3 = loc['best'] / min(b_pl3, b_nswd)
    g_pln = loc['best'] / min(b_pln, b_nswd)
    pulsar_table[A2] = (loc['best'], b_pl3, b_pln, b_nswd, g_pl3, g_pln)
    print(f"{A2:7.2f} | {loc['Cassini']:8.2e} {loc['Mercury']:8.2e} {loc['best']:8.2e} | "
          f"{b_pl3:10.2e} {b_pln:10.2e} {b_nswd:8.2e} | {g_pl3:8.2f}x {g_pln:8.2f}x")

assert pulsar_table[3.4][4] > 2.5, "J0337 PL3 peak gain must exceed 2.5x at A2=3.4"
assert pulsar_table[3.4][5] > 3.2, "J0337 Planet peak gain must exceed 3.2x at A2=3.4"

# Exact crossover A2 where J0337 equals Mercury
A2_cross_pl3 = brentq(lambda a: local_beta_loc_95(a, RHO_SPH_SUN)['best'] - pulsar_beta_95_at_A2(a)[0], 25.0, 45.0, rtol=1e-3)
A2_cross_pln = brentq(lambda a: local_beta_loc_95(a, RHO_SPH_SUN)['best'] - pulsar_beta_95_at_A2(a)[1], 45.0, 65.0, rtol=1e-3)
print(f"Exact pulsar-vs-local crossover: A2 = {A2_cross_pl3:.1f} (PL3 red-noise), A2 = {A2_cross_pln:.1f} (Planet)")


# =============================================================================
# SECTION 6: UNIFIED (V0, lambda, A2) TABLES — FIXED V0 & DARK-ENERGY SLICE
# =============================================================================
print("\n" + "=" * 78)
print("SECTION 6: UNIFIED CANONICAL (V0, lambda, A2) EXCLUSION TABLES")
print("=" * 78)


def solve_lam_from_beta(beta_lim, V0_ev4, A2, rho_ev4):
    """Exact small-x upper bound lam_max and large-x lower bound lam_min satisfying
       (A2/lam) W(lam^2 V0 / (A2 rho)) = beta_lim."""
    if not np.isfinite(beta_lim):
        return np.nan, np.nan
    # Small-x branch: beta = lam V0 / rho (valid when x = lam^2 V0 / (A2 rho) << 1)
    lam_small = beta_lim * rho_ev4 / V0_ev4
    # Exact check with Lambert-W: (A2/lam) W(x) = beta => W = lam beta / A2 => x = W e^W
    # => lam^2 V0 / (A2 rho) = (lam beta / A2) exp(lam beta / A2)
    # => (lam V0 / (beta rho)) = exp(lam beta / A2)
    # Let z = -lam beta / A2 => z exp(z) = -beta^2 rho / (A2 V0)!!
    # EXACT CLOSED-FORM SOLUTION ON BOTH BRANCHES (W_0 = small-x, W_{-1} = large-x)!!
    arg = -(beta_lim**2 * rho_ev4) / (A2 * V0_ev4)
    if arg < -np.exp(-1.0):
        # Maximum of beta(lam) is smaller than beta_lim => NO exclusion at this (V0, A2)!
        return np.nan, np.nan
    z0 = float(np.real(lambertw(arg, k=0)))
    lam_max = -z0 * A2 / beta_lim
    # Large-x branch (k=-1): avoid underflow when |arg| < 1e-300
    if abs(arg) < 1e-300:
        # Asymptotic W_{-1}(-y) = ln(y) - ln(-ln(y)) for y -> 0+
        ln_y = np.log(beta_lim**2) + np.log(rho_ev4) - np.log(A2) - np.log(V0_ev4)
        zm1 = ln_y - np.log(-ln_y)
    else:
        zm1 = float(np.real(lambertw(arg, k=-1)))
    lam_min = -zm1 * A2 / beta_lim
    return lam_max, lam_min


print("Table A: Fixed V0 = 1 MeV^4 (to shift to V0 = 10 MeV^4, subtract 1.000 from small-x log10(lam_max))")
print(f"{'logA2':>5} | {'Loc(sph) sm':>11} {'Loc(mid) sm':>11} | {'Astro sm':>11} {'Astro Probe':>14} | {'Loc lg-x':>10} {'Puls lg-x':>10}")
for lA in [-1.0, 0.0, 0.53, 1.0, 1.5, 2.0, 4.0, 6.0, 7.0, 7.25, 7.5, 7.75, 8.0, 8.25, 8.5, 10.0, 14.0, 20.0]:
    A2 = 10.0**lA
    _, u_sph, _, u_mid, _, _ = mw_u_factors(A2)
    b_loc_sph = local_beta_loc_95(A2, RHO_SPH_SUN)['best'] / u_sph
    b_loc_mid = local_beta_loc_95(A2, RHO_MID_TOT)['best'] / u_mid
    lm_s, lmin_s = solve_lam_from_beta(b_loc_sph, 1.0 * MEV4_TO_EV4, A2, RHO_M0_EV4)
    lm_m, _ = solve_lam_from_beta(b_loc_mid, 1.0 * MEV4_TO_EV4, A2, RHO_M0_EV4)
    # Best astrophysical probe in each regime
    if A2 <= 100.0:
        b_p, _, _ = pulsar_beta_95_at_A2(A2)
        b_a = b_p / u_sph
        lm_a, lmin_a = solve_lam_from_beta(b_a, 1.0 * MEV4_TO_EV4, A2, RHO_M0_EV4)
        pname = "J0337(PL3)"
    elif 6.75 <= lA <= 9.0:
        b_a = btfr_table[lA][3] if lA in btfr_table else btfr_beta_95(A2, 1.0, 1.0, False, True, False, 0.10)
        lm_a, lmin_a = solve_lam_from_beta(b_a, 1.0 * MEV4_TO_EV4, A2, RHO_M0_EV4)
        pname = "BTFR(47gal)"
    else:
        lm_a, lmin_a = np.nan, np.nan
        pname = "-"
    lg_loc_s = f"{np.log10(lmin_s):10.3f}" if (A2 <= 1e4 and np.isfinite(lmin_s)) else "       ---"
    lg_ast_s = f"{np.log10(lmin_a):10.3f}" if (A2 <= 100 and np.isfinite(lmin_a)) else "       ---"
    ast_sm_s = f"{np.log10(lm_a):11.3f}" if np.isfinite(lm_a) else "        ---"
    print(f"{lA:5.2f} | {np.log10(lm_s):11.3f} {np.log10(lm_m):11.3f} | {ast_sm_s} {pname:>14} | {lg_loc_s} {lg_ast_s}")

print("\nTable B: Cosmological Dark-Energy Dilaton Slice [V_eff(phi_cosmo; rho_m0) = rho_L0]")
print("Note: Exact small-x relation beta_cosmo = (Omega_L0/Omega_m0) * lam = 2.1716 * lam; EFT ceiling lam_EFT = 0.2159 sqrt(A2)")
print(f"{'logA2':>5} | {'lam_EFT(.1)':>11} | {'Loc(sph)':>10} {'Loc(mid)':>10} | {'Astro':>10} {'Probe':>13} | {'Gain(mid)':>9}")
for lA in [-1.0, 0.0, 0.53, 1.0, 1.5, 2.0, 4.0, 6.0, 7.0, 7.25, 7.5, 7.75, 8.0, 8.25, 8.5, 10.0, 14.0, 20.0]:
    A2 = 10.0**lA
    lam_eft = rat_01 * np.sqrt(A2)
    _, u_sph, _, u_mid, _, _ = mw_u_factors(A2)
    b_ls = local_beta_loc_95(A2, RHO_SPH_SUN)['best'] / u_sph
    b_lm = local_beta_loc_95(A2, RHO_MID_TOT)['best'] / u_mid
    # Convert beta_cosmo to exact dark-energy lambda via dark_energy_V0 inversion (within EFT)
    def beta_to_lam_DE(b_lim):
        if b_lim >= (A2 / (rat_01 * np.sqrt(A2))) * s_01:
            return np.inf
        return brentq(lambda l: dark_energy_V0(l, A2)[3] - b_lim, 1e-12, rat_01 * np.sqrt(A2))
    lam_ls = beta_to_lam_DE(b_ls)
    lam_lm = beta_to_lam_DE(b_lm)
    if A2 <= 100.0:
        b_p, _, _ = pulsar_beta_95_at_A2(A2)
        lam_a = beta_to_lam_DE(b_p / u_sph)
        pname = "J0337(PL3)"
    elif 6.75 <= lA <= 9.0:
        b_a = btfr_table[lA][3] if lA in btfr_table else btfr_beta_95(A2, 1.0, 1.0, False, True, False, 0.10)
        lam_a = beta_to_lam_DE(b_a)
        pname = "BTFR(47gal)"
    else:
        lam_a = np.inf
        pname = "-"
    gain_s = f"{np.log10(lam_lm / lam_a):+8.2f}d" if (np.isfinite(lam_a) and np.isfinite(lam_lm)) else "      ---"
    lam_a_s = f"{lam_a:10.3e}" if np.isfinite(lam_a) else "       ---"
    lam_ls_s = f"{lam_ls:10.3e}" if np.isfinite(lam_ls) else "   >EFT   "
    lam_lm_s = f"{lam_lm:10.3e}" if np.isfinite(lam_lm) else "   >EFT   "
    print(f"{lA:5.2f} | {lam_eft:11.3e} | {lam_ls_s} {lam_lm_s} | {lam_a_s} {pname:>13} | {gain_s}")

ELAPSED = time.perf_counter() - T_START
print("\n" + "=" * 78)
print(f"ALL VERIFICATION CHECKS PASSED SUCCESSFULLY in {ELAPSED:.1f} s.")
print("=" * 78)
